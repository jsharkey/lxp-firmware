#!/usr/bin/env python3
"""
What the 18kPV's register code makes of the App's variables, on both sides of a change (read-only RE tool). Only the register code runs here: the variables
behind it (battery records, meter totals) are put in RAM, the same on both images.

    REGVER_DIR=... python3 banks.py [brands|packs|name|wattnode|gen] ...

    brands    IR 85-95 for each battery brand (HR 0 b10-14): the battery block holds its own byte offsets, so a value names its source
    packs     IR 5000-: four pack records filled, the "present" mask 0b0101
    name      IR 5000-5029: a pack record that holds its own byte offsets
    wattnode  IR 56-59 with own counters 1000/2000 and meter totals 300.0/400.0 kWh, per meter type
    gen       IR 231: the generator dry-contact task run by itself, started by hand, by SOC and by loss of the grid
"""
import struct
import sys

import scen
import verlab as V


def brands():
    for p in ("na0051", "lux0696"):
        w = V.World(p)
        block = w.at(0x200076E8)
        for i in range(0x100):
            w.w(block + i, i)
        for i, ref in enumerate((0x20009728, 0x2000972C)):
            pass
        s = scen.SRC(w)
        words = [a for a, n in sorted(s[80]) if a > 0x20009700][:0]
        base = w.settings + 1
        rows = {}
        for b in range(32):
            w.w(base, w.r(base) & 0x83 | b << 2)
            v = w.bank(4, 80, 16)
            rows.setdefault(tuple("%04x" % x for x in v[5:]), []).append(b)
        print(V.ver(p), "battery block %08x" % block)
        for r, b in rows.items():
            print("   brands", ["%02x" % x for x in b], "IR 85-95", " ".join(r))


def packs():
    """The routine that files a CAN frame of a pack (called by itself, frame put in its buffer), then the register code. Two packs report, then only pack 0."""
    for p in ("eu0153", "eg40044"):
        w = V.World(p)
        fn = V.carry(0x0802F408, "eg40044", w.name)
        rec, ring = 0x20005298, 0x200042F8
        idx = {"eu0153": 0x20009AAB, "eg40044": 0x20009B73}[p]
        count = {"eu0153": 0x20009B76, "eg40044": 0x20009C43}[p]
        w.w(idx, 0)

        def cycle(ids):
            for pk in ids:
                for kind in range(7):
                    f = struct.pack("<I", kind << 5 | pk) + bytes(7) + bytes(0x10 * (pk + 1) + kind + i for i in range(8)) + b"\0"
                    w.uc.mem_write(ring, f[:0x14])
                    w.call(fn)
        out = []
        for ids in ((0, 1), (0, 1), (0,), (0,), (0,)):
            w.w(count, 1)
            cycle(ids[::-1])
            v = w.bank(4, 5000, 127)
            out.append("packs %s: %s | %s" % (ids, " ".join("%04x" % x for x in v[2:8]), " ".join("%04x" % x for x in v[32:38])))
        print(V.ver(p), "filing routine %08x; slot 1 | slot 2, first six registers" % fn)
        for o in out:
            print("     ", o)


def name():
    for p, size in (("lux1220", 0x36), ("lux1313", 0x38)):
        w = V.World(p)
        rec = 0x20005338
        mask = {"lux1220": 0x20009F2C, "lux1313": 0x2000A37C}[p]
        for i in range(4 * size):
            w.w(rec + i, i % size)
        w.w(mask, 15, 2)
        v = w.bank(4, 5000, 127)
        print(V.ver(p), "5002-5031 as byte offsets of the record:", " ".join("%04x" % x for x in v[2:32]))


def wattnode():
    for p, exp, imp in (("lux1078", None, None), ("eg40133", 0x20008DE0, 0x20008D08), ("lux1115", 0x20008DE0, 0x20008D08), ("lux0860", None, None)):
        w = V.World(p)
        s = scen.SRC(w)
        own = [min(a for a, _ in s[r]) for r in (56, 58)]
        w.w(own[0], 1000, 4)
        w.w(own[1], 2000, 4)
        near = V.carry(exp, "eg40133", w.name) if exp and p != "eg40133" else exp
        near2 = V.carry(imp, "eg40133", w.name) if imp and p != "eg40133" else imp
        out = []
        if near:
            w.w(near, struct.unpack("<I", struct.pack("<f", 300.0))[0], 4)          # floats in kWh, as the meter sends them
            w.w(near2, struct.unpack("<I", struct.pack("<f", 400.0))[0], 4)
        for t in range(4):
            w.w(w.settings + 2, w.r(w.settings + 2) & ~6 | t << 1)
            out.append("HR 1 b1-2 = %d: IR 56-59 = %s" % (t, w.ir(56, 57, 58, 59)))
        print(V.ver(p), "meter totals at", [hex(x) if x else "none" for x in (near, near2)], "; ".join(out))


