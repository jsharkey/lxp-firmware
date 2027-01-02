# Discharge limits and low-battery warnings

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP HR 105, 164, 168, 253-254; 18kPV HR 105, 115, 118-119, 169, 202, 253-254; 6000XP HR 105, 119, 162, 164, 168, 202, 253-254; XR 60 HR 104-105, 114-116, 118-119, 162-169, 202, 253-254.

**Also on this subject:**

- [function-switches](function-switches.md): HR 110 b15 Battery ECO; HR 120 b4-5 Discharge control; HR 120 b6 On-grid end of discharge based on
- [function-switches-2](function-switches-2.md): HR 179 b10 Discharge control by; HR 179 b3 Export PV only

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 104 | DischgChgSWCMD | Switch between charge and discharge (command) | Flips the direction of the battery power, by the Modbus PDF. No model takes a write or shows an effect. 0 = none; 1 = discharge to charge; 2 = charge to discharge. **18kPV:** Refused unless HR 0 bits 0-4 are 8 (Italy); then 0-2. **XR 60:** Refused unless HR 0 bits 0-4 are 8 (Italy); then 0-2. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 105 | EOD | On-grid discharge cut-off SOC | With the grid present, the battery stops discharging at this SOC. The voltage form is HR 169. **12000XP:** HR 120 bits 4-5 choose between this and the voltage. App 0x03-0x04 accept at most 90. **18kPV:** HR 179 bit 10 chooses between this and the voltage. Up to 100 from App 0x1F. **6000XP:** HR 120 bits 4-5 choose between this and the voltage. | HMI trace |
| HR 114 | ClearFunction | Clear parallel fault (command) | Writing 1 clears the fault code of the parallel system, by the Modbus PDF. EG4's site has it as the Clear Function button. **18kPV:** A read gives 1 while the parallel bus is in use, else 0; a write is a command. **XR 60:** It clears the seven parallel-system faults (E008-E011, E015, E028, E029) and the three parallel warnings (W012-W014), and nothing else. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 115 | OVFDerateStartPoint | Over-frequency derating, start | Power falls above this grid frequency. **18kPV:** ⚠️ From App 0x25 the unit is 0.001 Hz, not 0.01 Hz. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 116 | PtoUserStartdischg | Grid import that starts discharge | The battery starts discharging for the loads once the grid import is above this. **18kPV:** The v2.7.6 manual gives only the minimum, 50; the range is v2.4.2's. While HR 117 is still at its default, -50, a write of 0 is accepted too. From 3277 W on the DSP wraps and the battery discharges (docs/31 Q154). **XR 60:** Discharge starts 50 W below it. From App 0x08 a write goes up to 32767. **12000XP/6000XP:** Not served. | HMI trace |
| HR 118 | VbatStartDerating | Discharge derating, start voltage | Below this voltage the discharge power of a lead-acid battery is reduced. **12000XP/6000XP:** Not served. | HMI trace |
| HR 119 | wCT_PowerOffset | CT power offset | Added to the power that the grid CT measures. Import is positive. **12000XP:** The screen goes in steps of 5 W. **18kPV:** A write takes any word. The Monitor Center allows -1000 to 1000. **6000XP:** The Lux version's manual gives -200 to 200. | HMI trace |
| HR 162 | BatLowVoltage | Low-battery warning voltage | The inverter warns at this battery voltage, when discharge control goes by voltage. It isn't the cut-off, which is HR 100. **12000XP:** Raises the low-battery warning, IR 14 bit 1. It shows as W026 (IR 62-63 bit 26) after 1 s, and clears HR 254 above the value. **6000XP:** Raises the low-battery warning, IR 14 bit 1. It shows as W026 (IR 62-63 bit 26) after 1 s, and clears HR 254 above the value. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |
| HR 164 | BatLowSOC | Low-battery warning SOC | The inverter warns at this SOC, when discharge control goes by SOC. It isn't the cut-off, which is HR 125. **12000XP:** Raises the low-battery warning, IR 14 bit 5. App 0x03-0x04 accept at most 90. It shows as W026 (IR 62-63 bit 26) after 1 s, and clears HR 253 above the value. **6000XP:** Raises the low-battery warning, IR 14 bit 5. It shows as W026 (IR 62-63 bit 26) after 1 s, and clears HR 253 above the value. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |
| HR 168 | ACChgBatCurrent | AC charge current | The most battery current while charging from the grid. **12000XP:** The 250 A is worked out as it runs. The manual gives 0-250 A twice and 0-100 A once. From App 0x07 the highest value follows the rating (HR 0 bits 5-7): 180 A at 7.5 kW, 230 A at 10 kW, 270 A at 14 kW, else 250 A. **6000XP:** Same limit as HR 101. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |
| HR 169 | OngridEOD_Voltage | On-grid discharge cut-off voltage | With the grid present, the battery stops discharging at this voltage, when discharge control goes by voltage. The SOC form is HR 105. **12000XP:** The manual gives no range. Works whether or not the inverter runs beside the grid. **6000XP:** Works whether or not the inverter runs beside the grid. | HMI trace |
| HR 202 | ForcedDischgStopVolt | Forced discharge stop voltage | Forced discharge stops when the battery falls to this voltage. **18kPV:** Used while HR 179 bit 10 is on; otherwise HR 83 stops it by SOC. Discharging can start again 2.0 V above. **12000XP/6000XP:** Not served. | HMI trace |
| HR 253 | RecoveryThresholdSOC | Discharge recovery margin, SOC | How far the SOC must rise above the discharge cut-off before discharging starts again. It isn't the Modbus PDF's BatLowBackSOC (HR 165). **12000XP:** The manual gives a margin of 5 %. Works only from DSP 0x09. Before, the margin is fixed at 10 %. **6000XP:** The manual gives the same 10 % as a fixed margin, not as a setting. Works only from DSP 0x12. Before, the margin is fixed at 10 %. **XR 60:** Stored, but nothing uses it. **18kPV:** Not served. | HMI trace |
| HR 254 | RecoveryThresholdVolt | Discharge recovery margin, voltage | How far the battery voltage must rise above the discharge cut-off before discharging starts again. It isn't the Modbus PDF's BatLowBackVoltage (HR 163). **12000XP:** The manual gives a margin of 2 V. Works only from DSP 0x09. Before, the margins are fixed at 3.0 V (HR 100, 169) and 2.0 V (HR 162). **6000XP:** The manual gives the same 3 V as a fixed margin, not as a setting. Works only from DSP 0x12. Before, the margins are fixed at 3.0 V (HR 100, 169) and 2.0 V (HR 162). **XR 60:** Stored, but nothing uses it. **18kPV:** Not served. | HMI trace |
| HR 163 | — | not served | Not served on any model: reads 0. | firmware trace |
| HR 165-167 | — | not served | Not served on any model: reads 0. | firmware trace |

<!-- End of the generated part. -->

## Behavior

### HR 105 — EOD (end-of-discharge SOC)

- **Whole % on every model**, and only the on-grid floor. The off-grid (EPS) floor is HR 125.
- **The SOC form only.** The voltage form is HR 169. Which one is used follows Discharge Control: HR 120 bits 4-5, or HR 179 bit 10
  on the 18kPV.
- **The write range differs:** up to 100 on the 12000XP and 6000XP, up to 90 on the 18kPV. The Modbus PDF says 10-90.
- **HR 125 sets the floor.** On the 12000XP and 6000XP a write below the higher of 10 and HR 125 is refused. The order to write
  the two in is in [write-order.md](../write-order.md).

### HR 162-165 — battery-low *warning* points (BatLow) + warning recovery (BatLowBack)

- **HR 162/164 are warning points, not the discharge cut-off.** The related settings:

  | setting | voltage | SOC |
  |---|---|---|
  | low-battery warning | **HR 162** | **HR 164** |
  | discharge cut-off (off-grid) | HR 100 `Discharge Cut-off Volt` | HR 125 `Discharge Cut-off SOC` |
  | on-grid floor | HR 169 `On Grid EOD Volt` | HR 105 `On Grid EOD SOC` |
  | resume delta | HR 254 `Recovery Threshold Volt` | HR 253 `Recovery Threshold SOC` |
- **HR 120 bits 4-5 (DischgCtrlType) choose the family** that is shown and used: 0 voltage, 1 SOC, 2 both
  ([`function-switches`](function-switches.md)).
- **The lower bound moves with the cut-off:** HR 162 must be ≥ HR 100 (and ≥ 40.0 V), HR 164 must be ≥ HR 125.
- **HR 163/165 are served on no model**, and none of the four is served on the 18kPV.

### HR 166-169 — battery-low-to-utility (not served), AC-charge current, on-grid EOD voltage

- **HR 166/167 aren't served on any model.** They read a constant 0.
- **HR 168 is whole amps**, stored in 0.1 A and served ÷ 10 on the 12000XP and 6000XP. The 18kPV doesn't serve it.
- **HR 168's maximum differs per model:** a runtime model limit on the 12000XP HMI (250 A seen), 110 A on the 6000XP.
- **HR 169 is 0.1 V on every model**, but its top differs: 58.0 V on the 12000XP HMI and 6000XP, 56.0 V on the 18kPV.
- **HR 100 is HR 169's floor**, so write them in the [right order](../write-order.md).
- **HR 169's SOC sibling is HR 105** ([HR 105](#hr-105--eod-end-of-discharge-soc)). HR 169 applies when discharge control is by voltage.

### HR 104 — DischgChgSWCMD (discharge↔charge command)

- **Don't use it.** No model gives it a visible effect: the 12000XP and 6000XP serve a constant 0. The 12000XP and the 18kPV
  refuse every write.
- **The meaning comes only from the Modbus PDF** (p.20): a one-shot command that switches the battery's power direction.
  0 = no action, 1 = switch from discharging to charging, 2 = switch from charging to discharging.
- **Not the same as** the `Forced Discharge` settings (HR 82-89) or `AC Charge`.

