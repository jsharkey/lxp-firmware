# IR 120 — VBusP (half-bus voltage)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | bank offset |
|---|---|---|---|
| IR 120 | VBusP | 0.1 V | `BANK+0x12` |

## Where the data comes from

**The USART2 bank** (`BANK+0x12`), relayed over USART2
([`docs/33`](../../33-usart2-telemetry-bank.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 120 | VBusP | Positive half-bus voltage | V | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `VbusP`, 0.1 V) | HMI trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| VBusP (IR 120) | name | `VBusP`, half BUS voltage (protocol p.11) | `VbusP:` Data › Other, row 6 left | `VbusP` = positive BUS voltage (p.51, Fig 14.13) | very high (wording differs) |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`120.3V`, fmt 0) | V | very high |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 120 reads `0x2000ce6e` (u16, `BANK+0x12`), raw copy (probe `0x1234 → 0x1234`).
- **HMI end:** Other-tab filler `sub_0800e60a` copies `BANK+0x12` raw into `VbusP:` (fmt 0).
- **Render check:** seeded `0x2000ce6a=3801`, `0x2000ce6c=3902`, `0x2000ce6e=1203`, `0x2000ce70=1104` (with `--reseed`) → Data › Other shows `Vbus1: 380.1V`, `Vbus2: 390.2V`, `VbusP: 120.3V`, `VbusN: 110.4V`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 120 121`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 120 | u16 `0x200099ea` | `507A` | Data › Other (p16) `VbusP/VbusN`, first value, u16 3.1 `V` |

### Terminology / discrepancies

- PDF "half BUS voltage" vs manual "positive BUS voltage" vs HMI `VbusP` — same field (the positive half of a split DC bus).
- **`VbusN` has no Modbus register:** the HMI's `VbusN:` row reads `BANK+0x14` (`0x2000ce70`, 0.1 V; manual "negative BUS voltage", p.51), but no IR 0-199 getter case reads that address on this image (`tools/reg_ram_trace.py` sweep) (IR 121, the next slot, is GenVolt). A downstream map cannot expose VbusN over Modbus.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 120 (VBusP):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`vbus_p`, half-BUS voltage), asserted by `test_safety_cpu_telemetry_reaches_modbus`.
