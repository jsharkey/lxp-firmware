#!/usr/bin/env python3
"""Does a value survive a cold start when it is the only thing written?   python3 solo.py MODEL REG=VALUE[+REG=VALUE...]...

Each argument is one trial: written together, 3 x RUN instructions, cold start from the flash. Batches of settings in several
save blocks at once can lose some that survive alone, so a "lost" of lifetime.py is checked here.
The argument "rounds" stands for the five rounds of life-MODEL.json, each written in one go; their result goes to rounds-MODEL.json.
Control: HR 64 = 50 alone must be kept.
"""
import json
import sys
from lifetime import RUN
from live import Live
from wrcore import Dev

m = sys.argv[1]
t = Dev(m)
a = Live(m, template=t).run(20_000_000)
b = Live(m, flash=a.flash(), template=t).run(RUN)
b.w(11, 2)
f0 = b.run(2 * RUN).flash()
args, out = [], []
for a in ["64=50"] + sys.argv[2:]:
    args += ["+".join("%d=%d" % tuple(w) for w in rd["writes"]) for rd in json.load(open("life-%s.json" % m))["rounds"]] if a == "rounds" else [a]
for arg in args:
    ws = [tuple(map(int, p.split("="))) for p in arg.split("+")]
    x = Live(m, flash=f0, template=t).run(RUN)
    ans = [x.w(*p) for p in ws]
    mid = []
    for _ in range(3):
        n = x.run(RUN).bank()
        mid.append([n[r] for r, _ in ws])
    z = Live(m, flash=x.flash(), template=t).run(RUN).bank()
    out.append({"writes": ws, "ans": dict(zip([r for r, _ in ws], ans)), "later": dict(zip([r for r, _ in ws], mid[-1])), "after": {r: z[r] for r, _ in ws}})
    if len(ws) > 20:
        json.dump(out[1:], open("rounds-%s.json" % m, "w"))
        print(m, "round:", len(ws), "written; differ after the cold start (written, before, after):",
              {r: (v, w, z[r]) for (r, v), w, s in zip(ws, mid[-1], ans) if s == "ok" and z[r] != v}, flush=True)
        continue
    print(m, arg, ans, "| running:", mid[-1], "| after the cold start:", {r: z[r] for r, _ in ws}, flush=True)
