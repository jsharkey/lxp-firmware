#!/usr/bin/env python3
"""An independent check of the Unicorn C28x core: random C, compiled by TI's own compiler and by the host's, must give the same results.

    compiler_check.py CL2000 [seed [functions]]        CL2000 = .../ti-cgt-c2000_22.6.1.LTS/bin/cl2000 (free from ti.com)

Neither side knows about our core or Ghidra: a wrong instruction shows up as a different number.  Every operation is cast, so the C
means the same with 16- and 32-bit int; shifts, divisions and float ranges avoid undefined behaviour.  Each function is built at -O0
to -O3 and run on CALLS sets of inputs."""
import collections, contextlib, ctypes, os, random, re, struct, subprocess, sys, tempfile

CALLS = 40
TYPES = {"i16": "int16_t", "u16": "uint16_t", "i32": "int32_t", "u32": "uint32_t", "f32": "float"}
INTS = [t for t in TYPES if t != "f32"]
VARS = [(t, "%s_%d" % (t, i)) for t in TYPES for i in range(3)]                         # globals, set before each call, read after it
EDGE = [0, 1, 2, 7, 0x7F, 0xFF, 0x100, 0x7FFF, 0x8000, 0xFFFF, 0x10000, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF]


class Gen:
    def __init__(self, r):
        self.r = r

    def expr(self, t, depth):
        r = self.r
        if depth == 0 or r.random() < .15:
            vt, v = r.choice(VARS)
            if t == "f32":
                return r.choice(["f32_%d" % r.randrange(3), "%d.%df" % (r.randrange(99), r.randrange(10)), "(float)i16_%d" % r.randrange(3)])
            if r.random() < .15:
                return "((%s)%dLL)" % (TYPES[t], r.choice([r.choice(EDGE) & 0x7FFFFFFF, r.randrange(-300, 300)]))
            if r.random() < .15:
                return "((%s)arr_%s[i & 7])" % (TYPES[t], r.choice(["i16", "i32"]))
            return "((%s)%s)" % (TYPES[t], v) if vt != "f32" else "((%s)i16_0)" % TYPES[t]
        c, e = TYPES[t], lambda x=None: self.expr(x or t, depth - 1)
        if t == "f32":
            k = r.randrange(8)
            if k < 4:
                return "(float)(%s %s %s)" % (e(), "+-*+"[k], e())
            if k == 4:
                return "fdiv(%s, %s)" % (e(), e())
            if k == 5:
                return "fsel(%s, %s)" % (e(), e())
            return ["(float)%s", "fabsv(%s)"][k - 6] % (self.expr("i32", 0) if k == 6 else e())
        if r.random() < .12:
            u = r.choice(list(TYPES))
            return "(%s)cmp_%s(%s, %s, %d)" % (c, u, e(u), e(u), r.randrange(6))
        if r.random() < .06 and t == "i32":
            return "sat32(%s)" % e("f32")
        bits, u = int(t[1:]), "u" + t[1:]
        k = r.randrange(10)
        if k < 6:                                           # unsigned, one size up for 16 bits: no overflow or promotion trouble
            w = "uint32_t" if bits == 16 else TYPES[u]
            return "(%s)((%s)%s %s (%s)%s)" % (c, w, e(), ["+", "-", "*", "&", "|", "^"][k], w, e())
        if k == 6:
            return "(%s)((uint%d_t)%s << %d)" % (c, max(bits, 32), e(), r.randrange(bits))
        if k == 7:
            return "(%s)(%s >> (%s & %d))" % (c, e(), self.expr("u16", 0), bits - 1)
        if k == 8:
            return "(%s ? %s : %s)" % (e(r.choice(INTS)), e(), e())
        return "div_%s(%s, %s, %d)" % (t, e(), e(), r.randrange(2))

    def function(self, n):
        r, out = self.r, []
        for _ in range(r.randrange(2, 6)):
            t, v = r.choice(VARS)
            k = r.random()
            if k < .5:
                out.append("%s = %s;" % (v, self.expr(t, 3)))
            elif k < .65:
                a = r.choice(["i16", "i32"])
                out.append("arr_%s[%s & 7] = %s;" % (a, self.expr("u16", 1), self.expr(a, 2)))
            elif k < .8:
                out.append("for (i = 0; i < %d; i++) { %s }" % (r.randrange(1, 9), r.choice([
                    "i32_0 = (int32_t)((uint32_t)i32_0 + (uint32_t)((int32_t)arr_i16[i & 7] * (int32_t)arr_i16[(i + 3) & 7]));",
                    "arr_i32[7 - (i & 7)] = arr_i32[i & 7];", "arr_i16[i & 7] = arr_i16[(i + 1) & 7];",
                    "f32_1 = f32_1 * 0.5f + (float)arr_i16[i & 7];",
                    "u32_2 = (u32_2 << 1) ^ (u32_2 >> 31 ? 0x04C11DB7u : 0u) ^ (uint32_t)(uint16_t)arr_i16[i & 7];"])))
            elif k < .9:
                out.append("st_b = st_a; st_b.%s = (%s)%s;" % (*r.choice([("a", "int32_t"), ("b", "int16_t"), ("c", "int32_t")]), self.expr("i32", 2)))
            else:
                out.append("if (%s) { %s = %s; } else { %s = %s; }" % (self.expr("i32", 2), v, self.expr(t, 2), v, self.expr(t, 1)))
        return "void fn_%d(void)\n{\n    int16_t i = i16_2 & 7;\n    %s\n    i16_2 = i;\n}\n" % (n, "\n    ".join(out))


