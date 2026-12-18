# HR 20 — PVInputModel

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | range | note |
|---|---|---|---|
| HR 20 | PVInputModel | 0, 3, 4 on the 12000XP (PDF: 0-4; 0-7 for 12K hybrid) | PV routing / parallel config |

PDF: 0 no PV, 1 PV1, 2 PV2, 3 two parallel PV, 4 two separate PV (18kPV extends 0-7). **12000XP (traced):** 0 `DC source input`, 3 `Same for 2 MPPTs`, 4 `PV1,PV2,independent` (default); 1/2 render `NULL` and are reset to 4 at boot — see Provenance.

## Side-effects of writing

**A DSP-relevant configuration value** — persisted to config flash and pushed to
the DSP as part of the full config snapshot over USART3
([`docs/08`](../../08-arm-dsp-config-protocol.md)/[`docs/10`](../../10-dsp-config-field-map.md),
[`docs/wiring/ARM-USART3`](../../wiring/ARM-USART3-DSP/README.md)). Tells the power stage how the
PV inputs are wired. **Open:** its exact offset in the DSP config block.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 20 | PVInputModel | PV input mode (0 DC source input, 3 both MPPTs on one string, 4 two independent strings) | enum | 1 | 0 | yes | high | no | conflict (values: the LCD lists 0 `No PV panel`, 1-3 `PV1/PV2/PV3 only`, 4-6 pairs `independent`, 7 `PV1,PV2,PV3 independent`; the PDF gives 0 DC source, 3 one string, 4 two strings; writes 0-7) | HMI trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| PVInputModel (HR 20) | name | `PVInputModel` (protocol p.14) | `PV Input Mode:` Settings › Common p1/2 | `PV Input Mode` (p.53, Fig 14.17; also §9 p.37/p.39, Monitor Center p.66) | high (PDF name differs in wording) |
|  | value table | 0 no PV · 1 PV1 · 2 PV2 · 3 two parallel PV · 4 two separate PV; 12K hybrid 0-7 (p.14) | rendered: **0** `DC source input` · **1** `NULL` · **2** `NULL` (table-traced, not rendered) · **3** `Same for 2 MPPTs` · **4** `PV1,PV2,independent`. The HMI table has 5 entries; no text for 5-7 | `DC source input` \| `Two MPPT connect to same string` \| `Two MPPT connect to different strings` (p.53) — three options, matching HMI 0 / 3 / 4 | high for 0, 3, 4; low for 1, 2, 5-7 (PDF only; not usable on the 12000XP) |
|  | default | — | firmware default 4 (`sub_0801319a`) | `Two MPPT connect to different strings` underlined (p.53) = 4 | high |
|  | range held | 0-4 (0-7 hybrid) | boot sanitiser `sub_08013808` replaces any value other than 0, 3, 4 with **4**; the factory write path accepts up to 7 (black-box T04: 3 accepted, 8 rejected) | three options | high |

### Trace evidence

- **Modbus end:** holding getter case 20 reads the byte `0x2000c874` (= `0x2000c85c+0x18`), raw.
- **HMI end:** Common p1 field `sub_0800823a` reads `[0x2000c85c+0x18]` and picks the option string from table `0x0802acc0` (20-char entries, 5 values); the edit callback `sub_080081b8` writes the same byte and marks the settings dirty.
- **Render check:** seeded `0x2000c874` = 0 → `DC source input`, 1 → `NULL`, 3 → `Same for 2 MPPTs`, 4 → `PV1,PV2,independent` (Common p1).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 20 21`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 20 | byte `0x20008904` | `5104` low byte | Basic (p19, p54) `PV input` drop-down: icon list values 0-7 → icons 50-57; also shown on p27, p46, p55 |

**On the 18kPV, HR 20 picks which of the three PV inputs are in use.**

| value | LCD option |
|---|---|
| 0 | No PV panel |
| 1 | PV1 only |
| 2 | PV2 only |
| 3 | PV3 only |
| 4 | PV1,PV2 independent |
| 5 | PV1,PV3 independent |
| 6 | PV2,PV3 independent |
| 7 | PV1,PV2,PV3 independent |

Writes accept exactly 0-7. The PDF's 12000XP-style values (0 DC source, 3 both MPPTs on one string, 4 two independent strings) don't fit this list: 3 would mean "PV3 only" here. The manual doesn't list the options, so this stays a conflict until the setting is checked on a real unit.

### Terminology / discrepancies

- **Value 0:** the PDF says "no PV plugged in"; the HMI and manual call it `DC source input` (the manual adds that it caps the MPPT at 120 V during startup). Same code, very different wording: use the HMI/manual meaning on the 12000XP.
- Value 3: PDF "two parallel PV" = HMI `Same for 2 MPPTs` = manual "Two MPPT connect to same string" (§9 also says "PV1 and PV2 parallel").
- Value 4: PDF "two separate PV" = HMI `PV1,PV2,independent` = manual "Two MPPT connect to different strings".
- Values 1/2 show as `NULL` on the panel and are rewritten to 4 at boot. The 12K-hybrid 0-7 list does not apply to the 12000XP.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **DSP config-push (T10/T25):** HR 20 is pushed to the ARM→DSP config frame, **block 0 @0x28** (direct, → DSP `0xAD8D`). Routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`); exact encoding locked in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md) and [block-00](../ARM-USART3-DSP/block-00-output-priority.md).

- **Write validation (T04):** [`test_settings_validate.py`](../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../tests/settings_contract.py) — in-range `3` accepted, `8` (> max 7) rejected with Modbus exception 3; host [`test_settings_validate.c`](../../../tests/test_settings_validate.c).
- **Flash persistence (T03):** HR 20 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).
