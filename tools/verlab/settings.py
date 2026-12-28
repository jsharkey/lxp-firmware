#!/usr/bin/env python3
"""
Settings of the 18kPV whose effect changed between App versions, run on both sides (read-only RE tool, any 18kPV image).

    REGVER_DIR=... python3 settings.py [CASE [PART ...]]

The image boots, takes a factory reset and its own write handler takes the settings (func 0x06 or 0x10). Then the task named in the case is called by itself
with the clock, battery level and mode put in RAM. Same inputs on every image; addresses are carried over from App 0x2A (tools/regs18k2a.py has them).

    r169      HR 169 below, at and above HR 100
    acmode    HR 120 b1-3 = 0, 1, 2, 4: where AC charge starts and stops with the battery level falling and rising, in and out of the window
    weekly    HR 233 b3: does AC charge follow the weekly table (HR 500) or the daily window (HR 68)?
    sporadic  HR 233 b12: AC-charge power over 60 minutes
    margin    HR 253, 254: how far below the stop level AC charge starts again; the discharge stop
    offgrid   HR 110 b14 with a window at HR 269
    standby   HR 226 b6 with HR 229, and b5: the run flag
    meterct   func 0x10 at HR 248-251, meter types 0, 1, 2
    quick     HR 233 b0: IR 210
    port      HR 233 b13-15, b4-7: accepted values
    ir76      a holding-register write and IR 76 bits 0-1
"""
import struct
import sys

import verlab as V  # first: it adds tools/ to the path
import regs18k2a as G

CASES = {}


def case(*parts):
    def deco(f):
        CASES[f.__name__] = (f, parts)
        return f
    return deco


def at(w, a):
    x = w.at(a, "lux1452")
    return x


def ready(w, hour, day=1, soc=50, volt=520):
    w.w(at(w, G.MINUTE), 30)
    w.w(at(w, G.MINUTE) + 1, hour)
    d = at(w, G.DAY)
    if d:
        w.w(d, day)
    w.w(at(w, G.BMS_FLAGS), 0, 2)
    w.w(at(w, G.SOC), soc)
    w.w(at(w, G.VBAT), volt, 2)


def sweep(w, task, flag, bit, hour, down, day=1, n=3):
    keep, out, last = w.snap(), [], None
    ready(w, hour, day)
    fn, fl = at(w, task), at(w, flag)
    for soc in (range(100, -1, -1) if down else range(101)):
        w.w(at(w, G.SOC), soc)
        for _ in range(n):
            w.call(fn)
        on = bool(w.r(fl) & bit)
        if on != last:
            out.append("%s from %d" % ("on" if on else "off", soc))
            last = on
    w.back(keep)
    return ", ".join(out)


@case("na0192", "lux1124", "lux1151")
def r169(w):
    v = w.hr(100)
    return "HR 100 = %d, HR 169 accepts %s" % (v, {x: w.write(169, x) for x in (v - 1, v, v + 1, v + 20)})


def acsetup(w):
    w.write(21, w.hr(21) | 0x80)
    for r, v in ((67, 90), (160, 30), (66, 40), (68, 1), (69, 2), (70, 0), (71, 0), (72, 0), (73, 0)):
        assert w.write(r, v), (w.name, r)


@case("lux0860", "lux1124", "lux1151", "eg40169", "lux1452")
def acmode(w):
    out = []
    acsetup(w)
    for mode in (0, 1, 2, 4):
        ok = w.write(120, mode << 1)
        out.append("%d%s: window: falling %s; rising %s | outside: falling %s" % (mode, "" if ok else " REFUSED", sweep(w, G.AC_CHARGE, G.STATE, 1, 1, True),
                   sweep(w, G.AC_CHARGE, G.STATE, 1, 1, False), sweep(w, G.AC_CHARGE, G.STATE, 1, 5, True)))
    return "\n      ".join(out)


