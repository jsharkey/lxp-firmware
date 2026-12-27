#!/usr/bin/env python3
"""Aggregate the topic files' tables into one field table.

Every file in docs/wiring/ARM-UART5-dongle/topics/, and the two Daybreak register files, use the by-model layout
(provenance.md, "By-model layout"): the identity columns are in "## Fields", and
"## 12000XP", "## 18kPV", "## 6000XP" and "## XR 60" each have a table with that model's unit,
scale, decimals, traced, confidence, and range (holding registers) or home (input
registers). A topic file has one table per section for its input registers and one for its
holding registers. This tool folds the five tables into one row per field and writes
fields.md, with the columns

    reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence
        | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence
        | XR 60 traced | XR 60 confidence | metadata source
        | 12000XP home | 18kPV home | 6000XP home | XR 60 home

(see provenance.md; a "—" in a traced or confidence column means not yet assessed on
that model; the four "home" columns say whether that model's main overview page
shows the field: "yes (...)" or "no" for an input register, "—" for a holding register).
Where models differ in unit, scale or decimals, the cell is the 12000XP's value
followed by the others, e.g. "%; 18kPV: kW". Rows are sorted IR then HR by register,
each linked back to the file that owns it. It is the hand-off for downstream register
maps (e.g. the lxp-esphome TSVs).

A register that holds a different quantity on some model gets one row per meaning. Its file's
"## Fields" then has a "models" column ("all", or the models the row applies to, e.g.
"18kPV, 6000XP (unconfirmed), XR 60"), and each model's table lists only its own rows. In
fields.md the other models show "n/a (other meaning)" on that row.

It also checks the layout: section order, the same fields in the same order in every
table (or, with a "models" column, exactly the model's own rows, with every register covered
once per model), a bare rating in each confidence cell, and no dates in headings.

Four more columns, "12000XP / 18kPV / 6000XP / XR 60 write tranche", come from the
per-register table of write-order.md (the order a holding-register writer must
follow; "—" = not writable, and for every IR field; "?" = writable, order not
assessed). They are merged by register
number, so every field of a register gets that register's tranche.

The GridBOSS (IAAB) shares some registers with the inverters and gives other numbers a
different meaning, so it is kept out of fields.md and gets its own fields-gridboss.md:

  * a topic file may have an optional "## GridBOSS" section after "## XR 60", for
    registers that mean the same thing there;
  * a "gridboss-*.md" file holds registers that are the GridBOSS's alone, or whose number means
    something else on it. Its only model section is "## GridBOSS".

Each register the GridBOSS serves (GB_SERVED) may be claimed by one file only, and an unserved
one by none. Served registers that no file covers yet are listed in fields-gridboss.md.

    python3 tools/dongle_fields.py            # regenerate both tables
    python3 tools/dongle_fields.py --check    # fail if either is stale or a
                                              # file breaks the layout
"""
import glob
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DIR = os.path.join(ROOT, "docs", "wiring", "ARM-UART5-dongle")
TOPICS = os.path.join(DIR, "topics")
OUT = os.path.join(DIR, "fields.md")
OUT_GB = os.path.join(DIR, "fields-gridboss.md")
ORDER = os.path.join(DIR, "write-order.md")
HOME = ("yes", "no", "—")

# the by-model layout
MODELS = ["12000XP", "18kPV", "6000XP", "XR 60"]
HEADER = (["reg", "field", "name", "unit", "scale", "decimals"]
          + [f"{m} {c}" for m in MODELS for c in ("traced", "confidence")]
          + ["metadata source"] + [f"{m} home" for m in MODELS])
COLS = [c.lower() for c in HEADER]
TRACED = [COLS.index(f"{m.lower()} traced") for m in MODELS]  # confidence is the next column
HOMES = [COLS.index(f"{m.lower()} home") for m in MODELS]
TRANCHE_HEADER = [f"{m} write tranche" for m in MODELS]
SECTIONS = ["Fields", "Behavior"] + MODELS + ["Evidence", "Test coverage", "History"]
FIELD_COLS = ["reg", "field", "name", "description", "metadata source"]
SPLIT_COLS = FIELD_COLS[:2] + ["models"] + FIELD_COLS[2:]  # a file with registers whose meaning differs
OTHER = "n/a (other meaning)"  # fields.md only: this model has another row for the register
MODEL_COLS = {"HR": ["reg", "field", "unit", "scale", "decimals", "traced", "confidence", "range (default)"],
              "IR": ["reg", "field", "unit", "scale", "decimals", "traced", "confidence", "home"]}
