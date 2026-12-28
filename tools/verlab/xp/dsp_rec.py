#!/usr/bin/env python3
"""Which bytes of a data record a DSP image fills: its record builder alone, RAM filled with random words, 6 times; an offset counts when its byte changes.
    dsp_rec.py RECORD IMG BUILDER LO HI [...]     (LO-HI: RAM to fill)"""
import random
import sys
import dlab
rec, a = int(sys.argv[1]), sys.argv[2:]
for img, fn, lo, hi in zip(a[::4], a[1::4], a[2::4], a[3::4]):
    fn, lo, hi = (int(x, 16) for x in (fn, lo, hi))
    d = dlab.D(img)
    rnd = random.Random(3)
    got = []
    for _ in range(6):
        d.back()
        for x in range(lo, hi, 64):
            d.w(x, *[rnd.randrange(65536) for _ in range(min(64, hi - x))])
        d.w(0xA800 if hi <= 0xA000 else 0xC800, *[0xEE] * 64)
        d.call(fn, al=0, ah=rec, xar4=0xA800 if hi <= 0xA000 else 0xC800, limit=60000)
        got.append(d.r(0xA800 if hi <= 0xA000 else 0xC800, 0x34))
    print(img, "record", rec, "bytes that follow the RAM:", " ".join("%02x" % i for i in range(0x34) if len({g[i] for g in got}) > 1), "| constant:", {"%02x" % i: "%x" % got[0][i] for i in range(0x34) if len({g[i] for g in got}) == 1 and got[0][i] != 0xEE},
          "| not written:", " ".join("%02x" % i for i in range(0x34) if all(g[i] == 0xEE for g in got)), flush=True)
    d.close()
