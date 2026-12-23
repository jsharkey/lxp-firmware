#!/usr/bin/env python3
"""Build the dongle register tables from data.

Reads docs/wiring/ARM-UART5-dongle/data/: fields.yaml (what each field means), models/*.yaml (which
register holds it on each model, with that model's unit, scale, rating, range and linked limits) and
files.yaml (which per-register files have moved to the data). See data/README.md. It writes

  * the field and model tables inside each moved per-register file, in place. The text around them
    is written by hand;
  * generated/: by-register.md, by-field.md, fault-codes.md, settings.md and registers.json (for lxp-esphome).

A file that hasn't moved keeps its hand-written tables, and those stay authoritative.

    python3 tools/dongle_data.py                       # regenerate
    python3 tools/dongle_data.py --check               # check the data, the output and the docs' tables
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
FILES = {"12000XP": "12000xp", "18kPV": "18kpv", "6000XP": "6000xp", "XR 60": "xr60", "GridBOSS": "gridboss"}
ABSENT = {"not_served": "—", "always_0": "always 0", "not_assessed": "not assessed"}
# ratings of a register that has nothing to rate: no code uses it on that model
NOT_RATED = {"unused": "n/a (unused)", "inherited": "n/a (inherited)",
             # for some bits or one byte; a whole register goes under not_served or not_assessed
             "not_served": "n/a (not served)", "not_assessed": "—"}
RATINGS = ["conflict", "low", "medium", "high", "very high"]
FIELD_KEYS = {"name", "description", "topic", "source", "words", "values", "parts", "was", "aka", "signed", "high_first"}
ENTRY_KEYS = {"field", "unit", "scale", "decimals", "screen_decimals", "more_values", "rating", "override", "provisional", "traced",
              "home", "home_note", "unconfirmed", "note", "range", "default", "values", "needs", "since", "older", "byte_order", "when", "flags", "source",
              "screen_wider"}
OLDER_KEYS = {"versions", "unit", "scale", "range", "default"}
# screen: what the inverter's own screen offers; manual: what its manual allows; write: what a Modbus
# write accepts, or one of WRITE_WORDS; parallel: the same once the inverter is set up as parallel; boot: what
# survives a restart; pdf: what the Modbus PDF says; unknown: our docs give the range but don't say whose
# it is. All in raw register values.
RANGE_KEYS = {"screen", "manual", "write", "parallel", "boot", "pdf", "unknown"}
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


def check_setting(where, space, e):
    """Errors in an entry's option codes, and in the keys only a setting has."""
    errors = []
    if not all(isinstance(v, str) for v in {**e.get("values", {}), **e.get("more_values", {})}.values()):
        errors.append(f"{where}: a value isn't text (quote on, off, yes and no)")
    if space != "HR":
        return errors + [f"{where}: {k} is for holding registers" for k in ("range", "default", "needs") if k in e]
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
    if ("since" in e) != ("older" in e) or set(e.get("older") or {}) - OLDER_KEYS:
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
    known = [span(v.split(",")[0] if "-" in v else v) for k, v in e.get("range", {}).items() if k not in ("parallel", "unknown") and v not in WRITE_WORDS]
    return (max(lo for lo, _ in known), min(hi for _, hi in known)) if known else None


def options(f, e):
    """{code: meaning} a control should show on this model. With screen_wider that includes a code that only
    the inverter's own screen can set."""
    values = e.get("values") or {**f.get("values", {}), **e.get("more_values", {})}
    known = [v for k, v in e.get("range", {}).items() if v not in WRITE_WORDS
             and (k == "screen" if e.get("screen_wider") else k not in ("parallel", "unknown"))]
    return {k: v for k, v in values.items() if all(k in codes(r) for r in known)}


FILES_YAML = read_yaml("files.yaml")


def scope_of(lists):
    """{"IR": registers, "HR": registers} of some of files.yaml's register lists."""
    found = set().union(*map(old.reg_numbers, lists))
    return {space: {n for s, n in found if s == space} for space in ("IR", "HR")}


