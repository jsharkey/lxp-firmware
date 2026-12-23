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
  python3 tools/parity6k.py energy [N] --settings export   # same, with feed-in settings on
  python3 tools/parity6k.py energy [N] --settings accouple # same, with AC Couple engaged
  python3 tools/parity6k.py energy [N] --settings accouple --dsp-sign  # ... with the 6000XP
                                           # DSP's sign for the Smart Load port power
  python3 tools/parity6k.py power [N] --settings smartload --dsp-sign  # Smart Load engaged
  python3 tools/parity6k.py port [N]       # the Smart Load engage controller itself, then
                                           # classifier -> power: IR 77 bits 1-4, 153, 232
  python3 tools/parity6k.py engage [N]     # DSP frames + settings -> the AC-couple controller
                                           # -> classifier (IR 77 bit 2); engaged flag not forced
  python3 tools/parity6k.py can [N]        # BMS CAN frames -> each image's CAN1 RX path
  python3 tools/parity6k.py can [N] --limits  # ... + the charge/discharge-current ramp (IR 81/82)
  python3 tools/parity6k.py can [N] --limits --brand B --seed S  # ... with lithium brand B
                                           # (HR 0 b10-14); S offsets the run seeds, so
                                           # slices can run side by side
  python3 tools/parity6k.py legs PCAP...   # rule B: line vs per-leg sums in a real capture

