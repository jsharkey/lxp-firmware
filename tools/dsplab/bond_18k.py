#!/usr/bin/env python3
"""18kPV DSP 0x1C / 0x2B: neutral-ground bond output (HR 226 b4, GPIO 44).  Usage: . env.sh; python3 bond_18k.py 1|2
The routine that drives the grid and output relays is run alone, with the hardware strap bits and the parallel role set by hand."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dsplab"))
from rig18k import *
from wmap import Map
W = int(sys.argv[1]); r = Rig(W); d = r.d; b = r.hr(226)
m = Map("lux0952", "lux1453") if W == 2 else None
fn = (lambda a: m.fn(a)) if m else (lambda a: a)
F = fn(0x9B0D4); [fn(a) for a in (0x90382, 0x9211B, 0x8D077, 0x998B0, 0x9985B)]
w = (lambda a: m.word(a)) if m else (lambda a: a)
def ww(a):
    try: return w(a)
    except KeyError: return None                             # only the bus voltage check of parallel units; not needed here
WD = {n: ww(a) for n, a in dict(strap=0x116C7, role=0x10C04, w10348=0x10348, be9=0x10BE9, ac=0x10347, ac2=0x1034A, bus=0x10B28, need=0x11523).items()}
print("routine %x" % F, {k: v and "%x" % v for k, v in WD.items()})
def out(on, strap, role, a1, a2, good=1):
    r.load([(226, b & ~16 | on << 4)])
    d.w(WD["strap"], strap); d.w(WD["role"], role); d.w(WD["w10348"], 0)
    d.w(WD["be9"], 0x8000 | 0x210); d.w(WD["ac"], 0); d.w(WD["ac2"], 0); [d.w(WD[k], v) for k, v in (("bus", 5000), ("need", 0)) if WD[k]]
    for x in (0x7F0A, 0x7F0C): d.w(x, 0)
    d.call(F, al=a1, ah=a2)
    s, c = d.r(0x7F0A, 1)[0] >> 12 & 1, d.r(0x7F0C, 1)[0] >> 12 & 1
    return {(1, 0): "CLOSED", (0, 1): "open", (0, 0): "unchanged"}.get((s, c), "both")
for on in (0, 1):
    for strap, sn in ((0x48, "newer board"), (0x08, "older board")):
        for role in (1, 2, 3):
            print("HR 226 b4 = %d, %s, role %d: grid asked off: %s, grid relay on: %s, both relays off: %s" % (on, sn, role, out(on, strap, role, 0, 0), out(on, strap, role, 1, 0), out(on, strap, role, 1, 2)), flush=True)
d.close()
