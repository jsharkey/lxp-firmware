#!/usr/bin/env python3
"""
The same DSP frames and settings through every 18kPV App image: which input registers come out different? (read-only RE tool)

    REGVER_DIR=... python3 scen.py run [PART ...]      # writes ir-NAME.json for each image: {scenario: {register: value}}
    REGVER_DIR=... python3 scen.py show SCENARIO REG   # one register on all images
    REGVER_DIR=... python3 scen.py steps [REG ...]     # every place where neighbouring images answer differently

A scenario is settings (func 0x06), pokes (RAM of the reference image, carried over), and one set of DSP frames that repeats while the image's own tasks run
for 2.5 s. All inputs are the same on all images. Registers are read through the Modbus dispatcher. Controls: "marks" must move IR 1-3 and 7-9 to the
sent values on every image, and "silence" (no frames) must leave them 0.
"""
import functools
import json
import re
import os
import sys

import verlab as V

OUT = os.path.join(os.environ.get("REGVER_DIR", "."), "verlab")


def be(v, n):
    return list((v & (1 << 8 * n) - 1).to_bytes(n, "big"))


# name: (record, first byte, length). Powers are 0.1 W, big-endian
FIELDS = dict(vpv1=(0, 1, 2), pv1=(0, 3, 4), vpv2=(0, 7, 2), pv2=(0, 9, 4), dsp=(0, 17, 1), vpv3=(0, 18, 2), pv3=(0, 20, 4),
              vbat=(1, 5, 2), pchg=(1, 7, 4), pdis=(1, 11, 4), fgrid=(1, 15, 2), fgen=(1, 18, 2), vgen=(1, 20, 2), vl1=(1, 22, 2), vl2=(1, 24, 2),
              vgrid=(2, 1, 2), iinv=(2, 3, 2), pinv=(2, 5, 4), prec=(2, 9, 4), ctout=(2, 15, 4), ctin=(2, 19, 4), pgen=(2, 23, 4),
              veps=(3, 1, 2), peps=(3, 3, 4), eps1=(3, 7, 4), eps2=(3, 11, 4), iinv2=(3, 17, 2), veps1=(3, 19, 2), veps2=(3, 21, 2),
              src=(4, 9, 1), f4=(4, 10, 1), role=(4, 22, 1), units=(4, 23, 1), f5=(5, 20, 1),
              g0=(7, 1, 2), g1=(7, 3, 2), g2=(7, 5, 2), g3=(7, 7, 2), g4=(7, 9, 2), g5=(7, 11, 2), g6=(7, 13, 2), g7=(7, 15, 2), g8=(7, 17, 2), g9=(7, 19, 2))
BASE = dict(vpv1=3000, pv1=20000, vpv2=3000, pv2=20000, dsp=0x2B, vpv3=3000, pv3=10000, vbat=530, pchg=3000, pdis=3000, fgrid=6000, fgen=6000, vgen=2400,
            vl1=1200, vl2=1200, vgrid=2400, iinv=2000, pinv=48000, prec=4000, ctout=0, ctin=0, pgen=0, veps=2400, peps=15000, eps1=8000, eps2=7000, iinv2=2100,
            veps1=1200, veps2=1210)


def frames(kw):
    out = {}
    for k, v in {**BASE, **kw}.items():
        rec, at, n = FIELDS[k]
        for i, b in enumerate(be(v, n)):
            out.setdefault(rec, {})[at + i] = b
    return out


GEN, GB, MASTER = 0x40, 0x04, 0x04                       # record 4 byte 9: generator is the input; record 5 byte 20: GridBOSS generator; record 4 byte 10: master
S = {}


def s(name, state=4, hr=(), us=True, model=None, seed=None, ms=2500, **kw):
    S[name] = dict(state=state, hr=dict(hr), us=us, model=model, seed=seed, ms=ms, kw=kw)


CT = {"b1": 1}                                           # HR 1 bit 0: grid CT in use
s("marks", hr=CT)
for st in (0x10, 0x14, 0x20, 0x28, 0x40, 0x60, 0x80, 0x88, 0xC0):
    s("state%02x" % st, state=st, hr=CT)
for p in (400, 600, 900, 1010, 1100, 5000):
    s("in%d" % p, hr=CT, ctin=p, pinv=0, prec=0)
    s("out%d" % p, hr=CT, ctout=p)
    s("load%d" % p, hr=CT, pinv=p, prec=0)
for st in (4, 0x20, 0x40, 0x60, 0x80, 0x88, 0xC0):
    for nm, f4, f5, units in (("master1", MASTER, 0, 1), ("master3", MASTER, 0, 3), ("slave3", 0, 0, 3), ("gbload3", 0x80, 0, 3), ("gbload1", 0x80, 0, 1)):
        s("%s_%02x" % (nm, st), state=st, hr=CT, ctin=5000, f4=f4, f5=f5, units=units, role=0x10, g0=0x65, g1=0xC9, g2=0x12D, g3=0x3E9, g4=0x7D1, g5=0xBB9, g6=0xFA1,
          g7=0x1389, g8=0x1771, g9=0x1B59)
for p in (-30000, -1200, 0, 1340, 1350, 1360, 30000):
    for nm, src, hr, f5 in (("grid", 0, {}, 0), ("gen", GEN, {}, 0), ("ac", 0, {"b179": 0x800}, 0), ("gbac", 0, {}, 0x08)):
        s("pgen%d_%s" % (p, nm), hr={**CT, **hr}, src=src, pgen=p, f5=f5, ctin=5000)
