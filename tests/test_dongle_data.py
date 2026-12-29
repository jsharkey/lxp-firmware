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


def test_topic_files():
    """A number has one file for the inverters, and may have another for the GridBOSS."""
    assert d.file_of("18kPV", "IR", 121) == "generator"
    assert d.file_of(d.old.GB, "IR", 121) == "gridboss-status"
    assert d.file_of(d.old.GB, "HR", 16) == d.file_of("12000XP", "HR", 16)  # the same setting on both
    two = "## Fields\n| reg | field | name | description | metadata source |\n|---|---|---|---|---|\n| IR 1 | a |\n\n" \
          "| reg | field | name | description | metadata source |\n|---|---|---|---|---|\n| HR 2 | b |\n| a | hand-written |\n|---|---|\n| IR 9 | x |"
    parts = d.old.spaces(two.replace("| b |\n|", "| b |\n\n|"))
    assert "IR 1 " in parts["IR"] and "HR 2" not in parts["IR"] and "IR 9" not in parts["IR"]
    assert "HR 2" in parts["HR"] and "IR 1 " not in parts["HR"]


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


def test_behavior():
    """behavior/ describes registers the model has, with proof, and reaches registers.json without its evidence."""
    fields, models, _ = d.load()
    data = models["12000XP"]
    held = {"IR": {28, 29}, "HR": {179}}
    ok = {"changes": "bit 12 goes to 0"}

    def check(space, key, entry):
        return d.check_behavior("t", {"behavior": {"model": "x", "firmware": "App 1", space: {key: entry}}}, held)
    assert not check("HR", 179, {"on_write": [ok], "proof": "emulated", "evidence": "run"})
    assert not check("IR", "28-29", {"read_hazard": {"stale": "after a restart"}, "proof": "static", "evidence": "read"})
    assert check("HR", 180, {"on_write": [ok], "proof": "emulated", "evidence": "run"})  # the model has no such register
    assert check("HR", 179, {"on_write": [ok], "evidence": "run"})  # no proof
    assert check("HR", 179, {"proof": "emulated", "evidence": "run"})  # says nothing
    assert check("IR", 28, {"func10": "stored", "proof": "emulated", "evidence": "run"})  # can't be written
    out = d.json.loads(d.render_json(fields, models))
    entry = next(r for r in out["models"]["12000XP"]["registers"] if r["space"] == "HR" and r["register"] == 179)["behavior"][0]
    assert "warn" in entry["on_write"][0] and "evidence" not in entry
    assert set(out["protocol"]["serial_check"]["answers"]) == set(d.MODELS)


def test_batteries():
    assert not d.check_batteries(d.BATTERIES)
    assert d.check_batteries([e for e in d.BATTERIES if 2 not in e["codes"]])  # a code is missing
    assert d.check_batteries(d.BATTERIES + d.BATTERIES[:1])  # one is there twice


def test_protocol():
    assert not d.check_protocol(d.PROTOCOL)
    assert d.check_protocol({"q": {"question": "?", "answers": {"12000XP": {"open": "why"}}}})  # the other models are missing


def test_newer_registers():
    """Registers of newer firmware stay out of the model's own map, and each needs a change in versions/."""
    fields, models, _ = d.load()
    data = models["18kPV"]
    first = next(iter(data["newer"]["HR"]))
    assert not d.check_newer("t", data, fields)
    wrong = {**data, "newer": {**data["newer"], "HR": {**data["newer"]["HR"], first: {**data["newer"]["HR"][first], "since": 0x0B}}}}
    assert any("versions/ has no change" in e for e in d.check_newer("t", wrong, fields))
    taken = {**data, "newer": {**data["newer"], "HR": {**data["newer"]["HR"], 105: data["newer"]["HR"][first]}}}
    assert any("already used by the model map" in e for e in d.check_newer("t", taken, fields))
    out = d.json.loads(d.render_json(fields, models))["models"]["18kPV"]
    assert any(r["register"] == 500 for r in out["newer"]["registers"]) and not any(r["register"] == 500 for r in out["registers"])


