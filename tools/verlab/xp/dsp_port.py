#!/usr/bin/env python3
"""6000XP DSP 0x0E and 0x11: is the generator port's relay closed while the grid relay is? The relay routine alone (3f4551 / 3f440c), called with (1, 1) = to the
grid, for HR 179 b13, b15, b11 (word 9b45 bits 0, 1, 7) and HR 21 b15 (word 9b44 bit 0); read from the pin's set / clear registers.   dsp_port.py"""
import dlab
for img, fn in (("xxxx0E", 0x3F4551), ("xxxx11", 0x3F440C)):
    d = dlab.D(img)
    print("==", img)
    for name, w45 in (("neither", 0), ("Smart Load", 1), ("Smart Load, b15", 3), ("AC couple", 0x80)):
        row = []
        for feed in (0, 1):
            d.back()
            d.w(0x9B45, w45)
            d.w(0x9B44, feed)
            d.w(0x6FCA, 0)
            d.w(0x6FCC, 0)
            d.call(fn, al=1, ah=1)
            row.append({(1, 0): "closed", (0, 1): "open"}[d.r(0x6FCA) & 1, d.r(0x6FCC) & 1] + ", flag %d" % (d.r(0x9B06) >> 3 & 1))
        print("  %-16s HR 21 b15 = 0: %s; = 1: %s" % (name, *row), flush=True)
    d.back()
    d.w(0x6FCA, 0)
    d.call(fn, al=2, ah=1)
    print("   control, called for the generator: pin set", d.r(0x6FCA) & 1)
    d.close()
