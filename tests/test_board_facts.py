#!/usr/bin/env python3
"""What hangs on some pins and lines of the 12000XP's ARM -- factory micro-tests.

Each test calls the factory's own functions in tools/emu.py and watches the pins, so the claims in docs/wiring/ and docs/16
can be run again: the clock chip on PB6/PB7, the buzzer on PC5, the fan signals, rapid shutdown (PD8, PD10), the direction
pins of the RS-485 lines, what UART4 asks a meter or the arc board, the protection of the flash, writes to HR 5000-5017,
and Q131 to Q133 of docs/31.
Factory-only: they describe that image, and ours has no code for most of this.

Run (from repo root):
    python3 tests/test_board_facts.py                 # canonical 07 image if present
    python3 tests/test_board_facts.py FACTORY.bin
Or `make test-sim`. Skips cleanly without unicorn / a factory image.
"""
import old_harness  # noqa: F401 -- switched off, see there
import contextlib
import io
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))

from arm_sim_runner import run_tests, Skip                      # noqa: E402

FACTORY_IMAGE = (sys.argv[1] if len(sys.argv) > 1 else None) \
    or os.environ.get("LXP_FACTORY_BIN") \
    or os.path.join(ROOT, "reference", "ceaa-07xx_vE_260214.bin")

# ceaa-07xx: ST's GPIO functions (r0 = port, r1 = pin mask)
SET, RESET, READ = 0x08014fcc, 0x08014fd4, 0x08014fb0
PORTS = {0x40010800: "A", 0x40010c00: "B", 0x40011000: "C", 0x40011400: "D", 0x40011800: "E"}
SETTINGS, STATE, FLAGS = 0x2000c85c, 0x2000d0e4, 0x2000d890
WARNINGS = 0x2000d808 + 4


class Board:
    """The factory image with its pins: .out holds what was last written, .events every write, .level(pin) answers reads."""

    def __init__(self):
        try:
            from emu import Emu
            from unicorn import UC_HOOK_CODE
            from unicorn import arm_const as a
        except Exception:
            raise Skip("needs unicorn")
        if not os.path.exists(FACTORY_IMAGE):
            raise Skip("needs the factory image (%s)" % FACTORY_IMAGE)
        self.e = type("EmuM4", (Emu,), {"CPU": a.UC_CPU_ARM_CORTEX_M4})(FACTORY_IMAGE)
        self.a = a
        self.out, self.events, self.asked = {}, [], []
        self.level = lambda pin: 0
        self.on_out = lambda pin, v: None
        for f in (SET, RESET, READ):
            self.e.uc.hook_add(UC_HOOK_CODE, self._gpio, begin=f, end=f)

    def _gpio(self, uc, addr, size, ud):
        port, mask = PORTS.get(uc.reg_read(self.a.UC_ARM_REG_R0), "?"), uc.reg_read(self.a.UC_ARM_REG_R1) & 0xFFFF
        for n in range(16):
            if mask >> n & 1:
                pin = "P%s%d" % (port, n)
                if addr == READ:
                    self.asked.append(pin)
                    uc.reg_write(self.a.UC_ARM_REG_R0, self.level(pin))
                else:
                    self.out[pin] = int(addr == SET)
                    self.events.append((pin, int(addr == SET)))
                    self.on_out(pin, int(addr == SET))
        uc.reg_write(self.a.UC_ARM_REG_PC, uc.reg_read(self.a.UC_ARM_REG_LR))

    def call(self, fn, *args, count=20_000_000):
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            self.e.call(fn, args, count)
        assert "emu stopped" not in said.getvalue(), said.getvalue()
        return self.e.uc.reg_read(self.a.UC_ARM_REG_R0)

    def put(self, addr, fmt, *v):
        self.e.uc.mem_write(addr, struct.pack("<" + fmt, *v))

    def get(self, addr, fmt):
        v = struct.unpack("<" + fmt, bytes(self.e.uc.mem_read(addr, struct.calcsize("<" + fmt))))
        return v[0] if len(v) == 1 else v

    def bit(self, addr, n, on):
        v = self.get(addr, "I")
        self.put(addr, "I", v | 1 << n if on else v & ~(1 << n))


