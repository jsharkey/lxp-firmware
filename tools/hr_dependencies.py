#!/usr/bin/env python3
"""
Which settings move the write range of other settings, on every archived App of every model (read-only RE tool). See docs/78.

Each image boots in the emulator, loads its defaults, and gets func 0x06 frames through its own write handler, with
only RAM put back between writes. One write takes about 0.05-0.15 ms, so the window of every register can be measured
again after every change of another one.

    REGVER_DIR=... python3 tools/hr_dependencies.py [IMAGE]            every register's window in each state below, as changes
    REGVER_DIR=... python3 tools/hr_dependencies.py [IMAGE] cells REG  the RAM cells that move the window of HR REG
    REGVER_DIR=... python3 tools/hr_dependencies.py [IMAGE] window REG [REG=VALUE ... | boot]
                                                                       the window of HR REG after these writes, in this order

IMAGE is a part of image names (FAAB-1B, ccaa, 12); without it all 47 run, 4 at a time. $REGVER_DIR is laid out as for
tools/regver.py, and only img/ is needed. The images are proprietary: keep them outside the repo.

- "boot" runs the routine that works out the limits from the settings: at start on the 18kPV and XR 60, every pass on
  the 12000XP and 6000XP. Some limits only move then.
- "US" states have HR 1 bit 3 set. From App 0x1E a write can't set it, so it goes into RAM. The rating goes there too.
- Packed registers show the single bits, and the pairs of bits, that a write refuses.
- A register that needs a value next to another one's shows "refused" when no probe hits its window, so a window of one
  or two values can look closed. "window REG" with that state probes around the current values of the cells it reads.
"""
import collections
import multiprocessing
import os
import struct
import sys

import numpy as np
from unicorn import (UC_ARCH_ARM, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_MEM_READ, UC_MODE_MCLASS, UC_MODE_THUMB, Uc,
                     UcError)
from unicorn.arm_const import (UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2,
                               UC_ARM_REG_R3, UC_ARM_REG_SP)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arm_sim import ArmSim  # noqa: E402

