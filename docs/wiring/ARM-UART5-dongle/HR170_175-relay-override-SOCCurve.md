# HR 170-175 — unnamed HR 170 (relay-override word) + SOC-curve block (not served)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | Modbus PDF range | 07 boot | note |
|---|---|---|---|---|---|
| HR 170 | *(blank in the Modbus PDF)* | bits | — | 0 | served raw from the AutoTest/manual **relay-override word** `0x2000da6c` |
| HR 171 | SOCCurve_BatVolt1 | 0.1 V | 400-600 | 0 | **not served** (constant 0) |
| HR 172 | SOCCurve_BatVolt2 | 0.1 V | 400-600 | 0 | **not served** |
| HR 173 | SOCCurve_SOC1 | % | 0-100 | 0 | **not served** |
| HR 174 | SOCCurve_SOC2 | % | 0-100 | 0 | **not served** |
| HR 175 | SOCCurve_InnerResistance | mΩ | 0-100 | 0 | **not served** |

- **HR 170** has a row number but no name/unit in the Modbus PDF. On the 12000XP
  the getter returns the 16-bit RAM word `0x2000da6c`, which the relay code uses as
  the **manual/AutoTest relay-command word** (bit 0 → PB3, bit 1 → PA12, bit 4 →
  PB2+PC6; honoured only while the manual flag `0x2000d0e4+0xa9` is set) — see
  [`docs/18`](../../18-power-path-relays.md) and [`docs/16`](../../16-arm-io-map.md).
  It is written by the dongle write handler `sub_0801f596`. No HMI field renders it.
- **HR 171-175** (the 18kPV's voltage→SOC estimation curve for batteries without
  BMS) read constant 0 on ceaa-07xx; no HMI field reads matching RAM.

## Where it lives

| reg | RAM | served as |
|---|---|---|
| HR 170 | `0x2000da6c` (u16) | raw (bit-walk 1:1) |
| HR 171-175 | — | constant 0 (`reads=[]`) |

Readers of `0x2000da6c`: relay drivers `sub_08016ec6`, `sub_08018a7c`, `sub_080187ea`,
`sub_080172d0`, `sub_08016af0`, `sub_08017d24`, `sub_0801b2c0`, `sub_080147ac`, plus
`sub_0803cd88`/`sub_0803dd04` — none in the HMI.

## Side-effects of writing

