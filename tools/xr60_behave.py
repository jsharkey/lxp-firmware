#!/usr/bin/env python3
"""XR 60: what the DSP does with the holding registers, and what its readings are compared with.

Each test writes holding registers over Modbus on the emulated ARM (FCAA-07xx), hands the ARM's settings frames to the
DSP's own parser (FCAA-xx09, tools/dsp_emu.py), seeds the readings and calls one DSP routine. Nothing is patched.

  python3 tools/xr60_behave.py            all groups, one process each, about 1 min on 4 cores
  python3 tools/xr60_behave.py GROUP...   grid, reactive, active, switches, readings, offgrid, response, enables, peak, status

Same setup as tools/xr60_dsp.py. Percentages are of the 18.0 kW rating. Results: docs/61, docs/63, docs/64.
"""
import os
import random
import struct
import sys
from concurrent.futures import ThreadPoolExecutor
import subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp_emu import DspSim, DspError
from xr60_dsp import arm, blocks, put, STUB
from xr60_trace import FRAME, TAGS

RATED = 180000                                   # 18.0 kW in 0.1 W
STATE, SYSTYPE, COUNTRY = 0x12814, 0x12ac1, 0x12ac0
FAULT, WARN = 0x12821, 0x12823
# everything the DSP measuring task 0x8e5fd calls
MEASURE = (0x88035, 0x88b97, 0x890eb, 0x892d2, 0x89527, 0x89589, 0x897f2, 0x8a25a, 0x8aef0, 0x8b832, 0x8c3a6, 0x8c796, 0x8caab,
           0x8cc44, 0x8cd40, 0x8ce09, 0x8d22c, 0x8d330, 0x8d382, 0x8dad0, 0x8dc2f, 0x8dcc1, 0x8de8a, 0x8e033, 0x8e10a, 0xa1f26)


class Rig:
    def __init__(self):
        self.w = arm()
        self.s = self.w.sim
        self.s0 = self.w.snap
        self.cur = self.w.bank()
        base = blocks(self.s)
        self.d = d = DspSim()
        for a in range(0, 0x1000, 0x80):         # start-up copies the fast routines from flash 0x82800 to RAM 0xb000
            d.w(0xb000 + a, *d.r(0x82800 + a, 0x80))
        d.hook(STUB)
        for _ in range(3):
            for b in base:
                put(d, b)
        self.rated()
        d.snapshot()

    def rated(self):
        for a in (0x12b48, 0x12b4a, 0x12b4c, 0x12b4e, 0x12b50):
            self.d.wl(a, RATED)

    def bit(self, reg, b, on):
        v = self.cur[reg]
        return reg, (v | 1 << b) if on else (v & ~(1 << b))

    def load(self, regs=(), **words):
        """DSP with these holding registers written, in this order."""
        w, s, d = self.w, self.s, self.d
        w.snap = self.s0
        for r, v in regs:
            x = w.write(r, v)
            if x["exception"] is not None or x["error"]:
                raise RuntimeError("HR %d = %d refused" % (r, v))
            w.snap = s.snapshot()
        s.restore(w.snap)
        f = blocks(s)
        w.snap = self.s0
        d.restore()
        for b in f:
            put(d, b)
        self.rated()

    def set(self, m):
        for a, v in m.items():
            self.d.w(a, v)

    def f32(self, a):
        return struct.unpack("<f", struct.pack("<I", self.d.rl(a)))[0]

    def wf(self, a, x):
        self.d.wl(a, struct.unpack("<I", struct.pack("<f", x))[0])


def s32(x):
    return x - (1 << 32) if x >> 31 else x


def pct(x):
    return round(x / RATED * 100, 1)


# ---------------------------------------------------------------- grid protection
def grid(r):
    d = r.d

    def trip(fn, regs, val, freq, maxn=430):
        r.load(regs)
        r.set({0x11895: freq, 0x11a5c: 1, 0x11a5f: 0, 0x12822: 0, WARN: 0, 0x12824: 0, 0x12825: 0})
        for n in range(1, maxn):
            d.call(fn, al=val)
            if d.r(WARN) & 7:
                return n
        return None

    V = [(37, 1000), (33, 1100), (38, 3000), (34, 2900), (31, 20), (32, 40), (35, 60), (36, 80), (39, 100), (40, 120)]
    F = [(50, 4550), (46, 4600), (51, 6000), (47, 5900), (44, 20), (45, 40), (48, 60), (49, 80), (52, 100), (53, 120)]
    print("trip: routine calls (one per mains cycle) until the trip")
    for reg, t, v in ((31, 20, 1830), (32, 40, 2700), (35, 60, 1090), (36, 80, 2950), (39, 100, 990), (40, 120, 3050)):
        print("  HR %d = %d, %.1f V, 50 Hz: %s" % (reg, t, v / 10, trip(0x88b97, V, v, 5000)))
    for reg, t, v in ((44, 20, 4740), (45, 40, 5200), (48, 60, 4590), (49, 80, 5950), (52, 100, 4540), (53, 120, 6050)):
        print("  HR %d = %d, %.2f Hz: %s" % (reg, t, v / 100, trip(0x892d2, F, v, 5000)))
    print("  HR 31 = 20 at 60 Hz: %s; with HR 179 b5 = 1 at 50 Hz: %s" % (
        trip(0x88b97, V, 1830, 6000), trip(0x88b97, V + [r.bit(179, 5, 1)], 1830, 5000)))

    def conn(regs, volt, freq, after_fault=0):
        r.load(regs)
        r.set({0x11880: volt, 0x11895: freq, 0x11a5f: 0, 0x11a5c: 0x10, 0x11a5e: 0, SYSTYPE: 0, 0x12add: 0, 0x12adc: 0,
               WARN: 0, 0x11a2a: 0, 0x12826: after_fault})
        for _ in range(103):
            d.call(0x89589)
        return d.r(0x11a2a) >> 1 & 1

    print("connect window at the defaults (HR 25-28 = 1920, 2600, 4750, 5150)")
    print("  " + "  ".join("%.1f V %.2f Hz:%d" % (v / 10, f / 100, conn([], v, f)) for v, f in (
        (1910, 5000), (1930, 5000), (2590, 5000), (2610, 5000), (2300, 4740), (2300, 4760), (2300, 5140), (2300, 5160))))
    print("  moved: HR 25=1950 at 193.0 V: %d; HR 26=2500 at 259.0 V: %d; HR 27=4800 at 47.60 Hz: %d; HR 28=5200 at 51.60 Hz: %d" % (
        conn([(25, 1950)], 1930, 5000), conn([(26, 2500)], 2590, 5000), conn([(27, 4800)], 2300, 4760),
        conn([(28, 5200)], 2300, 5160)))

    def wait(flag):
        r.load([(23, 45), (24, 300)])
        r.set({0x11880: 2300, 0x11895: 5000, 0x11a5f: 1, 0x11a5c: 0x10, 0x11a5e: 0, SYSTYPE: 0, 0x12add: 0, 0x12adc: 0, WARN: 0,
               0x12826: flag})
        for _ in range(103):
            d.call(0x89589)
        return d.r(0x11a29)

    print("  countdown with HR 23=45, HR 24=300: %d normally, %d after a fault" % (wait(0), wait(1)))


