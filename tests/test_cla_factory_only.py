#!/usr/bin/env python3
"""The DSP's second core, the CLA, runs on Unicorn (tools/dsp_cla.h). Here every one of its tasks also runs on the interpreter that came before it,
and must leave the same registers and memory: from reset to on grid, through an outage with a load, and back.

    make test-cla

LXP_CLA=check does the same for any other script or test, if a result there looks wrong. cla_check.py does it with random programs.
Needs the proprietary images and Unicorn from tools/dsp_unicorn/install.sh.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, "..", "tools")
sys.path[:0] = [HERE, TOOLS]
import bench                                                                            # noqa: E402
import scenarios                                                                        # noqa: E402
from arm_sim_runner import Skip                                                         # noqa: E402

SUITE = "the CLA on Unicorn and on the interpreter", "factory 18kPV and XR 60 App and DSP"


def both(model, **versions):
    b = bench.Bench(model=model, batteries=0, **versions)
    why = scenarios.missing(b)
    if why:
        raise Skip(why)
    os.environ["LXP_CLA"] = "check"             # a difference stops the DSP, with an error
    k = bench.MODELS[model][0].on_grid(**b.images)
    k.run(300)
    k.dsp.grid = 0
    k.run(1500)
    assert k.mode == "off grid", k.mode
    k.dsp.load, k.dsp.grid = 3000, 240
    k.run(1000)
    assert k.dsp.cla_checked == k.dsp.cla_runs > 400000, (k.dsp.cla_checked, k.dsp.cla_runs)
    return "%d tasks" % k.dsp.cla_checked


def test_18kpv():
    return both("18kpv")


def test_18kpv_newest():
    return both("18kpv", arm="2A", dsp="2B")


def test_xr60():
    return both("xr60")


def test_xr60_newest():
    return both("xr60", arm="08", dsp="0B")


def test_random_programs():
    r = subprocess.run([sys.executable, os.path.join(TOOLS, "dsp_unicorn", "cla_check.py"), "20000"], capture_output=True, text=True)
    assert not r.returncode, r.stderr[-2000:]
    return r.stdout.strip()


if __name__ == "__main__":
    scenarios.main(__name__)
