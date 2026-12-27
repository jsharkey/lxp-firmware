#!/usr/bin/env python3
"""Which bit of an RS485 reply ends up in which bit of which register, per battery code.   . env.sh; python3 rsmap.py MODEL CODE [CODE ...]  -> res/rs-MODEL.json
The inverter polls first (its own transmit code), then valid replies of zeros go in through the UART receive interrupt; every byte is tried with 0xFF, and the
bytes that move a register again bit by bit. Checksums are always right here. Offsets count from the first byte after the length (binary) or from the
first byte of the INFO part, decoded from hex (ASCII)."""
import json, os, sys, time
from battlab import *
from fieldmap import linear
import rslab as S

def mb(adr, fn, n, big): return lambda b: (lambda f: f + crc16(f))(bytes([adr, fn, n]) + bytes(b))
def code3(b):
    f = bytes([0x7F, 0x10, 2, len(b) + 5]) + bytes(b); return f + bytes([-sum(f) & 0xFF])
def code23(b):
    f = bytes([0x7E, 0, 1, len(b) + 4]) + bytes(b); x = s = 0
    for v in f: x ^= v; s += v
    return f + bytes([(x ^ s) & 0xFF, 0x0D])
def code19(b): f = bytes([1, 3, len(b) // 2 >> 8, len(b) // 2 & 255]) + bytes(b); return f + crc16(f)
def code20(adr): return lambda b: S.ascii_frame(adr, bytes(b).hex().upper().encode(), 0x22, 0x4A)

def base(code, adr=0x0A):
    """(zero payload, bytes -> frame)"""
    if code in (0, 6, 11, 18): return bytearray(32), mb(1, 3, 32, 0)
    if code == 9: return bytearray(66), mb(1, 3, 66, 1)
    if code == 13: b = bytearray(94); b[0x1E - 3] = 15; b[0x1F - 3 + 31] = 4; return b, mb(0x27, 4, 94, 1)
    if code == 15: return bytearray(136), mb(1, 4, 136, 1)
    if code == 21: return bytearray(32), mb(adr, 3, 32, 1)
    if code == 19: return bytearray(138), code19
    if code == 3: b = bytearray(24); return b, code3
    if code == 23:
        b = bytearray(78); b[0:2] = 1, 16; b[0x24 - 4] = 2; b[0x28 - 4] = 3; b[0x2C - 4] = 4; b[0x30 - 4] = 5; b[0x31 - 4] = 4; b[0x3A - 4] = 6; b[0x3B - 4] = 4; return b, code23
    if code == 20: b = bytearray(6 + 32 + 6 + 1 + 8 + 33); b[5] = 16; b[6 + 32 + 6] = 4; return b, code20(adr)

if __name__ == "__main__":
    m = sys.argv[1]; r = Rig(m)
    out = "res/rs-%s.json" % m; res = json.load(open(out)) if os.path.exists(out) else {}
    for c in map(int, sys.argv[2:]):
        t0 = time.time(); S.quiet_can(r, c); before = r.ir(); log = []
        S.serve(r, 1100, None, log); s = r.save(); q = log[-1]
        adr = int(q[3:5], 16) if q[:1] == b"~" and q[1:2] != b"\0" else q[0]
        b0, fr = base(c, adr)
        def probe(b):
            r.load(s); r.rs485(fr(b)); r.run(800); return r.ir()
        z = probe(b0); r.load(s); f = bytearray(fr(b0)); f[-2 if f[-1] != 0x0D else -3] ^= 1; r.rs485(bytes(f)); r.run(800); bad = r.ir()
        r.load(s); r.run(800); none = r.ir()
        seen = {}
        for o in range(len(b0)):
            b = bytearray(b0); b[o] = 0xFF
            if probe(b) == z: continue
            for bit in range(8):
                b = bytearray(b0); b[o] ^= 1 << bit
                for k, v in probe(b).items():
                    if v != z[k]: seen.setdefault(k, {})[o, bit] = v - z[k]
        lin = {}
        for k, d in sorted(seen.items()):
            L = []
            lo = 0
            while lo < len(b0):
                part = {(o - lo, b): v for (o, b), v in d.items() if lo <= o < lo + 8}
                if part:
                    L += [x.replace("@", "@%d+" % lo) for x in linear(part)]
                lo += 8
            lin[k] = L
        res[str(c)] = {"request": q.hex(), "zeros": z, "map": lin, "raw": {k: {"%d.%d" % ob: v for ob, v in d.items()} for k, d in seen.items()}}
        json.dump(res, open(out, "w"))
        print("==", m, "code", c, "%.0fs" % (time.time() - t0), "asks", q.hex(), "| a bad checksum:", diff(none, bad) or "nothing changes", "| zeros:", diff(none, z), "| never moved", [k for k in z if k not in seen])
        for k, L in lin.items(): print("  IR", k, "; ".join(L[:10]))
        sys.stdout.flush()
