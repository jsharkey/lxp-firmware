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


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "roles"
    {"roles": roles, "limits": limits, "writes": writes}[mode]()
