#!/usr/bin/env python3
"""
The ledger of one firmware step: everything that differs between two versions of an App, for a reader to judge (docs/82).

    python3 tools/changelog_ledger.py build A B DIR      write DIR/ledger.yaml and one diff per item in DIR/diff/
    python3 tools/changelog_ledger.py check DIR          is every item judged? Exit code 1 if not

A and B are parts of image names, as for tools/regver.py, whose function matching this uses ($REGVER_DIR). The diffs are decompiled
proprietary code: DIR must be outside every repo, and `build` refuses one inside.

Kinds of item:
    changed   a matched function whose instructions or constants differ
    offsets   the same instructions, but another structure offset or another variable: usually a moved field, sometimes a real change
    new gone  a function without a partner in the other version. Two of them may still be one that was rewritten
    data      bytes outside the code that differ, once pointers are masked: tables, defaults, strings
The verdicts are behavior, internal, same and unknown. The last three need a reason in `why`, and behavior needs entry numbers in `entries`.
"""
import collections
import difflib
import os
import re
import struct
import subprocess
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regver  # noqa: E402

VERDICTS = ("behavior", "internal", "same", "unknown")
FLASH = regver.FLASH


def decompiled(name):
    """{address: C} of an image"""
    with open(os.path.join(regver.DIR, "dec", name + ".c")) as h:
        parts = re.split(r"^// ===== \S+ @([0-9a-f]{8})\n", h.read(), flags=re.M)
    return {int(a, 16): c for a, c in zip(parts[1::2], parts[2::2])}


def pools(img):
    """{address: value} of the literals that instructions load"""
    out = {}
    with open(os.path.join(regver.DIR, "refs", img.name + ".txt")) as h:
        for line in h:
            text = line.split("\t")[2]
            hit = re.search(r"\[0x([0-9a-f]{8})\]", text)
            if hit and text.startswith("ldr"):
                out[int(hit[1], 16)] = img.word(int(hit[1], 16))
    return out


def literals(text, pool):
    """C with the value of each literal in place of its address, which differs in every version"""
    def swap(hit):
        v = pool.get(int(hit[1], 16))
        return hit[0] if v is None else "%#x" % v if v < FLASH or v >= 0x40000000 else "0x%08x" % v
    return re.sub(r"\b_?(?:PTR_)?(?:DAT|LAB|FUN)?_(08[0-9a-f]{6})\b", swap, text)


def translate(text, m):
    """A's C with its RAM and function names turned into B's, so that a diff shows only real differences"""
    def swap(hit):
        a = int(hit[2], 16)
        to = m.fmap.get(a) if hit[1] in ("FUN_", "func_0x") else regver.base(m, a)
        return hit[1] + "%08x" % to if to else hit[0]
    return re.sub(r"(FUN_|func_0x|_?DAT_|PTR_DAT_|0x)([02][08][0-9a-f]{6})\b", swap, text)


def data_words(img):
    """[(address, value)] of the halfwords no instruction covers, with pointers and blank flash masked. Ghidra marks literal pools as data,
    but they are only constants and addresses of code that is compared anyway, so the ones that instructions load are left out."""
    n, code = len(img.data), bytearray(len(img.data))
    with open(os.path.join(regver.DIR, "refs", img.name + ".txt")) as h:
        for line in h:
            a, _, text, refs = line.rstrip("\n").split("\t")
            o = int(a, 16) - FLASH
            size = 4 if struct.unpack_from("<H", img.data, o)[0] >= 0xE800 else 2      # Thumb-2's 32-bit instructions
            code[o:o + size] = b"\1" * size
            pool = re.search(r"\[0x([0-9a-f]{8})\]", text)
            if text.startswith("ldr") and pool:
                p = int(pool[1], 16) - FLASH
                if 0 <= p < n:
                    code[p:p + 4] = b"\1" * 4
    out, o = [], regver_base(img)
    while o < n - 3:
        v = struct.unpack_from("<I", img.data, o)[0]
        if not o & 3 and not any(code[o:o + 4]) and (FLASH + 0x100 < v < FLASH + n or regver.RAM <= v < regver.RAM_END):
            out.append((FLASH + o, "ptr"))
            o += 4
            continue
        h = v & 0xFFFF
        if not code[o] and h not in (0, 0xFFFF):
            out.append((FLASH + o, h))
        o += 2
    return out


def regver_base(img):
    import lineage
    return lineage.base_of(img.data)


