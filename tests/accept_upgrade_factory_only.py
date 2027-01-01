#!/usr/bin/env python3
"""Acceptance of a vendor's firmware file: a dongle sends it to a running unit over Modbus, and the unit does the rest. By hand, once per file.

    make test-upgrade                           # what is accepted, and what still has to run
    make test-upgrade ARM=07 DSP=09             # run these 12000XP files, by version or path, unless they are accepted already
    make test-upgrade DSP=08,09                 # several; "all" for every version we have
    make test-upgrade DSP=09 FORCE=1            # run it anyway
    make test-upgrade MODEL=18kpv ARM=2A        # an 18kPV file. MODEL=6000xp for that one's

A file that passes goes into accepted_upgrades.json, by its SHA-256. It has to run again only if this script changes; comments and layout don't
count. A change to the emulators (tools/) doesn't either: use FORCE=1 after a big one. Needs the vendor's files in ../lxp-factory and Unicorn with
the C28x core (tools/dsp_unicorn/README.md). Unlike the other tests it fails, not skips, without them. docs/43 has the background.

ARM and DSP run together, each from its factory bootloader, with the version before the new one in flash. All we do is what a dongle does: send
0x21, 0x22 and 0x23 to the ARM's port (USART3), and read registers there. The rest is the factory's code: the old App takes the file and keeps it
in the SPI flash, then the ARM resets itself into its bootloader, or puts the DSP into its own and passes the file on.

What makes a pass mean something:
  - the unit says the old version in HR 9 or 10 before, and the new one after. The other chip's version stays;
  - the flash models refuse what the chips refuse and count every erase and write. Every part of the App must be erased once in the update, so
    nothing can be left of the old version;
  - the vendor's file is the only source of the expected contents;
  - a flash that ignores the erase, and so keeps the old version, must be noticed;
  - the new version must take updates too. An older file has shown that by the next one's run. The newest has no next one, so the same unit then gets
    a made-up one, all the way: the same image, saying a version one higher. Only that constant is changed, and nothing of it is ever stored.
There is one transfer per file. What can go wrong afterwards is tried on copies of the unit as it is after 0x23.

Our assumptions: the DSP's bootloader ends an update by setting GPIO20 and waiting, and we take that as its reset. The ARM's bootloader is the one in
version 05, the only 12000XP file with one. The line runs at 4 times the real 19200 baud, to save time (BAUD=19200 for the real one).
The 18kPV: GPIO83 in place of GPIO20, 16 times the baud, and an SPI flash of 16 MB. Its ARM has two bootloaders. The first is in no file we have: we
assume that it starts the second, which comes from the file EXT3-CC01. So ARM files can be tested from 1E on, and an older ARM just gets its App started.
The 6000XP: its DSP calls TI's erase and write routines in the chip's ROM. We don't have that, so we do what TI's interface promises. The one up to
DSP 11 ends with GPIO39, and the one from 12 on with the watchdog. Voltage, timing and wear of the flash aren't modelled, nor is the unlocking of the DSP's. Not covered: the packed and signed way,
0x31 to 0x33.
"""
import collections
import concurrent.futures
import ctypes
import dataclasses
import glob
import hashlib
import io
import json
import multiprocessing
import os
import re
import struct
import sys
import time
import tokenize
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import arm_sim                                                                          # noqa: E402
import bench                                                                            # noqa: E402
import dsp18k_link                                                                      # noqa: E402
import dsp6k_link                                                                       # noqa: E402
import dsp_link                                                                         # noqa: E402
import modbus_wire                                                                      # noqa: E402
from modbus_wire import crc                                                             # noqa: E402

RECORD = os.path.join(HERE, "accepted_upgrades.json")


class Failed(AssertionError):
    pass


def must(right, what):
    if not right:
        raise Failed(what)


class Journal:
    """What happened to a flash: erases of each page or bank, writes of each smallest unit (by address), and what the chip would have refused."""

    def __init__(self):
        self.erased, self.written, self.refused = collections.Counter(), collections.Counter(), []
        self.repeated = collections.Counter()   # the same contents written once more, without an erase

    def check(self, app, pages):
        """`app`: the range of addresses that may change, `pages`: the start of each part that one erase clears."""
        must(not self.refused, "refused by the flash: %s" % self.refused[:3])
        outside = [hex(a) for a in [*self.erased, *self.written] if a not in app]
        must(not outside, "changed outside the App: %s" % outside[:3])
        odd = [hex(a) for a in pages if self.erased[a] != 1]
        must(not odd, "not erased exactly once: %s" % odd[:3])
        twice = [hex(a) for a, n in self.written.items() if n > 1]
        must(not twice, "written more than once: %s" % twice[:3])


