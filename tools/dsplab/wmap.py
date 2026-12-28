"""Maps functions and RAM words of one DSP image to another: functions by similarity of their decompiled text (match.py), words by lining up
the instructions of matched functions.
    python3 wmap.py REF TARGET FN...      prints target function, similarity, and word pairs
    m = Map(REF, TARGET); m.fn(0x8bb14); m.word(0x10baa)  (word() uses every function asked for so far)"""
import bisect, collections, difflib, functools, os, re, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import match
from dsp_tasks import lines
@functools.lru_cache(None)
def dump(image):
    return {int(k, 16): match.bag(p) for k, p in match.load(image).items() if re.fullmatch("[0-9a-f]{8}", k)}
@functools.lru_cache(None)
def listing(image):
    L = lines(image); return L, [l[0] for l in L], sorted(dump(image))
def body(image, a):
    """(operation, reference) from a to the first return that no jump goes past."""
    L, adr, st = listing(image); far, out = a, []
    for adr1, _, op, ref in L[bisect.bisect_left(adr, a):][:6000]:
        out.append((op, ref)); far = max([far] + [int(x, 16) for x in re.findall(r"->0*([0-9a-f]+):(?:UN)?CONDITIONAL_JUMP", ref) if int(x, 16) < a + 0x1800])
        if op.startswith("LRETR") and adr1 >= far: break
    return out
def norm(op): return re.sub(r"#0x[0-9a-f]{4,}", "#A", re.sub(r"@0x\w+", "@W", re.sub(r"0x000\w{5}", "J", op)))
def words(ref): return [int(x, 16) for x in re.findall(r"->0*([0-9a-f]{4,5}):(?:READ|WRITE|READ_WRITE|PARAM|DATA)", ref)]
class Map:
    def __init__(s, ref, tgt): s.a, s.b, s.f, s.votes = ref, tgt, {}, collections.defaultdict(collections.Counter)
    def fn(s, a, force=None):
        if a not in s.f:
            A = dump(s.a)[a]; best = sorted(((match.sim(A, b), k) for k, b in dump(s.b).items()), reverse=True)[0] if not force else (0, force)
            s.f[a] = best
            x, y = body(s.a, a), body(s.b, best[1])
            for i, j, n in difflib.SequenceMatcher(None, [norm(o) for o, _ in x], [norm(o) for o, _ in y], autojunk=False).get_matching_blocks():
                if n < 3: continue
                for (o1, r1), (o2, r2) in zip(x[i:i + n], y[j:j + n]):
                    w1, w2 = words(r1), words(r2)
                    if len(w1) == len(w2):
                        for p, q in zip(w1, w2): s.votes[p][q] += 1
        return s.f[a][1]
    def word(s, w):
        if w in s.votes:
            top = s.votes[w].most_common(2)
            if len(top) == 1 or top[0][1] > 2 * top[1][1]: return top[0][0]
            raise KeyError("%x is ambiguous in %s: %s" % (w, s.b, [("%x" % q, n) for q, n in s.votes[w].items()]))
        raise KeyError("%x not mapped in %s" % (w, s.b))
if __name__ == "__main__":
    m = Map(sys.argv[1], sys.argv[2])
    for a in sys.argv[3:]:
        a = int(a, 16); print("%x -> %x (%.2f)" % (a, m.fn(a), m.f[a][0]))
    print(" ".join("%x>%s" % (w, "/".join("%x" % q for q, _ in v.most_common(2))) for w, v in sorted(m.votes.items())))
