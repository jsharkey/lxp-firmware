# IR 18 — IinvRMS (inverter current RMS)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | bank offset |
|---|---|---|---|---|
| IR 18 | IinvRMS | 0.01 A | 0-65535 | `BANK+0x24` |

## Where the data comes from

**The USART2 bank** (`BANK+0x24`), relayed over USART2
([`docs/33`](../../33-usart2-telemetry-bank.md)). The factory getter serves it
**×10** (`smulbb` by 10, truncated to 16 bits): the bank word is 0.1 A and the
register presents it at the Modbus PDF's 0.01 A, so the last digit is always 0 and values
above 6553.5 A-equivalent would wrap (not a practical concern).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 18 | IinvRMS | Inverter current RMS | A | 0.01 | 2 (effective resolution 0.1 A) | no | medium (firmware trace + Modbus PDF p.8 only: no HMI row, 12000XP manual silent) | no | low (Modbus PDF only: served from u16 `0x200099f6`, no LCD VP reads it; 18kPV manual silent) | no | medium (ARM-parity rule A, kind 1: both `0x49` tag parsers store it from tag 2 `+0x21` (BE16) and both getters apply the same transform (`tools/tag49_map.py`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x20006a9c` (probe `0x1234` → `0xb608`); 6000XP manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 18 IinvRMS | Modbus PDF p.8 | `IinvRMS` | inverter current RMS, 0.01 A |
|  | others | — | silent (no HMI/LCD field on any model; no EG4 or Lux manual entry; no Monitor Center item) |

| field | description | vs Monitor Center |
|---|---|---|
| IR 18 IinvRMS | Inverter output current, RMS, in 0.01 A per count. The 12000XP serves a 0.1 A word from the safety CPU's bank × 10, so the last digit is always 0 (0.1 A resolution); the 6000XP does the same. The 18kPV serves it from RAM whose source isn't traced. Which point of the circuit it measures isn't traced beyond the name. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| IinvRMS (IR 18) | name | `IinvRMS`, inverter current RMS (Modbus PDF p.8) | not rendered: no Data-menu row or overview element reads `0x2000ce80` | not mentioned (searched: inverter current, `Iinv`, RMS, output current) | medium (firmware trace + Modbus PDF) |
|  | unit / scale | 0.01 A, 0-65535 | getter = bank ×10 (probe `0x1234 → 0xb608`), consistent with a 0.1 A bank word served at 0.01 A | — | medium |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 18 (`0x0801e5c2`): `ldrh [0x2000ce5c+0x24]` (`0x2000ce80`), `smulbb ×10`.
- **HMI end:** none — `hmi_data_trace.py` lists no row sourced from `0x2000ce80`; not rendered. `tools/ramxref.py 0x2000ce80` finds only the getter, the USART2 tag parser `sub_08025ab8` (writer) and the UART4 meter code `sub_0803cd88` (`0x0803d87a`, compares a value against it and bank `+0x34`/`+0x36` to set a status bit), none of them a display.
- **18kPV:** `tools/trace18k.py ir 6 60` finds the serve RAM but no DWIN VP filled from it.

### Terminology / discrepancies

- Only the Modbus PDF names it. Last digit of the register is always 0 on ceaa-07xx (×10 serve), so treat it as 0.1 A resolution.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 18 (IinvRMS):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`iinv`, **served ×10** — the scale is part of the contract), asserted by `test_safety_cpu_telemetry_reaches_modbus`.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 18 | IinvRMS | u16 `0x20006a9c` (probe `0x1234` → `0xb608`) | — | silent |
