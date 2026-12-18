# Register provenance — how each IR/HR field is sourced, traced and rated

This file defines **how every per-register file in this directory states where
its facts come from and how sure we are**. Each `IR*`/`HR*` file carries a
`## Provenance & confidence` section in the format below, so that a downstream
consumer (e.g. the `lxp-esphome` register TSVs) can take name, unit, scale and
enum values straight from here and know which ones are proven.

## The three sources (and the fourth: our own firmware trace)

| key | source | what it gives | how cited |
|---|---|---|---|
| **PDF** | *EG4 18kPV-12LV Modbus RTU Protocol* (vendor PDF, private `lxp-factory`) | register number, spec name, unit/scale, range, enum values | "protocol p.N" |
| **HMI** | the **factory 12000XP HMI** (`ceaa-07xx` image) executing in our emulator — the real draw code painting the real LCD | on-screen label, rendered unit + decimals, enum option text, which tab/page | screen path (e.g. `Settings › Application › p2/4`) |
| **Manual** | *EG4 12000XP user manual* (private `lxp-factory`), §14 front-panel display | user-facing label, definition, defaults, ranges | "manual p.N, Fig 14.x" — **printed page number** (PDF page = printed + 4) |
| **Trace** | our firmware RE linking the two ends | which RAM a register is served from, and which HMI field renders that same RAM | function/RAM addresses (07 image) |

The **Trace** is what makes an HMI observation count for a *register*: the label
`Vpv1:` on screen is evidence for **IR 1** only because the IR 1 getter and the
Solar-tab row read the **same RAM** (`0x2000cea8`), with a known transform each way.

## Confidence scale

Rate each **attribute** of each field separately (name, unit/scale, values/enum,
range/default), because they are often proven to different degrees:

| rating | meaning |
|---|---|
| **very high** | PDF, HMI (traced) and manual all agree |
| **high** | HMI (traced) and manual agree; PDF silent or worded differently |
| **medium** | traced in firmware and agrees with **one** document (HMI+PDF with the manual silent, or a black-box test + PDF), or HMI+manual agree but the RAM link to the register is not proven |
| **low** | protocol PDF only — inferred, not traced (or the register is not served / reads constant on the 12000XP) |
| **conflict** | sources disagree and the disagreement is not resolved — say how |

A field is **traced** when the HMI attribute is backed by a firmware trace
(register RAM ⇄ rendered field) **and** its rating is *high* or *very high*.
Everything else is untraced, and its metadata still comes from the protocol PDF.

The rating and *traced* above are the **12000XP** columns (`12000XP traced`,
`12000XP confidence`), judged on the ceaa-07xx image with its own HMI.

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

The 18kPV sources are the **PDF**, the **LCD** (the DWIN config + page images, as
traced above) and an **18kPV manual or a real-unit observation**. The 18kPV manual is `lxp-factory/18kpv/EG4-18KPV-12LV-Manual-1.pdf`. Cite it by
printed page (printed = PDF page − 2). The 12000XP manual is **not** evidence for the 18kPV.

| 18kPV rating | meaning |
|---|---|
| **very high** | PDF and LCD (traced) agree, **and** a third independent 18kPV source agrees (an 18kPV manual, or the field read off a real unit against the dongle) |
| **high** | PDF and LCD (traced) agree |
| **medium** | traced in firmware and agrees with one document, or LCD+PDF agree but the RAM link (hop 1 ⇄ hop 2) is not proven |
| **low** | PDF only, or **not served** on this 18kPV image (reads constant / write ignored or refused) |
| **conflict** | sources disagree, unresolved: say how |

A field is **18kPV-traced** when hops 1 and 2 are shown to use the **same RAM**,
hop 3 places that VP next to a matching label, **and** the 18kPV rating is
*high* or *very high*. `—` in both 18kPV columns means **not yet assessed** on
18kPV. It does *not* mean the same as the 12000XP.

In a register file, 18kPV evidence goes in its own `### 18kPV` subsection (trace
evidence for the three hops, plus any behaviour difference from the 12000XP). The
`### Per-source detail` table stays the 12000XP one unless it says otherwise.

