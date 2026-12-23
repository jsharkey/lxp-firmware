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
  armonly           settings the ARM applies itself: half-hour slots (HR 126-131), peak shaving windows, Gen Boost,
                    charge last, system charge limit, generator charge current, HR 60 enable, SunSpec model 705.
  unused            settings that change nothing on the ARM: runs the main-loop routines from random states
                    with two values of one setting and compares all RAM and the DSP settings frames. Two
                    settings known to act are included as a control. About 40 s on 4 cores.
  inputs            input registers the ARM works out itself: auto-test (IR 71-75), off-grid VA, IR 23's source, AC-couple
                    and smart-load power and flags, running time, parallel role, temperatures and the fan.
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


def rated_rig():
    from xr60_dsp import arm
    w = arm()
    s, base, cur = w.sim, w.snap, w.bank()

    def load(*regs):
        w.snap = base
        for r, v in regs:
            x = w.write(r, v)
            if x["exception"] is not None or x["error"]:
                sys.exit("HR %d = %d refused" % (r, v))
            w.snap = s.snapshot()
        s.restore(w.snap)

    def frame(t):
        s.uc.mem_write(0x2000eb54, bytes([t]))
        s.uc.mem_write(0x2000df80, bytes(80))
        s.call(0x0801b154, (4,))
        return bytes(s.rbytes(0x2000df80, 64))

    def bit(reg, b, on):
        return reg, cur[reg] & ~(1 << b) | on << b
    return s, cur, load, frame, bit


