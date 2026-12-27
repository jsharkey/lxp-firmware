#!/usr/bin/env python3
"""
Can the two words of a 32-bit value, or the two bytes of one, come from different moments inside one read? (read-only RE tool)

    REGVER_DIR=... python3 read_split.py [PART ...]    # writes split/NAME.json; needs refs/NAME.txt (Ghidra) beside img/

What can change a variable while a read is being answered? Only code that can run in between: an interrupt, or another task if the scheduler can take the
CPU away. So for each image this
  1. checks the scheduler: which code asks for a context switch (writes PENDSVSET), and whether the read path or any interrupt reaches it;
  2. lists the RAM that interrupts write (every function reachable from the vector table, Ghidra's resolved addresses);
  3. traces every register's loads (address, size, place in the code), so it shows which registers take their value from such RAM, and which
     two-word values are read with two loads;
  4. lets the SysTick handler run at 40 places inside the read, with every task's timer due, and compares the reply with an undisturbed one;
  5. reads each two-word value as two requests with the variable going from 65535 to 65536 in between, low word first and high word first;
  6. control: overwrites the variable of one two-word value between its two loads, which must give a mixed value.
Pointers that an interrupt gets at run time (DMA buffers, ring buffers) aren't followed; `indirect` lists the handlers that use any.
"""
import collections
import glob
import json
import os
import re
import struct
import sys

from unicorn import UC_HOOK_BLOCK, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn import arm_const as A

import readlab as L

OUTDIR = os.path.join(L.DIR, "readlab", "split")
DATA = os.path.join(L.HERE, "..", "..", "docs/wiring/ARM-UART5-dongle/data")
FILES = {"12000XP": "12000xp", "18kPV": "18kpv", "6000XP": "6000xp", "XR 60": "xr60", "GridBOSS": "gridboss"}


def vectors(d):
    hits = []
    for at in range(0, len(d) - 0x100, 0x400):
        v = struct.unpack_from("<16I", d, at)
        if L.RAM < v[0] <= 0x20040000 and all(x & 1 and L.FLASH < x < L.FLASH + len(d) for x in (*v[1:7], v[11], v[14], v[15])):
            hits.append(at)
    return struct.unpack_from("<76I", d, hits[-1])


class Graph:
    def __init__(self, name):
        self.calls, self.writes, self.points = (collections.defaultdict(set) for _ in range(3))
        self.icsr, seen = set(), set()
        with open(os.path.join(L.DIR, "refs", name + ".txt")) as f:
            for line in f:
                _, fn, text, refs = line.rstrip("\n").split("\t")
                m = re.search(r"([0-9a-f]{8})$", fn)
                if not m:
                    continue
                fn = int(m[1], 16)
                seen.add(fn)
                if text.startswith("blx r"):
                    self.calls[fn].add(-1)
                if "e000ed04" in refs:
                    self.icsr.add(fn)
                size = {"b": 1, "h": 2, "d": 8}.get((re.match(r"str(\w)?", text) or [0, ""])[1] or "", 4)
                for to, kind in re.findall(r"->([0-9a-f]{8}):(\w+)", refs):
                    to = int(to, 16)
                    if "CALL" in kind or "JUMP" in kind:
                        self.calls[fn].add(to)
                    elif L.RAM <= to < L.RAM + L.RAMSZ:
                        if "WRITE" in kind:
                            self.writes[fn].update(range(to, to + size))
                        elif "READ" not in kind:
                            self.points[fn].add(to)
        self.funcs = seen

    def reach(self, *roots):
        out, todo = set(), list(roots)
        while todo:
            x = todo.pop()
            if x not in out:
                out.add(x)
                todo += [c for c in self.calls.get(x, ()) if c in self.funcs]
        return out


