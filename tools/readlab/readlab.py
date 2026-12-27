#!/usr/bin/env python3
"""
Send func 0x03/0x04 reads to any factory ARM image and see what each register's value depends on (read-only RE library).

Used by read_map.py, read_state.py, read_span.py and read_split.py. By itself it prints where the read code of each image is:

    REGVER_DIR=... python3 readlab.py [PART ...]

It finds the code without Ghidra. On the 18kPV, XR 60 and GridBOSS ("bank" images) the frame dispatcher is the function that compares with 3, 4, 6, 0x10
and the SN-less length 8. On the 12000XP and 6000XP ("getter" images) the read handler is the function most like the reference image's. Everything behind
it (register code, shared buffer, reply buffer, RAM behind the registers) comes from running it.

Bank images: a whole frame goes into the dispatcher and the reply comes out of its reply buffer. Getter images: the same frame goes into the read handler.
That is the full path but for the UART driver. $REGVER_DIR/img holds the flat images; they are proprietary, keep them outside the repo.
"""
import collections
import glob
import os
import random
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, ".."), HERE):
    sys.path.insert(0, _p)
import capstone                                                                                     # noqa: E402
from unicorn import UC_HOOK_BLOCK, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UcError                       # noqa: E402
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP  # noqa: E402
from arm_sim import ArmSim, STOP                                                                      # noqa: E402

DIR = os.path.expanduser(os.environ.get("REGVER_DIR", "~/lxp-work/rv"))
FLASH, RAM, RAMSZ = 0x08000000, 0x20000000, 0x10000
REQ, OUT, STACK = 0x2001F000, 0x2001E000, 0x2001D000     # above the 64 KB these parts use, so nothing of the image is overwritten
MODEL = {"FAAB": "18kPV", "FCAA": "XR 60", "IAAB": "GridBOSS", "ceaa": "12000XP", "ccaa": "6000XP"}
READ_REF = {"ceaa": ("loc_ceaa", 0x0801EF68), "ccaa": ("lux1311", 0x0803604C)}
md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
md.skipdata = True


def names(*parts):
    """image names, by model and version; only those with one of `parts` in the name"""
    out = []
    for p in glob.glob(os.path.join(DIR, "img", "*.bin")):
        n = os.path.basename(p)[:-4]
        fam, ver = re.search(r"(FAAB|FCAA|IAAB|ceaa|ccaa)-(?:xx)?([0-9A-F]{2})xx", n).groups()
        if not parts or any(x in n for x in parts):
            out.append((list(MODEL).index(fam), int(ver, 16), n))
    return [n for *_, n in sorted(out)]


def version(name):
    fam, ver = re.search(r"(FAAB|FCAA|IAAB|ceaa|ccaa)-(?:xx)?([0-9A-F]{2})xx", name).groups()
    return MODEL[fam], int(ver, 16)


def crc(b):
    c = 0xFFFF
    for x in b:
        c ^= x
        for _ in range(8):
            c = c >> 1 ^ 0xA001 if c & 1 else c >> 1
    return c


def bl_targets(d):
    t = set()
    for o in range(0, len(d) - 4, 2):
        a, b = struct.unpack_from("<HH", d, o)
        if a & 0xF800 == 0xF000 and b & 0xD000 == 0xD000:
            s = a >> 10 & 1
            off = s << 24 | (1 - (b >> 13 & 1 ^ s)) << 23 | (1 - (b >> 11 & 1 ^ s)) << 22 | (a & 0x3FF) << 12 | (b & 0x7FF) << 1
            x = FLASH + o + 4 + off - (s << 25)
            if FLASH <= x < FLASH + len(d):
                t.add(x)
    return t


def bag(d, a, n):
    k = [i.mnemonic.split(".")[0] + " " + re.sub(r"\[pc, #\w+\]", "LIT", re.sub(r"#0x8\w{6}\b", "@", i.op_str))
         for i in md.disasm(d[a - FLASH:a - FLASH + n], a)]
    return collections.Counter(zip(k, k[1:], k[2:]))


def find_dispatcher(d):
    hits = []
    for a in bl_targets(d):
        cmp_, calls = set(), set()
        for i in md.disasm(d[a - FLASH:a - FLASH + 0x500], a):
            if i.mnemonic.startswith("cmp") and "#" in i.op_str:
                cmp_.add(int(i.op_str.split("#")[1], 0))
            elif i.mnemonic == "bl":
                calls.add(i.op_str)
            elif i.mnemonic.startswith("pop") and "pc" in i.op_str or i.mnemonic == "bx" and i.op_str == "lr":
                break
        if {3, 4, 6, 0x10, 8, 0x21} <= cmp_ and len(calls) >= 8:
            hits.append((len(calls), a))
    return max(hits)[1]