# the GridBOSS: optional in an inverter file, the only model in a GB-*.md file
GB = "GridBOSS"
GB_SECTIONS = ["Fields", "Behavior", GB, "Evidence", "Test coverage", "History"]
GB_COLS = MODEL_COLS["HR"]  # no home column: it has no screen
GB_HEADER = ["reg", "field", "name", "unit", "scale", "decimals", "traced", "confidence",
             "range (default)", "metadata source", "file"]
# registers IAAB-16xx_20250925_APP_preENC fills in (docs/62-gridboss-iaab.md, sections 4 and 5)
GB_SERVED = {
    "HR": "0-136, 144, 158-160, 169-170, 176-177, 179-198, 201-322, 2000-2107, 4097-4137, 4500-4509",
    "IR": "0-42, 44, 46, 48, 50, 52, 54, 56, 58, 60, 62, 64, 66, 68-69, 72-73, 76-77, 80-81, 84-85, "
          "88-89, 92-93, 96-97, 100-101, 104-105, 108-109, 112-113, 116-117, 120-131, 500-519, "
          "555-593, 595-599"}
RATING = r"(?:very high|high|medium|low|conflict)"
# "—" (not yet assessed), "high", "high name, medium unit", "very high low word, high high word", "high (user override, provisional)", "n/a (unused)"
CONFIDENCE = re.compile(rf"(?:{RATING}(?: [a-z/]+(?: word)?(?:, {RATING} [a-z/]+(?: word)?)+)?"
                        r"(?: \(user override(?:, provisional)?\))?|n/a \((?:not served|unused)\)|—)")
# "n/a (inherited)": served from the settings block shared with the inverters, but unused here
GB_CONFIDENCE = re.compile(CONFIDENCE.pattern + r"|n/a \(inherited\)")
NUMBERS = r"\d+(?:-\d+)?(?:(?:, | ?/ ?)\d+(?:-\d+)?)*"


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


def expand(numbers):
    """{76, 77, 78, 80} from "76-78, 80"."""
    out = set()
    for a, b in re.findall(r"(\d+)(?:-(\d+))?", numbers):
        out |= set(range(int(a), int(b or a) + 1))
    return out


def reg_numbers(reg):
    """{("HR", 20)} from a reg cell such as "HR 20 bits 0-1", "HR 76-81" or "IR 5, IR 7"."""
    return {(s, n) for s, nums in re.findall(rf"\b(IR|HR) ({NUMBERS})", reg) for n in expand(nums)}


def ranges(numbers):
    """"76-78, 80" from {76, 77, 78, 80}."""
    out = []
    for n in sorted(numbers):
        if out and out[-1][1] == n - 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(f"{a}-{b}" if a != b else str(a) for a, b in out)


def find_table(text, cols):
    """The rows of the first table in text whose header is exactly cols, or None."""
    lines = text.splitlines()
    for i, l in enumerate(lines):
        if l.startswith("|") and [c.lower() for c in split_row(l)] == [c.lower() for c in cols]:
            rows = []
            for r in lines[i + 2:]:
                if not r.startswith("|"):
                    break
                rows.append(split_row(r))
            return rows
    return None


def merge(values, ratings):
    """One cell from the models' values: the 12000XP's, then each that differs."""
    base = values[0]
    if base == "—" and ratings[0].startswith("n/a"):
        base = next((v for v in values if v != "—"), "—")
    # a "—" is worth showing only for a field that model does serve
    return "; ".join([base] + [f"{m}: {v}" for m, v, r in zip(MODELS[1:], values[1:], ratings[1:])
                               if v != base and (v != "—" or not r.startswith(("n/a", "—")))])


def parse_models(cell):
    """({model: confirmed} of a "models" cell, error or None)."""
    if cell == "all":
        return dict.fromkeys(MODELS, True), None
    out = {}
    for part in cell.split(","):
        m = re.fullmatch(r"(.+?)( \(unconfirmed\))?", part.strip())
        if not m or m.group(1) not in MODELS or m.group(1) in out:
            return {}, f"bad models cell: {cell}"
        out[m.group(1)] = not m.group(2)
    if list(out) != [m for m in MODELS if m in out]:
        return {}, f"models must be in the order {', '.join(MODELS)}: {cell}"
    return out, None


