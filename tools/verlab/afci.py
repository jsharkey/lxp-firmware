#!/usr/bin/env python3
"""
The 18kPV's arc-fault board on any App: what its answers do to IR 6, 62 and 140-152, and what HR 180 and HR 179 bit 2 are for (read-only RE tool)

    REGVER_DIR=... python3 afci.py [PART ...]

A made-up board answers on UART queue 6 with 4 marked words, as Modbus RTU (address 1, function 4), once every 100 ms; the image's own tasks, parser and
register code do the rest. US type (HR 1 bit 3) and HR 179 bit 12 on, unless "off". Cases: no board; words below HR 180; words above it; then below again;
then HR 179 bit 2 written (the "clear" command). Control: with a wrong CRC the words must not show.
On App 0x2A the board has another driver: there an arc event is put in RAM (its flag, 0x20000005) to see what counts it.
"""
import struct
import sys

import scen
import verlab as V


def board(words, bad=False):
    b = bytes([1, 4, 8]) + struct.pack(">4H", *words)
    c = V.L.crc(b) ^ (0x55 if bad else 0)
    return b + struct.pack("<H", c)


LOW, HIGH = (11, 12, 13, 14), (1011, 1012, 1013, 1014)


def show(w, what):
    v = w.bank(4, 0, 100) + w.bank(4, 100, 100)
    print("   %-26s IR 6 b7 %d  IR 62 %04x  IR 140-152 %s  IR 170 %d" % (what, v[6] >> 7 & 1, v[62], " ".join("%d" % x for x in v[140:153]), v[170]), flush=True)


def one(part):
    w = V.World(part)
    print("%s: HR 180 after factory reset %d" % (V.ver(part), w.hr(180)))
    w.write(180, 500)
    w.bits(179, 0x1000)
    print("   HR 180 = %d, HR 179 = %04x" % (w.hr(180), w.hr(179)))
    w.feed(scen.frames({}))
    base = w.snap()

    def go(what, words=None, ms=30000, bad=False):
        if words:
            w.each = lambda x: x.rx.__setitem__(6, list(board(words, bad))) if x.t.tick % 100 == 0 and not x.rx.get(6) else None  # a rest stays queued
        else:
            w.each = None
            w.rx[6] = []
        w.run(ms)
        show(w, what)
    go("no board, 12 s")
    go("no board, 45 s", ms=33000)
    w.back(base)
    go("wrong CRC", HIGH, bad=True)
    w.back(base)
    go("words 11-14", LOW)
    go("words 1011-1014", HIGH)
    go("words 11-14 again", LOW)
    ok = w.write(179, w.hr(179) | 4)
    go("HR 179 b2 written (%s)" % ok, LOW)
    print("   HR 179 = %04x" % w.hr(179))
    w.back(base)
    w.write(179, w.hr(179) & ~0x1000)
    go("HR 179 b12 off, 1011-1014", HIGH)
    if w.ver == 0x25:                                         # words 1-4 differ per query, to tell IR 151/152 apart from the alarm words
        w.back(base)
        go("words 1011-1014, 60 s", HIGH, ms=60000)
    if w.ver >= 0x26:
        w.back(base)
        for n in (1, 2):
            w.w(0x20000005, 1)
            go("event flag set, time %d" % n, ms=1500)


if __name__ == "__main__":
    for n in sys.argv[1:] or ("na0012", "lux0661", "lux1313", "lux1319", "lux1398", "lux1452"):
        one(n)