How each run works:
  * classify/power/energy: boot each image (scatter-load + init, tools/arm_sim.py).
    Per run, build random DSP 0x49 frames for tags 0-5, 7, 11, 12 (same seed for
    both images; header mode byte from the running-state set), write each into
    the image's USART2 frame buffer, warm the frame-trust counter, and call the
    image's own distributor (which calls its tag parser). Then call the matched
    functions and read every register through the image's IR getter.
    Each image gets its own DSP's tag-0 version byte at frame +0x1e (12000XP
    CEAA-xx09: 3, 6000XP CCAA-xxxx12: 8, docs/56 §5): the 6000XP's tag parser
    takes the grid power from tag 3 +0x27 only when that byte is >= 2 and
    otherwise derives it (0x0802018e), so a random byte there would test a
    branch the real DSP never selects (docs/56 §4.3).
    The energy run seeds the integrator's 13 u32 sub-accumulators
    (struct +0xa2..+0xd2, same offsets on both) 200000 counts under the
    0x36EE80 quantum, so a run crosses it, and also compares the residuals.
  * engage: N random sequences of 12 steps. Per step both images get the same settings
    (HR 21 b15, HR 120 b4-5, HR 179 b11, HR 220-223, checked through each HR getter),
    the same DSP frames (tag 0 = running state, tag 1 = battery voltage) through the
    distributor, and the same BMS SOC and online bit (seeded in RAM). Then each image's
    own AC-couple controller and classifier run. The controller's latches carry over
    between steps, so the hysteresis is exercised. IR 77 bit 2 is compared between the
    images and with a model of the rules. Unlike --settings accouple, nothing writes
    the engaged flag except the controller.
  * can: boot each image under its RTOS with tests/arm_sim_can.py's bxCAN model,
    queue the same random frames for each BMS ID, let each image's CAN1_RX0 ISR
    and consumer task run, and compare the RAM each register is served from
    (the getter transforms are the same on both, tools/reg_ram_trace.py).
  * --settings NAME (classify/power/energy): before every run, write the same
    settings into both images' own settings block (and, for accouple, the
    controller's engaged flag), so branches the default runs never take are
    exercised. Values are read back through each image's HR getter at start.
      export    HR 21 b15 FeedInGridEn + HR 110 b10 hybrid mode + HR 103 = 100 %:
                the power calculation's export branch (12k 0x08019804, 6k
                0x08012798) then serves the surplus as IR 26, which the
                integrator turns into IR 36/56. With none of them set IR 26 is
                never written, which is why it read 0 in every earlier run.
      accouple  HR 179 b11 ACCoupleEn + the AC-couple controller's "engaged"
                flag bit 6 (12k 0x2000d9c8, 6k 0x200072cc; the controller itself
                is not run): sets IR 77 bit 2, and the power calculation then
                filters the Smart Load port power (DSP tag 3 +0x2b BE32) into
                IR 153 (and IR 233/234).
      smartload HR 179 b13 SmartLoadEn + the Smart Load controller's "engaged" flag
                bit 5 of the same word: sets IR 77 bit 4, and the power calculation
                then filters the outbound part of the same field into IR 232.
    The byte distribution is widened to full-range bytes for these runs, so
    signed s32 fields take both signs and powers cross the 100 W export floor.
  * --dsp-sign (with any of the above): negate tag 3 +0x2b (BE32, the Smart
    Load port power) in the 6000XP's copy of each frame. That models the DSP
    side: the 6000XP DSP subtracts this quantity where the 12000XP DSP adds it
    (output and grid power, docs/56 §5), so the same physical flow reaches the
    wire with opposite signs. Static DSP evidence, not a capture.
  * port: the Smart Load controller (12k sub_08035590, 6k 0x0801ae40) is run for
    real, not forced. N random steps of battery voltage, SOC, PV, mode, port power,
    total output and settings (HR 120 volt/SOC, 179 b13/b15, 213-217), half of them
    on or next to a threshold, are written into each image's own RAM; then the
    controller, the classifier and the power calculation run. The port power goes in
    with each DSP's own sign (docs/56 §5). Both images are compared with each other
    AND with a small model written from the documented rules (model_port), so a
    fault shared by both would show too. The latch carries over between steps.
  * can --limits: as can, but the frames carry realistic values: 0x351 charge V
    48.0-60.0 V, charge/discharge current 0-200.0 A, discharge V 40.0-48.0 V;
    0x355 SOC and SOH 0-100 % (SOC at 90 or more in half the runs). After the
    frames, each image's own code runs the steps the plain run leaves out, which
    gate the IR 81/82 ramp (sub_08033c10 / sub_080194f4):
      - DSP frames (tags 0-12, running mode 0x10) through the distributor;
      - the BMS aggregator (fn_FreedWON 0x080359dc / sub_0801b390) 200 times: its
        BMS-online bit is set only after 150 passes with the link up;
      - the ramp until IR 81 and IR 82 hold still (+-2 per pass toward the
        limit, at most 6000 passes).
    Three inputs that other tasks refresh on a real unit are held for these
    calls, the same way on both images (CFG "link", "fresh", "vbat"): the BMS
    link-alive flag (without it the 6000XP's online bit never sets), the "tag-1
    record fresh" bit, and the battery voltage, 48.0-59.9 V, drawn per run: the
    ramp tapers the charge limit near full. The direct calls wait for a point
    where the RTOS is not inside an interrupt; there they would silently do
    nothing.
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
  BMS aggregator         sub_080359dc        sub_0801b390
  IR 81/82 ramp          sub_08033c10        sub_080194f4
  HR getter              sub_0801d48c        sub_0803468c
  AC-couple controller   sub_08035724        sub_0801afd4
  BMS SOC, online bit    0x2000d7b0, +0x13   0x200070d0, +0x13
  settings block         0x2000c85c          0x200063ac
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
    "12k": dict(img="reference/ceaa-07xx_vE_260214.bin", fbuf=0x2000af60, ctr=0x2000da3e, dspver=3,
                dist=0x0802677a, get=0x0801deec, energy=0x2000c95c, hrget=0x0801d48c,
                settings=0x2000c85c, acflag=0x2000d9c8, bmsagg=0x080359dc, ramp=0x08033c10,
                link=0x2000db3c, fresh=(0x2000da3c, 0x04), vbat=0x2000ce66, accouple=0x08035724, bms=0x2000d7b0,
                bank=0x2000ce5c, port=0x88, out=0x64, pv=(0x2000cef0, 0x2000cef4),
                soc=0x2000d7b0, smartctl=0x08035590, portsign=1,
                fn=dict(classify=0x0801a678, power=0x08018d44, energy=0x080365b0)),
    "6k": dict(img="reference/ccaa-xx12xx_comm_250806.bin", fbuf=0x20004af0, ctr=0x20007342, dspver=8,
               dist=0x0802098a, get=0x08035088, energy=0x200064ac, hrget=0x0803468c,
               settings=0x200063ac, acflag=0x200072cc, bmsagg=0x0801b390, ramp=0x080194f4,
               link=0x2000745d, fresh=(0x20007340, 0x02), vbat=0x20006a80, accouple=0x0801afd4, bms=0x200070d0,
               bank=0x20006a78, port=0x78, out=0x54, pv=(0x20006e20, 0x20006e24),
               soc=0x200070d0, smartctl=0x0801ae40, portsign=-1,
               fn=dict(classify=0x08013674, power=0x08011dd8, energy=0x0801c158)),
}
MODES = (0x04, 0x10, 0x20, 0x40, 0x14, 0x0c, 0x11)       # running states (operating-state)
TAGS = (0, 1, 2, 3, 4, 5, 7, 11, 12)
SUB = list(range(0xa2, 0xd6, 4))                         # energy sub-accumulators
QUANTUM = 0x36ee80
REGS = {
    "classify": [0, 6, 60, 61, 62, 63, 77, 113],
    "power": [0, 7, 8, 10, 11, 16, 17, 19, 24, 25, 26, 27, 129, 130, 131, 132,
              153, 170, 211, 212, 232],
    "energy": [28, 29, 31, 32, 33, 34, 35, 36, 37, 46, 48, 50, 52, 54, 56, 58,
               69, 133, 134, 135, 137, 233, 234],
    "can": [4, 5, 81, 82, 83, 84, 85, 86, 87, 88, 89, 95, 96, 97, 98, 99, 100,
            101, 102, 103, 104, 106],
}
CAN_IDS = (0x351, 0x355, 0x356, 0x359, 0x35a, 0x35c)
# --settings: (settings-block offset, width, OR mask) writes, then the HR reads
# that must show them, then extra registers to compare.
SETTINGS = {
    "export": dict(writes=[(0x13, 4, 0x04008000), (0x9c, 2, None, 1000)],
                   expect={21: 0x8000, 110: 0x0400, 103: 100}, flag=0,
                   regs=[26, 27, 77, 170]),
    "accouple": dict(writes=[(0x23, 4, 1 << 11)], expect={179: 0x0800}, flag=0x40,
                     regs=[26, 77, 153, 170, 232, 233, 234]),
    "smartload": dict(writes=[(0x23, 4, 1 << 13)], expect={179: 0x2000}, flag=0x20,
                      regs=[26, 77, 153, 170, 211, 212, 232]),
}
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


