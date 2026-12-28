"""12000XP App 0x07 with DSP xx09 and xx08, 6000XP App 0x12 with DSP 0x12 and older: HR 253, 254, 176, 177, 0 b5-7, 23, 24 from the
Modbus write to the DSP routine's output.
    python3 exp_xp.py           # two Ghidra starts, one after the other, about a minute
DSP xx08 knows settings format 2 and App 0x07 sends 3, so that number is patched for xx08; `mismatch` shows what happens without.
Routines run alone: battery limit flags, AC charge power limit, rated power."""
import sys
from rig_xp import Xp
IM = {
 "x11": dict(m="6k", fmt=5, dsp="lux1182_CCAA-xxxx11_250323", parse=0x3EE589, rx=0x99C0, flags=0x3F0E0E, volt=0x96C1, soc=0x9CAB, socok=0x9CAC, w14=0x9CA5,
             load=0x972A, latch=(0x9C95, 0x9C94), cur=0x3F10D1, lim=0x3F22D7, amps=(0x9CCE, 0x9CD3, 0x9970, 0x9972, 0x9973), src=0x9B06, bt=0x9B40, gridp=0x96F0, genbit=0x100,
             fixed=60000, rat=(0x9B47, 0x9B47), st=0x9B14, ram=(0x9600, 0x9D80)),
 "x12": dict(m="6k", dsp="lux1312_CCAA-xxxx12_dsp_251010_3", parse=0x3EE572, rx=0x98C0, flags=0x3F1C42, volt=0x96C1, soc=0x9C2A, socok=0x9C2B, w14=0x9C07,
             load=0x972A, latch=(0x9C1F, 0x9C26), cur=0x3F1E9E, lim=0x3F228B, amps=(0x9C4E, 0x9C54, 0x9B6D, 0x9B6F, 0x9B70), src=0x9AC4, bt=0x9B00, gridp=0x96F0, genbit=0x100,
             fixed=60000, rat=(0x9B08, 0x9B08), st=0x9AD2, ram=(0x9600, 0x9D80)),
 "xx09": dict(dsp="CEAA-xx09_vE_260113", latch=(0xB2DC, 0xB2DD), parse=0x92F59, rx=0xAD00, flags=0x96133, volt=0xABC6, soc=0xB2E4, socok=0xB2E5, w14=0xB2C0, load=0xAC52,
              cur=0x96E38, lim=0x9A32E, amps=(0xB306, 0xB30C, 0xAF3C), src=0xADC1, bt=0xAE00, gridp=0xAC02, rated=0x99F31, rat=(0xAE0C, 0xAE0E), st=0xADD2, ram=(0xAA00, 0xB440)),
 "xx08": dict(fmt=2, dsp="lux1376_CEAA-xx08_vE_260128", latch=(0xB21C, 0xB21D), parse=0x92EE3, rx=0xAC80, flags=0x93DD9, volt=0xAB46, soc=0xB224, socok=0xB225, w14=0xB200, load=0xABC8,
              cur=0x968D0, lim=0x99BFB, amps=(0xB246, 0xB24B, 0xAAFE), src=0xAD43, bt=0xAD80, gridp=0xAB7C, rated=0x99801, rat=(0xAD88, 0xAD8A), st=0xAD54, ram=(0xAA00, 0xB440)),
}
bad = 0
def ck(name, got, want):
    global bad
    ok = got == want; bad += not ok
    print("%-4s %s: %s%s" % ("ok" if ok else "DIFF", name, got, "" if ok else "   expected %s" % (want,)), flush=True)

