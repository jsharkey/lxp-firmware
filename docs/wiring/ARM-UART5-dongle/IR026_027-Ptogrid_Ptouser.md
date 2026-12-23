# IR 26-27 — Ptogrid / Ptouser

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 26 | Ptogrid | Export power | Power sent to the grid. 0 while importing. **12000XP:** 0 unless export is on (HR 21 bit 15), hybrid mode is on (HR 110 bit 10), HR 103 isn't 0 and the surplus is over 100 W; or AC couple is engaged; or HR 17 bit 0 is set. **6000XP:** 0 unless export is on (HR 21 bit 15), hybrid mode is on (HR 110 bit 10), HR 103 isn't 0 and the surplus is over 100 W; or AC couple is engaged; or HR 17 bit 0 is set. | HMI trace |
| IR 27 | Ptouser | Import power | Power drawn from the grid. 0 while exporting. **12000XP:** With a generator on the AC input (IR 77 bit 0), this is the generator's power. | HMI trace |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 26 and 27 there are [the two legs of the signed grid power](GB-IR026_041-powers.md).
- **1 W per count, unsigned, on every model.** Import and export never show together: one of the two reads 0.
- **The names read backwards:** `Ptogrid` = export (inverter → grid), `Ptouser` = import (grid → house). IR 26, the lower
  number, is export, but the HMI lists `Pimport` first.
