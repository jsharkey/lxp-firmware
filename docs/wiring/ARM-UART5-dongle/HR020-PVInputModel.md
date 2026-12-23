# HR 20 — PVInputModel

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 20 | PVInputModel | PV input mode | How the PV inputs are wired. **12000XP:** 0 = DC source input; 3 = both MPPTs on one string; 4 = two separate strings. Any other value becomes 4 at boot. **18kPV:** 0 = No PV; 1 = PV1 only; 2 = PV2 only; 3 = PV3 only; 4 = PV1 and PV2 separate; 5 = PV1 and PV3 separate; 6 = PV2 and PV3 separate; 7 = PV1, PV2 and PV3 separate. **6000XP:** 0 = DC source input; 3 = both MPPTs on one string; 4 = two separate strings. The screen shows other values as blank. **XR 60:** 0 = No PV; 1 = PV1 only; 2 = PV2 only; 3 = PV3 only; 4 = PV1 and PV2 separate; 5 = PV1 and PV3 separate; 6 = PV2 and PV3 separate; 7 = PV1, PV2 and PV3 separate. The names are the Modbus PDF's. No value was seen to change anything. | HMI trace |

## Behavior

- ⚠️ **Not on a GridBOSS.** HR 20 there is the [smart-port mode](GB-HR020-SmartPortMode.md).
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

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 20 | PVInputModel | enum | 1 | 0 | yes | high | HMI 0, 3, 4; Modbus 0-7; kept at boot 0, 3, 4 (4) |

- **Served from:** byte `0x2000c874`, raw.
- **Shown as:** `PV Input Mode:`, Settings › Common p1/2:

  | value | HMI text | 12000XP manual p.53 |
  |---|---|---|
  | 0 | `DC source input` | `DC source input`; caps the MPPT at 120 V during startup |
  | 1, 2 | `NULL` | — |
  | 3 | `Same for 2 MPPTs` | `Two MPPT connect to same string` (§9 also says "PV1 and PV2 parallel") |
  | 4 | `PV1,PV2,independent` | `Two MPPT connect to different strings` (underlined, the default) |

### Writes and side-effects

- **Range:** the write path accepts up to 7 (black-box T04: 3 accepted, 8 rejected). At boot the sanitizer `sub_08013808` replaces
  any value other than 0, 3 or 4 with **4**, so 1, 2 and 5-7 don't last.
