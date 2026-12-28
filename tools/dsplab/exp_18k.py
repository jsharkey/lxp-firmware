"""18kPV: settings written over Modbus in the factory App, its frames into the DSP's parser, then one DSP control routine alone with sensors set
by hand. No scheduler. App 0x1B with DSP 0x1C, or App 0x2A with DSP 0x2B (or 0x26 with DSP_2B=.../lux1348...).
    python3 exp_18k.py 1|2 [test ...]
Addresses are DSP 0x2B's; wmap.py carries them to the other image. Every test prints its controls ("control")."""
import sys, os
from rig18k import *
from wmap import Map
W = int(sys.argv[1]); which = sys.argv[2:]
IMG = "lux0952" if W == 1 else os.path.basename(os.environ["DSP_2B"])[:7]
ALL = [0x88f6a, 0x896c9, 0x894ad, 0x82d3c, 0x91564, 0x8c594, 0x8af1f, 0x8aad9, 0x8a206, 0x8a392, 0x8c2c3, 0x8d1a1, 0x8cb08, 0x8c963, 0x8805d, 0x89990, 0x9c65d, 0x9a9d9, 0x8b139, 0x8ba77, 0x8b276, 0x9fec7, 0x8e423, 0x8c0e0, 0x8d780, 0x9206c, 0x91c22, 0x90e55, 0x8ce36, 0x8cfdc]
m = Map("lux1453", IMG) if IMG != "lux1453" else None
if m:
    for a in ALL: m.fn(a)
A = (lambda a: a) if not m else (lambda a: m.fn(a))
w = (lambda a: a) if not m else m.word
r = Rig(W); d = r.d
def calls(fn, n, cond, **kw):
    for i in range(1, n + 1):
        d.call(A(fn), **kw)
        if cond(): return i
    return None
Z = 10 if W == 2 else 1  # App 0x25 and later: HR 115 and 134 in 0.001 Hz
def boot(regs, gen=False, freq=5000, us=False, gt=None):
    """us, gt: the US flag (HR 1 bit 3) and the grid type (HR 0 bits 0-4), set in the DSP's words. The App couples both to other settings."""
    regs = [(a, v * Z if a in (115, 134) else v) for a, v in regs]
    r.load(regs, gen); d.w(w(0x11895), freq); d.w(w(0x11880), 2300)
    d.w(w(0x12b01), d.r(w(0x12b01)) & ~8 | (8 if us else 0))
    if gt is not None: d.w(w(0x12b00), d.r(w(0x12b00)) & ~0x1f | gt)
def trip():
    """Grid voltage and frequency trips: HR 29-32, 42-45 (level, time), HR 179 b5 (unit of the time)."""
    b = r.hr(179) & ~0x20
    base = [(37, 1500), (38, 2900), (33, 1600), (34, 2800), (29, 1840), (30, 2640), (50, 4500), (51, 5450), (46, 4600), (47, 5350), (42, 4750), (43, 5150),
            (31, 20), (32, 40), (44, 20), (45, 40), (179, b)]
    fault = lambda: d.r(w(0x11a56)) & 0x1c00 or d.r(w(0x107f1)) & 7
    def run(regs, fn, val, freq):
        boot(regs, freq=freq); d.w(w(0x11a56), 1); d.w(w(0x107e4), 0x10)
        return calls(fn, 450, fault, al=val)
    for lab, chg in (("base", []), ("HR31/32 = 40/80, 44/45 = 40/80", [(31, 40), (32, 80), (44, 40), (45, 80)]), ("HR179 b5 on", [(179, b | 0x20)]), ("HR29 = 1800, 30 = 2645, 42 = 4700, 43 = 5190 (none expected)", [(29, 1800), (30, 2645), (42, 4700), (43, 5190)])):
        R = base + chg
        print("trip", lab, "| calls to trip: 182.0 V", run(R, 0x88f6a, 1820, 5000), "264.2 V", run(R, 0x88f6a, 2642, 5000), "47.20 Hz", run(R, 0x896c9, 4720, 4720), "51.80 Hz", run(R, 0x896c9, 5180, 5180),
              "| control 230.0 V, 50.00 Hz", run(R, 0x88f6a, 2300, 5000), run(R, 0x896c9, 5000, 5000), flush=True)
