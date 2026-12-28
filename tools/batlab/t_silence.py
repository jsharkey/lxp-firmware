#!/usr/bin/env python3
"""The battery stops talking after real frames: what do the registers read then?   . env.sh; python3 t_silence.py MODEL CODE [CODE ...]  -> res/silence.txt
The code's own frames come once a second for 10 s through the CAN receive interrupt, then nothing, on CAN or RS485, for 5 minutes, then frames again.
Controls: with the frames going on for the same time nothing may change; before any frame SOC must not read the battery's value."""
import sys
from battlab import *

def be(*w): return b"".join(struct.pack(">H", x & 0xFFFF) for x in w)

def frames(code, model, soc=55, soh=97, v=5312, i=-123, t=251):
    """a full set of realistic frames for one CAN decoder, laid out as res/fields-*.json (fieldmap.py) found it"""
    xp = model in ("12000xp", "6000xp")
    lim, cond = (0x351, le(560, 1500, 2000, 450)), [(0x359, bytes([0, 0, 0, 0, 2, 0x50, 0x4E, 0])), (0x35C, bytes([0xC0, 0]) + le(17) + bytes(4)), (0x35E, b"PYLON   ")]
    cap = (0x35F, le(0, 0, 280, 0))
    if code == 2 or code == 17 and xp:
        return [lim, (0x355, le(soc, soh)), (0x356, le(v, i, t)), *cond, (0x373, le(3322, 3331, 24 + 273, t // 10 + 273)), (0x379, le(280))]
    if code == 8 or code == 16 and xp:
        return [lim, (0x355, le(soc, soh)), (0x356, le(v, i, t)), *cond] + ([cap] if code == 8 else [])
    if code == 14 and not xp:
        return [(0x400, le(soc * 10, soh * 10, 3322, 3331)), (0x401, le(v, max(-32768, i * 10), 243, t)), (0x403, bytes(8)), (0x404, le(2000, 1500) + b"\0" + le(560) + b"\xC0")]
    if code == 17 and not xp or code == 18 and xp:
        return [(0x311, be(560, 1500, 2000, 0)), (0x312, bytes([0, 0, 0, 0, 2, 0, 0, 0])), (0x313, be(v, i, t) + bytes([soc, soh])), (0x314, be(0, 0, 0, 17)), (0x319, bytes([0xC0]) + be(3331, 3322) + bytes(3)), (0x322, be(t, 243, 0, 0))]
    if code == 20 and not xp or code == 7 and xp:
        return [lim, (0x355, le(soc, soh)), (0x356, le(v, i, t)), (0x359, bytes(8)), (0x399, bytes([0, 0, 0, 3, 0, 0, 0, 0])), cap]
    if code == 21 and not xp or code in (12, 14) and xp:
        return [lim, (0x355, le(soc, soh)), (0x356, le(v, i, t, 17)), (0x35A, bytes(8)), (0x30F, bytes(8)), (0x360, bytes(8)), cap]
    if code == 22 and not xp:
        return [lim, (0x355, le(soc, soh)), (0x356, le(v, i, t)), (0x359, bytes(8)), (0x35C, bytes([0xC0, 0])), (0x35E, b"BASCO\0" + le(280)), (0x373, le(3331, 3322, t, 243))]
    if code == 23 and xp: return [(0x18FF1872, le(560, 450, 1500, 2000)), (0x18FF1873, le(0, 0, soc, 0)), (0x18FF1874, le(3331, 3322, t, 243)), (0x18FF1875, bytes(8)), (0x18FF1876, le(v, i, 0, 0))]
    return eg4(soc=soc, soh=soh, v=v, i=i, t=t)

SHOW = [4, 5, 62, 81, 82, 83, 84, 90, 95, 96, 97, 98, 101, 103, 106]
if __name__ == "__main__":
    m = sys.argv[1]; r = Rig(m)
    for c in map(int, sys.argv[2:]):
        r.load(r.base); r.brand(c); r.run(1500)
        out = [("before any frame", r.ir())]
        for _ in range(10): r.can(*frames(c, m)); r.run(1000)
        live = r.ir(); out.append(("frames", live)); s = r.save()
        for _ in range(75): r.can(*frames(c, m)); r.run(1000)
        ctl = r.ir()
        r.load(s); t = 0
        for at in (5, 30, 58, 62, 75, 120, 300):
            r.run(1000 * (at - t)); t = at; out.append(("silent %d s" % at, r.ir()))
        for _ in range(4): r.can(*frames(c, m)); r.run(1000)
        out.append(("frames again", r.ir()))
        print("==", m, "code", c, "| control, frames go on 75 s:", diff(live, ctl) or "no change")
        last = None
        for n, v in out:
            print("   %-17s" % n, " ".join("%d=%d" % (k, v[k]) for k in SHOW) if last is None or n in ("frames",) else "changes: " + (diff(last, v) or "none")); last = v
        sys.stdout.flush()
