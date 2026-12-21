# HR 158-161 — AC-charge start/end thresholds (battery voltage / SOC)

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | Modbus PDF range | default (07 boot) | note |
|---|---|---|---|---|---|
| HR 158 | ACChgStartVolt | 0.1 V | 384-520 | 464 (46.4 V) | AC charge starts at/below this battery voltage |
| HR 159 | ACChgEndVolt | 0.1 V | 480-590 | 480 (48.0 V) | AC charge stops at this battery voltage |
| HR 160 | ACChgStartSOC | % | 0-90 | 20 | AC charge starts at/below this SOC |
| HR 161 | ACChgEndSOC | % | 20-100 | 100 | AC charge stops at this SOC |

The voltage pair is used when **AC Chg Based On** (HR 120 `stSysEnable` bits 1-3,
`ACChgType`; see [`HR120`](HR120-SysEnable.md)) selects a battery-voltage mode,
the SOC pair when it selects a SOC mode — the Modbus PDF says each pair is "valid after
selecting ACChg according to voltage / SOC". These are the AC-charge counterpart
of the generator-charge thresholds in [`HR194_198`](HR194_198-generator-charge.md)
(same ranges, same 46.4 V / 48.0 V / 20 % / 100 % defaults).

## Where it lives

Main settings struct (`0x2000c85c`, config-flash slot 0):

| reg | RAM | struct offset | width |
|---|---|---|---|
| HR 158 | `0x2000c8ee` | `+0x92` | u16 |
| HR 159 | `0x2000c8f0` | `+0x94` | u16 |
| HR 160 | `0x2000c8f2` | `+0x96` | u8 |
| HR 161 | `0x2000c8f3` | `+0x97` | u8 |

The HR getter (`sub_0801d48c`) serves all four as raw copies (bit-walk: every RAM
bit maps 1:1 to the register). Readers besides the HMI and the dongle:
`sub_08012cd8`, `sub_08013808` (settings/DSP-push family), `sub_080246a0`,
`sub_08024ffc`, `sub_08034e14` — the charge-control consumers are not unwound here.

## Side-effects of writing

