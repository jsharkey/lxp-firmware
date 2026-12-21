# HR 121-125 — Q2_QV / OVFDerateEnd / SOCLowLimitForEPS (Discharge Cut-off SOC)

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md). Spec-only (`idx`) group documented under T26.

| reg | name (Modbus PDF) | unit | note |
|---|---|---|---|
| HR 121 | BusVoltHighEE Q2_QV | Modbus PDF: "0.1V %" (ambiguous) | reactive-curve Q(V) second setpoint — **not served on 12000XP (reads 0)** |
| HR 122-123 | — | — | not in the published map |
| HR 124 | OVFDerateEndPoint | 0.01 Hz | over-frequency derate end point — **not served (reads 0)** |
| HR 125 | SOCLowLimitForEPSDischg | % | off-grid (EPS) discharge cut-off SOC; HMI `Discharge Cut-off SOC :` |

Three grid-support / EPS settings interleaved with two reserved slots: a second
reactive Q(V) curve setpoint (HR 121, the companion of the HR 92-97 reactive curve),
the over-frequency derate **end** point (HR 124, paired with HR 115 `OVFDerateStartPoint`),
and the **EPS low-SOC limit** (HR 125) — the state-of-charge floor at which off-grid
battery discharge stops. Only **HR 125** is implemented on the 07 image.

## Classification / provenance

- **HR 125 (SOCLowLimitForEPSDischg)** is a persisted setting (settings `+0x88`,
  factory boot 15 %). It shows **"known-diff: no HR default"** in the T23 sweep
  ([`regsweep_expected.py`](../../../tests/regsweep_expected.py)) — ours boots `0`:
  a **settings-defaults gap** (T03/T12). It also bounds its siblings: HR 105 and HR 164
  must be ≥ HR 125 (HMI and Modbus alike).
- **HR 121 (Q2_QV)** and **HR 124 (OVFDerateEnd)**: the HR getter reads no RAM
  (`reads=[]`) — constant 0 on the factory (**corrected:** not "default-off params";
  there is no backing field).
