#!/usr/bin/env python3
"""18kPV: what HR 41, 63-66, 74, 82, 170, 220-223 and 226 do, run on the factory ARM and DSP images.

  arm    AC-couple start/end (HR 220-223), which settings frame bytes carry the power percentages (HR 64-66, 74, 82),
         the fan test of HR 170 bit 3 and the warning filter of HR 226 bit 3. Needs only the ARM image.
  dsp    power limits from the percentages, the soft-start ramp (HR 63) and the ten-minute average behind HR 41.
         Also needs tools/dsp_emu.py with FAAB-xx1C_Para075_20240619 as DSP_PROJECT.

Built on settings18k.py: registers are written through the factory Modbus handler and reach the DSP in the ARM's own
frames. Each routine is called on its own; the DSP calls these once per mains cycle (task 0x8d357, posted by the PLL).
"""
import os
import struct
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from settings18k import (Arm, RXBUF, PARSE, STATE, VGRID, FREQ, RATED, RATEDP, SOC, VBAT, FLAGS, WHY, KW12)

ACCOUPLE, FAN = 0x08010a08, 0x080136f8
WARNFILTER, WARNFILTER_END = 0x080249ba, 0x080249fe      # inside the task 0x080245cc that takes in the DSP frames
WARN, RELAY, FAN_ON, RESULT, INV_STATE = 0x20009618, 0x20009888, 0x20009b15, 0x20009825, 0x20009aff


def arm_group():
    a = Arm()
    b179 = a.hr(179) & ~0x0d00

    print("AC couple (HR 179 bit 11 on): is the AC-coupled source wanted? Battery level up, then down")
    low = [(220, 50), (221, 90), (222, 500), (223, 560)]
    socs = (10, 50, 51, 89, 90, 100, 90, 51, 50)
    volts = (450, 500, 501, 559, 560, 600, 501, 500)
    for name, regs in (("defaults", []), ("HR 220-223 = 50, 90, 50.0, 56.0", low)):
        for bit10, addr, xs in ((0, SOC, socs), (1, VBAT, volts)):
            a.load([(179, b179 | 1 << 11 | bit10 << 10)] + regs)
            a.b(FLAGS, 0)
            row = []
            for x in xs:
                a.b(addr, x) if addr == SOC else a.h(addr, x)
                a.run(ACCOUPLE)
                row.append("%s:%d" % (x if addr == SOC else x / 10, a.b(FLAGS) >> 7))
            print("  %-34s %-7s %s" % (name, "voltage" if bit10 else "SOC", " ".join(row)))

    print("Percentages in frame block 0 (bytes 0x16 AC charge, 0x17 charge, 0x18 discharge), HR 64/65/66/74/82 = 41/42/60/44/45")
    a.load([(64, 41), (65, 42), (66, 60), (74, 44), (82, 45)])
    for name, f in (("no schedule active", 0), ("AC charge", 1), ("charge first", 2), ("forced discharge", 4)):
        a.b(FLAGS, f)
        print("  %-20s %s" % (name, list(a.blocks()[0][0x16:0x19])))
    a.load([(64, 100)])
    x = a.blocks()
    a.load([(64, 10)])
    print("  HR 64 = 100 and 10 give the same frames: %s" % (x == a.blocks()))

    print("HR 170 bit 3: passes of the fan routine (one per 20 ms) with the fan on, until the bit clears")
    a.load([(170, 8)])
    on = n = 0
    while a.b(RELAY) & 8 and n < 4000:
        a.run(FAN)
        n += 1
        on += a.b(FAN_ON) == 1
    print("  on %d of %d passes, 'passed' flag %d" % (on, n, a.b(RESULT) >> 5 & 1))

    print("HR 226 bit 3: warning word before and after the filter, all 32 warnings raised")
    for v in (0x80, 0x88):
        a.load([(226, v)])
        a.s.uc.mem_write(WARN, b"\xff" * 4)
        a.s.uc.emu_start(WARNFILTER | 1, WARNFILTER_END)
        print("  HR 226 = 0x%02x: %08x" % (v, struct.unpack("<I", a.s.rbytes(WARN, 4))[0]))


