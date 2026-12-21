# IR 60-63 — FaultCode / WarningCode (32-bit bitfields)

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. See
> the [index](registers.md).

| reg | name | note |
|---|---|---|
| IR 60 | FaultCode L | fault bitfield, low word |
| IR 61 | FaultCode H | fault bitfield, high word |
| IR 62 | WarningCode L | warning bitfield, low word |
| IR 63 | WarningCode H | warning bitfield, high word |

Each is a **32-bit bitfield** (bit *n* = fault/warning *n*). 32-bit values use the
dongle's word+byte-swapped encoding (see [index](registers.md)).

## Where the data comes from

**The USART2 bank — the safety CPU's cross-check result**, relayed over USART2.
This is the ARM-side proof that the USART2 peer is the safety CPU
([`docs/30`](../../30-safety-cpu-arm-handoff.md), [`docs/33`](../../33-usart2-telemetry-bank.md)):

| served as | internal word | from bank | frame off |
|---|---|---|---|
| IR 60/61 FaultCode | `STATUS+0x88` | `BANK+0xd0` | frame `+5` |
| IR 62/63 WarningCode | `STATUS+0x8c` | `BANK+0xd4` | frame `+9` |

The classifier (`sub_0801a678` on the 07 image; `sub_0801b480` is the 05-series
address older notes used) merges each relayed word with an ARM-local
accumulator before serving it. Exact composition on ceaa-07xx (static trace, this pass):

- `FaultCode = (BANK+0xd0 & ~0x00020001) | (local 0x2000d808 & 0x00020001)` — bits 0/17 are **only** ARM-local; then **bit 16 (E016)** is set if `BANK+0xb8` has bit 22 or 23 set *or* the relayed word has bit 16, else cleared; then, only while the HR 18 byte (`0x2000d185`) equals 6, bits 8/9/10/15 and 28/29 are OR-ed in from `BANK+0xb4` bits 0/1/2/7 and 12/13 (bit 9 also from `0x2000d6f0+0x16 == 1`).
- `WarningCode = (BANK+0xd4 & ~0x3ff) | (local 0x2000d80c & 0x3ff)` — bits 0-9 are **only** ARM-local, bits 10-31 only relayed. Most bits pass through verbatim; a few are set
locally:

- **Faults:** bits 0 (E000) and 17 (E017) are set by the ARM; **E027 (bit 27) is
  the frame's own bit** — it is the safety CPU's "sample mismatch" verdict.
- **Warnings:** grid warnings **W016/17/18** (bits 16-18, and the other high bits)
  come from the frame; low bits 0-9 incl. **W008** (FW-version mismatch) are
  **ARM-computed** (W008 from the version compare, [`HR009_010-FW-versions`](HR009_010-FW-versions.md)).

