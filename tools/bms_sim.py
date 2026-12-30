#!/usr/bin/env python3
"""An EG4 battery's BMS firmware booted from reset, with the cell-monitor board and the CAN bus it expects around it.

    python3 tools/bms_sim.py [SECONDS]          # boot it alone on a CAN bus and list the frames it sends

Image: BATT_IN280-Z03T13 (built 2026-02-10), proprietary. BMS_IMAGE names it; the default is in ../lxp-factory. Other images of the
same family (AW280, LL100, LP100) should run too but weren't tried. The WM314 / LA100 / EC100 family is laid out differently and won't.

Nothing is called directly: the firmware runs its own start-up, main loop, timers, interrupt handlers and drivers. Class Bms models what
the chip (HDSC HC32F460) provides: clocks, flash programming, interrupt selection, SysTick, GPIO, four UARTs and the CAN controller.
Class CellBoard is the other end of USART3: the board that measures the cells. Its firmware isn't in the archive, so it is ours: it answers
Modbus reads from `regs`, whose meanings are in docs/86. The front panel, the host RS485 port and other packs aren't connected.
A millisecond is `tick` instructions; the chip has 200,000 cycles. Interrupts don't nest.
"""
import ctypes
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
BMS_IMAGE = os.environ.get("BMS_IMAGE", os.path.join(os.environ.get("LXP_FACTORY_DIR", os.path.join(ROOT, "..", "lxp-factory")),
                                                     "battery-firmware", "BATT_IN280-Z03T13.bin"))
APP, FLASH_SIZE, RAM, RAM_SIZE = 0x20000, 0x80000, 0x1FFF8000, 0x30000
RETENTION = 0x200F0000                         # RAM that a reset keeps
CAN_FRAMES, QUEUE = 1024, 4096
PACK_LINK, HOST, CELLS, PANEL = 0, 1, 2, 3                                              # USART1-4; CELLS is the only one connected


def available():
    """Why this can't run here, or None."""
    try:
        import unicorn                                                                  # noqa: F401
    except ImportError:
        return "needs Unicorn"
    return None if os.path.exists(BMS_IMAGE) else "no image " + BMS_IMAGE


class _Uart(ctypes.Structure):                  # uart_t in bms_sim_native.c
    _fields_ = ([(n, ctypes.c_int64) for n in ("rx_at", "tx_at")]
                + [(n, ctypes.c_int32) for n in "rx_first rx_n tx_n tdr shift overruns".split()]
                + [("tx_ms", ctypes.c_int32 * QUEUE), ("rx", ctypes.c_uint8 * QUEUE), ("tx", ctypes.c_uint8 * QUEUE)])


class _Frame(ctypes.Structure):
    _fields_ = [("id", ctypes.c_uint32), ("ctrl", ctypes.c_uint32), ("data", ctypes.c_uint8 * 8), ("ms", ctypes.c_int64)]


class _State(ctypes.Structure):
    _fields_ = ([(n, ctypes.c_int64) for n in "insns next tick_at ms can_rx_at can_tx_at".split()]
                + [(n, ctypes.c_int32) for n in
                   "tick systick check active masked event reset connected can_first can_n can_rbuf can_lost sent_n".split()]
                + [("pc", ctypes.c_uint32), ("erase", ctypes.c_uint32), ("fp", ctypes.c_uint32 * 17), ("uart", _Uart * 4),
                   ("in", _Frame * CAN_FRAMES), ("rbuf", _Frame * 10), ("sent", _Frame * CAN_FRAMES)]
                + [(n, ctypes.c_void_p) for n in ("mem", "scs", "flash")])


_lib = None


def _native():
    global _lib
    if _lib is None:
        from arm_sim_native import compile_and_load
        lib = compile_and_load("bms_sim_native")
        if lib.bms_state_size() != ctypes.sizeof(_State):
            raise RuntimeError("bms_sim_native.c and _State differ")
        lib.bms_attach.argtypes = [ctypes.c_void_p, ctypes.POINTER(_State)]
        lib.bms_run.argtypes = [ctypes.c_void_p, ctypes.POINTER(_State), ctypes.c_int]
        _lib = lib
    return _lib


def crc(data):
    c = 0xFFFF
    for b in data:
        c ^= b
        for _ in range(8):
            c = c >> 1 ^ 0xA001 if c & 1 else c >> 1
    return struct.pack("<H", c)


