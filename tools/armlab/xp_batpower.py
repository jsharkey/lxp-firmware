#!/usr/bin/env python3
"""12000XP / 6000XP App: what IR 10 / IR 11 (battery charge / discharge power) are made from.

Seeds the DSP's telemetry bank (battery power, output, grid, PV) and the battery's own (BMS) current, runs the App's power task until its
filter settles, and reads IR 10, 11, 98 and 7.   Usage: . env.sh; python3 xp_batpower.py
"""
import struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import parity6k as P
BLK = {"12k": 0x2000D7B0, "6k": 0x200070D0}
OF = {"12k": dict(bat=0x18, inv=0x64, out=0x70, grid=0x7C, pv=0x94), "6k": dict(bat=0x18, inv=0x54, out=0x60, grid=0x68, pv=None)}
for k in ("12k", "6k"):
    c = P.CFG[k]; sim = P.boot(k)[0]; snap = sim.snapshot(); bank = c["bank"]; uc = sim.uc
    def run(bat, out=0, grid=0, pv=0, inv=None, bms=0, mode=0x40):
        sim.restore(snap); fr = []
        for t in P.TAGS:
            f = bytearray(0x40); f[0], f[1], f[0x14], f[4] = 0x49, 1, t, mode; fr.append(bytes(f))
        for f in fr:
            uc.mem_write(c["fbuf"], P.own_frame(k, f)); uc.mem_write(c["ctr"], b"\x54\x00"); sim.call(c["dist"], ())
        w = lambda a, v: uc.mem_write(a, struct.pack("<i", v))
        uc.mem_write(bank, bytes([mode, 4])); w(bank + 0x18, bat * 10)
        if k == "12k":
            o = OF[k]; w(bank + o["inv"], (out if inv is None else inv) * 10); w(bank + o["out"], out * 10); w(bank + o["grid"], grid * 10); w(bank + 0x94, pv * 10)
        else:
            w(bank + 0x54, (out if inv is None else inv) * 10); w(bank + 0x60, grid * 10)
            w(c["pv"][0], pv * 10)
        uc.mem_write(BLK[k] + 6, struct.pack("<h", bms))
        for _ in range(40):
            for fn in P.PIPE["power"]: sim.call(c["fn"][fn], ())
        g = {r: sim.call(c["get"], (r,)) & 0xFFFF for r in (7, 10, 11, 24, 26, 27)}
        return "PV %5d  charge %5d  discharge %5d  output %5d  import %5d export %5d" % tuple(g[x] for x in (7, 10, 11, 24, 27, 26))
    print("==", k, c["pv"])
    for name, kw in (("off grid, load 3000, no PV, DSP battery +1000", dict(bat=1000, out=3000)), ("same, DSP battery +5000", dict(bat=5000, out=3000)),
                     ("same, DSP battery -1000", dict(bat=-1000, out=3000)),
                     ("same, BMS current 50 A", dict(bat=1000, out=3000, bms=500)), ("off grid, load 1000, PV 3000, DSP -1500", dict(bat=-1500, out=1000, pv=3000)),
                     ("same, DSP -2500", dict(bat=-2500, out=1000, pv=3000)), ("same, DSP +200", dict(bat=200, out=1000, pv=3000)),
                     ("off grid, load 3000, DSP battery +3500", dict(bat=3500, out=3000)), ("mode 0x88, load 1000, PV 3000, DSP -1500", dict(bat=-1500, out=1000, pv=3000, mode=0x88)),
                     ("same, BMS current -10 A", dict(bat=-1500, out=1000, pv=3000, mode=0x88, bms=-100)), ("on grid, idle, DSP +1000", dict(bat=1000, mode=0x10)), ("on grid, inverter out 2000, DSP +1000", dict(bat=1000, inv=2000, mode=0x10)), ("on grid, inverter in 2000, DSP -1000", dict(bat=-1000, inv=-2000, grid=2000, mode=0x10)),
                     ("same, DSP -1500, BMS -50 A", dict(bat=-1500, inv=-2000, grid=2000, mode=0x10, bms=-500))):
        print("  %-44s" % name, run(**kw))
