#!/usr/bin/env python3
"""
Parallel-system probe for the 12000XP factory image (docs/52).

Boots the factory ARM image (ceaa-07xx) in the arm_sim emulator, configures it
over the USART3 Modbus port (`ModbusDsp`) as a standalone, master or slave unit,
and feeds the USART2 "tag 7" record that carries the parallel role / phase /
count / address bytes together with a 20-byte battery image. It then prints
what the dongle serves (IR 5, 81-84, 95-97, 113; HR 101/102/110/112/113/176/177)
and the RAM behind it, so you can see:

  * IR 113 packing per role (docs/wiring/ARM-UART5-dongle/IR113-ParallelInfo.md);
  * a battery-shared unit with no BMS of its own serving the relayed battery
    image (the master's) on IR 5 / 81-97;
  * the wider write limits HR 101/102/176/177 get once HR 112 marks the unit
    as paralleled.

Usage:
  python3 tools/parallel_probe.py roles      # battery-image / IR 113 cases
  python3 tools/parallel_probe.py limits     # HR 101/102/176/177 write limits
  python3 tools/parallel_probe.py writes     # dongle writes/reads while the role byte = slave
  python3 tools/parallel_probe.py sync TAG GATE   # settings-sync adopt: which HRs one DSP echo
                                                  # record changes (docs/52 §5), e.g. "sync 6 0x1c"
  python3 tools/parallel_probe.py overwrite [GATE] # slave dongle write, then the master's value
                                                  # arrives with adopt bit GATE (2 = group 1)
Read-only on the image; needs unicorn and reference/ceaa-07xx_vE_260214.bin.
"""
import os, sys, struct
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tests")]
from arm_sim import ArmSim                      # noqa: E402
from arm_sim_modbus import ModbusDsp            # noqa: E402
from arm_sim_usart2 import Usart2SafetyWire     # noqa: E402

BANK = 0x2000ce5c          # USART2 telemetry bank; +0xdc..+0xdf = role/phase/num/addr
BAT_WORK = 0x2000d7b0      # battery working block (served on IR 5, 81-84, 95, 97)
BAT_RELAY = 0x2000d7c4     # tag-7 battery image (same 20-byte layout)
PAR_TYPE = 0x2000d186      # 0x2000d0e4+0xa2: 0 none, 1 1-ph, 3/4/5 3-ph U/V/W


def tag7(role, phase, addr, num, soc=77, soh=96, flags=0, status=0x03,
         chg_v=567, w6=1111, chg_i=2222, dis_i=3333, vbat=4444, cap=280):
    """USART2 tag-7 record (frame offsets, big-endian) as sub_08025ab8 parses it."""
    return {0x14: (7, 1), 0x15: (soc, 1), 0x16: (flags, 1), 0x17: (status, 1),
            0x18: (chg_v, 2), 0x1a: (w6, 2), 0x1c: (chg_i, 2), 0x1e: (dis_i, 2),
            0x20: (vbat, 2), 0x22: (role, 1), 0x23: ((addr << 3) | phase, 1),
            0x24: (num, 1), 0x25: (cap, 2), 0x27: (soh, 1)}


def boot():
    sim = ArmSim.factory(os.path.join(ROOT, "reference", "ceaa-07xx_vE_260214.bin"),
                         os.path.join(ROOT, "reference", "symbols.csv"))
    mb = ModbusDsp(sim)
    return sim, mb


def roles():
    cases = [  # label, HR112, role byte, battery type (HR 0 b8-9), battery shared
        ("standalone, lithium", 0, 0, 2, None),
        ("master, lithium, shared", 1, 1, 2, None),
        ("slave, lithium, shared", 1, 2, 2, None),
        ("slave, lithium, NOT shared", 1, 2, 2, False),
        ("master, lead-acid, shared", 1, 1, 1, None),
        ("slave, lead-acid, shared", 1, 2, 1, None),
    ]
    for label, hr112, role, bt, shared in cases:
        sim, mb = boot()
        wire = Usart2SafetyWire(sim, boot=False)
        hr0 = mb.read_holding(0)[0]
        mb.write_single(0, (hr0 & ~0x300) | (bt << 8))
        mb.write_single(112, hr112)          # 1 also sets HR 110 bit 3 (shared)
        if shared is False:
            mb.write_single(110, mb.read_holding(110)[0] & ~8)
        for _ in range(6):
            wire.feed_frame(tag7(role, 2, 5, 3))
        ir = {r: mb.read_input(r)[0] for r in (5, 81, 82, 83, 84, 95, 97, 113)}
        print("%-28s IR %s" % (label, ir))
        print("%-28s bank+dc..df %s  par_type %d  work %s  relay %s" % (
            "", sim.rbytes(BANK + 0xdc, 4).hex(), sim.rbytes(PAR_TYPE, 1)[0],
            sim.rbytes(BAT_WORK, 20).hex(), sim.rbytes(BAT_RELAY, 20).hex()), flush=True)


