# HR 121-125 — Q2_QV / OVFDerateEnd / SOCLowLimitForEPS (Discharge Cut-off SOC)

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 121 | Q2_QV | Q(V) curve, Q2 | The reactive power at an inner point of the Q(V) curve. The Modbus PDF gives 0.1 V, which doesn't fit what a write accepts. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 124 | OVFDerateEndPoint | Over-frequency derating, end | The grid frequency at which the derating ends. **XR 60:** Only for grid type 8. Others use the slope in HR 136. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 125 | SOCLowLimitForEPSDischg | Off-grid discharge cut-off SOC | Off grid, the battery stops discharging at this SOC. The voltage form is HR 100. | HMI trace |

## Behavior

- **HR 125 is on all three models**, in whole %. It is the SOC where off-grid battery discharge stops, and the SOC-mode
  counterpart of HR 100 `CutVoltForDischg`.
- **HR 125 must not exceed the on-grid cut-off, HR 105.** On the 12000XP and 6000XP it must also be ≤ HR 164.
- **HR 121 and HR 124 are served only on the 18kPV.** The 12000XP and 6000XP return a constant 0.
- **HR 121** is a point on the Q(V) reactive curve (with HR 92-97), and its unit isn't settled ([Conflicts](#conflicts)).
  **HR 124** is the end of the over-frequency derate that HR 115 `OVFDerateStartPoint` starts.
- **HR 122-123 are reserved:** they aren't in the published map.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 121 | Q2_QV | — | — | — | no | n/a (not served) | — |
| HR 124 | OVFDerateEndPoint | — | — | — | no | n/a (not served) | — |
| HR 125 | SOCLowLimitForEPSDischg | % | 1 | 0 | yes | very high | HMI 0-100; manual 0-90; Modbus 0-100; follows HR 105, HR 164 (15) |

- **HR 125 served from:** u8 `0x2000c8e4` (settings `+0x88`), raw; a persisted setting.
- **HR 125 shown as:** `Discharge Cut-off SOC :`, Settings › DisCharge p1/3 row 4 (Use SOC), whole %.
- **HR 125 writes:** the HMI editor (`sub_08009e00`) and the Modbus write (`sub_0801f596` @0x08020eba) have the same limits,
  min 0 and max `min(HR 105, HR 164, 100)`. In turn HR 105 and HR 164 must be ≥ HR 125, on the HMI and over Modbus.
- **HR 121-124:** the getter reads no RAM (`reads=[]`) and returns 0. They aren't settings that default to off; there is
  no backing field.
- **Our firmware** boots HR 125 at 0, not 15: a settings-defaults gap (T03/T12), listed as "known-diff: no HR default" in the
  T23 sweep ([`regsweep_expected.py`](../../../tests/regsweep_expected.py)).

### Why these ratings

