#!/usr/bin/env python3
"""12000XP: what fills IR 213 (from 0x05) and IR 232, 590-593 (from 0x07). The writers run alone; the older image runs its own counterpart, if any.   xp_run07.py"""
import vlab as V


def go(p):
    w = V.World(p)
    out = {}
    ref = "loc_ceaa"
    rec, eng, fans, power, fan = (w.at(a, ref) for a in (0x2000CE5C, 0x2000D9C8, 0x2000D6F0, 0x08018D44, 0x08017D24))
    print(w.tag(), "power %s fan %s" % (power and hex(power), fan and hex(fan)))
    s = w.snap()
    for what, watts, on in (("Smart Load engaged, 1500 W out", 1500, 1), ("not engaged, 1500 W", 1500, 0), ("engaged, 1500 W in", -1500, 1), ("engaged, 0 W", 0, 1)):
        w.back(s)
        if rec and eng and power:
            w.w(rec + 1, 7)
            w.w(rec + 0x88, watts, 4)
            w.w(eng, w.r(eng) & ~0x20 | on << 5)
            for _ in range(200):
                w.call(power)
        print("  ", what, "-> IR 153, 202, 232 =", w.ir(153, 202, 232))
    w.back(s)
    if fan:
        for tgt in ((0, 0, 0, 0, 0), (100, 80, 60, 40, 20), (0, 0, 0, 0, 0)):
            for _ in range(400):
                # five targets: the fifth goes over the stack
                w.uc.mem_write(V.L.STACK, tgt[4].to_bytes(4, "little"))
                w.call(fan, *tgt[:4])
            print("   fan targets", tgt, "-> IR 590-593", w.ir(590, 591, 592, 593))
    else:
        print("   IR 590-593", w.ir(590, 591, 592, 593))
    w.back(s)
    upd, base = w.at(0x08015C56, "lux1185"), w.at(0x20009048, "lux1185")
    if upd and base:
        for k, v, pct in ((5, 1, 10), (6, 2, 55), (7, 3, 90)):
            o = 8 if w.ver >= 6 else 0           # the list moved 8 bytes in the struct at 0x06
            for i in range(5, 11):
                w.w(base + o + i, 0)
            w.w(base + o + k, v)
            w.w(base + 1, pct)
            w.call(upd)
            print("   update list entry %d state %d, percent %d -> IR 213 = %04x" % (k - 4, v, pct, w.ir(213)))
    else:
        print("   no match for the update state code: IR 213 =", w.ir(213))


for p in ("lux1110", "lux1185", "lux1375", "loc_ceaa"):
    go(p)
