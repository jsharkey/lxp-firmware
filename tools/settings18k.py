#!/usr/bin/env python3
"""18kPV: what the settings of docs/70 do, run on the factory ARM and DSP images.

  arm    battery temperature limits (HR 106-109), half-hour marks (HR 126-131), forced-discharge stop voltage (HR 202)
         and the peak-shaving windows (HR 206-212, 218, 219, 232). Needs only the ARM image (tools/write6k.py --18kpv).
  dsp    (or one of curve, lock, delay, freq) reactive curves (HR 54-58, 92-96) and the frequency-derating delay (HR 97). The ARM builds its settings frames,
         the DSP's own parser reads them, then one DSP routine is called. Also needs tools/dsp_emu.py with
         FAAB-xx1C_Para075_20240619 as DSP_PROJECT.

Holding registers are written through the factory Modbus handler. Readings, clock and state are seeded in RAM, and each
routine is called on its own, so the order and rate of the calls is the test's, not the unit's.
"""
import os
import struct
import subprocess
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from write6k import Writer18k
from dsppush18k import FILL, BUF, BLOCK_ID, NBLOCKS

TEMP, CURVE, ACCHG, CHGFIRST, DISCHG, PEAK = 0x08012bfc, 0x0800fc70, 0x0800fe50, 0x0800f908, 0x0800f444, 0x08010780
MIN, HOUR, SOC, VBAT = 0x20009685, 0x20009686, 0x20009b04, 0x200099de
FLAGS, WHY, PERMIT, RAWT = 0x200098dc, 0x200098d4, 0x200098c4, 0x20009818


