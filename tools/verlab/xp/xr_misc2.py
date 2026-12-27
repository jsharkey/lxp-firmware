#!/usr/bin/env python3
"""XR 60: IR 150 during an App update on 0x07 (080237c0 alone, main unit without an answer), IR 240-241 past the end on 0x06, HR 1019 and IR 233-235 against RAM seeds.   xr_misc2.py"""
import random
import vlab as V
w = V.World("eg40266")
w.w(0x2000EB7F, 0)
w.w(0x2000E936, 0, 2)
a = w.ir(150)
w.call(0x080237C0)
print("07: IR 150, 152 before", a, "after one update step", w.ir(150, 152))
for part in ("eg40259", "eg40266"):
    w = V.World(part)
    rnd = random.Random(1)
    v = []
    for _ in range(4):
        n = rnd.randrange(1, 60000)
        if w.ver == 6:
            w.w(0x2000D7A4, n, 2); w.w(0x2000D7A6, n + 1, 2); w.w(0x2000D7A8, n + 2, 2)
        v.append((n, w.ir(233, 234, 235), w.ir(200) and 0, w.ir(240, 241), w.ir(1)and 0, w.ir(5) and 0, w.ir(233, 240)[1]))
    print(w.tag(), v)
    keep, lo, res = w.ram(), None, {}
    for seed in (0x11, 0x22, 0x33):
        r = bytearray(keep)
        for i in range(0x7000, 0xEC00):                # RAM behind the settings and states, all but the code's read gates
            r[i] = seed
        w.uc.mem_write(V.L.RAM, bytes(r))
        try:
            res[seed] = w.hr(1018), w.hr(1019), w.hr(1020)
        except Exception as e:
            res[seed] = repr(e)[:80]
        w.uc.mem_write(V.L.RAM, keep)
    print("   HR 1018-1020 with RAM filled:", res)
