#!/usr/bin/env python3
"""XR 60 (and controls): IR 4 for one CAN pack-voltage word (0x356 word 0), one value at a time.   . env.sh; python3 t_xrv.py MODEL
Control: the same words on the 18kPV give word / 10. The word is changed alone; the other frames are the standard set."""
import sys
from battlab import *
from t_silence import frames
if __name__ == "__main__":
    m = sys.argv[1]; r = Rig(m)
    for c in ((3, 0, 1, 2, 14, 17, 20, 21) if m == "xr60" else (0, 2, 20)):
        out = []
        for v in (0, 1, 750, 1020, 1180, 5300, 10200, 6553, 6554):
            r.load(r.base); r.brand(c); r.run(1500)
            fs = [(i, (le(v) + bytes(d)[2:]) if i == 0x356 else d) for i, d in frames(c, m)]
            for _ in range(3): r.can(*fs); r.run(1000)
            out.append("%d->%d" % (v, r.ir([4])[4]))
        print(m, "code", c, " ".join(out), flush=True)