# ---------------------------------------------------------------- reactive power
def reactive(r):
    d = r.d

    def qv(regs, v):
        r.load(regs)
        d.w(STATE, 4)
        for _ in range(24):
            q = d.call(0x89e11, al=v)
        return pct(s32(q))

    volts = (1900, 1995, 2050, 2300, 2450, 2560, 2650)
    print("Q(V), Q in % of rating at " + ", ".join("%.1f" % (v / 10) for v in volts) + " V")
    for regs in ([], [(54, 40)], [(121, 10)], [(55, 2100), (56, 2000), (57, 2400), (58, 2500)]):
        print("  %-55s %s" % (regs or "defaults", [qv(regs, v) for v in volts]))

    def pf(regs, load=50, volt=2300, country=0):
        r.load(regs)
        r.set({STATE: 4, 0x127db: 10, 0x119dd: load, 0x11880: volt, 0x11a5c: 0, 0x11a5e: 0, SYSTYPE: 0, COUNTRY: country})
        d.wl(0x119de, 90000)
        for _ in range(30):
            d.call(0x8a25a)
        return "IR 19 word %d, Q/P %.1f %%" % (d.r(0x11a07), s32(d.rl(0x11a08)) / 900)

    print("HR 59 = 1 (fixed power factor)")
    for v in (900, 1900, 800, 1000):
        print("  HR 62 = %-5d %s" % (v, pf([(59, 1), (62, v)])))
    print("HR 59 modes at half load, HR 61 = 40 and 20")
    for m in range(8):
        print("  mode %d: %s | %s" % (m, pf([(59, m), (61, 40)]), pf([(59, m), (61, 20)])))
    print("HR 59 = 2, grid type 8, 80 %% load: 240.0 V: %s; 243.0 V: %s; 240.0 V with HR 92 = 2350: %s" % (
        pf([(59, 2)], 80, 2400, 8), pf([(59, 2)], 80, 2430, 8), pf([(59, 2), (92, 2350)], 80, 2400, 8)))
    regs = [(121, 10), (54, 20), (187, 30), (188, 40), (189, 20), (190, 50), (191, 80), (192, 95)]

    def qp(p, regs=regs):
        r.load(regs)
        d.w(STATE, 4)
        return pct(s32(d.call(0x8a1b8, al=p)))
    print("Q(P) with HR 121=10 54=20 187=30 188=40 189=20 190=50 191=80 192=95")
    print("  " + "  ".join("%d%%:%s" % (p, qp(p)) for p in (10, 21, 51, 60, 70, 81, 96, 100)))


