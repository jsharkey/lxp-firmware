#!/usr/bin/env python3
"""The XR 60's ARM and DSP (firmware code FCAA), both booted from reset and joined over their serial link. dsp_link.py does this for the
12000XP and explains how it works; the XR 60's board is the 18kPV's in nearly everything, so dsp18k_link.py explains the rest.

    python3 tools/dspxr_link.py                 # on grid, an outage, off grid, the grid's return: what the unit does and measures

Images, in reference/ and private: ARM FCAA-07xx_M3_App_20260713.bin, DSP FCAA-xx09_DSP_260715.bin. No address in here is from an image, so
the other versions run too (06 to 08, 08 to 0B); which belong together: docs/changelog/xr60.md.

What differs from the 18kPV:
  - the battery has about 100 V, so the DSP wants the lower bus at 3 times its voltage, not 6;
  - the inverter's current sensors, the clamps and the DC voltages have other scales (dsp18k_link_native.c, XR60);
  - the link between the two runs at 38400 baud, and the display and the DSP's port need their real speed (modbus_wire.py, SPEED);
  - the battery is part of the unit, and we have no firmware of its BMS. Pack stands in for it: it sends the frames that EG4's 48 V packs send
    (docs/86), with a 100 V battery's numbers. In 0x356 the XR 60 wants the voltage in 0.1 V, where the 48 V packs send 0.01 V (tried: with 0.01 V
    IR 4 overflows). It adds 0.5 V to it: IR 4 is VOLTS_MORE above what the battery says, IR 107 is what the inverter measures.
"""
import hashlib
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bms_sim                                                                          # noqa: E402
import dsp18k_link                                                                      # noqa: E402
import dsp_link                                                                         # noqa: E402

KNOWN_ARM = os.path.join(dsp_link.ROOT, "reference", "FCAA-07xx_M3_App_20260713.bin")
KNOWN_DSP = os.path.join(dsp_link.ROOT, "reference", "FCAA-xx09_DSP_260715.bin")
BRAND = 3                                       # what the factory's HR 0 calls its battery
VOLTS_MORE = 0.5
SHUTDOWN = 0x300                                # the frame that orders a battery to shut down


class DspXr(dsp18k_link.Dsp18k):
    """Inputs as in Dsp18k. bus2 = 0 is 3.025 times the battery's voltage here."""
    NATIVE = "dspxr_link_native"
    INPUTS = {**dsp18k_link.Dsp18k.INPUTS, "battery": 104}


class Pack:
    """Stands in for a live battery (bms_sim.Bms), as far as Link and the tests use one: board.set() takes the same keywords, `sent` lists the
    frames it sent. One set of frames a second, 11 ms apart, in the order of the
    real ones. Sums and limits are for 32 cells and a 280 Ah battery."""
    CELLS, EVERY, APART = 32, 1000, 11
    bitrate = 500000

    class Board(bms_sim.CellBoard):
        def set(self, volts=None, **k):
            super().set(**k)
            if volts is not None:
                self.regs[0], self.regs[2:18] = round(volts * 100), [round(volts * 1000 / Pack.CELLS)] * 16

    def __init__(self, address=1):
        self.address, self.board, self.ms, self.sent, self.heard = address, self.Board(), 0, [], []
        self.connected, self.state = True, self

    def send(self, can_id, data):
        """A frame from the inverter."""
        if can_id == SHUTDOWN and data[0] == 1:
            self.board.asked.append(bms_sim.SHUTDOWN)
        self.heard.append((self.ms, can_id, bytes(data)))

    def frames(self):
        r = self.board.regs
        amps = r[1] - 0x10000 if r[1] & 0x8000 else r[1]
        return [(0x359, struct.pack(">HHHBB", 0, 0, round(r[0x25] / 10), 1, 0)),        # no alarms, Ah, number of packs
                (0x351, struct.pack("<HHHH", 1120, 1400, 2000, 900)),                   # 0.1 V and 0.1 A: charge to, charge with, discharge with, stop at
                (0x355, struct.pack("<HHHH", r[0x18], r[0x17], max(r[2:18]), min(r[2:18]))),
                (0x356, struct.pack("<Hhhh", round(r[0] / 10), round(amps / 10), 10 * (r[0x22] & 0xFF), 10 * (r[0x21] >> 8))),
                (0x35C, struct.pack("<HHHH", 0xC0, r[0x1E], 0, 0)),                     # may charge and discharge; cycles
                (0x35E, b"EG4-LL\0\0")]

    def run(self, ms):
        for _ in range(ms):
            self.ms += 1
            n, rest = divmod(self.ms % self.EVERY, self.APART)
            if self.connected and not rest and n < 6:
                self.sent.append((self.ms, *self.frames()[n]))

    def save(self):
        return self.address, self.board, self.ms, self.sent, self.heard, self.connected

    def load(self, saved):
        self.address, self.board, self.ms, self.sent, self.heard, self.connected = saved