@case("lux1151", "eg40169", "ind0034", "eu0308")
def weekly(w):
    acsetup(w)
    w.write(120, 4)
    words = [40 | 80 << 8, 560, 10, 12, 30 | 70 << 8, 550, 20, 21]
    ok = w.write16(500 + 8, words)
    out = ["func 0x10 at HR 508 %s" % ("accepted" if ok else "refused")]
    for b3 in (0, 8):
        o = w.write(233, b3)
        out.append("HR 233 = %d%s: SOC 5 %%, 1:30 %s, 11:30 %s" % (b3, "" if o else " REFUSED", sweep5(w, 1), sweep5(w, 11)))
    return "; ".join(out)


def sweep5(w, hour):
    keep = w.snap()
    ready(w, hour, soc=5)
    for _ in range(5):
        w.call(at(w, G.AC_CHARGE))
    on = w.r(at(w, G.STATE)) & 1
    w.back(keep)
    return "charges" if on else "no"


@case("eg40169", "ind0034", "eu0308", "lux1313", "lux1452")
def sporadic(w):
    acsetup(w)
    w.write(120, 4)
    out = []
    for b in (0, 0x1000):
        ok = w.write(233, b)
        ready(w, 1, soc=5)
        for _ in range(5):
            w.call(at(w, G.AC_CHARGE))
        fn = at(w, 0x0805C30C)
        vals = [w.call(fn, 40, 2) & 0xFF for _ in range(60)] if fn else "no such routine"
        out.append("HR 233 = %04x%s: %s" % (b, "" if ok else " REFUSED", sorted(set(vals)) if fn else vals))
    return "; ".join(out)


@case("lux1356", "lux1398", "lux1452")
def margin(w):
    acsetup(w)
    w.write(120, 4)
    out = []
    for m in (5, 12):
        ok = w.write(253, m)
        out.append("HR 253 = %d%s: AC charge falling from 100: %s; after the stop at 90: %s" % (m, "" if ok else " REFUSED", sweep(w, G.AC_CHARGE, G.STATE, 1, 1, True), "-"))
    w.write(82, 40)
    w.write(83, 20)
    w.write(84, 1)
    w.write(85, 2)
    w.write(21, w.hr(21) | 0xC00)
    fl = 0x200001D2
    for m in (5, 12):
        w.write(253, m)
        keep = w.snap()
        ready(w, 1, soc=50)
        seq = []
        for soc in [*range(50, 9, -1), *range(10, 60)]:
            w.w(at(w, G.SOC), soc)
            for _ in range(3):
                w.call(at(w, G.DISCHARGE))
            on = w.r(at(w, fl))
            if not seq or seq[-1][0] != on:
                seq.append((on, soc))
        w.back(keep)
        out.append("HR 253 = %d: forced discharge flag, SOC 50 down to 10 and up again: %s" % (m, seq))
    return "\n      ".join(out)


@case("lux1319", "lux1356")
def offgrid(w):
    out = []
    ok = [w.write(r, v) for r, v in ((269, 1), (270, 2), (271, 0), (272, 0), (273, 0), (274, 0))]
    for b in (0, 0x4000):
        w.write(110, w.hr(110) & ~0x4000 | b)
        fn = at(w, G.OFF_GRID)
        if not fn:
            out.append("HR 110 b14 %d: no such task" % (b > 0))
            continue
        hits = []
        for h in range(4):
            ready(w, h)
            w.call(fn)
            if w.r(at(w, G.STATE) + 1) & 0x80:
                hits.append(h)
        out.append("HR 110 b14 %d (reads %04x): off-grid flag at hour + 30 min %s" % (b > 0, w.hr(110), hits))
    return "HR 269-274 %s; " % ("accepted" if all(ok) else ok) + "; ".join(out)


@case("lux1313", "lux1319", "lux1356", "lux1398")
def standby(w):
    out, base = [], w.snap()
    for b in (0, 0x40, 0x20):
        w.back(base)
        w.write(226, w.hr(226) & ~0x60 | b)
        ok = w.write(229, 1)
        run = at(w, G.RUN) if hasattr(G, "RUN") else at(w, 0x200001DA)
        before = w.r(run)
        w.run(40000)
        mid = w.r(run)
        w.run(40000)
        out.append("HR 226 b5-6 = %02x (reads %04x), HR 229 = 1 %s: run flag %d, 40 s %d, 80 s %d" % (b, w.hr(226), "ok" if ok else "REFUSED", before, mid, w.r(run)))
    return "\n      ".join(out)


