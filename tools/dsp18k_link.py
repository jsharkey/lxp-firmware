#!/usr/bin/env python3
"""The 18kPV's ARM and DSP, both booted from reset and joined over their serial link. dsp_link.py does this for the 12000XP and explains
how it works; here is only what differs.

    python3 tools/dsp18k_link.py                # on grid, an outage, off grid, the grid's return: what the unit does and measures

Images, in reference/ and private: ARM FAAB-1Bxx_20240528_App.bin, DSP fAAB-xx1C_Para375_20240619.bin, together "FAAB-1B1C". The addresses
in here and in dsp18k_link_native.c are from this pair. They are the chip's own, so other pairs run too, 17/17 to 2A/2B; which fit
together: bench.py.

The DSP has a second core for the control loops (CLA), which the native part runs too (dsp_cla.h; LXP_CLA=check compares it with an interpreter). On its text and other ports:
  - SCI-C, the safety CPU (docs/wiring/DSP-SCI-C-safety.md): a frame with four temperatures every `peer` ms. 0 = it says nothing, fault E017;
  - parallel cable: nothing is on it, but the unit has to see its own "master" wire to become ready.
The power side is a little more than the 12000XP's: each leg has an inductor and a capacitor, `load` (W) draws current, and the battery gives or
takes that power. The bus and the battery hold their voltage. PV inputs exist (pv1 to pv3, V) but give no power. There is no generator.
A new HR 0 only counts after the unit was off and on again, as on the real one: until then the ARM tells the DSP not to run. on_grid() does so.
"""
import ctypes
import hashlib
import os
import sys
import weakref

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dsp_link                                                                         # noqa: E402

KNOWN_ARM = os.path.join(dsp_link.ROOT, "reference", "FAAB-1Bxx_20240528_App.bin")
KNOWN_DSP = os.path.join(dsp_link.ROOT, "reference", "fAAB-xx1C_Para375_20240619.bin")
from modbus_wire import crc                                                             # noqa: E402

OTP_ROUTINES = 0x703AC                          # TI's ADC trim routines, five of them; blank = none, and the App goes without
_QUEUE, TRACE, FRAMES = 8192, 1024, 256
HOLD_END = 15000                                # see Link18k.HOLDS


class _Trace(ctypes.Structure):                 # trace_t
    _fields_ = [("v", ctypes.c_double * 2), ("i", ctypes.c_double * 2), ("low", ctypes.c_int64)]


class _Frame(ctypes.Structure):                 # frame_t
    _fields_ = [("at", ctypes.c_int64), ("id", ctypes.c_uint32), ("len", ctypes.c_int32), ("data", ctypes.c_uint8 * 8)]


class _State(ctypes.Structure):                 # dsp_t in dsp18k_link_native.c
    _fields_ = ([(n, ctypes.c_double) for n in "grid lean hz battery bus bus2 pv1 pv2 pv3 load temp1 temp2 temp3 temp4 angle out1 out2 amps1 amps2 watts own1 own2 sensed coil stage sun1 sun2 sun3 insulation string1 string2 string3 boost1 boost2 boost3".split()]
                + [(n, ctypes.c_int64) for n in "ms ticks passes missed cycles cla_runs cla_steps cla_cycles cla_late".split()] + [("cla_time", ctypes.c_int64 * 2)]
                + [(n, ctypes.c_int32) for n in "tick power sending wait have byte tx_irq rx_irq rx_first rx_n tx_n".split()]
                + [(n, ctypes.c_int32) for n in "peer peer_sent peer_wait peer_have peer_rx_irq peer_sending peer_tx_irq".split()]
                + [("peer_frame", ctypes.c_uint8 * 32), ("tx_ms", ctypes.c_int32 * _QUEUE), ("rx", ctypes.c_uint8 * _QUEUE), ("tx", ctypes.c_uint8 * _QUEUE)]
                + [("add", ctypes.c_int32 * 32 * 4), ("mr", ctypes.c_uint32 * 4), ("mstf", ctypes.c_uint32), ("mar", ctypes.c_uint16 * 2),
                   ("cla_bad", ctypes.c_uint32), ("cla_known", ctypes.c_int32)]
                + [(n, ctypes.c_double) for n in "term1 term2 siemens1 siemens2 crest".split()] + [("sync_at", ctypes.c_int64), ("can_until", ctypes.c_int64)]
                + [(n, ctypes.c_int32) for n in "cable island can_flag can_lost can_sender sync_was sync_edge sync_other trace_n sent_n due_n due_first".split()]
                + [("object", dsp_link._Object * 33), ("trace", _Trace * TRACE), ("sent", _Frame * FRAMES), ("due", _Frame * FRAMES), ("mem", ctypes.c_void_p), ("cla", ctypes.c_void_p)])