# the registers the data covers on each model
SCOPES = {m: scope_of([r for f, r in FILES_YAML["moved"].items() if m == old.GB or not f.startswith("GB-")] + FILES_YAML["pending"]
                      + (FILES_YAML["pending_gridboss"] if m == old.GB else []))
          for m in MODELS}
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


def load():
    """(fields, {model: file}, errors)."""
    errors = []
    fields = read_yaml("fields.yaml")
    for fid, f in fields.items():
        if not re.fullmatch(r"[A-Za-z]\w*", fid):
            errors.append(f"fields.yaml: {fid}: not usable as an ID")
        if set(f) - FIELD_KEYS or not {"name", "description", "topic", "source"} <= set(f):
            errors.append(f"fields.yaml: {fid}: wrong or missing keys")
        if not all(isinstance(v, str) for v in (f.get("values") or {}).values()):
            errors.append(f"fields.yaml: {fid}: a value isn't text (quote on, off, yes and no)")
        if re.search("|".join(MODELS), f.get("description", "") + f.get("name", "")):
            errors.append(f"fields.yaml: {fid}: names a model (that belongs in models/ or the topic file)")
    models, used_fields = {}, set()
    for m in MODELS:
        name = f"models/{FILES[m]}.yaml"
        data = models[m] = read_yaml(name)
        if data["model"] != m:
            errors.append(f"{name}: model must be {m}")
        errors += check_limits(name, data.get("limits") or {}) + check_renumbered(name, data, fields)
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
    errors += [f"fields.yaml: {fid}: no model uses it" for fid in fields if fid not in used_fields]
    return fields, models, errors


# --- against the current per-register files

def data_facts(fields, models):
    """{(model, space, register, bits): cells} from the data, one row per 16-bit word."""
    out = {}
    for m, data in models.items():
        for space in SCOPE:
            for key, e in entries(data, space):
                regs, b = parse_key(key)
                f = fields[e["field"]]
                n = f.get("words", 1)
                for reg, i in ((r, i) for r in regs for i in range(n)):
                    half = ("high", "low") if f.get("high_first") else ("low", "high")
                    word = "" if n == 1 else f" {half[i][0].upper()}" if n == 2 else f" w{i + 1}"
                    key = (m, space, reg + i, b)
                    while key in out:  # another meaning, by its "when"
                        key += ("or",)
                    out[key] = {
                        "field": f.get("was", e["field"]) + word, **doc_cells(m, space, e, f, half[i] if n == 2 else None),
                        "range": range_facts(e), "tranche": str(data.get("tranche", {}).get(reg, "—")) if space == "HR" else "—",
                        "source": e.get("source", f["source"]), "unconfirmed": bool(e.get("unconfirmed"))}
            for kind in ABSENT:
                for reg in numbers(data, kind, space):
                    out[m, space, reg, None] = kind
    return out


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
    if "unknown" in r:
        out.append(r["unknown"])
    text = "; ".join(out)
    if "default" in e:
        text += f" ({hex(e['default']) if e.get('unit') == 'hex' else e['default']})"
    if "older" in e:
        text += (f"; **before HR 9 high byte 0x{e['since']:02X}: whole {e['older']['unit']}, "
                 f"{range_cell(m, e['older'])}**")
    return text.strip() or "—"


def range_facts(e):
    """A setting's numbers in the shape parse_range gives."""
    out = {k: span(v) for k, v in e.get("range", {}).items()}
    gaps = {v for v in e.get("range", {}).values() if "-" in v and "," in v}
    if gaps:
        out["gaps"] = gaps
    if "default" in e:
        out["default"] = e["default"]
    if "older" in e:
        old_ = e["older"]
        out["older"] = {"unit": old_["unit"], **range_facts(old_)}
    return out


