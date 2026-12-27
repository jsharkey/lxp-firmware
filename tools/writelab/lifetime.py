#!/usr/bin/env python3
"""What becomes of a written value: later, over a restart, and which values the start-up checks change.

    python3 lifetime.py MODEL [batch|solo|bits]     needs sweep-MODEL-default.json; writes life-MODEL.json

The whole App runs with its tasks and its config flash (live.py). From one start state (blank flash, restart, HR 11 = 2, restart):
  batch   writes one value to every register, in five rounds (lowest, highest, middle and two others that the sweep saw stored), lets the App
          run until it has saved, reads, cuts the power and boots again from the flash, reads again
  solo    the same for the registers that change many others, one register at a time
  bits    flips bit 0 of every word of switches at once, then bit 1, and so on
Control: a restart with nothing written must change nothing but the clock, and HR 64 (GridBOSS: 105) must keep its new value.
A second control cuts the power right after the write, before the save: the value must be gone.
"""
import json
import sys
import time

from live import RT, Live
from rep import load
from wrcore import CLOCK, Dev

SOLO = [0, 1, 2, 11, 15, 16, 17, 18, 19, 91, 90, 112, 133, 147, 170, 203, 204, 205, 225, 233, 241, 2000, 2001, 2002, 2100, 2102]
WORDS = [21, 110, 120, 179, 226, 229, 233, 20, 2100, 2101, 2102]     # words of switches
RUN = 14_000_000    # instructions that the tasks get after a start
# The first runs gave each trial 6M before the cut and 4M after the start. That was too short for the later settings blocks of the XR 60.
SAVE, BOOT = 28_000_000, 14_000_000


def snap(s):
    return s.sim.snapshot(), {a: getattr(s.sim, a) for a in RT}, list(s.sim._pending_irqs), bytes(s.sim.spi_flash.mem), s.ticks


def back(s, x):
    s.sim.restore(x[0])
    for a, v in x[1].items():
        setattr(s.sim, a, v)
    s.sim._pending_irqs = list(x[2])
    s.sim.spi_flash.mem[:] = x[3]
    s.ticks = x[4]


def diff(a, b, skip=CLOCK):
    return {r: (a[r], b[r]) for r in a if a[r] != b[r] and r not in skip}


def base(m, t):
    """blank flash, restart, factory defaults, restart; the banks after each"""
    a = Live(m, template=t)
    a.run(20_000_000)
    b = Live(m, flash=a.flash(), template=t)
    b.run(RUN)
    blank = b.bank()
    r = b.w(11, 2)
    b.run(2 * RUN)
    d = b.bank()
    c = Live(m, flash=b.flash(), template=t)
    c.run(RUN)
    return c, blank, d, r


def main():
    m, what = sys.argv[1], sys.argv[2:] or ["batch", "solo"]
    t = Dev(m)
    s = load(m, "default")["res"]
    L, blank, dflt, r = base(m, t)
    b0 = L.bank()
    out = {"blank": blank, "default": dflt, "start": b0, "rounds": [], "solo": {}}
    print(m, "HR 11 = 2:", r, "| blank config vs defaults:", diff(blank, dflt), "| defaults vs restart:", diff(dflt, b0), flush=True)
    sn = snap(L)

    def trial(writes, run=SAVE):
        back(L, sn)
        ans = {r: L.w(r, v) for r, v in writes}
        b1 = L.bank()
        L.run(run)
        b2 = L.bank()
        N = Live(m, flash=L.flash(), template=t)
        N.run(BOOT)
        return ans, b1, b2, N.bank()
    g = (105, 30) if m == "gb" else (64, 50)
    _, _, _, c0 = trial([])
    a, _, _, c1 = trial([g])
    _, _, _, c2 = trial([g], 200)
    out["control"] = [diff(b0, c0), c1[g[0]], c2[g[0]]]
    print("  controls: nothing written ->", diff(b0, c0), "| written and saved ->", a, c1[g[0]], "| power cut at once ->", c2[g[0]], flush=True)
    regs = [r for r in t.regs if r not in SOLO and r not in CLOCK]

    def show(name, w, x):
        ans, b1, b2, b3 = x
        wd = dict(w)
        later = {r: v for r, v in diff(b1, b2).items()}
        rs = {r: v + (wd.get(r),) for r, v in diff(b2, b3).items()}
        print(" ", name, "| taken", sum(v == "ok" for v in ans.values()), "of", len(ans), "| changed later:", later, "| over the restart (before, after, written):", rs, flush=True)
        return dict(writes=w, ans=ans, now=b1, later=b2, after=b3)
    if "batch" in what:
        for name in ("low", "high", "mid", "a", "b"):
            w = []
            for r in regs:
                v = [x for x, (a, got, *_) in s[r]["seen"].items() if a == "ok" and got == x and x != b0[r]]
                if v:
                    i = {"low": 0, "high": -1, "mid": len(v) // 2, "a": len(v) // 3, "b": len(v) * 3 // 4}[name]
                    w.append((r, v[i]))
            w.sort(key=lambda p: p[0], reverse=name in ("high", "b"))
            if m in ("18k", "2a", "xr"):
                w = [(179, 0x80 | (dict(w)[179] & ~0x1000)), (21, dict(w)[21] | 0x8000)] + [p for p in w if p[0] not in (179, 21, 110)] + [(110, dict(w)[110] & ~0x82)]
            out["rounds"].append(show(name, w, trial(w)))
            json.dump(out, open("life-%s.json" % m, "w"))
    if "bits" in what:
        out["bits"] = {}
        for b in range(16):
            w = []
            for r in WORDS:
                if r in t.regs and L.model:
                    w.append((r, b0[r] ^ 1 << b))
            out["bits"][b] = show("bit %d flipped" % b, w, trial(w))
        json.dump(out, open("life-%s-bits.json" % m, "w"))
        return
    if "solo" in what:
        for r in SOLO:
            if r not in t.regs:
                continue
            v = [x for x, (a, got, *_) in s[r]["seen"].items() if a == "ok" and got == x and x != b0[r]]
            if r == 11:
                v = [8]
            for x in dict.fromkeys(v[:1] + v[-1:]):
                out["solo"]["%d=%d" % (r, x)] = show("HR %d = %d (was %s)" % (r, x, b0[r]), [(r, x)], trial([(r, x)]))
            json.dump(out, open("life-%s.json" % m, "w"))


if __name__ == "__main__":
    t0 = time.time()
    main()
    print("%.0f s" % (time.time() - t0))
