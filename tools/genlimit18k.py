#!/usr/bin/env python3
"""18kPV (FAAB-1Bxx) HR 177 GenRatePower: the unit, from the ARM's own arithmetic.

The generator over-limit check sub_08012fec compares the GEN-port power
u32 0x20009858 (IR 123's RAM, 0.1 W) with HR 177 x 1000 + 5000 while the AC input is a
generator (0x20009b25 = 1). Over the limit for 3001 calls in a row sets bit 2 of
0x20009619, which is warning bit 10 (IR 62), `AC over load`. This writes HR 177, pre-loads the call counter (0x200099b0) with 3000, and
bisects the lowest power that sets the bit. If HR 177 is 0.1 kW, the threshold is
HR 177 x 100 W + 500 W. No LCD file is involved.

Read-only; needs unicorn and reference/FAAB-1Bxx_20240528_App.bin (or LXP_FACTORY_IMAGE).

Usage:  python3 tools/genlimit18k.py [HR177 value ...]
        python3 tools/genlimit18k.py --time     # calls (20 ms each) until warning bit 10 sets / clears
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trace18k

CHECK, PGEN, AC_INPUT, COUNT, FLAGS = 0x08012fec, 0x20009858, 0x20009b25, 0x200099b0, 0x20009619


def trips(T, reg, raw):
    s = T.sim
    s.restore(T.snap)
    T._mb_write(177, reg)
    s.wbytes(AC_INPUT, b"\x01")
    s.wbytes(COUNT, (3000).to_bytes(2, "little"))
    s.wbytes(FLAGS, bytes([s.rbytes(FLAGS, 1)[0] & ~4]))
    s.wbytes(PGEN, raw.to_bytes(4, "little"))
    s.call(CHECK, ())
    return bool(s.rbytes(FLAGS, 1)[0] & 4)


def timing(T, reg=120):
    s = T.sim
    s.restore(T.snap)
    T._mb_write(177, reg)
    s.wbytes(AC_INPUT, b"\x01")

    def calls_until_change(watts, limit=3500):
        s.wbytes(PGEN, (watts * 10).to_bytes(4, "little"))
        was = s.rbytes(FLAGS, 1)[0] & 4
        for n in range(1, limit + 1):
            s.call(CHECK, ())
            if s.rbytes(FLAGS, 1)[0] & 4 != was:
                return f"warning {'clears' if was else 'sets'} on call {n}"
        return f"no change in {limit} calls"
    top = reg * 100 + 500
    for w in (top, top + 1, top):
        print(f"HR 177 = {reg}, generator {w} W: {calls_until_change(w)}")


def main():
    T = trace18k.Tracer(defaults=True)
    if sys.argv[1:] == ["--time"]:
        return timing(T)
    for reg in [int(a, 0) for a in sys.argv[1:]] or [0, 1, 60, 120, 150, 216]:
        lo, hi = 0, reg * 1000 + 100000
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (lo, mid) if trips(T, reg, mid) else (mid, hi)
        print(f"HR 177 = {reg}: highest power not flagged = {lo / 10:g} W")


if __name__ == "__main__":
    main()