def parse_range(text):
    """The numbers in a "range (default)" cell. A range that doesn't say whose it is goes under "any"."""
    out, text = {}, text.replace("*", "")
    text, _, before = text.partition("; before ")
    whole = re.search(r"whole (\w+),? (.*)", before)
    if whole:
        out["older"] = {"unit": whole[1], **parse_range(whole[2])}
    default = re.search(r"\(`?(0x[0-9A-Fa-f]+|-?\d+)[^()]*\)", text)
    if default:
        out["default"] = int(default[1], 0)
    text = re.sub(r"\([^()]*\)", "", text)
    for word, pattern in (("none", r"read-only|not writable|no write accepted"), ("ignored", "not stored"), ("command", "write-only command")):
        if re.search(pattern, text):
            return {**out, "write": word}
    if "per character" in text:
        return out
    if re.search(r"any (word|value)|no check", text):
        out["any"] = (0, 65535)
    text = re.sub(r"bits \d+-\d+ not \d+|= [\d.]+-[\d.]+ \w+|, or [\d-]+ with .*", "", text)
    def close(found):
        out.setdefault("gaps", set()).add(found[0])
        return f"{found[1]}-{found[2]}"

    text = re.sub(r"(\d+)-\d+(?:, \d+(?:-\d+)?)*, (?:\d+-)?(\d+)(?![-\d]| parallel)", close, text)
    whose = {"H": "screen", "L": "screen", "m": "manual", "M": "write", "k": "boot", "P": "pdf"}
    for who, lo, hi, mode in re.findall(r"(HMI |LCD |manual |Modbus (?:write )?|kept at boot |PDF |)(\d+)-(\d+)( parallel)?", text):
        out["parallel" if mode else whose.get(who[:1], "any")] = (int(lo), int(hi))
    for who, lo, hi in re.findall(r"(HMI |LCD |manual |Modbus |kept at boot |PDF |)(-?\d+)\.\.(-?\d+)", text):  # signed
        out[whose.get(who[:1], "any")] = (int(lo), int(hi))
    return out


def same_range(doc, data):
    """Whether the data has every number the cell has. The data may say more, from the prose."""
    doc, data = dict(doc), dict(data)
    whose = doc.pop("any", None)
    before = doc.pop("older", None)
    if doc.pop("gaps", set()) - data.pop("gaps", set()):
        return False
    return ((whose is None or whose in [data.get(k) for k in ("screen", "write", "boot", "pdf", "unknown")]
             or whose == (0, 1) and data.get("write") == "command")
            and all(data.get(k) == v for k, v in doc.items()) and ("default" in doc) == ("default" in data)
            and (before is None) == ("older" not in data) and (before is None or same_range(before, data["older"])))


NAMELESS = re.compile(r"—|\(unnamed\)|\(blank.*\)")


def row_places(reg, file, seen):
    """(space, [(register, bits)]) one table row stands for. file: the file's name. seen: {register: bits
    of the rows so far on it}, for the rows that say "other", and the "copies" of a repeating block."""
    space, numbers_, every, rest = re.fullmatch(
        r"(?:all )?(?:other )?(?:(IR|HR) )?(\d[\d, /-]*?)((?:\+\d+k(?:, \d+\+\d+k)*)?)((?: [a-z(].*)?)", reg).groups()
    space = space or re.search(r"[IH]R", file)[0]
    regs = sorted(old.expand(numbers_.replace("/", ",")))
    if every:  # "404+6k, 405+6k"
        step = int(re.match(r"\+(\d+)", every)[1])
        starts = regs + [int(x) for x in re.findall(r"(\d+)\+", every)]
        regs = [s + step * k for s in starts for k in range(seen["copies"])]
    if re.match(r"(all )?other ", reg):
        regs = [r for r in regs if r not in seen]
    rest = rest.strip()
    if "byte order unstated" in rest:  # two rows, in an order nobody knows
        return space, [(r, tuple(range(8, 16) if r in seen else range(8))) for r in regs]
    if rest == "other bits":
        return space, [(r, tuple(sorted(set(range(16)) - set().union(*seen[r])))) for r in regs]
    half, bits = re.fullmatch(r"(low|lo|high|hi|)(?: byte)?(?: \(inferred\))? ?(?:(?:bits? |b)([\d, -]+))?", rest).groups()
    bits = parse_bits(bits) if bits else tuple(range(8)) if half else None
    if half[:1] == "h":
        bits = tuple(b + 8 for b in bits)
    return space, [(r, bits) for r in regs]


