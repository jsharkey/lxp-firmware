#!/usr/bin/env python3
"""12000XP DSP routines alone, words set by hand.    dsp_12k.py pv | dead
pv:   HR 20 (xx06 96bb7, xx07 96da4): lower limit of the PV regulator for an input of 300.0 and 350.0 V and each input source code
dead: IR 581 (xx07 9b9df, xx08 9ba04): the word for a mean of N raw per sample period"""
import sys
import dlab
if sys.argv[1] == "pv":
    REF, FN = "lux1148", {"lux1148": 0x96BB7, "lux1186": 0x96DA4}
    for img, fn in FN.items():
        m = dlab.amap(REF, FN[REF], img, fn)
        src, st, hi1, hi2, v1, v2, lo1, lo2 = (m[x] for x in (0xAD8B, 0xAD64, 0xAFEE, 0xB00C, 0xAB40, 0xAB41, 0xAFEB, 0xB009))
        d = dlab.D(img)
        print("==", img)
        for code in range(5):
            d.back()
            d.w(src, code)
            d.w(v1, 3000)
            d.w(v2, 3500)
            for _ in range(40):
                d.call(fn)
            print("   source code", code, "inputs 300.0, 350.0 V: limits", d.r(lo1), d.r(lo2), "highest", d.r(hi1), d.r(hi2), flush=True)
        d.close()
else:
    for img, fn, st in (("lux1186", 0x9B9DF, 0xAD50), ("lux1376", 0x9BA04, 0xAD54)):
        d = dlab.D(img)
        row = []
        for p in list(range(0, 121, 5)) + [49, 50, 51, 84, 85, 86, 500]:
            d.back()
            d.w(st, 8)
            d.w(0xA802, 100)                      # samples in the period
            d.w(0xAB46, 100)
            d.w(0xAB48, 1000)
            d.w(0xB243, 0)
            d.wl(0xA9A8, -p * 100)
            d.wl(0xA9A4, -p * 100)
            d.call(fn, limit=60000)
            row.append((p, d.r(0xABD6)))
        print("==", img, "raw: shown", sorted(row), flush=True)
        d.close()
