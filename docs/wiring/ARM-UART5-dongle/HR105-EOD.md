# HR 105 — EOD (end-of-discharge SOC)

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | range |
|---|---|---|---|
| HR 105 | EOD (HMI: *On Grid EOD SOC*) | % | spec 10-90; enforced `max(10, HR 125)`..100 |

## Side-effects of writing

**End-of-discharge SOC cutoff** — persisted to config flash and pushed to the DSP
in the config snapshot over USART3 ([`docs/08`](../../08-arm-dsp-config-protocol.md)).
Related on-grid/EPS EOD variants: HR 120 bit6 OnGridEODType, HR 125
SOCLowLimitForEPSDischg (index-only).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 105 | EOD | On-grid end-of-discharge SOC | % | 1 | 0 | yes | very high (HMI `On Grid EOD SOC` 1 % + 12000XP manual p.70 + Modbus PDF); range medium (HMI only) | yes | very high (LCD `On-grid Cut-off(%)` 1 % + 18kPV manual p.48 + Modbus PDF `EOD`; writes 0-90) | yes | very high (LCD trace: setting 12 (area 3 (battery) shows the byte: seeded 1/2/37/86 → 1/2/37/86 %); 6000XP manual p.43 setting 12 `Eod` end-of-discharge SOC up to 90 %, default 15 % (= emulated code default 15); served from byte `0x2000644a` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept from the higher of 10 % and HR 125 up to 100 %; the manual's top is 90 %) | HMI trace | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 105 EOD | Modbus PDF p.20 | `EOD` | the SOC at which discharge is cut, 10-90 % |
|  | 12000XP HMI | `On Grid EOD SOC :` Settings › DisCharge p1/3 (shown when Discharge Control = Use SOC) | editable, whole % |
|  | 12000XP manual p.70 (§16.4, Monitor Center chapter) | `On Grid EOD SOC(%)` | the SOC at which the inverter changes over to on-grid operation (the p.58 LCD figure shows only the Volt sibling) |
|  | 18kPV LCD | `On-grid Cut-off(%)` discharge page (p22, p30) | editable, whole % |
|  | 18kPV manual p.48; LCD Menu Map p.18 | `On-grid Cut-off (%)`; `On-Grid Cut-off (%)/(V)` | when to stop discharging while on-grid, by SOC or voltage |
|  | 6000XP LCD | setting 12 `Eod` (area 3) | shows the byte as % |
|  | 6000XP manual v1.7.3 p.43 | `Eod` setting 12 (Battery Discharge Cutoff) | end-of-discharge SOC, from the off-grid cut-off up to 90 %, default 15 % |
|  | 6000XP manual v1.6.3 p.31 (Installer Settings, Monitor Center chapter) | `On Grid EOD SOC(%)` | stop discharging at this SOC and power the loads from AC; resume once SOC is 10 % above it |
|  | Lux LXP-LB-US 12K manual PDF page 40 (18kPV) | `On-grid Cut-off(%)` | end-of-discharge SOC while on-grid |
|  | Lux SNA-US 6000 manual PDF page 27, 34 (6000XP) | `On-grid CutOff SOC(%)` (portal); `Eod` setting 12 (LCD) | on-grid discharge floor; LCD range from the off-grid cut-off to 90 %, default 15 % |
|  | Monitor Center Overview p.25, p.37 | `On-Grid Cut-Off SOC(%)/Volt(V)` | while on-grid and discharging to the load, discharge stops below this SOC (or voltage) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 105 EOD | On-grid end-of-discharge SOC, whole %: while the grid is present the battery stops discharging at this SOC. The floor is the off-grid cut-off HR 125 (at least 10 %); the top is 100 % on the 12000XP and 6000XP firmware and 90 % on the 18kPV (the Modbus PDF and 6000XP manual say 90). Defaults: 15 % (12000XP, 6000XP), 10 % (18kPV). Only the SOC form is this register; the voltage form is HR 169, and which is used follows Discharge Control (HR 120 bits 4-5). The 6000XP manual's 10 % resume hysteresis is not traced. | adds: the HR 125 floor, per-model range and default, and that the Volt form is a separate register (HR 169) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| EOD (HR 105) | name | `EOD`, cut SOC for discharge (Modbus PDF p.20) | `On Grid EOD SOC :` Settings › DisCharge p1/3, row 5 (shown when Discharge Control = Use SOC) | `On Grid EOD SOC` — battery level at which the unit falls back to grid (12000XP manual p.70 §16.4); 12000XP manual p.58 Fig 14.26 shows only the Volt sibling | very high |
|  | unit / scale | %, 1 | integer %, no decimals (seed 37 → `37%`) | % | very high |
|  | range | 10-90 | HMI editor `sub_08009e9c`: min = HR 125 if ≥ 11 else 10, max 100, step 1. Modbus write (`sub_0801f596` @0x08020ba6): reject if < HR 125, < 10 or > 100 | not stated (12000XP manual p.58, p.70) | medium (HMI editor only, 12000XP manual silent; effective min depends on HR 125). The Modbus PDF's max 90 differs from the firmware's 100: noted below, not a conflict with the model's own sources |
|  | default | — | 15 % (unseeded render; getter boot 15) | not stated for SOC (the Volt sibling defaults 42.0 V) | medium |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c` reads `0x2000c8fa` (settings `+0x9e`, u8), raw (probe `0x34 → 0x34`).
- **HMI end:** editor `sub_08009e9c` points the u8 edit cursor (`0x2000d8b4`) at settings `+0x9e`, menu object `0x20000ed4` = label `On Grid EOD SOC :` (label table built in `sub_08005830`).
- **Render check:** seeded `0x2000c8fa = 37` (with 0x2000c8e2=23, 0x2000c8e4=12) → `On Grid EOD SOC : 37%` on Settings › DisCharge p1.
- **Write validator:** shares the cross-field rule with the HMI: `HR 125 ≤ HR 105 ≤ 100`, floor 10. With HR 125 at its default 15, a write of 10 is rejected — the "one-sided bound" seen black-box (docs/31 Q6) is really this dynamic floor plus a ceiling of **100**, not 90.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 105 106 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 105 | byte `0x20008995` | `5132` high byte | discharge page (p22, p30) `On-grid Cut-off(%)`, u8 3.0 |

Writes accept 0-90 (default 10). The low byte of VP `5132` is the off-grid cut-off, HR 125.

18kPV manual p.48 (Discharge Setting) describes `On-grid Cut-off (%)` as the SOC at which discharge stops while on-grid, and its Discharge-page figure (18kPV manual p.48 figure) shows the same field. With the Modbus PDF's `EOD` that is **very high**. The 18kPV manual gives no range (only the advice to use 20 % with EG4 batteries).

### Terminology / discrepancies

- Modbus PDF `EOD` / "cut SOC for discharge" vs HMI/12000XP manual **On Grid EOD SOC** (18kPV LCD/manual **On-grid Cut-off(%)**) — same setting; it is the *on-grid* floor. The *off-grid* (EPS) floor is HR 125 (`Discharge Cut-off SOC` on the HMI).
- **Corrected:** this file previously listed `On Grid EOD Volt` (default 42.0 V) as HR 105's LCD field. That row is **HR 169** (`OngridEOD_Voltage`, settings `+0xa7`): seeded `0x2000c903 = 489` → `On Grid EOD Volt: 48.9V` in Use Volt mode. `Discharge Cut-off Volt` is HR 100 (`+0x82`, seeded 431 → `43.1V`).
- The SOC/Volt row variant is chosen by Discharge Control (HR 120 bits 4-5) only; with HR 120 bit 6 (OnGridEODType) = 0 the HMI still shows the SOC row when DischgCtrlType = 1.
- **Range:** the Modbus PDF says 10-90; the 12000XP firmware (HMI editor and Modbus write) allows up to 100, the 18kPV up to 90.
- The 12000XP manual's Fig 14.26 shows an older layout (no Recovery Threshold row, different example values) than the 07 image renders.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 105 (EOD):** [`test_dsp_config.c`](../../../tests/test_dsp_config.c) sets `HR_EOD` and confirms it is carried in the config push.
- **DSP config-push grid-charge slot (T10):** the per-block filler packs HR 105 (end-of-discharge SOC %) into the ARM→DSP config frame at block 3 @0x1b (single byte). Differentially verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH` in [`dsppush_contract.py`](../../../tests/dsppush_contract.py)); see [block-03_06-gridcharge-slots.md](../ARM-USART3-DSP/block-03_06-gridcharge-slots.md).
- **Write validation (T04):** [`test_settings_validate.py`](../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../tests/settings_contract.py) — in-range `50` accepted, `9` (< min 10) rejected with Modbus exception 3, but `91` (> spec max 90) is **accepted** — the factory's ceiling is 100 and its floor is `max(10, HR 125)`, see Provenance above ([`docs/31`](../../31-factory-quirks.md) Q6, replicated for parity). Host [`test_settings_validate.c`](../../../tests/test_settings_validate.c).
- **Flash persistence (T03):** HR 105 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 105 | EOD | byte `0x2000644a` raw | `15` | p.43 setting 12 `Eod` end-of-discharge SOC up to 90 %, default 15 % (= emulated code default 15) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 105 | EOD | setting 12 (area 3 (battery) shows the byte: seeded 1/2/37/86 → 1/2/37/86 %) |