DIR = os.environ.get("REGVER_DIR", ".")
RAM, SIZE = 0x20000000, 0x20000
STACK, FRAME, REPLY, RET = 0x20030000, 0x20032000, 0x20033000, 0x080FFFF0
XP = ("12000xp", "6000xp")
# model, version, write handler, its result or framing flag, limit routine, rating routine, "saving" flag, IR 0's cell
IMAGES = {
    "lux0998_ceaa-03xx_CommApp_vE_241104": ("12000xp", 0x03, 0x08013A90, 0x2000A2BD, 0x08009770, 0x08016530, 0x2000A2A1, 0x20009AC4),
    "lux1110_ceaa-04xx_vE_app_241219": ("12000xp", 0x04, 0x08013A90, 0x2000A2BD, 0x08009770, 0x08016518, 0x2000A2A1, 0x20009AC4),
    "lux1185_ceaa-05xx_vE_250325": ("12000xp", 0x05, 0x08033BB4, 0x2000AA0B, 0x0801BC58, 0x080126D0, 0x2000A9EF, 0x2000A168),
    "lux1375_ceaa-06xx_vE_260117": ("12000xp", 0x06, 0x08033BD0, 0x2000DFC6, 0x0801B98C, 0x080122E0, 0x2000DFA9, 0x2000D628),
    "loc_ceaa-07xx_vE_260214_Br7k5_2": ("12000xp", 0x07, 0x0801F438, 0x2000DB6D, 0x0801AF20, 0x08012944, 0x2000DB50, 0x2000D184),
    "na0012_APP_PCS_FAAB-0Axx_20230225_Para_ACCoupled_App_": ("18kpv", 0x0A, 0x080156C0, 0x200093A6, 0x0801CC18, None, None, 0x20009433),
    "lux0661_FAAB-0Dxx_20230513_App": ("18kpv", 0x0D, 0x08014FBC, 0x20009372, 0x0801C6A8, None, None, 0x200093F4),
    "na0051_FAAB-0Exx_20230518_1_App": ("18kpv", 0x0E, 0x08015404, 0x20009ACD, 0x0801D51C, None, None, 0x20009B51),
    "lux0696_FAAB-10xx_20230701_App": ("18kpv", 0x10, 0x0801542C, 0x20009ACC, 0x0801D544, None, None, 0x20009B4B),
    "eg40014_FAAB-11xx_20230701_App": ("18kpv", 0x11, 0x0801542C, 0x20009ACC, 0x0801D540, None, None, 0x20009B4B),
    "lux0711_FAAB-13xx_20230809_App": ("18kpv", 0x13, 0x08015464, 0x20009ACA, 0x0801D754, None, None, 0x20009B49),
    "eu0153_FAAB-16xx_20231018_App": ("18kpv", 0x16, 0x080156D0, 0x20009AD4, 0x0801DB48, None, None, 0x20009B54),
    "eg40044_FAAB-17xx_20240116V8_App": ("18kpv", 0x17, 0x08019990, 0x20009BA1, 0x080170A8, None, None, 0x20009C20),
    "lux0784_FAAB-18xx_20240220_V11_App": ("18kpv", 0x18, 0x0801C99C, 0x20009BAB, 0x08018098, None, None, 0x20009C2D),
    "lux0816_FAAB-19xx_20240307_App": ("18kpv", 0x19, 0x0801C9F8, 0x20009BAD, 0x080180F4, None, None, 0x20009C2E),
    "lux0860_FAAB-1Bxx_20240528_App": ("18kpv", 0x1B, 0x0801C704, 0x20009A7D, 0x08017D54, None, None, 0x20009AFF),
    "lux1078_FAAB-1Cxx_V2_PRLUMA_20241231": ("18kpv", 0x1C, 0x0801C6D0, 0x20009A85, 0x08017D20, None, None, 0x20009B07),
    "eg40133_FAAB-1Exx_20241120_V3_App": ("18kpv", 0x1E, 0x0802320C, 0x20009F6A, 0x080201A8, None, None, 0x20009FFE),
    "lux1115_FAAB-1Exx_20241217_V4_App": ("18kpv", 0x1E, 0x0802320C, 0x20009F6A, 0x080201A8, None, None, 0x20009FFE),
    "na0192_FAAB-1Exx_V6_PRLUMA_20241230": ("18kpv", 0x1E, 0x08023214, 0x20009F6A, 0x080201B0, None, None, 0x20009FFE),
    "lux1124_FAAB-1Fxx_20250113_App": ("18kpv", 0x1F, 0x08023438, 0x20009F76, 0x080203C0, None, None, 0x2000A00A),
    "lux1151_FAAB-20xx_20250225_V0B_App": ("18kpv", 0x20, 0x08018338, 0x2000A2E4, 0x08023FD8, None, None, 0x2000A37E),
    "eg40169_FAAB-20xx_20250402_V0C_App_5950-6010Hz_": ("18kpv", 0x20, 0x08018338, 0x2000A2E4, 0x08023FD8, None, None, 0x2000A37E),
    "ind0034_FAAB-21xx_20250409_V0B_App": ("18kpv", 0x21, 0x0801866C, 0x2000A379, 0x080243B4, None, None, 0x2000A413),
    "eu0308_FAAB-21xx_20250429_APP": ("18kpv", 0x21, 0x0801877C, 0x2000A379, 0x08024540, None, None, 0x2000A414),
    "lux1220_FAAB-21xx_20250521_LUMA_app": ("18kpv", 0x21, 0x0801877C, 0x2000A379, 0x08024540, None, None, 0x2000A414),
    "lux1313_FAAB-23xx_20250801_App": ("18kpv", 0x23, 0x0804E390, 0x2000A7E7, 0x08026AF8, None, None, 0x2000A884),
    "lux1319_FAAB-25xx_20250925_App": ("18kpv", 0x25, 0x08043FAC, 0x2000DE57, 0x080277B4, None, None, 0x2000DF01),
    "lux1356_FAAB-26xx_20251229_App": ("18kpv", 0x26, 0x080440E8, 0x2000E01F, 0x08027D74, None, None, 0x2000E0D6),
    "lux1398_FAAB-27xx_20260330_App": ("18kpv", 0x27, 0x08044440, 0x2000EB81, 0x08027F04, None, None, 0x2000EC43),
    "lux1452_FAAB-2Axx_20261012_App": ("18kpv", 0x2A, 0x08048D10, 0x2000F4C4, 0x0801ED18, None, None, 0x2000F586),
    "lux0753_ccaa-xx0Axx_3": ("6000xp", 0x0A, 0x0801CD20, 0x20007230, 0x08010A34, 0x080112F6, 0x20007214, 0x20006BB0),
    "eg40042_ccaa-xx0Bxx_com_2": ("6000xp", 0x0B, 0x0801CD54, 0x20007274, 0x08010A34, 0x080112F6, 0x20007258, 0x20006BF4),
    "lux0775_ccaa-xx0Bxx_6": ("6000xp", 0x0B, 0x0801CDDC, 0x20007274, 0x08010A30, 0x080112FE, 0x20007258, 0x20006BF4),
    "lux0779_ccaa-xx0Cxx_2_comm_240204": ("6000xp", 0x0C, 0x0801D754, 0x200072BE, 0x080111A0, 0x08011A6E, 0x200072A2, 0x20006C20),
    "lux0940_ccaa-xx0Dxx_comm_240809": ("6000xp", 0x0D, 0x08033A98, 0x200073B4, 0x0801201C, 0x08012912, 0x20007398, 0x20006BD8),
    "lux1181_ccaa-xx10xx_250322": ("6000xp", 0x10, 0x08033E8C, 0x20007437, 0x08012668, 0x08012F6A, 0x2000741B, 0x20006C50),
    "lux1311_ccaa-xx12xx_comm_250806": ("6000xp", 0x12, 0x08036524, 0x200074B6, 0x08014008, 0x0801490E, 0x2000749A, 0x20006BD4),
    "eg40234_ccaa-xx14xx_260122": ("6000xp", 0x14, 0x08038644, 0x2000AB0E, 0x080140C0, 0x080149C6, 0x2000AAF0, 0x2000A120),
    "eg40262_ccaa-xx15xx_260519": ("6000xp", 0x15, 0x08038750, 0x2000AB10, 0x08014178, 0x08014A7E, 0x2000AAF2, 0x2000A124),
    "lux1422_ccaa-xx15xx_260520": ("6000xp", 0x15, 0x08038750, 0x2000AB10, 0x08014178, 0x08014A7E, 0x2000AAF2, 0x2000A124),
    "eg40259_FCAA-06xx_M3_20260320_App": ("xr60", 0x06, 0x0805377C, 0x2000B0CC, 0x0802134C, None, None, 0x2000DD79),
    "eg40266_FCAA-07xx_M3_App_20260713": ("xr60", 0x07, 0x080555F4, 0x2000B1E0, 0x08021A38, None, None, 0x2000EB6B),
    "eg40277_FCAA-08xx_M3_App_20261118": ("xr60", 0x08, 0x080557D8, 0x2000B200, 0x080261C0, None, None, 0x2000EBDD),
    "lux0997_IAAB-11xx_MIDBOX_M3_20241113_App": ("gridboss", 0x11, 0x0800EE2C, 0x200080B7, None, None, None, 0x20008117),
    "eg40168_IAAB-13xx_MIDBOX_M3_20250306_App": ("gridboss", 0x13, 0x0800EFFC, 0x20008101, None, None, None, 0x20008151),
    "na0269_IAAB-14xx_0E_20250804_APP": ("gridboss", 0x14, 0x0800EFFC, 0x2000810D, None, None, None, 0x2000815B),
    "eg40195_IAAB-16xx_20250925_APP_preENC": ("gridboss", 0x16, 0x0800EDC0, 0x2000B737, None, None, None, 0x2000B785),
}
PACKED = (0, 1, 19, 21, 110, 179, 226, 233, 241)
LADDER = sorted({0, 1, 2, 3, 4, 5, 7, 8, 10, 15, 16, 20, 31, 32, 50, 64, 80, 90, 99, 100, 101, 120, 128, 150, 200, 202, 208,
                 220, 230, 240, 255, 256, 300, 400, 480, 500, 540, 560, 590, 600, 750, 800, 1000, 1180, 1500, 2000, 2080,
                 2299, 2301, 2400, 2640, 3000, 4000, 4500, 5000, 5500, 6000, 6500, 7000, 8000, 10000, 15000, 18000, 24000,
                 0x7FFF, 0x8000, 0xFFFF})