### HR 114-119 — ClearFunction + derate / offset settings

- **Only HR 119 is served on every model.** HR 114-118 are served on the 18kPV; on the 12000XP and 6000XP they read a
  constant 0.
- **HR 119 is a signed 16-bit value** in whole W, import positive. Its limits and default differ per model.
- **HR 114 is a command, not a setting:** write 1 to clear the parallel-system fault code.
- **HR 118 applies to lead-acid batteries only.**
- **HR 117** isn't in the published map.

### HR 253-254 — recovery margin

⚠️ **On a GridBOSS, HR 224-322 are the smart-port settings** ([gridboss-smart-ports](gridboss-smart-ports.md)), nothing like the
fields below. Check the device type before you write any of them.

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 104 | DischgChgSWCMD | — | — | — | no | n/a (not served) | — |
| HR 105 | EOD | % | 1 | 0 | yes | very high | HMI 10-100; Modbus 10-100; follows HR 125; PDF 10-90; Monitor Center 10-90; EG4 Connect 10-90 (15) |
| HR 114 | ClearFunction | — | — | — | no | n/a (not served) | — |
| HR 115 | OVFDerateStartPoint | — | — | — | no | n/a (not served) | — |
| HR 116 | PtoUserStartdischg | — | — | — | no | n/a (not served) | — |
| HR 118 | VbatStartDerating | — | — | — | no | n/a (not served) | — |
| HR 119 | wCT_PowerOffset | W | 1 (signed) | 0 | yes | very high | HMI -200..200; Modbus -199..199; Monitor Center -199..199 (20) |
| HR 162 | BatLowVoltage | V | 0.1 | 1 | yes | very high | HMI 400-560; manual 400-560; Modbus 400-560; follows HR 100; Monitor Center 400-560; EG4 Connect 400-500 (440) |
| HR 164 | BatLowSOC | % | 1 | 0 | yes | very high | HMI 0-100; manual 0-90; Modbus 0-100; follows HR 125; Monitor Center 0-90; EG4 Connect 0-90 (20) |
| HR 168 | ACChgBatCurrent | A | 1 | 0 | yes | very high | HMI 0-250; manual 0-250; Modbus 0-250; Monitor Center 0-250; EG4 Connect 0-140 (30) |
| HR 169 | OngridEOD_Voltage | V | 0.1 | 1 | yes | very high | HMI 400-580; Modbus 400-580; follows HR 100; Monitor Center 400-560; EG4 Connect 400-560 (420) |
| HR 202 | ForcedDischgStopVolt | — | — | — | no | n/a (not served) | — |
| HR 253 | RecoveryThresholdSOC | % | 1 | 0 | yes | high name, medium default | HMI 2-100; Modbus 2-100 (10) |
| HR 254 | RecoveryThresholdVolt | V | 0.1 | 1 | yes | high name, medium default | HMI 10-250; Modbus 10-250 (30) |
| HR 163 | — | — | — | — | no | n/a (not served) | — |
| HR 165-167 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 105 — EOD (end-of-discharge SOC)

> Firmware: `ceaa-07xx`.

- **Served from:** byte `0x2000c8fa` (settings `+0x9e`), raw.
- **Shown as:** `On Grid EOD SOC :`, Settings › DisCharge p1/3 row 5, `37%`. The row is there only when Discharge Control =
  Use SOC.

#### Writes and side-effects

- Accepted from the higher of 10 and HR 125 up to 100, on the HMI (step 1) and over Modbus. With HR 125 at its default 15,
  a write of 10 is refused.
- **End-of-discharge SOC cutoff:** persisted to config flash and pushed to the DSP in the config snapshot
  ([`docs/08`](../../../08-arm-dsp-config-protocol.md)).
- **SOC or Volt row:** chosen by Discharge Control (HR 120 bits 4-5) only. With HR 120 bit 6 (`OnGridEODType`) = 0 the HMI
  still shows the SOC row when DischgCtrlType = 1.
- **Related:** HR 125 `SOCLowLimitForEPSDischg` is the off-grid floor (`Discharge Cut-off SOC` on the HMI).

#### Why these ratings

| field | basis |
|---|---|
| HR 105 | **very high:** HMI `On Grid EOD SOC` in whole % + 12000XP manual p.70 (§16.4) + Modbus PDF p.20. **Range: medium**, HMI editor only: the manual (p.58, p.70) gives none. The Modbus PDF's 10-90 differs from the firmware's top of 100, which isn't a conflict with the model's own sources. **Default 15 %: medium** (unseeded render and getter boot value); the manual gives a default only for the Volt sibling (42.0 V) |

### HR 162-165 — battery-low *warning* points (BatLow) + warning recovery (BatLowBack)

#### Where each register lives

| reg | served from | shown as |
|---|---|---|
| HR 162 | u16 `0x2000c8da` raw (settings `+0x7e`) | `Battery Warning Volt:` Settings › DisCharge p1/3 row 3, while Discharge Control = Use Vol; 0.1 V, 1 dp |
| HR 164 | u8 `0x2000c8e2` raw (settings `+0x86`) | `Battery Warning SOC :` same row, while Discharge Control = Use SOC; whole % |
| HR 163, 165 | constant 0 | nothing |

#### Writes and side-effects (HR 162-165)

