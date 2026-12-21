# HR 166-169 — battery-low-to-utility (not served), AC-charge current, on-grid EOD voltage

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | Modbus PDF range | 07 boot | note |
|---|---|---|---|---|---|
| HR 166 | BatLowtoUtilityVoltage | 0.1 V | 444-514 | 0 | **not served** on ceaa-07xx (constant 0) |
| HR 167 | BatLowtoUtilitySOC | % | 0-100 | 0 | **not served** on ceaa-07xx (constant 0) |
| HR 168 | ACChgBatCurrent ("ACCharge Bat Current") | 1 A | 0-140 | 30 | HMI `AC Charge Battery Current` |
| HR 169 | OngridEOD_Voltage | 0.1 V | 400-560 | 420 (42.0 V) | HMI `On Grid EOD Volt` |

- **HR 166/167** are the 18kPV's "battery low → switch to utility" thresholds. The
  12000XP is off-grid-first and its getter returns a constant 0 for both; no HMI
  field reads a matching RAM.
- **HR 168** is the battery charge current used when charging from AC (the AC-charge
  sibling of `MaxGenChgBatCurr`, [HR 198](HR194_198-generator-charge.md), which uses
  the same ÷10 storage).
- **HR 169** is the on-grid end-of-discharge *voltage*; its SOC sibling (`On Grid EOD
  SOC`) is **HR 105 `EOD`** ([`HR105`](HR105-EOD.md)), not a register in this file.

## Where it lives

| reg | RAM | struct offset | storage | served as |
|---|---|---|---|---|
| HR 166 | — | — | — | constant 0 (`reads=[]`) |
| HR 167 | — | — | — | constant 0 (`reads=[]`) |
| HR 168 | `0x2000c8ec` | settings `+0x90` | u16, **0.1 A** | RAM ÷ 10 (probe `0x1234 → 0x01d2`) |
| HR 169 | `0x2000c903` | settings `+0xa7` | u16 (unaligned), 0.1 V | raw |

The HMI editor for HR 169 bounds it to `[max(HR 100 CutVoltDischg, 40.0 V), 58.0 V]`
(`sub_08009e50`); the `Discharge Cut-off Volt` editor in turn caps HR 100 at
`min(HR 169, HR 162, 56.0 V)` (`sub_08009dac`) — the cut-off may not exceed the
on-grid EOD or the warning voltage.

## Side-effects of writing

