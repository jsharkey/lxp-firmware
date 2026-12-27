#!/usr/bin/env python3
"""
GridBOSS warnings that changed between App 0x11, 0x13, 0x14 and 0x16 (read-only RE tool).

    . env.sh; python3 gb_warn.py [w000 w006 w016 w003 ir597]

w000, w006: the image's own tasks run (tasklab.py), CAN frames go in through its receive handler. The others run the owning routine alone, on inputs put in RAM.
"""
import struct
import sys

import vlab as V
from gb11 import G, IMG, Unit, final

VERS = ("11", "13", "14", "16")
CANRX = {v: V.carry(G.SYM["13"][0]["canrx"], "eg40168", IMG[v]) for v in VERS}


def world(ver):
    """'started' is set by hand (it needs a measured mains wave), or most tasks wait for ever"""
    w = V.World(IMG[ver])
    S, F = G.SYM[ver][1], G.SYM[ver][0]
    w.isr = F["isr"]
    w.w(S["started"], 1)
    return w


def ir(w, reg):
    """from 0x13 on the sampling interrupt copies the warnings to where the register reads them: run it by hand first"""
    keep = w.snap()
    w.call(w.isr)
    v = w.ir(reg)
    w.back(keep)
    return v


def can(w, ident, data):
    w.uc.mem_write(V.L.REQ, bytes(data) + bytes(8))
    w.call(w.canrx, ident, V.L.REQ)


def w000():
    print("W000 (IR 124 b0): 12 s of the image's tasks without an inverter frame")
    for ver in VERS:
        w = world(ver)
        w.canrx = CANRX[ver]
        out = [w.write(2102, 0), ir(w, 124) & 1]
        w.run(12000)
        out.append(ir(w, 124) & 1)
        ok = w.write(2102, 1)
        w.run(200)
        a = ir(w, 124) & 1
        b = w.write(2102, 0)
        w.run(200)
        print("  0x%s: HR 2102 = 0 accepted %s, b0 at the start %d, after 12 s %d | HR 2102 = 1 accepted %s, b0 %d | back to 0 (%s): %d" % (ver, *out, ok, a, b, ir(w, 124) & 1), flush=True)


