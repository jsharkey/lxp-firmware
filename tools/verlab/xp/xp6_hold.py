#!/usr/bin/env python3
"""6000XP: how long IR 88-89 (and IR 558 on 0x0B) keep the first alarm. CAN frames through the tasks, then the collector alone, one call a pass.  xp6_hold.py"""
import bat
Z = bytes(8)


def fr(a, b):
    return [(c, a if c == 0x359 else b if c == 0x35C else d) for c, d in bat.STD]


for p in ("eg40042", "lux0775", "lux0779", "lux1311"):
    w = bat.Bat(p)
    w.brand(1)
    w.feed(fr(Z, bytes((0xC0, 0, 0, 0, 0, 0, 0, 0))), 3)
    w.feed(fr(bytes((0x11, 2, 0x33, 4, 0, 0, 0, 0)), Z), 3)
    fn = w.at(0x08014E40, "lux0779")
    first, log = w.ir(88, 89, 558), []
    w.feed(fr(bytes((0x55, 6, 0x77, 8, 0, 0, 0, 0)), Z), 1)
    n = 0
    for k in range(65):
        for _ in range(1000):
            w.call(fn)
        n += 1000
        v = w.ir(88, 89, 558)
        if v != first:
            log.append("after %d calls: %04x %04x %04x" % (n, *v))
            first = v
    print(w.tag(), p, hex(fn), "IR 88 89 558 before the calls, then changes:", log, flush=True)
