#!/usr/bin/env python3
"""18kPV: IR 6 reason codes, DSP 0x2B against 0x1C.  Same random condition flags into the state handlers of both images (the generator of
tools/status18k.py), words carried over by wmap.py; prints which codes each gives and where they differ.   Usage: . env.sh; python3 ir6_2b.py [N]"""
import collections, os, random, sys
FW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [FW, FW + "/dsplab"]
import status18k as S
from wmap import Map
from dsp_emu import DspSim
N = int(sys.argv[1]) if len(sys.argv) > 1 else 60
P = lambda n: "%s/proj/%s/%s/%s.bin" % (os.environ["LXP_WORK"], n, n, n)
A, B = P("lux0952_FAAB-xx1C_Para075_20240619"), P("lux1453_FAAB-xx2B_Para075_20260928")
m = Map("lux0952", "lux1453")
H = {k: m.fn(v) for k, v in S.HANDLER.items()}
for f in (S.GRID, S.EPS, S.DIS, S.CHG, S.ENTER, 0x89406, 0x8C409, 0x8D077, 0x8916A, 0x966C1, 0x88AF9): m.fn(f)
print("handlers", {hex(k): "%x>%x %.2f" % (S.HANDLER[k], v, m.f[S.HANDLER[k]][0]) for k, v in H.items()})
class Rec(dict):
    pass
def run(d, enter, reason, plan):
    d.hook(enter); d.snapshot(); out = []
    for fn, words in plan:
        d.restore()
        for x, v in words.items(): d.w(x, v)
        d.w(reason, 0)
        try: d.call(fn); out.append(d.r(reason))
        except Exception as e: out.append(-1)
    return out
class Fake:
    def w(s, x, v): pass
q = random.Random(5); plan = []
for old, fn in S.HANDLER.items():
    if old in (1, 2): continue
    for _ in range(N): plan.append((old, S.seed(Fake(), q, old)))
# three words that wmap.py can't pair: taken from their neighbours' shift (inferred; the run compares both images' results)
near = {}
for x in (0x10433, 0x1155A, 0x116D7):
    for k in (1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6):
        try: near[x] = m.word(x + k) - k; break
        except KeyError: pass
print("by neighbour:", {hex(k): hex(v) for k, v in near.items()})
bad = set(); W = dict(near)
for x in {x for _, w in plan for x in w} - set(near):
    try: W[x] = m.word(x)
    except KeyError: bad.add(x)
print("words without a partner:", [hex(x) for x in sorted(bad)]); R2 = m.word(S.REASON); print("reason word %x" % R2)
os.environ["DSP_PROJECT"] = A
def sim(p):
    try: return DspSim(p)
    except TypeError: os.environ["DSP_PROJECT"] = p; return DspSim()
with sim(A) as d: a = run(d, S.ENTER, S.REASON, [(S.HANDLER[o], w) for o, w in plan])
with sim(B) as d: b = run(d, m.fn(S.ENTER), R2, [(H[o], {W[x]: v for x, v in w.items() if x in W}) for o, w in plan])
c = collections.defaultdict(collections.Counter)
for (o, _), x, y in zip(plan, a, b): c[o][(x, y)] += 1
for o, t in c.items(): print("state %02x: same %d of %d; differ (1C, 2B): %s" % (o, sum(n for (x, y), n in t.items() if x == y), sum(t.values()), ", ".join("%x>%x x%d" % (x, y, n) for (x, y), n in t.most_common() if x != y)))
print("codes seen on 1C:", " ".join("%x" % x for x in sorted(set(a)) if x > 0)); print("codes seen on 2B:", " ".join("%x" % x for x in sorted(set(b)) if x > 0))
print("stopped runs", a.count(-1), b.count(-1))
