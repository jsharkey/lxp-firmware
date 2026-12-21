# HR 0-1 — model code (battery type, power rating, AFCI poll) — not in the Modbus PDF

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name (ours) | range | notes |
|---|---|---|---|
| HR 0 | model code, low word | per bit field (below) | battery type, Lithium Type, power-rating code, grid-default selector |
| HR 1 | model code, high word | any (no check) | UART4 AFCI poll, three bits of unknown use |

The Modbus PDF's holding table starts at HR 2 (SN), so neither register has a name or a
row there. The factory HMI shows the pair whole: Settings › Basic `Model:` prints
**HR 1 and HR 0 as hex, `HHHH-LLLL`** (bare boot `000B-9AC0`). The 12000XP manual's
Basic tab lists `Model: [inverter model number]` (p.59, Fig 14.29). Both live in
the settings record: HR 0 is the halfword at `0x2000c867` (`0x2000c85c+0xb`) and HR 1
is at `0x2000c869` (`+0xd`).

## Bit fields

The defaults routine `sub_08012a9c` writes every field one at a time, which gives the
layout. The bare-boot value is HR 0 `0x9ac0`, HR 1 `0x000b`. A real 12000XP read
HR 0 `0x1ac1`, HR 1 `0x0001` (real-unit init capture, see
[provenance.md](provenance.md#real-unit-dongle-captures)).

### HR 0

| bits | field (ours) | default | real unit | what uses it |
|---|---|---|---|---|
| 0-4 | grid-default selector | 0 | 1 | `sub_08012f06` loads grid-protection default set A when it is 8 and set B otherwise ([HR025_062](HR025_062-grid-protection.md)). Also read by the write handler, two Application-page helpers (`sub_0800cad0`, `sub_0800cd9c`), `fn_FreedWON`, `sub_0802c5be`, `sub_08033c10` and `sub_08035474`. Meaning of values other than 8 not traced |
| 5-7 | power-rating code | 6 | 6 | `sub_08012944` sets two rating words in the state bank (`0x2000d0e4+8` / `+0xa`, W): 1 → 7500/7500, 3 → 10000/10000, 4 → 12000/12600, 5 → 12000/14000, 6 → 12000/12000, 7 → 12000/15000, 2 → 12000/12000 (the default branch). Per-model current limits follow from the second word, and a Modbus change of the code copies two of them into HR 101/102 |
| 8-9 | Battery Type | 2 | 2 | 0 `Run with No Battery`, 1 `Lead-Acid battery`, 2 `Lithium battery` (Settings › Common p1). Drives the battery defaults loader `sub_08012bae` and the lead-acid gating described in [HR147_148](HR147_148-battery-capacity.md#how-the-battery-type-is-selected) |
| 10-14 | Lithium Type / Lead-acid Capacity | 6 | 6 | Means one thing per battery type. **Lead-acid:** Common p1 `Lead-acid Capacity`, an index: 0-30 → 50 × (n + 1) Ah, 31 `Custom` (then `Customized Capacity` sets HR 147). The defaults loader copies the Ah value into HR 147 ([HR147_148](HR147_148-battery-capacity.md#how-the-battery-type-is-selected)). **Lithium:** Common p1 `Lithium Type: n. Name` (e.g. 0 `Standard`, 1 `HinaESS`, 6 `Lux`, 22 `Naxin`). It selects the CAN battery protocol preset ([docs/34](../../34-multi-battery-can.md) §2c); IR 80 echoes it ([IR068_139](IR068_139-reserved-gaps.md)) |
| 15 | — | 1 | 0 | set by the defaults, read by nothing |

### HR 1

| bits | field (ours) | default | real unit | what uses it |
|---|---|---|---|---|
| 0 | UART4 AFCI poll (`Measurement`) | 1 | 1 | When set and PV Arc is on, UART4 polls the AFCI board ([IR140_152](IR140_152-AFCI.md#where-the-data-comes-from)). The factory's hidden Settings › Debug tab labels it `Measurement`: 0 `Meter`, 1 `CT` |
| 1-2 | — | 1 | 0 | read only by the UART4 task `sub_0803dd04`, which compares it with 1 and 2; meaning not traced |
| 3 | — | 1 | 0 | no reader on the 12000XP (the 18kPV gates its grid-type writes on this bit, see [HR199_255](HR199_255-beyond-spec.md)) |
| 4-14 | — | 0 | 0 | cleared by the defaults; no field reader found (`sub_08026830` reads the high bytes of HR 0 and HR 1 together) |
| 15 | — | 0 | 0 | cleared on every config load by the sanitizer `sub_08013808`. When set, `sub_08018474`, `sub_0801ae14`, `sub_0801b336`, `sub_08034e14`, `sub_08035050` and `sub_08035fe2` take a different branch, and the HR 1 write handler skips its save request. Looks like a test-mode flag; not named |

## Side-effects of writing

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

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HR 0 | Model (low word) | model code, low word | — (hex) | 1 | 0 | yes | high (HMI Basic › `Model:` renders HR 0 as the last 4 hex digits, seeded + 12000XP manual p.59 Fig 14.29 `Model:`; no Modbus PDF row) | yes | high (LCD Device info (p24, p32) `Model`: one hex field, HR 1 then HR 0, 8 digits, no separator; VPs `5144`/`5145` = the registers, same RAM proven by `trace18k.py` + 18kPV manual p.52 Device Info figure `Model`, "inverter information", not editable; no Modbus PDF row) | yes | high (Monitor Center Overview p.19 "Set Model" (the model setting, changed in Standby); was medium: LCD trace: home screen, area 1 information page (Up/Down) model page: `CLAL` + this register in hex (code default `CLAL9A80` = 39552): seeding `0x200063b7` with `0x31` shows `CLAL9A31`, `0x200063b8` with `0x5a` shows `CLAL5A80`; the manual has no model page, so the LCD is the one signal. The bit fields inside are rated on their own rows; served from u16 `0x200063b7` raw; `tools/seg6k.py`; writes (`tools/write6k.py`): packed flags: from the boot value 0x9a80, a change of bit 7, 8 alone is refused, every other bit is accepted; refused together: bits 0+4, bits 1+4, bits 2+4, bits 3+4; anything else gets exception 3, illegal value) | HMI trace | — | — | — |
| HR 0 b0-4 | GridDefaultSel | grid-protection default selector | enum | — | — | no | medium (firmware trace + black-box: 8 → default set A, else set B; write range 0-16; no HMI field, manual silent; other values' meaning open) | — | — | no | low (Modbus PDF only: served from u16 `0x200063b7` raw; 6000XP manual silent; writes (`tools/write6k.py`): this field accepts 0-16; with bit 4 set the other four bits must be 0) | firmware trace | — | — | — |
| HR 0 b5-7 | PowerRatingCode | power-rating code | enum | — | — | no | medium (firmware trace + black-box: code 1-7 sets the rating words and current limits; no HMI field, manual silent) | no | medium (firmware trace: the sanitizer `sub_08017d54` derives the rated power from it, see [HR064_089](HR064_089-charge-discharge-schedule.md); no LCD field of its own, 18kPV manual silent) | no | low (Modbus PDF only: served from u16 `0x200063b7` raw; 6000XP manual silent; writes (`tools/write6k.py`): this field accepts 1-7 (0 is refused)) | firmware trace | — | — | — |
| HR 0 b8-9 | BatteryType | battery type | enum | — | — | yes | high (HMI Common p1 `Battery Type:` 0 `Run with No Battery`, 1 `Lead-Acid battery`, 2 `Lithium battery`, seeded + 12000XP manual p.37 and p.53 Fig 14.17, both listing the same three choices, p.66) | yes | high (LCD Advanced (p43-p45) `Battery type`: 0 `No battery`, 1 `Lead-acid`, 2 `Lithium`, VP `510A` = bits 8-9 of the same byte `0x200088ed`, seeded + 18kPV manual p.50 text, the same three choices, and p.50 Advanced figure; no Modbus PDF row) | yes | high (LCD trace: battery area (area 3), every home page: field 0 shows `no` in the digits and no battery icons; 1 lights icon 3.80, 2 lights icon 4.80 (3 draws as 1), and either lights the battery bars (code `0x080069d6`: 0 / 2 / otherwise); 6000XP manual p.40 setting 3 `Battery`: no battery / lead-acid / Li-ion, and the p.37 figure's battery area labels `Lead-Acid` and `Li-ion`. the glass layout is unknown, so which icon carries which label is inferred; the Modbus PDF has no HR 0 row, so it can't reach very high; served from u16 `0x200063b7` raw; `tools/seg6k.py icons`; writes (`tools/write6k.py`): this field accepts 0-2, the manual's three choices (3 is refused); switching it to lead-acid (1) or no battery (0) also loads HR 99 = 564 (56.4 V, the manual's default), HR 120 = 0 (discharge and generator charge by voltage, the manual's `VOL` defaults) and HR 147/204 = 350 Ah) | HMI trace | — | — | — |
| HR 0 b10-14 | LithiumType | lithium battery brand preset | enum | — | — | yes | high (name: HMI Common p1 `Lithium Type:` + 12000XP manual p.37, p.53 Fig 14.17, p.66); values high (HMI list: 0 `Standard`, 1 `HinaESS`, 6 `Lux`, 22 `Naxin` rendered, from the image's 24-name table + Lux SNA-US 12K manual p.32 Common page battery-brand table, the same 24 names in the same order read down its columns (no codes printed; codes from the HMI); the 12000XP manual's "select 1 for an EG4 battery" does not match the HMI's 1, so the Lux manual, which agrees with the trace, wins) | no | high (name: LCD Advanced `Lithium brand`, VP `510B` = bits 10-14 of `0x200088ed`, seeded + 18kPV manual p.50 text and figure, p.23); values medium (the LCD lists only `0:Lithium_0` … `31:Lithium_31`, no brand names; brand names from Lux LXP-LB-US 12K manual p.51 Annex 2 only, whose `Lithium_N` column matches the LCD labels: 0 Standard Protocol/Zetara/EG4, 2 Pylontech/UZ Energy, 5 GSL1, 6 Lux Protocol, 18 Fortress, 19 Sunwoda; its 0 agrees with the 18kPV manual's `0:EG4` for LifePower4 V1 / RS485, p.23); value 1 conflict (18kPV manual p.23: select 1 for EG4 batteries; Lux LXP-LB-US 12K manual p.51: 1 HINAESS Battery; no trace names brand 1 on this image); Lux marks 3, 4, 7-17 `Rsvd`, but FAAB-1Bxx has brand cases for 8, 9, 11, 14, 17 (and 20, 21, 26, 30, 31 past its table), docs/54 §8d: the trace wins, those values stay unnamed | no | high (name: LCD trace: setting 03's brand view (area 3) shows bits 10-14 of the served word as a number (code default 6; toggling bits 10/11/12/13/14 moves it by 1/2/4/8/16); 6000XP manual p.40 setting 3, Li-ion asks for the battery brand; served (HR 0 = u16 `0x200063b7`, every bit passed through); `tools/seg6k.py`); values 2, 6, 8 medium (6000XP manual p.40 and Lux SNA-US 6000 manual p.28 setting 3 agree: 2 Pylon, 6 Luxpower protocol, 8 Dyness; the LCD shows only the number); values 0 and 1 conflict (the 6000XP manual contradicts itself, p.40 lists 0 EG4 while p.18 says select 1 for EG4, and Lux SNA-US 6000 manual p.28 calls 0 `Standard Battery` and lists no 1; writes (`tools/write6k.py`): this field accepts 0..31 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 0 b10-14 | LeadAcidCapacity | lead-acid capacity choice (when Battery Type = lead-acid) | enum | — | — | yes | high (HMI Common p1 `Lead-acid Capacity:` seeded 3 → `200Ah`, 30 → `1550Ah`, 31 → `Custom`; SET and the defaults loader turn n into HR 147 = 50 × (n + 1) Ah + 12000XP manual p.66 "Lead-acid Capacity: Select the total battery capacity"; the manual gives no list) | no | low (no LCD field: the 18kPV LCD shows bits 10-14 only as `Lithium brand`; its `Lead capacity(Ah)` is HR 204, see [HR199_255](HR199_255-beyond-spec.md)) | yes | high (LCD trace: lead-acid boot, setting 03's capacity view (area 3, battery): bits 10-14 = n show 50 x (n + 1) Ah (0 `50`, 1 `100`, 6 `350` (the code default index), 18 `950`; 19-30 auto-range to `1.00`-`1.55`, thousands of Ah); 31 shows `CU5` (CUS, custom) and then a second view with HR 147 (`tools/seg6k.py capacity`); 6000XP manual v1.6.3 p.27 (Installer Settings › Common, also v1.1.7-v1.6.0) `Lead-acid Capacity`: select the total capacity of a lead-acid bank, and v1.7.3 p.40 setting 3 asks for the capacity in Ah; neither prints the list; served from u16 `0x200063b7` raw; writes (`tools/write6k.py`): this field accepts 0..31 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 0 b15 | — | — | — | — | — | no | low (set by the defaults, no reader; 0 on a real unit) | — | — | no | low (Modbus PDF only: served from u16 `0x200063b7` raw; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | firmware trace | — | — | — |
| HR 1 | Model (high word) | model code, high word | — (hex) | 1 | 0 | yes | high (HMI Basic › `Model:` renders HR 1 as the first 4 hex digits, seeded + 12000XP manual p.59 Fig 14.29 `Model:`; no Modbus PDF row) | yes | high (LCD Device info (p24, p32) `Model`: one hex field, HR 1 then HR 0, 8 digits, no separator; VPs `5144`/`5145` = the registers, same RAM proven by `trace18k.py` + 18kPV manual p.52 Device Info figure `Model`, "inverter information", not editable; no Modbus PDF row) | yes | high (Monitor Center Overview p.19 "Set Model" (the model setting, changed in Standby); was medium: LCD trace: home screen, area 1 information page (Up/Down) model page: `CLAH` + this register in hex, then `CLAL` + HR 0 in hex (the 8-digit model code, high word first): seeding `0x200063b9` (low byte) / `0x200063ba` (high byte) with `0x31` shows `CLAH0031` / `CLAH310b`; the manual has no model page, so the LCD is the one signal; served from u16 `0x200063b9` raw; `tools/seg6k.py`; writes (`tools/write6k.py`): any word) | HMI trace | — | — | — |
| HR 1 b0 | AFCIPollEn | UART4 AFCI-board poll (factory label `Measurement`) | enum | — | — | no | medium (firmware trace: gates the UART4 AFCI poll; the hidden Debug tab renders 0 `Meter` / 1 `CT`, unreachable on a unit; manual silent) | yes | high (on the 18kPV: LCD Advanced (p19, p46, p54) `Meter or CT`: 0 `Meter`, 1 `CT`, VP `5106` = bit 0 of `0x200088ee`, seeded + 18kPV manual p.50 Advanced figure `Meter or CT`, and v2.4.2 p.80 text; no Modbus PDF row. Whether it also gates an AFCI poll here isn't traced) | no | low (Modbus PDF only: served from u16 `0x200063b9` raw; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | firmware trace | — | — | — |
| HR 1 b1-2 | — | — | — | — | — | no | low (firmware trace: read only by the UART4 task; meaning open) | no | high (name, on the 18kPV: LCD Advanced (p19, p46, p54) `Meter brand`, VP `5109` = bits 1-2 of `0x200088ee`, seeded + 18kPV manual p.50 Advanced figure `Meter type` in the same place and v2.4.2 p.80 text "Meter type"); values medium (LCD only: 0 `Eastron`, 1 `WattNode`, no icon for 2-3; the manual names only Eastron SDM630 meters, v1.3.0 p.19) | no | low (Modbus PDF only: served from u16 `0x200063b9` raw; 6000XP manual silent; writes (`tools/write6k.py`): this field accepts 0..3 with the rest of the word at its boot value) | firmware trace | — | — | — |
| HR 1 b3 | — | — | — | — | — | no | low (default 1, no reader on the 12000XP; 0 on a real unit) | — | — | yes | medium (LCD trace: picks the UPS area's sources, so it reads as a split-phase output flag: set (code default) shows IR 127/128 (EPS L1/L2 voltage) and IR 129/130 (per-leg power) and lights icon 16.10 or 17.10; clear shows IR 20 and IR 24 instead (code `0x08007176`, `0x080071ca`), and the grid area's icon set changes too; the manual is silent, so the LCD is the one signal; served from u16 `0x200063b9` raw; `tools/seg6k.py icons`; writes (`tools/write6k.py`): this bit can be set and cleared) | firmware trace | — | — | — |
| HR 1 b15 | — | — | — | — | — | no | low (firmware trace: cleared at every boot, switches several branches; meaning open) | — | — | no | low (Modbus PDF only: served from u16 `0x200063b9` raw; 6000XP manual silent; the LCD lights icon 23.01 while it is set (code `0x0800ca24`), but the icon is unnamed, so this says nothing about the meaning; writes (`tools/write6k.py`): this bit can be set and cleared) | firmware trace | — | — | — |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| HR 0 | Low word of the 32-bit model code, a packed bit field (below). Every model shows it in hex as part of the model code (12000XP `HHHH-LLLL`, 18kPV 8 digits, 6000XP `CLAL`). Writes are checked per field (12000XP: a bad field gets exception 3). | adds: the bit layout and the write checks. Its Standby condition for a model change isn't traced |
| HR 0 b0-4 GridDefaultSel | Grid-protection default selector (ours; no vendor name). On the 12000XP, 8 loads grid default set A and anything else set B; writes take 0-16 (18kPV 0-20 with HR 1 bit 3 clear). Other values' meaning not traced. | — (silent) |
| HR 0 b5-7 PowerRatingCode | Power-rating code (ours): 1-7 picks the rated power words, and on the 12000XP the current limits copied into HR 101/102. 0 is refused. | — (silent) |
| HR 0 b8-9 BatteryType | Battery type: 0 no battery, 1 lead-acid, 2 lithium; 3 is refused (12000XP, 6000XP and 18kPV). A change reloads battery defaults (12000XP loader; 6000XP HR 99/120/147/204; the 18kPV loads none). | adds: the codes and what a change reloads per model. Its "all other settings reset" is wider than traced: only battery defaults were seen to reload |
| HR 0 b10-14 LithiumType | Lithium brand preset, used when bits 8-9 = 2: picks the battery protocol preset (CAN on the 12000XP). Codes 0-31; names differ by source (12000XP HMI 1 `HinaESS`, while EG4 manuals say 1 for EG4 batteries; unresolved), so use the HMI/Lux tables for names. | adds: the code range and per-model name tables |
| HR 0 b10-14 LeadAcidCapacity | The same bits, read as a lead-acid capacity index when bits 8-9 = 1 (12000XP, 6000XP): n → 50 × (n + 1) Ah, 31 = custom (then HR 147 holds the Ah). The 18kPV doesn't use these bits this way; its capacity is HR 204. | adds: the index encoding. Whether the 18kPV's web capacity is HR 204 is not traced |
| HR 0 b15 | Unnamed. Set by the 12000XP defaults, read by nothing; 0 on a real unit. | — (silent) |
| HR 1 | High word of the 32-bit model code (bits below). Shown in hex as the first half of the model code on all three models; any word is accepted. | adds: the bit layout |
| HR 1 b0 AFCIPollEn | On the 12000XP, gates the UART4 AFCI-board poll (hidden label `Measurement`: 0 Meter, 1 CT). On the 18kPV it is the `Meter or CT` choice; whether it also gates an AFCI poll there is not traced. | — (no item we can tie to this bit; see the Overview's `Measurement`, which also covers the CT ratio) |
| HR 1 b1-2 | On the 18kPV, the meter brand (0 Eastron, 1 WattNode; 2-3 no label). On the 12000XP, read only by the UART4 task; meaning not traced. | — (silent) |
| HR 1 b3 | Unnamed. On the 6000XP it selects split-phase UPS readings (IR 127-130) vs single (IR 20, IR 24); on the 18kPV it gates grid-type writes; no reader on the 12000XP. | — (silent) |
| HR 1 b15 | Unnamed. The 12000XP clears it at every boot and branches on it (looks like a test mode); the 6000XP lights an unnamed icon. Meaning not traced. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| HR 0 / HR 1 | name | no row (the holding table starts at HR 2) | Settings › Basic `Model:` = `%04X-%04X` of HR 1, HR 0. Seeded `HR 1 = 0x0001, HR 0 = 0x1ac1` → `0001-1AC1`; `0xabcd`, `0x1234` → `ABCD-1234` | Basic tab: `Model:` "displays the inverter model number" (p.59, Fig 14.29) | high |
| Battery Type (b8-9) | values | — | 0 `Run with No Battery`, 1 `Lead-Acid battery`, 2 `Lithium battery` (seeded, Common p1); SET stores the field | "select No battery, Lead Acid or Lithium" (Common Tab 1, p.37; Fig 14.17, p.53); changing it resets the other settings (p.66) | high |
| Lithium Type (b10-14) | values | — | `n. Name`, 24 brand presets ([docs/34](../../34-multi-battery-can.md)); row shown only for a lithium battery | "select a supported brand … Select '1' if using an EG4 lithium battery" (p.37, p.39); Fig 14.17 (p.53) gives `EG4` | name high; values medium (the manual's 1 is not the HMI's 1, see below) |
| Lead-acid Capacity (b10-14) | name / values | — | `Lead-acid Capacity:` Common p1, shown only for a lead-acid battery: 0-30 → `50Ah`-`1550Ah` in 50 Ah steps, 31 `Custom`, which adds a `Customized Capacity:` row (HR 147, 1 Ah steps) | "Select the total battery capacity for lead-acid battery banks" (p.65) | high |
| Measurement (HR 1 b0) | name / values | — | hidden Debug tab only: 0 `Meter`, 1 `CT` | not mentioned | medium (firmware) |

### Trace evidence

- **Modbus end:** holding getter `sub_0801d48c` cases 0 and 1 read the halfwords `0x2000c867` and `0x2000c869` raw (`reg_ram_trace.py` probe `0x1234 → 0x1234`).
- **Defaults:** `sub_08012a9c` (field-by-field `bfi`/`orr`/`and` stores; see the tables above).
- **Write end:** `sub_0801f596` case 0 at `0x0801fa74` (validator `sub_080136d0`, then `sub_08012f06`, `sub_08012944`, `sub_08012b98`, `sub_08012bae`), case 1 at `0x0801fbb8`. Black-box: `test_hr0_hr1_write_validation` (below).
- **Readers:** `tools/ramxref.py 0x2000c867 0x2000c86b`, 55 functions, each load resolved to its field by the `ubfx`/`and`/`lsr` that follows it.
- **HMI end:** `Model:` drawer `sub_08007540` loads both halfwords (`0x0800756c`, `0x0800759a`) and formats them as hex. `Battery Type` and `Lithium Type` are drawn by the Common page (`sub_0800c8bc`), and the SET handler `sub_080092ac` stores bits 8-9 and 10-14 (see [HR147_148](HR147_148-battery-capacity.md)). `Measurement` drawer `sub_0800ae60`, editor `sub_0800ae30` (`bfi` bit 0), on the hidden Debug tab ([docs/50](../../50-factory-hidden-debug-menu.md), [provenance.md](provenance.md#settings-mode-re-crawl-which-fields-no-page-draws-2026-12)).
- **Rating words:** `sub_08012944` (switch on bits 5-7) writes `0x2000d0e4+8`/`+0xa`, then derives `+0x10`…`+0x18` from `+0xa`. `sub_08012b98` copies `+0x16`/`+0x14` to settings `+0x8c`/`+0x8e` (HR 101/102). `sub_080147ac` also writes the rating words and `sub_080172d0` reads them (not traced further).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 0 2 --writes --follow`, `tools/dwin_vp_trace.py --settings`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence). Assessed 2026-12.

The 18kPV serves HR 0 / HR 1 raw from the halfwords `0x200088ec` / `0x200088ee` (cold boot: HR 0 = 192, HR 1 = 0).
Its rated-power code is bits 5-7 of HR 0, the top 3 bits of byte `0x200088ec`
([HR064_089](HR064_089-charge-discharge-schedule.md)), as on the 12000XP. HR 1 bit 3 gates its
grid-type writes ([HR199_255](HR199_255-beyond-spec.md)). The settings filler `sub_08035600` copies the pair and
single fields into LCD variables:

| field | VP (hop 2) | LCD (hop 3) |
|---|---|---|
| HR 1, HR 0 whole | `5144` = HR 1, `5145` = HR 0 (same-RAM proof) | Device info (p24, p32) `Model`: one hex field, 4 bytes, no separator, so HR 1 then HR 0 as `HHHHLLLL` |
| HR 0 bits 8-9 | `510A` | Advanced (p43-p45) `Battery type` drop-down (toggle entry on p43): icons 144-146 = `0:No battery`, `1:Lead-acid`, `2:Lithium` |
| HR 0 bits 10-14 | `510B` | Advanced (p43-p45) `Lithium brand` drop-down (picker page p9): icons 165-196 = `0:Lithium_0` … `31:Lithium_31` |
| HR 1 bit 0 | `5106` | Advanced (p19, p46, p54) `Meter or CT`: icons 200-201 = `0: Meter`, `1: CT` |
| HR 1 bits 1-2 | `5109` | Advanced (p19, p46, p54) `Meter brand`: icons 400-401 = `0:Eastron`, `1:WattNode` |
| HR 1 bit 4 | `5108` | no LCD field |

- **The bit fields are transforms, so `trace18k.py` lists them as "follows".** `dwin_vp_trace.py --settings` shows each of these VPs reading only the HR byte (`510A`/`510B` read `0x200088ed`, `5106`/`5108`/`5109` read `0x200088ee`). Seeding the registers with 123, 2376, 4999 and 14940 gives exactly bits 8-9 (`510A` 0, 1, 3, 2), bits 10-14 (`510B` 0, 2, 4, 14), bit 0 (`5106` 1, 0, 1, 0), bits 1-2 (`5109` 1, 0, 3, 2) and bit 4 (`5108` 1, 0, 0, 1).
- **The 18kPV LCD has no lead-acid capacity index in HR 0.** Its Advanced page has a separate `Lead capacity(Ah)` number entry, VP `510C`, which is HR 204 ([HR199_255](HR199_255-beyond-spec.md)). Bits 10-14 appear only as `Lithium brand`.
- **18kPV manual:**
  - p.52 (Device Info): the figure shows `Model` in the same place as LCD p24; the text calls these rows inverter information, not editable.
  - p.50 (Advanced Settings): "Battery type": No battery, Lead-acid or Lithium; for lead-acid enter the capacity; for lithium pick the brand in the `Lithium brand` list. The p.50 figure is LCD p43 (`Battery type`, `Lithium brand`, `Lead capacity(Ah)`).
  - p.23 (battery set-up): for EG4 batteries select Lithium and brand 1; for LifePower4 V1 or RS485 use `0:EG4`. The LCD's own list names no brands (`Lithium_0` …), so the values stay **medium**.
  - p.50, second Advanced figure (LCD p19): `Meter or CT`, `Meter type` and `CT ratio` in the places where the V18 LCD has `Meter or CT`, `Meter brand` and `CT ratio`. The v2.4.2 revision's LCD text (18kPV manual v2.4.2 p.80) describes `Meter or CT` and says to choose `Meter type` to match the installed meter. v1.3.0 p.19 says only Eastron SDM630 meters are supported; no revision names WattNode. EG4's public LCD v18 release note (EG4 forum, Nov 2024) says v18 renamed `Meter type` to `Meter brand` on the Advanced page, which matches (web text, not a rating signal).
- **Ratings:** `Model` (HR 0, HR 1) and `Battery type` are **high** (LCD + 18kPV manual; the Modbus PDF has no HR 0/1 row, so they can't reach very high). `Lithium brand` and `Meter brand` are high on the name, medium on the values. `Meter or CT` is high. Bits 0-4, 15 of HR 0 and bits 3, 15 of HR 1 are not assessed.
- **Writes** (`tools/write6k.py --18kpv`, factory defaults loaded, boot word `0x00c0`): every single-bit change of HR 0 is accepted. Two pairs are refused together: bits 8+9, so battery type 3 is refused and 0-2 are accepted, as on the 6000XP; and bits 3+4 (= 24), because bits 0-4 accept 0-20 while HR 1 bit 3 is clear, as in the defaults; with it set they accept 0-4 ([write-order.md](write-order.md)). Switching the battery type loads no other register on the 18kPV, unlike the 6000XP (HR 99/120/147/204 there). These facts don't change a rating: the type is already high and bits 0-4 stay unassessed.
- **On the 12000XP, HR 1 bits 0 and 1-2 have other uses** (the AFCI poll, a UART4 task test). The field names in the summary are the 12000XP's; the 18kPV cells say what the bits are on that image.
- **Writes:** HR 1 accepts any word. HR 0 accepts writes too, with a validator on some bit fields (`trace18k.py --writes` byte scan: low byte up to 244, high byte up to 254); not analysed further.

### Checked against the never-used rule (2026-12)

HR 0 b15 and HR 1 b3 were listed as "no reader" on the 12000XP, but neither meets the [never used](provenance.md#never-used-fields-owner-decision-2026-12) bar, so both stay **low**:
- HR 0 with b15 flipped (`0x9ac0` vs `0x1ac0`) moves block 0 `0x17` and block 5 `0x2a`. Whether that comes from the bit or from what an HR 0 write recomputes isn't separated. Either way, it isn't "no effect".
- HR 1 with b3 flipped (`0x000b` vs `0x0003`) moves block 0 `0x16`, a known Modbus-buffer residue offset. That's inconclusive rather than clean.

Sweep: each value written on its own fresh boot of ceaa-07xx, then DSP config blocks 0-11 built and compared over the full 64-byte frame, residue offsets included; control HR 21 bit 1 moves block 0 `0x2c` in the same run.

### Terminology / discrepancies

- **The Modbus PDF has no HR 0 or HR 1.** The field names in this file are ours. The 12000XP
  manual and the HMI name only the whole pair (`Model`) and the battery fields.
- **Lithium Type numbering:** the 12000XP manual says to select "1" for an EG4 battery, but
  this image's list has `1. HinaESS`. The real unit read Lithium Type 6 (`Lux`). Either
  the manual describes another firmware's list, or EG4 packs use a preset this list
  names differently. Not resolved.
- **The real unit differs from the bare boot** in HR 0 bits 0-4 (1 vs 0) and bit 15 (0 vs 1),
  and in HR 1 bits 1-3 (0 vs 1, 1). Bits 0-4 = 1 still selects grid default set B.

### Monitor Center (2026-12)

Raised from medium to high under the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision, 2026-12): a concept a Monitor Center document defines, expands on or mentions raises a medium field to high. The per-source tables above predate it.

- **HR 0** `Model (low word)`, 6000XP: Monitor Center Overview p.19 "Set Model" (the model setting, changed in Standby).
- **HR 1** `Model (high word)`, 6000XP: Monitor Center Overview p.19 "Set Model" (the model setting, changed in Standby).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 0 / HR 1 write validation (factory oracle):** [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_hr0_hr1_write_validation` pins the HR 0 bit-field windows, the power-rating code → HR 101/102 currents, bits 0-4 = 8 → grid default set A (HR 27/28), and HR 1 accepting any value.
- **HR 0 battery type:** `test_battery_type_write_loads_leadacid_defaults` (same file) pins the lead-acid write and the defaults it loads ([HR147_148](HR147_148-battery-capacity.md#test-coverage)).
- No test yet for the `Model:` rendering, HR 1 bit 0's effect on the UART4 poll, or our firmware's handling of either register.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 0 | Model (low word) | u16 `0x200063b7` raw | `39552` | silent |
| HR 0 b0-4 | GridDefaultSel | u16 `0x200063b7` raw | `39552` | silent |
| HR 0 b5-7 | PowerRatingCode | u16 `0x200063b7` raw | `39552` | silent |
| HR 0 b8-9 | BatteryType | u16 `0x200063b7` raw | `39552` | p.40 setting 3 `Battery`: no battery / lead-acid / Li-ion |
| HR 0 b10-14 | LithiumType | u16 `0x200063b7` raw | `39552` | see the confidence cell |
| HR 0 b10-14 | LeadAcidCapacity | u16 `0x200063b7` raw | `39552` | v1.6.3 p.27 `Lead-acid Capacity` (select); v1.7.3 p.40 setting 3 capacity in Ah; index 31 = custom, then HR 147 |
| HR 0 b15 | — | u16 `0x200063b7` raw | `39552` | silent |
| HR 1 | Model (high word) | u16 `0x200063b9` raw | `11` | silent |
| HR 1 b0 | AFCIPollEn | u16 `0x200063b9` raw | `11` | silent |
| HR 1 b1-2 | — | u16 `0x200063b9` raw | `11` | silent |
| HR 1 b3 | — | u16 `0x200063b9` raw | `11` | silent |
| HR 1 b15 | — | u16 `0x200063b9` raw | `11` | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 0 | Model (low word) | home screen, area 1 information page (Up/Down) model page: `CLAL` + this register in hex (code default `CLAL9A80` = 39552): seeding `0x200063b7` with `0x31` shows `CLAL9A31`, `0x200063b8` with `0x5a` shows `CLAL5A80`; the manual has no model page, so the LCD is the one signal. The bit fields inside are rated on their own rows |
| HR 1 | Model (high word) | home screen, area 1 information page (Up/Down) model page: `CLAH` + this register in hex, then `CLAL` + HR 0 in hex (the 8-digit model code, high word first): seeding `0x200063b9` (low byte) / `0x200063ba` (high byte) with `0x31` shows `CLAH0031` / `CLAH310b`; the manual has no model page, so the LCD is the one signal |
| HR 0 b8-9 | BatteryType | battery area icons, every home page: 0 → digits `no`, no battery icons; 1 → icon 3.80 + battery bars; 2 → icon 4.80 + battery bars; 3 → as 1 (seeding byte `0x200063b8` bits 0-1; code `0x080069d6`) |
| HR 0 b10-14 | LeadAcidCapacity | lead-acid boot, setting 03's capacity view (area 3, battery): bits 10-14 = n show 50 x (n + 1) Ah (0 `50`, 1 `100`, 6 `350` (the code default index), 18 `950`; 19-30 auto-range to `1.00`-`1.55`, thousands of Ah); 31 shows `CU5` (CUS, custom) and then a second view with HR 147 (`tools/seg6k.py capacity`). Index 0 with HR 147's RAM seeded 234 still shows `50`: the preset wins over HR 147 |
| HR 1 b3 | — | UPS area sources: set → IR 127/128 and IR 129/130, icon 16.10/17.10; clear → IR 20 and IR 24 (code `0x08007176`, `0x080071ca`) |
| HR 1 b15 | — | icon 23.01 lit while set (code `0x0800ca24`); icon unnamed |