class ClockChip:
    """An I2C device with registers, on PB6 (clock) and PB7 (data)."""

    def __init__(self, board, address):
        self.b, self.address, self.regs, self.writes, self.addressed = board, address, bytearray(16), [], []
        self.scl = self.sda = 1
        self.bits, self.phase, self.pointer, self.sent = None, "idle", None, 0
        board.on_out, board.level = self.out, lambda pin: self.read() if pin == "PB7" else 0

    def out(self, pin, v):
        if pin == "PB7":
            if self.scl and v != self.sda:
                self.bits, self.phase = (None, "idle") if v else ([], "address")
            self.sda = v
        elif pin == "PB6":
            if v and not self.scl and self.bits is not None:
                self.clock()
            self.scl = v

    def clock(self):
        self.bits.append(self.sda)
        if len(self.bits) < 9:
            return
        value = int("".join(map(str, self.bits[:8])), 2)
        self.bits = []
        if self.phase == "address":
            self.addressed.append(value)
            self.phase = "ignore" if value & 0xFE != self.address else "read" if value & 1 else "pointer"
        elif self.phase == "pointer":
            self.pointer, self.phase = value & 15, "write"
        elif self.phase == "write":
            self.regs[self.pointer] = value
            self.writes.append((self.pointer, value))
            self.pointer = self.pointer + 1 & 15
        elif self.phase == "read":
            self.pointer = self.pointer + 1 & 15

    def read(self):
        n = len(self.bits)                  # how many clocks of this byte have begun; 0: the ninth, the acknowledge
        if n == 0:
            return int(self.phase == "ignore")
        return self.regs[self.pointer] >> (8 - n) & 1 if self.phase == "read" else self.sda


def test_clock_chip_is_a_pcf8563_on_pb6_pb7():
    """The start of the clock chip talks I2C to address 0xa2, and reads BCD time from registers 2 to 8: the PCF8563's layout."""
    b = Board()
    chip = ClockChip(b, 0xA2)
    chip.regs[2:9] = bytes((0x47, 0x36, 0x15, 0x24, 0x03, 0x12, 0x26))          # 2026-12-24 15:36:47, weekday 3
    assert b.call(0x080323ba) == 1
    assert b.get(0x2000d850, "7B") == (47, 36, 15, 24, 12, 26, 3), b.get(0x2000d850, "7B")
    assert set(chip.addressed) == {0xA2, 0xA3}, chip.addressed
    assert {r for r, _ in chip.writes} == {0, 1, 9, 10, 11, 12, 13, 14, 15}, chip.writes
    assert b.get(0x2000db30, "B") & 0x60 == 0


def test_without_clock_chip_the_time_is_2020():
    """No answer: two error bits and 2020-01-01."""
    b = Board()
    ClockChip(b, 0x50)
    assert b.call(0x080323ba) == 0
    assert b.get(0x2000d850, "7B") == (0, 0, 0, 1, 1, 20, 4)
    assert b.get(0x2000db30, "B") & 0x40


def test_clock_chip_is_detected_by_the_level_of_pb7():
    """At the start: PB7 high (the bus's pull-up) means that there is a chip; else the ARM's own RTC is used."""
    for level in (0, 1):
        b = Board()
        b.level = lambda pin: level
        b.call(0x0802e452)
        assert set(b.asked) == {"PB7"} and b.get(FLAGS, "I") >> 6 & 1 == level


def test_buzzer_is_pc5():
    """A held key and a new fault make PC5 go up and down, but only with HR 110 bit 7 (the display's "Buzzer Enable")."""
    for what in ("key", "fault"):
        for enabled in (0, 1):
            b = Board()
            b.bit(SETTINGS + 0x13, 23, enabled)
            if what == "key":
                b.put(0x2000d6f0 + 0x14, "B", 1)
            else:
                b.put(STATE + 0x98, "I", 1 << 5)
            for _ in range(200):
                b.call(0x08017022)
            levels = [v for pin, v in b.events if pin == "PC5"]
            assert len(levels) == 200 and any(levels) == bool(enabled), (what, enabled)
            assert not enabled or 0 in levels
            assert {pin for pin, _ in b.events} == {"PC5"}


def _fans(level):
    b = Board()
    b.level = level
    b.put(SETTINGS + 13, "H", 0)
    for k in (0, 1, 3, 4):
        b.put(0x2000d6f0 + 4 * k, "I", 50 << 1)                 # fans 1, 2, 4 and 5 at 50 %, not just starting
    for _ in range(201):
        b.call(0x08018474)
    return b


