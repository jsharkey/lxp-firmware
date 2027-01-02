# Fault and warning history

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 18kPV IR 500-519, 600-899, 1000-1119, HR 600.

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 400+6k | FaultHist time word 1 | all | Fault history: year and month | When the fault started: year and month, packed as in HR 12. Entry 0 is the newest. Bits 0-7: Year minus 2000; Bits 8-15: Month. **12000XP:** Low byte year - 2000, high byte month. The unit's own screen shows the records: Notice > Record, pages 1-4. **6000XP:** Low byte year - 2000, high byte month. The unit's own screen shows the records: setting 22, as `E nn`. **18kPV/XR 60:** Not served. | firmware trace |
| IR 401+6k | FaultHist time word 2 | all | Fault history: day and hour | When the fault started: day and hour, packed as in HR 13. Entry 0 is the newest. Bits 0-7: Day; Bits 8-15: Hour. **12000XP:** Low byte day, high byte hour. The unit's own screen shows the records: Notice > Record, pages 1-4. **6000XP:** Low byte day, high byte hour. The unit's own screen shows the records: setting 22, as `E nn`. **18kPV/XR 60:** Not served. | firmware trace |
| IR 402+6k | FaultHist time word 3 | all | Fault history: minute and second | When the fault started: minute and second, packed as in HR 14. Entry 0 is the newest. Bits 0-7: Minute; Bits 8-15: Second. **12000XP:** Low byte minute, high byte second. The unit's own screen shows the records: Notice > Record, pages 1-4. **6000XP:** Low byte minute, high byte second. The unit's own screen shows the records: setting 22, as `E nn`. **18kPV/XR 60:** Not served. | firmware trace |
| IR 403+6k | FaultHist code | all | Fault history: code | Which fault started: its bit number in FaultCode (IR 60/61). An empty entry is all zeros, and 0 is also a valid code, so test the time words. **12000XP:** The unit's own screen shows the records: Notice > Record, pages 1-4. **6000XP:** The unit's own screen shows the records: setting 22, as `E nn`. **18kPV/XR 60:** Not served. | firmware trace |
| IR 404-405+6k | FaultHist spare | all | Fault history: spare | Always 0. **18kPV/XR 60:** Not served. | firmware trace |
| IR 600-603 | StopBits | all | Bits behind the last stop | Which conditions made the inverter last stop, one byte per register, low byte first. The first digit of the exit reason says which bits they are: 2 DSP fault, 3 hardware trip (IR 600-601 only), 4 fault bits from the App. They stay until the next such stop. The name is ours. **6000XP:** For exit reason 2 only. **18kPV/XR 60:** Not served. | firmware trace |
| IR 604 | DspFaultCount | 12000XP, 18kPV, XR 60 | DSP fault count | Faults since the DSP started. The name is ours. **12000XP:** 0 before DSP 0x06. **18kPV/XR 60:** Not served. | firmware trace |
| IR 604 | DspSpare | 6000XP | DSP word without a meaning | Always 255. It is not part of the DSP's diagnosis words: the message is longer than the list that it carries. The name is ours. | firmware trace |
| IR 628/629 | InvPowerAvg | all | Inverter power, fine | Average power of the inverter, both legs, with its sign. The same value as PinvSigned, in finer steps. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 630/631 | BatPowerAvg | all | Battery power, fine | Average power of the battery, with its sign. As PbatSigned, in finer steps and with small values kept. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 632 | GridCurrLimitNeg | all | Limit of the current drawn from the AC side | The most current that the control loop may draw from the grid or generator, as a negative peak value. Divide by 1.41 for RMS. 0 unless on grid. Doubled while one AC leg alone is connected. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 633 | GridCurrLimitPos | all | Limit of the current fed into the AC side | The most current that the control loop may feed into the AC side, as a peak value. Divide by 1.41 for RMS. 0 unless on grid. Doubled while one AC leg alone is connected. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 634 | BatCurrSet | all | Battery current setpoint | The battery current that the power control asks for; positive is discharge. 0 unless on grid. Measured on the battery-side bus, so multiply by 6 for the current at the battery. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 635 | BatCurrMax | all | Battery current, upper limit | Upper limit of the battery current setpoint, so the most discharge. Measured on the battery-side bus, so multiply by 6 for the current at the battery. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 636 | BatCurrMin | all | Battery current, lower limit | Lower limit of the battery current setpoint, so the most charge, as a negative value. Measured on the battery-side bus, so multiply by 6 for the current at the battery. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 640 | OutputProtection | all | Off-grid output protection | What the checks of the off-grid output have found. Bits without a name are unused or always 0. The name is ours. Bit 0: Load over 150 %; Bit 1: Load over 110 %; Bit 3: Load over the limit of the power class; Bit 4: Output voltage too low; Bit 5: Main bus too low for the output; Bit 6: Battery discharge over its limit; Bit 7: Output voltage too high; Bit 8: Short circuit seen; Bit 9: Short circuit confirmed; Bit 10: Load over 105 % now; Bit 12: Load connection wrong; Bit 14: Reverse power; Bit 15: Halves of the main bus unequal. **12000XP:** The power class limit is 115, 118 or 128 %, for power rating codes 4, 5 and 7 of HR 0. On DSP 0x09 the condition for bit 12 never comes true, and no code was found that sets bit 14. 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 641 | OutputLockout | all | Off-grid output lockouts | Which faults keep the off-grid output locked out. The name is ours. Bit 0: Overload; Bit 1: Output voltage too high; Bit 2: Short circuit. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 642 | TempProtection | all | Temperature protection | What the checks of the two temperature sensors have found. The name is ours. Bit 0: Sensor 1 too cold; Bit 1: Sensor 2 too cold; Bit 2: Sensor 1 hot, warning; Bit 3: Sensor 2 hot, warning; Bit 4: Sensor 1 too hot, stop; Bit 5: Sensor 2 too hot, stop; Bit 6: The two sensors disagree. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 645 | Pv1VoltSet | all | PV1 voltage setpoint | The voltage that the PV1 tracker is aiming for. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 646 | Pv2VoltSet | all | PV2 voltage setpoint | The voltage that the PV2 tracker is aiming for. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 647 | PvStatus_copy | all | PV status (copy) | The same word as IR 523. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 648 | PvOverLimit | all | PV over its limit | Which PV input is being held back, and by which limit. The name is ours. Bit 0: PV1 over the power limit; Bit 1: PV2 over the power limit; Bit 2: PV1 over the current limit; Bit 3: PV2 over the current limit. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 649 | ConverterStages | all | Converter stages | What the converter stages are asked to do or are doing. The name is ours. Bit 0: Battery converter wanted; Bit 1: PV soft start; Bit 2: Waking the battery from AC wanted; Bit 3: Waking the battery from AC; Bit 4: Insulation test needed. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 650 | PvControl | all | PV converter control | State of the PV and battery converters. The name is ours. Bit 0: PV allowed; Bit 2: PV1 soft start; Bit 3: PV2 soft start; Bit 5: PV1 runs; Bit 6: PV2 runs; Bit 8: PV1 tracking on; Bit 9: PV2 tracking on; Bit 11: Battery converter on; Bit 12: PV regulating; Bit 13: Start delay running; Bit 14: Start delay over. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 651 | PvInsulationResult | all | PV insulation test result | The result of the last insulation test. Both bits 0 means no result yet. The name is ours. Bit 0: Passed; Bit 1: Failed. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 652 | BusVoltSet | all | Main bus voltage setpoint | The main bus voltage that the control loop aims for. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 653 | BusVoltSetPv | all | Main bus voltage setpoint for PV | BusVoltForPv plus 10.0 V, within its limits. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 654 | BusVoltForPv | all | Main bus voltage for PV | The main bus voltage that the PV inputs ask for. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 655 | BusVoltNeeded | all | Lowest main bus voltage needed | The lowest main bus voltage that the AC side needs. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 656 | PvInputModeNow | all | PV input mode in use | How the DSP is running the PV inputs now. The name is ours. 1 = PV1 only; 2 = PV2 only; 3 = separate; 4 = parallel. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 657 | PowerStageFlags | all | Power stage flags | Which power stages and control loops are on. The name is ours. Bit 0: Inverter on; Bit 3: Inverter loop ran; Bit 4: Battery loop ran; Bit 5: Balance loop ran; Bit 6: No fault, power stages may run; Bit 7: PV1 on; Bit 8: PV2 on; Bit 9: PV3 on. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 658 | StatusFlags_copy | all | Status flags (copy) | The same word as StatusFlags (IR 14). The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 659/660 | ParallelLink_copy | all | Parallel link words (copy) | The same words as IR 533-534, with the low word first. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 661/662 | DspStatus1_copy | all | DSP state bits (copy) | The same words as DspStatus1 (IR 90-91), with the low word first. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 663 | AppCommands | all | Command bits from the App | Command bits that the App sends to the DSP. Not traced bit by bit. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 664 | ParallelCommands | all | Command bits of all parallel units | The command bits of all parallel units, combined. Only bits 0, 2, 4 and 5 are used, and their meaning is not traced. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 665 | ConverterStatus_copy | all | Converter status (copy) | The same word as IR 535. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 666 | AppRequest_copy | all | Requests to the DSP (copy) | The same word as AppRequest (IR 94). The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 667 | InternalFault_copy | all | Internal diagnostic word (copy) | The same word as InternalFault (IR 6). The name is ours. **12000XP:** Bits are in docs/73. 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 668 | RunFlags | all | Run flags | Flags for starting, stopping and going on grid. The name is ours. Bit 0: Offset samples taken; Bit 1: Grid-loss check on; Bit 2: Stop the inverter at the next zero crossing; Bit 5: Waiting to go on grid; Bit 6: Wait to go on grid is over; Bit 7: Has been on grid; Bit 11: Grid phase order: detection started; Bit 12: Grid phase order: known; Bit 13: Grid phase order: in use; Bit 14: Copy of HR 17 bit 0. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 669 | BatCurrRef | all | Battery current-loop reference | The current that the battery loop follows, after all limits; positive is discharge. Measured on the battery-side bus, so multiply by 6 for the current at the battery. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 670 | GridCurrRef | all | Grid current-loop reference | The current wanted on the AC side, as a peak value. Divide by 1.41 for RMS. It comes from the main bus voltage loops. The name is ours. **12000XP:** 0 before DSP 0x09. **18kPV/XR 60:** Not served. **6000XP:** Always 0. | firmware trace |
| IR 1000+6k | WarnHist time word 1 | all | Warning history: year and month | When the warning started: year and month, packed as in HR 12. Entry 0 is the newest. Bits 0-7: Year minus 2000; Bits 8-15: Month. **12000XP:** Low byte year - 2000, high byte month. The unit's own screen shows the records: Notice > Record, pages 5-8. **6000XP:** Low byte year - 2000, high byte month. The unit's own screen shows the records: setting 22, as `A nn`. **18kPV/XR 60:** Not served. | firmware trace |
| IR 1001+6k | WarnHist time word 2 | all | Warning history: day and hour | When the warning started: day and hour, packed as in HR 13. Entry 0 is the newest. Bits 0-7: Day; Bits 8-15: Hour. **12000XP:** Low byte day, high byte hour. The unit's own screen shows the records: Notice > Record, pages 5-8. **6000XP:** Low byte day, high byte hour. The unit's own screen shows the records: setting 22, as `A nn`. **18kPV/XR 60:** Not served. | firmware trace |
| IR 1002+6k | WarnHist time word 3 | all | Warning history: minute and second | When the warning started: minute and second, packed as in HR 14. Entry 0 is the newest. Bits 0-7: Minute; Bits 8-15: Second. **12000XP:** Low byte minute, high byte second. The unit's own screen shows the records: Notice > Record, pages 5-8. **6000XP:** Low byte minute, high byte second. The unit's own screen shows the records: setting 22, as `A nn`. **18kPV/XR 60:** Not served. | firmware trace |
| IR 1003+6k | WarnHist code | all | Warning history: code | Which warning started: its bit number in WarningCode (IR 62/63). An empty entry is all zeros, and 0 is also a valid code, so test the time words. **12000XP:** The unit's own screen shows the records: Notice > Record, pages 5-8. **6000XP:** The unit's own screen shows the records: setting 22, as `A nn`. **18kPV/XR 60:** Not served. | firmware trace |
| IR 1004-1005+6k | WarnHist spare | all | Warning history: spare | Always 0. **18kPV/XR 60:** Not served. | firmware trace |
| IR 605-627 | — | all | unnamed | Nothing names it. **18kPV/XR 60:** Not served. **12000XP/6000XP:** Always 0. | firmware trace |
| IR 637-639 | — | all | unnamed | Nothing names it. **18kPV/XR 60:** Not served. **12000XP/6000XP:** Always 0. | firmware trace |
| IR 643-644 | — | all | unnamed | Nothing names it. **18kPV/XR 60:** Not served. **12000XP/6000XP:** Always 0. | firmware trace |
| IR 671-899 | — | all | unnamed | Nothing names it. **18kPV/XR 60:** Not served. **12000XP/6000XP:** Always 0. | firmware trace |

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 600 | ClearExitReasons | Clear the exit reasons | Clears both exit reasons, over and over, until 0 is written. Leave it at 0, as it removes what you need to find out why the inverter stopped. The name is ours. **12000XP:** IR 600-603 stay as they are. **6000XP:** IR 600-603 stay as they are. **18kPV:** Not served. | firmware trace |