def test_entities_of_newer_registers():
    """lxp-esphome has to hide a register, and refuse to write it, on firmware that doesn't have it."""
    guard = "id(hr009_internal).state >= (0x2A << 8)"
    ok = {"lambda": f"return {guard} ? x : NAN;", "write_lambda": f"if ({guard}) return {{}};"}
    assert not d.check_since(ok, 0x2A, {})
    assert not d.check_since({"lambda": "id(hr009_internal).state >= (${since} << 8)"}, 0x1F, {"since": 0x1F})
    assert not d.check_since(ok, 0x26, {})  # served earlier, but without an effect
    assert len(d.check_since(ok, 0x2B, {})) == 2
    assert d.check_since({"write_lambda": ok["write_lambda"]}, 0x2A, {}) == ["shown on any firmware, but the data has it from 0x2A"]


def test_ranges():
    e = {"range": {"screen": "0-100", "manual": "0-90", "write": "5-255"}}
    assert d.offer(e) == (5, 90)
    assert d.offer({"range": {"unknown": "0-9"}}) is None  # never offer a range nobody can attribute
    assert d.range_cell("12000XP", {**e, "default": 20}) == "HMI 0-100; manual 0-90; Modbus 5-255 (20)"
    cited = {"range": {"write": "0-100", "site": "10-90", "app": "0-80"}}  # the site's and app's ranges are shown, never offered
    assert d.offer(cited) == (0, 100)
    assert d.range_cell("12000XP", cited) == "Modbus 0-100; Monitor Center 10-90; EG4 Connect 0-80"
    gap = {"range": {"write": "750-1000, 1750-2000"}}
    assert d.offer(gap) == (750, 1000)


def test_linked_ends():
    _, models, _ = d.load()
    assert d.outer(models["18kPV"]["limits"], 33) == (0, 2299)
    assert d.outer(models["18kPV"]["limits"], 47) == (5001, 6700)
    assert d.follows(models["18kPV"], 33) == [29, 37]


def test_renumbered():
    """GridBOSS IR 555 and up have other numbers on older firmware (topics/gridboss-status.md)."""
    fields, models, _ = d.load()
    gb = models[d.old.GB]
    assert [d.moved_number(gb, "IR", r, 0x16) for r in (579, 599)] == [579, 599]
    assert [d.moved_number(gb, "IR", r, 0x13) for r in (510, 555, 579, 593, 595, 598, 599)] == [510, 556, 580, 594, 596, 599, None]
    assert [d.moved_number(gb, "IR", r, 0x11) for r in (510, 567, 579, 582, 585, 593, 599)] == [None, 132, 144, 147, 152, 160, 166]
    assert [d.moved_number(gb, "IR", r, 0x14) for r in (510, 555, 579, 599)] == [510, 555, 579, 599]
    bad = {**gb, "renumbered": [{"version": 0x13, "space": "IR", "at": {"555-593": 555, "595-598": 590}, "not_served": 599}]}
    assert d.check_renumbered("t", bad, fields)


def test_change_keys():
    assert d.change_regs("IR 151") == ("IR", {151})
    assert d.change_regs("HR 9, 220-222") == ("HR", {9, 220, 221, 222})
    assert d.change_regs("IR 122 b0-4, b14-15, 123") == ("IR", {122, 123})
    assert d.change_regs("IR 5000+30k x2") == ("IR", {5000, 5030})


def test_versions():
    """Every register a model uses is accounted for, and what matters most is there."""
    models = d.load()[1]
    v = models["18kPV"]["versions"]
    moved = [c for c in v["changes"] if c["kind"] == "moved" and d.change_regs(c["reg"]) == ("IR", {67})]
    assert [c["at"] for c in moved] == [0x26]
    assert {c["at"] for c in v["changes"] if c["kind"] == "scale" and d.change_regs(c["reg"])[1] & {115, 134}} == {0x25}
    assert d.last_old(v, 0x26) is None
    assert d.last_old(v, 0x25) == 0x23


