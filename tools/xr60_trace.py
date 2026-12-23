#!/usr/bin/env python3
"""XR 60 (FCAA-07xx) input-register sources, black-box, from the XR 60's own image.

  can [BRAND ...]   battery CAN -> IR. The battery task sub_08034cf8 copies each received frame into
                    a 20-byte slot (0x20007054: u32 id, data at +0xb) and picks a parser by the
                    lithium brand, HR 0 bits 10-14 (PARSER below). Random payloads go in the slot, the
                    brand's parser runs, and every register that equals one frame field (byte or
                    16-bit word) in every run is printed.
  dsp               DSP telemetry -> IR. The tag parser sub_080197b0 runs on a random frame
                    (0x2000e470) for tags 0-7; prints the frame offset each register follows.
  power             which DSP power word each displayed power register follows: seeds power flows that
                    balance, runs the balance step sub_0806b47c, reads the IRs. It also rescales flows
                    that don't add up, so a word seeded alone is not shown unchanged.
  energy            which power word each energy counter integrates, and in which operating states
                    (IR 0): seeds one word and one state, runs the integrator sub_08067d6c. Also
                    prints the clock evidence for its 0.5 s period.
  settings          what the time-window, SOC, voltage and PV-power settings switch: writes them over
                    Modbus, seeds the clock / SOC / battery voltage / PV power, runs the routine that
                    uses them and prints its output flag.

  faults            DSP header -> IR 60-63: sets one header bit at a time and runs the ARM's receive code.
                    Three bits show in no register (flag byte 0x2000e386).
  scales            what the kW and A settings become in the settings frame for the DSP, with the rated
                    power code set to 12 (18.0 kW in the DSP's table) and the battery type to lithium.
  sochold           HR 5000-5017: which writes are accepted, and the byte each one lands in.

A register that follows a field in every run is proven to carry it. One that is missing is only "not
shown here": other code may gate or compute it.

  python3 tools/xr60_trace.py can 0 2
  python3 tools/xr60_trace.py energy
Needs reference/FCAA-07xx_M3_App_20260713.bin (or LXP_XR60_IMAGE), see reference/README.md. The factory
defaults are loaded first, through the firmware's own HR 11 write (tools/write6k.py WriterXR).
"""
import os
import random
import struct
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from write6k import WriterXR

PARSER = {**{b: 0x08032844 for b in (0, 1, 3, 5, 6, 18, 19)}, 2: 0x0803228a, 8: 0x0803228a,
          14: 0x08033880, 17: 0x08034a2c, 21: 0x080340d4}
SLOT, INDEX, BRAND = 0x20007054, 0x2000ea82, 0x2000d571
IDS = [0x305, 0x306, 0x30f] + list(range(0x350, 0x360)) + list(range(0x370, 0x380))
FACTORS = [(1, 1), (10, 1), (100, 1), (1, 10), (1, 100), (1, 1000)]


def fields(d):
    for i in range(0, 8):
        yield "byte %d" % i, d[i]
    for i in range(0, 7):
        yield "word %d LE" % i, struct.unpack_from("<h", d, i)[0]
        yield "word %d BE" % i, struct.unpack_from(">h", d, i)[0]


def tdiv(a, b):
    return abs(a) // b * (1 if a >= 0 else -1)


def run(brand, runs):
    w = WriterXR()
    s = w.sim
    samples = []
    for n in range(runs):
        R = random.Random(brand * 100 + n)
        s.restore(w.snap)
        s.uc.mem_write(BRAND, bytes([2 | brand << 2]))          # battery type 2 (lithium), this brand
        s.uc.mem_write(INDEX, b"\0")
        sent = {}
        for cid in IDS * 2:                                     # twice: some values need an earlier frame
            d = sent.setdefault(cid, bytes(R.randrange(1, 100) if k % 2 else R.randrange(256) for k in range(8)))
            s.uc.mem_write(SLOT, struct.pack("<I", cid) + bytes([0] * 6 + [8]) + d + b"\0")
            try:
                s.call(PARSER[brand], ())
            except Exception as e:                              # noqa: BLE001 - reported, not hidden
                print("  brand %d id 0x%x: %s" % (brand, cid, str(e)[:60]))
        samples.append((sent, w.bank("ir")))
    out = {}
    for r in range(500):
        vals = [x[1][r] for x in samples]
        if len(set(vals)) < 2:
            continue
        hits = []
        for half, get in (("", lambda v: v), (" low byte", lambda v: v & 0xff), (" high byte", lambda v: v >> 8)):
            v = [get(x) for x in vals]
            mask = 0xffff if not half else 0xff
            if len(set(v)) < 2:
                continue
            for cid in IDS:
                names = [k for k, _ in fields(samples[0][0][cid])]
                cols = [[f for _, f in fields(x[0][cid])] for x in samples]
                for j, nm in enumerate(names):
                    if half and not nm.startswith("byte") and " LE" not in nm:
                        continue
                    for m, dv in FACTORS:
                        if all((tdiv(c[j] * m, dv)) & mask == y for c, y in zip(cols, v)):
                            hits.append("%s <- 0x%x %s%s" % (half.strip() or "word", cid, nm,
                                        "" if (m, dv) == (1, 1) else " x%g" % (m / dv)))
        out[r] = hits
    return out


