#!/usr/bin/env python3
"""6000XP DSP 0x0D and 0x0E: from which place of the settings frame HR 226 b2 (external CT) and b4 act: only one of the two words set by hand, the two
routines that read them alone.    dsp_ext.py"""
import dlab
for img, setup, flag, f4, second in (("xxxx0D", 0x3F0CDF, 0x9B26, 0x3F3BCA, 0x9B45), ("xxxx0E", 0x3F1426, 0x9B28, 0x3F4531, 0x9B46)):
    d = dlab.D(img)
    for name, w in (("neither", ()), ("offset 0x1b only", ((0x9B44, 0xC00),)), ("offset 0x28 only", ((second, 0x14),))):
        d.back()
        for a, v in w:
            d.w(a, v)
        d.w(0x9B14, 1)
        d.call(setup)
        b2 = d.r(flag) >> 2 & 1
        before = d.r(0x9600, 0x400) + d.r(0x9A00, 0x400) + d.r(0x6FC0, 0x20)
        d.w(0x9B10 if img == "xxxx0D" else 0x9B0B, 2)
        d.call(f4, al=1)
        after = d.r(0x9600, 0x400) + d.r(0x9A00, 0x400) + d.r(0x6FC0, 0x20)
        ch = [("%x" % (0x9600 + i if i < 0x800 else 0x6FC0 + i - 0x800), "%x" % y) for i, (x, y) in enumerate(zip(before, after)) if x != y]
        print(img, name, "-> external CT", b2, "| b4 routine writes", ch, flush=True)
    d.close()
