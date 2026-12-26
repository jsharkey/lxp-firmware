#!/usr/bin/env python3
"""
What the 18kPV family's over-current (OCP) trip count counts, on any firmware version (read-only RE tool).
See docs/68-ocp-trip-counter.md.

    python3 tools/ocp_trip.py dsp IMAGE.hex [...]     DSP: trip pins, trip type, what adds 1, the fault limits
    python3 tools/ocp_trip.py arm IMAGE.hex [...]     ARM App: which input register serves the count

`dsp` matches the C28x machine words of the two trip routines, so it needs no disassembler. It also checks
whether the C start-up table sets the counter.
`arm` emulates the image's own code (Unicorn): it hands the DSP-frame parser a record 5 with a marked count, then
runs the input-register serializer and looks for the marks. It finds both functions itself.
The images are proprietary and stay in lxp-factory.
"""
import re
import struct
import sys

TZ1, XBAR = 0x102, 0x1E4                            # data pages of ePWM1's trip registers and the input X-BAR
MOVW_DP = 0x761F


def hex_bytes(path):
    """Intel hex -> {address: byte}, as addressed in the file"""
    mem, base = {}, 0
    with open(path) as f:
        for line in f:
            if not line.startswith(":"):
                continue
            d = bytes.fromhex(line.strip()[1:])
            n, addr, typ = d[0], d[1] << 8 | d[2], d[3]
            if typ == 4:
                base = (d[4] << 8 | d[5]) << 16
            elif typ == 2:
                base = (d[4] << 8 | d[5]) << 4
            elif typ == 0:
                for i in range(n):
                    mem[base + addr + i] = d[4 + i]
    return mem


