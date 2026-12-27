#!/usr/bin/env python3
"""
Runs the settings that the 18kPV got after App 0x1B in the factory App 0x2A (read-only RE tool).

    REGVER_DIR=... python3 tools/regs18k2a.py [limits] [linked] [weekly] [windows] [quick] [password] [selftest]
                         [readings] [offline] [meterct] [firststart] [types]

With no argument it runs everything, in about 10 seconds. $REGVER_DIR is laid out as for tools/regver.py and must hold
img/, refs/ and dec/ of lux0860 (App 0x1B, whose handlers are the starting point) and lux1452 (App 0x2A). The images
are proprietary: keep that directory outside the repo.

    limits    what func 0x06 accepts at HR 225-280, 335-375, 1000-1022 and 1100-1119, and the default
    linked    which other setting moves those limits
    weekly    func 0x10 at HR 500-723: the accepted values, where each word reads back, and the schedule in use
    windows   AC charge, charge first, forced discharge, smart load and off-grid mode in window 1, 2, 3 and between them,
              with the SOC and the voltage where each starts and stops
    quick     HR 233 b0 and HR 234: the countdown, IR 210 and the end
    password  HR 225 against a number typed on the LCD
    selftest  HR 263 and IR 1000-1026
    readings  IR 210, 231, 232, 240 and 252-255 from the variables behind them
    offline   HR 229 with HR 226 b6: how long without a Modbus request until the unit goes to standby
    meterct   func 0x10 at HR 248-251: the accepted values, and the answer at each stage of passing them to the meter
    firststart  HR 264-266: filled from the clock when blank
    types     HR 120 bits 1-3: when AC charge starts, inside a window and outside all of them, for each value

The battery, clock and mode variables are written to RAM and each scheduler task is called by itself. So the
decisions are the factory's, but what the DSP does with them is not part of this.
"""
import struct
import sys

import regver

APP = "lux1452"
FUNC16, IR_BANK = 0x08047CB8, 0x0806D170
AC_CHARGE, CHARGE_FIRST, DISCHARGE, SMART_LOAD, OFF_GRID = 0x0805F30C, 0x0805EB84, 0x0805E398, 0x08060E38, 0x0806AA9C
SELF_TEST, LCD_INPUT, WATCHDOG, BOOT_CHECK = 0x0806AD34, 0x0805859C, 0x0806AB98, 0x0801ED18
FRAME16, IR_OUT = 0x20001000, 0x20003000       # free RAM while a task runs alone
MINUTE, HOUR, DAY = 0x2000EF89, 0x2000EF8A, 0x2000F563
SOC, VBAT, BMS_FLAGS, STATE = 0x2000F58B, 0x2000F40E, 0x2000F28C, 0x2000F290
QUICK, MINUTES, SECONDS = 0x2000DD5C, 0x2000DD5E, 0x2000F45E
TIMES = [h | m << 8 for h, m in ((1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, 0))]      # 1-2 h, 3-4 h, 5-6 h
LADDER = sorted({0, 1, 2, 3, 4, 5, 7, 10, 15, 16, 20, 25, 30, 40, 50, 60, 80, 99, 100, 101, 127, 128, 200, 255, 256, 300, 400, 450, 500, 540,
                 560, 590, 600, 1000, 2000, 3000, 5000, 6000, 9999, 10000, 15127, 0x8000, 0xFFFF})


