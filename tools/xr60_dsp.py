#!/usr/bin/env python3
"""XR 60: the ARM image and the DSP image run together. FCAA-07xx in tools/arm_sim.py, FCAA-xx09 in tools/dsp_emu.py.

  telemetry         DSP variable -> IR. Seeds the DSP's variables at random, lets the DSP build its telemetry frame,
                    hands the frame to the ARM's own parser and reads the input registers over Modbus. Prints the
                    DSP variable each register follows.
  settings [HR...]  HR -> DSP variable. Writes a holding register over Modbus, lets the ARM build its settings frames,
                    runs the DSP's own parser on them and prints the DSP variables that changed.

Needs the ARM image (see tools/xr60_trace.py) and a Ghidra project with the DSP image (see tools/dsp_emu.py).
"""
import os
import random
import struct
import sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp_emu import DspSim, DspError
from write6k import WriterXR

TX, RX = 0x12dc0, 0x12d80                       # DSP frame buffers, one byte per word
BUILD, PARSE = 0x9c7ff, 0x9ba25                 # DSP: telemetry record / settings block
ARM_FRAME, ARM_TAGS = 0x2000e470, 0x080197b0    # ARM: received frame, telemetry parser
ARM_BLOCK, ARM_BUILD, ARM_BUF = 0x2000eb54, 0x0801b154, 0x2000df80
STUB = 0xa1931                                  # any DSP function; hooked, so it only returns
RATING = 12                                     # rated-power code of an 18.0 kW unit
BITS = (21, 110, 120, 179, 226, 231, 233)       # switch registers: tested one bit at a time


# ---------------------------------------------------------------- ARM side
def arm():
    """The ARM, with the rated-power code set as xr60_trace.py scales does."""
    w = WriterXR()
    s = w.sim
    b0, b3 = s.rbytes(0x2000d570, 1)[0], s.rbytes(0x2000d573, 1)[0]
    s.uc.mem_write(0x2000d570, bytes([(b0 & 0x1f) | ((RATING & 7) << 5)]))
    s.uc.mem_write(0x2000d573, bytes([(b3 & 0xfe) | (RATING >> 3)]))
    s.uc.mem_write(0x2000ebb7, bytes([RATING]))
    s.call(0x08021a38, ())
    s.uc.mem_write(0x2000ebb7, bytes([RATING]))
    w.snap = s.snapshot()
    return w


def blocks(s):
    out = []
    for t in range(9):
        s.uc.mem_write(ARM_BLOCK, bytes([t]))
        s.uc.mem_write(ARM_BUF, b"\0" * 80)
        s.call(ARM_BUILD, (4,))
        out.append(bytes(s.rbytes(ARM_BUF, 80)))
    return out


def frames_job(regs):
    """{(hr, value): changed settings blocks} for a few accepted values of each register."""
    w = arm()
    s = w.sim
    s.restore(w.snap)
    base = blocks(s)
    s.restore(w.snap)
    cur = w.bank()
    out = {}
    for r in regs:
        v0 = cur[r]
        vals = [v0 ^ 1 << b for b in range(16)] if r in BITS else \
            [v0 + d for d in (1, 2, 5, 10, 50, 100, -1, -2, -5, -10, -50, -100)] + [1, 2, 3, 20, 45, 60, 80, 100, 150]
        n = 0
        for v in dict.fromkeys(vals):
            if not 0 <= v <= 0xffff or v == v0:
                continue
            try:
                x = w.write(r, v)
            except Exception:                                       # noqa: BLE001 - some handlers need hardware
                continue
            if x["exception"] is not None or x["error"]:
                continue
            f = blocks(s)
            out[r, v0, v] = [(t, f[t]) for t in range(9) if f[t] != base[t]]
            n += 1
            if n == 6 and r not in BITS:
                break
    return base, out


# ---------------------------------------------------------------- DSP side
def put(d, block):
    d.w(RX, *block[:48])
    d.call(PARSE, al=4, limit=60000)


RAM = (0x11000, 0x2000)                         # DSP variables


