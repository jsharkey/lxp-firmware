#!/usr/bin/env python3
"""
Factory HMI DATA-menu field map: label -> format code -> RAM source (read-only RE tool).

The factory DATA menu (Solar / Battery / Grid / UPS / LOAD / Parallel / Other tabs)
is table-driven. Each tab owns a RAM table of 16-byte rows:

    +0  ptr  label (English)          +8  u32  value (refreshed copy)
    +4  ptr  label (2nd language)     +12 u32  format code (unit + decimals)

and a small "filler" function copies live values into the +8 slots before the
tab is drawn. This tool:

  1. boots the factory image (scatter-load fills the tables' labels/formats),
  2. lists every row (label, format code, rendered unit/decimals),
  3. calls each filler in the emulator with a RAM read/write hook, and for every
     write into a row's value slot records the RAM address(es) read since the
     previous slot write -- the value's source -- then seeds those sources with
     a probe (0x1234) and calls again, so the transform (copy, /10, x10, ...) shows.

Pair the source address with tools/reg_ram_trace.py (which IR/HR is served from
the same RAM, and with what transform) to tie an HMI field to a dongle register.

Format codes were decoded by rendering a known raw value (12345) through each code
on the real factory draw path (tools/hmi_trace.py); see FMT below.

Usage:  python3 tools/hmi_data_trace.py [--csv]
Needs reference/ceaa-07xx_vE_260214.bin (addresses are for the 07 image).
"""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from reg_ram_trace import boot, IMG

# format code -> how the factory HMI renders the raw table value (raw 12345 shown)
FMT = {
    0: "0.1 V   (1234.5V)",   1: "0.1 A   (1234.5A)",   2: "0.1 kWh (1234.5kWh)",
    3: "0.1 W   (1234.5W)",   4: "1 %     (345% - 3-digit field)",
    5: "0.1 %   (234.5% - 4-digit field)",            6: "0.1 Ah  (1234.5Ah)",
    7: "0.1 degC (1234.5C)",  8: "0.1 degC, signed/offset variant (-234.5C)",
    9: "integer, no unit (12345)",                    10: "0.1 Hz  (234.5Hz - 4-digit field)",
    11: "0.1 VA  (1234.5VA)", 12: "fault-flag icon",    13: "warning icon",
    14: "32-bit hex (0000 3039)", 15: "status text (enum)", 16: "parallel status text (enum)",
    17: "parallel role text (enum)", 18: "parallel type text (enum)",
    19: "parallel phase text (enum)", 20: "text (enum)", 21: "text (enum)",
    22: "1 W     (12345W)",
}
# Rows whose table format code doesn't match what the tab drawer renders.
# ExitReason1/2 carry fmt 9, but Data › Other draws them as 32-bit hex: seeded
# 0x2000bb68 = 4321 renders `ExitReason1: 0000 10E1`, while Run_Trace (also fmt 9)
# renders decimal (hmi_trace.py shot, Data › Other).
RENDER_OVERRIDE = {
    "ExitReason1:": "32-bit hex (0000 10E1); table says fmt 9",
    "ExitReason2:": "32-bit hex (0000 0000); table says fmt 9",
}
FILLERS = [0x0800dd7c, 0x0800ded2, 0x0800dffa, 0x0800e1e0, 0x0800e27e,
           0x0800e3ba, 0x0800e470, 0x0800e50c, 0x0800e60a, 0x08005cb8]
TAB_LO, TAB_HI = 0x20001638, 0x20002140   # Data tabs + fault (fmt 12) + warning (fmt 13) flag tables
PROBE = 0x1234


def cstr(fl, a):
    o = a - 0x08000000
    if not (0 <= o < len(fl)): return None
    s = fl[o:o + 40].split(b"\0")[0]
    return s.decode("latin1").strip() if s and all(32 <= c < 127 for c in s) else None


def rows(sim, fl):
    ram = bytes(sim.uc.mem_read(TAB_LO, TAB_HI - TAB_LO))
    out = {}
    for off in range(0, len(ram) - 15, 8):
        p0, p1, v, f = struct.unpack_from("<4I", ram, off)
        if 0x08020000 <= p0 < 0x08040000 and f < 32:
            s = cstr(fl, p0)
            if s: out[TAB_LO + off] = (s, f)
    return out


def trace_filler(sim, fn, slots):
    ev = []
    def hr(uc, acc, a, s, v, ud):
        if 0x20000000 <= a < 0x2000f000 and not (TAB_LO <= a < TAB_HI): ev.append(("r", a, s))
    def hw(uc, acc, a, s, v, ud):
        if a in slots: ev.append(("w", a, s))
    h1 = sim.uc.hook_add(UC_HOOK_MEM_READ, hr); h2 = sim.uc.hook_add(UC_HOOK_MEM_WRITE, hw)
    try: sim.call(fn)
    except RuntimeError as e: print("  filler 0x%08x: %s" % (fn, e))
    sim.uc.hook_del(h1); sim.uc.hook_del(h2)
    src, pend = {}, []
    for k, a, s in ev:
        if k == "r": pend.append((a, s))
        else: src[a] = list(dict.fromkeys(pend)); pend = []
    # probe: seed every source, re-run, read the slot values
    saved = []
    for lst in src.values():
        for a, s in lst:
            saved.append((a, bytes(sim.uc.mem_read(a, s))))
            sim.uc.mem_write(a, (PROBE & ((1 << 8 * s) - 1)).to_bytes(s, "little"))
    try: sim.call(fn)
    except RuntimeError: pass
    res = {a: struct.unpack("<I", bytes(sim.uc.mem_read(a, 4)))[0] for a in src}
    for a, b in saved: sim.uc.mem_write(a, b)
    return src, res


def main():
    csv = "--csv" in sys.argv
    fl = open(IMG, "rb").read()
    sim = boot()
    rr = rows(sim, fl)
    slots = {a + 8: a for a in rr}
    found = {}
    for fn in FILLERS:
        src, res = trace_filler(sim, fn, slots)
        for slot, lst in src.items():
            found[slots[slot]] = (fn, lst, res.get(slot))
    if csv: print("row,label,fmt,render,filler,sources,probe_result")
    for a in sorted(rr):
        lab, f = rr[a]
        fn, lst, pr = found.get(a, (None, [], None))
        render = RENDER_OVERRIDE.get(lab, FMT.get(f, "?"))
        srcs = " ".join("0x%08x/%d" % x for x in lst)
        if csv:
            print('0x%08x,"%s",%d,"%s",%s,%s,%s' % (a, lab, f, render,
                  "" if fn is None else "0x%08x" % fn, srcs, "" if pr is None else "0x%x" % pr))
        else:
            print("0x%08x %-20s fmt=%-2d %-34s src=[%s] probe->%s" % (
                a, lab, f, render, srcs, "-" if pr is None else "0x%x" % pr))


if __name__ == "__main__":
    main()
