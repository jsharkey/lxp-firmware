#!/usr/bin/env python3
"""
Factory-image-only tests on the arm_sim harness (tools/arm_sim.py).

These assert the same behavioural contracts as our firmware (see
tests/arm_sim_contract.py), but invoke the factory ceaa-07xx image's *actual*
relay-drive code by hard-coded address, with seeded state -- so the code here is
specific to the factory image and cannot be shared. Our side of each contract
lives in tests/test_arm_sim_self_only.py; both import the same contract tables,
so the factory oracle and our reimplementation are held to one identical spec.

Why these are not in the common black-box file: the relays are driven from the
factory's main control loop, which runs as an RTOS task the harness does not
schedule (docs/19), so they can't be reached purely by injecting a GPIO input.
Instead we call the genuine factory drive code directly with the state the RTOS
task would act on (the override path is self-contained -- no boot needed).

Usage (same style as test_arm_sim.py -- the image is a command-line argument, a
flat .bin; a .hex is rejected, convert it first with `make factory`):

    python3 tests/test_arm_sim_factory_only.py reference/ceaa-07xx_vE_260214.bin

The factory image is never committed (it is proprietary); with no image argument
the tests SKIP. Needs `pip install unicorn`.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
sys.path.insert(0, os.path.dirname(__file__))
from arm_sim import ArmSim, is_intel_hex
from arm_sim_contract import (RELAY_OVERRIDE_TRUTH, RUN_STATES, NONRUN_STATES,
                              SAFETY_TELEMETRY, SAFETY_TELEMETRY_A, SAFETY_TELEMETRY_B,
                              RTC_WALK, check_live_clock,
                              assert_requests_bootloader, BOOTLOADER_BASE,
                              FACTORY_APP_VECTOR_BASE)
from unicorn.arm_const import UC_ARM_REG_SP, UC_ARM_REG_LR
from arm_sim_runner import Skip, run_tests

# Factory flat-.bin image under test. Set by the __main__ runner from argv.
_IMAGE = [None]


def _factory():
    path = _IMAGE[0]
    if not path:
        raise Skip("no factory image given (pass a flat .bin as the argument)")
    if not os.path.exists(path):
        raise Skip("factory image %s not found" % path)
    if is_intel_hex(path):
        raise ValueError("%s is an Intel .hex; pass a flat .bin -- convert it "
                         "first (`make factory` or tools/hex2bin.py)" % path)
    return ArmSim(path)


# Factory 07-series inlined NVIC_SystemReset: DSB; AIRCR = VECTKEY|(PRIGROUP)|
# SYSRESETREQ; DSB; spin. Confirmed to write 0x05FA0004 to 0xE000ED0C when run.
_FACTORY_NVIC_SYSTEM_RESET = 0x0802f378


def test_invreboot_enters_bootloader():
    """The ARM half of the dongle-driven firmware update (docs/43): the factory,
    on the "restart inverter" command, issues NVIC_SystemReset, which on the
    07-series bootloader+App part hands the core to the bootloader at 0x08000000
    -- below the App's own vector table at 0x08005000. That is "enter flashing
    mode."

    The command path (ResetSetting reg 11 bit 7 over the dongle link) is RTOS/
    dongle-gated in a cold sim (docs/19/26), so -- exactly as the relay parity
    tests do -- we drive the factory's real NVIC_SystemReset site directly and
    hold it to the shared enter-bootloader contract (tests/arm_sim_contract.py).
    The reset request is confirmed from the image itself; its wiring to the
    InvReboot command rests on the EG4 spec + static RE (docs/43)."""
    sim = _factory()
    rec = sim.watch_system_reset()          # observe/halt on the reset request
    sim.uc.reg_write(UC_ARM_REG_SP, 0x2000F000)
    sim.uc.reg_write(UC_ARM_REG_LR, 0x56000001)   # STOP sentinel
    try:
        sim.uc.emu_start(_FACTORY_NVIC_SYSTEM_RESET | 1, 0, count=40)
    except Exception:
        pass                                 # watch_system_reset halts us at AIRCR
    assert_requests_bootloader(rec, "factory")
    # On this part the reset vector (0x08000000) sits BELOW the App's own vector
    # table -- i.e. it is the separate bootloader, not a re-entry of the App.
    assert BOOTLOADER_BASE < FACTORY_APP_VECTOR_BASE, (
        "bootloader base 0x%08x must sit below the App vectors 0x%08x"
        % (BOOTLOADER_BASE, FACTORY_APP_VECTOR_BASE))


# --- factory relay drive: re-pin needed before these can run (docs/18) ------
# These two tests call the factory relay deciders DIRECTLY (as isolated updaters).
# That specific approach doesn't work -- the deciders are big multi-input RTOS-task
# control functions (they read IR_STATE *and* the whole-inverter warning/fault
# status, debounce counters, config enables) and fault when entered cold. The
# addresses are all re-pinned now (T02b): IR_STATE is `0x2000d0e4+0xa0`, the PC6/PB2
# decider is `sub_08016ec6` (a real function entry), `0x2000da6c` bit 4 is the manual
# override (docs/18). (The earlier note that these were "phantoms" at `0x2000a0d8+0x90`
# was a disassembler-base artifact, corrected -- docs/18/19/22.)
#
# The full factory state->PC6 path IS now demonstrated black-box, through the running
# RTOS, by `test_usart2_mode_drives_pc6` above (feed the mode on the wire with the
# inverter healthy -> PC6 follows). So these two direct-call tests SKIP: the override
# + working-mode contracts (RELAY_OVERRIDE_TRUTH / RUN_STATES / NONRUN_STATES) are
# enforced on our implementation by tests/test_arm_sim_self_only.py, and the factory
# PC6 relay is covered black-box above -- only the isolated direct-call cross-check is
# retired as unworkable (and unnecessary).
_RELAY_REPIN = ("factory relay deciders are multi-input RTOS control functions that "
                "fault when called in isolation; the factory state->PC6 path is covered "
                "black-box by test_usart2_mode_drives_pc6, and the contracts by "
                "test_arm_sim_self_only.py (T02b, docs/39).")


def test_relay_override_drives_transfer_pins():
    """Manual/AutoTest relay override (docs/18): a command word drives PA12 (bit 1)
    and PB3 (bit 0) in manual mode, ignored otherwise. SKIPPED on the factory side
    pending a relay-decider re-pin (see above); enforced on ours in the self-only
    suite."""
    raise Skip(_RELAY_REPIN)


def test_relay_follows_working_mode():
    """The run-enable relay (PC6) is closed in a running operating mode and open in
    standby/fault/programming (docs/18). SKIPPED on the factory side pending a
    relay-decider re-pin (see above); enforced on ours in the self-only suite."""
    raise Skip(_RELAY_REPIN)


# --- safety-CPU telemetry -> Modbus input registers (docs/30, docs/33) ------
# The factory decodes the safety CPU's USART2 telemetry into its bank at
# 0x2000ce5c (docs/33; this base has 22 literal refs in the image, 0x20009e54 has
# zero -- the earlier 0x20009e54 was a mis-transcription that made this test fail).
# This test presents the telemetry already decoded in the bank -- where the
# factory's own register getter reads it -- and reads it back over the dongle, so
# the getter + scaling + Modbus serialisation exercised are entirely the factory's
# (arm_sim_safety.py). The *wire* half (raw USART2 bytes -> this same bank -> IR,
# through the real RX ISR) is proved end to end by test_usart2_frame_reaches_modbus
# below; this one covers the full per-field contract (all tags) that one frame
# cannot carry at once.
FAC_SAFETY_BANK = 0x2000ce5c


def _safety_factory():
    from arm_sim_modbus import ModbusDsp
    from arm_sim_safety import FakeSafetyCpu
    sim = _factory()
    return FakeSafetyCpu(sim, FAC_SAFETY_BANK, ModbusDsp(sim))


def test_safety_cpu_telemetry_reaches_modbus():
    """Safety-CPU telemetry (grid/PV/bus V, frequency, radiator temps, inverter
    current) must reach the dongle's Modbus input registers with the right
    register and scaling, and must TRACK CHANGES over time (a second, fluctuated
    snapshot reads back its new values -- the register image is live, not a
    one-shot cache). The factory image is the oracle for the shared telemetry
    contract (SAFETY_TELEMETRY); our side is in test_arm_sim_self_only.py."""
    fake = _safety_factory()
    for label, snapshot in (("A", SAFETY_TELEMETRY_A), ("B", SAFETY_TELEMETRY_B)):
        fake.send(snapshot)
        for name, raw in snapshot.items():
            _off, ir, _sc = SAFETY_TELEMETRY[name]
            exp = fake.expected(name, raw)
            got = fake.served(name)
            assert got == exp, ("factory snapshot %s: %s -> IR %d = %r, expected "
                                "%r (raw %d)" % (label, name, ir, got, exp, raw))


# --- USART2 safety-CPU wire reception (docs/39 T02a, docs/19) ------------------
# The safety CPU streams its telemetry frame on USART2; the factory receives it
# interrupt-driven on RXNE (NOT DMA -- CR1 RXNEIE set, CR3 DMAR clear, T02 RE in
# docs/19). The wire feeder (tests/arm_sim_usart2.py) only serves SR/DR and pends
# the NVIC line, so every byte travels through the firmware's own RX ISR. The full
# ingest chain is cracked (docs/33): RX ISR sub_0801bddc -> assembler sub_0801bb0e
# (SOF 0x49, CRC-16/MODBUS) -> distributor sub_0802677a + tag parser sub_08025ab8
# -> bank 0x2000ce5c -> the factory's register getter -> Modbus IR. Factory-only
# (our USART2 driver is T05).
def test_usart2_rx_receives_wire_bytes():
    """Feeding the safety-CPU USART2 stream on the wire reaches the factory's real
    RX ISR: the RX is RXNE-interrupt-driven (not DMA), and every byte fed through
    SR/DR + the pended IRQ is read by the firmware. Proves the byte-reception half
    of the USART2 ingest end to end (docs/39 T02a / T05)."""
    from arm_sim_usart2 import Usart2SafetyWire
    wire = Usart2SafetyWire(_factory())
    assert wire.rx_is_interrupt_driven(), \
        "factory USART2 RX is not RXNE-interrupt-driven (CR1 RXNEIE / CR3 DMAR)"
    data = bytes(range(0x40, 0x40 + 32))
    got = wire.feed(data)
    assert got == len(data), \
        "firmware received %d of %d USART2 bytes over the RX-ISR wire path" % (got, len(data))


def test_usart2_frame_reaches_modbus():
    """The WHOLE USART2 ingest, end to end on the wire: a valid EG4 type-1 safety
    frame fed byte-by-byte through the real RX ISR is assembled, CRC-checked,
    distributed and tag-parsed by the firmware into its telemetry bank, and the
    decoded measurements come back out as the right Modbus input registers -- with
    NO bank seeding. This closes T02a (feed USART2 bytes -> IR changes).

    The frame carries a "tag 2" record (grid/EPS/inverter block, docs/33): frame
    offsets +0x17/+0x19/+0x1b/+0x21/+0x23 (big-endian u16) land at bank
    +0x20/+0x5e/+0x22/+0x24/+0x28 and serve as IR 12/15/20/18/13. A second frame
    with new values must read back new IRs (live, not cached)."""
    from arm_sim_usart2 import Usart2SafetyWire
    from arm_sim_modbus import ModbusDsp
    sim = _factory()
    mb = ModbusDsp(sim)                          # boots the RTOS + config flash
    wire = Usart2SafetyWire(sim, boot=False)     # share that one boot
    assert wire.rx_is_interrupt_driven()

    def tag2(grid_r, grid_freq, eps_r, inv_curr, grid_s):
        return {0x14: (2, 1), 0x17: (grid_r, 2), 0x19: (grid_freq, 2),
                0x1b: (eps_r, 2), 0x21: (inv_curr, 2), 0x23: (grid_s, 2)}

    # IR -> (field, raw) for a snapshot; IR 18 (inverter current) is served x10.
    for label, (gr, gf, er, ic, gs) in (("A", (2401, 5001, 2399, 1234, 2402)),
                                        ("B", (2301, 4999, 2300, 999, 2302))):
        got = wire.feed_frame(tag2(gr, gf, er, ic, gs))
        assert got == 0x3f, "frame %s: only %d/%d bytes received on the wire" % (label, got, 0x3f)
        for ir, exp in ((12, gr), (15, gf), (20, er), (18, ic * 10), (13, gs)):
            rd = mb.read_input(ir)
            assert rd == [exp], ("frame %s: fed wire frame -> IR %d = %r, expected [%d]"
                                 % (label, ir, rd, exp))


# --- USART2 operating-mode -> IR_STATE (T02b, docs/18, docs/22, docs/39) --------
# The safety frame's operating-mode byte (frame[+4]) flows wire -> bank+0 ->
# classifier sub_0801a678 -> IR_STATE (0x2000d0e4+0xa0, which the PC6 run-enable
# relay decider reads). The distributor only publishes the mode once the safety
# link's frame-trust counter (0x2000da3e) is warm (>= 0x54, which ~85 valid frames
# reach naturally -- docs/39 T02b); we seed that counter to the warm state (as
# test_safety_cpu_telemetry_reaches_modbus seeds the bank) so the test is fast,
# while the mode byte still travels the full real path (RX ISR -> assembler -> CRC
# -> distributor -> classifier). This is the classifier half; the full mode->PC6
# relay path (needs the inverter healthy first) is test_usart2_mode_drives_pc6 below.
def test_usart2_mode_reaches_ir_state():
    """A USART2 operating-mode byte fed on the wire reaches the factory's state
    classifier: IR_STATE (0x2000d0e4+0xa0) tracks the fed mode across run and
    non-run values, through the real RX-ISR ingest. Factory-only (docs/39 T02b)."""
    from arm_sim_usart2 import Usart2SafetyWire
    TRUST_CTR = 0x2000da3e
    IR_STATE  = 0x2000d0e4 + 0xa0
    wire = Usart2SafetyWire(_factory())
    wire.sim.w32(TRUST_CTR, (wire.sim.r32(TRUST_CTR) & ~0xFFFF) | 0x54)   # warm link
    for mode in (0x04, 0x00, 0x10, 0x40, 0x02, 0x01):
        wire.feed_frame({0x04: (mode, 1), 0x0d: (mode, 1)})
        wire.sim.run(4_000_000)                       # distributor + classifier run
        got = wire.sim.r32(IR_STATE) & 0xFF
        assert got == mode, ("fed USART2 mode 0x%02x on the wire -> IR_STATE 0x%02x "
                             "(expected 0x%02x)" % (mode, got, mode))


# --- the classifier is a PURE PASS-THROUGH (T06b) ------------------------------
# The two points docs/22 left open (read from a 05-series image) are now pinned on
# the 07 oracle: (1) a NON-CANONICAL mode byte is NOT canonicalised -- it appears at
# IR_STATE verbatim; (2) a relayed FAULT does NOT override IR_STATE -- it flows to
# the FaultCode (STATE+0x98) while IR_STATE stays the mode byte. A fresh boot per
# case avoids the assembler ready-flag wedge that builds up after ~8 frames in one
# boot (docs/39 T02b harness gotcha).
def _factory_ir_state_and_fault(mode, fault=0):
    from arm_sim_usart2 import Usart2SafetyWire, build_frame
    TRUST_CTR = 0x2000da3e
    STATE = 0x2000d0e4
    wire = Usart2SafetyWire(_factory())
    sim = wire.sim
    sim.w32(TRUST_CTR, (sim.r32(TRUST_CTR) & ~0xFFFF) | 0x54)
    sim.set_input("PD8", 1)
    f = {0x04: (mode, 1), 0x0d: (mode, 1)}
    if fault:
        f[0x05] = (fault, 4)                          # frame+5 -> bank+0xd0 (FaultCode)
    wire.feed_frame(f)
    sim.run(6_000_000)
    return sim.r32(STATE + 0xa0) & 0xFF, sim.r32(STATE + 0x98)   # IR_STATE, FaultCode


def test_usart2_classifier_is_pure_passthrough():
    """The 07 state classifier (sub_0801a678) is a pure pass-through, pinning the two
    points docs/22 left open (T06b): a non-canonical mode byte appears at IR_STATE
    verbatim (no canonicalisation to 0x08), and a relayed fault flows to the FaultCode
    without changing IR_STATE (no 0x02 override). Fresh boot per case. Factory-only."""
    # non-canonical bytes pass through unchanged
    for mode in (0x55, 0xff):
        st, _ = _factory_ir_state_and_fault(mode)
        assert st == mode, "non-canonical mode 0x%02x -> IR_STATE 0x%02x (expected pass-through)" % (mode, st)
    # a relayed fault leaves IR_STATE = the mode byte, and composes into the FaultCode
    st, fcode = _factory_ir_state_and_fault(0x04, fault=0x00000002)
    assert st == 0x04, "fault changed IR_STATE to 0x%02x (expected 0x04 pass-through)" % st
    assert (fcode & 0x2) != 0, "relayed fault 0x2 did not reach the FaultCode (got 0x%x)" % fcode


def test_usart2_classifier_secondary_mode_merge():
    """The pass-through above holds only while the frame's SECONDARY mode byte
    (frame +0x0d -> bank+0x01) is not 1/2/8: the 07 classifier merges it into IR 0
    (STATE_MERGE_VECTORS; IR000-State.md "Classifier exceptions"). Fed with frame
    +0x04 and +0x0d set independently, fresh boot per case. Factory-only oracle for
    ours' inv_state_merge (test_usart2_secondary_mode_merge_e2e)."""
    from arm_sim_contract import STATE_MERGE_VECTORS
    from arm_sim_usart2 import Usart2SafetyWire
    fails = []
    for mode2, mode, want in STATE_MERGE_VECTORS:
        wire = Usart2SafetyWire(_factory())
        sim = wire.sim
        sim.w32(0x2000da3e, (sim.r32(0x2000da3e) & ~0xFFFF) | 0x54)   # warm link
        sim.set_input("PD8", 1)
        wire.feed_frame({0x04: (mode, 1), 0x0d: (mode2, 1)})
        sim.run(6_000_000)
        got = sim.r32(0x2000d0e4 + 0xa0) & 0xFF
        if got != want:
            fails.append("mode2 0x%02x mode 0x%02x -> IR_STATE 0x%02x (expected 0x%02x)"
                         % (mode2, mode, got, want))
    assert not fails, "\n        " + "\n        ".join(fails)


