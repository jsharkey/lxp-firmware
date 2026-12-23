# By field

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.

Where each model keeps a field. **Bold** is rated high or very high there; `?` is unconfirmed.

| field | what it is | 12000XP | 18kPV | 6000XP | XR 60 | GridBOSS |
|---|---|---|---|---|---|---|
| `State` | The operating mode as one code, in the low byte. The running codes are built from mode bits. Publish the code and a text for it; don't decode the bits. | **IR 0** | **IR 0** | **IR 0** | IR 0 | — |
| `Vpv1` | Voltage of PV input 1 (MPPT 1). | **IR 1** | **IR 1** | **IR 1** | IR 1 | — |
| `Vpv2` | Voltage of PV input 2 (MPPT 2). | **IR 2** | **IR 2** | **IR 2** | IR 2 | — |
| `Vbat` | Battery voltage. Where it comes from can depend on the battery type: the BMS on lithium, the inverter's own sample on lead-acid. | **IR 4** | **IR 4** | **IR 4** | IR 4 | — |
| `SOC` | Battery state of charge, 0-100. The BMS's value on a lithium battery that talks to the inverter. | **IR 5 b0-7** | **IR 5 b0-7** | **IR 5 b0-7** | IR 5 b0-7 | — |
| `SOH` | Battery state of health, from the BMS. | **IR 5 b8-15** | **IR 5 b8-15** | **IR 5 b8-15** | IR 5 b8-15 | — |
| `InternalFault` | A raw internal diagnostic word. No source defines its codes. | IR 6 | IR 6 | IR 6 | IR 6 | — |
| `Ppv1` | Power of PV input 1 (MPPT 1). | **IR 7** | **IR 7** | **IR 7** | IR 7 | — |
| `Ppv2` | Power of PV input 2 (MPPT 2). | **IR 8** | **IR 8** | **IR 8** | IR 8 | — |
| `Pcharge` | Power into the battery. 0 while discharging. | **IR 10** | **IR 10** | **IR 10** | IR 10 | — |
| `Pdischarge` | Power out of the battery. 0 while charging. | **IR 11** | **IR 11** | **IR 11** | IR 11 | — |
| `VacR` | Grid voltage. L1-L2 on a split-phase unit. | **IR 12** | **IR 12** | **IR 12** | IR 12 | — |
| `GenVoltMirror` | The same word as GenVolt (IR 121), so publish only one of them. | **IR 13** | — | **IR 13** | — | — |
| `StatusFlags` | A status word. Bit 10 is generator charging active; bit 11 is a confirmation flag that the generator-charge logic tests. The other bits aren't traced. | IR 14 | — | — | — | — |
| `Fac` | Grid frequency. | **IR 15** | **IR 15** | **IR 15** | IR 15 | — |
| `Pinv` | Power from DC to AC that the inverter puts out on its AC side. | **IR 16** | **IR 16** | **IR 16** | IR 16 | — |
| `Prec` | Power that the inverter draws from its AC side to charge the battery. | **IR 17** | **IR 17** | **IR 17** | IR 17 | — |
| `IinvRMS` | Inverter output current, RMS. Which point of the circuit it measures isn't traced. | IR 18 | IR 18 | IR 18 | IR 18 | — |
| `PF` | Power factor, encoded in two ranges by the Modbus PDF: 0-1000 is x / 1000, and 1000-2000 is (1000 - x) / 1000, taken as the other sign. No screen shows it, and the encoding is untested. | IR 19 | IR 19 | IR 19 | IR 19 | — |
| `VepsR` | Measured output voltage of the backup (EPS, UPS) port, L1-L2. Not a setting. | **IR 20** | **IR 20** | **IR 20** | IR 20 | — |
| `RunTrace_NextStatus` | Two debug codes. No source lists the values. | **IR 21** | — | **IR 21** | — | — |
| `ExitReason2` | A raw debug code. No source lists the values. | IR 22 | **IR 22** | — | IR 22 | — |
| `Feps` | Frequency of the backup (EPS) output. | **IR 23** | **IR 23** | **IR 23** | IR 23 | — |
| `Peps` | Active power of the backup (EPS) output. One of the two terms of the total load (IR 170). | **IR 24** | **IR 24** | **IR 24** | IR 24 | — |
| `Seps` | Apparent power of the backup (EPS) output. | **IR 25** | **IR 25** | **IR 25** | IR 25 | — |
| `Ptogrid` | Power sent to the grid. 0 while importing. | IR 26 | **IR 26** | IR 26 | IR 26 | — |
| `Ptouser` | Power drawn from the grid. 0 while exporting. | **IR 27** | **IR 27** | **IR 27** | IR 27 | — |
| `Epv1_day` | Energy from PV input 1 today. | **IR 28** | **IR 28** | **IR 28** | IR 28 | — |
| `Epv2_day` | Energy from PV input 2 today. | **IR 29** | **IR 29** | **IR 29** | IR 29 | — |
| `Einv_day` | Energy the inverter put out on its AC side today. Pinv added up, in some operating states only. | **IR 31** | **IR 31** | **IR 31** | IR 31 | — |
| `Erec_day` | Energy drawn from the AC side to charge the battery today. Prec added up, in some operating states only. | **IR 32** | **IR 32** | **IR 32** | IR 32 | — |
| `Echg_day` | Energy into the battery today. Pcharge added up, in some operating states only. | **IR 33** | **IR 33** | **IR 33** | IR 33 | — |
| `Edischg_day` | Energy out of the battery today. Pdischarge added up, in some operating states only. | **IR 34** | **IR 34** | **IR 34** | IR 34 | — |
| `Eeps_day` | Energy from the backup (EPS) output today. Peps added up, in some operating states only. | **IR 35** | **IR 35** | **IR 35** | IR 35 | — |
| `Etogrid_day` | Energy sent to the grid today. Ptogrid added up, in some operating states only. | IR 36 | **IR 36** | IR 36 | IR 36 | — |
| `Etouser_day` | Energy drawn from the grid today. Ptouser added up, in some operating states only. | **IR 37** | **IR 37** | **IR 37** | IR 37 | — |
| `Vbus1` | Voltage of internal DC bus 1. A diagnostic reading; no source says which physical bus it is. | **IR 38** | **IR 38** | **IR 38** | IR 38 | — |
| `Vbus2` | Voltage of internal DC bus 2. A diagnostic reading. The half-bus voltage is IR 120. | **IR 39** | **IR 39** | **IR 39** | IR 39 | — |
| `Epv1_all` | Energy from PV input 1 over the unit's life. | **IR 40** | **IR 40** | **IR 40** | IR 40 | — |
| `Epv2_all` | Energy from PV input 2 over the unit's life. | **IR 42** | **IR 42** | **IR 42** | IR 42 | — |
| `Einv_all` | Energy the inverter put out on its AC side over the unit's life. Counted in the same states as Einv_day. | **IR 46** | **IR 46** | **IR 46** | IR 46 | — |
| `Erec_all` | Energy drawn from the AC side to charge the battery over the unit's life. Counted in the same states as Erec_day. | **IR 48** | **IR 48** | **IR 48** | IR 48 | — |
| `Echg_all` | Energy into the battery over the unit's life. Counted in the same states as Echg_day. | **IR 50** | **IR 50** | **IR 50** | IR 50 | — |
| `Edischg_all` | Energy out of the battery over the unit's life. Counted in the same states as Edischg_day. | **IR 52** | **IR 52** | **IR 52** | IR 52 | — |
| `Eeps_all` | Energy from the backup (EPS) output over the unit's life. Counted in the same states as Eeps_day. | **IR 54** | **IR 54** | **IR 54** | IR 54 | — |
| `Etogrid_all` | Energy sent to the grid over the unit's life. Counted in the same states as Etogrid_day. | IR 56 | **IR 56** | IR 56 | IR 56 | — |
| `Etouser_all` | Energy drawn from the grid over the unit's life. Counted in the same states as Etouser_day. | **IR 58** | **IR 58** | **IR 58** | IR 58 | — |
| `Vpv3` | Voltage of PV input 3 (MPPT 3). | — | **IR 3** | IR 3 | IR 3 | — |
| `Ppv3` | Power of PV input 3 (MPPT 3). | — | **IR 9** | — | IR 9 | — |
| `NoDisChgReason` | Two debug codes for why the battery may not discharge or charge. | — | **IR 13 b0-7** | — | IR 13 | — |
| `GridOnOffCount` | How often the unit has switched between grid-tied and off-grid, counting both ways. Wraps at 65535. | — | **IR 14** | — | IR 14 | — |
| `ExitReason1` | A raw debug code. No source lists the values. | **IR 582** | **IR 21** | IR 582 | IR 21 | — |
| `Epv3_day` | Energy from PV input 3 today. | — | **IR 30** | — | IR 30 | — |
| `Epv3_all` | Energy from PV input 3 over the unit's life. | — | **IR 44** | — | IR 44 | — |
| `VacT` | The Modbus PDF's name. No model is known to serve it. | — | — | IR 14? | — | — |
| `VepsT` | The Modbus PDF's name. No model is known to serve it. | — | — | IR 22? | — | — |
| `FaultCode` | One bit per active fault; 0 is no fault. Bit 16 is code E016. On the inverters, bits follow their cause and don't latch. What a bit means depends on the model. generated/fault-codes.md lists them. | **IR 60** | **IR 60** | **IR 60** | IR 60 | IR 122 |
| `WarningCode` | One bit per active warning; 0 is no warning. Bit 8 is code W008. On the inverters, bits follow their cause and don't latch. What a bit means depends on the model. generated/fault-codes.md lists them. | **IR 62** | **IR 62** | **IR 62** | IR 62 | IR 124 |
| `Tradiator1` | A power-stage temperature, without its decimal. The place it is measured depends on the model. | **IR 65** | **IR 65** | **IR 65** | IR 65 | — |
| `Tradiator2` | Another power-stage temperature, without its decimal. The place it is measured depends on the model. | **IR 66** | **IR 66** | **IR 66** | IR 66 | — |
| `Uart4Status` | Status bits of the devices on UART4. Bit 0 is set while frames arrive from the AFCI board; the others come from the meter code. The name is ours. | IR 68 | IR 68? | IR 68? | IR 68? | — |
| `RunningTime` | Seconds in operation. Clearing the energy record (HR 11) resets it. | IR 69 | IR 69 | IR 69 | IR 69 | — |
| `AutoTestStart` | Whether the grid-protection self-test has been started. | IR 71 b0-3 | IR 71 b0-3 | IR 71 b0-3 | IR 71 b0-3 | — |
| `ubAutoTestStatus` | How the grid-protection self-test stands. The codes are the Modbus PDF's and aren't traced. | IR 71 b4-7 | IR 71 b4-7 | IR 71 b4-7 | IR 71 b4-7 | — |
| `ubAutoTestStep` | Which trip point the self-test is on: a voltage (V) or frequency (F) limit, low (L) or high (H). The codes are the Modbus PDF's and aren't traced. | IR 71 b8-11 | IR 71 b8-11 | IR 71 b8-11 | IR 71 b8-11 | — |
| `wAutoTestLimit` | Trip limit of the current step. The unit follows the step (IR 71 bits 8-11). | IR 72 | IR 72 | IR 72 | IR 72 | — |
| `uwAutoTestDefaultTime` | Set trip time of the current step, copied from the step's holding register. | IR 73 | IR 73 | IR 73 | IR 73 | — |
| `uwAutoTestTripValue` | The value at which the step tripped. The unit follows the step (IR 71 bits 8-11). | IR 74 | IR 74 | IR 74 | IR 74 | — |
| `uwAutoTestTripTime` | How long the step took to trip. | IR 75 | IR 75 | IR 75 | IR 75 | — |
| `StatusBits76` | Internal status bits of unknown meaning. The name is ours. | IR 76 | IR 76? | IR 76? | IR 76? | — |
| `ACInputType` | Which source is on the AC input. Mask the bit: the rest of the word holds other flags. | **IR 77 b0** | IR 77 b0 | **IR 77 b0** | IR 77 b0 | — |
| `ACCoupleFlow` | Set while AC couple is active and its power (IR 153) isn't 0. The name is ours. | IR 77 b1 | IR 77 b1 | IR 77 b1 | IR 77 b1 | — |
| `ACCoupleActive` | Whether AC couple is on. The name is ours. | **IR 77 b2** | **IR 77 b2** | **IR 77 b2** | IR 77 b2 | — |
| `SmartLoadFlow` | Set while Smart Load is active and its power (IR 232) isn't 0. The name is ours. | IR 77 b3 | IR 77 b3? | IR 77 b3 | IR 77 b3 | — |
| `SmartLoadActive` | Whether Smart Load is on. The name is ours. | **IR 77 b4** | IR 77 b4? | **IR 77 b4** | IR 77 b4 | — |
| `StatusBit77_5` | Set on every pass of the status routine. Its meaning isn't known. The name is ours. | IR 77 b5 | IR 77 b5? | IR 77 b5 | IR 77 b5? | — |
| `StatusBits77_6` | Not traced on any model. The name is ours. | IR 77 b6-15 | IR 77 b6-15 | IR 77 b6-15 | IR 77 b6-15 | — |
| `BatPackGroups` | Low byte: how many groups of packs the per-pack registers (IR 5000 up) hold. Bit 8: set once the packs have been counted. The name is ours. | IR 79 | IR 79? | IR 79? | IR 79 | — |
| `BatTypeEcho` | A packed copy of battery bits from HR 0, plus two more fields. Reading them as battery type and lithium brand is a guess. The name is ours. | IR 80 | IR 80? | IR 80? | IR 80 | — |
| `MaxChgCurr` | The most current the battery may be charged with. | **IR 81** | **IR 81** | **IR 81** | IR 81 | — |
| `MaxDischgCurr` | The most current the battery may deliver. | **IR 82** | **IR 82** | **IR 82** | IR 82 | — |
| `ChargeVoltRef` | The voltage the battery is charged to. | **IR 83** | **IR 83** | **IR 83** | IR 83 | — |
| `DischgCutVolt` | The voltage at which discharging stops, as the BMS reports it. | **IR 84** | **IR 84** | **IR 84** | IR 84 | — |
| `BatStatus0_BMS` | A status word that the Modbus PDF gives to the BMS. | IR 85 | — | IR 85 | IR 85 | — |
| `BatStatus1_BMS` | A status word that the Modbus PDF gives to the BMS. | IR 86 | — | IR 86 | IR 86 | — |
| `BatStatus2_BMS` | The Modbus PDF only calls it BMS status 2. Where it is traced, the high byte is the request flags of the battery's CAN frame 0x35C. | IR 87 | — | IR 87 | IR 87 | — |
| `BatStatus3_BMS` | The Modbus PDF only calls it BMS status 3. Where it is traced, it holds the same bits as FaultCode_BMS (IR 99). | IR 88 | — | IR 88 | IR 88 | — |
| `BatStatus4_BMS` | The Modbus PDF only calls it BMS status 4. Where it is traced, it holds the same bits as WarningCode_BMS (IR 100). | IR 89 | — | IR 89 | IR 89 | — |
| `SafetyWord1` | A status word from the safety processor, not from the battery. Its meaning isn't known. | IR 90 | — | — | — | — |
| `SafetyWord2` | A status word from the safety processor, not from the battery. Its meaning isn't known. | IR 92 | — | — | — | — |
| `SafetyWord3` | A status word from the safety processor, not from the battery. Its meaning isn't known. | IR 94 | — | — | — | — |
| `BatStatus_INV` | The inverter's own summary of the battery state, as bits. | **IR 95** | — | IR 95 | IR 95 | — |
| `BatParallelNum` | How many packs the BMS reports in parallel. | IR 96 | IR 96 | IR 96 | IR 96 | — |
| `BatCapacity` | Capacity of the whole battery bank. | **IR 97** | **IR 97** | **IR 97** | IR 97 | — |
| `BatCurrent_BMS` | Battery current as the BMS reports it. Positive is charging. The Modbus PDF's 0.01 A is wrong. | **IR 98** | **IR 98** | **IR 98** | IR 98 | — |
| `FaultCode_BMS` | The BMS's own fault and protection bits, passed on raw. Screens call it BMSEvent1. | **IR 99** | **IR 99** | **IR 99** | IR 99 | — |
| `WarningCode_BMS` | The BMS's own warning and alarm bits, passed on raw. Screens call it BMSEvent2. | **IR 100** | **IR 100** | **IR 100** | IR 100 | — |
| `MaxCellVolt_BMS` | Highest cell voltage in the battery bank. | **IR 101** | **IR 101** | **IR 101** | IR 101 | — |
| `MinCellVolt_BMS` | Lowest cell voltage in the battery bank. | **IR 102** | **IR 102** | **IR 102** | IR 102 | — |
| `MaxCellTemp_BMS` | Highest cell temperature in the battery bank. | **IR 103** | **IR 103** | **IR 103** | IR 103 | — |
| `MinCellTemp_BMS` | Lowest cell temperature in the battery bank. | **IR 104** | **IR 104** | **IR 104** | IR 104 | — |
| `DspWord105` | A telemetry word divided by 10. Not a BMS update state, whatever the Modbus PDF says. | IR 105 | — | IR 105 | — | — |
| `CycleCnt_BMS` | Charge and discharge cycles, from the BMS. | **IR 106** | **IR 106** | **IR 106** | IR 106 | — |
| `BatVoltSample_INV` | Battery voltage as the inverter measures it, not the BMS. | **IR 107** | **IR 107** | **IR 107** | IR 107 | — |
| `MasterOrSlave` | This unit's role in a parallel system. | IR 113 b0-1 | **IR 113 b0-1** | IR 113 b0-1 | IR 113 b0-1 | — |
| `SingleOrThreePhase` | The leg this unit is assigned to in a parallel system. The Modbus PDF's name is misleading: it doesn't tell single from three phase. | **IR 113 b2-3** | **IR 113 b2-3** | **IR 113 b2-3** | IR 113 b2-3 | — |
| `ParallelNum` | How many inverters are in the parallel system. | **IR 113 b8-15** | **IR 113 b8-15** | **IR 113 b8-15** | IR 113 b8-15 | — |
| `SerialNumber` | The 10-character serial number, a copy of HR 2-6. Two ASCII characters per register, the first in the low byte. | **IR 115** | **IR 115** | **IR 115** | IR 115 | — |
| `VBusP` | Voltage of the positive half of the DC bus. | **IR 120** | **IR 120** | **IR 120** | IR 120 | — |
| `EPSVoltL1N` | Voltage of the backup (EPS) output, L1 to neutral. | **IR 127** | **IR 127** | **IR 127** | IR 127 | — |
| `EPSVoltL2N` | Voltage of the backup (EPS) output, L2 to neutral. | **IR 128** | **IR 128** | **IR 128** | IR 128 | — |
| `Peps_L1N` | Active power of the backup (EPS) output, leg L1. | **IR 129** | **IR 129** | **IR 129** | IR 129 | — |
| `Peps_L2N` | Active power of the backup (EPS) output, leg L2. | **IR 130** | **IR 130** | **IR 130** | IR 130 | — |
| `Seps_L1N` | Apparent power of the backup (EPS) output, leg L1. | **IR 131** | **IR 131** | **IR 131** | IR 131 | — |
| `Seps_L2N` | Apparent power of the backup (EPS) output, leg L2. | **IR 132** | **IR 132** | **IR 132** | IR 132 | — |
| `EepsL1N_day` | Energy from the backup (EPS) output today, leg L1. | **IR 133** | **IR 133** | **IR 133** | IR 133 | — |
| `EepsL2N_day` | Energy from the backup (EPS) output today, leg L2. | **IR 134** | **IR 134** | **IR 134** | IR 134 | — |
| `EepsL1N_all` | Energy from the backup (EPS) output over the unit's life, leg L1. | **IR 135** | **IR 135** | **IR 135** | IR 135 | — |
| `EepsL2N_all` | Energy from the backup (EPS) output over the unit's life, leg L2. | **IR 137** | **IR 137** | **IR 137** | IR 137 | — |
| `Tinner` | A board temperature, without its decimal. Which sensor it is depends on the model. | — | **IR 64** | IR 64 | IR 64 | — |
| `OcpCount` | How often the hardware over-current protection has tripped. Wraps at 65535. | — | **IR 67** | — | IR 67 | — |
| `Word78` | A word of unknown meaning. The name is ours. | — | IR 78 | — | — | — |
| `BMSFWUpdateState` | The Modbus PDF's name: 1 upgrading, 2 successful, 3 failed. No model is known to serve it. | — | IR 105? | — | IR 105? | — |
| `T1` | A temperature on another board than IR 64-66. The Modbus PDF calls it 12K BT temperature. Not the T1 on the screens, which is IR 65. | — | **IR 108** | — | IR 108 | — |
| `Pload_home` | The load power that the home page shows, without the EPS output. The name is ours. | — | **IR 114** | — | IR 114 | — |
| `ReactivePower` | A reactive power, worked out from an apparent and an active power. Which ones isn't traced. The name is ours. | — | IR 139? | — | IR 139 | — |
| `Tbat` | The Modbus PDF's name for this temperature. The battery's own cell temperatures are IR 103 and 104. | — | — | IR 67 | — | — |
| `BatStatus5_BMS` | A status word that the Modbus PDF gives to the BMS. | — | — | IR 90? | IR 90 | — |
| `BatStatus6_BMS` | A status word that the Modbus PDF gives to the BMS. | — | — | IR 91? | IR 91 | — |
| `BatStatus7_BMS` | A status word that the Modbus PDF gives to the BMS. | — | — | IR 92? | IR 92 | — |
| `BatStatus8_BMS` | A status word that the Modbus PDF gives to the BMS. | — | — | IR 93? | IR 93 | — |
| `BatStatus9_BMS` | A status word that the Modbus PDF gives to the BMS. | — | — | IR 94? | IR 94 | — |
| `HardwareStraps` | Hardware version bits, read from the code only: bits 0-1, 3-4 and 6-8 come from DSP pins, bits 12-14 from an ARM analog input. | — | — | — | IR 78 | — |
| `Paccouple` | Power coming in from an AC-coupled PV inverter. Never negative. The name is ours. | **IR 153** | **IR 153** | **IR 153** | IR 153 | — |
| `Pload` | Total load power. Never negative. | IR 170 | **IR 170** | IR 170 | IR 170 | — |
| `Eload_day` | Energy used by the load today. The inverter's own sum of Pload. The name is ours. | — | **IR 171** | — | IR 171 | — |
| `Eload_all` | Energy used by the load over the unit's life. The inverter's own sum of Pload. The name is ours. | — | **IR 172** | — | IR 172 | — |
| `StatusBits174` | Internal status bits of unknown meaning. The name is ours. | IR 174 | IR 174? | IR 174? | — | — |
| `DspSettingsFail` | How often the ARM gave up after sending its settings to the DSP 8 times without a match. Known from the code only. The name is ours. | — | — | — | IR 174 | — |
| `EpsRetryCountdown` | Seconds until the inverter tries again after an overload of the backup (EPS) output. The name is ours. | — | IR 175 | — | IR 175 | — |
| `GenVoltL1N` | Generator voltage, L1 to neutral. Reads 0 under 10.0 V. | **IR 195** | — | **IR 195** | — | — |
| `GenVoltL2N` | Generator voltage, L2 to neutral. Reads 0 under 10.0 V. | **IR 196** | — | **IR 196** | — | — |
| `PowerSlot` | Eight internal powers. Which ones isn't traced. The name is ours. | IR 197-204 | — | IR 197-204 | — | — |
| `Word210` | An internal word, changed on the way out in a way that isn't decoded. The name is ours. | IR 210 | — | IR 210 | IR 210 | — |
| `Peps_port` | Power out of the backup (EPS) port, on-grid and off-grid. | IR 211 | — | IR 211 | — | — |
| `Pgrid_side` | Load on the grid side: the on-grid load without the smart load (Psmart) and the EPS port (Peps_port). Never negative. | IR 212 | — | IR 212 | — | — |
| `Word213` | An internal word of unknown meaning. The name is ours. | IR 213 | — | IR 213 | — | — |
| `Psmart` | Power out of the port that feeds the smart load. | **IR 232** | — | **IR 232** | IR 232 | — |
| `Eaccouple_day` | Energy from the AC-coupled PV inverter today. The inverter's own sum of Paccouple. The name is ours. | **IR 233** | — | **IR 233** | IR 233 | — |
| `Eaccouple_all` | Energy from the AC-coupled PV inverter over the unit's life. The inverter's own sum of Paccouple. The name is ours. | **IR 234** | — | **IR 234** | IR 234 | — |
| `FaultHistTime1` | When the fault started: year and month, packed as in HR 12. Entry 0 is the newest. | IR 400+6k x20 | — | IR 400+6k x20 | — | — |
| `FaultHistTime2` | When the fault started: day and hour, packed as in HR 13. Entry 0 is the newest. | IR 401+6k x20 | — | IR 401+6k x20 | — | — |
| `FaultHistTime3` | When the fault started: minute and second, packed as in HR 14. Entry 0 is the newest. | IR 402+6k x20 | — | IR 402+6k x20 | — | — |
| `FaultHistCode` | Which fault started: its bit number in FaultCode (IR 60/61). An empty entry is all zeros, and 0 is also a valid code, so test the time words. | IR 403+6k x20 | — | IR 403+6k x20 | — | — |
| `FaultHistSpare` | Always 0. | IR 404-405+6k x20 | — | IR 404-405+6k x20 | — | — |
| `WarnHistTime1` | When the warning started: year and month, packed as in HR 12. Entry 0 is the newest. | IR 1000+6k x20 | — | IR 1000+6k x20 | — | — |
| `WarnHistTime2` | When the warning started: day and hour, packed as in HR 13. Entry 0 is the newest. | IR 1001+6k x20 | — | IR 1001+6k x20 | — | — |
| `WarnHistTime3` | When the warning started: minute and second, packed as in HR 14. Entry 0 is the newest. | IR 1002+6k x20 | — | IR 1002+6k x20 | — | — |
| `WarnHistCode` | Which warning started: its bit number in WarningCode (IR 62/63). An empty entry is all zeros, and 0 is also a valid code, so test the time words. | IR 1003+6k x20 | — | IR 1003+6k x20 | — | — |
| `WarnHistSpare` | Always 0. | IR 1004-1005+6k x20 | — | IR 1004-1005+6k x20 | — | — |
| `UnknownTable` | 300 words that are cleared at boot. Nothing was found that writes them. The name is ours. | IR 600-899 | — | IR 600-899 | — | — |
| `VbusN` | Voltage of the negative half of the DC bus. | **IR 554** | — | **IR 554** | — | — |
| `MeterRaw` | Raw values from the meter on UART4, the low word of each. Which quantity each one holds isn't traced. The name is ours. | IR 568-576 | — | IR 568-576 | — | — |
| `EngineeringWord` | An internal word, for diagnosis only. The register file lists where each comes from. Two are understood: IR 583 is the signed Smart Load port power in W, and bit 2 of IR 597 says that the port has engaged. The name is ours. | IR 521-553, 555-567, 577-581, 583-598 | — | IR 521-553, 555-567, 577-581, 583-598 | — | — |
| `PackProtection` | The battery pack's active protections, with the bits of its CAN frame 0x359. | IR 5000+30k x4 | IR 5000+30k x4 | IR 5000+30k x4 | IR 5000+30k x4 | — |
| `PackAlarm` | The battery pack's active alarms, with the bits of its CAN frame 0x359. | IR 5001+30k x4 | IR 5001+30k x4 | IR 5001+30k x4 | IR 5001+30k x4 | — |
| `PackStatus` | How many packs the stack has, and whether this pack may be charged and discharged. | IR 5002+30k x4 | IR 5002+30k x4 | IR 5002+30k x4 | IR 5002+30k x4 | — |
| `PackCapacity` | The battery pack's capacity. | IR 5003+30k x4 | IR 5003+30k x4 | IR 5003+30k x4 | IR 5003+30k x4 | — |
| `PackChargeVolt` | The voltage the battery pack asks to be charged to. Fixed per cell count. | IR 5004+30k x4 | IR 5004+30k x4 | IR 5004+30k x4 | IR 5004+30k x4 | — |
| `PackMaxChgCurr` | The battery pack's charge-current limit. | IR 5005+30k x4 | IR 5005+30k x4 | IR 5005+30k x4 | IR 5005+30k x4 | — |
| `PackMaxDischgCurr` | The battery pack's discharge-current limit. | IR 5006+30k x4 | IR 5006+30k x4 | IR 5006+30k x4 | IR 5006+30k x4 | — |
| `PackDischgCutVolt` | The battery pack's discharge cut-off voltage. Fixed per cell count. | IR 5007+30k x4 | IR 5007+30k x4 | IR 5007+30k x4 | IR 5007+30k x4 | — |
| `PackVolt` | The battery pack's own voltage, finer than Vbat (IR 4). 0 means the slot is empty. | **IR 5008+30k x4** | IR 5008+30k x4 | IR 5008+30k x4 | IR 5008+30k x4 | — |
| `PackCurrent` | The battery pack's current. Positive is charging. | IR 5009+30k x4 | IR 5009+30k x4 | IR 5009+30k x4 | IR 5009+30k x4 | — |
| `PackSOC_SOH` | The battery pack's state of charge and state of health. | **IR 5010+30k x4** | IR 5010+30k x4 | IR 5010+30k x4 | IR 5010+30k x4 | — |
| `PackCycles` | The battery pack's cycle count. | **IR 5011+30k x4** | IR 5011+30k x4 | IR 5011+30k x4 | IR 5011+30k x4 | — |
| `PackMaxCellTemp` | The battery pack's highest cell temperature, in steps of 1 °C. How it shows a negative value isn't tested. | **IR 5012+30k x4** | IR 5012+30k x4 | IR 5012+30k x4 | IR 5012+30k x4 | — |
| `PackMinCellTemp` | The battery pack's lowest cell temperature, in steps of 1 °C. How it shows a negative value isn't tested. | **IR 5013+30k x4** | IR 5013+30k x4 | IR 5013+30k x4 | IR 5013+30k x4 | — |
| `PackMaxCellVolt` | The battery pack's highest cell voltage. | **IR 5014+30k x4** | IR 5014+30k x4 | IR 5014+30k x4 | IR 5014+30k x4 | — |
| `PackMinCellVolt` | The battery pack's lowest cell voltage. | **IR 5015+30k x4** | IR 5015+30k x4 | IR 5015+30k x4 | IR 5015+30k x4 | — |
| `PackCellTempSensors` | Which temperature sensors read highest and lowest, counted from 1. | IR 5016+30k x4 | IR 5016+30k x4 | IR 5016+30k x4 | IR 5016+30k x4 | — |
| `PackCellNumbers` | Which cells have the highest and lowest voltage, counted from 1. | IR 5017+30k x4 | IR 5017+30k x4 | IR 5017+30k x4 | IR 5017+30k x4 | — |
| `PackFirmware` | The battery's firmware version: 0x0203 is Z02T03. | IR 5018+30k x4 | IR 5018+30k x4 | IR 5018+30k x4 | IR 5018+30k x4 | — |
| `PackName` | The battery pack's name in ASCII, two characters per register, the first in the low byte. Some batteries send their serial number, so treat it as private. The high byte of the last register isn't text: it is the pack number, from 0. | **IR 5019+30k x4** | IR 5019+30k x4 | IR 5019+30k x4 | IR 5019+30k x4 | — |
| `GenVolt` | Voltage at the generator port. | **IR 121** | **IR 121** | **IR 121** | IR 121 | **IR 3** |
| `GenFreq` | Frequency at the generator port. | **IR 122** | **IR 122** | **IR 122** | IR 122 | **IR 130** |
| `GenPower` | Power at the GEN port. The port also carries AC-coupled PV, so it isn't always a generator's. | — | **IR 123** | IR 123? | IR 123 | — |
| `Egen_day` | Today's energy at the GEN port, from the same power as GenPower. | — | **IR 124** | IR 124? | IR 124 | IR 50 |
| `Egen_all` | Lifetime energy at the GEN port, counted as Egen_day. | — | **IR 125** | — | IR 125 | IR 84 |
| `VgridL1N` | Split-phase grid voltage, L1 to neutral. | **IR 193** | **IR 140** | **IR 193** | IR 140 | — |
| `VgridL2N` | Split-phase grid voltage, L2 to neutral. | **IR 194** | **IR 141** | **IR 194** | IR 141 | — |
| `ACFirstActive` | 1 while the inverter's clock is inside any AC First window (HR 152-157). It compares only the clock and the windows, so it doesn't say that the grid is carrying the loads. | **IR 126 b8** | — | **IR 126 b8** | — | — |
| `AFCI_CurrCH1` | The arc-fault board's current for this PV channel. 0 with PV Arc off or no board. | IR 140 | — | IR 140 | — | — |
| `AFCI_CurrCH2` | The arc-fault board's current for this PV channel. 0 with PV Arc off or no board. | IR 141 | — | IR 141 | — | — |
| `AFCI_CurrCH3` | The arc-fault board's current for this PV channel. 0 with PV Arc off or no board. | IR 142 | — | IR 142 | — | — |
| `AFCI_CurrCH4` | The arc-fault board's current for this PV channel. 0 with PV Arc off or no board. | IR 143 | — | IR 143 | — | — |
| `AFCIFlag_ArcAlarm` | Latched arc alarm, bit n = channel n+1. Set when that channel's arc level exceeds HR 180, if the channel is enabled in HR 602. Raises W002 and nothing else. Clears on PV Arc Fault Clear, PV Arc off or a boot, not on link loss. | **IR 144 b0-3** | — | **IR 144 b0-3** | — | — |
| `AFCIFlag_SelfTestResult` | Per-channel self-test failure, by the Modbus PDF. Always 0 where we looked, as no code sets it. | IR 144 b4-7 | — | IR 144 b4-7 | — | — |
| `AFCI_ArcCH1` | The arc-fault board's real-time arc level for this PV channel, in the same (unnamed) unit as HR 180. | IR 145 | — | IR 145 | — | — |
| `AFCI_ArcCH2` | The arc-fault board's real-time arc level for this PV channel, in the same (unnamed) unit as HR 180. | IR 146 | IR 146? | IR 146 | — | — |
| `AFCI_ArcCH3` | The arc-fault board's real-time arc level for this PV channel, in the same (unnamed) unit as HR 180. | IR 147 | IR 147? | IR 147 | — | — |
| `AFCI_ArcCH4` | The arc-fault board's real-time arc level for this PV channel, in the same (unnamed) unit as HR 180. | IR 148 | IR 148? | IR 148 | — | — |
| `AFCI_MaxArcCH1` | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. | IR 149 | IR 149? | IR 149 | — | — |
| `AFCI_MaxArcCH2` | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. | IR 150 | IR 150? | IR 150 | — | — |
| `AFCI_MaxArcCH3` | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. | IR 151 | IR 151? | IR 151 | — | — |
| `AFCI_MaxArcCH4` | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. | IR 152 | IR 152? | IR 152 | — | — |
| `UptimeSeconds` | Free-running seconds counter that wraps at 65536. | IR 123 | — | — | — | — |
| `StatusBytes` | Two unrelated status bytes. | IR 124 | — | — | — | — |
| `ArmFlags` | The communication CPU's own flag word. Only some bits are known. | IR 125 | — | IR 125 | — | — |
| `InvRecCurrLimit` | Two current limits, one byte each. Manufacturer debug data. | — | IR 142 | — | IR 142 | — |
| `DisChgCurrLimit` | Two current limits, one byte each. Manufacturer debug data. | — | IR 143 | — | IR 143 | — |
| `LimitReason` | Two debug codes, one byte each. The values are undocumented. | — | **IR 144** | — | IR 144 | — |
| `StatusPre_SubStatus` | Two debug status bytes. The values are undocumented. | — | **IR 145** | — | IR 145 | — |
| `GenRelayCount` | A count of changes on the hardware input that follows the generator / smart-port relay. | — | — | — | IR 146 | — |
| `RelayGridReason` | Two debug codes, one byte each. The values aren't decoded. | — | — | — | IR 148 | — |
| `BatFWUpdateResult` | Result flags for five device types, read from the code only. | — | — | — | IR 149 | — |
| `DspStartFlags` | Internal flags set while the inverter starts up or updates its DSP, read from the code only. | — | — | — | IR 150 | — |
| `ArmEventCount` | Counts events in one module of the ARM firmware, 1 to 65534. Which events is not known. | — | — | — | IR 152 | — |
| `ParallelStartReason` | Why a parallel system isn't allowed to start (1-13). 2, 3 and 4 go with warnings 12, 13 and 15; the rest aren't decoded. | — | — | — | IR 151 | — |
| `ACSource` | Which source the unit has selected. 1 is also the fallback, so it doesn't prove the grid is up. | — | — | — | — | IR 126 |
| `ModelLow` | Low half of the 32-bit model code. Screens show the code in hex. The bit fields are listed separately. | **HR 0** | **HR 0** | **HR 0** | HR 0 | HR 0 |
| `GridDefaultSel` | Which set of grid-protection defaults the unit loads. The name is ours. | HR 0 b0-4 | HR 0 b0-4 | HR 0 b0-4 | HR 0 b0-4 | HR 0 b0-4 |
| `PowerRatingCode` | Which rated power the unit uses. The name is ours. | HR 0 b5-7 | HR 0 b5-7 | HR 0 b5-7 | HR 0 b5-7 | HR 0 b5-7 |
| `BatteryType` | The kind of battery. | **HR 0 b8-9** | **HR 0 b8-9** | **HR 0 b8-9** | HR 0 b8-9 | HR 0 b8-9 |
| `LithiumType` | The brand of the lithium battery, which picks the protocol to talk to it. The names of the codes differ between sources. | **HR 0 b10-14** | **HR 0 b10-14** | **HR 0 b10-14** | HR 0 b10-14 | HR 0 b10-14 |
| `LeadAcidCapacity` | The capacity of the lead-acid battery. Custom takes it from HR 147. | **HR 0 b10-14** | HR 0 b10-14 | **HR 0 b10-14** | HR 0 b10-14 | HR 0 b10-14 |
| `ModelLow_b15` | A bit of unknown meaning. The name is ours. | HR 0 b15 | HR 0 b15 | HR 0 b15 | HR 0 b15 | HR 0 b15 |
| `ModelHigh` | High half of the 32-bit model code. Screens show the code in hex. The bit fields are listed separately. | **HR 1** | **HR 1** | **HR 1** | HR 1 | HR 1 |
| `AFCIPollEn` | Whether the unit measures the grid with a meter or with CTs, or on some models whether it polls the arc-fault board. The name is ours. | HR 1 b0 | **HR 1 b0** | HR 1 b0 | HR 1 b0 | HR 1 b0 |
| `MeterBrand` | The brand of the grid meter. | HR 1 b1-2 | **HR 1 b1-2** | HR 1 b1-2 | HR 1 b1-2 | HR 1 b1-2 |
| `ModelHigh_b3` | What it does differs by model. The name is ours. | HR 1 b3 | HR 1 b3 | HR 1 b3 | HR 1 b3 | HR 1 b3 |
| `ModelHigh_b15` | A bit of unknown meaning. The name is ours. | HR 1 b15 | HR 1 b15 | HR 1 b15 | HR 1 b15 | HR 1 b15 |
| `SN` | The unit's serial number: ten ASCII characters, two per register, the first in the low byte. Treat it as private, and as plain text: nothing uses the meaning of the characters. | **HR 2** | **HR 2** | **HR 2** | HR 2 | **HR 2** |
| `FWCode` | Four ASCII characters, two per register, the first in the low byte. It is the part of the firmware version before the dash. The name is ours. | **HR 7** | **HR 7** | **HR 7** | HR 7 | **HR 7** |
| `SlaveVer` | Firmware version of the redundant (safety) CPU. | HR 9 b0-7 | HR 9 b0-7 | **HR 9 b0-7** | HR 9 b0-7 | HR 9 b0-7 |
| `ComVer` | Firmware version of the communication CPU (ARM), a constant of each build. It decides the unit of HR 176. | HR 9 b8-15 | HR 9 b8-15 | **HR 9 b8-15** | HR 9 b8-15 | HR 9 b8-15 |
| `CntlVer` | Firmware version of the control CPU (DSP). Screens show it as two hex digits at the end of the version. | **HR 10 b0-7** | **HR 10 b0-7** | **HR 10 b0-7** | HR 10 b0-7 | HR 10 b0-7 |
| `FWVer` | A constant 1 of unknown meaning. No screen shows it. | HR 10 b8-15 | HR 10 b8-15 | HR 10 b8-15 | HR 10 b8-15 | HR 10 b8-15 |
| `ResetSetting_EnergyRecordClr` | Clears the energy counters and the running time. Write 1 to run it. It is a command, not a stored bit. | HR 11 b0 | HR 11 b0 | HR 11 b0 | HR 11 b0 | HR 11 b0 |
| `ResetSetting_AlltoDefault` | Puts all settings back to their defaults. Write 1 to run it. It is a command, not a stored bit. | **HR 11 b1** | **HR 11 b1** | **HR 11 b1** | HR 11 b1 | HR 11 b1 |
| `ResetSetting_AdjRatioClr` | Puts the measurement corrections back to 1.0. Write 1 to run it. It is a command, not a stored bit. | HR 11 b2 | HR 11 b2 | HR 11 b2 | HR 11 b2 | HR 11 b2 |
| `ResetSetting_FaultRecordClr` | Clears the fault record. Write 1 to run it. It is a command, not a stored bit. | HR 11 b3 | HR 11 b3 | HR 11 b3 | HR 11 b3 | HR 11 b3 |
| `ResetSetting_MonitorData` | Clears the offline monitoring records, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit. | HR 11 b4 | HR 11 b4 | HR 11 b4 | HR 11 b4 | HR 11 b4 |
| `ResetSetting_BMSChgSWOn` | Asks the BMS to turn on its charge switch, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit. | HR 11 b5 | HR 11 b5 | HR 11 b5 | HR 11 b5 | HR 11 b5 |
| `ResetSetting_BMSDischgSWOn` | Asks the BMS to turn on its discharge switch, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit. | HR 11 b6 | HR 11 b6 | HR 11 b6 | HR 11 b6 | HR 11 b6 |
| `ResetSetting_InvReboot` | Restarts the unit. Write 1 to run it. It is a command, not a stored bit. | **HR 11 b7** | **HR 11 b7** | **HR 11 b7** | HR 11 b7 | HR 11 b7 |
| `ResetSetting_rsvd` | Reserved. | HR 11 b8-15 | HR 11 b8-15 | HR 11 b8-15 | HR 11 b8-15 | HR 11 b8-15 |
| `Time_Year` | Year minus 2000. Set the six clock bytes together, with one 0x10 write. | **HR 12 b0-7** | **HR 12 b0-7** | **HR 12 b0-7** | HR 12 b0-7 | **HR 12 b0-7** |
| `Time_Month` | Month. Set the six clock bytes together, with one 0x10 write. | **HR 12 b8-15** | **HR 12 b8-15** | **HR 12 b8-15** | HR 12 b8-15 | **HR 12 b8-15** |
| `Time_Date` | Day of the month. Set the six clock bytes together, with one 0x10 write. | **HR 13 b0-7** | **HR 13 b0-7** | **HR 13 b0-7** | HR 13 b0-7 | **HR 13 b0-7** |
| `Time_Hour` | Hour. Set the six clock bytes together, with one 0x10 write. | **HR 13 b8-15** | **HR 13 b8-15** | **HR 13 b8-15** | HR 13 b8-15 | **HR 13 b8-15** |
| `Time_Minute` | Minute. Set the six clock bytes together, with one 0x10 write. | **HR 14 b0-7** | **HR 14 b0-7** | **HR 14 b0-7** | HR 14 b0-7 | **HR 14 b0-7** |
| `Time_Second` | Second. Set the six clock bytes together, with one 0x10 write. | **HR 14 b8-15** | **HR 14 b8-15** | **HR 14 b8-15** | HR 14 b8-15 | **HR 14 b8-15** |
| `ComAddr` | The unit's own Modbus address. After a write it answers at the new one. | HR 15 | **HR 15** | HR 15 | HR 15 | HR 15 |
| `Language` | Language of the display, by the Modbus PDF. Nothing that was traced reads it, and the names of the codes are unproven. | HR 16 | HR 16 | HR 16 | HR 16 | HR 16 |
| `PVInputModel` | How the PV inputs are wired. | **HR 20** | HR 20 | **HR 20** | HR 20 | — |
| `FuncEn_EPSEn` | Enables the backup output. | HR 21 b0 | **HR 21 b0** | HR 21 b0 | HR 21 b0 | HR 21 b0 |
| `FuncEn_OVFLoadDerateEn` | Lowers the power at high grid frequency, by the Modbus PDF. | HR 21 b1 | HR 21 b1 | HR 21 b1 | HR 21 b1 | HR 21 b1 |
| `FuncEn_DRMSEn` | Enables demand response, by the Modbus PDF. | HR 21 b2 | HR 21 b2 | HR 21 b2 | HR 21 b2 | HR 21 b2 |
| `FuncEn_LVRTEn` | Enables low-voltage ride-through, by the Modbus PDF. | HR 21 b3 | HR 21 b3 | HR 21 b3 | HR 21 b3 | HR 21 b3 |
| `FuncEn_AntiIslandEn` | Enables anti-islanding protection, by the Modbus PDF. | HR 21 b4 | HR 21 b4 | HR 21 b4 | HR 21 b4 | HR 21 b4 |
| `FuncEn_NeutralDetectEn` | Enables the check of the neutral or ground connection, by the Modbus PDF. | HR 21 b5 | HR 21 b5 | HR 21 b5 | HR 21 b5 | HR 21 b5 |
| `FuncEn_GridOnPowerSSEn` | Raises the power slowly after connecting to the grid, by the Modbus PDF. | HR 21 b6 | HR 21 b6 | HR 21 b6 | HR 21 b6 | HR 21 b6 |
| `FuncEn_ACChargeEn` | Lets the grid charge the battery. | HR 21 b7 | **HR 21 b7** | HR 21 b7 | HR 21 b7 | HR 21 b7 |
| `FuncEn_SWSeamlesslyEn` | Switches to backup output without a gap when the grid fails. | HR 21 b8 | **HR 21 b8** | HR 21 b8 | HR 21 b8 | HR 21 b8 |
| `FuncEn_SetToStandby` | The run state. | **HR 21 b9** | **HR 21 b9** | **HR 21 b9** | HR 21 b9 | HR 21 b9 |
| `FuncEn_ForcedDischgEn` | Enables forced discharge in its time windows (HR 82-89). | HR 21 b10 | **HR 21 b10** | HR 21 b10 | HR 21 b10 | HR 21 b10 |
| `FuncEn_ForcedChgEn` | Charges the battery from PV first. The Modbus PDF calls it forced charging. | HR 21 b11 | **HR 21 b11** | HR 21 b11 | HR 21 b11 | HR 21 b11 |
| `FuncEn_ISOEn` | Checks the insulation resistance of the PV strings. | **HR 21 b12** | HR 21 b12 | **HR 21 b12** | HR 21 b12 | HR 21 b12 |
| `FuncEn_GFCIEn` | Enables ground-fault (GFCI) detection, by the Modbus PDF. | HR 21 b13 | HR 21 b13 | HR 21 b13 | HR 21 b13 | HR 21 b13 |
| `FuncEn_DCIEn` | Enables the DC-injection check, by the Modbus PDF. | HR 21 b14 | HR 21 b14 | HR 21 b14 | HR 21 b14 | HR 21 b14 |
| `FuncEn_FeedInGridEn` | Allows export to the grid. | HR 21 b15 | **HR 21 b15** | HR 21 b15 | HR 21 b15 | HR 21 b15 |
| `StartPVVolt` | The PV voltage at which the unit starts to use PV. | — | **HR 22** | — | HR 22 | HR 22 |
| `ConnectTime` | How long the grid must stay within its limits (HR 25-28) before the unit first connects. | HR 23 | **HR 23** | HR 23 | HR 23 | HR 23 |
| `ReconnectTime` | How long the unit waits after a grid trip before it connects again. | HR 24 | **HR 24** | HR 24 | HR 24 | **HR 24** |
| `GridVoltConnLow` | The grid voltage must be above this for the unit to connect. | HR 25 | **HR 25** | HR 25 | HR 25 | HR 25 |
| `GridVoltConnHigh` | The grid voltage must be below this for the unit to connect. | HR 26 | **HR 26** | HR 26 | HR 26 | HR 26 |
| `GridFreqConnLow` | The grid frequency must be above this for the unit to connect. | HR 27 | **HR 27** | HR 27 | HR 27 | HR 27 |
| `GridFreqConnHigh` | The grid frequency must be below this for the unit to connect. | HR 28 | **HR 28** | HR 28 | HR 28 | HR 28 |
| `GridVoltLimit1Low` | The unit trips when the voltage stays below this for the level 1 trip time (HR 31). | HR 29 | **HR 29** | HR 29 | HR 29 | HR 29 |
| `GridVoltLimit1High` | The unit trips when the voltage stays above this for the level 1 trip time (HR 32). | HR 30 | **HR 30** | HR 30 | HR 30 | HR 30 |
| `GridVoltLimit1LowTime` | How long the voltage must stay past the level 1 trip point (HR 29) before the unit trips. | HR 31 | **HR 31** | HR 31 | HR 31 | HR 31 |
| `GridVoltLimit1HighTime` | How long the voltage must stay past the level 1 trip point (HR 30) before the unit trips. | HR 32 | **HR 32** | HR 32 | HR 32 | HR 32 |
| `GridVoltLimit2Low` | The unit trips when the voltage stays below this for the level 2 trip time (HR 35). | HR 33 | **HR 33** | HR 33 | HR 33 | HR 33 |
| `GridVoltLimit2High` | The unit trips when the voltage stays above this for the level 2 trip time (HR 36). | HR 34 | **HR 34** | HR 34 | HR 34 | HR 34 |
| `GridVoltLimit2LowTime` | How long the voltage must stay past the level 2 trip point (HR 33) before the unit trips. | HR 35 | **HR 35** | HR 35 | HR 35 | HR 35 |
| `GridVoltLimit2HighTime` | How long the voltage must stay past the level 2 trip point (HR 34) before the unit trips. | HR 36 | **HR 36** | HR 36 | HR 36 | HR 36 |
| `GridVoltLimit3Low` | The unit trips when the voltage stays below this for the level 3 trip time (HR 39). | HR 37 | **HR 37** | HR 37 | HR 37 | HR 37 |
| `GridVoltLimit3High` | The unit trips when the voltage stays above this for the level 3 trip time (HR 40). | HR 38 | **HR 38** | HR 38 | HR 38 | HR 38 |
| `GridVoltLimit3LowTime` | How long the voltage must stay past the level 3 trip point (HR 37) before the unit trips. | HR 39 | **HR 39** | HR 39 | HR 39 | HR 39 |
| `GridVoltLimit3HighTime` | How long the voltage must stay past the level 3 trip point (HR 38) before the unit trips. | HR 40 | **HR 40** | HR 40 | HR 40 | HR 40 |
| `GridVoltMovAvgHigh` | Over-voltage trip point for a moving average of the grid voltage. | — | **HR 41** | — | HR 41 | HR 41 |
| `GridFreqLimit1Low` | The unit trips when the frequency stays below this for the level 1 trip time (HR 44). | HR 42 | **HR 42** | HR 42 | HR 42 | HR 42 |
| `GridFreqLimit1High` | The unit trips when the frequency stays above this for the level 1 trip time (HR 45). | HR 43 | **HR 43** | HR 43 | HR 43 | HR 43 |
| `GridFreqLimit1LowTime` | How long the frequency must stay past the level 1 trip point (HR 42) before the unit trips. | HR 44 | **HR 44** | HR 44 | HR 44 | HR 44 |
| `GridFreqLimit1HighTime` | How long the frequency must stay past the level 1 trip point (HR 43) before the unit trips. | HR 45 | **HR 45** | HR 45 | HR 45 | HR 45 |
| `GridFreqLimit2Low` | The unit trips when the frequency stays below this for the level 2 trip time (HR 48). | HR 46 | **HR 46** | HR 46 | HR 46 | HR 46 |
| `GridFreqLimit2High` | The unit trips when the frequency stays above this for the level 2 trip time (HR 49). | HR 47 | **HR 47** | HR 47 | HR 47 | HR 47 |
| `GridFreqLimit2LowTime` | How long the frequency must stay past the level 2 trip point (HR 46) before the unit trips. | HR 48 | **HR 48** | HR 48 | HR 48 | HR 48 |
| `GridFreqLimit2HighTime` | How long the frequency must stay past the level 2 trip point (HR 47) before the unit trips. | HR 49 | **HR 49** | HR 49 | HR 49 | HR 49 |
| `GridFreqLimit3Low` | The unit trips when the frequency stays below this for the level 3 trip time (HR 52). | HR 50 | **HR 50** | HR 50 | HR 50 | HR 50 |
| `GridFreqLimit3High` | The unit trips when the frequency stays above this for the level 3 trip time (HR 53). | HR 51 | **HR 51** | HR 51 | HR 51 | HR 51 |
| `GridFreqLimit3LowTime` | How long the frequency must stay past the level 3 trip point (HR 50) before the unit trips. | HR 52 | **HR 52** | HR 52 | HR 52 | HR 52 |
| `GridFreqLimit3HighTime` | How long the frequency must stay past the level 3 trip point (HR 51) before the unit trips. | HR 53 | **HR 53** | HR 53 | HR 53 | HR 53 |
| `MaxQPercentForQV` | The largest reactive power of the Q(V) curve, in % of rated power. | — | HR 54 | — | HR 54 | HR 54 |
| `V1L` | The first under-voltage point of the Q(V) curve. | — | HR 55 | — | HR 55 | HR 55 |
| `V2L` | The second under-voltage point of the Q(V) curve. | — | HR 56 | — | HR 56 | HR 56 |
| `V1H` | The first over-voltage point of the Q(V) curve. | — | HR 57 | — | HR 57 | HR 57 |
| `V2H` | The second over-voltage point of the Q(V) curve. | — | HR 58 | — | HR 58 | HR 58 |
| `ReactivePowerCMDType` | How the unit chooses its reactive power. | HR 59 | **HR 59** | HR 59 | HR 59 | HR 59 |
| `ActivePowerPercentCMD` | The most active power the unit puts out, in % of rated power. | HR 60 | **HR 60** | HR 60 | HR 60 | HR 60 |
| `ReactivePowerPercentCMD` | The reactive power for modes 4 and 5 of HR 59, in % of rated power. | HR 61 | **HR 61** | HR 61 | HR 61 | HR 61 |
| `PFCMD` | The power factor for mode 1 of HR 59. 750-1000 is one direction and 1750-2000 the other, where 1000 and 2000 are a power factor of 1. | HR 62 | **HR 62** | HR 62 | HR 62 | HR 62 |
| `PowerSoftStartSlope` | How fast the output power rises after the unit connects. | HR 63 | HR 63 | HR 63 | HR 63 | HR 63 |
| `ChargePowerPercentCMD` | The most charging power, in % of rated power. | HR 64 | HR 64 | HR 64 | HR 64 | HR 64 |
| `DischgPowerPercentCMD` | The most discharging power, in % of rated power. | HR 65 | HR 65 | HR 65 | HR 65 | HR 65 |
| `ACChgPowerCMD` | The most power taken from the grid to charge the battery. | HR 66 | **HR 66** | HR 66 | HR 66 | HR 66 |
| `ACChgSOCLimit` | The SOC at which charging from the grid stops. | — | **HR 67** | — | HR 67 | HR 67 |
| `ACChgStartHour` | The hour at which AC charge window 1 starts. | **HR 68 b0-7** | **HR 68 b0-7** | **HR 68 b0-7** | HR 68 b0-7 | HR 68 b0-7 |
| `ACChgStartMinute` | The minute at which AC charge window 1 starts. | **HR 68 b8-15** | **HR 68 b8-15** | **HR 68 b8-15** | HR 68 b8-15 | HR 68 b8-15 |
| `ACChgEndHour` | The hour at which AC charge window 1 ends. | **HR 69 b0-7** | **HR 69 b0-7** | **HR 69 b0-7** | HR 69 b0-7 | HR 69 b0-7 |
| `ACChgEndMinute` | The minute at which AC charge window 1 ends. | **HR 69 b8-15** | **HR 69 b8-15** | **HR 69 b8-15** | HR 69 b8-15 | HR 69 b8-15 |
| `ACChgStartHour1` | The hour at which AC charge window 2 starts. | **HR 70 b0-7** | **HR 70 b0-7** | **HR 70 b0-7** | HR 70 b0-7 | HR 70 b0-7 |
| `ACChgStartMinute1` | The minute at which AC charge window 2 starts. | **HR 70 b8-15** | **HR 70 b8-15** | **HR 70 b8-15** | HR 70 b8-15 | HR 70 b8-15 |
| `ACChgEndHour1` | The hour at which AC charge window 2 ends. | **HR 71 b0-7** | **HR 71 b0-7** | **HR 71 b0-7** | HR 71 b0-7 | HR 71 b0-7 |
| `ACChgEndMinute1` | The minute at which AC charge window 2 ends. | **HR 71 b8-15** | **HR 71 b8-15** | **HR 71 b8-15** | HR 71 b8-15 | HR 71 b8-15 |
| `ACChgStartHour2` | The hour at which AC charge window 3 starts. | **HR 72 b0-7** | **HR 72 b0-7** | **HR 72 b0-7** | HR 72 b0-7 | HR 72 b0-7 |
| `ACChgStartMinute2` | The minute at which AC charge window 3 starts. | **HR 72 b8-15** | **HR 72 b8-15** | **HR 72 b8-15** | HR 72 b8-15 | HR 72 b8-15 |
| `ACChgEndHour2` | The hour at which AC charge window 3 ends. | **HR 73 b0-7** | **HR 73 b0-7** | **HR 73 b0-7** | HR 73 b0-7 | HR 73 b0-7 |
| `ACChgEndMinute2` | The minute at which AC charge window 3 ends. | **HR 73 b8-15** | **HR 73 b8-15** | **HR 73 b8-15** | HR 73 b8-15 | HR 73 b8-15 |
| `ChgFirstPowerCMD` | The most PV power that charges the battery ahead of the loads. | — | **HR 74** | — | HR 74 | HR 74 |
| `ChgFirstSOCLimit` | The SOC at which PV stops charging the battery ahead of the loads. | HR 75 | **HR 75** | HR 75 | HR 75 | HR 75 |
| `ChgFirstStartHour` | The hour at which PV charge priority window 1 starts. | — | **HR 76 b0-7** | — | HR 76 b0-7 | HR 76 b0-7 |
| `ChgFirstStartMinute` | The minute at which PV charge priority window 1 starts. | — | **HR 76 b8-15** | — | HR 76 b8-15 | HR 76 b8-15 |
| `ChgFirstEndHour` | The hour at which PV charge priority window 1 ends. | — | **HR 77 b0-7** | — | HR 77 b0-7 | HR 77 b0-7 |
| `ChgFirstEndMinute` | The minute at which PV charge priority window 1 ends. | — | **HR 77 b8-15** | — | HR 77 b8-15 | HR 77 b8-15 |
| `ChgFirstStartHour1` | The hour at which PV charge priority window 2 starts. | — | **HR 78 b0-7** | — | HR 78 b0-7 | HR 78 b0-7 |
| `ChgFirstStartMinute1` | The minute at which PV charge priority window 2 starts. | — | **HR 78 b8-15** | — | HR 78 b8-15 | HR 78 b8-15 |
| `ChgFirstEndHour1` | The hour at which PV charge priority window 2 ends. | — | **HR 79 b0-7** | — | HR 79 b0-7 | HR 79 b0-7 |
| `ChgFirstEndMinute1` | The minute at which PV charge priority window 2 ends. | — | **HR 79 b8-15** | — | HR 79 b8-15 | HR 79 b8-15 |
| `ChgFirstStartHour2` | The hour at which PV charge priority window 3 starts. | — | **HR 80 b0-7** | — | HR 80 b0-7 | HR 80 b0-7 |
| `ChgFirstStartMinute2` | The minute at which PV charge priority window 3 starts. | — | **HR 80 b8-15** | — | HR 80 b8-15 | HR 80 b8-15 |
| `ChgFirstEndHour2` | The hour at which PV charge priority window 3 ends. | — | **HR 81 b0-7** | — | HR 81 b0-7 | HR 81 b0-7 |
| `ChgFirstEndMinute2` | The minute at which PV charge priority window 3 ends. | — | **HR 81 b8-15** | — | HR 81 b8-15 | HR 81 b8-15 |
| `ForcedDischgPowerCMD` | The most power of a forced discharge. | — | **HR 82** | — | HR 82 | HR 82 |
| `ForcedDischgSOCLimit` | The SOC at which a forced discharge stops. | — | **HR 83** | — | HR 83 | HR 83 |
| `ForcedDischgStartHour` | The hour at which forced discharge window 1 starts. | — | **HR 84 b0-7** | — | HR 84 b0-7 | HR 84 b0-7 |
| `ForcedDischgStartMinute` | The minute at which forced discharge window 1 starts. | — | **HR 84 b8-15** | — | HR 84 b8-15 | HR 84 b8-15 |
| `ForcedDischgEndHour` | The hour at which forced discharge window 1 ends. | — | **HR 85 b0-7** | — | HR 85 b0-7 | HR 85 b0-7 |
| `ForcedDischgEndMinute` | The minute at which forced discharge window 1 ends. | — | **HR 85 b8-15** | — | HR 85 b8-15 | HR 85 b8-15 |
| `ForcedDischgStartHour1` | The hour at which forced discharge window 2 starts. | — | **HR 86 b0-7** | — | HR 86 b0-7 | HR 86 b0-7 |
| `ForcedDischgStartMinute1` | The minute at which forced discharge window 2 starts. | — | **HR 86 b8-15** | — | HR 86 b8-15 | HR 86 b8-15 |
| `ForcedDischgEndHour1` | The hour at which forced discharge window 2 ends. | — | **HR 87 b0-7** | — | HR 87 b0-7 | HR 87 b0-7 |
| `ForcedDischgEndMinute1` | The minute at which forced discharge window 2 ends. | — | **HR 87 b8-15** | — | HR 87 b8-15 | HR 87 b8-15 |
| `ForcedDischgStartHour2` | The hour at which forced discharge window 3 starts. | — | **HR 88 b0-7** | — | HR 88 b0-7 | HR 88 b0-7 |
| `ForcedDischgStartMinute2` | The minute at which forced discharge window 3 starts. | — | **HR 88 b8-15** | — | HR 88 b8-15 | HR 88 b8-15 |
| `ForcedDischgEndHour2` | The hour at which forced discharge window 3 ends. | — | **HR 89 b0-7** | — | HR 89 b0-7 | HR 89 b0-7 |
| `ForcedDischgEndMinute2` | The minute at which forced discharge window 3 ends. | — | **HR 89 b8-15** | — | HR 89 b8-15 | HR 89 b8-15 |
| `EPSVoltageSet` | The voltage of the off-grid (EPS) output. Only the listed values are accepted. | **HR 90** | **HR 90** | **HR 90** | HR 90 | HR 90 |
| `EPSFreqSet` | The frequency of the off-grid (EPS) output. | **HR 91** | **HR 91** | **HR 91** | HR 91 | HR 91 |
| `LockInGridVForPFCurve` | The power factor curve starts above this grid voltage. | — | HR 92 | — | HR 92 | HR 92 |
| `LockOutGridVForPFCurve` | The power factor curve stops below this grid voltage. | — | HR 93 | — | HR 93 | HR 93 |
| `LockInPowerForQVCurve` | The Q(V) curve starts above this output power. | — | HR 94 | — | HR 94 | HR 94 |
| `LockOutPowerForQVCurve` | The Q(V) curve stops below this output power. | — | HR 95 | — | HR 95 | HR 95 |
| `DelayTimeForQVCurve` | How long the Q(V) curve waits before it responds. | — | HR 96 | — | HR 96 | HR 96 |
| `DelayTimeForOverFDerate` | How slowly the active power follows a high grid frequency. | — | HR 97 | — | HR 97 | HR 97 |
| `ChargeVoltRef_holding` | The lead-acid charge (absorb) voltage. | **HR 99** | **HR 99** | **HR 99** | HR 99 | HR 99 |
| `CutVoltForDischg` | Off grid, the battery stops discharging at this voltage. It counts only when discharge is controlled by voltage. | **HR 100** | **HR 100** | **HR 100** | HR 100 | HR 100 |
| `ChargeCurr` | The most battery charging current, for lithium and lead-acid. | **HR 101** | **HR 101** | **HR 101** | HR 101 | HR 101 |
| `DischgCurr` | The most battery discharging current. | **HR 102** | **HR 102** | **HR 102** | HR 102 | HR 102 |
| `FloatChargeVolt` | The lead-acid float voltage. | **HR 144** | **HR 144** | **HR 144** | HR 144 | HR 144 |
| `DischgChgSWCMD` | Flips the direction of the battery power, by the Modbus PDF. No model takes a write or shows an effect. | — | HR 104 | — | HR 104 | HR 104 |
| `EOD` | With the grid present, the battery stops discharging at this SOC. The voltage form is HR 169. | **HR 105** | **HR 105** | **HR 105** | HR 105 | HR 105 |
| `TemprLowerLimitDischg` | The lowest battery temperature for discharging. It is for lead-acid batteries, by the Modbus PDF. | HR 106 | HR 106 | HR 106 | HR 106 | HR 106 |
| `TemprUpperLimitDischg` | The highest battery temperature for discharging. It is for lead-acid batteries, by the Modbus PDF. | HR 107 | HR 107 | HR 107 | HR 107 | HR 107 |
| `TemprLowerLimitChg` | The lowest battery temperature for charging. It is for lead-acid batteries, by the Modbus PDF. | HR 108 | HR 108 | HR 108 | HR 108 | HR 108 |
| `TemprUpperLimitChg` | The highest battery temperature for charging. It is for lead-acid batteries, by the Modbus PDF. | HR 109 | HR 109 | HR 109 | HR 109 | HR 109 |
| `FunctionEn1_ubPVGridOffEn` | Lets the inverter supply its off-grid output from PV alone, with no battery. | **HR 110 b0** | **HR 110 b0** | **HR 110 b0** | HR 110 b0 | HR 110 b0 |
| `FunctionEn1_ubFastZeroExport` | Tightens the control that keeps power from being exported. | HR 110 b1 | **HR 110 b1** | HR 110 b1 | HR 110 b1 | HR 110 b1 |
| `FunctionEn1_ubMicroGridEn` | For a generator wired to the grid terminal. | HR 110 b2 | **HR 110 b2** | HR 110 b2 | HR 110 b2 | **HR 110 b2** |
| `FunctionEn1_ubBatShared` | The units of a parallel system share one battery bank. | **HR 110 b3** | **HR 110 b3** | **HR 110 b3** | HR 110 b3 | HR 110 b3 |
| `FunctionEn1_ubChgLastEn` | Battery charging gets PV power last. | HR 110 b4 | **HR 110 b4** | HR 110 b4 | HR 110 b4 | HR 110 b4 |
| `FunctionEn1_CTSampleRatio` | The winding ratio of the grid CT. | **HR 110 b5-6** | **HR 110 b5-6** | **HR 110 b5-6** | HR 110 b5-6 | HR 110 b5-6 |
| `FunctionEn1_b7` | Enables the buzzer. The Modbus PDF doesn't name this bit. | **HR 110 b7** | HR 110 b7 | **HR 110 b7** | HR 110 b7 | HR 110 b7 |
| `FunctionEn1_b10` | Enables hybrid mode. The Modbus PDF doesn't name this bit. | HR 110 b10 | HR 110 b10 | HR 110 b10 | HR 110 b10 | HR 110 b10 |
| `FunctionEn1_PVCTSampleRatio` | The winding ratio of a CT on the PV side, by the Modbus PDF. | HR 110 b12-13 | HR 110 b12-13 | HR 110 b12-13 | HR 110 b12-13 | HR 110 b12-13 |
| `FunctionEn1_b14` | Saves power by switching off an idle off-grid output. The Modbus PDF doesn't name this bit. | **HR 110 b14** | HR 110 b14 | **HR 110 b14** | HR 110 b14 | HR 110 b14 |
| `FunctionEn1_b15` | Switches to bypass once the battery is down to the on-grid cut-off while AC charging is off. The Modbus PDF doesn't name this bit. | **HR 110 b15** | HR 110 b15 | **HR 110 b15** | HR 110 b15 | HR 110 b15 |
| `SetSystemType` | This unit's role in a parallel system. The codes depend on the model. | **HR 112** | **HR 112** | **HR 112** | HR 112 | HR 112 |
| `SetComposedPhase` | This unit's output phase in a three-phase parallel system. 0 is unset. | **HR 113** | **HR 113** | **HR 113** | HR 113 | HR 113 |
| `ClearFunction` | Writing 1 clears the fault code of the parallel system, by the Modbus PDF. | — | HR 114 | — | HR 114 | HR 114 |
| `OVFDerateStartPoint` | Power falls above this grid frequency. | — | HR 115 | — | HR 115 | HR 115 |
| `PtoUserStartdischg` | The battery starts discharging for the loads once the grid import is above this. | — | **HR 116** | — | HR 116 | HR 116 |
| `VbatStartDerating` | Below this voltage the discharge power of a lead-acid battery is reduced. | — | **HR 118** | — | HR 118 | HR 118 |
| `wCT_PowerOffset` | Added to the power that the grid CT measures. Import is positive. | **HR 119** | HR 119 | **HR 119** | HR 119 | HR 119 |
| `Q2_QV` | The reactive power at an inner point of the Q(V) curve. The Modbus PDF gives 0.1 V, which doesn't fit what a write accepts. | — | HR 121 | — | HR 121 | HR 121 |
| `OVFDerateEndPoint` | The grid frequency at which the derating ends. | — | HR 124 | — | HR 124 | HR 124 |
| `SOCLowLimitForEPSDischg` | Off grid, the battery stops discharging at this SOC. The voltage form is HR 100. | **HR 125** | **HR 125** | **HR 125** | HR 125 | HR 125 |
| `OptimalChg_DisChg_Time0_7` | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. | HR 126 | HR 126 | HR 126 | HR 126 | HR 126 |
| `OptimalChg_DisChg_Time8_15` | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. | HR 127 | HR 127 | HR 127 | HR 127 | HR 127 |
| `OptimalChg_DisChg_Time16_23` | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. | HR 128 | HR 128 | HR 128 | HR 128 | HR 128 |
| `OptimalChg_DisChg_Time24_31` | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. | HR 129 | HR 129 | HR 129 | HR 129 | HR 129 |
| `OptimalChg_DisChg_Time32_39` | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. | HR 130 | HR 130 | HR 130 | HR 130 | HR 130 |
| `OptimalChg_DisChg_Time40_47` | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. | HR 131 | HR 131 | HR 131 | HR 131 | HR 131 |
| `BatCellVoltLow` | The lowest cell voltage, by the Modbus PDF. Which byte it is isn't stated. | — | HR 132 b0-7 | — | HR 132 b0-7 | HR 132 b0-7 |
| `BatCellVoltHigh` | The highest cell voltage, by the Modbus PDF. Which byte it is isn't stated. | — | HR 132 b8-15 | — | HR 132 b8-15 | HR 132 b8-15 |
| `BatCellSerialNum` | The number of battery cells in series. | HR 133 b0-7 | HR 133 b0-7 | HR 133 b0-7 | HR 133 b0-7 | HR 133 b0-7 |
| `BatCellParaNum` | The number of battery cells in parallel. | HR 133 b8-15 | HR 133 b8-15 | HR 133 b8-15 | HR 133 b8-15 | HR 133 b8-15 |
| `UVFDerateStartPoint` | Below this grid frequency the inverter changes its power. | — | HR 134 | — | HR 134 | HR 134 |
| `UVFDerateEndPoint` | The grid frequency at which that change is complete. | — | HR 135 | — | HR 135 | HR 135 |
| `OVFDerateRatio` | How steeply the power follows the frequency. The Modbus PDF names it over-frequency but describes under-frequency. | — | HR 136 | — | HR 136 | HR 136 |
| `SpecLoadCompensate` | The most power of the special-load compensation, by the Modbus PDF. | — | HR 137 | — | HR 137 | — |
| `LineMode` | The AC input voltages that the inverter accepts: wide (90-280 V) for appliances, or narrow (170-280 V) with a faster transfer. | **HR 146** | — | **HR 146** | — | — |
| `BatteryCapacity` | The capacity of a battery without BMS communication, such as lead-acid. | **HR 147** | — | **HR 147** | — | — |
| `BatteryNominalVoltage` | The nominal voltage of a battery without BMS communication, by the Modbus PDF. | HR 148 | — | HR 148 | — | — |
| `EqualizationVolt` | The charge voltage while a lead-acid battery equalizes. | **HR 149** | — | **HR 149** | — | — |
| `EqualizationInterval` | The days between two equalizations. | **HR 150** | — | **HR 150** | — | — |
| `EqualizationTime` | How long an equalization lasts. 0 turns equalization off. | **HR 151** | — | **HR 151** | — | — |
| `ACFirstStartHour` | The hour that AC First window P1 starts. The grid supplies the loads inside the window. The start is included and the end isn't; equal times mean no window. | **HR 152 b0-7** | — | **HR 152 b0-7** | — | — |
| `ACFirstStartMinute` | The minute that AC First window P1 starts. | **HR 152 b8-15** | — | **HR 152 b8-15** | — | — |
| `ACFirstEndHour` | The hour that AC First window P1 ends. | **HR 153 b0-7** | — | **HR 153 b0-7** | — | — |
| `ACFirstEndMinute` | The minute that AC First window P1 ends. | **HR 153 b8-15** | — | **HR 153 b8-15** | — | — |
| `ACFirstStartHour1` | The hour that AC First window P2 starts. It works as window P1 does. | **HR 154 b0-7** | — | **HR 154 b0-7** | — | — |
| `ACFirstStartMinute1` | The minute that AC First window P2 starts. | **HR 154 b8-15** | — | **HR 154 b8-15** | — | — |
| `ACFirstEndHour1` | The hour that AC First window P2 ends. It works as window P1 does. | **HR 155 b0-7** | — | **HR 155 b0-7** | — | — |
| `ACFirstEndMinute1` | The minute that AC First window P2 ends. | **HR 155 b8-15** | — | **HR 155 b8-15** | — | — |
| `ACFirstStartHour2` | The hour that AC First window P3 starts. It works as window P1 does. | **HR 156 b0-7** | — | **HR 156 b0-7** | — | — |
| `ACFirstStartMinute2` | The minute that AC First window P3 starts. | **HR 156 b8-15** | — | **HR 156 b8-15** | — | — |
| `ACFirstEndHour2` | The hour that AC First window P3 ends. It works as window P1 does. | **HR 157 b0-7** | — | **HR 157 b0-7** | — | — |
| `ACFirstEndMinute2` | The minute that AC First window P3 ends. | **HR 157 b8-15** | — | **HR 157 b8-15** | — | — |
| `ACChgStartVolt` | Charging from the grid starts at or below this battery voltage, when it goes by voltage. | **HR 158** | **HR 158** | **HR 158** | HR 158 | HR 158 |
| `ACChgEndVolt` | Charging from the grid stops at this battery voltage, when it goes by voltage. | **HR 159** | **HR 159** | **HR 159** | HR 159 | HR 159 |
| `ACChgStartSOC` | Charging from the grid starts at or below this SOC, when it goes by SOC. | **HR 160** | **HR 160** | **HR 160** | HR 160 | HR 160 |
| `ACChgEndSOC` | Charging from the grid stops at this SOC, when it goes by SOC. | **HR 161** | — | **HR 161** | — | — |
| `BatLowVoltage` | The inverter warns at this battery voltage, when discharge control goes by voltage. It isn't the cut-off, which is HR 100. | **HR 162** | — | **HR 162** | — | — |
| `BatLowSOC` | The inverter warns at this SOC, when discharge control goes by SOC. It isn't the cut-off, which is HR 125. | **HR 164** | — | **HR 164** | — | — |
| `ACChgBatCurrent` | The most battery current while charging from the grid. | **HR 168** | — | **HR 168** | — | — |
| `OngridEOD_Voltage` | With the grid present, the battery stops discharging at this voltage, when discharge control goes by voltage. The SOC form is HR 105. | **HR 169** | **HR 169** | **HR 169** | HR 169 | HR 169 |
| `RelayOverrideCmd` | A service word whose bits drive relays directly. It isn't a user setting. The name is ours. | HR 170 | HR 170 | HR 170 | HR 170 | HR 170 |
| `GenRatePower` | The most power to take from the generator. The unit depends on the model. | **HR 177** | **HR 177** | **HR 177** | HR 177 | **HR 177** |
| `Fan1Slope` | Holds fan 1 to its speed limit. While it is off, the limit is 100 %. | **HR 178 b0** | — | HR 178 b0 | — | — |
| `Fan1MaxSpeed` | The highest speed of fan 1, while its custom limit is on. | **HR 178 b1-7** | — | **HR 178 b1-7** | — | — |
| `Fan2Slope` | Holds fan 2 to its speed limit. While it is off, the limit is 100 %. | **HR 178 b8** | — | HR 178 b8 | — | — |
| `Fan2MaxSpeed` | The highest speed of fan 2, while its custom limit is on. | **HR 178 b9-15** | — | **HR 178 b9-15** | — | — |
| `ACCTDirection` | For a grid CT that is fitted backwards. | HR 179 b0 | **HR 179 b0** | HR 179 b0 | HR 179 b0 | HR 179 b0 |
| `PVCTDirection` | For a PV CT that is fitted backwards, by the Modbus PDF. | HR 179 b1 | HR 179 b1 | HR 179 b1 | HR 179 b1 | HR 179 b1 |
| `AFCIAlarmClr` | Writing 1 clears a latched arc fault. | **HR 179 b2** | **HR 179 b2** | **HR 179 b2** | HR 179 b2 | HR 179 b2 |
| `BatWakeupEn` | Enables waking the battery, by the Modbus PDF. | HR 179 b3 | HR 179 b3 | HR 179 b3 | HR 179 b3 | HR 179 b3 |
| `VoltWattEn` | Cuts the output power as the grid voltage rises (HR 181-184). | HR 179 b4 | HR 179 b4 | HR 179 b4 | HR 179 b4 | HR 179 b4 |
| `TriptimeUnit` | Changes the unit of the grid trip times. | HR 179 b5 | HR 179 b5 | HR 179 b5 | HR 179 b5 | HR 179 b5 |
| `ActPowerCMDEn` | Enables the active-power command, by the Modbus PDF. | HR 179 b6 | HR 179 b6 | HR 179 b6 | HR 179 b6 | HR 179 b6 |
| `GridPeakShavingEn` | The battery helps to keep the grid import under a set power. The Modbus PDF doesn't name this bit. | HR 179 b7 | **HR 179 b7** | HR 179 b7 | HR 179 b7 | HR 179 b7 |
| `GenBoostEn` | PV and the battery help the generator, so that it stays within HR 177. The Modbus PDF doesn't name this bit. | **HR 179 b8** | **HR 179 b8** | **HR 179 b8** | HR 179 b8 | HR 179 b8 |
| `ACChgOperatingMode` | What starts and stops charging from the grid and from the generator. The Modbus PDF doesn't name this bit. | HR 179 b9 | **HR 179 b9** | HR 179 b9 | HR 179 b9 | **HR 179 b9** |
| `DischgOperatingMode` | What stops the battery's discharge. The Modbus PDF doesn't name this bit. | HR 179 b10 | **HR 179 b10** | HR 179 b10 | HR 179 b10 | **HR 179 b10** |
| `ACCoupleEn` | For a grid-tie inverter on the generator or smart-load port. It can't be on together with bit 13. The Modbus PDF doesn't name this bit. | **HR 179 b11** | **HR 179 b11** | **HR 179 b11** | HR 179 b11 | HR 179 b11 |
| `PVArcEn` | Enables the detection of arcs in the PV wiring (AFCI). The Modbus PDF doesn't name this bit. | **HR 179 b12** | **HR 179 b12** | **HR 179 b12** | HR 179 b12 | HR 179 b12 |
| `SmartLoadEn` | Uses the generator port as a smart-load output. It can't be on together with bit 11. The Modbus PDF doesn't name this bit. | **HR 179 b13** | **HR 179 b13** | **HR 179 b13** | HR 179 b13 | HR 179 b13 |
| `RSDDisable` | 1 turns rapid shutdown off. A switch that says "enable" must invert it. The Modbus PDF doesn't name this bit. | **HR 179 b14** | **HR 179 b14** | **HR 179 b14** | HR 179 b14 | HR 179 b14 |
| `GridAlwaysOn` | Keeps the smart-load output on whenever the grid is present. The Modbus PDF doesn't name this bit. | **HR 179 b15** | **HR 179 b15** | **HR 179 b15** | HR 179 b15 | HR 179 b15 |
| `AFCIArcThreshold` | An arc reading above this latches an arc fault (IR 144). It is in the units of IR 145-148. | HR 180 | HR 180 | HR 180 | HR 180 | HR 180 |
| `VoltWatt_V1` | Above this grid voltage the output power falls. | — | HR 181 | — | HR 181 | HR 181 |
| `VoltWatt_V2` | The grid voltage at which the power has fallen to P2 (HR 184). | — | HR 182 | — | HR 182 | HR 182 |
| `VoltWatt_DelayTime` | How slowly the power follows the volt-watt curve. | — | HR 183 | — | HR 183 | HR 183 |
| `VoltWatt_P2` | The output power at V2. | — | HR 184 | — | HR 184 | HR 184 |
| `Vref_QV` | The centre voltage of the Q(V) curve. | — | HR 185 | — | HR 185 | HR 185 |
| `Vref_filtertime` | The time constant with which the Q(V) reference voltage follows the grid. | — | HR 186 | — | HR 186 | HR 186 |
| `Q3_QV` | The reactive power at an inner point of the Q(V) curve, by the Modbus PDF. | — | HR 187 | — | HR 187 | HR 187 |
| `Q4_QV` | The reactive power at the outer point of the Q(V) curve, by the Modbus PDF. | — | HR 188 | — | HR 188 | HR 188 |
| `P1_QP` | Power point P1 of the Q(P) curve, by the Modbus PDF. | — | HR 189 | — | HR 189 | HR 189 |
| `P2_QP` | Power point P2 of the Q(P) curve, by the Modbus PDF. | — | HR 190 | — | HR 190 | HR 190 |
| `P3_QP` | Power point P3 of the Q(P) curve, by the Modbus PDF. | — | HR 191 | — | HR 191 | HR 191 |
| `P4_QP` | Power point P4 of the Q(P) curve, by the Modbus PDF. | — | HR 192 | — | HR 192 | HR 192 |
| `UVFIncreaseRatio` | How steeply the power rises as the frequency falls. | — | HR 193 | — | HR 193 | HR 193 |
| `GenChgStartVolt` | Generator charging starts below this battery voltage, when it goes by voltage. | **HR 194** | **HR 194** | **HR 194** | HR 194 | **HR 194** |
| `GenChgEndVolt` | Generator charging stops at or above this battery voltage, when it goes by voltage. | **HR 195** | **HR 195** | **HR 195** | HR 195 | **HR 195** |
| `GenChgStartSOC` | Generator charging starts below this SOC, when it goes by SOC. | **HR 196** | **HR 196** | **HR 196** | HR 196 | **HR 196** |
| `GenChgEndSOC` | Generator charging stops at or above this SOC, when it goes by SOC. | **HR 197** | **HR 197** | **HR 197** | HR 197 | **HR 197** |
| `MaxGenChgBatCurr` | The most battery current while charging from the generator. | **HR 198** | **HR 198** | **HR 198** | HR 198 | **HR 198** |
| `PVChgFirstStopVolt` | Charging the battery from PV before supplying the loads stops at this battery voltage. The SOC form is HR 75. | HR 201 | **HR 201** | HR 201 | HR 201 | HR 201 |
| `ForcedDischgStopVolt` | Forced discharge stops when the battery falls to this voltage. | — | **HR 202** | — | HR 202 | HR 202 |
| `GridRegulation` | The grid safety standard. A write reloads the grid-protection settings. | — | **HR 203** | — | HR 203 | HR 203 |
| `BatCapacityMirror` | The capacity of a lead-acid battery bank. On some models it is the same store as HR 147. | **HR 204** | **HR 204** | **HR 204** | HR 204 | HR 204 |
| `GridType` | The nominal voltage and layout of the grid. | — | **HR 205** | — | HR 205 | HR 205 |
| `PeakShavingPower1` | The most power to take from the grid while peak shaving, set 1. | — | **HR 206** | — | HR 206 | HR 206 |
| `PeakShavingStartSOC1` | Peak shaving starts at or below this SOC, when it goes by SOC, set 1. | — | **HR 207** | — | HR 207 | HR 207 |
| `PeakShavingStartSOC2` | Peak shaving starts at or below this SOC, when it goes by SOC, set 2. Some sources call it the SOC at which peak shaving stops. | — | **HR 218** | — | HR 218 | HR 218 |
| `PeakShavingStartVolt1` | Peak shaving starts at or below this battery voltage, when it goes by voltage, set 1. | — | **HR 208** | — | HR 208 | HR 208 |
| `PeakShavingStartVolt2` | Peak shaving starts at or below this battery voltage, when it goes by voltage, set 2. Some sources call it the voltage at which peak shaving stops. | — | **HR 219** | — | HR 219 | HR 219 |
| `PeakShavingT1StartHour` | The hour that peak-shaving window 1 starts. | — | **HR 209 b0-7** | — | HR 209 b0-7 | HR 209 b0-7 |
| `PeakShavingT1StartMinute` | The minute that peak-shaving window 1 starts. | — | **HR 209 b8-15** | — | HR 209 b8-15 | HR 209 b8-15 |
| `PeakShavingT1EndHour` | The hour that peak-shaving window 1 ends. | — | **HR 210 b0-7** | — | HR 210 b0-7 | HR 210 b0-7 |
| `PeakShavingT1EndMinute` | The minute that peak-shaving window 1 ends. | — | **HR 210 b8-15** | — | HR 210 b8-15 | HR 210 b8-15 |
| `PeakShavingT2StartHour` | The hour that peak-shaving window 2 starts. | — | **HR 211 b0-7** | — | HR 211 b0-7 | HR 211 b0-7 |
| `PeakShavingT2StartMinute` | The minute that peak-shaving window 2 starts. | — | **HR 211 b8-15** | — | HR 211 b8-15 | HR 211 b8-15 |
| `PeakShavingT2EndHour` | The hour that peak-shaving window 2 ends. | — | **HR 212 b0-7** | — | HR 212 b0-7 | HR 212 b0-7 |
| `PeakShavingT2EndMinute` | The minute that peak-shaving window 2 ends. | — | **HR 212 b8-15** | — | HR 212 b8-15 | HR 212 b8-15 |
| `SmartLoadStartVolt` | The smart load goes on at or above this battery voltage, when it goes by voltage. | **HR 213** | **HR 213** | **HR 213** | HR 213 | HR 213, **HR 234, 236, 238, 240** |
| `SmartLoadEndVolt` | The smart load goes off below this battery voltage, when it goes by voltage. | **HR 214** | **HR 214** | **HR 214** | HR 214 | HR 214, **HR 235, 237, 239, 241** |
| `SmartLoadStartSOC` | The smart load goes on at or above this SOC, when it goes by SOC. | **HR 215** | **HR 215** | **HR 215** | HR 215 | HR 215, **HR 230-233 b0-7** |
| `SmartLoadEndSOC` | The smart load goes off below this SOC, when it goes by SOC. | **HR 216** | **HR 216** | **HR 216** | HR 216 | HR 216, **HR 230-233 b8-15** |
| `SmartLoadStartPVPower` | The smart load also needs this much PV power. | **HR 217** | **HR 217** | **HR 217** | HR 217 | HR 217 |
| `ACCoupleStartSOC` | AC coupling goes on at or below this SOC, when it goes by SOC. | **HR 220** | **HR 220** | **HR 220** | HR 220 | HR 220, **HR 242-245 b0-7** |
| `ACCoupleEndSOC` | AC coupling goes off at or above this SOC, when it goes by SOC. | **HR 221** | **HR 221** | **HR 221** | HR 221 | HR 221, **HR 242-245 b8-15** |
| `ACCoupleStartVolt` | AC coupling goes on at or below this battery voltage, when it goes by voltage. | **HR 222** | **HR 222** | **HR 222** | HR 222 | HR 222, **HR 246, 248, 250, 252** |
| `ACCoupleEndVolt` | AC coupling goes off at or above this battery voltage, when it goes by voltage. | **HR 223** | **HR 223** | **HR 223** | HR 223 | HR 223, **HR 247, 249, 251, 253** |
| `HoldWord224` | A holding register of unknown meaning. The name is ours. | HR 224 | HR 224 | HR 224 | HR 224 | — |
| `HoldWord225` | A holding register of unknown meaning. The name is ours. | HR 225 | HR 225 | HR 225 | HR 225 | — |
| `GridCTConnection` | Says that a current transformer measures the grid connection. | **HR 226 b2** | HR 226 b2 | **HR 226 b2** | HR 226 b2 | — |
| `RunWithoutGrid` | For a system with no AC input. | HR 226 b3 | **HR 226 b3** | HR 226 b3 | HR 226 b3 | — |
| `NPEConnectInner` | Turns the internal bond between neutral and ground on or off. It is a fixed bond, by the manuals. | **HR 226 b4** | HR 226 b4 | **HR 226 b4** | HR 226 b4 | — |
| `GenQuickChargeStart` | A command or state flag. What it starts isn't traced. | HR 226 b15 | HR 226 b15 | HR 226 b15 | HR 226 b15 | — |
| `SystemChargeSOCLimit` | Charging stops at this SOC, whatever the source, when it goes by SOC. 101 means no limit. | **HR 227** | HR 227 | **HR 227** | HR 227 | — |
| `SystemChargeVoltLimit` | Charging stops at this battery voltage, whatever the source, when it goes by voltage. | **HR 228** | HR 228 | **HR 228** | HR 228 | — |
| `HoldWord229` | A holding register of unknown meaning. The name is ours. | HR 229 | — | HR 229 | — | — |
| `PeakShavingPower2` | The most power to take from the grid while peak shaving, set 2. | — | **HR 232** | — | HR 232 | — |
| `HoldWord234` | A holding register of unknown meaning. The name is ours. | HR 234 | HR 234 | HR 234 | HR 234 | — |
| `GenCoolTime` | How long to leave the generator's input alone after a run has ended. A fixed unloaded run of 2 minutes comes before it. | **HR 237** | **HR 237** | **HR 237** | HR 237 | — |
| `Fan3Slope` | Holds fan 3 to its speed limit. While it is off, the limit is 100 %. | HR 246 b0 | — | — | — | — |
| `Fan3MaxSpeed` | The highest speed of fan 3, while its custom limit is on. | HR 246 b1-7 | — | — | — | — |
| `Fan4Slope` | Holds fan 4 to its speed limit. While it is off, the limit is 100 %. | **HR 246 b8** | — | — | — | — |
| `Fan4MaxSpeed` | The highest speed of fan 4, while its custom limit is on. | **HR 246 b9-15** | — | — | — | — |
| `Fan5Slope` | Holds fan 5 to its speed limit. While it is off, the limit is 100 %. | **HR 247 b0** | HR 247 b0 | HR 247 b0 | HR 247 b0 | — |
| `Fan5MaxSpeed` | The highest speed of fan 5, while its custom limit is on. | **HR 247 b1-7** | HR 247 b1-7 | HR 247 b1-7 | HR 247 b1-7 | — |
| `RecoveryThresholdSOC` | How far the SOC must rise above the discharge cut-off before discharging starts again. It isn't the Modbus PDF's BatLowBackSOC (HR 165). | **HR 253** | — | **HR 253** | HR 253 | — |
| `RecoveryThresholdVolt` | How far the battery voltage must rise above the discharge cut-off before discharging starts again. It isn't the Modbus PDF's BatLowBackVoltage (HR 163). | **HR 254** | — | **HR 254** | HR 254 | — |
| `HoldWord255` | A holding register of unknown meaning. The name is ours. | HR 255 | — | HR 255 | — | — |
| `SmartPortMode_input` | The same byte as HR 20, served as an input register. | — | — | — | — | **IR 131** |
| `Vgrid` | RMS voltage between L1 and L2 at the grid. Measured on its own input, not added up from the two legs. | — | — | — | — | **IR 1** |
| `Vups` | RMS voltage between L1 and L2 at the backup (UPS) output. Measured on its own input, not added up from the two legs. | — | — | — | — | **IR 2** |
| `Vgrid_L1` | RMS voltage of L1 to neutral at the grid. | — | — | — | — | **IR 4** |
| `Vgrid_L2` | RMS voltage of L2 to neutral at the grid. | — | — | — | — | **IR 5** |
| `Vups_L1` | RMS voltage of L1 to neutral at the backup (UPS) output. | — | — | — | — | **IR 6** |
| `Vups_L2` | RMS voltage of L2 to neutral at the backup (UPS) output. | — | — | — | — | **IR 7** |
| `Vgen_L1` | RMS voltage of L1 to neutral at the generator. | — | — | — | — | IR 8 |
| `Vgen_L2` | RMS voltage of L2 to neutral at the generator. | — | — | — | — | IR 9 |
| `Igrid_L1` | RMS current in L1 of the grid port. Never negative: it doesn't show the direction. | — | — | — | — | IR 10 |
| `Igrid_L2` | RMS current in L2 of the grid port. Never negative: it doesn't show the direction. | — | — | — | — | IR 11 |
| `Iload_L1` | RMS current in L1 of the non-backup load port. Never negative: it doesn't show the direction. | — | — | — | — | IR 12 |
| `Iload_L2` | RMS current in L2 of the non-backup load port. Never negative: it doesn't show the direction. | — | — | — | — | IR 13 |
| `Igen_L1` | RMS current in L1 of the generator port. Never negative: it doesn't show the direction. | — | — | — | — | IR 14 |
| `Igen_L2` | RMS current in L2 of the generator port. Never negative: it doesn't show the direction. | — | — | — | — | IR 15 |
| `Iups_L1` | RMS current in L1 of the backup load (UPS) port. Never negative: it doesn't show the direction. | — | — | — | — | **IR 16** |
| `Iups_L2` | RMS current in L2 of the backup load (UPS) port. Never negative: it doesn't show the direction. | — | — | — | — | **IR 17** |
| `Iport1_L1` | RMS current in L1 of smart port 1. Never negative: it doesn't show the direction. | — | — | — | — | **IR 18** |
| `Iport1_L2` | RMS current in L2 of smart port 1. Never negative: it doesn't show the direction. | — | — | — | — | **IR 19** |
| `Iport2_L1` | RMS current in L1 of smart port 2. Never negative: it doesn't show the direction. | — | — | — | — | IR 20 |
| `Iport2_L2` | RMS current in L2 of smart port 2. Never negative: it doesn't show the direction. | — | — | — | — | IR 21 |
| `Iport3_L1` | RMS current in L1 of smart port 3. Never negative: it doesn't show the direction. | — | — | — | — | IR 22 |
| `Iport3_L2` | RMS current in L2 of smart port 3. Never negative: it doesn't show the direction. | — | — | — | — | IR 23 |
| `Iport4_L1` | RMS current in L1 of smart port 4. Never negative: it doesn't show the direction. | — | — | — | — | IR 24 |
| `Iport4_L2` | RMS current in L2 of smart port 4. Never negative: it doesn't show the direction. | — | — | — | — | IR 25 |
| `Pgrid_L1` | Active power of L1 at the grid port, signed: positive is import (from the grid), negative is export. Under 80 W it reads 0. | — | — | — | — | **IR 26** |
| `Pgrid_L2` | Active power of L2 at the grid port, signed: positive is import (from the grid), negative is export. Under 80 W it reads 0. | — | — | — | — | **IR 27** |
| `Pload_L1` | Active power of L1 at the non-backup load port. Never negative. Under 80 W it reads 0. | — | — | — | — | **IR 28** |
| `Pload_L2` | Active power of L2 at the non-backup load port. Never negative. Under 80 W it reads 0. | — | — | — | — | **IR 29** |
| `Pgen_L1` | Active power of L1 at the generator port. Never negative; 0 while the generator relay is open. Under 80 W it reads 0. | — | — | — | — | **IR 30** |
| `Pgen_L2` | Active power of L2 at the generator port. Never negative; 0 while the generator relay is open. Under 80 W it reads 0. | — | — | — | — | **IR 31** |
| `Pups_L1` | Active power of L1 at the backup load (UPS) port. Never negative. Under 80 W it reads 0. | — | — | — | — | **IR 32** |
| `Pups_L2` | Active power of L2 at the backup load (UPS) port. Never negative. Under 80 W it reads 0. | — | — | — | — | **IR 33** |
| `Pport1_L1` | Active power of L1 at smart port 1, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | IR 34 |
| `Pport1_L2` | Active power of L2 at smart port 1, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | IR 35 |
| `Pport2_L1` | Active power of L1 at smart port 2, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | IR 36 |
| `Pport2_L2` | Active power of L2 at smart port 2, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | IR 37 |
| `Pport3_L1` | Active power of L1 at smart port 3, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | IR 38 |
| `Pport3_L2` | Active power of L2 at smart port 3, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | IR 39 |
| `Pport4_L1` | Active power of L1 at smart port 4, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | IR 40 |
| `Pport4_L2` | Active power of L2 at smart port 4, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | — | — | — | — | IR 41 |
| `EloadNB_day` | Today's energy delivered to the non-backup load port, L1 + L2. | — | — | — | — | IR 42 |
| `Eups_day` | Today's energy delivered to the backup load (UPS) port, L1 + L2. | — | — | — | — | **IR 44** |
| `Eexport_day` | Today's energy sent to the grid, L1 + L2. | — | — | — | — | **IR 46** |
| `Eimport_day` | Today's energy taken from the grid, L1 + L2. | — | — | — | — | **IR 48** |
| `Eport1_load_day` | Today's energy delivered by smart port 1 while it is a smart load, L1 + L2. | — | — | — | — | IR 52 |
| `Eport2_load_day` | Today's energy delivered by smart port 2 while it is a smart load, L1 + L2. | — | — | — | — | IR 54 |
| `Eport3_load_day` | Today's energy delivered by smart port 3 while it is a smart load, L1 + L2. | — | — | — | — | IR 56 |
| `Eport4_load_day` | Today's energy delivered by smart port 4 while it is a smart load, L1 + L2. | — | — | — | — | IR 58 |
| `Eport1_ac_day` | Today's energy taken in by smart port 1 while it is an AC couple, L1 + L2. | — | — | — | — | **IR 60** |
| `Eport2_ac_day` | Today's energy taken in by smart port 2 while it is an AC couple, L1 + L2. | — | — | — | — | IR 62 |
| `Eport3_ac_day` | Today's energy taken in by smart port 3 while it is an AC couple, L1 + L2. | — | — | — | — | IR 64 |
| `Eport4_ac_day` | Today's energy taken in by smart port 4 while it is an AC couple, L1 + L2. | — | — | — | — | IR 66 |
| `EloadNB_all` | Lifetime energy delivered to the non-backup load port, L1 + L2. | — | — | — | — | **IR 68** |
| `Eups_all` | Lifetime energy delivered to the backup load (UPS) port, L1 + L2. | — | — | — | — | **IR 72** |
| `Eexport_all` | Lifetime energy sent to the grid, L1 + L2. | — | — | — | — | **IR 76** |
| `Eimport_all` | Lifetime energy taken from the grid, L1 + L2. | — | — | — | — | **IR 80** |
| `Eport1_load_all` | Lifetime energy delivered by smart port 1 while it is a smart load, L1 + L2. | — | — | — | — | IR 88 |
| `Eport2_load_all` | Lifetime energy delivered by smart port 2 while it is a smart load, L1 + L2. | — | — | — | — | IR 92 |
| `Eport3_load_all` | Lifetime energy delivered by smart port 3 while it is a smart load, L1 + L2. | — | — | — | — | IR 96 |
| `Eport4_load_all` | Lifetime energy delivered by smart port 4 while it is a smart load, L1 + L2. | — | — | — | — | IR 100 |
| `Eport1_ac_all` | Lifetime energy taken in by smart port 1 while it is an AC couple, L1 + L2. | — | — | — | — | **IR 104** |
| `Eport2_ac_all` | Lifetime energy taken in by smart port 2 while it is an AC couple, L1 + L2. | — | — | — | — | IR 108 |
| `Eport3_ac_all` | Lifetime energy taken in by smart port 3 while it is an AC couple, L1 + L2. | — | — | — | — | IR 112 |
| `Eport4_ac_all` | Lifetime energy taken in by smart port 4 while it is an AC couple, L1 + L2. | — | — | — | — | IR 116 |
| `FactoryTestResult` | Bits set during the factory test (HR 18 not 0): 0 CAN frames received, 1 grid relay closed, 2 generator relay closed. | — | — | — | — | IR 127 |
| `Fpll` | Frequency the unit's own sampling is locked to. Never 0, so it doesn't show that a source is present. | — | — | — | — | IR 128 |
| `Fgrid` | Measured frequency at the grid port; 0 when there is no grid. | — | — | — | — | **IR 129** |
| `Port1RelayCloseCount` | Times the relay of smart port 1 has been told to close since the last restart. | — | — | — | — | IR 500 |
| `Port2RelayCloseCount` | Times the relay of smart port 2 has been told to close since the last restart. | — | — | — | — | IR 501 |
| `Port3RelayCloseCount` | Times the relay of smart port 3 has been told to close since the last restart. | — | — | — | — | IR 502 |
| `Port4RelayCloseCount` | Times the relay of smart port 4 has been told to close since the last restart. | — | — | — | — | IR 503 |
| `GridRelayCloseCount` | Times the grid relay has been told to close. | — | — | — | — | IR 504 |
| `GenRelayCloseCount` | Times the generator relay has been told to close. | — | — | — | — | IR 505 |
| `Port1TripCount` | Over-current trips of smart port 1. On IAAB-16, load shedding counts here too. | — | — | — | — | IR 506 |
| `Port2TripCount` | Over-current trips of smart port 2. On IAAB-16, load shedding counts here too. | — | — | — | — | IR 507 |
| `Port3TripCount` | Over-current trips of smart port 3. On IAAB-16, load shedding counts here too. | — | — | — | — | IR 508 |
| `Port4TripCount` | Over-current trips of smart port 4. On IAAB-16, load shedding counts here too. | — | — | — | — | IR 509 |
| `GridOCPCount` | Grid port over-current trips. | — | — | — | — | IR 510 |
| `GenOCPCount` | Generator over-current trips. | — | — | — | — | IR 511 |
| `NBLoadOCPCount` | Non-backup load over-current trips. | — | — | — | — | IR 512 |
| `BackupOCPCount` | Backup load over-current trips. | — | — | — | — | IR 513 |
| `Port1OpenReason` | Why the relay of smart port 1 last opened: branch in the low byte, reason in the high byte. | — | — | — | — | IR 514 |
| `Port2OpenReason` | Why the relay of smart port 2 last opened: branch in the low byte, reason in the high byte. | — | — | — | — | IR 515 |
| `Port3OpenReason` | Why the relay of smart port 3 last opened: branch in the low byte, reason in the high byte. | — | — | — | — | IR 516 |
| `Port4OpenReason` | Why the relay of smart port 4 last opened: branch in the low byte, reason in the high byte. | — | — | — | — | IR 517 |
| `GridOpenReason` | Why the grid relay last opened, packed the same way. | — | — | — | — | IR 518 |
| `GenOpenReason` | Why the generator relay last opened, packed the same way. | — | — | — | — | IR 519 |
| `VlegA_imbalance` | First leg voltage kept from the moment the two legs differed most. | — | — | — | — | IR 560 |
| `VlegB_imbalance` | Second leg voltage from the same moment. | — | — | — | — | IR 561 |
| `VlegA_max` | Highest value seen on the first leg. | — | — | — | — | IR 562 |
| `VlegB_max` | Highest value seen on the second leg. | — | — | — | — | IR 563 |
| `PLLState` | State of the phase lock to the grid. | — | — | — | — | IR 567 |
| `GridLost` | 1 when there is no voltage at the grid port, 0 when there is. | — | — | — | — | IR 568 |
| `GenLost` | 1 when there is no voltage at the generator port, 0 when there is. | — | — | — | — | IR 569 |
| `GridFreqKnown` | 1 once the grid was recognised as 50 or 60 Hz. | — | — | — | — | IR 570 |
| `GenFreqKnown` | 1 once the generator was recognised as 50 or 60 Hz. | — | — | — | — | IR 571 |
| `ACSource_copy` | The same byte as IR 126. | — | — | — | — | IR 572 |
| `VgridAvg` | Grid voltage averaged over 200 samples. | — | — | — | — | IR 573 |
| `GridIs60Hz` | Which of the two frequencies the grid was recognised as. | — | — | — | — | IR 574 |
| `GenIs60Hz` | Which of the two frequencies the generator was recognised as. | — | — | — | — | IR 575 |
| `GridFrequency_copy` | The same bit as HR 318. | — | — | — | — | IR 576 |
| `InverterStatusWord` | Bits the master inverter sends over CAN about all its units; several steer the relays. 2 when nothing is received. The per-register file has a table of them. | — | — | — | — | IR 577 |
| `ACSource_bits` | The same choice as IR 126. | — | — | — | — | IR 578 b0-1 |
| `GridRelayOn` | 1 while the firmware holds the grid relay closed. Not a contact reading. | — | — | — | — | IR 578 b10 |
| `GenRelayOn` | 1 while the firmware holds the generator relay closed. Not a contact reading. | — | — | — | — | IR 578 b11 |
| `PortRelayOn` | One bit per port, 1-4: 1 while the firmware holds that port's relay closed. Not a contact reading. | — | — | — | — | IR 579 b0-3 |
| `SourceBits` | The per-register file has a list of them. | — | — | — | — | IR 579 b4-15 |
| `BatterySOC` | Battery SOC received from the inverter. | — | — | — | — | **IR 580** |
| `BatteryVoltage` | Battery voltage received from the inverter. | — | — | — | — | **IR 581** |
| `PVPower` | PV power received from the inverter. Low 16 bits only, so it wraps at 65 536 W. | — | — | — | — | **IR 582** |
| `ACCoupleRequest` | AC-couple port 1-4 is asked to close: bits 0-3 apply without grid, bits 4-7 with the grid relay closed. | — | — | — | — | IR 583 |
| `PortRelayOn_copy` | Same word as IR 579. | — | — | — | — | IR 584 |
| `CommWaitBits` | A bit is 1 until the matching data arrives from the inverter. Bits 8-15 hold update and generator states. | — | — | — | — | IR 585 |
| `InverterModel_L` | The inverter's own HR 0, received over CAN. Bits 8-9 are its battery type: 0 none, 1 lead-acid, 2 lithium. | — | — | — | — | IR 586 |
| `BatteryPermission` | OR of one byte from each of up to three inverters. Bit 0: the battery may charge. Bit 1: it may discharge. | — | — | — | — | IR 587 |
| `GenWarmUpDone` | 1 once the generator has given good output for the time in HR 226. | — | — | — | — | IR 588 |
| `SettingsVersion` | 7 on IAAB-16, 5 on IAAB-13. | — | — | — | — | IR 589 |
| `SamplesPerCycle` | 320 at 60 Hz, 384 at 50 Hz. | — | — | — | — | IR 590 |
| `SamplesPerCycle_grid` | The same number for the grid. | — | — | — | — | IR 591 |
| `SamplesPerCycle_gen` | The same number for the generator. | — | — | — | — | IR 592 |
| `SamplingTimer` | Timer value behind IR 128; 6250 at start. | — | — | — | — | IR 593 |
| `ClockChipState` | State bits of the clock-chip driver; bit 7 is an error. | — | — | — | — | IR 595 |
| `Constant596` | Always 1. The name is ours. | — | — | — | — | IR 596 |
| `UpdateReady` | Set to 1 during a firmware update. | — | — | — | — | IR 597 |
| `UpdateState` | 1 or 2 while a firmware update is running. | — | — | — | — | IR 598 |
| `BusbarOverLimit` | Nonzero while the busbar check (HR 2101 bit 0) is tripped: bit 1 first stage, bit 2 second. | — | — | — | — | IR 599 |
| `SystemBits` | The per-register file has a table of them. | — | — | — | — | IR 578 b2-9, 12-15 |
| `ServiceFlag` | When set at boot it turns off an abnormal-voltage check and doubles the energy-save limit. The name is ours. | — | — | — | — | HR 17 |
| `FactoryTest` | Nonzero puts the unit in a factory test that drives the relays from HR 170. Lost at a restart. Never write it. | — | — | — | — | HR 18 |
| `DeviceType` | Always 50 on this device. | — | — | — | — | HR 19 b0-7 |
| `BrandCode` | Twice the code written to HR 19. Code 1 changes a set of defaults. | — | — | — | — | HR 19 b8-15 |
| `SmartPort1Mode` | What smart port 1 is used for. Changing it switches off the port's enable. | — | — | — | — | **HR 20 b0-1** |
| `SmartPort2Mode` | As SmartPort1Mode, for smart port 2. | — | — | — | — | **HR 20 b2-3** |
| `SmartPort3Mode` | As SmartPort1Mode, for smart port 3. | — | — | — | — | **HR 20 b4-5** |
| `SmartPort4Mode` | As SmartPort1Mode, for smart port 4. | — | — | — | — | **HR 20 b6-7** |
| `SmartPortMode_alias` | The same byte as HR 20, read and write. | — | — | — | — | **HR 2002** |
| `LeftoverWord98` | Reads 0 and stores nothing but 0. The name is ours. | — | — | — | — | HR 98 |
| `HistoryDays` | Days of stored records to send again, 1-90. Goes back to 0 by itself. | — | — | — | — | HR 111 |
| `LeftoverWord117` | Reads 0 and stores nothing but 0. The name is ours. | — | — | — | — | HR 117 |
| `LeftoverWord122` | Stored and read back; nothing uses it. The name is ours. | — | — | — | — | HR 122 |
| `RegionFlags` | Bit 0 says 60 Hz, bit 1 marks two of the grid standards, bit 2 keeps HR 17 across a restart. Writes have no effect. | — | — | — | — | HR 123 |
| `GenSOCVoltEnable` | Lets battery SOC or voltage start and stop the generator, using the thresholds in HR 194-197. | — | — | — | — | **HR 224 b0** |
| `GenRemoteStart` | Write 1 to start the generator, 0 to stop it. Goes back to 0 by itself after the time in HR 228. A command, not a stored setting. | — | — | — | — | **HR 225** |
| `GenWarmUpTime` | How long the generator's output must be good before the generator relay closes. | — | — | — | — | **HR 226** |
| `GenCoolDownTime` | How long the generator keeps running after the stop condition. | — | — | — | — | HR 227 |
| `GenRemoteOffTime` | Run time after which a remote start (HR 225) ends by itself. | — | — | — | — | **HR 228** |
| `SmartLoadEnable` | One bit per port. Only a port in smart-load mode keeps its bit. | — | — | — | — | **HR 229 b0-3** |
| `SmartLoadGridAlwaysOn` | One bit per port. Keeps the port on while the grid is connected, whatever the SOC, voltage, PV or time. | — | — | — | — | **HR 229 b4-7** |
| `ACCoupleEnable` | One bit per port. Only a port in AC-couple mode keeps its bit. | — | — | — | — | **HR 229 b8-11** |
| `SheddingEnable` | One bit per port. Also uses PV power (HR 254-257) to switch the port. | — | — | — | — | **HR 229 b12-15** |
| `SheddingStartPVPower` | PV power from which the shedding thresholds below replace the normal smart-load ones. | — | — | — | — | **HR 254-257** |
| `SheddingStartSOC` | As the smart load start SOC, used while PV is at or above HR 254-257. | — | — | — | — | **HR 258-261 b0-7** |
| `SheddingEndSOC` | As the smart load end SOC, used while PV is at or above HR 254-257. | — | — | — | — | **HR 258-261 b8-15** |
| `SheddingStartVolt` | As the smart load start voltage, used while PV is at or above HR 254-257. | — | — | — | — | **HR 262, 264, 266, 268** |
| `SheddingEndVolt` | As the smart load end voltage, used while PV is at or above HR 254-257. | — | — | — | — | **HR 263, 265, 267, 269** |
| `GridFrequency` | The firmware overwrites it when it detects or receives another value. | — | — | — | — | HR 318 |
| `LeftoverWord319` | Stored and served; no reader found. The name is ours. | — | — | — | — | HR 319 |
| `RestartRequest` | Writing 1 saves the energy counters and then restarts the unit, like HR 11 bit 7. Nothing is cleared. Changing some settings raises it too. | — | — | — | — | HR 320 |
| `BusbarRating` | The busbar's rated current. The protection acts when the measured current goes over 80 % of it. | — | — | — | — | **HR 321** |
| `PendingSaveMask` | Bits set when a setting changes and still has to be written to storage. Writes are acknowledged and ignored. | — | — | — | — | HR 322 |
| `SmartPort_alias` | The same settings as HR 224-319: HR 2003 + n is HR 224 + n. HR 2032 can be read but not written. | — | — | — | — | HR 2003-2098 |
| `BusbarRating_alias` | Same word as HR 321. | — | — | — | — | **HR 2099** |
| `RestartRequest_alias` | Same byte as HR 320. | — | — | — | — | HR 2100 |
| `BusbarProtectionEn` | Turns on the 80 % busbar check against HR 321. Cleared while HR 2102 bit 0 is set. | — | — | — | — | HR 2101 b0 |
| `SmartLoadBySOCVolt` | One bit per port. The port follows its start and end SOC or voltage and ignores the time windows. | — | — | — | — | **HR 2101 b1-4** |
| `SmartLoadByTimeAndSOCVolt` | One bit per port. The port is on only inside a time window and while SOC or voltage is above the end value. | — | — | — | — | **HR 2101 b5-8** |
| `InverterCommBypass` | Hides warning W000, bypasses the generator SOC and voltage control, fixes AC couple to on with grid and off without, and forces the busbar protection off. | — | — | — | — | HR 2102 b0 |
| `GridWarningOff` | Stops the no-grid warning W016 and, on IAAB-16, clears W017 and W018. | — | — | — | — | HR 2102 b1 |
| `ShedPriority` | Four bits per port, port 1 lowest. Bits 0-1 are the rank: the highest rank is shed first. Bit 2 marks a port to shed only after the unmarked ones. | — | — | — | — | HR 2103 |
| `ShedPowerLimit` | When the smart loads together draw more than this, ports are switched off one at a time. | — | — | — | — | HR 2104 |
| `LastSave_YearMonth` | Packed like HR 12: year low, month high. | — | — | — | — | HR 2105 |
| `LastSave_DayHour` | Packed like HR 13: day low, hour high. | — | — | — | — | HR 2106 |
| `LastSave_MinuteSecond` | Packed like HR 14: minute low, second high. | — | — | — | — | HR 2107 |
| `CalibVI` | The gain behind IR 1-25: HR 4096 + n is IR n. Reads as gain × 1024. | — | — | — | — | HR 4097-4121 |
| `CalibPower` | The gain behind each power, L1 then L2: grid, non-backup load, generator, backup load, smart ports 1-4. Same encoding. | — | — | — | — | HR 4122-4137 |
| `ManualOutputs` | While 1, the generator control stops and HR 4501-4509 can be written. | — | — | — | — | HR 4500 |
| `GridRelay` | Reads the relay's output pin. Writing 0 or 1 asks for open or closed. | — | — | — | — | HR 4501 |
| `GenRelay` | As GridRelay, for the generator relay. | — | — | — | — | HR 4502 |
| `PortRelay` | As GridRelay, one register per port. | — | — | — | — | HR 4503-4506 |
| `RestartManual` | Writing 1 does what HR 320 does. Reads 0. | — | — | — | — | HR 4507 |
| `GenStartOutput` | The output the generator control switches (GPIOE pin 1). | — | — | — | — | HR 4508 |
| `OutputD6` | GPIOD pin 6. Not decoded. | — | — | — | — | HR 4509 |
| `SmartLoadT1StartHour` | The hour that time window 1 starts, for smart ports 1-4 in order. The start is included and the end isn't. 00:00 to 00:00 is never active. | — | — | — | — | **HR 270, 276, 282, 288 b0-7** |
| `SmartLoadT1StartMinute` | The minute that time window 1 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 270, 276, 282, 288 b8-15** |
| `SmartLoadT1EndHour` | The hour that time window 1 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 271, 277, 283, 289 b0-7** |
| `SmartLoadT1EndMinute` | The minute that time window 1 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 271, 277, 283, 289 b8-15** |
| `SmartLoadT2StartHour` | The hour that time window 2 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 272, 278, 284, 290 b0-7** |
| `SmartLoadT2StartMinute` | The minute that time window 2 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 272, 278, 284, 290 b8-15** |
| `SmartLoadT2EndHour` | The hour that time window 2 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 273, 279, 285, 291 b0-7** |
| `SmartLoadT2EndMinute` | The minute that time window 2 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 273, 279, 285, 291 b8-15** |
| `SmartLoadT3StartHour` | The hour that time window 3 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 274, 280, 286, 292 b0-7** |
| `SmartLoadT3StartMinute` | The minute that time window 3 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 274, 280, 286, 292 b8-15** |
| `SmartLoadT3EndHour` | The hour that time window 3 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 275, 281, 287, 293 b0-7** |
| `SmartLoadT3EndMinute` | The minute that time window 3 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 275, 281, 287, 293 b8-15** |
| `ACCoupleT1StartHour` | The hour that time window 1 starts, for smart ports 1-4 in order. The start is included and the end isn't. 00:00 to 00:00 is never active. | — | — | — | — | **HR 294, 300, 306, 312 b0-7** |
| `ACCoupleT1StartMinute` | The minute that time window 1 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 294, 300, 306, 312 b8-15** |
| `ACCoupleT1EndHour` | The hour that time window 1 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 295, 301, 307, 313 b0-7** |
| `ACCoupleT1EndMinute` | The minute that time window 1 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 295, 301, 307, 313 b8-15** |
| `ACCoupleT2StartHour` | The hour that time window 2 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 296, 302, 308, 314 b0-7** |
| `ACCoupleT2StartMinute` | The minute that time window 2 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 296, 302, 308, 314 b8-15** |
| `ACCoupleT2EndHour` | The hour that time window 2 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 297, 303, 309, 315 b0-7** |
| `ACCoupleT2EndMinute` | The minute that time window 2 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 297, 303, 309, 315 b8-15** |
| `ACCoupleT3StartHour` | The hour that time window 3 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 298, 304, 310, 316 b0-7** |
| `ACCoupleT3StartMinute` | The minute that time window 3 starts, for smart ports 1-4 in order. | — | — | — | — | **HR 298, 304, 310, 316 b8-15** |
| `ACCoupleT3EndHour` | The hour that time window 3 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 299, 305, 311, 317 b0-7** |
| `ACCoupleT3EndMinute` | The minute that time window 3 ends, for smart ports 1-4 in order. | — | — | — | — | **HR 299, 305, 311, 317 b8-15** |
| `MaxBackFlow` | Cap on the power sent out to the grid. It only matters while export is enabled (HR 21 bit 15). | HR 103 | **HR 103** | HR 103 | HR 103 | HR 103 |
| `MaxGridInputPower` | Cap on the power drawn from the grid. How the firmware keeps to it is not traced. | **HR 176** | HR 176 | **HR 176** | HR 176 | HR 176 |
| `stSysEnable_HalfHourACChrStartEn` | By the Modbus PDF, the enable for the half-hour schedule table in HR 126-131. No reader is traced. | HR 120 b0 | HR 120 b0 | HR 120 b0 | HR 120 b0 | HR 120 b0 |
| `stSysEnable_ACChargeType` | What decides when the battery charges from the grid. | **HR 120 b1-3** | — | **HR 120 b1-3** | HR 120 b1-3 | HR 120 b1-3 |
| `ACChargeWaitForStart` | Whether charging from the grid waits until the battery falls to the start threshold (HR 160 or HR 158). These are the Modbus PDF's ACChargeType bits, with another meaning. | — | **HR 120 b1-3** | — | — | — |
| `stSysEnable_DischgCtrlType` | Whether the discharge limits are read as battery voltage or as SOC. | **HR 120 b4-5** | HR 120 b4-5 | **HR 120 b4-5** | HR 120 b4-5 | HR 120 b4-5 |
| `stSysEnable_OnGridEODType` | By the Modbus PDF, whether the on-grid end of discharge uses SOC (HR 105) or voltage (HR 169). No screen shows it. | HR 120 b6 | HR 120 b6 | HR 120 b6 | HR 120 b6 | HR 120 b6 |
| `stSysEnable_GenChargeType` | Whether generator charging starts and stops on battery voltage or on SOC (HR 194-197). | **HR 120 b7** | HR 120 b7 | **HR 120 b7** | HR 120 b7 | HR 120 b7 |
