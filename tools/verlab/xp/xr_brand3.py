#!/usr/bin/env python3
"""XR 60 App 0x07, battery brand code 3: what HR 353 sends and what IR 241 shows, with the image's own tasks and a battery on CAN.   xr_brand3.py [BRAND [other]]
Every frame 0x35A that 08032de4 hands to the CAN send routine is logged; the battery answers 0x35A with the two bytes given."""
import sys
import bat
import vlab as V
from xr_bat import BatX
w = BatX("eg40266")
out = []


def tx(uc, a, n, u):
    p = uc.reg_read(V.UC_ARM_REG_R1)
    i, k = w.r(p, 4), w.r(p + 10)
    if i == 0x35A:
        out.append(bytes(uc.mem_read(p + 11, 8)).hex())


w.uc.hook_add(V.UC_HOOK_CODE, tx, begin=0x08032ED0, end=0x08032ED0)
w.uc.ctl_flush_tb()
b = int(sys.argv[1]) if len(sys.argv) > 1 else 3
print("brand", b, w.brand(b))
name = bytes(w.uc.mem_read(0x0805001C, 8))       # the maker name the image compares CAN 0x35E with; the commands go out only after it was seen
if len(sys.argv) > 2:
    name = b"OTHER   "
w.STD = [f for f in bat.STD if f[0] != 0x35E] + [(0x35E, name)]
s = w.snap()
for cmd in (0, 1, 2, 5, 9):
    for ans in ((0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (0, 2)):
        if cmd == 0 and ans != (1, 0) or cmd not in (0, 1, 2) and ans != (1, 0):
            continue
        w.back(s)
        w.feed(w.STD, 1)
        out.clear()
        ok = w.write(353, cmd)
        w.feed(w.STD, 2)                              # the command goes out until the battery confirms with 0x306
        for _ in range(3):
            w.feed(w.STD + [(0x306, bytes(8)), (0x35A, bytes(ans) + bytes(6))], 1)
        print("HR 353 = %d (%s, reads %d), battery answers %s: IR 241 = %d, HR 353 = %d, sent %s" % (cmd, ok, w.hr(353), ans, w.ir(241), w.hr(353), sorted(set(out))[:4]), flush=True)
