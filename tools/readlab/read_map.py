#!/usr/bin/env python3
"""
What every register number answers to a read, on any factory ARM image (read-only RE tool).

    REGVER_DIR=... python3 read_map.py [PART ...]      # sweeps the images and writes map/NAME.json, about 1 min each
    python3 read_map.py show [PART ...]                # prints the ranges

Sweeps all 65,536 numbers with func 0x03 and 0x04, one register per request, and classes each one. The framing without a serial number is swept too, but
from 5400 to 39899 and from 51300 up (and from 39900 up on the 12000XP and 6000XP, whose handler is the same for both) only every 16th number. The classes:

  refused    an exception
  leftover   the value is what the shared 0x400-byte register buffer (18kPV family, GridBOSS) or the reply buffer held before the request.
             Shown by filling both with a pattern that names the place, twice with different patterns
  ram        the value follows RAM. Every byte that the register code reads is seeded with 6 patterns, so a value that happens to be 0 counts
  constant   none of these: the same value every time
  silent     no reply at all, or a crash

It also compares RAM before and after each request. `writes` lists the registers whose read changes RAM outside the two buffers, the stack and
what every request changes (the transmit side), under 14 RAM states. A write that needs a rarer state would be missed; read_state.py looks for those.

Controls, run on each image: HR 9 must give the version in the file name in both framings, a seeded register must follow its seed, and count 200 must be refused.
"""
import json
import os
import random
import struct
import sys
import time

from unicorn import UC_HOOK_BLOCK, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_LR

import readlab as L

OUTDIR = os.path.join(L.DIR, "readlab", "map")
WIDE = 0x400                                   # bytes of the shared buffer that the patterns fill


def spans(regs, swept=None):
    """ranges as text; with `swept` a number that wasn't swept doesn't break a range"""
    out, where = [], {r: i for i, r in enumerate(sorted(swept))} if swept else None
    for r in sorted(regs):
        if out and (out[-1][1] == r - 1 or where and where[r] == where[out[-1][1]] + 1):
            out[-1][1] = r
        else:
            out.append([r, r])
    return ", ".join("%d-%d" % (a, b) if a != b else str(a) for a, b in out)


def marks(lab, key):
    """RAM with the buffers full of words that say where they are: 0x4000 + index in the register buffer, 0x8000 + index in the reply"""
    ram = lab.ram
    if lab.buf:
        ram = lab.patch(ram, lab.buf, struct.pack("<512H", *((0x4000 + i) ^ key for i in range(512))))
        ram = lab.patch(ram, lab.reply, struct.pack("<136H", *((0x8000 + i) ^ key for i in range(136))))
    return ram


def place(w):
    """the buffer word that a leftover value was, in either byte order; None if it isn't one"""
    for x in (w, w >> 8 | (w & 0xFF) << 8):
        if 0x4000 <= x < 0x4200:
            return "buffer %d" % (x - 0x4000)
    return None


def sources(lab, func, std, starts, count, rounds=4):
    """RAM bytes that the register code reads, over a few RAM fills so that more branches run"""
    rng, found = random.Random(3), set()
    inside, ret, put = [lab.kind == "getter"], [0], set()

    def block(uc, a, n, u):
        if a & ~1 == lab.ser.get(func):
            inside[0], ret[0] = True, uc.reg_read(UC_ARM_REG_LR) & ~1
            put.clear()
        elif a & ~1 == ret[0]:
            inside[0] = False

    def rd(uc, t, a, n, v, u):
        if inside[0] and L.RAM <= a < L.RAM + L.RAMSZ:
            found.update(x for x in range(a, a + n) if x not in put)

    def wr(uc, t, a, n, v, u):
        if inside[0]:
            put.update(range(a, a + n))
    hooks = [(UC_HOOK_MEM_READ, rd), (UC_HOOK_MEM_WRITE, wr)] + ([(UC_HOOK_BLOCK, block)] if lab.kind == "bank" else [])
    keep = set(range(lab.reply, lab.reply + 0x140)) | (set(range(lab.buf, lab.buf + 0x400)) if lab.buf else {lab.mode})
    for k in range(rounds):
        ram = seeded(lab, found, rng, k) if k else lab.ram
        h = lab.hook(*hooks)
        for s in starts:
            put.clear()
            lab.send(func, s, count, ram, std)
        lab.unhook(h)
        found -= keep
    return found


def seeded(lab, addrs, rng, k):
    """RAM with random bytes at addrs; every third time small ones, so that flags and counts make sense too"""
    b = bytearray(lab.ram)
    for a in addrs:
        b[a - L.RAM] = 0xFF if k == 6 else rng.choice((0, 1, 2, rng.randrange(8))) if k % 3 == 2 else rng.randrange(256)
    return bytes(b)


