#!/usr/bin/env python3
"""
18kPV power / energy / state emulation probes (read-only RE tool).

Reproduces the emulated checks behind the 18kPV sections of
docs/wiring/ARM-UART5-dongle/IR000-State.md, IR028_059-energy-counters.md,
IR121_126-generator.md and IR153_235-beyond-spec.md (FAAB-1Bxx_20240528_App):

  publish   sub_08011850: which power registers (IR 7-11, 16, 17, 24, 25) are
            served for each IR 0 code (every source power seeded distinct)
  gates     sub_0800e0e4: which energy accumulators move for each IR 0 code
  steps     sub_0800e0e4: Egen (IR 124-126) / Eload (IR 171-173) / Etouser (IR 37)
            stepping and their gates, accumulator preset one tick short
  load      sub_08033d4c + the IR 170 tail of sub_08020b8e: IR 114 / VP 504D
            (LCD home load) vs IR 170 per load branch

Usage:  python3 tools/emu18k_power.py {publish|gates|steps|load} [--dc 0x80]
Image:  reference/FAAB-1Bxx_20240528_App.bin (LXP_FACTORY_IMAGE). Nothing is written.
"""
import argparse, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trace18k as T

STATE = 0x20009aff
CODES = [0x00, 0x01, 0x02, 0x03, 0x04, 0x08, 0x0c, 0x10, 0x11, 0x14, 0x19, 0x20, 0x28,
         0x40, 0x60, 0x80, 0x88, 0xc0, 0xff]
RAW = dict(Pinv=0x20009830, Prec=0x20009834, P9838=0x20009838, Peps=0x20009840, Seps=0x2000984c,
           Pgen=0x20009858, Pload=0x2000985c, Ppv1=0x20009860, Ppv2=0x20009864, Ppv3=0x20009868,
           Pchg=0x2000986c, Pdis=0x20009870, Ptogrid=0x20009874, Ptouser=0x20009878)
SERVED = dict(IR7=0x20009890, IR8=0x20009894, IR9=0x20009898, IR10=0x200098a0, IR11=0x200098ac,
              IR16=0x200098b0, IR17=0x2000989c, IR24=0x200098a4, IR25=0x200098a8)
ENERGY = {0x20007cec: "Echg IR33", 0x20007dec: "Edis IR34", 0x20007eec: "Epv1", 0x20007fec: "Epv2",
          0x200080ec: "Epv3", 0x200081ec: "Einv IR31", 0x200082ec: "Erec IR32", 0x200083ec: "Eeps IR35",
          0x200085ec: "Etogrid IR36"}
IMPORT = 0x200084ec                     # Etouser block; also hosts the Pgen (+0xa8) and Pload (+0xb0) integrators
GEN_INPUT, AC_FLAGS, AC_EN = 0x20009b25, 0x200098dc, 0x200089b7


def rd(s, a): return struct.unpack("<i", s.rbytes(a, 4))[0]


def publish(t, dc):
    s = t.sim
    vals = {k: (i + 1) * 1111 for i, k in enumerate(("Ppv1", "Ppv2", "Ppv3", "Pinv", "P9838", "Prec",
                                                      "Pchg", "Pdis", "Peps", "Seps"))}
    name = {v: k for k, v in vals.items()}
    print(f"0x200098dc={dc:#x}; sources {vals}")
    for c in CODES:
        s.restore(t.snap)
        for k, v in vals.items(): s.w32(RAW[k], v)
        for a in SERVED.values(): s.w32(a, 0xdead)
        s.wbytes(0x20009ae6, b"\0\0"); s.wbytes(AC_FLAGS, bytes([dc])); s.wbytes(STATE, bytes([c]))
        s.call(0x08011851, ())
        row = []
        for k, a in SERVED.items():
            v = rd(s, a)
            row.append(f"{k}={name.get(v, 'keep' if v == 0xdead else v)}")
        print(f"{c:#04x} " + " ".join(row))


def gates(t, dc):
    s = t.sim
    for c in CODES:
        s.restore(t.snap)
        for i, a in enumerate(RAW.values()): s.w32(a, 1000 * (i + 2))
        s.wbytes(AC_FLAGS, bytes([dc])); s.wbytes(STATE, bytes([c]))
        before = {b: s.rbytes(b + 0xa0, 4) for b in ENERGY}
        s.call(0x0800e0e5, ())
        moved = [n for b, n in ENERGY.items() if s.rbytes(b + 0xa0, 4) != before[b]]
        print(f"{c:#04x} " + ", ".join(moved))


