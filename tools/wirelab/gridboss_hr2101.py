#!/usr/bin/env python3
"""Does a GridBOSS App serve HR 2101 over standard Modbus? Writes known values in the dongle's framing (the control), then reads both ways.

    python3 gridboss_hr2101.py IMAGE.bin [...]      whole requests over USART3, see modbus_wire.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from modbus_wire import *

SN = b"1234567890"
for path in sys.argv[1:]:
    w = Wire("gridboss", ticks=5500, path=path)
    for _ in range(12):
        if w.ask(req(3, 15, 1, SN, 0), wait=1100):
            break
    print(os.path.basename(path))
    for value in (0, 0x155):
        w.ask(req(6, 2101, value, SN, 0), wait=1100)
        d = parse(w.ask(req(3, 2101, 1, SN, 0), wait=1100))
        w.ask(plain(3, 64, 2, 0), wait=1100)
        a = w.ask(plain(3, 2101, 1, 0), wait=1100).hex()
        w.ask(plain(3, 7, 2, 0), wait=1100)
        b = w.ask(plain(3, 2101, 1, 0), wait=1100).hex()
        print("  HR 2101 = %#x: dongle framing reads %s; standard Modbus after a read of HR 64: %s, after HR 7: %s" % (value, d and d.get("words", d), a, b), flush=True)