class Dsp18k(dsp_link.Dsp):
    """Inputs: grid (V rms, L1 to L2), lean (V that L1 has more and L2 less than half of it), hz, battery (V), bus (V), bus2 (V; 0 = 6.05 times the battery's, less with current; the DSP insists on about 6), pv1 to pv3 (V of a PV string without current), sun1 to sun3 (A of it shorted), insulation (of the PV against earth, in the DSP's unit: under 500 is too low),
    load (W on the output, half on each leg), temp1 to temp4 (C, from the safety CPU), peer (ms between its frames),
    coil (0 = the test coil of the residual current sensor is broken).
    `watts` is what the battery gives, negative = charging; out1 and out2 are the output's two halves at this moment, in V."""
    NATIVE, STATE, MARKS = "dsp18k_link_native", _State, ()
    FIELDS = [n for n, _ in _State._fields_ if n not in ("mem", "cla")]
    FETCH = 2, 8                                # as in dsp_link.py; the XR 60's is the same
    INPUTS = dict(grid=240, hz=60, battery=52, bus=314, bus2=0, sun1=10, sun2=10, sun3=10, insulation=20000, load=500, temp1=30, temp2=31, temp3=32, temp4=33, coil=1, peer=200, tick=120000)

    def __init__(self, image=KNOWN_DSP, **k):
        super().__init__(image, **k)
        if self.state.cla:
            self.lib.cla_close.argtypes = [ctypes.c_void_p]
            weakref.finalize(self, self.lib.cla_close, self.state.cla)
        self.lib.cla_checked.argtypes, self.lib.cla_checked.restype = [ctypes.POINTER(self.STATE)], ctypes.c_int64
        self.w(OTP_ROUTINES, *[0xFFFF] * 10)

    def load(self, saved):
        cla = self.state.cla                    # the saved one is of another process
        super().load(saved)
        self.state.cla, self.state.cla_known = cla, 0

    @property
    def cla_checked(self):
        """With LXP_CLA=check, how many CLA tasks were the same on Unicorn and on the interpreter. -1: the interpreter runs alone."""
        return self.lib.cla_checked(self.state)

    @property
    def bypass(self):
        """The grid relay is closed: GPIO87."""
        return bool(self.r(0x7F11) & 0x80)

    @property
    def switching(self):
        """The bridge runs: neither leg's PWM is tripped or forced off."""
        return not any(self.r(pwm + 0x93) & 4 or self.r(pwm + 0x49) & 15 for pwm in (0x4000, 0x4100))


