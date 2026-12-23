# HR 92-97 — reactive-power curve (PF / Q(V)) parameters

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | Power factor curve, lock-in voltage | The power factor curve starts above this grid voltage. **18kPV:** How it is used isn't traced. **XR 60:** Used with HR 59 = 2 and grid type 8. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 93 | LockOutGridVForPFCurve | Power factor curve, lock-out voltage | The power factor curve stops below this grid voltage. **18kPV:** How it is used isn't traced. **XR 60:** Used with HR 59 = 2 and grid type 8. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 94 | LockInPowerForQVCurve | Q(V) curve, lock-in power | The Q(V) curve starts above this output power. **18kPV:** How it is used isn't traced. **XR 60:** Used only with grid type 8. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 95 | LockOutPowerForQVCurve | Q(V) curve, lock-out power | The Q(V) curve stops below this output power. **18kPV:** How it is used isn't traced. **XR 60:** Used only with grid type 8. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 96 | DelayTimeForQVCurve | Q(V) curve, delay | How long the Q(V) curve waits before it responds. **18kPV:** How it is used isn't traced. **XR 60:** It looks like mains cycles. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 97 | DelayTimeForOverFDerate | Over-frequency derating, delay | How slowly the active power follows a high grid frequency. **18kPV:** How it is used isn't traced. **XR 60:** A filter that settles in about this many mains cycles. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- **Only the 18kPV and the XR 60 serve these.** The 12000XP and 6000XP return a constant 0.
- **What they are for, by the Modbus PDF:** the lock-in/lock-out points and delays of the cos φ(P) and Q(V) grid-code curves,
  which set when the inverter trims power factor, or injects or absorbs reactive power, as grid voltage moves.
- **HR 97 is an active-power setting,** the delay of the over-frequency derate, despite this file's grouping.
- **HR 96 and 97 are in "main periods",** a unit the Modbus PDF doesn't define.
- **No model shows any of them on a screen.**

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | — | — | — | no | n/a (not served) | — |
| HR 93 | LockOutGridVForPFCurve | — | — | — | no | n/a (not served) | — |
| HR 94 | LockInPowerForQVCurve | — | — | — | no | n/a (not served) | — |
| HR 95 | LockOutPowerForQVCurve | — | — | — | no | n/a (not served) | — |
| HR 96 | DelayTimeForQVCurve | — | — | — | no | n/a (not served) | — |
| HR 97 | DelayTimeForOverFDerate | — | — | — | no | n/a (not served) | — |

- **Served from:** nothing. The getter returns a constant 0 for all six without reading RAM, so there is nothing to persist.
- **Shown as:** nothing: no screen and no label string.
- **Writes:** refused. Every value tried (21 from 0 to 0xffff, emulated `sub_0801f438`) gets exception 2 and changes no RAM.

### Why these ratings

| field | basis |
|---|---|
| HR 92-97 | **n/a (not served):** constant 0 on `ceaa-07xx`, writes refused. Modbus PDF only (p.19-20). The 12000XP manual doesn't mention them (LCD §14 and Monitor Center §16, pp.65-72; searched: reactive, power factor, Q(V), lock-in); it has only the spec sheet's PF 0.99 (p.4) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 92 98 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | V | 0.1 | 1 | no | medium | Modbus 0-3000; PDF 2300-3000 (2415) |
| HR 93 | LockOutGridVForPFCurve | V | 0.1 | 1 | no | medium | Modbus 0-3000; PDF 1500-3000 (2300) |
| HR 94 | LockInPowerForQVCurve | % | 1 | 0 | no | medium | Modbus 0-100 (20) |
| HR 95 | LockOutPowerForQVCurve | % | 1 | 0 | no | medium | Modbus 0-100 (5) |
| HR 96 | DelayTimeForQVCurve | main period (unit undefined) | 1 | 0 | no | medium | Modbus 0-65535; PDF 0-2000 (0) |
| HR 97 | DelayTimeForOverFDerate | main period (unit undefined) | 1 | 0 | no | medium | Modbus 0-1000 (0) |