class App:
    def __init__(self):
        self.bench = regver.Bench(regver.find(APP))
        self.sim = self.bench.sim
        self.clean = self.bench.snap

    def reset(self):
        self.bench.snap = self.clean

    def get(self, reg):
        """read one register. It writes over RAM, so go back to the snapshot after it."""
        self.sim.restore(self.bench.snap)
        value = self.bench.read(reg)
        self.sim.restore(self.bench.snap)
        return value

    def try_(self, reg, value):
        return self.bench.write(reg, value)

    def put(self, *pairs):
        for reg, value in pairs:
            if not self.try_(reg, value):
                raise SystemExit(f"HR {reg} = {value} was refused")
            self.bench.snap = self.sim.snapshot()

    def put16(self, reg, words, keep=True):
        s, n = self.sim, len(words)
        s.restore(self.bench.snap)
        old = bytes(s.rbytes(FRAME16, 80))
        body = bytes([1, 16]) + b"0123456789" + struct.pack("<HHB", reg, n, 2 * n) + struct.pack(f"<{n}H", *words)
        s.wbytes(FRAME16, body.ljust(80, b"\0"))
        s.wbytes(self.bench.flag, b"\0")
        s.call(FUNC16, (FRAME16,))
        s.wbytes(FRAME16, old)
        good = s.rbytes(self.bench.flag, 1)[0] != 1
        if good and keep:
            self.bench.snap = s.snapshot()
        return good

    def u16(self, addr):
        return struct.unpack("<H", self.sim.rbytes(addr, 2))[0]

    def ir(self, start, count):
        self.sim.call(IR_BANK, (start, IR_OUT, 0))
        return struct.unpack(f"<{count}H", self.sim.rbytes(IR_OUT, 2 * count))

    def at(self, hour, minute=30, day=None):
        """back to the snapshot, with the clock set and the battery reporting"""
        s = self.sim
        s.restore(self.bench.snap)
        s.wbytes(MINUTE, bytes([minute, hour]))
        s.wbytes(BMS_FLAGS, b"\0\0")
        if day is not None:
            s.wbytes(DAY, bytes([day]))

    def sweep(self, task, flag, hour, volts=False, down=False, day=None):
        """the SOC (or 0.1 V) values where the task's go flag changes"""
        self.at(hour, day=day)
        s, out, last = self.sim, [], None
        for x in list(range(380, 620) if volts else range(102))[::-1 if down else 1]:
            if volts:
                s.wbytes(VBAT, struct.pack("<h", x))
            else:
                s.wbytes(SOC, bytes([x]))
            for _ in range(3):
                s.call(task, ())
            on = s.rbytes(flag, 1)[0]
            if on != last:
                out.append(f"{'on' if on else 'off'} from {x}")
                last = on
        return ", ".join(out)


def spans(accepts):
    """the accepted runs, with their edges found by halving between the steps of the ladder"""
    seen = {v: accepts(v) for v in LADDER}
    for lo, hi in zip(LADDER, LADDER[1:]):
        while hi - lo > 1 and seen[lo] != seen[hi]:
            mid = (lo + hi) // 2
            seen[mid] = accepts(mid)
            lo, hi = (mid, hi) if seen[mid] == seen[lo] else (lo, mid)
    runs = []
    for v in sorted(seen):
        if seen[v] and runs and runs[-1][2]:
            runs[-1][1] = v
        elif seen[v]:
            runs.append([v, v, True])
        elif runs:
            runs[-1][2] = False
    return ", ".join(f"{a}-{b}" if a != b else str(a) for a, b, _ in runs) or "refused"


CLOCK = {238, 239, *range(256, 260), *range(269, 275), *range(370, 376)}


def limits(app):
    for reg in [*range(225, 281), *range(335, 353), 355, *range(370, 376), *range(1000, 1023), *range(1100, 1120)]:
        if reg in CLOCK:
            right = all(app.try_(reg, h | m << 8) for h in range(24) for m in (0, 1, 30, 59))
            wrong = any(app.try_(reg, h | m << 8) for h, m in ((24, 0), (0, 60), (255, 0), (0, 255), (23, 60), (24, 59)))
            text = "every time 0:00-23:59" if right and not wrong else "OTHER"
        elif reg in (279, 280):                                         # only the low byte is looked at
            text = spans(lambda v, r=reg: v < 256 and app.try_(r, v)) + (" (high byte ignored)" if app.try_(reg, 0x1214) else "")
        else:
            text = spans(lambda v, r=reg: app.try_(r, v))
        if reg >= 500:
            print(f"HR {reg}: {text}")
            continue
        before = app.get(reg)
        stored = [v for v in (1, 50, 100, 450, 550) if app.try_(reg, v) and app.bench.read(reg) == v]
        print(f"HR {reg}: {text}; default {before}{'' if stored or text == 'refused' else '; not stored as sent'}")


