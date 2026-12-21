#!/usr/bin/env python3
"""Aggregate the per-register provenance Summary tables into one field table.

Every per-register file in docs/wiring/ARM-UART5-dongle/ carries a
"### Summary (for downstream register maps)" table with the columns

    reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence
        | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence
        | metadata source | 12000XP home | 18kPV home | 6000XP home

(see provenance.md; a "—" in an 18kPV or 6000XP column means not yet assessed on
that model; the three "home" columns say whether that model's main overview page
shows the field: "yes (...)" or "no" for an input register, "—" for a holding register).  This tool reads them all and writes fields.md: one row per
field, sorted IR then HR by register, each linked back to the file that owns it.
It is the hand-off for downstream register maps (e.g. the lxp-esphome TSVs).

Three more columns, "12000XP / 18kPV / 6000XP write tranche", come from the
per-register table of write-order.md (the order a holding-register writer must
follow; "—" = not writable, and for every IR field). They are merged by register
number, so every field of a register gets that register's tranche.

    python3 tools/dongle_fields.py            # regenerate fields.md
    python3 tools/dongle_fields.py --check    # fail if fields.md is stale or a
                                              # Summary row is malformed
"""
import glob
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DIR = os.path.join(ROOT, "docs", "wiring", "ARM-UART5-dongle")
OUT = os.path.join(DIR, "fields.md")
ORDER = os.path.join(DIR, "write-order.md")
COLS = ["reg", "field", "name", "unit", "scale", "decimals",
        "12000xp traced", "12000xp confidence", "18kpv traced", "18kpv confidence",
        "6000xp traced", "6000xp confidence",
        "metadata source", "12000xp home", "18kpv home", "6000xp home"]
HEADER = ["reg", "field", "name", "unit", "scale", "decimals",
          "12000XP traced", "12000XP confidence", "18kPV traced", "18kPV confidence",
          "6000XP traced", "6000XP confidence",
          "metadata source", "12000XP home", "18kPV home", "6000XP home"]
TRANCHE_HEADER = ["12000XP write tranche", "18kPV write tranche", "6000XP write tranche"]
HOME = ("yes", "no", "—")


def split_row(line):
    # split on unescaped pipes; keep "\|" inside cells
    cells = re.split(r"(?<!\\)\|", line.strip())
    return [c.strip() for c in cells[1:-1]]


def reg_key(reg):
    m = re.search(r"\b(IR|HR) (\d+)", reg)
    if not m:
        m2 = re.search(r"(\d+)", reg)
        return (2, int(m2.group(1)) if m2 else 99999, reg)
    return (0 if m.group(1) == "IR" else 1, int(m.group(2)), reg)


def collect():
    rows, errors = [], []
    for path in sorted(glob.glob(os.path.join(DIR, "[IH]R*.md"))):
        f = os.path.basename(path)
        text = open(path, encoding="utf-8").read()
        m = re.search(r"### Summary[^\n]*\n(.*?)(?=\n### |\n## |\Z)", text, re.S)
        if not m:
            errors.append(f"{f}: no '### Summary' table")
            continue
        lines = [l for l in m.group(1).splitlines() if l.startswith("|")]
        if not lines or [c.lower() for c in split_row(lines[0])] != COLS:
            errors.append(f"{f}: Summary header is not the provenance.md column set")
            continue
        for l in lines[2:]:
            cells = split_row(l)
            if len(cells) != len(COLS):
                errors.append(f"{f}: {len(cells)} cells: {l[:70]}")
                continue
            if re.search(r"\b[A-Z]+_\d+\b", "".join(cells[6:12])):
                errors.append(f"{f}: placeholder left in row: {l[:70]}")
            for t, c in ((6, 7), (8, 9), (10, 11)):
                if cells[c].lower().startswith("n/a") and not cells[t].lower().startswith("no"):
                    errors.append(f"{f}: an n/a (never served) field can't be traced: {l[:70]}")
            for v in cells[13:16]:
                if not v.lower().startswith(HOME):
                    errors.append(f"{f}: home cell must start yes/no/—: {l[:70]}")
                elif cells[0].startswith("HR") != (v == "—"):
                    errors.append(f"{f}: home cell is — for HR rows only: {l[:70]}")
            rows.append((reg_key(cells[0]), cells, f))
    rows.sort(key=lambda r: r[0])
    return rows, errors


def tranches():
    """HR number -> (12000XP, 18kPV, 6000XP) tranche, from write-order.md's per-register table."""
    out, errors = {}, []
    text = open(ORDER, encoding="utf-8").read() if os.path.exists(ORDER) else ""
    m = re.search(r"## Per-register tranche table\n(.*?)(?=\n## |\Z)", text, re.S)
    if not m:
        return out, ["write-order.md: no '## Per-register tranche table'"]
    for l in m.group(1).splitlines():
        cells = split_row(l) if l.startswith("| HR ") else []
        if len(cells) == 4 and re.fullmatch(r"HR \d+", cells[0]):
            out[int(cells[0][3:])] = tuple(cells[1:])
        elif l.startswith("| HR "):
            errors.append(f"write-order.md: bad tranche row: {l[:70]}")
    if sorted(out) != list(range(256)):
        errors.append("write-order.md: the tranche table must list HR 0-255 once each")
    return out, errors


