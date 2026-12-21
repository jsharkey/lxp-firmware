#!/usr/bin/env python3
"""ARM-parity checks between the 12000XP and 6000XP factory images (rule A / rule B).

Evidence for the 6000XP lift rules in docs/wiring/ARM-UART5-dongle/provenance.md
("6000XP lift rules"). Each subcommand feeds the *same* inputs into both images'
own code in the emulator and compares what the input-register getters serve.
Results and the per-row verdicts: docs/56 §4. Read-only: loads the flat images,
writes only stdout.

  python3 tools/parity6k.py classify [N]   # DSP frames -> state classifier
  python3 tools/parity6k.py power [N]      #  ... -> classifier -> power calculation
  python3 tools/parity6k.py energy [N]     #  ... -> power -> energy integrator
  python3 tools/parity6k.py can [N]        # BMS CAN frames -> each image's CAN1 RX path
  python3 tools/parity6k.py legs PCAP...   # rule B: line vs per-leg sums in a real capture

How each run works:
  * classify/power/energy: boot each image (scatter-load + init, tools/arm_sim.py).
    Per run, build random DSP 0x49 frames for tags 0-5, 7, 11, 12 (same seed for
    both images; header mode byte from the running-state set), write each into
    the image's USART2 frame buffer, warm the frame-trust counter, and call the
    image's own distributor (which calls its tag parser). Then call the matched
    functions and read every register through the image's IR getter.
    The energy run seeds the integrator's 13 u32 sub-accumulators
    (struct +0xa2..+0xd2, same offsets on both) 200000 counts under the
    0x36EE80 quantum, so a run crosses it, and also compares the residuals.
  * can: boot each image under its RTOS with tests/arm_sim_can.py's bxCAN model,
    queue the same random frames for each BMS ID, let each image's CAN1_RX0 ISR
    and consumer task run, and compare the RAM each register is served from
    (the getter transforms are the same on both, tools/reg_ram_trace.py).
  * A register passes only if it agrees on every run AND varies (non-zero or
    more than one value); agreement on constants proves nothing.

Addresses (all per image, nothing transfers; docs/56 §1):
                         12000XP ceaa-07xx   6000XP ccaa-xx12xx
  USART2 frame buffer    0x2000af60          0x20004af0
  frame-trust counter    0x2000da3e          0x20007342
  distributor            sub_0802677a        sub_0802098a
  state classifier       sub_0801a678        sub_08013674
  power calculation      sub_08018d44        sub_08011dd8
  energy integrator      sub_080365b0        sub_0801c158   (holds 0x36EE81)
  energy struct          0x2000c95c          0x200064ac
  IR getter              sub_0801deec        sub_08035088
"""
import os
import random
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tests"))

CFG = {
    "12k": dict(img="reference/ceaa-07xx_vE_260214.bin", fbuf=0x2000af60, ctr=0x2000da3e,
                dist=0x0802677a, get=0x0801deec, energy=0x2000c95c,
                fn=dict(classify=0x0801a678, power=0x08018d44, energy=0x080365b0)),
    "6k": dict(img="reference/ccaa-xx12xx_comm_250806.bin", fbuf=0x20004af0, ctr=0x20007342,
               dist=0x0802098a, get=0x08035088, energy=0x200064ac,
               fn=dict(classify=0x08013674, power=0x08011dd8, energy=0x0801c158)),
}
MODES = (0x04, 0x10, 0x20, 0x40, 0x14, 0x0c, 0x11)       # running states (IR000-State)
TAGS = (0, 1, 2, 3, 4, 5, 7, 11, 12)
SUB = list(range(0xa2, 0xd6, 4))                         # energy sub-accumulators
QUANTUM = 0x36ee80
REGS = {
    "classify": [0, 6, 60, 61, 62, 63, 77, 113],
    "power": [0, 7, 8, 10, 11, 16, 17, 19, 24, 25, 26, 27, 129, 130, 131, 132,
              153, 211, 212, 232],
    "energy": [28, 29, 31, 32, 33, 34, 35, 36, 37, 46, 48, 50, 52, 54, 56, 58,
               69, 133, 134, 135, 137, 233, 234],
    "can": [4, 5, 81, 82, 83, 84, 85, 86, 87, 88, 89, 95, 96, 97, 98, 99, 100,
            101, 102, 103, 104, 106],
}
CAN_IDS = (0x351, 0x355, 0x356, 0x359, 0x35a, 0x35c)
PIPE = {"classify": ["classify"], "power": ["classify", "power"],
        "energy": ["classify", "power", "energy"]}


