#!/usr/bin/env python3
"""The 6000XP's ARM and DSP, both booted from reset and joined over their serial link. dsp_link.py does this for the 12000XP and explains
how it works; here is only what differs.

    python3 tools/dsp6k_link.py                 # on grid, an outage, off grid, the grid's return: what the unit does and measures

Images, in reference/ and private: ARM ccaa-xx12xx_comm_250806.bin, DSP CCAA-xxxx12_dsp_251010_3.bin. The addresses in here and in
dsp6k_link_native.c are the chip's own, or the same in every version (docs/95), so other pairs run too; which fit together: bench.py.

Three processors, of which two run their firmware here:
  - the App (ARM), USART2 at 19200 baud to the DSP;
  - the DSP, a 60 MHz F2803x without a CLA. Its frames are 50 bytes, not 60;
  - the PV controller, on the App's USART1 at 9600 baud. Class PvController answers for it: without it there is fault E017.
The electrical side is the 12000XP's: the bus and the battery hold their voltage, the output follows the bridge or the grid, and nothing draws
current. The unit starts only with `bus` in a window: from 10 V under what the DSP asks of it, 415 V with a 52 V battery, to 426 V.
"""
import ctypes
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dsp_link                                                                         # noqa: E402
from modbus_wire import crc                                                             # noqa: E402

KNOWN_ARM = os.path.join(dsp_link.ROOT, "reference", "ccaa-xx12xx_comm_250806.bin")
KNOWN_DSP = os.path.join(dsp_link.ROOT, "reference", "CCAA-xxxx12_dsp_251010_3.bin")
APP_MARKS = 0x3E8000, 0x3F5FFC                  # the bootloader starts the App if both are 0xAA
ADC_CALIBRATION, LRETR = 0x3D7C80, 6            # TI's routine in the chip's one-time memory: nothing to calibrate, so it just returns
_QUEUE = 8192


class _State(ctypes.Structure):                 # dsp_t in dsp6k_link_native.c
    _fields_ = ([(n, ctypes.c_double) for n in "grid hz battery bus bus2 gen gen_hz ntc1 ntc2 angle gen_angle out1 out2 current".split()]
                + [(n, ctypes.c_int64) for n in "ms ticks passes missed cycles budget".split()] + [("edge", ctypes.c_int64 * 2)]
                + [(n, ctypes.c_int32) for n in "tick power sending wait have byte tx_irq rx_irq rx_first rx_n tx_n".split()]
                + [("tx_ms", ctypes.c_int32 * _QUEUE), ("rx", ctypes.c_uint8 * _QUEUE), ("tx", ctypes.c_uint8 * _QUEUE), ("mem", ctypes.c_void_p)])


class Dsp6k(dsp_link.Dsp):
    """Inputs beyond the 12000XP's: bus2 (V, the second bus sensor), gen and gen_hz (the generator: V rms, L1 to L2; 0 = none)."""
    NATIVE, STATE, MARKS = "dsp6k_link_native", _State, APP_MARKS
    FIELDS = [n for n, _ in _State._fields_ if n != "mem"]
    INPUTS = dict(grid=240, hz=60, battery=52, bus=420, bus2=420, gen_hz=60, ntc1=1500, ntc2=1500, tick=90000)
    FLASH, WORDS, RESET = 0x3E8000, 0x400000, 0x3F7FF6

    def __init__(self, image=KNOWN_DSP, **k):
        super().__init__(image, **k)
        self.w(ADC_CALIBRATION, LRETR)

    @property
    def bypass(self):
        """The grid relays are closed: GPIO20 and 21."""
        return bool(self.r(0x6FC1) & 0x30)

    @property
    def switching(self):
        """The bridge runs: neither leg's PWM is forced off."""
        return not (self.r(0x680E) | self.r(0x684E)) & 15


