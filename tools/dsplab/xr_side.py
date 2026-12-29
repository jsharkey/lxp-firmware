"""XR 60: the tests of tools/xr60_behave.py on DSP xx08 and xx0B as well as xx09, for a comparison setting by setting. The routine and RAM
addresses written there for xx09 are carried over to the others with wmap.py.
    python3 xr_side.py xx09|xx08|xx0B [GROUP...]      one JVM per group, 1-3 minutes each
The settings frames come from App FCAA-07 for all, so xx08 gets the frames of a newer App than it ships with and xx0B those of an older one. Routines run alone.
A group stops at the first address that has no counterpart; that is printed."""
import os, sys, bisect
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/tools", os.path.dirname(os.path.abspath(__file__))]
VER = sys.argv[1]
N = {"xx09": "eg40267_FCAA-xx09_DSP_260715", "xx08": "eg40260_FCAA-xx08_DSP_260330", "xx0B": "eg40278_FCAA-xx0B_DSP_20261104"}[VER]
os.environ["DSP_PROJECT"] = "%s/proj/%s/%s/%s.bin" % (os.environ["LXP_WORK"], N, N, N)
import dsp_emu, xr60_dsp, xr60_behave as B
from wmap import Map, dump
M = Map("eg40267", "eg40278" if VER == "xx0B" else "eg40260")
used = {}
MAN = {0x1277e: 0x1273e, 0x12b0b: 0x12aca, 0x12b0c: 0x12acb, 0x12b0d: 0x12acc, 0x12b0e: 0x12acd} if VER == "xx08" else {}      # by hand, from the same routines
def fn(a):
    if VER == "xx09": return a
    if a not in used:
        if a not in dump("eg40267"):                       # an entry in the middle of a listed function: same distance from it
            b = max(x for x in dump("eg40267") if x < a); used[a] = M.fn(b) + a - b
        else: used[a] = M.fn(a)
    return used[a]
def ram(w):
    if VER == "xx09" or not 0x11000 <= w < 0x13000: return w
    if w in MAN: return MAN[w]
    try: return M.word(w)
    except KeyError:
        ks = sorted(k for k in M.votes if len(M.votes[k]) == 1 and k < 0x20000); i = bisect.bisect(ks, w)
        if 0 < i < len(ks):
            a, b = ks[i - 1], ks[i]; da, db = [next(iter(M.votes[k])) - k for k in (a, b)]
            if da == db: return w + da
        raise SystemExit("no counterpart for RAM word %x" % w)
class Dsp(dsp_emu.DspSim):
    def w(s, a, *v):
        if len(v) > 1 and 0x11000 <= a < 0x13000:
            for i, x in enumerate(v): super().w(ram(a) + i, x)
        else: super().w(ram(a), *v)
    def r(s, a, n=None): return super().r(ram(a), n)
    def call(s, f, *a, **k): return super().call(fn(f), *a, **k)
    def hook(s, *f): return super().hook(*[fn(x) for x in f])
B.DspSim = Dsp
if __name__ == "__main__":
    if VER != "xx09":
        for a in list(dump("eg40267")):                    # line up everything that is close to identical first
            if len(dump("eg40267")[a]) > 20:
                try: M.fn(a)
                except (KeyError, IndexError): pass
        print("parser %x, STUB %x, SYSTYPE word %x" % (fn(xr60_dsp.PARSE), fn(xr60_dsp.STUB), ram(B.SYSTYPE)), flush=True)
    for g in sys.argv[2:] or ("grid", "reactive", "active", "switches", "offgrid", "readings", "response"):
        r = B.Rig(); print("== " + g, flush=True)
        try: getattr(B, g)(r)
        except (SystemExit, Exception) as e: print("STOPPED:", type(e).__name__, e, flush=True)
        r.d.close()
