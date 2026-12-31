# Grid import, export and peak shaving

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP HR 176; 18kPV IR 26-27, HR 103, 206-207, 218, 232; 6000XP IR 26-27, HR 176; XR 60 HR 103, 176, 206-212, 218-219, 232.

**Also on this subject:**

- [function-switches](function-switches.md): HR 21 b15 Export to grid; HR 110 b1 Fast zero export; HR 110 b5-6 CT ratio; HR 110 b10 Hybrid mode; HR 110 b12-13 CT ratio, upper part
- [function-switches-2](function-switches-2.md): HR 179 b0 Grid CT direction; HR 179 b6 Active-power command, enable; HR 179 b7 Grid peak shaving, enable; HR 226 b2 Grid CT connected; HR 226 b3 Run without grid

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 26 | Ptogrid | Export power | Power sent to the grid. 0 while importing. **12000XP:** 0 unless export is on (HR 21 bit 15), hybrid mode is on (HR 110 bit 10), HR 103 isn't 0 and the surplus is over 100 W; or AC couple is engaged; or HR 17 bit 0 is set. **18kPV:** From App 0x26, with HR 1 bit 0 on and bit 3 off: the mean of the last 100 samples, and 0 until there are 100. In parallel: the average of the CT readings of all units on the same phase. With a GridBOSS: its grid power divided by the number of units. **6000XP:** 0 unless export is on (HR 21 bit 15), hybrid mode is on (HR 110 bit 10), HR 103 isn't 0 and the surplus is over 100 W; or AC couple is engaged; or HR 17 bit 0 is set. | HMI trace |
| IR 27 | Ptouser | Import power | Power drawn from the grid. 0 while exporting. **12000XP:** With a generator on the AC input (IR 77 bit 0), this is the generator's power. **18kPV:** From App 0x26 averaged like IR 26. In parallel and with a GridBOSS as IR 26. | HMI trace |

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 103 | MaxBackFlow | Export (feed-in) power limit | Cap on the power sent out to the grid. It only matters while export is enabled (HR 21 bit 15). **12000XP:** Clearing HR 21 bit 15 on the screen zeroes it. **18kPV:** Refused unless HR 21 bit 15 is set. Clearing HR 21 bit 15, or setting HR 110 bit 1, zeroes it. **6000XP:** No screen or manual shows it, so its unit isn't traced. **XR 60:** Refused unless HR 21 bit 15 is set. Clearing HR 21 bit 15, or setting HR 110 bit 1 or 2, zeroes it. | HMI trace |
| HR 176 | MaxGridInputPower | Max grid input power | Cap on the power drawn from the grid. How the firmware keeps to it is not traced. **12000XP:** The limit is worked out as it runs. Setting HR 112 to a parallel type also sets this to 9990. The DSP uses it from version 0x09; before, the AC input limit is fixed at the rated power plus 12 kW (DSP 0x08) or missing. **18kPV:** 65535 is no limit. **6000XP:** The limit is worked out as it runs. Rating code 6 (HR 0 bits 5-7) accepts 90 and code 7 accepts 95, and in parallel there is no limit. The DSP uses it from version 0x12; before, the AC input limit is fixed. **XR 60:** 65535 is no limit. | HMI trace |
| HR 206 | PeakShavingPower1 | Grid peak shaving, power 1 | The most power to take from the grid while peak shaving, set 1. **18kPV:** Refused unless HR 179 bit 7 is set. The battery starts discharging when the grid import is 200 W under it (100 W up to DSP 0x1C), and charging is held back to keep the import 400 W under it (200 W). A value under 0.4 kW acts as 0.4 kW (0.2 kW from DSP 0x12 to 0x1C). **XR 60:** Refused unless HR 179 bit 7 is set. The battery starts discharging 200 W below it, and charging is cut to stay 400 W below it. **12000XP/6000XP:** Not served. | HMI trace |
| HR 207 | PeakShavingStartSOC1 | Grid peak shaving, start SOC 1 | Peak shaving starts at or below this SOC, when it goes by SOC, set 1. **XR 60:** Stops 5 points above it. **12000XP/6000XP:** Not served. | HMI trace |
| HR 208 | PeakShavingStartVolt1 | Grid peak shaving, start voltage 1 | Peak shaving starts at or below this battery voltage, when it goes by voltage, set 1. **XR 60:** Stops 2.0 V above it. HR 179 bit 10 selects voltage. **12000XP/6000XP:** Not served. | HMI trace |
| HR 209 b0-7 | PeakShavingT1StartHour | Peak shaving window 1 start, hour | The hour that peak-shaving window 1 starts. **18kPV:** Peak shaving can run only inside the window, once the battery is at or below its start SOC or voltage. While it runs, AC charge and charge first are off, unless the battery asks for a forced charge. **XR 60:** Peak shaving runs inside the window; the end isn't included. **12000XP/6000XP:** Not served. | HMI trace |
| HR 209 b8-15 | PeakShavingT1StartMinute | Peak shaving window 1 start, minute | The minute that peak-shaving window 1 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 210 b0-7 | PeakShavingT1EndHour | Peak shaving window 1 end, hour | The hour that peak-shaving window 1 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 210 b8-15 | PeakShavingT1EndMinute | Peak shaving window 1 end, minute | The minute that peak-shaving window 1 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 211 b0-7 | PeakShavingT2StartHour | Peak shaving window 2 start, hour | The hour that peak-shaving window 2 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 211 b8-15 | PeakShavingT2StartMinute | Peak shaving window 2 start, minute | The minute that peak-shaving window 2 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 212 b0-7 | PeakShavingT2EndHour | Peak shaving window 2 end, hour | The hour that peak-shaving window 2 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 212 b8-15 | PeakShavingT2EndMinute | Peak shaving window 2 end, minute | The minute that peak-shaving window 2 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 218 | PeakShavingStartSOC2 | Grid peak shaving, start SOC 2 | Peak shaving starts at or below this SOC, when it goes by SOC, set 2. Some sources call it the SOC at which peak shaving stops. **XR 60:** Stops 5 points above it. **12000XP/6000XP:** Not served. | HMI trace |
| HR 219 | PeakShavingStartVolt2 | Grid peak shaving, start voltage 2 | Peak shaving starts at or below this battery voltage, when it goes by voltage, set 2. Some sources call it the voltage at which peak shaving stops. **XR 60:** Stops 2.0 V above it. HR 179 bit 10 selects voltage. **12000XP/6000XP:** Not served. | HMI trace |
| HR 232 | PeakShavingPower2 | Grid peak shaving, power 2 | The most power to take from the grid while peak shaving, set 2. **18kPV:** Refused unless HR 179 bit 7 is set. Takes the place of HR 206 in window 2; the DSP gets whichever applies in the same byte. **XR 60:** Refused unless HR 179 bit 7 is set. **12000XP/6000XP:** Not served. | HMI trace |

<!-- End of the generated part. -->

## Behavior

### IR 26-27 — Ptogrid / Ptouser

