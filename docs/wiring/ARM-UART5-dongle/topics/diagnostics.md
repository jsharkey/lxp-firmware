# Unnamed and internal registers

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP IR 535, HR 234; 18kPV IR 78-79, 114, 139, 174, 197-204, 210, 213, 521-598, HR 170, 200, 224, 229, 231, 233-234, 236, 238-242, 244-245, 248-252, 601, 603-610; 6000XP IR 79-80, 174, 197-204, 210, 213, 535, 555-557, 581-589, HR 170, 224-225, 233-235, 255, 603-609; XR 60 IR 80, HR 170-175, 199-200, 224-225, 229-231, 233-236, 238-245, 248-252, 255; GridBOSS IR 139, 521-554, 594.

**Also on this subject:**

- [arc-fault](arc-fault.md): IR 149 LCD file update result
- [bms](bms.md): IR 105 Battery voltage, second reading
- [off-grid-output](off-grid-output.md): IR 21 Exit reason 1
- [pv](pv.md): IR 3 DC bus voltage, PV controller

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 68 | Uart4Status | 12000XP, 18kPV, 6000XP, XR 60 (unconfirmed) | UART4 status bits | Status bits. Bit 0 is set once a good message has arrived on UART4, bit 13 when the fan test has passed. The others belong to the factory calibration. The name is ours. **18kPV:** Bit 0: the power meter on UART4 answers; it clears when the meter goes silent. Bits 1-7: factory calibration checks. Bit 13: the fan test (HR 170 bit 3) passed. Normally only bit 0 is on. **XR 60:** Flag words, with bits for battery updates and CAN among them. Not decoded. | firmware trace |
| IR 69/70 | RunningTime | all | Running time | Seconds in operation. Clearing the energy record (HR 11) resets it. **12000XP:** Counts only in operating states 3 and up, so not in standby, fault or firmware update. **XR 60:** Counts in every state tried, standby and fault included. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 76 | StatusBits76 | 12000XP, 18kPV, 6000XP, XR 60 (unconfirmed) | Internal status bits | Results of factory tests. The name is ours. **12000XP:** Bit 0: the key test has started, bit 1: it passed. Bit 2 finished, bit 3 passed: a factory test of two units in parallel. It isn't a grid self-test. **18kPV:** Factory test results. Bit 0: the screen test is done. Bit 1: all four keys were pressed. Both only in the test that HR 170 bit 4 starts. The other bits are always 0. **6000XP:** Bit 2 finished, bit 3 passed: a factory test of two units in parallel. It isn't a grid self-test. **XR 60:** Flag words, with bits for battery updates and CAN among them. Not decoded. | firmware trace |
| IR 78 | HardwareStraps | all | Hardware version straps | Hardware version bits, which come from DSP pins and analog inputs. Read from the code only. **18kPV:** Bits 3-4 and 6-8: DSP pins. Bits 9-11: a code 0-4 from a DSP analog input. Bits 12-14: an ARM analog input. From App and DSP 0x17; one byte before. **12000XP/6000XP:** Not served. | firmware trace |
| IR 79 | BatPackGroups | 12000XP, 18kPV, 6000XP (unconfirmed), XR 60 | BMS pack groups | Low byte: how many groups of packs the per-pack registers (IR 5000 up) hold. Bit 8: set once the packs have been counted. The name is ours. **12000XP:** Groups of four: the highest CAN pack index divided by 4, plus 1. **18kPV:** The groups are of three packs. Bit 8: the battery gave a known name on CAN. **XR 60:** Groups of three: the highest battery number divided by 3, rounded up. What bit 8 means isn't known. | firmware trace |
| IR 80 | BatTypeEcho | all | Battery type copy | Battery type (bits 0-1) and brand (bits 2-6), a copy of the settings in HR 0. Bit 8 is set when the inverter talks to the battery over RS485. The name is ours. **12000XP:** Bit 9 is part of the RS485 flag too. **XR 60:** The other fields are a few version bits. | firmware trace |
| IR 114 | Pload_home | all | Load power on the home page | The load power that the home page shows, without the EPS output. The name is ours. **18kPV:** From App 0x21, with two or more units in parallel: the group's load divided by the number of units. **XR 60:** Worked out from inverter, rectifier, grid and generator-port power, never below 0. With two or more units it is the system total divided by their number. Reads 0 up to 100 W. **12000XP/6000XP:** Not served. | HMI trace |
| IR 115-119 | SerialNumber | all | Serial number | The 10-character serial number, a copy of HR 2-6. Two ASCII characters per register, the first in the low byte. | HMI trace |
| IR 139 | ReactivePower | all | Reactive power | A reactive power, worked out from an apparent and an active power. Which ones isn't traced. The name is ours. **18kPV:** Always positive: worked out from the grid voltage (IR 12) times the inverter current (IR 18), and the inverter's active power (IR 16 or 17). 0 in standby, off-grid and in charge-only states. From App 0x18; before, it is an internal flag word. **12000XP/6000XP:** Not served. | firmware trace |
| IR 174 | StatusBits174 | 12000XP, 6000XP | Internal status bits | Internal status bits, on some models. Bit 8 copies an input contact, bit 9 is on while the generator start contact is closed, bit 15 is set at boot. The name is ours. **12000XP:** Bit 15 is set at boot. Bit 8 copies an internal flag. | firmware trace |
| IR 174 | SettingsSyncCount | 18kPV | Settings changed from outside | Goes up by 1 each time settings that came from the DSP or the parallel master are stored. The name is ours. **18kPV:** Traced on App 0x1B. In factory calibration the word holds something else. | firmware trace |
| IR 174 | DspSettingsFail | XR 60 | DSP settings failures | How often the ARM gave up after sending its settings to the DSP 8 times without a match. Known from the code only. The name is ours. | firmware trace |
| IR 197-204 | PowerSlot | all | Internal power | Power per leg, as the DSP sends it. 197-198: inverter output, L1 and L2. 199-200: the same while power flows in. 201-202: grid export. 203-204: grid import. That each pair is L1 and L2 is inferred. The name is ours. **18kPV/XR 60:** Not served. | firmware trace |
| IR 210 | QuickChargeRemaining | all | Quick charge time left | Quick-charge time left, in seconds. HR 234 holds it in minutes. **18kPV:** Not served. **XR 60:** Always 0. | firmware trace |
| IR 213 | UpdateProgress | all | Firmware update progress | Progress of a firmware update. Bits 0-3 the target, bits 4-7 the stage, bits 8-14 percent, bit 15 set while it runs. **18kPV/XR 60:** Not served. | firmware trace |
| IR 521-522 | PvControllerWord | all | PV controller word | An internal word of the PV controller, for diagnosis only. The name is ours. **6000XP:** Target voltage of PV1 and PV2, 0.1 V. **18kPV:** Not served. **12000XP:** Always 0. | firmware trace |
| IR 523-524 | EngineeringWord | 12000XP, 18kPV, XR 60 | Internal engineering word | An internal word, for diagnosis only. The register file lists where each comes from. Two are understood: IR 583 is the signed Smart Load port power in W, and bit 2 of IR 597 says that the port has engaged. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 523 | PvControllerWord | 6000XP | PV controller word | An internal word of the PV controller, for diagnosis only. The name is ours. **6000XP:** Bits 2 and 3: PV1 and PV2 present. Bit 6: insulation good, bit 7: too low. | firmware trace |
| IR 524 | PvControllerWord | 6000XP | PV controller word | An internal word of the PV controller, for diagnosis only. The name is ours. **6000XP:** Reason of its last stop. | firmware trace |
| IR 525-526 | PpvInternal | all | PV power, internal | Power of one PV input, as the control loop has it. The name is ours. **12000XP:** IR 525 is PV1, IR 526 PV2. **6000XP:** IR 525 is PV1, IR 526 PV2. **18kPV:** Not served. | firmware trace |
| IR 527 | PoutTotal | all | Output power, internal | Power out of the backup output, both legs. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 528 | PinvSigned | all | Inverter power, signed | Power of the inverter, both legs, with its sign. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 529 | PbatSigned | all | Battery power, internal | Power of the battery, as the control loop has it. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 530 | SoutTotal | 12000XP, 18kPV, XR 60 | Output apparent power | Apparent power of the backup output. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 530-535 | EngineeringWord | all | Internal engineering word | An internal word, for diagnosis only. The register file lists where each comes from. Two are understood: IR 583 is the signed Smart Load port power in W, and bit 2 of IR 597 says that the port has engaged. The name is ours. **18kPV:** Not served. **12000XP:** Always 0. | firmware trace |
| IR 532-535 | EngineeringWord | 12000XP, 18kPV, XR 60 | Internal engineering word | An internal word, for diagnosis only. The register file lists where each comes from. Two are understood: IR 583 is the signed Smart Load port power in W, and bit 2 of IR 597 says that the port has engaged. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 536 | PoutL1_raw | all | Output power, L1, internal | Power out of the backup output on leg L1. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 537 | PoutL2_raw | all | Output power, L2, internal | Power out of the backup output on leg L2. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 538 | PinvL1_raw | all | Inverter power, L1, internal | Power of the inverter on leg L1. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 539 | PinvL2_raw | all | Inverter power, L2, internal | Power of the inverter on leg L2. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 540 | GridCtL1_raw | all | Grid CT current, L1, raw | Raw current of the grid CT on leg L1. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 541 | GridCtL2_raw | all | Grid CT current, L2, raw | Raw current of the grid CT on leg L2. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 542 | PgridInternal | 12000XP, 18kPV, XR 60 | Grid power, internal | Grid power, as the control loop has it. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 542 | EngineeringWord | 6000XP | Internal engineering word | An internal word, for diagnosis only. The register file lists where each comes from. Two are understood: IR 583 is the signed Smart Load port power in W, and bit 2 of IR 597 says that the port has engaged. The name is ours. | firmware trace |
| IR 543 | VinvL1L2 | all | Inverter voltage, L1-L2 | Voltage of the inverter between the legs. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 544 | VinvL1N | all | Inverter voltage, L1-N | Voltage of the inverter on leg L1. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 545 | VinvL2N | all | Inverter voltage, L2-N | Voltage of the inverter on leg L2. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 546 | IinvL1 | all | Inverter current, L1 | Current of the inverter on leg L1. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 547 | IinvL2 | all | Inverter current, L2 | Current of the inverter on leg L2. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 548 | IoutL1 | all | Output current, L1 | Current out of the backup output on leg L1. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 549 | IoutL2 | all | Output current, L2 | Current out of the backup output on leg L2. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 550-551 | IpvInternal | all | PV current, internal | Current of one PV input, as the control loop has it. The name is ours. **12000XP:** IR 550 is PV1, IR 551 PV2. **6000XP:** IR 550 is PV1, IR 551 PV2. **18kPV:** Not served. | firmware trace |
| IR 552 | IbusConverter | all | Battery converter current | Current of the battery converter on its bus side. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 553 | IoutL1_copy | all | Output current, L1 (copy) | The same value as IR 548. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 554 | VbusN | all | Negative half-bus voltage | Voltage of the negative half of the DC bus. **18kPV/XR 60:** Not served. | HMI trace |
| IR 555 | PgridL1_raw | 12000XP, 18kPV, XR 60 | Grid power, L1, internal | Grid power on leg L1. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 555-556, 558-563 | EngineeringWord | 6000XP | Internal engineering word | An internal word, for diagnosis only. The register file lists where each comes from. Two are understood: IR 583 is the signed Smart Load port power in W, and bit 2 of IR 597 says that the port has engaged. The name is ours. | firmware trace |
| IR 556 | PgridL2_raw | 12000XP, 18kPV, XR 60 | Grid power, L2, internal | Grid power on leg L2. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 557-563, 577-578 | EngineeringWord | all | Internal engineering word | An internal word, for diagnosis only. The register file lists where each comes from. Two are understood: IR 583 is the signed Smart Load port power in W, and bit 2 of IR 597 says that the port has engaged. The name is ours. **18kPV/6000XP:** Not served. | firmware trace |
| IR 564-567 | BatMakerName | all | Battery maker's name | The first 8 characters of the name that the battery sends over CAN. Two ASCII characters per register, the first in the low byte. **18kPV:** Not served. | firmware trace |
| IR 568-576 | MeterRaw | all | Meter raw values | Raw values of the external three-phase meter that the factory connects: 568-570 are voltages, 571-573 currents, and 574-576 powers with the sign turned round. The name is ours. **12000XP:** Voltages and currents in 0.1 V and 0.1 A, powers in W. Always 0 without such a meter. **6000XP:** Voltages and currents in 0.1 V and 0.1 A, powers in W. Always 0 without such a meter. **18kPV/XR 60:** Not served. | firmware trace |
| IR 577-578 | PvControllerWord | 6000XP | PV controller word | An internal word of the PV controller, for diagnosis only. The name is ours. **6000XP:** Internal flags. | firmware trace |
| IR 579 | PvInsulation | all | PV insulation | Insulation resistance of the PV wiring, from the test before the start. The name is ours. **12000XP:** Below 100, five times in a row, raises W020. 0 until a test has run, and only with ISO Enable on. At most 30000. Probably in kOhm. **6000XP:** Below 100, five times in a row, raises W020. 0 until a test has run, and only with ISO Enable on. At most 30000. Probably in kOhm. **18kPV:** Not served. | firmware trace |
| IR 580 | PvInsulationRaw | all | PV insulation, raw | The raw reading of the insulation sensor. The name is ours. **18kPV:** Not served. **12000XP:** Always 0. | firmware trace |
| IR 581 | ChgCurrLimitBat | 12000XP, 18kPV, XR 60 | Charge current limit, internal | The charge current limit that comes from the battery's side. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 581, 584-587, 589 | EngineeringWord | 6000XP | Internal engineering word | An internal word, for diagnosis only. The register file lists where each comes from. Two are understood: IR 583 is the signed Smart Load port power in W, and bit 2 of IR 597 says that the port has engaged. The name is ours. | firmware trace |
| IR 582 | ExitReason1 | 12000XP, 18kPV, XR 60 | Exit reason 1 | A raw debug code. No source lists the values. **18kPV/XR 60:** Not served. | HMI trace |
| IR 582 | HardwareVariant | 6000XP | Hardware variant code | A code for the hardware variant, which other models have elsewhere. The name is ours. | firmware trace |
| IR 583 | EngineeringWord | 12000XP, 18kPV, XR 60 | Internal engineering word | An internal word, for diagnosis only. The register file lists where each comes from. Two are understood: IR 583 is the signed Smart Load port power in W, and bit 2 of IR 597 says that the port has engaged. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 583 | GenChargeFlags | 6000XP | Generator charging flags | Bit 0 generator cooling down, bit 1 a wait of 2 minutes, bit 2 emergency charge of an almost empty battery, bit 3 generator charging wanted. The name is ours. | firmware trace |
| IR 584-585 | PgenPortLeg | 12000XP, 18kPV, XR 60 | Generator port power, one leg | Power of one leg of the port that the generator, smart load and AC couple share. The name is ours. **12000XP:** IR 584 is L1, IR 585 L2. **18kPV:** Not served. | firmware trace |
| IR 586 | OutputLoad | 12000XP, 18kPV, XR 60 | Output load | The larger of the total output load and twice the larger leg, against the rated power. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 587 | OutputLoadL1 | 12000XP, 18kPV, XR 60 | Output load, L1 | Load on leg L1 of the output, against its rated power. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 588 | OutputLoadL2 | 12000XP, 18kPV, XR 60 | Output load, L2 | Load on leg L2 of the output, against its rated power. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 588 | PvControllerWord | 6000XP | PV controller word | An internal word of the PV controller, for diagnosis only. The name is ours. **6000XP:** A variant byte, meaning open. | firmware trace |
| IR 589, 594-595, 597 | EngineeringWord | all | Internal engineering word | An internal word, for diagnosis only. The register file lists where each comes from. Two are understood: IR 583 is the signed Smart Load port power in W, and bit 2 of IR 597 says that the port has engaged. The name is ours. **18kPV/6000XP:** Not served. | firmware trace |
| IR 590-593 | FanDuty | all | Fan duty | How hard each of the four fans is driven. The name is ours. **18kPV/6000XP:** Not served. | firmware trace |
| IR 598 | GenChargeFlags | all | Generator charging flags | Bit 0 generator cooling down, bit 1 a wait of 2 minutes, bit 2 emergency charge of an almost empty battery, bit 3 generator charging wanted. The name is ours. **18kPV/6000XP:** Not served. | firmware trace |
| IR 596 | — | all | unnamed | Nothing names it. **18kPV/6000XP:** Not served. **12000XP:** Always 0. **XR 60:** Not assessed. | firmware trace |

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| HR 170 | RelayOverrideCmd | all | Relay override (service command) | A service word whose bits drive relays directly. It isn't a user setting. The name is ours. **12000XP:** ⚠️ Don't write it. Any value but 0 switches the manual test mode on by itself, and it stays on until a restart, even after 0 is written. Bit 0 is PB3, bit 1 PA12, bit 4 PB2 and PC6 (the fans). **18kPV:** For factory tests. Bit 0: generator relay. Bit 2: the relay that AC couple and the generator use. Bit 3: a 30 s fan test. Bit 4: screen and key test. From App 0x1E this needs a service code that only the vendor has: without it, the write is refused. **6000XP:** ⚠️ Don't write it. Any value but 0 switches the manual test mode on by itself, and it stays on until a restart, even after 0 is written. Bit 0 is PB3, bit 1 PA12, bit 4 PB2 and PC6 (the fans). **XR 60:** What uses it isn't traced. **GridBOSS:** ⚠️ Works only in the factory test (HR 18): bit 0 closes the grid relay, bit 1 the generator relay, and 3 closes both. | firmware trace |
| HR 224 | HoldWord224 | all | Unknown setting 224 | A holding register of unknown meaning. The name is ours. **12000XP:** Refuses every write, and nothing reads it. **18kPV:** Refuses every write. **6000XP:** Refuses every write, and nothing reads it. | firmware trace |
| HR 225 | HoldWord225 | 12000XP, 6000XP, XR 60 | Unknown setting 225 | A holding register of unknown meaning. The name is ours. **12000XP:** Stored, but nothing uses it. **6000XP:** Stores any word. Nothing reads it. **XR 60:** Stored, but nothing uses it. | firmware trace |
| HR 225 | LCDServicePassword | 18kPV | Service page password | The number that opens a protected page of the inverter's own screen. **18kPV:** Typed on the screen, it opens a protected page. Anyone on the Modbus port can read it. | firmware trace |
| HR 229 | OfflineTimeout | all | Offline timeout | How long the inverter keeps running without a Modbus request before it goes to standby, when that is switched on. It starts again at the second request. **12000XP:** Stored at any time, but used only with HR 226 bit 6. How long the unit runs without a Modbus request on the dongle port before it goes to standby. It starts again at the second request. 360 is 36 hours. **6000XP:** Stored at any time, but used only with HR 226 bit 6. How long the unit runs without a Modbus request on the dongle port before it goes to standby. It starts again at the second request. 360 is 36 hours. **18kPV/XR 60:** Not served. | firmware trace |
| HR 233 b0 | QuickChargeEnable | all | Quick charge, enable | Starts a quick charge of the battery. The time is in HR 234. **12000XP/6000XP:** Not served. | firmware trace |
| HR 233 b1 | BatteryBackupCharge | 12000XP, 18kPV, 6000XP | Battery backup | Charges the battery from the grid at once, up to a full battery. **18kPV:** ⚠️ Turning it on also sets HR 67 to 100, or HR 159 to 57.6 V, and ends a quick charge. **12000XP/6000XP:** Not served. | firmware trace |
| HR 234 | QuickChargeMinutes | all | Quick charge minutes | How many minutes of the quick charge are left, which also sets how long it lasts. EG4's website calls it SNA_HOLD_QUICK_CHARGE_MINUTE. **12000XP:** Writing it starts a quick charge from the grid at once, for that many minutes, and 0 ends it. IR 210 counts it down, in seconds. **18kPV:** Refused unless HR 233 bit 0 is set. Turning quick charge on sets it to 60, and off to 0. It falls by 1 a minute, and at 0 quick charge turns itself off (run on App 0x2A). **6000XP:** Writing it starts a quick charge from the grid at once, for that many minutes, and 0 ends it. IR 210 counts it down, in seconds. **XR 60:** Refused unless HR 233 bit 0 is set. Turning quick charge on sets it to 60, and off to 0. It falls by 1 a minute, and at 0 quick charge turns itself off. | firmware trace |
| HR 236 | AbsorptionEndCurrent | all | Absorption end current | Lead-acid: the share of the battery capacity (HR 204) under which charging goes over from the charge voltage to the float voltage. The name is ours. **18kPV:** Lead-acid only. When the charge power stays below this share of the capacity (HR 204) at the charge voltage (HR 99), charging goes over to the float voltage (HR 144). The limit is never below 100 W. **12000XP/6000XP:** Not served. | firmware trace |
| HR 241 | HoldWord241 | all | Unknown switch 241 | The opposite of one unnamed function switch. The name is ours. **18kPV:** 1 sets HR 110 bit 10 and 0 clears it. Higher values are answered but not stored. **12000XP/6000XP:** Not served. | firmware trace |
| HR 242 | NeutralFaultVolt | all | Neutral fault voltage limit | The voltage at which the inverter reports a neutral fault (E023). **18kPV:** Used with DSP 0x1B or later; before, the limit was 30.0 V. ⚠️ A write is not checked. **12000XP/6000XP:** Not served. | firmware trace |
| HR 255 | HoldWord255 | all | Unknown setting 255 | A holding register of unknown meaning. The name is ours. **12000XP:** Refuses every write, and nothing reads it. **6000XP:** Refuses every write, and nothing reads it. **18kPV/XR 60:** Not served. | firmware trace |
| HR 601 | BatVoltSampleDisable | all | Battery voltage sampling, disable | EG4's website calls it HOLD_BATT_VOLT_SAMPLE_DISABLE. What it does isn't traced. **12000XP/18kPV/GridBOSS:** Not served. | Monitor Center |
| HR 603 | FreqSelfAdaptEn | all | Frequency self-adaptation, enable | Whether the output frequency follows the grid's. EG4's website calls it FUNC_FREQUENCY_SELF_ADAPTATION_EN. **12000XP:** ⚠️ The other way round than its name: 0 lets the output frequency (HR 91) follow a 50 or 60 Hz grid, 1 keeps it as set. **6000XP:** ⚠️ The other way round than its name: 0 lets the output frequency (HR 91) follow a 50 or 60 Hz grid, 1 keeps it as set. **18kPV/GridBOSS:** Not served. | Monitor Center |
| HR 604 | FanSpeedManual | all | Fan speed, manual | Fixes the fan speed. 0 is automatic. A restart sets it back to 0. The name is ours. **12000XP:** 0 is automatic. All five fan outputs follow it. **6000XP:** 0 is automatic. Two of the three fan outputs follow it. HR 24 held it before App 0x0D. **18kPV/GridBOSS:** Not served. | firmware trace |
| HR 605 | OutputPhaseOrder | all | Phase order at 120/208 V | Which way round the second leg runs when the output is 120/208 V. The unit measures the grid and sets this itself. The name is ours. 0 = 120 degrees behind; 1 = 120 degrees ahead. **12000XP:** No effect at 120/240 V. **6000XP:** No effect at 120/240 V. **18kPV/GridBOSS:** Not served. | firmware trace |
| HR 606 | BatWarningBuzzerEn | all | Battery warning buzzer, enable | Beeps while the low battery warning is on. EG4's website calls it FUNC_BATTERY_WARNING_BUZZER_EN. **12000XP:** Bit 0 makes the unit beep while warning W026 (battery voltage low) is on: for up to 30 s. The other bits do nothing. Needs the buzzer on (HR 110 bit 7). **6000XP:** Bit 0 makes the unit beep while warning W026 (battery voltage low) is on: for up to 30 s. The other bits do nothing. Needs the buzzer on (HR 110 bit 7). **18kPV/GridBOSS:** Not served. | Monitor Center |
| HR 607 | HoldWord607 | all | Unknown switch 607 | The same bit as HR 17 bit 2. What for is not known. The name is ours. **12000XP:** The same bit as HR 17 bit 2. Goes to the DSP, which never tests it. **18kPV/6000XP/GridBOSS:** Not served. | firmware trace |
| HR 608 | HoldWord608 | all | Unknown setting 608 | A stored setting that goes to the DSP. What for is not known. The name is ours. **12000XP:** Stored, but nothing uses it. **18kPV/6000XP/GridBOSS:** Not served. | firmware trace |
| HR 609 | HoldWord609 | all | Unknown switch 609 | A stored setting that goes to the DSP. What for is not known. The name is ours. **12000XP:** Stored, but nothing uses it. **18kPV/6000XP/GridBOSS:** Not served. | firmware trace |
| HR 610 | BMSChgTaperEn | all | Taper charging near the BMS limit | Lowers the charge current as the battery nears the charge voltage its BMS allows. The name is ours. **12000XP:** Battery type 1 (HR 0 bits 8-9) only; for lithium the App decides by itself. It isn't saved. **18kPV/6000XP/GridBOSS:** Not served. | firmware trace |
| HR 171-175 | — | all | not served | Not served on any model: reads 0. | firmware trace |
| HR 199-200 | — | all | unnamed | Nothing names it. **12000XP/6000XP/GridBOSS:** Not served. **18kPV/XR 60:** Not assessed. | firmware trace |
| HR 230-231 | — | all | unnamed | Nothing names it. **12000XP/6000XP:** Not served. **18kPV/XR 60:** Not assessed. | firmware trace |
| HR 235 | — | all | unnamed | Nothing names it. **12000XP/6000XP:** Not served. **18kPV/XR 60:** Not assessed. | firmware trace |
| HR 238-240 | — | all | unnamed | Nothing names it. **12000XP/6000XP:** Not served. **18kPV/XR 60:** Not assessed. | firmware trace |
| HR 243-245 | — | all | unnamed | Nothing names it. **12000XP/6000XP:** Not served. **18kPV/XR 60:** Not assessed. | firmware trace |
| HR 248-252 | — | all | unnamed | Nothing names it. **12000XP/6000XP:** Not served. **18kPV/XR 60:** Not assessed. | firmware trace |

