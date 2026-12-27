#!/usr/bin/env python3
"""Run the 18kPV routine behind HR 233 b12 (Sporadic Charge) on its own, App 0x2A.

The routine at 0x0805C30C takes (AC charge power in %, lowest %) and is called once a
minute by the clock routine 0x0805C378.  Its result is the cap put on the AC charge power.

Usage: tools/sporadic18k.py IMAGE      (img/lux1452_FAAB-2Axx_20261012_App.bin)
Controls: with the bit off, or with no AC charge running, it must always give 100 (no cap);
with both on it must vary inside [lowest, power].
"""
import struct
import sys
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_SP, UC_ARM_REG_LR

FLAGS, RUN = 0x2000DCF8 + 100, 0x2000F290     # HR 233 word; AC-charge state bits


def main(path):
    code = open(path, "rb").read()
    uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
    uc.mem_map(0x08000000, 0x100000)
    uc.mem_write(0x08000000, code)
    uc.mem_map(0x20000000, 0x40000)

    def run(bit, active, power, low=2, n=300):
        out = []
        uc.mem_write(FLAGS, struct.pack("<H", bit << 12))
        uc.mem_write(RUN, bytes([active, active << 2]))
        for _ in range(n):
            uc.reg_write(UC_ARM_REG_R0, power)
            uc.reg_write(UC_ARM_REG_R1, low)
            uc.reg_write(UC_ARM_REG_SP, 0x20030000)
            uc.reg_write(UC_ARM_REG_LR, 0x080FFFF1)
            uc.emu_start(0x0805C30C | 1, 0x080FFFF0, count=5000)
            out.append(uc.reg_read(UC_ARM_REG_R0) & 0xFF)
        return min(out), max(out), len(set(out))

    print("bit, charging, power% -> min, max, distinct values of 300 calls")
    for bit, active, power in ((0, 1, 60), (1, 0, 60), (1, 1, 60), (1, 1, 100), (1, 1, 10), (1, 1, 1)):
        print(bit, active, power, "->", *run(bit, active, power))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
