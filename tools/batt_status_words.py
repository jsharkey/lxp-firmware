#!/usr/bin/env python3
"""Which byte of the battery's messages comes out in which input register (IR 80-106)?

Runs the inverter ARM app's own CAN-battery task on marked frames: the frame goes into the task's receive
ring, the task picks its parser by battery brand (HR 0 bits 10-14, battery type lithium), and the register
code is read back. Nothing here is taken from a frame layout: the map is what the emulated firmware does.

  python3 tools/batt_status_words.py map 18kpv            # every brand: CAN id + byte -> register byte
  python3 tools/batt_status_words.py map 18kpv --brand 1 21
  python3 tools/batt_status_words.py bits 18kpv --brand 1 --id 0x35c --byte 0   # each bit alone -> registers
  python3 tools/batt_status_words.py rs485 18kpv          # the RS485 replies instead: EG4 Modbus (brand 0) and
                                                          # Pylontech ASCII (brand 2)
  python3 tools/batt_status_words.py pack IN280           # the battery's side: which of its own warning / protection /
                                                          # fault bits sets each bit it sends (all images: pack all)

Models: 18kpv, 18kpv2a, 12000xp, 6000xp, xr60. Images: reference/ (see reference/README.md), or
LXP_<MODEL>_IMAGE; 18kpv2a (App 0x2A) has no default.
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from arm_sim import STOP, ArmSim                                             # noqa: E402
from unicorn import UC_HOOK_CODE                                             # noqa: E402
from unicorn.arm_const import (UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0,  # noqa: E402
                               UC_ARM_REG_SP)

REF = os.path.join(HERE, "..", "reference")
FACTORY = os.environ.get("LXP_FACTORY_DIR", os.path.join(HERE, "..", "..", "lxp-factory"))
# task: the CAN battery task; wait: its delay call; ring/head/tail: receive ring of 20-byte records;
# ready: byte the task waits for; hr0: address of HR 0; serial: IR bank serializer, or getter; publish: function
# that copies the battery struct into the register block (None: the serializer reads the struct itself);
# eg4: parser of the EG4 Modbus reply; pylon: parser of the ASCII reply; on485: flag "battery is on RS485";
# asked: last ASCII command sent; packs: number of packs; addr: ASCII address being read
M = {
    "18kpv":   dict(img="FAAB-1Bxx_20240528_App.bin", task=0x0802ef4c, wait=0x0800cabc, ring=0x20003358,
                    head=0x20009a4e, tail=0x20009a4f, ready=0x20009af2, hr0=0x200088ec, serial=0x0803c170,
                    eg4=0x08018dd6, pylon=0x080198bc, on485=0x20009b19, asked=0x20009a9d, packs=0x20009b22, addr=0x2000005f),
    "18kpv2a": dict(img=None, task=0x08035e5c, wait=0x0802134c, ring=0x20006608,
                    head=0x2000f491, tail=0x2000f492, ready=0x2000f578, hr0=0x2000dbf8, serial=0x0806d170,
                    eg4=0x08023bd6, pylon=0x080246f0, on485=0x2000f5a4, asked=0x2000f501, packs=0x2000f5ad, addr=0x200001cd),
    "xr60":    dict(img="FCAA-07xx_M3_App_20260713.bin", task=0x08034cf8, wait=0x0802290c, ring=0x200060b4,
                    head=0x2000ea81, tail=0x2000ea82, ready=0x2000eb5d, hr0=0x2000d570, serial=0x0800d004),
    "12000xp": dict(img="ceaa-07xx_vE_260214.bin", task=0x0802b328, wait=0x08014a24, ring=0x20008020,
                    head=0x2000db3e, tail=0x2000db3f, hr0=0x2000c867, getter=0x0801deec, publish=0x080359dc,
                    eg4=0x0803b444, pylon=0x0803b874, on485=0x2000db11, asked=0x200022b4, packs=0x2000db12, addr=0x200022b6),
    "6000xp":  dict(img="ccaa-xx12xx_comm_250806.bin", task=0x08026d1c, wait=0x080169fc, ring=0x20002c34,
                    head=0x2000745f, tail=0x20007460, hr0=0x200063b7, getter=0x08035088, publish=0x0801b390,
                    eg4=0x08023cb8, pylon=0x080240e8, on485=0x20007437, asked=0x2000005a, packs=0x20007438, addr=0x2000005c),
}
REGS = list(range(80, 107))
IDS = [0x300, 0x305, 0x306, 0x30f] + list(range(0x311, 0x325)) + list(range(0x350, 0x361)) + \
      list(range(0x370, 0x382)) + [0x399] + list(range(0x400, 0x406)) + [0x00f]
BANK = 0x20010000                       # scratch page for the bank serializers, just above the RAM


class Inverter:
    def __init__(self, model):
        m = self.m = M[model]
        env = "LXP_%s_IMAGE" % model.upper()
        path = os.environ.get(env) or (os.path.join(REF, m["img"]) if m["img"] else None)
        if not path:
            sys.exit("set %s to the flat image" % env)
        self.sim = ArmSim(path)
        try:
            self.sim.run_reset(max_insn=1_000_000)
        except Exception:               # noqa: BLE001 - the reset run ends by its own limit
            pass
        self.uc = self.sim.uc
        self.uc.mem_map(BANK, 0x1000)
        self.waits = 0
        self.uc.hook_add(UC_HOOK_CODE, self._wait, begin=m["wait"], end=m["wait"] + 1)
        self.snap = self.sim.snapshot()

    def _wait(self, uc, addr, size, ud):
        """The task's delay: return at once the first time, end the run the second time."""
        self.waits += 1
        if self.waits > 1:
            uc.reg_write(UC_ARM_REG_PC, STOP | 1)
            uc.emu_stop()
        else:
            uc.reg_write(UC_ARM_REG_R0, 0)
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR) | 1)

    def setup(self, brand, kind=2):
        m, s = self.m, self.sim
        s.restore(self.snap)
        v = struct.unpack("<H", s.rbytes(m["hr0"], 2))[0]
        s.wbytes(m["hr0"], struct.pack("<H", v & ~0x7f00 | kind << 8 | brand << 10))
        if "ready" in m:
            s.wbytes(m["ready"], b"\1")
        if m.get("publish"):
            s.call(m["publish"], (0, 0, 0))              # sees the new brand and clears its state
        self.frames([(i, bytes(8)) for i in IDS])        # an all-zero frame of each id: opens the "seen" gates

    def frames(self, frames, ext=False):
        """Queue (id, 8 bytes) records and run the task once."""
        m, s = self.m, self.sim
        t = s.rbytes(m["tail"], 1)[0]
        for cid, data in frames:
            rec = struct.pack("<IIBBB", 0 if ext else cid, cid if ext else 0, 4 if ext else 0, 0, 8) + bytes(data) + b"\0"
            s.wbytes(m["ring"] + 20 * t, rec)
            t = (t + 1) % 200
        s.wbytes(m["head"], bytes([t]))
        self.waits = 0
        s.call(m["task"], ())
        if m.get("publish"):
            s.call(m["publish"], (0, 0, 0))

    def regs(self):
        m, s = self.m, self.sim
        if "getter" in m:
            return {r: s.call(m["getter"], (r,)) & 0xffff for r in REGS}
        s.wbytes(BANK, b"\xa5" * 0x200)
        s.call(m["serial"], (0, BANK, 0))
        return dict(zip(range(0x100), struct.unpack("<256H", s.rbytes(BANK, 0x200))))

    def try_frame(self, base, cid, data, ext=False):
        self.sim.restore(base)
        self.frames([(cid, data)], ext)
        return self.regs()

    def reply(self, base, words=None, ascii_=None):
        """One RS485 reply, handed to its parser: Modbus words, or (command, payload bytes) of the ASCII protocol."""
        m, s = self.m, self.sim
        s.restore(base)
        s.wbytes(m["on485"], b"\1")
        if words is not None:
            s.wbytes(BANK + 0x400, bytes([1, 3, 2 * len(words)]) + struct.pack("<%dH" % len(words), *words))
            s.call(m["eg4"], (BANK + 0x400,))
        for cmd, payload in ascii_ or []:
            info = "".join("%02X" % b for b in payload).encode()
            s.wbytes(BANK + 0x400, b"~20024600" + b"0000" + info + b"0000\r")
            s.wbytes(m["asked"], bytes([cmd]))
            s.wbytes(m["packs"], b"\1")
            s.wbytes(m["addr"], b"\2")
            s.call(m["pylon"], (BANK + 0x400, len(info)))
        if m.get("publish"):
            s.call(m["publish"], (0, 0, 0))
        return self.regs()


