# PV input

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 18kPV HR 20, 22; XR 60 HR 20, 22.

**Also on this subject:**

- [function-switches](function-switches.md): HR 21 b12 PV insulation check; HR 110 b12-13 PV CT ratio
- [function-switches-2](function-switches-2.md): HR 179 b1 PV CT direction; HR 179 b14 Rapid shutdown, disable

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 1 | Vpv1 | all | PV1 voltage | Voltage of PV input 1 (MPPT 1). **12000XP:** The safety CPU's own sample, not the MPPT controller's reading. | HMI trace |
| IR 2 | Vpv2 | all | PV2 voltage | Voltage of PV input 2 (MPPT 2). **12000XP:** The safety CPU's own sample, not the MPPT controller's reading. | HMI trace |
| IR 3 | Vpv3 | 12000XP, 18kPV, XR 60 | PV3 voltage | Voltage of PV input 3 (MPPT 3). **12000XP:** Not served. | HMI trace |
| IR 3 | VbusPvController | 6000XP | DC bus voltage, PV controller | The DC bus voltage as the PV controller measures it. Compare IR 38. The name is ours. **6000XP:** There is no third PV input. | firmware trace |
| IR 7 | Ppv1 | all | PV1 power | Power of PV input 1 (MPPT 1). **12000XP:** Worked out from voltage and current. **18kPV:** A negative value reads as 65535. | HMI trace |
| IR 8 | Ppv2 | all | PV2 power | Power of PV input 2 (MPPT 2). **12000XP:** Worked out from voltage and current. **18kPV:** A negative value reads as 65535. | HMI trace |
| IR 9 | Ppv3 | all | PV3 power | Power of PV input 3 (MPPT 3). **12000XP/6000XP:** Not served. | HMI trace |

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 20 | PVInputModel | PV input mode | How the PV inputs are wired. **12000XP:** 0 = DC source input; 3 = both MPPTs on one string; 4 = two separate strings. Any other value becomes 4 at boot. **18kPV:** 0 = No PV; 1 = PV1 only; 2 = PV2 only; 3 = PV3 only; 4 = PV1 and PV2 separate; 5 = PV1 and PV3 separate; 6 = PV2 and PV3 separate; 7 = PV1, PV2 and PV3 separate. On App 0x2A only the low byte is the setting; mask the rest. **6000XP:** 0 = DC source input; 3 = both MPPTs on one string; 4 = two separate strings. The screen shows other values as blank. **XR 60:** 0 = No PV; 1 = PV1 only; 2 = PV2 only; 3 = PV3 only; 4 = PV1 and PV2 separate; 5 = PV1 and PV3 separate; 6 = PV2 and PV3 separate; 7 = PV1, PV2 and PV3 separate. The names are the Modbus PDF's. No value was seen to change anything. | HMI trace |
| HR 22 | StartPVVolt | PV start voltage | The PV voltage at which the unit starts to use PV. **XR 60:** App 0x06 accepts up to 4500. **12000XP/6000XP:** Not served. | HMI trace |

<!-- End of the generated part. -->

## Behavior

### IR 1-3 — Vpv1 / Vpv2 / Vpv3 (PV string voltages)

- ⚠️ **Not on a GridBOSS.** IR 1-3 there are [the grid, UPS and generator L1-L2 voltages](gridboss-voltages-powers.md).
- **Same encoding on every model:** 0.1 V per count, shown with 1 dp. PV input *n* is MPPT *n*.
- **IR 3 (PV3) is live on the 18kPV only.** The 12000XP serves a constant 0. The 6000XP has two MPPTs and serves a RAM
  value with no PV3 input behind it.
