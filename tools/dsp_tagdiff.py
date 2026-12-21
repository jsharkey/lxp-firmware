#!/usr/bin/env python3
"""
Compare the 0x49 tag-record builders of two DSP images, field by field
(docs/56 section 5).

Input: two Ghidra decompile dumps (tools/ghidra/DecAll.java, $DEC_OUT) and the
name of each image's tag builder (12000XP CEAA-xx09: FUN_00092110; 6000XP
CCAA-xxxx12: FUN_003eeab6). The builder writes one frame byte per word as
`*(...)(param_1 + (ulong)(iStack_3 + k)) = EXPR;` inside `if (iStack_2 == TAG)`
branches; iStack_3 is the record start (0x14), so frame offset = k + 0x14.

For each tag and offset it prints both expressions and marks `!!` where their
shape differs once DSP variable names are replaced by V (the two chips put
their variables at different addresses, so names never match).

The dumps are decompiled proprietary code: keep them outside the repo.

Usage: python3 tools/dsp_tagdiff.py A.c FUN_A B.c FUN_B
"""
import re
import sys


def extract(path, fn):
    t = open(path).read()
    i = t.index("// ===== " + fn)
    j = t.find("// ===== ", i + 10)
    return t[i:j if j > 0 else None]


def parse(body):
    lines = []
    for line in body.splitlines():
        if lines and lines[-1].rstrip().endswith("="):
            lines[-1] += " " + line.strip()
        else:
            lines.append(line)
    tags, cur = {}, None
    for line in lines:
        m = re.search(r"if \(iStack_2 == (\w+)\)", line)
        if m:
            cur = int(m.group(1), 0)
            tags[cur] = {}
            continue
        m = re.search(r"iStack_3 \+ (\w+)\)\) =\s*(.*)", line)
        if m and cur is not None:
            tags[cur][int(m.group(1), 0)] = m.group(2).rstrip(";")
    return tags


def shape(e):
    return re.sub(r"DAT_[0-9a-f]+(\._\d_\d_)?", "V", e)


def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    a = parse(extract(sys.argv[1], sys.argv[2]))
    b = parse(extract(sys.argv[3], sys.argv[4]))
    for t in sorted(set(a) | set(b)):
        A, B = a.get(t, {}), b.get(t, {})
        print("== tag %d  A n=%d  B n=%d" % (t, len(A), len(B)))
        for k in sorted(set(A) | set(B)):
            ea, eb = A.get(k, "-"), B.get(k, "-")
            mark = "  " if shape(ea) == shape(eb) else "!!"
            print(" %s +0x%02x frame+0x%02x | %-44s | %s" % (mark, k, k + 0x14, ea[:44], eb[:60]))


if __name__ == "__main__":
    main()
