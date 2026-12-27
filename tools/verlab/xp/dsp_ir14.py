#!/usr/bin/env python3
"""IR 14 bits 13, 14 on 6000XP DSP 0x0D and 0x0E, bit routine alone: battery ready, no grid and no generator, word 9cc8 bit 9 (AC couple running) off and on;
and with the grid, the generator (words of 9b42) as controls.    dsp_ir14.py
dsp_ir14.py xx06: 12000XP bit 10 on xx06 and xx07 for HR 0 b0-4 = 1, 2 and the generator input bits"""
import sys
import dlab
if len(sys.argv) > 1:
    for img, fn, w14, w8 in (("lux1148", 0x9B54F, 0xB1C0, 0xB200), ("lux1186", 0x9DB09, 0xB200, 0xB240)):
        d = dlab.D(img)
        for code in (1, 2):
            for start in (0, 0x400):
                row = []
                for g, c8 in ((0, 0), (0x2000, 0), (0, 0x40), (0x2000, 0x40)):
                    d.back()
                    d.w(0xAD50, 0x8001)
                    d.w(0xAD80, code)
                    d.w(0xAD82, g)
                    d.w(w8, c8)
                    d.w(w14, 0x800 | start)
                    d.call(fn)
                    row.append(d.r(w14) >> 10 & 1)
                print(img, "HR 0 b0-4 =", code, "bit before", start >> 10, "-> bit 10 for (off, ad82 b13, status b6, both):", row, flush=True)
        d.close()
    sys.exit()
for img, fn, w14 in (("xxxx0D", 0x3F04FF, 0x9C8A), ("xxxx0E", 0x3F0C1C, 0x9CA5)):
    d = dlab.D(img)
    for name, c8, g in (("nothing", 0, 0), ("AC couple running", 0x200, 0), ("grid", 0, 8), ("generator", 0, 0x2000)):
        d.back()
        d.w(0x9B14, 0x800)
        d.w(0x9B40, 0x200)
        d.w(0x9B15, 0x100)
        d.w(0x9CC8, c8)
        d.w(0x9B42, g)
        d.w(w14, 0)
        d.call(fn)
        v = d.r(w14)
        print(img, name, "-> bits 12, 13, 14 =", v >> 12 & 1, v >> 13 & 1, v >> 14 & 1, flush=True)
    d.close()
