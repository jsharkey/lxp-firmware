#!/usr/bin/env python3
"""Which UARTs of an App serve registers? Sends the same reads to every UART at the baud rate its registers are set to.

    python3 modbus_ports.py MODEL [HR1 value ...]

First with the settings as they are, then after the App itself has stored each given value of HR 1 (0x10 write to HR 0-1; the
meter port's use depends on it). USART3 is the control that must answer; a UART whose baud register is 0 must not.
"""
import sys

from modbus_probe import *


def scan(b, title, base):
    w = b.w
    for name, p in w.ports.items():
        w.restore(base)
        baud = p.baud
        if not baud:
            print(title, name, "not set up", flush=True)
            continue
        w.baud, out = baud, []
        for f in (D(3, 15, 1, SN), P(3, 15, 1), D(4, 0, 2, SN), D(3, 15, 1, SN, 2)):
            w.heard(name)
            w.send(f, name)
            w.run(WAIT[b.m])
            out.append(w.heard(name).hex()[:60] or "-")
        print(title, name, baud, "->", p.baud, out, flush=True)
    w.baud = w.ports[REGISTER_PORT].baud


if __name__ == "__main__":
    b = Bench(sys.argv[1])
    print(b.setup[-2:])
    scan(b, "as is:", b.base)
    for v in sys.argv[2:]:
        b.start()
        words = parse(b.go(D(3, 0, 2, SN)))["words"]
        r = b.go(req16(0, [words[0], int(v, 0)], SN))
        b.w.run(3000)
        print("HR 0-1 were", words, "write reply", r.hex(), "now", parse(b.go(D(3, 0, 2, SN))), flush=True)
        scan(b, "HR 1 = %s:" % v, b.w.snapshot())
