#!/usr/bin/env python3
"""Ask one factory App a fixed list of Modbus questions over its register port and save every byte sent and heard.

The App boots under tools/arm_sim.py with its own scheduler and interrupts (see modbus_wire.py); bytes go in and out of
the UART at the real baud rate, so address, CRC and framing checks are the App's own. Every test starts from the same
snapshot: own address 1, serial number 1234567890, both written with the App's own Modbus commands.

    python3 modbus_probe.py MODEL [test ...]        # $REGVER_DIR/wirelab/MODEL.json, one record per test

Each record is a list of [request hex, reply hex, ms from the end of the request to the first reply byte].
`after` steps are the control that must succeed: a good read of HR 15, which shows the port still works.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from modbus_wire import *

OUT = os.path.join(os.environ.get("REGVER_DIR", "."), "wirelab")  # never in the repo

BOOT = {"12000xp": 2000, "6000xp": 2000, "18kpv": 5500, "18kpv-2a": 8000, "xr60": 8000, "gridboss": 5500}
WAIT = {"12000xp": 350, "6000xp": 350, "18kpv": 1100, "18kpv-2a": 700, "xr60": 700, "gridboss": 1100}
SN = b"1234567890"
D, P = req, plain


def plain16(reg, words, addr=1, count=None, nbytes=None):
    f = bytes([addr, 16]) + struct.pack(">HHB", reg, len(words) if count is None else count, 2 * len(words) if nbytes is None else nbytes)
    f += struct.pack(">%dH" % len(words), *words)
    return f + crc(f)


def odd(func, addr=1, long=True):
    f = bytes([addr, func]) + (SN + b"\x0f\0\1\0" if long else b"\0\x0f\0\1")
    return f + crc(f)


def bad(f):
    return f[:-1] + bytes([f[-1] ^ 0x55])


class Bench:
    def __init__(self, model):
        self.m, self.w = model, Wire(model, ticks=BOOT[model])
        self.log = []
        w = self.w
        w.baud = w.ports[REGISTER_PORT].baud
        for _ in range(12):
            if self.go(D(3, 15, 1, SN, 0)):
                break
        else:
            raise SystemExit("%s: the port never answered" % model)
        self.go(D(6, 15, 1, SN, 0))
        self.go(req16(2, struct.unpack("<5H", SN), SN, 0))
        self.go(D(6, 64, 90, SN))
        self.go(D(6, 65, 80, SN))
        self.go(D(3, 0, 24, SN))
        self.go(D(3, 64, 4, SN))
        self.setup, self.base = self.log, w.snapshot()

    def go(self, data, wait=None, port=REGISTER_PORT):
        w = self.w
        p = w.ports[port]
        p.tx.clear()
        t0 = w.ticks + len(data) * 10000 / w.baud
        w.send(data, port)
        w.run(wait or WAIT[self.m], until=lambda: p.tx and not p.rx and w.ticks - p.tx[-1][0] > 14)
        first = round(p.tx[0][0] - t0) if p.tx else None
        r = w.heard(port)
        self.log.append([data.hex(), r.hex(), first])
        return r

    def good(self):
        return self.go(D(3, 15, 1, SN))

    def start(self):
        self.w.restore(self.base)
        self.log = []


def tests(m):
    xp = m in ("12000xp", "6000xp")
    T = {}

    def t(f):
        T[f.__name__] = f

    @t
    def control(b):
        b.good(); b.go(P(3, 15, 1)); b.go(D(4, 0, 2, SN)); b.go(P(4, 0, 2))

    @t
    def serial_check(b):
        b.go(D(3, 15, 1, b"XXXXXXXXXX")); b.go(D(3, 15, 1, b"\0" * 10)); b.go(D(6, 64, 55, b"XXXXXXXXXX")); b.go(D(3, 64, 1, SN))

    @t
    def address(b):
        b.go(D(3, 15, 1, SN, 0)); b.go(P(3, 15, 1, 0))
        for a in (2, 247, 255):
            b.go(D(3, 15, 1, SN, a)); b.good()
        b.go(P(3, 15, 1, 2)); b.good()

    @t
    def functions(b):
        for f in (1, 2, 5, 0x0F, 0x11, 0x14, 0x16, 0x17, 0x2B):
            b.go(odd(f)); b.good()

    @t
    def function_then_wait(b):
        for wait in (1500, 3000, 6000):
            b.go(odd(1)); b.w.run(wait); b.good(); b.good()

    @t
    def functions_plain(b):
        for f in (1, 2, 5, 0x11, 0x16, 0x2B):
            b.go(odd(f, long=False)); b.good()

    @t
    def plain_repeat(b):
        for _ in range(6):
            b.go(P(3, 15, 1))
        b.go(P(6, 64, 44)); b.go(P(3, 64, 1)); b.go(P(3, 15, 0)); b.go(P(3, 15, 128)); b.go(P(6, 64, 251)); b.go(plain16(64, [33, 34])); b.go(P(3, 64, 2))
        b.go(P(3, 15, 1, 0)); b.go(P(3, 15, 1, 2))
        for _ in range(4):
            b.good()
        b.go(P(3, 15, 1))

    @t
    def plain_16(b):
        b.go(P(3, 15, 1)); b.go(P(3, 15, 1)); b.go(P(3, 15, 1)); b.go(P(3, 15, 1))
        b.go(plain16(64, [33])); b.go(P(3, 64, 2)); b.go(plain16(64, [35, 36])); b.go(P(3, 64, 2))

    @t
    def plain_16_part(b):
        for _ in range(4):
            b.go(P(3, 15, 1))
        b.go(plain16(64, [50, 251, 60])); b.go(P(3, 64, 3)); b.go(plain16(64, [251, 45])); b.go(P(3, 64, 3)); b.go(plain16(12, [0x1A01, 0x020C, 0x0605])); b.go(P(3, 12, 3))
        b.go(plain16(64, [40] * 4)); b.go(P(3, 64, 4)); b.go(P(6, 400, 1)); b.go(P(6, 2, 0x3131)); b.go(plain16(2, [0x3131] * 5)); b.go(P(3, 2, 5))

    @t
    def plain_16_order(b):
        for _ in range(4):
            b.go(P(3, 15, 1))
        for r, v in ((66, 60), (66, 0), (64, 20), (65, 20)):
            b.go(P(6, r, v))
        for words in ([50, 251, 60, 30], [251, 45, 61, 31], [52, 46, 251, 32]):
            b.go(plain16(64, words)); b.go(P(3, 64, 4))

    @t
    def plain_back(b):
        for _ in range(4):
            b.go(P(3, 15, 1))
        for _ in range(7):
            b.go(bad(P(3, 15, 1)))
        b.good(); b.good(); b.go(P(3, 15, 1))

    @t
    def read_zero(b):
        b.go(D(3, 15, 0, SN)); b.go(D(4, 0, 0, SN)); b.good()

    @t
    def counts(b):
        for f in (3, 4):
            for n in (125, 126, 127, 128, 150, 151, 255, 256, 65535):
                b.go(D(f, 0, n, SN))
        b.good()

    @t
    def spans(b):
        for f, a, n in ((3, 499, 1), (3, 499, 2), (3, 723, 1), (3, 723, 2), (3, 1050, 1), (3, 1050, 2), (3, 2000, 2), (3, 2499, 2), (3, 3000, 1),
                        (3, 4093, 1), (3, 4094, 1), (3, 4096, 1), (3, 4097, 2), (3, 4199, 1), (3, 4990, 1), (3, 4998, 1), (3, 4998, 2), (3, 4999, 1), (3, 4999, 2),
                        (3, 5000, 1), (3, 5039, 1), (3, 5039, 2), (3, 5110, 1), (3, 5110, 2), (3, 6000, 1), (3, 65530, 10), (3, 65535, 1),
                        (4, 499, 1), (4, 499, 2), (4, 599, 1), (4, 599, 2), (4, 2000, 1), (4, 4094, 1), (4, 4999, 2), (4, 5000, 1), (4, 5126, 1), (4, 5126, 2), (4, 6000, 1), (4, 65530, 10)):
            b.go(D(f, a, n, SN))
        b.good()

    @t
    def spans_plain(b):
        if xp:
            for _ in range(3):
                b.go(P(3, 15, 1))
        for f, a, n in ((3, 499, 2), (3, 500, 2), (3, 723, 2), (3, 1000, 2), (3, 2000, 2), (3, 4097, 2), (3, 4498, 2), (3, 4500, 2), (3, 4999, 2), (3, 5000, 2), (3, 5039, 2),
                        (3, 40000, 2), (4, 499, 2), (4, 599, 1), (4, 5000, 2), (4, 6000, 1), (4, 0, 127), (4, 0, 128)):
            b.go(P(f, a, n))
        b.go(P(3, 15, 1))

    @t
    def bad_crc(b):
        b.go(bad(D(3, 15, 1, SN))); b.good(); b.go(bad(P(3, 15, 1))); b.good(); b.good(); b.go(bad(D(6, 64, 55, SN))); b.go(D(3, 64, 1, SN))

    for cut in (1, 2, 7, 8, 10, 17):
        def f(b, cut=cut):
            b.go(D(3, 15, 1, SN)[:cut], wait=60); b.good(); b.good(); b.good()
        T["cut_%d" % cut] = f

    for gap in (150, 400, 1000, 2500, 5000, 10000):
        def f(b, gap=gap):
            b.go(D(3, 15, 1, SN)[:10], wait=gap); b.good(); b.good(); b.good()
        T["gap_%d" % gap] = f

    @t
    def write_cut(b):
        b.go(D(6, 64, 55, SN)[:14], wait=60); b.go(D(3, 15, 1, SN)); b.go(D(3, 15, 1, SN)); b.go(D(3, 64, 2, SN)); b.go(D(3, 64, 2, SN))

    @t
    def pause_inside(b):
        for gap in (20, 60, 120, 300):
            f = D(3, 15, 1, SN)
            b.go(f[:9], wait=gap); b.go(f[9:]); b.good(); b.good()

    @t
    def back_to_back(b):
        b.go(D(3, 15, 1, SN) + D(3, 64, 1, SN)); b.good(); b.go(D(6, 64, 55, SN) + D(6, 65, 56, SN)); b.go(D(3, 64, 2, SN))

    @t
    def spaced(b):
        for gap in (5, 10, 20, 40, 80):
            b.go(D(3, 15, 1, SN), wait=10 + gap); b.go(D(3, 64, 1, SN)); b.good()

    @t
    def during_reply(b):
        w, p = b.w, b.w.ports[REGISTER_PORT]
        for late in (3, 60, 200):
            p.tx.clear(); w.send(D(3, 0, 100, SN)); w.run(WAIT[m], until=lambda: len(p.tx) >= late)
            n = len(p.tx); w.send(D(3, 64, 1, SN)); w.run(WAIT[m] + 200)
            b.log.append(["3/0/100 then, after %d reply bytes, 3/64/1" % n, w.heard().hex(), None])
            b.good()

    @t
    def errors(b):
        b.go(D(6, 400, 1, SN)); b.go(D(6, 499, 1, SN)); b.go(D(6, 3000, 1, SN)); b.go(D(6, 65535, 1, SN)); b.go(D(6, 7, 1, SN)); b.go(D(6, 8, 1, SN)); b.go(D(6, 9, 1, SN))
        b.go(D(6, 10, 1, SN)); b.go(D(6, 15, 300, SN)); b.go(D(6, 64, 251, SN)); b.go(D(6, 2, 0x3131, SN)); b.go(D(6, 0, 0, SN)); b.go(D(6, 12, 0, SN))
        b.go(D(3, 64, 1, SN)); b.go(P(6, 400, 1)); b.go(P(6, 64, 251)); b.go(P(6, 64, 77)); b.go(P(3, 64, 1)); b.good()

    @t
    def address_setting_0(b):
        b.go(D(6, 15, 0, SN)); b.good(); b.go(D(3, 15, 1, SN, 0)); b.go(P(3, 15, 1, 0)); b.go(D(6, 15, 1, SN, 0)); b.good()

    @t
    def write_during_reply(b):
        w, p = b.w, b.w.ports[REGISTER_PORT]
        p.tx.clear(); w.send(D(3, 0, 100, SN)); w.run(WAIT[m], until=lambda: len(p.tx) >= 20)
        w.send(D(6, 64, 55, SN)); w.run(WAIT[m] + 200)
        b.log.append(["3/0/100 then, after 20 reply bytes, 6/64/55", w.heard().hex(), None])
        b.go(D(3, 64, 1, SN)); b.go(D(3, 64, 1, SN))

    @t
    def multi(b):
        for a, v in ((64, [50, 60]), (15, [1]), (21, [0]), (2, [0x3131] * 5), (2, [0x3131] * 4), (2, [0x0101] * 5), (3, [0x3131] * 4), (12, [0x011A, 0x0C02, 0x0506]), (12, [0x011A, 0x0C02]),
                     (126, [0] * 6), (126, [0] * 5), (500, [0] * 8), (5000, [0x3232] * 2), (5016, [0]), (5016, [0, 0, 0])):
            b.go(req16(a, v, SN)); b.go(D(3, a, len(v), SN))

    @t
    def multi_part(b):
        b.go(req16(64, [50, 251, 60], SN)); b.go(D(3, 64, 3, SN)); b.go(req16(64, [251, 45], SN)); b.go(D(3, 64, 3, SN))
        b.go(req16(12, [0x011A, 0x3F02, 0x0506], SN)); b.go(D(3, 12, 3, SN)); b.go(req16(12, [0x0D1A, 0x0A0A, 0x0B0B], SN)); b.go(D(3, 12, 3, SN))

    @t
    def multi_size(b):
        b.go(req16(64, [50, 60], SN, count=2, nbytes=2)); b.good(); b.good(); b.go(D(3, 64, 3, SN))
        b.go(req16(64, [51, 61], SN, count=1, nbytes=4)); b.go(D(3, 64, 3, SN))
        b.go(req16(64, [52, 62], SN, count=3, nbytes=4)); b.go(D(3, 64, 3, SN))
        b.go(req16(64, [], SN, count=0, nbytes=0)); b.go(D(3, 64, 3, SN))
        b.go(req16(2, [0x3232] * 5, SN, count=5, nbytes=8)[:-2]); b.good(); b.good(); b.good()

    @t
    def multi_mismatch(b):
        f = req16(2, [0x3232] * 6, SN, count=5); b.go(f); b.go(D(3, 2, 5, SN)); b.go(req16(12, [0x021A, 0x0C02, 0x0506, 0], SN, count=3)); b.go(D(3, 12, 3, SN))

    @t
    def multi_long(b):
        if xp:
            for n in (10, 60, 120, 127):
                b.go(req16(64, [50] * n, SN)); b.good()
            b.go(D(3, 64, 60, SN)); b.go(req16(100, [0] * 127, SN)); b.go(D(3, 100, 1, SN))

    @t
    def move_address(b):
        b.go(D(6, 15, 5, SN)); b.go(D(3, 15, 1, SN)); b.go(D(3, 15, 1, SN, 5)); b.go(D(3, 15, 1, SN, 0)); b.go(D(6, 15, 1, SN, 5)); b.good()

    if m == "gridboss":
        @t
        def hr2101(b):
            b.go(D(3, 2101, 1, SN)); b.go(P(3, 2101, 1)); b.go(P(3, 64, 2)); b.go(P(3, 2101, 1)); b.go(P(4, 0, 2)); b.go(P(3, 2101, 1))
            b.go(P(6, 2101, 0x55)); b.go(P(3, 2101, 1)); b.go(D(3, 2101, 1, SN)); b.go(D(6, 2101, 0x33, SN)); b.go(D(3, 2101, 1, SN)); b.go(P(3, 256, 4)); b.good()

    if xp:
        @t
        def plain_return(b):
            for _ in range(4):
                b.go(P(3, 15, 1))
            for _ in range(9):
                b.good()

        @t
        def plain_interrupted(b):
            for _ in range(3):
                b.go(P(3, 15, 1)); b.go(P(3, 15, 1)); b.good()
            b.go(P(4, 0, 2)); b.go(P(3, 64, 2)); b.go(P(6, 64, 44)); b.go(P(3, 64, 2))

        @t
        def plain_fast(b):
            for _ in range(8):
                b.go(P(3, 15, 1), wait=90)
            for _ in range(3):
                b.go(P(3, 15, 1), wait=300)

    @t
    def latency(b):
        for i in range(12):
            b.w.run(37 + 13 * i)
            b.good()

    return T


if __name__ == "__main__":
    m = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, m + ".json")
    t0, b = time.time(), Bench(m)
    res = json.load(open(out)) if os.path.exists(out) else {}
    res["setup"] = b.setup
    for name, f in tests(m).items():
        if sys.argv[2:] and name not in sys.argv[2:]:
            continue
        b.start()
        try:
            f(b)
        except Exception as e:
            b.log.append(["ERROR", repr(e), None])
        res[name] = b.log
        json.dump(res, open(out, "w"), indent=0)
        print(m, name, len(b.log), "%.0f s" % (time.time() - t0), flush=True)
