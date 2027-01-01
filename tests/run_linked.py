#!/usr/bin/env python3
"""Every test of the linked 12000XP, 18kPV, 6000XP, XR 60 and GridBOSS emulators, from one queue (scenarios.py).

    make test-linked
    python3 tests/run_linked.py rsd unplugged           # only tests with one of these words in "file.test"
"""
import importlib

import scenarios

FILES = "dsp_link", "dsp_grid", "dsp_capture", "clock", "bms_link", "bms_packs", "parallel", "shared_battery", "benches", "18kpv_link", "6000xp_link", "6000xp_pv", "6000xp_power", "xr60_link", "gridboss_link", "regressions", "idle_skip", "cla"

if __name__ == "__main__":
    modules = ["test_%s_factory_only" % f for f in FILES]
    for m in modules:
        importlib.import_module(m)
    scenarios.main(*modules)
