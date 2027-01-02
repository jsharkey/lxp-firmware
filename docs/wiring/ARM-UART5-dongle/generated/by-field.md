# By field

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.

Where each model keeps a field. **Bold** is rated high or very high there; `?` is unconfirmed.

| field | what it is | 12000XP | 18kPV | 6000XP | XR 60 | GridBOSS | explained in |
|---|---|---|---|---|---|---|---|
| `State` | The operating mode as one code, in the low byte. The running codes are built from mode bits. Publish the code and a text for it; don't decode the bits. | **IR 0** | **IR 0** | **IR 0** | **IR 0** | — | [operating-state](../topics/operating-state.md) |
| `Vpv1` | Voltage of PV input 1 (MPPT 1). | **IR 1** | **IR 1** | **IR 1** | **IR 1** | — | [pv](../topics/pv.md) |
| `Vpv2` | Voltage of PV input 2 (MPPT 2). | **IR 2** | **IR 2** | **IR 2** | **IR 2** | — | [pv](../topics/pv.md) |
| `Vbat` | Battery voltage. Where it comes from can depend on the battery type: the BMS on lithium, the inverter's own sample on lead-acid. | **IR 4** | **IR 4** | **IR 4** | **IR 4** | — | [battery](../topics/battery.md) |
| `SOC` | Battery state of charge, 0-100. The BMS's value on a lithium battery that talks to the inverter. | **IR 5 b0-7** | **IR 5 b0-7** | **IR 5 b0-7** | **IR 5 b0-7** | — | [battery](../topics/battery.md) |
| `SOH` | Battery state of health, from the BMS. | **IR 5 b8-15** | **IR 5 b8-15** | **IR 5 b8-15** | **IR 5 b8-15** | — | [battery](../topics/battery.md) |
| `InternalFault` | A raw internal diagnostic word. No source defines its codes. | IR 6 | IR 6 b0-7 | IR 6 | IR 6 | — | [faults](../topics/faults.md) |
| `Ppv1` | Power of PV input 1 (MPPT 1). | **IR 7** | **IR 7** | **IR 7** | **IR 7** | — | [pv](../topics/pv.md) |
| `Ppv2` | Power of PV input 2 (MPPT 2). | **IR 8** | **IR 8** | **IR 8** | **IR 8** | — | [pv](../topics/pv.md) |
| `Pcharge` | Power into the battery. 0 while discharging. | **IR 10** | **IR 10** | **IR 10** | **IR 10** | — | [battery](../topics/battery.md) |
| `Pdischarge` | Power out of the battery. 0 while charging. | **IR 11** | **IR 11** | **IR 11** | **IR 11** | — | [battery](../topics/battery.md) |
| `VacR` | Grid voltage. L1-L2 on a split-phase unit. | **IR 12** | **IR 12** | **IR 12** | **IR 12** | — | [grid](../topics/grid.md) |
| `GenVoltMirror` | The same word as GenVolt (IR 121), so publish only one of them. | **IR 13** | — | **IR 13** | — | — | [grid](../topics/grid.md) |
| `StatusFlags` | Battery and charging flags from the DSP. Bit 0 battery present, bits 1 and 5 battery low by voltage and SOC, bits 2 and 3 cut-off by voltage and SOC, bits 4 and 6 battery voltage too high, bit 10 generator charging wanted, bit 11 discharging allowed, bit 12 charging allowed, bit 13 grid charging wanted, bit 14 generator charging wanted, bit 15 on-grid discharge ended. | IR 14 | — | IR 14 | — | — | [grid](../topics/grid.md) |
| `Fac` | Grid frequency. | **IR 15** | **IR 15** | **IR 15** | **IR 15** | — | [grid](../topics/grid.md) |
| `Pinv` | Power from DC to AC that the inverter puts out on its AC side. | **IR 16** | **IR 16** | **IR 16** | **IR 16** | — | [inverter-power](../topics/inverter-power.md) |
| `Prec` | Power that the inverter draws from its AC side to charge the battery. | **IR 17** | **IR 17** | **IR 17** | **IR 17** | — | [inverter-power](../topics/inverter-power.md) |
| `IinvRMS` | Inverter output current, RMS. Which point of the circuit it measures isn't traced. | IR 18 | IR 18 | IR 18 | IR 18 | — | [inverter-power](../topics/inverter-power.md) |
| `PF` | Power factor, encoded in two ranges by the Modbus PDF: 0-1000 is x / 1000, and 1000-2000 is (1000 - x) / 1000, taken as the other sign. The encoding is untested on the inverters with a screen. | IR 19 | IR 19 | — | **IR 19** | — | [inverter-power](../topics/inverter-power.md) |
| `VepsR` | Measured output voltage of the backup (EPS, UPS) port, L1-L2. Not a setting. | **IR 20** | **IR 20** | **IR 20** | **IR 20** | — | [off-grid-output](../topics/off-grid-output.md) |
| `RunTrace_NextStatus` | Two debug codes. No source lists the values. | **IR 21** | — | **IR 21** | — | — | [off-grid-output](../topics/off-grid-output.md) |
| `ExitReason2` | A raw debug code. No source lists the values. | IR 22 | **IR 22** | IR 22 | IR 22 | — | [off-grid-output](../topics/off-grid-output.md) |
| `Feps` | Frequency of the backup (EPS) output. | **IR 23** | **IR 23** | **IR 23** | **IR 23** | — | [off-grid-output](../topics/off-grid-output.md) |
| `Peps` | Active power of the backup (EPS) output. One of the two terms of the total load (IR 170). | **IR 24** | **IR 24** | **IR 24** | **IR 24** | — | [off-grid-output](../topics/off-grid-output.md) |
| `Seps` | Apparent power of the backup (EPS) output. | **IR 25** | **IR 25** | **IR 25** | **IR 25** | — | [off-grid-output](../topics/off-grid-output.md) |
| `Ptogrid` | Power sent to the grid. 0 while importing. | IR 26 | **IR 26** | IR 26 | **IR 26** | — | [grid-power](../topics/grid-power.md) |
| `Ptouser` | Power drawn from the grid. 0 while exporting. | **IR 27** | **IR 27** | **IR 27** | **IR 27** | — | [grid-power](../topics/grid-power.md) |
| `Epv1_day` | Energy from PV input 1 today. | **IR 28** | **IR 28** | **IR 28** | **IR 28** | — | [energy](../topics/energy.md) |
| `Epv2_day` | Energy from PV input 2 today. | **IR 29** | **IR 29** | **IR 29** | **IR 29** | — | [energy](../topics/energy.md) |
| `Einv_day` | Energy the inverter put out on its AC side today. Pinv added up, in some operating states only. | **IR 31** | **IR 31** | **IR 31** | **IR 31** | — | [energy](../topics/energy.md) |
| `Erec_day` | Energy drawn from the AC side to charge the battery today. Prec added up, in some operating states only. | **IR 32** | **IR 32** | **IR 32** | **IR 32** | — | [energy](../topics/energy.md) |
| `Echg_day` | Energy into the battery today. Pcharge added up, in some operating states only. | **IR 33** | **IR 33** | **IR 33** | **IR 33** | — | [energy](../topics/energy.md) |
| `Edischg_day` | Energy out of the battery today. Pdischarge added up, in some operating states only. | **IR 34** | **IR 34** | **IR 34** | **IR 34** | — | [energy](../topics/energy.md) |
| `Eeps_day` | Energy from the backup (EPS) output today. Peps added up, in some operating states only. | **IR 35** | **IR 35** | **IR 35** | **IR 35** | — | [energy](../topics/energy.md) |
| `Etogrid_day` | Energy sent to the grid today. Ptogrid added up, in some operating states only. | IR 36 | **IR 36** | IR 36 | **IR 36** | — | [energy](../topics/energy.md) |
| `Etouser_day` | Energy drawn from the grid today. Ptouser added up, in some operating states only. | **IR 37** | **IR 37** | **IR 37** | **IR 37** | — | [energy](../topics/energy.md) |
| `Vbus1` | Voltage of internal DC bus 1. A diagnostic reading; no source says which physical bus it is. | **IR 38** | **IR 38** | **IR 38** | **IR 38** | — | [inverter-power](../topics/inverter-power.md) |
| `Vbus2` | Voltage of internal DC bus 2. A diagnostic reading. The half-bus voltage is IR 120. | **IR 39** | **IR 39** | **IR 39** | **IR 39** | — | [inverter-power](../topics/inverter-power.md) |
| `Epv1_all` | Energy from PV input 1 over the unit's life. | **IR 40** | **IR 40** | **IR 40** | **IR 40** | — | [energy](../topics/energy.md) |
| `Epv2_all` | Energy from PV input 2 over the unit's life. | **IR 42** | **IR 42** | **IR 42** | **IR 42** | — | [energy](../topics/energy.md) |
| `Einv_all` | Energy the inverter put out on its AC side over the unit's life. Counted in the same states as Einv_day. | **IR 46** | **IR 46** | **IR 46** | **IR 46** | — | [energy](../topics/energy.md) |
| `Erec_all` | Energy drawn from the AC side to charge the battery over the unit's life. Counted in the same states as Erec_day. | **IR 48** | **IR 48** | **IR 48** | **IR 48** | — | [energy](../topics/energy.md) |
| `Echg_all` | Energy into the battery over the unit's life. Counted in the same states as Echg_day. | **IR 50** | **IR 50** | **IR 50** | **IR 50** | — | [energy](../topics/energy.md) |
| `Edischg_all` | Energy out of the battery over the unit's life. Counted in the same states as Edischg_day. | **IR 52** | **IR 52** | **IR 52** | **IR 52** | — | [energy](../topics/energy.md) |
| `Eeps_all` | Energy from the backup (EPS) output over the unit's life. Counted in the same states as Eeps_day. | **IR 54** | **IR 54** | **IR 54** | **IR 54** | — | [energy](../topics/energy.md) |
| `Etogrid_all` | Energy sent to the grid over the unit's life. Counted in the same states as Etogrid_day. | IR 56 | **IR 56** | IR 56 | **IR 56** | — | [energy](../topics/energy.md) |
| `Etouser_all` | Energy drawn from the grid over the unit's life. Counted in the same states as Etouser_day. | **IR 58** | **IR 58** | **IR 58** | **IR 58** | — | [energy](../topics/energy.md) |
| `Vpv3` | Voltage of PV input 3 (MPPT 3). | — | **IR 3** | — | **IR 3** | — | [pv](../topics/pv.md) |
| `Ppv3` | Power of PV input 3 (MPPT 3). | — | **IR 9** | — | **IR 9** | — | [pv](../topics/pv.md) |
| `NoDisChgReason` | Two debug codes for why the battery may not discharge or charge. | — | **IR 13 b0-7** | — | IR 13 | — | [grid](../topics/grid.md) |
| `GridOnOffCount` | How often the unit has switched between grid-tied and off-grid, counting both ways. Wraps at 65535. | — | **IR 14** | — | IR 14 | — | [grid](../topics/grid.md) |
| `ExitReason1` | A raw debug code. No source lists the values. | **IR 582** | **IR 21** | — | IR 21 | — | [diagnostics](../topics/diagnostics.md), [off-grid-output](../topics/off-grid-output.md) |
| `Epv3_day` | Energy from PV input 3 today. | — | **IR 30** | — | **IR 30** | — | [energy](../topics/energy.md) |
| `Epv3_all` | Energy from PV input 3 over the unit's life. | — | **IR 44** | — | **IR 44** | — | [energy](../topics/energy.md) |
| `FaultCode` | One bit per active fault; 0 is no fault. Bit 16 is code E016. On the inverters, bits follow their cause and don't latch. What a bit means depends on the model. generated/fault-codes.md lists them. | **IR 60** | **IR 60** | **IR 60** | **IR 60** | **IR 122** | [faults](../topics/faults.md), [gridboss-status](../topics/gridboss-status.md) |
| `WarningCode` | One bit per active warning; 0 is no warning. Bit 8 is code W008. On the inverters, bits follow their cause and don't latch. What a bit means depends on the model. generated/fault-codes.md lists them. | **IR 62** | **IR 62** | **IR 62** | **IR 62** | **IR 124** | [faults](../topics/faults.md), [gridboss-status](../topics/gridboss-status.md) |
| `Tradiator1` | A power-stage temperature, without its decimal. The place it is measured depends on the model. | **IR 65** | **IR 65** | **IR 65** | **IR 65** | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `Tradiator2` | Another power-stage temperature, without its decimal. The place it is measured depends on the model. | **IR 66** | **IR 66** | **IR 66** | **IR 66** | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `Uart4Status` | Status bits. Bit 0 is set once a good message has arrived on UART4, bit 13 when the fan test has passed. The others belong to the factory calibration. The name is ours. | IR 68 | IR 68 | IR 68 | IR 68? | — | [diagnostics](../topics/diagnostics.md) |
| `RunningTime` | Seconds in operation. Clearing the energy record (HR 11) resets it. | IR 69 | IR 69 | IR 69 | IR 69 | — | [diagnostics](../topics/diagnostics.md) |
| `AutoTestStart` | Whether the grid-protection self-test has been started. | — | IR 71 b0-3 | — | IR 71 b0-3 | — | [grid-protection](../topics/grid-protection.md) |
| `ubAutoTestStatus` | How the grid-protection self-test stands. The codes are the Modbus PDF's, and the firmware uses them. | — | IR 71 b4-7 | — | IR 71 b4-7 | — | [grid-protection](../topics/grid-protection.md) |
| `ubAutoTestStep` | Which trip point the self-test is on: a voltage (V) or frequency (F) limit, low (L) or high (H). The codes are the Modbus PDF's and aren't traced. | — | IR 71 b8-11 | — | IR 71 b8-11 | — | [grid-protection](../topics/grid-protection.md) |
| `wAutoTestLimit` | Trip limit of the current step. The unit follows the step (IR 71 bits 8-11). | — | IR 72 | — | IR 72 | — | [grid-protection](../topics/grid-protection.md) |
| `uwAutoTestDefaultTime` | Set trip time of the current step, copied from the step's holding register. | — | IR 73 | — | IR 73 | — | [grid-protection](../topics/grid-protection.md) |
| `uwAutoTestTripValue` | The value at which the step tripped. The unit follows the step (IR 71 bits 8-11). | — | IR 74 | — | IR 74 | — | [grid-protection](../topics/grid-protection.md) |
| `uwAutoTestTripTime` | How long the step took to trip. | — | IR 75 | — | IR 75 | — | [grid-protection](../topics/grid-protection.md) |
| `StatusBits76` | Results of factory tests. The name is ours. | IR 76 | IR 76 | IR 76 | IR 76? | — | [diagnostics](../topics/diagnostics.md) |
| `ACInputType` | Which source is on the AC input. Mask the bit: the rest of the word holds other flags. | **IR 77 b0** | **IR 77 b0** | **IR 77 b0** | **IR 77 b0** | — | [ac-couple-smart-load](../topics/ac-couple-smart-load.md) |
| `ACCoupleFlow` | Set while AC couple is active and its power (IR 153) isn't 0. The name is ours. | **IR 77 b1** | **IR 77 b1** | IR 77 b1 | **IR 77 b1** | — | [ac-couple-smart-load](../topics/ac-couple-smart-load.md) |
| `ACCoupleActive` | Whether AC couple is on. The name is ours. | **IR 77 b2** | **IR 77 b2** | **IR 77 b2** | IR 77 b2 | — | [ac-couple-smart-load](../topics/ac-couple-smart-load.md) |
| `SmartLoadFlow` | Set while Smart Load is active and its power (IR 232) isn't 0. The name is ours. | IR 77 b3 | IR 77 b3 | IR 77 b3 | IR 77 b3 | — | [ac-couple-smart-load](../topics/ac-couple-smart-load.md) |
| `SmartLoadActive` | Whether Smart Load is on. The name is ours. | **IR 77 b4** | IR 77 b4 | **IR 77 b4** | IR 77 b4 | — | [ac-couple-smart-load](../topics/ac-couple-smart-load.md) |
| `StatusBit77_5` | Set on every pass of the status routine. Its meaning isn't known. The name is ours. | IR 77 b5 | IR 77 b5? | IR 77 b5 | IR 77 b5? | — | [ac-couple-smart-load](../topics/ac-couple-smart-load.md) |
| `StatusBits77_6` | Not traced on any model. The name is ours. | IR 77 b6-15 | IR 77 b6-15 | IR 77 b6-15 | IR 77 b6-15 | — | [ac-couple-smart-load](../topics/ac-couple-smart-load.md) |
| `BatPackGroups` | Low byte: how many groups of packs the per-pack registers (IR 5000 up) hold. Bit 8: set once the packs have been counted. The name is ours. | IR 79 | IR 79 | IR 79? | IR 79 | — | [diagnostics](../topics/diagnostics.md) |
| `BatTypeEcho` | Battery type (bits 0-1) and brand (bits 2-6), a copy of the settings in HR 0. Bit 8 is set when the inverter talks to the battery over RS485. The name is ours. | IR 80 | IR 80 | IR 80 | IR 80 | — | [diagnostics](../topics/diagnostics.md) |
| `MaxChgCurr` | The most current the battery may be charged with. | **IR 81** | **IR 81** | **IR 81** | **IR 81** | — | [bms](../topics/bms.md) |
| `MaxDischgCurr` | The most current the battery may deliver. | **IR 82** | **IR 82** | **IR 82** | **IR 82** | — | [bms](../topics/bms.md) |
| `ChargeVoltRef` | The voltage the battery is charged to. | **IR 83** | **IR 83** | **IR 83** | **IR 83** | — | [bms](../topics/bms.md) |
| `DischgCutVolt` | The voltage at which discharging stops, as the BMS reports it. | **IR 84** | **IR 84** | **IR 84** | **IR 84** | — | [bms](../topics/bms.md) |
| `BatStatus0_BMS` | A status word that the Modbus PDF gives to the BMS. | IR 85 | IR 85 | IR 85 | IR 85 | — | [bms](../topics/bms.md) |
| `BatStatus1_BMS` | A status word that the Modbus PDF gives to the BMS. | IR 86 | IR 86 | IR 86 | IR 86 | — | [bms](../topics/bms.md) |
| `BatStatus2_BMS` | What the battery allows the inverter to do. The Modbus PDF only calls it BMS status 2. | IR 87 | IR 87 | IR 87 | IR 87 | — | [bms](../topics/bms.md) |
| `BatStatus3_BMS` | The Modbus PDF only calls it BMS status 3. On some models it follows FaultCode_BMS (IR 99), on others it holds alarm bits of some battery brands only. | IR 88 | IR 88 | IR 88 | IR 88 | — | [bms](../topics/bms.md) |
| `BatStatus4_BMS` | The Modbus PDF only calls it BMS status 4. On some models it follows WarningCode_BMS (IR 100), on others it holds alarm bits of some battery brands only. | IR 89 | IR 89 | IR 89 | IR 89 | — | [bms](../topics/bms.md) |
| `DspStatus1` | State bits of the inverter's own DSP. The first register: bit 0 charging from AC, bit 1 fault, bit 4 grid good, bits 6-7 AC source (1 grid, 2 generator), bit 12 off-grid output allowed, bits 13-14 AC relay (0 open, 1 on grid, 2 on generator), bit 15 generator good. The second: bit 3 battery converter running, bit 11 running allowed, bits 12-13 inverter stage (0 off, 1 starting, 2 running), bit 15 no output lockout. The Modbus PDF calls them BMS status 5 and 6, which is wrong. | IR 90 | — | IR 90 | — | — | [bms](../topics/bms.md) |
| `DspStatus2` | The DSP's own checks of the AC inputs. The first register: bits 6 and 7 grid and generator relay check failed, bits 8 and 9 relay check done and passed, kept only on-grid. The second: bits 0 and 1 grid voltage and frequency out of range, bit 5 grid voltage present, bit 11 set only off-grid. The Modbus PDF calls them BMS status 7 and 8, which is wrong. | IR 92 | — | IR 92 | — | — | [bms](../topics/bms.md) |
| `AppRequest` | What the App asks of the DSP, echoed back by it. Bit 0 run, bit 3 AC charging, bit 4 AC First window, bit 12 AC charge window, even when not charging, bit 13 generator charging. The Modbus PDF calls it BMS status 9, which is wrong. | IR 94 | — | IR 94 | — | — | [bms](../topics/bms.md) |
| `BatStatus_INV` | The inverter's own summary of the battery state, as bits. | **IR 95** | **IR 95** | IR 95 b0, 2-3, 5-15, **IR 95 b1, 4** | **IR 95** | — | [bms](../topics/bms.md) |
| `BatParallelNum` | How many packs the BMS reports in parallel. | **IR 96** | **IR 96** | **IR 96** | IR 96 | — | [bms](../topics/bms.md) |
| `BatCapacity` | Capacity of the whole battery bank. | **IR 97** | **IR 97** | **IR 97** | **IR 97** | — | [bms](../topics/bms.md) |
| `BatCurrent_BMS` | Battery current as the BMS reports it. Positive is charging. The Modbus PDF's 0.01 A is wrong. | **IR 98** | **IR 98** | **IR 98** | **IR 98** | — | [bms](../topics/bms.md) |
| `FaultCode_BMS` | The BMS's own fault and protection bits, passed on raw. Screens call it BMSEvent1. | **IR 99** | **IR 99** | **IR 99** | **IR 99** | — | [bms](../topics/bms.md) |
| `WarningCode_BMS` | The BMS's own warning and alarm bits, passed on raw. Screens call it BMSEvent2. | **IR 100** | **IR 100** | **IR 100** | **IR 100** | — | [bms](../topics/bms.md) |
| `MaxCellVolt_BMS` | Highest cell voltage in the battery bank. | **IR 101** | **IR 101** | **IR 101** | **IR 101** | — | [bms](../topics/bms.md) |
| `MinCellVolt_BMS` | Lowest cell voltage in the battery bank. | **IR 102** | **IR 102** | **IR 102** | **IR 102** | — | [bms](../topics/bms.md) |
| `MaxCellTemp_BMS` | Highest cell temperature in the battery bank. | **IR 103** | **IR 103** | **IR 103** | **IR 103** | — | [bms](../topics/bms.md) |
| `MinCellTemp_BMS` | Lowest cell temperature in the battery bank. | **IR 104** | **IR 104** | **IR 104** | **IR 104** | — | [bms](../topics/bms.md) |
| `CycleCnt_BMS` | Charge and discharge cycles, from the BMS. | **IR 106** | **IR 106** | **IR 106** | **IR 106** | — | [bms](../topics/bms.md) |
| `BatVoltSample_INV` | Battery voltage as the inverter measures it, not the BMS. | **IR 107** | **IR 107** | **IR 107** | **IR 107** | — | [battery](../topics/battery.md) |
| `MasterOrSlave` | This unit's role in a parallel system. | IR 113 b0-1 | **IR 113 b0-1** | IR 113 b0-1 | IR 113 b0-1 | — | [parallel](../topics/parallel.md) |
| `SingleOrThreePhase` | The leg this unit is assigned to in a parallel system. The Modbus PDF's name is misleading: it doesn't tell single from three phase. | **IR 113 b2-3** | **IR 113 b2-3** | **IR 113 b2-3** | IR 113 b2-3 | — | [parallel](../topics/parallel.md) |
| `ParallelNum` | How many inverters are in the parallel system. | **IR 113 b8-15** | **IR 113 b8-15** | **IR 113 b8-15** | IR 113 b8-15 | — | [parallel](../topics/parallel.md) |
| `SerialNumber` | The 10-character serial number, a copy of HR 2-6. Two ASCII characters per register, the first in the low byte. | **IR 115** | **IR 115** | **IR 115** | IR 115 | — | [diagnostics](../topics/diagnostics.md) |
| `VBusP` | Voltage of the positive half of the DC bus. | **IR 120** | **IR 120** | **IR 120** | **IR 120** | — | [inverter-power](../topics/inverter-power.md) |
| `EPSVoltL1N` | Voltage of the backup (EPS) output, L1 to neutral. | **IR 127** | **IR 127** | **IR 127** | **IR 127** | — | [off-grid-output](../topics/off-grid-output.md) |
| `EPSVoltL2N` | Voltage of the backup (EPS) output, L2 to neutral. | **IR 128** | **IR 128** | **IR 128** | **IR 128** | — | [off-grid-output](../topics/off-grid-output.md) |
| `Peps_L1N` | Active power of the backup (EPS) output, leg L1. | **IR 129** | **IR 129** | **IR 129** | **IR 129** | — | [off-grid-output](../topics/off-grid-output.md) |
| `Peps_L2N` | Active power of the backup (EPS) output, leg L2. | **IR 130** | **IR 130** | **IR 130** | **IR 130** | — | [off-grid-output](../topics/off-grid-output.md) |
| `Seps_L1N` | Apparent power of the backup (EPS) output, leg L1. | **IR 131** | **IR 131** | **IR 131** | **IR 131** | — | [off-grid-output](../topics/off-grid-output.md) |
| `Seps_L2N` | Apparent power of the backup (EPS) output, leg L2. | **IR 132** | **IR 132** | **IR 132** | **IR 132** | — | [off-grid-output](../topics/off-grid-output.md) |
| `EepsL1N_day` | Energy from the backup (EPS) output today, leg L1. | **IR 133** | **IR 133** | **IR 133** | IR 133 | — | [off-grid-output](../topics/off-grid-output.md) |
| `EepsL2N_day` | Energy from the backup (EPS) output today, leg L2. | **IR 134** | **IR 134** | **IR 134** | IR 134 | — | [off-grid-output](../topics/off-grid-output.md) |
| `EepsL1N_all` | Energy from the backup (EPS) output over the unit's life, leg L1. | **IR 135** | **IR 135** | **IR 135** | IR 135 | — | [off-grid-output](../topics/off-grid-output.md) |
| `EepsL2N_all` | Energy from the backup (EPS) output over the unit's life, leg L2. | **IR 137** | **IR 137** | **IR 137** | IR 137 | — | [off-grid-output](../topics/off-grid-output.md) |
| `Tinner` | A board temperature, without its decimal. Which sensor it is depends on the model. | — | **IR 64** | — | **IR 64** | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `OcpCount` | How many times the hardware over-current protection has cut the power stage's output since the DSP started. A long over-current adds many. Wraps at 65535. | — | **IR 67**, **IR 151** | — | IR 67 | — | [temperatures-fans](../topics/temperatures-fans.md), [arc-fault](../topics/arc-fault.md) |
| `BMSFWUpdateState` | Status flags. Bits 0-1 are the battery firmware update: 1 running, 2 done, 3 failed. | — | **IR 105 b0-1** | — | IR 105 | — | [bms](../topics/bms.md) |
| `T1` | A temperature on another board than IR 64-66. The Modbus PDF calls it 12K BT temperature. Not the T1 on the screens, which is IR 65. | — | **IR 108** | — | **IR 108** | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `Pload_home` | The load power that the home page shows, without the EPS output. The name is ours. | — | **IR 114** | — | IR 114 | — | [diagnostics](../topics/diagnostics.md) |
| `ReactivePower` | A reactive power, worked out from an apparent and an active power. Which ones isn't traced. The name is ours. | — | IR 139 | — | IR 139 | — | [diagnostics](../topics/diagnostics.md) |
| `Tbat` | The Modbus PDF's name for this temperature. The battery's own cell temperatures are IR 103 and 104. | — | IR 67 | — | — | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `BatStatus5_BMS` | A status word that the Modbus PDF gives to the BMS. | — | IR 90 | — | IR 90 | — | [bms](../topics/bms.md) |
| `BatStatus6_BMS` | A status word that the Modbus PDF gives to the BMS. | — | IR 91 | — | IR 91 | — | [bms](../topics/bms.md) |
| `BatStatus7_BMS` | A status word that the Modbus PDF gives to the BMS. | — | IR 92 | — | IR 92 | — | [bms](../topics/bms.md) |
| `BatStatus8_BMS` | A status word that the Modbus PDF gives to the BMS. | — | IR 93 | — | IR 93 | — | [bms](../topics/bms.md) |
| `BatStatus9_BMS` | A status word that the Modbus PDF gives to the BMS. | — | IR 94 | — | IR 94 | — | [bms](../topics/bms.md) |
| `HardwareStraps` | Hardware version bits, which come from DSP pins and analog inputs. Read from the code only. | — | IR 78 | — | IR 78 | — | [diagnostics](../topics/diagnostics.md) |
| `Paccouple` | Power coming in from an AC-coupled PV inverter. Never negative. The name is ours. | **IR 153** | **IR 153** | **IR 153** | **IR 153** | — | [ac-couple-smart-load](../topics/ac-couple-smart-load.md) |
| `Pload` | Total load power. Never negative. | IR 170 | **IR 170** | IR 170 | IR 170 | — | [load-power](../topics/load-power.md) |
| `Eload_day` | Energy used by the load today. The inverter's own sum of Pload. The name is ours. | — | **IR 171** | — | IR 171 | — | [load-power](../topics/load-power.md) |
| `Eload_all` | Energy used by the load over the unit's life. The inverter's own sum of Pload. The name is ours. | — | **IR 172** | — | IR 172 | — | [load-power](../topics/load-power.md) |
| `StatusBits174` | Internal status bits, on some models. Bit 8 copies an input contact, bit 9 is on while the generator start contact is closed, bit 15 is set at boot. The name is ours. | IR 174 | — | IR 174 | — | — | [diagnostics](../topics/diagnostics.md) |
| `DspSettingsFail` | How often the ARM gave up after sending its settings to the DSP 8 times without a match. Known from the code only. The name is ours. | — | — | — | IR 174 | — | [diagnostics](../topics/diagnostics.md) |
| `EpsRetryCountdown` | Seconds until the inverter tries again after an overload of the backup (EPS) output. The name is ours. | — | **IR 175** | — | IR 175 | — | [off-grid-output](../topics/off-grid-output.md) |
| `GenVoltL1N` | Generator voltage, L1 to neutral. Reads 0 under 10.0 V. | **IR 195** | — | **IR 195** | — | — | [generator](../topics/generator.md) |
| `GenVoltL2N` | Generator voltage, L2 to neutral. Reads 0 under 10.0 V. | **IR 196** | — | **IR 196** | — | — | [generator](../topics/generator.md) |
| `PowerSlot` | Power per leg, as the DSP sends it. 197-198: inverter output, L1 and L2. 199-200: the same while power flows in. 201-202: grid export. 203-204: grid import. That each pair is L1 and L2 is inferred. The name is ours. | IR 197-204 | — | IR 197-204 | — | — | [diagnostics](../topics/diagnostics.md) |
| `QuickChargeRemaining` | Quick-charge time left, in seconds. HR 234 holds it in minutes. | **IR 210** | — | **IR 210** | — | — | [diagnostics](../topics/diagnostics.md) |
| `Peps_port` | Power out of the backup (EPS) port, on-grid and off-grid. | **IR 211** | — | **IR 211** | — | — | [load-power](../topics/load-power.md) |
| `Pgrid_side` | Load on the grid side: the on-grid load without the smart load (Psmart) and the EPS port (Peps_port). Never negative. | **IR 212** | — | **IR 212** | — | — | [load-power](../topics/load-power.md) |
| `UpdateProgress` | Progress of a firmware update. Bits 0-3 the target, bits 4-7 the stage, bits 8-14 percent, bit 15 set while it runs. | IR 213 | — | IR 213 | — | — | [diagnostics](../topics/diagnostics.md) |
| `Psmart` | Power out of the port that feeds the smart load. | **IR 232** | — | **IR 232** | IR 232 | — | [ac-couple-smart-load](../topics/ac-couple-smart-load.md) |
| `Eaccouple_day` | Energy from the AC-coupled PV inverter today. The inverter's own sum of Paccouple. The name is ours. | **IR 233** | — | **IR 233** | — | — | [ac-couple-smart-load](../topics/ac-couple-smart-load.md) |
| `Eaccouple_all` | Energy from the AC-coupled PV inverter over the unit's life. The inverter's own sum of Paccouple. The name is ours. | **IR 234** | — | **IR 234** | — | — | [ac-couple-smart-load](../topics/ac-couple-smart-load.md) |
| `FaultHistTime1` | When the fault started: year and month, packed as in HR 12. Entry 0 is the newest. | **IR 400+6k x20** | — | **IR 400+6k x20** | — | — | [event-history](../topics/event-history.md) |
| `FaultHistTime2` | When the fault started: day and hour, packed as in HR 13. Entry 0 is the newest. | **IR 401+6k x20** | — | **IR 401+6k x20** | — | — | [event-history](../topics/event-history.md) |
| `FaultHistTime3` | When the fault started: minute and second, packed as in HR 14. Entry 0 is the newest. | **IR 402+6k x20** | — | **IR 402+6k x20** | — | — | [event-history](../topics/event-history.md) |
| `FaultHistCode` | Which fault started: its bit number in FaultCode (IR 60/61). An empty entry is all zeros, and 0 is also a valid code, so test the time words. | **IR 403+6k x20** | — | **IR 403+6k x20** | — | — | [event-history](../topics/event-history.md) |
| `FaultHistSpare` | Always 0. | IR 404-405+6k x20 | — | IR 404-405+6k x20 | — | — | [event-history](../topics/event-history.md) |
| `WarnHistTime1` | When the warning started: year and month, packed as in HR 12. Entry 0 is the newest. | **IR 1000+6k x20** | — | **IR 1000+6k x20** | — | — | [event-history](../topics/event-history.md) |
| `WarnHistTime2` | When the warning started: day and hour, packed as in HR 13. Entry 0 is the newest. | **IR 1001+6k x20** | — | **IR 1001+6k x20** | — | — | [event-history](../topics/event-history.md) |
| `WarnHistTime3` | When the warning started: minute and second, packed as in HR 14. Entry 0 is the newest. | **IR 1002+6k x20** | — | **IR 1002+6k x20** | — | — | [event-history](../topics/event-history.md) |
| `WarnHistCode` | Which warning started: its bit number in WarningCode (IR 62/63). An empty entry is all zeros, and 0 is also a valid code, so test the time words. | **IR 1003+6k x20** | — | **IR 1003+6k x20** | — | — | [event-history](../topics/event-history.md) |
| `WarnHistSpare` | Always 0. | IR 1004-1005+6k x20 | — | IR 1004-1005+6k x20 | — | — | [event-history](../topics/event-history.md) |
| `StopBits` | Which conditions made the inverter last stop, one byte per register, low byte first. The first digit of the exit reason says which bits they are: 2 DSP fault, 3 hardware trip (IR 600-601 only), 4 fault bits from the App. They stay until the next such stop. The name is ours. | IR 600-603 | — | IR 600-603 | — | — | [event-history](../topics/event-history.md) |
| `DspFaultCount` | Faults since the DSP started. The name is ours. | IR 604 | — | — | — | — | [event-history](../topics/event-history.md) |
| `InvPowerAvg` | Average power of the inverter, both legs, with its sign. The same value as PinvSigned, in finer steps. The name is ours. | IR 628 | — | — | — | — | [event-history](../topics/event-history.md) |
| `BatPowerAvg` | Average power of the battery, with its sign. As PbatSigned, in finer steps and with small values kept. The name is ours. | IR 630 | — | — | — | — | [event-history](../topics/event-history.md) |
| `GridCurrLimitNeg` | The most current that the control loop may draw from the grid or generator, as a negative peak value. Divide by 1.41 for RMS. 0 unless on grid. Doubled while one AC leg alone is connected. The name is ours. | IR 632 | — | — | — | — | [event-history](../topics/event-history.md) |
| `GridCurrLimitPos` | The most current that the control loop may feed into the AC side, as a peak value. Divide by 1.41 for RMS. 0 unless on grid. Doubled while one AC leg alone is connected. The name is ours. | IR 633 | — | — | — | — | [event-history](../topics/event-history.md) |
| `BatCurrSet` | The battery current that the power control asks for; positive is discharge. 0 unless on grid. Measured on the battery-side bus, so multiply by 6 for the current at the battery. The name is ours. | IR 634 | — | — | — | — | [event-history](../topics/event-history.md) |
| `BatCurrMax` | Upper limit of the battery current setpoint, so the most discharge. Measured on the battery-side bus, so multiply by 6 for the current at the battery. The name is ours. | IR 635 | — | — | — | — | [event-history](../topics/event-history.md) |
| `BatCurrMin` | Lower limit of the battery current setpoint, so the most charge, as a negative value. Measured on the battery-side bus, so multiply by 6 for the current at the battery. The name is ours. | IR 636 | — | — | — | — | [event-history](../topics/event-history.md) |
| `OutputProtection` | What the checks of the off-grid output have found. Bits without a name are unused or always 0. The name is ours. | IR 640 | — | — | — | — | [event-history](../topics/event-history.md) |
| `OutputLockout` | Which faults keep the off-grid output locked out. The name is ours. | IR 641 | — | — | — | — | [event-history](../topics/event-history.md) |
| `TempProtection` | What the checks of the two temperature sensors have found. The name is ours. | IR 642 | — | — | — | — | [event-history](../topics/event-history.md) |
| `Pv1VoltSet` | The voltage that the PV1 tracker is aiming for. The name is ours. | IR 645 | — | — | — | — | [event-history](../topics/event-history.md) |
| `Pv2VoltSet` | The voltage that the PV2 tracker is aiming for. The name is ours. | IR 646 | — | — | — | — | [event-history](../topics/event-history.md) |
| `PvStatus_copy` | The same word as IR 523. The name is ours. | IR 647 | — | — | — | — | [event-history](../topics/event-history.md) |
| `PvOverLimit` | Which PV input is being held back, and by which limit. The name is ours. | IR 648 | — | — | — | — | [event-history](../topics/event-history.md) |
| `ConverterStages` | What the converter stages are asked to do or are doing. The name is ours. | IR 649 | — | — | — | — | [event-history](../topics/event-history.md) |
| `PvControl` | State of the PV and battery converters. The name is ours. | IR 650 | — | — | — | — | [event-history](../topics/event-history.md) |
| `PvInsulationResult` | The result of the last insulation test. Both bits 0 means no result yet. The name is ours. | IR 651 | — | — | — | — | [event-history](../topics/event-history.md) |
| `BusVoltSet` | The main bus voltage that the control loop aims for. The name is ours. | IR 652 | — | — | — | — | [event-history](../topics/event-history.md) |
| `BusVoltSetPv` | BusVoltForPv plus 10.0 V, within its limits. The name is ours. | IR 653 | — | — | — | — | [event-history](../topics/event-history.md) |
| `BusVoltForPv` | The main bus voltage that the PV inputs ask for. The name is ours. | IR 654 | — | — | — | — | [event-history](../topics/event-history.md) |
| `BusVoltNeeded` | The lowest main bus voltage that the AC side needs. The name is ours. | IR 655 | — | — | — | — | [event-history](../topics/event-history.md) |
| `PvInputModeNow` | How the DSP is running the PV inputs now. The name is ours. | IR 656 | — | — | — | — | [event-history](../topics/event-history.md) |
| `PowerStageFlags` | Which power stages and control loops are on. The name is ours. | IR 657 | — | — | — | — | [event-history](../topics/event-history.md) |
| `StatusFlags_copy` | The same word as StatusFlags (IR 14). The name is ours. | IR 658 | — | — | — | — | [event-history](../topics/event-history.md) |
| `ParallelLink_copy` | The same words as IR 533-534, with the low word first. The name is ours. | IR 659 | — | — | — | — | [event-history](../topics/event-history.md) |
| `DspStatus1_copy` | The same words as DspStatus1 (IR 90-91), with the low word first. The name is ours. | IR 661 | — | — | — | — | [event-history](../topics/event-history.md) |
| `AppCommands` | Command bits that the App sends to the DSP. Not traced bit by bit. The name is ours. | IR 663 | — | — | — | — | [event-history](../topics/event-history.md) |
| `ParallelCommands` | The command bits of all parallel units, combined. Only bits 0, 2, 4 and 5 are used, and their meaning is not traced. The name is ours. | IR 664 | — | — | — | — | [event-history](../topics/event-history.md) |
| `ConverterStatus_copy` | The same word as IR 535. The name is ours. | IR 665 | — | — | — | — | [event-history](../topics/event-history.md) |
| `AppRequest_copy` | The same word as AppRequest (IR 94). The name is ours. | IR 666 | — | — | — | — | [event-history](../topics/event-history.md) |
| `InternalFault_copy` | The same word as InternalFault (IR 6). The name is ours. | IR 667 | — | — | — | — | [event-history](../topics/event-history.md) |
| `RunFlags` | Flags for starting, stopping and going on grid. The name is ours. | IR 668 | — | — | — | — | [event-history](../topics/event-history.md) |
| `BatCurrRef` | The current that the battery loop follows, after all limits; positive is discharge. Measured on the battery-side bus, so multiply by 6 for the current at the battery. The name is ours. | IR 669 | — | — | — | — | [event-history](../topics/event-history.md) |
| `GridCurrRef` | The current wanted on the AC side, as a peak value. Divide by 1.41 for RMS. It comes from the main bus voltage loops. The name is ours. | IR 670 | — | — | — | — | [event-history](../topics/event-history.md) |
| `DspSpare` | Always 255. It is not part of the DSP's diagnosis words: the message is longer than the list that it carries. The name is ours. | — | — | IR 604 | — | — | [event-history](../topics/event-history.md) |
| `VbusN` | Voltage of the negative half of the DC bus. | **IR 554** | — | **IR 554** | — | — | [diagnostics](../topics/diagnostics.md) |
| `MeterRaw` | Raw values of the external three-phase meter that the factory connects: 568-570 are voltages, 571-573 currents, and 574-576 powers with the sign turned round. The name is ours. | IR 568-576 | — | IR 568-576 | — | — | [diagnostics](../topics/diagnostics.md) |
| `BatMakerName` | The first 8 characters of the name that the battery sends over CAN. Two ASCII characters per register, the first in the low byte. | IR 564-567 | — | IR 564-567 | — | — | [diagnostics](../topics/diagnostics.md) |
| `FanDuty` | How hard each of the four fans is driven. The name is ours. | IR 590-593 | — | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `GenChargeFlags` | Bit 0 generator cooling down, bit 1 a wait of 2 minutes, bit 2 emergency charge of an almost empty battery, bit 3 generator charging wanted. The name is ours. | IR 598 | — | IR 583 | — | — | [diagnostics](../topics/diagnostics.md) |
| `VbusPvController` | The DC bus voltage as the PV controller measures it. Compare IR 38. The name is ours. | — | — | IR 3 | — | — | [pv](../topics/pv.md) |
| `Vbat2` | A second measurement of the battery voltage. Compare IR 107. The name is ours. | — | — | IR 105 | — | — | [bms](../topics/bms.md) |
| `TpvController` | One of the two temperature sensors of the PV controller board. The name is ours. | — | — | IR 64 | — | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `TpvController2` | The other temperature sensor of the PV controller board. It isn't the battery's. The name is ours. | — | — | IR 67 | — | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `PvInsulation` | Insulation resistance of the PV wiring, from the test before the start. The name is ours. | IR 579 | — | IR 579 | — | — | [diagnostics](../topics/diagnostics.md) |
| `PvInsulationRaw` | The raw reading of the insulation sensor. The name is ours. | — | — | IR 580 | — | — | [diagnostics](../topics/diagnostics.md) |
| `HardwareVariant` | A code for the hardware variant, which other models have elsewhere. The name is ours. | — | — | IR 582 | — | — | [diagnostics](../topics/diagnostics.md) |
| `PvControllerWord` | An internal word of the PV controller, for diagnosis only. The name is ours. | — | — | IR 521-522, IR 523, IR 524, IR 577-578, IR 588 | — | — | [diagnostics](../topics/diagnostics.md) |
| `OutputLoad` | The larger of the total output load and twice the larger leg, against the rated power. The name is ours. | IR 586 | — | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `OutputLoadL1` | Load on leg L1 of the output, against its rated power. The name is ours. | IR 587 | — | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `OutputLoadL2` | Load on leg L2 of the output, against its rated power. The name is ours. | IR 588 | — | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `IinvL1` | Current of the inverter on leg L1. The name is ours. | IR 546 | — | IR 546 | — | — | [diagnostics](../topics/diagnostics.md) |
| `IinvL2` | Current of the inverter on leg L2. The name is ours. | IR 547 | — | IR 547 | — | — | [diagnostics](../topics/diagnostics.md) |
| `IoutL1` | Current out of the backup output on leg L1. The name is ours. | IR 548 | — | IR 548 | — | — | [diagnostics](../topics/diagnostics.md) |
| `IoutL2` | Current out of the backup output on leg L2. The name is ours. | IR 549 | — | IR 549 | — | — | [diagnostics](../topics/diagnostics.md) |
| `IoutL1_copy` | The same value as IR 548. The name is ours. | IR 553 | — | IR 553 | — | — | [diagnostics](../topics/diagnostics.md) |
| `PoutTotal` | Power out of the backup output, both legs. The name is ours. | IR 527 | — | IR 527 | — | — | [diagnostics](../topics/diagnostics.md) |
| `PoutL1_raw` | Power out of the backup output on leg L1. The name is ours. | IR 536 | — | IR 536 | — | — | [diagnostics](../topics/diagnostics.md) |
| `PoutL2_raw` | Power out of the backup output on leg L2. The name is ours. | IR 537 | — | IR 537 | — | — | [diagnostics](../topics/diagnostics.md) |
| `PinvSigned` | Power of the inverter, both legs, with its sign. The name is ours. | IR 528 | — | IR 528 | — | — | [diagnostics](../topics/diagnostics.md) |
| `PinvL1_raw` | Power of the inverter on leg L1. The name is ours. | IR 538 | — | IR 538 | — | — | [diagnostics](../topics/diagnostics.md) |
| `PinvL2_raw` | Power of the inverter on leg L2. The name is ours. | IR 539 | — | IR 539 | — | — | [diagnostics](../topics/diagnostics.md) |
| `PbatSigned` | Power of the battery, as the control loop has it. The name is ours. | IR 529 | — | IR 529 | — | — | [diagnostics](../topics/diagnostics.md) |
| `GridCtL1_raw` | Raw current of the grid CT on leg L1. The name is ours. | IR 540 | — | IR 540 | — | — | [diagnostics](../topics/diagnostics.md) |
| `GridCtL2_raw` | Raw current of the grid CT on leg L2. The name is ours. | IR 541 | — | IR 541 | — | — | [diagnostics](../topics/diagnostics.md) |
| `VinvL1L2` | Voltage of the inverter between the legs. The name is ours. | IR 543 | — | IR 543 | — | — | [diagnostics](../topics/diagnostics.md) |
| `VinvL1N` | Voltage of the inverter on leg L1. The name is ours. | IR 544 | — | IR 544 | — | — | [diagnostics](../topics/diagnostics.md) |
| `VinvL2N` | Voltage of the inverter on leg L2. The name is ours. | IR 545 | — | IR 545 | — | — | [diagnostics](../topics/diagnostics.md) |
| `IbusConverter` | Current of the battery converter on its bus side. The name is ours. | IR 552 | — | IR 552 | — | — | [diagnostics](../topics/diagnostics.md) |
| `PpvInternal` | Power of one PV input, as the control loop has it. The name is ours. | IR 525-526 | — | IR 525-526 | — | — | [diagnostics](../topics/diagnostics.md) |
| `IpvInternal` | Current of one PV input, as the control loop has it. The name is ours. | IR 550-551 | — | IR 550-551 | — | — | [diagnostics](../topics/diagnostics.md) |
| `SoutTotal` | Apparent power of the backup output. The name is ours. | IR 530 | — | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `PgridInternal` | Grid power, as the control loop has it. The name is ours. | IR 542 | — | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `PgridL1_raw` | Grid power on leg L1. The name is ours. | IR 555 | — | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `PgridL2_raw` | Grid power on leg L2. The name is ours. | IR 556 | — | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `ChgCurrLimitBat` | The charge current limit that comes from the battery's side. The name is ours. | IR 581 | — | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `PgenPortLeg` | Power of one leg of the port that the generator, smart load and AC couple share. The name is ours. | IR 584-585 | — | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `EngineeringWord` | An internal word, for diagnosis only. The register file lists where each comes from. Two are understood: IR 583 is the signed Smart Load port power in W, and bit 2 of IR 597 says that the port has engaged. The name is ours. | IR 523-524, IR 532-535, IR 557-563, 577-578, IR 589, 594-595, 597, IR 583 | — | IR 530-535, IR 542, IR 555-556, 558-563, IR 581, 584-587, 589 | — | — | [diagnostics](../topics/diagnostics.md) |
| `PackProtection` | The battery pack's active protections, with the bits of its CAN frame 0x359. | IR 5000+30k x4 | IR 5000+30k x4 | IR 5000+30k x4 | IR 5000+30k x4 | — | [battery-packs](../topics/battery-packs.md) |
| `PackAlarm` | The battery pack's active alarms, with the bits of its CAN frame 0x359. | IR 5001+30k x4 | IR 5001+30k x4 | IR 5001+30k x4 | IR 5001+30k x4 | — | [battery-packs](../topics/battery-packs.md) |
| `PackStatus` | How many packs the stack has, and whether this pack may be charged and discharged. | IR 5002+30k x4 | IR 5002+30k x4 | IR 5002+30k x4 | IR 5002+30k x4 | — | [battery-packs](../topics/battery-packs.md) |
| `PackCapacity` | The battery pack's capacity. | **IR 5003+30k x4** | IR 5003+30k x4 | **IR 5003+30k x4** | **IR 5003+30k x4** | — | [battery-packs](../topics/battery-packs.md) |
| `PackChargeVolt` | The voltage the battery pack asks to be charged to. Fixed per cell count. | IR 5004+30k x4 | IR 5004+30k x4 | IR 5004+30k x4 | IR 5004+30k x4 | — | [battery-packs](../topics/battery-packs.md) |
| `PackMaxChgCurr` | The battery pack's charge-current limit. | IR 5005+30k x4 | IR 5005+30k x4 | IR 5005+30k x4 | IR 5005+30k x4 | — | [battery-packs](../topics/battery-packs.md) |
| `PackMaxDischgCurr` | The battery pack's discharge-current limit. | IR 5006+30k x4 | IR 5006+30k x4 | IR 5006+30k x4 | IR 5006+30k x4 | — | [battery-packs](../topics/battery-packs.md) |
| `PackDischgCutVolt` | The battery pack's discharge cut-off voltage. Fixed per cell count. | IR 5007+30k x4 | IR 5007+30k x4 | IR 5007+30k x4 | IR 5007+30k x4 | — | [battery-packs](../topics/battery-packs.md) |
| `PackVolt` | The battery pack's own voltage, finer than Vbat (IR 4). 0 means the slot is empty. | **IR 5008+30k x4** | **IR 5008+30k x4** | **IR 5008+30k x4** | **IR 5008+30k x4** | — | [battery-packs](../topics/battery-packs.md) |
| `PackCurrent` | The battery pack's current. Positive is charging. | **IR 5009+30k x4** | **IR 5009+30k x4** | **IR 5009+30k x4** | **IR 5009+30k x4** | — | [battery-packs](../topics/battery-packs.md) |
| `PackSOC_SOH` | The battery pack's state of charge and state of health. | **IR 5010+30k x4** | **IR 5010+30k x4** | **IR 5010+30k x4** | **IR 5010+30k x4** | — | [battery-packs](../topics/battery-packs.md) |
| `PackCycles` | The battery pack's cycle count. | **IR 5011+30k x4** | **IR 5011+30k x4** | **IR 5011+30k x4** | **IR 5011+30k x4** | — | [battery-packs](../topics/battery-packs.md) |
| `PackMaxCellTemp` | The battery pack's highest cell temperature, in steps of 1 °C. How it shows a negative value isn't tested. | **IR 5012+30k x4** | **IR 5012+30k x4** | **IR 5012+30k x4** | **IR 5012+30k x4** | — | [battery-packs](../topics/battery-packs.md) |
| `PackMinCellTemp` | The battery pack's lowest cell temperature, in steps of 1 °C. How it shows a negative value isn't tested. | **IR 5013+30k x4** | **IR 5013+30k x4** | **IR 5013+30k x4** | **IR 5013+30k x4** | — | [battery-packs](../topics/battery-packs.md) |
| `PackMaxCellVolt` | The battery pack's highest cell voltage. | **IR 5014+30k x4** | **IR 5014+30k x4** | **IR 5014+30k x4** | **IR 5014+30k x4** | — | [battery-packs](../topics/battery-packs.md) |
| `PackMinCellVolt` | The battery pack's lowest cell voltage. | **IR 5015+30k x4** | **IR 5015+30k x4** | **IR 5015+30k x4** | **IR 5015+30k x4** | — | [battery-packs](../topics/battery-packs.md) |
| `PackCellTempSensors` | Which temperature sensors read highest and lowest, counted from 1. | **IR 5016+30k x4** | **IR 5016+30k x4** | **IR 5016+30k x4** | **IR 5016+30k x4** | — | [battery-packs](../topics/battery-packs.md) |
| `PackCellNumbers` | Which cells have the highest and lowest voltage, counted from 1. | **IR 5017+30k x4** | **IR 5017+30k x4** | **IR 5017+30k x4** | **IR 5017+30k x4** | — | [battery-packs](../topics/battery-packs.md) |
| `PackFirmware` | The battery's firmware version: 0x0203 is Z02T03. | **IR 5018+30k x4** | **IR 5018+30k x4** | **IR 5018+30k x4** | **IR 5018+30k x4** | — | [battery-packs](../topics/battery-packs.md) |
| `PackName` | The battery pack's name in ASCII, two characters per register, the first in the low byte. Some batteries send their serial number, so treat it as private. The high byte of the last register isn't text: it is the pack number, from 0. | **IR 5019+30k x4** | **IR 5019+30k x4** | **IR 5019+30k x4** | **IR 5019+30k x4** | — | [battery-packs](../topics/battery-packs.md) |
| `GenVolt` | Voltage at the generator port. | **IR 121** | **IR 121** | **IR 121** | **IR 121** | **IR 3** | [generator](../topics/generator.md), [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `GenFreq` | Frequency at the generator port. | **IR 122** | **IR 122** | **IR 122** | **IR 122** | **IR 130** | [generator](../topics/generator.md), [gridboss-status](../topics/gridboss-status.md) |
| `GenPower` | Power at the GEN port. The port also carries AC-coupled PV, so it isn't always a generator's. | — | **IR 123** | — | **IR 123** | — | [generator](../topics/generator.md) |
| `Egen_day` | Today's energy at the GEN port, from the same power as GenPower. | — | **IR 124** | — | **IR 124** | **IR 50** | [generator](../topics/generator.md), [gridboss-energy](../topics/gridboss-energy.md) |
| `Egen_all` | Lifetime energy at the GEN port, counted as Egen_day. | — | **IR 125** | — | **IR 125** | **IR 84** | [generator](../topics/generator.md), [gridboss-energy](../topics/gridboss-energy.md) |
| `VgridL1N` | Split-phase grid voltage, L1 to neutral. | **IR 193** | **IR 140** | **IR 193** | IR 140 | — | [grid](../topics/grid.md), [arc-fault](../topics/arc-fault.md) |
| `VgridL2N` | Split-phase grid voltage, L2 to neutral. | **IR 194** | **IR 141** | **IR 194** | IR 141 | — | [grid](../topics/grid.md), [arc-fault](../topics/arc-fault.md) |
| `ACFirstActive` | 1 while the inverter's clock is inside any AC First window (HR 152-157). It compares only the clock and the windows, so it doesn't say that the grid is carrying the loads. | **IR 126 b8** | — | **IR 126 b8** | — | — | [generator](../topics/generator.md) |
| `AFCI_CurrCH1` | The arc-fault board's current for this PV channel. 0 with PV Arc off or no board. | IR 140 | — | IR 140 | — | — | [arc-fault](../topics/arc-fault.md) |
| `AFCI_CurrCH2` | The arc-fault board's current for this PV channel. 0 with PV Arc off or no board. | IR 141 | — | IR 141 | — | — | [arc-fault](../topics/arc-fault.md) |
| `AFCI_CurrCH3` | The arc-fault board's current for this PV channel. 0 with PV Arc off or no board. | IR 142 | — | IR 142 | — | — | [arc-fault](../topics/arc-fault.md) |
| `AFCI_CurrCH4` | The arc-fault board's current for this PV channel. 0 with PV Arc off or no board. | IR 143 | — | IR 143 | — | — | [arc-fault](../topics/arc-fault.md) |
| `AFCIFlag_ArcAlarm` | Latched arc alarm, bit n = channel n+1. Set when that channel's arc level exceeds HR 180, if the channel is enabled in HR 602. Raises W002 and nothing else. Clears on PV Arc Fault Clear, PV Arc off or a boot, not on link loss. | **IR 144 b0-3** | — | **IR 144 b0-3** | — | — | [arc-fault](../topics/arc-fault.md) |
| `AFCIFlag_SelfTestResult` | Per-channel self-test failure, by the Modbus PDF. Always 0 where we looked, as no code sets it. | IR 144 b4-7 | — | IR 144 b4-7 | — | — | [arc-fault](../topics/arc-fault.md) |
| `AFCI_ArcCH1` | The arc-fault board's real-time arc level for this PV channel, in the same (unnamed) unit as HR 180. | IR 145 | — | IR 145 | — | — | [arc-fault](../topics/arc-fault.md) |
| `AFCI_ArcCH2` | The arc-fault board's real-time arc level for this PV channel, in the same (unnamed) unit as HR 180. | IR 146 | IR 146? | IR 146 | — | — | [arc-fault](../topics/arc-fault.md) |
| `AFCI_ArcCH3` | The arc-fault board's real-time arc level for this PV channel, in the same (unnamed) unit as HR 180. | IR 147 | IR 147? | IR 147 | — | — | [arc-fault](../topics/arc-fault.md) |
| `AFCI_ArcCH4` | The arc-fault board's real-time arc level for this PV channel, in the same (unnamed) unit as HR 180. | IR 148 | IR 148? | IR 148 | — | — | [arc-fault](../topics/arc-fault.md) |
| `AFCI_MaxArcCH1` | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. | IR 149 | IR 149? | IR 149 | — | — | [arc-fault](../topics/arc-fault.md) |
| `AFCI_MaxArcCH2` | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. | IR 150 | IR 150? | IR 150 | — | — | [arc-fault](../topics/arc-fault.md) |
| `AFCI_MaxArcCH3` | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. | IR 151 | IR 151? | IR 151 | — | — | [arc-fault](../topics/arc-fault.md) |
| `AFCI_MaxArcCH4` | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. | IR 152 | IR 152? | IR 152 | — | — | [arc-fault](../topics/arc-fault.md) |
| `UptimeSeconds` | Free-running seconds counter that wraps at 65536. | IR 123 | — | IR 123 | — | — | [generator](../topics/generator.md) |
| `StatusBytes` | Two unrelated status bytes, both only read in the code. | IR 124 | — | IR 124 | — | — | [generator](../topics/generator.md) |
| `ArmFlags` | The App's own flags. First register: bit 8 remote stop contact, bit 12 quick charge running, bit 13 DSP link ready, bit 15 inside a generator charging window. Second: bit 3 firmware update running, bit 6 lithium battery full, bit 7 AC charge window, bit 8 AC First window. | IR 125 | — | IR 125 | — | — | [generator](../topics/generator.md) |
| `InvRecCurrLimit` | Two current limits, one byte each. Manufacturer debug data. | — | IR 142 | — | IR 142 | — | [arc-fault](../topics/arc-fault.md) |
| `DisChgCurrLimit` | Two current limits, one byte each. Manufacturer debug data. | — | IR 143 | — | IR 143 | — | [arc-fault](../topics/arc-fault.md) |
| `LimitReason` | Two debug codes, one byte each. The values are undocumented. | — | **IR 144** | — | IR 144 | — | [arc-fault](../topics/arc-fault.md) |
| `StatusPre_SubStatus` | Two debug status bytes. The values are undocumented. | — | **IR 145** | — | IR 145 | — | [arc-fault](../topics/arc-fault.md) |
| `GenRelayCount` | A count of changes on the hardware input that follows the generator / smart-port relay. | — | — | — | IR 146 | — | [arc-fault](../topics/arc-fault.md) |
| `RelayGridReason` | Two debug codes, one byte each. The notes list the values that are known. | — | IR 148 | — | IR 148 | — | [arc-fault](../topics/arc-fault.md) |
| `BatFWUpdateResult` | Result flags for five device types, read from the code only. | — | — | — | IR 149 | — | [arc-fault](../topics/arc-fault.md) |
| `DspStartFlags` | Internal flags set while the inverter starts up or updates its DSP, read from the code only. | — | — | — | IR 150 | — | [arc-fault](../topics/arc-fault.md) |
| `ArmEventCount` | Counts events in one module of the ARM firmware, 1 to 65534. Which events is not known. | — | — | — | IR 152 | — | [arc-fault](../topics/arc-fault.md) |
| `ParallelStartReason` | Why a parallel system isn't allowed to start (1-13). 2, 3 and 4 go with warnings 12, 13 and 15; the rest aren't decoded. | — | — | — | IR 151 | — | [arc-fault](../topics/arc-fault.md) |
| `ACSource` | Which source the unit has selected. 1 is also the fallback, so it doesn't prove the grid is up. | — | — | — | — | IR 126 | [gridboss-status](../topics/gridboss-status.md) |
| `ModelLow` | Low half of the 32-bit model code. Screens show the code in hex. The bit fields are listed separately. | **HR 0** | **HR 0** | HR 0 | **HR 0** | HR 0 | [identity](../topics/identity.md) |
| `GridDefaultSel` | The grid rule, which picks the grid-protection defaults that the unit loads. The name is ours; the Monitor Center calls it Rule. | HR 0 b0-4 | **HR 0 b0-4** | HR 0 b0-4 | HR 0 b0-4 | HR 0 b0-4 | [identity](../topics/identity.md) |
| `PowerRatingCode` | Which rated power the unit uses. The codes depend on the model. The name is ours; the Monitor Center calls it Power Rating. | **HR 0 b5-7** | **HR 0 b5-7** | HR 0 b5-7 | **HR 0 b5-7** | HR 0 b5-7 | [identity](../topics/identity.md) |
| `BatteryType` | The kind of battery. | **HR 0 b8-9** | **HR 0 b8-9** | **HR 0 b8-9** | **HR 0 b8-9** | HR 0 b8-9 | [identity](../topics/identity.md) |
| `LithiumType` | The brand of the lithium battery, which picks the protocol to talk to it. The names of the codes differ between sources. | **HR 0 b10-14** | **HR 0 b10-14** | **HR 0 b10-14** | **HR 0 b10-14** | HR 0 b10-14 | [identity](../topics/identity.md) |
| `LeadAcidCapacity` | The capacity of the lead-acid battery. Custom takes it from HR 147. | **HR 0 b10-14** | **HR 0 b10-14** | **HR 0 b10-14** | HR 0 b10-14 | HR 0 b10-14 | [identity](../topics/identity.md) |
| `ModelLow_b15` | A bit of unknown meaning. The name is ours. | HR 0 b15 | HR 0 b15 | HR 0 b15 | HR 0 b15 | HR 0 b15 | [identity](../topics/identity.md) |
| `ModelHigh` | High half of the 32-bit model code. Screens show the code in hex. The bit fields are listed separately. | **HR 1** | **HR 1** | HR 1 | **HR 1** | HR 1 | [identity](../topics/identity.md) |
| `AFCIPollEn` | Whether the unit measures the grid with a meter or with CTs, or on some models whether it polls the arc-fault board. The name is ours. | HR 1 b0 | **HR 1 b0** | HR 1 b0 | HR 1 b0 | HR 1 b0 | [identity](../topics/identity.md) |
| `MeterBrand` | The brand of the grid meter. | HR 1 b1-2 | **HR 1 b1-2** | HR 1 b1-2 | HR 1 b1-2 | HR 1 b1-2 | [identity](../topics/identity.md) |
| `ModelHigh_b3` | What it does differs by model. The name is ours. | HR 1 b3 | **HR 1 b3** | HR 1 b3 | **HR 1 b3** | HR 1 b3 | [identity](../topics/identity.md) |
| `ModelHigh_b15` | A bit of unknown meaning. The name is ours. | HR 1 b15 | HR 1 b15 | HR 1 b15 | HR 1 b15 | HR 1 b15 | [identity](../topics/identity.md) |
| `SN` | The unit's serial number: ten ASCII characters, two per register, the first in the low byte. Treat it as private, and as plain text: nothing uses the meaning of the characters. | **HR 2** | **HR 2** | **HR 2** | HR 2 | **HR 2** | [identity](../topics/identity.md) |
| `FWCode` | Four ASCII characters, two per register, the first in the low byte. It is the part of the firmware version before the dash. The name is ours. | **HR 7** | **HR 7** | **HR 7** | **HR 7** | **HR 7** | [identity](../topics/identity.md) |
| `SlaveVer` | Firmware version of the redundant (safety) CPU. | HR 9 b0-7 | HR 9 b0-7 | **HR 9 b0-7** | HR 9 b0-7 | HR 9 b0-7 | [identity](../topics/identity.md) |
| `ComVer` | Firmware version of the communication CPU (ARM), a constant of each build. It decides the unit of HR 176. | HR 9 b8-15 | HR 9 b8-15 | **HR 9 b8-15** | **HR 9 b8-15** | HR 9 b8-15 | [identity](../topics/identity.md) |
| `CntlVer` | Firmware version of the control CPU (DSP). Screens show it as two hex digits at the end of the version. | **HR 10 b0-7** | **HR 10 b0-7** | **HR 10 b0-7** | **HR 10 b0-7** | HR 10 b0-7 | [identity](../topics/identity.md) |
| `FWVer` | A constant 1 of unknown meaning. No screen shows it. | HR 10 b8-15 | HR 10 b8-15 | HR 10 b8-15 | HR 10 b8-15 | HR 10 b8-15 | [identity](../topics/identity.md) |
| `ResetSetting_EnergyRecordClr` | Clears the energy counters and the running time. Write 1 to run it. It is a command, not a stored bit. | HR 11 b0 | HR 11 b0 | HR 11 b0 | HR 11 b0 | HR 11 b0 | [commands](../topics/commands.md) |
| `ResetSetting_AlltoDefault` | Puts all settings back to their defaults. Write 1 to run it. It is a command, not a stored bit. | **HR 11 b1** | **HR 11 b1** | **HR 11 b1** | **HR 11 b1** | **HR 11 b1** | [commands](../topics/commands.md) |
| `ResetSetting_AdjRatioClr` | Puts the measurement corrections back to 1.0. Write 1 to run it. It is a command, not a stored bit. | HR 11 b2 | HR 11 b2 | HR 11 b2 | HR 11 b2 | HR 11 b2 | [commands](../topics/commands.md) |
| `ResetSetting_FaultRecordClr` | Clears the fault record. Write 1 to run it. It is a command, not a stored bit. | HR 11 b3 | HR 11 b3 | HR 11 b3 | HR 11 b3 | HR 11 b3 | [commands](../topics/commands.md) |
| `ResetSetting_MonitorData` | Clears the offline monitoring records, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit. | HR 11 b4 | HR 11 b4 | HR 11 b4 | HR 11 b4 | HR 11 b4 | [commands](../topics/commands.md) |
| `ResetSetting_BMSChgSWOn` | Asks the BMS to turn on its charge switch, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit. | HR 11 b5 | HR 11 b5 | HR 11 b5 | HR 11 b5 | HR 11 b5 | [commands](../topics/commands.md) |
| `ResetSetting_BMSDischgSWOn` | Asks the BMS to turn on its discharge switch, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit. | HR 11 b6 | HR 11 b6 | HR 11 b6 | HR 11 b6 | HR 11 b6 | [commands](../topics/commands.md) |
| `ResetSetting_InvReboot` | Restarts the unit. Write 1 to run it. It is a command, not a stored bit. | **HR 11 b7** | **HR 11 b7** | **HR 11 b7** | **HR 11 b7** | HR 11 b7 | [commands](../topics/commands.md) |
| `ResetSetting_rsvd` | Reserved. | HR 11 b8-15 | HR 11 b8-15 | HR 11 b8-15 | HR 11 b8-15 | HR 11 b8-15 | [commands](../topics/commands.md) |
| `Time_Year` | Year minus 2000. Set the six clock bytes together, with one 0x10 write. | **HR 12 b0-7** | **HR 12 b0-7** | **HR 12 b0-7** | **HR 12 b0-7** | **HR 12 b0-7** | [device-settings](../topics/device-settings.md) |
| `Time_Month` | Month. Set the six clock bytes together, with one 0x10 write. | **HR 12 b8-15** | **HR 12 b8-15** | **HR 12 b8-15** | **HR 12 b8-15** | **HR 12 b8-15** | [device-settings](../topics/device-settings.md) |
| `Time_Date` | Day of the month. Set the six clock bytes together, with one 0x10 write. | **HR 13 b0-7** | **HR 13 b0-7** | **HR 13 b0-7** | **HR 13 b0-7** | **HR 13 b0-7** | [device-settings](../topics/device-settings.md) |
| `Time_Hour` | Hour. Set the six clock bytes together, with one 0x10 write. | **HR 13 b8-15** | **HR 13 b8-15** | **HR 13 b8-15** | **HR 13 b8-15** | **HR 13 b8-15** | [device-settings](../topics/device-settings.md) |
| `Time_Minute` | Minute. Set the six clock bytes together, with one 0x10 write. | **HR 14 b0-7** | **HR 14 b0-7** | **HR 14 b0-7** | **HR 14 b0-7** | **HR 14 b0-7** | [device-settings](../topics/device-settings.md) |
| `Time_Second` | Second. Set the six clock bytes together, with one 0x10 write. | **HR 14 b8-15** | **HR 14 b8-15** | **HR 14 b8-15** | HR 14 b8-15 | **HR 14 b8-15** | [device-settings](../topics/device-settings.md) |
| `ComAddr` | The unit's own Modbus address. After a write it answers at the new one. | HR 15 | **HR 15** | HR 15 | HR 15 | HR 15 | [device-settings](../topics/device-settings.md) |
| `Language` | Language of the display, by the Modbus PDF. Nothing that was traced reads it, and the names of the codes are unproven. | HR 16 | HR 16 | HR 16 | HR 16 | HR 16 | [device-settings](../topics/device-settings.md) |
| `PVInputModel` | How the PV inputs are wired. | **HR 20** | **HR 20** | **HR 20** | **HR 20** | — | [pv](../topics/pv.md) |
| `FuncEn_EPSEn` | Enables the backup output. | HR 21 b0 | **HR 21 b0** | HR 21 b0 | **HR 21 b0** | HR 21 b0 | [function-switches](../topics/function-switches.md) |
| `FuncEn_OVFLoadDerateEn` | Lowers the power at high grid frequency, by the Modbus PDF. | HR 21 b1 | **HR 21 b1** | HR 21 b1 | HR 21 b1 | HR 21 b1 | [function-switches](../topics/function-switches.md) |
| `FuncEn_DRMSEn` | Enables demand response, by the Modbus PDF. | HR 21 b2 | HR 21 b2 | HR 21 b2 | HR 21 b2 | HR 21 b2 | [function-switches](../topics/function-switches.md) |
| `FuncEn_LVRTEn` | Enables low-voltage ride-through, by the Modbus PDF. | HR 21 b3 | HR 21 b3 | HR 21 b3 | HR 21 b3 | HR 21 b3 | [function-switches](../topics/function-switches.md) |
| `FuncEn_AntiIslandEn` | Enables anti-islanding protection, by the Modbus PDF. | HR 21 b4 | HR 21 b4 | HR 21 b4 | HR 21 b4 | HR 21 b4 | [function-switches](../topics/function-switches.md) |
| `FuncEn_NeutralDetectEn` | Enables the check of the neutral or ground connection, by the Modbus PDF. | HR 21 b5 | **HR 21 b5** | HR 21 b5 | **HR 21 b5** | HR 21 b5 | [function-switches](../topics/function-switches.md) |
| `FuncEn_GridOnPowerSSEn` | Raises the power slowly after connecting to the grid, by the Modbus PDF. | HR 21 b6 | **HR 21 b6** | HR 21 b6 | HR 21 b6 | HR 21 b6 | [function-switches](../topics/function-switches.md) |
| `FuncEn_ACChargeEn` | Lets the grid charge the battery. | HR 21 b7 | **HR 21 b7** | HR 21 b7 | **HR 21 b7** | HR 21 b7 | [function-switches](../topics/function-switches.md) |
| `FuncEn_SWSeamlesslyEn` | Switches to backup output without a gap when the grid fails. | HR 21 b8 | **HR 21 b8** | HR 21 b8 | **HR 21 b8** | HR 21 b8 | [function-switches](../topics/function-switches.md) |
| `FuncEn_SetToStandby` | The run state. | **HR 21 b9** | **HR 21 b9** | **HR 21 b9** | **HR 21 b9** | HR 21 b9 | [function-switches](../topics/function-switches.md) |
| `FuncEn_ForcedDischgEn` | Enables forced discharge in its time windows (HR 82-89). | HR 21 b10 | **HR 21 b10** | HR 21 b10 | **HR 21 b10** | HR 21 b10 | [function-switches](../topics/function-switches.md) |
| `FuncEn_ForcedChgEn` | Charges the battery from PV first. The Modbus PDF calls it forced charging. | HR 21 b11 | **HR 21 b11** | HR 21 b11 | **HR 21 b11** | HR 21 b11 | [function-switches](../topics/function-switches.md) |
| `FuncEn_ISOEn` | Checks the insulation resistance of the PV strings. | **HR 21 b12** | HR 21 b12 | **HR 21 b12** | HR 21 b12 | HR 21 b12 | [function-switches](../topics/function-switches.md) |
| `FuncEn_GFCIEn` | Enables ground-fault (GFCI) detection, by the Modbus PDF. | HR 21 b13 | HR 21 b13 | HR 21 b13 | HR 21 b13 | HR 21 b13 | [function-switches](../topics/function-switches.md) |
| `FuncEn_DCIEn` | Enables the DC-injection check, by the Modbus PDF. | HR 21 b14 | HR 21 b14 | HR 21 b14 | HR 21 b14 | HR 21 b14 | [function-switches](../topics/function-switches.md) |
| `FuncEn_FeedInGridEn` | Allows export to the grid. | HR 21 b15 | **HR 21 b15** | HR 21 b15 | **HR 21 b15** | HR 21 b15 | [function-switches](../topics/function-switches.md) |
| `StartPVVolt` | The PV voltage at which the unit starts to use PV. | — | **HR 22** | — | **HR 22** | HR 22 | [pv](../topics/pv.md) |
| `ConnectTime` | How long the grid must stay within its limits (HR 25-28) before the unit first connects. | HR 23 | **HR 23** | HR 23 | HR 23 | HR 23 | [grid-protection](../topics/grid-protection.md) |
| `ReconnectTime` | How long the unit waits after a grid trip before it connects again. | HR 24 | **HR 24** | HR 24 | HR 24 | HR 24 | [grid-protection](../topics/grid-protection.md) |
| `GridVoltConnLow` | The grid voltage must be above this for the unit to connect. | HR 25 | **HR 25** | HR 25 | HR 25 | HR 25 | [grid-protection](../topics/grid-protection.md) |
| `GridVoltConnHigh` | The grid voltage must be below this for the unit to connect. | HR 26 | **HR 26** | HR 26 | HR 26 | HR 26 | [grid-protection](../topics/grid-protection.md) |
| `GridFreqConnLow` | The grid frequency must be above this for the unit to connect. | HR 27 | **HR 27** | HR 27 | HR 27 | HR 27 | [grid-protection](../topics/grid-protection.md) |
| `GridFreqConnHigh` | The grid frequency must be below this for the unit to connect. | HR 28 | **HR 28** | HR 28 | HR 28 | HR 28 | [grid-protection](../topics/grid-protection.md) |
| `GridVoltLimit1Low` | The unit trips when the voltage stays below this for the level 1 trip time (HR 31). | HR 29 | **HR 29** | HR 29 | HR 29 | HR 29 | [grid-protection](../topics/grid-protection.md) |
| `GridVoltLimit1High` | The unit trips when the voltage stays above this for the level 1 trip time (HR 32). | HR 30 | **HR 30** | HR 30 | HR 30 | HR 30 | [grid-protection](../topics/grid-protection.md) |
| `GridVoltLimit1LowTime` | How long the voltage must stay past the level 1 trip point (HR 29) before the unit trips. | HR 31 | **HR 31** | HR 31 | HR 31 | **HR 31** | [grid-protection](../topics/grid-protection.md) |
| `GridVoltLimit1HighTime` | How long the voltage must stay past the level 1 trip point (HR 30) before the unit trips. | HR 32 | **HR 32** | HR 32 | HR 32 | **HR 32** | [grid-protection](../topics/grid-protection.md) |
| `GridVoltLimit2Low` | The unit trips when the voltage stays below this for the level 2 trip time (HR 35). | HR 33 | **HR 33** | HR 33 | HR 33 | HR 33 | [grid-protection](../topics/grid-protection.md) |
| `GridVoltLimit2High` | The unit trips when the voltage stays above this for the level 2 trip time (HR 36). | HR 34 | **HR 34** | HR 34 | HR 34 | HR 34 | [grid-protection](../topics/grid-protection.md) |
| `GridVoltLimit2LowTime` | How long the voltage must stay past the level 2 trip point (HR 33) before the unit trips. | HR 35 | **HR 35** | HR 35 | HR 35 | **HR 35** | [grid-protection](../topics/grid-protection.md) |
| `GridVoltLimit2HighTime` | How long the voltage must stay past the level 2 trip point (HR 34) before the unit trips. | HR 36 | **HR 36** | HR 36 | HR 36 | **HR 36** | [grid-protection](../topics/grid-protection.md) |
| `GridVoltLimit3Low` | The unit trips when the voltage stays below this for the level 3 trip time (HR 39). | HR 37 | **HR 37** | HR 37 | HR 37 | HR 37 | [grid-protection](../topics/grid-protection.md) |
| `GridVoltLimit3High` | The unit trips when the voltage stays above this for the level 3 trip time (HR 40). | HR 38 | **HR 38** | HR 38 | HR 38 | HR 38 | [grid-protection](../topics/grid-protection.md) |
| `GridVoltLimit3LowTime` | How long the voltage must stay past the level 3 trip point (HR 37) before the unit trips. | HR 39 | **HR 39** | HR 39 | HR 39 | **HR 39** | [grid-protection](../topics/grid-protection.md) |
| `GridVoltLimit3HighTime` | How long the voltage must stay past the level 3 trip point (HR 38) before the unit trips. | HR 40 | **HR 40** | HR 40 | HR 40 | **HR 40** | [grid-protection](../topics/grid-protection.md) |
| `GridVoltMovAvgHigh` | Over-voltage trip point for a moving average of the grid voltage. | — | **HR 41** | — | HR 41 | HR 41 | [grid-protection](../topics/grid-protection.md) |
| `GridFreqLimit1Low` | The unit trips when the frequency stays below this for the level 1 trip time (HR 44). | HR 42 | **HR 42** | HR 42 | HR 42 | HR 42 | [grid-protection](../topics/grid-protection.md) |
| `GridFreqLimit1High` | The unit trips when the frequency stays above this for the level 1 trip time (HR 45). | HR 43 | **HR 43** | HR 43 | HR 43 | HR 43 | [grid-protection](../topics/grid-protection.md) |
| `GridFreqLimit1LowTime` | How long the frequency must stay past the level 1 trip point (HR 42) before the unit trips. | HR 44 | **HR 44** | HR 44 | HR 44 | **HR 44** | [grid-protection](../topics/grid-protection.md) |
| `GridFreqLimit1HighTime` | How long the frequency must stay past the level 1 trip point (HR 43) before the unit trips. | HR 45 | **HR 45** | HR 45 | HR 45 | **HR 45** | [grid-protection](../topics/grid-protection.md) |
| `GridFreqLimit2Low` | The unit trips when the frequency stays below this for the level 2 trip time (HR 48). | HR 46 | **HR 46** | HR 46 | HR 46 | HR 46 | [grid-protection](../topics/grid-protection.md) |
| `GridFreqLimit2High` | The unit trips when the frequency stays above this for the level 2 trip time (HR 49). | HR 47 | **HR 47** | HR 47 | HR 47 | HR 47 | [grid-protection](../topics/grid-protection.md) |
| `GridFreqLimit2LowTime` | How long the frequency must stay past the level 2 trip point (HR 46) before the unit trips. | HR 48 | **HR 48** | HR 48 | HR 48 | **HR 48** | [grid-protection](../topics/grid-protection.md) |
| `GridFreqLimit2HighTime` | How long the frequency must stay past the level 2 trip point (HR 47) before the unit trips. | HR 49 | **HR 49** | HR 49 | HR 49 | **HR 49** | [grid-protection](../topics/grid-protection.md) |
| `GridFreqLimit3Low` | The unit trips when the frequency stays below this for the level 3 trip time (HR 52). | HR 50 | **HR 50** | HR 50 | HR 50 | HR 50 | [grid-protection](../topics/grid-protection.md) |
| `GridFreqLimit3High` | The unit trips when the frequency stays above this for the level 3 trip time (HR 53). | HR 51 | **HR 51** | HR 51 | HR 51 | HR 51 | [grid-protection](../topics/grid-protection.md) |
| `GridFreqLimit3LowTime` | How long the frequency must stay past the level 3 trip point (HR 50) before the unit trips. | HR 52 | **HR 52** | HR 52 | HR 52 | **HR 52** | [grid-protection](../topics/grid-protection.md) |
| `GridFreqLimit3HighTime` | How long the frequency must stay past the level 3 trip point (HR 51) before the unit trips. | HR 53 | **HR 53** | HR 53 | HR 53 | **HR 53** | [grid-protection](../topics/grid-protection.md) |
| `MaxQPercentForQV` | The largest reactive power of the Q(V) curve, in % of rated power. | — | HR 54 | — | HR 54 | HR 54 | [grid-protection](../topics/grid-protection.md) |
| `V1L` | The first under-voltage point of the Q(V) curve. | — | HR 55 | — | HR 55 | HR 55 | [grid-protection](../topics/grid-protection.md) |
| `V2L` | The second under-voltage point of the Q(V) curve. | — | HR 56 | — | HR 56 | HR 56 | [grid-protection](../topics/grid-protection.md) |
| `V1H` | The first over-voltage point of the Q(V) curve. | — | HR 57 | — | HR 57 | HR 57 | [grid-protection](../topics/grid-protection.md) |
| `V2H` | The second over-voltage point of the Q(V) curve. | — | HR 58 | — | HR 58 | HR 58 | [grid-protection](../topics/grid-protection.md) |
| `ReactivePowerCMDType` | How the unit chooses its reactive power. | HR 59 | **HR 59** | HR 59 | HR 59 | HR 59 | [grid-protection](../topics/grid-protection.md) |
| `ActivePowerPercentCMD` | The most active power the unit puts out, in % of rated power. | HR 60 | **HR 60** | HR 60 | HR 60 | HR 60 | [grid-protection](../topics/grid-protection.md) |
| `ReactivePowerPercentCMD` | The reactive power for modes 4 and 5 of HR 59, in % of rated power. | HR 61 | **HR 61** | HR 61 | HR 61 | HR 61 | [grid-protection](../topics/grid-protection.md) |
| `PFCMD` | The power factor for mode 1 of HR 59. 750-1000 is one direction and 1750-2000 the other, where 1000 and 2000 are a power factor of 1. | HR 62 | **HR 62** | HR 62 | HR 62 | HR 62 | [grid-protection](../topics/grid-protection.md) |
| `PowerSoftStartSlope` | How fast the output power rises after the unit connects. | HR 63 | **HR 63** | HR 63 | HR 63 | HR 63 | [inverter-power](../topics/inverter-power.md) |
| `ChargePowerPercentCMD` | The most charging power, in % of rated power. | HR 64 | HR 64 | HR 64 | HR 64 | HR 64 | [schedules](../topics/schedules.md) |
| `DischgPowerPercentCMD` | The most discharging power, in % of rated power. | HR 65 | HR 65 | HR 65 | HR 65 | HR 65 | [schedules](../topics/schedules.md) |
| `ACChgPowerCMD` | The most power taken from the grid to charge the battery. | HR 66 | **HR 66** | HR 66 | **HR 66** | HR 66 | [schedules](../topics/schedules.md) |
| `ACChgSOCLimit` | The SOC at which charging from the grid stops. | — | **HR 67** | — | **HR 67** | HR 67 | [schedules](../topics/schedules.md) |
| `ACChgStartHour` | The hour at which AC charge window 1 starts. | **HR 68 b0-7** | **HR 68 b0-7** | **HR 68 b0-7** | **HR 68 b0-7** | HR 68 b0-7 | [schedules](../topics/schedules.md) |
| `ACChgStartMinute` | The minute at which AC charge window 1 starts. | **HR 68 b8-15** | **HR 68 b8-15** | **HR 68 b8-15** | **HR 68 b8-15** | HR 68 b8-15 | [schedules](../topics/schedules.md) |
| `ACChgEndHour` | The hour at which AC charge window 1 ends. | **HR 69 b0-7** | **HR 69 b0-7** | **HR 69 b0-7** | **HR 69 b0-7** | HR 69 b0-7 | [schedules](../topics/schedules.md) |
| `ACChgEndMinute` | The minute at which AC charge window 1 ends. | **HR 69 b8-15** | **HR 69 b8-15** | **HR 69 b8-15** | **HR 69 b8-15** | HR 69 b8-15 | [schedules](../topics/schedules.md) |
| `ACChgStartHour1` | The hour at which AC charge window 2 starts. | **HR 70 b0-7** | **HR 70 b0-7** | **HR 70 b0-7** | **HR 70 b0-7** | HR 70 b0-7 | [schedules](../topics/schedules.md) |
| `ACChgStartMinute1` | The minute at which AC charge window 2 starts. | **HR 70 b8-15** | **HR 70 b8-15** | **HR 70 b8-15** | **HR 70 b8-15** | HR 70 b8-15 | [schedules](../topics/schedules.md) |
| `ACChgEndHour1` | The hour at which AC charge window 2 ends. | **HR 71 b0-7** | **HR 71 b0-7** | **HR 71 b0-7** | **HR 71 b0-7** | HR 71 b0-7 | [schedules](../topics/schedules.md) |
| `ACChgEndMinute1` | The minute at which AC charge window 2 ends. | **HR 71 b8-15** | **HR 71 b8-15** | **HR 71 b8-15** | **HR 71 b8-15** | HR 71 b8-15 | [schedules](../topics/schedules.md) |
| `ACChgStartHour2` | The hour at which AC charge window 3 starts. | **HR 72 b0-7** | **HR 72 b0-7** | **HR 72 b0-7** | **HR 72 b0-7** | HR 72 b0-7 | [schedules](../topics/schedules.md) |
| `ACChgStartMinute2` | The minute at which AC charge window 3 starts. | **HR 72 b8-15** | **HR 72 b8-15** | **HR 72 b8-15** | **HR 72 b8-15** | HR 72 b8-15 | [schedules](../topics/schedules.md) |
| `ACChgEndHour2` | The hour at which AC charge window 3 ends. | **HR 73 b0-7** | **HR 73 b0-7** | **HR 73 b0-7** | **HR 73 b0-7** | HR 73 b0-7 | [schedules](../topics/schedules.md) |
| `ACChgEndMinute2` | The minute at which AC charge window 3 ends. | **HR 73 b8-15** | **HR 73 b8-15** | **HR 73 b8-15** | **HR 73 b8-15** | HR 73 b8-15 | [schedules](../topics/schedules.md) |
| `ChgFirstPowerCMD` | The most PV power that charges the battery ahead of the loads. | — | **HR 74** | — | **HR 74** | HR 74 | [schedules](../topics/schedules.md) |
| `ChgFirstSOCLimit` | The SOC at which PV stops charging the battery ahead of the loads. | HR 75 | **HR 75** | HR 75 | **HR 75** | HR 75 | [schedules](../topics/schedules.md) |
| `ChgFirstStartHour` | The hour at which PV charge priority window 1 starts. | — | **HR 76 b0-7** | — | **HR 76 b0-7** | HR 76 b0-7 | [schedules](../topics/schedules.md) |
| `ChgFirstStartMinute` | The minute at which PV charge priority window 1 starts. | — | **HR 76 b8-15** | — | **HR 76 b8-15** | HR 76 b8-15 | [schedules](../topics/schedules.md) |
| `ChgFirstEndHour` | The hour at which PV charge priority window 1 ends. | — | **HR 77 b0-7** | — | **HR 77 b0-7** | HR 77 b0-7 | [schedules](../topics/schedules.md) |
| `ChgFirstEndMinute` | The minute at which PV charge priority window 1 ends. | — | **HR 77 b8-15** | — | **HR 77 b8-15** | HR 77 b8-15 | [schedules](../topics/schedules.md) |
| `ChgFirstStartHour1` | The hour at which PV charge priority window 2 starts. | — | **HR 78 b0-7** | — | **HR 78 b0-7** | HR 78 b0-7 | [schedules](../topics/schedules.md) |
| `ChgFirstStartMinute1` | The minute at which PV charge priority window 2 starts. | — | **HR 78 b8-15** | — | **HR 78 b8-15** | HR 78 b8-15 | [schedules](../topics/schedules.md) |
| `ChgFirstEndHour1` | The hour at which PV charge priority window 2 ends. | — | **HR 79 b0-7** | — | **HR 79 b0-7** | HR 79 b0-7 | [schedules](../topics/schedules.md) |
| `ChgFirstEndMinute1` | The minute at which PV charge priority window 2 ends. | — | **HR 79 b8-15** | — | **HR 79 b8-15** | HR 79 b8-15 | [schedules](../topics/schedules.md) |
| `ChgFirstStartHour2` | The hour at which PV charge priority window 3 starts. | — | **HR 80 b0-7** | — | **HR 80 b0-7** | HR 80 b0-7 | [schedules](../topics/schedules.md) |
| `ChgFirstStartMinute2` | The minute at which PV charge priority window 3 starts. | — | **HR 80 b8-15** | — | **HR 80 b8-15** | HR 80 b8-15 | [schedules](../topics/schedules.md) |
| `ChgFirstEndHour2` | The hour at which PV charge priority window 3 ends. | — | **HR 81 b0-7** | — | **HR 81 b0-7** | HR 81 b0-7 | [schedules](../topics/schedules.md) |
| `ChgFirstEndMinute2` | The minute at which PV charge priority window 3 ends. | — | **HR 81 b8-15** | — | **HR 81 b8-15** | HR 81 b8-15 | [schedules](../topics/schedules.md) |
| `ForcedDischgPowerCMD` | The most power of a forced discharge. | — | **HR 82** | — | **HR 82** | HR 82 | [schedules](../topics/schedules.md) |
| `ForcedDischgSOCLimit` | The SOC at which a forced discharge stops. | — | **HR 83** | — | **HR 83** | HR 83 | [schedules](../topics/schedules.md) |
| `ForcedDischgStartHour` | The hour at which forced discharge window 1 starts. | — | **HR 84 b0-7** | — | **HR 84 b0-7** | HR 84 b0-7 | [schedules](../topics/schedules.md) |
| `ForcedDischgStartMinute` | The minute at which forced discharge window 1 starts. | — | **HR 84 b8-15** | — | **HR 84 b8-15** | HR 84 b8-15 | [schedules](../topics/schedules.md) |
| `ForcedDischgEndHour` | The hour at which forced discharge window 1 ends. | — | **HR 85 b0-7** | — | **HR 85 b0-7** | HR 85 b0-7 | [schedules](../topics/schedules.md) |
| `ForcedDischgEndMinute` | The minute at which forced discharge window 1 ends. | — | **HR 85 b8-15** | — | **HR 85 b8-15** | HR 85 b8-15 | [schedules](../topics/schedules.md) |
| `ForcedDischgStartHour1` | The hour at which forced discharge window 2 starts. | — | **HR 86 b0-7** | — | **HR 86 b0-7** | HR 86 b0-7 | [schedules](../topics/schedules.md) |
| `ForcedDischgStartMinute1` | The minute at which forced discharge window 2 starts. | — | **HR 86 b8-15** | — | **HR 86 b8-15** | HR 86 b8-15 | [schedules](../topics/schedules.md) |
| `ForcedDischgEndHour1` | The hour at which forced discharge window 2 ends. | — | **HR 87 b0-7** | — | **HR 87 b0-7** | HR 87 b0-7 | [schedules](../topics/schedules.md) |
| `ForcedDischgEndMinute1` | The minute at which forced discharge window 2 ends. | — | **HR 87 b8-15** | — | **HR 87 b8-15** | HR 87 b8-15 | [schedules](../topics/schedules.md) |
| `ForcedDischgStartHour2` | The hour at which forced discharge window 3 starts. | — | **HR 88 b0-7** | — | **HR 88 b0-7** | HR 88 b0-7 | [schedules](../topics/schedules.md) |
| `ForcedDischgStartMinute2` | The minute at which forced discharge window 3 starts. | — | **HR 88 b8-15** | — | **HR 88 b8-15** | HR 88 b8-15 | [schedules](../topics/schedules.md) |
| `ForcedDischgEndHour2` | The hour at which forced discharge window 3 ends. | — | **HR 89 b0-7** | — | **HR 89 b0-7** | HR 89 b0-7 | [schedules](../topics/schedules.md) |
| `ForcedDischgEndMinute2` | The minute at which forced discharge window 3 ends. | — | **HR 89 b8-15** | — | **HR 89 b8-15** | HR 89 b8-15 | [schedules](../topics/schedules.md) |
| `EPSVoltageSet` | The voltage of the off-grid (EPS) output. Only the listed values are accepted. | **HR 90** | **HR 90** | **HR 90** | **HR 90** | HR 90 | [off-grid-output](../topics/off-grid-output.md) |
| `EPSFreqSet` | The frequency of the off-grid (EPS) output. | **HR 91** | **HR 91** | **HR 91** | **HR 91** | HR 91 | [off-grid-output](../topics/off-grid-output.md) |
| `LockInGridVForPFCurve` | The power factor curve starts above this grid voltage. | — | HR 92 | — | HR 92 | HR 92 | [reactive-power](../topics/reactive-power.md) |
| `LockOutGridVForPFCurve` | The power factor curve stops below this grid voltage. | — | HR 93 | — | HR 93 | HR 93 | [reactive-power](../topics/reactive-power.md) |
| `LockInPowerForQVCurve` | The Q(V) curve starts above this output power. | — | HR 94 | — | HR 94 | HR 94 | [reactive-power](../topics/reactive-power.md) |
| `LockOutPowerForQVCurve` | The Q(V) curve stops below this output power. | — | HR 95 | — | HR 95 | HR 95 | [reactive-power](../topics/reactive-power.md) |
| `DelayTimeForQVCurve` | How long the Q(V) curve waits before it responds. | — | HR 96 | — | HR 96 | HR 96 | [reactive-power](../topics/reactive-power.md) |
| `DelayTimeForOverFDerate` | How slowly the active power follows a high grid frequency. | — | HR 97 | — | HR 97 | HR 97 | [reactive-power](../topics/reactive-power.md) |
| `ChargeVoltRef_holding` | The lead-acid charge (absorb) voltage. | **HR 99** | **HR 99** | **HR 99** | **HR 99** | HR 99 | [battery-setup](../topics/battery-setup.md) |
| `CutVoltForDischg` | Off grid, the battery stops discharging at this voltage. It counts only when discharge is controlled by voltage. | **HR 100** | **HR 100** | **HR 100** | **HR 100** | HR 100 | [battery-setup](../topics/battery-setup.md) |
| `ChargeCurr` | The most battery charging current, for lithium and lead-acid. | **HR 101** | **HR 101** | **HR 101** | **HR 101** | HR 101 | [battery-setup](../topics/battery-setup.md) |
| `DischgCurr` | The most battery discharging current. | **HR 102** | **HR 102** | **HR 102** | **HR 102** | HR 102 | [battery-setup](../topics/battery-setup.md) |
| `FloatChargeVolt` | The lead-acid float voltage. | **HR 144** | **HR 144** | **HR 144** | **HR 144** | HR 144 | [battery-setup](../topics/battery-setup.md) |
| `DischgChgSWCMD` | Flips the direction of the battery power, by the Modbus PDF. No model takes a write or shows an effect. | — | HR 104 | — | HR 104 | HR 104 | [discharge-limits](../topics/discharge-limits.md) |
| `EOD` | With the grid present, the battery stops discharging at this SOC. The voltage form is HR 169. | **HR 105** | **HR 105** | **HR 105** | **HR 105** | HR 105 | [discharge-limits](../topics/discharge-limits.md) |
| `TemprLowerLimitDischg` | The lowest battery temperature for discharging. It is for lead-acid batteries, by the Modbus PDF. | HR 106 | HR 106 | HR 106 | HR 106 | HR 106 | [battery-setup](../topics/battery-setup.md) |
| `TemprUpperLimitDischg` | The highest battery temperature for discharging. It is for lead-acid batteries, by the Modbus PDF. | HR 107 | HR 107 | HR 107 | HR 107 | HR 107 | [battery-setup](../topics/battery-setup.md) |
| `TemprLowerLimitChg` | The lowest battery temperature for charging. It is for lead-acid batteries, by the Modbus PDF. | HR 108 | HR 108 | HR 108 | HR 108 | HR 108 | [battery-setup](../topics/battery-setup.md) |
| `TemprUpperLimitChg` | The highest battery temperature for charging. It is for lead-acid batteries, by the Modbus PDF. | HR 109 | HR 109 | HR 109 | HR 109 | HR 109 | [battery-setup](../topics/battery-setup.md) |
| `FunctionEn1_ubPVGridOffEn` | Lets the inverter supply its off-grid output from PV alone, with no battery. | **HR 110 b0** | **HR 110 b0** | **HR 110 b0** | HR 110 b0 | HR 110 b0 | [function-switches](../topics/function-switches.md) |
| `FunctionEn1_ubFastZeroExport` | Tightens the control that keeps power from being exported. | HR 110 b1 | **HR 110 b1** | HR 110 b1 | **HR 110 b1** | HR 110 b1 | [function-switches](../topics/function-switches.md) |
| `FunctionEn1_ubMicroGridEn` | For a generator wired to the grid terminal. | HR 110 b2 | **HR 110 b2** | HR 110 b2 | **HR 110 b2** | HR 110 b2 | [function-switches](../topics/function-switches.md) |
| `FunctionEn1_ubBatShared` | The units of a parallel system share one battery bank. | **HR 110 b3** | **HR 110 b3** | **HR 110 b3** | HR 110 b3 | HR 110 b3 | [function-switches](../topics/function-switches.md) |
| `FunctionEn1_ubChgLastEn` | Battery charging gets PV power last. | HR 110 b4 | **HR 110 b4** | HR 110 b4 | **HR 110 b4** | HR 110 b4 | [function-switches](../topics/function-switches.md) |
| `FunctionEn1_CTSampleRatio` | The winding ratio of the grid CT. | **HR 110 b5-6** | **HR 110 b5-6** | **HR 110 b5-6** | **HR 110 b5-6** | HR 110 b5-6 | [function-switches](../topics/function-switches.md) |
| `FunctionEn1_b7` | Enables the buzzer. The Modbus PDF doesn't name this bit. | **HR 110 b7** | — | **HR 110 b7** | — | HR 110 b7 | [function-switches](../topics/function-switches.md) |
| `FunctionEn1_b10` | Enables hybrid mode. The Modbus PDF doesn't name this bit. | HR 110 b10 | HR 110 b10 | HR 110 b10 | HR 110 b10 | HR 110 b10 | [function-switches](../topics/function-switches.md) |
| `FunctionEn1_PVCTSampleRatio` | The winding ratio of a CT on the PV side, by the Modbus PDF. | HR 110 b12-13 | — | HR 110 b12-13 | — | HR 110 b12-13 | [function-switches](../topics/function-switches.md) |
| `FunctionEn1_b14` | Saves power by switching off an idle off-grid output. The Modbus PDF doesn't name this bit. | **HR 110 b14** | — | **HR 110 b14** | — | HR 110 b14 | [function-switches](../topics/function-switches.md) |
| `OffGridMode` | Runs from PV and battery, with the grid as a backup only. It isn't a grid outage. The Modbus PDF doesn't name this bit. | — | **HR 110 b14** | — | **HR 110 b14** | — | [function-switches](../topics/function-switches.md) |
| `FunctionEn1_b15` | Switches to bypass once the battery is down to the on-grid cut-off while AC charging is off. The Modbus PDF doesn't name this bit. | **HR 110 b15** | HR 110 b15 | **HR 110 b15** | HR 110 b15 | HR 110 b15 | [function-switches](../topics/function-switches.md) |
| `SetSystemType` | This unit's role in a parallel system. The codes depend on the model. | **HR 112** | **HR 112** | **HR 112** | **HR 112** | HR 112 | [parallel](../topics/parallel.md) |
| `SetComposedPhase` | This unit's output phase in a three-phase parallel system. 0 is unset. | **HR 113** | **HR 113** | **HR 113** | **HR 113** | HR 113 | [parallel](../topics/parallel.md) |
| `ClearFunction` | Writing 1 clears the fault code of the parallel system, by the Modbus PDF. EG4's site has it as the Clear Function button. | — | **HR 114** | — | HR 114 | HR 114 | [discharge-limits](../topics/discharge-limits.md) |
| `OVFDerateStartPoint` | Power falls above this grid frequency. | — | HR 115 | — | HR 115 | HR 115 | [discharge-limits](../topics/discharge-limits.md) |
| `PtoUserStartdischg` | The battery starts discharging for the loads once the grid import is above this. | — | **HR 116** | — | **HR 116** | HR 116 | [discharge-limits](../topics/discharge-limits.md) |
| `VbatStartDerating` | Below this voltage the discharge power of a lead-acid battery is reduced. | — | **HR 118** | — | HR 118 | HR 118 | [discharge-limits](../topics/discharge-limits.md) |
| `wCT_PowerOffset` | Added to the power that the grid CT measures. Import is positive. | **HR 119** | **HR 119** | **HR 119** | **HR 119** | HR 119 | [discharge-limits](../topics/discharge-limits.md) |
| `Q2_QV` | The reactive power at an inner point of the Q(V) curve. The Modbus PDF gives 0.1 V, which doesn't fit what a write accepts. | — | HR 121 | — | HR 121 | HR 121 | [reactive-power](../topics/reactive-power.md) |
| `OVFDerateEndPoint` | The grid frequency at which the derating ends. | — | HR 124 | — | HR 124 | HR 124 | [reactive-power](../topics/reactive-power.md) |
| `SOCLowLimitForEPSDischg` | Off grid, the battery stops discharging at this SOC. The voltage form is HR 100. | **HR 125** | **HR 125** | **HR 125** | **HR 125** | HR 125 | [reactive-power](../topics/reactive-power.md) |
| `OptimalChg_DisChg_Time0_7` | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. | HR 126 | HR 126 | HR 126 | HR 126 | HR 126 | [ac-charge](../topics/ac-charge.md) |
| `OptimalChg_DisChg_Time8_15` | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. | HR 127 | HR 127 | HR 127 | HR 127 | HR 127 | [ac-charge](../topics/ac-charge.md) |
| `OptimalChg_DisChg_Time16_23` | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. | HR 128 | HR 128 | HR 128 | HR 128 | HR 128 | [ac-charge](../topics/ac-charge.md) |
| `OptimalChg_DisChg_Time24_31` | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. | HR 129 | HR 129 | HR 129 | HR 129 | HR 129 | [ac-charge](../topics/ac-charge.md) |
| `OptimalChg_DisChg_Time32_39` | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. | HR 130 | HR 130 | HR 130 | HR 130 | HR 130 | [ac-charge](../topics/ac-charge.md) |
| `OptimalChg_DisChg_Time40_47` | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. | HR 131 | HR 131 | HR 131 | HR 131 | HR 131 | [ac-charge](../topics/ac-charge.md) |
| `BatCellVoltLow` | The lowest cell voltage, by the Modbus PDF. Which byte it is isn't stated. | — | HR 132 b0-7 | — | HR 132 b0-7 | HR 132 b0-7 | [battery-setup](../topics/battery-setup.md) |
| `BatCellVoltHigh` | The highest cell voltage, by the Modbus PDF. Which byte it is isn't stated. | — | HR 132 b8-15 | — | HR 132 b8-15 | HR 132 b8-15 | [battery-setup](../topics/battery-setup.md) |
| `BatCellSerialNum` | The number of battery cells in series. | HR 133 b0-7 | HR 133 b0-7 | HR 133 b0-7 | HR 133 b0-7 | HR 133 b0-7 | [battery-setup](../topics/battery-setup.md) |
| `BatCellParaNum` | The number of battery cells in parallel. | HR 133 b8-15 | HR 133 b8-15 | **HR 133 b8-15** | HR 133 b8-15 | HR 133 b8-15 | [battery-setup](../topics/battery-setup.md) |
| `UVFDerateStartPoint` | Below this grid frequency the inverter changes its power. | — | HR 134 | — | HR 134 | HR 134 | [battery-setup](../topics/battery-setup.md) |
| `UVFDerateEndPoint` | The grid frequency at which that change is complete. | — | HR 135 | — | HR 135 | HR 135 | [battery-setup](../topics/battery-setup.md) |
| `OVFDerateRatio` | How steeply the power follows the frequency. The Modbus PDF names it over-frequency but describes under-frequency. | — | HR 136 | — | HR 136 | HR 136 | [battery-setup](../topics/battery-setup.md) |
| `SpecLoadCompensate` | The most power of the special-load compensation, by the Modbus PDF. | — | HR 137 | — | HR 137 | — | [battery-setup](../topics/battery-setup.md) |
| `LineMode` | The AC input voltages that the inverter accepts: wide (90-280 V) for appliances, or narrow (170-280 V) with a faster transfer. | **HR 146** | — | **HR 146** | — | — | [grid](../topics/grid.md) |
| `BatteryCapacity` | The capacity of a battery without BMS communication, such as lead-acid. | **HR 147** | — | **HR 147** | — | — | [battery-setup](../topics/battery-setup.md) |
| `BatteryNominalVoltage` | The nominal voltage of a battery without BMS communication, by the Modbus PDF. | HR 148 | — | HR 148 | — | — | [battery-setup](../topics/battery-setup.md) |
| `EqualizationVolt` | The charge voltage while a lead-acid battery equalizes. | **HR 149** | — | **HR 149** | — | — | [battery-setup](../topics/battery-setup.md) |
| `EqualizationInterval` | The days between two equalizations. | **HR 150** | — | **HR 150** | — | — | [battery-setup](../topics/battery-setup.md) |
| `EqualizationTime` | How long an equalization lasts. 0 turns equalization off. | **HR 151** | — | **HR 151** | — | — | [battery-setup](../topics/battery-setup.md) |
| `ACFirstStartHour` | The hour that AC First window P1 starts. The grid supplies the loads inside the window. The start is included and the end isn't; equal times mean no window. | **HR 152 b0-7** | — | **HR 152 b0-7** | — | — | [ac-first](../topics/ac-first.md) |
| `ACFirstStartMinute` | The minute that AC First window P1 starts. | **HR 152 b8-15** | — | **HR 152 b8-15** | — | — | [ac-first](../topics/ac-first.md) |
| `ACFirstEndHour` | The hour that AC First window P1 ends. | **HR 153 b0-7** | — | **HR 153 b0-7** | — | — | [ac-first](../topics/ac-first.md) |
| `ACFirstEndMinute` | The minute that AC First window P1 ends. | **HR 153 b8-15** | — | **HR 153 b8-15** | — | — | [ac-first](../topics/ac-first.md) |
| `ACFirstStartHour1` | The hour that AC First window P2 starts. It works as window P1 does. | **HR 154 b0-7** | — | **HR 154 b0-7** | — | — | [ac-first](../topics/ac-first.md) |
| `ACFirstStartMinute1` | The minute that AC First window P2 starts. | **HR 154 b8-15** | — | **HR 154 b8-15** | — | — | [ac-first](../topics/ac-first.md) |
| `ACFirstEndHour1` | The hour that AC First window P2 ends. It works as window P1 does. | **HR 155 b0-7** | — | **HR 155 b0-7** | — | — | [ac-first](../topics/ac-first.md) |
| `ACFirstEndMinute1` | The minute that AC First window P2 ends. | **HR 155 b8-15** | — | **HR 155 b8-15** | — | — | [ac-first](../topics/ac-first.md) |
| `ACFirstStartHour2` | The hour that AC First window P3 starts. It works as window P1 does. | **HR 156 b0-7** | — | **HR 156 b0-7** | — | — | [ac-first](../topics/ac-first.md) |
| `ACFirstStartMinute2` | The minute that AC First window P3 starts. | **HR 156 b8-15** | — | **HR 156 b8-15** | — | — | [ac-first](../topics/ac-first.md) |
| `ACFirstEndHour2` | The hour that AC First window P3 ends. It works as window P1 does. | **HR 157 b0-7** | — | **HR 157 b0-7** | — | — | [ac-first](../topics/ac-first.md) |
| `ACFirstEndMinute2` | The minute that AC First window P3 ends. | **HR 157 b8-15** | — | **HR 157 b8-15** | — | — | [ac-first](../topics/ac-first.md) |
| `ACChgStartVolt` | Charging from the grid starts at or below this battery voltage, when it goes by voltage. | **HR 158** | **HR 158** | **HR 158** | **HR 158** | HR 158 | [ac-charge](../topics/ac-charge.md) |
| `ACChgEndVolt` | Charging from the grid stops at this battery voltage, when it goes by voltage. | **HR 159** | **HR 159** | **HR 159** | **HR 159** | HR 159 | [ac-charge](../topics/ac-charge.md) |
| `ACChgStartSOC` | Charging from the grid starts at or below this SOC, when it goes by SOC. | **HR 160** | **HR 160** | **HR 160** | **HR 160** | HR 160 | [ac-charge](../topics/ac-charge.md) |
| `ACChgEndSOC` | Charging from the grid stops at this SOC, when it goes by SOC. | **HR 161** | — | **HR 161** | — | — | [ac-charge](../topics/ac-charge.md) |
| `BatLowVoltage` | The inverter warns at this battery voltage, when discharge control goes by voltage. It isn't the cut-off, which is HR 100. | **HR 162** | — | **HR 162** | — | — | [discharge-limits](../topics/discharge-limits.md) |
| `BatLowSOC` | The inverter warns at this SOC, when discharge control goes by SOC. It isn't the cut-off, which is HR 125. | **HR 164** | — | **HR 164** | — | — | [discharge-limits](../topics/discharge-limits.md) |
| `ACChgBatCurrent` | The most battery current while charging from the grid. | **HR 168** | — | **HR 168** | — | — | [discharge-limits](../topics/discharge-limits.md) |
| `OngridEOD_Voltage` | With the grid present, the battery stops discharging at this voltage, when discharge control goes by voltage. The SOC form is HR 105. | **HR 169** | **HR 169** | **HR 169** | **HR 169** | HR 169 | [discharge-limits](../topics/discharge-limits.md) |
| `RelayOverrideCmd` | A service word whose bits drive relays directly. It isn't a user setting. The name is ours. | HR 170 | HR 170 | HR 170 | HR 170 | HR 170 | [diagnostics](../topics/diagnostics.md) |
| `GenRatePower` | The most power to take from the generator. The unit depends on the model. | **HR 177** | **HR 177** | **HR 177** | **HR 177** | **HR 177** | [generator](../topics/generator.md) |
| `Fan1Slope` | Holds fan 1 to its speed limit. While it is off, the limit is 100 %. | **HR 178 b0** | — | **HR 178 b0** | — | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `Fan1MaxSpeed` | The highest speed of fan 1, while its custom limit is on. | **HR 178 b1-7** | — | **HR 178 b1-7** | — | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `Fan2Slope` | Holds fan 2 to its speed limit. While it is off, the limit is 100 %. | **HR 178 b8** | — | **HR 178 b8** | — | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `Fan2MaxSpeed` | The highest speed of fan 2, while its custom limit is on. | **HR 178 b9-15** | — | **HR 178 b9-15** | — | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `ACCTDirection` | For a grid CT that is fitted backwards. | HR 179 b0 | **HR 179 b0** | HR 179 b0 | **HR 179 b0** | HR 179 b0 | [function-switches-2](../topics/function-switches-2.md) |
| `PVCTDirection` | For a PV CT that is fitted backwards, by the Modbus PDF. | HR 179 b1 | HR 179 b1 | HR 179 b1 | HR 179 b1 | HR 179 b1 | [function-switches-2](../topics/function-switches-2.md) |
| `AFCIAlarmClr` | Writing 1 clears a latched arc fault. | **HR 179 b2** | **HR 179 b2** | **HR 179 b2** | **HR 179 b2** | HR 179 b2 | [function-switches-2](../topics/function-switches-2.md) |
| `BatWakeupEn` | Enables waking the battery, by the Modbus PDF. | HR 179 b3 | — | HR 179 b3 | — | HR 179 b3 | [function-switches-2](../topics/function-switches-2.md) |
| `VoltWattEn` | Cuts the output power as the grid voltage rises (HR 181-184). | HR 179 b4 | HR 179 b4 | HR 179 b4 | HR 179 b4 | HR 179 b4 | [function-switches-2](../topics/function-switches-2.md) |
| `TriptimeUnit` | Changes the unit of the grid trip times. | HR 179 b5 | HR 179 b5 | HR 179 b5 | HR 179 b5 | **HR 179 b5** | [function-switches-2](../topics/function-switches-2.md) |
| `ActPowerCMDEn` | Enables the active-power command, by the Modbus PDF. | HR 179 b6 | HR 179 b6 | HR 179 b6 | HR 179 b6 | HR 179 b6 | [function-switches-2](../topics/function-switches-2.md) |
| `GridPeakShavingEn` | The battery helps to keep the grid import under a set power. The Modbus PDF doesn't name this bit. | HR 179 b7 | **HR 179 b7** | HR 179 b7 | **HR 179 b7** | HR 179 b7 | [function-switches-2](../topics/function-switches-2.md) |
| `GenBoostEn` | PV and the battery help the generator, so that it stays within HR 177. The Modbus PDF doesn't name this bit. | **HR 179 b8** | **HR 179 b8** | **HR 179 b8** | **HR 179 b8** | HR 179 b8 | [function-switches-2](../topics/function-switches-2.md) |
| `ACChgOperatingMode` | What starts and stops charging from the grid and from the generator. The Modbus PDF doesn't name this bit. | HR 179 b9 | **HR 179 b9** | HR 179 b9 | HR 179 b9 | **HR 179 b9** | [function-switches-2](../topics/function-switches-2.md) |
| `DischgOperatingMode` | What stops the battery's discharge. The Modbus PDF doesn't name this bit. | HR 179 b10 | **HR 179 b10** | HR 179 b10 | HR 179 b10 | **HR 179 b10** | [function-switches-2](../topics/function-switches-2.md) |
| `ACCoupleEn` | For a grid-tie inverter on the generator or smart-load port. It can't be on together with bit 13. The Modbus PDF doesn't name this bit. | **HR 179 b11** | **HR 179 b11** | **HR 179 b11** | **HR 179 b11** | HR 179 b11 | [function-switches-2](../topics/function-switches-2.md) |
| `PVArcEn` | Enables the detection of arcs in the PV wiring (AFCI). The Modbus PDF doesn't name this bit. | **HR 179 b12** | **HR 179 b12** | **HR 179 b12** | **HR 179 b12** | HR 179 b12 | [function-switches-2](../topics/function-switches-2.md) |
| `SmartLoadEn` | Uses the generator port as a smart-load output. It can't be on together with bit 11. The Modbus PDF doesn't name this bit. | **HR 179 b13** | **HR 179 b13** | **HR 179 b13** | **HR 179 b13** | HR 179 b13 | [function-switches-2](../topics/function-switches-2.md) |
| `RSDDisable` | 1 turns rapid shutdown off. A switch that says "enable" must invert it. The Modbus PDF doesn't name this bit. | **HR 179 b14** | **HR 179 b14** | **HR 179 b14** | **HR 179 b14** | HR 179 b14 | [function-switches-2](../topics/function-switches-2.md) |
| `GridAlwaysOn` | Keeps the smart-load output on whenever the grid is present. The Modbus PDF doesn't name this bit. | **HR 179 b15** | **HR 179 b15** | **HR 179 b15** | **HR 179 b15** | HR 179 b15 | [function-switches-2](../topics/function-switches-2.md) |
| `AFCIArcThreshold` | An arc reading above this latches an arc fault (IR 144). It is in the units of IR 145-148. | HR 180 | HR 180 | HR 180 | HR 180 | HR 180 | [arc-fault](../topics/arc-fault.md) |
| `VoltWatt_V1` | Above this grid voltage the output power falls. | — | HR 181 | — | HR 181 | HR 181 | [reactive-power](../topics/reactive-power.md) |
| `VoltWatt_V2` | The grid voltage at which the power has fallen to P2 (HR 184). | — | HR 182 | — | HR 182 | HR 182 | [reactive-power](../topics/reactive-power.md) |
| `VoltWatt_DelayTime` | How slowly the power follows the volt-watt curve. | — | HR 183 | — | HR 183 | HR 183 | [reactive-power](../topics/reactive-power.md) |
| `VoltWatt_P2` | The output power at V2. | — | HR 184 | — | HR 184 | HR 184 | [reactive-power](../topics/reactive-power.md) |
| `Vref_QV` | The centre voltage of the Q(V) curve. | — | HR 185 | — | HR 185 | HR 185 | [reactive-power](../topics/reactive-power.md) |
| `Vref_filtertime` | The time constant with which the Q(V) reference voltage follows the grid. | — | HR 186 | — | HR 186 | HR 186 | [reactive-power](../topics/reactive-power.md) |
| `Q3_QV` | The reactive power at an inner point of the Q(V) curve, by the Modbus PDF. | — | — | — | HR 187 | HR 187 | [reactive-power](../topics/reactive-power.md) |
| `Q4_QV` | The reactive power at the outer point of the Q(V) curve, by the Modbus PDF. | — | HR 188 | — | HR 188 | HR 188 | [reactive-power](../topics/reactive-power.md) |
| `P1_QP` | Power point P1 of the Q(P) curve, by the Modbus PDF. | — | HR 189 | — | HR 189 | HR 189 | [reactive-power](../topics/reactive-power.md) |
| `P2_QP` | Power point P2 of the Q(P) curve, by the Modbus PDF. | — | HR 190 | — | HR 190 | HR 190 | [reactive-power](../topics/reactive-power.md) |
| `P3_QP` | Power point P3 of the Q(P) curve, by the Modbus PDF. | — | HR 191 | — | HR 191 | HR 191 | [reactive-power](../topics/reactive-power.md) |
| `P4_QP` | Power point P4 of the Q(P) curve, by the Modbus PDF. | — | HR 192 | — | HR 192 | HR 192 | [reactive-power](../topics/reactive-power.md) |
| `UVFIncreaseRatio` | How steeply the power rises as the frequency falls. | — | HR 193 | — | HR 193 | HR 193 | [reactive-power](../topics/reactive-power.md) |
| `GenChgStartVolt` | Generator charging starts below this battery voltage, when it goes by voltage. | **HR 194** | **HR 194** | **HR 194** | **HR 194** | **HR 194** | [generator](../topics/generator.md) |
| `GenChgEndVolt` | Generator charging stops at or above this battery voltage, when it goes by voltage. | **HR 195** | **HR 195** | **HR 195** | **HR 195** | **HR 195** | [generator](../topics/generator.md) |
| `GenChgStartSOC` | Generator charging starts below this SOC, when it goes by SOC. | **HR 196** | **HR 196** | **HR 196** | **HR 196** | **HR 196** | [generator](../topics/generator.md) |
| `GenChgEndSOC` | Generator charging stops at or above this SOC, when it goes by SOC. | **HR 197** | **HR 197** | **HR 197** | **HR 197** | **HR 197** | [generator](../topics/generator.md) |
| `MaxGenChgBatCurr` | The most battery current while charging from the generator. | **HR 198** | **HR 198** | **HR 198** | **HR 198** | **HR 198** | [generator](../topics/generator.md) |
| `PVChgFirstStopVolt` | Charging the battery from PV before supplying the loads stops at this battery voltage. The SOC form is HR 75. | HR 201 | **HR 201** | HR 201 | **HR 201** | HR 201 | [schedules](../topics/schedules.md) |
| `ForcedDischgStopVolt` | Forced discharge stops when the battery falls to this voltage. | — | **HR 202** | — | **HR 202** | HR 202 | [discharge-limits](../topics/discharge-limits.md) |
| `GridRegulation` | The grid safety standard. A write reloads the grid-protection settings. | — | **HR 203** | — | HR 203 | HR 203 | [grid](../topics/grid.md) |
| `BatCapacityMirror` | The capacity of a lead-acid battery bank. On some models it is the same store as HR 147. | **HR 204** | **HR 204** | **HR 204** | HR 204 | HR 204 | [battery-setup](../topics/battery-setup.md) |
| `GridType` | The nominal voltage and layout of the grid. | — | **HR 205** | — | **HR 205** | HR 205 | [grid](../topics/grid.md) |
| `PeakShavingPower1` | The most power to take from the grid while peak shaving, set 1. | — | **HR 206** | — | **HR 206** | HR 206 | [grid-power](../topics/grid-power.md) |
| `PeakShavingStartSOC1` | Peak shaving starts at or below this SOC, when it goes by SOC, set 1. | — | **HR 207** | — | **HR 207** | HR 207 | [grid-power](../topics/grid-power.md) |
| `PeakShavingStartSOC2` | Peak shaving starts at or below this SOC, when it goes by SOC, set 2. Some sources call it the SOC at which peak shaving stops. | — | **HR 218** | — | **HR 218** | HR 218 | [grid-power](../topics/grid-power.md) |
| `PeakShavingStartVolt1` | Peak shaving starts at or below this battery voltage, when it goes by voltage, set 1. | — | **HR 208** | — | **HR 208** | HR 208 | [grid-power](../topics/grid-power.md) |
| `PeakShavingStartVolt2` | Peak shaving starts at or below this battery voltage, when it goes by voltage, set 2. Some sources call it the voltage at which peak shaving stops. | — | **HR 219** | — | **HR 219** | HR 219 | [grid-power](../topics/grid-power.md) |
| `PeakShavingT1StartHour` | The hour that peak-shaving window 1 starts. | — | **HR 209 b0-7** | — | **HR 209 b0-7** | HR 209 b0-7 | [grid-power](../topics/grid-power.md) |
| `PeakShavingT1StartMinute` | The minute that peak-shaving window 1 starts. | — | **HR 209 b8-15** | — | **HR 209 b8-15** | HR 209 b8-15 | [grid-power](../topics/grid-power.md) |
| `PeakShavingT1EndHour` | The hour that peak-shaving window 1 ends. | — | **HR 210 b0-7** | — | **HR 210 b0-7** | HR 210 b0-7 | [grid-power](../topics/grid-power.md) |
| `PeakShavingT1EndMinute` | The minute that peak-shaving window 1 ends. | — | **HR 210 b8-15** | — | **HR 210 b8-15** | HR 210 b8-15 | [grid-power](../topics/grid-power.md) |
| `PeakShavingT2StartHour` | The hour that peak-shaving window 2 starts. | — | **HR 211 b0-7** | — | **HR 211 b0-7** | HR 211 b0-7 | [grid-power](../topics/grid-power.md) |
| `PeakShavingT2StartMinute` | The minute that peak-shaving window 2 starts. | — | **HR 211 b8-15** | — | **HR 211 b8-15** | HR 211 b8-15 | [grid-power](../topics/grid-power.md) |
| `PeakShavingT2EndHour` | The hour that peak-shaving window 2 ends. | — | **HR 212 b0-7** | — | **HR 212 b0-7** | HR 212 b0-7 | [grid-power](../topics/grid-power.md) |
| `PeakShavingT2EndMinute` | The minute that peak-shaving window 2 ends. | — | **HR 212 b8-15** | — | **HR 212 b8-15** | HR 212 b8-15 | [grid-power](../topics/grid-power.md) |
| `SmartLoadStartVolt` | The smart load goes on at or above this battery voltage, when it goes by voltage. | **HR 213** | **HR 213** | **HR 213** | **HR 213** | HR 213, **HR 234, 236, 238, 240** | [ac-couple-smart-load](../topics/ac-couple-smart-load.md), [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadEndVolt` | The smart load goes off below this battery voltage, when it goes by voltage. | **HR 214** | **HR 214** | **HR 214** | **HR 214** | HR 214, **HR 235, 237, 239, 241** | [ac-couple-smart-load](../topics/ac-couple-smart-load.md), [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadStartSOC` | The smart load goes on at or above this SOC, when it goes by SOC. | **HR 215** | **HR 215** | **HR 215** | **HR 215** | HR 215, **HR 230-233 b0-7** | [ac-couple-smart-load](../topics/ac-couple-smart-load.md), [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadEndSOC` | The smart load goes off below this SOC, when it goes by SOC. | **HR 216** | **HR 216** | **HR 216** | **HR 216** | HR 216, **HR 230-233 b8-15** | [ac-couple-smart-load](../topics/ac-couple-smart-load.md), [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadStartPVPower` | The smart load also needs this much PV power. | **HR 217** | **HR 217** | **HR 217** | **HR 217** | HR 217 | [ac-couple-smart-load](../topics/ac-couple-smart-load.md) |
| `ACCoupleStartSOC` | AC coupling goes on at or below this SOC, when it goes by SOC. | **HR 220** | **HR 220** | **HR 220** | **HR 220** | HR 220, **HR 242-245 b0-7** | [ac-couple-smart-load](../topics/ac-couple-smart-load.md), [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleEndSOC` | AC coupling goes off at or above this SOC, when it goes by SOC. | **HR 221** | **HR 221** | **HR 221** | **HR 221** | HR 221, **HR 242-245 b8-15** | [ac-couple-smart-load](../topics/ac-couple-smart-load.md), [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleStartVolt` | AC coupling goes on at or below this battery voltage, when it goes by voltage. | **HR 222** | **HR 222** | **HR 222** | **HR 222** | HR 222, **HR 246, 248, 250, 252** | [ac-couple-smart-load](../topics/ac-couple-smart-load.md), [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleEndVolt` | AC coupling goes off at or above this battery voltage, when it goes by voltage. | **HR 223** | **HR 223** | **HR 223** | **HR 223** | HR 223, **HR 247, 249, 251, 253** | [ac-couple-smart-load](../topics/ac-couple-smart-load.md), [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `HoldWord224` | A holding register of unknown meaning. The name is ours. | HR 224 | HR 224 | HR 224 | HR 224 | — | [diagnostics](../topics/diagnostics.md) |
| `HoldWord225` | A holding register of unknown meaning. The name is ours. | HR 225 | — | HR 225 | HR 225 | — | [diagnostics](../topics/diagnostics.md) |
| `GridCTConnection` | Says that a current transformer measures the grid connection. | **HR 226 b2** | HR 226 b2 | **HR 226 b2** | HR 226 b2 | — | [function-switches-2](../topics/function-switches-2.md) |
| `ParaSettingsSync` | Sends this unit's settings to the other units of a parallel system. The name is ours. | — | HR 226 b7 | — | HR 226 b7 | — | [function-switches-2](../topics/function-switches-2.md) |
| `RunWithoutGrid` | For a system with no AC input. | HR 226 b3 | **HR 226 b3** | HR 226 b3 | HR 226 b3 | — | [function-switches-2](../topics/function-switches-2.md) |
| `NPEConnectInner` | Bonds neutral to ground inside the inverter while it runs off grid. The relay opens as soon as the grid or the generator is connected. | **HR 226 b4** | HR 226 b4 | **HR 226 b4** | HR 226 b4 | — | [function-switches-2](../topics/function-switches-2.md) |
| `GenQuickChargeStart` | Starts a generator charge of 20 minutes, then clears itself. | HR 226 b15 | HR 226 b15 | HR 226 b15 | HR 226 b15 | — | [function-switches-2](../topics/function-switches-2.md) |
| `QuickChargeEnable` | Starts a quick charge of the battery. The time is in HR 234. | — | **HR 233 b0** | — | **HR 233 b0** | — | [diagnostics](../topics/diagnostics.md) |
| `GridBossEnable` | Says that EG4's smart port box is connected, by the name EG4's apps give it. | — | **HR 226 b10** | — | **HR 226 b10** | — | [function-switches-2](../topics/function-switches-2.md) |
| `GenT1StartHour` | The hour that generator run window 1 starts. | **HR 256 b0-7** | — | HR 256 b0-7 | **HR 256 b0-7** | — | [generator](../topics/generator.md) |
| `GenT1StartMinute` | The minute that generator run window 1 starts. | **HR 256 b8-15** | — | HR 256 b8-15 | **HR 256 b8-15** | — | [generator](../topics/generator.md) |
| `GenT1EndHour` | The hour that generator run window 1 ends. | **HR 257 b0-7** | — | HR 257 b0-7 | **HR 257 b0-7** | — | [generator](../topics/generator.md) |
| `GenT1EndMinute` | The minute that generator run window 1 ends. | **HR 257 b8-15** | — | HR 257 b8-15 | **HR 257 b8-15** | — | [generator](../topics/generator.md) |
| `GenT2StartHour` | The hour that generator run window 2 starts. | **HR 258 b0-7** | — | HR 258 b0-7 | **HR 258 b0-7** | — | [generator](../topics/generator.md) |
| `GenT2StartMinute` | The minute that generator run window 2 starts. | **HR 258 b8-15** | — | HR 258 b8-15 | **HR 258 b8-15** | — | [generator](../topics/generator.md) |
| `GenT2EndHour` | The hour that generator run window 2 ends. | **HR 259 b0-7** | — | HR 259 b0-7 | **HR 259 b0-7** | — | [generator](../topics/generator.md) |
| `GenT2EndMinute` | The minute that generator run window 2 ends. | **HR 259 b8-15** | — | HR 259 b8-15 | **HR 259 b8-15** | — | [generator](../topics/generator.md) |
| `SystemChargeSOCLimit` | Charging stops at this SOC, whatever the source, when it goes by SOC. 101 means no limit. | **HR 227** | **HR 227** | **HR 227** | **HR 227** | — | [battery-setup](../topics/battery-setup.md) |
| `SystemChargeVoltLimit` | Charging stops at this battery voltage, whatever the source, when it goes by voltage. | **HR 228** | **HR 228** | **HR 228** | **HR 228** | — | [battery-setup](../topics/battery-setup.md) |
| `PeakShavingPower2` | The most power to take from the grid while peak shaving, set 2. | — | **HR 232** | — | **HR 232** | — | [grid-power](../topics/grid-power.md) |
| `QuickChargeMinutes` | How many minutes of the quick charge are left, which also sets how long it lasts. EG4's website calls it SNA_HOLD_QUICK_CHARGE_MINUTE. | **HR 234** | **HR 234** | **HR 234** | **HR 234** | — | [diagnostics](../topics/diagnostics.md) |
| `GenCoolTime` | How long to leave the generator's input alone after a run has ended. A fixed unloaded run of 2 minutes comes before it. | **HR 237** | **HR 237** | **HR 237** | **HR 237** | — | [generator](../topics/generator.md) |
| `Fan3Slope` | Holds fan 3 to its speed limit. While it is off, the limit is 100 %. | HR 246 b0 | — | — | — | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `Fan3MaxSpeed` | The highest speed of fan 3, while its custom limit is on. | HR 246 b1-7 | — | — | — | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `Fan4Slope` | Holds fan 4 to its speed limit. While it is off, the limit is 100 %. | **HR 246 b8** | — | — | — | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `Fan4MaxSpeed` | The highest speed of fan 4, while its custom limit is on. | **HR 246 b9-15** | — | — | — | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `Fan5Slope` | Holds fan 5 to its speed limit. While it is off, the limit is 100 %. | **HR 247 b0** | HR 247 b0 | HR 247 b0 | HR 247 b0 | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `Fan5MaxSpeed` | The highest speed of fan 5, while its custom limit is on. | **HR 247 b1-7** | HR 247 b1-7 | HR 247 b1-7 | HR 247 b1-7 | — | [temperatures-fans](../topics/temperatures-fans.md) |
| `RecoveryThresholdSOC` | How far the SOC must rise above the discharge cut-off before discharging starts again. It isn't the Modbus PDF's BatLowBackSOC (HR 165). | **HR 253** | — | **HR 253** | HR 253 | — | [discharge-limits](../topics/discharge-limits.md) |
| `RecoveryThresholdVolt` | How far the battery voltage must rise above the discharge cut-off before discharging starts again. It isn't the Modbus PDF's BatLowBackVoltage (HR 163). | **HR 254** | — | **HR 254** | HR 254 | — | [discharge-limits](../topics/discharge-limits.md) |
| `HoldWord255` | A holding register of unknown meaning. The name is ours. | HR 255 | — | HR 255 | — | — | [diagnostics](../topics/diagnostics.md) |
| `SmartPortMode_input` | The same byte as HR 20, served as an input register. | — | — | — | — | **IR 131** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `Vgrid` | RMS voltage between L1 and L2 at the grid. Measured on its own input, not added up from the two legs. | — | — | — | — | **IR 1** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Vups` | RMS voltage between L1 and L2 at the backup (UPS) output. Measured on its own input, not added up from the two legs. | — | — | — | — | **IR 2** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Vgrid_L1` | RMS voltage of L1 to neutral at the grid. | — | — | — | — | **IR 4** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Vgrid_L2` | RMS voltage of L2 to neutral at the grid. | — | — | — | — | **IR 5** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Vups_L1` | RMS voltage of L1 to neutral at the backup (UPS) output. | — | — | — | — | **IR 6** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Vups_L2` | RMS voltage of L2 to neutral at the backup (UPS) output. | — | — | — | — | **IR 7** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Vgen_L1` | RMS voltage of L1 to neutral at the generator. | — | — | — | — | **IR 8** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Vgen_L2` | RMS voltage of L2 to neutral at the generator. | — | — | — | — | **IR 9** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Igrid_L1` | RMS current in L1 of the grid port. Never negative: it doesn't show the direction. | — | — | — | — | **IR 10** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Igrid_L2` | RMS current in L2 of the grid port. Never negative: it doesn't show the direction. | — | — | — | — | **IR 11** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Iload_L1` | RMS current in L1 of the non-backup load port. Never negative: it doesn't show the direction. | — | — | — | — | **IR 12** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Iload_L2` | RMS current in L2 of the non-backup load port. Never negative: it doesn't show the direction. | — | — | — | — | **IR 13** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Igen_L1` | RMS current in L1 of the generator port. Never negative: it doesn't show the direction. | — | — | — | — | **IR 14** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Igen_L2` | RMS current in L2 of the generator port. Never negative: it doesn't show the direction. | — | — | — | — | **IR 15** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Iups_L1` | RMS current in L1 of the backup load (UPS) port. Never negative: it doesn't show the direction. | — | — | — | — | **IR 16** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Iups_L2` | RMS current in L2 of the backup load (UPS) port. Never negative: it doesn't show the direction. | — | — | — | — | **IR 17** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Iport1_L1` | RMS current in L1 of smart port 1. Never negative: it doesn't show the direction. | — | — | — | — | **IR 18** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Iport1_L2` | RMS current in L2 of smart port 1. Never negative: it doesn't show the direction. | — | — | — | — | **IR 19** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Iport2_L1` | RMS current in L1 of smart port 2. Never negative: it doesn't show the direction. | — | — | — | — | **IR 20** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Iport2_L2` | RMS current in L2 of smart port 2. Never negative: it doesn't show the direction. | — | — | — | — | **IR 21** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Iport3_L1` | RMS current in L1 of smart port 3. Never negative: it doesn't show the direction. | — | — | — | — | **IR 22** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Iport3_L2` | RMS current in L2 of smart port 3. Never negative: it doesn't show the direction. | — | — | — | — | **IR 23** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Iport4_L1` | RMS current in L1 of smart port 4. Never negative: it doesn't show the direction. | — | — | — | — | **IR 24** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Iport4_L2` | RMS current in L2 of smart port 4. Never negative: it doesn't show the direction. | — | — | — | — | **IR 25** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pgrid_L1` | Active power of L1 at the grid port, signed: positive is import (from the grid), negative is export. Under 80 W it reads 0. | — | — | — | — | **IR 26** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pgrid_L2` | Active power of L2 at the grid port, signed: positive is import (from the grid), negative is export. Under 80 W it reads 0. | — | — | — | — | **IR 27** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pload_L1` | Active power of L1 at the non-backup load port. Never negative. Under 80 W it reads 0. | — | — | — | — | **IR 28** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pload_L2` | Active power of L2 at the non-backup load port. Never negative. Under 80 W it reads 0. | — | — | — | — | **IR 29** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pgen_L1` | Active power of L1 at the generator port. Never negative; 0 while the generator relay is open. Under 80 W it reads 0. | — | — | — | — | **IR 30** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pgen_L2` | Active power of L2 at the generator port. Never negative; 0 while the generator relay is open. Under 80 W it reads 0. | — | — | — | — | **IR 31** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pups_L1` | Active power of L1 at the backup load (UPS) port. Never negative. Under 80 W it reads 0. | — | — | — | — | **IR 32** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pups_L2` | Active power of L2 at the backup load (UPS) port. Never negative. Under 80 W it reads 0. | — | — | — | — | **IR 33** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pport1_L1` | Active power of L1 at smart port 1, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | **IR 34** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pport1_L2` | Active power of L2 at smart port 1, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | **IR 35** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pport2_L1` | Active power of L1 at smart port 2, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | **IR 36** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pport2_L2` | Active power of L2 at smart port 2, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | **IR 37** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pport3_L1` | Active power of L1 at smart port 3, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | **IR 38** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pport3_L2` | Active power of L2 at smart port 3, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | **IR 39** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pport4_L1` | Active power of L1 at smart port 4, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | **IR 40** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `Pport4_L2` | Active power of L2 at smart port 4, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | **IR 41** | [gridboss-voltages-powers](../topics/gridboss-voltages-powers.md) |
| `EloadNB_day` | Today's energy delivered to the non-backup load port, L1 + L2. | — | — | — | — | **IR 42** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eups_day` | Today's energy delivered to the backup load (UPS) port, L1 + L2. | — | — | — | — | **IR 44** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eexport_day` | Today's energy sent to the grid, L1 + L2. | — | — | — | — | **IR 46** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eimport_day` | Today's energy taken from the grid, L1 + L2. | — | — | — | — | **IR 48** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport1_load_day` | Today's energy delivered by smart port 1 while it is a smart load, L1 + L2. | — | — | — | — | **IR 52** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport2_load_day` | Today's energy delivered by smart port 2 while it is a smart load, L1 + L2. | — | — | — | — | **IR 54** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport3_load_day` | Today's energy delivered by smart port 3 while it is a smart load, L1 + L2. | — | — | — | — | **IR 56** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport4_load_day` | Today's energy delivered by smart port 4 while it is a smart load, L1 + L2. | — | — | — | — | **IR 58** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport1_ac_day` | Today's energy taken in by smart port 1 while it is an AC couple, L1 + L2. | — | — | — | — | **IR 60** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport2_ac_day` | Today's energy taken in by smart port 2 while it is an AC couple, L1 + L2. | — | — | — | — | **IR 62** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport3_ac_day` | Today's energy taken in by smart port 3 while it is an AC couple, L1 + L2. | — | — | — | — | **IR 64** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport4_ac_day` | Today's energy taken in by smart port 4 while it is an AC couple, L1 + L2. | — | — | — | — | **IR 66** | [gridboss-energy](../topics/gridboss-energy.md) |
| `EloadNB_all` | Lifetime energy delivered to the non-backup load port, L1 + L2. | — | — | — | — | **IR 68** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eups_all` | Lifetime energy delivered to the backup load (UPS) port, L1 + L2. | — | — | — | — | **IR 72** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eexport_all` | Lifetime energy sent to the grid, L1 + L2. | — | — | — | — | **IR 76** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eimport_all` | Lifetime energy taken from the grid, L1 + L2. | — | — | — | — | **IR 80** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport1_load_all` | Lifetime energy delivered by smart port 1 while it is a smart load, L1 + L2. | — | — | — | — | **IR 88** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport2_load_all` | Lifetime energy delivered by smart port 2 while it is a smart load, L1 + L2. | — | — | — | — | **IR 92** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport3_load_all` | Lifetime energy delivered by smart port 3 while it is a smart load, L1 + L2. | — | — | — | — | **IR 96** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport4_load_all` | Lifetime energy delivered by smart port 4 while it is a smart load, L1 + L2. | — | — | — | — | **IR 100** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport1_ac_all` | Lifetime energy taken in by smart port 1 while it is an AC couple, L1 + L2. | — | — | — | — | **IR 104** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport2_ac_all` | Lifetime energy taken in by smart port 2 while it is an AC couple, L1 + L2. | — | — | — | — | **IR 108** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport3_ac_all` | Lifetime energy taken in by smart port 3 while it is an AC couple, L1 + L2. | — | — | — | — | **IR 112** | [gridboss-energy](../topics/gridboss-energy.md) |
| `Eport4_ac_all` | Lifetime energy taken in by smart port 4 while it is an AC couple, L1 + L2. | — | — | — | — | **IR 116** | [gridboss-energy](../topics/gridboss-energy.md) |
| `FactoryTestResult` | Bits set during the factory test (HR 18 not 0): 0 CAN frames received, 1 grid relay closed, 2 generator relay closed. | — | — | — | — | IR 127 | [gridboss-status](../topics/gridboss-status.md) |
| `Fpll` | Frequency the unit's own sampling is locked to. Never 0, so it doesn't show that a source is present. | — | — | — | — | **IR 128** | [gridboss-status](../topics/gridboss-status.md) |
| `Fgrid` | Measured frequency at the grid port; 0 when there is no grid. | — | — | — | — | **IR 129** | [gridboss-status](../topics/gridboss-status.md) |
| `Port1RelayCloseCount` | Times the relay of smart port 1 has been told to close since the last restart. | — | — | — | — | IR 500 | [gridboss-status](../topics/gridboss-status.md) |
| `Port2RelayCloseCount` | Times the relay of smart port 2 has been told to close since the last restart. | — | — | — | — | IR 501 | [gridboss-status](../topics/gridboss-status.md) |
| `Port3RelayCloseCount` | Times the relay of smart port 3 has been told to close since the last restart. | — | — | — | — | IR 502 | [gridboss-status](../topics/gridboss-status.md) |
| `Port4RelayCloseCount` | Times the relay of smart port 4 has been told to close since the last restart. | — | — | — | — | IR 503 | [gridboss-status](../topics/gridboss-status.md) |
| `GridRelayCloseCount` | Times the grid relay has been told to close. | — | — | — | — | IR 504 | [gridboss-status](../topics/gridboss-status.md) |
| `GenRelayCloseCount` | Times the generator relay has been told to close. | — | — | — | — | IR 505 | [gridboss-status](../topics/gridboss-status.md) |
| `Port1TripCount` | Over-current trips of smart port 1. From IAAB-14 on, load shedding counts here too. | — | — | — | — | IR 506 | [gridboss-status](../topics/gridboss-status.md) |
| `Port2TripCount` | Over-current trips of smart port 2. From IAAB-14 on, load shedding counts here too. | — | — | — | — | IR 507 | [gridboss-status](../topics/gridboss-status.md) |
| `Port3TripCount` | Over-current trips of smart port 3. From IAAB-14 on, load shedding counts here too. | — | — | — | — | IR 508 | [gridboss-status](../topics/gridboss-status.md) |
| `Port4TripCount` | Over-current trips of smart port 4. From IAAB-14 on, load shedding counts here too. | — | — | — | — | IR 509 | [gridboss-status](../topics/gridboss-status.md) |
| `GridOCPCount` | Grid port over-current trips. | — | — | — | — | IR 510 | [gridboss-status](../topics/gridboss-status.md) |
| `GenOCPCount` | Generator over-current trips. | — | — | — | — | IR 511 | [gridboss-status](../topics/gridboss-status.md) |
| `NBLoadOCPCount` | Non-backup load over-current trips. | — | — | — | — | IR 512 | [gridboss-status](../topics/gridboss-status.md) |
| `BackupOCPCount` | Backup load over-current trips. | — | — | — | — | IR 513 | [gridboss-status](../topics/gridboss-status.md) |
| `Port1OpenReason` | Why the relay of smart port 1 last opened: branch in the low byte, reason in the high byte. | — | — | — | — | IR 514 | [gridboss-status](../topics/gridboss-status.md) |
| `Port2OpenReason` | Why the relay of smart port 2 last opened: branch in the low byte, reason in the high byte. | — | — | — | — | IR 515 | [gridboss-status](../topics/gridboss-status.md) |
| `Port3OpenReason` | Why the relay of smart port 3 last opened: branch in the low byte, reason in the high byte. | — | — | — | — | IR 516 | [gridboss-status](../topics/gridboss-status.md) |
| `Port4OpenReason` | Why the relay of smart port 4 last opened: branch in the low byte, reason in the high byte. | — | — | — | — | IR 517 | [gridboss-status](../topics/gridboss-status.md) |
| `GridOpenReason` | Why the grid relay last opened, packed the same way. | — | — | — | — | IR 518 | [gridboss-status](../topics/gridboss-status.md) |
| `GenOpenReason` | Why the generator relay last opened, packed the same way. | — | — | — | — | IR 519 | [gridboss-status](../topics/gridboss-status.md) |
| `VlegA_imbalance` | First leg voltage kept from the moment the two legs differed most. | — | — | — | — | IR 560 | [gridboss-status](../topics/gridboss-status.md) |
| `VlegB_imbalance` | Second leg voltage from the same moment. | — | — | — | — | IR 561 | [gridboss-status](../topics/gridboss-status.md) |
| `VlegA_max` | Highest value seen on the first leg. | — | — | — | — | IR 562 | [gridboss-status](../topics/gridboss-status.md) |
| `VlegB_max` | Highest value seen on the second leg. | — | — | — | — | IR 563 | [gridboss-status](../topics/gridboss-status.md) |
| `PLLState` | State of the phase lock to the grid. | — | — | — | — | IR 567 | [gridboss-status](../topics/gridboss-status.md) |
| `GridLost` | 1 when there is no voltage at the grid port, 0 when there is. | — | — | — | — | IR 568 | [gridboss-status](../topics/gridboss-status.md) |
| `GenLost` | 1 when there is no voltage at the generator port, 0 when there is. | — | — | — | — | IR 569 | [gridboss-status](../topics/gridboss-status.md) |
| `GridFreqKnown` | 1 once the grid was recognised as 50 or 60 Hz. | — | — | — | — | IR 570 | [gridboss-status](../topics/gridboss-status.md) |
| `GenFreqKnown` | 1 once the generator was recognised as 50 or 60 Hz. | — | — | — | — | IR 571 | [gridboss-status](../topics/gridboss-status.md) |
| `ACSource_copy` | The same byte as IR 126. | — | — | — | — | IR 572 | [gridboss-status](../topics/gridboss-status.md) |
| `VgridAvg` | Grid voltage averaged over about 200 seconds, for the HR 41 limit. | — | — | — | — | IR 573 | [gridboss-status](../topics/gridboss-status.md) |
| `GridIs60Hz` | Which of the two frequencies the grid was recognised as. | — | — | — | — | IR 574 | [gridboss-status](../topics/gridboss-status.md) |
| `GenIs60Hz` | Which of the two frequencies the generator was recognised as. | — | — | — | — | IR 575 | [gridboss-status](../topics/gridboss-status.md) |
| `GridFrequency_copy` | The same bit as HR 318. | — | — | — | — | IR 576 | [gridboss-status](../topics/gridboss-status.md) |
| `InverterStatusWord` | Bits the master inverter sends over CAN about all its units; several steer the relays. 2 when nothing is received. The per-register file has a table of them. | — | — | — | — | IR 577 | [gridboss-status](../topics/gridboss-status.md) |
| `ACSource_bits` | The same choice as IR 126. | — | — | — | — | IR 578 b0-1 | [gridboss-status](../topics/gridboss-status.md) |
| `GridRelayOn` | 1 while the firmware holds the grid relay closed. Not a contact reading. | — | — | — | — | IR 578 b10 | [gridboss-status](../topics/gridboss-status.md) |
| `GenRelayOn` | 1 while the firmware holds the generator relay closed. Not a contact reading. | — | — | — | — | IR 578 b11 | [gridboss-status](../topics/gridboss-status.md) |
| `PortRelayOn` | One bit per port, 1-4: 1 while the firmware holds that port's relay closed. Not a contact reading. | — | — | — | — | IR 579 b0-3 | [gridboss-status](../topics/gridboss-status.md) |
| `SourceBits` | The per-register file has a list of them. | — | — | — | — | IR 579 b4-15 | [gridboss-status](../topics/gridboss-status.md) |
| `BatterySOC` | Battery SOC received from the inverter. | — | — | — | — | **IR 580** | [gridboss-status](../topics/gridboss-status.md) |
| `BatteryVoltage` | Battery voltage received from the inverter. | — | — | — | — | **IR 581** | [gridboss-status](../topics/gridboss-status.md) |
| `PVPower` | PV power received from the inverter. Low 16 bits only, so it wraps at 65 536 W. | — | — | — | — | **IR 582** | [gridboss-status](../topics/gridboss-status.md) |
| `ACCoupleRequest` | AC-couple port 1-4 is asked to close: bits 0-3 apply without grid, bits 4-7 with the grid relay closed. | — | — | — | — | IR 583 | [gridboss-status](../topics/gridboss-status.md) |
| `PortRelayOn_copy` | Same word as IR 579. | — | — | — | — | IR 584 | [gridboss-status](../topics/gridboss-status.md) |
| `CommWaitBits` | A bit is 1 until the matching data arrives from the inverter. Bits 8-15 hold update and generator states. | — | — | — | — | IR 585 | [gridboss-status](../topics/gridboss-status.md) |
| `InverterModel_L` | The inverter's own HR 0, received over CAN. Bits 8-9 are its battery type: 0 none, 1 lead-acid, 2 lithium. | — | — | — | — | IR 586 | [gridboss-status](../topics/gridboss-status.md) |
| `BatteryPermission` | OR of one byte from each of up to three inverters. Bit 0: the battery may charge. Bit 1: it may discharge. | — | — | — | — | IR 587 | [gridboss-status](../topics/gridboss-status.md) |
| `GenWarmUpDone` | 1 once the generator has given good output for the time in HR 226. | — | — | — | — | IR 588 | [gridboss-status](../topics/gridboss-status.md) |
| `SettingsVersion` | 7 on IAAB-16, 6 on IAAB-14, 5 on IAAB-13. | — | — | — | — | IR 589 | [gridboss-status](../topics/gridboss-status.md) |
| `SamplesPerCycle` | 320 at 60 Hz, 384 at 50 Hz. | — | — | — | — | IR 590 | [gridboss-status](../topics/gridboss-status.md) |
| `SamplesPerCycle_grid` | The same number for the grid. | — | — | — | — | IR 591 | [gridboss-status](../topics/gridboss-status.md) |
| `SamplesPerCycle_gen` | The same number for the generator. | — | — | — | — | IR 592 | [gridboss-status](../topics/gridboss-status.md) |
| `SamplingTimer` | Timer value behind IR 128; 6250 at start. | — | — | — | — | IR 593 | [gridboss-status](../topics/gridboss-status.md) |
| `ClockChipState` | State bits of the clock-chip driver; bit 7 is an error. | — | — | — | — | IR 595 | [gridboss-status](../topics/gridboss-status.md) |
| `Constant596` | Always 1. The name is ours. | — | — | — | — | IR 596 | [gridboss-status](../topics/gridboss-status.md) |
| `UpdateReady` | Set to 1 during a firmware update. | — | — | — | — | IR 597 | [gridboss-status](../topics/gridboss-status.md) |
| `UpdateState` | 1 or 2 while a firmware update is running. | — | — | — | — | IR 598 | [gridboss-status](../topics/gridboss-status.md) |
| `BusbarOverLimit` | Nonzero while the busbar check (HR 2101 bit 0) is tripped: bit 2 from the first limit on, bit 1 too from the second. | — | — | — | — | IR 599 | [gridboss-status](../topics/gridboss-status.md) |
| `SystemBits` | The per-register file has a table of them. | — | — | — | — | IR 578 b2-9, 12-15 | [gridboss-status](../topics/gridboss-status.md) |
| `ServiceFlag` | When set at boot it turns off an abnormal-voltage check and doubles the energy-save limit. The name is ours. | — | — | — | — | HR 17 | [gridboss-service](../topics/gridboss-service.md) |
| `FactoryTest` | Nonzero puts the unit in a factory test that drives the relays from HR 170. Lost at a restart. Never write it. | — | — | — | — | HR 18 | [gridboss-service](../topics/gridboss-service.md) |
| `DeviceType` | Always 50 on this device. | — | — | — | — | HR 19 b0-7 | [gridboss-service](../topics/gridboss-service.md) |
| `BrandCode` | Twice the code written to HR 19. Code 1 changes a set of defaults. | — | — | — | — | HR 19 b8-15 | [gridboss-service](../topics/gridboss-service.md) |
| `SmartPort1Mode` | What smart port 1 is used for. Changing it switches off the port's enable. | — | — | — | — | **HR 20 b0-1** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartPort2Mode` | As SmartPort1Mode, for smart port 2. | — | — | — | — | **HR 20 b2-3** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartPort3Mode` | As SmartPort1Mode, for smart port 3. | — | — | — | — | **HR 20 b4-5** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartPort4Mode` | As SmartPort1Mode, for smart port 4. | — | — | — | — | **HR 20 b6-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartPortMode_alias` | The same byte as HR 20, read and write. | — | — | — | — | **HR 2002** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `LeftoverWord98` | Reads 0 and stores nothing but 0. The name is ours. | — | — | — | — | HR 98 | [gridboss-service](../topics/gridboss-service.md) |
| `HistoryDays` | Days of stored records to send again, 1-90. Goes back to 0 by itself. | — | — | — | — | HR 111 | [gridboss-service](../topics/gridboss-service.md) |
| `LeftoverWord117` | Reads 0 and stores nothing but 0. The name is ours. | — | — | — | — | HR 117 | [gridboss-service](../topics/gridboss-service.md) |
| `LeftoverWord122` | Stored and read back; nothing uses it. The name is ours. | — | — | — | — | HR 122 | [gridboss-service](../topics/gridboss-service.md) |
| `RegionFlags` | Bit 0 says 60 Hz, bit 1 marks two of the grid standards, bit 2 keeps HR 17 across a restart. Writes have no effect. | — | — | — | — | HR 123 | [gridboss-service](../topics/gridboss-service.md) |
| `GenSOCVoltEnable` | Lets battery SOC or voltage start and stop the generator, using the thresholds in HR 194-197. | — | — | — | — | **HR 224 b0** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `GenRemoteStart` | Write 1 to start the generator, 0 to stop it. Goes back to 0 by itself after the time in HR 228. A command, not a stored setting. | — | — | — | — | **HR 225** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `GenWarmUpTime` | How long the generator's output must be good before the generator relay closes. | — | — | — | — | **HR 226** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `GenCoolDownTime` | How long the generator keeps running after the stop condition. | — | — | — | — | **HR 227** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `GenRemoteOffTime` | Run time after which a remote start (HR 225) ends by itself. | — | — | — | — | **HR 228** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadEnable` | One bit per port. Only a port in smart-load mode keeps its bit. | — | — | — | — | **HR 229 b0-3** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadGridAlwaysOn` | One bit per port. Keeps the port on while the grid is connected, whatever the SOC, voltage, PV or time. | — | — | — | — | **HR 229 b4-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleEnable` | One bit per port. Only a port in AC-couple mode keeps its bit. | — | — | — | — | **HR 229 b8-11** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SheddingEnable` | One bit per port. Also uses PV power (HR 254-257) to switch the port. | — | — | — | — | **HR 229 b12-15** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SheddingStartPVPower` | PV power from which the shedding thresholds below replace the normal smart-load ones. | — | — | — | — | **HR 254-257** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SheddingStartSOC` | As the smart load start SOC, used while PV is at or above HR 254-257. | — | — | — | — | **HR 258-261 b0-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SheddingEndSOC` | As the smart load end SOC, used while PV is at or above HR 254-257. | — | — | — | — | **HR 258-261 b8-15** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SheddingStartVolt` | As the smart load start voltage, used while PV is at or above HR 254-257. | — | — | — | — | **HR 262, 264, 266, 268** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SheddingEndVolt` | As the smart load end voltage, used while PV is at or above HR 254-257. | — | — | — | — | **HR 263, 265, 267, 269** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `GridFrequency` | The firmware overwrites it when it detects or receives another value. | — | — | — | — | **HR 318** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `LeftoverWord319` | Stored and served; no reader found. The name is ours. | — | — | — | — | HR 319 | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `RestartRequest` | Writing 1 saves the energy counters and then restarts the unit, like HR 11 bit 7. Nothing is cleared. Changing some settings raises it too. | — | — | — | — | HR 320 | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `BusbarRating` | The busbar's rated current. The protection acts when the measured current goes over 80 % of it. | — | — | — | — | **HR 321** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `PendingSaveMask` | Bits set when a setting changes and still has to be written to storage. Writes are acknowledged and ignored. | — | — | — | — | HR 322 | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartPort_alias` | The same settings as HR 224-319: HR 2003 + n is HR 224 + n. HR 2032 checks its limit against HR 252 the wrong way round, so write HR 253 instead. | — | — | — | — | HR 2003-2097, HR 2098 | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `BusbarRating_alias` | Same word as HR 321. | — | — | — | — | **HR 2099** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `RestartRequest_alias` | Same byte as HR 320. | — | — | — | — | HR 2100 | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `BusbarProtectionEn` | Turns on the 80 % busbar check against HR 321. Cleared while HR 2102 bit 0 is set. | — | — | — | — | HR 2101 b0 | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadBySOCVolt` | One bit per port. The port follows its start and end SOC or voltage and ignores the time windows. | — | — | — | — | **HR 2101 b1-4** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadByTimeAndSOCVolt` | One bit per port. The port is on only inside a time window and while SOC or voltage is above the end value. | — | — | — | — | **HR 2101 b5-8** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `InverterCommBypass` | Hides warning W000, bypasses the generator SOC and voltage control, fixes AC couple to on with grid and off without, and forces the busbar protection off. | — | — | — | — | HR 2102 b0 | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `GridWarningOff` | Hides the grid warnings W016, W017 and W018. No effect before IAAB-14. | — | — | — | — | HR 2102 b1 | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ShedPriority` | Four bits per port, port 1 lowest. Bits 0-1 are the rank: 0 highest priority, 1 high, 2 low, 3 lowest, and the lowest priority is shed first. Bit 2 marks a port to shed only after the unmarked ones. | — | — | — | — | **HR 2103** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ShedPowerLimit` | When the smart loads together draw more than this, ports are switched off one at a time. | — | — | — | — | HR 2104 | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `LastSave_YearMonth` | Packed like HR 12: year low, month high. | — | — | — | — | HR 2105 | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `LastSave_DayHour` | Packed like HR 13: day low, hour high. | — | — | — | — | HR 2106 | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `LastSave_MinuteSecond` | Packed like HR 14: minute low, second high. | — | — | — | — | HR 2107 | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `CalibVI` | The gain behind IR 1-25: HR 4096 + n is IR n. Reads as gain × 1024. | — | — | — | — | HR 4097-4121 | [gridboss-service](../topics/gridboss-service.md) |
| `CalibPower` | The gain behind each power, L1 then L2: grid, non-backup load, generator, backup load, smart ports 1-4. Same encoding. | — | — | — | — | HR 4122-4137 | [gridboss-service](../topics/gridboss-service.md) |
| `ManualOutputs` | While 1, the generator control stops and HR 4501-4509 can be written. | — | — | — | — | HR 4500 | [gridboss-service](../topics/gridboss-service.md) |
| `GridRelay` | Reads the relay's output pin. Writing 0 or 1 asks for open or closed. | — | — | — | — | HR 4501 | [gridboss-service](../topics/gridboss-service.md) |
| `GenRelay` | As GridRelay, for the generator relay. | — | — | — | — | HR 4502 | [gridboss-service](../topics/gridboss-service.md) |
| `PortRelay` | As GridRelay, one register per port. | — | — | — | — | HR 4503-4506 | [gridboss-service](../topics/gridboss-service.md) |
| `RestartManual` | Writing 1 does what HR 320 does. Reads 0. | — | — | — | — | HR 4507 | [gridboss-service](../topics/gridboss-service.md) |
| `GenStartOutput` | The output the generator control switches (GPIOE pin 1). | — | — | — | — | HR 4508 | [gridboss-service](../topics/gridboss-service.md) |
| `OutputD6` | GPIOD pin 6. Not decoded. | — | — | — | — | HR 4509 | [gridboss-service](../topics/gridboss-service.md) |
| `SmartLoadT1StartHour` | The hour that time window 1 starts, for smart ports 1-4 in order. The start is included and the end isn't. 00:00 to 00:00 is never active. | — | — | — | — | **HR 270, 276, 282, 288 b0-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadT1StartMinute` | The minute that time window 1 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 270, 276, 282, 288 b8-15** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadT1EndHour` | The hour that time window 1 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 271, 277, 283, 289 b0-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadT1EndMinute` | The minute that time window 1 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 271, 277, 283, 289 b8-15** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadT2StartHour` | The hour that time window 2 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 272, 278, 284, 290 b0-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadT2StartMinute` | The minute that time window 2 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 272, 278, 284, 290 b8-15** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadT2EndHour` | The hour that time window 2 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 273, 279, 285, 291 b0-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadT2EndMinute` | The minute that time window 2 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 273, 279, 285, 291 b8-15** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadT3StartHour` | The hour that time window 3 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 274, 280, 286, 292 b0-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadT3StartMinute` | The minute that time window 3 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 274, 280, 286, 292 b8-15** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadT3EndHour` | The hour that time window 3 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 275, 281, 287, 293 b0-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `SmartLoadT3EndMinute` | The minute that time window 3 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 275, 281, 287, 293 b8-15** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleT1StartHour` | The hour that time window 1 starts, for smart ports 1-4 in order. The start is included and the end isn't. 00:00 to 00:00 is never active. | — | — | — | — | **HR 294, 300, 306, 312 b0-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleT1StartMinute` | The minute that time window 1 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 294, 300, 306, 312 b8-15** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleT1EndHour` | The hour that time window 1 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 295, 301, 307, 313 b0-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleT1EndMinute` | The minute that time window 1 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 295, 301, 307, 313 b8-15** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleT2StartHour` | The hour that time window 2 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 296, 302, 308, 314 b0-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleT2StartMinute` | The minute that time window 2 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 296, 302, 308, 314 b8-15** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleT2EndHour` | The hour that time window 2 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 297, 303, 309, 315 b0-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleT2EndMinute` | The minute that time window 2 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 297, 303, 309, 315 b8-15** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleT3StartHour` | The hour that time window 3 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 298, 304, 310, 316 b0-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleT3StartMinute` | The minute that time window 3 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 298, 304, 310, 316 b8-15** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleT3EndHour` | The hour that time window 3 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 299, 305, 311, 317 b0-7** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `ACCoupleT3EndMinute` | The minute that time window 3 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 299, 305, 311, 317 b8-15** | [gridboss-smart-ports](../topics/gridboss-smart-ports.md) |
| `MaxBackFlow` | Cap on the power sent out to the grid. It only matters while export is enabled (HR 21 bit 15). | HR 103 | **HR 103** | HR 103 | **HR 103** | HR 103 | [grid-power](../topics/grid-power.md) |
| `MaxGridInputPower` | Cap on the power drawn from the grid. How the firmware keeps to it is not traced. | **HR 176** | **HR 176** | **HR 176** | **HR 176** | HR 176 | [grid-power](../topics/grid-power.md) |
| `stSysEnable_HalfHourACChrStartEn` | By the Modbus PDF, the enable for the half-hour schedule table in HR 126-131. No reader is traced. | HR 120 b0 | HR 120 b0 | HR 120 b0 | HR 120 b0 | HR 120 b0 | [function-switches](../topics/function-switches.md) |
| `stSysEnable_ACChargeType` | What decides when the battery charges from the grid. | **HR 120 b1-3** | — | **HR 120 b1-3** | **HR 120 b1-3** | HR 120 b1-3 | [function-switches](../topics/function-switches.md) |
| `ACChargeWaitForStart` | Whether charging from the grid waits until the battery falls to the start threshold (HR 160 or HR 158), at any hour, or follows the time windows. These are the Modbus PDF's ACChargeType bits, with another meaning. | — | **HR 120 b1-3** | — | — | — | [function-switches](../topics/function-switches.md) |
| `stSysEnable_DischgCtrlType` | Whether the discharge limits are read as battery voltage or as SOC. | **HR 120 b4-5** | HR 120 b4-5 | **HR 120 b4-5** | HR 120 b4-5 | HR 120 b4-5 | [function-switches](../topics/function-switches.md) |
| `stSysEnable_OnGridEODType` | By the Modbus PDF, whether the on-grid end of discharge uses SOC (HR 105) or voltage (HR 169). No screen shows it. | HR 120 b6 | HR 120 b6 | HR 120 b6 | HR 120 b6 | HR 120 b6 | [function-switches](../topics/function-switches.md) |
| `stSysEnable_GenChargeType` | Whether generator charging starts and stops on battery voltage or on SOC (HR 194-197). | **HR 120 b7** | HR 120 b7 | **HR 120 b7** | HR 120 b7 | HR 120 b7 | [function-switches](../topics/function-switches.md) |
| `HoldWord241` | The opposite of one unnamed function switch. The name is ours. | — | HR 241 | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `LCDServicePassword` | The number that opens a protected page of the inverter's own screen. | — | HR 225 | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `NeutralFaultVolt` | The voltage at which the inverter reports a neutral fault (E023). | — | HR 242 | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `BatteryBackupCharge` | Charges the battery from the grid at once, up to a full battery. | — | **HR 233 b1** | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `ClearExitReasons` | Clears both exit reasons, over and over, until 0 is written. Leave it at 0, as it removes what you need to find out why the inverter stopped. The name is ours. | HR 600 | — | HR 600 | — | — | [event-history](../topics/event-history.md) |
| `AFCIChannelMask` | Which PV inputs can raise the arc-fault alarm, one bit per channel. The name is ours. | HR 602 | — | HR 602 | — | — | [arc-fault](../topics/arc-fault.md) |
| `BatVoltSampleDisable` | EG4's website calls it HOLD_BATT_VOLT_SAMPLE_DISABLE. What it does isn't traced. | — | — | HR 601 | — | — | [diagnostics](../topics/diagnostics.md) |
| `FreqSelfAdaptEn` | Whether the output frequency follows the grid's. EG4's website calls it FUNC_FREQUENCY_SELF_ADAPTATION_EN. | HR 603 | — | HR 603 | — | — | [diagnostics](../topics/diagnostics.md) |
| `BatWarningBuzzerEn` | Beeps while the low battery warning is on. EG4's website calls it FUNC_BATTERY_WARNING_BUZZER_EN. | HR 606 | — | HR 606 | — | — | [diagnostics](../topics/diagnostics.md) |
| `HoldWord607` | The same bit as HR 17 bit 2. What for is not known. The name is ours. | HR 607 | — | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `HoldWord608` | A stored setting that goes to the DSP. What for is not known. The name is ours. | HR 608 | — | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `HoldWord609` | A stored setting that goes to the DSP. What for is not known. The name is ours. | HR 609 | — | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `ExportPVOnly` | Inside the forced discharge windows, sends the PV power to the grid while the battery only covers the loads. The Modbus PDF calls this bit battery wake-up. | — | **HR 179 b3** | — | **HR 179 b3** | — | [function-switches-2](../topics/function-switches-2.md) |
| `AbsorptionEndCurrent` | Lead-acid: the share of the battery capacity (HR 204) under which charging goes over from the charge voltage to the float voltage. The name is ours. | — | HR 236 | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `GeneratorTestRun` | Runs the generator for a while without charging from it, then clears itself. The name is ours. | — | HR 110 b7 | — | HR 110 b7 | — | [function-switches](../topics/function-switches.md) |
| `Q3_QP` | The reactive power at the last point of the Q(P) curve (HR 191) and above. The Modbus PDF puts it in the Q(V) curve. | — | HR 187 | — | — | — | [reactive-power](../topics/reactive-power.md) |
| `CTSampleRatio_high` | The upper two bits of the CT ratio. The Modbus PDF calls them the ratio of a PV CT. | — | **HR 110 b12-13** | — | HR 110 b12-13 | — | [function-switches](../topics/function-switches.md) |
| `RunTrace` | A code for what the inverter is doing or waiting for. The screen shows the same number, and its Debug pages turn it into plain answers. | — | **IR 6 b8-15** | — | — | — | [faults](../topics/faults.md) |
| `BuildNumbers` | They tell apart builds with the same version number. The name is ours. | — | IR 147 | — | — | — | [arc-fault](../topics/arc-fault.md) |
| `LcdUpdateResult` | How the last update of the screen's own files went: bits 0-4 done, 5 couldn't start, 6-10 failed, 11-13 the step, 14 running. The name is ours. | — | IR 149 | — | — | — | [arc-fault](../topics/arc-fault.md) |
| `SettingsSyncCount` | Goes up by 1 each time settings that came from the DSP or the parallel master are stored. The name is ours. | — | IR 174 | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `GeneratorFanFlags` | Bit 2: the generator charges the battery. Bit 3: the generator start contact is closed. Bit 4: the flash type. Bits 8-11: fan 1-4 doesn't turn. Bits 12-15: fan 1-4 turns while it should be off. The name is ours. | — | IR 105 b2-15 | — | — | — | [bms](../topics/bms.md) |
| `FanSpeedManual` | Fixes the fan speed. 0 is automatic. A restart sets it back to 0. The name is ours. | HR 604 | — | HR 604 | — | — | [diagnostics](../topics/diagnostics.md) |
| `OutputPhaseOrder` | Which way round the second leg runs when the output is 120/208 V. The unit measures the grid and sets this itself. The name is ours. | HR 605 | — | HR 605 | — | — | [diagnostics](../topics/diagnostics.md) |
| `BMSChgTaperEn` | Lowers the charge current as the battery nears the charge voltage its BMS allows. The name is ours. | HR 610 | — | — | — | — | [diagnostics](../topics/diagnostics.md) |
| `ForceStandby` | Puts the inverter in standby. | HR 226 b5 | — | HR 226 b5 | — | — | [function-switches-2](../topics/function-switches-2.md) |
| `OfflineTimeoutEn` | Goes to standby when no Modbus request has come for the set time. | HR 226 b6 | — | HR 226 b6 | — | — | [function-switches-2](../topics/function-switches-2.md) |
| `OfflineTimeout` | How long the inverter keeps running without a Modbus request before it goes to standby, when that is switched on. It starts again at the second request. | HR 229 | — | HR 229 | — | — | [diagnostics](../topics/diagnostics.md) |
