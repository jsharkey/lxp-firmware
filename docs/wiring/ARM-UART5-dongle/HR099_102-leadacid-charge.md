# HR 99-102, 144 — lead-acid charge/discharge

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 99 | ChargeVoltRef | Charge voltage | The lead-acid charge (absorb) voltage. **12000XP:** It also caps the charge voltage that a lithium battery asks for (IR 83). Choosing lead-acid sets it to 56.4 V. | HMI trace |
| HR 100 | CutVoltForDischg | Off-grid discharge cut-off voltage | Off grid, the battery stops discharging at this voltage. It counts only when discharge is controlled by voltage. | HMI trace |
| HR 101 | ChargeCurr | Charge current limit | The most battery charging current, for lithium and lead-acid. **12000XP:** With a shared battery, the master's value is for the whole system. **XR 60:** The inverter and battery limits are far below the write range. | HMI trace |
| HR 102 | DischgCurr | Discharge current limit | The most battery discharging current. **12000XP:** With a shared battery, the master's value is for the whole system. **6000XP:** The manual's top of 140 A looks like a mistake. **XR 60:** The inverter and battery limits are far below the write range. | HMI trace |
| HR 144 | FloatChargeVolt | Float voltage | The lead-acid float voltage. **12000XP:** Refused unless the battery type is lead-acid. **6000XP:** Refused unless the battery type is lead-acid. | HMI trace |

## Behavior

- **Same units on every model:** voltages (HR 99, 100, 144) in 0.1 V, currents (HR 101, 102) in whole A. The Modbus PDF's `%A`
  is a typo.
- **The write ranges differ per model and from the Modbus PDF.** Use the firmware-enforced range in each model's table, not the
  Modbus PDF's.
- **HR 101 applies to lithium too.** It is the general charge-current limit, not only a lead-acid setting as the Modbus PDF row
  suggests.
- **HR 99 is not only a lead-acid setpoint** on the 12000XP: it also caps the charge voltage a BMS pack asks for
  (IR 83 = min(pack limit, HR 99)).
- **HR 144 needs a lead-acid battery type** on the 12000XP and 6000XP. With lithium set, every write is refused.
- **HR 144 can't exceed HR 99** (float ≤ charge voltage), so to raise both, write HR 99 first.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 99 | ChargeVoltRef | V | 0.1 | 1 | yes | very high | HMI 480-590; manual 500-590; Modbus 480-590 (574) |
| HR 100 | CutVoltForDischg | V | 0.1 | 1 | yes | very high | manual 400-560; Modbus 400-560; follows HR 162, HR 169 (420) |
| HR 101 | ChargeCurr | A | 1 | 0 | yes | very high | manual 0-250; Modbus 0-250, 0-3520 parallel (250) |
| HR 102 | DischgCurr | A | 1 | 0 | yes | very high | manual 1-250; Modbus 0-250, 0-3520 parallel (250) |
| HR 144 | FloatChargeVolt | V | 0.1 | 1 | yes | very high | manual 500-580; Modbus 480-580; follows HR 99 (540) |

### Where each register lives

| reg | served from | shown as |
|---|---|---|
| HR 99 | `0x2000c8d0` raw (settings `+0x74`) | `Lead-Acid Charge Voltage:` Settings › Charge p1/4, both battery types, 1 dp |
| HR 100 | `0x2000c8de` raw (settings `+0x82`) | `Discharge Cut-off Volt:` Settings › DisCharge p1/3, only with `Discharge Control: Use Vol`, 1 dp |
| HR 101 | `0x2000c8e8` ÷ 10 (settings `+0x8c`, held in 0.1 A) | `Charge Current Limit:` Settings › Charge p1/4, whole A, truncated |
| HR 102 | `0x2000c8ea` ÷ 10 (settings `+0x8e`, held in 0.1 A) | `Discharge Current Limit:` Settings › DisCharge p1/3, whole A, truncated |
| HR 144 | `0x2000c8d2` raw (settings `+0x76`) | `Lead-Acid Floating Voltage:` Settings › Charge p1/4, **only when Battery Type = Lead-Acid**, 1 dp |