def linked(app):
    pairs = [(279, 125), (345, 254), (345, 347), (347, 254), (347, 345), (349, 351), (351, 349)]
    for reg, other in pairs:
        own = app.get(other)
        value = {349: 30, 351: 30, 125: 10, 254: 30, 345: 470, 347: 500}[other]
        app.reset()
        app.put((other, value))
        edge = [v for v in range(101 if reg == 279 else 700) if app.try_(reg, v)]
        print(f"HR {reg} with HR {other} = {value} (default {own}): {edge[0]}-{edge[-1]}")
    app.reset()


def day(power, soc, volts, start, end, second=(0, 0, 0, 0, 0)):
    power2, soc2, volts2, start2, end2 = second
    return [power | soc << 8, volts, start, end, power2 | soc2 << 8, volts2, start2, end2]


def weekly(app):
    good = {"AC charge": (500, day(30, 80, 560, TIMES[0], TIMES[1], (20, 60, 550, TIMES[2], TIMES[3]))),
            "charge first": (556, day(30, 80, 560, TIMES[0], TIMES[1], (20, 60, 550, TIMES[2], TIMES[3]))),
            "forced discharge": (612, day(30, 20, 480, TIMES[0], TIMES[1], (20, 40, 470, TIMES[2], TIMES[3]))),
            "peak shaving": (668, day(30, 80, 560, TIMES[0], TIMES[1], (20, 60, 550, TIMES[2], TIMES[3])))}
    for name, (base, words) in good.items():
        def one(index, make, w=words, b=base):
            return lambda v: v == make(v)[1] and app.put16(b, [make(v)[0] if i == index else x for i, x in enumerate(w)], keep=False)
        print(f"{name} (HR {base}): power {spans(one(0, lambda v, w=words: (w[0] & 0xFF00 | v & 0xFF, v & 0xFF)))}, "
              f"SOC {spans(one(0, lambda v, w=words: (w[0] & 0xFF | (v & 0xFF) << 8, v & 0xFF)))}, voltage {spans(one(1, lambda v: (v, v)))}")
    base, words = good["AC charge"]
    print("all zero:", app.put16(base, [0] * 8, False), "| start after end:", app.put16(base, day(30, 80, 560, TIMES[1], TIMES[0]), False),
          "| second period 0:00-0:00:", app.put16(base, day(30, 80, 560, *TIMES[:2]), False), "| 7 registers:", app.put16(base, words[:7], False),
          "| one register:", app.try_(base, 0), "| at 501:", app.put16(501, words, False))
    for name, (base, words) in good.items():
        app.reset()
        app.put16(base + 8, day(11, 91 if base != 612 else 33, 555, 4 | 7 << 8, 5 | 8 << 8, (12, 92 if base != 612 else 34, 554, 6 | 9 << 8, 10 | 13 << 8)))
        app.sim.restore(app.bench.snap)
        first = 500 if base < 612 else 612
        app.sim.call(app.bench.hr, (first, IR_OUT, 0))
        table = app.sim.rbytes(IR_OUT, 224)
        print(f"{name}, day 1 written at HR {base + 8}; reads back at HR {first} + byte/2:",
              ", ".join(f"byte {i} = {v}" for i, v in enumerate(table) if v))
    app.reset()
    app.put((21, app.get(21) | 0x80), (120, 4), (68, 0), (69, 23 | 59 << 8))
    app.put16(500 + 8, good["AC charge"][1])
    for on in (0, 8):
        app.put((233, on))
        for d in (0, 1):
            app.at(1, day=d)
            app.sim.wbytes(SOC, b"\3")
            for _ in range(5):
                app.sim.call(AC_CHARGE, ())
            print(f"daily window 0:00-23:59, HR 233 = {on}, day {d}, 1:30 h: AC charge {'on' if app.sim.rbytes(STATE, 1)[0] & 1 else 'off'},",
                  "power", app.sim.rbytes(0x200001E0, 1)[0], "% of the rating")
    app.reset()