**Terminology:** where the sources agree on meaning but use different words
(e.g. PDF `Tinner` vs HMI `T1` vs manual "I/O board temperature"), merge them in
one row and **flag the wording difference** in a `Terminology` note. Do not
paste vendor prose: short labels and our own one-line paraphrase only (clean
room — see the private repo's `AGENTS.md`).

## Section format (in each `IR*`/`HR*` file)

```markdown
## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (12000XP); FAAB-1Bxx (18kPV).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 1 | Vpv1 | PV1 voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 3 | Vpv3 | PV3 voltage | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Vpv1 (IR 1) | name | `Vpv1`, PV1 voltage (protocol p.7) | `Vpv1:` Data › Solar; overview area (2) | `Vpv1` MPPT1 voltage (p.49, Fig 14.8); Fig 14.2 area 2 (p.44) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`350.1V`); overview truncates to whole V | V | very high |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 1 reads `0x2000cea8` (u16), raw copy.
- **HMI end:** Solar-tab filler `sub_0800dd7c` copies `0x2000cea8` raw into row `Vpv1:` (fmt 0 = 0.1 V); overview `sub_0800b1c8` prints it in whole volts.
- **Render check:** seeded `0x2000cea8 = 3501` → `Vpv1: 350.1V` (Data › Solar), `350V` (overview).

### Terminology / discrepancies
- PDF "PV1 voltage" vs manual "MPPT1 voltage" — same quantity (PV input 1 = MPPT 1).
```

Rules for the summary table:

- `scale` is the factor from the raw register to the unit (`0.1` for 0.1 V).
  `decimals` is the number of places a display should show — the HMI's when traced.
- `metadata source` is `HMI trace` when traced, otherwise
  `EG4-18KPV-12LV-Modbus-Protocol.pdf` (or `firmware trace` / `black-box test`
  if neither — say which).
- One row per **published field**: bitfields and packed bytes get one row each
  (e.g. HR 152 low byte = `ACFirstStartHour`, high byte = `ACFirstStartMinute`).
- For enums/bitfields put the value table in the per-source detail and rate it:
  is `0/1/2` proven by **rendering each value on the HMI** (and matching the
  manual's option list), or only from the PDF?
- Use the protocol PDF's register name in the `field` column (that is what
  downstream maps key on); say if the 12000XP HMI calls it something else.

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
| Settings › Application | 4 | `Settings`,`PA8` | p1: EPS Voltage Set, EPS Frequency Set, AC Input Range, PV Grid Off, N-PE Connect (Inner), PV Arc, PV Arc Fault Clear, RSD Enable; p2: AC First P1-P3 Start/End, PVChg First Stop Volt, PVChg First Stop SOC; p3: Hybrid Setting — Hybrid Mode, Export to Grid, Export Power Percent, Grid CT Connection; p4: Parallel Setting — Set System Type, Set Composed Phase, Battery Shared |
| Settings › Charge | 4 | `Settings`,`PA8`×2 | p1: Charge Current Limit, Lead-Acid Charge Voltage, System Charge Volt Limit, System Charge SOC Limit; p2: AC Chg Based On (+ mode-dependent sub-fields), AC Charge Battery Current; p3: Generator Charge Type, Gen Charge Bat Current, Gen Charge Start/End Bat SOC (or Volt), Max. Gen Input Power, Generator Boost Enable, Gen Quick Charge Start, Gen Cool Time; p4: Gen Charge Time P1/P2 Start/End |
| Settings › DisCharge | 3 | `Settings`,`PC9`×3 | p1: Discharge Control, Discharge Current Limit, Battery Warning SOC, Discharge Cut-off SOC, On Grid EOD SOC, Recovery Threshold SOC (Volt variants when Discharge Control = Use Volt); p2: Smart Load — Enable, Start PV Power, Grid Always On, Start/End SOC; p3: AC Couple — Enable, Start/End SOC |
| Settings › Other | 1 | `Settings`,`PC9`×2 | CT Power Offset, Fan1/2/4/5 Slope + Max Speed |
| Settings › Basic | 1 | `Settings`,`PC9` | SN, FW, Model |

Fields whose layout depends on another setting (e.g. Charge p2 sub-fields per
"AC Chg Based On", DisCharge SOC-vs-Volt) only appear when that mode is selected:
seed the mode first.

### Harness limits (honest gaps)

- **Some key paths crash the emulation**: from the main menu, Down×3 to
  *Setting*; moving right onto *DisCharge*; Down at Data-tab level. A periodic
  timer walk returns into RAM (`0x2000d8c8`) — an emulator interrupt/stack
  modelling gap, not factory behaviour. Use the routes in the table above.
- **Paging inside Data tabs** does not advance in the harness (the selector
  highlights but the page does not turn), so Data page-2 rows are documented from
  the table dump (`tools/hmi_data_trace.py`: label + format + source) rather than
  a rendered screen. That is still a firmware trace; say "table-traced, not
  rendered".
- Live telemetry is absent: seed the source RAM (and use `--reseed` where the
  firmware recomputes it, e.g. PV power is recomputed from V×I).
- Rendered screens are derived from the proprietary image — never commit them.
