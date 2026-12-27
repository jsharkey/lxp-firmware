#!/usr/bin/env python3
"""Does a routine of a DSP image react to one setting bit? The routine alone, on N random states (all RAM words it and its callees name), once with the bit 0 and
once with 1; counts the states in which the return value or a written word differs. The same states (by the words of the first image) on both images.
    dsp_toggle.py N IMG FN WORD MASK [IMG FN WORD MASK ...] [-- WORD=VALUE ... fixed words, addresses of the first image]"""
import random
import re
import sys
import dlab


def words(img, fn, fs, seen=None, depth=2):
    """RAM words named by a routine and its callees"""
    seen = {} if seen is None else seen
    if fn in seen or fn not in fs:
        return seen
    seen[fn] = {int(x, 16) for x in re.findall(r"DAT_0000(9[4-9a-f][0-9a-f]{2})", fs[fn])}
    if depth:
        for x in set(re.findall(r"FUN_(\w{8})", fs[fn])):
            words(img, int(x, 16), fs, seen, depth - 1)
    return seen


def main(n, cases, fixed):
    ref, rf = cases[0][0], cases[0][1]
    order = sorted(set().union(*words(ref, rf, dlab.funcs(ref)).values()))
    rnd = random.Random(7)
    states = []
    for _ in range(n):
        s = {a: rnd.choice((0, 1, rnd.randrange(16), rnd.randrange(300), rnd.randrange(6000), rnd.randrange(65536), 1 << rnd.randrange(16))) for a in order}
        s.update({a: rnd.choice(v) for a, v in fixed.items()})
        states.append(s)
    res = {}
    for img, fn, word, mask in cases:
        fs = dlab.funcs(img)
        m = {a: a for a in order}
        if img != ref:
            m = {}
            a, b = words(ref, rf, dlab.funcs(ref)), None
            m = dlab.amap(ref, rf, img, fn)
            for f in a:                                        # callees that pair up
                if f != rf and f in m and m[f] in fs and f in dlab.funcs(ref):
                    for x, y in dlab.amap(ref, f, img, m[f]).items():
                        m.setdefault(x, y)
        own = sorted(set().union(*words(img, fn, fs).values()))
        d = dlab.D(img)
        d.hook(*{int(x, 16) for f in words(img, fn, fs) for x in re.findall(r"FUN_(0000[89][0-9a-f]{3})", fs[f])} or {0x8000})
        diff, outs, ex = 0, [], None
        for s in states:
            got = []
            for on in (0, mask):
                d.back()
                for a, v in s.items():
                    if a in m and 0x9400 <= m[a] < 0x9F00:
                        d.w(m[a], v)
                d.w(word, d.r(word) & ~mask & 0xFFFF | on)
                try:
                    ret = d.call(fn, limit=30000) & 0xFFFFFFFF
                except Exception as e:
                    got.append(str(e))
                    continue
                got.append((ret if "return" in fs[fn] and "void FUN" not in fs[fn].split("{")[0] else 0, tuple(d.r(a) for a in own if a != word)))
            if got[0] != got[1]:
                diff += 1
                ex = ex or [("%x" % a, "%x -> %x" % (x, y)) for a, x, y in zip([a for a in own if a != word], got[0][1], got[1][1]) if x != y][:6] if not isinstance(got[0], str) and not isinstance(got[1], str) else "error"
            outs.append(got[0])
        print("  %s %x, word %x mask %x: %d words mapped of %d; the bit changes the outcome in %d of %d states; %d different outcomes over the states; errors %d; e.g. %s"
              % (img, fn, word, mask, sum(a in m for a in order), len(order), diff, n, len({repr(o) for o in outs}), sum(isinstance(o, str) for o in outs), ex), flush=True)
        d.close()


if __name__ == "__main__":
    a = sys.argv[1:]
    fixed = {}
    if "--" in a:
        i = a.index("--")
        fixed = {int(x.split("=")[0], 16): [int(y, 16) for y in x.split("=")[1].split(",")] for x in a[i + 1:]}
        a = a[:i]
    c = [(a[i], int(a[i + 1], 16), int(a[i + 2], 16), int(a[i + 3], 16)) for i in range(1, len(a), 4)]
    main(int(a[0]), c, fixed)
