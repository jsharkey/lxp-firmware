#!/usr/bin/env python3
"""12000XP / 6000XP App: IR 4, 5, 97 by battery type (lithium, lead-acid, none), and what IR 10/11 are computed from.

Runs the App's own battery task and power task on seeded sources with a different value in each.  Usage: . env.sh; python3 xp_battery.py 12k|6k
Images: 12000XP App 0x07, 6000XP App 0x12.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from statusxp import Arm
M = {"12k": dict(task=0x080359DC, bms=0x2000C448, ok=0x2000DB3C, inv=0x2000CE66, blk=0x2000D7B0),
     "6k": dict(task=0x0801B390, bms=0x20006098, ok=0x2000745D, inv=0x20006A80, blk=0x200070D0)}
model = sys.argv[1]; m = M[model]; a = Arm(model); c = a.c; s = c["set1"]
def typ(t, brand=6): a.w16(s + 0xB, t << 8 | brand << 10)
def bms():
    b = m["bms"]; a.w16(b + 0x52, 51200); a.w8(b + 0xF3, 77); a.w8(b + 0xF4, 98); a.w32(b + 0xD8, 28000); a.w8(b + 0xF5, 3); a.w8(m["ok"], 1)
def show(n, k=600, inv=5010, fill=True):
    for i in range(k):
        if fill: bms()
        a.w16(m["inv"], inv); a.sim.call(m["task"], ())
    print("  %-52s IR 4 = %.1f V  SOC %3d %%  SOH %3d %%  IR 97 = %d Ah" % (n, a.ir(4) / 10, a.ir(5) & 255, a.ir(5) >> 8, a.ir(97))); sys.stdout.flush()
a.fresh(); a.w16(s + 0x70, 420)
print("==", model, "BMS store: 51.2 V, 77 %, SOH 98 %, 280 Ah; inverter sample 50.1 V; HR 147 = 420 Ah")
typ(2); show("lithium, BMS talking"); typ(2); show("lithium, inverter sample changed to 47.0 V (control)", 60, 4700)
typ(1); show("switched to lead-acid")
show("lead-acid, inverter sample 47.0 V (control)", 60, 4700)
typ(0); show("no battery")
typ(2); show("back to lithium"); typ(1); show("lead-acid again", 1, 5010)
if model == "6k":
    for br in (29, 30, 31): typ(2, br); show("lithium brand %d" % br)
print("  lead-acid SOC at rest by voltage:")
out = []
for v in (3900, 4100, 4400, 4600, 4800, 5000, 5200, 5400, 5600):
    a.fresh(); a.w16(s + 0x70, 420); typ(1)
    for i in range(3): a.w16(m["inv"], v); a.sim.call(m["task"], ())
    out.append("%.1f V %d %%" % (v / 100, a.ir(5) & 255))
print("   ", ", ".join(out))
