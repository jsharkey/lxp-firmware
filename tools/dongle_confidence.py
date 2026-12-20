#!/usr/bin/env python3
"""Emoji confidence table, one column per inverter, from fields.md.

Reads the generated docs/wiring/ARM-UART5-dongle/fields.md (see
tools/dongle_fields.py) and prints a compact Markdown table of the
12000XP, 18kPV and 6000XP confidence rating of every IR/HR field, plus totals:

    ✅ very high · 🟢 high · 🟡 medium · 🔴 low · ⚠️ conflict · ⚪ not yet assessed
    (blank) n/a: the register is never served by that model's factory image

A cell rated per attribute (e.g. "very high name, medium unit") is shown by its
first rating; fields.md has the full wording. Consecutive plain registers in the
same space (IR/HR) with identical ratings on every model are merged into one row
(e.g. "IR 23–29"); bit/byte fields and registers with several fields stay on
their own rows, labelled with the field name.

    python3 tools/dongle_confidence.py            # print to stdout
    python3 tools/dongle_confidence.py -o FILE    # write to FILE
"""
import argparse
import collections
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FIELDS = os.path.join(ROOT, "docs", "wiring", "ARM-UART5-dongle", "fields.md")

# order matters: "very high" must match before "high"
EMOJI = [("very high", "✅"), ("high", "🟢"), ("medium", "🟡"),
         ("low", "🔴"), ("conflict", "⚠️"), ("not yet assessed", "⚪"),
         ("n/a", "")]  # never served by the factory image: left blank
LEGEND = ("✅ very high · 🟢 high · 🟡 medium · 🔴 low · ⚠️ conflict · "
          "⚪ not yet assessed · blank = n/a (never served by the factory image)")
PLAIN = re.compile(r"^(IR|HR) (\d+)$")


def split_row(line):
    # split on unescaped pipes; keep "\|" inside cells (as dongle_fields.py)
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def rating(cell):
    c = cell.lower()
    for word, emoji in EMOJI:
        if c.startswith("—" if emoji == "⚪" else word):
            return emoji
    return "❓"


def load(path):
    rows = []
    header = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.startswith("| "):
                continue
            cells = split_row(line)
            if cells[0] == "reg":
                header = [c.lower() for c in cells]
                continue
            if header is None or set(cells[0]) <= {"-", ":"}:
                continue
            rows.append(dict(zip(header, cells)))
    if not rows:
        sys.exit(f"no field rows found in {path}")
    return rows


def build(rows):
    counts = collections.Counter(r["reg"] for r in rows)
    space = "IR"
    items = []
    for r in rows:
        reg = r["reg"]
        m = re.search(r"\b(IR|HR)\b", reg)
        if m:
            space = m.group(1)
        num = re.search(r"\d+", reg)
        plain = PLAIN.match(reg) and counts[reg] == 1
        if plain:
            label = reg
        elif counts[reg] > 1:
            label = f"{reg} `{r['field']}`"
        elif not m:  # e.g. "other 199-252": inherits the space of the rows above
            label = f"{space} {reg.replace('other ', '')} (rest)"
        else:
            label = reg
        items.append(dict(space=space, num=int(num.group()) if num else -1,
                          label=label, plain=bool(plain),
                          a=rating(r["12000xp confidence"]),
                          b=rating(r["18kpv confidence"]),
                          c=rating(r.get("6000xp confidence", "—"))))

    groups = []
    for it in items:
        g = groups[-1] if groups else None
        if (g and it["plain"] and g["plain"] and g["space"] == it["space"]
                and (g["a"], g["b"], g["c"]) == (it["a"], it["b"], it["c"])
                and it["num"] == g["hi"] + 1):
            g["hi"] = it["num"]
        else:
            groups.append(dict(it, lo=it["num"], hi=it["num"]))

    out = ["| reg | 12000XP | 18kPV | 6000XP |", "|---|:-:|:-:|:-:|"]
    for g in groups:
        label = g["label"] if g["lo"] == g["hi"] else f"{g['space']} {g['lo']}–{g['hi']}"
        out.append(f"| {label} | {g['a']} | {g['b']} | {g['c']} |")

    ca = collections.Counter(it["a"] for it in items)
    cb = collections.Counter(it["b"] for it in items)
    cc = collections.Counter(it["c"] for it in items)
    out += ["", f"Totals over {len(items)} fields:", "",
            "| rating | 12000XP | 18kPV | 6000XP |", "|---|:-:|:-:|:-:|"]
    for word, emoji in EMOJI + [("unparsed", "❓")]:
        if ca[emoji] or cb[emoji] or cc[emoji]:
            out.append(f"| {(emoji + ' ') if emoji else ''}{word} | {ca[emoji] or '—'} | {cb[emoji] or '—'} | {cc[emoji] or '—'} |")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("-o", "--output", help="write to this file instead of stdout")
    ap.add_argument("--fields", default=FIELDS, help="path to fields.md")
    args = ap.parse_args()
    text = "\n".join([f"Key: {LEGEND}", ""] + build(load(args.fields))) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