def cmd_settings(args):
    regs = [int(a) for a in args] or list(range(11, 256))
    regs = [r for r in regs if r not in (11, 12, 13, 14, 15)]
    n = 4
    with Pool(n) as p:
        res = p.map(frames_job, [regs[i::n] for i in range(n)])
    base, todo = res[0][0], {}
    for _, o in res:
        todo.update(o)
    with DspSim() as d:
        for _ in range(3):
            for b in base:
                put(d, b)
        d.snapshot()
        for b in base:                          # what changes with no setting changed: counters
            put(d, b)
        b0 = d.r(*RAM)
        d.restore()
        r0 = d.r(*RAM)
        skip = {i for i in range(RAM[1]) if b0[i] != r0[i]} | {i for i in range(RAM[1]) if RX - 0x11000 <= i < RX - 0x11000 + 0x40}
        for (r, v0, v), ch in sorted(todo.items()):
            if not ch:
                print("HR %d %d -> %d: not in any settings frame" % (r, v0, v))
                continue
            d.restore()
            try:
                for _, b in ch:
                    put(d, b)
            except DspError as e:
                print("HR %d %d -> %d: %s" % (r, v0, v, e))
                continue
            x = d.r(*RAM)
            print("HR %d %d -> %d: block %s; %s" % (r, v0, v, ",".join(str(t) for t, _ in ch), " ".join(
                "%05x:%d->%d" % (0x11000 + i, r0[i], x[i]) for i in range(RAM[1]) if x[i] != r0[i] and i not in skip) or "nothing changed"))


# ---------------------------------------------------------------- DSP variables -> IR
# the telemetry builder's own inputs: (address, kind). f32 = float, u32 = two words, u16 = one word
WORDS = [(a, "f32") for a in (0x12706, 0x12708, 0x1270a)] + \
    [(a, "u32") for a in (0x1279a, 0x1279c, 0x1279e, 0x12798, 0x12796, 0x119de, 0x119e8, 0x119ee, 0x119f0, 0x119f2, 0x119f4,
                          0x119f6, 0x11a1a, 0x11a1c)] + \
    [(a, "u16") for a in (0x127f9, 0x127a7, 0x127a6, 0x127ab, 0x127a8, 0x11895, 0x11896, 0x11966, 0x11967, 0x11880, 0x11884,
                          0x11885, 0x11886, 0x11898, 0x11899, 0x1189a, 0x11a07, 0x11a1e, 0x11a1f, 0x11a21, 0x11a22, 0x11eb1,
                          0x11eb0, 0x11eb3, 0x11eb7, 0x1220f, 0x12827, 0x12828, 0x1282b)]


def cmd_telemetry(_):
    w = arm()
    s = w.sim
    RND = random.Random(1)
    hits = {}
    with DspSim() as d:
        d.hook(STUB)
        for p in (0x1285e, 0x1286c):            # two real-time-clock calls through RAM pointers, set at startup
            d.wl(p, STUB)
        for n in range(6):
            v = {}
            for a, k in WORDS:
                v[a] = RND.randrange(200, 1500)
                if k == "f32":
                    d.wl(a, struct.unpack("<I", struct.pack("<f", v[a]))[0])
                elif k == "u32":
                    v[a] *= 40
                    d.wl(a, v[a])
                else:
                    d.w(a, v[a])
            for tag in range(8):
                d.w(TX, *[0] * 50)
                try:
                    d.call(BUILD, al=8, ah=tag)
                except DspError as e:
                    if not n:
                        print("tag %d: %s" % (tag, e))
                    continue
                f = bytes(x & 0xff for x in d.r(TX + 8, 40))
                s.restore(w.snap)
                s.uc.mem_write(ARM_FRAME, f + b"\0" * 16)
                s.call(ARM_TAGS, (0,))
                ir = w.bank("ir")
                for a, k in WORDS:
                    for nm, x in (("", v[a]), (" / 10", v[a] // 10)):
                        h = {i for i in range(500) if ir[i] == x}
                        key = (tag, a, k, nm)
                        hits[key] = h if key not in hits else hits[key] & h
    for (tag, a, k, nm), h in sorted(hits.items()):
        if h:
            print("record %d: %05x (%s)%s -> IR %s" % (tag, a, k, nm, ", ".join(map(str, sorted(h)))))


if __name__ == "__main__":
    cmds = {"telemetry": cmd_telemetry, "settings": cmd_settings}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    cmds[sys.argv[1]](sys.argv[2:])