for d in (0x1E, 0x1F):
    s("pgen-30000_dsp%02x" % d, hr=CT, src=GEN, pgen=-30000, dsp=d, ctin=5000)
for bit in range(8):
    s("f5_%d" % bit, hr=CT, f5=1 << bit if bit else 0, pgen=30000, ctin=5000)
    s("f5_%d_gb" % bit, hr={**CT, "b226": 0x400}, f5=1 << bit if bit else 0, pgen=30000, ctin=5000)
    s("f5_%d_gb_gen" % bit, hr={**CT, "b226": 0x400}, f5=1 << bit if bit else 0, pgen=30000, ctin=5000, src=GEN)
    s("f5_%d_offgrid" % bit, state=0x40, hr=CT, f5=1 << bit if bit else 0, pgen=30000, ctin=5000)
s("nolegs", state=0x40, hr=CT, us=False)
s("nolegs11", state=0x40, hr=CT, us=False, model=11)
s("legs11", state=0x40, hr=CT, us=True, model=11)
for nm, kw in (("import750", dict(ctin=750)), ("import1100", dict(ctin=1100)), ("export750", dict(ctout=750)), ("export1100", dict(ctout=1100)),
               ("load750", dict(pinv=750, prec=0)), ("load1100", dict(pinv=1100, prec=0)), ("gen750", dict(src=GEN, pgen=750, prec=0, pinv=0)),
               ("gen1100", dict(src=GEN, pgen=1100, prec=0, pinv=0)), ("nogen1100", dict(pgen=1100, prec=0, pinv=0)),
               ("genload", dict(src=GEN, pgen=4000, prec=4000, pinv=20000))):
    s("e_" + nm, hr=CT, seed="energy", **kw)
s("e_gbgen", hr={**CT, "b226": 0x400}, seed="energy", f5=4, pgen=30000)
s("e_gbgen_off", hr=CT, seed="energy", f5=4, pgen=30000)
s("e_acoff", state=0x40, hr={**CT, "b179": 0x800, "b21": 0x8000}, seed="energy", pgen=30000)
s("silence")


@functools.lru_cache(None)
def sources(name):
    kind, ir, hr = V.R.registers(name)
    return V.R.image(name).sources(kind, ir, "IR")


def SRC(world):
    return sources(world.name)


def wanted(world, sc):
    for k, v in sc["hr"].items():
        reg = int(k[1:])
        world.write(reg, world.hr(reg) | v)


def one(world, name):
    sc = S[name]
    if not sc["us"]:
        world.w(world.settings + 2, world.r(world.settings + 2) & ~8)
    if sc["model"] is not None:
        world.w(world.settings, world.r(world.settings) & 0xE0 | sc["model"])
    wanted(world, sc)
    if name != "silence":
        world.feed(frames(sc["kw"]), state=sc["state"])
    else:
        world.frames = {}
    if "b226" in sc["hr"]:                                    # HR 226 b10 is only taken once the DSP has told its version
        world.run(600)
        wanted(world, sc)
    if sc["seed"] == "energy":                                # the four rests of a 0.1 kWh, 500 short of the next count (one pass adds the power)
        world.run(1200)
        for reg, off in ((36, 0xA0), (37, 0xA0), (37, 0xA8), (37, 0xB0)):
            a = min(a for a, _ in SRC(world)[reg] if a > 0x20001000)
            assert world.r(a + off, 4) < 200000, (world.name, reg, world.r(a + off, 4))
            world.w(a + off, 7199500, 4)
    world.run(sc["ms"])
    v = world.bank(4, 0, 100) + world.bank(4, 100, 100)
    return {"ir": list(v), "dead": sorted(world.t.dead)}


def run(parts, only=os.environ.get("ONLY")):
    os.makedirs(OUT, exist_ok=True)
    for n in V.L.names(*(parts or ["FAAB"])):
        w = V.World(n)
        w.page = 6                                             # the screen's home page: IR 114 and 153 are only worked out while some pages show
        base, out, p = w.snap(), {}, os.path.join(OUT, "ir-%s.json" % n)
        if only:
            with open(p) as f:
                out = json.load(f)
        for name in S:
            if only and not re.search(only, name):
                continue
            w.back(base)
            w.turn = 0
            out[name] = one(w, name)
        with open(p, "w") as f:
            json.dump(out, f)
        ok = out["marks"]["ir"][:4][1:] == [3000] * 3 and out["silence"]["ir"][1:4] == [0] * 3
        print(V.ver(n), "controls", ok, "tasks stopped", {x for o in out.values() for x in o["dead"]}, flush=True)


def load():
    out = []
    for n in V.R.order()["FAAB"]:
        p = os.path.join(OUT, "ir-%s.json" % n)
        if os.path.exists(p):
            with open(p) as f:
                out.append((V.ver(n), json.load(f)))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2:])
    elif sys.argv[1] == "show":
        for v, d in load():
            print(v, [d[sys.argv[2]]["ir"][int(r)] for r in sys.argv[3:]])
    else:
        d, regs = load(), [int(x) for x in sys.argv[2:]]
        for (va, a), (vb, b) in zip(d, d[1:]):
            by = {}
            for name in S:
                if name not in a or name not in b:
                    continue
                for r, (x, y) in enumerate(zip(a[name]["ir"], b[name]["ir"])):
                    if x != y and (not regs or r in regs):
                        by.setdefault(r, []).append("%s %d>%d" % (name, x, y))
            for r, x in sorted(by.items()):
                print("%s -> %s IR %d: %d scenarios: %s" % (va, vb, r, len(x), "; ".join(x[:int(os.environ.get("MAX", 6))])))
