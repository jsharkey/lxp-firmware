#!/usr/bin/env python3
"""A GridBOSS: its one processor (ARM, IAAB) booted from reset, alone or with an 18kPV and two EG4 batteries, all of them running their own code.

    python3 tools/gridboss_link.py              # the three together: on grid, an outage, the grid's return: what the relays do

A GridBOSS is no inverter. It has no DSP and no battery: it is a box of relays between the grid, a generator, the loads, four "smart ports" and
the inverters' grid terminals (the "busbar"), with a processor that measures all of them and talks to the inverters over their parallel cable.
gridboss_native.h is the board around it: 14 ADC channels sampled some 320 times per mains cycle, the zero crossings, the contacts, the loads.

GridBoss alone has a scripted inverter: `inverter` (W per leg while there is a grid) and `island` (it makes the voltage itself). Enough for
what the box decides by itself, and four times as fast. Site has a real one: the 18kPV's DSP makes the busbar's voltage and current, one
sample per PWM period, and their CAN frames and the "switch over" wire go both ways. Each side runs for 2 or 3 ms at a time, the DSP first, so
the GridBOSS's contacts and frames reach the DSP that much late.

Not modelled: a second inverter, current through the neutral, contacts that bounce, and what a contact that closes out of phase would do.
"""
import ctypes
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("LXP_SIM_NATIVE", "1")
import dsp18k_link                                                                      # noqa: E402
import dsp_link                                                                         # noqa: E402
import modbus_wire                                                                      # noqa: E402

PCS = os.path.join(os.environ.get("LXP_FACTORY_DIR", os.path.join(dsp_link.ROOT, "..", "lxp-factory")), "firmware_archive", "PCS")
KNOWN = os.path.join(PCS, "IAAB", "eg40195_IAAB-16xx_20250925_APP_preENC.hex")
KNOWN_ARM = os.path.join(PCS, "FAAB", "lux1319_FAAB-25xx_20250925_App.hex")
KNOWN_DSP = os.path.join(PCS, "FAAB", "lux1321_fAAB-xx25_Para375_20250925.hex")
EVENTS, PORTS, RING = 7, 4, 4096
RELAYS = "grid", "generator", "port1", "port2", "port3", "port4"
CLOCK, PASS = 120_000_000, 6000                 # Hz; clocks per PWM period of the 18kPV
GRID, GENERATOR, ISLAND = 0, 1, 2


class _Source(ctypes.Structure):                # gb_source_t
    _fields_ = [("rms", ctypes.c_double * 2), ("hz", ctypes.c_double), ("phase", ctypes.c_double)]


class _Move(ctypes.Structure):
    _fields_ = [("at", ctypes.c_int64), ("relay", ctypes.c_int32), ("on", ctypes.c_int32)]


class _Board(ctypes.Structure):                 # board_t in gridboss_native.h
    _fields_ = [("now", ctypes.c_int64), ("at", ctypes.c_int64 * EVENTS), ("started", ctypes.c_int64 * 4), ("src", _Source * 3),
                ("backup", ctypes.c_double * 2), ("nonbackup", ctypes.c_double * 2), ("port", ctypes.c_double * 2 * PORTS), ("inverter", ctypes.c_double * 2),
                ("relay_ms", ctypes.c_double), ("noise", ctypes.c_double), ("inv_on", ctypes.c_int32), ("ring_on", ctypes.c_int32),
                ("closed", ctypes.c_int32 * 6), ("coil", ctypes.c_int32 * 6), ("moves", ctypes.c_int64 * 6),
                ("sr", ctypes.c_int32 * 4), ("raw", ctypes.c_int32 * 14), ("n_moves", ctypes.c_int32), ("sync_low", ctypes.c_int32),
                ("bus", ctypes.c_double * 2), ("amps", ctypes.c_double * 8), ("move", _Move * 256), ("ring", dsp18k_link._Trace * RING),
                ("ring_t0", ctypes.c_int64), ("ring_step", ctypes.c_double), ("ring_n", ctypes.c_int32), ("samples", ctypes.c_int32),
                ("seed", ctypes.c_uint32), ("sync_at", ctypes.c_int64), ("conversion", ctypes.c_int64), ("w", ctypes.c_void_p), ("uc", ctypes.c_void_p)]


