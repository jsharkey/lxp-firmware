#!/usr/bin/env python3
"""6000XP DSP routines alone, words set by hand, the same on each side.    dsp_6k.py dead | bit10 | fault | gen
dead:  small negative load power near 0 (IR 26-27) with and without AC couple (HR 179 b11), 0x0D and 0x0E
bit10: IR 14 bit 10 for HR 0 b0-4, HR 179 b8, b11, b13 and the generator input bits, 0x0D, 0x0E, 0x11
fault: IR 61 bit 3 for each bit of IR 6, 0x0D and 0x0E
gen:   generator present flags with 240 V on the port, with and without Smart Load / AC couple, 0x0D and 0x0E"""
import itertools
import sys
import dlab
what = sys.argv[1]
if what == "dead":
    a = dlab.amap("xxxx0E", 0x3F1C62, "xxxx0D", 0x3F1419)
    for img, fn, m in (("xxxx0D", 0x3F1419, a), ("xxxx0E", 0x3F1C62, {k: k for k in a})):
        d = dlab.D(img)
        for b11 in (0, 0x80):
            row = []
            for p in (-150, -190, -210, -400, -600, 150):
                d.back()
                d.w(m[0x9B22], 0x4040)
                if img == "xxxx0E":
                    d.w(0x9B45, b11)
                d.w(m[0x9878], 100)
                d.w(m[0x9CA5], 0x1000)            # battery running the unit: only the 20 W band is left then
                d.w(m[0x9CCD], 1)
                for _ in range(8):
                    d.wl(m[0x97C8], p)
                    d.call(fn, limit=60000)
                x = d.rl(m[0x981C])
                row.append((p, x - (1 << 32) if x >> 31 else x))
            print(img, "HR 179 b11 =", b11 >> 7, "on grid, power in 0.1 W -> shown:", row, flush=True)
        d.close()
elif what == "bit10":
    for img, fn, w14 in (("xxxx0D", 0x3F0A5A, 0x9C8A), ("xxxx0E", 0x3F11A0, 0x9CA5), ("xxxx11", 0x3F12D4, 0x9CA5)):
        d = dlab.D(img)
        print("==", img)
        for code, start, (name, w44, w45) in itertools.product((1, 2), (0, 0x400), (("none", 0, 0), ("b8", 0x8000, 0), ("b13", 0, 1), ("b11", 0, 0x80))):
            row = []
            for g42, g8 in ((0, 0), (0x2000, 0), (0, 0x40), (0x2000, 0x40)):
                d.back()
                d.w(0x9B40, code)
                d.w(0x9B44, w44)
                if img != "xxxx0D":
                    d.w(0x9B45, w45)
                d.w(0x9B42, g42)
                d.w(0x9CC8, g8)
                d.w(0x9B14, 0x8001)
                d.w(w14, 0x800 | start)
                d.call(fn)
                row.append(d.r(w14) >> 10 & 1)
            print("  HR 0 b0-4 = %d, bit before %d, HR 179 %-4s -> bit 10 for generator bits (off, b42, cc8, both): %s" % (code, start >> 10, name, row), flush=True)
        d.close()
elif what == "fault":
    for img, fn in (("xxxx0D", 0x3EF2BC), ("xxxx0E", 0x3EF95F)):
        m = dlab.amap("xxxx0E", 0x3EF95F, img, fn)
        d = dlab.D(img)
        row = []
        base = m[0x9B24]
        for b in range(8):
            d.back()
            d.w(m[0x997A], 1 << b)
            before = d.r(base, 4)
            for _ in range(30):
                d.w(m[0x9BF4], 0)
                d.call(fn)
            row.append((b, [("%x" % (base + i), hex(y)) for i, (x, y) in enumerate(zip(before, d.r(base, 4))) if x != y]))
        print(img, "trip detail bit -> fault words", row, flush=True)
        d.close()
else:
    FREQ = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0x97EB
    a = dlab.amap("xxxx0E", 0x3ECF45, "xxxx0D", 0x3ECD0A)
    for img, fn, m in (("xxxx0D", 0x3ECD0A, a), ("xxxx0E", 0x3ECF45, {k: k for k in a})):
        d = dlab.D(img)
        for name, w in (("off", 0), ("Smart Load", 1), ("AC couple", 0x80)):
            d.back()
            if img == "xxxx0E":
                d.w(0x9B45, w)
            elif w:
                continue
            d.w(0x9B14, 2)
            for x in (0x97CD, 0x97EB, 0x97DC, 0x97DD, 0x97DE):    # port and leg voltages, 240 and 120 V, both images' words
                d.w(x, 1200 if x in (0x97DD, 0x97DE) else 2400)
            d.w(0x97EB, 6000)                      # port frequency (0x0E); 0x0D has it at the same place or takes the voltage alone
            if img == "xxxx0D":
                d.w(FREQ, 6000)
            for lo, hi in ((0x9A86, 0x9A87), (0x9A42, 0x9A82)):
                d.w(lo, 1000)
                d.w(hi, 3000)
            d.w(0x9B22, 0x4040)
            d.w(0x9B20, 0x4040)
            for _ in range(200):
                d.call(fn, limit=60000)
            print(img, name, "generator flags %04x, status words %04x %04x" % (d.r(m[0x9AC7]), d.r(m[0x9A9A]), d.r(m[0x9A9B])), flush=True)
        d.close()
