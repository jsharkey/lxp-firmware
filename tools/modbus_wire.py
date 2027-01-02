#!/usr/bin/env python3
"""
A Modbus client on the wire of a factory App: whole requests go in byte by byte through the UART's receive interrupt, the App's own RTOS
tasks assemble, check and answer them, and the reply is captured byte by byte at the transmitter (read-only RE tool).

    . env.sh; python3 tools/modbus_wire.py MODEL PORT "READ|WRITE frame bytes in hex, without CRC"     e.g. 18kpv usart3 "01 03 30*10 0000 0100"
    python3 tools/modbus_wire.py ports [MODEL...]          which UART of each model answers a register read, at which baud rate

MODEL: 12000xp 6000xp 18kpv 18kpv-2a xr60 gridboss. Images: $REGVER_DIR/img (tools/workbench.py images), or reference/ for four of them.

Unlike tools/hr_write_order.py and tools/write6k.py, nothing is called directly: address, length, CRC and serial checks are the image's own.
How time works: a SysTick comes every Wire.tick half-words of code and stands for 1 ms. SYST_RVR + 1 is 48,000 (6000XP), 72,000 (18kPV App 0x1B) or
120,000 (the others), and with that many kHz as the core clock each image's UART dividers give round baud rates. A byte arrives every
10 bits / 19200 baud = 0.52 ms of that time, and the transmitter takes as long for each byte it sends, so gaps and overlaps are to scale
to within a tick. Code runs about as fast as on the chip: CYCLES, from ARM's table of cycles per instruction on a stretch of each App's own code.
It assumes that the flash makes no instruction wait, which isn't known, so the real ones may be somewhat slower.

The UARTs, CAN and the clock are in C (modbus_wire_native.h). Their Python forerunner here runs only with LXP_WIRE_NATIVE=0, to look into a
surprising result: it is slow, and its ARM too, with 4,000 half-words a ms whatever the chip.
"""
import ctypes
import glob
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for d in (HERE, os.path.join(HERE, "..", "tools")):
    if os.path.exists(os.path.join(d, "arm_sim.py")):
        sys.path.insert(0, d)
        ROOT = os.path.dirname(os.path.abspath(d))
        break
os.environ.setdefault("LXP_SIM_NATIVE", "1")      # the ARM's C engine (arm_sim_native.py)
from arm_sim import ArmSim                                                              # noqa: E402
from idle_skip import round_counters                                                    # noqa: E402
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE                   # noqa: E402
from unicorn.arm_const import UC_ARM_REG_PC                                             # noqa: E402

#          image name part                 vector table  factory reference name
IMAGES = {"12000xp": ("ceaa-07xx", 0x08005000, "ceaa-07xx_vE_260214.bin"),
          "6000xp": ("ccaa-xx12xx", 0x08005000, "ccaa-xx12xx_comm_250806.bin"),
          "18kpv": ("lux0860_FAAB-1Bxx", 0x0800C800, "FAAB-1Bxx_20240528_App.bin"),
          "18kpv-2a": ("FAAB-2Axx", 0x08010000, None),
          "xr60": ("FCAA-07xx", 0x0800C800, "FCAA-07xx_M3_App_20260713.bin"),
          "gridboss": ("IAAB-16xx", 0x0800C800, None)}
UARTS = {"usart1": (0x40013800, 37), "usart2": (0x40004400, 38), "usart3": (0x40004800, 39), "uart4": (0x40004C00, 52), "uart5": (0x40005000, 53)}
# These start with a blank settings chip, on (chip select, SPI base), and write their defaults to it. The others get blank records of the 12000XP's kind;
# the 18kPV has 14 of them, not 6, and looks for the rest forever. The XR 60 doesn't answer with those either.
BLANK = {"gridboss": ("PB12", 0x40003800), "18kpv": ("PA4", 0x40013000), "xr60": ("PA4", 0x40013000)}
BOOT = {"18kpv": 9500, "xr60": 11500}           # ms until it answers, where that isn't within 1500
REGISTER_PORT = "usart3"
TICK = 4000                                     # half-words of code per SysTick, until the App has set its clock
CYCLES = {"12000xp": 1.41, "6000xp": 1.64, "18kpv": 1.58, "18kpv-2a": 1.58, "xr60": 1.60, "gridboss": 2}     # of the core, per half-word
CAN, FLASH_SR = (0x40006400, 0x40006BFF), 0x4002200C
RT = ("_exc_depth", "_thread_on_psp", "_msp", "_systick_due", "_pendsv_set", "_insns", "_tick_mark")
RXNE, TC, TXE = 0x20, 0x40, 0x80


