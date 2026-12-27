"""Two emulated 18kPV units (App 0x1B + DSP 0x1C each) on one parallel CAN bus, all frames in the images' own formats.

  . env.sh; python3 two18k.py [phase | sync | single | slow | gate | shared | battery | grid | silence | limits | all]

Most parts take 1-6 minutes, slow about 12; REGS=101,103 limits slow to those registers.

Per unit: Modbus writes go through the App's write handler, the App's own filler builds the ARM->DSP settings blocks, the DSP's own parser reads
them, the DSP's own CAN task body (0x9b826-0x9b823) runs with the events its kernel would deliver, every CAN frame it hands to its CAN driver is
given to the other unit's receive dispatcher, the DSP's telemetry builder makes the tag 0-9 records, the App's own parser stores them and the App's
own Modbus serializers answer. Not emulated: CAN hardware, the kernel's timing (one pass = one call), the hardware host line (its level is set
from the roles), DSP power control (measured values are put in the DSP's own variables).
One Ghidra process and one Unicorn hold both units: their RAM is swapped, so only one process is heavy."""
import os, struct, sys
ME = os.path.dirname(os.path.abspath(__file__)); FW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); W = os.environ["LXP_WORK"]
sys.path[:0] = [FW + "/tools", FW + "/tools/dsplab"]
sys.argv, ARGV = sys.argv[:1], sys.argv[1:]
import dsp_emu
def DspTap():
    return dsp_emu.DspSim()
class M1B:
    """addresses of App 0x1B + DSP 0x1C"""
    dsp = "lux0952_FAAB-xx1C_Para075_20240619"
    RX, PARSE, SYNC = 0x11940, 0x966c1, 0x97ae6                  # settings block buffer, parser, broadcast of changed settings
    TEL, BUILD, ABUF, APARSE = 0x11980, 0x97164, 0x2000952c, 0x08021b9c
    TASK, WAIT, INIT, HOST, RXDISP = 0x9b826, 0x9b823, 0x92bd1, 0x92b05, 0x933a9
    TX, TXID, TXD, MBOX = 0x9a6e2, 0x1190a, 0x11a88, 0x9a932
    ASER = 0x20009a4a                                            # short serial number the App sends to the DSP
    RING = {0x10f94: 0x11580, 0x10f96: 0x11580}
    ROLE, ADDR, SER, HEARD, LINK, STATE = 0x10c04, 0x10c06, 0x10c0f, 0x10c08, 0x10fc0, 0x10f86
