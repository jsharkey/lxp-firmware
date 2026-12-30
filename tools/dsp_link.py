#!/usr/bin/env python3
"""The 12000XP's ARM and DSP, both booted from reset, talking over their serial link (ARM USART2 <-> DSP SCI-B), with a grid,
a battery and an output that the DSP measures and switches.

    python3 tools/dsp_link.py boot                    # the DSP alone: its telemetry frames
    python3 tools/dsp_link.py link                    # both: frames each way, and the DSP version in HR 10
    python3 tools/dsp_link.py setting HR V1 V2        # write HR over Modbus, list the DSP words that follow it
    python3 tools/dsp_link.py grid VOLTS HZ [MS]      # from on grid at 240 V 60 Hz, change the grid and print what the DSP does

Images: the DSP's CEAA-xx09 (tools/dsp_hex2bin.py) and the ARM's ceaa-07xx, both proprietary. DSP_IMAGE and ARM_IMAGE name the
flat files; the defaults are in reference/, made with
    python3 tools/dsp_hex2bin.py CEAA-xx09_vE_260113.hex reference/CEAA-xx09_vE_260113.bin        and        make factory
Needs Unicorn with the C28x core (tools/dsp_unicorn/README.md, which also has the limits).

Nothing is called directly: each side runs its own start-up, scheduler, interrupt handlers and frame code. Class Dsp models what the
DSP reads: clock status, CAN RAM init, its 1 ms timer, SCI-B, the ADC results the DMA would deliver once per PWM period, the capture
units that time the grid's zero crossings, and GPIO. Set `grid`, `hz`, `battery`, `bus` and so on at any time.
The electrical side is minimal on purpose: the output follows the PWM or, with the bypass relays closed, the grid. The DC bus is a
fixed voltage and nothing draws current, so this tests decisions and timing, not power. No CLA, PV, generator or CAN traffic.
A DSP millisecond is `tick` instructions, under half the chip's 120,000 cycles. At 40,000 the fast loop misses passes on grid and trips on
harmless steps; `missed` counts them.

Speed: getting on grid takes 11 simulated seconds, minutes of real time. prebooted() does it once and keeps the state in build/ (private,
like the images: never commit it); forked() runs each scenario in its own process on a copy of that state, several at once.
"""
import collections
import glob
import hashlib
import math
import os
import pickle
import select
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
try:
    from unicorn import Uc, UcError, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
except ImportError:                             # available() says so
    pass

DSP_IMAGE = os.environ.get("DSP_IMAGE", os.path.join(ROOT, "reference", "CEAA-xx09_vE_260113.bin"))
ARM_IMAGE = os.environ.get("ARM_IMAGE", os.path.join(ROOT, "reference", "ceaa-07xx_vE_260214.bin"))
FLASH, STACK, NOWHERE = 0x80000, 0x400, 0x3FFFFE
# The bootloader starts the App at 0x90008 only if both words are 0xAA. The image has the first; the second is blank in it,
# presumably written when an update finishes, so a unit in use must have it.
APP_MARKS = 0x90000, 0x9FFF8
SCIB, PIEIER9, INT9_VECTORS = 0x7210, 0xCF2, 0xDC0
TCR2, INT14, INT9 = 0xC14, 1 << 13, 1 << 8
INT4, INT7, PIEIER4, PIEIER7 = 1 << 3, 1 << 6, 0xCE8, 0xCEE
GRID_EDGE, ADC_DONE = 0xD72, 0xDA4              # vectors: eCAP2 (PIE 4.2) and DMA channel 3 (PIE 7.3), which runs the fast loop
TBPRD, ETSEL = 0x4063, 0x40A4                   # PWM 1's half period; bit 11 of ETSEL starts the ADC conversions
CLOCK = 120e6
BYTE = 10                                       # fast-loop passes per serial byte (0.52 ms)
GPIO_DATA = 0x7F00, 0x7F08                      # each with SET, CLEAR and TOGGLE pairs after it
RELAYS = 0x600                                  # in 0x7F09: the two bypass relays, grid to output
MODES = {0: "standby", 0x0101: "fault", 0x1010: "on grid", 0x4040: "off grid"}
ARM_SOF, DSP_SOF = b"\x41\x01\x00\x36", b"\x49\x01\x00\x36"
FRAME = 0x3C                                    # bytes, with the CRC (high byte first)
DSP_RXBUF = 0xAD00                              # the DSP's copy of the ARM's frame, one byte per word


