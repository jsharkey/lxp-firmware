#!/usr/bin/env python3
"""DSP routines alone on several images, with addresses carried over from one image by aligning the decompiled text.   (module; dlab.py REF ADDR IMG ADDR prints the map)
D("xx0B").call(fn); amap(ref, addr, img, addr) -> {data address in ref: address in img}"""
import collections
import difflib
import glob
import os
import re
import sys
FW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
sys.path[:0] = [FW + "/tools", FW + "/tools/dsplab"]
LX = os.environ["LXP_WORK"]


def full(n):
    f = [os.path.basename(x)[:-2] for x in glob.glob(LX + "/dspdump/*.c") if re.search(n + r"(?![0-9A-Z])", os.path.basename(x)) and ("C.AA" and re.search("C[CE]AA|FCAA", x))]
    assert len(f) == 1, (n, f)
    return f[0]


def funcs(n):
    return {int(p[4:12], 16): p for p in open(LX + "/dspdump/" + full(n) + ".c").read().split("// ===== ")[1:] if re.match(r"FUN_[0-9a-f]{8}|.{4}[0-9a-f]{8}\b", p)}


def toks(p):
    return re.findall(r"DAT_\w+|FUN_\w+|0x[0-9a-f]+|\w+|[^\s\w]", p[p.index("{"):])


def amap(ref, a, img, b):
    p, q = toks(funcs(ref)[a]), toks(funcs(img)[b])
    k = lambda t: ["D" if x.startswith("DAT_") else "F" if x.startswith("FUN_") else "S" if re.match(r"[a-z]+(Stack|Var)|param|in_|extra", x) else x for x in t]
    votes = collections.defaultdict(collections.Counter)
    for i, j, n in difflib.SequenceMatcher(None, k(p), k(q), autojunk=False).get_matching_blocks():
        for d in range(n):
            if p[i + d][:4] in ("DAT_", "FUN_"):
                votes[int(p[i + d][4:12], 16)][int(q[j + d][4:12], 16)] += min(n, 40)
    return {x: c.most_common(1)[0][0] for x, c in votes.items()}


class D:
    def __init__(self, n):
        name = full(n)
        os.environ["DSP_PROJECT"] = "%s/proj/%s/%s/%s.bin" % (LX, name, name, name)
        from dsp_emu import DspSim
        self.d = DspSim()
        self.d.snapshot()
        self.w, self.r, self.wl, self.rl, self.call, self.back, self.hook, self.reg, self.close = (getattr(self.d, x) for x in ("w", "r", "wl", "rl", "call", "restore", "hook", "reg", "close"))


if __name__ == "__main__":
    for a, b in sorted(amap(sys.argv[1], int(sys.argv[2], 16), sys.argv[3], int(sys.argv[4], 16)).items()):
        print("%x -> %x" % (a, b))