def w006():
    print("W006 (IR 124 b6): inverter status word (CAN) with bit 10 for 2 s, then without. One frame every 200 ms.")
    for ver in VERS:
        w = world(ver)
        w.canrx = CANRX[ver]
        log, last, t = [], None, 0

        def step(bit, ms):
            nonlocal t, last
            for _ in range(ms // 200):
                can(w, 2 << 20 | 1 << 16 | 0x1000, [0, 0, 0, bit << 2, 4, 0, 0, 0])
                w.run(200)
                t += 200
                v = ir(w, 124) >> 6 & 1
                if v != last:
                    log.append("%.1f s: %d" % (t / 1000, v))
                    last = v
        step(0, 1000)                                      # control: bit clear, no warning
        step(1, 2000)
        step(0, 130000)
        log.append("end %.0f s" % (t / 1000))
        # and again with the bit on for longer than the hold, then off
        step(1, 125000)
        log.append("bit on until %.1f s" % (t / 1000))
        step(0, 130000)
        log.append("end")
        print("  0x%s" % ver, log, "stopped", w.t.dead, flush=True)


def w016():
    print("W016-W018 (IR 125 b0-2) with HR 2102 = 0 / 2; routines alone")
    for ver in VERS:
        g = Unit(ver)
        rows = []
        for hr in (0, 2):
            row = []
            for what in ("none", "signal", "volt", "freq"):
                g.reset()
                ok = g.wr(2102, hr)
                g.w("src", 1)
                if what == "none":
                    for a, x in (("vgrid", 2400), ("vg_l1", 1200), ("vg_l2", 1200)):
                        g.w(a, x, 2)
                    g.w("fgrid", 6000, 2)
                    g.run("volt", n=2200)
                    g.run("freq", n=30)
                if what == "signal":
                    for k in range(5000):                  # a good wave first, then a dead grid
                        g.w("samp_grid", round(240 * 14.142 * G.math.sin(2 * G.math.pi * k / 320)) if k < 4600 else 0, 2)
                        g.run("signal")
                if what == "volt":
                    for a, x in (("vgrid", 1100), ("vg_l1", 550), ("vg_l2", 550)):
                        g.w(a, x, 2)
                    g.run("volt", n=2200)
                if what == "freq":
                    g.w("fgrid", 5000, 2)
                    g.run("freq", n=100)
                g.run("isr")
                row.append("%s %d (bad flags %d%d%d)" % (what, g.ir(125) & 7, g.r("grid_lost"), g.r("grid_volt_bad"), g.r("grid_freq_bad")))
            rows.append((ok, row))
        print("  0x%s" % ver, "HR 2102 = 0:", rows[0], " = 2:", rows[1], flush=True)


SHED = {"16": 0x08039130, "14": V.carry(0x08039130, "eg40195", IMG["14"])}
RAM16 = dict(bits=0x2000B769, p1=0x2000B4C8, p2=0x2000B4A8, over=0x2000B65E)


def w003():
    print("W003 (IR 124 b3), load shedding: 4 smart load ports of 3 kW each, relays closed; HR 2104 in 100 W")
    for ver in VERS:
        g = Unit(ver)
        g.reset()
        ok = [g.wr(2103, 0x3210), g.hr(2103), g.wr(2104, 100), g.hr(2104)]
        out = []
        for lim in (130, 100):                              # control: under the limit nothing happens
            g.reset()
            g.wr(2103, 0x3210)
            g.wr(2104, lim)
            c = lambda k: V.carry(RAM16[k], "eg40195", IMG[ver])
            fn = V.carry(0x080396B4, "eg40195", IMG[ver]) if ver in SHED else g.F["ocp"]      # 0x14, 0x16: over-current check, then shedding
            g.w("setB+178", 0x55)
            g.w("sl_req", 15)
            g.w("flags", 0xC, 2)
            for a in (c("p1"), c("p2")):
                for i in range(4):
                    g.w(a + 4 * i, 15000, 4)
            g.sim.uc.mem_write(0x4001180C, struct.pack("<I", 0xFFFF))
            n = 0
            while n < 40000 and not (ver in SHED and g.r(c("bits"))):
                g.sim.call(fn)
                n += 1
            g.run("isr")
            out.append("HR 2104 = %d: after %d passes shed ports %x, IR 124 = %04x, IR 506-509 %s" % (lim, n, g.r(c("bits")) if ver in SHED else 0, g.ir(124), [g.ir(r) for r in range(506, 510)] if ver != "11" else "not served"))
        print("  0x%s HR 2103/2104 written, read: %s; %s" % (ver, ok, "; ".join(out)), flush=True)


def ir597():
    print("IR 597 (update ready): the CAN sender alone; no free mailbox (its send call returns 3), so only the new rule can set it")
    ref = dict(send=0x0802E4F4, tx=0x08021778, state=0x2000816C, ready=0x2000816D, word=0x20007F20)
    for ver in VERS:
        g = Unit(ver)
        a = {k: V.carry(x, "eg40168", IMG[ver]) for k, x in ref.items()}
        if ver == "11":                                     # read in 08023ff4
            a.update({"state": 0x20008132, "ready": 0x20008133})
        if None in a.values():
            print("  0x%s: not matched: %s" % (ver, a))
        ret = [3]

        def stub(uc, addr, size, ud):
            uc.reg_write(G.UC_ARM_REG_R0, ret[0])
            uc.reg_write(G.UC_ARM_REG_PC, uc.reg_read(G.UC_ARM_REG_LR))
        g.sim.uc.hook_add(G.UC_HOOK_CODE, stub, None, a["tx"], a["tx"])
        rows = []
        for w0, state, word, r in ((0, 1, 1, 0), (0, 1, 1, 3), (1, 1, 1, 3), (1, 2, 2, 3), (1, 0, 1, 3), (1, 1, 0, 3)):
            g.reset()
            ret[0] = r
            g.w("fault", w0)
            g.w(a["state"], state)
            if a["word"]:
                g.w(a["word"] + 1, word)
            g.w(a["ready"], 0)
            g.sim.call(a["send"])
            rows.append("W000 %d state %d word %d send %s: %d" % (w0, state, word, "ok" if r == 0 else "failed", g.ir(597) if ver != "11" else g.raw(164)))
        print("  0x%s %s" % (ver, rows), {k: x and hex(x) for k, x in a.items()}, flush=True)


if __name__ == "__main__":
    for n in sys.argv[1:] or ("w000", "w006", "w016", "w003", "ir597"):
        globals()[n]()
