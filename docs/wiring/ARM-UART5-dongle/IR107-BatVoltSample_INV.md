# IR 107 — BatVoltSample_INV

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 107 | BatVoltSample_INV | Battery voltage (inverter) | Battery voltage as the inverter measures it, not the BMS. **12000XP:** Lead-acid: Vbat (IR 4) shows the same value. | HMI trace |

## Behavior

- **The same 0.1 V value on every model.** It is the inverter's own measurement of pack voltage, not the
  BMS-reported one.
- **On lead-acid systems [IR 4 Vbat](IR004-Vbat.md) serves the same value** (12000XP trace).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 107 | BatVoltSample_INV | V | 0.1 | 1 | yes | very high | no |

- **Served from:** the USART2 bank word `0x2000ce66` (`BANK+0x0a`) ÷ 10. The safety CPU relays its battery-voltage
  sample there ([`docs/33`](../../33-usart2-telemetry-bank.md)). The bank word is in **0.01 V**, so the register is
  not a verbatim copy of it.
- **Shown as:** `Vbat_Inv:`, Data › Battery p1 row 3 left, 0.1 V, 1 dp (`53.2V`). Not on the overview screen.

### Why these ratings

| field | basis |
|---|---|
| IR 107 | **very high, name and unit:** HMI `Vbat_Inv` in 0.1 V + 12000XP manual p.49 (Fig 14.7, `0.0V`) + Modbus PDF p.11 (0.1 V, no range printed) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 107 108` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 107 | BatVoltSample_INV | V | 0.1 | 1 | yes | very high | no |

- **Served from:** u16 `0x200099de`; VP `5011` carries the same value (same-RAM proven).
- **Shown as:** Data › Battery (p13) `Vbat_Inv`, u16 3.1 digits, `V`.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 107 | **Name, very high:** LCD `Vbat_Inv` + the Data › Battery figure of the [older manual revisions](provenance.md#older-18kpv-manual-revisions) (v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57), which has the label in the same place as LCD p13 + Modbus PDF.<br>**Unit, very high:** LCD 0.1 V, 1 dp + [LCD Menu Map](provenance.md#the-18kpv-lcd-menu-map) p.14 glossary (`Vbat_Inv`, in V; linked from the 18kPV manual's p.52 QR code, so it counts as part of the manual) + Modbus PDF 0.1 V |

The current 18kPV manual is silent: it has no Data pages (its §9.2 LCD chapter, pp.46-52, shows only the home screen and
the settings pages; searched also for "sampl", "battery voltage", "Vbat"). The older revisions' figure shows no value, and
no revision's text describes this sample.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 107 | BatVoltSample_INV | V | 0.1 | 1 | no | very high | no |

- **Served from:** u16 `0x20006a80` ÷ 10.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`), and the 6000XP manual v1.7.3 is silent.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 107 | **very high** by [rule A](provenance.md#6000xp-lift-rules-owner-decision-2026-12), kind 1, which carries the 12000XP's rating over: both `0x49` tag parsers store it from tag 1 `+0x15` (BE16) and both getters apply the same transform (`tools/tag49_map.py`; [docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). On its own, only the Modbus PDF names it |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 107 | BatVoltSample_INV | V | 0.1 | 1 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 107 | `0x2000e9f0` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 107 | **medium:** the firmware compares it with the battery voltage limits HR 194, 195, 213, 222 and 223, so it is on their 0.1 V scale |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 107 BatVoltSample_INV | Modbus PDF p.11 | `BatVoltSample_INV` | battery voltage as the inverter samples it, 0.1 V |
|  | 12000XP HMI | `Vbat_Inv:` Data › Battery p1 | shown at 0.1 V, 1 dp |
|  | 12000XP manual p.49 (Fig 14.7) | `Vbat_Inv` | the inverter's own battery-voltage sample |
|  | 18kPV LCD | `Vbat_Inv` Data › Battery (p13) | 0.1 V, 1 dp |
|  | 18kPV manual v2.4.2 p.76 (Data › Battery figure); LCD Menu Map p.14 | `Vbat_Inv` | battery voltage in V, from the inverter's sampling (as opposed to the BMS reading) |
|  | Monitor Center Overview p.12 (Data › Chart, Internal Sample 1) | `Vbat_Inv(V)` | a battery voltage sample taken after the boost stage |

| field | our description vs the Monitor Center |
|---|---|
| IR 107 BatVoltSample_INV | corrects: its "after boost" doesn't fit — the same sample doubles as IR 4 Vbat on lead-acid, i.e. a pack-side voltage; adds: scale and source |

### Trace evidence (12000XP)

- **Modbus end:** `sub_0801deec` case 107 (`0x0801e964`) = `ldrh [0x2000ce66]` (USART2 bank `0x2000ce5c + 0x0a`), `sdiv #10` (probe `0x1234 → 0x01d2`). The bank word is written by the tag-1 parser `sub_08025ab8` (`0x08025bae`, a BE16 read of the frame).
- **HMI end:** Battery-tab filler `sub_0800ded2` (`0x0800df02`-`0x0800df0c`) loads the same halfword and multiplies by `0xcccd >> 19` (= ÷ 10) into row `Vbat_Inv:` (fmt 0 = 0.1 V).
- **Render check** (seeded at draw entry): `0x2000ce66 = 5321` → `Vbat_Inv: 53.2V`. **Black-box serve:** factory image, USART2 fake bank `+0x0a = 530` → IR 107 = 53
  (Vpv1, which is served verbatim, read back unchanged in the same run).

### Names and terminology

- The Modbus PDF's `BatVoltSample_INV` and the `Vbat_Inv` of the HMI, the LCD and the 12000XP manual are the same quantity.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Bank → IR serve (T07b):** [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY["batv_inv"]` = bank `+0x0a` → IR 107, **asserted at scale 0.1 (bank 0.01 V served ÷10, the factory's transform; corrected 2026-12)**. Our firmware's serve (`src/safety/safety_cpu.c`) is checked by [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_safety_cpu_telemetry_reaches_modbus`; the factory getter validates the same offset in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) when run on a ceaa-07xx image. The tag-1 wire path (frame `+0x15` → bank `+0x0a`) is documented in [`docs/33`](../../33-usart2-telemetry-bank.md).

## History

- 2026-12: the bank word was found to be 0.01 V, served ÷ 10. [`docs/33`](../../33-usart2-telemetry-bank.md) had listed
  bank `+0x0a` as 0.1 V, the contract [`tests/arm_sim_contract.py`](../../../tests/arm_sim_contract.py) expected it served
  verbatim, and our firmware (`src/safety/safety_cpu.c`) served it verbatim, 10× the factory value. The factory run of
  `test_safety_cpu_telemetry_reaches_modbus` failed on it (raw 530 → IR 107 = 53). All three were fixed, and the test
  passes on both images.
- 2026-12: 18kPV raised from medium to very high: the name once the older manual revisions' figure counted, the unit once
  the LCD Menu Map glossary did.
- 2026-12: 6000XP raised from low (Modbus PDF only) to very high by the ARM-parity rule.