> **Over-temperature bits (W013, E025): relayed, not ARM-computed.** No ARM image compares a
> temperature with the manuals' warning/fault limits (12000XP T1 87/95 °C, T2 90/105 °C; 6000XP
> 87/92 °C). On the 12000XP, W013 (warning bit 13) and E025 (fault bit 25) come from the USART2 bank
> as shown above. On the 18kPV, E025 comes from the telemetry frame (that model has no over-temp
> warning bit). On the 6000XP, both come from its USART1/USART2 frames, and the ARM can also set E025
> itself, but only from a sensor-plausibility check (`sub_080143ac`). Evidence and fan side-effects:
> [IR 64-67, who raises them](IR064_067-temperatures.md#over-temperature-warning-and-fault-who-raises-them).

> **Fault/warn order (corrected per [`docs/33`](../../33-usart2-telemetry-bank.md)).**
> Earlier drafts (docs/30) swapped which bank word was fault vs warn; the table
> above is the corrected mapping (fault = `BANK+0xd0`, warn = `BANK+0xd4`).

## Fault codes (E000-E031) — spec Table 10

| bit | fault | bit | fault |
|---|---|---|---|
| 0 | E000 Internal communication fault 1 | 16 | E016 Relay check fault |
| 1 | E001 Model fault | 17 | E017 Internal communication fault 2 |
| 2 | E002 rsvd | 18 | E018 Internal communication fault 3 |
| 3 | E003 rsvd | 19 | E019 BUS voltage high |
| 4 | E004 rsvd | 20 | E020 EPS connection fault |
| 5 | E005 rsvd | 21 | E021 PV voltage high |
| 6 | E006 rsvd | 22 | E022 Over-current protection |
| 7 | E007 rsvd | 23 | E023 Neutral fault |
| 8 | E008 Paralleling CAN comm lost | 24 | E024 PV short |
| 9 | E009 Master unit lost in parallel | 25 | E025 Radiator temperature out of range |
| 10 | E010 Multiple master units in parallel | 26 | E026 Internal fault |
| 11 | E011 AC input inconsistent in parallel | **27** | **E027 Sample inconsistent between Main CPU and redundant CPU** |
| 12 | E012 UPS short | 28 | E028 rsvd |
| 13 | E013 Reverse current on UPS output | 29 | E029 rsvd |
| 14 | E014 BUS short | 30 | E030 rsvd |
| 15 | E015 Grid phases inconsistent (3ph parallel) | 31 | E031 Internal communication fault 4 |

> **E027** confirms the safety-CPU architecture from the spec side: the inverter's
> own documented fault is a "Main CPU vs redundant CPU sample mismatch". See
> [`docs/wiring/DSP-SCI-C`](../../wiring/DSP-SCI-C-safety.md) and [`docs/29`](../../29-safety-cpu.md).

## Warning codes (W000-W031) — spec Table 10

| bit | warning | bit | warning |
|---|---|---|---|
| 0 | W000 Battery communication failure | 16 | W016 Grid power outage |
| 1 | W001 AFCI communication failure | 17 | W017 Grid voltage out of range |
| 2 | W002 AFCI high | 18 | W018 Grid frequency out of range |
| 3 | W003 Meter communication failure | 19 | W019 rsvd |
| 4 | W004 Charge & discharge forbidden by battery | 20 | W020 PV insulation low |
| 5 | W005 Auto test failed | 21 | W021 Leakage current high |
| 6 | W006 rsvd | 22 | W022 DCI high |
| 7 | W007 LCD communication failure | 23 | W023 PV short |
| **8** | **W008 FW version mismatching** | 24 | W024 rsvd |
| 9 | W009 Fan stuck | 25 | W025 Battery voltage high |
| 10 | W010 rsvd | 26 | W026 Battery voltage low |
| 11 | W011 Parallel number out of range | 27 | W027 Battery open circuit |
| 12 | W012 rsvd | 28 | W028 EPS overload |
| 13 | W013 rsvd | 29 | W029 EPS voltage high |
| 14 | W014 rsvd | 30 | W030 Meter reverse connection |
| 15 | W015 Battery reverse connection | 31 | W031 DCV high |

> **W008** (bit 8) is the version-mismatch warning the ARM computes locally from
> the per-processor FW-version bytes — see
> [`HR009_010-FW-versions`](HR009_010-FW-versions.md).

The internal DTC (IR 6) and the BMS fault/warn words (IR 99/100) are separate —
see [`IR006-InternalFault`](IR006-InternalFault.md) and
[`IR081_106-BMS`](IR081_106-BMS.md). The firmware's own enum lives in
[`include/inv/faults.h`](../../../include/inv/faults.h).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv); 6000XP columns: ccaa-xx12xx, see [6000XP serving](#6000xp-serving-ccaa-xx12xx).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 60 | FaultCode L | Fault bitfield, bits 0-15 | — (bitfield) | 1 | 0 | yes | very high (word: HMI `FaultCode:` hex + Fault Status + 12000XP manual pp.51-52 + Modbus PDF; per-bit ratings below) | yes | very high (word: LCD `FaultCode` hex + Fault status bits + 18kPV manual pp.69-70 + Modbus PDF; per-bit ratings in 18kPV) | yes | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' state classifier give the same served value in 300/300 runs, non-zero in 300 (`tools/parity6k.py classify`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: high (LCD trace: area 4 (code field) shows the number of the set bit: seeding single bits 0-15 of u32 `0x20006bcc` (this register's half) shows codes `00`-`15`, the manual's fault-code numbering; it takes priority over the warning code, and several set bits cycle; 6000XP manual p.57-59 §13.3 fault-code table (codes 00-31, shown as the 2-digit code with the fault icon, p.38 area 4); served from u32 `0x20006bcc` low half; `tools/seg6k.py`) | HMI trace | yes (header `Error:NN`) | yes (status icon VP `5010`: `Error` if any fault bit, else `Notice` if any warning bit, else `Normal`) | yes (area 4 (code field), fault code; LCD traced) |
| IR 61 | FaultCode H | Fault bitfield, bits 16-31 | — (bitfield) | 1 | 0 | yes | very high (as IR 60) | yes | very high (as IR 60) | yes | high (LCD trace: area 4 (code field) shows the number of the set bit: seeding single bits 16-31 of u32 `0x20006bcc` (this register's half) shows codes `16`-`31`, the manual's fault-code numbering; it takes priority over the warning code, and several set bits cycle; 6000XP manual p.57-59 §13.3 fault-code table (codes 00-31, shown as the 2-digit code with the fault icon, p.38 area 4); served from u32 `0x20006bcc` high half; `tools/seg6k.py`) | HMI trace | yes (header `Error:NN`) | yes (status icon VP `5010`: `Error` if any fault bit, else `Notice` if any warning bit, else `Normal`) | yes (area 4 (code field), fault code; LCD traced) |
| IR 62 | WarningCode L | Warning bitfield, bits 0-15 | — (bitfield) | 1 | 0 | yes | very high (word: HMI `AlarmCode:` hex + Alarm Status + 12000XP manual pp.51-52 + Modbus PDF; per-bit ratings below) | yes | very high (word: Modbus PDF `WarningCode` = LCD `AlarmCode` + Alarm status bits + 18kPV manual pp.71-72; per-bit ratings in 18kPV) | yes | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' state classifier give the same served value in 300/300 runs, non-zero in 293 (`tools/parity6k.py classify`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: high (LCD trace: area 4 (code field), shown when the fault word is zero; seeding single bits 0-15 of u32 `0x20006bd0` (this register's half, fault word held at 0) shows codes `00`-`15`, the manual's warning-code numbering; `sub_08006294` draws the fault word when it is non-zero, else the warning word, as the number of a set bit (`sub_08005804` finds it) and steps to the next set bit every 7 redraws (`tools/seg6k.py codes`); 6000XP manual p.55-56 §13.2 warning-code table (codes 00-31, shown as the 2-digit code with the warning icon, p.38 area 4); the emulated boot shows `06`, its bit 6 = manual W06 `RSD Active`; served from u32 `0x20006bd0` low half; `tools/seg6k.py`) | HMI trace | yes (header `Warning:NN`) | yes (status icon VP `5010`: `Error` if any fault bit, else `Notice` if any warning bit, else `Normal`) | yes (area 4 (code field), warning code when no fault; LCD traced) |
| IR 63 | WarningCode H | Warning bitfield, bits 16-31 | — (bitfield) | 1 | 0 | yes | very high (as IR 62) | yes | very high (as IR 62) | yes | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' state classifier give the same served value in 300/300 runs, non-zero in 300 (`tools/parity6k.py classify`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: high (LCD trace: area 4 (code field), shown when the fault word is zero; seeding single bits 16-31 of u32 `0x20006bd0` (this register's half, fault word held at 0) shows codes `16`-`31`, the manual's warning-code numbering, except bit 27; `sub_08006294` draws the fault word when it is non-zero, else the warning word, as the number of a set bit (`sub_08005804` finds it) and steps to the next set bit every 7 redraws (`tools/seg6k.py codes`); bit 27 (manual W27 `Battery open`) instead opens setting 17 `Battery Wakeup` (screen mode 79, code field `17`) when a battery type is set: `sub_08014520` raises flag bit 29 of `0x200071a8` and `sub_08007304` switches the screen; 6000XP manual p.55-56 §13.2 warning-code table (codes 00-31, shown as the 2-digit code with the warning icon, p.38 area 4); the emulated boot shows `06`, its bit 6 = manual W06 `RSD Active`; served from u32 `0x20006bd0` high half; `tools/seg6k.py`) | HMI trace | yes (header `Warning:NN`) | yes (status icon VP `5010`: `Error` if any fault bit, else `Notice` if any warning bit, else `Normal`) | yes (area 4 (code field), warning code when no fault; LCD traced) |

