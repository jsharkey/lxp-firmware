#!/usr/bin/env python3
"""TRIAL: build the dongle register tables from data instead of from the prose files.

Reads docs/wiring/ARM-UART5-dongle/trial/fields.yaml (what each field means) and trial/models/*.yaml
(which register holds it on each model, with that model's unit, scale and rating), and writes
trial/generated/: by-register.md, by-field.md, settings.md and registers.json. See trial/README.md. The
per-register files stay authoritative, and --check fails if the trial data disagrees with them.

    python3 tools/dongle_data.py                       # regenerate
    python3 tools/dongle_data.py --check               # check the data, the output and the current docs
    python3 tools/dongle_data.py --esphome ../lxp-esphome   # compare an lxp-esphome checkout

Needs PyYAML. Read-only apart from trial/generated/.
"""
import glob
import json
import os
import re
import sys

import yaml

import dongle_fields as old

TRIAL = os.path.join(old.DIR, "trial")
GEN = os.path.join(TRIAL, "generated")
MODELS = old.MODELS + [old.GB]
FILES = {"12000XP": "12000xp", "18kPV": "18kpv", "6000XP": "6000xp", "XR 60": "xr60", "GridBOSS": "gridboss"}
SCOPE = {"IR": old.expand("121-126, 140-152, 193-194"), "HR": {103, 120, 176}}
ABSENT = {"not_served": "—", "always_0": "always 0", "not_assessed": "not assessed"}
RATINGS = ["low", "medium", "high", "very high"]
FIELD_KEYS = {"name", "description", "topic", "source", "words", "values", "parts", "was"}
ENTRY_KEYS = {"field", "unit", "scale", "decimals", "screen_decimals", "rating", "override", "traced",
              "home", "home_note", "unconfirmed", "note", "range", "default", "values", "needs", "since", "older"}
OLDER_KEYS = {"versions", "unit", "scale", "range", "default"}
# screen: what the inverter's own screen offers; manual: what its manual allows; write: what a Modbus write accepts; parallel: the
# same once the inverter is set up as parallel. All in raw register values.
RANGE_KEYS = {"screen", "manual", "write", "parallel"}
# Where the trial data says something else than the table, on purpose: (model, register) -> (table, data)
KNOWN = {
    # The file's own "Why these ratings" says the unit is only medium; the table cell leaves that out.
    ("18kPV", "IR", 142): ("high", "high name, medium unit"),
    ("18kPV", "IR", 143): ("high", "high name, medium unit"),
}


class Loader(yaml.SafeLoader):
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


def parse_bits(text):
    """(low, high) from "b8", "b0-3", "8-15" or 8."""
    lo, _, hi = str(text).lstrip("b").partition("-")
    return int(lo), int(hi or lo)


def parse_key(key):
    """(register, (low bit, high bit) or None) from 144 or "144 b0-3"."""
    reg, _, bits = str(key).partition(" ")
    return int(reg), parse_bits(bits) if bits else None


def numbers(data, kind, space):
    """The registers in a model's not_served or always_0."""
    return old.expand(str(data.get(kind, {}).get(space, "")))


def rating_text(e):
    """The confidence cell the prose tables use."""
    if e.get("override"):
        return f"{e['override']} (user override)"
    r = e["rating"]
    if r == "unused":
        return "n/a (unused)"
    return ", ".join(f"{v} {k}" for k, v in r.items()) if isinstance(r, dict) else r


def is_high(e):
    """Whether every rated attribute is high or very high, after any override."""
    r = e.get("override") or e["rating"]
    return r != "unused" and all(RATINGS.index(v) >= 2 for v in (r.values() if isinstance(r, dict) else [r]))


def span(text):
    """(low, high) from "0-255"."""
    lo, hi = str(text).split("-")
    return int(lo), int(hi)


