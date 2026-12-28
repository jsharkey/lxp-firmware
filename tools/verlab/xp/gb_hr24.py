#!/usr/bin/env python3
"""
GridBOSS: how long the grid relay stays open after the grid is back, by HR 24, on each App (read-only RE tool). gb_hr24.py

The main 10 ms task and the sampling interrupt of the image run in turn; "grid lost" and the voltages are put in RAM. Output: pin PE11.
The inverter is a one-line model: it keeps the backup bus at 240 V until the GridBOSS clears its "run alone" flag, then drops it.
"""
import sys
from gb11 import Unit
from gb_warn import VERS


def run(g, secs, top, ups):
    g.reset()
    ok = g.wr(24, secs), g.hr(24)
    now = [0]

    def good():
        for a, x in (("vgrid", 2400), ("vg_l1", 1200), ("vg_l2", 1200), ("vavg", 2400), ("fgrid", 6000), ("vups", now[0])):
            g.w(a, x, 2)
    for n in ("locked_grid",):
        g.w(n, 1)
    for n in ("change", "relbits"):
        g.w(n, 0)
    good()

    def tick():
        good()
        g.task(0)                                         # one pass of 10 ms
        good()
        g.run("isr", n=8)
        return g.sim.get_output("PE11")
    first = None
    for k in range(top):                                    # from the start until the relay closes for the first time
        if tick():
            first = k
            break
    now[0] = ups                                            # do the inverters keep the backup bus alive meanwhile?
    g.w("grid_lost", 1)
    g.w("st577", 4 if ups else 0, 2)
    for _ in range(100):
        g.w("grid_volt_bad", 1)
        lost = tick()
    g.w("grid_lost", 0)
    g.w("grid_volt_bad", 0)
    for n in ("locked_grid",):
        g.w(n, 1)
    back, on = None, {5: 0, 6: 0, 9: 0}
    for k in range(top):
        g.w("locked_grid", 1)
        g.w("change", 0)
        if not g.r("open_all"):
            now[0] = 0                                      # inverter model: it drops the backup bus once the GridBOSS stops asking it to run alone
            g.w("st577", 0, 2)
        if tick():
            back = k
            break
        w = g.ir(578)
        for b in (5, 6, 9):
            on[b] += w >> b & 1
    return ok, "first closing after %s passes" % first, "closed while lost: %d" % lost, "closes again after %s passes; passes until then with IR 578 b5, b6, b9 on: %s" % (back, on)


for ver in sys.argv[1:] or VERS if __name__ == "__main__" else ():
    g = Unit(ver)
    for ups in (0, 2400):
        for s in (2, 5, 7):
            print("0x%s backup bus %d V while the grid is away, HR 24 = %d:" % (ver, ups // 10, s), *run(g, s, 1000, ups), flush=True)
