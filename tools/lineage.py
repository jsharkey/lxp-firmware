#!/usr/bin/env python3
"""
Is a family's firmware one line, or did it fork? (read-only RE tool, docs/82)

    python3 tools/lineage.py steps    [CODE ...]     every ARM App in order: likeness to its neighbours, and the fork test
    python3 tools/lineage.py controls                the same test on known side branches, to show that it can fail
    python3 tools/lineage.py families                the nearest App of every other firmware code

Reads the hex files of ../lxp-factory (LXP_FACTORY). ARM only: it needs capstone, and there is none for the C28x DSP.

Each function becomes a hash of its instructions, with branch targets, RAM and flash addresses and structure offsets masked,
and constants and strings kept. An image is the set of its hashes.

    like   2 * shared / (functions of A + functions of B), with the image before
    new    functions that the image before doesn't have: changed or added. This is the reading work of the step
    back   the fork test: functions that both neighbours have and this image lacks. On one line, code that went away stays away,
           so it is about 0. A side branch lacks what the line changed before and after it, and scores higher.
           It can't judge the first and last image, and a side branch with very few changes can still score 0.
"""
import concurrent.futures
import csv
import hashlib
import os
import re
import struct
import subprocess
import sys
import tempfile

from capstone import CS_ARCH_ARM, CS_MODE_MCLASS, CS_MODE_THUMB, Cs

HERE = os.path.dirname(os.path.abspath(__file__))
FACTORY = os.environ.get("LXP_FACTORY", os.path.join(HERE, "..", "..", "lxp-factory"))
OURS = ["FAAB", "CEAA", "CCAA", "IAAB", "FCAA"]
FLASH = 0x08000000
LONGEST = 3000  # instructions: a longer "function" is data read as code


def base_of(b):
    """Offset of the App's vector table: the last place that looks like one, as a bootloader's may come first."""
    hit = None
    for at in range(0, len(b) - 0x100, 0x400):
        v = struct.unpack_from("<16I", b, at)
        if 0x20000000 < v[0] <= 0x20040000 and all(x & 1 and FLASH < x < FLASH + len(b) for x in (*v[1:7], v[11], v[14], v[15])):
            hit = at
    return hit


def functions(b):
    """{hash: instructions} of one flat image."""
    n, base = len(b), base_of(b)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)

    def half(o):
        return struct.unpack_from("<H", b, o)[0] if 0 <= o <= n - 2 else 0

    def word(o):
        return struct.unpack_from("<I", b, o)[0] if 0 <= o <= n - 4 else 0

    def push(o):
        return half(o) & 0xFF00 == 0xB500 and half(o) != 0xB5FF or half(o) == 0xE92D and half(o + 2) & 0xF000 == 0x4000

    starts = {word(o) - 1 - FLASH for o in range(base, n - 4, 4) if word(o) & 1 and FLASH + base + 0x100 < word(o) < FLASH + n and push(word(o) - 1 - FLASH)}
    for o in range(base + 0x100, n - 4, 2):
        if push(o):
            p = half(o - 2)
            if p in (0x4770, 0, 0xBF00) or p & 0xFF00 == 0xBD00 or half(o - 4) == 0xE8BD or p & 0xF800 == 0xE000:
                starts.add(o)
    out, seen, work = {}, set(starts), sorted(starts, reverse=True)

    def add(o):
        if base + 0x100 <= o < n - 4 and not o & 1 and o not in seen:
            seen.add(o)
            work.append(o)

    while work:
        at = work.pop()
        text, pool, far, cur, done = [], set(), at, at, False
        while not done and cur < n - 4 and cur - at < 0x8000 and len(text) < LONGEST:
            got = False
            for i in md.disasm(b[cur:cur + 0x400], FLASH + cur):
                here, got = i.address - FLASH, True
                cur = here + i.size
                m, s = i.mnemonic.replace(".w", "").replace(".n", ""), i.op_str
                lit = re.search(r"\[pc, #(0x[0-9a-f]+|\d+)\]", s)
                if lit and m.startswith("ldr"):
                    slot = ((i.address + 4) & ~3) + int(lit[1], 0) - FLASH
                    pool.add(slot)
                    v = word(slot)
                    s = "RAM" if 0x20000000 <= v < 0x20040000 else hex(v)
                    if FLASH <= v < FLASH + 0x80000:
                        z, s = b[v - FLASH:v - FLASH + 40].split(b"\0")[0], "FLASH"
                        if len(z) > 3 and all(32 <= k < 127 for k in z):
                            s = '"' + z.decode() + '"'
                        elif v & 1 and push(v - 1 - FLASH):
                            add(v - 1 - FLASH)
                elif m == "bl":
                    add(int(s.split("#")[-1], 0) - FLASH)
                    s = "T"
                elif m[0] == "b" and "#" in s or m[:2] == "cb":
                    t = int(s.split("#")[-1], 0) - FLASH
                    if at <= t < at + 0x8000:
                        far = max(far, t)
                    s = s.split("#")[0] + "T"
                else:
                    s = re.sub(r"(\[[^\]]*), #[^\]]+\]", r"\1,D]", s)
                text.append(m + " " + s)
                if m in ("tbb", "tbh"):  # skip the table that follows
                    last = next((x for x in text[::-1] if x.startswith("cmp") and "#" in x), "cmp #0")
                    k, size = int(last.split("#")[-1], 0) + 1, 1 if m == "tbb" else 2
                    far = max([far] + [cur + 2 * (b[cur + j] if size == 1 else half(cur + 2 * j)) for j in range(k) if cur + j < n])
                    cur = (cur + k * size + 1) & ~1
                    break
                if here >= far and (m in ("bx", "b") or "pc" in s and m.startswith(("pop", "ldm")) or m.startswith("ldr") and s.startswith("pc")):
                    done = True
                    break
                if cur in pool or m == "b" and cur + 2 in pool:  # step over a literal pool
                    while cur in pool or cur + 2 in pool:
                        cur += 4 if cur in pool else 2
                    break
            if not got:
                break
        if done:
            end = cur + 2 if cur + 2 in pool else cur
            while end in pool:
                end += 4
            if push(end):
                add(end)
            if 10 <= len(text) < LONGEST:
                out[hashlib.md5("\n".join(text).encode()).hexdigest()] = len(text)
    return out


