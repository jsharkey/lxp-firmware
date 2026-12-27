#!/usr/bin/env python3
"""
Two requests in a row: which numbers answer with what the previous request asked for (read-only RE tool, bank images: 18kPV, XR 60, GridBOSS).

    REGVER_DIR=... python3 read_leftover.py [PART ...]       # needs map/NAME.json

First a read of IR 0 with 127 registers on RAM with random measurements, then, on the RAM as that left it, reads of the numbers that read_map.py calls leftover.
Each answered word is looked up in the first reply. Control: after a first read of other values the second reply must change with them; and a served register (IR 1)
must give the same as when read alone.
"""
import json
import os
import random
import sys

import read_map as M
import readlab as L

for name in L.names(*(sys.argv[1:] or ["FAAB", "FCAA", "IAAB"])):
    p = os.path.join(M.OUTDIR, name + ".json")
    if not os.path.exists(p):
        continue
    d = json.load(open(p))
    lab = L.Lab(name)
    src = M.sources(lab, 4, False, [0, 40, 80, 120], 1)
    print("== %s App 0x%02X" % (name, lab.ver))
    for std in (False, True):
        first = []
        for seed in (1, 2):
            ram = M.seeded(lab, src, random.Random(seed), 0)
            v = lab.read(4, 0, 127, ram, std)
            first.append((v, lab.after()))
        for sp, func in (("IR", 4), ("HR", 3)):
            key = sp + (" no serial" if std else "")
            regs = [r for r in sorted(M.expand(d[key]["kinds"]["leftover"])) if r < 5400 or r % 97 == 0]
            same, zero, moved, eg = {}, 0, 0, None
            for r in regs:
                a, b = (lab.read(func, r, 1, x[1], std) for x in first)
                if isinstance(a, str):
                    continue
                moved += a != b
                zero += a == (0,)
                q = [i for i, x in enumerate(first[0][0]) if x == a[0] and x and first[1][0][i] == b[0]]
                if q:
                    same[r] = q[0]
            shift = {}
            for r, q in same.items():
                shift.setdefault(r - q, []).append(r)
            print("   %s: %d leftover numbers read, %d follow the previous reply, %d read 0. %s" % (key, len(regs), moved, zero, "; ".join(
                "%s = IR %d on" % (M.spans(v), v[0] - k) for k, v in sorted(shift.items(), key=lambda x: -len(x[1]))[:6])))
        a, b = lab.read(4, 1, 1, first[0][1], std), first[0][0][1]
        print("   control IR 1 after it: %s, alone %d" % (a, b), flush=True)
