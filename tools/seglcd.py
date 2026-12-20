#!/usr/bin/env python3
"""
seglcd — an emulator model of the 6000XP's segment-LCD driver, for tools/arm_sim.py.

The 6000XP com image (ccaa-xx12xx) drives its front-panel segment LCD through an
**HT1621-class** controller, bit-banged on GPIOB (the same four pins the 12000XP
uses for its graphic TFT, tools/tft.py):

    PB12 = /WR (data latched on the rising edge)   PB13 = DATA
    PB15 = /CS of chip 0   PB14 = /CS of chip 1 (only in the two-chip variant)

Firmware primitives (ccaa-xx12xx): `sub_0800ff0e(level, chip)` drives a chip's /CS,
`sub_0800ff6e(byte, n)` shifts the top n bits MSB-first (the 3-bit ID and commands),
`sub_0800ffc0(addr, n)` shifts the 6-bit address MSB-first, `sub_08010042(data, n)`
shifts data LSB-first (the nibbles), `sub_08010014(cmd, chip)` sends one command
(ID `100` + 9 command bits).

Protocol (HT1621): after /CS falls, a 3-bit ID: `100` = command mode (9-bit commands
follow, repeatable), `101` = write mode (6-bit address, then 4-bit nibbles D0..D3,
the address auto-incrementing), `110` = read (ignored here). The model keeps each
chip's display RAM, one entry per address unit.
A segment is (chip, address, bit).

Two board variants are coded (`sub_08010150`): flag `0x200071a8` bit 16 clear = two chips,
6-bit address, 4-bit writes, 38 shadow entries (classic HT1621, one nibble per entry); set =
one chip, 7-bit address, 8-bit writes, 39 shadow bytes. The address counts nibbles (the
firmware sends shadow index i as address 2i, `sub_0800ffc0`), so an 8-bit write fills two
consecutive nibbles, low nibble first; the model is nibble-addressed either way. ccaa-xx12xx sets the bit itself before testing it, so it always runs
the second variant: that is this model's default. The firmware's own shadow of the panel is
`0x20006f48` (39 bytes; last-sent copy `0x20006f74`); the model is rebuilt from the pins only. Pure model; decodes by edge order, not timing.
"""
from arm_sim import GPIO, R_BSRR, R_BRR
from unicorn import UC_HOOK_MEM_WRITE

GB = GPIO["B"]
PIN_WR, PIN_DATA = 12, 13
PIN_CS = {15: 0, 14: 1}          # pin -> chip


class Ht1621:
    def __init__(self, nchips=2, addr_bits=7, data_bits=4):
        self.ab, self.db = addr_bits, data_bits
        self.ram = [[0] * (1 << addr_bits) for _ in range(nchips)]
        self.wr = 1
        self.data = 0
        self.cs = {p: 1 for p in PIN_CS}
        self.bits = []
        self.chip = None
        self.cmds = []           # (chip, 9-bit command), in order
        self.writes = 0          # nibbles written (a change counter for settling)

    # one CS session's bit stream, decoded incrementally
    def _bit(self, b):
        self.bits.append(b)
        bs = self.bits
        if len(bs) < 3:
            return
        ident = bs[0] << 2 | bs[1] << 1 | bs[2]
        if ident == 0b101:                       # write: address MSB-first, then data units LSB-first
            n = len(bs) - 3
            ab, db = self.ab, self.db
            if n > ab and (n - ab) % db == 0:
                addr = 0
                for x in bs[3:3 + ab]:
                    addr = addr << 1 | x
                k = (n - ab) // db - 1
                unit = bs[3 + ab + db * k: 3 + ab + db * (k + 1)]
                v = sum(b << i for i, b in enumerate(unit))
                a = (addr + k) % len(self.ram[0])
                if self.chip is not None:
                    self.ram[self.chip][a] = v
                    self.writes += 1
        elif ident == 0b100:                     # command(s): 9 bits each
            n = len(bs) - 3
            if n and n % 9 == 0:
                c = 0
                for x in bs[-9:]:
                    c = c << 1 | x
                self.cmds.append((self.chip, c))

    def line(self, pin, level):
        if pin == PIN_WR:
            if level and not self.wr and self.chip is not None:
                self._bit(self.data)
            self.wr = level
        elif pin == PIN_DATA:
            self.data = level
        elif pin in PIN_CS:
            if level == 0 and self.cs[pin] == 1:
                self.chip = PIN_CS[pin]; self.bits = []
            elif level == 1 and self.cs[pin] == 0:
                if self.chip == PIN_CS[pin]:
                    self.chip = None
                self.bits = []
            self.cs[pin] = level

    def apply(self, set_mask, reset_mask):
        # /CS and DATA settle before the /WR edge that samples them
        for pin in (15, 14, PIN_DATA, PIN_WR):
            if (set_mask >> pin) & 1:   self.line(pin, 1)
            if (reset_mask >> pin) & 1: self.line(pin, 0)

    def lit(self):
        """Set of lit segments as (chip, addr, bit)."""
        return {(c, a, b) for c in range(len(self.ram)) for a in range(len(self.ram[c]))
                for b in range(self.db) if (self.ram[c][a] >> b) & 1}

    def byte(self, chip, i):
        """Byte i as the firmware's shadow packs it: nibble 2i low, 2i+1 high."""
        r = self.ram[chip]
        return r[2 * i] | r[2 * i + 1] << 4

    def snapshot(self):
        return [r[:] for r in self.ram]


def attach_seglcd(sim):
    """Attach an Ht1621 to an ArmSim, driven from GPIOB BSRR/BRR/ODR writes."""
    t = Ht1621()
    prev = {"odr": None}

    def hook(uc, access, addr, size, value, ud):
        off = addr - GB
        if off == R_BSRR:
            t.apply(value & 0xFFFF, (value >> 16) & 0xFFFF)
        elif off == R_BRR:
            t.apply(0, value & 0xFFFF)
        elif off == 0x0c:                        # ODR write: diff against the last one
            o = prev["odr"]
            if o is None:
                o = (~value) & 0xFFFF
            t.apply(value & ~o & 0xFFFF, ~value & o & 0xFFFF)
            prev["odr"] = value & 0xFFFF
        return True

    sim.uc.hook_add(UC_HOOK_MEM_WRITE, hook, begin=GB, end=GB + 0x18)
    return t
