#!/usr/bin/env python3
"""Random CLA programs on Unicorn (unicorn-c28x.patch, cla.inc.c) and on the interpreter of ../dsp18k_link_native.c: both must leave the same
registers and memory. Needs no image. A firmware only shows the instructions and values it uses; this covers every form that the interpreter knows,
with denormals, infinities and NaNs among the numbers.

    python3 tools/dsp_unicorn/cla_check.py [programs] [seed]

Both were written from TI's SPRUHM8 by the same hand, so this finds slips, not a misread manual."""
import collections
import ctypes
import os
import random
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.environ["LXP_CLA"] = "check"
import dsp18k_link as D                                                                 # noqa: E402
import dsp_link                                                                         # noqa: E402

CODE, DATA, GPIO, TASK1, STOP, NOP = 0x9000, 0x8000, 0x7F00, 0x1400, (0, 0x7F80), (0, 0x7FA0)
CONDITIONS = (0, 1, 2, 3, 4, 5, 10, 11, 12, 13, 14, 15)
THREE = (0x7C00, 0x7C20, 0x7C40, 0x7C60, 0x7C80, 0x7CA0, 0x7CC0, 0x7CE0)
TWO = (0x7D00, 0x7D20, 0x7D40, 0x7D60, 0x7D80, 0x7DA0, 0x7DC0, 0x7DE0, 0x7E00, 0x7E20, 0x7E40, 0x7E60, 0x7E80, 0x7EA0, 0x7EC0, 0x7EE0, 0x7F00, 0x7F20)
SPECIAL = (0, 0x80000000, 1, 0x80000001, 0x7FFFFF, 0x800000, 0x7F7FFFFF, 0xFF7FFFFF, 0x7F800000, 0xFF800000, 0x7FC00000, 0xFFC00000, 0x3F800000, 0xBF800000,
           0x4F000000, 0xCF000000, 0x4F800000, 0x477FFF00, 0x46FFFE00, 0xC7000000, 0x3F000000, 0x3FC00000, 0x40200000, 0x7FFFFFFF, 0xFFFFFFFF)


def number(r):
    k = r.random()
    return (r.choice(SPECIAL) if k < 0.25 else r.getrandbits(32) if k < 0.4 else r.randrange(-70000, 70000) & 0xFFFFFFFF if k < 0.5
            else struct.unpack("<I", struct.pack("<f", r.uniform(-1, 1) * 10 ** r.randrange(-6, 8)))[0])


def operand(r):
    """(the address or offset, the mode). The pointers start inside DATA, and the steps are small."""
    m = r.choice((0, 0, 0, 1, 2, 5, 6))
    return (r.choice((DATA + r.randrange(0x400), GPIO + 2 * r.randrange(0x18))) if not m else r.randrange(-6, 7) & 0xFFFF), m


def plain(r):
    """(name, lower half, upper half) of an instruction that isn't a branch."""
    k, a, b = r.randrange(12), r.randrange(4), r.randrange(4)
    at, mode = operand(r)
    if k == 0:
        top = r.randrange(7)
        return "parallel %d" % top, at, top << 12 | r.getrandbits(8) << 4 | mode
    if k == 1:
        return "MMOV32 load", at, 0x7000 | r.choice(CONDITIONS) << 6 | a << 4 | mode
    if k == 2:
        op = r.randrange(0x1D0, 0x1D8)
        return "move %#x" % op, at, op << 6 | a << 4 | mode
    if k == 3:
        store = r.randrange(2)                  # a load into a pointer would leave DATA
        return ("MMOV16 store", at, 0x7680 | r.randrange(2) << 6 | mode) if store else ("MMOV16 pointer", DATA + 0x200, 0x7FC0 | r.randrange(2) << 5)
    if k == 4:
        load = r.randrange(2)
        return "MSTF " + ("load" if load else "store"), at, (0x7700 if load else 0x7740) | mode
    if k == 5:
        return "immediate math", r.getrandbits(16), (0x778, 0x77C, 0x780)[r.randrange(3)] << 4 | a << 2 | b
    if k == 6:
        op = r.choice((0x1E10, 0x1E20, 0x1E30, 0x1E40, 0x1E50))
        return "immediate %#x" % op, r.getrandbits(16), op << 2 | a
    if k == 7:
        return "MSETFLG", r.getrandbits(16) & 0xCFCF, 0x79C0
    if k == 8:
        op = r.choice((0x7A00, 0x7A40, 0x7A80, 0x7AC0, 0x7B00, 0x7B40, 0x7B80, 0x7BC0, 0x7F40, 0x7F90, 0x7FB0))
        low = r.getrandbits(12) if op < 0x7A80 else r.choice(CONDITIONS) << 4 | r.getrandbits(4) if op < 0x7B40 else r.getrandbits(7) if op < 0x7F40 else r.choice(CONDITIONS)
        return "%#x" % op, low, op
    op = r.choice(THREE if k < 10 else TWO)
    return "%#x" % op, r.getrandbits(6), op