class Bus:
    def __init__(s, m=M1B, names=("A", "B")):
        from settings18k import Arm
        os.environ["DSP_PROJECT"] = "%s/proj/%s/%s/%s.bin" % (W, m.dsp, m.dsp, m.dsp)
        s.m, s.d, s.a = m, DspTap(), Arm(); s.cur = None; s.lost = False; s.log = []
        s.d.cmd("tap", m.TX, m.TXID, 2, m.TXD, 8)
        s.hooks()
        s.ram0 = s.dump(); s.u = {}
        for i, n in enumerate(names):
            s.u[n] = {"dsp": list(s.ram0), "arm": s.a.s0, "in": []}
            s.use(n); [s.d.wl(k, v) for k, v in m.RING.items()]
            s.poke(n, m.ASER, 0x101 + i, 2); s.d.w(m.SER, 0x101 + i); s.d.call(m.INIT)
    def hooks(s): s.d.hook(0x9bcc7)
    def dump(s): return sum((s.d.r(0x10000 + k, 0x400) for k in range(0, 0x2000, 0x400)), [])
    def use(s, n):
        if s.cur == n: return
        if s.cur: s.u[s.cur]["dsp"] = s.dump(); s.u[s.cur]["arm"] = s.a.w.snap
        new, old = s.u[n]["dsp"], (s.u[s.cur]["dsp"] if s.cur else [None] * 0x2000)
        for k in range(0, 0x2000, 0x100):
            if new[k:k + 0x100] != old[k:k + 0x100]: s.d.w(0x10000 + k, *new[k:k + 0x100])
        s.a.w.snap = s.u[n]["arm"]; s.a.s.restore(s.a.w.snap); s.cur = n
    # ---- ARM side
    def write(s, n, r, v):
        s.use(n); x = s.a.w.write(r, v)
        if x["exception"] is None and not x["error"]: s.a.w.snap = s.a.s.snapshot()
        return x["exception"] is None and not x["error"]
    def hr(s, n, *regs): s.use(n); r = [s.a.hr(x) for x in regs]; s.a.s.restore(s.a.w.snap); return r if len(r) > 1 else r[0]
    def ir(s, n, *regs):
        s.use(n); T = s.a.w.T; m = s.a.s; m.restore(s.a.w.snap); m.call(T.SERIALIZER["ir"], (0, T.BANK, 0)); b = m.rbytes(T.BANK, 512); m.restore(s.a.w.snap)
        return [b[2 * r] | b[2 * r + 1] << 8 for r in regs]
    def ram(s, n, a, size=1): s.use(n); return int.from_bytes(s.a.s.rbytes(a, size), "little")
    def poke(s, n, a, v, size=1): s.use(n); s.a.s.wbytes(a, int(v).to_bytes(size, "little")); s.a.w.snap = s.a.s.snapshot()
    # ---- one round of a unit
    def host(s, n):
        """level of the 'a host is present' line, active low (GPIO word 0x7f09 b7), as the units' roles drive it"""
        up = any(u["dsp"][s.m.ROLE - 0x10000] == 1 for k, u in s.u.items() if k != s.cur) and not s.lost or s.d.r(s.m.ROLE) == 1
        s.d.w(0x7f09, 0x800 if up else 0x880); s.d.w(0x10c0d, int(up))
    def blocks(s):
        from settings18k import BUF, BLOCK_ID, FILL
        out = []
        for i in range(8):                                       # settings18k.Arm.blocks() stops at 6; block 7 carries HR 179 and the short serial number, without which the DSP never syncs
            s.a.s.wbytes(BUF, b"\0" * 64); s.a.b(BLOCK_ID, i); s.a.s.call(FILL, (4,)); out.append(bytes(s.a.s.rbytes(BUF, 64)))
        return out
    def settings(s, n):
        s.use(n)
        for b in s.blocks(): s.d.w(s.m.RX, *b); s.d.call(s.m.PARSE, al=4)
        s.d.call(s.m.SYNC); s.a.w.snap = s.a.s.snapshot()
    def can(s, n, events=0xd8):
        s.use(n); s.host(n); m = s.m
        for i, dat in s.u[n]["in"]:
            s.d.w(0x11aac, *dat); s.d.w(0x10fc1, 0)              # as the task does for each received frame
            s.d.w(0x10fc2, 0)
            s.d.call(m.RXDISP, al=i & 0xffff, ah=i >> 16, xar4=0x11aac)
        s.u[n]["in"] = []
        s.d.reg("ACC", events); s.d.cmd("seg", m.TASK, m.WAIT, 200000); s.sent(n)
    def sent(s, n):
        t = s.d.cmd("taps")
        for f in [] if t == "none" else t.split("/"):
            w = [int(x, 16) for x in f.split()]
            if len(w) < 10: continue
            i = w[0] | w[1] << 16; dat = [w[2 + 2 * k] | w[3 + 2 * k] << 8 for k in range(4)]; s.log.append((n, i, dat))
            if not s.lost:
                for k in s.u:
                    if k != n: s.u[k]["in"].append((i, dat))
    def telemetry(s, n, tags=range(10)):
        s.use(n)
        for t in tags:
            s.d.w(s.m.TEL, *[0] * 64); s.d.call(s.m.BUILD, al=0, ah=t); s.a.s.wbytes(s.m.ABUF, bytes(x & 255 for x in s.d.r(s.m.TEL, 64))); s.a.s.call(s.m.APARSE, (0,))
        s.a.w.snap = s.a.s.snapshot()
    def pas(s, k=1):
        for _ in range(k):
            for n in s.u: s.can(n)
    def run(s, k=1, passes=8):
        for _ in range(k):
            for n in s.u: s.settings(n)
            s.pas(passes)
            for n in s.u: s.telemetry(n)
    def st(s, n): s.use(n); m = s.m; return {k: hex(s.d.r(a)) for k, a in (("role", m.ROLE), ("addr", m.ADDR), ("heard", m.HEARD), ("link", m.LINK), ("state", m.STATE), ("w432", 0x10432), ("w433", 0x10433), ("w436", 0x10436))}

IRS = (0, 4, 5, 26, 27, 80, 81, 82, 83, 84, 97, 113, 114)
LI = 2 << 8 | 1 << 10                                                # HR 0 bits 8-14: lithium, brand 1
def pair(b, a112=1, b112=2, shared=True, us=False):
    """write the usual settings on both units as a person would, then let them find each other"""
    for n, v in (("A", a112), ("B", b112)):
        b.write(n, 112, 4 if v == 0 else v); b.write(n, 0, b.hr(n, 0) & 0xff | LI)
        b.write(n, 110, b.hr(n, 110) & ~8 | (8 if shared else 0))
    b.run(6)
