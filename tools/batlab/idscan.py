#!/usr/bin/env python3
"""Which CAN ids each battery code listens to: every standard id 0-0x7FF is sent through the CAN1 receive interrupt, halving groups until one is left.
    . env.sh; python3 idscan.py MODEL [CODE ...]  -> res/ids-MODEL.json   {code: {id: [registers that move]}}
A register counts when it differs from the same run without frames. An id that only keeps the link alive or needs another frame first is not seen."""
import json, os, random, sys, time
from battlab import *
m = sys.argv[1]
codes = [int(x) for x in sys.argv[2:]] or range(32)
out = "res/ids-%s.json" % m
res = json.load(open(out)) if os.path.exists(out) else {}
r = Rig(m)
R = REGS + list(range(5000, 5090))
EXT = [0x18FF0000 | x for x in range(0x1870, 0x1878)]
KEEP = [(0x350, bytes(8)), (0x18FF1877, bytes(8))]       # ids that several decoders accept but none uses: the link is up, no field has come
for c in codes:
    t0 = time.time()
    r.load(r.base); r.brand(c); r.run(1200); r.can(*KEEP); r.run(300); s = r.save()
    def moved(ids, seed):
        r.load(s); rnd = random.Random(seed)
        for i in ids: r.can((i, bytes(rnd.randrange(1, 100) for _ in range(8))))
        r.run(400); return r.ir(R)
    base = moved([], 0)
    def scan(ids, seed, hit):
        d = [k for k, v in moved(ids, seed).items() if v != base[k]]
        if not d: return
        if len(ids) == 1: hit[hex(ids[0])] = d; return
        h = len(ids) // 2; scan(ids[:h], seed, hit); scan(ids[h:], seed, hit)
    hit = {}
    for g in range(0, 0x800, 128): scan(list(range(g, g + 128)), 7, hit)
    scan(EXT, 7, hit)
    res[str(c)] = hit
    json.dump(res, open(out, "w"))
    print(m, c, " ".join("%s:%s" % (k[2:], ",".join(map(str, v[:14]))) for k, v in list(hit.items())[:16]), len(hit), "%.0fs" % (time.time() - t0), flush=True)
