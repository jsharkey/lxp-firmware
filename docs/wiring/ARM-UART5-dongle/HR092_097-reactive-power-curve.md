# HR 92-97 — reactive-power curve (PF / Q(V)) parameters

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md). Spec-only (`idx`) group documented under T26.

| reg | name | unit | note |
|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | 0.1 V (2300-3000) | cos φ(P) curve lock-in grid voltage |
| HR 93 | LockOutGridVForPFCurve | 0.1 V (1500-3000) | cos φ(P) curve lock-out grid voltage |
| HR 94 | LockInPowerForQVCurve | % (0-100) | Q(V) curve lock-in power |
| HR 95 | LockOutPowerForQVCurve | % (0-100) | Q(V) curve lock-out power |
| HR 96 | DelayTimeForQVCurve | main period (0-2000) | Q(V) response delay |
| HR 97 | DelayTimeForOverFDerate | main period (0-1000) | over-frequency load-reduction delay (an active-power parameter, not reactive) |

> **Correction:** this table used to give placeholder names with no units.
> The names, units and ranges above are the Modbus PDF's (p.19-20). **On
> ceaa-07xx none of HR 92-97 is served:** every one reads constant 0 (`reads=[]`).

Reactive-power grid-support **curve parameters** — the voltage lock-in / lock-out
points and delays for the PF(P) / Q(V) grid-code response (the reactive counterpart of
the active-power derate curve). They tune *when* the inverter trims power factor or
injects/absorbs reactive power as grid voltage moves, per the configured grid standard.

## Classification / provenance

**Persisted grid-code setpoints, default off (0).** On the canonical 07 image both
the factory and ours read **0** for HR 92-97 in the bare-boot state (no grid-support
curve provisioned) — they are *not* in the T23 "known-diff: no HR default" set, i.e.
the factory's own power-on value is also 0 (see
[`regsweep_expected.py`](../../../tests/regsweep_expected.py); the group is in the
"match" bucket of the [T23 scoreboard](regsweep-scoreboard.md)). Our firmware does not
yet carry these in its persistence map ([`settings_map.h`](../../../include/inv/settings_map.h)),
so they are a **settings-defaults gap** (T03/T12) should a grid standard that uses them
be selected — not a live or computed register. The exact curve encoding is driven by
the selected `OutputStandard` (HR 16 Language / grid-code), a T19/T26 follow-on.

> **Correction (ceaa-07xx trace):** the factory's 0 for HR 92-97 is not a stored
> default. The holding getter reads **no RAM** for any of them (`reads=[]`), so
> they are constants on this image, and the T23 "match" is trivially 0 == 0.
> Calling them "persisted grid-code setpoints" and a "settings-defaults gap" is
> unsupported for the 12000XP: there is nothing to persist. The link to
> HR 16 / an `OutputStandard` above is also unsupported. HR 16 is `Language`
> per the Modbus PDF, and no trace ties it to these registers.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | cos φ(P) lock-in voltage | V | 0.1 | 1 | no | low | no | medium (firmware: u16 `0x20008984`, writes 0-3000; no LCD field) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 93 | LockOutGridVForPFCurve | cos φ(P) lock-out voltage | V | 0.1 | 1 | no | low | no | medium (firmware: u16 `0x20008986`, writes 0-3000; no LCD field) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 94 | LockInPowerForQVCurve | Q(V) lock-in power | % | 1 | 0 | no | low | no | medium (firmware: u16 `0x20008988`, writes 0-100; no LCD field) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 95 | LockOutPowerForQVCurve | Q(V) lock-out power | % | 1 | 0 | no | low | no | medium (firmware: u16 `0x2000898a`, writes 0-100; no LCD field) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 96 | DelayTimeForQVCurve | Q(V) time delay | main period (unit undefined) | 1 | 0 | no | low | no | medium (firmware: u16 `0x2000898c`, writes 0-65535; no LCD field) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 97 | DelayTimeForOverFDerate | over-frequency derate delay | main period (unit undefined) | 1 | 0 | no | low | no | medium (firmware: u16 `0x2000898e`, writes 0-1000; no LCD field) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

