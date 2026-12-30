#!/usr/bin/env python3
"""The factory 12000XP at a chosen time of day (tools/dsp_link.py: Link.clock, Link.skip), and what its AC First window does with it.

    make test-clock

Needs what `make test-dsp-grid` needs.
"""
import datetime
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
import dsp_link as L                                                                    # noqa: E402
import scenarios                                                                        # noqa: E402
from scenarios import scenario                                                          # noqa: E402

SUITE = "12000XP at a chosen time", os.path.basename(L.DSP_IMAGE)


def window(k, start, end):
    """AC First window 1 (HR 152, 153): hour low, minute high."""
    for reg, t in ((152, start), (153, end)):
        h, m = map(int, t.split(":"))
        assert k.write(reg, h | m << 8)


def until_mode(k, mode, limit=6000):
    """The inverter's time of day, HH:MM:SS, when the DSP gets to this mode."""
    assert k.until(lambda: k.dsp.mode == mode, limit, 10) is not None, (k.clock(), k.dsp.mode)
    return k.clock().strftime("%T")


@scenario()
def test_modbus_shows_the_clock_and_it_runs_on(k):
    k.clock(datetime.datetime(2028, 2, 28, 23, 59, 58))
    year, day, minute = k.read(3, 12, 3)
    assert (year & 255, year >> 8, day & 255, day >> 8, minute & 255) == (28, 2, 28, 23, 59), (year, day, minute)
    k.run(4000)
    assert datetime.datetime(2028, 2, 29) < k.clock() < datetime.datetime(2028, 2, 29, 0, 0, 5), k.clock()


@scenario()
def test_weekday_is_numbered_as_the_firmware_does(k):
    """The firmware works it out at midnight; clock() has to write the same."""
    k.clock(datetime.datetime(2026, 12, 26, 23, 59, 59))                                # a Saturday
    k.run(3000)
    theirs = k.arm.sim.rbytes(L.CLOCK[0] + 6, 1)
    k.clock(k.clock())
    assert k.clock().day == 27 and k.arm.sim.rbytes(L.CLOCK[0] + 6, 1) == theirs == b"\0", theirs


@scenario()
def test_skip_moves_the_clock(k):
    k.clock("22:00")
    then = k.clock()
    k.skip(3 * 3600)
    assert k.clock() == then + datetime.timedelta(hours=3) and k.clock().hour == 1, k.clock()


@scenario()
def test_ac_first_window_ends_and_starts(k):
    """With a good grid all along: on the battery outside the window, on the grid inside. The end counts as outside, the start as inside."""
    k.clock("07:59:00")
    window(k, "6:00", "8:00")
    k.run(1500)
    k.clock("07:59:58")
    k.run(1000)
    assert k.dsp.mode == "on grid", (k.clock(), k.dsp.mode)
    left = until_mode(k, "off grid")
    k.run(500)
    k.clock("05:59:55")
    k.run(4000)
    assert k.dsp.mode == "off grid", (k.clock(), k.dsp.mode)
    back = until_mode(k, "on grid", 15000)
    assert "08:00:00" <= left <= "08:00:03" and "06:00:00" <= back <= "06:00:12", (left, back)
    return left, back


@scenario()
def test_ac_first_window_goes_over_midnight(k):
    k.clock("23:30")
    window(k, "23:00", "1:00")
    k.run(1500)
    k.clock("23:59:58")
    k.run(4000)
    assert k.clock().hour == 0 and k.dsp.mode == "on grid" and k.dsp.bypass, (k.clock(), k.dsp.mode)
    k.clock("00:59:58")
    left = until_mode(k, "off grid")
    assert "01:00:00" <= left <= "01:00:03", left
    return left


if __name__ == "__main__":
    scenarios.main(__name__)