| reg | served from | writes accepted | Modbus PDF range |
|---|---|---|---|
| HR 92 | u16 `0x20008984` | 0-3000 | 2300-3000 |
| HR 93 | u16 `0x20008986` | 0-3000 | 1500-3000 |
| HR 94 | u16 `0x20008988` | 0-100 | 0-100 |
| HR 95 | u16 `0x2000898a` | 0-100 | 0-100 |
| HR 96 | u16 `0x2000898c` | 0-65535 | 0-2000 |
| HR 97 | u16 `0x2000898e` | 0-1000 | 0-1000 |

- **Stored** in the settings struct. Writes above the accepted range are refused.
- **Shown as:** nothing. None of the `51xx` settings VPs reads `0x20008984`-`0x2000898f` (`tools/dwin_vp_trace.py --settings`),
  and the Advanced page's grid-regulation block shows only the trip levels.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 92-97 | **medium:** firmware trace + Modbus PDF; no LCD field. The 18kPV manual has no setting for them (searched: power factor, reactive, Q(V), cos φ, lock-in, derate, delay). It only gives the reactive adjust range ±0.8 on the spec sheet (p.1) and describes frequency-watt in general terms (p.29) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | — | — | — | no | n/a (not served) | — |
| HR 93 | LockOutGridVForPFCurve | — | — | — | no | n/a (not served) | — |
| HR 94 | LockInPowerForQVCurve | — | — | — | no | n/a (not served) | — |
| HR 95 | LockOutPowerForQVCurve | — | — | — | no | n/a (not served) | — |
| HR 96 | DelayTimeForQVCurve | — | — | — | no | n/a (not served) | — |
| HR 97 | DelayTimeForOverFDerate | — | — | — | no | n/a (not served) | — |

- **Served from:** nothing. The getter returns a constant 0 for all six without reading RAM.
- **Shown as:** nothing. None is on the emulated segment LCD (`tools/seg6k.py`).

