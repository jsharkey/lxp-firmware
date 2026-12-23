#!/usr/bin/env python3
"""XR 60 (FCAA-07xx): what each rated-power code does, against the names in EG4's Monitor Center scripts.

Sets the 4-bit code (HR 0 bits 5-7 and HR 1 bit 8), runs the firmware's own limit setup, and finds the highest value a Modbus
write of HR 66, 74, 82 and 103 then accepts. Usage: python3 tools/xr60_ratings.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv.append("--xr60")
import xr60_dsp  # noqa: E402

SITE = [5, 7.6, 8, 11.4, 10, 9.6, 12, 7, 16, 13, 14, 15, 18, 9.6, 6, 13]    # kW; EG4's list for this model


def top(w, reg):
    lo, hi = 0, 4096                                # lo is accepted, hi refused
    while hi - lo > 1:
        mid = (lo + hi) // 2
        x = w.write(reg, mid)
        lo, hi = (mid, hi) if x["exception"] is None and not x["error"] else (lo, mid)
    return lo


if __name__ == "__main__":
    print("| code | EG4's name, kW | " + " | ".join(f"HR {r} up to" for r in (66, 74, 82, 103)) + " |\n|" + "---|" * 6)
    for code, kw in enumerate(SITE):
        xr60_dsp.RATING = code
        w = xr60_dsp.arm()
        print(f"| {code} | {kw} | " + " | ".join(str(top(w, r)) for r in (66, 74, 82, 103)) + " |", flush=True)
