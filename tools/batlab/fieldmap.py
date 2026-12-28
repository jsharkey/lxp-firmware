#!/usr/bin/env python3
"""Which bit of which CAN frame ends up in which bit of which register, per battery code.
    . env.sh; python3 fieldmap.py MODEL CODE [CODE ...]   -> res/fields-MODEL.json, needs res/ids-MODEL.json (idscan.py)
Every frame that idscan.py found is sent with zeros, then again with exactly one bit set; the difference with the all-zero run is the map. Through the CAN1
receive interrupt and the image's own tasks."""
import json, os, sys, time
from battlab import *

def linear(d):
    """{(byte, bit): delta} -> text such as 'le16@0 x0.1', or the single bits"""
    out, left = [], dict(d)
    for name, n, order in (("le16", 2, 1), ("be16", 2, -1), ("u8", 1, 1)):
        for o in range(9 - n):
            w = {}
            for k in range(n):
                for b in range(8):
                    x = left.get((o + (k if order > 0 else n - 1 - k), b))
                    if x is not None: w[8 * k + b] = x
            for lo, hi in ((0, 8 * n), (0, 8 * n - 1), (0, 7), (4, 8)):
                if hi - lo < (8 if n > 1 else 4): continue
                sub = {i: v for i, v in w.items() if lo <= i < hi}
                if n > 1 and not any(i >= 8 for i in sub): continue
                if len(sub) < 3 or n > 1 and (sum(i < 8 for i in sub) < 2 or sum(i >= 8 for i in sub) < 2): continue
                sub = {i: v % 65536 for i, v in sub.items()}
                top = max(sub, key=lambda i: abs(sub[i]) if sub[i] > 0 else 0)
                a = sub[top] / 2 ** top
                if a <= 0: continue
                if all(abs((sub.get(i, 0) - a * 2 ** i)) <= 1 or (sub.get(i, 0) - round(a * 2 ** i)) % 65536 in (0, 65535, 1) for i in range(lo, hi)):
                    out.append("%s@%d x%.4g%s" % (name, o, a, "" if (lo, hi) == (0, 8 * n) else " bits %d-%d" % (lo, hi - 1)))
                    for i in sub:
                        k, b = divmod(i, 8); left.pop((o + (k if order > 0 else n - 1 - k), b))
                    break
    out += ["byte %d bit %d -> %+d" % (o, b, v) for (o, b), v in sorted(left.items())]
    return out

if __name__ == "__main__":
    m, codes = sys.argv[1], sys.argv[2:]
    ids = json.load(open("res/ids-%s.json" % m))
    out = "res/fields-%s.json" % m
    res = json.load(open(out)) if os.path.exists(out) else {}
    r = Rig(m)
    for c in codes:
        t0 = time.time()
        fr = {int(k, 16): bytes(8) for k in ids[c] if m in ("18kpv", "18kpv2a", "xr60") or not 0x400 <= int(k, 16) < 0x800}
        r.load(r.base); r.brand(int(c)); r.run(1200)
        s0 = r.save()
        off = r.ir()
        r.can(*fr.items()); r.run(300); s = r.save()
        def probe(change):
            r.load(s); r.can(*(dict(fr, **change)).items()) if False else r.can(*{**fr, **change}.items()); r.run(300); return r.ir()
        base = probe({})
        seen = {}
        for i in fr:
            for o in range(8):
                for b in range(8):
                    d = bytearray(8); d[o] = 1 << b
                    for k, v in probe({i: bytes(d)}).items():
                        if v != base[k]:
                            seen.setdefault(k, {}).setdefault(i, {})[o, b] = v - base[k]
        res[c] = {"before": off, "zeros": base, "raw": {k: {"%x" % i: {"%d.%d" % ob: x for ob, x in d.items()} for i, d in v.items()} for k, v in seen.items()}, "map": {k: {"%x" % i: linear(d) for i, d in v.items()} for k, v in sorted(seen.items())}}
        json.dump(res, open(out, "w"))
        print("==", m, "code", c, "%.0fs" % (time.time() - t0), "| never moved:", [k for k in base if k not in seen], "| zeros give", {k: v for k, v in base.items() if v}, "| before any frame", {k: v for k, v in off.items() if v})
        for k, v in res[c]["map"].items():
            print("  IR", k, "; ".join("%s: %s" % (i, ", ".join(x[:6]) + (" +%d" % (len(x) - 6) if len(x) > 6 else "")) for i, x in v.items()), flush=True)
