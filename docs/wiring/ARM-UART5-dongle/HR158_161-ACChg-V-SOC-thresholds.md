# HR 158-161 — AC-charge start/end thresholds (battery voltage / SOC)

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 158 | ACChgStartVolt | AC charge start voltage | Charging from the grid starts at or below this battery voltage, when it goes by voltage. **18kPV:** Used only when HR 120 bit 1 is set and HR 179 bit 9 selects voltage. **GridBOSS:** Raised to 385 or more at every start. | HMI trace |
| HR 159 | ACChgEndVolt | AC charge end voltage | Charging from the grid stops at this battery voltage, when it goes by voltage. | HMI trace |
| HR 160 | ACChgStartSOC | AC charge start SOC | Charging from the grid starts at or below this SOC, when it goes by SOC. **18kPV:** Used only when HR 120 bit 1 is set and HR 179 bit 9 selects SOC. The stop SOC is HR 67. **XR 60:** The stop SOC is HR 67. | HMI trace |
| HR 161 | ACChgEndSOC | AC charge end SOC | Charging from the grid stops at this SOC, when it goes by SOC. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |

## Behavior

- **Same units on every model:** 0.1 V for HR 158/159, whole % for HR 160/161.
- **Charging starts at or below the start value and stops at the end value.** The voltage pair or the SOC pair applies,
  depending on the charge mode: **AC Chg Based On** (HR 120 bits 1-3, `ACChgType`; [`HR120`](HR120-SysEnable.md)) on the
  12000XP, HR 120 bit 1 with HR 179 bit 9 on the 18kPV.
- **HR 161 isn't served on the 18kPV.** Its stop SOC is HR 67.
- **Start and end limit each other:** a start value can't exceed its end value, so write each pair in the
  [right order](write-order.md).
- **Ranges and boot values differ on the 18kPV.** The 12000XP and 6000XP share the same defaults.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 158 | ACChgStartVolt | V | 0.1 | 1 | yes | very high | HMI 384-570; manual 384-570; Modbus 384-570; follows HR 159 (464) |
| HR 159 | ACChgEndVolt | V | 0.1 | 1 | yes | very high | HMI 480-590; manual 480-590; Modbus 480-590; follows HR 158 (480) |
| HR 160 | ACChgStartSOC | % | 1 | 0 | yes | very high | HMI 1-90; manual 1-90; Modbus 1-90; follows HR 161 (20) |
| HR 161 | ACChgEndSOC | % | 1 | 0 | yes | very high | HMI 20-100; manual 20-100; Modbus 20-100; follows HR 160 (100) |

The voltage pair is used when **AC Chg Based On** (HR 120 `stSysEnable` bits 1-3) selects a battery-voltage mode, the SOC pair
when it selects a SOC mode. The generator-charge thresholds in [`HR194_198`](HR194_198-generator-charge.md) are the
counterpart, with the same ranges and the same 46.4 V / 48.0 V / 20 % / 100 % defaults.

### Where it lives

Main settings struct (`0x2000c85c`, config-flash slot 0). The HR getter (`sub_0801d48c`) serves all four as raw copies.

| reg | served from | settings offset | shown as (Settings › Charge p2/4) |
|---|---|---|---|
| HR 158 | u16 `0x2000c8ee` | `+0x92` | `AC Charge Battery Voltage:` › `Start:`, 0.1 V, in a voltage mode |
| HR 159 | u16 `0x2000c8f0` | `+0x94` | same row, `End:` |
| HR 160 | u8 `0x2000c8f2` | `+0x96` | `AC Charge Battery SOC :` › `Start:`, 1 %, in a SOC mode |
| HR 161 | u8 `0x2000c8f3` | `+0x97` | same row, `End:` |

Readers besides the HMI and the dongle: `sub_08012cd8`, `sub_08013808` (settings/DSP-push family), `sub_080246a0`,
`sub_08024ffc`, `sub_08034e14`. The charge-control consumers are not unwound here.

