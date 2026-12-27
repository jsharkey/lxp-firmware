#!/usr/bin/env python3
"""12000XP App 0x07 and 6000XP App 0x12 as one unit of a parallel system: whole DSP frames (0x49, type 1) go in over USART2, Modbus over USART3,
both byte by byte through the App's own tasks (tools/modbus_wire.py). The frame's layout is docs/52's, for both models.

  . env.sh; python3 xp_parallel.py roles|sync|writes|silence [12000xp|6000xp]     1-3 min each, sync about 20

roles    what IR 4, 5, 81-84, 95, 97, 113 read for a role byte, HR 112 value, battery type and HR 110 bit 3
sync     which holding registers a settings echo with adopt bits changes, per tag; the control has the adopt bits clear
writes   writes on a slave: answer, value read back, range check
         (6000XP: in this rig only the first group, tag 4, is taken; why the others aren't was not found, so that proves nothing about them)
silence  a slave whose DSP stops sending tag 7, or everything: what the registers read after a while
"""
import os, random, sys
FW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); sys.path[:0] = [FW + "/tools", FW + "/tests"]
import modbus_wire as MW
from arm_sim_usart2 import build_frame
VER = {"12000xp": 3, "6000xp": 8}
IRS = (4, 5, 81, 82, 83, 84, 95, 97, 113)


def tag7(role, phase, addr, num, soc=77, soh=96, status=3, vbat=4444, cap=280):
    return {0x14: (7, 1), 0x15: (soc, 1), 0x16: (0, 1), 0x17: (status, 1), 0x18: (567, 2), 0x1a: (1111, 2), 0x1c: (2222, 2), 0x1e: (3333, 2),
            0x20: (vbat, 2), 0x22: (role, 1), 0x23: (addr << 3 | phase, 1), 0x24: (num, 1), 0x25: (cap, 2), 0x27: (soh, 1)}


class Unit:
    def __init__(s, model):
        s.m, s.w = model, MW.Wire(model, ticks=3000)
        s.tag0 = {0x14: (0, 1), 0x1e: (VER[model], 1)}
    def feed(s, *frames, gap=30):
        for f in frames:
            if s.m == "6000xp":                                  # its receive task takes nothing at this pace, so the frame goes into its buffer and to its own distributor (as in tools/parity6k.py)
                u = s.w.sim.uc; keep = u.context_save(); u.mem_write(0x20004af0, bytes(build_frame(f))); u.mem_write(0x20007342, b"\x54\0")
                s.w.sim.call(0x0802098a, ()); u.context_restore(keep); s.w.run(int((33 + gap) / s.w.ms) + 1); continue
            s.w.ports["usart2"].tx.clear(); s.w.send(bytes(build_frame(f)), "usart2"); s.w.run(int((33 + gap) / s.w.ms) + 1)
    def ir(s, *r): return {x: (s.w.read(4, x) or ["silent"])[0] for x in r}
    def hr(s, r): return (s.w.read(3, r) or [None])[0]
    def allhr(s):
        out = {}
        for b in range(0, 280, 40):
            v = s.w.read(3, b, 40)
            if isinstance(v, list): out.update({b + i: x for i, x in enumerate(v)})
        return out
    def wr(s, r, v): a = s.w.write(r, v); return "silent" if a is None else "exc %d" % a["exception"] if "exception" in a else "ok"
    def setup(s, h112, bt=2, shared=None):
        s.wr(0, s.hr(0) & ~0x300 | bt << 8); s.wr(112, h112)
        if shared is not None: s.wr(110, s.hr(110) & ~8 | shared << 3)