# --- USART2 operating-mode -> PC6 run-enable relay (T02b, docs/18, docs/39) -----
# The full state->relay path, driven black-box: the operating-mode byte fed on the
# wire flows classifier sub_0801a678 -> IR_STATE (0x2000d0e4+0xa0) -> relay decider
# sub_08016ec6 -> PC6, where PC6 = (IR_STATE >= 3) -- but ONLY when the inverter is
# healthy. PC6 otherwise blinks (state-independently) whenever an ARM-local warning
# is present. Two warnings stand in a bare harness, both now understood and cleared
# from the wire/GPIO (docs/39 T02b):
#   W008 (FW-version mismatch): the classifier case-insensitively compares bank+3..6
#     against "ceaa"; feeding a tag-0 frame with that identity clears it.
#   W006 (comms health): gates on the PD8 "detect" input (docs/16: GPIOD bit 8, read
#     by sub_0801ac2c with a ~10-tick debounce) AND bank+0xca bit 0; driving PD8 high
#     and feeding clean telemetry clears it.
# With both clear (warn=0, fault=0) the decider's clean path runs and PC6 tracks the
# fed mode. The frame-trust counter (0x2000da3e) is seeded warm as elsewhere.
def test_usart2_mode_drives_pc6():
    """A USART2 operating-mode byte fed on the wire drives PC6 (the run-enable relay)
    through the factory's real classifier + relay decider: with the inverter healthy
    (peer version "ceaa" fed on the wire, PD8 detect input high, clean telemetry),
    running modes close PC6 (=1) and standby/fault/programming open it (=0). This is
    the full T02b state->PC6 demo, black-box via the running RTOS. Factory-only."""
    from arm_sim_usart2 import Usart2SafetyWire, build_frame
    TRUST_CTR = 0x2000da3e
    WARN, FAULT = 0x2000d0e4 + 0x9c, 0x2000d0e4 + 0x98
    wire = Usart2SafetyWire(_factory())
    sim = wire.sim
    sim.w32(TRUST_CTR, (sim.r32(TRUST_CTR) & ~0xFFFF) | 0x54)   # warm the frame-trust counter
    sim.set_input("PD8", 1)                                      # safety-link detect input present
    ceaa = b"ceaa"                                               # peer version signature -> W008 clear
    wire.feed_frame({0x14: (0, 1), 0x15: (ceaa[0], 1), 0x16: (ceaa[1], 1), 0x17: (ceaa[2], 1),
                     0x18: (ceaa[3], 1), 0x19: (0x05, 1), 0x29: (0x1234, 2)})
    wire.feed_frame({0x14: (2, 1), 0x11: (0, 1), 0x12: (0, 1)})  # clean tag-2 -> W006 bank input clear
    sim.set_input("PD8", 1)
    sim.run(6_000_000)                                           # health debounce -> warns clear
    assert sim.r32(WARN) == 0 and sim.r32(FAULT) == 0, \
        "inverter not healthy: warn=0x%x fault=0x%x" % (sim.r32(WARN), sim.r32(FAULT))
    # Running modes close PC6, standby (0x00) and fault (0x01) open it. PROGRAMMING
    # (IR_STATE==2) is excluded: the decider has a special case that deliberately
    # *blinks* PC6 in programming mode (sub_08016ec6, the IR_STATE==2 branch), so it
    # is not a steady level to assert.
    for mode, exp in ((0x04, 1), (0x00, 0), (0x10, 1), (0x40, 1), (0x01, 0)):
        sim.set_input("PD8", 1)
        wire.feed(build_frame({0x04: (mode, 1), 0x0d: (mode, 1)}), settle=0)
        sim.run(2_000_000)                                      # classifier + relay decider run
        got = sim.get_output("PC6")
        kind = "running" if mode in (0x04, 0x10, 0x40, 0xC0) else "non-run"
        assert got == exp, ("USART2 mode 0x%02x (%s) on the wire -> PC6=%d, expected %d"
                            % (mode, kind, got, exp))


