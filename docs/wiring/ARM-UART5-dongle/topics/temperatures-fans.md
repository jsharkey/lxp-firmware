# Temperatures and fans

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP HR 178, 246-247; 18kPV IR 67; 6000XP IR 65, HR 178; XR 60 HR 178, 246-247.

**Also on this subject:**

- [arc-fault](arc-fault.md): IR 151 Over-current trip count
- [diagnostics](diagnostics.md): HR 604 Fan speed, manual

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 64 | Tinner | 12000XP, 18kPV, XR 60 | Internal temperature | A board temperature, without its decimal. Which sensor it is depends on the model. **18kPV:** The LCD's T0: the low-voltage (BDC) board. **12000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 64 | TpvController | 6000XP | PV controller temperature 1 | One of the two temperature sensors of the PV controller board. The name is ours. **6000XP:** 0 or -25 without a reading isn't a real temperature. | firmware trace |
| IR 65 | Tradiator1 | all | Radiator temperature 1 | A power-stage temperature, without its decimal. The place it is measured depends on the model. **12000XP:** The I/O board, T1 on the HMI and in the manual. **18kPV:** The LCD's T1: the transformer, BDC(TF). **6000XP:** Plays the same role as the 12000XP's. The sensor itself isn't proven. | HMI trace |
| IR 66 | Tradiator2 | all | Radiator temperature 2 | Another power-stage temperature, without its decimal. The place it is measured depends on the model. **12000XP:** The motherboard, T2 on the HMI and in the manual. **18kPV:** The LCD's T2: the inverter board. **6000XP:** Plays the same role as the 12000XP's. The sensor itself isn't proven. **XR 60:** It drives the cooling fan like the other three. Which part it measures isn't known. | HMI trace |
| IR 67 | OcpCount | 12000XP, 18kPV, XR 60 | Over-current trip count | How many times the hardware over-current protection has cut the power stage's output since the DSP started. A long over-current adds many. Wraps at 65535. **18kPV:** When the firmware is older than FAAB-26xx (HR 9 high byte below 0x26). Newer firmware has this count at IR 151. **12000XP:** Not served. | HMI trace |
| IR 67 | Tbat | 18kPV | Battery temperature | The Modbus PDF's name for this temperature. The battery's own cell temperatures are IR 103 and 104. **18kPV:** When the firmware is FAAB-26xx or newer (HR 9 high byte 0x26 and up). Reads a constant 5 with lithium, unless the brand is 17 or 21: no temperature arrives, and the firmware adds 5. With lead-acid it is the battery temperature probe. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 67 | TpvController2 | 6000XP | PV controller temperature 2 | The other temperature sensor of the PV controller board. It isn't the battery's. The name is ours. **6000XP:** 0 or -25 without a reading isn't a real temperature. | firmware trace |
| IR 108 | T1 | all | Auxiliary temperature 1 | A temperature on another board than IR 64-66. The Modbus PDF calls it 12K BT temperature. Not the T1 on the screens, which is IR 65. **18kPV:** The LCD's T3: the high-voltage DC board, BDC(H). **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 109-112 | — | all | unnamed | Nothing names it. **12000XP/6000XP/XR 60:** Not served. **18kPV:** Always 0. | firmware trace |

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 178 b0 | Fan1Slope | Fan 1 custom limit, enable | Holds fan 1 to its speed limit. While it is off, the limit is 100 %. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |
| HR 178 b1-7 | Fan1MaxSpeed | Fan 1 speed limit | The highest speed of fan 1, while its custom limit is on. **12000XP:** A restart resets a speed under 11 % to 70 %. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |
| HR 178 b8 | Fan2Slope | Fan 2 custom limit, enable | Holds fan 2 to its speed limit. While it is off, the limit is 100 %. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |
| HR 178 b9-15 | Fan2MaxSpeed | Fan 2 speed limit | The highest speed of fan 2, while its custom limit is on. **12000XP:** A restart resets a speed under 11 % to 70 %. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |
| HR 246 b0 | Fan3Slope | Fan 3 custom limit, enable | Holds fan 3 to its speed limit. While it is off, the limit is 100 %. **12000XP:** The fan task never reads it, and no screen shows it. **18kPV/6000XP/XR 60:** Not served. | firmware trace |
| HR 246 b1-7 | Fan3MaxSpeed | Fan 3 speed limit | The highest speed of fan 3, while its custom limit is on. **12000XP:** As its enable bit: no effect. HR 246 is refused unless both of its bytes hold a speed of 10-100 %. **18kPV/6000XP/XR 60:** Not served. | firmware trace |
| HR 246 b8 | Fan4Slope | Fan 4 custom limit, enable | Holds fan 4 to its speed limit. While it is off, the limit is 100 %. **18kPV/6000XP/XR 60:** Not served. | HMI trace |
| HR 246 b9-15 | Fan4MaxSpeed | Fan 4 speed limit | The highest speed of fan 4, while its custom limit is on. **12000XP:** HR 246 is refused unless both of its bytes hold a speed of 10-100 %. **18kPV/6000XP/XR 60:** Not served. | HMI trace |
| HR 247 b0 | Fan5Slope | Fan 5 custom limit, enable | Holds fan 5 to its speed limit. While it is off, the limit is 100 %. | HMI trace |
| HR 247 b1-7 | Fan5MaxSpeed | Fan 5 speed limit | The highest speed of fan 5, while its custom limit is on. **12000XP:** Only the low byte of HR 247 is checked and stored. | HMI trace |

<!-- End of the generated part. -->

### IR 64-67 — temperatures

