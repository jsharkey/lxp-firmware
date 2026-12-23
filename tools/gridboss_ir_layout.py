#!/usr/bin/env python3
"""
Compare where GridBOSS (IAAB) firmware versions serve the same input register (read-only RE tool).

For each image it:
  * traces the IR serializer, giving the RAM behind every register;
  * seeds that RAM with distinct values and reads each register back as a func-04 frame
    through the factory frame dispatcher, in both frame forms (SN and SN-less);
  * tries reads at the end of the block, and reads HR 9.
Then it checks that a pair of registers really is the same variable: every RAM address is
matched by the code around its other uses in the image (the serializer itself is left out),
so the match doesn't assume any order or shift.

Usage:
  python3 tools/gridboss_ir_layout.py IMAGE.bin [IMAGE.bin ...]
Images are flat .bin files from tools/hex2bin.py; the version is recognised by md5.
Findings: docs/31 Q43 and docs/wiring/ARM-UART5-dongle/GB-IR500_599-diagnostics.md.
"""
import collections, hashlib, os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import capstone
from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from arm_sim import ArmSim

BASE = 0x08000000
REQ = 0x2000e000                     # free RAM for the request frame
# md5: name, dispatcher, IR serializer (start, end), reply buffer, serializer buffer, first diagnostics register
IMAGES = {
    "4345a2af031a020f0afd94cfaffb39ad": ("IAAB-11", 0x0800e734, (0x0801ff10, 0x08020d7c), 0x20006b80, 0x200056b0, 132),
    "e00863f520926cb2fe567966a1d627a3": ("IAAB-13", 0x0800e840, (0x080201bc, 0x0802136c), 0x20006b80, 0x200056b0, 500),
    "d6759cc603b2635b8b1edfe0e2419fe4": ("IAAB-16", 0x0800e5dc, (0x08021ce0, 0x08022e90), 0x20009fb8, 0x20008ae8, 500),
}
CODE = ((0x0800c930, 0x08031800), (0x08031800, 0x0803b400))


class Image:
    def __init__(self, path):
        self.data = open(path, "rb").read()
        self.name, self.disp, self.ser, self.reply, self.buf, self.first = IMAGES[hashlib.md5(self.data).hexdigest()]
        self.sim = ArmSim(path)
        try:
            self.sim.run_reset(max_insn=1_000_000)
        except Exception as e:
            print("%s: boot stopped: %s" % (self.name, e))
        self.boot = self.sim.snapshot()

    def frame(self, func, start, count, sn=True):
        """One request through the dispatcher: list of words, or None for an exception reply."""
        self.sim.wbytes(self.reply, b"\xee" * 0x140)
        q = bytes([0, func]) + (bytes(10) + struct.pack("<HH", start, count) if sn
                                else struct.pack(">HH", start, count)) + bytes(2)
        self.sim.wbytes(REQ, q)
        self.sim.call(self.disp, (REQ, len(q), 0), count=400_000)
        r = self.sim.rbytes(self.reply, 0x140)
        if r[1] & 0x80:
            return None
        at, fmt = (15, "<%dH") if sn else (3, ">%dH")
        return list(struct.unpack_from(fmt % count, r, at))

    def sources(self):
        """{register: [(address, size)]} and the number of registers the serializer writes."""
        pend, src, start = [], {}, 500 if self.first >= 500 else 0
        def on_read(uc, access, a, size, value, ud):
            if 0x20000000 <= a < REQ and not self.buf <= a < self.buf + 0x800:
                pend.append((a, size))
        def on_write(uc, access, a, size, value, ud):
            if self.buf <= a < self.buf + 0x800:
                src.setdefault(start + (a - self.buf) // 2, []).extend(pend); pend.clear()
        self.sim.restore(self.boot)
        hooks = [self.sim.uc.hook_add(UC_HOOK_MEM_READ, on_read), self.sim.uc.hook_add(UC_HOOK_MEM_WRITE, on_write)]
        n = self.sim.call(self.ser[0], (start, self.buf, 0)) // 2
        for h in hooks:
            self.sim.uc.hook_del(h)
        self.sim.restore(self.boot)
        return {r: s for r, s in src.items() if s and r >= self.first}, start + n - 1

    def uses(self):
        """{RAM address: Counter of the normalised code around each load/store of it}."""
        md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB); md.skipdata = True
        ins = [i for lo, hi in CODE for i in md.disasm(self.data[lo - BASE:hi - BASE], lo)]
        norm, eff, reg = [], [], {}
        for i in ins:
            s, e = i.op_str, None
            lit = re.match(r"(\w+), \[pc, #(\w+)\]", s)
            if lit and i.mnemonic.startswith("ldr"):
                t = ((i.address + 4) & ~3) + int(lit[2], 0) - BASE
                if t + 4 <= len(self.data):
                    reg[lit[1]] = struct.unpack_from("<I", self.data, t)[0]
                norm.append("ldr %s LIT" % lit[1]); eff.append(None)
                continue
            m = re.match(r"\w+, \[(\w+)(?:, #(\w+))?\]$", s)
            if m and i.mnemonic[:3] in ("ldr", "str") and m[1] in reg:
                e = reg[m[1]] + int(m[2] or "0", 0)
            if i.mnemonic in ("bl", "blx"):
                for r in ("r0", "r1", "r2", "r3"):
                    reg.pop(r, None)
            elif i.mnemonic[:3] not in ("str", "cmp", "tst") and not i.mnemonic.startswith("b"):
                reg.pop(s.split(",")[0], None)
            norm.append(re.sub(r"#0x8\w{6}", "#T", i.mnemonic.split(".")[0] + " " + s)); eff.append(e)
        out = collections.defaultdict(collections.Counter)
        for k, e in enumerate(eff):
            if e and e >> 16 == 0x2000 and not self.ser[0] <= ins[k].address < self.ser[1]:
                out[e][tuple(norm[max(0, k - 7):k + 8])] += 1
        return out


