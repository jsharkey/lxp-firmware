# IR 64-67 — temperatures

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | source |
|---|---|---|---|---|
| IR 64 | Tinner | 1 °C (s16) | — | **not served on ceaa-07xx — constant 0** |
| IR 65 | Tradiator1 | 1 °C (s16) | — | USART2 bank `BANK+0x1e`, ÷10 — HMI/manual **`T1`** (I/O board) |
| IR 66 | Tradiator2 | 1 °C (s16) | — | USART2 bank `BANK+0x1c`, ÷10 — HMI/manual **`T2`** (motherboard) |
| IR 67 | Tbat | 1 °C (s16) | — | **not served on ceaa-07xx — constant 0** |

## Where the data comes from

**Radiator temps (IR 65/66): the USART2 bank** at `BANK+0x1e`/`+0x1c`
([`docs/33`](../../33-usart2-telemetry-bank.md)). The bank holds them in **0.1 °C,
signed**; the IR getter divides by 10 (signed, truncating toward zero), so the register
is whole °C while the HMI shows the same value to 0.1 °C.

**Tinner (IR 64) and Tbat (IR 67) are constants on this image:** their getter cases
read no RAM (`reads=[]`). This corrects the earlier notes ("not yet traced" /
"likely BMS over CAN1"): there is no source to trace. Battery temperatures that *are*
served come from the BMS as max/min cell temperature on IR 103/104
([`IR081_106-BMS`](IR081_106-BMS.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 64 | Tinner | Internal ring temperature | °C | 1 (signed) | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 65 | Tradiator1 | Radiator temperature 1 (HMI `T1`, I/O board) | °C | 1 (signed) | 0 | yes | very high (name: high — wording differs) | — | — | HMI trace |
| IR 66 | Tradiator2 | Radiator temperature 2 (HMI `T2`, motherboard) | °C | 1 (signed) | 0 | yes | very high (name: high — wording differs) | — | — | HMI trace |
| IR 67 | Tbat | Battery temperature | °C | 1 (signed) | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |

`decimals = 0` because the register itself carries whole degrees; the HMI's 1 dp
comes from the unscaled RAM, which is not reachable over Modbus.

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Tinner (IR 64) | name | `Tinner`, internal ring temperature (protocol p.9) | no row; the Other tab's hidden `T0:` row has no source either | not mentioned | low |
|  | unit / scale | °C, signed (green row, protocol p.9) | — (`reads=[]`) | — | low |
| Tradiator1 (IR 65) | name | `Tradiator1`, radiator temperature 1 (protocol p.9) | `T1:` Data › Other, row 7 left | `T1` = I/O-board temperature, highest value (p.51, Fig 14.13) | high (three names for one RAM word) |
|  | unit / scale | °C (1 °C), signed (green row) | 0.1 °C, 1 dp, signed (`45.6°C`, `-12.3°C`); the register is that value ÷10 | °C | very high |
|  | range / thresholds | 0-65535 (as printed) | — | Normal < 87 °C, Warning > 87 °C, Fault ≥ 95 °C (p.51) | medium (manual only) |
| Tradiator2 (IR 66) | name | `Tradiator2`, radiator temperature 2 (protocol p.9) | `T2:` Data › Other, row 7 right | `T2` = motherboard temperature, highest value (p.51, Fig 14.13) | high |
|  | unit / scale | °C, signed | 0.1 °C, 1 dp, signed; register = ÷10 | °C | very high |
|  | range / thresholds | 0-65535 | — | Normal < 90 °C, Warning > 90 °C, Fault ≥ 105 °C (p.51) | medium (manual only) |
| Tbat (IR 67) | name | `Tbat`, battery temperature (protocol p.9) | no row reads a source for it | not mentioned | low |
|  | unit / scale | °C, signed | — (`reads=[]`) | — | low |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 65: `ldrsh [0x2000ce5c+0x1e]` (`0x2000ce7a`), `sdiv` by 10; case 66: `ldrsh [+0x1c]` (`0x2000ce78`), `sdiv` by 10 (probe `0x1234 → 0x01d2`). Cases 64 and 67 read no RAM (probe `0x0000`).
- **HMI end:** Other-tab filler `sub_0800e60a` loads `BANK+0x1e` signed into row `T1:` and `BANK+0x1c` into `T2:`; a negative value is negated and the row switched from fmt 7 to fmt 8 (the minus-sign variant of 0.1 °C).
- **Render check:** seeded `0x2000ce7a = 456`, `0x2000ce78 = -123` (`--reseed`) → `T1: 45.6°C`, `T2: -12.3°C`. Expected IR 65 = 45, IR 66 = -12 (0xFFF4) by the getter's `sdiv` — derived, not read over Modbus in this pass.

### Terminology / discrepancies

- **Three names per sensor:** PDF `Tradiator1` = HMI `T1` = manual "I/O board temperature"; PDF `Tradiator2` = HMI `T2` = manual "motherboard temperature". The link is the shared RAM word, not the wording — the manual never says "radiator".
- **Not IR 108:** the protocol's IR 108 is *also* named `T1` ("12K BT temperature") but is a dormant constant on this image ([`IR108_112`](IR108_112-aux-temps-dormant.md)). Key HMI `T1`/`T2` to IR 65/66.
- **Resolution loss:** the inverter has the temperature at 0.1 °C; Modbus truncates to whole °C (toward zero, so −0.9 °C reads 0).
- The protocol's range column (0-65535) contradicts its own "signed" marking; treat as s16.
- Earlier "range 0-65535" in this file's top table dropped; earlier "Tbat likely BMS/CAN1" and "Tinner not yet traced" corrected to *constant 0*.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 65 / 66 (Tradiator1/2):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`t_rad1`/`t_rad2`, **served /10**), asserted by `test_safety_cpu_telemetry_reaches_modbus`.
- **IR 64 (Tinner) / IR 67 (Tbat):** _No automated test exercises these registers yet_ — they read constant 0 on ceaa-07xx (getter `reads=[]`); a dormant-parity test like IR 108-112's would pin that.