class Stack:
    """The one battery an XR 60 has, with the interface of bms_sim.Stack."""
    def __init__(self):
        self.packs = [Pack()]

    @property
    def shut_down(self):
        return [p.address for p in self.packs if bms_sim.SHUTDOWN in p.board.asked]

    def run(self, ms):
        self.packs[0].run(ms)

    def save(self):
        return [p.save() for p in self.packs],

    def load(self, saved):
        for p, x in zip(self.packs, saved[0], strict=True):
            p.load(x)


class LinkXr(dsp18k_link.Link18k):
    MODEL, IMAGES, DSP = "xr60", (KNOWN_ARM, KNOWN_DSP), DspXr
    BOOT = 11500                                # the first start writes its defaults to the empty settings chip

    CELLS = 32
    TIMED = "", "b7bc7bd7d19dc20ce5ee"                         # any App; DSP FCAA-xx09_DSP_260715
    LOW_BATTERY, HOLDS = (0x12672, 6000), ()    # the App's 300 s after a stop level: not looked for
    # For skip_silence(), by the start of the App's SHA-256: 16-bit words that go up by 1 every 100 ms, to 600 and back to 0. First the time since
    # the battery's last CAN frame (1 to 9 in health, 0 with lead-acid), then the one to the next poll, 0x405 (0 if the brand gets none).
    SILENCE = {"a70e037ec21669f951fd": (0x2000DAFA, 0x2000DAFC),                        # App 06, FCAA-06xx
               "7b8dd0d8ef6eaebd1d80": (0x2000E904, 0x2000E906),                        # App 07
               "ccb9e96326edfc4dff27": (0x2000E968, 0x2000E96A)}                        # App 08

    def __init__(self, *args, **options):
        super().__init__(*args, **options)
        self.panel.answer = lambda data: list(data)[:0]                                  # it has no display, though its App polls one

    def skip_silence(self, seconds):
        """Let `seconds` pass for the App's timers of a battery that stopped talking, and for nothing else. Returns the seconds it skipped: fewer
        if the 60 s would run out, as it stops half a second short of that. Call it once, 2 s after the cable was pulled: what the App counts
        after the 60 s isn't known. Any DSP will do, unlike for skip(), which leaves these timers alone."""
        from arm_sim import load_flat
        words = self.SILENCE.get(hashlib.sha256(load_flat(self.images[0])).hexdigest()[:20])
        if not words:
            raise dsp_link.UnknownImage("the address of the battery's silence is not known for this ARM image: %s" % self.images[0])
        silent, poll = (int.from_bytes(self.arm.sim.rbytes(a, 2), "little") for a in words)
        if not 15 < silent < 595:
            raise RuntimeError("the battery isn't silent, or its time is up: %d" % silent)
        more = min(round(seconds * 10), 595 - silent)
        self.arm.sim.wbytes(words[0], (silent + more).to_bytes(2, "little"))
        if poll:
            self.arm.sim.wbytes(words[1], max(poll, min(poll + more, 595)).to_bytes(2, "little"))
        return more / 10

    @staticmethod
    def batteries(n, protocol):
        if n != 1:
            raise ValueError("an XR 60 has one battery, not %d" % n)
        return Stack()


def on_grid(hz=60, bms=0, protocol=0, brand=BRAND, **images):
    """Boot both, let the unit run, and wait until it is on grid and its inverter works: 240 V, a 104 V battery that it charges all day from the
    grid. bms=1: the battery talks, and `brand` is what HR 0 calls it."""
    k = LinkXr(bms=bms, protocol=protocol, **images)
    k.dsp.hz = float(hz)
    k.run(300)
    # HR 0 lead-acid, or lithium and its brand in bits 10-14. Bits 6 and 7 name the model: another value than the XR 60's 2 there, and the App
    # restarts itself. The rest as for the 18kPV: AC charge all day, seconds until it connects, nominal Hz.
    settings = {0: 0x8280 | brand << 10 if bms else 0x9980, 21: 0x72D5, 23: 5, 24: 5, 68: 0, 69: 23 | 59 << 8, 91: hz}
    for reg, v in settings.items():
        if not k.write(reg, v):
            raise RuntimeError("HR %d = %#x was refused" % (reg, v))
        k.run(0 if reg else 3000)
        if not reg and k.read(3, 0) is None:    # App 06 restarts itself after every HR 0, and our ARM ends there
            k = k.restarted()                   # no other version needs that, and from App 08 on it would lose settings of the last 15 minutes
            k.dsp.hz = float(hz)
            k.run(3000)                         # it puts HR 23/24 back to 300 s once more
    k.run(1000)
    lost = {reg: got for reg, v in settings.items() if (got := k.read(3, reg)[0]) != v}
    if lost:
        raise RuntimeError("settings not taken: %s" % lost)
    if k.until(lambda: k.dsp.bypass and k.mode == "on grid" and k.dsp.switching, 60000, 20) is None:
        raise RuntimeError("not on grid after %d ms: mode %s, IR 6 %#x, faults %s" % (k.dsp.ms, k.mode, k.read(4, 6)[0], k.read(4, 60, 4)))
    k.run(3000)
    return k


if __name__ == "__main__":
    dsp18k_link.main(on_grid, LinkXr)
