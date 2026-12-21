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

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 19 | PF | Power factor (encoded: 0-1000 = x/1000, 1000-2000 = (1000-x)/1000) | — | 0.001 | 3 | no | medium (firmware trace + Modbus PDF p.8 only: no HMI row, 12000XP manual silent; encoding low) | no | low (Modbus PDF only: served from u16 `0x200099fa`, no LCD VP reads it; 18kPV manual silent) | no | low (Modbus PDF only: served from u16 `0x20006b02` raw; 6000XP manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 19 PF | Modbus PDF p.8 | `PF` | power factor, 0.001 steps, 0-2000: up to 1000 reads as x/1000, above 1000 as (1000 − x)/1000 |
|  | others | — | silent (no HMI/LCD field on any model; the manuals give power factor only as a spec-sheet rating; no Monitor Center item) |

| field | description | vs Monitor Center |
|---|---|---|
| IR 19 PF | Power factor in 0.001 steps, encoded in two ranges per the Modbus PDF (0-1000 = x/1000; 1000-2000 = (1000 − x)/1000, the upper range taken as the other sign). The 12000XP passes the safety CPU's bank word through untouched, so the encoding is the sender's; no screen decodes it and the encoding is untested. 18kPV and 6000XP: served raw, source not traced. | — (silent) |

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

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 19 | PF | u16 `0x20006b02` raw | — | silent |