def changed(a, b):
    return {r: b[r] ^ a[r] for r in REGS if a[r] != b[r]}


def cmd_map(inv, brands, regs):
    for brand in brands:
        inv.setup(brand)
        base = inv.sim.snapshot()
        r0 = inv.regs()
        rows = {}
        for cid in IDS:
            if not changed(r0, inv.try_frame(base, cid, b"\xff" * 8)) and \
               not changed(r0, inv.try_frame(base, cid, bytes(range(1, 9)))):
                continue
            for k in range(8):
                got = [inv.try_frame(base, cid, bytes(8)[:k] + bytes([v]) + bytes(8)[k + 1:]) for v in (0x35, 0x5a, 0xff)]
                for r in regs:
                    for half, sh in (("lo", 0), ("hi", 8)):
                        x = [g[r] >> sh & 0xff for g in got]
                        z = r0[r] >> sh & 0xff
                        if x == [z] * 3:
                            continue
                        how = "=" if x == [0x35, 0x5a, 0xff] else "from %s" % "/".join("%02x" % c for c in x)
                        rows.setdefault((r, half), []).append("%03X[%d]%s" % (cid, k, "" if how == "=" else " " + how))
        print("brand %d" % brand)
        for (r, half), v in sorted(rows.items()):
            print("  IR %d %s: %s" % (r, half, "; ".join(v)))


