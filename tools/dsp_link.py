#!/usr/bin/env python3
"""The 12000XP's ARM and DSP, both booted from reset, talking over their serial link (ARM USART2 <-> DSP SCI-B), with a grid,
a battery and an output that the DSP measures and switches.

    python3 tools/dsp_link.py boot                    # the DSP alone: its telemetry frames
    python3 tools/dsp_link.py link                    # both: frames each way, and the DSP version in HR 10
    python3 tools/dsp_link.py setting HR V1 V2        # write HR over Modbus, list the DSP words that follow it
    python3 tools/dsp_link.py grid VOLTS HZ [MS]      # from on grid at 240 V 60 Hz, change the grid and print what the DSP does
    python3 tools/dsp_link.py battery [SECONDS]       # on grid with BATTERIES=2 EG4 batteries' own firmware (bench.py): frames each way, registers

Images: the DSP's CEAA-xx09 (tools/dsp_hex2bin.py) and the ARM's ceaa-07xx, both proprietary. DSP_IMAGE and ARM_IMAGE name the
files, flat or the vendor's .hex, which can be of other versions (docs/87); the defaults are in reference/, made with
    python3 tools/dsp_hex2bin.py CEAA-xx09_vE_260113.hex reference/CEAA-xx09_vE_260113.bin        and        make factory
Needs Unicorn with the C28x core (tools/dsp_unicorn/README.md, which also has the limits).

Nothing is called directly: each side runs its own start-up, scheduler, interrupt handlers and frame code. Class Dsp models what the
DSP reads: clock status, CAN RAM init, its 1 ms timer, SCI-B, the ADC results the DMA would deliver once per PWM period, the capture
units that time the grid's zero crossings, and GPIO. Set `grid`, `hz`, `battery`, `bus` and so on at any time.
The electrical side is minimal on purpose: the output follows the PWM or, with the bypass relays closed, the grid. The DC bus is a
fixed voltage and nothing draws current, so this tests decisions and timing, not power. No CLA, PV or generator.
Link(bms=N) adds N batteries with their own BMS firmware (bms_sim.py, docs/86), the first on the ARM's CAN1. It needs that image too.
A DSP millisecond is `tick` cycles, and that is the chip's clock: what each instruction costs is counted in the core, from TI's manual, with what it waits for the
pipeline and the flash (tools/dsp_unicorn/README.md). `missed` counts the control loops that the DSP had no time for. To see how much it has
to spare, lower `tick`.

Speed: both sides' peripherals are in C (dsp_link_native.c, arm_sim_native.c, compiled on first use into build/), about 0.25 s of real time
per simulated second, 0.03 s more for each battery. What made it so, for the next processor (measure first; every step was bit-identical):
  - no Unicorn memory hooks: one of them, on any address, slows every load and store. Use I/O pages (uc_mmio_map), or for flash a read-only
    page and UC_HOOK_MEM_WRITE_PROT;
  - registers with side effects, those without, code, and busy data on pages of their own: with a smaller PAGE if need be (Dsp6k: a third less time);
  - map memory that holds no code without UC_PROT_EXEC: stores to an executable page are slow. The core has to honour it, which our patch does;
  - skip idle loops (idle_skip.h: exact, no addresses, any version). 47% of the ARM's instructions and 92% of the batteries'; the DSP never idles;
    what it compares costs too: of a battery's 192 KB only the pages that the firmware has written to, a tenth (bms_sim_native.c: on_ram);
  - no Python in a hook that runs often: one also switches the idle skip off, as whoever watches should see every round;
  - a small buffer for translated code, ctl_set_tcg_buffer_size. The default of 1 GB puts all but the first engine out of reach of direct calls.
Getting on grid takes 11 simulated seconds. prebooted() does it once (on_grid, on_grid_50, off_grid) and keeps the state in build/ (private,
like the images: never commit it); forked() runs each scenario in its own process on a copy of that state, several at once.
"""
import ctypes
import datetime
import fcntl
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
os.environ.setdefault("LXP_SIM_NATIVE", "1")      # the ARM's C engine (arm_sim_native.py)
try:
    from unicorn import Uc, UcError
except ImportError:                             # available() says so
    pass

