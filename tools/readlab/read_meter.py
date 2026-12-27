#!/usr/bin/env python3
"""
A read that starts at HR 248 asks the energy meter (read-only RE tool, 18kPV from App 0x1E and XR 60).

    REGVER_DIR=... python3 read_meter.py [PART ...]

With a WattNode meter selected (HR 1 bits 1-2 = 1), a func 0x03 read whose start is exactly 248 isn't a plain read: the inverter passes it on to the meter.
For each image this finds the state byte and the meter's answer in RAM by comparing the loads of a read at 248 with one at 247, then reads HR 248-251 in every
state, with HR 1 bits 1-2 at 0-3, in both framings, and again as part of a read from 247. Controls: 247 must answer in every state, and with HR 1
bits 1-2 = 0 a read at 248 must change nothing.
"""
import struct
import sys

import readlab as L
import read_map as M


def run(name):
    lab = L.Lab(name)
    cand = sorted(M.sources(lab, 3, False, [0], 1, 1))

    def hr1(ram, v):
        return lab.patch(ram, at, bytes([ram[at - L.RAM] & ~6 | v << 1]))
    old = lab.read(3, 1, 1)[0]
    for at in cand:                                          # the byte behind HR 1's low half
        w = lab.read(3, 1, 1, hr1(lab.ram, 1))
        if not isinstance(w, str) and w[0] == old & ~6 | 2 and (old >> 1 & 3) != 1:
            break
    else:
        return print("%s: HR 1 not found" % name)
    ram = hr1(lab.ram, 1)
    lab.read(3, 247, 1, ram)
    usual = lab.after()
    v = lab.read(3, 248, 1, ram)
    now = lab.after()
    more = lab.reads(3, 248, 1, ram) - lab.reads(3, 247, 1, ram)
    state = [L.RAM + i for i in range(len(now)) if (ram[i], now[i]) == (0, 4) and usual[i] == 0 and i not in lab.own()]
    if not state:
        return print("%s App 0x%02X: a read at 248 is like any other: %s, loads of its own: %d" % (name, lab.ver, v, len(more)))
    state = state[0]
    more |= {L.RAM + i for i in range(len(now)) if now[i] != usual[i] and i not in lab.own()}
    got = sorted(lab.reads(3, 248, 1, lab.patch(ram, state, b"\2")) - lab.reads(3, 247, 1, ram) - {state} - more)
    if not got:
        return print("%s App 0x%02X: state %08x, no answer found; first read: %s" % (name, lab.ver, state, v))
    data = got[0]
    print("%s App 0x%02X: HR 1 at %08x, state %08x, meter's answer at %08x" % (name, lab.ver, at, state, data))
    ram = lab.patch(ram, data, struct.pack("<HHHB", 100, 200, 300, 5))
    for std in (False, True):
        for s in range(6):
            r = lab.patch(ram, state, bytes([s]))
            v = lab.read(3, 248, 6, r, std)
            now = lab.after()
            side = {"%08x" % (L.RAM + i): (r[i], now[i]) for i in {state - L.RAM} | {x - L.RAM for x in more} if now[i] != r[i]}
            w = lab.read(3, 247, 7, r, std)
            print("   %s state %d: from 248: %-38s changes %s; from 247: %s" % ("no serial" if std else "serial   ", s, v, side, w[1:] if not isinstance(w, str) else w))
    for v in (0, 2, 3):
        r = lab.patch(hr1(ram, v), state, b"\0")
        print("   HR 1 bits 1-2 = %d: %s, state then %d" % (v, lab.read(3, 248, 6, r), lab.after()[state - L.RAM]))
    # an ordinary read afterwards isn't disturbed: which registers move in a long read from 248?
    long = {s: lab.read(3, 248, 100, lab.patch(ram, state, bytes([s]))) for s in (1, 2)}
    plain = lab.read(3, 200, 127, lab.patch(ram, state, b"\1"))
    print("   from 248, 100 registers, against a read from 200: state 1 differs at %s, state 2 at %s" % tuple(
        [248 + i for i in range(79) if long[s][i] != plain[48 + i]] if not isinstance(long[s], str) else long[s] for s in (1, 2)))


if __name__ == "__main__":
    for n in L.names(*(sys.argv[1:] or ["FAAB", "FCAA"])):
        run(n)
