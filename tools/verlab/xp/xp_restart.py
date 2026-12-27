#!/usr/bin/env python3
"""Do HR 176 and 177 survive a restart? The image boots on an emulated config flash, HR 176, 177 and (control) 99, 101 are written, its own tasks save them; then
the image boots again on what the flash holds.    xp_restart.py PART [RATING CODE ...]"""
import os
import sys
sys.path.append(os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."), "tools"))
import vlab as V
import arm_sim
old, dev, start = arm_sim.ArmSim.attach_config_flash, [], []


def attach(self, *a, **k):
    f = old(self, *a, **k)
    if start:
        f.mem[:] = start[0]
    dev.append(f)
    return f


arm_sim.ArmSim.attach_config_flash = attach
REGS = (0, 99, 176, 177)
CODES = [int(x) for x in sys.argv[2:]] or (4, 6)
part = sys.argv[1]
for code in CODES:
    start.clear()
    w = V.World(part)
    fresh = [w.hr(r) for r in REGS]
    ok = [w.write(0, w.hr(0) & ~0xE0 | code << 5), w.write(99, 540), w.write(176, 30), w.write(177, 5000)]
    set_ = [w.hr(r) for r in REGS]
    w.run(8000)
    start[:] = [bytes(dev[-1].mem)]
    w = V.World(part, defaults=False)
    first = [w.hr(r) for r in REGS]
    w.run(5000)
    print(w.tag(), "rating code", code, "HR 0, 99, 176, 177: fresh", fresh, "written", set_, ok, "| after restart", first, "| 5 s later", [w.hr(r) for r in REGS], flush=True)
