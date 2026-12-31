#!/usr/bin/env python3
"""The 6000XP's PV controller booted from reset, with two strings of panels and the two boost converters it controls.

    python3 tools/pv_sim.py [VOLTS1 [VOLTS2]]   # alone, with a stand-in for the App: boot, find the best point of the strings, stop

Images: CBAA-1C, CBAA-1E and others, vendor .hex files, proprietary. PV_IMAGE names one; the default is in ../lxp-factory. dsp6k_link.py
joins it to the App, which is the only processor it talks to.

Nothing is called directly: the firmware runs its own start-up, small task switcher, interrupt handlers and control loops. pv_sim_native.c
models what the chip (an STM32G0, Cortex-M0+ at 64 MHz) provides: clocks, SysTick, GPIO, the UART, TIM1, and the ADC that TIM1 triggers at
both ends of each 30 kHz period; the control loop runs after every fourth time. The bootloader isn't run: 1E comes without one.
The panels and the coils are ours. A string gives its short-circuit current up to a knee and delivers most at 85 % of its open-circuit
voltage; each converter is an inductor, a capacitor and a diode, averaged over a period. The bus is a
capacitor that the rest of the inverter keeps from falling below a floor, and from which it takes up to so many watts.
A millisecond is `tick` instructions; the chip has 64,000 cycles. Interrupts don't nest.
"""
import ctypes
import glob
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
try:
    from arm_sim import load_flat
except ImportError:                             # no Unicorn: available() says so
    pass

ARCHIVE = os.path.join(os.environ.get("LXP_FACTORY_DIR", os.path.join(ROOT, "..", "lxp-factory")), "firmware_archive", "PCS", "CBAA")
FLASH, FLASH_SIZE, APP, RAM, RAM_SIZE = 0x08000000, 0x20000, 0x3800, 0x20000000, 0x9000
QUEUE, FRAME = 1024, 50
GPIOA, GPIOB, GPIOC, GPIOD = range(4)


def image(version="1C"):
    """The path of a version's vendor file, or None."""
    return next(iter(sorted(glob.glob(os.path.join(ARCHIVE, "*CBAA-%s*.hex" % version)))), None)


PV_IMAGE = os.environ.get("PV_IMAGE") or image()


def available(path=None):
    """Why this can't run here, or None."""
    try:
        import unicorn                                                                  # noqa: F401
    except ImportError:
        return "needs Unicorn"
    path = path or PV_IMAGE
    return None if path and os.path.exists(path) else "no PV controller image in " + ARCHIVE


class _State(ctypes.Structure):                 # pv_t in pv_sim_native.c
    _fields_ = ([(n, ctypes.c_double * 2) for n in ("voc", "isc")] + [(n, ctypes.c_double) for n in ("bus", "floor", "asked", "takes", "insulation")]
                + [("ntc", ctypes.c_double * 2), ("leak", ctypes.c_double), ("drain", ctypes.c_double), ("joined", ctypes.c_double)] + [(n, ctypes.c_double * 2) for n in ("v", "il", "duty", "joules")]
                + [(n, ctypes.c_int64) for n in "insns next tick_at ms rx_at tx_at adc_at passes end".split()]
                + [(n, ctypes.c_int32) for n in "tick systick pendsv check active event reset on_psp scan".split()]
                + [(n, ctypes.c_int32) for n in "rx_first rx_n tx_n tdr shift overruns".split()]
                + [("pc", ctypes.c_uint32), ("msp", ctypes.c_uint32), ("tx_ms", ctypes.c_int32 * QUEUE), ("rx", ctypes.c_uint8 * QUEUE),
                   ("tx", ctypes.c_uint8 * QUEUE)] + [(n, ctypes.c_void_p) for n in ("mem", "gpio", "scs", "flash")])


_lib = None


