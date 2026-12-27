#!/usr/bin/env python3
"""
Follow every dongle register across firmware versions of one family (read-only RE tool). See docs/69.

Two versions of an App keep the same variable at different RAM addresses, so equal addresses prove nothing and a
register that moved is easy to miss. This matches the variables by the code that uses them, then checks that each
register still serves the same variable the same way.

    python3 tools/regver.py regs   A B        every IR and HR: same, moved, changed, new, gone
    python3 tools/regver.py feeds  A B        the variables behind the registers: is the code that writes them the same?
    python3 tools/regver.py limits A B        what a write to each HR 0-499 does: accepted values, default, other registers it changes
    python3 tools/regver.py match  A B        functions and RAM matched between A and B, for a look at the evidence
    python3 tools/regver.py source A SPACE N  what register N reads on A
    python3 tools/regver.py diff   A B FN     decompiled FN of A against its match in B, with B's names turned into A's

`limits` boots each image, loads its factory defaults and sends it func 0x06 frames, so it needs no matching. It
finds the exact edges of what is accepted, from that one state: a limit that follows another setting shows one value.

A and B are parts of image names. $REGVER_DIR holds, for each image NAME: img/NAME.bin (tools/hex2bin.py),
refs/NAME.txt (tools/ghidra/DumpRefs.java) and dec/NAME.c (tools/ghidra/DecAll.java). All of it is proprietary:
keep it outside the repo. tools/workbench.py builds all of it.

How a pair is judged:
  1. Functions are matched by their instructions with addresses taken out. Matched functions are lined up, and each
     pair of lined-up instructions that touch RAM is one vote for "this address in A is that address in B".
     The register code itself has no vote, so a register that moved can't vote for its own move.
  2. Every register is read in the emulator with the reads recorded, which gives the RAM behind it.
  3. Random values go into A's RAM and into the matching places in B's. Both images' own register code runs, and
     the results are compared, TRIALS times. Different answers mean a different variable, scale or condition.
"""
import collections
import difflib
import functools
import glob
import os
import pickle
import random
import re
import struct
import sys

from unicorn import UC_ARCH_ARM, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_MODE_MCLASS, UC_MODE_THUMB, Uc, UcError
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_SP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

DIR = os.environ.get("REGVER_DIR", ".")
TRIALS = int(os.environ.get("REGVER_TRIALS", "150"))
FLASH, RAM, RAM_END = 0x08000000, 0x20000000, 0x20040000
BUF, STACK, RET = 0x20060000, 0x2007F000, 0x080FFFF0
# register code of one image per family; the others are found by matching. (kind, IR, HR)
SEEDS = {
    "FAAB-1Bxx": ("bank", 0x0803C170, 0x0803AB14),
    "FCAA-07xx": ("bank", 0x0800D004, 0x0800F760),
    "IAAB-16xx": ("bank", 0x08021CE0, 0x0801EBD0),
    "ceaa-07xx": ("getter", 0x0801DEEC, 0x0801D48C),
    "ccaa-xx12xx": ("getter", 0x08035088, 0x0803468C),
}
# func 0x06 handler, exception flag (bank) or framing flag (getter), boot sanitizer (bank)
WRITERS = {
    "FAAB-1Bxx": (0x0801C704, 0x20009A7D, 0x08017D54),
    "FCAA-07xx": (None, None, None),
    "IAAB-16xx": (0x0800EDC0, 0x2000B737, None),
    "ceaa-07xx": (0x0801F438, 0x2000DB6D, None),
    "ccaa-xx12xx": (0x08036524, 0x200074B6, None),
}
# a "bank" serializer fills one block per call, chosen by the start address: (start, registers to look at)
BLOCKS = {
    "FAAB": {"IR": [(0, 600)], "HR": [(0, 600)]},
    "FCAA": {"IR": [(0, 245), (5000, 127)], "HR": [(0, 360), (500, 114), (612, 114), (1000, 52), (5000, 42), (5100, 8)]},
    "IAAB": {"IR": [(0, 170), (500, 101)], "HR": [(0, 500), (2000, 110), (4097, 60), (4500, 12)]},
}
UNSERVED = 0xA5A5
GETTER_REGS = {"IR": 640, "HR": 640}


