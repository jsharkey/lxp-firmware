#!/usr/bin/env python3
"""
Run a factory ARM image's own periodic tasks without its links (read-only RE library, any of the five models).

    REGVER_DIR=... python3 tasklab.py [PART ...]       # lists the tasks of an image: entry, period, passes that ran

These images never take the CPU from a task: a task gives it up only in one wait function (read_split.py checks that). So the tasks can be run by hand: each keeps
its own registers and stack, and when it calls the wait function the next one that is due gets the CPU. A tick is 1 ms, as SysTick is set up. Everything
else is the image's code. The task table is found from the saved stacks that boot leaves, and the wait function from the code that yields.
"""
import collections
import re
import struct
import sys

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UcError
from unicorn import arm_const as A

import readlab as L
import read_split as S

REGS = [getattr(A, "UC_ARM_REG_" + r) for r in "R0 R1 R2 R3 R4 R5 R6 R7 R8 R9 R10 R11 R12 LR SP PC CPSR".split()]


def boot(name):
    return L.Lab(name, boot=8_000_000 if re.search("ceaa|ccaa", name) else 1_000_000, flash=True)


class Tasks:
    def __init__(self, lab):
        self.lab, self.uc = lab, lab.uc
        g = self.graph = S.Graph(lab.name)
        callers = collections.defaultdict(set)
        for f, c in g.calls.items():
            for x in c:
                callers[x].add(f)
        self.wait = None
        for f in g.icsr:
            for y in callers[f] | {f}:
                for w in callers[y]:
                    if len(callers[w]) > 5:
                        self.wait = w
        assert self.wait, "no wait function"
        self.table()
        self.uc.hook_add(UC_HOOK_CODE, self._waiting, begin=self.wait, end=self.wait)
        self.uc.hook_add(UC_HOOK_MEM_READ, lambda uc, t, a, n, v, u: uc.mem_write(0x4002200C, bytes(4)), begin=0x4002200C, end=0x4002200F)   # own flash: never busy
        self.uc.ctl_flush_tb()
        self.tick = 0
        self.passes = collections.Counter()
        self.busy, self.dead = collections.Counter(), {}

    def table(self):
        """tasks as boot left them: entry, period in ms, stack"""
        lab, ram = self.lab, self.lab.ram
        size, per = (12, 4) if lab.kind == "getter" else (20, 10)
        w = lambda a: struct.unpack_from("<I", ram, a - L.RAM)[0] if L.RAM <= a < L.RAM + len(ram) - 3 else 0
        best = []
        for at in range(L.RAM, L.RAM + len(ram) - size * 12, 4):      # a row of saved stack pointers whose frames hold code addresses
            row = []
            for i in range(12):
                sp = w(at + i * size)
                pc = w(sp + 56) if sp % 4 == 0 else 0
                if 0x08000000 < pc < 0x08000000 + 0x100000 and (pc & ~1) in self.graph.calls and w(sp + 60) & 0x01000000:
                    row.append((i, pc & ~1, struct.unpack_from("<H", ram, at + i * size + per - L.RAM)[0], sp))
            if len(row) > len(best):
                best, self.at = row, at
        self.size, self.per = size, per
        assert best, "no task table: boot with boot(name)"
        self.tasks = [{"id": i, "entry": pc, "period": p, "sp": sp + 64, "regs": None} for i, pc, p, sp in best]

    def _waiting(self, uc, a, n, u):
        self.stopped = True
        uc.emu_stop()

    def step(self, t, limit=400_000):
        """run one task until it waits"""
        uc = self.uc
        if t["regs"] is None:
            for r in REGS[:13]:
                uc.reg_write(r, 0)
            uc.reg_write(A.UC_ARM_REG_SP, t["sp"])
            pc = t["entry"]
        else:
            for r, x in zip(REGS, t["regs"]):
                uc.reg_write(r, x)
            pc = t["pc"]
        self.stopped = False
        try:
            uc.emu_start(pc | 1, 0x56000000, count=limit)
        except UcError as e:
            self.dead[t["id"]] = "%s at %08x" % (e, uc.reg_read(A.UC_ARM_REG_PC))
            return
        t["regs"] = [uc.reg_read(r) for r in REGS]
        if not self.stopped:                                          # still busy (flash, display): go on at its next turn
            t["pc"] = uc.reg_read(A.UC_ARM_REG_PC) & ~1
            self.busy[t["id"]] += 1
            return
        t["pc"] = uc.reg_read(A.UC_ARM_REG_LR) & ~1
        t["regs"][0] = 1
        t["period"] = struct.unpack("<H", uc.mem_read(self.at + t["id"] * self.size + self.per, 2))[0] or t["period"]      # a task sets its own
        self.passes[t["id"]] += 1

    def run(self, ms, only=None, skip=()):
        for _ in range(ms):
            self.tick += 1
            for t in self.tasks:
                if t["id"] in self.dead or t["id"] in skip or only and t["id"] not in only or not t["period"]:
                    continue
                if self.tick % t["period"] == 0:
                    self.step(t)


if __name__ == "__main__":
    for n in L.names(*sys.argv[1:]):
        t = Tasks(boot(n))
        print(n, "wait %08x, table %08x" % (t.wait, t.at), flush=True)
        t.run(1000)
        for x in t.tasks:
            print("   task %d %08x every %d ms: %d passes %s" % (x["id"], x["entry"], x["period"], t.passes[x["id"]], t.dead.get(x["id"], "")), flush=True)