def image(model):
    part, vt, ref = IMAGES[model]
    hits = glob.glob(os.path.join(os.environ.get("REGVER_DIR", "."), "img", "*" + part + "*.bin"))
    if not hits and ref and os.path.exists(os.path.join(ROOT, "reference", ref)):
        hits = [os.path.join(ROOT, "reference", ref)]
    if not hits:
        raise FileNotFoundError("no image of %s: set REGVER_DIR" % model)
    return hits[0], vt


def app_start(path, usual, other=0x08010000):
    """Where the 18kPV's App is: `usual`, or from App 1E on `other`. An App starts with its stack's address, in RAM."""
    from arm_sim import load_flat
    at = usual - 0x08000000
    return usual if load_flat(path)[at + 2:at + 4] in (b"\x00\x20", b"\x01\x20", b"\x02\x20") else other


def crc(data):
    c = 0xFFFF
    for b in data:
        c ^= b
        for _ in range(8):
            c = c >> 1 ^ 0xA001 if c & 1 else c >> 1
    return struct.pack("<H", c)


def req(func, reg, n_or_val, sn=b"0" * 10, addr=1):
    """A dongle request: 0x03, 0x04 or 0x06. The numbers go low byte first."""
    f = bytes([addr, func]) + sn + struct.pack("<HH", reg, n_or_val)
    return f + crc(f)


def req16(reg, words, sn=b"0" * 10, addr=1, count=None, nbytes=None):
    f = bytes([addr, 16]) + sn + struct.pack("<HHB", reg, len(words) if count is None else count, 2 * len(words) if nbytes is None else nbytes)
    f += struct.pack("<%dH" % len(words), *words)
    return f + crc(f)


def plain(func, reg, n_or_val, addr=1):
    """A standard Modbus RTU request: no serial number, high byte first."""
    f = bytes([addr, func]) + struct.pack(">HH", reg, n_or_val)
    return f + crc(f)


# How much faster than Wire.baud, 19200, a port runs: here the DSP's at 38400 and the display's at 115200. At 19200 the App puts a new frame in the
# buffer before the CRC of the last one has left. The other models' ports are all taken as 19200.
SPEED = {"xr60": {"usart2": 2, "usart1": 6}}
TIMER = {"18kpv": 28, "18kpv-2a": 28, "xr60": 28, "gridboss": 30}      # the 5 kHz timer that starts a reply 7 ms after it is ready (RS-485 direction)


