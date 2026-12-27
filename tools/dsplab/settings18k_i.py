#!/usr/bin/env python3
"""18kPV settings that had never been run on the DSP: HR 25-28, 41, 59, 61, 62, 90, 268.   Usage: . env.sh; python3 settings18k_i.py 1|2
1 = App 0x1B + DSP 0x1C, 2 = App 0x2A + DSP 0x2B.  Written over Modbus, sent in the App's frames, then one DSP routine alone with sensors set by
hand.  HR 41's 30,000-cycle average is shortened by presetting the averaging buffer's length (HR 41 uses HR 39/40 only for the length)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dsplab"))
from rig18k import *
from wmap import Map
W = int(sys.argv[1]); r = Rig(W); d = r.d
m = Map("lux0952", "lux1453") if W == 2 else None
fn = (lambda a: m.fn(a)) if m else (lambda a: a)
FN = {n: fn(a) for n, a in dict(conn=0x89406, prot=0x88AF9, react=0x89FD5, eps=0x8FD64).items()}
if m: [m.fn(a) for a in (0x8916A, 0x88FB3, 0x88AA1, 0x966C1, 0x8A8E7)]
def w(a):
    if not m: return a
    fixed = {0x10B93: 0x119DD, 0x10B94: 0x119DE, 0x11555: 0x127DD, 0x10BB6: 0x11A08, 0x10BB5: 0x11A07, 0x11740: 0x12B88, 0x11742: 0x12B8A}
    return fixed.get(a) or m.word(a)                      # fixed: read side by side in 89fd5 and 8a5ca
def tryx(name, f):
    try: print(name, f(), flush=True)
    except Exception as e: print(name, "NOT RUN:", repr(e)[:110], flush=True)
b1, b110 = r.hr(1), r.hr(110)
print("routines", {k: "%x" % v for k, v in FN.items()})
# ---- HR 25-28: the voltage and frequency window in which the unit may connect
def conn(regs, v, hz):
    r.load(regs)
    d.w(w(0x10BE7), 0x10); d.w(w(0x10BE9), 0); d.w(w(0x10BEA), 0); d.w(w(0x10A40), v); d.w(w(0x10A53), hz); d.w(w(0x10BCE), 0); d.w(w(0x10435), 0)
    d.w(w(0x116C3), d.r(w(0x116C3), 1)[0] | 0x400)
    for _ in range(105): d.call(FN["conn"])
    return d.r(w(0x10BCE), 1)[0] >> 1 & 1
def hr25():
    S = [(25, 2000), (26, 2500), (27, 4800), (28, 5100)]
    return {"set 200.0-250.0 V, 48.00-51.00 Hz; V 200.0/200.1/249.9/250.0": [conn(S, v, 5000) for v in (2000, 2001, 2499, 2500)],
            "Hz 47.99/48.00/51.00/51.01": [conn(S, 2300, f) for f in (4799, 4800, 5100, 5101)], "defaults: 199.9 V, 51.01 Hz": [conn([], 1999, 5000), conn([], 2300, 5101)]}
tryx("HR 25-28 'grid good' bit:", hr25)
# ---- HR 41: average grid voltage limit
def hr41(lim, v):
    r.load([(41, lim)]); d.w(w(0x10BE7), 0); d.w(w(0x10437), 0); d.w(w(0x10434), 0); d.w(w(0x10435), 0); d.w(w(0x10428), 4)
    d.w(w(0x1084A), v)                                # the running average itself
    d.call(FN["prot"], al=2300)
    return d.r(w(0x10434), 1)[0] >> 1 & 1
tryx("HR 41 over-voltage trip, limit 250.0 V, average 249.9/250.0/255.0:", lambda: [hr41(2500, v) for v in (2499, 2500, 2550)])
tryx("   default 260.0 V, average 255.0 / 260.0:", lambda: [hr41(2600, v) for v in (2550, 2600)])
# ---- HR 59, 61, 62: reactive power
def react(regs, load=50, p=6000, st=4):
    r.load(regs)
    d.w(w(0x10428), st); d.w(w(0x11555), 10); d.w(w(0x10BE9), 0); d.w(w(0x10A40), 2300); d.w(w(0x10B93), load); d.wl(w(0x10B94), p * 10)
    d.wl(w(0x11740), 120000); d.wl(w(0x11742), 120000)
    for _ in range(3): d.call(FN["react"])
    q = d.rl(w(0x10BB6)); q -= (q >> 31 & 1) << 32
    return "Q %d var, IR 19 word %d" % (round(q / 10), d.r(w(0x10BB5), 1)[0])
for k in range(8): tryx("HR 59 = %d, HR 61 = 40, HR 62 = 900, 6 kW of 12:" % k, lambda: react([(59, k), (61, 40), (62, 900)]))
for v in (750, 900, 1000): tryx("HR 59 = 1, HR 62 = %d:" % v, lambda: react([(59, 1), (62, v)]))
for v in (0, 20, 80): tryx("HR 59 = 4, HR 61 = %d:" % v, lambda: react([(59, 4), (61, v)]))
tryx("HR 59 = 4, HR 61 left at its default:", lambda: react([(59, 4)]))
tryx("HR 59 = 4, HR 61 = 40, load 4 %:", lambda: react([(59, 4), (61, 40)], 4, 480))
# ---- HR 90: off-grid voltage
def eps(v90, v):
    r.load([(90, v90)]); d.w(w(0x10428), 0x40); d.w(w(0x10437), 0); d.wl(w(0x11740), 120000)
    for x in (0x10A56, 0x10A57, 0x10A58): d.w(w(x), v)
    for x in (0x11450, 0x1144B): d.w(w(x), 0)
    for n in range(1, 260):
        d.call(FN["eps"])
        if d.r(w(0x10437), 1)[0] >> 12 & 1: return n
    return None
tryx("HR 90: low-output fault after N passes at 145/147/167/169 V with 208 V:", lambda: [eps(208, v) for v in (1450, 1470, 1670, 1690)])
tryx("HR 90:                                       the same with 240 V:", lambda: [eps(240, v) for v in (1450, 1470, 1670, 1690)])
if W == 2:
    r.load([]); a = d.rl(0x12B82); r.load([(268, 50)]); print("HR 268: export limit on the DSP, default 255 / 50: %d / %d W; HR 103 left alone" % (a / 10, d.rl(0x12B82) / 10))
d.close()