Not characterised in this doc. The [`HR162_165`](HR162_165-BatLow-discharge-cutoff.md)
T17 sweep notes the write handler accepts HR 158-161 within the published spec
ranges, but no boundary vectors are pinned in `wrsem_expected.py`. Whether they
persist to the config flash (slot-0 offsets) is not pinned in `SETTINGS_MAP`.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 158 | ACChgStartVolt | AC charge start battery voltage | V | 0.1 | 1 | yes | very high (HMI `AC Charge Battery Voltage` `Start:` 0.1 V + 12000XP manual p.56 + Modbus PDF) | yes | very high (LCD `Start AC charge Volt (V)` 0.1 V + 18kPV manual p.47 figure, p.56 + Modbus PDF; writes 400-540) | yes | very high (LCD trace: setting 14 (with AC charge by voltage, the first value in area 3 (battery): seeding u16 `0x2000643e` with 401 shows `40.1` (= register × 0.1 V)); 6000XP manual p.44 setting 14 AC charge start voltage 35.4-52 V; served from u16 `0x2000643e` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 38.4 V up to HR 159 (at most 57.0 V); the manual says 35.4-52 V) | HMI trace | — | — | — |
| HR 159 | ACChgEndVolt | AC charge end battery voltage | V | 0.1 | 1 | yes | very high (HMI `End:` 0.1 V + 12000XP manual p.56 + Modbus PDF) | yes | very high (LCD `Stop AC charge Volt (V)` 0.1 V + 18kPV manual p.47 + Modbus PDF; writes 420-590) | yes | very high (LCD trace: setting 14 (with AC charge by voltage, the second value in area 3 (battery): seeding u16 `0x20006440` with 567 shows `56.7` (= register × 0.1 V)); 6000XP manual p.44 setting 14 AC charge end voltage 48-59 V; served from u16 `0x20006440` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 48.0-59.0 V, the manual's range) | HMI trace | — | — | — |
| HR 160 | ACChgStartSOC | AC charge start SOC | % | 1 | 0 | yes | very high (HMI `AC Charge Battery SOC` `Start:` + 12000XP manual p.56 + Modbus PDF; rendered) | yes | very high (LCD `Start AC charge SOC(%)` + 18kPV manual p.47 figure, p.56 + Modbus PDF; writes 0-90) | yes | very high (LCD trace: setting 14 (with AC charge by SOC, the first value in area 3 (battery): seeding byte `0x20006442` with 37 shows `37`); 6000XP manual p.44 setting 14 AC charge start SOC 1-90 %; served from byte `0x20006442` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 1 % up to HR 161 (90 % with the defaults), the manual's 1-90 %) | HMI trace | — | — | — |
| HR 161 | ACChgEndSOC | AC charge end SOC | % | 1 | 0 | yes | very high (HMI `End:` + 12000XP manual p.56 + Modbus PDF; rendered) | no | n/a (not served: reads constant 0, writes refused; the LCD's `Stop AC charge SOC(%)` is HR 67) | yes | very high (LCD trace: setting 14 (with AC charge by SOC, the second value in area 3 (battery): seeding byte `0x20006443` with 86 shows `86`); 6000XP manual p.44 setting 14 AC charge end SOC 20-100 %; served from byte `0x20006443` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 20-100 %, the manual's range) | HMI trace | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 158 ACChgStartVolt | Modbus PDF p.24 | `ACChgStartVolt` | battery voltage at which AC charging starts, used in the by-voltage mode; 0.1 V, 384-520 |
|  | 12000XP HMI | `AC Charge Battery Voltage:` › `Start:` Settings › Charge p2 (voltage modes) | 0.1 V, one decimal |
|  | 12000XP manual p.56; p.68-69 (§16.3, Monitor Center chapter) | `AC Chg Based On: According to Bat Volt`; `AC Charge Start Battery Voltage(V)` | AC charge starts at this voltage, 38.4-57 V |
|  | 18kPV LCD | `Start AC charge Volt (V)` AC-charge page (p21, p29) | 0.1 V |
|  | 18kPV manual p.47 figure; LCD Menu Map p.10, p.17 | `Start AC charge Volt (V)`; `Start AC Charge SOC(%)/Volt(V)` | the threshold at which grid charging begins |
|  | 18kPV manual p.56 (Monitor Center working modes) | `Start/Stop AC charge SOC (%)/Volt (V)` | start and stop points for grid charging |
|  | 6000XP LCD | setting 14 `AcCh`, first value in area 3 (by-voltage) | 0.1 V |
|  | 6000XP manual v1.7.3 p.44; v1.6.3 p.30 (Installer Settings, Monitor Center chapter) | `Start Voltage` (setting 14); `AC Charge Start Battery Voltage(V)` | 35.4-52 V (v1.7.3); 38.4-57 V (v1.6.3) |
|  | Lux SNA-US 6000 manual PDF page 28, 35 (6000XP) | `AC Charge Start Battery Voltage`; `Start Voltage` | charging starts below it; LCD range 35.4-52 V |
|  | Monitor Center Overview p.23, p.33 | `Start AC Charge SOC(%)/Volt(V)`; `Start/Stop AC Charge Volt(V)` | the voltage at which grid charging starts; p.23 also gives a by-voltage range of 50-59 V |
| HR 159 ACChgEndVolt | Modbus PDF p.24 | `ACChgEndVolt` | battery voltage at which AC charging cuts off, by-voltage mode; 0.1 V, 480-590 |
|  | 12000XP HMI | `AC Charge Battery Voltage:` › `End:` Settings › Charge p2 | 0.1 V, one decimal |
|  | 12000XP manual p.56; p.69 (§16.3, Monitor Center chapter) | `AC Chg Based On: According to Bat Volt` (end voltage); `AC Charge End Battery Voltage(V)` | AC charge stops at this voltage, 48-59 V |
|  | 18kPV LCD | `Stop AC charge Volt (V)` (p21, p29) | 0.1 V |
|  | 18kPV manual p.47; LCD Menu Map p.10, p.17 | `Stop AC charge Volt (V)`; `Stop AC Charge SOC(%)/Volt(V)` | target battery voltage for grid charging |
|  | 18kPV manual p.56 (Monitor Center working modes) | `Start/Stop AC charge SOC (%)/Volt (V)` | as HR 158 |
|  | 6000XP LCD | setting 14 `AcCh`, second value in area 3 (by-voltage) | 0.1 V |
|  | 6000XP manual v1.7.3 p.44; v1.6.3 p.30 (Installer Settings, Monitor Center chapter) | `End Voltage` (setting 14); `AC Charge End Battery Voltage(V)` | 48-59 V |
|  | Lux SNA-US 6000 manual PDF page 28, 35 (6000XP) | `AC Charge End Battery Voltage`; `End Voltage` | charging stops above it; 48-59 V |
|  | Monitor Center Overview p.23, p.33 | `Stop AC Charge SOC (%)/Volt(V)`; `Start/Stop AC Charge Volt(V)` | the voltage at which grid charging stops |
| HR 160 ACChgStartSOC | Modbus PDF p.24 | `ACChgStartSOC` | SOC at which AC charging starts, by-SOC mode; 0-90 % |
|  | 12000XP HMI | `AC Charge Battery SOC :` › `Start:` Settings › Charge p2 (SOC modes) | whole % |
|  | 12000XP manual p.56; p.68-69 (§16.3, Monitor Center chapter) | `AC Chg Based On: According to Bat SOC`; `AC Charge Start Battery SOC(%)` | AC charge starts at this SOC, 1-90 % |
|  | 18kPV LCD | `Start AC charge SOC(%)` (p21, p29) | whole % |
|  | 18kPV manual p.47 figure; LCD Menu Map p.10, p.17 | `Start AC charge SOC(%)`; `Start AC Charge SOC(%)/Volt(V)` | the threshold at which grid charging begins |
|  | 18kPV manual p.56 (Monitor Center working modes) | `Start/Stop AC charge SOC (%)/Volt (V)` | as HR 158 |
|  | 6000XP LCD | setting 14 `AcCh`, first value in area 3 (by-SOC) | whole % |
|  | 6000XP manual v1.7.3 p.44; v1.6.3 p.30 (Installer Settings, Monitor Center chapter) | `Start SOC` (setting 14); `AC Charge Start Battery SOC(%)` | 1-90 % (v1.7.3); 0-90 % (v1.6.3) |
|  | Lux SNA-US 6000 manual PDF page 28, 35 (6000XP) | `AC Charge Start Battery SOC`; `Start Soc` | charging starts below it; 1-90 % |
|  | Monitor Center Overview p.23, p.33 | `Start AC Charge SOC(%)/Volt(V)`; `Start/Stop AC Charge SOC(%)` | the SOC at which grid charging starts |
| HR 161 ACChgEndSOC | Modbus PDF p.24 | `ACChgEndSOC` | SOC at which AC charging stops, by-SOC mode; 20-100 % |
|  | 12000XP HMI | `AC Charge Battery SOC :` › `End:` Settings › Charge p2 | whole % |
|  | 12000XP manual p.56; p.69 (§16.3, Monitor Center chapter) | `AC Chg Based On: According to Bat SOC` (stop SOC); `AC Charge End Battery SOC(%)` | AC charge stops at this SOC, 20-100 % |
|  | 6000XP LCD | setting 14 `AcCh`, second value in area 3 (by-SOC) | whole % |
|  | 6000XP manual v1.7.3 p.44; v1.6.3 p.30 (Installer Settings, Monitor Center chapter) | `End SOC` (setting 14); `AC Charge End Battery SOC(%)` | 20-100 % |
|  | Lux SNA-US 6000 manual PDF page 28, 35 (6000XP) | `AC Charge End Battery SOC`; `End Soc` | charging stops above it; 20-100 % |
|  | Monitor Center Overview p.23, p.33 | `Stop AC Charge SOC (%)/Volt(V)`; `Start/Stop AC Charge SOC(%)` | the SOC at which grid charging stops (on the 18kPV that setting is HR 67, not this register) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 158 ACChgStartVolt | Battery voltage, 0.1 V, at or below which AC (grid) charging starts when charging is by voltage (12000XP AC Chg Based On 2 or 4). Range: 12000XP 38.4 V up to HR 159 (at most 57.0 V), default 46.4 V; 6000XP the same writes; 18kPV 40.0-54.0 V, boot 40.0 V, used when HR 120 bit 1 is set in voltage mode (HR 179 b9). | adds: unit, per-model range and default, and the HR 120 mode that enables it. corrects: the Overview's 50-59 V by-voltage range fits neither the firmware nor the manuals for the start value |
| HR 159 ACChgEndVolt | Battery voltage, 0.1 V, at which AC charging stops in the by-voltage modes. Range: 12000XP from HR 158 (at least 48.0 V) to 59.0 V, default 48.0 V; 6000XP 48.0-59.0 V; 18kPV 42.0-59.0 V, boot 56.0 V. | adds: unit, per-model range and default |
| HR 160 ACChgStartSOC | SOC, whole %, at or below which AC charging starts when charging is by SOC (12000XP mode 3 or 5). Range: 12000XP 1 % up to HR 161 (at most 90 %), default 20 %; 6000XP 1 % up to HR 161; 18kPV 0-90 %, boot 5 %, used when HR 120 bit 1 is set in SOC mode. | adds: per-model range and default, and the HR 120 mode that enables it |
| HR 161 ACChgEndSOC | SOC, whole %, at which AC charging stops in the by-SOC modes. Range: 12000XP from HR 160 (at least 20 %) to 100 %, default 100 %; 6000XP 20-100 %. Not served on the 18kPV, whose stop SOC is HR 67. | adds: per-model range and default. narrows: on the 18kPV the Overview's `Stop AC Charge SOC` is HR 67 |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ACChgStartVolt (HR 158) | name | `ACChgStartVolt`, AC-charge start battery voltage (Modbus PDF p.24) | `AC Charge Battery Voltage:` row, `Start:` sub-field — Settings › Charge p2, shown when AC Chg Based On is a voltage mode | "AC Chg Based On: According to Bat Volt" — start charge voltage (p.56, Fig 14.23); Bat Volt and Time (p.57) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (field-table fmt shared with the other 0.1 V rows) | V | very high |
|  | range / default | 384-520 | editor `sub_08008e5c` (tail shared with `sub_08009120`): min 384 (`0x180`), max min(End = HR 159, 570 `0x23a`), step 0.1 V | 38.4-57 V start (p.56; p.68 §16.3); default 46.4 V is the 07 boot value | high (HMI + 12000XP manual 38.4-57 V; Modbus PDF max 52.0 V — see discrepancies) |
| ACChgEndVolt (HR 159) | name | `ACChgEndVolt` (Modbus PDF p.24) | `End:` sub-field of the same row | end charge voltage (p.56, p.57) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp | V | very high |
|  | range / default | 480-590 | editor `sub_08008e80`: min max(Start = HR 158, 480 `0x1e0`), max 590 (`0x24e`) | 48-59 V (p.56; p.68) | very high |
| ACChgStartSOC (HR 160) | name | `ACChgStartSOC` (Modbus PDF p.24) | `AC Charge Battery SOC :` row, `Start:` sub-field — Charge p2 in a SOC mode | "According to Bat SOC" start charge SOC (p.56); SOC and Time (p.57) | very high |
|  | unit / scale | % | 1 %, 0 dp | % | very high |
|  | range | 0-90 | editor `sub_08008ec8`: min 1, max min(End = HR 161, 90) | 1-90 % (p.68) | high (HMI + 12000XP manual 1-90; Modbus PDF low bound 0) |
| ACChgEndSOC (HR 161) | name | `ACChgEndSOC` (Modbus PDF p.24) | `End:` sub-field of the SOC row | stop charge SOC (p.56) | very high |
|  | unit / scale | % | 1 %, 0 dp | % | very high |
|  | range | 20-100 | editor `sub_08008efa`: min max(Start = HR 160, 20), max 100 | 20-100 % (p.68) | very high |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c` cases 158/159 read u16 `0x2000c8ee`/`0x2000c8f0`, cases 160/161 read bytes `0x2000c8f2`/`0x2000c8f3`; all raw (probe `0x1234 → 0x1234` / `0x34 → 0x0034`; bit-walk 1:1).
- **HMI end:** the Settings field table (`0x200008d0`, 0x1c-byte entries, label at `+8`, value-drawer at `+0xc`) has entries 81-86 = `AC Charge Battery Voltage:` / `Start:` / `End:` / `AC Charge Battery SOC :` / `Start:` / `End:`. Their drawers: `sub_08008e5c` (Start V, value `0x2000c8ee`), `sub_08008e80` (End V, `0x2000c8f0`), `sub_08008ec8` (Start SOC, `0x2000c8f2`), `sub_08008efa` (End SOC, `0x2000c8f3`) — the same RAM the getter serves. The editor bounds in the range rows are read from the arguments each drawer passes to the shared editor `sub_08006a38` (static).
- **Render check:** seeded HR 120 `ACChgType` (`0x2000c88f` bits 1-3) = 2 plus `0x2000c8ee = 471`, `0x2000c8f0 = 553` → Settings › Charge p2 shows `AC Chg Based On: According to Bat Volt`, `AC Charge Battery Voltage: Start: 47.1V End: 55.3V`. SOC mode: seeded `0x2000c88f = 0x96` (`ACChgType` = 3) with `0x2000c8f2/3 = 17/93`, keys `PA11,PC9,PA11,PA8,PA8,PA11,PA8` → Settings › Charge p2/4 shows `AC Chg Based On: According to Bat SOC`, `AC Charge Battery SOC : Start: 17% End: 93%` (an earlier blank-screen result in this mode no longer reproduces).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 158 162 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) | 18kPV manual |
|---|---|---|---|---|
| HR 158 | u16 `0x20008a4a` | `5152` (= reg) | AC-charge page (p21, p29) `Start AC charge Volt (V)`, s16 2.1 | Charge-settings page figure, label `Start AC charge Volt (V)` (p.47); "Start/Stop AC charge SOC (%)/Volt (V)" (p.56, AC Charge Mode) |
| HR 159 | u16 `0x20008a14` | `5175` (= reg) | p21/p29 `Stop AC charge Volt (V)`, s16 2.1 | "Stop AC charge Volt (V)", target battery voltage for grid charging (p.47 text + fig); p.56 |
| HR 160 | byte `0x20008a49` | `5143` high byte (= reg) | p21/p29 `Start AC charge SOC(%)`, u8 3.0 | figure label `Start AC charge SOC(%)` (p.47); p.56 |

- **Ratings:** each of HR 158-160 has the LCD trace (same-RAM proof), the 18kPV manual naming the same setting with the same unit (V or %), and the Modbus PDF agreeing on meaning and unit: **very high**. The 18kPV manual gives no ranges or defaults.
- **HR 161 (end SOC) isn't served on the 18kPV:** it reads 0 and writes are refused. The 12000XP serves it. The 18kPV LCD's `Stop AC charge SOC(%)` (p21 at 694,315) is VP `511E` low byte = **HR 67** (`0x2000890b`), not HR 161.
- **Write limits (defaults loaded):** 400-540, 420-590 and 0-90. Boot values 400 (40.0 V), 560 (56.0 V), 5 %.

### Terminology / discrepancies

- Modbus PDF `ACChg…Volt/SOC` vs 12000XP HMI "AC Charge Battery Voltage/SOC Start/End" vs 12000XP manual "start/end charge voltage/SOC" vs 18kPV LCD/manual "Start/Stop AC charge Volt/SOC" — same settings.
- **Range (start voltage), not a conflict:** the Modbus PDF caps HR 158 at 52.0 V; the 12000XP manual (p.56, p.68) and the HMI editor (max 57.0 V) both allow up to 57 V. A range difference with the Modbus PDF only, so it does not count as a conflict. Not black-box tested over Modbus.
- **Range (start SOC):** the Modbus PDF allows 0; the 12000XP HMI editor and the 12000XP manual p.68 start at 1 %.
- HR 120 `ACChgType` value 2 renders as `According to Bat Volt` (enum order per the 12000XP manual p.55: Disable, Time, Bat Volt, Bat SOC, Volt and Time, SOC and Time).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **No test yet.** HR 158-161 are not in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 158 | ACChgStartVolt | u16 `0x2000643e` raw | `464` | p.44 setting 14 AC charge start voltage 35.4-52 V |
| HR 159 | ACChgEndVolt | u16 `0x20006440` raw | `480` | p.44 setting 14 AC charge end voltage 48-59 V |
| HR 160 | ACChgStartSOC | byte `0x20006442` raw | `20` | p.44 setting 14 AC charge start SOC 1-90 % |
| HR 161 | ACChgEndSOC | byte `0x20006443` raw | `100` | p.44 setting 14 AC charge end SOC 20-100 % |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 158 | ACChgStartVolt | setting 14 (with AC charge by voltage, the first value in area 3 (battery): seeding u16 `0x2000643e` with 401 shows `40.1` (= register × 0.1 V)) |
| HR 159 | ACChgEndVolt | setting 14 (with AC charge by voltage, the second value in area 3 (battery): seeding u16 `0x20006440` with 567 shows `56.7` (= register × 0.1 V)) |
| HR 160 | ACChgStartSOC | setting 14 (with AC charge by SOC, the first value in area 3 (battery): seeding byte `0x20006442` with 37 shows `37`) |
| HR 161 | ACChgEndSOC | setting 14 (with AC charge by SOC, the second value in area 3 (battery): seeding byte `0x20006443` with 86 shows `86`) |
