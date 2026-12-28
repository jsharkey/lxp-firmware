#!/usr/bin/env python3
"""
A battery on the RS485 port that answers the inverter's own polls (used by the t_*.py tests; library).

    . env.sh; python3 rslab.py MODEL CODE [CODE ...]      what the inverter sends, and what it reads after realistic answers

Served: EG4 Modbus (func 3, low byte first), Pylontech-style ASCII and the 12000XP/6000XP brand protocols. The image's own transmit code queues the request, its
UART interrupt sends it, the answer goes back byte by byte through the receive interrupt. A code that uses CAN first is left silent on CAN for 62 s.
"""
import struct, sys
from battlab import *

def be(*w): return b"".join(struct.pack(">H", x & 0xFFFF) for x in w)

def ascii_frame(adr, info, ver=0x20, cid1=0x46):
    n = len(info)
    lchk = (~((n & 15) + (n >> 4 & 15) + (n >> 8 & 15)) + 1) & 15
    body = b"%02X%02X%02X00%01X%03X" % (ver, adr, cid1, lchk, n) + info
    return b"~" + body + b"%04X" % (-sum(body) & 0xFFFF) + b"\r"

def hx(*items):
    """(value, digits) -> ascii hex"""
    return b"".join(b"%0*X" % (d, v & (16 ** d - 1)) for v, d in items)

EG4W = dict(cv=560, ci=1500, di=2000, soc=55, soh=97, cap=280, v=531, i=-123, st=3, fault=0, warn=0, cmax=3331, cmin=3322, tmax=251, tmin=243, w14=2, cyc=17)
def eg4_words(**k):
    p = dict(EG4W, **k)
    return [p["cv"], p["ci"], p["di"], p["soc"] | p["soh"] << 8, p["cap"], p["v"], p["i"], p["st"], p["fault"], p["warn"], p["cmax"], p["cmin"], p["tmax"], p["tmin"], p["w14"], p["cyc"]]

def modbus(words, adr=1):
    b = bytes([adr, 3, 2 * len(words)]) + le(*words)
    return b + crc16(b)

PY = dict(cells=[3331] * 15 + [3322], temps=[2981, 2971, 2961, 2951, 2941], i=-123, v=53120, rem=27000, full=50000, cyc=17, cvmax=53200, cvmin=47000, ci=370, di=-370, st=0xC0, alarm=(0, 0, 0, 0, 0))
def pylon(req, packs=1, **k):
    """answer to one ~20..46 request, or None"""
    p = dict(PY, **k)
    if len(req) < 18 or req[:1] != b"~": return None
    adr, cmd = int(req[3:5], 16), int(req[7:9], 16)
    if not 2 <= adr < 2 + packs: return None
    if cmd == 0x42:
        return ascii_frame(adr, hx((0, 2), (adr, 2), (len(p["cells"]), 2)) + hx(*[(c, 4) for c in p["cells"]]) + hx((len(p["temps"]), 2)) + hx(*[(t, 4) for t in p["temps"]]) +
                           hx((p["i"], 4), (p["v"], 4), (p["rem"], 4), (2, 2), (p["full"], 4), (p["cyc"], 4)))
    if cmd == 0x92:
        return ascii_frame(adr, hx((adr, 2), (p["cvmax"], 4), (p["cvmin"], 4), (p["ci"], 4), (p["di"], 4), (p["st"], 2)))
    if cmd == 0x44:
        a = p["alarm"]
        return ascii_frame(adr, hx((0, 2), (adr, 2), (len(p["cells"]), 2)) + b"00" * len(p["cells"]) + hx((len(p["temps"]), 2)) + b"00" * len(p["temps"]) + b"000000" + hx(*[(x, 2) for x in a]))

def answer(code, **k):
    if code in (2, 4, 5, 8, 10): return lambda q: pylon(q, **k)
    return lambda q: modbus(eg4_words(**k)) if q[:2] == b"\x01\x03" and len(q) == 8 else None

def serve(r, ms, ans, log=None):
    """run; every request the inverter sends on the battery port gets ans(request)"""
    r.link = True
    port, buf, n = BMS_UART[r.model], b"", 0
    for _ in range(ms // 10):
        r.run(10)
        new = bytes(b for _, b in r.sent(port))
        if new: buf += new; continue
        if buf:
            if log is not None: log.append(buf)
            a = ans(buf) if ans else None
            if a: r.rs485(a); n += 1
            buf = b""
    r.link = False
    return n

def quiet_can(r, code):
    """set the code and be silent on CAN long enough for the codes that start on CAN"""
    r.load(r.base); r.brand(code); r.run(62500)

if __name__ == "__main__":
    m = sys.argv[1]; r = Rig(m)
    for c in map(int, sys.argv[2:]):
        quiet_can(r, c); before = r.ir(); log = []
        n = serve(r, 12000 if c == 2 else 6000, answer(c), log); b = r.ir()
        print(m, c, "answered", n, "requests", sorted({q.hex() if q[:1] != b"~" else q.decode("latin1").strip() for q in log})[:6])
        print("   changed", {k: v for k, v in b.items() if v != before[k]})