def edge(r, c, regs, bit, key, lo, hi, step, bat=2, load=0):
    """(highest value that raises the flag, lowest value that clears it again), by bisection; 52 calls per probe."""
    d = r.d
    r.load(regs); d.w(c["load"], load); d.w(c["socok"], 0x103); d.wl(c["volt"], 5200); d.w(c["soc"], 90)
    def after(v, flag):
        d.w(c["w14"], 1 | flag << bit)
        if bit == 15: [d.w(x, flag) for x in c["latch"]]
        d.wl(c["volt"], v) if key == "volt" else d.w(c["soc"], v)
        for _ in range(52): d.call(c["flags"])
        return d.r(c["w14"]) >> bit & 1
    out = []
    for flag in (0, 1):
        a, b = lo // step, hi // step                      # after(a) = 1, after(b) = 0
        while b - a > 1:
            m = (a + b) // 2
            a, b = (m, b) if after(m * step, flag) else (a, m)
        out.append((a if not flag else b) * step)
    return tuple(out)

def run(ver):
    c = IM[ver]; six = c.get("m") == "6k"; r = Xp(c.get("m", "12k"), dsp=c["dsp"], parse=c["parse"], rx=c["rx"], fmt=c.get("fmt")); d = r.d
    old = ver in ("xx08", "x11")
    b120 = r.hr(120) & ~0x30
    V, S = [(120, b120)], [(120, b120 | 0x10)]            # end of discharge by voltage / by SOC
    print("==", ver)
    # control: HR 100 itself moves the edge
    ck("HR 100 = 41.0 / 42.0 V sets the cut-off", [edge(r, c, V + [(100, v)], 2, "volt", 4000, 5200, 10)[0] for v in (410, 420)], [4090, 4190])
    ck("HR 253 = 10 / 30 %, cut-off SOC 20: clears above", [edge(r, c, S + [(164, 60), (105, 20), (125, 20), (253, v)], 3, "soc", 5, 90, 1)[1] for v in (10, 30)], [31, 31] if old else [31, 51])
    ck("HR 253 = 10 / 30 %, warning SOC 25: clears above", [edge(r, c, S + [(164, 25), (253, v)], 5, "soc", 5, 90, 1)[1] for v in (10, 30)], [36, 36] if old else [36, 56])
    ck("HR 254 = 3.0 / 6.0 V, HR 100 = 42.0: clears above", [edge(r, c, V + [(100, 420), (254, v)], 2, "volt", 4000, 5400, 10)[1] for v in (30, 60)], [4810, 4810] if old else [4510, 4810])
    ck("HR 254 = 3.0 / 6.0 V, HR 100 = 46.0: clears above", [edge(r, c, V + [(162, 500), (169, 500), (100, 460), (254, v)], 2, "volt", 4000, 5400, 10)[1] for v in (30, 60)], [4910, 4910] if old else [4910, 5210])
    ck("HR 254 = 3.0 / 6.0 V, HR 162 = 44.0: clears above", [edge(r, c, V + [(162, 440), (254, v)], 1, "volt", 4000, 5400, 10)[1] for v in (30, 60)], [4610, 4610] if old else [4710, 5010])
    ck("HR 254 = 3.0 / 6.0 V, HR 169 = 45.0 (on grid): clears above", [edge(r, c, V + [(169, 450), (254, v)], 15, "volt", 4000, 5400, 10)[1] for v in (30, 60)], [4810, 4810] if old else [4810, 5110])
    def lim(regs, gen, load, amps=2500):
        r.load(regs); d.w(c["w14"], 0x7801); d.w(c["src"], c.get("genbit", 8) if gen else 0); d.wl(c["volt"], 5200); d.wl(c["st"], 0)
        d.wl(c["rat"][0], c["fixed"]) if six else d.call(c["rated"]); d.call(c["cur"]); d.wl(c["gridp"], load * 10)
        for a in c["amps"]: d.w(a, amps)
        x = d.call(c["lim"]); return x // 10
    if six:
        L = 60000 // 10
        top = min(L, 5200 * 2500 // 1000)
        ck("HR 176 = 2 / 4 / 8 kW, no load: AC charge W", [lim([(176, v)], 0, 0) for v in (20, 40, 80)], [6000] * 3 if old else [2000, 4000, 6000])
        ck("HR 176 = 5 kW, load 0 / 1 / 4 / 5.5 kW", [lim([(176, 50)], 0, v) for v in (0, 1000, 4000, 5500)], [6000, 6000, 5000, 3500] if old else [5000, 4000, 1000, 0])
        ck("HR 176 = 8 kW, load 0 / 3 / 7 kW", [lim([(176, 80)], 0, v) for v in (0, 3000, 7000)], [6000, 6000, 2000] if old else [6000, 5000, 1000])
        ck("HR 177 = 2 / 5 / 7 kW, on the generator: charge W", [lim([(177, v)], 1, 0) for v in (2000, 5000, 7000)], [1900, 4750, 6000])
        ck("HR 177 = 5 kW, generator, load 0 / 3 / 6 kW", [lim([(177, 5000)], 1, v) for v in (0, 3000, 6000)], [4750, 1750, 0])
        ck("HR 177 = 2 kW on the grid: no effect", lim([(177, 2000)], 0, 0), 6000)
        ck("control: battery current limit 50 A wins", lim([], 1, 0, 500), 2600)
    else:
        ck("HR 176 = 2 / 5 / 10 / 24 kW, no load: AC charge W", [lim([(176, v)], 0, 0) for v in (20, 50, 100, 240)], [12000] * 4 if old else [2000, 5000, 10000, 12000])
        ck("HR 176 = 10 kW, load 0 / 1 / 5 / 11 kW", [lim([(176, 100)], 0, v) for v in (0, 1000, 5000, 11000)], [12000] * 4 if old else [10000, 9000, 5000, 0])
        ck("HR 176 = 24 kW, load 11 / 13 / 20 / 23 kW", [lim([(176, 240)], 0, v) for v in (11000, 13000, 20000, 23000)], [12000, 11000, 4000, 1000])
        ck("HR 177 = 2 / 5 / 8 / 15 kW, on the generator: charge W", [lim([(177, v)], 1, 0) for v in (2000, 5000, 8000, 15000)], [1900, 4750, 7600, 12000])
        ck("HR 177 = 8 kW, generator, load 0 / 3 / 9 kW", [lim([(177, 8000)], 1, v) for v in (0, 3000, 9000)], [7600, 4600, 0])
        ck("HR 177 = 2 kW on the grid: no effect", lim([(177, 2000)], 0, 0), 12000)
        ck("control: battery current limit 100 A wins", lim([(177, 15000)], 1, 0, 1000), 5200)
        def rated(code):
            r.load([(0, r.hr(0))]); d.w(c["bt"], code << 5 | 0x200); d.wl(c["rat"][0], 120000); d.call(c["rated"]); return [d.rl(a) // 10 for a in c["rat"]]
        print("    rated power by HR 0 b5-7 code (charge side, output side):", {k: rated(k) for k in range(8)})
    base = (r.load([]), r.ram(*c["ram"]))[1]
    def reach(regs):
        r.load(regs); x = r.ram(*c["ram"]); return sum(x[k] != base[k] for k in x if not c["rx"] <= k < c["rx"] + 64)
    ck("HR 23 / HR 24 changed: DSP words that change", [reach([(23, 99)]), reach([(24, 77)])], [0, 0])
    ck("control: HR 253, HR 176, HR 177", [reach([(253, 33)]) > 0, reach([(176, 77)]) > 0, reach([(177, 777)]) > 0], [not old, not old, True])
    if ver == "xx08":
        r.fmt = None
        ck("App 0x07's own frames into DSP xx08: battery type, HR 253", [(r.load([(0, r.hr(0))]), d.r(c["bt"]) >> 8 & 3)[1]], [0])
        r.fmt = 2
        ck("  with format 2", [(r.load([(0, r.hr(0))]), d.r(c["bt"]) >> 8 & 3)[1]], [2])
    d.close()
if __name__ == "__main__":
    for v in sys.argv[1:] or ("xx09", "xx08", "x12", "x11"): run(v)
    print("%d DIFF" % bad)
