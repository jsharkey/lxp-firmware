#!/usr/bin/env python3
"""
What decides whether HR 226 bit 10 (GridBOSS) stays on: the brand code (HR 19 bits 9-12, settings + 0x14d) or the parallel role? (read-only RE tool)

    REGVER_DIR=... python3 brand.py [PART ...]

Every brand code 0-7 with the DSP reporting one unit; then every role byte (record 4 byte 0x16, 0-0xF0) and 1 or 3 units with brand 0. Control: DSP version 0x1C, nothing may stay.
"""
import sys

import scen
import verlab as V


def go(w, base, brand, dsp=0x1E, **kw):
    w.back(base)
    w.w(w.settings + 0x14D, brand)
    w.feed(scen.frames(dict(dsp=dsp, **kw)), state=4)
    w.run(700)
    w.write(226, 0x480)
    return w.hr(226) >> 10 & 1, w.hr(19) >> 9 & 15


if __name__ == "__main__":
    for p in sys.argv[1:] or ["eg40133", "lux1452"]:
        w = V.World(p)
        b = w.snap()
        print(V.ver(p), "brand code: (bit stays, HR 19 b9-12)", {c: go(w, b, c) for c in range(8)}, "DSP 0x1C", go(w, b, 0, dsp=0x1C)[0])
        print("   brand 0, role byte/units: bit stays", {"%02x/%d" % (r, u): go(w, b, 0, role=r, units=u)[0] for r in (0, 0x10, 0x20, 0x40, 0x80) for u in (1, 3)},
              "master flag, 3 units", go(w, b, 0, f4=scen.MASTER, units=3)[0], flush=True)
