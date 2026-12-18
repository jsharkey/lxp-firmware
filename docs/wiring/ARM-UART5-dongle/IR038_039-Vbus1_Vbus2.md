# IR 38-39 — Vbus1 / Vbus2

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | bank offset |
|---|---|---|---|---|
| IR 38 | Vbus1 | 0.1 V | 0-65535 | `BANK+0x0e` |
| IR 39 | Vbus2 | 0.1 V | 0-65535 | `BANK+0x10` |

## Where the data comes from

**The USART2 bank** at the offsets above, relayed over USART2
([`docs/33`](../../33-usart2-telemetry-bank.md)). Half-bus voltage is a separate
register — [`IR120-VBusP`](IR120-VBusP.md).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 38 | Vbus1 | DC bus 1 voltage | V | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Vbus1`, 0.1 V) | HMI trace |
| IR 39 | Vbus2 | DC bus 2 voltage | V | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Vbus2`, 0.1 V) | HMI trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Vbus1 (IR 38) | name | `Vbus1`, Bus 1 voltage (protocol p.9) | `Vbus1:` Data › Other, row 5 left | `Vbus1` = BUS1 voltage (p.51, Fig 14.13) | very high |
|  | unit / scale | 0.1 V, 0-65535 | 0.1 V, 1 dp (`380.1V`, fmt 0) | V (no example value) | very high |
| Vbus2 (IR 39) | name | `Vbus2`, Bus 2 voltage (protocol p.9) | `Vbus2:` Data › Other, row 5 right | `Vbus2` = BUS2 voltage (p.51, Fig 14.13) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`390.2V`) | V | very high |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` cases 38/39 read `0x2000ce6a` / `0x2000ce6c` (u16, `BANK+0x0e`/`+0x10`), raw copies (probe `0x1234 → 0x1234`).
- **HMI end:** Other-tab filler `sub_0800e60a` copies `BANK+0x0e`/`+0x10` raw into rows `Vbus1:`/`Vbus2:` (fmt 0 = 0.1 V).
- **Render check:** seeded `0x2000ce6a=3801`, `0x2000ce6c=3902`, `0x2000ce6e=1203`, `0x2000ce70=1104` (with `--reseed`) → Data › Other shows `Vbus1: 380.1V`, `Vbus2: 390.2V`, `VbusP: 120.3V`, `VbusN: 110.4V`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 38 40`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 38 | u16 `0x200099e8` (selected by flag byte `0x20009b2c`) | `5078` | Data › Other (p16) `Vbus1/Vbus2`, first value, u16 3.1 `V` |
| IR 39 | u16 `0x200099ec` | `5079` | p16 `Vbus1/Vbus2`, second value |

The same RAM as IR 38 also fills `507B`, the second value of `VbusP/VbusN`. So on this build
the LCD's Vbus1 and VbusN show the same source, at least in the flag state the emulator boots in.

### Terminology / discrepancies

- None of substance: all three sources use `Vbus1`/`Vbus2`. Which physical bus (e.g. the two DC-link capacitor banks or the two DC/DC stages) "1" and "2" denote is not stated by any source.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 38 / 39 (Vbus1/Vbus2):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`vbus1`/`vbus2`), asserted by `test_safety_cpu_telemetry_reaches_modbus`. The engine group-boundary test in [`test_modbus.c`](../../../tests/test_modbus.c) also starts at 38.
