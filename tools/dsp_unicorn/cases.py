#!/usr/bin/env python3
"""Make and compare test cases for the Unicorn C28x core. See README.md.

  cases.py insns IMAGE LISTING OUT [K] [SEED]     K random states for every distinct instruction in the image, run in place
  cases.py funcs IMAGE FUNCTIONS.csv OUT [K]      whole functions with random inputs, K each
  cases.py isr IMAGE OUT [K]                      the big interrupt handler, copied to RAM as start-up does
  cases.py diff CASES REF NEW LISTING [-v]        compare two outputs
LISTING: address, mnemonic, text, tab separated, as Ghidra disassembled it.
"""
import sys, re, random, csv, struct, collections
BASE = 0x80000; ARENA = 0x9000; NAR = 0x400; STOP = 0x7F0
NAMES = 'ACC P XT XAR0 XAR1 XAR2 XAR3 XAR4 XAR5 XAR6 XAR7 SP DP PC RPC ST0 ST1 IER R0H R1H R2H R3H R4H R5H R6H R7H STF'.split()
WIDE = re.compile(r'(MOVL|MOVDL|ADDL|SUBL|SUBRL|CMPL|ADDUL|SUBUL|SUBCUL|MAXL|MINL|IMPYL|IMPYXUL|MOV32|PUSH|POP|IRET|U?I32TOF32|MPYF32|ADDF32|SUBF32|SAVE)\b')
ST1 = 1 << 11 | 1 << 9 | 1 << 3


def listing(p):
    return {int(f[0], 16): (f[1], f[2]) for f in (l.rstrip('\n').split('\t') for l in open(p)) if len(f) > 2}


def val(r, bits=32):
    m = (1 << bits) - 1; k = r.randrange(8)
    if k < 3: return r.getrandbits(bits)
    if k == 3: return r.choice([0, 1, 2, m, m - 1, m >> 1, (m >> 1) + 1, 0x7fff, 0x8000, 0xffff, 0x10000 & m, 0x3fffffff & m, 0x40000000 & m])
    if k == 4: return r.randrange(256)
    if k == 5: return -r.randrange(1, 256) & m
    if k == 6: return r.getrandbits(bits) >> r.randrange(bits)
    return r.getrandbits(16) << (bits - 16) if bits > 16 else r.getrandbits(8) << 8


def fval(r):
    k = r.randrange(8)
    if k == 0: return r.choice([0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000, 0xff800000, 0x477fff00, 0x47800000, 0x4f000000, 0x7f7fffff, 0x00800000])
    if k == 1: return r.getrandbits(32) if r.random() < .3 else r.randrange(-40000, 90000) & 0xffffffff
    if k == 2: return struct.unpack('<I', struct.pack('<f', r.randrange(-70000, 70000) / 2))[0]
    return r.getrandbits(1) << 31 | r.randrange(0x60, 0xa0) << 23 | r.getrandbits(23)


def write(path, base, blobs, cases):
    b = lambda a, w: struct.pack('<II%dH' % (len(w) + len(w) % 2), a, len(w) + len(w) % 2, *w, *[0] * (len(w) % 2))
    with open(path, 'wb') as f:
        f.write(b'C28T' + struct.pack('<III', len(base), len(blobs), len(cases)))
        for a, w in base + blobs: f.write(b(a, w))
        for c in cases: f.write(struct.pack('<29I', *c))
    print(len(cases), 'cases')