def windows(app):
    runs = lambda first: [(first + i, t) for i, t in enumerate(TIMES)]                                   # noqa: E731
    cases = {
        "AC charge": (AC_CHARGE, 0x2000F53B, 0x200001D5, 0x200001E0, [(120, 4), (66, 30), (343, 20), (344, 10), (67, 90), (351, 60), (352, 40), (160, 15),
                      (349, 16), (350, 17), (347, 550), (348, 540), (345, 440), (346, 450), *runs(68)]),
        "charge first": (CHARGE_FIRST, 0x2000F538, 0x200001D4, 0x200001E2, [(74, 30), (337, 20), (338, 10), (75, 60), (341, 70), (342, 80), (339, 500), (340, 510),
                         *runs(76)]),
        "forced discharge": (DISCHARGE, 0x200001D2, 0x200001D3, 0x200001E3, [(82, 30), (275, 20), (276, 10), (83, 20), (279, 40), (280, 60), (277, 430), (278, 450),
                             *runs(84)])}
    for name, (task, by_soc, by_volt, power, settings) in cases.items():
        app.reset()
        app.put((21, app.get(21) | 0xC80), *settings)
        for hour in (0, 1, 3, 5):
            up, down = app.sweep(task, by_soc, hour), app.sweep(task, by_soc, hour, down=True)
            print(f"{name} {hour}:30, SOC rising: {up}; falling: {down}; power {app.sim.rbytes(power, 1)[0]} % of the rating")
        app.put((179, app.get(179) | 0x600))
        for hour in (1, 3, 5):
            print(f"{name} {hour}:30, 0.1 V rising: {app.sweep(task, by_volt, hour, volts=True)}; falling: {app.sweep(task, by_volt, hour, volts=True, down=True)}")
    for name, task, enable, bit, first, addr, mask in (("smart load", SMART_LOAD, 179, 0x2000, 370, 0x2000F549, 0xFF),
                                                       ("off-grid mode", OFF_GRID, 110, 0x4000, 269, STATE + 1, 0x80)):
        app.reset()
        app.put((enable, app.get(enable) | bit), *runs(first))
        hits = []
        for hour in range(8):
            app.at(hour)
            app.sim.call(task, ())
            hits += [hour] if app.sim.rbytes(addr, 1)[0] & mask else []
        print(f"{name}: in a window at hour + 30 min:", hits)
    app.reset()


def quick(app):
    print("HR 234 without HR 233 b0:", spans(lambda v: app.try_(234, v)))
    app.put((233, 1))
    print("HR 233 b0 set: HR 234 =", app.get(234), "and it accepts", spans(lambda v: app.try_(234, v)))
    app.put((234, 3))
    app.at(0)
    last = None
    for n in range(9100):
        app.sim.call(AC_CHARGE, ())
        now = app.u16(MINUTES), app.u16(QUICK) & 1, app.sim.rbytes(STATE, 1)[0] & 1
        if now != last:
            print(f"pass {n}: HR 234 = {now[0]}, HR 233 b0 = {now[1]}, AC charge {'on' if now[2] else 'off'}, IR 210 = {app.u16(SECONDS)} s")
            last = now
    app.reset()


def password(app):
    app.put((225, 1234))
    for typed in (1234, 1235):
        app.at(0)
        s = app.sim
        s.wbytes(0x2000F572, b"\0")                                     # the frame came from the LCD
        s.wbytes(0x2000CBF8 + 2 * (0x5155 - 0x5100), struct.pack(">H", typed))
        s.wbytes(0x2000CCF6, struct.pack(">H", 4))                      # "entered" bit
        s.call(LCD_INPUT, ())
        print(f"HR 225 = 1234, typed {typed}:", {1: "right, LCD page 19", 2: "wrong, LCD page 6"}[s.rbytes(BMS_FLAGS, 1)[0] & 3])
    app.reset()


def selftest(app):
    app.put((263, 1))
    app.at(0)
    s, last = app.sim, None
    words = {0: "waiting", 1: "running", 2: "passed", 3: "failed", 4: "skipped"}
    for n in range(100):
        s.call(SELF_TEST, ())
        pages = struct.unpack("<250H", s.rbytes(0x2000C0AE, 500))[::25]
        if pages != last:
            print(f"pass {n}: step {s.rbytes(0x2000C0AD, 1)[0]},", ", ".join(f"{i + 1} {words[p]}" for i, p in enumerate(pages) if p))
            last = pages
    for page in (1, 2):
        s.wbytes(0x2000C0AC, bytes([page]))
        print(f"HR 263 = {page}: IR 1000-1026 =", *app.ir(1000, 27))
    app.reset()


