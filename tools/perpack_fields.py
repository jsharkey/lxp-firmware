#!/usr/bin/env python3
"""
Per-pack battery bank (IR 5000-5126) from the sender's side: what an EG4 battery puts in each word.

  1. runs the battery's own CAN 0x4xx builder with known readings in its register getters, for a master
     pack, in two EG4 images (IN280-Z03T13, the model in the docs/34 capture, and LL100-Z02T19), and
     checks that both build the same frames (their protection and alarm bits differ, see 4);
  2. feeds the frames it builds to an inverter image's own per-pack parser;
  3. reads the bank back through that image's own Modbus handler and prints register by register;
  4. flips each protection / alarm source bit and shows which bit of IR 5000 / 5001 follows;
  5. calls the inverter's CAN sender that asks for these frames, and checks that it builds id 0x405.

  python3 tools/perpack_fields.py [12000xp|6000xp|18kpv|xr60 ...]     (default: all)

Images: $LXP_FACTORY_DIR (default ../lxp-factory). Findings: docs/60, topics/battery-packs.md.
Not shown: a real battery on a real bus. The battery's readings are stubs, so units come from comparing
the scaling with its 0x351 / 0x355 / 0x356 builders, which read the same registers.
"""
import os
import struct
import sys
from unicorn import (Uc, UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_MCLASS, UC_MODE_THUMB)
from unicorn.arm_const import (UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2,
                               UC_ARM_REG_R3, UC_ARM_REG_SP)
import perpack_probe as pp

# per image: getter, slave-pack count, charge / discharge blocked, max+min temperature, max+min cell, sensor
# index, cell index, version string, balance word
BATTERY = {
    "LL100-Z02T19": (0x0802CD14, 0x08028F68, 0x08028CE4, 0x08028D30, 0x0802CC6C, 0x0802CCCC, 0x08029134,
                     0x0802918C, 0x0802CD48, 0x08028F98),
    "IN280-Z03T13": (0x0802D2A0, 0x0802904C, 0x08028D80, 0x08028DCC, 0x0802D1F8, 0x0802D258, 0x08029270,
                     0x080292C8, 0x0802D2D4, 0x0802907C),
}
BASE, BUF, END = 0x08020000, 0x30000000, 0x30008000
BUILDER = 0x08027D34                               # same place in both
TX_PTR, CELLS = 0x1FFF80F4, 0x1FFF8100
# the battery's own register numbers, as its getter takes them
VOLT, CURR, CHG_A, SOH, SOC, WARN, PROT, CYCLES, CAP, DIS_A = 0, 1, 0x16, 0x17, 0x18, 0x1A, 0x1B, 0x1E, 0x25, 0x27
READINGS = {VOLT: 5312, CURR: -1234, CHG_A: 77, SOH: 98, SOC: 64, CYCLES: 321, CAP: 1000, DIS_A: 150,
            PROT: 1 << 0, WARN: 1 << 5}


def battery_frames(regs, no_charge=0, no_discharge=0, image="LL100-Z02T19"):
    """{subtype: 8 data bytes} from the battery's own builder, one pack."""
    u = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
    u.mem_map(BASE, 0x40000)
    u.mem_write(BASE, open(os.path.join(pp.FACTORY, "battery-firmware", "BATT_%s.bin" % image), "rb").read())
    u.mem_map(0x1FFF0000, 0x20000)
    u.mem_map(0x20010000, 0x20000)
    u.mem_map(BUF, 0x10000)
    u.mem_write(TX_PTR, struct.pack("<I", BUF))
    u.mem_write(CELLS, struct.pack("<H", 16))

    def w16(p, v):
        u.mem_write(p, struct.pack("<H", v & 0xFFFF))

    def temps(r):                                   # max 35 C, min 21 C
        u.mem_write(r[0], b"\x23")
        u.mem_write(r[1], b"\x15")

    def cells(r):
        w16(r[0], 3444)
        w16(r[1], 3222)

    fns = (lambda r: w16(r[1], regs.get(r[0], 0)), lambda r: 0, lambda r: no_charge, lambda r: no_discharge,
           temps, cells, lambda r: {35: 2, 21: 0}[r[0]], lambda r: {3444: 6, 3222: 10}[r[0]],
           lambda r: u.mem_write(r[0], b"Z02T19\0"), lambda r: 0)
    stubs = dict(zip(BATTERY[image], fns))

    def hook(uc, a, _size, _):
        if a in stubs:
            v = stubs[a]([uc.reg_read(x) for x in (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)])
            uc.reg_write(UC_ARM_REG_R0, v or 0)
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR) | 1)
    u.hook_add(UC_HOOK_CODE, hook)
    u.reg_write(UC_ARM_REG_SP, 0x2002FF00)
    u.reg_write(UC_ARM_REG_LR, END | 1)
    u.emu_start(BUILDER | 1, END, count=2_000_000)
    out = {}
    for sub in range(7):
        slot = bytes(u.mem_read(BUF + 0x200 * sub, 16))
        assert struct.unpack_from("<I", slot)[0] == 0x400 | sub << 5, "frame id"
        out[sub] = slot[8:]
    return out