def data_changes(A, B):
    a, b = data_words(A), data_words(B)
    out = []
    for op, i, j, k, m in difflib.SequenceMatcher(None, [x[1] for x in a], [x[1] for x in b], False).get_opcodes():
        if op == "equal":
            continue
        if out and i - out[-1][1] <= 8 and k - out[-1][3] <= 8:      # close together: one item
            out[-1][1], out[-1][3] = j, m
        else:
            out.append([i, j, k, m])
    # a table that only moved is one run gone here and the same run new there: cut the common pieces out of both
    gone, new = [[i, j] for i, j, _, _ in out if j > i], [[k, m] for _, _, k, m in out if m > k]
    va, vb, moved = [x[1] for x in a], [x[1] for x in b], 0
    again = True
    while again:
        again = False
        for g in gone:
            for n in new:
                hit = difflib.SequenceMatcher(None, va[g[0]:g[1]], vb[n[0]:n[1]], False).find_longest_match()
                if hit.size >= 8 or hit.size and hit.size == g[1] - g[0] == n[1] - n[0]:
                    x, y = g[0] + hit.a, n[0] + hit.b
                    gone = [t for t in gone if t is not g] + [t for t in ([g[0], x], [x + hit.size, g[1]]) if t[1] > t[0]]
                    new = [t for t in new if t is not n] + [t for t in ([n[0], y], [y + hit.size, n[1]]) if t[1] > t[0]]
                    moved, again = moved + hit.size, True
                    break
            if again:
                break
    left = []
    for i, j, k, m in out:      # what is left, still side by side where it was
        ga, nb = [t for t in gone if i <= t[0] and t[1] <= j], [t for t in new if k <= t[0] and t[1] <= m]
        if len(ga) <= 1 and len(nb) <= 1:
            left += [[*(ga or [[i, i]])[0], *(nb or [[k, k]])[0]]] * bool(ga or nb)
        else:                   # in pieces, as parts of it moved
            left += [[*t, k, k] for t in sorted(ga)] + [[i, i, *t] for t in sorted(nb)]
    return a, b, left, moved


def pair_rest(m):
    """Partners for what Match leaves over: equal little functions in order, then rewritten ones that are weakly alike"""
    fa, fb = m.a.funcs, m.b.funcs
    by = collections.defaultdict(lambda: ([], []))
    for x in sorted(set(fa) - set(m.fmap)):
        by[fa[x].key][0].append(x)
    for y in sorted(set(fb) - set(m.fmap.values())):
        by[fb[y].key][1].append(y)
    m.fmap.update(p for xs, ys in by.values() for p in zip(xs, ys))
    taken = set(m.fmap.values())
    weak = sorted(((m.like(fa[x], fb[y]), x, y) for x in fa if x not in m.fmap for y in fb if y not in taken
                   if len(fa[x].ins) > 20 and 0.5 < len(fa[x].ins) / len(fb[y].ins) < 2), reverse=True)
    for s, x, y in weak:
        if s > 0.15 and x not in m.fmap and y not in taken:
            m.fmap[x] = y
            taken.add(y)


def show(words, i, j):
    lines = []
    for n in range(i, j, 8):
        row = words[n:min(n + 8, j)]
        raw = b"".join(struct.pack("<H", w) for _, w in row if w != "ptr")
        lines.append("%08x  %-40s %s\n" % (row[0][0], " ".join("ptr" if w == "ptr" else "%04x" % w for _, w in row),
                                          "".join(chr(c) if 32 <= c < 127 else "." for c in raw)))
    return lines