# ---------------------------------------------------------------- active power
def active(r):
    d = r.d

    def vw(regs, v):
        r.load(regs)
        r.set({STATE: 4, SYSTYPE: 8, 0x116ac: v, 0x11a5e: 0, 0x11a60: 0})
        r.wf(0x1196e, 1e9)
        for _ in range(3):
            d.call(0x8ac7a, al=v)
        return pct(r.f32(0x11794)), round(r.f32(0x1179a), 5)

    on = [r.bit(179, 4, 1)]
    volts = (2500, 2544, 2568, 2592, 2640, 2700)
    print("Volt-Watt, power limit in % at " + ", ".join("%.1f" % (v / 10) for v in volts) + " V")
    for regs in (on, on + [(184, 40)], on + [(181, 2560), (182, 2600)], [r.bit(179, 4, 0)]):
        print("  %-45s %s" % (regs, [vw(regs, v)[0] for v in volts]))
    print("  filter factor for HR 183 = 0, 1000, 5000, 20000: %s" % [vw(on + [(183, x)], 2592)[1] for x in (0, 1000, 5000, 20000)])

    def fw(regs, f):
        r.load(regs)
        r.set({STATE: 4, SYSTYPE: 8, COUNTRY: 0, 0x11a5e: 0, 0x116a2: 5000})
        d.wl(0x119a6, 90000)
        for _ in range(40):
            d.call(0x8a809, xar4=0, xar5=0, al=f)
        return pct(r.f32(0x1178c)), pct(r.f32(0x1178e))
    en = r.bit(21, 1, 1)
    freqs = (4900, 4940, 5000, 5030, 5100)
    print("Freq-Watt from half load, two DSP limits in % at " + ", ".join("%.2f" % (f / 100) for f in freqs) + " Hz")
    for regs in ([en, (136, 40)], [en, (136, 40), (115, 5050)], [en, (136, 40), (134, 4950), (193, 20)], [r.bit(21, 1, 0), (136, 40)]):
        print("  %-60s %s" % (regs, [fw(regs, f) for f in freqs]))

    def soft(regs, f=5000):
        r.load(regs)
        r.set({SYSTYPE: 8, STATE: 0})
        d.call(0x8b832)
        r.set({STATE: 4, 0x127db: 5, 0x11880: 2300, 0x11895: f, 0x127a7: 4000})
        o = []
        for _ in range(3):
            d.call(0x8b832)
            o.append(r.f32(0x1196c) / RATED)
        return round((o[2] - o[1]) * f / 100 * 60 * 1000, 1)
    print("soft start, permille of rating per minute at one call per mains cycle, 50 and 60 Hz")
    for regs in ([], [(63, 500)], [(63, 100)], [r.bit(21, 6, 0)]):
        print("  %-25s %s %s" % (regs or "defaults (HR 63 = 1000)", soft(regs), soft(regs, 6000)))

    def limit(p):
        r.load([(60, p)])
        r.set({SYSTYPE: 8, STATE: 0})
        d.call(0x8b832)
        d.w(STATE, 4)
        d.call(0x8b832)
        return pct(r.f32(0x1196e))
    print("HR 60 = 100, 50, 20: active power limit %s" % [limit(p) for p in (100, 50, 20)])

    def dis(p):
        r.load([(65, p)])
        r.set({STATE: 0x10, COUNTRY: 0, 0x127a6: 4000, 0x12b37: 32000})
        r.wf(0x12784, 1e9)
        r.wf(0x1277c, 1e9)
        d.call(0x95610)
        return pct(r.f32(0x1277e))
    print("HR 65 = 100, 60, 30: discharge power limit %s" % [dis(p) for p in (100, 60, 30)])

    def imp(h, p):
        r.load([(116, h)])
        r.set({STATE: 4, 0x11a5d: 0, 0x127c8: 0, 0x11a5f: 0, 0x11a5e: 0, 0x11ec7: 0})
        d.wl(0x119c0, p * 10)
        d.wl(0x119a6, 0)
        d.wl(0x119b0, 0)
        for _ in range(205):
            d.call(0x8ce09)
        return d.r(0x11a5d) >> 4 & 1
    print("start-discharge flag by grid import: " + "; ".join("HR 116=%d: %s" % (h, " ".join(
        "%d W:%d" % (p, imp(h, p)) for p in (140, 160, 340, 360))) for h in (200, 400)))


# ---------------------------------------------------------------- feature switches
def switches(r):
    d = r.d

    def lvrt(on, v):
        r.load([r.bit(21, 3, on)])
        r.set({SYSTYPE: 8, STATE: 4, 0x11a5e: 0, 0x11a5c: 1, 0x11895: 5000})
        d.call(0x88b97, al=v)
        return d.r(0x11a5e) >> 10 & 3
    print("HR 21 b3 (ride-through), state at 90, 97, 230, 265 V: off %s, on %s" % tuple(
        [lvrt(o, v) for v in (900, 970, 2300, 2650)] for o in (0, 1)))

    def neutral(on, limit, x):
        r.load([r.bit(21, 5, on), (242, limit)])
        r.set({0x11880: 2300, 0x11a5e: 0, FAULT: 0})
        for _ in range(101):
            d.call(0x8d330, al=x)
        return d.r(FAULT) >> 7 & 1
    print("HR 21 b5 (neutral detect), fault bit: " + "; ".join("b5=%d HR 242=%d: %s" % (o, t, " ".join(
        "%d:%d" % (x, neutral(o, t, x)) for x in (90, 120, 160))) for o, t in ((0, 100), (1, 100), (1, 150))))

    def iso(on):
        r.load([r.bit(21, 12, on)])
        r.set({0x127c7: 2, WARN: 0, 0x127e9: 0})
        d.call(0x93b1c)
        return hex(d.r(0x127c7))
    print("HR 21 b12 (ISO), self-test state word: off %s, on %s" % (iso(0), iso(1)))

    def gfci(on):
        r.load([r.bit(21, 13, on)])
        r.set({0x11a2a: 0, STATE: 4, WARN: 0x20, 0x12825: 0x20, 0x11a5e: 0})
        d.call(0x8caab)
        return d.r(WARN) >> 5 & 1
    print("HR 21 b13 (GFCI), an active GFCI fault stays: off %d, on %d" % (gfci(0), gfci(1)))

    def dci(on, x):
        r.load([r.bit(21, 14, on)])
        r.set({STATE: 4, 0x119dd: 50, 0x11880: 2300, WARN: 0, 0x11862: 3, 0x11860: 100, 0x116df: 3000})
        for _ in range(40):
            d.call(0x8cc44, al=x)
        return d.r(WARN) >> 6 & 1
    print("HR 21 b14 (DCI), fault at 0 and at a high reading: off %s, on %s" % tuple([dci(o, x) for x in (0, 900)] for o in (0, 1)))
    print("grid export limit word: " + "; ".join("%s: %d" % (n, (r.load(g), d.r(0x11a9a))[1]) for n, g in (
        ("defaults", []), ("HR 21 b15=0", [r.bit(21, 15, 0)]), ("HR 110 b1=1", [r.bit(110, 1, 1)]))))
    for n, g in (("defaults", []), ("HR 110 b2=1", [r.bit(110, 2, 1)])):
        r.load(g)
        print("connect frequency window (DSP words), %s: %s" % (n, sorted(d.r(0x11842, 2))))
    gain = {}
    for lo in range(4):
        r.load([(110, r.cur[110] & ~0x3060 | lo << 5)])
        gain[lo] = d.r(0x12c1b)
    print("HR 110 b5-6 = 0..3: CT scale code %s" % gain)


