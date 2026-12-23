#!/usr/bin/env python3
"""
A fake **AFCI board** on the factory image's UART4 (`0x40004c00`), for the
arm_sim harness.

On the 12000XP the ARM is the Modbus-RTU *master* on UART4 when the AFCI mode bit
(`0x2000c869` bit 0, the low bit of HR 1) is set and PV arc detection is on
(HR 179 bit 12): every third task tick the UART4 task `sub_0803dd04` sends a
standard RTU read (`01 03 start 0004 CRC`, start = 0, 5 or 12) and parses the
4-word reply into the IR 140-152 block (`0x2000d6d0`), see
docs/wiring/ARM-UART5-dongle/topics/arc-fault.md and docs/wiring/ARM-UART4-open.md.

`AfciBoard` plays the board: it captures the requests the firmware transmits,
and answers each with the registers it holds (`board.regs[addr]`). Like the
masters in arm_sim_modbus.py it only hooks the UART's SR/DR and pends the UART4
IRQ, so every byte goes through the firmware's own TX/RX ISR, its frame-silence
detector, CRC check and parser. It does not modify tools/arm_sim.py.

The sim must already be booted with the RTOS engine running (e.g. construct
`arm_sim_modbus.ModbusDsp(sim)` first, as the other factory tests do); then
`AfciBoard(sim)` installs its hooks and `board.pump(insn)` runs the sim while
answering polls. Factory-only: our firmware has no AFCI master yet.
"""
import struct
from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE

UART4_BASE = 0x40004c00
UART4_VEC  = 16 + 52
SR_RXNE    = 1 << 5
CR1_RXNEIE = 1 << 5
CR1_TXEIE  = 1 << 7
_CHUNK     = 40_000


def crc16(buf):
    crc = 0xFFFF
    for b in buf:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if (crc & 1) else (crc >> 1)
    return crc


def rtu(body):
    """Append the Modbus-RTU CRC (low byte first) to `body`."""
    c = crc16(body)
    return bytes(body) + bytes([c & 0xFF, c >> 8])


class AfciBoard:
    """The AFCI board as a Modbus-RTU slave on UART4. `regs` maps board register
    address -> u16 (default 0). `requests` logs every (func, start, count) the
    firmware asked for; `answered` counts replies sent. Set `silent = True` to
    stop answering (link loss)."""

    def __init__(self, sim, addr=1):
        self.sim = sim
        self.addr = addr
        self.regs = {}
        self.requests = []
        self.answered = 0
        self.silent = False
        self._tx = bytearray()
        self._rx = []
        self.sr, self.dr, self.cr1 = UART4_BASE, UART4_BASE + 4, UART4_BASE + 0x0C
        self._install_hooks()

    def set_block(self, start, values):
        for i, v in enumerate(values):
            self.regs[start + i] = v & 0xFFFF

    def _install_hooks(self):
        uc = self.sim.uc

        def on_sr_read(uc, access, addr, size, value, ud):
            if self._rx:
                cur = struct.unpack("<I", uc.mem_read(self.sr, 4))[0]
                uc.mem_write(self.sr, struct.pack("<I", cur | SR_RXNE))
            return True

        def on_dr_read(uc, access, addr, size, value, ud):
            if self._rx:
                uc.mem_write(self.dr, struct.pack("<I", self._rx.pop(0)))
                if self._rx and (self.sim.r32(self.cr1) & CR1_RXNEIE):
                    self.sim.pend_irq(UART4_VEC)
            return True

        def on_dr_write(uc, access, addr, size, value, ud):
            self._tx.append(value & 0xFF)
            if self.sim.r32(self.cr1) & CR1_TXEIE:
                self.sim.pend_irq(UART4_VEC)
            self._maybe_answer()
            return True

        uc.hook_add(UC_HOOK_MEM_READ,  on_sr_read,  begin=self.sr, end=self.sr + 4)
        uc.hook_add(UC_HOOK_MEM_READ,  on_dr_read,  begin=self.dr, end=self.dr + 4)
        uc.hook_add(UC_HOOK_MEM_WRITE, on_dr_write, begin=self.dr, end=self.dr + 4)

    def _maybe_answer(self):
        # A read request is 8 bytes: addr func startHi startLo cntHi cntLo CRC.
        if len(self._tx) < 8:
            return
        f = bytes(self._tx[-8:])
        if crc16(f[:6]) != (f[6] | (f[7] << 8)) or f[1] not in (3, 4):
            return
        self._tx = bytearray()
        start, count = struct.unpack(">HH", f[2:6])
        self.requests.append((f[1], start, count))
        if self.silent or f[0] != self.addr:
            return
        data = b"".join(struct.pack(">H", self.regs.get(start + i, 0)) for i in range(count))
        self._rx = list(rtu(bytes([self.addr, f[1], 2 * count]) + data))
        self.answered += 1

    def pump_until(self, cond, max_insn, step=2_000_000):
        """pump() in `step` slices until `cond()` is true; returns whether it was."""
        left = max_insn
        while left > 0:
            if cond():
                return True
            self.pump(step)
            left -= step
        return cond()

    def pump(self, insn):
        """Run the sim for about `insn` instructions, delivering the UART4 IRQ while
        a reply byte waits or the firmware is transmitting."""
        left = insn
        while left > 0:
            cr1 = self.sim.r32(self.cr1)
            if (cr1 & CR1_RXNEIE and self._rx) or (cr1 & CR1_TXEIE):
                self.sim.pend_irq(UART4_VEC)
            self.sim.run(_CHUNK)
            left -= _CHUNK
