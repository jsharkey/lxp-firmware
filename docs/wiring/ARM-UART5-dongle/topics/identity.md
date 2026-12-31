# Model, serial number and firmware versions

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP HR 0; 18kPV HR 0-7; 6000XP HR 0-1; XR 60 HR 0-1, 9-10; GridBOSS HR 9.

**Also on this subject:**

- [arc-fault](arc-fault.md): IR 147 Firmware build numbers
- [diagnostics](diagnostics.md): IR 115 Serial number

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 0 | Model (low word) | Model code, low word | Low half of the 32-bit model code. Screens show the code in hex. The bit fields are listed separately. **12000XP:** Writes are checked field by field. A change of battery type or power rating rewrites other settings, so write it first. **18kPV:** Writes are checked field by field. **6000XP:** Writes are checked field by field. A change of battery type or power rating rewrites other settings, so write it first. **GridBOSS:** Refused with bits 8-9 = 3. An accepted write asks for a restart, so don't write it from a config. | HMI trace |
| HR 0 b0-4 | GridDefaultSel | Grid-protection default | The grid rule, which picks the grid-protection defaults that the unit loads. The name is ours; the Monitor Center calls it Rule. **12000XP:** 0 = EU, 50 Hz; 1 = US off-grid, 60 Hz; 2 = US, 60 Hz; 5 = EU off-grid, 50 Hz; 8 = CEI 0-21 (Italy). 8 loads set A, anything else set B. Listed are the Monitor Center's names that this firmware bears out. App 0x05-0x06 accept 0-5, 0x03-0x04 0-3. **18kPV:** Only 0-4 when HR 1 bit 3 is set: UL 1741, HECO, Rule 21, LUMA and KIUC. With it clear the codes mean other standards. A write to HR 203 sets it. **6000XP:** 1 and 2 also set 240 V, 60 Hz; 3 and 4 set 120 V, 60 Hz (HR 90, 91); 8 loads the second set of grid limits. **GridBOSS:** Only 0-4 when HR 1 bit 3 is set. | firmware trace |
| HR 0 b5-7 | PowerRatingCode | Power-rating code | Which rated power the unit uses. The codes depend on the model. The name is ours; the Monitor Center calls it Power Rating. **12000XP:** 1 = 7.5 kW; 3 = 10 kW; 4 = 12.6 kW; 5 = 14 kW; 6 = 12 kW; 7 = 15 kW. 2 acts as 12 kW here, though the Monitor Center says 13 kW. From App 0x07 a new code also sets HR 101, 102, 176 and 177. App 0x05-0x06 accept 4-7, 0x03-0x04 only 6. **18kPV:** 0 = 5 kW; 1 = 7.6 kW; 2 = 8 kW; 3 = 11.4 kW; 4 = 10 kW; 5 = 9.6 kW; 6 = 12 kW; 7 = 7 kW. From App 0x1E this needs a service code that only the vendor has: without it, the write is acknowledged and changes nothing. **6000XP:** Codes 1-5 allow 110 A of charge and discharge current, 6 allows 125 A and 7 allows 140 A. **XR 60:** The low three bits of a four-bit code; the top one is HR 1 bit 8. The power limits set by code 12 are those of an 18 kW unit, and EG4's Monitor Center scripts take code 12 as this model's. | firmware trace |
| HR 0 b8-9 | BatteryType | Battery type | The kind of battery. 0 = No battery; 1 = Lead-acid; 2 = Lithium. **12000XP:** A change reloads the battery defaults. 3 is refused. **18kPV:** A change loads no defaults. 3 is refused. **6000XP:** A change reloads HR 99, 120, 147 and 204. 3 is refused. **XR 60:** The firmware uses the BMS data only at 2 or more. | HMI trace |
| HR 0 b10-14 | LithiumType | Lithium battery brand | The brand of the lithium battery, which picks the protocol to talk to it. The names of the codes differ between sources. **12000XP:** When HR 0 bits 8-9 = 2. 0 = Standard; 1 = HinaESS; 2 = Pylon; 3 = Enopte; 4 = MSUN; 5 = GSL1; 6 = Lux; 7 = Aobo; 8 = Dyness; 9 = Stealth; 10 = TeLongMei; 11 = Merit; 12 = BYD; 13 = SHINWA; 14 = WeCo; 15 = Murata; 16 = BITek; 17 = OKSolar; 18 = GW; 19 = Beta; 20 = Revov; 21 = BeebeeJ; 22 = Naxin; 23 = Soltaro. These are the screen's names. The manual says 1 for EG4 batteries. **18kPV:** When HR 0 bits 8-9 = 2. The manual says 1 for EG4 batteries. **6000XP:** When HR 0 bits 8-9 = 2. Which brand each number means is uncertain: the manual gives both 0 and 1 for EG4. **XR 60:** When HR 0 bits 8-9 = 2. A real unit reads 3. Types 30 and 31 are lithium without battery communication. **GridBOSS:** When HR 0 bits 8-9 = 2. | HMI trace |
| HR 0 b10-14 | LeadAcidCapacity | Lead-acid capacity | The capacity of the lead-acid battery. Custom takes it from HR 147. 0 = 50 Ah; 1 = 100 Ah; 2 = 150 Ah; 3 = 200 Ah; 4 = 250 Ah; 5 = 300 Ah; 6 = 350 Ah; 7 = 400 Ah; 8 = 450 Ah; 9 = 500 Ah; 10 = 550 Ah; 11 = 600 Ah; 12 = 650 Ah; 13 = 700 Ah; 14 = 750 Ah; 15 = 800 Ah; 16 = 850 Ah; 17 = 900 Ah; 18 = 950 Ah; 19 = 1000 Ah; 20 = 1050 Ah; 21 = 1100 Ah; 22 = 1150 Ah; 23 = 1200 Ah; 24 = 1250 Ah; 25 = 1300 Ah; 26 = 1350 Ah; 27 = 1400 Ah; 28 = 1450 Ah; 29 = 1500 Ah; 30 = 1550 Ah; 31 = Custom. **12000XP:** When HR 0 bits 8-9 = 1. **18kPV:** When HR 0 bits 8-9 = 1. Index n is 50 x (n + 1) Ah. The inverter sets it itself from HR 204, rounded to 50 Ah; 31 means 1600 Ah or more. HR 204 is the value used. **6000XP:** When HR 0 bits 8-9 = 1. **XR 60:** When HR 0 bits 8-9 = 1. Index n is 50 x (n + 1) Ah. The inverter sets it itself from HR 204, rounded to 50 Ah; 31 means 1600 Ah or more. HR 204 is the value used. **GridBOSS:** When HR 0 bits 8-9 = 1. | HMI trace |
| HR 0 b15 | ModelLow_b15 | Model code, bit 15 | A bit of unknown meaning. The name is ours. **12000XP:** Set by the defaults. Nothing tests it. **GridBOSS:** After a grid voltage fault, 1 lets the grid come back only 10 V inside the first limits (HR 29, 30). | firmware trace |
| HR 1 | Model (high word) | Model code, high word | High half of the 32-bit model code. Screens show the code in hex. The bit fields are listed separately. **12000XP:** The default is 3 on App 0x03-0x04. | HMI trace |
| HR 1 b0 | AFCIPollEn | Meter or CT | Whether the unit measures the grid with a meter or with CTs, or on some models whether it polls the arc-fault board. The name is ours. **12000XP:** Gates the poll of the arc-fault board on UART4. A hidden screen label calls it Measurement: 0 Meter, 1 CT. **18kPV:** 0 = Meter; 1 = CT. **6000XP:** 0 = a grid meter is read on this port, 1 = the arc-fault board (while HR 179 bit 12 is on). **GridBOSS:** Nothing is polled here. In a test mode, a write with function 0x10 clears energy counters. | firmware trace |
| HR 1 b1-2 | MeterBrand | Meter brand | The brand of the grid meter. **12000XP:** Which grid meter is wired to the meter port. It picks the line speed: 0 and 3 are 2400 baud, 1 and 2 are 9600. Used only while HR 1 bit 0 is 0. **18kPV:** 0 = Eastron; 1 = WattNode; 3 = Chint. 2 is reserved. Only the Monitor Center names 3. **6000XP:** Which grid meter is wired to the meter port. It picks the line speed: 0 and 3 are 2400 baud, 1 and 2 are 9600. Used only while HR 1 bit 0 is 0. **XR 60:** What it means here isn't traced. | firmware trace |
| HR 1 b3 | ModelHigh_b3 | Model code, bit 19 | What it does differs by model. The name is ours. **12000XP:** Nothing reads it. **18kPV:** The US version, by the Monitor Center. Limits the values that HR 0 bits 0-4, HR 203 and HR 205 take. **6000XP:** Selects split-phase UPS readings (IR 127-130) instead of single ones (IR 20 and 24). **XR 60:** The US version: EG4's demo unit has it set. **GridBOSS:** Limits the values that HR 0 bits 0-4 take. | firmware trace |
| HR 1 b15 | ModelHigh_b15 | Model code, bit 31 | A bit of unknown meaning. The name is ours. **12000XP:** Test mode: forces the AC charge and generator charge requests. Cleared at every start. **6000XP:** Test mode: forces the AC charge and generator charge requests. Cleared at every start. **GridBOSS:** Cleared at every start. | firmware trace |
| HR 2-6 | SN[0..9] | Serial number | The unit's serial number: ten ASCII characters, two per register, the first in the low byte. Treat it as private, and as plain text: nothing uses the meaning of the characters. **12000XP:** Takes only one 0x10 write of all five registers, with the characters 0-9, A-Z and a-z. | HMI trace |
| HR 7/8 | FWCode[0..3] | Firmware family | Four ASCII characters, two per register, the first in the low byte. It is the part of the firmware version before the dash. The name is ours. **12000XP:** ceaa. **18kPV:** FAAB. **6000XP:** ccaa. **GridBOSS:** IAAB. | HMI trace |
| HR 9 b0-7 | Slave Ver | Safety CPU firmware version | Firmware version of the redundant (safety) CPU. **18kPV:** 0 in emulation. | HMI trace |
| HR 9 b8-15 | Com Ver | ARM firmware version | Firmware version of the communication CPU (ARM), a constant of each build. It decides the unit of HR 176. | HMI trace |
| HR 10 b0-7 | Cntl Ver | DSP firmware version | Firmware version of the control CPU (DSP). Screens show it as two hex digits at the end of the version. **12000XP:** Relayed from the DSP by the safety CPU. | HMI trace |
| HR 10 b8-15 | FWVer | Firmware version code | A constant 1 of unknown meaning. No screen shows it. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

<!-- End of the generated part. -->

## Behavior

### HR 0-1 — model code (battery type, power rating, AFCI poll) — not in the Modbus PDF

- **Both words are packed bit fields**, together the 32-bit model code, HR 1 high and HR 0 low. Every model shows the pair in hex.
- **The Modbus PDF has no row for either.** Its holding table starts at HR 2 (SN), so the field names here are ours, except the
  battery fields and the meter fields, which screens name.
- **Bits 10-14 of HR 0 mean one of two things:** a lithium brand when bits 8-9 = 2, a lead-acid capacity index when
  bits 8-9 = 1. The 18kPV uses them only as the brand; its lead-acid capacity is HR 204.
- **HR 1 bits 0-2 differ per model:** `Meter or CT` and `Meter brand` on the 18kPV, the AFCI poll and a UART4 task test on the
  12000XP.
- **Writing HR 0 rewrites other settings** on the 12000XP and 6000XP. Changing the battery type reloads battery defaults there,
  but no other register on the 18kPV. So write HR 0 and HR 1 [first](../write-order.md).
- **Battery type 3 is refused on every model.** HR 1 accepts any word.
- ⚠️ **18kPV, XR 60, GridBOSS: never write HR 0 alone with function `0x10`.** It puts the frame's CRC into HR 1
  ([docs/31 Q58](../../../31-factory-quirks.md)). Function `0x06` is fine.
- ⚠️ **6000XP App `0x0A`-`0x0D`: any HR 0 write resets the battery limits**, even with an unchanged value
  ([docs/31 Q61](../../../31-factory-quirks.md)).

### HR 2-6 — SN (device serial number)

- **Encoding, all models:** ten ASCII characters, two per register, SN[0] in the **low** byte of HR 2. `AB12345678` →
  SN[0] = `0x41` (`A`) … SN[9] = `0x38` (`8`).
- **Treat it as an opaque string.** The Modbus PDF gives each character a meaning (year, week, factory, product code,
  batch), but nothing in the firmware or the HMI uses it.
