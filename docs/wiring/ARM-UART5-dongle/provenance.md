# Register provenance — how each IR/HR field is sourced, traced and rated

This file defines **how every topic file in this directory states where
its facts come from and how sure we are**. Each `IR*`/`HR*` file carries a
`## Provenance & confidence` section in the format below, so that a downstream
consumer (e.g. the `lxp-esphome` register TSVs) can take name, unit, scale and
enum values straight from here and know which ones are proven.

## The sources

Two different vendor PDFs feed this directory. **Always name which one**, never a bare "PDF":

| key | source | what it gives | how cited |
|---|---|---|---|
| **Modbus PDF** | *EG4 18kPV-12LV Modbus RTU Protocol* (`lxp-factory/EG4-18KPV-12LV-Modbus-Protocol.pdf`) | register number, spec name, unit/scale, range, enum values | "Modbus PDF p.N" |
| **Manual PDF** | the model's own **user manual**: `lxp-factory/EG4-12000XP-Manual.pdf` (12000XP, v1.2.2; other revisions below), `lxp-factory/18kpv/EG4-18KPV-12LV-Manual-1.pdf` (18kPV, v2.7.6), plus the older 18kPV revisions below, or `lxp-factory/6000xp/EG4-6000XP-Manual.pdf` (6000XP, v1.7.3; older revisions below) | user-facing label, definition, defaults, ranges, option lists | "12000XP manual p.N" / "18kPV manual p.N" (v2.7.6) / "18kPV manual v2.4.2 p.N" (older revision), **printed page number** (12000XP: PDF page = printed + 4; 18kPV v2.7.6: printed = PDF page − 2; 6000XP v1.7.3: printed = PDF page − 3) |
| **18kPV LCD Menu Map** | `lxp-factory/18kpv/EG4-12kPV-and-18kPV-Menu-Map.pdf` (EG4, Jul 2024, LCD v13), which the 18kPV manual v2.7.6 links from its p.52 *LCD Menu Map* QR code. **Counts as part of the 18kPV manual** (owner decision, 2026-12) | every LCD page pictured, and a glossary of the Data-page and settings labels with units (pp.14-19) | "18kPV LCD Menu Map p.N" |
| **HMI** / **LCD** | the model's own front panel driven by its factory image: the **12000XP HMI** (`ceaa-07xx`, ARM-drawn screen, run in our emulator) or the **18kPV LCD** (`FAAB-1Bxx`, a DWIN smart LCD, see below) | on-screen label, rendered unit + decimals, enum option text, which page | screen path (e.g. `Settings › Application › p2/4`) / LCD page + VP |
| **Trace** | our firmware RE linking the ends | which RAM a register is served from, and which HMI/LCD field renders that same RAM | function/RAM addresses |

### 18kPV panel photo

A photo of the home page of a **physical 18kPV** running `FAAB-1Bxx` (the panel reads
`LCD Version: 12`; clock 2024-08-01), supplied by the repo owner and kept privately in
`lxp-factory/18kpv/photos/`. The owner accepted it (2026-12) as the 18kPV LCD's real
rendering, so it counts as **HMI/LCD** evidence for the fields it shows. Where it differs from
the `14_` display-config files, the photo wins: those files are evidently not what this panel
runs. It settled the home-page power format ([docs/31 Q16](../../31-factory-quirks.md)):
whole `W`, no decimal, which also happens to match the Modbus PDF. Cite it as "18kPV panel photo".

| home field | shown | VP | register |
|---|---|---|---|
| PV lines 1-3 | `346.8V 3632W`, `343.1V 3568W`, `333.5V 3564W` | `5000`/`5002`, `5001`/`5003`, `500F`/`5021` | IR 1-3, IR 7-9 |
| battery | `0%`, `0.0V`, `19W` | `5012`, `5013`, `5018` | IR 5, IR 4, IR 10/11 |
| grid | `59.99Hz`, `253.4V`, `10527W` | `5035`, `5034`, `503A` | IR 15, IR 12, IR 26/27 |
| UPS | `0W`, `252.9V`, `59.99Hz` | `505F`, `505B`, `505E` | IR 24, IR 20, IR 23 |
| house | `0W` | `504D` | IR 114 (settled later by emulation, see [IR 68-139](topics/diagnostics.md)) |
| status | `Notice` with a red dot | `5010` | IR 60-63: icon 120 `Normal` (both words 0), 121 `Notice` (a warning bit), 122 `Error` (a fault bit; wins over a warning) |