HEAD = """#include <stdint.h>
typedef struct { int32_t a; int16_t b; int32_t c; int16_t d[3]; } st_t;
%s
int16_t arr_i16[8]; int32_t arr_i32[8]; st_t st_a, st_b;
static float fdiv(float a, float b) { return b > 0.01f || b < -0.01f ? a / b : a; }
static float fsel(float a, float b) { return a < b ? b : a; }
static float fabsv(float a) { return a < 0.0f ? -a : a; }
static int32_t sat32(float a) { return a > 1e9f ? 1000000000L : a < -1e9f ? -1000000000L : a == a ? (int32_t)a : 0; }
""" % "\n".join("%s %s;" % (TYPES[t], v) for t, v in VARS)
for _t in INTS:
    _c, _s = TYPES[_t], _t[0] == "i"
    HEAD += "static %s div_%s(%s a, %s b, int m) { return %s ? a : (%s)(m ? a %% b : a / b); }\n" % (
        _c, _t, _c, _c, "b == 0 || b == -1" if _s else "b == 0", _c)
for _t, _c in TYPES.items():
    # volatile: TI 22.6.1 narrows (int32_t)u16 >= 255LL to a signed 16-bit compare, which is wrong from 0x8000 up
    HEAD += ("static int cmp_%s(%s a, %s b, int op)\n{\n    volatile %s x = a, y = b;\n    switch (op) { case 0: return x < y; case 1: return x <= y; "
             "case 2: return x > y; case 3: return x >= y; case 4: return x == y; default: return x != y; }\n}\n" % (_t, _c, _c, _c))
LAYOUT = [(t, v, 1) for t, v in VARS] + [("i16", "arr_i16", 8), ("i32", "arr_i32", 8)]
FMT = dict(i16="h", u16="H", i32="i", u32="I", f32="f")


def close(t, a, b):
    if t != "f32":
        return a == b
    return a == b or a != a and b != b or abs(a - b) <= 4e-6 * max(abs(a), abs(b)) or max(abs(a), abs(b)) < 1e-30      # DIVF32, no denormals


def value(r, t):
    if t == "f32":
        return struct.unpack("f", struct.pack("f", r.choice([0, 1, -1, r.uniform(-9, 9), r.uniform(-4e4, 4e4)])))[0]
    n = int(t[1:])
    v = (r.choice(EDGE) if r.random() < .4 else r.getrandbits(r.choice([4, 8, 16, 32]))) * r.choice([1, -1]) & (1 << n) - 1
    return v - (1 << n) if t[0] == "i" and v >> n - 1 else v


