#!/usr/bin/env python3
"""GridBOSS: what IR 594, 595, 555, 556 and IR 578 bits 5, 6, 9 follow on each App, by their number there. gb_595.py"""
import struct
from gb11 import IMG, Unit, final
from gb_warn import world, VERS

for ver in VERS:
    g = Unit(ver)
    seen = {}
    for b in range(16):
        g.reset()
        g.sim.uc.mem_write(0x40011408, struct.pack("<I", 0))
        a = [g.ir(r) for r in (594, 595)]
        g.sim.uc.mem_write(0x40011408, struct.pack("<I", 1 << b))
        for r, x in zip((594, 595), a):
            if g.ir(r) != x:
                seen.setdefault(r, []).append((b, x, g.ir(r)))
    # the ADC's DMA channel as the image set it up: count, target
    uc = g.sim.uc
    dma = []
    for base in (0x40020000, 0x40020400):
        for ch in range(7):
            ccr, n, per, mem = struct.unpack("<4I", uc.mem_read(base + 8 + 20 * ch, 16))
            if 0x40012400 <= per < 0x40013000 or per == 0x40013C4C:
                dma.append("DMA %08x ch %d: %d words from %08x to %08x" % (base, ch + 1, n, per, mem))
    g.reset()
    old = [g.ir(r) for r in (555, 556)]
    g.w("adc+28", 1111, 2)
    g.w("adc+30", 2222, 2)
    print("0x%s: port D input bits that move IR 594 / 595 (here %d / %d): %s; words 14 and 15 of the ADC buffer: %s -> %s at IR %d, %d; %s" % (
        ver, final(ver, 594), final(ver, 595), seen, old, [g.ir(r) for r in (555, 556)], final(ver, 555), final(ver, 556), dma), flush=True)
    w = world(ver)
    a = w.ir(final(ver, 595))
    w.run(3000)
    print("     IR 595 (here %d) at the start %s, after 3 s of tasks with no clock chip answering: %s" % (final(ver, 595), a, w.ir(final(ver, 595))), flush=True)
