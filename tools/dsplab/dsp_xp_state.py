#!/usr/bin/env python3
"""12000XP / 6000XP DSP: where the unit goes (grid or its own output) by battery limit, AC First and Battery ECO, what the
battery and inverter are commanded to do in an AC First window, and the W026 battery-low warning.

Usage: . env.sh; python3 dsp_xp_state.py xx09|x12     (12000XP DSP 0x09, 6000XP DSP 0x12; one Ghidra start)
Settings go through the App's Modbus handler and the DSP's own frame parser; readings are seeded (as tools/ghidra/EmuAcFirst.java).
The mode bit of HR 110 b10 is varied only because it is the gate in question; it isn't a published setting.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dsplab"))
from rig_xp import Xp
import exp_xp
ver = sys.argv[1]; c = exp_xp.IM[ver]; six = ver == "x12"
r = Xp(c.get("m", "12k"), dsp=c["dsp"], parse=c["parse"], rx=c["rx"]); d = r.d
v110, v120, v0 = r.hr(110), r.hr(120) & ~0x30, r.hr(0)
def p(*a): print(*a, flush=True)
A = (dict(w14=0x9C07, req=0x9B02, keep=(0x9B03, 1), zero=(0x9AE2, 0x9AE3, 0x99FE, 0x9AD4, 0x9AD5, 0x9ADD, 0x9ADA, 0x9CAC, 0x9C85, 0x9B12, 0x9AC4, 0x9AC5), w535=0x9C48, st=0x9AD2,
         leave=0x3EF6A8, go=0x3EF726, by=0x3EF878, warnf=0x3F204F, warn=0x9AE5, wbit=10, batf=0x3F278D, invf=0x3F237C) if six else
     dict(w14=0xB2C0, req=0xAE02, keep=(0xAE02, 0x40), zero=(0xADEA, 0xADEB, 0xAA3C, 0xADD4, 0xADD5, 0xADDD, 0xADE0, 0xB426, 0xB413, 0xAE1C, 0xADC1), w535=0xB300, st=0xADD2,
         leave=0x9A779, go=0x987D7, by=0x9D592, warnf=0x9CEEF, warn=0xADED, wbit=10, batf=0x9740A, invf=0x980A1))
SRC = 0x40
def setup(regs, acf=0, b15=0, discharge=1):
    r.load(regs); [d.w(a, 0) for a in A["zero"]]
    d.w(A["w535"], 1); d.w(A["st"], 0x8020, 0x1000 | 0x200 | SRC | 0x20)
    q = 4 | (0x10 if acf else 0); d.w(A["req"], q)
    k, b = A["keep"]; d.w(k, d.r(k) | b); d.w(A["w14"], 1 | (0x800 if discharge else 0) | b15 << 15)
def state():
    if d.call(A["leave"]) & 0xFFFF: return "own output"
    if d.call(A["go"]) & 0xFFFF: return "on grid"
    return "bypass" if d.call(A["by"]) & 0xFFFF else "standby"
def r110(hy, eco): return [(110, v110 & ~0x8400 | hy << 10 | eco << 15)]
def power(batt, inv, grid):
    if six:
        d.w(0x9AE0, 0x1010); d.wl(0x96C8, batt * 10); d.wl(0x96F2, inv * 10); d.wl(0x96F4, grid * 10)
        for a, v in ((0x96C1, 5200), (0x9C4D, 3000), (0x9B6F, 3000), (0x9B70, 3000), (0x9C50, 3000), (0x9B08, 60000), (0x9B1F, 0), (0x9B56, 0), (0x9B60, 0), (0x9B68, 3000), (0x96D2, 5200), (0x9B4E, 0), (0x9B4C, 0), (0x9B4F, 0)): d.w(a, v)
        d.wl(0x9B5A, 0)
    else:
        d.w(0xADE8, 0x1010); d.wl(0xAC0E, batt * 10); d.wl(0xAC04, inv * 10); d.wl(0xAC08, grid * 10); d.wl(0xAE0C, 120000); d.wl(0xAE0E, 120000); d.wl(0xAF1E, 0)
        for a, v in ((0xABC6, 5200), (0xB305, 3000), (0xB308, 3000), (0xAE29, 0), (0xAF17, 0), (0xAF21, 0), (0xAF2C, 3000), (0xABD6, 5200), (0xAF0C, 0), (0xAF10, 0), (0xAF0F, 0)): d.w(a, v)
    sg = lambda x: x - (1 << 32) if x >> 31 else x
    b = sg(d.call(A["batf"]) & 0xFFFFFFFF); i = sg(d.call(A["invf"]) & 0xFFFFFFFF)
    return "battery command %d W, inverter may put out %d W" % (b // 10, i // 10)
p("==", ver, "grid good, battery charged; battery at the on-grid end of discharge (HR 105/169) = limit")
for hy in (0, 1):
    for eco in (0, 1):
        o = []
        for name, kw in (("above the limit", {}), ("at the limit", dict(b15=1)), ("AC First window", dict(acf=1)), ("cut off", dict(discharge=0, b15=1))):
            try: setup(r110(hy, eco), **kw); o.append("%s: %s" % (name, state()))
            except ValueError as e: o.append(str(e))
        p("  HR 110 b10 = %d, Battery ECO = %d | " % (hy, eco) + " | ".join(o))
p("== powers on grid, 1000 W load")
for hy in (0, 1):
    for acf, b15 in ((1, 0), (0, 0), (0, 1)):
        for pv in (3000, 0):
            setup(r110(hy, 0), acf=acf, b15=b15)
            p("  HR 110 b10 = %d, AC First %d, at the limit %d, PV %4d W: %s" % (hy, acf, b15, pv, power(-pv, 0, 1000)))
p("== W026 battery voltage low (IR 62-63 b26)")
def warn(regs, v, soc, bat=2, load=0):
    r.load(regs); d.w(c["socok"], 0x103); d.w(A["w14"], 1); d.w(A["w535"], 0); d.w(c["load"], load); d.w(c["bt"], bat << 8 | 0x80)
    d.wl(c["volt"], v); d.w(c["soc"], soc); d.w(A["warn"], 0); d.w(A["req"], 4)
    n = None
    for k in range(1, 60):
        d.call(c["flags"]); d.call(A["warnf"])
        if d.r(A["warn"]) >> A["wbit"] & 1: n = k; break
    if n is None: return "no warning"
    return "warning after %d passes, IR 14 = 0x%x" % (n, d.r(A["w14"]))
V = [(120, v120), (162, 460)]; S = [(120, v120 | 0x10), (164, 25)]
for t, a in (("by voltage, HR 162 = 46.0: 46.1 V", (V, 4610, 10)), ("45.9 V", (V, 4590, 90)), ("by SOC, HR 164 = 25: 26 %", (S, 4200, 26)), ("24 %", (S, 5200, 24)),
             ("lead-acid, 45.9 V, load 10 %", (V, 4590, 90, 1, 100)), ("lead-acid, 45.9 V, load 30 %", (V, 4590, 90, 1, 300)), ("lead-acid, 44.7 V, load 30 %", (V, 4470, 90, 1, 300)),
             ("CONTROL no battery type, 45.9 V", (V, 4590, 90, 0))): p("  %-44s %s" % (t, warn(*a)))