def roles(u):
    s0 = u.w.snapshot()
    print("no DSP frame at all, HR 112 = 0: IR", u.ir(*IRS), "HR 112, 113, 110:", u.hr(112), u.hr(113), hex(u.hr(110)))
    for label, h, role, bt, sh in (("standalone, lithium", 0, 1, 2, None), ("standalone, role byte 0", 0, 0, 2, None), ("master, lithium, shared", 1, 1, 2, 1), ("slave, lithium, shared", 1, 2, 2, 1),
                                   ("slave, lithium, not shared", 1, 2, 2, 0), ("master, 3-phase", 3, 1, 2, 1), ("slave, 3-phase", 3, 2, 2, 1), ("master, lead-acid, shared", 1, 1, 1, 1), ("slave, lead-acid, shared", 1, 2, 1, 1)):
        u.w.restore(s0); u.setup(h, bt, sh)
        for _ in range(4): u.feed(u.tag0, tag7(role, 2, 5, 3))
        v = u.ir(*IRS); print("%-28s IR %s = %#06x" % (label, v, v[113]), "HR 112/113 %s/%s" % (u.hr(112), u.hr(113)), flush=True)
    u.w.restore(s0)


def sync(u):
    s0 = u.w.snapshot(); u.setup(1)
    for _ in range(6): u.feed(u.tag0, tag7(2, 1, 2, 2))
    s1 = u.w.snapshot(); before = u.allhr()
    for tag, bits in ((4, 0x2), (6, 0x1c), (8, 0x100e0), (9, 0xc300), (10, 0x3c00), (15, 0x7e0000)):
        for gate in (0, bits) if tag in (4, 6) else (bits,):
            u.w.restore(s1); R = random.Random(tag)
            rnd = {o: (R.randrange(1, 255), 1) for o in range(0x15, 0x3c)}
            t4 = {0x14: (4, 1), 0x15: (gate >> 8 & 255, 1), 0x16: (gate & 255, 1)}
            if tag == 4: t4.update({k: v for k, v in rnd.items() if k > 0x16})
            hi = {0x14: (15, 1), 0x15: (gate >> 24, 1), 0x16: (gate >> 16 & 255, 1)}
            if tag == 15: hi.update({k: v for k, v in rnd.items() if k > 0x16})
            fr = [t4, hi]
            if tag not in (4, 15): fr.append({**rnd, 0x14: (tag, 1)})
            u.feed(*fr); u.feed(*fr); after = u.allhr()
            print("tag %2d adopt %#08x: %s" % (tag, gate, {k: (before[k], after[k]) for k in before if before[k] != after.get(k) and k not in (12, 13, 14)}), flush=True)
    u.w.restore(s0)


def writes(u):
    s0 = u.w.snapshot()
    for role in (1, 2):
        u.w.restore(s0); u.setup(1)
        for _ in range(4): u.feed(u.tag0, tag7(role, 1, 2, 2))
        print("role byte %d:" % role, {(r, v): (u.wr(r, v), u.hr(r)) for r, v in ((21, u.hr(21) ^ 2), (64, 55), (66, 101), (101, 800), (101, 3520), (101, 3521), (102, 900), (105, 15), (113, 2), (176, 1234), (176, 9991), (177, 20000), (112, 3), (112, 0), (110, u.hr(110) ^ 8))}, flush=True)
    u.w.restore(s0)


def silence(u):
    s0 = u.w.snapshot()
    for label, fr in (("tag 7 stops, tag 0 goes on", [u.tag0]), ("the DSP link is dead", [])):
        u.w.restore(s0); u.setup(1)
        for _ in range(6): u.feed(u.tag0, tag7(2, 1, 2, 2))
        print(label, "| before", u.ir(*IRS, 0, 60, 61, 62, 63))
        t = 0
        for until in (2000, 10000, 30000):
            while t < until:
                if fr: u.feed(*fr, gap=470); t += 500
                else: u.w.run(int(1000 / u.w.ms)); t += 1000
            print("   after %5d ms" % t, u.ir(*IRS, 0, 60, 61, 62, 63), flush=True)
    u.w.restore(s0)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "roles"
    for m in sys.argv[2:] or ("12000xp", "6000xp"):
        print("=====", m, what, flush=True); u = Unit(m); globals()[what](u)
