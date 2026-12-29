#!/usr/bin/env python3
"""
The ledger of one firmware step: everything that differs between two versions of an App or a DSP, for a reader to judge (docs/82).

    python3 tools/changelog_ledger.py build A B DIR      write DIR/ledger.yaml and one diff per item in DIR/diff/
    python3 tools/changelog_ledger.py check DIR          is every item judged? Exit code 1 if not
    python3 tools/changelog_ledger.py where A B ADDR...  where A's functions and variables are in B, any two images of one model

A and B are parts of image names, as for tools/regver.py, whose function matching this uses ($REGVER_DIR). DSP images come from
$LXP_WORK/dspdump (tools/workbench.py), with addresses in words. The diffs are decompiled
proprietary code: DIR must be outside every repo, and `build` refuses one inside.

Kinds of item:
    changed   a matched function whose instructions or constants differ
    offsets   the same instructions, but another structure offset, variable or called function: usually a moved field, sometimes a real change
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


WORK = os.path.abspath(os.environ.get("LXP_WORK", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "work")))
DSP_RAM = 0x1C000                               # words, F28377D; the 12000XP (F28003x) and 6000XP (F2803x) have less


class Dsp:
    """A C28x image with the parts of regver.Image that regver.Match uses"""

    def __init__(self, name):
        self.name, self.dsp = name, True
        self.base = 0x3E8000 if name.split("_", 1)[-1].startswith("CCAA") or name.startswith("CCAA") else 0x80000
        with open(os.path.join(WORK, "dsp", name + ".bin"), "rb") as h:
            raw = h.read()
        self.words = struct.unpack("<%dH" % (len(raw) // 2), raw[:len(raw) & ~1])
        self.end, self.funcs, self.code, rows = self.base + len(self.words), {}, bytearray(len(self.words)), []
        with open(refs_of(self)) as h:
            for line in h:
                a, fn, text, refs = line.rstrip("\n").split("\t")
                rows.append((int(a, 16), fn, text, [(int(t, 16), k) for t, k in re.findall(r"->([0-9a-f]{8}):(\w+)", refs)]))
        used = {t >> 6 for _, _, _, refs in rows for t, k in refs if t < DSP_RAM and k in ("READ", "WRITE", "READ_WRITE")}
        self.pages, by_name = used, {}
        for n, (a, fn, text, refs) in enumerate(rows):
            size = min(2, rows[n + 1][0] - a if n + 1 < len(rows) else 2)
            for x in range(a - self.base, min(a - self.base + size, len(self.words))):
                self.code[x] = 1
            if fn == "-":
                continue
            ram = [(t, "W" if "WRITE" in k else "R") for t, k in refs if t < DSP_RAM and k in ("READ", "WRITE", "READ_WRITE")]
            call = next((t for t, k in refs if "CALL" in k), None)
            text = re.sub(r"^S?BF? ", "B ", text)                                   # the short and the long branch
            text = re.sub(r"^MOVW DP,#0x[0-9a-f]+", "MOVW DP,#page", text)          # the variable is in the reference
            if ram:
                text = re.sub(r"@0x[0-9a-f]+", "@o", text)
            key = text
            for v in {int(x, 16) for x in re.findall(r"0x([0-9a-f]{4,8})\b", text)}:
                if self.base <= v < self.end:
                    key = re.sub(r"0x0*%x\b" % v, "@", key)
                elif call == v < DSP_RAM:                                           # code that was copied to RAM
                    key = re.sub(r"0x0*%x\b" % v, "@ram", key)
                elif (0x8000 <= v < DSP_RAM or 0x400 < v < DSP_RAM and v >> 6 in used) and re.match(r"MOVL X?AR|MOVL XT|MOV\w? AR|ADDL? ", text):
                    key = re.sub(r"0x0*%x\b" % v, "ptr", key)                       # maybe only a number: see odd_pointers()
                    ram.append((v, "P"))
            if fn not in by_name:
                by_name[fn] = self.funcs[a] = regver.Func(a, fn)
            by_name[fn].ins.append((a, key, ram, call, key))
        # code in RAM is stored in flash and copied at start: the distance at which most of its call targets are functions
        targets = {t for _, _, _, refs in rows for t, k in refs if "CALL" in k and 0x8000 <= t < DSP_RAM}
        votes = collections.Counter(f - t for t in targets for f in self.funcs if f > DSP_RAM)
        self.ram_code = {"calls_into_ram": len(targets), "add_for_flash_address": ["0x%x (%d)" % v for v in votes.most_common(3) if v[1] > 2]}
        for f in self.funcs.values():
            f.key = tuple(i[1] for i in f.ins)
            f.bag = collections.Counter(zip(f.key, f.key[1:], f.key[2:]))


def is_dsp(img):
    return hasattr(img, "dsp")


def refs_of(img):
    return os.path.join(WORK, "dspdump", img.name + ".refs.txt") if is_dsp(img) else os.path.join(regver.DIR, "refs", img.name + ".txt")


def image(part):
    """The App or DSP image with this in its name"""
    names = [n[:-9] for n in os.listdir(os.path.join(WORK, "dspdump")) if n.endswith(".refs.txt") and part in n] if os.path.isdir(os.path.join(WORK, "dspdump")) else []
    return Dsp(names[0]) if len(names) == 1 else regver.image(regver.find(part))


def decompiled(img):
    """{address: C} of an image"""
    with open(os.path.join(WORK, "dspdump", img.name + ".c") if is_dsp(img) else os.path.join(regver.DIR, "dec", img.name + ".c")) as h:
        parts = re.split(r"^// ===== \S+ @([0-9a-f]{8})\n", h.read(), flags=re.M)
    return {int(a, 16): c for a, c in zip(parts[1::2], parts[2::2])}


def pools(img):
    """{address: value} of the literals that instructions load"""
    out = {}
    if is_dsp(img):             # it has none
        return out
    with open(refs_of(img)) as h:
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
    if is_dsp(m.a):
        return re.sub(r"(FUN_|func_0x|_?DAT_|0x)([0-9a-f]{8})\b", swap, text)
    return re.sub(r"(FUN_|func_0x|_?DAT_|PTR_DAT_|0x)([02][08][0-9a-f]{6})\b", swap, text)


def data_words(img):
    """[(address, value)] of the halfwords no instruction covers, with pointers and blank flash masked. Ghidra marks literal pools as data,
    but they are only constants and addresses of code that is compared anyway, so the ones that instructions load are left out."""
    if is_dsp(img):
        w, out, o = img.words, [], 0
        while o < len(w) - 1:
            v = w[o] | w[o + 1] << 16
            if not img.code[o] and not img.code[o + 1] and (img.base <= v < img.end or 0x400 < v < DSP_RAM and v >> 6 in img.pages):
                out.append((img.base + o, "ptr"))
                o += 2
                continue
            if not img.code[o] and w[o] not in (0, 0xFFFF):
                out.append((img.base + o, w[o]))
            o += 1
        return out
    n, code = len(img.data), bytearray(len(img.data))
    with open(refs_of(img)) as h:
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


def odd_pointers(m, x, y):
    """[(old, new)] of the numbers taken for DSP pointers that don't move as the variables around them do: maybe a changed constant"""
    if not is_dsp(m.a):
        return []
    f, g = m.a.funcs[x], m.b.funcs[y]
    pairs = {(p, q) for i, j in zip(f.ins, g.ins) for (p, k), (q, _) in zip(i[2], j[2]) if k == "P" and p != q}
    return sorted((p, q) for p, q in pairs if not any(m.ram.get(p + d) == q + d for d in range(-96, 97) if d))