<!-- End of the generated part. -->

## Behavior

### IR 68, 76, 78-80, 114-119, 139 — registers the Modbus PDF leaves blank

- ⚠️ **Not on a GridBOSS.** There, IR 68-119 are [lifetime energy counters](gridboss-energy.md).
- **The Modbus PDF leaves all these rows blank** (p.10, p.11, p.12), so every name and meaning here comes from firmware or a
  screen.
- **IR 115-119 are the serial number on every model:** a read-only copy of the bytes [HR 2-6](identity.md) serve.
- **IR 114 is a load power on the 18kPV only.** The 12000XP and 6000XP read a constant 0.
- **IR 78 and 139 are served only on the 18kPV**, with no known meaning. The 12000XP and 6000XP read a constant 0.
- **IR 68, 76, 79 and 80 carry live data, but not user-facing values.** Keep them internal or diagnostic in a downstream map
  until their meaning is proven.

### IR 69-70 — RunningTime (L/H)

- ⚠️ **Not on a GridBOSS.** IR 69 there is [the high word of the load energy total](gridboss-energy.md), and IR 70 is 0.
- **One u32 in seconds**, low word at IR 69 and high word at IR 70, on every model.
- **No model shows it** on a screen, and no manual describes it.
- **On the 12000XP it counts only while the operating state is 3 or above**, so standby, fault and programming time don't
  count. The state gating isn't traced on the 18kPV or the 6000XP.
- **It can be cleared** by HR 11's energy and run-time reset ([`commands`](commands.md)).

### IR 521-598 — undocumented extended input block (inventory)

- ⚠️ **GridBOSS:** these numbers are relay states, counters and battery data there ([gridboss-status](gridboss-status.md)).
- **Only IR 554 (`VbusN`) and IR 582 (`ExitReason1`) are identified fields.** Treat the rest as internal diagnostics, except
  IR 583 (signed Smart Load port power, W) and IR 597 bit 2 (Smart Load port engaged).