# --- USART2 peer identity -> W008, DSP version -> HR 10 low (T12, docs/32/33) ---
# W008 (FW-version mismatch) is the classifier's verdict on the peer identity the
# safety CPU relays in its tag-0 record (frame +0x15..+0x18 -> bank +3..6): the
# classifier (sub_0801a93a) case-insensitively compares those 4 bytes against the
# model code "ceaa" and sets health 0x2000d890 bit 10 (-> W008 clear) only on a
# match. The relayed DSP FW version (frame +0x19 -> bank +2) is served as HR 10's
# low byte (docs/32). These are the register-level facts T12 parked as "not
# observable" until the USART2 wire ran (T02); now they are. Factory-only.
def _factory_version_health_bit10(ident):
    """Boot a fresh factory, warm the safety link, feed a tag-0 safety frame whose
    identity bytes (+0x15..+0x18) spell `ident`, and return bit 10 of the health word
    0x2000d890 (the "version OK" bit the classifier's identity compare sub_0801a93a
    drives; docs/39 T02b). A fresh boot per identity keeps the two directions
    independent."""
    from arm_sim_usart2 import Usart2SafetyWire
    TRUST_CTR = 0x2000da3e
    HEALTH = 0x2000d890
    wire = Usart2SafetyWire(_factory())
    sim = wire.sim
    sim.w32(TRUST_CTR, (sim.r32(TRUST_CTR) & ~0xFFFF) | 0x54)    # warm the frame-trust counter
    sim.set_input("PD8", 1)                                      # safety-link detect present
    f = {0x14: (0, 1), 0x19: (0x05, 1), 0x29: (0x1234, 2)}
    for i, b in enumerate(ident):
        f[0x15 + i] = (b, 1)
    wire.feed_frame(f)
    wire.feed_frame({0x14: (2, 1), 0x11: (0, 1), 0x12: (0, 1)})  # a clean measurement frame
    sim.set_input("PD8", 1)
    sim.run(6_000_000)                                          # health evaluation runs
    return (sim.r32(HEALTH) >> 10) & 1


def test_usart2_identity_drives_version_health_bit():
    """W008 (FW-version mismatch) is sourced from a model-IDENTITY compare, not a
    numeric version compare: the classifier case-insensitively compares the relayed
    peer identity (tag-0 +0x15..+0x18 -> bank+3..6) against "ceaa" (sub_0801a93a) and
    sets the "version OK" bit (0x2000d890 bit 10) only on a match -- a non-matching
    identity leaves it clear. This is the pinned mechanism behind W008 (docs/39 T12,
    T02b). Each direction is a fresh boot. Factory-only.

    NOTE (open, T06b-adjacent): in this bare harness the health bit does NOT surface
    as a WarningCode bit at STATE+0x9c (it stays 0 either way), so how the version-OK
    bit gates into the Modbus WarningCode is not yet pinned -- only the identity->
    health-bit step is proven here."""
    assert _factory_version_health_bit10(b"ceaa") == 1, \
        "version-OK health bit not set for a matching peer identity 'ceaa'"
    assert _factory_version_health_bit10(b"zzzz") == 0, \
        "version-OK health bit set for a non-matching peer identity 'zzzz'"


def test_usart2_dsp_version_reaches_hr10_low():
    """The DSP firmware version the safety CPU relays (tag-0 frame +0x19 -> bank+2)
    is served as HR 10's low byte (docs/32). Feed a tag-0 frame carrying a version
    byte and read HR 10 back over Modbus. Factory-only (docs/39 T12)."""
    from arm_sim_usart2 import Usart2SafetyWire
    from arm_sim_modbus import ModbusDsp
    HR_CNTL_FW_VER = 10
    sim = _factory()
    mb = ModbusDsp(sim)                               # boots the RTOS + config flash
    wire = Usart2SafetyWire(sim, boot=False)          # share that one boot
    sim.w32(0x2000da3e, (sim.r32(0x2000da3e) & ~0xFFFF) | 0x54)
    # tag-0 with identity "ceaa" and DSP version 0x2a at frame +0x19.
    wire.feed_frame({0x14: (0, 1), 0x15: (ord('c'), 1), 0x16: (ord('e'), 1),
                     0x17: (ord('a'), 1), 0x18: (ord('a'), 1), 0x19: (0x2a, 1)})
    sim.run(2_000_000)
    rd = mb.read_holding(HR_CNTL_FW_VER)
    assert rd is not None and (rd[0] & 0xFF) == 0x2a, \
        "relayed DSP version 0x2a did not reach HR 10 low (got %r)" % rd


# --- the per-pack register bank (undocumented IR 5000+), docs/34 §2b -----------
# The firmware has a per-pack register bank: the parser sub_080205d4 stores CAN
# frames (id = 0x400 | (subtype<<5) | pack) into a per-pack array (0x2000691c,
# stride 0x36), marks the pack present (0x2000a770 / count 0x2000a8ae), and the
# serializer routes INPUT registers 5000-5126 to a separate getter (sub_08020cc0)
# that serves it -- 30 slots/pack (bases 5000/5030/5060/5090), paged for >4 packs.
# NOTE: this bank is fed ONLY by CAN 0x4xx. The attached EG4-LL pack emits per-pack
# telemetry on 0x3xx (parsed to internal scalars, not served), so the bank is
# DORMANT with that pack. This test therefore drives the FIRMWARE PATH with
# synthetic 0x4xx frames -- it proves the 0x4xx -> array -> 5000-register serving
# chain works, not that this battery feeds it (it does not; docs/34 §2b).
def _inject_pack(bat, pack, subtype, data8):
    bat.send(0x400 | (subtype << 5) | (pack & 0x1F), bytes(data8))