class CellBoard:
    """Modbus slave 1: function 3 reads `regs`, function 6 is echoed. Set `silent` to unplug it.

    set() writes what a board would measure, and only the keywords given. It starts as a healthy 16-cell 280 Ah pack at rest."""

    def __init__(self):
        self.regs, self.silent, self.asked, self.buf = [0] * 256, False, [], b""
        self.set(volts=53.28, amps=0, soc=55, soh=98, temps=(24, 25, 26, 27), cycles=77)

    def set(self, volts=None, amps=None, cells=None, soc=None, soh=None, temps=None, cycles=None, capacity=280, warning=None, protection=None,
            fault=None):
        """volts: the pack, and every cell to 1/16 of it; cells: 16 values in mV, and the pack to their sum; amps: positive charges it;
        soc and soh in %; temps: four sensors in C; capacity in Ah; warning, protection, fault: the board's own bit words."""
        r = self.regs
        if cells is not None:
            r[2:18], r[0] = cells, round(sum(cells) / 10)
        elif volts is not None:
            r[2:18], r[0] = [round(volts * 1000 / 16)] * 16, round(volts * 100)
        if soc is not None:
            r[0x18], r[0x15], r[0x25] = soc, round(capacity * soc / 100), capacity * 10
        if temps is not None:
            a, b, c, d = (t & 0xFF for t in temps)
            r[0x21], r[0x22] = a << 8 | b, c << 8 | d
            r[0x12:0x15] = [round(sum(temps) / 4)] * 3
        for i, v in ((1, None if amps is None else round(amps * 100)), (0x17, soh), (0x1E, cycles), (0x1A, warning), (0x1B, protection), (0x1C, fault),
                     (0x24, 16)):
            if v is not None:
                r[i] = v

    def answer(self, data):
        self.buf += data
        out = b""
        while len(self.buf) >= 8:
            f, self.buf = self.buf[:8], self.buf[8:]
            if crc(f[:6]) != f[6:]:
                raise ValueError("the BMS sent the cell board a frame we don't understand: " + f.hex())
            func, reg, n = f[1], *struct.unpack(">HH", f[2:6])
            self.asked.append((func, reg, n))
            if func == 3:
                r = bytes([f[0], 3, 2 * n & 0xFF]) + struct.pack(">%dH" % n, *(v & 0xFFFF for v in self.regs[reg:reg + n]))
                out += r + crc(r)
            elif func == 6:
                out += f
        return b"" if self.silent else out


