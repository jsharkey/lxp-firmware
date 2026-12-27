#!/usr/bin/env python3
"""
A battery on the ports of a factory inverter App (read-only RE library; models 12000xp 6000xp 18kpv 18kpv2a xr60).

    . env.sh; python3 battlab.py [MODEL ...]        self-test: one EG4 CAN set, controls, and which UART is the battery's

CAN frames go into the bxCAN mailbox registers and the image's own CAN1_RX0 interrupt handler takes them. RS485 bytes go into the UART's data register and
the image's own UART interrupt takes them; what the image sends on that UART is captured. The image's own tasks then run in 1 ms ticks (readlab/tasklab.py),
and registers are read through the image's own Modbus handler (readlab.py). HR 0 is written with function 0x06 through the same handler.
Nothing of the DSP runs, so readings that need a live DSP (IR 81/82 on the XPs) need dsp_alive().
"""
import os
import struct
import sys

LX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path[:0] = [LX + "/tools/readlab", LX + "/tools"]
import readlab as L                                                              # noqa: E402
import tasklab as T                                                              # noqa: E402
from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UcError                 # noqa: E402
from unicorn import arm_const as A                                               # noqa: E402

IMG = {"12000xp": ("loc_ceaa-07", 0x08005000), "6000xp": ("lux1311", 0x08005000), "18kpv": ("lux0860", 0x0800C800), "18kpv2a": ("lux1452", 0x08010000),
       "xr60": ("eg40266", 0x0800C800)}
MODELS = list(IMG)
UARTS = {"usart1": (0x40013800, 37), "usart2": (0x40004400, 38), "usart3": (0x40004800, 39), "uart4": (0x40004C00, 52), "uart5": (0x40005000, 53)}
CAN = 0x40006400
WRITER = {"12000xp": 0x0801F438, "6000xp": 0x08036524}         # the XPs have a second handler for 0x06
ALIVE = {"12000xp": ((0x2000DA3C, 4), 0x2000CE66), "6000xp": ((0x20007340, 2), 0x20006A80)}
TICKFN = {"12000xp": 0x0801BE3E, "6000xp": 0x0801D442}      # called directly
REGS = [4, 5, 62] + list(range(80, 107))
BMS_UART = {"12000xp": "uart5", "6000xp": "uart5", "18kpv": "uart4", "18kpv2a": "uart4", "xr60": "uart4"}     # checked by the self-test


