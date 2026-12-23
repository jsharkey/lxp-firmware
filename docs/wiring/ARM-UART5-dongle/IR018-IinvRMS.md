# IR 18 — IinvRMS (inverter current RMS)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 18 | IinvRMS | Inverter output current | Inverter output current, RMS. Which point of the circuit it measures isn't traced. **12000XP:** Moves in steps of 0.1 A. **18kPV:** Its source isn't traced. **6000XP:** Moves in steps of 0.1 A. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 18 there is [the smart port 1 L1 current](GB-IR001_025-voltages-currents.md).
- **0.01 A per count, but 0.1 A real resolution** on the 12000XP and 6000XP: the firmware serves a 0.1 A word × 10, so the
  last digit is always 0. The 18kPV's source isn't traced, so neither is its resolution.
- **On no screen** of any model, and only the Modbus PDF names it. Which point of the circuit it measures isn't traced.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 18 | IinvRMS | A | 0.01 | 2 | no | medium | no |

- **Served from:** u16 `0x2000ce80` (`BANK+0x24` in the USART2 bank, [`docs/33`](../../33-usart2-telemetry-bank.md)) × 10,
  truncated to 16 bits (`smulbb`). The bank word is 0.1 A and the register presents it at the Modbus PDF's 0.01 A.
- **Range:** 0-65535. A bank word above 6553 (655.3 A) would wrap, which isn't a practical concern.
- **Shown as:** nothing. No Data-menu row or overview element reads `0x2000ce80`.

### Why these ratings

| field | basis |
|---|---|
| IR 18 | **medium**, name and unit: firmware trace + Modbus PDF p.8 (`IinvRMS`, 0.01 A). The getter's × 10 (probe `0x1234 → 0xb608`) is consistent with a 0.1 A bank word served at 0.01 A. No HMI row, and the 12000XP manual is silent (searched: inverter current, `Iinv`, RMS, output current) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 6 60` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 18 | IinvRMS | A | 0.01 | 2 | no | low | no |

- **Served from:** u16 `0x200099f6`. What fills it isn't traced.
- **Shown as:** nothing. No LCD VP is filled from it.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 18 | **low:** Modbus PDF only. The 18kPV manual is silent |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 18 | IinvRMS | A | 0.01 | 2 | no | medium | no |

- **Served from:** u16 `0x20006a9c` × 10 (probe `0x1234` → `0xb608`), as on the 12000XP.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`). The 6000XP manual v1.7.3 is silent.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 18 | **medium** by [ARM-parity rule A](provenance.md#6000xp-lift-rules-owner-decision-2026-12), kind 1: both `0x49` tag parsers store it from tag 2 `+0x21` (BE16) and both getters apply the same transform (`tools/tag49_map.py`), so the 12000XP's rating carries over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). On its own the Modbus PDF is the only source |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 18 | IinvRMS | A | 0.01 | 2 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 18 | `0x2000ea08` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 18 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py readings`): the DSP multiplies it by the off-grid voltage to get apparent power in 0.1 VA, which works out only with 0.01 A per count |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 18 IinvRMS | Modbus PDF p.8 | `IinvRMS` | inverter current RMS, 0.01 A |
|  | others | — | silent (no HMI/LCD field on any model; no EG4 or Lux manual entry; no Monitor Center item) |

The Monitor Center is silent on IR 18.

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 18 (`0x0801e5c2`): `ldrh [0x2000ce5c+0x24]` (`0x2000ce80`), `smulbb ×10`.
- **HMI end:** none — `hmi_data_trace.py` lists no row sourced from `0x2000ce80`; not rendered. `tools/ramxref.py 0x2000ce80` finds only the getter, the USART2 tag parser `sub_08025ab8` (writer) and the UART4 meter code `sub_0803cd88` (`0x0803d87a`, compares a value against it and bank `+0x34`/`+0x36` to set a status bit), none of them a display.
## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 18 (IinvRMS):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`iinv`, **served ×10** — the scale is part of the contract), asserted by `test_safety_cpu_telemetry_reaches_modbus`.

## History

- 2026-12: 6000XP raised from low (Modbus PDF only) to medium by ARM-parity rule A.