- **HR 122-123** are reserved (no register in the published map; getter constant 0).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 121 | Q2_QV | Q(V) curve point 2 (bus-volt-high EE) | V | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx; Modbus PDF unit ambiguous) | no | medium (firmware bounds + Modbus PDF: stored as byte `0x200089a6`, writes 0-80 (`tools/write6k.py --18kpv`), the same 0-80 % window as Q3/Q4 (HR 187/188), which fits the PDF's Q(V) point; no LCD field; 18kPV manual silent; Lux LXP-LB-US 12K manual p.47 Rule 21 Q(V) curve point `Q2`, default 0, in % of nameplate apparent power (−60 to 60): agrees on name and on a % unit, not the Modbus PDF's 0.1 V; Lux's negative half has no firmware counterpart here) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 124 | OVFDerateEndPoint | Over-frequency derate end | Hz | 0.01 | 2 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | medium (firmware: u16 `0x200089be`, default 5200 = 52.00 Hz, writes 5026-6700, above HR 115; no LCD field; 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 125 | SOCLowLimitForEPSDischg | Off-grid discharge cut-off SOC | % | 1 | 0 | yes | very high (HMI `Discharge Cut-off SOC` 1 % + 12000XP manual p.70 + Modbus PDF); range conflict (12000XP manual max 90 vs firmware 100) | yes | very high (LCD `Off-grid Cut-off(%)` 1 % + 18kPV manual p.48 + Modbus PDF; writes 0 up to HR 105) | yes | very high (LCD trace: setting 11 (area 3 (battery) shows the byte: seeded 1/2/37/86 → 1/2/37/86 %); 6000XP manual p.42 setting 11 `CutOFF` cut-off SOC, default 15 % (= emulated code default 15); served from byte `0x20006434` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 0 % up to the lower of HR 105 and HR 164) | HMI trace | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 121 Q2_QV | Modbus PDF p.21 | `BusVoltHighEE Q2_QV` | no description; unit printed `0.1V %`, 4500-5500 |
|  | Lux LXP-LB-US 12K manual p.47 (18kPV) | `Q2` | Rule 21 volt-var curve point, % of nameplate apparent power, −60 to 60, default 0 |
| HR 124 OVFDerateEndPoint | Modbus PDF p.21 | `OVFDerateEndPoint` | over-frequency load-reduction end point, 0.01 Hz, 5000-5200 |
|  | others | — | silent (no screen, no manual entry) |
| HR 125 SOCLowLimitForEPSDischg | Modbus PDF p.21 | `SOCLowLimitForEPSDischg` | SOC low limit for EPS discharge, %, 0 to EOD |
|  | 12000XP HMI | `Discharge Cut-off SOC :` Settings › DisCharge p1/3 (Use SOC) | whole %, default 15 |
|  | 18kPV LCD | `Off-grid Cut-off(%)` discharge page (p22, p30) | whole % entry |
|  | 18kPV manual p.48; LCD Menu Map | `Off-grid Cut-off (%)` / `Off-Grid Cut-off (%)/(V)` | SOC where discharge stops off grid |
|  | 6000XP LCD | setting 11, area 3 | whole % |
|  | 6000XP manual p.42 | setting 11 `CutOFF` | cut-off SOC from 0 up to the on-grid EOD SOC, default 15 % |
|  | Monitor Center Overview p.25, p.37; 18kPV manual v2.4.2 p.46, p.52 | `Off-Grid Cut-Off SOC(%)/Volt(V)` | battery stops discharging below this point while off grid |
|  | Monitor Center: 12000XP manual §16 p.70; 6000XP manual v1.6.3 p.26, p.31 | `Discharge Cut-off SOC(%)` | off-grid stop SOC, ≤ the on-grid cut-off, 0-90 %; 12000XP adds force-charge 3 %, resume after 5 % |

| field | description | vs Monitor Center |
|---|---|---|
| HR 121 Q2_QV | Second point of the Q(V) volt-var curve (Modbus PDF name). Served on the 18kPV only, as a byte accepting 0-80, which fits a % point like HR 187/188 rather than the Modbus PDF's 0.1 V; 12000XP and 6000XP read 0. Unit not traced. | — (silent) |
| HR 124 OVFDerateEndPoint | Over-frequency derate end frequency, 0.01 Hz, paired with HR 115 (start). Served on the 18kPV only (default 52.00 Hz, writes 50.26-67.00 Hz and above HR 115); 12000XP and 6000XP read 0. Derate behaviour not traced. | — (silent) |
| HR 125 SOCLowLimitForEPSDischg | Off-grid (EPS) discharge cut-off SOC, whole %, used when discharge control is by SOC. Must not exceed the on-grid cut-off (HR 105); on the 12000XP and 6000XP also ≤ HR 164. Default 15 % (12000XP, 6000XP). The SOC-mode counterpart of HR 100. | adds: the HR 105 / HR 164 bounds and the code; corrects: the 12000XP firmware's ceiling is 100 %, not 90 %. The 12000XP chapter's force-charge/resume rule maps to HR 253, not this register |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Q2_QV (HR 121) | all | `BusVoltHighEE Q2_QV`, unit `0.1V %`, 4500-5500, no description (Modbus PDF p.21) | no field; getter `reads=[]` | not mentioned | low |
| OVFDerateEndPoint (HR 124) | all | 0.01 Hz, 5000-5200 (Modbus PDF p.21) | no field; getter `reads=[]` | not mentioned | low |
| SOCLowLimitForEPSDischg (HR 125) | name | `SOCLowLimitForEPSDischg`, SOC low limit for EPS discharge (Modbus PDF p.21) | `Discharge Cut-off SOC :` Settings › DisCharge p1/3 row 4 (Use SOC) | `Discharge Cut-off SOC` — off-grid stop SOC, should be ≤ on-grid cut-off (12000XP manual p.70 §16.4) | very high |
|  | unit / scale | % | integer % (seed 12 → `12%`) | % | very high |
|  | range | `0-EOD` | editor `sub_08009e00`: min 0, max `min(HR 105, HR 164, 100)`; Modbus write (`sub_0801f596` @0x08020eba) identical | 0-90 % (12000XP manual p.70) | high on the rule (Modbus PDF "≤ EOD" and 12000XP manual "≤ on-grid" both match firmware); conflict on the absolute max (12000XP manual 90 vs firmware 100) and the extra `≤ HR 164` bound appears in no document |
|  | default | — | 15 % (unseeded render; getter boot 15) | not stated | medium |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c` reads `0x2000c8e4` (settings `+0x88`, u8, raw).
- **HMI end:** editor `sub_08009e00` points the u8 cursor `0x2000d8b4` at `+0x88`, menu object `0x20000e9c` = label `Discharge Cut-off SOC :` (labels set in `sub_08005830`).
- **Render check:** seeded `0x2000c8e4 = 12` → `Discharge Cut-off SOC : 12%` on Settings › DisCharge p1 (Use SOC).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 121 126 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 121 | byte `0x200089a6` | — | — |
| HR 124 | u16 `0x200089be` | — | — |
| HR 125 | byte `0x200089a8` | `5132` low byte | discharge page (p22, p30) `Off-grid Cut-off(%)`, u8 3.0 |

- **Served here:** these registers read 0 on the 12000XP image, but the 18kPV serves them.
- **HR 125's write limit** is 0-10 with the defaults loaded, so the off-grid cut-off may not exceed the on-grid one (HR 105, default 10).
- **HR 124** must lie above the derate start (HR 115).
- **18kPV manual:** p.48 (Discharge Setting) describes `Off-grid Cut-off (%)` as the SOC at which discharge stops off-grid, and the 18kPV manual p.48 figure shows the field next to `On-grid Cut-off(%)`. LCD + 18kPV manual + Modbus PDF: HR 125 is **very high**. HR 121 and HR 124 have no mention (searched: Q(V), reactive, bus voltage, over-frequency, derate) and no `51xx` settings VP reads `0x200089a6` or `0x200089be`, so they stay low / medium.

### Terminology / discrepancies

- Modbus PDF "SOC low limit for **EPS** discharge" vs 12000XP HMI/manual "**Discharge Cut-off** SOC" and 18kPV LCD/manual "**Off-grid Cut-off(%)**" — same setting. Its volt sibling `Discharge Cut-off Volt` is HR 100 `CutVoltForDischg` (seeded `0x2000c8de = 431` → `43.1V`).
- The 12000XP manual's resume behaviour for this cut-off ("force charge 3 %, restore after 5 %") corresponds on the 07 image to the HMI `Recovery Threshold SOC` (served by HR 253, default 10 %), see [HR162_165](HR162_165-BatLow-discharge-cutoff.md).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Whole-surface parity (T23):** HR 121-125 are read on both images and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py): HR 125 is a tracked
  **known-diff: no-default** (ours boots 0), HR 121/124 match at 0. Adding HR 125 to the
  T03 persistence vectors (EPS low-SOC floor) is the natural follow-on.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 121 | Q2_QV | not served (constant, no RAM read) | `0` | silent |
| HR 124 | OVFDerateEndPoint | not served (constant, no RAM read) | `0` | silent |
| HR 125 | SOCLowLimitForEPSDischg | byte `0x20006434` raw | `15` | p.42 setting 11 `CutOFF` cut-off SOC, default 15 % (= emulated code default 15) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 125 | SOCLowLimitForEPSDischg | setting 11 (area 3 (battery) shows the byte: seeded 1/2/37/86 → 1/2/37/86 %) |