- **PV power isn't here.** It is IR 7-9; on the 12000XP the ARM computes it from these voltages × current
  ([IR 7-9](#ir-7-9--ppv1--ppv2--ppv3-pv-power)).

### IR 7-9 — Ppv1 / Ppv2 / Ppv3 (PV power)

- ⚠️ **Not on a GridBOSS.** IR 7-9 there are [UPS and generator leg voltages](gridboss-voltages-powers.md).
- **1 W per count, 0 decimals, on every model.** The firmware keeps the power as a u32 in 0.1 W and serves it ÷ 10,
  truncated.
- **IR 9 is live on the 18kPV only.** The 12000XP and 6000XP have two MPPTs and serve a constant 0.
- **Computed or received:** the 12000XP ARM computes the power as voltage × current. The 18kPV receives it in a telemetry
  frame.
- **Screens can show other decimals than the register carries:** the 12000XP Data tab shows 0.1 W, the 6000XP LCD kW with
  two decimals.

### HR 20 — PVInputModel

- ⚠️ **Not on a GridBOSS.** HR 20 there is the [smart-port mode](gridboss-smart-ports.md).
- **The value list depends on the model.** The 12000XP and 6000XP have two PV inputs and use 0, 3 and 4. The 18kPV has three and
  uses 0-7, so the same number means different things:

  | value | 12000XP, 6000XP | 18kPV |
  |---|---|---|
  | 0 | DC source input | No PV panel |
  | 1 | no label | PV1 only |
  | 2 | no label | PV2 only |
  | 3 | both MPPTs on one string | PV3 only |
  | 4 | two independent strings | PV1,PV2 independent |
  | 5 | — | PV1,PV3 independent |
  | 6 | — | PV2,PV3 independent |
  | 7 | — | PV1,PV2,PV3 independent |
- **The write check is looser than the list** on the 12000XP (0-7) and 6000XP (0-4). Write only the labelled values.
- **The Modbus PDF has both lists:** 0-4 (0 no PV, 1 PV1, 2 PV2, 3 two parallel PV, 4 two separate PV) and a 0-7 one "for
  12KHybrid", which is the 18kPV's.

### HR 22 — StartPVVolt (PV start voltage)

- **Only the 18kPV has this setting.** The 12000XP and 6000XP serve a constant 65, which isn't a voltage. A register map
  should mark HR 22 unsupported on those two.
- **Range:** the 18kPV takes 140.0-450.0 V, narrower than the Modbus PDF's 90.0-500.0 V (900-5000).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 1 | Vpv1 | V | 0.1 | 1 | yes | very high | yes (area 2, PV line 1 V) |
| IR 2 | Vpv2 | V | 0.1 | 1 | yes | very high | yes (area 2, PV line 2 V) |
| IR 3 | Vpv3 | — | — | — | no | n/a (not served) | no |
| IR 7 | Ppv1 | W | 1 | 0 | yes | very high | yes (area 2, PV line 1 W) |
| IR 8 | Ppv2 | W | 1 | 0 | yes | very high | yes (area 2, PV line 2 W) |
| IR 9 | Ppv3 | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 20 | PVInputModel | enum | 1 | 0 | yes | high | HMI 0, 3, 4; Modbus 0-4; kept at boot 0, 3, 4; Monitor Center 0, 3, 4; EG4 Connect 0-4 (4) |
| HR 22 | StartPVVolt | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 1-3 — Vpv1 / Vpv2 / Vpv3 (PV string voltages)

> Firmware: `ceaa-07xx`.

#### Where the data comes from

| reg | served from | shown as |
|---|---|---|
| IR 1 | u16 `0x2000cea8` raw (USART2 bank `BANK+0x4c`) | Data › Solar row 1 `Vpv1:`, 0.1 V, 1 dp; overview area 2, first PV line, whole volts (tenths dropped) |
| IR 2 | u16 `0x2000ceaa` raw (USART2 bank `BANK+0x4e`) | Data › Solar `Vpv2:`, 0.1 V, 1 dp; overview area 2, second PV line, whole volts (tenths dropped) |
| IR 3 | constant 0 | nothing (2-MPPT unit) |

- **These are the safety CPU's own measurements**, not a DSP value and not a direct MPPT reading. The redundant/safety CPU
  samples the PV voltage and relays it to the ARM over USART2
  ([`docs/29`](../../../29-safety-cpu.md), [`docs/wiring/ARM-USART2`](../../ARM-USART2-safety.md)). Exact offsets and
  the register sweep: [`docs/33`](../../../33-usart2-telemetry-bank.md).
- **The MPPT stage controller's reading doesn't feed these registers.** It measures PV independently and reports to the
  DSP over its own link ([`docs/wiring/MPPT-USART1`](../../MPPT-USART1-DSP.md)).
- **To match the HMI at full resolution**, follow the Data tab (1 dp), not the overview.

#### Why these ratings

| field | basis |
|---|---|
| IR 1 | **very high:** HMI `Vpv1:` 0.1 V + 12000XP manual p.49 (Fig 14.8, MPPT1 voltage) and p.44 (Fig 14.2 / Table 14.1, area 2 "PV data", example `350V`) + Modbus PDF |
| IR 2 | **very high:** HMI `Vpv2:` 0.1 V + 12000XP manual p.49 (Fig 14.8, MPPT2 voltage) and p.44 (Fig 14.2, area 2) + Modbus PDF |
| IR 3 | **n/a (not served):** constant 0, on no 12000XP screen and not in the manual. Only the Modbus PDF names it |

### IR 7-9 — Ppv1 / Ppv2 / Ppv3 (PV power)

#### Where the data comes from (IR 7-9)

| reg | served from | shown as |
|---|---|---|
| IR 7 | u32 `0x2000d10c` ÷ 10 | `Ppv1:` Data › Solar row 1 right, 0.1 W, 1 dp (`3000.5W`); overview area 2, first PV line, whole W (`3000W`) |
| IR 8 | u32 `0x2000d110` ÷ 10 | `Ppv2:` Data › Solar (`1234.9W`); overview area 2, second PV line (`1234W`) |
| IR 9 | constant 0 | nothing |

- **Computed inside the ARM,** not a bank field. The ARM multiplies the relayed PV voltage (IR 1/2, from the USART2 bank) by the
  PV current as a float (`sub_0801b034`, `V·I`); see [`docs/22`](../../../22-arm-dsp-core-split.md) and
  [`docs/33`](../../../33-usart2-telemetry-bank.md).
- **The register can't carry the Data tab's tenth.** That tab prints the internal value; the getter divides it by 10
  (unsigned, truncating). The overview drops the tenth too, so the register equals the overview figure exactly.

#### Why these ratings (IR 7-9)

| field | basis |
|---|---|
| IR 7, 8 | **very high,** name and unit: HMI `Ppv1` / `Ppv2` + 12000XP manual p.49 (Fig 14.8, MPPT 1 / 2 power, `0.0W`) and p.44 (Fig 14.2 / Table 14.1 area 2 "PV data", `3000W`) + Modbus PDF p.8. The 1 W register against the HMI's extra decimal is proven by the [render check](#trace-evidence-12000xp-ir-7-9) |
| IR 9 | **n/a (not served):** constant 0 (`reads=[]`). Only the Modbus PDF names it; it is on no 12000XP screen and not in the manual |

### HR 20 — PVInputModel

- **Served from:** byte `0x2000c874`, raw.
- **Shown as:** `PV Input Mode:`, Settings › Common p1/2:

  | value | HMI text | 12000XP manual p.53 |
  |---|---|---|
  | 0 | `DC source input` | `DC source input`; caps the MPPT at 120 V during startup |
  | 1, 2 | `NULL` | — |
  | 3 | `Same for 2 MPPTs` | `Two MPPT connect to same string` (§9 also says "PV1 and PV2 parallel") |
  | 4 | `PV1,PV2,independent` | `Two MPPT connect to different strings` (underlined, the default) |

#### Writes and side-effects

- **Range:** the write path accepts up to 7 (black-box T04: 3 accepted, 8 rejected). At boot the sanitizer `sub_08013808` replaces
  any value other than 0, 3 or 4 with **4**, so 1, 2 and 5-7 don't last.
- **Default:** 4 (`sub_0801319a`).
- **Side-effects:** persisted to config flash and pushed to the DSP in the full config snapshot
  ([`docs/08`](../../../08-arm-dsp-config-protocol.md), [`docs/10`](../../../10-dsp-config-field-map.md),
  [`docs/wiring/ARM-USART3`](../../ARM-USART3-DSP/README.md)), at block 0 @0x28 ([test](#test-coverage)). It tells the
  power stage how the PV inputs are wired.

#### Why these ratings (HR 20)

| field | basis |
|---|---|
| HR 20 | **high:** HMI `PV Input Mode:` 0/3/4 + 12000XP manual p.53 (Fig 14.17) with the same three options. The Modbus PDF agrees on the name, but its value 0 differs, so it gives no boost |
| name | **very high:** HMI + 12000XP manual (p.53; also §9 p.37, p.39; Monitor Center p.66) + Modbus PDF p.14, in different words |
| value 0 | **high:** HMI + 12000XP manual. The Modbus PDF says no PV plugged in, the same code with a very different meaning: use `DC source input` |
| values 3, 4 | **very high:** HMI + 12000XP manual + Modbus PDF ("two parallel PV", "two separate PV") |
| values 1, 2, 5-7 | **low:** Modbus PDF only, and not usable on the 12000XP |
| default, range | **high:** firmware + 12000XP manual. The Modbus PDF gives no default and the range 0-4 |

### HR 22 — StartPVVolt (PV start voltage)

- **Served from:** nothing. The getter returns a constant 65 without reading RAM.
- **Shown as:** nothing: no Settings or Data field and no label string.
- **Writes:** every func-`0x06` write is refused with exception 2
  ([docs/31 Q7/Q11](../../../31-factory-quirks.md)), so nothing is stored or sent to the DSP through HR 22.
- **What the Modbus PDF intends** is a DSP power-stage setting: persisted to config flash and pushed to the DSP in the config
  snapshot over the internal DSP link ([`docs/08`](../../../08-arm-dsp-config-protocol.md), [`docs/10`](../../../10-dsp-config-field-map.md),
  [`docs/wiring/ARM-USART3`](../../ARM-USART3-DSP/README.md)). Whether the DSP has its own PV-start threshold, fed some
  other way, isn't traced.

#### Why these ratings (HR 22)

| field | basis |
|---|---|
| HR 22 | **n/a (not served):** constant 65, writes refused. Only the Modbus PDF names it: the HMI has no string for it (`reference/strings_xref.csv`), and the 12000XP manual has no such setting |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 1 | Vpv1 | V | 0.1 | 1 | yes | very high | yes (PV line 1 V, VP `5000`) |
| IR 2 | Vpv2 | V | 0.1 | 1 | yes | very high | yes (PV line 2 V, VP `5001`) |
| IR 3 | Vpv3 | V | 0.1 | 1 | yes | very high | yes (PV line 3 V, VP `500F`) |
| IR 7 | Ppv1 | W | 1 | 0 | yes | very high | yes (PV line 1 W, VP `5002`) |
| IR 8 | Ppv2 | W | 1 | 0 | yes | very high | yes (PV line 2 W, VP `5003`) |
| IR 9 | Ppv3 | W | 1 | 0 | yes | very high | yes (PV line 3 W, VP `5021`) |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 20 | PVInputModel | enum | 1 | 0 | yes | very high | Modbus 0-7; Monitor Center 0-7 (0) |
| HR 22 | StartPVVolt | V | 0.1 | 1 | yes | very high | Modbus 1400-4500; PDF 900-5000; Monitor Center 900-3700; EG4 Connect 900-5000 (2000) |

<!-- End of the generated part. -->

### IR 1-3 — Vpv1 / Vpv2 / Vpv3 (PV string voltages)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 1 4` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 1 | u16 `0x200099e2` | `5000` | Data › Solar (p12) `Vpv1`, u16 3.1 digits `V`; also home (p8), first unlabelled line next to the PV icon |
| IR 2 | u16 `0x200099e4` | `5001` | p12 `Vpv2`, 3.1 `V`; p8, second line |
| IR 3 | u16 `0x200099e6` | `500F` | p12 `Vpv3`, 3.1 `V`; p8, third line |

**Same-RAM proof:** `trace18k.py` seeds each RAM and reads back IR n = VP, and the LCD formats all three as u16 3.1 digits +
`V` on both pages. So raw 0.1 V → 1 dp V is proven through the LCD.

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 1 | **very high:** LCD `Vpv1` 0.1 V + 18kPV manual p.30 home-screen figure, top PV line `0.1V`, and 18kPV manual v2.4.2 p.76 Data › Solar figure `Vpv1` + Modbus PDF |
| IR 2 | **very high:** LCD `Vpv2` 0.1 V + 18kPV manual p.30 home-screen figure, second PV line, and v2.4.2 p.76 Data › Solar figure `Vpv2` + Modbus PDF |
| IR 3 | **very high:** LCD `Vpv3` 0.1 V + 18kPV manual p.30 home-screen figure, third PV line, v2.4.2 p.76 Data › Solar figure `Vpv3`, and three PV inputs in the spec sheet (p.2, MPPT 1-3) and on p.20 + Modbus PDF |

**What the 18kPV manual shows:**

- The current manual's text never names `Vpv1-3` (searched: Vpv, PV voltage, PV1/PV2/PV3, MPPT, string voltage; the LCD Menu
  Map is only a QR code).
- Its home-screen figure (p.30, *Parallel Information Display*) shows three PV lines `0.1V 0W` beside the solar icon, the
  same place and format (V, 1 dp) as LCD p8. It doesn't number the lines.
- The older revisions' Data › Solar figure does (v2.4.2 p.76; also v2.1 p.81 and v1.3.0 p.57): `Vpv1`/`Vpv2`/`Vpv3` in rows
  1-3 of the left column, the layout of LCD p12. So the numbering rests on the manual as well as the LCD.

### IR 7-9 — Ppv1 / Ppv2 / Ppv3 (PV power)

#### Where the data comes from (18kPV, IR 7-9)

Image `FAAB-1Bxx_20240528_App`, LCD `…_V18_18KPV_…_20241114`. Method: [`docs/49`](../../../49-18kpv-dwin-hmi.md).

| reg | served from (serializer `sub_0803c170`) | VP (shadow filler `sub_08033d4c`) | shown as |
|---|---|---|---|
| IR 7 | u32 `0x20009890` ÷ 10 | `5002`, same RAM ÷ 10 | Data › Solar (p12) row 1 right `Ppv1`; home (p8) PV line 1 |
| IR 8 | u32 `0x20009894` ÷ 10 | `5003`, same RAM ÷ 10 | p12 row 2 `Ppv2`; p8 line 2 |
| IR 9 | u32 `0x20009898` ÷ 10 | `5021`, same RAM ÷ 10 | p12 row 3 `Ppv3`; p8 line 3 |

- **Format:** whole `W` on a real panel. The LCD files we have say otherwise
  ([below](#the-18kpv-lcd-files-describe-these-fields-as-kw)).
- **Received, not computed.** The power arrives as a BE u32 per tracker in a telemetry frame (`sub_08021b9c`, RX buffer
  `0x2000952c`, unpacked right after Vpv1) into `0x20009860/64/68`, and `sub_08011850` copies that to `0x20009890/94/98`. Which
  link carries the frame isn't traced.
- **Negative values serve as `0xFFFF`.** The ÷ 10 is signed and then truncated to 16 bits, so -10 gives `0xFFFF`, not the
  `0x9998` an unsigned divide would give.

#### Why these ratings (18kPV, IR 7-9)

| field | basis |
|---|---|
| IR 7-9, name | **very high:** LCD `Ppv1` / `Ppv2` / `Ppv3` + 18kPV manual p.30 (the home figure's three PV lines, matched by block) and v2.4.2 p.76 (Data › Solar figure, same labels in rows 1-3 of the right column, as on LCD p12; also v2.1 p.81, v1.3.0 p.57) + Modbus PDF |
| IR 7-9, unit | **very high:** the [photo of a real panel](../provenance.md#18kpv-panel-photo) shows the three PV lines in whole `W` (`3632W`, `3568W`, `3564W`) + 18kPV manual p.30 figure (`0W`) + Modbus PDF 1 W. The VP is proven equal to the register, so the register is 1 W, 0 decimals |

- The 18kPV manual's text never names per-tracker PV power (searched: PV power, MPPT, Ppv, solar power). The p.47 home-screen
  text lists battery, grid and load power.
- The p.30 figure ("Parallel Information Display") comes from an LCD build whose layout differs slightly from V18 (battery and
  grid fields sit elsewhere), so position is matched by block, not by pixel. The older Data › Solar figure shows no value, so
  it supports the name only.

### HR 20 — PVInputModel

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 20 21` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** byte `0x20008904`; same byte as VP `5104` low byte.
- **Shown as:** `PV input` drop-down, Advanced (p19, p54), icon list values 0-7 → icons 50-57. Also shown on p27, p46 and p55. The
  option texts are in the 18kPV column under [Behavior](#behavior).
- **Writes:** exactly 0-7.

#### Why these ratings (18kPV, HR 20)

| field | basis |
|---|---|
| HR 20 | **very high**, value list included: the LCD's option icons, the Modbus PDF's "for 12KHybrid" list and the Monitor Center 18kPV Working Mode page `PV Input Mode` have the same eight codes. The page counts as the manual does ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). The 18kPV manual never lists the options. Its Advanced figure (p.50) shows the drop-down closed (searched: PV input, independent, PV1/PV2/PV3, No PV) |
| name | **very high:** LCD Advanced › `PV input` + 18kPV manual p.50 (the figure is LCD p19) + Modbus PDF |

### HR 22 — StartPVVolt (PV start voltage)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 22 23` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** u16 `0x20008902`, VP `5105`.
- **Shown as:** Advanced (p19, p54) `Vpv start (V)`, u16 3.1 entry field; shown on p27, p46 and p55.
- **Writes:** 1400-4500 are accepted and stored. Everything else is refused, including the cold-boot value 0.

#### Why these ratings (18kPV, HR 22)

| field | basis |
|---|---|
| HR 22 | **very high,** name and unit: LCD `Vpv start (V)`, one decimal, so 0.1 V + 18kPV manual p.50 (the Advanced figure is LCD p19 and shows the same box with its unit) + Modbus PDF (`StartPVVolt`, 0.1 V). The manual's text neither describes the setting nor gives a range, so the 140.0-450.0 V window is firmware-only |

The 18kPV manual's "unit startup voltage 100 VDC" (p.18) is the voltage at which the LCD powers up, not this setting.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 1 | Vpv1 | V | 0.1 | 1 | yes | very high | yes (area 2 (PV), page 1; LCD traced) |
| IR 2 | Vpv2 | V | 0.1 | 1 | yes | very high | yes (area 2 (PV), page 2; LCD traced) |
| IR 3 | VbusPvController | V | 0.1 | 1 | no | low | no |
| IR 7 | Ppv1 | W | 1 | 0 | yes | very high | yes (area 2 (PV), page 3; LCD traced) |
| IR 8 | Ppv2 | W | 1 | 0 | yes | very high | yes (area 2 (PV), page 4; LCD traced) |
| IR 9 | Ppv3 | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 20 | PVInputModel | enum | 1 | 0 | yes | very high | LCD 0, 3, 4; Modbus 0-4; EG4 Connect 0-4 (4) |
| HR 22 | StartPVVolt | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 1-3 — Vpv1 / Vpv2 / Vpv3 (PV string voltages)

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

#### Where each register lives (6000XP)

| reg | field | served from | 6000XP manual | shown on the LCD |
|---|---|---|---|---|
| IR 1 | Vpv1 | u16 `0x20006e16` raw | p.37 LCD area 2 (PV cycle) `PV1 Voltage` | area 2 (PV), page 1 of 8, whole volts |
| IR 2 | Vpv2 | u16 `0x20006e18` raw | p.37 LCD area 2 (PV cycle) `PV2 Voltage` | area 2 (PV), page 2 of 8, whole volts |
| IR 3 | Vpv3 | u16 `0x20006e2c` raw | none: 2 MPPTs (p.1 spec table) | nothing |

**LCD trace** (`tools/seg6k.py`; areas are the manual's p.37 LCD areas): seeding `0x20006e16` or `0x20006e18` with 456/5678/271
shows 45/567/27 on its page, i.e. register × 0.1.

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 1 | **very high:** LCD trace + 6000XP manual p.37 `PV1 Voltage` + Modbus PDF. 6000XP panel photos 1 and 2 show `PV1` `353 V` and `181 V`, whole volts |
| IR 2 | **very high:** LCD trace + 6000XP manual p.37 `PV2 Voltage` + Modbus PDF |
| IR 3 | **low:** Modbus PDF only, and the 6000XP has 2 MPPTs |

### IR 7-9 — Ppv1 / Ppv2 / Ppv3 (PV power)

#### Where each register lives (6000XP, IR 7-9)

| reg | served from | shown as (LCD trace, `tools/seg6k.py`) | 6000XP manual |
|---|---|---|---|
| IR 7 | u32 `0x20006b5c` ÷ 10 | area 2 (PV) page 3 of 8; seeding 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001) | p.37 LCD area 2 (PV cycle) `PV1 power` |
| IR 8 | u32 `0x20006b60` ÷ 10 | area 2 (PV) page 4 of 8; same seeds, same figures | p.37 LCD area 2 (PV cycle) `PV2 Power` |
| IR 9 | constant 0, no RAM read | nothing | — |

Areas are the manual's p.37 LCD areas.

#### Why these ratings (6000XP, IR 7-9)

| field | basis |
|---|---|
| IR 7, 8 | **very high:** LCD trace + 6000XP manual p.37 + Modbus PDF |
| IR 9 | **n/a (not served):** the 6000XP has 2 MPPTs (6000XP manual p.1 spec table) |

### HR 20 — PVInputModel

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

- **Served from:** byte `0x200063c4`, raw.
- **Shown as:** setting 02, PV area (`tools/seg6k.py`):

  | value | LCD | 6000XP manual p.40, setting 2 `PV Input Mode` |
  |---|---|---|
  | 0 | `dc` | — |
  | 3 | `P` | one string for both MPPTs |
  | 4 | `S` | two independent strings (default) |
  | 1, 2, 5, 6 | nothing | — |
- **Writes** (`tools/write6k.py`): 0-4, so also 1-2, which the LCD shows as blank.
- **Default:** `All to Default` writes 4, the manual's `S` ([factory restore](../provenance.md#6000xp-factory-restore-defaults)). For
  the blank-store boot see [Conflicts](#conflicts).

#### Why these ratings (6000XP, HR 20)

| field | basis |
|---|---|
| HR 20 | **very high:** every offered value has LCD + manual + Modbus PDF. `P` and `S` are in the 6000XP manual p.40, which gives no code values. `dc` is missing there but is in the Lux SNA-US 6000 manual p.27 setting 2 (DC source input). The Modbus PDF has them as 0 / 3 / 4 |

### HR 22 — StartPVVolt (PV start voltage)

- **Served from:** nothing. The getter returns a constant 65 without reading RAM.
- **Shown as:** nothing. It isn't on the emulated segment LCD (`tools/seg6k.py`).

**Why this rating (6000XP):** not served, so there is no factory field to rate.

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 1 | Vpv1 | V | 0.1 | 1 | no | high | no |
| IR 2 | Vpv2 | V | 0.1 | 1 | no | high | no |
| IR 3 | Vpv3 | V | 0.1 | 1 | no | high | no |
| IR 7 | Ppv1 | W | 1 | 0 | no | high | no |
| IR 8 | Ppv2 | W | 1 | 0 | no | high | no |
| IR 9 | Ppv3 | W | 1 | 0 | no | high | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 20 | PVInputModel | enum | 1 | 0 | no | high | Modbus 0-7 (0) |
| HR 22 | StartPVVolt | V | 0.1 | 1 | no | high | Modbus 1000-3700; EG4 Connect 900-5000 (1200) |

<!-- End of the generated part. -->

### IR 1-3 — Vpv1 / Vpv2 / Vpv3 (PV string voltages)

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 1 | `0x2000e9f4` u16 |
| IR 2 | `0x2000e9f6` u16 |
| IR 3 | `0x2000e9f8` u16 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 1, IR 2, IR 3 | **high:** Monitor Center (XR 60) shows `Vpv1(V)` to `Vpv3(V)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM and DSP together (`tools/xr60_behave.py readings`): each PV input starts once its reading passes the start voltage HR 22, so both use the same 0.1 V scale |

### IR 7-9 — Ppv1 / Ppv2 / Ppv3 (PV power)

#### Where each register lives (XR 60, IR 7-9)

| reg | served from |
|---|---|
| IR 7 | `0x2000e884` u32 ÷ 10 |
| IR 8 | `0x2000e888` u32 ÷ 10 |
| IR 9 | `0x2000e88c` u32 ÷ 10 |

#### Why these ratings (XR 60, IR 7-9)

| field | basis |
|---|---|
| IR 7 | **high:** Monitor Center (XR 60) shows `Ppv1(W)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also `0x0806b47c` copies the word that feeds IR 28's energy counter, and the energy counters give its unit: the word behind it adds up to 0.1 kWh in the matching counter. If the power flows don't add up, the firmware rescales the PV powers |
| IR 8 | **high:** Monitor Center (XR 60) shows `Ppv2(W)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also `0x0806b47c` copies the word that feeds IR 29's energy counter, and the energy counters give its unit: the word behind it adds up to 0.1 kWh in the matching counter. If the power flows don't add up, the firmware rescales the PV powers |
| IR 9 | **high:** Monitor Center (XR 60) shows `Ppv3(W)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also `0x0806b47c` copies the word that feeds IR 30's energy counter, and the energy counters give its unit: the word behind it adds up to 0.1 kWh in the matching counter. If the power flows don't add up, the firmware rescales the PV powers |

### HR 20 — PVInputModel

#### Where each register lives (XR 60, HR 20)

| reg | served from |
|---|---|
| HR 20 | `0x2000d588` u8 |

#### Why these ratings (XR 60, HR 20)

| field | basis |
|---|---|
| HR 20 | **high:** EG4 Connect (XR 60) has "PV Input Mode" here with the Modbus PDF's list of values, but nothing we ran shows the setting acting. Black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): the DSP works out from the voltages which PV inputs are joined, and all eight values gave the same answer. It compares the setting with that answer, but both outcomes are the same. The app naming it is enough on a model with no screen ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)) |

### HR 22 — StartPVVolt (PV start voltage)

#### Where each register lives (XR 60, HR 22)

| reg | served from |
|---|---|
| HR 22 | `0x2000d586` u16 |

#### Why these ratings (XR 60, HR 22)

| field | basis |
|---|---|
| HR 22 | **high:** EG4 Connect (XR 60) has "Start PV Volts" here. Also its write limits, 100.0-370.0 V, suit a PV start voltage (the manual gives 150 V as this unit's start voltage) |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 22 | StartPVVolt | — | — | — | no | n/a (inherited) | Modbus 1400-4500 (1400) |

<!-- End of the generated part. -->

### HR 22 — StartPVVolt (PV start voltage)

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **Nothing uses it.** The GridBOSS has no solar input. Leave it out of a config.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### IR 1-3 — Vpv1 / Vpv2 / Vpv3 (PV string voltages)

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 1-2 Vpv1, Vpv2 | Modbus PDF p.7 | `Vpv1` / `Vpv2` | PV1 / PV2 voltage, 0.1 V |
|  | 12000XP HMI | `Vpv1:` / `Vpv2:` Data › Solar; overview area 2 (PV lines 1-2, no label) | 0.1 V, 1 dp on the Data tab; whole volts on the overview |
|  | 12000XP manual p.49, p.44 | `Vpv1` / `Vpv2` (Solar tab); area 2 `PV data` | MPPT 1 / MPPT 2 voltage |
|  | Lux SNA-US 12K manual p.28 | `Solar` (Data page) | the page carries the voltage of PV1 and PV2 |
|  | 18kPV LCD | `Vpv1` / `Vpv2` Data › Solar (p12); home (p8) PV lines 1-2, no label | 0.1 V, 1 dp |
|  | 18kPV manual p.30; v2.4.2 p.76; LCD Menu Map p.14 | home figure PV lines (no label); `Vpv1` / `Vpv2` (Data › Solar figure); `Vpv1` / `Vpv2` (glossary) | the voltage of PV string 1 / 2, in V |
|  | 6000XP LCD | area 2 (PV), pages 1 / 2 (no label) | whole volts (tenths dropped) |
|  | 6000XP manual p.37 | `PV1 Voltage` / `PV2 Voltage` (area 2 cycle) | the PV area cycles through each string's voltage |
|  | Monitor Center Overview p.12, p.6, p.14 | `Vpv` (Chart › PV Side); `Solar Yield` (System Information, B); `Vpv/Ppv` (Data History) | the solar input voltage; the live view gives each array's volts and watts; the history pair is for checking the MPPTs |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39) | `Vpv`; `Vpv 1-2 (V)`; `Vpv/Ppv` | as the Overview |
| IR 3 Vpv3 | Modbus PDF p.7 | `Vpv3` | PV3 voltage, 0.1 V (range printed 0-65536) |
|  | 18kPV LCD | `Vpv3` Data › Solar (p12); home (p8) PV line 3 | 0.1 V, 1 dp |
|  | 18kPV manual p.30; v2.4.2 p.76; LCD Menu Map p.14 | home figure PV line 3; `Vpv3`; `Vpv3` | the voltage of PV string 3, in V |
|  | Monitor Center Overview p.12, p.6 | `Vpv`; `Solar Yield` | as IR 1-2 (one chart name for every string) |

| field | our description vs the Monitor Center |
|---|---|
| IR 1 Vpv1 | adds: the 0.1 V scale and the per-string numbering |
| IR 2 Vpv2 | adds: the 0.1 V scale and the per-string numbering |
| IR 3 Vpv3 | adds: that only the 18kPV has a third string |

#### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 1 reads `0x2000cea8` (u16, USART2 bank `+0x4c`), case 2 reads `0x2000ceaa` (`+0x4e`); both raw copies (probe `0x1234 → 0x1234`). Case 3 reads no RAM (`reads=[]`): IR 3 is a constant 0 on this image.
- **HMI end:** Data › Solar is table-driven; filler `sub_0800dd7c` copies `0x2000cea8` / `0x2000ceaa` raw into rows `Vpv1:` / `Vpv2:` (format code 0 = 0.1 V, 1 dp). The overview's PV block `sub_0800b1c8` reads the same two halfwords and prints digits 4..1 of the value plus `V`, i.e. whole volts.
- **Render check:** seeded `0x2000cea8 = 3501`, `0x2000ceaa = 2987` → Data › Solar shows `Vpv1: 350.1V`, `Vpv2: 298.7V`; overview shows `350V` / `298V`.

#### Names and terminology

- Modbus PDF "PV1/PV2 voltage", 12000XP manual "MPPT1/MPPT2 voltage" and HMI `Vpv1`/`Vpv2` are the same quantity. The HMI uses the Modbus PDF's short names.
- Modbus PDF prints IR 3's range as 0-65536 (a typo for 0-65535, the range it prints for IR 1 and 2).

### IR 7-9 — Ppv1 / Ppv2 / Ppv3 (PV power)

#### Labels by source (IR 7-9)

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 7-8 Ppv1, Ppv2 | Modbus PDF p.8 | `Ppv1` / `Ppv2` | PV1 / PV2 power, 1 W |
|  | 12000XP HMI | `Ppv1:` / `Ppv2:` Data › Solar; overview area 2 (PV lines 1-2, no label) | 0.1 W, 1 dp on the Data tab (the internal value); whole W on the overview |
|  | 12000XP manual p.49, p.44 | `Ppv1` / `Ppv2` (Solar tab); area 2 `PV data` | MPPT 1 / MPPT 2 power |
|  | Lux SNA-US 12K manual p.28 | `Solar` (Data page) | the page carries the power of PV1 and PV2 |
|  | 18kPV LCD | `Ppv1` / `Ppv2` Data › Solar (p12); home (p8) PV lines 1-2 | whole W on a real unit (panel photo) |
|  | 18kPV manual p.30; v2.4.2 p.76; LCD Menu Map p.14 | home figure PV lines (`0W`); `Ppv1` / `Ppv2` (Data › Solar figure); `Ppv1` / `Ppv2` (glossary) | the power of PV string 1 / 2, in W |
|  | 6000XP LCD | area 2 (PV), pages 3 / 4 (no label) | kW with 2 dp (register × 0.001) |
|  | 6000XP manual p.37 | `PV1 power` / `PV2 Power` (area 2 cycle) | the PV area cycles through each string's power |
|  | Monitor Center Overview p.12, p.6, p.14 | `Ppv` (Chart › PV Side); `Solar Yield` (System Information, B); `Vpv/Ppv` (Data History) | the solar input power; the live view gives each array's watts and volts; the history pair is for checking the MPPTs |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39) | `Ppv`; `Ppv 1-2 (V)`; `Vpv/Ppv` | as the Overview (the 6000XP chapter prints the unit as V) |
| IR 9 Ppv3 | Modbus PDF p.8 | `Ppv3` | PV3 power, 1 W (range printed 0-65536) |
|  | 18kPV LCD | `Ppv3` Data › Solar (p12); home (p8) PV line 3 | whole W |
|  | 18kPV manual p.30; v2.4.2 p.76; LCD Menu Map p.14 | home figure PV line 3; `Ppv3`; `Ppv3` | the power of PV string 3, in W |
|  | Monitor Center Overview p.12, p.6 | `Ppv`; `Solar Yield` | as IR 7-8 |

| field | our description vs the Monitor Center |
|---|---|
| IR 7 Ppv1 | adds: the 1 W scale and the per-string numbering |
| IR 8 Ppv2 | adds: the 1 W scale and the per-string numbering |
| IR 9 Ppv3 | adds: that only the 18kPV has a third string |

#### Trace evidence (12000XP, IR 7-9)

- **Modbus end:** `sub_0801deec` case 7 (`0x0801e51c`) = `ldr [0x2000d10c]; udiv #10`, case 8 (`0x0801e52c`) = `ldr [0x2000d110]; udiv #10` (probe `0x1234 → 0x01d2`). Case 9 (`0x0801e53c`) returns 0.
- **HMI end:** Solar-tab filler `sub_0800dd7c` copies `0x2000d10c` / `0x2000d110` raw into rows `Ppv1:` / `Ppv2:` (fmt 3 = 0.1 W). Overview PV block `sub_0800b1c8` converts the same u32s to digits and prints digits 5..1 + `W`, which drops the tenth (truncation, the same as the getter's `udiv`). The PV animation arrows turn on above 50.0 W (`> 500` raw, `0x0800b306`).
- **Render check** (seeded at draw-function entry, because the firmware recomputes PV power): `0x2000d10c = 30005`, `0x2000d110 = 12349` → Data › Solar `Ppv1: 3000.5W`, `Ppv2: 1234.9W`; overview `3000W` / `1234W` (beside `350V` / `298V`). The IR serve of the same RAM is `3000` / `1234` by the getter's `udiv`.

#### Same value on both ends (18kPV)

With `0x20009890` seeded to 30005, 12349, `0xFFFFFFF6` and `0x0009FFFF`, IR 7 and VP `5002` come out identical every time:
`0x0BB8`, `0x04D2`, `0xFFFF`, `0xFFFF`. Tools: `reg_ram_trace.py ir 7 10` (18kPV image), `dwin_vp_trace.py 5002 5003 5021`,
`dgus.py vars … --vp 5002`.

#### The 18kPV LCD files describe these fields as kW

- **What the files say:** the LCD descriptor (`14` config + page image) renders the VP as u16, 4 integer + 1 decimal digit, unit
  `kW`. Taken literally, 3000 W would show as `300.0kW`. All 8 LCD builds supplied (V18-V25) carry the same format.
- **What a real unit shows:** a photo of the home page on an 18kPV running FAAB-1Bxx (panel reads `LCD Version: 12`;
  [provenance.md](../provenance.md#18kpv-panel-photo)) has the PV lines as `346.8V 3632W`, `343.1V 3568W`, `333.5V 3564W`. So the
  `14_` display configs in `lxp-factory` (V18-V25) are evidently not what this panel runs
  ([docs/31 Q16](../../../31-factory-quirks.md)).
- **The photo's values are self-consistent:** the PV sum (10,764 W) matches grid export `10527W` plus battery `19W` within about
  2 % inverter loss, and 3632 W at 346.8 V is about 10.5 A per string.
- **The firmware agrees with watts too:** every power VP the filler writes (battery `5018`, load `503A`, …) gets the same
  `RAM ÷ 10`, and the battery-flow animation tests that VP value against 51, which only makes sense in watts.

#### Names and terminology (IR 7-9)

Modbus PDF "PV1/PV2 power", 12000XP manual "MPPT1/MPPT2 power" and the HMI and LCD labels `Ppv1`/`Ppv2`/`Ppv3` are the same
quantities. The Modbus PDF prints Ppv3's range as 0-65536, a typo for 65535.

### HR 20 — PVInputModel

#### Labels by source (HR 20)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 20 PVInputModel | Modbus PDF p.14 | `PVInputModel` | 0 no PV, 1 PV1, 2 PV2, 3 two parallel PV, 4 two separate PV; a separate 0-7 list "for 12KHybrid" |
|  | 12000XP HMI | `PV Input Mode:` Settings › Common p1/2 | 0 `DC source input`, 3 `Same for 2 MPPTs`, 4 `PV1,PV2,independent`; 1-2 `NULL` |
|  | 12000XP manual p.37, p.53 (Fig 14.17) | `PV Input Mode` | `DC source input` \| `Two MPPT connect to same string` \| `Two MPPT connect to different strings` (default); DC source caps the MPPT at 120 V at startup |
|  | 18kPV LCD | `PV input` Advanced (p19, p54) | 0 `No PV panel`, 1-3 one input only, 4-6 two independent inputs, 7 `PV1,PV2,PV3 independent` |
|  | 18kPV manual p.50 (Advanced figure); LCD Menu Map p.19 | `PV input`; `PV Input` | how many PV strings feed the inverter and how; no options listed |
|  | 6000XP LCD | setting 02, PV area | 0 `dc`, 3 `P`, 4 `S` |
|  | 6000XP manual p.40 setting 2 | `PV Input Mode` | S two independent strings (default), P one string for both MPPTs |
|  | Lux SNA-US 12K manual p.32 (12000XP); Lux SNA-US 6000 manual p.27 (6000XP) | Common page; `PV input mode` | DC source, PV1/PV2 independent, PV1/PV2 parallel; the 6000 manual adds `dc` |
|  | Monitor Center Overview p.19, p.30; 12000XP manual §16.1 p.66; 18kPV manual v2.4.2 p.46 | `PV Input Mode` | how the solar modules are connected |
|  | 6000XP manual v1.6.3 p.27 (Installer Settings, a Monitor Center chapter) | `PV Input Mode` | 0 DC source mode, 3 both MPPTs on the same string, 4 MPPTs on different strings |

| field | our description vs the Monitor Center |
|---|---|
| HR 20 PVInputModel | adds: the per-model value tables. The 6000XP v1.6.3 code list agrees with the LCD trace |

#### Trace evidence (12000XP, HR 20)

- **Modbus end:** holding getter case 20 reads the byte `0x2000c874` (= `0x2000c85c+0x18`), raw.
- **HMI end:** Common p1 field `sub_0800823a` reads `[0x2000c85c+0x18]` and picks the option string from table `0x0802acc0` (20-char entries, 5 values; no text for 5-7); the edit callback `sub_080081b8` writes the same byte and marks the settings dirty.
- **Render check:** seeded `0x2000c874` = 0 → `DC source input`, 1 → `NULL` (2 → `NULL` read from the table, not rendered), 3 → `Same for 2 MPPTs`, 4 → `PV1,PV2,independent` (Common p1).

#### Conflicts

- **6000XP blank-store default:** the emulated read of every register gives 4, while the LCD trace note says a blank store holds
  0 = `dc`. Not resolved. The factory restore writes 4 either way.

### HR 22 — StartPVVolt (PV start voltage)

#### Labels by source (HR 22)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 22 StartPVVolt | Modbus PDF p.15 | `StartPVVolt` | PV voltage at which the inverter starts working, 0.1 V, 900-5000 |
|  | 12000XP manual p.4 | — (spec table) | a fixed minimum startup voltage of 100 VDC; a product spec, not a setting |
|  | 18kPV LCD | `Vpv start (V)` Advanced (p19, p54; shown on p27, p46, p55) | editable, one decimal |
|  | 18kPV manual p.50 (Advanced figure); LCD Menu Map p.19 | `Vpv start (V)`; `Vpv Start (V)` | the lowest PV voltage the inverter accepts |
|  | Monitor Center Overview p.19, p.30 | `Start PV Volt (V)` | the PV voltage at which the MPPT starts using solar for loads and charging |

| field | our description vs the Monitor Center |
|---|---|
| HR 22 StartPVVolt | adds: the 18kPV range; narrows: on the 12000XP and 6000XP this register doesn't hold it |

#### Trace evidence (12000XP, HR 22)

- **Modbus end:** holding getter `sub_0801d48c` case 22 reads no RAM (`reads=[]`) and returns a constant `65` (`0x0041`),
  whatever the probe (`/home/user/trace/hr_ram.txt`). Black-box T24 sweep: writes of 899, 900, 5000 and 5001 are all
  `reject:2` ([`wrsem_expected.py`](../../../../tests/wrsem_expected.py)).
- **HMI end and render check:** none, as there is no screen.

#### Names and terminology (HR 22)

- The 12000XP manual's 100 VDC "min. startup voltage" (p.4) is the same concept the Modbus PDF register would configure
  (about raw `1000` at 0.1 V, inside the Modbus PDF's range). It is a product spec, and nothing ties it to HR 22 on this image.
- The Modbus PDF says writable, 900-5000. The 12000XP factory doesn't implement it (exception 2); ours does, an intentional
  divergence ([Q7](../../../31-factory-quirks.md)).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **IR 7-8 on the 6000XP (factory):** [`test_6000xp_power_factory_only.py`](../../../../tests/test_6000xp_power_factory_only.py) (`make test-6000xp-power`) `test_sun_charges_the_battery`: the strings' power, read by the DSP.
- **IR 1, 2, 7-9 and HR 22 on the XR 60 (factory):** [`test_xr60_link_factory_only.py`](../../../../tests/test_xr60_link_factory_only.py) (`make test-xr60-link`) `test_pv_feeds_the_house`, `test_pv_insulation_is_tested_first`; [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py) (`make test-regressions`) `test_one_weak_string_does_not_stop_the_other_xr60`.
- **IR 1-3 on the 6000XP (factory):** [`test_6000xp_link_factory_only.py`](../../../../tests/test_6000xp_link_factory_only.py) (`make test-6000xp-link`) `test_pv_controller_reports_reach_modbus`: the PV controller's frame to Modbus.  [`test_6000xp_pv_factory_only.py`](../../../../tests/test_6000xp_pv_factory_only.py) (`make test-6000xp-pv`) has the controller's own firmware there, with power from two strings.

### IR 1-3 — Vpv1 / Vpv2 / Vpv3 (PV string voltages)

- **IR 1 / IR 2 (Vpv1/Vpv2):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`pv1`@0x4c→IR1, `pv2`@0x4e→IR2), asserted by `test_safety_cpu_telemetry_reaches_modbus` in the self/factory runners.
- **IR 3 (Vpv3):** 18kPV-only — [`test_variant.c`](../../../../tests/test_variant.c) asserts `inv_ir_active(3) == false` on the 12000XP build.

### IR 7-9 — Ppv1 / Ppv2 / Ppv3 (PV power)

- **IR 9 (Ppv3):** [`test_variant.c`](../../../../tests/test_variant.c) asserts it is gated off on the 12000XP (`inv_ir_active(9) == false`).
- **IR 7 / IR 8 (Ppv1/Ppv2):** ARM-computed, scaled on serve (T07) — [`test_telemetry.py`](../../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../../tests/telemetry_contract.py) inject the internal power and confirm `IR = (uint16_t)(internal / 10)`: the factory stores the power internally in **0.1 W** and divides by 10 on serve (unsigned, truncating — it is **not** a float, correcting the roadmap guess). Host [`test_telemetry.c`](../../../../tests/test_telemetry.c). (IR 9 is 3-MPPT-only, so the common test covers it on ours.)

### HR 20 — PVInputModel

- **DSP config-push (T10/T25):** HR 20 is pushed to the ARM→DSP config frame, **block 0 @0x28** (direct, → DSP `0xAD8D`). Routing verified ours==factory in [`test_dsp_push.py`](../../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`); exact encoding locked in [`test_dsp_config.c`](../../../../tests/test_dsp_config.c). See the [HR→push matrix](../../ARM-USART3-DSP/hr-push-matrix.md) and [block-00](../../ARM-USART3-DSP/block-00-output-priority.md).
- **Write validation (T04):** [`test_settings_validate.py`](../../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../../tests/settings_contract.py) — in-range `3` accepted, `8` (> max 7) rejected with Modbus exception 3; host [`test_settings_validate.c`](../../../../tests/test_settings_validate.c).
- **Flash persistence (T03):** HR 20 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../../tests/test_arm_sim.py)).

### HR 22 — StartPVVolt (PV start voltage)

- **Write probe (T04):** on `ceaa-07xx_vE_260214.bin` a func-`0x06` write to HR 22 returns
  Modbus exception 2 (ILLEGAL_ADDRESS) for any value and a read returns `65` — the
  register appears unimplemented/remapped on this image. Recorded as
  [`docs/31`](../../../31-factory-quirks.md) **Q7**; not asserted in the common
  write-semantics test (ours implements HR 22, so the two intentionally differ).

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): on the XR 60, HR 20 went from low to medium and HR 22 from medium to high.
- 2026-12, the [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12) was narrowed (owner decision): the Overview is background only, and a page fetched for a
  model counts like its manual. HR 20 on the 18kPV went from high to very high.

### IR 1-3 — Vpv1 / Vpv2 / Vpv3 (PV string voltages)

- IR 1-3 on the 18kPV went from high to very high, once the older manual revisions' Data › Solar figure confirmed the
  numbering of the three PV lines.

### IR 7-9 — Ppv1 / Ppv2 / Ppv3 (PV power)

- 2026-12: the unit on the 18kPV was a conflict between the LCD files' `kW` and the 18kPV manual's whole `W`. The photo of a real
  panel settled it at 1 W, 0 decimals.
- The name on the 18kPV went from high to very high, with the older manual revisions' Data › Solar figure.

### HR 20 — PVInputModel

- 2026-12, [Working Mode pages](../../../65-monitor-center-working-mode.md): the 18kPV went from medium to high, on the value list.
- The 18kPV value list was first rated a conflict, by comparing it with the Modbus PDF's 0-4 list only. It matches the PDF's separate
  "for 12KHybrid" list.
- The offset in the DSP config block was open; the config-push test places it at block 0 @0x28.

### HR 22 — StartPVVolt (PV start voltage)

- **Corrected:** HR 22 was described as persisted and pushed to the DSP on the 12000XP. That is the Modbus PDF's intent; the
  `ceaa-07xx` trace found no RAM behind the register.
- 2026-12: the GridBOSS section was added.
