#!/usr/bin/env python3
"""
On which pages of the 18kPV's own screen does the App keep IR 114 and IR 153 up to date? (read-only RE tool)

    REGVER_DIR=... python3 lcdpages.py [PART ...]

The screen is asked for its page number and answers here with each page 0-63 in turn. 500 W come in from the grid and 300 W from the GEN port (AC couple on):
a register that is worked out must show it within 3 s. Then the page changes, the powers change, and the registers are read again: do they follow or freeze?
Controls: IR 27 (not from the screen's code) must follow on every page; the page the App heard must be the one sent.
"""
import sys

import scen
import verlab as V


def one(part):
    w = V.World(part)
    w.write(1, w.hr(1) | 1)
    w.bits(179, 0x800)
    w.page, base = 0, w.snap()
    live, bad = [], []
    for page in range(64):
        w.back(base)
        w.page = page
        w.feed(scen.frames(dict(ctin=5000, pgen=3000)))
        w.run(3000)
        v = w.ir(27, 114, 153)
        if v[0] != 500:
            bad.append(page)
        if v[1] or v[2]:
            live.append((page, v[1], v[2]))
    print("%s: IR 114, IR 153 worked out on pages %s; IR 27 wrong on %s" % (V.ver(part), " ".join("%d" % p for p, *_ in live), bad), {x[1:] for x in live}, flush=True)
    if live:
        home, other = live[0][0], next(p for p in range(20, 64) if p not in {x[0] for x in live})
        w.back(base)
        out = []
        for page, ct, gen in ((home, 5000, 3000), (other, 9000, 7000), (home, 9000, 7000)):
            w.page = page
            w.feed(scen.frames(dict(ctin=ct, pgen=gen)))
            w.run(5000)
            out.append("page %d with %d/%d W sent: IR 27 %d, 114 %d, 153 %d, 170 %d" % (page, ct / 10, gen / 10, *w.ir(27, 114, 153, 170)))
        print("   " + "; ".join(out), flush=True)


if __name__ == "__main__":
    for n in V.L.names(*(sys.argv[1:] or ["FAAB"])):
        one(n)