- **Writes differ:** the 12000XP takes only one `0x10` write of all 5 registers, with a charset check. The 18kPV takes any
  word. The 6000XP refuses single writes too, but takes one `0x10` write of all 5 registers, on every version (emulated).

### HR 7-8 — firmware family code

- **Encoding, all models:** four ASCII characters, two per register, the first in the **low** byte of HR 7, like the
  [serial number](#hr-2-6--sn-device-serial-number). `ceaa` → HR 7 = `0x6563`, HR 8 = `0x6161`.
- **The field name is ours.** The Modbus PDF leaves both registers blank (p.13).
- **Read-only.** The 6000XP refuses writes (exception 4); the 18kPV acknowledges them and stores nothing.
- **The first letter is derived at boot from the rating code**, not fixed in the image. On the FAAB family the settings
  sanitizer picks `E` or `F` from `HR 0` [`PowerRatingCode`](#fields) and writes it here, so one `FAAB` image reports `EAAB`
  on an 8 kW (12kPV) unit and `FAAB` on a 12 kW (18kPV) one. `EAAB`/`FAAB` (and `eAAB`/`fAAB`) are therefore **one family**;
  identify a unit by family + build + rating code, not by the letter. See [67-firmware-family-rating-codes.md](../../../67-firmware-family-rating-codes.md).
- **Whole version string:** this code, `-`, then bytes of [HR 9-10](#hr-9-10--firmware-versions-per-processor):

  | model | after the dash | example |
  |---|---|---|
  | 12000XP | HR 9 high, HR 10 low | `ceaa-0202` (real unit, dongle capture) |
  | 18kPV | HR 9 high, HR 10 low | `FAAB-1B1C` (the maintainer's unit) |
  | 6000XP | never drawn as one string: pages `SOFA` (this code), `SOFB` (HR 9 low, HR 9 high), `SOFC` (HR 10 low) | `SOFAccaa` / `SOFB0012` / `SOFC00` (emulated boot) |

  Each byte is two hex digits. On the 12000XP and 18kPV the panel prints its own build constant for the HR 9 high part, with
  the same value as the register.

### HR 9-10 — firmware versions (per processor)

- **Read-only status, one version byte per processor.** The 12000XP and 6000XP refuse writes (exception 4); the 18kPV
  acknowledges them and stores nothing.
- **HR 10 low (the DSP version) should be shown as two hex digits**, as every panel does (`0x34` → `34`).
- **HR 9 high is a constant of each image:** `0x07` on `ceaa-07xx`, `0x1B` on `FAAB-1Bxx`, `0x12` on `ccaa-xx12xx`.
- **HR 9 high decides how to read HR 176:** its unit changed from W to 0.1 kW at `0x07` (12000XP) and `0x12` (6000XP)
  ([table](grid-power.md#hr-176-and-177-by-firmware-version)). Older images serve `0x03`-`0x06` (12000XP) and `0x0D`, `0x10` (6000XP) here.
- **HR 9 low is always 0 on the 12000XP.** The 18kPV and 6000XP serve it from RAM.
- **HR 10 high reads 1 on every model**, and its meaning isn't traced.

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 0 | Model (low word) | hex | 1 | 0 | yes | high | (0x9ac0) |
| HR 0 b0-4 | GridDefaultSel | enum | — | — | no | medium | Modbus 0-16 (0) |
| HR 0 b5-7 | PowerRatingCode | enum | — | — | no | high | Modbus 1-7 (6) |
| HR 0 b8-9 | BatteryType | enum | — | — | yes | high | HMI 0-2; Modbus 0-2; Monitor Center 0-2 (2) |
| HR 0 b10-14 | LithiumType | enum | — | — | yes | high | HMI 0-23; Modbus 0-31; Monitor Center 0-11, 14-22, 30-31 (6) |
| HR 0 b10-14 | LeadAcidCapacity | enum | — | — | yes | high | Modbus 0-31; Monitor Center 0-31 (6) |
| HR 0 b15 | ModelLow_b15 | — | — | — | no | low | Modbus 0-1 (1) |
| HR 1 | Model (high word) | hex | 1 | 0 | yes | high | Modbus 0-65535 (0xb) |
| HR 1 b0 | AFCIPollEn | enum | — | — | no | medium | Modbus 0-1 (1) |
| HR 1 b1-2 | MeterBrand | — | — | — | no | low | Modbus 0-3 (1) |
| HR 1 b3 | ModelHigh_b3 | — | — | — | no | low | Modbus 0-1 (1) |
| HR 1 b15 | ModelHigh_b15 | — | — | — | no | low | Modbus 0-1 (0) |
| HR 2-6 | SN[0..9] | ASCII | — | — | yes | very high | — |
| HR 7/8 | FWCode[0..3] | ASCII | — | — | yes | high | read-only |
| HR 9 b0-7 | Slave Ver | — | — | — | no | n/a (not served) | — |
| HR 9 b8-15 | Com Ver | hex | 1 | 0 | no | medium | read-only (0x7) |
| HR 10 b0-7 | Cntl Ver | — | 1 | 0 | yes | high | read-only (0) |
| HR 10 b8-15 | FWVer | — | 1 | 0 | no | low | read-only (1) |

<!-- End of the generated part. -->

### HR 0-1 — model code (battery type, power rating, AFCI poll) — not in the Modbus PDF

> Firmware: `ceaa-07xx`.

#### Where each register lives

Both are in the settings record. The HMI shows the pair whole: Settings › Basic `Model:` prints **HR 1 and HR 0 as hex,
`HHHH-LLLL`** (bare boot `000B-9AC0`).

| reg | served from | settings offset |
|---|---|---|
| HR 0 | halfword `0x2000c867` raw | `+0xb` from `0x2000c85c` |
| HR 1 | halfword `0x2000c869` raw | `+0xd` |

#### Bit fields

The defaults routine `sub_08012a9c` writes every field one at a time, which gives the layout. The bare-boot value is HR 0
`0x9ac0`, HR 1 `0x000b`. A real 12000XP read HR 0 `0x1ac1`, HR 1 `0x0001` (real-unit init capture, see
[provenance.md](../provenance.md#real-unit-dongle-captures)). They differ in HR 0 bits 0-4 and bit 15, and in HR 1 bits 1-3. Bits
0-4 = 1 still selects grid default set B.

**What each selector value (HR 0 bits 0-4) sets**, read back after an emulated HR 0 write on both images. The names are ours; the names
in the last column are the Monitor Center's:

| selector | HR 90 / HR 91 | also | Monitor Center |
|---|---|---|---|
| 1 | 240 V / 60 Hz | locks out hybrid mode ([HR 110](function-switches.md#is-hybrid-mode-dead-12000xp-and-6000xp)); 12000XP clears HR 110 bit 0 | US, off-grid, 60 Hz |
| 2 | 240 V / 60 Hz | hybrid mode allowed | US, general, 60 Hz |
| 3, 4 | 127 V / 60 Hz | | 3 Brazil 220 V, 4 Brazil 120 V, both 60 Hz |
| 5 | 220 V / 50 Hz | 12000XP locks out hybrid mode, as on 1 | EU, off-grid, 50 Hz |
| 8 | 220 V / 50 Hz | grid default set A (tighter frequency limits) | CEI 0-21 (Italy) |
| 6, 7, 9, 10 | 220 V / 50 Hz | | 6 Japan 200 V 50 Hz, 7 EU 120 V 50 Hz, 9 Brazil 127 V 60 Hz, 10 EU 127 V 50 Hz |
| 11-16 | 220 V / 50 Hz | | 16 NRS 097 (South Africa); no name for the rest |
| 0 | 220 V / 50 Hz | the image's own default | EU, general, 50 Hz |

So 1 and 2 are the same supply, with and without hybrid mode. The Monitor Center's names for 1 and 5, both
off-grid, fit the hybrid-mode lock that we traced on the same two. **Its names for 3, 6, 7, 9 and 10
don't fit** what those codes set here. They may belong to newer firmware, or act somewhere we haven't looked, such as the DSP. 6, 7 and 9-16 were
run on the 12000XP image only. The one
12000XP and two 6000XPs we have readings from are on 1.

**HR 0:**

| bits | field (ours) | default | real unit | what uses it |
|---|---|---|---|---|
| 0-4 | grid-default selector | 0 | 1 | `sub_08012f06` loads grid-protection default set A when it is 8 and set B otherwise ([grid-protection](grid-protection.md)). Also read by the write handler, two Application-page helpers (`sub_0800cad0`, `sub_0800cd9c`), `fn_FreedWON`, `sub_0802c5be`, `sub_08033c10` and `sub_08035474`. Meaning of values other than 8 not traced |
| 5-7 | power-rating code | 6 | 6 | `sub_08012944` sets two rating words in the state bank (`0x2000d0e4+8` / `+0xa`, W): 1 → 7500/7500, 3 → 10000/10000, 4 → 12000/12600, 5 → 12000/14000, 6 → 12000/12000, 7 → 12000/15000, 2 → 12000/12000 (the default branch). Per-model current limits follow from the second word, and a Modbus change of the code copies two of them into HR 101/102 |
| 8-9 | Battery Type | 2 | 2 | 0 `Run with No Battery`, 1 `Lead-Acid battery`, 2 `Lithium battery` (Settings › Common p1). Drives the battery defaults loader `sub_08012bae` and the lead-acid gating described in [battery-setup](battery-setup.md#how-the-battery-type-is-selected) |
| 10-14 | Lithium Type / Lead-acid Capacity | 6 | 6 | Means one thing per battery type. **Lead-acid:** Common p1 `Lead-acid Capacity`, an index: 0-30 → 50 × (n + 1) Ah, 31 `Custom` (then `Customized Capacity` sets HR 147). The defaults loader copies the Ah value into HR 147 ([battery-setup](battery-setup.md#how-the-battery-type-is-selected)). **Lithium:** Common p1 `Lithium Type: n. Name` (e.g. 0 `Standard`, 1 `HinaESS`, 6 `Lux`, 22 `Naxin`). It selects the CAN battery protocol preset ([docs/34](../../../34-multi-battery-can.md) §2c); IR 80 echoes it ([diagnostics](diagnostics.md)) |
| 15 | — | 1 | 0 | set by the defaults, read by nothing |

**HR 1:**

| bits | field (ours) | default | real unit | what uses it |
|---|---|---|---|---|
| 0 | UART4 AFCI poll (`Measurement`) | 1 | 1 | When set and PV Arc is on, UART4 polls the AFCI board ([arc-fault](arc-fault.md#where-the-data-comes-from)). The factory's hidden Settings › Debug tab labels it `Measurement`: 0 `Meter`, 1 `CT` |
| 1-2 | — | 1 | 0 | read only by the UART4 task `sub_0803dd04`, which compares it with 1 and 2; meaning not traced |
| 3 | — | 1 | 0 | no reader on the 12000XP (the 18kPV gates its grid-type writes on this bit, see [grid](grid.md)) |
| 4-14 | — | 0 | 0 | cleared by the defaults; no field reader found (`sub_08026830` reads the high bytes of HR 0 and HR 1 together) |
| 15 | — | 0 | 0 | cleared on every config load by the sanitizer `sub_08013808`. When set, `sub_08018474`, `sub_0801ae14`, `sub_0801b336`, `sub_08034e14`, `sub_08035050` and `sub_08035fe2` take a different branch, and the HR 1 write handler skips its save request. Looks like a test-mode flag; not named |

#### Writes and side-effects

- **HR 0** (writer `sub_0801f596` case 0): the validator `sub_080136d0` accepts only
  bits 0-4 ≤ 16, bits 5-7 = 1-7 and bits 8-9 ≤ 2. Anything else gets exception 3, and so
  does any write while IR 0 state is Programming (`0x2000d0e4+0xa0 = 2`). Bits 10-15 are
  not checked. A change of bits 0-4 or 5-7 reloads the grid-protection defaults
  (`sub_08012f06`) and the rating words (`sub_08012944`). A change of bits 5-7 also copies
  the derived current limits into HR 101/102 (`sub_08012b98`). A change of bits 8-9 or
  10-14 runs the battery defaults loader. The config is then saved.
- **HR 1** (case 1): any value is stored, except during Programming (exception 3).
  A change sets the config-save request, bit 3 of `0x2000d890` (also visible as IR 125
  bit 3).

Black-box, a fresh boot per value:

| write | verdict | effect seen |
|---|---|---|
| HR 0 = `0x9ad0` / `0x9ad1` | accept / reject:3 | bits 0-4 = 16 / 17 |
| HR 0 = `0x9a00` / `0x9ae0` | reject:3 / accept | bits 5-7 = 0 / 7 |
| HR 0 = `0x9bc0` / `0x98c0` | reject:3 / accept | bits 8-9 = 3 / 0 |
| HR 0 = `0xfac0`, `0x1ac1` | accept | bits 10-15 unchecked; the real unit's value |
| HR 0 bits 5-7 = 1 / 3 / 4 / 5 / 6 / 7 | accept | HR 101 and HR 102 read 180 / 230 / 250 / 270 / 250 / 250 (bare boot 250). Any code change also set HR 177 0 → 15000 |
| HR 0 bits 0-4 = 8 | accept | HR 27 4700 → 4990, HR 28 5050 → 5010 (set A) |
| HR 0 bits 0-4 = 1 | accept | no change (set B) |
| HR 1 = 0, 1, `0x7fff`, `0xffff` | accept | read back unchanged |

#### Why these ratings

The Modbus PDF has no HR 0 or HR 1 row, so nothing here can reach very high.

| field | basis |
|---|---|
| HR 0, HR 1 | **high:** HMI Basic › `Model:`, seeded (HR 0 is the last 4 hex digits, HR 1 the first 4) + 12000XP manual p.59 Fig 14.29, `Model:` "displays the inverter model number" |
| HR 0 b0-4 | **medium:** firmware trace + black-box: 8 → default set A, else set B; write range 0-16. No HMI field, manual silent. The Monitor Center names the values and 0, 1, 2, 5 and 8 fit, but 3, 6, 7, 9 and 10 don't, so it doesn't raise the field |
| HR 0 b5-7 | **high** (Monitor Center site script, `Power Rating` list for this model; firmware trace + black-box: code 1-7 sets the rating words and current limits). Six of the seven codes agree to the watt. Code 2 is 13 kW there and 12 kW in this image. No HMI field, manual silent |
| HR 0 b8-9 | **high:** HMI Common p1 `Battery Type:`, seeded + 12000XP manual p.37 and p.53 (Fig 14.17), both listing the same three choices. p.66 says changing it resets the other settings |
| HR 0 b10-14 `LithiumType` | **name high:** HMI Common p1 `Lithium Type:`, shown only for a lithium battery + 12000XP manual p.37, p.53 (Fig 14.17), p.66. **Values high:** the HMI's 24-name table (0 `Standard`, 1 `HinaESS`, 6 `Lux`, 22 `Naxin` rendered; [docs/34](../../../34-multi-battery-can.md)) + the Lux SNA-US 12K manual p.32 battery-brand table, the same 24 names in the same order read down its columns. Lux prints no codes; they come from the HMI. The 12000XP manual's "select 1 for an EG4 battery" doesn't match the HMI's 1, and the Lux manual, which agrees with the trace, wins ([Conflicts](#conflicts)) |
| HR 0 b10-14 `LeadAcidCapacity` | **high:** HMI Common p1 `Lead-acid Capacity:`, shown only for a lead-acid battery, seeded 3 → `200Ah`, 30 → `1550Ah`, 31 → `Custom` + 12000XP manual p.66 "Lead-acid Capacity: Select the total battery capacity". SET and the defaults loader turn n into HR 147 = 50 × (n + 1) Ah. The manual gives no list |
| HR 0 b15 | **low:** set by the defaults, no reader; 0 on a real unit. It doesn't meet the [never-used rule](#checked-against-the-never-used-rule) |
| HR 1 b0 | **medium:** firmware trace: gates the UART4 AFCI poll. The hidden Debug tab renders 0 `Meter` / 1 `CT`, unreachable on a unit. Manual silent |
| HR 1 b1-2 | **low:** firmware trace: read only by the UART4 task; meaning open |
| HR 1 b3 | **low:** default 1, no reader on the 12000XP; 0 on a real unit. It doesn't meet the [never-used rule](#checked-against-the-never-used-rule) |
| HR 1 b15 | **low:** firmware trace: cleared at every boot, switches several branches; meaning open |

### HR 2-6 — SN (device serial number)

- **Served from:** bytes `0x2000c85d`-`0x2000c866`, right after ComAddr (`0x2000c85c`).
- **Shown as:** `SN:` Settings › Basic, as a string.

#### Writes and side-effects (HR 2-6)

- **Only one `0x10` write of all 5 registers is accepted.** Anything else gets exception 3, including any `0x06` (seen
  black-box on HR 2 and HR 6). The SN and the time (HR 12-14) are the only blocks the factory accepts a `0x10` into; the
  time also takes `0x06`.
- **Charset:** `0-9`, `A-Z` and `a-z`. The Modbus PDF lists upper-case only.
- **Persisted to config flash** ([`docs/21`](../../../21-arm-config-flash.md), [`docs/23`](../../../23-arm-config-writer.md)): the
  **slot-0** record, payload offsets `0x01..0x0a`, right after the single ComAddr byte at `0x00`. That was pinned by a flash
  diff against the factory (T24d), and it is why ComAddr is stored 1 byte wide, not 2.
- **The SN rides in every dongle frame** ([index](../registers.md)), so changing it changes the SN echoed in responses.

#### Our firmware

- **Persistence:** ours journals and seeds the SN in the same place, byte-compatible with the factory
  (`include/inv/settings_map.h`).
- **Parity gap (T24e):** ours accepts a `0x06` to HR 2-6 and persists the 2-byte fragment. The write-single path needs to
  reject the SN block (`docs/39`).
- **Request-SN matching (OSS decision, T12):** ours runs with `check_sn` **off**. It echoes the SN of an incoming request
  but doesn't compare it with the stored SN, so a request sent to the right Modbus address is always served. Whether the
  *factory* rejects a mismatched SN is **not observable in this harness**: that check, if any, is in the factory's dongle
  UART5 slave task, which the sim doesn't schedule. It needs a separate factory-dongle harness (the T02 USART2 work, which
  is done, doesn't cover it). Until that is captured we don't drop such frames silently, because that could strand a
  correctly addressed dongle. See [`docs/31`](../../../31-factory-quirks.md) "OSS behaviour decisions".

#### Why these ratings (HR 2-6)

| field | basis |
|---|---|
| HR 2-6 | **very high** (name, encoding and byte order): HMI `SN:`, render-proven + 12000XP manual p.59 (Fig 14.29) + Modbus PDF p.13 |
| character set | **medium:** firmware + Modbus PDF, but the firmware is wider (it adds `a-z`), and the manual is silent |
| write rule | **medium:** firmware + black-box. The Modbus PDF lists 0x03/0x06/0x10 for the whole table (p.13); the manual is silent |

### HR 7-8 — firmware family code

- **Served from:** the flash constant at `0x0803f7f8`.
- **Shown as:** `FW:` Settings › Basic, the four characters before the dash.

#### Why these ratings (HR 7-8)

| field | basis |
|---|---|
| HR 7-8 | **high:** HMI `FW:`, drawn from the same flash constant the register serves + 12000XP manual p.59 (Fig 14.29) `FW:`, which names only the whole string. The Modbus PDF is silent |

### HR 9-10 — firmware versions (per processor)

#### Where each register lives (HR 9-10)

| reg | processor | served from | shown as |
|---|---|---|---|
| HR 9 low | safety CPU (redundant) | constant `0x00`, not populated on the 12000XP | nothing |
| HR 9 high | **this STM32 ARM** (communication) | constant `0x07`, the `07` in `ceaa-07xx` | Settings › Basic `FW: ceaa-07xx`; the `07` there is a separate build constant |
| HR 10 low | TI C2000 **DSP** (control) | USART2 bank byte `+2` (`0x2000ce5e`; bank `0x2000ce5c`) | Settings › Basic `FW:`, last two characters, in hex |
| HR 10 high | — (ARM build code) | constant `0x01` | nothing |

- **HR 10 low is the only version read from another processor at runtime.** The USART2 parser `sub_080241a8` writes it, so
  the DSP's version reaches the dongle the same relayed way as its mode and telemetry: **over USART2 via the safety CPU**,
  not on the direct DSP link ([`ARM-USART2`](../../ARM-USART2-safety.md)).
- **HR 9 low = 0** is consistent with this build folding redundancy differently from the 18kPV.
- **Writes** get exception 4 and store nothing.
- **Related warning W008** compares model identity, not these version numbers
  ([details](#w008-compares-model-identity-not-version-numbers)).
- Getter analysis: `fn_ceaa` in [`docs/32`](../../../32-firmware-version-registers.md).

#### Why these ratings (HR 9-10)

| field | basis |
|---|---|
| HR 9 low | **n/a (not served):** the getter returns a constant `0x0700`, so the low byte is always 0. Named in the Modbus PDF only |
| HR 9 high | **medium:** HMI `FW: ceaa-07xx` + 12000XP manual p.59 (Fig 14.29) `FW:` + Modbus PDF, but the `07` digit and HR 9 high are separate build constants, not one RAM |
| HR 10 low | **high:** HMI `FW:` last 2 chars + 12000XP manual p.59 (Fig 14.29) `FW:`; the manual names only the whole string, so no Modbus PDF boost |
| HR 10 high | **low:** constant 1; Modbus PDF only, not on the HMI or in the manual |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 0 | Model (low word) | hex | 1 | 0 | yes | high | (0xc0) |
| HR 0 b0-4 | GridDefaultSel | enum | — | — | no | high | Modbus 0-20 (0) |
| HR 0 b5-7 | PowerRatingCode | enum | — | — | no | high | Modbus 0-7 (6) |
| HR 0 b8-9 | BatteryType | enum | — | — | yes | high | LCD 0-2; Modbus 0-2; Monitor Center 0-2 (0) |
| HR 0 b10-14 | LithiumType | enum | — | — | no | high | Modbus 0-31; Monitor Center 0-3, 5-6, 8, 11, 14, 18-22, 28, 30-31 (0) |
| HR 0 b10-14 | LeadAcidCapacity | enum | — | — | no | high | Modbus 0-31; Monitor Center 0-31 |
| HR 0 b15 | ModelLow_b15 | — | — | — | no | — | Modbus 0-1 (0) |
| HR 1 | Model (high word) | hex | 1 | 0 | yes | high | Modbus 0-65535 (0x0) |
| HR 1 b0 | AFCIPollEn | enum | — | — | yes | high | Modbus 0-1; Monitor Center 0-1 (0) |
| HR 1 b1-2 | MeterBrand | enum | — | — | no | high | Modbus 0-3; Monitor Center 0-3 (0) |
| HR 1 b3 | ModelHigh_b3 | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 1 b15 | ModelHigh_b15 | — | — | — | no | — | Modbus 0-1 (0) |
| HR 2-6 | SN[0..9] | ASCII | — | — | yes | very high | Modbus 0-65535 (0) |
| HR 7/8 | FWCode[0..3] | ASCII | — | — | yes | high | read-only |
| HR 9 b0-7 | Slave Ver | — | 1 | 0 | no | medium | read-only (0) |
| HR 9 b8-15 | Com Ver | hex | 1 | 0 | no | medium | read-only (0x1b) |
| HR 10 b0-7 | Cntl Ver | — | 1 | 0 | yes | high | read-only |
| HR 10 b8-15 | FWVer | — | 1 | 0 | no | low | read-only (1) |

<!-- End of the generated part. -->

### HR 0-1 — model code (battery type, power rating, AFCI poll) — not in the Modbus PDF

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 0 2 --writes --follow` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

Two rows have no rating: HR 0 bit 15 and HR 1 bit 15 are not assessed on this model.

#### Where each register lives (18kPV)

HR 0 and HR 1 are served raw from the halfwords `0x200088ec` / `0x200088ee` (cold boot: HR 0 = 192, HR 1 = 0). The settings filler
`sub_08035600` copies the pair and single fields into LCD variables:

| field | VP | shown as |
|---|---|---|
| HR 1, HR 0 whole | `5144` = HR 1, `5145` = HR 0 (same-RAM proof) | Device info (p24, p32) `Model`: one hex field, 4 bytes, no separator, so HR 1 then HR 0 as `HHHHLLLL` |
| HR 0 bits 8-9 | `510A` | Advanced (p43-p45) `Battery type` drop-down (toggle entry on p43): icons 144-146 = `0:No battery`, `1:Lead-acid`, `2:Lithium` |
| HR 0 bits 10-14 | `510B` | Advanced (p43-p45) `Lithium brand` drop-down (picker page p9): icons 165-196 = `0:Lithium_0` … `31:Lithium_31` |
| HR 1 bit 0 | `5106` | Advanced (p19, p46, p54) `Meter or CT`: icons 200-201 = `0: Meter`, `1: CT` |
| HR 1 bits 1-2 | `5109` | Advanced (p19, p46, p54) `Meter brand`: icons 400-401 = `0:Eastron`, `1:WattNode` |
| HR 1 bit 4 | `5108` | no LCD field |

- **HR 0 bits 5-7** are the rated-power code, as on the 12000XP: the top 3 bits of byte `0x200088ec`
  ([schedules](schedules.md)).
- **HR 1 bit 3** gates the grid-type writes ([grid](grid.md)).
- **There is no lead-acid capacity index in HR 0.** The Advanced page's `Lead capacity(Ah)` number entry, VP `510C`, is HR 204
  ([battery-setup](battery-setup.md)).

#### Writes (18kPV)

- **HR 1** accepts any word.
- **HR 0** (`tools/write6k.py --18kpv`, factory defaults loaded, boot word `0x00c0`): every single-bit change is accepted. Two pairs
  are refused together:
  - bits 8+9, so battery type 3 is refused and 0-2 are accepted, as on the 6000XP;
  - bits 3+4 (= 24), because bits 0-4 accept 0-20 while HR 1 bit 3 is clear, as in the defaults. With it set they accept 0-4
    ([write-order.md](../write-order.md)).
- `trace18k.py --writes` agrees: its byte scan takes the low byte up to 244 and the high byte up to 254.
- **Switching the battery type loads no other register**, unlike the 6000XP.

#### The grid rule (HR 0 bits 0-4) on the 18kPV

HR 0 bits 0-4 and [HR 203](grid.md) hold the same choice in two numberings. **A write to HR 203 sets HR 0 bits 0-4 to match**; a write to HR 0
leaves HR 203 alone. Every HR 203 value was run in emulation, from two starting values each:

| HR 1 bit 3 | HR 203 | HR 0 bits 0-4 |
|---|---|---|
| set (US) | 0, 1, 2, 5, 6 | 0, 1, 2, 3, 4 |
| clear | 3, 4 | 16, 0 |
| clear | 7-21 | 1-15 (6 less) |
| clear | 22-31 | 17-26 (5 less) |

The Monitor Center numbers its `Rule` list the same way. Matching the LCD's name for each HR 203 value with the site's name for the rule it
turns into gives the same standard for every code that both name, on both rows: for the US ones UL 1741, HECO, Rule 21, LUMA and KIUC. Two
don't settle: 17 and 18 have no name in the site's list, and 26 is Brazil there where the LCD says `Regulation6`.

#### Why these ratings (18kPV)

The Modbus PDF has no HR 0 or HR 1 row, so nothing here can reach very high.

| field | basis |
|---|---|
| HR 0, HR 1 | **high:** LCD Device info `Model`, same RAM proven by `trace18k.py` + 18kPV manual p.52: the Device Info figure shows `Model` in the same place as LCD p24, and the text calls these rows inverter information, not editable |
| HR 0 b0-4 | **high** (Monitor Center `Rule` list; black-box: [writing HR 203 sets it](#the-grid-rule-hr-0-bits-0-4-on-the-18kpv)). No LCD field of its own, manual silent |
| HR 0 b5-7 | **high** (Monitor Center site script, `Power Rating` list for this model; firmware trace: the sanitizer `sub_08017d54` derives the rated power from it, [schedules](schedules.md#rated-power-caps-on-the-18kpv)). All eight codes agree. No LCD field of its own, 18kPV manual silent |
| HR 1 b3 | **high** (Monitor Center model code, US version; black-box: set, HR 0 bits 0-4, HR 203 and HR 205 take only the US values, which are the ones the site offers a US unit) |
| HR 0 b8-9 | **high:** LCD `Battery type`, seeded + 18kPV manual p.50 (Advanced Settings): the text gives the same three choices, and the figure is LCD p43 (`Battery type`, `Lithium brand`, `Lead capacity(Ah)`) |
| HR 0 b10-14 `LithiumType` | **name high:** LCD `Lithium brand`, seeded + 18kPV manual p.50 text and figure, p.23. **Values medium:** the LCD lists only `Lithium_N`; [brand names](#18kpv-lithium-brand-names) come from a Lux manual. **Value 1: conflict** ([Conflicts](#conflicts)) |
| HR 0 b10-14 `LeadAcidCapacity` | **high:** the Monitor Center's settings page for this model lists 0-31 as 50-1600 Ah + run: HR 204 sets the index ([docs/76](../../../76-raising-confidence.md)) |
| HR 1 b0 | **high:** LCD `Meter or CT`, seeded + 18kPV manual p.50 second Advanced figure (LCD p19) `Meter or CT`, and v2.4.2 p.80 text. Whether it also gates an AFCI poll here isn't traced |
| HR 1 b1-2 | **name high:** LCD `Meter brand`, seeded + 18kPV manual p.50 second Advanced figure `Meter type` in the same place, and v2.4.2 p.80, which says to choose `Meter type` to match the installed meter. **Values:** 0 and 1 high, LCD + the Monitor Center's `Meter Brand` list. The LCD has no icon for 2-3; the Monitor Center alone gives 2 reserved and 3 Chint. The manual names only Eastron SDM630 meters (v1.3.0 p.19); no revision names WattNode |

### HR 2-6 — SN (device serial number)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 2 7` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV, HR 2-6)

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 2-6 | bytes `0x200088f0`-`0x200088f9` (SN[0..9]) | `5146`-`514A` (each word byte-swapped, so the LCD reads the chars in order) | text, 10 chars: the status bar `SN:` (pages 17, 18, 39, 40, 48, 49) and the Device info page `Serial number` (p24, p32) |

- **Probe:** an ASCII seed `ABCDEFGHIJ` comes out on VPs 5146-514A as `AB` `CD` `EF` `GH` `IJ`.
- **HR 4/5 show no VP in the automatic trace.** The filler copies the SN in wide chunks, which the read-attribution step misses. The ASCII probe shows they reach the LCD all the same.
- **Writes** accept any word (0-65535). Unlike the 12000XP, no charset check was seen on this image.

#### Why these ratings (18kPV, HR 2-6)

| field | basis |
|---|---|
| HR 2-6 | **very high:** LCD Device info › `Serial number` + status-bar `SN:`, 10 ASCII chars + 18kPV manual p.52 Device-info figure `Serial number` (the same read-only row as LCD p24; the text only says that block isn't editable) + Modbus PDF `SN[0..9]`. The character set and write rule aren't in the 18kPV manual |

### HR 7-8 — firmware family code

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 7 9` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV, HR 7-8)

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 7 | bytes `0x20000044`-`0x20000045` | `514B` (byte-swapped), also `5133` | Device info (p24, p32) `Build version`, chars 1-2 |
| HR 8 | bytes `0x20000046`-`0x20000047` | `514C` | Device info (p24, p32) `Build version`, chars 3-4 |

- **A second copy** at `0x2000003c` is served, and shown, instead while the flag byte `0x20009b0c` is 1 (static:
  `0x0803abfe`). Both hold `FAAB` after an emulated boot, with the flag 0. What sets the flag on a real unit isn't traced.

#### Why these ratings (18kPV, HR 7-8)

| field | basis |
|---|---|
| HR 7-8 | **high:** LCD Device info › `Build version` first 4 chars, same-RAM proof + 18kPV manual p.52 Device-info figure `Build version`, which doesn't split the string. The Modbus PDF is silent |

### HR 9-10 — firmware versions (per processor)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 9 11` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV, HR 9-10)

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 9 low | byte `0x20009b0b` | — | nothing |
| HR 9 high | constant `0x1B` (HR 9 boots as `0x1B00`) | — | nothing linked; the LCD prints its own `1B` constant |
| HR 10 low | u16 `0x20009a0a`, low byte | `514E` low byte, as 2 hex ASCII chars | Device info (p24, p32) `Build version`, the second 4-char text field (VP 514D-514E) |
| HR 10 high | u16 `0x20009a0a`, high byte | — | nothing |

**Writes** to HR 9/10 are acknowledged and not stored. How the panel builds its version string:
[Evidence](#the-18kpvs-version-string).

#### Why these ratings (18kPV, HR 9-10)

| field | basis |
|---|---|
| HR 9 low | **medium:** firmware trace + Modbus PDF: served from `0x20009b0b`, reads 0 in emulation; no LCD field. The 18kPV manual has no row for it (searched: version, firmware, build, slave, redundant) |
| HR 9 high | **medium:** LCD Device info › `Build version` chars 5-6 = `1B` + 18kPV manual p.52 `Build version` row; the LCD's `1B` and HR 9 high are separate `0x1B` constants, not one RAM, as with the 12000XP's `07` |
| HR 10 low | **high:** LCD Device info › `Build version` last 2 chars = this byte as hex + 18kPV manual p.52 Device-info figure, read-only `Firmware version` and `Build version` rows; it doesn't split either string per CPU, so no Modbus PDF boost |
| HR 10 high | **low:** high byte of u16 `0x20009a0a`, reads `0x01` in emulation; meaning from the Modbus PDF only; no LCD field, and no row in the 18kPV manual (same search) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 0 | Model (low word) | hex | 1 | 0 | no | medium | (0x9a80) |
| HR 0 b0-4 | GridDefaultSel | enum | — | — | no | low | Modbus 0-16 (0) |
| HR 0 b5-7 | PowerRatingCode | enum | — | — | no | low | Modbus 1-7 (4) |
| HR 0 b8-9 | BatteryType | enum | — | — | yes | high | LCD 0-2; Modbus 0-2 (2) |
| HR 0 b10-14 | LithiumType | enum | — | — | no | high | Modbus 0-31 (6) |
| HR 0 b10-14 | LeadAcidCapacity | enum | — | — | yes | high | Modbus 0-31 (6) |
| HR 0 b15 | ModelLow_b15 | — | — | — | no | low | Modbus 0-1 (1) |
| HR 1 | Model (high word) | hex | 1 | 0 | no | medium | Modbus 0-65535 (0xb) |
| HR 1 b0 | AFCIPollEn | enum | — | — | no | low | Modbus 0-1 (1) |
| HR 1 b1-2 | MeterBrand | — | — | — | no | low | Modbus 0-3 (1) |
| HR 1 b3 | ModelHigh_b3 | — | — | — | yes | medium | Modbus 0-1 (1) |
| HR 1 b15 | ModelHigh_b15 | — | — | — | no | low | Modbus 0-1 (0) |
| HR 2-6 | SN[0..9] | ASCII | — | — | yes | very high | read-only |
| HR 7/8 | FWCode[0..3] | ASCII | — | — | yes | high | read-only |
| HR 9 b0-7 | Slave Ver | — | 1 | 0 | yes | high | read-only (0) |
| HR 9 b8-15 | Com Ver | hex | 1 | 0 | yes | high | read-only (0x12) |
| HR 10 b0-7 | Cntl Ver | — | 1 | 0 | yes | high | read-only (0) |
| HR 10 b8-15 | FWVer | — | 1 | 0 | no | low | read-only (1) |

<!-- End of the generated part. -->

### HR 0-1 — model code (battery type, power rating, AFCI poll) — not in the Modbus PDF

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

#### Where each register lives (6000XP)

| reg | served from | code default | 6000XP manual |
|---|---|---|---|
| HR 0 | u16 `0x200063b7` raw | `39552` (`0x9a80`) | silent, except the battery fields: |
| HR 0 b8-9 | | | p.40 setting 3 `Battery`: no battery / lead-acid / Li-ion |
| HR 0 b10-14 `LithiumType` | | | p.40 setting 3: Li-ion asks for the battery brand |
| HR 0 b10-14 `LeadAcidCapacity` | | | v1.6.3 p.27 `Lead-acid Capacity` (select); v1.7.3 p.40 setting 3 capacity in Ah; index 31 = custom, then HR 147 |
| HR 1 | u16 `0x200063b9` raw | `11` (`0x000b`) | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 0 | Model (low word) | home screen, area 1 information page (Up/Down), model page: `CLAL` + this register in hex (code default `CLAL9A80`): seeding `0x200063b7` with `0x31` shows `CLAL9A31`, `0x200063b8` with `0x5a` shows `CLAL5A80` |
| HR 1 | Model (high word) | the same page: `CLAH` + this register in hex, then `CLAL` + HR 0 (the 8-digit model code, high word first): seeding `0x200063b9` (low byte) / `0x200063ba` (high byte) with `0x31` shows `CLAH0031` / `CLAH310b` |
| HR 0 b8-9 | BatteryType | battery area (area 3) icons, every home page: 0 → digits `no`, no battery icons; 1 → icon 3.80 + battery bars; 2 → icon 4.80 + battery bars; 3 → as 1 (seeding byte `0x200063b8` bits 0-1; code `0x080069d6`; `tools/seg6k.py icons`) |
| HR 0 b10-14 | LithiumType | setting 03's brand view (area 3) shows bits 10-14 as a number (code default 6; toggling bits 10/11/12/13/14 moves it by 1/2/4/8/16) |
| HR 0 b10-14 | LeadAcidCapacity | lead-acid boot, setting 03's capacity view (area 3): bits 10-14 = n show 50 x (n + 1) Ah (0 `50`, 1 `100`, 6 `350` (the code default index), 18 `950`; 19-30 auto-range to `1.00`-`1.55`, thousands of Ah); 31 shows `CU5` (CUS, custom) and then a second view with HR 147 (`tools/seg6k.py capacity`). Index 0 with HR 147's RAM seeded 234 still shows `50`: the preset wins over HR 147 |
| HR 1 b3 | — | UPS area sources: set (code default) → IR 127/128 (EPS L1/L2 voltage) and IR 129/130 (per-leg power), icon 16.10/17.10; clear → IR 20 and IR 24 (code `0x08007176`, `0x080071ca`). The grid area's icon set changes too (`tools/seg6k.py icons`) |
| HR 1 b15 | — | icon 23.01 lit while set (code `0x0800ca24`); icon unnamed |

#### Writes and side-effects (6000XP)

From `tools/write6k.py`, starting at the boot value:

- **HR 0 bits 0-4** accept 0-16: with bit 4 set the other four must be 0 (bits 0+4, 1+4, 2+4 and 3+4 are refused together).
- **HR 0 bits 5-7** accept 1-7. 0 is refused, so clearing bit 7 alone from `0x9a80` is refused.
- **HR 0 bits 8-9** accept 0-2, the manual's three choices. 3 is refused, so setting bit 8 alone from `0x9a80` is refused.
- **HR 0 bits 10-14** accept 0-31, and bit 15 can be set and cleared.
- A refused HR 0 word gets exception 3 (illegal value).
- **HR 1** accepts any word.
- **Switching to lead-acid (1) or no battery (0)** also loads HR 99 = 564 (56.4 V, the manual's default), HR 120 = 0 (discharge and
  generator charge by voltage, the manual's `VOL` defaults) and HR 147/204 = 350 Ah.

#### Why these ratings (6000XP)

The Modbus PDF has no HR 0 or HR 1 row, so nothing here can reach very high.

| field | basis |
|---|---|
| HR 0, HR 1 | **medium:** LCD trace (model page) + Modbus PDF. The manual has no model page. The bit fields inside are rated on their own rows |
| HR 0 b0-4, b5-7 | **low:** firmware bounds only; the 6000XP manual is silent |
| HR 0 b8-9 | **high:** LCD trace + 6000XP manual p.40 setting 3, and the p.37 figure's battery area labels `Lead-Acid` and `Li-ion`. The glass layout is unknown, so which icon carries which label is inferred |
| HR 0 b10-14 `LithiumType` | **name high:** LCD trace (the brand number) + 6000XP manual p.40 setting 3. **Values 2, 6 and 8: medium:** the 6000XP manual p.40 and the Lux SNA-US 6000 manual p.28 setting 3 agree (2 Pylon, 6 Luxpower protocol, 8 Dyness); the LCD shows only the number. **Values 0 and 1: conflict** ([Conflicts](#conflicts)) |
| HR 0 b10-14 `LeadAcidCapacity` | **high:** LCD trace + 6000XP manual v1.6.3 p.27 (Installer Settings › Common, also v1.1.7-v1.6.0) `Lead-acid Capacity`: select the total capacity of a lead-acid bank; v1.7.3 p.40 setting 3 asks for the capacity in Ah. Neither prints the list |
| HR 0 b15, HR 1 b0, b1-2 | **low:** firmware bounds only; the 6000XP manual is silent |
| HR 1 b3 | **medium:** LCD trace only, as the manual is silent. It picks the UPS area's sources, so it reads as a split-phase output flag |
| HR 1 b15 | **low:** the LCD lights icon 23.01 while it is set, but the icon is unnamed, so that says nothing about the meaning. The 6000XP manual is silent |

### HR 2-6 — SN (device serial number)

#### Where each register lives (6000XP, HR 2-6)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| HR 2-6 | SN[0..9] | `0x200063ad`…`0x200063b6` (10 bytes) | p.37 LCD area 1 cycles the inverter serial number |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 2-6 | SN[0..9] | home screen, area 1 information page (Up/Down) `Sn-`: the 10 serial bytes show as 2 x 5 characters (`0x0800d948`); seeding `0x200063ad`…`0x200063b1` with `1` puts `1` in positions 1-5 |

**Writes** (`tools/write6k.py`): every value is refused (exception 3, illegal value).

#### Why these ratings (6000XP, HR 2-6)

| field | basis |
|---|---|
| HR 2-6 | **very high:** LCD trace (`Sn-`) + 6000XP manual p.37 + Modbus PDF |

### HR 7-8 — firmware family code

- **Served from:** the flash constant at `0x08028f44`.
- **LCD trace** (`tools/seg6k.py`): home screen, area 1 information page (Up/Down), firmware version, phase `SOFA`: `SOFAccaa`.
  The register and the LCD load the same constant, so it can't be seeded.
- **Writes** (`tools/write6k.py`): every value is refused (exception 4: not writable).

#### Why these ratings (6000XP, HR 7-8)

| field | basis |
|---|---|
| HR 7-8 | **high:** LCD trace (`SOFA`), the same flash constant the register serves + 6000XP manual p.37, which names only the whole version. The Modbus PDF is silent |

### HR 9-10 — firmware versions (per processor)

#### Where each register lives (6000XP, HR 9-10)

| reg | served from | 6000XP manual |
|---|---|---|
| HR 9 low | byte `0x20006e0d` | silent |
| HR 9 high | constant `0x12` (probe of `0x20006e0d` with `0x1234` → HR 9 = `0x1234`) | p.37 LCD area 1 cycles the firmware version. `0x12` matches the image's `xx12xx` com code |
| HR 10 low | byte `0x20006a79` | p.37 LCD area 1 cycles the firmware version (whole string; which byte is which is not stated) |
| HR 10 high | 1, whatever `0x20006a79` holds (probe `0x1234` → HR 10 = `0x0134`) | silent |

Emulated boot: HR 9 = `4608` (`0x1200`), HR 10 = `256` (`0x0100`). **Writes** (`tools/write6k.py`): every value is refused
(exception 4: not writable).

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 9 low | Slave Ver | home screen, area 1 information page (Up/Down) firmware version, phase `SOFB`: seeding `0x20006e0d` with `0x31` turns `SOFB 0012` into `SOFB 3112` (this byte, then HR 9 high, in hex); which CPU it is rests on the Modbus PDF |
| HR 9 high | Com Ver | home screen, area 1 information page (Up/Down) firmware version, phase `SOFB`: the last two hex digits show `12`, the value HR 9 high serves (a constant of the image, so not seedable) |
| HR 10 low | Cntl Ver | home screen, area 1 information page (Up/Down) firmware version, phase `SOFC`: seeding `0x20006a79` with `0x31` shows `SOFC 31` (hex); which CPU it is rests on the Modbus PDF |

#### Why these ratings (6000XP, HR 9-10)

| field | basis |
|---|---|
| HR 9 low, HR 9 high, HR 10 low | **high:** LCD trace + 6000XP manual p.37, which names only the whole version. Which CPU each byte belongs to rests on the Modbus PDF |
| HR 10 high | **low:** Modbus PDF only; the 6000XP manual is silent |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 0 | Model (low word) | hex | 1 | 0 | no | high | (0x0) |
| HR 0 b0-4 | GridDefaultSel | enum | — | — | no | low | Modbus 0-31 (0) |
| HR 0 b5-7 | PowerRatingCode | enum | — | — | no | high | Modbus 0-7 (0) |
| HR 0 b8-9 | BatteryType | enum | — | — | no | high | Modbus 0-3 (0) |
| HR 0 b10-14 | LithiumType | enum | — | — | no | high | Modbus 0-31 (0) |
| HR 0 b10-14 | LeadAcidCapacity | enum | — | — | no | medium | Modbus 0-31 (0) |
| HR 0 b15 | ModelLow_b15 | — | — | — | no | low | Modbus 0-1 (0) |
| HR 1 | Model (high word) | hex | 1 | 0 | no | high | Modbus 0-65535 (0x0) |
| HR 1 b0 | AFCIPollEn | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 1 b1-2 | MeterBrand | enum | — | — | no | low | Modbus 0-3 (0) |
| HR 1 b3 | ModelHigh_b3 | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 1 b15 | ModelHigh_b15 | — | — | — | no | low | Modbus 0-1 (0) |
| HR 2-6 | SN[0..9] | ASCII | — | — | no | low | any value; not stored (0) |
| HR 7/8 | FWCode[0..3] | ASCII | — | — | no | high | any value; not stored |
| HR 9 b0-7 | Slave Ver | — | 1 | 0 | no | low | any value; not stored |
| HR 9 b8-15 | Com Ver | hex | 1 | 0 | no | high | any value; not stored |
| HR 10 b0-7 | Cntl Ver | — | 1 | 0 | no | high | any value; not stored |
| HR 10 b8-15 | FWVer | — | 1 | 0 | no | low | any value; not stored |

<!-- End of the generated part. -->

### HR 0-1 — model code (battery type, power rating, AFCI poll) — not in the Modbus PDF

**The power rating is a four-bit code:** HR 0 bits 5-7, then HR 1 bit 8 on top. `tools/xr60_ratings.py` sets each code, lets the firmware
work out its limits and finds how far HR 66, 74 and 82 can go. EG4's Monitor Center scripts name the same codes:

| code | EG4's name | HR 66, 74, 82 up to |
|---|---|---|
| 0-7 | 5, 7.6, 8, 11.4, 10, 9.6, 12, 7 kW | ✅ the same: 5.0, 7.6, 8.0, 11.4, 10.0, 9.6, 12.0, 7.0 kW |
| 8 | 16 kW | 16.5 kW |
| 10 | 14 kW | ✅ 14.0 kW |
| 11 | 15 kW | 15.0 kW (HR 66: 15.5) |
| 12 | 18 kW | 16.5 kW |
| 9, 13, 14, 15 | 13, 9.6 Pro, 6, 13 Pro kW | 10.0 kW, the firmware's fallback |

The scripts recognise this model by code 12 with firmware `FCAA` ([docs/65](../../../65-monitor-center-working-mode.md#the-xr-60)).

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 0 | `0x2000d570` u16 |
| HR 1 | `0x2000d572` u16 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 0, HR 1 whole | **high:** Monitor Center (XR 60) shows `0x1098E80` as the model code of a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), and its power rating, battery type and US version are at the bits that our firmware reads them from |
| HR 0 b0-4 | **low:** the Modbus PDF has no row for it; the firmware reads parts of this word (see the bit rows) |
| HR 0 b5-7 | **high:** Monitor Center (XR 60) shows 18 kW for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), whose model code `0x01098E80` has 4 here and the top bit in HR 1 bit 8, so 12. Also our image works out 18 kW limits from 12 |
| HR 0 b8-9 | **high:** Monitor Center (XR 60) calls the battery of a real XR 60 `LITHIUM` ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), and its model code `0x01098E80` has 2 here. Also the firmware does use the BMS data only when this is 2 or more (`0x08067698`) |
| HR 0 b10-14 `LithiumType` | **high:** the Monitor Center for this model + the CAN dispatcher `0x08034cf8` picks the battery parser from these bits ([docs/76](../../../76-raising-confidence.md)) |
| HR 0 b10-14 `LeadAcidCapacity` | **medium:** the site's scripts for this model + the write limits ([docs/76](../../../76-raising-confidence.md)) |
| HR 0 b15 | **low:** the Modbus PDF has no row for it; the firmware reads parts of this word (see the bit rows) |
| HR 1 b0, HR 1 b1-2, HR 1 b15 | **low:** the Modbus PDF has no row for it; its use is not traced |
| HR 1 b3 | **high:** Monitor Center (XR 60) has `usVersion` 1 for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), whose model code `0x01098E80` has this bit set. Also black-box: it decides which grid types and grid codes a write takes, the US ones when set |

### HR 2-6 — SN (device serial number)

#### Where each register lives (XR 60, HR 2-6)

| reg | served from |
|---|---|
| HR 2-6 | `0x2000d575` u8, `0x2000d574` u8; `0x2000d577` u8, `0x2000d576` u8; `0x2000d579` u8, `0x2000d578` u8; `0x2000d57b` u8, `0x2000d57a` u8; `0x2000d57d` u8, `0x2000d57c` u8 |

#### Why these ratings (XR 60, HR 2-6)

| field | basis |
|---|---|
| HR 2-6 | **low:** Modbus PDF only; the register is served and its use is not traced |

### HR 7-8 — firmware family code

#### Where each register lives (XR 60, HR 7-8)

| reg | served from |
|---|---|
| HR 7-8 | `0x2000eb79` u8, `0x20000084` u8, `0x20000085` u8; `0x20000086` u8, `0x20000087` u8 |

#### Why these ratings (XR 60, HR 7-8)

| field | basis |
|---|---|
| HR 7-8 | **high:** Monitor Center (XR 60) shows firmware code `FCAA-080A` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also serves `FCAA`, the family code in the image's own file name |

### HR 9-10 — firmware versions (per processor)

#### Where each register lives (XR 60, HR 9-10)

| reg | served from |
|---|---|
| HR 9 | `0x2000eb78` u8 |
| HR 10 | `0x2000ea1e` u16 |

#### Why these ratings (XR 60, HR 9-10)

| field | basis |
|---|---|
| HR 9 low | **low:** Modbus PDF only; filled from another CPU at run time |
| HR 9 high | **high:** Monitor Center (XR 60) shows `FCAA-080A` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also serves 7 here, matching the image's own file name (`FCAA-07xx`) |
| HR 10 low | **high:** Monitor Center (XR 60) has `fwVersion` 10 beside `FCAA-080A` ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), so the last two digits are this byte in hex. Also it is filled from the DSP, whose image is named `FCAA-xx09` for the release we traced |
| HR 10 high | **low:** Modbus PDF only; filled from another CPU at run time |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 0 | Model (low word) | hex | 1 | 0 | no | low | (0x0) |
| HR 0 b0-4 | GridDefaultSel | enum | — | — | no | low | Modbus 0-20 (0) |
| HR 0 b5-7 | PowerRatingCode | — | — | — | no | n/a (inherited) | Modbus 0-7 (0) |
| HR 0 b8-9 | BatteryType | enum | — | — | no | n/a (inherited) | Modbus 0-2 (0) |
| HR 0 b10-14 | LithiumType | — | — | — | no | n/a (inherited) | Modbus 0-31 (0) |
| HR 0 b10-14 | LeadAcidCapacity | — | — | — | no | n/a (inherited) | Modbus 0-31 (0) |
| HR 0 b15 | ModelLow_b15 | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 1 | Model (high word) | hex | 1 | 0 | no | low | Modbus 0-65535 (0x0) |
| HR 1 b0 | AFCIPollEn | — | — | — | no | low | Modbus 0-1 (0) |
| HR 1 b1-2 | MeterBrand | — | — | — | no | n/a (inherited) | Modbus 0-3 (0) |
| HR 1 b3 | ModelHigh_b3 | — | — | — | no | low | Modbus 0-1 (0) |
| HR 1 b15 | ModelHigh_b15 | — | — | — | no | low | Modbus 0-1 (0) |
| HR 2-6 | SN[0..9] | ASCII | — | — | no | high | Modbus 0-65535 |
| HR 7/8 | FWCode[0..3] | ASCII | — | — | no | high | read-only |
| HR 9 b0-7 | Slave Ver | — | 1 | 0 | no | n/a (unused) | read-only (0) |
| HR 9 b8-15 | Com Ver | hex | 1 | 0 | no | medium | read-only (0x16) |
| HR 10 b0-7 | Cntl Ver | — | 1 | 0 | no | n/a (unused) | read-only (0) |
| HR 10 b8-15 | FWVer | — | 1 | 0 | no | low | read-only (1) |

<!-- End of the generated part. -->

### HR 0-1 — model code (battery type, power rating, AFCI poll) — not in the Modbus PDF

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

#### Behavior on a GridBOSS

- **Stored at** `0x2000A3E8` and `0x2000A3EA`.
- ⚠️ **An accepted HR 0 write asks for a reboot.** Don't write this pair from a config.
- **Refused:** HR 0 bits 0-4 above 20 (above 4 when HR 1 bit 3 is set), and bits 8-9 = 3. HR 1 takes any word.
- **Bits 0-4 pick the grid standard:** the loader `0x0801AA60` fills in the grid limits (HR 29-53) from them. The table isn't decoded.
- **The battery and lithium bits** are stored. The GridBOSS has no battery of its own and we found nothing that uses them, but the search was static, so
  they are unrated rather than called inherited.
- The first boot sets bits 5-7 to 6 and HR 1 bit 0 to 1 (`0x0801BA64`), so expect a nonzero code on a real unit.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 0, HR 0 b0-4, HR 1, HR 1 b3 | **low:** read from the code and the write limits run on both images; the GridBOSS manual doesn't describe the model code |
| the rest | **—:** no reader found, not enough to call them unused |

### HR 2-6 — SN (device serial number)

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis, plus readings from other owners' units where a basis says so ([live-report rule](../provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)). Addresses are IAAB-16's.

- **Same encoding as the inverters.** Stored at `0x2000A3EC`-`0x2000A3F5`.
- ⚠️ **Any word is accepted.** Only a write to HR 6 saves the five registers, so a change to HR 2-5 alone is lost at a restart. Don't write these.

#### Why these ratings (GridBOSS, HR 2-6)

| field | basis |
|---|---|
| SN | **high:** the firmware's built-in default fills all ten bytes with ASCII; writes and readback were run on both images. On a real IAAB-1600 the five registers decode to the serial number the site shows ([pylxpweb live report](https://github.com/joyfulhouse/pylxpweb/blob/f634bdfde672148efedb9ddfd77592e66db04430/docs/registers/live/REPORT.md); [live-report rule](../provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)) |

### HR 7-8 — firmware family code

- **Reads `IAAB`** (HR 7 = `0x4149`, HR 8 = `0x4241`). This is the simplest way to tell a GridBOSS from an inverter.
- **Writes are acknowledged and change nothing**, on every one of 47 test values.
- The code can also serve a second string, chosen by a flag (`0x2000B79E`) that nothing sets.

#### Why these ratings (GridBOSS, HR 7-8)

| field | basis |
|---|---|
| FWCode | **high:** read in emulation from both images, and it matches the family code in the vendor's file names. On a real IAAB-1600 it decodes to the code the site shows ([pylxpweb live report](https://github.com/joyfulhouse/pylxpweb/blob/f634bdfde672148efedb9ddfd77592e66db04430/docs/registers/live/REPORT.md); [live-report rule](../provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)) |

### HR 9-10 — firmware versions (per processor)

- **HR 9 high is the version to check:** `0x16` on IAAB-16, `0x14` on IAAB-14, `0x13` on IAAB-13, `0x11` on IAAB-11. Read it as hex, like the file name. The input registers from IR 555 up
  move between those versions ([which layout a unit has](gridboss-status.md#which-layout-a-unit-has)).
- **HR 9 low is a constant 0 (0x0E on IAAB-14) and HR 10 low a byte nothing writes.** The GridBOSS has no redundant CPU or DSP image.
- Writes to both registers are acknowledged and ignored.

#### Why these ratings (GridBOSS, HR 9-10)

| field | basis |
|---|---|
| HR 9 high | **medium:** a build constant that matches the version in both file names |
| HR 9 low, HR 10 low | **n/a (unused):** a constant, and a byte with no writer |
| HR 10 high | **low:** a constant 1, as on the inverters; meaning not traced |

## Evidence

### HR 0-1 — model code (battery type, power rating, AFCI poll) — not in the Modbus PDF

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 0, HR 1 Model | Modbus PDF p.13 | — | no row: the holding table starts at HR 2 |
|  | 12000XP HMI | `Model:` Settings › Basic | the pair as hex, HR 1 then HR 0, `HHHH-LLLL` |
|  | 12000XP manual p.59 (Fig 14.29) | `Model:` | read-only display of the inverter's model number |
|  | 18kPV LCD | `Model` Device info (p24, p32) | one 8-digit hex field, HR 1 then HR 0, no separator |
|  | 18kPV manual p.52 (Device Info figure); LCD Menu Map p.19 | `Model` | part of the non-editable inverter information; the Menu Map calls it manufacturer model data |
|  | 6000XP LCD | `CLAH` / `CLAL` area 1 model page | each word in hex, high word first |
|  | Monitor Center Overview p.19; 18kPV manual v2.4.2 p.47 (Installer Settings) | `Set Model`; `Model` | the model can only be changed with the inverter in Standby |
| HR 0 b0-4 GridDefaultSel | Modbus PDF | — | no row |
|  | others | — | silent (no screen or manual entry on any model) |
| HR 0 b5-7 PowerRatingCode | Modbus PDF | — | no row |
|  | others | — | silent (no screen or manual entry on any model) |
| HR 0 b8-9 BatteryType | 12000XP HMI | `Battery Type:` Common p1 | 0 `Run with No Battery`, 1 `Lead-Acid battery`, 2 `Lithium battery` |
|  | 12000XP manual p.37, p.53 (Fig 14.17) | `Battery Type` | choose no battery, lead acid or lithium |
|  | 18kPV LCD | `Battery type` Advanced (p43-p45) | `0:No battery`, `1:Lead-acid`, `2:Lithium` |
|  | 18kPV manual p.50; LCD Menu Map p.19 | `Battery type`; `Battery Type` | the same three choices; lead-acid then asks for a capacity, lithium for a brand |
|  | 6000XP LCD | battery area (area 3), setting 03 | 0 shows `no`; 1 and 2 light the battery icons |
|  | 6000XP manual p.40 setting 3 | `Battery` | no battery / lead-acid / Li-ion |
|  | Monitor Center Overview p.19, p.37; 12000XP manual §16.1 p.66; 18kPV manual v2.4.2 p.47; 6000XP manual v1.6.3 p.27 | `Battery Type` | pick the type, then a lithium brand (closed loop) or a capacity; changing it puts the other settings back to default. 6000XP v1.6.3 gives the codes 0 no battery, 1 lead-acid, 2 lithium |
| HR 0 b10-14 LithiumType | 12000XP HMI | `Lithium Type:` Common p1 | `n. Name` from a 24-brand table (0 `Standard`, 1 `HinaESS`, 6 `Lux`, 22 `Naxin`) |
|  | 12000XP manual p.37, p.53 | `Lithium Type` | pick a supported brand; says 1 for EG4 batteries, `0:EG4` for LifePower4 V1 / RS485 |
|  | 18kPV LCD | `Lithium brand` Advanced (p43-p45) | `0:Lithium_0` … `31:Lithium_31`, no brand names |
|  | 18kPV manual p.23, p.50; LCD Menu Map p.19 | `Lithium brand`; `Lithium Brand` | brand of the lithium bank; p.23 says 1 for EG4 batteries |
|  | 6000XP LCD | setting 03 brand view | the brand as a number |
|  | 6000XP manual p.40 setting 3 | — (step 2 of `Battery`) | brand number, e.g. 0 EG4, 2 Pylon, 6 LuxPower, 8 Dyness |
|  | Lux SNA-US 12K manual p.32 (12000XP) | `Battery brand` | the 24 brand names, in the HMI's order |
|  | Lux LXP-LB-US 12K manual p.51 (18kPV) | `Lithium_N` (Annex 2) | brand per `Lithium_N` code; 3, 4, 7-17 reserved |
|  | Lux SNA-US 6000 manual p.28 (6000XP) | setting 3 | 0 Standard Battery, 2 Pylon, 6 Lux, 8 Dyness |
|  | Monitor Center Overview p.19, p.37; 12000XP manual §16.1 p.66; 6000XP manual v1.6.3 p.27 | `Lithium Brand`; `Lithium Brand / No comms`; `Lithium Type` | choose the lithium battery brand for closed-loop communication |
| HR 0 b10-14 LeadAcidCapacity | 12000XP HMI | `Lead-acid Capacity:` Common p1 (lead-acid only) | index n → 50 × (n + 1) Ah; 31 `Custom` adds `Customized Capacity:` (HR 147) |
|  | 18kPV LCD | — | no such field; the LCD's `Lead capacity(Ah)` is HR 204 |
|  | 6000XP LCD | setting 03 capacity view | 50 × (n + 1) Ah; 31 shows `CU5`, then HR 147 |
|  | 6000XP manual p.40 setting 3 | — (step 2 of `Battery`) | enter the capacity in Ah |
|  | 12000XP manual §16.1 p.66; 6000XP manual v1.6.3 p.27 (Monitor Center chapters) | `Lead-acid Capacity` | total capacity of the lead-acid bank; no list given |
|  | Monitor Center Overview p.19, p.37 | — (inside `Battery Type`) | a capacity is entered for lead-acid or no-comms lithium |
| HR 0 b15 | Modbus PDF | — | no row |
|  | others | — | silent |
| HR 1 b0 AFCIPollEn | Modbus PDF | — | no row |
|  | 12000XP HMI | `Measurement` hidden Debug tab | 0 `Meter`, 1 `CT`; not reachable on a unit |
|  | 18kPV LCD | `Meter or CT` Advanced (p19, p46, p54) | `0: Meter`, `1: CT` |
|  | 18kPV manual p.50 (figure), v2.4.2 p.80; LCD Menu Map p.19 | `Meter or CT` | whether the AC measurement comes from a meter or from CTs |
| HR 1 b1-2 | Modbus PDF | — | no row |
|  | 18kPV LCD | `Meter brand` Advanced (p19, p46, p54) | 0 `Eastron`, 1 `WattNode` |
|  | 18kPV manual p.50 (figure), v2.4.2 p.80; LCD Menu Map p.19 | `Meter type`; `Meter Type` | which meter is installed |
| HR 1 b3 | Modbus PDF | — | no row |
|  | 6000XP LCD | — (no label) | switches the UPS area between split-phase and single readings |
|  | others | — | silent |
| HR 1 b15 | Modbus PDF | — | no row |
|  | 6000XP LCD | — (unnamed icon 23.01) | icon lit while set |
|  | others | — | silent |

| field | our description vs the Monitor Center |
|---|---|
| HR 0 | adds: the bit layout and the write checks. Its Standby condition for a model change isn't traced |
| HR 0 b8-9 BatteryType | adds: the codes and what a change reloads per model. Its "all other settings reset" is wider than traced: only battery defaults were seen to reload |
| HR 0 b10-14 LithiumType | adds: the code range and per-model name tables |
| HR 0 b10-14 LeadAcidCapacity | adds: the index encoding. Whether the 18kPV's web capacity is HR 204 is not traced |
| HR 1 | adds: the bit layout |
| HR 1 b0 AFCIPollEn | — (no item we can tie to this bit; see the Overview's `Measurement`, which also covers the CT ratio) |

The Monitor Center documents above are silent on: HR 0 b0-4 GridDefaultSel, HR 0 b5-7 PowerRatingCode, HR 0 b15, HR 1 b1-2, HR 1 b3, HR 1 b15.
The [Working Mode pages](../../../65-monitor-center-working-mode.md) and their scripts cover all of these except HR 0 b15 and HR 1 b15.

#### Trace evidence (12000XP)

- **Modbus end:** holding getter `sub_0801d48c` cases 0 and 1 read the halfwords `0x2000c867` and `0x2000c869` raw (`reg_ram_trace.py` probe `0x1234 → 0x1234`).
- **Defaults:** `sub_08012a9c` (field-by-field `bfi`/`orr`/`and` stores; see [Bit fields](#bit-fields)).
- **Write end:** `sub_0801f596` case 0 at `0x0801fa74` (validator `sub_080136d0`, then `sub_08012f06`, `sub_08012944`, `sub_08012b98`, `sub_08012bae`), case 1 at `0x0801fbb8`. Black-box: `test_hr0_hr1_write_validation` ([Test coverage](#test-coverage)).
- **Readers:** `tools/ramxref.py 0x2000c867 0x2000c86b`, 55 functions, each load resolved to its field by the `ubfx`/`and`/`lsr` that follows it.
- **HMI end:** `Model:` drawer `sub_08007540` loads both halfwords (`0x0800756c`, `0x0800759a`) and formats them as hex, `%04X-%04X` of HR 1, HR 0. Seeded `HR 1 = 0x0001, HR 0 = 0x1ac1` → `0001-1AC1`; `0xabcd`, `0x1234` → `ABCD-1234`. `Battery Type` and `Lithium Type` are drawn by the Common page (`sub_0800c8bc`), and the SET handler `sub_080092ac` stores bits 8-9 and 10-14 (see [battery-setup](battery-setup.md)). `Measurement` drawer `sub_0800ae60`, editor `sub_0800ae30` (`bfi` bit 0), on the hidden Debug tab ([docs/50](../../../50-factory-hidden-debug-menu.md), [provenance.md](../provenance.md#settings-mode-re-crawl-which-fields-no-page-draws-2026-12)).
- **Rating words:** `sub_08012944` (switch on bits 5-7) writes `0x2000d0e4+8`/`+0xa`, then derives `+0x10`…`+0x18` from `+0xa`. `sub_08012b98` copies `+0x16`/`+0x14` to settings `+0x8c`/`+0x8e` (HR 101/102). `sub_080147ac` also writes the rating words and `sub_080172d0` reads them (not traced further).

#### Trace evidence (18kPV)

**The bit fields are transforms, so `trace18k.py` lists them as "follows".** `dwin_vp_trace.py --settings` shows each of these VPs reading only the HR byte (`510A`/`510B` read `0x200088ed`, `5106`/`5108`/`5109` read `0x200088ee`). Seeding the registers with 123, 2376, 4999 and 14940 gives exactly:

| bits | VP | shows |
|---|---|---|
| HR 0 bits 8-9 | `510A` | 0, 1, 3, 2 |
| HR 0 bits 10-14 | `510B` | 0, 2, 4, 14 |
| HR 1 bit 0 | `5106` | 1, 0, 1, 0 |
| HR 1 bits 1-2 | `5109` | 1, 0, 3, 2 |
| HR 1 bit 4 | `5108` | 1, 0, 0, 1 |

#### 18kPV lithium brand names

The LCD names no brands (`0:Lithium_0` … `31:Lithium_31`). They come from the Lux LXP-LB-US 12K manual p.51 (Annex 2), whose `Lithium_N` column matches the LCD labels:

| N | brand |
|---|---|
| 0 | Standard Protocol/Zetara/EG4. This agrees with the 18kPV manual p.23 (battery set-up): use `0:EG4` for LifePower4 V1 or RS485 |
| 1 | HINAESS Battery ([conflict](#conflicts)) |
| 2 | Pylontech/UZ Energy |
| 5 | GSL1 |
| 6 | Lux Protocol |
| 18 | Fortress |
| 19 | Sunwoda |
| 3, 4, 7-17 | `Rsvd`. But FAAB-1Bxx has brand cases for 8, 9, 11, 14, 17 (and 20, 21, 26, 30, 31 past Lux's table), docs/54 §8d. The trace wins, so those values stay unnamed |

#### Checked against the never-used rule

HR 0 b15 and HR 1 b3 have no reader on the 12000XP, but neither meets the [never used](../provenance.md#never-used-fields-owner-decision-2026-12) bar, so both rate **low**:

- HR 0 with b15 flipped (`0x9ac0` vs `0x1ac0`) moves block 0 `0x17` and block 5 `0x2a`. Whether that comes from the bit or from what an HR 0 write recomputes isn't separated. Either way, it isn't "no effect".
- HR 1 with b3 flipped (`0x000b` vs `0x0003`) moves block 0 `0x16`, a known Modbus-buffer residue offset. That's inconclusive rather than clean.

Sweep: each value written on its own fresh boot of ceaa-07xx, then DSP config blocks 0-11 built and compared over the full 64-byte frame, residue offsets included; control HR 21 bit 1 moves block 0 `0x2c` in the same run.

#### Names and terminology

- **HR 1 bits 0 and 1-2:** the field names are the 12000XP's. On the 18kPV they are `Meter or CT` and `Meter brand`.
- **`Meter type` and `Meter brand`** are the same 18kPV setting. EG4's public LCD v18 release note (EG4 forum, Nov 2024) says v18 renamed `Meter type` to `Meter brand` on the Advanced page (web text, not a rating signal). The manual's figure has `Meter or CT`, `Meter type` and `CT ratio` where the V18 LCD has `Meter or CT`, `Meter brand` and `CT ratio`.

#### Conflicts

- **Lithium brand 1, 12000XP:** the manual says to select "1" for an EG4 battery (p.37, p.39), and Fig 14.17 (p.53) gives `EG4`, but this image's list has `1. HinaESS`. The real unit read Lithium Type 6 (`Lux`). Either the manual describes another firmware's list, or EG4 packs use a preset this list names differently. Not resolved.
- **Lithium brand 1, 18kPV:** the 18kPV manual p.23 says to select Lithium and brand 1 for EG4 batteries; the Lux LXP-LB-US 12K manual p.51 says 1 is HINAESS Battery. No trace names brand 1 on this image. EG4's Monitor Center lists 0 `EG4` and 1 `EG4 Advanced` for both models, which
  backs the manual. That is a Monitor Center document, so it doesn't settle the conflict.
- **Lithium brands 0 and 1, 6000XP:** the 6000XP manual contradicts itself: p.40 lists 0 EG4, while p.18 says select 1 for EG4. The Lux SNA-US 6000 manual p.28 calls 0 `Standard Battery` and lists no 1.

### HR 2-6 — SN (device serial number)

#### Labels by source (HR 2-6)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 2-6 SN[0..9] | Modbus PDF p.13 | `SN[0]-Year` … `SN[9] -batch number` | ten ASCII characters, `'0'-'9'` / `'A'-'Z'`, two per register; per-character year / week / factory / product code / batch |
|  | 12000XP HMI | `SN:` Settings › Basic | the ten bytes as a string |
|  | 12000XP manual p.59 (Fig 14.29) | `SN:` | displays the inverter's serial number |
|  | 18kPV LCD | `Serial number` Device info (p24, p32); `SN:` status bar | ten-character text |
|  | 18kPV manual p.52 (Device Info figure); LCD Menu Map p.19 | `Serial number`; `Serial Number` | the inverter's serial number, read-only |
|  | 6000XP LCD | `Sn-` area 1 information page | two pages of five characters |
|  | 6000XP manual p.37 | — (LCD area 1) | the area cycles through, among others, the serial number |
|  | Lux SNA-US 12K manual p.38 (12000XP) | `SN` (Basic page) | the inverter's serial number |
|  | Monitor Center Overview p.6, p.16 | `Serial Number` | inverters are listed and picked by serial number |

| field | our description vs the Monitor Center |
|---|---|
| HR 2-6 SN[0..9] | adds: byte order, charset and write rule. The Overview uses it only as the inverter's identifier |

#### Trace evidence (12000XP, HR 2-6)

- **Modbus end:** holding getter `sub_0801d48c` cases 2-6 call `sub_08016296` on `0x2000c85d/5f/61/63/65` (`byte[0] | byte[1]<<8`) — SN[0..9] live at `0x2000c85d..0x2000c866`, right after ComAddr `0x2000c85c`.
- **Write end:** `sub_0801f596` (dongle write handler) validates each byte with `sub_08016482` (accepts `0x30-0x39`, `0x41-0x5a`, `0x61-0x7a`) and requires the request to cover exactly 5 registers before storing the pairs; otherwise it answers exception 3.
- **HMI end:** Settings › Basic prints the bytes at `0x2000c85d` as a string after the `SN:` label.
- **Render check:** seeded `0x2000c85d..0x2000c866 = "AB12345678"` → Basic tab shows `SN: AB12345678`. (With the emulator's blank flash the SN row is empty.)

### HR 7-8 — firmware family code

#### Labels by source (HR 7-8)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 7-8 FWCode[0..3] | Modbus PDF p.13 | — | both registers are listed with no name |
|  | 12000XP HMI | `FW:` Settings › Basic | the four characters before the dash |
|  | 12000XP manual p.59 (Fig 14.29) | `FW:` | displays the inverter firmware version, one string |
|  | 18kPV LCD | `Build version` Device info (p24, p32) | chars 1-4 |
|  | 18kPV manual p.52 (Device Info figure); LCD Menu Map p.19 | `Build version`; `Build Version` | read-only version row |
|  | 6000XP LCD | `SOFA` area 1 firmware page | the four characters |
|  | 6000XP manual p.37 | — (LCD area 1) | the area cycles through, among others, the firmware version |
|  | Lux SNA-US 12K manual p.38 (12000XP) | `FW` (Basic page) | the firmware version; `cEaa` = US build, `cFaa` = EU build |
|  | Monitor Center Overview p.19, p.28 | `Firmware version` | shows the inverter's current firmware version |

| field | our description vs the Monitor Center |
|---|---|
| HR 7-8 FWCode[0..3] | narrows: the Overview shows one version string; this is its first part |

#### Trace evidence

- **12000XP:** the holding getter `sub_0801d48c` (`0x0801d8ee`) and the HMI's Settings › Basic drawing code (`0x0800748c`)
  both load `0x0803f7f8`. Emulated reads: HR 7 = `0x6563`, HR 8 = `0x6161`. A real unit's dongle capture reads the same.
- **6000XP:** the getter (`0x08034ac6`) and the code at `0x0800db62`, in the LCD information pages' range, both load `0x08028f44`.
  Emulated reads: HR 7 = `0x6363`, HR 8 = `0x6161`.
- **18kPV:** emulated reads: HR 7 = `0x4146`, HR 8 = `0x4241`.

### HR 9-10 — firmware versions (per processor)

#### Labels by source (HR 9-10)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 9 low Slave Ver | Modbus PDF p.13 | `Slave Ver` | redundant-CPU firmware version, 0-255 |
|  | 6000XP LCD | `SOFB` area 1 firmware page | first two hex digits |
| HR 9 high Com Ver | Modbus PDF p.13 | `Com Ver` | communication-CPU firmware version, 0-255 |
|  | 12000XP HMI | `FW:` Settings › Basic | `ceaa-07xx`: the `07` is this value, from a separate build constant |
|  | 18kPV LCD | `Build version` Device info (p24, p32) | chars 5-6 `1B`, a separate constant equal to this value |
|  | 6000XP LCD | `SOFB` area 1 firmware page | last two hex digits |
| HR 10 low Cntl Ver | Modbus PDF p.13 | `Cntl Ver` | control-CPU firmware version, 0-255 |
|  | 12000XP HMI | `FW:` Settings › Basic | last two characters, in hex |
|  | 18kPV LCD | `Build version` Device info (p24, p32) | last two characters, in hex |
|  | 6000XP LCD | `SOFC` area 1 firmware page | this byte in hex |
| HR 9-10 (whole version) | 12000XP manual p.59 (Fig 14.29) | `FW:` | displays the inverter firmware version, one string |
|  | 18kPV manual p.52 (Device Info figure); LCD Menu Map p.19 | `Firmware version`, `Build version`; `Firmware Version`, `Build Version` | read-only version rows; not split per CPU |
|  | 6000XP manual p.37 | — (LCD area 1) | the area cycles through, among others, the firmware version |
|  | Lux SNA-US 12K manual p.38 (12000XP) | `FW` (Basic page) | the firmware version; `cEaa` = US build, `cFaa` = EU build |
|  | Monitor Center Overview p.19, p.28 | `Firmware version` | shows the inverter's current firmware version |
| HR 10 high FWVer | Modbus PDF p.13 | `FWVer` | firmware version code, 0-255 |
|  | others | — | silent |

| field | our description vs the Monitor Center |
|---|---|
| HR 9 low Slave Ver | narrows: the Overview shows one version string; this is one CPU's byte |
| HR 9 high Com Ver | narrows: as for HR 9 low |
| HR 10 low Cntl Ver | narrows: as for HR 9 low |

The Monitor Center is silent on: HR 10 high FWVer.

#### Trace evidence (12000XP, HR 9-10)

- **Modbus end:** holding getter `sub_0801d48c` case 9 = `mov r0,#0x700` (constant: high 7, low 0); case 10 = `ldrb [0x2000ce5c+2]` + `0x100` (DSP version byte from the USART2 bank in the low byte, constant 1 in the high byte). Boot reads: HR 9 = `0x0700`, HR 10 = `0x0100`.
- **HMI end:** Settings › Basic `FW:` row = firmware family code (`ceaa`, [HR 7-8](#hr-7-8--firmware-family-code)) + `-` + `07` + the bank byte as hex.
- **Render check:** seeded `0x2000ce5e = 0x34` → `FW: ceaa-0734` (default/blank `ceaa-0700`).

The manual's single `FW` string is the model code, the ARM version and the DSP version joined together. The Modbus PDF
splits it per processor.

#### The 18kPV's version string

Device info › `Build version` reads `FAAB-1B1C` on the maintainer's unit (8 characters plus the separator):

| part | VP | source |
|---|---|---|
| `FAAB` | `514B`-`514C` | `0x20000044` |
| `-` | `7003` | LCD-local text |
| `1B` | `514D` | an **immediate `0x1B`**: the settings filler does `movs r0,#0x1b; bl 0x0803a5d4` (number to hex text into `0x20009674`) at `0x08036448`, then copies the two chars |
| `1C` | `514E` | HR 10 low in hex (seed `0x1c` → `1C`, `0xa5c3` → `C3`) |

So the LCD's `1B` is a build constant with the same value as HR 9 high, but a separate one, as on the 12000XP.

**Emulator trap:** with a RAM-wide memory-write hook, Unicorn leaked the IT state from the memcpy tail
(`itt mi; …; bx lr`) into the caller and skipped the `movs r0, #0x1b` at `0x08036448`, so VP `514D` read `86`. That is fixed
in `tools/arm_sim.py`; every run now yields `1B`, and the static code agrees.

#### W008 compares model identity, not version numbers

- **Factory:** the classifier (`sub_0801a93a`) case-insensitively compares the **peer identity** that the safety CPU relays in
  its tag-0 record (frame `+0x15..+0x18` → bank `+3..6`) with the model code **"ceaa"**. It sets the "version-OK" bit (health
  word `0x2000d890` **bit 10**) only on a match.
- **Proven both ways on the factory** (T02b, `test_usart2_identity_drives_version_health_bit`): "ceaa" → bit 10 set, "zzzz" →
  bit 10 clear.
- **Open (T06b-adjacent):** in the bare harness the health bit does **not** surface as a WarningCode bit at `STATE+0x9c` (0
  either way), so how it gates into the Modbus WarningCode isn't pinned. See
  [`faults`](faults.md).

#### Our firmware (HR 9-10)

- **T12:** we report our *own* build identity, not the factory constants. On boot HR 9 high is seeded from `OSS_ARM_COMMS_VER`
  and HR 10 high from `OSS_FW_VERSION_CODE` (both `0x01` for now, in the high byte to match the factory layout). HR 9 low stays
  `0x00`.
- **HR 10 low** is a live read-back of the relayed USART2 bank byte (`bank+2`), refreshed each loop in `main.c`, as the
  factory sources it (`test_usart2_dsp_version_reaches_hr10_low`).
- **W008** (`src/safety/safety_cpu.c`): the same case-insensitive compare against the active variant's `model_code` ("ceaa" on
  the 12000XP). It raises W008 (WarningCode bit 8) until the relayed identity matches, then stays **latched** clear, like the
  factory's health bit. Because the factory's gating into the WarningCode is unconfirmed, this is a spec-aligned
  interpretation (`WARN_FW_VERSION_MISMATCH`, `inv/faults.h`), noted in [`docs/31`](../../../31-factory-quirks.md) "OSS behaviour
  decisions".

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **HR 9 and 10 on the 6000XP (factory):** [`test_6000xp_link_factory_only.py`](../../../../tests/test_6000xp_link_factory_only.py) (`make test-6000xp-link`): `test_dsp_version_reaches_modbus_only_over_the_link`, and HR 9's low byte in `test_pv_controller_reports_reach_modbus`.

### HR 0-1 — model code (battery type, power rating, AFCI poll) — not in the Modbus PDF

- **HR 0 / HR 1 write validation (factory oracle):** [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) `test_hr0_hr1_write_validation` pins the HR 0 bit-field windows, the power-rating code → HR 101/102 currents, bits 0-4 = 8 → grid default set A (HR 27/28), and HR 1 accepting any value.
- **HR 0 battery type:** `test_battery_type_write_loads_leadacid_defaults` (same file) pins the lead-acid write and the defaults it loads ([battery-setup](battery-setup.md#test-coverage)).
- No test yet for the `Model:` rendering, HR 1 bit 0's effect on the UART4 poll, or our firmware's handling of either register.

### HR 2-6 — SN (device serial number)

- **HR 2-6 (SN):** echoed into the DSP config-frame header — [`test_dsp_config.c`](../../../../tests/test_dsp_config.c) ("SN in header"). Every dongle transaction in the sim tests also carries a 10-byte SN, but `check_sn` is off so it is only echoed.
- **SN write/read-back (T24c):** the SN is set with a **write-multiple (`0x10`)** to HR 2-6 and read back over `0x03` — black-box on both images in [`test_arm_sim.py`](../../../../tests/test_arm_sim.py) `test_sn_write_read_back` (via the harness `ModbusMaster.write_sn`/`read_sn`, [`arm_sim_modbus.py`](../../../../tests/arm_sim_modbus.py)).
- **SN persistence (T24d):** the `0x10` SN write is journaled to the config flash and restored after a power cycle, on **both images** — [`test_arm_sim.py`](../../../../tests/test_arm_sim.py) `test_sn_persists_across_cold_boot` (write → flush → cold boot on only the persisted flash → read back). Ours now stores the SN at slot-0 payload `0x01` (pinned cross-image by [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py) via the shared `SETTINGS_MAP`); the factory stores it at the same place. (This was factory-only under T24c, before ours persisted the SN.)

### HR 7-8 — firmware family code

- No test asserts these values yet. The register sweep lists HR 7 as a known difference in
  [`regsweep_expected.py`](../../../../tests/regsweep_expected.py).
- The `E`/`F` letter being derived at boot from the rating code is emulation-only so far: `tools/rating_sweep.py`
  reproduces the per-code letter across FAAB builds (see [67-firmware-family-rating-codes.md](../../../67-firmware-family-rating-codes.md)).
  Not yet pinned by a sim test, and unconfirmed on real hardware.

### HR 9-10 — firmware versions (per processor)

- **HR 10 low byte comes from the DSP:** [`test_dsp_link_factory_only.py`](../../../../tests/test_dsp_link_factory_only.py) `test_dsp_version_reaches_modbus` reads 0x09 with the 12000XP factory DSP running and 0 with the wire cut.
- **Write validation (T04):** [`test_settings_validate.py`](../../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../../tests/settings_contract.py) — these are **read-only**; a dongle write draws Modbus exception 4 (SLAVE_FAILURE) and stores nothing. Host [`test_settings_validate.c`](../../../../tests/test_settings_validate.c) covers both HR 9 and HR 10.
- **W008 identity compare + DSP version (T12):** host [`test_w008.c`](../../../../tests/test_w008.c) (`make test`) covers the case-insensitive identity match, the latch, and the `bank+2` DSP-version read. Factory oracle: [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) `test_usart2_identity_drives_version_health_bit` (identity → health bit 10, both directions) and `test_usart2_dsp_version_reaches_hr10_low` (relayed DSP version → HR 10 low over Modbus). Ours: [`test_arm_sim_self_only.py`](../../../../tests/test_arm_sim_self_only.py) `test_w008_tracks_relayed_peer_identity`.

## History

- 2026-12, the [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12) was narrowed (owner decision): the Overview is background only, and a page fetched for a
  model counts like its manual. HR 0 and HR 1 on the 6000XP went from high to medium.

### HR 0-1 — model code (battery type, power rating, AFCI poll) — not in the Modbus PDF

- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 0, HR 1 on the 6000XP went from medium to high.
- 2026-12, [Working Mode pages](../../../65-monitor-center-working-mode.md): HR 0 b5-7 on the 12000XP and 18kPV went from medium to high, and HR 0
  b0-4 and HR 1 b3 on the 18kPV from not assessed to high.

### HR 2-6 — SN (device serial number)

- No rating change or correction recorded.
- 2026-12, GridBOSS: medium to high on another owner's live readings.

### HR 7-8 — firmware family code

- No rating change or correction recorded.
- 2026-12, GridBOSS: medium to high on another owner's live readings.

### HR 9-10 — firmware versions (per processor)

- T02a corrected the USART2 bank base to `0x2000ce5c`, which puts the DSP version at `0x2000ce5e`.
- An earlier 18kPV run read VP `514D` as `86`; that was an emulator bug
  ([details](#the-18kpvs-version-string)).