Not characterised: no boundary vectors for HR 166-169 in `wrsem_expected.py`, no
`SETTINGS_MAP` slot. Unknown whether a write to HR 166/167 is accepted (they read 0).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 166 | BatLowtoUtilityVoltage | battery-low-to-utility voltage | V | 0.1 | 1 | no | n/a (reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 167 | BatLowtoUtilitySOC | battery-low-to-utility SOC | % | 1 | 0 | no | n/a (reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 168 | ACChgBatCurrent | AC charge battery current | A | 1 | 0 | yes | very high (HMI `AC Charge Battery Current` 1 A + 12000XP manual p.55, p.68 + Modbus PDF) | no | n/a (not served: reads constant 0, writes refused) | yes | very high (LCD trace: setting 06 (second view `Iac nnA` (digits `1ac`): seeding u16 `0x2000643c` with 456/5678/271 shows 45/567/27 A (= register × 1)); 6000XP manual p.41 setting 6 `Ic` AC charge current 0-125 A, default 30 A (= emulated code default 30); served from u16 `0x2000643c` ÷ 10; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 0-110 A, not the manual's 125 A; the older manual's web setting `AC Charge Battery Current(A)` (v1.6.3 p.29, also v1.1.7-v1.6.0) gives 0-100 A, a third range) | HMI trace | — | — | — |
| HR 169 | OngridEOD_Voltage | on-grid EOD voltage | V | 0.1 | 1 | yes | very high (HMI `On Grid EOD Volt` 0.1 V + 12000XP manual p.58, p.70 + Modbus PDF; range medium) | yes | very high (LCD `On-grid Cut-off(V)` 0.1 V + 18kPV manual p.48 + Modbus PDF; writes 400-560) | yes | very high (LCD trace: setting 12 with discharge control by voltage (HR 120 bit 4 clear), area 3 (battery): seeding u16 `0x20006453` with 456/271 shows 45.6/27.1 (register × 0.1 V); 6000XP manual p.43 setting 12 `Eod` end-of-discharge voltage up to 58 V, default 42 V (= emulated code default 420); Modbus PDF agrees; served from u16 `0x20006453` raw; `tools/seg6k.py`; writes (`tools/write6k.py`) accept HR 100 up to 58.0 V, the manual's top) | HMI trace | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 166 BatLowtoUtilityVoltage | Modbus PDF p.24 | `BatLowtoUtilityVoltage` | battery voltage at which the load moves to the grid, used when discharge control is by voltage or both; 0.1 V, 44.4-51.4 V |
| HR 167 BatLowtoUtilitySOC | Modbus PDF p.24 | `BatLowtoUtilitySOC` | SOC at which the load moves to the grid, used when discharge control is by SOC or both; %, 0-100 |
| HR 168 ACChgBatCurrent | Modbus PDF p.25 | `ACCharge Bat Current` | charge current from AC, A, 0-140 |
|  | 12000XP HMI | `AC Charge Battery Current:` Settings › Charge p2/4 row 2 | editable, whole amps |
|  | 12000XP manual p.55 (Fig 14.22) | `AC Chg Battery Current` | 30 A in the figure; 0-250 A |
|  | 6000XP LCD | setting 06, second view `Iac nnA` | whole amps |
|  | 6000XP manual p.41 | setting 6 `Ic` / `AC Charge Current:` | AC charge current, 0-125 A, default 30 A |
|  | Lux SNA-US 6000 manual p.23 | `AC Charge Battery Current(A)` | web setting, 0-250 A |
|  | Monitor Center: 12000XP manual §16.3 p.68; 6000XP manual v1.1.7 p.19, p.22, v1.6.3 p.25, p.29 | `AC Charge Battery Current(A)` | current used when charging the battery from AC (the grid); 0-100 A |
| HR 169 OngridEOD_Voltage | Modbus PDF p.25 | `OngridEOD_Voltage` | 0.1 V, 40.0-56.0 V; active when TakeLoadTogether is on |
|  | 12000XP HMI | `On Grid EOD Volt:` Settings › DisCharge p1/3 (Use Volt) | editable, 0.1 V |
|  | 12000XP manual p.58 (Fig 14.26) | `On Grid EOD Volt` | 42.0 V in the figure |
|  | 18kPV LCD | `On-grid Cut-off(V)` discharge page (p22, p30) | editable, 0.1 V |
|  | 18kPV manual p.48; LCD Menu Map p.18 | `On-Grid Cut-off(V)`; `On-Grid Cut-off (%)/(V)` | voltage (and SOC) at which on-grid discharge ends |
|  | 6000XP LCD | setting 12 (area 3, voltage control) | editable, 0.1 V |
|  | 6000XP manual p.43 | setting 12 `Eod` | end-of-discharge voltage, up to 58 V, default 42 V |
|  | Lux SNA-US 6000 manual p.23; Lux LXP-LB-US 12K manual p.36 | `On-grid Cut-Off Volt(V)`; `On-grid Cut-off(V)` | on-grid end-of-discharge voltage |
|  | Monitor Center Overview p.25, p.37; 18kPV manual v2.4.2 p.52 | `On-Grid Cut-Off SOC(%)/Volt(V)` | while on grid and discharging into the load, discharge stops once the battery falls below this voltage (or SOC) |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.1.7 p.24, v1.6.3 p.31 | `On Grid EOD Voltage(V)` | at this voltage the inverter stops discharging and runs the loads from AC |

| field | description | vs Monitor Center |
|---|---|---|
| HR 166 BatLowtoUtilityVoltage | not served on any model; Modbus PDF meaning: battery voltage at which the load is handed to the grid. | — (silent) |
| HR 167 BatLowtoUtilitySOC | not served on any model; Modbus PDF meaning: battery SOC at which the load is handed to the grid. | — (silent) |
| HR 168 ACChgBatCurrent | Battery charge-current limit while charging from AC, in whole amps (stored internally as 0.1 A, served ÷ 10); default 30 A. 12000XP HMI max is a runtime model limit (250 A seen); 6000XP writes accept 0-110 A; the manuals give 0-100, 0-125 and 0-250 A. Not served on the 18kPV. | adds: the per-model limits (the Monitor Center chapters' 0-100 A is narrower than both firmwares) and that the 18kPV doesn't serve it |
| HR 169 OngridEOD_Voltage | On-grid end-of-discharge voltage, 0.1 V: while grid-connected, battery discharge stops at this voltage (the SOC twin is HR 105), used when discharge control is by voltage. Bounded below by HR 100 (and 40.0 V); max 58.0 V on the 12000XP HMI and 6000XP, 56.0 V on 18kPV writes; default 42.0 V (12000XP, 6000XP), 40.0 V (18kPV). The Modbus PDF's TakeLoadTogether gate is not traced. | adds: the per-model range and default, the HR 100 floor and the HR 105 SOC twin |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| BatLowtoUtilityVoltage (HR 166) | name / unit | `BatLowtoUtilityVoltage`, 0.1 V, 444-514 (Modbus PDF p.24) | none (no field; getter `reads=[]`) | not mentioned | low |
| BatLowtoUtilitySOC (HR 167) | name / unit | `BatLowtoUtilitySOC`, %, 0-100 (Modbus PDF p.24) | none | not mentioned | low |
| ACChgBatCurrent (HR 168) | name | `ACCharge Bat Current`, charge current from AC (Modbus PDF p.25) | `AC Charge Battery Current:` Settings › Charge p2/4 row 2 | "AC Chg Battery Current" (p.55, Fig 14.22); "AC Charge Battery Current(A)" (p.68, §16.3) | very high |
|  | unit / scale | A | 1 A, 0 dp (`37A` from RAM 370) | A | very high |
|  | default | — | getter boot 30 | 30 A (p.55) | high |
|  | range | 0-140 | editor `sub_08009ccc`: divisor 10, min 0, max = runtime limit `0x2000d0fa` (2500 = 250 A after the HMI-harness boot; set by `sub_08012944`) | 0-250 A (p.55); but 0-100 A (p.68) | high (HMI + 12000XP manual p.55 at 250 A; the manual's own p.68 says 100 A; the Modbus PDF's 140 A is a range difference only) |
| OngridEOD_Voltage (HR 169) | name | `OngridEOD_Voltage`, active when TakeLoadTogether enabled (Modbus PDF p.25) | `On Grid EOD Volt:` Settings › DisCharge p1/3, shown when Discharge Control = Use Volt | "On Grid EOD Volt" (p.58, Fig 14.26); "On Grid EOD Voltage(V)" (p.70, §16.4) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp | V, default 42.0 V | very high (boot 420 = manual default) |
|  | range | 400-560 | HMI editor `[max(HR100, 400), 580]` | not stated (searched p.58 and §16.4 p.70) | medium (HMI only; the Modbus PDF's 56.0 V max is a range difference, not a conflict; the Modbus write limit is not pinned) |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c`: cases 166/167 read no RAM (constant 0). Case 168 reads u16 `0x2000c8ec` and divides by 10 (bit-walk: bit 4 → 1, bit 15 → `0x0ccc`). Case 169 reads u16 `0x2000c903`, raw (bit-walk 1:1).
- **HMI end:** Settings field table (`0x200008d0`, 0x1c-byte entries; label `+8`, drawer `+0xc`): entry 73 `AC Charge Battery Current:` → drawer `sub_08009ccc` reads `0x2000c8ec` and passes divisor 10, min 0 and max `0x2000d0fa` to the shared editor; entry 54 `On Grid EOD Volt:` → drawer `sub_08009e50` reads `0x2000c903`, min `max(0x2000c8de, 400)`, max 580.
- **Render check:** seeded `0x2000c8ec = 370` → Settings › Charge p2 shows `AC Charge Battery Current: 37A` (the HMI shows RAM ÷ 10 = the HR 168 value). HR 169: seeded `0x2000c903 = 467` with Discharge Control = Use Volt (`0x2000c88f = 0x80`) → Settings › DisCharge p1 shows `On Grid EOD Volt: 46.7V`.
- **HR 168 max:** read `0x2000d0fa` = 2500 after the HMI harness boot (the same runtime-limit block holds `0x2000d0f0` = 240 for HR 176 and `0x2000d0f2` = 15000 for HR 177). The limit is model-derived; not driven to the clamp in the editor.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 166 170 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

- **HR 166-168 aren't served:** they read 0 and writes are refused. The 12000XP serves HR 168 (AC-charge current).
- **HR 169:** u16 `0x20008a0c` → VP `5173` (= reg) → discharge page (p22, p30) `On-grid Cut-off(V)`, s16 2.1. Writes accept 400-560; boot 400 (40.0 V). The 18kPV manual names the same setting: discharge-settings figure label `On-grid Cut-off(V)` and the text on choosing when to stop discharging on-grid by voltage (p.48). LCD + 18kPV manual + Modbus PDF agree on meaning and unit: **very high**. The 18kPV manual gives no range or default.

### Terminology / discrepancies

- Modbus PDF `ACCharge Bat Current` vs 12000XP HMI `AC Charge Battery Current` vs 12000XP manual "AC Chg Battery Current" — same setting.
- Modbus PDF `OngridEOD_Voltage` "active when TakeLoadTogether" vs 12000XP manual "inverter changes to on-grid mode at this voltage" vs 18kPV LCD/manual `On-grid Cut-off(V)` — same threshold; neither HMI has a TakeLoadTogether label.
- **HR 168 range:** Modbus PDF 0-140 A; the 12000XP manual says 0-250 A on p.55 and 0-100 A on p.68, so the manual disagrees with itself. The HMI editor's max is the runtime limit, 250 A after the harness boot, which matches p.55. Not black-box tested over Modbus.
- **HR 169 range:** HMI editor max 58.0 V; the Modbus PDF says 56.0 V; the 12000XP manual gives none. Was rated conflict against the Modbus PDF; under the current scale it is HMI-only (medium).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **No test yet.** HR 166-169 are not in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 166 | BatLowtoUtilityVoltage | not served (constant, no RAM read) | `0` | silent |
| HR 167 | BatLowtoUtilitySOC | not served (constant, no RAM read) | `0` | silent |
| HR 168 | ACChgBatCurrent | u16 `0x2000643c` ÷ 10 | `30` | p.41 setting 6 `Ic` AC charge current 0-125 A, default 30 A (= emulated code default 30) |
| HR 169 | OngridEOD_Voltage | u16 `0x20006453` raw | `420` | p.43 setting 12 `Eod` end-of-discharge voltage up to 58 V, default 42 V (= emulated code default 420) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 168 | ACChgBatCurrent | setting 06 (second view `Iac nnA` (digits `1ac`): seeding u16 `0x2000643c` with 456/5678/271 shows 45/567/27 A (= register × 1)) |
| HR 169 | OngridEOD_Voltage | setting 12 with discharge control by voltage (HR 120 bit 4 clear), area 3 (battery): seeding u16 `0x20006453` with 456/271 shows 45.6/27.1 (register × 0.1 V) |