# ---------------------------------------------------------------- off-grid output and temperatures
def edge(f, lo, hi):
    """The highest value for which f is still true."""
    while hi - lo > 1:
        m = (lo + hi) // 2
        lo, hi = (m, hi) if f(m) else (lo, m)
    return lo


def offgrid(r):
    d = r.d

    def setup(regs, total=0, l1=0, l2=0, v=2300, v1=1150, v2=1150):
        r.load(regs)
        r.set({STATE: 0x40, 0x11a5c: 0, SYSTYPE: 8, COUNTRY: 0, 0x12b2b: 0, 0x11898: v, 0x11899: v1, 0x1189a: v2, 0x1269c: 100})
        for a, x in ((0x119ee, total), (0x119f4, l1), (0x119f6, l2), (0x119bc, 0), (0x119c4, 0), (0x119c8, 0)):
            d.wl(a, x)
        d.w(0x12697, *[0] * 3)
        d.w(0x1269d, *[0] * 12)
        d.call(0x95bf5)
    under = lambda i: d.r(0x1269d + i)
    print("under-voltage: last reading counted by the five levels (0.1 V)")
    for h in (230, 240):
        def lv(i, **k):
            setup([(90, h)] if h != 230 else [], **k)
            return under(i)
        print("  HR 90 = %d: IR 20 word %s, IR 127 word %s, IR 128 word, level 5 %d" % (
            h, [edge(lambda x: lv(i, v=x, v1=2000, v2=2000), 1000, 3000) for i in range(5)],
            [edge(lambda x: lv(i, v=3000, v1=x, v2=2000), 300, 2000) for i in range(5)],
            edge(lambda x: lv(4, v=3000, v1=2000, v2=x), 300, 2000)))
    print("overload: which of three levels count")
    for k in ((161900, 0, 0), (162100, 0, 0), (200100, 0, 0), (240100, 0, 0), (0, 80900, 0), (0, 81100, 0), (0, 0, 81100), (0, 120100, 0)):
        setup([], *k)
        print("  total %.0f W, L1 %.0f W, L2 %.0f W: %s" % (*[x / 10 for x in k], d.r(0x12697, 3)))

    def temp(**k):
        r.load()
        r.set({0x11a64: 900, 0x12b6f: 900, SYSTYPE: 0, FAULT: 0})
        for _ in range(8):
            d.call(0xa13a8, **{**dict(al=250, ah=250, xar4=250, xar5=250), **k})
        return d.r(FAULT) >> 9 & 1
    print("over-temperature fault, limit word 900: " + "; ".join("%s %s" % (n, " ".join(
        "%d:%d" % (x, temp(**{a: x & 0xffff})) for x in (940, 960, -390, -410))) for n, a in (("IR 64 word", "al"), ("IR 108 word", "ah"))))


# ---------------------------------------------------------------- readings
def readings(r):
    d = r.d

    def meter(volt, amp=0, state=4):
        d.restore()
        for a in (0x12b06, 0x12b07, 0x12b0a, 0x12b0c, 0x12b0d, 0x12b0e):
            d.w(a, 1024)                         # calibration factors: 1.0
        r.set({0x11d01: 100, SYSTYPE: 8, 0x11a5c: 1, STATE: state, 0x127db: 9})
        for a in (0x11d0c, 0x11d12, 0x11d1c, 0x11d1e, 0x11d46, 0x11d48, 0x11d4a):
            d.wl(a, volt * volt * 100)
        for a in (0x11d2a, 0x11d2c):
            d.wl(a, amp * amp * 100)
        d.call(0x88035, limit=60000)
    print("metering, the same raw RMS value in every voltage channel")
    for v in (1000, 500):
        meter(v)
        print("  %d: IR 12 %d, IR 121 %d, IR 140 %d, IR 141 %d, IR 20 %d, IR 127 %d, IR 128 %d" % (
            v, *[d.r(a) for a in (0x11880, 0x11884, 0x11966, 0x11967, 0x11898, 0x11899, 0x1189a)]))
    print("off-grid apparent power per leg (0.1 VA, the overload input) against IR 127 x IR 18")
    for i in (500, 1000):
        meter(1000, i, 0x40)
        va = d.rl(0x119c4)
        print("  IR 18 word %d, IR 127 word %d: %d, ratio %.2f" % (d.r(0x11885), d.r(0x11899), va, d.r(0x11885) * d.r(0x11899) / va))

    def pv(start, v, i):
        r.load([(22, start)] if start != r.cur[22] else [])
        r.set({0x12b2c: 5600, 0x12acb: 4})
        for k in range(3):
            r.wf(0x12706 + 2 * k, v if k == i else 0)
        for _ in range(400):
            d.call(0x94df5, limit=20000)
        return d.r(0x127ce)
    print("PV input started (HR 20 = 4)")
    for i in range(3):
        print("  IR %d word: %s" % (i + 1, "; ".join("HR 22=%d, %d:%d" % (h, v, pv(h, v, i)) for h, v in (
            (1200, 1190), (1200, 1210), (1500, 1490), (1500, 1510)))))

    def bus(b1, b2, p):
        d.restore()
        r.set({0x127a7: b1, 0x127a6: b2, 0x12acd: 1200, FAULT: 0, 0x127c8: 0x40})
        for k, x in enumerate((p, 0, 0)):
            r.wf(0x12700 + 2 * k, x)
        for _ in range(100):
            d.call(0x95f8f)
        return d.r(FAULT) >> 10 & 1
    print("bus sample fault, IR 38 word = 4000: PV 4490:%d 4510:%d; IR 39 word 4490:%d 4510:%d" % (
        bus(4000, 4000, 4490), bus(4000, 4000, 4510), bus(4000, 4490, 0), bus(4000, 4510, 0)))