def connect():
    """HR 23 and 24: start value of the connect counter, in half seconds; the 500 ms task counts it down."""
    for hr23, hr24 in ((30, 60), (100, 200)):
        out = []
        for lost in (0, 1):
            boot([(23, hr23), (24, hr24)]); d.w(w(0x11a56), 0); d.w(w(0x107f4), lost); d.call(A(0x89990)); out.append(d.r(w(0x11a23)))
        print("connect HR23 =", hr23, "HR24 =", hr24, "| counter first / after a grid fault:", out, flush=True)

F = lambda a: round(f32(d.rl(w(a))), 1)
def curves():
    """Power limits by voltage and frequency: volt-watt HR 181-184 with HR 179 b4, over-frequency HR 115, 124, 136 with HR 21 b1, under-frequency HR 134, 193, delay HR 97."""
    b179 = r.hr(179); on = b179 | 16; b21 = r.hr(21)
    def vw(us, regs, v, n=40, hr57=()):
        boot(regs, us=us); d.w(w(0x107e4), 0x10 | 4); d.wl(w(0x1196e), fl(1e9))
        if not us: d.w(w(0x12b00), 2)
        for _ in range(n): acc = d.call(A(0x8af1f), al=v)
        return round(f32(d.reg('R0H')) / s32(d.rl(w(0x12b88))) * 100, 1)
    v = [2500, 2560, 2600, 2640, 2680]
    print("volt-watt, US flag, HR181/182/184 = 254.4 / 264.0 / 20 % | % of rated at", v, [vw(1, [(179, on), (181, 2544), (182, 2640), (184, 20), (183, 1)], x) for x in v], flush=True)
    print("   HR184 = 60:", [vw(1, [(179, on), (181, 2544), (182, 2640), (184, 60), (183, 1)], x) for x in v], "HR181 = 2592:", [vw(1, [(179, on), (181, 2592), (182, 2640), (184, 20), (183, 1)], x) for x in v], flush=True)
    print("   delay HR183 = 1 / 1000: % after 5 calls at 264.0 V:", [vw(1, [(179, on), (181, 2544), (182, 2640), (184, 20), (183, x)], 2640, 5) for x in (1, 1000)], flush=True)
    print("   control HR179 b4 off:", [vw(1, [(179, on & ~16)], x) for x in v], flush=True)
    print("volt-watt, grid type 2, no US flag, HR57/58 = 252 / 260 V:", [vw(0, [(179, on), (181, 2544), (182, 2640), (184, 20)], x) for x in v], "HR184 = 60:", [vw(0, [(179, on), (184, 60)], x) for x in v], "HR58 = 270 V:", [vw(0, [(179, on), (58, 2700)], x) for x in v], flush=True)
    def fw(regs, f, us=1, n=60):
        boot(regs, freq=f, us=us); d.w(w(0x107e4), 4); d.wl(w(0x119a8), int(s32(d.rl(w(0x12b88))) * .8)); d.w(w(0x11dc9), 0x4000)
        if not us: d.w(w(0x12b00), 2)
        for _ in range(n): d.call(A(0x8aad9), al=f)
        return round(f32(d.reg('R0H')) / 10)
    fs = [5000, 5030, 5050, 5100, 5150]
    for lab, R in (("rated " + str(s32(d.rl(w(0x12b88))) / 10) + " W, HR115 = 50.25, HR136 = 40", [(115, 5025), (136, 40)]), ("HR136 = 80", [(115, 5025), (136, 80)]), ("HR115 = 50.60", [(115, 5060), (136, 40)]), ("HR97 = 1000", [(115, 5025), (136, 40), (97, 1000)])):
        print("freq-watt, US flag, unit at 80 % of rated:", lab, "| W allowed at", fs, [fw([(21, b21 | 2)] + R, x) for x in fs], flush=True)
    print("   control HR21 b1 off:", [fw([(21, b21 & ~2), (115, 5025), (136, 40)], x) for x in fs], flush=True)
    for lab, R in (("HR115/124 = 50.25/52.00", [(115, 5025), (124, 5200)]), ("HR124 = 51.50", [(115, 5025), (124, 5150)]), ("HR115 = 50.60", [(115, 5060), (124, 5200)])):
        print("freq-watt, grid type 2, unit at 80 % of rated:", lab, [fw([(21, b21 | 2)] + R, x, 0) for x in fs], flush=True)
    for lab, R in (("HR134 = 49.80, HR193 = 40", [(134, 4980), (193, 40)]), ("HR193 = 80", [(134, 4980), (193, 80)])):
        print("under-frequency, US flag, unit at 80 % of rated:", lab, "| 50.00 49.80 49.60 49.40:", [fw([(21, b21 | 2)] + R, x) for x in (5000, 4980, 4960, 4940)], flush=True)