def main(cl, seed=1, count=300):
    from unicorn import Uc, UcError, UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN, UC_ERR_INSN_INVALID
    from unicorn.c28x_const import UC_C28X_REG_SP, UC_C28X_REG_ST0, UC_C28X_REG_STF, UC_C28X_REG_RPC, UC_C28X_REG_PC
    r = random.Random(seed)
    root = os.path.dirname(os.path.dirname(cl))
    src = HEAD + "".join(Gen(r).function(i) for i in range(count))
    keep = "void (*const table[])(void) = { %s };\nvoid c_start(void) { for (;;) table[i16_0 & 1](); }\n" % ", ".join("fn_%d" % i for i in range(count))
    bad = ran = 0
    skipped = collections.Counter()
    with (contextlib.nullcontext(os.environ["KEEP"]) if "KEEP" in os.environ else tempfile.TemporaryDirectory()) as d:
        p = lambda n: os.path.join(d, n)
        open(p("t.c"), "w").write(src + keep)
        open(p("t.cmd"), "w").write("MEMORY { RAM : origin = 0x1000, length = 0x7000  CODE : origin = 0x80000, length = 0x40000 }\n"
                                    "SECTIONS { .text > CODE  .cinit > CODE  .const > CODE  .econst > CODE  .switch > CODE  .ebss > RAM  .bss > RAM  .stack > RAM "
                                    " .esysmem > RAM }\n")
        subprocess.run(["cc", "-O1", "-w", "-fwrapv", "-ffp-contract=off", "-fno-strict-aliasing", "-shared", "-fPIC", p("t.c"), "-o", p("h.so")], check=True)
        host = ctypes.CDLL(p("h.so"))
        hv = {v: ((getattr(ctypes, "c_" + (TYPES[t][:-2] if t != "f32" else "float"))) * n).in_dll(host, v) for t, v, n in LAYOUT}
        for opt in os.environ.get("OPT", "").split() or ("-Ooff", "-O0", "-O1", "-O2", "-O3"):
            subprocess.run([cl, "-v28", "-ml", "-mt", "--float_support=fpu32", "--tmu_support=tmu0", "--fp_mode=relaxed", opt, "--display_error_number",
                            "--diag_suppress=" + "68,69,173,179,190,225,177,112,111,1311,2142", "-I", root + "/include", "--obj_directory", d, p("t.c"), "-z", "-e", "_c_start", "-c",
                            "-m", p("t.map"), "-o", p("t.out"), "-l", root + "/lib/rts2800_fpu32.lib", p("t.cmd")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            sym = {m[1]: int(m[0], 16) for m in re.findall(r"^\s*(?:\d\s+)?([0-9a-f]{8})\s+_(\w+)\s*$", open(p("t.map")).read(), re.M)}
            uc = Uc(UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN)
            uc.mem_map(0, 0x200000)
            load(uc, p("t.out"))
            uc.reg_write(UC_C28X_REG_ST0, 0x80)                                         # as TI's start-up code: products aren't shifted (SPM 0),
            uc.reg_write(UC_C28X_REG_STF, 0x200)                                        # and floats round to nearest (RNDF32)
            for n in range(count):
                for _ in range(CALLS):
                    ins = {}
                    for t, v, k in LAYOUT:
                        ins[v] = [value(r, t) for _ in range(k)]
                        hv[v][:] = ins[v]
                        uc.mem_write(2 * sym[v], struct.pack("<%d%s" % (k, FMT[t]), *ins[v]))
                    getattr(host, "fn_%d" % n)()
                    uc.reg_write(UC_C28X_REG_SP, 0x400)
                    uc.reg_write(UC_C28X_REG_RPC, 0x3FFFFE)
                    ran += 1
                    try:
                        uc.emu_start(2 * sym["fn_%d" % n], 2 * 0x3FFFFE, count=200000)
                    except UcError as e:
                        if e.errno != UC_ERR_INSN_INVALID:
                            raise
                        skipped["%04x" % struct.unpack("<H", uc.mem_read(2 * uc.reg_read(UC_C28X_REG_PC), 2))] += 1
                        break
                    diff = ["%s: DSP %r, host %r" % (v, got, list(hv[v])) for t, v, k in LAYOUT
                            for got in [list(struct.unpack("<%d%s" % (k, FMT[t]), uc.mem_read(2 * sym[v], k * struct.calcsize(FMT[t]))))]
                            if not all(close(t, a, b) for a, b in zip(got, hv[v]))]
                    if uc.reg_read(UC_C28X_REG_PC) != 0x3FFFFE:
                        diff.append("stopped at %#x" % uc.reg_read(UC_C28X_REG_PC))
                    if diff:
                        bad += 1
                        if bad <= 5:
                            print("%s fn_%d: %s\n  inputs %s\n%s" % (opt, n, "; ".join(diff), ins, src[src.index("void fn_%d(" % n):].split("\n}")[0]))
                        break
    print("seed %d: %d functions at 5 levels, %d calls, %d differ; %d functions skipped for opcodes the core doesn't have: %s" % (
        seed, count, ran, bad, sum(skipped.values()), dict(skipped)))
    return bad


def load(uc, path):
    """The sections of a TI COFF file."""
    b = open(path, "rb").read()
    nsec, opt = struct.unpack_from("<H", b, 2)[0], struct.unpack_from("<H", b, 16)[0]
    for i in range(nsec):
        o = 22 + opt + 48 * i
        paddr, _, size, ptr = struct.unpack_from("<IIII", b, o + 8)
        flags = struct.unpack_from("<I", b, o + 40)[0]
        if ptr and size and not flags & 0x12 and paddr < 0x100000:                      # not DSECT or COPY
            uc.mem_write(2 * paddr, b[ptr:ptr + 2 * size])


if __name__ == "__main__":
    sys.exit(bool(main(sys.argv[1], *map(int, sys.argv[2:]))))
