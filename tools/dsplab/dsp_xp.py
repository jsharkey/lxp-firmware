#!/usr/bin/env python3
"""12000XP / 6000XP DSP: neutral-ground bond relay (HR 226 b4), Green function (HR 110 b14) and the "generator delay" gate.

Settings are written over Modbus to the factory App; its own frames go through the DSP's parser (tools/dsplab/rig_xp.py); then the
DSP routine that owns the output runs alone on seeded readings.  Usage: . env.sh; python3 dsp_xp.py xx09|x12   (one Ghidra start)
xx09 = 12000XP App 0x07 + DSP 0x09, x12 = 6000XP App 0x12 + DSP 0x12. One pass of the Green routine = 20 ms.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dsplab"))
from rig_xp import Xp
import exp_xp
X = {
 "xx09": dict(debc=0x9DEBC, grid=0x9CAEF, gen=0x9DCCB, role=0xB426, isr=0x9191C, hooks=(0x9D2B, 0x9DDF7, 0x9DE6A), on=0x7F03, off=0x7F05, bit=5, ae1=0xADC1, lead=0xADC9,
    green=0x997DA, mode=0xADE8, meas=0xB22A, lvl=0xADC1, tot=0xAC28, legs=(0xAC2E, 0xAC30), itot=0xAC02, ilegs=(0xAC1A, 0xAC1C), pv=0xB300, w14=0xB2C0, ae02=0xAE02,
    ctr=(0xB2D0, 0xB2D1, 0xB2D2, 0xB2D3), off3=0xADC0, hdr=0x9DA5E, rx=0xAD13, dbit=8, leave=0x9A779, go=0x987D7, st=0xADD2, src=0xADD3, w93b=0xB413, ex=0xAE1C),
 "x12": dict(debc=0x3F4733, grid=0x3F46C1, gen=0x3F46FE, role=0x9CAC, isr=0x3F49D9, hooks=(), on=0x6FC2, off=0x6FC4, bit=12, ae1=0x9AC4, lead=0x9AC9,
    green=0x3F1A40, mode=0x9AE0, meas=0x9B74, lvl=0x9AC4, tot=0x9710, legs=(0x9716, 0x9718), itot=0x96F0, ilegs=(0x9702, 0x9704), pv=0x9C48, w14=0x9C07, ae02=0x9B02,
    ctr=(0x9C06, 0x9C09, 0x9C23, 0x9C1E), off3=0x9AC5, hdr=0x3EEA74, rx=0x98D3, dbit=0x80, leave=0x3EF6A8, go=0x3EF726, st=0x9AD2, src=0x9AD3, w93b=0x9C85, ex=0x9B12),
}
ver = sys.argv[1]; c = exp_xp.IM[ver]; x = X[ver]
r = Xp(c.get("m", "12k"), dsp=c["dsp"], parse=c["parse"], rx=c["rx"]); d = r.d
v0 = {n: r.hr(n) for n in (110, 226)}

def p(*a): print(*a, flush=True)

print("==", ver, "neutral-ground bond relay")
def relay():
    d.w(x["on"], 0); d.w(x["off"], 0); d.hook(*x["hooks"])
    try: d.call(x["isr"], limit=400)
    except Exception as e: pass
    a, b = d.r(x["on"]) >> x["bit"] & 1, d.r(x["off"]) >> x["bit"] & 1
    return "CLOSED" if a and not b else "open" if b and not a else "? %d%d" % (a, b)
for on in (0, 1):
    for role, rn in ((2, "single/master"), (4, "other parallel unit")):
        r.load([(226, v0[226] & ~16 | on << 4)]); d.w(x["role"], role); d.w(x["lead"], 5); d.w(x["ae1"], 0); out = []
        out.append(("standby", relay())); d.call(x["debc"], al=1); out.append(("starts its own output", relay()))
        d.call(x["grid"], al=1); out.append(("grid relay closes", relay())); d.call(x["grid"], al=0); d.call(x["debc"], al=1); out.append(("grid gone, own output", relay()))
        d.call(x["gen"], al=1); out.append(("generator relay closes", relay()))
        p("  HR 226 b4 = %d, %s: " % (on, rn) + ", ".join("%s: %s" % o for o in out))

print("== Green function (raw power 0.1 W)")
def seed(green=1, mode=0x40, tot=0, leg=0, st14=0, volt=None):
    r.load([(110, v0[110] & ~0x4000 | green << 14)] + ([(90, volt)] if volt else []))
    d.w(x["ae02"], d.r(x["ae02"]) | 4); d.w(x["mode"], mode); d.w(x["meas"], 1); d.w(x["lvl"], 2); d.w(x["pv"], 0)
    d.wl(x["tot"], tot); [d.wl(a, leg) for a in x["legs"]]; [d.w(a, 0) for a in x["ctr"]]; d.w(x["w14"], st14 << 8)
    [d.wl(a, 0) for a in (x["itot"],) + x["ilegs"]]
bit8 = lambda: d.r(x["w14"]) >> 8 & 1
def passes(want, top):
    for n in range(1, top + 1):
        d.call(x["green"])
        if bit8() == want: return n
    return None
seed(); p("  idle: switches off after passes:", passes(1, 700))
seed(0); p("  CONTROL function off:", passes(1, 520))
seed(mode=0x10); p("  CONTROL on grid:", passes(1, 520))
def edge(f, lo, hi):          # highest value that still gives True
    while hi - lo > 1:
        m = (lo + hi) // 2
        if f(m): lo = m
        else: hi = m
    return lo
def sleeps(volt=None, **k):
    seed(volt=volt, **k); d.w(x["ctr"][0], 499); d.call(x["green"]); return bit8() == 1
p("  highest total load that counts as idle: %.1f W" % (edge(lambda v: sleeps(tot=v), 0, 2000) / 10))
p("  highest load on one leg:                %.1f W" % (edge(lambda v: sleeps(leg=v), 0, 2000) / 10))
def wake(which, v, n):
    seed(st14=1)
    d.wl(x["itot"], v) if which == "tot" else d.wl(x["ilegs"][0], v)
    for _ in range(n): d.call(x["green"])
    return bit8() == 0
for w in ("tot", "leg"):
    p("  wakes on %s from %.1f W in 5 passes, from %.1f W in 1 pass" % (w, (edge(lambda v: not wake(w, v, 5), 0, 3000) + 1) / 10, (edge(lambda v: not wake(w, v, 1), 0, 3000) + 1) / 10))
seed(st14=1); pat = []
for _ in range(320): d.call(x["green"]); pat.append(d.r(x["off3"]) >> 2 & 1)
runs = []; 
for b in pat:
    if runs and runs[-1][0] == b: runs[-1][1] += 1
    else: runs.append([b, 1])
p("  while asleep, output blocked flag (value, passes):", runs, "still asleep:", bit8())
seed(st14=1); d.w(x["pv"], 0x800); d.call(x["green"]); a = bit8(); [d.call(x["green"]) for _ in range(5)]; p("  PV wake (IR 535 b11): after 1 / 6 passes asleep =", a, bit8())
seed(st14=1); d.w(x["mode"], 0x10); d.call(x["green"]); p("  grid back (mode 0x10): asleep =", bit8())

print("== generator delay bit from the App's frame header against the DSP's AC relay decisions (AC source = generator)")
def gate(delay, src=0x80):
    r.load([]); d.w(x["rx"], x["dbit"] if delay else 0); d.call(x["hdr"])
    a = 1; d.w(x["ae02"], d.r(x["ae02"]) & 0x7EEF)
    d.w(x["src"], 0x1000 | src | 0x120); d.w(x["st"], 0x8000); d.w(x["w14"], 0x4800 | 1); d.w(x["w93b"], 0); d.w(x["ex"], 0); d.w(x["pv"], 0); d.w(x["role"] + 1, 0x8000)
    stay = d.call(x["leave"]) & 0xFFFF; go = d.call(x["go"]) & 0xFFFF
    return dict(leave_AC=stay, go_on_AC=go)
for dl in (0, 1): p("  generator is the source, delay bit %d:" % dl, gate(dl))
for dl in (0, 1): p("  CONTROL grid is the source, delay bit %d:" % dl, gate(dl, 0x40))