def battery(b, n, own):
    """the App's battery routine (0x0800d974), with this unit's own BMS values (SOC %, 0.01 V) in RAM, None = no BMS"""
    b.use(n); s = b.a.s; soc, v = own or (0, 0)
    s.wbytes(0x200077cb, bytes([soc])); s.wbytes(0x2000773a, struct.pack("<H", v * 10)); s.wbytes(0x20009ae7, b"\0"); s.wbytes(0x20009ae6, b"\0")
    s.call(0x0800d974, (512,)); b.a.w.snap = s.snapshot()
def x_phase(b):
    print("standalone (nothing on the bus):"); b.lost = True
    for v in (1, 3, 2, 4):
        b.write("A", 112, v); b.run(4); print("  HR 112 written %d reads %d, HR 113 %d, HR 114 %d, IR 113 %#06x" % (v, *b.hr("A", 112, 113, 114), b.ir("A", 113)[0]), b.st("A")["role"], b.st("A")["w432"], b.st("A")["w433"], "IR 60-63", b.ir("A", 60, 61, 62, 63))
    b.lost = False
    for a, c in ((1, 2), (0, 2), (3, 2), (1, 1), (2, 2)):
        for n, v in (("A", a), ("B", c)): b.write(n, 112, 4 if v == 0 else v)
        for ph in ((1, 1), (1, 2), (2, 3)):
            for n, v in zip("AB", ph): b.write(n, 113, v)
            # the DSP finds its phase itself: bits 0-2 of 0x10f84 / 0x10fda are set by hand to stand for its measurement
            for n, v in zip("AB", ph): b.use(n); b.d.w(0x10f84, b.d.r(0x10f84) & ~7 | v)
            b.run(4)
            print("HR 112 = %d/%d, DSP phase %s:" % (a, c, ph), "; ".join("%s HR 112 %d HR 113 %d HR 114 %d IR 113 %#06x role %s state %s w436 %s" % (n, *b.hr(n, 112, 113, 114), b.ir(n, 113)[0], b.st(n)["role"], b.st(n)["state"], b.st(n)["w436"]) for n in "AB"), flush=True)
def allhr(b, n): b.use(n); T = b.a.w.T; m = b.a.s; m.restore(b.a.w.snap); m.call(T.SERIALIZER["hr"], (0, T.BANK, 0)); r = struct.unpack("<256H", m.rbytes(T.BANK, 512)); m.restore(b.a.w.snap); return r
def x_sync(b):
    pair(b); b.run(4)
    for frm, to in (("A", "B"), ("B", "A")):
        before = allhr(b, to); mine = allhr(b, frm); done = {}
        for r in range(256):
            if r in (11, 18, 19, 112, 113, 114, 0, 1, 21, 91, 110, 179) or 12 <= r <= 14 or 170 <= r <= 175: continue                      # HR 18 stops the App's settings frames, the rest are commands or clock
            for v in (mine[r] + 1, mine[r] - 1, mine[r] + 10, 1, 0, 208, 100, 60, 500):
                if v != mine[r] and 0 <= v < 65536 and b.write(frm, r, v) and b.hr(frm, r) == v: done[r] = v; break
        b.run(5); after = allhr(b, to)
        print("%s -> %s: %d registers changed on the sender (%s ...), changed on the receiver: %s" % (frm, to, len(done), list(done)[:12], {r: (before[r], after[r]) for r in range(256) if before[r] != after[r]}), flush=True)
        for r, bits in ((0, (0, 5, 8, 9, 10, 14)), (1, (0, 1, 2, 3, 15)), (21, range(16)), (110, range(16)), (179, range(16)), (91, (None,))):
            hit, miss, ref = [], [], []
            for x in bits:
                old = b.hr(to, r); new = b.hr(frm, r) ^ (1 << x if x is not None else 50 ^ 60)
                if not b.write(frm, r, new) or b.hr(frm, r) != new: ref.append(x); continue
                b.run(4); now = b.hr(to, r)
                (hit if (now ^ old) & (1 << x if x is not None else 0xffff) else miss).append(x)
            print("  HR %d bits: carried %s, not carried %s, not writable alone %s" % (r, hit, miss, ref), flush=True)
