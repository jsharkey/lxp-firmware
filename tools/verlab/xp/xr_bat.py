#!/usr/bin/env python3
"""XR 60: battery CAN frames in the receive ring, the image's own tasks, and the registers after it, for every brand code (HR 0 bits 10-14).
    xr_bat.py eg40259|eg40266|eg40277 [BRAND ...]
"""
import struct
import sys
import bat
import vlab as V
W = struct.pack
A = {6: dict(ring=0x20005FA8, head=0x2000DAC3, tail=0x2000DC82), 7: dict(ring=0x200060B4, head=0x2000EA81, tail=0x2000EA82),
     8: dict(ring=0x200060B4, head=0x2000EAEF, tail=0x2000EAF0)}
X357 = [(0x357, W("<4H", 1111, 2222, 3333, 4444)), (0x357, W("<4H", 1111, 2222, 3333, 4444))]
EXTRA = [(0x306, bytes(range(1, 9))), (0x30F, bytes(range(1, 9))), (0x399, bytes(range(1, 9)))]


class BatX(bat.Bat):
    def __init__(self, part):
        V.World.__init__(self, part)
        self.v = A[self.ver]


REGS = [5] + list(range(50, 54)) + list(range(80, 108))
if __name__ == "__main__":
    w = BatX(sys.argv[1])
    s = w.snap()
    seen = {}
    for b in [int(x) for x in sys.argv[2:]] or range(32):
        w.back(s)
        if not w.brand(b):
            seen.setdefault("HR 0 refused", []).append(b)
            continue
        w.feed(bat.STD + X357 + EXTRA + bat.PACK, 4)
        v = w.ir(*REGS)
        seen.setdefault("IR 5 = %d; 50-53 = %s; 80-107 = %s" % (v[0], v[1:5], [x if r != 80 else x & ~0x7C for r, x in zip(REGS[5:], v[5:])]), []).append(b)
    print("==", w.tag())
    for v, b in seen.items():
        print("  brands", b, ":", v, flush=True)