| field | basis |
|---|---|
| HR 121, HR 124 | **n/a (not served):** constant 0 on ceaa-07xx, no HMI field, and the 12000XP manual doesn't mention them |
| HR 125 | **very high:** HMI `Discharge Cut-off SOC` in 1 % + 12000XP manual p.70 (§16.4: off-grid stop SOC, should be ≤ the on-grid cut-off) + Modbus PDF. **Range:** high on the rule (the Modbus PDF's "0-EOD" and the manual's "≤ on-grid" both match the firmware); conflict on the maximum ([Conflicts](#conflicts)). **Default medium:** 15 %, from an unseeded render and the getter's boot value; no manual states it |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 121 126 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 121 | Q2_QV | — | — | — | no | medium | Modbus 0-80 |
| HR 124 | OVFDerateEndPoint | Hz | 0.01 | 2 | no | medium | Modbus 5002-6700; follows HR 115; PDF 5000-5200 (5200) |
| HR 125 | SOCLowLimitForEPSDischg | % | 1 | 0 | yes | very high | manual 0-90; Modbus 0-90; follows HR 105 |

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 121 | byte `0x200089a6` | — | — |
| HR 124 | u16 `0x200089be` | — | — |
| HR 125 | byte `0x200089a8` | `5132` low byte | discharge page (p22, p30) `Off-grid Cut-off(%)`, u8 3.0 |

- **HR 121 writes:** 0-80 (`tools/write6k.py --18kpv`).
- **HR 124 writes:** 5026-6700, and above the derate start (HR 115).
- **HR 125 writes:** 0 up to HR 105, so 0-10 with the defaults loaded (HR 105 default 10) and 0-90 at most. The portal figure of v2.4.2
  (p.52) gives 0-90 % too.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 121 | **medium:** firmware bounds + Modbus PDF name. The 0-80 byte is the same window as Q3/Q4 (HR 187/188), which fits a Q(V) point in %. The Lux LXP-LB-US 12K manual p.47 (Rule 21) has a Q(V) curve point `Q2`, default 0, in % of nameplate apparent power (−60 to 60): it agrees on the name and on a % unit, not on the Modbus PDF's 0.1 V. Lux's negative half has no firmware counterpart here |
| HR 124 | **medium:** firmware (default 52.00 Hz, bounds, and the HR 115 rule) + Modbus PDF |
| HR 125 | **very high:** LCD `Off-grid Cut-off(%)` in 1 % + 18kPV manual p.48 (Discharge Setting: the SOC where discharge stops off-grid; its figure shows the field next to `On-grid Cut-off(%)`) + Modbus PDF |

HR 121 and HR 124 have no LCD field: no `51xx` settings VP reads `0x200089a6` or `0x200089be`. The 18kPV manual doesn't mention
them (searched: Q(V), reactive, bus voltage, over-frequency, derate).

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 121 | Q2_QV | — | — | — | no | n/a (not served) | — |
| HR 124 | OVFDerateEndPoint | — | — | — | no | n/a (not served) | — |
| HR 125 | SOCLowLimitForEPSDischg | % | 1 | 0 | yes | very high | manual 0-90; Modbus 0-100; follows HR 105, HR 164 (15) |

### Where each register lives (6000XP)

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
| --- | --- | --- | --- | --- |
| HR 125 | SOCLowLimitForEPSDischg | byte `0x20006434` raw | `15` | p.42 setting 11 `CutOFF` cut-off SOC, default 15 % (= emulated code default 15) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 125 | SOCLowLimitForEPSDischg | setting 11 (area 3 (battery) shows the byte: seeded 1/2/37/86 → 1/2/37/86 %) |

**Writes** (`tools/write6k.py`): HR 125 accepts 0 % up to the lower of HR 105 and HR 164.

HR 121 and HR 124 aren't served (constant, no RAM read).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 121, HR 124 | **n/a (not served):** constant 0 on ccaa-xx12xx |
| HR 125 | **very high:** LCD trace (setting 11) + 6000XP manual p.42 `CutOFF` + Modbus PDF. The manual's default matches the code's |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 121 | Q2_QV | % | 1 | 0 | no | medium | Modbus 0-80, 100-180 (0) |
| HR 124 | OVFDerateEndPoint | Hz | 0.01 | 2 | no | medium | Modbus 5002-6700; follows HR 115 (5200) |
| HR 125 | SOCLowLimitForEPSDischg | % | 1 | 0 | no | medium | Modbus 0-100; follows HR 105 (0) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 121 | `0x2000d62a` u8 |
| HR 124 | `0x2000d642` u16 |
| HR 125 | `0x2000d62c` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 121 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py reactive`): the reactive power, in % of rated power, at the two inner points of the Q(V) curve |
| HR 124 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py response`): for grid type 8, power falls in a straight line from HR 115 and reaches full charging at this frequency. Other grid types use the slope in HR 136 |
| HR 125 | **medium:** percentage limits, capped by HR 105 (the on-grid cut-off) |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 121 | Q2_QV | — | — | — | no | n/a (inherited) | Modbus 0-80 (0) |
| HR 124 | OVFDerateEndPoint | — | — | — | no | n/a (inherited) | Modbus 6005-6700 (6304) |
| HR 125 | SOCLowLimitForEPSDischg | — | — | — | no | n/a (inherited) | Modbus 0-10 (0) |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 121 Q2_QV | Modbus PDF p.21 | `BusVoltHighEE Q2_QV` | no description; unit printed `0.1V %`, 4500-5500 |
|  | Lux LXP-LB-US 12K manual p.47 (18kPV) | `Q2` | Rule 21 volt-var curve point, % of nameplate apparent power, −60 to 60, default 0 |
| HR 124 OVFDerateEndPoint | Modbus PDF p.21 | `OVFDerateEndPoint` | over-frequency load-reduction end point, 0.01 Hz, 5000-5200 |
|  | others | — | silent (no screen, no manual entry) |
| HR 125 SOCLowLimitForEPSDischg | Modbus PDF p.21 | `SOCLowLimitForEPSDischg` | SOC low limit for EPS discharge, %, 0 to EOD |
|  | 12000XP HMI | `Discharge Cut-off SOC :` Settings › DisCharge p1/3 (Use SOC) | whole %, default 15 |
|  | 18kPV LCD | `Off-grid Cut-off(%)` discharge page (p22, p30) | whole % entry |
|  | 18kPV manual p.48; LCD Menu Map | `Off-grid Cut-off (%)` / `Off-Grid Cut-off (%)/(V)` | SOC where discharge stops off grid |
|  | 6000XP LCD | setting 11, area 3 | whole % |
|  | 6000XP manual p.42 | setting 11 `CutOFF` | cut-off SOC from 0 up to the on-grid EOD SOC, default 15 % |
|  | Monitor Center Overview p.25, p.37; 18kPV manual v2.4.2 p.46, p.52 | `Off-Grid Cut-Off SOC(%)/Volt(V)` | battery stops discharging below this point while off grid |
|  | Monitor Center: 12000XP manual §16 p.70; 6000XP manual v1.6.3 p.26, p.31 | `Discharge Cut-off SOC(%)` | off-grid stop SOC, ≤ the on-grid cut-off, 0-90 %; 12000XP adds force-charge 3 %, resume after 5 % |

| field | our description vs the Monitor Center |
|---|---|
| HR 125 SOCLowLimitForEPSDischg | adds: the HR 105 / HR 164 bounds and the code; corrects: the 12000XP firmware's ceiling is 100 %, not 90 %. The 12000XP chapter's force-charge/resume rule maps to HR 253, not this register |

The Monitor Center is silent on: HR 121 Q2_QV, HR 124 OVFDerateEndPoint.

### Trace evidence (12000XP)

- **Modbus end:** HR getter `sub_0801d48c` reads `0x2000c8e4` (settings `+0x88`, u8, raw).
- **HMI end:** editor `sub_08009e00` points the u8 cursor `0x2000d8b4` at `+0x88`, menu object `0x20000e9c` = label `Discharge Cut-off SOC :` (labels set in `sub_08005830`).
- **Render check:** seeded `0x2000c8e4 = 12` → `Discharge Cut-off SOC : 12%` on Settings › DisCharge p1 (Use SOC).

### Names and terminology

- Modbus PDF "SOC low limit for **EPS** discharge" vs 12000XP HMI/manual "**Discharge Cut-off** SOC" and 18kPV LCD/manual "**Off-grid Cut-off(%)**" — same setting. Its volt sibling `Discharge Cut-off Volt` is HR 100 `CutVoltForDischg` (seeded `0x2000c8de = 431` → `43.1V`).
- The 12000XP manual's resume behaviour for this cut-off ("force charge 3 %, restore after 5 %") corresponds on the 07 image to the HMI `Recovery Threshold SOC` (served by HR 253, default 10 %), see [HR162_165](HR162_165-BatLow-discharge-cutoff.md).

### Conflicts

- **HR 125 range (12000XP):** the 12000XP manual (p.70) says 0-90 %, the firmware accepts up to 100. The `≤ HR 164` bound
  appears in no document.
- **HR 121 unit (18kPV):** the Modbus PDF (p.21) prints `0.1V %` with a range of 4500-5500, which is ambiguous. The firmware's
  0-80 byte and the Lux manual point to %.
- **HR 124 range (18kPV):** the Modbus PDF (p.21) says 5000-5200, the firmware accepts 5026-6700.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Whole-surface parity (T23):** HR 121-125 are read on both images and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py): HR 125 is a tracked
  **known-diff: no-default** (ours boots 0), HR 121/124 match at 0. Adding HR 125 to the
  T03 persistence vectors (EPS low-SOC floor) is the natural follow-on.

## History

- **Corrected:** HR 121 and HR 124 on the 12000XP were described as "default-off params"; the getter shows no backing field.
- 2026-12: the GridBOSS section was added.
