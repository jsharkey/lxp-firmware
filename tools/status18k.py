#!/usr/bin/env python3
"""18kPV: what sets the status and reason words (IR 6, 13, 77 bit 1, 105, 148, 185), run on the factory images.

  arm IMAGE   App 0x1B flat image (tools/hex2bin.py). Feeds DSP frames to the receive task, or seeds one ARM routine's
              inputs, then reads the registers from the image's own IR serializer.
  dsp [N]     Which conditions held for every reason code in the high byte of IR 6, and for IR 13. Seeds the condition
              flags at random, N times per state (default 400), and runs the DSP's own state handlers. Needs
              tools/dsp_emu.py with FAAB-xx1C_Para075_20240619 as DSP_PROJECT.
  grid        The high byte of IR 148, one condition at a time. As dsp, but with FAAB-xx2B_Para075_20260928.

Each routine is called on its own, so the order and rate of the calls is the test's, not the unit's. RAM starts at 0.
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- App 0x1B
SER, RX, QUEUE, DELAY, READY, CRC = 0x0803c170, 0x080245cc, 0x080287a2, 0x0800cabc, 0x20009af2, 0x0801ab42
FAN, STUCK, ACC, IR6BITS, CUTOFF = 0x080136f8, 0x08013d1c, 0x08010a08, 0x080218f0, 0x0800d658
SETTINGS = {"HR 179 high": 0x200089b7, "HR 21 high": 0x200088fd, "HR 103": 0x20008994, "HR 110 low": 0x2000899e,
            "HR 220": 0x20008a34, "HR 221": 0x20008a35}
STATE, SOC, FLAG1, ACPOWER = 0x20009aff, 0x20009b04, 0x200098dc, 0x200098b8


class App:
    def __init__(self, path):
        from ir67_18k import Image
        self.im = Image(path, SER)
        self.uc = self.im.uc
        self.zero()

    def zero(self):
        self.uc.mem_write(0x20000000, bytes(0x40000))

    def w(self, a, v, n=1):
        self.uc.mem_write(a, (v & (1 << 8 * n) - 1).to_bytes(n, "little"))

    def r(self, a, n=1):
        return int.from_bytes(self.uc.mem_read(a, n), "little")

    def call(self, fn, *args, stop=None):
        from unicorn import UcError
        from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_SP
        from ir67_18k import RET, STACK
        self.uc.reg_write(UC_ARM_REG_SP, STACK)
        self.uc.reg_write(UC_ARM_REG_LR, RET | 1)
        for reg, v in zip((UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2), args):
            self.uc.reg_write(reg, v)
        try:
            self.uc.emu_start(fn | 1, RET, count=2_000_000)
        except UcError as e:
            raise RuntimeError("stopped in %#x: %s" % (fn, e)) from e
        return self.uc.reg_read(UC_ARM_REG_R0)

    def ir(self, *regs):
        from ir67_18k import BUF, SIZE
        self.uc.mem_write(BUF, bytes(SIZE))
        self.call(SER, 0, BUF, 0)
        v = [self.r(BUF + 2 * r, 2) for r in regs]
        return v[0] if len(v) == 1 else v

    def frame(self, state=0, fault=0, warn=0, rec=0, data=b""):
        """One DSP frame through the receive task, which never returns: stop at its delay call, once the queue is empty."""
        from unicorn import UC_HOOK_CODE
        from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1
        f = bytearray(40)
        f[0], f[1], f[8] = 0x44, state, rec
        f[4], f[5], f[0x25] = fault >> 24 & 0xff, fault >> 16 & 0xff, fault >> 8 & 0xff
        f[6], f[7], f[0x24] = warn >> 24 & 0xff, warn >> 16 & 0xff, warn >> 12 & 0xf
        f[9:9 + len(data)] = data
        self.uc.mem_write(0x2003F000, bytes(f))
        crc = self.call(CRC, 0x2003F000, 0x26) & 0xffff
        f[0x26], f[0x27] = crc >> 8, crc & 0xff
        todo = list(f)

        def queue(uc, _addr, _size, _user):
            if todo:
                uc.mem_write(uc.reg_read(UC_ARM_REG_R1), bytes([todo.pop(0)]))
                uc.reg_write(UC_ARM_REG_R0, 0)                  # a byte was waiting
            else:
                uc.reg_write(UC_ARM_REG_R0, 1)
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
        self.w(READY, 1)
        hooks = [self.uc.hook_add(UC_HOOK_CODE, queue, begin=QUEUE, end=QUEUE),
                 self.uc.hook_add(UC_HOOK_CODE, lambda uc, *_: uc.emu_stop(), begin=DELAY, end=DELAY)]
        self.call(RX)
        for h in hooks:
            self.uc.hook_del(h)
        self.call(IR6BITS)


def arm_group(path):
    a = App(path)
    show = lambda: "IR 0 = %#04x  IR 6 = %#06x  faults %#010x  warnings %#010x" % (
        lambda v: (v[0] & 0xff, v[1], v[2] | v[3] << 16, v[4] | v[5] << 16))(a.ir(0, 6, 60, 61, 62, 63))

    print("DSP frames with one fault or warning bit, state 1 (fault)")
    for name, kw in [("no bit", {})] + [("E%03d" % b, {"fault": 1 << b}) for b in range(8, 32)] + [
            ("W%03d" % b, {"warn": 1 << b}) for b in range(12, 32)] + [("E014 + E019", {"fault": 1 << 14 | 1 << 19}),
                                                                       ("E022 + E019", {"fault": 1 << 22 | 1 << 19})]:
        a.zero()
        a.frame(state=1, **kw)
        v = a.ir(6)
        if v or not name[1:].isdigit():
            print("  %-12s %s" % (name, show()))
    print("Record 5, bytes 8 and 9; record 6, bytes 15 and 16")
    for rec, n, v in ((5, 8, 0x2f), (5, 9, 1), (5, 9, 2), (5, 9, 4), (5, 9, 0xf8), (6, 15, 5), (6, 16, 2)):
        a.zero()
        d = bytearray(27)
        d[n - 1] = v
        a.frame(state=4, rec=rec, data=bytes(d))
        print("  record %d byte %2d = %#04x: IR 6 = %#06x, IR 13 = %#06x" % (rec, n, v, *a.ir(6, 13)))

    print("Discharge cut-off flag for IR 13 code 5: HR 105 = 20 %, HR 169 = 48.0 V, HR 125 = 10 %, HR 100 = 46.0 V")
    for name, b10, vals in (("SOC, HR 179 bit 10 off", 0, (30, 21, 20, 24, 25)), ("volts, HR 179 bit 10 on", 4, (500, 481, 480, 499, 500))):
        a.zero()
        for x, v, n in ((0x20008995, 20, 1), (0x20008a0c, 480, 2), (0x200089a8, 10, 1), (0x20008910, 460, 2), (0x200089b7, b10, 1)):
            a.w(x, v, n)
        row = []
        for v in vals:
            a.call(CUTOFF, *((50, v) if b10 else (v, 530)))
            row.append("%s: %d" % (v / 10 if b10 else v, a.r(0x200098dd) >> 1 & 1))
        print("  %-26s %s" % (name, "  ".join(row)))

    print("IR 77 bit 1: AC couple on (HR 179 bit 11), selling on (HR 21 bit 15), HR 103 = 100, HR 220/221 = 80/90 %")
    base = {"HR 179 high": 8, "HR 21 high": 0x80, "HR 103": 100, "HR 110 low": 0, "HR 220": 80, "HR 221": 90}
    for name, ch, st, soc, p in (("on grid", {}, 4, 50, 1351), ("on grid, 135.0 W", {}, 4, 50, 1350),
                                 ("on grid, HR 21 bit 15 off", {"HR 21 high": 0}, 4, 50, 5000),
                                 ("on grid, HR 103 = 0", {"HR 103": 0}, 4, 50, 5000),
                                 ("on grid, HR 110 bit 1 on", {"HR 110 low": 2}, 4, 50, 5000),
                                 ("on grid, HR 110 bit 2 on", {"HR 110 low": 4}, 4, 50, 5000),
                                 ("on grid, HR 179 bit 8 on", {"HR 179 high": 9}, 4, 50, 5000),
                                 ("on grid, HR 179 bit 11 off", {"HR 179 high": 0}, 4, 50, 5000),
                                 ("off grid, SOC 80", {}, 0x40, 80, 5000), ("off grid, SOC 81", {}, 0x40, 81, 5000),
                                 ("off grid, charging, SOC 89", {"was": 1}, 0x40, 89, 5000),
                                 ("off grid, charging, SOC 90", {"was": 1}, 0x40, 90, 5000)):
        a.zero()
        for k, v in {**base, **{k: v for k, v in ch.items() if k != "was"}}.items():
            a.w(SETTINGS[k], v)
        a.w(FLAG1, 0x80 if "was" in ch else 0)
        a.w(STATE, st)
        a.w(SOC, soc)
        a.w(ACPOWER, p, 4)
        a.call(ACC)
        print("  %-32s %6.1f W: bit 1 = %d" % (name, p / 10, a.ir(77) >> 1 & 1))

    print("IR 185 (fan speed, %) after 5000 passes in state 4: load in % of 12 kW at 20 C, then temperature at no load")
    row = []
    for load, temp in [(x, 200) for x in (0, 45, 50, 60, 75, 90)] + [(0, x) for x in (650, 749, 750, 850, 950)]:
        a.zero()
        a.w(STATE, 4)
        a.w(0x20009830, load * 1200, 4)
        a.w(0x20009a16, temp, 2)
        for _ in range(5000):
            a.call(FAN)
        row.append("%s: %d" % ("%d %%" % load if temp == 200 else "%.1f C" % (temp / 10), a.ir(185)))
    print("  " + "  ".join(row))
    for bit in (0, 1):
        a.zero()
        a.w(0x20009628, 1 << bit)
        for _ in range(5000):
            a.call(FAN)
        print("  standby, IR 6 bit %d set: %d" % (bit, a.ir(185)))

    print("IR 105 high byte: one fan input at the wrong level (the inputs read low with a turning fan)")
    for on, name in ((1, "fans at full speed, input high"), (0, "fans off, input low")):
        for pin in range(12, 16):
            a.zero()
            a.w(0x20009b15, on)
            a.w(0x20009b17, 100 if on else 0)
            a.w(0x40011408, 1 << pin if on else 0xffff ^ 1 << pin, 4)
            n = 0
            while not a.ir(105) and n < 8000:
                for _ in range(10):
                    a.call(STUCK)
                n += 10
            print("  %-32s fan %d: IR 105 = %#06x, warnings %#x after %d passes" % (name, pin - 11, *a.ir(105, 62), n))


# ---------------------------------------------------------------- DSP, FAAB-xx1C_Para075_20240619, word addresses
HANDLER = {0x00: 0x91566, 0x04: 0x9183a, 0x08: 0x91a26, 0x0c: 0x91b42, 0x10: 0x91cf1, 0x14: 0x91e72, 0x20: 0x92001,
           0x28: 0x9211b, 0x40: 0x922bf, 0xc0: 0x923d4, 0x88: 0x92503, 0x80: 0x9266b, 0x60: 0x92759, 0x01: 0x9286b,
           0x02: 0x9287f}
ENTER, GRID, EPS, DIS, CHG = 0x90965, 0x90382, 0x9034c, 0x902e9, 0x90333
REASON, NODIS, NOCHG = 0x10431, 0x11578, 0x11577


def seed(d, q, old):
    """The condition flags, as in tools/ghidra/EmuState18k.java. No stop request, no fault, a single unit."""
    m = {}
    for x in (0x10347, 0x10348, 0x10349, 0x1034a, 0x10be7, 0x10be8, 0x10be9, 0x10bea, 0x11542, 0x11543, 0x11544, 0x11545,
              0x11546, 0x11547, 0x116c2, 0x116c3, 0x10f83, 0x10438, 0x154f, 0x10435):
        m[x] = q.randrange(0x10000) if q.randrange(3) == 0 else 0      # mostly clear, or only refusals would run
    if q.randrange(4):
        m[0x10347] = m[0x10348] = m[0x1034a] = 0
    if q.randrange(2):
        m[0x10be9] = 0x260 | q.randrange(16)
    if q.randrange(4):
        m[0x116c2] |= 1
        m[0x116c3] |= 0x400
    if q.randrange(2):
        m[0x10be7] = q.randrange(2) * 0x380 | q.randrange(0x80)
    if q.randrange(2):
        m[0x10be8] &= ~0x140
    if q.randrange(2):
        m[0x11543] &= ~(1 if q.randrange(2) else 3)
    m[0x10435] = q.randrange(0x100) if not q.randrange(3) else 0
    if q.randrange(4):
        m[0x11542] &= ~0x40
    m.update({0x1042c: 0, 0x116d8: 1, 0x10432: 0, 0x10433: 0, 0x154e: 0x2000 if q.randrange(12) else 0, 0x10f86: 0x8000, 0x10fc0: 0,
              0x116da: 0 if q.randrange(12) else 2, 0x116d7: 1, 0x10437: 0, 0x10436: 0, 0x10fc8: 0, 0x10fda: 0, 0x11720: q.randrange(2),
              0x116ee: q.randrange(3), 0x11548: 1 if q.randrange(3) else 3, 0x11549: q.randrange(4), 
              0x10bec: q.randrange(4), 0x10bce: q.choice((0x7f, 0x7f, 0, 0x3e, 0x100)), 0x10428: old, 0x10429: 0})
    for x in range(0x10340, 0x10347):
        m[x] = q.choice((1, 2, 4, 4, 6, 6))
    if q.randrange(8):
        m[0x10be8] = m[0x10be8] & ~3 | 2                                # relay self-test done
    if q.randrange(2):
        m[0x10be8] |= q.choice((0x40, 0x100))
    m[0x11543] |= q.randrange(4)
    for x in range(0x11553, 0x1155d):
        m[x] = q.choice((4, 4, 6, 6, 9, q.randrange(10)))
    if old == 1:
        m[0x10432] = 1
    if old == 2:
        m[0x1042c] = 1
    for x, v in m.items():
        d.w(x, v)
    return m


def dsp_group(trials):
    from dsp_emu import DspSim
    q = random.Random(1)
    with DspSim() as d:
        d.hook(ENTER)
        d.snapshot()
        for old, fn in HANDLER.items():
            seen = collections.defaultdict(list)
            for _ in range(trials if old not in (1, 2) else 5):
                d.restore()
                m = seed(d, q, old)
                c = {"PV": m[0x11548] == 1}
                for name, p in (("grid", GRID), ("EPS ok", EPS), ("discharge ok", DIS), ("charge ok", CHG)):
                    c[name] = (d.call(p) & 0xffff) == 1
                c["AC charge wanted"] = m[0x10be7] & 0x380 == 0x380
                c["window hold"] = bool(m[0x10be8] & 0x140)
                c["charge first"] = bool(m[0x11543] & 1)
                c["forced discharge"] = bool(m[0x11543] & 2)
                c["connected"] = m[0x10bce] & 0x7f == 0x7f
                c["connect timeout"] = bool(m[0x10bce] & 0x100)
                for i, n in enumerate(("balanced", "PV unused", "load needs battery", "surplus")):
                    c[n] = m[0x10bec] == i
                d.w(REASON, 0)
                d.call(fn)
                r = d.r(REASON)
                if r:
                    seen[r].append(c)
            print("state 0x%02x" % old)
            for r, cs in sorted(seen.items()):
                yes = [k for k in cs[0] if all(c[k] for c in cs)]
                no = [k for k in cs[0] if not any(c[k] for c in cs)]
                print("  0x%02x  n=%-4d always: %s | never: %s" % (r, len(cs), ", ".join(yes) or "-", ", ".join(no) or "-"))

        print("IR 13: one condition at a time, from all allowed (grid present)")
        for name, ch in (("all allowed", {}), ("permission flag discharge off", {0x11549: 1}), ("permission flag charge off", {0x11549: 2}),
                         ("0x10347 bit 13", {0x10347: 0x2000}), ("0x10347 bit 14", {0x10347: 0x4000}), ("0x10348 bit 2", {0x10348: 4}),
                         ("ARM cut-off flag", {0x11542: 0x400}), ("ARM cut-off flag, no grid", {0x11542: 0x400, 0x10be9: 0})):
            d.restore()
            for x, v in {0x11549: 3, 0x10be9: 0x260, 0x10f86: 0x8000, 0x116c2: 1, **ch}.items():
                d.w(x, v)
            dis, chg = d.call(DIS) & 0xffff, d.call(CHG) & 0xffff
            print("  %-32s discharge %d charge %d  IR 13 = %#06x" % (name, dis, chg, d.r(NODIS) & 0xff | d.r(NOCHG) << 8))


def grid_group():
    """App 0x2A shows record 5 byte 17 of the DSP as the high byte of IR 148 (byte 16 is the low byte)."""
    from dsp_emu import DspSim
    src, trip, hw, fast, sw, gen = 0x11a58, 0x11a56, 0x11dc7, 0x11a59, 0x11a5a, 0x11dca
    with DspSim() as d:
        d.snapshot()
        for name, ch in (("grid accepted", {}), ("voltage or frequency trip, bit 10", {trip: 0x400}), ("... bit 11", {trip: 0x800}),
                         ("... bit 12", {trip: 0x1000}), ("0x11dc7 bit 0", {hw: 1}), ("0x11dc7 bit 1", {hw: 2}), ("0x11dc7 bit 2", {hw: 4}),
                         ("fast check of the voltage failed", {fast: 8}), ("generator chosen, not qualified", {src: 0x8260}),
                         ("generator chosen, qualified", {src: 0x8270}), ("wanted and actual source differ", {src: 0x220}),
                         ("grid not qualified yet", {src: 0}), ("0x11a5a bit 2", {sw: 4}),
                         ("other source wanted, 0x11dca bit 10", {src: 0x260, gen: 0x400})):
            d.restore()
            for x, v in {src: 0x200, **ch}.items():
                d.w(x, v)
            ok = d.call(0x951b0) & 0xffff
            print("%-38s accepted %d, code %d" % (name, ok, d.r(0x107fc)))


if __name__ == "__main__":
    if sys.argv[1:2] == ["arm"] and len(sys.argv) == 3:
        arm_group(sys.argv[2])
    elif sys.argv[1:2] == ["dsp"]:
        dsp_group(int(sys.argv[2]) if len(sys.argv) > 2 else 400)
    elif sys.argv[1:] == ["grid"]:
        grid_group()
    else:
        sys.exit(__doc__)
