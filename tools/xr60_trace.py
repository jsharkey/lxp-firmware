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


def main():
    args = sys.argv[1:]
    cmds = {"can": cmd_can, "dsp": cmd_dsp, "power": cmd_power, "energy": cmd_energy}
    if not args or args[0] not in cmds:
        sys.exit(__doc__)
    cmds[args[0]]([int(a) for a in args[1:]])


if __name__ == "__main__":
    main()
