# HR 166-169 — battery-low-to-utility (not served), AC-charge current, on-grid EOD voltage

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 166 | BatLowtoUtilityVoltage | battery-low-to-utility voltage | not served on any model; Modbus PDF meaning: battery voltage at which the load is handed to the grid. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 167 | BatLowtoUtilitySOC | battery-low-to-utility SOC | not served on any model; Modbus PDF meaning: battery SOC at which the load is handed to the grid. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 168 | ACChgBatCurrent | AC charge battery current | Battery charge-current limit while charging from AC, in whole amps (stored internally as 0.1 A, served ÷ 10); default 30 A. 12000XP HMI max is a runtime model limit (250 A seen); 6000XP writes accept 0-110 A; the manuals give 0-100, 0-125 and 0-250 A. Not served on the 18kPV. | HMI trace |
| HR 169 | OngridEOD_Voltage | on-grid EOD voltage | On-grid end-of-discharge voltage, 0.1 V: while grid-connected, battery discharge stops at this voltage (the SOC twin is HR 105), used when discharge control is by voltage. Bounded below by HR 100 (and 40.0 V); max 58.0 V on the 12000XP HMI and 6000XP, 56.0 V on 18kPV writes; default 42.0 V (12000XP, 6000XP), 40.0 V (18kPV). The Modbus PDF's TakeLoadTogether gate is not traced. | HMI trace |

## Behavior

- **HR 166/167 aren't served on any model.** They read a constant 0.
- **HR 168 is whole amps**, stored in 0.1 A and served ÷ 10 on the 12000XP and 6000XP. The 18kPV doesn't serve it.
- **HR 168's maximum differs per model:** a runtime model limit on the 12000XP HMI (250 A seen), 110 A on the 6000XP.
- **HR 169 is 0.1 V on every model**, but its top differs: 58.0 V on the 12000XP HMI and 6000XP, 56.0 V on the 18kPV.
- **HR 100 is HR 169's floor**, so write them in the [right order](write-order.md).
- **HR 169's SOC sibling is HR 105** ([`HR105`](HR105-EOD.md)). HR 169 applies when discharge control is by voltage.

## 12000XP

> Firmware: `ceaa-07xx`.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 166 | BatLowtoUtilityVoltage | — | — | — | no | n/a (not served) | — |
| HR 167 | BatLowtoUtilitySOC | — | — | — | no | n/a (not served) | — |
| HR 168 | ACChgBatCurrent | A | 1 | 0 | yes | very high | HMI 0-250 (30) |
| HR 169 | OngridEOD_Voltage | V | 0.1 | 1 | yes | very high | HMI max(40.0, HR 100)-58.0 (42.0) |

### Where it lives

| reg | served from | settings offset | shown as |
|---|---|---|---|
| HR 166, 167 | constant 0 (`reads=[]`) | — | nothing |
| HR 168 | u16 `0x2000c8ec` ÷ 10 (stored in 0.1 A; probe `0x1234 → 0x01d2`) | `+0x90` | `AC Charge Battery Current:` Settings › Charge p2/4 row 2, whole A |
| HR 169 | u16 `0x2000c903` raw (unaligned) | `+0xa7` | `On Grid EOD Volt:` Settings › DisCharge p1/3, 0.1 V, only when Discharge Control = Use Volt |

- **HR 168** is the battery charge current used when charging from AC. Its generator sibling is `MaxGenChgBatCurr`,
  [HR 198](HR194_198-generator-charge.md), which uses the same ÷10 storage.
- **HR 169** is the on-grid end-of-discharge voltage. Its SOC sibling, `On Grid EOD SOC`, is HR 105.

### Writes and side-effects