def s32(v): return v - (1 << 32) if v >> 31 else v
def reactive():
    """Reactive power by voltage: HR 54-58, 121, delay HR 96, reference HR 185-186."""
    def q(us, regs, v, n=20):
        boot(regs, us=us); d.w(w(0x107e4), 0x10 | 4)
        d.wl(w(0x1176a), fl(2300.0)); d.w(w(0x11686), 0)
        if us: d.call(A(0x8a392), al=2300); d.call(A(0x8a392), al=2300)
        for _ in range(n): d.call(A(0x8a392 if us else 0x8a206), al=v)
        return round(s32(d.rl(w(0x1176c if us else 0x11766))) / 10)
    vs = [1900, 2000, 2100, 2300, 2500, 2560, 2650]
    B = [(56, 1920), (55, 2070), (57, 2520), (58, 2600)]
    for lab, R in (("HR54 = 30, HR96 = 0", B + [(54, 30), (96, 0)]), ("HR54 = 60", B + [(54, 60), (96, 0)]), ("HR54 = 60, HR121 = 20", B + [(54, 60), (121, 20), (96, 0)]), ("HR57 = 240 V", [(56, 1920), (55, 2070), (57, 2400), (58, 2600), (54, 30), (96, 0)]), ("HR96 = 100 (control: no output in 20 calls)", B + [(54, 30), (96, 100)])):
        print("Q(V) curve 8a206:", lab, "| var at", vs, [q(0, R, x) for x in vs], flush=True)
    for lab, R in (("HR54 = 30", [(54, 30)]), ("HR54 = 60", [(54, 60)]), ("HR54 = 60, HR121 = 20", [(54, 60), (121, 20)]), ("HR55-58 moved", B[:2] + [(57, 2400), (58, 2500), (54, 30)])):
        print("Q(V) US flag 8a392, 20 calls after a step from 230.0 V:", lab, [q(1, R + [(186, 100)], x) for x in vs], flush=True)
