#!/usr/bin/env python3
"""
One rig for any 12000XP, 6000XP, XR 60 and GridBOSS App: boot, the image's own tasks, Modbus reads and writes, calls (read-only RE library).

    . env.sh; python3 vlab.py [PART ...]        # self-test: boots every image, checks a write, a refused write and a read

    w = World("eg40168"); w.write(2102, 1); w.run(1000); w.ir(124); w.call(fn, ...); a = w.at(0x20007b34, "eg40168")

at() carries an address of a reference image to this one with tools/regver.py, neighbour by neighbour (functions by their instructions and
calls, RAM by the matched code that uses it). None means "no match", which is not the same as "doesn't exist".
Not the image's own: the UART drivers, the tick (tasklab.py) and the settings chip (valid, all-zero records; then HR 11 = 2 on the bank images).
"""
import collections
import functools
import os
import pickle
import re
import struct
import sys

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
for _p in ("tools", "tools/readlab"):
    sys.path.insert(0, os.path.join(REPO, _p))
import hr_dependencies as D                                                   # noqa: E402
import readlab as L                                                           # noqa: E402
import regver as R                                                            # noqa: E402
import tasklab as T                                                           # noqa: E402
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE, UC_HOOK_MEM_READ, UcError  # noqa: E402,F401
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP  # noqa: E402

XP = {"ceaa": ("lux0998", "lux1110", "lux1185", "lux1375", "loc_ceaa"),
      "ccaa": ("lux0753", "eg40042", "lux0775", "lux0779", "lux0940", "lux1181", "lux1311", "eg40234", "eg40262", "lux1422")}


def full(part):
    return R.find(part)


@functools.lru_cache(None)
def chain(a, b):
    o = next(c for c in R.order().values() if a in c)
    i, j = o.index(a), o.index(b)
    return o[i:j + 1] if i <= j else o[j:i + 1][::-1]


@functools.lru_cache(None)
def pair(a, b):
    at = os.path.join(R.DIR, "work", "e2 %s %s.pickle" % (a[:26], b[:26]))
    if os.path.exists(at):
        with open(at, "rb") as f:
            fmap, ram = pickle.load(f)
        m = R.Match.__new__(R.Match)
        m.a, m.b, m.fmap, m.ram = R.image(a), R.image(b), fmap, ram
        return m
    m = R.pair(a, b)[2]
    with open(at + ".new", "wb") as f:
        pickle.dump((m.fmap, m.ram), f)
    os.rename(at + ".new", at)
    return m


@functools.lru_cache(None)
def step(fn, p, q):
    m = pair(p, q)
    if fn in m.fmap:
        return m.fmap[fn]
    votes = collections.Counter(j[3] for x, y in m.fmap.items() if any(i[3] == fn for i in m.a.funcs[x].ins) for i, j in m.lines(x, y) if i[3] == fn and j[3])
    return votes.most_common(1)[0][0] if votes else None


@functools.lru_cache(None)
def carry(addr, a, b):
    a, b = full(a), full(b)
    if a == b:
        return addr
    x = addr
    for p, q in zip(chain(a, b), chain(a, b)[1:]):
        if not x:
            break
        x = step(x, p, q) if addr < 0x20000000 else R.base(pair(p, q), x)
    return x or (R.base(pair(a, b), addr) if addr >= 0x20000000 else None)