def cmd_bits(inv, brand, cid, byte, ext=False):
    inv.setup(brand)
    base = inv.sim.snapshot()
    r0 = inv.regs()
    for b in range(8):
        d = bytearray(8)
        d[byte] = 1 << b
        r = inv.try_frame(base, cid, d, ext)
        print("  %X[%d] bit %d -> %s" % (cid, byte, b, ", ".join("IR %d %04x->%04x" % (k, r0[k], r[k]) for k in changed(r0, r)) or "-"))


def show(r0, r):
    return ", ".join("IR %d %04x->%04x" % (k, r0[k], r[k]) for k in changed(r0, r)) or "-"


def cmd_rs485(inv):
    if "eg4" not in inv.m:
        sys.exit("no RS485 battery parser known for this image")
    inv.setup(0)
    base = inv.sim.snapshot()
    r0 = inv.reply(base, words=[0] * 16)
    print("EG4 Modbus reply (brand 0), 16 words:")
    for w in range(16):
        print("  word %d = 0x1234 -> %s" % (w, show(r0, inv.reply(base, words=[0x1234 if i == w else 0 for i in range(16)]))))
    for b in range(8):
        print("  word 7 bit %d -> %s" % (b, show(r0, inv.reply(base, words=[1 << b if i == 7 else 0 for i in range(16)]))))
    inv.setup(2)
    base = inv.sim.snapshot()
    # 0x44 reply: info flag, address, 15 cells, 5 temperatures, charge current, pack voltage, discharge current, status 1-5
    # 0x92 reply: address, charge V, discharge V, charge A, discharge A, status
    def alarm(status, chg=0):
        c92 = (0x92, [2] + [0] * 8 + [chg])
        return [c92, c92, (0x44, [0, 2, 15] + [0] * 15 + [5] + [0] * 5 + [0, 0, 0] + status)]
    r0 = inv.reply(base, ascii_=alarm([0] * 5))
    print("ASCII replies (brand 2):")
    for k in range(5):
        print("  0x44 status %d = 0x5a -> %s" % (k + 1, show(r0, inv.reply(base, ascii_=alarm([0x5a if i == k else 0 for i in range(5)])))))
    for b in range(8):
        print("  0x92 status bit %d -> %s" % (b, show(r0, inv.reply(base, ascii_=alarm([0] * 5, 1 << b)))))