class Bms:
    REGS = ["PRIMASK", "FPSCR", "SP", "LR", "XPSR"] + ["R%d" % i for i in range(13)] + ["S%d" % i for i in range(32)]

    def __init__(self, image=None, address=1, tick=20000):
        from unicorn import UC_ARCH_ARM, UC_MODE_MCLASS, UC_MODE_THUMB, Uc
        import unicorn.arm_const as c
        self.c, self.board, self.sent, self.address, self.resets = c, CellBoard(), [], address, 0
        self.periph, self.scs = (ctypes.c_uint8 * 0x80000)(), (ctypes.c_uint8 * 0x1000)()
        self.flash = (ctypes.c_uint8 * FLASH_SIZE)(*b"\xff" * FLASH_SIZE)
        s = self.state = _State(tick=tick, tick_at=tick, pc=0, erase=0xFFFFFFFF, connected=1, mem=ctypes.addressof(self.periph),
                                scs=ctypes.addressof(self.scs), flash=ctypes.addressof(self.flash))
        with open(image or BMS_IMAGE, "rb") as h:
            data = h.read()
        ctypes.memmove(ctypes.addressof(self.flash) + APP, data, len(data))
        u = self.uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
        u.ctl_set_cpu_model(c.UC_CPU_ARM_CORTEX_M4)
        u.mem_map(RAM, RAM_SIZE)
        u.mem_map(RETENTION, 0x1000)
        self._check(_native().bms_attach(u._uch, s))
        self._reset()

    def _reset(self):
        """Power-up or a software reset: registers go back, flash and RAM stay. The bootloader isn't in the archive; we go straight to
        the App. The first boot of a new image clears an "updated" flag at 0x7B040 and resets itself, so `resets` is 1 after it."""
        s = self.state
        s.reset = s.active = s.systick = s.can_rbuf = s.can_tx_at = 0
        s.check = 1
        for x in s.uart:
            x.tdr = x.shift = -1
        ctypes.memset(self.periph, 0, len(self.periph))
        ctypes.memset(self.scs, 0, len(self.scs))
        for i in range(144):                                                            # no interrupt source selected
            struct.pack_into("<I", self.periph, 0x5105C + 4 * i, 0x1FF)
        self.periph[0x704A0] = 0x80                                                     # CAN in reset
        # Address switches: PA7 is bit 0 ... PA2 bit 5. 1 is the master, the pack that talks to the inverter. PB1 high: powered on.
        struct.pack_into("<H", self.periph, 0x53800, sum((self.address >> i & 1) << (7 - i) for i in range(6)))
        struct.pack_into("<H", self.periph, 0x53810, 2)
        for r, v in (("PRIMASK", 0), ("XPSR", 1 << 24)):
            self.uc.reg_write(getattr(self.c, "UC_ARM_REG_" + r), v)
        sp, s.pc = struct.unpack_from("<II", self.flash, APP)
        self.uc.reg_write(self.c.UC_ARM_REG_SP, sp)

    @property
    def ms(self):
        return self.state.ms

    def _check(self, err):
        from unicorn import UcError
        if err:
            raise RuntimeError("BMS stopped at %#x (called from %#x): %s" % (self.state.pc, self.uc.reg_read(self.c.UC_ARM_REG_LR), UcError(err)))
        if self.state.reset:
            self.resets += 1
            self._reset()

    @property
    def bitrate(self):
        """What its CAN bit timing register gives with the 8 MHz crystal."""
        seg1, seg2, _, div = self.periph[0x704A8:0x704AC]
        return 8e6 / (div + 1) / (seg1 + 2 + seg2 + 1)

    def save(self):
        return ({n: self.uc.reg_read(getattr(self.c, "UC_ARM_REG_" + n)) for n in self.REGS}, bytes(self.uc.mem_read(RAM, RAM_SIZE)),
                bytes(self.uc.mem_read(RETENTION, 0x1000)), bytes(self.periph), bytes(self.scs), bytes(self.flash), bytes(self.state), self.sent,
                self.address, self.resets, vars(self.board))

    def load(self, saved):
        regs, ram, kept, periph, scs, flash, state, self.sent, self.address, self.resets, board = saved
        self.uc.mem_write(RAM, ram)
        self.uc.mem_write(RETENTION, kept)
        for to, data in ((self.periph, periph), (self.scs, scs), (self.flash, flash)):
            ctypes.memmove(to, data, len(data))
        self.uc.ctl_flush_tb()
        s = self.state
        ctypes.memmove(ctypes.addressof(s), state, len(state))
        s.mem, s.scs, s.flash = (ctypes.addressof(x) for x in (self.periph, self.scs, self.flash))
        for n, v in regs.items():
            self.uc.reg_write(getattr(self.c, "UC_ARM_REG_" + n), v)
        vars(self.board).update(board)

    def read(self, addr, fmt="B"):
        v = struct.unpack("<" + fmt, self.uc.mem_read(addr, struct.calcsize("<" + fmt)))
        return v[0] if len(v) == 1 else v

    # ---- its CAN connector: `sent` collects (ms, id, data) of the frames the bus took
    def send(self, can_id, data):
        s = self.state
        if s.can_n == CAN_FRAMES:
            raise OverflowError("the BMS isn't reading its CAN controller")
        f = getattr(s, "in")[(s.can_first + s.can_n) % CAN_FRAMES]
        f.id, f.ctrl, f.data[:] = can_id, len(data), bytes(data).ljust(8, b"\0")
        s.can_n += 1

    def run(self, ms):
        s, u = self.state, self.state.uart[CELLS]
        for _ in range(ms):
            self._check(_native().bms_run(self.uc._uch, s, 1))
            if u.tx_n:
                for b in self.board.answer(bytes(u.tx[:u.tx_n])):
                    u.rx[(u.rx_first + u.rx_n) % QUEUE] = b
                    u.rx_n += 1
            for x in s.uart:
                x.tx_n = 0
            for f in s.sent[:s.sent_n]:
                self.sent.append((f.ms, f.id, bytes(f.data[:min(f.ctrl & 15, 8)])))
            s.sent_n = 0


def main(a):
    why = available()
    if why:
        sys.exit(why)
    b = Bms()
    b.run(int(float(a[0] if a else 3) * 1000))
    seen = {}
    for ms, i, d in b.sent:
        seen.setdefault(i, []).append((ms, d))
    print("%d ms, %d questions to the cell board, %d CAN frames" % (b.ms, len(b.board.asked), len(b.sent)))
    for i, x in sorted(seen.items()):
        print("  %#05x x%-3d last at %5d ms: %s" % (i, len(x), x[-1][0], x[-1][1].hex(" ")))


if __name__ == "__main__":
    main(sys.argv[1:])
