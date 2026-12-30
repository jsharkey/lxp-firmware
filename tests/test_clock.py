#!/usr/bin/env python3
"""Clock, serial and CAN speed per model: the factory images and our builds must leave the same register values.

    python3 tests/test_clock.py                     every image in reference/ that is here, and build/firmware.bin
    python3 tests/test_clock.py 18kpv build/firmware.bin

The model of a build of ours is read from its vector table's address in the .elf next to it. A missing image is skipped.
"""
import old_harness  # noqa: F401 -- switched off, see there
import concurrent.futures
import os
import re
import subprocess
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from arm_sim import FLASH_BASE, ArmSim, load_flat

# CFGR without the ADC divider (bits 14, 15), the status bits and SW's "PLL" (bit 1), which every image sets
CFGR_MASK = 0x003F3FF3
REGS = {0x40021004: "RCC_CFGR", 0x4002102C: "RCC_CFGR2", 0x40022000: "FLASH_ACR", 0xE000E014: "SysTick LOAD",
        0x4000641C: "CAN1_BTR", 0x40004408: "USART2_BRR", 0x40004808: "USART3_BRR"}
WANT = {  # from the factory images; 16 MHz crystal
    "12000xp": (0x370402, None, 0x12, 120000 - 1, 0x120013, 3125, 3125),
    "18kpv": (0x1D0402, 0x10633, 0x12, 72000 - 1, 0x12000B, 1875, 1875),
    "6000xp": (0x050402, None, 0x11, 48000 - 1, 0x120007, 1250, 1250)}
FACTORY = {"12000xp": "ceaa-07xx_vE_260214.bin", "18kpv": "FAAB-1Bxx_20240528_App.bin", "6000xp": "ccaa-xx12xx_comm_250806.bin"}
CAN1 = 0x40006400
VECTORS = {0x08000000: "12000xp", 0x0800C800: "18kpv", 0x08005000: "6000xp"}


def boot(image):
    sim, got = ArmSim(image), {}

    def write(uc, access, addr, size, value, ud):
        if addr in REGS:
            got[REGS[addr]] = value & 0xFFFFFFFF
    sim.uc.hook_add(UC_HOOK_MEM_WRITE, write, None, 0x40000000, 0x40022FFF)
    sim.uc.hook_add(UC_HOOK_MEM_WRITE, write, None, 0xE000E014, 0xE000E017)
    # the CAN controller confirms "initialise" (MCR bit 0) in MSR bit 0; the factory writes the divider only then
    sim.uc.hook_add(UC_HOOK_MEM_READ, lambda uc, access, addr, size, value, ud: uc.mem_write(CAN1 + 4, bytes([uc.mem_read(CAN1, 1)[0] & 1])),
                    None, CAN1 + 4, CAN1 + 7)
    sim.attach_config_flash()
    sim.enable_rtos(20000)
    for _ in range(16):
        sim.run(1_000_000) if got else sim.run_reset(1_000_000)
        if "CAN1_BTR" in got and "SysTick LOAD" in got:
            break
    got["RCC_CFGR"] = got.get("RCC_CFGR", 0) & CFGR_MASK
    return got


def check(name, model, image):
    got = boot(image)
    bad = ["%s is %s, should be %s" % (r, "never written" if got.get(r) is None else hex(got[r]), hex(w) if w else "left alone")
           for r, w in zip(REGS.values(), WANT[model]) if got.get(r) != w]
    return not bad, "  %s  %s as %s%s" % ("FAIL" if bad else "ok  ", name, model, "".join("\n        " + b for b in bad))


def ours(path):
    """(model, image as it sits in flash) of a flat .bin, which starts at its vector table"""
    out = subprocess.run(["arm-none-eabi-objdump", "-h", path[:-4] + ".elf"], capture_output=True, text=True, check=True).stdout
    base = min(int(x, 16) for x in re.findall(r"^\s*\d+ \S+\s+[0-9a-f]+\s+(080[0-9a-f]{5})", out, re.M))
    return VECTORS[base], b"\xff" * (base - FLASH_BASE) + open(path, "rb").read()


def main():
    root = os.path.join(os.path.dirname(__file__), "..")
    todo = []
    if len(sys.argv) == 3:
        path = sys.argv[2]
        model, image = ours(path) if os.path.exists(path[:-4] + ".elf") else (sys.argv[1], load_flat(path))
        if model != sys.argv[1]:
            sys.exit("%s is a %s build" % (path, model))
        todo.append((path, model, image))
    else:
        for model, f in FACTORY.items():
            p = os.path.join(root, "reference", f)
            if os.path.exists(p):
                todo.append(("factory " + f, model, load_flat(p)))
            else:
                print("  SKIP  factory %s is not here" % f)
        p = os.path.join(root, "build", "firmware.bin")
        if os.path.exists(p):
            todo.append(("our build", *ours(p)))
    with concurrent.futures.ProcessPoolExecutor() as pool:
        res = list(pool.map(check, *zip(*todo))) if todo else []
    print("\n".join(line for _, line in res))
    return all(ok for ok, _ in res)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