- ⚠️ **Not on a GridBOSS.** IR 26 and 27 there are [the two legs of the signed grid power](gridboss-voltages-powers.md).
- **1 W per count, unsigned, on every model.** Import and export never show together: one of the two reads 0.
- **The names read backwards:** `Ptogrid` = export (inverter → grid), `Ptouser` = import (grid → house). IR 26, the lower
  number, is export, but the HMI lists `Pimport` first.
- **Export (IR 26) is gated on the 12000XP and 6000XP** and reads 0 with the default settings. It needs feed-in enabled (HR 21
  bit 15, HR 110 bit 10, HR 103 non-zero, surplus over 100 W), or AC couple engaged, or HR 17 bit 0
  ([export writer](#export-writer-and-its-gate)). Only the power calculation's export branch writes it (12000XP `0x08019804`,
  6000XP `0x08012798`).
- **On the 12000XP, IR 27 also carries generator draw** while a generator is on the AC input (IR 77 bit 0 = 1).

### HR 103 — MaxBackFlow (feed-in limit)

- **The unit depends on the model:** % on the 12000XP, 0.1 kW on the 18kPV, not traced on the 6000XP. A
  downstream map needs a per-model unit. HR 66/74/82 differ the same way ([Q17](../../../31-factory-quirks.md)).
- **Gated by HR 21 bit 15** (`FeedInGridEn`, export enable): the cap only matters while export is on.

### HR 176 — grid input power cap

> ⚠️ **HR 176's unit changed in a firmware update. Read HR 9 (high byte) before scaling or writing it.**
>
> | model | HR 9 high | HR 176 unit | 24 kW / 8 kW is |
> |---|---|---|---|
> | 12000XP | `0x03`-`0x06` | **1 W** | 24000 / 8000 |
> | 12000XP | `0x07` | **0.1 kW** | 240 / 80 |
> | 6000XP | `0x0D`, `0x10` | **1 W** | — / 8000 |
> | 6000XP | `0x12`, `0x14`, `0x15` | **0.1 kW** | — / 80 |
>
> The register gives no error when the wrong scale is written low: 240 on an older 12000XP is accepted and
> means **240 W**, not 24 kW. All archived versions are checked.
>
> **The DSP needs to know it too.** It uses HR 176 only from DSP `0x09` (12000XP) and `0x12` (6000XP), HR 10's low byte.
> Details: [by firmware version](#hr-176-and-177-by-firmware-version).

#### Rules a register map needs

- **HR 176 is in 0.1 kW, not the Modbus PDF's W**, on the 12000XP and 6000XP images rated here. On the 18kPV the 0.1 kW is the Monitor Center's; the firmware's own use of it isn't traced.
- **Older firmware keeps HR 176 in whole W, and allows a higher HR 177 on the 12000XP** ([by version](#hr-176-and-177-by-firmware-version)).
  A register map has to pick the scale by HR 9's high byte: 0.1 kW from `0x07` (12000XP) and `0x12` (6000XP).

### HR 206-212, 218-219 — grid peak shaving

- **The Modbus PDF's holding table ends at HR 198,** so the field names here are ours, from the HMI and LCD labels, and no
  field can rate very high.
- **Some fields exist on one model only:**

  | fields | 12000XP | 18kPV | 6000XP |
  |---|---|---|---|
  | HR 202, 203, 205-212, 218, 219 (forced-discharge stop, grid type and regulation, peak shaving) | — | served | — |

### HR 232 — peak-shaving power 2

⚠️ **On a GridBOSS, HR 224-322 are the smart-port settings** ([gridboss-smart-ports](gridboss-smart-ports.md)), nothing like the
fields below. Check the device type before you write any of them.

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 26 | Ptogrid | W | 1 | 0 | yes | low (user override) | yes (area 6, W with outbound arrows) |
| IR 27 | Ptouser | W | 1 | 0 | yes | very high | yes (area 6, W with inbound arrows) |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 103 | MaxBackFlow | % | 1 | 0 | yes | low (user override) | HMI 0-100; Modbus 0-255; Monitor Center 0-100 (0) |
| HR 176 | MaxGridInputPower | kW | 0.1 | 1 | yes | high | HMI 0-240; manual 0-240; Modbus 0-240, 0-9990 parallel (240); **before HR 9 high byte 0x07: whole W, Modbus 0-24000 (24000)** |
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
| HR 218 | PeakShavingStartSOC2 | — | — | — | no | n/a (not served) | — |
| HR 219 | PeakShavingStartVolt2 | — | — | — | no | n/a (not served) | — |
| HR 232 | PeakShavingPower2 | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 26-27 — Ptogrid / Ptouser

> Firmware: `ceaa-07xx`.

#### Where the data comes from

| reg | served from | shown as |
|---|---|---|
| IR 26 | u32 `0x2000d11c` (0.1 W) ÷ 10, truncated | Data › Grid p1 row 4 right `Pexport:`, 1 dp (`678.9W`); overview area 6, whole W, arrows **toward the pylon**, only when import is 0 |
| IR 27 | u32 `0x2000d118` (0.1 W) ÷ 10, truncated | Data › Grid p1 row 4 left `Pimport:`, 1 dp (`1234.5W`); overview area 6, whole W, arrows **toward the inverter**, whenever non-zero |

- **ARM-computed** grid-direction power ([`docs/22`](../../../22-arm-dsp-core-split.md)). IR 27 is the positive part of one
  **signed** bank word (`0x2000ce5c+0x7c`, 0.1 W, filtered).
- **A negative word (export) doesn't feed IR 26 by itself.** With the default settings it only lowers the load figure (IR 170).
  Emulated, not verified on hardware
  ([Load powers](load-power.md#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived)).
- **Generator:** when IR 77 bit 0 = 1 the overview swaps the pylon for the generator icon but still prints `0x2000d118`. There
  is no separate generator-power word on this image (IR 123 is not generator power, see
  [generator](generator.md)).
- **AC-First windows** influence grid routing but are evaluated ARM-side and surfaced separately (IR 126 bit 8). They are
  **not** pushed to the DSP ([`docs/25`](../../../25-modbus-register-spaces.md)).

#### Why these ratings

| field | basis |
|---|---|
| IR 26 | **low by user override** ([overrides](../provenance.md#user-overrides)). **Evidence alone: very high:** HMI `Pexport` + 12000XP manual p.50 (Fig 14.9, `0.0W`) + Modbus PDF p.8. All three say inverter → grid, in W. The manual expects it to read 0 on this off-grid unit |
| IR 27 | **very high:** HMI `Pimport` + 12000XP manual p.50 (Fig 14.9, `0.0W`) + Modbus PDF p.8. All three say grid → inverter, in W |

### HR 103 — MaxBackFlow (feed-in limit)

- **Served from:** u16 `0x2000c8f8` ÷ 10 (stored in 0.1 %, so HR 103 = 50 stores 500).
- **Shown as:** `Export Power Percent:`, Settings › Application p3/4 (Hybrid Setting) row 3, `47%`.
- **Writes:** 0-255 accepted and stored × 10; anything else gets exception 3. Use 0-100, the HMI's range.
  Clearing `Export to Grid` (HR 21 bit 15) on the HMI zeroes HR 103.
- **Side-effects:** persisted to config flash and pushed to the DSP, which limits export, in the config
  snapshot over the internal DSP link ([`docs/08`](../../../08-arm-dsp-config-protocol.md)).

**Why this rating**

- **low by user override: never publish** ([overrides](../provenance.md#user-overrides)). **Evidence alone: very high**, below.
- **Name and unit, very high:** the traced HMI row, the Lux SNA-US 12K manual p.33 (a percentage of the output
  sent to the grid) and the Modbus PDF (feed-in limit, %) agree. The 12000XP manual is silent.
- **Range, conflict:** see [Conflicts](#conflicts).
- **Link to HR 21 bit 15, medium:** firmware only.

### HR 176 — grid input power cap

#### HR 176 and 177 by firmware version

Measured in emulation (2026-12) with func 03/06 on each com image's USART3 slave, standalone (HR 112 = 0). A value over
the maximum is refused and the old one kept.

| com image | HR 9 high | HR 176 default | HR 176 accepted | HR 177 accepted |
|---|---|---|---|---|
| `ceaa-03xx_241104`, `-04xx_241219`, `-05xx_250325`, `-06xx_260117` (Lux) | `0x03`-`0x06` | **24000** | 0-24000 (**W**) | 0-**18000** |
| `ceaa-07xx_260214` | `0x07` | **240** | 0-240 (**0.1 kW**) | 0-**15000** |
| 6000XP `ccaa-xx0Dxx_240809`, `-xx10xx_250322` | `0x0D`, `0x10` | **9000** | 8000 yes, 8001 no (**W**) | 0-7370 |
| 6000XP `ccaa-xx12xx_250806`, `-xx14xx_260122`, `-xx15xx_260519` | `0x12`, `0x14`, `0x15` | **80** | 80 yes, 81 no (**0.1 kW**) | 0-7370 |

- The unit on the old images is inferred from the default and limit (24000 = the manual's 24000 W spec), the Modbus PDF's W,
  and a real 12000XP that serves 24000 and 18000 (owner report, 2026-12, firmware version not recorded). Their HMI has no
  `Max Grid In Power:` field to render it.
- **The 6000XP has no HR 176 before `0x0D`.** `0x0A`-`0x0C` read 0 and refuse a write with exception 2.
- **On the 6000XP the maximum follows the rating code** (HR 0 bits 5-7): 8 kW for 1-5, 9 kW for 6, and for 7 9 kW on `0x10` and 9.5 kW from `0x12`. There is no limit in parallel.
- **HR 177 accepts 0-7370 on all 6000XP versions** (emulated, `0x0A` to `0x15`).
- With HR 112 = 1 the 03-06 images store HR 176 = 24001 and HR 177 = 65534 too.
- EG4's 12000XP manual lowered the HR 177 limit from 18000 to 15000 W in v1.1.4 (2024-12), before the firmware did.

#### Writes and side-effects

- **HR 176/177 limits follow parallel mode** ([docs/52](../../../52-parallel-operation.md) §4). The maxima `0x2000d0f0` and
  `0x2000d0f2` are rewritten every cycle by `sub_0801af20`: 240 / 15000 standalone, **9990 / 65534** once HR 112 ≠ 0.
  That matches the 12000XP manual's "0-15,000 W single, 0-65,534 W parallel". Writing HR 112 = 1/3 also *sets*
  HR 176 = 9990 and HR 177 = 65534; writing HR 112 = 0 restores 240 / 15000. Dynamic: standalone HR 176 = 5000 and
  HR 177 = 40000 are refused, and both are stored with HR 112 = 1 (`tools/parallel_probe.py limits`).
- **Not characterised:** HR 176, 177, 179 and 180 have no boundary vectors in `wrsem_expected.py` and no `SETTINGS_MAP` slot.

#### Why these ratings (HR 176)

| field | basis |
|---|---|
| HR 176 | **high:** HMI, render-proven in 0.1 kW + the Monitor Center script fetched with this model's settings page, which shows a maximum AC input power setting on a 12000XP from firmware 07/09, our image's release. The page itself was fetched for older firmware and doesn't have it. The 12000XP manual doesn't describe the setting: its Common Tab 2 figure (p.53, Fig 14.18) is an older layout with only Set Time and Buzzer Enable. Its spec table gives max. AC input power 24000 W (p.4), which matches the 24.0 kW boot value |

### HR 232 — peak-shaving power 2

The Modbus ranges were measured in emulation (`tools/hr_write_order.py --model 12k`). They match the HMI editors' bounds, except HR 237. The
defaults are the 07 boot values; HR 246 boots as `0x8D8D` and HR 247 as 141.

#### Why these ratings (HR 232)

| field | basis |
|---|---|
| HR 232, other 224-252 | **n/a (not served):** constant 0 on ceaa-07xx |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 26 | Ptogrid | W | 1 | 0 | yes | very high | yes (grid W, VP `503A`) |
| IR 27 | Ptouser | W | 1 | 0 | yes | very high | yes (grid W, VP `503A`) |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 103 | MaxBackFlow | kW | 0.1 | 1 | yes | very high | manual 0-255; Modbus 0-255; Monitor Center 0-255; EG4 Connect 0-255 (0) |
| HR 176 | MaxGridInputPower | kW | 0.1 | 1 | no | high | Modbus 0-65535; Monitor Center 0-65535; EG4 Connect 0-65534 (65535) |
| HR 206 | PeakShavingPower1 | kW | 0.1 | 1 | yes | high | manual 0-255; Modbus 0-255; Monitor Center 0-255; EG4 Connect 0-255 (0) |
| HR 207 | PeakShavingStartSOC1 | % | 1 | 0 | yes | high | manual 0-100; Modbus 1-100; follows HR 105; Monitor Center 0-100; EG4 Connect 0-100 (50) |
| HR 208 | PeakShavingStartVolt1 | V | 0.1 | 1 | yes | high | manual 480-590; Modbus 401-590; follows HR 169; Monitor Center 400-590; EG4 Connect 480-590 (520) |
| HR 209 b0-7 | PeakShavingT1StartHour | h | 1 | 0 | yes | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 209 b8-15 | PeakShavingT1StartMinute | min | 1 | 0 | yes | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 210 b0-7 | PeakShavingT1EndHour | h | 1 | 0 | yes | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 210 b8-15 | PeakShavingT1EndMinute | min | 1 | 0 | yes | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 211 b0-7 | PeakShavingT2StartHour | h | 1 | 0 | yes | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 211 b8-15 | PeakShavingT2StartMinute | min | 1 | 0 | yes | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 212 b0-7 | PeakShavingT2EndHour | h | 1 | 0 | yes | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 212 b8-15 | PeakShavingT2EndMinute | min | 1 | 0 | yes | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 218 | PeakShavingStartSOC2 | % | 1 | 0 | yes | high | manual 0-100; Modbus 1-100; follows HR 105; Monitor Center 0-100; EG4 Connect 0-100 (50) |
| HR 219 | PeakShavingStartVolt2 | V | 0.1 | 1 | yes | high | manual 480-590; Modbus 401-590; follows HR 169; Monitor Center 400-590; EG4 Connect 480-590 (520) |
| HR 232 | PeakShavingPower2 | kW | 0.1 | 1 | yes | high | manual 0-255; Modbus 0-255; Monitor Center 0-255; EG4 Connect 0-255 (0) |

<!-- End of the generated part. -->

### IR 26-27 — Ptogrid / Ptouser

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 26 28` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 26 | u32 `0x20009874` ÷ 10, gated by byte `0x200088ee` | `5039` | Data › Grid (p14) `Pexport`, u16 5.0 digits `W` |
| IR 27 | u32 `0x20009878` ÷ 10, same gate | `5038` | p14 `Pimport`, 5.0 `W` |

Both also feed home-page VPs `503A` (grid power) and `504D`, which are unlabelled 4.1 `kW` fields in our `14_` files (LCD V18).
A physical FAAB-1Bxx panel shows them as whole `W`: `10527W` grid, `0W` house
([photo](../provenance.md#18kpv-panel-photo)).

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 26, name | **very high:** LCD `Pexport` + 18kPV manual p.47 (the home page shows grid export power; that is VP `503A`, proven to carry the same value with `trace18k.py`) + Modbus PDF |
| IR 27, name | **very high:** LCD `Pimport` + 18kPV manual p.47 (grid import power, same VP) + Modbus PDF |
| both, unit | **very high:** LCD Data › Grid `W`, 0 dp + 18kPV manual p.30 home figure `2W` beside the pylon + Modbus PDF 1 W. Our LCD files format the home field as `kW`, but the panel photo's `10527W` settles it as whole watts |

### HR 103 — MaxBackFlow (feed-in limit)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 103 104 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** byte `0x20008994`; same byte as VP `5114` high byte.
- **Shown as:** `Max Export to Grid(kW)`, u8 2.1 digits, on the export page (p56, p60 editable; p57, p61, p31 shown).
- **Writes:** 0-255 accepted.

**Why this rating**

- **Name and unit, very high:** the LCD and the 18kPV manual agree, and the Modbus PDF agrees on the meaning.
  Its % is only a unit difference, which doesn't count once the rendering proves the unit
  ([rule](../provenance.md#which-sources-can-earn-which-rating)).
- **Manual:** p.51 (Advanced Settings) says to enable `Export to Grid` and set the maximum export here; its
  figure shows the field beside `Export to Grid` and `Zero Export`, as on LCD page p56. p.62 (§10.1) defines it
  as the maximum export power, with a worked example in kW on p.63.
- **Decimals:** the serializer and VP `5114` carry the same byte (seeded), and the LCD formats it `2.1`, so 120
  reads `12.0` next to `(kW)`. That is plausible, since 12.0 kW is the rated output. Comparing a real unit's
  screen with the dongle would be the best remaining check of the decimal point.

### HR 176 — grid input power cap

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 176 181 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Why these ratings (18kPV, HR 176)

| field | basis |
|---|---|
| HR 176 | **name high:** the Monitor Center's 18kPV pages, `Max. AC Input Power(kW)`. **Unit high:** the Monitor Center 18kPV Working Mode page takes 0-6553.5 kW, which is a whole word in 0.1 kW, and shows anything above 6553.4 as no limitation. That fits the factory default of 65535. The firmware accepts any word, and no scale is traced in it. No LCD VP reads `0x20008a12` (every shadow filler checked), and the 18kPV manual has no grid-input-power cap (searched: max grid, grid input, import) |

### HR 206-212, 218-219 — grid peak shaving

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 199 256 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 206 | byte `0x20008a06` | `516F` hi | Discharge › Grid peak-shaving (p52, p53) `Power1(kW)` |
| HR 207 / 218 | bytes `0x20008a20` / `0x20008a38` | `5114` lo / `516F` lo | same page, `Start SOC1(%)` / `Start SOC2(%)` |
| HR 208 / 219 | u16 `0x20008a1e` / `0x20008a36` | `5115` / `511C` | same page, `Start Volt1(V)` / `Start Volt2(V)` |
| HR 209-212 | hour/minute byte pairs `0x20008a21`-`0x20008a28` | `5177`-`517A` (swapped) | same page, `Time1` start/end, `Time2` start/end |

- **HR 206-212, 218 and 219 are the grid peak-shaving settings,** with HR 232 ([grid-power](#18kpv)). HR 179 bit 7 enables them
  ([`function-switches-2`](function-switches-2.md#18kpv)).

#### Writes and side-effects (18kPV)

The gates were found by diffing the write handler's executed path for an accepted and a refused value.

- **HR 206 needs peak-shaving enabled.** The handler accepts a value ≤ 255 only while HR 179 bit 7
  (`Grid peak-shaving`) is set; otherwise every write gets an exception. So enable peak-shaving first, then write the power
  limits. Standby (HR 21 bit 9) makes no difference. The SOC, voltage and window registers are writable either way.

#### How peak shaving runs (18kPV)

✅ `sub_08010780` and `sub_08010658`, run on `FAAB-1Bxx` with `tools/settings18k.py arm` ([docs/70](../../../70-18kpv-settings-traced.md)).

- **Windows:** HR 209-210 with the limit HR 206, HR 211-212 with HR 232. The start minute is in, the end minute is out. The limit goes to the DSP only
  inside a window.
- **Start and stop:** inside a window it starts once the SOC is at or below HR 207 (218 in window 2), and stops 5 points above. With HR 179 bit 10 set it goes
  by voltage instead: HR 208 (219), and 2.0 V above.
- **While it runs, AC charge and charge first are off,** unless the battery asks for a forced charge. This is what the Monitor Center means by grid charging
  halting inside the window; the window alone doesn't stop it.
- **Off** while quick charge or quick discharge runs (HR 233 bits 0-1) or the battery asks for a forced charge.

#### Why these ratings (18kPV, HR 206-212, 218-219)

The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with
the same label counts as manual agreement even when the text skips it.

| field | basis |
|---|---|
| HR 206 | **high:** LCD `Power1(kW)` + 18kPV manual p.55 `Grid Peak-Shaving Power(kW)`, p.49 figure |
| HR 207, 208, 218, 219 | **high:** LCD `Start SOC1/2(%)`, `Start Volt1/2(V)` + 18kPV manual p.55 (`Start Peak-Shaving SOC 1/2`, `Volt 1/2`), p.49 figure |
| HR 209-212 | **high:** LCD `Time1` / `Time2` start and end + 18kPV manual p.55 `T1/T2 Start`, `T1/T2 End`, p.49 figure |

### HR 232 — peak-shaving power 2

#### Where each register lives (18kPV, HR 232)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 232 | byte `0x20008a07` | `5172` hi | Discharge › Grid peak-shaving (p52, p53) `Power2(kW)` |

- **HR 232 is a grid peak-shaving setting,** with HR 206-212, 218 and 219 ([grid-power](#18kpv)). HR 179 bit 7 enables them
  ([`function-switches-2`](function-switches-2.md#18kpv)).

#### Writes and side-effects (18kPV, HR 232)

The gates were found by diffing the write handler's executed path for an accepted and a refused value.

- **HR 232 needs peak-shaving enabled,** as HR 206 does: a value ≤ 255 is accepted only while HR 179 bit 7 is set
  ([details](#writes-and-side-effects-18kpv)).

#### Why these ratings (18kPV, HR 232)

The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with
the same label counts as manual agreement even when the text skips it.

| field | basis |
|---|---|
| HR 232 | **high:** LCD `Power2(kW)` + 18kPV manual p.55 `Grid Peak-Shaving Power2(kW)`, p.49 figure |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 26 | Ptogrid | W | 1 | 0 | yes | low (user override) | yes (area 8 (grid/generator), page 7; LCD traced) |
| IR 27 | Ptouser | W | 1 | 0 | yes | very high | yes (area 8 (grid/generator), page 7; LCD traced) |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 103 | MaxBackFlow | — | — | — | no | low (user override) | Modbus 0-255 (0) |
| HR 176 | MaxGridInputPower | kW | 0.1 | 1 | no | high (user override) | manual 0-90; Modbus 0-80 (80); **before HR 9 high byte 0x12: whole W, Modbus 0-8000 (9000)** |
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
| HR 218 | PeakShavingStartSOC2 | — | — | — | no | n/a (not served) | — |
| HR 219 | PeakShavingStartVolt2 | — | — | — | no | n/a (not served) | — |
| HR 232 | PeakShavingPower2 | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 26-27 — Ptogrid / Ptouser

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

#### Where each register lives (6000XP)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| IR 26 | Ptogrid | u32 `0x20006b6c` ÷ 10 | p.38 LCD area 8 `Grid Power` (one value for both directions; IR 26 and IR 27 both feed it) |
| IR 27 | Ptouser | u32 `0x20006b68` ÷ 10 | as IR 26 |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| IR 26 | Ptogrid | area 8 (grid/generator) page 7 of 9; seeding `0x20006b6c` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); IR 27 feeds the same page; each lights its own flow icon |
| IR 27 | Ptouser | area 8 (grid/generator) page 7 of 9; seeding `0x20006b68` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); IR 26 feeds the same page; each lights its own flow icon |

#### Why these ratings (6000XP)

IR 26 is **low by user override** ([overrides](../provenance.md#user-overrides)). On the evidence alone, both are **very high** through ARM-parity rule A, kind 3: the same DSP frames through both images' state classifier and power
calculation give the same served value, so the 12000XP's rating carries over
([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). The LCD trace and the 6000XP manual p.38
(`Grid Power`) agree.

| field | parity runs |
|---|---|
| IR 26 | same in 70/70 runs, non-zero in 13, with the same feed-in settings on both images: HR 21 b15 FeedInGridEn, HR 110 b10 hybrid mode, HR 103 MaxBackFlow (`tools/parity6k.py power --settings export`) |
| IR 27 | same in 70/70 runs, non-zero in 21 (`tools/parity6k.py power`), and in 70/70 with `--settings export`. Each image is given its own DSP's tag-0 version byte ([docs/56 §4.3](../../../56-6000xp-dsp-ingest-vs-12000xp.md#43-the-dsp-version-byte-picks-the-6000xps-grid-power-source-2026-12)) |

### HR 103 — MaxBackFlow (feed-in limit)

- **Served from:** u16 `0x20006448` ÷ 10.
- **Shown as:** nothing. It isn't on the emulated segment LCD, and the 6000XP manual v1.7.3 is silent.
- **Writes** (`tools/write6k.py`): 0-255; anything else gets exception 3.
- **Default:** 0 is what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

**Why this rating:** **low by user override: never publish** ([overrides](../provenance.md#user-overrides)). **Evidence alone: low:** the Modbus PDF is the only source for the name, and its % isn't confirmed on this model.

### HR 176 — grid input power cap

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

#### Where each register lives (6000XP, HR 176)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 176 | u32 `0x20006928` high half | silent (setting 35 isn't in its list) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 176 | MaxGridInputPower | setting 35 `P-grd`, area 5 (grid): seeding the low byte of u32 `0x20006928`'s high half (`0x2000692a`) with 37/86 shows 3.70/8.60, i.e. the register in 0.1 kW (code default 80 = 8.00); the Modbus PDF's unit is W, which the LCD contradicts as the 12000XP HMI does |

**Writes** (`tools/write6k.py`):

- **HR 176** accepts 0-80 (8.0 kW): the limit is RAM `0x20006b42`, which boot fills with 80.

#### Why these ratings (6000XP, HR 176)

| field | basis |
|---|---|
| HR 176 | **high by user override** ([overrides](../provenance.md#user-overrides)). **Evidence alone: medium:** LCD trace (setting 35 `P-grd`), in kW. The 6000XP manual is silent, and no Monitor Center page was fetched for this model. The Modbus PDF's W is contradicted by the LCD, as by the 12000XP HMI |

### HR 232 — peak-shaving power 2

#### Why these ratings (6000XP, HR 232)

| field | basis |
|---|---|
| HR 232, 246, 247, other 224-252 | **n/a (not served):** constant 0 on ccaa-xx12xx |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 26 | Ptogrid | W | 1 | 0 | no | high | no |
| IR 27 | Ptouser | W | 1 | 0 | no | high | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 103 | MaxBackFlow | kW | 0.1 | 1 | no | high | Modbus 0-4095; Monitor Center 0-540; EG4 Connect 0-180 (0) |
| HR 176 | MaxGridInputPower | kW | 0.1 | 1 | no | high | Modbus 0-65535; EG4 Connect 0-65534 (65535) |
| HR 206 | PeakShavingPower1 | kW | 0.1 | 1 | no | high | Modbus 0-255; Monitor Center 0-540; EG4 Connect 0-255 (0) |
| HR 207 | PeakShavingStartSOC1 | % | 1 | 0 | no | high | Modbus 1-100; follows HR 105; EG4 Connect 0-100 (50) |
| HR 208 | PeakShavingStartVolt1 | V | 0.1 | 1 | no | high | Modbus 751-1180; follows HR 169; Monitor Center 750-1180 (1000) |
| HR 209 b0-7 | PeakShavingT1StartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 209 b8-15 | PeakShavingT1StartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 210 b0-7 | PeakShavingT1EndHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 210 b8-15 | PeakShavingT1EndMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 211 b0-7 | PeakShavingT2StartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 211 b8-15 | PeakShavingT2StartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 212 b0-7 | PeakShavingT2EndHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 212 b8-15 | PeakShavingT2EndMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 218 | PeakShavingStartSOC2 | % | 1 | 0 | no | high | Modbus 0-100; follows HR 105; EG4 Connect 0-100 (50) |
| HR 219 | PeakShavingStartVolt2 | V | 0.1 | 1 | no | high | Modbus 751-1180; follows HR 169; Monitor Center 750-1180 (1000) |
| HR 232 | PeakShavingPower2 | kW | 0.1 | 1 | no | high | Modbus 0-255; Monitor Center 0-540; EG4 Connect 0-255 (0) |

<!-- End of the generated part. -->

### IR 26-27 — Ptogrid / Ptouser

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 26 | `0x2000d572` u8, `0x2000e840` u32 |
| IR 27 | `0x2000d572` u8, `0x2000e844` u32 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 26, IR 27 | **high:** Monitor Center (XR 60) shows `pToGrid(W)` and `pToUser(W)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), and each adds up to its export or import counter. Also its word adds up to 0.1 kWh in the matching export/import energy counter, which gives the unit. Which way is export rests on the Modbus PDF |

### HR 103 — MaxBackFlow (feed-in limit)

#### Where each register lives (XR 60, HR 103)

| reg | served from |
|---|---|
| HR 103 | `0x2000d6fc` u16 |

#### Why these ratings (XR 60, HR 103)

| field | basis |
|---|---|
| HR 103 | **high:** EG4 Connect (XR 60) has "Grid Sell Back Power" here. Also the manual names a maximum export power in kW. Black-box (`tools/xr60_trace.py scales`): 0.1 kW, sent to the DSP as a percentage that reaches 100 at 180 on an 18.0 kW unit |

### HR 176 — grid input power cap

#### Where each register lives (XR 60, HR 176)

| reg | served from |
|---|---|
| HR 176 | `0x2000d696` u16 |

### HR 206-212, 218-219 — grid peak shaving

#### Where each register lives (XR 60, HR 206-212, 218-219)

| reg | served from |
|---|---|
| HR 206 | `0x2000d68a` u8 |
| HR 207 | `0x2000d6a4` u8 |
| HR 208 | `0x2000d6a2` u16 |
| HR 209 | `0x2000d6a6` u8, `0x2000d6a5` u8 |
| HR 210 | `0x2000d6a8` u8, `0x2000d6a7` u8 |
| HR 211 | `0x2000d6aa` u8, `0x2000d6a9` u8 |
| HR 212 | `0x2000d6ac` u8, `0x2000d6ab` u8 |
| HR 218 | `0x2000d6bc` u8 |
| HR 219 | `0x2000d6ba` u16 |

#### Why these ratings (XR 60, HR 206-212, 218-219)

| field | basis |
|---|---|
| HR 209, HR 210, HR 211, HR 212 | **high:** EG4 Connect (XR 60) has "Window 1 Start", "Window 1 End", "Window 2 Start", "Window 2 End" here. Also black-box on the ARM (`tools/xr60_trace.py armonly`): peak shaving runs inside these two windows, end time excluded. The manual's Peak Limit block has a start and end time |
| HR 206 | **high:** EG4 Connect (XR 60) has "Max Power" here. Also black-box on the ARM and DSP together (`tools/xr60_behave.py peak`): in 0.1 kW, the grid import to stay under in window 1. The battery starts discharging 200 W below it, and charging is cut to keep import 400 W below it. The meaning fits the manual's Peak Limit block. Writes are refused until HR 179 bit 7 is set |
| HR 207, HR 218 | **high:** EG4 Connect (XR 60) has "Start Shaving SOC" here. Also black-box on the ARM (`tools/xr60_trace.py armonly`): peak shaving starts at or below this SOC and stops 5 points above it, in window 1 and window 2. The manual's Peak Limit block has a SOC threshold |
| HR 208, HR 219 | **high:** the Monitor Center writes it as `_12K_HOLD_GRID_PEAK_SHAVING_VOLT` and `…_VOLT_2`, and its scripts give the XR 60 a range of its own, 75-118 V ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM (`tools/xr60_trace.py armonly`): with HR 179 bit 10 set, peak shaving starts at or below this battery voltage and stops 2.0 V above it, in window 1 and window 2 |

### HR 232 — peak-shaving power 2

#### Where each register lives (XR 60, HR 232)

| reg | served from |
|---|---|
| HR 232 | `0x2000d68b` u8 |

#### Why these ratings (XR 60, HR 232)

| field | basis |
|---|---|
| HR 232 | **high:** EG4 Connect (XR 60) has "Max Power" here. Also black-box on the ARM (`tools/xr60_trace.py armonly`): the same limit as HR 206, for peak-shaving window 2. Writes are refused until HR 179 bit 7 is set |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 103 | MaxBackFlow | — | — | — | no | n/a (inherited) | Modbus 0-255 (120) |
| HR 176 | MaxGridInputPower | — | — | — | no | n/a (inherited) | Modbus 0-65535 (65535) |
| HR 206 | PeakShavingPower1 | — | — | — | no | n/a (inherited) | Modbus 0-255 (0) |
| HR 207 | PeakShavingStartSOC1 | — | — | — | no | n/a (inherited) | Modbus 11-100 (50) |
| HR 208 | PeakShavingStartVolt1 | — | — | — | no | n/a (inherited) | Modbus 400-590 (520) |
| HR 209 b0-7 | PeakShavingT1StartHour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 209 b8-15 | PeakShavingT1StartMinute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 210 b0-7 | PeakShavingT1EndHour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 210 b8-15 | PeakShavingT1EndMinute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 211 b0-7 | PeakShavingT2StartHour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 211 b8-15 | PeakShavingT2StartMinute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 212 b0-7 | PeakShavingT2EndHour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 212 b8-15 | PeakShavingT2EndMinute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 218 | PeakShavingStartSOC2 | — | — | — | no | n/a (inherited) | Modbus 11-100 (50) |
| HR 219 | PeakShavingStartVolt2 | — | — | — | no | n/a (inherited) | Modbus 400-590 (520) |

<!-- End of the generated part. -->

### HR 103 — MaxBackFlow (feed-in limit)

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **Nothing uses it.** A write to HR 21 with bit 15 clear sets it to 0, as on the inverters.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

### HR 176 — grid input power cap

#### Why these ratings (GridBOSS, HR 176)

| field | basis |
|---|---|
| HR 177 | **high:** traced to the CAN frame; GridBOSS manual v2.0.8 §10.1 (its Monitor Center chapter) has `Gen Rated Power(kW)` 0-25.5, and the 0.1 kW scale is what makes the byte fit that range |
| HR 179 b9, b10 | **high:** both controllers were run in emulation with each value, and §10.1 has the choice of control by voltage or SOC |
| HR 179 b5 | **high:** the ×10 is in both protection routines, and the Modbus PDF names the bit |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |
| the rest | **n/a (not served):** the settings serializer never fills this number in |

### HR 206-212, 218-219 — grid peak shaving

#### Why these ratings (GridBOSS, HR 206-212, 218-219)

| field | basis |
|---|---|
| HR 203, HR 205 | **low:** the effect was run in emulation, but the names come from the 18kPV screen. The Modbus PDF and the GridBOSS manual don't have them, and the site's GridBOSS page doesn't offer them |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### IR 26-27 — Ptogrid / Ptouser

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 26 Ptogrid | Modbus PDF p.8 | `Ptogrid` | export power to the grid, 1 W |
|  | 12000XP HMI | `Pexport:` Data › Grid p1; overview area 6 power with arrows toward the pylon (only when import is 0) | 0.1 W, 1 dp on the Data tab; whole W on the overview |
|  | 12000XP manual p.50, p.44 | `Pexport` (Grid tab); area 6 | power from the inverter to the grid; should read 0 on this off-grid inverter |
|  | Lux SNA-US 12K manual p.29 | `Grid (1)` (Data page) | the page carries the power the inverter sends to the grid |
|  | 18kPV LCD | `Pexport` Data › Grid (p14); home (p8) grid power | whole W |
|  | 18kPV manual p.47, p.30; LCD Menu Map p.14 | home page grid import/export power; home figure `2W` beside the pylon; `Pexport` (glossary) | power exported to the grid, in W |
|  | 6000XP LCD | area 8 (grid/generator), page 7 (no label), with its own flow icon | kW, 2 dp |
|  | 6000XP manual p.38 | `Grid Power` (area 8 cycle) | one grid power reading; direction not stated |
|  | Monitor Center Overview p.12, p.14, p.10 | `pToGrid(W)` (Chart › AC Side); `PtoGrid/PtoUser` (Data History); `Grid` (Input & Output Power chart, C) | the power being exported to the grid; the history pair is for checking that the CT is wired right |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29 | `pToGrid` / `pToGrid (W)`; `PtoGrid/PtoUser` | power fed into the grid |
| IR 27 Ptouser | Modbus PDF p.8 | `Ptouser` | import power from the grid, 1 W |
|  | 12000XP HMI | `Pimport:` Data › Grid p1; overview area 6 power with arrows toward the inverter (shown whenever non-zero) | as IR 26 |
|  | 12000XP manual p.50, p.44 | `Pimport` (Grid tab); area 6 | power from the grid into the inverter |
|  | Lux SNA-US 12K manual p.29 | `Grid (1)` (Data page) | the page carries the power the grid sends to the inverter |
|  | 18kPV LCD | `Pimport` Data › Grid (p14); home (p8) grid power | whole W |
|  | 18kPV manual p.47, p.30; LCD Menu Map p.14 | home page grid import/export power; home figure; `Pimport` (glossary) | power imported from the grid, in W |
|  | 6000XP LCD | area 8 (grid/generator), page 7, with its own flow icon | kW, 2 dp |
|  | 6000XP manual p.38 | `Grid Power` (area 8 cycle) | as IR 26 |
|  | Monitor Center Overview p.12, p.14, p.10 | `pFromGrid(W)` (Chart › AC Side); `PtoGrid/PtoUser` (Data History); `Grid` (Input & Output Power chart, C) | the power being drawn from the grid |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.61; 6000XP manual v1.1.7 p.29 (v1.6.3 p.37) | `PtoGrid/PtoUser`; `pFromGrid (W)` | power fed from the grid to the inverter |

| field | our description vs the Monitor Center |
|---|---|
| IR 26 Ptogrid | adds: the 1 W scale and the 12000XP's always-0 export |
| IR 27 Ptouser | adds: the 1 W scale, and that the 12000XP reports generator draw here too |

#### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 26 (`0x0801e640`) = `u32 [0x2000d0e4+0x38]` (`0x2000d11c`) `udiv 10`; case 27 = `[+0x34]` (`0x2000d118`) `udiv 10`.
- **HMI end:** Grid-tab rows `Pimport:` ← `0x2000d118`, `Pexport:` ← `0x2000d11c`, raw, fmt 3 (0.1 W). Overview `sub_0800b51c` loads `[+0x34]` (import) and falls back to `[+0x38]` (export) only if import is 0, prints digits 5..1 + `W` (whole W), and picks the arrow direction from which one is shown.
- **Render check** (seeds re-applied at draw entry): `d118=12345`, `d11c=6789` → Data tab `Pimport: 1234.5W`, `Pexport: 678.9W`; overview `1234W` with inbound arrows; with `d118=0` the overview shows `678W` with outbound arrows.

#### Export writer and its gate

`sub_08018d44` stores the IR 26 slot (`0x2000d11c`) at `0x0801a39e`, from the stack float `sp+0x6c` through f2uiz, so negatives
serve 0. That float is set at only two places:

| set at | condition |
|---|---|
| `0x08019800` | HR 17 bit 0 (`0x2000c876` bit 0), or status `0x2000d0e4+0xa1` ≠ 0 |
| `0x08019834` | HR 21 bit 15 and HR 110 bit 10 (both in u32 `0x2000c86f`, mask `0x04008000`), with HR 103 (`0x2000c8f8`) ≠ 0 and a surplus over 1000 × 0.1 W; or IR 77 bit 2 (AC couple) |

- **6000XP:** its power calculation `sub_08011dd8` has the same branch at `0x08012780`-`0x080127c8`, with the same settings
  offsets (block `0x200063ac`).
- **Dynamic check:** `tools/parity6k.py power|energy N --settings export` sets those HRs on both images (read back through each
  HR getter). IR 26, 36 and 56 then move and agree, and IR 36/56-57 integrate IR 26. The default emulator settings meet none of
  the conditions, so IR 26 stays 0 there.
- **AC-couple path (emulated, 12000XP, HR 0 = `0x1ac1`, HR 110 bit 10 off, state `0x11`, grid word held at -1 kW):** IR 26 reads
  about 920 W (its filter still settling) with HR 179 bit 11 and HR 21 bit 15 both on, and 0 with either or both off. So a 0
  doesn't prove that nothing flows to the grid.
- **Real 12000XP:** the [dongle captures](../provenance.md#real-unit-dongle-captures) read IR 26, 36 and 56-57 = 0 with
  IR 58-59 = 6323 (632.3 kWh imported). That unit has no PV, so it had little to export.

### HR 103 — MaxBackFlow (feed-in limit)

#### Labels by source (HR 103)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 103 MaxBackFlow | Modbus PDF p.20 | `MaxBackFlow` | feed-in grid power setting, %, 0-100 |
|  | 12000XP HMI | `Export Power Percent:` Settings › Application p3/4 (Hybrid Setting) | 1 %, editor 0-100, next to `Export to Grid` |
|  | 18kPV LCD | `Max Export to Grid(kW)` export page (p56, p60) | 0.1 kW entry, default 12.0 |
|  | 18kPV manual p.51, p.62 | `Max Export to Grid(kW)` | the most power allowed out to the grid; needs `Export to Grid` on and a value above 0 |
|  | Lux SNA-US 12K manual p.33 (12000XP) | — (Application (3) prose) | the share of output that may go to the grid |
|  | Monitor Center Overview p.20, p.29; 18kPV manual v2.4.2 p.43, p.47 | `Grid Sell Back Power(kW)` | with Grid Sell Back on, the cap on power fed to the grid |

| field | our description vs the Monitor Center |
|---|---|
| HR 103 MaxBackFlow | corrects: on the 12000XP the field is a %, not kW; agrees for the 18kPV. Adds: the HR 21 link and ranges |

All of these names are the same setting. The 12000XP HMI's Hybrid Setting page (Hybrid Mode, Export to Grid,
Export Power Percent, Grid CT Connection) is missing from the front-panel (p.54-55, 3 Application pages) and portal
chapters of the 12000XP manual. Searched: export, feed-in, hybrid, percent, sell. That manual calls the unit an
off-grid inverter that can't sell back (p.20).

#### Trace evidence

12000XP:

- **Modbus end:** HR getter `sub_0801d48c` case 103 returns `0x2000c85c+0x9c` ÷ 10 (probe `0x1234 → 0x01d2`). Write
  path `sub_0801f596`: a value `< 0x100` is stored `× 10`, else exception 3 (storage unit: doc 23).
- **HMI end:** row drawer `sub_0800873a` shows `+0x9c ÷ 10` with limits 0-100; edit callback `sub_0800871a` stores
  `value × 10`. The `Export to Grid` editor `sub_080086c2` writes word bit 15 at `+0x13` (HR 21) and zeroes
  `+0x9c` when cleared.
- **Render check:** seeded `+0x9c = 470` (with HR 21 bit 15 set) → p3 shows `Export to Grid: ✓`,
  `Export Power Percent: 47%`; the same RAM serves HR 103 = 47.

#### Conflicts

- **12000XP range:** the HMI editor and the Modbus PDF stop at 100, but the firmware's own Modbus write path accepts
  up to 255. The HMI clamp is authoritative for valid use. The Lux manual gives no range.

### HR 176 — grid input power cap

#### Labels by source (HR 176)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 176 MaxGridInputPower | Modbus PDF p.25 | `MaxGridInputPower` | maximum grid input power, W, no range |
|  | 12000XP HMI | `Max Grid In Power:` Settings › Common p2/2 row 4 | editable, 0.1 kW |
|  | 12000XP manual p.4 (spec table) | `MAX. AC INPUT POWER` | 24000 W spec value; doesn't name a setting |
|  | 6000XP LCD | setting 35 `P-grd` (area 5) | 0.1 kW |
|  | Monitor Center Overview p.21, p.28; 18kPV manual v2.4.2 p.48 | `Max. AC Input Power(kW)` | the inverter trims its charge power from the measured load so the AC input stays under this limit |

| field | our description vs the Monitor Center |
|---|---|
| HR 176 MaxGridInputPower | adds: the 0.1 kW scale and the per-model write limits; its charge-trimming behaviour is not traced |

### HR 206-212, 218-219 — grid peak shaving

#### Labels by source (HR 206-212, 218-219)

| field | source | label | what it says (our words) |
|---|---|---|---|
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

| field | our description vs the Monitor Center |
|---|---|
| HR 206 PeakShavingPower1 | adds: unit, range and the HR 179 b7 write gate |
| HR 207 PeakShavingStartSOC1 | adds: range |
| HR 208 PeakShavingStartVolt1 | adds: range |
| HR 209 PeakShavingT1Start | adds: byte encoding |
| HR 210 PeakShavingT1End | adds: byte encoding |
| HR 211 PeakShavingT2Start | adds: byte encoding |
| HR 212 PeakShavingT2End | adds: byte encoding |
| HR 218 PeakShavingStartSOC2 | conflicts with the Menu Map / v2.4.2 on start vs stop; not settled |
| HR 219 PeakShavingStartVolt2 | as HR 218 |

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

#### Conflicts (HR 206-212, 218-219)

- **HR 218 and 219, start or stop:** the 18kPV manual p.55 and the Monitor Center Overview call set 2 a second start point;
  the LCD Menu Map and 18kPV manual v2.4.2 say it is where peak-shaving stops. The role isn't traced.

### HR 232 — peak-shaving power 2

#### Labels by source (HR 232)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 232 PeakShavingPower2 | 18kPV LCD | `Power2(kW)` Discharge › Grid peak-shaving (p52, p53) | editable, 0.1 kW |
|  | others | — | the manual, Menu Map and Monitor Center rows are the same as for [HR 206](#labels-by-source-hr-206-212-218-219) |

| field | our description vs the Monitor Center |
|---|---|
| HR 232 PeakShavingPower2 | adds: unit, range, write gate |

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **HR 176 on the 6000XP (factory):** [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py) (`make test-regressions`) `test_grid_power_limit_survives_a_restart`: lost on App `12`, kept on `10`, `14` and `15`.

### IR 26-27 — Ptogrid / Ptouser

- **Load-power derivation (factory oracle):** `test_load_power_derivation` in [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) seeds the signed safety-CPU bank words and checks IR 27 (positive grid word) and IR 26 (0 for a negative one) on-grid and off-grid.
- **IR 26 / IR 27 (Ptogrid/Ptouser):** ARM-computed, scaled on serve (T07) — [`test_telemetry.py`](../../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../../tests/telemetry_contract.py) confirm `IR = (uint16_t)(internal_0.1W / 10)`. Host [`test_telemetry.c`](../../../../tests/test_telemetry.c).

### HR 103 — MaxBackFlow (feed-in limit)

- **Flash persistence (T03):** HR 103 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../../tests/test_arm_sim.py)).
- **DSP config-push grid-charge slot (T10):** the per-block filler packs HR 103 (feed-in limit %) into the ARM→DSP config frame at block 3 @0x1c (single byte). Differentially verified ours==factory in [`test_dsp_push.py`](../../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH` in [`dsppush_contract.py`](../../../../tests/dsppush_contract.py)); see [block-03_06-gridcharge-slots.md](../../ARM-USART3-DSP/block-03_06-gridcharge-slots.md).

### HR 176 — grid input power cap

- HR 176, 179 (other bits): **no test yet.** They are not in `wrsem_expected.py`, `SETTINGS_MAP`, or any contract.

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): the XR 60 settings that the app has went from medium to high.
- 2026-12, the [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12) was narrowed (owner decision): the Overview is background only, and a page fetched for a
  model counts like its manual. HR 176 on the 6000XP went from high to medium, then back to high by user override. On the 12000XP it stays high, on the site's script for that model.

### IR 26-27 — Ptogrid / Ptouser

- 2026-12, [user override](../provenance.md#user-overrides): IR 26 on the 12000XP and 6000XP went from very high to low.
- 2026-12: IR 26 and IR 27 on the 6000XP raised from high to very high by ARM-parity rule A. The 6000XP manual's one
  `Grid Power` value was first taken as import only, until the LCD trace showed both registers feed it.
- 2026-12: IR 26's writer on the 12000XP was called unidentified, because every emulated case read 0.
  `tools/parity6k.py --settings export` found it ([export writer](#export-writer-and-its-gate)).
- 18kPV unit raised from high to very high, once the panel photo showed whole watts where our LCD files say `kW`.

### HR 103 — MaxBackFlow (feed-in limit)

- 2026-12, [user override](../provenance.md#user-overrides): the 12000XP (was very high) and 6000XP (low on evidence too) are never published.
- 2026-12: 12000XP name and unit raised from medium to very high, once the LuxPower twin manual counted as a
  manual source ([rule](../provenance.md#luxpower-twin-manuals-owner-decision-2026-12)).
- 18kPV raised from conflict to very high: the % vs kW difference with the Modbus PDF stopped counting once the
  rendering proved the unit.
- 2026-12: the GridBOSS section was added.

### HR 176 — grid input power cap

- 2026-12, [Working Mode pages](../../../65-monitor-center-working-mode.md): the 18kPV's unit went from medium to high, with a scale of 0.1 kW.
- 2026-12: added HR 176/177 by firmware version. The 0.1 kW scale had been stated for all 12000XP and 6000XP firmware.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision): raised from medium to
  high: HR 176 on all three models (18kPV: name only) and HR 179 b2, b8, b11-b15 on the 6000XP.