# ---------------------------------------------------------------- lock-in / lock-out points and filter times
def response(r):
    d = r.d

    def lock92(v93, seq):
        r.load([(59, 2), (92, 2415), (93, v93)])
        r.set({STATE: 4, 0x127db: 10, 0x119dd: 80, 0x11a5c: 0, 0x11a5e: 0, SYSTYPE: 0, COUNTRY: 8})
        d.wl(0x119de, 90000)
        o = []
        for v in seq:
            d.w(0x11880, v)
            for _ in range(4):
                d.call(0x8a25a)
            o.append(d.r(0x11697))
        return o
    seq = (2400, 2430, 2390, 2310, 2290, 2240)
    print("HR 59=2, grid type 8, HR 92=2415: mode on at %s V" % ", ".join("%.1f" % (v / 10) for v in seq))
    for v in (2300, 2250):
        print("  HR 93=%d: %s" % (v, lock92(v, seq)))

    def lock94(a, b, seq, mode=6):
        r.load([(59, mode), (94, a), (95, b)])
        r.set({STATE: 4, 0x127db: 10, 0x11880: 2300, 0x11a5c: 0, 0x11a5e: 0, SYSTYPE: 0, COUNTRY: 8, 0x11698: 0})
        d.wl(0x119de, 90000)
        o = []
        for p in seq:
            r.set({0x119dd: p, 0x1169a: 0, 0x1169b: 0})
            d.wl(0x11774, 0)                    # its 256-call average starts afresh
            for _ in range(260):
                d.call(0x8a25a)
            o.append(d.r(0x11698))
        return o
    seq = (3, 15, 22, 6, 4)
    print("HR 59=6 and 7, grid type 8: Q(V) on at output %s %%" % ", ".join(map(str, seq)))
    for a, b in ((20, 5), (14, 5), (20, 8)):
        print("  HR 94=%d HR 95=%d: %s" % (a, b, lock94(a, b, seq)))
    print("  HR 94=20 HR 95=5, HR 59=7: %s" % lock94(20, 5, seq, 7))

    def delay(n):
        r.load([(59, 6), (96, n)])
        r.set({STATE: 4, SYSTYPE: 0, 0x11683: 0})
        for i in range(1, 200):
            if abs(s32(d.call(0x89e11, al=2000))) > 1000:
                return i

    def filt96(n, f):
        r.load([(59, 6), (96, n)])
        r.set({STATE: 4, SYSTYPE: 8, COUNTRY: 0, 0x127db: 10, 0x119dd: 80, 0x11880: 2300, 0x11a5c: 0, 0x11a5e: 0, 0x11895: f})
        d.wl(0x119de, 90000)
        for _ in range(3):
            d.call(0x8a25a)
        return round(1 / r.f32(0x11780) - 1, 1)
    print("HR 96: calls before Q(V) starts for 0, 20, 100: %s; with system-type bit 3 set, filter 1/(1+x), x for 1, 10 at 50 Hz: %s, at 60 Hz: %s" % (
        [delay(n) for n in (0, 20, 100)], [filt96(n, 5000) for n in (1, 10)], [filt96(n, 6000) for n in (1, 10)]))

    def filt97(n):
        r.load([r.bit(21, 1, 1), (97, n)])
        r.set({STATE: 4, SYSTYPE: 8, COUNTRY: 0, 0x11a5e: 0, 0x116a2: 5000})
        d.wl(0x119a6, 90000)
        for _ in range(3):
            d.call(0x8a809, xar4=0, xar5=0, al=5100)
        return round(1 / r.f32(0x11792) - 1, 1)
    print("HR 97: frequency-derating filter 1/(1+x), x for 0, 5, 20, 50: %s" % [filt97(n) for n in (0, 5, 20, 50)])

    def vref(n, f):
        r.load([(59, 7), (186, n)])
        r.set({STATE: 4, SYSTYPE: 8, 0x12b2b: 0, 0x11895: f})
        r.wf(0x11766, 2300.)
        for i in range(1, 400):
            d.call(0x8a007, al=2400)
            if i > 1 and d.rl(0x1176c) == 0:
                return i - 1
    print("HR 186: calls (one per mains cycle) the DSP holds a new Vref for 1, 2, 5 at 50 Hz: %s, at 60 Hz: %s" % (
        [vref(n, 5000) for n in (1, 2, 5)], [vref(n, 6000) for n in (1, 2, 5)]))

    def ramp(regs, f, over):
        r.load([r.bit(21, 1, 1)] + regs)
        r.set({STATE: 0x10, SYSTYPE: 0, COUNTRY: 8, 0x11a5e: 0, 0x11a5d: 0})
        d.w(0x116fd, *[0] * 12)
        d.wl(0x119a6, 90000)
        for k in range(60):
            d.call(0x8d382, al=f)
            if k == 16:                         # the delay HR 97 sets has run out
                d.w(0x11a5d, d.r(0x11a5d) | (0x800 if over else 0x8000))
        return pct(r.f32(0x1180a))
    fo, fu = (5030, 5050, 5100, 5140), (4940, 4920, 4900, 4870)
    print("grid type 8, discharging at 50 %%: power target in %% at %s Hz" % ", ".join("%.2f" % (f / 100) for f in fo))
    for x in (5150, 5200):
        print("  HR 115=5025 HR 124=%d: %s" % (x, [ramp([(124, x)], f, 1) for f in fo]))
    print("  at %s Hz" % ", ".join("%.2f" % (f / 100) for f in fu))
    for x in (4900, 4850):
        print("  HR 134=4980 HR 135=%d: %s" % (x, [ramp([(134, 4980), (135, x)], f, 0) for f in fu]))