def test_per_pack_telemetry_reaches_modbus():
    """The firmware's per-pack register path (CAN 0x4xx -> IR 5000+) works: inject
    synthetic per-pack frames (id 0x400|sub<<5|pack) for two packs and read them
    back over the dongle -- pack 0 in the 5000 block, pack 1 in the 5030 block,
    fields in frame order (reg 5000 = pack-0 subtype-0 bytes[0:2], 5001 = bytes[2:4],
    5004 = subtype-1 bytes[0:2]); a changed snapshot reads back new values (live, not
    cached). Factory-only. NB this proves the serving PATH, not that the attached
    EG4-LL pack feeds it -- that pack emits 0x3xx, leaving this bank dormant (docs/34)."""
    import struct as _s
    from arm_sim_modbus import ModbusDsp
    from arm_sim_can import CanBattery

    def snapshot(p0s0_a, p0s0_b, p0s1, p1s0):
        sim = _factory()
        bat = CanBattery(sim)
        mb = ModbusDsp(sim)
        bat.send_soc_soh(77, 96)                       # keep the aggregate block alive
        _inject_pack(bat, 0, 0, _s.pack("<HH", p0s0_a, p0s0_b) + b"\x00\x00\x00\x00")
        _inject_pack(bat, 0, 1, _s.pack("<H", p0s1) + b"\x00" * 6)
        _inject_pack(bat, 1, 0, _s.pack("<H", p1s0) + b"\x00" * 6)
        bat.settle()
        return mb.read_input(5000, 8), mb.read_input(5030, 8)

    p0, p1 = snapshot(0x1234, 0xABCD, 0x5678, 0x9ABC)
    assert p0[0] == 0x1234, "pack0 subtype0[0:2] -> IR 5000 = %r" % (p0[0],)
    assert p0[1] == 0xABCD, "pack0 subtype0[2:4] -> IR 5001 = %r" % (p0[1],)
    assert p0[4] == 0x5678, "pack0 subtype1[0:2] -> IR 5004 = %r" % (p0[4],)
    assert p1[0] == 0x9ABC, "pack1 subtype0[0:2] -> IR 5030 = %r" % (p1[0],)

    # Live, not cached: a changed snapshot reads back the new values.
    q0, _q1 = snapshot(0x1111, 0x2222, 0x3333, 0x4444)
    assert q0[0] == 0x1111 and q0[1] == 0x2222, \
        "per-pack registers did not track a change: IR 5000/5001 = %r" % (q0[:2],)


# --- BMS CAN -> Modbus misfiling quirks (docs/31 Q1-Q4, T11c) ----------------
# The factory reproduces these; our firmware deliberately does not (asserted in
# test_arm_sim_self_only.py). Oracled black-box on ceaa-07xx: these tests ARE the
# factory spec for each quirk, so docs/31's verdicts are enforced, not just prose.
def test_bms_frame_misfiling_quirks_q1_q2():
    """Q1: the 0x355 high-res SOC word [4:5] (=SOC x100) bleeds into IR 101
    MaxCellVolt_BMS (the real cell-V source frame 0x373 is never wired up). Q2: the
    fixed "PN" ASCII marker in 0x359 [5:6] lands in IR 97 BatCapacity. The adjacent
    0x359 module count -> IR 96 is handled correctly, isolating Q2 to the marker."""
    from arm_sim_modbus import ModbusDsp
    from arm_sim_can import CanBattery
    sim = _factory()
    bat = CanBattery(sim)
    mb = ModbusDsp(sim)
    bat.send_soc_soh(77, 96)                 # hi-res SOC = 7700
    bat.send_alarms(0x0102, 0x0408, pack_count=3)
    bat.settle()
    blk = mb.read_input(96, 6) or [None] * 6     # IR 96,97,...,101
    assert blk[1] == 0x4E50, "Q2: 0x359 'PN' -> IR 97 = %r, expected 0x4E50 (20048)" % (blk[1],)
    assert blk[5] == 7700,   "Q1: 0x355 hi-res SOC -> IR 101 = %r, expected 7700" % (blk[5],)
    assert blk[0] == 3,      "sanity: 0x359 module count -> IR 96 = %r, expected 3" % (blk[0],)


def test_bms_alarm_b_reaches_no_register_q3():
    """Q3: the 0x35A alarm frame is received and staged but surfaces on NO Modbus
    input register. Snapshot IR 81-106, inject only 0x35A with distinctive bytes,
    and confirm nothing in the BMS block moved."""
    from arm_sim_modbus import ModbusDsp
    from arm_sim_can import CanBattery
    sim = _factory()
    bat = CanBattery(sim)
    mb = ModbusDsp(sim)
    bat.settle()
    before = mb.read_input(81, 26) or [None] * 26    # IR 81..106
    bat.send(0x35A, bytes([0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0xFF, 0x11, 0x22]))
    bat.settle()
    after = mb.read_input(81, 26) or [None] * 26
    diff = [(81 + i, before[i], after[i]) for i in range(26) if before[i] != after[i]]
    assert not diff, "Q3: 0x35A changed BMS registers (should reach none): %s" % diff


# --- fan config HR 178 / 246 / 247: Modbus write validator (fan bytes) --------
# Each fan byte is (MaxSpeed% << 1) | Slope. The factory dongle validator accepts a
# write only if EVERY fan byte the register carries has MaxSpeed in 10..100 (slope
# bit free); otherwise exception 3 and nothing is stored. HR 247 carries only Fan5
# (low byte); its high byte is ignored. RAM: HR 178 lo/hi -> 0x2000c883/c884
# (Fan1/Fan2), HR 246 lo/hi -> 0x2000c885/c87d (Fan3/Fan4), HR 247 lo -> 0x2000c87e
# (Fan5). docs/wiring/ARM-UART5-dongle/HR176_180-power-caps-fans-FunctionEn2.md.
FAN_RAM = {1: 0x2000c883, 2: 0x2000c884, 3: 0x2000c885, 4: 0x2000c87d, 5: 0x2000c87e}
FAN_WRITES = [
    # (reg, value, verdict, {fan: stored byte} on accept)
    (178, 0x6f58, "accept",   {1: 0x58, 2: 0x6f}),        # 44 % off / 55 % on
    (178, 0x1514, "accept",   {1: 0x14, 2: 0x15}),        # 10 % = min
    (178, 0xc9c8, "accept",   {1: 0xc8, 2: 0xc9}),        # 100 % = max
    (178, 0x8d12, "reject:3", {}),                        # Fan1 9 %
    (178, 0xcb8d, "reject:3", {}),                        # Fan2 101 %
    (246, 0x6f58, "accept",   {3: 0x58, 4: 0x6f}),
    (246, 0x128d, "reject:3", {}),                        # Fan4 9 %
    (246, 0x8dcb, "reject:3", {}),                        # Fan3 101 %
    (247, 0x6f6f, "accept",   {5: 0x6f}),                 # high byte ignored
    (247, 0x0012, "reject:3", {}),                        # Fan5 9 %
    (247, 0x00ca, "reject:3", {}),                        # Fan5 101 %
]


def test_fan_cfg_write_validator():
    """HR 178/246/247 fan bytes: accepted MaxSpeed range 10-100 % per byte (the
    manual's portal range, p.71), slope bit unconstrained, stored byte-for-byte in
    the per-fan settings RAM. Fresh boot per write (settings_contract)."""
    if not _IMAGE[0] or not os.path.exists(_IMAGE[0]):
        raise Skip("no factory image given (pass a flat .bin as the argument)")
    from settings_contract import FactoryBackend

    class _Fb(FactoryBackend):
        def _make(self):
            sim, mb = FactoryBackend._make(self)
            self.sim = sim
            return sim, mb

    fb = _Fb(_IMAGE[0])
    bad = []
    for reg, val, want, stored in FAN_WRITES:
        got = fb.write_verdict(reg, val)
        ram = {f: fb.sim.uc.mem_read(a, 1)[0] for f, a in FAN_RAM.items()}
        if got != want:
            bad.append("HR%d=0x%04x: %s (want %s)" % (reg, val, got, want))
        for f, b in stored.items():
            if ram[f] != b:
                bad.append("HR%d=0x%04x: Fan%d RAM 0x%02x (want 0x%02x)" % (reg, val, f, ram[f], b))
        if want != "accept" and any(ram[f] != 0x8c for f in FAN_RAM):
            bad.append("HR%d=0x%04x rejected but RAM changed: %r" % (reg, val, ram))
    assert not bad, "; ".join(bad)


