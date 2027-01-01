#!/usr/bin/env python3
"""The 6000XP's ARM and DSP, both booted from reset and joined over their serial link. dsp_link.py does this for the 12000XP and explains
how it works; here is only what differs.

    python3 tools/dsp6k_link.py [WATTS]         # on grid, an outage, off grid, the grid's return: what the unit does and measures.
                                                # WATTS: two strings in the sun as well, and a load of so many watts

Images, in reference/ and private: ARM ccaa-xx12xx_comm_250806.bin, DSP CCAA-xxxx12_dsp_251010_3.bin; PV controller: pv_sim.py. The addresses in here and in
dsp6k_link_native.c are the chip's own, or the same in every version (docs/95), so other pairs run too; which fit together: bench.py.

Three processors, all running their firmware:
  - the App (ARM), USART2 at 19200 baud to the DSP;
  - the DSP, a 60 MHz F2803x without a CLA. Its frames are 50 bytes, not 60;
  - the PV controller, on the App's USART1 at 9600 baud: class PvFirmware, or PvController, a stand-in, where the image is missing. Without
    either there is fault E017. The DC bus is shared: the strings charge it, and the DSP's converters take from it.
Power flows, between the strings, the battery, the grid and `dsp.load`, as the firmware's switches let it: the model is in dsp6k_link_native.c, and
docs/100 says which of its parts are guesses. The battery holds its voltage. Both buses start empty and the firmware charges them, in about 9 s.
"""
import ctypes
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dsp_link                                                                         # noqa: E402
import pv_sim                                                                           # noqa: E402
from modbus_wire import crc                                                             # noqa: E402

KNOWN_ARM = os.path.join(dsp_link.ROOT, "reference", "ccaa-xx12xx_comm_250806.bin")
KNOWN_DSP = os.path.join(dsp_link.ROOT, "reference", "CCAA-xxxx12_dsp_251010_3.bin")
APP_MARKS = 0x3E8000, 0x3F5FFC                  # the bootloader starts the App if both are 0xAA
ADC_CALIBRATION, LRETR = 0x3D7C80, 6            # TI's routine in the chip's one-time memory: nothing to calibrate, so it just returns
_QUEUE = 8192
BUS = 2e-3                                      # F, the bus capacitor, as in both C files


class _State(ctypes.Structure):                 # dsp_t in dsp6k_link_native.c
    _fields_ = ([(n, ctypes.c_double) for n in "grid hz battery bus bus2 gen gen_hz ntc1 ntc2 angle gen_angle out1 out2 current load watts solar low stage amps amps1 amps2".split()]
                + [(n, ctypes.c_int64) for n in "ms ticks passes missed cycles".split()] + [("edge", ctypes.c_int64 * 2)]
                + [(n, ctypes.c_int32) for n in "tick power sending wait have byte tx_irq rx_irq rx_first rx_n tx_n".split()]
                + [("tx_ms", ctypes.c_int32 * _QUEUE), ("rx", ctypes.c_uint8 * _QUEUE), ("tx", ctypes.c_uint8 * _QUEUE), ("mem", ctypes.c_void_p)])


class Dsp6k(dsp_link.Dsp):
    """Inputs beyond the 12000XP's: load (W at 240 V, half on each leg; a resistor), gen and gen_hz (the generator: V rms, L1 to L2; 0 = none). `bus` isn't one
    here: it follows from the powers, like `low`, the lower bus at seven times the battery's voltage. `battery` holds its voltage; `watts` is what it gives, averaged over 50 ms;
    negative = it charges."""
    NATIVE, STATE, MARKS = "dsp6k_link_native", _State, APP_MARKS
    FIELDS = [n for n, _ in _State._fields_ if n != "mem"]
    FETCH = 2, 4                                # FBANKWAIT
    PAGE = 512                                  # bytes. Cuts the DSP's time by a third; dsp6k_link_native.c says why
    INPUTS = dict(grid=240, hz=60, battery=52, gen_hz=60, ntc1=1500, ntc2=1500, tick=60000)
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