def limits():
    for hr112, shared in ((0, None), (1, True), (1, False)):
        sim, mb = boot()
        mb.write_single(112, hr112)
        if shared is False:
            mb.write_single(110, mb.read_holding(110)[0] & ~8)
        lim = struct.unpack("<9H", sim.rbytes(0x2000d0f0, 18))
        got = {}
        for reg, val in ((101, 1000), (102, 3520), (102, 3521), (176, 5000), (177, 40000)):
            mb.write_single(reg, val)
            got["HR%d=%d" % (reg, val)] = mb.read_holding(reg)[0]
        print("HR112=%d shared=%s  limit block d0f0..d100 %s" % (
            hr112, shared, [hex(x) for x in lim]))
        print("   write -> read-back %s" % got, flush=True)


def writes():
    """HR writes and IR reads on a unit that already holds the slave role byte."""
    sim, mb = boot()
    wire = Usart2SafetyWire(sim, boot=False)
    mb.write_single(112, 1)
    for _ in range(4):
        wire.feed_frame(tag7(2, 2, 5, 3))
    res = {}
    for reg, val in ((21, mb.read_holding(21)[0] ^ 0x0002), (64, 55), (66, 44),
                     (101, 800), (102, 900), (105, 15), (176, 1234), (177, 20000)):
        mb.write_single(reg, val)
        res[reg] = (val, mb.read_holding(reg)[0])
    print("role byte %s  writes (value, read-back) %s" % (
        sim.rbytes(BANK + 0xdc, 1).hex(), res))
    print("reads %s" % {r: mb.read_input(r)[0] for r in (4, 5, 113)}, flush=True)


SYNC_ON = {0x14: (0, 1), 0x1e: (3, 1)}   # tag 0 with BANK+8 = 3 (the DSP's constant)
MIRROR = 0x2000d34c        # ARM mirror of the last-pushed value of each sync group
CHANGED = 0x2000d8dc       # ARM "changed locally" mask -> block 0 @0x25 / block 9
ADOPT = 0x2000d8d4         # adopt-pending mask, filled by tag 4 (low) / tag 15 (high)


def _hrs(mb):
    out = {}
    for start in range(0, 280, 40):
        vals = mb.read_holding(start, 40) or [None] * 40
        out.update({start + i: v for i, v in enumerate(vals)})
    return out


def _rand_record(tag, n, seed=1):
    import random
    r = random.Random(seed * 1000 + tag)
    return {off: (r.randrange(1, 255), 1) for off in range(0x15, 0x15 + n)}


def sync(tag=4, gate=0x2):
    """Feed one DSP echo record with arbitrary values and adopt bits `gate`
    (bit N = sync group N, as the DSP sets them); print the HRs that change."""
    sim, mb = boot()
    wire = Usart2SafetyWire(sim, boot=False)
    mb.write_single(112, 1)
    for _ in range(9):             # let the config push fill the mirror
        wire.feed_frame(SYNC_ON)
    before = _hrs(mb)
    rec = {0x14: (4, 1), 0x15: ((gate >> 8) & 0xff, 1), 0x16: (gate & 0xff, 1)}
    if tag == 4:
        rec.update({k: v for k, v in _rand_record(4, 0x1a).items() if k > 0x16})
    wire.feed_frame(rec)
    if gate >> 16:
        wire.feed_frame({0x14: (15, 1), 0x15: (gate >> 24, 1), 0x16: ((gate >> 16) & 0xff, 1)})
    if tag != 4:
        rec = {0x14: (tag, 1)}
        rec.update(_rand_record(tag, 0x28))
        wire.feed_frame(rec)
    after = _hrs(mb)
    print("tag %d adopt bits %#x: changed %s" % (tag, gate, {
        k: (before[k], after[k]) for k in before if before[k] != after[k]}), flush=True)


def overwrite(gate=0x2, reg=91, new=60):
    """Slave: dongle write HR 91 (sync group 1), then the DSP delivers the
    master's (old) group-1 value with adopt bits `gate`."""
    sim, mb = boot()
    wire = Usart2SafetyWire(sim, boot=False)
    mb.write_single(112, 1)
    for _ in range(9):
        wire.feed_frame(tag7(2, 2, 5, 3))
        wire.feed_frame(SYNC_ON)
    mirror = lambda: struct.unpack("<3H", sim.rbytes(MIRROR, 6))
    old = mirror()
    print("HR%d %s  mirror %s" % (reg, mb.read_holding(reg), [hex(x) for x in old]))
    print("dongle write HR%d=%d -> %s, read %s" % (reg, new, mb.write_single(reg, new),
                                                 mb.read_holding(reg)))
    wire.feed_frame(SYNC_ON)       # next config push
    print("after push: changed-locally %s  mirror %s" % (
        sim.rbytes(CHANGED, 4).hex(), [hex(x) for x in mirror()]))
    a, b, c = old
    wire.feed_frame({0x14: (4, 1), 0x15: (gate >> 8, 1), 0x16: (gate & 0xff, 1),
                     0x17: (a, 2), 0x19: (b, 2), 0x2b: (c, 2)})
    print("master's value, adopt bits %#x: HR%d %s  mirror %s" % (
        gate, reg, mb.read_holding(reg), [hex(x) for x in mirror()]), flush=True)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "roles"
    args = [int(a, 0) for a in sys.argv[2:]]
    {"roles": roles, "limits": limits, "writes": writes,
     "sync": sync, "overwrite": overwrite}[mode](*args)
