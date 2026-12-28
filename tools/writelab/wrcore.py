#!/usr/bin/env python3
"""Common base of the write-behaviour tools: one booted factory App per model, driven through its own request dispatcher.

    . env.sh            # REGVER_DIR and GRIDBOSS_IMAGES, as for tools/regver.py and tools/gridboss_behave.py
    python3 wrcore.py [MODEL...]        # self-check: a write that must be stored, one that must be refused, func 0x10

MODEL is 12k (12000XP App 07), 6k (6000XP App 12), 18k (18kPV App 1B), 2a (18kPV App 2A), xr (XR 60 App 07) or gb
(GridBOSS App 16). Every other tool here imports Dev:

    d = Dev("18k")          boots, loads the factory defaults; d.base is that state
    d.go(state=None)        back to a snapshot
    d.w(reg, val)           func 0x06: "ok", "exc N", "silent" or "crash"
    d.w16(reg, [vals])      func 0x10, the same answers
    d.bank()                {register: value} for every register that the data lists for the model

Requests start at the function that takes a whole frame, after the length and CRC checks of the UART task. Nothing runs
between two requests, so a change that a task makes later isn't seen (lifetime.py runs the tasks).
"""
import glob
import os
import struct
import sys

LXP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, LXP + "/tools")
RV = os.environ["REGVER_DIR"]
GBD = os.environ.get("GRIDBOSS_IMAGES", "")
NAMES = {"12k": "12000xp", "6k": "6000xp", "18k": "18kpv", "2a": "18kpv", "xr": "xr60", "gb": "gridboss"}
IMG = {"12k": "ceaa-07xx", "6k": "ccaa-xx12xx", "18k": "FAAB-1Bxx", "2a": "FAAB-2Axx", "xr": "FCAA-07xx", "gb": "IAAB-16xx"}
CLOCK = {12, 13, 14}


def image(model):
    return glob.glob("%s/img/*%s*.bin" % (RV, IMG[model]))[0]


def crc(d):
    c = 0xFFFF
    for b in d:
        c ^= b
        for _ in range(8):
            c = c >> 1 ^ 0xA001 if c & 1 else c >> 1
    return c


def data(model, folder="models"):
    import yaml
    p = "%s/docs/wiring/ARM-UART5-dongle/data/%s/%s.yaml" % (LXP, folder, NAMES[model])
    with open(p) as f:
        return yaml.safe_load(f)


def served(model):
    """every holding register that the data names for the model, those listed as not served or always 0 included"""
    from dongle_data import parse_key
    out = set()
    docs = [data(model)] + ([data(model, "newer")] if model == "2a" else [])
    for d in docs:
        for k in d.get("HR") or {}:
            if k != "fields":
                out.update(parse_key(k)[0])
    return sorted(out)