KNOWN_DSP = os.path.join(ROOT, "reference", "CEAA-xx09_vE_260113.bin")
KNOWN_ARM = os.path.join(ROOT, "reference", "ceaa-07xx_vE_260214.bin")
DSP_IMAGE = os.environ.get("DSP_IMAGE", KNOWN_DSP)
ARM_IMAGE = os.environ.get("ARM_IMAGE", KNOWN_ARM)
from bms_sim import BMS_IMAGE                                                           # noqa: E402
FLASH, STACK, WORDS = 0x80000, 0x400, 0xC0000
# The bootloader starts the App at 0x90008 only if both words are 0xAA. The vendor's files have both. We set them as well, because flat files
# made by dsp_hex2bin.py before 2026-12-30 have the second one in the wrong place.
APP_MARKS = 0x90000, 0x9FFF8
RELAYS = 0x600                                  # in 0x7F09: the two bypass relays, grid to output
MODES = {0: "standby", 1: "fault", 0x10: "on grid", 0x11: "fault, on grid", 0x40: "off grid"}     # IR 0
ARM_SOF, DSP_SOF = b"\x41\x01\x00\x36", b"\x49\x01\x00\x36"
FRAME = 0x3C                                    # bytes, with the CRC (high byte first)
DSP_RXBUF = 0xAD00                              # the DSP's copy of the ARM's frame, one byte per word; in KNOWN_DSP


class OldUnicorn(RuntimeError):
    """The installed Unicorn lacks our unicorn-c28x.patch, or has an older one. Not a reason to skip: nobody would notice."""


def available(*images):
    """Why this can't run here, or None. Without a firmware file that is a reason to skip. With the files, but not the Unicorn to run them on, it
    raises OldUnicorn: skipping then would look like success."""
    for p in images or (ARM_IMAGE, DSP_IMAGE):
        if not os.path.exists(p):
            return "no image " + p
    try:
        import unicorn.c28x_const as c
    except ImportError:
        raise OldUnicorn("The installed Unicorn has no C28x core. Run tools/dsp_unicorn/install.sh (20 s) and try again.") from None
    if not hasattr(c, "UC_C28X_HAS_CYCLES"):    # the newest thing the emulators need from the patch
        raise OldUnicorn("The installed Unicorn is from an older tools/dsp_unicorn/unicorn-c28x.patch. Run tools/dsp_unicorn/install.sh (20 s) and try again.")
    return None


def dsp_flash(path, base=FLASH):
    """The DSP's flash from word `base` on, from a flat file or the vendor's .hex."""
    from arm_sim import is_intel_hex
    if not is_intel_hex(path):
        with open(path, "rb") as h:
            return h.read()
    from dsp_hex2bin import convert
    for byte_addressed in (False, True):                                                # CEAA-xx09 counts words, older ones bytes
        words, _ = convert(path, base, byte_addressed)
        if words and words[0] != 0xFFFF:                                                # the reset code, blank if converted the wrong way
            return struct.pack("<%dH" % len(words), *words)
    raise ValueError("not a DSP image with flash at %#x: %s" % (base, path))


_QUEUE = 8192


class _Object(ctypes.Structure):                # object_t: a CAN message object
    _fields_ = [(n, ctypes.c_uint32) for n in "arb mask ctl".split()] + [("data", ctypes.c_uint8 * 8)]


class _State(ctypes.Structure):                 # dsp_t in dsp_link_native.c
    _fields_ = ([(n, ctypes.c_double) for n in "grid hz battery bus ntc1 ntc2 angle out1 out2 current".split()]
                + [(n, ctypes.c_int64) for n in "ms ticks passes missed cycles".split()]
                + [(n, ctypes.c_int32) for n in "tick power xtal sending wait have byte tx_irq rx_irq edge rx_first rx_n tx_n".split()]
                + [("tx_ms", ctypes.c_int32 * _QUEUE), ("rx", ctypes.c_uint8 * _QUEUE), ("tx", ctypes.c_uint8 * _QUEUE)]
                + [("sync_at", ctypes.c_int64)]
                + [(n, ctypes.c_int32) for n in "plugged can_flag can_lost sync_edge switch_edge".split()] + [("object", _Object * 33)]
                + [(n, ctypes.c_int32) for n in "text_rx_n text_rx_first text_tx_n text_wait text_sending text_tx_irq".split()]
                + [("text_rx", ctypes.c_uint8 * 80), ("text_tx", ctypes.c_uint8 * _QUEUE), ("mem", ctypes.c_void_p)])


_libs = {}


class UnknownImage(RuntimeError):
    """Asks for an address inside a firmware version where we don't know it. A scenario that does so is skipped."""