def apply_settings(k, sim, name):
    """Write one --settings scenario into image k's settings block (every run)."""
    c, sc = CFG[k], SETTINGS[name]
    for w in sc["writes"]:
        off, width, mask = w[0], w[1], w[2]
        a = c["settings"] + off
        cur = int.from_bytes(sim.uc.mem_read(a, width), "little")
        val = (cur | mask) if mask is not None else w[3]
        sim.uc.mem_write(a, val.to_bytes(width, "little"))
    if sc["flag"]:
        b = sim.uc.mem_read(c["acflag"], 1)[0] | sc["flag"]
        sim.uc.mem_write(c["acflag"], bytes([b]))


def check_settings(k, sim, name):
    got = {r: sim.call(CFG[k]["hrget"], (r,)) & 0xFFFF for r in SETTINGS[name]["expect"]}
    for r, want in SETTINGS[name]["expect"].items():
        if got[r] & want != want:
            sys.exit("%s: HR %d reads 0x%04x after --settings %s, expected bits 0x%04x"
                     % (k, r, got[r], name, want))
    return got


DSP_SIGN = False


def own_frame(k, f):
    """Image k's copy of a frame: its DSP's version byte, and with --dsp-sign its sign."""
    f = bytearray(f)
    if f[0x14] == 0:
        f[0x1e] = CFG[k]["dspver"]
    if DSP_SIGN and k == "6k" and f[0x14] == 3:
        v = struct.unpack(">i", bytes(f[0x2b:0x2f]))[0]
        f[0x2b:0x2f] = struct.pack(">i", -v if v != -2 ** 31 else 2 ** 31 - 1)
    return bytes(f)


