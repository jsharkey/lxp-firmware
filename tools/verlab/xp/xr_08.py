#!/usr/bin/env python3
"""XR 60, App 0x07 against 0x08.   xr_08.py frames|save|restart|flags|pack|accouple|fans|date|clip|upgrade [ARG ...]
    frames   the same random DSP records through both frame parsers alone, then every input register through each read code
    save     how long after a write the image's own tasks store the settings (its record writer, 08022aa8 on 07), one write or many
    date     HR 264-266 through the image's own tasks and settings check
    clip     accepted and refused values of the settings whose range moved
    upgrade  the settings check of 08 on the settings of 07"""
import random
import struct
import sys
import vlab as V
REF, NEW = "eg40266", "eg40277"
PARSE, BUF, CFG, STORE, CHECK = 0x080197B0, 0x2000E470, 0x2000D570, 0x08022AA8, 0x08021A38
IRS = range(0, 260)


def frames(*recs):
    ws = [V.World(p) for p in (REF, NEW)]
    ss = [w.snap() for w in ws]
    for rec in [int(x) for x in recs] or range(14):
        rnd, bad = random.Random(rec), {}
        for _ in range(60):
            f = bytes([rec]) + bytes(rnd.randrange(256) for _ in range(99))        # the buffer holds 100
            got = []
            for w, s in zip(ws, ss):
                w.back(s)
                w.uc.mem_write(w.at(BUF, REF), f)
                w.call(w.at(PARSE, REF), 0, 0, 0, 0)
                got.append(w.ir(*IRS))
            for r, x, y in zip(IRS, *got):
                if x != y:
                    bad.setdefault(r, []).append((x, y))
        print("record", rec, {r: (len(v), v[:2]) for r, v in bad.items()}, flush=True)


def save(*case):
    """save PART WRITES GAP_MS [SECONDS]: only record 0, the one with HR 64, counts"""
    p, n, gap, most = case[0], int(case[1]), int(case[2]), int(case[3]) if len(case) > 3 else 2000
    w = V.World(p)
    hits = []
    w.uc.hook_add(V.UC_HOOK_CODE, lambda uc, a, k, u: uc.reg_read(V.UC_ARM_REG_R0) or hits.append(w.t.tick), begin=w.at(STORE, REF), end=w.at(STORE, REF))
    w.uc.ctl_flush_tb()
    w.run(3000)
    hits.clear()
    t0 = w.t.tick
    for i in range(n):
        assert w.write(64, 50 + i % 40)
        w.run(gap)
    t1 = w.t.tick
    while (not hits or hits[-1] < t1 - gap) and w.t.tick - t0 < most * 1000:
        w.run(20000)
    print(w.tag(), "%d writes of HR 64, %d ms apart, the last at %.1f s: stored after" % (n, gap, (t1 - gap - t0) / 1000), [round((t - t0) / 1000, 1) for t in hits][:4], "... %d times" % len(hits), flush=True)


def restart():
    """a write of HR 64, then HR 11 bit 7 (restart)"""
    for p in (REF, NEW):
        w = V.World(p)
        hits = []
        w.uc.hook_add(V.UC_HOOK_CODE, lambda uc, a, k, u: uc.reg_read(V.UC_ARM_REG_R0) or hits.append(w.t.tick), begin=w.at(STORE, REF), end=w.at(STORE, REF))
        w.uc.ctl_flush_tb()
        w.run(3000)
        hits.clear()
        t0 = w.t.tick
        a = w.write(64, 55), w.write(11, 128)
        try:
            w.run(5000)
            e = ""
        except Exception as x:
            e = repr(x)[:120]
        print(w.tag(), "HR 64 then HR 11 = 128", a, "stored after", [round((t - t0) / 1000, 2) for t in hits][:3], "restart flag 2000eb80:", w.r(w.at(0x2000EB80, REF)), e, flush=True)


def flags():
    """which settings wait: each one written with its own value, then the two words of pending records"""
    w = V.World(NEW)
    s = w.snap()
    now, late = 0x2000EA98, w.at(0x2000EA30, REF)
    out = {}
    for r in list(range(0, 400)) + list(range(1000, 1025)):
        w.back(s)
        w.w(now, 0, 2)
        w.w(late, 0, 2)
        if w.write(r, w.hr(r)):
            out.setdefault((w.r(now, 2), w.r(late, 2)), []).append(r)
    for k, v in out.items():
        print("saved at once %04x, later %04x:" % k, v, flush=True)


def pack():
    """battery pack frames, one after the other, through the pack routine alone: IR 5000-5029, with the serial number in frames 5 and 6"""
    for p in (REF, NEW):
        w = V.World(p)
        fn, ring, tail = w.at(0x080344DC, REF), w.at(0x200060B4, REF) + 0xFA0, w.at(0x2000EA82, REF)
        text = b"ABCDEFGHIJKLMNOP"
        for _ in range(3):
            for n in (1, 2, 0):
                for k in range(7):
                    data = text[:8] if k == 5 else text[8:] if k == 6 else bytes(16 * k + j for j in range(8))
                    w.w(tail, 0)
                    w.uc.mem_write(ring, struct.pack("<IIBBB", 0x400 | k << 5 | n, 0, 0, 0, 8) + data + b"\0")
                    w.call(fn)
        for q in (0, 1):
            v = w.ir(*range(5000 + 30 * q, 5030 + 30 * q))
            print(w.tag(), "slot", q, "words 0-18:", " ".join("%04x" % x for x in v[:19]), "| 19-26:", b"".join(struct.pack("<H", x) for x in v[19:27]), flush=True)


