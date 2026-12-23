# IR 64-67 — temperatures

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 64 | Tinner | all | Internal temperature | A board temperature, without its decimal. Which sensor it is depends on the model. **18kPV:** The LCD's T0: the low-voltage (BDC) board. **6000XP:** Which sensor it is isn't traced. **12000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 65 | Tradiator1 | all | Radiator temperature 1 | A power-stage temperature, without its decimal. The place it is measured depends on the model. **12000XP:** The I/O board, T1 on the HMI and in the manual. **18kPV:** The LCD's T1: the transformer, BDC(TF). **6000XP:** Plays the same role as the 12000XP's. The sensor itself isn't proven. | HMI trace |
| IR 66 | Tradiator2 | all | Radiator temperature 2 | Another power-stage temperature, without its decimal. The place it is measured depends on the model. **12000XP:** The motherboard, T2 on the HMI and in the manual. **18kPV:** The LCD's T2: the inverter board. **6000XP:** Plays the same role as the 12000XP's. The sensor itself isn't proven. **XR 60:** It drives the cooling fan like the other three. Which part it measures isn't known. | HMI trace |
| IR 67 | OcpCount | 12000XP, 18kPV, XR 60 | Over-current trip count | How often the hardware over-current protection has tripped. Wraps at 65535. **12000XP:** Not served. | HMI trace |
| IR 67 | Tbat | 6000XP | Battery temperature | The Modbus PDF's name for this temperature. The battery's own cell temperatures are IR 103 and 104. **6000XP:** Whether it is the battery's isn't traced. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

