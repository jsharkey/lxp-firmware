#!/usr/bin/env python3
"""The factory 12000XP pair against a real 12000XP: Modbus answers of a unit in the field, from two captures of its dongle's traffic.

    make test-dsp-capture

The simulated unit gets the real one's settings (HR 12-79) and, for several of its polls, the grid voltage, frequency, battery and bus
voltage it reported; then the other registers must come out as the real unit's.  Differences we accept, so not compared: no BMS here
(IR 5, 80-107), no load or battery current (powers, energy), and the firmware is not the same version (the unit's is older).

Needs the private captures (LXP_CAPTURES, default ../lxp-factory/dongle-packet-dumps), both images and Unicorn with the C28x core
(tools/dsp_unicorn/README.md); skips without them.  Never print whole captures: HR 2-6 are the unit's serial number.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
from arm_sim_runner import Skip                                                         # noqa: E402
import dsp_link as L                                                                    # noqa: E402
import lxp_pcap                                                                         # noqa: E402
import scenarios                                                                        # noqa: E402

SUITE = "12000XP pair against a field unit's captures", os.path.basename(L.DSP_IMAGE)
DIR = os.environ.get("LXP_CAPTURES") or os.path.join(HERE, "..", "..", "lxp-factory", "dongle-packet-dumps")
# What we feed in comes back out of these: it checks the whole path volts -> ADC -> DSP -> frame -> ARM -> Modbus, but not our ADC scale.
FED = {12: ("grid V", 5), 15: ("grid Hz", 2), 38: ("bus V", 5)}
# These the pair works out itself.  Register: (what, how far off it may be).  The unit's own grid and output Hz differ by up to 0.22 in
# a poll, sampled at different moments, and its output V by 2.
OWN = {0: ("state", 0), 20: ("output V", 20), 21: ("run trace", 0), 23: ("output Hz", 25), 39: ("bus 2 V", 10), 90: ("DSP state word", 0),
       91: ("DSP state word", 0), 92: ("DSP state word", 0), 93: ("DSP state word", 0), 113: ("parallel role", 0), 120: ("half bus V", 20),
       127: ("output L1 V", 15), 128: ("output L2 V", 15), 193: ("grid L1 V", 12), 194: ("grid L2 V", 12)}
_polls = []


def capture():
    """[(function, first register, words)] of both captures, in order."""
    if not _polls:
        for name in ("12000xp-init.pcap", "12000xp-normal.pcap"):
            path = os.path.join(DIR, name)
            if not os.path.exists(path):
                raise Skip("no capture " + name)
            for f in lxp_pcap.lxp_frames(lxp_pcap.tcp_segments(path, "192.168.12.76", 4346)):
                d = lxp_pcap.device_frame(f)
                if d and d["crc_ok"]:
                    _polls.append((d["func"], d["reg"], lxp_pcap.regs_le(d["payload"])))
    return _polls


def snapshots():
    """IR 0-253 of each poll, as {register: value}."""
    out, low = [], None
    for func, reg, words in capture():
        if func == 4 and reg == 0:
            low = words
        elif func == 4 and reg == 127 and low:
            out.append(dict(enumerate(low + words)))
            low = None
    return out


def feed(dsp, s):
    dsp.grid, dsp.hz, dsp.battery, dsp.bus = s[12] / 10, s[15] / 100, s[4] / 10, s[38] / 10


def field_unit():
    """Boot with the real unit's settings and first poll, until it is on grid."""
    k = L.Link()
    for pin in ("PC13", "PD8"):
        k.arm.sim.set_input(pin, 1)
    feed(k.dsp, snapshots()[0])
    k.run(300)
    settings = next(w for f, r, w in capture() if f == 3 and r == 0)
    for reg in [0, *range(12, 80)]:
        if reg not in (15, 16, 75) and k.read(3, reg)[0] != settings[reg]:              # Modbus address, language; 75 won't take the unit's 0
            assert k.write(reg, settings[reg]), "HR %d was refused" % reg
    assert k.until(lambda: k.mode == "on grid", 14000, 20) is not None, k.mode
    k.run(1000)
    return k


def test_answers_match_the_field_unit():
    if L.available():
        raise Skip(L.available())
    s = snapshots()
    assert len(s) >= 20, len(s)
    # the extremes of what it saw, and the first and last poll
    pick = {0, len(s) - 1} | {f(range(len(s)), key=lambda i: s[i][r]) for r in FED for f in (min, max)}

    def poll(i):
        def run(k):
            feed(k.dsp, s[i])
            k.run(2500)                                 # the DSP's telemetry comes round every 800 ms, its averages take some more
            got = dict(enumerate(k.read(4, 0, 127) + k.read(4, 127, 127)))
            return ["%s (IR %d): unit %d, emulator %d" % (what, r, s[i][r], got[r]) for r, (what, tol) in {**FED, **OWN}.items()
                    if abs(got[r] - s[i][r]) > tol]
        return run
    bad = {}
    for name, (_, wrong, err) in L.forked(L.prebooted(field_unit), {"poll %d" % i: poll(i) for i in sorted(pick)}).items():
        if err or wrong:
            bad[name] = err or wrong
    print("    %d polls, %d registers each" % (len(pick), len(FED) + len(OWN)))
    assert not bad, bad


if __name__ == "__main__":
    scenarios.main(__name__)
