#!/usr/bin/env python3
"""What EG4's own battery images send, straight into the inverter Apps.   . env.sh; python3 t_pack.py frames | feed MODEL
The battery side runs the image's own frame builders (tools/batt_status_words.py, class Pack: the builder is called directly, its readings are seeded: 53.00 V,
SOC 50, charge limit 50 A or what the image makes of it). The inverter side is battlab.py: CAN receive interrupt and the App's own tasks."""
import sys
from battlab import *
import batt_status_words as W

NAMES = {0: "EG4/LUX", 1: "GRW", 2: "SLK", 3: "DY", 4: "MGR", 5: "VCT", 6: "LUX", 7: "SMA", 8: "8"}
def presets(p): return range(0, 9) if p.old else range(5)
def show(f): return "; ".join("%x %s" % (i, bytes(d).hex()) for i, d in sorted(f.items()))
if __name__ == "__main__":
    packs = list(W.OLD) + list(W.NEW)
    if sys.argv[1] == "frames":
        for n in packs:
            p = W.Pack(n)
            for k in presets(p): print(n, "preset", k, NAMES[k] if p.old else "", show(p.frames(k, {})))
            if p.old: print(n, "RS485 words", p.rs485_words({}), "at -20 A:", p.rs485_words({1: 0x10000 - 2000})[:8])
            sys.stdout.flush()
    else:
        m = sys.argv[2]; r = Rig(m); seen = {}
        for n in ("IN280-Z03T13", "LL100-Z02T19", "WM314-Z03T21"):
            p = W.Pack(n)
            for k in presets(p):
                f = p.frames(k, {}); key = show(f)
                if key in seen: continue
                seen[key] = 1
                res = {}
                for c in (0, 1, 2, 3, 5, 6, 7, 8, 10, 12, 14, 16, 17, 18, 19, 20, 21, 22):
                    r.load(r.base); r.brand(c); r.run(1500); a = r.ir()
                    for _ in range(4): r.can(*f.items()); r.run(1000)
                    b = r.ir()
                    if b[5] or b[4] > 5 or b[98]: res.setdefault(" ".join("%d=%d" % (q, b[q]) for q in (4, 5, 62, 81, 82, 83, 84, 87, 90, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 106)), []).append(c)
                print("==", n, "preset", k, NAMES[k] if p.old else "", "->", m)
                for v, c in res.items(): print("   codes", c, v)
                sys.stdout.flush()
