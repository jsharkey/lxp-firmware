# IR 107 — BatVoltSample_INV

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | bank offset |
|---|---|---|---|
| IR 107 | BatVoltSample_INV | 0.1 V (bank value ÷ 10; the bank holds 0.01 V) | `BANK+0x0a` |

## Where the data comes from

**The USART2 bank** (`BANK+0x0a`) — the inverter-side battery-voltage sample,
relayed over USART2 ([`docs/33`](../../33-usart2-telemetry-bank.md)). This is the
inverter's *own* measurement of pack voltage, distinct from the BMS-reported pack
voltage and from IR 4 Vbat ([`IR004-Vbat`](IR004-Vbat.md)).

**Correction (trace):** IR 107 is **not** a verbatim copy of the bank word. The
factory getter divides it by 10 (`sub_0801deec` case 107 at `0x0801e964`:
`ldrh [0x2000ce66]; sdiv #10`), so the bank word is in **0.01 V** and the
register in 0.1 V. Checked black-box on the factory image: bank `+0x0a = 530`
was served as **IR 107 = 53** (Vpv1, served verbatim, read back unchanged in the
same run). On lead-acid systems IR 4 Vbat is the same bank ÷ 10 value (see
[`IR004-Vbat`](IR004-Vbat.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | traced | confidence | metadata source |
|---|---|---|---|---|---|---|---|---|
| IR 107 | BatVoltSample_INV | Inverter-sampled battery voltage | V | 0.1 | 1 | yes | very high | HMI trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| BatVoltSample_INV (IR 107) | name | `BatVoltSample_INV`, inverter battery-voltage sampling (protocol p.11) | `Vbat_Inv:` Data › Battery p1 row 3 left (not on the overview) | `Vbat_Inv` inverter sampling battery voltage (p.49, Fig 14.7) | very high |
|  | unit / scale | 0.1 V (no range printed) | bank ÷ 10 shown at 0.1 V, 1 dp (`53.2V`), the same transform as the getter | V (Fig 14.7 `0.0V`) | very high |

### Trace evidence

- **Modbus end:** `sub_0801deec` case 107 (`0x0801e964`) = `ldrh [0x2000ce66]` (USART2 bank `0x2000ce5c + 0x0a`), `sdiv #10` (probe `0x1234 → 0x01d2`). The bank word is written by the tag-1 parser `sub_08025ab8` (`0x08025bae`, a BE16 read of the frame).
- **HMI end:** Battery-tab filler `sub_0800ded2` (`0x0800df02`-`0x0800df0c`) loads the same halfword and multiplies by `0xcccd >> 19` (= ÷ 10) into row `Vbat_Inv:` (fmt 0 = 0.1 V).
- **Render check** (seeded at draw entry): `0x2000ce66 = 5321` → `Vbat_Inv: 53.2V`. **Black-box serve:** factory image, USART2 fake bank `+0x0a = 530` → IR 107 = 53.

### Terminology / discrepancies

- PDF `BatVoltSample_INV` vs HMI and manual `Vbat_Inv` — same quantity.
- **Conflict with the repo's own claims:** [`docs/33`](../../33-usart2-telemetry-bank.md) lists bank `+0x0a` as 0.1 V, and `tests/arm_sim_contract.py` `SAFETY_TELEMETRY["batv_inv"]` expects the value served verbatim (scale 1). The factory getter and the black-box run show ÷ 10, so the bank is 0.01 V. As the contract stands, the factory runner's `test_safety_cpu_telemetry_reaches_modbus` would fail on `batv_inv` (530 → expected 530, factory serves 53). Our firmware (`src/safety/safety_cpu.c`, `PUT(IR_BAT_VOLT_INV, bank_u16(...))`) also serves the word verbatim, so it would report 10× the factory value. Not fixed here: tests, src and docs/33 are outside this file.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Bank → IR serve (T07b):** [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY["batv_inv"]` = bank `+0x0a` → IR 107, **currently asserted as served verbatim, which the factory image disproves (it serves bank ÷ 10; see Correction above)**. Our firmware's serve (`src/safety/safety_cpu.c`) is checked by [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_safety_cpu_telemetry_reaches_modbus`; the factory getter validates the same offset in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) when run on a ceaa-07xx image. The tag-1 wire path (frame `+0x15` → bank `+0x0a`) is documented in [`docs/33`](../../33-usart2-telemetry-bank.md).