# --- Smart Load port: AC-couple / Smart Load controllers -> IR 77 / 153 / 232 ---
# The ARM's two Smart Load port controllers run in the main control pass
# (sub_080359b8): sub_08035590 (Smart Load -> 0x2000d9c8 bit 5) and sub_08035724
# (AC Couple -> bit 6). sub_0801a678 mirrors them into IR 77 (0x2000d0e6): bit 2 =
# HR 179 b11 AND engaged, bit 4 = HR 179 b13 AND engaged; bits 1/3 = that AND the
# filtered port power != 0. The port power is the safety CPU's signed USART2 bank
# +0x88 (0.1 W): its inbound part -> IR 153, outbound part (clamped to the total
# output bank +0x64) -> IR 232, both low-pass filtered (0.95/0.05 per pass) and
# served /10. Settings go in over Modbus; the "physics" (battery V at bank +0x0a in
# 0.01 V, mode byte bank +0, PV powers +0x94/+0x98, port power) is re-seeded at the
# top of every control pass, as no USART2 stream runs. Both enables at once are
# refused by the HR 179 write validator (exception 3). Manual §13 pp.43-44.
# docs/wiring/ARM-UART5-dongle/IR153_235-beyond-spec.md, IR077-ACInputType.md.
_PORT_BANK = 0x2000ce5c


class _PortRig:
    def __init__(self):
        from arm_sim_modbus import ModbusDsp
        from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ
        self.sim = _factory()
        self.mb = ModbusDsp(self.sim)
        uc = self.uc = self.sim.uc
        self.phys = dict(mode=0x40, vbat=5300, pv=0, port=0, out=0)
        self.passes = 0
        # Harness gap: internal-flash programming (settings save after an HR write)
        # spins on FLASH_SR.BSY, which nothing models -> report "done" (EOP).
        uc.hook_add(UC_HOOK_MEM_READ, lambda u, a, ad, sz, v, x:
                    u.mem_write(0x4002200c, (0x20).to_bytes(4, "little")),
                    begin=0x4002200c, end=0x4002200f)
        uc.hook_add(UC_HOOK_CODE, self._pass, begin=0x080359b8, end=0x080359b9)
        uc.hook_add(UC_HOOK_CODE, lambda u, a, sz, x: self._seed(), begin=0x0801a678, end=0x0801a679)

    def _w(self, addr, val, n):
        self.uc.mem_write(addr, (val & ((1 << (8 * n)) - 1)).to_bytes(n, "little"))

    def _seed(self):
        p = self.phys
        self._w(_PORT_BANK + 0x00, p["mode"], 1)
        self._w(_PORT_BANK + 0x0a, p["vbat"], 2)
        self._w(_PORT_BANK + 0x94, p["pv"], 4)
        self._w(_PORT_BANK + 0x98, 0, 4)
        self._w(_PORT_BANK + 0x88, p["port"], 4)
        self._w(_PORT_BANK + 0x64, p["out"], 4)
        self._w(0x2000da3c, 0x16, 2)          # tag 0/1/3 records "fresh"

    def _pass(self, uc, a, sz, x):
        self._seed()
        self.passes += 1

    def _clr(self):
        self.mb._rx = []; self.mb._rlen = 0; self.mb._resp = None; self.sim._halt = False

    def hr(self, reg, val):
        for _ in range(3):
            e = self.mb.write_single(reg, val); self._clr()
            if e is not None:
                return e

    def ir(self, reg):
        for _ in range(3):
            v = self.mb.read_input(reg); self._clr()
            if v is not None:
                return v[0]

    def settle(self, passes=3, **phys):
        self.phys.update(phys)
        p0, steps = self.passes, 0
        while self.passes - p0 < passes and steps < 4 * passes:
            self.sim.run(400_000); steps += 1
        if self.passes - p0 < passes:
            from unicorn.arm_const import UC_ARM_REG_PC
            pc = self.uc.reg_read(UC_ARM_REG_PC)
            if 0x20000000 <= pc < 0x20010000:
                # Known harness gap (docs/28): an exception taken inside a Thumb IT
                # block can return the factory into RAM and stop the control loop.
                raise Skip("harness stalled: factory PC in RAM (0x%08x) after %d control "
                           "passes -- IT-block exception-entry gap in tools/arm_sim.py"
                           % (pc, self.passes))


def test_ac_couple_controller_and_ir153():
    """AC Couple (HR 179 b11), Use-Volt mode, start 50.0 V / end 54.0 V: IR 77 bit 2
    latches on at Vbat <= start (0.1 V resolution) and off at >= end, only in
    Battery off-grid (state 0x40); no engage delay on the ARM side. Inbound port
    power is served on IR 153 (/10, magnitude), outbound gives 0; IR 232 stays 0.
    HR 179 with b11 and b13 together is refused (exception 3, register unchanged)."""
    g = _PortRig()
    for reg, val in ((120, 0x80), (179, 0x0800), (222, 500), (223, 540)):
        assert g.hr(reg, val) == val, "HR %d write 0x%04x not echoed" % (reg, val)
    bad = []
    for vbat, want in ((5300, 0), (5010, 0), (5009, 1), (5390, 1), (5400, 0), (5100, 0), (4990, 1)):
        g.settle(vbat=vbat)
        got = (g.ir(77) >> 2) & 1
        if got != want:
            bad.append("Vbat %.2f V: IR 77 bit 2 = %d (want %d)" % (vbat / 100, got, want))
    for mode, want in ((0x10, 0), (0x04, 0), (0x40, 1)):
        g.settle(mode=mode)
        got = (g.ir(77) >> 2) & 1
        if got != want:
            bad.append("state 0x%02x: IR 77 bit 2 = %d (want %d)" % (mode, got, want))
    g.settle(passes=120, port=-55550)
    ir153, ir232, ir77 = g.ir(153), g.ir(232), g.ir(77)
    if not 5400 <= ir153 <= 5555:
        bad.append("inbound -5555.0 W: IR 153 = %r after 120 passes (want ~5555)" % ir153)
    if ir232 != 0:
        bad.append("inbound: IR 232 = %r (want 0)" % ir232)
    if ir77 & 0x06 != 0x06:
        bad.append("inbound: IR 77 = 0x%02x (want bits 1, 2)" % ir77)
    if g.ir(583) != (-5555) & 0xFFFF:
        bad.append("IR 583 (signed port power /10) != -5555")
    g.settle(passes=8, port=55550)
    if g.ir(153) != 0:
        bad.append("outbound: IR 153 != 0")
    if g.hr(179, 0x2800) is not None or g.mb.read_holding(179) != [0x0800]:
        bad.append("HR 179 = b11|b13 was accepted")
    g._clr()
    assert not bad, "; ".join(bad)


def test_smart_load_controller_and_ir232():
    """Smart Load (HR 179 b13), Use-Volt mode, start 54.0 V / end 48.0 V, start PV
    0.5 kW, on-grid (state 0x10): IR 77 bit 4 latches on at Vbat >= start, off below
    end, and is gated each pass by PV > start PV (in 0.1 kW steps: 600 W on, 599 W
    off); off-grid (0x40) skips the PV gate. Outbound port power is served on IR 232
    (/10), capped at the total output (bank +0x64); IR 153 stays 0."""
    g = _PortRig()
    g.phys.update(mode=0x10, vbat=5000, pv=10000, out=30000)
    for reg, val in ((120, 0x80), (179, 0x2000), (213, 540), (214, 480), (217, 5)):
        assert g.hr(reg, val) == val, "HR %d write 0x%04x not echoed" % (reg, val)
    bad = []
    steps = ((dict(vbat=5390), 0), (dict(vbat=5400), 1), (dict(vbat=4800), 1),
             (dict(vbat=4799), 0), (dict(vbat=5400), 1), (dict(pv=5990), 0),
             (dict(pv=6000), 1), (dict(pv=0), 0), (dict(mode=0x40), 1))
    for ph, want in steps:
        g.settle(**ph)
        got = (g.ir(77) >> 4) & 1
        if got != want:
            bad.append("%r: IR 77 bit 4 = %d (want %d)" % (ph, got, want))
    g.settle(passes=120, mode=0x10, pv=10000, port=12345)
    ir232, ir153 = g.ir(232), g.ir(153)
    if not 1150 <= ir232 <= 1234:
        bad.append("outbound +1234.5 W: IR 232 = %r after 120 passes (want ~1234)" % ir232)
    if ir153 != 0:
        bad.append("outbound: IR 153 = %r (want 0)" % ir153)
    g.settle(passes=120, port=55550, out=20000)
    ir232 = g.ir(232)
    if not 1900 <= ir232 <= 2050:      # still converging from 3000 W
        bad.append("port 5555 W, total out 2000 W: IR 232 = %r (want capped ~2000)" % ir232)
    assert not bad, "; ".join(bad)


# --- Load powers: Grid-tab Pload, IR 170 / 211 / 212, IR 16/17/24/27 -----------
# sub_0801a1f0 fills the 0x2000d0e4 power block from filtered floats (0.95/0.05 per
# pass) built from signed USART2 bank words: +0x70 inverter AC power (+ -> Pinv IR 16,
# - -> Prec IR 17), +0x7c grid power (+ -> Ptouser IR 27), +0x64 EPS-port power
# (on-grid -> Peps_port IR 211 only; off-grid -> Peps IR 24 too). Grid-tab Pload
# (0x2000d154, 0.1 W, no IR; the home-screen house figure) = max(0, inverter + grid
# - AC-couple inflow); IR 170 (LOAD-tab Pload, 0x2000d168) = Peps + Grid-tab Pload;
# IR 212 = max(0, Grid-tab Pload - Peps_port - Psmart).
# docs/wiring/ARM-UART5-dongle/IR153_235-beyond-spec.md "Load powers".
class _LoadRig(_PortRig):
    words = {}

    def _seed(self):
        super()._seed()
        for off, v in self.words.items():
            self._w(_PORT_BANK + off, v, 4)


