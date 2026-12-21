#!/usr/bin/env python3
"""Wire-frame -> RAM map of the ARM's 0x49 tag parser, side by side for two images.

The ARM decodes the DSP's 0x49 / type-1 frame (ARM USART2, docs/52 §8) in a tag
parser that copies one tag record per frame into fixed RAM. This tool runs that
parser in Unicorn on a *marker frame* (frame byte k = k, tag selector at +0x14 =
the tag under test), records every RAM byte it writes, and decodes each run of
written bytes back into the frame field it came from: a big-endian u16 at frame
offset k lands as bytes (k+1, k), a BE u32 as (k+3, k+2, k+1, k). It then joins
each destination with the input registers the image's IR getter serves from it
(a `tools/reg_ram_trace.py ir 0 240 --csv` dump for each image, optional).

Read-only: it loads the flat images and writes nothing but stdout.

  python3 tools/tag49_map.py                   # 12000XP ceaa-07xx vs 6000XP ccaa-xx12xx
  python3 tools/tag49_map.py --ir12k A.csv --ir6k B.csv   # add the served-IR columns
  python3 tools/tag49_map.py --tags 0-2,11     # only some tags

Images (flat .bin, see reference/README.md):
  reference/ceaa-07xx_vE_260214.bin     parser sub_08025ab8, frame buf 0x2000af60, bank 0x2000ce5c
  reference/ccaa-xx12xx_comm_250806.bin parser sub_0801fec4, frame buf 0x20004af0, bank 0x20006a78
Both parsers are called with r0 = 0x14 (the tag selector's frame offset), as their
distributors do (12k bl @0x08026804, 6k bl @0x08020a24). See docs/56.
Requires: pip install unicorn.
"""
import argparse
import csv
import os
import sys

from unicorn import Uc, UcError, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_R0

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
IMAGES = {
    "12k": dict(img="reference/ceaa-07xx_vE_260214.bin", fn=0x08025ab8,
                fbuf=0x2000af60, bank=0x2000ce5c),
    "6k": dict(img="reference/ccaa-xx12xx_comm_250806.bin", fn=0x0801fec4,
               fbuf=0x20004af0, bank=0x20006a78),
}
FLEN = 0x40          # marker frame length: every value < 0x40 is a frame offset
RET = 0x08000100     # return address the run stops at (inside the bootloader area)


def run_tag(image, tag):
    """Run the parser once for `tag`; return {ram_addr: byte} of the last writes."""
    d = open(os.path.join(ROOT, image["img"]), "rb").read()
    mu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    mu.mem_map(0x08000000, 0x100000)
    mu.mem_write(0x08000000, d)
    mu.mem_map(0x20000000, 0x20000)
    mu.mem_map(0x40000000, 0x100000)     # peripherals (unused by the parser)
    mu.mem_map(0xE0000000, 0x100000)     # system control space
    frame = bytearray(range(FLEN))
    frame[0x14] = tag
    fbuf = image["fbuf"]
    mu.mem_write(fbuf, bytes(frame))
    last, err = {}, None

    def on_write(uc, access, addr, size, value, user):
        # keep the last *store* per address, with its width: two adjacent
        # byte-swapped BE16 stores and one BE32 store leave the same bytes, so
        # the width has to come from the store, not from the bytes.
        if 0x20000000 <= addr < 0x2001f000 and not fbuf <= addr < fbuf + FLEN:
            for k in range(size):
                last.pop(addr + k, None)
            last[addr] = (size, value & ((1 << (8 * size)) - 1))

    mu.hook_add(UC_HOOK_MEM_WRITE, on_write)
    mu.reg_write(UC_ARM_REG_SP, 0x2001fff0)
    mu.reg_write(UC_ARM_REG_LR, RET | 1)
    mu.reg_write(UC_ARM_REG_R0, 0x14)
    try:
        mu.emu_start(image["fn"] | 1, RET, count=200000)
    except UcError as e:
        err = str(e)
    return last, err


def decode(last):
    """Turn the last store at each address into (frame_off, width, ram_addr).

    A store whose little-endian bytes are k+w-1 ... k+1, k is a big-endian
    field of width w at frame offset k. Anything else (a byte copy, or a
    store that doesn't hold consecutive marker bytes) is split into bytes and
    each byte reported as a u8 from frame offset = its value."""
    out = []
    for a in sorted(last):
        size, val = last[a]
        b = [(val >> (8 * i)) & 0xff for i in range(size)]
        if size > 1 and b[-1] < FLEN and all(b[i] == b[i + 1] + 1 for i in range(size - 1)):
            out.append((b[-1], size, a))
        else:
            out.extend((b[i], 1, a + i) for i in range(size))
    return out


def ir_index(path):
    """{ram_addr: [IR, ...]} from a reg_ram_trace.py --csv dump."""
    m = {}
    if not path:
        return m
    for r in csv.DictReader(open(path)):
        for x in r["ram_reads"].split():
            m.setdefault(int(x.split("/")[0], 16), []).append(int(r["reg"]))
    return m


def irs(index, addr, width):
    s = set()
    for k in range(addr, addr + width):
        s.update(index.get(k, []))
    return ",".join(str(x) for x in sorted(s))


def parse_tags(spec):
    tags = set()
    for part in spec.split(","):
        lo, _, hi = part.partition("-")
        tags.update(range(int(lo, 0), int(hi or lo, 0) + 1))
    return sorted(tags)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--tags", default="0-15")
    ap.add_argument("--ir12k", help="reg_ram_trace.py ir --csv dump for the 12000XP")
    ap.add_argument("--ir6k", help="reg_ram_trace.py ir --csv dump for the 6000XP")
    a = ap.parse_args()
    idx = {"12k": ir_index(a.ir12k), "6k": ir_index(a.ir6k)}
    print("| tag | frame off | width | 12000XP RAM | 12000XP IR | 6000XP RAM | 6000XP IR | same |")
    print("|---|---|---|---|---|---|---|---|")
    for tag in parse_tags(a.tags):
        f = {}
        for k, image in IMAGES.items():
            last, err = run_tag(image, tag)
            if err:
                print("tag %d %s: emulation stopped: %s" % (tag, k, err), file=sys.stderr)
            # only fields copied from the frame body (header +0..+0x13 is the
            # tag-presence bookkeeping, not frame data)
            f[k] = {(fo, w): ad for fo, w, ad in decode(last) if 0x15 <= fo < FLEN}
        for key in sorted(set(f["12k"]) | set(f["6k"])):
            x, y = f["12k"].get(key), f["6k"].get(key)
            i12 = irs(idx["12k"], x, key[1]) if x else ""
            i6 = irs(idx["6k"], y, key[1]) if y else ""
            same = "✔" if x and y and (i12 == i6) else ("—" if not (x and y) else "≠")
            print("| %d | +0x%02x | %s | %s | %s | %s | %s | %s |" % (
                tag, key[0], {1: "u8", 2: "BE16", 4: "BE32"}[key[1]],
                "`0x%08x`" % x if x else "—", i12 or "",
                "`0x%08x`" % y if y else "—", i6 or "", same))


if __name__ == "__main__":
    main()