def registers(reg):
    """The register numbers of a reg cell ("IR 126 b8", "IR 40/41", "HR 76-81", "IR 581, 584-587")."""
    m = re.match(r"(?:IR|HR) (\d+(?:[-/]\d+)?(?:, \d+(?:-\d+)?)*)", reg)
    out = set()
    for part in m.group(1).split(", ") if m else ():
        ends = [int(n) for n in re.split("[-/]", part)]
        out |= set(range(ends[0], ends[-1] + 1))
    return out


# (register, model) pairs whose meaning changed with the firmware, so that model has a row for each. The data says
# which firmware has which (`when`).
BY_FIRMWARE = {(f"IR {n}", "18kPV") for n in (67, 147, 148, 149, 151)}


def check_split(f, fields, applies):
    """Errors in a file whose rows apply to some models only."""
    errors = []
    every = set().union(*(registers(r[0]) for r in fields))
    for m in MODELS:
        own = [r[0] for r, a in zip(fields, applies) if m in a]
        for reg in sorted({r for r in own if own.count(r) > 1 and (r, m) not in BY_FIRMWARE}):
            errors.append(f"{f}: {reg}: more than one meaning for {m}")
        missing = every - set().union(set(), *(registers(r) for r in own))
        if missing:
            errors.append(f"{f}: no row covers {fields[0][0][:2]} {', '.join(map(str, sorted(missing)))} for {m}")
    return errors


def model_table(f, model, body, cols, fields, confidence, own=None):
    """(rows, errors) of one model's table; rows is None if it can't be used. own: the fields
    the table must list, if not all of them."""
    rows = find_table(body, cols)
    if rows is None:
        return None, [f"{f}: '## {model}' has no table with columns {' | '.join(cols)}"]
    bad = [r for r in rows if len(r) != len(cols)]
    if bad:
        return None, [f"{f}: {model}: wrong number of cells: {bad[0][:2]}"]
    if [r[:2] for r in rows] != [r[:2] for r in (fields if own is None else own)]:
        return None, [f"{f}: {model}: must list the same reg/field rows as '## Fields', in order"
                      + ("" if own is None else " (only those whose models cell names it)")]
    return rows, [f"{f}: {model}: confidence must be a bare rating: {r[0]}: {r[6][:60]}"
                  for r in rows if not confidence.fullmatch(r[6])]


def collect_by_model(f, text, space, gb_file=False):
    """(cells in COLS order, GridBOSS cells in GB_HEADER order, errors) of one file's tables for one space."""
    errors = []
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    names, bodies = parts[1::2], dict(zip(parts[1::2], parts[2::2]))
    want = GB_SECTIONS if gb_file else SECTIONS
    if names != want and (gb_file or [n for n in names if n != GB] != want
                          or names.index(GB) != names.index(MODELS[-1]) + 1 or names.count(GB) > 1):
        note = "" if gb_file else f" (optionally {GB} after {MODELS[-1]})"
        return [], [], [f"{f}: sections must be {', '.join(want)}{note}; found {', '.join(names)}"]
    fields = find_table(bodies["Fields"], FIELD_COLS)
    applies = None
    if not fields:
        split = None if gb_file else find_table(bodies["Fields"], SPLIT_COLS)
        if not split:
            return [], [], errors + [f"{f}: '## Fields' has no table with columns {' | '.join(FIELD_COLS)}"
                                     + ("" if gb_file else " (optionally with models after field)")]
        if any(len(r) != len(SPLIT_COLS) for r in split):
            return [], [], errors + [f"{f}: '## Fields': wrong number of cells"]
        parsed = [parse_models(r[2]) for r in split]
        errors += [f"{f}: {r[0]}: {e}" for r, (_, e) in zip(split, parsed) if e]
        fields, applies = [r[:2] + r[3:] for r in split], [a for a, _ in parsed]
        errors += check_split(f, fields, applies)
    if any(len(r) != len(FIELD_COLS) for r in fields):
        return [], [], errors + [f"{f}: '## Fields': wrong number of cells"]
    gb = []
    if GB in bodies:
        own = fields
        if not gb_file:  # its table leaves out what a gridboss- file explains, and has one meaning per register
            picked = [r[:2] for r in find_table(bodies[GB], GB_COLS) or []]
            own = [r for r in fields if r[:2] in picked]
            for reg in sorted({r[0] for r in own if [o[0] for o in own].count(r[0]) > 1} if applies else ()):
                errors.append(f"{f}: {reg}: more than one meaning for {GB}")
        rows, errs = model_table(f, GB, bodies[GB], GB_COLS, own, GB_CONFIDENCE)
        errors += errs
        gb = [[reg, field, name] + r[2:] + [source]
              for (reg, field, name, _, source), r in zip(own, rows or [])]
    if gb_file:
        return [], gb, errors
    models = []
    for m in MODELS:
        own = [r for r, a in zip(fields, applies) if m in a] if applies else None
        rows, errs = model_table(f, m, bodies[m], MODEL_COLS[space], fields, CONFIDENCE, own)
        errors += errs
        if rows is None:
            continue
        if applies:  # line the rows up with '## Fields' again
            left = iter(rows)
            rows = [next(left) if m in a else r[:2] + ["—", "—", "—", "no", OTHER, "no" if space == "IR" else "—"]
                    for r, a in zip(fields, applies)]
            errors += [f"{f}: {m}: {r[0]} is marked unconfirmed, so it must be rated low"
                       for r, a in zip(rows, applies) if a.get(m) is False and r[6] != "low"]
        models.append(rows)
    if len(models) != len(MODELS):
        return [], gb, errors
    out = []
    for i, (reg, field, name, _, source) in enumerate(fields):
        per = [rows[i] for rows in models]
        ratings = [r[6] for r in per]
        out.append([reg, field, name] + [merge([r[c] for r in per], ratings) for c in (2, 3, 4)]
                   + [x for r in per for x in (r[5], r[6])] + [source]
                   + [r[7] if space == "IR" else "—" if reg.startswith("HR") else "no" for r in per])
    return out, gb, errors


