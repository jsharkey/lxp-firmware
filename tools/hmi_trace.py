#!/usr/bin/env python3
"""
Seed-and-render tracer for the factory HMI (read-only RE tool).

The "HMI end" of a register trace: put a known value into the RAM a dongle
register is served from (tools/reg_ram_trace.py gives that address), drive the
factory image's own menus to a screen, and save what the real draw code paints.
If the seeded value shows up under a label, that label/unit/decimals is the
factory HMI's rendering of the register -- proven by execution, not inferred.

Builds on tools/factory_hmi.py (boot cache, keys, LCD model). Keys:
  PA11 = Enter, PA8 = Down (next tab / next page / next item), PC9 = Up, PC8 = Esc.
Paths from the overview (docs/28):
  Data menu      : PA11,PA8,PA11          -> Solar tab (tab level)
  Notice menu    : PA11,PA8,PA8,PA11
  Settings menu  : PA11,PC9,PA11          -> Common tab (tab level)
                   (PA11,PA8,PA8,PA8,PA11 also works since the arm_sim IT-block fix)
  then           : PA8 x N  moves N tabs right;  PA11 enters the page selector;
                   PA8 x P  then pages forward P pages.

Usage:
  # one screen, with RAM seeded first (addr=value[:width], width 1/2/4, default 2)
  python3 tools/hmi_trace.py shot --keys PA11,PC9,PA11,PA8,PA11,PA8 \\
      --seed 0x2000c8c0=0x1e07 --out /tmp/acfirst.png
  # telemetry the firmware rewrites continuously: --reseed re-applies seeds
  # between key presses and before the final capture
  python3 tools/hmi_trace.py shot --keys PA11,PA8,PA11 --seed 0x2000cea8=3501 --reseed
  # crawl every tab/page of a menu into a directory (PNG per screen)
  python3 tools/hmi_trace.py crawl --menu settings --out DIR [--seed ...]

Screens rendered from the factory image are derived from proprietary firmware:
keep the PNGs out of this repo (scratch dir, or the private lxp-factory repo).
"""
import os, sys, argparse, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from factory_hmi import FactoryHmi

IMG = os.environ.get("LXP_FACTORY_IMAGE", "reference/ceaa-07xx_vE_260214.bin")
MENUS = {
    "data":     ["PA11", "PA8", "PA11"],
    "notice":   ["PA11", "PA8", "PA8", "PA11"],
    # NB: Enter,Down,Down,Down (highlighting Setting from the left) used to crash the
    # emulated image (an exception taken inside a Thumb IT block -- fixed in
    # arm_sim._leave_it_block); Up from Home wraps to Setting and stays the default.
    "settings": ["PA11", "PC9", "PA11"],
}


def parse_seed(s):
    a, v = s.split("=")
    w = 2
    if ":" in v:
        v, w = v.split(":"); w = int(w)
    return int(a, 0), int(v, 0), w


class Tracer:
    def __init__(self, seeds=(), reseed=False, verbose=False):
        self.h = FactoryHmi(IMG, verbose=verbose).boot()
        self.seeds = list(seeds)
        self.reseed = reseed

    def apply_seeds(self):
        for a, v, w in self.seeds:
            self.h.sim.uc.mem_write(a, (v & ((1 << (8 * w)) - 1)).to_bytes(w, "little"))

    # in-memory checkpoint (CPU, RAM, RTOS engine, LCD GRAM)
    def save(self):
        s = self.h.sim
        return (s.snapshot(), {a: getattr(s, a) for a in FactoryHmi._RTOS_ATTRS},
                list(s._pending_irqs), self.h.tft.gram.copy())

    def load(self, st):
        snap, rt, pend, gram = st
        s = self.h.sim
        s.restore(snap)
        for a, v in rt.items(): setattr(s, a, v)
        s._pending_irqs = list(pend)
        self.h.tft.gram = gram.copy()

    def press(self, k):
        if self.reseed: self.apply_seeds()
        self.h.press(k)

    def keys(self, seq):
        for k in seq: self.press(k)

    def capture(self, path):
        if self.reseed:
            self.apply_seeds(); self.h._settle()
        self.h.save_png(path)
        return path

    def digest(self):
        return hashlib.md5(self.h.screen().tobytes()).hexdigest()


def cmd_shot(a):
    t = Tracer([parse_seed(x) for x in a.seed], a.reseed)
    t.apply_seeds()
    t.keys([k for k in a.keys.split(",") if k])
    print(t.capture(a.out))


def cmd_crawl(a):
    os.makedirs(a.out, exist_ok=True)
    t = Tracer([parse_seed(x) for x in a.seed], a.reseed)
    t.apply_seeds()
    t.keys(MENUS[a.menu])
    tab_state = t.save()
    seen_tabs = set()
    for tab in range(a.max_tabs):
        t.load(tab_state)
        if tab:
            t.press("PA8")
            tab_state = t.save()
        d0 = t.digest()
        if d0 in seen_tabs:
            break
        seen_tabs.add(d0)
        p = t.capture(os.path.join(a.out, "%s_t%02d_p1.png" % (a.menu, tab)))
        print(p)
        t.press("PA11")                        # into the page selector
        pages = {d0}
        for pg in range(2, a.max_pages + 1):
            t.press("PA8")
            d = t.digest()
            if d in pages:
                break
            pages.add(d)
            print(t.capture(os.path.join(a.out, "%s_t%02d_p%d.png" % (a.menu, tab, pg))))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("shot", "crawl"):
        p = sub.add_parser(name)
        p.add_argument("--seed", action="append", default=[])
        p.add_argument("--reseed", action="store_true")
        p.add_argument("--out", required=True)
        if name == "shot":
            p.add_argument("--keys", default="")
        else:
            p.add_argument("--menu", choices=sorted(MENUS), required=True)
            p.add_argument("--max-tabs", type=int, default=14)
            p.add_argument("--max-pages", type=int, default=8)
    a = ap.parse_args()
    {"shot": cmd_shot, "crawl": cmd_crawl}[a.cmd](a)


if __name__ == "__main__":
    main()
