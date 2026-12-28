"""XR 60, DSP xx08 and xx09 side by side: Volt-Watt return voltage (HR 181, 182, 323), HR 63 and HR 336 ramps, the discharge limit code
(IR 144 bits 8-15), the off-grid refusal code (IR 151) and the charge permit code (IR 13 bits 8-15).
    python3 exp_xr.py xx09|xx08 [vw|ramp|limit|refuse|permit ...]       one JVM, about 1-2 minutes
Settings go through App FCAA-07 and the DSP's parser. Routines run alone; readings and states are set by hand. Controls are in the lines."""
from xr_side import *
from xr60_behave import RATED, STATE, SYSTYPE, COUNTRY, pct
V = VER
def say(*a): print(V, *a, flush=True)
r = None
def vw():
    d = r.d; on = [r.bit(179, 4, 1), (181, 2544), (182, 2640), (184, 20), (183, 0)]
    seq = [2500, 2590, 2640, 2660, 2620, 2590, 2560, 2545, 2540, 2500, 2480, 2590]
    for ct, back in ((1, 2500), (1, 2544), (0, 2500)):
        r.load(on + ([(323, back)])); r.set({STATE: 4, SYSTYPE: 8, COUNTRY: ct, 0x116ac: 2500, 0x11a5e: 0}); r.wf(0x1196e, 1e9)
        if V == "xx09": d.w(0x11a60, 0)
        o = []
        for v in seq:
            for _ in range(60): d.call(0x8ac7a, al=v)
            o.append(pct(r.f32(0x11794)))
        say("Volt-Watt HR 181/182/184 = 254.4/264.0/20, grid type %d, HR 323 = %d | %% at" % (ct, back), dict(enumerate(zip(seq, o))))
    r.load(on); r.set({STATE: 4, SYSTYPE: 8, COUNTRY: 1, 0x116ac: 2500, 0x11a5e: 0}); r.wf(0x1196e, 1e9)
    if V == "xx09": d.w(0x11a60, 0)
    o = []
    for _ in range(8): d.call(0x8ac7a, al=2592); o.append(pct(r.f32(0x11794)))
    say("   one step from 250.0 to 259.2 V, % after 1-8 calls:", o)
def ramp():
    d = r.d
    def run(regs, phase, f=5000, n=20):
        r.load(regs); r.set({SYSTYPE: 8, STATE: 0}); d.call(0x8b838)
        r.set({STATE: 4, 0x127db: 5, 0x11880: 2300, 0x11895: f, 0x127a7: 4000})
        d.w(0x11a5d, d.r(0x11a5d) & 0xfff3 | phase << 2); r.wf(0x1196c, 40000.)
        if V == "xx09": r.wf(0x117ca, 0.); r.wf(0x117cc, 0.)
        d.call(0x8b838)                                          # one call, as later calls may change the phase
        return round((r.f32(0x1196c) - 40000.) / RATED * 100, 5)
    for regs in ([], [(336, 500)], [(336, 100)], [(63, 500)], [r.bit(21, 6, 0)]):
        say("ramp step per call in % of rated |", regs or "HR 63 = 1000, HR 336 = 1000", "| after a connect:", run(regs, 1), "| later:", run(regs, 2), "| later, 60 Hz:", run(regs, 2, 6000))
def limit():
    d = r.d
    def run(regs=(), **k):
        r.load(list(regs)); p = dict(batt=4000, amps=32000, lim1=1e9, lim6=1e9, st=0x10); p.update(k)
        r.set({STATE: p["st"], COUNTRY: 0x200, SYSTYPE: 0, 0x127a6: p["batt"], 0x12b32: p["amps"], 0x12b37: p["amps"], 0x11a5e: 0, 0x12adc: 0, 0x12add: 0, 0x127c8: 0})
        r.wf(0x1277c, p["lim1"]); r.wf(0x12784, p["lim6"]); d.call(0x95610)
        return "code %d, %.1f %%" % (d.r(0x127be), pct(r.f32(0x1277a)))
    say("discharge limit code (IR 144 b8-15): not discharging:", run(st=4), "| nothing but the rating:", run(), "| HR 65 = 50:", run([(65, 50)]), "| limit word 1277c at 30 %:", run(lim1=54000.),
        "| word 12784 at 30 %:", run(lim6=54000.), "| battery current limit low:", run(amps=1000), "| battery voltage 0:", run(batt=0), "| both, HR 65 = 50 and current low:", run([(65, 50)], amps=1000))
def refuse():
    if V == "xx08": return
    d = r.d
    def run(b0, **k):
        r.load([r.bit(21, 0, b0)]); r.set({0x12824: 0, 0x12825: 0, 0x11f08: 0x2000, 0x11f1b: 0, 0x11fbe: 0, 0x11ec7: 0, 0x11ec6: 0, 0x12b3c: 0, 0x11a9e: 99}); d.call(0x8dc2f)
        for a, v in k.items(): d.w(int(a[1:], 16), v)
        return "%d/%d" % (d.call(0x98e95) & 0xffff, d.r(0x11a9e))
    say("off-grid allowed / IR 151 code (99 = not written) | nothing wrong: HR 21 b0 = 1:", run(1), "b0 = 0:", run(0))
    for n, k in (("12825 b12", dict(_12825=0x1000)), ("12825 b13", dict(_12825=0x2000)), ("12825 b15", dict(_12825=0x8000))): say("   ", n, "| b0 = 1:", run(1, **k), "| b0 = 0:", run(0, **k))
    for n, k in (("no slave known, leg code 2", dict(_11f08=0, _11f1b=0x20)), ("GridBOSS, 11fbe = 2", dict(_11fbe=2, _11ec7=0x100)), ("control: 11fbe = 1", dict(_11fbe=1, _11ec7=0x100)),
                 ("11f08 b6", dict(_11f08=0x2040)), ("11f08 b11", dict(_11f08=0x2800)), ("12824 b13", dict(_12824=0x2000)), ("12824 b14", dict(_12824=0x4000)),
                 ("11f08 b5", dict(_11f08=0x2020)), ("11f08 b5, 11ec6 b5", dict(_11f08=0x2020, _11ec6=0x20)), ("11f08 b5, 11ec6 b4", dict(_11f08=0x2020, _11ec6=0x10))):
        say("   ", n, "| b0 = 1:", run(1, **k))
def permit():
    d = r.d
    def run(cf=1, c8=0, c9=0x4000, w7=0, w8=0):
        r.load(); r.set({0x127cf: cf, 0x127c8: c8, 0x127c9: c9, 0x11dc7: w7, 0x11dc8: w8, 0x12adc: 0, 0x127fd: 99})
        return "%d/%d" % (d.call(0x98e46) & 0xffff, d.r(0x127fd))
    say("charge allowed / code | all well:", run(), "| 127cf b0 off:", run(cf=0), "| 11dc8 b2:", run(w8=4), "| 127c9 b14-15 not 1:", run(c9=0), "| 11dc7 b5 (new on xx09):", run(w7=0x20))
if __name__ == "__main__":
    if V == "xx08":
        for a in list(dump("eg40267")):
            if len(dump("eg40267")[a]) > 20:
                try: M.fn(a)
                except (KeyError, IndexError): pass
    r = B.Rig()
    for g in sys.argv[2:] or ("vw", "ramp", "limit", "refuse", "permit"):
        try: globals()[g]()
        except (SystemExit, Exception) as e: say("STOPPED", g, type(e).__name__, e)
    r.d.close()
