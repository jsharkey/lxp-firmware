#!/usr/bin/env python3
"""Several packs with different SOC on CAN: which one is IR 5, and which codes fill the pack block (IR 5000-5119)?   . env.sh; python3 t_packs.py MODEL
Three packs (0x400 | part << 5 | pack, seven parts each) with SOC 20, 50 and 80 next to a set that says SOC 55, for every code 0-29, 5 rounds; then a brand
change and 90 s of silence; and two masters that send different 0x355 frames in turn. Control: the same without the pack frames."""
import sys
from battlab import *
from t_silence import frames
SOCS = (20, 50, 80)
NAME = sys.argv[2].encode().ljust(8, b' ' if sys.argv[2:] == ['HINAESS'] else b'\0') if sys.argv[2:] else b'EG4-LL\0\0'       # what 0x35E says; the 18kPV and XR 60 compare it
def packs():
    out = []
    for p, soc in list(enumerate(SOCS))[1:] + [(0, SOCS[0])]:
        for part in range(7):
            d = le(5300 + p, -100 - p) + bytes([soc, 90 + p]) + le(10 + p) if part == 2 else bytes(8)
            out.append((0x400 | part << 5 | p, d))
    return out
def pk(r):
    v = r.ir(range(5000, 5120)); return v
def brief(v):
    return "IR 5000 = %d, 5001 = %d | " % (v[5000], v[5001]) + " ".join("%d=%d" % (k, x) for k, x in v.items() if k > 5001 and x and (k - 5002) % 30 in (6, 7, 8, 24)) 
if __name__ == "__main__":
    m = sys.argv[1]; r = Rig(m); groups = {}
    for c in range(30):
        r.load(r.base); r.brand(c); r.run(1500)
        for _ in range(5): r.can(*[(i, NAME if i == 0x35E and not (m == '18kpv2a' and c == 22) else d) for i, d in frames(c, m)], *packs()); r.run(1000)
        groups.setdefault("SOC %d, %s" % (r.ir([5])[5] & 255, brief(pk(r))), []).append(c)
        if c in (1, 6) : s = r.save(); cc = c
    for k, v in groups.items(): print(m, "codes", v, k)
    r.load(s); print("  code %d, then:" % cc, brief(pk(r)))
    r.brand(5); r.run(3000); print("  changed to code 5:", brief(pk(r)))
    r.load(s); r.brand(cc); r.run(90000); print("  silent 90 s:", brief(pk(r)))
    r.load(s)
    seq = []
    for k in range(6): r.can((0x355, le((20, 80)[k & 1], 97, 3331, 3322))); r.run(500); seq.append(r.ir([5])[5] & 255)
    print("  two masters say 20 and 80 in turn: IR 5 low reads", seq)
