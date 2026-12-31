# GridBOSS: status, relays and diagnostics

> **Dongle Modbus** (GridBOSS only). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): GridBOSS IR 122, 124, 500-519, 555-593, 595-599.

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 122/123 | FaultCode | Active faults | One bit per active fault; 0 is no fault. Bit 16 is code E016. On the inverters, bits follow their cause and don't latch. What a bit means depends on the model. generated/fault-codes.md lists them. Only bits 0 and 4-13 are used. Bits 4-13 are the E codes of manual v2.0.8. topics/gridboss-status.md says how each bit was traced. | firmware trace |
| IR 124/125 | WarningCode | Active warnings | One bit per active warning; 0 is no warning. Bit 8 is code W008. On the inverters, bits follow their cause and don't latch. What a bit means depends on the model. generated/fault-codes.md lists them. The bit is the W number of manual v2.0.8. topics/gridboss-status.md says how each bit was traced. | firmware trace |
| IR 126 | ACSource | Selected AC source | Which source the unit has selected. 1 is also the fallback, so it doesn't prove the grid is up. 1 = grid; 2 = generator. 1 = grid, 2 = generator. 2 only when the grid is unusable and the generator is good; otherwise 1, also with no source at all. | firmware trace |
| IR 127 | FactoryTestResult | Factory-test progress | Bits set during the factory test (HR 18 not 0): 0 CAN frames received, 1 grid relay closed, 2 generator relay closed. | firmware trace |
| IR 128 | Fpll | Phase-lock frequency | Frequency the unit's own sampling is locked to. Never 0, so it doesn't show that a source is present. | firmware trace |
| IR 129 | Fgrid | Grid frequency | Measured frequency at the grid port; 0 when there is no grid. | firmware trace |
| IR 130 | GenFreq | Generator frequency | Frequency at the generator port. 0 when there is no generator, or under 38.00 Hz. | firmware trace |
| IR 500 | Port1RelayCloseCount | Smart port 1 relay closings | Times the relay of smart port 1 has been told to close since the last restart. Commanded closings since the last restart. | firmware trace |
| IR 501 | Port2RelayCloseCount | Smart port 2 relay closings | Times the relay of smart port 2 has been told to close since the last restart. Commanded closings since the last restart. | firmware trace |
| IR 502 | Port3RelayCloseCount | Smart port 3 relay closings | Times the relay of smart port 3 has been told to close since the last restart. Commanded closings since the last restart. | firmware trace |
| IR 503 | Port4RelayCloseCount | Smart port 4 relay closings | Times the relay of smart port 4 has been told to close since the last restart. Commanded closings since the last restart. | firmware trace |
| IR 504 | GridRelayCloseCount | Grid relay closings | Times the grid relay has been told to close. Commanded closings since the last restart. | firmware trace |
| IR 505 | GenRelayCloseCount | Generator relay closings | Times the generator relay has been told to close. Commanded closings since the last restart. | firmware trace |
| IR 506 | Port1TripCount | Smart port 1 trips | Over-current trips of smart port 1. From IAAB-14 on, load shedding counts here too. Over-current trips above 137.5 A. From App 0x14, load shedding adds to it too. | firmware trace |
| IR 507 | Port2TripCount | Smart port 2 trips | Over-current trips of smart port 2. From IAAB-14 on, load shedding counts here too. Over-current trips above 80 A. From App 0x14, load shedding adds to it too. | firmware trace |
| IR 508 | Port3TripCount | Smart port 3 trips | Over-current trips of smart port 3. From IAAB-14 on, load shedding counts here too. Over-current trips above 66 A. From App 0x14, load shedding adds to it too. | firmware trace |
| IR 509 | Port4TripCount | Smart port 4 trips | Over-current trips of smart port 4. From IAAB-14 on, load shedding counts here too. Over-current trips above 66 A. From App 0x14, load shedding adds to it too. | firmware trace |
| IR 510 | GridOCPCount | Grid port over-current trips | Grid port over-current trips. Over-current trips above 220 A. The count stays when the fault clears. | firmware trace |
| IR 511 | GenOCPCount | Generator over-current trips | Generator over-current trips. Over-current trips above 137.5 A. The count stays when the fault clears. | firmware trace |
| IR 512 | NBLoadOCPCount | Non-backup load over-current trips | Non-backup load over-current trips. Over-current trips above 220 A. The count stays when the fault clears. | firmware trace |
| IR 513 | BackupOCPCount | Backup load over-current trips | Backup load over-current trips. Over-current trips above 220 A. The count stays when the fault clears. | firmware trace |
| IR 514 | Port1OpenReason | Smart port 1 last opening | Why the relay of smart port 1 last opened: branch in the low byte, reason in the high byte. | firmware trace |
| IR 515 | Port2OpenReason | Smart port 2 last opening | Why the relay of smart port 2 last opened: branch in the low byte, reason in the high byte. | firmware trace |
| IR 516 | Port3OpenReason | Smart port 3 last opening | Why the relay of smart port 3 last opened: branch in the low byte, reason in the high byte. | firmware trace |
| IR 517 | Port4OpenReason | Smart port 4 last opening | Why the relay of smart port 4 last opened: branch in the low byte, reason in the high byte. | firmware trace |
| IR 518 | GridOpenReason | Grid relay last opening | Why the grid relay last opened, packed the same way. The relay of the source not in use is rewritten all the time, so 0x0204 doesn't mean it just opened. | firmware trace |
| IR 519 | GenOpenReason | Generator relay last opening | Why the generator relay last opened, packed the same way. The relay of the source not in use is rewritten all the time, so 0x0204 doesn't mean it just opened. | firmware trace |
| IR 560 | VlegA_imbalance | Leg voltage at the largest imbalance, first leg | First leg voltage kept from the moment the two legs differed most. An instantaneous value, not RMS: a normal 120 V leg reads about 170 V. | firmware trace |
| IR 561 | VlegB_imbalance | Leg voltage at the largest imbalance, second leg | Second leg voltage from the same moment. An instantaneous value, not RMS: a normal 120 V leg reads about 170 V. | firmware trace |
| IR 562 | VlegA_max | Highest leg voltage, first leg | Highest value seen on the first leg. An instantaneous value, not RMS: a normal 120 V leg reads about 170 V. | firmware trace |
| IR 563 | VlegB_max | Highest leg voltage, second leg | Highest value seen on the second leg. An instantaneous value, not RMS: a normal 120 V leg reads about 170 V. | firmware trace |
| IR 567 | PLLState | Phase-lock state | State of the phase lock to the grid. | firmware trace |
| IR 568 | GridLost | No grid | 1 when there is no voltage at the grid port, 0 when there is. | firmware trace |
| IR 569 | GenLost | No generator | 1 when there is no voltage at the generator port, 0 when there is. | firmware trace |
| IR 570 | GridFreqKnown | Grid frequency recognised | 1 once the grid was recognised as 50 or 60 Hz. | firmware trace |
| IR 571 | GenFreqKnown | Generator frequency recognised | 1 once the generator was recognised as 50 or 60 Hz. | firmware trace |
| IR 572 | ACSource_copy | Selected AC source (copy) | The same byte as IR 126. 1 = grid; 2 = generator. | firmware trace |
| IR 573 | VgridAvg | Average grid voltage | Grid voltage averaged over about 200 seconds, for the HR 41 limit. Climbs from 0 after a restart, so it is too low for the first 200 seconds. | firmware trace |
| IR 574 | GridIs60Hz | Grid is 60 Hz | Which of the two frequencies the grid was recognised as. 0 = 50 Hz; 1 = 60 Hz. | firmware trace |
| IR 575 | GenIs60Hz | Generator is 60 Hz | Which of the two frequencies the generator was recognised as. 0 = 50 Hz; 1 = 60 Hz. | firmware trace |
| IR 576 | GridFrequency_copy | Nominal frequency setting | The same bit as HR 318. 0 = 50 Hz; 1 = 60 Hz. | firmware trace |
| IR 577 | InverterStatusWord | Status word from the inverters | Bits the master inverter sends over CAN about all its units; several steer the relays. 2 when nothing is received. The per-register file has a table of them. | firmware trace |
| IR 578 b0-1 | ACSource_bits | Selected AC source (bits) | The same choice as IR 126. 1 = grid; 2 = generator. | firmware trace |
| IR 578 b2-9, 12-15 | SystemBits | Other system state bits | The per-register file has a table of them. | firmware trace |
| IR 578 b10 | GridRelayOn | Grid relay closed | 1 while the firmware holds the grid relay closed. Not a contact reading. | firmware trace |
| IR 578 b11 | GenRelayOn | Generator relay closed | 1 while the firmware holds the generator relay closed. Not a contact reading. | firmware trace |
| IR 579 b0-3 | PortRelayOn | Smart port relays closed | One bit per port, 1-4: 1 while the firmware holds that port's relay closed. Not a contact reading. | firmware trace |
| IR 579 b4-15 | SourceBits | Source state bits | The per-register file has a list of them. | firmware trace |
| IR 580 | BatterySOC | Battery state of charge | Battery SOC received from the inverter. | firmware trace |
| IR 581 | BatteryVoltage | Battery voltage | Battery voltage received from the inverter. | firmware trace |
| IR 582 | PVPower | Total PV power | PV power received from the inverter. Low 16 bits only, so it wraps at 65 536 W. | firmware trace |
| IR 583 | ACCoupleRequest | AC-couple ports asked to be on | AC-couple port 1-4 is asked to close: bits 0-3 apply without grid, bits 4-7 with the grid relay closed. | firmware trace |
| IR 584 | PortRelayOn_copy | Copy of IR 579 | Same word as IR 579. | firmware trace |
| IR 585 | CommWaitBits | Inverter data still missing | A bit is 1 until the matching data arrives from the inverter. Bits 8-15 hold update and generator states. | firmware trace |
| IR 586 | InverterModel_L | Inverter's model code, low word | The inverter's own HR 0, received over CAN. Bits 8-9 are its battery type: 0 none, 1 lead-acid, 2 lithium. | firmware trace |
| IR 587 | BatteryPermission | Battery charge and discharge permission | OR of one byte from each of up to three inverters. Bit 0: the battery may charge. Bit 1: it may discharge. | firmware trace |
| IR 588 | GenWarmUpDone | Generator warm-up done | 1 once the generator has given good output for the time in HR 226. | firmware trace |
| IR 589 | SettingsVersion | Settings layout version | 7 on IAAB-16, 6 on IAAB-14, 5 on IAAB-13. | firmware trace |
| IR 590 | SamplesPerCycle | Samples per cycle in use | 320 at 60 Hz, 384 at 50 Hz. | firmware trace |
| IR 591 | SamplesPerCycle_grid | Samples per cycle, grid | The same number for the grid. | firmware trace |
| IR 592 | SamplesPerCycle_gen | Samples per cycle, generator | The same number for the generator. | firmware trace |
| IR 593 | SamplingTimer | Sampling timer | Timer value behind IR 128; 6250 at start. | firmware trace |
| IR 595 | ClockChipState | Clock chip state | State bits of the clock-chip driver; bit 7 is an error. | firmware trace |
| IR 596 | Constant596 | Constant 1 | Always 1. The name is ours. | firmware trace |
| IR 597 | UpdateReady | Update handshake done | Set to 1 during a firmware update. | firmware trace |
| IR 598 | UpdateState | Update state | 1 or 2 while a firmware update is running. | firmware trace |
| IR 599 | BusbarOverLimit | Busbar over its limit | Nonzero while the busbar check (HR 2101 bit 0) is tripped: bit 2 from the first limit on, bit 1 too from the second. IAAB-13 fills it in at a number that can't be read. 4 = first limit, 6 = second limit. | firmware trace |
| IR 0 | — | unnamed | Always 0. | firmware trace |
| IR 120-121 | — | unnamed | Always 0. | firmware trace |
| IR 555-559 | — | unnamed | Always 0. | firmware trace |
| IR 564-566 | — | unnamed | Always 0. | firmware trace |

