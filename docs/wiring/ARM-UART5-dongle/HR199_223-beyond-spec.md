# HR 199-223 — peak shaving, Smart Load, AC Couple and other settings past the Modbus PDF

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

HR 224-255 continue in [HR224_255-beyond-spec](HR224_255-beyond-spec.md).

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | PV charge priority, stop voltage | Charging the battery from PV before supplying the loads stops at this battery voltage. The SOC form is HR 75. **12000XP:** Acts only inside an AC First window (HR 152-157) and in hybrid mode. There, PV above this voltage supplies the loads instead of the battery. **6000XP:** Acts only inside an AC First window (HR 152-157) and in hybrid mode. There, PV above this voltage supplies the loads instead of the battery. | HMI trace |
| HR 202 | ForcedDischgStopVolt | Forced discharge stop voltage | Forced discharge stops when the battery falls to this voltage. **18kPV:** What it does isn't traced. **12000XP/6000XP:** Not served. | HMI trace |
| HR 203 | GridRegulation | Grid regulation | The grid safety standard. A write reloads the grid-protection settings. 0 = UL 1741 & IEEE 1547; 1 = HECO (Hawaii); 2 = California Rule 21; 3 = South Africa; 4 = General; 5 = LUMA (Puerto Rico); 6 = KIUC (Kauai); 7 = VDE 0126; 8 = AS 4777 (Australia); 9 = New Zealand; 10 = CGC (China); 11 = G99 (UK); 12 = G98 (UK); 13 = VDE-AR-N 4105 (Germany); 14 = CEI 0-21 (Italy); 15 = EN 50438; 16 = EN 50438 (Finland); 17 = Japan; 18 = PEA (Thailand); 19 = MEA (Thailand); 20 = EN 50438 (Ireland); 21 = Czech Republic; 22 = Barbados; 23 = CEI 0-21 Areti (Italy); 24 = EN 50549; 25 = Denmark; 26 = Regulation 1; 27 = Regulation 2; 28 = Regulation 3; 29 = Regulation 4; 30 = Regulation 5; 31 = Regulation 6. **18kPV:** With HR 1 bit 3 set, a write takes only 0, 1, 2, 5 and 6; with it clear, 3, 4 and from 7 on, without a check at 31. **XR 60:** With HR 1 bit 3 clear, the default. A write from 7 on isn't checked. **GridBOSS:** An accepted write also restarts the unit, even with the value it already had. It changes HR 0 and HR 25-62. **12000XP/6000XP:** Not served. | HMI trace |
| HR 204 | BatCapacityMirror | Lead-acid battery capacity (HR 204) | The capacity of a lead-acid battery bank. On some models it is the same store as HR 147. **12000XP:** The same store as HR 147. The Ah is rated only medium: the manual gives no unit. **18kPV:** A store of its own: HR 147 isn't served. **6000XP:** The same store as HR 147. | HMI trace |
| HR 205 | GridType | Grid type | The nominal voltage and layout of the grid. 0 = 240/120 V; 1 = 208/120 V; 2 = 240 V; 3 = 230 V; 4 = 200/100 V. **18kPV:** With HR 1 bit 3 set, a write takes 0 and 1; with it clear, 3 and 4. It never takes 2. Writing 0 also sets HR 90 to 240. **XR 60:** With HR 1 bit 3 set, a write takes 0 and 1; with it clear, 3 and 4. Writing 4 also changes HR 90. **GridBOSS:** Reloads HR 25-62: 0 for 240 V, 1 for 208 V. **12000XP/6000XP:** Not served. | HMI trace |
| HR 206 | PeakShavingPower1 | Grid peak shaving, power 1 | The most power to take from the grid while peak shaving, set 1. **18kPV:** Refused unless HR 179 bit 7 is set. How the limit is held isn't traced. **XR 60:** Refused unless HR 179 bit 7 is set. The battery starts discharging 200 W below it, and charging is cut to stay 400 W below it. **12000XP/6000XP:** Not served. | HMI trace |
| HR 207 | PeakShavingStartSOC1 | Grid peak shaving, start SOC 1 | Peak shaving starts at or below this SOC, when it goes by SOC, set 1. **XR 60:** Stops 5 points above it. **12000XP/6000XP:** Not served. | HMI trace |
| HR 208 | PeakShavingStartVolt1 | Grid peak shaving, start voltage 1 | Peak shaving starts at or below this battery voltage, when it goes by voltage, set 1. **XR 60:** Stops 2.0 V above it. HR 179 bit 10 selects voltage. **12000XP/6000XP:** Not served. | HMI trace |
| HR 209 b0-7 | PeakShavingT1StartHour | Peak shaving window 1 start, hour | The hour that peak-shaving window 1 starts. **18kPV:** What the window does isn't traced. The Monitor Center Overview says that grid charging halts inside it. **XR 60:** Peak shaving runs inside the window; the end isn't included. **12000XP/6000XP:** Not served. | HMI trace |
| HR 209 b8-15 | PeakShavingT1StartMinute | Peak shaving window 1 start, minute | The minute that peak-shaving window 1 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 210 b0-7 | PeakShavingT1EndHour | Peak shaving window 1 end, hour | The hour that peak-shaving window 1 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 210 b8-15 | PeakShavingT1EndMinute | Peak shaving window 1 end, minute | The minute that peak-shaving window 1 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 211 b0-7 | PeakShavingT2StartHour | Peak shaving window 2 start, hour | The hour that peak-shaving window 2 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 211 b8-15 | PeakShavingT2StartMinute | Peak shaving window 2 start, minute | The minute that peak-shaving window 2 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 212 b0-7 | PeakShavingT2EndHour | Peak shaving window 2 end, hour | The hour that peak-shaving window 2 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 212 b8-15 | PeakShavingT2EndMinute | Peak shaving window 2 end, minute | The minute that peak-shaving window 2 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 213 | SmartLoadStartVolt | Smart load start voltage | The smart load goes on at or above this battery voltage, when it goes by voltage. | HMI trace |
| HR 214 | SmartLoadEndVolt | Smart load end voltage | The smart load goes off below this battery voltage, when it goes by voltage. **12000XP:** At exactly this voltage it stays on. | HMI trace |
| HR 215 | SmartLoadStartSOC | Smart load start SOC | The smart load goes on at or above this SOC, when it goes by SOC. | HMI trace |
| HR 216 | SmartLoadEndSOC | Smart load end SOC | The smart load goes off below this SOC, when it goes by SOC. **12000XP:** At exactly this SOC it stays on. | HMI trace |
| HR 217 | SmartLoadStartPVPower | Smart load start PV power | The smart load also needs this much PV power. **12000XP:** Stays on while the PV power, in whole steps of 100 W, is above it: 600 W is on and 599 W off at the default. Not checked in Battery or PV off-grid. **6000XP:** The manual prints the default as .05 kW, a misprint. | HMI trace |
| HR 218 | PeakShavingStartSOC2 | Grid peak shaving, start SOC 2 | Peak shaving starts at or below this SOC, when it goes by SOC, set 2. Some sources call it the SOC at which peak shaving stops. **XR 60:** Stops 5 points above it. **12000XP/6000XP:** Not served. | HMI trace |
| HR 219 | PeakShavingStartVolt2 | Grid peak shaving, start voltage 2 | Peak shaving starts at or below this battery voltage, when it goes by voltage, set 2. Some sources call it the voltage at which peak shaving stops. **XR 60:** Stops 2.0 V above it. HR 179 bit 10 selects voltage. **12000XP/6000XP:** Not served. | HMI trace |
| HR 220 | ACCoupleStartSOC | AC couple start SOC | AC coupling goes on at or below this SOC, when it goes by SOC. **12000XP:** Works only in Battery off-grid, unless HR 21 bit 15 (export) is on. The 99 % is the manual's advice; its portal picture shows a range that ends at 80 %. **18kPV:** The factory default is above the manual's range. The 99 % is the newest manual's advice for frequency shifting; an older portal picture ends at 80 %. | HMI trace |
| HR 221 | ACCoupleEndSOC | AC couple end SOC | AC coupling goes off at or above this SOC, when it goes by SOC. **18kPV:** The factory default is 255. Whether that means off isn't settled. **6000XP:** What 101 means isn't traced. | HMI trace |
| HR 222 | ACCoupleStartVolt | AC couple start voltage | AC coupling goes on at or below this battery voltage, when it goes by voltage. **18kPV:** The factory default is 59.5 V. | HMI trace |
| HR 223 | ACCoupleEndVolt | AC couple end voltage | AC coupling goes off at or above this battery voltage, when it goes by voltage. **18kPV:** The factory default is 80.0 V. Why it goes so high isn't traced. | HMI trace |
| HR 199-200 | — | unnamed | Nothing names it. **12000XP/6000XP/GridBOSS:** Not served. **18kPV/XR 60:** Not assessed. | firmware trace |

## Behavior

- **The Modbus PDF's holding table ends at HR 198,** so the field names here are ours, from the HMI and LCD labels, and no
  field can rate very high.
