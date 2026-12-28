#!/usr/bin/env python3
"""Write every live holding register with an edge set of values, each from the same state, and record all that changes.

    python3 sweep.py MODEL STATE [REG...]      MODEL as in wrcore.py; STATE from STATES below, or "all"

For each register: the answer to about 80 values (a ladder, every single-bit flip, and the edges between answers, found
by halving), the value read back, every other holding register that changed, and which RAM outside the holding registers
changed beyond what a harmless control write changes. Results go to sweep-MODEL-STATE.json.
Controls, checked at every start: HR 64 (GridBOSS: HR 105) must take 50 (30), and HR 15 must refuse 151.
"""
import json
import os
import sys
import time

from wrcore import CLOCK, Dev

LADDER = sorted({0, 1, 2, 3, 4, 5, 7, 8, 10, 15, 16, 20, 23, 30, 31, 32, 50, 60, 64, 90, 99, 100, 101, 120, 127, 128, 150, 200, 255, 256, 400, 480, 500,
                 540, 590, 600, 800, 1000, 1500, 2000, 2400, 2640, 3000, 4500, 5000, 6000, 7000, 10000, 15000, 24000, 0x0B17, 0x173B, 0x3B17,
                 0x7FFF, 0x8000, 0xFFFF})
# state -> the writes that make it, from the factory defaults. "a|b" toggles bits: the value is a function of the present one
bit = lambda b, on=1: (lambda v: v | 1 << b if on else v & ~(1 << b))
field = lambda lo, n, x: (lambda v: v & ~((1 << n) - 1 << lo) | x << lo)
XP = {
    "default": [],
    "sel1": [(0, field(0, 5, 1))],                          # the grid default of a real US unit
    "lead": [(0, field(8, 2, 1))],
    "nobat": [(0, field(8, 2, 0))],
    "parallel": [(112, 1)],
    "parallel3": [(112, 3)],
    "sel2": [(0, field(0, 5, 2))],
    "features": [(21, bit(15)), (110, bit(10)), (179, lambda v: v | 0x0880), (120, lambda v: v | 0x0E)],
    "smartload": [(179, lambda v: v | 0x2000)],
}
BIG = {                                                     # all but "world" are US hardware, HR 1 bit 3
    "default": [],
    "world": None,
    "lead": [(0, field(8, 2, 1))],
    "nobat": [(0, field(8, 2, 0))],
    "lithium": [(0, field(8, 2, 2))],
    "parallel": [(112, 2)],
    "parallel3": [(112, 3)],
    "rule21": [(203, 2)],
    "v208": [(205, 1)],
    "features": [(241, 1), (21, lambda v: v | 0x8001), (110, bit(10)), (179, lambda v: v | 0x2880), (120, lambda v: v | 0x0E), (233, 1)],
    "zeroexport": [(110, bit(1))],
}
GB = {
    "default": [],
    "ports": [(20, 1 | 2 << 2 | 1 << 4 | 2 << 6)],
    "world": [(1, 0)],
    "nobat": [(0, field(8, 2, 0))],
    "parallel": [(112, 1)],
    "rule21": [(203, 2)],
    "features": [(20, 1 | 2 << 2), (21, bit(15)), (110, bit(10)), (179, lambda v: v | 0x2880), (229, 0x0F)],
}
STATES = {"12k": XP, "6k": XP, "18k": BIG, "2a": BIG, "xr": BIG, "gb": GB}


def enter(d, state):
    """set the state up; what each write answered"""
    d.go()
    log = []
    if STATES[d.model][state] is None:
        d.go(d.world)
        return log
    for reg, v in STATES[d.model][state]:
        old = d.bank().get(reg) or 0
        v = v(old) if callable(v) else v
        a = d.w(reg, v)
        log.append((reg, old, v, a, d.bank().get(reg)))
        if a == "crash":
            d.go()
    d.keep()
    return log


def control(d):
    good = (105, 30) if d.model == "gb" else (64, 50)
    d.go(d.cur)
    a = d.w(*good) == "ok" and d.bank()[good[0]] == good[1]
    d.go(d.cur)
    b = d.w(15, 151) == "exc 3" and d.bank()[15] != 151
    d.go(d.cur)
    return a, b


def ramdiff(a, b, skip):
    """changed bytes in RAM, outside the frame buffers and the stack, as runs"""
    out = []
    for i in range(0, len(a), 256):
        if a[i:i + 256] != b[i:i + 256]:
            out += [i + k for k in range(256) if a[i + k] != b[i + k] and i + k not in skip]
    return out


def sweep(model, state, only=()):
    d = Dev(model)
    setup = enter(d, state)
    ok = control(d)
    snap = d.cur
    start = d.bank()
    d.go(snap)
    ram0 = d.sim.rbytes(*d.RAM)
    # RAM that any write changes: buffers, counters, the stack
    skip = set(range(0xF000, 0x10000))
    for reg, val in ((64, 50), (66, 30), (15, 151), (68, 0x101), (105, 30), (9999, 1)):
        d.go(snap)
        d.w(reg, val)
        skip |= set(ramdiff(ram0, d.sim.rbytes(*d.RAM), skip))
    res = {}
    for reg in only or d.regs:
        if reg in range(400, 420) and model == "gb":
            pass
        cur = start[reg]
        seen = {}

        def go(v, full):
            d.go(snap)
            a = d.w(reg, v)
            got, chg, raw = None, {}, []
            if a != "crash" and (full or a != "exc 3"):
                ram = d.sim.rbytes(*d.RAM)
                raw = ramdiff(ram0, ram, skip)
                now = d.bank()
                got = now[reg]
                chg = {r: now[r] for r in now if r != reg and now[r] != start[r] and r not in CLOCK}
            seen[v] = [a, got, chg, raw if a == "ok" else []]
            return a

        def kind(v):
            x = seen[v]
            return x[0] if x[0] != "ok" else "stored" if x[1] == v else "unstored" if x[1] == cur else "altered"
        vals = set(LADDER) | {cur or 0} | {(cur or 0) ^ 1 << b for b in range(16)} | {((cur or 0) + k) & 0xFFFF for k in (-1, 1)}
        for v in sorted(vals):
            go(v, True)
        pts = sorted(seen)
        for lo, hi in zip(pts, pts[1:]):
            x, y = lo, hi
            while y - x > 1 and kind(x) != kind(y):
                m = (x + y) // 2
                go(m, False)
                if kind(m) == kind(x):
                    x = m
                else:
                    y = m
        runs = []
        for v in sorted(seen):
            k = kind(v)
            if runs and runs[-1][2] == k:
                runs[-1][1] = v
            else:
                runs.append([v, v, k])
        res[reg] = {"start": cur, "runs": runs, "seen": {v: seen[v] for v in sorted(seen)}}
    return {"model": model, "state": state, "setup": setup, "control": ok, "bank": start, "res": res}


def main():
    model, state = sys.argv[1:3]
    for st in STATES[model] if state == "all" else state.split(","):
        t = time.time()
        r = sweep(model, st, [int(x) for x in sys.argv[3:]])
        with open("sweep-%s-%s.json" % (model, st), "w") as f:
            json.dump(r, f)
        print(model, st, "controls", r["control"], "setup", r["setup"], len(r["res"]), "registers,",
              sum(len(x["seen"]) for x in r["res"].values()), "writes, %.0f s" % (time.time() - t), flush=True)


if __name__ == "__main__":
    main()
