#!/usr/bin/env python3
"""
One rig for any 18kPV App image: boot it, set it up over Modbus, feed it DSP frames, run its own tasks, read registers (read-only RE library).

    REGVER_DIR=... LXP_FIRMWARE=.../lxp-firmware python3 verlab.py [PART ...]     # self-test: what was found in each image, and a marked frame through it

Addresses are given once, for a reference image (App 0x1B unless said otherwise). `World.at()` carries them to any other image with tools/regver.py, which
matches functions and RAM by the code around them, neighbour by neighbour.

What is the image's own code: boot, the Modbus handler, the receive task and its parsers, all other periodic tasks, the register code. What isn't: the UART
driver (frames are handed over byte by byte where the task asks its queue for one), the tick (tasklab.py calls each task at its period), the config flash's
content (blank, then factory reset by HR 11 = 2), and HR 0 bits 5-7 and HR 1 bit 3, which newer images lock, so they are put in RAM.
$REGVER_DIR is laid out as for tools/regver.py. It is proprietary: keep it outside the repo.
"""
import collections
import functools
import os
import pickle
import struct
import sys

REPO = os.environ.get("LXP_FIRMWARE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
for _p in ("tools", "tools/readlab"):
    sys.path.insert(0, os.path.join(REPO, _p))
import readlab as L                                                           # noqa: E402
import regver as R                                                            # noqa: E402
import tasklab as T                                                           # noqa: E402
from unicorn import UC_HOOK_CODE, UcError                                     # noqa: E402
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP  # noqa: E402

REF = "lux0860"
RX, QUEUE, CRC, READY = 0x080245CC, 0x080287A2, 0x0801AB42, 0x20009AF2
SETTINGS = 0x200088EC                                                         # HR 0's low byte


def full(part):
    return R.find(part)


@functools.lru_cache(None)
def chain(a, b):
    """the images from a to b, neighbour by neighbour"""
    o = R.order()["FAAB"]
    i, j = o.index(a), o.index(b)
    return o[i:j + 1] if i <= j else o[j:i + 1][::-1]


@functools.lru_cache(None)
def pair(a, b):
    """regver's match of two images, kept in $REGVER_DIR/work: working it out takes seconds"""
    at = os.path.join(R.DIR, "work", "match %s %s.pickle" % (a[:26], b[:26]))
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
    """one function carried to a neighbour: by its instructions, or if it is too small for that, by the matched functions that call it"""
    m = pair(p, q)
    if fn in m.fmap:
        return m.fmap[fn]
    votes = collections.Counter(j[3] for x, y in m.fmap.items() if any(i[3] == fn for i in m.a.funcs[x].ins) for i, j in m.lines(x, y) if i[3] == fn and j[3])
    return votes.most_common(1)[0][0] if votes else None


@functools.lru_cache(None)
def carry(addr, a, b):
    """image a's function or RAM address in image b, or None. RAM: directly if the pair matches it, else through the neighbours"""
    a, b = full(a), full(b)
    if a == b:
        return addr
    if addr < 0x20000000:
        for p, q in zip(chain(a, b), chain(a, b)[1:]):
            addr = step(addr, p, q) if addr else None
        return addr
    x = addr
    for p, q in zip(chain(a, b), chain(a, b)[1:]):
        x = R.base(pair(p, q), x) if x else None
    return x if x else R.base(pair(a, b), addr)


class World:
    def __init__(self, part, model=6, us=True, defaults=True):
        self.name = full(part)
        self.lab = T.boot(self.name)
        self.ver = self.lab.ver
        self.uc = self.lab.uc
        self.t = T.Tasks(self.lab)
        self.uc.mem_write(L.RAM, self.lab.ram)
        self.todo, self.rx, self.page, self.each = None, {}, None, None         # rx: {queue number: bytes that wait there}; each(world): called every ms
        q = self.at(QUEUE)
        assert q, "no queue function"
        self.uc.hook_add(UC_HOOK_CODE, self._queue, begin=q, end=q)
        self.uc.ctl_flush_tb()
        self.settings = self.at(SETTINGS)
        self.ready = self.at(READY)
        self.crc = self.at(CRC)
        self.frames = {}                                                      # record number: frame, sent round and round
        self.turn = 0
        self.rxid = next(x["id"] for x in self.t.tasks if x["entry"] == self.at(RX))
        if defaults:
            self.setup(model, us)

    def at(self, addr, ref=REF):
        return carry(addr, ref, self.name)

    # ------------------------------------------------ memory, calls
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
        """run one function alone; a stop at the instruction limit is an error, not a result"""
        uc = self.uc
        for reg, v in zip((UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3), (*args, 0, 0, 0, 0)):
            uc.reg_write(reg, v & 0xFFFFFFFF)
        uc.reg_write(UC_ARM_REG_SP, L.STACK)
        uc.reg_write(UC_ARM_REG_LR, L.STOP | 1)
        try:
            uc.emu_start(fn | 1, L.STOP, count=limit)
        except UcError as e:
            if uc.reg_read(UC_ARM_REG_PC) & ~1 != L.STOP:
                raise RuntimeError("%s: %08x stopped at %08x: %s" % (self.name[:20], fn, uc.reg_read(UC_ARM_REG_PC), e)) from e
        if uc.reg_read(UC_ARM_REG_PC) & ~1 != L.STOP:
            raise RuntimeError("%s: %08x didn't return, at %08x" % (self.name[:20], fn, uc.reg_read(UC_ARM_REG_PC)))
        return uc.reg_read(UC_ARM_REG_R0)

    # ------------------------------------------------ Modbus, through the image's dispatcher; RAM keeps only what the write left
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

    def bank(self, func, start, count):
        keep = self.ram()
        v = self.lab.read(func, start, count, keep)
        self.uc.mem_write(L.RAM, keep)
        return v

    def write(self, reg, val):
        """func 0x06; True when there was no exception"""
        q = self.lab.request(6, reg, val)
        now = self.ram()
        self.uc.mem_write(L.REQ, q + bytes(8))
        err = self.lab._call((L.REQ, len(q), self.lab.port, 0), now)
        assert not err, (self.name, reg, val, err)
        return self.uc.mem_read(self.lab.reply + 1, 1)[0] == 6

    def write16(self, reg, words):
        q = bytes([0, 16]) + bytes(10) + struct.pack("<HHB", reg, len(words), 2 * len(words)) + struct.pack("<%dH" % len(words), *words)
        q += struct.pack("<H", L.crc(q))
        now = self.ram()
        self.uc.mem_write(L.REQ, q + bytes(8))
        err = self.lab._call((L.REQ, len(q), self.lab.port, 0), now)
        assert not err, (self.name, reg, err)
        return self.uc.mem_read(self.lab.reply + 1, 1)[0] == 16

    def put(self, **regs):
        """put(HR21=...) with the value read back"""
        for k, v in regs.items():
            reg = int(k[2:])
            ok = self.write(reg, v)
            got = self.hr(reg)
            assert ok and got == v, "%s: HR %d = %d: accepted %s, reads %s" % (self.name[:20], reg, v, ok, got)

    def bits(self, reg, set_=0, clear=0):
        self.put(**{"HR%d" % reg: self.hr(reg) & ~clear | set_})

    def setup(self, model, us):
        self.run(3000)
        self.write(11, 2)                                                     # factory defaults
        self.run(3000)
        v = self.r(self.settings) & 0x1F | model << 5
        self.w(self.settings, v)
        one = self.r(self.settings + 2) & ~8 | (8 if us else 0)
        self.w(self.settings + 2, one)
        self.run(1500)
        assert self.hr(0) & 0xE0 == model << 5 and self.hr(1) & 8 == (8 if us else 0), (hex(self.hr(0)), hex(self.hr(1)))

    # ------------------------------------------------ DSP frames
    def _queue(self, uc, addr, size, user):
        """the function by which any task takes a byte from its UART's queue: feed the DSP receive task, and the peers in self.rx"""
        todo = self.todo
        if todo is None:
            todo = self.rx.get(uc.reg_read(UC_ARM_REG_R0) & 0xFF)
            if todo is None:
                return
        if todo:
            uc.mem_write(uc.reg_read(UC_ARM_REG_R1), bytes([todo.pop(0)]))
            uc.reg_write(UC_ARM_REG_R0, 0)
        else:
            uc.reg_write(UC_ARM_REG_R0, 1)
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    def frame(self, rec, data=b"", state=4, fault=0, warn=0, b2=0, b3=0):
        """a 40-byte DSP frame; data is {byte number in the record: value}, numbered as in docs/33 (byte 0 = the record number)"""
        f = bytearray(40)
        f[0], f[1], f[2], f[3], f[8] = 0x44, state, b2, b3, rec
        f[4], f[5], f[0x25] = fault >> 24 & 255, fault >> 16 & 255, fault >> 8 & 255
        f[6], f[7], f[0x24] = warn >> 24 & 255, warn >> 16 & 255, warn >> 12 & 15
        if isinstance(data, dict):
            for k, v in data.items():
                f[8 + k] = v
        else:
            f[9:9 + len(data)] = data
        c = L.crc(bytes(f[:0x26]))
        f[0x26], f[0x27] = c >> 8, c & 255
        return bytes(f)

    def feed(self, records, **kw):
        """records: {number: {byte: value}}; the rest of 0-7 are sent as zeros"""
        self.frames = {n: self.frame(n, records.get(n, {}), **kw) for n in range(8)}

    def lcd(self, page):
        """what the screen answers when it is asked for its page (DWIN frame, register 0x14)"""
        body = bytes([0x83, 0, 0x14, 1, page >> 8, page & 255])
        return b"\x5A\xA5" + bytes([len(body) + 2]) + body + struct.pack("<H", L.crc(body))

    def run(self, ms, skip=()):
        """the tasks for ms; the receive task gets one frame a pass when feed() was called"""
        for _ in range(ms):
            self.t.tick += 1
            if self.page is not None and self.t.tick % 200 == 0:
                self.rx[0] = list(self.lcd(self.page))
            if self.each:
                self.each(self)
            for t in self.t.tasks:
                if t["id"] in self.t.dead or t["id"] in skip or not t["period"] or self.t.tick % t["period"]:
                    continue
                if t["id"] == self.rxid and self.frames:
                    self.todo = list(self.frames[self.turn % 8])
                    self.turn += 1
                    self.w(self.ready, 1)
                    self.t.step(t)
                    self.todo = None
                else:
                    self.t.step(t)


def ver(part):
    return "%02X %s" % (L.version(full(part))[1], full(part).split("_FAAB")[0].split("_")[0])


if __name__ == "__main__":
    for n in L.names(*(sys.argv[1:] or ["FAAB"])):
        w = World(n)
        c = L.crc(b"abcdef")
        w.uc.mem_write(L.REQ, b"abcdef")
        own = w.call(w.crc, L.REQ, 6) & 0xFFFF
        before = w.bank(4, 0, 40)
        w.feed({0: {i: i for i in range(1, 27)}, 1: {i: 0x20 + i for i in range(1, 27)}})
        w.run(1000)
        after = w.bank(4, 0, 40)
        print(ver(n), "settings %08x ready %08x queue %08x crc %s" % (w.settings, w.ready, w.at(QUEUE), own == c), "dead", w.t.dead,
              "HR 0,1", ["%04x" % x for x in w.hr(0, 1)], "IR moved", [i for i in range(40) if before[i] != after[i]], flush=True)