**Why these ratings (6000XP):** not served, so there is no factory field to rate.

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | V | 0.1 | 1 | no | medium | Modbus 0-3000 (2415) |
| HR 93 | LockOutGridVForPFCurve | V | 0.1 | 1 | no | medium | Modbus 0-3000 (2300) |
| HR 94 | LockInPowerForQVCurve | % | 1 | 0 | no | medium | Modbus 0-100 (20) |
| HR 95 | LockOutPowerForQVCurve | % | 1 | 0 | no | medium | Modbus 0-100 (5) |
| HR 96 | DelayTimeForQVCurve | main period (unit undefined) | 1 | 0 | no | medium name, low unit | Modbus 0-65535 (0) |
| HR 97 | DelayTimeForOverFDerate | mains cycles | 1 | 0 | no | medium | Modbus 0-1000 (0) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 92 | `0x2000d608` u16 |
| HR 93 | `0x2000d60a` u16 |
| HR 94 | `0x2000d60c` u16 |
| HR 95 | `0x2000d60e` u16 |
| HR 96 | `0x2000d610` u16 |
| HR 97 | `0x2000d612` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 92 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py reactive`): in mode 2 with grid type 8 the curve starts only above this grid voltage, 0.1 V |
| HR 93 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py response`): with HR 59 = 2 and grid type 8, the mode starts above HR 92 and stops below this voltage |
| HR 94, HR 95 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py response`): with grid type 8, the Q(V) modes start when the output passes HR 94 % and stop below HR 95 %. Other grid types ignore both |
| HR 96 | **medium name, low unit:** black-box on the ARM and DSP together (`tools/xr60_behave.py response`): it delays Q(V) by that many calls, one per mains cycle, and the ARM's SunSpec table turns it into seconds as mains cycles too (300 = 5.00 s at 60 Hz, 6.00 s at 50 Hz). With bit 3 of the DSP's system type set it is a filter that settles in about that many **seconds** instead, so the unit depends on the grid standard |
| HR 97 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py response`): a filter 1/(1 + HR 97/5) on the frequency-derating limit, run once per mains cycle, so it settles in about HR 97 cycles. For grid type 8 it is read as a plain delay (📖) |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | — | — | — | no | n/a (inherited) | Modbus 0-3000 (0) |
| HR 93 | LockOutGridVForPFCurve | — | — | — | no | n/a (inherited) | Modbus 0-3000 (0) |
| HR 94 | LockInPowerForQVCurve | — | — | — | no | n/a (inherited) | Modbus 0-100 (0) |
| HR 95 | LockOutPowerForQVCurve | — | — | — | no | n/a (inherited) | Modbus 0-100 (0) |
| HR 96 | DelayTimeForQVCurve | — | — | — | no | n/a (inherited) | Modbus 0-65535 (5) |
| HR 97 | DelayTimeForOverFDerate | — | — | — | no | n/a (inherited) | Modbus 0-1000 (0) |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 92 LockInGridVForPFCurve | Modbus PDF p.19 | `LockInGridVForPFCurve` | cos φ(P) curve lock-in voltage, 0.1 V, 2300-3000 |
| HR 93 LockOutGridVForPFCurve | Modbus PDF p.19 | `LockOutGridVForPFCurve` | cos φ(P) curve lock-out voltage, 0.1 V, 1500-3000 |
| HR 94 LockInPowerForQVCurve | Modbus PDF p.19 | `LockInPowerForQVCurve` | Q(V) lock-in power, %, 0-100 |
| HR 95 LockOutPowerForQVCurve | Modbus PDF p.20 | `LockOutPowerForQVCurve` | Q(V) lock-out power, %, 0-100 |
| HR 96 DelayTimeForQVCurve | Modbus PDF p.20 | `DelayTimeForQVCurve` | Q(V) time delay, "main period", 0-2000 |
| HR 97 DelayTimeForOverFDerate | Modbus PDF p.20 | `DelayTimeForOverFDerate` | delay before over-frequency load reduction, "main period", 0-1000 |
| HR 92-97 | others | — | silent (no screen on any model; no manual, Lux or Monitor Center entry) |

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: HR 92 LockInGridVForPFCurve, HR 93 LockOutGridVForPFCurve, HR 94 LockInPowerForQVCurve, HR 95 LockOutPowerForQVCurve, HR 96 DelayTimeForQVCurve, HR 97 DelayTimeForOverFDerate.

### Trace evidence (12000XP)

- **Modbus end:** holding getter `sub_0801d48c` cases 92-97 read no RAM (`reads=[]`). Boot and probe both give 0
  (`/home/user/trace/hr_ram.txt`). With no RAM there is nothing for `tools/ramxref.py` to cross-reference.
- **Factory vs ours:** both read 0 at boot, so the group is in the "match" bucket of the
  [T23 scoreboard](regsweep-scoreboard.md) ([`regsweep_expected.py`](../../../tests/regsweep_expected.py)). That match is only
  0 == 0. Our firmware doesn't carry these in its persistence map ([`settings_map.h`](../../../include/inv/settings_map.h)).
- **HMI end and render check:** none, as there is no screen.
- **No link to a grid-standard setting is traced.** HR 16 is `Language` by the Modbus PDF.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Whole-surface parity (T23):** HR 92-97 are read on both images from one seeded
  state and diffed in [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py) — they land in the
  **match** bucket (ours == factory == 0 at boot). No focused write-semantics/persistence
  vector yet (they are off by default and grid-code-gated); add one with the grid-code
  work if a standard that drives the reactive curve is wired (hand-off).

## History

- 2026-12: 12000XP HR 92-97 went from low to n/a (not served): proven to read a constant 0 whatever the state, and to refuse writes.
- **Corrected:** the field names here used to be placeholders with no units. The names, units and ranges are now the Modbus PDF's
  (p.19-20).
- **Corrected:** the 12000XP's 0 was described as a persisted grid-code setpoint, off by default and selected by an
  `OutputStandard` in HR 16, and as a settings-defaults gap (T03/T12) in our firmware. The trace shows constants with nothing
  to persist.
- 2026-12: the GridBOSS section was added.
