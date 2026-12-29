#!/usr/bin/env python3
"""XR 60: highest accepted HR 66, 74, 82, 103 for each rated-power code, on App 0x06, 0x07 and 0x08 (the limit setup of each image alone, then its write code).
    xr_rating.py [CODE ...]"""
import sys
import vlab as V
for part in ("eg40259", "eg40266", "eg40277"):
    w = V.World(part)
    cfg = {6: 0x2000C630, 7: 0x2000D570, 8: 0x2000D590}[w.ver]
    code_at, setup = w.at(0x2000EBB7, "eg40266"), w.at(0x08021A38, "eg40266")
    s = w.snap()
    print("==", w.tag(), "code at %08x, setup %08x" % (code_at, setup))
    for code in [int(x) for x in sys.argv[1:]] or range(16):
        w.back(s)
        w.w(cfg, w.r(cfg) & 0x1F | (code & 7) << 5)
        w.w(cfg + 3, w.r(cfg + 3) & 0xFE | code >> 3)
        w.w(code_at, code)
        w.call(setup)
        w.w(code_at, code)
        out = []
        for reg in (66, 74, 82, 103):
            lo, hi, k = 0, 4096, w.ram()
            while hi - lo > 1:
                m = (lo + hi) // 2
                w.uc.mem_write(V.L.RAM, k)
                lo, hi = (m, hi) if w.write(reg, m) else (lo, m)
            w.uc.mem_write(V.L.RAM, k)
            out.append(lo)
        print("  code", code, "HR 66, 74, 82, 103 up to", out, flush=True)