# ---------------------------------------------------------------- enables that were only read before
def enables(r):
    d = r.d

    def seamless(b8, b0, volt):
        v = r.cur[21] & ~0x101 | b8 << 8 | b0
        r.load([(21, v)])
        r.set({0x12b3c: 0, 0x11ec5: 0, 0x11a5f: 0, 0x11dca: 0, 0x11afc: 0, 0x11afb: 0, 0x11a5e: 0, 0x11b80: volt})
        d.call(0x8dc2f)
        eps = d.r(0x12ac7) & 1
        for _ in range(60):
            d.call(0x9f941)
        return "off-grid enable %d, fast grid-loss flag %d" % (eps, d.r(0x11dca) >> 8 & 1)
    for a in ((1, 1, 0), (1, 1, 3000), (0, 1, 0), (1, 0, 0)):
        print("HR 21 b8=%d b0=%d, grid sample %d: %s" % (*a, seamless(*a)))

    d.hook(0xa1f97, 0x975db, 0xa1ddc, 0x94c85, 0x94d5d)

    def island(on):
        r.load([r.bit(21, 4, on)])
        r.set({STATE: 4, 0x11a5e: 0, 0x12b38: 10, 0x12b7a: 0, 0x11dc7: 0, 0x11ac7: 0, 0x11ac9: 0, 0x11dec: 0, 0x11a42: 0})
        for a in range(0x11dde, 0x11de6, 2):
            d.wl(a, 250000)
        d.wl(0x11b22, 0)
        t, dt = 0, 2000000
        for _ in range(300):                    # a mains period that keeps drifting
            dt += 800
            t += dt
            d.wl(0x5004, t)
            d.w(0x5017, 2)
            d.call(0xb713)
        return d.r(0x11dec), r.f32(0x11e46) != 0
    print("HR 21 b4 (anti-islanding): gain and whether a disturbance is added: off %s, on %s" % (island(0), island(1)))

    def standby(b9, cmd):
        r.load([r.bit(21, 9, b9)])
        fr = [0x43, cmd] + [0] * 46
        d.w(0x12d80, *fr)
        crc = d.call(0xa061b, al=48, xar4=0x12d80) & 0xffff
        ring = 0x12b80 + 100
        d.w(ring, *fr, crc >> 8, crc & 255)
        r.set({0x12adb: 9, 0x12c17: 0, 0x1550: 0x2000, 0x11eb3: 1, 0x12c2a: 0, 0x12c2e: 60000, 0x1a804: 2, 0x12eae: 50})
        d.w(0x12ea8, 0, 50, 50, 0)
        d.wl(0x12eac, ring)
        d.wl(0x1263a, 0x1a800)
        try:
            d.call(0x9d170, limit=30000)        # the receive task never returns: stop it after one frame
        except DspError:
            pass
        return d.r(0x12adb)
    print("run flag (9 = not written) with the ARM's run command 1 / 0: HR 21 b9=0: %d %d; b9=1: %d %d" % (
        standby(0, 0x80), standby(0, 0), standby(1, 0x80), standby(1, 0)))

    def nobat(fn, on, pv=1):
        r.load([r.bit(110, 0, on)])
        r.set({0x12818: 0, 0x12adb: 1, 0x12820: 0, 0x12821: 0, 0x11ec7: 0, 0x11a5c: 0, 0x11a5e: 0, 0x11a5f: 0, 0x11dc7: 0x2000,
               0x11dc8: 0, 0x127cf: 0, 0x127ce: pv, 0x127df: 10, 0x127dc: 13, 0x127db: 10, 0x12ac7: 1, STATE: 0, 0x12824: 0,
               0x12825: 0, 0x11ec6: 0, 0x11ec3: 0, 0x12827: 0, 0x12828: 0, 0x1281e: 0})
        d.call(fn)
        return "%x" % d.r(STATE)
    print("no grid, no battery, PV good: next state, HR 110 b0 = 0 / 1: %s; the same without PV: %s" % tuple(
        ", ".join("%s / %s" % (nobat(f, 0, pv), nobat(f, 1, pv)) for f in (0x9a57f, 0x9a78b)) for pv in (1, 3)))

    def share(on):
        r.load([r.bit(110, 3, on)])
        r.set({0x12c1c: 0x7f, 0x11ec7: 0x100, 0x1222f: 1, 0x11f00: 0, 0x12c27: 0, 0x11ec4: 0})
        d.call(0x9d41b)
        return d.r(0x11ec4) >> 4 & 1
    print("HR 110 b3 (battery shared): shared-battery flag in the parallel data: off %d, on %d" % (share(0), share(1)))

    def ct(on):
        r.load([r.bit(179, 0, on)])
        r.set({0x12c1b: 0, SYSTYPE: 1, STATE: 4, 0x12b09: 1024, 0x12b3a: 0})
        d.wl(0x12b46, 100000)
        d.w(0x11d00, *[1000] * 0x60)
        for a, x in ((0x11d66, 30000000), (0x11d6a, 20000000), (0x11d6e, 0)):
            d.wl(a, x)
        d.call(0x88035)
        return [s32(d.rl(a)) for a in (0x119be, 0x119c0)]
    print("HR 179 b0 (CT direction), 0.1 W grid power words: off %s, on %s" % (ct(0), ct(1)))

    def wiring(m, v):
        r.load([(20, m)])
        r.set({0x12add: 0, 0x12adc: 0, 0x12680: 0, 0x12681: 0, 0x12682: 0, 0x12683: 0, 0x12687: 0, 0x12684: 0, 0x127e3: 0,
               0x127ce: 0, 0x12c1d: 0, 0x12b3c: 0, 0x11f08: 0, 0x12824: 0, 0x12b2c: 5500})
        for a, x in zip((0x12706, 0x12708, 0x1270a), v):
            r.wf(a, x)
        d.call(0x94df5)
        return d.r(0x127e3)
    h, lo = 3000., 0.
    print("HR 20 = 0..7: PV input code with all three, 1+2, 2+3, 1+3 and only 1 live")
    print("  " + "  ".join("%d:%s" % (m, [wiring(m, v) for v in ((h, h, h), (h, h, lo), (lo, h, h), (h, lo, h), (h, lo, lo))]) for m in range(8)))
    r.load()
    clear = []
    for regs in ([], [(114, 1)]):
        r.load(regs)
        r.set({0x12c1c: 0x7f, 0x11ec7: 0x100, 0x1222f: 1, 0x11f00: 0})
        for a in (0x12820, 0x12821, 0x12824):
            d.w(a, 0xffff)
        d.call(0x9d41b)
        clear.append(["%04x" % d.r(a) for a in (0x12820, 0x12821, 0x12824)])
    print("fault words 0x12820, 0x12821, 0x12824 seeded ffff: without a write %s, after HR 114 = 1 %s" % tuple(clear))

    def island_ok(on):
        r.load([r.bit(21, 0, on)])
        r.set({0x12b3c: 0, 0x12824: 0, 0x12825: 0, 0x11f08: 0, 0x11f1b: 0, 0x11fbe: 0, 0x11ec7: 0})
        d.call(0x8dc2f)
        return d.call(0x98e95) & 0xffff
    print("HR 21 b0: off-grid running allowed: off %d, on %d" % (island_ok(0), island_ok(1)))


