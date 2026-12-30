#!/usr/bin/env python3
"""Acceptance of a vendor's firmware file: the factory bootloader puts it into the chip's flash, and it starts. Run by hand, once per file.

    make test-upgrade                           # what is accepted, and what still has to run
    make test-upgrade ARM=07 DSP=09             # run these 12000XP files, by version or path, unless they are accepted already
    make test-upgrade DSP=08,09                 # several; "all" for every version we have
    make test-upgrade DSP=09 FORCE=1            # run it anyway

A file that passes goes into accepted_upgrades.json, by its SHA-256. It has to run again only if this script changes; comments and layout don't
count. A change to the emulators (tools/) doesn't either: use FORCE=1 after a big one. Needs the vendor's files in ../lxp-factory and Unicorn with
the C28x core (tools/dsp_unicorn/README.md). Unlike the other tests it fails, not skips, without them. docs/43 has the background.

What makes a pass mean something:
  - one run starts from the version before it, whole and working: the unit says the old version over Modbus, is updated, and says the new one;
  - another starts from the inverse of the new image, so that every bit is wrong until the bootloader erases and writes it. What two versions have
    in common would prove nothing in the first run;
  - the flash models refuse what the chips refuse, and count every erase and write, also those outside the App;
  - the vendor's file is the only source of the expected contents;
  - a flash that ignores the erase, and so keeps the old version, must be noticed.

Not covered: how the running App receives a file and hands over. We put the ARM's image into the SPI flash and set its marker, as the App would,
and speak to the DSP's bootloader in the ARM's place. Voltage, timing and wear aren't modelled, nor is the unlocking of the DSP's flash.
"""
import collections
import concurrent.futures
import ctypes
import hashlib
import io
import json
import os
import re
import struct
import sys
import tempfile
import time
import tokenize

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import arm_sim                                                                          # noqa: E402
import bench                                                                            # noqa: E402
import dsp_link                                                                         # noqa: E402
from modbus_wire import crc                                                             # noqa: E402

RECORD = os.path.join(HERE, "accepted_upgrades.json")
RELEASES = ("03", "04"), ("04", "05"), ("05", "07"), ("06", "08"), ("07", "09")         # ARM and DSP versions that belong together
ARM_BOOT = "05"                                 # the only 12000XP file with the ARM's bootloader


class Failed(AssertionError):
    pass


def must(right, what):
    if not right:
        raise Failed(what)


class Journal:
    """What happened to a flash: erases of each page or bank, writes of each smallest unit (by address), and what the chip would have refused."""

    def __init__(self):
        self.erased, self.written, self.refused = collections.Counter(), collections.Counter(), []

    def check(self, app, page):
        """`app`: the range of addresses that may change, `page`: the size of what one erase clears."""
        must(not self.refused, "refused by the flash: %s" % self.refused[:3])
        outside = [hex(a) for a in [*self.erased, *self.written] if a not in app]
        must(not outside, "changed outside the App: %s" % outside[:3])
        odd = [hex(a) for a in range(app.start, app.stop, page) if self.erased[a] != 1]
        must(not odd, "not erased exactly once: %s" % odd[:3])
        twice = [hex(a) for a, n in self.written.items() if n > 1]
        must(not twice, "written more than once: %s" % twice[:3])