"Traced" here means the word itself (RAM ⇄ HMI/LCD field); the per-bit names are rated separately below.
The word ratings were high before the re-rating pass. They're very high now because the
"error"/"alarm" wording differences are terminology only: all three sources mean the same
32-bit fault/warning word, and every fault bit's label and all warning bits' labels except bit 9 (table-traced) have now been rendered on the 12000XP (below).

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 60-61 FaultCode | Modbus PDF p.9 (Table 10 pp.27-28) | `FaultCode L` / `FaultCode H` | low and high words; bits per the fault-code table |
|  | 12000XP HMI | `FaultCode:` Data › Other row 3; Notice › Fault Status | 32-bit hex, high word first; Fault Status names each set bit |
|  | 12000XP manual p.51-52, pp.74-75 | `FaultCode` (Other Tab, Fig 14.13); `Fault Status Tab` (Fig 14.14); Table 17.1 E000-E031 | the inverter's error code; the tab shows the active fault code; the table names each E-code |
|  | 18kPV LCD | `FaultCode` Data › Other (p16); Fault status (p48); Fault record (p17, p39) | 4-byte hex; one icon per bit by name; the last 20 events with time |
|  | 18kPV manual pp.69-70 | `Faults on the LCD and Fault List` | fault names with causes; a red dot marks an active one |
|  | 6000XP LCD | no text label: area 4 code field, fault icon | the number of the set fault bit, 2 digits; several set bits cycle |
|  | 6000XP manual pp.57-59 (§13.3) | `FAULT CODES` | codes 00-31 with causes; shown as the 2-digit code with the fault icon (p.38 area 4) |
|  | Lux SNA-US 12K manual p.30-31 (12000XP) | `Other` page; `Fault` page | the inverter error code; the Fault page shows the active fault code |
|  | Monitor Center Overview p.6-7, p.15 | `Status` (red = fault); `Event History` (`Fault` events) | the status colour shows a fault; fault events are listed with a timeline |
| IR 62-63 WarningCode | Modbus PDF p.9 (Table 10 pp.27-28) | `WarningCode L` / `WarningCode H` | low and high words; bits per the warning-code table |
|  | 12000XP HMI | `AlarmCode:` Data › Other row 4; Notice › Alarm Status | 32-bit hex, high word first; Alarm Status names each set bit |
|  | 12000XP manual p.51-52, pp.74-75 | `AlarmCode` (Other Tab); `Alarm Status Tab` (Fig 14.15); W000-W031 | the inverter's alarm code; the tab shows the active alarm; the table names each W-code |
|  | 18kPV LCD | `AlarmCode` Data › Other (p16); Alarm status (p49); Alarm record (p18, p40) | as for the fault word |
|  | 18kPV manual pp.71-72 | `Alarm on the LCD and Alarm List` | alarm names with causes; a yellow dot marks an active one |
|  | 6000XP LCD | no text label: area 4 code field, warning icon | the number of the set warning bit, shown only while no fault bit is set |
|  | 6000XP manual pp.55-56 (§13.2) | `WARNING CODES` | codes 00-31 with causes; the 2-digit code with the warning icon |
|  | Lux SNA-US 12K manual p.30-31 (12000XP) | `Other` page; `Alarm` page | the inverter alarm code; the Alarm page shows the active alarm |
|  | Monitor Center Overview p.6-7, p.15 | `Status` (orange = `Notice` or `Warning`); `Event History` (`Notice` events) | the status colour shows a warning-level event; such events are listed with a timeline |

| field | description | vs Monitor Center |
|---|---|---|
| IR 60 FaultCode L | Low word (bits 0-15) of the 32-bit fault word: bit n set = the fault with that number active (bit 16 = E016) (the Modbus PDF's Table 10 numbering, which every model's screen follows). The word comes mostly from another processor over a serial link; on the 12000XP bits 0 and 17 are set by the ARM itself. Per-bit names and model differences are in the bit tables below. | adds: the bit-level encoding (the Monitor Center shows only a fault status and event list) |
| IR 61 FaultCode H | High word (bits 16-31) of the same fault word as IR 60. | adds: as IR 60 |
| IR 62 WarningCode L | Low word (bits 0-15) of the 32-bit warning word, which the 12000XP and 18kPV screens call `AlarmCode`: bit n set = the warning with that number (bit 8 = W008). On the 12000XP bits 0-9 are computed by the ARM (e.g. W008, firmware-version mismatch) and the rest relayed. | adds: the bit-level encoding; the Monitor Center calls these events `Notice` or `Warning` |
| IR 63 WarningCode H | High word (bits 16-31) of the same warning word as IR 62. | adds: as IR 62 |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| FaultCode (IR 60/61) | name | `FaultCode L/H`, see fault table (Modbus PDF p.9; Table 10 pp.27-28) | `FaultCode:` Data › Other row 3; Notice › Fault Status lists set bits by name | `FaultCode` = inverter error code (12000XP manual p.51, Fig 14.13); Notice Fault Status tab (12000XP manual p.52) | very high (wording: "error" vs "fault", see Terminology) |
|  | format | 32-bit, word+byte swapped on the wire | 32-bit hex `HHHH LLLL` (high word first = IR 61 then IR 60), fmt 14 | E-codes `E000`-`E031` | very high |
| WarningCode (IR 62/63) | name | `WarningCode L/H` (Modbus PDF p.9; Table 10) | `AlarmCode:` Data › Other row 4; Notice › Alarm Status | `AlarmCode` = inverter alarm code (12000XP manual p.51); Alarm Status tab (12000XP manual p.52) | very high (**warning vs alarm**, see Terminology) |
|  | format | 32-bit | 32-bit hex, fmt 14 | W-codes `W000`-`W031` | very high |