class World:
    def __init__(self, part, defaults=True, boot=None):
        self.name = full(part)
        self.lab = T.boot(self.name) if boot is None else L.Lab(self.name, boot=boot, flash=True)
        self.ver, self.uc = self.lab.ver, self.lab.uc
        self.t = T.Tasks(self.lab)
        self.uc.mem_write(L.RAM, self.lab.ram)
        self.bank = self.lab.kind == "bank"
        self.info = D.IMAGES[self.name]
        self.stub = {}
        if defaults:
            self.run(1500)
            if self.bank:
                self.write(11, 2)
                self.run(1500)

    def tag(self):
        return "%s %02X" % (self.info[0], self.ver)

    def at(self, addr, ref):
        return carry(addr, ref, self.name)

    def r(self, a, n=1, signed=False):
        return int.from_bytes(self.uc.mem_read(a, n), "little", signed=signed)

    def w(self, a, v, n=1):
        self.uc.mem_write(a, (v & (1 << 8 * n) - 1).to_bytes(n, "little"))

    def ram(self):
        return bytes(self.uc.mem_read(L.RAM, L.RAMSZ))

    def snap(self):
        return self.ram(), [dict(x) for x in self.t.tasks], self.t.tick, dict(self.t.dead)

    def back(self, s):
        self.uc.mem_write(L.RAM, s[0])
        self.t.tasks = [dict(x) for x in s[1]]
        self.t.tick, self.t.dead = s[2], dict(s[3])

    def call(self, fn, *args, limit=3_000_000):
        uc = self.uc
        for reg, v in zip((UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3), (*args, 0, 0, 0, 0)):
            uc.reg_write(reg, v & 0xFFFFFFFF)
        uc.reg_write(UC_ARM_REG_SP, L.STACK)
        uc.reg_write(UC_ARM_REG_LR, L.STOP | 1)
        self.lab.sim._it_prev = None
        try:
            uc.emu_start(fn | 1, L.STOP, count=limit)
        except UcError as e:
            if uc.reg_read(UC_ARM_REG_PC) & ~1 != L.STOP:
                raise RuntimeError("%s: %08x stopped at %08x: %s" % (self.name[:20], fn, uc.reg_read(UC_ARM_REG_PC), e)) from e
        if uc.reg_read(UC_ARM_REG_PC) & ~1 != L.STOP:
            raise RuntimeError("%s: %08x didn't return, at %08x" % (self.name[:20], fn, uc.reg_read(UC_ARM_REG_PC)))
        return uc.reg_read(UC_ARM_REG_R0)

    def ret(self, fn, val=0):
        """calls to fn return val at once"""
        def h(uc, a, n, u):
            v = self.stub[fn]
            uc.reg_write(UC_ARM_REG_R0, (v() if callable(v) else v) & 0xFFFFFFFF)
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
        if fn not in self.stub:
            self.uc.hook_add(UC_HOOK_CODE, h, begin=fn, end=fn)
            self.uc.ctl_flush_tb()
        self.stub[fn] = val

    def ir(self, *regs):
        return self._get(4, regs)

    def hr(self, *regs):
        return self._get(3, regs)

    def _get(self, func, regs):
        keep, out = self.ram(), []
        for r in regs:
            v = self.lab.read(func, r, 1, keep)
            out.append(v if isinstance(v, str) else v[0])
        self.uc.mem_write(L.RAM, keep)
        return out[0] if len(out) == 1 else out

    def bankread(self, func, start, count):
        keep = self.ram()
        v = self.lab.read(func, start, count, keep)
        self.uc.mem_write(L.RAM, keep)
        return v

    def write(self, reg, val):
        """func 0x06 through the image's own code. True when it isn't refused"""
        if self.bank:
            q = self.lab.request(6, reg, val)
            now = self.ram()
            self.uc.mem_write(L.REQ, q + bytes(8))
            err = self.lab._call((L.REQ, len(q), self.lab.port, 0), now)
            assert not err, (self.name, reg, val, err)
            return self.uc.mem_read(self.lab.reply + 1, 1)[0] == 6
        handler, flag = self.info[2], self.info[3]
        self.w(flag, self.r(flag) & 0xFE)
        self.uc.mem_write(L.REQ, b"\1\6" + b"X" * 10 + struct.pack("<HH", reg, val) + bytes(32))
        self.uc.mem_write(L.OUT, b"\xee" * 0x40)
        old = self.ver <= (0x04 if self.info[0] == "12000xp" else 0x0B)
        self.call(handler, *((L.REQ, L.OUT) if old else (0, L.REQ, L.OUT)))
        return self.uc.mem_read(L.OUT, 2)[1] == 6

    def put(self, *pairs):
        for reg, v in pairs:
            ok = self.write(reg, v)
            got = self.hr(reg)
            assert ok and got == v, "%s: HR %d = %d: accepted %s, reads %s" % (self.name[:20], reg, v, ok, got)

    def run(self, ms, only=None, skip=()):
        self.t.run(ms, only, skip)


if __name__ == "__main__":
    for n in L.names(*(sys.argv[1:] or ("ceaa", "ccaa", "FCAA", "IAAB"))):
        w = World(n)
        reg, good, bad = (64, 77, 0xFFFF) if "IAAB" not in n else (20, w.hr(20), 0xFFFF)
        a = w.write(reg, good), w.hr(reg)
        b = w.write(reg, bad), w.hr(reg)
        print(w.tag(), "HR %d = %d:" % (reg, good), a, "= 65535:", b, "HR 9 %04x" % w.hr(9), "IR 0-9", w.bankread(4, 0, 10), "tasks stopped", w.t.dead, flush=True)