def row_names(reg, field, count):
    """The field of each of a row's count registers."""
    if NAMELESS.fullmatch(field):
        return ["—"] * count
    if count == 1:
        return [field]
    if count == 2 and (re.search(r"\d/\d", reg) or "L/H pair" in field):
        name = re.sub(r"\*| \(L/H pair.*\)", "", field)
        return [f"{name} L", f"{name} H"]
    m = re.fullmatch(r"(.*)\[(\d+)\.\.(\d+)\](.*)", field) or re.fullmatch(r"(.*?)(\d+)-(\d+)(.*)", field)
    if m and int(m[3]) - int(m[2]) == count - 1:
        return [f"{m[1]}{int(m[2]) + i}{m[4]}" for i in range(count)]
    m = re.fullmatch(r"(.*?)([A-Z]?\d+)/([A-Z]?\d+)(.*)", field)
    if m and count == 2:
        return [m[1] + m[2] + m[4], m[1] + m[3] + m[4]]
    return [field] * count  # one long value, or a copy in each register


def read_docs(scopes=None):
    """({(model, space, register, bits): cells}, rows read, errors) from the per-register files and
    write-order.md: the registers in scopes ({model: {space: registers}}), or all of them."""
    out, tranche, count, errors = {}, old.tranches()[0], 0, []
    for path in sorted(glob.glob(os.path.join(old.DIR, "*R*.md"))):
        name = os.path.basename(path)
        if not re.match(r"(GB-)?[IH]R\d", name):
            continue
        parts = re.split(r"^## (.+)$", open(path, encoding="utf-8").read(), flags=re.M)
        bodies = dict(zip(parts[1::2], parts[2::2]))
        copies = re.search(r"`k` = 0 .*… (\d+)", bodies["Fields"])  # how often a "+6k" block repeats
        rows = old.find_table(bodies["Fields"], old.FIELD_COLS)
        split = None if rows else old.find_table(bodies["Fields"], old.SPLIT_COLS)
        source = {(r[0], r[1]): r[-1] for r in rows or split}
        maybe = {(r[0], r[1], m) for r in split or [] for m, sure in old.parse_models(r[2])[0].items() if not sure}
        for m in MODELS:
            cols = old.GB_COLS if m == old.GB else old.MODEL_COLS.get(name[:2], old.GB_COLS)
            table = old.find_table(bodies.get(m, ""), cols) or []
            seen = {"copies": int(copies[1]) + 1} if copies else {}
            for r in sorted(table, key=lambda r: "other" in r[0]):
                count += 1
                try:
                    space, places = row_places(r[0], name, seen)
                    names = row_names(r[0], r[1], len(places))
                except (AttributeError, KeyError, ValueError):
                    errors.append(f"{name}: {m}: can't read the row {r[0]} | {r[1]}")
                    continue
                for (reg, bits), field in zip(places, names):
                    seen.setdefault(reg, []).append(set(bits or range(16)))
                    if scopes and reg not in scopes[m][space]:
                        continue
                    key = (m, space, reg, bits)
                    if name.startswith("GB-") and not NAMELESS.fullmatch(field):
                        pass  # has an entry, whatever its rating
                    elif bits is None and r[6] == "n/a (not served)" or bits is None and r[6] == "n/a (unused)" and (m == old.GB or space == "IR"):
                        out[key[:3] + (None,)] = "not_served" if "served" in r[6] else "always_0"
                        continue
                    elif bits is None and r[6] == "—":
                        out[key[:3] + (None,)] = "not_assessed"
                        continue
                    while isinstance(out.get(key), dict):  # another meaning, by another setting
                        key += ("or",)
                    steps = tranche.get(reg) if space == "HR" and m != old.GB else None
                    halves = re.fullmatch(r"(.*) low word, (.*) high word", r[6])
                    out[key] = {
                        "field": field, "unit": r[2], "scale": r[3], "decimals": r[4], "traced": r[5],
                        "confidence": halves[1 + (reg != places[0][0])] if halves else r[6], "home": "—" if space == "HR" else "no" if m == old.GB else r[7],
                        "range": parse_range(r[7]) if space == "HR" else {},
                        "tranche": steps[old.MODELS.index(m)] if steps else "—",
                        "source": source[r[0], r[1]], "unconfirmed": (r[0], r[1], m) in maybe}
    # bit rows that cover a register and all say "not served" are one register that isn't served
    parts = {}
    for k in out:
        if k[3] is not None and isinstance(out[k], dict):
            parts.setdefault(k[:3], []).append(k)
    for reg, keys in parts.items():
        if all(out[k]["confidence"] == "n/a (not served)" for k in keys) and set().union(*(k[3] for k in keys)) == set(range(16)):
            for k in keys:
                del out[k]
            out[reg + (None,)] = "not_served"
    # a GridBOSS register no file lists isn't served, or nobody has looked at it yet
    for space, regs in (scopes[old.GB] if scopes else {}).items():
        for reg in regs - {k[2] for k in out if k[:2] == (old.GB, space)}:
            out[old.GB, space, reg, None] = ("not_assessed" if reg in old.expand(old.GB_SERVED[space])
                                             else "not_served")
    return out, count, errors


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
    text = open(glob.glob(os.path.join(old.DIR, "IR060_063*.md"))[0], encoding="utf-8").read()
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
    return out