def recheck(path):
    """a register that shows one bit can keep its value through a few random fills: read the constants of a finished map again with all ones and more fills"""
    d = json.load(open(path))
    lab, moved = L.Lab(d["name"]), {}
    for std in (False, True):
        for func in (4, 3):
            key = ("IR" if func == 4 else "HR") + (" no serial" if std else "")
            k = {n: expand(t) for n, t in d[key]["kinds"].items()}
            regs = sorted(r for r in k["constant"] if r < 1300 or 4900 < r < 5400 or lab.kind == "bank" and (r < 5400 or 39900 <= r < 51300))
            src, rng, seen = sources(lab, func, std, regs if lab.kind == "bank" else range(0, 5400, 100), 1 if lab.kind == "bank" else 100, 2), random.Random(17), {}
            if lab.kind == "getter":                                      # a rare branch may not have run: add what each getter loads by itself
                src |= {a for r in regs if r < 1300 for a in lab.reads(func, r, 1, lab.ram, std)}
            for i in (6, 0, 1, 3, 4, 7):
                ram = seeded(lab, src, rng, i)
                ram = lab.patch(ram, lab.buf, bytes(0x400)) if lab.buf else lab.patch(ram, lab.mode, bytes([lab.ram[lab.mode - L.RAM]]))
                for r in regs:
                    v = lab.read(func, r, 1, ram, std)
                    seen.setdefault(r, set()).add(v if isinstance(v, str) else v[0])
            new = {r for r in regs if len(seen[r]) > 1}
            if new:
                moved[key] = spans(new)
                k["constant"] -= new
                k["ram"] |= new
                swept = set().union(*k.values())
                d[key]["kinds"] = {n: spans(x, swept) for n, x in k.items()}
                d[key]["constants"] = {r: x for r, x in d[key]["constants"].items() if int(r) not in new}
    d["rechecked"] = True
    json.dump(d, open(path, "w"), indent=1)
    return moved


def sweep(lab, func, std):
    base, other = marks(lab, 0), marks(lab, 0x1F33)
    reply = lab.patch(base, lab.reply, other[lab.reply - L.RAM:lab.reply - L.RAM + 0x110]) if lab.buf else base      # only the reply buffer differs
    kind, value, note = {}, {}, {}
    near = [r for r in range(65536) if r < 5400 or 39900 <= r < 51300] + [r for r in range(65536) if 5400 <= r < 39900 or r >= 51300]
    if std:
        near = [r for r in near if (r < 5400 or lab.kind == "bank" and 39900 <= r < 51300) or r % 16 == 0]
    block = {}
    if lab.kind == "getter":                                           # one function per register there: far numbers in blocks of 100
        for r in range(5400, 65436, 100):
            v = lab.read(func, r, 100, base, std)
            if not isinstance(v, str):
                block.update(zip(range(r, r + 100), v))
    for r in near:
        a = (block[r],) if r in block else lab.read(func, r, 1, base, std)
        if isinstance(a, str):
            kind[r] = "refused" if a.startswith("exc") else "silent"
            note[r] = a
        else:
            value[r] = a[0]
    ok = [r for r in near if r in value]
    # does it follow what the buffers held?
    if lab.buf:
        for r in ok:
            b = lab.read(func, r, 1, other, std)
            if b != (value[r],):
                kind[r] = "leftover"
                c = lab.read(func, r, 1, reply, std)
                note[r] = place(value[r]) or "buffer ?" if c == (value[r],) else "reply"
    # does it follow RAM?
    rest = [r for r in ok if r not in kind]
    lead = [r for r in rest if r < 5400 or 39900 <= r < 51300]
    if lab.kind == "bank":
        starts = sorted({lead[0]} | {r for r in lead if r - 1 not in lead} | {r for r in range(0, 51300, 40) if r in value})
        src = sources(lab, func, std, starts, 1)
    else:
        src = sources(lab, func, std, range(0, 5400, 100), 100)
    rng, seen = random.Random(5), {r: {value[r]} for r in rest}
    tail = [r for r in rest if r not in set(lead)]
    for k in range(6):
        ram = seeded(lab, src, rng, k)
        ram = lab.patch(ram, lab.buf, bytes(0x400)) if lab.buf else ram
        for r in lead:
            v = lab.read(func, r, 1, ram, std)
            seen[r].add(v if isinstance(v, str) else v[0])
        i = 0
        while i < len(tail):                                           # far numbers in blocks: nothing there but constants
            j = i
            while j + 1 < len(tail) and tail[j + 1] == tail[j] + 1 and j - i < 99:
                j += 1
            v = lab.read(func, tail[i], j - i + 1, ram, std)
            for q, r in enumerate(tail[i:j + 1]):
                x = v if not isinstance(v, str) else lab.read(func, r, 1, ram, std)
                seen[r].add(x if isinstance(x, str) else x[q] if x is v else x[0])
            i = j + 1
    for r in rest:
        kind[r] = "ram" if len(seen[r]) > 1 else "constant"
    return kind, value, note, src