def crc(data):
    c = 0xFFFF
    for b in data:
        c ^= b
        for _ in range(8):
            c = c >> 1 ^ 0xA001 if c & 1 else c >> 1
    return c


def get(ram, addr, size=2):
    return int.from_bytes(ram[addr - RAM:addr - RAM + size], "little")


def put(ram, addr, size, value):
    r = bytearray(ram)
    r[addr - RAM:addr - RAM + size] = value.to_bytes(size, "little")
    return bytes(r)


class Bench:
    """One image after its boot. base is the RAM every write starts from."""

    def __init__(self, name, traced=False):
        self.name = name
        self.model, self.version, self.handler, self.flag, self.limits, self.rating, self.saving, self.state = IMAGES[name]
        path = os.path.join(DIR, "img", name + ".bin")
        with open(path, "rb") as f:
            self.flash = f.read()
        self.reads = None
        self.uc = self._machine(traced)
        self.base = self._boot(path)
        self.cells = {}

    def _machine(self, traced):
        flash = self.flash
        if traced:  # memory hooks break a conditional store-multiple loop, the memset of App 0x23 and up: a byte loop instead
            loop = bytes.fromhex("103928bfa0e80c50fad8")
            at = flash.find(loop)
            while at >= 0:
                start = flash.rfind(b"\x00\xb5", at - 12, at)
                code = bytes.fromhex("21b100f8012b0139fbd17047")
                flash = flash[:start] + code + flash[start + len(code):]
                at = flash.find(loop, at + 4)
        uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
        for base, size in ((0, 0x1000), (0x08000000, 0x100000), (0x10000000, 0x10000), (RAM, 0x40000), (0x40000000, 0x100000),
                           (0x42000000, 0x2000000), (0x60000000, 0x1000000), (0xE0000000, 0x100000)):
            uc.mem_map(base, size)
        uc.mem_write(0x08000000, flash)
        for spi in (0x40013008, 0x40003808, 0x40003C08):
            uc.mem_write(spi, b"\3\0\0\0")
        if traced:
            def on(_, access, addr, size, value, data):
                if self.reads is not None and access == UC_MEM_READ and RAM <= addr < RAM + SIZE:
                    self.reads.add((addr, size))
            uc.hook_add(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, on)
        return uc

    def _boot(self, path):
        sim = ArmSim(path)
        if self.model in XP:
            for pin in ("PA8", "PA11", "PC8", "PC9"):
                sim.set_input(pin, 1)
        try:
            sim.run_reset(max_insn=3_000_000 if self.model == "xr60" else 1_000_000)
        except Exception:  # a boot that ends in a wait has filled the RAM by then
            pass
        ram = bytearray(SIZE)
        for first, last, _ in sim.uc.mem_regions():
            for a in range(max(first, RAM), min(last + 1, RAM + SIZE), 0x1000):
                ram[a - RAM:a - RAM + 0x1000] = sim.uc.mem_read(a, 0x1000)
        ram = bytes(ram)
        if self.model in XP:
            if self.rating:
                ram = self.run(self.rating, ram)
            ram = self.run(self.limits, ram)
            return put(ram, self.saving, 1, get(ram, self.saving, 1) & 0xFE)
        self.write(11, 2, ram)  # load the factory defaults
        ram = self.ram()
        if self.model == "18kpv":  # the 12 kW rating, where a write still can set it
            self.write(0, 6 << 5, ram)
            ram = self.ram()
        return self.run(self.limits, ram) if self.limits else ram

    def ram(self):
        return bytes(self.uc.mem_read(RAM, SIZE))

    def call(self, fn, *args):
        regs = (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)
        for r, v in zip(regs, args + (0,) * 4):
            self.uc.reg_write(r, v)
        self.uc.reg_write(UC_ARM_REG_SP, STACK)
        self.uc.reg_write(UC_ARM_REG_LR, RET | 1)
        try:
            self.uc.emu_start(fn | 1, RET, count=400000)
        except UcError:
            return False
        return self.uc.reg_read(UC_ARM_REG_PC) & ~1 == RET

    def run(self, fn, ram):
        self.uc.mem_write(RAM, ram)
        self.call(fn)
        return self.ram()

    def boot(self, ram):
        """The limits worked out again from the settings in ram."""
        if self.model in XP and self.rating:
            ram = self.run(self.rating, ram)
        return self.run(self.limits, ram)

    def write(self, reg, value, ram=None):
        """Func 0x06 through the image's own handler. True if it takes the value; ram() then shows what it did."""
        uc = self.uc
        uc.mem_write(RAM, self.base if ram is None else ram)
        body = struct.pack("<HH", reg, value)
        if self.model in ("18kpv", "gridboss"):
            uc.mem_write(FRAME, b"\1\6" + b"0123456789" + body + b"\0\0")
            uc.mem_write(self.flag, b"\0")
            return self.call(self.handler, FRAME, 0) and uc.mem_read(self.flag, 1)[0] != 1
        if self.model == "xr60":
            f = b"\0\6" + bytes(10) + body
            f += struct.pack("<H", crc(f))
            uc.mem_write(FRAME, f + bytes(8))
            uc.mem_write(self.flag, b"\xee" * 0x20)
            return self.call(self.handler, FRAME, len(f)) and uc.mem_read(self.flag, 2)[1] == 6
        uc.mem_write(self.flag, bytes([uc.mem_read(self.flag, 1)[0] & 0xFE]))
        uc.mem_write(FRAME, b"\1\6" + b"X" * 10 + body + bytes(32))
        uc.mem_write(REPLY, b"\xee" * 0x40)
        old = self.version <= (0x04 if self.model == "12000xp" else 0x0B)  # the handler had no first argument then
        return self.call(self.handler, *((FRAME, REPLY) if old else (0, FRAME, REPLY))) and uc.mem_read(REPLY, 2)[1] == 6

    def cell(self, reg):
        """The halfword of RAM whose changing bits follow what is written to reg, or None."""
        if reg not in self.cells:
            seen = []
            for v in [0, 1, 2, 3, 4, 8, 16, 32, 64, 100, 128, 230, 256, 410, 480, 500, 512, 540, 560, 590, 1024, 1180, 1840,
                      2048, 2400, 2645, 3000, 4096, 4750, 5150, 5900, 6500, 8192, 16384, 32768]:
                if self.write(reg, v):
                    seen.append((v, np.frombuffer(self.ram(), np.uint8).astype(np.uint16)))
            self.cells[reg] = None
            if len(seen) > 1:
                half = np.stack([b[:-1] | b[1:] << 8 for _, b in seen])
                want = np.array([v for v, _ in seen], np.uint16)[:, None]
                moved = np.bitwise_or.reduce(half ^ half[0], axis=0)
                same = (((half ^ want) & moved) == 0).sum(0) * (moved != 0)
                # the frame's own copy of the value fits every register: it also moves for a register that isn't there
                frame = self._frame_copies()
                least = len(seen)
                if reg in PACKED:  # the firmware changes bits of its own there with some values
                    least = least // 2 + 1
                fits = [int(a) for a in np.nonzero(same >= least)[0] if int(a) not in frame]
                if fits:
                    self.cells[reg] = RAM + max(fits, key=lambda a: (bin(int(moved[a])).count("1"), int(same[a])))
        return self.cells[reg]

    def _frame_copies(self):
        if not hasattr(self, "_copies"):
            a, b = [], []
            for reg, keep in ((64, a), (65, b)):
                for v in (1, 2):
                    self.write(reg, v)
                    r = self.ram()
                    keep.append({i for i in range(SIZE - 1) if r[i] == v and r[i + 1] == 0})
            both = (a[0] & a[1]) & (b[0] & b[1])
            self._copies = {x + d for x in both for d in (-1, 0, 1)}
        return self._copies

    def window(self, reg, ram, near=()):
        """[(low, high)] of the values that a write takes, with exact edges between the probes."""
        seen = {}

        def ok(v):
            if v not in seen:
                seen[v] = self.write(reg, v, ram)
            return seen[v]
        probes = set(LADDER) | {x & 0xFFFF for c in near for x in (c - 1, c, c + 1)}
        for r in (reg - 1, reg, reg + 1):
            if self.cells.get(r):
                probes |= {(get(ram, self.cells[r]) + d) & 0xFFFF for d in (-1, 0, 1)}
        probes = sorted(probes)
        ok(probes[0])
        for lo, hi in zip(probes, probes[1:]):
            while hi - lo > 1 and ok(lo) != ok(hi):
                mid = (lo + hi) // 2
                lo, hi = (mid, hi) if ok(mid) == ok(lo) else (lo, mid)
            ok(hi)
        runs = []
        for v in sorted(seen):
            if seen[v]:
                if runs and runs[-1][2]:
                    runs[-1][1] = v
                else:
                    runs.append([v, v, True])
            elif runs:
                runs[-1][2] = False
        return [(a, b) for a, b, _ in runs]

    def bits(self, reg, ram):
        ok = {v: self.write(reg, v, ram) for v in {0} | {1 << a | 1 << b for a in range(16) for b in range(16)}}
        alone = [a for a in range(16) if not ok[1 << a]]
        pairs = [(b, a) for a in range(16) for b in range(a) if not {a, b} & set(alone) and not ok[1 << a | 1 << b]]
        text = ["0 refused"] * (not ok[0]) + [f"bits {alone} refused"] * bool(alone) + [f"pairs {pairs} refused"] * bool(pairs)
        return ", ".join(text) or "every bit"

    def show(self, reg, ram, near=()):
        if reg in PACKED:
            return self.bits(reg, ram)
        return ", ".join(f"{a}-{b}" if a != b else str(a) for a, b in self.window(reg, ram, near)) or "refused"

    def after(self, ram, *writes):
        """RAM after these writes in turn, or None if one is refused."""
        for reg, value in writes:
            if not self.write(reg, value, ram):
                return None
            ram = self.ram()
        return ram