`models` says where a row applies; a register with two meanings has two rows ([rules](provenance.md#registers-whose-meaning-differs)).

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 64-67 there are [the AC-couple energy of ports 3 and 4](GB-IR042_119-energy.md).
- **Temperatures are signed whole °C.** The inverter holds them at 0.1 °C, and the register divides by 10, dropping the
  fraction. The screens' extra decimal isn't reachable over Modbus. Treat the registers as s16: the Modbus PDF marks them
  signed, though its range column prints 0-65535.
- **IR 67 isn't a temperature on the 18kPV or XR 60.** There it is the over-current (OCP) trip count, a plain unsigned 16-bit counter with
  no unit. Don't decode it as a packed pair: the grid on/off count is IR 14
  ([IR 12-14](IR012_014-VacR_VacS_VacT.md#18kpv)).
- **IR 64 and 67 are served on the 18kPV and 6000XP only.** The 12000XP reads a constant 0.
- **The sensor locations differ per model:**

  | reg | 12000XP | 18kPV | 6000XP |
  |---|---|---|---|
  | IR 64 | not served | low-voltage board, BDC(L) | not traced |
  | IR 65 | I/O board (`T1`) | transformer, BDC(TF) | same role as the 12000XP's; physical sensor not proven |
  | IR 66 | motherboard (`T2`) | inverter board (INV) | same role as the 12000XP's; physical sensor not proven |
  | IR 67 | not served | not a temperature | not traced |

- **No ARM image checks the manuals' over-temperature limits.** The W013 and E025 bits arrive from another processor
  ([who raises them](#over-temperature-warning-and-fault-who-raises-them)).
- **Battery cell temperatures** are IR 103/104 ([`IR081_106-BMS`](IR081_106-BMS.md)), from the BMS.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 64 | Tinner | — | — | — | no | n/a (not served) | no |
| IR 65 | Tradiator1 | °C | 1 (signed) | 0 | yes | very high | no |
| IR 66 | Tradiator2 | °C | 1 (signed) | 0 | yes | very high | no |
| IR 67 | OcpCount | — | — | — | no | n/a (not served) | no |

### Where the data comes from

| reg | served from | shown as (Data › Other, row 7) |
|---|---|---|
| IR 65 | USART2 bank `BANK+0x1e` ÷ 10 | `T1:` left, 0.1 °C, signed (`45.6°C`) |
| IR 66 | USART2 bank `BANK+0x1c` ÷ 10 | `T2:` right, 0.1 °C, signed (`-12.3°C`) |
| IR 64, 67 | constant 0 (the getter reads no RAM) | nothing; the Other tab's hidden `T0:` row has no source either |

- The bank ([`docs/33`](../../33-usart2-telemetry-bank.md)) holds the temperatures in 0.1 °C, signed. The getter truncates toward
  zero, so −0.9 °C reads 0.
- **The ARM uses both temperatures for fan control**: full speed at T2 ≥ 80.0 °C or T1 ≥ 73.0 °C, off once T2 < 70.0 °C and
  T1 < 63.0 °C ([details](#over-temperature-warning-and-fault-who-raises-them)).

### Why these ratings

| field | basis |
|---|---|
| IR 64, IR 67 | **n/a (not served):** constant 0. No HMI row has a source for them, and the 12000XP manual doesn't mention them |
| IR 65 | **very high:** HMI `T1:` + 12000XP manual p.51 (Fig 14.13) + Modbus PDF. **Name high:** the wording differs (Modbus PDF `Tradiator1`, manual "I/O-board temperature, highest value"). **Limits medium:** 12000XP manual only |
| IR 66 | **very high:** HMI `T2:` + 12000XP manual p.51 (Fig 14.13) + Modbus PDF. **Name high:** the wording differs (Modbus PDF `Tradiator2`, manual "motherboard temperature, highest value"). **Limits medium:** 12000XP manual only |

The manual's limits: T1 normal below 87 °C, warning above 87 °C, fault at 95 °C or more; T2 normal below 90 °C, warning above
90 °C, fault at 105 °C or more.

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 64 68` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 64 | Tinner | °C | 1 (signed) | 0 | yes | high | no |
| IR 65 | Tradiator1 | °C | 1 (signed) | 0 | yes | high | no |
| IR 66 | Tradiator2 | °C | 1 (signed) | 0 | yes | high | no |
| IR 67 | OcpCount | — | 1 | 0 | yes | high | no |

### Where each register lives (18kPV)

| reg | served from | VP | shown as (Data › Other, p16) |
|---|---|---|---|
| IR 64 | s16 `0x20009a18` ÷ 10 (flag byte `0x20009b2c` read too) | `507C` = RAM (reg × 10) | `T0/T1(°C)`, first value, s16 3.1 digits |
| IR 65 | `0x20009a14` ÷ 10 | `507D` | `T0/T1(°C)`, second value |
| IR 66 | `0x20009a16` ÷ 10 | `507E` | `T2/T3(°C)`, first value |
| IR 67 | u16 `0x20009a32`, raw | `5080` | `OCP/Grid OnOff Cnt`, first value, u16 5.0; the second value is IR 14 |

- **IR 67 counts the DSP's hardware over-current (cycle-by-cycle) trips.** It wraps at 65535, and nothing clears it
  ([DSP source](#dsp-source-ir-67-is-one-16-bit-ocp-trip-counter)).
- IR 67's getter also reads the battery-temperature candidates `0x200099d6` / `0x200098fe` (chosen by bit 1 of `0x200088ed`), but
  seeding them leaves IR 67 unchanged. Only `0x20009a32` reaches it.

### Why these ratings (18kPV)

| field | name | unit |
|---|---|---|
| IR 64 | **high:** LCD `T0` + Menu Map p.15: T0 is the test point on the low-voltage board (BDC(L)). The Modbus PDF's `Tinner` (internal ring) is set aside | **very high:** LCD 0.1 °C (served = that RAM ÷ 10) + manual figure `(°C)` + Menu Map °C + Modbus PDF 1 °C |
| IR 65 | **high:** LCD `T1` + Menu Map p.15: T1 is the transformer test point (BDC(TF)). The Modbus PDF's `Tradiator1` is set aside | **very high:** as IR 64 |
| IR 66 | **high:** LCD `T2` + Menu Map p.15: T2 is the inverter-board test point (INV). The Modbus PDF's `Tradiator2` is set aside | **very high:** as IR 64 |
| IR 67 | **high:** LCD `OCP` count + the manual figure's `OCP/Grid OnOff Cnt`, same label and place. The Modbus PDF's battery temperature is set aside on this image ([rule](provenance.md#confidence-scale)) | raw count, no unit |

- **Manual figure:** the Data › Other figure is in the [older 18kPV manual revisions](provenance.md#older-18kpv-manual-revisions)
  (v2.4.2 p.76, v2.1 p.81, v1.3.0 p.57, where the degree sign didn't render), with `T0/T1(°C)`, `T2/T3(°C)` and
  `OCP/Grid OnOff Cnt` in the same places as LCD p16. v2.7.6 has no Data › Other description and never mentions an OCP counter;
  its only temperature text is the *Temperature fault* in §12.4 (p.70), which names no sensor.
- **Menu Map:** the [18kPV LCD Menu Map](provenance.md#the-18kpv-lcd-menu-map), linked from the manual's p.52 QR code, counts as
  part of the manual. It is the only source that says where each sensor is.
- **Why the names stop at high:** the Modbus PDF's names describe different places.
- **The DSP trace of IR 67** is firmware evidence. It confirms the LCD + manual reading and rules out packing, but doesn't
  change the rating.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 64 | Tinner | °C | 1 (signed) | 0 | no | medium | no |
| IR 65 | Tradiator1 | °C | 1 (signed) | 0 | no | very high | no |
| IR 66 | Tradiator2 | °C | 1 (signed) | 0 | no | very high | no |
| IR 67 | Tbat | °C | 1 (signed) | 0 | no | medium | no |

### Where each register lives (6000XP)

| reg | served from | source frame |
|---|---|---|
| IR 64 | s16 `0x20006e28` ÷ 10 | A `+0x1c` (USART1) |
| IR 65 | s16 `0x20006a96` ÷ 10 | B `+0x1e` (USART2), the 12000XP's T1 layout |
| IR 66 | s16 `0x20006a94` ÷ 10 | B `+0x1c` (USART2), the 12000XP's T2 layout |
| IR 67 | s16 `0x20006e2a` ÷ 10 | A `+0x1e` (USART1) |

- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`).
- **IR 64 and 67 are live here**, unlike on the 12000XP. A plausibility check treats both as temperatures, but which sensor each
  one is, and so whether IR 67 is the battery temperature, isn't traced.

### Why these ratings (6000XP)

The 6000XP manual gives NTC limits (p.56 W013, p.59 E025) but no reading of any sensor.

| field | basis |
|---|---|
| IR 64 | **medium:** the name and unit rest on the 12000XP analogy + Modbus PDF |
| IR 65 | **very high** by ARM-parity rule A, kind 4: on both units this register is the thermistor channel that owns over-temperature bits 0/2/4 ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#ir-6566-the-arm-swap-restores-the-same-sensor-role) §5), so the 12000XP's rating carries over. **Name high:** the wording differs. The physical sensor on the 6000XP board isn't proven |
| IR 66 | **very high** by the same rule: on both units it is the channel that owns over-temperature bits 1/3/5. **Name high**, with the same caveat |
| IR 67 | **medium:** a temperature by the plausibility check, but the sensor isn't traced |

[Getter, frames and the swap](#trace-evidence-6000xp).

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 64 | Tinner | °C | 1 (signed) | 0 | no | low name, medium unit | no |
| IR 65 | Tradiator1 | °C | 1 (signed) | 0 | no | low name, medium unit | no |
| IR 66 | Tradiator2 | °C | 1 (signed) | 0 | no | low name, medium unit | no |
| IR 67 | OcpCount | count | 1 | 0 | no | low | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 64 | `0x2000eb9f` u8, `0x2000ea2c` u16 ÷ 10, signed |
| IR 65 | `0x2000ea28` u16 ÷ 10, signed |
| IR 66 | `0x2000ea2a` u16 ÷ 10, signed |
| IR 67 | `0x2000d571` u8, `0x2000e9d6` u16, `0x2000ea4e` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 64, IR 65 | **low name, medium unit:** black-box on the ARM and DSP together (`tools/xr60_behave.py offgrid`): the over-temperature fault comes on when IR 64 or IR 108 goes 5.0 °C over its limit or below −40.0 °C; IR 65 is the third reading the same routine is given (📖). The DSP word is 0.1 °C. Which sensor each one is stays open |
| IR 66 | **low name, medium unit:** black-box on the ARM (`tools/xr60_trace.py inputs`): the cooling fan starts when IR 64, 65, 66 or 108 reaches 75.0 °C, and each drives it the same way, so all four are temperatures with a 0.1 °C word behind them. Which part this one measures stays open |
| IR 67 | **low:** firmware only: the DSP adds one per hardware over-current (PWM trip) event (📖). No document names it |

## Evidence

### Labels by source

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

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: IR 64 Tinner, IR 65 Tradiator1, IR 66 Tradiator2, IR 67 Tbat.

### Over-temperature warning and fault: who raises them

> **Question:** the 12000XP manual (v1.2.2 p.51) gives limits for these sensors. T1: normal below 87 °C, warning above 87 °C, fault at 95 °C or more. T2: normal below 90 °C, warning above 90 °C, fault at 105 °C or more. Does the **ARM** firmware compare T1/T2 against those limits and raise the matching bits in IR 60-63? The two bits that matter are **W013** (warning bit 13, HMI `OverTempr`, manual "over temperature") and **E025** (fault bit 25, `TemprOverRange` / *Temperature fault*).
>
> **Answer, on all three ARM images: no.** No ARM image compares a temperature with those limits. On every model, W013 and E025 come into the ARM already set, as bits of a word received from another processor, and the ARM only passes them on to IR 60-63. On the 6000XP the ARM can also set E025 itself, but only from a sensor-plausibility check, not from an over-temperature limit. On all three models the ARM uses the temperatures for **fan control**, and the 12000XP and 6000XP also force the fans to full speed when the incoming W013 is set. The limits themselves must be checked on the processor that sends the word. Those processors' code was not read for this question, only the ARM images ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#ir-6566-the-arm-swap-restores-the-same-sensor-role) §5 has the DSPs' trip thresholds).

Method: static disassembly (capstone) of each ARM image; `tools/ramxref.py` for every reader and writer of the temperature RAM and of the fault/warning words; and a linear sweep of each image for compare or move instructions with the limits as immediates (0.1 °C: 870, 900, 920, 950, 1050). The only hits are on 870 and 900, and none of them is a temperature compare: 870 (`0x366`) is one entry of a per-mode constant pair (12000XP `0x08016246`, 6000XP `0x080052f8`), and 900 (`0x384`) closes a 600-900 register-number range check (12000XP `0x0801f2b0`, 6000XP `0x08036392`). A linear sweep can miss code that sits behind data, but the RAM cross-reference does not depend on it. Not checked: limits held in RAM or settings instead of immediates, and the peer processors' own images.

| model (image) | over-temp limit checked on the ARM? | W013 over-temp warning | E025 temperature fault | what the ARM does with the temperatures | confidence |
|---|---|---|---|---|---|
| **12000XP** (ceaa-07xx) | **no** | **relayed.** USART2 bank `+0xd4` bit 13. The classifier `sub_0801a678` keeps bits 10-31 from the frame (`lsr/lsl #10`, `0x0801a69e`), so W013 cannot be ARM-set | **relayed.** USART2 bank `+0xd0` bit 25. The ARM-local mask is `~0xfffdfffe` = bits 0 and 17 only (`0x0801a686`), so E025 cannot be ARM-set | fan demand `sub_080172d0` (`0x0801794a…0x080179a2`): 100 % when T2 ≥ 80.0 °C, T1 ≥ 73.0 °C **or the relayed W013 is set**; 0 once T2 < 70.0 °C and T1 < 63.0 °C | high (static; every reader of the temps and of both words read) |
| **18kPV** (FAAB-1Bxx) | **no** | **no such bit.** Warning bit 13 is `Para no BM set` on this model, and none of the 32 warning bits is an over-temperature warning (see [IR 60-63](IR060_063-FaultCode_WarningCode.md#18kpv)). Warning bits 12-15 are copied from telemetry frame byte `0x24` (`0x08024a04…0x08024a22`) | **relayed.** Fault bits 16-31 are copied from telemetry frame bytes 4-5 (`0x0802486c…0x08024890`; frame = the 40-byte `0x44` frame received into `0x2000952c` by `sub_080245cc`); E025 is frame byte 4 bit 1. The ARM's own writes to the fault word only change byte 0 (bits 0-7) and clear bits 14 and 22 | fan demand `sub_080136f8`: takes the highest of the four temps (`0x20009a14…1a`). At 75.0 °C or more the duty is 30 + 7·(T − 75.0 °C)/2 %. Below 65.1 °C it drops to 0. Load also raises the duty | high (static) |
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

**What is open.** The sending processors were not read for this question: the USART2 peer on the 12000XP and the 6000XP, the USART1 peer on the 6000XP, and the 18kPV's telemetry-frame source. Whether one of them enforces the manual's limits, with what hysteresis or debounce, and on which sensor, is not settled here. [docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#ir-6566-the-arm-swap-restores-the-same-sensor-role) §5 has the 12000XP and 6000XP DSPs' trip thresholds. Next check: search the sending images for 870/900/920/950/1050. A dynamic check would also help: seed T1 at 96.0 °C in the RTOS harness and confirm that IR 60-63 stay unchanged on the ARM alone.

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 65: `ldrsh [0x2000ce5c+0x1e]` (`0x2000ce7a`), `sdiv` by 10; case 66: `ldrsh [+0x1c]` (`0x2000ce78`), `sdiv` by 10 (probe `0x1234 → 0x01d2`). Cases 64 and 67 read no RAM (probe `0x0000`).
- **HMI end:** Other-tab filler `sub_0800e60a` loads `BANK+0x1e` signed into row `T1:` and `BANK+0x1c` into `T2:`; a negative value is negated and the row switched from fmt 7 to fmt 8 (the minus-sign variant of 0.1 °C).
- **Render check:** seeded `0x2000ce7a = 456`, `0x2000ce78 = -123` (`--reseed`) → `T1: 45.6°C`, `T2: -12.3°C`. Expected IR 65 = 45, IR 66 = -12 (0xFFF4) by the getter's `sdiv` — derived, not read over Modbus.
- **All users of the two words:** `tools/ramxref.py` on `0x2000ce7a`/`0x2000ce78` finds four: the IR getter, the Other-tab filler,
  the bank writer `sub_08025ab8`, and the fan task `sub_080172d0`, which writes its demand to two fan-demand bytes.

### DSP source: IR 67 is one 16-bit OCP trip counter

> **Question:** the LCD label `OCP/Grid OnOff Cnt` names two counts. Does IR 67 hold both, packed
> into one word (for example one count per byte)?
>
> **Answer: no.** IR 67 is one full 16-bit counter, the OCP count. The grid on/off count is a
> separate counter that reaches the dongle as **IR 14**. The LCD prints the two registers next to
> each other under one label.

Images: ARM `FAAB-1Bxx_20240528_App`; DSP `fAAB-xx1C_Para375_20240619` and
`FAAB-xx1C_Para075_20240619` (the DSP pair of the same release, in the private
`lxp-factory/18kpv/dsp-firmware/`). The DSPs were decompiled with Ghidra 12.1.2 + `ghidra-tms320c28x`
([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used) recipe, base `0x80000`,
`SetupF28377D.java CPU1`). DSP addresses are Ghidra's word addresses for that import.

**The path, hop by hop:**

| hop | where | what happens to the value | evidence |
|---|---|---|---|
| DSP counter | word `0x10417` | the DSP's control code tests ePWM1's trip-zone flag register (`0x4093`) for bit 1, the cycle-by-cycle (CBC) trip flag. If it is set, it clears the flag through `0x4097` and adds 1 to `0x10417` (`INC` at `0x84fe1`, in `FUN_00084f95`) | static; Ghidra's reference list for `0x10417` has exactly 3 entries: this one write and two reads |
| DSP frame | tag-5 record, bytes 5–6 | the record builder `FUN_0009717c` (tag 5) sends `0x10417` as big-endian high byte then low byte (the two reads, `0x976c4`/`0x976cc`). The same record carries the grid on/off count `0x1043b` in bytes 3–4 | static |
| ARM RAM | u16 `0x20009a32` | the frame parser `sub_08021b9c` stores bytes 5–6 as `hi*256 + lo` (`0x080229f4`), and bytes 3–4 into `0x20009a34` (IR 14) | **dynamic**: the parser emulated in Unicorn with a numbered frame. Tag 5 puts bytes 5/6 in `0x20009a32` and 3/4 in `0x20009a34`; tag values 0–4 and 6–7 (the ones tried) touch neither |
| IR 67 / LCD | IR 67; VP `5080` | served and shown as that u16, unchanged | `trace18k.py` ([18kPV table](#where-each-register-lives-18kpv)) |

**What the count means:**
- It counts **ePWM1 cycle-by-cycle trip events**. ePWM1's trip setup (`FUN_000992ad`) enables the
  CBC trip inputs TZ1–TZ3 and sets the trip action to force both outputs low. A cycle-by-cycle trip
  is the usual pulse-by-pulse hardware current limit, which fits the label `OCP`. Which comparator
  or board signal drives TZ1–TZ3 is **not traced**, so "over-current" rests on the label and the
  trip type.
- It goes up by at most 1 per pass of the control routine that checks the flag. So it counts passes
  that found a trip latched, not separate fault episodes: one long over-current burst can add many.
- **No code clears it or writes any other value.** It is a free-running u16, wrapping 65535 → 0. It
  presumably starts at 0 when the DSP boots (C start-up zeroing, not checked), so it is a count since
  the last DSP reset, not a lifetime total.
- The same check also feeds a second, separate counter (`0x1034e`) that sets a flag bit (`0x80` of
  `0x10349`) after 10,000 trips and starts again. Nothing shows that one on the dongle.
- **Para075 matches Para375**: same increment on the same flag and the same tag-5 layout. The two
  images differ byte-wise, but these routines decompile alike.

**Where packing *does* exist, so it isn't confused with IR 67:** the DSP's own event-log records
(`FUN_00093861` and its neighbours, written through `FUN_0009b9af`) pack a counter into a high byte
over a state byte (`0x10428`): the grid on/off count `0x1043b` in one record type, another counter
(`0x10418`) in another. Neither the ARM nor the dongle reads those records as IR 14 or IR 67. The
dongle registers carry the counters whole.

### Trace evidence (6000XP)

> Image `ccaa-xx12xx_comm_250806` (monolithic, vectors at `0x08000000`; flat md5 `b7935ab74339cdff8e984a276c377974`), from the private `lxp-factory/6000xp/`. The getter rows are confirmed in the emulator (`tools/reg_ram_trace.py`). The rest is a static read, except where marked dynamic.

**IR getter.** `sub_08035088(reg)` is the same if-chain as the 12000XP's `sub_0801deec`. Its case targets were found by walking the `subs r0,#n; beq` chain:

| reg | case target | source | served |
|---|---|---|---|
| IR 64 | `0x0803591c` | s16 A `+0x1c` = `0x20006e28` | ÷ 10 (signed) |
| IR 65 | `0x0803592c` | s16 B `+0x1e` = `0x20006a96` | ÷ 10 |
| IR 66 | `0x0803593c` | s16 B `+0x1c` = `0x20006a94` | ÷ 10 |
| IR 67 | `0x0803594c` | s16 A `+0x1e` = `0x20006e2a` | ÷ 10 |

- **IR 65/66** come from **B**, the USART2 frame `0x20006a78`: parser `sub_0801fec4` reads the USART2 RX buffer `0x20004af0` and does `strh +0x1c/+0x1e`. That is the 12000XP's layout too: bank `+0x1e` → IR 65, `+0x1c` → IR 66, both ÷10.
  ⚠️ **But not on the wire** ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md) §2, `tools/tag49_map.py`, dynamic on both images): the 6000XP stores tag 0's frame word `+0x20` into `+0x1c` (IR 66) and `+0x22` into `+0x1e` (IR 65). The 12000XP's parser does the reverse (`+0x20` → IR 65, `+0x22` → IR 66). The DSPs swap them as well ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md) §5, Ghidra): on both models IR 65 ends up as the thermistor channel that owns over-temperature bits 0/2/4 and IR 66 the one with bits 1/3/5, so the two swaps cancel. That is the same sensor *role*; which physical sensor it is on each board is not proven (the thresholds differ: 75/81 °C vs 95/105 °C on the 12000XP, 87/95 °C for both channels on the 6000XP).
- **IR 64 and IR 67 are live here**, unlike the 12000XP, where both are constant 0. They come from **A**, a second frame `0x20006e0c` that `sub_080272f8` parses from the USART1 RX buffer `0x20004e58`. On the 12000XP, USART1 is not brought up ([ARM-USART1](../ARM-USART1-open.md)), so this is a 6000XP-only link.
  - The [plausibility check](#over-temperature-warning-and-fault-who-raises-them) handles A's pair just like B's, so both words are temperatures.
  - Which sensor each one is, and so whether IR 67 really is a battery temperature here, is **not traced**.
  - The USART1 peer is unidentified. A hint: the USART1 receive task `sub_08027902` also sets and clears the ARM-local E017 (shown as `ComLossMppt` on the 12000XP HMI). That suggests the MPPT controller, but this is an inference, not proven.
- **Confidence:** the register-to-RAM mapping is high (getter read, same pattern as the 12000XP's proven getter). No screen label can be tied to these registers, because the 6000XP's HMI strings are not in the com image ([`docs/12`](../../12-6000xp.md#the-hmi-strings-are-not-in-the-com-mcu-firmware)).

### Names and terminology

- **Three names per sensor (12000XP):** Modbus PDF `Tradiator1` = HMI `T1` = manual "I/O board temperature"; Modbus PDF
  `Tradiator2` = HMI `T2` = manual "motherboard temperature". The link is the shared RAM word, not the wording: the manual never
  says "radiator".
- **Not IR 108:** the Modbus PDF's IR 108 is *also* named `T1` ("12K BT temperature") but is a dormant constant on the 12000XP
  ([`IR108_112`](IR108_112-aux-temps-dormant.md)). Key HMI `T1`/`T2` to IR 65/66.

### Conflicts

- **Over-temperature limits on the 12000XP:** the manual gives T1 87/95 °C and T2 90/105 °C (warning/fault). The DSP trips its
  two channels at 75/81 °C (bits 0/2/4, IR 65) and 95/105 °C (bits 1/3/5, IR 66)
  ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#ir-6566-the-arm-swap-restores-the-same-sensor-role) §5).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 65 / 66 (Tradiator1/2):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`t_rad1`/`t_rad2`, **served /10**), asserted by `test_safety_cpu_telemetry_reaches_modbus`.
- **IR 64 (Tinner) / IR 67 (Tbat):** _No automated test exercises these registers yet_ — they read constant 0 on ceaa-07xx (getter `reads=[]`); a dormant-parity test like IR 108-112's would pin that.

## History

- 2026-12: IR 67 was split into one row per meaning: `Tbat`, and the 18kPV's `OcpCount`. No rating changed.
- 2026-12: 18kPV IR 64-66 raised from medium to high name, very high unit. The older manual revisions' figure settled the unit,
  and the LCD Menu Map the names.
- 2026-12: 6000XP IR 65 and 66 raised from medium to very high by ARM-parity rule A, kind 4 (owner decision).
- 12000XP IR 64 and 67 were noted as "not yet traced" and "likely BMS over CAN1". They are constant 0: there is no source to
  trace.
