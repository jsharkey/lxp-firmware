#!/usr/bin/env python3
"""6000XP DSP: the low battery flags (record 0, IR 14 bits 1 and 2) against battery voltage, current and type; flag routine alone, words set by hand.
    dsp_lowbat.py xx0A xx0B ..."""
import sys
import dlab
REF, F = "xxxx11", 0x3F0E0E
FN = {"xx0A": 0x3F03DF, "xx0B": 0x3F03DF, "xx0C": 0x3F03DF, "xxxx0D": 0x3F05B8, "xxxx11": F}
NAMES = dict(typ=0x9B40, b120=0x9B00, w14=0x9CA5, load=0x972A, l162=0x9B4B, l100=0x9B4A, volt=0x96C1, soc=0x9CAB)
for img in sys.argv[1:]:
    m = dlab.amap(REF, F, img, FN[img])
    a = {k: m[v] for k, v in NAMES.items()}
    d = dlab.D(img)
    print("==", img, {k: "%x" % v for k, v in a.items()})
    for typ, name in ((1, "lead-acid"), (2, "lithium")):
        row = []
        for amps in (100, 300, 600):
            got = []
            for bit, lim in ((1, 440), (2, 420)):
                on = None
                for v in range(4600, 3600, -10):
                    d.back()
                    d.w(a["typ"], typ << 8)
                    d.w(a["b120"], 0)
                    d.w(a["l100"], 420)
                    d.w(a["l162"], 440)
                    d.w(a["load"], amps)
                    d.w(a["w14"], 1)
                    d.wl(a["volt"], v)
                    for _ in range(60):
                        d.call(FN[img])
                    if d.r(a["w14"]) & 6:
                        on = v if on is None else on
                        flags = d.r(a["w14"]) & 6
                        got.append((v, flags))
                        if flags == 6:
                            break
                break
            row.append((amps, got[0] if got else None, next((g for g in got if g[1] == 6), None)))
        print("  ", name, "(battery current raw, first flag at, both at):", row, flush=True)
    d.close()