### Writes and side-effects

- **HMI editor limits** are in the range column. The voltage step is 0.1 V.
- **Modbus write limits** are in [write-order.md](write-order.md). HR 158 takes 384-570 with HR 159 = 590 (2026-12, emulated). The [`HR162_165`](HR162_165-BatLow-discharge-cutoff.md) T17 sweep notes that the
  write handler accepts HR 158-161 within the published spec ranges, but no boundary vectors are pinned in
  `wrsem_expected.py`.
- **Persistence** to the config flash (slot-0 offsets) is not pinned in `SETTINGS_MAP`.

### Why these ratings

All four: HMI + 12000XP manual + Modbus PDF p.24 agree on name and unit, and the rows are rendered.

| field | basis |
|---|---|
| HR 158 | **very high:** manual p.56 (Fig 14.23), p.57 (Bat Volt and Time). **Range: high:** HMI and manual (p.56; p.68 §16.3) say 38.4-57 V; the Modbus PDF stops at 52.0 V |
| HR 159 | **very high,** range too: manual p.56, p.57; 48-59 V (p.56, p.68) as in the HMI and the Modbus PDF |
| HR 160 | **very high:** manual p.56, p.57 (SOC and Time). **Range: high:** HMI and manual p.68 say 1-90 %; the Modbus PDF starts at 0 |
| HR 161 | **very high,** range too: manual p.56; 20-100 % (p.68) as in the HMI and the Modbus PDF |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 158 162 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 158 | ACChgStartVolt | V | 0.1 | 1 | yes | very high | manual 400-570; Modbus 400-570; follows HR 159 (400) |
| HR 159 | ACChgEndVolt | V | 0.1 | 1 | yes | very high | manual 420-590; Modbus 420-590; follows HR 158 (560) |
| HR 160 | ACChgStartSOC | % | 1 | 0 | yes | very high | manual 0-90; Modbus 0-90; follows HR 67 (5) |
| HR 161 | ACChgEndSOC | — | — | — | no | n/a (not served) | — |

### Where each register lives (18kPV)

| reg | served from | VP | shown as (AC-charge page, p21 and p29) |
|---|---|---|---|
| HR 158 | u16 `0x20008a4a` | `5152` (= reg) | `Start AC charge Volt (V)`, s16 2.1 |
| HR 159 | u16 `0x20008a14` | `5175` (= reg) | `Stop AC charge Volt (V)`, s16 2.1 |
| HR 160 | byte `0x20008a49` | `5143` high byte (= reg) | `Start AC charge SOC(%)`, u8 3.0 |

- **HR 161 (end SOC) isn't served:** it reads 0 and writes are refused. The LCD's `Stop AC charge SOC(%)` (p21 at 694,315) is
  VP `511E` low byte = **HR 67** (`0x2000890b`).
- **Writes:** with the defaults loaded, raw 400-540, 420-590 and 0-90. HR 158 stays 2.0 V below HR 159, so it reaches 570 once that is 590.
  HR 160 stops at 90 even with HR 67 = 100 (`tools/hr_write_order.py --model 18k seq 67=100 160 0 110`). The portal figures of manual v2.4.2
  (p.44, p.50) give 40-57 V, 42-59 V and 0-90 %.

### Why these ratings (18kPV)

HR 158-160 are **very high:** LCD trace (same-RAM proof) + 18kPV manual with the same setting and unit + Modbus PDF. The manual
gives no ranges or defaults.