def check_cells(cells, f):
    """Errors in one row's cells (COLS order)."""
    errors, l = [], " | ".join(cells)
    if re.search(r"\b[A-Z]+_\d+\b", "".join(cells[TRACED[0]:TRACED[-1] + 2])):
        errors.append(f"{f}: placeholder left in row: {l[:70]}")
    for t in TRACED:
        if cells[t + 1].lower().startswith("n/a") and not cells[t].lower().startswith("no"):
            errors.append(f"{f}: an n/a (never served) field can't be traced: {l[:70]}")
    for v in (cells[i] for i in HOMES):
        if not v.lower().startswith(HOME):
            errors.append(f"{f}: home cell must start yes/no/—: {l[:70]}")
        elif cells[0].startswith("HR") != (v == "—"):
            errors.append(f"{f}: home cell is — for HR rows only: {l[:70]}")
    return errors


def check_gridboss(gb_rows):
    """(the served registers no file covers, errors) of the GridBOSS ownership rules."""
    served = {(space, n) for space, nums in GB_SERVED.items() for n in expand(nums)}
    owner, errors = {}, []
    for _, c, f in gb_rows:
        label, regs = " | ".join(c)[:70], reg_numbers(c[0])
        if not regs:
            errors.append(f"{f}: {GB}: no register number in: {label}")
        if c[7].startswith("n/a") and not c[6].lower().startswith("no"):
            errors.append(f"{f}: {GB}: an n/a field can't be traced: {label}")
        if c[7] == "n/a (not served)":
            errors += [f"{f}: {GB}: {s} {n} is served but marked not served: {label}"
                       for s, n in sorted(regs & served)]
            continue
        errors += [f"{f}: {GB}: {s} {n} isn't served (GB_SERVED): {label}" for s, n in sorted(regs - served)]
        for reg in sorted(regs & served):
            if owner.setdefault(reg, f) != f:
                errors.append(f"{f}: {GB}: {reg[0]} {reg[1]} already belongs to {owner[reg]}")
    return served - set(owner), errors


