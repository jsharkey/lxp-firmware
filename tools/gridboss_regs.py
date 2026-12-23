#!/usr/bin/env python3
"""
GridBOSS (IAAB) register map and its consumers (read-only RE tool).

  python3 tools/gridboss_regs.py map hr [lo hi]     # register -> RAM, boot and default value
  python3 tools/gridboss_regs.py map ir [lo hi]
  python3 tools/gridboss_regs.py users [lo hi]      # HR -> code that reads its RAM
                                                    # lo and hi are both included
  python3 tools/gridboss_regs.py ptrs               # places that take a pointer into the settings struct

map    runs the image's own bank serializer in the emulator and gives each RAM read to the
       next buffer word written, as reg_ram_trace.py does for the 18kPV. "default" is the value
       after the factory-defaults routine has run.
users  lists every load from a constant address (ramxref's method: literal, movw/movt, add/sub,
       plus register copies), minus the serializer, the write handler and the defaults routine.
ptrs   lists calls and loads the "users" scan can't resolve: a register that holds a struct
       address while a function is called, or an indexed access from one. Read this before
       calling a register unused.

HR 4501-4509 read GPIO outputs, not RAM, so "map" doesn't list them (GB-HR4097_4509).

Image: LXP_FACTORY_IMAGE, default reference/IAAB-16xx_20250925_APP_preENC.bin (docs/62). IAAB-13
works too. The images are private (lxp-factory/gridboss/). Read-only.
"""
import os, sys, struct
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

IMG = os.environ.get("LXP_FACTORY_IMAGE", "reference/IAAB-16xx_20250925_APP_preENC.bin")
IMAGES = {
    "IAAB-16xx": dict(hr=0x0801EBD0, ir=0x08021CE0, buf=0x20008AE8, struct=0x2000A3E8, end=0x2000A6B4,
                      write=0x0800EDC0, defaults=0x0801C7C8),
    "IAAB-13xx": dict(hr=0x0801D128, ir=0x080201BC, buf=0x200056B0, struct=0x20006EB0, end=0x2000717C,
                      write=0x0800EFFC, defaults=None),
}
A = next((v for k, v in IMAGES.items() if k in os.path.basename(IMG)), None)
if A is None:
    sys.exit("not a GridBOSS image: " + IMG)
BASE = 0x08000000
HR_BANKS = [(0, 500), (2000, 108), (4097, 41), (4500, 1)]
IR_BANKS = [(0, 132), (500, 101)]


def boot():
    from arm_sim import ArmSim
    sim = ArmSim(IMG)
    try:
        sim.run_reset(max_insn=1_000_000)
    except Exception:
        pass
    return sim


