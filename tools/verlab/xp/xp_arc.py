#!/usr/bin/env python3
"""6000XP IR 144 (arc alarm) and HR 17 on each App: the check routine alone, with arc readings above HR 180 in the module's answer words.   xp_arc.py"""
import vlab as V
for p in V.XP["ccaa"]:
    w = V.World(p)
    fn, latch, meas = (w.at(a, "lux0940") for a in (0x08021986, 0x200073A9, 0x20006F50))
    out = []
    w.write(180, 150)
    for hr17 in (0, 1, 0):
        ok = w.write(17, hr17)
        for arc in (100, 200):
            w.w(latch, 0)
            for i in range(4):
                w.w(meas + 10 + 2 * i, arc, 2)
            if fn:
                w.call(fn)
            out.append("HR 17 = %s%s, readings %d: IR 144 = %s" % (w.hr(17), "" if ok else " (refused)", arc, w.ir(144)))
    print(w.tag(), fn and hex(fn), "HR 180 = %s, HR 602 = %s;" % tuple(w.hr(180, 602)), "; ".join(out), flush=True)