def check_frames(im, src, last):
    sim = im.sim
    print("== %s: HR 9 high = 0x%02x, serializer fills up to IR %d" % (im.name, im.frame(3, 9, 1)[0] >> 8, last))
    seeds = list(dict.fromkeys(x for s in src.values() for x in s))
    sim.restore(im.boot)
    for j, (a, size) in enumerate(seeds):
        sim.wbytes(a, (0xA1 + j & 0xFF if size == 1 else 0x1100 + 7 * j).to_bytes(4, "little")[:size])
    want = {}
    for r, s in src.items():
        b = [sim.rbytes(a, min(size, 2)) for a, size in s]
        want[r] = int.from_bytes(b[0] if len(b) == 1 else b[0][:1] + b[1][:1], "little")
    seeded = sim.snapshot()
    def read(*a):
        sim.restore(seeded)
        return im.frame(*a)
    for sn in (True, False):
        got = {r: read(4, r, 1, sn) for r in src}
        bad = [r for r in src if got[r] is not None and got[r][0] != want[r]]
        print("   %-8s frames: %d registers equal their RAM, differ: %s, refused: %s" % (
            "SN" if sn else "SN-less", sum(got[r] == [want[r]] for r in src), bad,
            [r for r in src if got[r] is None]))
        for start, count in ((599, 1), (600, 1), (500, 100), (500, 101)):
            v = read(4, start, count, sn)
            print("      IR %d x%d: %s" % (start, count, "exception" if v is None else
                                           "answers, but nothing filled in" if set(v) == {0xEEEE} else "answers"))
    sim.restore(im.boot)


def match(a, b):
    """Pair a's registers with b's by the code that uses their RAM."""
    (ia, sa, ua), (ib, sb, ub) = a, b
    print("== same variable, %s -> %s (share of matching uses)" % (ia.name, ib.name))
    offsets = collections.Counter()
    for r in sorted(sa):
        x, score = ua[sa[r][0][0]], []
        for q in sb:
            y = ub[sb[q][0][0]]
            common = sum((x & y).values())
            if common:
                score.append((common / max(sum(x.values()), sum(y.values())), q))
        if not score:
            continue
        top = max(score)[0]
        best = sorted(q for s, q in score if s == top)
        offsets[" or ".join("%+d" % (q - r) for q in best)] += 1
        print("   IR %d -> %s  %.2f" % (r, "/".join("IR %d" % q for q in best), top))
    print("   offsets:", dict(offsets))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    done = []
    for path in sys.argv[1:]:
        im = Image(path)
        src, last = im.sources()
        check_frames(im, src, last)
        done.append((im, src, im.uses()))
    for a, b in zip(done, done[1:]):
        match(a, b)


if __name__ == "__main__":
    main()