<!-- End of the generated part. -->

## Behavior

### IR 0 and IR 120-130 — faults, warnings, source and frequencies

⚠️ **On an inverter these numbers are something else:** the operating mode ([operating-state](operating-state.md)), half-bus voltage
([inverter-power](inverter-power.md)), generator telemetry ([generator](generator.md)) and backup-output detail
([off-grid-output](off-grid-output.md)). An inverter's fault and warning codes are at [IR 60-63](faults.md); here they are at IR 122-125.

- ⚠️ **IR 0 says nothing about the device.** It is always 0, which on an inverter means standby.
- **Read faults and warnings as 32-bit words**, `value = IR[n] + 65536 * IR[n+1]`. Several bits can be set at once. IR 123 has always been 0, because no fault uses
  the high half; IR 125 does carry three warnings.
- **Faults, IR 122:**

  | bit | value | manual v2.0.8 | meaning | confidence | rating |
  |---|---|---|---|---|---|
  | 0 | 0x0001 | — | the model setting in HR 0/1 isn't valid | inferred | medium |
  | 4 | 0x0010 | E004 | inverter firmware doesn't match the GridBOSS | read, on both ends | high |
  | 5 | 0x0020 | E005 | busbar current over 80 % of the [HR 321](gridboss-smart-ports.md) rating | traced | high |
  | 6 | 0x0040 | E006 | grid port over-current | proven | high |
  | 7 | 0x0080 | E007 | non-backup load over-current | proven | high |
  | 8 | 0x0100 | E008 | generator over-current | proven | high |
  | 9 | 0x0200 | E009 | backup load over-current | proven | high |
  | 10-13 | 0x0400-0x2000 | E010-E013 | smart port 1-4 over-current | proven | high |
