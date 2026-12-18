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
  13_*.bin   touch config: 16-byte entries (page, rect, next page, effect page,
             function code); a function code FD/FE+type adds a 16-byte parameter
             block. Types seen: 00 data entry (VP, byte selector 00 word / 02 high
             byte / 03 low byte, integer digits, decimal digits, ...), 02 toggle /
             bit switch, 05 return key value (VP, mode 0x1N = set bit N, value)
  22_*.bin   initial VP memory image
  32_*.icl   page background images (JPEG; image N = page N's background)
  48_*.icl   icon library (overlays drawn by icon variables)

Labels ("Ppv1", "Vpv1", ...) are baked into the background images; the
descriptor supplies the number format and unit. So the HMI end of an 18kPV
register trace is: VP address -> (page, x, y, format, unit) here, plus the
label printed next to (x, y) on that page's image.

Usage:
  python3 tools/dgus.py vars  <14_*.bin> [--page N] [--vp 5002]   # list variables
  python3 tools/dgus.py touch <13_*.bin> [--page N] [--vp 511F]   # list touch keys / entry fields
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
            if s[1] == 0x06:                       # bit icon: one bit of the VP picks icon 0 / 1
                v.update(x=struct.unpack(">H", s[24:26])[0], y=struct.unpack(">H", s[26:28])[0],
                         mask=struct.unpack(">H", s[10:12])[0], lib=s[15],
                         icons=(struct.unpack(">H", s[16:18])[0], struct.unpack(">H", s[20:22])[0]))
            elif s[1] == 0x00:                     # icon: value range -> icon range in a library
                v.update(vrange=struct.unpack(">2H", s[12:16]), icons=struct.unpack(">2H", s[16:20]), lib=s[20])
            elif s[1] == 0x11:                     # text: N bytes of characters from the VP
                v.update(nbytes=struct.unpack(">H", s[22:24])[0])
            elif s[1] == 0x13:                     # hex: N bytes, two digits each, with separators
                v.update(mode=s[14], nbytes=s[14] & 0x0f,
                         sep=s[17:25].split(b"\0")[0].decode("latin1"))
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
    elif v["type"] == "biticon":
        t += f" bit=0x{v['mask']:04x} icons={v['icons'][0]}/{v['icons'][1]} lib={v['lib']}"
    elif v["type"] == "icon":
        t += f" values={v['vrange'][0]}..{v['vrange'][1]} icons={v['icons'][0]}..{v['icons'][1]} lib={v['lib']}"
    elif v["type"] == "hex":
        t += f" {v['nbytes']} bytes mode=0x{v['mode']:02x} sep={v['sep']!r}"
    return t


TOUCH_TYPES = {0x00: "entry", 0x02: "toggle", 0x05: "key"}
BYTESEL = {0x00: "word", 0x01: "dword", 0x02: "hi", 0x03: "lo"}


def parse_touch(data):
    """Yield one dict per touch entry in a DGUS II 13_*.bin."""
    o = 0
    while o + 16 <= len(data):
        page, x0, y0, x1, y1, nxt, eff, fn = struct.unpack(">8H", data[o:o + 16])
        if page == 0xFFFF:
            break
        t = {"page": page, "rect": (x0, y0, x1, y1),
             "next": None if nxt == 0xFF00 else nxt, "fn": fn}
        if fn >> 8 in (0xFD, 0xFE):
            x = data[o + 16:o + 32]
            o += 32
            t["kind"] = TOUCH_TYPES.get(fn & 0xFF, hex(fn & 0xFF))
            t["vp"] = struct.unpack(">H", x[1:3])[0]
            if fn & 0xFF == 0x00:
                t.update(sel=BYTESEL.get(x[3], hex(x[3])), int_digits=x[4], dec_digits=x[5])
            elif fn & 0xFF == 0x05:
                t.update(mode=x[3], value=struct.unpack(">H", x[4:6])[0])
            t["raw"] = x.hex()
        else:
            o += 16
            t["kind"] = "page" if t["next"] is not None else "none"
        yield t


def fmt_touch(t):
    s = f"p{t['page']:03d} {t['kind']:6s} rect={t['rect']}"
    if "vp" in t:
        s += f" VP={t['vp']:04X}"
    if t["kind"] == "entry":
        s += f" {t['sel']} {t['int_digits']}.{t['dec_digits']} digits"
    elif t["kind"] == "key":
        s += f" mode={t['mode']:#04x} value={t['value']:#06x}"
    if t.get("next") is not None:
        s += f" -> page {t['next']}"
    return s


def icl_offsets(data):
    """Per-slot (start, end) of each image in a .icl, or None for an empty slot.

    The u32 BE offset table runs from byte 16 up to the first image; a 0 entry is an
    empty slot (icon libraries are sparse), and an image ends where the next one starts."""
    first = min(v for v in (struct.unpack(">I", data[16 + 4 * i:20 + 4 * i])[0] for i in range(64)) if v)
    offs = [struct.unpack(">I", data[16 + 4 * i:20 + 4 * i])[0] for i in range((first - 16) // 4)]
    starts = sorted(set(v for v in offs if v)) + [len(data)]
    nxt = {a: b for a, b in zip(starts, starts[1:])}
    return [(v, nxt[v]) if v else None for v in offs]


def icl_image(data, offs, k):
    """Decode slot k of a .icl into a PIL image (None if empty / not JPEG)."""
    from PIL import Image
    if k >= len(offs) or offs[k] is None:
        return None
    a, b = offs[k]
    blob = data[a + 10:b]                              # 10-byte per-image header
    if blob[:2] != b"\xff\xd8":
        return None
    return Image.open(io.BytesIO(fix_sos(blob))).convert("RGB")


def fix_sos(jpeg):
    s = jpeg.find(b"\xff\xda")
    length = int.from_bytes(jpeg[s + 2:s + 4], "big")
    want = 6 + 2 * jpeg[s + 4]
    if length != want:
        jpeg = jpeg[:s + 2] + want.to_bytes(2, "big") + jpeg[s + 4:s + 2 + want] + jpeg[s + 2 + length:]
    return jpeg


def extract_images(path, outdir):
    data = open(path, "rb").read()
    offs = icl_offsets(data)
    n = 0
    for k in range(len(offs)):
        img = icl_image(data, offs, k)
        if img is not None:
            img.save(f"{outdir}/{k:03d}.png")
            n += 1
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("vars"); a.add_argument("file")
    a.add_argument("--page", type=int); a.add_argument("--vp")
    b = sub.add_parser("images"); b.add_argument("file"); b.add_argument("outdir")
    c = sub.add_parser("touch"); c.add_argument("file")
    c.add_argument("--page", type=int); c.add_argument("--vp")
    args = ap.parse_args()
    if args.cmd == "vars":
        vp = int(args.vp, 16) if args.vp else None
        for v in parse_vars(open(args.file, "rb").read()):
            if args.page is not None and v["page"] != args.page:
                continue
            if vp is not None and v["vp"] != vp:
                continue
            print(fmt_var(v))
    elif args.cmd == "touch":
        vp = int(args.vp, 16) if args.vp else None
        for t in parse_touch(open(args.file, "rb").read()):
            if args.page is not None and t["page"] != args.page:
                continue
            if vp is not None and t.get("vp") != vp:
                continue
            print(fmt_touch(t))
    else:
        print(f"extracted {extract_images(args.file, args.outdir)} images")


if __name__ == "__main__":
    main()