def image(p):
    d = open(p, 'rb').read(); return list(struct.unpack('<%dH' % (len(d) // 2), d[:len(d) // 2 * 2]))


def insns(img, ls, out, k, seed):
    r = random.Random(seed); im = image(img); L = listing(ls); addrs = sorted(L); seen = {}
    for i, a in enumerate(addrs[:-1]):
        n = addrs[i + 1] - a; m, t = L[a]
        if m in ('ITRAP0', 'ITRAP1', 'IDLE', 'ESTOP0') or n > 4: continue
        if m == 'RPT': n += (addrs[i + 2] - addrs[i + 1]) if i + 2 < len(addrs) else 0; t += ' || ' + L[addrs[i + 1]][1]
        key = tuple(im[a - BASE:a - BASE + n])
        if m in ('LB', 'LCR', 'LC', 'FFC') and r.random() > .1: continue      # the same but for the address
        if key not in seen: seen[key] = (a, t)
    blobs = [(ARENA, [val(r, 16) for _ in range(NAR)]) for _ in range(256)]; cases = []
    for a, t in seen.values():
        ind = {int(x) for x in re.findall(r'\*[+-]*X?AR(\d)', t)}; ix = re.findall(r'\[AR([01])\]', t); wide = bool(WIDE.search(t))
        for j in range(k):
            x = [val(r) for _ in range(8)]
            odd = 0 if wide else r.randrange(2)
            for n in ind: x[n] = ARENA + r.randrange(0x40, 0x100) * 2 + odd
            for n in ix: x[int(n)] = (r.getrandbits(16) << 16) | r.randrange(0x40) * (2 if wide else 1)
            sp = ARENA + r.randrange(0x60, 0x100) * 2 + (0 if wide else r.randrange(2))
            if r.random() < .02 and '*' not in t and '@SP' in t: sp = val(r, 16)
            st0 = r.getrandbits(16); fr = [fval(r) for _ in range(8)]
            if r.random() < .5: st0 = st0 & ~0x380 | 0x80                    # PM = 1, no shift, the usual one
            cases.append([val(r), val(r), val(r), *x, sp, (ARENA >> 6) + r.randrange(16), a, r.getrandbits(22), st0,
                          ST1 | r.getrandbits(16) & 0xF053, r.getrandbits(16), *fr, r.getrandbits(7) | r.randrange(2) << 9, r.randrange(256), 1])
    r.shuffle(cases); write(out, [(BASE, im)], blobs, sorted(cases, key=lambda c: c[27]))


def inputs(r):
    k = r.randrange(3)
    f = [lambda: r.choice([r.randrange(6000), r.randrange(6000), r.randrange(6000), r.randrange(2)]), lambda: val(r, 16),
         lambda: r.choice([r.getrandbits(16), r.randrange(8000), r.randrange(4), 0])][k]
    return 0xA000, [f() for _ in range(0x3000)]


def regs(r, pc, wide=True):
    return [val(r) if wide else 0, 0, val(r) if wide else 0, *[0xA000 + 2 * r.randrange(0x1700) if wide else 0x1110 * i for i in range(8)],
            0x500, 0, pc, STOP, 0x80, ST1, 0] + [0] * 8 + [0x200]


def funcs(img, csvf, out, k):
    r = random.Random(2); im = image(img); cases = []
    blobs = [inputs(r) for _ in range(k * 4)]
    for row in csv.DictReader(open(csvf)):
        a = int(row['address'], 16)
        if BASE <= a < BASE + len(im): cases += [regs(r, a) + [r.randrange(len(blobs)), 0] for _ in range(k)]
    ram = (0x8000, im[0x10108:0x10108 + 0x1da7])
    write(out, [(BASE, im), ram], blobs, sorted(cases, key=lambda c: c[27]))


def isr(img, out, k):
    r = random.Random(3); im = image(img)
    write(out, [(BASE, im), (0x8000, im[0x10108:0x10108 + 0x1da7])], [inputs(r) for _ in range(k)],
          [regs(r, 0x8000, False) + [i, 0] for i in range(k)])


def results(p):
    d = open(p, 'rb').read(); d = struct.unpack('<%dI' % (len(d) // 4), d); i = 0
    while i < len(d):
        n = d[i + 28]; yield d[i], d[i + 1:i + 28], dict(zip(d[i + 29:i + 29 + 2 * n:2], d[i + 30:i + 29 + 2 * n:2])); i += 29 + 2 * n


def diff(cs, ref, new, ls, verbose=False):
    d = open(cs, 'rb').read(); nc = struct.unpack('<I', d[12:16])[0]; L = listing(ls)
    C = [struct.unpack('<29I', d[len(d) - 116 * (nc - i):len(d) - 116 * (nc - i - 1) or None]) for i in range(nc)]
    st = collections.Counter(); bad = collections.defaultdict(list); tot = collections.Counter(); A = list(results(ref)); B = list(results(new))
    assert len(A) == len(B) == nc, (len(A), len(B), nc)
    for c, x, y in zip(C, A, B):
        one = c[28] & 1; key = L.get(c[13], ('?',))[0] if one else '%x' % c[13]
        if x[0]: st['reference did not finish'] += 1; continue
        tot[key] += 1; e = []
        why = {0x106: 'wild pointer', 0x107: 'wild pointer', 0x108: 'wild pointer', 0x115: 'ESTOP0'}.get(y[0])
        if y[0] == 0x10a:
            m = L.get(y[1][13], ('?',))[0]
            why = 'needs ' + ('floating point' if re.search('F32|F16|MOVIZ|MOVST0|MOVXI', m) else m)
        if why: st[why] += 1; continue
        if y[0]: e.append('status %x' % y[0])
        else:
            for n, u, v in zip(NAMES, x[1], y[1]):
                if n == 'ST1': u &= 0x1fff; v &= 0x1fff                          # not ARP
                if n == 'RPC': u &= 0x3fffff
                if u != v: e.append('%s %x/%x' % (n, u, v))
            for w in sorted(set(x[2]) | set(y[2])):
                if x[2].get(w) != y[2].get(w): e.append('[%x] %s/%s' % (w, *('%x' % m[w] if w in m else '-' for m in (x[2], y[2]))))
        st['differ' if e else 'agree'] += 1
        if e: bad[key].append((c, e))
    print(dict(st), len(tot), 'mnemonics' if C[0][19] & 1 else 'functions')
    for k, v in sorted(bad.items(), key=lambda kv: -len(kv[1])):
        print('%-10s %d of %d' % (k, len(v), tot[k]))
        for c, e in v[:3 if not verbose else 12]:
            print('   %x %s | ACC %x P %x XT %x ST0 %x | %s' % (c[13], L.get(c[13], ('', ''))[1], c[0], c[1], c[2], c[15], '; '.join(e[:6])))
    return bool(bad)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'insns': insns(a[1], a[2], a[3], int(a[4]) if len(a) > 4 else 8, int(a[5]) if len(a) > 5 else 1)
    elif a[0] == 'funcs': funcs(a[1], a[2], a[3], int(a[4]) if len(a) > 4 else 8)
    elif a[0] == 'isr': isr(a[1], a[2], int(a[3]) if len(a) > 3 else 100)
    elif a[0] == 'diff': sys.exit(diff(*a[1:5], '-v' in a))
    else: sys.exit(__doc__)