def same(got, want, base, unit):
    """Every address is right. unit: bytes per address."""
    wrong = [base + i // unit for i in range(len(want)) if got[i] != want[i]] if got != want else []
    must(len(got) == len(want) and not wrong, "%d wrong bytes, first at %#x" % (len(wrong), wrong[0] if wrong else 0))


# ---- the models

ARM_BASE, ARM_SIZE, ARM_PAGE = 0x08000000, 0x80000, 0x800
FPEC = 0x40022000
BRIDGE_SETTINGS = 0x0803F800                    # the settings page of the 18kPV's small App "CC"
BRIDGE_TAG = 0x0803F000                         # the page with its tag, which it takes away before the update


@dataclasses.dataclass(frozen=True)
class Model:
    name: str
    releases: tuple                             # ARM and DSP versions that belong together
    names: dict                                 # chip: how a file's name gives its version
    baud: int                                   # to the dongle; the real one is 19200
    # the ARM
    boot_file: str                              # the vendor's file with the bootloader, below firmware_archive
    boot: range                                 # where that is
    oldest: str                                 # the first App that this bootloader starts
    app: range                                  # the App. The page after it is the App's own copy of its settings
    marker: int                                 # "LOCB": the image is ready in the SPI flash
    staged: int                                 # there
    tags: dict                                  # the bootloader starts no App without them
    arm_tag: bytes                              # in 0x21
    arm_foreign: tuple                          # what makes it a file for another inverter
    gaps: tuple                                 # ARM versions that don't notice a missing packet: docs/31, Q138
    wants: int                                  # the number in the answer to packet 7 without a 6: the last one it has, or the one it wants
    idle: int                                   # the top of the bootloader's main loop. In between it needs no timer interrupt. 0: it never needs one
    # the DSP. Addresses count 16-bit words
    dsp_class: type
    dsp_boot: range
    dsp_app: range
    sectors: tuple                              # the App's: where each erase starts
    erase: int                                  # the flash controller's command for one
    dsp_marks: tuple                            # 0xAA: the App is complete
    dsp_name: int                               # two words with the tag of 0x21
    ram: range                                  # the bootloader's code runs here
    done: tuple                                 # what it does at the end, and then waits: (register, mask, value), any of them. It raises a pin, or starts the watchdog
    ecc: range                                  # the flash's check bits, which its code reads back; blank here
    progress: bool                              # IR 213 tells how far an update is
    spi: tuple                                  # the ARM's SPI flash: size, JEDEC id
    linger: int                                 # ms after the DSP's restart in which the ARM may restart too
    resumes: bool                               # after a power cut the ARM sends the DSP's file again by itself
    stalls: str                                 # ARM versions below this may get stuck at the first blocks: docs/31, Q146. "": none
    rom: tuple = ()                             # TI's erase and program routines in the boot ROM, where the bootloader uses those and not its own code
    write: int = 8                              # words per write of the DSP's flash
    split: int = 0                              # no 0x22 block goes across this address

    @property
    def dsp_start(self):
        return min(self.dsp_boot.start, self.dsp_app.start)

    def part(self, words, which):
        """Of the DSP's whole flash: the bootloader's part or the App's."""
        return words[which.start - self.dsp_start:which.stop - self.dsp_start]


MODELS = {
    "12000xp": Model(
        "12000xp", (("03", "04"), ("04", "05"), ("05", "07"), ("06", "08"), ("07", "09")), {"arm": r"ceaa-(\w\w)xx", "dsp": r"CEAA-xx(\w\w)"}, 4 * 19200,
        "PCS/CEAA/*_ceaa-05xx_*.hex", range(0x08000000, 0x08005000), "03", range(0x08005000, 0x0807F800), 0x08031800, 0x700000,
        {0x08005800: b"SNEC", 0x0807F7FC: b"SNEC", 0x08031800: b"NOTB"}, b"SNEC", (b"SNEC", b"SNEX"), ("03", "04"), 5, 0x080008BC,
        dsp_link.Dsp, range(0x80000, 0x90000), range(0x90000, 0xA0000), (0x90000,), 8, (0x90000, 0x9FFF8), 0x9FFFC, range(0xC000, 0xD000), ((0x7F01, 0x10, 0x10),),
        range(0), True, (0x800000, (0xEF, 0x40, 0x17)), 10000, False, ""),
    "18kpv": Model(
        "18kpv", (("0D", "0E"), ("10", "10"), ("13", "12"), ("16", "16"), ("17", "17"), ("18", "18"), ("19", "19"), ("1B", "1B"), ("1B", "1C"), ("1E", "1E"),
                  ("1F", "1F"), ("20", "20"), ("21", "21"), ("21", "22"), ("23", "23"), ("25", "25"), ("26", "26"), ("27", "27"), ("27", "28"), ("2A", "2B")),
        {"arm": r"(?:FAAB|EXT3)-(\w\w)(?:xx|01)", "dsp": r"[fF]AAB-xx(\w\w)"}, 16 * 19200,
        "other/*_EXT3-CC01_*.hex", range(0x0800C800, 0x08010000), "1E", range(0x08010000, 0x0807C000), 0x08031804, 0x703800,
        {0x0807BFFC: b"EAA1", 0x0803F7F8: b"512K", 0x08031804: b"NOTB"}, b"EAA1", (b"EAA1", b"EAA9"), ("1E", "1F", "20", "21", "23"), 6, 0,
        dsp18k_link.Dsp18k, range(0x80000, 0x82000), range(0x82000, 0xC0000),
        (0x82000, 0x84000, 0x86000, *range(0x88000, 0xB8000, 0x8000), 0xB8000, 0xBA000, 0xBC000, 0xBE000), 6, (0x82000, 0xBFF00), 0xBFFFE,
        range(0xC000, 0x10000), ((0x7F11, 8, 8),), range(0x1080000, 0x1088000), False,
        (0x1000000, (0xEF, 0x40, 0x18)), 45000, True, "25"),
    "6000xp": Model(
        "6000xp", (("0A", "0A"), ("0B", "0B"), ("0C", "0C"), ("0D", "0D"), ("0D", "0E"), ("10", "11"), ("12", "12"), ("14", "14"), ("15", "15")),
        {"arm": r"ccaa-xx(\w\w)xx", "dsp": r"CCAA-xxxx(\w\w)"}, 4 * 19200,
        "PCS/CCAA/*_ccaa-xx12xx_*.hex", range(0x08000000, 0x08005000), "0A", range(0x08005000, 0x0803F800), 0x08031800, 0x700000,
        {0x08005800: b"SNCC", 0x0803F7FC: b"SNCC", 0x08031800: b"NOTB"}, b"SNCC", (b"SNCC", b"SNCX"), ("0A", "0B", "0C", "0D"), 5, 0x08000884,
        dsp6k_link.Dsp6k, range(0x3F6000, 0x3F7FF8), range(0x3E8000, 0x3F6000), tuple(range(0x3E8000, 0x3F6000, 0x2000)), 0, (0x3E8000, 0x3F5FFC), 0x3F7F7C,
        range(0x3F6000, 0x3F7FF8), ((0x6FCA, 0x80, 0x80), (0x7029, 0x40, 0)), range(0), True, (0x800000, (0xEF, 0x40, 0x17)), 10000, False, "", (0x3FF9B3, 0x3FF8D2), 1, 0x3F0000),
}
M = MODELS["12000xp"]                           # the one that this process works on: one()


def bench_file(chip, v):
    return bench.firmware(chip, v, M.name)


def boot_file():
    return glob.glob(os.path.join(bench.PCS, "..", M.boot_file))[0]


def versions(chip):
    """All that we have and can test."""
    return [v for v in ("%02X" % n for n in range(1, 0x100)) if os.path.exists(bench_file(chip, v)) and (chip == "dsp" or v >= M.oldest)]


def previous(chip, path):
    """The file of the version before this one. The oldest has none: it gets the next one, so that is a downgrade. The 18kPV's oldest App with this
    bootloader comes after the file that brings the bootloader, and with it a small App, "CC"."""
    v, known = version(chip, path), versions(chip)
    older = [k for k in known if int(k, 16) < int(v, 16)]
    if not older and chip == "arm" and M.name == "18kpv":
        return boot_file()
    return bench_file(chip, older[-1] if older else [k for k in known if k != v][0])


def after(v):
    return "%02X" % (int(v, 16) + 1)


def is_newest(chip, path):
    return all(int(k, 16) <= int(version(chip, path), 16) for k in versions(chip))


# ---- the ARM: STM32F103-class, 2 KB pages, written 16 bits at a time

class Spi(arm_sim.SpiNorFlash):
    """The SPI flash. The place for updates is full of zeros: nothing can be written there without an erase. The 12000XP gets blank records of
    settings, the 18kPV writes its defaults itself. That one stages at 0x700000 and at 0x800000, so it must have more than 8 MB."""

    def __init__(self):
        super().__init__(*M.spi)
        self.mem[0x700000:] = bytes(len(self.mem) - 0x700000)
        for slot in range(arm_sim.CONFIG_SLOTS if M.name != "18kpv" else 0):
            at = (slot + 1) * arm_sim.CONFIG_REGION - arm_sim.CONFIG_RECORD
            self.mem[at:at + arm_sim.CONFIG_RECORD] = arm_sim.make_config_record()

    def cs_change(self, asserted):
        if self.cmd[:1] == b"\2":
            self.wel = 0
        super().cs_change(asserted)

    def xfer(self, mosi):
        n = len(self.cmd) - 4
        if n < 0 or self.cmd[0] != 2:
            return super().xfer(mosi)
        self.cmd.append(mosi)
        if self.wel:                                                                    # programs clear bits only, and wrap within 256 bytes
            at = self._addr()
            self.mem[at & ~0xFF | at + n & 0xFF] &= mosi
        return 0xFF


class ArmFlash:
    """The ARM's flash, for one simulated ARM after the other. deaf: ignore erases. cut: pull the plug after so many more erases and writes."""

    def __init__(self, data):
        self.bytes, self.log, self.deaf, self.cut, self.end = (ctypes.c_uint8 * ARM_SIZE).from_buffer_copy(data), Journal(), False, 0, None

    def attach(self, sim):
        import unicorn as U
        u = self.u = sim.uc
        u.mem_unmap(ARM_BASE, ARM_SIZE)
        u.mem_map_ptr(ARM_BASE, ARM_SIZE, U.UC_PROT_READ | U.UC_PROT_EXEC, ctypes.addressof(self.bytes))
        self.keys, self.locked, self.cr, self.sr, self.ar, self.end = [], True, 0, 0, 0, None
        u.hook_add(U.UC_HOOK_MEM_WRITE, self._register, begin=FPEC, end=FPEC + 0xFF)
        u.hook_add(U.UC_HOOK_MEM_READ, self._status, begin=FPEC, end=FPEC + 0xFF)
        u.hook_add(U.UC_HOOK_MEM_WRITE_PROT, self._store, begin=ARM_BASE, end=ARM_BASE + ARM_SIZE - 1)
        u.hook_add(U.UC_HOOK_MEM_WRITE, self._reset, begin=0xE000ED0C, end=0xE000ED0F)

    def _status(self, u, _t, addr, *_):
        u.mem_write(FPEC, struct.pack("<7I", 0, 0, 0, self.sr, self.cr | 0x80 * self.locked, self.ar, 0))

    def _register(self, u, _t, addr, _n, v, _):
        r = addr - FPEC
        if r == 4:
            self.keys = (self.keys + [v])[-2:]
            self.locked = self.locked and self.keys != [0x45670123, 0xCDEF89AB]
        elif r == 0xC:
            self.sr &= ~v
        elif r == 0x14:
            self.ar = v
        elif r == 0x10:
            if self.locked:
                self.log.refused.append("control register while locked")
                return
            self.locked, self.cr = bool(v & 0x80), v & ~0xC0                            # START ends by itself: an erase takes no time here
            if v & 0x44 == 0x44:
                self.log.refused.append("erase of the whole chip")
            elif v & 0x42 == 0x42:
                page = self.ar & -ARM_PAGE
                self.log.erased[page] += 1
                if not self.deaf and page in range(ARM_BASE, ARM_BASE + ARM_SIZE):
                    ctypes.memset(ctypes.addressof(self.bytes) + page - ARM_BASE, 0xFF, ARM_PAGE)
                self._count()
            if v & 0x40:
                self.sr |= 0x20

    def _store(self, u, _t, addr, n, v, _):
        at = addr - ARM_BASE
        if self.locked or not self.cr & 1 or n != 2 or addr & 1:
            self.log.refused.append("store of %d bytes to %#x" % (n, addr))
        elif self.bytes[at] & self.bytes[at + 1] != 0xFF and v & 0xFFFF:
            self.sr |= 4
            self.log.refused.append("write to %#x, which isn't erased" % addr)
            if self.deaf:
                self.stop("refused")                                                   # it would try again for ever
        else:
            self.bytes[at], self.bytes[at + 1] = v & 0xFF, v >> 8 & 0xFF
            self.log.written[addr] += 1
            self.sr |= 0x20
            self._count()
        return True                                                                     # the page is read-only: Unicorn drops the store

    def _count(self):
        self.cut -= 1
        if self.cut == 0:
            self.stop("power cut")

    def _reset(self, u, _t, _a, _n, v, _):
        if v >> 16 == 0x5FA and v & 4:
            self.stop("reset")

    def stop(self, why):
        self.end = why
        self.u.emu_stop()


def arm_boot(flash, spi, seconds=60):
    """The ARM's bootloader, from reset. How it ends: "reset", "power cut", "App" (it gets to the App's first instruction), or "nothing"."""
    import unicorn as U
    from unicorn import arm_const as R
    sim = arm_sim.ArmSim(bytes(flash.bytes))
    u = sim.uc
    u.mem_map(0x1FFFF000, 0x1000)                                                       # option bytes: plain memory
    u.mem_write(0x1FFFF000, b"\xff" * 0x1000)
    spi.cmd = bytearray()
    sim.attach_spi_flash(flash=spi)
    flash.attach(sim)
    sp, pc = struct.unpack_from("<2I", flash.bytes, M.boot.start - ARM_BASE)
    app = struct.unpack_from("<I", flash.bytes, M.app.start + 4 - ARM_BASE)[0] & ~1
    if app in M.app:
        u.hook_add(U.UC_HOOK_CODE, lambda *_: flash.stop("App"), begin=app, end=app)
    u.reg_write(R.UC_ARM_REG_SP, sp)
    # One timer interrupt per pass of the main loop. Stopping anywhere else, by Unicorn's timeout, can repeat a store; its count is slow.
    idle, late = [False], time.time() + seconds

    def loop(*_):
        idle[0] = not idle[0]                                                           # every other time: it comes here again when it goes on
        if idle[0]:
            u.emu_stop()
    if M.idle:
        u.hook_add(U.UC_HOOK_CODE, loop, begin=M.idle, end=M.idle)
    while not flash.end and time.time() < late:
        u.emu_start(pc | 1, 0xFFFFFFF0, timeout=int(seconds * 1e6))
        if flash.end or not idle[0]:
            break
        sim._fire_systick()
        pc = M.idle
    return flash.end or "nothing"


def arm_file(path):
    flash = arm_sim.load_flat(path)
    return flash + b"\xff" * (ARM_SIZE - len(flash))


def arm_app(flash):
    return bytes(flash[M.app.start - ARM_BASE:M.app.stop - ARM_BASE])


def arm_bumped(app, v):
    """The App with the next version number. The answer for HR 9 is a constant. 12000XP: MOV.W R0, #v << 8, and a branch to the end.
    6000XP: the same with ADDS.W R0, R0, as HR 9 has the PV controller's version in it too. 18kPV:
    MOVS R0, #v, UXTH Rn, Rn and STRB R0, [Rm, Rn], in newer versions twice."""
    if M.name == "18kpv":
        at = [i for i in range(0, len(app) - 6, 2) if app[i:i + 2] == bytes([int(v, 16), 0x20])
              and app[i + 3] == 0xB2 and app[i + 2] >> 6 == 2 and app[i + 2] & 7 == app[i + 2] >> 3 & 7                                # UXTH Rn, Rn
              and int.from_bytes(app[i + 4:i + 6], "little") & 0xFFC7 == 0x5400 | (app[i + 2] & 7) << 6]
        must(1 <= len(at) <= 2, "where it keeps its version isn't clear: %s" % [hex(M.app.start + i) for i in at])
        for i in at:
            app = app[:i] + bytes([int(after(v), 16)]) + app[i + 1:]
        return app
    def code(v):                                                                        # the number as 8 bits with the top one set, rotated right
        n = int(v, 16) << 8
        rot = next(r for r in range(8, 32) if 0x80 <= (n << r | n >> 32 - r) & 0xFFFFFFFF < 0x100)
        return struct.pack("<2H", (0xF510 if M.name == "6000xp" else 0xF04F) | (rot >> 4) << 10, (rot >> 1 & 7) << 12 | (rot & 1) << 7 | (n << rot | n >> 32 - rot) & 0x7F)
    at = [i for i in range(0, len(app) - 6, 2) if app[i:i + 4] == code(v) and app[i + 5] & 0xF8 == 0xE0]
    must(len(at) == 1, "where it keeps its version isn't clear: %s" % [hex(M.app.start + i) for i in at])
    return app[:at[0]] + code(after(v)) + app[at[0] + 4:]


def arm_unit(path):
    """The flash of a unit with this version. An 18kPV App before 1E has no bootloader that we know, and the bridge file is a unit's whole flash."""
    flash = bytearray(arm_file(path))
    if has_boot(path) and path != boot_file():
        flash[M.boot.start - ARM_BASE:M.boot.stop - ARM_BASE] = arm_file(boot_file())[M.boot.start - ARM_BASE:M.boot.stop - ARM_BASE]
        flash[M.app.stop - ARM_BASE:] = b"\xff" * (ARM_BASE + ARM_SIZE - M.app.stop)
    return bytes(flash)


def has_boot(path):
    return version("arm", path) >= M.oldest


# ---- the DSP: F28003x (12000XP), F2837x (18kPV) or F2803x (6000XP). Addresses count 16-bit words

BLOCK = 0x180                                   # words per 0x22 frame
FMC_RUN, FMC_COMMAND, FMC_ADDRESS, FMC_DATA, FMC_STATUS, FMC_WIDTH = 0x5F95A, 0x5F906, 0x5F888, 0x5F890, 0x5F82A, 0x5FA00
FMC = 0x5F800, 0x5FC00


class DspFlash:
    """The DSP's flash (words from 0x80000), for one simulated DSP after the other. deaf: ignore erases."""

    def __init__(self, words):
        self.words, self.log, self.deaf, self.d, self.updating = words, Journal(), False, None, False

    def attach(self, d):
        import unicorn as U
        self.d, self.updating = d, False
        d.w(M.dsp_start, *self.words)                                                    # in full: Dsp() sets the App's marks
        d.uc.hook_add(U.UC_HOOK_MEM_WRITE, self._store, begin=2 * M.dsp_start, end=2 * (M.dsp_start + len(self.words)) - 1)
        if M.rom:
            for at, f in zip(M.rom, (self._rom_erase, self._rom_program)):
                d.w(at, dsp6k_link.LRETR)
                d.uc.hook_add(U.UC_HOOK_CODE, f, begin=2 * at, end=2 * at)
            d.uc.ctl_flush_tb()
            return
        d.w(FMC_WIDTH, 0x900)                   # bank width 144 bits. Assumed: the flash code refuses every write if this reads 0
        d.uc.mem_protect(2 * M.ram.start, 2 * len(M.ram), U.UC_PROT_ALL)                         # the flash code runs from RAM
        if M.ecc:
            d.uc.mem_map(2 * M.ecc.start, 2 * len(M.ecc), U.UC_PROT_READ)
            d.uc.mem_write(2 * M.ecc.start, b"\xff" * 2 * len(M.ecc))
        d.uc.hook_add(U.UC_HOOK_MEM_WRITE, self._register, begin=2 * FMC[0], end=2 * FMC[1] - 1)
        d.uc.ctl_flush_tb()

    def now(self):
        self.words = self.d.r(M.dsp_start, len(M.dsp_boot) + len(M.dsp_app))
        return self.words

    def _store(self, _u, _t, addr, *_):
        self.log.refused.append("store to %#x" % (addr // 2))

    def _clear(self, at):
        self.log.erased[at] += 1
        self.updating = True
        if not self.deaf:
            self.d.w(at, *[0xFFFF] * (min(e for e in (*M.sectors, M.dsp_app.stop) if e > at) - at))

    def _write(self, at, data):
        """Whether the chip takes it."""
        d = self.d
        if self.log.written[at] and d.r(at, len(data)) == data:
            self.log.repeated[at] += 1
            return bool(M.rom)                                                          # with check bits one write per erase is TI's rule: the worst case
        if any(w != 0xFFFF for w in d.r(at, len(data))):
            self.log.refused.append("write to %#x, which isn't erased" % at)
            return False
        d.w(at, *data)
        self.log.written[at] += 1
        return True

    # TI's Flash_Erase(sectors AL, status XAR4) and Flash_Program(flash XAR4, buffer XAR5, words ACC, status). They return 0 for good. This chip's
    # flash has no check bits, so writing the same once more is fine. Other words over written ones we refuse, which is stricter than the chip.
    def _rom_erase(self, u, *_):
        mask = self.d.reg("ACC") & 0xFFFF
        for at in [0x3F6000 - 0x2000 * i for i in range(16) if mask >> i & 1]:          # bit 0: sector A, the bootloader's
            if at in M.sectors:
                self._clear(at)
            else:
                self.log.refused.append("erase of %#x" % at)
        u.reg_write(self.d.c.UC_C28X_REG_ACC, 0)

    def _rom_program(self, u, *_):
        d = self.d
        at, data, n = d.reg("XAR4"), d.reg("XAR5"), d.reg("ACC")
        good = [self._write(at + i, (w,)) for i, w in enumerate(d.r(data, n))] if 0 < n <= 0x1000 and at in M.dsp_app and at + n - 1 in M.dsp_app else []
        if not good:
            self.log.refused.append("write of %d words to %#x" % (n, at))
        u.reg_write(d.c.UC_C28X_REG_ACC, 0 if good and all(good) else 31)               # 31: a bit that should be 1 reads 0

    def _register(self, _u, _t, addr, _n, v, _):
        if addr // 2 != FMC_RUN or v & 0xFFFF != 0x15:
            return
        d, command = self.d, self.d.r(FMC_COMMAND)
        at = (d.r(FMC_ADDRESS) | d.r(FMC_ADDRESS + 1) << 16) // 2
        if command == 0x10:                                                             # clear status
            d.w(FMC_STATUS, 0)
        elif command == M.erase and at in M.sectors:
            self._clear(at)
        elif command == 2 and at % M.write == 0 and M.dsp_boot.start <= at < M.dsp_app.stop:
            if not self._write(at, d.r(FMC_DATA, M.write)):
                d.w(FMC_STATUS, 0x30)                                                   # failed, invalid data
        else:
            self.log.refused.append("command %#x at %#x" % (command, at))
            d.w(FMC_STATUS, 0x10)


def blocks(flash):
    """[(address, data)] of the 0x22 frames, without blank ones. The bootloader's part goes too, but never in one block with the App's."""
    out = []
    halves = [M.dsp_boot, M.dsp_app]
    if M.split:
        halves = [range(M.dsp_app.start, M.split), range(M.split, M.dsp_app.stop), M.dsp_boot]
    for half in halves:
        for at in range(half.start, half.stop, BLOCK):
            words = flash[at - M.dsp_start:min(at + BLOCK, half.stop) - M.dsp_start]
            if any(w != 0xFFFF for w in words):
                out.append((at, struct.pack(">%dH" % len(words), *words)))
    return out


def dsp_file(path):
    data = dsp_link.dsp_flash(path, M.dsp_start)
    words = struct.unpack("<%dH" % (len(data) // 2), data)
    size = len(M.dsp_boot) + len(M.dsp_app)
    must(len(words) <= size, "longer than the flash")
    return words + (0xFFFF,) * (size - len(words))


def dsp_bumped(words, v, older, older_v):
    """The image with the next version number: MOVB loc16, #v. There are more of those, but only one has a twin in the older version, with its
    number. The 18kPV has two such."""
    def places(words, v):
        return {(*words[i - 4:i], words[i + 1] & 0xFF): i + 1 for i in range(M.dsp_app.start - M.dsp_start + 4, M.dsp_app.stop - M.dsp_start - 1)
                if words[i] == 0x56BF and words[i + 1] >> 8 == int(v, 16)}
    new, old = places(words, v), places(older, older_v)
    at = [new[k] for k in new if k in old]
    must(len(at) == (2 if M.name == "18kpv" else 1), "where it keeps its version isn't clear: %s" % [hex(M.dsp_start + i) for i in at])
    return tuple(w + 0x100 if i in at else w for i, w in enumerate(words))


def packed(words):
    return struct.pack("<%dH" % len(words), *words)


# ---- a unit, and the dongle at its port

def any_dsp():
    return bench_file("dsp", M.releases[-1][1])


class Unit:
    """ARM and DSP with these flash contents, powered up. `flash` and `spi` are the ARM's, `dsp` is the DSP's. boots: the ARM has its bootloader."""

    def __init__(self, arm, dsp, spi=None, boots=True):
        self.flash, self.dsp, self.spi, self.resets, self.boots = ArmFlash(arm), DspFlash(dsp), spi or Spi(), 0, boots
        if boots:
            end = arm_boot(self.flash, self.spi)
            must(end == "App", "the ARM's bootloader doesn't start the App: " + end)
        # attach() puts our contents in the files' place. Only where the App starts is taken from this one.
        self.like = bench_file("arm", M.releases[-1][0] if boots else M.releases[0][0])
        self.k = bench.MODELS[M.name][1](arm=self.like, dsp=any_dsp(), spi=self.spi, prepare=self.flash.attach)
        self.dsp.attach(self.k.dsp)
        self.run(3000)

    def power_cycle(self):
        return Unit(bytes(self.flash.bytes), self.dsp.now(), self.spi, self.boots)

    def run(self, ms):
        """Goes on for so long, or until the ARM resets itself."""
        end = self.k.ms + ms
        while self.k.ms < end and not self.flash.end:
            try:
                self.k.run(min(50, end - self.k.ms))
            except RuntimeError:                                                        # "the App has stopped"
                if not self.flash.end:
                    raise
            # Cycles per ms. In an update the bootloader mostly waits for bytes, so it gets less, to save time. Not tried below this.
            updating = self.dsp.updating and self.k.dsp.reg("PC") in M.ram
            self.k.dsp.tick = 12000 if updating else M.dsp_class.INPUTS["tick"]
            if updating and any(self.k.dsp.r(at) & mask == value for at, mask, value in M.done):
                self.dsp_restart()

    def dsp_restart(self):
        old = self.k.dsp
        self.dsp.now()
        new = M.dsp_class(any_dsp())
        new.ms, new.cycles = old.ms, old.cycles                                         # one clock for the unit; they belong together
        self.k.dsp, self.k.seen = new, 0
        self.dsp.attach(new)
        self.resets += 1

    def arm_restart(self):
        """After the ARM's reset: its bootloader until it starts an App. The DSP waits meanwhile."""
        ends = [] if self.boots else ["App"]                                            # without a bootloader we take its place
        while not ends or ends[-1] == "reset" and len(ends) < 3:
            ends.append(arm_boot(self.flash, self.spi))
        must(ends[-1] == "App", "the ARM's bootloader doesn't get to an App: %s, %s" % (ends, self.flash.log.refused[:3]))
        self.flash.end = None
        self.k.arm = modbus_wire.Wire(M.name, ticks=500, path=self.like, spi=self.spi, prepare=self.flash.attach)
        self.k.port = self.k.arm.ports["usart2"]
        self.k.inputs()
        self.run(3000)
        return ends

    # ---- what a dongle does
    def ask(self, body, wait=3000, spoil=False):
        """Send a frame. The answer to it, or None."""
        frame = bytearray(body + crc(body))
        if spoil:
            frame[len(frame) // 2] ^= 1
        port, end = self.k.arm.ports["usart3"], self.k.ms + wait
        port.tx.clear()
        self.k.arm.send(frame, "usart3")
        while self.k.ms < end and not self.flash.end:
            self.run(6)
            if port.tx and not port.rx and self.k.arm.ticks - port.tx[-1][0] > 12:
                break
        r = bytes(b for _, b in port.tx)
        must(not r or crc(r[:-2]) == r[-2:] and r[1] == body[1], "odd answer " + r.hex())
        return r or None

    def read(self, func, reg, n=1):
        r = modbus_wire.parse(self.ask(modbus_wire.req(func, reg, n)[:-2]))
        return r and r.get("words")

    def silent(self):
        """It doesn't answer Modbus any more: not once in three times."""
        return not any(self.read(4, 0) for _ in range(3))

    def versions(self):
        """What it says of the ARM and the DSP: HR 9 and 10."""
        r = self.read(3, 9, 2)
        return r and ("%02X" % (r[0] >> 8), "%02X" % (r[1] & 0xFF))

    def until(self, f, ms, what):
        end = self.k.ms + ms
        while not f():
            must(self.k.ms < end and not self.flash.end, "%s. ARM: %s, the DSP's flash refused: %s"
                 % (what, self.flash.end or "runs", self.dsp.log.refused[:3]))
            self.run(200)

    def says(self, arm, dsp, wait=15000):
        end = self.k.ms + wait
        while self.versions() != (arm, dsp):
            must(self.k.ms < end and not self.flash.end, "it says versions %s, not %s" % (self.versions(), (arm, dsp)))
            self.run(500)

    def update(self, function, body, **k):
        """An update frame. The answer: (1 for good or 0 for bad, packet number), or None."""
        r = self.ask(bytes([0, function]) + bytes(10) + body, **k)
        return r and (r[12] & ~0x40, r[13] | r[14] << 8)                                # 0x40: newer 18kPV Apps, to 0x21

    def begin(self, tag, parts):
        # How the real checksum is made isn't known, and nobody checks it against the data. But the same number of packets with the same checksum
        # means "go on where we stopped" to the ARM, so it has to be different for another file.
        self.total = struct.pack("<HI", len(parts), sum(sum(data) for _, (_, data) in parts))
        self.k.arm.baud = int(os.environ.get("BAUD", M.baud))
        must(self.update(0x21, tag + self.total, wait=20000) == (1, 1), "0x21 refused")

    def packet(self, n, at, data, **k):
        return self.update(0x22, struct.pack("<HBHI", n, 2, len(data) + 4, at) + data, **k)

    def packets(self, parts):
        for n, (at, data) in parts:
            r = self.packet(n, at, data)
            must(r == (1, n), "packet %d (%#x) refused: %s" % (n, at, r))
            self.last = n, (at, data)

    def commit(self):
        self.k.arm.baud = 19200                                                         # the baud rate is the same for the wire to the DSP
        return self.update(0x23, b"\2" + self.total)

    def shift(self, how):
        """Before 0x23: the last packet so many times more, and so many ms. That moves the ARM's tasks against each other."""
        repeats, ms = how
        for _ in range(repeats):
            self.packet(self.last[0], *self.last[1])                                    # refused, but it is work for the ARM all the same
        self.run(ms)

    def gets_through(self, how):
        self.shift(how)
        n = len(self.k.sent)
        must(self.commit()[0] == 1, "0x23 refused")
        self.run(8000)
        sent = bytes(self.k.sent[n:])
        blocks_sent = [sent[m.end()] for m in re.finditer(rb"\0\x22" + bytes(10), sent) if m.end() < len(sent)]
        return max(blocks_sent, default=0) >= min(5, self.last[0])

    def shifts(self):
        """Which shift() gets the DSP's file through, and which gets stuck at the first blocks. Found out on copies. None: not found."""
        found = {}
        for how in [(0, ms) for ms in range(0, 30, 5)] + [(n, 0) for n in range(1, 17)]:
            back, there = os.pipe()
            if not os.fork():
                os.write(there, b"\1" if attempt(lambda: self.gets_through(how)) == (True, True) else b"\0")
                os._exit(0)
            os.close(there)
            with os.fdopen(back, "rb") as h:
                found.setdefault(h.read(), how)
            os.wait()
            if b"\0" in found and b"\1" in found:
                break
        return found.get(b"\1"), found.get(b"\0")

    def progress(self):
        """IR 213: (chip, stage, percent), or None if there is no update."""
        w = self.read(4, 213)[0] if M.progress else 0
        return (w & 15, w >> 4 & 15, w >> 8 & 127) if w else None


def arm_parts(app):
    return [(M.app.start + i, app[i:i + 768]) for i in range(0, len(app), 768)]


# ---- the runs. Each yields (what, remark) as it goes

def arm_done(u, before, new):
    u.flash.log.check(M.app, range(M.app.start, M.app.stop, ARM_PAGE))
    same(arm_app(u.flash.bytes), new, M.app.start, 1)
    a, b = M.app.start - ARM_BASE, M.app.stop - ARM_BASE
    must((bytes(u.flash.bytes[:a]), bytes(u.flash.bytes[b:])) == (before[:a], before[b:]), "something outside the App changed")


def arm_transfer(u, new, bridge=False):
    """The running App takes the file and resets itself. Returns the flash as it was before."""
    before, u.flash.log = bytes(u.flash.bytes), Journal()
    parts = list(enumerate(arm_parts(new), 1))
    u.begin(M.arm_tag, parts)
    u.packets(parts)
    same(bytes(u.spi.mem[M.staged:M.staged + len(new)]), new, M.staged, 1)
    must(not u.flash.log.erased, "the ARM's flash changed before 0x23")
    must(u.commit()[0] == 1, "0x23 refused")
    u.run(20000)
    must(u.flash.end == "reset", "the App didn't go to the bootloader")
    log, u.flash.log = u.flash.log, Journal()
    pages = {M.marker & -ARM_PAGE} | ({BRIDGE_TAG} if bridge else set())
    must(not log.refused and set(log.erased) == pages and all(a & -ARM_PAGE in pages for a in log.written)
         and bytes(u.flash.bytes[M.marker - ARM_BASE:][:4]) == b"LOCB", "the App did more than set the marker: %s" % log.erased)
    return before


def arm_install(u, before, new, v, dsp_v):
    """The bootloader's part, and then the new version."""
    must(u.arm_restart() == ["reset", "App"], "not one update and one start")
    u.flash.log.erased.pop(M.app.stop, None)                                         # by the new App, already running
    for a in range(M.app.stop, ARM_BASE + ARM_SIZE):
        u.flash.log.written.pop(a, None)
    arm_done(u, before[:M.app.stop - ARM_BASE] + bytes(u.flash.bytes[M.app.stop - ARM_BASE:]), new)
    u.says(v, dsp_v)


def arm_runs(path):
    old_v, v, dsp_v = version("arm", previous("arm", path)), version("arm", path), version("dsp", partner("arm", path))
    new, whole = arm_app(arm_file(path)), arm_file(path)
    for at, tag in M.tags.items():
        must(whole[at - ARM_BASE:at - ARM_BASE + 4] == tag, "not an App for the %s: no %s at %#x" % (M.name, tag.decode(), at))
    parts = list(enumerate(arm_parts(new), 1))
    u = Unit(arm_unit(previous("arm", path)), dsp_file(partner("arm", path)))
    u.says(old_v, dsp_v)
    bridge = previous("arm", path) == boot_file() and M.name == "18kpv"

    def untouched(what):
        log, own = u.flash.log, {M.app.stop} | ({BRIDGE_SETTINGS} if bridge else set())
        must(not log.refused and set(log.erased) <= own and all(a & -ARM_PAGE in own for a in log.written),
             "the ARM's flash changed: %s" % [hex(a) for a in log.erased])
        u.says(old_v, dsp_v)
        return what, "still says " + old_v

    u.begin(M.arm_tag, parts)
    u.packets(parts[:10])
    u = u.power_cycle()
    yield untouched("power cut in the transfer")

    tagged = [(at, data) for _, (at, data) in parts if any(at <= t < at + len(data) for t in M.tags)]
    wrong = list(enumerate(((at, data.replace(*M.arm_foreign)) for at, data in tagged), 1))
    u.begin(M.arm_tag, wrong)
    u.packets(wrong)
    must(u.commit()[0] == 0, "a file for another inverter wasn't refused")
    u.run(3000)
    must(not u.flash.end, "it went to the bootloader all the same")
    yield untouched("another inverter's file")

    before = arm_transfer(u, new, bridge)
    ready, staged = bytes(u.flash.bytes), bytes(u.spi.mem)

    def copy():
        c, c.flash, c.spi = object.__new__(Unit), ArmFlash(ready), Spi()
        c.spi.mem[:] = staged
        return c

    for what, cut in ("power cut after one page", 1), ("power cut half-way", len(M.app) // 4):
        c = copy()
        c.flash.cut = cut
        must(arm_boot(c.flash, c.spi) == "power cut", "it ended before the cut")
        must(arm_app(c.flash.bytes) != new, "nothing was left to do")
        c.flash.log = Journal()
        must((arm_boot(c.flash, c.spi), arm_boot(c.flash, c.spi)) == ("reset", "App"), "it didn't start over")
        arm_done(c, before, new)
        yield what, "it starts over by itself"
    c = copy()
    c.flash.deaf = True
    arm_boot(c.flash, c.spi, 15)
    must(c.flash.log.erased, "it never came to the erase")
    yield "ignored erase", noticed(lambda: same(arm_app(c.flash.bytes), new, M.app.start, 1))

    arm_install(u, before, new, v, dsp_v)
    yield "upgrade", "%d packets; it said %s, then %s" % (len(parts), old_v, v)

    # Until here the old App took the packets. Now the new one, so that it isn't the last version that can be installed.
    u.begin(M.arm_tag, parts)
    u.packets(parts[:5])
    must(u.packet(6, *parts[5][1], spoil=True, wait=1000) is None, "a damaged packet was answered")
    gap = u.packet(7, *parts[6][1])
    must(gap == ((1, 7) if v in M.gaps else (0, M.wants)), "a packet out of order: %s" % (gap,))
    u.packets(parts[5:10])
    again = u.packet(10, *parts[9][1])                                                  # (0, 11): "I have it, 11 is next"
    must(again == (1, 10) or again == (0, 11) and M.wants == 6 and v not in M.gaps, "a repeated packet: %s" % (again,))
    must(u.commit()[0] == 0, "0x23 wasn't refused with packets missing")
    yield "bad packets", "refused" if v not in M.gaps else "refused, but one may go missing unnoticed (Q138)"
    if is_newest("arm", path):
        new = arm_bumped(new, v)
        before = arm_transfer(u, new)
        arm_install(u, before, new, after(v), dsp_v)
        yield "made-up next version", "it said %s, then %s" % (v, after(v))
        return
    u.begin(M.arm_tag, list(enumerate(tagged, 1)))
    u.packets(enumerate(tagged, 1))                                                     # enough for the App
    must(u.commit()[0] == 1, "0x23 refused")
    u.run(20000)
    must(u.flash.end == "reset" and bytes(u.flash.bytes[M.marker - ARM_BASE:][:4]) == b"LOCB", "it didn't go to the bootloader")
    yield "the next update", "it can start"


def noticed(check):
    try:
        check()
    except Failed as e:
        return "noticed: %s" % e
    raise Failed("a flash that ignores the erase passed")


def dsp_done(u, before, new):
    words = u.dsp.now()
    u.dsp.log.check(M.dsp_app, M.sectors)
    same(packed(M.part(words, M.dsp_app)), packed(M.part(new, M.dsp_app)), M.dsp_app.start, 2)
    must(M.part(words, M.dsp_boot) == M.part(before, M.dsp_boot), "the bootloader changed")


def dsp_runs(path):
    old_v, v, arm_v = version("dsp", previous("dsp", path)), version("dsp", path), version("arm", partner("dsp", path))
    before, new = dsp_file(previous("dsp", path)), dsp_file(path)
    for at in M.dsp_marks:
        must(new[at - M.dsp_start] == 0xAA, "not a DSP image for the %s: no mark at %#x" % (M.name, at))
    name = struct.pack(">2H", *new[M.dsp_name - M.dsp_start:][:2])
    must(name == struct.pack(">2H", *before[M.dsp_name - M.dsp_start:][:2]), "for another DSP than the version before: " + repr(name))
    parts = list(enumerate(blocks(new), 1))
    u = Unit(arm_unit(partner("dsp", path)), before, boots=has_boot(partner("dsp", path)))
    u.says(arm_v, old_v)

    stalls = arm_v < M.stalls

    def send(u, parts=parts):
        """The transfer. If this ARM can get stuck, it also finds out when it does."""
        u.begin(name, parts)
        u.packets(parts)
        must(not u.dsp.log.erased, "the DSP's flash changed before 0x23")
        good, bad = u.shifts() if stalls else ((0, 0), None)
        must(good is not None, "it gets stuck at the first blocks, whatever we do")
        u.good, u.bad, u.switched = good, bad, False

    def start(u, stuck=False):
        u.shift(u.bad if stuck else u.good)
        must(u.commit()[0] == 1, "0x23 refused")

    def by_wire(u):
        """The ARM has given up and passes everything on between dongle and DSP. So the dongle sends the file to the DSP's bootloader itself."""
        u.k.arm.baud = 19200
        must(u.update(0x21, name + u.total) == (1, 1), "the DSP doesn't answer through the ARM")
        u.packets(parts)
        must(u.update(0x23, b"\2" + u.total)[0] == 1, "the DSP refused 0x23")
        u.until(lambda: u.resets, 30000, "the DSP doesn't restart")
        dsp_done(u, before, new)
        w = u.power_cycle()                                                             # it stays a wire until then
        w.says(arm_v, v)

    def rescue():
        start(u, True)
        u.run(8000)                                                                     # reading registers could free it
        end = u.k.ms + 60000
        while not u.silent():
            must(u.k.ms < end, "it isn't stuck, or never gives up")
            u.run(1000)
        by_wire(u)
        return "the ARM gave up and became a wire to the DSP; the file sent again through it is installed (Q146)"

    def finish(u, repeats=False, new=new, v=v):
        """The ARM passes it on, the DSP restarts, and the unit is as it was, with the new version."""
        end = u.k.ms + 600000
        if stalls:
            u.run(8000)                                                                 # reading registers would shift its tasks again
        while not u.resets:
            must(u.k.ms < end and (u.progress() or (2,))[0] == 2, "the ARM gave up: %s, %s" % (u.progress(), u.dsp.log.refused[:3]))
            must(not u.flash.end, "the ARM restarted")
            must(M.progress or not u.silent(), "the ARM gave up. %d blocks written" % len(u.dsp.log.written))
            u.run(1000)
        arm = arm_app(u.flash.bytes)
        u.run(M.linger)
        if u.flash.end == "reset":                                                      # 12000XP 03 to 05 and all 18kPVs restart when the DSP is done
            must(u.arm_restart() == ["App"] and arm_app(u.flash.bytes) == arm, "the ARM didn't just restart")
        must(not u.flash.end, "the ARM stopped: %s" % u.flash.end)
        if stalls and u.silent():                                                       # seen with 0D: it ends as a wire
            log, resets, w = u.dsp.log, u.resets, u.power_cycle()
            u.__dict__.update(w.__dict__)
            u.dsp.log, u.resets, u.switched = log, resets, True
        u.says(arm_v, v)
        dsp_done(u, before, new)
        must(repeats or stalls or not u.dsp.log.repeated, "something was written twice: %s" % list(map(hex, u.dsp.log.repeated))[:3])
        must(u.resets == 1 and u.progress() is None, "it isn't finished: %d resets, IR 213 %s" % (u.resets, u.progress()))

    def clean():
        start(u)
        finish(u)
        again = M.write * sum(u.dsp.log.repeated.values())                                # Q146 can also cost a single answer later on
        said = "%d packets; it said %s, then %s%s" % (len(parts), old_v, v, ", but only after it was switched off and on" if u.switched else "")
        said += ", %d words written twice, the same" % again if again else ""
        u.dsp.log, u.resets = Journal(), 0
        if is_newest("dsp", path):
            made_up = dsp_bumped(new, v, before, old_v)
            send(u, list(enumerate(blocks(made_up), 1)))
            start(u)
            finish(u, new=made_up, v=after(v))
            return said + ", then the made-up " + after(v)
        send(u, list(enumerate([p for _, p in parts if p[0] in M.dsp_app][-3:], 1)))           # blocks for the bootloader aren't written
        start(u)
        u.until(lambda: u.dsp.log.written, 30000, "the new App doesn't let the next update start")
        return said + ". The next update can start"

    def noise(u):
        """Between ARM and DSP: block 20 damaged, a byte of block 40 missing, and nothing back for 3 s from block 60 on. Returns its log."""
        to_dsp, seen, starts = u.k.dsp.send, bytearray(), []

        def send(data):
            for b in data:
                seen.append(b)
                if seen.endswith(b"\0\x22" + bytes(10)):
                    starts.append(len(seen))
                    if len(starts) == 60:
                        u.k.to_arm, u.quiet_until = False, u.k.ms + 3000
                at = len(seen) - (starts or [0])[-1]
                if at == 200 and len(starts) == 20:
                    b ^= 4
                if not (at == 300 and len(starts) == 40):
                    to_dsp([b])
            if u.k.ms > u.quiet_until:
                u.k.to_arm = True
        u.quiet_until, u.k.dsp.send = 0, send
        return starts

    def power_cut():
        start(u)
        u.until(lambda: sum(u.dsp.log.written.values()) * M.write >= len(M.dsp_app) // 4, 120000, "a quarter isn't written in 2 minutes")
        w = u.power_cycle()
        half = w.dsp.words
        w.run(3000)
        must(w.k.dsp.reg("PC") not in M.dsp_app and dsp_link.DSP_SOF not in bytes(b for _, b in w.k.dsp.tx), "it starts a part of an App")
        must(w.versions()[0] == arm_v, "the ARM isn't there any more")
        must(M.resumes or w.dsp.now() == half, "the flash changed by itself")
        if not M.resumes:
            send(w)
            start(w)
        w.total = u.total
        blocks_sent = noise(w)
        if stalls:                                                                      # the moment isn't ours to choose here
            ok, why = attempt(lambda: finish(w, True))
            if ok:
                return "it goes on by itself"
            must("the ARM gave up" in why, why)
            w.k.dsp.send, w.k.to_arm = type(w.k.dsp).send.__get__(w.k.dsp), True
            by_wire(w)
            return "it starts over by itself and gets stuck; the file sent again through the ARM is installed (Q146)"
        finish(w, True)
        must(len(blocks_sent) >= len(parts) + 3, "nothing was sent again")
        return ("%s. With noise: %d blocks sent again, %d words written twice, the same"
                % ("it starts over by itself" if M.resumes else "the DSP waits, and takes the file sent again", len(blocks_sent) - len(parts), M.write * sum(w.dsp.log.repeated.values())))

    def ignored_erase():
        u.dsp.deaf = True
        start(u)
        u.until(lambda: u.dsp.log.erased, 30000, "the erase never comes")
        u.run(5000)
        text = noticed(lambda: same(packed(M.part(u.dsp.now(), M.dsp_app)), packed(M.part(new, M.dsp_app)), M.dsp_app.start, 2))
        return text + (", by the ARM too" if not u.resets else "")

    send(u)
    yield "transfer", "the ARM has it, the DSP still runs " + old_v
    runs = {"upgrade": clean, "power cut, then noise": power_cut, "ignored erase": ignored_erase}
    if u.bad is not None:
        runs["stuck start"] = rescue
    yield from on_copies(runs)


CORES = multiprocessing.BoundedSemaphore(os.cpu_count() or 1)


def on_copies(runs):
    """Each run in a process of its own, with a copy of everything as it is now."""
    pipes = []
    for what, f in runs.items():
        back, there = os.pipe()
        if not os.fork():
            with CORES:
                os.write(there, json.dumps(attempt(f)).encode())
            os._exit(0)
        os.close(there)
        pipes.append((what, back))
    CORES.release()
    for what, back in pipes:
        with os.fdopen(back) as h:
            text = h.read()
        os.wait()
        ok, remark = json.loads(text) if text else (False, "the process died")
        yield what, remark if ok else Failed(remark)
    CORES.acquire()


def attempt(f):
    try:
        return True, f() or ""
    except Exception as e:                                                              # also a crash of the emulated chip
        at = traceback.extract_tb(e.__traceback__)
        return False, "%s: %s (line %d)" % (type(e).__name__, e, [t.lineno for t in at if t.filename == __file__][-1])


# ---- both

def version(chip, path):
    m = re.search(M.names[chip], os.path.basename(path))
    must(m, "no %s %s version in the name %s" % (M.name, chip.upper(), os.path.basename(path)))
    return m[1]


def partner(chip, path):
    """The other chip's file from the same release, or else the nearest one."""
    me = "arm dsp".split().index(chip)
    v = int(version(chip, path), 16)
    release = min(M.releases, key=lambda r: (abs(int(r[me], 16) - v), r))
    return bench_file("dsp" if chip == "arm" else "arm", release[1 - me])


def one(job):
    """All runs of a file: [(what, passed, remark, seconds)]"""
    global M
    model, chip, path = job
    M = MODELS[model]
    out, t, runs = [], time.time(), {"arm": arm_runs, "dsp": dsp_runs}[chip](path)
    with CORES:
        while True:
            ok, r = attempt(lambda: next(runs, "end"))
            if r == "end":
                return out
            if not ok:
                return out + [("stopped", False, r, time.time() - t)]
            what, remark = r
            out.append((what, not isinstance(remark, Failed), str(remark), time.time() - t))


def fingerprint(path=os.path.abspath(__file__)):
    """This script without comments, docstrings and layout."""
    with open(path, "rb") as h:
        source, out, start = h.read(), [], True
    quiet = tokenize.COMMENT, tokenize.NL, tokenize.ENCODING, tokenize.INDENT, tokenize.DEDENT, tokenize.NEWLINE
    for t in tokenize.tokenize(io.BytesIO(source).readline):
        if t.type not in quiet and not (start and t.type == tokenize.STRING):
            out.append(t.string)
        if t.type not in (tokenize.COMMENT, tokenize.NL):
            start = t.type in (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENCODING)
    return hashlib.sha256("\0".join(out).encode()).hexdigest()[:16]


def sha(path):
    with open(path, "rb") as h:
        return hashlib.sha256(h.read()).hexdigest()


def record():
    if not os.path.exists(RECORD):
        return {}
    with open(RECORD, encoding="utf-8") as h:
        return json.load(h)


def state(path, known, test):
    e = known.get(sha(path))
    return "not run" if not e else "accepted %s" % e["date"] if e["test"] == test else "accepted by an older test: run it again"


def main():
    global M
    model = os.environ.get("MODEL", "12000xp")
    if model not in MODELS:
        sys.exit("MODEL: %s, not %s" % (" or ".join(MODELS), model))
    M, wanted = MODELS[model], []
    for c in "arm", "dsp":
        asked = os.environ.get(c.upper(), "")
        for v in versions(c) if asked == "all" else filter(None, asked.split(",")):
            wanted.append((c, v if os.path.exists(v) else bench_file(c, v)))
    known, test = record(), fingerprint()
    if not wanted:
        for M in MODELS.values():
            print(M.name)
            for c, v in [(c, v) for c in ("arm", "dsp") for v in versions(c)]:
                path = bench_file(c, v)
                print("  %s %s  %-45s %s" % (c.upper(), v, os.path.basename(path), state(path, known, test)))
        print("\nRun one with  make test-upgrade ARM=07  or  DSP=09, for other models with  MODEL=18kpv  or  6000xp  too")
        return 0
    todo = []
    for c, path in wanted:
        if not os.path.exists(path):
            sys.exit("no file " + path)
        s = state(path, known, test)
        if s.startswith("accepted 2") and not os.environ.get("FORCE"):
            print("%s: %s. FORCE=1 runs it again" % (os.path.basename(path), s))
        else:
            todo.append((c, path))
    if not todo:
        return 0
    why = dsp_link.available(bench_file("arm", M.releases[-1][0]), any_dsp())
    if why:
        sys.exit("can't run: " + why)
    dsp_link._native(M.dsp_class.NATIVE, M.dsp_class.STATE)                             # compile it once, before the processes start
    good = {}
    with concurrent.futures.ProcessPoolExecutor(min(len(todo), os.cpu_count()), multiprocessing.get_context("fork")) as pool:
        for (c, path), runs in zip(todo, pool.map(one, [(model, *job) for job in todo])):
            name, key = os.path.basename(path), sha(path)
            print("%s %s  %s" % (c.upper(), version(c, path), name))
            for what, ok, remark, t in runs:
                print("  %-4s %-26s %4.0f s  %s" % ("ok" if ok else "FAIL", what, t, remark))
            good[path] = all(r[1] for r in runs) and runs[-1][0] != "stopped"
            if good[path]:
                known[key] = {"file": name, "model": model, "chip": c, "version": version(c, path), "from": os.path.basename(previous(c, path)),
                              "date": time.strftime("%Y-%m-%d", time.gmtime()), "test": test}
            elif known.pop(key, None):
                print("  no longer accepted")
            print("  accepted" if good[path] else "  NOT ACCEPTED", flush=True)
    with open(RECORD, "w", encoding="utf-8") as h:
        json.dump(dict(sorted(known.items(), key=lambda e: (e[1].get("model", ""), e[1]["chip"], e[1]["version"], e[1]["file"]))), h, indent=1)
        h.write("\n")
    return 0 if all(good.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