# Battery images. Two families. "old" (AW280, IN280, LL100 = SC100, LP100): one builder fills all frames of the CAN preset
# in RAM; its readings are 16-bit registers copied from the cell monitor board: 0x1a warning, 0x1b protection, 0x1c fault.
# Presets 0-7 are EG4/LUX GRW SLK DY MGR VCT LUX SMA.
# "new" (EC100, LA100, WM314): one task per frame set (numbered in code order, brand not traced), which sends one frame a call, with readings from a getter.
OLD = {"AW280-Z02T30": (0x29F80, 0x2F4FC), "IN280-Z03T13": (0x2A0BC, 0x2F9E4), "LL100-Z02T19": (0x29EE0, 0x2F45C),
       "LP100-Z02T06": (0x2A158, 0x2FAB4)}
NEW = {"EC100-Z03T20": (0x12D34, 0x130F8, 0x1345C, 0x137D4, 0x13B04, 0x14B1C, 0x16D04, 0x1D534, 0x24A0C),
       "LA100-Z03T21": (0x12D38, 0x130FC, 0x13460, 0x137D8, 0x13B08, 0x14B20, 0x16D30, 0x1D56C, 0x24DD8),
       "WM314-Z03T21": (0x12D38, 0x130FC, 0x13460, 0x137D8, 0x13B08, 0x14B20, 0x16D94, 0x1D664, 0x251D4)}
STATUS_IDS = (0x312, 0x319, 0x359, 0x35A, 0x35C)
WARN, PROT, FAULT, LEFT = 0x1A, 0x1B, 0x1C, 0x15              # LEFT: remaining Ah of 280, from which it computes the SOC


