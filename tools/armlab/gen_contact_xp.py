#!/usr/bin/env python3
"""XP generator start contact and its two timers (IR 598/583 b0, b1), run on the factory App code.

Runs the App's own contact/timer pass (one call = 20 ms) and records when PA12, the "generator delay"
bit sent to the DSP and the two timers change.  Usage: . env.sh; python3 gen_contact_xp.py 12k|6k
Images: 12000XP App 0x07, 6000XP App 0x12.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from statusxp import Arm
M = {"12k": dict(t=0x0801887C, k=0x08018A7C, dly=0x2000D810, dbit=3),
     "6k": dict(t=0x0801190C, k=0x08011B18, dly=0x20007110, dbit=7)}
model = sys.argv[1]; m = M[model]; a = Arm(model); c = a.c

def state():
    g = a.r16(c["gen"])
    return dict(wish=g >> 3 & 1, wait=g >> 1 & 1, cool=g & 1, contact=a.sim.get_output("PA12"), delay=a.r16(m["dly"]) >> m["dbit"] & 1)

def run(sec, t0, log):
    old = state()
    for i in range(int(sec * 50)):
        a.sim.call(m["t"], ()); a.sim.call(m["k"], ())
        s = state()
        if s != old:
            log.append("%8.2f s  %s" % (t0 + (i + 1) / 50, "  ".join("%s=%d" % kv for kv in s.items()))); old = s
    return t0 + sec

def wish(on):
    v = a.r16(c["gen"]); a.w16(c["gen"], v | 8 if on else v & ~8)

def case(name, hr237, ir90, again=None):
    a.fresh(); a.sim.uc.mem_write(c["set2"] + 0x6F, bytes([hr237]))
    a.w32(c["ir90"], ir90); a.run("f_pa12", 1, 0)
    log = []; t = run(2, 0, log)
    log.append("%8.2f s  -- charging wanted" % t); wish(1); t = run(130, t, log)
    log.append("%8.2f s  -- no longer wanted" % t); wish(0)
    if again:
        t = run(again, t, log); log.append("%8.2f s  -- wanted again" % t); wish(1); t = run(150, t, log)
    else:
        t = run(130 + hr237 * 6, t, log)
    print(name); print("\n".join("   " + x for x in log)); sys.stdout.flush()

ON, GRID = 0x80000000, 0x00100000
case("%s: no grid, generator not running, HR 237 = 10 (1.0 min)" % model, 10, 0)
case("%s: no grid, generator voltage already good, HR 237 = 10" % model, 10, ON)
case("%s: HR 237 = 0" % model, 0, 0)
case("%s: CONTROL grid good, relay not on the generator: nothing may close" % model, 10, GRID)
case("%s: wanted again 20 s into the cool-down (HR 237 = 10)" % model, 10, 0, again=140)