def limits():
    """Output and charge power limits: HR 60, HR 65, HR 103/21 b15 and the ramp of HR 63 with HR 21 b6."""
    b21 = r.hr(21)
    def lim(regs, n=1, gt=0, us=0):
        boot(regs, us=us); d.w(w(0x12b00), gt); d.w(w(0x107e4), 0x10 | 4); d.w(w(0x11a58), 0x20)
        for x in (0x11980, 0x1197c, 0x1197a, 0x11982, 0x11984, 0x1197e, 0x1196c): d.wl(w(x), fl(1e6))
        for x in (0x11986,): d.wl(w(x), 0)
        d.w(w(0x11880), 2300)
        out = []
        for _ in range(n): d.call(A(0x8ba77)); out.append(F(0x1196e))
        return out
    print("HR60 = 100 / 50 / 10 / 0 -> W (word 1196e), and the final limit 11976:", [(round(lim([(60, x)])[0] / 10), round(F(0x11976) / 10)) for x in (100, 50, 10, 0)], flush=True)
    def fall(h63, soft, gt):
        boot([(60, 0), (21, b21 | 64 if soft else b21 & ~64), (63, h63)], gt=gt); d.w(w(0x107e4), 0x14); d.w(w(0x11a58), 0x20)
        d.wl(w(0x1196e), fl(50000.0)); o = []
        for _ in range(100): d.call(A(0x8ba77)); o.append(F(0x1196e) / 10)
        return [round(o[i], 1) for i in (0, 1, 99)]
    for h, so, gt in ((1000, 1, 2), (2000, 1, 2), (1000, 0, 2), (1000, 1, 0)): print("HR60 goes from 100 to 0: HR63 =", h, "HR21 b6", so, "grid type", gt, "| 1196e W after 1, 2, 100 calls:", fall(h, so, gt), flush=True)
    def rise(h63, soft, freq):
        boot([(63, h63), (21, b21 | 64 if soft else b21 & ~64)], gt=0, freq=freq); d.w(w(0x107e4), 0x14); d.w(w(0x11a58), 0x20); d.w(w(0x11a57), 4 if soft else 0); d.wl(w(0x1196c), 0); d.w(w(0x127dd), 9); o = []
        for _ in range(100): d.call(A(0x8ba77)); o.append(F(0x1196c) / 10)
        return [round(o[i], 2) for i in (0, 1, 99)]
    for h, so, f in ((1000, 1, 5000), (2000, 1, 5000), (1000, 1, 6000), (1000, 0, 5000)): print("connect ramp: HR63 =", h, "HR21 b6", so, "freq", f, "| 1196c W after 1, 2, 100 calls:", rise(h, so, f), "rated W", s32(d.rl(w(0x12b86))) / 10, flush=True)
    def ch(h63, on, n=50):
        boot([(63, h63), (21, b21 | 64 if on else b21 & ~64)], gt=0); d.w(w(0x107e4), 0x20); d.w(w(0x11a58), 0); d.wl(w(0x1198a), 0); d.w(w(0x127e0), 20); d.w(w(0x127e1), 20); a = []
        for _ in range(n): d.call(A(0x8c594)); a.append(F(0x1198a) / 10)
        return [round(a[i], 1) for i in (0, 1, n - 1)]
    for h, on in ((1000, 1), (2000, 1), (1000, 0)): print("charge ramp: HR63 =", h, "HR21 b6", on, "| 1198a W after 1, 2, 50 calls:", ch(h, on), flush=True)
def pvlimit():
    """HR 260: PV overvoltage flag. The entry is past three register saves whose page the caller sets."""
    PV = 0x82d42 if W == 2 and not m else A(0x82d3c) + 6
    for v in (550, 580, 594, None):
        try: boot([(260, v)] if v else [])
        except (ValueError, RuntimeError) as e: print("HR260", v, "refused by the App"); continue
        on = off = None
        for raw in range(6100, 6900):
            d.w(w(0x11bc7), raw); d.w(w(0x11b8b), 0); d.w(w(0x11b8c), 0); d.w(w(0x11dc9), 0); d.call(PV)
            if d.r(w(0x11dc9)) & 0x20: on = raw; break
        for raw in range(on or 6900, 6000, -1):
            d.w(w(0x11bc7), raw); d.w(w(0x11b8b), 0); d.w(w(0x11b8c), 0); d.w(w(0x11dc9), 0x20); d.wl(w(0x11b1c), 75001); d.call(PV)
            if not d.r(w(0x11dc9)) & 0x20: off = raw; break
        print("HR260 =", v, "| flag at", on and round(on * 360 / 4096, 1), "V, can clear from", off and round(off * 360 / 4096, 1), "V", flush=True)