def find_reader(d, fam):
    ref, at = READ_REF[fam]
    with open(glob.glob(os.path.join(DIR, "img", ref + "*"))[0], "rb") as f:
        want = bag(f.read(), at, 0x4A0)
    best = (0, 0)
    for a in bl_targets(d):
        got = bag(d, a, 0x4A0)
        best = max(best, (2 * sum((want & got).values()) / (sum(want.values()) + sum(got.values())), a))
    assert best[0] > 0.5, best
    return best[1]


class Lab:
    """One booted image that answers reads. `ram` is what every request starts from."""

    def __init__(self, name, boot=1_000_000, flash=False):
        self.name, self.kind = name, "bank" if re.search("FAAB|FCAA|IAAB", name) else "getter"
        self.model, self.ver = version(name)
        self.sim = s = ArmSim(os.path.join(DIR, "img", name + ".bin"))
        self.uc = s.uc
        if self.kind == "getter":
            for k in ("PA8", "PA11", "PC8", "PC9"):
                s.set_input(k, 1)
        if flash:
            s.attach_config_flash()                          # a config flash with valid, all-zero records; the XPs create no tasks without
        try:
            s.run_reset(max_insn=boot)
        except Exception:                                    # noqa: BLE001 - the reset run ends by its own limit
            pass
        self._unguard()
        have = {b for b, _, _ in self.uc.mem_regions()}
        self.uc.mem_map(RAM + RAMSZ, RAMSZ) if RAM + RAMSZ not in have else None
        self.ram = bytes(self.uc.mem_read(RAM, RAMSZ))
        self.fam = re.search("FAAB|FCAA|IAAB|ceaa|ccaa", name)[0]
        if self.kind == "bank":
            self.entry = find_dispatcher(s.data)
            self.port = 0 if self.fam == "IAAB" else 2
            self.reply = self._reply_buffer()
        else:
            self.entry, self.reply = find_reader(s.data, self.fam), OUT
            self.args = (0, REQ, OUT, 0)
            self.uc.mem_write(REQ, self.request(3, 0, 1))
            self.uc.mem_write(OUT, bytes(0x140))
            self._call(self.args, None)
            if self.uc.mem_read(OUT + 1, 1)[0] != 3:                  # the older handlers have no first argument
                self.args = (REQ, OUT, 0, 0)
            self.mode = self._mode_flag()
            self.ram = self.patch(self.ram, self.mode, bytes([self.ram[self.mode - RAM] & 0xFE]))
        self.sent = self._sent_copy()
        self.ser, self.buf = {}, None
        if self.kind == "bank":
            for f in (3, 4):
                self.ser[f], self.buf = self._serializer(f)

    @staticmethod
    def patch(ram, addr, data):
        o = addr - RAM
        return ram[:o] + bytes(data) + ram[o + len(data):]

    def _call(self, args, ram):
        uc = self.uc
        uc.mem_write(RAM, self.ram if ram is None else ram)
        for r, v in zip((UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR), (*args, STACK, STOP | 1)):
            uc.reg_write(r, v)
        self.sim._it_prev = None
        try:
            uc.emu_start(self.entry | 1, STOP, count=2_000_000)
        except UcError as e:
            if uc.reg_read(UC_ARM_REG_PC) & ~1 != STOP:
                return "fault %s at %08x" % (e, uc.reg_read(UC_ARM_REG_PC))
        return None if uc.reg_read(UC_ARM_REG_PC) & ~1 == STOP else "no return, at %08x" % uc.reg_read(UC_ARM_REG_PC)

    def _unguard(self):
        """arm_sim's guard against Unicorn's IT-block bug is only needed while something hooks RAM writes, and it takes 2/3 of the time of a read"""
        if self.sim._it_guard is not None:
            self.uc.hook_del(self.sim._it_guard)
            self.uc.ctl_flush_tb()
        self.sim._it_guard = 0                                 # not None, so arm_sim doesn't add it again; hook() does

    def hook(self, *pairs):
        """add hooks; blocks that Unicorn has already translated don't call new ones, so drop those first"""
        self.uc.ctl_flush_tb()
        return [self.uc.hook_add(t, f) for t, f in pairs] + [self.uc.hook_add(UC_HOOK_BLOCK, self.sim._on_it_guard)]

    def unhook(self, hooks):
        for h in hooks:
            self.uc.hook_del(h)
        self.uc.ctl_flush_tb()

    def request(self, func, start, count, std=False):
        q = bytes([0 if self.kind == "bank" else 1, func])
        q += struct.pack(">HH", start, count) if std else bytes(10) + struct.pack("<HH", start, count)
        return q + struct.pack("<H", crc(q))

    def send(self, func, start, count, ram=None, std=False):
        """the raw reply (0x600 bytes) and what went wrong, from the given RAM"""
        q = self.request(func, start, count, std)
        self.uc.mem_write(REQ, q + bytes(8))
        if self.kind == "bank":
            err = self._call((REQ, len(q), self.port, 0), ram)
        else:
            if std:
                ram = self.patch(ram or self.ram, self.mode, bytes([(ram or self.ram)[self.mode - RAM] | 1]))
            err = self._call(self.args, ram)
        return bytes(self.uc.mem_read(self.reply, 0x600)), err

    def read(self, func, start, count, ram=None, std=False):
        """the values, or 'exc N', 'no reply' or 'fault ...'"""
        if self.sent:                                          # an image can build a reply and then not send it
            ram = self.patch(self.ram if ram is None else ram, self.sent, b"\xEE" * 4)
        r, err = self.send(func, start, count, ram, std)
        if err:
            return err
        if self.sent and self.uc.mem_read(self.sent, 4) != r[:4]:
            return "no reply"
        if r[1] != func:
            return "exc %d" % r[2 if std else 14] if r[1] == func | 0x80 else "no reply"
        if r[2 if std else 14] != 2 * count & 0xFF:
            return "bad length"
        return struct.unpack_from((">%dH" if std else "<%dH") % count, r, 3 if std else 15)

    def after(self):
        """RAM as the last request left it"""
        return bytes(self.uc.mem_read(RAM, RAMSZ))

    # ------------------------------------------------ what the code itself shows
    def _reply_buffer(self):
        first = []
        self.reply = RAM
        h = self.hook((UC_HOOK_MEM_WRITE, lambda uc, t, a, n, v, u: first.append((a, v)) if RAM <= a < RAM + RAMSZ and len(first) < 40 else None))
        self.send(3, 0, 1)
        self.unhook(h)
        for i in range(len(first) - 1):                     # address, then function
            if first[i][1] == 0 and first[i + 1] == (first[i][0] + 1, 3):
                return first[i][0]
        raise SystemExit("%s: no reply buffer in %s" % (self.name, first[:10]))

    def _sent_copy(self):
        """where a bank image copies the reply for the UART"""
        if self.kind == "getter":
            return None
        r, _ = self.send(3, 0, 20)
        ram, at = self.after(), -1
        while (at := ram.find(r[:55], at + 1)) >= 0:
            if RAM + at != self.reply:
                return RAM + at
        return None

    def own(self):
        """offsets in RAM of the reply, its copy for the UART and the shared register buffer"""
        out = set(range(self.reply - RAM, self.reply - RAM + 0x110))
        if self.sent:
            out |= set(range(self.sent - RAM, self.sent - RAM + 0x110))
        if self.buf:
            out |= set(range(self.buf - RAM, self.buf - RAM + 0x400))
        return out

    def _mode_flag(self):
        seen = []
        h = self.hook((UC_HOOK_MEM_READ, lambda uc, t, a, n, v, u: seen.append((a, n)) if RAM <= a < RAM + RAMSZ else None),
                      (UC_HOOK_MEM_WRITE, lambda *_: None))
        self.uc.mem_write(REQ, self.request(3, 0, 1))
        self._call(self.args, None)
        self.unhook(h)
        return next(a for a, n in seen if n == 1)

    def _serializer(self, func):
        """(function, buffer): the call that gets (start, buffer, 0) and writes most of the buffer"""
        calls = {}

        def block(uc, a, n, u):
            r0, r1, r2 = (uc.reg_read(r) for r in (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2))
            if a & ~1 in self.targets and r0 == 7 and r2 == 0 and RAM <= r1 < RAM + RAMSZ:
                calls.setdefault(a & ~1, r1)
        if not hasattr(self, "targets"):
            self.targets = bl_targets(self.sim.data)
        h = self.hook((UC_HOOK_BLOCK, block))
        err = self.read(func, 7, 1)
        self.unhook(h)
        assert len(calls) == 1, (self.name, func, calls, err)
        return next(iter(calls.items()))

    def reads(self, func, start, count, ram=None, std=False):
        """RAM bytes the request takes a value from: read before anything wrote them, buffers left out"""
        got, put = set(), set()
        lo, hi = (self.buf or 0), (self.buf or 0) + 0x400

        def rd(uc, t, a, n, v, u):
            if RAM <= a < RAM + RAMSZ:
                got.update(x for x in range(a, a + n) if x not in put)

        def wr(uc, t, a, n, v, u):
            put.update(range(a, a + n))
        h = self.hook((UC_HOOK_MEM_READ, rd), (UC_HOOK_MEM_WRITE, wr))
        self.send(func, start, count, ram, std)
        self.unhook(h)
        return {a for a in got if not lo <= a < hi and not self.reply <= a < self.reply + 0x140}


if __name__ == "__main__":
    for n in names(*sys.argv[1:]):
        lab = Lab(n)
        print("%-50s %-8s entry %08x reply %08x %s %s HR9 %s" % (
            n, lab.model, lab.entry, lab.reply, " ".join("%d:%08x" % x for x in lab.ser.items()),
            "buffer %08x" % lab.buf if lab.buf else "mode %08x" % lab.mode, lab.read(3, 9, 1)), flush=True)
