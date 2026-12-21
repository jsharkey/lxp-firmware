#!/usr/bin/env python3
"""18kPV (FAAB-1Bxx) HR write -> ARM->DSP config-block push, black-box.

The 18kPV's ARM builds a different frame from the 12000XP/6000XP type-1 frame.
The sender sub_08024320 clears a fixed 0x28-byte buffer at 0x2000922c, writes the
header byte 0x43 and three status bytes, then calls the per-block filler
sub_08023064(4). The filler stores the current block id (byte 0x20009aec) at
buf[4] and that block's big-endian fields from settings RAM at buf[5..0x24]. The
sender then advances the id, wrapping at 8, so the frame carries blocks 0-7, one
per send. Byte 0x25 (status nibble) and the checksum at 0x26/0x27 are written by
the sender, not the filler.

Method (the "never used" rule's DSP half, docs/wiring/ARM-UART5-dongle/provenance.md):
each value is written with tools/write6k.py's Writer18k, which restores the same
booted snapshot (tools/trace18k.py: model code 6, sanitizer run, factory defaults)
before every write, so each write starts from the same state. Then every block 0-7
is filled into the buffer, pre-set to 0xa5, and compared over 0x40 bytes. A byte
that differs between the two values is driven by the register's value.

Read-only; needs unicorn and the factory image reference/FAAB-1Bxx_20240528_App.bin
(gitignored; build it with tools/hex2bin.py from lxp-factory).

Usage:
  python3 tools/dsppush18k.py 21:0x2          # flip HR 21 bit 1 from its boot value
  python3 tools/dsppush18k.py 64=50,60        # HR 64 = 50 vs 60
  python3 tools/dsppush18k.py --lengths       # last byte each block's filler writes
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from write6k import Writer18k

FILL = 0x08023064          # per-block filler (offset of the id byte)
BUF = 0x2000922c           # the sender's fixed frame buffer
BLOCK_ID = 0x20009aec      # current block id, advanced by the sender
SPAN = 0x40
NBLOCKS = 8


class Push18k:
    def __init__(self):
        self.w = Writer18k()

    def blocks(self):
        s = self.w.sim
        out = {}
        for blk in range(NBLOCKS):
            s.uc.mem_write(BUF, b"\xa5" * SPAN)
            s.uc.mem_write(BLOCK_ID, bytes([blk]))
            s.call(FILL, (4,))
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
    p = Push18k()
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
