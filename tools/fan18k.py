#!/usr/bin/env python3
"""
How the 18kPV family drives its fans, by App version (read-only RE tool). See docs/83-18kpv-fan-logic.md.

    python3 tools/fan18k.py IMAGE.hex [...]        FAAB App images from lxp-factory: 1B, 21 (eu0308), 23, 25, 26, 27, 2A

Runs the image's own fan routine in Unicorn, pass after pass, and reads the speed with its own input-register serializer
(IR 185 low byte). One input is set at a time: a temperature or the load, in state 4 unless stated. RAM starts at 0, and
the order and rate of the calls is the test's, not the unit's. It also marks the OCP count and the words behind IR 67, to
see whether the routine reads them or the speed follows them. About 20 s per image, images in parallel.
"""
import re
import sys
from concurrent.futures import ProcessPoolExecutor

from ocp_trip import hex_bytes

# App version: fan routine, serializer, IR 0's state byte, a load word (0.1 W), base of the flag bytes behind IR 6
APPS = {
    "1B": (0x080136F8, 0x0803C170, 0x20009AFF, 0x20009830, 0x20009618),
    "21": (0x0805C994, 0x08048498, 0x2000A414, 0x2000A0C0, 0x20009E48),
    "23": (0x0801C27C, 0x08062174, 0x2000A884, 0x2000A510, 0x2000A298),
    "25": (0x0801CA90, 0x08063D90, 0x2000DF01, 0x2000DB80, 0x2000D8F4),
    "26": (0x0801CCC4, 0x0805BEF0, 0x2000E0D6, 0x2000DD20, 0x2000DA90),
    "27": (0x0801CCE8, 0x0805C61C, 0x2000EC43, 0x2000E870, 0x2000E5C8),
    "2A": (0x080642A4, 0x0806D170, 0x2000F586, 0x2000F188, 0x2000EEC4),
}
PASSES = 2600                                       # the speed moves 1 % per 25 passes
TEMPS = (549, 550, 649, 650, 700, 749, 750, 800, 850, 900, 949, 950)
FALL = (900, 800, 700, 660, 651, 650, 649, 600, 550, 549)
SENSOR = (650, 700, 750, 800, 850, 899, 900)
LOADS = (49, 50, 55, 60, 65, 70, 75, 80, 90, 99, 100)
LOAD_FALL = (60, 50, 45, 41, 40, 39)


class Fan:
    def __init__(self, path):
        from unicorn import UC_ARCH_ARM, UC_MODE_MCLASS, UC_MODE_THUMB, Uc
        self.fan, self.ser, self.state, self.load, self.flags = APPS[re.search(r"FAAB-(..)xx", path)[1]]
        m = hex_bytes(path)
        self.uc = uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
        for base, size in ((0x08000000, 0x100000), (0x20000000, 0x80000), (0x40000000, 0x100000)):
            uc.mem_map(base, size)
        uc.mem_write(0x08000000, bytes(m.get(0x08000000 + i, 0xFF) for i in range(0x100000)))
        src = self.sources()
        self.temps = [src[r][-1][0] for r in (64, 65, 66, 108)]
        self.ocp = src[14][-1][0] - 2                # as in ir67_18k.py
        self.w67 = [a for a in dict.fromkeys(a for a, size in src[67] if size == 2) if a != self.ocp]

    def call(self, fn, *args):
        from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_SP
        for reg, v in zip((UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2), (0x2007F000, 0x080FFFF1) + args):
            self.uc.reg_write(reg, v)
        self.uc.emu_start(fn | 1, 0x080FFFF0, count=2_000_000)

    def sources(self):
        """register -> the RAM reads that led to it"""
        from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
        pend, src, buf = [], {}, 0x20060000

        def read(_uc, _acc, addr, size, _v, _u):
            if addr < 0x20040000 and addr >= 0x20000000:
                pend.append((addr, size))

        def write(_uc, _acc, addr, _size, _v, _u):
            if buf <= addr < buf + 0x400:
                src.setdefault((addr - buf) // 2, []).extend(pend)
                pend.clear()
        hooks = [self.uc.hook_add(UC_HOOK_MEM_READ, read), self.uc.hook_add(UC_HOOK_MEM_WRITE, write)]
        self.call(self.ser, 0, buf, 0)
        for h in hooks:
            self.uc.hook_del(h)
        return src

    def reset(self, state=4):
        self.uc.mem_write(0x20000000, bytes(0x40000))
        self.uc.mem_write(self.state, bytes([state]))

    def put(self, addr, v, n=2):
        self.uc.mem_write(addr, v.to_bytes(n, "little"))

    def speed(self):
        for _ in range(PASSES):
            self.call(self.fan)
        self.call(self.ser, 0, 0x20060000, 0)
        return self.uc.mem_read(0x20060000 + 2 * 185, 1)[0]

    def run(self, addr, values, n=2, fresh=False, scale=1):
        self.reset()
        out = []
        for v in values:
            if fresh:
                self.reset()
            self.put(addr, v * scale, n)
            out.append(self.speed())
        return out


def report(path):
    from unicorn import UC_HOOK_MEM_READ
    f = Fan(path)
    row = lambda xs, ys, d=1: "  ".join("%g:%d" % (x / d, y) for x, y in zip(xs, ys))
    out = [path.rsplit("/", 1)[-1]]
    t = f.temps[2]
    out.append("  C, rising, from off      " + row(TEMPS, f.run(t, TEMPS, fresh=True), 10))
    out.append("  C, falling               " + row(FALL, f.run(t, FALL), 10))
    out.append("  C, from 90 to 60 at once " + row((900, 600), f.run(t, (900, 600)), 10))
    for r, a in zip((64, 65, 66, 108), f.temps):
        out.append("  IR %-3d alone, rising      " % r + row(SENSOR, f.run(a, SENSOR, fresh=True), 10))
    out.append("  load %, rising, from off " + row(LOADS, f.run(f.load, LOADS, 4, True, 1200)))
    out.append("  load %, falling          " + row(LOAD_FALL, f.run(f.load, LOAD_FALL, 4, scale=1200)))
    for temp in (500, 600, 700):                     # a load that drops away at once
        f.reset()
        f.put(t, temp)
        two = []
        for load in (90, 30):
            f.put(f.load, load * 1200, 4)
            two.append(f.speed())
        out.append("  load 90 %% then 30 %% at %d C: %d then %d" % (temp // 10, *two))
    for state in (0, 4):
        f.reset(state)
        f.put(f.flags + 0x10, 2, 1)
        out.append("  IR 6 bit 1 (hardware over-current, E022), state %d: %d" % (state, f.speed()))
    reads = set()
    h = f.uc.hook_add(UC_HOOK_MEM_READ, lambda _u, _a, addr, size, _v, _d: reads.update(range(addr, addr + size)))
    base, marked = [], []
    for temp in (0, 600, 700, 900):
        f.reset()
        f.put(t, temp)
        for _ in range(30):
            f.call(f.fan)
    f.uc.hook_del(h)
    for temp in (600, 700, 900):
        for marks, into in (((), base), ([f.ocp] + f.w67, marked)):
            f.reset()
            f.put(t, temp)
            for a in marks:
                f.put(a, 0x1234)
            into.append(f.speed())
    out.append("  OCP count and IR 67's words: read by the fan routine %s, speeds %s without and %s with marks" % (
        any(a in reads for a in [f.ocp] + f.w67), base, marked))
    return "\n".join(out)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    with ProcessPoolExecutor() as pool:
        for text in pool.map(report, sys.argv[1:]):
            print(text)