# For Link.clock() and Link.skip(): RAM addresses in one ARM image. New ones: count_words() finds what counts while something is wrong.
CLOCK = 0x2000D850, 0x2000DBA7                  # second, minute, hour, day, month, year - 2000, weekday (0 = Sunday); half seconds
TIMERS = {                                      # 16-bit words that go up by 1 every 100 ms: (address, where they act, the most they reach in health)
    "battery poll": (0x2000DA26, 600, 0),       # since the last 0x405
    "battery silent": (0x2000DA2A, 600, 15),    # since the last CAN frame of the battery: W000, no permits. For lithium brand 1
}
TIMED_IMAGE = "7a521ccf0d9d39fe5a99"            # ceaa-07xx_vE_260214, the start of its SHA-256


def _native(name="dsp_link_native", state=_State):
    """tools/NAME.c, whose dsp_t is `state`."""
    if name not in _libs:
        from arm_sim_native import compile_and_load
        lib = _libs[name] = compile_and_load(name)
        if lib.state_size() != ctypes.sizeof(state):
            raise RuntimeError("%s.c and its Python structure differ" % name)
        for f in (lib.dsp_run, lib.dsp_passes):
            f.argtypes = [ctypes.c_void_p, ctypes.POINTER(state), ctypes.c_int]
        lib.dsp_attach.argtypes = [ctypes.c_void_p, ctypes.POINTER(state)]
    return _libs[name]


