#!/usr/bin/env python3
"""
Does the start or the length of a read change what a register says? (read-only RE tool, any factory ARM image)

    REGVER_DIR=... python3 read_span.py [PART ...]     # writes span/NAME.json; needs map/NAME.json from read_map.py
    python3 read_span.py show [PART ...]

From one seeded RAM it reads every register alone, then sends requests from every start in 0-5399 (and 39900-51299 without a serial number on the
images that serve something there) with counts 2, 40 and 127, and compares each word with the single read. The shared buffer and the reply buffer
are filled with words that name their place, and each request is sent again with other words in them, so a stale word is recognised. Each request starts from the same RAM. Per word:

  same       as in the single read
  leftover   the buffer's or the reply's old content, though the single read gives a value or an exception
  differs    another value: the request changes what the register says

Control: the same comparison against a second, differently seeded RAM must find differences.
"""
import collections
import json
import os
import random
import sys

import readlab as L
import read_map as M

FULL = ("lux0860", "eg40266", "eg40195", "loc_ceaa", "lux1311", "lux1452")    # references and the newest 18kPV: every start
OUTDIR = os.path.join(L.DIR, "readlab", "span")


def compare(lab, func, std, m, counts):
    full = any(x in lab.name for x in FULL)                              # elsewhere the numbers between the served ranges are sampled
    starts = [r for r in range(5400) if full or r < 1300 or r >= 4800 or r % 10 == 0]
    if std and any(40000 <= r < 51300 for k in ("ram", "constant", "leftover") for r in M.expand(m["kinds"][k])):
        starts += range(39900, 51300, 1 if full else 7)
    lead = [0] + [r for r in M.expand(m["kinds"]["ram"]) if r % 40 == 0 or r in (500, 5000, 1000, 2000, 4097, 4500)]
    src = M.sources(lab, func, std, sorted(set(lead)), 1 if lab.kind == "bank" else 100)
    def safe(key, seed):
        rng = random.Random(seed)
        ram = M.marks(lab, key)
        b = bytearray(ram)
        for a in src:
            b[a - L.RAM] = rng.choice((0, 1, 2, 3, rng.randrange(256)))
        return bytes(b)
    ram, other, ram2 = safe(0, 21), safe(0x1F33, 21), safe(0, 22)            # `other` differs only in the buffers
    one = {}
    for r in starts:
        v = lab.read(func, r, 1, ram, std)
        one[r] = v if isinstance(v, str) else v[0]
    old = {r for r in starts if not isinstance(one[r], str) and lab.kind == "bank" and lab.read(func, r, 1, other, std) != (one[r],)}
    res = {"differs": {}, "leftover": {}, "requests": 0, "words": 0, "answered": collections.defaultdict(list)}
    for n in counts:
        for s in starts:
            v = lab.read(func, s, n, ram, std)
            res["requests"] += 1
            if isinstance(v, str):
                continue
            res["answered"][n].append(s)
            v2 = lab.read(func, s, n, other, std) if lab.kind == "bank" else v
            for i, x in enumerate(v):
                res["words"] += 1
                r = s + i
                was = one.get(r, "past the sweep")
                stale = x != v2[i]
                if x == was and stale == (r in old):
                    continue
                if stale:
                    e = res["leftover"].setdefault(r, {"alone": was if isinstance(was, str) else "leftover" if r in old else "value", "of": M.place(x) or "reply ?", "start": s, "count": n, "times": 0})
                else:
                    e = res["differs"].setdefault(r, {"alone": "leftover" if r in old else was, "here": x, "start": s, "count": n, "times": 0})
                e["times"] += 1
    res["answered"] = {str(n): M.spans(v) for n, v in res["answered"].items()}
    v = lab.read(func, 0, 40, ram2, std)
    res["control: another RAM differs"] = sum(a != one[i] for i, a in enumerate(v)) if not isinstance(v, str) else v
    return res


def run(name):
    with open(os.path.join(M.OUTDIR, name + ".json")) as f:
        m = json.load(f)
    lab = L.Lab(name)
    out = {"name": name, "model": lab.model, "version": lab.ver}
    for std in (False, True):
        if std and lab.kind == "getter":
            continue
        for func, key in ((4, "IR"), (3, "HR")):
            key += " no serial" if std else ""
            out[key] = compare(lab, func, std, m[key], (2, 40, 127))
    os.makedirs(OUTDIR, exist_ok=True)
    with open(os.path.join(OUTDIR, name + ".json"), "w") as f:
        json.dump(out, f, indent=1)
    return out


def show(o):
    print("== %s App 0x%02X" % (o["name"], o["version"]))
    for key in ("IR", "HR", "IR no serial", "HR no serial"):
        if key not in o:
            continue
        r = o[key]
        print("  %s: %d requests, %d words, control %s" % (key, r["requests"], r["words"], r["control: another RAM differs"]))
        for n, a in r["answered"].items():
            print("     count %s answered from %s" % (n, a))
        by = collections.defaultdict(list)
        for reg, e in r["leftover"].items():
            by[e["alone"], e["of"].split()[0]].append(int(reg))
        for (alone, of), regs in by.items():
            print("     leftover (%s) where the single read gives %s: %s" % (of, alone, M.spans(regs)))
        by = collections.defaultdict(list)
        for reg, e in r["differs"].items():
            by["exception" if isinstance(e["alone"], str) else "value"].append(int(reg))
        for alone, regs in by.items():
            e = r["differs"][str(regs[0])] if str(regs[0]) in r["differs"] else r["differs"][regs[0]]
            print("     differs from single read (%s): %s, e.g. %s" % (alone, M.spans(regs), e))


if __name__ == "__main__":
    arg = sys.argv[1:]
    if arg[:1] == ["show"]:
        for n in L.names(*arg[1:]):
            p = os.path.join(OUTDIR, n + ".json")
            if os.path.exists(p):
                with open(p) as f:
                    show(json.load(f))
    else:
        for n in L.names(*arg):
            run(n)
            print(n, "done", flush=True)