def dsp_group():
    from dsp_emu import DspSim
    a, d = Arm(), DspSim()
    d.snapshot()

    def load(regs, flags=0):
        a.load([(1, 0), (0, 0x02c2)] + list(regs))
        a.b(FLAGS, flags)
        f = a.blocks()
        d.restore()
        for b in f + f:
            d.w(RXBUF, *b)
            d.call(PARSE, al=4)
        for x in (RATED, RATEDP, 0x11742, 0x11744, 0x11746):
            d.wl(x, KW12)

    def f32(x):
        return struct.unpack("<f", struct.pack("<I", d.rl(x)))[0]

    print("Limits in % of rating")
    for name, regs, flags, state, fn, out in (
            ("HR 65, discharging", (65,), 0, 0x10, 0x8f8bf, 0x114fe),
            ("HR 82, forced discharge active", (82,), 4, 0x10, 0x8f8bf, 0x114fe),
            ("HR 64, charging", (64,), 0, 0x20, 0x8fb4d, 0x11504),
            ("HR 74, charge first active", (74,), 2, 0x20, 0x8fb4d, 0x11504),
            ("HR 66, AC charge", (66,), 0, 0x20, 0x8bb14, 0x10b4a)):
        row = []
        for pct in (100, 50, 20):
            load([(regs[0], pct)], flags)
            d.w(STATE, state)
            for x in (0x114fc, 0x11500, 0x11502, 0x11506, 0x11508, 0x1150a):
                d.wl(x, struct.unpack("<I", struct.pack("<f", KW12))[0])
            d.w(FREQ, 6000)
            d.w(VGRID, 2400)
            d.call(fn)
            row.append("%d -> %.1f" % (pct, f32(out) * 100 / KW12))
        print("  %-32s %s" % (name, ", ".join(row)))

    print("HR 63: rise of the limit per call, and what that is in 0.1 % of rating per minute at one call per mains cycle")
    for side, state, fn, out in (("grid output", 4, 0x8b157, 0x10b2a), ("AC charge", 0x20, 0x8bb14, 0x10b44)):
        for hz in (50, 60):
            for hr63 in (1000, 100):
                load([(0, 0x02c0), (63, hr63)])
                d.w(0x116c2, d.r(0x116c2) | 0x40)                  # HR 21 bit 6
                d.w(STATE, state)
                d.w(FREQ, hz * 100)
                d.w(VGRID, 2400)
                for x in (0x11555, 0x11557, 0x11558, 0x11559, 0x1155b):
                    d.w(x, 99)
                d.w(0x10be9, 0)
                d.w(0x116ee, 0)
                d.w(0x10be8, 4)
                v = []
                for _ in range(4):
                    d.wl(out, struct.unpack("<I", struct.pack("<f", 24000 if not v else f32(out)))[0])
                    d.call(fn)
                    v.append(f32(out))
                up = (v[-1] - v[0]) / 3
                print("  %-12s %d Hz, HR 63 = %-5d %.3f W per call = %.0f per minute" % (side, hz, hr63, up / 10, up / KW12 * 1000 * hz * 60))

    print("HR 41: the average compared with it, one call per mains cycle, grid 240.0 V from the start, then 264.0 V")
    d.restore()
    for x in (0x10847, 0x10849, 0x1084a):
        d.w(x, 0)
    for x in (0x1091a, 0x1091c):
        d.wl(x, 0)
    d.w(0x10a5b, *([2400] * 200))
    n = 0
    last = d.r(0x1084a)
    marks = []
    for n in range(1, 451):
        r = d.call(0x88aa1, al=2640, ah=600) & 0xffff
        if r != last:
            marks.append("%d: %.1f V" % (n, r / 10))
            last = r
    print("  average changes at calls " + ", ".join(marks) + "; slots used: %d" % d.r(0x10848))
    d.close()


if __name__ == "__main__":
    if "dsp" in sys.argv[1:]:
        dsp_group()
    if "arm" in sys.argv[1:] or len(sys.argv) == 1:
        arm_group()
