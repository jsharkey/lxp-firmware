#!/usr/bin/env python3
"""
Does the App itself use a setting, or only store and forward it? (read-only RE tool, any 18kPV image)

    REGVER_DIR=... python3 bitfuzz.py REG MASK PART [PART ...] [-n TRIALS] [-v]      # MASK of the register's bits, e.g. 179 0x0008

Takes every function of the image that touches the setting's bytes (from the decompiled code), and runs each one alone, from the RAM of a booted image whose
other inputs are filled with random values: twice per trial, with nothing changed but the bits in MASK. If RAM or the peripherals differ afterwards, that
function's work depends on the setting. For MASK 0xFFFF two random values are used. Functions are named by their match in App 0x1B (else 0x2A), so rows line up.
Known carriers (register code, write handlers, LCD tables, frames to the DSP and to the other units) are listed under "carries".
"No difference" covers only the trials that ran: the RAM each function reads was varied, its arguments weren't (0).
"""
import collections
import random
import sys

import uses as U
import verlab as V
from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE

L = V.L
CARRY = {0x0803AB14: "read", 0x0801C704: "func 06", 0x08038018: "LCD input", 0x08035600: "LCD table", 0x08023064: "DSP frame", 0x08016590: "defaults",
         0x08025528: "to other units", 0x08027478: "from other units", 0x0801C99C: "func 06"}


def ident(img, fn):
    for ref, tag in (("lux0860", ""), ("lux1452", "2A:")):
        x = V.carry(fn, img, ref)
        if x:
            return "%s%08x" % (tag, x)
    return "own:%08x" % fn


def fuzz(w, fn, at, mask, trials, seed=1):
    """(trials that ran, trials that differed, addresses that differed)"""
    uc, base = w.uc, w.ram()
    reads, io = set(), []

    def rd(_u, _t, a, n, _v, _d):
        if L.RAM <= a < L.RAM + L.RAMSZ:
            reads.update(range(a, a + n))

    def wr(_u, _t, a, n, v, _d):
        if a >= 0x40000000:
            io.append((a, n, v))
    hooks = w.lab.hook((UC_HOOK_MEM_READ, rd), (UC_HOOK_MEM_WRITE, wr))
    rng, ran, diff, where = random.Random(seed), 0, 0, collections.Counter()
    touched = 0
    try:
        for t in range(trials):
            ram = bytearray(base)
            for a in reads:
                o = a - L.RAM
                word = int.from_bytes(base[o & ~3:(o & ~3) + 4], "little")
                if 0x08000000 <= word < 0x08100000 or 0x20000000 <= word < 0x20010000:
                    continue                                                  # keep pointers
                if rng.random() < 0.7:
                    ram[o] = rng.choice((0, 0, 1, 2, 4, 8, 0x40, 0x80, 0xC0, rng.randrange(16), rng.randrange(100), rng.randrange(256)))
            out = []
            vals = (0, mask) if mask != 0xFFFF else (rng.randrange(1, 200), rng.choice((0, rng.randrange(200, 600))))
            for v in vals:
                r2 = bytearray(ram)
                for i, a in enumerate(at):
                    m = mask >> 8 * i & 255
                    r2[a - L.RAM] = r2[a - L.RAM] & ~m | v >> 8 * i & m
                uc.mem_write(L.RAM, bytes(r2))
                io.clear()
                try:
                    r = w.call(fn, limit=60000)
                except RuntimeError:
                    out = None
                    break
                end = bytearray(w.ram())
                for i, a in enumerate(at):
                    end[a - L.RAM] = 0
                out.append((bytes(end), tuple(io), r))
            if out is None:
                continue
            ran += 1
            touched += any(a in reads for a in at)
            if out[0][:2] != out[1][:2]:
                diff += 1
                where.update("%08x" % (L.RAM + i) for i, (x, y) in enumerate(zip(out[0][0], out[1][0])) if x != y)
                if diff >= 5:
                    break
    finally:
        w.lab.unhook(hooks)
        uc.mem_write(L.RAM, base)
    return ran, touched, diff, [a for a, _ in where.most_common(6)]


def report(part, reg, mask, trials, worlds={}):
    img = V.full(part)
    w = worlds.get(img) or worlds.setdefault(img, V.World(part))
    at = U.hrbytes(img, reg)
    lines = collections.defaultdict(list)
    at = [a for i, a in enumerate(at) if mask >> 8 * i & 255] if mask != 0xFFFF else at
    m2 = mask if mask == 0xFFFF or mask < 256 else mask >> 8 if not mask & 255 else mask
    for fn, ln in U.uses(img, at, w.settings):
        lines[fn].append(ln)
    out = {}
    for fn in lines:
        name = ident(img, fn)
        key = int(name.split(":")[-1], 16) if ":" not in name else None
        if key in CARRY:
            out[name] = CARRY[key]
            continue
        out[name] = fuzz(w, fn, at, m2, trials)
    return out, lines, img


if __name__ == "__main__":
    args = sys.argv[1:]
    trials = 300
    if "-n" in args:
        i = args.index("-n")
        trials = int(args[i + 1])
        del args[i:i + 2]
    reg, mask = int(args[0]), int(args[1], 16)
    for p in args[2:]:
        out, lines, img = report(p, reg, mask, trials)
        print("HR %d & %04x on %s: used by %s" % (reg, mask, V.ver(p), {k: v[3] for k, v in out.items() if isinstance(v, tuple) and v[2]} or "nothing"))
        print("      no effect in %s; carries: %s" % ({k: v[:2] for k, v in out.items() if isinstance(v, tuple) and not v[2]}, {k: v for k, v in out.items() if isinstance(v, str)}), flush=True)
