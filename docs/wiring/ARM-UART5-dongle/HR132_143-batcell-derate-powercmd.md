# HR 132-143 — BatCell params / under-frequency derate / 0.1 % power commands

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md). Spec-only (`idx`) group documented under T26.

| reg | name (Modbus PDF) | unit | 12000XP (07 image) |
|---|---|---|---|
| HR 132 | BatCellVoltLow / BatCellVoltHigh (two fields) | 0.1 V each | not served (reads 0) |
| HR 133 | BatCellSerialNum / BatCellParaNum (two fields) | count | **served** from `0x2000cdd8` (low halfword); boot 271 = `0x010F` |
| HR 134 | UVFDerateStartPoint | 0.01 Hz | not served |
| HR 135 | UVFDerateEndPoint | 0.01 Hz | not served |
| HR 136 | OVFDerateRatio | %Pm/Hz | not served |
| HR 137 | SpecLoadCompensate | W | not served |
| HR 138 | ChargePowerPercentCMD | 0.1 % | not served |
| HR 139 | DischgPowerPercentCMD | 0.1 % | not served |
| HR 140 | ACChgPowerCMD | 0.1 % | not served |
| HR 141 | ChgFirstPowerCMD | 0.1 % | not served |
| HR 142 | ForcedDischgPowerCMD | 0.1 % | not served |
| HR 143 | ActivePowerPercentCMD | 0.1 % | not served |

**Corrected (this pass), against the Modbus PDF p.22-23:** HR 132-133 are
battery-cell parameters (cell voltage low/high limits; cells in series/parallel), HR
134-136 are the **under-frequency** derate start/end and a derate slope, HR 137 is the
special-load compensation cap, and HR 138-143 are **0.1 %-resolution power commands**
named charge, discharge, AC-charge, charge-first, forced-discharge and active power —
the earlier "hi-res variants of HR 60 / 64-66 / 74 / 82" mapping is our inference from
the names, not stated by the Modbus PDF, and is unverifiable on this image because the getter
serves none of 138-143.

## Classification / provenance

- **HR 133** is the only register in this block the 07 image implements. The getter
  returns the low 16 bits of the word at `0x2000cdd8` (struct base `0x2000cd5c` `+0x7c`);
  the high 16 bits of that word are served as HR 176. Factory boot 271 = `0x010F`
  is consistent with low byte = 15 cells in series, high byte = 1 in parallel, but the
  byte assignment is not stated by the Modbus PDF and no HMI field shows it. It is the T23
  **"known-diff: no HR default"** ([`regsweep_expected.py`](../../../tests/regsweep_expected.py)) — ours boots `0`.