| field | 18kPV manual |
|---|---|
| HR 158 | p.47 charge-settings figure, label `Start AC charge Volt (V)`; p.56 (AC Charge Mode) "Start/Stop AC charge SOC (%)/Volt (V)" |
| HR 159 | p.47 text and figure, "Stop AC charge Volt (V)": the target battery voltage for grid charging; p.56 |
| HR 160 | p.47 figure label `Start AC charge SOC(%)`; p.56 |
| HR 161 | **n/a (not served):** constant 0, writes refused |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 158 | ACChgStartVolt | V | 0.1 | 1 | yes | very high | manual 354-520; Modbus 384-570; follows HR 159 (464) |
| HR 159 | ACChgEndVolt | V | 0.1 | 1 | yes | very high | manual 480-590; Modbus 480-590; follows HR 158 (480) |
| HR 160 | ACChgStartSOC | % | 1 | 0 | yes | very high | manual 1-90; Modbus 1-90; follows HR 161 (20) |
| HR 161 | ACChgEndSOC | % | 1 | 0 | yes | very high | manual 20-100; Modbus 20-100; follows HR 160 (100) |

### Where each register lives (6000XP)

| reg | served from | 6000XP manual p.44, setting 14 |
|---|---|---|
| HR 158 | u16 `0x2000643e` raw | AC charge start voltage 35.4-52 V |
| HR 159 | u16 `0x20006440` raw | AC charge end voltage 48-59 V |
| HR 160 | byte `0x20006442` raw | AC charge start SOC 1-90 % |
| HR 161 | byte `0x20006443` raw | AC charge end SOC 20-100 % |

