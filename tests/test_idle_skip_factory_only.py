#!/usr/bin/env python3
"""The shortcuts that make the linked emulators fast must not change what they compute, on any firmware version.

    make test-idle-skip

Runs the same story twice from reset: as the other tests do, and the plain way, with every idle loop executed (LXP_IDLE_SKIP=0,
tools/idle_skip.h) and the ARM's UARTs, CAN and clock in Python (LXP_WIRE_NATIVE=0, tools/modbus_wire.py). All memory, registers, instruction
counts, frames and Modbus answers of every processor have to be equal at the end. On a difference, set only one of the two to find the culprit.

For a new firmware version add a line below. Nothing in the shortcuts is specific to one, so a version where nothing can be skipped fails too.
Needs the proprietary images and Unicorn with the C28x core (tools/dsp_unicorn/README.md); skips without them.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
import bench                                                                            # noqa: E402
import gridboss_link                                                                    # noqa: E402
import dsp_link as L                                                                    # noqa: E402
import scenarios                                                                        # noqa: E402
from arm_sim_runner import Skip                                                         # noqa: E402

SUITE = "emulator shortcuts change nothing", "factory 12000XP, 18kPV, 6000XP and XR 60 App and DSP, EG4 battery"
PLAIN = {"LXP_IDLE_SKIP": "0", "LXP_WIRE_NATIVE": "0"}


def everything(k):
    """{name: value} of all state, without pointers of the host."""
    s, d = k.arm.sim, k.dsp
    out = {"ARM RAM": bytes(s.uc.mem_read(0x20000000, 0x10000)), "ARM peripherals": bytes(s.uc.mem_read(0x40000000, 0x30000)),
           "ARM registers": [s.uc.reg_read(r) for r in k._arm_registers()], "ARM instructions, last run": s._insns, "ARM ticks": k.arm.ticks, "ARM shadow": sorted(s.shadow.items()),
           "settings flash": bytes(s.spi_flash.mem), "ports": [list(map(str, p.state())) for p in k.arm.ports.values()],
           "ARM interrupts": sorted(k.arm.irqs), "frames": k.sent, "CAN": k.inverter,
           "DSP registers": sorted(d.save()[0].items()), "DSP memory": bytes(d.mem)}
    for p in k.stack.packs if k.stack else ():
        if not hasattr(p, "idle"):                                                      # the XR 60's stand-in, without firmware
            out.update({"battery": (p.ms, p.heard, p.board.regs), "battery frames": p.sent})
            continue
        regs, *memory = p.save()[:6]
        out.update({"battery %d %s" % (p.address, n): v for n, v in
                    [("registers", sorted(regs.items())), ("memory", memory), ("instructions", p.state.insns), ("frames", p.sent)]})
    return out


def story(options, model="12000xp"):
    """From reset to on grid, reads and writes, an outage. Returns (all state and answers, share of the instructions skipped by processor)."""
    link = bench.MODELS[model][0]
    k, said = link.on_grid(**options), []
    for i in range(3):
        k.run(300)
        said.append((k.mode, k.reading(), k.read(4, 81, 20), k.write(102, 30 + i)))
    k.dsp.grid = 0
    k.run(1000)
    said.append((k.mode, k.reading()))
    skipped = {"ARM": k.arm.sim.idle.stats[1] / (k.arm.ticks * k.arm.sim._tick_interval)}
    for p in k.stack.packs if k.stack else ():
        if hasattr(p, "idle"):
            skipped["battery %d" % p.address] = p.idle.stats[1] / p.state.insns
    return {**everything(k), "answers": said}, skipped


def compare(**fields):
    b = bench.Bench(**fields)
    why = scenarios.missing(b)
    if why:
        raise Skip(why)
    options = b.images
    if b.batteries:
        options.update(b.bms)
    for name in PLAIN:
        os.environ.pop(name, None)
    fast, skipped = story(options, b.model)
    os.environ.update(PLAIN)
    plain, none = story(options, b.model)
    differ = [n for n in plain if plain[n] != fast[n]]
    assert not differ, "not the same: " + ", ".join(differ)
    assert not any(none.values()), none
    if b.model in ("18kpv", "xr60"):
        assert skipped["ARM"] == 0, "this ARM can be skipped now, so expect it here"             # no loop of these Apps comes back to the same state
        del skipped["ARM"]
    assert all(x > (0.3 if n == "ARM" else 0.8) for n, x in skipped.items()), "hardly anything was skipped: %s" % skipped
    return ", ".join("%s %d%% skipped" % (n, 100 * x) for n, x in skipped.items()) or "the same, nothing skipped"


def test_reference_firmware():
    return compare()


def test_app_04_dsp_05():
    return compare(arm="04", dsp="05")


def test_app_05_dsp_08():
    return compare(arm="05", dsp="08")


def test_app_06_dsp_08():
    return compare(arm="06", dsp="08")


def test_18kpv():
    return compare(model="18kpv", batteries=1)


def test_6000xp():
    return compare(model="6000xp", batteries=1)


def test_6000xp_app_0a():
    return compare(model="6000xp", batteries=1, arm="0A", dsp="0A")


def test_xr60():
    return compare(model="xr60", batteries=1)


def test_xr60_app_08_dsp_0b():
    return compare(model="xr60", batteries=0, arm="08", dsp="0B")


def test_one_battery_with_the_lux_protocol():
    return compare(batteries=1, protocol="lux")


def test_lead_acid():
    return compare(batteries=0)



def test_gridboss_16_alone():
    """Its board is only there in C, so just the idle loops are compared."""
    b = bench.BENCHES["gridboss-alone"]
    why = scenarios.missing(b)
    if why:
        raise Skip(why)

    def run():
        k, said = gridboss_link.alone(), []
        k.backup = 3000
        k.run(300)
        said.append((k.read(4, 1, 26), k.write(24, 9), k.closed))
        k.grid = 0
        k.run(500)
        a, s = k.arm, k.arm.sim
        said.append((k.read(4, 1, 26), k.moves()))
        return {"RAM": bytes(s.uc.mem_read(0x20000000, 0x10000)), "peripherals": bytes(s.uc.mem_read(0x40000000, 0x30000)),
                "registers": [s.uc.reg_read(r) for r in L.Link._arm_registers()], "instructions": s._insns, "settings flash": bytes(s.spi_flash.mem),
                "board": bytes(k.b)[:gridboss_link._Board.w.offset], "CAN": a.can.tx, "answers": said}, s.idle.stats[1] / s._insns
    os.environ.pop("LXP_IDLE_SKIP", None)
    fast, skipped = run()
    os.environ["LXP_IDLE_SKIP"] = "0"
    plain, none = run()
    differ = [n for n in plain if plain[n] != fast[n]]
    assert not differ and not none, "not the same: " + ", ".join(differ)
    return "%d%% skipped" % (100 * skipped)


if __name__ == "__main__":
    scenarios.main(__name__)