class Pack:
    def __init__(self, name):
        from unicorn import UC_ARCH_ARM, UC_MODE_MCLASS, UC_MODE_THUMB, Uc
        self.old = name in OLD
        self.fn = OLD.get(name) or NEW[name]
        self.base = 0x20000 if self.old else 0x10000
        self.img = open(os.path.join(FACTORY, "battery-firmware", "BATT_%s.bin" % name), "rb").read()
        self.u = u = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
        u.mem_map(0, 0x100000)
        u.mem_write(self.base, self.img)
        u.mem_map(0x1FFE0000, 0x60000)
        u.mem_map(0x40000000, 0x100000)
        u.mem_map(0xE0000000, 0x10000)
        self.clean = bytes(u.mem_read(0x1FFE0000, 0x60000))
        self.hooks = {}
        self.sent = []
        if self.old:
            self.find_old()

    def lit(self, at):
        """Value of the literal that the 'ldr rX, [pc, #n]' at this address loads."""
        op = struct.unpack_from("<H", self.img, at - self.base)[0]
        assert op >> 11 == 9, "not a literal load at 0x%x" % at
        return struct.unpack_from("<I", self.img, ((at + 4) & ~3) + (op & 0xFF) * 4 - self.base)[0]

    def lits(self, fn, n):
        """The first n different literals loaded in a function."""
        out, a = [], fn
        while len(out) < n:
            op = struct.unpack_from("<H", self.img, a - self.base)[0]
            if op >> 11 == 9:
                v = self.lit(a)
                if v not in out:
                    out.append(v)
            a += 4 if op >> 11 in (0x1D, 0x1E, 0x1F) else 2
        return out

    def bls(self, fn, n):
        out, a = [], fn
        while len(out) < n:
            h, l = struct.unpack_from("<HH", self.img, a - self.base)
            if h >> 11 == 0x1E and l & 0xD000 == 0xD000:
                s, j1, j2 = h >> 10 & 1, l >> 13 & 1, l >> 11 & 1
                d = s << 24 | (1 ^ j1 ^ s) << 23 | (1 ^ j2 ^ s) << 22 | (h & 0x3FF) << 12 | (l & 0x7FF) << 1
                out.append(a + 4 + (d - (1 << 25) if s else d))
            a += 4 if h >> 11 in (0x1D, 0x1E, 0x1F) else 2
        return out

    def find_old(self):
        """The builder's flags, preset, buffer pointer and the register file, from its own literals."""
        l = [v for v in self.lits(self.fn[0], 12) if v >> 28 == 1 or v >> 28 == 2]
        self.go, self.preset, self.bufp = l[3], l[6], l[7]
        getter = self.bls(self.fn[0], 5)[4]
        self.regfile = self.lits(getter, 1)[0]
        self.rs485 = self.lits(self.fn[1], 1)[0]

    def call(self, fn):
        from unicorn import UC_HOOK_CODE
        from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_SP
        u = self.u

        def on(uc, a, _n, _):
            if a in self.hooks:
                v = self.hooks[a](uc.reg_read(UC_ARM_REG_R0), uc.reg_read(UC_ARM_REG_R1))
                uc.reg_write(UC_ARM_REG_R0, (v or 0) & 0xFFFFFFFF)
                uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR) | 1)
        h = u.hook_add(UC_HOOK_CODE, on)
        u.reg_write(UC_ARM_REG_SP, 0x2003F000)
        u.reg_write(UC_ARM_REG_LR, 0xF0001)
        u.emu_start(fn | 1, 0xF0000, count=3_000_000)
        assert u.reg_read(UC_ARM_REG_PC) & ~1 == 0xF0000, "did not return"
        u.hook_del(h)

    def frames(self, preset, regs):
        """{can id: 8 bytes} of one CAN preset, one pack, with these board registers."""
        u = self.u
        u.mem_write(0x1FFE0000, self.clean)
        out = {}
        if self.old:
            for r, v in {0x24: 16, 0x25: 2800, 0x16: 50, 0x27: 100, LEFT: 140, 0x17: 100, 0: 5300, 0x13: 25, **regs}.items():
                u.mem_write(self.regfile + 2 * r, struct.pack("<H", v))
            u.mem_write(self.go, b"\1")
            u.mem_write(self.preset, bytes([preset]))
            u.mem_write(self.bufp, struct.pack("<I", 0x20030000))
            table = {1: 11, 2: 8, 3: 8, 8: 8, 4: 5, 5: 18, 0: 6, 6: 6, 7: 7}[preset]
            self.hooks = {0x2337C: lambda *_: 0}
            # ids come from a table the start-up code writes in the buffer; use the table's order
            ids = {1: (0x311, 0x312, 0x313, 0x314, 0x315, 0x316, 0x317, 0x318, 0x319, 0x320, 0x321),
                   2: (0x359, 0x351, 0x355, 0x356, 0x35C, 0x35E, 0x373, 0x379), 4: (0x359, 0x351, 0x355, 0x356, 0x35C),
                   5: (0x351, 0x355, 0x356, 0x35A, 0x35E, 0x35F), 0: (0x359, 0x351, 0x355, 0x356, 0x35C, 0x35E)}
            ids[3] = ids[8] = ids[2]
            ids[6] = ids[0]
            self.call(self.fn[0])
            for k in range(table):
                slot = bytes(u.mem_read(0x20030000 + 16 * k, 16))
                i = struct.unpack_from("<I", slot)[0] if preset == 7 else (ids[preset][k] if k < len(ids[preset]) else 0)
                if i:
                    out[i] = slot[8:]
            return out
        getter, send, delay = self.fn[5:8]
        r = {0x11: 0, 0x12: 0, 0x14: 0, 0x1F: 500, 0x20: 1000, 0x17: 50, **regs}

        def snd(_, p):
            m = bytes(u.mem_read(p, 24))
            out[struct.unpack_from("<I", m)[0]] = m[5:13]
        self.hooks = {getter: lambda k, _: r.get(k, 1), delay: lambda *_: 0, send: snd}
        for _ in range(12):
            self.call(self.fn[preset])
        return out

    def rs485_words(self, regs):
        u = self.u
        u.mem_write(0x1FFE0000, self.clean)
        self.hooks = {}
        for r, v in {0x24: 16, 0x25: 2800, 0x16: 50, 0x27: 100, LEFT: 140, 0x17: 100, 0: 5300, **regs}.items():
            u.mem_write(self.regfile + 2 * r, struct.pack("<H", v))
        self.call(self.fn[1])
        return struct.unpack("<16H", u.mem_read(self.rs485, 32))


