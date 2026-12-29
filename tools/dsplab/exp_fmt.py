"""Which settings format numbers (block 0, byte 10) each XP DSP takes the battery type from. HR 0 bits 8-9 are set to 2 (lithium) in the
App, its frames go into the DSP's parser, starting from the DSP's own defaults routine (type 1, lead-acid).
    python3 exp_fmt.py [xx08|xx09|x12|x11]
Routines run alone: defaults, frame parser."""
import sys
from rig_xp import Xp
from exp_xp import IM
DEF = {"xx08": 0x9A3CE, "xx09": 0x99731, "x12": 0x3F4CD2, "x11": 0x3F4C9D}
for v in sys.argv[1:] or DEF:
    c = IM[v]; r = Xp(c.get("m", "12k"), dsp=c["dsp"], parse=c["parse"], rx=c["rx"]); d = r.d
    d.restore(); d.call(DEF[v], limit=60000); d.snapshot()
    start = d.r(c["bt"]) >> 8 & 3
    own = r.blocks(1)[0][1][10]
    got = {}
    for f in [None] + list(range(10)):
        r.fmt = f
        r.load([(0, r.hr(0) & ~0x300 | 0x200)])
        got[f] = d.r(c["bt"]) >> 8 & 3
    print(v, "start type", start, "| the App sends format", own, "and the DSP ends with type", got.pop(None), "| by format:", got, flush=True)
    d.close()