- **Warnings, IR 124 (bits 0-15) and IR 125 (bits 16-18):**

  | bit | manual v2.0.8 | meaning | confidence | rating |
  |---|---|---|---|---|
  | 0 | W000 | no parallel CAN traffic from the inverter | proven | high |
  | 3 | W003 | from IAAB-14: a smart load is held off by the [total power limit](gridboss-smart-ports.md). Older versions never set it | proven on IAAB-16, read on the others | high |
  | 6 | W006 | rapid shutdown (RSD) is active on an inverter. On IAAB-16 it is held for steps of 120 s and then clears | read, on both ends | high |
  | 15 | W015 | generator voltage or frequency out of range | proven | high |
  | 16 (IR 125 bit 0) | W016 | no AC on the grid port | proven | high |
  | 17 (IR 125 bit 1) | W017 | grid voltage out of range | proven | high |
  | 18 (IR 125 bit 2) | W018 | grid frequency out of range | proven | high |
- **Ratings:** high needs the manual's own meaning for the code and a firmware trace that agrees. Bit 0 of the faults isn't in the manual, so it is medium.
- **The bit number is the manual's code number**, for faults and warnings, in v2.0.8. ⚠️ **Older manuals number the faults two lower:** v1.1.6 calls bit 5 `E003`, and it calls the RSD warning `W001`. Say which numbering you show.
- **To tell whether the grid is there, use IR 129 or IR 1,** not IR 126 or IR 128. IR 126 falls back to 1 when neither source is usable, and IR 128 keeps
  running without any source.
- ⚠️ **W016 needs the grid to go away.** The bit is set when the grid is lost. A unit that starts with no grid doesn't set it.
- ⚠️ **W015 only shows after a switch from generator to grid** (from App 0x13; 0x11 differs). A generator that is out of range from the start is refused without a
  warning. Its limits also differ from the manual's ([docs/31 Q41](../../../31-factory-quirks.md#q41--gridboss-generator-limits-differ-from-the-manual)).
- **HR 2102 can hide warnings.** Bit 0 hides W000 from IR 124. From IAAB-14 on, bit 1 hides W016, W017 and W018; IAAB-13 ignores it.

### IR 500-599 — relay states, trip counters, battery and PV data