def test_load_power_derivation():
    """Grid-tab Pload = max(0, inverter + grid power); IR 170 = Peps + Grid-tab Pload;
    IR 211/212 split it on-grid; off-grid the EPS power is Peps and Grid-tab Pload is 0.
    Seeds in 0.1 W; IR values in W; filtered values are allowed 1 % + 10 W slack."""
    g = _LoadRig()
    cases = (  # (mode, {bank off: 0.1 W}, {IR: W}, Grid-tab Pload W)
        (0x10, {0x70: 30000, 0x7c: 20000}, {16: 3000, 17: 0, 24: 0, 27: 2000, 170: 5000, 211: 0, 212: 5000}, 5000),
        (0x10, {0x70: 30000, 0x7c: -20000}, {16: 3000, 27: 0, 170: 1000, 212: 1000}, 1000),
        (0x10, {0x70: -30000, 0x7c: 20000}, {16: 0, 17: 3000, 27: 2000, 170: 0}, 0),
        (0x10, {0x64: 30000, 0x70: 20000, 0x7c: 10000}, {24: 0, 170: 3000, 211: 3000, 212: 0}, 3000),
        (0x40, {0x64: 30000}, {24: 3000, 170: 3000, 211: 3000, 212: 0}, 0),
    )
    bad = []
    for mode, words, want, grid_pload in cases:
        g.words = {0x64: 0, 0x70: 0, 0x7c: 0}
        g.words.update(words)
        g.settle(passes=160, mode=mode, out=words.get(0x64, 0))   # 0.95**160 < 5e-4
        ok = lambda got, w: got is not None and abs(got - w) <= w // 100 + 10
        for reg, w in want.items():
            got = g.ir(reg)
            got = got - 65536 if got is not None and got > 32767 else got
            if not ok(got, w):
                bad.append("mode 0x%02x %r: IR %d = %r (want ~%d)" % (mode, words, reg, got, w))
        gp = int.from_bytes(bytes(g.uc.mem_read(0x2000d154, 4)), "little", signed=True) // 10
        if not ok(gp, grid_pload):
            bad.append("mode 0x%02x %r: Grid-tab Pload = %d W (want ~%d)" % (mode, words, gp, grid_pload))
    assert not bad, "; ".join(bad)


# --- RTC software calendar: walk the clock forward (docs/36) ----------------
# The factory's 1 s RTC tick/calendar-advance is sub_08018bc0; the calendar is a
# 7-byte struct at 0x2000d850 (+0 s,+1 min,+2 hr,+3 day,+4 mon,+5 yr,+6 wd) and a
# prescaler byte at 0x2000dba7 makes it advance every 2nd call (2 calls = +1 s).
# We register it with the simulator's RTC control (sim.configure_rtc / set_rtc /
# advance_rtc) and run the shared RTC_WALK contract -- the SAME vectors our
# firmware is held to in test_arm_sim_self_only.py. Self-contained: no boot.
#
# This clock is the foundation every time-of-day feature keys off -- including
# the energy-counter DAILY ROLLOVER at IR 28-37
# (docs/wiring/ARM-UART5-dongle/input-028_059-energy-counters.md), a FOLLOW-UP still blocked
# on locating that image's energy struct/accumulator (RE hand-off in docs/36).
FAC_RTC_TICK     = 0x08018bc0
FAC_CALENDAR     = 0x2000d850
FAC_RTC_PRESCALE = 0x2000dba7


# --- Energy counters: which power each one integrates, and in which modes -----
# sub_08036274 (called twice a second) adds power-block slot / 2 (0.1 W) into a
# u32 fraction in the energy struct 0x2000c95c and, at >= 3,600,001, steps the
# daily u16 and cumulative u32 counters by one 0.1 kWh and subtracts 3,600,000.
# Each counter only runs in some primary modes (bank byte 0x2000ce5c). Docs:
# IR028_059-energy-counters.md "How the counters accumulate", and IR153_235 (IR 233-235).
_ENERGY = (  # name, power slot (+0x2000d0e4), fraction, daily, total (+0x2000c95c), modes
    ("Erec IR 32/48", 0x3c, 0xbe, 0x30, 0x66, {0x10}),
    ("Einv IR 31/46", 0x30, 0xc6, 0x34, 0x6e, {0x04, 0x10}),
    ("Etouser IR 37/58", 0x34, 0xb6, 0x2c, 0x5e, {0x04, 0x10, 0x11, 0x19}),
    ("Etogrid IR 36/56", 0x38, 0xba, 0x2e, 0x62, {0x04, 0x10, 0x11, 0x19}),
    ("Eeps IR 35/54", 0x60, 0xb2, 0x2a, 0x5a, {0x40, 0x80}),
    ("EepsL1N IR 133/135", 0x64, 0xca, 0x36, 0x72, {0x40, 0x80}),
    ("EepsL2N IR 134/137", 0x68, 0xce, 0x38, 0x76, {0x40, 0x80}),
    ("Echg IR 33/50", 0x24, 0xa2, 0x22, 0x4a, {0x08, 0x10, 0x19, 0x40}),
    ("Edischg IR 34/52", 0x20, 0xa6, 0x24, 0x4e, {0x08, 0x10, 0x19, 0x40}),
    ("Eaccouple IR 233/234", 0x7c, 0xd2, 0x3a, 0x7a, {0x04, 0x10, 0x11, 0x19, 0x40}),
)