class PvController:
    """What the PV controller says on the App's USART1. It answers every poll (42 01, ten a second) with one of three blocks, in 50 byte
    frames 4D 01 00 2C ... CRC. Labels: from the input registers that follow each field, with App 12.
    pv1, pv2: V of the strings. faults, warnings: go into IR 60/61 and 62/63. version: HR 9 low byte."""
    FRAME = 50

    def __init__(self):
        self.got, self.n = b"", 0
        self.version, self.faults, self.warnings, self.pv1, self.pv2, self.temperature = 0x05, 0, 0, 0, 0, 30

    def answer(self, data, bus):
        self.got, out = self.got + bytes(data), b""
        while (at := self.got.find(b"\x42\x01\x00\x2c")) >= 0 and len(self.got) >= at + self.FRAME:
            self.got = self.got[at + self.FRAME:]
            f = bytearray(self.FRAME - 2)
            f[:4] = b"\x4d\x01\x00\x2c"
            f[5:13] = self.faults.to_bytes(4, "big") + self.warnings.to_bytes(4, "big")
            f[0x14] = self.n % 3
            words = {1: (bus * 10, self.pv1 * 10, self.pv2 * 10), 0: ()}.get(f[0x14], ())
            for i, v in enumerate(words):
                f[0x15 + 2 * i:0x17 + 2 * i] = round(v).to_bytes(2, "big")
            if f[0x14] == 0:                                                            # the model, or warning W008, then version and temperatures
                f[0x15:0x1a] = b"CCAA" + bytes([self.version])
                f[0x1d:0x21] = round(self.temperature * 10).to_bytes(2, "big") * 2
            self.n += 1
            out += f + crc(bytes(f))[::-1]
        return out


class Link6k(dsp_link.Link):
    MODEL, IMAGES, DSP = "6000xp", (KNOWN_ARM, KNOWN_DSP), Dsp6k
    BUTTON = "PB4", 0
    SWITCH = "PC13"                             # the output switch, high = on

    def __init__(self, *args, **options):
        super().__init__(*args, **options)
        self.pv = PvController()
        self.inputs()

    def inputs(self):
        self.press(False)
        self.arm.sim.set_input(self.SWITCH, 1)

    def steps(self, ms):
        port = self.arm.ports["usart1"]
        for n in super().steps(ms):
            port.rx += self.pv.answer((b for _, b in port.tx), self.dsp.bus)
            port.tx.clear()
            yield n

    def saved(self):
        return vars(self.pv), super().saved()

    @classmethod
    def restored(cls, state):
        pv, rest = state
        k = super().restored(rest)
        vars(k.pv).update(pv)
        return k


def on_grid(hz=60, bms=0, protocol=0, brand=1, **images):
    """Boot both, let the unit run, and wait until it is on grid: 240 V, a 52 V battery, AC First all day. Arguments: as in dsp_link.on_grid()."""
    k = Link6k(bms=bms, protocol=protocol, **images)
    k.dsp.hz = float(hz)
    k.run(300)
    for reg, v in ((0, 0x82C0 | brand << 10 if bms else 0x99C0), (21, 0x201), (90, 240), (91, hz), (152, 0), (153, 23 | 59 << 8)):     # as in dsp_link.py, and 240 V, not 220
        if not k.write(reg, v):
            raise RuntimeError("HR %d = %#x was refused" % (reg, v))
    if k.until(lambda: k.dsp.bypass and k.mode == "on grid", 30000, 20) is None:
        raise RuntimeError("not on grid after %d ms: mode %s, faults %s" % (k.dsp.ms, k.mode, k.read(4, 60, 4)))
    k.run(1000)
    return k


def main():
    why = dsp_link.available(*Link6k.IMAGES)
    if why:
        sys.exit(why)
    k = dsp_link.prebooted(on_grid, Link6k)
    print("%s, %s" % (k.mode, k.reading()))
    for volts in 0, 240:
        k.dsp.grid, start, last = volts, k.ms, None
        print("grid %d V" % volts)
        while k.ms - start < 12000:
            now = k.dsp.bypass, k.dsp.switching
            if now != last:
                print("%6d ms  grid relay %s, inverter %s" % (k.ms - start, "closed" if now[0] else "open", "switching" if now[1] else "off"))
            last = now
            k.run(2)
        print("%s, %s" % (k.mode, k.reading()))


if __name__ == "__main__":
    main()