def check_setting(where, space, e):
    """Errors in the keys only a setting has."""
    errors = []
    if space != "HR":
        return [f"{where}: {k} is for holding registers" for k in ("range", "default", "needs") if k in e]
    for what, part in (("", e), ("older: ", e.get("older") or {})):
        r = part.get("range", {})
        if set(r) - RANGE_KEYS or not all(re.fullmatch(r"\d+-\d+", str(v)) for v in r.values()):
            errors.append(f"{where}: {what}bad range")
        elif "screen" in r and "write" in r and not (span(r["write"])[0] <= span(r["screen"])[0]
                                                     and span(r["screen"])[1] <= span(r["write"])[1]):
            errors.append(f"{where}: {what}the screen offers more than a write accepts")
    if not all(isinstance(v, str) for v in (e.get("values") or {}).values()):
        errors.append(f"{where}: a value isn't text (quote on, off, yes and no)")
    if ("since" in e) != ("older" in e) or set(e.get("older") or {}) - OLDER_KEYS:
        errors.append(f"{where}: since and older go together, with older's keys from {', '.join(sorted(OLDER_KEYS))}")
    if "older" in e and any(int(v, 16) >= e["since"] for v in re.findall(r"0x\w+", str(e["older"]["versions"]))):
        errors.append(f"{where}: an older version isn't older than since")
    return errors


def offer(e):
    """(low, high) a control should offer: the strictest of screen, manual and write. None if none is known."""
    known = [span(v) for k, v in e.get("range", {}).items() if k != "parallel"]
    return (max(lo for lo, _ in known), min(hi for _, hi in known)) if known else None


def options(f, e):
    """{code: meaning} a control should offer on this model."""
    values = e.get("values") or f.get("values") or {}
    lo, hi = offer(e) or (0, 65535)
    return {k: v for k, v in values.items() if lo <= k <= hi}


def load():
    """(fields, {model: file}, errors)."""
    errors = []
    with open(os.path.join(TRIAL, "fields.yaml"), encoding="utf-8") as h:
        fields = yaml.load(h, Loader)
    for fid, f in fields.items():
        if not re.fullmatch(r"[A-Za-z]\w*", fid):
            errors.append(f"fields.yaml: {fid}: not usable as an ID")
        if set(f) - FIELD_KEYS or not {"name", "description", "topic", "source"} <= set(f):
            errors.append(f"fields.yaml: {fid}: wrong or missing keys")
        if not all(isinstance(v, str) for v in (f.get("values") or {}).values()):
            errors.append(f"fields.yaml: {fid}: a value isn't text (quote on, off, yes and no)")
        if re.search("|".join(MODELS), f.get("description", "") + f.get("name", "")):
            errors.append(f"fields.yaml: {fid}: names a model (that belongs in models/ or the topic file)")
    models = {}
    for m in MODELS:
        name = f"models/{FILES[m]}.yaml"
        with open(os.path.join(TRIAL, name), encoding="utf-8") as h:
            data = models[m] = yaml.load(h, Loader)
        if data["model"] != m:
            errors.append(f"{name}: model must be {m}")
        for space, scope in SCOPE.items():
            words, bits = {}, {}
            for key, e in (data.get(space) or {}).items():
                reg, b = parse_key(key)
                where = f"{name}: {space} {key}"
                f = fields.get(e.get("field"))
                if f is None:
                    errors.append(f"{where}: no such field: {e.get('field')}")
                    continue
                if set(e) - ENTRY_KEYS:
                    errors.append(f"{where}: unknown keys: {', '.join(sorted(set(e) - ENTRY_KEYS))}")
                r = e.get("rating")
                if r != "unused" and not all(v in RATINGS for v in (r.values() if isinstance(r, dict) else [r])):
                    errors.append(f"{where}: bad rating")
                    continue
                if e.get("override", "low") not in RATINGS:
                    errors.append(f"{where}: bad override")
                errors += check_setting(where, space, e)
                if e.get("unconfirmed") and r != "low":
                    errors.append(f"{where}: unconfirmed, so it must be rated low")
                # one meaning per word and per bit; bits may name part of a word that has its own entry
                spots = ([(bits, (reg, n)) for n in range(b[0], b[1] + 1)] if b
                         else [(words, reg + n) for n in range(f.get("words", 1))])
                for used, spot in spots:
                    if spot in used:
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
            if space == "HR" and set(data.get("tranche", {})) != held:
                errors.append(f"{name}: tranche must list every holding register in use, and no other")
    return fields, models, errors


# --- against the current per-register files