# ---------------------------------------------------------------- peak shaving and Gen Boost, ARM and DSP
def peak(r):
    d, s = r.d, r.s

    def load(regs, soc=30, gen=0, fn=0x0806a0c0):
        """The settings, then the ARM's own routine at 09:00, then its frames into the DSP."""
        w = r.w
        w.snap = r.s0
        for reg, v in regs:
            x = w.write(reg, v)
            if x["exception"] is not None or x["error"]:
                raise RuntimeError("HR %d = %d refused" % (reg, v))
            w.snap = s.snapshot()
        s.restore(w.snap)
        w.snap = r.s0
        for a, v in ((0x2000eb70, bytes([soc])), (0x2000e9f0, struct.pack("<H", 1000)), (0x2000e669, bytes([0, 9])),
                     (0x2000eb95, bytes([gen]))):
            s.uc.mem_write(a, v)
        for _ in range(2):
            s.uc.mem_write(0x2000ea66, bytes(2))
            s.call(fn, ())
        f = blocks(s)
        d.restore()
        for b in f:
            put(d, b)
        r.rated()

    def shave(p, on=1, b8=0):
        v = r.cur[179] & ~0x180 | on << 7 | b8 << 8
        if not on:
            return [(179, v)]
        return [(179, v), (206, p), (207, 60), (209, 8), (210, 10)]

    def charge(regs, imp, st, gen=0, rating=0, **k):
        load(regs, gen=gen, **k)
        flags = d.r(0x127c8)
        r.set({0x1213b: 1, STATE: st, SYSTYPE: 1, 0x127c8: flags | 3, 0x127c9: 0, 0x11a5e: 0x20 if gen else 0, 0x11a5f: 0,
               0x11a5d: 0x40, 0x11a62: 0, 0x12db2: 0, 0x11ec7: 0})
        if rating:
            d.wl(0x12b5c, rating * 10)
        for a, x in ((0x119a6, 0), (0x119b0, 60000), (0x119e8, 60000), (0x11a1a, 0), (0x119f0, 0), (0x12794, 0), (0x12790, 60000),
                     (0x12b5e, 260000), (0x12796, 0)):
            d.wl(a, x)
        for a in (0x12730, 0x12732, 0x12734):
            r.wf(a, 0.)
        d.w(0x116af, 100)
        acc = -imp * 10
        d.call(0x8aef0, al=acc & 0xffff, ah=acc >> 16 & 0xffff)
        return round(r.f32(0x11992 if st == 0x20 else 0x12788) / 10)
    imports = (4000, 6000, 8000, 10000)
    print("charging the battery at 6000 W: charge power allowed (W) at a grid import of %s W" % ", ".join(map(str, imports)))
    for st in (0xc, 0x20):
        for n, regs, soc in (("off", shave(0, 0), 30), ("HR 206=50", shave(50), 30), ("HR 206=80", shave(80), 30), ("HR 206=100", shave(100), 30),
                             ("HR 206=80, SOC above HR 207", shave(80), 70)):
            print("  state %x, %-28s %s" % (st, n, [min(18000, charge(regs, g, st, soc=soc)) for g in imports]))

    def start(regs, imp, soc=30):
        load(regs, soc=soc)
        r.set({STATE: 4, 0x1213b: 1, 0x11a5d: 0, 0x11a5f: 0, 0x11a5e: 0, 0x11ec7: 0})
        for a, x in ((0x119c0, imp * 10), (0x119a6, 0), (0x119b0, 0)):
            d.wl(a, x)
        for _ in range(205):
            d.call(0x8ce09)
        return d.r(0x11a5d) >> 4 & 1
    imports = (3000, 4700, 4900, 7700, 7900)
    print("battery discharge started at a grid import of %s W" % ", ".join(map(str, imports)))
    for n, regs in (("off", shave(0, 0)), ("HR 206=50", shave(50)), ("HR 206=80", shave(80))):
        print("  %-10s %s" % (n, [start(regs, g) for g in imports]))
    imports = (4000, 6000, 8000)
    print("generator running, HR 206=50, charge power allowed (W) at a generator load of %s W" % ", ".join(map(str, imports)))
    for b8 in (0, 1):
        for rate in (7000, 9000):
            print("  HR 179 b8=%d, generator limit %d W: %s" % (b8, rate, [charge(shave(50, 1, b8), g, 0xc, 1, rate) for g in imports]))
    for on in (0, 1):
        load([r.bit(110, 4, on)], fn=0x08068c02)
        flags = d.r(0x127c8)
        o = []
        for exp in (0, 3000, 6000):
            r.set({0x1213b: 1, STATE: 0xc, SYSTYPE: 1, 0x127c8: flags & ~1 | 2, 0x127c9: 0, 0x11a5e: 0, 0x11a5f: 0, 0x11a5d: 0,
                   0x11a62: 0, 0x12db2: 0, 0x11ec7: 0})
            for a, x in ((0x119a6, 0), (0x119b0, 20000), (0x119de, 20000), (0x12794, 0), (0x12790, 20000), (0x12b5e, 180000), (0x12796, 0)):
                d.wl(a, x)
            d.w(0x116af, 100)
            d.call(0x8aef0, al=exp * 10 & 0xffff, ah=exp * 10 >> 16)
            o.append(round(r.f32(0x12788) / 10))
        print("HR 110 b4=%d (charge last): charge power allowed (W) while exporting 0, 3000, 6000 W, charging 2000 W: %s" % (on, o))


