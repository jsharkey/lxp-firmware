#!/usr/bin/env python3
"""18kPV: the AC-couple charge flag that lets the DSP enter IR 0 = 0x60 (topics/operating-state.md).

Runs the ARM's AC-couple evaluator sub_08010a08 over the enable bit (HR 179 bit 11) and SOC, with
HR 220 = 50 and HR 221 = 90, then the DSP config filler, and prints the flag (0x200098dc bit 7) and
the byte that carries it to the DSP (block 4, frame byte 0x1a, bit 7; bit 6 is "AC couple engaged").

Read-only; needs unicorn and reference/FAAB-1Bxx_20240528_App.bin (see dsppush18k.py).
Usage: python3 tools/accouple18k.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsppush18k import Push18k, FILL, BUF, BLOCK_ID

EVAL = 0x08010a08
HR179, HR220, SOC = 0x200089b6, 0x20008a34, 0x20009b04
FLAGS, SELECT, STATE = 0x200098dc, 0x200098d4, 0x20009aff


def main():
    p = Push18k()
    s = p.w.sim
    boot = p.boot_value(179) & ~0x0d00          # AC couple, boost and the SOC/volt selector off
    for enable in (0, 1):
        for was in (0, 1):
            for soc in (30, 50, 51, 89, 90, 95):
                s.restore(p.w.snap)
                s.uc.mem_write(HR179, (boot | enable << 11).to_bytes(2, "little"))
                s.uc.mem_write(HR220, bytes([50, 90]))
                s.uc.mem_write(SOC, bytes([soc]))
                s.uc.mem_write(SELECT, bytes([s.uc.mem_read(SELECT, 1)[0] & ~0x20]))
                s.uc.mem_write(FLAGS, bytes([was << 7]))
                s.uc.mem_write(STATE, b"\x40")
                s.call(EVAL, ())
                flag = s.uc.mem_read(FLAGS, 1)[0] >> 7
                s.uc.mem_write(BLOCK_ID, b"\x04")
                s.call(FILL, (4,))
                wire = s.uc.mem_read(BUF + 0x1a, 1)[0]
                print(f"AC couple {enable}  flag was {was}  SOC {soc:3d}  ->  flag {flag}  frame byte {wire:#04x}")


if __name__ == "__main__":
    main()
