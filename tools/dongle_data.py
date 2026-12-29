#!/usr/bin/env python3
"""Build the dongle register tables from data.

Reads docs/wiring/ARM-UART5-dongle/data/: fields.yaml (what each field means), models/*.yaml (which
register holds it on each model, with that model's unit, scale, rating, range and linked limits),
versions/*.yaml (what differs on other firmware of a model),
behavior/*.yaml (how a register reacts to being read and written), protocol.yaml (how a model answers requests),
    batteries.yaml (what each battery brand code decodes) and
files.yaml (which topic file explains which registers). See data/README.md. It writes

  * the field and model tables inside each topic file, in place. The text around them is written by hand;
  * generated/: by-register.md, by-firmware.md, HEATMAP.md, newer-registers.md, by-field.md, fault-codes.md, settings.md, behavior.md,
    protocol.md and registers.json (for lxp-esphome).

    python3 tools/dongle_data.py                       # regenerate
    python3 tools/dongle_data.py --check               # check the data, the output, and the limits and fault bits in the docs
    python3 tools/dongle_data.py --esphome ../lxp-esphome   # compare an lxp-esphome checkout

Run tools/dongle_fields.py afterwards ("make dongle-docs" runs both). Needs PyYAML (pip install pyyaml).
"""
import functools
import glob
import json
import os
import re
import sys

try:
    import yaml
except ImportError:
    sys.exit("tools/dongle_data.py needs PyYAML: pip install pyyaml")

import dongle_fields as old

DATA = os.path.join(old.DIR, "data")
GEN = os.path.join(old.DIR, "generated")
MODELS = old.MODELS + [old.GB]
# Selects that lxp-esphome fits to the inverter's firmware (its common/select_list.h), so their options differ from the
# data on purpose: the ones it adds, by their value there, and the numbers it leaves out.
FITTED = {
    # New England is 7 on a US unit from App 0x27. 26-31 load limits for a 60 Hz grid (topics/grid.md).
    ("18kPV", "GridRegulation"): ({26: "New England"}, range(26, 32)),
    # from DSP 0x1F, with HR 110 bits 12-13
    ("18kPV", "FunctionEn1_CTSampleRatio"): ({3: "4000:1", 4: "6000:1"}, ()),
    # from App 0x20; the inverter's own screen offers only 0 and 1
    ("18kPV", "ACChargeWaitForStart"): ({2: "in the time windows, once at the start threshold"}, ()),
    # from App 0x16 the screen's 0 is 4 over the dongle; the select's lambda shows an older inverter's 0
    ("18kPV", "SetSystemType"): ({4: "2 x 208 master"}, (0,)),
}
FILES = {"12000XP": "12000xp", "18kPV": "18kpv", "6000XP": "6000xp", "XR 60": "xr60", "GridBOSS": "gridboss"}
# versions/: what changed at a firmware version, and how that was shown
KINDS = {"meaning": "another quantity", "moved": "moved", "added": "new", "removed": "gone", "scale": "unit or scale", "condition": "when it applies",
         "range": "accepted values", "default": "default", "side effect": "side effect", "source": "where it comes from", "effect": "what it does"}
PROOFS = {"emulated", "static", "inferred"}
CHANGE_KEYS = {"reg", "at", "kind", "before", "now", "client", "proof", "evidence"}  # and maybe "aside"
# behavior/: what a register does when it is read or written, apart from its value
BEHAVIOR_KEYS = {"proof", "firmware", "evidence", "on_write", "ack_unstored", "refused_when", "func10", "restart", "factory_reset", "read_hazard", "open"}
ON_WRITE_KEYS = {"when", "changes", "warn"}
FUNC10 = {"stored": "as 0x06", "refused": "refused", "ignored": "acknowledged, not stored", "no reply": "no reply"}
AFTER = {"kept": "kept", "default": "back to default", "lost": "lost", "cleared": "0"}
HAZARDS = {"split": "the words of one value can come from two moments", "stale": "keeps an old value", "leftover": "returns what another read or write left behind",
           "changes_state": "reading it changes something", "delayed": "shows a new value late"}
ABSENT = {"not_served": "—", "always_0": "always 0", "not_assessed": "not assessed"}
# ratings of a register that has nothing to rate: no code uses it on that model
NOT_RATED = {"unused": "n/a (unused)", "inherited": "n/a (inherited)",
             # for some bits or one byte; a whole register goes under not_served or not_assessed
             "not_served": "n/a (not served)", "not_assessed": "—"}
RATINGS = ["conflict", "low", "medium", "high", "very high"]
FIELD_KEYS = {"name", "description", "topic", "source", "words", "values", "parts", "was", "aka", "signed", "high_first"}
ENTRY_KEYS = {"field", "unit", "scale", "decimals", "screen_decimals", "more_values", "rating", "override", "provisional", "traced",
              "home", "home_note", "unconfirmed", "note", "range", "default", "values", "needs", "used_with", "since", "older", "byte_order", "when", "flags", "source",
              "screen_wider"}
OLDER_KEYS = {"versions", "unit", "scale", "range", "default"}
# screen: what the inverter's own screen offers; manual: what its manual allows; write: what a Modbus
# write accepts, or one of WRITE_WORDS; parallel: the same once the inverter is set up as parallel; boot: what
# survives a restart; pdf: what the Modbus PDF says; site: what EG4's Monitor Center page takes (a citation: never
# offered, as one page serves every firmware; tools/monitor_center.py fills it in); app: what EG4's phone app takes
# (the same, by tools/eg4_app.py); unknown: our docs give the range but don't say whose
# it is. All in raw register values.
RANGE_KEYS = {"screen", "manual", "write", "parallel", "boot", "pdf", "site", "app", "unknown"}
NOT_OFFERED = ("parallel", "site", "app", "unknown")
WRITE_WORDS = {"none": "read-only", "ignored": "any value; not stored", "command": "write-only command"}
SCREEN = {"12000XP": "HMI", "18kPV": "LCD", "6000XP": "LCD"}
ONE_SIDED = "one-sided"  # the limits group whose references don't check back


class Loader(getattr(yaml, "CSafeLoader", yaml.SafeLoader)):  # the C one is about 10 times faster
    """SafeLoader that refuses a key given twice, which plain YAML silently overwrites."""


def _mapping(loader, node, deep=False):
    keys = [k.value for k, _ in node.value if k.tag != "tag:yaml.org,2002:merge"]
    twice = {k for k in keys if keys.count(k) > 1}
    if twice:
        raise yaml.constructor.ConstructorError(None, None, f"given twice: {', '.join(sorted(twice))}",
                                                node.start_mark)
    loader.flatten_mapping(node)
    return yaml.SafeLoader.construct_mapping(loader, node, deep)


Loader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
                       lambda loader, node: _mapping(loader, node, deep=True))


def read_yaml(*path):
    with open(os.path.join(DATA, *path), encoding="utf-8") as h:
        return yaml.load(h, Loader)


def parse_bits(text):
    """(0, 1, 2, 3) from "b0-3"; also "b8", "8-15", 8 or "b2-9, 12"."""
    return tuple(sorted(old.expand(str(text).lstrip("b"))))


@functools.lru_cache(maxsize=None)  # the reports ask for the same few thousand keys over and over
def parse_key(key):
    """(registers, bits or None) of a models/ key: 144, "144 b0-3", "230-233 b0-7" (one copy of the
    field in each), "234, 236" or "400+6k x100" (a copy every 6 registers, 100 times)."""
    m = re.fullmatch(r"(\d[\d, -]*?)(?:\+(\d+)k x(\d+))?(?: b(\d[\d, -]*))?", str(key))
    if not m:
        raise ValueError(f"bad register key: {key}")
    regs = sorted(old.expand(m[1]))
    if m[2]:
        regs = [r + int(m[2]) * k for r in regs for k in range(int(m[3]))]
    return tuple(regs), parse_bits(m[4]) if m[4] else None


def bits_text(bits):
    return f"b{old.ranges(bits)}"


def entries(data, space):
    """[(key, entry)] of one model. A register whose meaning depends on another setting has a list of
    entries, each saying when it applies."""
    return [(k, e) for k, v in (data.get(space) or {}).items() for e in (v if isinstance(v, list) else [v])]


def numbers(data, kind, space):
    """The registers in a model's not_served or always_0."""
    return old.expand(str(data.get(kind, {}).get(space, "")))


def rating_text(e, word=None):
    """The confidence cell the prose tables use. word: "low" or "high", for that half of a pair only."""
    if e.get("override"):
        return f"{e['override']} (user override{', provisional' if e.get('provisional') else ''})"
    r = e["rating"]
    if isinstance(r, dict) and f"{word} word" in r:
        r = r[f"{word} word"]
    if r in list(NOT_RATED):
        return NOT_RATED[r]
    return ", ".join(f"{v} {k}" for k, v in r.items()) if isinstance(r, dict) else r


def is_high(e):
    """Whether every rated attribute is high or very high, after any override. A doubtful default doesn't count:
    the register reads and writes the same without it."""
    r = e.get("override") or e["rating"]
    parts = [v for k, v in r.items() if k != "default"] if isinstance(r, dict) else [r]
    return r not in list(NOT_RATED) and all(RATINGS.index(v) >= RATINGS.index("high") for v in parts)


def span(text):
    """(low, high) from "0-255", "-199..199", "0, 3, 4" or "0-80, 100-180"; a write word as it is."""
    if text in WRITE_WORDS:
        return text
    if ".." in str(text):
        lo, hi = text.split("..")
        return int(lo), int(hi)
    found = [int(x) for x in re.findall(r"\d+", str(text))]
    return found[0], found[-1]


def codes(text):
    """The raw values in a range, its gaps left out."""
    return set(range(span(text)[0], span(text)[1] + 1)) if ".." in text else old.expand(text)


def check_setting(where, space, e, newer=False):
    """Errors in an entry's option codes, and in the keys only a setting has. newer: an entry of newer/, whose since stands alone."""
    errors = []
    if not all(isinstance(v, str) for v in {**e.get("values", {}), **e.get("more_values", {})}.values()):
        errors.append(f"{where}: a value isn't text (quote on, off, yes and no)")
    if space != "HR":
        return errors + [f"{where}: {k} is for holding registers" for k in ("range", "default", "needs", "used_with") if k in e]
    for what, part in (("", e), ("older: ", e.get("older") or {})):
        r = part.get("range", {})
        if set(r) - RANGE_KEYS or not all(re.fullmatch(r"\d+-\d+(, \d+(-\d+)?)*|\d+(, \d+)+|-?\d+\.\.-?\d+", str(v)) or k == "write" and v in WRITE_WORDS
                                          for k, v in r.items()):
            errors.append(f"{where}: {what}bad range")
        elif "screen" in r and "write" in r and r["write"] not in WRITE_WORDS:
            wider = not codes(r["screen"]) <= codes(r["write"])
            if wider and not e.get("screen_wider"):
                errors.append(f"{where}: {what}the screen offers more than a write accepts")
            elif e.get("screen_wider") and not wider:
                errors.append(f"{where}: {what}screen_wider, but the screen offers no more than a write accepts")
    if ("older" in e and "since" not in e) or ("since" in e and "older" not in e and not newer) or set(e.get("older") or {}) - OLDER_KEYS:
        errors.append(f"{where}: since and older go together, with older's keys from {', '.join(sorted(OLDER_KEYS))}")
    if "older" in e and any(int(v, 16) >= e["since"] for v in re.findall(r"0x\w+", str(e["older"]["versions"]))):
        errors.append(f"{where}: an older version isn't older than since")
    return errors


def check_flags(where, e):
    """Errors in the names of a word's single bits: {bit: [name, rating]}, or {bit: unused}."""
    return [f"{where}: flag {n}: needs [name, rating] or unused" for n, v in e.get("flags", {}).items()
            if v != "unused" and not (isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and v[1] in RATINGS)]


def offer(e):
    """(low, high) a control should offer: the strictest range, and the first band of one with gaps. None if
    none is known."""
    known = [span(v.split(",")[0] if "-" in v else v) for k, v in e.get("range", {}).items() if k not in NOT_OFFERED and v not in WRITE_WORDS]
    return (max(lo for lo, _ in known), min(hi for _, hi in known)) if known else None