def trace(lab, func):
    """{register: [(pc, address, size)]}, what each register's value is loaded with"""
    out, pend, cur, ram = collections.defaultdict(list), [], [0], lab.ram
    bank, on = lab.kind == "bank", [False]
    lo = lab.buf or 0

    def rd(uc, t, a, n, v, u):
        if on[0] and L.RAM <= a < L.RAM + L.RAMSZ and not (bank and lo <= a < lo + 0x400):
            pend.append((uc.reg_read(A.UC_ARM_REG_PC), a, n))

    def wr(uc, t, a, n, v, u):
        if on[0] and bank and lo <= a < lo + 0x400:
            out[cur[0] + (a - lo) // 2] += pend
            pend.clear()

    def block(uc, a, n, u):                                  # only what the register code itself loads
        if a & ~1 == lab.ser.get(func):
            on[:] = [True, uc.reg_read(A.UC_ARM_REG_LR) & ~1]
            pend.clear()
        elif len(on) > 1 and a & ~1 == on[1]:
            on[0] = False
    on[0] = not bank
    h = lab.hook((UC_HOOK_MEM_READ, rd), (UC_HOOK_MEM_WRITE, wr), (UC_HOOK_BLOCK, block))
    if bank:
        for start in {4: (0, 500, 5000), 3: (0, 500, 2000, 4097, 4500)}[func]:
            cur[0] = start                                   # a refused start doesn't reach the register code
            lab.read(func, start, 1)
    else:
        base = None
        for r in range(600):
            pend.clear()
            lab.read(func, r, 1)
            if r == 9 and func == 4:
                base = set((p, a) for p, a, n in pend)              # a constant register: these loads are the frame's own
            out[r] = list(pend)
        base = base or set()
        for r in out:
            out[r] = [x for x in out[r] if (x[0], x[1]) not in base]
    lab.unhook(h)
    return out


def pairs(model):
    import yaml
    with open(os.path.join(DATA, "fields.yaml")) as f:
        fields = yaml.safe_load(f)
    with open(os.path.join(DATA, "models", FILES[model] + ".yaml")) as f:
        regs = yaml.safe_load(f)
    out = {}
    for k, v in regs["IR"].items():
        for e in v if isinstance(v, list) else [v]:
            if fields.get("fields", fields).get(e.get("field"), {}).get("words") == 2:
                out[int(str(k).split()[0])] = e["field"]
    return out


def disturbed(lab, func, start, count, tick, points=40):
    """the reply when the SysTick handler runs at `points` places inside the read; (reply, ticks run, context switches asked for)"""
    uc, state = lab.uc, {"n": 0, "ran": 0, "asked": 0, "busy": False}
    total = [0]
    h = lab.hook((UC_HOOK_BLOCK, lambda *_: total.__setitem__(0, total[0] + 1)))
    lab.send(func, start, count)
    lab.unhook(h)
    every = max(1, total[0] // points)
    regs = [getattr(A, "UC_ARM_REG_" + r) for r in ("R0 R1 R2 R3 R4 R5 R6 R7 R8 R9 R10 R11 R12 LR SP CPSR".split())]

    def icsr(uc, t, a, n, v, u):
        state["asked"] += bool(v & 1 << 28)
    # stop at block starts, run the handler to its end, go on
    lab.hook((UC_HOOK_MEM_WRITE, lambda *_: None))
    h2 = [uc.hook_add(UC_HOOK_MEM_WRITE, icsr, begin=0xE000ED04, end=0xE000ED07)]
    stops = []

    def block(uc, a, n, u):
        if state["busy"]:
            return
        state["n"] += 1
        if state["n"] % every == 0 and L.FLASH <= a < L.FLASH + len(lab.sim.data):
            stops.append(a)
            uc.emu_stop()
    q = lab.request(func, start, count)
    uc.mem_write(L.REQ, q + bytes(8))
    uc.mem_write(L.RAM, lab.ram)
    args = (L.REQ, len(q), lab.port, 0) if lab.kind == "bank" else lab.args
    for r, v in zip((A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2, A.UC_ARM_REG_R3, A.UC_ARM_REG_SP, A.UC_ARM_REG_LR), (*args, L.STACK, L.STOP | 1)):
        uc.reg_write(r, v)
    h3 = uc.hook_add(UC_HOOK_BLOCK, block)
    pc = lab.entry
    for _ in range(100000):
        try:
            uc.emu_start(pc | 1, L.STOP, count=2_000_000)
        except L.UcError:
            pass
        pc = uc.reg_read(A.UC_ARM_REG_PC)
        if pc & ~1 == L.STOP:
            break
        save = [uc.reg_read(r) for r in regs]
        state["busy"] = True
        uc.reg_write(A.UC_ARM_REG_SP, L.STACK - 0x800)
        uc.reg_write(A.UC_ARM_REG_LR, L.STOP | 1)
        try:
            uc.emu_start(tick | 1, L.STOP, count=200000)
        except L.UcError:
            pass
        assert uc.reg_read(A.UC_ARM_REG_PC) & ~1 == L.STOP, "SysTick handler didn't end: %x" % uc.reg_read(A.UC_ARM_REG_PC)
        state["ran"] += 1
        state["busy"] = False
        for r, v in zip(regs, save):
            uc.reg_write(r, v)
    uc.hook_del(h3)
    for x in h2:
        uc.hook_del(x)
    uc.ctl_flush_tb()
    return bytes(uc.mem_read(lab.reply, 0x140)), state["ran"], state["asked"]


def mixed(lab, func, reg, loads, old=0x0001FFFF, new=0x00020000):
    """control: change a two-word value between its two loads"""
    addr = min(a for _, a, _ in loads)
    ram = lab.patch(lab.ram, addr, struct.pack("<I", old))
    seen = [0]

    def rd(uc, t, a, n, v, u):
        if addr <= a < addr + 4:
            seen[0] += 1
            if seen[0] == 2:
                uc.mem_write(addr, struct.pack("<I", new))
    h = lab.hook((UC_HOOK_MEM_READ, rd), (UC_HOOK_MEM_WRITE, lambda *_: None))
    v = lab.read(func, reg, 2, ram)
    lab.unhook(h)
    plain = lab.read(func, reg, 2, ram)
    return plain, v


def two_requests(lab, names, t):
    """{field: [value before, after, the low word first, the high word first]} when the variable goes from 65535 to 65536 between two reads of one register"""
    out = {}
    for r, field in names.items():
        a = [x for _, x, n in t.get(r, []) if n in (2, 4)]
        b = [x for _, x, n in t.get(r + 1, []) if n in (2, 4)]
        if not a or not b:
            continue
        at = min(a + b)
        swap = lab.read(4, r, 2, lab.patch(lab.ram, at, struct.pack("<I", 0x00010000))) == (1, 0)        # high word in the lower register
        ram = [lab.patch(lab.ram, at, struct.pack("<I", v)) for v in (0xFFFF, 0x10000)]
        got = [[lab.read(4, r + (i ^ swap), 1, m)[0] for i in (0, 1)] for m in ram]               # [moment][low, high]
        out["IR %d %s" % (r, field)] = [got[0][0] | got[0][1] << 16, got[1][0] | got[1][1] << 16, got[0][0] | got[1][1] << 16, got[1][0] | got[0][1] << 16]
    return out


def run(name):
    lab, g = L.Lab(name), Graph(name)
    v = vectors(lab.sim.data)
    irq = {("SysTick" if i == 15 else "IRQ%d" % (i - 16)): x & ~1 for i, x in enumerate(v) if i >= 15 and x & ~1 in g.funcs}
    irq = {k: a for k, a in irq.items() if g.calls.get(a) or g.writes.get(a)}
    isr = {k: g.reach(a) for k, a in irq.items()}
    # the dispatcher also sends the reply, which may wait; what counts is from the first load to the finished reply
    path = g.reach(lab.entry) if lab.kind == "getter" else g.reach(*(f for f in g.calls[lab.entry] if g.calls.get(f, set()) & set(lab.ser.values())))
    res = {"name": name, "model": lab.model, "version": lab.ver,
           "code that asks for a context switch": ["%08x" % f for f in sorted(g.icsr)],
           "in the read path": ["%08x" % f for f in sorted(g.icsr & path)],
           "in an interrupt": {k: ["%08x" % x for x in sorted(g.icsr & s)] for k, s in isr.items() if g.icsr & s},
           "the read runs in an interrupt": [k for k, s in isr.items() if lab.entry in s],
           "indirect": [k for k, s in isr.items() if any(-1 in g.calls.get(x, ()) for x in s)]}
    written = collections.defaultdict(set)
    for k, s in isr.items():
        for f in s:
            for a in g.writes.get(f, ()):
                written[a].add(k)
    names = pairs(lab.model)
    res["registers from RAM an interrupt writes"], res["two words"] = {}, {}
    for func, space in ((4, "IR"), (3, "HR")):
        t = trace(lab, func)
        for r, loads in sorted(t.items()):
            w = {k for _, a, n in loads for x in range(a, a + n) for k in written.get(x, ())}
            if w:
                res["registers from RAM an interrupt writes"]["%s %d" % (space, r)] = [sorted(w), sorted({"%08x/%d" % (a, n) for _, a, n in loads})]
        if func == 4:
            first = None
            for r, field in names.items():
                lo, hi = t.get(r, []), t.get(r + 1, [])
                res["two words"]["IR %d %s" % (r, field)] = {
                    "low": sorted({"%08x/%d" % (a, n) for _, a, n in lo}), "high": sorted({"%08x/%d" % (a, n) for _, a, n in hi}),
                    "loads": len(lo) + len(hi), "interrupt": sorted({k for _, a, n in lo + hi for x in range(a, a + n) for k in written.get(x, ())})}
                if first is None and lo and hi:
                    first = (r, lo + hi)
            res["across two requests: before, after, low word first, high word first"] = two_requests(lab, names, t)
            if first:
                a, b = mixed(lab, 4, *first)
                res["control: written between the loads"] = {"register": "IR %d" % first[0], "undisturbed": list(a), "disturbed": list(b)}
        w = [x for x in t.get(124, []) if x[2] == 4 or lab.fam != "IAAB"] + [x for x in t.get(125, []) if x[2] == 4]
        if func == 4 and lab.fam == "IAAB" and len(w) >= 2:                  # warning 15 goes, warning 16 comes, between the loads
            a, b = mixed(lab, 4, 124, w, 0x8000, 0x10000)
            res["warning word written between the loads"] = {"undisturbed": list(a), "disturbed": list(b)}
    tick, out = v[15] & ~1, {}
    for func, start, count in ((4, 0, 127), (3, 0, 127)):
        plain = lab.send(func, start, count)[0]
        got, ran, asked = disturbed(lab, func, start, count, tick)
        n = 15 + 2 * count if lab.kind == "bank" or True else 0
        diff = [(i - 15) // 2 for i in range(15, n) if got[i] != plain[i]]
        out["%s 0-126" % ("IR" if func == 4 else "HR")] = {"SysTick runs": ran, "context switches asked for": asked, "registers that differ": sorted(set(diff))}
    res["SysTick inside the read"] = out
    os.makedirs(OUTDIR, exist_ok=True)
    with open(os.path.join(OUTDIR, name + ".json"), "w") as f:
        json.dump(res, f, indent=1)
    return res


if __name__ == "__main__":
    for n in L.names(*sys.argv[1:]):
        if not os.path.exists(os.path.join(L.DIR, "refs", n + ".txt")):
            print(n, "no refs yet")
            continue
        r = run(n)
        print("==", n)
        for k in list(r)[3:]:
            x = r[k]
            if k == "two words":
                print("  two loads each:", {a: b["loads"] for a, b in x.items()}, "interrupt:", {a: b["interrupt"] for a, b in x.items() if b["interrupt"]})
            else:
                print("  %s: %s" % (k, x))