def bank(model, frames):
    """IR 5000-5029 after the inverter's own parser has seen the frames."""
    path = os.path.join(pp.FACTORY, pp.IMAGES[model] or "")
    make = {"18kpv": pp.KPV, "xr60": pp.XR60}.get(model, pp.XP)
    # two packs: with one, the 18kPV and XR 60 images kept serving 0
    m = make(model, path, 2, data=lambda pack, sub: frames[sub], subs=range(7))
    return m, m.read(5000, 30, std=False)


def polls(model, m):
    """Call the image's keep-alive sender and see whether it reaches its 'id = 0x405' instruction."""
    fn, at = {"12000xp": (0x080235E4, 0x08023618), "6000xp": (0x0803A5BC, 0x0803A5F0),
              "18kpv": (0x0802E36C, 0x0802E370), "xr60": (0x080342D4, 0x080342D8)}[model]
    hit = []
    m.sim.uc.hook_add(UC_HOOK_CODE, lambda uc, a, n, _: hit.append(a), begin=at, end=at + 1)
    try:
        m.sim.call(fn, ())
    except Exception:                               # noqa: BLE001 - the CAN driver isn't modelled here
        pass
    return bool(hit)


NAMES = [("protection", 0), ("alarm", 1), ("lo pack count, hi permits", 2), ("capacity, Ah", 3),
         ("charge voltage limit", 4), ("charge current limit", 5), ("discharge current limit", 6),
         ("discharge cut-off voltage", 7), ("voltage", 8), ("current", 9), ("lo SOC, hi SOH", 10), ("cycles", 11),
         ("max temperature", 12), ("min temperature", 13), ("max cell, mV", 14), ("min cell, mV", 15),
         ("sensor no. of max lo, min hi", 16), ("cell no. of max lo, min hi", 17), ("version", 18)]


def main():
    frames = battery_frames(READINGS)
    calm = {**READINGS, PROT: 0, WARN: 0}
    same = battery_frames(calm, image="IN280-Z03T13") == battery_frames(calm)
    print("IN280-Z03T13 and LL100-Z02T19 build the same frames with no alarms:", same)
    print("battery frames:", {hex(0x400 | s << 5): d.hex(" ") for s, d in frames.items()})
    for what, kw in (("charging not allowed", {"no_charge": 1}), ("discharging not allowed", {"no_discharge": 1})):
        print("  %s: 0x400 byte 7 = 0x%02x" % (what, battery_frames(READINGS, **kw)[0][7]))
    for image in BATTERY:
        for name, reg, off in (("protection", PROT, 0), ("alarm", WARN, 2)):
            got = {}
            for bit in range(16):
                f = battery_frames({**calm, reg: 1 << bit}, image=image)[0]
                v = struct.unpack_from("<H", f, off)[0]
                for i in range(16):
                    if v >> i & 1:
                        got.setdefault(i, []).append(bit)
            print("  %s: IR %d %s bit <- battery's own bits: %s" %
                  (image, 5000 + off // 2, name, dict(sorted(got.items()))))
    ok = same
    for model in sys.argv[1:] or ["12000xp", "6000xp", "18kpv", "xr60"]:
        m, r = bank(model, frames)
        want = [struct.unpack_from("<H", frames[s], o)[0] for s, o in
                [(0, 0), (0, 2)] + [(s, o) for s in (1, 2, 3) for o in (0, 2, 4, 6)] + [(4, 0), (4, 2), (4, 4)]]
        want[2:2] = [frames[0][4] | frames[0][7] << 8, struct.unpack_from("<H", frames[0], 5)[0]]
        good = list(r[:19]) == want
        ok &= good
        print("%s: IR 5000-5018 %s the battery's words" % (model, "equal" if good else "DIFFER from"))
        if not good:
            print("   want", want, "\n   got ", list(r[:19]))
        text = struct.pack("<8H", *r[19:27])
        print("  id %r, pack number %d" % (text[:15].rstrip(b"\0").decode("latin1"), text[15]))
        if good:
            print("  " + ", ".join("%s = %s" % (n, r[i]) for n, i in NAMES))
        print("  sender builds id 0x405:", polls(model, m))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
