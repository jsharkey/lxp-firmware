#!/usr/bin/env python3
"""
Convert a TI C2000 DSP Intel-HEX image (the CEAA-xx09 layout) to a flat
little-endian 16-bit-word binary for Ghidra / disassembly (docs/52 appendix).

Layout this handles (seen in CEAA-xx09_vE_260113.hex):
  * extended-linear-address records 0x0008 / 0x0009 / 0x000A give the high
    word of a *word* address;
  * data records come in runs of at most 24 records of 0x20 bytes. Inside a run
    the record address advances by 0x20 per record, but each record holds only
    0x10 words, so the word address is  run_start + (addr - run_start) / 2;
  * a new run starts on an address that is not last + 0x20, or after 24 records (a run can continue "contiguously" into the next one). An ELA
    record alone doesn't start one: the last run goes from 0x9FF00 over 0xA0000, and holds the words up to 0x9FFFE;
  * each 16-bit word is stored high byte first.

The older CEAA-xx07 recipe in docs/07 (hex2bin --base) does NOT fit this layout:
on xx09 it leaves holes (e.g. the tag-record builder at word 0x92110).

Output: words from --base (default 0x80000) to the highest word seen, gaps
filled with 0xFFFF, written little-endian (what Ghidra's BinaryLoader expects
for TMS320C28x:LE:32). The image stays private: write it outside the repo or
under reference/ (gitignored).

The 6000XP DSP image (CCAA-xxxx12_dsp_251010_3.hex, an F2803x-class part with
flash at word 0x3E8000) uses a simpler layout: the record address is a byte
address (= word x 2, ELA records 0x007D/0x007E), words still high byte first.
Convert it with  --byte-addressed --base 0x3e8000  (docs/56 section 5).
The 18kPV DSP images on the update server (FAAB-xx1C, ELA records 0x0010 and up)
are byte-addressed too: use  --byte-addressed  with the default base.

Usage: python3 tools/dsp_hex2bin.py IN.hex OUT.bin [--base 0x80000] [--byte-addressed]
"""
import argparse
import struct


def convert(path, base=0x80000, byte_addressed=False):
    mem = {}
    ela = 0
    run_start = None
    last = None
    count = 0
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line.startswith(":"):
                continue
            n = int(line[1:3], 16)
            addr = int(line[3:7], 16)
            rtype = int(line[7:9], 16)
            data = bytes.fromhex(line[9:9 + 2 * n])
            if rtype == 4:
                ela = int(line[9:13], 16)
                continue
            if rtype != 0:
                continue
            full = (ela << 16) | addr
            if byte_addressed:
                for i in range(0, n - 1, 2):
                    mem[(full + i) // 2] = (data[i] << 8) | data[i + 1]
                continue
            if run_start is None or full != last + 0x20 or count == 24:
                run_start, count = full, 0
            word = run_start + (full - run_start) // 2
            for i in range(0, n - 1, 2):
                mem[word + i // 2] = (data[i] << 8) | data[i + 1]
            last = full
            count += 1
    hi = max(mem) + 1
    words = [mem.get(a, 0xFFFF) for a in range(base, hi)]
    return words, len(mem)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("hex")
    ap.add_argument("out")
    ap.add_argument("--base", type=lambda s: int(s, 0), default=0x80000)
    ap.add_argument("--byte-addressed", action="store_true",
                    help="record addresses are byte addresses (6000XP CCAA layout)")
    a = ap.parse_args()
    words, filled = convert(a.hex, a.base, a.byte_addressed)
    with open(a.out, "wb") as fh:
        fh.write(struct.pack("<%dH" % len(words), *words))
    print("words 0x%x..0x%x, %d filled" % (a.base, a.base + len(words), filled))


if __name__ == "__main__":
    main()