def _native():
    global _lib
    if _lib is None:
        from arm_sim_native import compile_and_load
        lib = compile_and_load("pv_sim_native")
        if lib.pv_state_size() != ctypes.sizeof(_State):
            raise RuntimeError("pv_sim_native.c and _State differ")
        lib.pv_attach.argtypes = [ctypes.c_void_p, ctypes.POINTER(_State)]
        lib.pv_run.argtypes = [ctypes.c_void_p, ctypes.POINTER(_State), ctypes.c_int]
        _lib = lib
    return _lib


class PvSim:
    """The controller and what hangs on it. Inputs, all on `state`: voc and isc (V and A of the two strings, open and shorted),
    floor (V that the bus is held at from the other side), takes (W that the other side can use),
    asked (V, the bus that it wants: from 5 V above it takes them all, from 5 V below none), insulation (kOhm from the strings to ground), ntc (what the ADC reads from the two temperature sensors: 3193 is 30 C, 2000 is 92 C).
    Outputs: v and il (V and A of each converter's input), duty, bus (V)."""
    REGS = ["PRIMASK", "SP", "LR", "XPSR", "PSP"] + ["R%d" % i for i in range(13)]

    def __init__(self, path=None, tick=20000):
        from unicorn import UC_ARCH_ARM, UC_MODE_MCLASS, UC_MODE_THUMB, UC_PROT_READ, UC_PROT_WRITE, Uc
        import unicorn.arm_const as c
        self.c, self.resets = c, 0
        self.periph, self.gpio, self.scs = (ctypes.c_uint8 * 0x30000)(), (ctypes.c_uint8 * 0x2000)(), (ctypes.c_uint8 * 0x1000)()
        self.flash = (ctypes.c_uint8 * FLASH_SIZE)(*b"\xff" * FLASH_SIZE)
        s = self.state = _State(tick=tick, tick_at=tick, takes=8000, insulation=1e9, mem=ctypes.addressof(self.periph),
                                gpio=ctypes.addressof(self.gpio), scs=ctypes.addressof(self.scs), flash=ctypes.addressof(self.flash))
        s.isc[:], s.ntc[:] = (12, 12), (3193, 3193)
        data = load_flat(path or PV_IMAGE)
        ctypes.memmove(self.flash, data, len(data))
        u = self.uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
        u.ctl_set_tcg_buffer_size(16 << 20)
        u.ctl_set_cpu_model(c.UC_CPU_ARM_CORTEX_M0)
        u.mem_map(RAM, RAM_SIZE, UC_PROT_READ | UC_PROT_WRITE)
        self._check(_native().pv_attach(u._uch, s))
        self._reset()

    def _reset(self):
        """Power-up. The inputs: PA9 and PC13 high (no overcurrent), PC9 low (the insulation test is fitted), PB9 low (the fan turns), and
        PD2-4 low (board variant 0). What the pins mean is read from the code, not from a board."""
        s = self.state
        s.reset = s.active = s.systick = s.pendsv = s.on_psp = s.scan = 0
        s.check, s.tdr, s.shift = 1, -1, -1
        for x in self.periph, self.gpio, self.scs:
            ctypes.memset(x, 0, len(x))
        self.pin(GPIOA, 9, 1)
        self.pin(GPIOC, 13, 1)
        for r, v in (("PRIMASK", 0), ("XPSR", 1 << 24)):
            self.uc.reg_write(getattr(self.c, "UC_ARM_REG_" + r), v)
        struct.pack_into("<I", self.scs, 0xD08, FLASH + APP)
        sp, s.pc = struct.unpack_from("<II", self.flash, APP)
        s.msp = sp
        self.uc.reg_write(self.c.UC_ARM_REG_SP, sp)

    def pin(self, port, bit, level):
        """Drive an input."""
        at = port * 0x400 + 0x10
        v = struct.unpack_from("<H", self.gpio, at)[0]
        struct.pack_into("<H", self.gpio, at, v | 1 << bit if level else v & ~(1 << bit))

    def out(self, port, bit):
        return self.gpio[port * 0x400 + 0x14 + bit // 8] >> bit % 8 & 1

    @property
    def ms(self):
        return self.state.ms

    @property
    def watts(self):
        """What each string delivers now."""
        return [v * i for v, i in zip(self.state.v, self.state.il)]

    def _check(self, err):
        from unicorn import UcError
        if err:
            raise RuntimeError("the PV controller stopped at %#x (called from %#x): %s"
                               % (self.state.pc, self.uc.reg_read(self.c.UC_ARM_REG_LR), UcError(err)))
        if self.state.reset:
            self.resets += 1
            self._reset()

    def read(self, addr, fmt="B"):
        v = struct.unpack("<" + fmt, self.uc.mem_read(addr, struct.calcsize("<" + fmt)))
        return v[0] if len(v) == 1 else v

    def hear(self, data):
        """Bytes that arrive at its UART."""
        s = self.state
        if s.rx_n + len(data) > QUEUE:
            raise OverflowError("the PV controller isn't reading its UART")
        for b in data:
            s.rx[(s.rx_first + s.rx_n) % QUEUE] = b
            s.rx_n += 1

    def step(self, ms=1):
        """Run, and return what it said."""
        s = self.state
        self._check(_native().pv_run(self.uc._uch, s, ms))
        said, s.tx_n = bytes(s.tx[:s.tx_n]), 0
        return said

    def save(self):
        return ({n: self.uc.reg_read(getattr(self.c, "UC_ARM_REG_" + n)) for n in self.REGS}, bytes(self.uc.mem_read(RAM, RAM_SIZE)),
                bytes(self.periph), bytes(self.gpio), bytes(self.scs), bytes(self.flash), bytes(self.state), self.resets)

    def load(self, saved):
        regs, ram, periph, gpio, scs, flash, state, self.resets = saved
        self.uc.mem_write(RAM, ram)
        for to, data in ((self.periph, periph), (self.gpio, gpio), (self.scs, scs), (self.flash, flash)):
            ctypes.memmove(to, data, len(data))
        self.uc.ctl_flush_tb()
        s = self.state
        ctypes.memmove(ctypes.addressof(s), state, len(state))
        s.mem, s.gpio, s.scs, s.flash = (ctypes.addressof(x) for x in (self.periph, self.gpio, self.scs, self.flash))
        for n, v in regs.items():
            self.uc.reg_write(getattr(self.c, "UC_ARM_REG_" + n), v)


QUESTION = bytes.fromhex("42 01 00 2c 10 00 00 00 00 00 00 00 00 05 00 10 fb 00 00 00")         # on grid, PV allowed, a bus of 434.7 V
BLOCKS = [bytes.fromhex(x) for x in ("00 00 0b 99 c0 00 0b 00 00 00 00 09 5f 00 26", "01 4e 01 03 02 34 01 2c 04 e2 00", "02 04 00 04 00 04 00 04 00 04 00")]


def poll(n):
    """The n-th question of an App that is on grid and wants PV power. Seen from App 12."""
    from modbus_wire import crc
    f = (QUESTION + BLOCKS[n % 3]).ljust(FRAME - 2, b"\0")
    return f + crc(f)[::-1]


def main(a):
    why = available()
    if why:
        sys.exit(why)
    p = PvSim()
    s, said = p.state, b""
    s.voc[:], s.floor, s.asked = (float(a[0] if a else 350), float(a[1] if len(a) > 1 else 300)), 420, 434.7
    for n in range(200):
        p.hear(poll(n))
        said += p.step(100)
        if n % 10 == 9:
            print("%5.1f s  bus %.1f V; strings %s" % (p.ms / 1000, s.bus, ", ".join("%5.1f V %5.2f A %5.0f W" % (v, i, v * i) for v, i in zip(s.v, s.il))))
    at = said.find(b"\x4d\x01\x00\x2c")
    print("%d answers; model %s, version %02X" % (len(said) // FRAME, said[at + 21:at + 25].decode(), said[at + 25]))


if __name__ == "__main__":
    main(sys.argv[1:])
