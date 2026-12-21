# IR 26-27 — Ptogrid / Ptouser

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | note |
|---|---|---|---|---|
| IR 26 | Ptogrid | 1 W | 0-65535 | export power to grid |
| IR 27 | Ptouser | 1 W | 0-65535 | import power from grid |

## Where the data comes from

**ARM-computed** grid-direction power ([`docs/22`](../../22-arm-dsp-core-split.md)).
The AC-First time-window decision influences grid routing but is evaluated
ARM-side and surfaced separately (IR 126 bit 8) — it is **not** pushed to the DSP
([`docs/25`](../../25-modbus-register-spaces.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 26 | Ptogrid | Export power to grid (HMI `Pexport`) | W | 1 | 0 | yes | very high (HMI `Pexport` 1 W + 12000XP manual p.50 + Modbus PDF p.8) | yes | very high (name: LCD `Pexport` + 18kPV manual p.47 home-screen grid export power + Modbus PDF; unit: LCD Data `W` 0 dp + the panel photo's home grid power `10527W` + 18kPV manual p.30 home figure `2W` + Modbus PDF 1 W; resolved by a photo of a physical unit, see 18kPV) | yes | very high (ARM-parity rule A, kind 3: with the same feed-in settings on both (HR 21 b15 FeedInGridEn, HR 110 b10 hybrid mode, HR 103 MaxBackFlow), the same DSP frames through both images' state classifier and power calculation give the same served value in 70/70 runs, non-zero in 13 (`tools/parity6k.py power --settings export`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: high (LCD trace: area 8 (grid/generator) page 7 of 9; seeding `0x20006b6c` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); IR 27 feeds the same page; each lights its own flow icon; 6000XP manual p.38 LCD area 8 (grid/generator cycle) `Grid Power`, one reading for both directions; served from u32 `0x20006b6c` ÷ 10; `tools/seg6k.py`) | HMI trace | yes (area 6, W with outbound arrows) | yes (grid W, VP `503A`) | yes (area 8 (grid/generator), page 7; LCD traced) |
| IR 27 | Ptouser | Import power from grid (HMI `Pimport`) | W | 1 | 0 | yes | very high (HMI `Pimport` 1 W + 12000XP manual p.50 + Modbus PDF p.8) | yes | very high (name: LCD `Pimport` + 18kPV manual p.47 home-screen grid import power + Modbus PDF; unit: LCD Data `W` 0 dp + the panel photo's home grid power `10527W` + 18kPV manual p.30 home figure `2W` + Modbus PDF 1 W; resolved by a photo of a physical unit, see 18kPV) | yes | very high (ARM-parity rule A, kind 3: the same DSP frames, each image given its own DSP's tag-0 version byte (docs/56 §4.3), through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 21 (`tools/parity6k.py power`), and in 70/70 with `--settings export`; the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#43-the-dsp-version-byte-picks-the-6000xps-grid-power-source-2026-12))); was: high (LCD trace: area 8 (grid/generator) page 7 of 9; seeding `0x20006b68` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); IR 26 feeds the same page; each lights its own flow icon; 6000XP manual p.38 LCD area 8 (grid/generator cycle) `Grid Power` (one value; taken as import, the 6000XP is off-grid/non-export); served from u32 `0x20006b68` ÷ 10; `tools/seg6k.py`) | HMI trace | yes (area 6, W with inbound arrows) | yes (grid W, VP `503A`) | yes (area 8 (grid/generator), page 7; LCD traced) |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| IR 26 Ptogrid | Power exported to the grid, 1 W per count, 0 dp, unsigned (internal 0.1 W ÷ 10, truncated). It is written only by the power calculation's export branch (12000XP `0x08019804`, 6000XP `0x08012798`): the surplus is served when HR 21 bit 15 FeedInGridEn and HR 110 bit 10 (hybrid mode) are both set, HR 103 is non-zero and the surplus exceeds 100 W, or while AC couple is engaged (IR 77 bit 2), or with HR 17 bit 0 set. With none of those it reads 0, as in every earlier emulated case (see Trace evidence). Import and export never show together. | adds: the 1 W scale and the 12000XP's always-0 export |
| IR 27 Ptouser | Power imported from the grid, 1 W per count, 0 dp, unsigned; on the 12000XP the positive half of one signed grid-power word. With a generator on the AC input (IR 77 bit 0 = 1) the 12000XP reports generator draw here too. | adds: the 1 W scale, and that the 12000XP reports generator draw here too |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Ptogrid (IR 26) | name / direction | `Ptogrid`, export power to grid (Modbus PDF p.8) | `Pexport:` Data › Grid p1 row 4 (right); overview area (6) power, drawn with arrows **toward the pylon**, shown only when import is 0 | `Pexport` power from inverter to grid; expected 0 on this off-grid unit (12000XP manual p.50, Fig 14.9) | very high — all three say inverter → grid |
|  | unit / scale | W, 0-65535 | RAM 0.1 W (u32); Data tab 1 dp (`678.9W`); overview whole W (`678W`, truncated); register ÷10 → 1 W | W (12000XP manual Fig 14.9 `0.0W`) | very high |
| Ptouser (IR 27) | name / direction | `Ptouser`, import power from grid (Modbus PDF p.8) | `Pimport:` Data › Grid p1 row 4 (left); overview area (6) power with arrows **toward the inverter** (priority: shown whenever non-zero) | `Pimport` power from grid to inverter (12000XP manual p.50, Fig 14.9) | very high — all three say grid → inverter |
|  | unit / scale | W | RAM 0.1 W; Data tab 1 dp (`1234.5W`); overview `1234W`; register ÷10 | W (12000XP manual Fig 14.9 `0.0W`) | very high |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 26 (`0x0801e640`) = `u32 [0x2000d0e4+0x38]` (`0x2000d11c`) `udiv 10`; case 27 = `[+0x34]` (`0x2000d118`) `udiv 10`.
- **Export writer (2026-12):** `sub_08018d44` stores the slot at `0x0801a39e` (f2uiz of stack float `sp+0x6c`, so negatives serve 0). That float is set only at `0x08019800` (HR 17 bit 0, i.e. `0x2000c876` bit 0, or `0x2000d0e4+0xa1` ≠ 0) and `0x08019834` (HR 21 bit 15 and HR 110 bit 10, both in u32 `0x2000c86f` mask `0x04008000`, with HR 103 `0x2000c8f8` ≠ 0 and the surplus over 1000 × 0.1 W; or IR 77 bit 2, AC couple). The 6000XP's power calculation `sub_08011dd8` has the same branch at `0x08012780`-`0x080127c8` with the same settings offsets (block `0x200063ac`). Dynamic: `tools/parity6k.py power|energy N --settings export` sets those HRs on both images (read back through each HR getter) and IR 26, 36, 56 move and agree.
- **HMI end:** Grid-tab rows `Pimport:` ← `0x2000d118`, `Pexport:` ← `0x2000d11c`, raw, fmt 3 (0.1 W). Overview `sub_0800b51c` loads `[+0x34]` (import) and falls back to `[+0x38]` (export) only if import is 0, prints digits 5..1 + `W` (whole W), and picks the arrow direction from which one is shown.
- **Generator case:** when IR 77 bit 0 = 1 the overview swaps the pylon for the generator icon but still prints `0x2000d118` — i.e. power drawn from the generator is reported in the same word as grid import (IR 27); there is no separate generator-power word on this image (IR 123 is not generator power, see [IR121_126](IR121_126-generator.md)).
- **Render check** (seeds re-applied at draw entry): `d118=12345`, `d11c=6789` → Data tab `Pimport: 1234.5W`, `Pexport: 678.9W`; overview `1234W` with inbound arrows; with `d118=0` the overview shows `678W` with outbound arrows.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 26 28`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 26 | u32 `0x20009874` (÷10; gated by byte `0x200088ee`) | `5039` | Data › Grid (p14) `Pexport`, u16 5.0 digits `W` |
| IR 27 | u32 `0x20009878` (÷10; same gate) | `5038` | p14 `Pimport`, 5.0 `W` |

Both also feed home-page VPs `503A` (grid power) and `504D`, which are unlabelled 4.1 `kW` fields in our `14_` files. The panel photo shows them as whole `W` (`10527W` grid, `0W` house).

**18kPV rating.** *Name:* the 18kPV manual's home-screen text (18kPV manual p.47) says the home page
shows grid import/export power; on this LCD that is VP `503A`, proven to carry the same value as
IR 26 and IR 27 (`trace18k.py`: `503A = reg` for each), and Data › Grid labels the two `Pexport` /
`Pimport`. LCD + 18kPV manual + Modbus PDF agree on meaning and direction: **very high**. *Unit:* the
18kPV manual's home-screen figure (18kPV manual p.30) shows the grid power beside the pylon as `2W`,
whole watts, agreeing with Data › Grid (`W`, 0 dp) and the Modbus PDF's 1 W: **very high** (was high,
because our V18 LCD files format the home field, VP `503A`, as `kW` 1 dp). A photo of the home page on
a physical unit running FAAB-1Bxx ([provenance.md](provenance.md#18kpv-panel-photo)) shows that field as
`10527W`, whole watts. That settles it, and it also happens to match the Modbus PDF's 1 W.

### Terminology / discrepancies

- **Four vocabularies, one direction each** (18kPV: LCD `Pexport`/`Pimport`, 18kPV manual "grid import/export power"): Modbus PDF `Ptogrid` = HMI `Pexport` = 12000XP manual "inverter → grid"; Modbus PDF `Ptouser` = HMI `Pimport` = 12000XP manual "grid → inverter". Note the name/order inversion: IR 26 (lower number) is **export**, but on the HMI `Pimport` is listed first. `Ptouser` reads as "power to user" (from the grid to the house), i.e. import.
- The 12000XP manual says export should read 0 on this off-grid inverter. In the factory emulator IR 26 stayed 0 in every case **with the default settings**: IR 27 is the positive part of one **signed** bank word (`0x2000ce5c+0x7c`, 0.1 W, filtered), and a negative word (export) fed neither IR 26 nor anything else. It only lowered the load figure (IR 170). Not verified on hardware. See [Load powers](IR153_235-beyond-spec.md#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived).
  **Correction (2026-12, `tools/parity6k.py --settings export`):** the writer is not unidentified. The slot (`0x2000d11c`, `+0x38`) is stored from a stack float by `sub_08018d44` @`0x0801a39e`, set at `0x08019800`/`0x08019834`. Both stores sit behind the gate above (HR 17 bit 0 or status `+0xa1`; else HR 21 bit 15 + HR 110 bit 10 + HR 103 ≠ 0 + surplus > 1000 × 0.1 W; else IR 77 bit 2), and the default emulator settings meet none of it. With the feed-in settings on, IR 26 moves on both images, and IR 36/56-57 integrate it.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Load-power derivation (factory oracle):** `test_load_power_derivation` in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) seeds the signed safety-CPU bank words and checks IR 27 (positive grid word) and IR 26 (0 for a negative one) on-grid and off-grid.
- **IR 26 / IR 27 (Ptogrid/Ptouser):** ARM-computed, scaled on serve (T07) — [`test_telemetry.py`](../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../tests/telemetry_contract.py) confirm `IR = (uint16_t)(internal_0.1W / 10)`. Host [`test_telemetry.c`](../../../tests/test_telemetry.c).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 26 | Ptogrid | u32 `0x20006b6c` ÷ 10 | — | p.38 LCD area 8 `Grid Power` (one value; the LCD trace below shows IR 26 and IR 27 both feed it) |
| IR 27 | Ptouser | u32 `0x20006b68` ÷ 10 | — | p.38 LCD area 8 (grid/generator cycle) `Grid Power` (one value; taken as import, the 6000XP is off-grid/non-export) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| IR 26 | Ptogrid | area 8 (grid/generator) page 7 of 9; seeding `0x20006b6c` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); IR 27 feeds the same page; each lights its own flow icon |
| IR 27 | Ptouser | area 8 (grid/generator) page 7 of 9; seeding `0x20006b68` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); IR 26 feeds the same page; each lights its own flow icon |
