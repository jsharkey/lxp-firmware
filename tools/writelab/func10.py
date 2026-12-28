#!/usr/bin/env python3
"""Function 0x10 against function 0x06, register by register, and across coupled limits.

    python3 func10.py MODEL      needs sweep-MODEL-default.json; writes func10-MODEL.json

1. every holding register: a value that 0x06 stores and one that it refuses, sent as a 0x10 write of one register; the
   answer and every changed register are compared.
2. every start and count 1-10 with the present values: which blocks get a normal reply at all.
3. HR 0-1 with the inverter running (IR 0 = 4), and what a 0x10 write with a refused value in the middle leaves behind.
Control: the 0x06 write itself must store the value.
"""
import collections
import json
import sys

from rep import load
from sweep import control
from wrcore import CLOCK, Dev


def main():
    m = sys.argv[1]
    d = Dev(m)
    assert control(d) == (True, True)
    d.go()
    start = d.bank()
    s = load(m, "default")["res"]
    out, tally = {}, collections.defaultdict(list)
    for r in d.regs:
        x = s[r]["seen"]
        good = [v for v, (a, got, *_) in x.items() if a == "ok" and got == v and v != start[r]]
        bad = [v for v, (a, *_) in x.items() if a.startswith("exc")]
        if r == 11:
            good = [2]
        good = good[len(good) // 2:][:1] + good[:1]
        ans = {}
        for kind, vals in (("good", good), ("bad", bad[:1] + bad[-1:])):
            for v in vals:
                d.go()
                a6, b6 = d.w(r, v), d.bank()
                d.go()
                a10, b10 = d.w16(r, [v]), d.bank()
                diff = {k: (b6[k], b10[k]) for k in b6 if b6[k] != b10[k] and k not in CLOCK}
                ans.setdefault(kind, []).append((v, a6, a10, diff, b10[r]))
        out[r] = ans
        g = ans.get("good", [])
        if not g:
            k = "nothing to store"
        elif all(x[1] == x[2] and not x[3] for x in g):
            k = "same"
        elif all(x[2].startswith("exc") for x in g):
            k = "refused, " + g[0][2]
        else:
            k = "%s but different" % g[0][2]
        b = ans.get("bad", [])
        if b and any(x[1] != x[2] for x in b):
            k += "; a value 0x06 refuses gets %s" % sorted({x[2] for x in b})
        tally[k].append(r)
    for k, v in tally.items():
        print(m, k, len(v), v if len(v) < 60 else "%s … %s" % (v[:10], v[-5:]))
    for r, a in out.items():
        for v, a6, a10, diff, got in a.get("good", []):
            if a10 == "ok" and diff:
                print("   HR %d = %d: after 0x06 and after 0x10 differ in %s" % (r, v, dict(list(diff.items())[:12])))
    # blocks
    blocks = collections.defaultdict(list)
    for r in d.regs + sorted({x + 1 for x in d.regs} - set(d.regs)):
        for n in range(1, 11):
            d.go()
            if d.w16(r, [start.get(r + i) or 0 for i in range(n)]) == "ok":
                blocks[r].append(n)
    json.dump({"one": out, "blocks": blocks}, open("func10-%s.json" % m, "w"))
    c = collections.Counter(tuple(v) for v in blocks.values())
    print(m, "blocks (counts with a normal reply: registers)", {k: ([r for r in blocks if tuple(blocks[r]) == k] if n < 40 else n) for k, n in c.items()})
    # running
    ram = {"12k": None, "6k": None}.get(m, 0)
    if ram == 0:
        import regver
        name = {"18k": "lux0860", "2a": "lux1452", "xr": "FCAA-07", "gb": "IAAB-16"}[m]
        try:
            src = regver.image(regver.find(name))
            k = regver.registers(regver.find(name))
            a = sorted(src.sources(k[0], k[1], "IR")[0])[0][0]
        except (SystemExit, Exception) as e:                    # noqa: BLE001
            print("  no address for IR 0:", str(e)[:80])
            a = None
        for st in (0, 4) if a else ():
            for f, args in (("0x06 HR 0", (0, [start[0] ^ 1])), ("0x10 HR 0-1", (0, [start[0] ^ 1, start[1]])), ("0x10 HR 0 alone", (0, [start[0] ^ 1]))):
                d.go()
                d.sim.wbytes(a, bytes([st]))
                r = d.w(args[0], args[1][0]) if "0x06" in f else d.w16(*args)
                b = d.bank()
                ch = {k: (start[k], b[k]) for k in b if b[k] != start[k]}
                print("  IR 0 = %d, %s: %s, changed %s" % (st, f, r, dict(list(ch.items())[:8])), len(ch))
    # order
    for name, reg, vals in (("limits 160-161", 160, [95, 100]), ("limits 160-161", 160, [60, 30]), ("one bad in 64-66", 64, [51, 200, 52]),
                            ("a hole: 66-68", 66, [40, 60, 0x101]), ("158-159 up", 158, [570, 580]), ("105-106", 105, [30, 9999])):
        d.go()
        a = d.w16(reg, vals)
        b = d.bank()
        print("  0x10 %s %s: %s, before %s after %s" % (name, vals, a, [start.get(reg + i) for i in range(len(vals))], [b.get(reg + i) for i in range(len(vals))]))
    for n, vals, nb in ((0, [], None), (2, [51], None), (1, [51, 52], None)):
        d.go()
        a = d.w16(64, vals, n)
        b = d.bank()
        print("  0x10 at 64, count %d with %d values: %s -> HR 64-65 = %s" % (n, len(vals), a, (b[64], b[65])))


if __name__ == "__main__":
    main()