def _legs(watts):
    return (watts / 2, watts / 2) if isinstance(watts, (int, float)) else watts


class _Arm(modbus_wire.NativeWire):
    """The processor and, in C, the board."""
    tick = 60000                                # instructions a millisecond: 2 of the 120 MHz clocks each (GB_CPI)

    def __init__(self, path, board):
        self.b, self.end = board, 0
        super().__init__("gridboss", path=path, can=True)

    def _attach(self, u, can, tick, beat):
        self.timer = None                       # the board has its own timer 4
        super()._attach(u, can, tick, beat)
        self.sim.set_input("PC6", 1)            # "switch over", at rest
        self.sim.keep_drive_log = False
        lib = self.lib
        if lib.board_size() != ctypes.sizeof(_Board):
            raise RuntimeError("gridboss_native.h and _Board differ")
        for f in lib.board_attach, lib.board_join:
            f.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(_Board)]
        lib.board_run.argtypes = [ctypes.c_void_p, ctypes.POINTER(_Board), ctypes.c_int64, ctypes.POINTER(ctypes.c_int)]
        self._check(lib.board_attach(u._uch, ctypes.addressof(self.c), self.b))

    def _advance(self):
        err, s = ctypes.c_int(), self.sim
        s._hook_error = None
        if self.lib.board_run(s.uc._uch, self.b, self.end, err) and s._hook_error is not None:
            s._st.abort = 0
            raise s._hook_error
        self._check(err.value)

    def run(self, ms, until=None):
        self.end = max(self.end, self.sim._insns) + int(ms) * self.tick
        self._go(self._advance)
        self.sim.drive_log = []


class GridBoss:
    """Inputs, each for both legs together or as (L1, L2): grid and generator (V, 0 = none), backup, nonbackup and inverter (W), smart(port, W).
    A load takes its power at 120 V per leg and what a resistor would at others; a negative one is a source. hz, generator_hz.

    closed["grid"]: a contact, RELAY_MS after its coil. moves(): when they moved. read(), write(), until() as in dsp_link.Link."""
    CHIPS, IMAGES = ("gridboss",), (KNOWN,)
    WAIT = 1200                                 # ms: the App looks at the port every 100 ms, and not right after an answer
    SOURCES = "gridboss_link.py", "dsp18k_link.py"
    RELAY_MS = 10                               # a guess, for both ways
    mw, ask, read = modbus_wire, dsp_link.Link.ask, dsp_link.Link.read
    write = dsp_link.Link.write

    def __init__(self, path=KNOWN):
        self.site, self.path = None, path
        self.b = _Board(relay_ms=self.RELAY_MS, seed=1, conversion=14 * 120, ring_step=PASS)
        for s in self.b.src:
            s.hz = 60
        self.arm = _Arm(path, self.b)

    # ---- the electrical side
    def _volts(source):                                                                 # noqa: N805
        return property(lambda self: sum(self.b.src[source].rms), lambda self, v: self.b.src[source].rms.__setitem__(slice(None), _legs(v)))

    def _hertz(source):                                                                 # noqa: N805
        return property(lambda self: self.b.src[source].hz, lambda self, v: setattr(self.b.src[source], "hz", v))

    def _watts(name):                                                                   # noqa: N805
        return property(lambda self: sum(getattr(self.b, name)), lambda self, v: getattr(self.b, name).__setitem__(slice(None), _legs(v)))
    grid, generator, hz, generator_hz = _volts(GRID), _volts(GENERATOR), _hertz(GRID), _hertz(GENERATOR)
    backup, nonbackup, inverter = _watts("backup"), _watts("nonbackup"), _watts("inverter")

    @property
    def island(self):
        """V that the scripted inverter makes once no contact joins the busbar to a source; 0 = it doesn't."""
        return sum(self.b.src[ISLAND].rms) if self.b.inv_on else 0

    @island.setter
    def island(self, volts):
        self.b.src[ISLAND].rms[:], self.b.inv_on = _legs(volts), bool(volts)

    def smart(self, port, watts):
        self.b.port[port - 1][:] = _legs(watts)

    @property
    def closed(self):
        return {n: bool(c) for n, c in zip(RELAYS, self.b.closed)}

    @property
    def busbar(self):
        """V between the legs at this moment."""
        return self.b.bus[0] - self.b.bus[1]

    def moves(self):
        """[(ms, relay, closed)] since the last call."""
        out = [(m.at * 1000 / CLOCK, RELAYS[m.relay], bool(m.on)) for m in self.b.move[:self.b.n_moves]]
        self.b.n_moves = 0
        return out

    # ---- running
    @property
    def ms(self):
        return self.arm.end // self.arm.tick

    def run(self, ms):
        (self.site or self.arm).run(ms)

    def until(self, f, limit, step=5):
        """Run until f() is true. Returns the ms it took, or None after `limit`."""
        start = self.ms
        while not f():
            if self.ms - start >= limit:
                return None
            self.run(step)
        return self.ms - start

    def saved(self):
        a = self.arm
        flash, snap = a.sim.spi_flash, a.snapshot()
        snap[0]["ctx"] = [(r, a.sim.uc.reg_read(r)) for r in dsp_link.Link._arm_registers()]       # Unicorn's own context has pointers in it
        return self.path, snap, a.irqs, a.hclk, flash.wel, bytes(flash.cmd), bytes(self.b), a.end, a.sim._st.ev_mark

    @classmethod
    def restored(cls, state):
        path, snap, irqs, hclk, wel, cmd, board, end, mark = state
        k = cls(path)
        a = k.arm
        for r, v in snap[0]["ctx"]:
            a.sim.uc.reg_write(r, v)
        snap[0]["ctx"] = a.sim.uc.context_save()
        a.restore(snap)
        a.irqs, a.hclk, a.sim.spi_flash.wel, a.sim.spi_flash.cmd, a.end = irqs, hclk, wel, bytearray(cmd), end
        ctypes.memmove(ctypes.addressof(k.b), board, len(board))
        a.lib.board_join(a.sim.uc._uch, ctypes.addressof(a.c), k.b)
        a.sim._st.ev_mark = mark
        return k

    # The names that tests of a whole bench use.
    @property
    def gridboss(self):
        return self