`Pgen` (VP `5056` @392,117, IR 123/153, just below `Notice`) is blank: AC couple is off on this unit, so the
filler writes 0 there. Earlier notes said `Pgen`'s spot showed `Notice`; that was the status icon (VP `5010` @416,70).
The generator power's unit was later settled without it: in generator mode the grid-block field `503A` above carries
IR 123 ([IR 121-126](topics/generator.md#18kpv)).

### 18kPV AC-couple screenshot

A second picture of a **physical 18kPV**'s home page, supplied by the repo owner (2026-12; the source unit isn't
recorded) and kept privately as `lxp-factory/18kpv/photos/18kPV-LCD-home-ACcouple-LCDv14-2024-10-01.jpg`. The
panel reads `LCD Version: 14`; clock 2024-10-01; off-grid (grid `0.00Hz 0.0V 0W`); AC couple running. It counts as
**HMI/LCD** evidence like the first photo. Cite it as "18kPV AC-couple screenshot". New over the first photo:

| home field | shown | VP | register |
|---|---|---|---|
| AC-couple block | PV + string-inverter icon (icon 382), `1407W`, arrow down to the inverter | `505A`, `5056`, `50AA` | HR 179 bit 11 / IR 77 bit 2 (icon), **IR 153** (W), IR 77 bit 1 (arrow) |

It shows `Pgen` (VP `5056`) as whole `W`, the last home power field whose format was unseen
([IR 153-235](topics/ac-couple-smart-load.md#the-ac-couple-block-on-the-18kpv-home-page-screenshot--lcd-files)).
The other fields (PV `0.4V 0W` …, battery `78% 53.6V 1066W`, UPS `381W 242.4V 60.00Hz`, house `0W`, energy panel)
render as on the first photo.

### 6000XP panel photos

Two photos of **physical 6000XP** home screens, supplied by the repo owner (2026-12) and kept privately in
`lxp-factory/6000xp/photos/`. Neither firmware build is recorded. They count as **LCD** evidence for the
fields they show: values a running unit puts on the panel, in the layout the emulated `ccaa-xx12xx`
render gives. Cite them as "6000XP panel photo 1" and "6000XP panel photo 2"; the field-by-field check is in
[docs/57](../../57-6000xp-modbus-surface.md#real-unit-check-two-6000xp-panel-photos).

| photo | file | shows |
|---|---|---|
| 1 | `6000XP-LCD-home-ccaa-xx12xx-2026-12.jpg` | split-phase, lithium, generator input, UPS enabled, Normal: PV1 `353 V`, battery `53.5 V`, GEN `0 Hz`, UPS2 `120 V`, load `5 %` (L2) |
| 2 | `6000XP-LCD-home-STA11-bypass-2026-12.jpg` | single-phase 230 V, status `STA : 11` (bypass): GRIDA `234 V`, UPS `234 V`, load `3.25 kW` / `65 %`, battery `49.9 V`, PV1 `181 V` |

They confirm format and placement (unit, decimals, which area) on a real unit. The ratings already rest on
the emulated LCD trace and the manual, so the photos are cited in those cells but move none of them.

### Older 18kPV manual revisions

`lxp-factory/18kpv/` also holds three older revisions of the same 18kPV user manual. They are the
model's own manual, so they are rating signals like v2.7.6. Cite them by version.

| file | printed page | what it adds over v2.7.6 |
|---|---|---|
| `EG4-18KPV-12LV-Manual-2.4.2.pdf` | PDF page − 4 | **Data-page figures** (p.76: Solar, Battery, Grid, UPS and Other, labels only, in the yellow V18-style theme); fault/alarm status and record figures (p.77); the Monitor Center glossaries (Chart p.59, Energy p.60) |
| `EG4-18KPV-12LV-Manual-2.1.pdf` | PDF page | the same Data-page figures (p.81) and glossaries (pp.61-62) |
| `EG4-18KPV-12LV-Manual-1.3.0.pdf` | PDF page − 1 | the same Data pages from an earlier, green-theme LCD build (p.57); the glossaries (pp.44-45) |

How to use them:

- **The Data-page figures show labels, not values.** They are manual agreement on a field's **name**
  (the label and its position on the page), and on a unit only where the label itself carries one
  (`Tcellmax(°C)`, `T0/T1(°C)`). They never prove a unit or decimals.
- **Glossaries count** (owner decision, 2026-12). A glossary in the model's manual, such as the
  Monitor Center glossaries here or the [18kPV LCD Menu Map](#the-18kpv-lcd-menu-map)'s, is manual
  evidence for a field's **name** and, where the entry states one, its **unit** (not its decimals,
  which come from the LCD rendering). It must define the same quantity as the LCD field (same input,
  same leg, same direction); say so under *Names and terminology* when the glossary's wording differs from the
  LCD's. The spirit of the rule: printed EG4 material for the model that confirms a feature exists and
  improves our naming and understanding of it.
- **An older revision pictures an older LCD build.** Match by label and block, not by pixel. Where an
  old figure differs from the V18 LCD (e.g. it lacks the Grid page's `Pgen`), the V18 LCD wins and
  the difference is a note, not a conflict.
- The v2.4.2/2.1 *Installer Settings* chapter describes the **web** settings pages. It is manual text
  for a setting's name, unit and purpose, but it isn't an LCD figure. It is also a Monitor Center
  document, so since 2026-12 it raises a medium setting to **high**
  ([Monitor Center documents](#monitor-center-documents-owner-decision-2026-12)).

The **Trace** is what makes an HMI observation count for a *register*: the label
`Vpv1:` on screen is evidence for **IR 1** only because the IR 1 getter and the
Solar-tab row read the **same RAM** (`0x2000cea8`), with a known transform each way.

### Other 12000XP manual revisions

Every "12000XP manual p.N" and "Fig 14.x" in this directory cites **v1.2.2**
(`lxp-factory/EG4-12000XP-Manual.pdf`). `lxp-factory/12000xp/` holds eight other
revisions: 1.1.1, 1.1.2, 1.1.3, 1.1.4, 1.1.6, 1.1.9, 1.2.1 and 1.2.3 (on lxp-factory's
`claude/intelligent-edison-c8b3bd` branch until merged). Its `README.md` lists each one's size,
pages and source. Revisions 1.0, 1.1.5, 1.1.7, 1.1.8 and 1.2.0 haven't been found.

- **They add no rating evidence (checked 2026-12).** The LCD chapter's text (Data, Notice and
  Settings menus) and its HMI screenshots are the same in every revision, and so is the Monitor
  Center chapter, apart from the points below. None of the 12000XP fields rated below high is
  described in any revision. Don't re-search them for those fields.
- **v1.2.3 renumbered the manual.** EG4's download link now serves 1.2.3. In it the LCD chapter is
  §12, not §14 (Fig 14.x → Fig 12.x). Its printed page = PDF page − 3, not − 4, and the
  LCD chapter is printed 3 pages earlier (Data › Solar tab: v1.2.2 p.49, v1.2.3 p.46). Keep
  citing v1.2.2. If you cite 1.2.3, name the version.
- **Earlier wording that differs:**
  - *ISO Enable* (HR 21 bit 12): 1.1.1-1.1.6 describe it as a PV ground-fault interrupter
    toggle; from 1.1.9 it is PV insulation detection. It is the same setting, so it isn't
    evidence for `GFCIEn` (HR 21 bit 13).
  - *Fan count* (HR 246): the Monitor Center text in 1.1.1-1.1.3 has fans 1-2; later
    revisions have fans 1-5.
  - *Max. generator input power* (HR 177): the single-inverter range is 0-18,000 W up to 1.1.3
    and 0-15,000 W from 1.1.4 (default 18000 W → 15000 W).
  - The AC and generator charge-start voltage floor is 39 V up to 1.1.3 and 38.4 V from 1.1.4.

### Other 6000XP manual revisions

Every bare "6000XP manual p.N" cites **v1.7.3** (`lxp-factory/6000xp/EG4-6000XP-Manual.pdf`, printed page =
PDF page − 3). `lxp-factory/6000xp/manuals/` holds six older English revisions (1.1.7, 1.3, 1.3.1, 1.6.0,
1.6.3, 1.7.2) and the Spanish 1.7.1; its `README.md` lists each one's size, pages and source. They are the
model's own manual, so they are rating signals like v1.7.3. Cite them by version ("6000XP manual v1.6.3
p.27"). In 1.1.7, 1.6.3 and 1.7.2 the printed page is also PDF page − 3. The full diff is in
[docs/53](../../53-6000xp-manual-revisions.md).

- **The one chapter that adds evidence: the Monitor Center settings (v1.1.7-v1.6.3, dropped in v1.7.x).**
  v1.7.1 "removed redundant EG4 Monitor Center information". Before that, two sections (*End User
  Settings* and *Installer Settings*; v1.6.3 §6-7, pp.24-32) defined each **web** setting by name,
  with ranges and some enum values. Like the 18kPV's *Installer Settings* chapter, this is manual text
  for a setting's name, unit and purpose. On its own (no LCD field) it gives **medium**, and as a
  Monitor Center document it raises that medium to **high**
  ([Monitor Center documents](#monitor-center-documents-owner-decision-2026-12)). It added a rating signal for HR 21 bit 9 (`Normal / Standby`), HR 149-151 (equalization) and HR 0
  bits 10-14 (`Lead-acid Capacity`, a selection; the LCD then traced it). The resume margins
  "EOD + 3 V" / "EOD SOC + 10 %" (v1.3-v1.6.3) match the HR 253/254 code defaults, and so does
  v1.7.3's own spec table (p.2), which the HR 253/254 cells had missed.
- **The LCD settings chapter barely changed.** Settings 01-29 read the same from 1.1.7 to 1.7.3, and
  30-32 (GEN Boost, Smart Load, AC Couple) appear in 1.6.0. Settings 16, 23 and 33-37 are in no
  revision. The only content changes:
  - setting 12's EOD voltage top is 56 V in 1.1.7 and 58 V from 1.3;
  - setting 19 (`PV Off-Grid`) and 27 (`PV Isolation Protection`) default to enable in 1.1.7, and to
    disable from 1.3;
  - setting 21 drops `3PH` in 1.3/1.3.1 and brings it back in 1.6.0, when the phases are renamed from
    R/S/T to U/V/W.
- **The status, warning and fault code tables add nothing.** Every revision has the same code set;
  1.6.0 adds the status-code table and fuller wording, which v1.7.3 keeps.
- **Ranges that differ from v1.7.3.** The web settings give the discharge current limit as 1-110 A (the
  write limit; v1.7.3's LCD table says 10-140 A), AC charge current as 0-100 A, generator charge current
  as 0-60 A and the maximum generator input power as 0-7,370 W (the write limit; v1.7.3 says 7369).
  These are noted in the rows; they change no rating.

### Which sources can earn which rating

**Only the Manual PDF and the HMI/LCD (traced) are rating signals.** "Manual" means the model's own user manual (any revision), for the 18kPV the LCD Menu Map it links, the **LuxPower twin's manual** under the rule below, **Monitor Center pages fetched for that model** ([rule](#monitor-center-documents-owner-decision-2026-12)), and **the EG4 Connect app's settings for that model** ([rule](#eg4-connect-app-owner-decision-2026-12)); nothing else (owner decision, 2026-12). One addition below, the **battery firmware** rule, can give a medium. The Modbus
PDF is the register list we start from and a source of hints for where to look,
but it is not evidence on its own: it was written for another model and is often
wrong about units, ranges and which registers are served. It can only **boost a
high to a very high**, by agreeing with what the manual and the HMI/LCD already
show.

**When the HMI/LCD and the model's manual agree on what a field is, the Modbus PDF
doesn't override them**, even on meaning (owner decision, 2026-12). Rate the field on the
model's own two sources (**high**) and note the Modbus PDF's meaning under
*Names and terminology* or *Conflicts*. This covers reused slots such as the 18kPV's IR 14, 21/22, 67 and 140-145,
whose old-manual figures show the LCD's labels. A meaning that only the LCD backs, with the
manual silent, still stays **conflict**.

**Unit and precision disagreements with the Modbus PDF don't count against a field**
once the unit and precision are proven end to end through the HMI/LCD
rendering. "Proven" means the register's raw value and the rendered digits are
linked by the traced transform (seed a value, see it rendered with that unit
and number of decimals). Such a disagreement is then noted under
*Names and terminology* or *Conflicts* rather than rated **conflict**, and the Modbus PDF still counts as
agreeing on the field's meaning. A disagreement with the **Manual PDF**, or
between the HMI/LCD and the manual, remains a **conflict**.

The same goes for **range, default and value-list** disagreements that exist only
against the Modbus PDF: when the model's own HMI/LCD and manual agree, the
attribute is rated on those two and the Modbus PDF difference is a noted
discrepancy. If only the HMI/LCD covers it, it is medium. A Modbus PDF value
that neither the HMI/LCD nor the firmware accepts is rated low on its own.

### LuxPower twin manuals (owner decision, 2026-12)

Each model is a rebadged LuxPower unit running the same firmware family
([docs/54](../../54-luxpower-vs-eg4-firmware.md)), so LuxPower's manual for the twin counts as a
manual source for that model. It is used **where the EG4 manual is silent or vague** on a detail:

| model | LuxPower twin manual (private store) | how close the firmware is |
|---|---|---|
| 6000XP | SNA-US 6000, `UM-SNAUS01001` (2024-10-29; also `1.0-AA` 2023) — `lxp-factory/6000xp/oem-luxpower/` | byte-identical (`ccaa-1C1212`); the newest release differs in 3 bytes |
| 18kPV | LXP-LB-US 12K, `UM-LXPUS02001E01` (2025; also `1.0-AA` 2023) — `lxp-factory/18kpv/oem-luxpower/` | byte-identical (`FAAB-1Bxx`); other releases differ in single constants |
| 12000XP | SNA-US 12K, `UM-SNAUS02001` (2024-10-11) — `lxp-factory/12000xp/oem-luxpower/` | identical through `ceaa-05xx`. EG4's `07xx` was built on Lux `06xx` with new settings (HR 75, 201, 253, 254), different defaults and a diverged DSP (`xx09`) |

The other two models have no twin manual to use ([docs/54](../../54-luxpower-vs-eg4-firmware.md#the-gridboss-and-the-xr-60)):
LuxPower's catalogue covers the GridBOSS's twin, but a catalogue isn't a manual, so it's no rating signal.

Cite it as "Lux SNA-US 6000 manual p.N", "Lux LXP-LB-US 12K manual p.N" or "Lux SNA-US 12K
manual p.N" (printed page). The comparison of the 6000XP and 18kPV manuals with EG4's is in
[docs/55](../../55-luxpower-manuals-vs-eg4.md).

- **Same weight as the EG4 manual.** HMI/LCD (traced) + Lux manual agreeing is **high**, exactly as
  with the EG4 manual. The Lux manual with no traced HMI/LCD field is **medium**. Two manuals
  agreeing with each other are still one *manual* signal: without the HMI/LCD they stay medium.
- **When the two manuals disagree and we have a firmware trace:** the manual that agrees with the
  trace wins and explains the detail; the other is noted under *Names and terminology* or *Conflicts*. If
  **both** manuals disagree with the trace, the attribute is **conflict**.
- **When they disagree and there is no trace:**
  - **12000XP:** the EG4 manual takes precedence. The 12000XP columns judge the divergent `ceaa-07xx`
    image, which the 2024 Lux manual predates. The Lux reading is noted as a discrepancy.
  - **6000XP, 18kPV:** neither wins; the attribute is **conflict** until a trace settles it.
- **Lux text can be wrong too** (e.g. its 6000XP setting 28 repeats setting 27, and it labels W002
  "AFCI Com failure"). It never overrides a trace.

### Monitor Center documents (owner decision, 2026-12)

The Monitor Center is EG4's cloud site. Its *Remote Set* and *Working Mode* pages write the holding
registers through the dongle, and its *Monitor* and *Data* tabs show the input registers. Two kinds of source, with different standing:

- **Fetched from the live site for a model: trusted as much as that model's own manual, for that model only.** This covers its settings, live-data, data and
  history pages, and what the site's scripts do for it.
- **The general Overview PDF: background only.** It covers every hybrid model at once. Cite it for context and wording, but it raises no rating.

| source | where | standing |
|---|---|---|
| **Settings pages** (*Working Mode*, *Remote Set*) fetched for a 12000XP (`ceaa-0202`, `ceaa-0507`), an 18kPV (`FAAB-1B1C`) and the GridBOSS, with their scripts. The owner also saved a 12000XP and an 18kPV *Working Mode* page | `lxp-factory/firmware_archive/eg4_tour/pages/maintain_*` and `scripts/`; `lxp-factory/monitor-center/EG4-Monitor-Center-WorkingMode-12000XP.html` (md5 `bc167de9cd78c54778b033f15364b5bd`), `…-18kPV.html` (md5 `8bbace50762a35727848967364c36e90`), `site-scripts/` | the model's manual, **for that model** |
| **Live-data page** for the 12000XP and 18kPV | `eg4_tour/pages/monitor_inverter@*`, `eg4_tour/scripts/monitor/` | the same |
| **Data pages** and stored history for the 12000XP and 18kPV, and the GridBOSS's data page and *Energy* list | `eg4_tour/pages/analyze_*`, `eg4_tour/scripts/analyze/`, `eg4_hunt/pages/analyze_midboxData.html`, `eg4_leads/history_*` | the same |
| **Monitor Center chapter of the model's own manual** | 12000XP manual §16 *Monitor Center Settings* (pp.65-73); 18kPV manual v2.4.2 / v2.1 *Installer Settings* and Monitor Center glossaries; 6000XP manual v1.1.7-v1.6.3 *End User Settings* / *Installer Settings*; GridBOSS manual v2.0.8 §10 (pp.60-65), v2.0.2 and v1.2.2 §9, v1.1.6 §8 | it is the manual |
| **EG4 Monitor Center Overview** v1.1.0 (EG4, 2026; 55 pages) | `lxp-factory/monitor-center/EG4-Monitor-Center-Overview.pdf` (md5 `5f80a4fc53c2ac1adba30380c9d6ce1a`) | **background only** |

**Nothing has been fetched for a 6000XP.** Its Monitor Center evidence is the chapter in its own manual. For the **XR 60** we have the live, data and event pages and two days of
history of a real unit, but no settings page ([below](#a-model-with-no-screen-owner-decision-2026-12)). The [EG4 Connect app](#eg4-connect-app-owner-decision-2026-12) covers both.

What a page fetched for the model gives, the same as the manual's own Monitor Center chapter:

| with | rating |
|---|---|
| a traced HMI/LCD field that agrees | **high**, and **very high** where the Modbus PDF agrees too |
| a firmware trace that shows what the register does or carries, or a trace and the Modbus PDF that agree | **high** |
| only write limits or a default that match the page's | **medium** |

How to apply it:

- **One model's page is never evidence for another.** A page fetched while another unit was selected counts for the model that the page is for: the
  GridBOSS's page came from an account with only a 12000XP and an 18kPV. The site also redirects, so check which page came back. A script's branch for a model we
  fetched nothing for doesn't count either. The 6000XP can still take a 12000XP rating through [rule A](#6000xp-lift-rules-owner-decision-2026-12), which compares the firmware.
- **Same concept.** The Monitor Center item must be the same setting or quantity the register holds,
  tied to it by meaning (as for glossaries): e.g. *Grid Sell Back* is HR 21 bit 15 FeedInGridEn. A
  nearby word isn't enough. Note a wording difference under *Names and terminology* or *Conflicts*.
- **It never overrides a trace or repairs a missing link.** The pages give no register numbers, so our own trace has to tie the register to the item. A field that is medium because
  that link isn't proven (e.g. HR 9's `07` digit and the register are separate constants, or IR 113 on the
  6000XP, whose register isn't what the LCD shows) stays medium.
- **Per attribute.** It raises the attributes it speaks to. The name/meaning always; the unit only
  where it states one that agrees; a value list only where it gives one.
- **A label, a control, a range, a calculation or a reading counts. A bare parameter name in a script doesn't.**
- **Ranges:** use the one that the scripts set, not the one in the page. It is cited on its own, as
  `site` in the data, and never offered, as one page serves every firmware. Findings: [docs/65](../../65-monitor-center-working-mode.md).
- **A column or reading on a data page** counts only where our own trace says the same thing and the site shows it for that model. The site heads every word with the
  Modbus PDF's name whatever the model, so a heading alone is that PDF again, and is sometimes wrong ([docs/65](../../65-monitor-center-working-mode.md#the-live-data-page-and-the-stored-history)).
  A heading that names the quantity but no unit raises the unit only where another page or the model's manual gives that unit for the same kind of reading, and
  our trace proves the scale.
- **Traced keeps its meaning.** A row raised by this rule is traced only where its high rests on an
  HMI/LCD trace (an "HMI render, manual silent" row becomes traced; a firmware-only row doesn't).
- **Cell wording:** `high (Monitor Center 18kPV Working Mode page "<label>"; <the earlier evidence>)`. Name the model's page. Cite the Overview, if at all, "as background".
- The **EG4 Connect app** has [its own rule](#eg4-connect-app-owner-decision-2026-12). The guide to it (a PDF, below) is not a signal.

**History:** at first (2026-12) every Monitor Center document, the Overview included, raised a medium to a high on any model, and none could lift a low. The
owner then narrowed it to the rule above. Every row was rated again: [what changed](../../65-monitor-center-working-mode.md#when-the-overview-stopped-counting). Older notes under
*History* in the topic files describe the first rule.

### EG4 Connect app (owner decision, 2026-12)

EG4's phone app can write a dongle directly (*Offline Mode*), so it carries its own list of settings per model, **with the register and bits of each**.
**A setting on the app's list for a model counts as much as that model's own manual, for that model only.** Read from EG4 Connect 3.0.0; the table
is private (`lxp-factory/eg4-apps/connect-holding.csv`). What it gave: [docs/66](../../66-eg4-connect-app.md).

| counts | doesn't count |
|---|---|
| a setting, read-only field or action button the app shows for a 6000XP, 12000XP, 18KPV, XR60 or GridBOSS, chosen by its own model filter | its input register table and its table of named holding registers: one table for every inverter |
| the label, unit and option list it gives there | the older **EG4 Monitor** app: its lists are per screen, and several models share a screen |
| | the EG4 Connect **guide** (PDF): it covers several models at once |

| with | rating |
|---|---|
| a traced HMI/LCD field that agrees | **high**, and **very high** where the Modbus PDF agrees too |
| the model's own firmware serving that register, and behaviour, write limits or a code comparison that fits the meaning | **high** |
| nothing in the firmware that fits, or only that the register is stored | **medium** |

How to apply it:

- **Why fitting limits are enough here,** when a Monitor Center page needs more: the page gives no register number, so our trace has to supply the link. The app
  gives the number itself.
- **It never overrides a trace.** The 6000XP and 12000XP share one list, so it can be wrong for either: HR 67 and 145 are on it and served by neither, and its scale
  for HR 177 is wrong there. A wrong scale or limit in the app doesn't lower a rating that our trace supports.
- **It is one *manual* signal.** The manual, the Monitor Center and the app agreeing are still one signal, not three.
- **When it contradicts the Modbus PDF on the meaning** and no trace settles it, the attribute is **conflict** (HR 179 bit 3).
- **Per attribute,** as for the Monitor Center: the name always, the unit and the option list only where it gives them.
- **The GridBOSS** has two addresses for many settings, and the app uses the second. It counts for both.
- **Ranges** are `app` in the data: cited, never offered, as one list serves every firmware. [`tools/eg4_app.py`](../../../tools/eg4_app.py) fills them in.
- **Traced keeps its meaning:** the app makes a row traced only where an HMI/LCD trace was waiting for a second signal.
- **Cell wording:** `EG4 Connect (XR 60) has "<label>" here`, then the earlier evidence.

### A model with no screen (owner decision, 2026-12)

**Where a model has no LCD or HMI to trace, the Monitor Center or the EG4 Connect app can make a rating high, if it clearly identifies the register for that model.**
A model that has a screen still needs it: nothing here changes for the 12000XP, 18kPV, 6000XP or GridBOSS. Today the rule covers the **XR 60** only.

| what identifies the register for the model | rating |
|---|---|
| **EG4 Connect** lists the setting or action for the model, with its register | **high**, even where we haven't traced what it does |
| **The Monitor Center** shows the reading for a real unit of the model, and our trace of that model's firmware says the register carries it | **high** |
| **The Monitor Center** has a name for the setting, its scripts give this model a range of its own, and our trace shows the same use | **high** |
| a column heading that our trace contradicts, or that nothing ties to the register | no change |
| a list that isn't per model, such as the site's event names or the app's input table | no change |

- **Never very high.** That needs a screen.
- **Ranges.** This model's manual gives none, so `tools/dongle_data.py --esphome` also accepts what a write takes, narrowed to what the app and the site offer for the model. The same goes for the GridBOSS, which has no screen either and gives few ranges in its manual.
- **`traced` stays `no`,** as it means an HMI or LCD trace.
- **The basis cell still says what we haven't traced.** High is about what the register is, not about how well a setting works.
- **The XR 60's unit** is on EG4's public demo station, fetched 2026-12-23 (`lxp-factory/firmware_archive/eg4_demo/`, private): firmware `FCAA-080A`, a newer release than the
  image we traced. The 200 stored samples cover charging from the grid, discharging to it and standby. PV, generator, off-grid load, faults and warnings read 0 throughout, so
  for those the site gives the name and our trace the rest. What it showed: [docs/65](../../65-monitor-center-working-mode.md#a-real-xr-60).

### Live reports from other owners' units (owner decision, 2026-12)

**A published reading from someone else's GridBOSS counts as a rating signal.** With our firmware trace it gives medium. **Where the reading was compared with what EG4's own site or app
showed for the same field, it raises medium to high**, as a [Monitor Center page](#monitor-center-documents-owner-decision-2026-12) for that model does. The rule covers the GridBOSS only.

Every one of these must hold:

- **A named model and firmware**, and a link that won't move (a commit, not a branch).
- **Read off the unit**, not a register map, a code comment or a name list. If the tool could have filled the value from the cloud, that must be ruled out.
- **A match that can't be chance:** several different values, a setting that was changed and moved the register, or one value too specific to coincide, such as a five-digit energy total. A zero, a default or a
  value that another field matches as well doesn't count.
- **More than a relabelled word, for a holding register.** The site shows the raw word under its own name, and it also prints names that don't apply to the device. So one matching value proves only the
  name. It takes a change, or a truth known another way (the clock against the time of day).
- **Our trace says the same.** A report never overrides a trace, repairs a missing link, or carries over to a register it didn't read (port 1 isn't evidence for port 2).

A register that qualifies is raised attribute by attribute. The row isn't *traced*, and very high stays out of reach.

**Sources used**, at pylxpweb commit `f634bdf` and eg4_web_monitor commit `87431ae`:

| source | unit | what was done |
|---|---|---|
| [`REPORT.md` and `observations.yaml`](https://github.com/joyfulhouse/pylxpweb/blob/f634bdfde672148efedb9ddfd77592e66db04430/docs/registers/live/REPORT.md) | IAAB-1600 | 16 cloud uploads against local Modbus reads of the same moment, 2026-12-21 |
| [`const/midbox.py`](https://github.com/joyfulhouse/eg4_web_monitor/blob/87431ae796b3c8ca2fbdb25f8399d8e45ca9bde6/custom_components/eg4_web_monitor/const/midbox.py), module notes | IAAB-1300 | settings changed one at a time in the site or app, registers read before and after |
| [`gridboss.md`](https://github.com/joyfulhouse/eg4_web_monitor/blob/87431ae796b3c8ca2fbdb25f8399d8e45ca9bde6/llmwiki/40-hardware/gridboss.md), generator section | an owner's unit, firmware not stated | site values against raw registers, before and after a change. Second-hand: we couldn't open the issue it quotes |

### Battery firmware (owner decision, 2026-12)

For a register that passes on what a battery sent, the **EG4 battery's own firmware** is rating evidence for the field's meaning and unit.
Used for [IR 5000-5126](topics/battery-packs.md#what-the-battery-sends).

- **It gives medium,** together with a firmware trace showing that the inverter serves the battery's value unchanged. It doesn't stand in for the
  manual or the HMI/LCD, so it can't reach high.
- **It must show the meaning.** A field whose meaning is only inferred from a common protocol stays low (IR 5000-5001).
- **Models:** 12000XP, 18kPV and 6000XP, whose 48 V class batteries these images are for. **Not the XR 60:** its battery is about 100 V, and
  may send something else.

### Never used fields (owner decision, 2026-12)

A served field, or a bit or bit-field of a served word, rates **n/a (unused)** on a model when the evidence shows that nothing in that model's firmware acts on it. The bar has four parts, and every one must hold on that model's own image:

1. **ARM, static.** Every reader of the field's RAM is listed: `tools/ramxref.py`, plus a literal-pool search for the struct base, so that base-plus-offset accesses through a loaded pointer are caught too. Each reader is one of:
   - the Modbus getter or writer;
   - the factory-defaults writer;
   - the config load, save or flash check;
   - a sanitizer that only keeps the stored value in range.

   For a bit, each remaining reader of the word is shown to mask the bit out: its `ubfx`/`tst`/`ands`/`lsrs` never selects it.
2. **DSP, black-box.** Two different values are each written on a fresh boot, then every ARM → DSP config block is built (blocks 0-11, the full 64-byte frame). Not one byte may differ, residue offsets included. A control register in the same run must move its known byte (HR 21 bit 1 → block 0 `0x2c` on the 12000XP). For a bit, the two values are the boot word and the boot word with that bit flipped.

   **Or, receive-side (amended 2026-12, owner decision):** the bytes move, but every block they land in is shown to be discarded by that model's DSP. The DSP image's config parser is decompiled and its machine code read, and it has no case for those block ids. It must also be shown to be the DSP's only reader of the receive buffer. The cell then names the DSP image as well as the ARM image. Example: 6000XP blocks 8 and 10, which `CCAA-xxxx12` drops ([trace](topics/grid-protection.md#6000xp-the-dsp-discards-the-trip-times)).

   **Or, parsed but never read (amended 2026-12, owner decision):** the DSP parser does handle the block, but the bytes carrying the field land in DSP RAM that nothing reads. Every reader of that RAM is listed from the decompiled image: all resolved references, plus forced disassembly of the leftover non-blank words (`tools/ghidra/DumpRefs.java`, `tools/ghidra/Gaps.java`). The only accesses may be the parser's own stores. Any direct-page access the tool couldn't resolve must be shown to point elsewhere, and no pointer register may be loaded with an address in the range. If the parser stops before the field's bytes, that also counts: the field is never read off the frame. As with the drop case, the cell names the DSP image. Example: HR 59-62 on `CCAA-xxxx15` ([trace](topics/grid-protection.md#hr-59-62-never-used-on-either-model)).
3. **No reachable HMI/LCD field** shows or edits it. If a panel shows it, the user can see it, and that counts as a use.
4. **Release named.** The cell names the image checked, e.g. `ceaa-07xx`. A later release that starts using the field reverses the rating for that release.

**What doesn't count:**
- A clean DSP sweep alone, without the static half, doesn't meet the bar: the ARM might act on the value locally.
- A static "no reader" alone doesn't either: block copies into a DSP frame aren't resolved by the tool.
- A sweep where one of the two values doesn't store proves nothing.
- A model without a push harness can't meet part 2. All four inverters have one: the 18kPV and XR 60 since 2026-12 (`tools/xr60_dsp.py` `blocks()` and `put()`).

**6000XP pass (2026-12, `ccaa-xx12xx_comm_250806`).** Part 2 uses [`tools/dsppush6k.py`](../../../tools/dsppush6k.py).
- **The harness.** The 6000XP's ARM builds the same type-1 config frame as the 12000XP's: builder `sub_0802176a` (`0x41`, type 1, length `0x2c`) and per-block filler `sub_08020a50(buf, 0x14, id)`. Blocks 0-10 carry fields; 11-15 hold only their id. Each write starts from the same fully booted snapshot that `tools/write6k.py` uses, then blocks 0-15 are filled into a buffer pre-set to `0xa5` and compared over `0x200` bytes. Controls: HR 21 bit 1 moves block 0 `0x2c`, as on the 12000XP, and an HR 68 window moves block 4 `0x17`/`0x18`. The "changed" marker (block 0 `0x26`, blocks 3-6 `0x16`) moves only when a pushed bit changes, so a dead bit leaves it alone.
- **The sweep.** All 213 served 6000XP HR fields were run: 128 push, 86 move nothing, and 22 store only one test value.
- **The static half.** For the 86, readers come from `ramxref` plus a literal-pool scan of every struct base from `0x20004000` to `0x20008000` with its offsets. The storage-only functions are:
  - the getter `sub_0803468c` and writer `sub_08036524`;
  - the defaults writers `sub_08014d28`, `sub_080151f8` and the grid-standard `0x08014f56` (constant stores only);
  - the sanitizer `sub_080157ec` (compare-and-clamp).

  For bits, every load of the word was read for its mask. Packed copies count as readers: the peer-frame packer `sub_0801e80a`, and `sub_0802725c`.
- **Result.** 33 cells moved to n/a:
  - HR 21 bits 0, 2, 3, 7, 8, 13, 14;
  - HR 110 bits 1, 2, 4, 12-13;
  - HR 179 bits 1, 3, 4, 5, 6, 7, 9, 10;
  - HR 25, 26, 37, 52, 53, 64-66, 106-109, 148, 225.
- **Excluded:**
  - Fields the LCD shows, by part 3: HR 12-14, 20, 147, 176, 178, 227, 228.
  - Fields with a real consumer, e.g. HR 180, which the AFCI check `sub_080255f8` compares.
  - HR 120 bit 0, at first: the packer `sub_0801e80a` was thought to copy its whole low byte. It masks the bit out, so it moved to n/a later.
- **Follow-up:** unlike the 12000XP, the 6000XP pushes its grid trip times (HR 31/32, 35/36, 39/40, 44/45, 48/49) to the DSP, so the "main period" unit can be traced in the 6000XP DSP image (`CCAA-xxxx12`). **Done (2026-12):** the DSP parser has no case for blocks 8 or 10, so it discards the trip times and trip points ([trace](topics/grid-protection.md#6000xp-the-dsp-discards-the-trip-times)). The owner accepted receive-side proof for part 2, and HR 27-36, 38-40, 42-45, 48 and 49 moved to n/a on the 6000XP.
  - HR 226 bit 15: its second byte `0x20006bdf` isn't traced.
- **HR 59-62 (2026-12):** moved to n/a on receive-side proof. They ride block 8, which `CCAA-xxxx12` drops ([trace](topics/grid-protection.md#hr-59-62-never-used-on-either-model)). The newer `CCAA-xxxx15` parses block 8 but never reads the HR 59-61 word, and stops before HR 62. The owner accepted that as proof (the parsed-but-never-read branch of part 2), so the cells hold on that release too. HR 63 followed on the same evidence (block 8 `0x15`), and on the 12000XP by the standard sweep ([inverter-power](topics/inverter-power.md#never-used-on-the-12000xp-or-6000xp)).

**18kPV pass (2026-12, `FAAB-1Bxx_20240528_App`).** Part 2 uses [`tools/dsppush18k.py`](../../../tools/dsppush18k.py).
- **The harness.** The 18kPV's ARM builds a different frame from the other two models. The sender `sub_08024320` clears a fixed 0x28-byte buffer at `0x2000922c`, writes header `0x43` and three status bytes, then calls the per-block filler `sub_08023064(4)`. The filler stores the block id (`0x20009aec`) at byte 4 and that block's big-endian fields at 5-`0x24`. The sender advances the id, wrapping at 8, so there are blocks 0-7. Each write starts from `tools/write6k.py`'s `Writer18k` snapshot (model code 6, sanitizer run, factory defaults); then blocks 0-7 are filled into the buffer pre-set to `0xa5` and compared over `0x40` bytes. Control: HR 21 bit 1 moves block 5 `0x8`, where the filler packs HR 21's low byte.
- **The sweep.** All 247 served, assessed 18kPV HR fields were run: 132 push, 85 move nothing, and 30 store only one test value.
- **Part 3 first.** Of the 85, every field the LCD traces (the `18kPV traced` column is yes) fails part 3. That leaves 23.
- **The static half.** Readers come from `ramxref` plus a literal-pool scan of every struct base from `0x20008000` to `0x2000a000`. The storage-only functions are the serializer `sub_0803ab14`, the writer `sub_0801c704`, the sanitizer `sub_08017d54` where it only stores a constant or clamps, and the grid-standard defaults `sub_08016d04` (constant stores only).
- **Result.** 2 cells moved to n/a: HR 180 (AFCI arc threshold) and HR 185 (Q(V) `Vref`).
- **Excluded (real readers):**
  - HR 16, 64, 227: the block filler `sub_08023064` reads them, behind a condition the snapshot doesn't meet. A different state could push them.
  - HR 106-109: `sub_080125d8` loads and compares them, so they're live.
  - HR 120 bits 0, 4-5, 6, 7 and HR 225: code at `0x080254f8`, `0x08026d92`, `0x08027f98` (HR 120) and `0x0802528c`, `0x08027902` (HR 225), in or after the DSP-receive task `sub_080245cc`, copies the whole byte or word into another struct (`+0x45`, `+6`), and packed copies count as readers. `sub_0800fe50` and the LCD code also read HR 120.
  - HR 126-131: `sub_0800f908` reads them.
  - HR 133: the writer recomputes HR 99/100 from it, so a write has an effect.
  - HR 228: `sub_0800d4c6` reads it.
- **HR 120 bit 7, followed up (2026-12):** the copies above are a settings sync, and no code acts on the bit ([trace](topics/function-switches.md#generator-charge-type-on-the-18kpv)). It stays low, because this rule counts copies as readers.
- **Not tested:** the 30 one-value fields, and receive-side proof. No 18kPV DSP image was in lxp-factory at the time; `FAAB-xx1C` (Para075 and Para375) is there now.

**Second pass (2026-12, all four inverters):** the fields and the evidence are in [docs/76](../../76-raising-confidence.md#never-used).

- Another model's use, or non-use, of the same register is never evidence.

**Cell format:**
- `n/a (unused: <what was checked>; was <old rating>: <old reason>)`. The old rating stays visible, as for overrides, so the meaning evidence isn't lost.
- `traced` is `no`.
- The description and label rows keep the field's meaning, and say it has no effect on that model.

## Confidence scale

Rate each **attribute** of each field separately (name, unit/scale, values/enum,
range/default), because they are often proven to different degrees. The same scale
applies to every model, each judged on its own image, its own HMI/LCD and its own
manual. One model's manual is never evidence for another model; the LuxPower twin's manual counts as the model's own (see above).

| rating | meaning |
|---|---|
| **very high** | HMI/LCD (traced) and the model's Manual PDF agree, **and** the Modbus PDF agrees too (unit/precision differences proven through the rendering, as above, don't block it) |
| **high** | HMI/LCD (traced) and the model's Manual PDF agree; the Modbus PDF is silent, or disagrees only on something the rendering proves |
| **medium** | one rating signal only: HMI/LCD (traced) with the manual silent (whatever the Modbus PDF says), or the manual with no traced HMI/LCD field. Also HMI/LCD + manual agreeing when the RAM link to the register isn't proven, or firmware trace / black-box test + Modbus PDF (or a live dongle capture, or [battery firmware](#battery-firmware-owner-decision-2026-12), standing in for it) only. These can't reach high without the manual or HMI/LCD, or the model's own [Monitor Center](#monitor-center-documents-owner-decision-2026-12) chapter or page with the same concept, or its settings list in the [EG4 Connect app](#eg4-connect-app-owner-decision-2026-12) |
| **low** | Modbus PDF only (inferred, not traced), or served but only partly usable (e.g. a served word whose bits nothing can set, or a served byte the vendor fills with a constant) |
| **n/a** | the register is **never served** by this model's factory image: the getter reads no RAM and returns a constant, the read is refused with an exception, or the slot is Daybreak-only. **Or it is served but [never used](#never-used-fields-owner-decision-2026-12)**: proven to have no effect anywhere in that model's firmware. Not a confidence statement: there is no factory field to be right or wrong about, or nothing it controls. The cell says which, `n/a (not served)` or `n/a (unused)`; the reason goes under *Why these ratings*. A command register whose writes act isn't `n/a` just because it reads back a constant (12000XP and 6000XP HR 11). An `n/a` row is never traced |
| **conflict** | the HMI/LCD and the manual disagree, or the field's meaning (not just its unit/precision) disagrees with the Modbus PDF and the model's own HMI/LCD and manual don't both settle it: say how |

A **figure in the Manual PDF** that pictures the model's own HMI/LCD page counts as
manual agreement on the label and unit it shows. Examples are the 12000XP manual's
Fig 14.x screens and the 18kPV manual's settings-page and home-screen figures
(pp.30, 47-50), which match our LCD page backgrounds, and the older revisions' Data-page figures (v2.4.2 p.76). The p.30 home-screen figure comes from a slightly older LCD build than V18, so match its fields by block and format, not by pixel. Cite it as "18kPV manual p.N figure".

A row traced on **either** model takes `HMI trace` as its metadata source. A row
traced on neither takes `firmware trace` / `black-box test` /
`EG4-18KPV-12LV-Modbus-Protocol.pdf`, as above.

A real-unit observation (the field read off a real unit's display, against the
dongle) counts as a second rating signal, alongside the manual. Name it as such.

### User overrides

The repo owner can set a rating on either model by decision, where the evidence doesn't reach
it yet. Two uses so far:
- **Provisional boost:** publish a field downstream ahead of a real-unit test.
- **Demotion:** retire a field downstream because a derived value replaces it, or because the setting shouldn't be offered.

An override is written as
`<rating> (user override[, provisional]: <reason>; evidence alone: <evidence rating> (<why>))`,
so the evidence-based rating stays visible. An override never makes a row **traced**:
traced still needs the HMI/LCD trace. A provisional boost is undone if a real-unit
test disagrees. Every override is listed here:

| field | rating | evidence alone | reason |
|---|---|---|---|
| IR 153 Paccouple, **12000XP** | ~~high (provisional)~~ **retired 2026-12** | high | was: publish the AC-couple power. The Monitor Center's live-data page shows it in W beside the AC-couple inverter on this model, so the evidence alone is now high. A real-unit test with an AC-coupled inverter is still wanted |
| IR 153 Paccouple, **18kPV** | ~~high (provisional)~~ **retired 2026-12** | high | was: publish the AC-couple power. As on the 12000XP. A real-unit reading against the dongle is still wanted |
| IR 233 Eaccouple_day, IR 234-235 Eaccouple_all, **12000XP** | ~~high (provisional)~~ **retired 2026-12** | high | was: publish the AC-couple energy, which a downstream load-energy sum subtracts. The site's usage calculation for the 12000XP and 6000XP has it as a term, in kWh, so the evidence alone is now high. A real-unit test is still wanted |
| IR 153 Paccouple, IR 233 Eaccouple_day, IR 234-235 Eaccouple_all, **6000XP** | high (provisional) | low | publish the AC-couple power and energy on the 6000XP as on the 12000XP (owner decision, 2026-12), so the downstream load sums subtract them there too. Rule A doesn't reach them: the two ARMs filter opposite signs of DSP tag 3 `+0x2b` and the two DSPs send it with opposite signs, so the same inflow serves the same value (70/70 with `tools/parity6k.py --settings accouple --dsp-sign`), but no rule A kind covers a sign flipped on both sides ([docs/56 §5](../../56-6000xp-dsp-ingest-vs-12000xp.md#tag-3-0x2b-the-two-dsps-use-opposite-signs-2026-12)). Pending a real-unit test |
| IR 30 Epv3_day, IR 44-45 Epv3_all, **18kPV** | ~~high~~ **retired 2026-12** | very high | was: publish the PV3 energy so the downstream PV energy sum covers all three strings. The [LCD Menu Map](#the-18kpv-lcd-menu-map) p.14 glossary gives `Epv3_day`/`Epv3_all` in kWh, so the evidence alone is now very high and the override isn't needed |
| IR 170 Pload (LOAD), **12000XP** | low | medium | **never publish on the 12000XP** (owner decision, 2026-12): it is easily confused with the home-screen house figure, which is a different value (the Grid-tab `Pload`, no register). Downstream derives load power from the same equation's published terms (`Peps + max(0, Pinv − Prec + Ptouser − Ptogrid − Paccouple)`), so the power and the energy counter sum agree term for term |
| IR 123 GenPower, **18kPV** | ~~high~~ **retired 2026-12** | high | was: publish IR 123 on the 18kPV. The Monitor Center's data page shows `GenPower(r)(W)` for this model, beside the LCD's `Pgen` |
| IR 170 Pload, **18kPV** | high | low | publish IR 170 directly (owner decision, 2026-12). The 18kPV integrates IR 170 into its own Consumption energy IR 171-173 (high on evidence, LCD home `Consumption`), so the power and that energy agree. Accepted knowing it differs from the LCD's power figures (IR 114 + IR 24), exactly except while AC couple is enabled ([IR 153-235](topics/load-power.md#does-ir-170-match-what-the-lcd-draws-emulated)). The equation is proven by emulation; the evidence-alone rating is low because no LCD field shows IR 170 and no manual defines it |
| HR 75 ChgFirstSOCLimit, HR 201 PVChgFirstStopVolt, **12000XP**, **6000XP** | low | HR 75 very high and HR 201 high on the 12000XP; medium and low on the 6000XP | **never publish** (owner decision, 2026-12): they act only in an AC First window, and hand PV to the loads only with hybrid mode on. On the grid selector our readings show (HR 0 bits 0-4 = 1) newer firmware ignores them and older 6000XP firmware wastes the PV ([trace](topics/schedules.md#what-hr-75-and-hr-201-stop-on-the-xps)). Replaces an override that published HR 201 on the 6000XP. The 18kPV keeps its ratings |
| HR 110 bits 5-6 CT ratio, HR 176 MaxGridInputPower, **6000XP** | high | medium | publish them on the 6000XP as on the 12000XP, which rates both high (owner decision, 2026-12). The 6000XP's own panel shows them (settings 23 and 35), and its firmware's write limits are known. Not raised on evidence because no 6000XP manual describes them, no Monitor Center page was fetched for this model, and EG4 Connect shows them only on hybrids. How the firmware holds HR 176 isn't traced, on either model |
| HR 227 SystemChargeSOCLimit, HR 228 SystemChargeVoltLimit, **6000XP** | ~~high~~ **retired 2026-12** | high | was: publish them as on the 12000XP. EG4 Connect has both for this model, with the limits a write takes, beside the panel's setting 36, so the evidence alone is now high. How the firmware holds the limits isn't traced |
| HR 237 GenCoolTime, **6000XP** | high | low | publish the generator cool-down time on the 6000XP (owner decision, 2026-12). Its ARM runs the same timers with the same 0.1 min scale as the 12000XP, whose HMI shows the setting ([trace](topics/generator.md#generator-cool-down)). Not raised on evidence because the 6000XP has no LCD field for it and its manual is silent |
| IR 98 BatCurrent_BMS, **12000XP**, **6000XP** | ~~high~~ **retired 2026-12** | high | was: publish the battery current on every model. The Monitor Center's 12000XP data page shows `BatCurrent(A)` for a lithium battery, and the 6000XP follows by rule A. Not checked on a real unit under load |
| IR 126 b8 ACFirstActive, **12000XP**, **6000XP** | high | medium | publish *AC First window active* (owner decision, 2026-12). Both run the same evaluator, and the bit follows the clock and HR 152-157 over Modbus ([trace](topics/generator.md#ac-first-window-active-ir-126-bit-8)). Not raised on evidence because no screen or manual shows it, and the Modbus PDF calls IR 126 generator energy. It says the clock is inside a window, not that the grid carries the loads. Not checked on a real unit with known window settings |
| IR 77 bit 4 Smart Load active, **12000XP**, **6000XP** | high (provisional) | medium | publish it (owner decision, 2026-12): it tells "port on, nothing drawing" from "port held off", which both read 0 W on IR 232. Both images follow the documented Smart Load rules in 600/600 steps ([trace](topics/ac-couple-smart-load.md#ir-232-on-the-6000xp)). Not raised on evidence because no screen shows it. 12000XP firmware before `07xx` reads 0. Pending a real-unit test |
| IR 232 Psmart, **6000XP** | high (provisional) | low | publish the smart load power as on the 12000XP (owner decision, 2026-12). The same sign gap as IR 153: the two images agree only with the DSPs' opposite signs modelled ([trace](topics/ac-couple-smart-load.md#ir-232-on-the-6000xp)). The owner wants it high on the 12000XP too, where the evidence already gives high, so it isn't marked as an override there. Pending a real-unit test |
| IR 0 State codes `0x01`, `0x02`, `0x08`, `0x20`, `0x28`, `0x40`, `0x60`, `0x80`, `0x88`, `0xC0`, **18kPV** | high | medium; `0x60` low | publish the operating mode as text (owner decision, 2026-12). The DSP's state machine enters each code under the conditions its name states ([trace](topics/operating-state.md#the-18kpv-dsps-state-machine-static-trace--emulated)). Not raised on evidence because the LCD shows only the number and no 18kPV manual lists the codes. No document lists `0x60`, so its name is ours. Not checked on a real unit. `0x04`, `0x0C`, `0x10` and `0x14` were in this row until the site's stored history gave their texts |
| HR 110 bit 10 hybrid mode, **12000XP**, **6000XP** | low | medium; 6000XP low | **never publish** (owner decision, 2026-12): the firmware refuses it on the grid selector our readings show (HR 0 bits 0-4 = 1), and the EG4 manuals don't offer it. It is locked out, not unused ([trace](topics/function-switches.md#is-hybrid-mode-dead-12000xp-and-6000xp)) |
| HR 21 bit 15 FeedInGridEn, HR 103 MaxBackFlow, **12000XP**, **6000XP** | low | very high; 6000XP low | **never publish** (owner decision, 2026-12): the 12000XP manual (p.43) says the unit can't sell back, and normal export needs hybrid mode, which is locked out. Still writable: with AC couple on, HR 21 bit 15 alone keeps AC-coupled PV connected while the grid is present, so surplus could reach the grid ([trace](topics/function-switches.md#is-hybrid-mode-dead-12000xp-and-6000xp)). The 18kPV keeps its ratings |
| IR 26 Ptogrid, IR 36 Etogrid_day, IR 56-57 Etogrid_all, **12000XP**, **6000XP** | low | very high | don't publish (owner decision, 2026-12): with hybrid mode locked out they read 0 unless AC couple and HR 21 bit 15 are both on, even while power flows to the grid ([trace](topics/grid-power.md#export-writer-and-its-gate)). Downstream still reads them internally as terms of its load sums. The 18kPV keeps its ratings |
| HR 23 ConnectTime, HR 24 ReconnectTime, **6000XP** | low | medium | don't publish (owner decision, 2026-12): `CCAA-xxxx12` drops the block that carries them, and `CCAA-xxxx15` uses them only with HR 0 bits 0-4 = 3 or 4 ([trace](topics/grid-protection.md#6000xp-where-they-go)). The 12000XP needs no override: they are n/a (unused) there. The 18kPV keeps its ratings |

Home-column overrides ([the home columns](#the-home-columns-12000xp-home-18kpv-home)), owner decisions 2026-12:

| field | model | home | evidence alone | reason |
|---|---|---|---|---|
| IR 16 Pinv, IR 17 Prec | both | no | yes (flow arrows only) | never on home |
| IR 0 State | 18kPV | yes | no | downstream shows it as the status LED colour |
| IR 78, IR 80 | both | no | no (18kPV: only `trace18k.py` "follows" leads) | confirm they're not on home |

### Real-unit monitoring log

A day of the vendor monitoring server's per-dongle-poll export for a **physical 12000XP**
(about one sample every 4 minutes) was supplied by the repo owner and kept out of both repos. The
unit has **no PV and no generator** connected, so those fields read 0 and say nothing.
The server labels and scales every column per the Modbus PDF. Undo that scaling to get the raw
register word back: e.g. the `vact` column ×10 = IR 14, and the `eGenAll` column ×10 = the
IR 126:125 pair as one 32-bit word. Cite it as "real-unit monitoring log".

It is **black-box evidence from real hardware**: it shows how a served word behaves over time
and across operating modes, and it can confirm or refute a trace's reading of a field. It isn't
a display, so it is **not** a rating signal and doesn't move a rating. Record what it shows
in a `### Real-unit monitoring log` subsection of the register file. Don't name the unit's
serial number or the export's file name.

### Real-unit dongle captures

`lxp-factory/dongle-packet-dumps/` holds two captures of a physical 12000XP's dongle uploading to
the vendor cloud (`12000xp-init.pcap`, `12000xp-normal.pcap`). `tools/lxp_pcap.py` decodes them.
The init capture carries a holding read (func `0x03`, HR 0-79) alongside input reads of
IR 0-380 and IR 5000-5126. Like the monitoring log, they are **black-box evidence from real
hardware, not a rating signal**. Cite them as "real-unit capture (`12000xp-init.pcap`)", and
don't name the unit's serial number.

### The 18kPV LCD Menu Map

`lxp-factory/18kpv/EG4-12kPV-and-18kPV-Menu-Map.pdf` (EG4 site, Jul 2024, 19 pages, LCD v13; md5
`2693739a8cdea0f53ba50b7702a369c9`). **The 18kPV manual v2.7.6 links to it:** the QR code labelled
*LCD Menu Map* on p.52 decodes to that file's URL (checked 2026-12). **It counts as part of the 18kPV
manual** (owner decision, 2026-12). Cite it as "18kPV LCD Menu Map p.N" (PDF page).

- **pp.1-13:** every LCD page pictured, labels only (closed drop-downs, no option texts). Like the
  manual's figures, these agree on a label and its place, not on values.
- **p.14:** glossary of Data › Solar, Battery, Grid and UPS, each label with its unit (e.g. `Ibat`
  battery current in A from the BMS, `Bat Capacity` in Ah, `Vgen` in Vrms, `SupsL1N` in VA).
- **p.15:** glossary of Data › Other: `T0`…`T3` are named test points (T0 the low-voltage board
  BDC(L), T1 the transformer BDC(TF), T2 the inverter board, T3 the DC high-voltage board BDC(H));
  `OCP/Grid OnOffCnt` counts on/off-grid switching; `ExitReason1/2`, `InnerFlag/Run Trace`,
  `NoDis/chgReason`, the limit reasons and `Para Status` are manufacturer debug data.
- **pp.16-19:** fault and alarm glossary, and the settings glossary (Basic, Charge, Discharge,
  Advanced: e.g. `PV Input` the number and configuration of PV strings, `Meter Type`, `Battery Type`
  None, Lithium or Lead-Acid).
- **Re-rating with it (2026-12):** the 18kPV Data-page fields whose unit was medium only because "the
  figure shows no value" now have the glossary's unit: 32 rows (IR 5 SOH, 16, 17, 30, 38, 39, 44/45,
  81-84, 97-102, 106, 107, 120-122, 127-138, 140, 141). With the Modbus PDF's agreement on top they
  are **very high**; IR 140/141, whose Modbus PDF meaning doesn't apply, are **high**. IR 64-66 and
  IR 108 gain a sensor name from p.15 (**high**, the Modbus PDF's names set aside). Fields with no LCD
  field don't move: a manual entry alone is one signal (**medium**).
- The 12000XP manual has no such map (its QR codes point to dongle and Monitor Center pages).

### Other vendor documents (checked 2026-12, not rating signals)

- **LuxPower twin manuals** for the 6000XP (SNA-US 6000) and 18kPV (LXP-LB-US 12K), in
  `lxp-factory/6000xp/oem-luxpower/` and `lxp-factory/18kpv/oem-luxpower/`. The firmware is
  the same ([docs/54](../../54-luxpower-vs-eg4-firmware.md)). They fill gaps the EG4 manuals
  leave: 6000XP setting 23 `CT Offset` (HR 119), the 18kPV brand list and Rule 21 tables. They
  also have their own errors. Compared in [docs/55](../../55-luxpower-manuals-vs-eg4.md).
  Since 2026-12 they are rating signals: see [LuxPower twin manuals](#luxpower-twin-manuals-owner-decision-2026-12).

- **12000XP manual v1.2.3** (vendor site, Dec 2026). Its changelog lists only installation
  changes (indoor-only notice, AC wire table), and a text diff against v1.2.2 found no setting or
  data-field change. Keep citing v1.2.2 page numbers; v1.2.3 renumbers the sections.
- **EG4 Connect app guide v1.1** and **EG4 Monitor Center overview v1.1.0** (vendor site, 2026).
  Both cover several models. The app guide has 12000XP-specific statements (§10.4: off-grid models
  have no CT or peak-shaving settings and do offer *Output Priority*; §6.6: the 12000XP's advanced operating modes are
  AC First and AC Charge). They describe some fields the 12000XP manual leaves out (e.g. System
  Charge SOC/Volt Limit, generator cool-down). **The Monitor Center overview was a rating signal for a while
  in 2026-12 and is background again** ([Monitor Center documents](#monitor-center-documents-owner-decision-2026-12)); it is
  kept as `lxp-factory/monitor-center/EG4-Monitor-Center-Overview.pdf`. The app guide is still
  **not** a rating signal, though [the app itself](#eg4-connect-app-owner-decision-2026-12) is. Note: the app's *Output Priority* conflicts
  with HR 145 being unserved on ceaa-07xx.

A field is **traced** when the HMI/LCD attribute is backed by a firmware trace
(register RAM ⇄ rendered field) **and** its rating is *high* or *very high*.
Everything else is untraced, and its metadata comes from the Modbus PDF. When a row's attributes
are rated differently (e.g. name very high, unit conflict), the row is traced only if
**every** rated name, unit/scale and value/enum attribute is high or very high. A
range or default conflict (e.g. the firmware accepts 0-100 where the manual says
0-90) stays rated in the cell, but doesn't untrace the row.

The `12000XP traced` / `12000XP confidence` columns are judged on the ceaa-07xx
image with its own HMI and the 12000XP manual. The `18kPV traced` / `18kPV
confidence` columns are judged on the 18kPV image with its own LCD and the 18kPV manual.

## The 18kPV columns (`18kPV traced`, `18kPV confidence`)

The 18kPV is rated **separately**, on its own image (`FAAB-1Bxx_20240528_App`,
display version FAAB-1B1C) and its own HMI. Its front panel is a **DWIN smart
LCD** driven over USART1, not an ARM-drawn screen
([`docs/49`](../../49-18kpv-dwin-hmi.md)). So its trace has three hops:

1. **register → RAM:** the 18kPV IR/HR bank serializer reads it
   (`tools/reg_ram_trace.py` with `LXP_FACTORY_IMAGE=reference/FAAB-1Bxx_20240528_App.bin`);
2. **RAM → VP:** the ARM's DWIN shadow filler copies the same RAM into an LCD
   variable (VP) (`tools/dwin_vp_trace.py`);
3. **VP → LCD field:** the LCD's display config places that VP on a page with a
   format and unit (`tools/dgus.py vars`), next to a label painted in the page's
   background image (`tools/dgus.py images`).

`tools/trace18k.py` runs hops 1-3 for a register range in one go and proves the
same-RAM link (it seeds the RAM and compares the register with the VP).

A field is **18kPV-traced** when hops 1 and 2 are shown to use the **same RAM**,
hop 3 places that VP next to a matching label, **and** the 18kPV rating is
*high* or *very high*. `—` in both 18kPV columns means **not yet assessed** on
18kPV. It does *not* mean the same as the 12000XP.

In a register file, 18kPV evidence goes in the `## 18kPV` section (the three hops, plus any behaviour
difference from the 12000XP); long traces go under `## Evidence`.

**Terminology:** where the sources agree on meaning but use different words
(e.g. Modbus PDF `Tinner` vs HMI `T1` vs manual "I/O board temperature"), merge them in
one row and **flag the wording difference** under `### Names and terminology`. Do not
paste vendor prose: short labels and our own one-line paraphrase only (clean
room — see the private repo's `AGENTS.md`).

## The 6000XP columns (`6000XP traced`, `6000XP confidence`, `6000XP home`)

The 6000XP is rated **separately** (added 2026-12), on its own image `ccaa-xx12xx_comm_250806`
(a bootloader at `0x08000000` and the App, whose vector table is at `0x08005000`; flat md5 `b7935ab74339cdff8e984a276c377974`; from
`lxp-factory/6000xp/`, see [`reference/README.md`](../../../reference/README.md)) and its own manual
(v1.7.3). Its firmware is a close sibling of the 12000XP's ([`docs/12`](../../12-6000xp.md)), but no
12000XP evidence is carried over: a shared code base is a reason to look, not a rating signal.
The two exceptions are the [6000XP lift rules](#6000xp-lift-rules-owner-decision-2026-12) below,
where the evidence is a proven-identical data path or the 6000XP's own displayed per-leg values.

**What was run.** Every register in every field table was read through the 6000XP's own Modbus code in
the emulator: `tools/reg_ram_trace.py` with `LXP_FACTORY_IMAGE=reference/ccaa-xx12xx_comm_250806.bin`.
That calls the IR getter `sub_08035088` and the HR getter `sub_0803468c`, which the func-03/04 handler
`sub_0803604c` calls. The handler serves IR 154-169, 400-519, 600-900, 1000-1120 and 5000-5127 and
HR 5000-5015 itself, so the tool calls it with a request frame for those. For each register it lists the
RAM read and the transform (probe `0x1234`; u32 words were also probed with `0x56781234` to tell the
halves and the ÷ 10 power words apart). The packed holding words (HR 0, 1, 21, 110, 120, 178, 179, 226)
and IR 71, 77, 113, 144 were checked bit by bit: every register bit comes from one stored RAM bit,
so every bit is served. Which bit means what still rests on the Modbus PDF. Each file's
`### 6000XP serving (ccaa-xx12xx)` section lists the result per row, with the **code default**: the value
an emulated boot serves when the config store is blank. That is evidence about the firmware's built-in
defaults, not about what a shipped unit holds.

#### 6000XP factory-restore defaults

The firmware also has its own defaults routine, `All to Default`, and that routine (not the
blank-store boot) is the evidence for a 6000XP **default**. In `ccaa-xx12xx` it is `0x080151f8`,
called at power-on (the init sequence at `0x080157cc`) and from the HR 11 write handler when bit 1 is
set (`0x08036eca`). It writes the settings block, then calls the grid-profile loader `0x08014f56`,
which picks the EPS output from the grid-type selector, HR 0 bits 0-4:

| selector (HR 0 b0-4) | HR 90 | HR 91 |
|---|---|---|
| 1, 2 | 240 V | 60 Hz |
| 3, 4 | 127 V | 60 Hz |
| anything else | 220 V (230 V if byte `0x20006bdb` = 1; that flag's meaning is not traced) | 50 Hz |

On every selector it writes HR 21 = `0x0381` and HR 110 = `0x0081` as whole words, rebuilds the word
behind HR 226 from zero (only bits 5-6 survive), and sets HR 20 = 4 and HR 119 = 20. Method: an
emulated func-06 write of HR 0 (selectors 0, 1, 2, 3, 4, 5, 8), then HR 11 = 2 (the
`tools/write6k.py` harness), reading HR 0-255 back. A prefill of all ones gave the same HR 21, HR 110
and HR 226 bit 4, so these values are written, not inherited. **Inferred, not captured:** a US unit
ships on selector 1 or 2, the only 240 V / 60 Hz profiles (the 12000XP unit we captured was on 1). We
have no 6000XP capture of our own, but a public one agrees: a raw register dump of two paralleled
6000XPs reads HR 0 = 6849 (`0x1ac1`, selector 1) on both, with HR 21 = `0x1381` and HR 110 = `0x0089`,
so hybrid mode and export are off ([lxp-bridge-go issue 38](https://github.com/jgulick48/lxp-bridge-go/issues/38),
third-party, field units rather than new ones).

**The segment-LCD trace (what makes a 6000XP row traced).** The 6000XP's front panel is a **segment
LCD** (icons, digit fields and a 2-digit code field; settings are numbered 1-32, 6000XP manual
pp.37-52), not a text menu, which fits the com image carrying no menu strings
([`docs/12`](../../12-6000xp.md#the-hmi-strings-are-not-in-the-com-mcu-firmware)). `tools/seg6k.py` boots
the image's App (vector table `0x08005000`) with `tools/seglcd.py`, a pin-level model of the HT1621-class
driver the firmware bit-bangs on GPIOB (PB12 /WR, PB13 DATA, PB15 /CS). Every write the firmware clocks
out is rebuilt into a 39-byte panel image, which equals the firmware's own shadow at `0x20006f48` (the
model's self-check). The panel is decoded through the firmware's own tables: the character font in
`sub_0800fc9a` and the 29-digit position table at `0x08028684`, grouped into the manual's LCD areas 1-8
(p.37 figure). The decimal point before a digit is taken to be the one free bit in that digit's byte
(inferred from the layout, and confirmed only where the shown value then matches the scale).

- **Live pages (IR).** The LCD task `sub_0800f9fc` redraws every 500 ms. Each area moves to its next page
  when the page tick `0x2000746d` changes, which `sub_0800f9b2` does on key or timer events the harness
  doesn't raise, so the tool bumps that byte itself. For each register, the RAM its getter reads (from
  `tools/reg_ram_trace.py`) is pinned to three probes (u16 456/5678/271, u32 456/5678/87654, bytes
  37/86). A register is **shown** on an area's page when at least two probes produce digits that equal
  probe × one decimal scale, truncated or rounded. The third probe may auto-range (kWh → MWh) or clamp.
  The page order found matches the manual's per-area lists (pp.37-38). That is how IR 195/196 were found
  to be the grid area's `Gen1/Gen2 Voltage` pages, while IR 13/121 (the same RAM as each other) are on no page.
- **Settings (HR).** The tool holds Enter for 3.5 s, steps through the settings with Up and opens each with
  Enter. A plain boot offers codes 01-06, 09-25, 30 and 34-37. Two harness inputs open the rest:
  `boot(level=2)` sets the access nibble (byte `0x20005a60`, IR 22's low nibble), and the menu walk at
  `0x0800b002` offers 26-29, 31 and 32 only when it is 2 or more. `boot(battery=1)` sets HR 0 bits 8-9 to
  lead-acid, which adds 07 and 08 (`0x08008360`). The access byte is unpacked from a received frame
  (`0x080202f6`), likely the DSP's (inferred), so which units show those settings isn't known.
  Each candidate register's RAM is seeded with probes (or one bit is toggled at the RAM bit the HR getter
  serves it from), and the views whose digits or words follow are recorded. Byte fields (date, time,
  HR 152-157) were seeded one byte at a time, and the byte order was checked against the HR getter.
  `settings --auto` does this for every view without a candidate list. It records every served HR byte
  the LCD code (`0x08005800`-`0x08010200`) reads while a view is drawn, then seeds each byte with 37 and 86
  (plus single-bit flips for packed registers) and keeps the views that change. Bytes that every view reads
  (HR 0, HR 1, HR 17, HR 21/110, HR 170) are seeded only in the settings that own them. HR 170 non-zero
  lights every segment (`88888888`), a panel test, and some seeds only make a digit flicker, so each hit
  was checked by hand with real values before a row was re-rated.
- **Information pages (home screen, area 1).** Up/Down on the home screen steps area 1 through its pages:
  `SOFA`/`SOFB`/`SOFC` firmware version (HR 9 low and high, HR 10 low, in hex), `CLAH` + HR 1 in hex,
  `Sn-` + the 10 serial bytes (HR 2-6, the same RAM as IR 115-119; drawer `0x0800d948`), the parallel
  info (`SINGLE`, or `1P`/`3P` + `H`/`S` + phase + count; drawer `0x0800db92`), the date, the time
  `hhmmss` (the only view that shows HR 14's seconds), and `STA nn` (IR 0). `tools/seg6k.py info` dumps
  them. The parallel page reads its own bytes (`0x20006bd6`, `0x20006b34`-`0x20006b36`), and the packer at
  `0x08013440` copies the phase and count into IR 113, so those IR 113 fields are traced one hop back.
- **What counts.** A 6000XP row is **traced** and rated **high** when the LCD shows the register's
  RAM with the expected scale (or the expected word per enum value), and the 6000XP manual names that
  field or setting. The cell gives the area and page, or the setting and view, the probes and what was
  shown. Still unconfirmed: IR 5 SOH, setting 37 `PvChgFr` (its `101` follows no served byte), and the on/off settings 19, 20, 21
  and 26-29: flipping their HR bits changes neither text nor icons in their views or on the home screen
  in this boot state, and Up/Down in their edit views changes nothing either. A row the LCD shows but the manual doesn't name (settings 23 and 34-37 are in no revision, v1.1.7-v1.7.3)
  is traced but stays **medium**, as the scale says, unless the manual's spec table names it (HR 164).
- **Icons** (`tools/seg6k.py icons`). Every lit bit that isn't a digit or decimal-point segment is an
  icon, written `byte.mask` (e.g. `4.80`). The glass layout isn't known, so an icon is named only by what
  lights it, and the manual's figure supplies the label when the code leaves one choice. Two methods:
  - **Unit icons:** one drawer, `sub_0800582e(area, unit, index, value)`, draws the PV, UPS, grid and
    load areas' digits and their unit icons. `icons units` calls it directly. Its unit codes:
    | unit | value shown as | used for (call sites `0x08006bc4`-`0x0800c9fa`) |
    |---|---|---|
    | 0 | a whole number | voltages |
    | 1 | x0.1 | frequencies |
    | 2 | /1000, 2 decimals | powers (kW) |
    | 3 / 4 | x0.1 | daily / total energy, each with its own label icon |

    Each area lights its own icon per unit, the same one whichever register it shows, so a traced
    register's unit agrees with the icon its page lights. From 10000 (1000.0 kWh) up, the energy units
    swap the kWh-like icon pair for another icon and show value/10000 with 2 decimals (MWh-like; the sweep
    sees it on IR 28/29/37/40-43). Index 1/2 lights the PV1/PV2 icon (8.04/8.02).
  - **Flag sweep** (`icons`): every register-served byte the home screen's LCD code reads gets each
    single-bit flip, plus 0x00 and 0xff. The icon set of each of 8 pages is then compared with the
    unseeded run on the same page, so the time-animated flow arrows cancel out. It found:
    - HR 0 bits 8-9: battery icons 3.80/4.80, or `no` (row high).
    - HR 1 bit 3: the UPS area's split-phase sources (row medium).
    - HR 1 bit 15: icon 23.01, unnamed.
    - HR 110 bit 7: icon 26.08, the one setting 05 draws (row high).
    - IR 77 bit 0: icon 34.04/34.08 (row high).
    - IR 5 low byte: the battery bars (more than 0, at least 32, 64 and 128 light 1, 2, 4 and 5 segments).
    - IR 0 at 4 or more: icons 0.80 and 2.20, beside the Fault (2.80) / Warning (1.80) faces that IR 60/61
      and IR 62/63 light (code `0x080064d2`).
    - IR 97: icon 10.80 on its own page.
    - HR 17 bit 0: icon 25.02 (HR 17 has no row).
    - The `0x200071a8` flag word served as IR 125/126: many icons; it is the board-variant and feature
      word, not the generator energy the Modbus PDF names.
- **The code field (area 4)** is drawn by `sub_08006294` in screen modes 0-6. It shows the fault word
  (IR 60/61) when that is non-zero, else the warning word (IR 62/63), as the number of one set bit, and it
  steps to the next set bit every 7 redraws (`tools/seg6k.py codes`). Two side effects of the emulated
  boot matter here. It raises warning bit 6, the manual's W06 `RSD Active`, which is why `06` shows.
  A few seconds later it raises fault bit 0, which takes over the field, so warnings are read with the
  fault word held at 0. Each of the 64 bits shows its own number, with one exception: warning bit 27
  (W27 `Battery open`) with a battery type set makes `sub_08014520` raise flag bit 29 of `0x200071a8`.
  `sub_08007304` then opens setting 17 `Battery Wakeup` (screen mode 79), so the field shows `17`.
- **very high** where the Modbus PDF's name, scale and (for enums) values also agree, as on the other
  models. Rows stay **high** where the LCD and manual leave a part to the Modbus PDF alone: the power
  direction of IR 10/11 and IR 26/27 (each pair feeds one page, each with its own flow icon), the IR 0
  state texts (the LCD shows only the hex number), and the IR 60-63 fault and warning bit names. IR 195/196 are high
  but not marked traced: the Modbus PDF leaves them unnamed, so the shared name/unit/scale cells are `—`.

**How the untraced 6000XP rows are rated** (the scale above, with the manual as the only rating signal):

- **medium**: the register is served and the 6000XP manual names the quantity or setting, i.e. an LCD-area
  item (pp.37-39), a numbered setting (pp.39-52), a status, warning or fault code table (pp.54-59), or a
  spec-table value (pp.1-2), or a web setting in an older revision's Monitor Center chapter (see
  [Other 6000XP manual revisions](#other-6000xp-manual-revisions)). The register ↔ manual link comes from the Modbus PDF name, except where a
  firmware trace backs it: IR 13 and IR 121 read the same RAM, as do IR 115-119 and HR 2-6, and
  HR 204 and HR 147. Where the manual gives a default, the cell says whether the code default agrees.
  IR 64-67 keep the medium rating from the earlier static read
  ([IR 64-67](topics/temperatures-fans.md#6000xp)).
- **n/a**: **not served** (the getter reads no RAM and returns a constant), as for every model.
- **low**: served but the 6000XP manual is silent (Modbus PDF only, as on the 18kPV), or a slot the 12000XP or 18kPV reuses for
  something else whose 6000XP use isn't traced (e.g. IR 14, 21, 22, 123-126).
- **conflict**: the 6000XP manual contradicts itself (HR 0 b10-14 `LithiumType` values: p.40 vs p.18).
- **Writes (`tools/write6k.py`).** The dongle dispatcher `sub_080283fc` sends func 03/04 to
  `sub_0803604c` and func 06/16 to `sub_08036524`. The tool calls the write handler with one func-06
  frame per value, from the RAM a full emulated boot leaves (`tools/seg6k.py`; some limits, e.g. HR 176/177's
  at `0x20006b42`/`0x20006b44`, are only filled in late), reads the result back through the HR getter,
  and maps what is accepted. Every value 0-4095 is written, and above that the edges are binary-searched
  between a ladder of values. It tells apart byte-wise checks (date, time, the hh:mm windows, HR 133,
  HR 178) and packed flag words (single bits and bit pairs: HR 110 bits 5-6 = 3, HR 179 bits 11+13 and
  HR 226 bits 0+1 are refused together). Refused writes answer exception 3 (illegal value); exception 2
  (illegal address) and 4 mark registers that can't be written. Where a limit equals another register's
  value, the partner was written first (`--after=REG=VAL`) to see the limit move (e.g. HR 100 ≤ HR 169
  and HR 162, HR 125 ≤ HR 105 and HR 164, HR 213 ≥ HR 214 + 2.0 V). Each served HR row's cell ends with
  what the writes show, and where the manual gives a range, whether the check agrees.
  A specific window that fits the Modbus PDF's quantity (e.g. HR 25 0-229.9 V, HR 27 45.01-59.99 Hz,
  HR 60 0-100 %) lifts a **low** row to **medium**: firmware bounds + Modbus PDF, as on the other models.
  A window that says nothing about the quantity (any word, 0-255, 1-65535) leaves the row as it was, and
  so does HR 63, whose 0-1000 in steps of 10 doesn't match the Modbus PDF's 1-4000. The writes are
  emulated against the firmware's own checks; what the unit does with an accepted value (DSP push,
  flash) isn't covered.
- **The same profile on the 18kPV** (`tools/write6k.py --18kpv`): the frames go to the 18kPV's write
  handler `sub_0801c704`. It starts from `tools/trace18k.py`'s boot (model code 6, the settings
  sanitizer) with the factory defaults loaded; `--no-defaults` keeps the blank store. A refused write
  sets `0x20009a7d`, and the read-back is the HR serializer `sub_0803ab14`. Run over HR 0-255, it agrees
  with the ladder results already in the 18kPV cells. The window rule above lifted two 18kPV rows from
  low to medium: HR 121 (0-80 %) and HR 135 (at most HR 134). HR 228 (40.0-59.5 V) doesn't qualify, since the
  Modbus PDF has no row for it. It also corrected
  HR 133 (each byte 1-200) and added the HR 0 pair refusals. Most remaining 18kPV low rows are flag bits
  that accept any word, so writes can't lift them.

#### 6000XP lift rules (owner decision, 2026-12)

Two rules can **raise** a 6000XP row. Neither ever lowers one: a rating the 6000XP earns on its own
sources stands, whatever the 12000XP has. Both apply wherever the 6000XP row rates **below** the
12000XP's (low or medium, or high under a 12000XP very high).

**Rule A: ARM-parity carry-over.** Where the 6000XP's ARM firmware feeds an input register in exactly
the same way as the 12000XP's, the 6000XP row may take the 12000XP's rating for it, attribute by
attribute (no higher than the 12000XP's). "Exactly the same way" needs **dynamic** evidence on both
images, for that register's own value. A similar-looking function or a matching code-similarity
score is not enough. Three kinds count:

1. **Same DSP frame field.** Both images' `0x49` tag parsers store the register's RAM from the same
   tag, frame offset and width, and both IR getters apply the same transform to it.
   Evidence: `tools/tag49_map.py` and `tools/reg_ram_trace.py`.
2. **Same battery CAN field.** The same CAN frames, pushed into both images through their own CAN1
   receive path, give the same served value, and the value varies across the runs.
   Evidence: `tools/parity6k.py can`.
3. **Same calculation.** The same DSP frames, pushed through both images' real distributor and tag
   parser, then the matched calculation (state classifier, power calculation, energy integrator),
   give the same served value on every run, with the value non-zero in a meaningful share of runs.
   For energy counters, the integrator's sub-accumulator residuals must match too.
   Evidence: `tools/parity6k.py classify|power|energy`.
4. **Same DSP field, swapped on both sides** (owner decision, 2026-12, for IR 65/66). The two ARMs
   read the register from different frame offsets, but the two DSPs' own frame builders swap the
   same two fields, so the same DSP quantity reaches the same IR end to end. The DSP side has to be
   shown from both DSP images (same routine computes the pair, same downstream role for each
   field). Evidence: `tools/tag49_map.py` for the ARMs, Ghidra + `tools/dsp_tagdiff.py` for the
   DSPs ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md) §5). This one rests on static DSP
   evidence: the DSPs are not emulated.

A register the runs never exercise (always 0 on both) is **not** lifted: agreement on zeros proves
nothing. One mismatch in any run disqualifies the register, and the mismatch is recorded. The
meaning, unit and scale then come from the 12000XP's HMI and manual. The cell says so, and
names the evidence: `<rating> (ARM-parity with the 12000XP, kind N: …; docs/56 §4)`. `6000XP traced`
stays `no`, since no 6000XP display was involved. Per-row evidence and the full list of rows tested,
with the reason each one passed or failed: [docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md) §4.

<a id="parity-from-the-6000xp"></a>

**Rule A in reverse: IR 195/196 on the 12000XP** (owner decision, 2026-12). Rule A carries ratings from the 12000XP to the 6000XP
only. For these two rows it was applied the other way, because the 6000XP is the model whose LCD and manual name them. The bar
was higher than kind 1 alone: the same tag 11 frame fields on both ARMs, **and** the same measuring routine in both DSP images
([trace](topics/generator.md#ir-195-and-196-on-the-12000xp)). `12000XP traced` stays `no`. This is not a general rule: another row needs its own
decision.

**Rule B: per-leg sums.** A split-phase line value (L1-L2) whose two per-leg (L-N) registers are
displayed on the 6000XP's LCD counts as **effectively displayed** there. If the 6000XP manual names the
per-leg values, it counts as **named by the manual**. The 6000XP manual's **UPS** is the same concept
as the Modbus PDF's and the 12000XP's **EPS** (backup output). The line value need not be computed as
the sum on the ARM, but it must **equal the sum of its legs within measurement noise (about 1%)**
on a real-unit read. A row that qualifies is marked `yes (per-leg rule: …)` in `6000XP traced` and
rated on the LCD + manual (high), or very high where the Modbus PDF also agrees.

- **Real-unit evidence so far** (real-unit captures `12000xp-normal.pcap` and `12000xp-init.pcap`,
  24 polls with all three registers): IR 193 + IR 194 − IR 12 is −6 to +10 counts (at most 0.42%);
  IR 127 + IR 128 − IR 20 is −1 to +11 counts (at most 0.46%). `tools/parity6k.py legs PCAP` prints these. There is no 6000XP capture, so this rests on the shared frame
  layout (rule A kind 1: IR 12/20/127/128/193/194 come from the same tag fields on both). Generator
  voltage (IR 13/121 vs IR 195/196) reads 0 throughout (no generator), so rule B doesn't cover it yet.
- **Powers and energies are not sums on the ARM.** The 6000XP's total EPS power is filtered on its own
  (`new = 0.95·old + 0.05·input`, `sub_08011dd8`), not leg 1 + leg 2, and the captures read 0 for it.
  Rule B doesn't cover them; rule A may.

**Settings 16 and 23** are missing from the v1.7.3 manual (the list skips from 15 to 17 and from 22 to 24).
LCD area 9 (p.38) says the panel shows AC Charge, Charge First and Force Discharge settings, but no
numbered setting describes Charge First or Force Discharge, and HR 74 and 76-89 are not served on this image.

**`6000XP home`** marks the input registers whose quantity the manual's LCD-area table (p.37-38, areas 1-9)
or its parallel note (p.27) puts on the home screen. Where the LCD trace found the register on an area's
page, the cell reads `yes (area N (name), page k; LCD traced)`; otherwise it stays
`yes (manual only, untraced: …)`. Where the manual names per-leg values (`Grid1/Grid2 Voltage`,
`UPS1/UPS2 V`, `UPS1/UPS2 kW`), the per-leg registers (IR 193/194, 127/128, 129/130) are marked, not the
line or total ones (IR 12, 20, 24), and the trace agrees. The manual's single `Grid Power` page is fed by
both IR 26 and IR 27. `Grid Energy` is IR 37 and IR 58/59 (import); no page follows the export counters.
The area-7 load consumption and the area-6 load percent aren't tied to any register.

## The XR 60 columns (`XR 60 traced`, `XR 60 confidence`, `XR 60 home`)

The XR 60 (added 2026-12) is rated on **its own evidence only**: its ARM image `FCAA-07xx_M3_App_20260713` (base
`0x0800c800`, flat md5 `e21bec8080e6ba19fc9b4db569d21e96`, see [`reference/README.md`](../../../reference/README.md)) and its
own manual (v1.0). Its register map looks like the 18kPV's ([`docs/58`](../../58-xr60-modbus-feasibility.md)), but by owner
decision (2026-12) **no 18kPV evidence or rating is carried over**.

- **No panel.** The XR 60 has no LCD, so `traced` is always `no`, `XR 60 home` is always `no` for an input register, and
  **high** comes from the EG4 Connect app or the Monitor Center, under [the rule for a model with no screen](#a-model-with-no-screen-owner-decision-2026-12).
- **Medium** needs a meaning from the Modbus PDF or the XR 60 manual, plus XR 60 firmware behaviour that fits it. Behaviour
  means a black-box run (energy counters, battery CAN frames, time windows, resets), a comparison in the code with a value
  of known meaning, or write limits that suit the quantity. A setting the manual names counts for its name alone.
- **Low** is a served register with only a name from the Modbus PDF, or a name that comes from our work on other models.
  Registers past the PDF (HR 199 and up, HR 0/1, several HR 179 bits) stay low even where the code clearly does something
  fitting, unless the XR 60 manual, EG4 Connect or the Monitor Center names it. The basis then says what the code does.
- **`n/a (not served)`:** the register answers a constant without reading RAM, or the request gets an exception.
- **Units:** a `—` on a served field means the XR 60's own scale is open. Where the unit is given on a low row it is the
  one the name implies, not a finding.
- **Assumption behind the battery rows:** the field meanings of CAN frames `0x351`, `0x355`, `0x356`, `0x359`, `0x373` and
  `0x379` are those of the common low-voltage battery protocol. The trace proves which frame bytes reach which register.
- **The Monitor Center does have it,** as `FlexBOSS Pro` or `Flex100` in its scripts, though GridBOSS manual v2.0.8 p.60 says that the XR 60 is supported only in the EG4
  Connect app ([docs/65](../../65-monitor-center-working-mode.md#the-xr-60)).
- **Not used for ratings:** [battery firmware](#battery-firmware-owner-decision-2026-12), whose images are for lower-voltage batteries.
- **Defaults and ranges** are those after the firmware's own factory reset (HR 11 = 2) in the emulator. Ranges are for one
  register at a time, so a limit that follows another register is shown at that register's default. HR 0 was 0, so limits
  set by the power rating may differ on a real unit. HR 66, 74, 82 and 103 were also run at the 18.0 kW rating.

Tools: `tools/reg_ram_trace.py` (RAM behind each register), `tools/xr60_trace.py` (battery CAN, DSP telemetry, energy
counters, power words, and what the settings switch) and `tools/write6k.py --xr60` (write limits and defaults). Results:
[`docs/59`](../../59-xr60-firmware-findings.md) and, for the DSP image `FCAA-xx09_DSP_260715`, [`docs/60`](../../60-xr60-dsp-and-per-pack.md) and [`docs/61`](../../61-xr60-dsp-emulator.md) and [`docs/63`](../../63-xr60-settings-traced.md) and [`docs/64`](../../64-xr60-input-registers-traced.md).

**The DSP is run too** (2026-12): `tools/xr60_dsp.py` and `tools/xr60_behave.py` write a register over Modbus on the ARM, pass the
ARM's own frames to the DSP's own parser and call one DSP routine at a time. That counts as a black-box run, so it can carry a
medium where a document gives the same meaning. DSP code that was only read (📖) stays low unless the basis cell says
otherwise. Peripherals, interrupts and the control loops are not emulated. No real XR 60 has been read over Modbus; EG4's site has shown us one.

## The home columns (`12000XP home`, `18kPV home`)

These two columns mark the input registers whose value is **drawn on the main overview
(home) page** of each model's front panel: the 12000XP HMI's overview screen (the screen
after boot, 12000XP manual p.44, Fig 14.2 / Table 14.1 areas 1-7) and the 18kPV LCD's
home page (DWIN page 8). A downstream map can use them to decide what's primary telemetry
(on the home page) and what's diagnostic (everything else; see lxp-esphome `MAPPING.md`
rule 11). Each model is marked on its own image. They say nothing about confidence:
a field can be on the home page and still rated low (e.g. 12000XP IR 153). Use the
confidence columns to decide whether to publish it at all.

- **`yes (where)`**: the home page draws a number, text or icon state from the same RAM
  the register is served from. Also counted as `yes`:
  - fields drawn only in one branch of the page (the generator branch of 12000XP area 6, the
    AC-couple block);
  - fields the 18kPV sums into one home figure (`PV Energy` = the three PV inputs);
  - fields that only pick a **flow-arrow animation** or an icon (owner decision, 2026-12). The
    12000XP's arrows test IR 16, 17, 26, 27 and 153 against 50.1 W; the 18kPV's inverter arrow
    VP `5045` follows IR 16/17, and its VP `50AA` follows IR 77 bit 1.
- **`no`**: not on the home page. A term of a value the firmware computes and shows under
  another register doesn't count (the 18kPV house figure is IR 114, not IR 16).
- **`—`**: holding registers, which aren't assessed. The home page shows telemetry; the
  clock in its header is the RTC behind HR 12-14.
- **User overrides** are written `yes (user override: <reason>; evidence alone: <yes/no …>)`
  or the same with `no`, like a rating override ([User overrides](#user-overrides)). The leading
  `yes`/`no` is what a downstream map uses.

### 12000XP overview (ceaa-07xx): how it was traced

Emulated (`tools/factory_hmi.py` boot to the overview, a read-watch on every IR source RAM from
`tools/reg_ram_trace.py ir 0 240`, run for 20 M instructions). Then the overview draw code
(`0x0800af68`-`0x0800b884`) was read statically for the branches the boot state doesn't take.

| area | shows | registers | code |
|---|---|---|---|
| 1 | date and time | — (RTC, HR 12-14) | |
| 2 | PV lines 1-2, W and V | IR 7, 1; IR 8, 2 | `sub_0800b1c8` |
| 3 | header: `Error:NN` if a fault is active, else `Warning:NN` if a warning is active, else the state text | IR 60/61 (`0x2000d17c`), IR 62/63 (`0x2000d180`), IR 0 (`0x2000d184`) | `0x0800b77a` |
| 4 | battery W, %, V | IR 10 / 11 (by direction), IR 5 low byte (SOC), IR 4 | `sub_0800af68` |
| 5 | EPS W, V, Hz | IR 24, 20, 23 | `sub_0800b350` |
| 6 | grid or generator: icon, Hz, V, W, flow arrows | IR 77 bit 0 (icon); grid branch IR 15, 12; generator branch IR 122, 121 (= IR 13's RAM); IR 26 / 27 (by direction; in the generator branch IR 27 is the generator's power); arrows from IR 26, 27, 16, 17, 153 (IR 16/17 overridden to `no`) | `sub_0800b51c` |
| 7 | house (on-grid load) W | — (the Grid-tab `Pload`, which no register serves; see [IR 153-235](topics/load-power.md)) | `sub_0800b46c` |
| AC-couple block | W, only while IR 77 bit 2 is set | IR 153, IR 77 bit 2 | `sub_0800bb04` |

The boot render showed the warning header (`Warning:06`), so the state-text branch was
confirmed statically, not by a render. SOH (IR 5 high byte) isn't drawn.

### 18kPV home page (FAAB-1Bxx, V18 LCD page 8): how it was traced

`tools/dgus.py vars --page 8` lists every field on the page; `tools/trace18k.py ir 0 240` gives the
same-RAM VP for each register; `tools/dwin_vp_trace.py` lists the RAM read by each VP the tool
can't pair (gated copies and icons). The `## 18kPV` sections of the topic files give the details.

| block | shows | registers |
|---|---|---|
| PV | 3 lines, V and W | IR 1-3 (`5000`, `5001`, `500F`), IR 7-9 (`5002`, `5003`, `5021`) |
| battery | %, V, W; SOC icon | IR 5 low byte (`5012`, icon `5015`), IR 4 (`5013`), IR 10 / 11 (`5018`) |
| grid | icon, Hz, V, W, arrow | IR 77 bit 0 (icon `5031`), IR 15 (`5035`), IR 12 (`5034`), IR 26 / 27 (`503A` = their sum, arrow `503B` by direction). **Generator mode** (IR 77 bit 0 = 1): generator icon, V and Hz blank, `503A` = IR 123 ([IR 121-126](topics/generator.md#18kpv)) |
| inverter | flow arrow | `5045` from IR 16 / 17 (overridden to `no`) |
| UPS | W, V, Hz | IR 24 (`505F`), IR 20 (`505B`), IR 23 (`505E`) |
| house | W | IR 114 (`504D`) |
| AC-couple block | icon, W, arrow; drawn only while AC couple is enabled | icon `505A` (HR 179 bit 11, as IR 77 bit 2), W `5056` = IR 153, arrow `50AA` = IR 77 bit 1 |
| status icon | `Normal` / `Notice` / `Error` | IR 60-63 (`5010`: `Error` if a fault bit is set, else `Notice` if a warning bit is set, else `Normal`) |
| parallel box | `Pnum`, `Role`, `Phase` | IR 113 bits 8-15, 0-1, 2-3 |
| energy, right side | `PV Energy`, `Charge Energy`, `Export`, `Consumption`, each `Today` / `Total` | IR 28-30 / 40-45 (summed into `500C` / `500D`), IR 33 / 50-51, IR 36 / 56-57, IR 171 / 172-173 |

The 18kPV home page doesn't show IR 0 (the state number is on Data › Other only; seeding it doesn't move
arrow `5045`, though the filler reads it there). It is marked `yes` by override: downstream shows it as the
status LED colour. The icon VPs
`50AC`-`50B2` next to the PV lines, VP `50B0` and the header VPs `50B7`/`50B8` aren't written by the
`0x5000` filler, and no input register is proven to feed them. `trace18k.py` lists IR 78 and IR 80 as
"follows" leads for `50AC` and `5015`. A lead isn't proof, so both are `no`, now also by override.

## By-model layout

Every file in [`topics/`](topics/README.md) covers one subject, such as PV or schedules, and has the same sections, in this order. A file that
covers several groups of registers has one `###` heading per group inside each section. Good examples:
[grid-power](topics/grid-power.md) (settings and readings together),
[function-switches](topics/function-switches.md) (bitfields) and
[load-power](topics/load-power.md) (long traces).

| section | holds |
|---|---|
| `## Fields` | one row per field, input registers first: `reg`, `field`, `name`, `description` (the chosen one, which lxp-esphome copies word for word), `metadata source` |
| `## Behavior` | only what is true across models, or how they differ |
| `## 12000XP`, `## 18kPV`, `## 6000XP`, `## XR 60` | the model's own table (unit, scale, decimals, traced, confidence, and range for an HR or home for an IR), where the value is served and shown, writes and side-effects, and why each rating. All three are always present and list every field |
| `## Evidence` | labels by source, long traces (one heading per topic), and open conflicts |
| `## Test coverage` | as before |
| `## History` | old ratings and corrections, one line each |

These tables are generated from [`data/`](data/README.md): edit the data, not the table. [`files.yaml`](data/files.yaml) says which file explains
which register. Only the Daybreak files (IR and HR 10000-10039) still have a file per block and hand-written tables.

Rules (✅ = enforced by `tools/dongle_fields.py --check`):

- ✅ **A confidence cell holds only the rating**, e.g. `high`, `high name, medium unit`,
  `high (user override, provisional)`, `n/a (not served)`, `n/a (unused)` or `—` (not yet assessed). The reasons, including an override's
  evidence-alone rating, go under *Why these ratings*.
- ✅ **No dates in headings**, so links to them stay valid.
- ✅ **Every model table lists the same fields** as `## Fields`, in the same order, except where
  [meanings differ](#registers-whose-meaning-differs).
- **Each fact has one home.** A rating is stated once, in its model's section.
- **Only History says what used to be true.** Everywhere else states what holds now.
- **A unit, scale or decimals belongs to a model.** Write `—` where it isn't known on that model. In `fields.md` a
  difference shows as `%; 18kPV: kW`: the 12000XP's value, then each model that differs.
  `6000XP: —` there means that model serves the field but its unit isn't known.
- **`<a id="6000xp-serving-ccaa-xx12xx"></a>`** above `## 6000XP` keeps lxp-esphome's existing links working. Drop it once
  those point at `#6000xp`.

### Registers whose meaning differs

A register that holds a **different quantity** on some model gets **one row per meaning** (owner decision, 2026-12).
Used in [IR 12-14](topics/grid.md), [IR 20-25](topics/off-grid-output.md), [IR 64-67](topics/temperatures-fans.md),
[IR 81-106](topics/bms.md), [IR 121-126](topics/generator.md) and [IR 140-152](topics/arc-fault.md). A file with no such register
has no `models` column.

- **`## Fields` gets a `models` column** after `field`: `all`, or the models the row applies to. Each model's table lists only
  its own rows. ✅ Every register must have a row for every model, and only one per model.
- **Split only on evidence.** A model whose meaning isn't known stays on the Modbus PDF's row, as `6000XP (unconfirmed)`, even if the
  PDF's meaning looks unlikely there. ✅ It must then be rated low. A model that doesn't serve the register stays there too, as `n/a`.
- **The Modbus PDF's name stays with the meaning it describes.** Other meanings get a name of ours.
- **Don't split** for a different unit, scale, range or source of the same quantity. The model tables hold those.
- **Rating a split-off row:** the Modbus PDF names another quantity, so it neither supports the row nor conflicts with it. Rate the row
  on what is left; firmware trace + black-box is medium, as for IR 126 bit 8. `conflict` stays for a register where the sources disagree
  and none settles it.
- `## Behavior` starts with a small *meaning by model* table.
- In `fields.md` the other models show `n/a (other meaning)` on the row.

### GridBOSS files

The GridBOSS shares some registers with the inverters and reuses other numbers. The rule is **one file per meaning, not per number**:

| on the GridBOSS the register | goes in |
|---|---|
| means the same as on an inverter | an optional `## GridBOSS` section in the topic file, after `## XR 60` |
| means something else, or exists only there | a `gridboss-` file (for example [gridboss-smart-ports](topics/gridboss-smart-ports.md)) with the sections Fields, Behavior, GridBOSS, Evidence, Test coverage and History |

- ✅ **Same table as a holding register's**, for input registers too: `range (default)` is `read-only`, and there is no `home`.
- ✅ **One owner.** Each register the image serves is claimed by at most one file, and an unserved one by none. The served list is
  `GB_SERVED` in `tools/dongle_fields.py`.
- **Conflicting numbers** are marked in [`by-register.md`](generated/by-register.md), which shows every number on every device.
- **`n/a (inherited)`** (GridBOSS only): served from the settings block it shares with the inverters, but nothing on the GridBOSS acts
  on it. The [never used](#never-used-fields-owner-decision-2026-12) bar applies; a static scan that finds no reader isn't enough. Until
  it is met, rate the field `—`.
- **The bar here:** part 2 (DSP) doesn't apply, because the device has no DSP. Its CAN frames are checked instead, and every register's writes are run for side-effects
  ([how it was met](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)).
- **High is the ceiling.** There is no screen to trace and no vendor Modbus document. Medium comes from the GridBOSS manual, or from the firmware plus the Modbus PDF where the register is the inverters'; the
  [Monitor Center rule](#monitor-center-documents-owner-decision-2026-12) and the [live-report rule](#live-reports-from-other-owners-units-owner-decision-2026-12) lift it to high.
- **Manual editions.** Cite the version, because section and fault numbers moved: v2.0.8 (AW-03, 83 pages) is the reference. Its fault codes are the bit numbers; v1.1.6's are two lower. All are in `lxp-factory/gridboss/`.
- **Not rating signals:** the vendor's changelogs and the cloud's parameter names. Quote them as labels or context. Other owners' readings do count, on [these terms](#live-reports-from-other-owners-units-owner-decision-2026-12).
- **Field names** are ours, since no vendor Modbus document covers the device. Give the community map's key under *Labels by source*.
  The community map's names aren't a rating signal; the GridBOSS manual is, and so are readings that meet the live-report rule.
- **[`fields-gridboss.md`](fields-gridboss.md)** collects these tables and lists the served registers no file covers yet. `fields.md`
  stays inverters only.

### Table columns

- `scale` is the factor from the raw register to the unit (`0.1` for 0.1 V).
  `decimals` is the number of places a display should show: the HMI's when traced.
- `metadata source` is `HMI trace` when traced, otherwise
  `EG4-18KPV-12LV-Modbus-Protocol.pdf` (or `firmware trace` / `black-box test`
  if neither: say which).
- One row per **published field**: bitfields and packed bytes get one row each
  (e.g. HR 152 low byte = `ACFirstStartHour`, high byte = `ACFirstStartMinute`).
- For enums/bitfields put the value table in the model's section (or Behavior if every model shares it) and rate it:
  is `0/1/2` proven by **rendering each value on the HMI** (and matching the
  manual's option list), or only from the Modbus PDF?
- Use the Modbus PDF's register name in the `field` column (that is what
  downstream maps key on); say if the 12000XP HMI calls it something else.
- `home` (input registers) says whether that model's main overview page shows
  the field (see [the home columns](#the-home-columns-12000xp-home-18kpv-home); the 6000XP's are
  from its manual, LCD-traced where the cell says so, see [the 6000XP columns](#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)):
  `yes (where)` or `no`.
- `range (default)` (holding registers) is the range that model accepts, with its default in brackets; `—` if the file doesn't know.
- [`fields.md`](fields.md) folds the tables into one row per field, with a column per model (`12000XP confidence`, …).

### Labels by source

`### Labels by source`, first in Evidence, records **what every source calls each field and what it says the field does**. A second
table compares our description with the Monitor Center; fields it is silent on go in one line under it.

```markdown
| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 24 ReconnectTime | Modbus PDF p.15 | `ReconnectTime` | reconnection waiting time, 0-900 s |
|  | 18kPV LCD | `Reconnect time(S)` Advanced (p43) | editable, whole seconds |
|  | 18kPV manual p.50 | `Reconnect time(S)` (Advanced figure) | label only |
|  | Monitor Center Overview p.22, p.40 | `Reconnect Time(s)` | the wait after an abnormal grid event before trying to reconnect |

| field | our description vs the Monitor Center |
|---|---|
| HR 24 ReconnectTime | adds: the per-model range and default |
```

- **Sources, in this order**, one row each where the source names or describes the field: Modbus
  PDF; 12000XP HMI; 12000XP manual; 18kPV LCD; 18kPV manual (incl. the LCD Menu Map); 6000XP LCD;
  6000XP manual; LuxPower twin manual(s); Monitor Center (a page fetched for the model, a manual's Monitor Center
  chapter, or the Overview as background: name which). Leave out a silent source; if every source but the Modbus PDF is silent, say
  so in one row (`others | — | silent`).
- **Labels are verbatim**, in backticks, with the page or screen where they appear (they are the
  interface vocabulary, which may cross over from `lxp-factory`). **Descriptions are always in our
  own words**, short: never paste a vendor sentence (see `lxp-factory/AGENTS.md`).
- **The chosen description** (the `description` cell in `## Fields`) says what the field is and does, in 1-3 sentences: meaning, unit,
  and anything a register-map user needs (range or encoding, per-model differences, what it gates or
  is gated by). It must not claim more than the evidence in the file supports; where a vendor
  description isn't backed by our trace, say so ("not traced") rather than repeat it as fact.
- **vs Monitor Center** is one of: `agrees`; `adds: ...` (we know more, e.g. range, encoding,
  per-model behaviour); `corrects: ...` (the Monitor Center text is wrong for this register, e.g. a
  unit); `narrows: ...` (it describes a broader feature than the register holds); or `— (silent)`.
- Fields that no model serves get one description row ("not served on any model; Modbus PDF
  meaning: ...") and only the Modbus PDF label row.

## How a register is traced (tools)

All tools are read-only and run against `reference/ceaa-07xx_vE_260214.bin`
(`python3 tools/hex2bin.py <private .hex> reference/ceaa-07xx_vE_260214.bin`).

1. **Modbus end — which RAM serves the register:**
   `python3 tools/reg_ram_trace.py ir 0 160` / `… hr 0 256` calls the factory
   getters (`sub_0801deec` input, `sub_0801d48c` holding) per register, lists the
   RAM read, and the probe result shows the transform (`0x1234 → 0x01d2` = ÷10).
   "reads=[]" means the getter serves a constant/0 for that register on this image.
2. **HMI end, Data menu — which row renders that RAM:**
   `python3 tools/hmi_data_trace.py` lists every Data-tab row (label, format code,
   rendered unit/decimals, source RAM, transform).
3. **HMI end, Settings menus:** `python3 tools/ramxref.py <ram>` finds the
   functions touching the setting's RAM; per-field editors look like
   `sub_08008c10` (points the edit cursor `0x2000d8bc` at the field, then calls a
   shared editor). Confirm by rendering:
4. **Seed and render:** `python3 tools/hmi_trace.py shot --keys … --seed ADDR=VAL[:W] --out x.png`
   (add `--reseed` for telemetry the firmware overwrites). For enums, render
   each value in turn and read the option text off the screen.

5. **Join both ends in bulk (finds links nobody has looked for):** run `reg_ram_trace.py ir 0 240`
   / `ir 521 599` / `hr 0 256` and `hmi_data_trace.py`, then intersect the RAM ranges: an IR whose
   RAM a Data row reads is a candidate trace. For holdings, intersect each HR's RAM with the
   `tools/ramxref.py` readers in the HMI code band (`0x08005000`-`0x0800ffff`). Then resolve
   shared words to bits (`lsr`/`ubfx`/`bfi` after each load) and name each drawer from the
   Settings field table at `0x200008d0` (label `+8`, drawer `+0xc`, read after boot). Run on
   2026-12: the **Data-menu join found no unclaimed link** (every match was already traced; the
   hidden Other rows `T0`, `T3`, `OCP`, `SubStatus*` and the `*LimitReason`/`*CurrLimit` rows read
   no RAM, except `Chg/Dischg_CurrLimit`, which show HR 101/102's RAM). The **Settings join found six
   fields**: HR 110 bits 7/10/14/15 and 5-6, and HR 179 b0 ([function-switches](topics/function-switches.md),
   [function-switches-2](topics/function-switches-2.md)).

### Data-menu format codes (decoded by rendering raw 12345 through each)

| fmt | renders as | fmt | renders as |
|---|---|---|---|
| 0 | 0.1 V | 9 | plain integer |
| 1 | 0.1 A | 10 | 0.1 Hz (4-digit field) |
| 2 | 0.1 kWh | 11 | 0.1 VA |
| 3 | 0.1 W | 12 / 13 | fault / warning flag icon |
| 4 | 1 % (3-digit field) | 14 | 32-bit hex `XXXX XXXX` |
| 5 | 0.1 % (4-digit field) | 15 | operating-status text |
| 6 | 0.1 Ah | 16-19 | parallel status / role / type / phase text |
| 7 | 0.1 °C | 20, 21 | other enum text |
| 8 | 0.1 °C signed/offset variant | 22 | 1 W |

The format code describes the **table value**, which the filler may have
rescaled from the register's RAM (e.g. `Fgrid` is RAM ÷10 shown at 0.1 Hz, while
IR 15 serves the same RAM raw at 0.01 Hz). Always compose both transforms.

### Factory HMI screen map (07 image) and key paths

Keys: `PA11` Enter, `PA8` Down, `PC9` Up, `PC8` Esc. From the overview:
`Data` = `PA11,PA8,PA11`; `Settings` = `PA11,PC9,PA11` (Up wraps from Home to
Setting — the Down,Down,Down route crashes the emulation, see Harness limits).
Within Settings: `PA8` = next tab right, `PC9` = next tab left, then `PA11`
enters the page selector and `PA8` pages forward.

| menu › tab | pages | reach (from overview) | fields shown |
|---|---|---|---|
| Overview | — | boot | time; PV P/V ×2 (area 2); status (3); battery SOC/V/P (4); EPS V/F/P (5); grid V/F/P (6); load P (7) |
| Data › Solar | 1 | `Data` | Vpv1/2, Ppv1/2, Epv1/2_day, Epv1/2_all |
| Data › Battery | 2 | `Data`,`PA11`,`PA8` | Vbat, Ibat, Pchg, Pdischg, Vbat_Inv, BatState, SOC, SOH, Vchgref, Vcut, Vcellmax/min, Tcellmax/min; p2: CycleCnt, BatCapacity, Imaxchg, Imaxdischg, BMSEvent1/2, Echg/Edischg day/all |
| Data › Grid | 2 | `Data`,`PA11`,`PA8`×2 | Vgrid, Fgrid, VgridL1N/L2N, Vgen, Fgen, Pimport, Pexport, Pinv, Prec, Pload; p2: E{export,import,inv,rec,load}_{day,all} |
| Data › UPS | 2 | `Data`,`PA11`,`PA8`×3 | Veps, Feps, VepsL1N/L2N, Peps, Seps, PepsL1N/L2N, SepsL1N/L2N; p2: Eeps/EepsL1N/EepsL2N day/all |
| Data › LOAD | 1 | `Data`,`PA11`,`PA8`×4 | Psmart, Peps_port, Pgrid_side, Pload |
| Data › Parallel | 1+ | `Data`,`PA11`,`PA8`×5 | Status, Parallel Role/Type/Phase/Num/Addr, parallel fault flags |
| Data › Other | 1+ | `Data`,`PA11`,`PA8`×6 | Status, NextStatus, FaultCode, AlarmCode, Vbus1/2, VbusP/N, T1, T2, ExitReason1/2, Run_Trace (+ hidden rows T0/T3, OCP, limit reasons …) |
| Settings › Common | 2 | `Settings` | p1: Normal/Standby, PV Input Mode, Battery Type, Lithium Type, Green Function Enable, Battery ECO Enable, ISO Enable; p2: Set Time, Buzzer Enable, Buzzer On ExCfg Enable, Max Grid In Power |
| Settings › Application | 4 | `Settings`,`PA8` | p1: EPS Voltage Set, EPS Frequency Set, AC Input Range, PV Grid Off, N-PE Connect (Inner), PV Arc, PV Arc Fault Clear, RSD Enable; p2: AC First P1-P3 Start/End, PVChg First Stop Volt, PVChg First Stop SOC; p3: Hybrid Setting — Hybrid Mode, Export to Grid, Export Power Percent, Grid CT Connection (+ CT Sample Ratio, CT Direction Reversed while Grid CT Connection is checked); p4: Parallel Setting — Set System Type, Set Composed Phase, Battery Shared |
| Settings › Charge | 4 | `Settings`,`PA8`×2 | p1: Charge Current Limit, Lead-Acid Charge Voltage, System Charge Volt Limit, System Charge SOC Limit; p2: AC Chg Based On (+ mode-dependent sub-fields), AC Charge Battery Current; p3: Generator Charge Type, Gen Charge Bat Current, Gen Charge Start/End Bat SOC (or Volt), Max. Gen Input Power, Generator Boost Enable, Gen Quick Charge Start, Gen Cool Time; p4: Gen Charge Time P1/P2 Start/End |
| Settings › DisCharge | 3 | `Settings`,`PC9`×3 | p1: Discharge Control, Discharge Current Limit, Battery Warning SOC, Discharge Cut-off SOC, On Grid EOD SOC, Recovery Threshold SOC (Volt variants when Discharge Control = Use Volt); p2: Smart Load — Enable, Start PV Power, Grid Always On, Start/End SOC; p3: AC Couple — Enable, Start/End SOC |
| Settings › Other | 1 | `Settings`,`PC9`×2 | CT Power Offset, Fan1/2/4/5 Slope + Max Speed |
| Settings › Basic | 1 | `Settings`,`PC9` | SN, FW, Model |
| Settings › Debug | 1 | **hidden**: unreachable (tab-table flag, see below and [docs/50](../../50-factory-hidden-debug-menu.md)) | LED Light Factor, LED CtrEn, LED Ctr, LED Timer, LED Mode, Soft Timer, Measurement; no register |

Fields whose layout depends on another setting (e.g. Charge p2 sub-fields per
"AC Chg Based On", DisCharge SOC-vs-Volt) only appear when that mode is selected:
seed the mode first.

### Settings mode re-crawl: which fields no page draws (2026-12)

`python3 tools/hmi_field_crawl.py [--seed …] [--unhide N]` hooks every value drawer
in the Settings field table (`0x200008d0`, 122 entries) and every tab-draw function in
the tab table (`0x2000c1dc`, 20 entries: label, draw function, id `+8`, hidden flag
`+0xb`), then walks every Settings tab and page. Run in the bare-boot mode, with the
hidden Debug tab unhidden, and with HR 0 swept over battery types 0-3 and all 32
Lithium Type values (bits 10-14). The lead-acid, `Use Vol`, AC-charge-mode, generator
`Volt`, Grid CT, Smart Load and AC Couple variants had already been rendered in earlier
seeded crawls (their rows are traced in the topic files).
The hidden tabs, and why no key sequence reaches them, are written up in
[docs/50](../../50-factory-hidden-debug-menu.md).

- **The tab table holds 20 entries; Settings walks entries 0-8.** Entries 0-4 and 7 are
  the visible Common, Application, Charge, DisCharge, Other and Basic tabs. Entries 5
  `Energy`, 6 `History` and 19 `Flart Record` carry the hidden flag; entries 9-18 are the
  Data and Notice tabs. Entry **8 `Debug`** is also hidden: `sub_08010bac` (tab
  left/right) steps over any entry whose `+0xb` byte is 1, and the byte comes from the
  flash table at `0x08005614` copied at boot. No code writes it afterwards, so no key
  sequence reaches the Debug tab on a real unit.
- **Debug tab contents** (rendered only with the flag cleared in emulation, page
  function `sub_0800d828`): `LED Light Factor` (30.0 %), `LED CtrEn`, `LED Ctr`
  (`Fault`), `LED Timer`, `LED Mode`, `Soft Timer`, `Measurement` (`CT`) and a
  `Num:122` field count. The LED and Soft Timer drawers read `0x2000db37`,
  `0x20000660`/`0x20000662`, `0x2000051c` and `0x20002292`, which **no holding or input
  register serves** (see [docs/40](../../40-led-ring.md)). `Measurement` is the one
  exception: it reads `0x2000c869` bit 0, the low bit of the unpublished **HR 1**, and
  renders `Meter` for 0 and `CT` for 1 (seeded both ways; boot value 11 → `CT`). That is
  the bit that switches UART4 to polling the AFCI board
  ([arc-fault](topics/arc-fault.md#where-the-data-comes-from)). Because the tab is
  unreachable, this names the bit but is not HMI evidence for a rating.
- **Fields that no page draws in any mode tried:** entry 18 `Battery Wake up`,
  entries 23/24 `Fan3 Max Speed/Slope` (already noted in
  [temperatures-fans](topics/temperatures-fans.md)), entry 120 `Dry Control`, and entries 109/110
  `Error Record`/`Alarm Record` (drawn from Notice, not Settings). No tab-draw function
  passes ids 18 or 120 to `sub_08010760`. The `Battery Wake up` drawer (`0x0800a414`)
  reads HR 0's battery-type bits (`0x2000c867` bits 8-9) only to set its own entry's
  grey-out flag, so it is **not** evidence for HR 0 or for HR 179 b3.
  - **Correction (2026-12, follow-up):** entry 8 `Customized Capacity` **is** drawn. It
    appears on Common p1 for a lead-acid battery when `Lead-acid Capacity` is `Custom`
    (HR 0 bits 10-14 = 31). The battery-type sweep had never combined lead-acid with
    index 31. It edits HR 147 directly, and was render-and-write checked
    ([battery-setup](topics/battery-setup.md#trace-evidence-12000xp)).
  - **What the other three do**, found by swapping each into the Debug page's draw call
    so the factory drawer runs:
    - `Battery Wake up` renders `YES?`. It's an action button whose key handler (case 3
      of `sub_0800a414`) only shows the "set ok" pop-up on Enter (`sub_08011310(3)`) and
      writes nothing. It's an inert stub, unrelated to HR 179 b3.
    - `Dry Control` renders a checkbox for the byte `0x2000db39`. Only its own drawer
      and editor touch that byte: one literal-pool reference, no base-plus-offset access
      from a nearby base, and no reader in an emulated run with it seeded to 1. It's a
      dead setting.
    - Fan3 is covered in [temperatures-fans](topics/temperatures-fans.md): served as HR 246's low
      byte, unused by the fan task.
  - None of the three has a reachable screen, so none adds rating evidence. The Debug
    page swap is analysis only ([docs/50](../../50-factory-hidden-debug-menu.md#fields-no-page-draws)).
- **Non-Settings screens:** a read-watch over the overview, every Data tab and every
  Notice tab, on the RAM behind IR 6, 14, 18, 19, 22 (low nibble), 69/70, 71, 123,
  144-152 and 233, found HMI-band readers only for IR 13 (`Vgen`) and IR 153 (overview
  AC-couple block), both already traced. Every other read came from the Modbus,
  DSP-link or logging code.

Result: **no rating changes.** The crawl confirms that the remaining
below-high 12000XP registers have no HMI path in the shipped image, rather than one we
had not driven yet.

### Harness limits (honest gaps)

- **Some key paths crash the emulation**: from the main menu, Down×3 to
  *Setting*; moving right onto *DisCharge*; Down at Data-tab level. A periodic
  timer walk returns into RAM (`0x2000d8c8`) — an emulator interrupt/stack
  modelling gap, not factory behaviour. Use the routes in the table above.
- **Paging inside Data tabs** used to stall in the harness. With the current
  `tools/arm_sim.py` it works: Data › Battery p2 renders with keys
  `PA11,PA8,PA11,PA8,PA11,PA8`. Rows documented only from the table dump
  (`tools/hmi_data_trace.py`) are still firmware traces; say "table-traced, not
  rendered". `hmi_data_trace.py` covers the 32 warning-flag rows (fmt 13,
  `0x20001f40`-`0x20002130`). It notes that ExitReason1/2 carry fmt 9 in the table
  but render as 32-bit hex.
- **AC-charge End times, several windows together and ACChgType mode 3** used to blank
  the screen; they now render (seed `0x2000c88f=0x96` for mode 3; keys
  `PA11,PC9,PA11,PA8,PA8,PA11,PA8`).
- **Fault/warning status bits:** seeding the served words doesn't stick. Seed the
  classifier inputs with `--reseed` instead: `0x2000d808`/`0x2000d80c` (ARM-local fault/warning)
  and `0x2000cf2c`/`0x2000cf30` (bank words).
- Live telemetry is absent: seed the source RAM (and use `--reseed` where the
  firmware recomputes it, e.g. PV power is recomputed from V×I).
- Rendered screens are derived from the proprietary image — never commit them.