def breaker():
    """HR 252: current limit by breaker rating (US flag). Currents in the words 1207f-12081."""
    def b(hr, amps, n=2500, us=1, freq=5000):
        boot([(252, hr)], freq=freq, us=us); d.w(w(0x12cc0), 1); d.w(w(0x11ec7), 0); d.w(w(0x11a59), 0); d.w(w(0x12b07), 0x100); d.w(w(0x11a56), 0 if freq < 5500 else 2)
        d.wl(w(0x11984), d.rl(w(0x11984))); d.wl(w(0x119de), 150000)
        for x in (0x1207f, 0x12080, 0x12081): d.w(w(x), amps)
        on = calls(0x8e60e, n, lambda: d.r(w(0x11f08)) & 4)
        for x in (0x1207f, 0x12080, 0x12081): d.w(w(x), 0)
        off = on and calls(0x8e60e, n, lambda: not d.r(w(0x11f08)) & 4)
        return on, off
    for hr, a in ((100, 79), (100, 80), (100, 81), (200, 159), (200, 161)): print("HR252 =", hr, "current word", a, "| calls to limit / to release:", b(hr, a), flush=True)
    boot([(252, 100)], us=True); d.w(w(0x12b07), 0); d.w(w(0x12b0a), 0); d.w(w(0x12b66), 0); d.w(w(0x11ec4), 1); d.w(w(0x11885), 1000); d.wl(w(0x119a8), 50000); d.wl(w(0x11984), fl(50000.0)); d.call(A(0x8e60e)); print("phase current word 11885 = 1000 (0.1 A) goes in as", d.r(w(0x11a4a)), "(1 A)")
    print("60 Hz:", b(100, 90, freq=6000), "| control without the US flag:", b(100, 90, us=0), flush=True)
def reduced():
    """HR 261: the 500 ms task a1923 counts it. Event wait stubbed; both HR 261's minutes and the HR 23 counter run in the same loop."""
    d.hook(0xa1cfe)
    for hr in (1, 2):
        boot([(261, hr)]); d.w(w(0x12b1d), 3); d.w(w(0x107e4), 0x10); d.w(w(0x127ca), 0x10); d.w(0x11a23, 5000); n = 0
        while d.r(0x12b1d) == 3 and n < 200:
            try: d.call(0xa1923, limit=2000)
            except DspError: pass
            n += 1
        print("HR261 =", hr, "| connect counter went down by", 5000 - d.r(0x11a23), "loops until the mode word went from 3 to", d.r(0x12b1d), flush=True)
def ramp336():
    """HR 336: rise of the discharge limit 1277c per call of 91564, HR 21 b6 on or off."""
    b21 = r.hr(21)
    for h, on, f in ((1000, 1, 5000), (500, 1, 5000), (100, 1, 5000), (1000, 1, 6000), (1000, 0, 5000)):
        boot([(336, h), (21, b21 | 64 if on else b21 & ~64)], freq=f); d.w(0x107e4, 0x10); d.w(0x12685, 2); d.wl(0x12798, 20000); d.wl(0x126bc, fl(20000.0)); d.w(0x127aa, 520); d.w(0x127af, 5200); d.wl(0x1277e, fl(1e9)); d.wl(0x12784, fl(1e9))
        o = []
        for _ in range(60): d.call(0x91564); o.append(round(f32(d.rl(0x1277c)) / 10, 1))
        rated = s32(d.rl(0x12b8e)) / 10
        print("HR336 =", h, "HR21 b6", on, "freq", f / 100, "| W after 1, 2, 3 calls", o[:3], "rated", rated, "calls to full:", next((i + 1 for i, x in enumerate(o) if x >= rated), None), flush=True)

def neutral():
    """IR 60-61 b23: HR 242 (limit, 0.1 V) and HR 21 b5 (switch). DSP 0x1C / 0x2B."""
    b = r.hr(21); hi = lambda: d.r(w(0x107ef)) & 0x80
    def run(regs, v): boot(regs); d.w(w(0x11a58), 0); return calls(0x8d780, 150, hi, al=v)
    for x in (300, 100): print("HR242 =", x, "| calls to set at limit - 0.1, limit, limit + 0.1 V:", [run([(21, b | 32), (242, x)], x + i) for i in (-1, 0, 1)], end=" ")
    boot([(21, b | 32), (242, 300)]); d.w(w(0x11a58), 0); calls(0x8d780, 150, hi, al=400)
    print("| set, then at 27.1 V / 27.0 V clears after", calls(0x8d780, 150, lambda: not hi(), al=271), calls(0x8d780, 150, lambda: not hi(), al=270), "| control HR21 b5 off, 40 V:", run([(21, b & ~32), (242, 300)], 400), flush=True)
