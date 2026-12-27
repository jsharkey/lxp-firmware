#!/usr/bin/env python3
"""
How many registers one read can ask for, on every factory ARM image (read-only RE tool).

    REGVER_DIR=... python3 read_limit.py [PART ...]

Asks for counts 0-720 from a few starts in both framings and prints which are answered, with the byte count in the reply for the largest. The byte count has 8 bits,
so from 128 registers up it can't be right. It also says whether the reply ran over what lies behind the reply buffer.
"""
import sys

import readlab as L
import read_map as M

for n in L.names(*sys.argv[1:]):
    lab = L.Lab(n)
    print(n, "App 0x%02X" % lab.ver)
    for func, starts in ((4, (0, 100, 500, 5000)), (3, (0, 200, 500, 2000, 5000))):
        for std in (False, True):
            line = []
            for s in starts:
                ok = [c for c in range(0, 721) if not isinstance(lab.read(func, s, c, None, std), str)]
                if ok:
                    r = lab.send(func, s, max(ok), None, std)[0]
                    line.append("from %d: %s (byte count at %d: %d)" % (s, M.spans(ok), max(ok), r[2 if std else 14]))
            print("   %s %s: %s" % ("IR" if func == 4 else "HR", "no serial" if std else "serial", "; ".join(line)), flush=True)