def compare_flags(models):
    """Errors where the data's flags and those tables rate a bit differently."""
    docs = doc_flags()
    ours = {(m, e["field"], n): v if v == "unused" else v[1] for m in MODELS for _, e in entries(models[m], "IR")
            if e["field"] in ("FaultCode", "WarningCode") for n, v in e.get("flags", {}).items()}
    return [f"{m} {field} bit {n}: the docs rate it {docs.get((m, field, n))}, the data {ours.get((m, field, n))}"
            for m, field, n in sorted(set(docs) | set(ours)) if docs.get((m, field, n)) != ours.get((m, field, n))], len(docs)


def compare_docs(fields, models):
    """(facts compared, errors)."""
    ours, (docs, _, errors) = data_facts(fields, models), read_docs(SCOPES)
    for k in sorted(set(ours) | set(docs), key=str):
        m, space, reg, bits = k[:4]
        label = f"{m} {space} {reg}" + (f" {bits_text(bits)}" if bits else "")
        a, b = docs.get(k), ours.get(k)
        if isinstance(a, dict) and isinstance(b, dict):
            for c in a:
                if (a[c] == b[c] or c == "range" and same_range(a[c], b[c])
                        or c == "field" and a[c] == re.sub(r" (?:[LH]|w\d+)$", "", b[c])):
                    continue
                errors.append(f"{label}: {c}: the docs say {a[c]!r}, the data {b[c]!r}")
        elif a != b:
            errors.append(f"{label}: the docs say {a if a is None or isinstance(a, str) else a['field']}, "
                          f"the data {b if b is None or isinstance(b, str) else b['field']}")
    errors += read_docs()[2]  # every row of every file must be readable, moved or not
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
    return len(docs) + flags + sum(len(g) for m in limits.values() for g in m.values()), errors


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


def render_by_field(fields, models):
    out = ["# By field", "",
           "**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.", "",
           "Where each model keeps a field. **Bold** is rated high or very high there; `?` is unconfirmed.", "",
           "| field | what it is | " + " | ".join(MODELS) + " |", "|" + "---|" * (len(MODELS) + 2)]
    for fid, f in fields.items():
        at = []
        for m in MODELS:
            here = [f"**{s} {k}**" if is_high(e) else f"{s} {k}" + ("?" if e.get("unconfirmed") else "")
                    for s in SCOPE for k, e in entries(models[m], s) if e["field"] == fid]
            at.append(", ".join(here) or "—")
        out.append(f"| `{fid}` | {f['description']} | " + " | ".join(at) + " |")
    return "\n".join(out) + "\n"