def build(a, b, where):
    where = os.path.abspath(where)
    os.makedirs(os.path.join(where, "diff"), exist_ok=True)
    if subprocess.run(["git", "-C", where, "rev-parse"], capture_output=True).returncode == 0:
        sys.exit(where + " is inside a git repository. The diffs are proprietary: choose a place outside.")
    if os.path.exists(os.path.join(where, "ledger.yaml")):
        sys.exit("there is a ledger already: " + where)
    A, B = regver.image(regver.find(a)), regver.image(regver.find(b))
    m = regver.Match(A, B)
    pair_rest(m)
    pa, pb = pools(A), pools(B)
    ca = {x: literals(c, pa) for x, c in decompiled(A.name).items()}
    cb, items = {y: literals(c, pb) for y, c in decompiled(B.name).items()}, []

    def item(kind, x, y, size, note, text):
        n = len(items) + 1
        items.append({"id": n, "kind": kind, "a": "%08x" % x if x else None, "b": "%08x" % y if y else None, "size": size,
                      "note": note, "verdict": None, "why": None, "entries": []})
        with open(os.path.join(where, "diff", "%03d.txt" % n), "w") as h:
            h.writelines(text)

    def asm(f):
        return ["%s\n" % i[4] for i in f.ins]

    for x, y in sorted(m.fmap.items(), key=lambda p: p[1]):
        f, g = A.funcs[x], B.funcs[y]
        raw = [i[4] for i in f.ins] != [i[4] for i in g.ins]
        if f.key == g.key and not raw and m.same(x):
            continue
        kind = "changed" if f.key != g.key else "offsets"
        old, new = translate(ca.get(x, ""), m).splitlines(True), cb.get(y, "").splitlines(True)
        text = ["# %s %08x -> %08x, %d -> %d instructions, likeness %.3f\n\n## C, with A's names turned into B's where they were matched\n" % (
            kind, x, y, len(f.ins), len(g.ins), m.like(f, g))]
        text += list(difflib.unified_diff(old, new, "A", "B", n=6))
        text += ["\n## instructions, addresses masked\n"] + list(difflib.unified_diff(asm(f), asm(g), "A", "B", n=3))
        if kind == "offsets":
            pairs = collections.Counter("%08x -> %08x (matched elsewhere to %s)" % (p, q, "%08x" % m.ram[p]) for i, j in zip(f.ins, g.ins)
                                        for (p, _), (q, _) in zip(i[2], j[2]) if m.ram.get(p, q) != q)
            text += ["\n## variables that differ from the usual match\n"] + ["%s, %d times\n" % t for t in pairs.items()]
        item(kind, x, y, len(g.ins), "likeness %.3f" % m.like(f, g), text)
    taken = set(m.fmap.values())
    for kind, img, code, skip in (("new", B, cb, taken), ("gone", A, ca, m.fmap)):
        other = (A, m.fmap) if kind == "new" else (B, taken)
        for at, f in sorted(img.funcs.items()):
            if at not in skip:
                near = sorted(((regver.Match.like(f, g), "%08x" % g.addr) for g in other[0].funcs.values() if g.addr not in other[1]), reverse=True)[:3]
                callers = sorted({"%08x" % g.addr for g in img.funcs.values() for i in g.ins if i[3] == at})
                item(kind, at if kind == "gone" else None, at if kind == "new" else None, len(f.ins),
                     "nearest without a partner: " + (", ".join("%s %.2f" % (n, s) for s, n in near) or "none"),
                     ["# %s %08x, %d instructions, called from %s\n\n" % (kind, at, len(f.ins), " ".join(callers) or "nothing directly"), code.get(at, "")])
    wa, wb, runs, moved = data_changes(A, B)
    for i, j, k, n in runs:
        text = ["# data, the lines around it are context\n\n## A\n", *show(wa, max(0, i - 16), min(len(wa), j + 16)),
                "\n## B\n", *show(wb, max(0, k - 16), min(len(wb), n + 16)), "\n## only the difference\nA:\n", *show(wa, i, j), "B:\n", *show(wb, k, n)]
        item("data", wa[min(i, len(wa) - 1)][0], wb[min(k, len(wb) - 1)][0], max(j - i, n - k), "%d -> %d halfwords" % (j - i, n - k), text)
    loose = {}
    for img in (A, B):
        with open(os.path.join(regver.DIR, "refs", img.name + ".txt")) as h:
            loose[img.name] = sum(line.split("\t")[1] == "-" for line in h)
    with open(os.path.join(where, "ledger.yaml"), "w") as h:
        yaml.safe_dump({"a": A.name, "b": B.name, "functions": {"a": len(A.funcs), "b": len(B.funcs), "matched": len(m.fmap)},
                        "instructions_outside_functions": loose, "data_only_moved": moved, "items": items}, h, sort_keys=False, width=140)
    print(A.name, "->", B.name, dict(collections.Counter(i["kind"] for i in items)), "matched", len(m.fmap), "outside functions", loose, "data moved", moved, "halfwords")


def check(where):
    with open(os.path.join(where, "ledger.yaml")) as h:
        items = yaml.safe_load(h)["items"]
    bad = []
    for i in items:
        if i["verdict"] not in VERDICTS:
            bad.append("%3d %s: no verdict" % (i["id"], i["kind"]))
        elif i["verdict"] == "behavior" and not i["entries"]:
            bad.append("%3d: behavior without an entry" % i["id"])
        elif i["verdict"] != "behavior" and not i["why"]:
            bad.append("%3d: %s without a reason" % (i["id"], i["verdict"]))
    print(dict(collections.Counter(str(i["verdict"]) for i in items)), "of", len(items))
    print("\n".join(bad))
    sys.exit(bool(bad))


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "build":
        build(*sys.argv[2:])
    elif len(sys.argv) == 3 and sys.argv[1] == "check":
        check(sys.argv[2])
    else:
        sys.exit(__doc__)
