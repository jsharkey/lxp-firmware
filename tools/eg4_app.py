#!/usr/bin/env python3
"""EG4 Connect's Offline Mode settings against our register data.

The phone app writes holding registers through the dongle, so it carries a register number, scale, limits and options for every setting, by model.
This turns each range into raw register values and compares it with data/models/*.yaml.

    python3 tools/eg4_app.py            # one line per setting: the app's name and range, a write's range, our rating
    python3 tools/eg4_app.py --apply    # put the app's ranges in the data (the `app` range)
    python3 tools/eg4_app.py --check    # fail if the data's `app` ranges aren't what the app gives

The table is private (eg4-apps/connect-holding.csv in the lxp-factory checkout; --factory to point elsewhere). A range is the raw value the app would
send, by the app's own scale, even where that scale is wrong for the model. Left out: switches, the time pickers (any time of day), what the app only
shows, and settings it splits over separate bits. Needs PyYAML.
"""
import argparse, csv, os, re, sys
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dongle_data as D  # noqa: E402
from monitor_center import compress  # noqa: E402

TABLE = os.path.join("eg4-apps", "connect-holding.csv")
MODELS = {"12000XP": "12000XP", "6000XP": "6000XP", "18KPV": "18kPV", "XR60": "XR 60", "GridBOSS": D.old.GB}      # the app's name: ours


def first_address(model, reg):
    """The app uses the GridBOSS's second addresses. The data has the settings at the first."""
    if model != D.old.GB or reg < 2002:
        return reg
    return {2002: 20, 2099: 321}.get(reg, reg - 1779 if reg < 2099 else reg)


def raw(row):
    """The range a setting's row allows, as data text; None if it gives none."""
    if row["kind"] in ("toggle", "time") or "read-only" in row["note"] or "split bits" in row["note"]:
        return None
    if row["options"]:
        return compress({int(o.split("=")[0]) for o in row["options"].split("; ")})
    if "" in (row["min"], row["max"]):
        return None
    lo, hi = (int((Decimal(row[k]) / Decimal(row["scale"])).to_integral_value()) for k in ("min", "max"))
    return f"{lo}..{hi}" if lo < 0 else f"{lo}-{hi}"


def settings(factory, models):
    """[(model, key, entry, the app's row, range)]; key and entry are None where the data has nothing at that address."""
    out = []
    with open(os.path.join(factory, TABLE), newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["model"] in MODELS]
    for row in rows:
        model = MODELS[row["model"]]
        reg, bits = first_address(model, int(row["HR"])), tuple(int(b) for b in row["bits"].split("-")) if row["bits"] else ()
        found = []
        for key, e in D.entries(models[model], "HR"):
            regs, at = D.parse_key(key)[:2]
            same = not at and (not bits or bits == (0, 7)) or bool(at) and (row["kind"] == "time" or bool(bits) and (min(at), max(at)) == (bits[0], bits[-1]))
            if reg in regs and same:
                found.append((key, e))
        out += [(model, k, e, row, raw(row)) for k, e in found or [(None, None)]]
    return out


def ranges_of(found, model):
    out = {}
    for m, key, e, row, text in found:
        if m == model and key is not None and text is not None and e["rating"] not in ("unused", "inherited", "not_served"):
            if out.setdefault((key, e["field"]), text) != text:
                sys.exit(f"{m} HR {key}: the app has both {out[key, e['field']]} and {text}")
    return out


def apply(model, ranges):
    path = os.path.join(D.DATA, "models", model.lower().replace(" ", "") + ".yaml")
    with open(path) as f:
        lines = f.read().split("\n")
    for i, l in enumerate(lines):
        lines[i] = re.sub(r"range: \{app: (\"[^\"]*\"|[^,}]*)\}, |, range: \{app: (\"[^\"]*\"|[^,}]*)\}|, app: (\"[^\"]*\"|[^,}]*)(?=[,}])", "", l)
    for (key, field), text in ranges.items():
        text = f'"{text}"' if "," in text else text
        at = [i for i, l in enumerate(lines) if f"field: {field}," in l and l.strip(" -{").startswith((f"{key}:", "field:"))]
        if len(at) != 1:
            sys.exit(f"{model} HR {key}: {len(at)} lines for {field}")
        l = lines[at[0]]
        lines[at[0]] = re.sub(r"(range: \{[^}]*)\}", lambda m: f"{m[1]}, app: {text}}}", l, count=1) if "range: {" in l \
            else re.sub(r"\}$", f", range: {{app: {text}}}}}", l)
    with open(path, "w") as f:
        f.write("\n".join(lines))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--factory", default=os.path.join(HERE, "..", "..", "lxp-factory"), help="the lxp-factory checkout")
    for a in ("--apply", "--check"):
        p.add_argument(a, action="store_true")
    a = p.parse_args()
    if not os.path.isfile(os.path.join(a.factory, TABLE)):
        sys.exit(f"no {TABLE} in {a.factory} (it is private: see docs/66)")
    _, models, _ = D.load()
    found, bad = settings(a.factory, models), 0
    for model in MODELS.values():
        ranges = ranges_of(found, model)
        if a.apply:
            apply(model, ranges)
        if a.check:
            data = {(k, e["field"]): e["range"]["app"] for k, e in D.entries(models[model], "HR") if "app" in e.get("range", {})}
            for k in sorted({*data, *ranges}, key=str):
                if data.get(k) != ranges.get(k):
                    bad += 1
                    print(f"{model} HR {k[0]} {k[1]}: the app gives {ranges.get(k)}, the data {data.get(k)}")
    if a.check:
        print(f"{bad} differences")
    elif not a.apply:
        for model, key, e, row, text in found:
            if key is None:
                print(f"{model:8} HR {row['HR']} {row['bits']:5} {row['label']}: not in the data")
                continue
            w = e.get("range", {}).get("write")
            same = "" if text is None or w is None or w in D.WRITE_WORDS else "same" if D.codes(str(w)) == D.codes(text) else "narrower" \
                if D.codes(text) < D.codes(str(w)) else "WIDER"
            print(f"{model:8} HR {key!s:9} {e['field']:27} {row['label']:32} app {text or '-':12} write {w!s:12} {same:9} {D.rating_text(e)}".rstrip())
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