- **None of the block is in the Modbus PDF**, whose input table ends at IR 152 (p.12).
- **The 18kPV doesn't serve it.** A read starting in IR 500-4999 gets an exception.
- **ExitReason1 is a code, not a number:** show it as hex, as the HMI does. Its partner ExitReason2 is IR 22.

### HR 170-175 — unnamed HR 170 (relay-override word) + SOC-curve block (not served)

- **HR 170 is a service register, not a user setting.** On the 12000XP its bits command relays directly. The Modbus PDF
  leaves its row blank, so a downstream map should name it something like `RelayOverrideCmd` and mark it
  **firmware-trace only**.
- **HR 171-175 aren't served on any model:** they read constant 0. The Modbus PDF describes them as a voltage-to-SOC
  estimation curve for batteries without a BMS.

### HR 224-255 — unknown and unnamed settings

⚠️ **On a GridBOSS, HR 224-322 are the smart-port settings** ([gridboss-smart-ports](gridboss-smart-ports.md)), nothing like the
fields below. Check the device type before you write any of them.

- **The Modbus PDF's holding table ends at HR 198,** so the field names here are ours, from the HMI and LCD labels, and no
  field can rate very high.
- **Some fields exist on one model only:**

  | fields | 12000XP | 18kPV | 6000XP |
  |---|---|---|---|
  | HR 232 (peak-shaving power 2) | — | served | — |
  | HR 246, 247 (fans 3-5) | served | — | — |
  | HR 253, 254 (recovery threshold) | served | — | served |

### IR 154-231 — unnamed and internal