def brief(why):
    """['protection 0', 'protection 1', 'fault 3'] -> 'protection 0 1, fault 3'"""
    out = {}
    for w in why:
        name, bit = w.rsplit(" ", 1)
        out.setdefault(name, []).append(bit)
    return ", ".join("%s %s" % (n, "any" if len(b) >= 15 else " ".join(b)) for n, b in out.items())


def cmd_pack(names):
    for name in names:
        p = Pack(name)
        print("== %s" % name)
        srcs = [("warning", WARN), ("protection", PROT), ("fault", FAULT)] if p.old else \
               [("protection", 0x11), ("warning", 0x12), ("fault", 0x14)]
        width = 16 if p.old else 32
        for preset in ((0, 1, 2, 3, 4, 5, 6, 7, 8) if p.old else range(5)):
            idle = p.frames(preset, {})
            print(" preset %d: sends %s, maker name %r" % (preset, " ".join("%x" % i for i in sorted(idle)),
                                                           idle.get(0x35E, b"")))
            got = {}
            for sname, reg in srcs:
                for b in range(width):
                    f = p.frames(preset, {reg: 1 << b})
                    for i in STATUS_IDS:
                        for n in range(len(idle.get(i, b""))):
                            for k in range(8):
                                if (f[i][n] ^ idle[i][n]) >> k & 1:
                                    got.setdefault((i, n, k), []).append("%s%s %d" % (
                                        "not " if idle[i][n] >> k & 1 else "", sname, b))
            for (i, n, k), why in sorted(got.items()):
                print("   0x%x byte %d bit %d <- %s" % (i, n, k, brief(why)))
            if 0x35C in idle:
                soc = LEFT if p.old else 0x17
                print("   0x35c[0] when idle %02x; at SOC 0 %02x" % (idle[0x35C][0], p.frames(preset, {soc: 0})[0x35C][0]))
                if not p.old:
                    print("   0x35c[0] charge limit 0: %02x, discharge limit 0: %02x" % (
                        p.frames(preset, {0x1F: 0})[0x35C][0], p.frames(preset, {0x20: 0})[0x35C][0]))
        if p.old:
            print(" EG4 RS485 reply, word 7 (status), 8 (fault), 9 (warning):")
            for what, regs in [("idle", {}), ("SOC 0", {LEFT: 0}), ("SOC 100", {LEFT: 280})] + \
                    [("%s bit %d" % (n, b), {r: 1 << b}) for n, r in srcs for b in range(16)]:
                w = p.rs485_words(regs)[7:10]
                if what[:4] in ("idle", "SOC ") or w != p.rs485_words({})[7:10]:
                    print("   %-16s %04x %04x %04x" % (what, *w))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["map", "bits", "rs485", "pack"])
    p.add_argument("target")
    p.add_argument("--brand", type=int, nargs="*")
    p.add_argument("--id", type=lambda x: int(x, 0))
    p.add_argument("--byte", type=int, default=0)
    p.add_argument("--ext", action="store_true")
    a = p.parse_args()
    if a.cmd == "pack":
        return cmd_pack([n for n in list(OLD) + list(NEW) if a.target in ("all", n, n.split("-")[0])])
    inv = Inverter(a.target)
    if a.cmd == "map":
        cmd_map(inv, a.brand if a.brand is not None else range(30), list(range(80, 106)))
    elif a.cmd == "rs485":
        cmd_rs485(inv)
    else:
        cmd_bits(inv, a.brand[0], a.id, a.byte, a.ext)


if __name__ == "__main__":
    main()