@case("lux1319", "lux1356", "lux1398", "lux1452")
def watchdog(w):
    """HR 226 b6 and HR 229: the watchdog routine by itself, 20 ms a pass, with no Modbus request in between"""
    fn = w.at(0x0806AB98, "lux1452")
    run = w.at(0x200001DA, "lux1452")
    out = []
    for b in (0, 0x40):
        keep = w.snap()
        w.write(226, w.hr(226) & ~0x60 | b)
        ok = w.write(229, 2)
        n = 0
        while n < 40000 and w.r(run):
            w.call(fn)
            n += 1
        out.append("HR 226 b6 = %d (HR 229 = 2 %s): run flag %d after %d passes (%d s)" % (b > 0, "ok" if ok else "refused", w.r(run), n, n / 50))
        w.back(keep)
    return "routine %s; " % (hex(fn) if fn else "none") + "; ".join(out)


@case("lux0860", "lux1078", "eg40133", "lux1115", "lux1452")
def meterct(w):
    """The first request starts the hand-over to the meter and gets an exception; it is answered once the meter took the values (state 2). A refusal leaves state 0."""
    out, st = [], at(w, 0x2000F50C)
    for kind in (0, 1, 2, 3, 5):
        w.w(w.settings + 2, w.r(w.settings + 2) & ~7 | kind)
        keep = w.snap()
        if st:
            w.w(st, 0)
        a = w.write16(248, [100, 100, 100, 0x27])
        s1 = w.r(st) if st else "-"
        if st:
            w.w(st, 2)
        b = w.write16(248, [100, 100, 100, 0x27])
        out.append("HR 1 b0-2 = %d: first request %s, state %s; with state 2 %s" % (w.hr(1) & 7, "ok" if a else "exception", s1, "ok" if b else "exception"))
        w.back(keep)
    return "\n      ".join(out)


@case("lux1319", "lux1356", "lux1398", "lux1452")
def quick(w):
    acsetup(w)
    w.write(120, 4)
    ok = w.write(233, w.hr(233) | 1) if isinstance(w.hr(233), int) else None
    ready(w, 5, soc=50)
    out = []
    fn = at(w, G.AC_CHARGE)
    for n in range(4):
        out.append(w.ir(210))
        for _ in range(100):
            w.call(fn)
    return "HR 233 b0 written %s, HR 234 = %s, IR 210 each 100 passes: %s" % (ok, w.hr(234), out)


@case("lux0711", "eu0153", "eg40044", "lux1078", "eg40133", "lux1452")
def dspwrites(w):
    """Settings that the App changes by itself when the DSP's record 4 asks for it (byte 10): tasks and parser of the image, DSP version 0x1C and 0x1E"""
    import scen
    out, base = [], w.snap()
    for dsp in (0x1C, 0x1E):
        for fl in (0x00, 0x10, 0x30, 0x80):
            w.back(base)
            w.w(w.settings + 0xB3, w.r(w.settings + 0xB3) | 0x80)         # HR 110 b15 on
            w.w(w.settings + 0xF4, w.r(w.settings + 0xF4) & 0x3F | (0x40 if fl == 0x10 else 0))
            r = lambda: w.hr(110, 113, 226) + [w.r(w.settings + 0xF4)]    # noqa: E731    HR 113 as it reads, and its byte in RAM
            a = r()
            w.feed(scen.frames(dict(dsp=dsp, f4=fl)))
            w.run(2500)
            b = r()
            out.append("DSP %02x, byte 10 = %02x: HR 110 %s -> %s, HR 113 %s -> %s, HR 226 %s -> %s, HR 113 in RAM %s -> %s" % (dsp, fl, *["%04x" % y if isinstance(y, int) else y for x in zip(a, b) for y in x]))
    return "\n      ".join(out)