def options(f, e):
    """{code: meaning} a control should show on this model. With screen_wider that includes a code that only
    the inverter's own screen can set."""
    values = e.get("values") or {**f.get("values", {}), **e.get("more_values", {})}
    known = [v for k, v in e.get("range", {}).items() if v not in WRITE_WORDS
             and (k == "screen" if e.get("screen_wider") else k not in NOT_OFFERED)]
    return {k: v for k, v in values.items() if all(k in codes(r) for r in known)}


FILES_YAML = read_yaml("files.yaml")
PROTOCOL = read_yaml("protocol.yaml")
BATTERIES = read_yaml("batteries.yaml")


@functools.lru_cache(maxsize=None)
def _scope(regs):
    return old.reg_numbers(regs)


def scope_of(lists):
    """{"IR": registers, "HR": registers} of some of files.yaml's register lists."""
    found = set().union(*map(_scope, lists))
    return {space: {n for s, n in found if s == space} for space in ("IR", "HR")}


def is_gridboss(name):
    """Whether a topic file is about the GridBOSS alone. Its numbers often mean something else on the inverters."""
    return name.startswith("gridboss-")


# the registers the data covers on each model
SCOPES = {m: scope_of([r for f, r in FILES_YAML.items() if m == old.GB or not is_gridboss(f)]) for m in MODELS}
GB_OWNED = scope_of([r for f, r in FILES_YAML.items() if is_gridboss(f)])
SCOPE = {space: set().union(*(s[space] for s in SCOPES.values())) for space in ("IR", "HR")}


def terms(value):
    """[(register or None, number)] of a limit: 90, "HR 67 - 1" or a list of them."""
    out = []
    for x in value if isinstance(value, list) else [value]:
        m = re.fullmatch(r"HR (\d+)(?: ([+-]) (\d+))?|(\d+)", str(x))
        if not m:
            raise ValueError(f"bad limit: {x}")
        out.append((None, int(m[4])) if m[4] else (int(m[1]), int((m[2] or "") + (m[3] or "0"))))
    return out


def window(limit, values):
    """(lowest, highest) a write accepts, with the other registers at values ({register: raw value})."""
    lo, hi = ([(values[r] if r is not None else 0) + n for r, n in terms(limit[k])] for k in ("min", "max"))
    return max(lo), min(hi)


def check_limits(name, limits):
    """Errors in one model's linked limits."""
    errors, seen = [], {}
    for group, members in limits.items():
        for reg, limit in members.items():
            where = f"{name}: limits: {group}: HR {reg}"
            if reg in seen:
                errors.append(f"{where}: already in {seen[reg]}")
            seen[reg] = group
            if set(limit) != {"min", "max"}:
                errors.append(f"{where}: needs min and max")
                continue
            refs = [(k, r, n) for k in ("min", "max") for r, n in terms(limit[k]) if r is not None]
            if not refs:
                errors.append(f"{where}: follows no other register, so it's a plain range")
            for k, r, n in refs if group != ONE_SIDED else []:
                back = {"min": "max", "max": "min"}[k]
                if r not in members or (reg, -n) not in terms(members[r].get(back, [])):
                    errors.append(f"{where}: its {k} follows HR {r}, but HR {r}'s {back} doesn't follow it back")
            fixed = [max([n for r, n in terms(limit["min"]) if r is None] or [0]),
                     min([n for r, n in terms(limit["max"]) if r is None] or [65535])]
            if fixed[0] > fixed[1]:
                errors.append(f"{where}: min is above max")
    return errors


def outer(limits, reg):
    """(lowest, highest) a write can ever accept, following linked limits to their ends. None if it follows
    a register without limits."""
    every = {r: limit for members in limits.values() for r, limit in members.items()}

    def end(r, k):
        found = [n if to is None else end(to, k) + n for to, n in terms(every[r][k])]
        return max(found) if k == "min" else min(found)

    try:
        return end(reg, "min"), end(reg, "max")
    except (KeyError, RecursionError):
        return None


def follows(data, reg):
    """The registers that the linked limits of reg follow."""
    found = [members[reg] for members in (data.get("limits") or {}).values() if reg in members]
    return sorted({r for limit in found for k in ("min", "max") for r, _ in terms(limit[k]) if r is not None})


def followed(data, key):
    """The same for a key of models/, every copy of the field included."""
    regs, bits = parse_key(key)
    return () if bits else sorted({to for reg in regs for to in follows(data, reg)})


def moved_number(data, space, reg, version):
    """Where a register is on a firmware whose HR 9 high byte is version: its number there, or None."""
    for move in (m for m in data.get("renumbered", []) if m["version"] == version and m["space"] == space):
        if reg in old.expand(str(move["not_served"])):
            return None
        for run, first in move["at"].items():
            if reg in old.expand(run):
                return first + reg - min(old.expand(run))
    return reg


def check_renumbered(name, data, fields):
    """Errors in a model's list of registers that have another number on other firmware."""
    errors = []
    for move in data.get("renumbered", []):
        where = f"{name}: renumbered: 0x{move.get('version', 0):02X}"
        if set(move) - {"version", "space", "at", "not_served", "note"} or not {"version", "space", "at", "not_served"} <= set(move):
            errors.append(f"{where}: needs version, space, at and not_served, and maybe a note")
            continue
        runs = [old.expand(r) for r in [*move["at"], str(move["not_served"])]]
        if sum(map(len, runs)) != len(set().union(*runs)):
            errors.append(f"{where}: a register is listed twice")
        held = {r + i for key, e in entries(data, move["space"]) for r in parse_key(key)[0]
                for i in range(fields.get(e.get("field"), {}).get("words", 1))}
        there = [n for r in held for n in [moved_number(data, move["space"], r, move["version"])] if n is not None]
        if any(not old.expand(r) & held for r in move["at"]):
            errors.append(f"{where}: moves registers this model doesn't use")
        if len(there) != len(set(there)):
            errors.append(f"{where}: two registers land on one number")
    return errors


def change_regs(text):
    """(space, registers) of "IR 151", "HR 9, 220-223", "IR 77 b4, b6" or "IR 5000+30k x4"."""
    space, rest = text.split(" ", 1)
    if "+" in rest:
        return space, set(parse_key(rest)[0])
    regs = set()
    for part in re.sub(r"\bb\d+(-\d+)?", "", rest).split(","):
        ends = [int(x) for x in part.strip().split("-") if x]
        regs |= set(range(ends[0], ends[-1] + 1)) if ends else set()
    return space, regs


def at_text(at):
    """the firmware a change starts at, as a client sees it"""
    return f"DSP 0x{at['dsp']:02X}" if isinstance(at, dict) else f"0x{at:02X}"


def reg_items(text):
    """Each "register" or "register bit" of a versions entry: "HR 21 b1, b4-5, 110 b7" gives 21 b1, 21 b4, 21 b5 and 110 b7."""
    out, reg = set(), None
    if "+" in text:
        return out
    for part in text.split(" ", 1)[1].split(","):
        m = re.fullmatch(r"(?:(\d+)(?:-(\d+))?)?\s*(?:b(\d+)(?:-(\d+))?)?", part.strip())
        if not m:
            continue
        if m[1]:
            reg = range(int(m[1]), int(m[2] or m[1]) + 1)
        bits = range(int(m[3]), int(m[4] or m[3]) + 1) if m[3] else [None]
        out |= {(r, b) for r in reg or () for b in bits}
    return out


def check_answered(name, data):
    """Errors for a note that calls a setting's effect untraced when versions/ says that the DSP never uses it."""
    never = set()
    for e in data["versions"]["same"]:
        if e["reg"].startswith("HR ") and re.search(r"DSP.{0,60}never (tests|uses)|never (tested|used) by it", e.get("how") or ""):
            never |= reg_items(e["reg"])
    errors = []
    for key, e in entries(data, "HR"):
        note = e.get("note") or ""
        if re.search(r"DSP.*(effect|use|does)\b.*(n't|not) traced", note) and "DSP never" not in note:
            if reg_items(f"HR {key}") & never:
                errors.append(f"{name}: HR {key}: the note says its use isn't traced, but versions/ says that the DSP never uses it")
    return errors


def check_versions(name, data, held):
    """Errors in what versions/ says about one model. held: {space: registers in use}."""
    v, errors, seen = data["versions"], [], {"IR": set(), "HR": set()}
    known = {cpu: {i["version"] for i in v["images"][cpu]} for cpu in v["images"]}
    for c in v["changes"]:
        where = f"{name}: {c.get('reg')} at {c.get('at')}"
        if set(c) - CHANGE_KEYS - {"aside"} or CHANGE_KEYS - set(c):
            errors.append(f"{where}: wrong or missing keys")
            continue
        cpu, first = ("dsp", c["at"]["dsp"]) if isinstance(c["at"], dict) else ("arm", c["at"])
        if first not in known.get(cpu, ()):
            errors.append(f"{where}: no {cpu} image of that version is listed")
        if c["kind"] not in KINDS or c["proof"] not in PROOFS or not isinstance(c["client"], bool):
            errors.append(f"{where}: bad kind, proof or client")
        space, regs = change_regs(c["reg"])
        seen[space] |= regs
    for part in ("same", "open"):
        for e in v[part]:
            space, regs = change_regs(e["reg"])
            seen[space] |= regs
    for space, regs in held.items():
        if regs - seen[space]:
            errors.append(f"{name}: {space} {old.ranges(regs - seen[space])}: neither changed, same nor open")
    return errors


def check_behavior(name, data, held):
    """Errors in what behavior/ says about one model. held: {space: registers in use, those of newer/ included}."""
    b, errors = data["behavior"], []
    if set(b) - {"model", "firmware", "IR", "HR"} or not b.get("firmware"):
        errors.append(f"{name}: needs model and firmware, then IR and HR")
    for space in SCOPE:
        seen = {}
        for key, e in entries(b, space):
            where = f"{name}: {space} {key}"
            if set(e) - BEHAVIOR_KEYS or not {"proof", "evidence"} <= set(e) or len(e) < 3:
                errors.append(f"{where}: unknown keys, no proof or evidence, or nothing said")
                continue
            if e["proof"] not in PROOFS | {"unit"}:
                errors.append(f"{where}: bad proof")
            if space == "IR" and set(e) & {"on_write", "ack_unstored", "refused_when", "func10", "factory_reset"}:
                errors.append(f"{where}: an input register can't be written")
            if e.get("func10", "stored") not in FUNC10 or e.get("restart", "kept") not in AFTER or e.get("factory_reset", "kept") not in AFTER:
                errors.append(f"{where}: func10, restart and factory_reset take a word from the list in data/README.md")
            for w in e.get("on_write", []):
                if set(w) - ON_WRITE_KEYS or "changes" not in w or not isinstance(w.get("warn", ""), str):
                    errors.append(f"{where}: on_write needs changes, and may have when and warn (the text a user should see)")
            if set(e.get("read_hazard", {})) - set(HAZARDS):
                errors.append(f"{where}: unknown read_hazard")
            regs, bits = parse_key(key)
            if set(regs) - held[space]:
                errors.append(f"{where}: the model has no {old.ranges(set(regs) - held[space])}")
            for spot in ((r, n) for r in regs for n in bits or range(16)):
                if spot in seen:
                    errors.append(f"{where}: already described by {seen[spot]}")
                seen[spot] = key
    return errors


def check_protocol(protocol):
    """Errors in protocol.yaml: each question has one answer per model, or says that it is open."""
    errors = []
    for q, item in protocol.items():
        if set(item) != {"question", "answers"} or set(item["answers"]) != set(MODELS):
            errors.append(f"protocol.yaml: {q}: needs a question, and an answer for each model")
            continue
        for m, a in item["answers"].items():
            if set(a) - {"answer", "proof", "firmware", "evidence", "open"} or ("answer" in a) == ("open" in a) \
                    or "answer" in a and (a.get("proof") not in PROOFS | {"unit"} or not {"firmware", "evidence"} <= set(a)):
                errors.append(f"protocol.yaml: {q}: {m}: needs answer, proof, firmware and evidence, or only open")
    return errors