def path(k):
    return os.path.join(ROOT, CFG[k]["img"])


def boot(k, rtos=False):
    from arm_sim import ArmSim
    sim = ArmSim(path(k))
    for p in ("PA8", "PA11", "PC8", "PC9"):
        sim.set_input(p, 1)
    bat = None
    if rtos:
        from arm_sim_can import CanBattery
        bat = CanBattery(sim)
        sim.attach_config_flash()
        sim.enable_rtos(20000)
        insn = 4_000_000
    else:
        insn = 1_000_000
    try:
        sim.run_reset(max_insn=insn)
    except Exception:
        pass                       # boots far enough for the init state we need
    return sim, bat


def rnd_bytes(R, n):
    # mostly small fields: a byte is 0, a nibble or a full byte
    return bytearray(R.choice((0, R.randrange(16), R.randrange(256))) for _ in range(n))


def frames(seed, mode, classify=False):
    R = random.Random(seed)
    out = []
    for t in TAGS:
        f = rnd_bytes(R, 0x40)
        f[0], f[1], f[0x14] = 0x49, 1, t
        if classify:               # wider header coverage for the classifier
            f[4] = R.choice(MODES + (0x01, 0x02, 0x08, 0x80, 0x88, 0x19, 0xc0, R.randrange(256)))
            f[0xd] = R.choice((0, 8, R.randrange(256)))
            for j in range(5, 13):
                f[j] = R.randrange(256)
        else:
            f[4], f[0xd] = mode, 0
        out.append(bytes(f))
    return out


def dsp_run(k, sim, frs, fns, regs, iters=3):
    c = CFG[k]
    for f in frs:
        sim.uc.mem_write(c["fbuf"], f)
        sim.uc.mem_write(c["ctr"], b"\x54\x00")
        sim.call(c["dist"], ())
    for _ in range(iters):
        for fn in fns:
            sim.call(c["fn"][fn], ())
    return {r: sim.call(c["get"], (r,)) & 0xFFFF for r in regs}


def report(regs, runs, extra=()):
    print("| IR | agree | varies in | verdict | first mismatches (run, 12000XP, 6000XP) |")
    print("|---|---|---|---|---|")
    for r in list(regs) + list(extra):
        h = runs[r]
        ag = sum(a == b for a, b in h)
        moved = sum(1 for a, b in h if a or b)
        distinct = len({a for a, b in h})
        bad = [(i, a, b) for i, (a, b) in enumerate(h) if a != b][:3]
        if bad:
            verdict = "differs"
        elif moved == 0 or distinct < 2:
            verdict = "not exercised"
        else:
            verdict = "same"
        print("| %s | %d/%d | %d | %s | %s |" % (r, ag, len(h), moved, verdict, bad or ""))


def cmd_dsp(which, n):
    regs = REGS[which]
    sims = {k: boot(k)[0] for k in CFG}
    runs = {r: [] for r in regs}
    subs = {"sub+0x%x" % o: [] for o in SUB} if which == "energy" else {}
    floor = QUANTUM - 200000
    for i in range(n):
        frs = frames((1000 if which == "classify" else 0) + i, MODES[i % len(MODES)],
                     classify=(which == "classify"))
        out, sub = {}, {}
        for k, sim in sims.items():
            if subs:
                for o in SUB:
                    sim.uc.mem_write(CFG[k]["energy"] + o, struct.pack("<I", floor))
            out[k] = dsp_run(k, sim, frs, PIPE[which], regs, iters=2 if which == "classify" else 3)
            if subs:
                sub[k] = {o: struct.unpack("<I", sim.uc.mem_read(CFG[k]["energy"] + o, 4))[0] - floor
                          for o in SUB}
        for r in regs:
            runs[r].append((out["12k"][r], out["6k"][r]))
        for o in SUB if subs else ():
            subs["sub+0x%x" % o].append((sub["12k"][o], sub["6k"][o]))
    runs.update(subs)
    report(regs, runs, extra=subs.keys())