The Modbus PDF's input table **ends at IR 152** (p.12), so it is silent on every register here. The IR 521-598 block is
in [IR 521-598](#ir-521-598--undocumented-extended-input-block-inventory).

- **IR 154-169** (not listed above) are served by the read handler from a RAM struct, before the getter is called
  (12000XP `0x2000cd5c` +0x44..+0x63, `0x0801f16a`; 6000XP `0x200068ac`). They read 0 on the emulated boot and in the
  real-unit capture. They are part of the settings block that is saved to flash as a whole. `sub_0801319a` clears them with the defaults (`0x080134a0`,
  `0x080134b6`), and no code was found that puts anything else in them ([IR 400-1119](event-history.md#where-the-data-comes-from)).
- **Other IR 170-235** not listed above read a constant 0 on the 12000XP.
- **The 18kPV has no fields of its own at IR 186-245.** Those addresses can echo holding registers
  ([details](#what-the-18kpv-serves-at-ir-153-499)).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 68 | Uart4Status | — | — | — | no | low | no |
| IR 69/70 | RunningTime | s | 1 | 0 | no | medium | no |
| IR 76 | StatusBits76 | — | — | — | no | low | no |
| IR 78 | HardwareStraps | — | — | — | no | n/a (not served) | no |
| IR 79 | BatPackGroups | — | 1 | 0 | no | low | no |
| IR 80 | BatTypeEcho | — | — | — | no | medium | no (Bit 9 is part of the RS485 flag too.) |
| IR 114 | Pload_home | — | — | — | no | n/a (not served) | no |
| IR 115-119 | SerialNumber | ASCII | — | — | yes | high | no |
| IR 139 | ReactivePower | — | — | — | no | n/a (not served) | no |
| IR 174 | StatusBits174 | — | — | — | no | low | no |
| IR 197-204 | PowerSlot | W | 1 | 0 | no | low | no |
| IR 210 | QuickChargeRemaining | s | 1 | 0 | no | high | no |
| IR 213 | UpdateProgress | bits | — | — | no | low | no |
| IR 521-522 | PvControllerWord | — | — | — | no | n/a (unused) | no |
| IR 523-524 | EngineeringWord | — | — | — | no | low | no |
| IR 525-526 | PpvInternal | W | 1 | 0 | no | low | no |
| IR 527 | PoutTotal | W | 1 | 0 | no | low | no |
| IR 528 | PinvSigned | W | 1 | 0 | no | low | no |
| IR 529 | PbatSigned | W | 1 | 0 | no | low | no |
| IR 530 | SoutTotal | VA | 1 | 0 | no | low | no |
| IR 530-535 | EngineeringWord | — | — | — | no | n/a (unused) | no |
| IR 532-535 | EngineeringWord | — | — | — | no | low | no |
| IR 536 | PoutL1_raw | W | 1 | 0 | no | low | no |
| IR 537 | PoutL2_raw | W | 1 | 0 | no | low | no |
| IR 538 | PinvL1_raw | W | 1 | 0 | no | low | no |
| IR 539 | PinvL2_raw | W | 1 | 0 | no | low | no |
| IR 540 | GridCtL1_raw | — | — | — | no | low | no |
| IR 541 | GridCtL2_raw | — | — | — | no | low | no |
| IR 542 | PgridInternal | W | 1 | 0 | no | low | no |
| IR 543 | VinvL1L2 | V | 0.1 | 1 | no | low | no |
| IR 544 | VinvL1N | V | 0.1 | 1 | no | low | no |
| IR 545 | VinvL2N | V | 0.1 | 1 | no | low | no |
| IR 546 | IinvL1 | A | 0.1 | 1 | no | low | no |
| IR 547 | IinvL2 | A | 0.1 | 1 | no | low | no |
| IR 548 | IoutL1 | A | 0.1 | 1 | no | low | no |
| IR 549 | IoutL2 | A | 0.1 | 1 | no | low | no |
| IR 550-551 | IpvInternal | — | — | — | no | low | no |
| IR 552 | IbusConverter | — | — | — | no | low | no |
| IR 553 | IoutL1_copy | A | 0.1 | 1 | no | low | no |
| IR 554 | VbusN | V | 0.1 | 1 | yes | high | no |
| IR 555 | PgridL1_raw | W | 1 | 0 | no | low | no |
| IR 556 | PgridL2_raw | W | 1 | 0 | no | low | no |
| IR 557-563, 577-578 | EngineeringWord | — | — | — | no | low | no |
| IR 564-567 | BatMakerName | ASCII | — | — | no | medium | no |
| IR 568-576 | MeterRaw | — | — | — | no | low | no |
| IR 579 | PvInsulation | — | — | — | no | low | no |
| IR 580 | PvInsulationRaw | — | — | — | no | n/a (unused) | no |
| IR 581 | ChgCurrLimitBat | — | — | — | no | low | no |
| IR 582 | ExitReason1 | — | 1 | 0 | yes | high | no |
| IR 583 | EngineeringWord | — | — | — | no | low | no |
| IR 584-585 | PgenPortLeg | W | 1 | 0 | no | low | no |
| IR 586 | OutputLoad | % | 0.1 | 1 | no | low | no |
| IR 587 | OutputLoadL1 | % | 0.1 | 1 | no | low | no |
| IR 588 | OutputLoadL2 | % | 0.1 | 1 | no | low | no |
| IR 589, 594-595, 597 | EngineeringWord | — | — | — | no | low | no |
| IR 590-593 | FanDuty | % | 1 | 0 | no | low | no |
| IR 598 | GenChargeFlags | bits | — | — | no | low | no |
| IR 596 | — | — | — | — | no | n/a (unused) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 170 | RelayOverrideCmd | bits | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 224 | HoldWord224 | — | 1 | 0 | no | n/a (unused) | read-only (0) |
| HR 225 | HoldWord225 | — | 1 | 0 | no | n/a (unused) | Modbus 0-65535 (0) |
| HR 229 | OfflineTimeout | h | 0.1 | 1 | no | low | Modbus 1-65535 (360) |
| HR 233 b0 | QuickChargeEnable | — | — | — | no | n/a (not served) | — |
| HR 233 b1 | BatteryBackupCharge | — | — | — | no | n/a (not served) | — |
| HR 234 | QuickChargeMinutes | min | 1 | 0 | no | high | Modbus 0-65535 (0) |
| HR 236 | AbsorptionEndCurrent | — | — | — | no | n/a (not served) | — |
| HR 241 | HoldWord241 | — | — | — | no | n/a (not served) | — |
| HR 242 | NeutralFaultVolt | — | — | — | no | n/a (not served) | — |
| HR 255 | HoldWord255 | — | 1 | 0 | no | n/a (unused) | read-only (0) |
| HR 601 | BatVoltSampleDisable | — | — | — | no | n/a (not served) | — |
| HR 603 | FreqSelfAdaptEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 604 | FanSpeedManual | % | 1 | 0 | no | low | Modbus 0-100 (0) |
| HR 605 | OutputPhaseOrder | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 606 | BatWarningBuzzerEn | bool | — | — | no | low | Modbus 0-255 (0) |
| HR 607 | HoldWord607 | — | — | — | no | low | Modbus 0-1 (0) |
| HR 608 | HoldWord608 | — | — | — | no | n/a (unused) | Modbus 0-200 (50) |
| HR 609 | HoldWord609 | — | — | — | no | n/a (unused) | Modbus 0-1 |
| HR 610 | BMSChgTaperEn | bool | — | — | no | low | Modbus 0-1 |
| HR 171-175 | — | — | — | — | no | n/a (not served) | — |
| HR 199-200 | — | — | — | — | no | n/a (not served) | — |
| HR 230-231 | — | — | — | — | no | n/a (not served) | — |
| HR 235 | — | — | — | — | no | n/a (not served) | — |
| HR 238-240 | — | — | — | — | no | n/a (not served) | — |
| HR 243-245 | — | — | — | — | no | n/a (not served) | — |
| HR 248-252 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 68, 76, 78-80, 114-119, 139 — registers the Modbus PDF leaves blank

> Firmware: `ceaa-07xx`.

#### Where the data comes from

| reg | served from | content |
|---|---|---|
| IR 68 | `0x2000da68` | UART4 link and status bits |
| IR 76 | `0x2000da6a` | internal status bits |
| IR 79 | `0x2000da04` | BMS pack-group count and valid flag |
| IR 80 | `0x2000d726` (BMS/CAN struct `0x2000d70c + 0x1a`, beside IR 96 `BatParallelNum` and IR 98 `BatCurrent_BMS`) | packed echo of HR 0 bits |
| IR 115-119 | bytes `0x2000c85d..c866`, exactly those HR 2-6 read | serial number; shown as `SN:` on Settings › Basic |
| IR 78, 114, 139 | constant 0 (no RAM read) | — |

Only the serial number is on a screen or in the 12000XP manual. None of these is on a Data-menu row.

- **IR 68:** the UART4 task `sub_0803dd04` sets bit 0 when a valid frame arrives and clears it on timeout (the AFCI link,
  see [`arc-fault`](arc-fault.md)). The UART4 meter code `sub_0803cd88` drives bits 2, 3, 7, 9, 11 and 15;
  `sub_080187ea` drives bit 13. The meaning per bit isn't established.
- **IR 76:** bit 0 is set by the HMI handler at `0x0800ee90`. Bits 2 and 3 are set and cleared by `sub_0801affc` depending on
  fault bits `0x30008700` of the USART2 fault word. The meaning isn't established.
- **IR 79:** low byte = (highest CAN pack index ÷ 4) + 1, minimum 1; bit 8 is set once packs are enumerated. The CAN battery
  enumerator `sub_08022bc8` writes it and `sub_0802b328` clears it. The per-pack getter `sub_080232b4` (IR 5000-5126) reads
  its low byte, so it is the number of 4-pack groups the per-pack bank exposes ([`battery-packs`](battery-packs.md)).
- **IR 80:** bits 0-1 = HR 0 bits 8-9, bits 2-6 = HR 0 bits 10-14, bits 8-9 = `0x2000db11` & 3, bits 10-11 = 1.
  `fn_FreedWON` (`0x080359dc`) rebuilds it whenever HR 0 (`0x2000c867`, [identity](identity.md)) changes. Reading
  those HR 0 bits as **Battery Type / Lithium Type** is a hypothesis: the harness default HR 0 = `0x9ac0` gives 2 / 6, and 6
  is `Lux` in the 24-entry Lithium Type list ([`docs/34`](../../../34-multi-battery-can.md) §2c). Our firmware doesn't fill
  IR 80 ([scoreboard](../regsweep-scoreboard.md)).
- **IR 115-119:** 2 ASCII characters per register, low byte = even SN index (IR 115 = SN[0] | SN[1]<<8 … IR 119 = SN[8] |
  SN[9]<<8). The boot value in our harness is `0x5858` (`"XX"`), as for HR 2-6.

#### Why these ratings

| field | basis |
|---|---|
| IR 68, 76, 79 | **low:** firmware trace only; the meaning isn't established, or for IR 79 rests on the firmware alone |
| IR 80 | **medium:** the battery type and brand bits of HR 0, by firmware trace + battery firmware ([docs/76](../../../76-raising-confidence.md)) |
| IR 78, 114, 139 | **n/a (not served):** the getter reads no memory for them and returns a constant 0 |
| IR 115-119 | **high:** HMI `SN:` Settings › Basic, rendered from the same RAM + 12000XP manual p.59 (Basic tab, Fig 14.29). The Modbus PDF names the SN only at HR 2-6 (p.13). **Encoding high:** seeded and read back |

### IR 69-70 — RunningTime (L/H)

#### Where the data comes from (IR 69-70)

- **Served from:** u32 `0x2000c962`, a cumulative counter the ARM keeps itself. The 32-bit value uses the dongle's
  word+byte-swapped encoding.
- **Counts:** +1 per second while the operating state is ≥ 3 ([trace](#trace-evidence-12000xp-ir-69-70)).
- **Cleared by:** `HR 11` ResetSetting.EnergyRecordClr ("power and running time reset",
  [`commands`](commands.md)).
- **Shown as:** nothing.

#### Why these ratings (IR 69-70)

| field | basis |
|---|---|
| IR 69, IR 70 | **medium:** firmware trace + Modbus PDF (name, and the unit second). No HMI draw or Data row reads the counter, so there is no screen to render, and the 12000XP manual has no run-time or operating-hours reading (searched "running time", "run time", "runtime", "hours") |

### IR 521-598 — undocumented extended input block (inventory)

#### Where the data comes from (IR 521-598)

| reg | served from | shown as |
|---|---|---|
| IR 554 | `0x2000ce70` raw (USART2 bank `+0x14`) | Data › Other `VbusN:`, the row after `VbusP`, 0.1 V, 1 dp (1104 → `110.4V`) |
| IR 582 | `0x2000bb68` raw u16 | Data › Other `ExitReason1:`, 32-bit hex `XXXX XXXX` (4321 → `0000 10E1`) |
| all others | [per-register map](#per-register-map-12000xp) | nothing: no Data row reads these addresses |

The IR getter `sub_0801deec` serves IR 521-598 as a dense block. IR 236-520 and 599-4999 read a constant 0
(`tools/reg_ram_trace.py ir 200 5000`).

#### Why these ratings (IR 521-598)

| field | basis |
|---|---|
| IR 554 | **high:** HMI `VbusN` rendered in 0.1 V + 12000XP manual p.51 (Other tab, Fig 14.13: negative BUS voltage, V); Modbus PDF silent |
| IR 582 | **high:** HMI `ExitReason1` rendered + 12000XP manual p.51 (an engineering debug value, blank unless there is an issue); Modbus PDF silent |
| IR 568-576, all other IR 521-598 | **low:** firmware trace only. The RAM source and transform are proven, the meaning isn't; no document, no screen |

### HR 170-175 — unnamed HR 170 (relay-override word) + SOC-curve block (not served)

#### Where each register lives

| reg | served from | shown as |
|---|---|---|
| HR 170 | `0x2000da6c` u16 raw, the AutoTest/manual **relay-override word** | nothing |
| HR 171-175 | constant 0 (no RAM read) | nothing |

#### Writes and side-effects

- **HR 170 is a direct relay command**, which also switches the manual/AutoTest flag `0x2000d0e4+0xa9` on by itself: any value but 0 does, and writing 0 doesn't end it: bit 0 → PB3,
  bit 1 → PA12, bit 4 → PB2+PC6 ([`docs/18`](../../../18-power-path-relays.md), [`docs/16`](../../../16-arm-io-map.md)).
- The dongle write handler `sub_0801f596` writes the word. Write acceptance and bounds aren't black-box tested.

#### Why these ratings (HR 170-175)

| field | basis |
|---|---|
| HR 170 | **low:** firmware trace only (relay-command bits; the pin→function names are medium in docs/18). The Modbus PDF row is blank, no HMI field shows it, and the 12000XP manual has no relay-override or AutoTest setting |
| HR 171-175 | **n/a (not served):** constant 0. The names and units come only from the Modbus PDF; the HMI and the 12000XP manual have nothing |

### HR 199-200 — unnamed

The Modbus ranges were measured in emulation (`tools/hr_write_order.py --model 12k`), and the defaults are the 07 boot values.

#### Where each register lives (HR 199-200)

**Constant 0, no RAM read** (holding getter `sub_0801d48c`): 199, 200, 202, 203, 205-212, 218, 219. The served ones are mostly
the 12000XP's own Settings-menu features, the "appended 07-new block" of [`docs/39`](../../../39-parity-roadmap.md) (#6).

### HR 224-255 — unknown and unnamed settings

The Modbus ranges were measured in emulation (`tools/hr_write_order.py --model 12k`). They match the HMI editors' bounds, except HR 237. The
defaults are the 07 boot values; HR 246 boots as `0x8D8D` and HR 247 as 141.

#### Where each register lives (HR 224-255)

| reg | served from | shown as (Settings › tab › page) |
|---|---|---|
| HR 224 | `0x2000d0ea` (runtime struct `+0x06`) | — |
| HR 225 | `0x2000c888` (settings `+0x2c`) | — |
| HR 229 | `0x2000c8e0` (settings `+0x84`) | — |
| HR 234 | `0x2000d178` | — |
| HR 255 | `0x2000d190` (runtime byte) | — |

**Constant 0, no RAM read** (holding getter `sub_0801d48c`): 230-233, 235, 236, 238-245, 248-252. The served ones are mostly
the 12000XP's own Settings-menu features, the "appended 07-new block" of [`docs/39`](../../../39-parity-roadmap.md) (#6).

#### HMI Settings fields with no holding register

| HMI field | RAM | why no HR |
|---|---|---|
| `Buzzer On ExCfg Enable` (Common p2) | `0x2000cdc8` b16-23 | HR 237/253/254 serve the other three bytes of the word; no getter case serves b16-23 |

#### Why these ratings (HR 224-255)

| field | basis |
|---|---|
| HR 224, 225, 255 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 224 and 255 refuse every write, HR 225 is only stored ([docs/76](../../../76-raising-confidence.md)) |
| HR 229 | **low:** EG4's own parameter name + run on the image: standby comes after that time without a request on the dongle port ([docs/76](../../../76-raising-confidence.md)) |
| HR 234 | **high:** EG4's page for the 12000XP shows a quick charge's time left (IR 210), and a write to HR 234 starts it, by a run of the firmware |

### IR 154-231 — unnamed and internal

#### Where the data comes from (IR 154-231)

| reg | served from | shown as |
|---|---|---|
| IR 174 | u16 `0x2000d0e8` | — |
| IR 197-204 | u32 `0x2000d124, d134, d130, d140, d12c, d13c, d128, d138` ÷ 10 | — |
| IR 210 | u16 `0x2000d178`, × 60 (minutes to seconds) | — |
| IR 213 | u16 `0x2000c06e` raw | — |

- **IR 174** is `0x2000d0e4+4` (the struct IR 113 / IR 77 are served from): init `sub_080147ac` sets bit 15; `sub_0801ae14`
  copies `0x2000d890` bit 18 into bit 8.
- The reply builder `sub_0801ef68` hands any input address outside 5000-5126 to the getter; we saw no upper bound check for
  func `0x04` there (black-box untested).

#### Why these ratings (IR 154-231)

Where the 12000XP HMI is the only source and the 12000XP manual is silent, the rating is **medium (HMI only)**: the
register-to-screen link is proven, but no document defines the label. Such rows aren't *traced* in the provenance.md sense.

| field | basis |
|---|---|
| IR 197-204 | **low:** on the 12000XP, one marked DSP power word at a time gives 197/198 (positive) or 199/200 (negative) from one pair, and 203/204 or 201/202 from the pair that also feeds grid import and export; the same on App 03-07 ([docs/69](../../../69-registers-by-firmware.md)). The legs are inferred, and no Data row reads these slots. |
| IR 174, 213 | **low:** firmware trace only |
| IR 210 | **high:** EG4's page for the 12000XP shows the quick charge's time left, in seconds, and the firmware's countdown was run. That the site reads it here isn't shown |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 68 | Uart4Status | — | — | — | no | low | no |
| IR 69/70 | RunningTime | s | 1 | 0 | no | medium | no |
| IR 76 | StatusBits76 | — | — | — | no | low | no |
| IR 78 | HardwareStraps | — | — | — | no | low | no (user override: not on home; evidence alone: no, only a `trace18k.py` lead for icon VP `50AC`) |
| IR 79 | BatPackGroups | — | 1 | 0 | no | low | no |
| IR 80 | BatTypeEcho | — | — | — | no | medium | no (user override: not on home; evidence alone: no, only a `trace18k.py` lead for battery icon VP `5015`) |
| IR 114 | Pload_home | W | 1 | 0 | yes | high | yes (house W, VP `504D`) |
| IR 115-119 | SerialNumber | ASCII | — | — | yes | high | no |
| IR 139 | ReactivePower | VAr | 1 | 0 | no | low | no |
| IR 174 | SettingsSyncCount | — | — | — | no | low | no |
| IR 197-204 | PowerSlot | — | — | — | no | n/a (not served) | no |
| IR 210 | QuickChargeRemaining | — | — | — | no | n/a (not served) | no |
| IR 213 | UpdateProgress | — | — | — | no | n/a (not served) | no |
| IR 521-522 | PvControllerWord | — | — | — | no | n/a (not served) | no |
| IR 523-524 | EngineeringWord | — | — | — | no | n/a (not served) | no |
| IR 525-526 | PpvInternal | — | — | — | no | n/a (not served) | no |
| IR 527 | PoutTotal | — | — | — | no | n/a (not served) | no |
| IR 528 | PinvSigned | — | — | — | no | n/a (not served) | no |
| IR 529 | PbatSigned | — | — | — | no | n/a (not served) | no |
| IR 530 | SoutTotal | — | — | — | no | n/a (not served) | no |
| IR 530-535 | EngineeringWord | — | — | — | no | n/a (not served) | no |
| IR 532-535 | EngineeringWord | — | — | — | no | n/a (not served) | no |
| IR 536 | PoutL1_raw | — | — | — | no | n/a (not served) | no |
| IR 537 | PoutL2_raw | — | — | — | no | n/a (not served) | no |
| IR 538 | PinvL1_raw | — | — | — | no | n/a (not served) | no |
| IR 539 | PinvL2_raw | — | — | — | no | n/a (not served) | no |
| IR 540 | GridCtL1_raw | — | — | — | no | n/a (not served) | no |
| IR 541 | GridCtL2_raw | — | — | — | no | n/a (not served) | no |
| IR 542 | PgridInternal | — | — | — | no | n/a (not served) | no |
| IR 543 | VinvL1L2 | — | — | — | no | n/a (not served) | no |
| IR 544 | VinvL1N | — | — | — | no | n/a (not served) | no |
| IR 545 | VinvL2N | — | — | — | no | n/a (not served) | no |
| IR 546 | IinvL1 | — | — | — | no | n/a (not served) | no |
| IR 547 | IinvL2 | — | — | — | no | n/a (not served) | no |
| IR 548 | IoutL1 | — | — | — | no | n/a (not served) | no |
| IR 549 | IoutL2 | — | — | — | no | n/a (not served) | no |
| IR 550-551 | IpvInternal | — | — | — | no | n/a (not served) | no |
| IR 552 | IbusConverter | — | — | — | no | n/a (not served) | no |
| IR 553 | IoutL1_copy | — | — | — | no | n/a (not served) | no |
| IR 554 | VbusN | — | — | — | no | n/a (not served) | no |
| IR 555 | PgridL1_raw | — | — | — | no | n/a (not served) | no |
| IR 556 | PgridL2_raw | — | — | — | no | n/a (not served) | no |
| IR 557-563, 577-578 | EngineeringWord | — | — | — | no | n/a (not served) | no |
| IR 564-567 | BatMakerName | — | — | — | no | n/a (not served) | no |
| IR 568-576 | MeterRaw | — | — | — | no | n/a (not served) | no |
| IR 579 | PvInsulation | — | — | — | no | n/a (not served) | no |
| IR 580 | PvInsulationRaw | — | — | — | no | n/a (not served) | no |
| IR 581 | ChgCurrLimitBat | — | — | — | no | n/a (not served) | no |
| IR 582 | ExitReason1 | — | — | — | no | n/a (not served) | no |
| IR 583 | EngineeringWord | — | — | — | no | n/a (not served) | no |
| IR 584-585 | PgenPortLeg | — | — | — | no | n/a (not served) | no |
| IR 586 | OutputLoad | — | — | — | no | n/a (not served) | no |
| IR 587 | OutputLoadL1 | — | — | — | no | n/a (not served) | no |
| IR 588 | OutputLoadL2 | — | — | — | no | n/a (not served) | no |
| IR 589, 594-595, 597 | EngineeringWord | — | — | — | no | n/a (not served) | no |
| IR 590-593 | FanDuty | — | — | — | no | n/a (not served) | no |
| IR 598 | GenChargeFlags | — | — | — | no | n/a (not served) | no |
| IR 596 | — | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 170 | RelayOverrideCmd | bits | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 224 | HoldWord224 | — | 1 | 0 | no | low | read-only (0) |
| HR 225 | LCDServicePassword | — | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 229 | OfflineTimeout | — | — | — | no | n/a (not served) | — |
| HR 233 b0 | QuickChargeEnable | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 233 b1 | BatteryBackupCharge | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 234 | QuickChargeMinutes | min | 1 | 0 | no | high | Modbus 1-65535; EG4 Connect 0-65535 (0) |
| HR 236 | AbsorptionEndCurrent | % | 1 | 0 | no | low | Modbus 1-255 (1) |
| HR 241 | HoldWord241 | bool | — | — | no | low | Modbus 0-1 (1) |
| HR 242 | NeutralFaultVolt | V | 0.1 | 1 | no | low | Modbus 0-65535; kept at boot 1-65535 (300) |
| HR 255 | HoldWord255 | — | — | — | no | n/a (not served) | — |
| HR 601 | BatVoltSampleDisable | — | — | — | no | n/a (not served) | — |
| HR 603 | FreqSelfAdaptEn | — | — | — | no | n/a (not served) | — |
| HR 604 | FanSpeedManual | — | — | — | no | n/a (not served) | — |
| HR 605 | OutputPhaseOrder | — | — | — | no | n/a (not served) | — |
| HR 606 | BatWarningBuzzerEn | — | — | — | no | n/a (not served) | — |
| HR 607 | HoldWord607 | — | — | — | no | n/a (not served) | — |
| HR 608 | HoldWord608 | — | — | — | no | n/a (not served) | — |
| HR 609 | HoldWord609 | — | — | — | no | n/a (not served) | — |
| HR 610 | BMSChgTaperEn | — | — | — | no | n/a (not served) | — |
| HR 171-175 | — | — | — | — | no | n/a (not served) | — |
| HR 199-200 | — | — | — | — | no | — | — |
| HR 230-231 | — | — | — | — | no | — | — |
| HR 235 | — | — | — | — | no | — | — |
| HR 238-240 | — | — | — | — | no | — | — |
| HR 243-245 | — | — | — | — | no | — | — |
| HR 248-252 | — | — | — | — | no | — | — |

<!-- End of the generated part. -->

### IR 68, 76, 78-80, 114-119, 139 — registers the Modbus PDF leaves blank

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 68 140` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

| reg | served from | shown as |
|---|---|---|
| IR 68 | `0x20009824` | nothing |
| IR 76 | `0x20009828` | nothing |
| IR 78 | u16 `0x2000982c`, `0x20009b3f` | nothing proven |
| IR 79 | `0x2000005b`, `0x200096e4` | nothing |
| IR 80 | `0x200088ed`, `0x20007767`, `0x20007768`, `0x20007769` … | nothing proven |
| IR 114 | u32 `0x200098c0` | home page, house icon, VP `504D`, whole W |
| IR 115-119 | bytes `0x200088f0…f9`, the same RAM as HR 2-6 | 10-character text variable (VP `5146`-`514A`): `SN:` in every status bar, and `Serial number` on Settings › Device Info (p24) |
| IR 139 | u32 `0x2000983c` | nothing proven |

**IR 114 is the LCD home page's load power**, without the EPS term, which IR 170 uses while AC couple is enabled. It includes
the GEN-port power on generator input or while AC coupling is engaged. See
[IR 153-235 › Load power on the 18kPV](load-power.md#load-power-on-the-18kpv-ir-170-ir-114--static-trace).

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 68, 76, 78, 79, 139 | **low:** served, but no DWIN filler reads their RAM (`tools/dwin_vp_trace.py`, 50xx and 51xx blocks), and the 18kPV manual has nothing on them |
| IR 114 | **high:** LCD home house-icon power, VP `504D` = IR 114, emulated in every load branch; whole `W` on the [panel photo](../provenance.md#18kpv-panel-photo) + 18kPV manual p.47 (the home page shows load power). The label is an icon, not text, and the Modbus PDF row is blank |
| IR 115-119 | **high:** LCD, 10 characters + 18kPV manual p.52 (the Device Info figure shows `Serial number`; the text calls that inverter information read-only). Very high isn't reachable, because the Modbus PDF rows are blank |

### IR 69-70 — RunningTime (L/H)

- **Served from:** u32 `0x20007f9c` (`tools/reg_ram_trace.py` on FAAB-1Bxx). Its writer on this image isn't traced.
- **Shown as:** nothing. No DWIN filler reads that RAM (`tools/dwin_vp_trace.py`, both the 50xx and the 51xx settings
  blocks).

#### Why these ratings (18kPV, IR 69-70)

| field | basis |
|---|---|
| IR 69, IR 70 | **medium:** Modbus PDF + run: the counter steps with the 0.5 s energy tick, so it counts seconds. No LCD field shows it ([docs/76](../../../76-raising-confidence.md)) |

### IR 521-598 — undocumented extended input block (inventory)

The func-04 handler serves only IR 0-499 and 5000-5126. A read that starts in 500-4999 gets an exception reply (emulated
through `sub_0801c5a8`), so this whole block is absent. The 18kPV shows VbusN on its LCD (Data › Other `VbusP/VbusN`, VP `507B`), and serves the exit reasons at IR 21/22.

#### Why these ratings (18kPV, IR 521-598)

| field | basis |
|---|---|
| all | **n/a (not served):** IR 500-4999 is refused with an exception |

### HR 170-175 — unnamed HR 170 (relay-override word) + SOC-curve block (not served)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 170 176 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **HR 170:** served from `0x20009888`. Writes are acknowledged but not stored in settings. Whether they drive relays as on
  the 12000XP isn't traced. No LCD VP reads it.
- **HR 171-175:** constant 0, and every write is refused.

#### Why these ratings (18kPV, HR 170-175)

| field | basis |
|---|---|
| HR 170 | **low:** firmware trace, bit 3 run and the rest read ([docs/70](../../../70-18kpv-settings-traced.md#other-settings)). No LCD field, and the 18kPV manual has no such setting |
| HR 171-175 | **n/a (not served):** constant 0, writes refused. The 18kPV manual has no SOC-curve settings (its lead-acid settings on p.48 are absorb/float/derate voltages) |

### HR 199-200 — unnamed

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 199 256 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV, HR 199-200)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

- **Not served:** HR 199 reads 0 and refuses writes.
- **Served, but nothing names it** (`trace18k.py hr 199 256`; no VP reads it, so it stays in the `other 199-200` row and
  isn't rated): HR 200 (`0x20009b0d`).

### HR 224-255 — unknown and unnamed settings

#### Where each register lives (18kPV, HR 224-255)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 224 | `0x20009958` | — | nothing |
| HR 225 | u16 `0x200089fe` | — | nothing |
| HR 234 | `0x20008a52` | — | nothing |

- **Not served:** HR 229-231, 235, 238-240, 243 and 246-255 read 0 and refuse writes. That includes the fan bytes HR
  246/247 and the recovery thresholds HR 253/254.
- **Served, but nothing names them** (`trace18k.py hr 199 256`; no VP reads them, so they stay in the `other 224-252` row and
  aren't rated): HR 233 bits 1-15 (`0x20008a50`), 236 (`0x200089e1`), 241 (`0x20008a54`), 242 (`0x20008a56`, boot
  300), 244 (`0x20009ae3`) and 245 (`0x200099c2`).

#### Writes and side-effects (18kPV)

The gates were found by diffing the write handler's executed path for an accepted and a refused value.

- **HR 224 refuses every write.** HR 234 does too while HR 233 bit 0 is off. Setting that bit puts 60 in HR 234, and then any value is taken.

#### Why these ratings (18kPV, HR 224-255)

The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with
the same label counts as manual agreement even when the text skips it.

| field | basis |
|---|---|
| HR 224 | **low:** served, meaning unknown, writes refused |
| HR 233 b0 | **high:** EG4 Connect (18KPV) has "Enable Quick Charge" here. Also black-box (`tools/write6k.py`): setting it starts HR 234 at 60 and lets it be written, and clearing it sets HR 234 back to 0. No LCD field |
| HR 234 | **high:** EG4 Connect (18KPV) has "Quick Charge Time" here. Also black-box (`tools/write6k.py`): it can be written only while quick charge is on. It falls by 1 a minute, and at 0 quick charge ends (run on App 0x2A, `tools/regs18k2a.py quick`) |
| HR 225 | **medium:** the screen's password page compares the typed number with it. The manual is silent |
| HR 229, 246, 247, 253-255 | **n/a (not served):** constant 0, writes refused |

### IR 154-231 — unnamed and internal

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 153 186` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 174 | `0x200095b4` (flag `0x20009b2c`) | — | — |

#### What the 18kPV serves at IR 153-499

**IR 153-185 are served from the bank. IR 186-245 echo HR 186-245, and IR 246-499 read 0.** The IR serializer writes IR 0-185
only, and the func-04 handler copies the requested window out of the buffer `0x20005d58`. The **HR** serializer
(`sub_0803ab14`) fills the same buffer with HR 0-245 on every holding-register read, and an IR read doesn't overwrite words
186-245. So after any HR read, IR 186-245 return HR 186-245 (most of them settings), until the next HR read refreshes them.
Before the first HR read they read 0. Words 246-499 are written by nothing and read 0. See
[docs/31 Q34](../../../31-factory-quirks.md).

**Emulated:** HR 186's RAM (`0x20008998`) seeded with `0xBEEF`; IR 186 read 0 before the HR bank ran and `0xBEEF` after it, and
still after an IR 0-1 read (`tools/hist_inject.py 18kpv`).

#### Why these ratings (18kPV, IR 154-231)

| field | basis |
|---|---|
| IR 174 | **low:** no LCD field |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 68 | Uart4Status | — | — | — | no | low | no |
| IR 69/70 | RunningTime | s | 1 | 0 | no | medium | no |
| IR 76 | StatusBits76 | — | — | — | no | low | no |
| IR 78 | HardwareStraps | — | — | — | no | n/a (not served) | no |
| IR 79 | BatPackGroups | — | 1 | 0 | no | low | no |
| IR 80 | BatTypeEcho | — | — | — | no | low | no |
| IR 114 | Pload_home | — | — | — | no | n/a (not served) | no |
| IR 115-119 | SerialNumber | ASCII | — | — | no | high | yes (manual only, untraced: p.37 LCD area 1, serial number) |
| IR 139 | ReactivePower | — | — | — | no | n/a (not served) | no |
| IR 174 | StatusBits174 | — | — | — | no | low | no |
| IR 197-204 | PowerSlot | W | 1 | 0 | no | low | no |
| IR 210 | QuickChargeRemaining | s | 1 | 0 | no | high | no |
| IR 213 | UpdateProgress | bits | — | — | no | low | no |
| IR 521-522 | PvControllerWord | — | — | — | no | low | no |
| IR 523 | PvControllerWord | — | — | — | no | low | no |
| IR 524 | PvControllerWord | — | — | — | no | low | no |
| IR 525-526 | PpvInternal | W | 1 | 0 | no | low | no |
| IR 527 | PoutTotal | W | 1 | 0 | no | low | no |
| IR 528 | PinvSigned | W | 1 | 0 | no | low | no |
| IR 529 | PbatSigned | W | 1 | 0 | no | low | no |
| IR 530-535 | EngineeringWord | — | — | — | no | low | no |
| IR 536 | PoutL1_raw | W | 1 | 0 | no | low | no |
| IR 537 | PoutL2_raw | W | 1 | 0 | no | low | no |
| IR 538 | PinvL1_raw | W | 1 | 0 | no | low | no |
| IR 539 | PinvL2_raw | W | 1 | 0 | no | low | no |
| IR 540 | GridCtL1_raw | — | — | — | no | low | no |
| IR 541 | GridCtL2_raw | — | — | — | no | low | no |
| IR 542 | EngineeringWord | — | — | — | no | low | no |
| IR 543 | VinvL1L2 | V | 0.1 | 1 | no | low | no |
| IR 544 | VinvL1N | V | 0.1 | 1 | no | low | no |
| IR 545 | VinvL2N | V | 0.1 | 1 | no | low | no |
| IR 546 | IinvL1 | A | 0.1 | 1 | no | low | no |
| IR 547 | IinvL2 | A | 0.1 | 1 | no | low | no |
| IR 548 | IoutL1 | A | 0.1 | 1 | no | low | no |
| IR 549 | IoutL2 | A | 0.1 | 1 | no | low | no |
| IR 550-551 | IpvInternal | — | — | — | no | low | no |
| IR 552 | IbusConverter | — | — | — | no | low | no |
| IR 553 | IoutL1_copy | A | 0.1 | 1 | no | low | no |
| IR 554 | VbusN | V | 0.1 | 1 | no | high | no |
| IR 555-556, 558-563 | EngineeringWord | — | — | — | no | low | no |
| IR 557-563, 577-578 | EngineeringWord | — | — | — | no | n/a (not served) | no |
| IR 564-567 | BatMakerName | ASCII | — | — | no | medium | no |
| IR 568-576 | MeterRaw | — | — | — | no | low | no |
| IR 577-578 | PvControllerWord | — | — | — | no | low | no |
| IR 579 | PvInsulation | — | — | — | no | low | no |
| IR 580 | PvInsulationRaw | — | — | — | no | low | no |
| IR 581, 584-587, 589 | EngineeringWord | — | — | — | no | low | no |
| IR 582 | HardwareVariant | — | 1 | 0 | no | low | no |
| IR 583 | GenChargeFlags | bits | — | — | no | low | no |
| IR 588 | PvControllerWord | — | — | — | no | low | no |
| IR 589, 594-595, 597 | EngineeringWord | — | — | — | no | n/a (not served) | no |
| IR 590-593 | FanDuty | — | — | — | no | n/a (not served) | no |
| IR 598 | GenChargeFlags | — | — | — | no | n/a (not served) | no |
| IR 596 | — | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 170 | RelayOverrideCmd | bits | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 224 | HoldWord224 | — | 1 | 0 | no | n/a (unused) | read-only (0) |
| HR 225 | HoldWord225 | — | 1 | 0 | no | n/a (unused) | Modbus 0-65535 (0) |
| HR 229 | OfflineTimeout | h | 0.1 | 1 | no | low | Modbus 1-65535 (360) |
| HR 233 b0 | QuickChargeEnable | — | — | — | no | n/a (not served) | — |
| HR 233 b1 | BatteryBackupCharge | — | — | — | no | n/a (not served) | — |
| HR 234 | QuickChargeMinutes | min | 1 | 0 | no | high | Modbus 0-65535 (0) |
| HR 236 | AbsorptionEndCurrent | — | — | — | no | n/a (not served) | — |
| HR 241 | HoldWord241 | — | — | — | no | n/a (not served) | — |
| HR 242 | NeutralFaultVolt | — | — | — | no | n/a (not served) | — |
| HR 255 | HoldWord255 | — | 1 | 0 | no | n/a (unused) | read-only (0) |
| HR 601 | BatVoltSampleDisable | — | — | — | no | low | Modbus 0-2; Monitor Center 0-2 (0) |
| HR 603 | FreqSelfAdaptEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 604 | FanSpeedManual | % | 1 | 0 | no | low | Modbus 0-100 (0) |
| HR 605 | OutputPhaseOrder | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 606 | BatWarningBuzzerEn | bool | — | — | no | low | Modbus 0-255 (0) |
| HR 607 | HoldWord607 | — | — | — | no | n/a (not served) | — |
| HR 608 | HoldWord608 | — | — | — | no | n/a (not served) | — |
| HR 609 | HoldWord609 | — | — | — | no | n/a (not served) | — |
| HR 610 | BMSChgTaperEn | — | — | — | no | n/a (not served) | — |
| HR 171-175 | — | — | — | — | no | n/a (not served) | — |
| HR 199-200 | — | — | — | — | no | n/a (not served) | — |
| HR 230-231 | — | — | — | — | no | n/a (not served) | — |
| HR 235 | — | — | — | — | no | n/a (not served) | — |
| HR 238-240 | — | — | — | — | no | n/a (not served) | — |
| HR 243-245 | — | — | — | — | no | n/a (not served) | — |
| HR 248-252 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 68, 76, 78-80, 114-119, 139 — registers the Modbus PDF leaves blank

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

#### Where each register lives (6000XP)

| reg | served from | shown as |
|---|---|---|
| IR 68 | u16 `0x20007374` raw | nothing |
| IR 76 | u16 `0x20007376` raw | nothing |
| IR 79 | u16 `0x20007308` raw | nothing |
| IR 80 | u16 `0x2000705e` raw | nothing |
| IR 115-119 | bytes `0x200063ad`…`0x200063b6`, the same RAM as HR 2-6 | `Sn-` on the home screen's area 1 information page (Up/Down) |
| IR 78, 114, 139 | constant 0 (no RAM read) | nothing |

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 68, 76, 79, 80 | **low:** served, but the Modbus PDF rows are blank and the 6000XP manual is silent |
| IR 78, 114, 139 | **n/a (not served):** constant 0 |
| IR 115-119 | **high:** seeded LCD trace (`tools/seg6k.py`) + 6000XP manual p.37 (LCD area 1 cycles the inverter serial number). Not marked traced, because the Modbus PDF leaves the rows unnamed |

### IR 69-70 — RunningTime (L/H)

#### Where each register lives (6000XP, IR 69-70)

| reg | field | served from | 6000XP manual |
|---|---|---|---|
| IR 69 | RunningTime L | u32 `0x200064b2` low half | silent |
| IR 70 | RunningTime H | u32 `0x200064b2` high half | silent |

Neither is shown on the emulated segment LCD (`tools/seg6k.py`).

#### Why these ratings (6000XP, IR 69-70)

| field | basis |
|---|---|
| IR 69, IR 70 | **medium:** ARM-parity rule A, kind 3, which carries over the 12000XP's rating ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). The same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 70 (`tools/parity6k.py energy`). The Modbus PDF is the only document that names it |

### IR 521-598 — undocumented extended input block (inventory)

#### Where each register lives (6000XP, IR 521-598)

| reg | served from |
|---|---|
| IR 554 | u16 `0x20006a8a` raw |
| IR 582 | byte `0x20007025` raw |
| IR 568-576 | `0x20006fa0`…`0x20006fc0` (9 addresses, all live) |
| all other IR 521-598 | `0x20006a8c`…`0x2000746a` (59 addresses; 57 of 67 registers live) |

None of these is shown on the emulated segment LCD (`tools/seg6k.py`), and the 6000XP manual is silent on all of them.

#### Why these ratings (6000XP, IR 521-598)

| field | basis |
|---|---|
| IR 554 | **high:** ARM-parity rule A, kind 1. Both `0x49` tag parsers store it from tag 1 `+0x27` (BE16) and both getters apply the same transform (`tools/tag49_map.py`), so the 12000XP's rating carries over ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). The 6000XP manual is silent |
| IR 582, IR 568-576, all other IR 521-598 | **low:** firmware trace only; no document names them on this model |

### HR 170-175 — unnamed HR 170 (relay-override word) + SOC-curve block (not served)

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

- **HR 170:** served from u16 `0x20007378` raw. Writes accept any word (`tools/write6k.py`). It works as on the 12000XP ([docs/76](../../../76-raising-confidence.md)).
- **HR 171-175:** constant 0, no RAM read.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`).

#### Why these ratings (6000XP, HR 170-175)

| field | basis |
|---|---|
| HR 170 | **low:** served, but the Modbus PDF's row is blank and the 6000XP manual is silent |
| HR 171-175 | **n/a (not served):** constant 0 |

### HR 199-200 — unnamed

#### Where each register lives (6000XP, HR 199-200)

**Not served** (constant 0, no RAM read): HR 202, 203, 205-212, 218, 219 and the other 199-200.

### HR 224-255 — unknown and unnamed settings

#### Where each register lives (6000XP, HR 224-255)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 224 | u16 `0x20006b3e` raw | silent |
| HR 225 | u16 `0x200063d5` raw | silent |
| HR 229 | u16 `0x20006430` raw | silent |
| HR 234 | u16 `0x20006bc8` raw | silent |
| HR 255 | byte `0x20006bdd` raw | silent |

**Not served** (constant 0, no RAM read): HR 232, 246, 247 and the other 224-252.

**Writes** (`tools/write6k.py`; the accepted ranges are in the table, and HR 229, 237 and 254 were seen to answer anything else with
exception 3, illegal value):

- **HR 224 and HR 255 refuse every write** (exception 3).

#### Why these ratings (6000XP, HR 224-255)

| field | basis |
|---|---|
| HR 224, HR 255 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): every write is refused ([docs/76](../../../76-raising-confidence.md)) |
| HR 229 | **low:** as on the 12000XP; the same code in every App from `0x0A` to `0x15` ([docs/76](../../../76-raising-confidence.md)) |
| HR 234 | **high for now, waiting for a decision** ([docs/77](../../../77-write-test-and-rating-audit.md)): what it does was run on this image. No document for this model names it |
| HR 225 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12) on ccaa-xx12xx: no ARM reader besides the getter and writer, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control) |

### IR 154-231 — unnamed and internal

#### Where the data comes from (6000XP)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| IR 174 | — | u16 `0x20006b3c` raw | silent |
| IR 197-204 | — | `0x20006b74`…`0x20006b90` (8 addresses) (all registers live) | silent |
| IR 210 | — | u16 `0x20006bc8` (probe `0x1234` → `0x4430`) | silent |
| IR 213 | — | u16 `0x20005f4a` raw | silent |

#### Why these ratings (6000XP, IR 154-231)

*Rule A* is the [ARM-parity lift rule](../provenance.md#6000xp-lift-rules-owner-decision-2026-12): the same DSP frames through both images.

| field | basis |
|---|---|
| IR 174, 197-204, 213 | **low:** served, but the 6000XP manual is silent and no LCD field shows them |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 68 | Uart4Status | — | — | — | no | low | no |
| IR 69/70 | RunningTime | s | 1 | 0 | no | medium | no |
| IR 76 | StatusBits76 | — | — | — | no | low | no |
| IR 78 | HardwareStraps | — | — | — | no | low | no |
| IR 79 | BatPackGroups | — | 1 | 0 | no | low | no |
| IR 80 | BatTypeEcho | — | — | — | no | low | no |
| IR 114 | Pload_home | W | 1 | 0 | no | low | no |
| IR 115-119 | SerialNumber | ASCII | — | — | no | low | no |
| IR 139 | ReactivePower | var | 1 | 0 | no | low | no |
| IR 174 | DspSettingsFail | — | — | — | no | low | no |
| IR 197-204 | PowerSlot | — | — | — | no | n/a (not served) | no |
| IR 210 | QuickChargeRemaining | — | — | — | no | n/a (unused) | no |
| IR 213 | UpdateProgress | — | — | — | no | n/a (not served) | no |
| IR 521-522 | PvControllerWord | — | — | — | no | — | no |
| IR 523-524 | EngineeringWord | — | — | — | no | — | no |
| IR 525-526 | PpvInternal | — | — | — | no | — | no |
| IR 527 | PoutTotal | — | — | — | no | — | no |
| IR 528 | PinvSigned | — | — | — | no | — | no |
| IR 529 | PbatSigned | — | — | — | no | — | no |
| IR 530 | SoutTotal | — | — | — | no | — | no |
| IR 530-535 | EngineeringWord | — | — | — | no | — | no |
| IR 532-535 | EngineeringWord | — | — | — | no | — | no |
| IR 536 | PoutL1_raw | — | — | — | no | — | no |
| IR 537 | PoutL2_raw | — | — | — | no | — | no |
| IR 538 | PinvL1_raw | — | — | — | no | — | no |
| IR 539 | PinvL2_raw | — | — | — | no | — | no |
| IR 540 | GridCtL1_raw | — | — | — | no | — | no |
| IR 541 | GridCtL2_raw | — | — | — | no | — | no |
| IR 542 | PgridInternal | — | — | — | no | — | no |
| IR 543 | VinvL1L2 | — | — | — | no | — | no |
| IR 544 | VinvL1N | — | — | — | no | — | no |
| IR 545 | VinvL2N | — | — | — | no | — | no |
| IR 546 | IinvL1 | — | — | — | no | — | no |
| IR 547 | IinvL2 | — | — | — | no | — | no |
| IR 548 | IoutL1 | — | — | — | no | — | no |
| IR 549 | IoutL2 | — | — | — | no | — | no |
| IR 550-551 | IpvInternal | — | — | — | no | — | no |
| IR 552 | IbusConverter | — | — | — | no | — | no |
| IR 553 | IoutL1_copy | — | — | — | no | — | no |
| IR 554 | VbusN | — | — | — | no | n/a (not served) | no |
| IR 555 | PgridL1_raw | — | — | — | no | — | no |
| IR 556 | PgridL2_raw | — | — | — | no | — | no |
| IR 557-563, 577-578 | EngineeringWord | — | — | — | no | — | no |
| IR 564-567 | BatMakerName | — | — | — | no | — | no |
| IR 568-576 | MeterRaw | — | — | — | no | n/a (not served) | no |
| IR 579 | PvInsulation | — | — | — | no | — | no |
| IR 580 | PvInsulationRaw | — | — | — | no | — | no |
| IR 581 | ChgCurrLimitBat | — | — | — | no | — | no |
| IR 582 | ExitReason1 | — | — | — | no | n/a (not served) | no |
| IR 583 | EngineeringWord | — | — | — | no | — | no |
| IR 584-585 | PgenPortLeg | — | — | — | no | — | no |
| IR 586 | OutputLoad | — | — | — | no | — | no |
| IR 587 | OutputLoadL1 | — | — | — | no | — | no |
| IR 588 | OutputLoadL2 | — | — | — | no | — | no |
| IR 589, 594-595, 597 | EngineeringWord | — | — | — | no | — | no |
| IR 590-593 | FanDuty | — | — | — | no | — | no |
| IR 598 | GenChargeFlags | — | — | — | no | — | no |
| IR 596 | — | — | — | — | no | — | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 170 | RelayOverrideCmd | bits | 1 | 0 | no | low | read-only (0) |
| HR 224 | HoldWord224 | — | — | — | no | low | read-only (0) |
| HR 225 | HoldWord225 | — | — | — | no | n/a (unused) | Modbus 0-65535 (0) |
| HR 229 | OfflineTimeout | — | — | — | no | n/a (not served) | — |
| HR 233 b0 | QuickChargeEnable | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 234 | QuickChargeMinutes | min | 1 | 0 | no | high | Modbus 1-65535; EG4 Connect 0-65535 (0) |
| HR 236 | AbsorptionEndCurrent | — | — | — | no | — | — |
| HR 241 | HoldWord241 | — | — | — | no | — | — |
| HR 242 | NeutralFaultVolt | — | — | — | no | — | — |
| HR 255 | HoldWord255 | — | — | — | no | n/a (not served) | — |
| HR 601 | BatVoltSampleDisable | — | — | — | no | — | — |
| HR 603 | FreqSelfAdaptEn | — | — | — | no | — | — |
| HR 604 | FanSpeedManual | — | — | — | no | — | — |
| HR 605 | OutputPhaseOrder | — | — | — | no | — | — |
| HR 606 | BatWarningBuzzerEn | — | — | — | no | — | — |
| HR 607 | HoldWord607 | — | — | — | no | — | — |
| HR 608 | HoldWord608 | — | — | — | no | — | — |
| HR 609 | HoldWord609 | — | — | — | no | — | — |
| HR 610 | BMSChgTaperEn | — | — | — | no | — | — |
| HR 171-175 | — | — | — | — | no | n/a (not served) | — |
| HR 199-200 | — | — | — | — | no | — | — |
| HR 230-231 | — | — | — | — | no | — | — |
| HR 235 | — | — | — | — | no | — | — |
| HR 238-240 | — | — | — | — | no | — | — |
| HR 243-245 | — | — | — | — | no | — | — |
| HR 248-252 | — | — | — | — | no | — | — |

<!-- End of the generated part. -->

### IR 68, 76, 78-80, 114-119, 139 — registers the Modbus PDF leaves blank

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 68 | `0x2000e9e6` u16 |
| IR 76 | `0x2000e9e8` u16 |
| IR 78 | `0x2000e9ea` u16 |
| IR 79 | `0x200000f0` u8, `0x2000ea8e` u8 |
| IR 80 | `0x2000d571` u8, `0x2000c2eb` u8, `0x2000c2ec` u8, `0x2000c2ed` u8 … |
| IR 114 | `0x2000e8b8` u32 ÷ 10 |
| IR 115-119 | `0x2000d574` u8, `0x2000d575` u8; `0x2000d576` u8, `0x2000d577` u8; `0x2000d578` u8, `0x2000d579` u8; `0x2000d57a` u8, `0x2000d57b` u8; `0x2000d57c` u8, `0x2000d57d` u8 |
| IR 139 | `0x2000e7fc` u32 ÷ 10 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 68, IR 76 | **low:** firmware only (📖): flag words, with bits for battery updates and CAN among them. Not decoded |
| IR 78 | **low:** firmware only (📖): hardware version straps, read from DSP pins (bits 0-1, 3-4, 6-8) and one ARM analog input (bits 12-14) |
| IR 79 | **low:** firmware only (📖): low byte = battery groups on CAN, the highest battery number ÷ 3 rounded up; bit 8 is a flag |
| IR 80 | **low:** battery type and brand bits of HR 0, by firmware trace + battery firmware ([docs/76](../../../76-raising-confidence.md)) |
| IR 114 | **low:** firmware only (📖): load power worked out from inverter, rectifier, grid and generator-port power, never below 0. With two or more units it is the system total divided by the number of units. No XR 60 document names it |
| IR 115-119 | **low:** proven to be the same RAM as HR 2-6, whose own rating is low |
| IR 139 | **low:** not named by the Modbus PDF. Seeding 4000 W with a second power word of 5000 gives 3000, so it is √(S² − P²), a reactive power |

### IR 69-70 — RunningTime (L/H)

#### Where each register lives (XR 60, IR 69-70)

| reg | served from |
|---|---|
| IR 69 | `0x2000cc20` u32 |
| IR 70 | `0x2000cc20` u32 |

#### Why these ratings (XR 60, IR 69-70)

| field | basis |
|---|---|
| IR 69, IR 70 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): one 32-bit counter that adds 1 every two half-second ticks. Unlike the 12000XP it counts in every state tried, standby and fault included |

### IR 521-598 — undocumented extended input block (inventory)

#### Where each register lives (XR 60, IR 521-598)

| reg | served from |
|---|---|
| IR 554 | exception |
| IR 582 | exception |
| IR 568-576 | exception |

#### Why these ratings (XR 60, IR 521-598)

| field | basis |
|---|---|
| IR 554, IR 582, IR 568-576 | **n/a (not served):** the register is refused with an exception |
| all other IR 521-598 | not assessed: outside the factory register range |

### HR 170-175 — unnamed HR 170 (relay-override word) + SOC-curve block (not served)

#### Where each register lives (XR 60, HR 170-175)

| reg | served from |
|---|---|
| HR 170 | `0x2000ea32` u16 |
| HR 171 | constant 0 |
| HR 172 | constant 0 |
| HR 173 | constant 0 |
| HR 174 | constant 0 |
| HR 175 | constant 0 |

#### Why these ratings (XR 60, HR 170-175)

| field | basis |
|---|---|
| HR 170 | **low:** the Modbus PDF does not name it; its use is not traced |
| HR 171 to HR 175 | **n/a (not served):** the register answers a constant and reads no RAM |

### HR 199-200 — unnamed

#### Why these ratings (XR 60, HR 199-200)

| field | basis |
|---|---|
| HR 199-200 | not assessed: outside the factory register range |

### HR 224-255 — unknown and unnamed settings

#### Where each register lives (XR 60, HR 224-255)

| reg | served from |
|---|---|
| HR 224 | `0x2000e942` u16 |
| HR 225 | `0x2000d682` u16 |
| HR 229 | constant 0 |
| HR 234 | `0x2000d6d6` u16 |
| HR 255 | constant 0 |

#### Why these ratings (XR 60, HR 224-255)

| field | basis |
|---|---|
| HR 225 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): only the settings code reads it, and it is in no DSP frame ([docs/76](../../../76-raising-confidence.md)) |
| HR 224 | **low:** served, but the meaning is not traced |
| HR 229 | **n/a (not served):** the register answers a constant and reads no RAM |
| HR 233 b0 | **high:** EG4 Connect (XR 60) has "Enable Quick Charge" here. Also black-box (`tools/write6k.py`): setting it starts HR 234 at 60 and lets it be written, and clearing it sets HR 234 back to 0. The AC-charge and forced-discharge routines read the register (📖), but we haven't shown a charge starting |
| HR 234 | **high:** EG4 Connect (XR 60) has "Quick Charge Time" here. Also black-box (`tools/write6k.py`): it can be written only while quick charge is on. It falls by 1 every 3000 passes of the AC-charge routine, a minute as on the 18kPV, and at 0 quick charge ends (run on App 0x07) |
| HR 255 | **n/a (not served):** the register answers a constant and reads no RAM |
| other 224-252 | not assessed: outside the factory register range |

### IR 154-231 — unnamed and internal

#### Where each register lives (XR 60, IR 154-231)

| reg | served from |
|---|---|
| IR 174 | `0x2000eb9f` u8, `0x2000e57c` u16 |
| IR 197-204 | constant 0 |
| IR 210 | `0x2000ea48` u16 |
| IR 213 | constant 0 |

#### Why these ratings (XR 60, IR 154-231)

| field | basis |
|---|---|
| IR 174 | **low:** firmware only (📖): counts how often the ARM gave up after sending its settings to the DSP 8 times without a match. In a debug view (`0x2000eb9f` = 1) it shows something else |
| IR 210 | **low:** always 0: nothing in the image writes its word (📖) |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 170 | RelayOverrideCmd | bits | — | — | no | low | Modbus 0-65535 (0) |
| HR 601 | BatVoltSampleDisable | — | — | — | no | n/a (not served) | — |
| HR 603 | FreqSelfAdaptEn | — | — | — | no | n/a (not served) | — |
| HR 604 | FanSpeedManual | — | — | — | no | n/a (not served) | — |
| HR 605 | OutputPhaseOrder | — | — | — | no | n/a (not served) | — |
| HR 606 | BatWarningBuzzerEn | — | — | — | no | n/a (not served) | — |
| HR 607 | HoldWord607 | — | — | — | no | n/a (not served) | — |
| HR 608 | HoldWord608 | — | — | — | no | n/a (not served) | — |
| HR 609 | HoldWord609 | — | — | — | no | n/a (not served) | — |
| HR 610 | BMSChgTaperEn | — | — | — | no | n/a (not served) | — |
| HR 171-175 | — | — | — | — | no | n/a (not served) | — |
| HR 199-200 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 170-175 — unnamed HR 170 (relay-override word) + SOC-curve block (not served)

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **Factory test only.** While [HR 18](gridboss-service.md) is not 0, bit 0 selects the grid and bit 1 the generator as the source, and other bits override relays. Otherwise the word is ignored. Don't publish it.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 170 | **low:** the source choice was run in emulation, the relay bits are read from the code, and no document describes it |
| the rest | **n/a (not served):** the settings serializer never fills this number in |

### HR 199-200 — unnamed

#### Why these ratings (GridBOSS, HR 199-200)

| field | basis |
|---|---|
| HR 203, HR 205 | **low:** the effect was run in emulation, but the names come from the 18kPV screen. The Modbus PDF and the GridBOSS manual don't have them, and the site's GridBOSS page doesn't offer them |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### IR 68, 76, 78-80, 114-119, 139 — registers the Modbus PDF leaves blank

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 68, 76, 78, 79, 80, 139 | Modbus PDF p.10, p.12 | — (blank rows) | no name, unit or description |
|  | others | — | silent (no HMI/LCD field on any model; no EG4 or Lux manual entry; no Monitor Center item) |
| IR 114 Pload_home (ours) | Modbus PDF p.11 | — (blank row) | no name |
|  | 18kPV LCD | no text label: home-page house icon, power VP `504D` | whole W |
|  | 18kPV manual p.47 | home-page description | the home page shows the load's power |
| IR 115-119 SN mirror | Modbus PDF p.11 | — (blank rows; the SN is named only at HR 2-6, p.13) | no name |
|  | 12000XP HMI | `SN:` Settings › Basic | 10 characters, same bytes as HR 2-6 |
|  | 12000XP manual p.59 | `SN:` (Basic tab, Fig 14.29) | the inverter serial number |
|  | 18kPV LCD | `SN:` status bar; Device Info `Serial number` | 10 characters, same RAM as HR 2-6 |
|  | 18kPV manual p.52 | Device Info figure | the serial number |
|  | 6000XP LCD | `Sn-` home screen, area 1 information page | the HR 2-6 bytes as the serial number |
|  | 6000XP manual p.37 | `Inverter Serial Number` (LCD area 1, General Information) | one of the items area 1 cycles through |
|  | Monitor Center Overview p.6-7, p.16 | `Serial Number` (Event History header; Devices page) | inverters are listed and identified by serial number |

| field | our description vs the Monitor Center |
|---|---|
| IR 115-119 | agrees (it names the serial number only) |

The Monitor Center is silent on: IR 68, IR 76, IR 78, IR 79, IR 80, IR 114 Pload_home (ours), IR 139.

#### Trace evidence (12000XP)

- **Modbus end:** `sub_0801deec` case 68 `ldrh [0x2000da68]`; case 76 `[0x2000da6a]`;
  case 79 `[0x2000da04]`; case 80 `[0x2000d70c+0x1a]`; cases 115-119 combine byte pairs
  `0x2000c85d/5e … c865/66` exactly as the HR getter does for HR 2-6
  (`tools/reg_ram_trace.py ir 0 160` vs `… hr 0 256`). Cases 78, 114, 139 read no RAM.
- **IR 80 writer:** `fn_FreedWON` `0x08035af0-0x08035b22`: `bfi` HR0>>10 (5 bits) at
  bit 2, HR0>>8 (2 bits) at bit 0, `[0x2000db11]` (2 bits) at bit 8, constant 1 at
  bit 10.
- **IR 79 writer:** `sub_08022bc8` `0x08022c5e-0x08022c96`: if `[0x2000db28] < 4` low
  byte = 1, else `([0x2000db28] >> 2) + 1`; then `|= 0x100`.
- **IR 115-119 render and read:** seeded `0x2000c85d..c866 = "AB12345678"`. Settings › Basic (keys `PA11,PC9,PA11,PC9`) showed `SN: AB12345678`, and the IR getter, called with the same seed, returned IR 115-119 = `0x4241 0x3231 0x3433 0x3635 0x3837` (`AB`, `12`, `34`, `56`, `78`, low byte first).
- No render or black-box test for the others (IR 68, 76, 79, 80). None appears on a Data row (`tools/hmi_data_trace.py`), and the 12000XP manual doesn't describe them.

### IR 69-70 — RunningTime (L/H)

#### Labels by source (IR 69-70)

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 69-70 RunningTime | Modbus PDF p.10 | `RunningTime L` / `RunningTime H` | run time, in seconds, as a low/high word pair |
|  | others | — | silent (no HMI/LCD field on any model; no EG4 or Lux manual entry; the Monitor Center Overview's `GEN Runtime` p.7 is the generator's run time, not this counter) |

The Monitor Center is silent on: IR 69 RunningTime L, IR 70 RunningTime H.

#### Trace evidence (12000XP, IR 69-70)

- **Modbus end:** IR getter `sub_0801deec` cases 69/70 both read the u32 at `0x2000c962` (`0x2000c95c+6`): IR 69 = low half, IR 70 = high half (probe `0x00001234` → IR 69 `0x1234`, IR 70 `0x0000`).
- **Writer:** periodic task `sub_080365b0` — when `IR_STATE` (`0x2000d184`) ≥ 3, a divide-by-2 prescaler (`0x2000dbcd`) increments `0x2000c962` (and a companion u32 at `0x2000c96a`) every second call. So the counter does not run in Standby (0), Fault (1) or Programming (2). The 1 s step relies on that task's period (2 Hz), which the existing T07 test pins rather than this static read.
- **Clear:** `sub_08013590` zeroes `0x2000c962` together with the energy totals — the HR 11 energy/run-time reset.
- **All users of the counter:** `tools/ramxref.py 0x2000c962` finds only the IR getter, the writer `sub_080365b0` and the clear `sub_08013590`.

#### Names and terminology

Only the Modbus PDF names this field. The state comparison is numeric (`State ≥ 3`), so every operating mode ≥ `0x04` counts:
"running time" means time in any non-standby, non-fault mode, not grid-connected time.

### IR 521-598 — undocumented extended input block (inventory)

#### Labels by source (IR 521-598)

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 554 VbusN | 12000XP HMI | `VbusN:` Data › Other (row after `VbusP`) | 0.1 V reading |
|  | 12000XP manual p.51 | `VbusN` (Other tab, Fig 14.13) | the negative BUS voltage |
|  | 18kPV LCD Menu Map p.15 | `VbusP/VbusN` | positive / negative half of BUS1 (an 18kPV LCD row; the 18kPV doesn't serve IR 554) |
|  | Lux SNA-US 12K manual p.30 (12000XP) | Other page text | negative BUS voltage, label not printed |
|  | others | — | silent (not in the Modbus PDF; the Monitor Center Overview's Chart glossary p.12 lists `vBus1`, `vBus2` and `vBusP` but no negative-bus entry) |
| IR 582 ExitReason1 | 12000XP HMI | `ExitReason1:` Data › Other | shown as 32-bit hex |
|  | 12000XP manual p.51 | `ExitReason1` (Other tab) | engineering debug value, blank unless something is wrong |
|  | 18kPV LCD Menu Map p.15 | `ExitReason1/2` | manufacturer debug data; says the monitoring software calls them `Vepss` / `Vepst` (an 18kPV LCD row; the 18kPV serves its exit reasons at IR 21/22) |
|  | others | — | silent (not in the Modbus PDF; nothing in the Monitor Center Overview) |
| IR 568-576 | others | — | silent (no document or screen names them) |
| all other IR 521-598 | others | — | silent (no document or screen names them) |

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: IR 554 VbusN, IR 582 ExitReason1, IR 568-576, all other IR 521-598.

#### Per-register map (12000XP)

| reg | RAM (07 image) | transform | what it is (evidence) |
|---|---|---|---|
| IR 521, 522 | `0x2000bb7a`, `bb7c` | raw | next to ExitReason1/2 (`bb68`/`bb6a`) — *debug words* |
| IR 523 | bank`+0xcc` (`0x2000cf28`) | raw | USART2 bank word |
| IR 525-529 | bank`+0x94, +0x98, +0x64, +0x70, +0x18` | u32 ÷10 | USART2 bank 32-bit values (likely 0.1 W powers → W) |
| IR 530, 531 | bank`+0x9c, +0x9e` | raw | USART2 bank words |
| IR 532 | `0x2000db4a` | byte | ARM flag byte |
| IR 533/534 | bank`+0xc0` | u32 high / low word | USART2 bank 32-bit value |
| IR 535 | bank`+0xc6` | raw | USART2 bank word |
| IR 536-539, 542 | bank`+0x68, +0x6c, +0x74, +0x78, +0x7c` | u32 ÷10 | USART2 bank 32-bit values |
| IR 540, 541 | bank`+0x40, +0x42` | raw | USART2 bank words |
| IR 543 | bank`+0x2a` | raw | USART2 bank word |
| IR 544-549 | bank`+0x3c, +0x3e, +0x34, +0x36, +0x38, +0x3a` | raw | three L1N/L2N pairs of the split-phase (tag `0x0b`) record — see [`grid`](grid.md) |
| IR 550, 551 | bank`+0x50, +0x52` | raw | USART2 bank words (after Vpv1/2 at `+0x4c/+0x4e`; PV3-like slots?) |
| IR 552 | bank`+0x16` | raw | USART2 bank word |
| IR 553 | bank`+0x26` | raw | USART2 bank word |
| **IR 554** | bank`+0x14` (`0x2000ce70`) | raw | **VbusN** — Data › Other `VbusN:` reads the same RAM (fmt 0 = 0.1 V) |
| IR 555, 556 | bank`+0x80, +0x84` | u32 ÷10 | USART2 bank 32-bit values |
| IR 557 | `0x2000c53d` | byte | BMS byte next to the SOH the HMI shows (`0x2000c53c`) |
| IR 558-562 | `0x2000d716..d71e` | raw | BMS/CAN struct words between IR 89 (`d714`) and IR 96 (`d722`) |
| IR 563 | `0x2000db22` | byte | ARM flag byte |
| IR 564-567 | `0x2000d868..d86f` | byte pairs, high byte = odd address | the battery maker's name, 8 ASCII characters from CAN `0x35E` or `0x320` |
| IR 568-576 | `0x2000d5cc..d5ec` | u32 (low word) | the **UART4 meter** response block (9 × 32-bit values; cleared by the UART4 supervisor together with the AFCI block — see [`arc-fault`](arc-fault.md)) |
| IR 577, 578 | — | constants **27** and 0 | constant (version/ID?) |
| IR 579, 580 | bank`+0x58, +0x56` | raw | USART2 bank words |
| IR 581 | bank`+0xb0` | raw | USART2 bank word |
| **IR 582** | `0x2000bb68` | raw | **ExitReason1** — Data › Other `ExitReason1:` reads the same RAM (ExitReason2 = IR 22) |
| IR 583-585 | bank`+0x88, +0x8c, +0x90` | u32 ÷10 | USART2 bank 32-bit values. **IR 583** = the signed Smart Load port power ÷10 → W (s16; inbound negative). Read back: bank −55550 → `0xEA4D` = −5555 ([ac-couple-smart-load](ac-couple-smart-load.md#smart-load-port-controllers-vs-the-manual-dynamic-test)) |
| IR 586-588 | bank`+0xa4, +0xa6, +0xa8` | raw | USART2 bank words |
| IR 589 | `0x2000d18e` | byte | three hardware strap inputs, read at boot by `sub_08012848` |
| IR 590-593 | `0x2000d6f0, d6f4, d6fc, d700` | u32, transformed (probe `→ 0x001a`) | fan duty in %, set by `sub_08017d24` |
| IR 594-596 | bank`+0xe2, +0xe0, +0xe1` | byte | bytes beside the parallel role/phase/num/addr bytes (`+0xdc..+0xdf`) |
| IR 597 | `0x2000d810` | byte | ARM-local warning/status byte (`0x2000d808+8`). **Bit 2** = Smart Load port engaged (Smart Load or AC Couple; `sub_0801ae14`), forwarded as byte `+0x13` of the DSP config push. Read back `0x07` while engaged, `0x03` when not |
| IR 598 | `0x2000d9ca` | raw | generator charging flags: bit 2 emergency charge, bit 3 generator charging wanted ([docs/71](../../../71-xp-status-words.md)); also the second RAM read of IR 14 |

- **"bank"** is the USART2 bank `0x2000ce5c`, filled from [the DSP's frame](../../../71-xp-status-words.md) ([`docs/33`](../../../33-usart2-telemetry-bank.md)). That doc's §2 "parsed
  but not mapped" list is stale for these offsets. Several of these (IR 525-556, 579-588) are most likely the DSP's own
  power and energy raws that it called "not served".
- **Transforms:** raw = probe `0x1234 → 0x1234`; ÷10 = `→ 0x01d2`; a split u32 has its low word at the first register and its
  high word at the second, except where the table says otherwise.

#### Trace evidence (12000XP, IR 521-598)

- **Modbus end:** `tools/reg_ram_trace.py ir 200 5000`, reads and probes as in the map.
- **HMI end:** `tools/hmi_data_trace.py` — `VbusN:` src `0x2000ce70/2`,
  `ExitReason1:` src `0x2000bb68/2`.
- **Render check:** `tools/hmi_trace.py shot --keys PA11,PA8,PA11,PA11,PA8,PA8,PA8,PA8,PA8,PA8 --seed 0x2000ce70=1104 --seed 0x2000bb68=4321 --seed 0x2000bb6a=765 --reseed` → Data › Other shows `VbusN: 110.4V`, `ExitReason1: 0000 10E1`, `ExitReason2: 0000 02FD`. So the HMI prints the exit reasons in hex (4321 = `0x10E1`, 765 = `0x2FD`), although `hmi_data_trace.py` decodes the row as fmt 9 (integer). The register values for the same seeds follow from the getter's raw copy; they were not read back over the dongle in the same run.
- **Reach:** the func-`0x04` reply builder `sub_0801ef68` sends every address outside
  5000-5126 to the getter; whether the dongle path accepts a start address ≥ 521 was
  **not black-box tested**.

### HR 170-175 — unnamed HR 170 (relay-override word) + SOC-curve block (not served)

#### Labels by source (HR 170-175)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 170 (unnamed) | Modbus PDF p.25 | — (row number only) | no name, unit or meaning |
|  | others | — | silent (no screen on any model; no manual, Lux or Monitor Center entry) |
| HR 171 SOCCurve_BatVolt1 | Modbus PDF p.25 | `SOCCurve_BatVolt1` | first voltage point of a voltage-to-SOC curve; 0.1 V, 40.0-60.0 V |
| HR 172 SOCCurve_BatVolt2 | Modbus PDF p.25 | `SOCCurve_BatVolt 2` | second voltage point; 0.1 V, 40.0-60.0 V |
| HR 173 SOCCurve_SOC1 | Modbus PDF p.25 | `SOCCurve_SOC1` | SOC paired with voltage point 1; %, 0-100 |
| HR 174 SOCCurve_SOC2 | Modbus PDF p.25 | `SOCCurve_SOC2` | SOC paired with voltage point 2; %, 0-100 |
| HR 175 SOCCurve_InnerResistance | Modbus PDF p.25 | `SOCCurve_InnerResistance` | battery internal resistance for the curve; mΩ, 0-100 |

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: HR 170 (unnamed), HR 171 SOCCurve_BatVolt1, HR 172 SOCCurve_BatVolt2, HR 173 SOCCurve_SOC1, HR 174 SOCCurve_SOC2, HR 175 SOCCurve_InnerResistance.

#### Trace evidence (12000XP, HR 170-175)

- **Modbus end:** HR getter `sub_0801d48c` case 170 reads u16 `0x2000da6c` (bit-walk: each RAM bit 0-15 → same register
  bit). Cases 171-175 read no RAM.
- **HMI end:** no Settings field-table entry (`0x200008d0`, 122 entries) has a drawer that touches `0x2000da6c`.
  `tools/ramxref.py 0x2000da6c` lists only relay/control and Modbus functions.
- **Readers of `0x2000da6c`:** the relay drivers `sub_08016ec6`, `sub_08018a7c`, `sub_080187ea`, `sub_080172d0`,
  `sub_08016af0`, `sub_08017d24`, `sub_0801b2c0`, `sub_080147ac`, plus `sub_0803cd88`/`sub_0803dd04`. None is in the HMI.

### HR 199-200 — unnamed

#### Labels by source (HR 199-200)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 199-223 (all) | Modbus PDF p.26 | — | holding table ends at HR 198 (`MaxGenChgBatCurr`); no row for any register here |
| HR 199-200 | others | — | silent |

The Monitor Center is silent on: other 199-200.

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

### HR 224-255 — unknown and unnamed settings

#### Labels by source (HR 224-255)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 224-255 (all) | Modbus PDF p.26 | — | holding table ends at HR 198 (`MaxGenChgBatCurr`); no row for any register here |
| HR 229 | Monitor Center live read of a 12000XP | `HOLD_OFFLINE_TIMEOUT` | the parameter's name only. Raw 360 is shown as 36 |
| HR 234 | Monitor Center live read of a 12000XP | `SNA_HOLD_QUICK_CHARGE_MINUTE` | the parameter's name only. 0 there |
| HR 224, 225, 255 (unknown); others for 229, 234 | others | — | silent: no HMI/LCD field, manual or Monitor Center entry names them |
| other 224-252 | others | — | silent |

The Monitor Center is silent on: HR 224 (unknown), HR 225 (unknown), HR 226 b2 GridCTConnection, HR 255 (unknown), other 224-252.

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

#### Names and terminology (HR 224-255)

- **HR 224, 225, 255:** no HMI field, Modbus PDF row or manual entry names them.
- 🟡 **HR 229** has EG4's parameter name only, which says what it is about but not what it does. HR 234 is the quick-charge time in minutes; IR 210 counts it down
  ([docs/71](../../../71-xp-status-words.md#others)).

#### Conflicts

- **Number of served registers on the 12000XP, HR 199-255:** the trace summary counted 26 served and 31 constant 0, but the
  lists in this file and [HR 199-200](#hr-199-200--unnamed) give 24 and 33.

### IR 154-231 — unnamed and internal

#### Labels by source (IR 154-231)

The Modbus PDF is silent on every register here, so no row cites it.

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 174 | others | — | silent |
| IR 197-204, 210, 213 | others | — | silent |

The Monitor Center documents are silent on: IR 174, IR 193 VgridL1N, IR 194 VgridL2N, IR 195 GenVoltL1N, IR 196 GenVoltL2N, IR 197-204, IR 210, IR 213. The live-data page has IR 175, 211, 212 and 232
([docs/65](../../../65-monitor-center-working-mode.md#what-the-data-pages-gave-the-ratings)).

#### Trace evidence (12000XP, IR 154-231)

- **Modbus end:** `tools/reg_ram_trace.py ir 0 236`: IR 153 `0x2000d160/4`, 170
  `d168/4`, 197 `d124/4`, 198 `d134/4`, 199 `d130/4`, 200 `d140/4`, 201 `d12c/4`,
  202 `d13c/4`, 203 `d128/4`, 204 `d138/4`, 211 `d150/4`, 212 `d158/4`, 232 `d164/4`
  (all probe `0x1234 → 0x01d2`, ÷10); 174 `d0e8/2`, 193 `ce88/2`, 194 `ce8a/2`, 195
  `cea0/2`, 196 `cea2/2`, 213 `c06e/2`, 233 `c996/2` (raw); 234/235 `c9d6/4` low/high
  word; 210 `d178/2` (probe `→ 0x4430`). Every other IR 154-235: `reads=[]` from the getter, but IR 154-169 are served by the read handler itself ([Behavior](#behavior)).

#### Conflicts (IR 154-231)

- [`docs/33`](../../../33-usart2-telemetry-bank.md) §2's "parsed but not mapped" list is stale for `+0x14, +0x16, +0x18, +0x26,
  +0x2a, +0x2c…+0x3e, +0x40/+0x42, +0x44/+0x46, +0x50/+0x52, +0x56/+0x58, +0x64…+0xa8, +0xb0, +0xc0` (its sweep stopped at
  IR 159). These are served at IR 193-196 and in IR 521-598.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

### IR 68, 76, 78-80, 114-119, 139 — registers the Modbus PDF leaves blank

- No test yet of their meaning.
- **Whole-surface parity (T23):** all are read and diffed by
  [`test_regsweep.py`](../../../../tests/test_regsweep.py) (IR 0-159); IR 80 is in the
  `known-diff:ours-unpopulated` bucket ([`regsweep_expected.py`](../../../../tests/regsweep_expected.py)).

### IR 69-70 — RunningTime (L/H)

- **IR 69 / IR 70 (RunningTime):** ARM-maintained u32 seconds counter served as a low/high register pair (T07) — [`test_telemetry.py`](../../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../../tests/telemetry_contract.py) confirm IR 69 = `runtime & 0xFFFF`, IR 70 = `runtime >> 16`. The counter advances 1/s only while running (`op_state >= 3`, like the factory); host [`test_telemetry.c`](../../../../tests/test_telemetry.c). (Cross-boot persistence is not yet reimplemented — follow-up.)

### IR 521-598 — undocumented extended input block (inventory)

- No test yet. (`test_regsweep.py` sweeps IR 0-159 and 5000-5126 only; ours does not
  serve this block.)

### HR 170-175 — unnamed HR 170 (relay-override word) + SOC-curve block (not served)

- **No test yet.** HR 170-175 are not in `wrsem_expected.py` or any contract.

### HR 199-200 — unnamed

- The rest of HR 199-223: **no test yet.** None is in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.

### HR 224-255 — unknown and unnamed settings

- The rest of HR 224-255: **no test yet.** None is in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.

### IR 154-231 — unnamed and internal

- No test yet for IR 174, 193-210, 213. (The whole-surface sweep
  `test_regsweep.py` stops at IR 159.)

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): HR 234 on the 18kPV and XR 60 went from low to high for its name. HR 233 b0 is new. **Corrected:** the 18kPV does take writes to HR 234
  once HR 233 bit 0 is set.

### IR 68, 76, 78-80, 114-119, 139 — registers the Modbus PDF leaves blank

- 2026-12: 18kPV IR 114 raised from low to high, once the home page's house-icon power was traced to it.
- 2026-12: 12000XP IR 78, 114 and 139 went from low to n/a (not served): proven to be a constant 0 whatever the state.
- 12000XP IR 115-119 raised from medium to high (HMI + 12000XP manual).

### IR 69-70 — RunningTime (L/H)

- 2026-12: IR 69 and IR 70 on the 6000XP went from low to medium, by ARM parity with the 12000XP.

### IR 521-598 — undocumented extended input block (inventory)

- 2026-12: IR 554 on the 6000XP raised from low to high by ARM-parity rule A.
- `ExitReason1` was first read as a plain integer (fmt 9) from the static HMI table. The render showed hex.

### HR 170-175 — unnamed HR 170 (relay-override word) + SOC-curve block (not served)

No corrections recorded.

- 2026-12: the GridBOSS section was added.

### HR 199-200 — unnamed

- The two halves of this block were one file, `HR199_255-beyond-spec.md`, until the GridBOSS smart-port map showed that the numbers
  stop meaning the same thing at HR 224.

### HR 224-255 — unknown and unnamed settings

- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 225 on the 6000XP went from low to n/a (unused).
- The two halves of this block were one file, `HR199_255-beyond-spec.md`, until the GridBOSS smart-port map showed that the numbers
  stop meaning the same thing at HR 224.
- 2026-12: HR 229 and HR 234 got EG4's names from a live read. No rating changed.

### IR 154-231 — unnamed and internal

- 2026-12, **corrected:** IR 154-169 aren't constant on the 12000XP and 6000XP. The getter-only sweep missed them.
- 2026-12, **corrected:** IR 186-499 were said always to read 0 on the 18kPV. A cold emulated boot with no HR read showed that.