class Port:
    speed = 1
    late = False                                # the last byte leaves in this same tick: TC comes again, even if the App clears it after writing the byte

    def __init__(self, wire, name):
        self.w, self.name = wire, name
        self.base, irq = UARTS[name]
        self.vec = 16 + irq
        self.rx, self.tx, self.credit, self.room, self.ready, self.tc = [], [], 0.0, 0.0, 0, True
        u = wire.sim.uc
        u.hook_add(UC_HOOK_MEM_READ, self._sr, begin=self.base, end=self.base + 3)
        u.hook_add(UC_HOOK_MEM_WRITE, self._clear, begin=self.base, end=self.base + 3)
        u.hook_add(UC_HOOK_MEM_READ, self._dr, begin=self.base + 4, end=self.base + 7)
        u.hook_add(UC_HOOK_MEM_WRITE, self._out, begin=self.base + 4, end=self.base + 7)
        u.hook_add(UC_HOOK_MEM_WRITE, self._cr1, begin=self.base + 12, end=self.base + 15)

    def state(self):
        return list(self.rx), list(self.tx), self.credit, float(self.room), self.ready, self.tc, self.late

    def load(self, s):
        self.rx, self.tx, self.credit, self.room, self.ready, self.tc, self.late = list(s[0]), list(s[1]), *s[2:]

    @property
    def baud(self):
        brr = self.w.sim.r32(self.base + 8) & 0xFFFF
        clock = self.w.hclk if self.name == "usart1" else self.w.hclk / 2
        return round(clock / brr) if brr else 0

    def cr1(self):
        return self.w.sim.r32(self.base + 12)

    def _sr(self, uc, *_):
        if self.late and not self.tc:
            self.tc, self.late = True, False
        uc.mem_write(self.base, struct.pack("<I", (TXE if self.room >= 1 else 0) | (TC if self.tc else 0) | (RXNE if self.ready else 0)))

    def _clear(self, uc, _a, _ad, _s, value, _u):
        if not value & TC:
            self.tc = False
            self.pend()

    def _dr(self, uc, *_):
        if self.ready:
            uc.mem_write(self.base + 4, struct.pack("<I", self.rx.pop(0)))
            self.ready -= 1
            self.pend()

    def _out(self, uc, _a, _ad, _s, value, _u):
        self.tx.append((self.w.ticks, value & 0xFF))
        self.room -= 1
        if self.cr1() & 0xC0 == 0x40 and not self.w.sim._exc_depth:
            self.room = 0                       # the first byte, from a task: the App counts it after writing it, so TC must not come before
        self.tc = self.room >= 1
        self.late = self.room >= 1
        self.pend()

    def _cr1(self, uc, _a, _ad, _s, value, _u):
        if self.vec - 16 in self.w.irqs and (value & 0x80 and self.room >= 1 or value & 0x40 and self.tc):
            self.w.sim.pend_irq(self.vec)

    def pend(self):
        c = self.cr1()
        if self.vec - 16 not in self.w.irqs:
            return
        if self.ready and c & 0x20 or c & 0x80 and self.room >= 1 or c & 0x40 and (self.tc or self.late):
            self.w.sim.pend_irq(self.vec)

    def tick(self):
        """as many bytes as fit into one SysTick have arrived, and as many have left"""
        per = self.w.ms * self.w.baud * self.speed / 10000
        if self.room < 1 <= self.room + per:
            self.tc = True
        self.room = min(self.room + per, per + 1)                                       # the fraction of a byte that is left counts for the next tick
        if len(self.rx) > self.ready:
            self.credit += per
            while self.credit >= 1 and self.ready < len(self.rx):
                self.credit -= 1
                self.ready += 1
        else:
            self.credit = 0.0
        self.pend()