- **HR 162** takes `max(400, HR 100)` to 560, which is 420-560 at the default HR 100. **HR 164** takes HR 125 to 100, which is 15-100 at
  the default HR 125. Anything else gets exception 3. The HMI editors apply the same limits
  ([sweep](#factory-bounds-are-cross-field-not-fixed)).
- **HR 163/165** refuse every value with exception 2 ([details](#the-dongle-rejects-the-two-recovery-registers-t17)).
- **Not known:** whether HR 162/164 persist to the config flash, and which code raises the warning
  ([open points](#factory-bounds-are-cross-field-not-fixed)).

#### Why these ratings (HR 162-165)

| field | basis |
|---|---|
| HR 162 | **very high:** HMI in 0.1 V + 12000XP manual p.58 (Fig 14.26), p.70 (§16.4) + Modbus PDF p.24. The PDF's "undervoltage alarm point" is the same setting in other words |
| HR 162 range | **high:** the HMI editor, the Modbus write check and the manual (40-56 V) all stop at 56.0 V. The Modbus PDF's 40.0-50.0 V is a range difference only |
| HR 162 default | **high:** 440 at boot + 44.0 V in the manual (p.58) |
| HR 164 | **very high:** HMI in whole % + 12000XP manual p.70 (§16.4) + Modbus PDF p.24 |
| HR 164 range | **conflict:** see [Conflicts](#conflicts) |
| HR 164 default | **medium (HMI only):** 20 % at boot and in an unseeded render. The manual gives none (searched p.58 Fig 14.26, drawn in Volt mode, and §16.4 p.70) |
| HR 163, 165 | **n/a (not served):** constant 0 (getter `reads=[]`), no HMI field, not in the manual. The Modbus PDF (p.24) has them as alarm recovery points, 42.0-52.0 V and 20-100 % |

### HR 166-169 — battery-low-to-utility (not served), AC-charge current, on-grid EOD voltage

#### Where it lives

| reg | served from | settings offset | shown as |
|---|---|---|---|
| HR 166, 167 | constant 0 (`reads=[]`) | — | nothing |
| HR 168 | u16 `0x2000c8ec` ÷ 10 (stored in 0.1 A; probe `0x1234 → 0x01d2`) | `+0x90` | `AC Charge Battery Current:` Settings › Charge p2/4 row 2, whole A |
| HR 169 | u16 `0x2000c903` raw (unaligned) | `+0xa7` | `On Grid EOD Volt:` Settings › DisCharge p1/3, 0.1 V, only when Discharge Control = Use Volt |

- **HR 168** is the battery charge current used when charging from AC. Its generator sibling is `MaxGenChgBatCurr`,
  [HR 198](generator.md), which uses the same ÷10 storage.
- **HR 169** is the on-grid end-of-discharge voltage. Its SOC sibling, `On Grid EOD SOC`, is HR 105.

#### Writes and side-effects (HR 166-169)

- **HR 168:** the HMI editor goes from 0 to the runtime limit `0x2000d0fa` (250 A after the HMI-harness boot). A Modbus write takes 0-250
  too (2026-12, `tools/hr_write_order.py --model 12k seq - 168 0 3000`).
- **HR 169:** the HMI editor keeps it within `[max(HR 100 CutVoltDischg, 40.0 V), 58.0 V]` (`sub_08009e50`).
- **HR 100 depends on HR 169:** the `Discharge Cut-off Volt` editor caps HR 100 at `min(HR 169, HR 162, 56.0 V)`
  (`sub_08009dac`), so the cut-off may not exceed the on-grid EOD or the warning voltage.
- **Modbus write limits aren't pinned by a test** ([write-order.md](../write-order.md) has the rules): there are no boundary vectors for HR 166-169 in `wrsem_expected.py` and no
  `SETTINGS_MAP` slot. Whether a write to HR 166/167 is accepted is unknown.

#### Why these ratings (HR 166-169)

| field | basis |
|---|---|
| HR 166, HR 167 | **n/a (not served):** they read a constant 0 on ceaa-07xx, no HMI field reads a matching RAM, and the 12000XP manual doesn't mention them |
| HR 168 | **very high:** HMI in whole A + 12000XP manual p.55 (Fig 14.22), p.68 (§16.3) + Modbus PDF p.25. **Default 30 A: high** (getter boot + manual p.55). **Range: high** (HMI + manual p.55 at 250 A; see [Conflicts](#conflicts-hr-166-169)) |
| HR 169 | **very high:** HMI in 0.1 V + 12000XP manual p.58 (Fig 14.26), p.70 (§16.4) + Modbus PDF p.25. The boot value 420 is the manual's 42.0 V default. **Range: medium**, HMI only: the manual gives none (searched p.58 and §16.4 p.70), and the Modbus PDF's 56.0 V top is a range difference, not a conflict |

### HR 104 — DischgChgSWCMD (discharge↔charge command)

- **Served from:** nothing. The holding getter `sub_0801d48c` reads no RAM for it (`reads=[]`) and returns a constant 0,
  so the command has no observable state and no consumer is visible.
- **Writes:** refused. Every value tried (21 from 0 to 0xffff, emulated `sub_0801f438`) gets exception 2 and changes no RAM.
- **Shown as:** nothing. No HMI field; the 12000XP manual (§14, §16) doesn't mention it.
- **In our firmware:** it also reads 0, so it is in the T23 **match** bucket
  ([`regsweep-scoreboard.md`](../regsweep-scoreboard.md) / [`regsweep_expected.py`](../../../../tests/regsweep_expected.py)), not a
  "no-default" persisted setting. It isn't in our persistence map
  ([`settings_map.h`](../../../../include/inv/settings_map.h)). How such a command would override the schedule gates belongs to
  the T15 charge/discharge gate work and is a hand-off.

#### Why these ratings (HR 104)

| field | basis |
|---|---|
| HR 104 | **n/a (not served):** constant 0, writes refused. The name and the values are in the Modbus PDF only |

### HR 114-119 — ClearFunction + derate / offset settings

- **HR 119, served from:** `0x2000c88b` u16 raw (settings `+0x2f`, [`settings_map.h`](../../../../include/inv/settings_map.h)).
- **HR 119, shown as:** `CT Power Offset:`, Settings › Other row 1, signed W (`-45W`).
- **HR 114-118:** constant 0. The getter reads no RAM for them, so there is no backing field.

#### Writes and side-effects (HR 114-119)

- **HR 119 over Modbus** (`sub_0801f596` @0x08020e5e): −199..+199 W accepted, stored and persisted.
- **HR 119 on the HMI** (editor `sub_08008182`): −200..+200 W in 5 W steps.
- **HR 114-118:** whether a write is accepted isn't pinned.

#### Why these ratings (HR 114-119)

| field | basis |
|---|---|
| HR 114-116, HR 118 | **n/a (not served):** constant 0. The HMI has no field for them, and the 12000XP manual doesn't mention them |
| HR 119 | **very high:** HMI, seeded and rendered as signed 1 W + 12000XP manual p.59 (Fig 14.27, `0W`) + Modbus PDF. **Range medium:** HMI editor only; the manual gives none, and the Modbus PDF's ±1000 W doesn't match this firmware. **Default high:** 0 W in the manual and on an unseeded HMI render, but see [Conflicts](#conflicts-hr-114-119) |

### HR 202 — forced discharge stop voltage

The Modbus ranges were measured in emulation (`tools/hr_write_order.py --model 12k`), and the defaults are the 07 boot values.

#### Why these ratings (HR 202)

| field | basis |
|---|---|
| HR 202, 203, 205-212, 218, 219, other 199-200 | **n/a (not served):** constant 0 on ceaa-07xx |

### HR 253-254 — recovery margin

The Modbus ranges were measured in emulation (`tools/hr_write_order.py --model 12k`). They match the HMI editors' bounds, except HR 237. The
defaults are the 07 boot values; HR 246 boots as `0x8D8D` and HR 247 as 141.

#### Where each register lives (HR 253-254)

| reg | served from | shown as (Settings › tab › page) |
|---|---|---|
| HR 253 | `0x2000cdc8` b8-15 (`0x2000cdc9`) | DisCharge p1 `Recovery Threshold SOC:` (SOC mode), 1 % (boot `10%`) |
| HR 254 | `0x2000cdc8` b0-7 | DisCharge p1 `Recovery Threshold Volt:` (Volt mode), 0.1 V (`2.7V` from 27) |

#### What each field does

- **Recovery threshold (HR 253, 254)** is the margin above the discharge cut-off that must be regained before discharge
  resumes, not an absolute level. It is not the Modbus PDF's `BatLowBack*` (HR 163/165, "recovery point"), which read 0 and
  reject writes here ([HR 162-165](#hr-162-165--battery-low-warning-points-batlow--warning-recovery-batlowback)).

#### Why these ratings (HR 253-254)

| field | basis |
|---|---|
| HR 253 | **Name, high:** drawer trace + the unseeded screen shows the boot value `10%` + 12000XP manual §16.4 p.70 (discharge resumes above the cut-off SOC by a margin). **Default, medium:** the manual's +5 % (p.70) isn't the boot 10 %. No figure has a Recovery row (Fig 14.26 p.58, Fig 16.4 p.70) |
| HR 254 | **Name, high:** HMI render + 12000XP manual §16.4 p.70 (margin above the cut-off voltage). **Default, medium:** the manual's +2 V "force charge" (p.58, p.70) isn't the boot 3.0 V |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 104 | DischgChgSWCMD | enum | 1 | 0 | no | low | read-only (0) |
| HR 105 | EOD | % | 1 | 0 | yes | very high | manual 0-90; Modbus 0-90; follows HR 125; Monitor Center 0-90; EG4 Connect 10-90 (10) |
| HR 114 | ClearFunction | — | 1 | 0 | no | high | write-only command |
| HR 115 | OVFDerateStartPoint | Hz | 0.01 | 2 | no | medium | Modbus 5001-6699; follows HR 124; PDF 5000-5200 (5004) |
| HR 116 | PtoUserStartdischg | W | 1 | 0 | yes | very high | manual 50-100; Modbus 1-65535; follows HR 117; EG4 Connect 0-65535 (100) |
| HR 118 | VbatStartDerating | V | 0.1 | 1 | yes | very high | Modbus 400-569; follows HR 99, HR 100; Monitor Center 0-1000 (400) |
| HR 119 | wCT_PowerOffset | W | 1 (signed) | 0 | no | high | Modbus -9999..9999; Monitor Center -1000..1000; EG4 Connect -1000..1000 (-400) |
| HR 162 | BatLowVoltage | — | — | — | no | n/a (not served) | — |
| HR 164 | BatLowSOC | — | — | — | no | n/a (not served) | — |
| HR 168 | ACChgBatCurrent | — | — | — | no | n/a (not served) | — |
| HR 169 | OngridEOD_Voltage | V | 0.1 | 1 | yes | very high | manual 400-560; Modbus 400-560; follows HR 100; Monitor Center 400-560; EG4 Connect 400-560 (400) |
| HR 202 | ForcedDischgStopVolt | V | 0.1 | 1 | yes | high | manual 400-560; Modbus 400-560; Monitor Center 400-560; EG4 Connect 400-560 (400) |
| HR 253 | RecoveryThresholdSOC | — | — | — | no | n/a (not served) | — |
| HR 254 | RecoveryThresholdVolt | — | — | — | no | n/a (not served) | — |
| HR 163 | — | — | — | — | no | n/a (not served) | — |
| HR 165-167 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 105 — EOD (end-of-discharge SOC)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 105 106 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** byte `0x20008995`; VP `5132` high byte. That VP's low byte is the off-grid cut-off, HR 125.
- **Shown as:** `On-grid Cut-off(%)`, u8 3.0, discharge page (p22, p30).
- **Writes:** from HR 125 up to 90. HR 125 is 0 with the defaults.

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 105 | **very high:** LCD `On-grid Cut-off(%)` in whole % + 18kPV manual p.48 + Modbus PDF `EOD`. The manual (Discharge Setting) describes the SOC at which discharge stops while on-grid, and its Discharge-page figure shows the same field. It gives no range, only the advice to use 20 % with EG4 batteries. The portal figure of v2.4.2 (p.52) gives 0-90 % |

### HR 162-165 — battery-low *warning* points (BatLow) + warning recovery (BatLowBack)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 162 166 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** nothing; HR 162-165 read constant 0.
- **Writes:** every write is refused.
- **Shown as:** nothing.

#### Why these ratings (18kPV, HR 162-165)

| field | basis |
|---|---|
| HR 162-165 | **n/a (not served):** reads constant 0. The 18kPV manual's settings chapter (p.47-51) has no battery-warning setting either |

### HR 166-169 — battery-low-to-utility (not served), AC-charge current, on-grid EOD voltage

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 166 170 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **HR 166-168 aren't served:** they read 0 and writes are refused.
- **HR 169, served from:** u16 `0x20008a0c`; VP `5173` (= reg).
- **HR 169, shown as:** `On-grid Cut-off(V)`, s16 2.1, discharge page (p22, p30).
- **HR 169, writes:** raw 400-560 accepted; boot 400 (40.0 V).

#### Why these ratings (18kPV, HR 166-169)

| field | basis |
|---|---|
| HR 166, HR 167, HR 168 | **n/a (not served):** constant 0, writes refused |
| HR 169 | **very high:** LCD `On-grid Cut-off(V)` in 0.1 V + 18kPV manual p.48 + Modbus PDF. The manual has the figure label `On-grid Cut-off(V)` and text on choosing when to stop discharging on-grid by voltage. It gives no range or default |

### HR 104 — DischgChgSWCMD (discharge↔charge command)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 104 105 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** `0x20009b20` (0 at boot).
- **Shown as:** nothing. No `51xx` settings VP reads `0x20009b20`.
- **Writes:** every one is refused with an exception (0-299, 256 and 512 tried), so the command can't be sent over the
  dongle on this image.

#### Why these ratings (18kPV, HR 104)

| field | basis |
|---|---|
| HR 104 | **low:** served, but no write can take effect, and only the Modbus PDF names it. The 18kPV manual has no charge/discharge switch command; its `Forced discharge` and `AC Charge` settings (p.47-48) are other registers |

### HR 114-119 — ClearFunction + derate / offset settings

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 114 120 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 114 | `0x20009af6` | — | nothing |
| HR 115 | u16 `0x2000894c` | — | nothing |
| HR 116 | u16 `0x200089f8` | `513F` | discharge page (p22, p30) `Discharge start power(W)`, 5.0 |
| HR 118 | u16 `0x200089fc` | `513E` | Charge › Lead-acid block (p26, p33) `Start derate Volt(V)`, 2.1 |
| HR 119 | s16 `0x20008a3a` | — | nothing |

**Writes** (with the defaults loaded):

- **HR 114** accepts only 1, and nothing is stored: a one-shot command.
- **HR 115** accepts 5001-5199 (50.01-51.99 Hz): the top is one step below HR 124, so it reaches 66.99 Hz once that is raised. The Modbus PDF
  gives 5000-5200.
- **HR 116** must be above HR 117, compared as signed numbers. HR 117 is −50 by default, so 0 is accepted; after HR 117 = 40 the lowest is 41
  (`tools/hr_write_order.py --model 18k seq 116=100,117=40 116 0 130`). The 18kPV manual and the Modbus PDF give a minimum of 50 W, and manual
  v2.4.2 (p.52) a range of 50-100.
- **HR 118** accepts 400-529 (40.0-52.9 V): the top is 2.1 V below HR 99, so it reaches 56.9 V with HR 99 at 59.0 V. The Modbus PDF wants it above `CutVoltForDischg` + 2 V.
- **HR 119** accepts any word.

#### Why these ratings (18kPV, HR 114-119)

| field | basis |
|---|---|
| HR 119 | **high** (Monitor Center 18kPV Working Mode page `CT Power Offset(W)`, -1000 to 1000 W, the Modbus PDF's range too; firmware + Modbus PDF). No LCD field |
| HR 114 | **high** (Monitor Center 18kPV *Remote Set* page: a `Clear Function` button that always sends 1; firmware + Modbus PDF) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). What it clears is the Modbus PDF's alone. No LCD field |
| HR 115 | **medium:** firmware + Modbus PDF. No LCD field: no `51xx` settings VP reads its RAM (`tools/dwin_vp_trace.py --settings`). The 18kPV manual is silent (searched: clear, parallel fault, derate, over-frequency, frequency-watt settings, CT offset/compensation) |
| HR 116 | **very high:** LCD, 1 W + 18kPV manual p.48 (Discharge Setting: the battery starts discharging once grid import exceeds it, minimum 50) + Modbus PDF `PtoUserStartdischg` ("50 W-") |
| HR 118 | **very high:** LCD, 0.1 V + 18kPV manual p.48 (Charge page figure, `Lead-acid` block, as on LCD p26) + Modbus PDF. The manual's text only says to follow the battery maker's recommendation |

### HR 202 — forced discharge stop voltage

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 199 256 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 202 | u16 `0x20008a10` | `5174` | Discharge › Forced discharge (p22, p30) `Stop discharge Volt(V)`, s16 |

**What it does** (✅ `sub_0800f444`, `tools/settings18k.py arm`): while HR 179 bit 10 is set, forced discharge stops at or below HR 202 and can start again
2.0 V above it. At 48.0 V it stopped at 48.0 and came back at 50.0. In a running unit it also waits 300 s after such a stop, by voltage or by SOC ([Q145](../../../31-factory-quirks.md)). With that bit clear HR 202 does nothing, and HR 83 decides by SOC, with 5 points between
stop and start.

#### Why these ratings (18kPV, HR 202)

The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with
the same label counts as manual agreement even when the text skips it.

| field | basis |
|---|---|
| HR 202 | **high:** LCD + 18kPV manual p.48 figure and p.58 (forced discharge, `Stop Discharge Volt`) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 104 | DischgChgSWCMD | — | — | — | no | n/a (not served) | — |
| HR 105 | EOD | % | 1 | 0 | yes | very high | manual 0-90; Modbus 10-100; follows HR 125; EG4 Connect 10-90 (15) |
| HR 114 | ClearFunction | — | — | — | no | n/a (not served) | — |
| HR 115 | OVFDerateStartPoint | — | — | — | no | n/a (not served) | — |
| HR 116 | PtoUserStartdischg | — | — | — | no | n/a (not served) | — |
| HR 118 | VbatStartDerating | — | — | — | no | n/a (not served) | — |
| HR 119 | wCT_PowerOffset | W | 1 (signed) | 0 | yes | very high | Modbus -199..199 (20) |
| HR 162 | BatLowVoltage | V | 0.1 | 1 | yes | very high | manual 400-560; Modbus 400-560; follows HR 100; EG4 Connect 400-500 (440) |
| HR 164 | BatLowSOC | % | 1 | 0 | yes | very high | manual 0-90; Modbus 0-100; follows HR 125; EG4 Connect 0-90 (20) |
| HR 168 | ACChgBatCurrent | A | 1 | 0 | yes | very high | manual 0-125; Modbus 0-110; Monitor Center 0-125; EG4 Connect 0-140 (30) |
| HR 169 | OngridEOD_Voltage | V | 0.1 | 1 | yes | very high | manual 400-580; Modbus 400-580; follows HR 100; EG4 Connect 400-560 (420) |
| HR 202 | ForcedDischgStopVolt | — | — | — | no | n/a (not served) | — |
| HR 253 | RecoveryThresholdSOC | % | 1 | 0 | no | high | Modbus 2-100 (10) |
| HR 254 | RecoveryThresholdVolt | V | 0.1 | 1 | no | high | Modbus 10-250 (30) |
| HR 163 | — | — | — | — | no | n/a (not served) | — |
| HR 165-167 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 105 — EOD (end-of-discharge SOC)

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

- **Served from:** byte `0x2000644a`, raw.
- **Shown as:** setting 12 `Eod`, in area 3 (battery). Seeding the byte with 1/2/37/86 shows 1/2/37/86 % (`tools/seg6k.py`; areas
  are the manual's p.37 LCD areas).
- **Writes** (`tools/write6k.py`): accepted from the higher of 10 % and HR 125 up to 100 %. The manual's top is 90 %.

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 105 | **very high:** LCD trace (setting 12) + 6000XP manual p.43 setting 12 `Eod` (end-of-discharge SOC up to 90 %, default 15 %, the emulated default too) + Modbus PDF |

### HR 162-165 — battery-low *warning* points (BatLow) + warning recovery (BatLowBack)

#### Where each register lives (6000XP)

| reg | served from | shown as (`tools/seg6k.py`) |
|---|---|---|
| HR 162 | u16 `0x2000642a` raw | setting 34, area 3 (battery), while discharge control is by voltage (HR 120 bit 4 clear): seeding 456/271 shows 45.6/27.1 (register × 0.1 V) |
| HR 164 | byte `0x20006432` raw | setting 34 `batLow`, area 3 (battery), while discharge control is by SOC: seeding 37/86 shows 37/86 % |
| HR 163, 165 | constant, no RAM read | nothing |

- **Writes** (`tools/write6k.py`): HR 162 takes HR 100 up to 56.0 V, with HR 100's own floor at 40.0 V. HR 164 takes HR 125 up to 100 %.
- Areas are the 6000XP manual's p.37 LCD areas. Setting 34 isn't in that manual's (v1.7.3) list.

#### Why these ratings (6000XP, HR 162-165)

| field | basis |
|---|---|
| HR 162 | **very high:** LCD trace + 6000XP manual p.1 (spec table: lead-acid low-DC warning voltage 44.0 V, configurable, equal to the emulated default 440) + Modbus PDF. The Lux SNA-US 6000 manual p.23 web `Battery Warning Voltage(V)` [40,56] agrees with the write window |
| HR 164 | **very high:** LCD trace + 6000XP manual p.2 (spec table: low-DC warning SOC 20 %, configurable, equal to the emulated default 20) + Modbus PDF. The Lux SNA-US 6000 manual p.23 web `Battery Warning SOC(%)` stops at 90, below the 100 % that writes accept |
| HR 163, 165 | **n/a (not served):** constant 0 on ccaa-xx12xx |

### HR 166-169 — battery-low-to-utility (not served), AC-charge current, on-grid EOD voltage

#### Where each register lives (6000XP, HR 166-169)

| reg | served from | 6000XP manual |
|---|---|---|
| HR 166, 167 | not served (constant 0, no RAM read) | silent |
| HR 168 | u16 `0x2000643c` ÷ 10 | p.41 setting 6 `Ic`: AC charge current 0-125 A, default 30 A (the emulated default too) |
| HR 169 | u16 `0x20006453` raw | p.43 setting 12 `Eod`: end-of-discharge voltage up to 58 V, default 42 V (the emulated default too) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 168 | ACChgBatCurrent | setting 06, second view `Iac nnA` (digits `1ac`): seeding u16 `0x2000643c` with 456/5678/271 shows 45/567/27 A (= register × 1) |
| HR 169 | OngridEOD_Voltage | setting 12 with discharge control by voltage (HR 120 bit 4 clear), area 3 (battery): seeding u16 `0x20006453` with 456/271 shows 45.6/27.1 (register × 0.1 V) |

**Writes** (`tools/write6k.py`):

- **HR 168** accepts 0-110 A ([the manuals differ](#conflicts-hr-166-169)).
- **HR 169** accepts HR 100 up to 58.0 V, the manual's top.

#### Why these ratings (6000XP, HR 166-169)

| field | basis |
|---|---|
| HR 166, HR 167 | **n/a (not served):** constant 0 on ccaa-xx12xx |
| HR 168 | **very high:** LCD trace (setting 06) + 6000XP manual p.41 + Modbus PDF |
| HR 169 | **very high:** LCD trace (setting 12) + 6000XP manual p.43 + Modbus PDF |

### HR 104 — DischgChgSWCMD (discharge↔charge command)

HR 104 reads a constant 0 (no RAM read) and isn't on the segment LCD (`tools/seg6k.py`).

#### Why these ratings (6000XP, HR 104)

| field | basis |
|---|---|
| HR 104 | **n/a (not served):** constant 0 on ccaa-xx12xx |

### HR 114-119 — ClearFunction + derate / offset settings

- **HR 119, served from:** u16 `0x200063db` raw.
- **HR 119, shown as:** setting 23 `CT SET`, third view `CT nnn`, signed W. Setting 23 isn't in the 6000XP manual v1.7.3's
  list.
- **HR 119, writes** (`tools/write6k.py`): −199..+199 signed; anything else gets exception 3.
- **HR 114-118:** constant 0, no RAM read.

#### Why these ratings (6000XP, HR 114-119)

| field | basis |
|---|---|
| HR 114-116, HR 118 | **n/a (not served):** constant 0 |
| HR 119 | **very high** (name and unit): LCD trace + Lux SNA-US 6000 manual p.33 (setting 23 `CT Offset` › `Internal CT Offset`, −200~200 W, default 20 W) + Modbus PDF agree on the name and on signed 1 W. The emulated default and the [factory restore](../provenance.md#6000xp-factory-restore-defaults) value are also 20. **Range medium:** the Lux manual's ±200 W and the firmware's ±199 W differ by one step at each edge. The Modbus PDF's ±1000 W doesn't apply, and the LCD edit range is untraced |

**LCD trace** (`tools/seg6k.py`): seeding u16 `0x200063db` with 200 / −100 (65436) shows `200` / `-100`. 1000 overflows the
3-digit field (`A00`).

### HR 202 — forced discharge stop voltage

#### Why these ratings (6000XP, HR 202)

| field | basis |
|---|---|
| HR 202, 203, 205-212, 218, 219, other 199-200 | **n/a (not served):** constant 0 on ccaa-xx12xx |

### HR 253-254 — recovery margin

#### Where each register lives (6000XP, HR 253-254)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 253 | u32 `0x20006918` bits 8-15 | p.2 spec table: low-DC cut-off return SOC = cut-off SOC + 10 % |
| HR 254 | byte `0x20006918` raw | p.2 spec table: lead-acid low-DC cut-off return voltage = cut-off + 3 V |

**Writes** (`tools/write6k.py`; the accepted ranges are in the table, and HR 229, 237 and 254 were seen to answer anything else with
exception 3, illegal value):

#### Why these ratings (6000XP, HR 253-254)

| field | basis |
|---|---|
| HR 253, 254 | **high:** the 6000XP manual gives the margin twice: v1.6.3 p.26, p.31 (On Grid EOD, in its Monitor Center chapter; also v1.3-v1.6.0) resumes discharge above EOD SOC + 10 % or EOD voltage + 3 V, and v1.7.3 p.2 (table above) the same. Both equal the emulated defaults, 10 % and 3.0 V. It gives the margin, not a setting for it |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 104 | DischgChgSWCMD | — | — | — | no | low | read-only (0) |
| HR 105 | EOD | % | 1 | 0 | no | high | Modbus 0-100; follows HR 125; EG4 Connect 10-90 (10) |
| HR 114 | ClearFunction | — | 1 | 0 | no | medium | write-only command (0) |
| HR 115 | OVFDerateStartPoint | Hz | 0.01 | 2 | no | medium | Modbus 5001-6699; follows HR 124 (5004) |
| HR 116 | PtoUserStartdischg | W | 1 | 0 | no | high | Modbus 1-65535; follows HR 117; EG4 Connect 0-65535 (100) |
| HR 118 | VbatStartDerating | V | 0.1 | 1 | no | medium | Modbus 750-1159; follows HR 99, HR 100 (750) |
| HR 119 | wCT_PowerOffset | W | 1 (signed) | 0 | no | high | Modbus -9999..9999; EG4 Connect -1000..1000 (0) |
| HR 162 | BatLowVoltage | — | — | — | no | n/a (not served) | — |
| HR 164 | BatLowSOC | — | — | — | no | n/a (not served) | — |
| HR 168 | ACChgBatCurrent | — | — | — | no | n/a (not served) | — |
| HR 169 | OngridEOD_Voltage | V | 0.1 | 1 | no | high | Modbus 750-1180; follows HR 100; Monitor Center 750-1180 (750) |
| HR 202 | ForcedDischgStopVolt | V | 0.1 | 1 | no | high | Modbus 750-1180; Monitor Center 750-1150 (750) |
| HR 253 | RecoveryThresholdSOC | % | 1 | 0 | no | n/a (unused) | Modbus 5-80 (5) |
| HR 254 | RecoveryThresholdVolt | — | — | — | no | n/a (unused) | Modbus 20-100 (20) |
| HR 163 | — | — | — | — | no | n/a (not served) | — |
| HR 165-167 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 105 — EOD (end-of-discharge SOC)

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 105 | `0x2000d619` u8 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 105 | **high:** EG4 Connect (XR 60) has "On-Grid Cut-Off" here. Also percentage limits, and HR 125 may not exceed it |

### HR 162-165 — battery-low *warning* points (BatLow) + warning recovery (BatLowBack)

#### Where each register lives (XR 60, HR 162-165)

| reg | served from |
|---|---|
| HR 162 | constant 0 |
| HR 163 | constant 0 |
| HR 164 | constant 0 |
| HR 165 | constant 0 |

#### Why these ratings (XR 60, HR 162-165)

| field | basis |
|---|---|
| HR 162 to HR 165 | **n/a (not served):** the register answers a constant and reads no RAM |

### HR 166-169 — battery-low-to-utility (not served), AC-charge current, on-grid EOD voltage

#### Where each register lives (XR 60, HR 166-169)

| reg | served from |
|---|---|
| HR 166 | constant 0 |
| HR 167 | constant 0 |
| HR 168 | constant 0 |
| HR 169 | `0x2000d690` u16 |

#### Why these ratings (XR 60, HR 166-169)

| field | basis |
|---|---|
| HR 166, HR 167, HR 168 | **n/a (not served):** the register answers a constant and reads no RAM |
| HR 169 | **high:** the Monitor Center writes it as `HOLD_ON_GRID_EOD_VOLTAGE`, and its scripts give the XR 60 a range of its own, 75-118 V ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also limits 75.0-118.0 V fit the roughly 100 V battery |

### HR 104 — DischgChgSWCMD (discharge↔charge command)

#### Where each register lives (XR 60, HR 104)

| reg | served from |
|---|---|
| HR 104 | `0x2000eb8e` u8 |

#### Why these ratings (XR 60, HR 104)

| field | basis |
|---|---|
| HR 104 | **low:** served, but every write is refused |

### HR 114-119 — ClearFunction + derate / offset settings

#### Where each register lives (XR 60, HR 114-119)

| reg | served from |
|---|---|
| HR 114 | `0x2000eb61` u8 |
| HR 115 | `0x2000d5d0` u16 |
| HR 116 | `0x2000d67c` u16 |
| HR 118 | `0x2000d680` u16 |
| HR 119 | `0x2000d6be` u16 |

#### Why these ratings (XR 60, HR 114-119)

| field | basis |
|---|---|
| HR 114 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): writing 1 clears bits 8-11, 15, 28 and 29 of the DSP's fault word and bits 12-14 of its warning word (`FUN_00097f1d`), which are exactly the parallel-system [faults and warnings](faults.md) |
| HR 115 | **medium:** the write limits (50.01-51.99) are an over-frequency range in 0.01 Hz |
| HR 116 | **high:** EG4 Connect (XR 60) has "Start Discharge Import" here. Also black-box on the ARM and DSP together (`tools/xr60_behave.py active`): discharge starts once the grid import is above this value less 50 W |
| HR 118 | **medium:** limits 75.0-102.9 V fit the roughly 100 V battery |
| HR 119 | **high:** EG4 Connect (XR 60) has "CT Power Offset" here. Also signed ±9999, and the manual names a CT power offset in W |

### HR 202 — forced discharge stop voltage

#### Where each register lives (XR 60, HR 202)

| reg | served from |
|---|---|
| HR 202 | `0x2000d694` u16 |

#### Why these ratings (XR 60, HR 202)

| field | basis |
|---|---|
| HR 202 | **high:** the Monitor Center writes it as `_12K_HOLD_STOP_DISCHG_VOLT`, and its scripts give the XR 60 a range of its own, 75-115 V ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also the firmware does read it in the forced-discharge routine, which gives the 0.1 V scale |

### HR 253-254 — recovery margin

#### Where each register lives (XR 60, HR 253-254)

| reg | served from |
|---|---|
| HR 253 | `0x2000d6ec` u8 |
| HR 254 | `0x2000d6ea` u16 |

#### Why these ratings (XR 60, HR 253-254)

| field | basis |
|---|---|
| HR 253, HR 254 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): only the settings code reads them, and they are in no DSP frame. The names come from our work on other models ([docs/76](../../../76-raising-confidence.md)) |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 104 | DischgChgSWCMD | — | — | — | no | n/a (inherited) | Modbus 0-0 (0) |
| HR 105 | EOD | — | — | — | no | n/a (inherited) | Modbus 0-90 (10) |
| HR 114 | ClearFunction | — | — | — | no | n/a (inherited) | Modbus 0-0 (0) |
| HR 115 | OVFDerateStartPoint | — | — | — | no | n/a (inherited) | Modbus 5001-6303 (6004) |
| HR 116 | PtoUserStartdischg | — | — | — | no | n/a (inherited) | Modbus 0-65535 (100) |
| HR 118 | VbatStartDerating | — | — | — | no | n/a (inherited) | Modbus 400-529 (400) |
| HR 119 | wCT_PowerOffset | — | — | — | no | n/a (inherited) | Modbus -9999..9999 (0) |
| HR 162 | BatLowVoltage | — | — | — | no | n/a (not served) | — |
| HR 164 | BatLowSOC | — | — | — | no | n/a (not served) | — |
| HR 168 | ACChgBatCurrent | — | — | — | no | n/a (not served) | — |
| HR 169 | OngridEOD_Voltage | — | — | — | no | n/a (inherited) | Modbus 400-560 (400) |
| HR 202 | ForcedDischgStopVolt | — | — | — | no | n/a (inherited) | Modbus 400-560 (400) |
| HR 163 | — | — | — | — | no | n/a (not served) | — |
| HR 165-167 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 105 — EOD (end-of-discharge SOC)

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

### HR 166-169 — battery-low-to-utility (not served), AC-charge current, on-grid EOD voltage

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS, HR 166-169)

| field | basis |
|---|---|
| the served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |
| the rest | **n/a (not served):** the settings serializer never fills this number in |

### HR 104 — DischgChgSWCMD (discharge↔charge command)

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS, HR 104)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

### HR 114-119 — ClearFunction + derate / offset settings

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS, HR 114-119)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

### HR 202 — forced discharge stop voltage

#### Why these ratings (GridBOSS, HR 202)

| field | basis |
|---|---|
| HR 203, HR 205 | **low:** the effect was run in emulation, but the names come from the 18kPV screen. The Modbus PDF and the GridBOSS manual don't have them, and the site's GridBOSS page doesn't offer them |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### HR 105 — EOD (end-of-discharge SOC)

#### Labels by source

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

#### Trace evidence (12000XP)

- **Modbus end:** HR getter `sub_0801d48c` reads `0x2000c8fa` (settings `+0x9e`, u8), raw (probe `0x34 → 0x34`).
- **HMI end:** editor `sub_08009e9c` points the u8 edit cursor (`0x2000d8b4`) at settings `+0x9e`, menu object `0x20000ed4` = label `On Grid EOD SOC :` (label table built in `sub_08005830`).
- **Render check:** seeded `0x2000c8fa = 37` (with 0x2000c8e2=23, 0x2000c8e4=12) → `On Grid EOD SOC : 37%` on Settings › DisCharge p1.
- **HMI bounds:** `sub_08009e9c` uses min = HR 125 if ≥ 11 else 10, max 100, step 1.
- **Write validator** (`sub_0801f596` @0x08020ba6): the same rule as the HMI. It rejects a value < HR 125, < 10 or > 100. The "one-sided bound" seen black-box (docs/31 Q6) is this dynamic floor plus a ceiling of **100**, not 90.

#### Names and terminology

- The Modbus PDF's `EOD` / "cut SOC for discharge", the HMI's and 12000XP manual's **On Grid EOD SOC** and the 18kPV's **On-grid Cut-off(%)** are the same setting.
- **`On Grid EOD Volt` is not this register.** It is **HR 169** (`OngridEOD_Voltage`, settings `+0xa7`): seeded `0x2000c903 = 489` → `On Grid EOD Volt: 48.9V` in Use Volt mode. `Discharge Cut-off Volt` is HR 100 (`+0x82`, seeded 431 → `43.1V`).
- The 12000XP manual's Fig 14.26 (p.58) shows an older layout (no Recovery Threshold row, different example values) than the 07 image renders.

### HR 162-165 — battery-low *warning* points (BatLow) + warning recovery (BatLowBack)

#### Labels by source (HR 162-165)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 162 BatLowVoltage | Modbus PDF p.24 | `BatLowVoltage` | battery under-voltage alarm point, used when discharge control is by voltage or both; 0.1 V, 40.0-50.0 V |
|  | 12000XP HMI | `Battery Warning Volt:` Settings › DisCharge p1/3 row 3 (Use Vol) | editable, 0.1 V |
|  | 12000XP manual p.58 (Fig 14.26) | `Battery Warning Volt` | LCD shows a low-battery warning at this voltage; 44.0 V in the figure |
|  | 6000XP LCD | setting 34 (area 3, voltage control) | editable, 0.1 V |
|  | 6000XP manual p.1 (spec table) | `LOW DC WARNING VOLTAGE (LEAD-ACID)` | lead-acid low-DC warning voltage, configurable |
|  | Lux SNA-US 6000 manual p.23 | `Battery Warning Voltage(V)` | web setting, range 40-56 V |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.1.7 p.23, v1.6.3 p.30 | `Battery Warning Voltage(V)` | the inverter raises a low-battery warning when the voltage falls to this value; 40-56 V (12000XP), 40-50 V (6000XP v1.1.7) |
| HR 163 BatLowBackVoltage | Modbus PDF p.24 | `BatLowBackVoltage` | recovery point for the under-voltage alarm; 0.1 V, 42.0-52.0 V |
| HR 164 BatLowSOC | Modbus PDF p.24 | `BatLowSOC` | battery under-voltage alarm point, used when discharge control is by SOC or both; %, 0-90 |
|  | 12000XP HMI | `Battery Warning SOC :` Settings › DisCharge p1/3 row 3 (Use SOC) | editable, integer % |
|  | 6000XP LCD | setting 34 `batLow` (area 3, SOC control) | editable, integer % |
|  | 6000XP manual p.2 (spec table) | `LOW DC WARNING SOC` | low-DC warning SOC, 20 %, configurable |
|  | Lux SNA-US 6000 manual p.23 | `Battery Warning SOC(%)` | web setting, range 0-90 % |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.1.7 p.23, v1.6.3 p.30 | `Battery Warning SOC(%)` | the inverter raises a low-battery warning when SOC falls to this value; 0-90 % |
| HR 165 BatLowBackSOC | Modbus PDF p.24 | `BatLowBackSOC` | recovery point for the SOC alarm; %, 20-100 |

| field | our description vs the Monitor Center |
|---|---|
| HR 162 BatLowVoltage | adds: the dynamic lower bound (HR 100) and that the 18kPV doesn't serve it; the warning action itself is not traced |
| HR 164 BatLowSOC | adds: the dynamic lower bound (HR 125) and the 100 % top the firmware accepts; the warning action itself is not traced |

The Monitor Center is silent on HR 163 and HR 165.

#### The dongle rejects the two *recovery* registers (T17)

On the canonical 07 image (`ceaa-07xx_vE_260214`), a `0x06` write to **HR 163** or
**HR 165** is answered with **exception 2 (ILLEGAL_ADDRESS) for every value** — tested
across the whole spec range and across all four DischgCtrlType modes (0/1/2/3), none
of which opens them. Their reads also return a constant 0 (`reads=[]`). So on this
firmware the BatLowBack pair is simply **not implemented**; the HMI's recovery
thresholds live elsewhere ([HR 253/254](#recovery-thresholds-hr-253254)). (Raw reply: `… func|0x80 … reg 0x00a3/0x00a5 02`.)

#### Factory bounds are cross-field, not fixed

The black-box sweep (fresh boot per value, T17) found **HR 162** accepting `[420, 560]`
and **HR 164** `[15, 100]`. The write handler shows why: the lower bounds are the
*current values of the cut-off siblings* — HR 162 must be `≥ HR 100` (default 420) and
`≥ 400`, `≤ 560`; HR 164 must be `≥ HR 125` (default 15) and `≤ 100`. The HMI editors
apply the same rule (min `max(40.0 V, HR 100)`, max 56.0 V; min `HR 125`, max 100 %).
So the T17 bounds are the defaults-state instance of a dynamic rule: with a different
HR 100 / HR 125 the accepted window moves. (Out-of-range → exception 3.)

**Not yet pinned:** whether HR 162/164 persist to the config flash (and at
what slot offset), and the ARM warning/alarm path that consumes them (it runs in the
RTOS main loop, not reachable by injecting a dongle write — the same limit the
relay/gate RE hit, [`docs/19`](../../../19-gpio-test-harness.md)). The discharge
voltage/SOC hysteresis *mechanism* is reimplemented generically in
[`src/sched/dischg_gate.c`](../../../../src/sched/dischg_gate.c) (T15,
[`docs/41`](../../../41-charge-discharge-schedule-gates.md)); its cut-off thresholds should
come from HR 100/125/105/169 and its resume deltas from HR 253/254, not from these
registers.

#### Recovery thresholds (HR 253/254)

The 07-series changelog item **#6/#7 "Configurable Discharge Resume SOC (+5 % / +2 V)"** ([`docs/11`](../../../11-12000xp-revisions.md),
T17) is **not** HR 163/165. The HMI's `Recovery Threshold SOC` / `Recovery Threshold Volt` rows edit bytes `0x2000cdc9` / `0x2000cdc8` of a
different config struct (base `0x2000cd5c`), served by **HR 253 / HR 254**.

- **12000XP manual §16.4** describes resuming after an off-grid cut-off as "force-charge, restore after +5 %" (SOC) and "+2 V" (volt).
  On the 07 image those deltas are these two rows, default 10 % / 3.0 V by getter boot.
- **Editors:** `sub_0800a370` (`Recovery Threshold SOC`, byte 1 of word `0x2000cdc8`, range 2-100) and
  `sub_0800a3c4` (`Recovery Threshold Volt`, byte 0, raw 10-250 at 0.1 V). Seeded `0x2000cdc9 = 7` → `7%`; `0x2000cdc8 = 27` → `2.7V`. Unseeded default `10%`.
- **Getter** (`reg_ram_trace`): HR 253 reads `0x2000cdc8` (probe → byte 1, boot 10), HR 254 reads `0x2000cdc8/1` (boot 30 = 3.0 V).

#### Trace evidence (12000XP, HR 162-165)

- **Modbus end:** HR getter `sub_0801d48c`: HR 162 reads `0x2000c8da` (`+0x7e`, u16, raw); HR 164 reads `0x2000c8e2` (`+0x86`, u8, raw); HR 163 / 165 read no RAM.
- **Write end:** pinned black-box by writing over the dongle and reading the struct at `0x2000c85c` back (T17), and statically:
  `sub_0801f596` @0x080213d2 (HR 162: `≥ +0x82`, `≥ 400`, `≤ 560`) and @0x0802141c (HR 164: `≥ +0x88`, `≤ 100`).
- **HMI end:** editors `sub_08009edc` (u16 cursor `0x2000d8b8` → `0x2000c8da`, menu object `0x20000ef0` = `Battery Warning Volt:`) and `sub_08009f1c` (u8 cursor `0x2000d8b4` → `0x2000c8e2`, object `0x20000f0c` = `Battery Warning SOC :`); labels assigned in `sub_08005830`.
- **Render checks:** Use SOC (HR 120 low byte `0x90`): seeded `0x2000c8e2 = 23` → `Battery Warning SOC : 23%`. Use Volt (seeded `0x2000c88f = 0x80`): `0x2000c8da = 457` → `Battery Warning Volt: 45.7V`.
- **"Both" isn't rendered:** with DischgCtrlType = 2 the harness showed no usable DisCharge page (header DisCharge, body of the Other
  tab), so what the HMI shows for value 2 is unproven.

#### Conflicts

- **12000XP, top of the HR 164 range:** the HMI editor `sub_08009f1c` and the Modbus write check accept up to 100 %; the 12000XP manual
  (p.70) and the Modbus PDF stop at 90 %.

### HR 166-169 — battery-low-to-utility (not served), AC-charge current, on-grid EOD voltage

#### Labels by source (HR 166-169)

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

| field | our description vs the Monitor Center |
|---|---|
| HR 168 ACChgBatCurrent | adds: the per-model limits (the Monitor Center chapters' 0-100 A is narrower than both firmwares) and that the 18kPV doesn't serve it |
| HR 169 OngridEOD_Voltage | adds: the per-model range and default, the HR 100 floor and the HR 105 SOC twin |

The Monitor Center is silent on: HR 166 BatLowtoUtilityVoltage, HR 167 BatLowtoUtilitySOC.

#### Trace evidence (12000XP, HR 166-169)

- **Modbus end:** HR getter `sub_0801d48c`: cases 166/167 read no RAM (constant 0). Case 168 reads u16 `0x2000c8ec` and divides by 10 (bit-walk: bit 4 → 1, bit 15 → `0x0ccc`). Case 169 reads u16 `0x2000c903`, raw (bit-walk 1:1).
- **HMI end:** Settings field table (`0x200008d0`, 0x1c-byte entries; label `+8`, drawer `+0xc`): entry 73 `AC Charge Battery Current:` → drawer `sub_08009ccc` reads `0x2000c8ec` and passes divisor 10, min 0 and max `0x2000d0fa` (set by `sub_08012944`) to the shared editor; entry 54 `On Grid EOD Volt:` → drawer `sub_08009e50` reads `0x2000c903`, min `max(0x2000c8de, 400)`, max 580.
- **Render check:** seeded `0x2000c8ec = 370` → Settings › Charge p2 shows `AC Charge Battery Current: 37A` (the HMI shows RAM ÷ 10 = the HR 168 value). HR 169: seeded `0x2000c903 = 467` with Discharge Control = Use Volt (`0x2000c88f = 0x80`) → Settings › DisCharge p1 shows `On Grid EOD Volt: 46.7V`.
- **HR 168 max:** read `0x2000d0fa` = 2500 after the HMI harness boot (the same runtime-limit block holds `0x2000d0f0` = 240 for HR 176 and `0x2000d0f2` = 15000 for HR 177). The limit is model-derived; not driven to the clamp in the editor.

#### Names and terminology (HR 166-169)

- **HR 168:** the Modbus PDF's `ACCharge Bat Current`, the 12000XP HMI's `AC Charge Battery Current` and the 12000XP manual's "AC Chg Battery Current" (p.55) are the same setting.
- **HR 169:** the Modbus PDF's `OngridEOD_Voltage`, "active when TakeLoadTogether", the 12000XP manual's "inverter changes to on-grid mode at this voltage" and the 18kPV's `On-grid Cut-off(V)` are the same threshold. Neither HMI has a TakeLoadTogether label. ✅ The limit works with that bit (HR 110 b10) on or off (12000XP DSP `0x09`, 6000XP `0x12`, emulated): off, the inverter runs the loads from the battery until the limit and then hands them to the grid; on, it stays on the grid and only stops discharging there.
- **HR 166/167:** the Modbus PDF's "battery low → switch to utility" thresholds.

#### Conflicts (HR 166-169)

- **HR 168 range, 12000XP:** the manual says 0-250 A on p.55 and 0-100 A on p.68, so it disagrees with itself. The HMI's runtime limit, 250 A after the harness boot, matches p.55. The Modbus PDF says 0-140 A. A Modbus write takes 0-250 A in emulation.
- **HR 168 range, 6000XP:** writes stop at 110 A, the manual v1.7.3 says 125 A, and the older manual's web setting `AC Charge Battery Current(A)` (v1.6.3 p.29, also v1.1.7-v1.6.0) says 0-100 A.

### HR 104 — DischgChgSWCMD (discharge↔charge command)

#### Labels by source (HR 104)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 104 DischgChgSWCMD | Modbus PDF p.20 | `DischgChgSWCMD` | command, 0-2: 0 nothing, 1 switch discharging to charging, 2 switch charging to discharging |
|  | others | — | silent (no HMI/LCD field on any model; no manual, Lux or Monitor Center entry; the Monitor Center's `Forced Discharge` settings are HR 82-89) |

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: HR 104 DischgChgSWCMD.

#### Trace evidence (12000XP, HR 104)

- **Modbus end:** `tools/reg_ram_trace.py hr` → `HR104 boot=0 reads=[] probe->0x0000`.
  The T23 "match" (ours == factory == 0) is therefore a constant, not the idle state of a live command.
- No RAM backing was found, so no HMI or consumer can be traced from this register on this image.

#### Names and terminology (HR 104)

- The Modbus PDF describes a direction *switch*, not a "forced discharge" or "forced charge" mode.

### HR 114-119 — ClearFunction + derate / offset settings

#### Labels by source (HR 114-119)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 114 ClearFunction | Modbus PDF p.21 | `ClearFunction` | write 1 to clear the parallel-connection fault code |
|  | Monitor Center 18kPV *Remote Set* page (the older one) | `Clear Function` | a button; the value sent is fixed at 1 |
|  | others | — | silent (no screen, no manual entry) |
| HR 115 OVFDerateStartPoint | Modbus PDF p.21 | `OVFDerateStartPoint` | over-frequency derating start point, 0.01 Hz, 5000-5200 |
|  | others | — | silent (no screen, no manual entry) |
| HR 116 PtoUserStartdischg | Modbus PDF p.21 | `PtoUserStartdischg` | grid-to-user power above which the battery is used, 1 W, from 50 W |
|  | 18kPV LCD | `Discharge start power(W)` discharge page (p22, p30) | whole W entry |
|  | 18kPV manual p.48; LCD Menu Map | `Discharge start power(W)` / `Discharge Start Power (W)` | battery starts discharging once grid import passes it; minimum 50 |
|  | Lux LXP-LB-US 12K manual p.36 (18kPV) | `Discharge start power(W)` | minimum 50 |
|  | Monitor Center Overview p.25, p.37; 18kPV manual v2.4.2 p.52 | `Start Discharge P_Import(W)` | battery takes the load once grid import exceeds it; default 100 W, adjustable 50-100 |
| HR 118 VbatStartDerating | Modbus PDF p.21 | `VbatStartDerating` | lead-acid: cut discharge power along a curve below this voltage; above the cut-off + 2 V |
|  | 18kPV LCD | `Start derate Volt(V)` Charge › Lead-acid block (p26, p33) | 0.1 V entry |
|  | 18kPV manual p.48; LCD Menu Map | `Start derate Volt(V)` / `Start Derate Volt(V)` | the lead-acid derating voltage |
| HR 119 wCT_PowerOffset | Modbus PDF p.21 | `wCT_PowerOffset` | signed CT power compensation, 1 W, ±1000 W, import positive |
|  | 12000XP HMI | `CT Power Offset:` Settings › Other row 1 | signed whole W, −200..+200 in 5 W steps |
|  | 12000XP manual p.59 | `CT Power Offset` (Fig 14.27) | configure the CT power offset, 0 W |
|  | 6000XP LCD | setting 23 `CT SET`, view `CT nnn` | signed whole W |
|  | Lux SNA-US 6000 manual p.33 (6000XP) | setting 23 `CT Offset` › `Internal CT Offset` | −200~200 W, default 20 W |

| field | our description vs the Monitor Center |
|---|---|
| HR 115 OVFDerateStartPoint | — (silent; the 18kPV v2.4.2 chapter's `OVF Load Derate Enable` is a separate on/off) |
| HR 116 PtoUserStartdischg | adds: 18kPV only and the write range. Its default 100 W and 50-100 W range are not enforced on the Modbus path; default not traced |

The Monitor Center documents above are silent on: HR 118 VbatStartDerating, HR 119 wCT_PowerOffset. The [Working Mode pages](../../../65-monitor-center-working-mode.md) have HR 119 as `CT Power Offset(W)`.

#### Trace evidence (12000XP, HR 114-119)

- **Modbus end:** HR getter `sub_0801d48c` reads `0x2000c88b` (settings `+0x2f`, u16, raw); write handler stores the signed value there after the ±199 check and marks settings dirty.
- **HMI end:** editor `sub_08008182` loads `ldrsh [+0x2f]`, adds 200 and edits that (step 5, 0..400) with setter `sub_08008166` (`value − 200 → +0x2f`).
- **Render check:** seeded `0x2000c88b = 0xffd3` → Settings › Other `CT Power Offset: -45W`.

#### Conflicts (HR 114-119)

- **HR 119 default on the 12000XP:** the manual (p.59) and an unseeded HMI render give 0 W, but the boot snapshot of
  `reg_ram_trace` read 20. Which boot state is canonical is unresolved.
- **HR 119 range:** the Modbus PDF says ±1000 W. The 12000XP firmware takes ±200 on the HMI and ±199 over Modbus, the 6000XP
  takes ±199, and the 18kPV takes any word.

### HR 202 — forced discharge stop voltage

#### Labels by source (HR 202)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 202 ForcedDischgStopVolt | 18kPV LCD | `Stop discharge Volt(V)` Discharge › Forced discharge (p22, p30) | editable, 0.1 V |
|  | 18kPV manual p.48, p.58 (+ p.48 figure) | `Stop discharge` (p.48); `Stop Discharge Volt(V)` (p.58, Working Mode section) | forced discharge runs until the battery reaches this voltage |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Stop Discharge SOC(%)/Volt(V)` | thresholds that end forced discharge |
|  | Lux LXP-LB-US 12K manual p.36 (18kPV) | `Stop discharge` | forced discharge stops at this SOC or voltage |
|  | Monitor Center Overview p.25, p.35 | `Stop Discharge SOC(%)/Volt(V)`; `Stop Discharge SOC(%)/Volt` | forced discharge stops when the battery falls to the set point |
|  | Monitor Center: 18kPV manual v2.4.2 p.46 | `Stop Discharge SOC(%)/Volt(V)` | same |

| field | our description vs the Monitor Center |
|---|---|
| HR 202 ForcedDischgStopVolt | agrees; adds: 18kPV only, range |

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

### HR 253-254 — recovery margin

#### Labels by source (HR 253-254)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 253 RecoveryThresholdSOC | 12000XP HMI | `Recovery Threshold SOC:` DisCharge p1 (SOC mode) | 1 %, boot `10%` |
|  | 12000XP manual p.58 | — (no field) | resume rule after a cut-off, given as behaviour only |
|  | 6000XP manual v1.7.3 p.2 (spec table) | — (no field) | cut-off return SOC = cut-off SOC + 10 % |
|  | Monitor Center Overview p.37 | `SOC Hysteresis(%)` | a second SOC threshold that widens the band in which charging and discharging trigger |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.6.3 p.26, p.31 | `Discharge Cut-off SOC(%)` (12000XP); `On Grid EOD Voltage(V)/SOC(%)`, `On Grid EOD SOC(%)` (6000XP) | 12000XP: force-charge 3 %, discharge back after 5 %; 6000XP: discharge resumes above EOD SOC + 10 % |
| HR 254 RecoveryThresholdVolt | 12000XP HMI | `Recovery Threshold Volt:` DisCharge p1 (Volt mode) | 0.1 V, boot 3.0 V |
|  | 12000XP manual p.58 | — (no field) | force charge of +2 V after the cut-off voltage |
|  | 6000XP manual v1.7.3 p.2 (spec table) | — (no field) | lead-acid cut-off return voltage = cut-off + 3 V |
|  | Monitor Center Overview p.37 | `Volt Hysteresis(V)` | a second voltage threshold that widens the band in which charging and discharging trigger |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.6.3 p.26, p.31 | `Discharge Cut-off Voltage(V)` (12000XP); `On Grid EOD Voltage(V)/SOC(%)`, `On Grid EOD Voltage(V)` (6000XP) | 12000XP: force charge +2 V, discharge only above 48 V; 6000XP: discharge resumes above EOD voltage + 3 V |

| field | our description vs the Monitor Center |
|---|---|
| HR 253 RecoveryThresholdSOC | narrows: the Overview frames it as a general charge/discharge hysteresis; the 12000XP manual's +5 % resume doesn't match the 10 % default |
| HR 254 RecoveryThresholdVolt | narrows: as HR 253; the 12000XP manual's +2 V doesn't match the 3.0 V default |

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

#### Names and terminology (HR 253-254)

- **HR 253, 254:** the Modbus PDF's `BatLowBack*` (HR 163/165) and the HMI's `Recovery Threshold SOC/Volt` are different
  registers on the 12000XP. The 12000XP manual never names the field, only the resume behaviour (+2 V after a voltage cut-off,
  p.58/p.70; +5 % after an SOC cut-off, p.70), so its different margins aren't a conflict.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **HR 116 on the 18kPV (factory):** `test_battery_waits_for_the_import_of_hr_116` and `test_factory_quirk_hr_116_over_3276_w_wraps` in [`test_18kpv_link_factory_only.py`](../../../../tests/test_18kpv_link_factory_only.py). ⚠️ From 3277 W on it wraps in the DSP and the battery discharges ([docs/31 Q154](../../../31-factory-quirks.md)).
- **HR 82 on the XR 60 (factory):** [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py) (`make test-regressions`) `test_forced_discharge_limit_only_when_forced`: App `08` with an older DSP limits every discharge.

### HR 105 — EOD (end-of-discharge SOC)

- **HR 105 (EOD):** [`test_dsp_config.c`](../../../../tests/test_dsp_config.c) sets `HR_EOD` and confirms it is carried in the config push.
- **DSP config-push grid-charge slot (T10):** the per-block filler packs HR 105 (end-of-discharge SOC %) into the ARM→DSP config frame at block 3 @0x1b (single byte). Differentially verified ours==factory in [`test_dsp_push.py`](../../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH` in [`dsppush_contract.py`](../../../../tests/dsppush_contract.py)); see [block-03_06-gridcharge-slots.md](../../ARM-USART3-DSP/block-03_06-gridcharge-slots.md).
- **Write validation (T04):** [`test_settings_validate.py`](../../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../../tests/settings_contract.py) — in-range `50` accepted, `9` (< min 10) rejected with Modbus exception 3, but `91` (> spec max 90) is **accepted** — the factory's ceiling is 100 and its floor is `max(10, HR 125)`, see Provenance above ([`docs/31`](../../../31-factory-quirks.md) Q6, replicated for parity). Host [`test_settings_validate.c`](../../../../tests/test_settings_validate.c).
- **Flash persistence (T03):** HR 105 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../../tests/test_arm_sim.py)).

### HR 162-165 — battery-low *warning* points (BatLow) + warning recovery (BatLowBack)

- **Write validation (T17, extends T24/T24b):** the whole-HR write-semantics sweep
  ([`test_wrsem_sweep.py`](../../../../tests/test_wrsem_sweep.py) /
  [`wrsem_contract.py`](../../../../tests/wrsem_contract.py) /
  [`wrsem_expected.py`](../../../../tests/wrsem_expected.py)) pins the factory's dongle
  verdicts — HR 162 `[420,560]`, HR 164 `[15,100]` (out-of-range → exc 3), HR 163/165
  → exc 2 at every boundary — and holds ours' `settings_validate` to the same. Ours'
  side is also checked toolchain-free in
  [`test_settings_validate.c`](../../../../tests/test_settings_validate.c) (HR 162/164
  boundary accept/reject; HR 163/165 not-writable exc 2).

### HR 166-169 — battery-low-to-utility (not served), AC-charge current, on-grid EOD voltage

- **No test yet.** HR 166-169 are not in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.

### HR 104 — DischgChgSWCMD (discharge↔charge command)

- **Whole-surface parity (T23):** HR 104 is read on both images and diffed in
  [`test_regsweep.py`](../../../../tests/test_regsweep.py) — **match** (ours == factory ==
  0 idle). A behavioural test (command → forced power direction) needs the
  power-control consumer modelled (T15 follow-on), noted as a hand-off.

### HR 114-119 — ClearFunction + derate / offset settings

- **Flash persistence (T03):** HR 119 (wCT_PowerOffset, `+0x2f`) is pinned in the
  shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py))
  and round-trips **cross-image** in [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py)
  (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`).
- **Whole-surface parity (T23):** HR 114-119 are read on both images and diffed in
  [`test_regsweep.py`](../../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../../tests/regsweep_expected.py) — all in the **match**
  bucket (ours == factory at boot: HR 119 offset 0, the derates off, the command idle).
  Focused vectors (HR 119 persistence; HR 114 clear-fault effect; the derate knees) are
  hand-offs to T03 / the protection-logic work.

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): the XR 60 settings that the app has went from medium to high.

### HR 114-119

- 2026-12, [Working Mode pages](../../../65-monitor-center-working-mode.md): HR 119 on the 18kPV went from medium to high.

### HR 105 — EOD (end-of-discharge SOC)

- `On Grid EOD Volt` (default 42.0 V) was listed as HR 105's LCD field. That row is HR 169.
- 2026-12: the GridBOSS section was added.

### HR 162-165 — battery-low *warning* points (BatLow) + warning recovery (BatLowBack)

- HR 162/164 were first documented as the discharge cut-off, here and in `registers.md`. The Modbus PDF and the HMI both make them warning
  points; the cut-off is HR 100/125.
- HR 163/165 were first linked to the changelog's "Configurable Discharge Resume SOC". That is HR 253/254.
- HR 162's 12000XP range was a conflict; a range difference with the Modbus PDF alone no longer counts as one.

### HR 166-169 — battery-low-to-utility (not served), AC-charge current, on-grid EOD voltage

- 12000XP: HR 169's range was rated conflict against the Modbus PDF. Under the current scale it is HMI only (medium).
- HR 166/167 were called the 18kPV's thresholds. The 18kPV doesn't serve them either.
- 2026-12: the GridBOSS section was added.

### HR 104 — DischgChgSWCMD (discharge↔charge command)

- 2026-12: 12000XP HR 104 went from low to n/a (not served): proven to read a constant 0 whatever the state, and to refuse writes.
- The non-zero values used to be called "forced discharge" and "forced charge" here. The Modbus PDF's wording is a direction
  switch.
- This file used to say the command is consumed by the power-control path. That is unproven on `ceaa-07xx`: the getter
  doesn't even store it.
- 2026-12: the GridBOSS section was added.

### HR 114-119 — ClearFunction + derate / offset settings

- An earlier version described HR 114-118 on the 12000XP as default-off derate settings that power up at 0. There is no
  backing field to default.
- An earlier version placed the 18kPV's HR 118 on the Debug page. It is on Charge › Lead-acid (p26/p33).
- 2026-12: the GridBOSS section was added.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 114 on the 18kPV went from medium to high.

### HR 253-254 — recovery margin

- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 253, HR 254 on the 12000XP went from medium to high name, medium default.