def tranche_cells(reg, table):
    """The tranche cells of one field's reg cell ("HR 110 bit 10", "HR 76-81", "IR 5")."""
    m = re.match(r"HR (\d+)(?:-(\d+))?\b", reg)
    if not m:
        return ["—"] * 3
    lo = int(m.group(1))
    hi = int(m.group(2)) if m.group(2) else lo
    cols = []
    for i in range(3):
        vals = []
        for r in range(lo, hi + 1):
            v = table.get(r, ("—",) * 3)[i]
            if v not in vals:
                vals.append(v)
        cols.append(" / ".join(vals))
    return cols


def render(rows, table):
    traced = sum(1 for _, c, _ in rows if c[6].lower().startswith("yes"))
    traced18 = sum(1 for _, c, _ in rows if c[8].lower().startswith("yes"))
    assessed18 = sum(1 for _, c, _ in rows if c[8] not in ("—", "-", ""))
    traced6k = sum(1 for _, c, _ in rows if c[10].lower().startswith("yes"))
    assessed6k = sum(1 for _, c, _ in rows if c[10] not in ("—", "-", ""))
    home = sum(1 for _, c, _ in rows if c[13].lower().startswith("yes"))
    home18 = sum(1 for _, c, _ in rows if c[14].lower().startswith("yes"))
    home6k = sum(1 for _, c, _ in rows if c[15].lower().startswith("yes"))
    out = [
        "# Dongle register fields — combined provenance table",
        "",
        "**Generated** by [`tools/dongle_fields.py`](../../../tools/dongle_fields.py)",
        "from the `### Summary` table of every per-register file in this directory —",
        "do not edit by hand; edit the owning file (last column) and regenerate.",
        "Column meanings, the confidence scale and what *traced* means are defined in",
        "[`provenance.md`](provenance.md). Firmware: ceaa-07xx (12000XP),",
        "FAAB-1Bxx (18kPV) and ccaa-xx12xx (6000XP); `—` in an 18kPV or 6000XP",
        "column = not yet assessed on that model.",
        "Ratings rest on each model's own Manual PDF (and its LuxPower twin's manual",
        "where the EG4 manual is silent) and HMI/LCD; the Modbus PDF only lifts a high",
        "to a very high.",
        "",
        f"{len(rows)} fields. 12000XP: {traced} traced (an HMI attribute backed by a",
        "firmware trace and rated high or very high).",
        f"18kPV: {assessed18} assessed, {traced18} traced (an LCD field backed by a",
        "firmware trace through the DWIN VP shadow; see provenance.md).",
        f"6000XP: {assessed6k} assessed, {traced6k} traced (a segment-LCD field or setting whose",
        "digits follow the seeded register RAM in tools/seg6k.py; see provenance.md).",
        f"Main overview (home) page: {home} fields on the 12000XP, {home18} on the 18kPV,",
        f"{home6k} on the 6000XP (the `12000XP home` / `18kPV home` / `6000XP home` columns;",
        "the 6000XP's from its manual, LCD-traced where marked; see provenance.md).",
        "The three `write tranche` columns give the order a holding-register writer must",
        "follow on each model (write lower tranches first; `—` = not writable). They come",
        "from [`write-order.md`](write-order.md), which explains the tranches and the",
        "value-dependent order inside a tranche-4 group. No delay is needed between tranches:",
        "a write's rewrites can be read as soon as its reply arrives (write-order.md, Timing).",
        "",
        "| " + " | ".join(HEADER + TRANCHE_HEADER) + " | file |",
        "|" + "---|" * (len(COLS) + len(TRANCHE_HEADER) + 1),
    ]
    for _, c, f in rows:
        out.append("| " + " | ".join(c + tranche_cells(c[0], table)) + f" | [{f[:-3]}]({f}) |")
    return "\n".join(out) + "\n"


def main():
    if any(a in ("-h", "--help") for a in sys.argv[1:]):
        print(__doc__)
        sys.exit(0)
    rows, errors = collect()
    table, terr = tranches()
    errors += terr
    for e in errors:
        print("error:", e, file=sys.stderr)
    text = render(rows, table)
    if "--check" in sys.argv:
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != text:
            print("error: fields.md is stale; run tools/dongle_fields.py", file=sys.stderr)
            errors.append("stale")
        sys.exit(1 if errors else 0)
    open(OUT, "w", encoding="utf-8").write(text)
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(rows)} fields")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