Writing HR 170 is a **direct relay command** when the manual/AutoTest flag is set
(docs/18). Treat as a factory/service register; do not expose as a user setting.
Write acceptance and bounds are not black-box tested.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 170 | (unnamed) | relay-override command word | bits | 1 | 0 | no | medium (firmware trace only; Modbus PDF row blank, no HMI field, 12000XP manual silent) | no | low (served from `0x20009888`; writes acknowledged and not stored in settings) | no | low (Modbus PDF only: served from u16 `0x20007378` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word) | firmware trace | — | — | — |
| HR 171 | SOCCurve_BatVolt1 | SOC curve battery voltage 1 | V | 0.1 | 1 | no | n/a (reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 172 | SOCCurve_BatVolt2 | SOC curve battery voltage 2 | V | 0.1 | 1 | no | n/a (reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 173 | SOCCurve_SOC1 | SOC curve SOC 1 | % | 1 | 0 | no | n/a (reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 174 | SOCCurve_SOC2 | SOC curve SOC 2 | % | 1 | 0 | no | n/a (reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 175 | SOCCurve_InnerResistance | battery inner resistance | mΩ | 1 | 0 | no | n/a (reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 170 (unnamed) | Modbus PDF p.25 | — (row number only) | no name, unit or meaning |
|  | others | — | silent (no screen on any model; no manual, Lux or Monitor Center entry) |
| HR 171 SOCCurve_BatVolt1 | Modbus PDF p.25 | `SOCCurve_BatVolt1` | first voltage point of a voltage-to-SOC curve; 0.1 V, 40.0-60.0 V |
| HR 172 SOCCurve_BatVolt2 | Modbus PDF p.25 | `SOCCurve_BatVolt 2` | second voltage point; 0.1 V, 40.0-60.0 V |
| HR 173 SOCCurve_SOC1 | Modbus PDF p.25 | `SOCCurve_SOC1` | SOC paired with voltage point 1; %, 0-100 |
| HR 174 SOCCurve_SOC2 | Modbus PDF p.25 | `SOCCurve_SOC2` | SOC paired with voltage point 2; %, 0-100 |
| HR 175 SOCCurve_InnerResistance | Modbus PDF p.25 | `SOCCurve_InnerResistance` | battery internal resistance for the curve; mΩ, 0-100 |

| field | description | vs Monitor Center |
|---|---|---|
| HR 170 (unnamed) | Service-only relay-override command word (our name, e.g. `RelayOverrideCmd`), served raw. On the 12000XP its bits drive relays directly (bit 0 PB3, bit 1 PA12, bit 4 PB2+PC6) only while the manual/AutoTest flag is set; the 18kPV and 6000XP serve and accept a word, but what it drives there is not traced. Not a user setting. | — (silent) |
| HR 171 SOCCurve_BatVolt1 | not served on any model; Modbus PDF meaning: voltage of the first point on a voltage-to-SOC estimation curve. | — (silent) |
| HR 172 SOCCurve_BatVolt2 | not served on any model; Modbus PDF meaning: voltage of the second curve point. | — (silent) |
| HR 173 SOCCurve_SOC1 | not served on any model; Modbus PDF meaning: SOC at the first curve point. | — (silent) |
| HR 174 SOCCurve_SOC2 | not served on any model; Modbus PDF meaning: SOC at the second curve point. | — (silent) |
| HR 175 SOCCurve_InnerResistance | not served on any model; Modbus PDF meaning: battery internal resistance used with the curve, mΩ. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| HR 170 | name | row present, name/unit blank (Modbus PDF p.25) | none | not mentioned (no relay-override or AutoTest setting) | medium (meaning from firmware: relay-command bits, docs/18) |
|  | bits | — | — | — | medium: bit 0 PB3, bit 1 PA12, bit 4 PB2+PC6 (docs/18; pin→function names medium there) |
| SOCCurve_* (HR 171-175) | name / unit | names + units as tabled above (Modbus PDF p.25) | none | not mentioned | low |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c` case 170 reads u16 `0x2000da6c` (bit-walk: each RAM bit 0-15 → same register bit). Cases 171-175 read no RAM.
- **HMI end:** no Settings field-table entry (`0x200008d0`, 122 entries) has a drawer that touches `0x2000da6c`; `tools/ramxref.py 0x2000da6c` lists only relay/control and Modbus functions.
- **Why HR 170 stays medium:** it has no rating signal (no HMI field, nothing in the 12000XP manual), and the Modbus PDF leaves the row blank. Its meaning rests on the firmware trace alone.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 170 176 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

- **HR 170:** served from `0x20009888`. Writes are acknowledged without a settings store; I didn't trace whether they drive relays the way they do on the 12000XP. No LCD VP reads it, and the 18kPV manual has no such setting.
- **HR 171-175:** read constant 0, and every write is refused. The 18kPV manual has no SOC-curve settings (its lead-acid settings on p.48 are absorb/float/derate voltages).

### Terminology / discrepancies

- The Modbus PDF leaves HR 170 unnamed; downstream maps should call it something like `RelayOverrideCmd` and mark it **firmware-trace only**.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **No test yet.** HR 170-175 are not in `wrsem_expected.py` or any contract.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 170 | (unnamed) | u16 `0x20007378` raw | `0` | silent |
| HR 171 | SOCCurve_BatVolt1 | not served (constant, no RAM read) | `0` | silent |
| HR 172 | SOCCurve_BatVolt2 | not served (constant, no RAM read) | `0` | silent |
| HR 173 | SOCCurve_SOC1 | not served (constant, no RAM read) | `0` | silent |
| HR 174 | SOCCurve_SOC2 | not served (constant, no RAM read) | `0` | silent |
| HR 175 | SOCCurve_InnerResistance | not served (constant, no RAM read) | `0` | silent |