class PvFirmware(pv_sim.PvSim):
    """The PV controller with its own firmware. pv1, pv2: V of the strings with nothing drawn, 0 = none. `plugged` = False takes its cable
    to the App off."""
    plugged = True

    def __init__(self, path=None):
        super().__init__(path)
        self.path, self.bus, self.heard = path, None, b""

    pv1 = property(lambda self: self.state.voc[0], lambda self, v: self.state.voc.__setitem__(0, v))
    pv2 = property(lambda self: self.state.voc[1], lambda self, v: self.state.voc.__setitem__(1, v))

    def answer(self, data, bus, ms, before, taken):
        self.state.joined, self.state.bus, self.state.drain = 1, before, taken
        if self.plugged:
            self.hear(data)
            self.heard = (self.heard + data)[-2 * PvController.FRAME:]
            at = self.heard.rfind(b"\x42\x01\x00\x2c", 0, -13)
            if at >= 0:                                                                 # what the App, for the DSP, wants the bus to be
                self.state.asked = int.from_bytes(self.heard[at + 15:at + 17], "big") / 10
        said = self.step(ms)
        self.bus = self.state.bus
        return said if self.plugged else b""

    def save(self):
        return self.path, self.plugged, self.bus, self.heard, super().save()

    def load(self, saved):
        self.path, self.plugged, self.bus, self.heard, rest = saved
        super().load(rest)


class PvController:
    """A stand-in for it, where its image is missing or with pv="stand-in": sets any fault, warning or version. It answers every poll (42 01, ten a second) with one of three blocks, in 50 byte
    frames 4D 01 00 2C ... CRC. Labels: from the input registers that follow each field, with App 12.
    pv1, pv2: V of the strings. faults, warnings: go into IR 60/61 and 62/63. version: HR 9 low byte."""
    FRAME, plugged = 50, True

    def __init__(self):
        self.got, self.n = b"", 0
        self.version, self.faults, self.warnings, self.pv1, self.pv2, self.temperature = 0x05, 0, 0, 0, 0, 30
        self.bus = 0

    def answer(self, data, bus, ms, before=0, taken=0):
        if not self.plugged:
            return b""
        self.bus = bus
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
                f[0x15:0x1a] = b"CBAA" + bytes([self.version])
                f[0x1d:0x21] = round(self.temperature * 10).to_bytes(2, "big") * 2
            self.n += 1
            out += f + crc(bytes(f))[::-1]
        return out

    def save(self):
        return dict(vars(self))

    def load(self, saved):
        vars(self).update(saved)


class Link6k(dsp_link.Link):
    MODEL, IMAGES, DSP = "6000xp", (KNOWN_ARM, KNOWN_DSP), Dsp6k
    BUTTON = "PB4", 0
    PV_IMAGE = pv_sim.PV_IMAGE
    MODES = {**dsp_link.MODES, 0x14: "on grid, PV", 0xC0: "off grid, PV"}
    SWITCH = "PC13"                             # the output switch, high = on

    def __init__(self, *args, pv=None, **options):
        super().__init__(*args, **options)
        self.pv_image = pv or ("stand-in" if pv_sim.available() else self.PV_IMAGE)
        self.pv = PvController() if self.pv_image == "stand-in" else PvFirmware(self.pv_image)
        self.inputs()

    def inputs(self):
        self.press(False)
        self.arm.sim.set_input(self.SWITCH, 1)

    def steps(self, ms):
        port, d = self.arm.ports["usart1"], self.dsp
        for n in super().steps(ms):
            before, charge = d.bus, BUS / n * 1000
            yield n
            # The DC bus belongs to both. The DSP ran this step with the current the strings gave in the last one. The PV controller now gets the bus as it was
            # and the current that all the rest took off it, so its bus at the end is the right one.
            taken = d.solar - charge * (d.bus - before)
            port.rx += self.pv.answer(bytes(b for _, b in port.tx), d.bus, n, before, taken)
            if isinstance(self.pv, PvFirmware):
                d.solar, d.bus = taken + charge * (self.pv.bus - before), self.pv.bus
            port.tx.clear()

    def saved(self):
        return self.pv_image, self.pv.save(), super().saved()

    @classmethod
    def restored(cls, state):
        image, pv, rest = state
        k = super().restored(rest, pv=image)
        k.pv.load(pv)
        return k

    def restarted(self):
        """The PV controller too; its strings stay as they are."""
        k = super().restarted(pv=self.pv_image)
        k.pv.pv1, k.pv.pv2 = self.pv.pv1, self.pv.pv2
        return k


def on_grid(hz=60, bms=0, protocol=0, brand=1, **images):                                 # images: arm, dsp, pv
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
    if len(sys.argv) > 1:
        k.pv.pv1, k.pv.pv2, k.dsp.load = 350, 300, float(sys.argv[1])
        print("the strings deliver after %s ms" % k.until(lambda: k.mode == "on grid, PV", 30000, 100))
        k.run(3000)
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
        if len(sys.argv) > 1:
            print("strings: %.0f and %.0f W, bus %.1f V" % (*k.pv.watts, k.dsp.bus))
        print("%s, %s" % (k.mode, k.reading()))


if __name__ == "__main__":
    main()