def render_flags(fields, models):
    out = ["# Fault and warning codes", "",
           "**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.", "",
           "What each bit of a status word means on each model. **Bold** is rated high or very high there; the others show their rating.",
           "A `·` is a bit that model doesn't use, or uses only as a placeholder. The evidence is in",
           "[`IR060_063`](../IR060_063-FaultCode_WarningCode.md)."]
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
           "its manual allows, *write* what a Modbus write accepts. *Boot* is what survives a restart, and *pdf* what the Modbus PDF says. A control should offer the strictest. *Order* is the tranche in [`write-order.md`](../write-order.md)."]

    def limits(e):
        r = e.get("range", {})
        write = (WRITE_WORDS.get(r.get("write")) or r.get("write") or (f"{r['unknown']}?" if "unknown" in r else "—")) + (
            f" ({r['parallel']} in parallel)" if "parallel" in r else "")
        return [f"{e['scale']} {e['unit']}" if {"scale", "unit"} <= set(e) and e["unit"] not in ("enum", "hex") else e.get("unit", "—").replace("enum", "option"),
                r.get("screen", "—"), r.get("manual", "—"), write + "".join(f"; {k} {r[k]}" for k in ("boot", "pdf") if k in r),
                hex(e["default"]) if e.get("unit") == "hex" and "default" in e else str(e.get("default", "—"))]

    for reg in sorted(SCOPE["HR"]):
        keys = {(k, e["field"]): None for m in MODELS for k, e in entries(models[m], "HR") if parse_key(k)[0][0] == reg}
        for key, fid in keys:
            here = {m: e for m in MODELS for k, e in entries(models[m], "HR") if (k, e["field"]) == (key, fid)}
            out += ["", f"## HR {key}: {fields[fid]['name']}", "", f"`{fid}`. {fields[fid]['description']}", "",
                    "| model | unit | screen | manual | write | default | rating | order | notes |", "|" + "---|" * 9]
            for m, e in here.items():
                notes = [f"Needs {e['needs']}."] if "needs" in e else []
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


# --- the tables inside a moved per-register file

EDIT_NOTE = "<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->"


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
    """{section: table} of one moved file. body: {section: text}, to see whether it has a GridBOSS section."""
    here = [old.GB] if name.startswith("GB-") else MODELS if old.GB in body else old.MODELS
    held, out = scope_of([FILES_YAML["moved"][name]]), {}
    for space in sorted(held, key=lambda s: s not in name):  # the space the file is named after comes first
        if held[space]:
            for section, rows in space_rows(space, held[space], here, fields, models).items():
                out.setdefault(section, rows[:1]).extend(rows[1:])
    return {k: "\n".join(["| " + " | ".join(v[0]) + " |", "|" + "---|" * len(v[0])]
                         + ["| " + " | ".join(c.replace("|", "\\|") for c in row) + " |" for row in v[1:]])
            for k, v in out.items()}


def space_rows(space, regs, here, fields, models):
    """{section: [header, row, ...]} for the registers of one space in a moved file."""
    rows = {}  # (first register, bits, key, field) -> {model: entry}
    for m in here:
        for key, e in entries(models[m], space):
            at, bits = parse_key(key)
            if at[0] in regs:
                rows.setdefault((at[0], bits or (), str(key), e["field"]), {})[m] = e
    order = sorted(rows, key=lambda k: (k[0], k[1], min(here.index(m) for m in rows[k])))

    def covers(row):
        return {r + i for r in parse_key(row[2])[0] for i in range(fields[row[3]].get("words", 1))}

    # a model that doesn't use a register is listed on the rows of the first model that does
    unused = {}
    for m in here:
        for kind in ABSENT:
            for reg in numbers(models[m], kind, space) & regs:
                on = [r for r in order if reg in covers(r)]
                first = next((x for x in here for r in on if x in rows[r]), None)
                for r in on:
                    if first in rows[r]:
                        unused.setdefault(r, {})[m] = {"not_served": "n/a (not served)", "always_0": "n/a (unused)",
                                                       "not_assessed": "—"}[kind]
    label = {r: [reg_cell(space, r[2], fields[r[3]].get("words", 1), fields[r[3]].get("high_first")), fields[r[3]].get("was", r[3])] for r in order}
    inverters = [m for m in here if m != old.GB]
    on = {r: [m for m in inverters if m in rows[r] or m in unused.get(r, {})] for r in order}
    # registers no model uses get rows of their own, without a field
    served = set().union(*map(covers, order))
    groups = {}  # why each model doesn't use them -> registers
    for reg in regs - served:
        groups.setdefault(tuple(next((k for k in ABSENT if reg in numbers(models[m], k, space)), "not_served") for m in here), set()).add(reg)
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
                    f"Refused unless {e['needs']} is set." if "needs" in e else "", e.get("note", "")) if x))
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
        rest = [m for m in here if why[m] != "not_served"]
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
                    "no" if last == "home" else "—"] for run, why in empty]
    return out


