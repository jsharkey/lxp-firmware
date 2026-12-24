#!/usr/bin/env python3
"""Rated-power code -> what the firmware derives from it (read-only RE tool).

For each FAAB (18kPV / 12kPV / FlexBOSS family) or CEAA (12000XP family) App
image this sets every rated-power code, runs the firmware's own boot settings
sanitizer, and reports what that code makes the firmware become:

  - derived code   the code the sanitizer settles on (some codes fold to another)
  - FW letter      the first ASCII char of the firmware-family string (HR 7 low
                   byte): 'E' or 'F'. This is picked from the code at boot, which
                   is why one flashed FAAB image reports EAAB on an 8 kW unit and
                   FAAB on a 12 kW one.
  - rated kW       the rated output the firmware derives (0.1 kW)
  - power cap      the cap it puts on HR 66/74/82 (AC-charge / PV-charge /
                   forced-discharge power), 0.1 kW
  - batt A         the per-rating battery current limit copied into HR 101/102
                   (FAAB 1B only; later FAAB builds drop this clamp)

The rated-power code is HR 0 bits 5-7, with HR 1 bit 8 as a 4th bit on builds
from FAAB-1E on (so codes 8-15 exist there). The sanitizer is the same routine
docs/wiring/ARM-UART5-dongle/topics/schedules.md calls sub_08017d54 on 1B.

Images live in reference/ (gitignored; see reference/README.md). The per-build
addresses below were found with tools/ramxref.py + tools/disasm.py; a build not
listed here can be added by tracing its sanitizer the same way.

Usage:
  python3 tools/rating_sweep.py                 # every build this knows
  python3 tools/rating_sweep.py FAAB-1B         # one build
Read-only: executes each image in the Unicorn sandbox, writes nothing.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arm_sim import ArmSim

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "reference")

# build -> (image, sanitizer fn, HR0 word base (code bits 5-7 in its low byte),
# FW-letter byte, rated-0.1kW byte, HR66/74/82-cap byte, nbits). The 4th code bit
# (builds from 1E on) is bit 0 of the HR1 high byte, at HR0 base + 3.
# Addresses are the RAM the sanitizer reads/writes, from tools/ramxref.py.
BUILDS = {
    "FAAB-1B": ("FAAB-1Bxx_20240528_App.bin", 0x08017d54, 0x200088ec,
                0x20000044, 0x20009b42, 0x20009b43, 3),
    "FAAB-1E": ("FAAB-1Exx_20241217_V4_App.bin", 0x080201a8, 0x200088fc,
                0x20000050, 0x2000a043, 0x2000a044, 4),
    "FAAB-27": ("FAAB-27xx_20260330_App.bin", 0x08027f04, 0x2000d488,
                0x200000c8, 0x2000ec8c, 0x2000ec8d, 4),
    "FAAB-2A": ("FAAB-2Axx_20261012_App.bin", 0x0801ed18, 0x2000dbf8,
                0x20000114, 0x2000f5d2, 0x2000f5d3, 4),
}


def sweep(name, img, san, setb, letb, kwb, capb, nbits):
    path = os.path.join(REF, img)
    if not os.path.exists(path):
        print(f"# {name}: {img} not in reference/ -- skipped")
        return
    hi3 = setb + 3                                       # HR1 high byte: bit 0 = code bit 3
    s = ArmSim(path)
    try:
        s.run_reset(max_insn=2_000_000)
    except Exception:                                   # noqa: BLE001
        pass
    snap = s.snapshot()
    print(f"\n## {name}  ({img})")
    print("| code | FW letter | rated kW | power cap kW |")
    print("|---|---|---|---|")
    for code in range(1 << nbits):
        s.restore(snap)
        b0 = s.rbytes(setb, 1)[0]
        s.uc.mem_write(setb, bytes([(b0 & 0x1f) | ((code & 7) << 5)]))
        if nbits > 3:
            h = s.rbytes(hi3, 1)[0]
            s.uc.mem_write(hi3, bytes([(h & 0xfe) | ((code >> 3) & 1)]))
        try:
            s.call(san, ())
        except Exception as e:                          # noqa: BLE001
            print(f"| {code} | err {str(e)[:30]} |")
            continue
        letter = chr(s.rbytes(letb, 1)[0])
        kw = s.rbytes(kwb, 1)[0] / 10
        cap = s.rbytes(capb, 1)[0] / 10
        print(f"| {code} | {letter} | {kw:g} | {cap:g} |")


def main():
    want = sys.argv[1:] or list(BUILDS)
    for name in want:
        if name not in BUILDS:
            print(f"# unknown build {name}; known: {', '.join(BUILDS)}")
            continue
        sweep(name, *BUILDS[name])


if __name__ == "__main__":
    main()
