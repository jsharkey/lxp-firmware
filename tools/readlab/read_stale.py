#!/usr/bin/env python3
"""
What input registers answer once the DSP, the battery and the other CPUs go silent (read-only RE tool, factory ARM images).

    REGVER_DIR=... python3 read_stale.py [-t SECONDS] [-w WARMUP_MS] [-p 0xADDR=0xBYTE ...] [-k 0xADDR ...] [PART ...]   # needs refs/NAME.txt

Boots the image with a config flash, lets its own tasks run until the start gate is open, then puts plausible values in the RAM behind the IRs that the link
parsers write (LINKS), as if frames had just come, and lets the tasks run on with no byte arriving on any port. All IRs are read every 100 ms. The values are put in
RAM, not sent as frames. -p sets RAM at that moment (settings). -k holds a byte at 0 in every pass: a link's own time-out counter, so that link seems alive.
Runs with two fills; only what both show counts. Controls: the fill must show in the IRs, and with the tasks stopped nothing may change.
"""
import random
import sys

import read_map as M
import read_split as S
import readlab as L
import tasklab as T

# functions that store what a link brings: (DSP or measuring CPU, battery)
LINKS = {
    "lux0860": ((0x08021B9C, 0x080245CC), (0x080198BC, 0x0802B8E4, 0x0802C11A, 0x0802D2DC, 0x08018DD6, 0x0802DE70, 0x0802D8D8)),
    "lux1452": ((0x08010BF8, 0x08014058), (0x0803285A, 0x08032000, 0x0803589C, 0x08033AD0, 0x08023BD6, 0x08034698, 0x080340E4)),
    "loc_ceaa": ((0x08025AB8, 0x0801A678), (0x080359DC, 0x08033678, 0x08022924, 0x0803B444, 0x0803B078)),
    "lux1311": ((0x0801FEC4, 0x080272F8, 0x08013674), (0x0801B390, 0x08018A2C, 0x08039900, 0x08023CB8, 0x08023910)),
    "eg40262": ((0x08021D0C, 0x0802928C, 0x080137DC), (0x0801B88C, 0x08018DE8, 0x0801EAD6, 0x08025C3C)),
    "eg40266": ((0x080197B0, 0x0801C130), (0x080325DE, 0x08032000, 0x080336E0, 0x0802481C, 0x08033F70, 0x08033B34)),
    "eg40195": ((0x08036A60, 0x08039960), ()),
}


def irs(lab, ram):
    out = {}
    for a, n in ((0, 100), (100, 100), (200, 41), (500, 100)):
        v = lab.read(4, a, n, ram)
        if not isinstance(v, str):
            out.update(zip(range(a, a + n), v))
    return out


def one(name, seconds, warm, pokes, keep, seed, writes=(), spy=None):
    lab = T.boot(name)
    links = next(v for k, v in LINKS.items() if k in name)
    g = S.Graph(name)
    fed = set()
    for f in links[0] + links[1]:
        fed |= g.writes.get(f, set())
    fed -= {a + i for x in S.trace(lab, 3).values() for _, a, n in x for i in range(n)}       # settings stay as they are
    back = {r: {a + i for _, a, n in x for i in range(n)} for r, x in S.trace(lab, 4).items()}
    mine = {r for r, a in back.items() if a & fed}                       # IRs with a source that a parser writes
    t = T.Tasks(lab)
    lab.uc.mem_write(L.RAM, lab.ram)
    t.run(warm)
    for reg, v in writes:                                                # settings, by the image's own function 0x06
        q = lab.request(6, reg, v)
        before = lab.after()
        lab.uc.mem_write(L.REQ, q + bytes(8))
        lab._call((L.REQ, len(q), lab.port, 0) if lab.kind == "bank" else lab.args, before)
        t.run(1500)
        got = lab.read(3, reg, 1, lab.after())
        t.note = getattr(t, "note", "") + "HR %d = %s " % (reg, got)
    rng, b = random.Random(seed), bytearray(lab.after())
    for r in sorted(mine):
        a = sorted(back[r] & fed)
        for i, x in enumerate(a):
            b[x - L.RAM] = rng.randrange(40, 90) if i % 2 == 0 else rng.randrange(1, 5)
    for a, v in pokes:
        b[a - L.RAM] = v
    ram = bytes(b)
    first = irs(lab, ram)
    held = irs(lab, ram) == first
    log, last = {}, dict(first)
    if spy:
        spy(lab, t)
    for step in range(seconds * 10):
        lab.uc.mem_write(L.RAM, ram)
        for _ in range(10):
            t.run(10)
            for a in keep:
                lab.uc.mem_write(a, b"\0")
        ram = lab.after()
        now = irs(lab, ram)
        for r in now:
            if now[r] != last[r]:
                log.setdefault(r, []).append(((step + 1) / 10, now[r]))
        last = now
    return first, held, log, t, mine


def show(name, seconds, warm=2500, pokes=(), keep=()):
    runs = [one(name, seconds, warm, pokes, keep, s) for s in (1, 2)]
    (first, held, a, t, mine), (f2, h2, b, _, _) = runs
    print("== %s, %d s of silence after %.1f s; controls: %d of %d link-fed IRs carry the fill, nothing moves without the tasks: %s" % (
        name, seconds, warm / 1000, sum(first[r] != f2[r] for r in mine if r in first), len(mine), held and h2))
    print("   tasks: " + ", ".join("%08x x%d%s%s" % (x["entry"], t.passes[x["id"]], " busy %d" % t.busy[x["id"]] if t.busy[x["id"]] else "",
                                                    " DEAD " + t.dead[x["id"]] if x["id"] in t.dead else "") for x in t.tasks))
    print("   link-fed, and keep their value: " + M.spans(mine - set(a) - set(b)))
    odd = set(a) ^ set(b)
    print("   change with one fill only: " + M.spans(odd))
    group = {}
    for r in sorted(set(a) & set(b)):
        what = "to %d" % a[r][-1][1] if a[r][-1][1] == b[r][-1][1] else "to something"
        group.setdefault((min(a[r][0][0], b[r][0][0]), max(a[r][0][0], b[r][0][0]), what, len(a[r]) > 3, r in mine), []).append(r)
    for (lo, hi, what, many, fed), regs in sorted(group.items()):
        print("   first at %s s %s%s (%s): %s" % ("%.1f" % lo if lo == hi else "%.1f-%.1f" % (lo, hi), what, ", moves often" if many else "",
                                                 "link-fed" if fed else "worked out", M.spans(regs)))
    return runs


if __name__ == "__main__":
    arg, seconds, warm, pokes, keep = sys.argv[1:], 20, 2500, [], []
    while arg and arg[0][0] == "-":
        k, v = arg[0], arg[1]
        if k == "-t":
            seconds = int(v)
        elif k == "-w":
            warm = int(v)
        elif k == "-p":
            pokes.append(tuple(int(x, 16) for x in v.split("=")))
        else:
            keep.append(int(v, 16))
        arg = arg[2:]
    for n in L.names(*arg):
        show(n, seconds, warm, pokes, keep)