def dsp_run(k, sim, frs, fns, regs, iters=3):
    c = CFG[k]
    for f in frs:
        f = own_frame(k, f)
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


def cmd_dsp(which, n, settings=None):
    global rnd_bytes
    regs = list(REGS[which])
    sims = {k: boot(k)[0] for k in CFG}
    if settings:
        regs += [r for r in SETTINGS[settings]["regs"] if r not in regs]
        rnd_bytes = lambda R, n: bytearray(R.randrange(256) for _ in range(n))  # noqa: E731
        for k, sim in sims.items():
            apply_settings(k, sim, settings)
            got = check_settings(k, sim, settings)
            print("%s --settings %s: %s" % (k, settings,
                  ", ".join("HR %d = 0x%04x" % kv for kv in sorted(got.items()))))
        print()
    runs = {r: [] for r in regs}
    subs = {"sub+0x%x" % o: [] for o in SUB} if which == "energy" else {}
    floor = QUANTUM - 200000
    for i in range(n):
        frs = frames((1000 if which == "classify" else 0) + i, MODES[i % len(MODES)],
                     classify=(which == "classify"))
        out, sub = {}, {}
        for k, sim in sims.items():
            if settings:
                apply_settings(k, sim, settings)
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


def port_steps(n, seed=0):
    """Random settings/physics steps; half the values sit on or beside a threshold."""
    R = random.Random(seed)
    cfg = None
    for i in range(n):
        if i % 25 == 0:            # a new settings set; the latch carries over
            lo, los = R.randrange(400, 570), R.randrange(0, 95)
            cfg = dict(en=R.random() < .92, always=R.random() < .25, soc_mode=R.random() < .5,
                       v_on=R.randrange(lo + 20, 591), v_off=lo,
                       s_on=R.randrange(los + 5, 101), s_off=los, pv_min=R.randrange(0, 60))
        near = lambda v, sp: max(0, v + R.randrange(-sp, sp + 1))
        vb = near(R.choice((cfg["v_on"], cfg["v_off"])) * 10, 12) if R.random() < .5 \
            else R.randrange(4000, 6000)
        soc = min(100, near(R.choice((cfg["s_on"], cfg["s_off"])), 1)) if R.random() < .5 \
            else R.randrange(0, 101)
        pv = near((cfg["pv_min"] + 1) * 1000, 3) if R.random() < .5 else R.randrange(0, 120000)
        pv1 = R.randrange(0, pv + 1)
        yield dict(cfg, vbat=vb, soc=soc, bms=R.random() < .9, pv=(pv1, pv - pv1),
                   mode=R.choice((0x04, 0x10, 0x11, 0x19, 0x14, 0x0c, 0x40, 0x80)),
                   port=R.choice((0, R.randrange(-60000, 60000), R.randrange(5000, 120000))),
                   out=R.randrange(0, 120000))