def x_shared(b):
    """does HR 110 bit 3 decide what is carried?"""
    for sh in (False, True):
        pair(b, shared=sh); b.run(3)
        for r, v in ((0, lambda x: x ^ 3 << 10), (0, lambda x: x ^ 1 << 15), (21, lambda x: x ^ 1 << 7), (90, lambda x: 208 if x != 208 else 240), (179, lambda x: x ^ 1 << 9)):
            w = v(b.hr("B", r)); ok = b.write("B", r, w); b.run(5); print("  shared=%d: slave HR %d = %#x %s -> slave %#x, master %#x" % (sh, r, w, "ok" if ok else "refused", *(b.hr(n, r) for n in "BA")), flush=True)
def x_single(b):
    """registers that changed on the receiver in the sweep without an explanation: one write at a time, HR 21 bit 0 as the control that must be carried"""
    pair(b); b.run(4)
    for frm, to in (("A", "B"), ("B", "A")):
        for r in (21, 64, 65, 66, 67, 68, 69, 74, 116, 117, 118, 101):
            o, p = b.hr(frm, r), b.hr(to, r); w = o ^ 1; ok = b.write(frm, r, w); b.run(4); print("  %s HR %d %d -> %d %s, then %s %d, %s %d (before %d)" % (frm, r, o, w, "ok" if ok else "refused", frm, b.hr(frm, r), to, b.hr(to, r), p), flush=True)
PART = [int(x) for x in os.environ.get("REGS", "").split(",") if x]
def x_slow(b):
    """the sweep of 'sync' once more, but with a long wait: which registers arrive, and after how many rounds? With HR 110 bit 3 on and off."""
    for sh, turns in ((True, 40), (False, 25)):
        pair(b, shared=sh); b.run(4); done = {}; mine = allhr(b, "A"); first = allhr(b, "B"); got = {}
        for r in (range(256) if not PART else PART):
            if r in (0, 1, 11, 15, 18, 19, 21, 91, 110, 112, 113, 114, 179) or 12 <= r <= 14 or 170 <= r <= 175: continue
            for v in (mine[r] + 1, mine[r] - 1, mine[r] + 10, 1, 0, 208, 100, 60, 500):
                if v != mine[r] and 0 <= v < 65536 and b.write("A", r, v) and b.hr("A", r) == v: done[r] = v; break
        b.poke("A", 0x200089ae, 900, 2)                                 # HR 101 far over its limit of 250, as if A had it: is it checked on the way?
        sent = allhr(b, "A"); print("shared=%d: %d registers changed on A" % (sh, len(done)), flush=True)
        for k in range(1, turns + 1):
            b.run(4); now = allhr(b, "B"); new = {r: now[r] for r in range(256) if now[r] != first[r] and r not in got and not 12 <= r <= 14}; got.update({r: k * 4 for r in new})
            if new: print("  after %3d rounds B: %s" % (k * 4, {r: (first[r], v, "= A" if v == sent[r] else "A has %d" % sent[r]) for r, v in new.items()}), flush=True)
        a = allhr(b, "A"); print("  never on B:", [r for r in done if r not in got], "\n  changed back on A:", {r: (sent[r], a[r]) for r in done if a[r] != sent[r]}, flush=True)
def x_gate(b):
    """HR 226 bit 7: does it switch the rotation on the sender, the receiver or both? HR 21 goes another way and is the control that must arrive."""
    for a7, b7 in ((1, 1), (0, 1), (1, 0)):
        pair(b); b.run(3)
        for n, v in (("A", a7), ("B", b7)): b.write(n, 226, b.hr(n, 226) & ~128 | v << 7)
        b.run(2); print("HR 226: A %#x, B %#x" % (b.hr("A", 226), b.hr("B", 226)))
        for frm, to in (("A", "B"), ("B", "A")):
            t = {r: b.hr(frm, r) ^ 1 for r in (21, 74, 101)}
            for r, v in t.items(): b.write(frm, r, v)
            for k in range(28):
                b.run(4)
                if all(b.hr(to, r) == v for r, v in t.items()): break
            print("  %s -> %s after %d rounds:" % (frm, to, 4 * k + 4), {r: "carried" if b.hr(to, r) == v else "NOT carried" for r, v in t.items()}, "HR 226 now", hex(b.hr("A", 226)), hex(b.hr("B", 226)), flush=True)