def check_batteries(batteries):
    """Errors in batteries.yaml: known keys, and on each model and App every brand code 0-29 is there, once per bus."""
    errors, seen = [], {}
    need, may = {"model", "apps", "bus", "codes", "proof", "evidence"}, {"name", "asks", "fields", "missing"}
    for n, e in enumerate(batteries, 1):
        where = f"batteries.yaml: entry {n} ({e.get('model')}, {e.get('bus')}, codes {e.get('codes')})"
        if not need <= set(e) <= need | may or e["model"] not in MODELS or e["bus"] not in ("CAN", "RS485", "none") or e["proof"] not in PROOFS:
            errors.append(f"{where}: needs {', '.join(sorted(need))}, may have {', '.join(sorted(may))}, with a known model, bus and proof")
            continue
        if any(not re.match(r"IR \d", k) for k in e.get("fields", {})):
            errors.append(f"{where}: fields are named by their input register")
        for app in e["apps"]:
            for code in e["codes"]:
                buses = seen.setdefault((e["model"], app), {}).setdefault(code, [])
                if e["bus"] in buses or buses and "none" in (*buses, e["bus"]):
                    errors.append(f"{where}: code {code} is there twice on App {app}")
                buses.append(e["bus"])
    for (m, app), at in seen.items():
        if set(at) != set(range(30)):
            errors.append(f"batteries.yaml: {m} App {app}: codes {sorted(set(range(30)) ^ set(at))} are missing or unknown")
    return errors


def behavior_of(data, space, reg, bits=None):
    """What behavior/ says about a register, or about any of these bits of it, without the evidence."""
    return [{"on": key, **{k: v for k, v in e.items() if k != "evidence"}} for key, e in entries(data["behavior"], space)
            for regs, b in [parse_key(key)] if reg in regs and (not bits or not b or set(bits) & set(b))]


