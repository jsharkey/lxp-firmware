"""Generator boost (HR 179 bit 8) and what older DSPs do with HR 176, HR 177 and HR 0 bits 5-7: Modbus write in the App, frames into the
DSP, then the routines alone.
    python3 exp_boost.py [xx07 xx08 xx09 x11 x12]
Prints the inverter output power that the boost routine asks for while the generator delivers 10 kW (6000XP: 5 kW), first pass."""
import sys
from rig_xp import Xp
from exp_xp import IM, ck
B = {  # bit 5 of the state long word, inverter state word, V, I limit, measured generator power, previous target, bits that block
 "xx07": dict(b=0x9868C, st=0xAD50, state=0xAD64, v=0xAB56, i=0xB16E, p=0xAB80, prev=(0xB162,), block=0xAD42, src=0xAD43, w14=0xB200, cur=0x9520C, rat=0xAD8A, page=(0xB150, 0xB153)),
 "xx08": dict(b=0x97EEE, st=0xAD54, state=0xAD68, v=0xAB56, i=0xAAF5, p=0xAB80, prev=(0xAAE8,), block=0xAD42, src=0xAD43, w14=0xB200, cur=0x968D0, rat=0xAD8A, page=(0xAAD8, 0xAADB)),
 "xx09": dict(b=0x980A1, st=0xADD2, state=0xADE8, v=0xABD6, i=0xAF2C, p=0xAC08, prev=(0xAF1E,), block=0xADC0, src=0xADC1, w14=0xB2C0, cur=0x96E38, rat=0xAE0E, page=(0xAF0C, 0xAF10), ramp=0xAF0F),
 "x11": dict(b=0x3F23BA, st=0x9B14, state=0x9B22, v=0x96D2, i=0x996B, p=0x96F4, prev=(0x9962,), block=0x9B07, src=0x9B06, w14=0x9CA5, cur=0x3F10D1, rat=0x9B47, page=(0x9950, 0x9953), ramp=0x995C),
 "x12": dict(b=0x3F237C, st=0x9AD2, state=0x9AE0, v=0x96D2, i=0x9B68, p=0x96F4, prev=(0x9B5A,), block=0x9AC5, src=0x9AC4, w14=0x9C07, cur=0x3F1E9E, rat=0x9B08, page=(0x9B4C, 0x9B4E), ramp=0x9B4F),
}
IM["xx07"] = dict(IM["xx08"], dsp="lux1186_CEAA-xx07_vE_250325", parse=0x92EE2, lim=0x9A0EA, cur=0x9520C, amps=(0xB246, 0xB24B, 0xB178), rated=0x9BECB, fmt=2)
V99 = {"xx07": dict(soc=0xB235, out=0xB222), "xx08": dict(soc=0xB234, out=0xB221), "x11": dict(soc=0x9CC1, out=0x9CA8), "x12": dict(soc=0x9C32, out=0x9C27)}
s32 = lambda x: x - (1 << 32) if x >> 31 else x
if __name__ == "__main__":
  for v in sys.argv[1:] or ("xx07", "xx08", "xx09", "x11", "x12"):
    c, b = IM[v], B[v]; six = v[:2] == "x1"
    r = Xp(c.get("m", "12k"), dsp=c["dsp"], parse=c["parse"], rx=c["rx"], fmt=c.get("fmt")); d = r.d
    print("==", v)
    h179 = r.hr(179)
    def boost(bit, kw177, gen=True, flags=0x20, importw=5000 if six else 10000, w14=1):
        r.load([(179, h179 & ~0x100 | bit << 8), (177, kw177)])
        d.w(b["w14"], 0x7800 | w14); d.w(b["src"], c.get("genbit", 8) if gen else 0); d.w(b["block"], 0); d.wl(b["st"], flags); d.w(b["state"], 4)
        d.w(b["v"], 2400); d.w(b["i"], 100); d.wl(b["p"], importw * 10)
        d.wl(b["rat"], 60000 if six else 120000)
        for x in b["prev"]: d.wl(x, 0)
        for x in b["page"]: d.w(x, 0)
        if "ramp" in b: d.w(b["ramp"], 0)
        d.call(b["cur"]); d.call(b["b"])
        return s32(d.rl(b["prev"][0])) / 10
    a = (2000, 4000) if six else (4000, 8000)
    print("  boost on, HR 177 = %d / %d W:" % a, [boost(1, x) for x in a], "| bit off:", [boost(0, x) for x in a], "| on the grid instead of the generator:", boost(1, a[0], gen=False),
          "| without IR14-word bit 0:", boost(1, a[0], w14=0), "| without state bit 5:", boost(1, a[0], flags=0), "| with state bit 24:", boost(1, a[0], flags=0x01000020), flush=True)
    # HR 99: charge voltage target with lithium at 99 / 100 % and with charging forbidden by the BMS, App target 56.0 V, battery 52.0 V
    if v in V99:
        w = V99[v]
        def volts(soc, ok):
            r.load([(0, r.hr(0) & ~0x300 | 0x200)]); d.w(w["out"], 560); d.wl(c["volt"], 5200) if six else d.w(c["volt"], 5200)
            d.w(w["soc"], soc); d.w(w["soc"] + 1, 0x100 | ok); d.w(w["soc"] + 2, 560)
            d.call(c["cur"]); return d.r(w["out"]) / 10
        print("  charge voltage target, SOC 99 / 100 % / BMS forbids charging:", volts(99, 1), volts(100, 1), volts(98, 0))
    if six or v == "xx09": d.close(); continue
    def lim(regs, gen, load, raw177=None):
        r.load(regs); d.w(c["w14"], 0x7801); d.w(c["src"], 8 if gen else 0); d.wl(c["volt"], 5200); d.wl(c["st"], 0); d.call(c["cur"]); d.wl(c["gridp"], load * 10); d.wl(0xAD88, 120000)
        if raw177: d.w(0xB24A, raw177)              # more than App 0x07 accepts (older Apps: 18000)
        for x in c["amps"]: d.w(x, 2500)
        return (d.call(c["lim"]), d.reg("ACC"))[1] // 10
    print("  charge power by HR 177 = 2 / 8 kW on the generator:", [lim([(177, x)], 1, 0) for x in (2000, 8000)], " load 0 / 20 kW:", [lim([], 1, x) for x in (0, 20000)],
          " HR 176 = 2 / 24 kW on the grid:", [lim([(176, x)], 0, 0) for x in (20, 240)], " load 0 / 20 kW:", [lim([], 0, x) for x in (0, 20000)])
    print("  generator ceiling, DSP word of HR 177 = 20000, load 0 / 8 / 10 / 14 kW:", [lim([], 1, x, 20000) for x in (0, 8000, 10000, 14000)])
    if v != "xx07": d.close(); continue
    out = {}
    for x in range(8):
        r.load(); d.w(c["bt"], d.r(c["bt"]) & ~0xE0 | x << 5); d.wl(0xAD88, 0); d.wl(0xAD8A, 0); d.call(c["rated"], limit=60000); out[x] = [d.rl(0xAD88) // 10, d.rl(0xAD8A) // 10]
    print("  rated power by HR 0 b5-7:", out)
    d.close()
