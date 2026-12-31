# AC couple and smart load

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP IR 77, 232-235; 18kPV IR 77, 153, 232-235, HR 217, 220-223; 6000XP IR 77, 153, 232-235, HR 213-217, 220-223; XR 60 IR 77, HR 213-217, 220-223; GridBOSS IR 153.

**Also on this subject:**

- [function-switches-2](function-switches-2.md): HR 179 b11 AC couple, enable; HR 179 b13 Smart load, enable; HR 179 b15 Smart load always on with the grid
- [gridboss-smart-ports](gridboss-smart-ports.md): HR 230-233 b0-7 Smart load start SOC; HR 230-233 b8-15 Smart load end SOC; HR 234, 236, 238, 240 Smart load start voltage; HR 235, 237, 239, 241 Smart load end voltage; HR 242-245 b0-7 AC couple start SOC; HR 242-245 b8-15 AC couple end SOC; HR 246, 248, 250, 252 AC couple start voltage; HR 247, 249, 251, 253 AC couple end voltage

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 77 b0 | ACInputType | all | AC input source | Which source is on the AC input. Mask the bit: the rest of the word holds other flags. 0 = grid; 1 = generator. **12000XP:** The path from a live generator input isn't traced end to end. | HMI trace |
| IR 77 b1 | ACCoupleFlow | all | AC-couple power present | Set while AC couple is active and its power (IR 153) isn't 0. The name is ours. **18kPV:** More than 135 W from the AC couple, and the settings allow it. Off-grid only while the battery may take it (HR 220-223). **XR 60:** More than about 135 W flows in at the generator port with AC couple on. Not on App 0x07, where it is always 0. | firmware trace |
| IR 77 b2 | ACCoupleActive | all | AC couple active | Whether AC couple is on. The name is ours. **12000XP:** Enabled (HR 179 bit 11) and engaged. **18kPV:** A copy of the enable setting (HR 179 bit 11) only. **6000XP:** Enabled (HR 179 bit 11) and engaged. **XR 60:** A copy of the enable setting (HR 179 bit 11) only. | HMI trace |
| IR 77 b3 | SmartLoadFlow | all | Smart-load power present | Set while Smart Load is active and its power (IR 232) isn't 0. The name is ours. **18kPV:** Always 0 before App 0x20. From then on: the smart load draws more than 135 W. **XR 60:** More than about 135 W flows out with Smart Load on. | firmware trace |
| IR 77 b4 | SmartLoadActive | all | Smart Load active | Whether Smart Load is on. The name is ours. **12000XP:** Enabled (HR 179 bit 13) and engaged. 0 also when the firmware is older than 07xx, which has no Smart Load flags. The rating waits for a test on a real unit. **18kPV:** Always 0 before App 0x20. From then on: a copy of the enable setting (HR 179 bit 13). **6000XP:** Enabled (HR 179 bit 13) and engaged. The rating waits for a test on a real unit. **XR 60:** A copy of the enable setting (HR 179 bit 13) only. | firmware trace |
| IR 77 b5 | StatusBit77_5 | 12000XP, 18kPV (unconfirmed), 6000XP, XR 60 (unconfirmed) | Status bit 5 | Set on every pass of the status routine. Its meaning isn't known. The name is ours. **12000XP:** So the word reads 0x20 at boot. | firmware trace |
| IR 77 b6-15 | StatusBits77_6 | all | Status bits 6-15 | Not traced on any model. The name is ours. | firmware trace |
| IR 153 | Paccouple | all | AC-couple power | Power coming in from an AC-coupled PV inverter. Never negative. The name is ours. **12000XP:** The filtered inbound power of the Smart Load port. 0 unless AC couple is enabled and engaged (IR 77 bit 2). Not checked on a real unit yet. **18kPV:** The GEN port's power, unfiltered, while the AC couple setting is on. Under 135 W it reads 0. Not checked on a real unit yet. From App 0x1E also with AC coupling behind a GridBOSS, from 0x1F also on generator input with HR 179 bit 11 off. **6000XP:** The filtered inbound power of the Smart Load port. 0 unless AC couple is enabled and engaged (IR 77 bit 2). The rating waits for a test on a real unit. **XR 60:** The power flowing in at the generator port with AC couple on, above about 135 W. | firmware trace + HMI render (untraced) |
| IR 232 | Psmart | all | Smart load power | Power out of the port that feeds the smart load. **12000XP:** Filtered. 0 unless Smart Load is engaged (IR 77 bit 4). Never more than the total port output. **6000XP:** Filtered. 0 unless Smart Load is engaged (IR 77 bit 4). Never more than the total port output. The rating waits for a test on a real unit. **XR 60:** The power flowing out of the generator port. It shows with Smart Load off too, so check IR 77 bit 4 first. **18kPV:** Not served. | HMI trace |
| IR 233 | Eaccouple_day | all | AC-couple energy today | Energy from the AC-coupled PV inverter today. The inverter's own sum of Paccouple. The name is ours. **12000XP:** Not checked on a real unit yet. **6000XP:** The rating waits for a test on a real unit. **18kPV:** Not served. **XR 60:** Always 0. | firmware trace (placement only) |
| IR 234/235 | Eaccouple_all | all | AC-couple energy lifetime | Energy from the AC-coupled PV inverter over the unit's life. The inverter's own sum of Paccouple. The name is ours. **12000XP:** Not checked on a real unit yet. **6000XP:** The rating waits for a test on a real unit. **18kPV:** Not served. **XR 60:** Always 0. | firmware trace (placement only) |

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 213 | SmartLoadStartVolt | Smart load start voltage | The smart load goes on at or above this battery voltage, when it goes by voltage. | HMI trace |
| HR 214 | SmartLoadEndVolt | Smart load end voltage | The smart load goes off below this battery voltage, when it goes by voltage. **12000XP:** At exactly this voltage it stays on. **18kPV:** Goes off at the value itself, not only below it. | HMI trace |
| HR 215 | SmartLoadStartSOC | Smart load start SOC | The smart load goes on at or above this SOC, when it goes by SOC. | HMI trace |
| HR 216 | SmartLoadEndSOC | Smart load end SOC | The smart load goes off below this SOC, when it goes by SOC. **12000XP:** At exactly this SOC it stays on. **18kPV:** Goes off at the value itself, not only below it. | HMI trace |
| HR 217 | SmartLoadStartPVPower | Smart load start PV power | The smart load also needs this much PV power. **12000XP:** Stays on while the PV power, in whole steps of 100 W, is above it: 600 W is on and 599 W off at the default. Not checked in Battery or PV off-grid. **6000XP:** The manual prints the default as .05 kW, a misprint. | HMI trace |
| HR 220 | ACCoupleStartSOC | AC couple start SOC | AC coupling goes on at or below this SOC, when it goes by SOC. **12000XP:** Works only in Battery off-grid, unless HR 21 bit 15 (export) is on. The 99 % is the manual's advice; its portal picture shows a range that ends at 80 %. **18kPV:** The factory default is above the manual's range. The 99 % is the newest manual's advice for frequency shifting; an older portal picture ends at 80 %. Before App 0x17: 0-89, default 50. | HMI trace |
| HR 221 | ACCoupleEndSOC | AC couple end SOC | AC coupling goes off at or above this SOC, when it goes by SOC. **12000XP:** 101 means never. **18kPV:** Above 100 the AC coupling never goes off by SOC, so the default 255 means never. Before App 0x17: up to 100, default 90. **6000XP:** 101 means never. | HMI trace |
| HR 222 | ACCoupleStartVolt | AC couple start voltage | AC coupling goes on at or below this battery voltage, when it goes by voltage. **18kPV:** The factory default is 59.5 V. Before App 0x17: default 50.0 V. | HMI trace |
| HR 223 | ACCoupleEndVolt | AC couple end voltage | AC coupling goes off at or above this battery voltage, when it goes by voltage. **18kPV:** A 48 V battery never reaches the default 80.0 V, so it means never. Before App 0x17: default 54.0 V. **XR 60:** The default is 1130 from App 0x08; the update keeps a stored value. | HMI trace |

<!-- End of the generated part. -->

## Behavior

### IR 77 — ACInputType

- ⚠️ **Not on a GridBOSS.** IR 77 there is [the high word of the grid export total](gridboss-energy.md).
- **Mask bit 0 to read the AC source** (0 grid, 1 generator). The Modbus PDF describes a plain 0/1 register, but the word also carries
  status flags and reads `0x20` at boot on the 12000XP.
- **Bit 0 means the same on all three models.**
- **Bit 2 differs.** On the 12000XP it says AC Couple is enabled **and engaged**. On the 18kPV it is a copy of the enable setting
  (HR 179 bit 11). On the 6000XP it means what it does on the 12000XP: enabled **and engaged**.