class _Dsp(dsp18k_link.Dsp18k):
    INPUTS = dict(dsp18k_link.Dsp18k.INPUTS, cable=1, island=1, load=0, grid=0)


class Inverter(dsp18k_link.Link18k):
    """An 18kPV on a GridBOSS's cable."""
    DSP, site = _Dsp, None

    def run(self, ms):
        if self.site:
            self.site.run(ms)
        else:
            super().run(ms)


class Site:
    """A GridBOSS with an 18kPV, whose grid terminal is on its busbar and whose load terminal is empty, and that one's batteries."""
    CHIPS, IMAGES, DSP, SOURCES = ("arm", "dsp", "gridboss"), (KNOWN_ARM, KNOWN_DSP, KNOWN), _Dsp, GridBoss.SOURCES

    def __init__(self, gridboss, inverter):
        self.gridboss, self.inverter, self.cable, self.frames = gridboss, inverter, True, []       # frames: (ms, "gridboss" or "inverter", id, data)
        gridboss.site = inverter.site = self
        gridboss.b.ring_on = 1

    unit = property(lambda self: [self.inverter])
    master = property(lambda self: self.inverter)
    stack = property(lambda self: self.inverter.stack)
    ms = property(lambda self: self.inverter.ms)

    def run(self, ms):
        for n in self.inverter.steps(ms):
            self._join(n)

    def until(self, f, limit, step=5):
        start = self.ms
        while not f():
            if self.ms - start >= limit:
                return None
            self.run(step)
        return self.ms - start

    def _join(self, ms):
        g, d = self.gridboss, self.inverter.dsp
        b, s, can = g.b, d.state, g.arm.can
        s.cable = 1 if self.cable else 2
        can.connected = bool(self.cable)
        for _, i, data in can.tx:
            self.frames.append((self.ms, "gridboss", i, data))
            if s.due_n < dsp18k_link.FRAMES:
                f = s.due[(s.due_first + s.due_n) % dsp18k_link.FRAMES]
                f.id, f.len, f.data[:] = i, len(data), data.ljust(8, b"\0")
                s.due_n += 1
        can.tx.clear()
        # What is behind the inverter's grid terminal: the grid, the generator, or only the loads.
        source = GRID if b.closed[0] else GENERATOR if b.closed[1] else None
        s.island = source is None
        if source is not None:
            v = b.src[source]
            s.grid, s.lean, s.hz, s.angle = v.rms[0] + v.rms[1], (v.rms[0] - v.rms[1]) / 2, v.hz, v.phase
        for leg, name in enumerate(("siemens1", "siemens2")):
            setattr(s, name, (b.backup[leg] + sum(b.port[p][leg] for p in range(PORTS) if b.closed[2 + p])) / 120 ** 2)
        s.sync_other, s.sync_at = b.sync_low and self.cable, s.cycles + b.sync_at - b.now
        s.trace_n = s.sent_n = 0
        d.run(ms)
        ctypes.memmove(b.ring, s.trace, s.trace_n * ctypes.sizeof(dsp18k_link._Trace))
        b.ring_n, b.ring_t0 = s.trace_n, b.now
        for f in s.sent[:s.sent_n]:
            data = bytes(f.data[:f.len])
            can.rx.append((f.id, data))
            self.frames.append((f.at, "inverter", f.id, data))
        g.arm.run(ms)

    def saved(self):
        return self.gridboss.saved(), self.inverter.saved(), self.cable, self.frames

    @classmethod
    def restored(cls, state):
        k = cls(GridBoss.restored(state[0]), Inverter.restored(state[1]))
        k.cable, k.frames = state[2:]
        return k