- **Some fields exist on one model only:**

  | fields | 12000XP | 18kPV | 6000XP |
  |---|---|---|---|
  | HR 202, 203, 205-212, 218, 219 (forced-discharge stop, grid type and regulation, peak shaving) | — | served | — |

- **Volt / SOC pairs** (HR 213-216, 220-223): HR 120 picks which half of the pair counts (traced on the
  12000XP).
- **The 18kPV's ranges differ for the same field,** most of all AC couple end: with its
  defaults loaded, HR 221 takes only 101-255 and HR 223 only 61.5-80.0 V.
- **HR 204 is the same RAM as HR 147** on the 12000XP and 6000XP. The 18kPV doesn't serve HR 147, and stores HR 204 on its own.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | V | 0.1 | 1 | yes | low (user override) | HMI 400-595; Modbus 400-595 (595) |
| HR 202 | ForcedDischgStopVolt | — | — | — | no | n/a (not served) | — |
| HR 203 | GridRegulation | — | — | — | no | n/a (not served) | — |
| HR 204 | BatCapacityMirror | Ah | 1 | 0 | yes | high | Modbus 1-65535 (150) |
| HR 205 | GridType | — | — | — | no | n/a (not served) | — |
| HR 206 | PeakShavingPower1 | — | — | — | no | n/a (not served) | — |
| HR 207 | PeakShavingStartSOC1 | — | — | — | no | n/a (not served) | — |
| HR 208 | PeakShavingStartVolt1 | — | — | — | no | n/a (not served) | — |
| HR 209 b0-7 | PeakShavingT1StartHour | — | — | — | no | n/a (not served) | — |
| HR 209 b8-15 | PeakShavingT1StartMinute | — | — | — | no | n/a (not served) | — |
| HR 210 b0-7 | PeakShavingT1EndHour | — | — | — | no | n/a (not served) | — |
| HR 210 b8-15 | PeakShavingT1EndMinute | — | — | — | no | n/a (not served) | — |
| HR 211 b0-7 | PeakShavingT2StartHour | — | — | — | no | n/a (not served) | — |
| HR 211 b8-15 | PeakShavingT2StartMinute | — | — | — | no | n/a (not served) | — |
| HR 212 b0-7 | PeakShavingT2EndHour | — | — | — | no | n/a (not served) | — |
| HR 212 b8-15 | PeakShavingT2EndMinute | — | — | — | no | n/a (not served) | — |
| HR 213 | SmartLoadStartVolt | V | 0.1 | 1 | yes | high | Modbus 420-590; follows HR 214 (540) |
| HR 214 | SmartLoadEndVolt | V | 0.1 | 1 | yes | high | Modbus 400-570; follows HR 213 (480) |
| HR 215 | SmartLoadStartSOC | % | 1 | 0 | yes | high | Modbus 5-100; follows HR 216 (90) |
| HR 216 | SmartLoadEndSOC | % | 1 | 0 | yes | high | Modbus 0-95; follows HR 215 (60) |
| HR 217 | SmartLoadStartPVPower | kW | 0.1 | 1 | yes | high | HMI 0-255; Modbus 0-255 (5) |
| HR 218 | PeakShavingStartSOC2 | — | — | — | no | n/a (not served) | — |
| HR 219 | PeakShavingStartVolt2 | — | — | — | no | n/a (not served) | — |
| HR 220 | ACCoupleStartSOC | % | 1 | 0 | yes | high | manual 0-99; Modbus 0-101; follows HR 221 (50) |
| HR 221 | ACCoupleEndSOC | % | 1 | 0 | yes | high | manual 0-100; Modbus 0-101; follows HR 220 (90) |
| HR 222 | ACCoupleStartVolt | V | 0.1 | 1 | yes | high | manual 400-595; Modbus 400-590; follows HR 223 (500) |
| HR 223 | ACCoupleEndVolt | V | 0.1 | 1 | yes | high | manual 420-800; Modbus 400-590; follows HR 222 (540) |
| HR 199-200 | — | — | — | — | no | n/a (not served) | — |

The Modbus ranges were measured in emulation (`tools/hr_write_order.py --model 12k`), and the defaults are the 07 boot values.

### Where each register lives

