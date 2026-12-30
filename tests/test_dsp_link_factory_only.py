#!/usr/bin/env python3
"""The factory 12000XP ARM (ceaa-07xx) and DSP (CEAA-xx09), both booted from reset and joined USART2 <-> SCI-B (tools/dsp_link.py).

    make test-dsp-link

Needs both proprietary images and Unicorn with the C28x core (tools/dsp_unicorn/README.md); skips without them. About a minute.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip                                                         # noqa: E402
import dsp_link as L                                                                    # noqa: E402
import scenarios                                                                        # noqa: E402

SUITE = "ARM + DSP link", os.path.basename(L.DSP_IMAGE)
_linked = []


def linked():
    """One linked pair for all tests: booting it is the slow part."""
    why = L.available()
    if why:
        raise Skip(why)
    if not _linked:
        k = L.Link(power=False)
        k.run(1500)
        _linked.append(k)
    return _linked[0]


def test_dsp_boots_and_sends_telemetry():
    """The DSP alone, with nothing on its serial input."""
    if L.available():
        raise Skip(L.available())
    d = L.Dsp(power=False)
    d.run(2500)
    f = L.frames([b for _, b in d.tx], L.DSP_SOF)
    assert d.ticks > 2000, d.ticks
    blocks = {x[0x14] for x in f}
    n = 16 if L.DSP_IMAGE == L.KNOWN_DSP else len(blocks)                                # versions 7 and 8 send 15
    assert len(f) >= n >= 15 and blocks == set(range(n)), [x[0x14] for x in f]


def known_build():
    if L.DSP_IMAGE != L.KNOWN_DSP:
        raise Skip("looks into the memory of " + os.path.basename(L.KNOWN_DSP))


def test_arm_settings_frames_reach_the_dsp():
    known_build()
    k = linked()
    f = L.frames(k.sent, L.ARM_SOF)
    assert len(f) >= 8, len(f)
    got = bytes(x & 0xFF for x in k.dsp.r(L.DSP_RXBUF, 4))
    assert got == L.ARM_SOF, got.hex()


def test_dsp_version_reaches_modbus():
    """HR 10 low byte is the DSP's version. The control has the DSP -> ARM wire cut."""
    k = linked()
    got = k.read(3, 10)[0] & 0xFF
    assert got == 0x09 if L.DSP_IMAGE == L.KNOWN_DSP else got, got
    cut = L.Link(to_arm=False, power=False)
    cut.run(400)
    assert cut.read(3, 10)[0] & 0xFF == 0


def test_setting_reaches_a_dsp_variable():
    """HR 101 (charge current, A) arrives in block 6 and is stored in 0.1 A."""
    known_build()
    got, moved = L.followers(linked(), 101, (71, 37))
    assert got.get(0xAE2A) == [710, 370], got
    assert moved.get((6, 0x18)) == [710 & 0xFF, 370 & 0xFF], moved


def test_console_answers_on_the_text_port():
    """SCI-A sends nothing by itself, then answers Q1 with a line of readings. docs/wiring/DSP-SCI-A-open.md"""
    k = linked()
    d, version = k.dsp, k.read(3, 10)[0] & 0xFF
    assert d.text_tx_n == 0, d.text_tx_n
    a = d.console("Q1")
    assert a.startswith("(%d " % version) and len(a.split()) == (34 if version >= 9 else 32), a
    assert d.console("Q0") == "", "an answer to a command that doesn't exist"


if __name__ == "__main__":
    scenarios.main(__name__)