def program(r, seen):
    """Straight code with branches forward, and one call and return."""
    code = []
    for _ in range(r.randrange(2, 9)):
        for _ in range(r.randrange(1, 6)):
            name, low, high = plain(r)
            seen[name] += 1
            code.append((low, high))
        if r.random() < 0.6:                    # MBCNDD over `over` instructions, after its three delay slots
            over, slots = r.randrange(0, 5), [plain(r) for _ in range(3 + 5)]
            seen["MBCNDD"] += 1
            code.append((2 * (4 + over), 0x7980 | r.choice(CONDITIONS)))
            code += [(low, high) for _, low, high in slots[:3 + over]]
    slot = next(p for p in iter(lambda: plain(r), None) if p[0] != "MSTF load")          # which would change the return address
    sub = len(code) + 5                         # MCCNDD, slots, MSTOP; the subroutine: one instruction, MRCNDD, slots
    seen["MCCNDD and MRCNDD"] += 1
    code += [(2 * (sub - len(code)), 0x7990 | r.choice(CONDITIONS)), NOP, slot[1:], NOP, STOP, r.choice((NOP, (r.getrandbits(6), 0x7C20))), (0, 0x79A0 | 14), NOP, NOP, NOP, STOP]
    return code


def shrink(d, before, words, tell):
    """Replace every instruction that the difference doesn't need with MNOP, and run that once more."""
    def differs(words):
        ctypes.memmove(d.mem, before[0], len(before[0]))
        ctypes.memmove(ctypes.addressof(s), before[1], len(before[1]))
        d.mem[CODE:CODE + len(words)] = words
        return d.lib.cla_once(s)
    s, quiet, err = d.state, os.open(os.devnull, os.O_WRONLY), os.dup(2)
    os.dup2(quiet, 2)
    for _ in range(2):
        for i in range(0, len(words), 2):
            fewer = words[:i] + list(NOP) + words[i + 2:]
            if words[i + 1] != STOP[1] and differs(fewer):
                words = fewer
    os.dup2(err, 2)
    tell("%x:%04x:%04x" % (CODE + i, words[i], words[i + 1]) for i in range(0, len(words), 2) if words[i + 1] != NOP[1])
    then = d.STATE.from_buffer_copy(before[1])
    print("  first: MR0-3 %08x %08x %08x %08x, MSTF %x, MAR %x %x" % (*then.mr, then.mstf, *then.mar), file=sys.stderr, flush=True)
    differs(words)


def main():
    programs, seed = [int(x) for x in sys.argv[1:] + [20000, 1][len(sys.argv) - 1:]]
    blank = os.path.join(dsp_link.ROOT, "build", "blank.bin")
    os.makedirs(os.path.dirname(blank), exist_ok=True)
    with open(blank, "wb") as f:
        f.write(b"\xFF" * 64)
    d, r, seen = D.Dsp18k(blank, power=False), random.Random(seed), collections.Counter()
    d.lib.cla_once.argtypes = [ctypes.POINTER(d.STATE)]
    s, d.mem[TASK1] = d.state, CODE
    for n in range(programs):
        words = [w for i in program(r, seen) for w in i]
        d.mem[CODE:CODE + len(words)] = words
        for a in range(0, 0x480, 2):
            if not n % 16 or r.random() < 0.05:
                v = number(r)
                d.mem[DATA + a], d.mem[DATA + a + 1] = v & 0xFFFF, v >> 16
        for i in range(4):
            s.mr[i] = number(r)
        s.mstf, s.mar[0], s.mar[1] = r.getrandbits(28) & 0xFFFFA4F, DATA + 0x200, DATA + 0x300
        before = bytes(d.mem), bytes(s)
        if d.lib.cla_once(s):
            shrink(d, before, words, lambda i: print("\nprogram %d of seed %d without what doesn't matter, and where it differs:" % (n, seed), *i, file=sys.stderr, flush=True))
            return 1
    assert d.cla_checked == programs
    print("%d programs, %d instructions of %d forms: no difference" % (programs, sum(seen.values()), len(seen)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