class Dsp:
    """One DSP; its peripherals and the electrical side are in dsp_link_native.c. run(ms) goes on; bytes given to send() arrive on SCI-B,
    the ones it sent are in `tx` as (ms, byte).

    Inputs, free to change while it runs: grid (V rms, L1 to L2), hz, battery (V), bus (V), ntc1 and ntc2 (ADC counts of the heatsink
    sensors, 1500 = 66.7 C, 2500 = 34.0 C), current (A from the battery, negative = charging; only what the sensor says, nothing follows from
    it). `power=False` leaves the ADC and captures out: the fast loop never runs."""
    REGS = ("ST0 ST1 ACC P XT XAR0 XAR1 XAR2 XAR3 XAR4 XAR5 XAR6 XAR7 SP DP PC RPC IER RB STF R0H R1H R2H R3H R4H R5H R6H R7H VECBASE "
            "IFR PIE BUDGET").split()                                                        # BUDGET last: it makes the core look at the PIE
    NATIVE, STATE, MARKS = "dsp_link_native", _State, APP_MARKS
    FIELDS = [n for n, _ in _State._fields_ if n != "mem"]
    PAGE = 4096                                 # bytes, of Unicorn's memory map
    FETCH = 5, 8                                # the flash: wait states as the App sets them (FRDCNTL), words per fetch
    INPUTS = dict(grid=240, hz=60, battery=52, bus=400, ntc1=1500, ntc2=1500, tick=120000)
    FLASH, WORDS, RESET = FLASH, WORDS, FLASH   # the flash's first word, the size of the memory, where it starts

    def __init__(self, image=DSP_IMAGE, power=True, **inputs):
        from unicorn import UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN
        import unicorn.c28x_const as c
        available(image)                        # OldUnicorn, before a compiler error says so less clearly
        self.c, self.tx = c, []
        self.mem = (ctypes.c_uint16 * self.WORDS)()
        self.lib = _native(self.NATIVE, self.STATE)
        self.state = self.STATE(power=power, mem=ctypes.addressof(self.mem), **{**self.INPUTS, **inputs})
        u = self.uc = Uc(UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN)
        u.ctl_set_page_size(self.PAGE)
        u.ctl_set_tcg_buffer_size(64 << 20)                                             # twice as fast (arm_sim.py: _build)
        flash = dsp_flash(image, self.FLASH)
        ctypes.memmove(ctypes.addressof(self.mem) + 2 * self.FLASH, flash, min(len(flash), 2 * (self.WORDS - self.FLASH)))
        for a in self.MARKS:
            self.w(a, 0xAA)
        u.reg_write(c.UC_C28X_REG_SP, STACK)
        u.reg_write(c.UC_C28X_REG_PC, self.RESET)
        u.reg_write(c.UC_C28X_REG_CYCLES, 1 | self.FETCH[0] << 8 | self.FETCH[1] << 16)
        u.reg_write(c.UC_C28X_REG_PIE, 1)
        u.reg_write(c.UC_C28X_REG_BUDGET, 0)
        self._check(self.lib.dsp_attach(u._uch, self.state))

    def __getattr__(self, name):                                                        # the C model's fields are attributes here
        if name in type(self).FIELDS:
            return getattr(self.state, name)
        raise AttributeError(name)

    def __setattr__(self, name, value):
        if name in type(self).FIELDS and name != "tx":
            setattr(self.state, name, value)
        else:
            super().__setattr__(name, value)

    def save(self):
        return {n: self.reg(n) for n in self.REGS}, bytes(self.mem), bytes(self.state), self.tx

    def load(self, saved):
        regs, mem, state, self.tx = saved
        ctypes.memmove(self.mem, mem, len(mem))
        self.uc.ctl_flush_tb()
        ctypes.memmove(ctypes.addressof(self.state), state, len(state))
        self.state.mem = ctypes.addressof(self.mem)
        for n, v in regs.items():
            self.uc.reg_write(getattr(self.c, "UC_C28X_REG_" + n), v)

    # ---- memory, by word address
    def w(self, addr, *words):
        self.mem[addr:addr + len(words)] = words

    def r(self, addr, n=None):
        return tuple(self.mem[addr:addr + n]) if n else self.mem[addr]

    def reg(self, name):
        return self.uc.reg_read(getattr(self.c, "UC_C28X_REG_" + name))

    # ---- what it is doing
    @property
    def bypass(self):
        """The bypass relays are closed: the grid feeds the output."""
        return bool(self.r(0x7F09) & RELAYS)

    @property
    def switching(self):
        """The bridge runs: neither leg's PWM is forced off. On grid it does too, about 0.3 s after the relays close."""
        return not (self.r(0x4049) | self.r(0x4149)) & 15

    @property
    def feeding(self):
        """The output has a source: the grid through the relays, or the bridge."""
        return self.bypass or self.switching

    @property
    def boost(self):
        """How hard the battery converter drives current out of the battery: 0 not at all, 1 fully."""
        return 0 if self.r(0x4449) & 15 else 1 - min(self.r(0x446B) / self.r(0x4463), 1)

    # ---- running
    def send(self, data):
        s = self.state
        if s.rx_n + len(data) > _QUEUE:
            raise OverflowError("the DSP isn't reading its serial port")
        for b in data:
            s.rx[(s.rx_first + s.rx_n) % _QUEUE] = b
            s.rx_n += 1

    def console(self, command, ms=700):
        """A command for the text port (SCI-A, 9600 baud), and what comes back within `ms`: console("Q1"). docs/wiring/DSP-SCI-A-open.md."""
        s, data = self.state, command.encode() + b"\r"
        s.text_rx[:len(data)] = data
        s.text_rx_first, s.text_rx_n, s.text_tx_n = 0, len(data), 0
        self.run(ms)
        return bytes(s.text_tx[:s.text_tx_n]).decode("latin1")

    def _check(self, err):
        if err:
            raise RuntimeError("DSP stopped at %#x (called from %#x): %s" % (self.reg("PC"), self.reg("RPC"), UcError(err)))
        s = self.state
        self.tx += zip(s.tx_ms[:s.tx_n], s.tx[:s.tx_n])
        s.tx_n = 0

    def run(self, ms):
        while ms > 0:                                                                   # in steps, so that `tx` can't overflow
            self._check(self.lib.dsp_run(self.uc._uch, self.state, min(ms, 1000)))
            ms -= 1000

    def passes_(self, n=1):
        """n PWM periods, of about 52 us."""
        self._check(self.lib.dsp_passes(self.uc._uch, self.state, n))