def bank(sim, space, start):
    """{register: [(addr, size)]} and {register: value} for one serializer call."""
    from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
    buf, pend, src = A["buf"], [], {}
    snap = sim.snapshot()
    def rd(uc, access, addr, size, value, ud):
        if 0x20000000 <= addr < 0x2000F000 and not buf <= addr < buf + 0x800:
            pend.append((addr, size))
    def wr(uc, access, addr, size, value, ud):
        if buf <= addr < buf + 0x800:
            src.setdefault(start + (addr - buf) // 2, []).extend(pend)
            pend.clear()
    h1 = sim.uc.hook_add(UC_HOOK_MEM_READ, rd)
    h2 = sim.uc.hook_add(UC_HOOK_MEM_WRITE, wr)
    try:
        sim.call(A[space], (start, buf, 0))
    finally:
        sim.uc.hook_del(h1); sim.uc.hook_del(h2)
    raw = sim.rbytes(buf, 0x800)
    sim.restore(snap)
    out = {r: list(dict.fromkeys(v)) for r, v in src.items() if v}
    return out, {start + i: raw[2 * i] | raw[2 * i + 1] << 8 for i in range(0x400)}


def regmap(space="hr"):
    sim = boot()
    snap = sim.snapshot()
    src, val, dfl = {}, {}, {}
    banks = HR_BANKS if space == "hr" else IR_BANKS
    for s, n in banks:
        a, v = bank(sim, space, s)
        src.update({r: x for r, x in a.items() if r < s + n})
        val.update({r: v[r] for r in range(s, s + n)})
    if A["defaults"]:
        sim.restore(snap)
        try:
            sim.call(A["defaults"])
        except Exception as e:
            print("# defaults routine stopped: %s" % e, file=sys.stderr)
        for s, n in banks:
            v = bank(sim, space, s)[1]
            dfl.update({r: v[r] for r in range(s, s + n)})
    return src, val, dfl


# ---- static side ------------------------------------------------------------
def scan():
    """(loads, stores, pointer uses) over the whole image, constant registers tracked per function."""
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
    from capstone.arm import ARM_OP_IMM, ARM_OP_MEM, ARM_OP_REG, ARM_REG_PC, ARM_REG_R0, ARM_REG_R1, \
        ARM_REG_R2, ARM_REG_R3, ARM_REG_R12, ARM_REG_LR
    data = open(IMG, "rb").read()
    first = next(i for i in range(0, len(data), 4) if data[i:i + 4] != b"\xff\xff\xff\xff")
    starts = [o for o in range(first, len(data) - 4, 2)
              if (data[o + 1] == 0xB5) or (data[o:o + 2] == b"\x2d\xe9" and data[o + 3] & 0x40)]
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB); md.detail = True
    loads, stores, ptrs = defaultdict(list), defaultdict(list), []
    inside = lambda v: v is not None and A["struct"] <= v < A["end"]
    clob = (ARM_REG_R0, ARM_REG_R1, ARM_REG_R2, ARM_REG_R3, ARM_REG_R12, ARM_REG_LR)
    for k, fo in enumerate(starts):
        fe = starts[k + 1] if k + 1 < len(starts) else len(data)
        c, fs, pc = {}, BASE + fo, BASE + fo
        while pc < BASE + fe:                       # resume after a literal pool stops the disassembler
            ins = next(md.disasm(data[pc - BASE:pc - BASE + 4], pc), None)
            if ins is None:
                pc += 2; continue
            pc += ins.size
            m, ops = ins.mnemonic.split(".")[0], ins.operands
            if m in ("bl", "blx"):
                for i, r in enumerate(clob[:4]):
                    if inside(c.get(r)):
                        ptrs.append((fs, ins.address, "arg%d=0x%08x %s %s" % (i, c[r], m, ins.op_str)))
                for r in clob:
                    c.pop(r, None)
                continue
            if m.startswith(("ldr", "str", "ldm", "stm")) and ops and ops[-1].type == ARM_OP_MEM:
                mem = ops[-1].mem
                if mem.base == ARM_REG_PC and m == "ldr":
                    o = ((ins.address + 4) & ~3) + mem.disp - BASE
                    c[ops[0].reg] = struct.unpack_from("<I", data, o)[0] if 0 <= o <= len(data) - 4 else None
                    continue
                b = c.get(mem.base)
                if b is not None:
                    if mem.index:
                        if inside(b):
                            ptrs.append((fs, ins.address, "indexed %s %s, base 0x%08x" % (m, ins.op_str, b)))
                    else:
                        t = (b + mem.disp) & 0xFFFFFFFF
                        size = 1 if "b" in m[3:] else 2 if "h" in m[3:] else 8 if m.endswith("d") else 4
                        for x in range(size):
                            (loads if m.startswith("ld") else stores)[t + x].append((fs, ins.address))
                if m.startswith("ld"):
                    for o in ops[:-1]:
                        c.pop(o.reg, None)
                if ins.writeback:
                    c.pop(mem.base, None)
                continue
            if not ops or ops[0].type != ARM_OP_REG or m in ("cmp", "cmn", "tst", "teq", "push", "cbz", "cbnz"):
                continue
            d = ops[0].reg
            if m in ("mov", "movs", "movw") and ops[1].type == ARM_OP_IMM:
                c[d] = ops[1].imm
            elif m in ("mov", "movs") and ops[1].type == ARM_OP_REG:
                c[d] = c.get(ops[1].reg)
            elif m == "movt":
                c[d] = (c.get(d) or 0) & 0xFFFF | ops[1].imm << 16
            elif m in ("add", "adds", "addw", "sub", "subs", "subw") and ops[-1].type == ARM_OP_IMM:
                v = c.get(ops[-2].reg)
                c[d] = None if v is None else (v + (ops[-1].imm if m[0] == "a" else -ops[-1].imm)) & 0xFFFFFFFF
            elif m in ("add", "adds") and any(inside(c.get(o.reg)) for o in ops[1:] if o.type == ARM_OP_REG):
                ptrs.append((fs, ins.address, "computed %s %s" % (m, ins.op_str)))
                c[d] = None
            else:
                c[d] = None
    return loads, stores, ptrs


def span():
    lo = int(sys.argv[-2], 0) if len(sys.argv) > 3 and sys.argv[-1][0].isdigit() else 0
    hi = int(sys.argv[-1], 0) if len(sys.argv) > 3 and sys.argv[-1][0].isdigit() else 5000
    return lo, hi


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("map", "users", "ptrs"):
        sys.exit(__doc__)
    if sys.argv[1] == "ptrs":
        for fs, ia, txt in scan()[2]:
            print("%08x @%08x %s" % (fs, ia, txt))
        return
    space = "ir" if "ir" in sys.argv[2:3] else "hr"
    src, val, dfl = regmap(space)
    lo, hi = span()
    if sys.argv[1] == "map":
        for r in sorted(src):
            if lo <= r <= hi:
                print("%s%-4d boot=%-5d default=%-5s %s" % (space.upper(), r, val[r], dfl.get(r, "-"),
                      " ".join("0x%08x/%d" % x for x in src[r])))
        return
    loads, stores, _ = scan()
    fn = {A["hr"], A["ir"], A["write"], A["defaults"]}
    for r in sorted(src):
        if lo <= r <= hi:
            u = defaultdict(list)
            for a, s in src[r]:
                for x in range(s):
                    for fs, ia in loads.get(a + x, []):
                        if fs not in fn and ia not in u[fs]:
                            u[fs].append(ia)
            print("HR%-4d %-24s %s" % (r, " ".join("0x%08x/%d" % x for x in src[r]),
                  " ".join("%08x:%d" % (f, len(i)) for f, i in sorted(u.items())) or "-"))


if __name__ == "__main__":
    main()
