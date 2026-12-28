#!/usr/bin/env python3
"""The RS485 battery protocols with realistic replies to the inverter's own polls.   . env.sh; python3 t_rs485.py MODEL [CODE ...]
For each code: the registers after 8 s of good replies; again 8 s later (must not move); bad checksums only (must not move anything but end in 'lost'); silence.
Codes 2 and 8 also: SOC from remaining/full with odd values, and 2, 3 and 4 packs with different SOC (code 2)."""
import sys
from battlab import *
import rslab as S
from rsmap import base

def put(b, o, *w):
    for i, x in enumerate(w): b[o + 2 * i:o + 2 * i + 2] = struct.pack(">H", x & 0xFFFF)

def reply(code, q, **k):
    """53.12 V, -12.3 A (discharging), SOC 55, SOH 97, 280 Ah, cells 3.331/3.322 V, 25.1/24.3 C, in the units that the decoder's scale implies"""
    if code in (2, 4, 5, 8, 10): return S.pylon(q, **k)
    if code in (0, 6, 11, 18): return S.modbus(S.eg4_words(**k)) if q[:2] == b"\x01\x03" else None
    adr = int(q[3:5], 16) if q[:2] in (b"~2",) else q[0]
    if code in (13, 20, 21) and adr != {13: 0x27, 20: 1, 21: 1}[code]: return None
    b, fr = base(code, adr)
    if code == 9: put(b, 0, 5312, -123 * 10); b[0x31] = 55; put(b, 0x34, 0, 0, 0); put(b, 0x3E, 0, 2800)
    if code == 13:
        put(b, 0, 5312, 10000 - 123, 2800, 651, 651, 0, 0, 0x0C, 5500, 17); b[0x1B] = 16; put(b, 0x1C, 3331, *[3322] * 15); b[0x3D] = 4; put(b, 0x3E, 651, 643, 643, 643)
    if code == 15:
        put(b, 0x10, 2); put(b, 0x44, 0, 15000, 0, 20000); put(b, 0x4C, 0xFFFF, -1230 & 0xFFFF); put(b, 0x5E, 53120 - 48000 + 0); put(b, 0x5E, 5312); put(b, 0x68, 3331, 3322, 2732 + 251, 2732 + 243, 550, 0, 28000); put(b, 0x76, 0, 28000, 970, 17); put(b, 0x7E, 0, 5600)
    if code == 19: put(b, 0, 0, -123, 531, 55); put(b, 8, 0, 28000); put(b, 0x80, 560, 450, 1500, 2000, 0xC0)
    if code == 21: put(b, 0, -1230, 5312, 55, 97, 154, 280, 280, 17); b[0x16] = 0x4C
    if code == 3: b[5:7] = le(-123); b[11:13] = le(5312); b[17:21] = le(154, 280); b[21] = 0xC0
    if code == 20:
        b[1:3] = be(55); b[3:5] = be(5312); b[5] = 16; put(b, 6, 3331, *[3322] * 15); b[44] = 4; put(b, 45, 251, 243, 243, 243); put(b, 53, -1230, 0, 0x61); b[53 + 4:53 + 6] = be(97); b[53 + 7:53 + 9] = be(280)
    if code == 23:
        for i in range(16): put(b, 2 + 2 * i, 3320)
        put(b, 34 - 0, 0); b[0x24 - 4] = 2; b[0x25 - 4] = 0; put(b, 0x26 - 4, 30000 - 123); b[0x28 - 4] = 3; b[0x29 - 4] = 0; put(b, 0x2A - 4, 55); b[0x2C - 4] = 4; b[0x2D - 4] = 0; put(b, 0x2E - 4, 28000)
    return fr(b)

def be(*w): return b"".join(struct.pack(">H", x & 0xFFFF) for x in w)

def show(b): return " ".join("%d=%d" % (k, b[k]) for k in (4, 5, 62, 81, 82, 83, 84, 87, 90, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 106))

if __name__ == "__main__":
    m = sys.argv[1]; r = Rig(m)
    for c in map(int, sys.argv[2:]):
        S.quiet_can(r, c); s0 = r.save(); z = r.ir()
        n = S.serve(r, 9000, lambda q: reply(c, q)); a = r.ir(); s = r.save()
        print("==", m, "code", c, "replies taken", n, "|", show(a))
        S.serve(r, 8000, lambda q: reply(c, q)); print("   8 s more:", diff(a, r.ir()) or "no change")
        def spoil(q):
            f = reply(c, q)
            if not f: return None
            f = bytearray(f); f[-2 if f[-1] != 13 else (-3 if c != 23 else -2)] ^= 2; return bytes(f)
        r.load(s0); S.serve(r, 9000, spoil); print("   only bad checksums from the start:", diff(z, r.ir()) or "nothing")
        r.load(s); r.run(20000); x = r.ir(); print("   silent 20 s:", diff(a, x) or "nothing", end=""); r.run(300000 if "xp" not in m else 60000); print(" | then 1-5 min:", diff(x, r.ir()) or "nothing")
        if c in (2, 8):
            for n, k in (("remaining > full", dict(rem=60000)), ("full 0", dict(full=0)), ("i=-32768", dict(i=-32768)), ("limits 100 A", dict(ci=1000, di=-1000)), ("cycle and warm", dict(cyc=99, temps=[3100] * 5)), ("status 0", dict(st=0)), ("status 0xE0", dict(st=0xE0))):
                r.load(s); S.serve(r, 9000, lambda q: reply(c, q, **k)); print("   %-17s" % n, diff(a, r.ir()) or "nothing")
        if c == 2:
            def many(q, socs, alone=None):
                adr = int(q[3:5], 16) - 2
                if not 0 <= adr < len(socs): return None
                return S.pylon(q, packs=4, rem=socs[adr] * 500, ci=370 + 10 * adr, di=-(500 + 100 * adr), i=-(100 + adr), v=53000 + 100 * adr)
            for socs in ((20, 80), (80, 20), (20, 50, 80), (20, 50, 80, 90)):
                r.load(s0); S.serve(r, 40000, lambda q: many(q, socs)); print("   packs with SOC", socs, show(r.ir()))
        sys.stdout.flush()
