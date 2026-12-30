#!/usr/bin/env python3
"""The 12000XP's ARM and DSP, both booted from reset, talking over their serial link (ARM USART2 <-> DSP SCI-B).

    python3 tools/dsp_link.py boot                    # the DSP alone: its telemetry frames
    python3 tools/dsp_link.py link                    # both: frames each way, and the DSP version in HR 10
    python3 tools/dsp_link.py setting HR V1 V2        # write HR over Modbus, list the DSP words that follow it

Images: the DSP's CEAA-xx09 (tools/dsp_hex2bin.py) and the ARM's ceaa-07xx, both proprietary. DSP_IMAGE and ARM_IMAGE name the
flat files; the defaults are in reference/, made with
    python3 tools/dsp_hex2bin.py CEAA-xx09_vE_260113.hex reference/CEAA-xx09_vE_260113.bin        and        make factory
Needs Unicorn with the C28x core (tools/dsp_unicorn/README.md, which also has the limits).

Nothing is called directly: each side runs its own start-up, scheduler, interrupt handlers and frame code. The models here are only
what the DSP waits for: clock status, CAN RAM init, CPU timer 2 (its 1 ms tick) and SCI-B. No ADC, PWM, DMA, CLA or CAN traffic, so
measurements are 0 and the fast control loops don't run. A DSP millisecond is `tick` instructions, fewer than on the chip by default:
order and rough timing are right, code speed is not.
"""
import collections
import os
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
try:
    from unicorn import Uc, UcError, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
except ImportError:                             # available() says so
    pass

DSP_IMAGE = os.environ.get("DSP_IMAGE", os.path.join(ROOT, "reference", "CEAA-xx09_vE_260113.bin"))
ARM_IMAGE = os.environ.get("ARM_IMAGE", os.path.join(ROOT, "reference", "ceaa-07xx_vE_260214.bin"))
FLASH, STACK, NOWHERE = 0x80000, 0x400, 0x3FFFFE
# The bootloader starts the App at 0x90008 only if both words are 0xAA. The image has the first; the second is blank in it,
# presumably written when an update finishes, so a unit in use must have it.
APP_MARKS = 0x90000, 0x9FFF8
SCIB, PIEIER9, INT9_VECTORS = 0x7210, 0xCF2, 0xDC0
TCR2, INT14, INT9 = 0xC14, 1 << 13, 1 << 8
SLICES = 4                                      # per ms; a byte takes two (0.5 ms, 0.52 at 19200 baud)
ARM_SOF, DSP_SOF = b"\x41\x01\x00\x36", b"\x49\x01\x00\x36"
FRAME = 0x3C                                    # bytes, with the CRC (high byte first)
DSP_RXBUF = 0xAD00                              # the DSP's copy of the ARM's frame, one byte per word


def available():
    """Why this can't run here, or None."""
    try:
        import unicorn.c28x_const                                                       # noqa: F401
    except ImportError:
        return "needs Unicorn with the C28x core (tools/dsp_unicorn)"
    for p in (DSP_IMAGE, ARM_IMAGE):
        if not os.path.exists(p):
            return "no image " + p
    return None


