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
| `ExitReason1` | A raw debug code. No source lists the values. | — | **IR 21** | — | IR 21 | — |
| `Epv3_day` | Energy from PV input 3 today. | — | **IR 30** | — | IR 30 | — |
| `Epv3_all` | Energy from PV input 3 over the unit's life. | — | **IR 44** | — | IR 44 | — |
| `VacT` | The Modbus PDF's name. No model is known to serve it. | — | — | IR 14? | — | — |
| `VepsT` | The Modbus PDF's name. No model is known to serve it. | — | — | IR 22? | — | — |
| `GenVolt` | Voltage at the generator port. | **IR 121** | **IR 121** | **IR 121** | IR 121 | — |
| `GenFreq` | Frequency at the generator port. | **IR 122** | **IR 122** | **IR 122** | IR 122 | — |
| `GenPower` | Power at the GEN port. The port also carries AC-coupled PV, so it isn't always a generator's. | — | **IR 123** | IR 123? | IR 123 | — |
| `Egen_day` | Today's energy at the GEN port, from the same power as GenPower. | — | **IR 124** | IR 124? | IR 124 | — |
| `Egen_all` | Lifetime energy at the GEN port, counted as Egen_day. | — | **IR 125** | — | IR 125 | — |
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
| `FaultCode` | One bit per active fault; 0 is no fault. What each bit means depends on the model. | — | — | — | — | IR 122 |
| `WarningCode` | One bit per active warning; 0 is no warning. What each bit means depends on the model. | — | — | — | — | IR 124 |
| `ACSource` | Which source the unit has selected. 1 is also the fallback, so it doesn't prove the grid is up. | — | — | — | — | IR 126 |
| `MaxBackFlow` | Cap on the power sent out to the grid. It only matters while export is enabled (HR 21 bit 15). | HR 103 | **HR 103** | HR 103 | HR 103 | HR 103 |
| `MaxGridInputPower` | Cap on the power drawn from the grid. How the firmware keeps to it is not traced. | **HR 176** | HR 176 | **HR 176** | HR 176 | HR 176 |
| `stSysEnable_HalfHourACChrStartEn` | By the Modbus PDF, the enable for the half-hour schedule table in HR 126-131. No reader is traced. | HR 120 b0 | HR 120 b0 | HR 120 b0 | HR 120 b0 | HR 120 b0 |
| `stSysEnable_ACChargeType` | What decides when the battery charges from the grid. | **HR 120 b1-3** | — | **HR 120 b1-3** | HR 120 b1-3 | HR 120 b1-3 |
| `ACChargeWaitForStart` | Whether charging from the grid waits until the battery falls to the start threshold (HR 160 or HR 158). These are the Modbus PDF's ACChargeType bits, with another meaning. | — | **HR 120 b1-3** | — | — | — |
| `stSysEnable_DischgCtrlType` | Whether the discharge limits are read as battery voltage or as SOC. | **HR 120 b4-5** | HR 120 b4-5 | **HR 120 b4-5** | HR 120 b4-5 | HR 120 b4-5 |
| `stSysEnable_OnGridEODType` | By the Modbus PDF, whether the on-grid end of discharge uses SOC (HR 105) or voltage (HR 169). No screen shows it. | HR 120 b6 | HR 120 b6 | HR 120 b6 | HR 120 b6 | HR 120 b6 |
| `stSysEnable_GenChargeType` | Whether generator charging starts and stops on battery voltage or on SOC (HR 194-197). | **HR 120 b7** | HR 120 b7 | **HR 120 b7** | HR 120 b7 | HR 120 b7 |
