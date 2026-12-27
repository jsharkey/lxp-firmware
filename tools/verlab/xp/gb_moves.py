#!/usr/bin/env python3
"""
GridBOSS: which input register follows which input, on App 0x11, 0x13, 0x14 and 0x16 (read-only RE tool).

    . env.sh; python3 gb_moves.py [TRIALS]

Each trial gives every version the same random inputs: CAN frames from an inverter (the image's own handlers), grid and generator samples, voltages,
currents, relay conditions, the processor's status register at 40011408. Then the image's own loops run, and IR 0-170 and 500-601 are read through its
dispatcher. A register's answers over all trials are its fingerprint; it is compared with 0x16's at the number that data/versions claims. "-" = no answer.
Controls: IR 124-130 (never moved) must match themselves; the neighbouring register must not match, or the line says so.
"""
import random
import struct
import sys

from gb11 import Unit, final

KEYS = ("samp_grid", "samp_gen")


def trial(g, seed):
    q = random.Random(seed)
    g.reset()
    for _ in range(12):
        ident = q.randrange(16) << 20 | q.randrange(1, 3) << 16 | 0x1000
        g.can(q.choice(("canset", "canrx")), ident, [q.randrange(256) for _ in range(8)])
    g.can("canrx", 0x00010000, [q.choice((4, 0x14, 1, 3)), q.randrange(256)])
    g.can("canset", 0x00110000, [q.randrange(256), q.randrange(256)])
    g.can("canset", 0x00111000, [0, 2])
    g.can("canset", 0x00411000, [q.randrange(4), 0, 8, 2, q.randrange(5, 100)])
    g.w("link", q.randrange(2))
    for n in ("fgrid", "fgen"):
        g.w(n, q.choice((4500, 4900, 5000, 5100, 5500, 5900, 6000, 6100, 6500)), 2)
    g.w("warm", 1)
    g.run("fg", n=11)
    g.run("fgen", n=11)
    v = q.randrange(2150, 2600)
    for a, x in (("vgrid", v), ("vg_l1", v // 2), ("vg_l2", v // 2), ("vgen", q.randrange(2000, 2600))):
        g.w(a, x, 2)
    g.run("volt", n=q.randrange(300, 900))
    for n in KEYS:
        g.w(n, q.randrange(-3000, 3000), 2)
    for k in range(q.randrange(1, 330)):
        for n in KEYS:
            g.w(n, q.choice((0, 1500, 3000, -3000)), 2)
        g.run("signal")
    for n in ("grid_lost", "gen_lost", "grid_volt_bad", "gen_bad", "locked_grid", "locked_gen", "open_all", "switching"):
        g.w(n, int(q.random() < 0.3))
    if q.random() < 0.4:                                   # a usable generator and no grid: the source becomes 2
        for n, x in (("no_gen", 0), ("no_grid", 0), ("switching", 0), ("gen_ctl+1", 0), ("gen_bad", 0), ("gen_lost", 0), ("grid_lost", 1), ("src", 1)):
            g.w(n, x)
    g.wr(20, 0)
    std = q.choice(((203, 0), (203, 1), (203, 2), (205, 1), (91, 5000), (91, 6000)))
    g.wr(*std)
    g.w("set0+569", q.randrange(2))                        # HR 91's cell, 50 or 60 Hz
    g.wr(226, 1)
    if q.random() < 0.5:
        for n, x, k in (("src", 2, 1), ("open_all", 0, 1), ("grid_lost", 1, 1), ("vgen", 2400, 2), ("fgen", 6000, 2)):
            g.w(n, x, k)
        g.task(300)
    if q.random() < 0.5:
        amp = q.randrange(300, 1200)
        g.w("sample_phase", 0)
        for d in (amp, amp - q.randrange(200)):
            for k in range(14):
                g.w("adc+%d" % (2 * k), 0x77F + (d if k == 1 else 0), 2)
            g.run("sample")
    if q.random() < 0.3:
        g.w("change", 0)
        g.w("vups", 0, 2)
        g.w("relbits", 0)
    mode, req = q.choice(((0x55, "sl_req"), (0xAA, "ac_req"), (0, "sl_req")))
    g.w("setB+178", mode)
    g.w(req, 0xF0 | q.randrange(16) if mode == 0xAA else q.randrange(16))
    g.run("select")
    g.run("isr", n=640)
    g.run("gen", n=q.randrange(1, 4))
    g.words()
    g.w("timer", q.randrange(2000, 9000), 2)
    g.sim.uc.mem_write(0x40011408, struct.pack("<I", q.randrange(1 << 16)))
    g.words()
    out = {}
    for lo, hi in ((0, 120), (120, 171), (500, 602)):
        for r in range(lo, hi):
            out[r] = g.raw(r)
    return out


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    prints = {}
    for ver in ("11", "13", "14", "16"):
        g = Unit(ver)
        rows = [trial(g, s) for s in range(n)]
        prints[ver] = {r: tuple(x[r] for x in rows) for r in rows[0]}
    for r in list(range(120, 131)) + list(range(500, 520)) + list(range(555, 600)):
        line = []
        for ver in ("11", "13", "14", "16"):
            p, at = prints[ver], final(ver, r)
            want = prints["16"][r]
            got = p.get(at)
            bits = 0
            for x, y in zip(want, got):
                bits |= (x or 0) ^ (y or 0)
            same = "-" if set(got) == {0xEEEE} else "=" if not bits else "bits %04x differ" % bits
            others = [k for k, x in p.items() if x == want and k != at] if len(set(want)) > 2 else []
            line.append("0x%s IR %d %s%s" % (ver, at, same, " also at %s" % others if others else ""))
        shift = sum(prints["16"][r] == prints["13"].get(final("13", r) + d) for d in (-1, 1))
        print("%d: %d values; %s%s" % (r, len(set(prints["16"][r])), "; ".join(line), "; NEIGHBOUR EQUAL TOO" if shift and len(set(prints["16"][r])) > 1 else ""), flush=True)
