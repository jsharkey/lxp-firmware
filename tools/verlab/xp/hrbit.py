#!/usr/bin/env python3
"""hrbit.py PART RAMADDR [LEN]: which holding register, which bit, lands at this RAM address (each bit of HR 0-300 toggled through the image's own write code)."""
import sys
import vlab as V
w = V.World(sys.argv[1])
a, n = int(sys.argv[2], 16), int(sys.argv[3]) if len(sys.argv) > 3 else 1
for reg in range(0, 620):
    keep = w.ram()
    v = w.hr(reg)
    if not isinstance(v, int):
        continue
    for b in range(16):
        w.uc.mem_write(V.L.RAM, keep)
        old = w.r(a, n)
        try:
            if w.write(reg, v ^ 1 << b) and w.r(a, n) != old:
                print("HR %d b%d: %x -> %x" % (reg, b, old, w.r(a, n)), flush=True)
        except RuntimeError as e:
            pass
    w.uc.mem_write(V.L.RAM, keep)
