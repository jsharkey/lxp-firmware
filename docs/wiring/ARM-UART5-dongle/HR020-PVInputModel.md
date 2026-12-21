# HR 20 — PVInputModel

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | range | note |
|---|---|---|---|
| HR 20 | PVInputModel | 0, 3, 4 on the 12000XP (Modbus PDF: 0-4; 0-7 for 12K hybrid) | PV routing / parallel config |

Modbus PDF: 0 no PV, 1 PV1, 2 PV2, 3 two parallel PV, 4 two separate PV (18kPV extends 0-7). **12000XP (traced):** 0 `DC source input`, 3 `Same for 2 MPPTs`, 4 `PV1,PV2,independent` (default); 1/2 render `NULL` and are reset to 4 at boot — see Provenance.

## Side-effects of writing

**A DSP-relevant configuration value** — persisted to config flash and pushed to
the DSP as part of the full config snapshot over USART3
([`docs/08`](../../08-arm-dsp-config-protocol.md)/[`docs/10`](../../10-dsp-config-field-map.md),
[`docs/wiring/ARM-USART3`](../../wiring/ARM-USART3-DSP/README.md)). Tells the power stage how the
PV inputs are wired. **Open:** its exact offset in the DSP config block.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 20 | PVInputModel | PV input mode (0 DC source input, 3 both MPPTs on one string, 4 two independent strings) | enum | 1 | 0 | yes | high (HMI `PV Input Mode:` 0/3/4 + 12000XP manual p.53 three options; name also Modbus PDF, but its value-0 meaning differs, so no boost) | no | medium (values 0-7 **medium**: LCD option icons 50-57 = the Modbus PDF's "For 12KHybrid" list, but the 18kPV manual figure shows the drop-down closed and the text lists no options; name alone very high: LCD Advanced › `PV input` + 18kPV manual p.50 Advanced figure + Modbus PDF; writes 0-7) | yes | very high (LCD trace: setting 02, PV area: value 0 shows `dc`, 3 shows `P`, 4 shows `S` (1, 2, 5, 6 show nothing); 0/3/4 are the Modbus PDF's DC source / one string on both MPPTs / two independent strings, and S/P are the manual's (its default S = 4, which the [factory restore](provenance.md#6000xp-factory-restore-defaults) trace confirms: `All to Default` writes 4; the blank-store code default is 0 = `dc`); value 0 `dc` also in Lux SNA-US 6000 manual p.27 setting 2 (`dc`: DC source input), which the EG4 manual omits, so every offered value has LCD + manual + Modbus PDF; 6000XP manual p.40 setting 2 `PV Input Mode`: S (two independent strings) / P (one string for both MPPTs), default S; the code values are not given; served from byte `0x200063c4` raw; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 0-4: the LCD's `dc`/`P`/`S` (0, 3, 4) and 1-2, which it shows as blank) | HMI trace | — | — | — |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| HR 20 PVInputModel | How the PV inputs are wired, sent to the DSP. 12000XP and 6000XP: 0 DC source input, 3 both MPPTs on one string, 4 two independent strings (the manuals' default); 1-2 have no label (12000XP resets them to 4 at boot). 18kPV: the three-input 0-7 list (0 no PV … 7 all three independent). | adds: the per-model value tables. The 6000XP v1.6.3 code list agrees with the LCD trace |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| PVInputModel (HR 20) | name | `PVInputModel` (Modbus PDF p.14) | `PV Input Mode:` Settings › Common p1/2 | `PV Input Mode` (p.53, Fig 14.17; also §9 p.37/p.39, Monitor Center p.66) | very high (HMI + 12000XP manual + Modbus PDF agree; wording differs, see Terminology) |
|  | value table | 0 no PV · 1 PV1 · 2 PV2 · 3 two parallel PV · 4 two separate PV; 12K hybrid 0-7 (Modbus PDF p.14) | rendered: **0** `DC source input` · **1** `NULL` · **2** `NULL` (table-traced, not rendered) · **3** `Same for 2 MPPTs` · **4** `PV1,PV2,independent`. The HMI table has 5 entries; no text for 5-7 | `DC source input` \| `Two MPPT connect to same string` \| `Two MPPT connect to different strings` (p.53) — three options, matching HMI 0 / 3 / 4 | 3, 4: very high (HMI + 12000XP manual + Modbus PDF); 0: high (HMI + 12000XP manual; the Modbus PDF's "no PV" differs in meaning); 1, 2, 5-7: low (Modbus PDF only; not usable on the 12000XP) |
|  | default | — | firmware default 4 (`sub_0801319a`) | `Two MPPT connect to different strings` underlined (p.53) = 4 | high (HMI + 12000XP manual; Modbus PDF silent) |
|  | range held | 0-4 (0-7 hybrid) | boot sanitiser `sub_08013808` replaces any value other than 0, 3, 4 with **4**; the factory write path accepts up to 7 (black-box T04: 3 accepted, 8 rejected) | three options | high (HMI + 12000XP manual) |

### Trace evidence

- **Modbus end:** holding getter case 20 reads the byte `0x2000c874` (= `0x2000c85c+0x18`), raw.
- **HMI end:** Common p1 field `sub_0800823a` reads `[0x2000c85c+0x18]` and picks the option string from table `0x0802acc0` (20-char entries, 5 values); the edit callback `sub_080081b8` writes the same byte and marks the settings dirty.
- **Render check:** seeded `0x2000c874` = 0 → `DC source input`, 1 → `NULL`, 3 → `Same for 2 MPPTs`, 4 → `PV1,PV2,independent` (Common p1).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 20 21`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 20 | byte `0x20008904` | `5104` low byte | Advanced (p19, p54) `PV input` drop-down: icon list values 0-7 → icons 50-57; also shown on p27, p46, p55 |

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

Writes accept exactly 0-7. **This matches the Modbus PDF:** besides the 12000XP's 0-4 list, the HR 20 row gives a separate list "for 12KHybrid", which is the same 0-7 enumeration as the LCD. So the 18kPV uses the 12K-hybrid list. I first rated this a conflict by comparing against the summary row's 12000XP wording only.

**18kPV manual:** the Advanced-settings figure (18kPV manual p.50) is LCD p19 and shows the `PV input` drop-down, so the name is LCD + manual + Modbus PDF = **very high**. The option texts above come from the LCD icons only. The manual's text never lists them (searched PV input, independent, PV1/PV2/PV3, No PV; the *LCD Menu Map* is a QR code). So the value table is **medium** (LCD + Modbus PDF). Since the values are what a downstream enum needs, the summary row is rated on them (medium, so untraced on 18kPV) and gives the name rating alongside.

### Terminology / discrepancies

- **Value 0:** the Modbus PDF says "no PV plugged in"; the 12000XP HMI and manual call it `DC source input` (the 12000XP manual adds that it caps the MPPT at 120 V during startup). Same code, very different wording: use the HMI/manual meaning on the 12000XP.
- Value 3: Modbus PDF "two parallel PV" = HMI `Same for 2 MPPTs` = 12000XP manual "Two MPPT connect to same string" (§9 also says "PV1 and PV2 parallel").
- Value 4: Modbus PDF "two separate PV" = HMI `PV1,PV2,independent` = 12000XP manual "Two MPPT connect to different strings".
- Values 1/2 show as `NULL` on the panel and are rewritten to 4 at boot. The 12K-hybrid 0-7 list does not apply to the 12000XP.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **DSP config-push (T10/T25):** HR 20 is pushed to the ARM→DSP config frame, **block 0 @0x28** (direct, → DSP `0xAD8D`). Routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`); exact encoding locked in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md) and [block-00](../ARM-USART3-DSP/block-00-output-priority.md).

- **Write validation (T04):** [`test_settings_validate.py`](../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../tests/settings_contract.py) — in-range `3` accepted, `8` (> max 7) rejected with Modbus exception 3; host [`test_settings_validate.c`](../../../tests/test_settings_validate.c).
- **Flash persistence (T03):** HR 20 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 20 | PVInputModel | byte `0x200063c4` raw | `4` | p.40 setting 2 `PV Input Mode`: S (two independent strings) / P (one string for both MPPTs), default S; the code values are not given |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 20 | PVInputModel | setting 02, PV area: value 0 shows `dc`, 3 shows `P`, 4 shows `S` (1, 2, 5, 6 show nothing); 0/3/4 are the Modbus PDF's DC source / one string on both MPPTs / two independent strings, and S/P are the manual's (its default S = 4, which the [factory restore](provenance.md#6000xp-factory-restore-defaults) trace confirms: `All to Default` writes 4; the blank-store code default is 0 = `dc`); value 0 rests on the LCD and Modbus PDF only |