class Dsp:
    """One DSP. step() runs 1 ms; bytes put in `rx` arrive on SCI-B, sent ones are in `tx` as (ms, byte)."""

    def __init__(self, image=DSP_IMAGE, tick=30000):
        from unicorn import UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN
        import unicorn.c28x_const as c
        self.c, self.tick = c, tick
        self.ms, self.ticks, self.rx, self.tx = 0, 0, collections.deque(), []
        self.xtal, self.sending, self.wait, self.have, self.byte = 0, 0, 0, False, 0
        self.tx_irq = self.rx_irq = False
        u = self.uc = Uc(UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN)
        u.mem_map(0, 2 * 0xC0000)
        with open(image, "rb") as h:
            u.mem_write(2 * FLASH, h.read())
        for a in APP_MARKS:
            self.w(a, 0xAA)
        u.reg_write(c.UC_C28X_REG_SP, STACK)
        u.reg_write(c.UC_C28X_REG_PC, FLASH)
        self.on_read(0x5D230, self._xtal)                                               # X1CNT: cleared, then counts to 0x7FF
        self.on_write(0x5D231, lambda v: setattr(self, "xtal", -0x100) if v & 1 else None)
        self.on_read(0x5D216, lambda: self.w(0x5D216, 1))                               # PLL locked
        self.on_read(0x5E714, lambda: self.w(0x5E714, 2))                               # clock comparator: done, no error
        self.on_read(0x48040, lambda: self.w(0x48040, 0x25, 0))                         # CAN-A RAM init done
        self.on_read(SCIB + 4, lambda: self.w(SCIB + 4, self.r(SCIB + 4) & 3 | (0 if self.sending else 0xC0)))
        self.on_read(SCIB + 5, lambda: self.w(SCIB + 5, 0x40 if self.have else 0))
        self.on_read(SCIB + 7, self._take)
        self.on_write(SCIB + 9, self._send)

    # ---- memory, by word address
    def w(self, addr, *words):
        self.uc.mem_write(2 * addr, struct.pack("<%dH" % len(words), *words))

    def r(self, addr, n=None):
        v = struct.unpack("<%dH" % (n or 1), self.uc.mem_read(2 * addr, 2 * (n or 1)))
        return v if n else v[0]

    def reg(self, name):
        return self.uc.reg_read(getattr(self.c, "UC_C28X_REG_" + name))

    def on_read(self, addr, f):
        self.uc.hook_add(UC_HOOK_MEM_READ, lambda *_: f(), begin=2 * addr, end=2 * addr + 1)

    def on_write(self, addr, f):
        self.uc.hook_add(UC_HOOK_MEM_WRITE, lambda _u, _t, _a, _s, v, _d: f(v), begin=2 * addr, end=2 * addr + 1)

    # ---- peripherals
    def _xtal(self):
        self.xtal = min(0x7FF, self.xtal + 0x100)
        self.w(0x5D230, self.xtal, 0)

    def _take(self):
        self.w(SCIB + 7, self.byte)
        self.have = False

    def _send(self, v):
        self.tx.append((self.ms, v & 0xFF))
        self.sending = 2

    def _raise(self, bits):
        self.uc.reg_write(self.c.UC_C28X_REG_IFR, self.reg("IFR") | bits)

    def _int9(self, channel):
        """Raise SCI-B's receive (3) or transmit (4) interrupt, if it is enabled and the last one was taken."""
        if not self.r(PIEIER9) >> (channel - 1) & 1 or self.reg("IFR") & INT9:
            return False
        self.uc.reg_write(self.c.UC_C28X_REG_PIEVECT, INT9_VECTORS + 2 * (channel - 1))
        self._raise(INT9)
        return True

    def step(self):
        self.ms += 1
        if self.r(TCR2) & 0x4000:                                                       # timer 2's interrupt is on
            self._raise(INT14)
            self.ticks += 1
        for _ in range(SLICES):
            if self.sending:
                self.sending -= 1
                self.tx_irq = not self.sending
            if self.wait:
                self.wait -= 1
            if self.rx and not self.have and not self.wait:
                self.byte, self.have, self.wait, self.rx_irq = self.rx.popleft(), True, 2, True
            # one of the two at a time: they share INT9
            if self.rx_irq and self._int9(3):
                self.rx_irq = False
            elif self.tx_irq and self.r(SCIB + 4) & 1 and self._int9(4):
                self.tx_irq = False
            try:
                self.uc.emu_start(2 * self.reg("PC"), 2 * NOWHERE, count=self.tick // SLICES)
            except UcError as e:
                raise RuntimeError("DSP stopped at %#x (called from %#x): %s" % (self.reg("PC"), self.reg("RPC"), e)) from e


class Link:
    """ARM and DSP on one clock. to_dsp / to_arm: which directions of the wire are connected."""

    def __init__(self, to_dsp=True, to_arm=True):
        import modbus_wire
        self.mw = modbus_wire
        self.arm = modbus_wire.Wire("12000xp", ticks=500, path=ARM_IMAGE)
        self.dsp, self.to_dsp, self.to_arm = Dsp(), to_dsp, to_arm
        self.port, self.sent, self.seen = self.arm.ports["usart2"], [], 0

    def run(self, ms):
        end = self.dsp.ms + ms
        while self.dsp.ms < end:
            t = self.arm.ticks
            self.arm.run(2)
            new = [b for _, b in self.port.tx]
            self.port.tx.clear()
            self.sent += new
            if self.to_dsp:
                self.dsp.rx.extend(new)
            for _ in range(self.arm.ticks - t):
                self.dsp.step()
            if self.to_arm:
                self.port.rx += [b for _, b in self.dsp.tx[self.seen:]]
            self.seen = len(self.dsp.tx)

    def ask(self, request, wait=400):
        """A Modbus request at the dongle's port, while both keep running."""
        p = self.arm.ports["usart3"]
        p.tx.clear()
        self.arm.send(request, "usart3")
        for _ in range(wait // 6):
            self.run(6)
            if p.tx and self.arm.ticks - p.tx[-1][0] > 12:
                break
        return self.mw.parse(self.arm.heard("usart3"))

    def read(self, func, reg, n=1):
        r = self.ask(self.mw.req(func, reg, n))
        return r.get("words") if r else None

    def write(self, reg, value):
        r = self.ask(self.mw.req(6, reg, value))
        return bool(r) and r.get("value") == value


def frames(data, sof):
    """The complete frames in a byte stream whose CRC is right."""
    import modbus_wire
    data, out, i = bytes(data), [], 0
    while (i := data.find(sof, i)) >= 0:
        f = data[i:i + FRAME]
        if len(f) == FRAME and modbus_wire.crc(f[:-2]) == f[:-3:-1]:
            out.append(f)
            i += FRAME
        else:
            i += 1
    return out


def followers(link, reg, values, settle=1300):
    """Write each value and let it settle. Returns {DSP word: its values} for the RAM words that hold each value or a fixed multiple
    of it, and {(block, offset): its values} for the bytes of the ARM's frames that differ between the values."""
    seen, sent = [], []
    for v in values:
        if not link.write(reg, v):
            raise RuntimeError("HR %d = %d was refused" % (reg, v))
        link.run(150)
        start = len(link.sent)
        link.run(settle)
        sent.append({f[0x14]: f[:-2] for f in frames(link.sent[start:], ARM_SOF)})
        looks = []
        for _ in range(3):
            looks.append(link.dsp.r(0, 0x800) + link.dsp.r(0x8000, 0x8000))
            link.run(40)
        seen.append(looks)
    out = {}
    for i in range(len(seen[0][0])):
        got = [{s[i] for s in looks} for looks in seen]
        if all(len(g) == 1 for g in got):
            g = [x.pop() for x in got]
            k = g[0] // values[0] if values[0] else 0
            a = i if i < 0x800 else i + 0x7800
            if k and all(x == k * v for x, v in zip(g, values)) and not DSP_RXBUF <= a < DSP_RXBUF + 0x40:
                out[a] = g
    moved = {(b, i): [f[b][i] for f in sent] for b in set.intersection(*map(set, sent)) for i in range(FRAME - 2)
             if len({f[b][i] for f in sent}) > 1}
    return out, moved


def main(a):
    why = available()
    if why:
        sys.exit(why)
    t = time.time()
    if a == ["boot"]:
        d = Dsp()
        while d.ms < 2500:
            d.step()
        f = frames([b for _, b in d.tx], DSP_SOF)
        print("%d ms, %d ticks, %d good frames, tags %s" % (d.ms, d.ticks, len(f), sorted({x[0x14] for x in f})))
    elif a == ["link"]:
        k = Link()
        k.run(2500)
        for name, data, sof in (("ARM -> DSP", k.sent, ARM_SOF), ("DSP -> ARM", [b for _, b in k.dsp.tx], DSP_SOF)):
            f = frames(data, sof)
            print("%s: %d good frames, blocks %s" % (name, len(f), sorted({x[0x14] for x in f})))
        print("HR 7-10:", ["%#06x" % x for x in k.read(3, 7, 4)])
    elif len(a) >= 4 and a[0] == "setting":
        k = Link()
        k.run(1200)
        v = [int(x) for x in a[2:]]
        got, moved = followers(k, int(a[1]), v)
        print("HR %s = %s:" % (a[1], v), ", ".join("%#x = %s" % x for x in got.items()) or "no DSP word follows it")
        print("blocks the ARM sent:", sorted({x[0x14] for x in frames(k.sent, ARM_SOF)}))
        print("frame bytes that changed (block 9 changes by itself):", ", ".join("%d@%#x = %s" % (*x, y) for x, y in sorted(moved.items())) or "none")
    else:
        sys.exit(__doc__)
    print("%.0f s" % (time.time() - t))


if __name__ == "__main__":
    main(sys.argv[1:])
