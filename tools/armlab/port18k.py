#!/usr/bin/env python3
"""18kPV: what picks SOC or voltage for AC couple (HR 220-223) and Smart load (HR 213-216), what an end SOC of 255 does, and where the
battery readings come from with a lead-acid battery or none (IR 4, 5, 97).

    . env.sh; python3 port18k.py            # App 0x1B only; needs REGVER_DIR and lxp-firmware's reference/ images

Settings go in through the App's own Modbus write; the readings are put in RAM and the App's own routine is called alone.
Control that must work: with HR 179 bit 11 (or 13) on, the flag follows the reading that is picked. Control that must fail: with the enable bit
off nothing goes on, and the reading that isn't picked changes nothing."""
import os, struct, sys
FW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, FW + "/tools")
import settings18k as S1

FLAGS, SEL, STATE, SOC, VINV = 0x200098DC, 0x200098D4, 0x20009AFF, 0x20009B04, 0x200099DE
PV = (0x20009860, 0x20009864, 0x20009868)
ACC, SMART = 0x08010A08, 0x08010C24


def edges(a, base, fn, bit, by, rng, other, start):
    """the values of `by` where the flag turns, going through rng"""
    a.s.restore(base)
    a.b(FLAGS, start << bit)
    a.b(SOC, other), a.h(VINV, other * 10)
    out, last = [], None
    for x in rng:
        (a.b if by == SOC else a.h)(by, x)
        a.h(0x200099A0, 0)                       # smart load's 15000-pass wait after an off
        a.run(fn)
        on = a.b(FLAGS) >> bit & 1
        if on != last:
            out.append("%s from %d" % ("on" if on else "off", x))
            last = on
    return ", ".join(out)


def ports():
    a = S1.Arm()
    b179 = a.hr(179) & ~(1 << 8 | 1 << 10 | 1 << 11 | 1 << 13 | 1 << 15)
    cap = [(213, 540), (214, 480), (215, 90), (216, 60), (217, 0)]
    for name, fn, bit, en, regs in (("AC couple 50 / 90 %, 50.0 / 56.0 V", ACC, 7, 11, [(220, 50), (221, 90), (222, 500), (223, 560)]),
                                    ("AC couple as delivered (100 / 255 %, 59.5 / 80.0 V)", ACC, 7, 11, []),
                                    ("Smart load 90 / 60 %, 54.0 / 48.0 V", SMART, 5, 13, cap)):
        print(name)
        for on in (1, 0):
            for b10 in (0, 1):
                a.load([(179, b179 | on << en | b10 << 10)] + regs)
                a.b(SEL, a.b(SEL) & 0x5F)
                a.b(STATE, 4)
                for p in PV:
                    a.s.uc.mem_write(p, struct.pack("<I", 0))
                base = a.s.snapshot()
                up = fn == ACC
                for by, rng, oth in ((SOC, range(0, 101), 52), (VINV, range(400, 621), 70)):
                    print("  enable %d, HR 179 b10 = %d, %s up: %-28s down: %s" % (on, b10, "SOC " if by == SOC else "volt",
                          edges(a, base, fn, bit, by, rng, oth, 0), edges(a, base, fn, bit, by, reversed(rng), oth, 0)))
    print("AC couple with generator boost (HR 179 b8) on: ", end="")
    a.load([(179, b179 | 1 << 11 | 1 << 8)])
    a.b(SEL, a.b(SEL) & 0x5F); base = a.s.snapshot()
    print(edges(a, base, ACC, 7, SOC, range(0, 101), 52, 0))


def battery():
    """IR 4, 5, 97 and 107 through the App's own reply builder, for each battery type (HR 0 bits 8-9, brand in bits 10-14). The battery's
    messages are left in RAM as 51.2 V, 77 %, SOH 99 %, 280 Ah; the inverter measures 53.1 V; HR 204 (lead-acid capacity) = 300 Ah."""
    a = S1.Arm()
    s, BMS, OUT = a.s, 0x200076E8, 0x20003000
    a.load([(0, 0x1C0), (204, 300)])
    a.w.snap = s.snapshot(); a.s0 = a.w.snap
    for bms in (1, 0):
        for name, t in (("none", 0), ("lead-acid", 0x100), ("lithium, brand 2", 0x200 | 2 << 10), ("lithium, brand 30", 0x200 | 30 << 10)):
            a.load([(0, 0xC0 | t)])
            s.uc.mem_write(BMS + 0x52, struct.pack("<H", 51200 * bms)); a.b(BMS + 0xE3, 77 * bms); a.b(BMS + 0xE4, 99 * bms)
            s.uc.mem_write(BMS + 0xC8, struct.pack("<I", 28000 * bms))
            a.b(0x20009B04, 0), a.h(0x20009990, 0), a.b(0x20009AF7, 0), a.b(STATE, 4), a.h(VINV, 531)
            s.call(0x0800D974, (531,))
            s.call(0x08033D4C, ())
            lcd = struct.unpack("<I", s.uc.mem_read(0x200098E4, 4))[0]
            s.call(0x0803C170, (0, OUT, 0))
            ir = struct.unpack("<127H", s.uc.mem_read(OUT, 254))
            print("  battery data %d  %-18s IR 4 = %d  IR 5 = SOC %d SOH %d  IR 97 = %d  IR 107 = %d  LCD capacity %d" % (
                bms, name, ir[4], ir[5] & 255, ir[5] >> 8, ir[97], ir[107], lcd))
    a.load([(0, 0x1C0)])
    out = []
    for v in (390, 396, 410, 430, 450, 480, 500, 520, 540, 556, 570):
        a.b(0x20009B04, 0), a.h(0x20009990, 0), a.b(0x20009AF7, 0), a.b(STATE, 4), a.h(VINV, v)
        s.call(0x0800D974, (v,))
        out.append("%.1f V %d %%" % (v / 10, a.b(0x20009B04)))
    print("  lead-acid SOC at rest, first value: " + ", ".join(out))


if __name__ == "__main__":
    ports()
    print("Battery readings by type")
    battery()