def cmd_armonly(_):
    s, cur, load, frame, bit = rated_rig()
    put, get = s.uc.mem_write, lambda a: s.rbytes(a, 1)[0]
    hm = lambda h, m: h | m << 8

    def state(soc=50, volt=1000, clock=(12, 0), gen=0, fn=(), n=1):
        for _ in range(n):
            put(0x2000ea66, bytes(2))
            put(0x2000eb70, bytes([soc]))
            put(0x2000e9f0, struct.pack("<H", volt))
            put(0x2000e669, bytes([clock[1], clock[0]]))
            put(0x2000eb95, bytes([gen]))
            put(0x2000e8b4, struct.pack("<I", 180000))
            for f in fn:
                s.call(f, ())

    slot_fn = (0x08069550, 0x08069714)
    wrong = 0
    for i in range(48):
        load(bit(21, 7, 1), (126 + i // 8, 1 << 2 * (i % 8)))
        on = []
        for m in range(0, 1440, 15):
            state(clock=divmod(m, 60), fn=slot_fn)
            if get(0x2000eb29) & 0x10:
                on.append(m)
        wrong += on != [30 * i, 30 * i + 15]
    print("HR 126-131: a slot marked 1 requests AC charge in its own half hour and no other: %d of 48 slots wrong" % wrong)
    for en, kind, mark in ((1, 0, 1), (0, 0, 1), (1, 1, 1), (1, 2, 1), (1, 0, 2), (1, 0, 3)):
        load(bit(21, 7, en), (120, cur[120] & ~14 | kind << 1), (129, mark))
        state(clock=(12, 0), fn=slot_fn, n=2)
        print("  HR 21 b7=%d, HR 120 b1-3=%d, mark %d: request %d" % (en, kind, mark, get(0x2000eb29) >> 4 & 1))

    peak = [bit(179, 7, 1), (206, 50), (232, 80), (207, 60), (218, 40), (209, hm(8, 0)), (210, hm(10, 0)), (211, hm(18, 0)),
            (212, hm(20, 0)), (208, 1000), (219, 900)]

    def shave(regs, clock, seq, volts=False):
        load(*regs)
        for x in seq:
            state(clock=clock, fn=(0x0806a0c0,), n=2, **({"volt": x, "soc": 20} if volts else {"soc": x}))
        return "%d" % (get(0x2000ea68) >> 4 & 1), frame(3)[27]
    print("peak shaving, T1 08:00-10:00 HR 206=50 HR 207=60 HR 208=1000, T2 18:00-20:00 HR 232=80 HR 218=40 HR 219=900: (active, limit sent)")
    print("  SOC 30: " + "  ".join("%d:%02d %s" % (*c, shave(peak, c, [30])) for c in ((7, 59), (8, 0), (9, 59), (10, 0), (18, 0), (20, 0))))
    print("  09:00, SOC sequence: " + "  ".join("%s %s" % (q, shave(peak, (9, 0), q)) for q in ([61], [60], [60, 64], [60, 65])))
    print("  19:00, SOC sequence: " + "  ".join("%s %s" % (q, shave(peak, (19, 0), q)) for q in ([41], [40], [40, 44], [40, 45])))
    v = [(179, cur[179] | 0x480)] + peak[1:]
    print("  HR 179 b10=1, 09:00, 0.1 V: " + "  ".join("%s %s" % (q, shave(v, (9, 0), q, True)) for q in ([1001], [1000], [1000, 1019], [1000, 1020])))
    print("  HR 179 b10=1, 19:00, 0.1 V: " + "  ".join("%s %s" % (q, shave(v, (19, 0), q, True)) for q in ([901], [900])))
    print("  HR 179 b7 cleared again: %s" % (shave(peak + [bit(179, 7, 0)], (9, 0), [30]),))
    for g in (0, 1):
        for on in (0, 1):
            load(bit(179, 8, on))
            state(gen=g, fn=(0x0806a0c0,), n=2)
            print("  Gen Boost: generator %d, HR 179 b8=%d: flag %d" % (g, on, get(0x2000ea68) >> 4 & 1))
    for on in (0, 1):
        load(bit(110, 4, on))
        state(fn=(0x08068c02,), n=2)
        print("HR 110 b4=%d (charge last): flag to the DSP %d" % (on, frame(4)[26] >> 3 & 1))

    def limit(regs, seq):
        load(*regs)
        out = []
        for soc, volt in seq:
            s.call(0x08067568, (soc, volt))
            out.append("%d:%d" % (volt if volt != 999 else soc, get(0x2000eb91) & 1))
        return " ".join(out)
    print("HR 227=80, charge allowed by SOC: " + limit([(227, 80)], [(x, 999) for x in (79, 80, 79, 76, 75, 79, 80)]))
    print("HR 227 default, SOC 100: " + limit([], [(100, 999)]))
    print("HR 228=1050 with HR 179 b9=1, by 0.1 V: " + limit([bit(179, 9, 1), (228, 1050)], [(50, x) for x in (1049, 1050, 1031, 1030, 1049)]))
    for a in (20, 60, 100, 500):
        out = []
        for g, volt in ((1, 900), (1, 1000), (0, 1000)):
            load((198, a))
            state(volt=volt, gen=g)
            out.append("%s %.1f V: %d" % ("generator" if g else "grid", volt / 10, frame(0)[22]))
        print("HR 198=%d, charge power sent, %% of 18.0 kW: %s" % (a, "; ".join(out)))
    for on in (0, 1):
        load((60, 40), bit(179, 6, on))
        put(0x20000103, bytes([200]))
        print("HR 60=40, HR 179 b6=%d: active power sent %d %%" % (on, frame(0)[17]))

    def sun(regs, hz=6000):
        load(*regs)
        put(0x2000e64c, struct.pack("<HH", 2400, hz))
        s.call(0x080709ec, ())
        w = lambda o: struct.unpack("<H", s.rbytes(0x200086b4 + o, 2))[0]
        return "Ena %d VRef %d %% VRefAutoEna %d VRefAutoTms %d RspTms %.2f s" % (
            get(0x200086b4 + 0x1b9), w(0x1ca), get(0x200086b4 + 0x1ce), w(0x1cf), w(0x1d1) / 100)
    print("SunSpec model 705, 240.0 V nominal")
    for n, r, hz in (("HR 59=6", [(59, 6)], 6000), ("HR 59=7", [(59, 7)], 6000), ("HR 185=2300", [(185, 2300)], 6000), ("HR 186=2000", [(186, 2000)], 6000),
                     ("HR 96=300, 60 Hz", [(96, 300)], 6000), ("HR 96=300, 50 Hz", [(96, 300)], 5000)):
        print("  %-18s %s" % (n, sun(r, hz)))


# the main loop's settings users, in its order (0x08071cd0), then the slower group and the charge limit
LOOP = (0x8066f40, 0x8068a58, 0x8068810, 0x806c9bc, 0x806caec, 0x806ad0c, 0x8069550, 0x8069714, 0x8069100, 0x8068c02, 0x806a0c0,
        0x806aa5c, 0x806a87c, 0x806a438, 0x806b47c, 0x806c694, 0x806d2a4, 0x806d888, 0x80670d6, 0x80532a8, 0x8067248, 0x8067d6c,
        0x806b354, 0x8071a3c, 0x806c190)
# name: (settings byte, width, mask or None for the whole field, two values)
DIFF = {"HR 16": (0x57f, 1, None, (0, 1)), "HR 64": (0x58c, 1, None, (100, 20)), "HR 120 b0": (0x6cc, 1, 1, (0, 1)),
        "HR 120 b4-5": (0x6cc, 1, 0x30, (0, 0x10)), "HR 120 b6": (0x6cc, 1, 0x40, (0, 0x40)), "HR 120 b7": (0x6cc, 1, 0x80, (0, 0x80)),
        "HR 185": (0x61a, 2, None, (0, 2400)), "HR 225": (0x682, 2, None, (0, 500)), "HR 234": (0x6d6, 2, None, (0, 50)),
        "HR 253": (0x6ec, 1, None, (5, 80)), "HR 254": (0x6ea, 2, None, (20, 100)), "HR 21 b2": (0x580, 2, 4, (0, 4)),
        "HR 179 b1": (0x63a, 2, 2, (0, 2)), "HR 179 b2": (0x63a, 2, 4, (0, 4)), "HR 179 b3": (0x63a, 2, 8, (0, 8)),
        "HR 227 (control)": (0x6d2, 1, None, (101, 60)), "HR 179 b7 (control)": (0x63a, 2, 0x80, (0, 0x80))}


def diff_job(name, runs=100):
    s, _, load, frame, _ = rated_rig()
    load()
    snap = s.snapshot()
    off, width, mask, vals = DIFF[name]
    addr, put = 0x2000d000 + off, s.uc.mem_write
    ram, frames, errors = {}, {}, 0
    windows = (bytes((0, 0, 23, 59)), bytes(4), bytes((8, 0, 16, 0)))
    for seed in range(runs):
        got = []
        for val in vals:
            s.restore(snap)
            r = random.Random(seed)
            soc, volt = r.choice((5, 15, 30, 55, 70, 95, 100)), r.choice((760, 850, 950, 1005, 1100))
            put(0x2000eb70, bytes([soc]))
            put(0x2000e9f0, struct.pack("<H", volt))
            put(0x2000e668, bytes((r.randrange(60), r.randrange(60), r.randrange(24))))
            put(0x2000eb95, bytes([r.randrange(2)]))
            put(0x2000eb6b, bytes([r.choice((0, 4, 8, 0x10, 0x14, 0x20, 0x28, 0x40, 0x88))]))
            put(0x2000e82c, struct.pack("<III", r.randrange(60000), 0, 0))
            put(0x2000ea66, bytes((r.choice((0, 0, 0, 8, 0x20)), 0)))
            sw = struct.unpack("<H", s.rbytes(0x2000d63a, 2))[0]
            for b in (7, 8, 9, 10, 11, 13):
                sw = sw & ~(1 << b) | r.randrange(2) << b
            put(0x2000d63a, struct.pack("<H", sw))
            en = struct.unpack("<H", s.rbytes(0x2000d580, 2))[0] | r.choice((0, 0x80, 0x400, 0xc80))
            put(0x2000d580, struct.pack("<H", en))
            put(0x2000d571, bytes([r.choice((1, 2, 2))]))
            put(0x2000e8b4, struct.pack("<I", 180000))
            k = r.randrange(3)
            put(0x2000d6a5, windows[k] + windows[(k + 1) % 3])
            put(0x2000d590, windows[k])
            put(0x2000d6cc, bytes([r.choice((0, 2, 4, 6, 8, 10)) | r.choice((0, 0xf1))]))
            put(0x2000d68a, bytes((r.choice((20, 60)), r.choice((30, 90)))))
            if mask:
                val |= int.from_bytes(s.rbytes(addr, width), "little") & ~mask
            put(addr, val.to_bytes(width, "little"))
            for _ in range(2):
                for f in LOOP:
                    try:
                        s.call(f, ())
                    except Exception:                               # noqa: BLE001 - counted and printed
                        errors += 1
                s.call(0x08067568, (soc, volt))
            got.append((bytes(s.rbytes(0x20000000, 0xf000)), [frame(t) for t in range(9)]))
        (ra, fa), (rb, fb) = got
        for i in range(0xf000):
            if ra[i] != rb[i] and not off <= i - 0xd000 < off + width:
                ram[i] = ram.get(i, 0) + 1
        for t in range(9):
            for i in range(64):
                if fa[t][i] != fb[t][i]:
                    frames[t, i] = frames.get((t, i), 0) + 1
    return "  %-20s RAM bytes changed: %s; frame bytes (block, offset): %s; emulator errors %d" % (
        name, " ".join("0x%08x" % (0x20000000 + i) for i in sorted(ram)[:8]) or "none", sorted(frames) or "none", errors)


def cmd_unused(_):
    from multiprocessing import Pool
    print("100 random states each. A setting that is only copied to the DSP shows a frame byte and no RAM.")
    with Pool(min(4, os.cpu_count() or 1)) as p:
        for line in p.imap(diff_job, DIFF):
            print(line, flush=True)


def cmd_inputs(_):
    """Input registers the ARM works out itself, each from the same routine the main loop calls."""
    from xr60_dsp import arm
    w = arm()
    s, s0, cur = w.sim, w.snap, w.bank()
    p8 = lambda a, v: s.uc.mem_write(a, bytes([v]))
    p16 = lambda a, v: s.uc.mem_write(a, struct.pack("<H", v))
    p32 = lambda a, v: s.uc.mem_write(a, struct.pack("<i", v))
    byte = lambda a: s.rbytes(a, 1)[0]

    def start(*regs):
        w.snap = s0
        for r, v in regs:
            if w.write(r, v)["exception"] is not None:
                sys.exit("HR %d refused %d" % (r, v))
            w.snap = s.snapshot()
        s.restore(w.snap)

    code = byte(0x2000d570)
    for state in (0, 4):
        took = []
        for g in range(32):
            s.restore(s0)
            p8(0x2000d570, code & 0xe0 | g), p8(STATE, state)
            w.snap = s.snapshot()
            if w.write(98, 1)["exception"] is None and w.bank("ir")[71] & 15 == 1:
                took.append(g)
        print("state 0x%02x: HR 98 = 1 is accepted and shows in IR 71 bits 0-3 for grid types %s" % (state, took))
    for trip in (60, 200):
        # grid type 8, on grid at 230.0 V, 50.00 Hz; every trip is followed by a reconnect
        s.restore(s0)
        p8(0x2000d570, code & 0xe0 | 8)
        p8(0x2000eb8a, 1)
        last, off = None, 0
        print("auto-test, unit trips after %d ms: call, IR 71 (hex), IR 72-75" % trip)
        for k in range(20000):
            p8(STATE, 0 if off else 4)
            off = max(off - 1, 0)
            p16(0x2000ea00, 2300), p16(0x2000ea14, 5000), p16(0x2000ea46, trip)
            s.call(0x0806c190, ())
            now = byte(0x2000eb8a), byte(0x2000eb8b), byte(0x2000eb8c)
            if now[2] in (2, 3, 4) and now != last:
                off = 200 if now[1] == 8 else 3       # the last reconnect outlasts the 101-call end timer
            if now != last:
                b = w.bank("ir")
                print("  %5d  %04x  %s" % (k, b[71], list(b[72:76])))
                last = now
            if not now[0] or (now[2] == 2 and trip == 200):
                break

    def parse(state, gen=0, tag=0, off=None, v=0):
        p8(STATE, state), p8(0x2000eb6d, state), p8(0x2000eb95, gen)
        f = bytearray(0x60)
        f[0] = tag
        if off:
            f[off:off + 4] = struct.pack(">i", v)
        s.uc.mem_write(FRAME, bytes(f))
        s.call(TAGS, (0,))

    for split in (0, 8):
        for state in (0x40, 4):
            start()
            p8(0x2000d572, byte(0x2000d572) & ~8 | split)
            # volts L1, L2, total; amps L1, L2
            for a, v in ((0x2000ea10, 1200), (0x2000ea12, 1180), (0x2000ea0e, 2380), (0x2000ea08, 1000), (0x2000ea0a, 500)):
                p16(a, v)
            parse(state)
            total = struct.unpack("<i", s.rbytes(0x2000e80c, 4))[0] / 10
            b = w.bank("ir")
            print("%s, state 0x%02x, 120.0 V x 10.00 A and 118.0 V x 5.00 A (238.0 V in all): IR 131 = %d, IR 132 = %d, total %.0f VA" % (
                "split phase" if split else "single phase", state, b[131], b[132], total))
    for state, gen in ((4, 0), (4, 1), (0x40, 0)):
        start()
        p16(0x2000ea14, 5987), p16(0x2000ea16, 5555)
        parse(state, gen)
        b = w.bank("ir")
        print("state 0x%02x, AC source %s: IR 15 = %d, IR 122 = %d, IR 23 = %d (HR 91 = %d)" % (
            state, ("grid", "generator")[gen], b[15], b[122], b[23], cur[91]))
    for bit, name in ((None, "neither"), (11, "AC couple, HR 179 b11"), (13, "smart load, HR 179 b13")):
        for watts in (1340, 1360, 20000, -1340, -1360, -20000):
            start(*([] if bit is None else [(179, cur[179] | 1 << bit)]))
            p16(0x2000e9c0, 0x20)
            parse(4, 0, 2, 23, watts)
            s.call(0x0805fab8, ())
            for f in (0x0806a87c, 0x0806aa5c):
                s.call(f, ())
            b = w.bank("ir")
            print("%s, generator port %+.1f W: IR 77 bits 1-4 = %s, IR 123 = %d, IR 153 = %d, IR 232 = %d" % (
                name, watts / 10, " ".join(str(b[77] >> i & 1) for i in range(1, 5)), b[123], b[153], b[232]))
    for state in (0, 2, 4, 0x40):
        start()
        p8(STATE, state)
        a = w.bank("ir")[69]
        for _ in range(20):
            s.call(0x08067d6c, ())
        print("state 0x%02x, 20 half-second ticks: IR 69 +%d" % (state, w.bank("ir")[69] - a))
    for role in range(4):
        start()
        p8(0x2000d664, byte(0x2000d664) & ~0x30 | role << 4)
        print("system type (HR 112) byte = %d: HR 112 = %d, IR 113 bits 0-1 = %d" % (role, w.bank()[112], w.bank("ir")[113] & 3))
    temps = {64: 0x2000ea2c, 65: 0x2000ea28, 66: 0x2000ea2a, 108: 0x2000ea2e}
    for r, a in temps.items():
        o = []
        for t in (740, 749, 750, 800, 900):
            start()
            p8(STATE, 4)
            for q in temps.values():
                p16(q, 250)
            p16(a, t)
            s.call(0x0806d2a4, ())
            o.append("%.1f C -> %d %%" % (t / 10, byte(0x2000eb46)))
        print("fan with only IR %d warm: %s" % (r, ", ".join(o)))
    for view in (0, 1):
        start()
        for a in range(0x2000e4c0, 0x2000e600, 2):
            p16(a, a & 0xffff)
        p8(0x2000eb9f, view)
        b = w.bank("ir")
        print("debug view %d: %s" % (view, ", ".join("IR %d = 0x2000%x" % (i, b[i]) for i in range(170, 240) if 0xe4c0 <= b[i] < 0xe600)))


def main():
    args = sys.argv[1:]
    cmds = {"can": cmd_can, "dsp": cmd_dsp, "power": cmd_power, "energy": cmd_energy, "settings": cmd_settings,
            "faults": cmd_faults, "scales": cmd_scales, "sochold": cmd_sochold,
            "armonly": cmd_armonly, "unused": cmd_unused, "inputs": cmd_inputs}
    if not args or args[0] not in cmds:
        sys.exit(__doc__)
    cmds[args[0]]([int(a) for a in args[1:]])


if __name__ == "__main__":
    main()