class Rig:
    def __init__(self, model, warm=2500):
        self.model = model
        part, self.vt = IMG[model]
        name = L.names(part)[0]
        self.name = name
        self.lab = lab = T.boot(name)
        self.uc = lab.uc
        self.t = T.Tasks(lab)
        self.uc.mem_write(L.RAM, lab.ram)
        self.tx = []
        self.cantx = []
        self.skip = (11,) if model == "12000xp" else ()            # the display task: 95 % of the time, nothing to do with the battery
        self._hooks()
        self.t.run(warm)
        self.base = self.save()

    # ---------------------------------------------------------------- ports
    def _hooks(self):
        uc = self.uc
        uc.hook_add(UC_HOOK_MEM_READ, lambda u, t, a, n, v, x: u.mem_write(CAN + 8, struct.pack("<I", 0x1C000000 | 0x30303)), begin=CAN + 8, end=CAN + 11)
        uc.hook_add(UC_HOOK_MEM_WRITE, self._release, begin=CAN + 12, end=CAN + 15)
        uc.hook_add(UC_HOOK_MEM_READ, lambda u, t, a, n, v, x: u.mem_write(CAN + 12, struct.pack("<I", self.fmp)), begin=CAN + 12, end=CAN + 15)
        for i in range(3):
            uc.hook_add(UC_HOOK_MEM_WRITE, self._cantx, begin=CAN + 0x180 + 16 * i, end=CAN + 0x183 + 16 * i, user_data=i)
        for n, (b, _) in UARTS.items():
            uc.hook_add(UC_HOOK_MEM_WRITE, self._uarttx, begin=b + 4, end=b + 7, user_data=n)
            uc.hook_add(UC_HOOK_MEM_READ, lambda u, t, a, k, v, x: u.mem_write(x, struct.pack("<I", self.sr)), begin=b, end=b + 3, user_data=b)
        uc.ctl_flush_tb()

    fmp = 0

    def _release(self, uc, t, a, n, v, x):
        if v & 0x20:
            self.fmp = 0

    def _cantx(self, uc, t, a, n, v, i):
        if v & 1:
            b = CAN + 0x180 + 16 * i
            tir, tdt, lo, hi = struct.unpack("<IIII", uc.mem_read(b, 16))
            w = v if n == 4 else tir & 0xFFFF0000 | v
            self.cantx.append((self.t.tick, w >> 3 if w & 4 else w >> 21, struct.pack("<II", lo, hi)[:tdt & 15]))

    def _uarttx(self, uc, t, a, n, v, name):
        self.tx.append((self.t.tick, name, v & 0xFF))

    def _fn(self, at):
        self.uc.reg_write(A.UC_ARM_REG_SP, L.STACK)
        self.uc.reg_write(A.UC_ARM_REG_LR, 0x56000001)
        try:
            self.uc.emu_start(at | 1, 0x56000000, count=200_000)
        except UcError:
            assert self.uc.reg_read(A.UC_ARM_REG_PC) & ~1 == 0x56000000

    def _irq(self, irq):
        """run the image's handler of one interrupt, on a stack above its own RAM"""
        uc = self.uc
        h = struct.unpack("<I", uc.mem_read(self.vt + 4 * (16 + irq), 4))[0]
        uc.reg_write(A.UC_ARM_REG_SP, L.STACK)
        uc.reg_write(A.UC_ARM_REG_LR, 0x56000001)
        try:
            uc.emu_start(h | 1, 0x56000000, count=200_000)
        except UcError as e:
            if uc.reg_read(A.UC_ARM_REG_PC) & ~1 != 0x56000000:
                raise RuntimeError("interrupt %d: %s at %08x" % (irq, e, uc.reg_read(A.UC_ARM_REG_PC)))
        assert uc.reg_read(A.UC_ARM_REG_PC) & ~1 == 0x56000000, "interrupt %d did not return" % irq

    def can(self, *frames, ext=False):
        """(id, data) frames, one after the other, through CAN1_RX0. The length is the data's."""
        uc = self.uc
        for cid, data in frames:
            d = bytes(data)
            e = ext or cid > 0x7FF
            uc.mem_write(CAN + 0x1B0, struct.pack("<II", cid << 3 | 4 if e else cid << 21, len(d)) + d.ljust(8, b"\0"))
            self.fmp = 1
            self._irq(20)
            assert not self.fmp, "frame not taken"

    link = False                                         # True: also run the timer that starts an RS-485 request (slower)
    sr = 0xC0                                            # transmitter always free; 0x20 while a byte arrives

    def rs485(self, data, port=None):
        """bytes into the battery's UART, each through its interrupt"""
        base, irq = UARTS[port or BMS_UART[self.model]]
        uc = self.uc
        assert struct.unpack("<I", uc.mem_read(base + 12, 4))[0] & 0x20, "receive interrupt is off"
        for b in data:
            uc.mem_write(base + 4, struct.pack("<I", b))
            self.sr = 0x20
            self._irq(irq)
            self.sr = 0xC0

    def pump(self):
        """let the battery's UART send what the image has queued"""
        base, irq = UARTS[BMS_UART[self.model]]
        if self.link and self.model in TICKFN:                   # the XPs start a queued request from their 1 ms tick, which tasklab.py doesn't run
            for _ in range(10):
                self._fn(TICKFN[self.model])
        elif self.link:                                          # on the others a 5 kHz timer turns the RS-485 line round, some ms after a request is queued
            for _ in range(50):
                uc = self.uc
                uc.mem_write(0x40000010, b"\1\0\0\0")
                self._irq(28)
        idle = 0
        while idle < 3 and struct.unpack("<I", self.uc.mem_read(base + 12, 4))[0] & 0xC0:
            n = len(self.tx)
            self._irq(irq)
            idle = 0 if len(self.tx) > n else idle + 1

    def sent(self, port=None):
        """bytes that the image sent on the battery's UART since the last call"""
        p = port or BMS_UART[self.model]
        out = [(t, b) for t, n, b in self.tx if n == p]
        self.tx = []
        return out

    # ---------------------------------------------------------------- state
    def save(self):
        tk = self.t
        return (bytes(self.uc.mem_read(L.RAM, L.RAMSZ)), [dict(x, regs=list(x["regs"]) if x["regs"] else None) for x in tk.tasks], tk.tick, dict(tk.dead),
                bytes(self.uc.mem_read(0x40000000, 0x30000)))

    def load(self, s):
        tk = self.t
        self.uc.mem_write(L.RAM, s[0])
        tk.tasks = [dict(x, regs=list(x["regs"]) if x["regs"] else None) for x in s[1]]
        tk.tick, tk.dead = s[2], dict(s[3])
        self.uc.mem_write(0x40000000, s[4])
        self.tx, self.cantx = [], []

    alive = True
    skip = ()

    def _dsp(self):
        """12000XP/6000XP: the marks that a fresh DSP record leaves (tools/parity6k.py `can --limits`), without which IR 81/82 stay 0"""
        k = ALIVE.get(self.model)
        if k and self.alive:
            for a, bit in k[:1]:
                self.uc.mem_write(a, bytes([self.uc.mem_read(a, 1)[0] | bit]))
            self.uc.mem_write(k[1], struct.pack("<H", 5300))

    def run(self, ms):
        for _ in range(max(1, ms // 10)):
            self._dsp()
            self.t.run(10, skip=self.skip)
            self.pump()

    def ir(self, regs=REGS):
        """{register: value} as a Modbus read would give now; the inverter's state is put back"""
        ram = bytes(self.uc.mem_read(L.RAM, L.RAMSZ))
        out = {}
        todo = sorted(regs)
        while todo:
            a = todo[0]
            part = [r for r in todo if r < a + 100]
            v = self.lab.read(4, a, part[-1] - a + 1, ram)
            assert not isinstance(v, str), (a, v)
            out.update({r: v[r - a] for r in part})
            todo = todo[len(part):]
        self.uc.mem_write(L.RAM, ram)
        return out

    def hr(self, a, n=1):
        ram = bytes(self.uc.mem_read(L.RAM, L.RAMSZ))
        v = self.lab.read(3, a, n, ram)
        self.uc.mem_write(L.RAM, ram)
        return v

    def write(self, reg, v):
        """function 0x06 through the image's own handler; the effect stays"""
        lab, uc = self.lab, self.uc
        ram = bytes(uc.mem_read(L.RAM, L.RAMSZ))
        q = lab.request(6, reg, v)
        uc.mem_write(L.REQ, q + bytes(8))
        entry = lab.entry
        lab.entry = WRITER.get(self.model, entry)
        err = lab._call((L.REQ, len(q), lab.port, 0) if lab.kind == "bank" else lab.args, ram)
        lab.entry = entry
        assert not err, err

    def brand(self, code, kind=2):
        v = self.hr(0)[0]
        self.write(0, v & ~0x7F00 | kind << 8 | code << 10)
        got = self.hr(0)[0]
        assert got >> 8 & 0x7F == kind | code << 2, "HR 0 is %04x" % got


# ------------------------------------------------------------------ frames as an EG4 battery sends them (preset 0), values free
def le(*w):
    return struct.pack("<%dH" % len(w), *[x & 0xFFFF for x in w])


def crc16(b):
    return struct.pack("<H", L.crc(b))


def eg4(soc=55, soh=97, v=5312, i=-123, t=251, cv=560, ci=1500, di=2000, dv=450, prot=0, alarm=0, packs=2, permit=0xC0, cap=280, cells=(3331, 3322), temps=None, cyc=17):
    """the standard set; 0x355 and 0x356 with the four words that EG4 batteries fill"""
    return [(0x351, le(cv, ci, di, dv)), (0x355, le(soc, soh, *cells)), (0x356, le(v, i, *(temps or (t, t - 8)))), (0x359, le(prot, alarm) + bytes([packs]) + le(cap) + b"\0"),
            (0x35C, bytes([permit, 0]) + le(cyc) + bytes(4)), (0x35E, b"EG4/LUX\0")]


def diff(a, b):
    return " ".join("%d:%d>%d" % (r, a[r], b[r]) for r in a if a[r] != b[r])


if __name__ == "__main__":
    for m in sys.argv[1:] or MODELS:
        r = Rig(m)
        print("==", m, r.name, "HR0 %04x" % r.hr(0)[0], "dead", r.t.dead)
        r.brand(0)
        r.run(1500)
        a = r.ir()
        s = r.save()
        for label, fr in (("EG4 set", eg4()), ("control: same frames, ids 0x6xx", [(i + 0x300, d) for i, d in eg4()])):
            r.load(s)
            for _ in range(5):
                r.can(*fr)
                r.run(200)
            b = r.ir()
            print("  ", label, {k: v for k, v in b.items() if v != a[k]} or "nothing moves", " can sent", sorted({hex(x[1]) for x in r.cantx}))
