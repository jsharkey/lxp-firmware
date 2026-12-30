#!/usr/bin/env python3
"""Check the core's FPU and TMU results against exact arithmetic written from SPRUHS1C, not from the core.
   fpu_check.py C28RUN SCRATCH_DIR [CASES_PER_FORM] [SEED]"""
import sys, random, subprocess, collections, math
from fractions import Fraction as F
import cases
LVF, LUF, NF, ZF, NI, ZI, TF, RND = 1, 2, 4, 8, 16, 32, 64, 512
INF = 0x7f800000; SIGN = 1 << 31; TINY = F(1, 1 << 126); BIG = F(2) ** 128


def dec(v):
    """value of a float: denormal = 0, infinity and NaN = +-inf"""
    e = v >> 23 & 255; s = -1 if v >> 31 else 1
    if e == 0: return F(0)
    if e == 255: return s * math.inf
    return s * F(v & 0x7fffff | 0x800000) * F(2) ** (e - 150)


def rnd(x, nearest):
    n = x.numerator // x.denominator; rest = x - n
    return n + (nearest and (rest > F(1, 2) or rest == F(1, 2) and n & 1))


def enc(x, nearest):
    """(bits, flags) of an exact nonzero Fraction"""
    s = SIGN if x < 0 else 0; x = abs(x); e = x.numerator.bit_length() - x.denominator.bit_length()
    if F(2) ** e > x: e -= 1
    m = rnd(x / F(2) ** (e - 23), nearest)
    if m == 1 << 24: m >>= 1; e += 1
    if e > 127: return s | INF, LVF
    if e < -126: return s, LUF
    return s | (e + 127) << 23 | m & 0x7fffff, 0


def arith(op, a, b, near):
    x, y = dec(a), dec(b)
    if op == '-': y = -y; b ^= SIGN
    if math.inf in (abs(x), abs(y)):
        if op == '*': return None if x == 0 or y == 0 else ((a ^ b) & SIGN | INF, 0)
        return None if abs(x) == abs(y) and x != y else ((SIGN if (x if abs(x) == math.inf else y) < 0 else 0) | INF, 0)
    r = x * y if op == '*' else x + y
    return (None, 0) if r == 0 else enc(r, near)            # sign of zero not compared


def div(a, b):
    x, y = dec(a), dec(b); s = (a ^ b) & SIGN; xi = abs(x) == math.inf; yi = abs(y) == math.inf
    if yi: return (s | INF if xi else 0), LUF
    if xi or y == 0: return (s | INF if x else 0), LVF
    if x == 0: return 0, 0
    r, f = enc(x / y, True); return (r if r & ~SIGN else 0), f


def sqrt(a):
    x = dec(a)
    if x == 0: return 0, 0
    if x < 0: return 0, LVF
    if x == math.inf: return INF, LVF
    n = x.numerator * x.denominator << 80; r = math.isqrt(n)          # sticky bit for the rounding
    return enc(F(2 * r + (r * r != n), x.denominator << 41), True)


def cond(c, f):
    z, n = bool(f & ZF), bool(f & NF)
    return [not z, z, not z and not n, not n, n, z or n, 0, 0, 0, 0, f & TF, not f & TF, f & LUF, f & LVF, 1, 1][c]


def moved(f, v, ints):
    f &= ~(ZF | NF); f |= ZF if not v >> 23 & 255 else NF if v >> 31 else 0
    if ints: f = f & ~(ZI | NI) | (0 if v else ZI) | (NI if v >> 31 else 0)
    return f


def toint(v, bits, signed, near):
    x = dec(v); lo, hi = (-(1 << bits - 1), (1 << bits - 1) - 1) if signed else (0, (1 << bits) - 1)
    if abs(x) == math.inf: x = F(hi if x > 0 else lo)
    n = rnd(abs(x), near) * (-1 if x < 0 else 1); return max(lo, min(hi, n)) & 0xffffffff