def spaces(text):
    """{space: the text with only that space's generated tables} of one file, so that each can be read on its own."""
    heads = [[c.lower() for c in h] for h in (FIELD_COLS, SPLIT_COLS, *MODEL_COLS.values())]
    kept, tables, lines, i = [], [], text.splitlines(), 0
    while i < len(lines):
        j = i + 1
        if lines[i].startswith("|") and [c.lower() for c in split_row(lines[i])] in heads and j + 1 < len(lines):
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            tables.append((len(kept), lines[i:j]))
        elif lines[i].startswith("## "):
            kept.append(lines[i])
        i = j
    out = {}
    for space in ("IR", "HR"):
        here = [(at, t) for at, t in tables if t[2].startswith(f"| {space} ")]
        if here:
            sections = [[h] + [l for at, t in here if at == n for l in t + [""]] for n, h in enumerate(kept, 1)]
            out[space] = "\n".join(l for s in sections if len(s) > 1 or s[0] != f"## {GB}" for l in s)
    return out


def collect():
    rows, gb_rows, errors = [], [], []
    # our own Daybreak registers are still one file per block, with hand-written tables
    paths = sorted(set(glob.glob(os.path.join(TOPICS, "*.md"))) - {os.path.join(TOPICS, "README.md")}) + sorted(glob.glob(os.path.join(DIR, "[IH]R*.md")))
    for path in paths:
        f = os.path.relpath(path, DIR)
        gb_file = os.path.basename(f).startswith("gridboss-")
        with open(path, encoding="utf-8") as h:
            text = h.read()
        names, want = re.findall(r"^## (.+)$", text, re.M), GB_SECTIONS if gb_file else SECTIONS
        if names != want and (gb_file or [n for n in names if n != GB] != want or names[6:7] != [GB]):
            errors.append(f"{f}: sections must be {', '.join(want)}{'' if gb_file else f' (optionally {GB} after {MODELS[-1]})'}; found {', '.join(names)}")
        for h in re.findall(r"^#+ .*\b20\d\d-\d\d\b.*$", text, re.M):
            errors.append(f"{f}: date in heading (put it in History): {h}")
        for space, part in spaces(text).items():
            new, gb, errs = collect_by_model(f, part, space, gb_file)
            errors += errs
            for cells in new:
                errors += check_cells(cells, f)
                rows.append((reg_key(cells[0]), cells, f))
            gb_rows += [(reg_key(c[0]), c, f) for c in gb]
    rows.sort(key=lambda r: r[0])
    gb_rows.sort(key=lambda r: r[0][:2])  # keep a file's own order within a register
    uncovered, errs = check_gridboss(gb_rows)
    return rows, gb_rows, uncovered, errors + errs


def tranches():
    """HR number -> one tranche per model, from write-order.md's per-register table."""
    out, errors = {}, []
    text = open(ORDER, encoding="utf-8").read() if os.path.exists(ORDER) else ""
    m = re.search(r"## Per-register tranche table\n(.*?)(?=\n## |\Z)", text, re.S)
    if not m:
        return out, ["write-order.md: no '## Per-register tranche table'"]
    for l in m.group(1).splitlines():
        cells = split_row(l) if l.startswith("| HR ") else []
        if len(cells) == 1 + len(MODELS) and re.fullmatch(r"HR \d+", cells[0]):
            out[int(cells[0][3:])] = tuple(cells[1:])
        elif l.startswith("| HR "):
            errors.append(f"write-order.md: bad tranche row: {l[:70]}")
    if sorted(out) != list(range(260)):
        errors.append("write-order.md: the tranche table must list HR 0-259 once each")
    return out, errors


def tranche_cells(reg, table):
    """The tranche cells of one field's reg cell ("HR 110 bit 10", "HR 76-81", "IR 5")."""
    m = re.match(r"HR (\d+)(?:-(\d+))?\b", reg)
    if not m:
        return ["—"] * len(MODELS)
    lo = int(m.group(1))
    hi = int(m.group(2)) if m.group(2) else lo
    cols = []
    for i in range(len(MODELS)):
        vals = []
        for r in range(lo, hi + 1):
            v = table.get(r, ("—",) * len(MODELS))[i]
            if v not in vals:
                vals.append(v)
        cols.append(" / ".join(vals))
    return cols


