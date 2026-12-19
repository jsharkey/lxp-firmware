# IR 19 — PF (power factor)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | bank offset |
|---|---|---|---|---|
| IR 19 | PF | 0.001 | 0-2000 | `BANK+0xaa` |

**Encoding (spec):** `PF ∈ (0,1000] → x/1000`; `PF ∈ (1000,2000) → (1000-x)/1000`
(the upper half encodes the leading/capacitive sign).

## Where the data comes from

**The USART2 bank** (`BANK+0xaa`), relayed over USART2
([`docs/33`](../../33-usart2-telemetry-bank.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source | 12000XP home | 18kPV home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 19 | PF | Power factor (encoded: 0-1000 = x/1000, 1000-2000 = (1000-x)/1000) | — | 0.001 | 3 | no | medium (firmware trace + Modbus PDF p.8 only: no HMI row, 12000XP manual silent; encoding low) | no | low (Modbus PDF only: served from u16 `0x200099fa`, no LCD VP reads it; 18kPV manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| PF (IR 19) | name | `PF`, power factor (Modbus PDF p.8) | not rendered on any screen | not mentioned as a reading (searched: power factor, PF; only the spec-sheet rating appears) | medium (firmware trace + Modbus PDF) |
|  | unit / scale / encoding | 0.001, 0-2000, two-range sign encoding (Modbus PDF p.8) | getter serves the bank word raw (probe `0x1234 → 0x1234`) — the encoding is the safety CPU's, untouched by the ARM | — | low for the encoding (Modbus PDF only; the decode is not exercised anywhere in the ARM) |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 19 (`0x0801e5d2`): `ldrh [0x2000ce5c+0xaa]` (`0x2000cf06`), raw.
- **HMI end:** none — no Data-menu row reads `0x2000cf06`; `tools/ramxref.py 0x2000cf06` finds only the IR getter (its writer is not resolved by the constant-base xref).
- **18kPV:** `tools/trace18k.py ir 6 60` finds the serve RAM but no DWIN VP filled from it. The 18kPV manual has power factor only in its spec table (full-load PF, reactive-power adjust range), not as a displayed value.

### Terminology / discrepancies

- Modbus-PDF-only field (12000XP manual and 18kPV manual silent). Clients must decode the two ranges themselves; the HMI never shows PF.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Bank → IR serve (T07b):** [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY["pf"]` = bank `+0xaa` → IR 19, served **verbatim** (the raw 0-2000 encoded value; the client decodes the range). Our firmware's serve (`src/safety/safety_cpu.c`) is checked by [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_safety_cpu_telemetry_reaches_modbus`; the factory getter validates the same offset in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) when run on a ceaa-07xx image.
