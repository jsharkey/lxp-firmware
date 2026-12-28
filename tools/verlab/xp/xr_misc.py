#!/usr/bin/env python3
"""XR 60, App 0x06 against 0x07: IR 236-239 (FCAA letters / grid type flag), 233-235, 240-241 and HR 1019, 0-1.   xr_misc.py
DSP frames are handed to each image's own DSP parser alone (06: 08018a3c, 07: 080197b0); registers through the read code."""
import random
import vlab as V
P = {6: (0x08018A3C, 0x2000D688, 0x2000C630, 0x2000DD64), 7: (0x080197B0, 0x2000E470, 0x2000D570, 0x2000EB56)}
for part in ("eg40259", "eg40266"):
    w = V.World(part)
    fn, buf, cfg, flag = P[w.ver]
    print("==", w.tag())
    s = w.snap()
    f = bytes([0] + list(range(1, 13)) + list(b"FCAA") + [0] * 16)
    w.uc.mem_write(w.r(buf, 4) if False else buf, f)
    w.call(fn, 0, 0, 0, 0)
    print("  after a version record with FCAA: IR 236-239 =", w.ir(236, 237, 238, 239))
    for have in (0, 1):
        for typ in (0, 1, 2):
            w.back(s)
            w.w(cfg + 0xB5, have)
            w.uc.mem_write(buf, bytes([4] + [0] * 0x1A + [typ] + [0] * 8))
            before = w.ir(237)
            w.call(fn, 0, 0, 0, 0)
            print("  setting %d, DSP reports type %d: setting -> %d, IR 237 %s -> %s, IR 236, 239 = %s" % (have, typ, w.r(cfg + 0xB5), before, w.ir(237), w.ir(236, 239)))
    w.back(s)
    keep = w.ram()
    rnd = random.Random(5)
    got = {}
    print("  HR 1019 =", w.hr(1019), "write 7:", w.write(1019, 7), w.hr(1019))