def test_heatmap():
    """A square per version: absent before it is added and after it is removed, and the hottest change where there are two."""
    c = lambda kind, client=True, reg="IR 5": {"reg": reg, "kind": kind, "client": client}  # noqa: E731
    line = lambda at, cpu="arm": "".join({d.NOTHING: "-", **{x: k[0] for k, x in d.HEAT.items()}}[x] for x in d.heat_line([1, 2, 3, 4], at, cpu))  # noqa: E731
    assert line({2: [c("added")], 4: [c("scale"), c("range")]}) == "-nsb"
    assert line({2: [c("removed")], 4: [c("added")]}) == "sb-n"
    assert line({2: [c("removed")], 3: [c("meaning")]}) == "sbbs"  # it came back as something else
    assert line({2: [c("added", reg="IR 5 b1")], 3: [c("range")], 4: [c("meaning", False)]}) == "sncm"
    assert line({2: [c("added")]}, "dsp") == "snss"
    v = {"images": {"arm": [{"version": 1}, {"version": 1}, {"version": 2}], "dsp": []},
         "changes": [{**c("scale"), "at": 2}, {**c("range", reg="IR 1-99"), "at": 2, "aside": "x"}, {**c("range"), "at": {"dsp": 3}}]}
    versions, rows = d.heat_rows(v, "arm")
    assert versions == [1, 2] and list(rows) == [("IR", 5)] and len(rows["IR", 5][2]) == 1


def test_bad_versions_are_caught():
    ok = {"reg": "IR 5", "at": 2, "kind": "scale", "before": "a", "now": "b", "client": True, "proof": "static", "evidence": "x"}
    v = {"images": {"arm": [{"version": 1, "name": "a"}, {"version": 2, "name": "b"}], "dsp": []}, "changes": [ok], "same": [{"reg": "IR 6"}], "open": []}
    check = lambda v, held: d.check_versions("t", {"versions": v}, held)  # noqa: E731
    assert not check(v, {"IR": {5, 6}})
    assert "neither changed" in check(v, {"IR": {5, 6, 7}})[0]
    assert "no arm image" in check({**v, "changes": [{**ok, "at": 3}]}, {})[0]
    assert "bad kind" in check({**v, "changes": [{**ok, "kind": "other"}]}, {})[0]
    assert "missing keys" in check({**v, "changes": [{"reg": "IR 5", "at": 2}]}, {})[0]


def test_answered_notes_are_caught():
    assert d.reg_items("HR 21 b1, b4-5, 110 b7, 133") == {(21, 1), (21, 4), (21, 5), (110, 7), (133, None)}
    same = [{"reg": "HR 21 b1, b4", "how": "Reach the DSP and are never tested by it."}]
    check = lambda key, note: d.check_answered("t", {"HR": {key: {"field": "X", "note": note}}, "versions": {"same": same}})  # noqa: E731
    assert len(check("21 b4", "Reaches the DSP. Its effect isn't traced.")) == 1
    assert check("21 b2", "Reaches the DSP. Its effect isn't traced.") == []
    assert check("21 b4", "Reaches the DSP, which never tests it.") == []


def test_copies_follow_their_own_partner():
    """A field repeated per port follows each port's partner."""
    gb = d.load()[1][d.old.GB]
    assert d.followed(gb, "234, 236, 238, 240") == [235, 237, 239, 241]
    assert d.window(gb["limits"]["ac-couple-volt"][246], {247: 540}) == (400, 520)


def test_signed_range():
    e = {"range": {"screen": "-200..200", "write": "-199..199"}, "default": -20}
    assert d.offer(e) == (-199, 199)
    assert d.range_cell("12000XP", e) == "HMI -200..200; Modbus -199..199 (-20)"
    assert d.check_setting("x", "HR", e) == ["x: the screen offers more than a write accepts"]
    assert not d.check_setting("x", "HR", {**e, "screen_wider": True})


if __name__ == "__main__":
    tests = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for f in tests:
        f()
    print(f"test_dongle_data: {len(tests)} tests OK")
