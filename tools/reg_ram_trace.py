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

XR 60 (FCAA-07xx_M3_App_20260713): same bank-serializer shape as the 18kPV (IR
sub_0800d004, HR sub_0800f760, buffer 0x200094d8, registers 0-499; docs/58). Set
LXP_FACTORY_IMAGE to that image. Registers 256 and up read "exc" here: the tool only
keeps the first 256 words of the bank.

6000XP (ccaa-xx12xx_comm_250806, monolithic at 0x08000000): set
LXP_FACTORY_IMAGE=reference/ccaa-xx12xx_comm_250806.bin. It has per-register getters
like the 12000XP: IR sub_08035088, HR sub_0803468c, both called from the
func-03/04 handler sub_0803604c. The handler serves some ranges itself (IR 154-169,
400-519, 600-900, 1000-1120, 5000-5127; HR 5000-5015), so for those the tool calls
the handler with a one-register request frame and reads the value from the reply;
RAM every reply reads (address, SN) is left out of the reads list.
"""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unicorn import UC_HOOK_MEM_READ
from arm_sim import ArmSim

IMG = os.environ.get("LXP_FACTORY_IMAGE", "reference/ceaa-07xx_vE_260214.bin")
GETTER = {"ir": 0x0801deec, "hr": 0x0801d48c}          # 12000XP ceaa-07xx
BANK = None                                           # 18kPV FAAB-1Bxx: (serializers, buffer)
if "ccaa-xx12xx" in os.path.basename(IMG):
    GETTER = {"ir": 0x08035088, "hr": 0x0803468c}      # 6000XP ccaa-xx12xx
if "FAAB-1Bxx" in os.path.basename(IMG):
    BANK = ({"ir": 0x0803c170, "hr": 0x0803ab14}, 0x20005d58)
if "FAAB-27xx" in os.path.basename(IMG):               # FlexBOSS21 / 18kPV App 27, App at 0x08010000 (docs/69)
    BANK = ({"ir": 0x0805c61c, "hr": 0x0805e73c}, 0x20009dbc)
if "FCAA-07xx" in os.path.basename(IMG):               # XR 60, same serializer shape as the 18kPV
    BANK = ({"ir": 0x0800d004, "hr": 0x0800f760}, 0x200094d8)
RAM_LO, RAM_HI = 0x20000000, 0x20010000
PROBE = 0x1234
SIXK = "ccaa-xx12xx" in os.path.basename(IMG)
SIXK_HANDLER, SIXK_FLAG = 0x0803604c, 0x200074b6       # flag bit 0 = 0: dongle frame (SN, LE start/count)
SIXK_REQ, SIXK_RESP = 0x2000e000, 0x2000e400


def sixk_routed(space, reg):
    """True when the 6000XP func-03/04 handler serves reg itself (not via the getter)."""
    if space == "hr":
        return 5000 <= reg < 5016
    return (154 <= reg < 170 or 400 <= reg < 520 or 600 <= reg < 900
            or 1000 <= reg < 1120 or 5000 <= reg < 5128)


def sixk_call(sim, space, reg):
    sim.uc.mem_write(SIXK_FLAG, bytes([sim.uc.mem_read(SIXK_FLAG, 1)[0] & 0xFE]))
    req = bytearray(0x40)
    req[0], req[1] = 1, (4 if space == "ir" else 3)
    struct.pack_into("<HH", req, 12, reg, 1)
    sim.uc.mem_write(SIXK_REQ, bytes(req))
    sim.uc.mem_write(SIXK_RESP, b"\xee" * 0x40)
    sim.call(SIXK_HANDLER, (0, SIXK_REQ, SIXK_RESP))
    b = bytes(sim.uc.mem_read(SIXK_RESP, 0x20))
    return None if b[1] & 0x80 else b[15] | b[16] << 8   # reply: addr, func, SN[10], start, count, data


def sixk_trace(sim, space, reg, _base={}):
    def reads_of(r):
        got = []
        def hook(uc, access, addr, size, value, ud):
            if RAM_LO <= addr < SIXK_REQ:
                got.append((addr, size))
        h = sim.uc.hook_add(UC_HOOK_MEM_READ, hook)
        try:
            v = sixk_call(sim, space, r)
        finally:
            sim.uc.hook_del(h)
        return v, got
    if space not in _base:
        _base[space] = set(reads_of(9999)[1])          # an unserved register: the reply overhead
    v0, got = reads_of(reg)
    uniq = []
    for x in got:
        if x not in _base[space] and x not in uniq:
            uniq.append(x)
    saved = [(a, bytes(sim.uc.mem_read(a, s))) for a, s in uniq]
    for a, s in uniq:
        sim.uc.mem_write(a, (PROBE & ((1 << (8 * s)) - 1)).to_bytes(s, "little"))
    v1 = sixk_call(sim, space, reg)
    for a, b in saved:
        sim.uc.mem_write(a, b)
    return v0, uniq, v1, None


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
    elif SIXK:
        tracer = lambda sim_, sp, r: (sixk_trace if sixk_routed(sp, r) else trace)(sim_, sp, r)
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
            print("%s%-4d boot=%-6s reads=[%s]  probe->%s" % (
                space.upper(), reg, "exc" if v0 is None else v0, rs, "-" if v1 is None else "0x%04x" % v1))


if __name__ == "__main__":
    main()
