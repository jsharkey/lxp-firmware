#!/usr/bin/env python3
"""XR 60 arc-fault registers on App 0x06, 0x07 and 0x08: the module's report flag set by hand, then the module supervisor (0x06: 080656ec; 0x07: 08051a5e and
08051aee; 0x08: 08051a64 and 08051b20) alone, one call a pass. IR through the image's read code.    xr_afci.py"""
import vlab as V


def flags(w):
    return w.ir(62) >> 1 & 3


w = V.World("eg40259", defaults=True)
cfg = 0x2000C630
w.w(cfg + 2, w.r(cfg + 2) | 8)              # the two enable bits that the routine tests
w.w(cfg + 0xCB, w.r(cfg + 0xCB) | 0x10)
w.w(cfg + 0xCA, w.r(cfg + 0xCA) & ~4)
F, S = 0x080656EC, 0x2000D498
hits = [0]
w.uc.hook_add(V.UC_HOOK_CODE, lambda *_: hits.__setitem__(0, hits[0] + 1), begin=F, end=F)
w.uc.ctl_flush_tb()
w.run(3000)
print("06: supervisor calls a second:", hits[0] / 3)


def six(warn=None):
    w.w(S + 0x1E, 0)
    w.w(0x2000D526, w.r(0x2000D526) & ~6)
    n = 0
    while not w.ir(62) & 2 and n < 400:
        w.call(F)
        n += 1
    return n


print("06: IR 62 bit 1 after", six(), "passes without an answer")
v = []
for n in (1, 1, 254, 1):
    for _ in range(n):
        w.w(S + 0x18, 1)
        w.w(S + 0x1E, 0)
        w.call(F)
    v.append(w.ir(150, 152))
print("06: IR 150, 152 after 1, 2, 256, 257 arc reports:", v)
for on in (0, 1):
    w.w(cfg + 0xCA, w.r(cfg + 0xCA) & ~4 | on << 2)
    w.w(0x2000D526, w.r(0x2000D526) | 4)
    w.w(0x2000DD1E, 0)
    n = 0
    while w.ir(62) & 4 and n < 600:
        w.w(S + 0x1E, 0)
        w.call(F)
        n += 1
    print("06: HR 179 b2 = %d: IR 62 bit 2 goes off after %s passes" % (on, n if n < 600 else "never in 600"), "HR 179 =", hex(w.hr(179)))

for part, A, B, n8 in (("eg40266", 0x08051A5E, 0x08051AEE, 0), ("eg40277", 0x08051A64, 0x08051B20, 1)):      # n8: 0x08 has one byte more at +2
    w = V.World(part, defaults=True)
    cfg, S = w.at(0x2000D570, "eg40266"), 0x200000A8
    base = w.r(S, 4)
    hits = {A: 0, B: 0}
    for f in hits:
        w.uc.hook_add(V.UC_HOOK_CODE, lambda uc, a, n, u: hits.__setitem__(u, hits[u] + 1), f, begin=f, end=f)
    w.uc.ctl_flush_tb()
    w.run(3000)
    print(w.tag() + ": calls in 3 s:", hits)
    w.w(cfg + 0xCA, w.r(cfg + 0xCA) & ~4)
    w.w(S + 0xC + n8, 0, 2)
    w.w(w.at(0x2000E376, "eg40266"), w.r(w.at(0x2000E376, "eg40266")) & ~6)
    n = 0
    while not w.ir(62) & 2 and n < 400:
        w.call(A)
        n += 1
    print(w.tag() + ": IR 62 bit 1 after", n, "passes without an answer")
    v = []
    for n in (1, 1, 254, 1):
        for _ in range(n):
            w.w(S + 5 + n8, 1)
            w.call(B)
        v.append(w.ir(150, 152))
    print(w.tag() + ": IR 150, 152 after 1, 2, 256, 257 arc reports:", v, "IR 62 b2:", w.ir(62) >> 2 & 1)
    for on in (0, 1):
        w.w(cfg + 0xCA, w.r(cfg + 0xCA) & ~4 | on << 2)
        w.w(w.at(0x2000E376, "eg40266"), w.r(w.at(0x2000E376, "eg40266")) | 4)
        w.w(w.at(0x2000E6AE, "eg40266"), 0, 2)
        n = 0
        while w.ir(62) & 4 and n < 600:
            w.call(B)
            n += 1
        print(w.tag() + ": HR 179 b2 = %d: IR 62 bit 2 goes off after %s passes" % (on, n if n < 600 else "never in 600"), "HR 179 =", hex(w.hr(179)))
    # IR 240: repeated reports of the same kind against HR 1020
    w.w(S + 1, 2)
    print(w.tag() + ": HR 1020 =", w.hr(1020), "write 5:", w.write(1020, 5), w.hr(1020), "IR 240 =", hex(w.ir(240)))
    w.w(w.at(0x2000E668, "eg40266") + 3, 7)
    w.w(w.at(0x2000EA75, "eg40266"), 0)
    w.w(S + 0x3B + n8, w.r(S + 0x3B + n8) & ~0x20)
    v = []
    for _ in range(7):
        w.w(S + 5 + n8, 1)
        w.call(B)
        v.append(hex(w.ir(240)))
    print(w.tag() + ": IR 240 after each arc report of one kind:", v)