def test_fan_signals_are_pc0_pc1_pe10_pe15():
    """A signal that changes is a fan that turns; one that stands still for 200 readings sets warning bit 9."""
    n = {}

    def turning(pin):
        n[pin] = n.get(pin, 0) + 1
        return n[pin] & 1
    b = _fans(turning)
    assert set(b.asked) == {"PC0", "PC1", "PE10", "PE15"}
    assert b.get(WARNINGS, "I") >> 9 & 1 == 0
    for pin, flag in (("PC0", 14), ("PC1", 16), ("PE10", 26), ("PE15", 27)):
        b = _fans(lambda p: 1 if p == pin else turning(p))
        assert b.get(WARNINGS, "I") >> 9 & 1 == 1
        assert b.get(FLAGS, "I") & 0x0C014000 == 1 << flag, pin


def test_rapid_shutdown_is_pd8_and_pd10():
    """PD8 low for ten calls is rapid shutdown: warning bit 6 and PD10 high. The setting "RSD Disable" switches it off."""
    for level, disabled, want in ((0, 0, 1), (1, 0, 0), (0, 1, 0)):
        b = Board()
        b.level = lambda pin: level
        b.bit(SETTINGS + 0x23, 14, disabled)
        for _ in range(12):
            b.call(0x0801ac2c)
            b.call(0x0801acf4)
        assert b.out["PD10"] == want and b.get(WARNINGS, "I") >> 6 & 1 == want, (level, disabled)


def test_rs485_direction_pins():
    """Each sender takes its own pin low, and 7 ticks later its UART's transmit interrupt goes on: UART4 PA15, UART5 PC2."""
    for send, tick, pin, cr1 in ((0x0801c1a0, 0x0801c11e, "PA15", 0x40004c0c), (0x0801bebe, 0x0801be3e, "PC2", 0x4000500c)):
        b = Board()
        b.put(0x20009000, "8B", *range(1, 9))
        assert b.call(send, 0x20009000, 8) == 1
        assert b.events == [(pin, 0)], b.events
        on = []
        for _ in range(8):
            b.call(tick)
            on.append(b.get(cr1, "I") >> 7 & 1)
        assert on == [0] * 6 + [1, 1], (pin, on)


def _ask(high, step=0, status=0, arc=0):
    b = Board()
    b.put(SETTINGS + 13, "H", high)
    b.put(STATE + 0xa1, "B", step)
    b.put(0x2000da68, "H", status)
    b.call(0x0803d96c)
    return bytes(b.e.uc.mem_read(0x2000d2c4, 8))[:6].hex()


def test_uart4_asks_a_meter_or_the_arc_board():
    """HR 1 bit 0 = 1: the arc board's holding registers. 0: a meter's input registers, by the step of the factory's test."""
    assert _ask(1) == "010300000004"
    assert _ask(0) == "010400000012"                            # 9 floats from 0
    assert _ask(0, step=2, status=0x18) == "0104001e0004"       # 2 floats from 30: power factors
    assert _ask(0, step=2, status=0x58) == "010400f00006"       # 3 floats from 240: distortion


def test_uart4_meter_answers_are_floats():
    """Nine big-endian floats: volts, amperes and watts of three phases; the watts of phase 1 become the grid power."""
    b = Board()
    b.put(SETTINGS + 13, "H", 0)
    values = (0.0, 120.5, 121.5, 0.0, 10.25, 11.0, -2500.0, 1.0, 2.0)
    b.e.uc.mem_write(0x20009000, b"\x01\x04\x24" + struct.pack(">9f", *values) + b"\0\0")
    b.call(0x0803da78, 0x20009000, 41)
    assert b.get(0x2000d5cc, "9f") == values
    assert b.get(0x2000d8fc, "i") == -2500


def _pylon(charge, discharge):
    b = Board()
    b.put(0x2000db12, "B", 3)                                   # packs
    b.put(SETTINGS + 11, "H", 2 << 10)                          # HR 0: battery brand 2
    b.put(0x2000c448 + 94, "3H", *charge)
    b.put(0x2000c448 + 102, "3H", *discharge)
    b.put(0x200022b4, "B", 0)
    b.call(0x0803b874, 0x20009000, 0)
    return b.get(0x2000c448 + 100, "H"), b.get(0x2000c448 + 108, "H")


def test_q131_three_pylontech_packs():
    """The charge limit is 3 x the smallest pack's, as with two packs. The discharge limit isn't always."""
    assert _pylon((50, 60, 70), (90, 90, 90)) == (150, 270)
    assert _pylon((60, 60, 60), (90, 40, 90)) == (180, 120)     # the second is the smallest: right
    assert _pylon((60, 60, 60), (90, 90, 40)) == (180, 270)     # the third is: the second's is used
    assert _pylon((25, 60, 60), (40, 90, 90)) == (75, 75)       # the first is: its charge limit is used


