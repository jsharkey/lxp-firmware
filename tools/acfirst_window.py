#!/usr/bin/env python3
"""AC First window -> IR 126 bit 8, black-box over Modbus (12000XP and 6000XP).

Boots the factory App afresh for each case, writes one AC First window (HR 152-157)
and the clock (HR 13/14) over the wire, lets the App run, and reads IR 126 back. It checks:

  * all three windows, both edges (start included, end excluded) and midnight wrap;
  * that no window means the bit stays clear;
  * that IR 126 bit 8 is the only bit of IR 0-255 that follows the window: the
    bank is read with the clock inside and outside it, twice each, and only bits
    that agree within a side and differ between sides count.

Usage: python3 tools/acfirst_window.py 6000xp|6000xp-15|12000xp
Needs the factory image in reference/ (reference/README.md) and `pip install
unicorn`. Read-only; touches no hardware. The isolated-evaluator version, with
more vectors, is tests/test_timewindow.py.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tests')]
from arm_sim import ArmSim                 # noqa: E402
from arm_sim_modbus import ModbusDsp       # noqa: E402

IMAGES = {'6000xp': 'ccaa-xx12xx_comm_250806.bin', '6000xp-15': 'ccaa-xx15xx_260519.bin',
          '12000xp': 'ceaa-07xx_vE_260214.bin'}


def hm(h, m):
    return m << 8 | h


class Unit:
    """One freshly booted App with its AC First windows written."""
    def __init__(self, image, regs):
        self.sim = ArmSim(os.path.join(ROOT, 'reference', image))
        self.mb = ModbusDsp(self.sim)
        for i, v in enumerate(regs):
            if v:                           # the windows boot at 00:00-00:00
                self.mb.write_single(152 + i, v)
        got = self.read(152, 6, holding=True)
        assert got == list(regs), 'HR 152-157 read back %r, wrote %r' % (got, regs)

    def read(self, start, count, holding=False):
        for _ in range(5):                  # tolerate a missed reply
            got = (self.mb.read_holding if holding else self.mb.read_input)(start, count)
            if got:
                return list(got)
        raise RuntimeError('no reply reading register %d' % start)

    def clock(self, h, m):
        self.mb.write_single(13, h << 8 | 1)    # day 1, hour
        self.mb.write_single(14, m)             # minute, second 0
        for _ in range(6):
            self.sim.run(300_000)


def sweep(image, label, regs, points):
    """(ok, line) for each (hour, minute, expected) clock point."""
    u, out = Unit(image, regs), []
    for h, m, want in points:
        u.clock(h, m)
        v = u.read(126, 1)[0]
        out.append((bool(v & 0x100) == want, '%-16s %02d:%02d  IR 126 = 0x%04x  bit 8 %s' %
                    (label, h, m, v, 'set' if v & 0x100 else 'clear')))
    return out


def scan(image):
    """Which bits of IR 0-255 follow a 06:00-08:00 window."""
    u, banks = Unit(image, [hm(6, 0), hm(8, 0), 0, 0, 0, 0]), []
    for h in (7, 9, 7, 9):
        u.clock(h, 0)
        banks.append(sum((u.read(s, 64) for s in range(0, 256, 64)), []))
    follow = [(r, b) for r in range(256) for b in range(16)
              if [w[r] >> b & 1 for w in banks] in ([1, 0, 1, 0], [0, 1, 0, 1])]
    return [(follow == [(126, 8)], 'bits of IR 0-255 that follow the window: ' +
             ', '.join('IR %d bit %d' % f for f in follow))]


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in IMAGES:
        sys.exit('usage: acfirst_window.py ' + '|'.join(IMAGES))
    image = IMAGES[sys.argv[1]]
    day = [(5, 59, False), (6, 0, True), (7, 59, True), (8, 0, False)]
    cases = [('no window', [0] * 6, [(0, 0, False), (7, 0, False)])]
    for p in range(3):
        regs = [0] * 6
        regs[2 * p:2 * p + 2] = hm(6, 0), hm(8, 0)
        cases.append(('P%d 06:00-08:00' % (p + 1), regs, day))
    cases.append(('P1 23:00-01:00', [hm(23, 0), hm(1, 0), 0, 0, 0, 0],
                  [(22, 59, False), (23, 0, True), (0, 30, True), (1, 0, False)]))
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        jobs = [pool.submit(sweep, image, *c) for c in cases] + [pool.submit(scan, image)]
        res = sum((j.result() for j in jobs), [])
    for ok, line in res:
        print(('ok   ' if ok else 'FAIL ') + line)
    bad = sum(not ok for ok, _ in res)
    print('%d FAILED' % bad if bad else 'all %d checks passed' % len(res))
    sys.exit(bool(bad))


if __name__ == '__main__':
    main()
