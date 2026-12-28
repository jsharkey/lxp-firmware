#!/usr/bin/env python3
"""18kPV Charge last (HR 110 b4): the App's own time-window routine turns the setting into a request bit, its frames carry it to the DSP, and the
DSP's power limiter then works out the most battery charge power.  App 0x1B + DSP 0x1C.   Usage: . env.sh; python3 charge_last_18k.py"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dsplab"))
from rig18k import *
r = Rig(1); d = r.d; a = r.r.a; s = a.s if hasattr(a, "s") else a.sim
CMD = 0x200098DC
def frames(on, cmd=(0, 0), run=True):
    a.load([(110, r.hr(110) & ~0x10 | on << 4)])
    a.b(CMD, cmd[0]); a.b(CMD + 1, cmd[1])
    if run: s.call(0x0800F444, (0, 0))
    print("   App request bytes", bytes(s.uc.mem_read(CMD, 2)).hex() if hasattr(s, "uc") else bytes(s.rbytes(CMD, 2)).hex())
    return [bytes(x) for x in a.blocks()]
def put(f):
    d.restore()
    for b in f + f: d.w(r.r.RX, *b); d.call(r.r.PARSE, al=4)
def setup(f, state, inv):
    put(f); d.call(0x8D0D7)
    d.w(0x10428, state); d.w(0x11115, 1); d.w(0x10BEC, 0)
    for x in (0x11738, 0x1173E, 0x11740, 0x11742, 0x11746): d.wl(x, 120000)
    d.wl(0x10BAA, 120000); d.wl(0x10B94, inv * 10); d.wl(0x11512, inv * 10); d.wl(0x10B34, fl(120000))      # inverter output, its present limit
def limit(f, exp, chg, state=0xC, inv=3000, first=0):
    """Most charge power (W) the limiter allows; first: passes of the surplus check (8c409) before it."""
    setup(f, state, inv); d.wl(0x11516, chg * 10); d.wl(0x10B9E, chg * 10)
    for _ in range(first): d.call(0x8C409)
    bec = d.r(0x10BEC)
    v = exp * 10
    for _ in range(53): d.call(0x8AAEF, al=v & 0xFFFF, ah=(v >> 16) & 0xFFFF)
    return round(f32(d.rl(0x11506)) / 10), bec if isinstance(bec, int) else bec[0]
fs = {}
for on in (0, 1):
    print("HR 110 b4 =", on); fs[on] = frames(on)
rams = {}
for on in (0, 1): put(fs[on]); rams[on] = r.ram()
b = rams[0]; ks = b if isinstance(b, dict) else range(len(b))
print("DSP words that change:", {"%x" % k: ("%x" % rams[0][k], "%x" % rams[1][k]) for k in ks if rams[0][k] != rams[1][k]})
print("control, a charge request (b1) pending: "); frames(1, cmd=(2, 0))
for chg in (0, 2000):
    for n in (0, 1): print("charging from PV, battery takes %d W, exporting -3000/0/3000/6000 W, setting %s:" % (chg, ("off", "on")[n]), [limit(fs[n], e, chg)[0] for e in (-3000, 0, 3000, 6000)], flush=True)
print("setting on, surplus check first; inverter output 3 / 11.9 / 11.96 / 12 kW of a 12 kW limit: (W allowed, surplus flag)", [limit(fs[1], 3000, 0, inv=i, first=260) for i in (3000, 11900, 11960, 12000)])
print("setting off, the same:", [limit(fs[0], 3000, 0, inv=i, first=260) for i in (3000, 12000)])
d.close()