def render(rows, table):
    def yes(cols):
        return [sum(1 for _, c, _ in rows if c[i].lower().startswith("yes")) for i in cols]
    traced, traced18, traced6k, _ = yes(TRACED)
    home, home18, home6k, _ = yes(HOMES)
    _, assessed18, assessed6k, assessedxr = [
        sum(1 for _, c, _ in rows if c[i] not in ("—", "-", "") and c[i + 1] != OTHER) for i in TRACED]
    out = [
        "# Dongle register fields — combined provenance table",
        "",
        "**Generated** by [`tools/dongle_fields.py`](../../../tools/dongle_fields.py)",
        "from the `## Fields` and per-model tables of every per-register file in this directory —",
        "do not edit by hand; edit the owning file (last column) and regenerate.",
        "Column meanings, the confidence scale and what *traced* means are defined in",
        "[`provenance.md`](provenance.md). Firmware: ceaa-07xx (12000XP),",
        "FAAB-1Bxx (18kPV), ccaa-xx12xx (6000XP) and FCAA-07xx (XR 60); `—` in a",
        "model's column = not yet assessed on that model.",
        f"`{OTHER}`: the register holds something else on that model, which has its own row.",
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
        f"XR 60: {assessedxr} assessed. It has no LCD, so nothing is traced, no home page exists",
        "and only a setting that the EG4 Connect app lists can be above medium",
        "(see provenance.md).",
        f"Main overview (home) page: {home} fields on the 12000XP, {home18} on the 18kPV,",
        f"{home6k} on the 6000XP (the `12000XP home` / `18kPV home` / `6000XP home` columns;",
        "the 6000XP's from its manual, LCD-traced where marked; see provenance.md).",
        "The four `write tranche` columns give the order a holding-register writer must",
        "follow on each model (write lower tranches first; `—` = not writable;",
        "`?` = writable, order not assessed). They come",
        "from [`write-order.md`](write-order.md), which explains the tranches and the",
        "value-dependent order inside a tranche-4 group. No delay is needed between tranches:",
        "a write's rewrites can be read as soon as its reply arrives (write-order.md, Timing).",
        "",
        "| " + " | ".join(HEADER + TRANCHE_HEADER) + " | file |",
        "|" + "---|" * (len(COLS) + len(TRANCHE_HEADER) + 1),
    ]
    for _, c, f in rows:
        out.append("| " + " | ".join(c + tranche_cells(c[0], table)) + f" | [{os.path.basename(f)[:-3]}]({f}) |")
    return "\n".join(out) + "\n"


def render_gridboss(rows, uncovered):
    total = sum(len(expand(n)) for n in GB_SERVED.values())
    out = [
        "# GridBOSS register fields",
        "",
        "**Generated** by [`tools/dongle_fields.py`](../../../tools/dongle_fields.py) from the",
        "`## GridBOSS` section of every register file that has one. Do not edit by hand; edit the",
        "owning file (last column) and regenerate.",
        "",
        "⚠️ **Separate from [`fields.md`](fields.md) on purpose.** Many numbers mean something else on a",
        "GridBOSS, so never apply an inverter's field to it, or the reverse. Firmware:",
        "`IAAB-16xx_20250925_APP_preENC` ([`docs/62`](../../62-gridboss-iaab.md)). Ratings follow",
        "[`provenance.md`](provenance.md); `n/a (inherited)` means the register is served but does",
        "nothing on this device.",
        "",
        f"**Coverage:** {total - len(uncovered)} of the {total} served registers are documented here.",
        "Not covered yet:",
        "",
    ]
    for space in ("IR", "HR"):
        out.append(f"- **{space}:** {ranges(n for s, n in uncovered if s == space) or 'none'}")
    out += ["", "| " + " | ".join(GB_HEADER) + " |", "|" + "---|" * len(GB_HEADER)]
    out += ["| " + " | ".join(c) + f" | [{os.path.basename(f)[:-3]}]({f}) |" for _, c, f in rows]
    return "\n".join(out) + "\n"


def main():
    if any(a in ("-h", "--help") for a in sys.argv[1:]):
        print(__doc__)
        sys.exit(0)
    rows, gb_rows, uncovered, errors = collect()
    table, terr = tranches()
    errors += terr
    for e in errors:
        print("error:", e, file=sys.stderr)
    outputs = [(OUT, render(rows, table), len(rows)),
               (OUT_GB, render_gridboss(gb_rows, uncovered), len(gb_rows))]
    for path, text, count in outputs:
        name = os.path.basename(path)
        if "--check" in sys.argv:
            cur = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
            if cur != text:
                print(f"error: {name} is stale; run tools/dongle_fields.py", file=sys.stderr)
                errors.append("stale")
        else:
            with open(path, "w", encoding="utf-8") as h:
                h.write(text)
            print(f"wrote {os.path.relpath(path, ROOT)}: {count} fields")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