def alone(gridboss=KNOWN, hz=60):
    """A GridBOSS on 240 V, its grid relay closed, with a backup load of 1000 W."""
    g = GridBoss(gridboss)
    g.hz, g.grid, g.backup = float(hz), 240, 1000
    if g.until(lambda: g.closed["grid"], 60000) is None:
        raise RuntimeError("the grid relay doesn't close: IR 122-130 %s" % g.read(4, 122, 9))
    g.run(1500)
    g.moves()
    return g


def on_grid(hz=60, bms=2, protocol=0, brand=1, gridboss=KNOWN, arm=KNOWN_ARM, dsp=KNOWN_DSP):
    """The three together on 240 V, with a backup load of 1000 W. The inverter has the settings of dsp18k_link.on_grid() and HR 226 bit 10
    ("Grid Boss"); it charges its batteries from the grid."""
    old, dsp18k_link.Link18k = dsp18k_link.Link18k, Inverter
    try:
        def join(k):
            g = GridBoss(gridboss)
            g.hz, g.grid, g.backup = float(hz), 240, 1000
            g.run(1000)
            if not g.write(24, 5):              # s after an outage. The inverter's first connection waits its own HR 23
                raise RuntimeError("HR 24 was refused")
            site = Site(g, k.restarted())
            return site.inverter
        k = dsp18k_link.on_grid(hz, bms, protocol, brand, {226: 0x400}, join, arm=arm, dsp=dsp)
    finally:
        dsp18k_link.Link18k = old
    k.site.gridboss.moves()
    return k.site


def main():
    why = dsp_link.available(KNOWN_ARM, KNOWN_DSP)
    if why or not os.path.exists(KNOWN):
        sys.exit(why or "no image " + KNOWN)
    k = dsp_link.prebooted(on_grid, Site)
    g = k.gridboss
    for volts in 0, 240:
        g.grid, start, last = volts, k.ms, None
        print("grid %d V" % volts)
        while k.ms - start < (4000 if not volts else 40000):
            now = g.closed["grid"], k.inverter.dsp.switching, k.inverter.mode if (k.ms - start) % 1000 < 5 else last and last[2]
            if now != last:
                print("%6d ms  GridBOSS's grid relay %s, inverter %s, %s" % (k.ms - start, "closed" if now[0] else "open", "switching" if now[1] else "off", now[2]))
            last = now
            k.run(5)


if __name__ == "__main__":
    main()