def states(b):
    """[(name, the state it is compared with, RAM)]"""
    out = [("defaults", None, b.base)]

    def add(name, ref, ram):
        out.append((name, ref, ram))
    if b.model in XP:
        hr0 = next(v for v in (0x9AC0, 0x1AC0, 0x9A80, 0x1A80) if b.write(0, v))
        ref = b.boot(b.after(b.base, (0, hr0)))
        out[0] = ("defaults", None, ref)
        for code in range(8):
            ram = b.after(ref, (0, hr0 & ~0xE0 | code << 5))
            add(f"HR 0 b5-7 = {code} (rating)", "defaults", ram and b.boot(ram))
        for sel in (1, 5):
            add(f"HR 0 b0-4 = {sel} (grid default)", "defaults", b.after(ref, (0, hr0 | sel)))
        for kind in (0, 1, 2):
            add(f"HR 0 b8-9 = {kind} (battery type)", "defaults", b.after(ref, (0, hr0 & ~0x300 | kind << 8)))
        for v in (1, 2, 3):
            ram = b.after(ref, (112, v))
            add(f"HR 112 = {v}", "defaults", ram and b.boot(ram))
        ram = b.after(ref, (112, 1), (110, 0))
        add("HR 112 = 1, HR 110 b3 = 0", "defaults", ram and b.boot(ram))
        ram = b.after(ref, (18, 6))
        add("HR 18 = 6", "defaults", ram and b.boot(ram))
        add("IR 0 = 2", "defaults", put(ref, b.state, 1, 2))
        for reg, value in ((105, 30), (169, 480)):
            add(f"HR {reg} = {value}", "defaults", b.after(ref, (reg, value)))
        return out
    usual = b.base
    a = b.cell(1)
    ram = put(usual, a, 2, get(usual, a) | 8)
    for w in ((205, 1), (205, 0), (203, 0)):
        ram = b.after(ram, w) or ram
    us = b.boot(ram) if b.limits else ram
    add("US, HR 205 = 0 (240 V)", None, us)
    ref = "US, HR 205 = 0 (240 V)"
    h = {r: get(us, b.cell(r)) for r in (0, 21, 110, 179)}
    add("HR 205 = 1 (208 V)", ref, b.after(us, (205, 1)))
    add("HR 205 = 5 (220 V)", ref, b.after(us, (205, 5)))
    for code in range(8) if b.limits else ():
        add(f"HR 0 b5-7 = {code} (rating), boot", ref, b.boot(put(us, b.cell(0), 2, h[0] & ~0xE0 | code << 5)))
    for kind, brand in ((0, 0), (1, 0), (1, 1), (2, 0), (2, 1), (2, 6)):
        add(f"HR 0 b8-9 = {kind}, b10-14 = {brand} (battery)", ref, b.after(us, (0, h[0] & ~0x7F00 | kind << 8 | brand << 10)))
    for reg, bit in ((110, 0), (110, 1), (110, 2), (110, 3), (110, 10), (110, 14), (21, 15), (179, 7)):
        add(f"HR {reg} b{bit} flipped", ref, b.after(us, (reg, h[reg] ^ 1 << bit)))
    for reg, value in ((21, 0), (179, 0), (179, 0xFFFF), (233, 1), (233, 0xFFF0), (91, 60), (112, 2), (112, 3), (59, 6),
                       (1000, 1), (1000, 2), (227, 50), (228, 500), (253, 10), (254, 30), (268, 50), (83, 5), (279, 5), (280, 5),
                       (120, 200), (20, 1)):
        add(f"HR {reg} = {value}", ref, b.after(us, (reg, value)))
    for value in (0, 2, 4, 8, 64):
        add(f"IR 0 = {value}", ref, put(us, b.state, 1, value))
    for value in (2, 7, 26, 31):
        ram = b.after(usual, (203, value))
        add(f"HR 203 = {value}, boot", "defaults", ram and (b.boot(ram) if b.limits else ram))
    return out