### Writes and side-effects

- **All five are persisted** to config flash and pushed to the DSP, which runs the charge controller, in the config snapshot
  over USART3 ([`docs/08`](../../08-arm-dsp-config-protocol.md)). For BMS (lithium) packs the equivalent limits are read from the
  pack over CAN1 ([`IR081_106-BMS`](IR081_106-BMS.md)).
- **HR 99 also caps the BMS charge voltage:** `IR 83 = min(pack 0x351 limit, HR 99)`. The power-on default 574 is why an
  out-of-range pack limit seems to "clamp" at about 57.4 V; writing HR 99 moves that ceiling. See
  [`IR081_106-BMS` → Working charge-voltage derivation](IR081_106-BMS.md#working-charge-voltage-derivation-t11a).
- **Selecting lead-acid** (HMI Common › SET, or a Modbus write of HR 0) resets HR 99 from 57.4 to **56.4 V**. HR 100-102 and
  HR 144 keep their values ([HR147_148](HR147_148-battery-capacity.md#how-the-battery-type-is-selected)).
- **HR 144 is refused (exception 3) unless HR 0 bits 8-9 = 1** (lead-acid). Then it takes 48.0 V up to min(HR 99, 58.0 V), the
  same window as the HMI editor (`sub_0801f596` @`0x08020fa0`). HR 99-102 have no battery-type gate.
- **HR 101/102 limits widen in a parallel, battery-shared system** ([docs/52](../../52-parallel-operation.md) §4). The writer
  compares `value × 10` with the runtime maxima `0x2000d0fe` / `0x2000d100`, which `sub_0801af20` sets to **35200 (3520 A)** while
  HR 112 ≠ 0 and HR 110 bit 3 is set, and to 2500 (250 A) otherwise. The master's HR 101/102 are therefore **system totals**;
  the manual's p.37 parallel set-up says so for discharge. Dynamic: standalone HR 101 = 1000 and HR 102 = 3520 are refused. With
  HR 112 = 1 and battery sharing both are stored, and HR 102 = 3521 is refused.

### Why these ratings

Name, unit and scale are **very high** for all five: HMI render + 12000XP manual + Modbus PDF. p.68 and p.70 are the manual's portal chapter.

| field | 12000XP manual | default | range |
|---|---|---|---|
| HR 99 | p.55 (Fig 14.22), p.68 `Charge Voltage(V)` | **very high:** `57.4V` on the HMI and in the manual | **conflict** (see [Conflicts](#conflicts)) |
| HR 100 | p.58 (Fig 14.26), p.70 | **high:** 42.0 V in the manual, 420 from the getter; the default screen wasn't rendered in Volt mode | **conflict** (see [Conflicts](#conflicts)) |
| HR 101 | p.55 (Fig 14.22), p.68 | **high:** 250 A on the HMI and in the manual | **high:** manual 0-250 A single. The Modbus PDF's 0-140 is only noted ([docs/31](../../31-factory-quirks.md) Q6). The HMI editor's maximum is dynamic (`0x2000d0e4+0x1a`) |
| HR 102 | p.58 (Fig 14.26), p.70 | 250 A on the HMI and in the manual | manual 1-250 A; Modbus PDF 0-140 |
| HR 144 | p.55 (Fig 14.22, `54.0V`), p.68 `Floating Voltage(V)` | 54.0 V in the manual, 540 from the getter | **conflict** on the floor only (see [Conflicts](#conflicts)) |

The Modbus PDF prints the unit of HR 101 and 102 as `%A`; the rendering proves whole amps.

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 99 103 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 99 | ChargeVoltRef | V | 0.1 | 1 | yes | very high | Modbus 500-590; follows HR 144 |
| HR 100 | CutVoltForDischg | V | 0.1 | 1 | yes | very high | manual 400-520; Modbus 400-560; follows HR 169 (400) |
| HR 101 | ChargeCurr | A | 1 | 0 | yes | very high | manual 0-250; Modbus 0-250 |
| HR 102 | DischgCurr | A | 1 | 0 | yes | very high | manual 0-250; Modbus 0-250 |
| HR 144 | FloatChargeVolt | V | 0.1 | 1 | yes | very high | Modbus 500-590; follows HR 99 |

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 99 | u16 `0x20008990` | `512D` | lead-acid page (p26, p33) `Absorb voltage(V)`, 3.1 |
| HR 100 | u16 `0x20008910` | `513C` | discharge page (p22, p30) `Off-grid Cut-off(V)`, 2.1 |
| HR 101 | u16 `0x200089ae` | `512F` | charge page (p21, p29) `Bat charge current limit(A)`, 5.0 |
| HR 102 | u16 `0x200089b0` | `513D` | discharge page (p22, p30) `Discharge current limit(A)`, 5.0 |
| HR 144 | u16 `0x200089aa` | `512E` | lead-acid page (p26, p33) `Float voltage(V)`, s16 3.1 |

**Writes** (with the defaults loaded, and with the linked setting raised, `tools/hr_write_order.py --model 18k`):

- **HR 99** accepts 540-590 and **HR 144** accepts 500-550 (float ≤ absorb). They follow each other: with HR 99 at 590, HR 144 takes 500-590.
- **HR 100** accepts only its default, 400, because HR 169 holds it down. With HR 169 at 560 it takes 400-560.
- **HR 101 and 102** accept 0-250.

### Why these ratings (18kPV)

All five are **very high:** LCD trace + 18kPV manual + Modbus PDF. The current manual (v2.7.6) gives no ranges or defaults for any of them.
The portal figures of v2.4.2 (p.44, p.50, p.52) print the ranges inside the input boxes: HR 100 40-52 V, HR 101 and 102 0-250 A.

| field | 18kPV manual |
|---|---|
| HR 99, HR 144 | p.48 Charge-page figure: the `Lead-acid` block has `Absorb voltage(V)`, `Float voltage(V)` and `Start derate Volt(V)`, with the same labels and units as the LCD. The text only says to set the parameters there |
| HR 100 | p.48: the `On-grid / Off-grid Cut-off` SOC and voltage fields |
| HR 101 | p.47: `Bat. charge current limit (A)`, the maximum charge current |
| HR 102 | p.48, p.62: `Discharge current limit(A)` |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 99 | ChargeVoltRef | V | 0.1 | 1 | yes | very high | manual 500-590; Modbus 480-590 (574) |
| HR 100 | CutVoltForDischg | V | 0.1 | 1 | yes | very high | manual 400-560; Modbus 400-560; follows HR 162, HR 169 (420) |
| HR 101 | ChargeCurr | A | 1 | 0 | yes | very high | manual 0-125; Modbus 0-110 (110) |
| HR 102 | DischgCurr | A | 1 | 0 | yes | very high | manual 10-140; Modbus 0-110 (110) |
| HR 144 | FloatChargeVolt | V | 0.1 | 1 | yes | very high | manual 500-560; Modbus 480-580; follows HR 99 (540) |

### Where each register lives (6000XP)

| reg | served from | shown as | 6000XP manual v1.7.3 |
|---|---|---|---|
| HR 99 | u16 `0x20006420` raw | setting 07 (lead-acid only), area 3 (battery), 0.1 V | p.41 setting 7 `ConChr`, 50.0-59.0 V, default 56.4 V (the emulated default is 57.4 V) |
| HR 100 | u16 `0x2000642e` raw | setting 11, only with discharge control by voltage (HR 120 bit 4 clear), area 3, 0.1 V | p.42 setting 11 `CutOFF`, from 40.0 V, default 42 V (= the emulated default) |
| HR 101 | u16 `0x20006438` ÷ 10 | setting 06, first view `Ic nnA` (digits `1c`), whole A | p.41 setting 6 `Ic`, 0-125 A, default 125 A (the emulated default is 110) |
| HR 102 | u16 `0x2000643a` ÷ 10 | setting 09 `Id nnA` (digits `1d`), whole A | p.42 setting 9 `Id`, 10-140 A, default 140 A (the emulated default is 110) |
| HR 144 | u16 `0x20006422` raw | setting 08 (lead-acid only), area 3, 0.1 V | p.42 setting 8 `FloChr`, 50.0-56.0 V, default 54.0 V (= the emulated default) |

**Writes** (`tools/write6k.py`):

- **HR 99** accepts 48.0-59.0 V. The manual's floor is 50.0 V.
- **HR 100** accepts 40.0 V up to the lower of HR 169 and HR 162 (42.0 V with the code defaults), as checked by writing those first.
- **HR 101 and 102** accept 0-110 A, not the manual's ranges.
- **HR 144** is refused with a lithium battery type. With lead-acid set (HR 0 bits 8-9 = 1) it accepts 48.0 V up to HR 99
  (56.4 V). The manual's range is 50.0-56.0 V.

### Why these ratings (6000XP)

All five are **very high:** LCD trace + 6000XP manual (table above) + Modbus PDF.

- **HR 102 range:** it rests on the firmware and the Lux SNA-US 6000 manual p.29 (setting 9 `Id`, 0-110 A, default 110 A), which
  match the writes and the code default. The older EG4 manual's web setting `Discharge Current Limit(Adc)` (v1.6.3 p.30, also
  v1.1.7-v1.6.0) gives 1-110 A for a single battery. EG4 v1.7.3's 10-140 A with default 140 A is a noted manual error.

**LCD trace** (`tools/seg6k.py`; areas are the manual's p.37 LCD areas):

| reg | seeded | shows |
|---|---|---|
| HR 99 | low byte of `0x20006420` = 37/86 | 54.9/59.8 V. The high byte drives it past the field (`999`) |
| HR 100 | `0x2000642e` = 456/271 | 45.6/27.1 V; 5678 clamps to `999` |
| HR 101 | `0x20006438` = 456/5678/271 | 45/567/27 A (= register × 1) |
| HR 102 | `0x2000643a` = 456/5678/271 | 45/567/27 A (= register × 1) |
| HR 144 | low byte of `0x20006422` = 37/86 | 54.9/59.8 V |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 99 | ChargeVoltRef | V | 0.1 | 1 | no | medium | Modbus 800-1180; follows HR 144 (1050) |
| HR 100 | CutVoltForDischg | V | 0.1 | 1 | no | medium | Modbus 750-1180; follows HR 169 (750) |
| HR 101 | ChargeCurr | A | 1 | 0 | no | medium | Modbus 0-2240 (120) |
| HR 102 | DischgCurr | A | 1 | 0 | no | medium | Modbus 0-2240 (120) |
| HR 144 | FloatChargeVolt | V | 0.1 | 1 | no | medium | Modbus 800-1180; follows HR 99 (1000) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 99 | `0x2000d614` u16 |
| HR 100 | `0x2000d594` u16 |
| HR 101 | `0x2000d632` u16 |
| HR 102 | `0x2000d634` u16 |
| HR 144 | `0x2000d62e` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 99 | **medium:** limits 100.0-118.0 V fit the roughly 100 V battery in the manual |
| HR 100 | **medium:** default 75.0 V, below the roughly 100 V battery in the manual; the write limit is tied to HR 169 |
| HR 101, HR 102 | **medium:** Modbus PDF + black-box (`tools/xr60_trace.py scales`): whole A. The ARM sends the DSP the smallest of this setting, an inverter limit (120 A in the emulator) and, unless the battery type is lead-acid, the battery's own limit. The 0-2240 write range is far above any of them |
| HR 144 | **medium:** limits 80.0-105.0 V fit the roughly 100 V battery, below the charge voltage |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 99 | ChargeVoltRef | — | — | — | no | n/a (inherited) | Modbus 540-590 (550) |
| HR 100 | CutVoltForDischg | — | — | — | no | n/a (inherited) | Modbus 400-400 (400) |
| HR 101 | ChargeCurr | — | — | — | no | n/a (inherited) | Modbus 0-104 (104) |
| HR 102 | DischgCurr | — | — | — | no | n/a (inherited) | Modbus 0-104 (104) |
| HR 144 | FloatChargeVolt | — | — | — | no | n/a (inherited) | Modbus 500-550 (540) |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 99 ChargeVoltRef | Modbus PDF p.20 | `ChargeVoltRef` | lead-acid charge (given) voltage, 0.1 V, 500-590 |
|  | 12000XP HMI | `Lead-Acid Charge Voltage:` Settings › Charge p1/4 | 0.1 V, default 57.4 V, editor 48.0-59.0 V |
|  | 12000XP manual p.55 | `Lead-Acid Charge Voltage` (Fig 14.22) | label and default 57.4 V |
|  | 18kPV LCD | `Absorb voltage(V)` lead-acid page (p26, p33) | 0.1 V entry |
|  | 18kPV manual p.48 | `Absorb voltage(V)` (Charge-page figure, `Lead-acid` block) | label only |
|  | 6000XP LCD | setting 07 (lead-acid only), area 3 | 0.1 V |
|  | 6000XP manual p.41 | `ConChr` | lead-acid CV voltage, 50.0-59.0 V, default 56.4 V |
|  | Monitor Center: 12000XP manual §16 p.68; 6000XP manual v1.6.3 p.24, p.29 | `Charge Voltage(V)` | the lead-acid (bulk) charge voltage, 50-59 V |
| HR 100 CutVoltForDischg | Modbus PDF p.20 | `CutVoltForDischg` | lead-acid discharge cut-off voltage, 0.1 V, 400-500 |
|  | 12000XP HMI | `Discharge Cut-off Volt:` Settings › DisCharge p1/3 (with `Discharge Control: Use Vol`) | 0.1 V |
|  | 12000XP manual p.58 | `Discharge Cut-off Volt` (Fig 14.26) | label, default 42.0 V |
|  | 18kPV LCD | `Off-grid Cut-off(V)` discharge page (p22, p30) | 0.1 V entry |
|  | 18kPV manual p.48 | `Off-grid Cut-off (V)` | the off-grid discharge stop point (SOC and voltage variants described together) |
|  | 6000XP LCD | setting 11 (voltage discharge control), area 3 | 0.1 V |
|  | 6000XP manual p.42 | `CutOFF` | cut-off voltage from 40.0 V up to the on-grid EOD voltage, default 42 V |
|  | Monitor Center Overview p.25, p.37 | `Off-Grid Cut-Off SOC(%)/Volt(V)` | battery stops discharging below this point while off grid |
|  | Monitor Center: 12000XP manual §16 p.70; 6000XP manual v1.6.3 p.31 | `Discharge Cut-off Voltage(V)` | off-grid stop voltage, 40-56 V; the 12000XP text adds a forced +2 V recharge when the grid is present |
| HR 101 ChargeCurr | Modbus PDF p.20 | `ChargeCurr` | recharging current, unit printed `%A`, 0-140 |
|  | 12000XP HMI | `Charge Current Limit:` Settings › Charge p1/4 | whole A, default 250 A |
|  | 12000XP manual p.55 | `Charge Current Limit` (Fig 14.22) | label, 250 A |
|  | 18kPV LCD | `Bat charge current limit(A)` charge page (p21, p29) | whole A |
|  | 18kPV manual p.47; LCD Menu Map | `Bat. charge current limit (A)`; `Bat Charge Current Limit (A)` | the maximum battery charge current |
|  | 6000XP LCD | setting 06 `Ic nnA` | whole A |
|  | 6000XP manual p.41 | `Ic` | maximum charge current (utility + solar), 0-125 A, default 125 A |
|  | Monitor Center Overview p.23, p.37 | `Charge Current Limit (Adc)` | the charge-current ceiling for the whole system |
|  | Monitor Center: 12000XP manual §16 p.68; 18kPV manual v2.4.2 p.44, p.50; 6000XP manual v1.6.3 p.24, p.29 | `Charge Current Limit(Adc)` / `Charge Current Limit (Amps DC)` | system charge-current limit; 12000XP range 0-250 A single, 0-4480 A parallel |
| HR 102 DischgCurr | Modbus PDF p.20 | `DischgCurr` | discharge current, unit printed `%A`, 0-140 |
|  | 12000XP HMI | `Discharge Current Limit:` Settings › DisCharge p1/3 | whole A, default 250 A |
|  | 12000XP manual p.58 | `Discharge Current Limit` (Fig 14.26) | label, 250 A |
|  | 18kPV LCD | `Discharge current limit(A)` discharge page (p22, p30) | whole A |
|  | 18kPV manual p.48, p.62 | `Discharge current limit(A)` | the maximum battery discharge current |
|  | 6000XP LCD | setting 09 `Id nnA` | whole A |
|  | 6000XP manual p.42 | `Id` | maximum discharge current 10-140 A, default 140 A |
|  | Lux SNA-US 6000 manual p.29 (6000XP) | `Id` | 0-110 A, default 110 A |
|  | Monitor Center Overview p.25, p.37 | `Discharge Current Limit (Adc)` | the maximum discharge current while the grid is up |
|  | Monitor Center: 12000XP manual §16 p.70; 18kPV manual v2.4.2 p.52; 6000XP manual v1.6.3 p.26, p.30 | `Discharge Current Limit(Adc)` | discharge-current limit; 12000XP 1-250 A, 6000XP 1-110 A single battery, 1-4480 A parallel |
| HR 144 FloatChargeVolt | Modbus PDF p.23 | `FloatChargeVolt` | float voltage, 0.1 V, 500-560 |
|  | 12000XP HMI | `Lead-Acid Floating Voltage:` Settings › Charge p1/4 (lead-acid battery type only) | 0.1 V |
|  | 12000XP manual p.55 | `Lead-Acid Floating Voltage` (Fig 14.22) | label, default 54.0 V |
|  | 18kPV LCD | `Float voltage(V)` lead-acid page (p26, p33) | 0.1 V entry |
|  | 18kPV manual p.48; LCD Menu Map | `Float voltage(V)`; `Float Voltage (V)` | label only |
|  | 6000XP LCD | setting 08 (lead-acid only), area 3 | 0.1 V |
|  | 6000XP manual p.42 | `FloChr` | lead-acid float voltage 50.0-56.0 V, default 54.0 V |
|  | Monitor Center: 12000XP manual §16 p.68; 6000XP manual v1.6.3 p.29 | `Floating Voltage(V)` | lead-acid float voltage, must sit below the charge voltage; 50-58 V (12000XP) / 50-56 V (6000XP) |

| field | our description vs the Monitor Center |
|---|---|
| HR 99 ChargeVoltRef | — (Overview silent); the manual chapters' "lead-acid charge voltage" narrows it: it misses the BMS-ceiling role |
| HR 100 CutVoltForDischg | adds: the scale, per-model write range and the voltage-mode gate. The 12000XP chapter's forced +2 V recharge is not traced |
| HR 101 ChargeCurr | agrees (system-wide limit); adds: unit, per-model range, the parallel 3520 A cap (the 12000XP chapter's 4480 A isn't accepted) |
| HR 102 DischgCurr | adds: unit and per-model range. Its "while the grid is on" condition is not traced |
| HR 144 FloatChargeVolt | — (Overview silent); the manual chapters agree on float ≤ charge voltage; we add the battery-type gate and the 48.0 V floor |

### Trace evidence (12000XP)

- **Modbus end:** `sub_0801d48c` — HR 99 → `0x2000c8d0` raw, HR 100 → `0x2000c8de` raw, HR 101 → `0x2000c8e8` **÷ 10** (probe `0x1234 → 0x01d2`), HR 102 → `0x2000c8ea` ÷ 10, HR 144 → `0x2000c8d2` raw (settings base `0x2000c85c` + `0x74/0x82/0x8c/0x8e/0x76`).
- **HMI end:** editors `sub_08009a48` (`+0x74`, 480-590, 1 dp), `sub_08009a80` (`+0x76`; max = min(HR 99, 580) when the battery-type field `0x2000c867` bits 8-9 = 1), `sub_08009c8c` (`+0x8c`, divisor 10), `sub_08009c3c` (`+0x8e`, divisor 10), `sub_08009dac` (`+0x82`, min 400).
- **Write end (HR 144):** `480 ≤ v < 581`, battery type = 1, and `v ≤ +0x74` (HR 99); else exception 3. Black-box (fresh boot per value): lithium boot HR 144 = 500/540 → reject:3. After `HR 0 = 0x99c0`: 479 reject:3, 480/500/540/560/564 accept, 565 reject:3 (HR 99 = 564 after the lead-acid defaults). With HR 99 = 590 too: 580 accept, 581 reject:3. HR 99-102 have no battery-type gate.
- **Lead-acid defaults:** selecting lead-acid (HMI Common › SET, or a Modbus write of HR 0) resets HR 99 57.4 → **56.4 V**. HR 100-102 and HR 144 keep their values ([HR147_148](HR147_148-battery-capacity.md#how-the-battery-type-is-selected)).
- **Second render path (lead-acid):** Data › Battery `Vchgref` (IR 83) is the active lead-acid charge target. It shows HR 99 in bulk (the lead-acid re-crawl showed `Vchgref: 56.4V` = HR 99's lead-acid default), HR 144 in float (seeded stage 3 + `c8d2=531` → `Vchgref: 53.1V`) and HR 149 in equalize ([HR149_151](HR149_151-equalization.md)). Source: `fn_FreedWON` lead-acid branch @`0x08035d68`.
- **Render checks:** Charge p1 with `c8e8=1234, c8d0=567` → `Charge Current Limit: 123A`, `Lead-Acid Charge Voltage: 56.7V`. Battery type set to lead-acid (`0x2000c867 = 0x99c0`) + `c8d2=531` → p1 adds `Lead-Acid Floating Voltage: 53.1V` (and Common p1 shows `Battery Type: Lead-Acid battery`). DisCharge p1 with HR 120 = `0x80` (Use Vol), `c8ea=1234`, `c8de=456` → `Discharge Current Limit: 123A`, `Discharge Cut-off Volt: 45.6V`.

### Names and terminology

- **HR 99:** the Modbus PDF's "charge voltage" is "Absorb voltage" on the 18kPV's LCD and in its manual.
- **HR 100:** the Modbus PDF's generic discharge cut-off is labelled "Off-grid" on the 18kPV LCD, next to a separate on-grid
  cut-off field.
- **HR 101/102:** the Modbus PDF says "recharging/discharge current"; the 12000XP HMI and manual say "Charge/Discharge Current
  Limit".
- **Rows that depend on the battery type (12000XP HMI):** in lead-acid mode the only row these registers gain is Charge p1
  `Lead-Acid Floating Voltage` (HR 144; p1 then has 5 rows). The lithium layout shows System Charge Volt/SOC Limit (HR 228/227)
  instead. Charge p2-4 and DisCharge p1-3 have the same rows with either type, except that DisCharge p1 shows the `Use Vol` rows
  after a type change, because the defaults reset HR 120. The 12000XP manual p.55 shows Floating Voltage unconditionally.

### Conflicts

- **HR 99 range (12000XP):** the Modbus PDF and the manual say 50.0-59.0 V. The HMI editor allows 48.0-59.0 V (the 07-series
  change "#10 min 50 → 48 V", [docs/11](../../11-12000xp-revisions.md)), and so does the Modbus write: 480-590, checked value by value from 0
  to 600 (`tools/hr_write_order.py --model 12k seq - 99 0 600`).
- **HR 100 range (12000XP):** the Modbus PDF says 40.0-50.0 V, the manual 40-56 V. The HMI editor allows 40.0 V up to at most
  56.0 V, further clamped by other settings (`sub_08009dac` reads `0x2000c903`). The Modbus write takes 400 up to the lower of HR 162 and
  HR 169: 499 with their defaults, and 560 once they are raised (`tools/hr_write_order.py --model 12k seq 162=560,169=580 100 390 590`).
- **HR 144 floor (12000XP):** the firmware takes 48.0 V; the manual (50-58 V, below the charge voltage) and the Modbus PDF
  (50.0-56.0 V) say 50 V.
- **HR 101/102 parallel maximum (12000XP):** the manual's 0-4480 A (p.65, p.68) disagrees with the firmware's 3520 A cap
  ([docs/31 Q28](../../31-factory-quirks.md)).
- **HR 101 upper bound (12000XP):** the T04 note under Test coverage says the factory enforces no upper bound. The writer's
  runtime maximum is 250 A standalone, and 1000 was refused.
- **HR 101 on the 18kPV:** the Modbus PDF's 0-140 A has been read as the 18kPV's limit, but that firmware accepts 0-250.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 101 (ChargeCurr):** write/read-back [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_modbus_charge_current_write_read`; flash persistence `test_settings_persist_across_cold_boot`; cross-image persistence [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py); HMI edit [`test_hmi.c`](../../../tests/test_hmi.c) (`HR_CHARGE_CURR`).
- **Write validation (T04):** [`test_settings_validate.py`](../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../tests/settings_contract.py) — HR 101 `141` (> spec max 140) is **accepted** (cold default also reads `250`): the factory enforces no upper bound ([`docs/31`](../../31-factory-quirks.md) Q6, replicated for parity). Host [`test_settings_validate.c`](../../../tests/test_settings_validate.c).
- **HR 99 (ChargeVoltRef):** exercised as the BMS charge-V ceiling (T11a) — `IR 83 = min(0x351, HR 99)`: factory-oracled sim test [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_bms_charge_volt_ref_clamps_to_setting` (+ the two `*telemetry*` tests for the pass-through branch), and the pure-function boundary sweep [`test_bms_limits.c`](../../../tests/test_bms_limits.c).
- **DSP config-push grid-charge slot (T10):** the per-block filler packs these into the ARM→DSP config frame — HR 101 (ChargeCurr)→block 6 @0x17, HR 102 (DischgCurr)→block 6 @0x1b (both A→0.1 A, ×10), HR 99 (ChargeVoltRef)→block 6 @0x25 (0.1 V). Differentially verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH` in [`dsppush_contract.py`](../../../tests/dsppush_contract.py)); see [block-03_06-gridcharge-slots.md](../ARM-USART3-DSP/block-03_06-gridcharge-slots.md).
- **HR 100 (CutVolt) write validation (T24/T24b):** the whole-HR sweep
  ([`test_wrsem_sweep.py`](../../../tests/test_wrsem_sweep.py) /
  [`wrsem_expected.py`](../../../tests/wrsem_expected.py)) found the factory enforces
  `400-499` (rejects the spec's 500); ours replicates it (host boundaries in
  [`test_settings_validate.c`](../../../tests/test_settings_validate.c)). HR 99 is
  validated one-sided (accepts below 500, max 590 — see the sweep). **DSP push
  (T25/T10):** HR 100 also lands in config-frame **block 0 @0x21** (BE16, 0.1 V) —
  the byte the old block-0 map read as a constant `0x01a4`=420 is really this
  setting's default; ours emits it (`GRID_PUSH`, locked in `test_dsp_config.c`).
- **HR 144 (FloatVolt):** the factory rejects *every* probed value in the bare-boot
  state (docs/31 Q11). The precondition is now known: lead-acid battery type, plus
  48.0 V ≤ v ≤ min(HR 99, 58.0 V). The factory side is pinned in
  [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py)
  `test_leadacid_hr_write_windows`; the HR 99 / HR 120 lead-acid defaults are pinned in
  `test_battery_type_write_loads_leadacid_defaults`. Ours is still permissive, a recorded
  `OURS_DEVIATIONS` entry. It can now be made to match, but that needs the battery-type
  field (HR 0) in ours.

## History

- 2026-12: HR 144's "rejects every value" on the 12000XP (docs/31 Q11) is explained: the unit was booted with a lithium battery
  type.
- 12000XP HR 101 and 102: the Modbus PDF's 0-140 A was once counted as a conflict; it is only noted.
- 2026-12: the GridBOSS section was added.
