# HR 105 — EOD (end-of-discharge SOC)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 105 | EOD | On-grid discharge cut-off SOC | With the grid present, the battery stops discharging at this SOC. The voltage form is HR 169. **12000XP:** HR 120 bits 4-5 choose between this and the voltage. **18kPV:** HR 179 bit 10 chooses between this and the voltage. **6000XP:** HR 120 bits 4-5 choose between this and the voltage. | HMI trace |

## Behavior

- **Whole % on every model**, and only the on-grid floor. The off-grid (EPS) floor is HR 125.
- **The SOC form only.** The voltage form is HR 169. Which one is used follows Discharge Control: HR 120 bits 4-5, or HR 179 bit 10
  on the 18kPV.
- **The write range differs:** up to 100 on the 12000XP and 6000XP, up to 90 on the 18kPV. The Modbus PDF says 10-90.
- **HR 125 sets the floor.** On the 12000XP and 6000XP a write below the higher of 10 and HR 125 is refused. The order to write
  the two in is in [write-order.md](write-order.md).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 105 | EOD | % | 1 | 0 | yes | very high | HMI 10-100; Modbus 10-100; follows HR 125; PDF 10-90 (15) |

- **Served from:** byte `0x2000c8fa` (settings `+0x9e`), raw.
- **Shown as:** `On Grid EOD SOC :`, Settings › DisCharge p1/3 row 5, `37%`. The row is there only when Discharge Control =
  Use SOC.

### Writes and side-effects

- Accepted from the higher of 10 and HR 125 up to 100, on the HMI (step 1) and over Modbus. With HR 125 at its default 15,
  a write of 10 is refused.
- **End-of-discharge SOC cutoff:** persisted to config flash and pushed to the DSP in the config snapshot over USART3
  ([`docs/08`](../../08-arm-dsp-config-protocol.md)).
- **SOC or Volt row:** chosen by Discharge Control (HR 120 bits 4-5) only. With HR 120 bit 6 (`OnGridEODType`) = 0 the HMI
  still shows the SOC row when DischgCtrlType = 1.
- **Related:** HR 125 `SOCLowLimitForEPSDischg` is the off-grid floor (`Discharge Cut-off SOC` on the HMI).

### Why these ratings

| field | basis |
|---|---|
| HR 105 | **very high:** HMI `On Grid EOD SOC` in whole % + 12000XP manual p.70 (§16.4) + Modbus PDF p.20. **Range: medium**, HMI editor only: the manual (p.58, p.70) gives none. The Modbus PDF's 10-90 differs from the firmware's top of 100, which isn't a conflict with the model's own sources. **Default 15 %: medium** (unseeded render and getter boot value); the manual gives a default only for the Volt sibling (42.0 V) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 105 106 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 105 | EOD | % | 1 | 0 | yes | very high | manual 0-90; Modbus 0-90; follows HR 125 (10) |

- **Served from:** byte `0x20008995`; VP `5132` high byte. That VP's low byte is the off-grid cut-off, HR 125.
- **Shown as:** `On-grid Cut-off(%)`, u8 3.0, discharge page (p22, p30).
- **Writes:** from HR 125 up to 90. HR 125 is 0 with the defaults.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 105 | **very high:** LCD `On-grid Cut-off(%)` in whole % + 18kPV manual p.48 + Modbus PDF `EOD`. The manual (Discharge Setting) describes the SOC at which discharge stops while on-grid, and its Discharge-page figure shows the same field. It gives no range, only the advice to use 20 % with EG4 batteries. The portal figure of v2.4.2 (p.52) gives 0-90 % |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 105 | EOD | % | 1 | 0 | yes | very high | manual 0-90; Modbus 10-100; follows HR 125 (15) |

