#!/usr/bin/env python3
"""Behaviour of the 12000XP's and 6000XP's status words, run on the factory code in the emulators.

ARM part (App 07 / 6000XP App 12): boots the App, seeds settings and measurements in RAM, calls the
factory function that owns a status bit once per 20 ms pass, and reads the bit back through the
factory's own input-register getter. Covers IR 125 bits 12 and 15, IR 126 bits 6 and 7, IR 174 bits 8
and 9, IR 210, IR 598 (12000XP) / IR 583 (6000XP) bits 2 and 3, IR 564-567, and the App's request word
(the word the DSP sends back as IR 94) bits 3, 12, 13.

DSP part (--dsp): runs the DSP functions that build IR 14 and IR 90 on seeded RAM (tools/dsp_emu.py;
needs GHIDRA_HOME and DSP_PROJECT, see there).

Usage:
  python3 tools/statusxp.py 12k            # reference/ceaa-07xx_vE_260214.bin
  python3 tools/statusxp.py 6k             # reference/ccaa-xx12xx_comm_250806.bin
  DSP_PROJECT=.../dsp12k09.bin python3 tools/statusxp.py 12k --dsp
  DSP_PROJECT=.../dsp6k12.bin  python3 tools/statusxp.py 6k --dsp
Each line prints the case, the value found and ok/DIFF against what docs say. The exit code is the
number of DIFF lines. The images are proprietary and are not part of this repository.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REF = os.path.join(HERE, "..", "reference")

ARM = {
    "12k": dict(
        img="ceaa-07xx_vE_260214.bin", ir=0x0801DEEC, hr=0x0801D48C, set1=0x2000C85C, set2=0x2000CD5C,
        volt=0x2000CE66, vok=(0x2000DA3C, 2), soc=0x2000D7B0, hour=0x2000D852, req=0x2000DA3A,
        w125=0x2000D890, gen=0x2000D9CA, ir14=0x2000CF12, ir90=0x2000CF18, quick=0x2000D178,
        peer=0x2000CF26, mode=0x2000D810, thr_gen=0x2000DAEA, thr_ac=0x2000DAE8, quick_cnt=0x2000DAEC,
        flags=(0x2000DBB6, 0x2000DBC2), f_genwin=0x0803498C, f_quick=0x08034B24, f_emerg=0x08034B9C,
        f_ac=0x08034E14, f_gen=0x08035050, f_full=0x08034158, f_pa12=0x080334FC, write=0x0801F438, refused=0x2000DB6D, name=0x2000D868, ir_gen=598),
    "6k": dict(
        img="ccaa-xx12xx_comm_250806.bin", ir=0x08035088, hr=0x0803468C, set1=0x200063AC, set2=0x200068AC,
        volt=0x20006A80, vok=(0x20007340, 1), soc=0x200070D0, hour=0x2000716A, req=0x200071D4,
        w125=0x200071A8, gen=0x200072CE, ir14=0x20006B0E, ir90=0x20006B14, quick=0x20006BC8,
        peer=0x20006B24, mode=0x20007110, thr_gen=0x2000740E, thr_ac=0x2000740C, quick_cnt=0x20007410,
        flags=(0x20007505, 0x20007511), f_genwin=0x0801A24C, f_quick=0x0801A3E8, f_emerg=0x0801A46C,
        f_ac=0x0801A6E0, f_gen=0x0801A918, f_full=0x08019A44, f_pa12=0x08018054, write=0x08036524, refused=0x200074B6, name=0x20007180, ir_gen=583),
}
# offsets in the App's settings block, the same on both models
HR120, HR68, HR100, HR125, HR158, HR160, HR194, HR196, HR0, HR1 = (
    0x33, 0x3A, 0x82, 0x88, 0x92, 0x96, 0xAC, 0xB0, 0x0B, 0x0D)

DSP = {
    "12k": dict(
        bt=0xAE00, req=0xAE02, ctrl=0xADC3, load=0xAC52, volt=0xABC6, vwarn=0xAE15, vcut=0xAE16, swarn=0xAE17,
        scut=0xAE18, hyst=0xAE48, veod=0xAE1A, seod=0xAE1B, hr20=0xAE1C, soc=0xB2E4, bms=0xB2E5, warn=0xADEC,
        w535=0xB300, w91=0xADD2, w90=0xADD3, p14=0xB2C2, preq=0xB411, w6=0xAA3C, w14=0xB2C0, lock=0xAF48,
        w93=0xAFA0, w92=0xAFA1, f_limits=0x96133, f_present=0x9CB33, f_dis=0x9CEB3, f_chg=0x9AFF3, f_grid=0x9B145),
    "6k": dict(
        bt=0x9B00, req=0x9B02, ctrl=0x9AC0, load=0x972A, volt=0x96C1, vwarn=0x9B0B, vcut=0x9B0C, swarn=0x9B0D,
        scut=0x9B0E, hyst=0x9B3C, veod=0x9B10, seod=0x9B11, hr20=0x9B12, soc=0x9C2A, bms=0x9C2B, warn=0x9AE4,
        w535=0x9C48, w91=0x9AD2, w90=0x9AD3, p14=0x9C0C, preq=0x9C87, w6=0x99FE, w14=0x9C07, lock=0x9A4A,
        w93=0x9A5A, w92=0x9A5B, f_limits=0x3F1C42, f_present=0x3F1637, f_dis=0x3F1B11, f_chg=0x3F1B6D,
        f_grid=0x3EF63D),
}

diffs = 0


def show(text, got, want):
    global diffs
    ok = got == want
    diffs += not ok
    print("  %-88s %-8s %s" % (text, got, "ok" if ok else "DIFF, expected %s" % want))


class Arm:
    def __init__(self, model):
        from arm_sim import ArmSim
        self.c = ARM[model]
        self.sim = ArmSim(os.path.join(REF, self.c["img"]))
        for k in ("PA8", "PA11", "PC8", "PC9"):
            self.sim.set_input(k, 1)
        try:
            self.sim.run_reset(max_insn=1_000_000)
        except Exception:
            pass
        self.snap = self.sim.snapshot()

    def fresh(self):
        """Settings as after a boot with a blank settings chip, then a calm state: noon, 52.0 V, lithium, 50 %."""
        self.sim.restore(self.snap)
        c = self.c
        self.w16(c["set1"] + HR0, 0x0200)
        self.w16(c["set1"] + HR1, 0)
        self.w16(c["set1"] + HR120, 0)
        for a in range(*c["flags"]):
            self.w8(a, 0)
        self.w8(c["set1"] + 0x23, 0)
        self.w8(c["set1"] + 0x24, 0)
        for a in ("thr_gen", "thr_ac", "quick_cnt", "peer", "ir14", "gen", "quick", "mode"):
            self.w16(c[a], 0)
        self.w32(c["ir90"], 0)
        self.w32(c["w125"], 0)
        self.w16(c["req"], 0)
        self.volts(52.0)
        self.w8(c["vok"][0], self.r8(c["vok"][0]) | 1 << c["vok"][1])
        self.w16(c["set1"] + HR100, 400)
        self.w8(c["set1"] + HR125, 10)
        self.battery(50, 3)
        self.time(12, 0)

    def w8(self, a, v): self.sim.uc.mem_write(a, bytes([v & 255]))
    def w16(self, a, v): self.sim.uc.mem_write(a, (v & 0xFFFF).to_bytes(2, "little"))
    def w32(self, a, v): self.sim.uc.mem_write(a, v.to_bytes(4, "little"))
    def r8(self, a): return self.sim.uc.mem_read(a, 1)[0]
    def r16(self, a): return int.from_bytes(self.sim.uc.mem_read(a, 2), "little")
    def ir(self, n): return self.sim.call(self.c["ir"], (n,)) & 0xFFFF
    def bit(self, n, b): return self.ir(n) >> b & 1
    def req(self, b): return self.r16(self.c["req"]) >> b & 1
    def write(self, reg, value):
        """func 0x06 through the factory's own handler; True when it isn't refused"""
        ask, reply = 0x2000E000, 0x2000E100
        self.w8(self.c["refused"], self.r8(self.c["refused"]) & 0xFE)
        self.sim.uc.mem_write(ask, bytes([1, 6]) + b"0123456789" + reg.to_bytes(2, "little") + value.to_bytes(2, "little") + b"\0\0")
        self.sim.uc.mem_write(reply, b"\xee" * 32)
        self.sim.call(self.c["write"], (0, ask, reply))
        return not self.r8(reply + 1) & 0x80

    def volts(self, v): self.w16(self.c["volt"], round(v * 100))

    def battery(self, soc, flags):
        self.w8(self.c["soc"], soc)
        self.w8(self.c["soc"] + 0x12, flags)
        self.w8(self.c["soc"] + 0x13, 1)

    def time(self, h, m):
        self.w8(self.c["hour"], h)
        self.w8(self.c["hour"] - 1, m)

    def window(self, base, start, end):
        for k, (h, m) in enumerate((start, end)):
            self.w16(base + 2 * k, h | m << 8)

    def run(self, f, n=1, *args):
        for _ in range(n):
            self.sim.call(self.c[f], args)


def arm_part(model):
    a = Arm(model)
    c = a.c
    g = c["set2"] + 0x70

    print("Generator time window, IR 125 bit 15 (HR 256-257 first window, HR 258-259 second)")
    hr = [a.sim.call(c["hr"], (n,)) & 0xFFFF for n in (256, 257, 258, 259)]
    print("  HR 256-259 after a start on a blank settings chip: " + " ".join("%04x" % v for v in hr))
    for text, w1, w2, t, want in (
            ("0:00 to 23:59, at 12:00", ((0, 0), (23, 59)), None, (12, 0), 1),
            ("0:00 to 23:59, at 23:59", ((0, 0), (23, 59)), None, (23, 59), 1),
            ("start = end (0:00 to 0:00)", ((0, 0), (0, 0)), None, (12, 0), 0),
            ("8:00 to 12:00, at 11:59", ((8, 0), (12, 0)), None, (11, 59), 1),
            ("8:00 to 12:00, at 12:00", ((8, 0), (12, 0)), None, (12, 0), 0),
            ("22:00 to 6:00, at 23:00", ((22, 0), (6, 0)), None, (23, 0), 1),
            ("22:00 to 6:00, at 12:00", ((22, 0), (6, 0)), None, (12, 0), 0),
            ("second window only, 11:00 to 13:00, at 12:00", ((0, 0), (0, 0)), ((11, 0), (13, 0)), (12, 0), 1)):
        a.fresh()
        a.window(g, *w1)
        a.window(g + 4, *(w2 or ((0, 0), (0, 0))))
        a.time(*t)
        a.run("f_genwin")
        show(text, a.bit(125, 15), want)

    print("Quick charge: IR 210 seconds left, IR 125 bit 12, request bit 3 (AC charge wanted)")
    for minutes in (0, 1, 600, 65535):
        a.fresh()
        answer = a.write(234, minutes)
        a.run("f_ac")
        show("HR 234 = %d written: accepted, stored, AC charge wanted" % minutes, (answer, a.r16(c["quick"]), a.req(3)), (True, minutes, int(minutes > 0)))
    a.fresh()
    a.run("f_ac")
    show("not running: IR 125 b12, request b3", (a.bit(125, 12), a.req(3)), (0, 0))
    a.w16(c["quick"], 2)
    a.run("f_ac")
    show("2 minutes set: IR 125 b12, request b3", (a.bit(125, 12), a.req(3)), (1, 1))
    a.run("f_quick", 2999)
    show("IR 210 (seconds) after 1 minute", a.ir(210), 60)
    a.run("f_quick", 3000)
    a.run("f_ac")
    show("after 2 min: IR 210, IR 125 b12, request b3", (a.ir(210), a.bit(125, 12), a.req(3)), (0, 0, 0))

    print("AC charge (HR 120 bits 1-3 = type, HR 68-69 window): IR 126 bit 7, request bits 3 and 12")
    s = c["set1"]
    for text, typ, win, v, soc, want in (
            ("type 0, in window", 0, 1, 52.0, 50, (0, 0, 0)),
            ("type 1 (time), in window", 1, 1, 52.0, 50, (1, 1, 1)),
            ("type 1 (time), outside", 1, 0, 52.0, 50, (0, 0, 0)),
            ("type 2 (voltage), 45.9 V under HR 158 = 46.0 V", 2, 0, 45.9, 50, (0, 1, 0)),
            ("type 2 (voltage), 46.0 V", 2, 0, 46.0, 50, (0, 0, 0)),
            ("type 3 (SOC), 19 % under HR 160 = 20 %", 3, 0, 52.0, 19, (0, 1, 0)),
            ("type 3 (SOC), 20 %", 3, 0, 52.0, 20, (0, 0, 0)),
            ("type 4 (time and voltage), 45.9 V in window", 4, 1, 45.9, 50, (1, 1, 1)),
            ("type 4 (time and voltage), 45.9 V outside", 4, 0, 45.9, 50, (0, 0, 0)),
            ("type 5 (time and SOC), 50 % in window", 5, 1, 52.0, 50, (1, 0, 1))):
        a.fresh()
        a.w16(s + HR120, typ << 1)
        a.window(s + HR68, (0, 0) if win else (1, 0), (23, 59) if win else (2, 0))
        for k in (1, 2):
            a.window(s + HR68 + 4 * k, (0, 0), (0, 0))
        a.w16(s + HR158, 460); a.w16(s + HR158 + 2, 480)
        a.w8(s + HR160, 20); a.w8(s + HR160 + 1, 30)
        a.volts(v); a.battery(soc, 3)
        a.run("f_ac")
        show(text + ": IR 126 b7, request b3, b12", (a.bit(126, 7), a.req(3), a.req(12)), want)

    ig = c["ir_gen"]
    print("Emergency charge, IR %d bit 2" % ig)
    for text, sel, v, soc, fl, want in (
            ("voltage control, HR 100 = 42.0 V, battery 40.1 V", 0, 40.1, 50, 3, 0),
            ("voltage control, HR 100 = 42.0 V, battery 40.0 V", 0, 40.0, 50, 3, 1),
            ("voltage control, HR 100 = 46.0 V, battery 44.1 V", -1, 44.1, 50, 3, 0),
            ("voltage control, HR 100 = 46.0 V, battery 43.9 V", -1, 43.9, 50, 3, 1),
            ("SOC control, HR 125 = 20 %, SOC 15 %", 1, 52.0, 15, 3, 0),
            ("SOC control, HR 125 = 20 %, SOC 14 %", 1, 52.0, 14, 3, 1),
            ("battery itself asks (IR 95 bit 4)", 0, 52.0, 50, 0x13, 1),
            ("battery itself asks (IR 95 bit 5)", 0, 52.0, 50, 0x23, 1)):
        a.fresh()
        a.w16(s + HR120, max(sel, 0) << 4)
        a.w16(s + HR100, 460 if sel < 0 else 420)
        a.w8(s + HR125, 20)
        a.volts(v); a.battery(soc, fl)
        a.run("f_emerg")
        show(text, a.bit(ig, 2), want)

    print("Generator charge wanted, IR %d bit 3 and request bit 13 (HR 194 = 46.0 V, HR 195 = 50.0 V)" % ig)

    def gen(v, ir14=0, ir91=0, window=True, volt=True):
        a.w16(s + HR194, 460); a.w16(s + HR194 + 2, 500)
        a.w16(s + HR120, 0 if volt else 0x80)
        a.w16(c["ir14"], ir14); a.w32(c["ir90"], ir91)
        a.window(g, (0, 0), (23, 59) if window else (0, 0)); a.window(g + 4, (0, 0), (0, 0))
        a.w16(c["thr_gen"], 0); a.volts(v)
        a.run("f_gen")
        return a.bit(ig, 3), a.req(13)
    a.fresh(); show("45.9 V", gen(45.9), (1, 1))
    show("then 50.0 V, IR 14 b11 and IR 91 b15 clear: the generator keeps running", gen(50.0), (1, 0))
    show("same with IR 14 b11 only", gen(50.0, 0x800), (1, 0))
    show("same with both set", gen(50.0, 0x800, 0x8000), (0, 0))
    a.fresh(); show("46.0 V from idle", gen(46.0), (0, 0))
    a.fresh(); show("45.9 V outside the time window", gen(45.9, window=False), (0, 0))
    a.fresh(); a.w16(s + HR1, 0x8000); show("52.0 V with HR 1 bit 15", gen(52.0), (1, 1))
    a.fresh(); show("46.9 V, idle, generator good (IR 90 b15): only the charge request", gen(46.9, 0, 0x80000000), (0, 1))
    if model == "6k":
        for off in (11, 13):
            a.fresh(); a.w16(s + 0x23, 1 << off); show("45.9 V with HR 179 bit %d on" % off, gen(45.9), (0, 0))

    print("Battery full, IR 126 bit 6 (lithium)")
    a.fresh(); a.battery(95, 2); a.run("f_full", 249); b = a.bit(126, 6)
    a.run("f_full"); show("95 %, charge not allowed by the battery: after 249 and 250 passes", (b, a.bit(126, 6)), (0, 1))
    a.battery(95, 3); a.run("f_full", 300); show("charge allowed again, still 95 %", a.bit(126, 6), 1)
    a.battery(89, 3); a.run("f_full", 251); show("89 % and charge allowed, 251 passes", a.bit(126, 6), 0)

    print("Generator start contact, IR 174 bit 9")
    a.fresh()
    a.run("f_pa12", 1, 1); on = (a.bit(174, 9), a.sim.get_output("PA12"))
    a.run("f_pa12", 1, 0); show("driver on, then off: (IR 174 b9, pin PA12)", (on, (a.bit(174, 9), a.sim.get_output("PA12"))), ((1, 1), (0, 0)))

    print("Battery maker's name, IR 564-567")
    a.fresh()
    a.sim.uc.mem_write(c["name"], b"ABCDEFGH")
    show("8 name bytes read back low byte first", b"".join(a.ir(n).to_bytes(2, "little") for n in range(564, 568)), b"ABCDEFGH")


def dsp_part(model):
    from dsp_emu import DspSim
    c = DSP[model]
    with DspSim() as d:
        snap = d.snapshot()

        def fresh(volts=52.0, soc=50, bt=2, ctl=0):
            d.restore()
            for k, v in dict(bt=bt << 8, req=0, ctrl=ctl << 12, load=0, vwarn=460, vcut=420, swarn=25, scut=15,
                             hyst=0x0A00 | 30, veod=450, seod=20, hr20=0, soc=soc, bms=0x103, warn=0, w535=0, w91=0x800,
                             w90=0, p14=0, preq=0, w6=0, w14=0, lock=0, w93=0, w92=0).items():
                d.w(c[k], v)
            d.wl(c["volt"], round(volts * 100))

        def bits(*bs):
            v = d.r(c["w14"])
            v = v[0] if isinstance(v, (list, tuple)) else v
            return tuple(v >> b & 1 for b in bs)

        def run(f, n=1):
            for _ in range(n):
                d.call(c[f])

        def bit(k, b):
            v = d.r(c[k])
            return (v[0] if isinstance(v, (list, tuple)) else v) >> b & 1

        print("IR 14 bit 0, battery present")
        fresh(); run("f_present", 49); a = bits(0); run("f_present", 2)
        show("52.0 V: after 49 and 51 passes", a + bits(0), (0, 1))
        for v, want in ((60.5, 0), (19.0, 0), (30.0, 1)):
            fresh(v); d.w(c["w14"], 1); run("f_present", 60); show("was present, now %.1f V for 60 passes" % v, bits(0)[0], want)
        fresh(30.0); run("f_present", 60); show("was absent, 30.0 V", bits(0)[0], 0)

        print("IR 14 limits (HR 162 = 46.0 V, HR 100 = 42.0 V, HR 254 = 3.0 V, HR 164 = 25 %, HR 125 = 15 %, HR 253 = 10 %)")
        for text, kw, want in (
                ("voltage control, 45.9 V: bits 1, 2, 3, 5", dict(volts=45.9), (1, 0, 0, 0)),
                ("voltage control, 41.9 V", dict(volts=41.9), (1, 1, 0, 0)),
                ("voltage control, 52.0 V, 10 %", dict(soc=10), (0, 0, 0, 0)),
                ("SOC control, 24 %", dict(soc=24, ctl=1), (0, 0, 0, 1)),
                ("SOC control, 14 %", dict(soc=14, ctl=1), (0, 0, 1, 1)),
                ("SOC control, 41.9 V, 50 %", dict(volts=41.9, ctl=1), (0, 0, 0, 0)),
                ("both, 41.9 V, 14 %", dict(volts=41.9, soc=14, ctl=2), (1, 1, 1, 1)),
                ("no battery type, 41.9 V", dict(volts=41.9, bt=0), (0, 0, 0, 0))):
            fresh(**kw); run("f_limits", 52); show(text, bits(1, 2, 3, 5), want)
        fresh(41.9); run("f_limits", 52); d.wl(c["volt"], 4900); run("f_limits", 52)
        show("cut off, back at 49.0 V: bits 1, 2 (warning needs more than 49.0 V)", bits(1, 2), (1, 0))
        d.wl(c["volt"], 4901); run("f_limits", 52); show("49.01 V", bits(1, 2), (0, 0))
        for load, v, want in ((100, 45.9, 1), (250, 45.9, 0), (250, 44.7, 1), (600, 44.7, 0), (600, 42.3, 1)):
            fresh(v, bt=1); d.w(c["load"], load); run("f_limits", 52)
            show("lead-acid, load %d.%d %%, %.1f V: bit 1" % (load // 10, load % 10, v), bits(1)[0], want)
        for bt, v, want in ((2, 58.5, (1, 0)), (2, 59.1, (1, 1)), (1, 59.1, (1, 0)), (1, 60.1, (1, 1))):
            fresh(v, bt=bt); run("f_limits", 52)
            show("%s, %.1f V: bits 6, 4" % ({1: "lead-acid", 2: "lithium"}[bt], v), bits(6, 4), want)

        print("IR 14 bit 15, on-grid end of discharge (HR 169 = 45.0 V, HR 105 = 20 %)")
        for text, kw, want in (("44.9 V", dict(volts=44.9), 1), ("45.0 V", dict(volts=45.0), 0),
                               ("SOC control, 19 %", dict(soc=19, ctl=1), 1), ("SOC control, 20 %", dict(soc=20, ctl=1), 0)):
            fresh(**kw); run("f_limits", 52); show(text, bits(15)[0], want)

        print("IR 14 bits 11 (discharge allowed), 12 (charge allowed), 13 / 14 (grid / generator charging wanted)")
        for text, kw, want in (
                ("battery fine, no request", {}, (1, 1, 0, 0)),
                ("request bit 3 (AC charge)", dict(req=8), (1, 1, 1, 0)),
                ("request bit 13 (generator charge)", dict(req=0x2000), (1, 1, 0, 1)),
                ("HR 20 = 3", dict(hr20=3), (1, 1, 1, 0)),
                ("AC charge, battery forbids charging (IR 95 b0 = 0)", dict(req=8, bms=0x102), (1, 0, 0, 0)),
                ("battery forbids discharging (IR 95 b1 = 0)", dict(bms=0x101), (0, 1, 0, 0)),
                ("AC charge, overvoltage (bit 6)", dict(req=8, w14=0x41), (1, 0, 0, 0)),
                ("cut-off by voltage (bit 2)", dict(w14=5), (0, 1, 0, 0)),
                ("not allowed to run (IR 91 b11 = 0), AC charge", dict(req=8, w91=0), (1, 0, 0, 0)),
                ("no battery type, AC charge", dict(req=8, bt=0), (0, 0, 0, 0)),
                ("IR 91 word: overload lock-out", dict(lock=1), (1, 1, 0, 0))):
            fresh(); d.w(c["w14"], 1)
            for k, v in kw.items():
                d.w(c[k], v)
            run("f_dis"); run("f_chg"); show(text, bits(11, 12, 13, 14), want)
            if "lock" in kw:
                show("  ... IR 91 bit 15", bit("w91", 15), 0)

        print("IR 90 bit 4 (grid good), 6-7 (source)")
        for text, lo, hi, want in (
                ("grid present and in limits", 0x0020, 0x0008, (1, 1)),
                ("grid voltage out of range (IR 93 b0)", 0x0021, 0x0008, (0, 0)),
                ("grid frequency out of range (IR 93 b1)", 0x0022, 0x0008, (0, 0)),
                ("grid cycle lost (IR 93 b3)", 0x0028, 0x0008, (0, 0)),
                ("voltage spike (IR 93 b10)", 0x0420, 0x0008, (0, 0)),
                ("no grid voltage (IR 93 b5 = 0)", 0x0000, 0x0008, (0, 0)),
                ("frequency not in window (IR 92 b3 = 0)", 0x0020, 0x0000, (0, 0)),
                ("relay check failed (IR 92 b6)", 0x0020, 0x0048, (0, 0)),
                ("phase check finished and failed (IR 93 b13, not b14)", 0x2020, 0x0008, (0, 0)),
                ("generator good only (IR 92 b13-14)", 0x0000, 0x6000, (0, 2))):
            fresh(); d.w(c["w93"], lo); d.w(c["w92"], hi); run("f_grid")
            show(text, (bit("w90", 4), bit("w90", 6) | bit("w90", 7) << 1), want)
        del snap


def main():
    args = [x for x in sys.argv[1:] if x != "--dsp"]
    if len(args) != 1 or args[0] not in ARM:
        sys.exit(__doc__)
    (dsp_part if "--dsp" in sys.argv else arm_part)(args[0])
    print("%d DIFF" % diffs)
    return diffs


if __name__ == "__main__":
    sys.exit(main())