⚠️ **From IR 555 up, the numbers depend on the firmware version.** This file uses IAAB-16's, and IAAB-14 is the same. On IAAB-13 the same value is **one register higher**: the smart-port
relays are IR 579 on IAAB-16 and IR 580 on IAAB-13. IR 500-519 are the same on both. IAAB-11 has none of this at IR 500: its version of the data is at IR 132-166.
See [which layout a unit has](#which-layout-a-unit-has) before reading any of it.

On an inverter these numbers are something else, or aren't served ([diagnostics](diagnostics.md)).

#### Which layout a unit has

HR 9's high byte is the version. We have these four images:

| HR 9 high | version | this file's IR 555-599 are at | IR 500-519 |
|---|---|---|---|
| `0x16` | IAAB-16 | the same numbers | as listed |
| `0x14` | IAAB-14 | the same numbers | as listed |
| `0x13` | IAAB-13 | one higher, IR 556-599. The last one (IR 599 here) can't be read | as listed |
| `0x11` | IAAB-11 | IR 132-166 ([map](#iaab-11)) | not served |

- ⚠️ **IAAB-11 answers reads from IR 500 up without filling them in.** There is no exception: the reply carries whatever was in the buffer
  ([Q44](../../../31-factory-quirks.md#q44--gridboss-iaab-11-answers-reads-from-ir-500-up-with-leftover-data)). Check HR 9 before trusting anything here.
- **Don't guess for another version.** Every version we have is in the table. The shift is only on `0x13`, not on everything below `0x16`.
- **A check that doesn't need the version** (inferred from both images, not tried on a unit): read IR 590 and IR 593 on a unit that serves the block.

  | layout | IR 590 | IR 593 |
  |---|---|---|
  | IAAB-14, IAAB-16 | 320 or 384 (samples per cycle) | sampling timer, 6250 at start |
  | IAAB-13 | 5 (settings version) | 320 or 384 (samples per cycle) |

#### What the values mean

- **The useful ones:**

  | what | IAAB-16 | IAAB-13 |
  |---|---|---|
  | smart port 1-4 relay commanded closed | IR 579 bits 0-3 | IR 580 bits 0-3 |
  | grid / generator relay commanded closed | IR 578 bits 10 / 11 | IR 579 bits 10 / 11 |
  | battery SOC, voltage, PV power | IR 580, 581, 582 | IR 581, 582, 583 |
  | no grid / no generator | IR 568 / 569 | IR 569 / 570 |
- ⚠️ **The relay bits are what the firmware commands, not feedback.** They read back the output pins that drive the relays, so a relay that is stuck or fails to close doesn't show. HR 229 says what is enabled, IR 579 says what is being held closed. To check that a port really carries power, use its current (IR 10-25).
- **Battery and PV values come from the inverter** over CAN, so they are 0 until it sends them and go stale when the link drops. Warning W000 (IR 124 bit 0) shows a lost link.
- **The counters start at 0 at every restart.** We found no code that saves them.
- **IR 578, other bits:**

  | bit | meaning | confidence |
  |---|---|---|
  | 2-3 | frequency of the selected source: 1 for 50 Hz, 2 for 60 Hz | read |
  | 4 | locked to the selected source | inferred |
  | 5, 9 | not decoded | — |
  | 6 | no usable source, the generator is still warming up, or (from 0x14) the HR 24 wait after an outage | inferred |
  | 7 | firmware update running | inferred |
  | 8 | busbar over its limit, first stage or later | read |
  | 12 | status received from the inverter | read |
  | 13, 14 | an AC-couple port is asked on: 13 for bits 4-7 of IR 583, 14 for bits 0-3 | read |
  | 15 | generator start output on | inferred |
- **IR 579, other bits:** 4 any AC-couple port closed; 5 no grid; 6 no generator; 7 grid signal missing; 8 generator signal missing; 9 grid voltage out of range (W017);
  10 grid frequency out of range (W018); 11 source change in progress (inferred); 12 generator out of range; 13-15 not used.
- **IR 577, the inverters' status word.** The master 18kPV builds it from its own state and that of the other units. "Read" means read from the inverter's DSP code:

  | bit | meaning on the inverter side | what the GridBOSS does with it | confidence |
  |---|---|---|---|
  | 0 | a unit's grid check fails | opens the grid relay (reason 3) | read |
  | 1 | the master isn't in step with the grid relay's source yet; also the value used with no link | holds back a relay step | inferred |
  | 2 | every unit needed for the phase layout runs off-grid | opens the grid relay (reason 4); lets AC-couple ports close | read |
  | 3 | a unit is tied to a source, not off-grid | clears a wait state | read |
  | 4 | a measured level in a unit is close to its limit (which one isn't traced) | AC-couple ports stay open (reason 9) | read; the quantity is open |
  | 5 | a unit shares its battery data with the others | — | read |
  | 6 | the units' phase or type settings don't fit together | — | read |
  | 7, 9 | not decoded | — | — |
  | 8 | every unit has seen this GridBOSS and is set up for it | — | read |
  | 11 | the check behind bit 6 has run | — | read |
  | 12-14 | battery permission bits, for units that share one battery | — | read |
  | 15 | a unit's flag that rapid shutdown clears; what sets it isn't traced | used with bit 2 when both sources are missing | — |
- **Opening reasons (IR 514-519).** Low byte: which part of the logic. High byte:

  | code | grid and generator relays | smart ports |
  |---|---|---|
  | 1 | an internal state, not decoded | — |
  | 2 | the other source is selected | — |
  | 3 | an inverter reports the grid as not acceptable (IR 577 bit 0) | — |
  | 4 | all inverters have gone off-grid (IR 577 bit 2) | — |
  | 5 | rapid shutdown | port not in use |
  | 7, 8 (grid) / 6 (generator) | over-current | — |
  | 9 | — | AC couple refused by the inverter |
  | 10 | — | port fault, or update running |
  | 11, 12 | factory-test branch | the same |
  | 13 | — | smart load no longer wanted |
  | 14, 15 | — | AC couple no longer wanted (14 on grid, 15 off grid) |
  | 16 | — | AC couple conditions not met |

  These are read from the code around each call and not run, so treat them as inferred.

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| IR 122/123 | FaultCode | bits | 1 | 0 | no | high | read-only |
| IR 124/125 | WarningCode | bits | 1 | 0 | no | high | read-only |
| IR 126 | ACSource | code | 1 | 0 | no | medium | read-only |
| IR 127 | FactoryTestResult | bits | 1 | 0 | no | low | read-only |
| IR 128 | Fpll | Hz | 0.01 | 2 | no | high | read-only |
| IR 129 | Fgrid | Hz | 0.01 | 2 | no | high | read-only |
| IR 130 | GenFreq | Hz | 0.01 | 2 | no | high | read-only |
| IR 500 | Port1RelayCloseCount | count | 1 | 0 | no | low | read-only |
| IR 501 | Port2RelayCloseCount | count | 1 | 0 | no | low | read-only |
| IR 502 | Port3RelayCloseCount | count | 1 | 0 | no | low | read-only |
| IR 503 | Port4RelayCloseCount | count | 1 | 0 | no | low | read-only |
| IR 504 | GridRelayCloseCount | count | 1 | 0 | no | low | read-only |
| IR 505 | GenRelayCloseCount | count | 1 | 0 | no | low | read-only |
| IR 506 | Port1TripCount | count | 1 | 0 | no | low | read-only |
| IR 507 | Port2TripCount | count | 1 | 0 | no | low | read-only |
| IR 508 | Port3TripCount | count | 1 | 0 | no | low | read-only |
| IR 509 | Port4TripCount | count | 1 | 0 | no | low | read-only |
| IR 510 | GridOCPCount | count | 1 | 0 | no | low | read-only |
| IR 511 | GenOCPCount | count | 1 | 0 | no | low | read-only |
| IR 512 | NBLoadOCPCount | count | 1 | 0 | no | low | read-only |
| IR 513 | BackupOCPCount | count | 1 | 0 | no | low | read-only |
| IR 514 | Port1OpenReason | code | 1 | 0 | no | low | read-only |
| IR 515 | Port2OpenReason | code | 1 | 0 | no | low | read-only |
| IR 516 | Port3OpenReason | code | 1 | 0 | no | low | read-only |
| IR 517 | Port4OpenReason | code | 1 | 0 | no | low | read-only |
| IR 518 | GridOpenReason | code | 1 | 0 | no | low | read-only |
| IR 519 | GenOpenReason | code | 1 | 0 | no | low | read-only |
| IR 560 | VlegA_imbalance | V | 0.1 | 1 | no | low | read-only |
| IR 561 | VlegB_imbalance | V | 0.1 | 1 | no | low | read-only |
| IR 562 | VlegA_max | V | 0.1 | 1 | no | low | read-only |
| IR 563 | VlegB_max | V | 0.1 | 1 | no | low | read-only |
| IR 567 | PLLState | code | 1 | 0 | no | low | read-only |
| IR 568 | GridLost | bool | 1 | 0 | no | medium | read-only |
| IR 569 | GenLost | bool | 1 | 0 | no | medium | read-only |
| IR 570 | GridFreqKnown | bool | 1 | 0 | no | low | read-only |
| IR 571 | GenFreqKnown | bool | 1 | 0 | no | low | read-only |
| IR 572 | ACSource_copy | code | 1 | 0 | no | medium | read-only |
| IR 573 | VgridAvg | V | 0.1 | 1 | no | low | read-only |
| IR 574 | GridIs60Hz | bool | 1 | 0 | no | low | read-only |
| IR 575 | GenIs60Hz | bool | 1 | 0 | no | low | read-only |
| IR 576 | GridFrequency_copy | enum | 1 | 0 | no | low | read-only |
| IR 577 | InverterStatusWord | bits | 1 | 0 | no | low | read-only |
| IR 578 b0-1 | ACSource_bits | code | 1 | 0 | no | medium | read-only |
| IR 578 b2-9, 12-15 | SystemBits | bits | 1 | 0 | no | low | read-only |
| IR 578 b10 | GridRelayOn | bool | 1 | 0 | no | medium | read-only |
| IR 578 b11 | GenRelayOn | bool | 1 | 0 | no | medium | read-only |
| IR 579 b0-3 | PortRelayOn | bits | 1 | 0 | no | medium | read-only |
| IR 579 b4-15 | SourceBits | bits | 1 | 0 | no | low | read-only |
| IR 580 | BatterySOC | % | 1 | 0 | no | high | read-only |
| IR 581 | BatteryVoltage | V | 0.1 (signed) | 1 | no | high | read-only |
| IR 582 | PVPower | W | 1 | 0 | no | high | read-only |
| IR 583 | ACCoupleRequest | bits | 1 | 0 | no | low | read-only |
| IR 584 | PortRelayOn_copy | bits | 1 | 0 | no | medium | read-only |
| IR 585 | CommWaitBits | bits | 1 | 0 | no | low | read-only |
| IR 586 | InverterModel_L | hex | 1 | 0 | no | low | read-only |
| IR 587 | BatteryPermission | bits | 1 | 0 | no | low | read-only |
| IR 588 | GenWarmUpDone | bool | 1 | 0 | no | low | read-only |
| IR 589 | SettingsVersion | — | 1 | 0 | no | low | read-only |
| IR 590 | SamplesPerCycle | count | 1 | 0 | no | low | read-only |
| IR 591 | SamplesPerCycle_grid | count | 1 | 0 | no | low | read-only |
| IR 592 | SamplesPerCycle_gen | count | 1 | 0 | no | low | read-only |
| IR 593 | SamplingTimer | count | 1 | 0 | no | low | read-only |
| IR 595 | ClockChipState | bits | 1 | 0 | no | low | read-only |
| IR 596 | Constant596 | — | — | — | no | n/a (unused) | read-only |
| IR 597 | UpdateReady | bool | 1 | 0 | no | low | read-only |
| IR 598 | UpdateState | code | 1 | 0 | no | low | read-only |
| IR 599 | BusbarOverLimit | bits | 1 | 0 | no | low | read-only |
| IR 0 | — | — | — | — | no | n/a (unused) | — |
| IR 120-121 | — | — | — | — | no | n/a (unused) | — |
| IR 555-559 | — | — | — | — | no | n/a (unused) | — |
| IR 564-566 | — | — | — | — | no | n/a (unused) | — |

<!-- End of the generated part. -->

### IR 0 and IR 120-130 — faults, warnings, source and frequencies

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

#### Why these ratings

| field | basis |
|---|---|
| IR 0, 120, 121 | the serializer reads a RAM byte for each, and a scan of both images finds nothing that writes it. A write through a computed address could escape the scan |
| FaultCode, WarningCode | **high** (Monitor Center GridBOSS data page `Fault Code`, `Warning Code`; the detection code was run on both images, and its conditions match the manual's codes, v2.0.8 §12.2-12.3; v1.1.6 PDF p.62-63) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). This is the word's rating, not the bits'. Ratings per bit are in the tables above |
| ACSource | **medium:** proven by running the selector; no document names the register |
| FactoryTestResult | **low:** read from the code only |
| Fgrid, GenFreq | **high:** scale proven in emulation, and the Monitor Center page in manual v2.0.8 p.60 shows the grid's and the generator's frequency ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)) |
| Fpll | **high** (Monitor Center GridBOSS data page `phaseLockFreq`; scale proven in emulation). **Hz:** manual v2.0.8 p.60 gives the page's other two frequencies in Hz, and all three have one scale ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)) |

### IR 500-599 — relay states, trip counters, battery and PV data

#### Why these ratings (IR 500-599)

| field | basis |
|---|---|
| relay states | **medium:** each output pin was set in emulation, on both images, and raised exactly its own bit. The pin that belongs to each port is known from the relay command and the port's own mode, energy and trip code |
| BatterySOC, BatteryVoltage, PVPower | **high:** the smart-port controllers compare them with settings whose units the manual gives (%, V, W); the manual (v2.0.8 p.60; v1.1.6 PDF p.52) says the Monitor Center shows all three, taken from the inverter ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)) |
| GridLost, GenLost | **medium:** they decided the source in the selector runs ([gridboss-status](#source-selection)) and match the manual's W016 |
| ACSource copies | **medium:** as IR 126 |
| the rest | **low:** read from the code; no document describes them |
| `n/a (unused)` | a constant, or RAM that a scan of the image finds no writer for |

## Evidence

### IR 0 and IR 120-130 — faults, warnings, source and frequencies

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 0, IR 120-127 | community map (`pylxpweb` 0.9.40) | — | not listed |
| IR 128 | community map | `phaseLockFreq` | phase-lock loop frequency, 0.01 Hz |
| IR 128-130 | EG4's GridBOSS data page | `phaseLockFreq`, `gridFreq`, `genFreq` | the same three names, no register numbers |
| IR 122-125 | EG4's GridBOSS data page | `Fault Code`, `Warning Code` | the two codes. No list of bits |
| IR 120-121 | EG4's GridBOSS data page | `internalFault` | 🟡 our guess, by position before the fault code and by elimination. The page has no register numbers, and our images keep both at 0 |
| IR 129 | community map | `gridFreq` | grid frequency, 0.01 Hz |
| IR 130 | community map | `genFreq` | generator frequency, 0.01 Hz |
| IR 122-125 | GridBOSS manual v2.0.8 | `E004`-`E013`; `W000`, `W003`, `W006`, `W015`-`W018` | the codes and their causes, not a register |
|  | GridBOSS manual v1.1.6 | `E002`-`E011`, `W000`-`W018` | the same faults numbered two lower; RSD as `W001`; no load-shedding warning |

#### Monitor Center

- **Manual v2.0.8 §10 (p.60)** shows `Hz` for the grid and the generator. IR 129 and 130 went from medium to high.
- **The [data page](../../../65-monitor-center-working-mode.md#the-gridbosss-stored-data-page)** has the two codes and the phase-lock frequency. IR 122, 124 and 128 went from medium to high.

#### Where each value comes from

| register | IAAB-16 | IAAB-13 | set by (IAAB-16) |
|---|---|---|---|
| IR 0 | `0x2000B785` | `0x20008151` | no writer; the write handler reads it as a state below 2 |
| IR 120 | `0x2000B7C0` | `0x2000818E` | no writer |
| IR 121 | `0x2000B7B7` | `0x20008184` | no writer |
| IR 122/123 | `0x2000B160` | `0x20007B40` | OR of `0x2000B158` and `0x2000B150`, in `0x080279C0` |
| IR 124/125 | `0x2000B15C` | `0x20007B3C` | OR of `0x2000B154` and `0x2000B14C`, in `0x080279C0` |
| IR 126 | `0x2000B7AC` | `0x20008179` | `0x08027618` |
| IR 127 | `0x2000B2F0` | `0x20007CC4` | `0x080279C0`, `0x08030794` |
| IR 128 | `0x2000B702` | `0x200080CA` | `0x0803622E` |
| IR 129 | `0x2000B6FE` | `0x200080C6` | `0x08036284`; zeroed in `0x08036A60` |
| IR 130 | `0x2000B700` | `0x200080C8` | `0x08036386`; zeroed there and in `0x08036A60` |

#### Fault bits

- **Bits 6-13** (`0x080387A8`). In emulation, 500 A on one leg of one port sets exactly the bit in the table, on both images, for all 16 legs. It took
  18 750 passes at 60 Hz; the manual says one minute. The routine runs once per grid cycle, so that is about 5 minutes ([Q46](../../../31-factory-quirks.md#q46--gridboss-over-current-trips-after-about-five-minutes-not-one)). The limits are in
  [gridboss-voltages-powers](gridboss-voltages-powers.md).
- **IAAB-13 also needs more than 10 V on both legs of the port.** IAAB-14 dropped that test.
- **IAAB-11 trips much sooner,** after 3 passes or on a short peak, and the fault stays until a restart. The current limits are the same.
- **Bit 5** (`0x080396C4`): only with the busbar protection on (HR 2101 bit 0; before IAAB-14 always). It compares 5 x current with 40 x HR 321, in 0.1 A, which is 80 %.
- **Bit 4** (`0x0803099E`): set when any of three words received from the inverter lacks bit 8. E002 fits because the bits around it run in the manual's order, and
  because the "Hybrid" LED blinks for it. (E002 is v1.1.6's number; v2.0.8 has it as E004, the bit number.) The 18kPV's DSP (`fAAB-xx25_Para375`) sets that bit once at start-up and never clears it (`0x9F637`),
  so it only says "this firmware knows the GridBOSS". The 2024 images
  `xx1C` don't have that instruction, so an inverter on them should raise E004.
- **Bit 0** (`0x0801BA64`): set at start-up when either of two checks on the HR 0/1 words fails.

#### Warning bits

| bit | code | condition | emulated |
|---|---|---|---|
| 0 | `0x08030896` | 801 passes without a CAN frame of the expected type | both images |
| 3 | `0x08039130` | from IAAB-14: smart loads together over HR 2104, so a port was switched off. IAAB-13 has no such limit, and a scan finds nothing there that sets the bit | IAAB-16 |
| 6 | `0x080303E8` | bit 10 of the status word in a type 2 frame from the inverter | both images. The 18kPV's DSP sets it when any unit has its own warning bit 6 (`0x97FFE`), which is W006 `RSD Active` on the inverters ([faults](faults.md)). The same DSP word's bit 14 is W014, more than one master, so the numbering holds |
| 15 | `0x08036054` | 251 passes out of range, and the source just moved from generator to grid | both images |
| 16 | `0x0802D92C` | the grid voltage collapses while the grid was present | both images |
| 17 | `0x08035268` | outside the level 1-3 limits of HR 29-40 for the set time | both images: levels 1-3 set to 211.2/264.0, 180.0/270.0 and 120.0/288.0 V, 60 passes. 290 V and 100 V trip, 240 V doesn't |
| 18 | `0x08035A68` | outside the limits of HR 42-53 for the set time | both images: 63.00 and 56.00 Hz trip, 60.00 Hz doesn't |

#### Source selection

`0x08027618`, run over the 32 combinations of five inputs with the same result on both images:

- grid present and in range: **1**;
- otherwise, generator present, in range and allowed: **2**;
- otherwise: **1**.

In the factory test (HR 18 not 0) the choice follows HR 170 instead: bit 0 selects 1, bit 1 alone selects 2, each only if that source is present.

#### Frequencies

- **IR 129 and 130:** `100 000 000 / period`, on the median of the last three periods in microseconds. 16 667 gives 5999, 20 000 gives 5000. For the
  generator 26 315 gives 3800 and 26 400 (37.87 Hz) gives 0.
- **IR 128:** worked out from the sampling timer, `10 000 000 / (timer * samples / 1200)`. A timer of 6250 gives 6002 with 320 samples a cycle and
  5000 with 384. A timer of 0 gives 4000. Expect it to sit a count or two off IR 129.

#### Conflicts

- **Generator limits:** the manual's W015 range is wider in voltage and narrower in frequency than the firmware's
  ([Q41](../../../31-factory-quirks.md#q41--gridboss-generator-limits-differ-from-the-manual)).

### IR 500-599 — relay states, trip counters, battery and PV data

#### Where each value comes from (IAAB-16)

| register | source | set by |
|---|---|---|
| IR 500-503, 504, 505 | `0x2000B16C`-`B172`, `0x2000B71C`, `0x2000B71E` | `0x080279C0`, with each close command |
| IR 506-509 | `0x2000B174`-`B17A` | `0x080387A8`, and `0x08039130` when it sheds a port |
| IR 510-513 | `0x2000B720`-`B726` | `0x080387A8` |
| IR 514-519 | `0x2000B5B0`-`B5B7`, `0x2000B7C1`-`B7C4` | `0x080275A8(relay, branch, reason)` |
| IR 560-563 | `0x2000B0D2`-`B0D8` | `0x0802E588` |
| IR 568, 569 | `0x200000BE`, `0x200000BF` | grid and generator detection |
| IR 577 | `0x2000B17C` | CAN, `0x080303E8`; reset to 2 in `0x08030896` |
| IR 578 | `0x2000B530` = `B528` OR `B52C` | `0x080279C0`, `0x08038FB8` |
| IR 579, 584 | `0x2000B540` = `B538` OR `B53C` | the same two |
| IR 580, 581 | `0x2000B788`, `0x2000B684` | CAN, `0x080301BC` |
| IR 582 | `0x2000B518`, received value × 10 | CAN, `0x080303E8` |
| IR 583 | `0x2000B524` | `0x08034A74` |
| IR 585 | `0x2000B598` | `0x0801CA60` and the CAN code |
| IR 588 | `0x2000B79D` | `0x08039960` |
| IR 597, 598 | `0x2000B7A1`, `0x2000B7A0` | `0x0802FF08`, `0x0800DC5C` |
| IR 599 | `0x2000B308` | `0x080396C4` |

#### Relay outputs

All six are bits of `0x4001180C`, GPIOE's **output** register: the port's base is `0x40011800`, inputs are read at `+0x08`, and the relays are switched through the set and
reset registers at `+0x10` and `+0x14`. The close code writes pin 11 to `0x40011810` and tests the same pin at `0x4001180C` (`0x08028518`). Setting one at a time gave the same
result on both images:

| relay | pin mask | word before the OR |
|---|---|---|
| grid | `0x0800` | IR 578 bit 10 |
| generator | `0x2000` | IR 578 bit 11 |
| smart port 1, 2, 3, 4 | `0x0100`, `0x0080`, `0x8000`, `0x4000` | IR 579 bits 0, 1, 2, 3 |

The run stops at the packed words. That the serializer sends their OR is read from the code (`0x080280B8` on), and the serializer itself passes the word through unchanged.

#### Monitor Center (IR 500-599)

- **Manual v2.0.8 §10 (p.60)** shows the battery's SOC, voltage and watts and the total solar power. IR 580, 581 and 582 went from medium to high.

#### The inverter's side of the link

Read from the 18kPV's control-DSP image `fAAB-xx25_Para375_20250925` (EG4 record 194), the version the vendor pairs with IAAB-16. Static analysis only; the frame layout is in
[docs/62](../../../62-gridboss-iaab.md#the-can-link-to-the-inverters). Addresses are DSP words.

| register | sent as | what the inverter puts there |
|---|---|---|
| IR 577 | class 2, frame 0, word 0 | `0x11686`, one bit per check over all units (`0x98030`-`0x99300`) |
| IR 582 | class 2, frame 5, word 0 | PV power / 10 |
| IR 586 | class 4, frame 1, word 0 | `0x12100`, the first word of the ARM's config block 0. Flipping HR 0 bit 0 on the emulated 18kPV ARM (FAAB-1Bxx) changes exactly that word. The DSP reads bits 8-9 as 1 lead-acid, 2 lithium, as HR 0 has them |
| IR 587 | class 4, frame 4, byte 0 | `0x11f87`, a battery byte from the ARM. In `0x90089` bit 0 gates charging and bit 1 gates discharging; bit 1's result is cleared when the battery falls to its cut-off voltage. Where the ARM gets the byte isn't traced |

- **The generator logic fits.** As the code reads, the GridBOSS gives up its battery-driven generator request when IR 586 bits 8-9 say there is none, or when IR 587 allows neither charging nor discharging (`0x0803373E`, `0x0803376C`).
- **The inverter reads our relay bits the same way.** It stores IR 578 and 579 from the GridBOSS's class 2, frame 1, and treats IR 578 bits 10 and 11 as "a source is connected" (`0x97496`, `0x940CA`).
- **These stay low** because the [rating rules](../provenance.md) don't count inverter firmware as a signal.

#### The one-register shift

✅ **Proven on both images** (`tools/gridboss_ir_layout.py`). Logged as [Q43](../../../31-factory-quirks.md#q43--gridboss-ir-555-and-up-move-by-one-between-versions).

1. **The cause is one number.** The two input serializers are the same code, instruction for instruction, apart from RAM addresses and one loop limit. After IR 519 a loop
   writes zeros as filler: 35 registers on IAAB-16 (`cmp r1, #0x23` at `0x08022AD6`), 36 on IAAB-13 (`cmp r1, #0x24` at `0x08020FB2`). No register was added or removed.
2. **It shows in real frames.** Each source was given its own value and every register was read with func `0x04` through the frame dispatcher, in both frame forms.
   Each came back with the value of the RAM traced to it, one register apart between the versions.
3. **They are the same variables.** Each RAM address was matched by the other code that uses it, with no order or shift assumed. All 35 registers from IR 555 up that
   have such uses match one register higher on IAAB-13, and none match at the same number. (IR 579 and 584 share one source, so those two can't be told apart.)
   The match is weak for IR 582, 589 and 599; IR 589's source also sits at the same settings offset in both.
4. **IR 555-559 and 564-566** have no other uses to match. They are part of the same 12-word array as IR 560-563, so they move with it.

**Why it may have changed (inferred):** with 36 filler registers the block is 101 long, but the read window holds 100. IAAB-13 refuses any read that includes IR 600. One less filler makes
it fit exactly.

#### IAAB-11

From `IAAB-11xx_MIDBOX_M3_20241113_App` (EG4 record 87, flat md5 `4345a2af031a020f0afd94cfaffb39ad`). Its input serializer (`0x0801FF10`) has no IR 500 branch and goes on after
IR 131 instead, up to IR 166.

| IAAB-11 | here (IAAB-16) | basis |
|---|---|---|
| IR 132-142 | IR 567-577 | matched by code |
| IR 143, 144 | IR 578, 579 (and 584, the same value) | matched by code. The upper status bits of IR 578 came with IAAB-13 |
| IR 145-148 | IR 580-583 (SOC, voltage, PV power, AC-couple request) | matched by code |
| IR 149, 150 | IR 555, 556 | the same variables, filled by the same code |
| IR 151 | — | over-current trip bits: two per port, in the order grid, non-backup, generator, backup, smart port 1-4 |
| IR 152-160 | IR 585-593 | matched by code |
| IR 161, 163 | IR 594, 596 | the same hardware counter, and a constant 0 |
| IR 162, 164-166 | IR 595, 597-599 | matched by code |

The counters and opening reasons of IR 500-519 and the leg voltages of IR 560-563 have no counterpart in that range.

#### Bits 0-7 of IR 585

Cleared as data arrives: 0 per-inverter SOC, 1 per-inverter voltage, 2 link settling, 3 start-up delay, 5 SOC, 6 the frame behind IR 586, 7 battery voltage.

## Test coverage

### IR 0 and IR 120-130 — faults, warnings, source and frequencies

- [`test_gridboss_link_factory_only.py`](../../../../tests/test_gridboss_link_factory_only.py): IR 122-125 without a fault and W000 with the cable pulled, and IR 128. On the factory image; we have no GridBOSS firmware of our own.
- [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py): W015 with the generator off, E005.

### IR 500-599 — relay states, trip counters, battery and PV data

- [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py): IR 583 (584 on App 13), and reads past IR 599.
- `tools/gridboss_ir_layout.py` reruns the version comparison; the other checks ran in throwaway scripts on the private images. We have no GridBOSS firmware of our own to test.

## History

### IR 0 and IR 120-130 — faults, warnings, source and frequencies

- This file first gave IR 124 bit 3 as an AC-couple port that doesn't close. The code only looks at smart-load ports (mode 1).
- 2026-12: IAAB-14 was compared too ([docs/69](../../../69-registers-by-firmware.md)). It has IAAB-16's numbers, and what this file dated to IAAB-16 (load shedding, no 10 V test, HR 2102 bit 1) began with it.
- [docs/62](../../../62-gridboss-iaab.md) first listed IR 0 as a byte and IR 120-127 as unnamed, and gave IR 128-130 the community map's names.
- 2026-12: the codes follow manual v2.0.8, whose numbers are the bit numbers. The file first used v1.1.6's, and read the RSD warning as an exception to the rule. IR 129 and 130 went from medium to high.
- 2026-12: fault bit 4 and warning bit 6 were inferred from the manual's order; the inverter's DSP image now shows what sets both.
- 2026-12: IR 122, 124 and 128 went from medium to high on EG4's GridBOSS data page.

### IR 500-599 — relay states, trip counters, battery and PV data

- [docs/62](../../../62-gridboss-iaab.md) first listed IR 594, 596 and 600 as IAAB-13 only and IR 555, 595 and 597 as IAAB-16 only. That was the shift seen from outside.
- An earlier version of this file put the shift down to a removed register, and listed IAAB-13's IR 600 as if it could be read. Both were wrong.
- 2026-12, **corrected:** the relay bits were called real feedback from input pins. They read the output register, so they show the command.
- 2026-12: IR 580-582 went from medium to high.
- 2026-12: IR 577, 586 and 587 were decoded from the inverter's DSP image. IR 586 was `InverterWord1` and IR 587 `InverterBits2`. Reasons 3 and 4 got their meaning from the same trace.