def forms(r):
    """name, words, model(regs, stf) -> {register: value}, stf.  The registers are R0H..R7H."""
    a, b, c = (r.randrange(8) for _ in range(3)); w3 = c << 6 | b << 3 | a; w2 = b << 3 | a; i = cases.fval(r) >> 16; o = []
    def three(name, op, fn): o.append((name, (op, w3), lambda R, f, fn=fn: res(a, fn(R[b], R[c], f), f)))
    def imm(name, k, fn): o.append((name + ' imm', (0xe800 | k << 6 | i >> 10, (i & 0x3ff) << 6 | w2), lambda R, f, fn=fn: res(a, fn(i << 16, R[b], f), f)))
    def res(d, x, f): return None if x is None else ({d: x[0]}, f | x[1])
    for n, op, k, s in (('MPYF32', 0xe700, 1, '*'), ('ADDF32', 0xe710, 2, '+'), ('SUBF32', 0xe720, 3, '-')):
        fn = lambda x, y, f, s=s: arith(s, x, y, f & RND); three(n, op, fn); imm(n, k, fn)
    three('DIVF32', 0xe274, lambda x, y, f: div(x, y)); o.append(('SQRTF32', (0xe277, w2), lambda R, f: res(a, sqrt(R[b]), f)))
    cmp_ = lambda x, y, f: f & ~(ZF | NF) | (ZF if dec(x) == dec(y) else NF if dec(x) < dec(y) else 0)
    o.append(('CMPF32', (0xe694, w2), lambda R, f: ({}, cmp_(R[a], R[b], f))))
    o.append(('CMPF32 imm', (0xe810 | i >> 13, (i & 0x1fff) << 3 | a), lambda R, f: ({}, cmp_(R[a], i << 16, f))))
    o.append(('CMPF32 0', (0xe5a0 | a,), lambda R, f: ({}, cmp_(R[a], 0, f))))
    q = r.choice([0, 1, 2, 3, 4, 5, 10, 11, 12, 13, 14, 15])
    o.append(('NEGF32', (0xe6a0 | q, w2), lambda R, f: (lambda v: ({a: v}, moved(f, v, 0) if q == 15 else f))(R[b] ^ (SIGN if cond(q, f) else 0))))
    o.append(('MOV32 reg', (0xe6c0 | q, w2), lambda R, f: (lambda v: ({a: v}, moved(f, v, 1) if q == 15 else f))(R[b] if cond(q, f) else R[a])))
    o.append(('ABSF32', (0xe695, w2), lambda R, f: (lambda v: ({a: v}, moved(f, v, 0)))(R[b] & ~SIGN)))
    for n, op, bits, sg in (('F32TOI32', 0xe688, 32, 1), ('F32TOUI32', 0xe68a, 32, 0), ('F32TOI16', 0xe68c, 16, 1), ('F32TOUI16', 0xe68e, 16, 0)):
        o.append((n, (op, w2), lambda R, f, bits=bits, sg=sg: ({a: toint(R[b], bits, sg, 0)}, f)))
        if bits == 16: o.append((n + 'R', (op, 0x8000 | w2), lambda R, f, bits=bits, sg=sg: ({a: toint(R[b], bits, sg, 1)}, f)))
    for n, op, bits, sg in (('I32TOF32', 0xe689, 32, 1), ('UI32TOF32', 0xe68b, 32, 0), ('I16TOF32', 0xe68d, 16, 1), ('UI16TOF32', 0xe68f, 16, 0)):
        def m(R, f, bits=bits, sg=sg):
            v = R[b] & (1 << bits) - 1; v -= (1 << bits) if sg and v >> bits - 1 else 0
            return {a: enc(F(v), True)[0] if v else 0}, f
        o.append((n, (op, w2), m))
    o.append(('MOVIZ', (0xe800 | i >> 13, (i & 0x1fff) << 3 | a), lambda R, f: ({a: i << 16}, f)))
    o.append(('MOVXI', (0xe808 | i >> 13, (i & 0x1fff) << 3 | a), lambda R, f: ({a: R[a] & 0xffff0000 | i}, f)))
    o.append(('ZERO', (0xe590 | a,), lambda R, f: ({a: 0}, f)))
    t = r.choice([RND, r.getrandbits(7) | RND]); v = r.getrandbits(11)
    o.append(('SETFLG', (0xe600 | t >> 5, (t & 31) << 11 | v), lambda R, f: ({}, f & ~t | v & t)))
    return o


def main(run, tmp, k=400, seed=1):
    r = random.Random(seed); img = []; cs = []; models = []
    for _ in range(k):
        for name, w, m in forms(r):
            R = [cases.fval(r) for _ in range(8)]
            if r.random() < .3: R[r.randrange(8)] = R[r.randrange(8)] ^ r.choice([0, 1, SIGN, SIGN | 1])
            f = r.getrandbits(7) | r.randrange(2) << 9; pc = cases.BASE + len(img); img += w
            cs.append([0] * 11 + [0x9100, 0, pc, 0, 0x80, cases.ST1, 0, *R, f, 0, 1]); models.append((name, w, R, f, m(R, f)))
    p = tmp + '/fpu'; cases.write(p + '.cas', [(cases.BASE, img + [0x7700] * 4)], [(0x9000, [0] * 4)], cs)
    subprocess.run([run, p + '.cas', p + '.new'], check=True)
    st = collections.Counter(); bad = collections.defaultdict(list)
    for (name, w, R, f, want), got in zip(models, cases.results(p + '.new')):
        if want is None: st['undocumented (inf - inf, 0 * inf)'] += 1; continue
        if got[0]: bad[name].append(('status %x' % got[0], w)); continue
        X = list(R); zero = None
        for d, v in want[0].items():
            if v is None: zero = d
            else: X[d] = v
        G = list(got[1][18:26])
        if zero is not None: X[zero] = 0; G[zero] &= ~SIGN
        if G == X and got[1][26] == want[1]: st['agree'] += 1
        else: bad[name].append(('%04x ' * len(w) % w, 'in', ' '.join('%x' % v for v in R), 'stf %x' % f, 'want', {'R%dH' % i: '%x/%x' % (x, g) for i, (x, g) in enumerate(zip(X, G)) if x != g}, 'stf %x/%x' % (want[1], got[1][26])))
    st['differ'] = sum(map(len, bad.values())); print(dict(st), len({m[0] for m in models}), 'forms')
    for n, v in bad.items():
        print(n, len(v)); [print('   ', *x) for x in v[:3]]
    return bool(bad)


if __name__ == '__main__': sys.exit(main(sys.argv[1], sys.argv[2], *map(int, sys.argv[3:])) if len(sys.argv) > 2 else __doc__)
