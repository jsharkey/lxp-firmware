#!/usr/bin/env python3
"""12000XP lead-acid charge stages (IR 83 = the voltage aimed at): the stage routine and the battery collector alone, one call each a pass.
Same inputs on 0x05, 0x06, 0x07.   xp12_lead.py"""
import vlab as V
R = dict(volt=0x2000CE66, state=0x2000D184, flags=0x2000D0E6, chg=0x2000D108, dis=0x2000D104, stage=0x2000D838)
OFF = {5: 0x90, 6: 0x90, 7: 0xA0}


def make(p):
    w = V.World(p)
    a = {k: w.at(x, "loc_ceaa") for k, x in dict(meas=0x2000CE5C, eng=0x2000D0E4, stage=0x2000D838, det=0x2000DA3C).items()}
    f = [w.at(x, "loc_ceaa") for x in (0x08034158, 0x080359DC)]
    v = w.hr(0)
    w.write(0, v & ~0x7F00 | 1 << 8)
    return w, a, f


def go(w, a, f, n, volts, chg, state, ac=0):
    """n passes; returns the pass at which IR 83 changed, and IR 83"""
    first, at = None, None
    for k in range(n):
        w.w(a["meas"] + 10, round(volts * 100), 2)
        w.w(a["eng"] + OFF[w.ver], state)
        w.w(a["eng"] + 2, ac << 2, 2)
        w.w(a["eng"] + 0x24, chg, 4)
        w.w(a["eng"] + 0x20, 0, 4)
        w.w(a["det"], w.r(a["det"]) | 4)
        for x in f:
            w.call(x)
        if k % 10 == 9 or k < 2:
            v = w.ir(83)
            if first is not None and v != first and at is None:
                at = k + 1
            first = v if first is None else first
    return at, w.ir(83)


for p in V.XP["ceaa"][2:]:
    w, a, f = make(p)
    go(w, a, f, 600, 52.0, 0, 0)          # no charging state for 500 passes: the stage starts at 1 (bulk)
    s = w.snap()
    print(w.tag(), "HR 99, 144, 149 =", w.hr(99, 144, 149), {k: hex(x) for k, x in a.items()})
    for name, kw in (("on grid 0x08, 0.3 V under HR 99, small charge power", dict(volts=None, d=0.3, chg=100, state=8)),
                     ("same, 0.9 V under", dict(d=0.9, chg=100, state=8)), ("same, 1.1 V under", dict(d=1.1, chg=100, state=8)), ("same, 0.1 V under", dict(d=0.1, chg=100, state=8)),
                     ("0.5 V under, no charge power", dict(d=0.5, chg=0, state=8)), ("0.1 V under, no charge power", dict(d=0.1, chg=0, state=8)),
                     ("off-grid 0x40, AC couple flag 0, 0.1 V under", dict(d=0.1, chg=100, state=0x40)), ("off-grid 0x40, AC couple flag 1, 0.1 V under", dict(d=0.1, chg=100, state=0x40, ac=1))):
        w.back(s)
        kw.pop("volts", None)
        v = w.hr(99) / 10 - kw.pop("d")
        print("   %-55s IR 83 changes after pass %s, ends at %s" % (name, *go(w, a, f, 600, v, **kw)), "stage", w.r(a["stage"]), flush=True)