class Link:
    """ARM and DSP on one clock. to_dsp / to_arm: which directions of the wire are connected.

    bms: that many EG4 batteries, each with its own firmware (bms_sim.py: Stack), as `stack`. Their DIP switches say 1, 2 ... The first is `bms`,
    on the ARM's CAN1; `can` = False unplugs that cable. protocol: the CAN protocol set on the batteries. The measuring boards read dsp.battery,
    so that is still the one place to set the voltage; use bms.board.set() for everything else, and for single cells of the first pack, which
    sets dsp.battery too.

    arm, dsp: the firmware files. wire: more for modbus_wire.Wire."""
    can = True
    WAIT = 400                                  # ms that ask() gives it to answer
    MODEL, IMAGES, DSP = "12000xp", (ARM_IMAGE, DSP_IMAGE), Dsp                         # another model: dsp18k_link.py
    BOOT = 500                                  # ms that the ARM is ahead of the DSP
    MODES = MODES
    CELLS = 16                                  # in series in its battery
    BUTTON = "PD8", 0                           # rapid shutdown: the ARM's pin and its level while pressed
    HOLD, RETURN = 2000, 20000                  # within these ms a pressed button has stopped everything; the unit is back after an outage

    def __init__(self, to_dsp=True, to_arm=True, power=True, boot=None, bms=0, protocol=0, arm=None, dsp=None, settings=None, **wire):
        import modbus_wire
        self.mw, self.images = modbus_wire, (arm or self.IMAGES[0], dsp or self.IMAGES[1])
        self.arm = modbus_wire.Wire(self.MODEL, ticks=boot or self.BOOT, path=self.images[0], can=bool(bms), settings=settings, **wire)
        self.dsp, self.to_dsp, self.to_arm = self.DSP(self.images[1], power=power), to_dsp, to_arm
        self.arm.sim.keep_drive_log = False
        self.port, self.sent, self.seen = self.arm.ports["usart2"], [], 0
        self.port.tx.clear()                                                            # what the ARM sent before the DSP had power
        self.stack, self.bms, self.volts, self.inverter = None, None, None, []     # inverter: (ms, id, data) the ARM sent on CAN
        if bms:
            self.stack = self.batteries(bms, protocol)
            self.bms = self.stack.packs[0]

    @staticmethod
    def batteries(n, protocol):
        import bms_sim
        return bms_sim.Stack(range(1, n + 1), protocol)

    def inputs(self):
        """What the ARM's pins are wired to, for a model that has more than Wire sets. Once more after a new `arm`."""

    def grid_returns(self, angle=0, hears=True, within=20000):
        """The grid comes back `angle` degrees further than it would be. Returns (ms until the relays close, degrees that the output was ahead of the
        grid in the cycle before). hears=False: the DSP hears nothing more from the ARM."""
        import cmath
        d, seen = self.dsp, []
        d.angle, d.grid, start = (d.angle + angle / 360) % 1, 240, d.ms
        self.to_dsp = self.to_dsp and hears
        while not d.bypass:
            if d.ms - start > within:
                return None
            seen.append((d.ms, d.out2 - d.out1, d.angle))
            self.run(1)
        last = [(v, a) for ms, v, a in seen if ms > seen[-1][0] - 1000 / d.hz]
        return d.ms - start, math.degrees(cmath.phase(1j * sum(v * cmath.exp(-2j * math.pi * a) for v, a in last)))

    def run(self, ms):
        for n in self.steps(ms):
            self.dsp.run(n)

    def steps(self, ms):
        """run() without the DSP: yields the ms that the caller has to run it for."""
        end = self.dsp.ms + ms
        while self.dsp.ms < end:
            t = self.arm.ticks
            self.arm.run(2)
            self.arm.sim.drive_log = []                                              # with the Python engine it grows by 500 entries a ms
            new = [b for _, b in self.port.tx]
            self.port.tx.clear()
            self.sent += new
            if self.to_dsp:
                self.dsp.send(new)
            yield self.arm.ticks - t
            if self.to_arm:
                self.port.rx += [b for _, b in self.dsp.tx[self.seen:]]
            self.seen = len(self.dsp.tx)
            if self.bms:
                self._battery(self.arm.ticks - t)

    def _battery(self, ms):
        """The battery's share of a step, and the frames of both sides. They arrive up to a step (some ms) late."""
        b, c = self.bms, self.arm.can
        if self.dsp.battery != self.volts:                                              # set there last
            for p in self.stack.packs:
                p.board.set(volts=self.dsp.battery)
        elif round(self.volts * 100) != b.board.regs[0]:                                # or on the board
            self.dsp.battery = b.board.regs[0] / 100
        self.volts = self.dsp.battery
        c.connected = b.state.connected = bool(self.can and c.bitrate == b.bitrate)
        sent, heard = len(b.sent), len(self.inverter)
        self.inverter += [(self.dsp.ms, i, data) for _, i, data in c.tx]
        c.tx.clear()
        for _, i, data in self.inverter[heard:]:
            b.send(i, data)
        self.stack.run(ms)
        if c.connected:
            c.rx += [(i, data) for _, i, data in b.sent[sent:]]

    def until(self, f, limit, step=2):
        """Run until f() is true. Returns the ms it took, or None after `limit`."""
        start = self.dsp.ms
        while not f():
            if self.dsp.ms - start >= limit:
                return None
            self.run(step)
        return self.dsp.ms - start

    def _timed(self):
        from arm_sim import load_flat
        if not hashlib.sha256(load_flat(self.images[0])).hexdigest().startswith(TIMED_IMAGE):
            raise UnknownImage("the clock's and timers' addresses are not known for this ARM image: %s" % self.images[0])
        return self.arm.sim

    def clock(self, when=None):
        """The inverter's date and time (HR 12-14), set to `when` first if given: a datetime, or "HH:MM[:SS]" today. It runs on from there."""
        s = self._timed()
        if isinstance(when, str):
            when = datetime.datetime.combine(self.clock(), datetime.time.fromisoformat(when))
        if when:
            s.wbytes(CLOCK[0], (when.second, when.minute, when.hour, when.day, when.month, when.year - 2000, when.isoweekday() % 7))
            s.wbytes(CLOCK[1], b"\0")
        second, minute, hour, day, month, year = s.rbytes(CLOCK[0], 6)
        return datetime.datetime(2000 + year, month, day, hour, minute, second)

    def skip(self, seconds):
        """Let `seconds` pass for the ARM's clock and TIMERS, and for nothing else: the DSP, the batteries, and filters, averages and energy
        counts stay as they are. A timer that would run out stops half a second short, so what it does can be watched with run(). One that
        something keeps resetting stays where it is: to age the battery's silence, unplug it and run 2 s first."""
        s = self._timed()
        self.clock(self.clock() + datetime.timedelta(seconds=seconds))
        for address, limit, health in TIMERS.values():
            n = int.from_bytes(s.rbytes(address, 2), "little")
            if n > health or not health:
                s.wbytes(address, max(n, min(n + round(seconds * 10), limit - 5)).to_bytes(2, "little"))

    @staticmethod
    def _arm_registers():
        import unicorn.arm_const as c
        return [getattr(c, "UC_ARM_REG_" + n) for n in ["CONTROL", "MSP", "PSP", "PRIMASK", "BASEPRI", "FAULTMASK", "XPSR"]
                + ["R%d" % i for i in range(13)] + ["SP", "LR", "PC"]]

    # The same names as in parallel_link.Cable, for tests that run on either.
    @property
    def unit(self):
        return [self]

    @property
    def master(self):
        return self

    @property
    def ms(self):
        return self.dsp.ms

    def bank(self, volts):
        self.dsp.battery = volts

    def press(self, down=True):
        """The rapid shutdown button."""
        pin, level = self.BUTTON
        self.arm.sim.set_input(pin, level if down else 1 - level)

    def saved(self):
        """Everything needed to go on from here."""
        a = self.arm
        a.sim.drive_log.clear()
        flash, arm = a.sim.spi_flash, a.snapshot()
        arm[0]["ctx"] = [(r, a.sim.uc.reg_read(r)) for r in self._arm_registers()]      # Unicorn's own ARM context has pointers in it
        state = self.images, arm, a.irqs, a.hclk, flash.wel, bytes(flash.cmd), self.dsp.save(), self.sent, self.seen
        if self.bms:
            state += (self.stack.save(), self.volts, self.inverter, self.can)
        return state

    @classmethod
    def restored(cls, state, **more):
        images, arm, irqs, hclk, wel, cmd, dsp, sent, seen, *battery = state
        k = cls(boot=1, bms=len(battery[0][0]) if battery else 0, arm=images[0], dsp=images[1], **more)
        for r, v in arm[0]["ctx"]:
            k.arm.sim.uc.reg_write(r, v)
        arm[0]["ctx"] = k.arm.sim.uc.context_save()
        k.arm.restore(arm)
        k.arm.irqs, k.arm.hclk, k.arm.sim.spi_flash.wel, k.arm.sim.spi_flash.cmd = irqs, hclk, wel, bytearray(cmd)
        k.dsp.load(dsp)
        k.sent, k.seen = sent, seen
        if battery:
            k.stack.load(battery[0])
            k.volts, k.inverter, k.can = battery[1:]
        return k

    def restarted(self, **more):
        """A new one, off and on again, with the settings of this one. The batteries stay on and are the same ones."""
        k = type(self)(arm=self.images[0], dsp=self.images[1], settings=bytes(self.arm.sim.spi_flash.mem), bms=len(self.stack.packs) if self.bms else 0,
                       **more)
        k.stack, k.bms = self.stack, self.bms
        return k

    def ask(self, request, wait=None):
        """A Modbus request at the dongle's port, while both keep running. Asks again once if nothing comes back, as a dongle does: the App misses
        about one in a thousand, when the first byte meets the regular clearing of its idle receive buffer (seen with ceaa-07xx, 0x80274d6)."""
        p = self.arm.ports["usart3"]
        p.tx.clear()
        for _ in range(2):
            self.arm.send(request, "usart3")
            for _ in range((wait or self.WAIT) // 6):
                self.run(6)
                if p.tx and self.arm.ticks - p.tx[-1][0] > 12:
                    break
            if p.tx:
                break
        return self.mw.parse(self.arm.heard("usart3"))

    def read(self, func, reg, n=1):
        r = self.ask(self.mw.req(func, reg, n))
        return r.get("words") if r else None

    def write(self, reg, value):
        r = self.ask(self.mw.req(6, reg, value))
        return bool(r) and r.get("value") == value

    # What it says of itself. Over Modbus, so for any firmware; each takes some ms and is up to about 0.5 s behind. For the moment that something
    # happens, use dsp.bypass, dsp.switching or dsp.feeding.
    @property
    def mode(self):
        """IR 0: a name from MODES, or the number."""
        m = self.read(4, 0)[0]
        return self.MODES.get(m, m)

    def reading(self):
        """Its measurements, in V and Hz. After the output stops, `output` keeps the old voltage for up to 2.5 s."""
        ir, legs = self.read(4, 0, 21), self.read(4, 127, 2)
        return dict(grid=ir[12] / 10, l1=legs[0] / 10, l2=legs[1] / 10, output=ir[20] / 10, battery=ir[4] / 10, hz=ir[15] / 100)


def on_grid(hz=60, bms=0, protocol=0, brand=1, **images):
    """Boot both, let the unit run, and wait until it is on grid: 240 V, a 52 V lead-acid battery, AC First all day.
    bms: instead, that many EG4 lithium batteries with live firmware, and the inverter set to that lithium brand.
    images: arm and dsp, other firmware files."""
    k = Link(bms=bms, protocol=protocol, **images)
    k.dsp.hz = float(hz)
    for pin in ("PC13", "PD8"):                 # the output switch, and the detect input that otherwise blocks running (docs/39)
        k.arm.sim.set_input(pin, 1)
    k.run(300)
    # HR 0 lead-acid: lithium (type 2, brand in bits 10-14) waits for a BMS. HR 21 output on. HR 91 nominal Hz. HR 152/153: AC First 00:00-23:59.
    for reg, v in ((0, 0x82C0 | brand << 10 if bms else 0x99C0), (21, 0x201), (91, hz), (152, 0), (153, 23 | 59 << 8)):
        if not k.write(reg, v):
            raise RuntimeError("HR %d = %#x was refused" % (reg, v))
    if k.until(lambda: k.dsp.bypass and k.mode == "on grid", 14000, 20) is None:
        raise RuntimeError("not on grid after %d ms: mode %s" % (k.dsp.ms, k.mode))
    k.run(1000)
    return k


def on_grid_50():
    return on_grid(50)


def off_grid():
    """on_grid(), then 3 s without a grid: running from the battery, with the Modbus registers caught up."""
    k = prebooted(on_grid)
    k.dsp.grid = 0
    k.run(3000)
    if k.mode != "off grid" or k.dsp.bypass:
        raise RuntimeError("not off grid but %s" % k.mode)
    return k


def prebooted(make=on_grid, cls=Link, **options):
    """make(**options), from build/ if it was done before with the same images, tools and Unicorn. cls: what it returns, with saved() and
    restored(). The files hold the images: keep them private."""
    import unicorn
    name = os.path.splitext(os.path.basename(make.__code__.co_filename))[0]
    name = ".".join([name, make.__name__] + ["%s=%s" % (n, os.path.basename(str(v))) for n, v in sorted(options.items())])
    from arm_sim_native import parts
    known = getattr(cls, "IMAGES", Link.IMAGES)
    images = tuple(options.get(chip, path) for chip, path in zip(getattr(cls, "CHIPS", ("arm", "dsp")), known))
    lib = os.path.join(os.environ.get("LIBUNICORN_PATH") or os.path.join(os.path.dirname(unicorn.__file__), "lib"), "libunicorn.so.2")
    h = hashlib.sha256(repr(images).encode())                                           # the state has their paths
    pv = options.get("pv") or getattr(cls, "PV_IMAGE", None) or ""                      # the 6000XP's third processor
    h.update(os.path.basename(pv).encode())
    # Only what this bench runs, so that a change to one model's files doesn't boot the others again.
    gridboss, bms = getattr(cls, "SOURCES", ()), options.get("bms")
    ours = {"modbus_wire.py", "arm_sim.py", "arm_sim_native.py", "idle_skip.py", *parts("arm_sim_native"), *parts(getattr(cls, "DSP", Dsp).NATIVE)}
    ours = ours.union(gridboss) if gridboss else ours - {"gridboss_native.h"}             # all ARMs are compiled with that file, but only a GridBOSS's uses it
    if bms:
        ours |= {"bms_sim.py", *parts("bms_sim_native")}
    if pv:
        ours |= {"pv_sim.py", *parts("pv_sim_native")}
    base = [sys.modules[c.__module__].__file__ for c in cls.__mro__[1:-1]]                # what a model takes from another
    for p in (*images, __file__, make.__code__.co_filename, *base, *(os.path.join(HERE, n) for n in sorted(ours)), BMS_IMAGE if bms else "", pv, lib):
        if os.path.exists(p):
            with open(p, "rb") as f:
                h.update(f.read())
    path = os.path.join(ROOT, "build", "dsp_link", "%s-%s.state" % (name, h.hexdigest()[:16]))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(os.path.join(os.path.dirname(path), name + ".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)                                                # one process makes it, others wait for it
        if not os.path.exists(path):
            state = make(**options).saved()
            with open(path + ".%d" % os.getpid(), "wb") as h:
                pickle.dump(state, h)
            os.replace(h.name, path)
            for old in glob.glob(os.path.join(os.path.dirname(path), name + "-*.state")):
                if old != path:
                    os.remove(old)
    with open(path, "rb") as h:                                                         # our own file, written just above or earlier
        return cls.restored(pickle.load(h))


def forked(link, scenarios, jobs=None):
    """Run each {name: f(link)} in a child process on its own copy of `link`. Returns {name: (seconds, result, error or None)}."""
    todo, running, out = list(scenarios.items()), {}, {}
    jobs = jobs or int(os.environ.get("JOBS") or os.cpu_count() or 1)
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


def count_words(link, samples=10, step=500):
    """The ARM's 16-bit RAM words that count steadily up or down: {address: (per second, value now)}. For TIMERS, compare a healthy link with one
    where the thing that gets timed is happening."""
    seen, at = [], []
    for _ in range(samples):
        link.run(step)
        seen.append(struct.unpack("<32768H", link.arm.sim.rbytes(0x20000000, 0x10000)))
        at.append(link.arm.ticks)
    out = {}
    for i, v in enumerate(zip(*seen)):
        rate = [(b - a) / (t - s) for a, b, s, t in zip(v, v[1:], at, at[1:])]
        mean = (v[-1] - v[0]) / (at[-1] - at[0])
        if (min(rate) > 0 or max(rate) < 0) and max(abs(r - mean) for r in rate) < abs(mean) / 4:
            out[0x20000000 + 2 * i] = round(mean * 1000, 1), v[-1]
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
        d.run(2500)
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
            now = d.bypass, d.switching
            if now != last:
                print("%5d ms  bypass %s, inverter %s" % (d.ms - t0, "closed" if d.bypass else "open", "switching" if d.switching else "off"))
            last = now
            k.run(2)
        print("%5d ms  %s, %s" % (d.ms - t0, k.mode, k.reading()))
    elif a[:1] == ["battery"] and len(a) < 3:
        import bench
        b = bench.Bench.from_env()
        if not b.batteries or b.inverters > 1:
            sys.exit("needs one inverter and at least one battery")
        k = b.on_grid()
        print(b)
        k.run(int(float(a[1] if len(a) > 1 else 3) * 1000))
        for name, sent in (("battery -> ARM", k.bms.sent), ("ARM -> battery", k.inverter)):
            print("%s, the last of each:" % name)
            for i, (ms, data) in sorted({i: (ms, data) for ms, i, data in sent}.items()):
                print("  %#05x at %6d ms: %s" % (i, ms, data.hex(" ")))
        for reg, n in ((4, 2), (81, 26), (5000, 27)):
            print("IR %d-%d: %s" % (reg, reg + n - 1, k.read(4, reg, n)))
        print("%s, %s" % (k.mode, k.reading()))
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