# ---------------------------------------------------------------- DSP
class Dsp:
    BASE = 0x80000

    def __init__(self, path):
        m = hex_bytes(path)                         # byte-addressed, each word high byte first
        self.w = [m.get(2 * a, 0xFF) << 8 | m.get(2 * a + 1, 0xFF) for a in range(self.BASE, max(m) // 2 + 1)]

    def find(self, *pat):
        w = self.w
        return [i for i in range(len(w) - len(pat)) if w[i] == pat[0] and all(w[i + k] == p for k, p in enumerate(pat))]

    def ops(self, lo, hi):
        """(index, address used by an @offset operand) under the last MOVW DP"""
        dp, i = None, lo
        while i < hi:
            if self.w[i] == MOVW_DP:
                dp, i = self.w[i + 1], i + 2
                continue
            if dp is not None:
                yield i, dp * 64 + (self.w[i] & 63)
            i += 1

    def incs(self, lo, hi):                         # INC @off = 0x0a00 | off
        return [(self.BASE + i, a) for i, a in self.ops(lo, hi) if self.w[i] >> 6 == 0x28]

    def limits(self, lo, hi):
        """constants of CMP @off,#16 (0x1bxx), MOVL XAR4,#22 (0x8f00) and CMPB AL,#8 (0x52xx)"""
        out = []
        for i in range(lo, hi):
            if self.w[i] >> 8 == 0x1B or self.w[i] == 0x8F00:
                out.append(self.w[i + 1])
            elif self.w[i] >> 8 == 0x52 and self.w[i] & 255 > 1:
                out.append(self.w[i] & 255)
        return out

    def cinit(self):
        """[(address, length)] of the C start-up table"""
        w = self.w
        for i in range(len(w) - 12):
            if w[i] == 0x28A9 and w[i + 2] == 0x28A8 and w[i + 4] == 0x0901 and w[i + 6] & 0xFFC0 == 0x76C0 and w[i + 7] == w[i + 1]:
                k = (w[i + 3] << 16 | w[i + 1]) - self.BASE
                break
        else:
            return None
        out = []
        while k < len(w) and w[k]:
            n, far = w[k], w[k] >= 0x8000
            n = 0x10000 - n if far else n
            out.append((w[k + 1] | (w[k + 2] << 16 if far else 0), n))
            k += 1 + 1 + far + n
        return out


def dsp(path):
    d = Dsp(path)
    print(path.rsplit("/", 1)[-1])
    sel = {d.w[i + 1] for i, a in d.ops(0, len(d.w) - 1) if a == TZ1 * 64 and d.w[i] == 0x1A00}
    pins = {(d.w[i + 1] & 63) + 1: d.w[i + 1] >> 8 for i, a in d.ops(0, len(d.w) - 1) if a >> 6 == XBAR and d.w[i] == 0x56BF}
    kind = [n for n, bits in (("cycle by cycle", {1, 2, 4}), ("one-shot", {0x100, 0x200, 0x400})) if bits <= sel]
    print("  TZ1-TZ3 = GPIO %s, used as %s trips" % (", ".join(str(pins.get(k)) for k in (1, 2, 3)), " and ".join(kind) or "?"))
    isr = d.find(MOVW_DP, TZ1, 0x9215)[0]           # MOV AL,@TZOSTFLG
    end = next(i for i in range(isr, isr + 200) if d.w[i] == 0x7602)        # IRET
    adds = d.incs(isr, end)
    count = adds[-1][1]
    print("  one-shot interrupt: INC at 0x%05x; fault after more than %s" % (adds[-1][0], d.limits(isr, end)[-1]))
    for s in d.find(MOVW_DP, TZ1, 0xCC13, 2):       # AND AL,@TZFLG,#2
        for at, a in d.incs(s, s + 26):
            if a == count:
                print("  control interrupt:  INC at 0x%05x; fault after more than %s" % (at, d.limits(s + 8, s + 26)[0]))
    table = d.cinit()
    print("  counter 0x%05x, set by the C start-up table: %s" % (
        count, "table not found" if table is None else "yes" if any(a <= count < a + n for a, n in table) else "no"))


# ---------------------------------------------------------------- ARM
def arm(path):
    from capstone import CS_ARCH_ARM, CS_MODE_MCLASS, CS_MODE_THUMB, Cs
    from unicorn import UC_ARCH_ARM, UC_MODE_MCLASS, UC_MODE_THUMB, Uc, UcError
    from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_SP
    m = hex_bytes(path)
    flash = bytes(m.get(0x08000000 + i, 0xFF) for i in range(0x100000))
    cs = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    buf = 0x20060000

    def text(off, n):
        return ["%s %s" % (i.mnemonic, i.op_str) for i in cs.disasm(flash[off:off + 4 * n], 0x08000000 + off)][:n]

    parsers, serializers = [], []
    for off in range(0, len(flash) - 80, 2):
        if flash[off + 1] != 0xB5 and flash[off:off + 2] != b"\x2d\xe9":           # push {.., lr}
            continue
        t = text(off, 20)
        s = " ".join(t)
        k = re.match(r"push \S.*?} movs r4, r0 ldr(?:\.w)? r0, \[pc, #(\w+)\] uxtb r4, r4 ldrb r0, \[r0, r4\] adds r4, r4, #1", s)
        if k:
            lit = (off + 4 + 4 & ~3) + int(k[1], 0)
            parsers.append((0x08000000 + off, struct.unpack_from("<I", flash, lit)[0]))
        if "movs r1, #4 " in s and ("movs r4, r1 movs r5, r2 " in s or re.search(r"cmp(\.w)? r\d+, #0x1f4\b", s)):
            serializers.append(0x08000000 + off)

    def call(uc, fn, *r):
        for q, v in zip((UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2), (0x2007F000, 0x080FFFF1) + r):
            uc.reg_write(q, v)
        uc.emu_start(fn | 1, 0x080FFFF0, count=3000000)

    print(path.rsplit("/", 1)[-1])
    for p, frame in parsers:
        for s in serializers:
            uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
            for base, size in ((0x08000000, 0x100000), (0x20000000, 0x80000), (0x40000000, 0x100000)):
                uc.mem_map(base, size)
            uc.mem_write(0x08000000, flash)
            uc.mem_write(frame, bytes([0x44, 0, 0, 0, 0, 0, 0, 0, 5, 0, 0, 0x56, 0x78, 0x12, 0x34]))
            try:
                call(uc, p, 8, 0, 0)
                call(uc, s, 0, buf, 0)
            except UcError:
                continue
            v = struct.unpack("<400H", bytes(uc.mem_read(buf, 800)))
            for name, mark in (("trip count", 0x1234), ("grid on/off count", 0x5678)):
                for i in (i for i, x in enumerate(v) if x == mark):
                    print("  %s -> IR %d (parser 0x%08x, serializer 0x%08x)" % (name, i, p, s))


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("dsp", "arm"):
        sys.exit(__doc__)
    for image in sys.argv[2:]:
        (dsp if sys.argv[1] == "dsp" else arm)(image)
