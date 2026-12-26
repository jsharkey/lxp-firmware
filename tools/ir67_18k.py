#!/usr/bin/env python3
"""
What IR 67 and IR 151 serve on any 18kPV-family (FAAB) App image (read-only RE tool).

Their meaning changed at FAAB-26xx. This calls the image's own IR bank serializer in Unicorn, with
zeroed RAM, and seeds one word at a time:

  * the OCP count: the word 2 below the grid on/off count (IR 14's source), as on FAAB-1Bxx
  * the other halfwords that IR 67's code reads

once per battery setup (HR 0 bits 8-14, HR 226 bit 13). It prints which registers follow the OCP count,
and what IR 67 reads.

Usage: python3 tools/ir67_18k.py IMAGE.bin SERIALIZER [IMAGE.bin SERIALIZER ...]
  flat images from tools/hex2bin.py; serializer addresses:
  1Bxx 0x0803c170   21xx (eu0308) 0x08048498   23xx 0x08062174   25xx 0x08063d90
  26xx 0x0805bef0   27xx 0x0805c61c            2Axx 0x0806d170
"""
import struct
import sys

from unicorn import UC_ARCH_ARM, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_MODE_MCLASS, UC_MODE_THUMB, Uc
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_SP

BUF, SIZE, STACK, RET = 0x20060000, 0x400, 0x2007F000, 0x080FFFF0
SETUPS = {"lithium, brand 0": (2, 0, 0), "lithium, brand 17": (2, 17, 0), "lithium, brand 30": (2, 30, 0),
          "lead-acid": (1, 0, 0), "lithium, brand 0, HR 226 bit 13": (2, 0, 0x20)}


class Image:
    def __init__(self, path, fn):
        self.fn, self.uc = fn, Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
        for base, size in ((0x08000000, 0x100000), (0x20000000, 0x80000), (0x40000000, 0x100000)):
            self.uc.mem_map(base, size)
        with open(path, "rb") as f:
            self.uc.mem_write(0x08000000, f.read())

    def bank(self, seed=()):
        """(register values, register -> RAM reads that led to it)"""
        uc, pend, src = self.uc, [], {}
        uc.mem_write(0x20000000, bytes(0x40000))
        for addr, size, value in seed:
            uc.mem_write(addr, value.to_bytes(size, "little"))

        def read(_uc, _access, addr, size, _value, _user):
            if 0x20000000 <= addr < 0x20040000:
                pend.append((addr, size))

        def write(_uc, _access, addr, _size, _value, _user):
            if BUF <= addr < BUF + SIZE:
                src.setdefault((addr - BUF) // 2, []).extend(pend)
                pend.clear()

        hooks = [uc.hook_add(UC_HOOK_MEM_READ, read), uc.hook_add(UC_HOOK_MEM_WRITE, write)]
        for reg, value in ((UC_ARM_REG_SP, STACK), (UC_ARM_REG_LR, RET | 1), (UC_ARM_REG_R0, 0),
                           (UC_ARM_REG_R1, BUF), (UC_ARM_REG_R2, 0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn | 1, RET, count=2_000_000)
        for hook in hooks:
            uc.hook_del(hook)
        return struct.unpack(f"<{SIZE // 2}H", uc.mem_read(BUF, SIZE)), src


def report(path, fn):
    image = Image(path, fn)
    _, src = image.bank()
    ocp = src[14][-1][0] - 2
    settings = next(a for a, size in src[67] if size == 1) - 1
    regs, _ = image.bank([(ocp, 2, 0x1234)])
    print(f"{path}\n  OCP count {ocp:#x} is served at IR {[r for r, v in enumerate(regs) if v == 0x1234]}")
    setups = {name: [(settings + 1, 1, kind | brand << 2), (settings + 0xF7, 1, flag)]
              for name, (kind, brand, flag) in SETUPS.items()}
    words = sorted({a for seed in setups.values() for a, size in image.bank(seed)[1][67] if size == 2})
    for name, seed in setups.items():
        reads = [f"all 0 -> {image.bank(seed)[0][67]}"]
        reads += [f"{a:#x}=250 -> {image.bank(seed + [(a, 2, 250)])[0][67]}" for a in words]
        print(f"  IR 67, {name}: " + ", ".join(reads))


if __name__ == "__main__":
    if len(sys.argv) < 3 or len(sys.argv) % 2 == 0:
        sys.exit(__doc__)
    for i in range(1, len(sys.argv), 2):
        report(sys.argv[i], int(sys.argv[i + 1], 0))