class Arm:
    def __init__(self):
        self.w = Writer18k()
        self.s = self.w.sim
        self.s0 = self.w.snap

    def load(self, regs=()):
        self.w.snap = self.s0
        for r, v in regs:
            x = self.w.write(r, v)
            if x["exception"] is not None or x["error"]:
                raise RuntimeError("HR %d = %d refused" % (r, v))
            self.w.snap = self.s.snapshot()
        self.s.restore(self.w.snap)
        self.b(WHY, self.b(WHY) & 0x5f)          # boot marks the SOC (bit 5) and the voltage (bit 7) as unusable

    def hr(self, reg):
        self.s.restore(self.w.snap)
        return self.w.read(reg)

    def b(self, a, v=None):
        return self.s.rbytes(a, 1)[0] if v is None else self.s.uc.mem_write(a, bytes([v]))

    def h(self, a, v=None):
        return struct.unpack("<h", self.s.rbytes(a, 2))[0] if v is None else self.s.uc.mem_write(a, struct.pack("<h", v))

    def run(self, fn, n=1):
        for _ in range(n):
            self.s.call(fn, ())

    def clock(self, t):
        self.b(HOUR, t // 60)
        self.b(MIN, t % 60)

    def blocks(self):
        out = []
        for i in range(NBLOCKS):
            self.s.uc.mem_write(BUF, b"\0" * 64)
            self.b(BLOCK_ID, i)
            self.s.call(FILL, (4,))
            out.append(bytes(self.s.uc.mem_read(BUF, 64)))
        return out


def arm_group():
    a = Arm()
    lit = struct.unpack("<I", a.s.rbytes(0x080136cc, 4))[0]        # where TEMP leaves the temperature, 0.1 C

    def temps(regs):
        """Permits (bit 0 charge, bit 1 discharge) after 120 passes at each temperature, coldest first, from both off."""
        a.load(regs)
        a.b(PERMIT, 0)
        base, out = a.s.snapshot(), []
        for raw in range(2500, 100, -20):
            a.s.restore(base)
            a.s.uc.mem_write(RAWT, struct.pack("<i", raw << 7))
            a.run(TEMP, 120)
            out.append((a.h(lit) / 10, a.b(PERMIT) & 3))
        edge = [out[0]] + [y for x, y in zip(out, out[1:]) if x[1] != y[1]]
        return "  ".join("%.1f C: %d" % e for e in edge)

    print("HR 106-109, limits 0 / 40 C discharge and 10 / 30 C charge")
    lim = [(106, 0), (107, 400), (108, 100), (109, 300)]
    for name, regs in (("lead-acid, rule 2", [(0, 0x01c2)]), ("lead-acid, rule 3", [(0, 0x01c3)]), ("lead-acid, rule 0", [(0, 0x01c0)]),
                       ("lithium, rule 2", [(0, 0x02c2)]), ("lead-acid, rule 2, HR 1 bit 3 set", [(0, 0x01c2), (1, 8)])):
        print("  %-36s %s" % (name, temps(regs + lim)))

    print("HR 126 = one mark for 00:30-01:00, clock 00:45: AC charge, charge first, forced discharge flags")
    on = a.hr(21) | 1 << 7 | 1 << 10 | 1 << 11
    off = on & ~(1 << 7 | 1 << 10 | 1 << 11)
    for sw, name in ((on, "HR 21 bits 7, 10, 11 on"), (off, "the three bits off")):
        for m in range(4):
            row = []
            for t in (15, 45, 75):
                r = []
                for fn, bit in ((ACCHG, 1), (CHGFIRST, 2), (DISCHG, 4)):
                    a.load([(21, sw), (120, 0), (126, m << 2)] + [(r, 0) for r in range(76, 82)])
                    a.b(FLAGS, 0)
                    a.b(SOC, 50)
                    a.h(VBAT, 520)
                    a.clock(t)
                    a.run(CURVE)
                    a.run(fn)
                    r.append(int(bool(a.b(FLAGS) & bit)))
                row.append("%02d:%02d %s" % (t // 60, t % 60, r))
            print("  %-26s mark %d  %s" % (name, m, "  ".join(row)))

    print("HR 202 = 48.0 V, forced discharge by voltage (HR 179 bit 10), inside the window")
    b179 = a.hr(179)
    for b10 in (1, 0):
        a.load([(179, b179 | 1 << 10 if b10 else b179 & ~(1 << 10)), (21, on), (202, 480), (83, 20), (84, 0), (85, 0x3b17)])
        a.clock(720)
        a.b(SOC, 50)
        row = []
        for v in (520, 481, 480, 479, 490, 499, 500, 520):
            a.h(VBAT, v)
            a.b(FLAGS, a.b(FLAGS) & 4)
            a.run(DISCHG, 15100 if not a.b(FLAGS) & 4 and row else 2)
            row.append("%.1f:%d" % (v / 10, bool(a.b(FLAGS) & 4)))
        print("  bit 10 = %d  %s" % (b10, "  ".join(row)))

    print("Peak shaving: windows 08:00-12:00 and 18:00-20:00, limits 5.0 and 7.0 kW, start SOC 50 and 60")
    pk = [(179, (b179 | 1 << 7) & ~(1 << 10)), (209, 8), (210, 12), (211, 18), (212, 20), (206, 50), (232, 70), (207, 50), (218, 60)]
    for soc in (45, 55, 80):
        row = []
        for t in (479, 480, 719, 720, 1100, 1200):
            a.load(pk)
            a.clock(t)
            a.b(SOC, soc)
            a.b(FLAGS, 0)
            a.run(PEAK, 2)
            row.append("%02d:%02d in=%d active=%d limit=%.1f" % (t // 60, t % 60, a.b(WHY) >> 3 & 1, a.b(FLAGS) >> 4 & 1, a.b(0x20009b40) / 10))
        print("  SOC %d  %s" % (soc, "  ".join(row)))
    a.load(pk + [(21, on), (120, 0), (126, 0x5555)])
    a.clock(5)
    a.b(SOC, 50)
    a.run(CURVE)
    for act in (0, 0x10):
        a.b(FLAGS, act)
        a.run(ACCHG)
        print("  AC charge asked for by a mark, peak shaving active = %d: AC charge flag %d" % (act >> 4, a.b(FLAGS) & 1))


# ---------------------------------------------------------------- DSP, FAAB-xx1C_Para075_20240619, word addresses
RXBUF, PARSE = 0x11940, 0x966c1
STATE, RULE, MODEL, LOADPCT, VGRID, FREQ, PNOW = 0x10428, 0x116c0, 0x116c1, 0x10b93, 0x10a40, 0x10a53, 0x10b94
RATED, RATEDP, QOUT, QFILT, PLIM = 0x11740, 0x1173e, 0x10bb6, 0x10964, 0x10974
PARTS = ("curve", "lock", "delay", "freq")
KW12 = 120000                                                      # 12.0 kW in 0.1 W


def dsp_group(part):
    from dsp_emu import DspSim
    a, d = Arm(), DspSim()
    d.snapshot()

    def load(regs, us):
        """The settings frames for these registers, through the DSP's parser. us: HR 1 bit 3."""
        a.load([(1, 8 if us else 0)] + list(regs))
        f = a.blocks()
        d.restore()
        for b in f + f:
            d.w(RXBUF, *b)
            d.call(PARSE, al=4)
        for x in (RATED, RATEDP, 0x11742):
            d.wl(x, KW12)

    def f32(x):
        return struct.unpack("<f", struct.pack("<I", d.rl(x)))[0]

    def s32(v):
        return v - (1 << 32) if v >> 31 else v

    rule = lambda n: (0, 0x02c0 | n)

    volts = (1900, 2000, 2050, 2300, 2450, 2550, 2650)
    if part == "curve":
        print("Q(V), HR 59 = 6, Q in % of rating at " + ", ".join("%.1f" % (v / 10) for v in volts) + " V")
        for regs in ([], [(54, 40)], [(121, 10)], [(55, 2100), (56, 2000), (57, 2400), (58, 2500)]):
            out = []
            for v in volts:
                load(regs, True)
                d.w(STATE, 4)
                for _ in range(24):
                    q = d.call(0x89c11, al=v)
                out.append("%6.1f" % (s32(q) * 100 / KW12))
            print("  %-55s %s" % (regs or "defaults", " ".join(out)))

    def step(load_pct, volt, n=1, state=4):
        d.w(STATE, state)
        d.w(0x11555, 9)                                            # the state has run long enough
        d.w(LOADPCT, load_pct)
        d.wl(PNOW, KW12 * max(load_pct, 0) // 100)
        d.w(VGRID, volt)
        d.w(FREQ, 6000)
        for _ in range(n):
            d.call(0x89fd5)
        return s32(d.rl(QOUT)) * 100 / KW12

    if part == "lock":
        print("HR 92 / 93, HR 59 = 2: Q % at 80 % load; the grid voltage walks up and down")
        for name, regs, us in (("rule 8, HR 1 bit 3 clear", [rule(8)], False), ("rule 2, HR 1 bit 3 clear", [rule(2)], False),
                               ("rule 0, HR 1 bit 3 set", [rule(0), (54, 20), (187, 30), (189, 20), (190, 50), (191, 80)], True)):
            load(regs + [(59, 2), (92, 2415), (93, 2300)], us)
            print("  %-26s %s" % (name, "  ".join("%.1f V: %.1f" % (v / 10, step(80, v, 3)) for v in (2300, 2410, 2420, 2350, 2305, 2295, 2350))))

        print("HR 94 / 95 = 20 / 5 %, HR 59 = 6 at 265.0 V: Q % after 300 calls at each load")
        for name, regs, us in (("rule 8, HR 1 bit 3 clear", [rule(8)], False), ("rule 2, HR 1 bit 3 clear", [rule(2)], False),
                               ("rule 0, HR 1 bit 3 set", [rule(0)], True)):
            load(regs + [(59, 6), (94, 20), (95, 5), (96, 0)], us)
            print("  %-26s %s" % (name, "  ".join("%d %%: %.1f" % (p, step(p, 2650, 300)) for p in (10, 19, 25, 10, 6, 3))))

    if part == "delay":
        print("HR 96, HR 59 = 6 at 265.0 V, 60 Hz: calls until the command reaches 63 % of its final value")
        for name, regs, us in (("HR 1 bit 3 clear", [rule(2)], False), ("HR 1 bit 3 set", [rule(0)], True)):
            out = []
            for hr96 in (0, 1, 2, 5):
                load(regs + [(59, 6), (96, hr96)], us)
                step(50, 2300, 20)
                step(50, 2650, 8)                                      # fill the eight-sample average
                goal = 0.632 * KW12 * 0.30
                n = 8
                while abs(f32(QFILT)) < goal and n < 900:
                    step(50, 2650)
                    n += 1
                out.append("HR 96 = %d: %d" % (hr96, n))
            print("  %-26s %s" % (name, "  ".join(out)))

    if part == "freq":
        print("HR 97, over-frequency derating with HR 1 bit 3 set: calls until 63 % of the way, 60.0 -> 60.6 Hz")
        for hr97 in (0, 5, 25, 50):
            load([rule(0), (124, 6400), (115, 6030), (136, 50), (97, hr97)], True)
            d.w(0x116c2, d.r(0x116c2) | 2)                             # HR 21 bit 1
            d.w(STATE, 4)
            d.wl(0x10b60, KW12)
            d.w(0x10be9, 0)
            for _ in range(3):
                d.call(0x8a4b7, al=6000)
            start, x = f32(0x10976), []
            for _ in range(120):
                d.call(0x8a4b7, al=6060)
                x.append(f32(0x10976))
            end = f32(PLIM)
            n = next((i + 1 for i, v in enumerate(x) if abs(v - start) >= 0.632 * abs(end - start)), None)
            print("  HR 97 = %-3d start %.0f %%, target %.0f %%, 63 %% after %s calls" % (hr97, start * 100 / KW12, end * 100 / KW12, n))
        print("HR 97 with HR 1 bit 3 clear: calls of 0x99abd until it lets the derating start")
        for hr97 in (0, 5, 50):
            load([rule(2), (97, hr97)], False)
            d.w(0x10be8, 0x400)
            d.w(0x10349, 0)
            d.w(0x10013, 0)
            d.w(0x11720, 0)
            d.hook(0x9bcfa)
            n = 0
            while not d.r(0x10349) & 0x4000 and n < 900:
                d.call(0x99abd)
                n += 1
            print("  HR 97 = %-3d %d" % (hr97, n))
    d.close()


if __name__ == "__main__":
    if "arm" in sys.argv[1:] or len(sys.argv) == 1:
        arm_group()
    for p in PARTS:
        if p in sys.argv[1:]:
            dsp_group(p)
    if "dsp" in sys.argv[1:]:                                      # one Ghidra per part
        parts = [subprocess.Popen([sys.executable, __file__, p], stdout=subprocess.PIPE, text=True) for p in PARTS]
        for q in parts:
            sys.stdout.write(q.communicate()[0])
        sys.exit(any(q.returncode for q in parts))