def test_hr_5000_writes_go_to_the_batteries():
    """HR 5000-5015 take two percentages each and go out as CAN 0x501 to 0x504, HR 5016/5017 as 0x505 (battery brand 0)."""
    def write(b, reg, value):
        b.put(0x2000db6d, "B", 1)                               # standard Modbus frames
        b.e.uc.mem_write(0x20009000, struct.pack(">BBHHH", 1, 6, reg, value, 0))
        b.call(0x0801f438, 0, 0x20009000, 0x20009200)
        return b.get(0x20009201, "B") == 6
    b = Board()
    b.put(SETTINGS + 11, "H", 0)
    assert write(b, 5005, 0x3228)
    assert not write(b, 5005, 0x3265) and not write(b, 5018, 1)     # 101 %; no such register
    b.call(0x08023434)
    assert b.get(0x2000d774, "I") == 0x502 and b.get(0x2000d774 + 11 + 2, "2B") == (0x28, 0x32)
    b = Board()
    b.put(SETTINGS + 11, "H", 0)
    assert write(b, 5016, 0x1234) and write(b, 5017, 0x5678)
    b.call(0x08023434)
    assert b.get(0x2000d774, "I") == 0x505 and b.get(0x2000d774 + 11, "4B") == (0x34, 0x12, 0x78, 0x56)


def _powers(state, bat, pv, out):
    """What the ARM makes of the DSP's powers (W), off grid, after 20 s of calls: (PV, discharge)."""
    b = Board()
    b.put(STATE + 0xa0, "2B", state, 0)
    b.put(STATE + 8, "H", 2400)                                 # any voltage: it divides by this
    b.put(0x2000ce5c, "2B", state, 4)
    b.put(0x2000ce5c + 24, "i", 10 * bat)
    b.put(0x2000ce5c + 148, "2i", 10 * pv, 0)
    b.put(0x2000ce5c + 100, "i", 10 * out)
    for _ in range(1000):
        b.call(0x08018d44)
    return round(b.get(STATE + 0x28, "I") / 10), round(b.get(STATE + 0x20, "I") / 10)


def test_powers_are_made_to_fit():
    """Q132. Off grid, a battery or PV power that doesn't fit the load is replaced by one that does."""
    assert _powers(0x40, 1200, 0, 1000) == (0, 1200)            # 1.05 to 1.4 times the load: kept
    assert _powers(0x40, 1000, 0, 1000) == (0, 1050)
    assert _powers(0x40, 2000, 0, 1000) == (0, 1400)
    assert _powers(0x80, 0, 1100, 1000)[0] == 1100              # 1.02 to 1.11 times (load + 55 W): kept
    assert _powers(0x80, 0, 900, 1000)[0] == 1076
    assert _powers(0x80, 0, 1500, 1000)[0] == 1171


def test_flash_protection_is_pc4_and_chip_erase():
    """PC4 goes high before an erase and low after it. Q133: the erase of the whole chip sends an address after the command."""
    from unicorn import UC_HOOK_CODE
    for what, want in ((0, "20012345"), (2, "d8012345"), (3, "c7012345")):
        b, sent = Board(), []

        def transfer(uc, addr, size, ud):
            sent.append((uc.reg_read(b.a.UC_ARM_REG_R0) & 0xFF, b.out.get("PA4"), b.out.get("PC4")))
            uc.reg_write(b.a.UC_ARM_REG_R0, 0)
            uc.reg_write(b.a.UC_ARM_REG_PC, uc.reg_read(b.a.UC_ARM_REG_LR))
        b.e.uc.hook_add(UC_HOOK_CODE, transfer, begin=0x0801cb9e, end=0x0801cb9e)
        assert b.call(0x0801c7b2, what, 0x012345) == 1
        assert bytes(v for v, _, _ in sent[:5]).hex() == "06" + want, sent
        assert {cs for _, cs, _ in sent} == {0}
        assert {wp for _, _, wp in sent[:5]} == {1} and b.out["PC4"] == 0


if __name__ == "__main__":
    have = os.path.exists(FACTORY_IMAGE)
    label = "factory=%s" % (os.path.basename(FACTORY_IMAGE) if have else "(none)")
    sys.exit(run_tests("Pins and lines of the 12000XP's ARM", label, globals()))
