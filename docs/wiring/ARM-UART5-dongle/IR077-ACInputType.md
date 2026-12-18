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
**Bit 2 = AC Couple active.** It is set from config `0x2000c85c+0x23` bit 11 (HR 179
b11 ACCoupleEn) AND `0x2000d9c8` bit 6 (the AC-couple controller `sub_08035724` has
engaged). While it is set, the home screen draws the AC-couple block (`sub_0800bb04`:
an AC-coupled-PV icon plus the [IR 153](IR153_235-beyond-spec.md#ir-153--ac-couple-power)
value) and `sub_0800b1c8` moves the PV block aside. **Bit 1** = bit 2 AND IR 153's
slot `0x2000d160` ≠ 0 (`0x0801a8d2`). **Bit 4** = HR 179 b13 SmartLoadEn AND
`0x2000d9c8` bit 5 (Smart Load engaged); **bit 3** = bit 4 AND IR 232's slot
`0x2000d164` ≠ 0. **Bit 5** is set on every pass at
`0x0801a922`, which is the `0x20` boot value. Rendered: with AC Couple on and
engaged and inbound smart-port power, IR 77 reads `0x26`; with AC Couple off it
reads `0x20`; engaged with zero inbound power, `0x24`. With Smart Load engaged
and outbound power it reads `0x38`; engaged with no outbound power, `0x30`. Both
controllers were driven through their real thresholds over Modbus, in the
[controller test](IR153_235-beyond-spec.md#smart-load-port-controllers-vs-the-manual-dynamic-test).
Full chain in
[IR153_235](IR153_235-beyond-spec.md#ir-153--ac-couple-power). **Still open:** a live grid/generator input to drive bit 0 end-to-end
through USART2 (the bits above name the frame fields to feed).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 77 bit 0 | ACInputType | AC input source (0 = Grid, 1 = Generator) | enum | 1 | 0 | yes | high | no | low (served from `0x20009b25`, `0x200098e1`, `0x200089b7`; no LCD field; bits not traced on 18kPV) | HMI trace |
| IR 77 bit 1 | — | AC-couple power present (bit 2 ∧ IR 153 ≠ 0) | bool | — | — | no | medium | no | low (served from `0x20009b25`, `0x200098e1`, `0x200089b7`; no LCD field; bits not traced on 18kPV) | firmware trace |
| IR 77 bit 2 | — | AC Couple active (HR 179 b11 ∧ controller engaged); gates the home-screen AC-couple block | bool | — | — | yes | high | no | low (served from `0x20009b25`, `0x200098e1`, `0x200089b7`; no LCD field; bits not traced on 18kPV) | HMI trace |
| IR 77 bit 3 | — | Smart-load power present (bit 4 ∧ IR 232 ≠ 0) | bool | — | — | no | low (dynamic firmware trace; no document) | no | low (served from `0x20009b25`, `0x200098e1`, `0x200089b7`; no LCD field; bits not traced on 18kPV) | firmware trace |
| IR 77 bit 4 | — | Smart Load active (HR 179 b13 ∧ engaged) | bool | — | — | no | medium | no | low (served from `0x20009b25`, `0x200098e1`, `0x200089b7`; no LCD field; bits not traced on 18kPV) | firmware trace |
| IR 77 bit 5 | — | always set by `sub_0801a678` (boot `0x20`) | bool | — | — | no | low | no | low (served from `0x20009b25`, `0x200098e1`, `0x200089b7`; no LCD field; bits not traced on 18kPV) | firmware trace |
| IR 77 bits 6-15 | — | not traced | bitfield | — | — | no | low | no | low (served from `0x20009b25`, `0x200098e1`, `0x200089b7`; no LCD field; bits not traced on 18kPV) | firmware trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ACInputType (IR 77) | name | `ACInputType` (protocol p.10) | no text label; selects the overview area-(6) icon and data source | area 6 "grid and generator information" (p.44, Table 14.1 / Fig 14.2) | high |
|  | values (bit 0) | `0` Grid, `1` Generator "for 12K hybrid" (protocol p.10) | **rendered**: bit 0 = 0 → pylon icon + grid V (IR 12) / F (IR 15); bit 0 = 1 → generator icon + generator V (IR 13/121) / F (IR 122) | area 6 shows grid or generator data (no encoding given) | high (PDF + HMI agree on the encoding; manual agrees on meaning only) |
| AC Couple active (IR 77 b2) | meaning / behaviour | — | **rendered**: the home-screen AC-couple block is drawn iff bit 2 is set (`sub_0800bb04`). **Driven dynamically**: on at ≤ HR 222 / HR 220 start, off at ≥ HR 223 / 221 end, voltage vs SOC chosen by HR 120 DischgCtrlType, engaged only in Battery off-grid (or on-grid with HR 21 b15), next control pass, no ARM-side delay | §13.2 p.43: AC coupling engages when SOC/voltage gets below the start setting and stops at the end limit; set on DisCharge p3 (p.59, Fig 14.28) | high. HMI (traced) and manual agree on what "AC coupling engaged" means and when it switches. Discrepancies: the ~5 min delay is absent on the ARM; start compares as ≤; the state gates are unstated in the manual |
| Smart Load active (IR 77 b4) | meaning / behaviour | — | no screen element found for bit 4. **Driven dynamically**: on at ≥ HR 213 / 215 start, off below HR 214 / 216 end, PV > HR 217 each pass on-grid (bypassed in `0x40`/`0x80`), or HR 179 b15 Grid Always On on-grid | §13.1 p.43: on when PV exceeds Start PV and SOC/voltage reaches start, off at end or when PV drops | medium (firmware trace + manual; no HMI rendering of this bit) |
|  | value range (whole word) | `0 or 1` | served raw halfword; factory reads `0x20` at bare boot | — | conflict — PDF implies a plain 0/1 register; mask **bit 0** to read the enum |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 77 reads `0x2000d0e6` raw (probe `0x1234 → 0x1234`).
- **Writer:** `sub_0801a678` (`0x0801a7ea…0x0801a868`) sets/clears bit 0 from `BANK+0xbc`/`+0xb8` (bank `0x2000ce5c`), sets bit 2 at `0x0801a88a`.
- **Bits 1/2/5 (dynamic, 07 image; seeds re-applied at `0x0801a86a`):** bank `+0x88 = −55550`, `c880 = 0x08`, `d9c8 = 0x40` → `d0e6 = 0x26` and the home screen draws the AC-couple block (`5555W`); `c880 = 0` or `d9c8 = 0` → `0x20`; bank `+0x88 = +55550` → `0x24`.
- **Bits 2/4 against their controllers (dynamic, Modbus readback):** thresholds, PV gate, state gates and the refused b11|b13 write, as in [IR153_235 › controller test](IR153_235-beyond-spec.md#smart-load-port-controllers-vs-the-manual-dynamic-test).
- **HMI end:** overview `sub_0800b51c` at `0x0800b582`: `ldrb [d0e4+2]; lsls #31; bmi` → generator branch (`+0x62` freq, `+0x28` voltage, generator icon) else grid branch (`+0x5e`, `+0x20`, pylon). `sub_0800b1c8` / `sub_0800bb04` test bit 2.
- **Render check** (seed injected at draw entry): `0x2000d0e6 = 0` → pylon, `60.1Hz 240.5V`; `= 1` → generator icon, `59.9Hz 237.8V` (seeds `ceba=6005`, `ce7c=2405`, `cebe=5987`, `ce84=2378`).

### Terminology / discrepancies

- No ~5 min AC-couple engage delay on the ARM (manual p.43): bit 2 follows on the next control pass. The engaged state is forwarded as IR 597 b2 (`0x2000d810`) in the DSP config push, so any delay would be downstream.
- PDF "12K hybrid" wording; on the 12000XP the same bit drives the grid/generator display. The register is wider than the PDF's 0/1 — consumers must mask bit 0.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Bits 1-4:** [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py)
  `test_ac_couple_controller_and_ir153` (bit 2 thresholds and state gate, bits
  1/2 with inbound power) and `test_smart_load_controller_and_ir232` (bit 4
  thresholds, PV gate, off-grid bypass). Factory-only oracles.
- **Whole-surface parity (T23):** IR 77 is read on both images in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py) and tracked as a
  **known-diff: ours-unpopulated IR** (factory `0x20`, ours `0` — not yet served). A
  focused oracle awaits the detection source being pinned (above).