def cmd_can(brands):
    from multiprocessing import Pool
    brands = brands or sorted(PARSER)
    with Pool(min(4, len(brands))) as p:
        for b, out in zip(brands, p.starmap(run, [(b, 8) for b in brands])):
            print("brand %d (parser 0x%08x)" % (b, PARSER[b]))
            for r, h in out.items():
                print("  IR %d: %s" % (r, "; ".join(h) if h else "changes, but equals no single field"))


FRAME, TAGS = 0x2000e470, 0x080197b0
STATE, GEN_ON, INTEGRATE = 0x2000eb6b, 0x2000ea68, 0x08067d6c
POWERS = range(0x2000e7f0, 0x2000e8c4, 4)
# the main loop's calculation functions (0x08071cd0-0x08071d18), in its order


def cmd_dsp(_):
    w = WriterXR()
    s = w.sim
    forms = [("u16", lambda f, o: struct.unpack_from(">H", f, o)[0]),
             ("u32, IR = /10", lambda f, o: struct.unpack_from(">I", f, o)[0] // 10 & 0xffff),
             ("s16, IR = /10", lambda f, o: tdiv(struct.unpack_from(">h", f, o)[0], 10) & 0xffff),
             ("u8", lambda f, o: f[o]), ("u16 little-endian", lambda f, o: struct.unpack_from("<H", f, o)[0])]
    for tag in range(8):
        S = []
        for n in range(8):
            R = random.Random(tag * 100 + n)
            s.restore(w.snap)
            f = bytes([tag] + [R.randrange(60) if i % 2 else R.randrange(256) for i in range(1, 0x60)])
            s.uc.mem_write(FRAME, f)
            s.call(TAGS, (0,))
            S.append((f, w.bank("ir")))
        print("tag %d" % tag)
        for r in range(500):
            v = [x[1][r] for x in S]
            if len(set(v)) > 1:
                h = ["byte %d %s" % (o, nm) for nm, g in forms for o in range(1, 0x50)
                     if all(g(x[0], o) == y for x, y in zip(S, v))]
                print("  IR %d: %s" % (r, "; ".join(h) or "changes, but equals no single field"))


def _state(a):
    w = WriterXR()
    s = w.sim
    s.restore(w.snap)
    for _ in range(3):
        s.call(INTEGRATE, (0,))
    snap = s.snapshot()

    def go(seed, st):
        s.restore(snap)
        for _ in range(4):
            s.uc.mem_write(STATE, bytes([st]))
            s.uc.mem_write(GEN_ON, b"\x40")
            if seed:
                s.uc.mem_write(seed, struct.pack("<I", 3_000_000))
            s.call(INTEGRATE, (0,))
        return w.bank("ir")
    b0 = go(None, a)
    out = {}
    for p in POWERS:
        b = go(p, a)
        # a counter moves by one or two counts; a displayed power moves by thousands
        d = [i for i in range(500) if 0 < b[i] - b0[i] < 5]
        if d:
            out[p] = d
    return a, out


def cmd_energy(_):
    from multiprocessing import Pool
    s = WriterXR().sim
    print("core clock: SysTick reload %d; UART divisors %s (120 MHz core: 115200/38400/19200/9600 baud)"
          % (s.r32(0xE000E014), [s.r32(b + 8) for b in (0x40013800, 0x40004400, 0x40004800, 0x40004C00)]))
    print("loop sleep 20 ticks, integrator every 25 loops (0x08071d3c, 0x08071d68) = 0.5 s; one count = 7,200,000")
    states, by = [0, 4, 8, 0xc, 0x10, 0x14, 0x20, 0x28, 0x40, 0x60, 0x80, 0x88, 0xc0], {}
    with Pool(4) as p:
        for st, out in p.map(_state, states):
            for a, d in out.items():
                by.setdefault((a, tuple(d)), []).append("0x%02x" % st)
    for (a, d), st in sorted(by.items()):
        print("0x%08x -> IR %s   in states %s" % (a, ", ".join(map(str, d)), "all" if len(st) == len(states) else " ".join(st)))


def cmd_power(_):
    """The balance step sub_0806b47c on power flows that add up (about 5 % loss) and on one that doesn't."""
    w = WriterXR()
    s = w.sim
    pv = {0x2000e82c: 10000, 0x2000e830: 20000, 0x2000e834: 30000}
    cases = [("PV to inverter", 0x04, {**pv, 0x2000e7f0: 57000}),
             ("PV to battery and inverter", 0x0c, {**pv, 0x2000e7f0: 27000, 0x2000e838: 30000}),
             ("PV to EPS", 0x80, {**pv, 0x2000e800: 57000}),
             ("battery to inverter", 0x10, {0x2000e83c: 40000, 0x2000e7f0: 38000}),
             ("battery to EPS", 0x40, {0x2000e83c: 40000, 0x2000e800: 38000, 0x2000e80c: 39000}),
             ("AC to battery", 0x20, {0x2000e7f4: 40000, 0x2000e838: 38000}),
             ("battery to inverter, not balanced", 0x10, {0x2000e83c: 40000, 0x2000e7f0: 10000})]
    for name, st, words in cases:
        s.restore(w.snap)
        s.uc.mem_write(STATE, bytes([st]))
        for a, v in words.items():
            s.uc.mem_write(a, struct.pack("<I", v))
        for _ in range(3):
            s.call(0x0806b47c, ())
        b = w.bank("ir")
        print("%s (state 0x%02x), 0.1 W words: %s" % (name, st, ", ".join("0x%08x=%d" % x for x in words.items())))
        print("   ", ", ".join("IR %d = %d" % (i, b[i]) for i in (7, 8, 9, 10, 11, 16, 17, 24, 25) if b[i]) or "all 0")


def cmd_settings(_):
    w = WriterXR()
    s, base = w.sim, w.snap

    def setup(**regs):
        """The defaults plus these holding registers, written over Modbus."""
        w.snap = base
        for reg, val in regs.items():
            r = w.write(int(reg[2:]), val)
            if r["exception"] is not None or r["error"]:
                raise RuntimeError("%s = %d refused" % (reg, val))
            w.snap = s.snapshot()

    def run(fn, flag, steps, passes=3):
        """Flag after each step in turn (state is kept between steps)."""
        s.restore(w.snap)
        out = []
        for soc, volt, pv, clock, gen in steps:
            for _ in range(passes):
                s.uc.mem_write(0x2000ea66, b"\0\0")          # no battery or grid fault
                s.uc.mem_write(STATE, b"\x04")
                s.uc.mem_write(0x2000eb70, bytes([soc]))
                s.uc.mem_write(0x2000e9f0, struct.pack("<H", volt))
                s.uc.mem_write(0x2000e82c, struct.pack("<III", pv * 10, 0, 0))
                s.uc.mem_write(0x2000e669, bytes([clock[1], clock[0]]))
                s.uc.mem_write(0x2000eb95, bytes([gen]))
                s.call(fn, ())
            out.append(s.rbytes(flag, 1)[0])
        return out

    def step(soc=50, volt=900, pv=0, clock=(12, 30), gen=0):
        return soc, volt, pv, clock, gen

    def show(name, xs, flags, unit=""):
        print("%-44s %s" % (name, "  ".join("%s%s:%s" % (x, unit, f) for x, f in zip(xs, flags))))

    b = lambda *n: sum(1 << i for i in n)
    hm = lambda h, m: h | m << 8
    SMART, ACC, FDIS, PVF, ACC_CHG = 0x0806aa5c, 0x0806a87c, 0x08068c02, 0x08069100, 0x08069714
    print("time windows 12:10-12:40 (flag bit = window 1/2/3 or on/off)")
    clocks = [(12, 9), (12, 10), (12, 39), (12, 40), (12, 41), (11, 30)]
    names = ["%02d:%02d" % c for c in clocks]
    en = {"HR21": 0xf255 | b(7, 10, 11)}
    for title, fn, flag, first in (("AC charge", ACC_CHG, 0x2000eb28, 68), ("PV first", PVF, 0x2000eb26, 76),
                                   ("forced discharge", FDIS, 0x2000eb24, 84)):
        for k in range(3):
            regs = {"HR%d" % (first + 2 * k): hm(12, 10), "HR%d" % (first + 2 * k + 1): hm(12, 40)}
            setup(**en, **regs)
            show("  %s, HR %d/%d" % (title, first + 2 * k, first + 2 * k + 1), names,
                 [run(fn, flag, [step(clock=c)])[0] for c in clocks])
    print("SOC and voltage points, stepped in this order")
    xs = [50, 89, 90, 95, 61, 60]
    setup(HR179=68 | b(13), HR215=90, HR216=60)
    show("  smart load HR 215=90 216=60, HR 179 b13=1", xs, run(SMART, 0x2000eb36, [step(soc=x, pv=5000) for x in xs]), "%")
    setup(HR179=68, HR215=90, HR216=60)
    show("  the same, HR 179 b13=0", xs, run(SMART, 0x2000eb36, [step(soc=x, pv=5000) for x in xs]), "%")
    xs = [900, 999, 1000, 801, 800]
    setup(HR179=68 | b(13, 10), HR213=1000, HR214=800)
    show("  smart load HR 213=1000 214=800, b10=1", xs, run(SMART, 0x2000eb36, [step(volt=x, pv=5000) for x in xs]))
    xs = [0, 1100, 1199, 1200, 1300]
    setup(HR179=68 | b(13), HR215=90, HR216=60, HR217=12)
    show("  smart load HR 217=12, SOC 95, PV power", xs, [run(SMART, 0x2000eb36, [step(soc=95, pv=x)])[0] for x in xs], "W")
    setup(HR179=68 | b(13, 15), HR215=90, HR216=60)
    show("  smart load HR 179 b15=1, SOC 10, generator", [0, 1], [run(SMART, 0x2000eb36, [step(soc=10, gen=g)])[0] for g in (0, 1)])
    xs = [80, 41, 40, 60, 79, 80]
    setup(HR220=40, HR221=80, HR179=68 | b(11))
    show("  AC couple HR 220=40 221=80 (0x80 = on)", xs, [f & 0x80 for f in run(ACC, 0x2000ea68, [step(soc=x) for x in xs])], "%")
    xs = [800, 751, 750, 900, 999, 1000]
    setup(HR222=750, HR223=1000, HR179=68 | b(11, 10))
    show("  AC couple HR 222=750 223=1000, b10=1", xs, [f & 0x80 for f in run(ACC, 0x2000ea68, [step(volt=x) for x in xs])])
    xs = [50, 31, 30, 34, 35]
    setup(HR83=30)
    show("  forced discharge HR 83=30", xs, run(FDIS, 0x200000f9, [step(soc=x) for x in xs]), "%")
    xs = [50, 59, 60, 61]
    setup(HR75=60)
    show("  PV first HR 75=60", xs, run(PVF, 0x2000eb27, [step(soc=x) for x in xs]), "%")


def cmd_faults(_):
    from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_R4, UC_ARM_REG_R5, UC_ARM_REG_R6
    w = WriterXR()
    s = w.sim

    def go(frame):
        s.restore(w.snap)
        s.uc.mem_write(FRAME, bytes(frame))
        s.uc.mem_write(0x2000e376, bytes(17))
        for r, v in ((UC_ARM_REG_R4, 0x2000eb7e), (UC_ARM_REG_R5, 0x2000eb52), (UC_ARM_REG_R6, FRAME)):
            s.uc.reg_write(r, v)
        s.uc.emu_start(0x0801c208 | 1, 0x0801c56a, count=200000)       # inside the receive task 0x0801c130
        assert s.uc.reg_read(UC_ARM_REG_PC) == 0x0801c56a, "stopped early"
        b = w.bank("ir")
        return b[60] | b[61] << 16, b[62] | b[63] << 16, s.rbytes(0x2000e386, 1)[0]
    base = [0] * 50
    base[0], base[8] = 0x44, 5
    b0 = go(base)
    bits = lambda x: [i for i in range(32) if x >> i & 1]
    for off in (4, 5, 6, 7, 0x2e, 0x2f):
        for bit in range(8):
            f = list(base)
            f[off] |= 1 << bit
            flt, wrn, hid = (x ^ y for x, y in zip(go(f), b0))
            print("  header byte 0x%02x bit %d: %s" % (off, bit, "; ".join(
                "%s %s" % (n, bits(v)) for n, v in (("fault", flt), ("warning", wrn), ("hidden flag", hid)) if v)
                or "nothing"))


def cmd_scales(_):
    w = WriterXR()
    s = w.sim

    def frame(t):
        s.uc.mem_write(0x2000eb54, bytes([t]))
        s.uc.mem_write(0x2000df80, bytes(80))
        s.call(0x0801b154, (4,))
        return s.rbytes(0x2000df80 + 4, 64)
    code = 12
    s.restore(w.snap)
    a, b = s.rbytes(0x2000d570, 1)[0], s.rbytes(0x2000d573, 1)[0]
    s.uc.mem_write(0x2000d570, bytes([a & 0x1f | (code & 7) << 5]))
    s.uc.mem_write(0x2000d573, bytes([b & 0xfe | code >> 3]))
    s.uc.mem_write(0x2000ebb7, bytes([code]))
    s.call(0x08021a38, ())
    s.uc.mem_write(0x2000ebb7, bytes([code]))
    w.snap = s.snapshot()

    def row(reg, vals, get, unit):
        out = []
        for v in vals:
            r = w.write(reg, v)
            if r["exception"] is not None or r["error"]:
                out.append("%d refused" % v)
            else:
                out.append("%d -> %s" % (v, get()))
        print("  HR %d (%s): %s" % (reg, unit, ", ".join(out)))
    for reg, addr in ((66, 0x20000106), (74, 0x20000108), (82, 0x20000109)):
        row(reg, (20, 45, 80, 100, 150, 165, 166), lambda a=addr: (frame(0), s.rbytes(a, 1)[0])[1], "% of rated")
    row(103, (20, 90, 120, 180), lambda: (frame(6), s.rbytes(0x20000105, 1)[0])[1], "% of rated")
    row(176, (50, 100, 200), lambda: struct.unpack_from(">H", frame(3), 0x18)[0], "word sent, x 100 W in the DSP")

    def generator():
        s.uc.mem_write(0x2000eb95, b"\1")
        return struct.unpack_from(">H", frame(3), 0x18)[0]
    row(177, (50, 100, 200), generator, "same word, sent instead while the generator is the source")

    def amps(cap):
        o = s.rbytes(BRAND, 1)[0]
        s.uc.mem_write(BRAND, bytes([o & ~3 | 2]))
        for off in (0x64, 0x6c):
            s.uc.mem_write(0x2000c26c + off, struct.pack("<H", cap))
        f = frame(5)
        return [i / 10 for i in struct.unpack_from(">2H", f, 0x12)]
    for reg in (101, 102):
        for cap in (300, 2000):
            row(reg, (20, 50, 100), lambda c=cap: amps(c), "A sent [charge, discharge], battery limit %d A" % (cap // 10))


def cmd_sochold(_):
    w = WriterXR()
    s = w.sim
    for reg in (5000, 5001, 5015, 5016, 5017):
        out = []
        for v in (0x3264, 0xffff, 0x6564, 0x6465, 0):
            s.restore(w.snap)
            f = bytes([0, 6]) + bytes(10) + struct.pack("<HH", reg, v)
            f += struct.pack("<H", w.crc(f))
            s.wbytes(w.REPLY, bytes(280))
            s.wbytes(w.REQ, f)
            s.call(w.DISPATCH, (w.REQ, len(f), 0))
            if s.rbytes(w.REPLY, 2)[1] & 0x80:
                out.append("%04x refused" % v)
                continue
            soc = {i: x for i, x in enumerate(s.rbytes(0x2000e53c, 32)) if x != 0xff}
            out.append("%04x -> packs %s, words %s" % (v, soc, s.rbytes(0x2000e93e, 4).hex()))
        print("  HR %d: %s" % (reg, "; ".join(out)))


def main():
    args = sys.argv[1:]
    cmds = {"can": cmd_can, "dsp": cmd_dsp, "power": cmd_power, "energy": cmd_energy, "settings": cmd_settings,
            "faults": cmd_faults, "scales": cmd_scales, "sochold": cmd_sochold}
    if not args or args[0] not in cmds:
        sys.exit(__doc__)
    cmds[args[0]]([int(a) for a in args[1:]])


if __name__ == "__main__":
    main()