@case("lux1078", "eg40133", "lux1115")
def portuse(w):
    """HR 233 b4-7 = 0-4 in RAM; the low-battery-load, smart-load and generator tasks run through the image's scheduler for 6 s; output pins written on port
    0x40011400 (pin 6) and 0x40010800 (pin 1): last level"""
    from unicorn import UC_HOOK_MEM_WRITE
    out = []
    base = w.snap()
    for cap in (0,):
        for v in range(5):
            row = []
            for soc, st in ((90, 0x04), (5, 0x04), (90, 0x40), (5, 0x40)):
                w.back(base)
                w.w(w.settings + 0xF7, w.r(w.settings + 0xF7) | 1)            # HR 226 b8: low-battery load on
                w.w(at(w, G.QUICK), v << 4, 2)
                import scen
                w.feed(scen.frames({}), state=st)
                w.run(1500)
                pins = {}

                def io(_u, _t, a, n, x, _d):
                    if a in (0x40011410, 0x40011414) and x & 0x40:
                        pins["D6"] = int(a & 15 == 0) if x & 0x40 else pins.get("D6")
                h = w.uc.hook_add(UC_HOOK_MEM_WRITE, io, begin=0x40011400, end=0x40011418)
                for _ in range(6):
                    w.w(at(w, G.BMS_FLAGS), 0, 2)
                    w.w(at(w, G.SOC), soc)
                    w.run(1000)
                w.uc.hook_del(h)
                row.append("SOC %d state %02x: %s" % (soc, st, pins.get("D6", "-")))
            out.append("b4-7 = %d (reads %04x): " % (v, w.r(at(w, G.QUICK), 2)) + ", ".join(row))
    return "\n      ".join(out)


@case("lux1398", "lux1452")
def fdstop(w):
    """The on-grid cut-off during forced discharge: the forced-discharge routine and then the cut-off routine, called by themselves at each battery level, inside
    (1:30) and outside (11:30) the window 1:00-2:00. Shown: the levels at which the cut-off flag goes on and off again.
    HR 253/254 = restart margins; HR 83/202 = stop of the first window, HR 105/169 = on-grid cut-off"""
    acsetup(w)
    w.write(21, w.hr(21) | 0xC00)
    w.write(84, 1), w.write(85, 2)
    cutoff, flag, off = at(w, 0x0805C54E), at(w, 0x2000F290) + 1, at(w, 0x2000F58C)
    base, out = w.snap(), []
    for volt in (0, 1):
        for hour in (1, 11):
            for margin in (5, 12):
                w.back(base)
                w.write(179, w.hr(179) & ~0x400 | volt << 10)
                ok = [w.write(*x) for x in (((202, 440), (169, 480), (100, 420), (254, margin * 10)) if volt else ((83, 20), (105, 40), (125, 15), (253, margin)))]
                seq = []
                for lv in [*range(60, 9, -1), *range(10, 80)]:
                    soc, v = (90, 400 + 2 * lv) if volt else (lv, 520)
                    ready(w, hour, 1, soc, v)
                    for _ in range(3):
                        w.call(at(w, G.DISCHARGE))
                        w.call(cutoff, soc, v)
                    now = (w.r(flag) >> 1 & 1, w.r(off))
                    if not seq or seq[-1][0] != now:
                        seq.append((now, "%.1f V" % (v / 10) if volt else "%d %%" % lv))
                out.append("%s %d:30 margin %s writes %s: (on-grid, off-grid cut-off) %s" % ("HR 202=44.0 169=48.0 100=42.0" if volt else "HR 83=20 105=40 125=15", hour,
                           "%.1f V" % margin if volt else "%d %%" % margin, "ok" if all(ok) else ok, seq))
    return "\n      ".join(out)