def data_facts(fields, models):
    """{(model, space, register, bits): cells} from the trial data, one row per 16-bit word."""
    out = {}
    for m, data in models.items():
        for space in SCOPE:
            for key, e in (data.get(space) or {}).items():
                reg, b = parse_key(key)
                f = fields[e["field"]]
                n = f.get("words", 1)
                dec = str(e.get("decimals", "—"))
                if "screen_decimals" in e:
                    dec += f" ({'HMI' if m == '12000XP' else 'LCD'} shows {e['screen_decimals']})"
                traced = e.get("traced", False)
                home = (f"yes ({e['home']})" if "home" in e
                        else f"no ({e['home_note']})" if "home_note" in e else "no")
                for i in range(n):
                    name = f.get("was", e["field"]) + (" " + "LH"[i] if n == 2 else "")
                    out[m, space, reg + i, b] = {
                        "field": name, "unit": e.get("unit", "—"), "scale": str(e.get("scale", "—")),
                        "decimals": dec, "traced": "no" if not traced else "yes" if traced is True
                        else f"yes ({traced})", "confidence": rating_text(e),
                        "home": home if space == "IR" else "—",
                        "range": range_facts(e), "tranche": str(data.get("tranche", {}).get(reg, "—")),
                        "source": f["source"], "unconfirmed": bool(e.get("unconfirmed"))}
            for kind in ABSENT:
                for reg in numbers(data, kind, space):
                    out[m, space, reg, None] = kind
    return out


def range_facts(e):
    """A setting's numbers in the shape parse_range gives."""
    out = {k: span(v) for k, v in e.get("range", {}).items()}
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
    if before:
        out["older"] = {"unit": re.search(r"whole (\w+)", before)[1], **parse_range(before.split("whole ")[1][1:])}
    default = re.search(r"\((\d+)[^()]*\)", text)
    if default:
        out["default"] = int(default[1])
    text = re.sub(r"\([^()]*\)", "", text)
    if re.search(r"any (word|value)", text):
        out["any"] = (0, 65535)
    for who, lo, hi, mode in re.findall(r"(HMI |LCD |Modbus (?:write )?|)(\d+)-(\d+)( parallel)?", text):
        key = "parallel" if mode else {"H": "screen", "L": "screen", "M": "write"}.get(who[:1], "any")
        out[key] = (int(lo), int(hi))
    return out


def same_range(doc, data):
    """Whether the data has every number the cell has. The data may say more, from the prose."""
    doc, data = dict(doc), dict(data)
    whose = doc.pop("any", None)
    before = doc.pop("older", None)
    return ((whose is None or whose in (data.get("screen"), data.get("write")))
            and all(data.get(k) == v for k, v in doc.items()) and ("default" in doc) == ("default" in data)
            and (before is None) == ("older" not in data) and (before is None or same_range(before, data["older"])))


def split_old(reg, field):
    """[(register, bits, field)] of one table row: a range, an L/H pair or a bit group."""
    space, nums, bits = re.fullmatch(r"(IR|HR) ([\d/-]+)(?: (?:bits? |b)([\d-]+))?", reg).groups()
    regs = sorted(old.expand(nums.replace("/", ",")))
    if len(regs) == 1:
        return space, [(regs[0], parse_bits(bits) if bits else None, field)]
    if "/" in nums:
        return space, [(r, None, f"{field} {'LH'[i]}") for i, r in enumerate(regs)]
    stem, lo, hi = re.fullmatch(r"(.*?)(\d+)-(\d+)", field).groups()
    if int(hi) - int(lo) != len(regs) - 1:
        raise ValueError(f"{reg} {field}: the ranges don't match")
    return space, [(r, None, f"{stem}{int(lo) + i}") for i, r in enumerate(regs)]


