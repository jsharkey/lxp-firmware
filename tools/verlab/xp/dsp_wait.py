#!/usr/bin/env python3
"""6000XP: HR 23, 24 from the Modbus write in App 0x12, 0x14, 0x15 (each with its own frame builder) into DSP 0x12, 0x14 and 0x15, then the wait routine alone:
calls of 20 ms until going on grid is allowed.    dsp_wait.py xxxx14|xxxx15 [lux1311 eg40234 lux1422] [clear]     (clear: HR 0 b15 = 0)"""
import sys
import dlab
import vlab as V
from dsp_parse import P
FILL, SCR = 0x08020A50, 0x2000F000
B15 = 'clear' not in sys.argv      # HR 0 b15, which is bit 15 of word 9b00
FN = {"xxxx14": 0x3F087F, "xxxx15": 0x3F0872}
img = sys.argv[1]
d = dlab.D(img)
fn, parse, rx = FN[img], P[img][0], 0x98C0
import re
rx = int(re.search(r"&DAT_(\w+) \+ \(ulong\)param_1", dlab.funcs(img)[parse]).group(1), 16)


def load(w, fill):
    d.back()
    w.uc.mem_write(SCR, bytes(0x80))
    for t in range(9):
        w.call(fill, SCR, 0x14, t)
        b = bytes(w.uc.mem_read(SCR + 0x14, 0x30))
        d.w(rx, *[0] * 64)
        d.w(rx + 0x14, t, *b[1:0x2C])
        d.call(parse, al=0x14, limit=60000)


def wait(lost, top=1500):
    d.w(0x9AC5, 0); d.w(0x9680, 0); d.w(0x9683, 0); d.w(0x9A5A, 0)
    if lost:
        d.w(0x9AE0, 0x404); d.call(fn); d.w(0x9A5A, 0x20)
    d.w(0x9AE0, 0x420)
    for i in range(1, top):
        d.call(fn)
        if d.r(0x9AC5) & 0x40:
            return i
    return ">%d" % top


for part in [x for x in sys.argv[2:] if x != 'clear'] or ("lux1311", "eg40234", "lux1422"):
    w = V.World(part)
    fill = w.at(FILL, "lux1311")
    s = w.snap()
    print("== DSP", img, "with App", w.tag(), "frame builder %08x" % fill, flush=True)
    for h0, a, b in ((3, 5, 12), (3, 10, 12), (3, 5, 20), (4, 5, 12), (1, 5, 12)):
        w.back(s)
        ok = [w.write(0, w.hr(0) & ~0x1F | h0)]            # first: it loads this grid code's own HR 23, 24
        if B15:
            ok.append(w.write(0, w.hr(0) | 0x8000))
        else:
            ok.append(w.write(0, w.hr(0) & 0x7FFF))
        ok += [w.write(23, a), w.write(24, b)]
        load(w, fill)
        print("  HR 0 b0-4 = %d, HR 23, 24 = %d, %d s (accepted %s, read %s): word 9b00 = %04x, first connect after %s, after a grid loss %s calls" % (w.hr(0) & 31, a, b, ok, w.hr(23, 24) if False else [w.hr(23), w.hr(24)], d.r(0x9B00), wait(0), wait(1)), flush=True)
d.close()
