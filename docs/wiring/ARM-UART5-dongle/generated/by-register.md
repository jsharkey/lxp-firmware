# By register

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.

What each number holds on each model. ⚠️ marks a number that means different things; an unconfirmed name
doesn't count. 📏 marks the same field with another unit, scale or
codes on some model or firmware. A `—` isn't served.

| reg | | 12000XP | 18kPV | 6000XP | XR 60 | GridBOSS |
|---|---|---|---|---|---|---|
| IR 121 |  | `GenVolt`, 0.1 V, very high | `GenVolt`, 0.1 V, very high | `GenVolt`, 0.1 V, very high | `GenVolt`, 0.1 V, low name, medium unit | always 0 |
| IR 122 | ⚠️ | `GenFreq`, 0.01 Hz, very high | `GenFreq`, 0.01 Hz, very high | `GenFreq`, 0.01 Hz, very high | `GenFreq`, 0.01 Hz, low | `FaultCode` low word, bits, medium |
| IR 123 | ⚠️ | `UptimeSeconds`, 1 s, medium | `GenPower`, 1 W, high (user override) | `GenPower` (unconfirmed), low | `GenPower`, 1 W, medium | `FaultCode` high word, bits, medium |
| IR 124 | ⚠️ | `StatusBytes`, bitfield, low | `Egen_day`, 0.1 kWh, high | `Egen_day` (unconfirmed), low | `Egen_day`, 0.1 kWh, medium | `WarningCode` low word, bits, medium |
| IR 125 | ⚠️ | `ArmFlags` low word, bitfield, low | `Egen_all` low word, 0.1 kWh, high | `ArmFlags` low word, bitfield, low | `Egen_all` low word, 0.1 kWh, medium | `WarningCode` high word, bits, medium |
| IR 126 | ⚠️ | `ArmFlags` high word, bitfield, low<br>b8 `ACFirstActive`, high (user override) | `Egen_all` high word, 0.1 kWh, high | `ArmFlags` high word, bitfield, low<br>b8 `ACFirstActive`, high (user override) | `Egen_all` high word, 0.1 kWh, medium | `ACSource`, code, medium |
| IR 140 | ⚠️ | `AFCI_CurrCH1`, 1 mA, medium | `VgridL1N`, 0.1 V, high | `AFCI_CurrCH1`, 1 mA, medium | `VgridL1N`, 0.1 V, low name, medium unit | — |
| IR 141 | ⚠️ | `AFCI_CurrCH2`, 1 mA, medium | `VgridL2N`, 0.1 V, high | `AFCI_CurrCH2`, 1 mA, medium | `VgridL2N`, 0.1 V, low name, medium unit | — |
| IR 142 | ⚠️ | `AFCI_CurrCH3`, 1 mA, medium | `InvRecCurrLimit`, 1 A, high name, medium unit | `AFCI_CurrCH3`, 1 mA, medium | `InvRecCurrLimit`, 1 A, low | — |
| IR 143 | ⚠️ | `AFCI_CurrCH4`, 1 mA, medium | `DisChgCurrLimit`, 1 A, high name, medium unit | `AFCI_CurrCH4`, 1 mA, medium | `DisChgCurrLimit`, 1 A, low | — |
| IR 144 | ⚠️ | b0-3 `AFCIFlag_ArcAlarm`, high<br>b4-7 `AFCIFlag_SelfTestResult`, low | `LimitReason`, high | b0-3 `AFCIFlag_ArcAlarm`, high<br>b4-7 `AFCIFlag_SelfTestResult`, low | `LimitReason`, low | — |
| IR 145 | ⚠️ | `AFCI_ArcCH1`, raw, medium | `StatusPre_SubStatus`, raw, high | `AFCI_ArcCH1`, raw, medium | `StatusPre_SubStatus`, low | — |
| IR 146 | ⚠️ | `AFCI_ArcCH2`, raw, medium | `AFCI_ArcCH2` (unconfirmed), raw, low | `AFCI_ArcCH2`, raw, medium | `GenRelayCount`, 1 count, low | — |
| IR 147 |  | `AFCI_ArcCH3`, raw, medium | `AFCI_ArcCH3` (unconfirmed), raw, low | `AFCI_ArcCH3`, raw, medium | `AFCI_ArcCH3` (unconfirmed), raw, low | — |
| IR 148 | ⚠️ | `AFCI_ArcCH4`, raw, medium | `AFCI_ArcCH4` (unconfirmed), raw, low | `AFCI_ArcCH4`, raw, medium | `RelayGridReason`, low | — |
| IR 149 |  | `AFCI_MaxArcCH1`, raw, medium | `AFCI_MaxArcCH1` (unconfirmed), raw, low | `AFCI_MaxArcCH1`, raw, medium | `AFCI_MaxArcCH1` (unconfirmed), raw, low | — |
| IR 150 |  | `AFCI_MaxArcCH2`, raw, medium | `AFCI_MaxArcCH2` (unconfirmed), raw, low | `AFCI_MaxArcCH2`, raw, medium | `AFCI_MaxArcCH2` (unconfirmed), raw, low | — |
| IR 151 | ⚠️ | `AFCI_MaxArcCH3`, raw, medium | `AFCI_MaxArcCH3` (unconfirmed), raw, low | `AFCI_MaxArcCH3`, raw, medium | `ParallelStartReason`, low | — |
| IR 152 |  | `AFCI_MaxArcCH4`, raw, medium | `AFCI_MaxArcCH4` (unconfirmed), raw, low | `AFCI_MaxArcCH4`, raw, medium | `AFCI_MaxArcCH4` (unconfirmed), raw, low | — |
| IR 193 |  | `VgridL1N`, 0.1 V, high | — | `VgridL1N`, 0.1 V, high | — | — |
| IR 194 |  | `VgridL2N`, 0.1 V, high | — | `VgridL2N`, 0.1 V, high | — | — |
| HR 103 | 📏 | `MaxBackFlow`, 1 %, low (user override) | `MaxBackFlow`, 0.1 kW, very high | `MaxBackFlow`, low (user override) | `MaxBackFlow`, 0.1 kW, medium | `MaxBackFlow`, n/a (inherited) |
| HR 120 | ⚠️ | b0 `stSysEnable_HalfHourACChrStartEn`, n/a (unused)<br>b1-3 `stSysEnable_ACChargeType`, very high<br>b4-5 `stSysEnable_DischgCtrlType`, very high<br>b6 `stSysEnable_OnGridEODType`, low<br>b7 `stSysEnable_GenChargeType`, very high | b0 `stSysEnable_HalfHourACChrStartEn`, low<br>b1-3 `ACChargeWaitForStart`, high<br>b4-5 `stSysEnable_DischgCtrlType`, low<br>b6 `stSysEnable_OnGridEODType`, low<br>b7 `stSysEnable_GenChargeType`, low | b0 `stSysEnable_HalfHourACChrStartEn`, low<br>b1-3 `stSysEnable_ACChargeType`, very high<br>b4-5 `stSysEnable_DischgCtrlType`, very high<br>b6 `stSysEnable_OnGridEODType`, low<br>b7 `stSysEnable_GenChargeType`, very high | b0 `stSysEnable_HalfHourACChrStartEn`, low<br>b1-3 `stSysEnable_ACChargeType`, medium<br>b4-5 `stSysEnable_DischgCtrlType`, low<br>b6 `stSysEnable_OnGridEODType`, low<br>b7 `stSysEnable_GenChargeType`, low | b0 `stSysEnable_HalfHourACChrStartEn`, n/a (inherited)<br>b1-3 `stSysEnable_ACChargeType`, n/a (inherited)<br>b4-5 `stSysEnable_DischgCtrlType`, n/a (inherited)<br>b6 `stSysEnable_OnGridEODType`, n/a (inherited)<br>b7 `stSysEnable_GenChargeType`, n/a (inherited) |
| HR 176 | 📏 | `MaxGridInputPower`, 0.1 kW, high | `MaxGridInputPower`, kW, high name, medium unit | `MaxGridInputPower`, 0.1 kW, high | `MaxGridInputPower`, 0.1 kW, medium | `MaxGridInputPower`, n/a (inherited) |