- **Export (IR 26) is gated on the 12000XP and 6000XP** and reads 0 with the default settings. It needs feed-in enabled (HR 21
  bit 15, HR 110 bit 10, HR 103 non-zero, surplus over 100 W), or AC couple engaged, or HR 17 bit 0
  ([export writer](#export-writer-and-its-gate)). Only the power calculation's export branch writes it (12000XP `0x08019804`,
  6000XP `0x08012798`).
- **On the 12000XP, IR 27 also carries generator draw** while a generator is on the AC input (IR 77 bit 0 = 1).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 26 | Ptogrid | W | 1 | 0 | yes | low (user override) | yes (area 6, W with outbound arrows) |
| IR 27 | Ptouser | W | 1 | 0 | yes | very high | yes (area 6, W with inbound arrows) |

### Where the data comes from

| reg | served from | shown as |
|---|---|---|
| IR 26 | u32 `0x2000d11c` (0.1 W) ÷ 10, truncated | Data › Grid p1 row 4 right `Pexport:`, 1 dp (`678.9W`); overview area 6, whole W, arrows **toward the pylon**, only when import is 0 |
| IR 27 | u32 `0x2000d118` (0.1 W) ÷ 10, truncated | Data › Grid p1 row 4 left `Pimport:`, 1 dp (`1234.5W`); overview area 6, whole W, arrows **toward the inverter**, whenever non-zero |

- **ARM-computed** grid-direction power ([`docs/22`](../../22-arm-dsp-core-split.md)). IR 27 is the positive part of one
  **signed** bank word (`0x2000ce5c+0x7c`, 0.1 W, filtered).
- **A negative word (export) doesn't feed IR 26 by itself.** With the default settings it only lowers the load figure (IR 170).
  Emulated, not verified on hardware
  ([Load powers](IR153_235-beyond-spec.md#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived)).
- **Generator:** when IR 77 bit 0 = 1 the overview swaps the pylon for the generator icon but still prints `0x2000d118`. There
  is no separate generator-power word on this image (IR 123 is not generator power, see
  [IR121_126](IR121_126-generator.md)).
- **AC-First windows** influence grid routing but are evaluated ARM-side and surfaced separately (IR 126 bit 8). They are
  **not** pushed to the DSP ([`docs/25`](../../25-modbus-register-spaces.md)).

### Why these ratings

| field | basis |
|---|---|
| IR 26 | **low by user override** ([overrides](provenance.md#user-overrides)). **Evidence alone: very high:** HMI `Pexport` + 12000XP manual p.50 (Fig 14.9, `0.0W`) + Modbus PDF p.8. All three say inverter → grid, in W. The manual expects it to read 0 on this off-grid unit |
| IR 27 | **very high:** HMI `Pimport` + 12000XP manual p.50 (Fig 14.9, `0.0W`) + Modbus PDF p.8. All three say grid → inverter, in W |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 26 28` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 26 | Ptogrid | W | 1 | 0 | yes | very high | yes (grid W, VP `503A`) |
| IR 27 | Ptouser | W | 1 | 0 | yes | very high | yes (grid W, VP `503A`) |

### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 26 | u32 `0x20009874` ÷ 10, gated by byte `0x200088ee` | `5039` | Data › Grid (p14) `Pexport`, u16 5.0 digits `W` |
| IR 27 | u32 `0x20009878` ÷ 10, same gate | `5038` | p14 `Pimport`, 5.0 `W` |

Both also feed home-page VPs `503A` (grid power) and `504D`, which are unlabelled 4.1 `kW` fields in our `14_` files (LCD V18).
A physical FAAB-1Bxx panel shows them as whole `W`: `10527W` grid, `0W` house
([photo](provenance.md#18kpv-panel-photo)).

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 26, name | **very high:** LCD `Pexport` + 18kPV manual p.47 (the home page shows grid export power; that is VP `503A`, proven to carry the same value with `trace18k.py`) + Modbus PDF |
| IR 27, name | **very high:** LCD `Pimport` + 18kPV manual p.47 (grid import power, same VP) + Modbus PDF |
| both, unit | **very high:** LCD Data › Grid `W`, 0 dp + 18kPV manual p.30 home figure `2W` beside the pylon + Modbus PDF 1 W. Our LCD files format the home field as `kW`, but the panel photo's `10527W` settles it as whole watts |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 26 | Ptogrid | W | 1 | 0 | yes | low (user override) | yes (area 8 (grid/generator), page 7; LCD traced) |
| IR 27 | Ptouser | W | 1 | 0 | yes | very high | yes (area 8 (grid/generator), page 7; LCD traced) |

### Where each register lives (6000XP)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| IR 26 | Ptogrid | u32 `0x20006b6c` ÷ 10 | p.38 LCD area 8 `Grid Power` (one value for both directions; IR 26 and IR 27 both feed it) |
| IR 27 | Ptouser | u32 `0x20006b68` ÷ 10 | as IR 26 |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| IR 26 | Ptogrid | area 8 (grid/generator) page 7 of 9; seeding `0x20006b6c` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); IR 27 feeds the same page; each lights its own flow icon |
| IR 27 | Ptouser | area 8 (grid/generator) page 7 of 9; seeding `0x20006b68` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); IR 26 feeds the same page; each lights its own flow icon |

### Why these ratings (6000XP)

IR 26 is **low by user override** ([overrides](provenance.md#user-overrides)). On the evidence alone, both are **very high** through ARM-parity rule A, kind 3: the same DSP frames through both images' state classifier and power
calculation give the same served value, so the 12000XP's rating carries over
([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). The LCD trace and the 6000XP manual p.38
(`Grid Power`) agree.

| field | parity runs |
|---|---|
| IR 26 | same in 70/70 runs, non-zero in 13, with the same feed-in settings on both images: HR 21 b15 FeedInGridEn, HR 110 b10 hybrid mode, HR 103 MaxBackFlow (`tools/parity6k.py power --settings export`) |
| IR 27 | same in 70/70 runs, non-zero in 21 (`tools/parity6k.py power`), and in 70/70 with `--settings export`. Each image is given its own DSP's tag-0 version byte ([docs/56 §4.3](../../56-6000xp-dsp-ingest-vs-12000xp.md#43-the-dsp-version-byte-picks-the-6000xps-grid-power-source-2026-12)) |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 26 | Ptogrid | W | 1 | 0 | no | medium | no |
| IR 27 | Ptouser | W | 1 | 0 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 26 | `0x2000d572` u8, `0x2000e840` u32 |
| IR 27 | `0x2000d572` u8, `0x2000e844` u32 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 26, IR 27 | **medium:** its word adds up to 0.1 kWh in the matching export/import energy counter, which gives the unit. Which way is export rests on the Modbus PDF |

## Evidence

### Labels by source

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

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 26 (`0x0801e640`) = `u32 [0x2000d0e4+0x38]` (`0x2000d11c`) `udiv 10`; case 27 = `[+0x34]` (`0x2000d118`) `udiv 10`.
- **HMI end:** Grid-tab rows `Pimport:` ← `0x2000d118`, `Pexport:` ← `0x2000d11c`, raw, fmt 3 (0.1 W). Overview `sub_0800b51c` loads `[+0x34]` (import) and falls back to `[+0x38]` (export) only if import is 0, prints digits 5..1 + `W` (whole W), and picks the arrow direction from which one is shown.
- **Render check** (seeds re-applied at draw entry): `d118=12345`, `d11c=6789` → Data tab `Pimport: 1234.5W`, `Pexport: 678.9W`; overview `1234W` with inbound arrows; with `d118=0` the overview shows `678W` with outbound arrows.

### Export writer and its gate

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
- **Real 12000XP:** the [dongle captures](provenance.md#real-unit-dongle-captures) read IR 26, 36 and 56-57 = 0 with
  IR 58-59 = 6323 (632.3 kWh imported). That unit has no PV, so it had little to export.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Load-power derivation (factory oracle):** `test_load_power_derivation` in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) seeds the signed safety-CPU bank words and checks IR 27 (positive grid word) and IR 26 (0 for a negative one) on-grid and off-grid.
- **IR 26 / IR 27 (Ptogrid/Ptouser):** ARM-computed, scaled on serve (T07) — [`test_telemetry.py`](../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../tests/telemetry_contract.py) confirm `IR = (uint16_t)(internal_0.1W / 10)`. Host [`test_telemetry.c`](../../../tests/test_telemetry.c).

## History

- 2026-12, [user override](provenance.md#user-overrides): IR 26 on the 12000XP and 6000XP went from very high to low.
- 2026-12: IR 26 and IR 27 on the 6000XP raised from high to very high by ARM-parity rule A. The 6000XP manual's one
  `Grid Power` value was first taken as import only, until the LCD trace showed both registers feed it.
- 2026-12: IR 26's writer on the 12000XP was called unidentified, because every emulated case read 0.
  `tools/parity6k.py --settings export` found it ([export writer](#export-writer-and-its-gate)).
- 18kPV unit raised from high to very high, once the panel photo showed whole watts where our LCD files say `kW`.