def test_energy_counter_integrands_and_mode_gates():
    """Every slot holds 2 kW and every fraction sits one call short of the step:
    one call of the routine must step exactly the counters whose mode gate is open."""
    sim = _factory()
    rd = lambda a, n: int.from_bytes(sim.uc.mem_read(a, n), "little")
    wr = lambda a, v, n: sim.uc.mem_write(a, v.to_bytes(n, "little"))
    E, P, P_W = 0x2000c95c, 0x2000d0e4, 20000           # 2 kW in 0.1 W
    bad = []
    for mode in (0x02, 0x04, 0x08, 0x10, 0x11, 0x19, 0x20, 0x40, 0x80):
        wr(0x2000ce5c, mode, 1)
        for _, slot, frac, day, tot, _m in _ENERGY:
            wr(P + slot, P_W, 4)
            wr(E + frac, 3_600_001 - P_W // 2, 4)
            wr(E + day, 100, 2)
            wr(E + tot, 1000, 4)
        sim.call(0x08036274)
        for name, slot, frac, day, tot, modes in _ENERGY:
            want = 1 if mode in modes else 0
            got = (rd(E + day, 2) - 100, rd(E + tot, 4) - 1000)
            f_want = 1 if want else 3_600_001 - P_W // 2   # stepped, or untouched
            if got != (want, want) or rd(E + frac, 4) != f_want:
                bad.append("mode 0x%02x %s: day/total +%s, fraction %d (want +%d, %d)"
                           % (mode, name, got, rd(E + frac, 4), want, f_want))
    assert not bad, "; ".join(bad)


def _factory_rtc():
    """A factory sim with its RTC registered; SKIPs if this image's clock does
    not behave as ceaa-07xx (e.g. the 05-series reference/ceaa-07xx_vE_260214.bin, whose RTC
    advance is a different function) -- per-image discipline, like the timewindow
    profiles."""
    sim = _factory()
    sim.configure_rtc(FAC_CALENDAR, FAC_RTC_TICK, FAC_RTC_PRESCALE, calls_per_sec=2)
    try:
        sim.set_rtc(0, 0, 0, 1, 1, 24)
        sim.advance_rtc(1)
    except Exception as e:                       # wrong image can fault the call
        raise Skip("RTC tick probe faulted (not ceaa-07xx?): %s" % e)
    if sim.get_rtc() != (1, 0, 0, 1, 1, 24):
        raise Skip("RTC tick 0x%08x did not advance 0x%08x by 1 s -- image is not "
                   "ceaa-07xx_vE_260214 (07-series-specific, docs/36)"
                   % (FAC_RTC_TICK, FAC_CALENDAR))
    return sim


def test_rtc_calendar_walks_forward():
    """Walk the factory RTC forward across second/minute/hour/day/month/year and
    leap boundaries (the shared RTC_WALK contract) and confirm the calendar
    accumulates correctly. The factory image is the oracle; our firmware is held
    to the same vectors in test_arm_sim_self_only.py.

    07-series-specific (addresses in docs/36); SKIPs on other images."""
    sim = _factory_rtc()
    for label, start, secs, exp in RTC_WALK:
        sim.set_rtc(*start)
        sim.advance_rtc(secs)
        got = sim.get_rtc()
        assert got == exp, ("factory RTC walk %s: from %r +%ds = %r, expected %r"
                            % (label, start, secs, got, exp))


def test_rtc_is_live_clock():
    """Drive the factory RTC forward and confirm a dongle read reflects it: its
    Modbus time registers reconstruct from the live calendar, not an echo of the
    last write (the shared check_live_clock contract). 07-series-specific; SKIPs
    on other images."""
    from arm_sim_modbus import ModbusDsp
    sim = _factory_rtc()
    check_live_clock(sim, ModbusDsp)         # factory answers on USART3 in the harness


# --- AFCI board on UART4 -> IR 140-152 / IR 144 latch / W002 (IR 62 bit 2) -----
# The 12000XP is the Modbus-RTU master on UART4 to an external AFCI (PV arc) board
# when PV Arc is on (HR 179 bit 12). tests/arm_sim_uart4.py plays the board, so the
# whole chain runs on the factory's own code: request builder sub_0803d96c -> UART4
# TX/RX ISR -> frame-silence event -> CRC + parser sub_0803da78 -> block 0x2000d6d0
# -> threshold compare sub_0803d90c (HR 180, channel mask 0x2000c88e) -> latch
# 0x2000db62 -> warning bit sub_0801ad9a -> WarningCode. Read back over Modbus.
# docs/wiring/ARM-UART5-dongle/IR140_152-AFCI.md.
FAC_FUNCEN2 = 0x2000c87f        # HR 179 (u32 word, low half served)
PVARC_EN    = 1 << 12           # HR 179 bit 12 -- the HMI `PV Arc` checkbox


def _model_flash_sr(sim):
    """Make FLASH_SR (0x4002200c) read 0: idle, no error. The harness maps it as
    plain RAM, so the factory's FLASH_ClearFlag(0x35) (write-1-to-clear) leaves
    BSY stuck at 1 and its settings save to internal flash (option bytes + the
    0x0807f800 backup page, sub_0801d1d8) spins forever in FLASH_WaitForLastOperation.
    A real STM32 clears those bits; the AFCIAlarmClr write below triggers that save."""
    from unicorn import UC_HOOK_MEM_READ
    sim.uc.hook_add(UC_HOOK_MEM_READ,
                    lambda uc, ac, a, sz, v, u: uc.mem_write(0x4002200c, b"\0\0\0\0"),
                    begin=0x4002200c, end=0x4002200f)


def _afci_read(fn, reg, n=1, tries=3):
    """A Modbus read, retried: after a long UART4 pump the first USART3 reply is
    occasionally not captured (a harness timing gap, not a firmware answer)."""
    for _ in range(tries):
        r = fn(reg, n)
        if r is not None:
            return r
    return None


def test_afci_uart4_poll_threshold_latch_and_clear():
    """Feed AFCI board replies on UART4 and check, over the Modbus path:
    (1) the three 4-word polls land raw in IR 140-143 / 145-148 / 149-152;
    (2) IR 144 bit n latches only when arc CH(n+1) is STRICTLY above HR 180 (150)
        AND bit n of the default channel mask 0x0A is set -- so CH1/CH3 never latch
        on a default-configured unit (docs/31 quirk);
    (3) the latch raises W002 "AFCI High" (IR 62 bit 2);
    (4) a Modbus write to HR 179 can NOT set PV Arc (the validator strips bit 12,
        docs/31 quirk) -- so PV Arc is turned on here the way the HMI editor
        sub_08008954 does it, by setting the RAM bit;
    (5) writing HR 179 bit 2 (AFCIAlarmClr) clears IR 144 and W002, self-clears,
        and -- because that write also drops bit 12 -- switches AFCI off, which
        zeroes IR 140-152. Factory-only: our firmware has no UART4 AFCI master."""
    from arm_sim_modbus import ModbusDsp
    from arm_sim_uart4 import AfciBoard
    sim = _factory()
    _model_flash_sr(sim)
    mb = ModbusDsp(sim)
    board = AfciBoard(sim)

    assert mb.read_holding(180) == [150], "HR 180 AFCIArcThreshold default"
    assert mb.read_input(140, 13) == [0] * 13, "IR 140-152 with AFCI off"
    mb.write_single(179, PVARC_EN)
    assert mb.read_holding(179) == [0], "HR 179 bit 12 must be stripped on a Modbus write"
    assert not board.requests, "no UART4 poll while PV Arc is off"

    sim.w32(FAC_FUNCEN2, sim.r32(FAC_FUNCEN2) | PVARC_EN)       # HMI `PV Arc: Enable`
    board.set_block(0, [1001, 1002, 1003, 1004])     # -> IR 140-143 currents
    board.set_block(5, [151, 150, 151, 151])         # -> IR 145-148 real-time arc
    board.set_block(12, [2001, 2002, 2003, 2004])    # -> IR 149-152 max arc
    assert board.pump_until(lambda: len(board.requests) >= 3, 120_000_000), \
        "factory did not poll the AFCI board on UART4: %r" % board.requests
    board.pump(4_000_000)                                # let the last reply land
    assert [r[1] for r in board.requests[:3]] == [0, 5, 12] and \
        all(r[0] == 3 and r[2] == 4 for r in board.requests[:3]), board.requests

    ir = _afci_read(mb.read_input, 140, 13)
    assert ir is not None, "no Modbus reply for IR 140-152"
    assert ir[0:4] == [1001, 1002, 1003, 1004], "IR 140-143 = %r" % (ir[0:4],)
    assert ir[5:9] == [151, 150, 151, 151], "IR 145-148 = %r" % (ir[5:9],)
    assert ir[9:13] == [2001, 2002, 2003, 2004], "IR 149-152 = %r" % (ir[9:13],)
    # over-threshold = CH1, CH3, CH4 (CH2 == 150 is not '>'); mask 0x0A keeps CH4 only
    assert ir[4] == 0x08, "IR 144 AFCIFlag = 0x%02x, expected 0x08" % ir[4]
    w = _afci_read(mb.read_input, 62)
    assert w and w[0] & 0x4, "W002 AFCI High (IR 62 bit 2) not raised: %r" % (w,)
    assert not (w[0] & 0x2), "W001 AFCI Com failure raised with the board answering"

    mb.write_single(179, 1 << 2)                          # AFCIAlarmClr
    # Run only until the UART4 task has acted (latch, W002 and the block cleared),
    # then read back: a long run here could hit the harness crash docs/28 lists (an
    # ISR returning into RAM), which is not firmware behaviour.
    board.pump_until(lambda: sim.rbytes(0x2000db62, 1) == b"\0"
                     and not (sim.r32(0x2000d80c) & 0x4)
                     and sim.rbytes(0x2000d6d0, 32) == bytes(32), 20_000_000, step=500_000)
    hr = _afci_read(mb.read_holding, 179)
    assert hr == [0], "HR 179 after AFCIAlarmClr = %r (bit 2 should self-clear)" % (hr,)
    assert _afci_read(mb.read_input, 144) == [0], "IR 144 latch not cleared by AFCIAlarmClr"
    w = _afci_read(mb.read_input, 62)
    assert w is not None and not (w[0] & 0x4), "W002 not cleared: %r" % (w,)
    ir = _afci_read(mb.read_input, 140, 13)
    assert ir == [0] * 13, \
        "AFCI off (bit 12 dropped by the write) should zero IR 140-152: %r" % (ir,)


# --- battery type (HR 0 bits 8-9) and the lead-acid-only HR writes ----------
# HR 0 bits 8-9 are the Battery Type (0 none, 1 lead-acid, 2 lithium; the bare
# boot is 0x9ac0 = lithium). Writing a new type over Modbus runs the same
# battery-type defaults loader (sub_08012bae) as the HMI's Common › SET: HR 99
# 57.4 -> 56.4 V, HR 120 0x90 -> 0 (Use SOC -> Use Vol), HR 147 150 -> 350 Ah.
# HR 144 (float) is writable only in lead-acid mode, 48.0 V .. min(HR 99, 58.0 V).
# The remaining lead-acid parameters have fixed windows that do NOT depend on
# the type. docs/wiring/ARM-UART5-dongle/HR099_102-leadacid-charge.md,
# HR147_148-battery-capacity.md, HR149_151-equalization.md,
# HR106_109-leadacid-temp-limits.md.
HR0_LITHIUM, HR0_LEADACID = 0x9ac0, 0x99c0

LEADACID_DEFAULTS = {99: (574, 564), 120: (0x90, 0), 147: (150, 350)}
LEADACID_UNCHANGED = (100, 101, 102, 106, 107, 108, 109, 144, 148, 149, 150, 151)

# (pre-writes, reg, value, verdict); every row is a fresh boot.
LEADACID_WRITES = [
    ((), 144, 540, "reject:3"),                        # lithium: float never writable
    (((0, HR0_LEADACID),), 144, 479, "reject:3"),
    (((0, HR0_LEADACID),), 144, 480, "accept"),        # 48.0 V
    (((0, HR0_LEADACID),), 144, 564, "accept"),        # = HR 99 (56.4 V default)
    (((0, HR0_LEADACID),), 144, 565, "reject:3"),      # > HR 99
    (((0, HR0_LEADACID), (99, 590)), 144, 580, "accept"),    # cap 58.0 V
    (((0, HR0_LEADACID), (99, 590)), 144, 581, "reject:3"),
    ((), 147, 0, "reject:3"), ((), 147, 1, "accept"),
    ((), 147, 10001, "accept"), ((), 147, 0xffff, "accept"),   # PDF says 0-10000
    ((), 148, 399, "reject:3"), ((), 148, 400, "accept"),
    ((), 148, 590, "accept"), ((), 148, 591, "reject:3"),
    ((), 149, 0, "reject:3"), ((), 149, 479, "reject:3"),      # manual: "0 for lithium"
    ((), 149, 480, "accept"), ((), 149, 590, "accept"), ((), 149, 591, "reject:3"),
    ((), 150, 0, "accept"), ((), 150, 365, "accept"), ((), 150, 366, "reject:3"),
    ((), 151, 0, "accept"), ((), 151, 24, "accept"), ((), 151, 25, "reject:3"),
    ((), 106, 0x8000, "accept"), ((), 106, 100, "accept"), ((), 106, 101, "reject:3"),
    ((), 108, 0xffff, "accept"), ((), 108, 101, "reject:3"),
    ((), 107, 299, "reject:3"), ((), 107, 300, "accept"),
    ((), 107, 0x7fff, "accept"), ((), 107, 0x8000, "reject:3"),
    ((), 109, 299, "reject:3"), ((), 109, 300, "accept"), ((), 109, 0x8000, "reject:3"),
]


class _VerdictRig:
    """One fresh factory boot (settings_contract.FactoryBackend) that can take
    several HR writes in a row, classifying each reply, then read registers."""
    def __init__(self):
        if not _IMAGE[0] or not os.path.exists(_IMAGE[0]):
            raise Skip("no factory image given (pass a flat .bin as the argument)")
        from settings_contract import FactoryBackend
        from unicorn import UC_HOOK_MEM_WRITE
        self.sim, self.mb = FactoryBackend(_IMAGE[0])._make()
        self.tx = bytearray()
        self.sim.uc.hook_add(UC_HOOK_MEM_WRITE,
                             lambda u, a, ad, s, v, x: self.tx.append(v & 0xFF),
                             begin=self.mb.dr, end=self.mb.dr + 4)

    def write(self, reg, val):
        import struct
        from settings_contract import _verdict_from_tx
        from arm_sim_modbus import _frame, FC_WRITE_SINGLE, CR1_RXNEIE, CR1_TXEIE, _TXN_CHUNK
        sim, mb = self.sim, self.mb
        self.tx.clear()
        mb._rx = list(_frame(mb.addr, FC_WRITE_SINGLE, struct.pack("<HH", reg, val), mb.sn))
        mb._tx, mb._rlen, mb._match, mb._resp = bytearray(), 0, (lambda w: False), None
        for _ in range(6_000_000 // _TXN_CHUNK):
            cr1 = sim.r32(mb.cr1)
            if (cr1 & CR1_RXNEIE and mb._rx) or (cr1 & CR1_TXEIE):
                sim.pend_irq(mb.vec)
            sim.run(_TXN_CHUNK)
            v = _verdict_from_tx(self.tx, mb.addr, FC_WRITE_SINGLE)
            if v != "silent":
                return v
        return "silent"

    def read(self, reg):
        r = self.mb.read_holding(reg)
        return None if r is None else r[0]


def test_battery_type_write_loads_leadacid_defaults():
    """HR 0 = lead-acid (bits 8-9 = 1) is accepted and loads the lead-acid
    defaults, exactly the changes the HMI Common › Battery Type › SET makes."""
    rig = _VerdictRig()
    regs = (0,) + tuple(LEADACID_DEFAULTS) + LEADACID_UNCHANGED
    before = {r: rig.read(r) for r in regs}
    assert before[0] == HR0_LITHIUM, "bare boot HR 0 = 0x%04x" % before[0]
    assert rig.write(0, HR0_LEADACID) == "accept"
    after = {r: rig.read(r) for r in regs}
    assert after[0] == HR0_LEADACID, "HR 0 read back 0x%04x" % after[0]
    bad = ["HR%d %s -> %s (want %s -> %s)" % (r, before[r], after[r], a, b)
           for r, (a, b) in LEADACID_DEFAULTS.items() if (before[r], after[r]) != (a, b)]
    bad += ["HR%d changed %s -> %s" % (r, before[r], after[r])
            for r in LEADACID_UNCHANGED if before[r] != after[r]]
    assert not bad, "; ".join(bad)


HR0_WRITES = (                      # (value, verdict) on a fresh boot, HR 0 = 0x9ac0
    (0x9ac0, "accept"), (0x1ac1, "accept"),   # bare boot / a real unit's value
    (0x9ad0, "accept"), (0x9ad1, "reject:3"), # bits 0-4: 0-16
    (0x9a00, "reject:3"), (0x9ae0, "accept"), # bits 5-7: 1-7
    (0x9bc0, "reject:3"), (0x98c0, "accept"), # bits 8-9: 0-2
    (0xfac0, "accept"),                       # bits 10-14 / 15: not checked
)
# HR 0 bits 5-7 (power-rating code) -> HR 101 / HR 102 after the write (bare boot 250 / 250)
HR0_RATING_CURRENTS = {1: 180, 3: 230, 4: 250, 5: 270, 6: 250, 7: 250}


def test_hr0_hr1_write_validation():
    """HR 0 is range-checked per bit field (sub_080136d0); a change of the power-rating
    code (bits 5-7) reloads the per-model charge/discharge current limits into HR 101/102,
    and bits 0-4 = 8 selects grid-default set A (HR 27/28). HR 1 takes any value."""
    bad = []
    for val, want in HR0_WRITES:
        rig = _VerdictRig()
        got = rig.write(0, val)
        back = rig.read(0)
        if got != want:
            bad.append("HR0=0x%04x: %s (want %s)" % (val, got, want))
        if back != (val if want == "accept" else HR0_LITHIUM):
            bad.append("HR0=0x%04x read back 0x%04x" % (val, back))
    for code, cur in HR0_RATING_CURRENTS.items():
        rig = _VerdictRig()
        rig.write(0, (HR0_LITHIUM & ~0xe0) | code << 5)
        if (rig.read(101), rig.read(102)) != (cur, cur):
            bad.append("code %d: HR101/102 = %s/%s (want %d)" % (code, rig.read(101), rig.read(102), cur))
    rig = _VerdictRig()
    rig.write(0, (HR0_LITHIUM & ~0x1f) | 8)
    if (rig.read(27), rig.read(28)) != (4990, 5010):
        bad.append("bits 0-4 = 8: HR27/28 = %s/%s (want 4990/5010)" % (rig.read(27), rig.read(28)))
    for val in (0x0000, 0x0001, 0x7fff, 0xffff):
        rig = _VerdictRig()
        if rig.write(1, val) != "accept" or rig.read(1) != val:
            bad.append("HR1=0x%04x not accepted / read back 0x%04x" % (val, rig.read(1)))
    assert not bad, "; ".join(bad)


def test_hr0_leadacid_capacity_index():
    """For a lead-acid battery, HR 0 bits 10-14 are the HMI's `Lead-acid Capacity` index:
    the battery defaults loader (sub_08012bae) sets HR 147 = 50 x (n + 1) Ah for n < 31,
    and leaves HR 147 alone for 31 (`Custom`, set via `Customized Capacity`)."""
    bad = []
    for n in (0, 3, 6, 8, 30):
        rig = _VerdictRig()
        val = (HR0_LITHIUM & ~0x7f00) | 1 << 8 | n << 10
        if rig.write(0, val) != "accept":
            bad.append("HR0=0x%04x refused" % val)
        elif rig.read(147) != 50 * (n + 1):
            bad.append("index %d: HR147 = %s (want %d)" % (n, rig.read(147), 50 * (n + 1)))
    rig = _VerdictRig()
    rig.write(147, 1234)
    rig.write(0, (HR0_LITHIUM & ~0x7f00) | 1 << 8 | 31 << 10)
    if rig.read(147) != 1234:
        bad.append("index 31 (Custom): HR147 = %s (want 1234 kept)" % rig.read(147))
    assert not bad, "; ".join(bad)


def test_leadacid_hr_write_windows():
    """HR 144 gated on lead-acid and capped by HR 99; HR 147-151 and 106-109
    fixed windows (where they differ from the PDF/manual, the row says so)."""
    bad = []
    for pre, reg, val, want in LEADACID_WRITES:
        rig = _VerdictRig()
        for r, v in pre:
            if rig.write(r, v) != "accept":
                bad.append("pre-write HR%d=0x%04x refused" % (r, v))
        got = rig.write(reg, val)
        if got != want:
            bad.append("%sHR%d=%d: %s (want %s)" % (
                "[%s] " % ",".join("HR%d=0x%x" % p for p in pre) if pre else "",
                reg, val, got, want))
    assert not bad, "; ".join(bad)


# --- SN (HR 2-6) persistence: now a COMMON test (T24d) ----------------------
# This was factory-only while our firmware did not persist the SN. T24d added HR 2-6
# to the pinned SETTINGS_MAP (slot-0 payload 0x01, right after the single ComAddr
# byte at 0x00), so OURS now journals + restores the SN too -- and the cold-boot
# round-trip moved to test_arm_sim.py::test_sn_persists_across_cold_boot, which holds
# both images to it. Nothing factory-specific remains, so no twin lives here.


# --- zero-dependency runner (same invocation style as test_arm_sim.py) ------
def _main(argv):
    args = [a for a in argv[1:] if not a.startswith("-")]
    if args:
        _IMAGE[0] = args[0]
    return run_tests("Factory-image-only tests", _IMAGE[0] or "<none>", globals())


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