def steps(t):
    s = t.sim
    def run(state, gen, dc, pgen, pload, ptouser):
        s.restore(t.snap)
        s.w32(RAW["Pgen"], pgen); s.w32(RAW["Pload"], pload); s.w32(RAW["Ptouser"], ptouser)
        s.wbytes(GEN_INPUT, bytes([gen])); s.wbytes(AC_FLAGS, bytes([dc])); s.wbytes(STATE, bytes([state]))
        for off in (0xa0, 0xa8, 0xb0): s.w32(IMPORT + off, 7_200_000)       # one tick short of 0.1 kWh
        s.call(0x0800e0e5, ())
        h = lambda a: int.from_bytes(s.rbytes(a, 2), "little")
        return f"IR37={h(IMPORT)} IR124={h(IMPORT + 2)} IR125/126={rd(s, IMPORT + 0xac)} " \
               f"IR171={h(IMPORT + 0xb8)} IR172/173={rd(s, IMPORT + 0xb4)}"
    for name, args in (("gen input, Pgen 500 W", (0x10, 1, 0, 5000, 0, 0)),
                       ("AC couple engaged (bit 6), Pgen 500 W", (0x10, 0, 0x40, 5000, 0, 0)),
                       ("flag bit 7, Pgen 500 W", (0x10, 0, 0x80, 5000, 0, 0)),
                       ("no gate, Pgen 500 W", (0x10, 0, 0, 5000, 0, 0)),
                       ("gen input, Pgen 90 W", (0x10, 1, 0, 900, 0, 0)),
                       ("Pload 500 W, state 0x10", (0x10, 0, 0, 0, 5000, 0)),
                       ("Pload 500 W, state 0x00", (0x00, 0, 0, 0, 5000, 0)),
                       ("Pload 90 W", (0x10, 0, 0, 0, 900, 0)),
                       ("Ptouser 500 W", (0x10, 0, 0, 0, 0, 5000))):
        print(f"{name:40s} {run(*args)}")


def load(t):
    s = t.sim
    v = dict(Pinv=60000, Prec=5000, Peps=20000, Ptouser=30000, Ptogrid=1000, Pgen=40000)
    served = dict(IR16=50000, IR17=4000, IR24=21000)
    print("0.1 W seeds: raw", v, "served", served)
    def run(name, gen, acen, dc, state):
        s.restore(t.snap)
        for k, x in v.items(): s.w32(RAW[k], x)
        for k, x in served.items(): s.w32(SERVED[k], x)
        s.wbytes(GEN_INPUT, bytes([gen])); s.wbytes(STATE, bytes([state])); s.wbytes(AC_FLAGS, bytes([dc]))
        b = s.rbytes(AC_EN, 1)[0]; s.wbytes(AC_EN, bytes([(b | 8) if acen else (b & ~8 & 0xff)]))
        s.call(0x08033d4d, ())                                  # LCD shadow filler (writes IR 114, VP 504D)
        ir114 = rd(s, 0x200098c0); hi, lo = s.rbytes(0x20007028 + 0x9a, 2)
        s.call(0x08021a55, ())                                  # IR 170 tail of sub_08020b8e
        ir170 = rd(s, RAW["Pload"])
        print(f"{name:40s} VP504D={hi << 8 | lo:6d} IR114={ir114 // 10:6d} IR170={ir170 // 10:6d} "
              f"IR170-Peps={(ir170 - v['Peps']) // 10:6d}  (W)")
    run("grid, AC couple off", 0, 0, 0, 0x10)
    run("AC couple enabled, not engaged", 0, 1, 0, 0x10)
    run("AC couple enabled + engaged, on-grid", 0, 1, 0x40, 0x10)
    run("AC couple engaged, off-grid 0x40", 0, 1, 0x40, 0x40)
    run("generator input", 1, 0, 0, 0x10)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("probe", choices=("publish", "gates", "steps", "load"))
    ap.add_argument("--dc", type=lambda x: int(x, 0), default=0, help="0x200098dc flags (publish/gates)")
    a = ap.parse_args()
    t = T.Tracer()
    {"publish": lambda: publish(t, a.dc), "gates": lambda: gates(t, a.dc),
     "steps": lambda: steps(t), "load": lambda: load(t)}[a.probe]()


if __name__ == "__main__":
    main()