def check_newer(name, data, fields):
    """Errors in the registers that only newer firmware of a model serves. They stay out of its map, which describes one version."""
    newer, errors, used, seen = data["newer"], [], set(), {}
    own = newer.get("fields") or {}
    every = {**fields, **own}
    errors += [f"{name}: fields: {i}: is in fields.yaml too" for i in own if i in fields]
    for i, f in own.items():
        if set(f) - FIELD_KEYS or not {"name", "description", "topic", "source"} <= set(f) or f["topic"] not in FILES_YAML:
            errors.append(f"{name}: fields: {i}: wrong or missing keys, or no such topic")
        if re.search("|".join(MODELS), f.get("description", "") + f.get("name", "")):
            errors.append(f"{name}: fields: {i}: names a model")
    first = {(space, r, c["at"]) for c in data["versions"]["changes"] if isinstance(c["at"], int)
             for space, regs in [change_regs(c["reg"])] for r in regs}
    held = {(space, r, b) for space in SCOPE for key, _ in entries(data, space) for regs, bits in [parse_key(key)] for r in regs for b in bits or range(16)}
    for space in SCOPE:
        for key, e in entries(newer, space):
            where = f"{name}: {space} {key}"
            if e.get("field") not in every or set(e) - ENTRY_KEYS or e.get("rating") not in RATINGS or "since" not in e:
                errors.append(f"{where}: no such field, bad keys or rating, or no since")
                continue
            used.add(e["field"])
            errors += check_setting(where, space, e, newer=True)
            regs, bits = parse_key(key)
            for r in regs:
                if (space, r, e["since"]) not in first:
                    errors.append(f"{where}: versions/ has no change of {r} at 0x{e['since']:02X}")
                for b in bits or range(16 * every[e["field"]].get("words", 1)):
                    spot = (space, r + b // 16, b % 16)
                    if spot in seen or spot in held and space == "HR":
                        errors.append(f"{where}: already used by {seen.get(spot, 'the model map')}")
                    seen[spot] = key
    return errors + [f"{name}: fields: {i}: nothing uses it" for i in own if i not in used]


def load():
    """(fields, {model: file}, errors)."""
    errors = []
    fields = read_yaml("fields.yaml")
    for gb in (False, True):
        lists = [(f, spot) for f, regs in FILES_YAML.items() if is_gridboss(f) == gb for spot in _scope(regs)]
        errors += [f"files.yaml: {f}: {s} {r} is also in {owners(gb)[s, r]}" for f, (s, r) in lists if owners(gb)[s, r] != f]
    for fid, f in fields.items():
        if not re.fullmatch(r"[A-Za-z]\w*", fid):
            errors.append(f"fields.yaml: {fid}: not usable as an ID")
        if set(f) - FIELD_KEYS or not {"name", "description", "topic", "source"} <= set(f):
            errors.append(f"fields.yaml: {fid}: wrong or missing keys")
        if not all(isinstance(v, str) for v in (f.get("values") or {}).values()):
            errors.append(f"fields.yaml: {fid}: a value isn't text (quote on, off, yes and no)")
        if f.get("topic") not in FILES_YAML:
            errors.append(f"fields.yaml: {fid}: no topic file {f.get('topic')}")
        if re.search("|".join(MODELS), f.get("description", "") + f.get("name", "")):
            errors.append(f"fields.yaml: {fid}: names a model (that belongs in models/ or the topic file)")
    models, used_fields = {}, set()
    for m in MODELS:
        name = f"models/{FILES[m]}.yaml"
        data = models[m] = read_yaml(name)
        if data["model"] != m:
            errors.append(f"{name}: model must be {m}")
        errors += check_limits(name, data.get("limits") or {}) + check_renumbered(name, data, fields)
        data["versions"] = read_yaml(f"versions/{FILES[m]}.yaml")
        errors += check_versions(f"versions/{FILES[m]}.yaml", data, {space: {
            r for key, e in entries(data, space) for r in parse_key(key)[0]} for space in SCOPES[m]})
        errors += check_answered(name, data)
        if os.path.exists(os.path.join(DATA, "newer", f"{FILES[m]}.yaml")):
            data["newer"] = read_yaml(f"newer/{FILES[m]}.yaml")
            errors += check_newer(f"newer/{FILES[m]}.yaml", data, fields)
        data["behavior"] = read_yaml(f"behavior/{FILES[m]}.yaml")
        errors += check_behavior(f"behavior/{FILES[m]}.yaml", data, {space: {
            r for source in (data, data.get("newer", {})) for key, _ in entries(source, space) for r in parse_key(key)[0]} for space in SCOPE})
        for space, scope in SCOPES[m].items():
            words, bits = {}, {}
            for key, e in entries(data, space):
                regs, b = parse_key(key)
                where = f"{name}: {space} {key}"
                f = fields.get(e.get("field"))
                if f is None:
                    errors.append(f"{where}: no such field: {e.get('field')}")
                    continue
                used_fields.add(e["field"])
                if set(e) - ENTRY_KEYS:
                    errors.append(f"{where}: unknown keys: {', '.join(sorted(set(e) - ENTRY_KEYS))}")
                r = e.get("rating")
                if isinstance(r, dict) or r not in NOT_RATED:
                    if not all(v in RATINGS for v in (r.values() if isinstance(r, dict) else [r])):
                        errors.append(f"{where}: bad rating")
                        continue
                if e.get("override", "low") not in RATINGS:
                    errors.append(f"{where}: bad override")
                if e.get("byte_order", "inferred") not in ("inferred", "unstated"):
                    errors.append(f"{where}: byte_order must be inferred or unstated")
                errors += check_setting(where, space, e) + check_flags(where, e)
                if space == "HR" and not b and follows(data, regs[0]) and "write" in e.get("range", {}):
                    ends = outer(data["limits"], regs[0])
                    if ends and ends != span(e["range"]["write"]):
                        errors.append(f"{where}: a write accepts {e['range']['write']}, but its linked limits end at {ends[0]}-{ends[1]}")
                if e.get("unconfirmed") and r != "low":
                    errors.append(f"{where}: unconfirmed, so it must be rated low")
                # one meaning per word and per bit; bits may name part of a word that has its own entry
                spots = ([(bits, (reg, n)) for reg in regs for n in b] if b
                         else [(words, reg + n) for reg in regs for n in range(f.get("words", 1))])
                for used, spot in spots:
                    if spot in used and not (used[spot] == key and "when" in e):
                        errors.append(f"{where}: already used by {used[spot]}")
                    used[spot] = key
            rest = {kind: numbers(data, kind, space) for kind in ABSENT}
            held = set(words) | {reg for reg, _ in bits}
            absent = set().union(*rest.values())
            if len(held) + sum(map(len, rest.values())) != len(held | absent):
                errors.append(f"{name}: {space}: a register is in more than one of: used, {', '.join(ABSENT)}")
            if held | absent != scope:
                errors.append(f"{name}: {space}: every register in scope needs one entry; check "
                              f"{old.ranges((held | absent) ^ scope)}")
            # write-order.md doesn't cover the GridBOSS
            if space == "HR" and m != old.GB and set(data.get("tranche", {})) != held:
                errors.append(f"{name}: tranche must list every holding register in use, and no other")
    errors += check_protocol(PROTOCOL)
    errors += check_batteries(BATTERIES)
    errors += [f"fields.yaml: {fid}: no model uses it" for fid in fields if fid not in used_fields]
    return fields, models, errors


# --- what the docs show

def doc_cells(m, space, e, f, word=None):
    """The cells of a model table that hold one plain fact each."""
    dec, traced = str(e.get("decimals", "—")), e.get("traced", False)
    if "screen_decimals" in e:
        dec += f" ({SCREEN[m]} shows {e['screen_decimals']})"
    home = f"yes ({e['home']})" if "home" in e else f"no ({e['home_note']})" if "home_note" in e else "no"
    return {"unit": e.get("unit", "—"), "scale": str(e.get("scale", "—")) + (" (signed)" if f.get("signed") and "scale" in e else ""), "decimals": dec,
            "traced": "no" if not traced else "yes" if traced is True else f"yes ({traced})",
            "confidence": rating_text(e, word), "home": home if space == "IR" else "—"}


def range_cell(m, e, after=()):
    """The "range (default)" cell of a setting: every range says whose it is. after: the registers it follows."""
    r, out = e.get("range", {}), []
    if "screen" in r:
        out.append(f"{SCREEN[m]} {r['screen']}")
    if "manual" in r:
        out.append(f"manual {r['manual']}")
    if "write" in r:
        out.append(WRITE_WORDS.get(r["write"]) or f"Modbus {r['write']}" + (f", {r['parallel']} parallel" if "parallel" in r else ""))
    if after:
        out.append("follows " + ", ".join(f"HR {n}" for n in after))
    if "boot" in r:
        out.append(f"kept at boot {r['boot']}")
    if "pdf" in r:
        out.append(f"PDF {r['pdf']}")
    if "site" in r:
        out.append(f"Monitor Center {r['site']}")
    if "app" in r:
        out.append(f"EG4 Connect {r['app']}")
    if "unknown" in r:
        out.append(r["unknown"])
    text = "; ".join(out)
    if "default" in e:
        text += f" ({hex(e['default']) if e.get('unit') == 'hex' else e['default']})"
    if "older" in e:
        o = e["older"]
        limits = range_cell(m, o)
        text += (f"; **before HR 9 high byte 0x{e['since']:02X}: {'whole' if o['scale'] == 1 else format(o['scale'], 'g')} {o['unit']}"
                 f"{'' if limits == '—' else ', ' + limits}**")
    return text.strip() or "—"


def read_limits():
    """({model: {group: {register: limit}}}, errors) from write-order.md's tranche 4 and 5 tables."""
    text = open(old.ORDER, encoding="utf-8").read().replace("−", "-")
    four, five = (re.search(rf"^## Tranche {n} .*?(?=^## )", text, re.S | re.M)[0] for n in "45")
    out, errors = {m: {} for m in old.MODELS}, []

    def limit(rule):
        lo, hi = rule.split(" .. ")
        return {k: (lambda x: x[0] if len(x) == 1 else x)(
                    [int(x) if x.isdigit() else x for x in re.sub(r"^(min|max)\((.*)\)$", r"\2", v.strip()).split(", ")])
                for k, v in (("min", lo), ("max", hi))}

    sections = re.split(r"^### (.+)$", four, flags=re.M)
    for heading, body in zip(sections[1::2], sections[2::2]):
        for r in old.find_table(body, ["group", "chain (low → high)", "rule", "checked"]):
            group = r[0].strip("`")
            for m in heading.split(" and "):
                if r[2].startswith("as the "):
                    out[m][group] = out[r[2][len("as the "):]][group]
                    continue
                out[m][group] = {int(a): limit(b) for a, b in
                                 re.findall(r"HR (\d+): (.+? \.\. .+?)(?= · | \(gap|$)", r[2])}
                if set(out[m][group]) != {n for _, n in old.reg_numbers(r[1])}:
                    errors.append(f"write-order.md: {m} {group}: the chain and the rule list different registers")
    for r in old.find_table(five, ["model", "register", "rule", "write after"]):
        rules = re.findall(r"(?:max\(.*?\)|(?:HR )?\d+(?: \+ \d+)?) \.\. (?:min\(.*?\)|(?:HR )?\d+(?: - \d+)?)", r[2])
        regs = [int(x) for x in re.findall(r"HR (\d+)", r[1])]
        for m in r[0].split(", "):
            for reg, rule in zip(regs, rules * len(regs) if len(rules) == 1 else rules):
                out[m].setdefault(ONE_SIDED, {})[reg] = limit(rule)
    table = old.tranches()[0]
    for i, m in enumerate(old.MODELS):
        want = {n: t[i][2:] for n, t in table.items() if t[i].startswith("4 ")}
        got = {n: g for g, members in out[m].items() if g != ONE_SIDED for n in members}
        # HR 220 and 222 are in the table only as what a one-sided limit follows
        follows = {r for x in out[m].get(ONE_SIDED, {}).values() for k in x for r, _ in terms(x[k])}
        if {n: g for n, g in want.items() if n in got or n not in follows} != got:
            errors.append(f"write-order.md: {m}: the tranche table and the tranche 4 groups differ")
    return out, errors


def doc_flags():
    """{(model, field, bit): rating} from the per-bit tables of the fault and warning words."""
    out = {}
    text = open(os.path.join(old.TOPICS, "faults.md"), encoding="utf-8").read()
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    for m, body in zip(parts[1::2], parts[2::2]):
        if m not in MODELS:
            continue
        tables = [t for t in re.findall(r"^\| bit \|.*\n(?:\|.*\n)+", body, re.M) if "rating |" in t.split("\n")[0]]
        for field, table in zip(("FaultCode", "WarningCode"), tables):
            for line in table.split("\n")[2:-1]:
                r = old.split_row(line)
                rating = re.match(r"\**(very high|high|medium|low|conflict|n/a)", r[-1])[1]
                for n in old.expand(r[0]):
                    out[m, field, n] = "unused" if rating == "n/a" or "(unused" in r[-1] else rating
    text = open(os.path.join(old.TOPICS, "gridboss-status.md"), encoding="utf-8").read()
    tables = [t for t in re.findall(r"^ *\| bit \|.*\n(?: *\|.*\n)+", text, re.M) if "rating |" in t.split("\n")[0]]
    for field, table in zip(("FaultCode", "WarningCode"), tables):  # its words are at registers of their own
        for line in table.split("\n")[2:-1]:
            r = old.split_row(line.strip())
            for n in old.expand(re.match(r"[\d-]+", r[0])[0]):
                out[old.GB, field, n] = r[-1]
    return out


def compare_flags(models):
    """Errors where the data's flags and those tables rate a bit differently."""
    docs = doc_flags()
    ours = {(m, e["field"], n): v if v == "unused" else v[1] for m in MODELS for _, e in entries(models[m], "IR")
            if e["field"] in ("FaultCode", "WarningCode") for n, v in e.get("flags", {}).items()}
    return [f"{m} {field} bit {n}: the docs rate it {docs.get((m, field, n))}, the data {ours.get((m, field, n))}"
            for m, field, n in sorted(set(docs) | set(ours)) if docs.get((m, field, n)) != ours.get((m, field, n))], len(docs)


def compare_docs(models):
    """(facts compared, errors): the linked limits and the fault bits, which the docs also hold by hand."""
    errors = []
    limits, errs = read_limits()
    errors += errs
    errs, flags = compare_flags(models)
    errors += errs
    for m in old.MODELS:
        ours = models[m].get("limits") or {}
        for group in sorted(set(ours) | set(limits[m])):
            a, b = limits[m].get(group, {}), ours.get(group, {})
            errors += [f"{m}: limits: {group}: HR {reg}: write-order.md says {a.get(reg)}, the data {b.get(reg)}"
                       for reg in sorted(set(a) | set(b)) if a.get(reg) != b.get(reg)]
    return flags + sum(len(g) for m in limits.values() for g in m.values()), errors


# --- output

def cell(fields, data, space, reg):
    """What one model holds in one register, for by-register.md: (text, the meanings in it)."""
    if reg not in SCOPES[data["model"]][space]:
        return "…", None
    for kind, text in ABSENT.items():
        if reg in numbers(data, kind, space):
            return text, None
    texts, ids = [], []
    for key, e in entries(data, space):
        regs, b = parse_key(key)
        n = fields[e["field"]].get("words", 1)
        word = next((reg - r for r in regs if r <= reg < r + n), None)
        if word is None:
            continue
        what = f"`{e['field']}`" + ("" if n == 1 else [" low word", " high word"][word != bool(fields[e["field"]].get("high_first"))] if n == 2
                                    else f" word {word + 1} of {n}")
        if b:
            what = f"{bits_text(b)} {what}"
        if e.get("unconfirmed"):
            what += " (unconfirmed)"
        unit = e.get("unit", "")
        if unit in ("enum", "bool"):
            unit = ""
        if "scale" in e and unit not in ("raw", "bits", "code"):
            unit = e["scale"] if isinstance(e["scale"], str) else f"{e['scale']} {unit}"
        texts.append(", ".join(x for x in (what, unit, rating_text(e)) if x))
        ids.append((e["field"], bool(e.get("unconfirmed"))))
    return "<br>".join(texts), frozenset(ids)


def render_by_register(fields, models):
    moves = [f"- **{m}, HR 9 high byte 0x{x['version']:02X}:** " + "; ".join(
                 f"{x['space']} {run} is at {x['space']} {first}-{first + len(old.expand(run)) - 1}" for run, first in x["at"].items())
             + f"; {x['space']} {x['not_served']} isn't served." + (f" {x['note']}" if "note" in x else "")
             for m in MODELS for x in models[m].get("renumbered", [])]
    head = ["# By register", "",
            "**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.", "",
            "What each number holds on each model. ⚠️ marks a number that means different things; an unconfirmed name",
            "doesn't count. 📏 marks the same field with another unit, scale or",
            "codes on some model or firmware. A `—` isn't served.",
            "`…` isn't in our docs on that model, so it can't be compared. `400+6k x20` is a block of 6 registers, 20 times.", "",
            "⚠️ Some numbers depend on the firmware. The table has the newest one's:", "", *moves, "",
            "| reg | | " + " | ".join(MODELS) + " |", "|" + "---|" * (len(MODELS) + 2)]
    for space, scope in SCOPE.items():
        blocks = {}  # register -> the first copy, for the copies in a repeating block
        for m in MODELS:
            for key, e in entries(models[m], space):
                at, _ = parse_key(key)
                if "+" in str(key):
                    words, step = fields[e["field"]].get("words", 1), int(re.search(r"\+(\d+)k", key)[1])
                    copies = int(re.search(r" x(\d+)", key)[1])
                    for first in (r + i for r in parse_key(re.sub(r"\+.*", "", key))[0] for i in range(words)):
                        blocks.update({first + step * k: (first, f"{first}+{step}k x{copies}") for k in range(copies)})
        last = None
        for reg in sorted(scope):
            if blocks.get(reg, (reg,))[0] != reg:
                continue
            cells = [cell(fields, models[m], space, reg) for m in MODELS]
            here = [e for m in MODELS for k, e in entries(models[m], space) if reg in parse_key(k)[0]]
            units = {(e.get("unit"), e["scale"]) for e in here if e.get("scale") and not e.get("unconfirmed")}
            differs = len(units) > 1 or any("older" in e or "values" in e for e in here)
            sure = {frozenset(i for i, maybe in ids if not maybe) for _, ids in cells if ids}
            clash = len(sure - {frozenset()}) > 1
            row = f"{'⚠️' if clash else '📏' if differs else ''} | " + " | ".join(t for t, _ in cells) + " |"
            if last and row == last[2] and reg == last[1] + 1 and reg not in blocks:  # a run of equal registers
                head.pop()
                last = (last[0], reg, row)
            else:
                last = (reg, reg, row)
            run = blocks[reg][1] if reg in blocks else f"{last[0]}-{reg}" if last[0] < reg else reg
            head.append(f"| {space} {run} | {row}")
    return "\n".join(head) + "\n"


def last_old(v, at):
    """The newest archived version before a change, when it isn't the one just before."""
    cpu, first = ("dsp", at["dsp"]) if isinstance(at, dict) else ("arm", at)
    older = [i["version"] for i in v["images"][cpu] if i["version"] < first]
    return max(older) if older and max(older) < first - 1 else None


def changes(data):
    """The changes of a model by register, then by version."""
    return sorted(data["versions"]["changes"], key=lambda c: (c["reg"][:2] == "HR", min(change_regs(c["reg"])[1]), at_text(c["at"])))


def render_by_firmware(_fields, models):
    out = ["# By firmware version", "",
           "**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py) from [`data/versions/`](../data/README.md). Do not edit by hand.", "",
           "Which registers are different on other firmware of the same model. The other pages describe one version, the *reference*. How this was",
           "checked is in [docs/69](../../../69-registers-by-firmware.md).", "",
           "- **Which version a unit has:** HR 9's high byte is the App (ARM) version, HR 10's low byte the DSP version. On a GridBOSS only HR 9 counts.",
           "- **From** is the first version with the new behavior. `(0x1B is still old)` means that the versions between them aren't in our archive, so it",
           "  may have started a little earlier.",
           "- **A register that isn't listed for a model** is the same on every version we have, unless it is under *Not proven*."]
    for m in MODELS:
        v = models[m]["versions"]
        rows = changes(models[m])
        out += ["", f"## {m}", "", f"Reference: `{models[m]['firmware']}`. Checked: " + "; ".join(
            f"{'App' if cpu == 'arm' else 'DSP'} " + ", ".join(f"{i['version']:02X}" for i in {i['version']: i for i in images}.values())
            for cpu, images in v["images"].items() if images) + "."]
        for title, some in ((f"### {m}: what a client must handle", [c for c in rows if c["client"]]),
                            (f"### {m}: other differences", [c for c in rows if not c["client"]])):
            if some:
                out += ["", title, "", "| register | from | what changed | before | since | proof |", "|---|---|---|---|---|---|"]
                out += ["| " + " | ".join([c["reg"], at_text(c["at"]) + (f" (0x{last_old(v, c['at']):02X} is still old)" if last_old(v, c["at"]) else ""), KINDS[c["kind"]],
                                           str(c["before"]), str(c["now"]), c["proof"]]) + " |" for c in some]
        if not rows:
            out += ["", "No differences found."]
        if v["open"]:
            out += ["", f"### {m}: not proven", "", "| register | what is missing |", "|---|---|"] + [f"| {e['reg']} | {e['why']} |" for e in v["open"]]
    return "\n".join(out) + "\n"


HEAT = {"same": "🟦", "new": "🟩", "minor": "🟨", "client": "🟧", "breaks": "🟥"}  # cold to hot
BREAKS = {"meaning", "moved", "removed", "scale"}  # an old client reads a wrong number, or writes a wrong setting
UNPROVEN, NOTHING = "⬜", "▫️"
TIMELINE_NOTES = {("18kPV", "dsp"): "DSP 04 isn't the oldest one: it is a separate line."}


def heat_of(c):
    """How much a change matters: a key of HEAT."""
    if c["kind"] == "added":
        return "new"
    if not c["client"]:
        return "minor"
    return "breaks" if c["kind"] in BREAKS else "client"


def hottest(heats):
    return max(heats, key=list(HEAT).index, default="same")


def heat_rows(v, cpu):
    """The versions of one processor, and {(space, register): {version: the changes that start there}}."""
    rows = {}
    for c in v["changes"]:
        if "aside" not in c and isinstance(c["at"], dict) == (cpu == "dsp"):
            space, regs = change_regs(c["reg"])
            for r in regs:
                rows.setdefault((space, r), {}).setdefault(c["at"]["dsp"] if cpu == "dsp" else c["at"], []).append(c)
    return sorted({i["version"] for i in v["images"][cpu]}), dict(sorted(rows.items(), key=lambda x: (x[0][0] == "HR", x[0][1])))


def heat_line(versions, at, cpu):
    """One register's squares, a square per version. Only the App decides whether a register is there."""
    whole = [(n, c["kind"]) for n in versions for c in sorted(at.get(n, ()), key=lambda c: c["kind"] != "removed")
             if cpu == "arm" and not re.search(r"\bb\d", c["reg"])]
    line = []
    for n in versions:
        past, later = [k for i, k in whole if i <= n], [k for i, k in whole if i > n]
        there = past[-1] != "removed" if past else later[:1] != ["added"]
        line.append(HEAT[hottest(map(heat_of, at[n]))] if n in at else HEAT["same"] if there else NOTHING)
    return tuple(line)


def render_heatmap(_fields, models):
    out = ["# Heatmap: how stable is each register?", "",
           "**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py) from [`data/versions/`](../data/README.md). Do not edit by hand.", "",
           "The colder the color, the safer it is to use a register without checking the firmware version. It covers every firmware version in our",
           "archive. [By firmware version](by-firmware.md) says what each change is, and [docs/69](../../../69-registers-by-firmware.md) how it was found.", "",
           "| | in a map: the hottest change on any version | in a timeline: what this version changed |", "|---|---|---|",
           f"| {HEAT['same']} | no change found | nothing |",
           f"| {HEAT['new']} | newer firmware added it, or some of its bits or an effect | the same |",
           f"| {HEAT['minor']} | only changes that a program can ignore | the same |",
           f"| {HEAT['client']} | a program must handle a change: another range, default, condition, side effect, source or effect | the same |",
           f"| {HEAT['breaks']} | **it moved, went away, or changed its meaning or unit**: an old program reads or writes the wrong thing | the same |",
           f"| {UNPROVEN} | no change found, but something about it isn't proven | not used |",
           f"| {NOTHING} | not in our register map | not there on this version |", "",
           "- A color is for the whole register, even if only one of its bits changed.",
           "- A change that says little about the single register, such as one for a single battery brand, isn't colored. It is listed under *Not in the colors*.",
           "- A version we don't have may hide the real start of a change: it shows at the next version we have.",
           "- **App** is HR 9's high byte, **DSP** is HR 10's low byte. The two are updated separately, so each has its own timeline.", "",
           "| model | registers | " + " | ".join([*HEAT.values(), UNPROVEN]) + " |", "|---|" + "---:|" * (len(HEAT) + 2)]
    body = []
    for m in MODELS:
        v, squares = models[m]["versions"], {}
        tables = {cpu: heat_rows(v, cpu) for cpu in ("arm", "dsp") if v["images"][cpu]}
        unproven = {(space, r) for e in v["open"] for space, regs in [change_regs(e["reg"])] for r in regs}
        for space in ("IR", "HR"):
            for r in sorted({r for source in (models[m], models[m].get("newer", {})) for key, _ in entries(source, space) for r in parse_key(key)[0]}):
                found = [heat_of(c) for _, rows in tables.values() for some in rows.get((space, r), {}).values() for c in some]
                squares[space, r] = HEAT[hottest(found)] if found or (space, r) not in unproven else UNPROVEN
        count = list(squares.values()).count
        out.append(f"| [{m}](#{m.lower().replace(' ', '-')}) | {len(squares)} | " + " | ".join(str(count(x)) for x in [*HEAT.values(), UNPROVEN]) + " |")
        body += ["", f"## {m}", ""]
        busy = {}  # per register: when it changed
        for cpu, (_, rows) in tables.items():
            for key, at in rows.items():
                if key in squares:
                    busy.setdefault(key, []).extend(f"{'DSP ' if cpu == 'dsp' else ''}{n:02X}" for n in sorted(at))
        most = sorted((x for x in busy.items() if len(x[1]) > 2), key=lambda x: -len(x[1]))[:8]
        if most:
            body += ["**Changed most often:** " + "; ".join(f"{space} {r} {squares[space, r]} ({len(at)} versions: {', '.join(at)})" for (space, r), at in most) + ".", ""]
        aside = [c for c in changes(models[m]) if "aside" in c]
        if aside:
            body += ["**Not in the colors:**", ""] + [f"- {c['reg']} from {at_text(c['at'])} ({c['aside']}). Before: {c['before']}. Since: {c['now']}." for c in aside] + [""]
        for space, title in (("IR", "readings (IR)"), ("HR", "settings (HR)")):
            body += [f"### {m}: map of the {title}", "", "| registers | first ten | second ten |", "|---|---|---|"]
            for start in sorted({r // 20 * 20 for s, r in squares if s == space}):
                body.append(f"| {space} {start}-{start + 19} | " + " | ".join(
                    "".join(squares.get((space, r), NOTHING) for r in range(ten, ten + 10)) for ten in range(start, start + 20, 10)) + " |")
            body.append("")
        for cpu, (versions, rows) in tables.items():
            word = "App" if cpu == "arm" else "DSP"
            body += [f"### {m}: {word} timeline", "", f"Registers that no {word} version changed aren't listed." + (" " + TIMELINE_NOTES[m, cpu] if (m, cpu) in TIMELINE_NOTES else ""), "",
                     "| register | " + " | ".join(f"{n:02X}" for n in versions) + " |", "|---|" + ":-:|" * len(versions)]
            groups = []
            for (space, r), at in rows.items():
                line = heat_line(versions, at, cpu)
                if groups and groups[-1][0] == (space, line) and groups[-1][1][-1] == r - 1:
                    groups[-1][1].append(r)
                else:
                    groups.append(((space, line), [r]))
            body += [f"| {space} {old.ranges(regs)} | " + " | ".join(line) + " |" for (space, line), regs in groups] + [""]
        body.pop()
    return "\n".join(out + body) + "\n"


def render_newer(fields, models):
    out = ["# Registers that newer firmware added", "",
           "**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py) from [`data/newer/`](../data/README.md). Do not edit by hand.", "",
           "The other pages describe one version of each model, the *reference*. This one has the registers that version doesn't serve but newer ones do.",
           "**From** is the first App version, HR 9's high byte. Don't read or write one of these on an older App."]
    for m in MODELS:
        if "newer" not in models[m]:
            continue
        every = {**fields, **(models[m]["newer"].get("fields") or {})}
        out += ["", f"## {m}", "", f"Reference: `{models[m]['firmware']}`."]
        for space, title in (("HR", "settings"), ("IR", "readings")):
            out += ["", f"### {m}: {title}", "", "| register | from App | field | name | what it is | unit | scale | write range (default) | confidence |",
                    "|---|---|---|---|---|---|---|---|---|"]
            for key, e in entries(models[m]["newer"], space):
                f = every[e["field"]]
                text = " ".join(x for x in [f["description"], codes_text({**f.get("values", {}), **e.get("more_values", {})}) if "values" in f or "more_values" in e else "",
                                            f"Needs {e['needs']}." if "needs" in e else "", f"Used only with {e['used_with']}." if "used_with" in e else "", e.get("note", "")] if x)
                out.append("| " + " | ".join([f"{space} {key}", f"0x{e['since']:02X}", e["field"], f["name"], text, e.get("unit", "—"), str(e.get("scale", "—")),
                                               range_cell(m, e).replace("Modbus ", "") if space == "HR" else "—", rating_text(e)]) + " |")
    return "\n".join(out) + "\n"


def render_by_field(fields, models):
    out = ["# By field", "",
           "**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.", "",
           "Where each model keeps a field. **Bold** is rated high or very high there; `?` is unconfirmed.", "",
           "| field | what it is | " + " | ".join(MODELS) + " | explained in |", "|" + "---|" * (len(MODELS) + 3)]
    for fid, f in fields.items():
        at, files = [], {}
        for m in MODELS:
            files.update((file_of(m, s, parse_key(k)[0][0]), None) for s in SCOPE for k, e in entries(models[m], s) if e["field"] == fid)
            here = [f"**{s} {k}**" if is_high(e) else f"{s} {k}" + ("?" if e.get("unconfirmed") else "")
                    for s in SCOPE for k, e in entries(models[m], s) if e["field"] == fid]
            at.append(", ".join(here) or "—")
        out.append(f"| `{fid}` | {f['description']} | " + " | ".join(at + [", ".join(f"[{x}](../topics/{x}.md)" for x in files)]) + " |")
    return "\n".join(out) + "\n"


def render_flags(fields, models):
    out = ["# Fault and warning codes", "",
           "**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.", "",
           "What each bit of a status word means on each model. **Bold** is rated high or very high there; the others show their rating.",
           "A `·` is a bit that model doesn't use, or uses only as a placeholder. The evidence is in",
           "[`faults`](../topics/faults.md)."]
    for fid in dict.fromkeys(e["field"] for m in MODELS for _, e in entries(models[m], "IR") if "flags" in e):
        here = {m: e["flags"] for m in MODELS for _, e in entries(models[m], "IR") if e["field"] == fid and "flags" in e}
        out += ["", f"## {fields[fid]['name']} (`{fid}`)", "", "| bit | " + " | ".join(here) + " |", "|" + "---|" * (len(here) + 1)]
        for n in sorted(set().union(*here.values())):
            row = [f.get(n, "unused") for f in here.values()]
            out.append(f"| {n} | " + " | ".join("·" if v == "unused" else f"**{v[0]}**" if is_high({"rating": v[1]})
                                                 else f"{v[0]} ({v[1]})" for v in row) + " |")
    return "\n".join(out) + "\n"


def render_settings(fields, models):
    out = ["# Settings", "",
           "**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.", "",
           "Ranges and defaults are raw register values. *Screen* is what the inverter's own screen offers, *manual* what",
           "its manual allows, *write* what a Modbus write accepts. *Boot* is what survives a restart, and *pdf* what the Modbus PDF says.",
           "*Site* is what EG4's Monitor Center page takes ([how it compares](../../../65-monitor-center-working-mode.md)). *App* is what the EG4 Connect app takes ([more](../../../66-eg4-connect-app.md)). A control should offer the strictest, *site* and *app* aside: one page or app serves every firmware. *Order* is the tranche in [`write-order.md`](../write-order.md)."]

    def limits(e):
        r = e.get("range", {})
        write = (WRITE_WORDS.get(r.get("write")) or r.get("write") or (f"{r['unknown']}?" if "unknown" in r else "—")) + (
            f" ({r['parallel']} in parallel)" if "parallel" in r else "")
        return [f"{e['scale']} {e['unit']}" if {"scale", "unit"} <= set(e) and e["unit"] not in ("enum", "hex") else e.get("unit", "—").replace("enum", "option"),
                r.get("screen", "—"), r.get("manual", "—"), r.get("site", "—"), r.get("app", "—"), write + "".join(f"; {k} {r[k]}" for k in ("boot", "pdf") if k in r),
                hex(e["default"]) if e.get("unit") == "hex" and "default" in e else str(e.get("default", "—"))]

    for reg in sorted(SCOPE["HR"]):
        keys = {(k, e["field"]): None for m in MODELS for k, e in entries(models[m], "HR") if parse_key(k)[0][0] == reg}
        for key, fid in keys:
            here = {m: e for m in MODELS for k, e in entries(models[m], "HR") if (k, e["field"]) == (key, fid)}
            out += ["", f"## HR {key}: {fields[fid]['name']}", "", f"`{fid}`. {fields[fid]['description']}", "",
                    "| model | unit | screen | manual | site | app | write | default | rating | order | notes |", "|" + "---|" * 11]
            for m, e in here.items():
                notes = [f"Needs {e['needs']}."] if "needs" in e else []
                notes += [f"Used only with {e['used_with']}."] if "used_with" in e else []
                notes += [f"When {e['when']}."] if "when" in e else []
                notes += [e["note"]] if "note" in e else []
                if followed(models[m], key):
                    notes.append("Follows " + ", ".join(f"HR {n}" for n in followed(models[m], key)) + ": see Linked limits.")
                since = f" from HR 9 high = 0x{e['since']:02X}" if "since" in e else ""
                out.append("| " + " | ".join([m + since] + limits(e) + [rating_text(e), str(models[m].get("tranche", {}).get(reg, "—")),
                                                                       " ".join(notes)]) + " |")
                if "older" in e:
                    v = e["older"]["versions"]
                    out.append("| " + " | ".join([f"{m}, HR 9 high {v}"] + limits(e["older"]) + ["", "", ""]) + " |")
            opts = {}
            for m, e in here.items():
                if options(fields[fid], e):
                    opts.setdefault(tuple(options(fields[fid], e).items()), []).append(m)
            if opts:
                out.append("")
                out += [f"- **{', '.join(ms)}:** " + "; ".join(f"{k} = {v}" for k, v in o) for o, ms in opts.items()]
    out += ["", "## Linked limits", "",
            "The window a Modbus write accepts, with the other registers at their current values. A window starts at the",
            "highest value on its left and ends at the lowest on its right. Registers in one group check each other, so a write can be",
            "refused until its neighbour moves: [`write-order.md`](../write-order.md#how-a-writer-uses-this) has the order. A",
            "*one-sided* limit is checked only when that register is written.", "",
            "| group | register | " + " | ".join(MODELS) + " |", "|" + "---|" * (2 + len(MODELS))]
    groups = {(g, r): None for m in MODELS for g, x in models[m].get("limits", {}).items() for r in x}
    for g, r in sorted(groups, key=lambda x: (x[0] == ONE_SIDED, list(groups).index(x))):
        row = []
        for m in MODELS:
            limit = models[m].get("limits", {}).get(g, {}).get(r)
            ends = [", ".join(map(str, v if isinstance(v, list) else [v])) for v in limit.values()] if limit else []
            row.append(f"{ends[0]} … {ends[1]}" if ends else "—")
        out.append(f"| {g} | HR {r} | " + " | ".join(row) + " |")
    return "\n".join(out) + "\n"


# --- the generated parts of a topic file

EDIT_NOTE = "<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->"
END_NOTE = "<!-- End of the generated part. -->"


def behavior_text(e):
    """What one entry of behavior/ says, as a list of sentences."""
    out = [f"A write {'when ' + w['when'] + ' ' if 'when' in w else ''}also changes: {w['changes']}." + (f" ⚠️ {w['warn']}" if "warn" in w else "") for w in e.get("on_write", [])]
    out += [f"Acknowledged but not stored: {e['ack_unstored']}."] if "ack_unstored" in e else []
    out += [f"Refused {e['refused_when']}."] if "refused_when" in e else []
    out += [f"{HAZARDS[k][0].upper()}{HAZARDS[k][1:]}: {v}." for k, v in e.get("read_hazard", {}).items()]
    return out + ([f"Open: {e['open']}."] if "open" in e else [])


def render_behavior(_fields, models):
    out = ["# How registers behave", "",
           "**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py) from [`data/behavior/`](../data/README.md#behavior-behavior-and-protocolyaml). Do not edit by hand.", "",
           "What happens when a register is read or written, apart from its value. A register that isn't listed hasn't been examined for this, or showed nothing special:",
           "each model's *Examined* line says which. *0x10* is a write with the multiple-write function. *Restart* and *factory reset* say what becomes of a value that was written.",
           "How requests themselves are answered is in [`protocol.md`](protocol.md)."]
    for m in MODELS:
        b = models[m]["behavior"]
        out += ["", f"## {m}", "", f"Examined: {b['firmware']}", "",
                "| register | what it does | 0x10 | restart | factory reset | proof |", "|" + "---|" * 6]
        rows = {}                                                  # registers that behave alike share a row
        for space in SCOPE:
            for key, e in sorted(entries(b, space), key=lambda x: parse_key(x[0])[0][0]):
                cells = (" ".join(behavior_text(e)) + f" | {FUNC10.get(e.get('func10'), '')} | {AFTER.get(e.get('restart'), '')} | "
                         f"{AFTER.get(e.get('factory_reset'), '')} | {e['proof']}{', ' + e['firmware'] if 'firmware' in e else ''}: {e['evidence']} |")
                rows.setdefault((space, cells), []).append(str(key))
        out += [f"| {space} {', '.join(keys)} | {cells}" for (space, cells), keys in rows.items()]
    return "\n".join(out) + "\n"


def render_protocol(_fields, _models):
    out = ["# How requests are answered", "",
           "**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py) from [`data/protocol.yaml`](../data/README.md#behavior-behavior-and-protocolyaml). Do not edit by hand.", "",
           "How each model's factory firmware answers a Modbus request, whichever register it is about. *Emulated* means that the image's own code ran; no real unit was used unless it says *unit*."]
    for item in PROTOCOL.values():
        out += ["", f"## {item['question']}", "", "| model | answer | proof |", "|---|---|---|"]
        out += [f"| {m} | " + (f"{a['answer']} | {a['proof']}, {a['firmware']}: {a['evidence']} |" if "answer" in a else f"⚠️ open: {a['open']} | |") for m, a in item["answers"].items()]
    return "\n".join(out) + "\n"


def render_batteries(_fields, _models):
    out = ["# What each battery brand code decodes", "",
           "**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py) from [`data/batteries.yaml`](../data/README.md#batteries-batteriesyaml). Do not edit by hand.", "",
           "With a lithium battery, HR 0 bits 10-14 choose the battery's protocol. These tables say which battery registers each code fills, and from what. "
           "*Emulated* means that made-up battery messages went through the image's own code; no real battery was used. LE and BE are little-endian and big-endian."]
    for m in MODELS:
        mine = [e for e in BATTERIES if e["model"] == m]
        if not mine:
            continue
        out += ["", f"## {m}"]
        for e in mine:
            codes = ", ".join(map(str, e["codes"]))
            what = " ".join(x for x in (e["bus"] if e["bus"] != "none" else "nothing", f"({e['name']})" if e.get("name") else "") if x)
            out += ["", f"### {m} App {', '.join(f'0x{a:02X}' for a in e['apps'])}: code {codes}: {what}", "", f"{e['proof'].capitalize()}: {e['evidence']}"]
            if e.get("asks"):
                out += ["", ("Frames: " if e["bus"] == "CAN" else "Asks for: ") + e["asks"]]
            if e.get("fields"):
                out += ["", "| register | from |", "|---|---|", *(f"| {k} | {v} |" for k, v in e["fields"].items())]
            if e.get("missing"):
                out += ["", "Never filled: " + "; ".join(e["missing"])]
    return "\n".join(out) + "\n"


def reg_cell(space, key, words, high_first=False):
    """The reg cell of a table row; a repeating block is "400+6k", and the file says how often it repeats."""
    regs, bits = parse_key(key)
    where, _, every = re.sub(r" x\d+| b\d.*", "", str(key)).partition("+")
    if words > 1:  # "a/b" means low word first
        where = f"{regs[0]}{'/' if words == 2 and not high_first else '-'}{regs[0] + words - 1}"
    return f"{space} {where}" + (f"+{every}" if every else "") + (f" {bits_text(bits)}" if bits else "")


def codes_text(values, every=()):
    """"0 = off; 1 = on"; in hex if any code is above 31. every: all codes of the field, so that its lists look alike."""
    wide = any(k > 31 for k in every or values)
    return "; ".join(f"`0x{k:02X}` = {v}" if wide else f"{k} = {v}" for k, v in values.items()) + "."


def described(fields, fid, notes, codes=()):
    """The description cell: the field's own text, its codes and parts, then what is true on one model only."""
    f = fields[fid]
    out = [f["description"]]
    if "values" in f:
        out.append(codes_text(f["values"], codes))
    if "parts" in f:
        out.append("; ".join(f"{'Bits' if '-' in str(p['bits']) else 'Bit'} {p['bits']}: {p['name']}" for p in f["parts"].values()) + ".")
    if f.get("high_first"):
        out.append("The high word comes first.")
    return " ".join(out + [f"**{m}:** {n}" if m else n for m, n in notes])


def doc_tables(name, fields, models, body):
    """{section: tables} of one topic file, input registers first. body: {section: text}, to see whether it has a GridBOSS section."""
    held, out = scope_of([FILES_YAML[name]]), {}
    for space in held:
        here = [old.GB] if is_gridboss(name) else MODELS if space == "HR" and old.GB in body and held["HR"] - GB_OWNED["HR"] else old.MODELS
        for section, rows in space_rows(space, held[space], here, fields, models).items() if held[space] else ():
            if rows[1:]:
                out.setdefault(section, []).append("\n".join(
                    ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * len(rows[0])]
                    + ["| " + " | ".join(c.replace("|", "\\|") for c in row) + " |" for row in rows[1:]]))
    return {k: "\n\n".join(v) for k, v in out.items()}


def see_also(name, fields, models):
    """Where the fields of this subject are that another file explains, such as a bit of a shared switch register."""
    at = {}
    for m in MODELS:
        for space in SCOPE:
            for key, e in entries(models[m], space):
                file = file_of(m, space, parse_key(key)[0][0])
                if fields[e["field"]]["topic"] == name != file:
                    at.setdefault(file, {}).setdefault(f"{space} {key}", fields[e["field"]]["name"])
    moved = {}
    for m in MODELS:
        for c in changes(models[m]):
            space, regs = change_regs(c["reg"])
            mine = {r for r in regs if c["client"] and (space, r) in owners(m == old.GB) | owners(False) and file_of(m, space, r) == name}
            if mine:
                moved.setdefault(m, {}).setdefault(space, set()).update(mine)
    text = "" if not moved else "⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): " + "; ".join(
        f"{m} " + ", ".join(f"{space} {old.ranges(r)}" for space, r in x.items()) for m, x in moved.items()) + "."
    also = "\n".join(["**Also on this subject:**", ""] + [f"- [{file}]({file}.md): " + "; ".join(f"{k} {v}" for k, v in regs.items())
                                                         for file, regs in sorted(at.items())]) if at else ""
    return "\n\n".join(x for x in (text, also) if x)


@functools.lru_cache(maxsize=None)
def owners(gridboss):
    """{(space, register): topic file}, from the GridBOSS's own files or from the others."""
    return {spot: f for f, regs in FILES_YAML.items() if is_gridboss(f) == gridboss for spot in _scope(regs)}


def file_of(m, space, reg):
    """The topic file that explains a register on a model."""
    spot = (space, reg)
    return owners(True).get(spot) if m == old.GB and spot in owners(True) else owners(False)[spot]


def space_rows(space, regs, here, fields, models):
    """{section: [header, row, ...]} for some registers of one space."""
    away = GB_OWNED[space] if here != [old.GB] else set()  # a gridboss- file explains these on the GridBOSS

    def mine(m):
        return regs - away if m == old.GB else regs

    rows = {}  # (first register, bits, key, field) -> {model: entry}
    for m in here:
        for key, e in entries(models[m], space):
            at, bits = parse_key(key)
            if at[0] in mine(m):
                rows.setdefault((at[0], bits or (), str(key), e["field"]), {})[m] = e
    order = sorted(rows, key=lambda k: (k[0], k[1], min(here.index(m) for m in rows[k])))

    def covers(row):
        return {r + i for r in parse_key(row[2])[0] for i in range(fields[row[3]].get("words", 1))}

    # a model that doesn't use a register is listed on the rows of the first model that does
    unused = {}
    for m in here:
        for kind in ABSENT:
            for reg in numbers(models[m], kind, space) & mine(m):
                on = [r for r in order if reg in covers(r)]
                first = next((x for x in here for r in on if x in rows[r]), None)
                for r in on:
                    # one row is enough where that model has two meanings for the register
                    if first in rows[r] and not any(o[:3] == r[:3] and m in unused.get(o, {}) for o in on):
                        unused.setdefault(r, {})[m] = {"not_served": "n/a (not served)", "always_0": "n/a (unused)",
                                                       "not_assessed": "—"}[kind]
    label = {r: [reg_cell(space, r[2], fields[r[3]].get("words", 1), fields[r[3]].get("high_first")), fields[r[3]].get("was", r[3])] for r in order}
    inverters = [m for m in here if m != old.GB]
    on = {r: [m for m in inverters if m in rows[r] or m in unused.get(r, {})] for r in order}
    # registers no model uses get rows of their own, without a field
    served = set().union(*map(covers, order))
    groups = {}  # why each model doesn't use them -> registers
    for reg in regs - served:
        groups.setdefault(tuple(next((k for k in ABSENT if reg in numbers(models[m], k, space)), "not_served") if reg in mine(m) else "away"
                                for m in here), set()).add(reg)
    empty = sorted(((run, dict(zip(here, why))) for why, some in groups.items() for run in old.ranges(some).split(", ")),
                   key=lambda x: int(re.match(r"\d+", x[0])[0]))
    split = any(on[r] != inverters or any(e.get("unconfirmed") for e in rows[r].values()) for r in order)
    out = {"Fields": [old.SPLIT_COLS if split else old.FIELD_COLS]}
    for r in order:
        f = fields[r[3]]
        sure = [m + (" (unconfirmed)" if rows[r].get(m, {}).get("unconfirmed") else "") for m in on[r]]
        codes = {k for x in (f, *rows[r].values()) for c in ("values", "more_values") for k in x.get(c, {})}
        notes = [(m, " ".join(x for x in (
                    f"When {e['when']}." if "when" in e else "",
                    codes_text(e["values"], codes) if "values" in e else "",
                    f"Also {codes_text(e['more_values'], codes)}" if "more_values" in e else "",
                    f"Refused unless {e['needs']} is set." if "needs" in e else "",
                    f"Stored at any time, but used only with {e['used_with']}." if "used_with" in e else "", e.get("note", "")) if x))
                 for m, e in rows[r].items()]
        absent = [(m, "Not served.") for m, why in unused.get(r, {}).items() if why == "n/a (not served)"]
        absent += [(m, "Always 0.") for m, why in unused.get(r, {}).items() if why == "n/a (unused)"]
        if here == [old.GB]:  # the whole file is about it
            notes = [("", n) for _, n in notes]
        notes = [n for n in notes if n[1]] + [("/".join(m for m, x in absent if x == why), why)
                                              for why in dict.fromkeys(x for _, x in absent)]
        out["Fields"].append(label[r] + ([("all" if sure == old.MODELS else ", ".join(sure))] if split else [])
                             + [f["name"], described(fields, r[3], notes, codes),
                                next(iter(rows[r].values())).get("source", f["source"])])
    for run, why in empty:
        rest = [m for m in here if why[m] not in ("not_served", "away")]
        if here == [old.GB]:
            out["Fields"].append([f"{space} {run}", "—", "unnamed", {"always_0": "Always 0.", "not_assessed": "Not assessed.",
                                                                     "not_served": "Not served."}[why[old.GB]], "firmware trace"])
            continue
        what = ["not served", "Not served on any model: reads 0."] if not rest else [
            "unnamed", " ".join(["Nothing names it."] + [f"**{'/'.join(ms)}:** {text}" for ms, text in (
                ([m for m in here if why[m] == "not_served"], "Not served."), ([m for m in here if why[m] == "always_0"], "Always 0."),
                ([m for m in here if why[m] == "not_assessed"], "Not assessed.")) if ms])]
        out["Fields"].append([f"{space} {run}", "—"] + (["all"] if split else []) + what + ["firmware trace"])
    for m in here:
        last = "home" if space == "IR" and m != old.GB else "range"
        out[m] = [old.MODEL_COLS["IR"] if last == "home" else old.GB_COLS]
        for r in order:
            if m in rows[r]:
                c, e = doc_cells(m, space, rows[r][m], fields[r[3]]), rows[r][m]
                end = c["home"] if last == "home" else range_cell(m, e, followed(models[m], r[2])) if space == "HR" else "read-only"
                out[m].append(label[r] + [c[k] for k in ("unit", "scale", "decimals", "traced", "confidence")] + [end])
            elif m in unused.get(r, {}):
                out[m].append(label[r] + ["—", "—", "—", "no", unused[r][m], "no" if last == "home" else "—"])
        out[m] += [[f"{space} {run}", "—", "—", "—", "—", "no", {"not_served": "n/a (not served)", "always_0": "n/a (unused)", "not_assessed": "—"}[why[m]],
                    "no" if last == "home" else "—"] for run, why in empty if why[m] != "away"]
    return out


def render_doc(name, fields, models):
    """(the topic file's text with its generated parts filled in, errors)."""
    path = os.path.join(old.TOPICS, name + ".md")
    if not os.path.exists(path):
        return "", [f"files.yaml: no such file: topics/{name}.md"]
    parts = re.split(r"(^## .+\n)", open(path, encoding="utf-8").read(), flags=re.M)
    at = {"top": 0, **{h[3:].strip(): i + 1 for i, h in enumerate(parts) if h.startswith("## ")}}
    want, errors = {"top": see_also(name, fields, models), **doc_tables(name, fields, models, at)}, []
    for section in list(dict.fromkeys(["top", "Fields", *want, *(m for m in MODELS if m in at)])):
        made = want.get(section, "")
        if section not in at or parts[at[section]].count(EDIT_NOTE) != 1 or parts[at[section]].count(END_NOTE) != 1:
            errors.append(f"topics/{name}.md: '{section}' needs one place for its generated part: {EDIT_NOTE} and {END_NOTE}")
            continue
        before, rest = parts[at[section]].split(EDIT_NOTE)
        parts[at[section]] = before + EDIT_NOTE + (f"\n\n{made}\n\n" if made else "\n") + END_NOTE + rest.split(END_NOTE)[1]
    return "".join(parts), errors


def render_json(fields, models):
    out = {"fields": fields, "protocol": {q: {"question": i["question"], "answers": {m: {k: v for k, v in a.items() if k != "evidence"} for m, a in i["answers"].items()}}
                                          for q, i in PROTOCOL.items()},
           "batteries": [{k: v for k, v in e.items() if k != "evidence"} for e in BATTERIES], "models": {}}
    for m, data in models.items():
        regs = []
        for space in SCOPE:
            for key, e in entries(data, space):
                at, b = parse_key(key)
                reg = at[0]
                r = {"space": space, "register": reg, "words": fields[e["field"]].get("words", 1)}
                if len(at) > 1:
                    r["registers"] = at  # a copy of the field at each
                if b and e.get("byte_order") != "unstated":
                    r["mask"] = sum(1 << n for n in b)
                r.update(e)
                r["high"] = is_high(e)
                if space == "HR":
                    if reg in data.get("tranche", {}):
                        r["tranche"] = data["tranche"][reg]
                    if offer(e):
                        r["offer"] = offer(e)
                r.pop("values", None), r.pop("more_values", None)
                if options(fields[e["field"]], e):
                    r["options" if space == "HR" else "values"] = options(fields[e["field"]], e)
                if behavior_of(data, space, reg, b):
                    r["behavior"] = behavior_of(data, space, reg, b)
                regs.append(r)
        out["models"][m] = {"firmware": data["firmware"], "registers": regs, "limits": data.get("limits", {})}
        if "renumbered" in data:
            out["models"][m]["renumbered"] = data["renumbered"]
        if "newer" in data:  # apart from "registers", so that nothing offers them on the reference version by accident
            out["models"][m]["newer"] = {"fields": data["newer"].get("fields") or {}, "registers": [
                {"space": space, "register": parse_key(key)[0][0], "registers": parse_key(key)[0], **({"mask": sum(1 << n for n in parse_key(key)[1])} if parse_key(key)[1] else {}), **e}
                for space in SCOPE for key, e in entries(data["newer"], space)]}
        out["models"][m]["versions"] = {"images": data["versions"]["images"], "open": data["versions"]["open"],
                                        "changes": [{k: x for k, x in c.items() if k not in ("evidence", "aside")} for c in changes(data)]}
    return json.dumps(out, indent=1, ensure_ascii=False) + "\n"


# --- against lxp-esphome

class Esphome(yaml.SafeLoader):
    """Reads ESPHome YAML for its plain values; !include, !lambda and the rest become None."""


Esphome.add_multi_constructor("!", lambda loader, suffix, node: None)


NO_SCREEN = {"XR 60", "GridBOSS"}  # its manual gives no ranges either, so EG4's own for the model may narrow what a write takes


def check_number(item, e, value, subs, model):
    """What a number entity gets wrong about its register."""
    out, scale = [], e.get("scale", 1)
    unit = value(item.get("unit_of_measurement"))
    if unit != (e.get("unit") if e.get("unit") != "enum" else None):
        out.append(f"unit {unit}, the data says {e.get('unit')}")
    if "older" in e:  # the lambda picks the scale by firmware version
        since = subs.get(f"{item['id']}_kw_since")
        if since != e["since"]:
            out.append(f"changes scale at firmware {since}, the data says {e['since']}")
        per_kw = [float(x) for x in re.search(r"\? ([\d.]+)f? : ([\d.]+)f?", item["lambda"]).groups()]
        if per_kw != [1000 / e["older"]["scale"], 1 / scale]:
            out.append(f"divides by {per_kw}, which isn't the data's two scales")
    elif str(subs.get(f"{item['id']}_kw_since")) == "0":  # a shared lambda that picks the scale by version; here every version has the new one
        per_kw = re.search(r"\? ([\d.]+)f? : ([\d.]+)f?", item["lambda"] or "")
        if not per_kw or round(1 / float(per_kw.group(2)), 6) != scale:
            out.append(f"divides by {per_kw and per_kw.group(2)}, the data's scale is {scale}")
    elif round(1 / value(item.get("multiply", 1)), 6) != scale:
        out.append(f"multiply {value(item.get('multiply', 1))}, the data's scale is {scale}")
    if "decimals" in e and value(item["step"]) != round(10 ** -e["decimals"], 6):
        out.append(f"step {value(item['step'])}, the data has {e['decimals']} decimals")
    want = [round(v * scale, 6) for v in offer(e) or ()]
    got = [value(item["min_value"]), value(item["max_value"])]
    # where the write takes more, what EG4's site and app both offer for the model will do too
    limits = e.get("range", {})
    eg4 = [round(v * scale, 6) for v in span(limits["site"])] if "site" in limits and limits["site"] == limits.get("app") else None
    if model in NO_SCREEN and want:
        for names in (("app", "site"), ("app",), ("site",)):  # both, or whichever is there
            spans = [span(limits[n]) for n in names if n in limits]
            if spans:
                narrow = [max([want[0], *(round(s[0] * scale, 6) for s in spans)]), min([want[1], *(round(s[1] * scale, 6) for s in spans)])]
                if got == narrow:
                    return out
    # common/number_range.h narrows the range once it has read the inverter; tools/esphome_writes.py runs that. The YAML's only has to be wide enough
    if want and "lxp::Range" in (item.get("lambda") or "") and got[0] <= want[0] and want[1] <= got[1]:
        return out
    if want and got != want and not (got == eg4 and want[0] <= got[0] and got[1] <= want[1]):
        out.append(f"range {value(item['min_value'])}-{value(item['max_value'])}, the data says {want[0]}-{want[1]}")
    return out


# What lxp-esphome includes once for each smart port of the GridBOSS, with n the port.
PORT_FILES = ("gridboss_smart_port.yaml", "gridboss_smart_load.yaml", "gridboss_ac_couple.yaml")


def for_port(doc, n):
    """One of those files as it is for port n: its ${...} are n, or sums with it."""
    if isinstance(doc, dict):
        return {k: for_port(v, n) for k, v in doc.items()}
    if isinstance(doc, list):
        return [for_port(v, n) for v in doc]
    if not isinstance(doc, str):
        return doc
    text = re.sub(r"\$\{([n\d +*/()]+)\}", lambda t: str(eval(t[1], {"__builtins__": {}}, {"n": n})), doc)
    return int(text) if text != doc and text.isdigit() else text


def check_since(item, since, subs):
    """What an entity gets wrong about a register that only firmware from `since` on has: before it, the entity has to be
    unknown and refuse a write. A later version is fine, for a register that did nothing at first."""
    out = []
    for key, what in (("lambda", "shown"), ("write_lambda", "written")):
        if key == "lambda" or key in item:
            code = re.sub(r"\$\{(\w+)\}", lambda t: str(subs[t[1]]), item.get(key) or "")
            found = re.findall(r"id\(hr009_internal\)\.state >= \((\w+) << 8\)", code)
            if not found or min(int(x, 0) for x in found) < since:
                out.append(f"{what} on any firmware, but the data has it from 0x{since:02X}")
    return out


def warned(path, model, own):
    """IDs in an lxp-esphome file whose comment block carries a ⚠️ for this model. own: the file belongs to the model alone."""
    found, block = set(), []
    with open(path, encoding="utf-8") as h:
        for line in h:
            if line.strip().startswith("#"):
                block.append(line.strip("# \n"))
                continue
            at = re.match(r"\s+id: (\w+)", line)
            # a note runs on until the next "note:" or "via:"
            if at and any("⚠️" in n and (own or model in n) for n in re.split(r"(?:note|via|what): ", " ".join(block))):
                found.add(at[1])
            block = []
    return found


def compare_esphome(root, fields, models):
    """(checked, internal, errors, notes)."""
    def read(path):
        with open(path, encoding="utf-8") as h:
            return yaml.load(h, Esphome) or {}

    shared = {os.path.basename(p): read(p) for p in sorted(glob.glob(os.path.join(root, "common", "*.yaml")))}
    checked, hidden, errors, notes = 0, 0, [], []
    for path in sorted(glob.glob(os.path.join(root, "*", "*.yaml"))):  # the links to the explanations
        with open(path, encoding="utf-8") as h:
            for file in sorted(set(re.findall(r"#\s+via: lxp-firmware/docs/wiring/ARM-UART5-dongle/([^\s#]+)", h.read()))):
                if not os.path.exists(os.path.join(old.DIR, file)):
                    errors.append(f"{os.path.relpath(path, root)}: via: no such file: {file}")
    for m in ("12000XP", "18kPV", "6000XP", "XR 60", "GridBOSS"):
        d = os.path.join(root, FILES[m])
        top = read(os.path.join(d, f"{FILES[m]}.yaml"))
        subs = {k: v for doc in shared.values() for k, v in (doc.get("substitutions") or {}).items()}
        subs.update(top["substitutions"])
        # core.yaml includes <group>.yaml on the models that set supports_<group>
        docs = {n: doc for n, doc in shared.items()
                if subs.get("supports_" + n.removesuffix(".yaml"), True)}
        for own in (f"{FILES[m]}_only.yaml", f"{FILES[m]}_newer.yaml"):  # what the model shares with no other
            if os.path.exists(os.path.join(d, own)):
                docs[own] = read(os.path.join(d, own))
        for n in PORT_FILES:  # one copy per port
            doc = docs.pop(n, None)
            if doc and m == old.GB:
                docs.update({f"{n} port {port}": for_port(doc, port) for port in range(1, 5)})

        def value(v):
            t = re.fullmatch(r"\$\{(not )?(\w+)\}", v) if isinstance(v, str) else None
            return v if not t else (not subs[t[2]]) if t[1] else subs[t[2]]

        newer = models[m].get("newer", {"IR": {}, "HR": {}})
        every = {**fields, **(newer.get("fields") or {})}
        since = {(s, r) for s in SCOPE for k, _ in entries(newer, s) for r in parse_key(k)[0]}
        published = set()
        paths = [*glob.glob(os.path.join(root, "common", "*.yaml")), *glob.glob(os.path.join(d, "*.yaml"))]
        told = set().union(*(warned(p, m, os.path.dirname(p) == d) for p in paths))
        for name, doc in docs.items():
            for section, items in doc.items():
                for item in items if isinstance(items, list) else []:
                    if not isinstance(item, dict) or item.get("platform") != "modbus_controller":
                        continue
                    space = "HR" if item["modbus_controller_id"].endswith("_hold") else "IR"
                    if value(item["address"]) not in SCOPES[m][space] and (space, value(item["address"])) not in since:
                        continue
                    reg, eid, mask = value(item["address"]), item["id"], item.get("bitmask")
                    if section == "select":  # it has no bitmask: the lambda masks
                        found = re.search(r"switch \(+x & (0x\w+)", item.get("lambda", "")) \
                            or re.search(r"\(x & (0x\w+)\) >>", item.get("lambda", ""))
                        mask = int(found[1], 16) if found else None
                    where = f"{m}: {name}: {eid} ({space} {reg})"
                    if any("leftover" in b.get("read_hazard", {}) for b in behavior_of(models[m], space, reg)):  # also if it is internal
                        errors.append(f"{where}: standard Modbus can't read it: {next(b['read_hazard']['leftover'] for b in behavior_of(models[m], space, reg) if 'leftover' in b.get('read_hazard', {}))}")
                    eid = eid.removesuffix("_human")  # the same field, as text
                    if value(item.get("internal", False)):
                        hidden += 1
                        continue
                    checked += 1
                    hit = want = None
                    port = re.search(r" port (\d)$", name)
                    if port:  # SmartLoadStartSOC_2: one field for all the ports, by register or by bit
                        eid = eid.removesuffix(f"_{port[1]}")
                    for key, e in [*entries(models[m], space), *entries(newer, space)]:
                        regs, b = parse_key(key)
                        f = every[e["field"]]
                        if port and len(regs) > 1:
                            regs = (regs[int(port[1]) - 1],)
                        elif port and b and len(b) == 4 and e.get("unit") == "bits":
                            b = (sorted(b)[int(port[1]) - 1],)
                        part = (f.get("parts") or {}).get(eid)
                        if part and b and not set(parse_bits(part["bits"])) <= set(b):
                            continue  # another row rates these bits
                        if reg in regs and (eid in (e["field"], f.get("aka")) or part):
                            hit, want = e, parse_bits(part["bits"]) if part else b
                    if not hit:
                        errors.append(f"{where}: the data has no such field at that register")
                        continue
                    published.add((space, hit["field"]))
                    warn = [w["warn"] for b in behavior_of(models[m], space, reg, want) for w in b.get("on_write", []) if "warn" in w]
                    if section in ("switch", "number", "select") and warn and item["id"] not in told:
                        errors.append(f"{where}: writing it needs a ⚠️ note for this model: {warn[0]}")
                    if "since" in hit and "older" not in hit:
                        errors += [f"{where}: {x}" for x in check_since(item, hit["since"], subs)]
                    if not is_high(hit):
                        errors.append(f"{where}: published, but rated {rating_text(hit)}")
                    want = sum(1 << n for n in want) if want else None
                    if mask != want:
                        errors.append(f"{where}: bitmask {mask}, the data says {want}")
                    lambda_ = re.sub(r"\$\{(\w+_names)\}", lambda t: subs[t[1]], item.get("lambda") or "")
                    names = re.search(r"NAMES\[32\] = \{(.*?)\};", lambda_, re.S)
                    if names or "flags" in hit and item["id"].endswith("_human"):
                        got = [x.strip('"') for x in re.findall(r'nullptr|"[^"]*"', names[1])] if names else []
                        got += ["nullptr"] * (32 - len(got)) if names else []  # as C++ fills the rest
                        for n, v in enumerate(hit.get("flags", {}).get(n, "unused") for n in range(32)):
                            want_ = v[0] if v != "unused" and is_high({"rating": v[1]}) else "nullptr"
                            if got[n:n + 1] != [want_]:
                                errors.append(f"{where}: bit {n}: {got[n:n + 1]}, the data says {want_}")
                    if section == "number":
                        errors += [f"{where}: {x}" for x in check_number(item, hit, value, subs, m)]
                    if section == "select":
                        added, left_out = FITTED.get((m, eid), ({}, ()))
                        offers = {k: v for k, v in options(every[hit["field"]], hit).items() if k not in left_out} | added
                        shown = {code: text for text, code in value(item["optionsmap"]).items()}
                        got = set(shown)
                        for code in got & set(offers):  # the wording differs, but not a number or a key word in it
                            a, b = (sorted(re.findall(r"\d+", re.sub(rf"^{code}\. ", "", x))) for x in (shown[code], offers[code]))
                            said, meant = ({w for w in ("soc", "volt", "time") if w in x.lower()} for x in (shown[code], offers[code]))
                            if a and b and a != b or said and meant and said != meant:
                                errors.append(f"{where}: option {code} is {shown[code]}, the data says {offers[code]}")
                        if got != set(offers):
                            errors.append(f"{where}: options {sorted(got)}, "
                                          f"the data says {sorted(offers)}")
                    if section != "sensor":
                        continue
                    got = {"unit": item.get("unit_of_measurement"), "decimals": item.get("accuracy_decimals"),
                           "scale": next((f["multiply"] for f in item.get("filters") or []
                                          if isinstance(f, dict) and "multiply" in f), 1),
                           "words": 2 if "DWORD" in item.get("value_type", "") else 1,
                           "signed": item.get("value_type", "").startswith("S_")}
                    data = {"unit": hit.get("unit"), "decimals": hit.get("decimals"), "scale": hit.get("scale", 1),
                            "words": every[hit["field"]].get("words", 1), "signed": every[hit["field"]].get("signed", False)}
                    if data["unit"] in ("raw", "enum", "count", "bits"):
                        data["unit"] = None
                    errors += [f"{where}: {c} {got[c]}, the data says {data[c]}" for c in got
                               if got[c] != data[c] and (c != "decimals" or data[c] is not None)]
        notes += [f"{m}: {s} {k} {e['field']} is rated {rating_text(e)} but isn't published"
                  for s in SCOPE for k, e in [*entries(models[m], s), *entries(newer, s)] if is_high(e) and (s, e["field"]) not in published]
    return checked, hidden, errors, notes


def main():
    args = sys.argv[1:]
    if args and args[0] not in ("--check", "--esphome") or args[:1] == ["--esphome"] and len(args) != 2:
        print(__doc__)
        sys.exit(0 if args[0] in ("-h", "--help") else 2)
    try:
        fields, models, errors = load()
    except yaml.YAMLError as e:
        sys.exit(f"error: {e}")
    if errors:
        print("\n".join("error: " + e for e in errors), file=sys.stderr)
        sys.exit(1)
    if args[:1] == ["--esphome"]:
        checked, hidden, errors, notes = compare_esphome(args[1], fields, models)
        for n in notes:
            print("note:", n)
        print(f"{checked} published entities checked, {hidden} internal ones skipped, {len(errors)} errors")
    else:
        outputs = {os.path.join(GEN, name): render(fields, models) for name, render in (
            ("by-register.md", render_by_register), ("by-firmware.md", render_by_firmware), ("HEATMAP.md", render_heatmap),
            ("newer-registers.md", render_newer), ("by-field.md", render_by_field),
            ("fault-codes.md", render_flags), ("settings.md", render_settings), ("behavior.md", render_behavior),
            ("protocol.md", render_protocol), ("batteries.md", render_batteries), ("registers.json", render_json))}
        for name in FILES_YAML:
            outputs[os.path.join(old.TOPICS, name + ".md")], errs = render_doc(name, fields, models)
            errors += errs
        for path, text in outputs.items():
            name = os.path.relpath(path, old.DIR)
            if not args:
                os.makedirs(GEN, exist_ok=True)
                with open(path, "w", encoding="utf-8") as h:
                    h.write(text)
            elif not os.path.exists(path) or open(path, encoding="utf-8").read() != text:
                errors.append(f"{name}: " + ("its generated parts don't match data/. Edit the data, not the table, then"
                                             if name.startswith("topics") else "stale;") + " run make dongle-docs")
        n, errs = compare_docs(models)
        errors += errs
        print(f"{len(FILES_YAML)} topic files, {sum(len(v) for s in SCOPES.values() for v in s.values())} registers on {len(MODELS)} models; "
              f"{n} hand-written limits and fault bits compared, {len(errs)} differ")
    print("\n".join("error: " + e for e in errors), end="\n" if errors else "", file=sys.stderr)
    sys.exit(bool(errors))


if __name__ == "__main__":
    main()