def load(path):
    with tempfile.TemporaryDirectory() as d:
        flat = os.path.join(d, "x.bin")
        subprocess.run([sys.executable, os.path.join(HERE, "hex2bin.py"), path, flat], capture_output=True)
        if not os.path.exists(flat):
            return None
        with open(flat, "rb") as h:
            b = h.read()
    at = base_of(b)
    return None if at is None else (FLASH + at, functions(b))


def key(name):
    """(version, date) from a file name."""
    s = re.sub(r"^[a-z]+\d*_(APP_PCS_)?", "", name)
    d = re.search(r"(?:20)?(2[0-6][01]\d[0-3]\d)", s)
    return re.sub("x", "", re.search(r"(?:[A-Ia-i][A-Za-z]{3}|EXT\d)[-_](\w+?)(_|\)|$)", s)[1]).upper(), d[1] if d else "", name


def apps(codes=None):
    """{code: [(name, base, functions)]} in version order. Packed copies are left out, unless there is no plain one."""
    arch, todo = os.path.join(FACTORY, "firmware_archive"), []
    with open(os.path.join(arch, "index.csv"), encoding="utf-8") as h:
        rows = [r["path"] for r in csv.DictReader(h)]
    for p in rows:
        code, name = p.split("/")[1], os.path.basename(p)
        if p.startswith("other/") and "_EXT2-" in p:
            code = "FAAB"  # the 18kPV's plain App 1C is only there under this name
        elif not p.startswith("PCS/") or code == "other":
            continue
        if name.endswith(".bin"):
            if code != "FCAA":
                continue
            p = p[:-4] + ".unpacked.hex"
        todo.append((code, re.sub(r"(_ENC)?\.(hex|bin)$", "", name), os.path.join(arch, p)))
    todo.append(("CEAA", "loc_ceaa-07xx_vE_260214", os.path.join(FACTORY, "12000xp/arm-firmware/ceaa-07xx_vE_260214_Br7k5_2.hex")))
    todo = [t for t in todo if not codes or t[0] in codes]
    out = {}
    with concurrent.futures.ProcessPoolExecutor() as pool:
        for (code, name, _), got in zip(todo, pool.map(load, [t[2] for t in todo])):
            if got:
                out.setdefault(code, []).append((name, *got))
    for v in out.values():
        v.sort(key=lambda t: key(t[0]))
    return out


def like(a, b):
    return 2 * len(a.keys() & b.keys()) / (len(a) + len(b))


def back(a, x, b):
    return len((a.keys() & b.keys()) - x.keys())


def steps(codes):
    for code, images in apps(codes or OURS).items():
        print(f"\n{code}\n{'image':46s} {'App base':>10s} {'like':>6s} {'new':>4s} {'back':>4s}")
        for i, (name, at, f) in enumerate(images):
            p, q = images[i - 1][2] if i else None, images[i + 1][2] if i + 1 < len(images) else None
            print(f"{name[:46]:46s} {at:#010x} {f'{like(p, f):.3f}' if p else '':>6s} {len(f.keys() - p.keys()) if p else '':>4} "
                  f"{back(p, f, q) if p and q else '':>4}")


def controls(_):
    every = {n: f for v in apps().values() for n, _, f in v}
    print("A side branch put between two images of the line. back should be well above the 0-1 of the real ones.")
    for a, x, b in (("ceaa-04", "cfaa-05xx_vE_250325", "ceaa-05"), ("ceaa-05", "cfaa-07", "ceaa-06"), ("ceaa-06", "cfaa-0D", "ceaa-07"),
                    ("FAAB-1Bxx", "HAAA-05", "EXT2-1C"), ("EXT2-1C", "FBAB-03", "1Exx_20241120"), ("ccaa-xx0A", "cBaa-xx80", "ccaa-xx0Bxx_6")):
        fa, fx, fb = (next(f for n, f in every.items() if k in n) for k in (a, x, b))
        print(f"  {a:12s} [{x:20s}] {b:14s} back {back(fa, fx, fb):3d}")


def families(_):
    every = apps()
    for code, images in sorted(every.items()):
        best = sorted(((max((like(f, g), n, m) for n, _, f in images for m, _, g in others)), c) for c, others in every.items() if c != code)[::-1][:3]
        print(code, "; ".join(f"{c} {s:.2f} ({n[:22]} ~ {m[:22]})" for (s, n, m), c in best))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what not in ("steps", "controls", "families"):
        sys.exit(__doc__)
    globals()[what](sys.argv[2:])