def report(name):
    b = Bench(name)
    regs = list(range(400)) + [1000]
    if b.model not in XP:
        for r in regs:
            b.cell(r)
    refs, lines = {}, [f"=== {name} ({b.model}, 0x{b.version:02X})"]
    for state, ref, ram in states(b):
        if ram is None:
            lines.append(f"* {state}: the write is refused")
            continue
        shown = {r: b.show(r, ram) for r in regs}
        if ref is None:
            refs[state] = shown
            continue
        moved = collections.defaultdict(list)
        for r in regs:
            if shown[r] != refs[ref][r]:
                moved[refs[ref][r], shown[r]].append(r)
        lines.append(f"* {state}:" + ("" if moved else " nothing moves"))
        lines += [f"    HR {', '.join(map(str, rs))}: {was} -> {now}" for (was, now), rs in moved.items()]
    return "\n".join(lines)


def cells(name, reg):
    """The RAM cells that change what a write to reg takes, found by changing each cell that the handler reads."""
    b, t = Bench(name), Bench(name, traced=True)

    def reads(r, values):
        t.reads = set()
        for v in values:
            t.write(r, v, b.base)
        got, t.reads = t.reads, None
        return got
    found = reads(reg, LADDER)
    near = {get(b.base, a, s) for a, s in found if s <= 2}
    probes = sorted({v for w in b.window(reg, b.base, near) for v in w} | {0, 1, 2, 5, 50, 100, 540, 1000, 3000, 6000, 20000})
    usual = [b.write(reg, v) for v in probes]
    owner = collections.defaultdict(list)
    for r in range(400):
        if b.cell(r):
            owner[b.cell(r)].append(r)
    for a, s in sorted(found - reads(3999, (0, 1))):
        now, hits = get(b.base, a, s), []
        for v in sorted({0, 1, 2, 3, 5, 10, 100, 500, 3000, 6000} | {now ^ 1 << i for i in range(8 * min(s, 2))}):
            if v < 1 << 8 * s and [b.write(reg, p, put(b.base, a, s, v)) for p in probes] != usual:
                hits.append(v)
        if hits:
            who = [r for x in (a, a - 1) for r in owner.get(x, [])]
            print(f"  0x{a:08X} ({s} bytes, now {now}){' = HR ' + str(who[0]) if who else ''}: changed by {hits[:8]}")


def main():
    args = sys.argv[1:]
    names = [n for n in IMAGES if not args or args[0] in n]
    if len(args) > 1:
        for n in names:
            print(n)
            if args[1] == "cells":
                cells(n, int(args[2]))
                continue
            b = Bench(n)
            ram = b.base
            for w in args[3:]:
                if w == "boot":
                    ram = b.boot(ram)
                    continue
                reg, value = w.split("=")
                got = b.after(ram, (int(reg), int(value, 0)))
                print(f"  HR {w}: {'refused' if got is None else 'taken'}")
                ram = got or ram
            reg = int(args[2])
            t = Bench(n, traced=True)
            t.reads = set()
            for v in LADDER:
                t.write(reg, v, ram)
            print(f"  HR {reg}: {b.show(reg, ram, [get(ram, a, s) for a, s in t.reads if s <= 2])}")
        return
    with multiprocessing.Pool(min(4, len(names))) as pool:
        for text in pool.imap(report, names):
            print(text, flush=True)


if __name__ == "__main__":
    main()
