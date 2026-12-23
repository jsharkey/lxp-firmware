# By field

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.

Where each model keeps a field. **Bold** is rated high or very high there; `?` is unconfirmed.

| field | what it is | 12000XP | 18kPV | 6000XP | XR 60 | GridBOSS |
|---|---|---|---|---|---|---|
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
| `AFCI_ArcCH3` | The arc-fault board's real-time arc level for this PV channel, in the same (unnamed) unit as HR 180. | IR 147 | IR 147? | IR 147 | IR 147? | — |
| `AFCI_ArcCH4` | The arc-fault board's real-time arc level for this PV channel, in the same (unnamed) unit as HR 180. | IR 148 | IR 148? | IR 148 | — | — |
| `AFCI_MaxArcCH1` | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. | IR 149 | IR 149? | IR 149 | IR 149? | — |
| `AFCI_MaxArcCH2` | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. | IR 150 | IR 150? | IR 150 | IR 150? | — |
| `AFCI_MaxArcCH3` | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. | IR 151 | IR 151? | IR 151 | — | — |
| `AFCI_MaxArcCH4` | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. | IR 152 | IR 152? | IR 152 | IR 152? | — |
| `UptimeSeconds` | Free-running seconds counter that wraps at 65536. | IR 123 | — | — | — | — |
| `StatusBytes` | Two unrelated status bytes. | IR 124 | — | — | — | — |
| `ArmFlags` | The communication CPU's own flag word. Only some bits are known. | IR 125 | — | IR 125 | — | — |
| `InvRecCurrLimit` | Two current limits, one byte each. Manufacturer debug data. | — | IR 142 | — | IR 142 | — |
| `DisChgCurrLimit` | Two current limits, one byte each. Manufacturer debug data. | — | IR 143 | — | IR 143 | — |
| `LimitReason` | Two debug codes, one byte each. The values are undocumented. | — | **IR 144** | — | IR 144 | — |
| `StatusPre_SubStatus` | Two debug status bytes. The values are undocumented. | — | **IR 145** | — | IR 145 | — |
| `GenRelayCount` | A count of changes on the hardware input that follows the generator / smart-port relay. | — | — | — | IR 146 | — |
| `RelayGridReason` | Two debug codes, one byte each. The values aren't decoded. | — | — | — | IR 148 | — |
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