**Fault bit names.** HMI label = Notice › Fault Status, **rendered one bit at a time**
(re-rating pass, 2026-12; see Trace evidence). The labels match the Data-tab fault-flag rows,
which are in bit order. Manual = 12000XP manual §17.1, Table 17.1 (pp.74-75):

| bit | Modbus PDF (Table 10) | HMI label (rendered) | 12000XP manual | rating |
|---|---|---|---|---|
| 0 | Internal comm fault 1 | `ComLossCtrl` | E000 internal communication | very high |
| 1 | Model fault | `ModelFail` | E001 model fault | very high |
| 2 | rsvd | `BatOnMosFail` | — | medium (HMI only; 12000XP manual silent; Modbus PDF rsvd). Was conflict |
| 3 | rsvd | `CT Fail` | E003 CT fail | high (Modbus PDF rsvd) |
| 4-7 | rsvd | `FaultCode5`-`FaultCode8` (placeholders) | — | very high (unused) |
| 8 | Parallel CAN comm lost | `ParaCANFault` | E008 CAN communication | very high |
| 9 | Master lost in parallel | `MasterLoss` | E009 no master | very high |
| 10 | Multiple masters | `MasterNumWrong` | E010 multi master | very high |
| 11 | AC input inconsistent (parallel) | `AcConsistent` | — (the manual has a *warning* W019 of that meaning) | medium (HMI + Modbus PDF; 12000XP manual silent on E011) |
| 12 | UPS short | `EpsShortCircuit` | E012 off-grid short circuit | very high |
| 13 | Reverse current on UPS | `EpsPowerReversed` | E013 UPS reverse current | very high |
| 14 | BUS short | `BusShortCircuit` | E014 bus short circuit | very high |
| 15 | Grid phases inconsistent | `SysPhaseWrong` | E015 phase error (3-ph) | very high |
| 16 | Relay check | `RelayFault` | E016 relay fault | very high |
| 17 | Internal comm fault 2 | `ComLossMppt` | E017 internal communication | high — see discrepancy |
| 18 | Internal comm fault 3 | `CtrlLossCom` | E018 internal communication | very high |
| 19 | BUS voltage high | `VbusOverRange` | E019 bus voltage too high | very high |
| 20 | EPS connection fault | `EpsConnectFault` | E020 LOAD connection fault | very high |
| 21 | PV voltage high | `PVVoltHigh` | E021 PV voltage too high | very high |
| 22 | Over-current protection | `HardOverCurr` | E022 hardware over-current | very high |
| 23 | Neutral fault | `NeutralFault` | E023 neutral fault | very high |
| 24 | PV short | `PVShortCircuit` | E024 PV short | very high |
| 25 | Radiator temp out of range | `TemprOverRange` | E025 temperature over range | very high |
| 26 | Internal fault | `BusSampleFail` | E026 internal fault | high (HMI more specific) |
| 27 | Main/redundant CPU sample inconsistent | `Inconsistant` | — (not in the 12000XP manual) | medium (HMI + Modbus PDF; 12000XP manual silent) |
| 28 | rsvd | `SynLoss` | E028 sync signal lost (parallel) | high (Modbus PDF rsvd) |
| 29 | rsvd | `SynTrigLoss` | E029 sync trigger lost | high (Modbus PDF rsvd) |
| 30 | rsvd | `FaultCode31` (placeholder) | — | very high (unused) |
| 31 | Internal comm fault 4 | `MpptLossCom` | E031 internal communication | very high |

**Warning bit names.** HMI label = Notice › Alarm Status, **rendered one bit at a time**
(re-rating pass) for every bit except 2 and 9. Those two are recomputed by the firmware every
pass, so a seed doesn't survive: bit 2 was rendered earlier from its own arc path (below), and
bit 9 is table-traced only. The Alarm Status labels come from a 32-row table (fmt 13) that
follows the fault-flag rows in RAM, in bit order. Manual = 12000XP manual §17.2, Table 17.2 (pp.75-76).
Before this pass, only W001/W002/W006/W008 had a 12000XP HMI label. The rest were low (Modbus PDF only).