`models` says where a row applies; a register with two meanings has two rows ([rules](../provenance.md#registers-whose-meaning-differs)).

## Behavior

### IR 64-67 — temperatures

- ⚠️ **Not on a GridBOSS.** IR 64-67 there are [the AC-couple energy of ports 3 and 4](gridboss-energy.md).
- **Temperatures are signed whole °C.** The inverter holds them at 0.1 °C, and the register divides by 10, dropping the
  fraction. The screens' extra decimal isn't reachable over Modbus. Treat the registers as s16: the Modbus PDF marks them
  signed, though its range column prints 0-65535.
- **IR 67 is an over-current (OCP) trip count on the XR 60, and on the 18kPV before FAAB-26xx:** a plain unsigned 16-bit counter with
  no unit. Don't decode it as a packed pair: the grid on/off count is IR 14
  ([IR 12-14](grid.md#18kpv)).
- ⚠️ **From FAAB-26xx on, the 18kPV family's IR 67 is a battery temperature and the OCP count is at IR 151.** This includes a FlexBOSS21 on
  FAAB-2727. With most lithium batteries IR 67 then reads a constant **5**, which is neither a temperature nor a count
  ([18kPV](#ir-67-changed-at-faab-26xx)). Check the high byte of HR 9 first: `0x26` and up is the new layout.
- **IR 64 and 67 are served on the 18kPV and 6000XP only.** The 12000XP reads a constant 0.
- **The sensor locations differ per model:**

  | reg | 12000XP | 18kPV | 6000XP |
  |---|---|---|---|
  | IR 64 | not served | low-voltage board, BDC(L) | not traced |
  | IR 65 | I/O board (`T1`) | transformer, BDC(TF) | same role as the 12000XP's; physical sensor not proven |
  | IR 66 | motherboard (`T2`) | inverter board (INV) | same role as the 12000XP's; physical sensor not proven |
  | IR 67 | not served | before FAAB-26xx not a temperature; later the BMS's figure or the battery probe | not traced |
- **No ARM image checks the manuals' over-temperature limits.** The W013 and E025 bits arrive from another processor
  ([who raises them](#over-temperature-warning-and-fault-who-raises-them)).
- **Battery cell temperatures** are IR 103/104 ([`bms`](bms.md)), from the BMS.

### IR 108-112 — auxiliary temperatures (dormant on ceaa-07xx)

- ⚠️ **Not on a GridBOSS.** IR 108-112 there are [AC-couple energy totals](gridboss-energy.md).
- **Only IR 108 on the 18kPV carries data:** the `T3` board temperature, signed, 0.1 °C, served raw. IR 64-66 next to it on
  that LCD page are served ÷ 10 instead.
- **Everything else reads 0:** IR 108 on the 12000XP and 6000XP, and IR 109-112 on every model.
- **Don't key "T1" to IR 108.** The Modbus PDF names IR 108-112 `T1`-`T5`, but the `T1`/`T2` on the 12000XP's Data › Other page
  are IR 65/66, which the Modbus PDF names radiator temperatures ([IR 64-67](#ir-64-67--temperatures)).

### HR 178 — fans 1 and 2

#### Field layout

- **HR 178:** low byte = **fan 1**, high byte = **fan 2**. In each byte bit 0 = `Slope` enable and bits 1-7 =
  `Max Speed` in % (`(speed << 1) | slope`). Fans 3-5 use the same byte format in **HR 246/247**
  ([HR 246-247](#hr-246-247--fans-3-5)). 12000XP and 6000XP only.

### HR 246-247 — fans 3-5

⚠️ **On a GridBOSS, HR 224-322 are the smart-port settings** ([gridboss-smart-ports](gridboss-smart-ports.md)), nothing like the
fields below. Check the device type before you write any of them.

- **The Modbus PDF's holding table ends at HR 198,** so the field names here are ours, from the HMI and LCD labels, and no
  field can rate very high.
- **Fan bytes** (HR 246, 247) use HR 178's format: bit 0 = slope enable, bits 1-7 = max speed %
  ([temperatures-fans](#field-layout)).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 64 | Tinner | — | — | — | no | n/a (not served) | no |
| IR 65 | Tradiator1 | °C | 1 (signed) | 0 | yes | very high | no |
| IR 66 | Tradiator2 | °C | 1 (signed) | 0 | yes | very high | no |
| IR 67 | OcpCount | — | — | — | no | n/a (not served) | no |
| IR 108 | T1 | — | — | — | no | n/a (not served) | no |
| IR 109-112 | — | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 178 b0 | Fan1Slope | — | 1 | 0 | yes | high | Modbus 0-1 |
| HR 178 b1-7 | Fan1MaxSpeed | % | 1 | 0 | yes | high | HMI 10-100; manual 10-100; Modbus 10-100; Monitor Center 10-100 (70) |
| HR 178 b8 | Fan2Slope | — | 1 | 0 | yes | high | Modbus 0-1 |
| HR 178 b9-15 | Fan2MaxSpeed | % | 1 | 0 | yes | high | HMI 10-100; manual 10-100; Modbus 10-100; Monitor Center 10-100 (70) |
| HR 246 b0 | Fan3Slope | bool | — | — | no | n/a (unused) | Modbus 0-1 (1) |
| HR 246 b1-7 | Fan3MaxSpeed | % | 1 | 0 | no | n/a (unused) | Modbus 10-100 (70) |
| HR 246 b8 | Fan4Slope | bool | — | — | yes | high | HMI 0-1; Modbus 0-1 (1) |
| HR 246 b9-15 | Fan4MaxSpeed | % | 1 | 0 | yes | high | HMI 10-100; manual 10-100; Modbus 10-100 (70) |
| HR 247 b0 | Fan5Slope | bool | — | — | yes | high | HMI 0-1; Modbus 0-1 (1) |
| HR 247 b1-7 | Fan5MaxSpeed | % | 1 | 0 | yes | high | HMI 10-100; manual 10-100; Modbus 10-100 (70) |

<!-- End of the generated part. -->

### IR 64-67 — temperatures

> Firmware: `ceaa-07xx`.

#### Where the data comes from

| reg | served from | shown as (Data › Other, row 7) |
|---|---|---|
| IR 65 | USART2 bank `BANK+0x1e` ÷ 10 | `T1:` left, 0.1 °C, signed (`45.6°C`) |
| IR 66 | USART2 bank `BANK+0x1c` ÷ 10 | `T2:` right, 0.1 °C, signed (`-12.3°C`) |
| IR 64, 67 | constant 0 (the getter reads no RAM) | nothing; the Other tab's hidden `T0:` row has no source either |

- The bank ([`docs/33`](../../../33-usart2-telemetry-bank.md)) holds the temperatures in 0.1 °C, signed. The getter truncates toward
  zero, so −0.9 °C reads 0.
- **The ARM uses both temperatures for fan control**: full speed at T2 ≥ 80.0 °C or T1 ≥ 73.0 °C, off once T2 < 70.0 °C and
  T1 < 63.0 °C ([details](#over-temperature-warning-and-fault-who-raises-them)).

#### Why these ratings

| field | basis |
|---|---|
| IR 64, IR 67 | **n/a (not served):** constant 0. No HMI row has a source for them, and the 12000XP manual doesn't mention them |
| IR 65 | **very high:** HMI `T1:` + 12000XP manual p.51 (Fig 14.13) + Modbus PDF. **Name high:** the wording differs (Modbus PDF `Tradiator1`, manual "I/O-board temperature, highest value"). **Limits medium:** 12000XP manual only |
| IR 66 | **very high:** HMI `T2:` + 12000XP manual p.51 (Fig 14.13) + Modbus PDF. **Name high:** the wording differs (Modbus PDF `Tradiator2`, manual "motherboard temperature, highest value"). **Limits medium:** 12000XP manual only |

The manual's limits: T1 normal below 87 °C, warning above 87 °C, fault at 95 °C or more; T2 normal below 90 °C, warning above
90 °C, fault at 105 °C or more.

### IR 108-112 — auxiliary temperatures (dormant on ceaa-07xx)

#### Where each register lives

**These registers are dormant placeholders:** they read `0` and nothing was found to fill them. They sit at the tail of the
IR 81-112 BMS block. The Modbus PDF's "12K BT" sensor isn't wired on the 12000XP build.

- **Served from:** no RAM; constants ([trace](#trace-evidence-12000xp-ir-108-112)).
- **Shown as:** nothing. The HMI's Data › Other `T1:` row is IR 65.
- **For BMS pack temperatures** use IR 103/104, the max/min cell temperatures (`0x2000c546`/`0x2000c548`, the same RAM as the
  HMI's `Tcellmax`/`Tcellmin` rows). IR 105 isn't one: its getter reads the USART2 bank `+0x0c` ÷ 10, which has no BMS writer.
  Nor is IR 67 (Tbat), a constant 0 on this image (getter `reads=[]`, [IR 64-67](#ir-64-67--temperatures)).

#### Why these ratings (IR 108-112)

| field | basis |
|---|---|
| IR 108 | **n/a (not served):** reads constant 0. Only the Modbus PDF names it (`T1`, "12K BT", 0.1 °C, not marked signed: no green background). The 12000XP manual doesn't mention it; its `T1` (p.51) is the Other-tab I/O-board temperature, IR 65 |
| IR 109-112 | **n/a (not served):** reads constant 0. The Modbus PDF marks them reserved (`T2`-`T5`, 0.1 °C); no HMI row or manual text |

### HR 178 — fans 1 and 2

#### Writes and side-effects

- **HR 178** (probed over the dongle write path, fresh boot per value) is accepted only if **both** bytes have
  `Max Speed` in **10-100**; the slope bit is free. Otherwise exception 3 and neither byte is stored (`0x8d12`,
  `0x138d`, `0xcbca`, `0x0100`, `0xffff` rejected; `0x1514`, `0xc9c8`, `0x8d14`, `0x8dc9` stored byte for byte). HR 246/247
  follow the same rule ([temperatures-fans](#writes-and-side-effects-hr-246-247)).
- **A 10 % fan speed wouldn't survive a reboot.** The boot sanitizer `sub_08013808` resets a stored speed **< 11 or
  > 100** to 70 % and keeps the slope bit (static; not exercised on a persisted value).

#### What the fan bytes do

Static read. The fan task `sub_080172d0` (called from the main loop `sub_0801b3dc`) reads the Fan1, Fan2, Fan4 and Fan5
bytes, never Fan3. Per fan it clamps `Max Speed` to 10-100 %. If `Slope` is **clear** the cap is 100 %; if **set** the
cap is the configured `Max Speed`. So `Slope` effectively enables the custom cap. The computed duty targets
(`0x2000db80/81`, `0x2000db85-88`) are limited to that cap with a 10 % floor, and `sub_08017d24` ramps four channels into
TIM1 CCR1-4 (`sub_0803357c`…`sub_080335d0`, compare < 4801), the four fan PWM pins PE9/PE11/PE13/PE14
([docs/16](../../../16-arm-io-map.md)). Which fan feeds which TIM1 channel is not traced.

#### Why these ratings (HR 178)

| field | basis |
|---|---|
| HR 178 | **high:** seeded HMI render + 12000XP manual p.59 Fig 14.27, p.71. Very high isn't reachable, because the Modbus PDF row is blank |

### HR 246-247 — fans 3-5

The Modbus ranges were measured in emulation (`tools/hr_write_order.py --model 12k`). They match the HMI editors' bounds, except HR 237. The
defaults are the 07 boot values; HR 246 boots as `0x8D8D` and HR 247 as 141.

#### Where each register lives (HR 246-247)

| reg | served from | shown as (Settings › tab › page) |
|---|---|---|
| HR 246 lo (Fan3) | `0x2000c885` | no page draws it (field-table entries 23/24 exist, but the Other page's fixed layout skips them) |
| HR 246 hi (Fan4) | `0x2000c87d` | Other row 4 `Fan4 Slope:` / `Fan4 Max Speed:` |
| HR 247 (Fan5, low byte) | `0x2000c87e` | Other row 5 `Fan5 Slope:` / `Fan5 Max Speed:` |

#### What each field does

- **Fan 3 has no effect.** Its byte is stored, served and checked, but the fan task `sub_080172d0` reads only fans 1, 2, 4
  and 5, which matches the four fan PWM channels (TIM1 CH1-4). The fan task, boot default and sanitizer are described in
  [temperatures-fans](#what-the-fan-bytes-do).

#### Writes and side-effects (HR 246-247)

- **HR 246** is accepted only if both bytes (Fan3 low, Fan4 high) have a max speed of 10-100 %; the slope bit is free.
  Otherwise it gets exception 3 and nothing is stored (`0x6f58`, `0x1514`, `0xc9c8` accepted; `0x8d12`, `0x128d`, `0xca8d`,
  `0x8dcb` rejected). Probed over the dongle write path, fresh boot per value.
- **HR 247** checks and stores only its low byte (Fan5): `0x6f6f` is accepted and stores `0x6f`; `0x0012`, `0x00ca` and
  `0x0100` (low byte 0 %) are rejected.

#### Why these ratings (HR 246-247)

| field | basis |
|---|---|
| HR 246 lo (Fan3) | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12) on ceaa-07xx: the fan task never reads it, no page draws it, and no byte of DSP blocks 0-11 moves ([evidence](#hr-246-low-byte-fan-3-never-used-on-the-12000xp)). **Meaning, high:** firmware trace + 12000XP manual text "Fan1 – Fan5" (p.59) and its Monitor Center chapter (§16.5 p.71, `Fan speed slope 1 – 5`, `Fan 1 – 5 Max Speed` 10-100 %, the write range probed). Fig 14.27 has no Fan3 row |
| HR 246 hi, HR 247 | **high:** seeded render + 12000XP manual Fig 14.27 "Other Tab" (printed p.59), which has these rows. **Range 10-100 %, high:** probed Modbus writes and the HMI editor (step 5, the same `sub_08006a38` call as Fan1) + 12000XP manual p.71 (§16.5); its p.59 says 0-100 % |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 64 | Tinner | °C | 1 (signed) | 0 | yes | high | no |
| IR 65 | Tradiator1 | °C | 1 (signed) | 0 | yes | high | no |
| IR 66 | Tradiator2 | °C | 1 (signed) | 0 | yes | high | no |
| IR 67 | OcpCount | — | 1 | 0 | yes | high | no |
| IR 67 | Tbat | °C | 0.1 (signed) | 1 | no | medium | no |
| IR 108 | T1 | °C | 0.1 (signed) | 1 | yes | high | no |
| IR 109-112 | — | — | — | — | no | n/a (unused) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 178 b0 | Fan1Slope | — | — | — | no | n/a (not served) | — |
| HR 178 b1-7 | Fan1MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 178 b8 | Fan2Slope | — | — | — | no | n/a (not served) | — |
| HR 178 b9-15 | Fan2MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 246 b0 | Fan3Slope | — | — | — | no | n/a (not served) | — |
| HR 246 b1-7 | Fan3MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 246 b8 | Fan4Slope | — | — | — | no | n/a (not served) | — |
| HR 246 b9-15 | Fan4MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 247 b0 | Fan5Slope | — | — | — | no | n/a (not served) | (0) |
| HR 247 b1-7 | Fan5MaxSpeed | — | — | — | no | n/a (not served) | (0) |

<!-- End of the generated part. -->

### IR 64-67 — temperatures

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 64 68` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

| reg | served from | VP | shown as (Data › Other, p16) |
|---|---|---|---|
| IR 64 | s16 `0x20009a18` ÷ 10 (flag byte `0x20009b2c` read too) | `507C` = RAM (reg × 10) | `T0/T1(°C)`, first value, s16 3.1 digits |
| IR 65 | `0x20009a14` ÷ 10 | `507D` | `T0/T1(°C)`, second value |
| IR 66 | `0x20009a16` ÷ 10 | `507E` | `T2/T3(°C)`, first value |
| IR 67 | u16 `0x20009a32`, raw | `5080` | `OCP/Grid OnOff Cnt`, first value, u16 5.0; the second value is IR 14 |

- **IR 67 counts the DSP's hardware over-current (cycle-by-cycle) trips.** It wraps at 65535, and nothing clears it
  ([DSP source](#dsp-source-ir-67-is-one-16-bit-ocp-trip-counter)).
- IR 67's getter also reads two battery temperatures, `0x200098fe` (BMS) and `0x200099d6` (probe), and rounds one to whole °C. It then
  overwrites the result with `0x20009a32` before it stores the register (`0x0803c9e0`), so only the count is served, in every battery setup.
- All of this table is for FAAB-1Bxx. IR 67 and IR 151 differ [from FAAB-26xx on](#ir-67-changed-at-faab-26xx).

#### IR 67 changed at FAAB-26xx

> Images: the FAAB App hex files in the private `lxp-factory/firmware_archive/PCS/FAAB/`. Tool: `tools/ir67_18k.py`, which runs each image's own
> serializer with one RAM word seeded at a time. Found after a FlexBOSS21 owner on FAAB-2727 reported a constant 5 and traced it.

| App | IR 67 | IR 151 | checked |
|---|---|---|---|
| 0Axx to 25xx, every archived version | OCP count, whatever the battery setup | another word | ✅ emulated |
| 26xx (2025-12-29), 27xx, 2Axx | a battery temperature | **OCP count** | ✅ emulated |

[docs/68](../../../68-ocp-trip-counter.md) lists each version with its date. The fan logic changed at 26xx too, but it reads neither word
([docs/83](../../../83-18kpv-fan-logic.md)).

**What changed:** the older code works out a temperature and then overwrites it with the OCP count. The newer code no longer overwrites it, and
no longer divides it by 10. Addresses below are for 27xx (serializer `0x0805c61c`).

| battery setup | IR 67 on 26xx and up | source |
|---|---|---|
| lithium (HR 0 bits 8-9 = 2), brand (bits 10-14) below 30, HR 226 bit 13 clear | s16 + 5, or − 5 if it is negative | `0x2000e99a`, from the BMS |
| anything else | raw, nothing added | `0x2000eaca`, worked out from an ADC reading: the battery temperature probe |

- **Why it reads 5:** only the CAN decoders of lithium brands 17 (`0x0802e894`) and 21 (`0x0802dc94`) write `0x2000e99a`. With any other brand
  the word stays 0, and 0 + 5 = 5. That covers brands 0, 1 and 6. The static search looked for direct references to that address.
- **The 5 is a rounding term** left over from the older `(t + 5) / 10` (inferred from the 1Bxx code, which has both steps).
- **The unit is 0.1 °C** (medium): the older code divided the same words by 10, and the 27xx charge-voltage compensation at `0x0801c2ae` takes 250 off the
  probe's word, which fits 25.0 °C. So a lithium reading of 255 would be 25.0 °C plus the 5. No real reading has been seen.
- **The OCP count is the same quantity as before.** The telemetry parser stores it from the same place in the tag-5 record (`0x080516c8`, right after
  the grid on/off count), and the LCD filler puts it at the same offset, `+0x100`, of its shadow block (`0x080342ce`). Only the register moved.
- **HR 226 bit 13** has no known name. Only its effect here was traced. The release notes for FAAB-2626 add charge-voltage adjustment from the battery
  temperature probe, so it may be the switch for that (a guess).
- **On a real unit:** two reports of a constant 5, one of them on FAAB-2727. An 18kPV on FAAB-1B1C read 16 all day, which fits a count
  ([docs/65](../../../65-monitor-center-working-mode.md#the-live-data-page-and-the-stored-history)). Nobody has compared IR 151 with the LCD's `OCP` value yet.

#### Why these ratings (18kPV)

| field | name | unit |
|---|---|---|
| IR 64 | **high:** LCD `T0` + Menu Map p.15: T0 is the test point on the low-voltage board (BDC(L)). The Modbus PDF's `Tinner` (internal ring) is set aside | **very high:** LCD 0.1 °C (served = that RAM ÷ 10) + manual figure `(°C)` + Menu Map °C + Modbus PDF 1 °C |
| IR 65 | **high:** LCD `T1` + Menu Map p.15: T1 is the transformer test point (BDC(TF)). The Modbus PDF's `Tradiator1` is set aside | **very high:** as IR 64 |
| IR 66 | **high:** LCD `T2` + Menu Map p.15: T2 is the inverter-board test point (INV). The Modbus PDF's `Tradiator2` is set aside | **very high:** as IR 64 |
| IR 67 before FAAB-26xx, IR 151 from there on | **high:** LCD `OCP` count + the manual figure's `OCP/Grid OnOff Cnt`, same label and place. The Modbus PDF's battery temperature is set aside on this image ([rule](../provenance.md#confidence-scale)). IR 151 carries the same word to the same LCD position ([evidence](#ir-67-changed-at-faab-26xx)) | raw count, no unit |
| IR 67 from FAAB-26xx on | **medium:** Modbus PDF `Tbat` + the firmware trace. No screen was matched to it | **medium:** 0.1 °C from the firmware only |

- **Manual figure:** the Data › Other figure is in the [older 18kPV manual revisions](../provenance.md#older-18kpv-manual-revisions)
  (v2.4.2 p.76, v2.1 p.81, v1.3.0 p.57, where the degree sign didn't render), with `T0/T1(°C)`, `T2/T3(°C)` and
  `OCP/Grid OnOff Cnt` in the same places as LCD p16. v2.7.6 has no Data › Other description and never mentions an OCP counter;
  its only temperature text is the *Temperature fault* in §12.4 (p.70), which names no sensor.
- **Menu Map:** the [18kPV LCD Menu Map](../provenance.md#the-18kpv-lcd-menu-map), linked from the manual's p.52 QR code, counts as
  part of the manual. It is the only source that says where each sensor is.
- **Why the names stop at high:** the Modbus PDF's names describe different places.
- **The DSP trace of IR 67** is firmware evidence. It confirms the LCD + manual reading and rules out packing, but doesn't
  change the rating.

### IR 108-112 — auxiliary temperatures (dormant on ceaa-07xx)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 108 113` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV, IR 108-112)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 108 | s16 `0x20009a1a` raw | `507F` | Data › Other (p16), second value of `T2/T3(°C)`, so `T3`; s16 3.1 digits, 0.1 °C |
| IR 109-112 | constant 0 | — | nothing |

#### Why these ratings (18kPV, IR 108-112)

| field | basis |
|---|---|
| IR 108 name | **high:** LCD `T3` + 18kPV LCD Menu Map, whose p.15 glossary names T3 as the DC high-voltage board test point (BDC(H)). The 18kPV manual links the map from its p.52 QR code, so it [counts as part of the manual](../provenance.md#the-18kpv-lcd-menu-map). The Modbus PDF calls the register `T1` "12K BT", which doesn't match and is set aside |
| IR 108 unit | **very high:** LCD 0.1 °C from the same RAM + the Menu Map's °C and the `(°C)` in the Data › Other figure of [older 18kPV manuals](../provenance.md#older-18kpv-manual-revisions) (v2.4.2 p.76, v2.1 p.81, v1.3.0 p.57) + Modbus PDF 0.1 °C |
| IR 109-112 | **n/a (not served):** reads 0, no LCD field; Modbus PDF only |

The current 18kPV manual itself is silent: its LCD chapter (§9.2, pp.46-52) shows only the home screen and the settings pages,
and it never names a `T3` or "12K BT" sensor (searched "temperature", "T3", "sensor": only the lead-acid battery temperature
sensor input, p.23, and the ambient ratings). The older manuals' figure only repeats the `T3` label.

### HR 178 — fans 1 and 2

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 176 181 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

**HR 178 and the fan bytes aren't served.** They read 0 and writes are refused, so the 18kPV has no dongle fan settings.

The fan speed can be read at IR 185 (low byte). What it follows depends on the App version (emulated, [docs/83](../../../83-18kpv-fan-logic.md)):

| | up to App 25xx | from App 26xx |
|---|---|---|
| temperature: start, full speed, stop | 75 °C, 95 °C, 65 °C | 65 °C, 80 °C, below 55 °C; IR 65 counts 10 °C lower |
| load, % of 12 kW: start, full speed | 50 % (40 % speed), 75 % | 50 % (10 % speed), 100 % |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 64 | TpvController | °C | 1 (signed) | 0 | no | medium | no |
| IR 65 | Tradiator1 | °C | 1 (signed) | 0 | no | very high | no |
| IR 66 | Tradiator2 | °C | 1 (signed) | 0 | no | very high | no |
| IR 67 | TpvController2 | °C | 1 (signed) | 0 | no | medium | no |
| IR 108 | T1 | — | — | — | no | n/a (not served) | no |
| IR 109-112 | — | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 178 b0 | Fan1Slope | — | 1 | 0 | yes | high | Modbus 0-1 (0) |
| HR 178 b1-7 | Fan1MaxSpeed | % | 1 | 0 | yes | very high | manual 20-100; Modbus 20-100 (70) |
| HR 178 b8 | Fan2Slope | — | 1 | 0 | yes | high | Modbus 0-1 (0) |
| HR 178 b9-15 | Fan2MaxSpeed | % | 1 | 0 | yes | very high | manual 20-100; Modbus 20-100 (70) |
| HR 246 b0 | Fan3Slope | — | — | — | no | n/a (not served) | — |
| HR 246 b1-7 | Fan3MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 246 b8 | Fan4Slope | — | — | — | no | n/a (not served) | — |
| HR 246 b9-15 | Fan4MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 247 b0 | Fan5Slope | — | — | — | no | n/a (not served) | — |
| HR 247 b1-7 | Fan5MaxSpeed | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 64-67 — temperatures

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

#### Where each register lives (6000XP)

| reg | served from | source frame |
|---|---|---|
| IR 64 | s16 `0x20006e28` ÷ 10 | A `+0x1c` (USART1) |
| IR 65 | s16 `0x20006a96` ÷ 10 | B `+0x1e` (USART2), the 12000XP's T1 layout |
| IR 66 | s16 `0x20006a94` ÷ 10 | B `+0x1c` (USART2), the 12000XP's T2 layout |
| IR 67 | s16 `0x20006e2a` ÷ 10 | A `+0x1e` (USART1) |

- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`).
- **IR 64 and 67 are live here**, unlike on the 12000XP. A plausibility check treats both as temperatures, but which sensor each
  one is, and so whether IR 67 is the battery temperature, isn't traced.

#### Why these ratings (6000XP)

The 6000XP manual gives NTC limits (p.56 W013, p.59 E025) but no reading of any sensor.

| field | basis |
|---|---|
| IR 64 | **medium:** the name and unit rest on the 12000XP analogy + Modbus PDF |
| IR 65 | **very high** by ARM-parity rule A, kind 4: on both units this register is the thermistor channel that owns over-temperature bits 0/2/4 ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#ir-6566-the-arm-swap-restores-the-same-sensor-role) §5), so the 12000XP's rating carries over. **Name high:** the wording differs. The physical sensor on the 6000XP board isn't proven |
| IR 66 | **very high** by the same rule: on both units it is the channel that owns over-temperature bits 1/3/5. **Name high**, with the same caveat |
| IR 67 | **medium:** a temperature by the plausibility check, but the sensor isn't traced |

[Getter, frames and the swap](#trace-evidence-6000xp).

### IR 108-112 — auxiliary temperatures (dormant on ceaa-07xx)

Not served: every register is a constant with no RAM read. Nothing shows them on the emulated segment LCD (`tools/seg6k.py`),
and the 6000XP manual v1.7.3 is silent.

#### Why these ratings (6000XP, IR 108-112)

| field | basis |
|---|---|
| IR 108-112 | **n/a (not served):** constant 0 on ccaa-xx12xx |

### HR 178 — fans 1 and 2

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

#### Where each register lives (6000XP, HR 178)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 178 | bytes `0x200063cd` (low), `0x200063ce` (high) | p.47 setting 24 `Fan Speed Setting`: Fan1/2 slope enable/disable, default disable; speed 20-100 %, default 70 % (both match the emulated `0x8C8C`) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 178 lo bits 1-7 | Fan1MaxSpeed | setting 24, `FAN1 nnn` view: seeding `0x200063cd` (this register byte, getter-checked) shows bits 1-7 (142 → `071`, 86 → `043`, 12 → `006`) |
| HR 178 hi bits 1-7 | Fan2MaxSpeed | setting 24, `FAN2 nnn` view: seeding `0x200063ce` (this register byte, getter-checked) shows bits 1-7 (142 → `071`, 86 → `043`, 12 → `006`) |
| HR 178 lo bit 0 | Fan1Slope | setting 24, `FAN1 SLOP` view (the second, after `FAN1 nnn`): bit 0 of `0x200063cd` lights icon 25.04 while clear and 25.08 while set, and Up swaps them. It is the same enable/disable pair that setting 23's `CT-EH` view draws for HR 226 bit 2. The high byte doesn't move it |
| HR 178 hi bit 0 | Fan2Slope | setting 24, `FAN2 SLOP` view (the fourth): bit 0 of `0x200063ce`, the same two icons. The low byte doesn't move it |

**Writes** (`tools/write6k.py`):

- **HR 178** accepts 20-100 % per fan, the manual's range (the byte 40-201 with the slope bit free).

#### Why these ratings (6000XP, HR 178)

| field | basis |
|---|---|
| HR 178 slope bits | **high:** LCD trace (setting 24, `FAN1 SLOP` and `FAN2 SLOP`, the enable/disable icons follow each byte's bit 0) + 6000XP manual p.47 setting 24 `Fan1/2 Slope: Enable/Disable`, default disable + Lux SNA-US 6000 manual p.34 setting 24 `Fan1 Speed New Slope`, disable (default) / enable. Not very high: the Modbus PDF row is blank ([docs/76](../../../76-raising-confidence.md)) |
| HR 178 speeds | **very high:** LCD trace (setting 24) + 6000XP manual p.47 + Modbus PDF |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 64 | Tinner | °C | 1 (signed) | 0 | no | high | no |
| IR 65 | Tradiator1 | °C | 1 (signed) | 0 | no | high | no |
| IR 66 | Tradiator2 | °C | 1 (signed) | 0 | no | high | no |
| IR 67 | OcpCount | count | 1 | 0 | no | low | no |
| IR 108 | T1 | °C | 0.1 (signed) | 1 | no | high | no |
| IR 109-112 | — | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 178 b0 | Fan1Slope | — | — | — | no | n/a (not served) | — |
| HR 178 b1-7 | Fan1MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 178 b8 | Fan2Slope | — | — | — | no | n/a (not served) | — |
| HR 178 b9-15 | Fan2MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 246 b0 | Fan3Slope | — | — | — | no | n/a (not served) | — |
| HR 246 b1-7 | Fan3MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 246 b8 | Fan4Slope | — | — | — | no | n/a (not served) | — |
| HR 246 b9-15 | Fan4MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 247 b0 | Fan5Slope | — | — | — | no | n/a (not served) | (0) |
| HR 247 b1-7 | Fan5MaxSpeed | — | — | — | no | n/a (not served) | (0) |

<!-- End of the generated part. -->

### IR 64-67 — temperatures

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 64 | `0x2000eb9f` u8, `0x2000ea2c` u16 ÷ 10, signed |
| IR 65 | `0x2000ea28` u16 ÷ 10, signed |
| IR 66 | `0x2000ea2a` u16 ÷ 10, signed |
| IR 67 | `0x2000d571` u8, `0x2000e9d6` u16, `0x2000ea4e` u16 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 64, IR 65 | **high:** Monitor Center (XR 60) shows `Tinner` and `Tradiator1` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM and DSP together (`tools/xr60_behave.py offgrid`): the over-temperature fault comes on when IR 64 or IR 108 goes 5.0 °C over its limit or below −40.0 °C; IR 65 is the third reading the same routine is given (📖). The DSP word is 0.1 °C. Which sensor each one is stays open |
| IR 66 | **high:** Monitor Center (XR 60) shows `Tradiator2` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), and it is the one that follows the power most closely. Also black-box on the ARM (`tools/xr60_trace.py inputs`): the cooling fan starts when IR 64, 65, 66 or 108 reaches 75.0 °C, and each drives it the same way, so all four are temperatures with a 0.1 °C word behind them. Which part this one measures stays open |
| IR 67 | **low:** firmware only: the DSP adds one per hardware over-current (PWM trip) event (📖). No document names it |

### IR 108-112 — auxiliary temperatures (dormant on ceaa-07xx)

#### Where each register lives (XR 60, IR 108-112)

| reg | served from |
|---|---|
| IR 108 | `0x2000ea2e` u16 |
| IR 109 | constant 0 |
| IR 110 | constant 0 |
| IR 111 | constant 0 |
| IR 112 | constant 0 |

#### Why these ratings (XR 60, IR 108-112)

| field | basis |
|---|---|
| IR 108 | **high:** Monitor Center (XR 60) shows `Tradiator3` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM and DSP together (`tools/xr60_behave.py offgrid`): the over-temperature fault comes on when IR 64 or IR 108 goes 5.0 °C over its limit or below −40.0 °C; IR 65 is the third reading the same routine is given (📖). The DSP word is 0.1 °C. Which sensor each one is stays open |
| IR 109 to IR 112 | **n/a (not served):** the register answers a constant and reads no RAM |

### HR 178 — fans 1 and 2

#### Where each register lives (XR 60, HR 178)

| reg | served from |
|---|---|
| HR 178 | constant 0 |

### HR 246-247 — fans 3-5

#### Where each register lives (XR 60, HR 246-247)

| reg | served from |
|---|---|
| HR 246 | constant 0 |
| HR 247 | constant 0 |

#### Why these ratings (XR 60, HR 246-247)

| field | basis |
|---|---|
| HR 246 lo b0, HR 246 lo b1-7, HR 246 hi b0, HR 246 hi b1-7, HR 247 b0, HR 247 b1-7 | **n/a (not served):** the register answers a constant and reads no RAM |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 178 b0 | Fan1Slope | — | — | — | no | n/a (not served) | — |
| HR 178 b1-7 | Fan1MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 178 b8 | Fan2Slope | — | — | — | no | n/a (not served) | — |
| HR 178 b9-15 | Fan2MaxSpeed | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 178 — fans 1 and 2

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 177 | **high:** traced to the CAN frame; GridBOSS manual v2.0.8 §10.1 (its Monitor Center chapter) has `Gen Rated Power(kW)` 0-25.5, and the 0.1 kW scale is what makes the byte fit that range |
| HR 179 b9, b10 | **high:** both controllers were run in emulation with each value, and §10.1 has the choice of control by voltage or SOC |
| HR 179 b5 | **high:** the ×10 is in both protection routines, and the Modbus PDF names the bit |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |
| the rest | **n/a (not served):** the settings serializer never fills this number in |

## Evidence

### IR 64-67 — temperatures

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 64 Tinner | Modbus PDF p.9 | `Tinner` | internal ring temperature, °C |
|  | 18kPV LCD | `T0/T1(°C)` Data › Other (p16), first value | 0.1 °C reading |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.15) | `T0/T1(°C)` (Data › Other figure); Menu Map glossary `T0/T1(°C)` | T0 is the test point on the low-voltage board, BDC(L) |
| IR 65 Tradiator1 | Modbus PDF p.9 | `Tradiator1` | radiator temperature 1, °C |
|  | 12000XP HMI | `T1:` Data › Other, row 7 left | 0.1 °C, signed |
|  | 12000XP manual p.51 | `T1` (Other Tab, Fig 14.13) | I/O-board temperature, highest value; normal below 87 °C, warning above 87, fault at 95 or more |
|  | 18kPV LCD | `T0/T1(°C)` Data › Other (p16), second value | 0.1 °C reading |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.15) | `T0/T1(°C)`; Menu Map glossary | T1 is the transformer test point, BDC(TF) |
| IR 66 Tradiator2 | Modbus PDF p.9 | `Tradiator2` | radiator temperature 2, °C |
|  | 12000XP HMI | `T2:` Data › Other, row 7 right | 0.1 °C, signed |
|  | 12000XP manual p.51 | `T2` (Other Tab, Fig 14.13) | motherboard temperature, highest value; normal below 90 °C, warning above 90, fault at 105 or more |
|  | 18kPV LCD | `T2/T3(°C)` Data › Other (p16), first value | 0.1 °C reading |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.15) | `T2/T3(°C)`; Menu Map glossary | T2 is the inverter (INV) board test point |
| IR 67 Tbat | Modbus PDF p.9 | `Tbat` | battery temperature, °C |
|  | 18kPV LCD | `OCP/Grid OnOff Cnt` Data › Other (p16), first value (the `OCP` half of the label; the `Grid OnOff` half is IR 14) | raw count, u16 |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.15) | `OCP/Grid OnOff Cnt` (figure); Menu Map glossary `OCP/Grid OnOffCnt` | the glossary describes only the on-grid/off-grid switch count, not the OCP value |
| IR 64-67 | 6000XP manual v1.7.3 p.56, p.59 | `Over temperature` (W013) and `Temperature too high` (E025) rows | NTC limits (warning above 87 °C; fault above 92 °C or an open NTC, about −25 °C); no reading of any sensor |
|  | Monitor Center | — | silent (its temperature items, p.9 `Min. Temp` / `Max. Temp`, are battery cell temperatures: IR 103/104) |

The Monitor Center's data page has all four in ℃, as `Tinner`, `Tradiator1`, `Tradiator2` and `tBat`. The names are the Modbus PDF's, so they settle nothing about which
sensor each is. On the 18kPV before FAAB-26xx `tBat` is wrong: IR 67 is a trip count there ([docs/65](../../../65-monitor-center-working-mode.md#the-live-data-page-and-the-stored-history)).

#### Over-temperature warning and fault: who raises them

> **Question:** the 12000XP manual (v1.2.2 p.51) gives limits for these sensors. T1: normal below 87 °C, warning above 87 °C, fault at 95 °C or more. T2: normal below 90 °C, warning above 90 °C, fault at 105 °C or more. Does the **ARM** firmware compare T1/T2 against those limits and raise the matching bits in IR 60-63? The two bits that matter are **W013** (warning bit 13, HMI `OverTempr`, manual "over temperature") and **E025** (fault bit 25, `TemprOverRange` / *Temperature fault*).
>
> **Answer, on all three ARM images: no.** No ARM image compares a temperature with those limits. On every model, W013 and E025 come into the ARM already set, as bits of a word received from another processor, and the ARM only passes them on to IR 60-63. On the 6000XP the ARM can also set E025 itself, but only from a sensor-plausibility check, not from an over-temperature limit. On all three models the ARM uses the temperatures for **fan control**, and the 12000XP and 6000XP also force the fans to full speed when the incoming W013 is set. The limits themselves must be checked on the processor that sends the word. Those processors' code was not read for this question, only the ARM images ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#ir-6566-the-arm-swap-restores-the-same-sensor-role) §5 has the DSPs' trip thresholds).

Method: static disassembly (capstone) of each ARM image; `tools/ramxref.py` for every reader and writer of the temperature RAM and of the fault/warning words; and a linear sweep of each image for compare or move instructions with the limits as immediates (0.1 °C: 870, 900, 920, 950, 1050). The only hits are on 870 and 900, and none of them is a temperature compare: 870 (`0x366`) is one entry of a per-mode constant pair (12000XP `0x08016246`, 6000XP `0x080052f8`), and 900 (`0x384`) closes a 600-900 register-number range check (12000XP `0x0801f2b0`, 6000XP `0x08036392`). A linear sweep can miss code that sits behind data, but the RAM cross-reference does not depend on it. Not checked: limits held in RAM or settings instead of immediates, and the peer processors' own images.

| model (image) | over-temp limit checked on the ARM? | W013 over-temp warning | E025 temperature fault | what the ARM does with the temperatures | confidence |
|---|---|---|---|---|---|
| **12000XP** (ceaa-07xx) | **no** | **relayed.** USART2 bank `+0xd4` bit 13. The classifier `sub_0801a678` keeps bits 10-31 from the frame (`lsr/lsl #10`, `0x0801a69e`), so W013 cannot be ARM-set | **relayed.** USART2 bank `+0xd0` bit 25. The ARM-local mask is `~0xfffdfffe` = bits 0 and 17 only (`0x0801a686`), so E025 cannot be ARM-set | fan demand `sub_080172d0` (`0x0801794a…0x080179a2`): 100 % when T2 ≥ 80.0 °C, T1 ≥ 73.0 °C **or the relayed W013 is set**; 0 once T2 < 70.0 °C and T1 < 63.0 °C | high (static; every reader of the temps and of both words read) |
| **18kPV** (FAAB-1Bxx) | **no** | **no such bit.** Warning bit 13 is `Para no BM set` on this model, and none of the 32 warning bits is an over-temperature warning (see [IR 60-63](faults.md#18kpv)). Warning bits 12-15 are copied from telemetry frame byte `0x24` (`0x08024a04…0x08024a22`) | **relayed.** Fault bits 16-31 are copied from telemetry frame bytes 4-5 (`0x0802486c…0x08024890`; frame = the 40-byte `0x44` frame received into `0x2000952c` by `sub_080245cc`); E025 is frame byte 4 bit 1. The ARM's own writes to the fault word only change byte 0 (bits 0-7) and clear bits 14 and 22 | fan demand `sub_080136f8`: takes the highest of the four temps (`0x20009a14…1a`). At 75.0 °C or more the duty is 30 + 7·(T − 75.0 °C)/2 %. Below 65.1 °C it drops to 0. Load also raises the duty. Other limits from App 26xx ([docs/83](../../../83-18kpv-fan-logic.md)) | high (static; the fan curve is also emulated) |
| **6000XP** (ccaa-xx12xx, 2025-08-06) | **no** | **relayed.** `WarningCode = (A+0x34 & ~0x1ff) \| (B+0xb4 & ~0x3ff) \| (local & 0x3ff)` (`sub_08013674`, `0x080136a4`), so bit 13 can come from either frame, never from the ARM | **relayed, and also ARM-set by a plausibility check.** `FaultCode = (A+0x30 & ~0x20001) \| (B+0xb0 & ~0x20001) \| (local 0x20007108 & 0x02020001)` (`0x08013682`). The local mask includes bit 25. The one local writer of bit 25 is `sub_080143ac` (`0x080145e0…0x080146ea`), described below | fan demand (`0x0801101c…0x08011094`): 100 when T1 or T2 ≥ 84.0 °C **or the relayed W013** (B `+0xb4` bit 13) is set; 0 when both are below 60.0 °C; 30 when either is ≥ 65.0 °C and a second input is below 3000. A ramp in `sub_08010abc` (`0x08010bce…`) works on the hotter of T1/T2 with breakpoints at 65.0, 70.0 and 74.0 °C | high (static) |

A = the 6000XP's USART1 frame at `0x20006e0c` (RX buffer `0x20004e58`, parser `sub_080272f8`). B = its USART2 frame at `0x20006a78` (RX buffer `0x20004af0`, parser `sub_0801fec4`). B fills the same role as the 12000XP's USART2 bank: same `+0x1c`/`+0x1e` temperature offsets, same `ldrsh`/÷10 getter. See [Trace evidence (6000XP)](#trace-evidence-6000xp).

**The 6000XP's local E025 is a sensor-plausibility check, not a limit check.** `sub_080143ac` reads both temperature pairs: B `+0x1c`/`+0x1e` (IR 66/65) and A `+0x1c`/`+0x1e` (IR 64/67). It counts toward setting E025 when the readings disagree in a way that suggests a bad sensor (all values 0.1 °C):

- within B's pair: one sensor reads below −10.0 °C while the other reads 10.1 °C or more;
- within A's pair: one sensor reads below −5.0 °C while the other reads 10.1 °C or more;
- across the pairs, using each pair's lower reading: B's below −10.0 °C with A's at 10.1 °C or more; B's at 20.1 °C or more with A's below −5.0 °C; or B's at 10.1 °C or more with A's below −10.0 °C.

E025 is set after 50 consecutive passes that meet one of these conditions (counter `0x200073e4`) and cleared after 50 passes that meet none (`0x200073e6`). This matches the 6000XP manual's second E025 cause, an NTC open circuit, which reads about −25 °C (6000XP manual v1.7.3 p.59). It does not implement the manual's first cause, a temperature above 92 °C (same page), or W013 at above 87 °C (p.56). Those must be checked by the sending processor.

**Manual limits per model** (for comparison; not checked by any ARM):

| model | W013 over temperature | E025 temperature fault | source |
|---|---|---|---|
| 12000XP | T1 above 87 °C, T2 above 90 °C | T1 at 95 °C or more, T2 at 105 °C or more | 12000XP manual v1.2.2 p.51 (Fig 14.13); E025/W013 rows p.74/p.75 give no number |
| 6000XP | NTC above 87 °C | NTC above 92 °C, or NTC open (−25 °C) | 6000XP manual v1.7.3 p.56 (W013), p.59 (E025) |
| 18kPV | — (no such warning) | heat-sink temperature too high, no number given | 18kPV manual v2.4.2 p.84 (*Temperature fault*) |

**What is open.** The sending processors were not read for this question: the USART2 peer on the 12000XP and the 6000XP, the USART1 peer on the 6000XP, and the 18kPV's telemetry-frame source. Whether one of them enforces the manual's limits, with what hysteresis or debounce, and on which sensor, is not settled here. [docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#ir-6566-the-arm-swap-restores-the-same-sensor-role) §5 has the 12000XP and 6000XP DSPs' trip thresholds. Next check: search the sending images for 870/900/920/950/1050. A dynamic check would also help: seed T1 at 96.0 °C in the RTOS harness and confirm that IR 60-63 stay unchanged on the ARM alone.

#### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 65: `ldrsh [0x2000ce5c+0x1e]` (`0x2000ce7a`), `sdiv` by 10; case 66: `ldrsh [+0x1c]` (`0x2000ce78`), `sdiv` by 10 (probe `0x1234 → 0x01d2`). Cases 64 and 67 read no RAM (probe `0x0000`).
- **HMI end:** Other-tab filler `sub_0800e60a` loads `BANK+0x1e` signed into row `T1:` and `BANK+0x1c` into `T2:`; a negative value is negated and the row switched from fmt 7 to fmt 8 (the minus-sign variant of 0.1 °C).
- **Render check:** seeded `0x2000ce7a = 456`, `0x2000ce78 = -123` (`--reseed`) → `T1: 45.6°C`, `T2: -12.3°C`. Expected IR 65 = 45, IR 66 = -12 (0xFFF4) by the getter's `sdiv` — derived, not read over Modbus.
- **All users of the two words:** `tools/ramxref.py` on `0x2000ce7a`/`0x2000ce78` finds four: the IR getter, the Other-tab filler,
  the bank writer `sub_08025ab8`, and the fan task `sub_080172d0`, which writes its demand to two fan-demand bytes.

#### DSP source: IR 67 is one 16-bit OCP trip counter

> **Question:** the LCD label `OCP/Grid OnOff Cnt` names two counts. Does IR 67 hold both, packed
> into one word (for example one count per byte)?
>
> **Answer: no.** IR 67 is one full 16-bit counter, the OCP count. The grid on/off count is a
> separate counter that reaches the dongle as **IR 14**. The LCD prints the two registers next to
> each other under one label.

Images: ARM `FAAB-1Bxx_20240528_App`; DSP `fAAB-xx1C_Para375_20240619` and
`FAAB-xx1C_Para075_20240619` (the DSP pair of the same release, in the private
`lxp-factory/18kpv/dsp-firmware/`). The DSPs were decompiled with Ghidra 12.1.2 + `ghidra-tms320c28x`
([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used) recipe, base `0x80000`,
`SetupF28377D.java CPU1`). DSP addresses are Ghidra's word addresses for that import.

**The path, hop by hop:**

| hop | where | what happens to the value | evidence |
|---|---|---|---|
| DSP counter | word `0x10417` | the PWM interrupt (every 50 µs) tests ePWM1's trip-zone flag register (`0x4093`) for bit 1, the cycle-by-cycle (CBC) trip flag. If it is set, it clears the flag through `0x4097` and adds 1 to `0x10417` (`INC` at `0x84fe1`). The one-shot trip interrupt also adds 1 (`INC` at `0x851a4`) | **dynamic**: both run in Ghidra's emulator ([docs/68](../../../68-ocp-trip-counter.md#checks)). No other writer |
| DSP frame | tag-5 record, bytes 5–6 | the record builder `FUN_0009717c` (tag 5) sends `0x10417` as big-endian high byte then low byte (the two reads, `0x976c4`/`0x976cc`). The same record carries the grid on/off count `0x1043b` in bytes 3–4 | static |
| ARM RAM | u16 `0x20009a32` | the frame parser `sub_08021b9c` stores bytes 5–6 as `hi*256 + lo` (`0x080229f4`), and bytes 3–4 into `0x20009a34` (IR 14) | **dynamic**: the parser emulated in Unicorn with a numbered frame. Tag 5 puts bytes 5/6 in `0x20009a32` and 3/4 in `0x20009a34`; tag values 0–4 and 6–7 (the ones tried) touch neither |
| IR 67 / LCD | IR 67; VP `5080` | served and shown as that u16, unchanged | `trace18k.py` ([18kPV table](#where-each-register-lives-18kpv)) |

**What the count means** (full proof and version history: [docs/68](../../../68-ocp-trip-counter.md)):

- It counts **PWM periods in which a hardware trip signal shut the outputs off**. The signal comes in on GPIO27, 26 and 24 (trip inputs TZ1–TZ3).
  What drives those pins on the board, and at what current, is **not traced**.
- It goes up by at most 1 per 50 µs, so one long over-current adds many. It does not count separate faults.
- **The same trips raise fault E022 `Hard over curr`** (IR 61 bit 6) once there are more than 10,000, so "over-current" is EG4's own name for them.
- **No code clears it.** It counts since the DSP last started, and wraps 65535 → 0.
- **Before DSP 12** (2023-08) the pins caused one-shot trips, and each trip added 1.
- **Para075 matches Para375**: same increment on the same flag and the same tag-5 layout. The two
  images differ byte-wise, but these routines decompile alike.

**Where packing *does* exist, so it isn't confused with IR 67:** the DSP's own event-log records
(`FUN_00093861` and its neighbours, written through `FUN_0009b9af`) pack a counter into a high byte
over a state byte (`0x10428`): the grid on/off count `0x1043b` in one record type, another counter
(`0x10418`) in another. Neither the ARM nor the dongle reads those records as IR 14 or IR 67. The
dongle registers carry the counters whole.

#### Trace evidence (6000XP)

> Image `ccaa-xx12xx_comm_250806` (monolithic, vectors at `0x08000000`; flat md5 `b7935ab74339cdff8e984a276c377974`), from the private `lxp-factory/6000xp/`. The getter rows are confirmed in the emulator (`tools/reg_ram_trace.py`). The rest is a static read, except where marked dynamic.

**IR getter.** `sub_08035088(reg)` is the same if-chain as the 12000XP's `sub_0801deec`. Its case targets were found by walking the `subs r0,#n; beq` chain:

| reg | case target | source | served |
|---|---|---|---|
| IR 64 | `0x0803591c` | s16 A `+0x1c` = `0x20006e28` | ÷ 10 (signed) |
| IR 65 | `0x0803592c` | s16 B `+0x1e` = `0x20006a96` | ÷ 10 |
| IR 66 | `0x0803593c` | s16 B `+0x1c` = `0x20006a94` | ÷ 10 |
| IR 67 | `0x0803594c` | s16 A `+0x1e` = `0x20006e2a` | ÷ 10 |

- **IR 65/66** come from **B**, the USART2 frame `0x20006a78`: parser `sub_0801fec4` reads the USART2 RX buffer `0x20004af0` and does `strh +0x1c/+0x1e`. That is the 12000XP's layout too: bank `+0x1e` → IR 65, `+0x1c` → IR 66, both ÷10.
  ⚠️ **But not on the wire** ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md) §2, `tools/tag49_map.py`, dynamic on both images): the 6000XP stores tag 0's frame word `+0x20` into `+0x1c` (IR 66) and `+0x22` into `+0x1e` (IR 65). The 12000XP's parser does the reverse (`+0x20` → IR 65, `+0x22` → IR 66). The DSPs swap them as well ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md) §5, Ghidra): on both models IR 65 ends up as the thermistor channel that owns over-temperature bits 0/2/4 and IR 66 the one with bits 1/3/5, so the two swaps cancel. That is the same sensor *role*; which physical sensor it is on each board is not proven (the thresholds differ: 75/81 °C vs 95/105 °C on the 12000XP, 87/95 °C for both channels on the 6000XP).
- **IR 64 and IR 67 are live here**, unlike the 12000XP, where both are constant 0. They come from **A**, a second frame `0x20006e0c` that `sub_080272f8` parses from the USART1 RX buffer `0x20004e58`. On the 12000XP, USART1 is not brought up ([ARM-USART1](../../ARM-USART1-open.md)), so this is a 6000XP-only link.
  - The [plausibility check](#over-temperature-warning-and-fault-who-raises-them) handles A's pair just like B's, so both words are temperatures.
  - Which sensor each one is, and so whether IR 67 really is a battery temperature here, is **not traced**.
  - The USART1 peer is unidentified. A hint: the USART1 receive task `sub_08027902` also sets and clears the ARM-local E017 (shown as `ComLossMppt` on the 12000XP HMI). That suggests the MPPT controller, but this is an inference, not proven.
- **Confidence:** the register-to-RAM mapping is high (getter read, same pattern as the 12000XP's proven getter). No screen label can be tied to these registers, because the 6000XP's HMI strings are not in the com image ([`docs/12`](../../../12-6000xp.md#the-hmi-strings-are-not-in-the-com-mcu-firmware)).

#### Names and terminology

- **Three names per sensor (12000XP):** Modbus PDF `Tradiator1` = HMI `T1` = manual "I/O board temperature"; Modbus PDF
  `Tradiator2` = HMI `T2` = manual "motherboard temperature". The link is the shared RAM word, not the wording: the manual never
  says "radiator".
- **Not IR 108:** the Modbus PDF's IR 108 is *also* named `T1` ("12K BT temperature") but is a dormant constant on the 12000XP
  ([IR 108-112](#ir-108-112--auxiliary-temperatures-dormant-on-ceaa-07xx)). Key HMI `T1`/`T2` to IR 65/66.

#### Conflicts

- **Over-temperature limits on the 12000XP:** the manual gives T1 87/95 °C and T2 90/105 °C (warning/fault). The DSP trips its
  two channels at 75/81 °C (bits 0/2/4, IR 65) and 95/105 °C (bits 1/3/5, IR 66)
  ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#ir-6566-the-arm-swap-restores-the-same-sensor-role) §5).

### IR 108-112 — auxiliary temperatures (dormant on ceaa-07xx)

#### Labels by source (IR 108-112)

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 108 T1 | Modbus PDF p.11 | `T1` | "12K BT" temperature, 0.1 °C |
|  | 18kPV LCD | `T3` Data › Other (p16), second value of `T2/T3(°C)` | 0.1 °C, 1 dp |
|  | 18kPV manual v2.4.2 p.76 (Data › Other figure); LCD Menu Map p.15 | `T2/T3(°C)` | T3 is the temperature test point on the DC high-voltage board (BDC(H)), in °C |
|  | others | — | silent (no 12000XP/6000XP screen or manual entry; Monitor Center Overview silent) |
| IR 109-112 T2-T5 | Modbus PDF p.11 | `T2` … `T5` | reserved, 0.1 °C |

The Monitor Center is silent on IR 108-112.

#### Trace evidence (12000XP, IR 108-112)

- **Modbus end:** `tools/reg_ram_trace.py` — IR 108-112 read no RAM (`reads=[]`, probe `0x0000`): constants on this image.
- **HMI end:** no Data-menu row sources these registers (the Other tab's hidden `T0:`/`T3:` rows also have no source, `src=[]`).
- **Black box (T26):** booting the RTOS harness on the factory image and reading IR 104-120 returns `0` for IR 108-112. Feeding a
  USART2 safety frame doesn't move them, and they aren't in the safety-CPU getter sweep
  ([`docs/33`](../../../33-usart2-telemetry-bank.md) / `SAFETY_TELEMETRY`).
- **Our firmware:** `IR_T1` (108) is referenced nowhere outside the register map, so both images serve `0`: not a parity gap.

### HR 178 — fans 1 and 2

#### Labels by source (HR 178)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 178 lo bit 0 Fan1Slope / hi bit 0 Fan2Slope | Modbus PDF p.25 | — (row number only) | no name |
|  | 12000XP HMI | `Fan1 Slope:` / `Fan2 Slope:` Settings › Other rows 2-3 | checkbox |
|  | 12000XP manual p.59 (Fig 14.27) | `Fan1 – Fan5 Slope` | turns a custom fan-speed slope on or off per fan |
|  | 6000XP LCD | setting 24 `FAN1 SLOP` / `FAN2 SLOP` views | enable/disable icon pair (25.04 off, 25.08 on) |
|  | 6000XP manual p.47 | setting 24 `Fan Speed Setting` › `Fan1/2 Slope` | enable/disable, default disable |
|  | Lux SNA-US 6000 manual p.34 | `Fan1 Speed New Slope` | fan slope option, default disable |
|  | Monitor Center: 12000XP manual §16.5 p.71 | `Fan speed slope 1 – 5` | choose the default or a new slope |
| HR 178 lo bits 1-7 Fan1MaxSpeed / hi bits 1-7 Fan2MaxSpeed | Modbus PDF p.25 | — (row number only) | no name |
|  | 12000XP HMI | `Fan1 Max Speed:` / `Fan2 Max Speed:` Settings › Other rows 2-3 | editable %, 5 % steps |
|  | 12000XP manual p.59 (Fig 14.27) | `Fan1 – Fan5 Max Speed` | each fan's top speed; 70 % default, 0-100 % |
|  | 6000XP LCD | setting 24 `FAN1 nnn` / `FAN2 nnn` views | % |
|  | 6000XP manual p.47 | setting 24 `Fan Speed Setting` | fan speed 20-100 %, default 70 % |
|  | Lux SNA-US 6000 manual p.34 | `Fan1 Speed Percent` / `Fan2 Speed Percent` | fan speed setting |
|  | Monitor Center: 12000XP manual §16.5 p.71; 6000XP manual v1.1.7 p.24, v1.6.3 p.32 | `Fan 1 – 5 Max Speed` (12000XP); `Fan 1 Max Speed(%)` / `Fan 2 Max Speed(%)` (6000XP) | sets the cooling fan's maximum speed; 10-100 % (12000XP), 50-100 % (6000XP) |

| field | our description vs the Monitor Center |
|---|---|
| HR 178 lo bit 0 Fan1Slope | adds: what the bit does in the fan task (the 12000XP chapter's "default or new slope" doesn't say) |
| HR 178 lo bits 1-7 Fan1MaxSpeed | corrects: the 6000XP chapters' 50-100 % is narrower than the 6000XP's 20-100 % writes. Adds: the bit packing and the boot reset |
| HR 178 hi bit 0 Fan2Slope | adds: as Fan1Slope |
| HR 178 hi bits 1-7 Fan2MaxSpeed | corrects: as Fan1MaxSpeed |

#### Trace evidence (12000XP, HR 178)

- **Settings › Other page (`sub_0800d5dc`):** straight-line, no branches — draws field ids 0x11 (CT Power Offset), 0x14/0x13 (Fan1 Slope/Max), 0x16/0x15 (Fan2), 0x1a/0x19 (Fan4), 0x1c/0x1b (Fan5) through `sub_08010760`. Fan3 (ids 0x17/0x18) is passed by **no** `sub_08010760` call site in the image (all 95 checked), and after the Other page renders its field-table entries are the only fan entries with no screen box written (`+0x14..0x17` stay 0). So Fan3 is left off by a fixed layout, not hidden by a model, variant or fan-count flag.
- **Fan task (`sub_080172d0`):** reads settings `+0x27/+0x28/+0x21/+0x22` (Fan1/2/4/5) only; what it does is under [12000XP](#what-the-fan-bytes-do). A scan of every function for byte/half/word loads of settings `+0x21/22/27/28/29` (`0x2000c85c` base) finds only this task, the HR getter `sub_0801d48c`, the default init `sub_0801319a`, the boot sanitizer `sub_08013808` and the HMI drawers/editors.

#### Boot values (12000XP)

- **HR 178:** the factory-default init `sub_0801319a` writes `0x8D` (70 %, slope set) to all five fan bytes, which is what the
  short getter-sim boot serves (`0x8D8D`). Later in boot the settings load (`0x8016788`) puts 0 in them in the emulator, and
  the sanitizer resets any speed outside 11-100 to `(byte & 1) | 0x8C`, giving 70 % with slope **clear**. The full HMI boot and
  the Modbus write harness both see `0x8C`. On a unit the result depends on its stored settings. The 12000XP manual's
  Fig 14.27 shows the slope boxes clear (speeds 70/70/75/80 %).

#### Conflicts (HR 178)

- **12000XP fan ranges, manual vs itself:** p.59 gives Max Speed 0-100 % (and a 10-100 % range under the Slope checkbox); p.71
  gives 10-100 % (portal field hint `[10, 100]`). The firmware accepts 10-100 on both the HMI and Modbus paths, so p.71 is right.
- **12000XP manual fan rows:** Fig 14.27 shows `Fan1`, `Fan2`, `Fan4`, `Fan5` Slope + Max Speed, as the HMI does; its text says
  "Fan1 – Fan5". The portal (§16.5, Fig 16.5) has `Fan 1/2 Max Speed(%)` and `Fan speed slope 1/2` with "Default / New Slope" buttons.

### HR 246-247 — fans 3-5

#### Labels by source (HR 246-247)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 246 lo Fan3 (slope b0, max speed b1-7) | 12000XP HMI | `Fan3 Max Speed:` / `Fan3 Slope:` field-table entries 23/24 | labels exist, but no page draws them |
|  | 12000XP manual p.59 | `Fan1 – Fan5 Slope`; `Fan1 – Fan5 Max Speed` | per-fan slope enable and maximum speed; Fig 14.27 has no Fan3 row |
|  | Lux SNA-US 12K manual p.38 (12000XP) | `Other` | max speed and slope curve for five fans |
|  | Monitor Center: 12000XP manual §16.5 p.71 | `Fan 1 – 5 Max Speed`; `Fan speed slope 1 – 5` | max speed 10-100 %; slope default or new |
| HR 246 hi / HR 247 lo Fan4, Fan5 (slope b0, max speed b1-7) | 12000XP HMI | `Fan4 Slope:` / `Fan4 Max Speed:` (Other row 4); `Fan5 Slope:` / `Fan5 Max Speed:` (row 5) | checkbox + % |
|  | 12000XP manual p.59 (Fig 14.27) | `Fan1 – Fan5 Slope`; `Fan1 – Fan5 Max Speed` | per-fan slope enable and maximum speed (range printed 10-100 % for slope, 0-100 % for speed) |
|  | Lux SNA-US 12K manual p.38 (12000XP) | `Other` | max speed and slope curve for five fans |
|  | Monitor Center: 12000XP manual §16.5 p.71 | `Fan 1 – 5 Max Speed`; `Fan speed slope 1 – 5` | max speed 10-100 %; slope default or new |

| field | our description vs the Monitor Center |
|---|---|
| HR 246 lo b0 Fan3Slope | — (silent; 12000XP §16.5 names fans 1-5 as a range) |
| HR 246 lo b1-7 Fan3MaxSpeed | — (as above) |
| HR 246 hi b0 Fan4Slope | agrees (12000XP §16.5); Overview silent |
| HR 246 hi b1-7 Fan4MaxSpeed | agrees (12000XP §16.5 range 10-100); Overview silent |
| HR 247 b0 Fan5Slope | agrees (12000XP §16.5); Overview silent |
| HR 247 b1-7 Fan5MaxSpeed | agrees (12000XP §16.5); Overview silent |

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

#### HR 246 low byte (fan 3): never used on the 12000XP

- **Readers of `0x2000c885`:** the HR getter, default init, the boot sanitizer, and the drawers and editors
  `sub_08008394`/`sub_080083d8` that no page draws. The fan task `sub_080172d0` never reads it. A seeded `0x43` (✓ 33 %) appears
  on no Settings screen.
- **DSP:** flipping bit 0, or changing the max speed from 70 to 30 %, moves no byte. Each value was written on its own fresh
  boot of ceaa-07xx, then DSP config blocks 0-11 were built and compared over the full 64-byte frame, residue offsets included.
  Control: HR 21 bit 1 moves block 0 `0x2c` in the same run.
- **The high byte (Fan4) is live.**

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

### IR 64-67 — temperatures

- **IR 65 / 66 (Tradiator1/2):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`t_rad1`/`t_rad2`, **served /10**), asserted by `test_safety_cpu_telemetry_reaches_modbus`.
- **IR 64 (Tinner) / IR 67 (Tbat):** _No automated test exercises these registers yet_ — they read constant 0 on ceaa-07xx (getter `reads=[]`); a dormant-parity test like IR 108-112's would pin that.

### IR 108-112 — auxiliary temperatures (dormant on ceaa-07xx)

- **Dormant parity (T26):** [`test_arm_sim.py`](../../../../tests/test_arm_sim.py)
  `test_aux_temp_regs_dormant` reads IR 108-112 on both images and asserts they are all
  `0` (no phantom data) — the externally observable fact for a dormant register.
- **Whole-surface parity (T23):** also read and diffed in
  [`test_regsweep.py`](../../../../tests/test_regsweep.py) (the **match** bucket, both `0`).

### HR 178 — fans 1 and 2

- **HR 178:** [`tests/test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) `test_fan_cfg_write_validator` — factory oracle: the per-byte 10-100 % write range, slope bit free, reject = exception 3 with nothing stored, and the byte → RAM placement (shared with HR 246/247). Factory-only: our firmware's write validator is not checked against it yet.

### HR 246-247 — fans 3-5

- **HR 246, HR 247:** [`tests/test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) `test_fan_cfg_write_validator` — factory oracle for the per-byte 10-100 % write range, HR 247's ignored high byte, and the byte → RAM placement (Fan3 `0x2000c885`, Fan4 `0x2000c87d`, Fan5 `0x2000c87e`).

## History

### IR 64-67 — temperatures

- 2026-12: this file gave IR 67 as the OCP count on every 18kPV firmware. That holds only before FAAB-26xx; an owner's report led to the
  [version check](#ir-67-changed-at-faab-26xx).
- 2026-12: IR 67 was split into one row per meaning: `Tbat`, and the 18kPV's `OcpCount`. No rating changed.
- 2026-12: 18kPV IR 64-66 raised from medium to high name, very high unit. The older manual revisions' figure settled the unit,
  and the LCD Menu Map the names.
- 2026-12: 6000XP IR 65 and 66 raised from medium to very high by ARM-parity rule A, kind 4 (owner decision).
- 12000XP IR 64 and 67 were noted as "not yet traced" and "likely BMS over CAN1". They are constant 0: there is no source to
  trace.

### IR 108-112 — auxiliary temperatures (dormant on ceaa-07xx)

- 2026-12: 18kPV IR 108 name raised from medium to high, once the LCD Menu Map counted as part of the manual; its unit raised from
  medium to very high on the older manuals' `(°C)` figure.
- IR 109-112 were first called unnamed; the Modbus PDF does name them (p.11).
- The BMS pack temperatures were first placed at IR 105 or IR 67; they are at IR 103/104.

### HR 178 — fans 1 and 2

- 2026-12: 6000XP slope bits (b0, b8) raised from medium to high. The LCD's setting 24 had two views that the first trace missed,
  `FAN1 SLOP` and `FAN2 SLOP`, whose enable/disable icons follow the bits (`tools/seg6k.py`).

### HR 246-247 — fans 3-5

- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 246 lo b0, lo b1-7 on the 12000XP went from high to n/a (unused).
