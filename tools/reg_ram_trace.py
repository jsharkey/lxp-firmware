#!/usr/bin/env python3
"""
Dongle-register -> RAM source map for the factory ARM image (read-only RE tool).

Calls the factory's own Modbus register getters in the emulator, one register at
a time, and records every RAM address the getter reads to produce that
register's value:

  * input   registers (func 0x04): getter sub_0801deec(reg) -> u16
  * holding registers (func 0x03): getter sub_0801d48c(reg) -> u16

For each register it then seeds the RAM it read with a probe value (0x1234 by
default, written at the width the getter loaded) and calls again, so the
output shows the transform the getter applies (raw copy, /10, byte pick, ...).

This is the "Modbus end" of a trace: it says which RAM a register is served
from. The "HMI end" -- which screen field renders that same RAM -- is found with
tools/hmi_trace.py. Together they tie an IR/HR to an on-screen label
(docs/wiring/ARM-UART5-dongle/README.md, "How a register is traced").

Usage:
  python3 tools/reg_ram_trace.py ir 0 160          # IR 0..159
  python3 tools/reg_ram_trace.py hr 145            # one HR
  python3 tools/reg_ram_trace.py hr 0 256 --csv    # machine-readable
Needs reference/ceaa-07xx_vE_260214.bin (the 07 image; getter addresses are for it).

18kPV (FAAB-1Bxx_20240528_App): set LXP_FACTORY_IMAGE=reference/FAAB-1Bxx_20240528_App.bin.
That image has no per-register getter: the IR (sub_0803c170) and HR (sub_0803ab14)
*bank serializers* write the whole bank into a buffer (0x20005d58) in straight-line
code, and the func-04/03 handlers copy the requested window out. The tool then
attributes every RAM read to the next buffer word written (word k = register k),
and probes by re-running the serializer with the read RAM seeded (docs/49).
"""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unicorn import UC_HOOK_MEM_READ
from arm_sim import ArmSim

IMG = os.environ.get("LXP_FACTORY_IMAGE", "reference/ceaa-07xx_vE_260214.bin")
GETTER = {"ir": 0x0801deec, "hr": 0x0801d48c}          # 12000XP ceaa-07xx
BANK = None                                           # 18kPV FAAB-1Bxx: (serializers, buffer)
if "FAAB-1Bxx" in os.path.basename(IMG):
    BANK = ({"ir": 0x0803c170, "hr": 0x0803ab14}, 0x20005d58)
RAM_LO, RAM_HI = 0x20000000, 0x20010000
PROBE = 0x1234


def boot():
    sim = ArmSim(IMG)
    for k in ("PA8", "PA11", "PC8", "PC9"):
        sim.set_input(k, 1)
    try:
        sim.run_reset(max_insn=1_000_000)       # scatter-load + init, as the tests do
    except Exception:
        pass
    return sim


def trace(sim, space, reg):
    reads = []
    def hook(uc, access, addr, size, value, ud):
        if RAM_LO <= addr < RAM_HI and not (0x2000f000 <= addr):   # ignore stack
            reads.append((addr, size))
    h = sim.uc.hook_add(UC_HOOK_MEM_READ, hook)
    try:
        v0 = sim.call(GETTER[space], (reg,)) & 0xFFFF
    except RuntimeError as e:
        sim.uc.hook_del(h)
        return None, [], None, str(e)
    sim.uc.hook_del(h)
    seen, uniq = set(), []
    for a, s in reads:
        if (a, s) not in seen:
            seen.add((a, s)); uniq.append((a, s))
    saved = [(a, bytes(sim.uc.mem_read(a, s))) for a, s in uniq]
    for a, s in uniq:
        sim.uc.mem_write(a, (PROBE & ((1 << (8 * s)) - 1)).to_bytes(s, "little"))
    try:
        v1 = sim.call(GETTER[space], (reg,)) & 0xFFFF
    except RuntimeError:
        v1 = None
    for a, b in saved:
        sim.uc.mem_write(a, b)
    return v0, uniq, v1, None


def bank_run(sim, snap, space, seed=()):
    """18kPV: run the bank serializer once; return {reg: [(addr, size)]} and the bank bytes."""
    from unicorn import UC_HOOK_MEM_WRITE
    fns, buf = BANK
    sim.restore(snap)
    for a, sz, v in seed:
        sim.uc.mem_write(a, v.to_bytes(sz, "little"))
    pend, src = [], {}
    def on_read(uc, access, addr, size, value, ud):
        if RAM_LO <= addr < 0x2000f000 and not (buf <= addr < buf + 0x800):
            pend.append((addr, size))
    def on_write(uc, access, addr, size, value, ud):
        if buf <= addr < buf + 0x800:
            src.setdefault((addr - buf) // 2, []).extend(pend); pend.clear()
    h1 = sim.uc.hook_add(UC_HOOK_MEM_READ, on_read)
    h2 = sim.uc.hook_add(UC_HOOK_MEM_WRITE, on_write)
    try:
        sim.call(fns[space], (0, buf, 0))
    finally:
        sim.uc.hook_del(h1); sim.uc.hook_del(h2)
    return src, sim.rbytes(buf, 0x200)


def bank_trace(sim, snap, base, space, reg):
    src, bank = base
    seen, uniq = set(), []
    for a, s in src.get(reg, []):
        if (a, s) not in seen:
            seen.add((a, s)); uniq.append((a, s))
    v0 = bank[2 * reg] | bank[2 * reg + 1] << 8 if 2 * reg + 1 < len(bank) else None
    seed = [(a, s, PROBE & ((1 << (8 * s)) - 1)) for a, s in uniq]
    _, b1 = bank_run(sim, snap, space, seed)
    v1 = b1[2 * reg] | b1[2 * reg + 1] << 8 if 2 * reg + 1 < len(b1) else None
    return v0, uniq, v1, None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    csv = "--csv" in sys.argv
    space = args[0].lower()
    lo = int(args[1], 0)
    hi = int(args[2], 0) if len(args) > 2 else lo + 1
    sim = boot()
    if BANK:
        snap = sim.snapshot()
        base = bank_run(sim, snap, space)
        tracer = lambda sim_, sp, r: bank_trace(sim_, snap, base, sp, r)
    else:
        tracer = trace
    if csv:
        print("space,reg,boot_value,ram_reads,probe_0x%04x_result" % PROBE)
    for reg in range(lo, hi):
        v0, reads, v1, err = tracer(sim, space, reg)
        rs = " ".join("0x%08x/%d" % (a, s) for a, s in reads)
        if csv:
            print("%s,%d,%s,%s,%s" % (space.upper(), reg, "" if v0 is None else v0, rs,
                                      "" if v1 is None else "0x%04x" % v1))
        elif err:
            print("%s%-4d  ERROR %s" % (space.upper(), reg, err))
        else:
            print("%s%-4d boot=%-6d reads=[%s]  probe->%s" % (
                space.upper(), reg, v0, rs, "-" if v1 is None else "0x%04x" % v1))


if __name__ == "__main__":
    main()