def doc_facts():
    """The same facts, read from the per-register files and write-order.md."""
    out, tranche = {}, old.tranches()[0]
    for path in sorted(glob.glob(os.path.join(old.DIR, "*R*.md"))):
        name = os.path.basename(path)
        if not re.match(r"(GB-)?[IH]R\d", name):
            continue
        text = open(path, encoding="utf-8").read()
        parts = re.split(r"^## (.+)$", text, flags=re.M)
        bodies = dict(zip(parts[1::2], parts[2::2]))
        rows = old.find_table(bodies["Fields"], old.FIELD_COLS)
        split = None if rows else old.find_table(bodies["Fields"], old.SPLIT_COLS)
        source = {(r[0], r[1]): r[-1] for r in rows or split}
        maybe = {(r[0], r[1], m) for r in split or [] for m, sure in old.parse_models(r[2])[0].items() if not sure}
        for m in MODELS:
            cols = old.GB_COLS if m == old.GB else old.MODEL_COLS.get(name[:2], old.GB_COLS)
            for r in old.find_table(bodies.get(m, ""), cols) or []:
                if not old.reg_numbers(r[0]) & {(s, n) for s in SCOPE for n in SCOPE[s]}:
                    continue
                space, words = split_old(r[0], r[1])
                for reg, bits, field in words:
                    if reg not in SCOPE[space]:
                        continue
                    if r[6] == "n/a (not served)" or r[6] == "n/a (unused)" and m == old.GB:
                        out[m, space, reg, bits] = "not_served" if "served" in r[6] else "always_0"
                        continue
                    out[m, space, reg, bits] = {
                        "field": field, "unit": r[2], "scale": r[3], "decimals": r[4], "traced": r[5],
                        "confidence": r[6], "home": "—" if space == "HR" else "no" if m == old.GB else r[7],
                        "range": parse_range(r[7]) if space == "HR" else {},
                        "tranche": tranche[reg][old.MODELS.index(m)] if space == "HR" and m != old.GB else "—",
                        "source": source[r[0], r[1]], "unconfirmed": (r[0], r[1], m) in maybe}
    # a GridBOSS register no file lists isn't served, or nobody has looked at it yet
    for space, scope in SCOPE.items():
        for reg in scope - {k[2] for k in out if k[:2] == (old.GB, space)}:
            out[old.GB, space, reg, None] = ("not_assessed" if reg in old.expand(old.GB_SERVED[space])
                                             else "not_served")
    return out


def compare_docs(fields, models):
    """(rows compared, errors)."""
    ours, docs, errors, used = data_facts(fields, models), doc_facts(), [], set()
    for k in sorted(set(ours) | set(docs), key=str):
        m, space, reg, bits = k
        label = f"{m} {space} {reg}" + (f" b{bits[0]}-{bits[1]}" if bits else "")
        a, b = docs.get(k), ours.get(k)
        if isinstance(a, dict) and isinstance(b, dict):
            for c in a:
                if a[c] == b[c] or c == "range" and same_range(a[c], b[c]):
                    continue
                if c == "confidence" and KNOWN.get(k[:3]) == (a[c], b[c]):
                    used.add(k[:3])
                    continue
                errors.append(f"{label}: {c}: the docs say {a[c]!r}, the data {b[c]!r}")
        elif a != b:
            errors.append(f"{label}: the docs say {a if a is None or isinstance(a, str) else a['field']}, "
                          f"the data {b if b is None or isinstance(b, str) else b['field']}")
    errors += [f"KNOWN: {' '.join(map(str, k))} no longer differs that way; remove it" for k in KNOWN if k not in used]
    return len(docs), errors


# --- output

def cell(fields, data, space, reg):
    """What one model holds in one register, for by-register.md: (text, the meanings in it)."""
    for kind, text in ABSENT.items():
        if reg in numbers(data, kind, space):
            return text, None
    texts, ids = [], []
    for key, e in (data.get(space) or {}).items():
        r, b = parse_key(key)
        n = fields[e["field"]].get("words", 1)
        if not r <= reg < r + n:
            continue
        what = f"`{e['field']}`" + (" low word" if n == 2 and reg == r else " high word" if n == 2 else "")
        if b:
            what = f"b{b[0]}{f'-{b[1]}' if b[1] > b[0] else ''} {what}"
        if e.get("unconfirmed"):
            what += " (unconfirmed)"
        unit = e.get("unit", "")
        if unit in ("enum", "bool"):
            unit = ""
        if "scale" in e and unit not in ("raw", "bits", "code"):
            unit = f"{e['scale']} {unit}"
        texts.append(", ".join(x for x in (what, unit, rating_text(e)) if x))
        ids.append((e["field"], bool(e.get("unconfirmed"))))
    return "<br>".join(texts), frozenset(ids)


