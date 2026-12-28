#!/usr/bin/env python3
"""
The 18kPV family's automatic fan speed against temperature, on any App version (read-only RE tool).
See docs/68-ocp-trip-counter.md, "The fan logic changed in the same build".

    python3 tools/fan18k.py IMAGE.hex SERIALIZER FAN [IMAGE.hex SERIALIZER FAN ...]

Runs the image's own fan routine in Unicorn with zeroed RAM, state 4 and no load, one temperature at a time. The
addresses of the inputs, the fan speed (IR 185 low byte) and the two IR 67 words come from the image's own register code.
It prints the speed for each sensor, and whether the routine ever reads the OCP count or a word that feeds IR 67.
The images are proprietary and stay in lxp-factory. Serializer and fan routine:
  1Bxx 0x0803c170 0x080136f8   21xx (eu0308) 0x08048498 0x0805c994   23xx 0x08062174 0x0801c27c
  25xx 0x08063d90 0x0801ca90   26xx 0x0805bef0 0x0801ccc4            27xx 0x0805c61c 0x0801cce8
  2Axx 0x0806d170 0x080642a4
"""
import sys
import tempfile

from unicorn import UC_HOOK_MEM_READ
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_SP

from ir67_18k import RET, STACK, Image
from ocp_trip import hex_bytes

SENSORS, PASSES = (64, 65, 66, 108), 3000     # the speed ramps, so run it until it settles
TEMPS = (540, 640, 649, 650, 700, 749, 750, 800, 850, 900, 950)     # 0.1 degC


def report(path, serializer, fan):
    m = hex_bytes(path)
    with tempfile.NamedTemporaryFile(suffix=".bin") as f:
        f.write(bytes(m.get(0x08000000 + i, 0xFF) for i in range(0x100000)))
        f.flush()
        image = Image(f.name, serializer)
    uc, (_, src) = image.uc, image.bank()
    state, duty, ocp = src[0][-1][0], src[185][0][0], src[14][-1][0] - 2
    ir67 = {a for a, size in src[67] if size == 2} - {ocp}
    reads = set()
    uc.hook_add(UC_HOOK_MEM_READ, lambda _uc, _t, addr, *_: reads.add(addr))

    def speed(reg, temp):
        uc.mem_write(0x20000000, bytes(0x40000))
        uc.mem_write(state, b"\x04")
        uc.mem_write(src[reg][-1][0], temp.to_bytes(2, "little"))
        for _ in range(PASSES):
            uc.reg_write(UC_ARM_REG_SP, STACK)
            uc.reg_write(UC_ARM_REG_LR, RET | 1)
            uc.emu_start(fan | 1, RET, count=100_000)
        return uc.mem_read(duty, 1)[0]

    print(path.rsplit("/", 1)[-1])
    for reg in SENSORS:
        print("  IR %-3d " % reg + "  ".join("%.1f: %d" % (t / 10, speed(reg, t)) for t in TEMPS))
    print("  fan routine reads the OCP count: %s; an IR 67 temperature: %s" % (ocp in reads, bool(ir67 & reads)))


if __name__ == "__main__":
    if len(sys.argv) < 4 or len(sys.argv) % 3 != 1:
        sys.exit(__doc__)
    for i in range(1, len(sys.argv), 3):
        report(sys.argv[i], int(sys.argv[i + 1], 0), int(sys.argv[i + 2], 0))