- **Default:** 4 (`sub_0801319a`).
- **Side-effects:** persisted to config flash and pushed to the DSP in the full config snapshot over USART3
  ([`docs/08`](../../08-arm-dsp-config-protocol.md), [`docs/10`](../../10-dsp-config-field-map.md),
  [`docs/wiring/ARM-USART3`](../../wiring/ARM-USART3-DSP/README.md)), at block 0 @0x28 ([test](#test-coverage)). It tells the
  power stage how the PV inputs are wired.

### Why these ratings

| field | basis |
|---|---|
| HR 20 | **high:** HMI `PV Input Mode:` 0/3/4 + 12000XP manual p.53 (Fig 14.17) with the same three options. The Modbus PDF agrees on the name, but its value 0 differs, so it gives no boost |
| name | **very high:** HMI + 12000XP manual (p.53; also §9 p.37, p.39; Monitor Center p.66) + Modbus PDF p.14, in different words |
| value 0 | **high:** HMI + 12000XP manual. The Modbus PDF says no PV plugged in, the same code with a very different meaning: use `DC source input` |
| values 3, 4 | **very high:** HMI + 12000XP manual + Modbus PDF ("two parallel PV", "two separate PV") |
| values 1, 2, 5-7 | **low:** Modbus PDF only, and not usable on the 12000XP |
| default, range | **high:** firmware + 12000XP manual. The Modbus PDF gives no default and the range 0-4 |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 20 21` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 20 | PVInputModel | enum | 1 | 0 | no | medium | Modbus 0-7 |

- **Served from:** byte `0x20008904`; same byte as VP `5104` low byte.
- **Shown as:** `PV input` drop-down, Advanced (p19, p54), icon list values 0-7 → icons 50-57. Also shown on p27, p46 and p55. The
  option texts are in the 18kPV column under [Behavior](#behavior).
- **Writes:** exactly 0-7.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 20 | **medium**, for the value list, since that is what a downstream enum needs: the LCD's option icons match the Modbus PDF's "for 12KHybrid" list, but the 18kPV manual never lists the options. Its Advanced figure (p.50) shows the drop-down closed (searched: PV input, independent, PV1/PV2/PV3, No PV). So the field isn't marked traced |
| name | **very high:** LCD Advanced › `PV input` + 18kPV manual p.50 (the figure is LCD p19) + Modbus PDF |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 20 | PVInputModel | enum | 1 | 0 | yes | very high | LCD 0, 3, 4; Modbus 0-4 (4) |

- **Served from:** byte `0x200063c4`, raw.
- **Shown as:** setting 02, PV area (`tools/seg6k.py`):

  | value | LCD | 6000XP manual p.40, setting 2 `PV Input Mode` |
  |---|---|---|
  | 0 | `dc` | — |
  | 3 | `P` | one string for both MPPTs |
  | 4 | `S` | two independent strings (default) |
  | 1, 2, 5, 6 | nothing | — |

- **Writes** (`tools/write6k.py`): 0-4, so also 1-2, which the LCD shows as blank.
- **Default:** `All to Default` writes 4, the manual's `S` ([factory restore](provenance.md#6000xp-factory-restore-defaults)). For
  the blank-store boot see [Conflicts](#conflicts).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 20 | **very high:** every offered value has LCD + manual + Modbus PDF. `P` and `S` are in the 6000XP manual p.40, which gives no code values. `dc` is missing there but is in the Lux SNA-US 6000 manual p.27 setting 2 (DC source input). The Modbus PDF has them as 0 / 3 / 4 |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 20 | PVInputModel | enum | 1 | 0 | no | low | Modbus 0-7 (0) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 20 | `0x2000d588` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 20 | **low:** the list of values is from the Modbus PDF only. Black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): the DSP works out from the voltages which PV inputs are joined, and all eight values gave the same answer. It compares the setting with that answer, but both outcomes are the same |

## Evidence

### Labels by source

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

### Trace evidence (12000XP)

- **Modbus end:** holding getter case 20 reads the byte `0x2000c874` (= `0x2000c85c+0x18`), raw.
- **HMI end:** Common p1 field `sub_0800823a` reads `[0x2000c85c+0x18]` and picks the option string from table `0x0802acc0` (20-char entries, 5 values; no text for 5-7); the edit callback `sub_080081b8` writes the same byte and marks the settings dirty.
- **Render check:** seeded `0x2000c874` = 0 → `DC source input`, 1 → `NULL` (2 → `NULL` read from the table, not rendered), 3 → `Same for 2 MPPTs`, 4 → `PV1,PV2,independent` (Common p1).

### Conflicts

- **6000XP blank-store default:** the emulated read of every register gives 4, while the LCD trace note says a blank store holds
  0 = `dc`. Not resolved. The factory restore writes 4 either way.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **DSP config-push (T10/T25):** HR 20 is pushed to the ARM→DSP config frame, **block 0 @0x28** (direct, → DSP `0xAD8D`). Routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`); exact encoding locked in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md) and [block-00](../ARM-USART3-DSP/block-00-output-priority.md).

- **Write validation (T04):** [`test_settings_validate.py`](../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../tests/settings_contract.py) — in-range `3` accepted, `8` (> max 7) rejected with Modbus exception 3; host [`test_settings_validate.c`](../../../tests/test_settings_validate.c).
- **Flash persistence (T03):** HR 20 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).

## History

- The 18kPV value list was first rated a conflict, by comparing it with the Modbus PDF's 0-4 list only. It matches the PDF's separate
  "for 12KHybrid" list.
- The offset in the DSP config block was open; the config-push test places it at block 0 @0x28.
