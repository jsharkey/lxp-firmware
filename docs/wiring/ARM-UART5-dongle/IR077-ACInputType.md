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
`0x2000d0e6` (`0x2000d0e4+2`). Its **bit 0** is the AC-source selector the Modbus PDF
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

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| IR 77 bit 0 | ACInputType | AC input source (0 = Grid, 1 = Generator) | enum | 1 | 0 | yes | high (HMI overview pylon/generator icon, rendered + 12000XP manual p.44 + Modbus PDF encoding) | no | medium (LCD home-page grid/generator icon VP `5031` from the same byte; 18kPV manual figure p.30 shows only the grid state). Was low | yes | high (LCD trace: grid area (area 8): bit 0 set lights icon 34.08, clear lights icon 34.04 (code `0x08006d7c`; seeding `0x20006b3a` from the boot value 0x20 to 0x21 swaps the two); 6000XP manual p.39 figures: the LCD shows `GRIDA` (utility) or `GRIDB` (generator) as the AC input; bit meaning from the Modbus PDF. Which icon is which label is not shown (the glass layout is unknown), so not very high; served from u16 `0x20006b3a` raw; `tools/seg6k.py icons`) | HMI trace | yes (area 6, pylon / generator icon) | yes (pylon / generator icon, VP `5031`) | yes (area 8: icon 34.04 / 34.08, traced; GRIDA/GRIDB p.39) |
| IR 77 bit 1 | — | AC-couple power present (bit 2 ∧ IR 153 ≠ 0) | bool | — | — | no | medium | no | low (bit not traced on 18kPV; see [18kPV](#18kpv)) | no | low (Modbus PDF only: served from u16 `0x20006b3a` raw; 6000XP manual silent) | firmware trace | no | yes (AC-couple block arrow VP `50AA`, from the same bit of `0x200098e1`) | no |
| IR 77 bit 2 | — | AC Couple active (HR 179 b11 ∧ controller engaged); gates the home-screen AC-couple block | bool | — | — | yes | high (HMI AC-couple block, rendered + 12000XP manual p.43) | yes | high (on the 18kPV it mirrors HR 179 b11 **AC couple enable**, not the engaged state: LCD home-page AC-couple icon VP `505A` from the same bit, proven by seeding + 18kPV manual p.50 figure `AC couple` checkbox and p.29 AC-coupling text, as for HR 179 b11; Modbus PDF has no row). Was low | no | low (Modbus PDF only: served from u16 `0x20006b3a` raw; 6000XP manual silent) | HMI trace | yes (shows the AC-couple block) | yes (AC-couple block icon VP `505A`, icon 382, from the same setting bit `0x200089b7` bit 3) | no |
| IR 77 bit 3 | — | Smart-load power present (bit 4 ∧ IR 232 ≠ 0) | bool | — | — | no | low (dynamic firmware trace; no document) | no | low (bit not traced on 18kPV; see [18kPV](#18kpv)) | no | low (Modbus PDF only: served from u16 `0x20006b3a` raw; 6000XP manual silent) | firmware trace | no | no | no |
| IR 77 bit 4 | — | Smart Load active (HR 179 b13 ∧ engaged) | bool | — | — | no | medium | no | low (bit not traced on 18kPV; see [18kPV](#18kpv)) | no | low (Modbus PDF only: served from u16 `0x20006b3a` raw; 6000XP manual silent) | firmware trace | no | no | no |
| IR 77 bit 5 | — | always set by `sub_0801a678` (boot `0x20`) | bool | — | — | no | low | no | low (bit not traced on 18kPV; see [18kPV](#18kpv)) | no | low (Modbus PDF only: served from u16 `0x20006b3a` raw; 6000XP manual silent) | firmware trace | no | no | no |
| IR 77 bits 6-15 | — | not traced | bitfield | — | — | no | low | no | low (bit not traced on 18kPV; see [18kPV](#18kpv)) | no | low (Modbus PDF only: served from u16 `0x20006b3a` raw; 6000XP manual silent) | firmware trace | no | no | no |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 77 bit 0 ACInputType | Modbus PDF p.10 | `ACInputType` | 0 or 1: 0 grid, 1 generator ("for 12KHybrid") |
|  | 12000XP HMI | no text label: home overview area 6, pylon or generator icon | rendered: bit 0 clear → pylon with grid V/F, set → generator icon with generator V/F |
|  | 12000XP manual p.44 | `Grid and Generator information` (Table 14.1, area 6) | the area shows grid voltage, frequency and power, or the generator's voltage, frequency and input power |
|  | 18kPV LCD | no text label: home page (p8) icon VP `5031` | value 0 draws the grid pylon (icon 49), 1 the generator (icon 102) |
|  | 18kPV manual p.30 | home-screen figure | shows the grid state only; no generator icon described |
|  | 6000XP LCD | no text label: grid area (area 8), icon 34.04 / 34.08 | bit 0 clear lights 34.04, set lights 34.08 |
|  | 6000XP manual p.38-39 | `Grid and Generator information` (area 8); `GRIDA` (Utility) / `GRIDB` (Generator) | the area cycles grid and generator readings; GRIDA means utility data is shown, GRIDB generator data |
| IR 77 bit 2 | 12000XP HMI | no text label: home-screen AC-couple block | drawn only while bit 2 is set |
|  | 12000XP manual p.43-44 | `AC Couple` | the smart port takes an existing on-grid inverter; coupling starts and stops on SOC/voltage limits |
|  | 18kPV LCD | no text label: home-page AC-couple icon VP `505A` (icon 382) | drawn from the same setting bit as this one |
|  | 18kPV manual p.50, p.29 | `AC couple` (Advanced figure checkbox) | the AC-couple enable; p.29 describes AC coupling through the GEN port |
|  | Monitor Center Overview p.26, p.39 | `AC Couple Enable/Disable` | the enable for an existing on-grid system on the GEN terminal (the setting, HR 179 b11; on the 18kPV this bit mirrors it) |
| IR 77 bit 4 | 12000XP manual p.43 | `Smart Load` (§13.1) | the smart port powers a load once PV and SOC/voltage reach the start limits, and drops it at the end limits |
|  | Monitor Center Overview p.26 | `Smart Load Enable/Disable` | the enable that turns the GEN terminal into a smart-load output (the setting, HR 179 b13, not this engaged bit) |
| IR 77 bits 1, 3, 5, 6-15 | others | — | silent (no Modbus PDF row: the PDF gives the register as 0/1 only) |

| field | description | vs Monitor Center |
|---|---|---|
| IR 77 bit 0 ACInputType | Which AC source the inverter is showing on its AC-input terminal: 0 grid, 1 generator. The whole word carries other flags (it reads `0x20` at boot on the 12000XP), so mask bit 0. On the 12000XP it's set from the safety-bank status words; the end-to-end path from a live generator input isn't traced. | — (silent) |
| IR 77 bit 1 | AC-couple power present: bit 2 set and the AC-couple power slot (IR 153) non-zero (12000XP firmware trace). Not traced on the 18kPV. | — (silent) |
| IR 77 bit 2 | AC Couple active. 12000XP: the HR 179 b11 AC-couple enable AND the AC-couple controller engaged (start/end SOC or voltage limits, state gates); it gates the home-screen AC-couple block. 18kPV: a plain copy of the HR 179 b11 enable. 6000XP: served, not traced. | narrows: the Monitor Center item is the enable setting; on the 12000XP this bit is the engaged state, on the 18kPV the enable itself |
| IR 77 bit 3 | Smart-load power present: bit 4 set and the smart-load power slot (IR 232) non-zero (12000XP firmware trace). | — (silent) |
| IR 77 bit 4 | Smart Load active (12000XP): the HR 179 b13 enable AND the smart-load controller engaged (start/end SOC or voltage, PV threshold). No screen element shows it. | narrows: the Monitor Center item is the enable setting, not the engaged state |
| IR 77 bit 5 | Set on every pass of the 12000XP's status routine, hence the `0x20` boot value; meaning not traced. | — (silent) |
| IR 77 bits 6-15 | Not traced on any model. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ACInputType (IR 77) | name | `ACInputType` (Modbus PDF p.10) | no text label; selects the overview area-(6) icon and data source | area 6 "grid and generator information" (12000XP manual p.44, Table 14.1 / Fig 14.2) | high |
|  | values (bit 0) | `0` Grid, `1` Generator "for 12K hybrid" (Modbus PDF p.10) | **rendered**: bit 0 = 0 → pylon icon + grid V (IR 12) / F (IR 15); bit 0 = 1 → generator icon + generator V (IR 13/121) / F (IR 122) | area 6 shows grid or generator data (no encoding given) | high (HMI rendering proves the encoding and the 12000XP manual agrees on the two states; the Modbus PDF agrees on the encoding. Not very high only because the manual gives no code) |
| AC Couple active (IR 77 b2) | meaning / behaviour | — | **rendered**: the home-screen AC-couple block is drawn iff bit 2 is set (`sub_0800bb04`). **Driven dynamically**: on at ≤ HR 222 / HR 220 start, off at ≥ HR 223 / 221 end, voltage vs SOC chosen by HR 120 DischgCtrlType, engaged only in Battery off-grid (or on-grid with HR 21 b15), next control pass, no ARM-side delay | 12000XP manual §13.2 p.43: AC coupling engages when SOC/voltage gets below the start setting and stops at the end limit; set on DisCharge p3 (12000XP manual p.59, Fig 14.28) | high. HMI (traced) and manual agree on what "AC coupling engaged" means and when it switches. Discrepancies: the ~5 min delay is absent on the ARM; start compares as ≤; the state gates are unstated in the manual |
| Smart Load active (IR 77 b4) | meaning / behaviour | — | no screen element found for bit 4. **Driven dynamically**: on at ≥ HR 213 / 215 start, off below HR 214 / 216 end, PV > HR 217 each pass on-grid (bypassed in `0x40`/`0x80`), or HR 179 b15 Grid Always On on-grid | 12000XP manual §13.1 p.43: on when PV exceeds Start PV and SOC/voltage reaches start, off at end or when PV drops | medium (firmware trace + 12000XP manual; no HMI rendering of this bit) |
|  | value range (whole word) | `0 or 1` | served raw halfword; factory reads `0x20` at bare boot | — | conflict — the Modbus PDF implies a plain 0/1 register; mask **bit 0** to read the enum |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 77 reads `0x2000d0e6` raw (probe `0x1234 → 0x1234`).
- **Writer:** `sub_0801a678` (`0x0801a7ea…0x0801a868`) sets/clears bit 0 from `BANK+0xbc`/`+0xb8` (bank `0x2000ce5c`), sets bit 2 at `0x0801a88a`.
- **Bits 1/2/5 (dynamic, 07 image; seeds re-applied at `0x0801a86a`):** bank `+0x88 = −55550`, `c880 = 0x08`, `d9c8 = 0x40` → `d0e6 = 0x26` and the home screen draws the AC-couple block (`5555W`); `c880 = 0` or `d9c8 = 0` → `0x20`; bank `+0x88 = +55550` → `0x24`.
- **Bits 2/4 against their controllers (dynamic, Modbus readback):** thresholds, PV gate, state gates and the refused b11|b13 write, as in [IR153_235 › controller test](IR153_235-beyond-spec.md#smart-load-port-controllers-vs-the-manual-dynamic-test).
- **HMI end:** overview `sub_0800b51c` at `0x0800b582`: `ldrb [d0e4+2]; lsls #31; bmi` → generator branch (`+0x62` freq, `+0x28` voltage, generator icon) else grid branch (`+0x5e`, `+0x20`, pylon). `sub_0800b1c8` / `sub_0800bb04` test bit 2.
- **Render check** (seed injected at draw entry): `0x2000d0e6 = 0` → pylon, `60.1Hz 240.5V`; `= 1` → generator icon, `59.9Hz 237.8V` (seeds `ceba=6005`, `ce7c=2405`, `cebe=5987`, `ce84=2378`).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 77 78`, `tools/reg_ram_trace.py`, `tools/dwin_vp_trace.py`; found in the re-rating pass.

**Composition (bank serializer, emulated):** IR 77 = byte `0x20009b25`, OR bit 1 copied from
bit 1 of `0x200098e1`, OR bit 2 from a condition on `0x200089b7`. Seeding each byte alone:
- `9b25` = v gives IR 77 = v (for each value tried: 0-4, 0x10, 0x80, 0xFF);
- `98e1` = 2 or 3 gives `0x02`, and 1 or 4 gives 0;
- `89b7` = 0xFF gives `0x04`, and small values give 0.

So bit 0 is bit 0 of `0x20009b25`.

**Bit 2 is HR 179 bit 11, AC couple enable (found 2026-12).** Seeding `0x200089b7` alone (bank
serializer and telemetry filler `sub_08033d4c`): only bit 3 matters. `0x08` and `0xFF` give IR 77 = `0x0004` and
home VP `505A` = 1; `0x00`-`0x04`, `0x10`-`0x80` and `0xF7` give 0 for both. Bit 3 of `0x200089b7` is HR 179 bit 11
`ACCoupleEn` ([HR176_180](HR176_180-power-caps-fans-FunctionEn2.md)), and `505A` is the home page's AC-couple
icon (value 1 → icon 382, 0 → nothing drawn; [IR 153-235](IR153_235-beyond-spec.md)). So on the 18kPV bit 2 is the
enable itself. The 12000XP's bit 2 also needs the AC-couple controller to be engaged; this image doesn't gate it
on anything else in the serializer. The LCD draws the AC-couple block from the same bit (on the
[AC-couple screenshot](provenance.md#18kpv-ac-couple-screenshot) it's drawn with AC couple running), and the 18kPV
manual describes the setting (p.50 Advanced figure `AC couple`, p.29). That is the same evidence HR 179 b11 is
rated on: **high**, 18kPV-traced. (`trace18k.py`'s same-RAM proof pairs IR 77 with VP `50AA`, an animation on the home page, but that's a ÷100 artefact of the mixed word, not a match.)

**LCD end:** the home page (p8) has an icon variable on VP `5031`, a raw copy of the
byte `0x20009b25` (`dwin_vp_trace.py`: probe `0x45` → `0x45`). It draws value 0 as icon 49 and
value 1 as icon 102 (`dgus.py vars --vp 5031`). In the 18kPV icon library (`48_*.icl`), icon 49 is the
grid pylon and icon 102 the generator. The voltage field `5034` next to it, and the
power fields `503A`/`504D`, also read that byte (as a selector by the look of it; not rendered). That matches the 12000XP
behaviour: bit 0 = 0 grid, 1 generator.

**Bit 0 rating: medium, untraced.** The LCD trace gives both states and the same RAM, and the
Modbus PDF agrees on the encoding. But the 18kPV manual only pictures the grid state: its
home-screen figure (18kPV manual p.30) shows the pylon with grid V/Hz, and the text never
mentions a generator icon (searched "icon", "home screen", "generator" in §9; re-checked 2026-12 in
every revision). Bit 2 is rated above. Bits 1 and 3-15 stay low. Bit 1's source `0x200098e1` also feeds VP `5051`/`50AA`, but neither proves a meaning,
and bits 3-15 reach no LCD field.

### Terminology / discrepancies

- No ~5 min AC-couple engage delay on the ARM (12000XP manual p.43): bit 2 follows on the next control pass. The engaged state is forwarded as IR 597 b2 (`0x2000d810`) in the DSP config push, so any delay would be downstream.
- Modbus PDF "12K hybrid" wording; on the 12000XP the same bit drives the grid/generator display. The register is wider than the Modbus PDF's 0/1, so consumers must mask bit 0 (on both models).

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

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Only bit 0 is shown on the emulated segment LCD (`tools/seg6k.py`, **LCD trace** below); every other
> rating rests on the 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 77 bit 0 | ACInputType | u16 `0x20006b3a` raw | — | p.39 figures: the LCD shows `GRIDA` (utility) or `GRIDB` (generator) as the AC input; bit meaning from the Modbus PDF |
| IR 77 bit 1 | — | u16 `0x20006b3a` raw | — | silent |
| IR 77 bit 2 | — | u16 `0x20006b3a` raw | — | silent |
| IR 77 bit 3 | — | u16 `0x20006b3a` raw | — | silent |
| IR 77 bit 4 | — | u16 `0x20006b3a` raw | — | silent |
| IR 77 bit 5 | — | u16 `0x20006b3a` raw | — | silent |
| IR 77 bits 6-15 | — | u16 `0x20006b3a` raw | — | silent |

**LCD trace** (seeded register RAM → what the panel shows):

| reg | field | LCD trace |
|---|---|---|
| IR 77 bit 0 | ACInputType | grid area: icon 34.08 while set, 34.04 while clear (code `0x08006d7c`); bit 2 adds a page to the grid area's cycle (9 → 10, code `0x08006d34`), not traced further |
