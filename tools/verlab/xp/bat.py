#!/usr/bin/env python3
"""12000XP and 6000XP: battery CAN frames in the receive ring, the image's own tasks (tasklab), and the registers after it.
    bat.py brands [PART ...]     which registers brand codes 0-31 fill, per App       bat.py soh       IR 5 with the SOH frame
"""
import struct
import sys
import vlab as V

REF = {"ceaa": ("loc_ceaa", dict(ring=0x20008020, head=0x2000db3e, tail=0x2000db3f, hr0=0x2000c867)),
       "ccaa": ("lux1311", dict(ring=0x20002c34, head=0x2000745f, tail=0x20007460, hr0=0x200063b7))}
W = struct.pack
# 0x351: charge volts, charge limit, discharge limit, cut-off volts; 0x355: SOC, SOH, cell max/min; 0x356: volts, current, temperatures
STD = [(0x351, W("<4H", 560, 500, 600, 480)), (0x355, W("<4H", 57, 91, 3401, 3302)), (0x356, W("<4h", 5321, 123, 251, 242)),
       (0x359, bytes((0, 0, 0, 0, 2, 0x11, 0x22, 0))), (0x35C, bytes((0xC0, 0, 0x34, 0x12, 0, 0, 0, 0))), (0x35E, b"EG4-LAB\0"),
       (0x373, W("<4H", 3302, 3401, 273 + 24, 273 + 25)), (0x379, W("<4H", 280, 0, 0, 0))]
PACK = [(0x400 | k << 5 | n, W("<4H", *(0x1111 * (k + 1) + 256 * n + j for j in range(4)))) for n in range(2) for k in range(7)]


class Bat(V.World):
    def __init__(self, part):
        super().__init__(part)
        ref, d = REF["ceaa" if self.info[0] == "12000xp" else "ccaa"]
        self.v = {k: self.at(a, ref) for k, a in d.items()}

    def brand(self, brand, kind=2):
        v = self.hr(0)
        return self.write(0, v & ~0x7F00 | kind << 8 | brand << 10)

    def send(self, frames):
        v = self.v
        t = self.r(v["head"])
        for cid, data in frames:
            self.uc.mem_write(v["ring"] + 20 * t, struct.pack("<IIBBB", cid, 0, 0, 0, 8) + bytes(data) + b"\0")
            t = (t + 1) % 200
        self.w(v["head"], t)

    def feed(self, frames, secs=5):
        for _ in range(secs):
            self.send(frames)
            self.run(1000)


def cc(fam, *parts):
    return parts or V.XP[fam]


REGS = [5] + list(range(80, 107)) + [144, 557, 563] + [5000, 5001, 5002, 5003, 5004, 5005, 5006, 5030]
if __name__ == "__main__":
    what, parts = sys.argv[1], sys.argv[2:]
    if what == "soh":
        for p in V.XP["ceaa"] + V.XP["ccaa"]:
            w = Bat(p)
            w.brand(1)
            w.feed(STD)
            a = w.ir(5)
            w.feed([(c, W("<4H", 57, 80, 3401, 3302) if c == 0x355 else d) for c, d in STD])
            print(w.tag(), "SOC 57 SOH 91: IR 5 = %d + 256 * %d; SOH 80: %d + 256 * %d" % (a & 255, a >> 8, w.ir(5) & 255, w.ir(5) >> 8), "stopped", w.t.dead, flush=True)
    if what == "brands":
        for p in parts:
            w = Bat(p)
            s = w.snap()
            seen = {}
            for b in range(32):
                w.back(s)
                ok = w.brand(b)
                w.feed(STD + PACK, 4)
                v = [x if isinstance(x, int) else "-" for x in w.ir(*REGS)] if ok else "HR 0 refused"
                seen.setdefault(str(v), []).append(b)
            print("==", w.tag(), p)
            for v, b in seen.items():
                print("  brands", b, ":", v, flush=True)
    if what == "limits":                                    # BMS currents in and out, with limits above 655.35 A too
        for p in parts:
            w = Bat(p)
            w.brand(1)
            out = []
            for chg, dis, amps in ((500, 600, 123), (505, 607, -457), (6553, 6553, 3276), (7000, 8000, 3300), (10000, 12000, -5000)):
                f = [(c, W("<4H", 560, chg, dis, 480) if c == 0x351 else W("<4h", 5321, amps, 251, 242) if c == 0x356 else d) for c, d in STD]
                w.feed(f, 25)
                out.append("%d, %d, %d -> %s" % (chg, dis, amps, w.ir(81, 82, 98)))
            print(w.tag(), p, "BMS charge limit, discharge limit, current (0.1 A) -> IR 81, 82, 98:", "; ".join(out), flush=True)
    if what == "status":                                    # which of IR 88, 89, 558 follow the 0x359 / 0x35C frames
        for p in parts:
            w = Bat(p)
            w.brand(1)
            f = lambda a, b: [(c, a if c == 0x359 else b if c == 0x35C else d) for c, d in STD]
            z = bytes(8)
            out = []
            for name, a, b in (("all zero", z, z), ("35C word 1", z, bytes((0xC0, 0, 0x34, 0x12, 0, 0, 0, 0))), ("35C word 2", z, bytes((0xC0, 0, 0x78, 0x56, 0, 0, 0, 0))),
                               ("+ 359 A", bytes((0x11, 0x02, 0x33, 0x04, 0, 0, 0, 0)), z), ("359 B", bytes((0x55, 0x06, 0x77, 0x08, 0, 0, 0, 0)), z), ("all zero", z, z)):
                w.feed(f(a, b), 4)
                out.append("%s: %s" % (name, " ".join("%04x" % v for v in w.ir(88, 89, 99, 100, 558))))
            print(w.tag(), p, "IR 88 89 99 100 558:", "; ".join(out), flush=True)
