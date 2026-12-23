# HR 0-1 — model code (battery type, power rating, AFCI poll) — not in the Modbus PDF

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 0 | Model (low word) | Model code, low word | Low half of the 32-bit model code. Screens show the code in hex. The bit fields are listed separately. **12000XP:** Writes are checked field by field. A change of battery type or power rating rewrites other settings, so write it first. **18kPV:** Writes are checked field by field. **6000XP:** Writes are checked field by field. A change of battery type or power rating rewrites other settings, so write it first. **GridBOSS:** Refused with bits 8-9 = 3. An accepted write asks for a restart, so don't write it from a config. | HMI trace |
| HR 0 b0-4 | GridDefaultSel | Grid-protection default | Which set of grid-protection defaults the unit loads. The name is ours. **12000XP:** 8 loads set A, anything else set B. **18kPV:** Only 0-4 when HR 1 bit 3 is set. **GridBOSS:** Only 0-4 when HR 1 bit 3 is set. | firmware trace |
| HR 0 b5-7 | PowerRatingCode | Power-rating code | Which rated power the unit uses. The name is ours. **12000XP:** It also sets the current limits in HR 101 and HR 102. | firmware trace |
| HR 0 b8-9 | BatteryType | Battery type | The kind of battery. 0 = No battery; 1 = Lead-acid; 2 = Lithium. **12000XP:** A change reloads the battery defaults. 3 is refused. **18kPV:** A change loads no defaults. 3 is refused. **6000XP:** A change reloads HR 99, 120, 147 and 204. 3 is refused. **XR 60:** The firmware uses the BMS data only at 2 or more. | HMI trace |
| HR 0 b10-14 | LithiumType | Lithium battery brand | The brand of the lithium battery, which picks the protocol to talk to it. The names of the codes differ between sources. **12000XP:** When HR 0 bits 8-9 = 2. 0 = Standard; 1 = HinaESS; 2 = Pylon; 3 = Enopte; 4 = MSUN; 5 = GSL1; 6 = Lux; 7 = Aobo; 8 = Dyness; 9 = Stealth; 10 = TeLongMei; 11 = Merit; 12 = BYD; 13 = SHINWA; 14 = WeCo; 15 = Murata; 16 = BITek; 17 = OKSolar; 18 = GW; 19 = Beta; 20 = Revov; 21 = BeebeeJ; 22 = Naxin; 23 = Soltaro. These are the screen's names. The manual says 1 for EG4 batteries. **18kPV:** When HR 0 bits 8-9 = 2. The manual says 1 for EG4 batteries. **6000XP:** When HR 0 bits 8-9 = 2. Which brand each number means is uncertain: the manual gives both 0 and 1 for EG4. **XR 60:** When HR 0 bits 8-9 = 2. **GridBOSS:** When HR 0 bits 8-9 = 2. | HMI trace |
| HR 0 b10-14 | LeadAcidCapacity | Lead-acid capacity | The capacity of the lead-acid battery. Custom takes it from HR 147. 0 = 50 Ah; 1 = 100 Ah; 2 = 150 Ah; 3 = 200 Ah; 4 = 250 Ah; 5 = 300 Ah; 6 = 350 Ah; 7 = 400 Ah; 8 = 450 Ah; 9 = 500 Ah; 10 = 550 Ah; 11 = 600 Ah; 12 = 650 Ah; 13 = 700 Ah; 14 = 750 Ah; 15 = 800 Ah; 16 = 850 Ah; 17 = 900 Ah; 18 = 950 Ah; 19 = 1000 Ah; 20 = 1050 Ah; 21 = 1100 Ah; 22 = 1150 Ah; 23 = 1200 Ah; 24 = 1250 Ah; 25 = 1300 Ah; 26 = 1350 Ah; 27 = 1400 Ah; 28 = 1450 Ah; 29 = 1500 Ah; 30 = 1550 Ah; 31 = Custom. **12000XP:** When HR 0 bits 8-9 = 1. **18kPV:** When HR 0 bits 8-9 = 1. Not used for this here: the capacity is HR 204. **6000XP:** When HR 0 bits 8-9 = 1. **XR 60:** When HR 0 bits 8-9 = 1. No use of these bits for lead-acid was traced. **GridBOSS:** When HR 0 bits 8-9 = 1. | HMI trace |
| HR 0 b15 | ModelLow_b15 | Model code, bit 15 | A bit of unknown meaning. The name is ours. **12000XP:** Set by the defaults. Nothing reads it. | firmware trace |
| HR 1 | Model (high word) | Model code, high word | High half of the 32-bit model code. Screens show the code in hex. The bit fields are listed separately. | HMI trace |
| HR 1 b0 | AFCIPollEn | Meter or CT | Whether the unit measures the grid with a meter or with CTs, or on some models whether it polls the arc-fault board. The name is ours. **12000XP:** Gates the poll of the arc-fault board on UART4. A hidden screen label calls it Measurement: 0 Meter, 1 CT. **18kPV:** 0 = Meter; 1 = CT. | firmware trace |
| HR 1 b1-2 | MeterBrand | Meter brand | The brand of the grid meter. **12000XP:** Only the UART4 task reads it. What it means here isn't traced. **18kPV:** 0 = Eastron; 1 = WattNode. 2 and 3 have no name. **6000XP:** What it means here isn't traced. **XR 60:** What it means here isn't traced. | firmware trace |
| HR 1 b3 | ModelHigh_b3 | Model code, bit 19 | What it does differs by model. The name is ours. **12000XP:** Nothing reads it. **18kPV:** Limits the values that HR 0 bits 0-4 take. **6000XP:** Selects split-phase UPS readings (IR 127-130) instead of single ones (IR 20 and 24). **GridBOSS:** Limits the values that HR 0 bits 0-4 take. | firmware trace |
| HR 1 b15 | ModelHigh_b15 | Model code, bit 31 | A bit of unknown meaning. The name is ours. **12000XP:** Cleared at every boot. It looks like a test mode. **6000XP:** Lights an unnamed icon. | firmware trace |