| reg | served from | shown as (Settings › tab › page) |
|---|---|---|
| HR 201 | `0x2000cdd4` b0-15 | Application p2/4 `PVChg First Stop Volt:`, 0.1 V, 1 dp (`56.7V` from 567). Its SOC sibling, b16-23, is HR 75 |
| HR 204 | `0x2000c8cc` | no row of its own. As HR 147: `Lead-acid Capacity:` (Common p1, lead-acid) writes it, `BatCapacity` (Data › Battery p2) shows it ([HR147_148](HR147_148-battery-capacity.md#trace-evidence-12000xp)) |
| HR 213, 214 | `0x2000c8a2`, `0x2000c8a4` | DisCharge p2 `Smart Load Start Volt:` / `Smart Load End Volt:` (Volt mode), 0.1 V, 1 dp (`53.1V`/`49.7V`) |
| HR 215, 216 | `0x2000c8a6`, `0x2000c8a7` | DisCharge p2 `Smart Load Start SOC:` / `Smart Load End SOC:` (SOC mode), 1 % |
| HR 217 | `0x2000c8a8` | DisCharge p2 `Start PV Power:`, 0.1 kW, 1 dp (raw 5 → `0.5kW`) |
| HR 220, 221 | `0x2000c8ae`, `0x2000c8af` | DisCharge p3 `AC Couple Start SOC:` / `AC Couple End SOC:` (SOC mode), 1 % |
| HR 222, 223 | `0x2000c8aa`, `0x2000c8ac` | DisCharge p3 `AC Couple Start Volt:` / `AC Couple End Volt:` (Volt mode), 0.1 V (`50.5V`/`54.5V`) |

**Constant 0, no RAM read** (holding getter `sub_0801d48c`): 199, 200, 202, 203, 205-212, 218, 219. The served ones are mostly
the 12000XP's own Settings-menu features, the "appended 07-new block" of [`docs/39`](../../39-parity-roadmap.md) (#6).

### What each field does

- **Smart Load and AC Couple thresholds:** the exact on/off comparisons are
  [below, in Evidence](#runtime-behaviour-of-the-smart-load--ac-couple-thresholds-12000xp-dynamic).
- **`PVChg First Stop SOC`,** the other half of HR 201's word, is served as **HR 75** `ChgFirstSOCLimit`: bit-walk 16-23 → 0-7,
  boot 101; see [`HR064_089`](HR064_089-charge-discharge-schedule.md).

- **The HMI editors** keep the same pairs apart: HR 213 from HR 214 + 2.0 V (40.0 V at least) to 59.0 V, HR 215 from HR 216 + 5 to 100 %,
  HR 220 from 0 to HR 221 (101 % at most), and HR 222 from 40.0 V to HR 223 (59.0 V at most).
- **Modbus writes** have the same limits, in [write-order.md](write-order.md#12000xp-and-6000xp). A SOC of 101 % is accepted for HR 220 and 221.
  No register here is in `wrsem_expected.py` or `SETTINGS_MAP`.

### Why these ratings

| field | basis |
|---|---|
| HR 201 | **low by user override: never publish** ([overrides](provenance.md#user-overrides)). **Evidence alone: high:** HMI render + Monitor Center Overview p.23 `PV Charge Priority Stop Volt (V)`. The 12000XP manual is silent (its Application tab, p.54, shows only AC First on p2; Fig 14.20 and §16.2 have no PVChg row) |
| HR 202, 203, 205-212, 218, 219, other 199-200 | **n/a (not served):** constant 0 on ceaa-07xx |
| HR 204 | **Name, high:** the same RAM as HR 147, which HMI `Lead-acid Capacity` writes and `BatCapacity` shows + 12000XP manual p.66 (§16.1 `Lead-acid Capacity`). **Unit Ah, medium,** as for HR 147: the manual gives none |
| HR 213, 214 | **high, name, unit and default:** HMI in 0.1 V + 12000XP manual p.58 (Fig 14.25), p.71 (54 V / 48 V = boot 540/480) |
| HR 215, 216 | **high, name, unit and default:** drawer trace + the unseeded screen shows the boot values `90%`/`60%`, the 12000XP manual's defaults (p.58, p.71). Not seeded |
| HR 217 | **high:** HMI in 0.1 kW + 12000XP manual p.58, p.71 (0.5 kW) |
| HR 220, 221 | **high, name, unit and default:** drawer trace + the unseeded screen shows the boot values `50%`/`90%`, the 12000XP manual's defaults (p.59, p.70-71). Not seeded |
| HR 222, 223 | **high, name, unit and default:** HMI in 0.1 V + 12000XP manual p.59, p.70-71 (50.0 V / 54.0 V = boot 500/540) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 199 256 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | V | 0.1 | 1 | yes | high | manual 480-590; Modbus 480-590 |
| HR 202 | ForcedDischgStopVolt | V | 0.1 | 1 | yes | high | manual 400-560; Modbus 400-560 |
| HR 203 | GridRegulation | enum | — | — | yes | high | LCD 0-31; Modbus 0-31 |
| HR 204 | BatCapacityMirror | Ah | 1 | 0 | yes | high | Modbus 50-5000 |
| HR 205 | GridType | enum | — | — | yes | high | LCD 0-4; Modbus 0-1, 3-4 |
| HR 206 | PeakShavingPower1 | kW | 0.1 | 1 | yes | high | manual 0-255; Modbus 0-255 |
| HR 207 | PeakShavingStartSOC1 | % | 1 | 0 | yes | high | manual 0-100; Modbus 1-100; follows HR 105 |
| HR 208 | PeakShavingStartVolt1 | V | 0.1 | 1 | yes | high | manual 480-590; Modbus 401-590; follows HR 169 |
| HR 209 b0-7 | PeakShavingT1StartHour | h | 1 | 0 | yes | high | Modbus 0-23 |
| HR 209 b8-15 | PeakShavingT1StartMinute | min | 1 | 0 | yes | high | Modbus 0-59 |
| HR 210 b0-7 | PeakShavingT1EndHour | h | 1 | 0 | yes | high | Modbus 0-23 |
| HR 210 b8-15 | PeakShavingT1EndMinute | min | 1 | 0 | yes | high | Modbus 0-59 |
| HR 211 b0-7 | PeakShavingT2StartHour | h | 1 | 0 | yes | high | Modbus 0-23 |
| HR 211 b8-15 | PeakShavingT2StartMinute | min | 1 | 0 | yes | high | Modbus 0-59 |
| HR 212 b0-7 | PeakShavingT2EndHour | h | 1 | 0 | yes | high | Modbus 0-23 |
| HR 212 b8-15 | PeakShavingT2EndMinute | min | 1 | 0 | yes | high | Modbus 0-59 |
| HR 213 | SmartLoadStartVolt | V | 0.1 | 1 | yes | high | manual 400-590; Modbus 420-590; follows HR 214 (540) |
| HR 214 | SmartLoadEndVolt | V | 0.1 | 1 | yes | high | manual 400-590; Modbus 400-570; follows HR 213 |
| HR 215 | SmartLoadStartSOC | % | 1 | 0 | yes | high | manual 0-100; Modbus 5-100; follows HR 216 |
| HR 216 | SmartLoadEndSOC | % | 1 | 0 | yes | high | manual 0-100; Modbus 0-95; follows HR 215 |
| HR 217 | SmartLoadStartPVPower | kW | 0.1 | 1 | yes | high | manual 0-255; Modbus 0-255 |
| HR 218 | PeakShavingStartSOC2 | % | 1 | 0 | yes | high | manual 0-100; Modbus 1-100; follows HR 105 |
| HR 219 | PeakShavingStartVolt2 | V | 0.1 | 1 | yes | high | manual 480-590; Modbus 401-590; follows HR 169 |
| HR 220 | ACCoupleStartSOC | % | 1 | 0 | yes | high | manual 0-99; Modbus 0-100 (100) |
| HR 221 | ACCoupleEndSOC | % | 1 | 0 | yes | high | manual 0-100; Modbus 1-255; follows HR 220 (255) |
| HR 222 | ACCoupleStartVolt | V | 0.1 | 1 | yes | high | manual 400-520; Modbus 400-595 (595) |
| HR 223 | ACCoupleEndVolt | V | 0.1 | 1 | yes | high | manual 400-560; Modbus 420-800; follows HR 222 (800) |
| HR 199-200 | — | — | — | — | no | — | — |

### Where each register lives (18kPV)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 201 | u16 `0x20008a08` | `5170` | Charge › Charge first (PV) (p26, p33) `Stop charge first Volt(V)` (the Lead-acid block is lower on the same page) |
| HR 202 | u16 `0x20008a10` | `5174` | Discharge › Forced discharge (p22, p30) `Stop discharge Volt(V)`, s16 |
| HR 203 | byte `0x200089a7` | `5176` low byte | Advanced (p43-p45) `Grid regulation` drop-down: 32 options (icons 340-371: 0 `UL1741&IEEE1547`, 1 `HECO`, 2 `USA(rule21)`, … 31 `Regulation6`) |
| HR 204 | u16 `0x20008992` | `510C` | Advanced (p43-p45) `Lead capacity(Ah)`, s16 4.0 |
| HR 205 | byte `0x200089a1` | `5112` low byte | Advanced (p43-p45) `Grid type`: 0 `240V/120V`, 1 `208V/120V`, 2 `240V`, 3 `230V`, 4 `200V/100V` |
| HR 206 | byte `0x20008a06` | `516F` hi | Discharge › Grid peak-shaving (p52, p53) `Power1(kW)` |
| HR 207 / 218 | bytes `0x20008a20` / `0x20008a38` | `5114` lo / `516F` lo | same page, `Start SOC1(%)` / `Start SOC2(%)` |
| HR 208 / 219 | u16 `0x20008a1e` / `0x20008a36` | `5115` / `511C` | same page, `Start Volt1(V)` / `Start Volt2(V)` |
| HR 209-212 | hour/minute byte pairs `0x20008a21`-`0x20008a28` | `5177`-`517A` (swapped) | same page, `Time1` start/end, `Time2` start/end |
| HR 213 / 214 | u16 `0x20008a2c` / `0x20008a2e` | `5117` / `5119` | Discharge › Smart load (p52, p53) `Smart load start/end Volt(V)` |
| HR 215 / 216 | bytes `0x20008a29` / `0x20008a2a` | `5118` hi / lo | same page, `Smart load start/end SOC(%)` |
| HR 217 | byte `0x20008a2b` | `5172` low byte | same page, `Start PV power (kW)` |
| HR 220 / 221 | bytes `0x20008a34` / `0x20008a35` | `5151` hi / lo | Charge › AC couple (p50, p51) `Start SOC(%)` / `End SOC(%)` |
| HR 222 / 223 | u16 `0x20008a30` / `0x20008a32` | `514F` / `5150` | same page, `Start Volt(V)` / `End Volt(V)` |

- **HR 206-212, 218 and 219 are the grid peak-shaving settings,** with HR 232 ([HR224_255](HR224_255-beyond-spec.md#18kpv)). HR 179 bit 7 enables them
  ([`HR176_180`](HR176_180-power-caps-fans-FunctionEn2.md#18kpv)).
- **Not served:** HR 199 reads 0 and refuses writes.
- **Served, but nothing names it** (`trace18k.py hr 199 256`; no VP reads it, so it stays in the `other 199-200` row and
  isn't rated): HR 200 (`0x20009b0d`).

### Writes and side-effects (18kPV)

The gates were found by diffing the write handler's executed path for an accepted and a refused value.

- **HR 203 and HR 205 depend on HR 1 bit 3** (settings byte `0x200088ee`). It's a factory flag, not a setting, and appears to
  mark split-phase (US) hardware:

  | HR 1 bit 3 | HR 203 accepts | HR 205 accepts |
  |---|---|---|
  | set | 0 UL1741&IEEE1547, 1 HECO, 2 USA(rule21), 5 PR-LUMA, 6 KIUC | 0 240V/120V, 1 208V/120V |
  | clear | 3 SouthAfrica, 4 General, 7-31 (the rest) | 3 230V, 4 200V/100V |

  Grid type 2 (`240V`) is accepted with neither. The emulator boots with the flag clear. A US 18kPV would normally have it
  set; reading HR 1 on a unit would confirm this.
- **Writing HR 205 = 0 also sets the EPS voltage (HR 90) to 240.**
- **HR 206 needs peak-shaving enabled.** The handler accepts a value ≤ 255 only while HR 179 bit 7
  (`Grid peak-shaving`) is set; otherwise every write gets an exception. So enable peak-shaving first, then write the power
  limits. Standby (HR 21 bit 9) makes no difference. The SOC, voltage and window registers are writable either way.
- **HR 221** accepts 101-255 with the defaults (start SOC 100, end 255). Whether 255 means "off" isn't settled.

### Why these ratings (18kPV)

The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with
the same label counts as manual agreement even when the text skips it.

| field | basis |
|---|---|
| HR 201 | **high:** LCD in 0.1 V + 18kPV manual p.48 `Stop PV Charge Priority Volt(V)` and its figure |
| HR 202 | **high:** LCD + 18kPV manual p.48 figure and p.58 (forced discharge, `Stop Discharge Volt`) |
| HR 203 | **high:** LCD drop-down with its 32 values + 18kPV manual p.31, p.50 figure |
| HR 204 | **high:** LCD `Lead capacity(Ah)` + 18kPV manual p.50 (lead-acid capacity) and its figure |
| HR 205 | **high:** LCD with its 5 values + 18kPV manual p.31, p.50 figure |
| HR 206 | **high:** LCD `Power1(kW)` + 18kPV manual p.55 `Grid Peak-Shaving Power(kW)`, p.49 figure |
| HR 207, 208, 218, 219 | **high:** LCD `Start SOC1/2(%)`, `Start Volt1/2(V)` + 18kPV manual p.55 (`Start Peak-Shaving SOC 1/2`, `Volt 1/2`), p.49 figure |
| HR 209-212 | **high:** LCD `Time1` / `Time2` start and end + 18kPV manual p.55 `T1/T2 Start`, `T1/T2 End`, p.49 figure |
| HR 213-217 | **high:** LCD Discharge › Smart load + 18kPV manual p.49 Discharge-page figure, same labels and units. The manual's text is silent |
| HR 220-223 | **high:** LCD Charge › AC couple + 18kPV manual p.29 (AC-couple start/end SOC and voltage), p.49 figure |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | V | 0.1 | 1 | no | low (user override) | Modbus 400-595 (595) |
| HR 202 | ForcedDischgStopVolt | — | — | — | no | n/a (not served) | — |
| HR 203 | GridRegulation | — | — | — | no | n/a (not served) | — |
| HR 204 | BatCapacityMirror | Ah | 1 | 0 | yes | high | Modbus 1-65535 (150) |
| HR 205 | GridType | — | — | — | no | n/a (not served) | — |
| HR 206 | PeakShavingPower1 | — | — | — | no | n/a (not served) | — |
| HR 207 | PeakShavingStartSOC1 | — | — | — | no | n/a (not served) | — |
| HR 208 | PeakShavingStartVolt1 | — | — | — | no | n/a (not served) | — |
| HR 209 b0-7 | PeakShavingT1StartHour | — | — | — | no | n/a (not served) | — |
| HR 209 b8-15 | PeakShavingT1StartMinute | — | — | — | no | n/a (not served) | — |
| HR 210 b0-7 | PeakShavingT1EndHour | — | — | — | no | n/a (not served) | — |
| HR 210 b8-15 | PeakShavingT1EndMinute | — | — | — | no | n/a (not served) | — |
| HR 211 b0-7 | PeakShavingT2StartHour | — | — | — | no | n/a (not served) | — |
| HR 211 b8-15 | PeakShavingT2StartMinute | — | — | — | no | n/a (not served) | — |
| HR 212 b0-7 | PeakShavingT2EndHour | — | — | — | no | n/a (not served) | — |
| HR 212 b8-15 | PeakShavingT2EndMinute | — | — | — | no | n/a (not served) | — |
| HR 213 | SmartLoadStartVolt | V | 0.1 | 1 | no | high | manual 400-590; Modbus 420-590; follows HR 214 (540) |
| HR 214 | SmartLoadEndVolt | V | 0.1 | 1 | no | high | manual 400-590; Modbus 400-570; follows HR 213 (480) |
| HR 215 | SmartLoadStartSOC | % | 1 | 0 | no | high | manual 0-100; Modbus 5-100; follows HR 216 (90) |
| HR 216 | SmartLoadEndSOC | % | 1 | 0 | no | high | manual 0-100; Modbus 0-95; follows HR 215 (60) |
| HR 217 | SmartLoadStartPVPower | kW | 0.1 | 1 | no | high | manual 0-255; Modbus 0-255 (5) |
| HR 218 | PeakShavingStartSOC2 | — | — | — | no | n/a (not served) | — |
| HR 219 | PeakShavingStartVolt2 | — | — | — | no | n/a (not served) | — |
| HR 220 | ACCoupleStartSOC | % | 1 | 0 | no | high | manual 0-101; Modbus 0-101; follows HR 221 (50) |
| HR 221 | ACCoupleEndSOC | % | 1 | 0 | no | high | manual 0-101; Modbus 0-101; follows HR 220 (90) |
| HR 222 | ACCoupleStartVolt | V | 0.1 | 1 | no | high | manual 400-590; Modbus 400-590; follows HR 223 (500) |
| HR 223 | ACCoupleEndVolt | V | 0.1 | 1 | no | high | manual 400-590; Modbus 400-590; follows HR 222 (540) |
| HR 199-200 | — | — | — | — | no | n/a (not served) | — |

### Where each register lives (6000XP)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 201 | u32 `0x20006924` low half | silent |
| HR 204 | u16 `0x2000641c` raw, the same RAM as HR 147 | p.40 setting 3 asks for the battery capacity in Ah |
| HR 213 | u16 `0x200063f2` raw | p.50 setting 31 smart load on voltage 40-59 V, default 54 V |
| HR 214 | u16 `0x200063f4` raw | p.50 setting 31 smart load off voltage 40-59 V, default 48 V |
| HR 215 | byte `0x200063f6` raw | p.50 setting 31 smart load on SOC 0-100 %, default 90 % |
| HR 216 | byte `0x200063f7` raw | p.50 setting 31 smart load off SOC 0-100 %, default 60 % |
| HR 217 | byte `0x200063f8` raw | p.50 setting 31 PV power 0-25.5 kW (0.1 kW steps implied), default printed `.05kW` |
| HR 220 | byte `0x200063fe` raw | p.51 setting 32 AC couple start SOC 0-101 %, default 50 % |
| HR 221 | byte `0x200063ff` raw | p.52 setting 32 AC couple end SOC 0-101 %, default 90 % |
| HR 222 | u16 `0x200063fa` raw | p.51 setting 32 AC couple start voltage 40-59 V, default 50 V |
| HR 223 | u16 `0x200063fc` raw | p.52 setting 32 AC couple end voltage 40-59 V, default 54 V |

**Not served** (constant 0, no RAM read): HR 202, 203, 205-212, 218, 219 and the other 199-200.

The manual's defaults for HR 213-216 and 220-223 equal the emulated ones. HR 217's `.05kW` is a misprint for 0.5 kW: the Lux
SNA-US 6000 manual gives 0-25.5 kW, default 0.5 kW (p.37 setting 31 `Smart Load PV Power`; p.16 web `Start PV Power(kW)`
[0,25.5]).

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 204 | BatCapacityMirror | setting 03, custom-capacity view: seeded 87/456/1234 show `87`/`456`/`1.23` Ah (`tools/seg6k.py capacity`, see [HR 147](HR147_148-battery-capacity.md#6000xp-serving-ccaa-xx12xx)) |

**Writes** (`tools/write6k.py`; the accepted ranges are in the table):

- **Paired limits:** the smart load start must stay 2.0 V or 5 % above the end (HR 213-216), and the AC couple end can't go
  below the start (HR 220-223).
- **Narrower than the manual:** it prints 40-59 V and 0-100 % (smart load) or 0-101 % (AC couple) without the paired limits.
- **HR 204** has no upper limit.

### Why these ratings (6000XP)

Only HR 204 is traced on the LCD.

| field | basis |
|---|---|
| HR 201 | **low by user override: never publish** ([overrides](provenance.md#user-overrides)). **Evidence alone: low:** Monitor Center Overview p.23 `PV Charge Priority Stop Volt (V)` + firmware bounds: writes accept 40.0-59.5 V. No LCD field, 6000XP manual silent. The Modbus PDF has no row past HR 198, so the bounds have nothing to agree with, and the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) doesn't lift a low |
| HR 202, 203, 205-212, 218, 219, other 199-200 | **n/a (not served):** constant 0 on ccaa-xx12xx |
| HR 204 | **high:** LCD trace (setting 03) + 6000XP manual p.40 setting 3 |
| HR 213-216 | **high:** 6000XP manual p.50 setting 31 + Monitor Center Overview p.26, p.40 `Smart Load Start SOC (%) / Volt (V)`, `Smart Load Stop SOC (%) / Volt (V)` |
| HR 217 | **high:** 6000XP manual p.50 setting 31 + Monitor Center Overview p.26, p.40 `Start PV Power (kW)` |
| HR 220-223 | **high:** 6000XP manual p.51-52 setting 32 + Monitor Center Overview p.26, p.39 `AC Couple Start Volt(V)/SOC (%)`, `AC Couple Stop Volt(V)/SOC (%)` |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | V | 0.1 | 1 | no | low name, medium unit | Modbus 800-1180 (1050) |
| HR 202 | ForcedDischgStopVolt | V | 0.1 | 1 | no | low name, medium unit | Modbus 750-1180 (750) |
| HR 203 | GridRegulation | enum | — | — | no | low | Modbus 3-4, 7-65535 (0) |
| HR 204 | BatCapacityMirror | Ah | 1 | 0 | no | low | Modbus 50-5000 (0) |
| HR 205 | GridType | enum | — | — | no | low | Modbus 3-4 (0) |
| HR 206 | PeakShavingPower1 | kW | 0.1 | 1 | no | medium | Modbus 0-255 (0) |
| HR 207 | PeakShavingStartSOC1 | % | 1 | 0 | no | medium | Modbus 1-100; follows HR 105 (50) |
| HR 208 | PeakShavingStartVolt1 | V | 0.1 | 1 | no | medium | Modbus 751-1180; follows HR 169 (1000) |
| HR 209 b0-7 | PeakShavingT1StartHour | h | 1 | 0 | no | medium | Modbus 0-23 (0) |
| HR 209 b8-15 | PeakShavingT1StartMinute | min | 1 | 0 | no | medium | Modbus 0-59 (0) |
| HR 210 b0-7 | PeakShavingT1EndHour | h | 1 | 0 | no | medium | Modbus 0-23 (0) |
| HR 210 b8-15 | PeakShavingT1EndMinute | min | 1 | 0 | no | medium | Modbus 0-59 (0) |
| HR 211 b0-7 | PeakShavingT2StartHour | h | 1 | 0 | no | medium | Modbus 0-23 (0) |
| HR 211 b8-15 | PeakShavingT2StartMinute | min | 1 | 0 | no | medium | Modbus 0-59 (0) |
| HR 212 b0-7 | PeakShavingT2EndHour | h | 1 | 0 | no | medium | Modbus 0-23 (0) |
| HR 212 b8-15 | PeakShavingT2EndMinute | min | 1 | 0 | no | medium | Modbus 0-59 (0) |
| HR 213 | SmartLoadStartVolt | V | 0.1 | 1 | no | low name, medium unit | Modbus 800-1180; follows HR 214 (1000) |
| HR 214 | SmartLoadEndVolt | V | 0.1 | 1 | no | low name, medium unit | Modbus 750-1130; follows HR 213 (800) |
| HR 215 | SmartLoadStartSOC | % | 1 | 0 | no | medium | Modbus 5-100; follows HR 216 (90) |
| HR 216 | SmartLoadEndSOC | % | 1 | 0 | no | medium | Modbus 0-95; follows HR 215 (60) |
| HR 217 | SmartLoadStartPVPower | kW | 0.1 | 1 | no | medium | Modbus 0-255 (5) |
| HR 218 | PeakShavingStartSOC2 | % | 1 | 0 | no | medium | Modbus 0-100; follows HR 105 (50) |
| HR 219 | PeakShavingStartVolt2 | V | 0.1 | 1 | no | medium | Modbus 751-1180; follows HR 169 (1000) |
| HR 220 | ACCoupleStartSOC | % | 1 | 0 | no | medium | Modbus 0-100 (100) |
| HR 221 | ACCoupleEndSOC | % | 1 | 0 | no | medium | Modbus 1-255; follows HR 220 (255) |
| HR 222 | ACCoupleStartVolt | V | 0.1 | 1 | no | low name, medium unit | Modbus 750-1130; follows HR 223 (750) |
| HR 223 | ACCoupleEndVolt | V | 0.1 | 1 | no | low name, medium unit | Modbus 800-1180; follows HR 222 (1180) |
| HR 199-200 | — | — | — | — | no | — | — |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 201 | `0x2000d68c` u16 |
| HR 202 | `0x2000d694` u16 |
| HR 203 | `0x2000d62b` u8 |
| HR 204 | `0x2000d616` u16 |
| HR 205 | `0x2000d625` u8 |
| HR 206 | `0x2000d68a` u8 |
| HR 207 | `0x2000d6a4` u8 |
| HR 208 | `0x2000d6a2` u16 |
| HR 209 | `0x2000d6a6` u8, `0x2000d6a5` u8 |
| HR 210 | `0x2000d6a8` u8, `0x2000d6a7` u8 |
| HR 211 | `0x2000d6aa` u8, `0x2000d6a9` u8 |
| HR 212 | `0x2000d6ac` u8, `0x2000d6ab` u8 |
| HR 213 | `0x2000d6b0` u16 |
| HR 214 | `0x2000d6b2` u16 |
| HR 215 | `0x2000d6ad` u8 |
| HR 216 | `0x2000d6ae` u8 |
| HR 217 | `0x2000d6af` u8 |
| HR 218 | `0x2000d6bc` u8 |
| HR 219 | `0x2000d6ba` u16 |
| HR 220 | `0x2000d6b8` u8 |
| HR 221 | `0x2000d6b9` u8 |
| HR 222 | `0x2000d6b4` u16 |
| HR 223 | `0x2000d6b6` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 201 | **low name, medium unit:** the name comes from our work on other models, and no XR 60 document gives it. The firmware does read it in the PV-first routine, which gives the 0.1 V scale |
| HR 202 | **low name, medium unit:** the name comes from our work on other models, and no XR 60 document gives it. The firmware does read it in the forced-discharge routine, which gives the 0.1 V scale |
| HR 203 | **low:** the name comes from our work on other models, and no XR 60 document gives it. Black-box: a write reloads the grid-protection registers (HR 23-58 and more), which fits |
| HR 204 | **low:** the name comes from our work on other models, and no XR 60 document gives it. It reaches the DSP, which uses it in a battery capacity calculation (📖); not run |
| HR 209, HR 210, HR 211, HR 212 | **medium:** black-box on the ARM (`tools/xr60_trace.py armonly`): peak shaving runs inside these two windows, end time excluded. The manual's Peak Limit block has a start and end time |
| HR 205 | **low:** the name comes from our work on other models, and no XR 60 document gives it. The DSP takes different voltage thresholds from it (📖), and writing 4 changes HR 90, which fits |
| HR 206 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py peak`): in 0.1 kW, the grid import to stay under in window 1. The battery starts discharging 200 W below it, and charging is cut to keep import 400 W below it. The meaning fits the manual's Peak Limit block. Writes are refused until HR 179 bit 7 is set |
| HR 207, HR 218 | **medium:** black-box on the ARM (`tools/xr60_trace.py armonly`): peak shaving starts at or below this SOC and stops 5 points above it, in window 1 and window 2. The manual's Peak Limit block has a SOC threshold |
| HR 208, HR 219 | **medium:** black-box on the ARM (`tools/xr60_trace.py armonly`): with HR 179 bit 10 set, peak shaving starts at or below this battery voltage and stops 2.0 V above it, in window 1 and window 2 |
| HR 213, HR 214 | **low name, medium unit:** the name comes from our work on other models, and no XR 60 document gives it. The firmware does compare it with the battery voltage in the smart-load routine, which gives the 0.1 V scale |
| HR 215, HR 216 | **medium:** black-box (`tools/xr60_trace.py settings`): the smart load goes on at the start SOC and off at the end SOC. The manual names both |
| HR 217 | **medium:** black-box (`tools/xr60_trace.py settings`): the smart load also needs this much PV power, and 12 means 1200 W, so the scale is 0.1 kW. The manual names the setting |
| HR 220, HR 221 | **medium:** black-box (`tools/xr60_trace.py settings`): AC couple goes on at or below the start SOC and off at the end SOC, which is how the manual describes the Existing PV Link |
| HR 222, HR 223 | **low name, medium unit:** the name comes from our work on other models, and no XR 60 document gives it. The firmware does compare it with the battery voltage in the AC-couple routine, which gives the 0.1 V scale |
| HR 199-200 | not assessed: outside the factory register range |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | — | — | — | no | n/a (inherited) | Modbus 480-590 (0) |
| HR 202 | ForcedDischgStopVolt | — | — | — | no | n/a (inherited) | Modbus 400-560 (0) |
| HR 203 | GridRegulation | enum | — | — | no | low | Modbus 0-2, 5-6 (0) |
| HR 204 | BatCapacityMirror | — | — | — | no | n/a (inherited) | Modbus 50-850 (0) |
| HR 205 | GridType | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 206 | PeakShavingPower1 | — | — | — | no | n/a (inherited) | (0) |
| HR 207 | PeakShavingStartSOC1 | — | — | — | no | n/a (inherited) | Modbus 11-100 (0) |
| HR 208 | PeakShavingStartVolt1 | — | — | — | no | n/a (inherited) | Modbus 400-590 (0) |
| HR 209 b0-7 | PeakShavingT1StartHour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 209 b8-15 | PeakShavingT1StartMinute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 210 b0-7 | PeakShavingT1EndHour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 210 b8-15 | PeakShavingT1EndMinute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 211 b0-7 | PeakShavingT2StartHour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 211 b8-15 | PeakShavingT2StartMinute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 212 b0-7 | PeakShavingT2EndHour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 212 b8-15 | PeakShavingT2EndMinute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 213 | SmartLoadStartVolt | — | — | — | no | n/a (inherited) | Modbus 400-590 (0) |
| HR 214 | SmartLoadEndVolt | — | — | — | no | n/a (inherited) | (0) |
| HR 215 | SmartLoadStartSOC | — | — | — | no | n/a (inherited) | Modbus 5-100 (0) |
| HR 216 | SmartLoadEndSOC | — | — | — | no | n/a (inherited) | (0) |
| HR 217 | SmartLoadStartPVPower | — | — | — | no | n/a (inherited) | Modbus 0-255 (0) |
| HR 218 | PeakShavingStartSOC2 | — | — | — | no | n/a (inherited) | Modbus 11-100 (0) |
| HR 219 | PeakShavingStartVolt2 | — | — | — | no | n/a (inherited) | Modbus 400-590 (0) |
| HR 220 | ACCoupleStartSOC | — | — | — | no | n/a (inherited) | (0) |
| HR 221 | ACCoupleEndSOC | — | — | — | no | n/a (inherited) | Modbus 0-100 (0) |
| HR 222 | ACCoupleStartVolt | — | — | — | no | n/a (inherited) | (0) |
| HR 223 | ACCoupleEndVolt | — | — | — | no | n/a (inherited) | Modbus 0-590 (0) |
| HR 199-200 | — | — | — | — | no | n/a (not served) | — |

- ⚠️ **HR 203 and HR 205 are live, and a write changes the grid protection.** Each reloads HR 25-62 from a built-in table: HR 203 picks the grid standard (it also changes HR 0), and HR 205 picks 240 V (0) or 208 V (1). In emulation HR 205 = 1 moved the level-1 low limit from 211.2 to 183.0 V.
- ⚠️ **Any accepted write to HR 203 also restarts the unit**, even with the value it already had ([HR 320](GB-HR224_322-smart-ports.md)).
- **The rest do nothing.** Among them are the inverters' own AC-couple and smart-load thresholds; the GridBOSS has its own set in [HR 230-317](GB-HR224_322-smart-ports.md).

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 203, HR 205 | **low:** the effect was run in emulation, but the names come from the 18kPV screen. The Modbus PDF and the GridBOSS manual don't have them, so the Monitor Center Overview's `Grid Type` has no medium to raise |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 199-223 (all) | Modbus PDF p.26 | — | holding table ends at HR 198 (`MaxGenChgBatCurr`); no row for any register here |
| HR 201 PVChgFirstStopVolt | 12000XP HMI | `PVChg First Stop Volt:` Application p2 | editable, 0.1 V |
|  | 18kPV LCD | `Stop charge first Volt(V)` Charge › Charge first (PV) (p26, p33) | editable, 0.1 V |
|  | 18kPV manual p.48 (+ p.48 figure) | `Stop PV Charge Priority Volt(V)` | battery voltage that is the target for PV charge priority |
|  | 18kPV LCD Menu Map PDF p.10, p.17 | `Stop Charge first SOC(%)/Volt(V)` | threshold where PV charging of the battery stops |
|  | Lux LXP-LB-US 12K manual p.35 (18kPV) | `Charge first Volt(V)` | target battery voltage for PV charge first |
|  | Monitor Center Overview p.23, p.34 | `PV Charge Priority Stop Volt (V)`; `PV Charge Priority Stop SOC(%)/Volt` | charge-first mode ends when the battery reaches this voltage |
|  | Monitor Center: 18kPV manual v2.4.2 p.45, p.51 (Installer Settings) | `PV Charge Priority Stop SOC (%)/Volt (V)` | battery charging stops once SOC or voltage goes past the limit |
| HR 202 ForcedDischgStopVolt | 18kPV LCD | `Stop discharge Volt(V)` Discharge › Forced discharge (p22, p30) | editable, 0.1 V |
|  | 18kPV manual p.48, p.58 (+ p.48 figure) | `Stop discharge` (p.48); `Stop Discharge Volt(V)` (p.58, Working Mode section) | forced discharge runs until the battery reaches this voltage |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Stop Discharge SOC(%)/Volt(V)` | thresholds that end forced discharge |
|  | Lux LXP-LB-US 12K manual p.36 (18kPV) | `Stop discharge` | forced discharge stops at this SOC or voltage |
|  | Monitor Center Overview p.25, p.35 | `Stop Discharge SOC(%)/Volt(V)`; `Stop Discharge SOC(%)/Volt` | forced discharge stops when the battery falls to the set point |
|  | Monitor Center: 18kPV manual v2.4.2 p.46 | `Stop Discharge SOC(%)/Volt(V)` | same |
| HR 203 GridRegulation | 18kPV LCD | `Grid regulation` drop-down, Advanced (p43-p45) | 32 options, 0 `UL1741&IEEE1547` … 31 `Regulation6` |
|  | 18kPV manual p.31, p.50 (+ p.50 figure) | `Grid Regulation` (p.50) | p.31: choose grid type and regulation on the Advanced page and keep them consistent; p.50: pick the grid safety standard |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Grid Regulation` | selects the grid regulation |
|  | Lux LXP-LB-US 12K manual p.14 (18kPV) | `Grid type and regulation selection` | US standards it passed (IEEE 1547, Rule 21, HECO 14H), chosen on the Advanced page |
|  | Monitor Center Overview p.22, p.40 | `Grid Regulation` | select the grid safety regulation |
|  | Monitor Center: 18kPV manual v2.4.2 p.49 | `Grid Regulation` | same |
| HR 204 BatCapacityMirror | 12000XP HMI | `Lead-acid Capacity:` Common p1 (writes it, as HR 147); `BatCapacity` Data › Battery p2 (renders it) | battery capacity |
|  | 12000XP manual p.66 (§16, Monitor Center chapter) | `Lead-acid Capacity` | total capacity of a lead-acid bank; no unit |
|  | 18kPV LCD | `Lead capacity(Ah)` Advanced (p43-p45) | editable, Ah |
|  | 18kPV manual p.50 (+ p.50 figure) | `Battery type` | with lead-acid selected, enter the battery capacity |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Lead Capacity (Ah)` | capacity of the lead-acid battery |
|  | 6000XP LCD | setting 03 custom-capacity view | shows the value in Ah (`87`/`456`/`1.23`) |
|  | 6000XP manual p.40 setting 3 | `Battery Capacity (Ah)` | step 2 of lead-acid setup: enter the capacity |
|  | Lux LXP-LB-US 12K manual p.36 (18kPV) | `Battery type` | with lead-acid selected, enter the capacity |
|  | Monitor Center Overview p.19, p.37 | `Battery Type` | for batteries without communications, choose a battery capacity |
|  | Monitor Center: 18kPV manual v2.4.2 p.47; 6000XP manual v1.1.7 p.20, v1.6.3 p.27 | `Lead-acid Capacity` | total capacity of the lead-acid bank |
| HR 205 GridType | 18kPV LCD | `Grid type`, Advanced (p43-p45) | 0 `240V/120V`, 1 `208V/120V`, 2 `240V`, 3 `230V`, 4 `200V/100V` |
|  | 18kPV manual p.31, p.50 (+ p.50 figure) | `Grid type` (p.50) | 240/120 V or 220/208 (p.50) |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Grid Type` | split phase 240/120 VAC, three phase, etc. |
|  | Lux LXP-LB-US 12K manual p.14, p.36 (18kPV) | `Grid type` | 240/120 V or 208/120 V |
|  | Monitor Center Overview p.22, p.40 | `Grid Type` | pick the grid type, e.g. split phase 240/120 or 208/120 V |
|  | Monitor Center: 18kPV manual v2.4.2 p.49 | `Grid Type` | same |
| HR 206 PeakShavingPower1 | 18kPV LCD | `Power1(kW)` Discharge › Grid peak-shaving (p52, p53) | editable, 0.1 kW |
|  | 18kPV manual p.49 (+ p.49 figure), p.55 | `Grid peak-shaving Power(kW)` (p.49); `Grid Peak-Shaving Power(kW)/Grid Peak-Shaving Power2(kW)` (p.55, Working Mode section) | most power the inverter may draw from the grid |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Peak-Shaving Power (kW)` | the same limit |
|  | Lux LXP-LB-US 12K manual p.32 (18kPV) | `Grid peak-shaving power(kW)` | max grid draw; must be set above 0.2 kW |
|  | Monitor Center Overview p.25, p.32 | `Grid Peak-Shaving Power 1-2(kW)`; `Grid Peak-Shaving Power(kW)/Grid Peak-Shaving Power2(kW)` | the maximum power drawn from the grid |
|  | Monitor Center: 18kPV manual v2.4.2 p.53 | `Grid Peak-Shaving Power(kW)` | same |
| HR 207 / HR 218 PeakShavingStartSOC1/2 | 18kPV LCD | `Start SOC1(%)` / `Start SOC2(%)` (p52, p53) | editable, 1 % |
|  | 18kPV manual p.49, p.55 | `Grid peak-shaving Start SOC/Volt` (p.49); `Start Peak-Shaving SOC 1(%)/Start Peak-Shaving SOC 2(%)` (p.55) | SOC at which peak-shaving starts |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Start SOC1/Volt1`; `Start SOC2/Volt2` | set 1 = where peak-shaving starts; set 2 = where it **stops**, above set 1 + 5 % |
|  | Monitor Center Overview p.25, p.32 | `Start Peak-Shaving Volt(V)/SOC(%) 1-2`; `Start Peak-Shaving SOC 1(%)/Start Peak-Shaving SOC 2(%)` | the start point of peak-shaving (one per set) |
|  | Monitor Center: 18kPV manual v2.4.2 p.53 | `Start Peak-Shaving Volt/SOC 1(V)`; `Start Peak-Shaving Volt/SOC 2(V)` | set 1 starts peak-shaving, set 2 stops it |
| HR 208 / HR 219 PeakShavingStartVolt1/2 | 18kPV LCD | `Start Volt1(V)` / `Start Volt2(V)` (p52, p53) | editable, 0.1 V |
|  | 18kPV manual p.49, p.55 | `Grid peak-shaving Start SOC/Volt` (p.49); `Start Peak-Shaving Volt 1(V)/Start Peak-Shaving Volt 2(V)` (p.55) | battery voltage at which peak-shaving starts |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Start SOC1/Volt1`; `Start SOC2/Volt2` | as for HR 207/218 |
|  | Monitor Center Overview p.25, p.32 | `Start Peak-Shaving Volt(V)/SOC(%) 1-2`; `Start Peak-Shaving Volt 1(V)/Start Peak-Shaving Volt 2(V)` | as for HR 207/218 |
|  | Monitor Center: 18kPV manual v2.4.2 p.53 | `Start Peak-Shaving Volt/SOC 1(V)`; `Start Peak-Shaving Volt/SOC 2(V)` | as for HR 207/218 |
| HR 209-212 PeakShavingT1/T2 Start/End | 18kPV LCD | `Time1` start/end, `Time2` start/end (p52, p53) | hh:mm |
|  | 18kPV manual p.55 (+ p.49 figure) | `T1/T2 Start`; `T1/T2 End` | the two peak-shaving time windows |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Peak-Shaving Start Time1-2`; `Peak-Shaving End Time1-2` | when grid charging is halted / resumes |
|  | Monitor Center Overview p.26, p.32 | `Peak-Shaving Start Time 1-2`, `Peak-Shaving End Time 1-2`; `T1/T2 Start/End` | time of day grid charging is halted, and when it resumes |
|  | Monitor Center: 18kPV manual v2.4.2 p.53 | `Peak-Shaving Start Time 1-2`; `Peak-Shaving End Time 1-2` | same |
| HR 213 / HR 215 SmartLoadStartVolt / SOC | 12000XP HMI | `Smart Load Start Volt:` (Volt mode) / `Smart Load Start SOC:` (SOC mode), DisCharge p2 | 0.1 V / 1 % |
|  | 12000XP manual p.58 (Fig 14.25) | `Smart Load Start Volt` (54V); `Smart Load Start SOC` (90%) | the point where smart load turns on |
|  | 18kPV LCD | `Smart load start Volt(V)` / `Smart load start SOC(%)` Discharge › Smart load (p52, p53) | 0.1 V / 1 % |
|  | 18kPV manual p.49 figure | same labels | figure only; text silent |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Smart Load Start Volt(V)/SOC(%)` | the upper battery threshold that turns the smart load on |
|  | 6000XP manual p.50 setting 31 | `Smart Load On Range` | Volt 40-59 V (default 54 V), SOC 0-100 % (default 90 %) |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (2)` | voltage / SOC at which smart load takes effect |
|  | Lux LXP-LB-US 12K manual p.32 (18kPV) | `Smart load start SOC` | worked example: on at 90 % |
|  | Lux SNA-US 6000 manual p.16, p.37 (6000XP) | `Smart Load Start SOC(%)`, `Smart Load Start Volt(V)` (p.16 web); `Smart Load On Volt/Soc` (p.37 setting 31) | VOL 40-59 V (54 V), SOC 0-100 % (90 %) |
|  | Monitor Center Overview p.26, p.40 | `Smart Load Start SOC (%) / Volt (V)` | the high battery limit that turns smart load on |
|  | Monitor Center: 12000XP manual §16.4 p.71; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.26, p.31 | `Smart Load Start Volt(V)`, `Smart Load Start SOC(%)` (12000XP); `Smart Load Start SOC (%) / Volt (V)` (18kPV, 6000XP) | same |
| HR 214 / HR 216 SmartLoadEndVolt / SOC | 12000XP HMI | `Smart Load End Volt:` / `Smart Load End SOC:` DisCharge p2 | 0.1 V / 1 % |
|  | 12000XP manual p.58 (Fig 14.25) | `Smart Load End Volt` (48V); `Smart Load End SOC` (60%) | the point where smart load turns off |
|  | 18kPV LCD | `Smart load end Volt(V)` / `Smart load end SOC(%)` (p52, p53) | 0.1 V / 1 % |
|  | 18kPV manual p.49 figure | same labels | figure only |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Smart Load End Volt(V)/SOC(%)` | the lower battery threshold that turns it off |
|  | 6000XP manual p.50 setting 31 | `Smart Load Off Range` | Volt 40-59 V (default 48 V), SOC 0-100 % (default 60 %) |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (2)` | smart load end voltage / SOC |
|  | Lux LXP-LB-US 12K manual p.32 (18kPV) | `Smart load end SOC` | worked example: off below 85 % |
|  | Lux SNA-US 6000 manual p.16, p.38 (6000XP) | `Smart Load End SOC(%)`, `Smart Load End Volt(V)` (p.16); `Smart Load Off Volt/Soc` (p.38) | VOL 40-59 V (48 V), SOC 0-100 % (60 %) |
|  | Monitor Center Overview p.26, p.40 | `Smart Load Stop SOC (%) / Volt (V)` | the low battery limit that turns smart load off |
|  | Monitor Center: 12000XP manual §16.4 p.71; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.26, p.31 | `Smart Load End Volt(V)`, `Smart Load End SOC(%)` (12000XP); `Smart Load Stop SOC (%) / Volt (V)` (18kPV, 6000XP) | same |
| HR 217 SmartLoadStartPVPower | 12000XP HMI | `Start PV Power:` DisCharge p2 | 0.1 kW (`0.5kW` at boot) |
|  | 12000XP manual p.58 (Fig 14.25) | `Start PV Power` (0.5kW) | smart load acts once PV power is above this |
|  | 18kPV LCD | `Start PV power (kW)` (p52, p53) | 0.1 kW |
|  | 18kPV manual p.49 figure | same label | figure only |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Start PV Power (kW)` | the least PV power for smart load to run |
|  | 6000XP manual p.50 setting 31 | `PV Power Range` | 0-25.5 kW, default printed `.05kW` |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (2)` | smart load acts once PV is above the value |
|  | Lux LXP-LB-US 12K manual p.32 (18kPV) | `Start PV power` | example 300 W: on above it, off below it |
|  | Lux SNA-US 6000 manual p.16, p.37 (6000XP) | `Start PV Power(kW)` [0,25.5]; `Smart Load PV Power` | 0-25.5 kW, default 0.5 kW |
|  | Monitor Center Overview p.26, p.40 | `Start PV Power (kW)` | the least PV power for smart load output |
|  | Monitor Center: 12000XP manual §16.4 p.71; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.26, p.31 | `Start PV Power(kW)` (12000XP); `Start PV Power (kW)` | same |
| HR 220 / HR 222 ACCoupleStartSOC / Volt | 12000XP HMI | `AC Couple Start SOC:` (SOC mode) / `AC Couple Start Volt:` (Volt mode), DisCharge p3 | 1 % / 0.1 V |
|  | 12000XP manual p.59 (Fig 14.28) | `AC Couple Start SOC` (50%); `AC Couple Start Volt` (50.0V) | start point for AC coupling |
|  | 18kPV LCD | `Start SOC(%)` / `Start Volt(V)` Charge › AC couple (p50, p51) | 1 % / 0.1 V |
|  | 18kPV manual p.29 (+ p.49 figure) | `Start SOC/Voltage (%/V)` | where the AC-coupled inverters turn on when off-grid (50-70 % suggested) |
|  | 18kPV LCD Menu Map PDF p.10, p.17 | `Start SOC(%)`; `Start Volt(V)` (under `AC Couple`) | threshold at which AC-coupled power starts charging the battery off-grid |
|  | 6000XP manual p.24, p.51 setting 32 | `Start SOC/Voltage (%/V)` (p.24); `AC Couple Start Range` (p.51) | Volt 40-59 V (50 V), SOC 0-101 % (50 %) |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (3)` | start SOC and start voltage for AC coupling |
|  | Lux LXP-LB-US 12K manual p.21 (18kPV) | `Start SOC(%)` | where the AC-coupled inverters turn on off-grid |
|  | Lux SNA-US 6000 manual p.16, p.39 (6000XP) | `AC Couple Start SOC(%)`, `AC Couple Start Volt(V)` (p.16); `AC couple Start Volt/Soc` (p.39) | VOL 40-59 V (50 V), SOC 0-101 % (50 %) |
|  | Monitor Center Overview p.26, p.39 | `AC Couple Start Volt(V)/SOC (%)` | AC coupling starts at this voltage / SOC |
|  | Monitor Center: 12000XP manual §16.4 p.70; 18kPV manual v2.4.2 p.46, p.53; 6000XP manual v1.6.3 p.26, p.31 | `AC Couple Start Volt(V)`, `AC Couple Start SOC(%)` (12000XP); `AC Couple Start Volt(V)/SOC (%)` | same |
| HR 221 / HR 223 ACCoupleEndSOC / Volt | 12000XP HMI | `AC Couple End SOC:` / `AC Couple End Volt:` DisCharge p3 | 1 % / 0.1 V |
|  | 12000XP manual p.59 (Fig 14.28) | `AC Couple End SOC` (90%); `AC Couple End Volt` (54.0V) | end point for AC coupling |
|  | 18kPV LCD | `End SOC(%)` / `End Volt(V)` Charge › AC couple (p50, p51) | 1 % / 0.1 V |
|  | 18kPV manual p.29 (+ p.49 figure) | `End SOC/Voltage (%/V)` | where the AC-coupled inverters shut down when off-grid (90 % suggested) |
|  | 18kPV LCD Menu Map PDF p.10, p.17 | `End SOC(%)`; `End Volt(V)` (under `AC Couple`) | threshold at which AC-coupled charging stops off-grid |
|  | 6000XP manual p.25, p.52 setting 32 | `End SOC/Voltage (%/V)` (p.25); `AC Couple End Range` (p.52) | Volt 40-59 V (54 V), SOC 0-101 % (90 %) |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (3)` | cut-off SOC for AC coupling |
|  | Lux LXP-LB-US 12K manual p.21 (18kPV) | `End SOC(%)` | where the AC-coupled inverters shut down off-grid |
|  | Lux SNA-US 6000 manual p.16, p.40 (6000XP) | `AC Couple End SOC(%)`, `AC Couple End Volt(V)` (p.16); `AC couple End Volt/Soc` (p.40) | VOL 40-59 V (54 V), SOC 0-101 % (90 %) |
|  | Monitor Center Overview p.26, p.39 | `AC Couple Stop Volt(V)/SOC (%)` | AC coupling stops at this voltage / SOC |
|  | Monitor Center: 12000XP manual §16.4 p.70-71; 18kPV manual v2.4.2 p.46, p.53; 6000XP manual v1.6.3 p.26, p.31 | `AC Couple End Volt(V)`, `AC Couple End SOC(%)` (12000XP); `AC Couple End Volt(V)/SOC (%)` (p.46, v1.6.3 p.26); `AC Couple Stop Volt(V)/SOC (%)` (p.53, v1.6.3 p.31) | same |
| HR 199-200 | others | — | silent |

| field | our description vs the Monitor Center |
|---|---|
| HR 201 PVChgFirstStopVolt | adds: per-model ranges and the HR 75 partner |
| HR 202 ForcedDischgStopVolt | agrees; adds: 18kPV only, range |
| HR 203 GridRegulation | adds: encoding and the HR 1 bit 3 gate |
| HR 204 BatCapacityMirror | adds: it mirrors HR 147 on two models; the per-model ranges |
| HR 205 GridType | adds: encoding, gate and the HR 90 side-effect |
| HR 206 PeakShavingPower1 | adds: unit, range and the HR 179 b7 write gate |
| HR 207 PeakShavingStartSOC1 | adds: range |
| HR 208 PeakShavingStartVolt1 | adds: range |
| HR 209 PeakShavingT1Start | adds: byte encoding |
| HR 210 PeakShavingT1End | adds: byte encoding |
| HR 211 PeakShavingT2Start | adds: byte encoding |
| HR 212 PeakShavingT2End | adds: byte encoding |
| HR 213 SmartLoadStartVolt | agrees; adds: the ≥ comparison, cross-bound with HR 214, per-model ranges |
| HR 214 SmartLoadEndVolt | agrees; adds: the < comparison and ranges |
| HR 215 SmartLoadStartSOC | agrees; adds: cross-bound and ranges |
| HR 216 SmartLoadEndSOC | agrees; adds: cross-bound and ranges |
| HR 217 SmartLoadStartPVPower | agrees; adds: the strict comparison and off-grid exception |
| HR 218 PeakShavingStartSOC2 | conflicts with the Menu Map / v2.4.2 on start vs stop; not settled |
| HR 219 PeakShavingStartVolt2 | as HR 218 |
| HR 220 ACCoupleStartSOC | agrees; adds: ≤ comparison, off-grid-only engagement, ranges |
| HR 221 ACCoupleEndSOC | agrees; adds: ≥ comparison; the 18kPV's odd 101-255 range |
| HR 222 ACCoupleStartVolt | agrees; adds: ≤ comparison, ranges |
| HR 223 ACCoupleEndVolt | agrees; adds: ≥ comparison and the 18kPV range |

The Monitor Center is silent on: other 199-200.

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

### Trace evidence (12000XP)

- **HMI end:** Settings field table `0x200008d0` (122 entries × 0x1c; label pointer `+8`, value drawer `+0xc`; labels assigned by `sub_0800593e`). Drawers: 48/49 `PVChg First Stop Volt/SOC` `sub_08009ba8`/`sub_08009c04` (`0x2000cdd4` u16 / `>>16 & 0xff`); 61 `Start PV Power` `sub_08009fc2` (`0x2000c8a8`, 0-255); 63-66 Smart Load V/SOC `sub_0800a054`… (`0x2000c8a2/a4/a6/a7`); 68-71 AC Couple `sub_0800a210`/`sub_0800a270`/`sub_0800a2d0`/`sub_0800a326` (`0x2000c8aa/ac/ae/af`).
- <a id="render-checks"></a>**Render checks** (factory HMI in the emulator, RAM seeded after boot):
  - Application p2: `0x2000cdd4 = (88<<16)|567` → `PVChg First Stop Volt:56.7V`, `PVChg First Stop SOC: 88%`.
  - DisCharge p1-p3, **Volt mode** (`0x2000c88f = 0x80`): `0x2000c880 = 0xA0` → `Smart Load Enable ✓`, `Grid Always On ✓`, `AC Couple Enable ☐` (HR 179 b13/b15 set, b11 clear); `0x2000c8a2/a4 = 531/497` → `53.1V`/`49.7V`; `0x2000c8aa/ac = 505/545` → `50.5V`/`54.5V`.
  - DisCharge **SOC mode**: seeded renders did not reach the page in the harness (the route landed on the Other page content three times — a harness gap, see provenance.md › Harness limits). The SOC fields rest on the drawer trace plus the unseeded crawl, which shows exactly the getter's boot values: Smart Load `0.5kW` / `90%` / `60%` (HR 217/215/216), AC Couple `50%` / `90%` (HR 220/221).

### Names and terminology

- **HR 201:** 12000XP HMI `PVChg First Stop Volt`, 18kPV LCD `Stop charge first Volt(V)` and 18kPV manual "Stop PV Charge
  Priority Volt(V)" (p.48) are the same setting, the target battery voltage that ends PV-charge-first.

### Runtime behaviour of the Smart Load / AC Couple thresholds (12000XP, dynamic)

The factory controllers were driven through these thresholds over Modbus (details
in [IR153_235 › controller test](IR153_235-beyond-spec.md#smart-load-port-controllers-vs-the-manual-dynamic-test)).
These are the comparison semantics a reimplementation
needs.

- **Volt vs SOC:** HR 120 DischgCtrlType selects the pair. Use Volt reads the
  battery voltage truncated to 0.1 V; Use SOC reads the BMS SOC, and a BMS that
  is offline clears the latch.
- **HR 213 / 215 (Smart Load start):** on at value **≥** start.
- **HR 214 / 216 (Smart Load end):** off at value **<** end. At exactly the end
  value it stays on.
- **HR 217 (Start PV power):** engaged while ⌊PV / 100 W⌋ > HR 217, checked on
  every pass. With HR 217 = 5 that is 600 W on, 599 W off. The check is skipped
  in Battery off-grid and PV off-grid.
- **HR 222 / 220 (AC Couple start):** on at value **≤** start.
- **HR 223 / 221 (AC Couple end):** off at value **≥** end. The AC Couple
  controller only engages in Battery off-grid, except with HR 21 b15 Export to
  Grid on (on-grid states).
- **No engage delay on the ARM:** a controller engages on the next control pass.

### Conflicts

- **HR 218 and 219, start or stop:** the 18kPV manual p.55 and the Monitor Center Overview call set 2 a second start point;
  the LCD Menu Map and 18kPV manual v2.4.2 say it is where peak-shaving stops. The role isn't traced.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 213, 214, 217, 222, 223** (as controller inputs, Use-Volt mode): [`tests/test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_ac_couple_controller_and_ir153` / `test_smart_load_controller_and_ir232`. SOC-mode thresholds (HR 215, 216, 220, 221) were checked by hand, not in a test.
- The rest of HR 199-223: **no test yet.** None is in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.

## History

- 2026-12, [user override](provenance.md#user-overrides): HR 201 on the 12000XP (high on evidence) and 6000XP is never published. It
  replaces the earlier override that published it on the 6000XP.
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 201 on the 12000XP went from medium to high.
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 201, HR 213, HR 214, HR 215, HR 216, HR 217, HR 220, HR 221, HR 222, HR 223 on the 6000XP went from medium to high.
- 18kPV: an early probe saw every HR 203 / 205 write of a US value refused, because the emulator boots with HR 1 bit 3 clear.
- 2026-12, **corrected:** HR 201 on the 6000XP went from high to low. Its medium rested on "firmware
  bounds + Modbus PDF", but the PDF has no row for it, so the Monitor Center rule had no medium to raise.
- 2026-12: HR 201 on the 6000XP went from low to high by user override.
- The two halves of this block were one file, `HR199_255-beyond-spec.md`, until the GridBOSS smart-port map showed that the numbers
  stop meaning the same thing at HR 224.
- 2026-12: the GridBOSS section was added.
