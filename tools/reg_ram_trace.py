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
"""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unicorn import UC_HOOK_MEM_READ
from arm_sim import ArmSim

IMG = os.environ.get("LXP_FACTORY_IMAGE", "reference/ceaa-07xx_vE_260214.bin")
GETTER = {"ir": 0x0801deec, "hr": 0x0801d48c}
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


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    csv = "--csv" in sys.argv
    space = args[0].lower()
    lo = int(args[1], 0)
    hi = int(args[2], 0) if len(args) > 2 else lo + 1
    sim = boot()
    if csv:
        print("space,reg,boot_value,ram_reads,probe_0x%04x_result" % PROBE)
    for reg in range(lo, hi):
        v0, reads, v1, err = trace(sim, space, reg)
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
