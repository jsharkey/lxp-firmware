#!/usr/bin/env python3
"""
The 18kPV's arc-fault board, part 2 (read-only RE tool): when does the App raise W001 (IR 62 b1), and what does HR 180 do on App 0x23-0x27?

    REGVER_DIR=... python3 afci2.py [PART ...]

W001: 45 s without a board, normal; with the factory-test variables behind HR 17 or HR 18 put to 1 in RAM; with bit 5 of the variable behind HR 170.
Control: HR 179 b12 off in the last case, no alarm. HR 180: 20 s of words 1011-1014 with HR 180 = 500 and = 2000; every RAM byte that ends up different.
"""
import sys

import afci
import scen
import uses as U
import verlab as V

for part in sys.argv[1:] or ("lux0661", "lux1313", "lux1319", "lux1356", "lux1398", "lux1452"):
    w = V.World(part)
    w.write(180, 500)
    w.bits(179, 0x1000)
    w.feed(scen.frames({}))
    base = w.snap()
    out = []
    v170 = U.hrbytes(w.name, 170)
    for what, reg, val, on in (("normal", None, 0, 1), ("HR 17 = 1", 17, 1, 1), ("HR 18 = 1", 18, 1, 1), ("HR 170 b5", 170, 0x20, 1), ("HR 17 = 1, HR 179 b12 off", 17, 1, 0)):
        w.back(base)
        w.rx[6] = []
        if reg:
            w.w(U.hrbytes(w.name, reg)[0], val)
        if not on:
            w.write(179, w.hr(179) & ~0x1000)
        w.run(45000)
        v = w.ir(6, 62)
        out.append("%s: IR 6 b7 %d, W001 %d" % (what, v[0] >> 7 & 1, v[1] >> 1 & 1))
    print(V.ver(part), "no board;", "; ".join(out), flush=True)
    ends = []
    for lim in (500, 2000):
        w.back(base)
        w.write(180, lim)
        w.rx[6] = []
        w.each = lambda x: x.rx.__setitem__(6, list(afci.board(afci.HIGH))) if x.t.tick % 100 == 0 and not x.rx.get(6) else None
        w.run(20000)
        ends.append((w.ram(), w.hr(180)))
        w.each = None
    skip = U.hrbytes(w.name, 180)
    print("   HR 180 = 500 / 2000 (reads %d / %d): RAM differs at" % (ends[0][1], ends[1][1]),
          ["%08x %02x %02x" % (V.L.RAM + i, a, b) for i, (a, b) in enumerate(zip(ends[0][0], ends[1][0])) if a != b and V.L.RAM + i not in skip][:12], flush=True)