def render_doc(name, fields, models):
    """(the file's text with its tables regenerated, errors)."""
    text = open(os.path.join(old.DIR, name), encoding="utf-8").read()
    parts = re.split(r"(^## .+\n)", text, flags=re.M)
    at = {h[3:].strip(): i + 1 for i, h in enumerate(parts) if h.startswith("## ")}
    errors = []
    for section, table in doc_tables(name, fields, models, at).items():
        kinds = ([old.FIELD_COLS, old.SPLIT_COLS] if section == "Fields" else [old.GB_COLS, old.MODEL_COLS["IR"]])
        lines = parts[at[section]].split("\n")
        start = next((i for i, l in enumerate(lines) if l.startswith("|")
                      and [c.lower() for c in old.split_row(l)] in kinds), None)
        if start is None:
            errors.append(f"{name}: '## {section}' has no table to replace")
            continue
        end = next((i for i in range(start, len(lines)) if not lines[i].startswith("|")), len(lines))
        if lines[start - 1] == EDIT_NOTE:
            start -= 1
        parts[at[section]] = "\n".join(lines[:start] + [EDIT_NOTE] + table.split("\n") + lines[end:])
    return "".join(parts), errors


def render_json(fields, models):
    out = {"fields": fields, "models": {}}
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
                regs.append(r)
        out["models"][m] = {"firmware": data["firmware"], "registers": regs, "limits": data.get("limits", {})}
        if "renumbered" in data:
            out["models"][m]["renumbered"] = data["renumbered"]
    return json.dumps(out, indent=1, ensure_ascii=False) + "\n"


# --- against lxp-esphome

class Esphome(yaml.SafeLoader):
    """Reads ESPHome YAML for its plain values; !include, !lambda and the rest become None."""


Esphome.add_multi_constructor("!", lambda loader, suffix, node: None)


def check_number(item, e, value, subs):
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
    elif round(1 / value(item.get("multiply", 1)), 6) != scale:
        out.append(f"multiply {value(item.get('multiply', 1))}, the data's scale is {scale}")
    if "decimals" in e and value(item["step"]) != round(10 ** -e["decimals"], 6):
        out.append(f"step {value(item['step'])}, the data has {e['decimals']} decimals")
    want = [round(v * scale, 6) for v in offer(e) or ()]
    if want and [value(item["min_value"]), value(item["max_value"])] != want:
        out.append(f"range {value(item['min_value'])}-{value(item['max_value'])}, the data says {want[0]}-{want[1]}")
    return out