def status(r):
    """Input registers whose source is a DSP status word. Each DSP frame goes through the ARM's own parser."""
    d, s = r.d, r.s

    def ir(record):
        d.w(0x12dc0, *[0] * 0x60)
        d.call(0x9c7ff, al=0, ah=record)
        f = bytes(x & 255 for x in d.r(0x12dc0, 0x60))
        s.restore(r.s0)
        s.uc.mem_write(FRAME, f)
        s.call(TAGS, (0,))
        return r.w.bank("ir")

    for n, leg in ((0, 1), (1, 2), (2, 3), (14, 1), (15, 1)):
        d.restore()
        r.set({0x12ccc: 3, 0x12cc3: 0, 0x12cc4: 99, 0x11f07: 0, 0x11f09: 0, 0x11ec7: 0})
        d.w(0x12ee8, *[int(i < n) for i in range(16)])
        try:
            d.call(0x98cb5, limit=60000)
        except DspError:
            pass
        count = {a: d.r(a) for a in (0x11f07, 0x11f09)}
        d.restore()
        r.set({**count, 0x11f1b: leg, 0x11ec7: 0, 0x12cc0: 0, 0x11a5c: 0x1c00, 0x11a5e: 0})
        d.call(0x8dcc1)
        angle, b = d.r(0x119a4), ir(4)
        print("%2d other units heard, leg input %d: IR 113 bits 8-15 = %d, bits 2-3 = %d, output angle word %d" % (
            n, leg, b[113] >> 8, b[113] >> 2 & 3, angle))

    F = {4: 0x9a57f, 0xc: 0x9a8b2, 0x10: 0x9aa7b, 0x14: 0x9ac0a}
    clear = {a: 0 for a in (0x12818, 0x12820, 0x12821, 0x12822, 0x12823, 0x11ec5, 0x11ec6, 0x11ec3, 0x11ec7, 0x127c7, 0x127c8, 0x127c9,
                            0x127ca, 0x11a5c, 0x11a5d, 0x11a5e, 0x11a5f, 0x11a62, 0x11dc8, 0x11dca, 0x11dcb, 0x12824, 0x12825, 0x12827,
                            0x12828, 0x1281e, 0x12adc, 0x11fbe, 0x11f08, 0x11f1b)}
    clear.update({0x12adb: 1, 0x127ce: 1, 0x127cf: 3, 0x11dc7: 0x2000, 0x12ac7: 1})
    for name, x in (("stopped by the ARM", {0x12adb: 0}), ("fault", {0x12820: 4}), ("over-current or parallel stop", {0x127c7: 0x40}), ("grid lost", {})):
        o = []
        for state, fn in F.items():
            d.restore()
            r.set({**clear, STATE: state, **x})
            d.call(fn)
            o.append("0x%02x -> 0x%02x, IR 21 = %04x" % (state, d.r(STATE), ir(5)[21]))
        print("%s: %s" % (name, "; ".join(o)))

    q, last = random.Random(1), set()
    d.restore()
    for _ in range(6):
        for a in range(0x12000, 0x12240, 8):
            d.w(a, *[q.randrange(300) for _ in range(8)])
        d.w(0x1213b, 1)
        last.add(ir(7)[147])
    f = bytearray(0x60)
    f[0], f[25] = 7, 0x5a
    s.restore(r.s0)
    s.uc.mem_write(FRAME, bytes(f))
    s.call(TAGS, (0,))
    print("record 7 built by the DSP from 6 random states: IR 147 = %s; with its last byte forced to 0x5a: %04x" % (
        ", ".join("%04x" % x for x in sorted(last)), r.w.bank("ir")[147]))

    # the measuring task never returns: stub what it calls and stop it after some passes
    d.restore()
    d.hook(*MEASURE)
    for name, bits in (("neither", 0), ("grid", 4), ("generator", 0x400), ("both", 0x404)):
        d.restore()
        r.set({0x12c1c: 0x7f, 0x11dc9: bits, 0x11718: 0, 0x11719: 0, 0x11880: 2400, 0x11895: 6000, 0x11884: 2391, 0x11896: 5991})
        try:
            d.call(0x8e5fd, limit=20000)
        except DspError:
            pass
        print("signal present: %s: IR 12, 15 words = %d, %d; IR 121, 122 words = %d, %d" % (
            (name,) + tuple(d.r(a) for a in (0x11880, 0x11895, 0x11884, 0x11896))))


GROUPS = {"grid": grid, "reactive": reactive, "active": active, "switches": switches, "readings": readings, "offgrid": offgrid,
          "response": response, "enables": enables, "peak": peak, "status": status}


def main(names):
    if any(n not in GROUPS for n in names):
        sys.exit(__doc__)
    if len(names) == 1:
        rig = Rig()
        try:
            GROUPS[names[0]](rig)
        finally:
            rig.d.close()
        return
    names = names or list(GROUPS)
    bad = 0
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as p:
        for n, x in zip(names, p.map(lambda n: subprocess.run([sys.executable, __file__, n], capture_output=True, text=True), names)):
            print("== %s\n%s%s" % (n, x.stdout, x.stderr if x.returncode else ""), flush=True)
            bad |= x.returncode != 0
    sys.exit(bad)


if __name__ == "__main__":
    main(sys.argv[1:])
