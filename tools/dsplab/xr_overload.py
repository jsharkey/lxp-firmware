#!/usr/bin/env python3
"""XR 60 DSP: the off-grid power (W, total and on one leg) from which each overload counter counts, for HR 90 = 208, 230 and 240 and with the fifth fan's
flag (App 0x08, settings block 0, byte 0x24 bit 4) clear and set. The DSP's overload routine alone, on the rig of xr_side.py.
    python3 xr_overload.py xx09|xx0B"""
import runpy
import sys
ver = sys.argv[1]
sys.argv = ["xr_side.py", ver]
g = runpy.run_path("xr_side.py", run_name="rig")
B = g["B"]
if ver != "xx09":
    for a in list(g["dump"]("eg40267")):                 # as xr_side.py does: line up the routines first, for the addresses in RAM
        if len(g["dump"]("eg40267")[a]) > 20:
            try:
                g["M"].fn(a)
            except (KeyError, IndexError):
                pass
raw = g["dsp_emu"].DspSim                                # the class without the address map
r = B.Rig()
d = r.d


def counts(regs, total, leg, fan):
    r.load(regs)
    r.set({B.STATE: 0x40, 0x11a5c: 0, B.SYSTYPE: 8, B.COUNTRY: 0, 0x12b2b: 0, 0x11898: 2300, 0x11899: 1150, 0x1189a: 1150, 0x1269c: 100})
    for a, x in ((0x119ee, total), (0x119f4, leg), (0x119f6, 0), (0x119bc, 0), (0x119c4, 0), (0x119c8, 0)):
        d.wl(a, x)
    n = 4 if ver == "xx0B" else 3
    raw.w(d, 0x12697, *[0] * n)                          # the counters, at the same place in both
    if ver == "xx0B":
        raw.w(d, 0x12D71, fan << 4)
    d.call(0x95bf5)
    return raw.r(d, 0x12697, n)


def edge(f, lo, hi):
    if not f(hi):
        return None
    while hi - lo > 100:
        m = (lo + hi) // 2
        lo, hi = (lo, m) if f(m) else (m, hi)
    return hi // 10


for volt in (208, 230, 240):
    regs = [(90, volt)] if volt != 230 else []
    for fan in ((0, 1) if ver == "xx0B" else (0,)):
        n = 4 if ver == "xx0B" else 3
        print("HR 90 = %d, fan flag %d: total" % (volt, fan), [edge(lambda x: counts(regs, x, 0, fan)[i], 0, 300000) for i in range(n)],
              "one leg", [edge(lambda x: counts(regs, 0, x, fan)[i], 0, 300000) for i in range(n)], flush=True)