def compare_esphome(root, fields, models):
    """(checked, internal, errors, notes)."""
    def read(path):
        with open(path, encoding="utf-8") as h:
            return yaml.load(h, Esphome) or {}

    shared = {os.path.basename(p): read(p) for p in sorted(glob.glob(os.path.join(root, "common", "*.yaml")))}
    checked, hidden, errors, notes = 0, 0, [], []
    for m in ("12000XP", "18kPV", "6000XP"):
        d = os.path.join(root, FILES[m])
        top = read(os.path.join(d, f"{FILES[m]}.yaml"))
        subs = {k: v for doc in shared.values() for k, v in (doc.get("substitutions") or {}).items()}
        subs.update(top["substitutions"])
        docs = {n: doc for n, doc in shared.items()
                if n != "ac_first.yaml" or subs["supports_ac_first"]}  # core.yaml's condition
        docs.update({f"{FILES[m]}{s}.yaml": read(os.path.join(d, f"{FILES[m]}{s}.yaml")) for s in ("_ir", "_hr")})

        def value(v):
            t = re.fullmatch(r"\$\{(not )?(\w+)\}", v) if isinstance(v, str) else None
            return v if not t else (not subs[t[2]]) if t[1] else subs[t[2]]

        published = set()
        for name, doc in docs.items():
            for section, items in doc.items():
                for item in items if isinstance(items, list) else []:
                    if not isinstance(item, dict) or item.get("platform") != "modbus_controller":
                        continue
                    space = "HR" if item["modbus_controller_id"].endswith("_hold") else "IR"
                    if value(item["address"]) not in SCOPES[m][space]:
                        continue
                    reg, eid, mask = value(item["address"]), item["id"], item.get("bitmask")
                    if section == "select":  # it has no bitmask: the lambda masks
                        found = re.search(r"switch \(+x & (0x\w+)", item.get("lambda", ""))
                        mask = int(found[1], 16) if found else None
                    where = f"{m}: {name}: {eid} ({space} {reg})"
                    eid = eid.removesuffix("_human")  # the same field, as text
                    if value(item.get("internal", False)):
                        hidden += 1
                        continue
                    checked += 1
                    hit = want = None
                    for key, e in entries(models[m], space):
                        regs, b = parse_key(key)
                        f = fields[e["field"]]
                        part = (f.get("parts") or {}).get(eid)
                        if reg in regs and (eid in (e["field"], f.get("aka")) or part):
                            hit, want = e, parse_bits(part["bits"]) if part else b
                    if not hit:
                        errors.append(f"{where}: the data has no such field at that register")
                        continue
                    published.add((space, hit["field"]))
                    if not is_high(hit):
                        errors.append(f"{where}: published, but rated {rating_text(hit)}")
                    want = sum(1 << n for n in want) if want else None
                    if mask != want:
                        errors.append(f"{where}: bitmask {mask}, the data says {want}")
                    names = re.search(r"NAMES\[32\] = \{(.*?)\};", item.get("lambda") or "", re.S)
                    if names or "flags" in hit and item["id"].endswith("_human"):
                        got = [x.strip('"') for x in re.findall(r'nullptr|"[^"]*"', names[1])] if names else []
                        for n, v in enumerate(hit.get("flags", {}).get(n, "unused") for n in range(32)):
                            want_ = v[0] if v != "unused" and is_high({"rating": v[1]}) else "nullptr"
                            if got[n:n + 1] != [want_]:
                                errors.append(f"{where}: bit {n}: {got[n:n + 1]}, the data says {want_}")
                    if section == "number":
                        errors += [f"{where}: {x}" for x in check_number(item, hit, value, subs)]
                    if section == "select":
                        offers = options(fields[hit["field"]], hit)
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
                            "words": fields[hit["field"]].get("words", 1), "signed": fields[hit["field"]].get("signed", False)}
                    if data["unit"] in ("raw", "enum", "count", "bits"):
                        data["unit"] = None
                    errors += [f"{where}: {c} {got[c]}, the data says {data[c]}" for c in got
                               if got[c] != data[c] and (c != "decimals" or data[c] is not None)]
        notes += [f"{m}: {s} {k} {e['field']} is rated {rating_text(e)} but isn't published"
                  for s in SCOPE for k, e in entries(models[m], s) if is_high(e) and (s, e["field"]) not in published]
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
            ("by-register.md", render_by_register), ("by-field.md", render_by_field),
            ("fault-codes.md", render_flags), ("settings.md", render_settings), ("registers.json", render_json))}
        for name in FILES_YAML["moved"]:
            outputs[os.path.join(old.DIR, name)], errs = render_doc(name, fields, models)
            errors += errs
        for path, text in outputs.items():
            name = os.path.relpath(path, old.DIR)
            if not args:
                os.makedirs(GEN, exist_ok=True)
                with open(path, "w", encoding="utf-8") as h:
                    h.write(text)
            elif not os.path.exists(path) or open(path, encoding="utf-8").read() != text:
                errors.append(f"{name}: " + ("its tables don't match data/. Edit the data, not the table, then"
                                             if name in FILES_YAML["moved"] else "stale;") + " run make dongle-docs")
        n, errs = compare_docs(fields, models)
        errors += errs
        print(f"{n} facts in the per-register files compared, {len(errs)} differ; "
              f"{len(FILES_YAML['moved'])} files have moved to data/")
    print("\n".join("error: " + e for e in errors), end="\n" if errors else "", file=sys.stderr)
    sys.exit(bool(errors))


if __name__ == "__main__":
    main()