## Behavior

- **Both words are packed bit fields**, together the 32-bit model code, HR 1 high and HR 0 low. Every model shows the pair in hex.
- **The Modbus PDF has no row for either.** Its holding table starts at HR 2 (SN), so the field names here are ours, except the
  battery fields and the meter fields, which screens name.
- **Bits 10-14 of HR 0 mean one of two things:** a lithium brand when bits 8-9 = 2, a lead-acid capacity index when
  bits 8-9 = 1. The 18kPV uses them only as the brand; its lead-acid capacity is HR 204.
- **HR 1 bits 0-2 differ per model:** `Meter or CT` and `Meter brand` on the 18kPV, the AFCI poll and a UART4 task test on the
  12000XP.
- **Writing HR 0 rewrites other settings** on the 12000XP and 6000XP. Changing the battery type reloads battery defaults there,
  but no other register on the 18kPV. So write HR 0 and HR 1 [first](write-order.md).
- **Battery type 3 is refused on every model.** HR 1 accepts any word.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 0 | Model (low word) | hex | 1 | 0 | yes | high | (0x9ac0) |
| HR 0 b0-4 | GridDefaultSel | enum | — | — | no | medium | Modbus 0-16 (0) |
| HR 0 b5-7 | PowerRatingCode | enum | — | — | no | medium | Modbus 1-7 (6) |
| HR 0 b8-9 | BatteryType | enum | — | — | yes | high | HMI 0-2; Modbus 0-2 (2) |
| HR 0 b10-14 | LithiumType | enum | — | — | yes | high | HMI 0-23; Modbus 0-31 (6) |
| HR 0 b10-14 | LeadAcidCapacity | enum | — | — | yes | high | Modbus 0-31 (6) |
| HR 0 b15 | ModelLow_b15 | — | — | — | no | low | Modbus 0-1 (1) |
| HR 1 | Model (high word) | hex | 1 | 0 | yes | high | Modbus 0-65535 (0xb) |
| HR 1 b0 | AFCIPollEn | enum | — | — | no | medium | Modbus 0-1 (1) |
| HR 1 b1-2 | MeterBrand | — | — | — | no | low | Modbus 0-3 (1) |
| HR 1 b3 | ModelHigh_b3 | — | — | — | no | low | Modbus 0-1 (1) |
| HR 1 b15 | ModelHigh_b15 | — | — | — | no | low | Modbus 0-1 (0) |

### Where each register lives

Both are in the settings record. The HMI shows the pair whole: Settings › Basic `Model:` prints **HR 1 and HR 0 as hex,
`HHHH-LLLL`** (bare boot `000B-9AC0`).

| reg | served from | settings offset |
|---|---|---|
| HR 0 | halfword `0x2000c867` raw | `+0xb` from `0x2000c85c` |
| HR 1 | halfword `0x2000c869` raw | `+0xd` |

### Bit fields

