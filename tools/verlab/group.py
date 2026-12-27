#!/usr/bin/env python3
"""
Which words of record 7 make the group's load in IR 24, 25, 114 and 170: each of the ten words set alone to 3000 (30 kW) on a base of 1000 each (read-only RE tool).

    REGVER_DIR=... python3 group.py [PART ...]

3 units, master, states 0x04 and 0x40/0x80. A word that counts moves the register by 2000 x 10 W / 3 = +-6667 W; word 4 (bytes 7-8) alone counts with one unit.
Control: the base alone, twice, gives the same value.
"""
import sys

import scen
import verlab as V

if __name__ == "__main__":
    for part in sys.argv[1:] or ["lux1078", "eg40133", "ind0034", "eu0308", "lux1313", "lux1452"]:
        w = V.World(part)
        w.page = 6
        wake = w.snap()
        for units in (3, 1):
            for st in (0x04, 0x40, 0x80):
                rows = {}
                for k in (None, None, *range(10)):
                    w.back(wake)
                    w.turn = 0
                    g = {"g%d" % i: 1000 for i in range(10)}
                    g["g0"] = 1500                       # keeps the sums above 0
                    if k is not None:
                        g["g%d" % k] += 2000
                    w.feed(scen.frames(dict(f4=scen.MASTER, units=units, role=0x10, **g)), state=st)
                    w.run(1500)
                    v = [w.ir(r) for r in (24, 25, 114, 170)]
                    if k is None:
                        assert rows.get("base", v) == v, "control"
                        rows["base"] = v
                    else:
                        rows[k + 1] = v
                b = rows.pop("base")
                eff = {n: " ".join("w%d%+d" % (k, r[i] - b[i]) for k, r in rows.items() if r[i] != b[i]) or "-" for i, n in enumerate(("IR 24", "IR 25", "IR 114", "IR 170"))}
                print(V.ver(part), "units", units, "state %02x" % st, "base", b, eff, flush=True)
