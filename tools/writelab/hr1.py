#!/usr/bin/env python3
"""Is HR 1 on the 18kPV App 1B ever saved by itself?   python3 hr1.py [MODEL]
Writes HR 1, runs on for longer and longer, cold-boots from the flash each time; then the same with a write of HR 64 after it."""
import sys
from live import Live
from lifetime import base, snap, back
from wrcore import Dev
m = sys.argv[1] if len(sys.argv) > 1 else "18k"
t = Dev(m); L, *_ = base(m, t); sn = snap(L)
v = 0x0109 if m == "18k" else L.bank()[1] ^ 1
for extra in ([], [(64, 50)], [(0, L.bank()[0] ^ 1)], [(6, 0x3130)]):
    for n in (4, 14, 40, 100) if not extra else (14,):
        back(L, sn); t0 = L.ticks
        a = [L.w(1, v)] + [L.w(*x) for x in extra]
        L.run(n * 1_000_000)
        N = Live(m, flash=L.flash(), template=t); N.run(4_000_000); b = N.bank()
        print(m, "HR 1 =", v, a, "then", extra, "cut after %d ticks:" % (L.ticks - t0), "HR 1 =", b[1], "HR 64 =", b[64], flush=True)
