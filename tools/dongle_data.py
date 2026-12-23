#!/usr/bin/env python3
"""TRIAL: build the dongle register tables from data instead of from the prose files.

Reads docs/wiring/ARM-UART5-dongle/trial/fields.yaml (what each field means) and trial/models/*.yaml
(which register holds it on each model, with that model's unit, scale and rating), and writes
trial/generated/: by-register.md, by-field.md and registers.json. See trial/README.md. The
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
SCOPE = {"IR": old.expand("121-126, 140-152, 193-194")}
RATINGS = ["low", "medium", "high", "very high"]
FIELD_KEYS = {"name", "description", "topic", "source", "words", "values", "parts", "was"}
ENTRY_KEYS = {"field", "unit", "scale", "decimals", "screen_decimals", "rating", "override", "traced",
              "home", "home_note", "unconfirmed", "note"}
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
    return ", ".join(f"{v} {k}" for k, v in r.items()) if isinstance(r, dict) else r


def is_high(e):
    """Whether every rated attribute is high or very high, after any override."""
    r = e.get("override") or e["rating"]
    return all(RATINGS.index(v) >= 2 for v in (r.values() if isinstance(r, dict) else [r]))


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
            for key, e in data[space].items():
                reg, b = parse_key(key)
                where = f"{name}: {space} {key}"
                f = fields.get(e.get("field"))
                if f is None:
                    errors.append(f"{where}: no such field: {e.get('field')}")
                    continue
                if set(e) - ENTRY_KEYS:
                    errors.append(f"{where}: unknown keys: {', '.join(sorted(set(e) - ENTRY_KEYS))}")
                r = e.get("rating")
                if not all(v in RATINGS for v in (r.values() if isinstance(r, dict) else [r])):
                    errors.append(f"{where}: bad rating")
                    continue
                if e.get("override", "low") not in RATINGS:
                    errors.append(f"{where}: bad override")
                if e.get("unconfirmed") and r != "low":
                    errors.append(f"{where}: unconfirmed, so it must be rated low")
                # one meaning per word and per bit; bits may name part of a word that has its own entry
                spots = ([(bits, (reg, n)) for n in range(b[0], b[1] + 1)] if b
                         else [(words, reg + n) for n in range(f.get("words", 1))])
                for used, spot in spots:
                    if spot in used:
                        errors.append(f"{where}: already used by {used[spot]}")
                    used[spot] = key
            rest = {kind: numbers(data, kind, space) for kind in ("not_served", "always_0")}
            held = set(words) | {reg for reg, _ in bits}
            absent = rest["not_served"] | rest["always_0"]
            if held & absent or rest["not_served"] & rest["always_0"]:
                errors.append(f"{name}: {space}: both used and marked not served or always 0: "
                              f"{old.ranges(held & absent)}")
            if held | absent != scope:
                errors.append(f"{name}: {space}: every register in scope needs one entry; check "
                              f"{old.ranges((held | absent) ^ scope)}")
    return fields, models, errors


# --- against the current per-register files

def data_facts(fields, models):
    """{(model, space, register, bits): cells} from the trial data, one row per 16-bit word."""
    out = {}
    for m, data in models.items():
        for space in SCOPE:
            for key, e in data[space].items():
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
                        "home": home, "source": f["source"], "unconfirmed": bool(e.get("unconfirmed"))}
            for kind in ("not_served", "always_0"):
                for reg in numbers(data, kind, space):
                    out[m, space, reg, None] = kind
    return out


def split_old(reg, field):
    """[(register, bits, field)] of one table row: a range, an L/H pair or a bit group."""
    space, nums, bits = re.fullmatch(r"(IR|HR) ([\d/-]+)(?: (b[\d-]+))?", reg).groups()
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
    """The same facts, read from the per-register files."""
    out = {}
    for path in sorted(glob.glob(os.path.join(old.DIR, "*R*.md"))):
        name = os.path.basename(path)
        if not re.match(r"(GB-)?[IH]R\d", name) or name[:2] == "HR" or name.startswith("GB-HR"):
            continue
        text = open(path, encoding="utf-8").read()
        parts = re.split(r"^## (.+)$", text, flags=re.M)
        bodies = dict(zip(parts[1::2], parts[2::2]))
        rows = old.find_table(bodies["Fields"], old.FIELD_COLS)
        split = None if rows else old.find_table(bodies["Fields"], old.SPLIT_COLS)
        source = {(r[0], r[1]): r[-1] for r in rows or split}
        maybe = {(r[0], r[1], m) for r in split or [] for m, sure in old.parse_models(r[2])[0].items() if not sure}
        for m in MODELS:
            cols = old.GB_COLS if m == old.GB else old.MODEL_COLS["IR"]
            for r in old.find_table(bodies.get(m, ""), cols) or []:
                if not old.reg_numbers(r[0]) & {("IR", n) for n in SCOPE["IR"]}:
                    continue
                space, words = split_old(r[0], r[1])
                for reg, bits, field in words:
                    if reg not in SCOPE[space]:
                        continue
                    if r[6] in ("n/a (not served)", "n/a (unused)"):
                        out[m, space, reg, bits] = "not_served" if "served" in r[6] else "always_0"
                        continue
                    out[m, space, reg, bits] = {
                        "field": field, "unit": r[2], "scale": r[3], "decimals": r[4], "traced": r[5],
                        "confidence": r[6], "home": "no" if m == old.GB else r[7],
                        "source": source[r[0], r[1]], "unconfirmed": (r[0], r[1], m) in maybe}
    # a GridBOSS register no file lists isn't served
    for space, scope in SCOPE.items():
        for reg in scope - old.expand(old.GB_SERVED[space]):
            out.setdefault((old.GB, space, reg, None), "not_served")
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
                if a[c] == b[c]:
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
    for kind, text in (("not_served", "—"), ("always_0", "always 0")):
        if reg in numbers(data, kind, space):
            return text, None
    texts, ids = [], []
    for key, e in data[space].items():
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
        if "scale" in e and unit not in ("raw", "bits", "code"):
            unit = f"{e['scale']} {unit}"
        texts.append(", ".join(x for x in (what, unit, rating_text(e)) if x))
        ids.append((e["field"], bool(e.get("unconfirmed"))))
    return "<br>".join(texts), frozenset(ids)


def render_by_register(fields, models):
    head = ["# By register", "",
            "**Generated** by [`tools/dongle_data.py`](../../../../../tools/dongle_data.py). Do not edit by hand.", "",
            "What each number holds on each model. ⚠️ marks a number that means different things; an unconfirmed name",
            "doesn't count. A `—` isn't served.", "",
            "| reg | | " + " | ".join(MODELS) + " |", "|" + "---|" * (len(MODELS) + 2)]
    for space, scope in SCOPE.items():
        for reg in sorted(scope):
            cells = [cell(fields, models[m], space, reg) for m in MODELS]
            sure = {frozenset(i for i, maybe in ids if not maybe) for _, ids in cells if ids}
            clash = len(sure - {frozenset()}) > 1
            head.append(f"| {space} {reg} | {'⚠️' if clash else ''} | " + " | ".join(t for t, _ in cells) + " |")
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
                    for s in SCOPE for k, e in models[m][s].items() if e["field"] == fid]
            at.append(", ".join(here) or "—")
        out.append(f"| `{fid}` | {f['description']} | " + " | ".join(at) + " |")
    return "\n".join(out) + "\n"


def render_json(fields, models):
    out = {"fields": fields, "models": {}}
    for m, data in models.items():
        regs = []
        for space in SCOPE:
            for key, e in data[space].items():
                reg, b = parse_key(key)
                r = {"space": space, "register": reg, "words": fields[e["field"]].get("words", 1)}
                if b:
                    r["mask"] = sum(1 << n for n in range(b[0], b[1] + 1))
                r.update(e)
                r["high"] = is_high(e)
                regs.append(r)
        out["models"][m] = {"firmware": data["firmware"], "registers": regs}
    return json.dumps(out, indent=1, ensure_ascii=False) + "\n"


# --- against lxp-esphome

class Esphome(yaml.SafeLoader):
    """Reads ESPHome YAML for its plain values; !include, !lambda and the rest become None."""


Esphome.add_multi_constructor("!", lambda loader, suffix, node: None)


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
                    if not isinstance(item, dict) or item.get("platform") != "modbus_controller" \
                            or item.get("register_type") != "read" or value(item["address"]) not in SCOPE["IR"]:
                        continue
                    reg, eid, mask = value(item["address"]), item["id"], item.get("bitmask")
                    where = f"{m}: {name}: {eid} (IR {reg})"
                    if value(item.get("internal", False)):
                        hidden += 1
                        continue
                    checked += 1
                    hit = want = None
                    for key, e in models[m]["IR"].items():
                        r, b = parse_key(key)
                        part = (fields[e["field"]].get("parts") or {}).get(eid)
                        if r == reg and (e["field"] == eid or part):
                            hit, want = e, parse_bits(part["bits"]) if part else b
                    if not hit:
                        errors.append(f"{where}: the data has no such field at that register")
                        continue
                    published.add(hit["field"])
                    if not is_high(hit):
                        errors.append(f"{where}: published, but rated {rating_text(hit)}")
                    want = sum(1 << n for n in range(want[0], want[1] + 1)) if want else None
                    if mask != want:
                        errors.append(f"{where}: bitmask {mask}, the data says {want}")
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
        notes += [f"{m}: IR {k} {e['field']} is rated {rating_text(e)} but isn't published"
                  for k, e in models[m]["IR"].items() if is_high(e) and e["field"] not in published]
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