def gen():
    """The task of the generator contact, run by itself. Its inputs in RAM: mode 2 (grid or generator allowed), grid flag, battery level; the request comes from
    HR 110 b7 (by hand) or from the "in the window" bit (exercise and charge windows). After 100 passes the request is taken away and it runs on to the end."""
    import regs18k2a as G
    for p in ("lux1398", "lux1452"):
        w = V.World(p)
        fn = w.at(0x080635F4, "lux1452")
        inp, mode, grid, contact = (w.at(a, "lux1452") for a in (0x2000F28C, 0x200001DB, 0x2000F284, 0x2000F294))
        soc = w.at(G.SOC, "lux1452")
        by_hand = w.settings + 0xB2
        first = w.snap()
        for what, hand, window, md, gr, level in (("no request", 0, 0, 2, 2, 80), ("by hand (HR 110 b7)", 0x80, 0, 2, 2, 80), ("window, mode 2, grid lost", 0, 4, 2, 0, 80),
                                                  ("window, mode without grid charge", 0, 4, 1, 2, 80), ("window, input flag b4", 0, 4 | 0x100, 2, 2, 80),
                                                  ("quick charge (HR 234 = 60), window, grid there, SOC 10", 0, 4 | 0x200, 2, 2, 10),
                                                  ("same without quick charge", 0, 4, 2, 2, 10)):
            w.back(first)
            w.w(w.settings + 1, w.r(w.settings + 1) & ~3 | 2)
            w.w(by_hand, w.r(by_hand) & 0x7B | hand)
            w.w(soc, level)
            w.w(mode, md)
            w.w(inp, 0x10 if window & 0x100 else 0)
            w.w(inp + 1, window & 4)
            w.w(grid, gr)
            if window & 0x200:
                w.w(w.at(G.QUICK, "lux1452"), 1, 2)
            w.w(w.at(G.MINUTES, "lux1452"), 60 if window & 0x200 else 0, 2)
            seq = []

            def run(n):
                for _ in range(n):
                    w.call(fn)
                seq.append("%04x/%d" % (w.ir(231), w.r(contact) >> 1 & 1))
            run(1)
            run(100)
            w.w(by_hand, w.r(by_hand) & 0x7F)
            w.w(inp + 1, w.r(inp + 1) & ~4)
            w.w(mode, 2)
            w.w(grid, 2)
            run(5900)
            run(6200)
            print("%s %-34s IR 231 / contact after 1, 101 passes; request gone, 6000, 12200 passes: %s" % (V.ver(p), what, "  ".join(seq)), flush=True)


def ir105():
    """0x0D: the task that writes a new picture set to the screen, and the handler of the screen's answers. 0x0E: the handler of a battery's update answers (CAN)."""
    w = V.World("lux0661")
    out = []
    from unicorn import UC_HOOK_CODE
    from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2
    sent = []
    h = w.uc.hook_add(UC_HOOK_CODE, lambda uc, *_: sent.append((uc.reg_read(UC_ARM_REG_R0), bytes(uc.mem_read(uc.reg_read(UC_ARM_REG_R1), 6)).hex(), uc.reg_read(UC_ARM_REG_R2))),
                      begin=0x08019196, end=0x08019196)
    w.uc.ctl_flush_tb()
    w.w(0x20009406, 10)                                                    # the mode in which the App sends the screen's files
    w.w(0x200091EC, 0x8000, 4)                                             # size of the file
    ack = b"\x5A\xA5\x03\x82\x4F\x4B"
    out.append(w.ir(105))
    for n in range(3):
        w.call(0x08010424)
        out.append(w.ir(105))
        w.uc.mem_write(V.L.REQ, ack)
        w.call(0x0801309A, V.L.REQ)
        out.append(w.ir(105))
    w.uc.hook_del(h)
    print(V.ver("lux0661"), "IR 105 while the screen is updated (block sent, answer 82h heard, ...):", out, "UART, frame start, length:", sent[:3])
    w = V.World("na0051")
    out = []
    for code, what in ((0, "accepted"), (1, "refused")):
        keep = w.snap()
        w.w(0x20009AA5, 0)
        w.w(0x20009B85, 3)                                                 # step of the update: waiting for the first answer
        f = bytes(4) + struct.pack("<I", 0x100000)
        f = bytearray(f.ljust(0x14, b"\0"))
        f[0xE], f[0x10], f[0x11] = 0x20, code, 1
        w.uc.mem_write(0x200042F0, bytes(f))
        w.call(0x08028808)
        out.append("battery %s: IR 105 = %d" % (what, w.ir(105)))
        w.back(keep)
    print(V.ver("na0051"), "; ".join(out))


if __name__ == "__main__":
    for f in sys.argv[1:] or ("brands", "packs", "name", "wattnode", "gen"):
        print("== " + f)
        globals()[f]()
