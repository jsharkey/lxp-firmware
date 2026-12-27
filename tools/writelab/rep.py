#!/usr/bin/env python3
"""Tables from the sweep-*.json files of sweep.py.
    python3 rep.py ranges MODEL STATE      what each register accepts, against models/
    python3 rep.py also MODEL STATE        other registers that a write changes
    python3 rep.py raw MODEL STATE         RAM outside the registers that a write changes
    python3 rep.py states MODEL            registers whose answers differ between the states
"""
import collections
import json
import glob
import sys
from wrcore import data, NAMES
from dongle_data import parse_key

def load(m, st):
    r = json.load(open("sweep-%s-%s.json" % (m, st)))
    r["res"] = {int(k): v for k, v in r["res"].items()}
    r["bank"] = {int(k): v for k, v in r["bank"].items()}
    for v in r["res"].values():
        v["seen"] = {int(k): x for k, x in v["seen"].items()}
    return r

def runs(x):
    return ", ".join(("%d-%d" % (a, b) if a != b else str(a)) + " " + k for a, b, k in x)

def main():
    cmd, m, *st = sys.argv[1:]
    if cmd == "states":
        base = load(m, "default")
        for f in sorted(glob.glob("sweep-%s-*.json" % m)):
            s = f[:-5].split("-")[2]
            r = load(m, s)
            print("==", s, r["setup"], r["control"])
            if s == base["state"]: continue
            for reg, v in r["res"].items():
                b = base["res"][reg]
                if b["runs"] != v["runs"]:
                    print("  HR", reg, "|", runs(b["runs"])[:150], "| ->", runs(v["runs"])[:150], "(start %s -> %s)" % (b["start"], v["start"]))
        return
    r = load(m, st[0])
    d = data(m)["HR"]
    rng = collections.defaultdict(list)
    for k, e in d.items():
        if k == "fields": continue
        for reg in parse_key(k)[0]:
            for x in e if isinstance(e, list) else [e]:
                rng[reg].append("%s %s def=%s" % (str(k) if " b" in str(k) else "", (x.get("range") or {}).get("write"), x.get("default")))
    for reg, v in r["res"].items():
        if cmd == "ranges":
            print("HR", reg, "start", v["start"], "|", runs(v["runs"])[:260], "| yaml:", "; ".join(rng[reg])[:200])
        elif cmd == "also":
            fx = collections.defaultdict(list)
            for val, (a, got, chg, raw) in v["seen"].items():
                for s, x in chg.items():
                    fx[int(s)].append((val, x))
            if fx:
                print("HR", reg, "start", v["start"], "|", "; ".join("HR%d %s->%s (w=%s%s)" % (s, r["bank"][s], sorted({x for _, x in l})[:4], [q for q, _ in l][:6], "…" if len(l) > 6 else "") for s, l in sorted(fx.items())))
        elif cmd == "raw":
            fx = collections.Counter()
            for val, (a, got, chg, raw) in v["seen"].items():
                fx.update(raw)
            print("HR", reg, " ".join("%x*%d" % (a, n) for a, n in sorted(fx.items())[:16]), "…" if len(fx) > 16 else "")
if __name__ == "__main__":
    main()
