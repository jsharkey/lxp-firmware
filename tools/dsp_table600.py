#!/usr/bin/env python3
"""What the DSP puts in IR 600-899 on the 12000XP and the 6000XP: DSP code and ARM code run together.

    DSP_PROJECT=.../dsp12k09/dsp12k09/dsp12k09.bin python3 tools/dsp_table600.py 12k
    DSP_PROJECT=.../dsp6k12/dsp6k12/dsp6k12.bin python3 tools/dsp_table600.py 6k

IR 600-899 aren't a waveform and nothing starts a capture. The DSP keeps an array of its own state words (100 words on
the 12000XP, 4 on the 6000XP) that its normal control tasks refresh, and sends it five words at a time in tag 5 of its
0x49 frame, over and over. This tool

1. fills the DSP variables that the array is copied from with markers (each variable's own address), runs the DSP's
   copying routines, and lists which variable lands in which word;
2. runs the DSP's frame builder until the whole array has gone out, hands every frame to the ARM's tag parser, and
   reads IR 600-899 back through the ARM's Modbus port;
3. runs the exit-reason routines with a fault set, and shows words 0-3 (12000XP and 6000XP);
4. writes HR 600 over Modbus, has the ARM build settings block 3, and hands that block to the DSP's parser: with 1 the DSP
   clears the exit reasons;
5. on the 12000XP, runs the DSP's 1 ms tick to time the frames.

DSP_PROJECT is <Ghidra project folder>/<project name>/<program>.

Environment: GHIDRA_HOME, DSP_PROJECT and C28X_SCRIPTS as for tools/dsp_emu.py. The ARM images are in reference/.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tests")]
from dsp_emu import DspSim, DspError                      # noqa: E402

REF = os.path.join(HERE, "..", "reference")
SCRATCH = 0x2000F000        # free RAM for a settings block
# header/builder: 0x49 frame header; idx/page: position in the array; nxt: the next tag; mode: state word
CFG = {
    "12k": dict(arm="ceaa-07xx_vE_260214.bin", parser=0x08025AB8, fbuf=0x2000AF60, table=0x2000B910,
                build=0x968B3, buf=0xB340, tab=0xAFC0, words=100, idx=0xB212, page=0xB213, nxt=0xB215,
                exits=((0x9478A, 0xAFBC, 1), (0x94B6D, 0xAFBD, 2)), fault=(0xADEA, 0xADEB), trip=0xAA3C,
                arm_fault=(0xADDC, 0xADDD), arm_flag=(0xADD3, 2), fill=0x08026830, rx=(0x92F59, 0xAD00, 0x14, 0xAFBC, 0xAFBD)),
    "6k": dict(arm="ccaa-xx12xx_comm_250806.bin", parser=0x0801FEC4, fbuf=0x20004AF0, table=0x20005804,
               build=0x3EF3B4, buf=0x9D0B, tab=0x9BDA, words=4, idx=0x9D04, page=0x9D05, nxt=0x9D03,
               exits=((0x3EFBC3, 0x9BF8, 2),), fault=(0x9AE2, 0x9AE3), trip=0x99FE,
               arm_fault=(0x9ADC, 0x9ADD), arm_flag=(0x9AD3, 2), fill=0x08020A50, rx=(0x3EE572, 0x98C0, 0x14, 0x9BF7, 0x9BF8)),
}
# 12000XP only: routine -> the array words it writes (the routine that copies 0x2d-0x46 is a task loop, see task())
COPIERS = [(0x93F1D, "power averages"), (0x9897F, "battery current limits"), (0x99687, "inverter current limits"),
           (0x9752B, "protection flags"), (0x9A5E7, "fault counter")]


def markers(d, lo, hi):
    """Every word in lo..hi holds its own address."""
    for a in range(lo, hi, 64):
        d.w(a, *range(a, min(a + 64, hi)))


def task(d):
    """The body of the PV task (0x97EAB, a loop without a return): run it until it waits again, with the calls it makes
    skipped, so that only its copies show."""
    d.hook(0x9D2C2, 0x9D4FF, 0x993D3, 0x9AF81, 0x96CF3, 0x97097, 0x9B1B4, 0x99925, 0x971C1, 0x95E11,
           0x9DFEF, 0x9EA51, 0x9B064)
    try:
        d.call(0x97EAB, limit=400)
    except DspError as e:
        if "no return" not in str(e):
            raise


def sources12k(d):
    print("## Which DSP variable lands in which word (variables hold their own address)\n")
    d.snapshot()
    for fn, what in COPIERS + [(None, "PV task")]:
        d.restore()
        markers(d, 0xAA00, 0xAFBC)
        markers(d, 0xB028, 0xB440)
        d.w(CFG["12k"]["tab"], *[0] * 100)
        task(d) if fn is None else d.call(fn, limit=100000)
        t = d.r(CFG["12k"]["tab"], 100)
        print("%-24s %s" % (what, " ".join("%d:%04x" % (i, v) for i, v in enumerate(t) if v)))
    d.restore()
    print()


class Arm:
    def __init__(self, c):
        os.environ["LXP_FACTORY_IMAGE"] = os.path.join(REF, c["arm"])
        from arm_sim import ArmSim, STACK_TOP
        from arm_sim_modbus import ModbusDsp
        self.c, self.stack, self.sim = c, STACK_TOP - 0x800, ArmSim(os.environ["LXP_FACTORY_IMAGE"])
        for k in ("PA8", "PA11", "PC8", "PC9"):
            self.sim.set_input(k, 1)
        self.mb = ModbusDsp(self.sim)

    def frame(self, words):
        """Run the tag parser on one frame, then put the CPU and the stack back, so that the RTOS runs on."""
        uc = self.sim.uc
        ctx, stack = uc.context_save(), bytes(uc.mem_read(self.stack, 0x800))
        uc.mem_write(self.c["fbuf"], bytes(w & 0xFF for w in words))
        self.sim.call(self.c["parser"], (0x14,))
        uc.mem_write(self.stack, stack)
        uc.context_restore(ctx)

    def read(self):
        out = []
        for page in (600, 700, 800):
            for lo in range(page, page + 100, 50):
                v = self.mb.read_input(lo, 50)
                if v is None:
                    raise SystemExit("IR %d: no answer" % lo)
                out += v
        return out


def send(d, c, arm, frames):
    """Build `frames` frames and pass each to the ARM. Returns (tags seen, [(page, start, count)] of tag 5)."""
    tags, fives = [], []
    for _ in range(frames):
        d.w(c["buf"], *[0] * 60)
        d.call(c["build"], xar4=c["buf"], limit=100000)
        f = d.r(c["buf"], 60)
        tags.append(f[0x14])
        if f[0x14] == 5:
            fives.append(tuple(f[0x14 + 9:0x14 + 12]))
        arm.frame(f)
    return tags, fives


def tick12k(d):
    """Run the RTOS tick (it lives in RAM; the start-up copies it from flash) and list the ticks that post the task
    that builds and sends a frame."""
    code = []
    for a in range(0x90108, 0x91EAF, 64):
        code += d.r(a, min(64, 0x91EAF - a))
    for i in range(0, len(code), 0x400):
        d.w(0x8000 + i, *code[i:i + 0x400])
    d.call(0x9DDBD)
    d.call(0x9B35E)
    hits = []
    for t in range(1, 161):
        d.w(0xB3E8, 0)
        d.call(0x9D2B)
        if d.r(0xB3E8):
            hits.append(t)
    print("\n## Timing: the frame task is posted at ticks", hits)


def clear(d, c, arm):
    """HR 600: 1 sets a byte that the ARM repeats in settings block 3, and the DSP then zeroes both exit reasons."""
    print("\n## HR 600 and the exit reasons\n")
    uc = arm.sim.uc
    flag = c["table"] + 0x25E
    parser, frame, off, r1, r2 = c["rx"]
    for v in (0, 1, 2):
        echo = arm.mb.write_single(600, v)
        print("write HR 600 = %d: answer %s, byte now %d" % (v, echo, uc.mem_read(flag, 1)[0]))
        if echo is None:
            continue
        ctx, stack = uc.context_save(), bytes(uc.mem_read(arm.stack, 0x800))
        uc.mem_write(SCRATCH, bytes(0x40))
        arm.sim.call(c["fill"], (SCRATCH, off, 3))
        block = bytes(uc.mem_read(SCRATCH + off + 1, 0x1A))
        uc.mem_write(arm.stack, stack)
        uc.context_restore(ctx)
        d.w(frame, *[0] * 60)
        d.w(frame + off, 3, *block)
        d.w(r1, 0x2222)
        d.w(r2, 0x3333)
        d.call(parser, al=off, limit=20000)
        print("  the ARM's block 3 has %d at +0x13; DSP ExitReason1/2 0x2222/0x3333 -> 0x%04x/0x%04x"
              % (block[0x12], d.r(r1), d.r(r2)))


def main():
    m = sys.argv[1] if len(sys.argv) > 1 else "12k"
    c = CFG[m]
    arm = Arm(c)
    with DspSim() as d:
        if m == "12k":
            sources12k(d)
        print("## DSP array -> frames -> ARM -> Modbus\n")
        d.w(c["tab"], *[0x4000 + i for i in range(c["words"] + 1)])
        n = 16 * (c["words"] // 5 + 2)
        tags, fives = send(d, c, arm, n)
        print("tags of the first 20 frames:", tags[:20])
        print("tag 5 page/start/count:", fives[:3], "...", fives[-3:])
        ir = arm.read()
        good = [i for i, v in enumerate(ir) if v == 0x4000 + i]
        other = [600 + i for i, v in enumerate(ir) if v and i not in good]
        print("IR 600-899: registers holding their array word: %s; other non-zero: %s\n"
              % ("IR %d-%d (%d)" % (600 + good[0], 600 + good[-1], len(good)) if good else "none", other))

        print("## Exit reason: words 0-3 after leaving the grid-tied (1) and off-grid (2) states\n")
        d.snapshot()
        for name, sets in (("DSP fault 0x44332211", ((c["fault"][0], 0x2211), (c["fault"][1], 0x4433))),
                           ("hardware trip 0x6655", ((c["trip"], 0x6655),)),
                           ("fault bits sent by the ARM 0xaa998877",
                            ((c["arm_fault"][0], 0x8877), (c["arm_fault"][1], 0xAA99), c["arm_flag"]))):
            for fn, var, n in c["exits"]:
                d.restore()
                d.w(c["tab"], 0, 0, 0, 0)
                d.w(c["fault"][0], 0, 0)
                d.w(c["trip"], 0)
                d.w(c["arm_flag"][0], 0)
                for a, v in sets:
                    d.w(a, v)
                d.call(fn, limit=5000)
                send(d, c, arm, 16 * (c["words"] // 5 + 2))
                print("%-40s ExitReason%d = 0x%04x, IR 600-603 = %s"
                      % (name, n, d.r(var), " ".join("%02x" % x for x in arm.read()[:4])))
        d.restore()
        clear(d, c, arm)
        if m == "12k":
            tick12k(d)


if __name__ == "__main__":
    main()
