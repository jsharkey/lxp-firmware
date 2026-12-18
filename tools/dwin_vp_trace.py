#!/usr/bin/env python3
"""
18kPV: DWIN LCD VP -> ARM RAM source map (read-only RE tool).

The 18kPV com MCU (FAAB-1Bxx_20240528_App) keeps a RAM *shadow* of the DWIN
LCD's variable space and ships it in bulk `5A A5 len 82 VP ...` frames over
USART1 (docs/49):

  VP 0x5000-0x506F  <- 0x20007028 (0xE0 bytes)   filled by sub_08033d4c
  VP 0x5070-0x5092  <- 0x20007108 (0x46 bytes)   filled by sub_08033d4c
  VP 0x50A6-0x50AC  <- 0x20007174 (0x0E bytes)   filled by sub_08033d4c
  VP 0x5100-0x517A  <- 0x200079ec (0xF6 bytes)   filled by sub_08035600 / sub_08037400

The shadow holds each word **big-endian** (DWIN byte order), so the filler
byte-swaps as it stores. This tool runs a filler in the emulator, attributes
every RAM read to the next shadow word written (the same idea as the 18kPV
bank mode of tools/reg_ram_trace.py), then re-runs it with the read RAM seeded
with a probe to show the transform. Together with reg_ram_trace.py (register ->
RAM) and tools/dgus.py (VP -> page/x/y/format/unit on the LCD) this is the
18kPV register <-> LCD-field trace.

Usage:
  python3 tools/dwin_vp_trace.py                 # every VP the 0x5000 filler writes
  python3 tools/dwin_vp_trace.py 5002 5003 5021  # just these VPs (hex)
  python3 tools/dwin_vp_trace.py --settings      # the 51xx settings block (filler sub_08035600)
Needs reference/FAAB-1Bxx_20240528_App.bin (python3 tools/hex2bin.py <private .hex>).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from arm_sim import ArmSim

IMG = os.environ.get("LXP_FACTORY_IMAGE", "reference/FAAB-1Bxx_20240528_App.bin")
# filler -> the shadow blocks it fills.  0x08033d4c = live telemetry (VP 50xx);
# 0x08035600 = settings readback into the two-way settings block (VP 51xx), which
# the LCD also uploads into on touch entry (see docs/49 §1b).
FILLERS = {
    0x08033d4c: [(0x5000, 0x20007028, 0xE0), (0x5070, 0x20007108, 0x46), (0x50A6, 0x20007174, 0x0E)],
    0x08035600: [(0x5100, 0x200079ec, 0xF6)],
}
FILLER = 0x08033d4c
BLOCKS = FILLERS[FILLER]
PROBE = 0x12345


def vp_of(addr):
    for vp0, base, n in BLOCKS:
        if base <= addr < base + n:
            return vp0 + (addr - base) // 2
    return None


def boot():
    sim = ArmSim(IMG)
    try:
        sim.run_reset(max_insn=1_000_000)
    except Exception:
        pass
    return sim, sim.snapshot()


def run(sim, snap, seed=()):
    sim.restore(snap)
    for a, sz, v in seed:
        sim.uc.mem_write(a, (v & ((1 << (8 * sz)) - 1)).to_bytes(sz, "little"))
    pend, src = [], {}
    def on_read(uc, access, addr, size, value, ud):
        if 0x20000400 <= addr < 0x2000f000 and vp_of(addr) is None:
            pend.append((addr, size))
    def on_write(uc, access, addr, size, value, ud):
        vp = vp_of(addr)
        if vp is not None:
            src.setdefault(vp, []).extend(pend); pend.clear()
    h1 = sim.uc.hook_add(UC_HOOK_MEM_READ, on_read)
    h2 = sim.uc.hook_add(UC_HOOK_MEM_WRITE, on_write)
    try:
        sim.call(FILLER, ())
    finally:
        sim.uc.hook_del(h1); sim.uc.hook_del(h2)
    vals = {}
    for vp0, base, n in BLOCKS:
        b = sim.rbytes(base, n)
        for k in range(n // 2):
            vals[vp0 + k] = (b[2 * k] << 8) | b[2 * k + 1]      # big-endian word
    return src, vals


def main():
    global FILLER, BLOCKS
    want = [int(a, 16) for a in sys.argv[1:] if not a.startswith('--')]
    if want and all(0x5100 <= v < 0x5200 for v in want):
        FILLER = 0x08035600
    elif "--settings" in sys.argv:
        FILLER = 0x08035600
    BLOCKS = FILLERS[FILLER]
    sim, snap = boot()
    src, base = run(sim, snap)
    for vp in (want or sorted(src)):
        reads = []
        for r in src.get(vp, []):
            if r not in reads:
                reads.append(r)
        _, probed = run(sim, snap, [(a, s, PROBE) for a, s in reads])
        rs = " ".join(f"0x{a:08x}/{s}" for a, s in reads)
        print(f"VP {vp:04X}  reads=[{rs}]  probe(0x{PROBE:x})->0x{probed.get(vp, 0):04x}")


if __name__ == "__main__":
    main()
