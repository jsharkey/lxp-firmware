# Faults and warnings

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP IR 61-63; 18kPV IR 6, 60-63; 6000XP IR 6, 61-63; XR 60 IR 6, 61-63.

**Also on this subject:**

- [gridboss-status](gridboss-status.md): IR 122 Active faults; IR 124 Active warnings

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 6 | InternalFault | 12000XP, 6000XP, XR 60 | Internal diagnostic word | A raw internal diagnostic word. No source defines its codes. **12000XP:** Sent by the safety CPU and copied unchanged. Reads 0 while the undocumented HR 18 isn't 0. **6000XP:** The same value as the 12000XP from the same inputs. | firmware trace |
| IR 6 b0-7 | InternalFault | 18kPV | Internal diagnostic word | A raw internal diagnostic word. No source defines its codes. **18kPV:** Bit 0 GFCI module fault (W024), bit 1 hardware over-current (E022), bit 5 bus short circuit (E014). These three show only here, not in IR 60-63, and the unit then looks like it is in standby. Bits 2-4: a hardware trip input 1-3 shut the output off, only with DSP 0x09-0x10. | firmware trace |
| IR 6 b8-15 | RunTrace | 18kPV | Run trace | A code for what the inverter is doing or waiting for. The screen shows the same number, and its Debug pages turn it into plain answers. **18kPV:** Listed as Run Trace on the screen (Data > Other). | HMI trace |
| IR 60/61 | FaultCode | all | Active faults | One bit per active fault; 0 is no fault. Bit 16 is code E016. On the inverters, bits follow their cause and don't latch. What a bit means depends on the model. generated/fault-codes.md lists them. **12000XP:** Bits 0 and 17 are set by the ARM. The rest come from the safety CPU. **6000XP:** The bits are the codes in the manual's fault table (13.3). They aren't rated one by one yet. **XR 60:** Bits 14 and 22 never show here: the ARM moves them to a flag byte. | HMI trace |
| IR 62/63 | WarningCode | all | Active warnings | One bit per active warning; 0 is no warning. Bit 8 is code W008. On the inverters, bits follow their cause and don't latch. What a bit means depends on the model. generated/fault-codes.md lists them. **12000XP:** Bits 0-9 are set by the ARM. The rest come from the safety CPU. **6000XP:** The bits are the codes in the manual's warning table (13.2). They aren't rated one by one yet. **XR 60:** Bit 24 never shows here: the ARM moves it to a flag byte. Bits 16-18 are removed while HR 226 bit 3 is on. | HMI trace |

<!-- End of the generated part. -->

## Behavior

### IR 60-63 — FaultCode / WarningCode (32-bit bitfields)

- ⚠️ **Not on a GridBOSS.** IR 60-63 there are [the AC-couple energy of ports 1 and 2](gridboss-energy.md). Its own faults and warnings are at [IR 122-125](gridboss-status.md).
- **Two 32-bit words, low half first in the map:** bit *n* set = fault or warning *n* active. 32-bit values use the dongle's word+byte-swapped
  encoding ([index](../registers.md)).