def find(part):
    hits = [p for p in glob.glob(os.path.join(glob.escape(DIR), "refs", "*.txt")) if part in os.path.basename(p)]
    if len(hits) != 1:
        sys.exit("%r matches %s" % (part, sorted(os.path.basename(h) for h in hits) or "no image"))
    return os.path.basename(hits[0])[:-4]


class Func:
    __slots__ = ("addr", "name", "ins", "key", "bag")

    def __init__(self, addr, name):
        self.addr, self.name, self.ins = addr, name, []      # ins: (address, text, [(ram, R/W)], call target or None)


class Image:
    def __init__(self, name):
        self.name = name
        with open(os.path.join(DIR, "img", name + ".bin"), "rb") as f:
            self.data = f.read()
        self.funcs = self._load()
        self.uc = None
        self.blocks = next((b for k, b in BLOCKS.items() if k in name), None)
        self.start = 0

    def word(self, addr):
        return struct.unpack_from("<I", self.data, addr - FLASH)[0] if FLASH <= addr < FLASH + len(self.data) - 3 else None

    def _load(self):
        cache = os.path.join(DIR, "work", self.name + ".pickle")
        src = os.path.join(DIR, "refs", self.name + ".txt")
        if os.path.exists(cache) and os.path.getmtime(cache) > max(os.path.getmtime(src), os.path.getmtime(__file__)):
            with open(cache, "rb") as f:
                rows = pickle.load(f)
        else:
            rows = self._parse(src)
            os.makedirs(os.path.dirname(cache), exist_ok=True)
            with open(cache, "wb") as f:
                pickle.dump(rows, f)
        funcs = {}
        for addr, name, ins in rows:
            fn = funcs[addr] = Func(addr, name)
            fn.ins = ins
            fn.key = tuple(i[1] for i in ins)
            fn.bag = collections.Counter(zip(fn.key, fn.key[1:], fn.key[2:]))
        return funcs

    def _parse(self, src):
        rows, by_name = [], {}
        with open(src) as f:
            for line in f:
                a, fn, text, refs = line.rstrip("\n").split("\t")
                if fn == "-":
                    continue
                addr, ram, call = int(a, 16), [], None
                for to, kind in re.findall(r"->([0-9a-f]{8}):(\w+)", refs):
                    t = int(to, 16)
                    if RAM <= t < RAM_END:
                        ram.append((t, "W" if "WRITE" in kind else "R" if "READ" in kind else "P"))
                    elif "CALL" in kind:
                        call = t
                lit = re.search(r"\[0x([0-9a-f]{8})\]", text)
                if lit:
                    v = self.word(int(lit[1], 16))
                    v = 0 if v is None else v
                    # keep a constant, drop an address
                    text = text.replace(lit[0], "[ptr]" if FLASH <= v < FLASH + 0x100000 or RAM <= v < RAM_END else "[=%#x]" % v)
                text = re.sub(r"0x08[0-9a-f]{6}", "@", text)
                text = re.sub(r"^(\w+)\.w\b", r"\1", text)           # .w only says how far away something is
                if fn not in by_name:
                    by_name[fn] = [addr, fn, []]
                    rows.append(by_name[fn])
                by_name[fn][2].append((addr, text, ram, call))
        # struct bases differ by layout: hide an offset when Ghidra resolved the address behind it
        for row in rows:
            row[2] = [(a, re.sub(r"#0x[0-9a-f]+\]", "#o]", t) if r and any(k != "P" for _, k in r) else t, r, c, t) for a, t, r, c in row[2]]
        return rows

    # ------------------------------------------------ running the image's own code
    def emu(self):
        if self.uc is None:
            self.uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
            for base, size in ((FLASH, 0x100000), (RAM, 0x80000), (0x40000000, 0x100000), (0xE0000000, 0x100000)):
                self.uc.mem_map(base, size)
            self.uc.mem_write(FLASH, self.data)
        return self.uc

    def run(self, kind, fn, space, ram=None, hook=None, regs=None):
        """{register: value} from the image's register code, with `ram` as its RAM"""
        uc = self.emu()
        hooks = [uc.hook_add(t, h) for t, h in hook or ()]
        out = {}
        try:
            for reg, count in ([(r, 1) for r in regs or range(GETTER_REGS[space])] if kind == "getter" else self.blocks[space]):
                self.start = reg
                if ram is not None:
                    uc.mem_write(RAM, ram)
                for q, v in ((UC_ARM_REG_SP, STACK), (UC_ARM_REG_LR, RET | 1), (UC_ARM_REG_R0, reg),
                             (UC_ARM_REG_R1, BUF), (UC_ARM_REG_R2, 0)):
                    uc.reg_write(q, v)
                if kind == "bank":
                    uc.mem_write(BUF, struct.pack("<H", UNSERVED) * count)
                try:
                    uc.emu_start(fn | 1, RET, count=300000)
                except UcError:
                    if kind == "getter":
                        out[reg] = None
                    continue
                if kind == "getter":
                    out[reg] = uc.reg_read(UC_ARM_REG_R0) & 0xFFFF
                else:
                    got = struct.unpack("<%dH" % count, bytes(uc.mem_read(BUF, 2 * count)))
                    out.update((reg + i, x) for i, x in enumerate(got) if x != UNSERVED)
        finally:
            for h in hooks:
                uc.hook_del(h)
        return out

    def sources(self, kind, fn, space, fills=(0, 1, 2, 5, 0x55, 0xFF)):
        """{register: set of (address, size) read for it}, over several RAM fills so that more branches run"""
        src = collections.defaultdict(set)
        for fill in fills:
            pend, cur = [], [None]

            def read(_uc, _a, addr, size, _v, _u):
                if RAM <= addr < RAM_END:
                    (src[cur[0]].add if kind == "getter" else pend.append)((addr, size))

            def write(_uc, _a, addr, _s, _v, _u):
                if BUF <= addr < BUF + 0x1000:
                    src[self.start + (addr - BUF) // 2].update(pend)
                    pend.clear()
            ram = bytes([fill]) * 0x40000
            # always both hooks: Unicorn 2.1.4 takes wrong branches with only one of them set
            hooks = ((UC_HOOK_MEM_READ, read), (UC_HOOK_MEM_WRITE, write if kind == "bank" else lambda *_: None))
            if kind == "bank":
                self.run(kind, fn, space, ram, hooks)
            else:
                for reg in range(GETTER_REGS[space]):
                    cur[0] = reg
                    self.run(kind, fn, space, ram if reg == 0 else None, hooks, [reg])
        return {r: s for r, s in src.items() if s}


@functools.lru_cache(None)
def image(name):
    return Image(name)


class Match:
    """Functions and RAM of image a lined up with image b"""

    def __init__(self, a, b, ban=()):
        self.a, self.b = a, b
        self.fmap = self._functions()
        votes = collections.defaultdict(collections.Counter)
        for fa, fb in self.fmap.items():
            if fa in ban:
                continue
            for i, j in self.lines(fa, fb):
                for (x, kx), (y, ky) in zip(i[2], j[2]):
                    if kx == ky and len(i[2]) == len(j[2]):
                        votes[x][y] += 1
        self.votes = votes
        # an address is matched when one partner has most of the votes, and nobody else claims that partner harder
        best = {x: c.most_common(1)[0] for x, c in votes.items()}
        claim = {}
        for x, (y, n) in best.items():
            if n * 2 > sum(votes[x].values()) and n > claim.get(y, (0,))[0]:
                claim[y] = (n, x)
        self.ram = {x: y for y, (n, x) in claim.items()}

    def _functions(self):
        fa, fb = self.a.funcs, self.b.funcs
        by = collections.defaultdict(lambda: ([], []))
        for k, fs in ((0, fa), (1, fb)):
            for f in fs.values():
                by[f.key][k].append(f.addr)
        out = {p[0][0]: p[1][0] for key, p in by.items() if len(p[0]) == len(p[1]) == 1 and len(key) > 4}
        for _ in range(12):                                     # follow calls out of matched functions, then guess by content
            before, taken = len(out), set(out.values())
            for x, y in list(out.items()):
                for i, j in self.lines(x, y):
                    p, q = i[3], j[3]
                    if p in fa and q in fb and p not in out and q not in taken and self.like(fa[p], fb[q]) > 0.3:
                        out[p] = q
                        taken.add(q)
            if len(out) == before:
                left = [f for x, f in fa.items() if x not in out and len(f.ins) > 8]
                right = [f for y, f in fb.items() if y not in taken and len(f.ins) > 8]
                pairs = sorted(((self.like(f, g), f.addr, g.addr) for f in left for g in right
                                if 0.4 < len(f.ins) / len(g.ins) < 2.5), reverse=True)
                for s, x, y in pairs:
                    if s > 0.45 and x not in out and y not in taken:
                        out[x] = y
                        taken.add(y)
                if len(out) == before:
                    break
        return out

    @staticmethod
    def like(f, g):
        if f.key == g.key:
            return 1.0
        n = sum(f.bag.values()) + sum(g.bag.values())
        return 2 * sum((f.bag & g.bag).values()) / n if n else 0.0

    @functools.lru_cache(None)
    def lines(self, x, y):
        f, g = self.a.funcs[x], self.b.funcs[y]
        if f.key == g.key:
            return list(zip(f.ins, g.ins))
        # Runs with the same struct offsets first: a row of alike stores that differ only there would slip by one if a store is added.
        out, pi, pj = [], 0, 0
        ra, rb = [i[4] for i in f.ins], [i[4] for i in g.ins]
        same = [b for b in difflib.SequenceMatcher(None, ra, rb, False).get_matching_blocks() if b[2] >= 4]
        for i, j, n in same + [(len(ra), len(rb), 0)]:
            for u, v, k in difflib.SequenceMatcher(None, f.key[pi:i], g.key[pj:j], False).get_matching_blocks():
                if k >= 3:
                    out += zip(f.ins[pi + u:pi + u + k], g.ins[pj + v:pj + v + k])
            out += zip(f.ins[i:i + n], g.ins[j:j + n])
            pi, pj = i + n, j + n
        return out

    def same(self, x):
        """is function x unchanged in b, with the same RAM behind every instruction?"""
        y = self.fmap.get(x)
        if y is None:
            return False
        f, g = self.a.funcs[x], self.b.funcs[y]
        return f.key == g.key and all(self.ram.get(p, q) == q for i, j in zip(f.ins, g.ins) for (p, _), (q, _) in zip(i[2], j[2]))


@functools.lru_cache(None)
def order():
    """images from oldest to newest, per family, by the version in the name"""
    fam = collections.defaultdict(list)
    for p in glob.glob(os.path.join(glob.escape(DIR), "refs", "*.txt")):
        n = os.path.basename(p)[:-4]
        m = re.search(r"(FAAB|FCAA|IAAB|ceaa|ccaa)-(?:xx)?([0-9A-F]{2})xx", n)
        if m:
            date = re.search(r"_(20\d{6})", n) or re.search(r"_(2\d{5})", n)
            fam[m[1]].append((int(m[2], 16), date[1] if date else "", n))
    return {k: [n for *_, n in sorted(v)] for k, v in fam.items()}


def locate(m, kind, fn, space):
    """a's register code in b: its match, or else the large function that serves the most of its variables"""
    if m.fmap.get(fn):
        return m.fmap[fn]
    want, best = m.a.sources(kind, fn, space, (0, 1)), (0, 0)
    for g in m.b.funcs.values():
        if len(g.ins) > (600 if kind == "bank" else 200) and g.addr not in m.fmap.values():
            got = m.b.sources(kind, g.addr, space, (0, 1))
            n = sum(got.get(r, set()) == {(base(m, x), k) for x, k in s} for r, s in want.items())
            best = max(best, (n, g.addr))
    return best[1] if best[0] > len(want) / 5 else None


@functools.lru_cache(None)
def registers(name):
    """(kind, IR function, HR function) of an image, carried over from its family's seed one version at a time"""
    cache = os.path.join(DIR, "work", "registers.txt")
    if os.path.exists(cache):
        with open(cache) as f:
            for line in f:
                n, kind, ir, hr = line.split()
                if n == name:
                    return kind, int(ir, 16), int(hr, 16)
    chain = next(c for c in order().values() if name in c)
    seed, val = next((n, v) for n in chain for k, v in SEEDS.items() if k in n)
    if name == seed:
        return val
    i, s = chain.index(name), chain.index(seed)
    near = chain[i + (1 if i < s else -1)]
    kind, ir, hr = registers(near)
    m = Match(image(near), image(name))
    got = (kind,) + tuple(locate(m, kind, fn, space) for fn, space in ((ir, "IR"), (hr, "HR")))
    if None in got:
        sys.exit("no match for the register code of %s in %s: %s" % (near, name, got))
    with open(cache, "a") as f:
        f.write("%s %s %x %x\n" % (name, kind, got[1], got[2]))
    return got


@functools.lru_cache(None)
def pair(a, b):
    A, B = image(a), image(b)
    return A, B, Match(A, B, ban=set(registers(a)[1:]))


def fmt(s, m=None):
    return " ".join("%05x/%d%s" % (a & 0xFFFFF, n, "" if m is None else "->%s" % ("?" if base(m, a) is None else "%05x" % (base(m, a) & 0xFFFFF)))
                    for a, n in sorted(s)) or "constant"


def base(m, addr):
    """b's address for a's byte, through the word or halfword it belongs to"""
    for d in range(4):
        if addr - d in m.ram and (d == 0 or addr not in m.ram):
            return m.ram[addr - d] + d
    return None


def compare(a, b, space, trials=TRIALS):
    """{register: (verdict, sources in a, sources in b, detail)}"""
    A, B, m = pair(a, b)
    k = 0 if space == "IR" else 1
    ka, kb = registers(a), registers(b)
    sa, sb = A.sources(ka[0], ka[1 + k], space), B.sources(kb[0], kb[1 + k], space)
    used = sorted({x + i for s in sa.values() for x, n in s for i in range(n)})
    bmap = {x: base(m, x) for x in used}
    used_b = sorted({x + i for s in sb.values() for x, n in s for i in range(n)})
    orphans = [y for y in used_b if y not in set(bmap.values())]
    rng, differ, moves, first = random.Random(1), collections.Counter(), collections.Counter(), {}
    regs = [r for s, n in A.blocks[space] for r in range(s, s + n)] if ka[0] == "bank" else range(GETTER_REGS[space])
    regs = sorted(set(regs))
    n = trials if ka[0] == "bank" else max(12, trials // 8)
    seen = collections.defaultdict(list)
    for t in range(n):
        ra, rb = bytearray(0x40000), bytearray(0x40000)
        for x in used:
            v = rng.choice((0, 1, rng.randrange(8), rng.randrange(256), rng.randrange(256)))
            ra[x - RAM] = v
            if bmap[x] is not None:
                rb[bmap[x] - RAM] = v
        for y in orphans:
            rb[y - RAM] = rng.randrange(256) if t % 3 else 0
        va, vb = A.run(ka[0], ka[1 + k], space, bytes(ra)), B.run(kb[0], kb[1 + k], space, bytes(rb))
        for r in regs:
            seen["a", r].append(va.get(r))
            seen["b", r].append(vb.get(r))
            if va.get(r) != vb.get(r):
                differ[r] += 1
    where = collections.defaultdict(list)
    for r in regs:
        if len(set(seen["b", r])) > 3:
            where[tuple(seen["b", r])].append(r)
    out = {}
    for r in regs:
        p, q = sa.get(r, set()), sb.get(r, set())
        if not p and not q and not differ[r]:
            if seen["a", r][0]:
                out[r] = ("same constant", p, q, str(seen["a", r][0]))
            continue
        mapped = {(base(m, x), s) for x, s in p}
        unmatched = [x for x, s in p if base(m, x) is None]
        to = [w for w in where.get(tuple(seen["a", r]), []) if w != r]
        note = "%d/%d trials differ" % (differ[r], n) if differ[r] else ""
        if to:
            note += "; A's value is at %s in B" % ", ".join("%d" % w for w in to)
        if not differ[r] and mapped == q:
            v = "same"
        elif not differ[r] and not unmatched:
            v = "same value, other reads"
        elif not p:
            v = "new"
        elif not q:
            v = "gone"
        elif unmatched and all(base(m, x) in (None, y) for (x, _), (y, _) in zip(sorted(p), sorted(q))) and len(p) == len(q):
            v = "UNPROVEN: no code outside the register code matches its variable"
        elif to:
            v = "MOVED"
        else:
            v = "CHANGED"
        out[r] = (v, p, q, note)
    return out, m


def cmd_regs(a, b):
    for space in ("IR", "HR"):
        res, m = compare(a, b, space)
        tally = collections.Counter(v[0].split(":")[0] for v in res.values())
        print("%s: %s" % (space, ", ".join("%s %d" % x for x in tally.most_common())))
        for r, (v, p, q, note) in sorted(res.items()):
            if not v.startswith("same") or v == "same value, other reads":
                print("  %s %-4d %s  [%s] vs [%s] %s" % (space, r, v, fmt(p, m), fmt(q), note))


def writes(img):
    w = collections.defaultdict(list)
    for f in img.funcs.values():
        for k, i in enumerate(f.ins):
            for x, kind in i[2]:
                if kind in "WP":
                    w[x].append((f.addr, k, kind))
    return w


def back_slice(img, f, k, names, depth=60):
    """the instructions that make the value stored by instruction k, walking back in address order"""
    ins, m = img.funcs[f].ins, re.match(r"str\w*(?:\.\w)? (\w+)", img.funcs[f].ins[k][1])
    if not m:
        return (ins[k][1],)
    want, out = {m[1]}, [ins[k][1].split(" ")[0]]
    for j in range(k - 1, max(-1, k - depth), -1):
        t = ins[j][1]
        d = re.match(r"(\w+)(?:\.\w)? (?:\{)?(\w+),?(.*)", t)
        if ins[j][3] is not None and want & {"r0", "r1"}:
            out.append("call %s" % names(ins[j][3]))
            want -= {"r0", "r1", "r2", "r3"}
        elif d and d[2] in want and not d[1].startswith(("str", "cmp", "push", "tst", "b", "cb")):
            want.discard(d[2])
            out.append(t + " " + " ".join(names(x) for x, _ in ins[j][2]))
            if not ins[j][2]:
                want |= set(re.findall(r"\b(r\d+)\b", d[3])) | ({d[2]} if "," not in d[3] and d[1][:3] not in ("mov", "uxt", "sxt") else set())
        if not want:
            break
    return tuple(out)


def cmd_feeds(a, b, quiet=False):
    A, B, m = pair(a, b)
    ka, kb = registers(a), registers(b)
    wa, wb = writes(A), writes(B)
    back = {v: k for k, v in m.fmap.items()}
    ramback = {v: k for k, v in m.ram.items()}

    def na(x):
        return "%08x" % x

    def nb(x):
        return "%08x" % (back.get(x) or ramback.get(x) or 0) if (x in back or x in ramback) else "B:%08x" % x
    res = {}
    for k, space in enumerate(("IR", "HR")):
        for r, src in A.sources(ka[0], ka[1 + k], space).items():
            for x, _ in src:
                res.setdefault(x, []).append("%s%d" % (space, r))
    shared = {x for x, r in res.items() if len(r) > 12}
    same = 0
    for x, regs in sorted(res.items(), key=lambda t: (t[1][0][:2], int(t[1][0][2:]))):
        y = m.ram.get(x)
        if y is None:
            print("  %s %s: not matched in B by any other code" % (",".join(regs[:8]), na(x)))
            continue
        # code that is the same in both images, function by function, can't have changed the variable
        fa, fb = {f for f, _, _ in wa[x]}, {f for f, _, _ in wb[y]}
        if all(m.same(f) for f in fa) and fb == {m.fmap[f] for f in fa}:
            same += 1
            continue
        sa = collections.Counter(back_slice(A, f, i, na) for f, i, kd in wa[x])
        sb = collections.Counter(back_slice(B, f, i, nb) for f, i, kd in wb[y])
        if sa == sb:
            same += 1
            continue
        print("  %s %s->%s%s" % (",".join(regs[:8]), na(x), na(y), " (read by %d registers)" % len(regs) if x in shared else ""))
        for s, c in (sa - sb).items():
            print("      only A x%d: %s" % (c, " | ".join(s)))
        for s, c in (sb - sa).items():
            print("      only B x%d: %s" % (c, " | ".join(s)))
        print("      writers A %s  B %s" % (" ".join(na(f) for f in sorted(fa)), " ".join(na(f) for f in sorted(fb))))
    print("%d variables: %d with the same writers" % (len(res), same))


@functools.lru_cache(None)
def writer(name):
    """(write handler, flag, sanitizer) of an image, carried over like registers()"""
    chain = next(c for c in order().values() if name in c)
    seed, val = next((n, v) for n in chain for k, v in WRITERS.items() if k in n)
    if name == seed:
        return val
    i, s = chain.index(name), chain.index(seed)
    near = chain[i + (1 if i < s else -1)]
    fn, flag, san = writer(near)
    m = pair(near, name)[2]
    return m.fmap.get(fn), base(m, flag) if flag else None, m.fmap.get(san)


class Bench:
    """one image booted, with its factory defaults, taking func 0x06 writes"""
    FRAME, REPLY = 0x20000200, 0x2000F800

    def __init__(self, name):
        from arm_sim import ArmSim
        self.kind, _, self.hr = registers(name)
        self.fn, self.flag, san = writer(name)
        if not self.fn:
            sys.exit("no write handler known for " + name)
        self.sim = ArmSim(os.path.join(DIR, "img", name + ".bin"))
        for k in ("PA8", "PA11", "PC8", "PC9") if self.kind == "getter" else ():
            self.sim.set_input(k, 1)
        try:
            self.sim.run_reset(max_insn=1_000_000)
        except Exception:                                   # noqa: BLE001 - the reset run ends by its own limit
            pass
        self.snap = self.sim.snapshot()
        if self.kind == "bank":
            self.write(11, 2)
            self.snap = self.sim.snapshot()
            self.write(0, self.read(0) & ~0xE0 | 6 << 5)
            if san:
                self.sim.call(san, ())
            self.snap = self.sim.snapshot()

    def bank(self):
        self.sim.call(self.hr, (0, 0x2000F000, 0))
        return struct.unpack("<500H", self.sim.rbytes(0x2000F000, 1000))

    def read(self, reg):
        return self.bank()[reg] if self.kind == "bank" else self.sim.call(self.hr, (reg,)) & 0xFFFF

    def write(self, reg, val):
        """write once from the snapshot; True when the image sent no exception"""
        s = self.sim
        s.restore(self.snap)
        body = bytes([1, 6]) + b"0123456789" + struct.pack("<HH", reg, val) + b"\0\0"
        if self.kind == "bank":
            s.wbytes(self.FRAME, body)
            s.wbytes(self.flag, b"\0")
            s.call(self.fn, (self.FRAME, 0))
            return s.rbytes(self.flag, 1)[0] != 1
        s.wbytes(self.flag, bytes([s.rbytes(self.flag, 1)[0] & 0xFE]))
        s.wbytes(self.FRAME, body)
        s.wbytes(self.REPLY, b"\xee" * 0x20)
        s.call(self.fn, (0, self.FRAME, self.REPLY))
        return not s.rbytes(self.REPLY, 2)[1] & 0x80


LADDER = sorted({0, 1, 2, 3, 4, 5, 7, 8, 10, 15, 16, 20, 23, 30, 31, 32, 40, 50, 60, 64, 80, 90, 99, 100, 110, 120, 127, 128, 140, 150, 200,
                 240, 255, 256, 300, 400, 440, 480, 500, 520, 540, 560, 590, 600, 800, 1000, 1100, 1200, 1500, 2000, 2400, 2640, 3000,
                 4000, 4500, 5000, 6000, 6500, 7000, 8000, 9000, 10000, 12000, 15000, 18000, 24000, 0x7FFF, 0x8000, 0xC000, 0xFFFF})


def profile(name):
    """{register: [default, accepted ranges, other registers that changed]}"""
    import json
    cache = os.path.join(DIR, "work", name + ".limits.json")
    if os.path.exists(cache):
        with open(cache) as f:
            return {int(k): v for k, v in json.load(f).items()}
    b, out = Bench(name), {}
    regs = range(500 if b.kind == "bank" else 260)
    b.sim.restore(b.snap)
    start = b.bank() if b.kind == "bank" else [b.read(r) for r in regs]
    for reg in regs:
        also, seen = set(), {}

        def verdict(v):
            """what one write does: accepted (stored as sent), the value stored instead, or refused"""
            if v not in seen:
                try:
                    ok = b.write(reg, v)
                    now = b.bank() if b.kind == "bank" else None
                    got = now[reg] if now else b.read(reg)
                except Exception:                           # noqa: BLE001 - a crash is a result too
                    seen[v] = "crash"
                    return seen[v]
                if now:
                    also.update(i for i in regs if i != reg and now[i] != start[i])
                seen[v] = "stored" if ok and got == v else "refused" if not ok else "ignored" if got == start[reg] else "altered"
            return seen[v]
        for v in LADDER:
            verdict(v)
        for lo, hi in zip(LADDER, LADDER[1:]):
            x, y = lo, hi
            while y - x > 1 and verdict(x) != verdict(y):
                mid = (x + y) // 2
                if verdict(mid) == verdict(x):
                    x = mid
                else:
                    y = mid
        runs = []
        for v in sorted(seen):
            if runs and runs[-1][2] == seen[v]:
                runs[-1][1] = v
            else:
                runs.append([v, v, seen[v]])
        out[reg] = [start[reg], ", ".join("%s %s" % (("%d-%d" % (x, y)) if x != y else x, k) for x, y, k in runs), sorted(also)]
    with open(cache, "w") as f:
        json.dump(out, f)
    return out


def cmd_limits(a, b):
    pa, pb = profile(a), profile(b)
    for r in sorted(pa):
        for i, what in enumerate(("default", "a write", "also changes")):
            if pa[r][i] != pb[r][i]:
                print("  HR %-4d %-12s A: %s\n%26sB: %s" % (r, what, pa[r][i], "", pb[r][i]))


def cmd_match(a, b):
    A, B, m = pair(a, b)
    n = sum(m.same(x) for x in m.fmap)
    print("%d functions in A, %d in B, %d matched, %d of them unchanged; %d RAM addresses matched" % (
        len(A.funcs), len(B.funcs), len(m.fmap), n, len(m.ram)))
    split = {x: c for x, c in m.votes.items() if x not in m.ram}
    print("%d RAM addresses with votes but no clear partner" % len(split))
    for x in sorted(A.funcs):
        if x not in m.fmap and len(A.funcs[x].ins) > 8:
            print("  only in A: %08x (%d instructions)" % (x, len(A.funcs[x].ins)))
    for y in sorted(set(B.funcs) - set(m.fmap.values())):
        if len(B.funcs[y].ins) > 8:
            print("  only in B: %08x (%d instructions)" % (y, len(B.funcs[y].ins)))
    for x, y in sorted(m.fmap.items()):
        if not m.same(x):
            print("  changed: %08x -> %08x, %d -> %d instructions, %.0f%% alike" % (
                x, y, len(A.funcs[x].ins), len(B.funcs[y].ins), 100 * m.like(A.funcs[x], B.funcs[y])))


def decompiled(name):
    with open(os.path.join(DIR, "dec", name + ".c")) as f:
        parts = re.split(r"^// ===== \S+ @([0-9a-f]{8})\n", f.read(), flags=re.M)
    return {int(a, 16): t for a, t in zip(parts[1::2], parts[2::2])}


def cmd_diff(a, b, *fns):
    A, B, m = pair(a, b)
    back = {v: k for k, v in m.fmap.items()}
    ramback = {v: k for k, v in m.ram.items()}
    da, db = decompiled(a), decompiled(b)

    def rename(t):
        t = re.sub(r"(FUN_|thunk_FUN_|0x)(08[0-9a-f]{6}|80[0-9a-f]{5})\b", lambda k: "%s%08x" % (k[1], back.get(int(k[2], 16), int(k[2], 16))), t)
        return re.sub(r"(?<![0-9a-f])(200[0-3][0-9a-f]{4})\b", lambda k: "%08x" % ramback[int(k[1], 16)] if int(k[1], 16) in ramback else "B" + k[1], t)
    for fn in (int(f, 16) for f in fns):
        if fn not in m.fmap:
            print("%08x has no match" % fn)
            continue
        print("".join(difflib.unified_diff(da.get(fn, "").splitlines(True), rename(db.get(m.fmap[fn], "")).splitlines(True),
                                           "A %08x" % fn, "B %08x" % m.fmap[fn], n=4)))


def cmd_source(a, space, n):
    k = registers(a)
    s = image(a).sources(k[0], k[1 if space == "IR" else 2], space)
    print("%s %s: %s" % (space, n, " ".join("%08x/%d" % x for x in sorted(s.get(int(n), ()))) or "constant"))


if __name__ == "__main__":
    arg = sys.argv[1:]
    if len(arg) < 3 or arg[0] not in ("regs", "feeds", "limits", "match", "source", "diff"):
        sys.exit(__doc__)
    names = [find(p) for p in (arg[1:2] if arg[0] == "source" else arg[1:3])]
    globals()["cmd_" + arg[0]](*names, *arg[1 + len(names):])
