# IR 19 — PF (power factor)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 19 | PF | Power factor | Power factor, encoded in two ranges by the Modbus PDF: 0-1000 is x / 1000, and 1000-2000 is (1000 - x) / 1000, taken as the other sign. No screen shows it, and the encoding is untested. **12000XP:** The safety CPU's word, passed on untouched. **18kPV:** Its source isn't traced. **6000XP:** Its source isn't traced. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 19 there is [the smart port 1 L2 current](GB-IR001_025-voltages-currents.md).
- **Decode the two ranges yourself:** 0-1000 is `x/1000`, and above 1000 is `(1000 - x)/1000`, the other sign
  (leading/capacitive). This comes only from the Modbus PDF, and no screen on any model shows PF.
- **Served raw on every model.** The source is traced only on the 12000XP (the safety CPU).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 19 | PF | — | 0.001 | 3 | no | medium | no |

- **Served from:** the USART2 bank word `BANK+0xaa` (`0x2000cf06`), raw, as relayed over USART2
  ([`docs/33`](../../33-usart2-telemetry-bank.md)). The encoding is the safety CPU's; the ARM doesn't touch it.
- **Shown as:** nothing.
- **Range and encoding (Modbus PDF):** 0-2000. `PF ∈ (0,1000] → x/1000`; `PF ∈ (1000,2000) → (1000-x)/1000`.

### Why these ratings

| field | basis |
|---|---|
| IR 19 | **medium:** firmware trace + Modbus PDF p.8. There is no HMI row, and the 12000XP manual has power factor only as a spec-sheet rating (searched: power factor, PF). **Encoding low:** Modbus PDF only; nothing in the ARM decodes it |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 19 | PF | — | 0.001 | 3 | no | low | no |

- **Served from:** u16 `0x200099fa`.
- **Shown as:** nothing; no LCD VP is filled from that RAM (`tools/trace18k.py ir 6 60`).

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 19 | **low:** Modbus PDF only. The 18kPV manual has power factor only in its spec table (full-load PF, reactive-power adjust range), not as a displayed value |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 19 | PF | — | 0.001 | 3 | no | low | no |

- **Served from:** u16 `0x20006b02` raw.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 19 | **low:** Modbus PDF only; the 6000XP manual is silent |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 19 | PF | — | 0.001 | 3 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 19 | `0x2000ea0c` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 19 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py reactive`): with a fixed power factor of 900, 1900, 800 or 1000 in HR 62 it reads the same number, and the reactive power matches it. So below 1000 is one sign and 1000-2000 the other |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 19 PF | Modbus PDF p.8 | `PF` | power factor, 0.001 steps, 0-2000: up to 1000 reads as x/1000, above 1000 as (1000 − x)/1000 |
|  | others | — | silent (no HMI/LCD field on any model; the manuals give power factor only as a spec-sheet rating; no Monitor Center item) |

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: IR 19 PF.

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 19 (`0x0801e5d2`): `ldrh [0x2000ce5c+0xaa]` (`0x2000cf06`), raw
  (probe `0x1234 → 0x1234`).
- **HMI end:** none. No Data-menu row reads `0x2000cf06`; `tools/ramxref.py 0x2000cf06` finds only the IR getter (its
  writer is not resolved by the constant-base xref).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Bank → IR serve (T07b):** [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY["pf"]` = bank `+0xaa` → IR 19, served **verbatim** (the raw 0-2000 encoded value; the client decodes the range). Our firmware's serve (`src/safety/safety_cpu.c`) is checked by [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_safety_cpu_telemetry_reaches_modbus`; the factory getter validates the same offset in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) when run on a ceaa-07xx image.

## History

No corrections recorded.
