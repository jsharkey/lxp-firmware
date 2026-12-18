# IR 26-27 — Ptogrid / Ptouser

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | note |
|---|---|---|---|---|
| IR 26 | Ptogrid | 1 W | 0-65535 | export power to grid |
| IR 27 | Ptouser | 1 W | 0-65535 | import power from grid |

## Where the data comes from

**ARM-computed** grid-direction power ([`docs/22`](../../22-arm-dsp-core-split.md)).
The AC-First time-window decision influences grid routing but is evaluated
ARM-side and surfaced separately (IR 126 bit 8) — it is **not** pushed to the DSP
([`docs/25`](../../25-modbus-register-spaces.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 26 | Ptogrid | Export power to grid (HMI `Pexport`) | W | 1 | 0 | yes | very high | — | — | HMI trace |
| IR 27 | Ptouser | Import power from grid (HMI `Pimport`) | W | 1 | 0 | yes | very high | — | — | HMI trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Ptogrid (IR 26) | name / direction | `Ptogrid`, export power to grid (protocol p.8) | `Pexport:` Data › Grid p1 row 4 (right); overview area (6) power, drawn with arrows **toward the pylon**, shown only when import is 0 | `Pexport` power from inverter to grid; expected 0 on this off-grid unit (p.50, Fig 14.9) | very high — all three say inverter → grid |
|  | unit / scale | W, 0-65535 | RAM 0.1 W (u32); Data tab 1 dp (`678.9W`); overview whole W (`678W`, truncated); register ÷10 → 1 W | W (implied) | very high |
| Ptouser (IR 27) | name / direction | `Ptouser`, import power from grid (protocol p.8) | `Pimport:` Data › Grid p1 row 4 (left); overview area (6) power with arrows **toward the inverter** (priority: shown whenever non-zero) | `Pimport` power from grid to inverter (p.50, Fig 14.9) | very high — all three say grid → inverter |
|  | unit / scale | W | RAM 0.1 W; Data tab 1 dp (`1234.5W`); overview `1234W`; register ÷10 | W (implied) | very high |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 26 (`0x0801e640`) = `u32 [0x2000d0e4+0x38]` (`0x2000d11c`) `udiv 10`; case 27 = `[+0x34]` (`0x2000d118`) `udiv 10`.
- **HMI end:** Grid-tab rows `Pimport:` ← `0x2000d118`, `Pexport:` ← `0x2000d11c`, raw, fmt 3 (0.1 W). Overview `sub_0800b51c` loads `[+0x34]` (import) and falls back to `[+0x38]` (export) only if import is 0, prints digits 5..1 + `W` (whole W), and picks the arrow direction from which one is shown.
- **Generator case:** when IR 77 bit 0 = 1 the overview swaps the pylon for the generator icon but still prints `0x2000d118` — i.e. power drawn from the generator is reported in the same word as grid import (IR 27); there is no separate generator-power word on this image (IR 123 is not generator power, see [IR121_126](IR121_126-generator.md)).
- **Render check** (seeds re-applied at draw entry): `d118=12345`, `d11c=6789` → Data tab `Pimport: 1234.5W`, `Pexport: 678.9W`; overview `1234W` with inbound arrows; with `d118=0` the overview shows `678W` with outbound arrows.

### Terminology / discrepancies

- **Three vocabularies, one direction each:** PDF `Ptogrid` = HMI `Pexport` = manual "inverter → grid"; PDF `Ptouser` = HMI `Pimport` = manual "grid → inverter". Note the name/order inversion: IR 26 (lower number) is **export**, but on the HMI `Pimport` is listed first. `Ptouser` reads as "power to user" (from the grid to the house), i.e. import.
- The manual says export should read 0 on this off-grid inverter; the firmware still computes and serves it.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 26 / IR 27 (Ptogrid/Ptouser):** ARM-computed, scaled on serve (T07) — [`test_telemetry.py`](../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../tests/telemetry_contract.py) confirm `IR = (uint16_t)(internal_0.1W / 10)`. Host [`test_telemetry.c`](../../../tests/test_telemetry.c).
