#!/usr/bin/env python3
"""18kPV: which setting keeps the unit off-grid after the grid returns? (docs/81)

Runs one pass at a time of DSP 0x1C's grid task (0x8d374) and state machine (0x929de) in Ghidra's emulator, with settings
frames built by App 0x1B. Set up as for tools/dsp_emu.py; the DSP image must be converted with dsp_hex2bin.py --byte-addressed.

    python3 tools/regrid18k.py free|window|wait|trip

The measurements and the flags below marked "forced" are set by hand, so relay tests and power stages aren't simulated:
the unit never gets from standby back to on-grid here, not even in the "free" control.
"""
import sys

CASES = {"free": ([], []), "window": ([(28, 5900)], []), "wait": ([(24, 3600)], []), "trip": ([], [(43, 5849)])}
BASE = [(1, 8), (91, 60), (24, 2), (45, 13)]            # 60 Hz US unit, short reconnect wait
PARSE, STATE, ACCEPT = 0x966d9, 0x10428, 0x90393


def main(case):
    while_on, in_outage = CASES[case]
    sys.argv = sys.argv[:1]
    from dsp_emu import DspSim
    from settings18k import Arm
    a, d = Arm(), DspSim()
    d.hook(0x9bec5, 0x9bf03, 0x8805d)                   # wait for event, set event, log
    n, last = 0, None

    def put(x, bits, clear=0):
        d.w(x, (d.r(x) & ~clear) | bits)

    def push(regs):
        a.load(BASE + regs)
        for b in [bytes(x) for x in a.blocks()] * 2:
            d.w(0x11940, *b)
            d.call(PARSE, al=4)

    def run(name, passes, grid=True):
        nonlocal n, last
        for _ in range(passes):
            d.w(0x10a40, 2400 if grid else 0)           # grid voltage and frequency
            d.w(0x10a53, 6000 if grid else 0)
            put(0x154f, 0x80 if grid else 0, 0x80)      # forced: synchronised
            put(0x10349, 0x404 if grid else 0, 0x404)   # forced from here on: battery and permission flags
            put(0x154e, 0x2000)
            put(0x10be8, 2, 3)
            put(0x11542, 5)
            put(0x11543, 2)
            for x, v in ((0x10f86, 0x8000), (0x11549, 3), (0x116d8, 1), (0x11538, 0)):
                d.w(x, v)
            st = d.r(STATE)
            if st == 0x10:
                d.w(0x1155b, 5)
            if st == 0x40:
                d.w(0x10342, 2)
            d.cmd("seg", 0x8d374, 0x8d374, 200000)
            d.cmd("seg", 0x929de, 0x929de, 200000)
            n += 1
            now = (d.r(STATE), d.call(ACCEPT) & 1, d.r(0x10bce) >> 1 & 1)
            if now != last:
                print("  pass %4d: state 0x%02x, grid accepted %d, inside connect window %d" % ((n,) + now))
                last = now
        print("%s: state 0x%02x after %d passes" % (name, d.r(STATE), passes))

    push([])
    for x in (0x11740, 0x1173e, 0x11742):
        d.wl(x, 120000)
    d.w(STATE, 0x10)
    put(0x10be7, 2)
    d.w(0x10be9, 0x210)                                 # start connected
    run("connected", 10)
    push(while_on)
    run("written while connected: %s" % while_on, 150)
    run("grid lost", 30, grid=False)
    push(while_on + in_outage)
    run("written in the outage: %s" % in_outage, 30, grid=False)
    run("grid back", 1000)
    push([])
    run("settings restored", 400)
    d.close()


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in CASES:
        sys.exit(__doc__)
    main(sys.argv[1])
