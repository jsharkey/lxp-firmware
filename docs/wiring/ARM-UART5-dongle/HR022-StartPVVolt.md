# HR 22 — StartPVVolt (PV start voltage)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | range |
|---|---|---|---|
| HR 22 | StartPVVolt | 0.1 V | 900-5000 |

## Side-effects of writing

**A DSP power-stage setting** — the PV voltage at which the inverter begins
working. Persisted to config flash and pushed to the DSP in the config snapshot
over USART3 ([`docs/08`](../../08-arm-dsp-config-protocol.md)/[`docs/10`](../../10-dsp-config-field-map.md),
[`docs/wiring/ARM-USART3`](../../wiring/ARM-USART3-DSP/README.md)); the ARM does not act on it
itself. **Open:** exact byte offset in the DSP config block.

> **Correction (ceaa-07xx trace):** on the 07 image HR 22 has **no RAM behind it** —
> the holding getter serves a constant (`65`) and every func-`0x06` write is
> rejected with exception 2 (Q7/Q11). So the "persisted and pushed to the DSP"
> description above is the *Modbus PDF's* intent; on this image nothing is stored
> or forwarded via HR 22. Whether the DSP has a PV-start threshold of its own
> (fed some other way) is not traced.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 22 | StartPVVolt | PV start voltage | V | 0.1 | 1 | no | n/a (not served: constant 65; Modbus PDF only) | yes | very high (LCD Advanced › `Vpv start (V)` u16 3.1, i.e. 0.1 V + 18kPV manual p.50 Advanced figure `Vpv start (V)` + Modbus PDF 0.1 V; writes 1400-4500 = 140.0-450.0 V) | no | n/a (not served: constant `65`, no RAM read on ccaa-xx12xx) | HMI trace | — | — | — |

Not served on the 12000XP: **reads constant 65 on ceaa-07xx** (not a voltage) and
is not writable. A downstream map should mark it unsupported / read-only-ignored
for this model.

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 22 StartPVVolt | Modbus PDF p.15 | `StartPVVolt` | PV voltage at which the inverter starts working, 0.1 V, 900-5000 |
|  | 12000XP manual p.4 | — (spec table) | a fixed minimum startup voltage of 100 VDC; a product spec, not a setting |
|  | 18kPV LCD | `Vpv start (V)` Advanced (p19, p54; shown on p27, p46, p55) | editable, one decimal |
|  | 18kPV manual p.50 (Advanced figure); LCD Menu Map p.19 | `Vpv start (V)`; `Vpv Start (V)` | the lowest PV voltage the inverter accepts |
|  | Monitor Center Overview p.19, p.30 | `Start PV Volt (V)` | the PV voltage at which the MPPT starts using solar for loads and charging |

| field | description | vs Monitor Center |
|---|---|---|
| HR 22 StartPVVolt | PV start voltage, in 0.1 V. Served on the 18kPV only: writes take 1400-4500 (140.0-450.0 V), narrower than the Modbus PDF's 900-5000. The 12000XP and 6000XP serve a constant 65 here and the 12000XP refuses writes, so the setting isn't reachable through this register on those models. | adds: the 18kPV range; narrows: on the 12000XP and 6000XP this register doesn't hold it |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| StartPVVolt (HR 22) | name | `StartPVVolt`, PV working start voltage (Modbus PDF p.15) | no screen; no HMI string for it in `reference/strings_xref.csv` | no setting; spec table gives a fixed "min. startup voltage" of 100 VDC (p.4) — a product spec, not a register link | low |
|  | unit / scale | 0.1 V | — | VDC (spec only) | low |
|  | range / default | 900-5000 | — | — | low (factory: constant `65`, writes → exception 2) |

### Trace evidence

- **Modbus end:** holding getter `sub_0801d48c` case 22 reads no RAM (`reads=[]`) and returns a constant `65` (`0x0041`), regardless of probe (`/home/user/trace/hr_ram.txt`). Black-box T24 sweep: writes of 899/900/5000/5001 all `reject:2` ([`wrsem_expected.py`](../../../tests/wrsem_expected.py), [docs/31 Q7/Q11](../../31-factory-quirks.md)).
- **HMI end:** none — no Settings or Data field, no label string.
- **Render check:** not applicable (nothing to render).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 22 23`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 22 | u16 `0x20008902` | `5105` | Advanced (p19, p54) `Vpv start (V)`, u16 3.1 entry field; shown on p27, p46, p55 |

- **Unit:** the LCD shows one decimal, so the register is in 0.1 V.
- **Writes:** 1400-4500 (140.0-450.0 V) are accepted and stored; everything else is refused, including the cold-boot value 0. That is narrower than the Modbus PDF's 900-5000.
- The 18kPV manual's "unit startup voltage 100 VDC" (p.18) is the voltage at which the LCD powers up, not this setting.
- **18kPV manual:** the Advanced-settings figure (18kPV manual p.50) is LCD p19 and shows the `Vpv start (V)` box with its unit. Name and unit are LCD + manual + Modbus PDF (`StartPVVolt`, 0.1 V) = **very high**. The text doesn't describe the setting or give a range, so the 140.0-450.0 V window is firmware-only.

### Terminology / discrepancies

- The 12000XP manual's 100 VDC "min. startup voltage" (p.4) is the same concept the Modbus PDF register would configure (≈ raw `1000` at 0.1 V, inside the Modbus PDF range), but nothing ties it to HR 22 on this image.
- Modbus PDF says writable 900-5000; the 12000XP factory says not implemented (exception 2). Ours implements it — intentional divergence (Q7).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Write probe (T04):** on `ceaa-07xx_vE_260214.bin` a func-`0x06` write to HR 22 returns
  Modbus exception 2 (ILLEGAL_ADDRESS) for any value and a read returns `65` — the
  register appears unimplemented/remapped on this image. Recorded as
  [`docs/31`](../../31-factory-quirks.md) **Q7**; not asserted in the common
  write-semantics test (ours implements HR 22, so the two intentionally differ).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 22 | StartPVVolt | not served (constant, no RAM read) | `65` | silent |
