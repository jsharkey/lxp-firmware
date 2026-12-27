#!/usr/bin/env python3
"""12000XP / 6000XP App: AC couple end SOC (HR 221) of 101 against 100, battery at 100 %.  Usage: . env.sh; python3 xp_accouple_end.py"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from statusxp import Arm
import parity6k as P
for k in ("12k", "6k"):
    a = Arm(k); c = P.CFG[k]; s = c["settings"]; fw = 0x40
    for end in (90, 100, 101):
        a.fresh(); a.w16(s + 0x33, a.r16(s + 0x33) & ~0x30 | 0x10); a.w8(s + 0x24, a.r8(s + 0x24) | 8)
        a.w8(c["bank"], 0x40); a.w8(s + 0x52, 20); a.w8(s + 0x53, 90)
        ok = a.write(221, end); out = []
        for soc in (60, 20, 60, 89, 90, 99, 100, 100):
            a.battery(soc, 3); a.sim.call(c["accouple"], ()); out.append("%d%%:%s" % (soc, "on" if a.r16(c["acflag"]) & fw else "off"))
        print(k, "HR 221 =", end, "accepted" if ok else "refused", a.sim.call(a.c["hr"], (221,)) & 0xFFFF, " ".join(out))
