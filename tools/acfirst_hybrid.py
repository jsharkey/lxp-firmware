#!/usr/bin/env python3
"""12000XP / 6000XP: can hybrid mode (HR 110 bit 10) be on together with grid selector 1 or 5, and what
do the AC First / HR 75 settings look like in the frame the ARM sends the DSP?

Every setting goes in through the factory's own Modbus write handler (tools/hr_write_order.py). Clock, SOC
and "BMS online" are seeded in RAM. Then the factory's AC First evaluator and frame builder run, and the
complete block-0 frame is printed as hex. tools/ghidra/EmuAcFirst.java feeds those frames to the DSP image.

Usage: python3 tools/acfirst_hybrid.py 12k|6k > frames.txt
Evidence for docs/wiring/ARM-UART5-dongle/HR064_089-charge-discharge-schedule.md.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hr_write_order import Model
from acfirst_stop import M as ADDR


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("12k", "6k"):
        sys.exit(__doc__)
    c = ADDR["12000xp" if sys.argv[1] == "12k" else "6000xp"]
    m = Model(sys.argv[1])
    uc = m.sim.uc
    rd = lambda a, n: int.from_bytes(uc.mem_read(a, n), "little")
    wr = lambda a, v, n: uc.mem_write(a, int(v).to_bytes(n, "little"))
    get = lambda r: m.read_all()[r]

    def put(reg, val):
        e = m.write(reg, val, keep=True)[0]
        return "ok" if e is None else "refused(%s)" % e

    def selector(s):
        return put(0, get(0) & ~0x1f | s)

    def hybrid():
        return put(110, get(110) | 0x400)

    def frame(soc):
        """AC First 06:00-08:00, clock 07:00, SOC mode, HR 75 = 80."""
        log = [put(152, 6), put(153, 8), put(75, 80)]
        assert log == ["ok"] * 3, log
        wr(c["set"] + 0x33, 0x16, 2)
        wr(c["clock"] + 1, 0, 1); wr(c["clock"] + 2, 7, 1)
        if c["hold"]:
            wr(c["hold"], 0, 2)
        wr(c["bms"], soc, 1); wr(c["bms"] + 0x13, rd(c["bms"] + 0x13, 1) | 1, 1)
        for _ in range(3):
            m.sim.call(c["eval"], ())
        for _ in range(64):                                   # the builder rotates through the blocks
            uc.mem_write(0x2000e000, bytes(0x100))
            m.sim.call(c["build"], (0x2000e000,))
            f = bytes(uc.mem_read(0x2000e000, 0x38))
            if f[0x14] == 0 and f[0] == 0x41:
                return f.hex()
        raise SystemExit("no block-0 frame")

    cases = [("sel%d,hybrid-on" % s, (lambda s=s: (selector(s), hybrid()))) for s in (0, 1, 2, 5, 8)]
    cases += [("sel2,hybrid-on,then-sel%d" % s, (lambda s=s: (selector(2), hybrid(), selector(s)))) for s in (1, 5)]
    cases += [("sel2,hybrid-left-off", lambda: (selector(2),))]
    for name, act in cases:
        m.reset()
        res = act()
        a, b = get(0) & 0x1f, get(110)
        snap = m.sim.snapshot()
        for soc in (79, 80):
            m.sim.restore(snap)
            print("%s;soc%d;writes=%s;selector=%d;HR110=0x%04x;hybrid=%d;%s"
                  % (name, soc, "/".join(res), a, b, b >> 10 & 1, frame(soc)), flush=True)


if __name__ == "__main__":
    main()