| bit | Modbus PDF (Table 10) | HMI label (rendered) | 12000XP manual | rating |
|---|---|---|---|---|
| 0 | Battery comm failure | `BatComFail` | W000 communication failure with battery | very high |
| 1 | AFCI comm failure | `AfciComFail` | W001 AFCI Com failure | very high |
| 2 | AFCI high | `AfciHigh` (rendered from the arc latch, see below) | W002 AFCI High | very high |
| 3 | Meter comm failure | `MeterComFail` | W003 meter communication failure | very high |
| 4 | Charge/discharge forbidden by battery | `BatMsgFail` | W004 battery BMS fault | high (the HMI and the manual both mean a fault reported by the battery; the Modbus PDF's "forbidden" wording differs) |
| 5 | Auto test failed | `AutoTestFail` | — | medium (HMI + Modbus PDF; 12000XP manual silent) |
| 6 | rsvd | `RsdActive` | W006 RSD active | high (Modbus PDF rsvd, wrong for the 12000XP) |
| 7 | LCD comm failure | `EepromReadFail` | W007 LCD communication fault | **conflict** (HMI label ≠ 12000XP manual and Modbus PDF) |
| 8 | FW version mismatch | `FwMismatch` | W008 firmware mismatch | very high (the firmware computes it from the version compare) |
| 9 | Fan stuck | `FanStuck` (table-traced; seed overwritten) | W009 fan stuck | very high |
| 10 | rsvd | `WarnCode10` (placeholder) | — | very high (unused) |
| 11 | Parallel number out of range | `Rsvd11` (placeholder) | W011 stack overflow | **conflict** (HMI reserved; 12000XP manual and Modbus PDF name two different things) |
| 12 | rsvd | `BatOnMos` | — | medium (HMI only) |
| 13 | rsvd | `OverTempr` | W013 over temperature | high (Modbus PDF rsvd) |
| 14 | rsvd | `WarnCode14` (placeholder) | W014 multi-master set in parallel | **conflict** (HMI placeholder vs 12000XP manual) |
| 15 | Battery reverse connection | `BatReverse` | W015 Bat reverse | very high |
| 16 | Grid power outage | `NoAC` | — | medium (HMI + Modbus PDF; 12000XP manual silent) |
| 17 | Grid voltage out of range | `ACVAbnormal` | W017 AC voltage out of range | very high |
| 18 | Grid frequency out of range | `ACFAbnormal` | W018 AC frequency out of range | very high |
| 19 | rsvd | `WarnCode20` (placeholder) | W019 AC inconsistent in parallel | **conflict** (HMI placeholder vs 12000XP manual) |
| 20 | PV insulation low | `ISOLow` | W020 PV isolation low | very high |
| 21 | Leakage current high | `GFCIHigh` | — | medium (HMI + Modbus PDF; 12000XP manual silent) |
| 22 | DCI high | `DCIHigh` | W022 DC injection high | very high |
| 23 | PV short | `PVShortCircuit` | — | medium (HMI + Modbus PDF; 12000XP manual silent) |
| 24 | rsvd | `GfciModuleFail` | — | medium (HMI only) |
| 25 | Battery voltage high | `BatVoltHigh` | W025 battery voltage high | very high |
| 26 | Battery voltage low | `BatVoltLow` | W026 battery voltage low | very high |
| 27 | Battery open circuit | `BatOpen` | W027 battery open | very high |
| 28 | EPS overload | `OverLoad` | W028 inverter overload | very high (wording) |
| 29 | EPS voltage high | `OutputVoltHigh` | W029 inverter voltage high | very high (wording) |
| 30 | Meter reverse connection | `MeterReversed` | — | medium (HMI + Modbus PDF; 12000XP manual silent) |
| 31 | DCV high | `DCVHigh` | W031 load VDC high | very high (wording) |

**W001 / W002 (AFCI, bits 1 and 2):** both are ARM-local (`0x2000d80c`), driven by the UART4
AFCI task ([`IR140_152-AFCI`](IR140_152-AFCI.md)). Each was rendered alone on Notice › Alarm
Status earlier (`tools/hmi_trace.py` Tracer, 2026-12):
- **bit 1 → `AfciComFail`**: PV Arc on and no AFCI board, so the firmware's own
  link-timeout path raised it. Cleared by any good frame, or by PV Arc off.
- **bit 2 → `AfciHigh`**: from the arc latch `0x2000db62`. Driven from wire-fed UART4
  frames, the overview header shows `Warning:02`. Cleared by AFCIAlarmClr
  (HR 179 bit 2) or PV Arc off.

The 12000XP manual's actions fit the firmware: W001 says restart, and the task re-inits the
UART4 baud on each timeout. W002 says check the strings, then clear on the LCD,
which is `PV Arc Fault Clear` emptying the latch. W002 is a warning only: no
FaultCode bit and no derate. Black-box over Modbus: IR 62 bit 2 set by a fed arc
and cleared by AFCIAlarmClr (test below). A second W002 source, `0x2000d890`
bit 28, is untraced.

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` cases 60/61 read the u32 at `0x2000d17c` (`STATUS+0x98` from `0x2000d0e4`), 62/63 the u32 at `0x2000d180`; L = low half, H = high half (probe `0x00001234` → L `0x1234`, H `0`).
- **HMI end:** Other-tab filler `sub_0800e60a` copies `0x2000d17c` / `0x2000d180` into rows `FaultCode:` / `AlarmCode:` (fmt 14, 32-bit hex). Notice › Fault Status / Alarm Status list the set bits by label. The labels come from two 32-row RAM tables (16-byte rows, label pointer at +0): fault rows fmt 12 at `0x20001d40`-`0x20001f30`, then warning rows fmt 13 at `0x20001f40`-`0x20002130`, each in bit order.
- **Render check (default boot):** `FaultCode: 0000 0001` (bit 0, the ARM-local E000: no DSP polling in the harness), `AlarmCode: 0000 0040` (bit 6) and Notice › Alarm Status `RsdActive`. Notice › Record shows `ComLossCtrl` entries (bit 0).
- **Render check (per bit, re-rating pass):** seeding the served words `0x2000d17c`/`d180` doesn't stick, because the classifier rebuilds them every pass. Seeding the *inputs* the classifier composes from does stick (`--reseed`):
  - fault bits 0 and 17: the ARM-local word `0x2000d808`;
  - other fault bits: the relayed bank word `BANK+0xd0` = `0x2000cf2c`;
  - warning bits 0-9: the ARM-local word `0x2000d80c`;
  - warning bits 10-31: `BANK+0xd4` = `0x2000cf30`.

  Each bit was seeded alone and Notice › Fault Status (keys `PA11,PA8,PA8,PA11`) / Alarm Status (`…,PA8`) rendered. Every fault bit 0-31 showed exactly the label in the table above. Every warning bit except 2 and 9 did too, next to the always-on `RsdActive`. Bits 2 and 9 came back as `RsdActive` only: the firmware recomputes them every pass. A multi-bit seed (`BANK+0xd0 = 0x08000804`) showed `BatOnMosFail`, `AcConsistent`, `Inconsistant` together.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build (the
> V21/V25 builds have the same code texts and VP layout). Trace:
> `python3 tools/trace18k.py ir 60 64 --crops DIR`. 18kPV manual: §12.4 *Troubleshooting
> based on LCD screen*, printed pp.69-72 (fault and alarm lists, by name, no bit numbers).

**The word.** IR 60/61 serve the u32 at `0x2000961c`, IR 62/63 the u32 at
`0x20009618` (L = low half). The LCD gets each word three ways:

| LCD use | fault (IR 60/61) | warning (IR 62/63) | filler |
|---|---|---|---|
| Data › Other (p16): 4-byte hex next to the label `FaultCode` / `AlarmCode` | VP `5074`-`5075` (high word first) | VP `5076`-`5077` | `sub_08033d4c` |
| Fault / Alarm status (p48 / p49): one bit icon per bit, next to its name; "dot red/yellow = active" (18kPV manual p.69/p.71) | VP `508E` (bits 0-15), `508F` (16-31) | VP `5090`, `5091` | `sub_08033d4c` |
| Fault / Alarm record (p17+p39 / p18+p40): the last 20 events, code + time | block `5300`-`5364` | block `5365`-`53C9` | `sub_08036618` / `sub_08036688` |

All three are proven to carry the same RAM: the tool seeds it with distinct bytes, re-runs
the bank serializer and the filler, and compares. For the record path, see below.

**Fault/alarm record.** `sub_080211f8(word)` (fault) and its twin `sub_080214a8`
(alarm) run on each new value of the word. Their callers pass `[0x2000961c]` and
`[0x20009618]`. The routine compares against the previous value (`0x20009704` for faults):
- **For each bit that turns on**, it shifts a 20-entry history down (newest first) and writes a 10-byte record:
  - +0 = bit number;
  - +1 = active (1);
  - +2…+7 = RTC year, month, day, hour, minute, second (binary; the same bytes HR 12-14 serve);
  - +8 = a u16 context value (`0x20009a0c` when the new bits include bit 19 *Vbus over range*, `0x20009a0e` for bit 21 *PV volt high*, else 0).
- **For each bit that turns off**, it clears +1 in the matching records (records 0-18 only).
- **Counter:** a u16 event counter at +0xC8 saturates at 0xFFFF. Any new record sets config-dirty bit 10 (`0x20009a1c |= 0x400`), so the history is persisted.
- **What the LCD shows (from the filler):** the code as VP word *n*·5 (an icon variable mapping value 0-31 to icons 276-307 for faults, 308-339 for alarms in the `48_*.icl` library: one text per bit), and the 6 time bytes as a hex variable (`--␣::` separators, mode `0x86`). The counter, VP `5364`/`53C9`, blanks the unused rows.
- **Emulated:** RTC 24-05-28 12:34:56, then fault words `0x20` → `0x80020` → `0x80000` → `0`. Record 0 was code 19 (`0x13`), time bytes `18 05 1c 0c 22 38`, context `0x1234`. Record 1 was code 5. The count was 2 and bit 10 was set.
- **Injected events (2026-12, `tools/hist_inject.py 18kpv`):** depth 20, newest first; bit 31 is
  logged; bits rising together are logged lowest first. The active flag (+1) is **not** moved by the
  shift, so only record 0's flag reliably belongs to its event. Comparison with the 6000XP / 12000XP
  history: [IR 400-519 / 1000-1119](IR400_1119-event-history.md#18kpv).
- **Where the words come from (static reading):** both are rebuilt from each DSP status frame
  (`0x2000952c`) at `0x08024870`-`0x08024a3e`, then ARM conditions set or clear single bits in place.
  Fault bit 0 (`M3 Rx failure`) is set when the DSP-frame timeout counter `0x20009a76` passes 100
  (`0x08024b18`) and cleared when the next frame arrives (`0x08022f34`); the record writer runs right
  after both. So, as on the other two models, the words follow their causes and aren't latched.

**Fault bits on the 18kPV** (status = p48 label next to the bit icon, record = icon 276+bit;
both read from the LCD's own images):

| bit | Modbus PDF (Table 10) | LCD status (p48) | LCD record icon | 18kPV manual §12.4 (pp.69-70) | 18kPV rating |
|---|---|---|---|---|---|
| 0 | Internal comm fault 1 | `M3 Rx failure` | same | M3 Rx failure: M3 fails to receive data from DSP | very high |
| 1 | Model fault | `Model fault` | same | Model fault | very high |
| 2, 3 | rsvd | — (no icon) | `Reserved1`, `Reserved2` | — | very high (unused; the 12000XP names 2/3) |
| 4-7 | rsvd | `Fault A`-`Fault D` | `Reserved3`-`Reserved6` | — | medium (placeholders) |
| 8 | Parallel CAN comm lost | `Para Comm error` | same | Para Comm error | very high |
| 9 | Master lost | `Para master loss` | same | Para master loss | very high |
| 10 | Multiple masters | `Para rating Diff` | same | Para rating Diff: rated power of parallel units differs | high (LCD + 18kPV manual; **Modbus PDF meaning differs**) |
| 11 | AC input inconsistent | `Para Spec Diff` | same | — | conflict (LCD vs Modbus PDF meaning, 18kPV manual silent) |
| 12 | UPS short | `Eps short circuit` | same | EPS short circuit | very high |
| 13 | Reverse current on UPS | `Eps power reversed` | same | EPS power reversed | very high |
| 14 | BUS short | `Bus short circuit` | same | Bus short circuit | very high |
| 15 | Grid phases inconsistent | `ParaPhase set error` | `Phase set error` | Para Phase set error | very high |
| 16 | Relay check | `Relay fault` | same | Relay fault | very high |
| 17 | Internal comm fault 2 | `M8 Tx failure` | same | M8 Tx failure: DSP fails to receive data from M8 | very high |
| 18 | Internal comm fault 3 | `M3 Tx failure` | same | M3 Tx failure: DSP fails to receive data from M3 | very high |
| 19 | BUS voltage high | `Vbus over range` | same | Vbus over range | very high |
| 20 | EPS connection fault | `Eps connect fault` | same | EPS connect fault | very high |
| 21 | PV voltage high | `PV volt high` | same | PV volt high | very high |
| 22 | Over-current | `Hard over Curr` | same | Hard over curr | very high |
| 23 | Neutral fault | `Neutral fault` | same | Neutral fault | very high |
| 24 | PV short | `PV short circuit` | same | PV short circuit | very high |
| 25 | Radiator temp out of range | `Temperature fault` | `Temper over range` | Temperature fault | very high |
| 26 | Internal fault | `Bus sample fault` | same | Bus sample fault | high (Modbus PDF generic) |
| 27 | Main/redundant CPU sample inconsistent | `Inconsistant` | same | Inconsistent: DSP vs M8 grid-voltage samples | very high |
| 28 | rsvd | `Para Gen unAccord` | same | Para Gen in Accord | high (LCD + 18kPV manual; Modbus PDF rsvd) |
| 29 | rsvd | `Para Sync loss` | same | Para sync loss | high (LCD + 18kPV manual; Modbus PDF rsvd) |
| 30 | rsvd | `Grid Boss Breaker open` | same | — | medium (LCD only) |
| 31 | Internal comm fault 4 | `M8 Rx fault` | same | M8 Rx fault: M8 fails to receive data from DSP | very high |

**Warning bits on the 18kPV** (status = p49, record = icon 308+bit):

| bit | Modbus PDF (Table 10) | LCD status (p49) | LCD record icon | 18kPV manual §12.4 (pp.71-72) | 18kPV rating |
|---|---|---|---|---|---|
| 0 | Battery comm failure | `Bat Com failure` | same | Bat com failure | very high |
| 1 | AFCI comm failure | `AFCI Com failure` | same | AFCI com failure | very high |
| 2 | AFCI high | `AFCI high` | same | AFCI high | very high |
| 3 | Meter comm failure | `Meter Com failure` | same | Meter com failure | very high |
| 4 | Charge/discharge forbidden by battery | `Bat fault` | same | Bat Fault: battery cannot charge or discharge | very high |
| 5 | Auto test failed | `Auto test failure` | same | — | medium (LCD + Modbus PDF; 18kPV manual silent). Was high |
| 6 | rsvd | `RSD Active` | `RSD active` | RSD Active | high (LCD + 18kPV manual; Modbus PDF rsvd) |
| 7 | LCD comm failure | `Lcd Com failure` | same | LCD com failure: LCD fails to talk to M3 | very high |
| 8 | FW version mismatch | `Fw mismatch` | same | Fwm mismatch | very high |
| 9 | Fan stuck | `Fan stuck` | same | Fan stuck | very high |
| 10 | rsvd | `AC over load` | same | — | medium (LCD only) |
| 11 | Parallel number out of range | — (no icon) | `Reserved12` | — | low (LCD: reserved; Modbus PDF names it) |
| 12 | rsvd | `Para Phase loss` | same | Para phase loss | high (LCD + 18kPV manual; Modbus PDF rsvd) |
| 13 | rsvd | `Para no BM set` | same | Para no BM set | high (LCD + 18kPV manual; Modbus PDF rsvd) |
| 14 | rsvd | `Para multi BM set` | same | Para multi BM set | high (LCD + 18kPV manual; Modbus PDF rsvd) |
| 15 | Battery reverse connection | `Bat reversed` | `Battery Reverse` | — | medium (LCD + Modbus PDF; 18kPV manual silent). Was high |
| 16 | Grid power outage | `Trip by no AC` | same | — | medium (LCD + Modbus PDF; 18kPV manual silent). Was high |
| 17 | Grid voltage out of range | `Trip by Vac abnormal` | same | — | medium (LCD + Modbus PDF; 18kPV manual silent). Was high |
| 18 | Grid frequency out of range | `Trip by Fac abnormal` | same | — | medium (LCD + Modbus PDF; 18kPV manual silent). Was high |
| 19 | rsvd | — (no icon) | `Trip by auto test fail` | — | medium (record icon only) |
| 20 | PV insulation low | `Trip by iso low` | same | — | medium (LCD + Modbus PDF; 18kPV manual silent). Was high |
| 21 | Leakage current high | `Trip by gfci high` | same | Trip by GFCI high | very high |
| 22 | DCI high | `Trip by dci high` | same | Trip by dci high | very high |
| 23 | PV short | `PV short circuit` | same | PV short circuit | very high |
| 24 | rsvd | `GFCI module fault` | same | GFCI module fault | high (LCD + 18kPV manual; Modbus PDF rsvd) |
| 25 | Battery voltage high | `Bat volt high` | same | Bat volt high | very high |
| 26 | Battery voltage low | `Bat volt low` | same | Bat volt low | very high |
| 27 | Battery open circuit | `Bat open` | same | Bat open | very high |
| 28 | EPS overload | `Offgrid overload` | same | Off-grid overload | very high |
| 29 | EPS voltage high | `Offgrid overvolt` | same | Off-grid overvolt | very high |
| 30 | Meter reverse connection | `Grid Boss Com failure` | same | lists "Meter reversed" (no bit given) | **conflict** (LCD vs Modbus PDF + 18kPV manual) |
| 31 | DCV high | `Offgrid dcv high` | same | Off-grid dcv high | very high |

**Re-rating pass (18kPV).** Under the new scale, a bit with no 18kPV manual entry can't be
above medium, however well the LCD and the Modbus PDF agree. The alarm list (18kPV manual
pp.71-72) has no entry for warning bits 5, 15, 16, 17, 18 or 20. I searched for "auto test",
"revers", "trip by", "no AC", "iso"; the only hits were *Trip by GFCI high* / *Trip by dci high*
(bits 21/22) and "Meter reversed" (bit 30). So those six drop from high to medium. The word
itself rises to very high: the LCD Fault/Alarm status pages, the 18kPV manual's fault/alarm lists
(the same pages, pictured and described, pp.69/71) and the Modbus PDF all mean the same 32-bit word.

**18kPV vs 12000XP.** The bit meanings mostly agree. Differences on the 18kPV:
- fault 2/3 are reserved (12000XP: `BatOnMosFail`, `CT Fail`);
- fault 10 is "rating differs", not "multiple masters";
- fault 28/29 are generator-consistency and sync loss, not two sync losses;
- fault 30 is the Grid Boss breaker;
- warnings 10-14/19/24/30 are named differently.

The 18kPV names settle the E017 question on the 12000XP side: bit 17 is
`M8 Tx failure`, "DSP fails to receive data from M8". In the 18kPV manual (p.70), M8 is the CPU whose grid samples are
compared with the DSP's (bit 27), i.e. the redundant/safety CPU. That fits the
repo's reading of E017 as the safety-link loss.

### 6000XP and 12000XP: live, not latched (injected events, 2026-12)

**Set and cleared live, not latched** (6000XP and 12000XP, injected events): each bit follows its source on the next
task-loop pass, both ways. Each rising edge is also logged with a timestamp in the fault or warning
history; see [IR 400-519 / 1000-1119](IR400_1119-event-history.md#how-events-start-end-and-get-logged-injected-events-2026-12).
Fault bit 31 is shown here but never logged.

### Terminology / discrepancies

- **Warning vs Alarm:** Modbus PDF `WarningCode` = HMI/12000XP manual `AlarmCode` (= 18kPV LCD `AlarmCode`).
- **Error vs fault:** the 12000XP manual glosses `FaultCode` as the inverter *error* code; same word.
- **E017:** the repo treats E017 as the USART2 safety-CPU link loss (T08); the HMI labels bit 17 `ComLossMppt` (and bit 31 `MpptLossCom`). Unresolved — the label may be a vendor naming legacy; flagged, not corrected.
- **Fault bits 2, 3, 28, 29** are *rsvd* in the Modbus PDF but named by the 12000XP HMI (and 3/28/29 by the 12000XP manual).
- **12000XP warning-label conflicts:** bit 7 `EepromReadFail` vs 12000XP manual W007 *LCD communication fault*; bit 11 `Rsvd11` vs W011 *stack overflow*; bits 14 and 19 are HMI placeholders (`WarnCode14`, `WarnCode20`) where the 12000XP manual lists W014 *multi-master* and W019 *AC inconsistent in parallel*. The HMI label is what this image's code calls the bit; the manual may describe a different firmware. Unresolved.
- **Placeholder naming:** `FaultCodeN` sits at bit N−1 (`FaultCode5` = bit 4, `FaultCode31` = bit 30), and so does `WarnCode20` (bit 19), but `WarnCode10`/`WarnCode14` sit at bits 10/14. That's cosmetic and comes from the table order, which the renders confirm.
- **Bits 0/17 (faults) and 0-9 (warnings)** are ARM-local only: a relayed safety-CPU value in those positions is masked off.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **FaultCode / WarningCode composition:** [`test_classify.c`](../../../tests/test_classify.c) (`make test`) covers `inv_classify()` building these words — the relayed safety-CPU word merged with ARM-local E000 (bit 0) / E017 (bit 17) and the ARM-computed W008 (bit 8), E027 (bit 27) passing through (docs/22, T06a/T06b). A relayed fault composes into the word **without** changing IR 0 (State is a pure pass-through, T06b). `main.c` publishes them via `state_publish()`.
- **E017 safety-link comms-loss (T08):** [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_safety_link_loss_raises_e017` — once the USART2 peer has been seen, E017 (bit 17) is raised when no CRC-valid frame arrives within the timeout and clears on the next good frame (docs/29/30; the factory threshold is sim-blocked, so ours uses a conservative default).
- **W000 BMS comms-loss (T08):** [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_bms_link_loss_raises_w000` — once a recognised pack frame has been seen, W000 (bit 0, "Battery communication failure") is raised when no pack frame arrives on CAN1 within the timeout and clears on the next good frame. Host W000/W008 composition in `test_classify.c`.
- **E000 DSP/USART3 comms-loss (T08):** [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_dsp_link_loss_raises_e000` — once the DSP has polled us on USART3, E000 (bit 0, "Internal communication fault 1") is raised when no poll arrives within the timeout and clears on the next poll. E000 is RE-confirmed as the DSP link (docs/30 "E000 = DSP link"; the factory sets it in the DSP config-push builder gated on DSP-link health).
- **W002 AFCI High (bit 2), factory oracle:** [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_afci_uart4_poll_threshold_latch_and_clear`. A fake AFCI board on UART4 feeds an over-threshold arc; IR 62 bit 2 is set (and W001 bit 1 clear while the board answers), and an HR 179 bit-2 write clears it. W001 link loss is not black-box tested (too slow); it was seen rendered on the HMI. See [`IR140_152-AFCI.md`](IR140_152-AFCI.md).
- **W008 FW-version mismatch:** see [`HR009_010-FW-versions.md`](HR009_010-FW-versions.md) (identity compare, T12).
- (The **BMS** fault/warn at IR 99/100 are a different source and *are* covered — see [`IR081_106-BMS.md`](IR081_106-BMS.md).)

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 60 | FaultCode L | u32 `0x20006bcc` low half | — | p.57-59 §13.3 fault-code table (codes 00-31, shown as the 2-digit code with the fault icon, p.38 area 4) |
| IR 61 | FaultCode H | u32 `0x20006bcc` high half | — | p.57-59 §13.3 fault-code table (codes 00-31, shown as the 2-digit code with the fault icon, p.38 area 4) |
| IR 62 | WarningCode L | u32 `0x20006bd0` low half | — | p.55-56 §13.2 warning-code table (codes 00-31, shown as the 2-digit code with the warning icon, p.38 area 4) |
| IR 63 | WarningCode H | u32 `0x20006bd0` high half | — | p.55-56 §13.2 warning-code table (codes 00-31, shown as the 2-digit code with the warning icon, p.38 area 4) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| IR 60 | FaultCode L | area 4 (code field) shows the number of the set bit: seeding single bits 0-15 of u32 `0x20006bcc` (this register's half) shows codes `00`-`15`, the manual's fault-code numbering |
| IR 61 | FaultCode H | area 4 (code field) shows the number of the set bit: seeding single bits 16-31 of u32 `0x20006bcc` (this register's half) shows codes `16`-`31`, the manual's fault-code numbering |
| IR 62 | WarningCode L | area 4 (code field), shown when the fault word is zero; seeding single bits 0-15 of u32 `0x20006bd0` (this register's half, fault word held at 0) shows codes `00`-`15`, the manual's warning-code numbering; `sub_08006294` draws the fault word when it is non-zero, else the warning word, as the number of a set bit (`sub_08005804` finds it) and steps to the next set bit every 7 redraws (`tools/seg6k.py codes`) |
| IR 63 | WarningCode H | area 4 (code field), shown when the fault word is zero; seeding single bits 16-31 of u32 `0x20006bd0` (this register's half, fault word held at 0) shows codes `16`-`31`, the manual's warning-code numbering, except bit 27; `sub_08006294` draws the fault word when it is non-zero, else the warning word, as the number of a set bit (`sub_08005804` finds it) and steps to the next set bit every 7 redraws (`tools/seg6k.py codes`); bit 27 (manual W27 `Battery open`) instead opens setting 17 `Battery Wakeup` (screen mode 79, code field `17`) when a battery type is set: `sub_08014520` raises flag bit 29 of `0x200071a8` and `sub_08007304` switches the screen |