- **Bits 1 and 3-5 work the same on the 12000XP and 6000XP;** they aren't traced on the 18kPV, and bits 6-15 on no model.
- **12000XP firmware before `07xx` doesn't have the Smart Load flags** and reads 0 here
  ([trace](#older-12000xp-firmware)). A 0 in bit 4 then doesn't mean Smart Load is off.

### HR 213-217, 220-223 — smart load and AC couple thresholds

- **The Modbus PDF's holding table ends at HR 198,** so the field names here are ours, from the HMI and LCD labels, and no
  field can rate very high.
- **Volt / SOC pairs** (HR 213-216, 220-223): HR 120 picks which half of the pair counts (traced on the
  12000XP).
- **The 18kPV's ranges differ for the same field,** most of all AC couple end: with its
  defaults loaded, HR 221 takes only 101-255 and HR 223 only 61.5-80.0 V.

### IR 153, 232-235 — AC couple and smart load power and energy

The Modbus PDF's input table **ends at IR 152** (p.12), so it is silent on every register here. The IR 521-598 block is
in [`diagnostics`](diagnostics.md).

- **AC-couple power (IR 153) means the same on every model, but the port and gate differ:**

  | | 12000XP, 6000XP | 18kPV |
  |---|---|---|
  | port | Smart Load port | GEN port |
  | non-zero while | AC Couple is enabled **and engaged** (IR 77 bit 2) | the `AC couple` setting is on and the power is ≥ 135 W |
  | filter | low-pass | none |
  | in the load equation | **subtracted**: the inverter word already includes it | **added**: `Pinv` doesn't include it |

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 77 b0 | ACInputType | enum | 1 | 0 | yes | high | yes (area 6, pylon / generator icon) |
| IR 77 b1 | ACCoupleFlow | bool | — | — | no | high | no |
| IR 77 b2 | ACCoupleActive | bool | — | — | yes | high | yes (shows the AC-couple block) |
| IR 77 b3 | SmartLoadFlow | bool | — | — | no | low | no |
| IR 77 b4 | SmartLoadActive | bool | — | — | no | high (user override, provisional) | no |
| IR 77 b5 | StatusBit77_5 | bool | — | — | no | low | no |
| IR 77 b6-15 | StatusBits77_6 | bits | — | — | no | low | no |
| IR 153 | Paccouple | W | 1 | 0 | no | high | yes (AC-couple block W, while IR 77 bit 2) |
| IR 232 | Psmart | W | 1 | 0 | yes | high | no |
| IR 233 | Eaccouple_day | kWh | 0.1 | 1 | no | high | no |
| IR 234/235 | Eaccouple_all | kWh | 0.1 | 1 | no | high | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 213 | SmartLoadStartVolt | V | 0.1 | 1 | yes | high | Modbus 420-590; follows HR 214; Monitor Center 400-590; EG4 Connect 480-590 (540) |
| HR 214 | SmartLoadEndVolt | V | 0.1 | 1 | yes | high | Modbus 400-570; follows HR 213; Monitor Center 400-590; EG4 Connect 400-520 (480) |
| HR 215 | SmartLoadStartSOC | % | 1 | 0 | yes | high | Modbus 5-100; follows HR 216; Monitor Center 0-100; EG4 Connect 0-100 (90) |
| HR 216 | SmartLoadEndSOC | % | 1 | 0 | yes | high | Modbus 0-95; follows HR 215; Monitor Center 0-100; EG4 Connect 0-100 (60) |
| HR 217 | SmartLoadStartPVPower | kW | 0.1 | 1 | yes | high | HMI 0-255; Modbus 0-255; Monitor Center 0-255; EG4 Connect 0-120 (5) |
| HR 220 | ACCoupleStartSOC | % | 1 | 0 | yes | high | manual 0-99; Modbus 0-101; follows HR 221; Monitor Center 0-80; EG4 Connect 0-99 (50) |
| HR 221 | ACCoupleEndSOC | % | 1 | 0 | yes | high | manual 0-100; Modbus 0-101; follows HR 220; Monitor Center 0-100; EG4 Connect 0-100 (90) |
| HR 222 | ACCoupleStartVolt | V | 0.1 | 1 | yes | high | manual 400-595; Modbus 400-590; follows HR 223; Monitor Center 400-520; EG4 Connect 400-595 (500) |
| HR 223 | ACCoupleEndVolt | V | 0.1 | 1 | yes | high | manual 420-800; Modbus 400-590; follows HR 222; Monitor Center 400-560; EG4 Connect 420-800 (540) |

<!-- End of the generated part. -->

### IR 77 — ACInputType

> Firmware: `ceaa-07xx`.

#### Where the data comes from

- **Served from:** u16 `0x2000d0e6` (`0x2000d0e4+2`), raw. `sub_0801a678` writes the flags on every pass.
- **Shown as:** no text label. The home overview's area 6 shows a pylon with grid V/F or a generator icon with generator V/F (bit 0), and
  the AC-couple block (bit 2).

| bit | set when | set at |
|---|---|---|
| 0 | the safety-bank status words say generator ([rules](#bit-0-source)) | `0x0801a7ea…0x0801a868` |
| 1 | bit 2 is set and IR 153's slot `0x2000d160` ≠ 0 | `0x0801a8d2` |
| 2 | HR 179 b11 ACCoupleEn (config `0x2000c85c+0x23` bit 11) is on **and** the AC-couple controller `sub_08035724` has engaged (`0x2000d9c8` bit 6) | `0x0801a88a` |
| 3 | bit 4 is set and IR 232's slot `0x2000d164` ≠ 0 | — |
| 4 | HR 179 b13 SmartLoadEn is on **and** Smart Load has engaged (`0x2000d9c8` bit 5) | — |
| 5 | always; this is the `0x20` boot value | `0x0801a922` |

##### Bit 0 source

`BANK+0xbc` bits 29-30 if non-zero (value 1 → grid, 2/3 → generator); otherwise `+0xbc` bit 20 or `+0xb8` bits 5+19 →
grid, `+0xbc` bit 31 or `+0xb8` bits 29+30 → generator. **Still open:** driving bit 0 end-to-end from a live grid/generator input through
USART2.

##### Values seen (emulated)

| state | IR 77 |
|---|---|
| boot, or AC Couple off | `0x20` |
| AC Couple engaged, inbound smart-port power | `0x26` |
| AC Couple engaged, no inbound power | `0x24` |
| Smart Load engaged, outbound power | `0x38` |
| Smart Load engaged, no outbound power | `0x30` |

#### When AC Couple and Smart Load engage

Both controllers were driven through their real thresholds over Modbus
([controller test](#smart-load-port-controllers-vs-the-manual-dynamic-test); full chain under
[IR 153](#ir-153--ac-couple-power)).

| | AC Couple (bit 2) | Smart Load (bit 4) |
|---|---|---|
| on | ≤ HR 222 / HR 220 start | ≥ HR 213 / HR 215 start, and on-grid PV > HR 217 at each pass (bypassed in states `0x40`/`0x80`); or HR 179 b15 Grid Always On while on-grid |
| off | ≥ HR 223 / HR 221 end | below HR 214 / HR 216 end (18kPV: at or below) |
| states | battery off-grid, or on-grid with HR 21 b15 | — |

- HR 120 DischgCtrlType chooses voltage or SOC limits.
- Bit 2 follows on the next control pass; the ARM has no ~5 min delay as the manual (p.43) describes. The engaged state is forwarded as
  IR 597 b2 (`0x2000d810`) in the DSP config push, so any delay would be downstream.
- While bit 2 is set the home screen draws the AC-couple block (`sub_0800bb04`: an AC-coupled-PV icon plus the
  [IR 153](#ir-153--ac-couple-power) value), and `sub_0800b1c8` moves the PV block aside.
- **HR 146 LineMode doesn't affect IR 77:** writing LineMode 0/1/2 leaves it at `0x20` (T27).
- **Our firmware** doesn't fill IR 77 yet. It is one of the T23 "ours-unpopulated IR" set (IR 77, 80, 83, 88, 89, 113, 125, 126).

#### Why these ratings

| field | basis |
|---|---|
| bit 0 | **high:** the rendered HMI proves the encoding, the 12000XP manual p.44 (Table 14.1 / Fig 14.2, area 6) has the same two states, and the Modbus PDF p.10 has the same encoding ("for 12K hybrid"). Not very high, because the manual gives no code |
| bit 1 | **high** (Monitor Center live-data page: one flag, `_12KAcCoupleInverterFlow`, draws the AC-couple inverter with its watts, `acCouplePower`; dynamic firmware trace: set while IR 153 isn't 0) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). No screen or manual shows the bit |
| bit 2 | **high:** rendered HMI AC-couple block + 12000XP manual §13.2 p.43 and p.59 (Fig 14.28, DisCharge p3) agree on what engaged means and when it switches. The differences: no ~5 min delay, the start compare is ≤, and the manual doesn't state the state gates |
| bit 3 | **low:** dynamic firmware trace; no document |
| bit 4 | **high by user override, provisional** (owner decision, 2026-12), pending a real-unit test with a smart load running ([overrides](../provenance.md#user-overrides)). **Evidence alone: medium:** firmware trace + 12000XP manual §13.1 p.43 (on when PV exceeds Start PV and SOC/voltage reaches start, off at the end limit or when PV drops). No screen element shows it |
| bits 5, 6-15 | **low:** bit 5 is set on every pass, meaning unknown; bits 6-15 not traced |
| whole word | **conflict** on its range: see [Conflicts](#conflicts) |

### HR 213-217, 220-223 — smart load and AC couple thresholds

The Modbus ranges were measured in emulation (`tools/hr_write_order.py --model 12k`), and the defaults are the 07 boot values.

#### Where each register lives

| reg | served from | shown as (Settings › tab › page) |
|---|---|---|
| HR 213, 214 | `0x2000c8a2`, `0x2000c8a4` | DisCharge p2 `Smart Load Start Volt:` / `Smart Load End Volt:` (Volt mode), 0.1 V, 1 dp (`53.1V`/`49.7V`) |
| HR 215, 216 | `0x2000c8a6`, `0x2000c8a7` | DisCharge p2 `Smart Load Start SOC:` / `Smart Load End SOC:` (SOC mode), 1 % |
| HR 217 | `0x2000c8a8` | DisCharge p2 `Start PV Power:`, 0.1 kW, 1 dp (raw 5 → `0.5kW`) |
| HR 220, 221 | `0x2000c8ae`, `0x2000c8af` | DisCharge p3 `AC Couple Start SOC:` / `AC Couple End SOC:` (SOC mode), 1 % |
| HR 222, 223 | `0x2000c8aa`, `0x2000c8ac` | DisCharge p3 `AC Couple Start Volt:` / `AC Couple End Volt:` (Volt mode), 0.1 V (`50.5V`/`54.5V`) |

#### What each field does

- **Smart Load and AC Couple thresholds:** the exact on/off comparisons are
  [below, in Evidence](#runtime-behaviour-of-the-smart-load--ac-couple-thresholds-12000xp-dynamic).
- **The HMI editors** keep the same pairs apart: HR 213 from HR 214 + 2.0 V (40.0 V at least) to 59.0 V, HR 215 from HR 216 + 5 to 100 %,
  HR 220 from 0 to HR 221 (101 % at most), and HR 222 from 40.0 V to HR 223 (59.0 V at most).
- **Modbus writes** have the same limits, in [write-order.md](../write-order.md#12000xp-and-6000xp). A SOC of 101 % is accepted for HR 220 and 221.
  No register here is in `wrsem_expected.py` or `SETTINGS_MAP`.

#### Why these ratings (HR 213-217, 220-223)

| field | basis |
|---|---|
| HR 213, 214 | **high, name, unit and default:** HMI in 0.1 V + 12000XP manual p.58 (Fig 14.25), p.71 (54 V / 48 V = boot 540/480) |
| HR 215, 216 | **high, name, unit and default:** drawer trace + the unseeded screen shows the boot values `90%`/`60%`, the 12000XP manual's defaults (p.58, p.71). Not seeded |
| HR 217 | **high:** HMI in 0.1 kW + 12000XP manual p.58, p.71 (0.5 kW) |
| HR 220, 221 | **high, name, unit and default:** drawer trace + the unseeded screen shows the boot values `50%`/`90%`, the 12000XP manual's defaults (p.59, p.70-71). Not seeded |
| HR 222, 223 | **high, name, unit and default:** HMI in 0.1 V + 12000XP manual p.59, p.70-71 (50.0 V / 54.0 V = boot 500/540) |

### IR 153, 232-235 — AC couple and smart load power and energy

#### Where the data comes from (IR 153, 232-235)

| reg | served from | shown as |
|---|---|---|
| IR 153 | u32 `0x2000d160` ÷ 10 | home-screen AC-couple block, `NNNNW`, no text label |
| IR 232 | u32 `0x2000d164` ÷ 10 | Data › LOAD row 1 `Psmart:`, 1 W |
| IR 233 | u16 `0x2000c996` raw | — |
| IR 234-235 | u32 `0x2000c9d6` low/high word | — |

- **IR 153 and IR 232 split one signed measurement:** USART2 bank `+0x88` (BE s32, 0.1 W, the Smart Load port power; tag-3
  record, `sub_08025ab8` @`0x08025de8`; also served unprocessed ÷10 as IR 583). The inbound (negative) part becomes IR 153
  while AC Couple is active, and the outbound (positive) part becomes IR 232 while Smart Load is engaged. Details:
  [IR 153](#ir-153--ac-couple-power), [port controllers](#smart-load-port-controllers-vs-the-manual-dynamic-test).
- **IR 233-235** integrate IR 153: the energy routine `sub_08036274` adds its slot `0x2000d160`, the same way it builds every
  other counter ([how the counters accumulate](energy.md#how-the-counters-accumulate)).

#### Why these ratings (IR 153, 232-235)

Where the 12000XP HMI is the only source and the 12000XP manual is silent, the rating is **medium (HMI only)**: the
register-to-screen link is proven, but no document defines the label. Such rows aren't *traced* in the provenance.md sense.

| field | basis |
|---|---|
| IR 153 | **high** (Monitor Center live-data page: `acCouplePower` in W beside the AC-couple inverter, on this model; data page `acCouplePower(W)`; firmware trace + HMI render) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). Not checked on a real unit yet. The HMI block has no text label. The 12000XP manual describes the feature (p.43 §13.2; terminal "Smart Load/AC Coupling" p.30 Fig 10.5; port p.18 Fig 8.1, p.20; enabled on DisCharge p3, p.59 Fig 14.28, and in the Monitor Center, p.70 Fig 16.4), and the engage rules match it with [the exceptions listed](#smart-load-port-controllers-vs-the-manual-dynamic-test), but its home-screen figure (Fig 14.2, p.44) has no such area. |
| IR 232 | **high:** the HMI's `Psmart:` row (1 W, same RAM) + the Lux SNA-US 12K manual p.41, whose specification table gives *smart load power* as a share of the total output and the Smart Load port's own output, both in W. The EG4 manual names no such power, so the [twin manual](../provenance.md#luxpower-twin-manuals-owner-decision-2026-12) fills the gap. It names the quantity and unit, not a live reading, much as a spec table names HR 164 on the 6000XP. Sign, gating and cap were read back over Modbus and match the EG4 manual's Smart Load rules (p.43) |
| IR 233-235 | **high** (Monitor Center live-data page, a calculation for the 12000XP and 6000XP only: the usage of today and of all time adds `eACCouple`, in kWh; firmware trace) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). Not checked on a real unit yet. The site shows that line to its own staff. There is no HMI row and no manual text |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 77 b0 | ACInputType | enum | 1 | 0 | no | high | yes (pylon / generator icon, VP `5031`) |
| IR 77 b1 | ACCoupleFlow | bool | — | — | no | high | yes (AC-couple block arrow VP `50AA`, from the same bit of `0x200098e1`) |
| IR 77 b2 | ACCoupleActive | bool | — | — | yes | high | yes (AC-couple block icon VP `505A`, icon 382, from the same setting bit `0x200089b7` bit 3) |
| IR 77 b3 | SmartLoadFlow | bool | — | — | no | low | no |
| IR 77 b4 | SmartLoadActive | bool | — | — | no | low | no |
| IR 77 b5 | StatusBit77_5 | bool | — | — | no | low | no |
| IR 77 b6-15 | StatusBits77_6 | bits | — | — | no | low | no |
| IR 153 | Paccouple | W | 1 | 0 | no | high | yes (AC-couple block W, VP `5056`, beside icon VP `505A`; drawn only while AC couple is enabled) |
| IR 232 | Psmart | — | — | — | no | n/a (not served) | no |
| IR 233 | Eaccouple_day | — | — | — | no | n/a (not served) | no |
| IR 234/235 | Eaccouple_all | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 213 | SmartLoadStartVolt | V | 0.1 | 1 | yes | high | manual 400-590; Modbus 420-590; follows HR 214; Monitor Center 400-590; EG4 Connect 480-590 (540) |
| HR 214 | SmartLoadEndVolt | V | 0.1 | 1 | yes | high | manual 400-590; Modbus 400-570; follows HR 213; Monitor Center 400-590; EG4 Connect 400-520 (480) |
| HR 215 | SmartLoadStartSOC | % | 1 | 0 | yes | high | manual 0-100; Modbus 5-100; follows HR 216; Monitor Center 0-100; EG4 Connect 0-100 (90) |
| HR 216 | SmartLoadEndSOC | % | 1 | 0 | yes | high | manual 0-100; Modbus 0-95; follows HR 215; Monitor Center 0-100; EG4 Connect 0-100 (60) |
| HR 217 | SmartLoadStartPVPower | kW | 0.1 | 1 | yes | high | manual 0-255; Modbus 0-255; Monitor Center 0-255; EG4 Connect 0-120 (5) |
| HR 220 | ACCoupleStartSOC | % | 1 | 0 | yes | high | manual 0-99; Modbus 0-100; follows HR 221; Monitor Center 0-100; EG4 Connect 0-99 (100) |
| HR 221 | ACCoupleEndSOC | % | 1 | 0 | yes | high | manual 0-100; Modbus 1-255; follows HR 220; Monitor Center 0-255; EG4 Connect 0-100 (255) |
| HR 222 | ACCoupleStartVolt | V | 0.1 | 1 | yes | high | manual 400-520; Modbus 400-595; follows HR 223; Monitor Center 400-595; EG4 Connect 400-595 (595) |
| HR 223 | ACCoupleEndVolt | V | 0.1 | 1 | yes | high | manual 400-560; Modbus 420-800; follows HR 222; Monitor Center 420-800; EG4 Connect 420-800 (800) |

<!-- End of the generated part. -->

### IR 77 — ACInputType

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 77 78` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where the data comes from (18kPV)

IR 77 is put together by the bank serializer (emulated, each byte seeded alone):

| bit | from | LCD |
|---|---|---|
| 0 | bit 0 of byte `0x20009b25` | home page (p8) icon VP `5031`: 0 → icon 49 (grid pylon), 1 → icon 102 (generator) |
| 1 | bit 1 of `0x200098e1` (2 or 3 gives `0x02`; 1 or 4 gives 0) | AC-couple block arrow VP `50AA` |
| 2 | bit 3 of `0x200089b7`, which is HR 179 bit 11 `ACCoupleEn` ([function-switches-2](function-switches-2.md)) | AC-couple icon VP `505A`: 1 → icon 382, 0 → nothing drawn ([IR 153-235](#ir-153-232-235--ac-couple-and-smart-load-power-and-energy)) |
| 3-7 | the same byte `0x20009b25`, copied whole | nothing |
| 8-15 | no source found | nothing |

- **Bit 0:** VP `5031` is a raw copy of `0x20009b25` (`tools/dwin_vp_trace.py`: probe `0x45` → `0x45`; `dgus.py vars --vp 5031`; icons from
  `48_*.icl`). The voltage field `5034` next to it and the power fields `503A`/`504D` also read that byte, as a selector by the look of
  it (not rendered).
- **Bit 2 is the enable itself.** Nothing else gates it in the serializer, unlike the 12000XP, where the controller must also be engaged.

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| bit 0 | **high** (Monitor Center live-data page: for this model one flag, `_12KUsingGenerator`, swaps the grid's volts, hertz and watts for the generator's; the LCD trace gives both states from the same RAM, and the Modbus PDF agrees on the encoding) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). The 18kPV manual pictures only the grid state (p.30), so it isn't marked traced |
| bit 2 | **high:** LCD icon VP `505A` from the same bit ([seeding](#trace-evidence-18kpv)) + 18kPV manual p.50 (Advanced figure, `AC couple` checkbox) and p.29 (AC-coupling text), the same evidence as HR 179 b11. The block is drawn on the [AC-couple screenshot](../provenance.md#18kpv-ac-couple-screenshot), with AC couple running. No Modbus PDF row |
| bits 1, 3-15 | **low:** not traced. Bit 1's source `0x200098e1` also feeds VP `5051`/`50AA`, but neither proves a meaning; bits 3-15 reach no LCD field |

### HR 213-217, 220-223 — smart load and AC couple thresholds

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 199 256 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 213 / 214 | u16 `0x20008a2c` / `0x20008a2e` | `5117` / `5119` | Discharge › Smart load (p52, p53) `Smart load start/end Volt(V)` |
| HR 215 / 216 | bytes `0x20008a29` / `0x20008a2a` | `5118` hi / lo | same page, `Smart load start/end SOC(%)` |
| HR 217 | byte `0x20008a2b` | `5172` low byte | same page, `Start PV power (kW)` |
| HR 220 / 221 | bytes `0x20008a34` / `0x20008a35` | `5151` hi / lo | Charge › AC couple (p50, p51) `Start SOC(%)` / `End SOC(%)` |
| HR 222 / 223 | u16 `0x20008a30` / `0x20008a32` | `514F` / `5150` | same page, `Start Volt(V)` / `End Volt(V)` |

#### Writes and side-effects (18kPV)

The gates were found by diffing the write handler's executed path for an accepted and a refused value.

- **HR 221** accepts 101-255 with the defaults (start SOC 100, end 255). The Monitor Center's 18kPV page says to set the end SOC to
  101 %, or the end voltage to 59.5 V, so that AC coupling keeps feeding the loads once the battery is full. So an end point that the battery
  can't reach means "never switch off", and the defaults of 255 and 80.0 V very likely mean the same (inferred, not run).

#### Why these ratings (18kPV, HR 213-217, 220-223)

The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with
the same label counts as manual agreement even when the text skips it.

| field | basis |
|---|---|
| HR 213-217 | **high:** LCD Discharge › Smart load + 18kPV manual p.49 Discharge-page figure, same labels and units. The manual's text is silent |
| HR 220-223 | **high:** LCD Charge › AC couple + 18kPV manual p.29 (AC-couple start/end SOC and voltage), p.49 figure |

### IR 153, 232-235 — AC couple and smart load power and energy

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 153 186` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where the data comes from (18kPV, IR 153, 232-235)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 153 | u32 `0x200098b8` ÷ 10 | `5056` (icon `505A`, arrow `50AA`) | home (p8) AC-couple block and Data › Grid (p14) `Pgen`; whole `W` on a real panel |

- **IR 153 is the LCD's `Pgen`.** VP `5056` is the same RAM ÷ 10 (Data › Grid (p14) @634,223 and home (p8) @392,117, both u16
  4.1 `kW` in the config files). The shadow filler `sub_08033d4c` writes `0x200098b8` itself just before it fills the VP
  (`0x08034c90`-`0x08034ce4`):
  - with HR 179 bit 11 (`0x200089b7` bit 3, the LCD's `AC couple` checkbox) set, it copies the GEN-port power `0x20009858`
    (IR 123's RAM), else it writes 0;
  - a value below 1350 (135.0 W) is zeroed.

  Seeding `0x200098b8` alone never shows, because the filler overwrites it. Seeding the source `0x20009858` = 54321 with the
  gate set gives IR 153 = VP `5056` = 5432. With the gate clear, both read 0; at 1349 both read 0, and at 1350 both read 135.
  The value is never negative (a negative source is zeroed).
- **What it means:** AC-coupled PV enters through the GEN port (18kPV manual p.28, §7.6), so IR 153 is the AC-coupled power
  read at that port while AC couple is enabled.

#### Why these ratings (18kPV, IR 153, 232-235)

| field | basis |
|---|---|
| IR 153 | **high** (Monitor Center live-data page: `acCouplePower` in W, on this model; data page `acCouplePower(W)`; the LCD's `Pgen` label and AC-couple block) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). Not checked on a real unit yet. The 18kPV manual describes the feature (p.28) but shows no value, and its home figure (p.30) has no such number. The unit, 1 W, is on the panel itself ([screenshot](#the-ac-couple-block-on-the-18kpv-home-page-screenshot--lcd-files)). IR 123 agrees: IR 153 carries its number, and in generator mode the home page prints IR 123 in a field the [panel photo](../provenance.md#18kpv-panel-photo) shows as whole `W` ([IR 121-126](generator.md#18kpv)) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 77 b0 | ACInputType | enum | 1 | 0 | yes | high | yes (area 8: icon 34.04 / 34.08, traced; GRIDA/GRIDB p.39) |
| IR 77 b1 | ACCoupleFlow | bool | — | — | no | low | no |
| IR 77 b2 | ACCoupleActive | bool | — | — | yes | high | yes (area 8: adds the AC-couple power page, page 10; LCD traced) |
| IR 77 b3 | SmartLoadFlow | bool | — | — | no | low | no |
| IR 77 b4 | SmartLoadActive | bool | — | — | no | high (user override, provisional) | no |
| IR 77 b5 | StatusBit77_5 | bool | — | — | no | low | no |
| IR 77 b6-15 | StatusBits77_6 | bits | — | — | no | low | no |
| IR 153 | Paccouple | W | 1 | 0 | yes | high (user override, provisional) | yes (area 8 (grid/generator), page 10, only while IR 77 bit 2 is set; LCD traced) |
| IR 232 | Psmart | W | 1 | 0 | no | high (user override, provisional) | no |
| IR 233 | Eaccouple_day | kWh | 0.1 | 1 | no | high (user override, provisional) | no |
| IR 234/235 | Eaccouple_all | kWh | 0.1 | 1 | no | high (user override, provisional) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 213 | SmartLoadStartVolt | V | 0.1 | 1 | no | high | manual 400-590; Modbus 420-590; follows HR 214; EG4 Connect 480-590 (540) |
| HR 214 | SmartLoadEndVolt | V | 0.1 | 1 | no | high | manual 400-590; Modbus 400-570; follows HR 213; EG4 Connect 400-520 (480) |
| HR 215 | SmartLoadStartSOC | % | 1 | 0 | no | high | manual 0-100; Modbus 5-100; follows HR 216; EG4 Connect 0-100 (90) |
| HR 216 | SmartLoadEndSOC | % | 1 | 0 | no | high | manual 0-100; Modbus 0-95; follows HR 215; EG4 Connect 0-100 (60) |
| HR 217 | SmartLoadStartPVPower | kW | 0.1 | 1 | no | high | manual 0-255; Modbus 0-255; EG4 Connect 0-120 (5) |
| HR 220 | ACCoupleStartSOC | % | 1 | 0 | no | high | manual 0-101; Modbus 0-101; follows HR 221; EG4 Connect 0-99 (50) |
| HR 221 | ACCoupleEndSOC | % | 1 | 0 | no | high | manual 0-101; Modbus 0-101; follows HR 220; EG4 Connect 0-100 (90) |
| HR 222 | ACCoupleStartVolt | V | 0.1 | 1 | no | high | manual 400-590; Modbus 400-590; follows HR 223; EG4 Connect 400-595 (500) |
| HR 223 | ACCoupleEndVolt | V | 0.1 | 1 | no | high | manual 400-590; Modbus 400-590; follows HR 222; EG4 Connect 420-800 (540) |

<!-- End of the generated part. -->

### IR 77 — ACInputType

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

#### Where each register lives (6000XP)

- **Served from:** u16 `0x20006b3a` raw, all bits.
- **Bit 0 is shown** in the grid area (area 8) as an icon: 34.08 while set, 34.04 while clear (code `0x08006d7c`). Seeding `0x20006b3a` from
  the boot value `0x20` to `0x21` swaps the two (`tools/seg6k.py icons`).
- **Bit 2** is set by the state classifier `sub_08013674` (`0x08013848`-`0x0801387a`) when HR 179 b11 is on **and** the AC-couple
  controller `sub_0801afd4` has engaged (`0x200072cc` bit 6); otherwise it is cleared. Same conditions as the 12000XP.
- **Bit 2 on the LCD:** it adds a tenth page to the grid area's cycle (code `0x08006d34`). That page (`0x08006ff4`) draws
  `0x20006bb0`, the RAM of [IR 153](#6000xp) (AC-couple power), in kW. [Trace](#trace-evidence-6000xp).
- **Bits 1-5 are built like the 12000XP's** (`sub_08013674`, `0x08013848`-`0x08013902`): bits 2 and 4 are the HR 179 enable AND the
  engaged flag (`0x200072cc` bits 6 and 5), bits 1 and 3 add a non-zero IR 153 / IR 232, bit 5 is always set. Both images agree on bits
  3 and 4 in 600/600 steps with the Smart Load controllers running ([trace](#ir-232-on-the-6000xp)).
- **Bits 1 and 3-15** aren't shown.

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| bit 0 | **high:** LCD trace + 6000XP manual p.39, whose figures show `GRIDA` (utility) or `GRIDB` (generator) as the AC input + the Modbus PDF for the bit's meaning. Not very high, because the glass layout is unknown, so which icon is which label isn't shown |
| bit 2 | **high** by [rule A](../provenance.md#6000xp-lift-rules-owner-decision-2026-12), kind 3, which carries the 12000XP's rating over: same value on both images in 840/840 steps, set in 196 (`tools/parity6k.py engage`). Also LCD traced: the bit adds the AC-couple power page (`tools/seg6k.py accouple`). The 6000XP manual p.24 describes the same behaviour, engaging below the start SOC or voltage, but names neither the page nor a status bit |
| bit 4 | **high by user override, provisional** (owner decision, 2026-12), pending a real-unit test with a smart load running ([overrides](../provenance.md#user-overrides)). **Evidence alone: medium:** firmware trace + 6000XP manual p.50 (setting 31, Smart Load by SOC or voltage and PV power), the same basis as on the 12000XP. No LCD element shows it |
| bits 1, 3, 5-15 | **low:** the 6000XP manual is silent, and the Modbus PDF gives no meaning for these bits. Bit 3 also needs the DSP sign, like IR 232 |

### HR 213-217, 220-223 — smart load and AC couple thresholds

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

#### Where each register lives (6000XP, HR 213-217, 220-223)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 213 | u16 `0x200063f2` raw | p.50 setting 31 smart load on voltage 40-59 V, default 54 V |
| HR 214 | u16 `0x200063f4` raw | p.50 setting 31 smart load off voltage 40-59 V, default 48 V |
| HR 215 | byte `0x200063f6` raw | p.50 setting 31 smart load on SOC 0-100 %, default 90 % |
| HR 216 | byte `0x200063f7` raw | p.50 setting 31 smart load off SOC 0-100 %, default 60 % |
| HR 217 | byte `0x200063f8` raw | p.50 setting 31 PV power 0-25.5 kW (0.1 kW steps implied), default printed `.05kW` |
| HR 220 | byte `0x200063fe` raw | p.51 setting 32 AC couple start SOC 0-101 %, default 50 % |
| HR 221 | byte `0x200063ff` raw | p.52 setting 32 AC couple end SOC 0-101 %, default 90 % |
| HR 222 | u16 `0x200063fa` raw | p.51 setting 32 AC couple start voltage 40-59 V, default 50 V |
| HR 223 | u16 `0x200063fc` raw | p.52 setting 32 AC couple end voltage 40-59 V, default 54 V |

The manual's defaults for HR 213-216 and 220-223 equal the emulated ones. HR 217's `.05kW` is a misprint for 0.5 kW: the Lux
SNA-US 6000 manual gives 0-25.5 kW, default 0.5 kW (p.37 setting 31 `Smart Load PV Power`; p.16 web `Start PV Power(kW)`
[0,25.5]).

**Writes** (`tools/write6k.py`; the accepted ranges are in the table):

- **Paired limits:** the smart load start must stay 2.0 V or 5 % above the end (HR 213-216), and the AC couple end can't go
  below the start (HR 220-223).
- **Narrower than the manual:** it prints 40-59 V and 0-100 % (smart load) or 0-101 % (AC couple) without the paired limits.

#### Why these ratings (6000XP, HR 213-217, 220-223)

| field | basis |
|---|---|
| HR 213-216 | **high:** 6000XP manual p.50 setting 31 + manual v1.6.3 web settings `Smart Load Start SOC (%)/ Volt (V)` and `Smart Load Stop SOC (%)/ Volt (V)` (a Monitor Center chapter) |
| HR 217 | **high:** 6000XP manual p.50 setting 31 + manual v1.6.3 web setting `Start PV Power (kW)` (a Monitor Center chapter) |
| HR 220-223 | **high:** 6000XP manual p.51-52 setting 32 + manual v1.6.3 web settings `AC Couple Start Volt(V)/SOC (%)` and `AC Couple Stop Volt(V)/SOC (%)` (a Monitor Center chapter) |

### IR 153, 232-235 — AC couple and smart load power and energy

#### Where the data comes from (6000XP)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| IR 153 | Paccouple | u32 `0x20006bb0` ÷ 10 | silent |
| IR 232 | Psmart | u32 `0x20006bb4` ÷ 10 | silent |
| IR 233 | Eaccouple_day | u16 `0x200064e6` raw | silent |
| IR 234-235 | Eaccouple_all (L/H pair, u32) | `0x20006526` (all registers live) | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| IR 153 | Paccouple | area 8 (grid/generator) page 10, present only while [IR 77 bit 2](#trace-evidence-6000xp) is set; holding `0x20006bb0` at 5670/12340 shows 0.56/1.23 (= register in kW, truncated) (`tools/seg6k.py accouple`) |

#### Why these ratings (6000XP, IR 153, 232-235)

*Rule A* is the [ARM-parity lift rule](../provenance.md#6000xp-lift-rules-owner-decision-2026-12): the same DSP frames through both images.

| field | basis |
|---|---|
| IR 153, 233, 234-235 | **high by user override, provisional** (owner decision, 2026-12): published as on the 12000XP, pending a real-unit test with an AC-coupled inverter ([overrides](../provenance.md#user-overrides)). **Evidence alone: low.** The two ARMs agree in 70/70 runs only once the DSPs' opposite signs are modelled, which rule A doesn't cover ([trace](#the-6000xp-reads-the-smart-load-port-power-with-the-opposite-sign)). Since then, IR 153 is LCD traced: the panel shows it in kW on a page that exists only while AC couple is engaged, which supports the meaning and the 1 W unit. The rating stays with the override; the DSP's sign is still static evidence |
| IR 232 | **high by user override, provisional** (owner decision, 2026-12), pending a real-unit test with a smart load running ([overrides](../provenance.md#user-overrides)). **Evidence alone: low:** the 6000XP manual names no smart load power and no LCD field shows it. Its ARM does compute the 12000XP's `Psmart` ([trace](#ir-232-on-the-6000xp)), but only once the DSPs' opposite signs are modelled, which no rule A kind covers. The same gap as IR 153 |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 77 b0 | ACInputType | enum | 1 | 0 | no | high | no |
| IR 77 b1 | ACCoupleFlow | bool | — | — | no | high | no |
| IR 77 b2 | ACCoupleActive | bool | — | — | no | medium | no |
| IR 77 b3 | SmartLoadFlow | bool | — | — | no | medium | no |
| IR 77 b4 | SmartLoadActive | bool | — | — | no | medium | no |
| IR 77 b5 | StatusBit77_5 | bool | — | — | no | low | no |
| IR 77 b6-15 | StatusBits77_6 | bits | — | — | no | low | no |
| IR 153 | Paccouple | W | 1 | 0 | no | high | no |
| IR 232 | Psmart | W | 1 | 0 | no | medium | no |
| IR 233 | Eaccouple_day | — | — | — | no | n/a (unused) | no |
| IR 234/235 | Eaccouple_all | — | — | — | no | n/a (unused) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 213 | SmartLoadStartVolt | V | 0.1 | 1 | no | high | Modbus 800-1180; follows HR 214; Monitor Center 750-1180 (1000) |
| HR 214 | SmartLoadEndVolt | V | 0.1 | 1 | no | high | Modbus 750-1130; follows HR 213; Monitor Center 750-1180 (800) |
| HR 215 | SmartLoadStartSOC | % | 1 | 0 | no | high | Modbus 5-100; follows HR 216; EG4 Connect 0-100 (90) |
| HR 216 | SmartLoadEndSOC | % | 1 | 0 | no | high | Modbus 0-95; follows HR 215; EG4 Connect 0-100 (60) |
| HR 217 | SmartLoadStartPVPower | kW | 0.1 | 1 | no | high | Modbus 0-255; EG4 Connect 0-120 (5) |
| HR 220 | ACCoupleStartSOC | % | 1 | 0 | no | high | Modbus 0-100; follows HR 221; Monitor Center 0-80; EG4 Connect 0-99 (100) |
| HR 221 | ACCoupleEndSOC | % | 1 | 0 | no | high | Modbus 1-255; follows HR 220; Monitor Center 0-100; EG4 Connect 0-100 (255) |
| HR 222 | ACCoupleStartVolt | V | 0.1 | 1 | no | high | Modbus 750-1130; follows HR 223; Monitor Center 750-1180 (750) |
| HR 223 | ACCoupleEndVolt | V | 0.1 | 1 | no | high | Modbus 800-1180; follows HR 222; Monitor Center 750-1180 (1180) |

<!-- End of the generated part. -->

### IR 77 — ACInputType

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 77 | `0x2000eb95` u8, `0x2000e9c2` u16, `0x2000ea72` u16, `0x2000ea6d` u8 … |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 77 bit 0 | **high:** Monitor Center (XR 60) shows the generator in place of the grid for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also setting the byte behind this bit makes the firmware count generator energy (IR 124), so it marks the generator as the source |
| IR 77 bit 1 | **high:** the Monitor Center shows the AC-couple flow for a real XR 60 from `_12KAcCoupleInverterFlow` ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), off in the samples. Also as in the next row |
| IR 77 bit 1, IR 77 bit 3 | **medium for bit 3:** black-box on the ARM (`tools/xr60_trace.py inputs`): bit 1 = more than about 135 W flowing in at the generator port with AC couple on; bit 3 = more than about 135 W flowing out with smart load on. The Modbus PDF does not name the bits; the manual describes both uses of the port. Bit 1 also needs a DSP flag that was set by hand |
| IR 77 bit 2, IR 77 bit 4 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): plain copies of HR 179 bit 11 (AC couple) and bit 13 (smart load) |
| IR 77 bit 5, IR 77 bits 6-15 | **low:** served; the Modbus PDF does not name this bit and its meaning is not traced |

### HR 213-217, 220-223 — smart load and AC couple thresholds

#### Where each register lives (XR 60, HR 213-217, 220-223)

| reg | served from |
|---|---|
| HR 213 | `0x2000d6b0` u16 |
| HR 214 | `0x2000d6b2` u16 |
| HR 215 | `0x2000d6ad` u8 |
| HR 216 | `0x2000d6ae` u8 |
| HR 217 | `0x2000d6af` u8 |
| HR 220 | `0x2000d6b8` u8 |
| HR 221 | `0x2000d6b9` u8 |
| HR 222 | `0x2000d6b4` u16 |
| HR 223 | `0x2000d6b6` u16 |

#### Why these ratings (XR 60, HR 213-217, 220-223)

| field | basis |
|---|---|
| HR 213, HR 214 | **high:** the Monitor Center writes it as `_12K_HOLD_SMART_LOAD_START_VOLT` and `…_END_VOLT`, and its scripts give the XR 60 a range of its own, 75-118 V ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also the firmware does compare it with the battery voltage in the smart-load routine, which gives the 0.1 V scale |
| HR 215, HR 216 | **high:** EG4 Connect (XR 60) has "Smart Load Start", "Smart Load End" here. Also black-box (`tools/xr60_trace.py settings`): the smart load goes on at the start SOC and off at the end SOC. The manual names both |
| HR 217 | **high:** EG4 Connect (XR 60) has "Start PV Power" here. Also black-box (`tools/xr60_trace.py settings`): the smart load also needs this much PV power, and 12 means 1200 W, so the scale is 0.1 kW. The manual names the setting |
| HR 220, HR 221 | **high:** EG4 Connect (XR 60) has "AC Couple Start SOC", "AC Couple End SOC" here. Also black-box (`tools/xr60_trace.py settings`): AC couple goes on at or below the start SOC and off at the end SOC, which is how the manual describes the Existing PV Link |
| HR 222, HR 223 | **high:** the Monitor Center writes it as `_12K_HOLD_AC_COUPLE_START_VOLT` and `…_END_VOLT`, and its scripts give the XR 60 a range of its own, 75-118 V ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also the firmware does compare it with the battery voltage in the AC-couple routine, which gives the 0.1 V scale |

### IR 153, 232-235 — AC couple and smart load power and energy

#### Where each register lives (XR 60, IR 153, 232-235)

| reg | served from |
|---|---|
| IR 153 | `0x2000e8b0` u32 ÷ 10 |
| IR 232 | (`0x2000e820` + `0x2000e824`) ÷ 10 |
| IR 233 | `0x2000e4d6` u16 |
| IR 234-235 | `0x2000e4d8` u16; `0x2000e4da` u16 |

#### Why these ratings (XR 60, IR 153, 232-235)

| field | basis |
|---|---|
| IR 153 | **high:** Monitor Center (XR 60) shows `acCouplePower(W)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM (`tools/xr60_trace.py inputs`): power flowing **in** at the generator port, only with AC couple on (HR 179 bit 11) and above about 135 W. IR 123 shows the same power |
| IR 232 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): power flowing **out** of the generator port. It shows with smart load off as well, so check IR 77 bit 4 before calling it smart load |
| IR 233, IR 234-235 | **low:** always 0 as far as found: neither the energy counters nor any DSP record moves it, and nothing in the image was found to write it (📖). AC-coupled energy is not counted here |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 213 | SmartLoadStartVolt | — | — | — | no | n/a (inherited) | Modbus 400-590 (540) |
| HR 214 | SmartLoadEndVolt | — | — | — | no | n/a (inherited) | Modbus 400-570 (480) |
| HR 215 | SmartLoadStartSOC | — | — | — | no | n/a (inherited) | Modbus 5-100 (90) |
| HR 216 | SmartLoadEndSOC | — | — | — | no | n/a (inherited) | Modbus 0-95 (60) |
| HR 217 | SmartLoadStartPVPower | — | — | — | no | n/a (inherited) | Modbus 0-255 (5) |
| HR 220 | ACCoupleStartSOC | — | — | — | no | n/a (inherited) | Modbus 0-99 (50) |
| HR 221 | ACCoupleEndSOC | — | — | — | no | n/a (inherited) | Modbus 0-100 (90) |
| HR 222 | ACCoupleStartVolt | — | — | — | no | n/a (inherited) | Modbus 400-589 (500) |
| HR 223 | ACCoupleEndVolt | — | — | — | no | n/a (inherited) | Modbus 0-590 (540) |

<!-- End of the generated part. -->

### HR 213-217, 220-223 — smart load and AC couple thresholds

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **The rest do nothing.** Among them are the inverters' own AC-couple and smart-load thresholds; the GridBOSS has its own set in [HR 230-317](gridboss-smart-ports.md).

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 203, HR 205 | **low:** the effect was run in emulation, but the names come from the 18kPV screen. The Modbus PDF and the GridBOSS manual don't have them, and the site's GridBOSS page doesn't offer them |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### IR 77 — ACInputType

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 77 bit 0 ACInputType | Modbus PDF p.10 | `ACInputType` | 0 or 1: 0 grid, 1 generator ("for 12KHybrid") |
|  | 12000XP HMI | no text label: home overview area 6, pylon or generator icon | rendered: bit 0 clear → pylon with grid V/F, set → generator icon with generator V/F |
|  | 12000XP manual p.44 | `Grid and Generator information` (Table 14.1, area 6) | the area shows grid voltage, frequency and power, or the generator's voltage, frequency and input power |
|  | 18kPV LCD | no text label: home page (p8) icon VP `5031` | value 0 draws the grid pylon (icon 49), 1 the generator (icon 102) |
|  | 18kPV manual p.30 | home-screen figure | shows the grid state only; no generator icon described |
|  | 6000XP LCD | no text label: grid area (area 8), icon 34.04 / 34.08 | bit 0 clear lights 34.04, set lights 34.08 |
|  | 6000XP manual p.38-39 | `Grid and Generator information` (area 8); `GRIDA` (Utility) / `GRIDB` (Generator) | the area cycles grid and generator readings; GRIDA means utility data is shown, GRIDB generator data |
| IR 77 bit 2 | 12000XP HMI | no text label: home-screen AC-couple block | drawn only while bit 2 is set |
|  | 12000XP manual p.43-44 | `AC Couple` | the smart port takes an existing on-grid inverter; coupling starts and stops on SOC/voltage limits |
|  | 6000XP LCD | no text label: grid area (area 8), page 10 | the page exists only while bit 2 is set, and shows the AC-couple power |
|  | 18kPV LCD | no text label: home-page AC-couple icon VP `505A` (icon 382) | drawn from the same setting bit as this one |
|  | 18kPV manual p.50, p.29 | `AC couple` (Advanced figure checkbox) | the AC-couple enable; p.29 describes AC coupling through the GEN port |
|  | Monitor Center Overview p.26, p.39 | `AC Couple Enable/Disable` | the enable for an existing on-grid system on the GEN terminal (the setting, HR 179 b11; on the 18kPV this bit mirrors it) |
| IR 77 bit 4 | 12000XP manual p.43 | `Smart Load` (§13.1) | the smart port powers a load once PV and SOC/voltage reach the start limits, and drops it at the end limits |
|  | Monitor Center Overview p.26 | `Smart Load Enable/Disable` | the enable that turns the GEN terminal into a smart-load output (the setting, HR 179 b13, not this engaged bit) |
| IR 77 bit 0 | Monitor Center live-data page | `_12KUsingGenerator` (not visible) | shows the generator in place of the grid |
| IR 77 bit 1 | Monitor Center live-data page | `_12KAcCoupleInverterFlow` (not visible) | draws the AC-couple inverter and its watts |
| IR 77 bits 1, 3, 5, 6-15 | others | — | silent (no Modbus PDF row: the PDF gives the register as 0/1 only) |

| field | our description vs the Monitor Center |
|---|---|
| IR 77 bit 2 | narrows: the Monitor Center item is the enable setting; on the 12000XP and 6000XP this bit is the engaged state, on the 18kPV the enable itself |
| IR 77 bit 4 | narrows: the Monitor Center item is the enable setting, not the engaged state |

The Monitor Center is silent on IR 77 bits 3, 5 and 6-15.

#### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 77 reads `0x2000d0e6` raw (probe `0x1234 → 0x1234`).
- **Writer:** `sub_0801a678`, from the bank `0x2000ce5c` ([bit by bit](#where-the-data-comes-from)).
- **Bits 1/2/5 (dynamic, 07 image; seeds re-applied at `0x0801a86a`):** bank `+0x88 = −55550`, `c880 = 0x08`, `d9c8 = 0x40` → `d0e6 = 0x26` and the home screen draws the AC-couple block (`5555W`); `c880 = 0` or `d9c8 = 0` → `0x20`; bank `+0x88 = +55550` → `0x24`.
- **Bits 2/4 against their controllers (dynamic, Modbus readback):** thresholds, PV gate, state gates and the refused b11|b13 write, as in [ac-couple-smart-load › controller test](#smart-load-port-controllers-vs-the-manual-dynamic-test).
- **HMI end:** overview `sub_0800b51c` at `0x0800b582`: `ldrb [d0e4+2]; lsls #31; bmi` → generator branch (`+0x62` freq, `+0x28` voltage, generator icon) else grid branch (`+0x5e`, `+0x20`, pylon). `sub_0800b1c8` / `sub_0800bb04` test bit 2.
- **Render check** (seed injected at draw entry): `0x2000d0e6 = 0` → pylon, `60.1Hz 240.5V`; `= 1` → generator icon, `59.9Hz 237.8V` (seeds `ceba=6005`, `ce7c=2405`, `cebe=5987`, `ce84=2378`).
  The grid branch shows IR 12 (V) and IR 15 (F), the generator branch IR 13/121 (V) and IR 122 (F).

#### Trace evidence (18kPV)

- **Seeding each byte alone** (bank serializer): `0x20009b25` = v gives IR 77 = v (each value tried: 0-4, `0x10`, `0x80`, `0xFF`); `0x200098e1` =
  2 or 3 gives `0x02`, and 1 or 4 gives 0; `0x200089b7` = `0xFF` gives `0x04`, and small values give 0.
- **Bit 2** (bank serializer and telemetry filler `sub_08033d4c`): only bit 3 of `0x200089b7` matters. `0x08` and `0xFF` give IR 77 = `0x0004` and home
  VP `505A` = 1; `0x00`-`0x04`, `0x10`-`0x80` and `0xF7` give 0 for both.
- **Not a match:** `trace18k.py`'s same-RAM proof pairs IR 77 with VP `50AA`, an animation on the home page. That is a ÷100 artefact of the
  mixed word.

#### Trace evidence (6000XP)

Bit 2, image `ccaa-xx12xx_comm_250806`:

- **Same controller (static).** 6000XP `sub_0801afd4` and 12000XP `sub_08035724` decode to the same 136 instructions, apart from RAM
  addresses, the battery-voltage offset in the bank (`+8` / `+0xa`) and which bit says the tag 1 record is fresh (1 / 2). The newer
  `ccaa-xx15xx_260519` has it too, at `0x0801b488`, with no other difference; its classifier wasn't checked.
- **Same result (dynamic).** `python3 tools/parity6k.py engage`: 70 random sequences of 12 steps. Both images get the same settings,
  DSP frames (running state, battery voltage) and BMS SOC, then run their own controller and classifier; nothing forces the engaged flag.
  Bit 2 agrees in 840/840 steps and matches the rules in the table below in all of them, with 226 changes of state. As a check on the test,
  a 6000XP image patched to engage in the wrong state fails it.

| case | steps clear | steps set |
|---|---|---|
| HR 179 b11 off | 75 | 0 |
| Battery off-grid (state `0x40`), HR 220/221 SOC limits | 104 | 66 |
| Battery off-grid, HR 222/223 voltage limits | 102 | 68 |
| on-grid (`0x04`, `0x10`, `0x11`, `0x19`), HR 21 b15 export on | 0 | 62 |
| on-grid, export off | 145 | 0 |
| any other state | 218 | 0 |

- **Whole firmware and LCD (dynamic).** `python3 tools/seg6k.py accouple` runs the image under its RTOS, whose own control task calls the
  controller. State `0x40`, HR 222/223 = 50.0 / 54.0 V, AC-couple power held at 567 W:

| HR 179 b11 | battery | IR 77 | LCD grid area |
|---|---|---|---|
| off | 49.0 V | `0x20` | 9 pages |
| on | 53.0 V | `0x20` | 9 pages |
| on | 49.0 V | `0x26` | 10 pages, the last showing `0.56` (`1.23` for 1234 W) |

- **Not covered:** no DSP is emulated and no real unit with an AC-coupled inverter was read. The manual's delay of about 5 minutes (p.24)
  isn't in the ARM controller.

#### Conflicts

- **Whole-word range:** the Modbus PDF implies a plain 0/1 register, but the firmware serves a flags word. Masking bit 0 gives the PDF's enum.
- **12000XP bits 1 and 3:** the same kind of firmware evidence, but the site draws the flow of bit 1 only, so bit 1 is high and bit 3 low.

### HR 213-217, 220-223 — smart load and AC couple thresholds

#### Labels by source (HR 213-217, 220-223)

| field | source | label | what it says (our words) |
|---|---|---|---|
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

| field | our description vs the Monitor Center |
|---|---|
| HR 213 SmartLoadStartVolt | agrees; adds: the ≥ comparison, cross-bound with HR 214, per-model ranges |
| HR 214 SmartLoadEndVolt | agrees; adds: the < comparison and ranges |
| HR 215 SmartLoadStartSOC | agrees; adds: cross-bound and ranges |
| HR 216 SmartLoadEndSOC | agrees; adds: cross-bound and ranges |
| HR 217 SmartLoadStartPVPower | agrees; adds: the strict comparison and off-grid exception |
| HR 220 ACCoupleStartSOC | agrees; adds: ≤ comparison, off-grid-only engagement, ranges |
| HR 221 ACCoupleEndSOC | agrees; adds: ≥ comparison; the 18kPV's odd 101-255 range |
| HR 222 ACCoupleStartVolt | agrees; adds: ≤ comparison, ranges |
| HR 223 ACCoupleEndVolt | agrees; adds: ≥ comparison and the 18kPV range |

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

#### Trace evidence (12000XP, HR 213-217, 220-223)

- **HMI end:** Settings field table `0x200008d0` (122 entries × 0x1c; label pointer `+8`, value drawer `+0xc`; labels assigned by `sub_0800593e`). Drawers: 48/49 `PVChg First Stop Volt/SOC` `sub_08009ba8`/`sub_08009c04` (`0x2000cdd4` u16 / `>>16 & 0xff`); 61 `Start PV Power` `sub_08009fc2` (`0x2000c8a8`, 0-255); 63-66 Smart Load V/SOC `sub_0800a054`… (`0x2000c8a2/a4/a6/a7`); 68-71 AC Couple `sub_0800a210`/`sub_0800a270`/`sub_0800a2d0`/`sub_0800a326` (`0x2000c8aa/ac/ae/af`).
- <a id="render-checks"></a>**Render checks** (factory HMI in the emulator, RAM seeded after boot):
  - Application p2: `0x2000cdd4 = (88<<16)|567` → `PVChg First Stop Volt:56.7V`, `PVChg First Stop SOC: 88%`.
  - DisCharge p1-p3, **Volt mode** (`0x2000c88f = 0x80`): `0x2000c880 = 0xA0` → `Smart Load Enable ✓`, `Grid Always On ✓`, `AC Couple Enable ☐` (HR 179 b13/b15 set, b11 clear); `0x2000c8a2/a4 = 531/497` → `53.1V`/`49.7V`; `0x2000c8aa/ac = 505/545` → `50.5V`/`54.5V`.
  - DisCharge **SOC mode**: seeded renders did not reach the page in the harness (the route landed on the Other page content three times — a harness gap, see provenance.md › Harness limits). The SOC fields rest on the drawer trace plus the unseeded crawl, which shows exactly the getter's boot values: Smart Load `0.5kW` / `90%` / `60%` (HR 217/215/216), AC Couple `50%` / `90%` (HR 220/221).

#### Runtime behaviour of the Smart Load / AC Couple thresholds (12000XP, dynamic)

The factory controllers were driven through these thresholds over Modbus (details
in [ac-couple-smart-load › controller test](#smart-load-port-controllers-vs-the-manual-dynamic-test)).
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

### IR 153, 232-235 — AC couple and smart load power and energy

#### Labels by source (IR 153, 232-235)

The Modbus PDF is silent on every register here, so no row cites it.

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 153 Paccouple | 12000XP HMI | no text label: home-screen AC-couple block (PV + string-inverter icon, `NNNNW`) | whole watts, drawn only while AC couple is engaged |
|  | 6000XP LCD | no text label: area 8 (grid/generator) page 10 | kW, two decimals; the page exists only while AC couple is engaged |
|  | 12000XP manual p.43 | `AC COUPLING` (§13.2) | an existing grid-tied PV system feeds the Smart Load port, up to 62.5 A; no power reading named |
|  | 18kPV LCD | `Pgen` Data › Grid (p14); home AC-couple block VP `5056` (p8) | same RAM; whole `W` on the AC-couple screenshot |
|  | 18kPV manual p.28 | `AC COUPLING INSTALLATION CONNECTION` (§7.6) | AC-coupled PV comes in on the GEN port once `AC couple` is enabled; no power reading named |
|  | Monitor Center Overview p.12 | `pACoupling(W)` (Chart glossary) | total power taken from the AC-coupled system |
|  | Monitor Center Overview p.10 | `AC Couple/Generator` (Input & Output Power chart) | one chart line for AC-couple or generator power |
|  | Monitor Center live-data page; data page | `acCouplePower`; `acCouplePower(W)` | the watts beside the AC-couple inverter |
| IR 232 Psmart | 12000XP HMI | `Psmart:` Data › LOAD row 1 | 1 W |
|  | 12000XP manual p.43 | `SMART LOAD` (§13.1) | when the Smart Load port switches on and off; no power reading named |
|  | Lux SNA-US 12K manual p.41 (12000XP) | `smart load power`, `Max. Smart load Port Output` (specification table) | the rated output covers load and smart load power together; the port alone can put out 6000 W L-N, 12000 W L-L |
|  | others | — | silent (the Monitor Center covers the Smart Load settings, not its power) |
| IR 233 Eaccouple_day | Monitor Center Overview p.10 | `AC couple/Generator` (Energy Overview) | AC-couple or generator energy, per day/month/year |
|  | others | — | silent (no HMI row, no manual text) |
| IR 234-235 Eaccouple_all | Monitor Center Overview p.10 | `AC couple/Generator` (Energy Overview, Total) | as IR 233, totals per year |
| IR 233-235 | Monitor Center live-data page, usage calculation | `eACCouple` | on the 12000XP and 6000XP, a term of today's and of all-time usage, in kWh |
|  | others | — | silent |

| field | our description vs the Monitor Center |
|---|---|
| IR 153 Paccouple | agrees (meaning); adds: the per-model port, gating and 135 W floor. The p.10 chart line also covers the generator, which is IR 123, not IR 153 |
| IR 233 Eaccouple_day | narrows: the Monitor Center lumps AC couple with the generator; this register is the AC-couple part only (generator energy is IR 124-126) |
| IR 234-235 Eaccouple_all | narrows: as IR 233 |

#### Names and terminology

- **IR 153 naming.** Other ESPHome projects, and later 18kPV Modbus PDF revisions, label IR 153 `Pac_couple` (AC-couple
  power), which matches what we traced. *Paccouple* is ours, in the style of its peers (`Pinv`, `Psmart`), with
  *Eaccouple_day/all* for IR 233-235. On the 12000XP, "AC couple" means an AC-coupled PV inverter on the **Smart Load
  port**. It is not a grid-side CT reading.
- **IR 153 vs IR 232 vs IR 583.** All three come from one signed reading (bank `+0x88`): IR 583 is the unfiltered signed
  value, IR 232 the filtered outbound part, and IR 153 the filtered inbound part. The firmware does not report both
  directions at once, because the two features are mutually exclusive (12000XP manual p.43).
- **Signedness** of the 1 W power slots is untested (only positive seeds rendered). IR 153 is the exception: it is unsigned
  by construction (inbound magnitude only).

#### IR 153 — AC-couple power

12000XP.

**Writer chain (static, ceaa-07xx; the dynamic checks are under [Trace evidence](#trace-evidence-12000xp-ir-153-232-235)):**

1. **Source:** USART2 bank `0x2000ce5c+0x88` (`0x2000cee4`), a BE s32 from the
   safety CPU's tag-3 record (`sub_08025ab8`, store @`0x08025dec`). This is the
   Smart Load port's power in 0.1 W: positive means power flowing out to a smart
   load, negative means power flowing in from an AC-coupled inverter.
2. **AC-couple gate, [IR 77](#ir-77--acinputtype) bit 2** (`0x2000d0e6` bit 2, set in `sub_0801a678` at
   `0x0801a86a-0x0801a89c`). It is set only when HR 179 bit 11 **ACCoupleEn**
   (`0x2000c85c+0x23` bit 11) **and** `0x2000d9c8` bit 6 are both set. Bit 6 means
   "AC couple engaged". The AC-couple controller `sub_08035724` sets it only while
   ACCoupleEn is on, in one of two cases:
   - the SOC/voltage hysteresis has latched *on* and the state (IR 0) is `0x40`
     Battery off-grid. The hysteresis follows HR 120 DischgCtrlType: in volt mode
     it uses battery voltage against HR 222/223 (`0x2000dbc5`); in SOC mode it
     uses the BMS SOC against HR 220/221 (`0x2000dbc6`).
   - HR 21 bit 15 (FeedInGridEn) is set and IR 0 is one of `0x04`, `0x10`, `0x11`
     or `0x19`.
3. **Filter:** `sub_08018d44` (`0x08018da0-0x08018e16`). When the gate is set and
   bank `+0x88` is negative, `0x2000d9b0` (float) is updated as
   `0.95·prev + 0.05·(−bank+0x88)`, a first-order low-pass. If the gate is clear or
   the value is ≥ 0, it is forced to 0.
4. **Slot:** `sub_0801a1f0` @`0x0801a3e8` stores `(u32)d9b0` into `0x2000d160`
   (`0x2000d0e4+0x7c`). Negatives clamp to 0, so the slot is always a magnitude
   ≥ 0. The IR getter serves it **÷10 → 1 W**.
5. **Status flag:** right after that, `sub_0801a678` @`0x0801a8d2` sets **IR 77 bit 1**
   when bit 2 is set and the slot is non-zero.

The Smart Load direction mirrors this one. `0x2000d9b4` → `0x2000d164` (**IR 232
Psmart**) is the filtered *positive* part of the same `+0x88`, gated by
`0x2000d9c8` bit 5 (Smart Load engaged, set by `sub_08035590`). It is then
**capped** at the filtered total output power, bank `+0x64` (`d99c`, also served
raw as IR 527), at `0x08019712-0x08019724`. `Peps_port` (IR 211, `d9a0`) is the
filtered difference, total output − Psmart. IR 77 bit 4 = HR 179 bit 13
SmartLoadEn ∧ `d9c8` bit 5, and bit 3 = bit 4 ∧ Psmart ≠ 0. The AC-couple float `d9b0` also feeds the per-state power-balance arithmetic
in `sub_08018d44` (for states `0x40`, `0x04`, `0x88`).

**Where the HMI shows it.** No Data tab row shows it: `hmi_data_trace.py` lists no
row whose source is `0x2000d160`, and a read-watch over every Data tab and page saw
no Data filler read it. The **home screen** does draw it, but only while IR 77 bit 2
is set:

- `sub_0800bb04` (gated on `d0e6` bit 2) draws an extra **AC-couple block**: a
  PV-panel-plus-string-inverter icon with the slot's value printed in whole watts
  and a down arrow toward the inverter. The arrow animates when the slot is
  ≥ 501 (50.1 W). `sub_0800b1c8` moves the PV block aside to make room for it.
  There is **no text label**, only the icon and the `NNNNW` value.
- `sub_0800b51c` @`0x0800b704`: AC-couple power ≥ 50.1 W picks the same
  inverter ↔ grid arrow frames as **Prec** (IR 17, power into the inverter from AC).

The 12000XP manual's home-screen figure (Fig 14.2, 12000XP manual p.44) and its working-mode screens
(Table 14.2, 12000XP manual pp.46-47) show the normal layout only; they never show this block.

**Why a 12000XP usually reads IR 153 = 0.** All of these must hold before it reads
non-zero:

- AC Couple Enable is on (HR 179 b11).
- The controller has engaged it (SOC/volt at or below the HR 220-223 start
  threshold while in Battery off-grid, or the FeedInGridEn case above).
- Power is actually flowing *into* the Smart Load port (bank `+0x88` < 0).

If any of these fails, the firmware writes 0. Nothing is mis-detected. To see the
block on the factory HMI, the gate (IR 77 bit 2) must be set; a non-zero slot is
not enough.

#### Smart Load port controllers vs the manual (dynamic test)

12000XP. *("The manual" in this section is the 12000XP manual.)*

*Method:* factory image, Modbus over the reachable
register port (`ModbusDsp`). All settings go in as Modbus writes. The "physics"
is re-seeded at the top of each control pass (`sub_080359b8`), since no USART2
stream runs in the harness:

| input | where |
|---|---|
| battery voltage | bank `+0x0a`, 0.01 V |
| mode byte | bank `+0` (IR 0) |
| PV power | `+0x94`/`+0x98`, 0.1 W |
| port power | `+0x88` |
| total output | `+0x64` |
| record-fresh bits | `0x2000da3c` |
| BMS SOC | `0x2000d7b0`, with online bit `0x2000d7c3` b0 |

IR 77 / 153 / 232 / 583 / 597 were read back over Modbus. Two harness gaps had to be worked around:

- Internal-flash programming (the settings save after an HR write) spins on
  `FLASH_SR` BSY, so that register is modelled as "done".
- Long runs can hit the docs/28 return-into-RAM crash (an exception taken inside
  a Thumb IT block). The tests skip with that message when it happens. The factory-only tests
  `test_ac_couple_controller_and_ir153` and `test_smart_load_controller_and_ir232`
  pin the core of it.

**AC Couple (`sub_08035724` → `d9c8` b6 → IR 77 b2), with HR 179 b11 set:**

- **Voltage vs SOC follows HR 120 DischgCtrlType** (bits 4-5).
  - Use Volt (0): battery voltage, truncated to 0.1 V, is compared with HR 222 / 223.
    It latches on at **≤ start** (start 50.0 V: on at 50.09 V, off-state kept at
    50.10 V) and off at **≥ end** (on at 53.99 V, off at 54.00 V). This needs the
    tag-1 record fresh (`da3c` bit 2); with it stale the latch stays off.
  - Use SOC (1): the BMS SOC is compared with HR 220 / 221. It is on at
    **≤ start** (50 % on, 51 % off) and off at **≥ end** (89 % on, 90 % off). If
    the BMS is offline the latch is cleared.
- **State gate.** A latched start only engages in **Battery off-grid** (`0x40`).
  It stays off in `0x00`, `0x04`, `0x08`, `0x0c`, `0x10`, `0x14`, `0x80`, `0x88`
  and `0xc0`.
- **Second engage path.** **HR 21 b15 (Export to Grid)** engages the port in
  `0x04`, `0x10`, `0x11` and `0x19` whatever the SOC (95 % tested). It does not
  engage in `0x0c`, `0x14` or `0x40`.
- **No engage delay on the ARM.** The flag and IR 77 b2 follow on the next
  control pass. There is no counter on the path; three passes always sufficed.
  The engaged state leaves the ARM as `0x2000d810` b2, which is IR 597 b2 (set by
  `sub_0801ae14` when `d9c8` b5 or b6 is set). That byte is sent as byte
  `+0x13` of the DSP config push `sub_080273b4`. Read back: IR 597 is `0x07`
  while engaged and `0x03` when not. If the 12000XP manual's ~5-minute delay exists, it
  is downstream (DSP or safety CPU); it is not on the ARM.
- **IR 153 over Modbus:**

  | bank `+0x88` | after | IR 153 | IR 583 | IR 77 |
  |---|---|---|---|---|
  | −55550 | 220 passes | 5554 (≈ 5555 W) | `0xEA4D` = −5555 (signed s32 ÷10) | `0x26` |
  | −12345 | — | 1234 (÷10, truncated) | — | — |
  | +55550 (outbound) | — | 0 | — | `0x24` |
  | −12345, controller disengaged (55.0 V) | — | 0 | — | `0x20` |

  The filter ramps from 0: 277 at pass 3, 4014 at 27, 5127 at 52, 5436 at 77.
  IR 232 stays 0 throughout.

**Smart Load (`sub_08035590` → `d9c8` b5 → IR 77 b4), with HR 179 b13 set:**

- **Use Volt.** It latches on at **≥ start** (HR 213 54.0 V: 53.99 V off, 54.00 V
  on) and off at **< end** (HR 214 48.0 V: 48.00 V still on, 47.99 V off).
- **Use SOC.** It is on at ≥ HR 215 (89 % off, 90 % on) and off at < HR 216
  (60 % on, 59 % off). If the BMS is offline it is off.
- **PV gate**, evaluated every pass while latched: engaged only if
  ⌊(Ppv1 + Ppv2) / 100 W⌋ > HR 217. With start 0.5 kW: 600 W on, 599 W / 500 W /
  0 W off, and back on at 1000 W. **Off-grid states bypass the PV gate:** `0x40`
  and `0x80` stay engaged at 0 W PV; `0x04`, `0x14` and `0xc0` do not.
- **HR 179 b15 Grid Always On** engages the port in `0x04`, `0x10`, `0x11` and
  `0x19` with the latch off; not in `0x14` or `0x40`.
- **IR 232 over Modbus:**

  | bank `+0x88` | total out (`+0x64`) | IR 232 | IR 77 |
  |---|---|---|---|
  | +12345 | 3000 W | 1234 | `0x38` (bit 3 set) |
  | +55550 | 3000 W | 2999 | — |
  | +55550 | 2000 W | 2000 (the cap) | — |
  | −12345 (inbound) | — | 0 | `0x30` |

  When PV drops to 0 W on-grid it disengages: IR 77 `0x20`, IR 232 0. IR 153
  stays 0 throughout.

**Both enables.** A Modbus write of HR 179 with b11 and b13 together is
**refused** (validator `0x08021658`: `(v & 0x2800) == 0x2800` → exception 3), and
the register is unchanged. Single-bit writes are accepted. If both are forced in
RAM, each controller runs independently. In the AC conditions the AC side
engaged (IR 77 `0x26`, IR 153 1174 after 60 passes); with outbound power, IR 153
was 0. Only the Modbus path was tested; the HMI checkbox editor was not.

**Against the 12000XP manual (§13, 12000XP manual pp.43-44; settings p.58 Fig 14.25, p.59 Fig 14.28):**

| 12000XP manual | firmware | verdict |
|---|---|---|
| AC coupling engages when SOC/voltage gets **below** the start value | engages at **≤** start, and voltage is compared after truncation to 0.1 V | boundary detail |
| AC coupling stops once the battery is charged to the limit | the latch clears at ≥ end | matches |
| about 5 min before AC coupling turns on | no delay on the ARM side | not reproduced (downstream if it exists) |
| (not stated) | AC coupling only engages in Battery off-grid, or on-grid with Export to Grid on | gates the 12000XP manual does not describe |
| Smart Load on when PV **exceeds** Start PV power **and** SOC/voltage reaches start | latched on at ≥ start; PV must exceed start in 0.1 kW steps | matches |
| Smart Load off at end SOC/voltage | off only **below** end (at end it stays on) | boundary detail |
| Smart Load off when PV drops below Start PV power | matches on-grid | in off-grid `0x40`/`0x80` the PV gate is skipped |
| Smart Load and AC coupled input are exclusive (warning) | enforced on the Modbus write path (exception 3) | matches; the HMI editor was not tested |

#### Trace evidence (12000XP, IR 153, 232-235)

- **IR 153 writer (dynamic, 07 image):** a write-watch on `0x2000d104-0x2000d16f`
  after the cached boot shows every power-block slot written by `sub_0801a1f0`
  (IR 153's `d160` @`0x0801a3f0`, 182 passes in 20 M instructions). A read-watch while
  walking all Data tabs/pages with the slot seeded saw `d160` read only by
  `sub_0801a678` @`0x0801a8de` (the IR 77 bit 1 flag) and the overview
  `sub_0800b51c` @`0x0800b70a`; no Data filler read it.
- **IR 153 gate + source render (07 image; seeds re-applied at `0x0801a86a`, i.e.
  before the gate is computed, so the firmware derives `d160` itself):**
  - bank `+0x88 = −55550`, `c880 = 0x08` (HR 179 b11), `d9c8 = 0x40`, `d9b0 = 55550.0f`:
    the firmware computes `d160 = 55550` and IR 77 (`d0e6`) `= 0x26` (bits 1, 2, 5).
    The home screen shows the AC-couple block reading `5555W` with the Prec-direction
    arrow.
  - The same with `d9b0` starting from 0: the filter ramps up (`d160 = 54533` after
    ~12 M instructions); the block reads `5169W` mid-ramp.
  - `c880 = 0` (AC Couple off): `d160 = 0`, `d0e6 = 0x20`, normal home screen.
  - `d9c8 = 0` (not engaged): `d160 = 0`, `d0e6 = 0x20`.
  - bank `+0x88 = +55550` (outbound): `d160 = 0`, `d0e6 = 0x24` (gate set, power 0).
  - Seeding `d160 = 55550` directly at `sub_0800b51c` entry, without the gate, gives
    the same arrow frames as seeding `d120` (Prec), unlike idle or `d114` (Pinv);
    no number is printed.
- **Manual (12000XP, printed pages):** §13 Smart Port pp.43-44 (Smart Load and AC
  Couple are mutually exclusive on the one port; the inverter must be in standby to
  change the setting; about 5 min before AC coupling engages; up to 62.5 A
  AC-coupled input alongside 24 kW of MPPT PV; an off-grid unit does not export the
  coupled PV to the grid). Wiring: p.30 Fig 10.5 terminal A "Smart Load/AC
  Coupling". LCD settings: DisCharge p3/3 p.59 Fig 14.28. Monitor Center: p.70
  Fig 16.4. Display: Fig 14.2 p.44, no AC-couple area.
- **Render check (07 image):** LOAD tab with the RAM re-seeded at filler entry
  (`d164=11110, d150=22220, d158=33330, d168=44440`) → `Psmart: 1111W`,
  `Peps_port: 2222W`, `Pgrid_side: 3333W`, `Pload: 4444W`. Grid tab with
  `ce88=1201, ce8a=1199` → `VgridL1N: 120.1V`, `VgridL2N: 119.9V`. Register values
  for the same seeds follow from the getter transforms (÷10 / raw); not read back
  over the dongle in the same run.

#### The AC-couple block on the 18kPV home page (screenshot + LCD files)

A screenshot of a physical 18kPV's home page with AC couple running (the [second panel photo](../provenance.md#18kpv-ac-couple-screenshot),
`LCD Version: 14`, off-grid) shows the block: a PV-panel-over-string-inverter icon in a dashed box, top middle,
with `1407W` beside it and an animated arrow running down to the inverter. Matched against the V18 page-8 config
(`dgus.py vars --page 8`; the photo scales about 1.24 px per LCD px):

| on the screenshot | VP | LCD config | fed by |
|---|---|---|---|
| the icon | `505A` @308,91 | value 0 → icon 250 (an empty slot: nothing drawn), 1 → **icon 382**, which is this icon in the `48_` library | the AC-couple setting, `0x200089b7` bit 3 (HR 179 bit 11) only; `0x200098e0`, which the filler also reads, doesn't change it |
| `1407W` | `5056` @392,117 | u16 4.1 `kW` in our files, but **whole `W` on the panel** | IR 153 (`0x200098b8` ÷ 10) |
| the arrow under the icon | `50AA` @337,181 | animation | `0x200098e1` bit 1 = IR 77 bit 1 |

So the block is drawn **only once AC couple is enabled in settings**, and its number is IR 153. Seeding the source
`0x20009858` = 14070 with the setting on gives VP `5056` = 1407, the screenshot's figure; with the setting off the
icon and number are both blank (`505A` = 0, `5056` = 0), as on the [first panel photo](../provenance.md#18kpv-panel-photo).

What it settles, and what it doesn't:

- **Unit: proven on the panel itself.** The `Pgen` field renders whole watts with no decimal (`1407W`), not the
  config's `kW` 1 dp. The figures add up as watts: the off-grid unit takes 1407 W in on the GEN port and shows
  381 W of UPS load and 1066 W into the battery, 1447 W in all, about 3 % apart (the fields are sampled at
  different moments). So IR 153 is 1 W on the LCD's own rendering, no longer by way of IR 123.
- **Name: still one signal.** The icon says what the field is (AC-coupled solar), and the 18kPV manual describes
  AC-coupled solar entering on the GEN port once the `AC couple` setting is enabled (p.28, §7.6; the same in
  v2.4.2, v2.1 and v1.3.0). But no revision names or pictures a power reading for it, the same gap that keeps
  the 12000XP's IR 153 at medium. The screenshot is LCD evidence, not a reading against the dongle, so it isn't a
  second rating signal ([confidence scale](../provenance.md#confidence-scale)). On evidence alone IR 153 is **medium** on the 18kPV.

#### The 6000XP reads the Smart Load port power with the opposite sign

`tools/parity6k.py power|energy N --settings accouple` sets HR 179 bit 11 (ACCoupleEn) and the
controller's engaged flag bit 6 on both images (12000XP `0x2000d9c8`, 6000XP `0x200072cc`; the
AC-couple controller itself is not run), then pushes the same DSP frames. IR 77 bit 2 sets on both
(the classifiers' gates match instruction for instruction: 12k `0x0801a86a`, 6k `0x08013848`), but
without a sign correction IR 153, 233 and 234 **differ in every run**: wherever one image serves a non-zero AC-couple power,
the other serves 0.

The cause is in the power calculation's AC-couple filter. Both ARMs store the same frame field, DSP
tag 3 `+0x2b` BE32 (`tools/tag49_map.py`), in their bank: 12000XP `0x2000ce5c+0x88`, 6000XP
`0x20006a78+0x78`. Then:

| | 12000XP `sub_08018d44` | 6000XP `sub_08011dd8` |
|---|---|---|
| filter input | `bank+0x88` when **< 0**, negated (`0x08018db2`-`0x08018dc6`, × −1.0) | `bank+0x78` when **≥ 1**, as is (`0x08011e40`-`0x08011e4c`) |
| otherwise | float `0x2000d9b0` (the filter state) forced to 0 | float `0x200072b8` (the filter state) forced to 0 |

So the 12000XP counts power flowing **into** the port when the DSP sends a negative value, and the
6000XP when it sends a positive one.

**The two DSPs cancel this.** They fold this quantity into their output and grid powers with
opposite signs (the 12000XP DSP adds it where the 6000XP DSP subtracts it), so for one physical flow the
6000XP's value is the negative of the 12000XP's. With the field negated in the 6000XP's frame
(`--dsp-sign`), IR 153, 233, 234, 170 and the rest agree in 70/70 runs
([docs/56 §5](../../../56-6000xp-dsp-ingest-vs-12000xp.md#tag-3-0x2b-the-two-dsps-use-opposite-signs-2026-12)).
That is static DSP evidence, and no rule A kind covers a sign flipped on both sides, so rule A lifts nothing. The
owner published the three rows at high (provisional) instead, as on the 12000XP.

<a id="ir-232-on-the-6000xp"></a>

#### IR 232 on the 6000XP: the same calculation

The outbound half works like the inbound one above. Images: `ceaa-07xx` and `ccaa-xx12xx`.

| step | 12000XP | 6000XP |
|---|---|---|
| engage (thresholds, PV gate, HR 179 b15) | `sub_08035590` → `0x2000d9c8` bit 5 | `0x0801ae40` → `0x200072cc` bit 5, the same tests in the same order |
| filter, only while engaged | `bank+0x88` when **> 0** → float `0x2000d9b4` | `bank+0x78` when **< 0**, negated → float `0x200072bc` (`0x08011e9a`-`0x08011efc`) |
| served | `0x2000d164` ÷ 10 | `0x20006bb4` ÷ 10 |

- **Whole path from DSP frames** (`tools/parity6k.py power 70 --settings smartload --dsp-sign`, engaged flag forced):
  IR 232 and IR 77 agree in 70/70 runs, IR 232 non-zero in 17. IR 211 and 212, which subtract it, agree too.
- **With the engage controllers run for real** (`tools/parity6k.py port 300`, two seeds): random settings, battery, PV, mode and
  port power, many right at a threshold. IR 232 and IR 77 bits 3 and 4 agree in 600/600 steps (IR 232 non-zero in 104), and
  neither image breaks the rules documented [above](#smart-load-port-controllers-vs-the-manual-dynamic-test).
- **Control:** without the DSP sign, IR 232 and IR 77 bit 3 differ, so the result rests on the
  [static DSP finding](../../../56-6000xp-dsp-ingest-vs-12000xp.md#tag-3-0x2b-the-two-dsps-use-opposite-signs-2026-12). Bit 4 doesn't use it.
- **Not covered:** the runs write PV power and battery values into each image's RAM, and no real unit with a smart load has been read.
- **`ccaa-xx15xx`** has the same engage and flag code and serves IR 232 from its matching slot (static).

#### Older 12000XP firmware

The Smart Load *readings* are new in `07xx`; the *settings* aren't. `ceaa-06xx` has the engage controller (`0x0801ebc6`), but no
`Psmart:` label, and no read of the engaged bit like the ones `07xx` uses for IR 232 and IR 77 bit 4 was found (static, by code
pattern). IR 77 reads 0 there ([docs/54](../../../54-luxpower-vs-eg4-firmware.md)), and the real-unit captures, from a unit whose HR 9 is
`0x0200`, read IR 77 = 0 and IR 232 = 0 in every poll. So before `07xx`, expect 0 whatever the port does. IR 232 itself couldn't be
probed on `06xx`: the emulated image didn't answer.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **HR 222 and 223 on the XR 60 (factory):** [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py) (`make test-regressions`) `test_end_of_ac_coupling_by_voltage_can_be_set`.

### IR 77 — ACInputType

- **Bits 1-4:** [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py)
  `test_ac_couple_controller_and_ir153` (bit 2 thresholds and state gate, bits
  1/2 with inbound power) and `test_smart_load_controller_and_ir232` (bit 4
  thresholds, PV gate, off-grid bypass). Factory-only oracles, 12000XP image.
- **Bit 2 on the 6000XP:** no test yet; the evidence is two tool runs, `tools/parity6k.py engage` and
  `tools/seg6k.py accouple`.
- **Bits 3 and 4 on the 6000XP:** no test yet; `tools/parity6k.py port` probes both images.
- **Whole-surface parity (T23):** IR 77 is read on both images in
  [`test_regsweep.py`](../../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../../tests/regsweep_expected.py) and tracked as a
  **known-diff: ours-unpopulated IR** (factory `0x20`, ours `0` — not yet served). A
  focused oracle awaits the detection source being pinned (above).

### HR 213-217, 220-223 — smart load and AC couple thresholds

- **HR 213, 214, 217, 222, 223** (as controller inputs, Use-Volt mode): [`tests/test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) `test_ac_couple_controller_and_ir153` / `test_smart_load_controller_and_ir232`. SOC-mode thresholds (HR 215, 216, 220, 221) were checked by hand, not in a test.

### IR 153, 232-235 — AC couple and smart load power and energy

- **IR 153, IR 232 (and IR 77 b1-b4, IR 583):** [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py)
  `test_ac_couple_controller_and_ir153` (AC-couple threshold, state gate and
  readback, HR 179 b11|b13 refusal) and `test_smart_load_controller_and_ir232`
  (Smart Load threshold, PV gate, off-grid bypass, readback and total-output cap).
  Both are factory-only oracles; our firmware does not serve these registers yet.
  The 6000XP has no test, only a probe: `tools/parity6k.py port` (engage controllers, IR 232, IR 77 b3/b4, both images).
- **IR 233-235 (Eaccouple):** `test_energy_counter_integrands_and_mode_gates` in [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) (IR 153's slot is the integrand; mode gates).

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): the XR 60 settings that the app has went from medium to high.

### IR 77 — ACInputType

- 2026-12: bit 4 raised to high by user override on the 12000XP and 6000XP. On evidence the 6000XP had gone from low to medium,
  once its source was traced.
- 2026-12: 6000XP bit 2 raised from low to high (rule A plus LCD trace).
- 2026-12: 18kPV bit 2 raised from low to high, once its source was found to be HR 179 bit 11.
- 18kPV bit 0 raised from low to medium on the LCD trace.
- IR 77 was first thought to follow HR 146 LineMode; the T27 writes ruled that out.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): bit 0 on the 18kPV and bit 1 on the 12000XP went from medium to high.

### HR 213-217, 220-223 — smart load and AC couple thresholds

- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 201, HR 213, HR 214, HR 215, HR 216, HR 217, HR 220, HR 221, HR 222, HR 223 on the 6000XP went from medium to high.

### IR 153, 232-235 — AC couple and smart load power and energy

- **Corrected:** IR 153 was first listed as a "power slot, meaning not established", and IR 233-235 as a guessed "Esmart".
- **Corrected:** the 18kPV's `Pgen` was said to stay 0 in emulation; the run had seeded the wrong RAM.
- 2026-12, **corrected:** the 18kPV was said to have no GEN-port energy counter. IR 124-126 are that counter.
- 2026-12: IR 153's unit on the 18kPV was a conflict ([docs/31 Q16](../../../31-factory-quirks.md)); settled at 1 W, first through IR 123 and then
  on the panel screenshot.
- 2026-12, 6000XP: IR 211 and 212 raised from low to medium by rule A. IR 153 and 233-235 first stayed low under rule A, until
  the DSP sign was found; then the owner override raised them.
- 2026-12: IR 232 on the 12000XP raised from medium to high on the Lux SNA-US 12K manual's specification table. On the 6000XP its
  meaning is now traced; the evidence stays low, and the owner override raised it to high.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): the evidence for IR 153 on the 12000XP and 18kPV, and for IR 233-235 on the 12000XP, went from medium to high, so those user overrides were retired. The
  6000XP's stay: its evidence is low.
