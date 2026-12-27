#!/usr/bin/env python3
"""Which other state decides whether a write is taken: found from the handler's own reads, not from a list of ideas.

    python3 deps.py MODEL [REG...]     needs sweep-MODEL-default.json; writes deps-MODEL.json

For each holding register it runs a few writes (accepted ones and refused ones next to the edges), notes every RAM variable that the
handler reads on the way, then gives each variable other values, one at a time, and writes again. Printed is each variable
that turns a yes into a no or a no into a yes, with the holding or input register that shows the variable ("raw" when none does).
Limits: one variable at a time, so a rule behind two closed gates at once isn't seen; and only variables that these writes read.
"""
import collections
import json
import sys

from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE

from rep import load
from sweep import control
from wrcore import CLOCK, Dev


# App 2A is run only for the registers whose handling differs from 1B
NEWER = [0, 1, 2, 11, 17, 18, 19, 20, 21, 27, 66, 101, 103, 105, 110, 115, 124, 134, 135, 144, 170, 179, 180, 203, 205, 206, 222, 224, 226, 232, 234]


def tests(x):
    """values to write: accepted ones, and refused ones beside them"""
    ok, no = [], []
    for a, b, k in x["runs"]:
        (ok if k in ("stored", "altered", "unstored") else no).append((a, b))
    v = []
    for a, b in ok[:2] + ok[-1:]:
        v += [a, (a + b) // 2, b]
    for a, b in no[:2] + no[-1:]:
        v += [a, b]
    return sorted(set(v))


def ir(d):
    ram = d.sim.rbytes(*d.RAM)
    out = {}
    for a in range(0, 240, 60):
        r = d.read(a, 60, 4)
        if r:
            out.update(zip(range(a, a + 60), r))
    d.sim.wbytes(d.RAM[0], ram)
    return out


def main():
    m = sys.argv[1]
    d = Dev(m)
    assert control(d) == (True, True)
    d.go()
    hr0, ir0 = d.bank(), ir(d)
    s = load(m, "default")["res"]
    lo = getattr(d, "reply", None) or d.resp
    frames = [(d.req, d.req + 0x140), (lo, lo + 0x140), (0x2000F000, 0x20010000)]
    own = {}

    def owner(a, n):
        """registers that show this variable"""
        if (a, n) not in own:
            hit = set()
            for f in (0xFF, 0x5A):
                d.go()
                d.sim.wbytes(a, bytes(x ^ f for x in d.sim.rbytes(a, n)))
                h, i = d.bank(), ir(d)
                hit |= {"HR %d" % r for r in h if h[r] != hr0[r] and r not in CLOCK} | {"IR %d" % r for r in i if i[r] != ir0.get(r)}
            own[a, n] = sorted(hit, key=lambda t: (t[0], int(t[3:])))[:6] if len(hit) < 25 else ["many"]
        return own[a, n]
    out = {}
    for r in [int(x) for x in sys.argv[2:]] or ([r for r in NEWER if r in s] if m == "2a" else d.regs):
        vals = tests(s[r])
        reads = collections.Counter()

        def on(_u, _a, ad, n, _v, _d):
            if 0x20000000 <= ad < 0x2000F000 and not any(x <= ad < y for x, y in frames):
                reads[ad, n] += 1
        base = {}
        h = [d.sim.uc.hook_add(UC_HOOK_MEM_READ, on), d.sim.uc.hook_add(UC_HOOK_MEM_WRITE, lambda *_: None)]
        for v in vals:
            d.go()
            base[v] = d.w(r, v)
        for x in h:
            d.sim.uc.hook_del(x)
        res = []
        if len(reads) > 150:
            print("HR", r, "reads", len(reads), "variables: left out")
            out[r] = []
            continue
        for (a, n) in sorted(reads):
            if n > 2:
                continue                                    # pointers and counters of the reply's CRC
            old = int.from_bytes(d.base["mem"][1][2][a - 0x20000000:][:n], "little")
            new = [0, 1, 2, 3, 4, 5, 8, 16, 0x20, 0x40, 0x80, 0xFF] + [old ^ 1 << b for b in range(8 * n)] + ([100, 400, 500, 1000, 5000, 0x7FFF, 0xFFFF] if n == 2 else [])
            flips = collections.defaultdict(list)
            for p in dict.fromkeys(new):
                if p == old:
                    continue
                for v in vals:
                    d.go()
                    d.sim.wbytes(a, p.to_bytes(n, "little"))
                    w = d.w(r, v)
                    if w != base[v]:
                        flips["%d: %s -> %s" % (v, base[v], w)].append(p)
            if flips:
                o = owner(a, n)
                if "HR %d" % r in o and all(len(o) == 1 for _ in o):
                    continue
                res.append(dict(addr="%08x/%d" % (a, n), shows=o, old=old, flips=dict(flips)))
        out[r] = res
        for x in res:
            f = list(x["flips"].items())
            print("HR", r, "|", x["addr"], ", ".join(x["shows"]) or "raw", "=", x["old"], "|", "; ".join("%s if %s" % (k, v[:12]) for k, v in f[:4]), "…" if len(f) > 4 else "", flush=True)
    json.dump(out, open("deps-%s.json" % m, "w"))


if __name__ == "__main__":
    main()