- **HR 132, 134-143**: the getter reads no RAM (`reads=[]`) — constant 0 on the factory
  (**corrected:** not "default-off settings" / "idle commands"; there is no backing field).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 132 (byte order unstated) | BatCellVoltLow | Battery cell voltage lower limit | V | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | low (served from bytes `0x200089ec`/`0x200089ed`, default 0; every write refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 132 (byte order unstated) | BatCellVoltHigh | Battery cell voltage upper limit | V | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | low (as BatCellVoltLow) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 133 low byte (inferred) | BatCellSerialNum | Battery cells in series | — | 1 | 0 | no | low (served; meaning + byte split from PDF and boot value only) | no | medium (firmware: byte `0x200089ee`; a write needs each byte in 1-200, checked apart (`tools/write6k.py --18kpv`, defaults loaded; was 'roughly 3-198'), and recomputes HR 99/100) | no | medium (firmware bounds + Modbus PDF: writes check the two bytes apart: this byte accepts 15-16 (cells in series of a 48 V LFP pack), which also confirms the byte split (`tools/write6k.py`); served from u32 `0x20006928` + byte `0x20006928` low half; 6000XP manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 133 high byte (inferred) | BatCellParaNum | Battery cells in parallel | — | 1 | 0 | no | low (as above) | no | medium (byte `0x200089ef`; see the low byte) | no | medium (firmware bounds + Modbus PDF: writes check the two bytes apart: this byte accepts 1-10 (cells in parallel), which also confirms the byte split (`tools/write6k.py`); served from u32 `0x20006928` + byte `0x20006928` low half; 6000XP manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 134 | UVFDerateStartPoint | Under-frequency derate start | Hz | 0.01 | 2 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | medium (firmware: u16 `0x200089b2`, writes 0-6000; no LCD field) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 135 | UVFDerateEndPoint | Under-frequency derate end | Hz | 0.01 | 2 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | medium (firmware bounds + Modbus PDF: u16 `0x200089b4`; writes 0 up to HR 134 (`tools/write6k.py --18kpv --after=134=N`: 0-500 after HR 134 = 500, 0-1000 after 1000; only 0 with the defaults), so the end point is held at or below the start point, the derate window the PDF's start/end pair describes; no LCD field) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 136 | OVFDerateRatio | Frequency derate slope | %Pm/Hz | 1 | 0 | no | n/a (not served; PDF name/description disagree) | no | medium (firmware: byte `0x200089a2`, writes 0-100; no LCD field) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 137 | SpecLoadCompensate | Special-load compensation max | W | 1 | 0 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | low (served from u32 `0x20009820`; writes acknowledged and not stored) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 138 | ChargePowerPercentCMD | Charge power percent | % | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0; writes acknowledged and not stored) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 139 | DischgPowerPercentCMD | Discharge power percent | % | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 140 | ACChgPowerCMD | AC-charge power percent | % | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 141 | ChgFirstPowerCMD | Charge-first power percent | % | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 142 | ForcedDischgPowerCMD | Forced-discharge power percent | % | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 143 | ActivePowerPercentCMD | Active power percent | % | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 132 BatCellVoltLow | Modbus PDF p.22 | `BatCellVoltLow` | battery cell voltage lower limit, 0.1 V, 0-200 |
| HR 132 BatCellVoltHigh | Modbus PDF p.22 | `BatCellVoltHigh` | battery cell voltage upper limit, 0.1 V, 0-200 |
| HR 133 BatCellSerialNum | Modbus PDF p.23 | `BatCellSerialNum` | number of cells in series, 0-200 |
| HR 133 BatCellParaNum | Modbus PDF p.23 | `BatCellParaNum` | number of cells in parallel, 0-200 |
| HR 134 UVFDerateStartPoint | Modbus PDF p.23 | `UVFDerateStartPoint` | under-frequency load-reduction start point, 0.01 Hz, 4500-5000 |
| HR 135 UVFDerateEndPoint | Modbus PDF p.23 | `UVFDerateEndPoint` | under-frequency derating end point, 0.01 Hz, 4500-5000 |
| HR 136 OVFDerateRatio | Modbus PDF p.23 | `OVFDerateRatio` | load-shedding slope, %Pm/Hz, 1-100 (described as under-frequency) |
| HR 137 SpecLoadCompensate | Modbus PDF p.23 | `SpecLoadCompensate` | maximum compensation for a specific load, W, 0-65535 |
| HR 138 ChargePowerPercentCMD | Modbus PDF p.23 | `ChargePowerPercentCMD` | charging power percentage, 0.1 %, 0-1000 |
| HR 139 DischgPowerPercentCMD | Modbus PDF p.23 | `DischgPowerPercentCMD` | discharge power percentage, 0.1 %, 0-1000 |
| HR 140 ACChgPowerCMD | Modbus PDF p.23 | `ACChgPowerCMD` | AC charge percentage, 0.1 %, 0-1000 |
| HR 141 ChgFirstPowerCMD | Modbus PDF p.23 | `ChgFirstPowerCMD` | charge-priority percentage, 0.1 %, 0-1000 |
| HR 142 ForcedDischgPowerCMD | Modbus PDF p.23 | `ForcedDischgPowerCMD` | forced-discharge percentage, 0.1 %, 0-1000 |
| HR 143 ActivePowerPercentCMD | Modbus PDF p.23 | `ActivePowerPercentCMD` | inverter active-power percentage, 0.1 %, 0-1000 |
| HR 132-137 | others | — | silent (no screen on any model; no EG4 or Lux manual entry; not in the Monitor Center Overview) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 132 BatCellVoltLow | Cell voltage lower limit per the Modbus PDF, 0.1 V; which byte of HR 132 it is is unstated. Served on the 18kPV only (default 0, every write refused); 12000XP and 6000XP read 0. | — (silent) |
| HR 132 BatCellVoltHigh | Cell voltage upper limit per the Modbus PDF, 0.1 V, the other byte of HR 132. As BatCellVoltLow. | — (silent) |
| HR 133 BatCellSerialNum | Cells in series, a count, inferred to be the low byte (boot `0x010F` = 15 series / 1 parallel). Served on all three models: 6000XP writes take 15-16, 18kPV 1-200 (and rewrite HR 99/100); no screen shows it. | — (silent) |
| HR 133 BatCellParaNum | Cells (strings) in parallel, a count, the high byte. 6000XP writes take 1-10, 18kPV 1-200; no screen. | — (silent) |
| HR 134 UVFDerateStartPoint | Under-frequency derate start frequency, 0.01 Hz. Served on the 18kPV only (writes 0-6000); 12000XP and 6000XP read 0. Derate behaviour not traced. | — (silent) |
| HR 135 UVFDerateEndPoint | Under-frequency derate end frequency, 0.01 Hz, held at or below HR 134 on the 18kPV; 12000XP and 6000XP read 0. | — (silent) |
| HR 136 OVFDerateRatio | Frequency-derate slope, %Pm/Hz (the Modbus PDF's name says over-frequency, its text under-frequency). Served on the 18kPV only, as a byte taking 0-100. | — (silent) |
| HR 137 SpecLoadCompensate | Special-load compensation cap, W (Modbus PDF meaning). Served on the 18kPV only; writes are acknowledged but not stored. | — (silent) |
| HR 138 ChargePowerPercentCMD | not served on any model; Modbus PDF meaning: charge power command, 0.1 % | — |
| HR 139 DischgPowerPercentCMD | not served on any model; Modbus PDF meaning: discharge power command, 0.1 % | — |
| HR 140 ACChgPowerCMD | not served on any model; Modbus PDF meaning: AC-charge power command, 0.1 % | — |
| HR 141 ChgFirstPowerCMD | not served on any model; Modbus PDF meaning: charge-first (PV charge priority) power command, 0.1 % | — |
| HR 142 ForcedDischgPowerCMD | not served on any model; Modbus PDF meaning: forced-discharge power command, 0.1 % | — |
| HR 143 ActivePowerPercentCMD | not served on any model; Modbus PDF meaning: active-power command, 0.1 % | — |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| BatCellVoltLow/High (HR 132) | all | two fields under one register, 0.1 V, 0-200 each (Modbus PDF p.22) | no field; getter `reads=[]` | not mentioned | low |
| BatCellSerialNum/ParaNum (HR 133) | name / unit | two fields, count, 0-200 each (Modbus PDF p.23) | no HMI field; getter serves `0x2000cdd8` bits 0-15 | not mentioned | low |
|  | default | — | factory boot `0x010F` (15 / 1 if low byte = series) | — | low |
| UVFDerate Start/End (HR 134-135) | all | 0.01 Hz, 4500-5000 (Modbus PDF p.23) | getter `reads=[]` | not mentioned | low |
| OVFDerateRatio (HR 136) | all | `%Pm/Hz`, 1-100; name says over-frequency, description says under-frequency (Modbus PDF p.23) | getter `reads=[]` | not mentioned | low |
| SpecLoadCompensate (HR 137) | all | W, 0-65535 (Modbus PDF p.23) | getter `reads=[]` | not mentioned | low |
| *PowerCMD (HR 138-143) | all | 0.1 %, 0-1000 each (Modbus PDF p.23) | getter `reads=[]` | not mentioned | low |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c` @0x0801dc12 (HR 133): `ldr [0x2000cd5c+0x7c]`, keeps bits 8-31, ORs the low byte, returns u16 → the low halfword of `0x2000cdd8`. HR 176's case @0x0801dce0 returns the same word `>> 16`. All other registers in 132-143 read no RAM.
- **HMI end:** none. The HMI functions that write `0x2000cdd8` (`sub_080085e0`, `sub_0800a898`) only touch bits 16-31 (HR 176's half).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 132 144 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

- **Served:** HR 132-137 are served on the 18kPV (on the 12000XP all but HR 133 read 0), but no LCD variable carries any of them.
- **HR 132:** two bytes at `0x200089ec`/`ed`; every write is refused.
- **HR 133:** bytes `0x200089ee`/`ef`. A write is accepted only when both bytes are nonzero and small; a 3-step sample accepted 3-198 in each byte, and the full scan (`tools/write6k.py --18kpv`) shows 1-200, each byte checked apart. An accepted write also rewrites the lead-acid voltages HR 99 (`0x20008990`) and HR 100 (`0x20008910`). That fits a series/parallel cell-count setting that rescales per-cell voltages.
- **HR 134-136:** HR 134 accepts 0-6000. HR 135 must stay at or below HR 134: only 0 with the defaults, 0-4800 after HR 134 = 4800. HR 136 accepts 0-100.
- **HR 137:** served from a u32 at `0x20009820`; writes are acknowledged and not stored.
- **HR 138-143 (power commands) aren't served:** they read 0. HR 138 writes are acknowledged and dropped; HR 139-143 writes are refused.
- **Why the served ones stay medium/low:** no `51xx` settings VP reads `0x200089ec`-`0x200089ef`, `0x200089b2`/`b4`, `0x200089a2` or `0x20009820` (`tools/dwin_vp_trace.py --settings`), and the 18kPV manual has no cell-count, cell-voltage, under-frequency derate or load-compensation setting (searched: cell, series, parallel cells, under-frequency, derate, compensate). The only battery size the 18kPV LCD offers is `Lead capacity(Ah)` on the Advanced page (18kPV manual p.50 figure), which is a capacity, not a cell count. HR 133/134/136 stay **medium** (firmware + Modbus PDF).

### Terminology / discrepancies

- HR 136 `OVFDerateRatio` is described by the Modbus PDF as an *under*-frequency slope while sitting between the UVF start/end points — unresolved Modbus PDF inconsistency.
- The Modbus PDF lists two fields each for HR 132 and HR 133 without stating which is the low byte.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Whole-surface parity (T23):** HR 132-143 are read on both images and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py): HR 133 is a tracked
  **known-diff: no-default**, the rest **match** at 0. Focused vectors (HR 133
  persistence; the hi-res power commands vs their coarse twins) are hand-offs to T03 /
  the power-command work.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 132 (byte order unstated) | BatCellVoltLow | not served (constant, no RAM read) | `0` | silent |
| HR 132 (byte order unstated) | BatCellVoltHigh | not served (constant, no RAM read) | `0` | silent |
| HR 133 low byte (inferred) | BatCellSerialNum | u32 `0x20006928` + byte `0x20006928` low half | `271` | silent |
| HR 133 high byte (inferred) | BatCellParaNum | u32 `0x20006928` + byte `0x20006928` low half | `271` | silent |
| HR 134 | UVFDerateStartPoint | not served (constant, no RAM read) | `0` | silent |
| HR 135 | UVFDerateEndPoint | not served (constant, no RAM read) | `0` | silent |
| HR 136 | OVFDerateRatio | not served (constant, no RAM read) | `0` | silent |
| HR 137 | SpecLoadCompensate | not served (constant, no RAM read) | `0` | silent |
| HR 138 | ChargePowerPercentCMD | not served (constant, no RAM read) | `0` | silent |
| HR 139 | DischgPowerPercentCMD | not served (constant, no RAM read) | `0` | silent |
| HR 140 | ACChgPowerCMD | not served (constant, no RAM read) | `0` | silent |
| HR 141 | ChgFirstPowerCMD | not served (constant, no RAM read) | `0` | silent |
| HR 142 | ForcedDischgPowerCMD | not served (constant, no RAM read) | `0` | silent |
| HR 143 | ActivePowerPercentCMD | not served (constant, no RAM read) | `0` | silent |
