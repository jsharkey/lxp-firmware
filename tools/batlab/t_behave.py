#!/usr/bin/env python3
"""Odd values, missing frames, short frames and a brand change on the CAN decoders.   . env.sh; python3 t_behave.py MODEL PART [CODE ...]
PART: values (one field out of range, repeated 6 s, against a good set), missing (from a start: one frame type never comes; and: one stops, the others go on 90 s),
      odd (short, remote, extended frames), change (HR 0 is written while the battery talks). Controls: a good set (moves everything), a repeat of it (moves nothing)."""
import sys
from battlab import *
from t_silence import frames

def live(r, c, n=6, fr=None):
    for _ in range(n): r.can(*(fr or frames(c, r.model))); r.run(1000)

def start(r, c):
    r.load(r.base); r.brand(c); r.run(1500)

def show(d): return " ".join("%d=%d" % kv for kv in d.items())

def values(r, c):
    start(r, c); live(r, c, 30 if "xp" in r.model else 6); s = r.save(); live(r, c); a = r.ir()
    r.load(s); live(r, c); print("  control, same again:", diff(a, r.ir()) or "no change")
    cases = [("soc=%d" % x, dict(soc=x)) for x in (0, 1, 54, 100, 101, 127, 128, 200, 255)] + [("soh=%d" % x, dict(soh=x)) for x in (0, 101, 128, 255)] + \
            [("v=%d" % x, dict(v=x)) for x in (0, 3999, 5316, 5315, 6500, 65535)] + [("i=%d" % x, dict(i=x)) for x in (1, 32767, -32768)] + [("t=%d" % x, dict(t=x)) for x in (-50, -400)]
    if c not in (0, 1, 3, 5, 6, 19) and not (c == 10 and "xp" in r.model) and not (c == 18 and "xp" not in r.model): cases = [x for x in cases if x[0] in ("soc=0", "soc=54", "soc=101", "soc=200", "soc=255", "soh=101", "v=0", "v=5316", "i=-32768", "t=-50")]
    for n, k in cases:
        r.load(s); live(r, c, 8, frames(c, r.model, **k)); print("  %-9s" % n, diff(a, r.ir()) or "nothing")
    if c in (0, 1, 3, 5, 6, 19):
        for n, k in (("limits 0", dict(ci=0, di=0)), ("limits 65535", dict(ci=65535, di=65535)), ("cv=0", dict(cv=0)), ("cv=700", dict(cv=700)), ("no permits", dict(permit=0)), ("force b5", dict(permit=0xE0)), ("force b4", dict(permit=0xD0)), ("full b3", dict(permit=0xC8)), ("charge only", dict(permit=0x80)), ("discharge only", dict(permit=0x40))):
            r.load(s); live(r, c, 8, eg4(**k)); print("  %-14s" % n, diff(a, r.ir()) or "nothing")

def missing(r, c):
    start(r, c); s0 = r.save(); base = r.ir(); live(r, c, 30 if "xp" in r.model else 6); good = r.ir(); s = r.save()
    ids = [i for i, _ in frames(c, r.model)]
    for i in ids:
        r.load(s0); live(r, c, 30 if "xp" in r.model else 6, [f for f in frames(c, r.model) if f[0] != i]); b = r.ir()
        print("  %x never comes: reads" % i, show({k: b[k] for k in b if b[k] != good[k]}) or "as with all")
    r.load(s); live(r, c, 90); g2 = r.ir()
    for i in ids[:4]:
        r.load(s); live(r, c, 90, [f for f in frames(c, r.model) if f[0] != i]); print("  %x stops, the others go on 90 s:" % i, diff(g2, r.ir()) or "no register shows it")

def odd(r, c):
    start(r, c); live(r, c, 30 if "xp" in r.model else 6); s = r.save(); live(r, c, 3); a = r.ir()
    other = frames(c, r.model, soc=20, soh=30, v=4800)
    for n, f in (("normal", lambda: r.can(*other)), ("2 bytes long", lambda: r.can(*[(i, d[:2]) for i, d in other])), ("extended ids", lambda: r.can(*other, ext=True))):
        r.load(s); 
        for _ in range(4): f(); r.run(1000)
        print("  another battery's values,", n + ":", diff(a, r.ir()) or "nothing")

def change(r, c):
    for new, kind in ((1, 2), (2, 2), (8, 2), (5, 2), (17 if "xp" not in r.model else 18, 2), (20 if "xp" not in r.model else 7, 2), (3, 2), (28, 2), (30, 2), (c, 1), (c, 0)):
        start(r, c); live(r, c); a = r.ir(); r.brand(new, kind); r.run(3000); b = r.ir(); r.run(87000); d = r.ir()
        print("  HR 0 code %d -> type %d code %d: after 3 s" % (c, kind, new), diff(a, b) or "nothing", "| after 90 s", diff(b, d) or "nothing")

if __name__ == "__main__":
    m, part = sys.argv[1:3]; r = Rig(m)
    for c in map(int, sys.argv[3:]):
        print("==", m, part, "code", c); globals()[part](r, c); sys.stdout.flush()