def accouple():
    """IR 77 bit 1: DSP record 4, bytes 28-29, through the frame parser, then the routine that sets the bit, both alone"""
    for p in (REF, NEW):
        w = V.World(p)
        s = w.snap()
        for on in (0, 1):
            for flag in (0, 0x20):
                o = []
                for power in (1340, 1360, 20000):
                    w.back(s)
                    if on:
                        assert w.write(179, w.hr(179) | 1 << 11)
                    f = bytearray(100)
                    f[0], f[28:30] = 4, flag.to_bytes(2, "big")
                    w.uc.mem_write(w.at(BUF, REF), bytes(f))
                    w.call(w.at(PARSE, REF), 0, 0, 0, 0)
                    for a, x in ((0x2000E8B0, power), (0x2000E81C, 0), (0x2000E85C, 0)):
                        w.w(w.at(a, REF), x, 4)
                    w.call(w.at(0x0806A87C, REF))
                    o.append((power / 10, w.ir(77) >> 1 & 1))
                print(w.tag(), "HR 179 b11 = %d, word 28-29 = %#x: (W, IR 77 b1)" % (on, flag), o, flush=True)


def fans():
    """App 0x08: which input register each word of the fan block (2000e520) and of the debug block (2000e548) shows, one byte at a time"""
    w = V.World(NEW)
    regs = list(range(0, 260))
    for base, size in ((0x2000E520, 0x28), (0x2000E548, 0x24), (0x2000EA2C, 2)):
        for i in range(size):
            keep = bytes(w.uc.mem_read(base + i, 1))
            seen = []
            for x in (0, 0xFF):
                w.uc.mem_write(base + i, bytes([x]))
                seen.append(w.ir(*regs))
            w.uc.mem_write(base + i, keep)
            print("%08x+%02x:" % (base, i), " ".join("IR %d %04x>%04x" % (r, a, b) for r, a, b in zip(regs, *seen) if a != b) or "-", flush=True)


def date():
    w = V.World(NEW)
    print(w.tag(), "defaults: HR 12-14", ["%04x" % x for x in w.hr(12, 13, 14)], "HR 264-266", ["%04x" % x for x in w.hr(264, 265, 266)], "writes:", [w.write(264, v) for v in (0, 1, 0x1A07)])
    print("   set the clock:", [w.write(r, v) for r, v in ((12, 0x0B1A), (13, 0x0C12), (14, 0x0D1E))], ["%04x" % x for x in w.hr(12, 13, 14)])
    w.run(3000)
    print("   after 3 s", ["%04x" % x for x in w.hr(264, 265, 266)])
    c = w.at(0x2000D670, REF)
    for i in range(6):
        w.w(c + 0xB9 + i, 0xFF)
    w.call(w.at(CHECK, REF))
    print("   erased (FF), then the settings check: HR 264-266", ["%04x" % x for x in w.hr(264, 265, 266)], "clock", ["%04x" % x for x in w.hr(12, 13, 14)])


def clip():
    for p in (REF, NEW):
        w = V.World(p)
        s = w.snap()
        for r, vals in ((116, (0, 1, 32767, 32768, 65535)), (252, (49, 50, 5000, 5001, 65535)), (223, (1130, 1131, 1180, 1181)), (222, (750, 1080, 1081, 1130, 1131)), (180, (0, 1, 40, 126, 127, 65535)), (137, (0, 1, 100, 612, 613, 5000, 65535)), (242, (0, 70, 100, 101)), (200, (0, 1))):
            o = []
            for v in vals:
                w.back(s)
                o.append((v, w.write(r, v), w.hr(r)))
            w.back(s)
            print(w.tag(), "HR", r, "=", w.hr(r), "| write, accepted, reads:", o, flush=True)


def upgrade():
    a, b = V.World(REF), V.World(NEW)
    for lbl, sets in (("defaults of 07", ()), ("HR 223 = 1000, HR 242 = 50, HR 252 = 9000, HR 116 = 40000", ((223, 1000), (242, 50), (252, 9000), (116, 40000)))):
        for r, v in sets:
            a.write(r, v)
        ca, cb = a.at(CFG, REF), b.at(CFG, REF)
        n = 0x300                                       # both settings blocks, the same layout on both
        b.uc.mem_write(cb, bytes(a.uc.mem_read(ca, n)))
        b.call(b.at(CHECK, REF))
        d = {r: (x, y) for r in list(range(0, 400)) + list(range(1000, 1025)) for x, y in ((a.hr(r), b.hr(r)),) if x != y}
        print("08 started on", lbl, "| settings that then read differently:", d, flush=True)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