def x_battery(b):
    for sh in (True, False):
        pair(b, shared=sh)
        for own in (None, (33, 4800)):
            battery(b, "A", (77, 5320)); b.run(4); battery(b, "A", (77, 5320)); battery(b, "B", own); b.run(3); battery(b, "B", own)
            print("shared=%d, master SOC 77 53.2 V, slave's own %s:" % (sh, own)); [print("   ", n, dict(zip(IRS, b.ir(n, *IRS))), "HR 114", b.hr(n, 114)) for n in "AB"]
def ct(b, n, raw, ph):
    """the DSP's own measurement routine (0x8805d) with a raw CT sum and the phase its detection would find"""
    b.use(n); d = b.d; d.w(0x10281, 1); d.w(0x10428, 4); d.w(0x10be7, 0); d.wl(0x1173c, 8192)
    for a in range(0x102d2, 0x102ea, 2): d.wl(a, raw & 0xFFFFFFFF)
    d.w(0x10f84, d.r(0x10f84) & ~7 | ph); d.call(0x8805d); return struct.unpack("<i", struct.pack("<I", d.rl(0x10bae)))[0] // 10
def x_grid(b):
    b.lost = True; b.write("A", 1, 1); b.settings("A")
    for raw in (0, 1 << 20, -1 << 20): w = ct(b, "A", raw, 1); b.telemetry("A"); print("alone: own CT %d W, IR 26, 27 = %s" % (w, b.ir("A", 26, 27)))
    b.lost = False; b.write("B", 1, 1)
    for a112 in (1, 3, 4):
        b.write("A", 112, a112); b.write("B", 112, 2); b.run(6)
        for pb in (1, 2):
            for ra, rb in ((3 << 20, 1 << 20), (0, 1 << 20), (-3 << 20, 1 << 20)):
                for k in range(4): b.run(1); wa = ct(b, "A", ra, 1); wb = ct(b, "B", rb, pb)
                b.telemetry("A"); b.telemetry("B")
                print("master HR 112 = %d, phases 1 and %d: own CT %d and %d W -> IR 26, 27 master %s, slave %s" % (a112, pb, wa, wb, b.ir("A", 26, 27), b.ir("B", 26, 27)), flush=True)
def x_silence(b):
    pair(b); battery(b, "A", (77, 5320)); b.run(3); battery(b, "B", None)
    b.use("A"); b.d.wl(0x10bae, 12340); b.run(3); battery(b, "B", None)
    show = lambda k: print("  %4d passes: IR %s HR 114 %d %s" % (k, dict(zip(IRS, b.ir("B", *IRS))), b.hr("B", 114), b.st("B")), "IR 60-63", [hex(x) for x in b.ir("B", 60, 61, 62, 63)], flush=True)
    show(0); battery(b, "A", (55, 5000)); b.lost = True; k = 0
    for p in (10, 10, 9, 1, 1, 9, 60, 100, 50, 600):
        for _ in range(p): b.can("B")
        k += p; b.settings("B"); b.telemetry("B"); battery(b, "B", None); show(k)
    b.lost = False; b.run(3); battery(b, "B", None); b.run(8); battery(b, "B", None); show(-1)
def x_limits(b):
    """write limits per role; a sweep of accepted values through the App's own handler"""
    for v112, sh in ((1, 0), (1, 1), (3, 1), (4, 1), (2, 0), (2, 1)):
        b.write("A", 112, v112); b.write("A", 110, b.hr("A", 110) & ~8 | sh << 3); out = {}
        keep = b.a.w.snap
        for r in (64, 65, 66, 74, 82, 101, 102, 125, 144, 160, 168, 176, 177, 194, 198, 206, 231):
            hi = -1
            for x in (0, 1, 10, 50, 60, 90, 99, 100, 101, 120, 121, 140, 141, 180, 200, 201, 230, 231, 240, 241, 250, 251, 255, 256, 400, 500, 590, 600, 1000, 1200, 1800, 2000, 2500, 5000, 9990, 12000, 15000, 20000, 65535):
                b.a.w.snap = keep
                if b.a.w.write(r, x)["exception"] is None: hi = max(hi, x)
            out[r] = hi
        b.a.w.snap = keep; print("HR 112 written %d, shared %d: highest of the tried values accepted:" % (v112, sh), out, flush=True)
if __name__ == "__main__":
    for x in ARGV or ["phase"]:
        for k, f in sorted(globals().items()):
            if k.startswith("x_") and x in (k[2:], "all"): print("=====", k[2:]); b = Bus(); f(b); b.d.close()
