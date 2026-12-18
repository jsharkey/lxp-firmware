#!/usr/bin/env python3
"""
DWIN DGUS II smart-LCD config decoder (read-only RE tool) -- the 18kPV HMI.

The 18kPV does not draw its own screen: its front panel is a DWIN DGUS II
800x480 touch LCD (T5L-class) that the ARM "com" MCU drives over USART1 with
DWIN's `5A A5 len 82 VP data... CRC` variable-write frames (docs/49). The
screen layout lives in the LCD's own flash files, which the vendor ships as
numbered DGUS files:

  14_*.bin   display-variable config: per page, a list of 32-byte "SP"
             descriptors -- type, VP (variable pointer) address, x/y, and for
             numeric fields the digit counts, data type and unit string
  13_*.bin   touch config (keys / data-entry fields that write VPs)
  22_*.bin   initial VP memory image
  32_*.icl   page background images (JPEG; image N = page N's background)
  48_*.icl   icon library (overlays drawn by icon variables)

Labels ("Ppv1", "Vpv1", ...) are baked into the background images; the
descriptor supplies the number format and unit. So the HMI end of an 18kPV
register trace is: VP address -> (page, x, y, format, unit) here, plus the
label printed next to (x, y) on that page's image.

Usage:
  python3 tools/dgus.py vars  <14_*.bin> [--page N] [--vp 5002]   # list variables
  python3 tools/dgus.py images <32_*.icl> <outdir>                 # extract pages as PNG

The DWIN .icl JPEGs carry a non-standard SOS segment (length 15 for 3
components instead of 12, padded with zeros); `images` rewrites it so a normal
decoder accepts them. Output is derived from the proprietary LCD files: keep
it in a scratch directory, never commit it.
"""
import argparse, io, struct, sys

TYPES = {0x00: "icon", 0x01: "anim", 0x02: "slider", 0x03: "artfont",
         0x04: "imganim", 0x05: "iconrot", 0x06: "biticon", 0x10: "data",
         0x11: "text", 0x12: "rtc", 0x13: "hex", 0x14: "scroll", 0x20: "datawin"}
DTYPES = {0: "s16", 1: "s32", 2: "u8hi", 3: "u8lo", 4: "s64", 5: "u16", 6: "u32"}


def parse_vars(data):
    """Yield one dict per display variable in a DGUS II 14_*.bin."""
    if data[1:7] != b"DGUS_2":
        raise ValueError("not a DGUS II display-variable file (no 'DGUS_2' tag)")
    for page in range(256):
        e = data[0x10 + 4 * page: 0x14 + 4 * page]
        count, off = e[0], int.from_bytes(e[1:4], "big")
        for k in range(count):
            s = data[off + 32 * k: off + 32 * k + 32]
            if s[0] != 0x5A:
                continue
            v = {"page": page, "type": TYPES.get(s[1], hex(s[1])),
                 "sp": struct.unpack(">H", s[2:4])[0],
                 "vp": struct.unpack(">H", s[6:8])[0],
                 "x": struct.unpack(">H", s[8:10])[0],
                 "y": struct.unpack(">H", s[10:12])[0]}
            if s[1] == 0x10:                       # numeric data variable
                ulen = s[20]
                v.update(align=s[16], int_digits=s[17], dec_digits=s[18],
                         dtype=DTYPES.get(s[19], s[19]),
                         unit=s[21:21 + ulen].decode("latin1"))
            yield v


def fmt_var(v):
    t = f"p{v['page']:03d} {v['type']:8s} VP={v['vp']:04X} xy=({v['x']},{v['y']})"
    if v["type"] == "data":
        t += (f" {v['dtype']} {v['int_digits']}.{v['dec_digits']} digits"
              f" unit={v['unit']!r}")
    return t


def icl_offsets(data):
    offs, i = [], 0
    while True:
        v = struct.unpack(">I", data[16 + 4 * i: 20 + 4 * i])[0]
        if offs and v <= offs[-1]:
            break
        offs.append(v)
        i += 1
    return offs + [len(data)]


def fix_sos(jpeg):
    s = jpeg.find(b"\xff\xda")
    length = int.from_bytes(jpeg[s + 2:s + 4], "big")
    want = 6 + 2 * jpeg[s + 4]
    if length != want:
        jpeg = jpeg[:s + 2] + want.to_bytes(2, "big") + jpeg[s + 4:s + 2 + want] + jpeg[s + 2 + length:]
    return jpeg


def extract_images(path, outdir):
    from PIL import Image
    data = open(path, "rb").read()
    offs = icl_offsets(data)
    n = 0
    for k in range(len(offs) - 1):
        blob = data[offs[k] + 10: offs[k + 1]]          # 10-byte per-image header
        if blob[:2] != b"\xff\xd8":
            continue
        Image.open(io.BytesIO(fix_sos(blob))).convert("RGB").save(f"{outdir}/{k:03d}.png")
        n += 1
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("vars"); a.add_argument("file")
    a.add_argument("--page", type=int); a.add_argument("--vp")
    b = sub.add_parser("images"); b.add_argument("file"); b.add_argument("outdir")
    args = ap.parse_args()
    if args.cmd == "vars":
        vp = int(args.vp, 16) if args.vp else None
        for v in parse_vars(open(args.file, "rb").read()):
            if args.page is not None and v["page"] != args.page:
                continue
            if vp is not None and v["vp"] != vp:
                continue
            print(fmt_var(v))
    else:
        print(f"extracted {extract_images(args.file, args.outdir)} images")


if __name__ == "__main__":
    main()
