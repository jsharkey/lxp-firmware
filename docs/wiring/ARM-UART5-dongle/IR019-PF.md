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

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 19 | PF | Power factor (encoded: 0-1000 = x/1000, 1000-2000 = (1000-x)/1000) | — | 0.001 | 3 | no | medium | no | low (served from u16 `0x200099fa`; no LCD field) | EG4-18KPV-12LV-Modbus-Protocol.pdf |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| PF (IR 19) | name | `PF`, power factor (protocol p.8) | not rendered on any screen | not mentioned | medium (firmware trace + PDF) |
|  | unit / scale / encoding | 0.001, 0-2000, two-range sign encoding (protocol p.8) | getter serves the bank word raw (probe `0x1234 → 0x1234`) — the encoding is the safety CPU's, untouched by the ARM | — | low for the encoding (PDF only; the decode is not exercised anywhere in the ARM) |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 19 (`0x0801e5d2`): `ldrh [0x2000ce5c+0xaa]` (`0x2000cf06`), raw.
- **HMI end:** none — no Data-menu row reads `0x2000cf06`.

### Terminology / discrepancies

- PDF-only field. Clients must decode the two ranges themselves; the HMI never shows PF.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Bank → IR serve (T07b):** [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY["pf"]` = bank `+0xaa` → IR 19, served **verbatim** (the raw 0-2000 encoded value; the client decodes the range). Our firmware's serve (`src/safety/safety_cpu.c`) is checked by [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_safety_cpu_telemetry_reaches_modbus`; the factory getter validates the same offset in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) when run on a ceaa-07xx image.
