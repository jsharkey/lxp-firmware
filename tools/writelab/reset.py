#!/usr/bin/env python3
"""What a factory reset (HR 11 bit 1) does with each holding register: write a value that isn't the default, reset, read.

    python3 reset.py MODEL      (one model per process) writes reset-MODEL.json, and prints the registers that aren't simply "default"

Two different values per register. "default": both end at the same value; "kept": both are still there.
Control: the values must read back before the reset, or the register is left out ("not written").
"""
import json
import sys

from sweep import LADDER, control
from wrcore import CLOCK, Dev


def main():
    for m in sys.argv[1:]:
        d = Dev(m)
        assert control(d) == (True, True)
        d.go()
        start = d.bank()
        a = d.w(11, 2)
        plain = d.bank()
        out = {}
        for r in d.regs:
            got = []
            for v in [start[r] ^ 1 << b for b in range(16)] + LADDER + [start[r] - k for k in (1, 2, 5, 20, 21)] + [start[r] + k for k in (1, 2, 5, 20, 21)]:
                if len(got) == 3 or not 0 <= v <= 0xFFFF:
                    continue
                d.go()
                if r == 11 or d.w(r, v) != "ok" or d.bank()[r] in [start[r]] + [g[0] for g in got]:
                    continue
                w = d.bank()[r]
                if d.w(11, 2) != "ok":
                    continue
                got.append((w, d.bank()[r]))
            ends = {g[1] for g in got}
            out[r] = dict(start=start[r], plain=plain[r], got=got, end="not written" if not got else "one value only" if len(got) == 1 and ends != {plain[r]} else
                          "kept" if all(x == y for x, y in got) else "default" if ends == {plain[r]} else "other")
        # bits that a reset leaves alone, in words where it changes others
        for r, x in out.items():
            if x["end"] != "other":
                continue
            keep = []
            for b in range(16):
                d.go()
                if d.w(r, start[r] ^ 1 << b) == "ok" and d.bank()[r] == start[r] ^ 1 << b:
                    d.w(11, 2)
                    if (d.bank()[r] ^ plain[r]) >> b & 1:
                        keep.append(b)
            x["kept bits"] = keep
            print("   HR", r, "keeps bits", keep)
        json.dump(out, open("reset-%s.json" % m, "w"))
        print("==", m, "HR 11 = 2:", a, "changed from the start state:", {r: (start[r], plain[r]) for r in start if start[r] != plain[r]})
        for e in ("kept", "other", "one value only", "not written"):
            print("  ", e, {r: x["got"] if e in ("other", "one value only") else 0 for r, x in out.items() if x["end"] == e} if e in ("other", "one value only") else [r for r in out if out[r]["end"] == e])
        print("   default:", sum(x["end"] == "default" for x in out.values()))


if __name__ == "__main__":
    main()