- **The bit numbers follow the Modbus PDF's Table 10 on every model, but some bits mean something else per model.** Use the per-model tables:
  [12000XP](#bit-names-and-ratings-12000xp), [18kPV](#bit-names-and-ratings-18kpv). The 6000XP's come from its manual (§13.2, §13.3).
- **"Alarm" is "warning":** the 12000XP and 18kPV screens call the warning word `AlarmCode`.
- **Bits are live, not latched,** on all three models: each follows its cause. Past events are in the history registers
  ([IR 400-519 / 1000-1119](event-history.md)).
- **The over-temperature bits (W013, E025) are relayed, not ARM-computed.** No ARM image compares a temperature with the manuals'
  warning/fault limits (12000XP T1 87/95 °C, T2 90/105 °C; 6000XP 87/92 °C). They come from the USART2 bank on the 12000XP, from the
  telemetry frame on the 18kPV (E025 only: that model has no over-temp warning bit), and from the USART1/USART2 frames on the 6000XP, whose
  ARM can also set E025 itself, but only from a sensor-plausibility check (`sub_080143ac`). Evidence and fan side-effects:
  [IR 64-67, who raises them](temperatures-fans.md#over-temperature-warning-and-fault-who-raises-them).
- **Separate from** the internal DTC ([IR 6](#ir-6--internalfault-internal-dtc)) and the BMS fault/warn words ([IR 99/100](bms.md)). The
  firmware's own enum is in [`include/inv/faults.h`](../../../../include/inv/faults.h).
- ⚠️ **E025 can't clear below 0 °C** on 18kPV DSP `0x1E`-`0x2B` and the XR 60 ([docs/31 Q60](../../../31-factory-quirks.md)), and **E020 never
  fires** on the 12000XP ([docs/31 Q65](../../../31-factory-quirks.md)) or the 18kPV (Q165).

#### Fault codes (E000-E031), spec Table 10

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

#### Warning codes (W000-W031), spec Table 10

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

### IR 6 — InternalFault (internal DTC)

- ⚠️ **Not on a GridBOSS.** IR 6 there is [the UPS L1 voltage](gridboss-voltages-powers.md).
- **A raw 16-bit code, no scaling.** No source defines its values.
- **On the 12000XP it reads 0 whenever HR 18 is non-zero** (HR 18 is an undocumented selector that boots 0).
- **Not the fault bitfield:** that is IR 60/61 ([IR 60-63](#ir-60-63--faultcode--warningcode-32-bit-bitfields)). The `E026 Internal Fault`
  code is one of its bits, not this register.
- **No model shows it** on a screen.
- ⚠️ **18kPV, XR 60: a failed GFCI self-test shows only here**, and leakage protection is then off until a restart
  ([docs/31 Q56](../../../31-factory-quirks.md)).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 6 | InternalFault | raw | 1 | 0 | no | medium | no |
| IR 60/61 | FaultCode | bits | 1 | 0 | yes | very high | yes (header `Error:NN`) |
| IR 62/63 | WarningCode | bits | 1 | 0 | yes | very high | yes (header `Warning:NN`) |

<!-- End of the generated part. -->

### IR 60-63 — FaultCode / WarningCode (32-bit bitfields)

> Firmware: `ceaa-07xx`.

#### Where the data comes from

> ❌ **"Safety CPU" here is the DSP** (2026-12, [`docs/98`](../../../98-safety-cpus.md)): it is what sends this frame, and no safety CPU was found on the 12000XP. The offsets and bit handling stand.

**The USART2 bank: the safety CPU's cross-check result**, relayed over USART2. This is the ARM-side proof that the USART2 peer is the
safety CPU ([`docs/30`](../../../30-safety-cpu-arm-handoff.md), [`docs/33`](../../../33-usart2-telemetry-bank.md)):

| served as | internal word | from bank | frame off |
|---|---|---|---|
| IR 60/61 FaultCode | `STATUS+0x88` (`0x2000d17c`) | `BANK+0xd0` | frame `+5` |
| IR 62/63 WarningCode | `STATUS+0x8c` (`0x2000d180`) | `BANK+0xd4` | frame `+9` |

The classifier `sub_0801a678` (`sub_0801b480` on the 05-series) merges each relayed word with an ARM-local accumulator (static trace):

- **`FaultCode = (BANK+0xd0 & ~0x00020001) | (local 0x2000d808 & 0x00020001)`**: bits 0 (E000) and 17 (E017) are **only** ARM-local, and a
  relayed value there is masked off.
  - Bit 16 (E016) is then set if `BANK+0xb8` has bit 22 or 23 set *or* the relayed word has bit 16, else cleared.
  - Only while the HR 18 byte (`0x2000d185`) equals 6, bits 8/9/10/15 and 28/29 are OR-ed in from `BANK+0xb4` bits 0/1/2/7 and 12/13 (bit 9
    also from `0x2000d6f0+0x16 == 1`).
- **`WarningCode = (BANK+0xd4 & ~0x3ff) | (local 0x2000d80c & 0x3ff)`**: bits 0-9 are **only** ARM-local, bits 10-31 only relayed.

Bits worth knowing:

- **E027 (bit 27)** is the frame's own bit: the safety CPU's "sample mismatch" verdict. It confirms the safety-CPU architecture from the spec
  side, since the inverter's own documented fault is a "Main CPU vs redundant CPU sample mismatch"
  ([DSP-SCI-C](../../DSP-SCI-C-safety.md), [`docs/29`](../../../29-safety-cpu.md)).
- **W008 (bit 8)**, version mismatch, is computed by the ARM from the per-processor FW-version bytes
  ([`identity`](identity.md)).
- **W016, W017 and W018** (grid warnings) come from the frame.

#### Where it is shown

- **As a word:** `FaultCode:` and `AlarmCode:`, Data › Other rows 3 and 4, 32-bit hex `HHHH LLLL` (high word first: IR 61 then IR 60).
- **As names:** Notice › Fault Status and Notice › Alarm Status list the set bits by label.
- **On the overview:** `Error:NN` / `Warning:NN` in the header.

#### Bit names and ratings (12000XP)

HMI labels were rendered one bit at a time, except warning bits 2 and 9: the firmware recomputes those two every pass, so a seed doesn't
survive. Bit 2 was rendered from its own arc path, and bit 9 is traced only in the label table. "12000XP manual" is §17.1 Table 17.1
(pp.74-75) for faults and §17.2 Table 17.2 (pp.75-76) for warnings.

**Faults** (Notice › Fault Status):

| bit | Modbus PDF (Table 10) | HMI label (rendered) | 12000XP manual | rating |
|---|---|---|---|---|
| 0 | Internal comm fault 1 | `ComLossCtrl` | E000 internal communication | very high |
| 1 | Model fault | `ModelFail` | E001 model fault | very high |
| 2 | rsvd | `BatOnMosFail` | — | medium (HMI only; 12000XP manual silent; Modbus PDF rsvd). |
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
| 17 | Internal comm fault 2 | `ComLossMppt` | E017 internal communication | high ([E017](#conflicts)) |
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

**Warnings** (Notice › Alarm Status):

| bit | Modbus PDF (Table 10) | HMI label (rendered) | 12000XP manual | rating |
|---|---|---|---|---|
| 0 | Battery comm failure | `BatComFail` | W000 communication failure with battery | very high |
| 1 | AFCI comm failure | `AfciComFail` | W001 AFCI Com failure | very high |
| 2 | AFCI high | `AfciHigh` (rendered from the arc latch) | W002 AFCI High | very high |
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

#### AFCI warnings W001 and W002

Both are ARM-local (`0x2000d80c`), driven by the UART4 AFCI task ([`arc-fault`](arc-fault.md)). Each was rendered alone on
Notice › Alarm Status (`tools/hmi_trace.py` Tracer):

- **bit 1 → `AfciComFail`**: PV Arc on and no AFCI board, so the firmware's own link-timeout path raised it. Any good frame clears it, and so
  does PV Arc off. The manual says restart, which fits: the task re-inits the UART4 baud on each timeout.
- **bit 2 → `AfciHigh`**: from the arc latch `0x2000db62`. Driven from wire-fed UART4 frames, the overview header shows `Warning:02`.
  AFCIAlarmClr (HR 179 bit 2) or PV Arc off clears it. The manual says check the strings, then clear on the LCD, which is
  `PV Arc Fault Clear` emptying the latch. It is a warning only: no FaultCode bit and no derate. Black-box over Modbus: IR 62 bit 2 is set by a
  fed arc and cleared by AFCIAlarmClr. A second W002 source, `0x2000d890` bit 28, is untraced.

#### Why these ratings

| field | basis |
|---|---|
| IR 60, IR 61 | **very high:** HMI `FaultCode:` hex + Fault Status + 12000XP manual p.51 (Fig 14.13, "error code"), p.52 (Fault Status tab) + Modbus PDF p.9, Table 10 pp.27-28 |
| IR 62, IR 63 | **very high:** HMI `AlarmCode:` hex + Alarm Status + 12000XP manual p.51, p.52 (Alarm Status tab) + Modbus PDF p.9, Table 10 |

These rate the word (RAM ⇄ HMI field); each bit's name has its own rating above. The "error" / "alarm" wording is terminology only: all three
sources mean the same 32-bit word.

### IR 6 — InternalFault (internal DTC)

#### Where the data comes from (IR 6)

- **Served from:** the USART2 safety bank, `BANK+0xc8` (`0x2000cf24`, [`docs/33`](../../../33-usart2-telemetry-bank.md)),
  copied raw (0-65535).
- **Gate:** an ARM-local byte `0x2000d185` (`0x2000d0e4+0xa1`, the same byte as `STATUS+0x91` counted from `0x2000d0f4`).
  `sub_0801deec` computes `IR6 = (byte d185 == 0) ? BANK+0xc8 : 0`: the two are not OR-combined. The byte boots 0, so
  normally IR 6 is the bank word verbatim (T27: `BANK+0xc8 = 0x1234` → IR 6 = `0x1234`).
- **The gate byte is HR 18:** its only writer is the holding-register write handler `sub_0801f596` (accepts 0-10), and
  the HR getter reads it back as u8. HR 17-18 are blank rows in the Modbus PDF (p.13), so treat HR 18 as an undocumented
  mode/diagnostic selector. When it equals 6 the classifier also ORs fault bits from `BANK+0xb4` into the FaultCode
  ([IR 60-63](#ir-60-63--faultcode--warningcode-32-bit-bitfields)).
- **Shown as:** nothing.

#### Why these ratings (IR 6)

| field | basis |
|---|---|
| IR 6 | **medium:** firmware trace (a raw u16 copy, no transform) + Modbus PDF p.8. **Name low:** Modbus PDF only. **Values low:** no source defines them. No HMI row reads the source RAM, and the 12000XP manual is silent (searched: internal, DTC, diagnostic; its Notice › Fault Status page and the `E026 Internal Fault` code are the FaultCode, IR 60/61) |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 6 b0-7 | InternalFault | bits | 1 | 0 | no | medium | no |
| IR 6 b8-15 | RunTrace | — | 1 | 0 | yes | high | no |
| IR 60/61 | FaultCode | bits | 1 | 0 | yes | very high | yes (status icon VP `5010`: `Error` if any fault bit, else `Notice` if any warning bit, else `Normal`) |
| IR 62/63 | WarningCode | bits | 1 | 0 | yes | very high | yes (status icon VP `5010`: `Error` if any fault bit, else `Notice` if any warning bit, else `Normal`) |

<!-- End of the generated part. -->

> ⚠️ **E014, E022 and W024 don't show in IR 60-63 on App 0x1B.** The App moves them to IR 6 bits 5, 1 and 0. With E014 or E022 alone, IR 0 reads 0 as well, so
> the unit looks like it is in standby with no fault ✅ (App 0x2A too, emulated). See [docs/74](../../../74-18kpv-status-words.md).

### IR 60-63 — FaultCode / WarningCode (32-bit bitfields)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 60 64 --crops DIR` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

IR 60/61 serve the u32 at `0x2000961c`, IR 62/63 the u32 at `0x20009618` (L = low half). The LCD gets each word three ways:

| LCD use | fault (IR 60/61) | warning (IR 62/63) | filler |
|---|---|---|---|
| Data › Other (p16): 4-byte hex next to the label `FaultCode` / `AlarmCode` | VP `5074`-`5075` (high word first) | VP `5076`-`5077` | `sub_08033d4c` |
| Fault / Alarm status (p48 / p49): one bit icon per bit, next to its name; "dot red/yellow = active" (18kPV manual p.69/p.71) | VP `508E` (bits 0-15), `508F` (16-31) | VP `5090`, `5091` | `sub_08033d4c` |
| Fault / Alarm record (p17+p39 / p18+p40): the last 20 events, code + time | block `5300`-`5364` | block `5365`-`53C9` | `sub_08036618` / `sub_08036688` |

All three are proven to carry the same RAM: the tool seeds it with distinct bytes, re-runs the bank serializer and the filler, and compares.
For the record path, see [Fault/alarm record](#faultalarm-record-18kpv).

- **Source** (static): both words are rebuilt from each DSP status frame (`0x2000952c`) at `0x08024870`-`0x08024a3e`, then ARM conditions
  set or clear single bits in place.
- **Fault bit 22** (`Hard over Curr`) is set by the DSP after more than 10,000 PWM periods cut short by the over-current trip, the same trips the
  OCP count adds up ([docs/68](../../../68-ocp-trip-counter.md)).
- **Fault bit 0** (`M3 Rx failure`) is set when the DSP-frame timeout counter `0x20009a76` passes 100 (`0x08024b18`) and cleared when the
  next frame arrives (`0x08022f34`). The record writer runs right after both.

#### Bit names and ratings (18kPV)

**What raises each bit, after how long, and what the unit then does:** [docs/101](../../../101-18kpv-fault-map.md) (App 0x2A, DSP 0x2B, emulated).

The V21 and V25 LCD builds have the same code texts and VP layout. The 18kPV manual's §12.4 (*Troubleshooting based on LCD screen*, printed
pp.69-72) lists faults and alarms by name, with no bit numbers.

**Faults** (status = p48 label next to the bit icon, record = icon 276+bit; both read from the LCD's own images):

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

**Warnings** (status = p49, record = icon 308+bit):

| bit | Modbus PDF (Table 10) | LCD status (p49) | LCD record icon | 18kPV manual §12.4 (pp.71-72) | 18kPV rating |
|---|---|---|---|---|---|
| 0 | Battery comm failure | `Bat Com failure` | same | Bat com failure | very high |
| 1 | AFCI comm failure | `AFCI Com failure` | same | AFCI com failure | very high |
| 2 | AFCI high | `AFCI high` | same | AFCI high | very high |
| 3 | Meter comm failure | `Meter Com failure` | same | Meter com failure | very high |
| 4 | Charge/discharge forbidden by battery | `Bat fault` | same | Bat Fault: battery cannot charge or discharge | very high |
| 5 | Auto test failed | `Auto test failure` | same | — | medium (LCD + Modbus PDF; 18kPV manual silent). |
| 6 | rsvd | `RSD Active` | `RSD active` | RSD Active | high (LCD + 18kPV manual; Modbus PDF rsvd) |
| 7 | LCD comm failure | `Lcd Com failure` | same | LCD com failure: LCD fails to talk to M3 | very high |
| 8 | FW version mismatch | `Fw mismatch` | same | Fwm mismatch | very high |
| 9 | Fan stuck | `Fan stuck` | same | Fan stuck | very high |
| 10 | rsvd | `AC over load` | same | — | medium (LCD only) |
| 11 | Parallel number out of range | — (no icon) | `Reserved12` | — | low (LCD: reserved; Modbus PDF names it) |
| 12 | rsvd | `Para Phase loss` | same | Para phase loss | high (LCD + 18kPV manual; Modbus PDF rsvd) |
| 13 | rsvd | `Para no BM set` | same | Para no BM set | high (LCD + 18kPV manual; Modbus PDF rsvd) |
| 14 | rsvd | `Para multi BM set` | same | Para multi BM set | high (LCD + 18kPV manual; Modbus PDF rsvd) |
| 15 | Battery reverse connection | `Bat reversed` | `Battery Reverse` | — | medium (LCD + Modbus PDF; 18kPV manual silent). |
| 16 | Grid power outage | `Trip by no AC` | same | — | medium (LCD + Modbus PDF; 18kPV manual silent). |
| 17 | Grid voltage out of range | `Trip by Vac abnormal` | same | — | medium (LCD + Modbus PDF; 18kPV manual silent). |
| 18 | Grid frequency out of range | `Trip by Fac abnormal` | same | — | medium (LCD + Modbus PDF; 18kPV manual silent). |
| 19 | rsvd | — (no icon) | `Trip by auto test fail` | — | medium (record icon only) |
| 20 | PV insulation low | `Trip by iso low` | same | — | medium (LCD + Modbus PDF; 18kPV manual silent). |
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

**Warning bit 10 is the generator over-limit warning.** The ARM sets it after about 60 s of generator power above HR 177 + 500 W
and clears it at the next check under the limit ([HR 177](generator.md#generator-over-limit-warning-18kpv)).
Its rating stays medium because the 18kPV manual doesn't list it. The 12000XP and 6000XP ARMs have no such check.

**Some bits depend on the DSP version** (HR 10 low byte; static, every archived version, [docs/69](../../../69-registers-by-firmware.md)):

| bit | what the DSP does |
|---|---|
| fault 28 | units of a parallel system disagree on a generator setting. Only up to DSP `0x25` |
| warning 15 | the same cause, from DSP `0x26`. Older ones never set it. It isn't a reversed battery, whatever the LCD text says |
| fault 30 | from DSP `0x1E`: the GridBOSS has voltage that doesn't arrive at the unit, as with an open breaker or wire. Never set before |
| warning 30 | from DSP `0x1E`: the unit was ready and the GridBOSS didn't connect. So the LCD is right on these. It means a reversed meter only on the separate `xx04` line |
| fault 22 | the OCP count that raises it is 100 up to DSP `0x10`, 60,000 from `0x12` and 10,000 from `0x16` ([docs/68](../../../68-ocp-trip-counter.md)) |
| fault 23 | the neutral voltage limit is 30.0 V, and HR 242 from DSP `0x1B` |
| fault 19 | the bus voltage limit is 595 V, and HR 260 from DSP `0x20` |

#### Differences from the 12000XP

- Faults 2 and 3 are reserved (12000XP: `BatOnMosFail`, `CT Fail`).
- Fault 10 is "rating differs", not "multiple masters".
- Faults 28 and 29 are generator-consistency and sync loss, not two sync losses.
- Fault 30 is the Grid Boss breaker.
- Warnings 10-14, 19, 24 and 30 are named differently.

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 60, IR 61 | **very high:** LCD `FaultCode` hex + Fault status bits + 18kPV manual pp.69-70 + Modbus PDF |
| IR 62, IR 63 | **very high:** Modbus PDF `WarningCode` = LCD `AlarmCode` + Alarm status bits + 18kPV manual pp.71-72 |

The LCD status pages, the manual's fault/alarm lists (the same pages, pictured and described, p.69 and p.71) and the Modbus PDF all mean the
same 32-bit word. Each bit's name has its own rating above.

**Warning bits 5, 15-18 and 20 are medium** because the manual's alarm list (pp.71-72) has no entry for them, and a bit with no manual entry
can't be above medium, however well the LCD and the Modbus PDF agree. Searched for "auto test", "revers", "trip by", "no AC", "iso": the only
hits were *Trip by GFCI high* / *Trip by dci high* (bits 21/22) and "Meter reversed" (bit 30).

### IR 6 — InternalFault (internal DTC)

Low byte: the three faults above. High byte: a code for why the unit stays in its present state. All 68 codes: [docs/74](../../../74-18kpv-status-words.md#ir-6).

- **Served from:** bytes `0x20009b2a` and `0x20009628`. What fills them isn't traced.
- **Shown as:** nothing. `tools/trace18k.py ir 6 60` finds no DWIN VP filled from them.

**Why this rating, low:** Modbus PDF only. There is no LCD field to raise it with, and the 18kPV manual is silent.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 6 | InternalFault | raw | 1 | 0 | no | medium | no |
| IR 60/61 | FaultCode | bits | 1 | 0 | yes | very high low word, high high word | yes (area 4 (code field), fault code; LCD traced) |
| IR 62/63 | WarningCode | bits | 1 | 0 | yes | very high | yes (area 4 (code field), warning code when no fault; LCD traced) |

<!-- End of the generated part. -->

### IR 60-63 — FaultCode / WarningCode (32-bit bitfields)

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

#### Where each register lives (6000XP)

| reg | field | served from | 6000XP manual v1.7.3 |
|---|---|---|---|
| IR 60 | FaultCode L | u32 `0x20006bcc` low half | p.57-59 §13.3 fault-code table |
| IR 61 | FaultCode H | u32 `0x20006bcc` high half | as IR 60 |
| IR 62 | WarningCode L | u32 `0x20006bd0` low half | p.55-56 §13.2 warning-code table |
| IR 63 | WarningCode H | u32 `0x20006bd0` high half | as IR 62 |

Both tables have codes 00-31, shown as the 2-digit code with the fault or warning icon (p.38 area 4).

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py codes`): area 4, the code
field, shows the **number of a set bit**, in the manual's numbering.

| reg | seeded | shown |
|---|---|---|
| IR 60 | single bits 0-15 of `0x20006bcc` | `00`-`15` |
| IR 61 | single bits 16-31 of `0x20006bcc` | `16`-`31` |
| IR 62 | single bits 0-15 of `0x20006bd0`, fault word held at 0 | `00`-`15` |
| IR 63 | single bits 16-31 of `0x20006bd0`, fault word held at 0 | `16`-`31`, except bit 27 |

- **Faults win:** `sub_08006294` draws the fault word when it is non-zero, else the warning word. It shows one set bit (`sub_08005804` finds
  it) and steps to the next every 7 redraws, so several set bits cycle.
- **Warning bit 27** (manual W27 `Battery open`) instead opens setting 17 `Battery Wakeup` (screen mode 79, code field `17`) when a battery
  type is set: `sub_08014520` raises flag bit 29 of `0x200071a8` and `sub_08007304` switches the screen.
- **The emulated boot shows `06`**: warning bit 6 = manual W06 `RSD Active`.

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 60, IR 62, IR 63 | **very high:** the 12000XP's rating carries over by ARM-parity rule A, kind 3: the same DSP frames through both images' state classifier give the same served value in 300/300 runs, non-zero in 300 (IR 60, IR 63) and 293 (IR 62) (`tools/parity6k.py classify`, [docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). The LCD trace and the 6000XP manual agree |
| IR 61 | **high:** LCD trace + 6000XP manual p.57-59. Parity doesn't lift it: the two images differ in this word, because the 12000XP sets fault bit 16 locally and the 6000XP doesn't ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)) |

### IR 6 — InternalFault (internal DTC)

- **Served from:** byte `0x20006bd5` + u16 `0x20006b22`.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`); the 6000XP manual is silent.

**Why this rating, medium:** the 12000XP's rating carries over by ARM-parity rule A, kind 3: the same DSP frames through
both images' state classifier give the same served value in 300/300 runs, non-zero in 259
(`tools/parity6k.py classify`, [docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)).

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 6 | InternalFault | raw | 1 | 0 | no | low | no |
| IR 60/61 | FaultCode | bits | 1 | 0 | no | high | no |
| IR 62/63 | WarningCode | bits | 1 | 0 | no | high | no |

<!-- End of the generated part. -->

### IR 60-63 — FaultCode / WarningCode (32-bit bitfields)

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 60 | `0x2000e37a` u32 |
| IR 61 | `0x2000e37a` u32 |
| IR 62 | `0x2000e376` u32 |
| IR 63 | `0x2000e376` u32 |

#### Bit names and ratings (XR 60)

The DSP decides most bits and sends them in the header of every frame. The ARM copies them into IR 60-63 and adds bits 0-7 of both
words and warnings 8 and 9 itself.

- ✅ **The bit positions are proven** by running the ARM's own receive code on one bit at a time (`tools/xr60_trace.py faults`).
- 📖 **What sets each bit is read from the code,** mostly the DSP image `FCAA-xx09_DSP_260715`. It hasn't been run.
- **Three bits are hidden.** The ARM moves fault 14, fault 22 and warning 24 to a flag byte (`0x2000e386`), so no register shows them.
- **Warnings 16-18 are removed while HR 226 bit 3 is on** (run without grid).
- **Names** are the manual's (troubleshooting tables, which give no bit numbers). `—` means that source has no name, or none that fits.
- **Medium** = what sets the bit fits the manual's or the Modbus PDF's meaning. **Low** = no name, no fit, or nothing found that sets it.
- **Fault 10:** the Modbus PDF calls it multiple masters; the code compares ratings, as the manual says.
- **Fault 23:** the manual gives 30 V, but the firmware default is 10.0 V.

**Faults**

| bit | what sets it | manual name | Modbus PDF (Table 10) | rating |
|---|---|---|---|---|
| 0 | ARM: no valid DSP frame | M3 Rx failure | Internal comm fault 1 | medium |
| 1 | ARM: invalid model code (`0x08021a38`) | Model fault | Model fault | medium |
| 2-7 | nothing sets them | — | — | n/a |
| 8 | parallel CAN counters timed out | Para Comm error | Parallel CAN comm lost | medium |
| 9 | no master seen for 200 counts | Para master loss | Master lost | medium |
| 10 | the parallel units' model or rating fields differ | Para rating Diff | Multiple masters | medium |
| 11 | the parallel units' grid-regulation settings differ | — | AC input inconsistent | low |
| 12 | off-grid output below 30.0 V with high current | EPS short circuit | UPS short | medium |
| 13 | relayed; the DSP condition wasn't found | — | Reverse current on UPS | low |
| 14 | DC bus voltage jumps between two samples. **Hidden:** never reaches IR 60 | Bus short circuit | BUS short | medium |
| 15 | wrong parallel phase assignment, 50 counts | Para Phase set error | Grid phases inconsistent | medium |
| 16 | relay self-test fails after 5 retries | Relay fault | Relay check | medium |
| 17 | frames from the M8 processor lost | M8 Tx failure | Internal comm fault 2 | medium |
| 18 | frames from the ARM lost | M3 Tx failure | Internal comm fault 3 | medium |
| 19 | DC bus sum or either half over its limit | Vbus over range | BUS voltage high | medium |
| 20 | grid voltage or status wrong at step 6 of the relay test | EPS connect fault | EPS connection fault | medium |
| 21 | a PV input at or above its limit, 26 counts | PV volt high | PV voltage high | medium |
| 22 | over 100 hardware over-current trips. **Hidden:** never reaches IR 61 | Hard over curr | Over-current | medium |
| 23 | neutral-to-ground voltage above HR 242 (0.1 V, at least 5.0 V, default 10.0 V), 100 counts | Neutral fault | Neutral fault | medium |
| 24 | all three PV inputs below 30.0 V with more than 5.0 A | PV short circuit | PV short | medium |
| 25 | over- or under-temperature | Temperature fault | Radiator temp out of range | medium |
| 26 | a PV input reads 50.0 V above the DC bus, 100 counts | Bus sample fault | Internal fault | medium |
| 27 | grid voltage from the DSP and from the M8 differ by over 50.0 V, 200 counts | Inconsistent | Main/redundant CPU sample inconsistent | medium |
| 28 | parallel units disagree on an on/off-grid or generator flag, 50 counts | — | — | low |
| 29 | parallel sync signal lost | Para sync loss | — | medium |
| 30 | GridBOSS voltage over 100.0 V above the inverter's own | — | — | low |
| 31 | the M8 reports that it receives nothing | M8 Rx fault | Internal comm fault 4 | medium |

**Warnings**

| bit | what sets it | manual name | Modbus PDF (Table 10) | rating |
|---|---|---|---|---|
| 0 | ARM: battery messages lost | Bat com failure | Battery comm failure | medium |
| 1 | ARM: AFCI board messages lost | AFCI com failure | AFCI comm failure | medium |
| 2 | ARM: arc detected | AFCI high | AFCI high | medium |
| 3 | ARM: meter messages lost | Meter com failure | Meter comm failure | medium |
| 4 | ARM: battery permits neither charge nor discharge for 6 messages | — | Charge/discharge forbidden by battery | medium |
| 5 | ARM: grid self-test state 2 (Italian grid codes) | — | Auto test failed | low |
| 6 | ARM: rapid-shutdown input active | RSD Active | — | medium |
| 7 | ARM: an optional RS485 device is silent (HR 233 bit 11 on) | — | LCD comm failure | low |
| 8 | ARM: firmware identity mismatch, 6 times | Fwm mismatch | FW version mismatch | medium |
| 9 | ARM: a fan is stuck | Fan stuck | Fan stuck | medium |
| 10, 11 | nothing sets them | — | — (bit 11: Parallel number out of range) | n/a |
| 12 | parallel units see grid on only some phases, or disagree about the grid | — | — | low |
| 13 | parallel: no unit is set as master | Para no BM set | — | medium |
| 14 | parallel: more than one master | Para multi BM set | — | medium |
| 15 | relayed; nothing found that sets it | — | Battery reverse connection | low |
| 16 | no grid voltage | — | Grid power outage | medium |
| 17 | grid voltage out of range | — | Grid voltage out of range | medium |
| 18 | grid frequency out of range | — | Grid frequency out of range | medium |
| 19 | relayed; nothing found that sets it | — | — | low |
| 20 | PV insulation low | — | PV insulation low | medium |
| 21 | leakage current trip | Trip by GFCI high | Leakage current high | medium |
| 22 | DC injection trip | Trip by DCI high | DCI high | medium |
| 23 | some PV inputs shorted | PV short circuit | PV short | medium |
| 24 | leakage-current module fault. **Hidden:** never reaches IR 63 | GFCI module fault | — | medium |
| 25 | battery at or above 118.1 V | — | Battery voltage high | medium |
| 26 | battery below its cut-off | — | Battery voltage low | medium |
| 27 | battery below 55.1 V | Bat open | Battery open circuit | medium |
| 28 | off-grid overload | Off-grid overload | EPS overload | medium |
| 29 | off-grid over-voltage | Off-grid overvolt | EPS voltage high | medium |
| 30 | meter reversed | Meter reversed | Meter reverse connection | medium |
| 31 | the DSP only ever clears it | Off-grid dcv high | DCV high | low |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 60, IR 61 | **high:** Monitor Center (XR 60) shows `Fault Code` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)) (always 0). Also the bit positions are black-box, and what the DSP and ARM code sets most bits for fits the manual's fault names and the Modbus PDF. Each bit has its own rating above |
| IR 62, IR 63 | **high:** Monitor Center (XR 60) shows `Warning Code` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)) (always 0). Also as IR 60 and 61, against the manual's warning names. Bit 0 also clears whenever a valid battery frame is parsed (black-box) |

### IR 6 — InternalFault (internal DTC)

#### Where each register lives (XR 60, IR 6)

| reg | served from |
|---|---|
| IR 6 | `0x2000eb9a` u8, `0x2000e386` u8 |

#### Why these ratings (XR 60, IR 6)

| field | basis |
|---|---|
| IR 6 | **low:** Modbus PDF only. High byte = a DSP fault byte, low byte = warning flags the ARM sets (📖). The codes are not worked out |

## Evidence

### IR 60-63 — FaultCode / WarningCode (32-bit bitfields)

#### Labels by source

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

| field | our description vs the Monitor Center |
|---|---|
| IR 60 FaultCode L | adds: the bit-level encoding (the Monitor Center shows only a fault status and event list) |
| IR 61 FaultCode H | adds: as IR 60 |
| IR 62 WarningCode L | adds: the bit-level encoding; the Monitor Center calls these events `Notice` or `Warning` |
| IR 63 WarningCode H | adds: as IR 62 |

#### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` cases 60/61 read the u32 at `0x2000d17c` (`STATUS+0x98` from `0x2000d0e4`), 62/63 the u32 at `0x2000d180`; L = low half, H = high half (probe `0x00001234` → L `0x1234`, H `0`).
- **HMI end:** Other-tab filler `sub_0800e60a` copies `0x2000d17c` / `0x2000d180` into rows `FaultCode:` / `AlarmCode:` (fmt 14, 32-bit hex). Notice › Fault Status / Alarm Status list the set bits by label. The labels come from two 32-row RAM tables (16-byte rows, label pointer at +0): fault rows fmt 12 at `0x20001d40`-`0x20001f30`, then warning rows fmt 13 at `0x20001f40`-`0x20002130`, each in bit order.
- **Render check (default boot):** `FaultCode: 0000 0001` (bit 0, the ARM-local E000: no DSP polling in the harness), `AlarmCode: 0000 0040` (bit 6) and Notice › Alarm Status `RsdActive`. Notice › Record shows `ComLossCtrl` entries (bit 0).
- **Render check (per bit):** seeding the served words `0x2000d17c`/`d180` doesn't stick, because the classifier rebuilds them every pass. Seeding the *inputs* the classifier composes from does stick (`--reseed`):
  - fault bits 0 and 17: the ARM-local word `0x2000d808`;
  - other fault bits: the relayed bank word `BANK+0xd0` = `0x2000cf2c`;
  - warning bits 0-9: the ARM-local word `0x2000d80c`;
  - warning bits 10-31: `BANK+0xd4` = `0x2000cf30`.

  Each bit was seeded alone and Notice › Fault Status (keys `PA11,PA8,PA8,PA11`) / Alarm Status (`…,PA8`) rendered. Every fault bit 0-31 showed exactly the label in [the table](#bit-names-and-ratings-12000xp). Every warning bit except 2 and 9 did too, next to the always-on `RsdActive`. Bits 2 and 9 came back as `RsdActive` only: the firmware recomputes them every pass. A multi-bit seed (`BANK+0xd0 = 0x08000804`) showed `BatOnMosFail`, `AcConsistent`, `Inconsistant` together.

#### Fault/alarm record (18kPV)

`sub_080211f8(word)` (fault) and its twin `sub_080214a8`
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
- **Injected events (`tools/hist_inject.py 18kpv`):** depth 20, newest first; bit 31 is
  logged; bits rising together are logged lowest first. The active flag (+1) is **not** moved by the
  shift, so only record 0's flag reliably belongs to its event. Comparison with the 6000XP / 12000XP
  history: [IR 400-519 / 1000-1119](event-history.md#18kpv).

#### Live, not latched

- **6000XP and 12000XP** (injected events): each bit follows its source on the next task-loop pass, both ways. Each rising edge is also logged
  with a timestamp in the fault or warning history
  ([IR 400-519 / 1000-1119](event-history.md#how-events-start-end-and-get-logged-injected-events)). Fault bit 31 is shown
  here but never logged.
- **18kPV** (static): the words are rebuilt from each frame, so they follow their causes too.

#### Names and terminology

- **Warning vs Alarm:** Modbus PDF `WarningCode` = HMI/12000XP manual `AlarmCode` (= 18kPV LCD `AlarmCode`).
- **Error vs fault:** the 12000XP manual glosses `FaultCode` as the inverter *error* code; same word.
- **Fault bits 2, 3, 28, 29** are *rsvd* in the Modbus PDF but named by the 12000XP HMI (and 3/28/29 by the 12000XP manual).
- **Placeholder naming:** `FaultCodeN` sits at bit N−1 (`FaultCode5` = bit 4, `FaultCode31` = bit 30), and so does `WarnCode20` (bit 19), but `WarnCode10`/`WarnCode14` sit at bits 10/14. That's cosmetic and comes from the table order, which the renders confirm.

#### Conflicts

- **E017 (12000XP, fault bit 17):** the repo treats it as the USART2 safety-CPU link loss (T08), but the HMI labels bit 17 `ComLossMppt` (and
  bit 31 `MpptLossCom`). Flagged, not corrected: the label may be a vendor naming legacy. The 18kPV supports the repo's reading: its bit 17 is
  `M8 Tx failure`, "DSP fails to receive data from M8", and its manual (p.70) makes M8 the CPU whose grid samples are compared with the DSP's
  (bit 27), i.e. the redundant/safety CPU.
  **2026-12: the HMI's label is more likely right.** The 12000XP has no safety CPU that we can find, and on its sister 6000XP E017 is the PV
  controller's silence ([`docs/98`](../../../98-safety-cpus.md#models-without-one)). What raises it on the 12000XP is open.
- **12000XP warning labels, HMI vs manual** (unresolved; the HMI label is what this image's code calls the bit, and the manual may describe a
  different firmware):
  - bit 7: `EepromReadFail` vs W007 *LCD communication fault*;
  - bit 11: `Rsvd11` vs W011 *stack overflow* (the Modbus PDF: parallel number out of range);
  - bit 14: placeholder `WarnCode14` vs W014 *multi-master*;
  - bit 19: placeholder `WarnCode20` vs W019 *AC inconsistent in parallel*.
- **18kPV fault bit 11:** LCD `Para Spec Diff` vs the Modbus PDF's "AC input inconsistent". The 18kPV manual is silent.
- **18kPV warning bit 30:** LCD `Grid Boss Com failure` vs the Modbus PDF's "Meter reverse connection" and the manual's "Meter reversed" (no bit
  given).

### IR 6 — InternalFault (internal DTC)

#### Labels by source (IR 6)

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 6 InternalFault | Modbus PDF p.8 | `InternalFault` | 0-65535; points to an internal DTC table the document doesn't contain |
|  | others | — | silent (no HMI/LCD field on any model; no EG4 or Lux manual entry; the `E026` `Internal Fault` code is a FaultCode bit, IR 60-61; the Monitor Center Overview's `Internal Sample` chart, p.12, holds bus and battery voltages, not this word) |

The Monitor Center is silent on: IR 6 InternalFault.

#### Trace evidence (12000XP, IR 6)

- **Modbus end:** IR getter `sub_0801deec` case 6: `ldrb [0x2000d0e4+0xa1]`; if 0 → `ldrh [0x2000ce5c+0xc8]`, else 0. (`tools/reg_ram_trace.py` probe `→ 0x0000` because the probe also writes the gate byte non-zero.)
- **Black-box:** T27 bank sweep (gate 0) — IR 6 mirrors `BANK+0xc8`.
- **HMI end:** none found; not rendered. `tools/ramxref.py 0x2000cf24` lists only the IR getter and the USART2 tag parser `sub_08025ab8` (its writer); `tools/hmi_data_trace.py` has no row with that source, hidden rows included.

#### Names and terminology (IR 6)

- The Modbus PDF says "see Internal DTC definitions" (p.8), a table it does not contain; no code meanings are available from any source (neither the 12000XP manual nor the 18kPV manual defines internal DTCs).
- Our firmware serves the bank word unconditionally; the factory's gate (HR 18 ≠ 0 → 0) is not reimplemented (HR 18 is non-zero only after a write).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **IR 60-63 on the XR 60 (factory):** [`test_xr60_link_factory_only.py`](../../../../tests/test_xr60_link_factory_only.py) (`make test-xr60-link`): W000, W016, W020, W026, and `test_factory_quirk_a_silent_safety_cpu_goes_unnoticed`; [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py) (`make test-regressions`) `test_a_lost_battery_warns`.
- **E017, and faults and warnings relayed from the PV controller, on the 6000XP (factory):** [`test_6000xp_link_factory_only.py`](../../../../tests/test_6000xp_link_factory_only.py) (`make test-6000xp-link`): `test_silent_pv_controller_is_e017`, `test_pv_controller_reports_reach_modbus`.

### IR 60-63 — FaultCode / WarningCode (32-bit bitfields)

- **FaultCode / WarningCode composition:** [`test_classify.c`](../../../../tests/test_classify.c) (`make test`) covers `inv_classify()` building these words — the relayed safety-CPU word merged with ARM-local E000 (bit 0) / E017 (bit 17) and the ARM-computed W008 (bit 8), E027 (bit 27) passing through (docs/22, T06a/T06b). A relayed fault composes into the word **without** changing IR 0 (State is a pure pass-through, T06b). `main.c` publishes them via `state_publish()`.
- **W006 and IR 63 bit 10 on every bench (factory):** [`test_benches_factory_only.py`](../../../../tests/test_benches_factory_only.py) (`make test-benches`): rapid shutdown with one inverter, lead-acid and two in parallel; low lead-acid battery.
- **E000 and E018, the ARM-DSP link (factory):** [`test_dsp_grid_factory_only.py`](../../../../tests/test_dsp_grid_factory_only.py) (`make test-dsp-grid`), `test_link_*`: each direction of the link cut, what stops, when, and the recovery.
- **W018 on the 12000XP (factory):** [`test_dsp_grid_factory_only.py`](../../../../tests/test_dsp_grid_factory_only.py) `test_frequency_warning_when_a_good_grid_drifts`, and none for a source wrong from the start ([docs/31 Q143](../../../31-factory-quirks.md)).
- **E017, W007, W009 and W016 on the 18kPV (factory):** [`test_18kpv_link_factory_only.py`](../../../../tests/test_18kpv_link_factory_only.py) (`make test-18kpv-link`): safety CPU silent, display silent (so here W007 is the display), a fan stuck, no grid. W006 and rapid shutdown: `make test-benches BENCH=18kpv`.
- **W020, W022 and E024 on the 18kPV (factory):** [`test_18kpv_link_factory_only.py`](../../../../tests/test_18kpv_link_factory_only.py): `test_factory_quirk_pv_joins_a_running_inverter_without_the_insulation_test`, `test_factory_quirk_no_battery_power_by_day_after_an_insulation_warning`, `test_dc_in_leg_1_stops_it`, `test_factory_quirk_dc_in_leg_2_is_not_looked_at`; [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py): `test_three_shorted_strings_are_a_fault`, and for leakage `test_leakage_protection_survives_a_leak_that_ends`.
- **E017 safety-link comms-loss (T08):** [`test_arm_sim_self_only.py`](../../../../tests/test_arm_sim_self_only.py) `test_safety_link_loss_raises_e017` — once the USART2 peer has been seen, E017 (bit 17) is raised when no CRC-valid frame arrives within the timeout and clears on the next good frame (docs/29/30; the factory threshold is sim-blocked, so ours uses a conservative default).
- **W000 BMS comms-loss (T08):** [`test_arm_sim_self_only.py`](../../../../tests/test_arm_sim_self_only.py) `test_bms_link_loss_raises_w000` — once a recognised pack frame has been seen, W000 (bit 0, "Battery communication failure") is raised when no pack frame arrives on CAN1 within the timeout and clears on the next good frame. Host W000/W008 composition in `test_classify.c`.
- **E000 DSP/USART3 comms-loss (T08):** [`test_arm_sim_self_only.py`](../../../../tests/test_arm_sim_self_only.py) `test_dsp_link_loss_raises_e000` — once the DSP has polled us on USART3, E000 (bit 0, "Internal communication fault 1") is raised when no poll arrives within the timeout and clears on the next poll. E000 is RE-confirmed as the DSP link (docs/30 "E000 = DSP link"; the factory sets it in the DSP config-push builder gated on DSP-link health).
- **W002 AFCI High (bit 2), factory oracle:** [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) `test_afci_uart4_poll_threshold_latch_and_clear`. A fake AFCI board on UART4 feeds an over-threshold arc; IR 62 bit 2 is set (and W001 bit 1 clear while the board answers), and an HR 179 bit-2 write clears it. W001 link loss is not black-box tested (too slow); it was seen rendered on the HMI. See [`arc-fault`](arc-fault.md).
- **W008 FW-version mismatch:** see [`identity`](identity.md) (identity compare, T12).
- (The **BMS** fault/warn at IR 99/100 are a different source and *are* covered — see [`bms`](bms.md).)

### IR 6 — InternalFault (internal DTC)

- **Safety-CPU telemetry (T27):** IR 6 is a live bank mirror (`+0xc8`), in the shared
  `SAFETY_TELEMETRY` contract ([`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py))
  and asserted ours==factory by `test_safety_cpu_telemetry_reaches_modbus` and the
  per-image self/factory sweeps. Our firmware serves it from the bank
  ([`safety_cpu.c`](../../../../src/safety/safety_cpu.c) `PUT(IR_INTERNAL_FAULT, +0xc8)`).
  The factory's gate on the ARM-local byte `0x2000d185` (HR 18; IR 6 = 0 when it is
  non-zero, 0 in the normal state) is a documented refinement (hand-off).

## History

### IR 60-63 — FaultCode / WarningCode (32-bit bitfields)

- 2026-12: IR 60, IR 62 and IR 63 on the 6000XP raised from high to very high by ARM-parity rule A.
- 2026-12, re-rating: the word ratings on the 12000XP and 18kPV raised from high to very high, since the wording differences are terminology
  only. 18kPV warning bits 5, 15-18 and 20 dropped from high to medium (no manual entry). 12000XP fault bit 2 went from conflict to medium.
- 2026-12: the 12000XP warning bits were rendered one by one. Before that only W001, W002, W006 and W008 had an HMI label, and the rest were low.
- **Corrected** per [`docs/33`](../../../33-usart2-telemetry-bank.md): docs/30 drafts swapped the bank words. Fault is `BANK+0xd0`, warning is
  `BANK+0xd4`.

### IR 6 — InternalFault (internal DTC)

- 2026-12: IR 6 on the 6000XP raised from low to medium by ARM-parity rule A.
- 2026-12, **corrected:** the 12000XP's gate byte and bank word were described as OR-combined; the getter disassembly shows
  a non-zero gate forces IR 6 to 0.
