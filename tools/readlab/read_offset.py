#!/usr/bin/env python3
"""
Reads whose start address moves the values: HR 500-723 (18kPV from 0x21, XR 60) and reads across number 500 (all bank images). Read-only RE tool.

    REGVER_DIR=... python3 read_offset.py [PART ...]

Fills the RAM behind the block with random words, reads the block from its own start (500 and 612) as the reference, then reads one and ten registers from every
other start and says which registers' values came back. Also reads IR and HR from 460 to past 500 and compares what comes back for 500 up with a read from 500.
Controls: a read from 500 must repeat itself, and another fill must give other values.
"""
import random
import sys

import read_map as M
import readlab as L


def ref(lab, func, std, start, n, ram):
    v = lab.read(func, start, n, ram, std)
    return None if isinstance(v, str) else v


for name in L.names(*(sys.argv[1:] or ["FAAB", "FCAA", "IAAB"])):
    lab = L.Lab(name)
    out = []
    for std in (False, True):
        tag = "no serial" if std else "serial"
        for func, sp in ((3, "HR"), (4, "IR")):
            if isinstance(lab.read(func, 500, 1, None, std), str):
                out.append("%s %s: 500 is refused" % (tag, sp))
                continue
            src = M.sources(lab, func, std, [500, 540, 580, 612, 650, 690], 1)
            rng = random.Random(4)
            fill = [M.seeded(lab, src, rng, 0) for _ in range(2)]
            clean = [lab.patch(m, lab.buf, bytes(0x400)) for m in fill]
            truth = {}
            for s in (500, 612):
                v = ref(lab, func, std, s, 100 if s == 500 and sp == "IR" else 112, clean[0])
                if v:
                    truth.update({s + i: x for i, x in enumerate(v)})
            other = ref(lab, func, std, 500, 100, clean[1])
            ctl = truth and [truth[500 + i] for i in range(100)] == list(ref(lab, func, std, 500, 100, clean[0])) and sum(truth[500 + i] != other[i] for i in range(100)) > 5
            where = {}
            for r, x in truth.items():
                if x and list(truth.values()).count(x) == 1:
                    where[x] = r
            for n in (1, 10):
                shift = {}
                for s in range(501, 724 - n):
                    v = lab.read(func, s, n, clean[0], std)
                    if isinstance(v, str):
                        shift.setdefault(v, []).append(s)
                        continue
                    d = {where[x] - (s + i) for i, x in enumerate(v) if x in where}
                    d = d or {"nothing recognised"}
                    shift.setdefault("the asked register" if d == {0} else "from %d on" % (s + min(d)) if len(d) == 1 and d != {"nothing recognised"} else str(sorted(map(str, d))), []).append(s)
                out.append("%s %s, count %d, control %s: %s" % (tag, sp, n, ctl, "; ".join("%s <- start %s" % (k, M.spans(v)) for k, v in shift.items())[:600]))
            v = lab.read(func, 460, 60, clean[0], std)
            if isinstance(v, str):
                out.append("%s %s from 460, 60 registers: %s" % (tag, sp, v))
            else:
                good = [r for r in range(500, 520) if v[r - 460] == truth.get(r)]
                out.append("%s %s from 460, 60 registers: right for %s, wrong for %s (e.g. %d instead of %d)" % (
                    tag, sp, M.spans(good) or "none", M.spans(set(range(500, 520)) - set(good)), v[52], truth.get(512, -1)))
    print("== %s App 0x%02X" % (name, lab.ver))
    for x in out:
        print("   " + x, flush=True)
