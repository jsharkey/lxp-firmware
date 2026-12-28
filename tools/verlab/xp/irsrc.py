#!/usr/bin/env python3
"""irsrc.py PART REG...: the RAM bytes that change a register's answer (each byte the read touches, flipped in turn)."""
import sys
import vlab as V
w = V.World(sys.argv[1])
for reg in map(int, sys.argv[2:]):
    base, keep, seen = w.ir(reg), w.ram(), set()
    h = w.uc.hook_add(V.UC_HOOK_MEM_READ, lambda uc, t, a, n, v, u: seen.update(range(a, a + n)))
    w.ir(reg)
    w.uc.hook_del(h)
    out = []
    for a in sorted(x for x in seen if V.L.RAM <= x < V.L.RAM + V.L.RAMSZ - 0x1000):
        w.uc.mem_write(V.L.RAM, keep)
        w.w(a, w.r(a) ^ 0xFF)
        try:
            v = w.ir(reg)
        except Exception as e:
            continue
        if v != base and isinstance(v, int) and isinstance(base, int):
            out.append("%08x:%04x" % (a, v ^ base))
    w.uc.mem_write(V.L.RAM, keep)
    print(sys.argv[1], "IR", reg, "=", base, out[:12], flush=True)