def moved_calls(m, x, y):
    """[(A's callee, B's callee, A's callee in B)] where equal code calls, or points to, something else than the same function"""
    out = set()
    for i, j in zip(m.a.funcs[x].ins, m.b.funcs[y].ins):
        for p, q in ((i[3], j[3]), *([] if is_dsp(m.a) else [(target(m.a, i[0]), target(m.b, j[0]))])):
            if p in m.a.funcs and q in m.b.funcs and m.fmap.get(p) != q:
                if m.a.funcs[p].key != m.b.funcs[q].key or p in m.fmap and not twin(m, p, q):
                    out.add((p, q, m.fmap.get(p, 0)))
    return sorted(out)


def twin(m, p, q):
    """Is q as good a partner for p as the one it has? Then the pairing of the twins is arbitrary, and nothing changed"""
    f, g, h = m.a.funcs[p], m.b.funcs[q], m.b.funcs[m.fmap[p]]
    return g.key == h.key and [(m.ram.get(a, a)) for i in f.ins for a, _ in i[2]] in ([a for i in g.ins for a, _ in i[2]],)


def target(img, at):
    """The function that a Thumb `ldr rN,[pc,#]` loads the address of"""
    o = at - FLASH
    h, k = struct.unpack_from("<HH", img.data, o)
    if h >> 11 == 9:
        lit = (at + 4 & ~3) + 4 * (h & 0xFF)
    elif h & 0xFF7F == 0xF85F:
        lit = (at + 4 & ~3) + (k & 0xFFF) * (1 if h & 0x80 else -1)
    else:
        return None
    v = img.word(lit)
    return v - 1 if v and v & 1 else None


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
    A, B = image(a), image(b)
    m = regver.Match(A, B)
    pair_rest(m)
    pa, pb = pools(A), pools(B)
    ca = {x: literals(c, pa) for x, c in decompiled(A).items()}
    cb, items = {y: literals(c, pb) for y, c in decompiled(B).items()}, []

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
        odd = odd_pointers(m, x, y) if f.key == g.key else []
        calls = moved_calls(m, x, y) if f.key == g.key else []
        if f.key == g.key and not raw and m.same(x) and not odd and not calls:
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
            text += ["calls %08x in A, %08x in B, though A's function is %08x in B\n" % t for t in calls]
            text += ["number or pointer: %#x -> %#x\n" % t for t in odd]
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
        with open(refs_of(img)) as h:
            loose[img.name] = sum(line.split("\t")[1] == "-" for line in h)
    with open(os.path.join(where, "ledger.yaml"), "w") as h:
        yaml.safe_dump({"a": A.name, "b": B.name, "functions": {"a": len(A.funcs), "b": len(B.funcs), "matched": len(m.fmap)},
                        "instructions_outside_functions": loose, "data_only_moved": moved, **({"ram_code": {"a": A.ram_code, "b": B.ram_code}} if is_dsp(A) else {}), "items": items}, h, sort_keys=False, width=140)
    print(A.name, "->", B.name, dict(collections.Counter(i["kind"] for i in items)), "matched", len(m.fmap), "outside functions", loose, "data moved", moved, "halfwords")


def where(a, b, addrs):
    m = regver.Match(image(a), image(b))
    pair_rest(m)
    for t in addrs:
        x = int(t, 16)
        y = m.fmap.get(x)
        if y is not None:
            print("%08x -> %08x  function, %s" % (x, y, "same" if m.same(x) else "%.2f alike" % m.like(m.a.funcs[x], m.b.funcs[y])))
            continue
        y = m.ram.get(x) or regver.base(m, x)
        near = min((q for q in m.ram if q != x), key=lambda q: abs(q - x), default=None)
        votes = ", ".join("%08x %d" % v for v in m.votes.get(x, collections.Counter()).most_common(3))
        print("%08x -> %s  variable, votes: %s; nearest matched %s -> %s" % (
            x, "%08x" % y if y else "?", votes or "none", "%08x" % near if near else None, "%08x" % m.ram[near] if near else None))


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
    elif len(sys.argv) > 4 and sys.argv[1] == "where":
        where(sys.argv[2], sys.argv[3], sys.argv[4:])
    elif len(sys.argv) == 3 and sys.argv[1] == "check":
        check(sys.argv[2])
    else:
        sys.exit(__doc__)