def pvbus():
    """IR 60-61 b26 (9206c) and b21 (90e55): PV voltage against bus voltage and against HR 22 and the limit."""
    e = lambda b: (lambda: d.r(w(0x107ef)) & b)
    def run(pv, bus, bus2, h22=1400):
        boot([(22, h22)]); [d.wl(w(a), fl(pv)) for a in (0x12700, 0x12702, 0x12704)]; d.w(w(0x127ab), bus); d.w(w(0x127aa), bus2)
        return calls(0x9206c, 150, e(0x400))
    print("b26: PV 3000, bus 2490 / 2510 (0.1 V) | calls:", [run(3000.0, x, x) for x in (2490, 2510)], "| PV 0, IR39 word 900 / 1100, bus 0:", [run(0.0, 0, x) for x in (900, 1100)], "| HR22 = 200 V, PV 170 / 180 V, bus 100:", [run(x, 1000, 0, 2000) for x in (1700.0, 1800.0)], flush=True)
def overload():
    """IR 62-63 b28 on the off-grid output, by power in % of the rated power and by output voltage in % of HR 90."""
    def run(pct, volt=2300, n=2200, step=1):
        boot([]); d.w(w(0x107e4), 0x40); d.w(w(0x11898), volt); d.w(w(0x11a27), 2300); rated = s32(d.rl(w(0x12b88)))
        d.wl(w(0x119ba), int(rated * pct / 100 * 1024 / 922) + 2); d.wl(w(0x1279c), 0); d.w(w(0x119e6), 0); d.w(w(0x127a9), 0)
        for a in range(0x1268c, 0x126a0): d.w(w(a), 0)
        c = {}
        for i in range(120): d.call(A(0x91c22))
        return {k: d.r(w(a)) for k, a in (("25", 0x1268c), ("50", 0x1268d), ("3000", 0x1268e), ("18000", 0x1268f), ("36000", 0x12690))}, bool(d.r(w(0x107f3)) & 0x1000)
    for p in (105, 115, 130, 140, 160, 205): print("load %d %% | counters after 120 calls (limit: count), W028:" % p, run(p), flush=True)
def gridboss():
    """IR 60-61 b30 and IR 62-63 b30 with a GridBOSS (989a9)."""
    def st(diff, breaker=0x400):
        boot([]); d.w(0x11ec7, 0x100); d.w(0x11ec5, 0x0); d.w(0x11fbc, breaker); d.w(0x11fbe, 0); d.w(0x12cde, 0); d.w(0x12cdf, 0); d.w(0x11880, 2400 - diff); d.w(0x1220e, 2400); d.w(0x12cdd, 0); d.w(0x11fbd, 0); d.hook(0x98991)
    for diff in (900, 1100):
        st(diff); print("grid input", diff / 10, "V lower than at the GridBOSS | calls to E030", [calls(0x989a9, 400, lambda: d.r(0x107ef) & 0x4000)], end=' ')
        if diff == 1100: d.w(0x11880, 2400 - 251); x = calls(0x989a9, 700, lambda: not d.r(0x107ef) & 0x4000); d.w(0x11880, 2400 - 249); print('| clears at 25.1 / 24.9 V after:', x, calls(0x989a9, 700, lambda: not d.r(0x107ef) & 0x4000), end=' ')
        print(flush=True)
    st(0); print("not taken by the GridBOSS: calls to W030:", calls(0x989a9, 1400, lambda: d.r(0x107f3) & 0x4000), end=" "); st(0); d.w(0x11ec5, 8); print("with a state bit set:", calls(0x989a9, 1400, lambda: d.r(0x107f3) & 0x4000), flush=True)
if __name__ == "__main__":
    for t in which or [k for k, v in list(globals().items()) if callable(v) and getattr(v, "__doc__", None) and v.__module__ == "__main__" and k not in ("Rig", "boot", "calls")]:
        try: globals()[t]()
        except (AssertionError, KeyError, DspError, ValueError, RuntimeError) as e: print(t, "failed:", repr(e), flush=True)
    d.close()