class Dev:
    RAM = (0x20000000, 0x10000)
    MAXREAD = 100

    def __init__(self, model, regs=None):
        self.model = model
        self.regs = regs or served(model)
        getattr(self, "_boot_" + ("xp" if model in ("12k", "6k") else "bank" if model in ("18k", "2a") else model))()
        self.world = self.sim.snapshot()
        if model in ("18k", "2a", "xr"):            # US hardware, HR 1 bit 3: App 2A and the XR 60 don't let a write set it
            ram = self.sim.rbytes(*self.RAM)
            self.w(1, self.bank()[1] ^ 1)           # bit 0 can be written, and shows where the word is
            old = self.bank()[1]
            now = self.sim.rbytes(*self.RAM)
            for a in [i for i in range(0xE000) if ram[i] ^ now[i] == 1]:
                self.sim.restore(self.world)
                self.sim.wbytes(0x20000000 + a, bytes([ram[a] | 8]))
                if self.bank()[1] == old ^ 1 | 8:
                    break
            else:
                raise RuntimeError("HR 1 not found in RAM")
            self.hr1 = 0x20000000 + a
        if self.w(11, 2) != "ok":
            raise RuntimeError("no factory defaults")
        self.base = self.sim.snapshot()
        self.cur = self.base

    # --- boot: as the existing tools do it, plus the factory defaults
    def _boot_xp(self):
        import hr_write_order as H
        m = H.Model(self.model)
        self.sim = m.sim
        self.fn, self.flag = m.H, m.FLAG
        self.req, self.resp = m.REQ, m.RESP
        self.sim.restore(m.snap)
        if self.model == "12k":                     # limits of HR 176 and 177, which the full boot fills in
            self.sim.wbytes(0x2000D0F0, struct.pack("<HH", 240, 15000))

    def _boot_bank(self):
        import regver
        if self.model == "18k":
            import hr_write_order as H
            m = H.Model("18k")
            self.sim = m.sim
            self.sim.restore(m.snap)
            self.fn, self.reply = 0x0801BF78, 0x200075B8
        else:
            b = regver.Bench(regver.find("lux1452"))
            self.sim = b.sim
            self.sim.restore(b.snap)
            m = regver.pair(regver.find("lux0860"), regver.find("lux1452"))[2]
            self.fn, self.reply = m.fmap[0x0801BF78], m.ram[0x200075B8]
        self.req = 0x2000F800 if self.model == "18k" else 0x20001000

    def _boot_xr(self):
        from xr60_dsp import arm
        self.x = arm()
        self.sim = self.x.sim
        self.sim.restore(self.x.snap)
        self.fn, self.req, self.reply = self.x.DISPATCH, self.x.REQ, self.x.REPLY

    def _boot_gb(self):
        import gridboss_behave as G
        self.g = G.GridBoss("16", glob.glob(GBD + "/IAAB-16*.bin")[0] if glob.glob(GBD + "/IAAB-16*.bin")
                            else glob.glob(GBD + "/*IAAB-16*.bin")[0])
        self.sim = self.g.sim
        self.sim.restore(self.g.base)
        self.fn, self.req, self.reply = self.g.disp, 0x2000E000, self.g.reply

    # --- requests
    def go(self, state=None):
        self.cur = state or self.base
        self.sim.restore(self.cur)
        return self

    def keep(self):
        self.cur = self.sim.snapshot()
        return self.cur

    def ask(self, func, body, addr=None):
        """one frame; the reply bytes, or None (silent), or 'crash'"""
        s = self.sim
        a = addr if addr is not None else 0 if self.model in ("xr", "gb") else 1
        if self.model in ("18k", "2a") and addr is None:
            a = 0
        f = bytes([a, func]) + b"0123456789" + body
        f += struct.pack("<H", crc(f))
        try:
            if self.model in ("12k", "6k"):
                s.wbytes(self.flag, bytes([s.rbytes(self.flag, 1)[0] & 0xFE]))
                s.wbytes(self.req, f.ljust(0x140, b"\0"))
                s.wbytes(self.resp, b"\xee" * 0x140)
                fn = self.fn
                if func in (3, 4):
                    import reg_ram_trace as R
                    fn = R.SIXK_HANDLER if self.model == "6k" else 0x0801EF68
                s.call(fn, (0, self.req, self.resp))
                r = s.rbytes(self.resp, 0x140)
            else:
                s.wbytes(self.req, f.ljust(0x140, b"\0"))
                s.wbytes(self.reply, b"\xee" * 0x140)
                s.call(self.fn, (self.req, len(f), 0 if self.model in ("xr", "gb") else 4), count=3_000_000)
                r = s.rbytes(self.reply, 0x140)
        except Exception as e:                      # noqa: BLE001 - a crash is a result too
            self.err = str(e)
            return "crash"
        return None if r[1] == 0xEE else r

    def verdict(self, r):
        if r is None or r == "crash":
            return "silent" if r is None else r
        n = 15 if r[1] & 0x80 else 16               # an unanswered request leaves a header without its CRC
        if crc(r[:n]) != r[n] | r[n + 1] << 8:
            return "silent"
        return "exc %d" % r[14] if r[1] & 0x80 else "ok"

    def w(self, reg, val):
        return self.verdict(self.ask(6, struct.pack("<HH", reg, val & 0xFFFF)))

    def w16(self, reg, vals, n=None):
        n = len(vals) if n is None else n
        return self.verdict(self.ask(16, struct.pack("<HHB", reg, n, 2 * n) + struct.pack("<%dH" % len(vals), *vals)))

    def read(self, reg, n=1, func=3):
        r = self.ask(func, struct.pack("<HH", reg, n))
        if r is None or r == "crash" or r[1] & 0x80:
            return None
        return struct.unpack_from("<%dH" % n, r, 15)

    def bank(self):
        """every register, read in runs; leaves the state as it was"""
        ram = self.sim.rbytes(*self.RAM)
        if not hasattr(self, "runs"):
            self.runs = []
            for r in self.regs:
                if self.runs and r <= self.runs[-1][1] + 5 and r - self.runs[-1][0] < self.MAXREAD:
                    self.runs[-1][1] = r
                else:
                    self.runs.append([r, r])
        out = {}
        for a, b in self.runs:
            v = self.read(a, b - a + 1)
            if v is None:
                for r in range(a, b + 1):
                    x = self.read(r)
                    out[r] = x and x[0]
            else:
                out.update(zip(range(a, b + 1), v))
        self.sim.wbytes(self.RAM[0], ram)
        return {r: out.get(r) for r in self.regs}


def main():
    for m in sys.argv[1:] or IMG:
        d = Dev(m)
        b = d.bank()
        none = [r for r, v in b.items() if v is None]
        good = {"gb": (105, 30)}.get(m, (64, 50))
        d.go()
        v1 = d.w(*good), d.bank()[good[0]]
        d.go()
        v2 = d.w(15, 151), d.bank()[15]
        d.go()
        v3 = d.w16(good[0], [good[1]]), d.bank()[good[0]]
        d.go()
        v4 = d.w16(64, [51, 52]), d.bank()[64], d.bank()[65]
        d.go()
        v5 = d.w(9999, 0), d.verdict(d.ask(5, b"\0\0\0\0"))
        print(m, len(d.regs), "registers, unreadable", none[:20], "HR9", hex(b[9] or 0), "| good", v1, "| bad", v2, "| 0x10", v3, v4, "| no such / func 5", v5)


if __name__ == "__main__":
    main()
