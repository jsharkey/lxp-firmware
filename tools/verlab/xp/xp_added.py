#!/usr/bin/env python3
"""12000XP: registers that 0x05 or 0x07 added. RAM filled with random words (three seeds), then func 04 reads through each image's own code.
"0" on all seeds = not served. On the images that serve them the answer must change with the RAM.      xp_added.py"""
import random
import vlab as V
REGS = [202, 213, 232, 557] + list(range(71, 76)) + list(range(154, 170)) + list(range(590, 594)) + [594, 596, 579]
for p in V.XP["ceaa"]:
    w = V.World(p, defaults=False)
    keep = w.ram()
    seen = [set(), set()]
    for k, reg in enumerate((14, 202)):       # what any read looks at first (gates, port state) keeps its value
        h = w.uc.hook_add(V.UC_HOOK_MEM_READ, lambda uc, t, a, n, v, u: seen[u].update(range(a, a + n)), seen and k)
        w.ir(reg)
        w.uc.hook_del(h)
    gate = [a - V.L.RAM for a in seen[0] & seen[1] if V.L.RAM <= a < V.L.RAM + len(keep)]
    got = []
    for seed in range(3):
        r = random.Random(seed)
        mem = bytearray(keep)
        for a in range(0x2000, 0x10000):          # the first 0x2000 bytes hold pointers and the system's own data
            mem[a] = r.randrange(256)
        for a in gate:
            mem[a] = keep[a]
        w.uc.mem_write(V.L.RAM, bytes(mem))
        got.append(w.ir(*REGS))
    print(w.tag(), {reg: "0" if set(v) == {0} else "%04x %04x %04x" % v if all(isinstance(x, int) for x in v) else v for reg, *v in ((r, *x) for r, x in zip(REGS, zip(*got))) for v in [tuple(v)]}, flush=True)