@case("lux1220", "lux1313", "lux1319", "lux1398", "lux1452")
def cutvolt(w):
    """Off-grid cut-off by voltage (HR 100) while the unit goes by SOC, for the type code 4 behind HR 19 (RAM settings + 0x14d) and code 0: the cut-off routine alone,
    SOC 90 %, voltage 52 down to 38 V and up again, HR 100 = 42.0 V"""
    cutoff, off = at(w, 0x0805C54E), at(w, 0x2000F58C)
    w.write(179, w.hr(179) & ~0x400)
    ok, base, out = [w.write(125, 15), w.write(100, 420)], w.snap(), []
    kept = w.r(w.settings + 0x14D)
    for code in (0, 4):
        w.back(base)
        w.w(w.settings + 0x14D, code)
        w.w(w.settings + 0x24, 420, 2)
        seq = []
        for v in [*range(520, 379, -1), *range(380, 521)]:
            w.call(cutoff, 90, v)
            if not seq or seq[-1][0] != w.r(off):
                seq.append((w.r(off), "%.1f V" % (v / 10)))
        out.append("type code %d: off-grid cut-off flag %s" % (code, seq))
    return "%08x, code as booted %d, writes %s\n      " % (cutoff, kept, ok) + "\n      ".join(out)


@case("lux1398", "lux1452")
def pvcheck(w):
    """HR 260 in the self-check of App 0x2A (0x0806ad34, called by itself at its PV step): PV inputs at 560.0 V, HR 260 = 550 and 600. 0x27 has no such routine"""
    fn = w.at(0x0806AD34, "lux1452")
    if not fn:
        return "no such routine"
    out, base = [], w.snap()
    for limit, pv in ((550, 5600), (600, 5600), (550, 5400)):
        w.back(base)
        w.w(w.settings + 0x188, limit, 2)
        w.w(0x2000C0AC, 1), w.w(0x2000F55F, 1)                                # the check runs
        w.w(0x2000C0AD, 3)                                                    # step 3 of the check: PV
        w.w(0x2000C0AC + 0x66, 1, 2)
        w.w(0x2000F586, 0)                                                    # unit in standby
        for a in (0x2000F412, 0x2000F414, 0x2000F416):
            w.w(a, pv, 2)
        w.call(fn)
        out.append("HR 260 = %d V, PV %.1f V: result word %04x (1-4 -> %d)" % (limit, pv / 10, w.r(0x2000C0AC + 0x68, 2), w.r(0x2000C0AC + 0x66, 2)))
    return "\n      ".join(out)


@case("lux1078", "eg40133", "lux1115")
def portalone(w):
    """The same setting, but the low-battery-load and smart-load routines called by themselves with their other conditions met: HR 226 b8 on, HR 110 b2 on, battery
    at 5 or 95 %, off-grid state. Shown: IR 105 b2 (load request) and the level of pin 6 of port 0x40011400"""
    from unicorn import UC_HOOK_MEM_WRITE
    low, smart, state = w.at(0x08045900, "eg40133"), w.at(0x080460B4, "eg40133"), w.at(0x20009FFE, "eg40133")
    dspf = w.at(0x20009CAC, "eg40133")
    base, out = w.snap(), []
    for v in range(5):
        row = []
        for fn, soc in ((low, 5), (low, 95), (smart, 5), (smart, 95)):
            w.back(base)
            w.w(w.settings + 0xF7, w.r(w.settings + 0xF7) | 1)
            w.w(w.settings + 0xB2, w.r(w.settings + 0xB2) | 4)
            w.w(at(w, G.QUICK), v << 4, 2)
            w.w(at(w, G.BMS_FLAGS), 0, 2)
            w.w(at(w, G.SOC), soc)
            w.w(state, 0x40)
            w.w(dspf, 0x2000, 2)                                              # b13: the DSP's go-ahead
            pin = []

            def io(_u, _t, a, n, x, _d):
                if x & 0x40:
                    pin.append(a)
            h = w.uc.hook_add(UC_HOOK_MEM_WRITE, io, begin=0x40011400, end=0x40011418)
            for _ in range(5):
                w.call(fn)
            w.uc.hook_del(h)
            row.append("%s SOC %d: IR 105 b2 %d, pin %s" % ("low-battery load" if fn == low else "smart load", soc, w.ir(105) >> 2 & 1,
                       {None: "untouched", 0x40011410: "set", 0x40011414: "reset"}.get(pin[-1] if pin else None, pin)))
        out.append("b4-7 = %d: " % v + "; ".join(row))
    return "routines %08x %08x\n      " % (low, smart) + "\n      ".join(out)