def side_effects(lab, func, std, regs, src):
    """{register: RAM addresses its read changes}, beyond what a read of HR 0 / IR 0 changes"""
    rng = random.Random(9)
    fills = [lab.ram] + [seeded(lab, src, rng, k) for k in range(4)]
    for v in (0, 1, 2, 3, 4, 5, 7, 0x55, 0xFF):
        b = bytearray(lab.ram)
        for a in src:
            b[a - L.RAM] = v
        fills.append(bytes(b))
    skip = lab.own()
    out, usual_all = {}, set()
    near = sorted(regs)
    edges = {r for r in near if r - 1 not in regs or r + 1 not in regs} | {248} & set(regs)
    some = [r for r in near if r in edges or r % 25 == 0]

    def changed(ram, r, n=1):
        lab.send(func, r, n, ram, std)
        now = lab.after()
        if now == ram:
            return set()
        return {i for q in range(0, L.RAMSZ, 256) if now[q:q + 256] != ram[q:q + 256] for i in range(q, q + 256) if now[i] != ram[i]} - skip
    for k, ram in enumerate(fills):
        usual = changed(ram, 0) | changed(ram, 1) | changed(ram, 17)          # the transmit side
        usual_all |= usual
        if lab.kind == "bank":                                               # one call fills the whole block, so only its start matters
            for r in near if k in (1, 10) else some:
                d = changed(ram, r) - usual
                if d:
                    out.setdefault(r, set()).update(L.RAM + i for i in d)
        else:
            for a in range(0, near[-1] + 1, 100):
                if changed(ram, a, 100):
                    for r in range(a, a + 100):
                        d = changed(ram, r)
                        if d:
                            out.setdefault(r, set()).update(L.RAM + i for i in d)
    usual = usual_all
    return out, sorted(L.RAM + i for i in usual)


def run(name):
    t = time.time()
    lab = L.Lab(name)
    ver = lab.ver << 8
    res = {"name": name, "model": lab.model, "version": lab.ver, "entry": lab.entry, "reply": lab.reply, "buffer": lab.buf, "serializers": lab.ser}
    v = [lab.read(3, 9, 1, None, s) for s in (False, True)]
    res["controls"] = {"HR 9 high byte is the version, both framings": all(not isinstance(x, str) and x[0] & 0xFF00 == ver for x in v),
                       "count 200 is refused": str(lab.read(4, 0, 200)).startswith("exc")}
    for std in (False, True):
        for func in (4, 3):
            key = ("IR" if func == 4 else "HR") + (" no serial" if std else "")
            kind, value, note, src = sweep(lab, func, std)
            regs = [r for r in kind if kind[r] in ("ram", "constant", "leftover") and (r < 5400 or 39900 <= r < 51300)]
            side, usual = side_effects(lab, func, std, regs, src) if lab.kind == "bank" or not std else ({}, [])
            res[key] = {"kinds": {k: spans((r for r in kind if kind[r] == k), kind) for k in ("ram", "constant", "leftover", "refused", "silent")},
                        "constants": {str(r): value[r] for r in sorted(kind) if kind[r] == "constant" and value[r]},
                        "leftover": {str(r): note[r] for r in sorted(kind) if kind[r] == "leftover"},
                        "exceptions": sorted({note[r] for r in kind if kind[r] in ("refused", "silent")}),
                        "seeded bytes": len(src), "writes": {str(r): ["%08x" % a for a in sorted(a)][:40] for r, a in sorted(side.items())},
                        "every request writes": ["%08x" % a for a in usual][:40]}
    res["controls"]["IR 1 follows a RAM seed"] = 1 in expand(res["IR"]["kinds"]["ram"])
    res["seconds"] = round(time.time() - t)
    os.makedirs(OUTDIR, exist_ok=True)
    with open(os.path.join(OUTDIR, name + ".json"), "w") as f:
        json.dump(res, f, indent=1)
    return res


def expand(text):
    out = set()
    for p in filter(None, text.split(", ")):
        a, _, b = p.partition("-")
        out.update(range(int(a), int(b or a) + 1))
    return out


def show(res):
    print("== %s %s App 0x%02X  controls %s" % (res["name"], res["model"], res["version"], res["controls"]))
    for key in ("IR", "HR", "IR no serial", "HR no serial"):
        r = res[key]
        print(" ", key, "exceptions", r["exceptions"])
        for k, v in r["kinds"].items():
            if v:
                print("    %-9s %s" % (k, v if len(v) < 900 else v[:900] + " ..."))
        left = sorted({v.split()[0] for v in r["leftover"].values()})
        print("    leftover from: %s; reads that write RAM: %s" % (left, {k: v[:4] for k, v in list(r["writes"].items())[:6]} or "none"))


if __name__ == "__main__":
    if sys.argv[1:2] == ["recheck"]:
        for f in sorted(os.listdir(OUTDIR)):
            if f.endswith(".json") and not json.load(open(os.path.join(OUTDIR, f))).get("rechecked"):
                print(f[:-5], recheck(os.path.join(OUTDIR, f)), flush=True)
        sys.exit()
    arg = sys.argv[1:]
    if arg[:1] == ["show"]:
        for n in L.names(*arg[1:]):
            p = os.path.join(OUTDIR, n + ".json")
            if os.path.exists(p):
                with open(p) as f:
                    show(json.load(f))
    else:
        for n in L.names(*arg):
            res = run(n)
            print(n, res["seconds"], "s", res["controls"], flush=True)
