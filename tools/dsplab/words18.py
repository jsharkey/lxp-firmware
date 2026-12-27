#!/usr/bin/env python3
"""18kPV: which DSP RAM words follow each setting (App write -> settings frames -> DSP parser).  Usage: . env.sh; python3 words18.py 1|2"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dsplab"))
from rig18k import *
r = Rig(int(sys.argv[1]))
def ram(regs):
    r.load(regs); return r.ram()
b = ram([]); base = {n: r.hr(n) for n in (110, 179, 226, 21, 0, 1, 233)}
print({k: hex(v) for k, v in base.items()})
T = [("control, nothing", [])]
for reg, bits in ((110, range(16)), (179, range(16)), (226, range(16)), (21, range(16)), (233, range(16))):
    T += [("HR %d b%d" % (reg, i), [(reg, base[reg] ^ (1 << i))]) for i in bits]
for reg, v in ((25, 1800), (26, 2700), (27, 4800), (28, 5100), (41, 2700), (61, 40), (62, 900), (90, 208), (90, 240), (268, 50)): T.append(("HR %d=%d" % (reg, v), [(reg, v)]))
for v in range(1, 8): T.append(("HR 59=%d" % v, [(59, v)]))
for name, regs in T:
    try: x = ram(regs)
    except Exception as e: print(name, "refused", repr(e)[:60]); continue
    ks = [k for k in (b if isinstance(b, dict) else range(len(b))) if b[k] != x[k]]
    print(name, " ".join("%x:%x>%x" % (k, b[k], x[k]) for k in ks[:10]), flush=True)
r.d.close()