@case("lux1078", "eg40133", "lux1115", "lux1452")
def port(w):
    """b13-15 and b4-7 of HR 233 with the word that says which ports the board has (0x20009CCC on App 0x1E) as booted, and with b12 and b3 set in it"""
    a, out = w.at(0x20009CCC, "eg40133"), []
    for hw in (None, 0x1008, 0x1000, 0x0088):
        if hw is not None:
            if not a:
                out.append("no such word")
                break
            w.w(a, hw, 2)
        bad = []
        for old in (0, 1, 2):
            for v in range(8):
                keep = w.snap()
                w.w(at(w, G.QUICK), old << 4, 2)
                if not w.write(233, v << 13 | old << 4):
                    bad.append("%d (b4-7 = %d)" % (v, old))
                w.back(keep)
        out.append("port word %s: b13-15 refused at %s" % ("as booted (%04x)" % w.r(a, 2) if hw is None and a else "-" if not a else "%04x" % hw, bad or "none"))
    return "\n      ".join(out)


@case("eg40169", "ind0034", "eu0308", "lux1220", "lux1313")
def ir76(w):
    """HR 170 is refused without a service code. The comparison with that code is stepped over here (the register that holds the right value is copied), so the
    path after it can be run; the code itself isn't worked out."""
    import glob
    import os
    import scen
    import uses as U
    from unicorn import UC_HOOK_CODE
    from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1
    a = sorted(scen.SRC(w)[76])[0][0]
    v170 = U.hrbytes(w.name, 170)[0]
    with open(glob.glob(os.path.join(os.environ["REGVER_DIR"], "refs", w.name[:20] + "*"))[0], errors="replace") as f:
        ln = f.read().split("\n")
    spots = [k for k, x in enumerate(ln) if "->%08x:WRITE" % v170 in x and "strh.w r9" in x]
    cmp_ = [int(x[:8], 16) for k in spots for x in ln[k - 8:k] if "\tcmp r0,r1" in x]
    out = []
    for step in (False, True):
        for reg, val in ((170, 5), (64, 90)):
            keep = w.snap()
            w.w(a, 3, 2)
            hooks = []
            if step:
                for c in cmp_:
                    hooks.append(w.uc.hook_add(UC_HOOK_CODE, lambda uc, *_: uc.reg_write(UC_ARM_REG_R0, uc.reg_read(UC_ARM_REG_R1)), begin=c, end=c))
                w.uc.ctl_flush_tb()
            ok = w.write(reg, val)
            for h in hooks:
                w.uc.hook_del(h)
            w.uc.ctl_flush_tb()
            out.append("HR %d = %d%s: %s, HR 170 variable %d, IR 76 0003 -> %04x" % (reg, val, ", code check stepped over" if step else "", "ok" if ok else "exception",
                       w.r(v170, 2), w.ir(76)))
            w.back(keep)
    return "%d place(s); " % len(cmp_) + "\n      ".join(out)


if __name__ == "__main__":
    want = sys.argv[1:2] or list(CASES)
    worlds = {}
    for c in want:
        f, parts = CASES[c]
        print("== " + c)
        for p in sys.argv[2:] or parts:
            n = V.full(p)
            if n not in worlds:
                x = V.World(p)
                worlds[n] = (x, x.snap())
            w, base = worlds[n]
            w.back(base)
            try:
                print("   %s: %s" % (V.ver(p), f(w)), flush=True)
            except Exception as e:
                print("   %s: STOPPED %s: %s" % (V.ver(p), type(e).__name__, e), flush=True)
