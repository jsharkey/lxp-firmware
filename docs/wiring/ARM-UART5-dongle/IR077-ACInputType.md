# IR 77 — ACInputType

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | range | note |
|---|---|---|---|
| IR 77 | ACInputType | bitfield (spec: 0 or 1) | **bit 0**: 0 = Grid, 1 = Generator; other bits are status flags (boot value `0x20`) |

## Where the data comes from

Reports the AC-input status (the spec labels it grid vs generator). **Empirically
(T27):** on `ceaa-07xx` the factory serves IR 77 = **`0x20`** (bit 5) in the bare-boot
state, and it is **unchanged by HR 146 LineMode** (writing LineMode 0/1/2 leaves IR 77
at `0x20`) — so it is **not** a LineMode derivation (the earlier candidate is ruled
out). IR 77 is a **factory-populated status/flags value** (more than the spec's plain
`0/1`): it is one of the T23 "ours-unpopulated IR" set (IR 77, 80, 83, 88, 89, 113,
125, 126 — telemetry the factory fills and ours does not yet). **Getter word now pinned (provenance pass):** IR 77 is the raw halfword
`0x2000d0e6` (`0x2000d0e4+2`). Its **bit 0** is the AC-source selector the PDF
describes: `sub_0801a678` sets/clears it from the safety-bank status words
(`BANK+0xbc` bits 29-30 if non-zero: value 1 → grid, 2/3 → generator; otherwise
`+0xbc` bit 20 or `+0xb8` bits 5+19 → grid, `+0xbc` bit 31 or `+0xb8` bits 29+30 →
generator), and the overview draws the generator icon + generator V/F when it is set.
Bit 2 is set from config `0x2000c85c+0x23` bit 11 AND `0x2000d9c8` bit 6 and gates
the PV block on the overview (meaning open). Bit 5 (the `0x20` boot value) has not
been traced. **Still open:** a live grid/generator input to drive bit 0 end-to-end
through USART2 (the bits above name the frame fields to feed).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 77 bit 0 | ACInputType | AC input source (0 = Grid, 1 = Generator) | enum | 1 | 0 | yes | high | — | — | HMI trace |
| IR 77 bits 1-15 | — | undocumented status flags (bit 2 PV-display gate; bit 5 set at boot) | bitfield | — | — | no | low | — | — | firmware trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ACInputType (IR 77) | name | `ACInputType` (protocol p.10) | no text label; selects the overview area-(6) icon and data source | area 6 "grid and generator information" (p.44, Table 14.1 / Fig 14.2) | high |
|  | values (bit 0) | `0` Grid, `1` Generator "for 12K hybrid" (protocol p.10) | **rendered**: bit 0 = 0 → pylon icon + grid V (IR 12) / F (IR 15); bit 0 = 1 → generator icon + generator V (IR 13/121) / F (IR 122) | area 6 shows grid or generator data (no encoding given) | high (PDF + HMI agree on the encoding; manual agrees on meaning only) |
|  | value range (whole word) | `0 or 1` | served raw halfword; factory reads `0x20` at bare boot | — | conflict — PDF implies a plain 0/1 register; mask **bit 0** to read the enum |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 77 reads `0x2000d0e6` raw (probe `0x1234 → 0x1234`).
- **Writer:** `sub_0801a678` (`0x0801a7ea…0x0801a868`) sets/clears bit 0 from `BANK+0xbc`/`+0xb8` (bank `0x2000ce5c`), sets bit 2 at `0x0801a88a`.
- **HMI end:** overview `sub_0800b51c` at `0x0800b582`: `ldrb [d0e4+2]; lsls #31; bmi` → generator branch (`+0x62` freq, `+0x28` voltage, generator icon) else grid branch (`+0x5e`, `+0x20`, pylon). `sub_0800b1c8` / `sub_0800bb04` test bit 2.
- **Render check** (seed injected at draw entry): `0x2000d0e6 = 0` → pylon, `60.1Hz 240.5V`; `= 1` → generator icon, `59.9Hz 237.8V` (seeds `ceba=6005`, `ce7c=2405`, `cebe=5987`, `ce84=2378`).

### Terminology / discrepancies

- PDF "12K hybrid" wording; on the 12000XP the same bit drives the grid/generator display. The register is wider than the PDF's 0/1 — consumers must mask bit 0.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Whole-surface parity (T23):** IR 77 is read on both images in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py) and tracked as a
  **known-diff: ours-unpopulated IR** (factory `0x20`, ours `0` — not yet served). A
  focused oracle awaits the detection source being pinned (above).