All six **read constant 0 on ceaa-07xx** (not served).

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 92 LockInGridVForPFCurve | Modbus PDF p.19 | `LockInGridVForPFCurve` | cos φ(P) curve lock-in voltage, 0.1 V, 2300-3000 |
| HR 93 LockOutGridVForPFCurve | Modbus PDF p.19 | `LockOutGridVForPFCurve` | cos φ(P) curve lock-out voltage, 0.1 V, 1500-3000 |
| HR 94 LockInPowerForQVCurve | Modbus PDF p.19 | `LockInPowerForQVCurve` | Q(V) lock-in power, %, 0-100 |
| HR 95 LockOutPowerForQVCurve | Modbus PDF p.20 | `LockOutPowerForQVCurve` | Q(V) lock-out power, %, 0-100 |
| HR 96 DelayTimeForQVCurve | Modbus PDF p.20 | `DelayTimeForQVCurve` | Q(V) time delay, "main period", 0-2000 |
| HR 97 DelayTimeForOverFDerate | Modbus PDF p.20 | `DelayTimeForOverFDerate` | delay before over-frequency load reduction, "main period", 0-1000 |
| HR 92-97 | others | — | silent (no screen on any model; no manual, Lux or Monitor Center entry) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 92 LockInGridVForPFCurve | Lock-in grid voltage (0.1 V) of the cos φ(P) curve, by the Modbus PDF. Served only on the 18kPV (writes 0-3000, default 2415); the 12000XP serves constant 0 and the 6000XP doesn't serve it. How the 18kPV uses it is not traced. | — (silent) |
| HR 93 LockOutGridVForPFCurve | Lock-out grid voltage (0.1 V) of the cos φ(P) curve, by the Modbus PDF. 18kPV only (writes 0-3000, default 2300); constant 0 on the 12000XP, not served on the 6000XP. | — (silent) |
| HR 94 LockInPowerForQVCurve | Lock-in power (%) of the Q(V) curve, by the Modbus PDF. 18kPV only (writes 0-100, default 20); constant 0 on the 12000XP, not served on the 6000XP. | — (silent) |
| HR 95 LockOutPowerForQVCurve | Lock-out power (%) of the Q(V) curve, by the Modbus PDF. 18kPV only (writes 0-100, default 5); constant 0 on the 12000XP, not served on the 6000XP. | — (silent) |
| HR 96 DelayTimeForQVCurve | Q(V) response delay, in the Modbus PDF's undefined "main period" unit. 18kPV only (any word accepted, default 0); constant 0 on the 12000XP, not served on the 6000XP. | — (silent) |
| HR 97 DelayTimeForOverFDerate | Delay of the over-frequency active-power derate (an active-power parameter, not reactive), in "main period" units, by the Modbus PDF. 18kPV only (writes 0-1000, default 0); constant 0 on the 12000XP, not served on the 6000XP. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| HR 92-93 | name / unit / range | `LockInGridVForPFCurve` 0.1 V 2300-3000; `LockOutGridVForPFCurve` 0.1 V 1500-3000 (Modbus PDF p.19) | no screen, no label string; no RAM to read | not mentioned (12000XP manual LCD §14, Monitor Center §16 pp.65-72; searched: reactive, power factor, Q(V), lock-in; only the spec sheet's PF 0.99, 12000XP manual p.4) | low (constant 0 on ceaa-07xx) |
| HR 94-95 | name / unit / range | `LockInPowerForQVCurve` / `LockOutPowerForQVCurve`, %, 0-100 (Modbus PDF p.19-20) | — | not mentioned | low (constant 0) |
| HR 96-97 | name / unit / range | `DelayTimeForQVCurve` 0-2000, `DelayTimeForOverFDerate` 0-1000, both in "main period" (Modbus PDF p.20) | — | not mentioned | low (constant 0) |

### Trace evidence

- **Modbus end:** holding getter `sub_0801d48c` cases 92-97 read no RAM. Boot and probe both 0 (`/home/user/trace/hr_ram.txt`). The write verdict is untested: these registers are not in the T24 sweep, and with no RAM there is nothing for `tools/ramxref.py` to cross-reference.
- **HMI end:** none.
- **Render check:** not applicable.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 92 98 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 92-97 are stored in the settings struct (`0x20008984`-`0x2000898e`). The factory defaults are 2415, 2300, 20, 5, 0 and 0. Writes accept the ranges in the summary and refuse anything above. No LCD variable carries them: none of the `51xx` settings VPs reads `0x20008984`-`0x2000898f` (`tools/dwin_vp_trace.py --settings`), and the Advanced page's grid-regulation block shows only the trip levels.

They stay **medium** (firmware trace + Modbus PDF). The 18kPV manual has no setting for them (searched: power factor, reactive, Q(V), cos φ, lock-in, derate, delay). It only gives the reactive adjust range ±0.8 on the spec sheet (18kPV manual p.1) and describes frequency-watt in general terms (p.29).

### Terminology / discrepancies

- HR 97 is an over-frequency **active-power** derate delay, not a reactive-curve parameter, despite this file's grouping.
- "Main period" is undefined in the Modbus PDF.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Whole-surface parity (T23):** HR 92-97 are read on both images from one seeded
  state and diffed in [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py) — they land in the
  **match** bucket (ours == factory == 0 at boot). No focused write-semantics/persistence
  vector yet (they are off by default and grid-code-gated); add one with the grid-code
  work if a standard that drives the reactive curve is wired (hand-off).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | not served (constant, no RAM read) | `0` | silent |
| HR 93 | LockOutGridVForPFCurve | not served (constant, no RAM read) | `0` | silent |
| HR 94 | LockInPowerForQVCurve | not served (constant, no RAM read) | `0` | silent |
| HR 95 | LockOutPowerForQVCurve | not served (constant, no RAM read) | `0` | silent |
| HR 96 | DelayTimeForQVCurve | not served (constant, no RAM read) | `0` | silent |
| HR 97 | DelayTimeForOverFDerate | not served (constant, no RAM read) | `0` | silent |
