#!/usr/bin/env python3
"""
Compare the served maps of read_map.py with data/models/ and data/newer/ (read-only, light).

    python3 read_compare.py [PART ...]                 # needs map/NAME.json

For the reference image of each model it lists registers that models/ calls not served but the image serves from RAM, that models/ gives a meaning but the
image answers with a constant, leftovers or an error, and those that models/ says are always 0 but follow RAM. Then, per version, how the served map moves.
"""
import glob
import json
import os
import re
import sys

import yaml

import read_map as M

DATA = os.path.join(M.L.HERE, "..", "..", "docs/wiring/ARM-UART5-dongle/data/")
FILE = {"12000XP": "12000xp", "18kPV": "18kpv", "6000XP": "6000xp", "XR 60": "xr60", "GridBOSS": "gridboss"}
REFERENCE = ("loc_ceaa", "lux0860", "lux1311", "eg40266", "eg40195")


def nums(text):
    out = set()
    for p in str(text or "").split(","):
        a = [int(x) for x in re.findall(r"\d+", p)]
        if a:
            out |= set(range(a[0], a[-1] + 1))
    return out


def load(name):
    d = json.load(open(os.path.join(M.OUTDIR, name)))
    return d, {k: {r: kind for kind, t in d[k]["kinds"].items() for r in nums(t)} for k in ("IR", "HR", "IR no serial", "HR no serial")}


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    files = [f for f in sorted(os.listdir(M.OUTDIR)) if f.endswith(".json") and (len(sys.argv) < 2 or any(p in f for p in sys.argv[1:]))]
    for f in files:
        if not any(r in f for r in REFERENCE):
            continue
        d, kind = load(f)
        m = yaml.safe_load(open(DATA + "models/%s.yaml" % FILE[d["model"]]))
        print("== %s %s App 0x%02X" % (d["name"], d["model"], d["version"]))
        for sp in ("IR", "HR"):
            k = kind[sp]
            get = lambda name: nums((m.get(name) or {}).get(sp))
            no, zero, open_ = get("not_served"), get("always_0"), get("not_assessed")
            keys, dead = set(), set()
            for key, e in (m.get(sp) or {}).items():
                r = nums(str(key).split(" b")[0])
                (dead if isinstance(e, dict) and e.get("rating") == "not_served" else keys).update(r)
            say = lambda what, regs: regs and print("   %s %s: %s" % (sp, what, M.spans(regs)))
            for w in ("constant", "leftover", "refused"):
                say("called not served, and it is %s" % w, {r for r in no if k.get(r) == w})
            say("called not served, but follows RAM", {r for r in no | dead - keys if k.get(r) == "ram"})
            for w in ("constant", "leftover", "refused"):
                say("has a field, but is %s" % w, {r for r in keys - no if k.get(r) == w})
            say("called always 0, but follows RAM", {r for r in zero if k.get(r) == "ram"})
            say("not assessed, and it follows RAM", {r for r in open_ if k.get(r) == "ram"})
            say("not assessed, constant", {r for r in open_ if k.get(r) == "constant"})
            rest = {r for r in k if k[r] == "ram"} - keys - no - zero - open_
            say("follows RAM, but models/ doesn't mention it", rest)
            say("constant and not mentioned", {r for r in k if k[r] == "constant" and r < 5200} - keys - no - zero - open_)
            say("leftover and not mentioned", {r for r in k if k[r] == "leftover" and r < 5200} - keys - no - zero - open_)
            say("nonzero constants", {int(r) for r in d[sp]["constants"]})
    print("\nper version")
    for f in sorted(files, key=lambda f: (json.load(open(os.path.join(M.OUTDIR, f)))["model"], json.load(open(os.path.join(M.OUTDIR, f)))["version"])):
        d, kind = load(f)
        for sp in ("IR", "HR", "IR no serial", "HR no serial"):
            t = d[sp]["kinds"]
            print("%-9s 0x%02X %-12s leftover %-50s last served %s" % (d["model"], d["version"], sp, t.get("leftover") or "none", max([r for r, k in kind[sp].items() if k == "ram"] or [-1])))
