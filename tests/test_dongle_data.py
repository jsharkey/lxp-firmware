#!/usr/bin/env python3
"""The parsing and the linked limits of tools/dongle_data.py. No image needed.

    python3 tests/test_dongle_data.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import dongle_data as d  # noqa: E402

LOW, HIGH = tuple(range(8)), tuple(range(8, 16))


def test_register_keys():
    assert d.parse_key(144) == ((144,), None)
    assert d.parse_key("144 b0-3") == ((144,), (0, 1, 2, 3))
    assert d.parse_key("230-233 b8-15") == ((230, 231, 232, 233), HIGH)
    assert d.parse_key("234, 236") == ((234, 236), None)
    assert d.parse_key("404-405+6k x2") == ((404, 410, 405, 411), None)


def test_table_rows():
    """The ways the hand-written tables name a register."""
    def row(reg, file="HR000-x.md", seen=None):
        return d.row_places(reg, file, seen or {})

    assert row("IR 5 low byte") == ("IR", [(5, LOW)])
    assert row("HR 19 high") == ("HR", [(19, HIGH)])
    assert row("HR 178 hi bits 1-7") == ("HR", [(178, HIGH[1:])])
    assert row("HR 246 lo b0") == ("HR", [(246, (0,))])
    assert row("HR 133 high byte (inferred)") == ("HR", [(133, HIGH)])
    assert row("HR 230-231 hi") == ("HR", [(230, HIGH), (231, HIGH)])
    assert row("HR 234, 236") == ("HR", [(234, None), (236, None)])
    assert row("IR 404+6k, 405+6k", seen={"copies": 2}) == ("IR", [(r, None) for r in (404, 410, 405, 411)])
    assert row("other 224-226", seen={225: [set()]}) == ("HR", [(224, None), (226, None)])
    assert row("IR 578 other bits", seen={578: [set(range(2, 16))]}) == ("IR", [(578, (0, 1))])
    assert row("HR 132 (byte order unstated)", seen={132: [set(LOW)]}) == ("HR", [(132, HIGH)])
    assert d.row_names("IR 40/41", "Einv_all", 2) == ["Einv_all L", "Einv_all H"]
    assert d.row_names("IR 146-148", "AFCI_ArcCH2-4", 3) == ["AFCI_ArcCH2", "AFCI_ArcCH3", "AFCI_ArcCH4"]
    assert d.row_names("IR 90-91", "BatStatus5/6_BMS", 2) == ["BatStatus5_BMS", "BatStatus6_BMS"]


def test_linked_limits():
    """The worked example of write-order.md, and two limits from other models."""
    _, models, errors = d.load()
    assert not errors, errors
    soc = models["12000XP"]["limits"]["soc-cutoff"]
    now = {125: 15, 105: 15, 164: 20}
    assert d.window(soc[125], now) == (0, 15)  # so HR 125 = 30 is refused until the other two have risen
    assert d.window(soc[105], now) == (15, 100)
    assert d.window(soc[125], {**now, 105: 50, 164: 40}) == (0, 40)
    assert d.window(soc[105], {**now, 125: 0}) == (10, 100)  # the floor of 10 stays
    assert d.window(models["18kPV"]["limits"]["volt-watt"][181], {182: 2640}) == (2520, 2616)
    assert d.window(models["18kPV"]["limits"]["one-sided"][207], {105: 20}) == (21, 100)


def test_bad_limits_are_caught():
    ok = {"g": {1: {"min": 0, "max": "HR 2 - 5"}, 2: {"min": "HR 1 + 5", "max": 100}}}
    assert not d.check_limits("t", ok)
    for reg, limit in ((2, {"min": "HR 1 + 4", "max": 100}), (2, {"min": 0, "max": 100}), (1, {"min": 0})):
        assert d.check_limits("t", {"g": {**ok["g"], reg: limit}}), limit


def test_ranges():
    e = {"range": {"screen": "0-100", "manual": "0-90", "write": "5-255"}}
    assert d.offer(e) == (5, 90)
    assert d.offer({"range": {"unknown": "0-9"}}) is None  # never offer a range nobody can attribute
    text = d.range_cell("12000XP", {**e, "default": 20})
    assert d.parse_range(text) == {"screen": (0, 100), "manual": (0, 90), "write": (5, 255), "default": 20}, text
    gap = {"range": {"write": "750-1000, 1750-2000"}}
    assert d.offer(gap) == (750, 1000)
    assert d.same_range(d.parse_range("750-1000, 1750-2000"), d.range_facts(gap))
    assert not d.same_range(d.parse_range("750-1000, 1750-2000"), d.range_facts({"range": {"write": "750-2000"}}))


def test_linked_ends():
    _, models, _ = d.load()
    assert d.outer(models["18kPV"]["limits"], 33) == (0, 2299)
    assert d.outer(models["18kPV"]["limits"], 47) == (5001, 6700)
    assert d.follows(models["18kPV"], 33) == [29, 37]


def test_renumbered():
    """GridBOSS IR 555 and up have other numbers on older firmware (GB-IR500_599)."""
    fields, models, _ = d.load()
    gb = models[d.old.GB]
    assert [d.moved_number(gb, "IR", r, 0x16) for r in (579, 599)] == [579, 599]
    assert [d.moved_number(gb, "IR", r, 0x13) for r in (510, 555, 579, 593, 595, 598, 599)] == [510, 556, 580, 594, 596, 599, None]
    assert [d.moved_number(gb, "IR", r, 0x11) for r in (510, 567, 579, 582, 585, 593, 599)] == [None, 132, 144, 147, 152, 160, 166]
    bad = {**gb, "renumbered": [{"version": 0x13, "space": "IR", "at": {"555-593": 555, "595-598": 590}, "not_served": 599}]}
    assert d.check_renumbered("t", bad, fields)


def test_copies_follow_their_own_partner():
    """A field repeated per port follows each port's partner."""
    gb = d.load()[1][d.old.GB]
    assert d.followed(gb, "234, 236, 238, 240") == [235, 237, 239, 241]
    assert d.window(gb["limits"]["ac-couple-volt"][246], {247: 540}) == (400, 520)


def test_signed_range():
    e = {"range": {"screen": "-200..200", "write": "-199..199"}, "default": -20}
    assert d.offer(e) == (-199, 199)
    assert d.range_cell("12000XP", e) == "HMI -200..200; Modbus -199..199 (-20)"
    assert d.parse_range(d.range_cell("12000XP", e)) == d.range_facts(e)
    assert d.check_setting("x", "HR", e) == ["x: the screen offers more than a write accepts"]
    assert not d.check_setting("x", "HR", {**e, "screen_wider": True})


if __name__ == "__main__":
    tests = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for f in tests:
        f()
    print(f"test_dongle_data: {len(tests)} tests OK")