class model_port:
    """The documented Smart Load rules (IR153_235 'port controllers'), not the images."""
    latch_v = latch_s = False

    def step(self, p):
        if not p["en"]:
            self.latch_v = self.latch_s = False
            return False
        v = p["vbat"] // 10
        self.latch_v = not p["soc_mode"] and (v >= p["v_off"] if self.latch_v else v >= p["v_on"])
        self.latch_s = p["soc_mode"] and p["bms"] and \
            (p["soc"] >= p["s_off"] if self.latch_s else p["soc"] >= p["s_on"])
        if (self.latch_v or self.latch_s) and \
                (sum(p["pv"]) // 1000 > p["pv_min"] or p["mode"] in (0x40, 0x80)):
            return True
        return p["always"] and p["mode"] in (0x04, 0x10, 0x11, 0x19)


def port_seed(k, sim, p):
    c = CFG[k]

    def w(a, v, n):
        sim.uc.mem_write(a, (v & ((1 << 8 * n) - 1)).to_bytes(n, "little"))

    def field(off, n, mask, v):
        a = c["settings"] + off
        w(a, int.from_bytes(sim.uc.mem_read(a, n), "little") & ~mask | v, n)
    field(0x23, 4, 0xa800, p["en"] << 13 | p["always"] << 15)
    field(0x33, 2, 0x30, p["soc_mode"] << 4)
    for off, n, key in ((0x46, 2, "v_on"), (0x48, 2, "v_off"), (0x4a, 1, "s_on"),
                        (0x4b, 1, "s_off"), (0x4c, 1, "pv_min")):
        w(c["settings"] + off, p[key], n)
    w(c["bank"], p["mode"], 1)
    w(c["vbat"], p["vbat"], 2)
    w(c["bank"] + c["port"], c["portsign"] * p["port"], 4)
    w(c["bank"] + c["out"], p["out"], 4)
    for a, v in zip(c["pv"], p["pv"]):
        w(a, v, 4)
    w(c["soc"], p["soc"], 1)
    for a in (c["soc"] + 0x13, c["soc"] + 0x14 + 0x13):      # this unit's / the shared BMS record
        b = sim.uc.mem_read(a, 1)[0]
        w(a, b & 0xfe | (p["bms"] and a == c["soc"] + 0x13), 1)
    a, m = c["fresh"]
    w(a, sim.uc.mem_read(a, 1)[0] | m, 1)


def cmd_port(n, passes=6):
    sims = {k: boot(k)[0] for k in CFG}
    regs = [77, 153, 232]
    runs = {r: [] for r in regs}
    model, bad, tally, hrbad = model_port(), [], {"on": 0, "flow": 0, "capped": 0}, 0
    for i, p in enumerate(port_steps(n)):
        want, out = model.step(p), {}
        for k, sim in sims.items():
            c = CFG[k]
            port_seed(k, sim, p)
            if i % 25 == 0:        # the RAM written is what the HRs serve
                hr = [sim.call(c["hrget"], (r,)) & 0xffff for r in (213, 214, 215, 216, 217)]
                hrbad += hr != [p[x] for x in ("v_on", "v_off", "s_on", "s_off", "pv_min")]
                hrbad += (sim.call(c["hrget"], (179,)) >> 13 & 1) != p["en"]
            sim.call(c["smartctl"], ())
            for _ in range(passes):
                port_seed(k, sim, p)
                for fn in PIPE["power"][:1]:      # the classifier calls the power calc
                    sim.call(c["fn"][fn], ())
            out[k] = {r: sim.call(c["get"], (r,)) & 0xffff for r in regs}
            b4, b3 = out[k][77] >> 4 & 1, out[k][77] >> 3 & 1
            if b4 != want:
                bad.append((i, k, "bit 4", b4, int(want)))
            if out[k][232] and not (want and p["port"] > 0):
                bad.append((i, k, "IR 232 non-zero", out[k][232], 0))
            if b3 != (b4 and p["port"] > 0 and p["out"] > 0) and out[k][232] > 0:
                bad.append((i, k, "bit 3", b3, None))
        for r in regs:
            runs[r].append((out["12k"][r], out["6k"][r]))
        tally["on"] += want
        tally["flow"] += out["12k"][232] > 0
        tally["capped"] += bool(want and p["port"] > p["out"])
    print("%d steps: engaged in %d, IR 232 non-zero in %d, port above total output in %d; "
          "settings read back wrong: %d\n" % (n, tally["on"], tally["flow"], tally["capped"], hrbad))
    for b in (3, 4):
        runs["77 bit %d" % b] = [(x >> b & 1, y >> b & 1) for x, y in runs[77]]
    report(regs, runs, extra=("77 bit 3", "77 bit 4"))
    print("\nagainst the documented rules: %d mismatches %s" % (len(bad), bad[:5] or ""))


def _engage_step(k, sim, st):
    """One control pass of image k with the inputs in st; returns IR 77."""
    c, uc = CFG[k], sim.uc
    s = c["settings"]

    def field(off, width, mask, val):
        cur = int.from_bytes(uc.mem_read(s + off, width), "little")
        uc.mem_write(s + off, ((cur & ~mask) | (val & mask)).to_bytes(width, "little"))
    field(0x13, 4, 1 << 15, st["export"] << 15)
    field(0x23, 4, 1 << 11 | 1 << 13, st["en"] << 11)
    field(0x33, 2, 3 << 4, st["sel"] << 4)
    uc.mem_write(s + 0x4e, struct.pack("<HHBB", st["v0"], st["v1"], st["s0"], st["s1"]))
    hr = {r: sim.call(c["hrget"], (r,)) & 0xFFFF for r in (21, 120, 179, 220, 221, 222, 223)}
    got = (hr[21] >> 15 & 1, hr[179] >> 11 & 1, hr[120] >> 4 & 3, hr[222], hr[223], hr[220], hr[221])
    want = tuple(st[x] for x in ("export", "en", "sel", "v0", "v1", "s0", "s1"))
    if got != want:
        sys.exit("%s: settings read back %r, wrote %r" % (k, got, want))
    for t in (0, 1):
        f = bytearray(0x40)
        f[0], f[1], f[0x14], f[4] = 0x49, 1, t, st["mode"]
        if t == 1:
            f[0x15:0x17] = struct.pack(">H", st["vbat"])
        uc.mem_write(c["fbuf"], own_frame(k, f))
        uc.mem_write(c["ctr"], b"\x54\x00")
        sim.call(c["dist"], ())
    if struct.unpack("<H", uc.mem_read(c["vbat"], 2))[0] != st["vbat"]:
        sys.exit("%s: the tag 1 frame did not reach the battery voltage" % k)
    uc.mem_write(c["bms"], bytes([st["soc"]]))
    b = uc.mem_read(c["bms"] + 0x13, 1)[0]
    uc.mem_write(c["bms"] + 0x13, bytes([b & 0xFE | st["bms"]]))
    sim.call(c["accouple"], ())
    sim.call(c["fn"]["classify"], ())
    return sim.call(c["get"], (77,)) & 0xFFFF


def cmd_engage(n):
    """IR 77 bit 2 with each image's own AC-couple controller deciding "engaged"."""
    sims = {k: boot(k)[0] for k in CFG}
    if any(sim.uc.mem_read(CFG[k]["bms"] + 0x14 + 0x13, 1)[0] & 1 for k, sim in sims.items()):
        sys.exit("second BMS record online at boot")
    tot = agree = ok = on = edges = 0
    branch, bad = {}, []
    for i in range(n):
        R = random.Random(7000 + i)
        st = dict(sel=i % 2, en=1, export=int(R.random() < 0.3),
                  v0=R.randrange(400, 520), s0=R.randrange(5, 60), bms=1)
        st.update(v1=st["v0"] + R.randrange(5, 60), s1=st["s0"] + R.randrange(2, 40))
        last = None
        lv = ls = 0                                   # the model's two latches
        for j in range(12):
            st["mode"] = R.choice((0x40,) * 5 + MODES + (0x19, 0x80))
            st["vbat"] = R.choice((st["v0"], st["v1"], R.randrange(st["v0"], st["v1"]))) * 10 \
                + R.choice((-1, 0, 9, 10))
            st["soc"] = R.choice((st["s0"], st["s1"], R.randrange(st["s0"], st["s1"]))) + R.choice((-1, 0, 1))
            st["en"] = 0 if j and R.random() < 0.1 else 1
            st["bms"] = 0 if R.random() < 0.1 else 1
            r = {k: _engage_step(k, sim, st) for k, sim in sims.items()}
            v = st["vbat"] // 10
            if not st["en"]:
                lv = ls = 0
            else:
                lv = 0 if st["sel"] else int(v < st["v1"] if lv else v <= st["v0"])
                ls = 0 if not st["sel"] or not st["bms"] else \
                    int(st["soc"] < st["s1"] if ls else st["soc"] <= st["s0"])
            off, ongrid = st["mode"] == 0x40, st["mode"] in (0x10, 0x04, 0x11, 0x19)
            want = int(st["en"] and ((lv or ls) and off or st["export"] and ongrid))
            a, b = (r[k] >> 2 & 1 for k in ("12k", "6k"))
            tot, agree, ok, on = tot + 1, agree + (a == b), ok + (a == b == want), on + b
            edges += last is not None and last != b
            last = b
            why = ("disabled" if not st["en"] else "off-grid " + ("SOC" if st["sel"] else "voltage") if off
                   else "on-grid, export on" if ongrid and st["export"] else "on-grid, export off" if ongrid
                   else "other state")
            h = branch.setdefault(why, [0, 0])
            h[b] += 1
            if not a == b == want and len(bad) < 5:
                bad.append((i, j, a, b, want, dict(st)))
    print("steps %d: IR 77 bit 2 agrees 12000XP/6000XP %d, both match the rules %d; set %d, transitions %d"
          % (tot, agree, ok, on, edges))
    print("| case | bit clear | bit set |\n|---|---|---|")
    for w, (z, o) in sorted(branch.items()):
        print("| %s | %d | %d |" % (w, z, o))
    for b in bad:
        print("mismatch", b)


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


def limits_frame(R):
    return struct.pack("<HHHH", R.randrange(480, 601), R.randrange(0, 2001),
                       R.randrange(0, 2001), R.randrange(400, 481))


def soc_frame(R):
    soc = R.choice((R.randrange(0, 90), R.randrange(90, 101)))
    return struct.pack("<HHHH", soc, R.randrange(0, 101), soc * 100, 0)


class _Paused:
    """Run direct calls inside a sim whose RTOS is running, then resume it as it was.

    ArmSim.call() resets SP to its STACK_TOP and leaves PC at its stop address, so
    the scheduler would resume from a broken context. Save the core registers and
    the stack area call() uses, and put both back afterwards."""
    SAVE = 0x2000

    def __init__(self, sim):
        self.sim = sim

    def __enter__(self):
        import arm_sim
        from unicorn import arm_const as A
        uc = self.sim.uc
        self.top = arm_sim.STACK_TOP
        self.names = ["R%d" % i for i in range(13)] + ["LR", "PC", "XPSR", "PRIMASK",
                                                       "BASEPRI", "FAULTMASK"]
        self.ctl = uc.reg_read(A.UC_ARM_REG_CONTROL)
        self.sp = (uc.reg_read(A.UC_ARM_REG_MSP), uc.reg_read(A.UC_ARM_REG_PSP))
        self.regs = {n: uc.reg_read(getattr(A, "UC_ARM_REG_" + n)) for n in self.names}
        self.stack = bytes(uc.mem_read(self.top - self.SAVE, self.SAVE))
        uc.reg_write(A.UC_ARM_REG_CONTROL, 0)        # calls run on MSP, privileged
        return self

    def __exit__(self, *exc):
        from unicorn import arm_const as A
        uc = self.sim.uc
        uc.mem_write(self.top - self.SAVE, self.stack)
        uc.reg_write(A.UC_ARM_REG_CONTROL, 0)
        uc.reg_write(A.UC_ARM_REG_MSP, self.sp[0])
        uc.reg_write(A.UC_ARM_REG_PSP, self.sp[1])
        uc.reg_write(A.UC_ARM_REG_CONTROL, self.ctl)
        for n, v in self.regs.items():
            uc.reg_write(getattr(A, "UC_ARM_REG_" + n), v)
        return False


def _callable(k, sim):
    """False while the RTOS is inside an interrupt: call() then returns its argument."""
    return all(sim.call(CFG[k]["get"], (r,)) & 0xFFFF != r for r in (97, 98, 113))


def settle_limits(k, sim, bat, seed):
    """can --limits: the gating steps, then the IR 81/82 ramp until it holds still."""
    for _ in range(200):
        with _Paused(sim):
            if _callable(k, sim):
                _settle_limits(k, sim, seed)
                return
        bat.settle(insn=30_011)
    raise RuntimeError("%s: no point to run direct calls at" % k)


def _settle_limits(k, sim, seed):
    c, uc = CFG[k], sim.uc
    for f in frames(seed, 0x10):
        uc.mem_write(c["fbuf"], f)
        uc.mem_write(c["ctr"], b"\x54\x00")
        sim.call(c["dist"], ())
    vbat = struct.pack("<H", random.Random(seed).randrange(4800, 5991))

    def hold():
        for a, bit in ((c["link"], 1), c["fresh"]):
            uc.mem_write(a, bytes([uc.mem_read(a, 1)[0] | bit]))
        uc.mem_write(c["vbat"], vbat)

    for _ in range(200):
        hold()
        sim.call(c["bmsagg"], ())
    last, still = None, 0
    for _ in range(6000):
        hold()
        sim.call(c["ramp"], ())
        cur = tuple(sim.call(c["get"], (r,)) & 0xFFFF for r in (81, 82))
        still = still + 1 if cur == last else 0
        last = cur
        if still >= 5:
            break


def cmd_can(n, limits=False, brand=None, seed0=0):
    regs = REGS["can"]
    ram = {k: served_ram(k, regs) for k in CFG}
    sims = {k: boot(k, rtos=True) for k in CFG}
    runs = {r: [] for r in regs}
    if brand is not None:                # HR 0: battery type 2 (lithium), this brand
        for k, (sim, _) in sims.items():
            sim.uc.mem_write(CFG[k]["settings"] + 0xc, bytes([2 | brand << 2]))
    for i in range(seed0, seed0 + n):
        R = random.Random(900 + i)
        pay = [(cid, bytes(rnd_bytes(R, 8))) for cid in CAN_IDS]
        if limits:
            real = {0x351: limits_frame(R), 0x355: soc_frame(R)}
            pay = [(cid, real.get(cid, d)) for cid, d in pay]
        out = {}
        for k, (sim, bat) in sims.items():
            for cid, d in pay:
                bat.send(cid, d)
                bat.settle(insn=1_500_000 if limits else 6_000_000)
            if limits:
                settle_limits(k, sim, bat, 900 + i)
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
    if len(sys.argv) < 2 or sys.argv[1] not in ("classify", "power", "energy", "engage", "port", "can", "legs"):
        print(__doc__)
        sys.exit(2)
    which = sys.argv[1]
    if which == "legs":
        cmd_legs(sys.argv[2:])
    elif which == "port":
        cmd_port(int(sys.argv[2]) if len(sys.argv) > 2 else 1000)
    elif which == "engage":
        cmd_engage(int(sys.argv[2]) if len(sys.argv) > 2 else 70)
    elif which == "can":
        args = [a for a in sys.argv[2:] if a != "--limits"]
        opt = {"--brand": None, "--seed": 0}
        for o in opt:
            if o in args:
                i = args.index(o)
                opt[o] = int(args[i + 1])
                del args[i:i + 2]
        cmd_can(int(args[0]) if args else 8, limits="--limits" in sys.argv,
                brand=opt["--brand"], seed0=opt["--seed"])
    else:
        global DSP_SIGN
        args = [a for a in sys.argv[2:] if a != "--dsp-sign"]
        DSP_SIGN = "--dsp-sign" in sys.argv
        settings = None
        if "--settings" in args:
            i = args.index("--settings")
            settings = args[i + 1]
            if settings not in SETTINGS:
                sys.exit("--settings: one of " + ", ".join(SETTINGS))
            del args[i:i + 2]
        cmd_dsp(which, int(args[0]) if args else 70, settings)


if __name__ == "__main__":
    main()