- **Served from:** byte `0x2000644a`, raw.
- **Shown as:** setting 12 `Eod`, in area 3 (battery). Seeding the byte with 1/2/37/86 shows 1/2/37/86 % (`tools/seg6k.py`; areas
  are the manual's p.37 LCD areas).
- **Writes** (`tools/write6k.py`): accepted from the higher of 10 % and HR 125 up to 100 %. The manual's top is 90 %.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 105 | **very high:** LCD trace (setting 12) + 6000XP manual p.43 setting 12 `Eod` (end-of-discharge SOC up to 90 %, default 15 %, the emulated default too) + Modbus PDF |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 105 | EOD | % | 1 | 0 | no | medium | Modbus 0-100; follows HR 125 (10) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 105 | `0x2000d619` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 105 | **medium:** percentage limits, and HR 125 may not exceed it |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 105 | EOD | — | — | — | no | n/a (inherited) | Modbus 0-90 (10) |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 105 EOD | Modbus PDF p.20 | `EOD` | the SOC at which discharge is cut, 10-90 % |
|  | 12000XP HMI | `On Grid EOD SOC :` Settings › DisCharge p1/3 (shown when Discharge Control = Use SOC) | editable, whole % |
|  | 12000XP manual p.70 (§16.4, Monitor Center chapter) | `On Grid EOD SOC(%)` | the SOC at which the inverter changes over to on-grid operation (the p.58 LCD figure shows only the Volt sibling) |
|  | 18kPV LCD | `On-grid Cut-off(%)` discharge page (p22, p30) | editable, whole % |
|  | 18kPV manual p.48; LCD Menu Map p.18 | `On-grid Cut-off (%)`; `On-Grid Cut-off (%)/(V)` | when to stop discharging while on-grid, by SOC or voltage |
|  | 6000XP LCD | setting 12 `Eod` (area 3) | shows the byte as % |
|  | 6000XP manual v1.7.3 p.43 | `Eod` setting 12 (Battery Discharge Cutoff) | end-of-discharge SOC, from the off-grid cut-off up to 90 %, default 15 % |
|  | 6000XP manual v1.6.3 p.31 (Installer Settings, Monitor Center chapter) | `On Grid EOD SOC(%)` | stop discharging at this SOC and power the loads from AC; resume once SOC is 10 % above it |
|  | Lux LXP-LB-US 12K manual PDF page 40 (18kPV) | `On-grid Cut-off(%)` | end-of-discharge SOC while on-grid |
|  | Lux SNA-US 6000 manual PDF page 27, 34 (6000XP) | `On-grid CutOff SOC(%)` (portal); `Eod` setting 12 (LCD) | on-grid discharge floor; LCD range from the off-grid cut-off to 90 %, default 15 % |
|  | Monitor Center Overview p.25, p.37 | `On-Grid Cut-Off SOC(%)/Volt(V)` | while on-grid and discharging to the load, discharge stops below this SOC (or voltage) |

| field | our description vs the Monitor Center |
|---|---|
| HR 105 EOD | adds: the HR 125 floor, per-model range and default, and that the Volt form is a separate register (HR 169) |

### Trace evidence (12000XP)

- **Modbus end:** HR getter `sub_0801d48c` reads `0x2000c8fa` (settings `+0x9e`, u8), raw (probe `0x34 → 0x34`).
- **HMI end:** editor `sub_08009e9c` points the u8 edit cursor (`0x2000d8b4`) at settings `+0x9e`, menu object `0x20000ed4` = label `On Grid EOD SOC :` (label table built in `sub_08005830`).
- **Render check:** seeded `0x2000c8fa = 37` (with 0x2000c8e2=23, 0x2000c8e4=12) → `On Grid EOD SOC : 37%` on Settings › DisCharge p1.
- **HMI bounds:** `sub_08009e9c` uses min = HR 125 if ≥ 11 else 10, max 100, step 1.
- **Write validator** (`sub_0801f596` @0x08020ba6): the same rule as the HMI. It rejects a value < HR 125, < 10 or > 100. The "one-sided bound" seen black-box (docs/31 Q6) is this dynamic floor plus a ceiling of **100**, not 90.

### Names and terminology

- The Modbus PDF's `EOD` / "cut SOC for discharge", the HMI's and 12000XP manual's **On Grid EOD SOC** and the 18kPV's **On-grid Cut-off(%)** are the same setting.
- **`On Grid EOD Volt` is not this register.** It is **HR 169** (`OngridEOD_Voltage`, settings `+0xa7`): seeded `0x2000c903 = 489` → `On Grid EOD Volt: 48.9V` in Use Volt mode. `Discharge Cut-off Volt` is HR 100 (`+0x82`, seeded 431 → `43.1V`).
- The 12000XP manual's Fig 14.26 (p.58) shows an older layout (no Recovery Threshold row, different example values) than the 07 image renders.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 105 (EOD):** [`test_dsp_config.c`](../../../tests/test_dsp_config.c) sets `HR_EOD` and confirms it is carried in the config push.
- **DSP config-push grid-charge slot (T10):** the per-block filler packs HR 105 (end-of-discharge SOC %) into the ARM→DSP config frame at block 3 @0x1b (single byte). Differentially verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH` in [`dsppush_contract.py`](../../../tests/dsppush_contract.py)); see [block-03_06-gridcharge-slots.md](../ARM-USART3-DSP/block-03_06-gridcharge-slots.md).
- **Write validation (T04):** [`test_settings_validate.py`](../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../tests/settings_contract.py) — in-range `50` accepted, `9` (< min 10) rejected with Modbus exception 3, but `91` (> spec max 90) is **accepted** — the factory's ceiling is 100 and its floor is `max(10, HR 125)`, see Provenance above ([`docs/31`](../../31-factory-quirks.md) Q6, replicated for parity). Host [`test_settings_validate.c`](../../../tests/test_settings_validate.c).
- **Flash persistence (T03):** HR 105 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).

## History

- `On Grid EOD Volt` (default 42.0 V) was listed as HR 105's LCD field. That row is HR 169.
- 2026-12: the GridBOSS section was added.
