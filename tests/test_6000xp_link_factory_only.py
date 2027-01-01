#!/usr/bin/env python3
"""The factory 6000XP ARM (App 12) and DSP (12), both booted from reset and joined over their serial link (tools/dsp6k_link.py).

    make test-6000xp-link

What it shares with the 12000XP is in test_benches_factory_only.py, benches "6000xp" and "6000xp-lead-acid". Needs both proprietary images and
Unicorn with the C28x core (tools/dsp_unicorn/README.md); skips without them.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip                                                         # noqa: E402
import bench                                                                            # noqa: E402
import dsp6k_link as D                                                                  # noqa: E402
import dsp_link as L                                                                    # noqa: E402
import scenarios                                                                        # noqa: E402
from scenarios import scenario                                                          # noqa: E402

SUITE = "6000XP: ARM + DSP link", os.path.basename(D.KNOWN_ARM)
on_grid = scenario(D.on_grid, cls=D.Link6k)
W008, E017 = 1 << 8, 1 << 17


def needs(arm, dsp):
    why = L.available(arm, dsp)
    if why:
        raise Skip(why)


def faults(k):
    e0, e1, w0, w1 = k.read(4, 60, 4)
    return e1 << 16 | e0, w1 << 16 | w0


def test_dsp_boots_and_sends_telemetry():
    """The DSP alone, with nothing on its serial input: frames of 50 bytes that start 49 01 00 2C, and no pass of its fast loop missed."""
    needs(*D.Link6k.IMAGES)
    d = D.Dsp6k()
    d.run(1500)                                                                         # start-up masks the interrupts for a while
    missed = d.missed
    d.run(1500)
    sent = bytes(b for _, b in d.tx)
    good = [i for i in range(len(sent) - 49) if sent[i:i + 4] == b"\x49\x01\x00\x2c" and D.crc(sent[i:i + 48]) == sent[i + 48:i + 50][::-1]]
    assert len(good) > 20 and d.missed == missed, (len(good), d.missed - missed)


def test_dsp_version_reaches_modbus_only_over_the_link():
    needs(*D.Link6k.IMAGES)
    got = []
    for wire in True, False:
        k = D.Link6k(to_arm=wire)
        k.run(3000)
        got.append(k.read(3, 10)[0] & 0xFF)
    assert got == [0x12, 0], got


def test_new_dsp_waits_for_the_new_app():
    """DSP 12 with App 10 has no fault but never leaves standby: it waits for settings that App 10 doesn't send. App 14 brings them.
    bench.py refuses such pairs, so that nobody takes this for a broken bench."""
    new, old, newer = (bench.firmware(chip, v, "6000xp") for chip, v in (("dsp", "12"), ("arm", "10"), ("arm", "14")))
    needs(old, new)
    needs(newer, new)
    D.on_grid(arm=newer, dsp=new)
    try:
        D.on_grid(arm=old, dsp=new)
    except RuntimeError as e:
        assert "standby" in str(e) and "[0, 0, 0, 0]" in str(e), e
    else:
        raise AssertionError("it went on grid")
    try:
        bench.BENCHES["6000xp"].but(arm="10", dsp="12").on_grid()
    except ValueError:
        return
    raise AssertionError("bench.py takes this pair")


@on_grid
def test_silent_pv_controller_is_e017(k):
    """Its frames go to the App. Without them E017 follows, and the grid still feeds the output. The fault goes when they come back."""
    assert faults(k) == (0, 0), faults(k)
    k.pv.plugged = False
    took = k.until(lambda: faults(k)[0] == E017, 15000, 50)
    assert took is not None, faults(k)
    k.run(1000)
    assert k.dsp.bypass and k.mode == "fault, on grid" and not k.dsp.switching, k.mode
    k.pv.plugged = True
    assert k.until(lambda: faults(k)[0] == 0, 5000, 50) is not None, faults(k)
    assert k.until(lambda: k.mode == "on grid", 60000, 100) is not None, k.mode
    return took


@on_grid
def test_pv_controller_reports_reach_modbus(k):
    """The strings' voltages, its bus voltage and its version. Its own fault and warning bits go into the inverter's. With the stand-in, to choose them."""
    k.pv = D.PvController()
    k.pv.pv1, k.pv.pv2, k.pv.version, k.pv.warnings = 215, 187, 0x17, 1 << 20
    k.run(1500)
    ir = k.read(4, 1, 3)
    assert ir[:2] == [2150, 1870] and abs(ir[2] - 10 * k.dsp.bus) < 50, (ir, k.dsp.bus)
    assert k.read(3, 9)[0] & 0xFF == 0x17 and faults(k) == (0, 1 << 20), (k.read(3, 9), faults(k))


@on_grid
def test_output_is_back_within_a_cycle(k):
    """An outage leaves 15 ms or less without a source."""
    d = k.dsp
    d.grid = 0
    assert k.until(lambda: not d.bypass, 40, 1) is not None
    dark = k.until(lambda: d.switching, 40, 1)
    assert dark is not None and dark <= 15, dark
    return dark


def _returns(k, **how):
    k.dsp.grid = 0
    k.run(2500)
    return k.grid_returns(**how)


@on_grid
def test_output_turns_into_phase_before_the_grid_takes_over(k):
    """Wherever the grid is when it returns, the inverter first turns its output to it. Within 30 degrees the relays close."""
    got = L.forked(k, {str(a): lambda k, a=a: _returns(k, angle=a) for a in (0, 90, 180, 270)})
    assert not any(e for _, _, e in got.values()), got
    got = {a: (ms, round(phase)) for a, (_, (ms, phase), _) in got.items()}
    assert all(abs(phase) < 30 for _, phase in got.values()) and got["180"][0] > got["0"][0] + 300, got
    return got


@on_grid
def test_factory_quirk_without_the_arm_the_grid_takes_over_out_of_phase(k):
    """docs/31 Q148"""
    ms, phase = _returns(k, angle=180, hears=False)
    assert ms < 700 and abs(phase) > 150, (ms, phase)
    return ms, round(phase)


@on_grid
def test_grid_limits(k):
    """The wide input range, 90 to 280 V: just inside it stays for 2 s, just outside it leaves after about 0.2 s, far outside at once. The upper
    frequency limit is 65.00 Hz from DSP 0E on."""
    d, seen = k.dsp, {}

    def leaves(within, **grid):
        """ms until the relays open, or None. Then back to a good grid."""
        for name, v in grid.items():
            setattr(d, name, v)
        t = k.until(lambda: not d.bypass, within, 1)
        d.grid, d.hz = 240, 60
        if t is not None:
            assert k.until(lambda: d.bypass and k.mode == "on grid", 10000, 20) is not None, k.mode
        k.run(500)
        return t

    for volts in 95, 278:
        assert leaves(2000, grid=volts) is None, volts
    assert leaves(2000, hz=64.8) is None
    for name, v in ("grid", 85), ("grid", 286), ("hz", 65.4):
        seen[v] = leaves(1000, **{name: v})
        assert seen[v] and 100 < seen[v] < 350, (name, v, seen[v])
    for volts in 0, 300:
        seen[volts] = leaves(100, grid=volts)
        assert seen[volts] is not None and seen[volts] < 20, (volts, seen[volts])
    return seen


if __name__ == "__main__":
    scenarios.main(__name__)