def readings(app):
    s = app.sim
    app.at(0)
    for addr, data in ((0x2000F1DC, struct.pack("<II", 123456, 654321)), (0x2000F1B8, struct.pack("<I", 12340)), (0x2000F5B9, bytes([6, 5])),
                       (SECONDS, struct.pack("<H", 777)), (0x2000003B, b"\x50")):
        s.wbytes(addr, data)
    r = app.ir(0, 300)
    print(f"IR 210 = {r[210]} (seconds 777), IR 231 = 0x{r[231]:04x} (start 6, stop 5), IR 232 = {r[232]} (12340 in 0.1 W), "
          f"IR 240 = {r[240]} (record flags 4 and 6), IR 252-253 = {r[252] | r[253] << 16} (exported 123456), IR 254-255 = {r[254] | r[255] << 16} (imported 654321)")
    app.reset()


def offline(app):
    s = app.sim
    app.put((226, app.get(226) | 0x40), (229, 2))
    app.at(0)
    n = 0
    while not s.rbytes(0x2000DD9D, 1)[0] and n < 50000:
        s.call(WATCHDOG, ())
        n += 1
    print(f"HR 229 = 2: offline after {n} passes of 20 ms = {n / 50:.0f} s, run flag {s.rbytes(0x200001DA, 1)[0]}")
    for frames in (1, 2, 3):
        s.wbytes(0x2000F480, bytes([frames]))
        s.call(WATCHDOG, ())
        print(f"after {frames} more request(s): offline flag {s.rbytes(0x2000DD9D, 1)[0]}")
    app.reset()


def meterct(app):
    s = app.sim
    app.put((1, 3))                                                     # an external meter of the WattNode type

    def relay(words, state=0):
        s.restore(app.bench.snap)
        s.wbytes(0x2000F50C, bytes([state]))
        before, app.bench.snap = app.bench.snap, s.snapshot()
        good = app.put16(248, words, keep=False)
        app.bench.snap = before
        return good, s.rbytes(0x2000F50C, 1)[0]
    print("amps", spans(lambda v: relay([v, 1, 1, 0x20])[1] == 1), "| low byte of HR 251: accepted only with bit 5:",
          all((relay([1, 1, 1, v])[1] == 1) == bool(v & 0x20) for v in range(256)))
    for state, what in enumerate(("first write", "meter not done", "meter took it", "meter refused")):
        print(f"{what}: {'answered as written' if relay([100, 100, 100, 0x27], state)[0] and state != 1 else 'no answer' if state == 1 else 'exception'}")
    app.reset()


def firststart(app):
    s = app.sim
    s.restore(app.bench.snap)
    s.wbytes(0x2000EF88, bytes([56, 34, 12, 27, 11, 26]))              # 2026-11-27 12:34:56, seconds first
    for blank in (False, True):
        s.wbytes(0x2000DD84, b"\xff" * 6 if blank else bytes([24, 1, 2, 3, 4, 5]))
        s.call(BOOT_CHECK, ())
        stamp = struct.unpack("<3H", s.rbytes(0x2000DD84, 6))
        print("blank" if blank else "filled in", "before the start: HR 264-266 =", *(f"0x{x:04x}" for x in stamp))
    app.reset()


def types(app):
    for kind in range(8):
        app.reset()
        app.put((21, app.get(21) | 0x80), (120, kind << 1), (67, 90), (160, 15), (351, 60), (349, 16), *((68 + i, t) for i, t in enumerate(TIMES)))
        print(f"HR 120 b1-3 = {kind}, SOC falling:", "; ".join(
            f"{name}: {app.sweep(AC_CHARGE, STATE, hour, down=True)}" for name, hour in (("no window", 0), ("window 1", 1), ("window 2", 3))))
    app.reset()


if __name__ == "__main__":
    every = (limits, linked, weekly, windows, quick, password, selftest, readings, offline, meterct, firststart, types)
    wanted = sys.argv[1:] or [f.__name__ for f in every]
    if set(wanted) - {f.__name__ for f in every}:
        sys.exit(__doc__)
    bench = App()
    for part in every:
        if part.__name__ in wanted:
            print(f"== {part.__name__}")
            part(bench)