**LCD trace** (seeded register RAM → setting 14, area 3 (battery); areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | shown | LCD trace |
|---|---|---|
| HR 158 | first value, AC charge by voltage | seeding 401 shows `40.1` (= register × 0.1 V) |
| HR 159 | second value, AC charge by voltage | seeding 567 shows `56.7` (= register × 0.1 V) |
| HR 160 | first value, AC charge by SOC | seeding 37 shows `37` |
| HR 161 | second value, AC charge by SOC | seeding 86 shows `86` |

**Writes** (`tools/write6k.py`):

- **HR 158** accepts 38.4 V up to HR 159 (at most 57.0 V). The [manual's range differs](#conflicts).
- **HR 159** accepts 48.0-59.0 V, the manual's range.
- **HR 160** accepts 1 % up to HR 161 (90 % with the defaults), the manual's 1-90 %.
- **HR 161** accepts 20-100 %, the manual's range.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 158-161 | **very high:** LCD trace (setting 14) + 6000XP manual p.44 + Modbus PDF |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 158 | ACChgStartVolt | V | 0.1 | 1 | no | medium | Modbus 750-1130; follows HR 159 (750) |
| HR 159 | ACChgEndVolt | V | 0.1 | 1 | no | medium | Modbus 800-1180; follows HR 158 (1050) |
| HR 160 | ACChgStartSOC | % | 1 | 0 | no | medium | Modbus 0-90; follows HR 67 (5) |
| HR 161 | ACChgEndSOC | — | — | — | no | n/a (not served) | — |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 158 | `0x2000d6ce` u16 |
| HR 159 | `0x2000d698` u16 |
| HR 160 | `0x2000d6cd` u8 |
| HR 161 | constant 0 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 158, HR 159 | **medium:** limits of 75.0-100.0 V and 80.0-118.0 V, kept apart, fit a start and stop voltage for the roughly 100 V battery |
| HR 160 | **medium:** percentage limits that must stay below HR 67 (end SOC); the manual names the pair |
| HR 161 | **n/a (not served):** the register answers a constant and reads no RAM |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 158 | ACChgStartVolt | — | — | — | no | n/a (inherited) | — |
| HR 159 | ACChgEndVolt | — | — | — | no | n/a (inherited) | Modbus 480-590 (0) |
| HR 160 | ACChgStartSOC | — | — | — | no | n/a (inherited) | Modbus 5-90 |
| HR 161 | ACChgEndSOC | — | — | — | no | n/a (not served) | — |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| the served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |
| the rest | **n/a (not served):** the settings serializer never fills this number in |

## Evidence

### Labels by source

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

| field | our description vs the Monitor Center |
|---|---|
| HR 158 ACChgStartVolt | adds: unit, per-model range and default, and the HR 120 mode that enables it. corrects: the Overview's 50-59 V by-voltage range fits neither the firmware nor the manuals for the start value |
| HR 159 ACChgEndVolt | adds: unit, per-model range and default |
| HR 160 ACChgStartSOC | adds: per-model range and default, and the HR 120 mode that enables it |
| HR 161 ACChgEndSOC | adds: per-model range and default. narrows: on the 18kPV the Overview's `Stop AC Charge SOC` is HR 67 |

### Trace evidence (12000XP)

- **Modbus end:** HR getter `sub_0801d48c` cases 158/159 read u16 `0x2000c8ee`/`0x2000c8f0`, cases 160/161 read bytes `0x2000c8f2`/`0x2000c8f3`; all raw (probe `0x1234 → 0x1234` / `0x34 → 0x0034`; bit-walk 1:1).
- **HMI end:** the Settings field table (`0x200008d0`, 0x1c-byte entries, label at `+8`, value-drawer at `+0xc`) has entries 81-86 = `AC Charge Battery Voltage:` / `Start:` / `End:` / `AC Charge Battery SOC :` / `Start:` / `End:`. Their drawers: `sub_08008e5c` (Start V, value `0x2000c8ee`), `sub_08008e80` (End V, `0x2000c8f0`), `sub_08008ec8` (Start SOC, `0x2000c8f2`), `sub_08008efa` (End SOC, `0x2000c8f3`) — the same RAM the getter serves. The editor bounds are read from the arguments each drawer passes to the shared editor `sub_08006a38` (static): Start V (tail shared with `sub_08009120`) 384 (`0x180`) to min(HR 159, 570 `0x23a`); End V max(HR 158, 480 `0x1e0`) to 590 (`0x24e`); Start SOC 1 to min(HR 161, 90); End SOC max(HR 160, 20) to 100.
- **Render check:** seeded HR 120 `ACChgType` (`0x2000c88f` bits 1-3) = 2 plus `0x2000c8ee = 471`, `0x2000c8f0 = 553` → Settings › Charge p2 shows `AC Chg Based On: According to Bat Volt`, `AC Charge Battery Voltage: Start: 47.1V End: 55.3V`. SOC mode: seeded `0x2000c88f = 0x96` (`ACChgType` = 3) with `0x2000c8f2/3 = 17/93`, keys `PA11,PC9,PA11,PA8,PA8,PA11,PA8` → Settings › Charge p2/4 shows `AC Chg Based On: According to Bat SOC`, `AC Charge Battery SOC : Start: 17% End: 93%`.

### Names and terminology

- The Modbus PDF's `ACChg…Volt/SOC`, the 12000XP HMI's "AC Charge Battery Voltage/SOC Start/End", the 12000XP manual's "start/end charge voltage/SOC" and the 18kPV's "Start/Stop AC charge Volt/SOC" are the same settings. The Modbus PDF calls each pair "valid after selecting ACChg according to voltage / SOC".
- HR 120 `ACChgType` value 2 renders as `According to Bat Volt` (enum order per the 12000XP manual p.55: Disable, Time, Bat Volt, Bat SOC, Volt and Time, SOC and Time).
- **12000XP start voltage:** the Modbus PDF caps HR 158 at 52.0 V, while the manual (p.56, p.68) and the HMI editor both allow 57 V. A range difference with the Modbus PDF only doesn't count as a conflict. Not black-box tested over Modbus.

### Conflicts

- **HR 158 range, 6000XP:** writes accept 38.4-57.0 V, but the manual v1.7.3 p.44 says 35.4-52 V.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **No test yet.** HR 158-161 are not in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.

## History

- 12000XP: a blank screen was once seen in the SOC mode render. It no longer reproduces.
- 2026-12: the GridBOSS section was added.