def render_by_register(fields, models):
    head = ["# By register", "",
            "**Generated** by [`tools/dongle_data.py`](../../../../../tools/dongle_data.py). Do not edit by hand.", "",
            "What each number holds on each model. ⚠️ marks a number that means different things; an unconfirmed name",
            "doesn't count. 📏 marks the same field with another unit, scale or",
            "codes on some model or firmware. A `—` isn't served.", "",
            "| reg | | " + " | ".join(MODELS) + " |", "|" + "---|" * (len(MODELS) + 2)]
    for space, scope in SCOPE.items():
        for reg in sorted(scope):
            cells = [cell(fields, models[m], space, reg) for m in MODELS]
            here = [e for m in MODELS for k, e in (models[m].get(space) or {}).items() if parse_key(k)[0] == reg]
            units = {(e["unit"], e["scale"]) for e in here if e.get("scale") and not e.get("unconfirmed")}
            differs = len(units) > 1 or any("older" in e or "values" in e for e in here)
            sure = {frozenset(i for i, maybe in ids if not maybe) for _, ids in cells if ids}
            clash = len(sure - {frozenset()}) > 1
            head.append(f"| {space} {reg} | {'⚠️' if clash else '📏' if differs else ''} | " + " | ".join(t for t, _ in cells) + " |")
    return "\n".join(head) + "\n"


def render_by_field(fields, models):
    out = ["# By field", "",
           "**Generated** by [`tools/dongle_data.py`](../../../../../tools/dongle_data.py). Do not edit by hand.", "",
           "Where each model keeps a field. **Bold** is rated high or very high there; `?` is unconfirmed.", "",
           "| field | what it is | " + " | ".join(MODELS) + " |", "|" + "---|" * (len(MODELS) + 2)]
    for fid, f in fields.items():
        at = []
        for m in MODELS:
            here = [f"**{s} {k}**" if is_high(e) else f"{s} {k}" + ("?" if e.get("unconfirmed") else "")
                    for s in SCOPE for k, e in (models[m].get(s) or {}).items() if e["field"] == fid]
            at.append(", ".join(here) or "—")
        out.append(f"| `{fid}` | {f['description']} | " + " | ".join(at) + " |")
    return "\n".join(out) + "\n"