The defaults routine `sub_08012a9c` writes every field one at a time, which gives the layout. The bare-boot value is HR 0
`0x9ac0`, HR 1 `0x000b`. A real 12000XP read HR 0 `0x1ac1`, HR 1 `0x0001` (real-unit init capture, see
[provenance.md](provenance.md#real-unit-dongle-captures)). They differ in HR 0 bits 0-4 and bit 15, and in HR 1 bits 1-3. Bits
0-4 = 1 still selects grid default set B.

**What each selector value (HR 0 bits 0-4) sets**, read back after an emulated HR 0 write on both images. The names are ours; no screen,
manual or document names the values:

| selector | HR 90 / HR 91 | also |
|---|---|---|
| 1 | 240 V / 60 Hz | locks out hybrid mode ([HR 110](HR110-FunctionEn1.md#is-hybrid-mode-dead-12000xp-and-6000xp)); 12000XP clears HR 110 bit 0 |
| 2 | 240 V / 60 Hz | hybrid mode allowed |
| 3, 4 | 127 V / 60 Hz | |
| 5 | 220 V / 50 Hz | 12000XP locks out hybrid mode, as on 1 |
| 8 | 220 V / 50 Hz | grid default set A (tighter frequency limits) |
| 0 | 220 V / 50 Hz | the image's own default |

So 1 and 2 are the same supply, with and without hybrid mode. Selector 1 reads as "North American off-grid" (inferred). The one
12000XP and two 6000XPs we have readings from are on 1.

**HR 0:**

| bits | field (ours) | default | real unit | what uses it |
|---|---|---|---|---|
| 0-4 | grid-default selector | 0 | 1 | `sub_08012f06` loads grid-protection default set A when it is 8 and set B otherwise ([HR025_062](HR025_062-grid-protection.md)). Also read by the write handler, two Application-page helpers (`sub_0800cad0`, `sub_0800cd9c`), `fn_FreedWON`, `sub_0802c5be`, `sub_08033c10` and `sub_08035474`. Meaning of values other than 8 not traced |
| 5-7 | power-rating code | 6 | 6 | `sub_08012944` sets two rating words in the state bank (`0x2000d0e4+8` / `+0xa`, W): 1 → 7500/7500, 3 → 10000/10000, 4 → 12000/12600, 5 → 12000/14000, 6 → 12000/12000, 7 → 12000/15000, 2 → 12000/12000 (the default branch). Per-model current limits follow from the second word, and a Modbus change of the code copies two of them into HR 101/102 |
| 8-9 | Battery Type | 2 | 2 | 0 `Run with No Battery`, 1 `Lead-Acid battery`, 2 `Lithium battery` (Settings › Common p1). Drives the battery defaults loader `sub_08012bae` and the lead-acid gating described in [HR147_148](HR147_148-battery-capacity.md#how-the-battery-type-is-selected) |
| 10-14 | Lithium Type / Lead-acid Capacity | 6 | 6 | Means one thing per battery type. **Lead-acid:** Common p1 `Lead-acid Capacity`, an index: 0-30 → 50 × (n + 1) Ah, 31 `Custom` (then `Customized Capacity` sets HR 147). The defaults loader copies the Ah value into HR 147 ([HR147_148](HR147_148-battery-capacity.md#how-the-battery-type-is-selected)). **Lithium:** Common p1 `Lithium Type: n. Name` (e.g. 0 `Standard`, 1 `HinaESS`, 6 `Lux`, 22 `Naxin`). It selects the CAN battery protocol preset ([docs/34](../../34-multi-battery-can.md) §2c); IR 80 echoes it ([IR068_139](IR068_139-reserved-gaps.md)) |
| 15 | — | 1 | 0 | set by the defaults, read by nothing |

**HR 1:**

| bits | field (ours) | default | real unit | what uses it |
|---|---|---|---|---|
| 0 | UART4 AFCI poll (`Measurement`) | 1 | 1 | When set and PV Arc is on, UART4 polls the AFCI board ([IR140_152](IR140_152-AFCI.md#where-the-data-comes-from)). The factory's hidden Settings › Debug tab labels it `Measurement`: 0 `Meter`, 1 `CT` |
| 1-2 | — | 1 | 0 | read only by the UART4 task `sub_0803dd04`, which compares it with 1 and 2; meaning not traced |
| 3 | — | 1 | 0 | no reader on the 12000XP (the 18kPV gates its grid-type writes on this bit, see [HR199_223](HR199_223-beyond-spec.md)) |
| 4-14 | — | 0 | 0 | cleared by the defaults; no field reader found (`sub_08026830` reads the high bytes of HR 0 and HR 1 together) |
| 15 | — | 0 | 0 | cleared on every config load by the sanitizer `sub_08013808`. When set, `sub_08018474`, `sub_0801ae14`, `sub_0801b336`, `sub_08034e14`, `sub_08035050` and `sub_08035fe2` take a different branch, and the HR 1 write handler skips its save request. Looks like a test-mode flag; not named |

### Writes and side-effects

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

### Why these ratings

The Modbus PDF has no HR 0 or HR 1 row, so nothing here can reach very high.

| field | basis |
|---|---|
| HR 0, HR 1 | **high:** HMI Basic › `Model:`, seeded (HR 0 is the last 4 hex digits, HR 1 the first 4) + 12000XP manual p.59 Fig 14.29, `Model:` "displays the inverter model number" |
| HR 0 b0-4 | **medium:** firmware trace + black-box: 8 → default set A, else set B; write range 0-16. No HMI field, manual silent. Other values' meaning is open |
| HR 0 b5-7 | **medium:** firmware trace + black-box: code 1-7 sets the rating words and current limits. No HMI field, manual silent |
| HR 0 b8-9 | **high:** HMI Common p1 `Battery Type:`, seeded + 12000XP manual p.37 and p.53 (Fig 14.17), both listing the same three choices. p.66 says changing it resets the other settings |
| HR 0 b10-14 `LithiumType` | **name high:** HMI Common p1 `Lithium Type:`, shown only for a lithium battery + 12000XP manual p.37, p.53 (Fig 14.17), p.66. **Values high:** the HMI's 24-name table (0 `Standard`, 1 `HinaESS`, 6 `Lux`, 22 `Naxin` rendered; [docs/34](../../34-multi-battery-can.md)) + the Lux SNA-US 12K manual p.32 battery-brand table, the same 24 names in the same order read down its columns. Lux prints no codes; they come from the HMI. The 12000XP manual's "select 1 for an EG4 battery" doesn't match the HMI's 1, and the Lux manual, which agrees with the trace, wins ([Conflicts](#conflicts)) |
| HR 0 b10-14 `LeadAcidCapacity` | **high:** HMI Common p1 `Lead-acid Capacity:`, shown only for a lead-acid battery, seeded 3 → `200Ah`, 30 → `1550Ah`, 31 → `Custom` + 12000XP manual p.66 "Lead-acid Capacity: Select the total battery capacity". SET and the defaults loader turn n into HR 147 = 50 × (n + 1) Ah. The manual gives no list |
| HR 0 b15 | **low:** set by the defaults, no reader; 0 on a real unit. It doesn't meet the [never-used rule](#checked-against-the-never-used-rule) |
| HR 1 b0 | **medium:** firmware trace: gates the UART4 AFCI poll. The hidden Debug tab renders 0 `Meter` / 1 `CT`, unreachable on a unit. Manual silent |
| HR 1 b1-2 | **low:** firmware trace: read only by the UART4 task; meaning open |
| HR 1 b3 | **low:** default 1, no reader on the 12000XP; 0 on a real unit. It doesn't meet the [never-used rule](#checked-against-the-never-used-rule) |
| HR 1 b15 | **low:** firmware trace: cleared at every boot, switches several branches; meaning open |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 0 2 --writes --follow` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 0 | Model (low word) | hex | 1 | 0 | yes | high | (0xc0) |
| HR 0 b0-4 | GridDefaultSel | — | — | — | no | — | Modbus 0-20 (0) |
| HR 0 b5-7 | PowerRatingCode | enum | — | — | no | medium | (6) |
| HR 0 b8-9 | BatteryType | enum | — | — | yes | high | LCD 0-2; Modbus 0-2 (0) |
| HR 0 b10-14 | LithiumType | enum | — | — | no | high | Modbus 0-31 (0) |
| HR 0 b10-14 | LeadAcidCapacity | — | — | — | no | low | — |
| HR 0 b15 | ModelLow_b15 | — | — | — | no | — | Modbus 0-1 (0) |
| HR 1 | Model (high word) | hex | 1 | 0 | yes | high | Modbus 0-65535 (0x0) |
| HR 1 b0 | AFCIPollEn | enum | — | — | yes | high | Modbus 0-1 (0) |
| HR 1 b1-2 | MeterBrand | enum | — | — | no | high | Modbus 0-3 (0) |
| HR 1 b3 | ModelHigh_b3 | — | — | — | no | — | Modbus 0-1 (0) |
| HR 1 b15 | ModelHigh_b15 | — | — | — | no | — | Modbus 0-1 (0) |

Four rows have no rating: HR 0 bits 0-4 and 15, and HR 1 bits 3 and 15 are not assessed on this model.

### Where each register lives (18kPV)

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
  ([HR064_089](HR064_089-charge-discharge-schedule.md)).
- **HR 1 bit 3** gates the grid-type writes ([HR199_223](HR199_223-beyond-spec.md)).
- **There is no lead-acid capacity index in HR 0.** The Advanced page's `Lead capacity(Ah)` number entry, VP `510C`, is HR 204
  ([HR199_223](HR199_223-beyond-spec.md)).

### Writes (18kPV)

- **HR 1** accepts any word.
- **HR 0** (`tools/write6k.py --18kpv`, factory defaults loaded, boot word `0x00c0`): every single-bit change is accepted. Two pairs
  are refused together:
  - bits 8+9, so battery type 3 is refused and 0-2 are accepted, as on the 6000XP;
  - bits 3+4 (= 24), because bits 0-4 accept 0-20 while HR 1 bit 3 is clear, as in the defaults. With it set they accept 0-4
    ([write-order.md](write-order.md)).
- `trace18k.py --writes` agrees: its byte scan takes the low byte up to 244 and the high byte up to 254.
- **Switching the battery type loads no other register**, unlike the 6000XP.

### Why these ratings (18kPV)

The Modbus PDF has no HR 0 or HR 1 row, so nothing here can reach very high.

| field | basis |
|---|---|
| HR 0, HR 1 | **high:** LCD Device info `Model`, same RAM proven by `trace18k.py` + 18kPV manual p.52: the Device Info figure shows `Model` in the same place as LCD p24, and the text calls these rows inverter information, not editable |
| HR 0 b5-7 | **medium:** firmware trace: the sanitizer `sub_08017d54` derives the rated power from it ([HR064_089](HR064_089-charge-discharge-schedule.md)). No LCD field of its own, 18kPV manual silent |
| HR 0 b8-9 | **high:** LCD `Battery type`, seeded + 18kPV manual p.50 (Advanced Settings): the text gives the same three choices, and the figure is LCD p43 (`Battery type`, `Lithium brand`, `Lead capacity(Ah)`) |
| HR 0 b10-14 `LithiumType` | **name high:** LCD `Lithium brand`, seeded + 18kPV manual p.50 text and figure, p.23. **Values medium:** the LCD lists only `Lithium_N`; [brand names](#18kpv-lithium-brand-names) come from a Lux manual. **Value 1: conflict** ([Conflicts](#conflicts)) |
| HR 0 b10-14 `LeadAcidCapacity` | **low:** no LCD field shows bits 10-14 as a capacity |
| HR 1 b0 | **high:** LCD `Meter or CT`, seeded + 18kPV manual p.50 second Advanced figure (LCD p19) `Meter or CT`, and v2.4.2 p.80 text. Whether it also gates an AFCI poll here isn't traced |
| HR 1 b1-2 | **name high:** LCD `Meter brand`, seeded + 18kPV manual p.50 second Advanced figure `Meter type` in the same place, and v2.4.2 p.80, which says to choose `Meter type` to match the installed meter. **Values medium:** LCD only, with no icon for 2-3. The manual names only Eastron SDM630 meters (v1.3.0 p.19); no revision names WattNode |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 0 | Model (low word) | hex | 1 | 0 | yes | high | (0x9a80) |
| HR 0 b0-4 | GridDefaultSel | enum | — | — | no | low | Modbus 0-16 (0) |
| HR 0 b5-7 | PowerRatingCode | enum | — | — | no | low | Modbus 1-7 (4) |
| HR 0 b8-9 | BatteryType | enum | — | — | yes | high | LCD 0-2; Modbus 0-2 (2) |
| HR 0 b10-14 | LithiumType | enum | — | — | no | high | Modbus 0-31 (6) |
| HR 0 b10-14 | LeadAcidCapacity | enum | — | — | yes | high | Modbus 0-31 (6) |
| HR 0 b15 | ModelLow_b15 | — | — | — | no | low | Modbus 0-1 (1) |
| HR 1 | Model (high word) | hex | 1 | 0 | yes | high | Modbus 0-65535 (0xb) |
| HR 1 b0 | AFCIPollEn | enum | — | — | no | low | Modbus 0-1 (1) |
| HR 1 b1-2 | MeterBrand | — | — | — | no | low | Modbus 0-3 (1) |
| HR 1 b3 | ModelHigh_b3 | — | — | — | yes | medium | Modbus 0-1 (1) |
| HR 1 b15 | ModelHigh_b15 | — | — | — | no | low | Modbus 0-1 (0) |

### Where each register lives (6000XP)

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

### Writes and side-effects (6000XP)

From `tools/write6k.py`, starting at the boot value:

- **HR 0 bits 0-4** accept 0-16: with bit 4 set the other four must be 0 (bits 0+4, 1+4, 2+4 and 3+4 are refused together).
- **HR 0 bits 5-7** accept 1-7. 0 is refused, so clearing bit 7 alone from `0x9a80` is refused.
- **HR 0 bits 8-9** accept 0-2, the manual's three choices. 3 is refused, so setting bit 8 alone from `0x9a80` is refused.
- **HR 0 bits 10-14** accept 0-31, and bit 15 can be set and cleared.
- A refused HR 0 word gets exception 3 (illegal value).
- **HR 1** accepts any word.
- **Switching to lead-acid (1) or no battery (0)** also loads HR 99 = 564 (56.4 V, the manual's default), HR 120 = 0 (discharge and
  generator charge by voltage, the manual's `VOL` defaults) and HR 147/204 = 350 Ah.

### Why these ratings (6000XP)

The Modbus PDF has no HR 0 or HR 1 row, so nothing here can reach very high.

| field | basis |
|---|---|
| HR 0, HR 1 | **high:** LCD trace (model page) + Monitor Center Overview p.19 "Set Model" (the model setting, changed in Standby). The manual has no model page. The bit fields inside are rated on their own rows |
| HR 0 b0-4, b5-7 | **low:** firmware bounds only; the 6000XP manual is silent |
| HR 0 b8-9 | **high:** LCD trace + 6000XP manual p.40 setting 3, and the p.37 figure's battery area labels `Lead-Acid` and `Li-ion`. The glass layout is unknown, so which icon carries which label is inferred |
| HR 0 b10-14 `LithiumType` | **name high:** LCD trace (the brand number) + 6000XP manual p.40 setting 3. **Values 2, 6 and 8: medium:** the 6000XP manual p.40 and the Lux SNA-US 6000 manual p.28 setting 3 agree (2 Pylon, 6 Luxpower protocol, 8 Dyness); the LCD shows only the number. **Values 0 and 1: conflict** ([Conflicts](#conflicts)) |
| HR 0 b10-14 `LeadAcidCapacity` | **high:** LCD trace + 6000XP manual v1.6.3 p.27 (Installer Settings › Common, also v1.1.7-v1.6.0) `Lead-acid Capacity`: select the total capacity of a lead-acid bank; v1.7.3 p.40 setting 3 asks for the capacity in Ah. Neither prints the list |
| HR 0 b15, HR 1 b0, b1-2 | **low:** firmware bounds only; the 6000XP manual is silent |
| HR 1 b3 | **medium:** LCD trace only, as the manual is silent. It picks the UPS area's sources, so it reads as a split-phase output flag |
| HR 1 b15 | **low:** the LCD lights icon 23.01 while it is set, but the icon is unnamed, so that says nothing about the meaning. The 6000XP manual is silent |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 0 | Model (low word) | hex | 1 | 0 | no | low | (0x0) |
| HR 0 b0-4 | GridDefaultSel | enum | — | — | no | low | Modbus 0-31 (0) |
| HR 0 b5-7 | PowerRatingCode | enum | — | — | no | low | Modbus 0-7 (0) |
| HR 0 b8-9 | BatteryType | enum | — | — | no | low | Modbus 0-3 (0) |
| HR 0 b10-14 | LithiumType | enum | — | — | no | low | Modbus 0-31 (0) |
| HR 0 b10-14 | LeadAcidCapacity | enum | — | — | no | low | Modbus 0-31 (0) |
| HR 0 b15 | ModelLow_b15 | — | — | — | no | low | Modbus 0-1 (0) |
| HR 1 | Model (high word) | hex | 1 | 0 | no | low | Modbus 0-65535 (0x0) |
| HR 1 b0 | AFCIPollEn | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 1 b1-2 | MeterBrand | enum | — | — | no | low | Modbus 0-3 (0) |
| HR 1 b3 | ModelHigh_b3 | — | — | — | no | low | Modbus 0-1 (0) |
| HR 1 b15 | ModelHigh_b15 | — | — | — | no | low | Modbus 0-1 (0) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 0 | `0x2000d570` u16 |
| HR 1 | `0x2000d572` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 0, HR 0 b0-4, HR 0 b5-7 | **low:** the Modbus PDF has no row for it; the firmware reads parts of this word (see the bit rows) |
| HR 0 b8-9 | **low:** the Modbus PDF has no row and the XR 60 manual does not name it, but the firmware does use the BMS data only when this is 2 or more (`0x08067698`) |
| HR 0 b10-14 | **low:** the Modbus PDF has no row and the XR 60 manual does not name it, but the CAN dispatcher `0x08034cf8` does pick the battery parser from these bits |
| HR 0 b10-14 | **low:** no lead-acid use of these bits was traced |
| HR 0 b15 | **low:** the Modbus PDF has no row for it; the firmware reads parts of this word (see the bit rows) |
| HR 1, HR 1 b0, HR 1 b1-2, HR 1 b3, HR 1 b15 | **low:** the Modbus PDF has no row for it; its use is not traced |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 0 | Model (low word) | hex | 1 | 0 | no | low | (0x0) |
| HR 0 b0-4 | GridDefaultSel | enum | — | — | no | low | Modbus 0-20 (0) |
| HR 0 b5-7 | PowerRatingCode | — | — | — | no | — | Modbus 0-7 (0) |
| HR 0 b8-9 | BatteryType | enum | — | — | no | — | Modbus 0-2 (0) |
| HR 0 b10-14 | LithiumType | — | — | — | no | — | Modbus 0-31 (0) |
| HR 0 b10-14 | LeadAcidCapacity | — | — | — | no | — | Modbus 0-31 (0) |
| HR 0 b15 | ModelLow_b15 | — | — | — | no | — | Modbus 0-1 (0) |
| HR 1 | Model (high word) | hex | 1 | 0 | no | low | Modbus 0-65535 (0x0) |
| HR 1 b0 | AFCIPollEn | — | — | — | no | — | Modbus 0-1 (0) |
| HR 1 b1-2 | MeterBrand | — | — | — | no | — | Modbus 0-3 (0) |
| HR 1 b3 | ModelHigh_b3 | — | — | — | no | low | Modbus 0-1 (0) |
| HR 1 b15 | ModelHigh_b15 | — | — | — | no | — | Modbus 0-1 (0) |

### Behavior on a GridBOSS

- **Stored at** `0x2000A3E8` and `0x2000A3EA`.
- ⚠️ **An accepted HR 0 write asks for a reboot.** Don't write this pair from a config.
- **Refused:** HR 0 bits 0-4 above 20 (above 4 when HR 1 bit 3 is set), and bits 8-9 = 3. HR 1 takes any word.
- **Bits 0-4 pick the grid standard:** the loader `0x0801AA60` fills in the grid limits (HR 29-53) from them. The table isn't decoded.
- **The battery and lithium bits** are stored. The GridBOSS has no battery of its own and we found nothing that uses them, but the search was static, so
  they are unrated rather than called inherited.
- The first boot sets bits 5-7 to 6 and HR 1 bit 0 to 1 (`0x0801BA64`), so expect a nonzero code on a real unit.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 0, HR 0 b0-4, HR 1, HR 1 b3 | **low:** read from the code and the write limits run on both images; the GridBOSS manual doesn't describe the model code |
| the rest | **—:** no reader found, not enough to call them unused |

## Evidence

### Labels by source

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

The Monitor Center is silent on: HR 0 b0-4 GridDefaultSel, HR 0 b5-7 PowerRatingCode, HR 0 b15, HR 1 b1-2, HR 1 b3, HR 1 b15.

### Trace evidence (12000XP)

- **Modbus end:** holding getter `sub_0801d48c` cases 0 and 1 read the halfwords `0x2000c867` and `0x2000c869` raw (`reg_ram_trace.py` probe `0x1234 → 0x1234`).
- **Defaults:** `sub_08012a9c` (field-by-field `bfi`/`orr`/`and` stores; see [Bit fields](#bit-fields)).
- **Write end:** `sub_0801f596` case 0 at `0x0801fa74` (validator `sub_080136d0`, then `sub_08012f06`, `sub_08012944`, `sub_08012b98`, `sub_08012bae`), case 1 at `0x0801fbb8`. Black-box: `test_hr0_hr1_write_validation` ([Test coverage](#test-coverage)).
- **Readers:** `tools/ramxref.py 0x2000c867 0x2000c86b`, 55 functions, each load resolved to its field by the `ubfx`/`and`/`lsr` that follows it.
- **HMI end:** `Model:` drawer `sub_08007540` loads both halfwords (`0x0800756c`, `0x0800759a`) and formats them as hex, `%04X-%04X` of HR 1, HR 0. Seeded `HR 1 = 0x0001, HR 0 = 0x1ac1` → `0001-1AC1`; `0xabcd`, `0x1234` → `ABCD-1234`. `Battery Type` and `Lithium Type` are drawn by the Common page (`sub_0800c8bc`), and the SET handler `sub_080092ac` stores bits 8-9 and 10-14 (see [HR147_148](HR147_148-battery-capacity.md)). `Measurement` drawer `sub_0800ae60`, editor `sub_0800ae30` (`bfi` bit 0), on the hidden Debug tab ([docs/50](../../50-factory-hidden-debug-menu.md), [provenance.md](provenance.md#settings-mode-re-crawl-which-fields-no-page-draws-2026-12)).
- **Rating words:** `sub_08012944` (switch on bits 5-7) writes `0x2000d0e4+8`/`+0xa`, then derives `+0x10`…`+0x18` from `+0xa`. `sub_08012b98` copies `+0x16`/`+0x14` to settings `+0x8c`/`+0x8e` (HR 101/102). `sub_080147ac` also writes the rating words and `sub_080172d0` reads them (not traced further).

### Trace evidence (18kPV)

**The bit fields are transforms, so `trace18k.py` lists them as "follows".** `dwin_vp_trace.py --settings` shows each of these VPs reading only the HR byte (`510A`/`510B` read `0x200088ed`, `5106`/`5108`/`5109` read `0x200088ee`). Seeding the registers with 123, 2376, 4999 and 14940 gives exactly:

| bits | VP | shows |
|---|---|---|
| HR 0 bits 8-9 | `510A` | 0, 1, 3, 2 |
| HR 0 bits 10-14 | `510B` | 0, 2, 4, 14 |
| HR 1 bit 0 | `5106` | 1, 0, 1, 0 |
| HR 1 bits 1-2 | `5109` | 1, 0, 3, 2 |
| HR 1 bit 4 | `5108` | 1, 0, 0, 1 |

### 18kPV lithium brand names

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

### Checked against the never-used rule

HR 0 b15 and HR 1 b3 have no reader on the 12000XP, but neither meets the [never used](provenance.md#never-used-fields-owner-decision-2026-12) bar, so both rate **low**:

- HR 0 with b15 flipped (`0x9ac0` vs `0x1ac0`) moves block 0 `0x17` and block 5 `0x2a`. Whether that comes from the bit or from what an HR 0 write recomputes isn't separated. Either way, it isn't "no effect".
- HR 1 with b3 flipped (`0x000b` vs `0x0003`) moves block 0 `0x16`, a known Modbus-buffer residue offset. That's inconclusive rather than clean.

Sweep: each value written on its own fresh boot of ceaa-07xx, then DSP config blocks 0-11 built and compared over the full 64-byte frame, residue offsets included; control HR 21 bit 1 moves block 0 `0x2c` in the same run.

### Names and terminology

- **HR 1 bits 0 and 1-2:** the field names are the 12000XP's. On the 18kPV they are `Meter or CT` and `Meter brand`.
- **`Meter type` and `Meter brand`** are the same 18kPV setting. EG4's public LCD v18 release note (EG4 forum, Nov 2024) says v18 renamed `Meter type` to `Meter brand` on the Advanced page (web text, not a rating signal). The manual's figure has `Meter or CT`, `Meter type` and `CT ratio` where the V18 LCD has `Meter or CT`, `Meter brand` and `CT ratio`.

### Conflicts

- **Lithium brand 1, 12000XP:** the manual says to select "1" for an EG4 battery (p.37, p.39), and Fig 14.17 (p.53) gives `EG4`, but this image's list has `1. HinaESS`. The real unit read Lithium Type 6 (`Lux`). Either the manual describes another firmware's list, or EG4 packs use a preset this list names differently. Not resolved.
- **Lithium brand 1, 18kPV:** the 18kPV manual p.23 says to select Lithium and brand 1 for EG4 batteries; the Lux LXP-LB-US 12K manual p.51 says 1 is HINAESS Battery. No trace names brand 1 on this image.
- **Lithium brands 0 and 1, 6000XP:** the 6000XP manual contradicts itself: p.40 lists 0 EG4, while p.18 says select 1 for EG4. The Lux SNA-US 6000 manual p.28 calls 0 `Standard Battery` and lists no 1.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 0 / HR 1 write validation (factory oracle):** [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_hr0_hr1_write_validation` pins the HR 0 bit-field windows, the power-rating code → HR 101/102 currents, bits 0-4 = 8 → grid default set A (HR 27/28), and HR 1 accepting any value.
- **HR 0 battery type:** `test_battery_type_write_loads_leadacid_defaults` (same file) pins the lead-acid write and the defaults it loads ([HR147_148](HR147_148-battery-capacity.md#test-coverage)).
- No test yet for the `Model:` rendering, HR 1 bit 0's effect on the UART4 poll, or our firmware's handling of either register.

## History

- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 0, HR 1 on the 6000XP went from medium to high.