def served_ram(k, regs):
    """{reg: [(addr, width)]}: the RAM each register's getter reads (reg_ram_trace)."""
    import subprocess
    env = dict(os.environ, LXP_FACTORY_IMAGE=path(k))
    lo, hi = min(regs), max(regs) + 1
    out = subprocess.run([sys.executable, os.path.join(HERE, "reg_ram_trace.py"), "ir",
                          str(lo), str(hi), "--csv"], env=env, capture_output=True,
                         text=True, cwd=ROOT).stdout.splitlines()
    m = {}
    for line in out[1:]:
        f = line.split(",")
        m[int(f[1])] = [(int(x.split("/")[0], 16), int(x.split("/")[1])) for x in f[3].split()]
    return m


def cmd_can(n):
    regs = REGS["can"]
    ram = {k: served_ram(k, regs) for k in CFG}
    sims = {k: boot(k, rtos=True) for k in CFG}
    runs = {r: [] for r in regs}
    for i in range(n):
        R = random.Random(900 + i)
        pay = [(cid, bytes(rnd_bytes(R, 8))) for cid in CAN_IDS]
        out = {}
        for k, (sim, bat) in sims.items():
            for cid, d in pay:
                bat.send(cid, d)
                bat.settle(insn=6_000_000)
            out[k] = {r: tuple(int.from_bytes(sim.uc.mem_read(a, w), "little") for a, w in ram[k][r])
                      for r in regs}
        for r in regs:
            a, b = out["12k"][r], out["6k"][r]
            runs[r].append((a if any(a) else 0, b if any(b) else 0))
    report(regs, runs)


def cmd_legs(pcaps):
    import lxp_pcap as L
    pairs = (("IR 12 (grid L1-L2)", 12, 193, 194), ("IR 20 (EPS L1-L2)", 20, 127, 128),
             ("IR 13 (generator)", 13, 195, 196))
    snaps = []
    for p in pcaps:
        cur = {}
        for f in L.lxp_frames(L.tcp_segments(p, "192.168.12.76", 4346)):
            df = L.device_frame(f)
            if not df or df["func"] != 4 or not df["crc_ok"]:
                continue
            if df["reg"] == 0 and cur:
                snaps.append(cur)
                cur = {}
            for j, v in enumerate(L.regs_le(df["payload"])):
                cur[df["reg"] + j] = v
        if cur:
            snaps.append(cur)
    for name, line, l1, l2 in pairs:
        d = [(s[l1] + s[l2] - s[line], s[line]) for s in snaps if all(x in s for x in (line, l1, l2))]
        if not d or not any(v for _, v in d):
            print("%s: no non-zero samples" % name)
            continue
        worst = max(abs(x) / v for x, v in d if v)
        print("%s: %d polls, (leg1 + leg2) - line = %d .. %d counts, at most %.2f%%"
              % (name, len(d), min(x for x, _ in d), max(x for x, _ in d), 100 * worst))


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("classify", "power", "energy", "can", "legs"):
        print(__doc__)
        sys.exit(2)
    which = sys.argv[1]
    if which == "legs":
        cmd_legs(sys.argv[2:])
    elif which == "can":
        cmd_can(int(sys.argv[2]) if len(sys.argv) > 2 else 8)
    else:
        cmd_dsp(which, int(sys.argv[2]) if len(sys.argv) > 2 else 70)


if __name__ == "__main__":
    main()