<!-- End of the generated part. -->

Entry `k` = 0 (newest) … 19 (oldest).

## Behavior

> **Dongle Modbus**, input registers (func `0x04`, read-only). [Index](../registers.md) · [method and rating scale](../provenance.md) · [all fields](../fields.md)
>
> **Undocumented:** none of these is in the EG4 18kPV-12LV Modbus PDF or in `modbus_map.h`. Found in the 6000XP `ccaa-xx12xx`
> pass ([docs/57](../../../57-6000xp-modbus-surface.md#modbus-surface-black-box-emulated-2026-12)) and confirmed on the 12000XP `ceaa-07xx`.

- **Two lists of 20 events, newest first:** faults at IR 400-519, warnings at IR 1000-1119, 6 registers per entry. The 12000XP
  and 6000XP serve both; the 18kPV serves neither.
- **An entry records when an event started, never when it ended.** A bit that stays set logs once.
- **An empty entry is all zeros,** so count the entries with a non-zero word.
- **IR 60-63 are live, not latched.** A fault or warning disappears from them when its cause ends; this list is the only record.

### What an entry holds

| word | content |
|---|---|
| +0 | HR 12 at the event: low byte year − 2000, high byte month |
| +1 | HR 13: low day, high hour |
| +2 | HR 14: low minute, high second |
| +3 | bit number of IR 60/61 (fault table) or IR 62/63 (warning table) |
| +4, +5 | 0 |

The time is the RTC copy at `0x20007168`, taken in the pass that saw the edge. Emulated: an event at
2026-12-20 12:30:17 gave `0c1a 0c14 111e 0005 0000 0000`, the same three words HR 12-14 returned.

The time words copy the RTC bytes in the same order HR 12-14 serve them; how a reader splits them into year, month, day and so on
follows [HR 12-14](device-settings.md). The code is the **bit number** of the fault or warning word, the same number the 6000XP LCD
shows as its 2-digit code ([docs/12](../../../12-6000xp.md)).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 400+6k | FaultHist time word 1 | — | 1 | 0 | yes | high | no |
| IR 401+6k | FaultHist time word 2 | — | 1 | 0 | yes | high | no |
| IR 402+6k | FaultHist time word 3 | — | 1 | 0 | yes | high | no |
| IR 403+6k | FaultHist code | — | 1 | 0 | yes | high | no |
| IR 404-405+6k | FaultHist spare | — | 1 | 0 | no | low | no |
| IR 600-603 | StopBits | bits | — | — | no | low | no |
| IR 604 | DspFaultCount | — | 1 | 0 | no | low | no |
| IR 628/629 | InvPowerAvg | W | 0.1 (signed) | 1 | no | low | no |
| IR 630/631 | BatPowerAvg | W | 0.1 (signed) | 1 | no | low | no |
| IR 632 | GridCurrLimitNeg | A | 0.1 (signed) | 1 | no | low | no |
| IR 633 | GridCurrLimitPos | A | 0.1 (signed) | 1 | no | low | no |
| IR 634 | BatCurrSet | A | 0.01 (signed) | 2 | no | low | no |
| IR 635 | BatCurrMax | A | 0.01 (signed) | 2 | no | low | no |
| IR 636 | BatCurrMin | A | 0.01 (signed) | 2 | no | low | no |
| IR 640 | OutputProtection | bits | — | — | no | low | no |
| IR 641 | OutputLockout | bits | — | — | no | low | no |
| IR 642 | TempProtection | bits | — | — | no | low | no |
| IR 645 | Pv1VoltSet | V | 0.1 | 1 | no | low | no |
| IR 646 | Pv2VoltSet | V | 0.1 | 1 | no | low | no |
| IR 647 | PvStatus_copy | bits | — | — | no | low | no |
| IR 648 | PvOverLimit | bits | — | — | no | low | no |
| IR 649 | ConverterStages | bits | — | — | no | low | no |
| IR 650 | PvControl | bits | — | — | no | low | no |
| IR 651 | PvInsulationResult | bits | — | — | no | low | no |
| IR 652 | BusVoltSet | V | 0.1 | 1 | no | low | no |
| IR 653 | BusVoltSetPv | V | 0.1 | 1 | no | low | no |
| IR 654 | BusVoltForPv | V | 0.1 | 1 | no | low | no |
| IR 655 | BusVoltNeeded | V | 0.1 | 1 | no | low | no |
| IR 656 | PvInputModeNow | — | 1 | 0 | no | low | no |
| IR 657 | PowerStageFlags | bits | — | — | no | low | no |
| IR 658 | StatusFlags_copy | bits | — | — | no | low | no |
| IR 659/660 | ParallelLink_copy | bits | — | — | no | low | no |
| IR 661/662 | DspStatus1_copy | bits | — | — | no | low | no |
| IR 663 | AppCommands | bits | — | — | no | low | no |
| IR 664 | ParallelCommands | bits | — | — | no | low | no |
| IR 665 | ConverterStatus_copy | bits | — | — | no | low | no |
| IR 666 | AppRequest_copy | bits | — | — | no | low | no |
| IR 667 | InternalFault_copy | bits | — | — | no | low | no |
| IR 668 | RunFlags | bits | — | — | no | low | no |
| IR 669 | BatCurrRef | A | 0.01 (signed) | 2 | no | low | no |
| IR 670 | GridCurrRef | A | 0.1 (signed) | 1 | no | low | no |
| IR 1000+6k | WarnHist time word 1 | — | 1 | 0 | yes | high | no |
| IR 1001+6k | WarnHist time word 2 | — | 1 | 0 | yes | high | no |
| IR 1002+6k | WarnHist time word 3 | — | 1 | 0 | yes | high | no |
| IR 1003+6k | WarnHist code | — | 1 | 0 | yes | high | no |
| IR 1004-1005+6k | WarnHist spare | — | 1 | 0 | no | low | no |
| IR 605-627 | — | — | — | — | no | n/a (unused) | no |
| IR 637-639 | — | — | — | — | no | n/a (unused) | no |
| IR 643-644 | — | — | — | — | no | n/a (unused) | no |
| IR 671-899 | — | — | — | — | no | n/a (unused) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 600 | ClearExitReasons | bool | — | — | no | low | Modbus 0-1 (0) |

<!-- End of the generated part. -->

> Firmware: `ceaa-07xx`.

The tables, writer and saver are described with the 6000XP's under [Evidence](#where-the-data-comes-from); the two images behave the
same unless a difference is named there.

### Why these ratings

| field | basis |
|---|---|
| IR 400-403, 1000-1003, per record | **high:** the screen's Error Record and Alarm Record pages show the same date, time and code + 12000XP manual ([docs/76](../../../76-raising-confidence.md)) |
| IR 404-405 and the like, up to 519; IR 1004-1005 and the like, up to 1119 | **low:** firmware trace: table serve and writer emulated with injected events (`tools/hist_inject.py`). They read 0 on the real-unit capture, which polls only IR 0-380 and 5000+ |
| IR 600-603 | **low:** run from the DSP's builder to a Modbus read ([docs/73](../../../73-dsp-debug-table.md)) |
| IR 604-670, apart from the next row | **low:** internal words of the DSP. That each word reaches its register was run for most of them; what they mean was read in the code only, and none was compared with a real unit ([docs/73](../../../73-dsp-debug-table.md)) |
| IR 605-627, 637-639, 643-644, 671-699 | **always 0:** no writer found in the DSP |
| IR 700-899 | **always 0:** the DSP never sends these pages (emulated) |
| HR 600 | **low:** the write, the frame to the DSP and the clearing were run ([docs/73](../../../73-dsp-debug-table.md)). No vendor document names it |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 400+6k | FaultHist time word 1 | — | — | — | no | n/a (not served) | no |
| IR 401+6k | FaultHist time word 2 | — | — | — | no | n/a (not served) | no |
| IR 402+6k | FaultHist time word 3 | — | — | — | no | n/a (not served) | no |
| IR 403+6k | FaultHist code | — | — | — | no | n/a (not served) | no |
| IR 404-405+6k | FaultHist spare | — | — | — | no | n/a (not served) | no |
| IR 600-603 | StopBits | — | — | — | no | n/a (not served) | no |
| IR 604 | DspFaultCount | — | — | — | no | n/a (not served) | no |
| IR 628/629 | InvPowerAvg | — | — | — | no | n/a (not served) | no |
| IR 630/631 | BatPowerAvg | — | — | — | no | n/a (not served) | no |
| IR 632 | GridCurrLimitNeg | — | — | — | no | n/a (not served) | no |
| IR 633 | GridCurrLimitPos | — | — | — | no | n/a (not served) | no |
| IR 634 | BatCurrSet | — | — | — | no | n/a (not served) | no |
| IR 635 | BatCurrMax | — | — | — | no | n/a (not served) | no |
| IR 636 | BatCurrMin | — | — | — | no | n/a (not served) | no |
| IR 640 | OutputProtection | — | — | — | no | n/a (not served) | no |
| IR 641 | OutputLockout | — | — | — | no | n/a (not served) | no |
| IR 642 | TempProtection | — | — | — | no | n/a (not served) | no |
| IR 645 | Pv1VoltSet | — | — | — | no | n/a (not served) | no |
| IR 646 | Pv2VoltSet | — | — | — | no | n/a (not served) | no |
| IR 647 | PvStatus_copy | — | — | — | no | n/a (not served) | no |
| IR 648 | PvOverLimit | — | — | — | no | n/a (not served) | no |
| IR 649 | ConverterStages | — | — | — | no | n/a (not served) | no |
| IR 650 | PvControl | — | — | — | no | n/a (not served) | no |
| IR 651 | PvInsulationResult | — | — | — | no | n/a (not served) | no |
| IR 652 | BusVoltSet | — | — | — | no | n/a (not served) | no |
| IR 653 | BusVoltSetPv | — | — | — | no | n/a (not served) | no |
| IR 654 | BusVoltForPv | — | — | — | no | n/a (not served) | no |
| IR 655 | BusVoltNeeded | — | — | — | no | n/a (not served) | no |
| IR 656 | PvInputModeNow | — | — | — | no | n/a (not served) | no |
| IR 657 | PowerStageFlags | — | — | — | no | n/a (not served) | no |
| IR 658 | StatusFlags_copy | — | — | — | no | n/a (not served) | no |
| IR 659/660 | ParallelLink_copy | — | — | — | no | n/a (not served) | no |
| IR 661/662 | DspStatus1_copy | — | — | — | no | n/a (not served) | no |
| IR 663 | AppCommands | — | — | — | no | n/a (not served) | no |
| IR 664 | ParallelCommands | — | — | — | no | n/a (not served) | no |
| IR 665 | ConverterStatus_copy | — | — | — | no | n/a (not served) | no |
| IR 666 | AppRequest_copy | — | — | — | no | n/a (not served) | no |
| IR 667 | InternalFault_copy | — | — | — | no | n/a (not served) | no |
| IR 668 | RunFlags | — | — | — | no | n/a (not served) | no |
| IR 669 | BatCurrRef | — | — | — | no | n/a (not served) | no |
| IR 670 | GridCurrRef | — | — | — | no | n/a (not served) | no |
| IR 1000+6k | WarnHist time word 1 | — | — | — | no | n/a (not served) | no |
| IR 1001+6k | WarnHist time word 2 | — | — | — | no | n/a (not served) | no |
| IR 1002+6k | WarnHist time word 3 | — | — | — | no | n/a (not served) | no |
| IR 1003+6k | WarnHist code | — | — | — | no | n/a (not served) | no |
| IR 1004-1005+6k | WarnHist spare | — | — | — | no | n/a (not served) | no |
| IR 605-627 | — | — | — | — | no | n/a (not served) | no |
| IR 637-639 | — | — | — | — | no | n/a (not served) | no |
| IR 643-644 | — | — | — | — | no | n/a (not served) | no |
| IR 671-899 | — | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 600 | ClearExitReasons | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

> Firmware: `FAAB-1Bxx_20240528_App`. Checks: `python3 tools/hist_inject.py 18kpv` (16 checks, all pass).

**None of these ranges is served.** The 18kPV's func-04 handler (`sub_0801c5a8`) has none of the
ARM images' pre-dispatch ranges. It accepts a read only if it ends at or below IR 500, or lies within
IR 5000-5126, with a count of 1-127; anything else gets **exception 3**.

- IR 400-499 read 0: the serializer never writes that part of the buffer.
- IR 500-519, 600-899 and 1000-1119 get exception 3.
- (IR 186-245 aren't always 0 either: they echo HR 186-245, see [IR 153-235](diagnostics.md#18kpv).)

The 18kPV keeps [its own history, for the LCD only](#the-18kpvs-own-history-lcd-only).

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 400+6k | FaultHist time word 1 | — | 1 | 0 | yes | high | no |
| IR 401+6k | FaultHist time word 2 | — | 1 | 0 | yes | high | no |
| IR 402+6k | FaultHist time word 3 | — | 1 | 0 | yes | high | no |
| IR 403+6k | FaultHist code | — | 1 | 0 | yes | high | no |
| IR 404-405+6k | FaultHist spare | — | 1 | 0 | no | low | no |
| IR 600-603 | StopBits | bits | — | — | no | low | no |
| IR 604 | DspSpare | — | — | — | no | low | no |
| IR 628/629 | InvPowerAvg | — | — | — | no | n/a (unused) | no |
| IR 630/631 | BatPowerAvg | — | — | — | no | n/a (unused) | no |
| IR 632 | GridCurrLimitNeg | — | — | — | no | n/a (unused) | no |
| IR 633 | GridCurrLimitPos | — | — | — | no | n/a (unused) | no |
| IR 634 | BatCurrSet | — | — | — | no | n/a (unused) | no |
| IR 635 | BatCurrMax | — | — | — | no | n/a (unused) | no |
| IR 636 | BatCurrMin | — | — | — | no | n/a (unused) | no |
| IR 640 | OutputProtection | — | — | — | no | n/a (unused) | no |
| IR 641 | OutputLockout | — | — | — | no | n/a (unused) | no |
| IR 642 | TempProtection | — | — | — | no | n/a (unused) | no |
| IR 645 | Pv1VoltSet | — | — | — | no | n/a (unused) | no |
| IR 646 | Pv2VoltSet | — | — | — | no | n/a (unused) | no |
| IR 647 | PvStatus_copy | — | — | — | no | n/a (unused) | no |
| IR 648 | PvOverLimit | — | — | — | no | n/a (unused) | no |
| IR 649 | ConverterStages | — | — | — | no | n/a (unused) | no |
| IR 650 | PvControl | — | — | — | no | n/a (unused) | no |
| IR 651 | PvInsulationResult | — | — | — | no | n/a (unused) | no |
| IR 652 | BusVoltSet | — | — | — | no | n/a (unused) | no |
| IR 653 | BusVoltSetPv | — | — | — | no | n/a (unused) | no |
| IR 654 | BusVoltForPv | — | — | — | no | n/a (unused) | no |
| IR 655 | BusVoltNeeded | — | — | — | no | n/a (unused) | no |
| IR 656 | PvInputModeNow | — | — | — | no | n/a (unused) | no |
| IR 657 | PowerStageFlags | — | — | — | no | n/a (unused) | no |
| IR 658 | StatusFlags_copy | — | — | — | no | n/a (unused) | no |
| IR 659/660 | ParallelLink_copy | — | — | — | no | n/a (unused) | no |
| IR 661/662 | DspStatus1_copy | — | — | — | no | n/a (unused) | no |
| IR 663 | AppCommands | — | — | — | no | n/a (unused) | no |
| IR 664 | ParallelCommands | — | — | — | no | n/a (unused) | no |
| IR 665 | ConverterStatus_copy | — | — | — | no | n/a (unused) | no |
| IR 666 | AppRequest_copy | — | — | — | no | n/a (unused) | no |
| IR 667 | InternalFault_copy | — | — | — | no | n/a (unused) | no |
| IR 668 | RunFlags | — | — | — | no | n/a (unused) | no |
| IR 669 | BatCurrRef | — | — | — | no | n/a (unused) | no |
| IR 670 | GridCurrRef | — | — | — | no | n/a (unused) | no |
| IR 1000+6k | WarnHist time word 1 | — | 1 | 0 | yes | high | no |
| IR 1001+6k | WarnHist time word 2 | — | 1 | 0 | yes | high | no |
| IR 1002+6k | WarnHist time word 3 | — | 1 | 0 | yes | high | no |
| IR 1003+6k | WarnHist code | — | 1 | 0 | yes | high | no |
| IR 1004-1005+6k | WarnHist spare | — | 1 | 0 | no | low | no |
| IR 605-627 | — | — | — | — | no | n/a (unused) | no |
| IR 637-639 | — | — | — | — | no | n/a (unused) | no |
| IR 643-644 | — | — | — | — | no | n/a (unused) | no |
| IR 671-899 | — | — | — | — | no | n/a (unused) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 600 | ClearExitReasons | bool | — | — | no | low | Modbus 0-1 (0) |

<!-- End of the generated part. -->

> Firmware: `ccaa-xx12xx_comm_250806`.

The table bases, writer and caller are in [Where the data comes from](#where-the-data-comes-from).
The history needs bit 7 of `0x200071a8`, which no input register serves. On a cold emulated boot every
history register reads 0.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 400-403, 1000-1003, per record | **high:** the panel shows the same records + 6000XP manual ([docs/76](../../../76-raising-confidence.md)) |
| IR 404-405 and the like, up to 519; IR 1004-1005 and the like, up to 1119 | **low:** firmware trace + writer emulated with injected events (`tools/hist_inject.py`). The LCD history page isn't traced, and no manual or Modbus PDF entry exists |
| IR 600-603, HR 600 | **low:** as the 12000XP |
| IR 604 | **low:** the message carries one word more than the DSP's list holds ([docs/73](../../../73-dsp-debug-table.md)) |
| IR 605-899 | **always 0:** nothing is sent for them (emulated) |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 400+6k | FaultHist time word 1 | — | — | — | no | n/a (not served) | no |
| IR 401+6k | FaultHist time word 2 | — | — | — | no | n/a (not served) | no |
| IR 402+6k | FaultHist time word 3 | — | — | — | no | n/a (not served) | no |
| IR 403+6k | FaultHist code | — | — | — | no | n/a (not served) | no |
| IR 404-405+6k | FaultHist spare | — | — | — | no | n/a (not served) | no |
| IR 600-603 | StopBits | — | — | — | no | n/a (not served) | no |
| IR 604 | DspFaultCount | — | — | — | no | n/a (not served) | no |
| IR 628/629 | InvPowerAvg | — | — | — | no | n/a (not served) | no |
| IR 630/631 | BatPowerAvg | — | — | — | no | n/a (not served) | no |
| IR 632 | GridCurrLimitNeg | — | — | — | no | n/a (not served) | no |
| IR 633 | GridCurrLimitPos | — | — | — | no | n/a (not served) | no |
| IR 634 | BatCurrSet | — | — | — | no | n/a (not served) | no |
| IR 635 | BatCurrMax | — | — | — | no | n/a (not served) | no |
| IR 636 | BatCurrMin | — | — | — | no | n/a (not served) | no |
| IR 640 | OutputProtection | — | — | — | no | n/a (not served) | no |
| IR 641 | OutputLockout | — | — | — | no | n/a (not served) | no |
| IR 642 | TempProtection | — | — | — | no | n/a (not served) | no |
| IR 645 | Pv1VoltSet | — | — | — | no | n/a (not served) | no |
| IR 646 | Pv2VoltSet | — | — | — | no | n/a (not served) | no |
| IR 647 | PvStatus_copy | — | — | — | no | n/a (not served) | no |
| IR 648 | PvOverLimit | — | — | — | no | n/a (not served) | no |
| IR 649 | ConverterStages | — | — | — | no | n/a (not served) | no |
| IR 650 | PvControl | — | — | — | no | n/a (not served) | no |
| IR 651 | PvInsulationResult | — | — | — | no | n/a (not served) | no |
| IR 652 | BusVoltSet | — | — | — | no | n/a (not served) | no |
| IR 653 | BusVoltSetPv | — | — | — | no | n/a (not served) | no |
| IR 654 | BusVoltForPv | — | — | — | no | n/a (not served) | no |
| IR 655 | BusVoltNeeded | — | — | — | no | n/a (not served) | no |
| IR 656 | PvInputModeNow | — | — | — | no | n/a (not served) | no |
| IR 657 | PowerStageFlags | — | — | — | no | n/a (not served) | no |
| IR 658 | StatusFlags_copy | — | — | — | no | n/a (not served) | no |
| IR 659/660 | ParallelLink_copy | — | — | — | no | n/a (not served) | no |
| IR 661/662 | DspStatus1_copy | — | — | — | no | n/a (not served) | no |
| IR 663 | AppCommands | — | — | — | no | n/a (not served) | no |
| IR 664 | ParallelCommands | — | — | — | no | n/a (not served) | no |
| IR 665 | ConverterStatus_copy | — | — | — | no | n/a (not served) | no |
| IR 666 | AppRequest_copy | — | — | — | no | n/a (not served) | no |
| IR 667 | InternalFault_copy | — | — | — | no | n/a (not served) | no |
| IR 668 | RunFlags | — | — | — | no | n/a (not served) | no |
| IR 669 | BatCurrRef | — | — | — | no | n/a (not served) | no |
| IR 670 | GridCurrRef | — | — | — | no | n/a (not served) | no |
| IR 1000+6k | WarnHist time word 1 | — | — | — | no | n/a (not served) | no |
| IR 1001+6k | WarnHist time word 2 | — | — | — | no | n/a (not served) | no |
| IR 1002+6k | WarnHist time word 3 | — | — | — | no | n/a (not served) | no |
| IR 1003+6k | WarnHist code | — | — | — | no | n/a (not served) | no |
| IR 1004-1005+6k | WarnHist spare | — | — | — | no | n/a (not served) | no |
| IR 605-627 | — | — | — | — | no | n/a (not served) | no |
| IR 637-639 | — | — | — | — | no | n/a (not served) | no |
| IR 643-644 | — | — | — | — | no | n/a (not served) | no |
| IR 671-899 | — | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 600 | ClearExitReasons | — | — | — | no | — | — |

<!-- End of the generated part. -->

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 400 | constant 0 |
| IR 401 | constant 0 |
| IR 402 | constant 0 |
| IR 403 | constant 0 |
| IR 404 | constant 0 |
| IR 600-899 | exception |
| IR 1000 | exception |
| IR 1001 | exception |
| IR 1002 | exception |
| IR 1003 | exception |
| IR 1004 | exception |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 400+6k, IR 401+6k, IR 402+6k, IR 403+6k, IR 404+6k, 405+6k | **n/a (not served):** the register answers a constant 0 and reads no RAM |
| IR 600-899, IR 1000+6k, IR 1001+6k, IR 1002+6k, IR 1003+6k, IR 1004+6k, 1005+6k | **n/a (not served):** the register is refused with an exception |

## Evidence

No vendor document or screen names these registers.

### Where the data comes from

The function-`0x04` read handler checks these ranges **before** it calls the per-register getter
(6000XP `0x08036248`-`0x080363ea`; 12000XP `0x0801f16a`-`0x0801f2b0`). The getter-only sweep in
`tools/reg_ram_trace.py` therefore never saw them, and listed them as unserved:

| range | source (6000XP / 12000XP) | layout |
|---|---|---|
| IR 154-169 | struct `0x200068ac` / `0x2000cd5c`, +0x44..+0x63 | see [IR 153-235](diagnostics.md) |
| **IR 400-519** | `0x200066ac` / `0x2000cb5c` | **fault history**, 20 entries × 6 registers |
| IR 600-899 | `0x20005804` / `0x2000b910` | 300 words, cleared at boot. The DSP's tag 5 message fills only IR 600-699 on the 12000XP and IR 600-604 on the 6000XP |
| **IR 1000-1119** | `0x200067ac` / `0x2000cc5c` | **warning history**, 20 entries × 6 registers |
| IR 5000-5126 | `sub_0803a288` / per-pack path | [per-pack bank](battery-packs.md) |

**IR 600-899 come from the DSP** (📖, 2026-12; this file used to say that nothing writes them). The parser of frame tag 5 takes a page, a start and a
count, then that many words, and stores them at page × 100 + start: 12000XP App 07 `0x08025f0c`-`0x0802602c`, 6000XP `ccaa-xx12xx`
`0x080202aa`-`0x080203a6`. A page of 3 or more counts as page 0. ✅ **What they hold (2026-12):** not a
waveform, as this file guessed, but a debug array that the DSP sends over and over. IR 600-603 are the bits behind the last stop ([docs/73](../../../73-dsp-debug-table.md)).

**Proven by emulation on both images:** each table's RAM was seeded with a pattern and read back through
Modbus (`tests/arm_sim_modbus.py` `ModbusDsp`). Every range maps one register to one word, in order.

### The history writer (6000XP `0x080134a8` / `0x08013580`; 12000XP `0x0801a4ac` / `0x0801a584`)

The caller (`0x08013908`) passes the fault word (IR 60/61, `0x20006bcc`) to the first writer and the
warning word (IR 62/63, `0x20006bd0`) to the second. For each bit that is set now but wasn't set in the
copy from the last call:

1. the 19 older entries shift down by one (oldest dropped);
2. entry 0 gets the RTC's six bytes (`0x20007168`) and the bit number.

The writer runs only while bit 7 of `0x200071a8` is set. Emulated on the 6000XP: with the RTC at
HR 12-14 = `0x5566 / 0x3344 / 0x1122`, firing bit 5 then bit 9 gives entry 0 =
`5566 3344 1122 0009 0000 0000` and entry 1 the same with `0005`.

Two more readers of the tables, from static reading only:

- The LCD can page through the fault history: renderer branch `0x0800e85a`, selector `0x5e`, entries 1-20.
- The firmware keeps a checksum over the first 250 bytes of each table (`0x0801c410`, stored at +0xfa).
  It is part of the save record described under
  [Saving](#saving-to-non-volatile-memory-6000xp-static-reading--emulation).

### How events start, end and get logged (injected events)

**Method.** `tools/hist_inject.py 6000xp|12000xp` boots the factory image, waits until the history is
armed, then writes synthetic bits into the source words that the fault/warning builder combines each
task-loop pass (6000XP `0x08013674`, 12000XP `0x0801a678`). After each change it lets the builder run
3 passes and reads IR 60-63, HR 12-14 and both history tables over the emulated dongle UART.
**All checks pass on both images** (22 on the 6000XP, 21 on the 12000XP, which has no second fault
source). Everything below holds for both models unless a difference is named.

**The live words (IR 60-63) are not latched.** They are rebuilt from their sources every pass:

| | 6000XP | 12000XP |
|---|---|---|
| IR 60/61 from the DSP record | `0x20006e0c`+0x30, bits 0 and 17 masked out | `0x2000ce5c`+0xd0, bits 0 and 17 masked out |
| IR 60/61, second source | `0x20006a78`+0xb0 | none |
| IR 60/61, ARM-own | `0x20007108`+0, bits 0, 17, 25 | `0x2000d808`+0, bits 0, 17 |
| IR 60/61, computed bits | — | bit 16 from DSP +0xb8 bits 22-23 or +0xd0 bit 16; extra bits from DSP +0xb4 while the state byte is 6; bit 9 from `0x2000d6f0`+0x16 |
| IR 62/63 from the DSP record | +0x34, bits 9+ | +0xd4, bits 10+ |
| IR 62/63, second source | `0x20006a78`+0xb4, bits 10+ | none |
| IR 62/63, ARM-own | +4, bits 0-9 | +4, bits 0-9 |

Checked on both: DSP warning bit 8 (6000XP) / bit 9 (12000XP) is masked; ARM-own fault bit 25 (6000XP)
/ bit 17 (12000XP) reaches IR 60/61 and is logged. The rest of the table is static reading.

- A bit shows up on the first pass its source is set, and goes away on the first pass it is clear.
  Nothing holds a fault or warning after its cause ends. The ARM-own words are themselves recomputed
  each pass (for example warning bit 6, RSD active, is set at `0x08013e32`).

**The history is a fixed-depth, newest-first list, not a ring buffer.**

- There is no head index. Each new event moves entries 0-18 down to 1-19, the old entry 19 is
  dropped, and the new event goes into entry 0. So IR 400-405 (and IR 1000-1005) is always the most
  recent event, and the list is in time order.
- Depth is 20 per table. 22 events after a part-filled log left exactly 20, the last one first.
- An empty entry is all zeros. On a fresh unit, count the entries with a non-zero word.

**When an entry is written.**

- Only on a **rising edge**: a bit set now that was clear on the previous pass. A bit that stays set
  logs once. Clearing it logs nothing: entries record when an event **started**, never when it ended.
- Setting the same bit again after it cleared logs a new entry.
- Several bits rising in the same pass give one entry each, written lowest bit first. The highest bit
  therefore ends up in entry 0 (5+9+12 together → entries 12, 9, 5).
- **Fault bit 31** appears in IR 61 but is never logged: the writer's bit loop stops at 30. The warning
  writer has the same 0-30 loop.
- Nothing is logged until bit 7 of `0x200071a8` is set. In emulation that took 45 builder passes after
  boot (`sub_080102fc`, called every 25 task-loop passes, sets it on its second call). Events present
  at that moment are logged then, so warning bit 6 (RSD active, set at boot) is in the log from the start.
- The last-seen copies (`0x2000724c` / `0x20007250`) are zeroed when the task starts, so every bit
  that is already set when the history arms is logged once after each boot.

### Saving to non-volatile memory (6000XP static reading + emulation)

Each new entry also schedules a save:

- After logging, the fault writer sets bit 2 and the warning writer bit 3 of a pending-save byte
  (6000XP `0x20007499`; 12000XP `0x2000db4f`).
- **Emulated on both:** the next task-loop pass clears that bit (6000XP `0x0803356c`, 12000XP
  `0x0801d0ea`), so the save runs about one pass after the event.
- **6000XP, static reading:** the saver (`0x08033538`) walks bits 0-7 and calls the block writer
  `0x080332ba`, which calls `0x0801c394(block)`. Block 2 is the fault table, block 3 the warning table.
  It writes a 256-byte record: the table, the checksum at +0xfa and the marker `0xA5A5A5A5` at +0xfc.
  The record goes to the block's 8 KB area of a separate store, block 2 at `0x4000`-`0x5fff` and block 3
  at `0x6000`-`0x7fff` (table at `0x08028dcc`). A per-block write pointer (`0x20007084` / `0x20007088`)
  suggests successive records go to successive slots. The writer then appears to read the record back
  to check it; on failure the saver tries again on later passes and gives up after the 4th.
- So the history very probably survives a power cycle. The boot path that reads it back hasn't been
  traced, and the emulator doesn't model the store, so a restart has not been demonstrated.
- The 12000XP's saver was not read; only the set-and-clear of its pending bit was seen.

### Not established

- IR 0 stayed `0x00` throughout. The injected bits alone don't move the state machine, so this run
  says nothing about how IR 0 reacts to a real fault.
- Restoring at boot (see [Saving](#saving-to-non-volatile-memory-6000xp-static-reading--emulation)), and whether any command clears the history.
- After the 22-event loop the fault word read bit 0 set; source A bit 0 is masked, so it came from
  another source. Not traced.

### Trace evidence (12000XP and 6000XP)

- **Serve, both images:** each table was seeded with `tag<<12 | index` and read back.
  - IR 400-519 returned `0x2000`-`0x2077`; IR 1000-1119 returned `0x3000`-`0x3077`.
  - IR 600-899 returned `0x4000`-`0x412b`.
  - IR 154-169 returned words 0x22-0x31 of the struct.
  - IR 520 and IR 900+ are outside the tables.
- **Writer, both images:** emulated end to end with injected events
  ([How events start, end and get logged](#how-events-start-end-and-get-logged-injected-events)).

### The 18kPV's own history (LCD only)

The fault and alarm record pages show the last
20 events from a different table (`0x200086ec`; layout in
[IR 60-63](faults.md#18kpv)). Driving its writer with injected words shows how it
differs from the 6000XP and 12000XP:

| | 6000XP / 12000XP (IR 400-519, 1000-1119) | 18kPV (LCD record pages only) |
|---|---|---|
| on Modbus | yes | no |
| depth, order | 20, newest first, shifted | same |
| entry | 6 words: time as HR 12-14, bit number, 0, 0 | 10 bytes: bit number, active flag, year…second, a context word |
| when a bit rises | new entry | new entry |
| when a bit falls | nothing | clears the active flag of matching records 0-18 |
| bit 31 | never logged | logged |
| bits rising together | lowest first (highest ends newest) | same |
| event counter | none | u16 at +0xC8, counts every record, stops at 0xFFFF |
| save | pending bit per table, saved next pass | config-dirty bit 10 (`0x20009a1c`) |

**Quirk: the active flag stays with the slot, not the event.** The shift copies each record's code,
time and context but not byte +1. So when a new event arrives, the older records keep the active
flags their slots already had. With bit 5 on and then bit 9 rising, record 1 (bit 5) shows inactive
although bit 5 is still set. Only record 0's flag is reliable.

**Not established:** the writer skips everything while `0x20009aef` = 0 and `0x20009aee` = 1;
what sets those bytes wasn't traced.

## Test coverage

`tools/hist_inject.py 6000xp|12000xp` checks the writer's behaviour on each image (needs the private images; not
part of `make test`). To reproduce the serve mapping, seed the tables and read them through `ModbusDsp`; the steps are in
[docs/57](../../../57-6000xp-modbus-surface.md#modbus-surface-black-box-emulated-2026-12).

## History

- 2026-12, **corrected:** the 12000XP writer addresses first listed, `0x0801a538` / `0x0801a610`, are the entry-store sequences inside
  the two functions, not their entry points.
