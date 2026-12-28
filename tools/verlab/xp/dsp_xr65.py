#!/usr/bin/env python3
"""XR 60: the discharge power limit in the DSP for HR 65 = 80, for each test mode of the DSP: Modbus write in App 0x07, its frames, the parser of xx08 or xx09.
    dsp_xr65.py xx08|xx09"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."), d) for d in ("tools", "tools/dsplab")]
from xr_side import *
MAN[0x12D80] = 0x12D40                    # the receive buffer
MODE, OUT = {"xx08": (0x12A9C, 0x12A96), "xx09": (0x12ADC, 0x12AD6)}[VER]
r = B.Rig()
d, raw = r.d, dsp_emu.DspSim
keep = d.restore
for m in (0, 3, 4, 5, 6):
    def rest():
        keep()
        raw.w(d, MODE, m)
    d.restore = rest
    row = []
    for v in (80, 60):
        r.load([(65, v)])
        row.append(raw.r(d, OUT))
    print(VER, "test mode", m, "(word reads %d)" % raw.r(d, MODE), "HR 65 = 80, 60 -> limit", row, flush=True)
d.close()