def render_settings(fields, models):
    out = ["# Settings", "",
           "**Generated** by [`tools/dongle_data.py`](../../../../../tools/dongle_data.py). Do not edit by hand.", "",
           "Ranges and defaults are raw register values. *Screen* is what the inverter's own screen offers, *manual* what",
           "its manual allows, *write* what a Modbus write accepts. A control should offer the strictest of the three. *Order* is the tranche in [`write-order.md`](../../write-order.md)."]

    def limits(e):
        r = e.get("range", {})
        write = r.get("write", "—") + (f" ({r['parallel']} in parallel)" if "parallel" in r else "")
        return [f"{e['scale']} {e['unit']}" if "scale" in e else e.get("unit", "—").replace("enum", "option"),
                r.get("screen", "—"), r.get("manual", "—"), write, str(e.get("default", "—"))]

    for reg in sorted(SCOPE["HR"]):
        keys = {k: None for m in MODELS for k in (models[m].get("HR") or {}) if parse_key(k)[0] == reg}
        for key in keys:
            here = {m: models[m]["HR"][key] for m in MODELS if key in (models[m].get("HR") or {})}
            fid = next(iter(here.values()))["field"]
            out += ["", f"## HR {key}: {fields[fid]['name']}", "", f"`{fid}`. {fields[fid]['description']}", "",
                    "| model | unit | screen | manual | write | default | rating | order | notes |", "|" + "---|" * 9]
            for m, e in here.items():
                notes = [f"Needs {e['needs']}."] if "needs" in e else []
                notes += [e["note"]] if "note" in e else []
                since = f" from HR 9 high = 0x{e['since']:02X}" if "since" in e else ""
                out.append("| " + " | ".join([m + since] + limits(e) + [rating_text(e), str(models[m]["tranche"][reg]),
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
    return "\n".join(out) + "\n"


def render_json(fields, models):
    out = {"fields": fields, "models": {}}
    for m, data in models.items():
        regs = []
        for space in SCOPE:
            for key, e in (data.get(space) or {}).items():
                reg, b = parse_key(key)
                r = {"space": space, "register": reg, "words": fields[e["field"]].get("words", 1)}
                if b:
                    r["mask"] = sum(1 << n for n in range(b[0], b[1] + 1))
                r.update(e)
                r["high"] = is_high(e)
                if space == "HR":
                    r["tranche"] = data["tranche"][reg]
                    r.pop("values", None)
                    if offer(e):
                        r["offer"] = offer(e)
                    if options(fields[e["field"]], e):
                        r["options"] = options(fields[e["field"]], e)
                regs.append(r)
        out["models"][m] = {"firmware": data["firmware"], "registers": regs}
    return json.dumps(out, indent=1, ensure_ascii=False) + "\n"


# --- against lxp-esphome

class Esphome(yaml.SafeLoader):
    """Reads ESPHome YAML for its plain values; !include, !lambda and the rest become None."""


Esphome.add_multi_constructor("!", lambda loader, suffix, node: None)


def check_number(item, e, value, subs):
    """What a number entity gets wrong about its register."""
    out, scale = [], e.get("scale", 1)
    if item.get("unit_of_measurement") != e.get("unit"):
        out.append(f"unit {item.get('unit_of_measurement')}, the data says {e.get('unit')}")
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
                    if value(item["address"]) not in SCOPE[space]:
                        continue
                    reg, eid, mask = value(item["address"]), item["id"], item.get("bitmask")
                    if section == "select":  # it has no bitmask: the lambda masks
                        found = re.search(r"x & (0x\w+)", item.get("lambda", ""))
                        mask = int(found[1], 16) if found else None
                    where = f"{m}: {name}: {eid} ({space} {reg})"
                    if value(item.get("internal", False)):
                        hidden += 1
                        continue
                    checked += 1
                    hit = want = None
                    for key, e in models[m][space].items():
                        r, b = parse_key(key)
                        part = (fields[e["field"]].get("parts") or {}).get(eid)
                        if r == reg and (e["field"] == eid or part):
                            hit, want = e, parse_bits(part["bits"]) if part else b
                    if not hit:
                        errors.append(f"{where}: the data has no such field at that register")
                        continue
                    published.add((space, hit["field"]))
                    if not is_high(hit):
                        errors.append(f"{where}: published, but rated {rating_text(hit)}")
                    want = sum(1 << n for n in range(want[0], want[1] + 1)) if want else None
                    if mask != want:
                        errors.append(f"{where}: bitmask {mask}, the data says {want}")
                    if section == "number":
                        errors += [f"{where}: {x}" for x in check_number(item, hit, value, subs)]
                    if section == "select":
                        offers = set(options(fields[hit["field"]], hit))
                        if set(item["optionsmap"].values()) != offers:
                            errors.append(f"{where}: options {sorted(item['optionsmap'].values())}, "
                                          f"the data says {sorted(offers)}")
                    if section != "sensor":
                        continue
                    got = {"unit": item.get("unit_of_measurement"), "decimals": item.get("accuracy_decimals"),
                           "scale": next((f["multiply"] for f in item.get("filters") or []
                                          if isinstance(f, dict) and "multiply" in f), 1),
                           "words": 2 if "DWORD" in item.get("value_type", "") else 1}
                    data = {"unit": hit.get("unit"), "decimals": hit.get("decimals"), "scale": hit.get("scale", 1),
                            "words": fields[hit["field"]].get("words", 1)}
                    if data["unit"] == "raw":
                        data["unit"] = None
                    errors += [f"{where}: {c} {got[c]}, the data says {data[c]}" for c in got
                               if got[c] != data[c] and (c != "decimals" or data[c] is not None)]
        notes += [f"{m}: {s} {k} {e['field']} is rated {rating_text(e)} but isn't published"
                  for s in SCOPE for k, e in models[m][s].items() if is_high(e) and (s, e["field"]) not in published]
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
        for name, text in (("by-register.md", render_by_register(fields, models)),
                           ("by-field.md", render_by_field(fields, models)),
                           ("settings.md", render_settings(fields, models)),
                           ("registers.json", render_json(fields, models))):
            path = os.path.join(GEN, name)
            if not args:
                os.makedirs(GEN, exist_ok=True)
                with open(path, "w", encoding="utf-8") as h:
                    h.write(text)
            elif not os.path.exists(path) or open(path, encoding="utf-8").read() != text:
                errors.append(f"trial/generated/{name} is stale; run tools/dongle_data.py")
        n, errs = compare_docs(fields, models)
        errors += errs
        print(f"{n} facts in the per-register files compared, {len(errs)} differ, {len(KNOWN)} known exceptions")
    print("\n".join("error: " + e for e in errors), end="\n" if errors else "", file=sys.stderr)
    sys.exit(bool(errors))


if __name__ == "__main__":
    main()
