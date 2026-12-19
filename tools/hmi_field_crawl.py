#!/usr/bin/env python3
"""Which Settings field-table entries does each Settings page draw, in a given mode?

Read-only RE script for the 12000XP factory image (ceaa-07xx). It boots the factory
HMI (tools/factory_hmi.py), seeds RAM to put the unit in a mode (battery type, AC-charge
mode, Discharge Control, ...), walks every Settings tab and page, and records which
field-table entries' value drawers run on each page. Comparing the "never drawn" list
across modes shows which fields are mode-gated and which no page ever draws.

  python3 tools/hmi_field_crawl.py                       # base (bare-boot) mode
  python3 tools/hmi_field_crawl.py --seed 0x2000c88f=0x80:1   # e.g. HR 120 Use Vol
  python3 tools/hmi_field_crawl.py --unhide 8             # also show the hidden Debug tab
  python3 tools/hmi_field_crawl.py --out /tmp/crawl       # also save each page as PNG

Structures (read after boot, 07 image):
  * Settings field table 0x200008d0: 122 entries x 0x1c, label pointer +8, value drawer +0xc.
  * Settings tab table 0x2000c1dc: 20 entries x 16 (label, page-draw function, id byte +8,
    hidden flag +0xb). Tab navigation (sub_08010bac) skips entries whose +0xb byte is 1.
    `--unhide N` clears that byte for tab N, for analysis only.
Seeds are re-applied before every key press (--reseed semantics of hmi_trace.py).
Rendered screens are derived from the proprietary image: never commit them.
"""
import argparse
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hmi_trace import Tracer, MENUS, parse_seed  # noqa: E402
from unicorn import UC_HOOK_CODE  # noqa: E402

FIELD_TAB, N_FIELDS, FIELD_SZ = 0x200008d0, 122, 0x1c
TAB_TAB, N_TABS = 0x2000c1dc, 20


def cstr(uc, a):
    try:
        return bytes(uc.mem_read(a, 40)).split(b"\0")[0].decode("latin1").strip()
    except Exception:
        return "?"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", action="append", default=[], help="ADDR=VAL[:W] (re-applied before each press)")
    ap.add_argument("--unhide", type=int, action="append", default=[], help="clear tab N's hidden flag")
    ap.add_argument("--out", help="directory for page PNGs (not for committing)")
    ap.add_argument("--max-tabs", type=int, default=8)
    ap.add_argument("--max-pages", type=int, default=6)
    a = ap.parse_args()

    seeds = [parse_seed(s) for s in a.seed] + [(TAB_TAB + 16 * n + 0xb, 0, 1) for n in a.unhide]
    t = Tracer(seeds, reseed=True)
    uc = t.h.sim.uc
    hidden = {n: uc.mem_read(TAB_TAB + 16 * n + 0xb, 1)[0] for n in range(N_TABS)}  # before --unhide
    t.apply_seeds()

    drawer = {}
    for i in range(N_FIELDS):
        w = struct.unpack("<7I", bytes(uc.mem_read(FIELD_TAB + i * FIELD_SZ, FIELD_SZ)))
        drawer[w[3] & ~1] = (i, cstr(uc, w[2]))
    tabfn = {}
    for n in range(N_TABS):
        b = bytes(uc.mem_read(TAB_TAB + 16 * n, 16))
        lbl, fn = struct.unpack("<II", b[:8])
        tabfn[fn & ~1] = (n, cstr(uc, lbl), hidden[n])

    hit, ever, tabs_run = set(), set(), set()

    def cb(u, addr, size, _):
        if addr in drawer:
            hit.add(drawer[addr][0]); ever.add(drawer[addr][0])
        if addr in tabfn:
            tabs_run.add(tabfn[addr][0])

    uc.hook_add(UC_HOOK_CODE, cb, begin=0x08005000, end=0x08010000)
    if a.out:
        os.makedirs(a.out, exist_ok=True)

    t.keys(MENUS["settings"])
    st = t.save()
    seen = set()
    for tab in range(a.max_tabs):
        t.load(st)
        if tab:
            t.press("PA8")
            st = t.save()
        d = t.digest()
        if d in seen:
            break
        seen.add(d)
        if a.out:
            t.capture(os.path.join(a.out, "t%d_p1.png" % tab))
        t.press("PA11")
        pages = {d}
        for pg in range(2, a.max_pages + 1):
            hit.clear()
            t.press("PA8")
            d2 = t.digest()
            if d2 in pages:
                break
            pages.add(d2)
            if a.out:
                t.capture(os.path.join(a.out, "t%d_p%d.png" % (tab, pg)))
            print("tab %d page %d: %s" % (tab, pg - 1, sorted(hit)))

    print("\ntabs drawn:", ", ".join("%d %s%s" % (n, l, " (hidden)" if h else "")
                                    for n, l, h in sorted(tabfn.values()) if n in tabs_run))
    print("tabs hidden:", ", ".join("%d %s" % (n, l) for n, l, h in sorted(tabfn.values()) if h))
    print("\nfields never drawn:")
    for i, lbl in sorted(drawer.values()):
        if i not in ever:
            print("  %3d %s" % (i, lbl))


if __name__ == "__main__":
    main()
