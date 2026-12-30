"""Imported first by the tests of the older harness, which are switched off: they call single routines or read RAM at addresses found with Ghidra.

New tests run whole firmware images and look from outside: tests/test_regressions_factory_only.py, tests/test_benches_factory_only.py, docs/87.
LXP_OLD_TESTS=1 runs the old ones anyway, with make too.
"""
import os
import sys

if os.environ.get("LXP_OLD_TESTS") != "1":
    sys.exit("switched off: a test of the older harness. Run `make test-regressions` instead (AGENTS.md); LXP_OLD_TESTS=1 runs this one anyway")