class Can:
    """CAN1 (bxCAN) with something on the bus: Wire(..., can=True) has one in place of the idle bus, as `wire.can`. Frames put in `rx` as
    (id, data) arrive, FRAMES at most per SysTick; `tx` collects (ms, id, data) of the ones the App sent. With `connected` False nobody
    acknowledges: a frame stays in its mailbox. Not modelled: errors, bus-off, priority between mailboxes, remote frames."""
    MSR, TSR, RF, IER, BTR, MAIL, FIFO, FILTER, END = 4, 8, 0x0C, 0x14, 0x1C, 0x180, 0x1B0, 0x200, 0x31F
    FRAMES = 4                                                                          # 500 kbit/s: about 0.23 ms each

    def __init__(self, wire):
        self.w, self.name, self.connected = wire, "can1", True
        self.rx, self.tx, self.fifo, self.mail, self.done, self.lost = [], [], ([], []), {}, 0, 0
        self.uc = wire.sim.uc
        self.uc.hook_add(UC_HOOK_MEM_READ, self._read, begin=CAN[0], end=CAN[0] + 0x1FF)
        self.uc.hook_add(UC_HOOK_MEM_WRITE, self._write, begin=CAN[0], end=CAN[0] + 0x1FF)

    def state(self):
        return self.connected, list(self.rx), list(self.tx), [list(f) for f in self.fifo], dict(self.mail), self.done, self.lost

    def load(self, s):
        self.connected, self.rx, self.tx, self.fifo, self.mail, self.done, self.lost = s[0], list(s[1]), list(s[2]), [list(f) for f in s[3]], dict(s[4]), *s[5:]

    def r(self, off):
        return struct.unpack("<I", self.uc.mem_read(CAN[0] + off, 4))[0]

    def w32(self, off, v):
        self.uc.mem_write(CAN[0] + off, struct.pack("<I", v))

    @property
    def bitrate(self):
        b = self.r(self.BTR)
        return self.w.hclk / 2 / ((b & 0x3FF) + 1) / (3 + (b >> 16 & 15) + (b >> 20 & 7))

    def _read(self, _uc, _a, addr, *_):
        off = addr - CAN[0] & ~3
        if off == self.MSR:                                                             # INAK and SLAK follow INRQ and SLEEP
            self.w32(off, 0xC00 | self.r(0) & 3)
        elif off == self.TSR:
            self.w32(off, self.done | sum(1 << 26 + i for i in range(3) if i not in self.mail))
        elif off in (self.RF, self.RF + 4):
            self.w32(off, len(self.fifo[(off - self.RF) // 4]))
        elif self.MAIL <= off < self.FIFO and not off & 15:
            self.w32(off, self.r(off) & ~1 | ((off - self.MAIL) // 16 in self.mail))
        elif self.FIFO <= off < self.FIFO + 32 and self.fifo[(off - self.FIFO) // 16]:
            i, d = self.fifo[(off - self.FIFO) // 16][0]
            self.uc.mem_write(CAN[0] + (off & ~15), struct.pack("<II8s", i << 3 | 4 if i > 0x7FF else i << 21, len(d), d))

    def _write(self, _uc, _a, addr, size, value, _u):
        off, value = addr - CAN[0] & ~3, value << 8 * (addr & 3)
        if off == self.TSR:
            self.done &= ~value
        elif off in (self.RF, self.RF + 4):
            f = self.fifo[(off - self.RF) // 4]
            if value & 0x20 and f:
                f.pop(0)
                self.pend()
        elif self.MAIL <= off < self.FIFO and not off & 15 and value & 1:
            tir, n, d = struct.unpack("<II8s", self.uc.mem_read(CAN[0] + off, 16))
            tir = value if size == 4 else tir & ~0xFFFF | value
            self.mail[(off - self.MAIL) // 16] = tir >> 3 if tir & 4 else tir >> 21, d[:min(n & 15, 8)]

    def _match(self, i):
        """The FIFO that the acceptance filters choose for this id, or None."""
        reg = lambda a: self.r(self.FILTER + a)                                         # noqa: E731
        word = i << 3 | 4 if i > 0x7FF else i << 21
        for n in range(28):
            if reg(0x1C) >> n & 1:
                if reg(4) >> n & 1 or not reg(0x0C) >> n & 1:
                    raise NotImplementedError("filter bank %d isn't one 32-bit mask" % n)
                want, mask = reg(0x40 + 8 * n), reg(0x44 + 8 * n)
                if not (word ^ want) & mask:
                    return reg(0x14) >> n & 1
        return None

    def pend(self):
        for n, irq, bit in ((0, 20, 2), (1, 21, 0x10)):
            if self.fifo[n] and self.r(self.IER) & bit and irq in self.w.irqs:
                self.w.sim.pend_irq(16 + irq)

    def tick(self):
        if self.r(0) & 3 or not self.connected:                                         # still in initialisation or asleep, or alone
            self.rx.clear()
            return
        for i, f in sorted(self.mail.items()):
            self.tx.append((self.w.ticks, *f))
            self.done |= 3 << 8 * i                                                     # finished, and acknowledged
        self.mail.clear()
        for i, d in self.rx[:self.FRAMES]:
            n = self._match(i)
            if n is not None and len(self.fifo[n]) < 3:
                self.fifo[n].append((i, bytes(d)))
            elif n is not None:
                self.lost += 1
        del self.rx[:self.FRAMES]
        self.pend()


# ---- the same in C (modbus_wire_native.h), with sim._st: LXP_SIM_NATIVE=1. Port, Can and Wire above and below are the reference.
_QUEUE, _CAN_QUEUE = 4096, 1024


class _Port(ctypes.Structure):                  # port_t
    _fields_ = ([(n, ctypes.c_double) for n in ("credit", "room", "speed")] + [(n, ctypes.c_int32) for n in "ready tc late irq rx_n rx_used tx_n".split()]
                + [("base", ctypes.c_uint32), ("rx", ctypes.c_uint8 * _QUEUE), ("tx", ctypes.c_uint8 * _QUEUE), ("tx_at", ctypes.c_int64 * _QUEUE),
                   ("w", ctypes.c_void_p)])


class _Frame(ctypes.Structure):                 # can_frame_t
    _fields_ = [("id", ctypes.c_uint32), ("len", ctypes.c_int32), ("data", ctypes.c_uint8 * 8), ("at", ctypes.c_int64)]

    def set(self, i, data):
        self.id, self.len, self.data[:] = i, len(data), bytes(data).ljust(8, b"\0")

    def get(self):
        return self.id, bytes(self.data[:self.len])


class _Can(ctypes.Structure):                   # can_t
    _fields_ = ([(n, ctypes.c_int32) for n in "on connected lost bad_filter rx_n rx_used tx_n".split()]
                + [("done", ctypes.c_uint32), ("fifo_n", ctypes.c_int32 * 2), ("mail_on", ctypes.c_int32 * 3), ("fifo", _Frame * 3 * 2),
                   ("mail", _Frame * 3), ("rx", _Frame * _CAN_QUEUE), ("tx", _Frame * _CAN_QUEUE)])


class _Wire(ctypes.Structure):                  # wire_t
    _fields_ = [("ticks", ctypes.c_int64), ("stop", ctypes.c_int64), ("ms", ctypes.c_double), ("baud", ctypes.c_double), ("irqs", ctypes.c_uint32 * 4),
                ("timer", ctypes.c_int32), ("beats", ctypes.c_int32), ("s", ctypes.c_void_p), ("port", _Port * 5), ("can", _Can)]


def _in(name, conv):
    return property(lambda self: conv(getattr(self.c, name)), lambda self, v: setattr(self.c, name, v))


class NativePort(Port):
    credit, room, ready, tc, speed = _in("credit", float), _in("room", float), _in("ready", int), _in("tc", bool), _in("speed", float)
    late = _in("late", bool)

    def __init__(self, wire, name, c):
        self.w, self.name, self.c = wire, name, c
        self.base, c.irq = UARTS[name]
        self.vec, c.base = 16 + c.irq, self.base
        self.rx, self.tx, self.credit, self.room, self.ready, self.tc, self.late, self.speed = [], [], 0.0, 0.0, 0, True, False, 1

    def into(self):
        n = self.c.rx_n = min(len(self.rx), _QUEUE)
        if n:
            self.c.rx[:n] = self.rx[:n]

    def out(self):
        c = self.c
        if c.rx_used:
            del self.rx[:c.rx_used]
            c.rx_used = 0
        if c.tx_n:
            self.tx += zip(c.tx_at[:c.tx_n], c.tx[:c.tx_n])
            c.tx_n = 0


class NativeCan(Can):
    connected, done, lost = _in("connected", bool), _in("done", int), _in("lost", int)

    def __init__(self, wire, c):
        self.w, self.name, self.c, self.uc = wire, "can1", c, wire.sim.uc
        self.connected, self.rx, self.tx = True, [], []

    @property
    def fifo(self):
        return tuple([f.get() for f in self.c.fifo[n][:self.c.fifo_n[n]]] for n in (0, 1))

    @fifo.setter
    def fifo(self, v):
        for n, frames in enumerate(v):
            self.c.fifo_n[n] = len(frames)
            for to, f in zip(self.c.fifo[n], frames):
                to.set(*f)

    @property
    def mail(self):
        return {i: self.c.mail[i].get() for i in range(3) if self.c.mail_on[i]}

    @mail.setter
    def mail(self, v):
        for i in range(3):
            self.c.mail_on[i] = i in v
            if i in v:
                self.c.mail[i].set(*v[i])

    def into(self):
        n = self.c.rx_n = min(len(self.rx), _CAN_QUEUE)
        for to, f in zip(self.c.rx, self.rx[:n]):
            to.set(*f)

    def out(self):
        c = self.c
        if c.bad_filter:
            raise NotImplementedError("filter bank %d isn't one 32-bit mask" % (c.bad_filter - 1))
        if c.rx_used:
            del self.rx[:c.rx_used]
            c.rx_used = 0
        if c.tx_n:
            self.tx += ((f.at, *f.get()) for f in c.tx[:c.tx_n])
            c.tx_n = 0


class Wire:
    tick = TICK

    def __new__(cls, *a, **k):
        if cls is Wire and os.environ.get("LXP_WIRE_NATIVE", "1") != "0":
            cls = NativeWire
        if issubclass(cls, NativeWire) and os.environ["LXP_SIM_NATIVE"] != "1":
            raise RuntimeError("LXP_SIM_NATIVE=%s: the linked emulators need the ARM's C engine, so leave it unset. The slow Python serial ports, for "
                               "looking into a surprising result, are LXP_WIRE_NATIVE=0" % os.environ["LXP_SIM_NATIVE"])
        return super().__new__(cls)

    def __init__(self, model, ticks=None, path=None, can=False, settings=None, spi=None, prepare=None):
        """settings: what the settings chip holds, spi_flash.mem of an earlier one. spi: an arm_sim.SpiNorFlash in place of a new one with default
        settings. prepare(sim): called before the reset, and before anything is read from the image."""
        path, self.vt = (path, IMAGES[model][1]) if path else image(model)
        if model == "18kpv":
            self.vt = app_start(path, self.vt)
        s = self.sim = ArmSim.from_image(path)
        self.model, self.ticks, self.ms, self.baud, self.hclk, self.irqs = model, 0, 1.0, 19200, 72e6, set()     # irqs: enabled in the controller
        self.timer, self.beats = TIMER.get(model), 0
        if spi:
            s.attach_spi_flash(*BLANK.get(model, ("PA4", 0x40013000)), flash=spi)
        elif model in BLANK:
            s.attach_spi_flash(*BLANK[model])
        else:
            s.attach_config_flash(cs_pin="PA4", spi_base=0x40013000)
        if settings:
            s.spi_flash.mem[:] = settings
        self._bus(s.uc, can)
        if prepare:
            prepare(s)
        for pin in ("PC0", "PC1", "PC2", "PC3"):
            s.set_input(pin, 1)
        s.enable_rtos(interval=self.tick)
        s.enable_systick(interval=self.tick)
        s.w32(0xE000ED08, self.vt)
        self._attach(s.uc, can, s.r32(self.vt + 0x3C) & ~1, s.r32(self.vt + 64 + 4 * self.timer) & ~1 if self.timer else 0)
        for name, speed in SPEED.get(model, {}).items():
            self.ports[name].speed = speed
        self._start()
        self.run(ticks or BOOT.get(model, 1500))

    # NativeWire has its own of these five.
    def _start(self):
        self._go(self.sim.run_reset, max_insn=2_000_000, vector_base=self.vt)
        self.hclk = (self.sim.r32(0xE000E014) + 1) * 1000

    def _step(self, end):
        """Run some time, and not past the tick `end`."""
        self._go(self.sim.run, TICK * 4)

    def _bus(self, u, can):
        if not can:                                                                     # an idle CAN bus
            u.hook_add(UC_HOOK_MEM_READ, lambda uc, a, ad, *_: uc.mem_write(ad & ~3, b"\0" * 4 if ad & ~3 in (CAN[0] + 12, CAN[0] + 16) else b"\xff" * 4) or True,
                       begin=CAN[0], end=CAN[1])
        u.hook_add(UC_HOOK_MEM_READ, lambda uc, *_: uc.mem_write(FLASH_SR, b"\x20\0\0\0") or True, begin=FLASH_SR, end=FLASH_SR + 3)

    def _attach(self, u, can, tick, beat):
        """tick, beat: the handlers of the SysTick and of the timer."""
        u.hook_add(UC_HOOK_MEM_WRITE, self._iser, begin=0xE000E100, end=0xE000E10F)
        self.ports = {n: Port(self, n) for n in UARTS}
        if can:
            self.can = self.ports["can1"] = Can(self)                                   # a port like the others: ticks, and is in the snapshot
        if self.timer:
            u.hook_add(UC_HOOK_CODE, self._beat, begin=beat, end=beat)
        u.hook_add(UC_HOOK_CODE, self._tick, begin=tick, end=tick)

    def _go(self, run, *a, **k):
        run(*a, **k)

    def _iser(self, uc, _a, addr, size, value, _u):
        self.irqs |= {(addr - 0xE000E100) * 8 + i for i in range(8 * size) if value >> i & 1}

    def _beat(self, *_):
        self.beats -= 1
        if self.beats > 0:
            self.sim.pend_irq(16 + self.timer)

    def _tick(self, *_):
        self.ticks += 1
        if self.timer in self.irqs:
            self.beats = 5
            self.sim.pend_irq(16 + self.timer)
        for p in self.ports.values():
            p.tick()

    def run(self, ticks, until=None):
        t0, budget = self.ticks, 4 * ticks + 400                                        # ms: at power-on some Apps keep interrupts off for long
        while self.ticks - t0 < ticks and budget > 0:
            self._step(t0 + ticks)
            budget -= 2
            if until and until():
                return True
        if self.ticks == t0:
            raise RuntimeError("the App has stopped at %#x" % self.sim.uc.reg_read(UC_ARM_REG_PC))
        return False

    def snapshot(self):
        s = self.sim
        return (s.snapshot(), {a: getattr(s, a) for a in RT}, list(s._pending_irqs), self.ticks, bytes(s.spi_flash.mem),
                {n: p.state() for n, p in self.ports.items()})

    def restore(self, snap):
        st, rt, irq, self.ticks, flash, ports = snap
        s = self.sim
        s.restore(st)
        for a, v in rt.items():
            setattr(s, a, v)
        s._pending_irqs = list(irq)
        s.spi_flash.mem[:] = flash
        for n, p in self.ports.items():
            p.load(ports[n])

    # ---- talking
    def send(self, data, port=REGISTER_PORT):
        self.ports[port].rx += list(data)

    def ask(self, data, port=REGISTER_PORT, wait=400):
        """Send it, wait for the line to be quiet (up to `wait` ms without a byte), and return what came back."""
        p = self.ports[port]
        p.tx.clear()
        self.send(data, port)
        self.run(max(1, int(wait / self.ms)), until=lambda: p.tx and not p.rx and self.ticks - p.tx[-1][0] > 12 / self.ms)
        return self.heard(port)

    def heard(self, port=REGISTER_PORT):
        out = bytes(b for _, b in self.ports[port].tx)
        self.ports[port].tx.clear()
        return out

    def read(self, func, reg, n=1, **k):
        r = parse(self.ask(req(func, reg, n), **k))
        return r["words"] if r and "words" in r else r

    def write(self, reg, value, **k):
        return parse(self.ask(req(6, reg, value), **k))


class NativeWire(Wire):
    """Wire with modbus_wire_native.h, 1:1. Only in _go() do rx and tx of the ports move."""
    ticks, ms, baud, beats = _in("ticks", int), _in("ms", float), _in("baud", float), _in("beats", int)
    timer = property(lambda self: self.c.timer or None, lambda self, v: setattr(self.c, "timer", v or 0))

    def __init__(self, *a, **k):
        self.c = _Wire()
        super().__init__(*a, **k)

    @property
    def irqs(self):
        return {i for i in range(128) if self.c.irqs[i // 32] >> i % 32 & 1}

    @irqs.setter
    def irqs(self, v):
        for n in range(4):
            self.c.irqs[n] = sum(1 << i - 32 * n for i in v if i // 32 == n)

    def _bus(self, u, can):
        import arm_sim_native
        lib, self._check = arm_sim_native._lib(), arm_sim_native._ck
        if lib.wire_size() != ctypes.sizeof(_Wire):
            raise RuntimeError("modbus_wire_native.h and _Wire differ")
        lib.wire_attach_bus.argtypes = [ctypes.c_void_p, ctypes.POINTER(_Wire)]
        lib.wire_attach.argtypes = [ctypes.c_void_p, ctypes.POINTER(_Wire), ctypes.c_uint32, ctypes.c_uint32]
        self.lib, self.c.s, self.c.can.on = lib, ctypes.addressof(self.sim._st), can
        self._check(lib.wire_attach_bus(u._uch, self.c))

    def _attach(self, u, can, tick, beat):
        self.ports = {n: NativePort(self, n, self.c.port[i]) for i, n in enumerate(UARTS)}
        if can:
            self.can = self.ports["can1"] = NativeCan(self, self.c.can)
        self._check(self.lib.wire_attach(u._uch, self.c, tick, beat))

    def _start(self):
        """The first ms at TICK, until the SysTick tells the clock."""
        s = self.sim
        s._st.steady = 1
        counters = round_counters(bytes(s.data))
        if len(counters) == 1:                  # in every App of the 18kPV, XR 60 and GridBOSS; the XPs' have none
            s.idle.counter(*counters)
        self._go(s.run_reset, max_insn=20_000, vector_base=self.vt)
        for _ in range(100):
            if s.r32(0xE000E014):
                break
            self._go(s.run, 20_000)
        else:
            raise RuntimeError("the App doesn't start its SysTick")
        self.hclk = (s.r32(0xE000E014) + 1) * 1000
        self.tick = s._tick_interval = int(self.hclk / 1000 / CYCLES[self.model])

    def _step(self, end):
        self.c.stop = end
        self._go(self.sim.run, self.tick * 2)

    def _go(self, run, *a, **k):
        for p in self.ports.values():
            p.into()
        try:
            run(*a, **k)
        finally:
            for p in self.ports.values():
                p.out()


def parse(r):
    """a reply in the dongle's framing, as a dict; None for silence"""
    if not r:
        return None
    out = {"raw": r.hex(), "addr": r[0], "func": r[1], "crc": crc(r[:-2]) == r[-2:]}
    if len(r) < 17 or not out["crc"]:
        return out
    out["sn"] = r[2:12]
    out["reg"] = r[12] | r[13] << 8
    if r[1] & 0x80:
        out["exception"], out["length"] = r[14], len(r)
    elif r[1] in (3, 4):
        out["words"] = list(struct.unpack("<%dH" % (r[14] // 2), r[15:15 + r[14] // 2 * 2]))
    else:
        out["value"] = r[14] | r[15] << 8
    return out


def ports(models):
    for m in models:
        w = Wire(m)
        base = w.snapshot()
        for n, p in w.ports.items():
            w.restore(base)
            w.baud = p.baud or 19200
            a = w.ask(req(4, 0, 2, addr=0), port=n, wait=300)
            b = w.ask(req(4, 0, 2, addr=0), port=n, wait=300)
            print("%-9s %s: %s baud, CR1 %#x, reply %s | %s" % (m, n, p.baud, p.cr1(), a.hex() or "none", b.hex() or "none"), flush=True)
        w.baud = 19200


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "ports":
        ports(sys.argv[2:] or list(IMAGES))
    elif len(sys.argv) == 4 and sys.argv[1] in IMAGES:
        text = " ".join((a.split("*")[0] + " ") * int(a.split("*")[1]) if "*" in a else a for a in sys.argv[3].split())
        body = bytes.fromhex(text)
        w = Wire(sys.argv[1])
        w.baud = w.ports[sys.argv[2]].baud
        print(parse(w.ask(body + crc(body), port=sys.argv[2])))
    else:
        sys.exit(__doc__)