class Panel:
    """The display on USART1: a memory that the ARM writes (0x82) and reads (0x83), with the DWIN frames 5A A5, length, command ..., CRC-16.
    Without its answers there is warning W007 after 1000 polls. Nobody touches it. A new page (0x84) shows up at 0x14, as on the real one."""
    def __init__(self):
        self.memory, self.got = {}, b""

    def answer(self, data):
        """What it sends back for these bytes."""
        self.got, out = self.got + bytes(data), b""
        while (at := self.got.find(b"\x5A\xA5")) >= 0 and len(self.got) >= at + 3 and len(self.got) >= at + 3 + self.got[at + 2]:
            body, self.got = self.got[at + 3:at + 3 + self.got[at + 2]], self.got[at + 3 + self.got[at + 2]:]
            if len(body) < 5 or crc(body[:-2]) != body[-2:]:
                continue
            address, rest = body[1] << 8 | body[2], body[3:-2]
            if body[0] == 0x82:
                self.memory.update((address + i, rest[2 * i:2 * i + 2]) for i in range(len(rest) // 2))
                if address == 0x84 and len(rest) >= 4:
                    self.memory[0x14] = rest[2:4]
                reply = b"\x82OK"
            elif body[0] == 0x83:
                reply = body[:4] + b"".join(self.memory.get(address + i, b"\0\0") for i in range(rest[0]))
            else:
                continue
            out += b"\x5A\xA5" + bytes([len(reply) + 2]) + reply + crc(reply)
        return out


class Link18k(dsp_link.Link):
    MODEL, IMAGES, DSP = "18kpv", (KNOWN_ARM, KNOWN_DSP), Dsp18k
    BOOT = 9500                                 # the first start writes its defaults to the empty settings chip
    WAIT = 800                                  # the App looks at the Modbus port every 500 ms (0x801ad20)
    MODES = {0: "standby", 1: "fault", 2: "update",                                     # docs/74: what gives and what takes, all in two groups here
             **{m: "on grid" for m in (0x04, 0x08, 0x0C, 0x10, 0x14, 0x20, 0x28)}, **{m: "off grid" for m in (0x40, 0x60, 0x80, 0x88, 0xC0)}}
    BUTTON = "PD3", 1                           # counted at 0x800d3f4: 400 times in a row
    HOLD, RETURN = 12000, 25000
    # For skip(): the images its addresses are from, FAAB-1Bxx_20240528_App and fAAB-xx1C_Para375_20240619, by the start of their flash's SHA-256
    TIMED = "f6d1aa363875fd32fc2f", "86c8b1c0264e4691f900"
    LOW_BATTERY = 0x1142A, 6000                 # mains cycles with a low battery, and how many give W026 and stop the discharge
    HOLDS = 0x20009996, 0x2000999A              # the App's, 50 a second: after a stop level ended a forced discharge (0x800f5fc) or an AC charge (0x80102aa)

    def __init__(self, *args, **options):
        super().__init__(*args, **options)
        self.panel = Panel()
        self.inputs()

    def inputs(self):
        self.press(False)
        for pin in ("PD12", "PD13", "PD14", "PD15"):                                    # the fans turn (0x8014030); low for long = W009
            self.arm.sim.set_input(pin, 1)

    def steps(self, ms):
        port = self.arm.ports["usart1"]
        for n in super().steps(ms):
            port.rx += self.panel.answer(b for _, b in port.tx)
            port.tx.clear()
            yield n

    def skip(self, seconds):
        """Let `seconds` pass for the DSP's low battery count, whichever way it is going, and for the App's 300 s after a stop level, and for nothing
        else. They stop half a second short of the end, so that run() shows what happens there. Takes 0.1 s itself. Only for the images in TIMED."""
        from arm_sim import load_flat
        if not hashlib.sha256(load_flat(self.images[0])).hexdigest().startswith(self.TIMED[0]):
            raise dsp_link.UnknownImage("the timers' addresses are not known for this ARM image: %s" % self.images[0])
        if not hashlib.sha256(dsp_link.dsp_flash(self.images[1]).rstrip(b"\xff")).hexdigest().startswith(self.TIMED[1]):
            raise dsp_link.UnknownImage("the timers' addresses are not known for this DSP image: %s" % self.images[1])
        address, limit = self.LOW_BATTERY
        before = self.dsp.r(address)
        self.run(100)
        now, cycles, short = self.dsp.r(address), round(seconds * self.dsp.hz), round(self.dsp.hz / 2)
        if now > before:
            self.dsp.w(address, max(now, min(now + cycles, limit - short)))
        elif now < before:
            self.dsp.w(address, min(now, max(now - cycles, short)))
        for address in self.HOLDS:
            count = int.from_bytes(self.arm.sim.rbytes(address, 2), "little")
            if count:                                                                   # 0 = not waiting
                self.arm.sim.wbytes(address, max(count, min(count + round(seconds * 50), HOLD_END - 25)).to_bytes(2, "little"))

    def saved(self):
        return self.panel.memory, self.panel.got, super().saved()

    @classmethod
    def restored(cls, state):
        memory, got, rest = state
        k = super().restored(rest)
        k.panel.memory, k.panel.got = memory, got
        return k


def on_grid(hz=60, bms=0, protocol=0, brand=1, more=(), start=lambda k: k.restarted(), **images):
    """Boot both, let the unit run, and wait until it is on grid: 240 V, a 52 V battery that it charges all day from the grid. Arguments: as in
    dsp_link.on_grid(). more: further settings, {register: value}, written after HR 0. start(k): the second start; gridboss_link.py joins the units there."""
    k = Link18k(bms=bms, protocol=protocol, **images)
    k.dsp.hz = float(hz)
    k.run(300)
    # HR 0 lead-acid, or lithium and its brand in bits 10-14. Within a second or so it puts HR 23/24 back to 300 s, so it goes first. HR 21 bit 7:
    # AC charge, HR 68/69: 00:00-23:59, as without PV the unit has no other reason to connect. HR 23/24: seconds until it connects. HR 91 nominal Hz.
    # HR 226 bit 10 (in `more`) puts HR 23/24 back too.
    settings = {0: 0x8240 | brand << 10 if bms else 0x9940, **dict(more), 21: 0x72D5, 68: 0, 69: 23 | 59 << 8, 91: hz, 23: 5, 24: 5}
    for reg, v in settings.items():
        if not k.write(reg, v):
            raise RuntimeError("HR %d = %#x was refused" % (reg, v))
        k.run(3000 if reg == 0 or reg in dict(more) else 0)
    k.run(3000)                                 # until they are in the settings chip
    k = start(k)
    k.dsp.hz = float(hz)
    lost = {reg: got for reg, v in settings.items() if (got := k.read(3, reg)[0]) != v}
    if lost:
        raise RuntimeError("settings not kept: %s" % lost)
    if k.until(lambda: k.dsp.bypass and k.mode == "on grid", 30000, 20) is None:
        raise RuntimeError("not on grid after %d ms: mode %s, IR 6 %#x, faults %s" % (k.dsp.ms, k.mode, k.read(4, 6)[0], k.read(4, 60, 4)))
    # The bus takes 33 s to start softly (0x11535 counts to 330 in 0.1 s steps); only then the inverter runs and an outage is short.
    if k.until(lambda: k.dsp.switching, 45000, 20) is None:
        raise RuntimeError("the inverter doesn't start")
    k.run(3000)
    return k


def main(make=on_grid, cls=Link18k):
    why = dsp_link.available(*cls.IMAGES)
    if why:
        sys.exit(why)
    k = dsp_link.prebooted(make, cls)
    print("%s, %s" % (k.mode, k.reading()))
    for volts in 0, 240:
        k.dsp.grid, start, last = volts, k.ms, None
        print("grid %d V" % volts)
        while k.ms - start < 12000:
            now = k.dsp.bypass, k.dsp.switching
            if now != last:
                print("%6d ms  grid relay %s, inverter %s" % (k.ms - start, "closed" if now[0] else "open", "switching" if now[1] else "off"))
            last = now
            k.run(6)
        print("%s, %s" % (k.mode, k.reading()))


if __name__ == "__main__":
    main()
