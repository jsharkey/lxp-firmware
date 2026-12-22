#!/usr/bin/env python3
"""12000XP / 6000XP: what HR 75 and HR 201 (PV charge priority stop SOC / volt) do on the ARM.

Calls the factory AC First evaluator (12000XP sub_08035474, 6000XP sub_0801ad48) with one AC First
window (06:00-08:00), limits 80 % / 56.0 V and a chosen clock, SOC and battery voltage, then the
type-1 frame builder. Prints "window active", "keep charging" (the bit HR 75/201 clear) and the
frame header bytes that carry both to the DSP.

Needs reference/ceaa-07xx_vE_260214.bin and reference/ccaa-xx12xx_comm_250806.bin (tools/hex2bin.py).
Usage: python3 tools/acfirst_stop.py 12000xp|6000xp
Evidence for docs/wiring/ARM-UART5-dongle/HR064_089-charge-discharge-schedule.md.
"""
import os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tests")]
M = {
    "12000xp": dict(img="ceaa-07xx_vE_260214.bin", set=0x2000c85c, clock=0x2000d850, eval=0x08035474,
                    flags=(0x2000da3a, 2), bit=6, bms=0x2000d7b0, fresh=(0x2000da3c, 2), vbat=0x2000ce66,
                    limit=0x2000cdd4, hold=None, build=0x080273b4),
    "6000xp": dict(img="ccaa-xx12xx_comm_250806.bin", set=0x200063ac, clock=0x20007168, eval=0x0801ad48,
                   flags=(0x200071d4, 4), bit=16, bms=0x200070d0, fresh=(0x20007340, 1), vbat=0x20006a80,
                   limit=0x20006924, hold=0x20007412, build=0x08021768),
}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in M:
        sys.exit(__doc__)
    c = M[sys.argv[1]]
    os.environ["LXP_FACTORY_IMAGE"] = os.path.join(ROOT, "reference", c["img"])
    import reg_ram_trace
    sim = reg_ram_trace.boot()
    uc = sim.uc
    rd = lambda a, n: int.from_bytes(uc.mem_read(a, n), "little")
    wr = lambda a, v, n: uc.mem_write(a, int(v).to_bytes(n, "little"))
    s = c["set"]

    def run(hour, soc, volt, by_soc, soc_limit=80, b11=False, selector=2):
        snap = sim.snapshot()
        for off, v in ((0x64, 6), (0x66, 8), (0x68, 0), (0x6a, 0), (0x6c, 0), (0x6e, 0)):
            wr(s + off, v, 2)                                     # HR 152-157: P1 06:00-08:00
        wr(s + 0x0b, (rd(s + 0x0b, 1) & ~0x1f) | selector, 1)      # HR 0 bits 0-4, grid selector
        wr(s + 0x33, 0x16 if by_soc else 0x02, 2)                 # HR 120 bits 1-3 / 4-5
        wr(c["limit"], soc_limit << 16 | 560, 4)                  # HR 75 : HR 201
        wr(s + 0x13, (rd(s + 0x13, 4) & ~0xc00) | (0x800 if b11 else 0), 4)      # HR 21 bits 10-11
        wr(c["clock"] + 1, 0, 1); wr(c["clock"] + 2, hour, 1)
        if c["hold"]:
            wr(c["hold"], 0, 2)
        wr(c["bms"], soc, 1); wr(c["bms"] + 0x13, rd(c["bms"] + 0x13, 1) | 1, 1)  # SOC, BMS online
        a, b = c["fresh"]
        wr(a, rd(a, 2) | 1 << b, 2); wr(c["vbat"], volt * 10, 2)
        for _ in range(3):
            sim.call(c["eval"], ())
        f = rd(*c["flags"])
        sim.call(c["build"], (0x2000e000,))
        hdr = bytes(uc.mem_read(0x2000e009, 6)).hex(" ")
        sim.restore(snap)
        return f >> 4 & 1, f >> c["bit"] & 1, hdr

    print("limits 80 % / 56.0 V, AC First 06:00-08:00")
    print("by    hour soc volt  b11 limit | window keep | header 0x09-0x0e")
    for by_soc in (True, False):
        for hour in (5, 7):
            for soc, volt in ((79, 559), (80, 560)):
                print("%-5s %4d %3d %.1f  0   80    | %6d %4d | %s"
                      % (("SOC" if by_soc else "volt", hour, soc, volt / 10) + run(hour, soc, volt, by_soc)))
    print("SOC      5  79 55.9  1   80    | %6d %4d | %s" % run(5, 79, 559, True, b11=True))
    print("SOC      7  80 56.0  1   80    | %6d %4d | %s" % run(7, 80, 560, True, b11=True))
    print("SOC      7 100 56.0  0   101   | %6d %4d | %s" % run(7, 100, 560, True, soc_limit=101))
    for sel in (0, 1, 2, 5, 8):
        print("grid selector (HR 0 bits 0-4) %d, SOC, 7:00, 80 %%: window %d keep %d (header %s)"
              % ((sel,) + run(7, 80, 560, True, selector=sel)))


if __name__ == "__main__":
    main()