- **HR 168:** the HMI editor goes from 0 to the runtime limit `0x2000d0fa` (250 A after the HMI-harness boot).
- **HR 169:** the HMI editor keeps it within `[max(HR 100 CutVoltDischg, 40.0 V), 58.0 V]` (`sub_08009e50`).
- **HR 100 depends on HR 169:** the `Discharge Cut-off Volt` editor caps HR 100 at `min(HR 169, HR 162, 56.0 V)`
  (`sub_08009dac`), so the cut-off may not exceed the on-grid EOD or the warning voltage.
- **Modbus write limits aren't pinned by a test** ([write-order.md](write-order.md) has the rules): there are no boundary vectors for HR 166-169 in `wrsem_expected.py` and no
  `SETTINGS_MAP` slot. Whether a write to HR 166/167 is accepted is unknown.

### Why these ratings

| field | basis |
|---|---|
| HR 166, HR 167 | **n/a (not served):** they read a constant 0 on ceaa-07xx, no HMI field reads a matching RAM, and the 12000XP manual doesn't mention them |
| HR 168 | **very high:** HMI in whole A + 12000XP manual p.55 (Fig 14.22), p.68 (§16.3) + Modbus PDF p.25. **Default 30 A: high** (getter boot + manual p.55). **Range: high** (HMI + manual p.55 at 250 A; see [Conflicts](#conflicts)) |
| HR 169 | **very high:** HMI in 0.1 V + 12000XP manual p.58 (Fig 14.26), p.70 (§16.4) + Modbus PDF p.25. The boot value 420 is the manual's 42.0 V default. **Range: medium**, HMI only: the manual gives none (searched p.58 and §16.4 p.70), and the Modbus PDF's 56.0 V top is a range difference, not a conflict |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 166 170 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 166 | BatLowtoUtilityVoltage | — | — | — | no | n/a (not served) | — |
| HR 167 | BatLowtoUtilitySOC | — | — | — | no | n/a (not served) | — |
| HR 168 | ACChgBatCurrent | — | — | — | no | n/a (not served) | — |
| HR 169 | OngridEOD_Voltage | V | 0.1 | 1 | yes | very high | 40.0-56.0 (40.0) |

- **HR 166-168 aren't served:** they read 0 and writes are refused.
- **HR 169, served from:** u16 `0x20008a0c`; VP `5173` (= reg).
- **HR 169, shown as:** `On-grid Cut-off(V)`, s16 2.1, discharge page (p22, p30).
- **HR 169, writes:** raw 400-560 accepted; boot 400 (40.0 V).

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 166, HR 167, HR 168 | **n/a (not served):** constant 0, writes refused |
| HR 169 | **very high:** LCD `On-grid Cut-off(V)` in 0.1 V + 18kPV manual p.48 + Modbus PDF. The manual has the figure label `On-grid Cut-off(V)` and text on choosing when to stop discharging on-grid by voltage. It gives no range or default |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 166 | BatLowtoUtilityVoltage | — | — | — | no | n/a (not served) | — |
| HR 167 | BatLowtoUtilitySOC | — | — | — | no | n/a (not served) | — |
| HR 168 | ACChgBatCurrent | A | 1 | 0 | yes | very high | 0-110 (30) |
| HR 169 | OngridEOD_Voltage | V | 0.1 | 1 | yes | very high | HR 100-58.0 (42.0) |

### Where each register lives (6000XP)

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

- **HR 168** accepts 0-110 A ([the manuals differ](#conflicts)).
- **HR 169** accepts HR 100 up to 58.0 V, the manual's top.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 166, HR 167 | **n/a (not served):** constant 0 on ccaa-xx12xx |
| HR 168 | **very high:** LCD trace (setting 06) + 6000XP manual p.41 + Modbus PDF |
| HR 169 | **very high:** LCD trace (setting 12) + 6000XP manual p.43 + Modbus PDF |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 166 | BatLowtoUtilityVoltage | — | — | — | no | n/a (not served) | — |
| HR 167 | BatLowtoUtilitySOC | — | — | — | no | n/a (not served) | — |
| HR 168 | ACChgBatCurrent | — | — | — | no | n/a (not served) | — |
| HR 169 | OngridEOD_Voltage | V | 0.1 | 1 | no | medium | 750-1180 (750) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 166 | constant 0 |
| HR 167 | constant 0 |
| HR 168 | constant 0 |
| HR 169 | `0x2000d690` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 166, HR 167, HR 168 | **n/a (not served):** the register answers a constant and reads no RAM |
| HR 169 | **medium:** limits 75.0-118.0 V fit the roughly 100 V battery |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 166 | BatLowtoUtilityVoltage | — | — | — | no | n/a (not served) | — |
| HR 167 | BatLowtoUtilitySOC | — | — | — | no | n/a (not served) | — |
| HR 168 | ACChgBatCurrent | — | — | — | no | n/a (not served) | — |
| HR 169 | OngridEOD_Voltage | — | — | — | no | n/a (inherited) | 400-560 (0) |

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

### Trace evidence (12000XP)

- **Modbus end:** HR getter `sub_0801d48c`: cases 166/167 read no RAM (constant 0). Case 168 reads u16 `0x2000c8ec` and divides by 10 (bit-walk: bit 4 → 1, bit 15 → `0x0ccc`). Case 169 reads u16 `0x2000c903`, raw (bit-walk 1:1).
- **HMI end:** Settings field table (`0x200008d0`, 0x1c-byte entries; label `+8`, drawer `+0xc`): entry 73 `AC Charge Battery Current:` → drawer `sub_08009ccc` reads `0x2000c8ec` and passes divisor 10, min 0 and max `0x2000d0fa` (set by `sub_08012944`) to the shared editor; entry 54 `On Grid EOD Volt:` → drawer `sub_08009e50` reads `0x2000c903`, min `max(0x2000c8de, 400)`, max 580.
- **Render check:** seeded `0x2000c8ec = 370` → Settings › Charge p2 shows `AC Charge Battery Current: 37A` (the HMI shows RAM ÷ 10 = the HR 168 value). HR 169: seeded `0x2000c903 = 467` with Discharge Control = Use Volt (`0x2000c88f = 0x80`) → Settings › DisCharge p1 shows `On Grid EOD Volt: 46.7V`.
- **HR 168 max:** read `0x2000d0fa` = 2500 after the HMI harness boot (the same runtime-limit block holds `0x2000d0f0` = 240 for HR 176 and `0x2000d0f2` = 15000 for HR 177). The limit is model-derived; not driven to the clamp in the editor.

### Names and terminology

- **HR 168:** the Modbus PDF's `ACCharge Bat Current`, the 12000XP HMI's `AC Charge Battery Current` and the 12000XP manual's "AC Chg Battery Current" (p.55) are the same setting.
- **HR 169:** the Modbus PDF's `OngridEOD_Voltage`, "active when TakeLoadTogether", the 12000XP manual's "inverter changes to on-grid mode at this voltage" and the 18kPV's `On-grid Cut-off(V)` are the same threshold. Neither HMI has a TakeLoadTogether label.
- **HR 166/167:** the Modbus PDF's "battery low → switch to utility" thresholds.

### Conflicts

- **HR 168 range, 12000XP:** the manual says 0-250 A on p.55 and 0-100 A on p.68, so it disagrees with itself. The HMI's runtime limit, 250 A after the harness boot, matches p.55. The Modbus PDF says 0-140 A. Not black-box tested over Modbus.
- **HR 168 range, 6000XP:** writes stop at 110 A, the manual v1.7.3 says 125 A, and the older manual's web setting `AC Charge Battery Current(A)` (v1.6.3 p.29, also v1.1.7-v1.6.0) says 0-100 A.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **No test yet.** HR 166-169 are not in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.

## History

- 12000XP: HR 169's range was rated conflict against the Modbus PDF. Under the current scale it is HMI only (medium).
- HR 166/167 were called the 18kPV's thresholds. The 18kPV doesn't serve them either.
- 2026-12: the GridBOSS section was added.