def same(got, want, base, unit):
    """Every address is right. unit: bytes per address."""
    wrong = [base + i // unit for i in range(len(want)) if got[i] != want[i]] if got != want else []
    must(len(got) == len(want) and not wrong, "%d wrong bytes, first at %#x" % (len(wrong), wrong[0] if wrong else 0))


def versions(chip):
    return [v for v in ("%02X" % n for n in range(1, 0x100)) if os.path.exists(bench.firmware(chip, v))]


def previous(chip, path):
    """The file of the version before this one. The oldest has none: it gets the next one, so that is a downgrade."""
    v, known = version(chip, path), versions(chip)
    older = [k for k in known if int(k, 16) < int(v, 16)]
    return bench.firmware(chip, older[-1] if older else [k for k in known if k != v][0])


def inverse(data):
    return bytes(b ^ 0xFF for b in data)


# ---- the ARM: STM32F103-class, 2 KB pages, written 16 bits at a time

ARM_BASE, ARM_SIZE, ARM_PAGE, ARM_APP = 0x08000000, 0x80000, 0x800, range(0x08005000, 0x0807F800)
MARKER, STAGED = 0x08031800, 0x700000           # "LOCB": the image is ready in the SPI flash, at this offset
TAGS = {0x08005800: b"SNEC", 0x0807F7FC: b"SNEC", MARKER: b"NOTB"}                      # the bootloader starts no App without them
FPEC = 0x40022000
IDLE = 0x080008BC                               # the top of the bootloader's main loop. In between it needs no timer interrupt


class Arm:
    """The ARM with `flash` in it, running from reset. staged: what the SPI flash holds for the bootloader.
    cut: pull the plug after so many erases and writes. deaf: ignore erases."""

    def __init__(self, flash, staged=b"", cut=None, deaf=False):
        import unicorn as U
        from unicorn import arm_const as R
        self.U, self.R, self.cut, self.deaf, self.log, self.end = U, R, cut, deaf, Journal(), None
        self.flash = (ctypes.c_uint8 * ARM_SIZE).from_buffer_copy(flash)
        sim = self.sim = arm_sim.ArmSim(bytes(flash))
        u = self.u = sim.uc
        u.mem_unmap(ARM_BASE, ARM_SIZE)
        u.mem_map_ptr(ARM_BASE, ARM_SIZE, U.UC_PROT_READ | U.UC_PROT_EXEC, ctypes.addressof(self.flash))
        u.mem_map(0x1FFFF000, 0x1000)                                                   # option bytes: plain memory
        u.mem_write(0x1FFFF000, b"\xff" * 0x1000)
        spi = arm_sim.SpiNorFlash(size=0x800000, jedec=(0xEF, 0x40, 0x17))
        spi.mem[STAGED:STAGED + len(staged)] = staged
        sim.attach_spi_flash(flash=spi)
        self.keys, self.locked, self.cr, self.sr, self.ar, self.n = [], True, 0, 0, 0, 0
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
                    ctypes.memset(ctypes.addressof(self.flash) + page - ARM_BASE, 0xFF, ARM_PAGE)
                self._count()
            if v & 0x40:
                self.sr |= 0x20

    def _store(self, u, _t, addr, n, v, _):
        at = addr - ARM_BASE
        if self.locked or not self.cr & 1 or n != 2 or addr & 1:
            self.log.refused.append("store of %d bytes to %#x" % (n, addr))
        elif self.flash[at] & self.flash[at + 1] != 0xFF and v & 0xFFFF:
            self.sr |= 4
            self.log.refused.append("write to %#x, which isn't erased" % addr)
            if self.deaf:
                self._stop("refused")                                                   # it would try again for ever
        else:
            self.flash[at], self.flash[at + 1] = v & 0xFF, v >> 8 & 0xFF
            self.log.written[addr] += 1
            self.sr |= 0x20
            self._count()
        return True                                                                     # the page is read-only: Unicorn drops the store

    def _count(self):
        self.n += 1
        if self.n == self.cut:
            self._stop("power cut")

    def _reset(self, u, _t, _a, _n, v, _):
        if v >> 16 == 0x5FA and v & 4:
            self._stop("reset")

    def _stop(self, why):
        self.end = why
        self.u.emu_stop()

    def run(self, seconds=60):
        """Until a reset, the power cut, or the App's first instruction; "nothing" if none of those comes in time."""
        sp, pc = struct.unpack_from("<2I", self.flash)
        app = struct.unpack_from("<I", self.flash, ARM_APP.start + 4 - ARM_BASE)[0] & ~1
        if app in ARM_APP:
            self.u.hook_add(self.U.UC_HOOK_CODE, lambda *_: self._stop("App"), begin=app, end=app)
        self.u.reg_write(self.R.UC_ARM_REG_SP, sp)
        # One timer interrupt per pass of the main loop. Stopping anywhere else, by Unicorn's timeout, can repeat a store; its count is slow.
        self.idle, late = False, time.time() + seconds
        self.u.hook_add(self.U.UC_HOOK_CODE, self._loop, begin=IDLE, end=IDLE)
        while not self.end and time.time() < late:
            self.u.emu_start(pc | 1, 0xFFFFFFF0, timeout=int(seconds * 1e6))
            if self.end or not self.idle:
                break
            self.sim._fire_systick()
            pc = IDLE
        return self.end or "nothing"

    def _loop(self, u, *_):
        self.idle = not self.idle                                                       # every other time: it comes here again when it goes on
        if self.idle:
            u.emu_stop()


def arm_flash(path):
    flash = arm_sim.load_flat(path)
    return flash + b"\xff" * (ARM_SIZE - len(flash))


def arm_app(flash):
    return flash[ARM_APP.start - ARM_BASE:ARM_APP.stop - ARM_BASE]


def arm_before(app):
    """The bootloader and this App, as it leaves them for an update: the marker says that an image is ready."""
    flash = bytearray(arm_flash(bench.firmware("arm", ARM_BOOT)))
    flash[ARM_APP.start - ARM_BASE:ARM_APP.stop - ARM_BASE] = app
    flash[MARKER - ARM_BASE:MARKER - ARM_BASE + 4] = b"LOCB"
    return bytes(flash)


def arm_old(path):
    """The version before it, installed: does it run? Returns the flash, ready for the update."""
    old = arm_app(arm_flash(previous("arm", path)))
    before = arm_before(old)
    at = ARM_APP.start - ARM_BASE
    working = before[:at] + old + before[at + len(old):]
    must(Arm(working).run() == "App", "the bootloader doesn't start the old App")
    reports("arm", version("arm", previous("arm", path)), working, partner("arm", path))
    return before


def arm_done(chip, before, new):
    chip.log.check(ARM_APP, ARM_PAGE)
    same(arm_app(bytes(chip.flash)), arm_app(new), ARM_APP.start, 1)
    a, b = ARM_APP.start - ARM_BASE, ARM_APP.stop - ARM_BASE
    must((bytes(chip.flash)[:a], bytes(chip.flash)[b:]) == (before[:a], before[b:]), "something outside the App changed")


def arm_new(path):
    new = arm_flash(path)
    for at, tag in TAGS.items():
        must(new[at - ARM_BASE:at - ARM_BASE + 4] == tag, "not a 12000XP App: no %s at %#x" % (tag.decode(), at))
    return new


def arm_flashed(before, new):
    """The whole update, and then the bootloader starting it."""
    chip = Arm(before, arm_app(new))
    end = chip.run()
    must(end == "reset", "the bootloader didn't finish: %s, %s" % (end, chip.log.refused[:3]))
    arm_done(chip, before, new)
    end = Arm(bytes(chip.flash)).run()
    must(end == "App", "the bootloader doesn't start the new App: " + end)
    return chip


def arm_upgrade(path):
    before, new = arm_old(path), arm_new(path)
    chip = arm_flashed(before, new)
    reports("arm", version("arm", path), bytes(chip.flash), partner("arm", path))
    return moved("arm", path)


def arm_every_bit(path):
    new = arm_new(path)
    chip = arm_flashed(arm_before(inverse(arm_app(new))), new)
    return "%d pages erased, %d bytes written" % (sum(chip.log.erased.values()), 2 * sum(chip.log.written.values()))


def arm_power_cut(path):
    """After the first page, with most of the old App still there, and half-way through. At the next power-up the bootloader starts over by itself."""
    new, before = arm_new(path), arm_before(arm_app(arm_flash(previous("arm", path))))
    for cut in 1, len(ARM_APP) // 4:
        chip = Arm(before, arm_app(new), cut=cut)
        must(chip.run() == "power cut", "it ended before the cut")
        must(arm_app(bytes(chip.flash)) != arm_app(new), "nothing was left to do")
        arm_flashed(bytes(chip.flash), new)


def arm_ignored_erase(path):
    new = arm_new(path)
    chip = Arm(arm_before(arm_app(arm_flash(previous("arm", path)))), arm_app(new), deaf=True)
    chip.run(15)
    must(chip.log.erased, "it never came to the erase")
    try:
        same(arm_app(bytes(chip.flash)), arm_app(new), ARM_APP.start, 1)
    except Failed as e:
        return "noticed: %s" % e
    raise Failed("a flash that ignores the erase passed")


# ---- the DSP: F28003x-class. Addresses count 16-bit words; written 8 words at a time, and the bootloader erases the App's bank at once

DSP_APP, BOOT, WRITE = range(0x90000, 0xA0000), range(0x80000, 0x90000), 8
APP_MARK = 0x9FFF8                              # 0xAA: the App is complete
BLOCK = 0x180                                   # words per 0x22 frame, as in the vendor's files
FMC_RUN, FMC_COMMAND, FMC_ADDRESS, FMC_DATA, FMC_STATUS, FMC_WIDTH = 0x5F95A, 0x5F906, 0x5F888, 0x5F890, 0x5F82A, 0x5FA00
FMC = 0x5F800, 0x5FC00


class DspChip:
    """The DSP with `flash` (words from 0x80000) in it, from reset. deaf: ignore erases."""

    def __init__(self, flash, deaf=False):
        import unicorn as U
        self.log, self.deaf = Journal(), deaf
        d = self.d = dsp_link.Dsp(bench.firmware("dsp", RELEASES[-1][1]), power=False)
        d.w(BOOT.start, *flash)                                                         # in full: Dsp() sets the App's marks
        d.w(FMC_WIDTH, 0x900)                   # bank width 144 bits. Assumed: the flash code refuses every write if this reads 0
        d.uc.mem_protect(2 * 0xC000, 2 * 0x1000, U.UC_PROT_ALL)                         # the flash code runs from RAM
        d.state.tick = 8000                     # code per ms: the bootloader mostly waits for bytes. At 6000 it still works, at 2500 it loses them
        d.uc.hook_add(U.UC_HOOK_MEM_WRITE, self._register, begin=2 * FMC[0], end=2 * FMC[1] - 1)
        d.uc.hook_add(U.UC_HOOK_MEM_WRITE, self._store, begin=2 * BOOT.start, end=2 * DSP_APP.stop - 1)
        d.uc.ctl_flush_tb()
        d.w(APP_MARK, 0xFFFF)                   # stay in the bootloader. How the App gets there isn't known; the first erase takes the mark anyway
        d.run(100)
        d.w(APP_MARK, flash[APP_MARK - BOOT.start])

    def _store(self, _u, _t, addr, *_):
        self.log.refused.append("store to %#x" % (addr // 2))

    def _register(self, _u, _t, addr, _n, v, _):
        if addr // 2 != FMC_RUN or v & 0xFFFF != 0x15:
            return
        d, command = self.d, self.d.r(FMC_COMMAND)
        at = (d.r(FMC_ADDRESS) | d.r(FMC_ADDRESS + 1) << 16) // 2
        if command == 0x10:                                                             # clear status
            d.w(FMC_STATUS, 0)
        elif command == 8 and at in (BOOT.start, DSP_APP.start):                        # erase a bank
            self.log.erased[at] += 1
            if not self.deaf:
                d.w(at, *[0xFFFF] * len(DSP_APP))
        elif command == 2 and at % WRITE == 0 and BOOT.start <= at < DSP_APP.stop:
            if any(w != 0xFFFF for w in d.r(at, WRITE)):
                self.log.refused.append("write to %#x, which isn't erased" % at)
                d.w(FMC_STATUS, 0x30)                                                   # failed, invalid data
            else:
                d.w(at, *d.r(FMC_DATA, WRITE))
                self.log.written[at] += 1
        else:
            self.log.refused.append("command %#x at %#x" % (command, at))
            d.w(FMC_STATUS, 0x10)

    @property
    def flash(self):
        return self.d.r(BOOT.start, len(BOOT) + len(DSP_APP))

    def ask(self, body, wait=3000):
        """Send a frame; the result byte of the reply (1 = done), or None for silence."""
        d, seen = self.d, len(self.d.tx)
        d.send(body + crc(body))
        while wait > 0:
            d.run(10)
            wait -= 0 if d.state.rx_n else 10
            r = bytes(b for _, b in d.tx[seen:])
            if len(r) >= 14 and (r[1] == 0x23 or len(r) >= 17):
                must(r[1] == body[1] and crc(r[:-2]) == r[-2:], "odd reply " + r.hex())
                return r[12]
        return None

    def begin(self, total):
        return self.ask(b"\0\x21" + bytes(10) + b"EDSN" + total)

    def block(self, n, at, words):
        return self.ask(block_frame(n, at, words))

    def commit(self, total):
        return self.ask(b"\0\x23" + bytes(10) + b"\2" + total)

    def session(self, new, skip=()):
        """A whole update. Returns the reply to the commit."""
        parts = blocks(new)
        total = struct.pack("<HI", len(parts), 0x12345678)                              # how the checksum is made isn't known; it isn't checked
        must(self.begin(total) == 1, "0x21 refused")
        for n, (at, words) in enumerate(parts, 1):
            if n not in skip:
                must(self.block(n, at, words) == 1, "block %d (%#x) refused: %s" % (n, at, self.log.refused[:3]))
        return self.commit(total)


def block_frame(n, at, words):
    data = struct.pack(">%dH" % len(words), *words)
    return b"\0\x22" + bytes(10) + struct.pack("<HBHI", n, 2, len(data) + 4, at) + data


def blocks(flash):
    """[(address, words)] without the blank ones, on the grid of each half: a block mustn't reach from the bootloader into the App."""
    out = []
    for half in (BOOT, DSP_APP):
        for at in range(half.start, half.stop, BLOCK):
            words = flash[at - BOOT.start:min(at + BLOCK, half.stop) - BOOT.start]
            if any(w != 0xFFFF for w in words):
                out.append((at, words))
    return out


def dsp_flash(path):
    data = dsp_link.dsp_flash(path)
    words = struct.unpack("<%dH" % (len(data) // 2), data)
    size = len(BOOT) + len(DSP_APP)
    must(len(words) <= size, "longer than the flash")
    return words + (0xFFFF,) * (size - len(words))


def dsp_done(chip, before, new):
    chip.log.check(DSP_APP, len(DSP_APP))
    same(packed(chip.flash[len(BOOT):]), packed(new[len(BOOT):]), DSP_APP.start, 2)
    must(chip.flash[:len(BOOT)] == before[:len(BOOT)], "the bootloader changed")


def in_app(flash):
    """Power up. Does the bootloader start the App? It then sends telemetry; the bootloader is silent."""
    d = dsp_link.Dsp(bench.firmware("dsp", RELEASES[-1][1]))
    d.w(BOOT.start, *flash)
    d.uc.mem_protect(2 * 0xC000, 2 * 0x1000, 7)
    d.uc.ctl_flush_tb()
    d.run(1000)
    return dsp_link.DSP_SOF in bytes(b for _, b in d.tx)


def dsp_new(path):
    new = dsp_flash(path)
    for at, words in ((0x90000, (0xAA,)), (APP_MARK, (0xAA,)), (0x9FFFC, (0x4544, 0x534E))):
        must(new[at - BOOT.start:at - BOOT.start + len(words)] == words, "not a 12000XP DSP image: no mark at %#x" % at)
    return new


def packed(words):
    return struct.pack("<%dH" % len(words), *words)


def dsp_flashed(before, new):
    """The whole update, and then the bootloader starting it. `before` may be running its App: we put it into the bootloader."""
    chip = DspChip(before)
    must(chip.session(new) == 1, "0x23 refused")
    dsp_done(chip, before, new)
    must(in_app(chip.flash), "the bootloader doesn't start the new App")
    return chip


def dsp_upgrade(path):
    old, new = dsp_flash(previous("dsp", path)), dsp_new(path)
    must(in_app(old), "the bootloader doesn't start the old App")
    reports("dsp", version("dsp", previous("dsp", path)), packed(old), partner("dsp", path))
    chip = dsp_flashed(old, new)
    reports("dsp", version("dsp", path), packed(chip.flash), partner("dsp", path))
    return moved("dsp", path)


def dsp_every_bit(path):
    old, new = dsp_flash(previous("dsp", path)), dsp_new(path)
    chip = dsp_flashed(old[:len(BOOT)] + tuple(w ^ 0xFFFF for w in new[len(BOOT):]), new)
    return "%d blocks, %d words written" % (len(blocks(new)), WRITE * sum(chip.log.written.values()))


def dsp_power_cut(path):
    """Half-way through, with a damaged frame before that. The unit stays in the bootloader and takes the update from the start."""
    before, new = dsp_flash(previous("dsp", path)), dsp_new(path)
    parts = blocks(new)
    chip = DspChip(before)
    must(chip.begin(struct.pack("<HI", len(parts), 1)) == 1, "0x21 refused")
    for n, (at, words) in enumerate(parts[:len(parts) // 2], 1):
        if n == len(parts) // 4:
            had, good = sum(chip.log.written.values()), block_frame(n, at, words)
            chip.d.send(good[:100] + bytes([good[100] ^ 1]) + good[101:] + crc(good))
            chip.d.run(1000)
            must(sum(chip.log.written.values()) == had, "a block with a wrong CRC was written")
        must(chip.block(n, at, words) == 1, "block %d refused" % n)
    broken = chip.flash
    must(not in_app(broken), "it starts half an App")
    dsp_flashed(broken, new)


def dsp_ignored_erase(path):
    before, new = dsp_flash(previous("dsp", path)), dsp_new(path)
    chip = DspChip(before, deaf=True)
    must(chip.begin(struct.pack("<HI", len(blocks(new)), 1)) != 1, "the bootloader didn't notice")
    must(chip.log.erased, "it never came to the erase")
    for n, (at, words) in list(enumerate(blocks(new), 1))[::20]:
        chip.block(n, at, words)
    try:
        dsp_done(chip, before, new)
    except Failed as e:
        return "noticed, by the bootloader too: %s" % e
    raise Failed("a flash that ignores the erase passed")


# ---- both

def version(chip, path):
    m = re.search({"arm": r"ceaa-(\w\w)xx", "dsp": r"CEAA-xx(\w\w)"}[chip], os.path.basename(path))
    must(m, "no 12000XP %s version in the name %s" % (chip.upper(), os.path.basename(path)))
    return m[1]


def partner(chip, path):
    """The other chip's file from the same release, or else the nearest one."""
    me = "arm dsp".split().index(chip)
    v = int(version(chip, path), 16)
    release = min(RELEASES, key=lambda r: (abs(int(r[me], 16) - v), r))
    return bench.firmware("dsp" if chip == "arm" else "arm", release[1 - me])


def moved(chip, path):
    return "said version %s, then %s" % (version(chip, previous(chip, path)), version(chip, path))


def reports(chip, v, flash, other):
    """This flash, powered up together with the other chip, says version v over Modbus."""
    with tempfile.TemporaryDirectory() as d:
        image = os.path.join(d, "flash.bin")
        with open(image, "wb") as h:
            h.write(flash)
        k = dsp_link.Link(**{chip: image, "dsp" if chip == "arm" else "arm": other})
        read = lambda: k.read(3, 9, 2)                                                  # noqa: E731
        right = (lambda r: r[0] >> 8 == int(v, 16)) if chip == "arm" else (lambda r: r[1] & 0xFF == int(v, 16))
        if k.until(lambda: right(read()), 10000, 500) is None:
            raise Failed("HR 9 and 10 are %s, not version %s" % ([hex(x) for x in read()], v))


CHECKS = {"arm": (arm_upgrade, arm_every_bit, arm_power_cut, arm_ignored_erase),
          "dsp": (dsp_upgrade, dsp_every_bit, dsp_power_cut, dsp_ignored_erase)}


def one(job):
    chip, name, path = job
    t, f = time.time(), globals()[name]
    try:
        return name, True, f(path) or "", time.time() - t
    except Exception as e:                                                              # also a crash of the emulated chip
        return name, False, "%s: %s" % (type(e).__name__, e), time.time() - t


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
    wanted = []
    for c in "arm", "dsp":
        asked = os.environ.get(c.upper(), "")
        for v in versions(c) if asked == "all" else filter(None, asked.split(",")):
            wanted.append((c, v if os.path.exists(v) else bench.firmware(c, v)))
    known, test = record(), fingerprint()
    if not wanted:
        for c in ("arm", "dsp"):
            for v in versions(c):
                path = bench.firmware(c, v)
                print("%s %s  %-45s %s" % (c.upper(), v, os.path.basename(path), state(path, known, test)))
        print("\nRun one with  make test-upgrade ARM=07  or  DSP=09")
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
    why = dsp_link.available(bench.firmware("arm", ARM_BOOT), bench.firmware("dsp", RELEASES[-1][1]))
    if why:
        sys.exit("can't run: " + why)
    dsp_link._native()                                                                  # compile it once, before the processes start
    jobs, good = [(c, f.__name__, path) for c, path in todo for f in CHECKS[c]], collections.defaultdict(list)
    with concurrent.futures.ProcessPoolExecutor(min(len(jobs), os.cpu_count())) as pool:
        for job, (name, ok, text, t) in zip(jobs, pool.map(one, jobs)):
            good[job[2]].append(ok)
            print("%-4s %s %-18s %5.1f s  %s" % ("ok" if ok else "FAIL", version(job[0], job[2]), name, t, text), flush=True)
    for c, path in todo:
        name, key = os.path.basename(path), sha(path)
        if all(good[path]):
            old = previous(c, path)
            known[key] = {"file": name, "chip": c, "version": version(c, path), "from": os.path.basename(old),
                          "bootloader": os.path.basename(bench.firmware(c, ARM_BOOT) if c == "arm" else old),
                          "date": time.strftime("%Y-%m-%d", time.gmtime()), "test": test}
        elif known.pop(key, None):
            print("no longer accepted: " + name)
        print("%s: %s" % (name, "accepted" if all(good[path]) else "NOT ACCEPTED"))
    with open(RECORD, "w", encoding="utf-8") as h:
        json.dump(dict(sorted(known.items(), key=lambda e: (e[1]["chip"], e[1]["version"]))), h, indent=1)
        h.write("\n")
    return 0 if all(all(g) for g in good.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
