#!/usr/bin/env python3
"""18kPV Micro-grid (HR 110 b2), App 0x1B + DSP 0x1C: what it does to the export limit, the frequency limits, the power cap that is used
(HR 176 or 177), and when the App asks to charge from the grid terminals.   Usage: . env.sh; python3 microgrid_18k.py"""
import os
import sys, struct
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dsplab"))
from rig18k import *
r = Rig(1); d = r.d; a = r.r.a; s = a.s; b110 = r.hr(110); b179 = r.hr(179)
M = lambda on: (110, b110 & ~4 | on << 2)
def w16(x, v): s.uc.mem_write(x, struct.pack("<H", v & 0xFFFF))
for on in (0, 1):
    a.load([M(on)]); print("HR 110 b2 = %d: App reads HR 27, 28, 42, 43, 46, 47, 50, 51 =" % on, [a.hr(x) for x in (27, 28, 42, 43, 46, 47, 50, 51)], "HR 21 = %x" % a.hr(21), "HR 103 =", a.hr(103))
    f = r.load([M(on)])
    for _ in range(3): d.call(0x8D077)                           # the DSP's own "generator on the grid terminals" flag
    for b in f + f: d.w(r.r.RX, *b); d.call(r.r.PARSE, al=4)
    print("   DSP: generator flag", bool(d.r(0x10BE9, 1)[0] & 0x80), " export limit %d W" % (d.rl(0x1173A) / 10), " connect %.2f-%.2f Hz" % (d.r(0x10A03, 1)[0] / 100, d.r(0x10A02, 1)[0] / 100))
def block(regs):
    a.load(regs); return [bytes(x) for x in a.blocks()]
for on in (0, 1):
    base = block([M(on), (176, 60), (177, 60)])
    for reg in (176, 177):
        x = block([M(on), (176, 60), (177, 60), (reg, 90)])
        print("HR 110 b2 = %d: changing HR %d changes frame bytes" % (on, reg), [(i, j) for i in range(len(x)) for j in range(64) if x[i][j] != base[i][j]][:4])
SOC, VBAT, FLAG, COUNT, CMD = [struct.unpack("<I", s.uc.mem_read(x, 4))[0] for x in (0x08010C04, 0x08010C10, 0x08010C1C, 0x08010C20, 0x080109D8)]
def ask(on, soc, volt, sel, passes=30):
    a.load([M(on), (179, b179 & ~0x200 | sel << 9), (194, 480), (195, 540), (196, 40), (197, 80)])
    a.b(SOC, soc); w16(VBAT, volt); a.b(FLAG, 0); w16(COUNT, 14990)
    for x in (0x20009B26, 0x200098D4, 0x200098D5): a.b(x, 0)
    for _ in range(passes): s.call(0x0800FE50, (0, 0, 0, 0))
    return a.b(FLAG)
print("charge request with HR 194-197 = 48.0 V, 54.0 V, 40 %, 80 %; pass counter started at 14990 of 15000; HR 179 b9 selects SOC (0) or voltage (1)")
for sel in (0, 1):
    for on in (0, 1): print("  HR 179 b9 = %d, Micro-grid %d: SOC 39/41/79/80/90 at 60 V:" % (sel, on), [ask(on, x, 600, sel) for x in (39, 41, 79, 80, 90)], " 47.9/53.9/54.0/60 V at SOC 90:", [ask(on, 90, x, sel) for x in (479, 539, 540, 600)])
print("  only 5 passes:", ask(1, 41, 600, 0, 5))
d.close()
