#!/usr/bin/env python3
"""6000XP (ccaa-xx12xx) HR write -> ARM->DSP config-block push, black-box.

The 6000XP's ARM builds the same type-1 config frame as the 12000XP's: frame
builder sub_0802176a writes the header (0x41, type 1, length 0x2c) and calls the
per-block filler sub_08020a50(buf, 0x14, block_id), the twin of the 12000XP's
fn_fill_cfg_block 0x08026830. The filler stores the block id at buf[0x14] and the
block's big-endian fields from settings RAM after it.

Method (the "never used" rule's DSP half, docs/wiring/ARM-UART5-dongle/provenance.md):
each value is written with tools/write6k.py's Writer, which restores the same fully
booted snapshot before every write, so each write starts from a fresh boot. Then
every block 0..15 is filled into a buffer pre-set to 0xa5 and compared over its full
length (0x200 bytes). A byte that differs between the two values is driven by the
register's value. Nothing is classed as residue: this path calls the dongle write
handler directly, with no shared Modbus RX buffer in the frame.

Read-only; needs unicorn and the factory image reference/ccaa-xx12xx_comm_250806.bin
(gitignored; build it with tools/hex2bin.py from lxp-factory).

Usage:
  python3 tools/dsppush6k.py 21:0x2          # flip HR 21 bit 1 from its boot value
  python3 tools/dsppush6k.py 31=100,200      # HR 31 = 100 vs 200
  python3 tools/dsppush6k.py --lengths       # last byte each block's filler writes
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from write6k import Writer

FILL = 0x08020a50          # per-block filler (buf, off, block_id)
BUF = 0x2000e800           # scratch, above write6k's request/response frames
SPAN = 0x200
NBLOCKS = 16


class Push6k:
    def __init__(self):
        self.w = Writer()

    def blocks(self):
        s = self.w.sim
        out = {}
        for blk in range(NBLOCKS):
            s.uc.mem_write(BUF, b"\xa5" * SPAN)
            s.call(FILL, (BUF, 0x14, blk))
            out[blk] = bytes(s.uc.mem_read(BUF, SPAN))
        return out

    def after_write(self, reg, val):
        r = self.w.write(reg, val)          # restores the booted snapshot first
        stored = r["exception"] is None and r["error"] is None and r["readback"] == val
        return self.blocks(), stored

    def boot_value(self, reg):
        self.w.sim.restore(self.w.snap)
        return self.w.read(reg)

    def compare(self, reg, a, b):
        fa, sa = self.after_write(reg, a)
        fb, sb = self.after_write(reg, b)
        diff = [(blk, i) for blk in fa for i in range(SPAN) if fa[blk][i] != fb[blk][i]]
        return {"reg": reg, "a": a, "b": b, "stored": (sa, sb), "diff": diff}

    def lengths(self):
        self.w.sim.restore(self.w.snap)
        out = {}
        for blk, data in self.blocks().items():
            out[blk] = max([i for i in range(SPAN) if data[i] != 0xa5] or [0])
        return out


def parse(arg, p):
    if ":" in arg:
        reg, mask = arg.split(":")
        reg, mask = int(reg, 0), int(mask, 0)
        d = p.boot_value(reg)
        return reg, d, d ^ mask
    reg, vals = arg.split("=")
    a, b = (int(v, 0) for v in vals.split(","))
    return int(reg, 0), a, b


def main(argv):
    p = Push6k()
    if "--lengths" in argv:
        for blk, last in p.lengths().items():
            print(f"block {blk}: last byte written {last:#x}")
        return
    for arg in argv:
        reg, a, b = parse(arg, p)
        r = p.compare(reg, a, b)
        print(f"HR {reg:<4} A={a:#06x} B={b:#06x} stored={r['stored'][0]},{r['stored'][1]} "
              f"diff={[(blk, hex(i)) for blk, i in r['diff']]}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
