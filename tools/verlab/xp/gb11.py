#!/usr/bin/env python3
"""
GridBOSS App 0x11 in the rig of tools/gridboss_behave.py, so that one stimulus can be run on 0x11, 0x13, 0x14 and 0x16 (read-only RE tool).

    . env.sh; python3 gb11.py            # runs every check of gridboss_behave.py that 0x11 can take, with the old register numbers

The functions and variables of 0x11 are the matches of 0x13's (vlab.carry). `final` turns today's register number into the number that a version serves.
"""
import os
import sys

import vlab as V
import gridboss_behave as G

IMG = {"11": "lux0997", "13": "eg40168", "14": "na0269", "16": "eg40195"}
_F, _S, _ = G.SYM["13"]
_c = lambda a: V.carry(a, "eg40168", "lux0997")
G.SYM["11"] = ({k: _c(v) for k, v in _F.items()}, {k: _c(v) for k, v in _S.items()}, (0x0800E734, 0x20006B80, 0x0801AF3C))
G.SYM["11"][1]["gen_ctl"] = 0x20007F48                          # by reading `select`: the match fails there
OLD = {555: 149, 556: 150, 578: 143, 579: 144, 584: 144, **{r: r - 435 for r in range(567, 578)}, **{r: r - 435 for r in range(580, 584)},
       **{r: r - 433 for r in range(585, 596)}}


def final(ver, reg):
    if ver == "11":
        return OLD.get(reg, reg)
    return reg + 1 if ver == "13" and reg >= 555 else reg


class Unit(G.GridBoss):
    def __init__(self, ver):
        super().__init__(ver, os.path.join(V.R.DIR, "img", V.full(IMG[ver]) + ".bin"))

    def raw(self, reg):
        return self.frame(4, reg)

    def ir(self, reg):                                    # today's number
        return self.frame(4, final(self.v, reg))


if __name__ == "__main__":
    for ver in sys.argv[1:] or ("11", "13"):
        g = Unit(ver)
        for c in G.CHECKS:
            if c in (G.check_lock, G.check_average, G.check_inherited, G.check_overcurrent) and "--all" not in sys.argv:
                continue
            try:
                c(g)
            except Exception as e:                        # noqa: BLE001
                print("--", ver, c.__name__, "can't run:", repr(e)[:150], flush=True)