def available():
    """Why this can't run here, or None."""
    try:
        import unicorn.c28x_const                                                       # noqa: F401
    except ImportError:
        return "needs Unicorn with the C28x core (tools/dsp_unicorn)"
    for p in (DSP_IMAGE, ARM_IMAGE):
        if not os.path.exists(p):
            return "no image " + p
    return None


class Dsp:
    """One DSP. step() runs 1 ms; bytes put in `rx` arrive on SCI-B, sent ones are in `tx` as (ms, byte).

    Inputs, free to change while it runs: grid (V rms, L1 to L2), hz, battery (V), bus (V), ntc (ADC counts of the two heatsink
    sensors, 1500 = 66.7 C, 2500 = 34.0 C). `power=False` leaves the ADC and captures out: faster, and the fast loop never runs."""
    STATE = ("grid hz battery bus ntc ms ticks passes missed xtal sending wait have byte tx_irq rx_irq edge cycles angle out1 out2 "
             "rx tx").split()
    REGS = ("ST0 ST1 ACC P XT XAR0 XAR1 XAR2 XAR3 XAR4 XAR5 XAR6 XAR7 SP DP PC RPC IER RB STF R0H R1H R2H R3H R4H R5H R6H R7H VECBASE "
            "PIEVECT IFR").split()

    def __init__(self, image=DSP_IMAGE, tick=50000, power=True):
        from unicorn import UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN
        import unicorn.c28x_const as c
        self.c, self.tick, self.power = c, tick, power
        self.grid, self.hz, self.battery, self.bus, self.ntc = 240.0, 60.0, 52.0, 400.0, (1500, 1500)
        self.ms, self.ticks, self.rx, self.tx = 0, 0, collections.deque(), []
        self.passes, self.missed = 0, 0                                                 # fast-loop passes started, and ones it was too slow for
        self.xtal, self.sending, self.wait, self.have, self.byte = 0, 0, 0, False, 0
        self.tx_irq = self.rx_irq = self.edge = False
        self.cycles, self.angle, self.out1, self.out2 = 0, 0.0, 0.0, 0.0                # time in CPU cycles, grid phase (0-1), output legs (V)
        u = self.uc = Uc(UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN)
        u.mem_map(0, 2 * 0xC0000)
        with open(image, "rb") as h:
            u.mem_write(2 * FLASH, h.read())
        for a in APP_MARKS:
            self.w(a, 0xAA)
        u.reg_write(c.UC_C28X_REG_SP, STACK)
        u.reg_write(c.UC_C28X_REG_PC, FLASH)
        self.on_read(0x5D230, self._xtal)                                               # X1CNT: cleared, then counts to 0x7FF
        self.on_write(0x5D231, lambda v: setattr(self, "xtal", -0x100) if v & 1 else None)
        self.on_read(0x5D216, lambda: self.w(0x5D216, 1))                               # PLL locked
        self.on_read(0x5E714, lambda: self.w(0x5E714, 2))                               # clock comparator: done, no error
        self.on_read(0x48040, lambda: self.w(0x48040, 0x25, 0))                         # CAN-A RAM init done
        self.on_read(SCIB + 4, lambda: self.w(SCIB + 4, self.r(SCIB + 4) & 3 | (0 if self.sending else 0xC0)))
        self.on_read(SCIB + 5, lambda: self.w(SCIB + 5, 0x40 if self.have else 0))
        self.on_read(SCIB + 7, self._take)
        self.on_write(SCIB + 9, self._send)
        for base in (0x7F00, 0x7F08, 0x7F10, 0x7F38):
            for half in (0, 1):
                self.on_write(base + 2 + half, lambda v, a=base + half: self._pins(a, v, True))
                self.on_write(base + 4 + half, lambda v, a=base + half: self._pins(a, v, False))
            for a in range(base + 2, base + 8):                                         # SET, CLEAR and TOGGLE read as 0: the code ORs into them
                self.on_read(a, lambda a=a: self.w(a, 0))
        for cap in (0x5200, 0x5240, 0x5280):                                            # eCAP 1-3: output, grid, generator
            self.on_read(cap, lambda a=cap: self.w(a, self.cycles & 0xFFFF, self.cycles >> 16 & 0xFFFF))
            self.on_write(cap + 0x18, lambda v, a=cap + 0x17: self.w(a, self.r(a) & ~v & 0xFFFF))

    def save(self):
        return {n: self.reg(n) for n in self.REGS}, bytes(self.uc.mem_read(0, 2 * 0xC0000)), {n: getattr(self, n) for n in self.STATE}

    def load(self, state):
        regs, mem, attrs = state
        self.uc.mem_write(0, mem)
        for n, v in regs.items():
            self.uc.reg_write(getattr(self.c, "UC_C28X_REG_" + n), v)
        for n, v in attrs.items():
            setattr(self, n, v)

    @property
    def mode(self):
        """What the DSP's state machine is doing: a name from MODES, or the number."""
        m = self.r(0xADE8)
        return MODES.get(m, m)

    @property
    def bypass(self):
        """The bypass relays are closed: the grid feeds the output."""
        return bool(self.r(GPIO_DATA[1] + 1) & RELAYS)

    def reading(self):
        """The DSP's own measurements, in V and Hz."""
        g, l1, l2, out, bat, f = (self.r(a) for a in (0xABD0, 0xABDF, 0xABE0, 0xABD5, 0xABC6, 0xABF8))
        return dict(grid=g / 10, l1=l1 / 10, l2=l2 / 10, output=out / 10, battery=bat / 100, hz=f / 100)

    # ---- memory, by word address
    def w(self, addr, *words):
        self.uc.mem_write(2 * addr, struct.pack("<%dH" % len(words), *words))

    def r(self, addr, n=None):
        v = struct.unpack("<%dH" % (n or 1), self.uc.mem_read(2 * addr, 2 * (n or 1)))
        return v if n else v[0]

    def reg(self, name):
        return self.uc.reg_read(getattr(self.c, "UC_C28X_REG_" + name))

    def on_read(self, addr, f):
        self.uc.hook_add(UC_HOOK_MEM_READ, lambda *_: f(), begin=2 * addr, end=2 * addr + 1)

    def on_write(self, addr, f):
        self.uc.hook_add(UC_HOOK_MEM_WRITE, lambda _u, _t, _a, _s, v, _d: f(v), begin=2 * addr, end=2 * addr + 1)

    # ---- peripherals
    def _xtal(self):
        self.xtal = min(0x7FF, self.xtal + 0x100)
        self.w(0x5D230, self.xtal, 0)

    def _take(self):
        self.w(SCIB + 7, self.byte)
        self.have = False

    def _send(self, v):
        self.tx.append((self.ms, v & 0xFF))
        self.sending = BYTE

    def _raise(self, bits):
        self.uc.reg_write(self.c.UC_C28X_REG_IFR, self.reg("IFR") | bits)

    def _int9(self, channel):
        """Raise SCI-B's receive (3) or transmit (4) interrupt, if it is enabled and the last one was taken."""
        if not self.r(PIEIER9) >> (channel - 1) & 1 or self.reg("IFR") & INT9:
            return False
        self.uc.reg_write(self.c.UC_C28X_REG_PIEVECT, INT9_VECTORS + 2 * (channel - 1))
        self._raise(INT9)
        return True

    def _pins(self, a, v, on):
        """A write to a GPIO SET or CLEAR register, 16 or 32 bits."""
        for i in range(2 if v >> 16 else 1):
            bits, old = v >> 16 * i & 0xFFFF, self.r(a + i)
            self.w(a + i, old | bits if on else old & ~bits)

    def _output(self, period):
        """The two output legs: the grid through the relays, or the inverter's average voltage through its filter."""
        if self.bypass:
            v = self.grid * math.sqrt(0.5) * math.sin(2 * math.pi * self.angle)
            self.out1, self.out2 = -v, v
            return
        run = self.r(0xB22A) & 1
        leg = [(2 * self.r(p + 0x6B) / period - 1) * self.bus / 2 if run and not self.r(p + 0x49) & 15 else 0 for p in (0x4000, 0x4100)]
        self.out1 += 0.4 * (leg[0] - self.out1)
        self.out2 += 0.4 * (leg[1] - self.out2)

    def _adc(self):
        """Eight results each of ADC A, B and C, twice, as the DMA leaves them. Eight inputs go through a 4-way switch on two pins."""
        x = self.r(GPIO_DATA[1] + 1)
        way = (x >> 11 & 1) * 2 + (x >> 13 & 1)
        k, bus = 10240 / 0x8D2, self.bus * 10240 / 0x538                                # counts per V, AC and DC bus
        line = self.grid * math.sqrt(2) * k * math.sin(2 * math.pi * self.angle)
        o1, o2 = self.out1 * k, self.out2 * k
        a, b, c = [2048] * 8, [2048] * 8, [2048] * 8                                    # the current sensors: no current
        a[1], a[2], a[4] = 2040 + o2 - o1, bus / 2, self.battery * 102400 / 0x6C4
        b[0], b[2], b[3] = 2040 + o2, bus / 2, bus
        c[1], c[6] = 2040 + o1, 2040 + line
        a[6] = (self.ntc[1], 2048 - line / 2, 2048 + o1, 2048)[way]
        b[6] = (2048, 2040 + line / 2, 2048 + o2, 2048)[way]
        b[1] = (2040 + o2 - o1, 2048, self.battery * 6.013 * 10240 / 0x538, 0)[way]     # way 2: the bus seen from the battery's converter
        if way == 2:
            a[5], b[7], c[5] = 0, self.ntc[0], 0
        got = [min(4095, max(0, int(v + 0.5))) for v in a + a + b + b + c + c]
        self.w(0xC000, *got)

    def _go(self, n):
        try:
            self.uc.emu_start(2 * self.reg("PC"), 2 * NOWHERE, count=n)
        except UcError as e:
            raise RuntimeError("DSP stopped at %#x (called from %#x): %s" % (self.reg("PC"), self.reg("RPC"), e)) from e

    def _pass(self):
        """One PWM period: the fast loop's ADC interrupt, then whichever other interrupt is due. PIE takes one at a time."""
        period = self.r(TBPRD)
        if not 2000 < period < 5000:
            period = 3125
        self.cycles += 2 * period
        if int(self.cycles / CLOCK * 1000) != self.ms:
            self.ms += 1
            for a, pin in zip(GPIO_DATA, (0x400, 4)):                                   # two hardware fault inputs, high = no fault
                self.w(a, self.r(a) | pin)
            if self.r(TCR2) & 0x4000:                                                   # timer 2's interrupt is on
                self._raise(INT14)
                self.ticks += 1
        sampling = self.power and self.r(ETSEL) & 0x800
        old, self.angle = self.angle, self.angle + self.hz * 2 * period / CLOCK
        for at, reg, flag in ((0.5, 6, 5), (1.0, 4, 3)):                                # falling and rising zero crossing: CAP2, CAP1
            if old < at <= self.angle and sampling and self.grid > 40:
                t = self.cycles - int((self.angle - at) / self.hz * CLOCK)
                self.w(0x5240 + reg, t & 0xFFFF, t >> 16 & 0xFFFF)
                self.w(0x5257, flag)
                self.edge = True
        self.angle %= 1
        if self.sending:
            self.sending -= 1
            self.tx_irq = not self.sending
        if self.wait:
            self.wait -= 1
        if self.rx and not self.have and not self.wait:
            self.byte, self.have, self.wait, self.rx_irq = self.rx.popleft(), True, BYTE, True
        if sampling:
            self._output(period)
            if self.r(PIEIER7) & 4:
                self._adc()
                if self.reg("IFR") & 0xFFF:
                    self.missed += 1
                else:
                    self.uc.reg_write(self.c.UC_C28X_REG_PIEVECT, ADC_DONE)
                    self._raise(INT7)
                    self.passes += 1
        n = int(self.tick * 2 * period * 1000 / CLOCK)
        if self.edge or self.rx_irq or self.tx_irq:
            self._go(n // 2)
            n -= n // 2
            if not self.reg("IFR") & 0xFFF:
                if self.edge and self.r(PIEIER4) & 2:
                    self.uc.reg_write(self.c.UC_C28X_REG_PIEVECT, GRID_EDGE)
                    self._raise(INT4)
                    self.edge = False
                elif self.rx_irq and self._int9(3):
                    self.rx_irq = False
                elif self.tx_irq and self.r(SCIB + 4) & 1 and self._int9(4):
                    self.tx_irq = False
        self._go(n)

    def step(self):
        ms = self.ms
        while self.ms == ms:
            self._pass()


class Link:
    """ARM and DSP on one clock. to_dsp / to_arm: which directions of the wire are connected."""

    def __init__(self, to_dsp=True, to_arm=True, power=True, boot=500):
        import modbus_wire
        self.mw = modbus_wire
        self.arm = modbus_wire.Wire("12000xp", ticks=boot, path=ARM_IMAGE)
        self.dsp, self.to_dsp, self.to_arm = Dsp(power=power), to_dsp, to_arm
        self.port, self.sent, self.seen = self.arm.ports["usart2"], [], 0

    def run(self, ms):
        end = self.dsp.ms + ms
        while self.dsp.ms < end:
            t = self.arm.ticks
            self.arm.run(2)
            self.arm.sim.drive_log.clear()                                              # grows by 500 entries a ms
            new = [b for _, b in self.port.tx]
            self.port.tx.clear()
            self.sent += new
            if self.to_dsp:
                self.dsp.rx.extend(new)
            for _ in range(self.arm.ticks - t):
                self.dsp.step()
            if self.to_arm:
                self.port.rx += [b for _, b in self.dsp.tx[self.seen:]]
            self.seen = len(self.dsp.tx)

    def until(self, f, limit, step=2):
        """Run until f() is true. Returns the ms it took, or None after `limit`."""
        start = self.dsp.ms
        while not f():
            if self.dsp.ms - start >= limit:
                return None
            self.run(step)
        return self.dsp.ms - start

    @staticmethod
    def _arm_registers():
        import unicorn.arm_const as c
        return [getattr(c, "UC_ARM_REG_" + n) for n in ["CONTROL", "MSP", "PSP", "PRIMASK", "BASEPRI", "FAULTMASK", "XPSR"]
                + ["R%d" % i for i in range(13)] + ["SP", "LR", "PC"]]

    def save(self, path):
        """Everything needed to go on from here, in a file. It holds the images: keep it private."""
        a = self.arm
        a.sim.drive_log.clear()
        flash, arm = a.sim.spi_flash, a.snapshot()
        arm[0]["ctx"] = [(r, a.sim.uc.reg_read(r)) for r in self._arm_registers()]      # Unicorn's own ARM context has pointers in it
        state = arm, a.irqs, a.hclk, flash.wel, bytes(flash.cmd), self.dsp.save(), self.sent, self.seen
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".%d" % os.getpid(), "wb") as h:
            pickle.dump(state, h)
        os.replace(h.name, path)

    @classmethod
    def load(cls, path):
        with open(path, "rb") as h:                                                     # our own file, written by save()
            arm, irqs, hclk, wel, cmd, dsp, sent, seen = pickle.load(h)
        k = cls(boot=1)
        for r, v in arm[0]["ctx"]:
            k.arm.sim.uc.reg_write(r, v)
        arm[0]["ctx"] = k.arm.sim.uc.context_save()
        k.arm.restore(arm)
        k.arm.irqs, k.arm.hclk, k.arm.sim.spi_flash.wel, k.arm.sim.spi_flash.cmd = irqs, hclk, wel, bytearray(cmd)
        k.dsp.load(dsp)
        k.sent, k.seen = sent, seen
        return k

    def ask(self, request, wait=400):
        """A Modbus request at the dongle's port, while both keep running."""
        p = self.arm.ports["usart3"]
        p.tx.clear()
        self.arm.send(request, "usart3")
        for _ in range(wait // 6):
            self.run(6)
            if p.tx and self.arm.ticks - p.tx[-1][0] > 12:
                break
        return self.mw.parse(self.arm.heard("usart3"))

    def read(self, func, reg, n=1):
        r = self.ask(self.mw.req(func, reg, n))
        return r.get("words") if r else None

    def write(self, reg, value):
        r = self.ask(self.mw.req(6, reg, value))
        return bool(r) and r.get("value") == value


def on_grid(hz=60):
    """Boot both, let the unit run, and wait until it is on grid: 240 V, a 52 V lead-acid battery, AC First all day."""
    k = Link()
    k.dsp.hz = float(hz)
    for pin in ("PC13", "PD8"):                 # the output switch, and the detect input that otherwise blocks running (docs/39)
        k.arm.sim.set_input(pin, 1)
    k.run(300)
    # HR 0 lead-acid: lithium waits for a BMS. HR 21 output on. HR 91 nominal Hz. HR 152/153: AC First 00:00-23:59.
    for reg, v in ((0, 0x99C0), (21, 0x201), (91, hz), (152, 0), (153, 23 | 59 << 8)):
        if not k.write(reg, v):
            raise RuntimeError("HR %d = %#x was refused" % (reg, v))
    if k.until(lambda: k.dsp.mode == "on grid", 14000, 20) is None:
        raise RuntimeError("not on grid after %d ms: mode %s" % (k.dsp.ms, k.dsp.mode))
    k.run(1000)
    return k


def on_grid_50():
    return on_grid(50)


def prebooted(make=on_grid):
    """make(), from build/ if it was done before with the same images, tools and Unicorn."""
    import unicorn
    lib = os.path.join(os.environ.get("LIBUNICORN_PATH") or os.path.join(os.path.dirname(unicorn.__file__), "lib"), "libunicorn.so.2")
    h = hashlib.sha256()
    for p in (DSP_IMAGE, ARM_IMAGE, __file__, os.path.join(HERE, "modbus_wire.py"), os.path.join(HERE, "arm_sim.py"), lib):
        if os.path.exists(p):
            with open(p, "rb") as f:
                h.update(f.read())
    path = os.path.join(ROOT, "build", "dsp_link", "%s-%s.state" % (make.__name__, h.hexdigest()[:16]))
    if not os.path.exists(path):
        make().save(path)
        for old in glob.glob(os.path.join(os.path.dirname(path), make.__name__ + "-*.state")):
            if old != path:
                os.remove(old)
    return Link.load(path)


def forked(link, scenarios, jobs=None):
    """Run each {name: f(link)} in a child process on its own copy of `link`. Returns {name: (seconds, result, error or None)}."""
    todo, running, out = list(scenarios.items()), {}, {}
    jobs = jobs or os.cpu_count() or 1
    sys.stdout.flush()
    while todo or running:
        while todo and len(running) < jobs:
            name, f = todo.pop(0)
            r, w = os.pipe()
            pid = os.fork()
            if not pid:
                os.close(r)
                t = time.time()
                try:
                    got = f(link), None
                except BaseException as e:                                              # noqa: BLE001 -- the parent reports it
                    got = None, "%s: %s" % (type(e).__name__, e)
                with os.fdopen(w, "wb") as h:
                    pickle.dump((time.time() - t, *got), h)
                os._exit(0)
            os.close(w)
            running[r] = name, pid
        for r in select.select(list(running), [], [])[0]:
            name, pid = running.pop(r)
            with os.fdopen(r, "rb") as h:
                data = h.read()
            os.waitpid(pid, 0)
            out[name] = pickle.loads(data) if data else (0, None, "the child died")
    return out


def frames(data, sof):
    """The complete frames in a byte stream whose CRC is right."""
    import modbus_wire
    data, out, i = bytes(data), [], 0
    while (i := data.find(sof, i)) >= 0:
        f = data[i:i + FRAME]
        if len(f) == FRAME and modbus_wire.crc(f[:-2]) == f[:-3:-1]:
            out.append(f)
            i += FRAME
        else:
            i += 1
    return out


def followers(link, reg, values, settle=1300):
    """Write each value and let it settle. Returns {DSP word: its values} for the RAM words that hold each value or a fixed multiple
    of it, and {(block, offset): its values} for the bytes of the ARM's frames that differ between the values."""
    seen, sent = [], []
    for v in values:
        if not link.write(reg, v):
            raise RuntimeError("HR %d = %d was refused" % (reg, v))
        link.run(150)
        start = len(link.sent)
        link.run(settle)
        sent.append({f[0x14]: f[:-2] for f in frames(link.sent[start:], ARM_SOF)})
        looks = []
        for _ in range(3):
            looks.append(link.dsp.r(0, 0x800) + link.dsp.r(0x8000, 0x8000))
            link.run(40)
        seen.append(looks)
    out = {}
    for i in range(len(seen[0][0])):
        got = [{s[i] for s in looks} for looks in seen]
        if all(len(g) == 1 for g in got):
            g = [x.pop() for x in got]
            k = g[0] // values[0] if values[0] else 0
            a = i if i < 0x800 else i + 0x7800
            if k and all(x == k * v for x, v in zip(g, values)) and not DSP_RXBUF <= a < DSP_RXBUF + 0x40:
                out[a] = g
    moved = {(b, i): [f[b][i] for f in sent] for b in set.intersection(*map(set, sent)) for i in range(FRAME - 2)
             if len({f[b][i] for f in sent}) > 1}
    return out, moved


def main(a):
    why = available()
    if why:
        sys.exit(why)
    t = time.time()
    if a == ["boot"]:
        d = Dsp()
        while d.ms < 2500:
            d.step()
        f = frames([b for _, b in d.tx], DSP_SOF)
        print("%d ms, %d ticks, %d good frames, tags %s" % (d.ms, d.ticks, len(f), sorted({x[0x14] for x in f})))
    elif a == ["link"]:
        k = Link()
        k.run(2500)
        for name, data, sof in (("ARM -> DSP", k.sent, ARM_SOF), ("DSP -> ARM", [b for _, b in k.dsp.tx], DSP_SOF)):
            f = frames(data, sof)
            print("%s: %d good frames, blocks %s" % (name, len(f), sorted({x[0x14] for x in f})))
        print("HR 7-10:", ["%#06x" % x for x in k.read(3, 7, 4)])
    elif len(a) in (3, 4) and a[0] == "grid":
        k = prebooted()
        d, last, t0 = k.dsp, None, k.dsp.ms
        print("ready after %.0f s" % (time.time() - t))
        d.grid, d.hz = float(a[1]), float(a[2])
        while d.ms - t0 < int(a[3] if len(a) > 3 else 1000):
            now = d.mode, d.bypass
            if now != last:
                print("%5d ms  %-9s bypass %-6s %s" % (d.ms - t0, d.mode, "closed" if d.bypass else "open", d.reading()))
            last = now
            k.run(2)
        print("%5d ms  %-9s %s" % (d.ms - t0, d.mode, d.reading()))
    elif len(a) >= 4 and a[0] == "setting":
        k = Link()
        k.run(1200)
        v = [int(x) for x in a[2:]]
        got, moved = followers(k, int(a[1]), v)
        print("HR %s = %s:" % (a[1], v), ", ".join("%#x = %s" % x for x in got.items()) or "no DSP word follows it")
        print("blocks the ARM sent:", sorted({x[0x14] for x in frames(k.sent, ARM_SOF)}))
        print("frame bytes that changed (block 9 changes by itself):", ", ".join("%d@%#x = %s" % (*x, y) for x, y in sorted(moved.items())) or "none")
    else:
        sys.exit(__doc__)
    print("%.0f s" % (time.time() - t))


if __name__ == "__main__":
    main(sys.argv[1:])
