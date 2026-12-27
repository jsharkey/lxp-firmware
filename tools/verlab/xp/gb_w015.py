#!/usr/bin/env python3
"""GridBOSS W015 (IR 124 b15, generator voltage or frequency out of range) on each App: with a generator that never ran, and with one that fails
while it is the source. The check (one call a pass), the source selector and the interrupt that copies the warnings, alone. gb_w015.py"""
import vlab as V
from gb11 import IMG, Unit
from gb_warn import VERS

for ver in VERS:
    g = Unit(ver)
    fn = V.carry(0x08036054, "eg40195", IMG[ver])

    def go(n, vgen, fgen=6000):
        for _ in range(n):
            g.w("vgen", vgen, 2)
            g.w("fgen", fgen, 2)
            g.sim.call(fn)
            g.run("select")
        g.run("isr")
        return g.ir(124) >> 15
    g.reset()
    for n in ("no_gen", "no_grid", "switching", "gen_lost", "gen_ctl+1"):
        g.w(n, 0)
    out = ["grid on, generator 240 V: %d" % go(600, 2400), "grid on, generator off (0 V): %d" % go(600, 0), "grid on, generator 300 V: %d" % go(600, 3000)]
    go(600, 2400)
    g.w("grid_lost", 1)
    out.append("grid lost, generator 240 V: %d, source %d" % (go(600, 2400), g.ir(126)))
    out.append("then the generator goes to 0 V: %d, source %d" % (go(600, 0), g.ir(126)))
    g.w("grid_lost", 0)
    out.append("grid back, generator still 0 V: %d" % go(600, 0))
    out.append("generator 240 V again: %d" % go(600, 2400))
    print("0x%s %08x" % (ver, fn), "; ".join(out), flush=True)
