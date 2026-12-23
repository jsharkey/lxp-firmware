# By register

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.

What each number holds on each model. ⚠️ marks a number that means different things; an unconfirmed name
doesn't count. 📏 marks the same field with another unit, scale or
codes on some model or firmware. A `—` isn't served.
`…` isn't in the data yet, so it can't be compared.

| reg | | 12000XP | 18kPV | 6000XP | XR 60 | GridBOSS |
|---|---|---|---|---|---|---|
| IR 0 |  | `State`, 1 , very high | `State`, 1 , high | `State`, 1 , high | `State`, 1 , medium | … |
| IR 1 |  | `Vpv1`, 0.1 V, very high | `Vpv1`, 0.1 V, very high | `Vpv1`, 0.1 V, very high | `Vpv1`, 0.1 V, medium | … |
| IR 2 |  | `Vpv2`, 0.1 V, very high | `Vpv2`, 0.1 V, very high | `Vpv2`, 0.1 V, very high | `Vpv2`, 0.1 V, medium | … |
| IR 3 |  | — | `Vpv3`, 0.1 V, very high | `Vpv3`, 0.1 V, low | `Vpv3`, 0.1 V, medium | … |
| IR 4 |  | `Vbat`, 0.1 V, very high | `Vbat`, 0.1 V, very high | `Vbat`, 0.1 V, very high | `Vbat`, 0.1 V, medium | … |
| IR 5 |  | b0-7 `SOC`, 1 %, very high<br>b8-15 `SOH`, 1 %, very high | b0-7 `SOC`, 1 %, very high<br>b8-15 `SOH`, 1 %, very high | b0-7 `SOC`, 1 %, very high<br>b8-15 `SOH`, 1 %, very high | b0-7 `SOC`, 1 %, medium<br>b8-15 `SOH`, 1 %, medium | … |
| IR 6 |  | `InternalFault`, raw, medium | `InternalFault`, raw, low | `InternalFault`, raw, medium | `InternalFault`, raw, low | … |
| IR 7 |  | `Ppv1`, 1 W, very high | `Ppv1`, 1 W, very high | `Ppv1`, 1 W, very high | `Ppv1`, 1 W, medium | … |
| IR 8 |  | `Ppv2`, 1 W, very high | `Ppv2`, 1 W, very high | `Ppv2`, 1 W, very high | `Ppv2`, 1 W, medium | … |
| IR 9 |  | — | `Ppv3`, 1 W, very high | — | `Ppv3`, 1 W, medium | … |
| IR 10 |  | `Pcharge`, 1 W, very high | `Pcharge`, 1 W, very high | `Pcharge`, 1 W, very high | `Pcharge`, 1 W, medium | … |
| IR 11 |  | `Pdischarge`, 1 W, very high | `Pdischarge`, 1 W, very high | `Pdischarge`, 1 W, very high | `Pdischarge`, 1 W, medium | … |
| IR 12 |  | `VacR`, 0.1 V, very high | `VacR`, 0.1 V, very high | `VacR`, 0.1 V, very high | `VacR`, 0.1 V, medium | … |
| IR 13 | ⚠️ | `GenVoltMirror`, 0.1 V, high | b0-7 `NoDisChgReason`, 1 , high | `GenVoltMirror`, 0.1 V, high | `NoDisChgReason`, low | … |
| IR 14 | ⚠️ | `StatusFlags`, bits, low | `GridOnOffCount`, 1 , high | `VacT` (unconfirmed), 1 , low | `GridOnOffCount`, 1 count, low | … |
| IR 15 |  | `Fac`, 0.01 Hz, very high | `Fac`, 0.01 Hz, very high | `Fac`, 0.01 Hz, very high | `Fac`, 0.01 Hz, medium | … |
| IR 16 |  | `Pinv`, 1 W, very high | `Pinv`, 1 W, very high | `Pinv`, 1 W, very high | `Pinv`, 1 W, medium | … |
| IR 17 |  | `Prec`, 1 W, very high | `Prec`, 1 W, very high | `Prec`, 1 W, very high | `Prec`, 1 W, medium | … |
| IR 18 |  | `IinvRMS`, 0.01 A, medium | `IinvRMS`, 0.01 A, low | `IinvRMS`, 0.01 A, medium | `IinvRMS`, 0.01 A, medium | … |
| IR 19 |  | `PF`, 0.001 , medium | `PF`, 0.001 , low | `PF`, 0.001 , low | `PF`, 0.001 , medium | … |
| IR 20 |  | `VepsR`, 0.1 V, very high | `VepsR`, 0.1 V, very high | `VepsR`, 0.1 V, very high | `VepsR`, 0.1 V, medium | … |
| IR 21 | ⚠️ | `RunTrace_NextStatus`, 1 , high | `ExitReason1`, 1 , high | `RunTrace_NextStatus`, 1 , high | `VepsS` (unconfirmed), low | … |
| IR 22 |  | `ExitReason2`, 1 , medium | `ExitReason2`, 1 , high | `VepsT` (unconfirmed), 1 , low | `ExitReason2`, low | … |
| IR 23 |  | `Feps`, 0.01 Hz, very high | `Feps`, 0.01 Hz, very high | `Feps`, 0.01 Hz, very high | `Feps`, 0.01 Hz, low name, medium unit | … |
| IR 24 |  | `Peps`, 1 W, very high | `Peps`, 1 W, very high | `Peps`, 1 W, very high | `Peps`, 1 W, medium | … |
| IR 25 |  | `Seps`, 1 VA, very high | `Seps`, 1 VA, very high | `Seps`, 1 VA, very high | `Seps`, 1 VA, low | … |
| IR 26 |  | `Ptogrid`, 1 W, low (user override) | `Ptogrid`, 1 W, very high | `Ptogrid`, 1 W, low (user override) | `Ptogrid`, 1 W, medium | … |
| IR 27 |  | `Ptouser`, 1 W, very high | `Ptouser`, 1 W, very high | `Ptouser`, 1 W, very high | `Ptouser`, 1 W, medium | … |
| IR 28 |  | `Epv1_day`, 0.1 kWh, very high | `Epv1_day`, 0.1 kWh, very high | `Epv1_day`, 0.1 kWh, very high | `Epv1_day`, 0.1 kWh, medium | … |
| IR 29 |  | `Epv2_day`, 0.1 kWh, very high | `Epv2_day`, 0.1 kWh, very high | `Epv2_day`, 0.1 kWh, very high | `Epv2_day`, 0.1 kWh, medium | … |
| IR 30 |  | — | `Epv3_day`, 0.1 kWh, very high | — | `Epv3_day`, 0.1 kWh, medium | … |
| IR 31 |  | `Einv_day`, 0.1 kWh, very high | `Einv_day`, 0.1 kWh, very high | `Einv_day`, 0.1 kWh, very high | `Einv_day`, 0.1 kWh, medium | … |
| IR 32 |  | `Erec_day`, 0.1 kWh, very high | `Erec_day`, 0.1 kWh, very high | `Erec_day`, 0.1 kWh, very high | `Erec_day`, 0.1 kWh, medium | … |
| IR 33 |  | `Echg_day`, 0.1 kWh, very high | `Echg_day`, 0.1 kWh, very high | `Echg_day`, 0.1 kWh, very high | `Echg_day`, 0.1 kWh, medium | … |
| IR 34 |  | `Edischg_day`, 0.1 kWh, very high | `Edischg_day`, 0.1 kWh, very high | `Edischg_day`, 0.1 kWh, very high | `Edischg_day`, 0.1 kWh, medium | … |
| IR 35 |  | `Eeps_day`, 0.1 kWh, very high | `Eeps_day`, 0.1 kWh, very high | `Eeps_day`, 0.1 kWh, very high | `Eeps_day`, 0.1 kWh, medium | … |
| IR 36 |  | `Etogrid_day`, 0.1 kWh, low (user override) | `Etogrid_day`, 0.1 kWh, very high | `Etogrid_day`, 0.1 kWh, low (user override) | `Etogrid_day`, 0.1 kWh, medium | … |
| IR 37 |  | `Etouser_day`, 0.1 kWh, very high | `Etouser_day`, 0.1 kWh, very high | `Etouser_day`, 0.1 kWh, very high | `Etouser_day`, 0.1 kWh, medium | … |
| IR 38 |  | `Vbus1`, 0.1 V, very high | `Vbus1`, 0.1 V, very high | `Vbus1`, 0.1 V, very high | `Vbus1`, 0.1 V, medium | … |
| IR 39 |  | `Vbus2`, 0.1 V, very high | `Vbus2`, 0.1 V, very high | `Vbus2`, 0.1 V, very high | `Vbus2`, 0.1 V, medium | … |
| IR 40 |  | `Epv1_all` low word, 0.1 kWh, very high | `Epv1_all` low word, 0.1 kWh, very high | `Epv1_all` low word, 0.1 kWh, very high | `Epv1_all` low word, 0.1 kWh, medium | … |
| IR 41 |  | `Epv1_all` high word, 0.1 kWh, very high | `Epv1_all` high word, 0.1 kWh, very high | `Epv1_all` high word, 0.1 kWh, very high | `Epv1_all` high word, 0.1 kWh, medium | … |
| IR 42 |  | `Epv2_all` low word, 0.1 kWh, very high | `Epv2_all` low word, 0.1 kWh, very high | `Epv2_all` low word, 0.1 kWh, very high | `Epv2_all` low word, 0.1 kWh, medium | … |
| IR 43 |  | `Epv2_all` high word, 0.1 kWh, very high | `Epv2_all` high word, 0.1 kWh, very high | `Epv2_all` high word, 0.1 kWh, very high | `Epv2_all` high word, 0.1 kWh, medium | … |
| IR 44 |  | — | `Epv3_all` low word, 0.1 kWh, very high | — | `Epv3_all` low word, 0.1 kWh, medium | … |
| IR 45 |  | — | `Epv3_all` high word, 0.1 kWh, very high | — | `Epv3_all` high word, 0.1 kWh, medium | … |
| IR 46 |  | `Einv_all` low word, 0.1 kWh, very high | `Einv_all` low word, 0.1 kWh, very high | `Einv_all` low word, 0.1 kWh, very high | `Einv_all` low word, 0.1 kWh, medium | … |
| IR 47 |  | `Einv_all` high word, 0.1 kWh, very high | `Einv_all` high word, 0.1 kWh, very high | `Einv_all` high word, 0.1 kWh, very high | `Einv_all` high word, 0.1 kWh, medium | … |
| IR 48 |  | `Erec_all` low word, 0.1 kWh, very high | `Erec_all` low word, 0.1 kWh, very high | `Erec_all` low word, 0.1 kWh, very high | `Erec_all` low word, 0.1 kWh, medium | … |
| IR 49 |  | `Erec_all` high word, 0.1 kWh, very high | `Erec_all` high word, 0.1 kWh, very high | `Erec_all` high word, 0.1 kWh, very high | `Erec_all` high word, 0.1 kWh, medium | … |
| IR 50 |  | `Echg_all` low word, 0.1 kWh, very high | `Echg_all` low word, 0.1 kWh, very high | `Echg_all` low word, 0.1 kWh, very high | `Echg_all` low word, 0.1 kWh, medium | … |
| IR 51 |  | `Echg_all` high word, 0.1 kWh, very high | `Echg_all` high word, 0.1 kWh, very high | `Echg_all` high word, 0.1 kWh, very high | `Echg_all` high word, 0.1 kWh, medium | … |
| IR 52 |  | `Edischg_all` low word, 0.1 kWh, very high | `Edischg_all` low word, 0.1 kWh, very high | `Edischg_all` low word, 0.1 kWh, very high | `Edischg_all` low word, 0.1 kWh, medium | … |
| IR 53 |  | `Edischg_all` high word, 0.1 kWh, very high | `Edischg_all` high word, 0.1 kWh, very high | `Edischg_all` high word, 0.1 kWh, very high | `Edischg_all` high word, 0.1 kWh, medium | … |
| IR 54 |  | `Eeps_all` low word, 0.1 kWh, very high | `Eeps_all` low word, 0.1 kWh, very high | `Eeps_all` low word, 0.1 kWh, very high | `Eeps_all` low word, 0.1 kWh, medium | … |
| IR 55 |  | `Eeps_all` high word, 0.1 kWh, very high | `Eeps_all` high word, 0.1 kWh, very high | `Eeps_all` high word, 0.1 kWh, very high | `Eeps_all` high word, 0.1 kWh, medium | … |
| IR 56 |  | `Etogrid_all` low word, 0.1 kWh, low (user override) | `Etogrid_all` low word, 0.1 kWh, very high | `Etogrid_all` low word, 0.1 kWh, low (user override) | `Etogrid_all` low word, 0.1 kWh, medium | … |
| IR 57 |  | `Etogrid_all` high word, 0.1 kWh, low (user override) | `Etogrid_all` high word, 0.1 kWh, very high | `Etogrid_all` high word, 0.1 kWh, low (user override) | `Etogrid_all` high word, 0.1 kWh, medium | … |
| IR 58 |  | `Etouser_all` low word, 0.1 kWh, very high | `Etouser_all` low word, 0.1 kWh, very high | `Etouser_all` low word, 0.1 kWh, very high | `Etouser_all` low word, 0.1 kWh, medium | … |
| IR 59 |  | `Etouser_all` high word, 0.1 kWh, very high | `Etouser_all` high word, 0.1 kWh, very high | `Etouser_all` high word, 0.1 kWh, very high | `Etouser_all` high word, 0.1 kWh, medium | … |
| IR 60 |  | `FaultCode` low word, bits, very high | `FaultCode` low word, bits, very high | `FaultCode` low word, bits, very high low word, high high word | `FaultCode` low word, bits, medium | … |
| IR 61 |  | `FaultCode` high word, bits, very high | `FaultCode` high word, bits, very high | `FaultCode` high word, bits, very high low word, high high word | `FaultCode` high word, bits, medium | … |
| IR 62 |  | `WarningCode` low word, bits, very high | `WarningCode` low word, bits, very high | `WarningCode` low word, bits, very high | `WarningCode` low word, bits, medium | … |
| IR 63 |  | `WarningCode` high word, bits, very high | `WarningCode` high word, bits, very high | `WarningCode` high word, bits, very high | `WarningCode` high word, bits, medium | … |
| IR 64 |  | — | `Tinner`, 1 °C, high | `Tinner`, 1 °C, medium | `Tinner`, 1 °C, low name, medium unit | … |
| IR 65 |  | `Tradiator1`, 1 °C, very high | `Tradiator1`, 1 °C, high | `Tradiator1`, 1 °C, very high | `Tradiator1`, 1 °C, low name, medium unit | … |
| IR 66 |  | `Tradiator2`, 1 °C, very high | `Tradiator2`, 1 °C, high | `Tradiator2`, 1 °C, very high | `Tradiator2`, 1 °C, low | … |
| IR 67 | ⚠️ | — | `OcpCount`, 1 , high | `Tbat`, 1 °C, medium | `OcpCount`, 1 count, low | … |
| IR 68 |  | `Uart4Status`, low | `Uart4Status` (unconfirmed), low | `Uart4Status` (unconfirmed), low | `Uart4Status` (unconfirmed), low | … |
| IR 69 |  | `RunningTime` low word, 1 s, medium | `RunningTime` low word, 1 s, low | `RunningTime` low word, 1 s, medium | `RunningTime` low word, 1 s, low | … |
| IR 70 |  | `RunningTime` high word, 1 s, medium | `RunningTime` high word, 1 s, low | `RunningTime` high word, 1 s, medium | `RunningTime` high word, 1 s, low | … |
| IR 71 |  | b0-3 `AutoTestStart`, 1 , medium<br>b4-7 `ubAutoTestStatus`, 1 , low<br>b8-11 `ubAutoTestStep`, 1 , low | b0-3 `AutoTestStart`, 1 , low<br>b4-7 `ubAutoTestStatus`, 1 , low<br>b8-11 `ubAutoTestStep`, 1 , low | b0-3 `AutoTestStart`, 1 , low<br>b4-7 `ubAutoTestStatus`, 1 , low<br>b8-11 `ubAutoTestStep`, 1 , low | b0-3 `AutoTestStart`, 1 , low<br>b4-7 `ubAutoTestStatus`, 1 , low<br>b8-11 `ubAutoTestStep`, 1 , low | … |
| IR 72 |  | `wAutoTestLimit`, 0.1 V / 0.01 Hz (by step), low | `wAutoTestLimit`, 0.1 V / 0.01 Hz (by step), low | `wAutoTestLimit`, 0.1 V / 0.01 Hz (by step), low | `wAutoTestLimit`, 0.1 V / 0.01 Hz (by step), low | … |
| IR 73 | 📏 | `uwAutoTestDefaultTime`, 1 ms, low | `uwAutoTestDefaultTime`, 0.01 s, low | `uwAutoTestDefaultTime`, 1 ms, low | `uwAutoTestDefaultTime`, 1 ms, low | … |
| IR 74 |  | `uwAutoTestTripValue`, 0.1 V / 0.01 Hz (by step), low | `uwAutoTestTripValue`, 0.1 V / 0.01 Hz (by step), low | `uwAutoTestTripValue`, 0.1 V / 0.01 Hz (by step), low | `uwAutoTestTripValue`, 0.1 V / 0.01 Hz (by step), low | … |
| IR 75 |  | `uwAutoTestTripTime`, 1 ms, low | `uwAutoTestTripTime`, 1 ms, low | `uwAutoTestTripTime`, 1 ms, low | `uwAutoTestTripTime`, 1 ms, low | … |
| IR 76 |  | `StatusBits76`, low | `StatusBits76` (unconfirmed), low | `StatusBits76` (unconfirmed), low | `StatusBits76` (unconfirmed), low | … |
| IR 77 | ⚠️ | b0 `ACInputType`, 1 , high<br>b1 `ACCoupleFlow`, medium<br>b2 `ACCoupleActive`, high<br>b3 `SmartLoadFlow`, low<br>b4 `SmartLoadActive`, high (user override, provisional)<br>b5 `StatusBit77_5`, low<br>b6-15 `StatusBits77_6`, bits, low | b0 `ACInputType`, 1 , medium<br>b1 `ACCoupleFlow`, low<br>b2 `ACCoupleActive`, high<br>b3 `SmartLoadFlow` (unconfirmed), low<br>b4 `SmartLoadActive` (unconfirmed), low<br>b5 `StatusBit77_5` (unconfirmed), low<br>b6-15 `StatusBits77_6`, bits, low | b0 `ACInputType`, 1 , high<br>b1 `ACCoupleFlow`, low<br>b2 `ACCoupleActive`, high<br>b3 `SmartLoadFlow`, low<br>b4 `SmartLoadActive`, high (user override, provisional)<br>b5 `StatusBit77_5`, low<br>b6-15 `StatusBits77_6`, bits, low | b0 `ACInputType`, 1 , medium<br>b1 `ACCoupleFlow` (unconfirmed), low<br>b2 `ACCoupleActive` (unconfirmed), low<br>b3 `SmartLoadFlow` (unconfirmed), low<br>b4 `SmartLoadActive` (unconfirmed), low<br>b5 `StatusBit77_5` (unconfirmed), low<br>b6-15 `StatusBits77_6`, bits, low | … |
| IR 78 |  | — | `Word78`, low | — | `Word78`, low | … |
| IR 79 |  | `BatPackGroups`, 1 , low | `BatPackGroups` (unconfirmed), 1 , low | `BatPackGroups` (unconfirmed), 1 , low | `BatPackGroups` (unconfirmed), 1 , low | … |
| IR 80 |  | `BatTypeEcho`, low | `BatTypeEcho` (unconfirmed), low | `BatTypeEcho` (unconfirmed), low | `BatTypeEcho` (unconfirmed), low | … |
| IR 81 |  | `MaxChgCurr`, 0.1 A, very high | `MaxChgCurr`, 0.1 A, very high | `MaxChgCurr`, 0.1 A, very high | `MaxChgCurr`, 0.1 A, medium | … |
| IR 82 |  | `MaxDischgCurr`, 0.1 A, high | `MaxDischgCurr`, 0.1 A, very high | `MaxDischgCurr`, 0.1 A, high | `MaxDischgCurr`, 0.1 A, medium | … |
| IR 83 |  | `ChargeVoltRef`, 0.1 V, very high | `ChargeVoltRef`, 0.1 V, very high | `ChargeVoltRef`, 0.1 V, very high | `ChargeVoltRef`, 0.1 V, medium | … |
| IR 84 |  | `DischgCutVolt`, 0.1 V, very high | `DischgCutVolt`, 0.1 V, very high | `DischgCutVolt`, 0.1 V, very high | `DischgCutVolt`, 0.1 V, medium | … |
| IR 85 |  | `BatStatus0_BMS`, 1 , low | — | `BatStatus0_BMS`, 1 , low | `BatStatus0_BMS`, 1 , low | … |
| IR 86 |  | `BatStatus1_BMS`, 1 , low | — | `BatStatus1_BMS`, 1 , low | `BatStatus1_BMS`, 1 , low | … |
| IR 87 |  | `BatStatus2_BMS`, bits, medium | — | `BatStatus2_BMS`, bits, medium | `BatStatus2_BMS`, bits, low | … |
| IR 88 |  | `BatStatus3_BMS`, bits, medium | — | `BatStatus3_BMS`, bits, low | `BatStatus3_BMS`, bits, low | … |
| IR 89 |  | `BatStatus4_BMS`, bits, medium | — | `BatStatus4_BMS`, bits, low | `BatStatus4_BMS`, bits, low | … |
| IR 90 | ⚠️ | `SafetyWord1` high word, 1 , low | — | `BatStatus5_BMS` (unconfirmed), 1 , low | `BatStatus5_BMS`, 1 , low | … |
| IR 91 | ⚠️ | `SafetyWord1` low word, 1 , low | — | `BatStatus6_BMS` (unconfirmed), 1 , low | `BatStatus6_BMS`, 1 , low | … |
| IR 92 | ⚠️ | `SafetyWord2` high word, 1 , low | — | `BatStatus7_BMS` (unconfirmed), 1 , low | `BatStatus7_BMS`, 1 , low | … |
| IR 93 | ⚠️ | `SafetyWord2` low word, 1 , low | — | `BatStatus8_BMS` (unconfirmed), 1 , low | `BatStatus8_BMS`, 1 , low | … |
| IR 94 | ⚠️ | `SafetyWord3`, 1 , low | — | `BatStatus9_BMS` (unconfirmed), 1 , low | `BatStatus9_BMS`, 1 , low | … |
| IR 95 |  | `BatStatus_INV`, bits, high | — | `BatStatus_INV`, bits, low | `BatStatus_INV`, bits, low | … |
| IR 96 |  | `BatParallelNum`, 1 count, medium | `BatParallelNum`, 1 count, low | `BatParallelNum`, 1 count, medium | `BatParallelNum`, 1 count, medium | … |
| IR 97 |  | `BatCapacity`, 1 Ah, very high | `BatCapacity`, 1 Ah, very high | `BatCapacity`, 1 Ah, very high | `BatCapacity`, 1 Ah, medium name, low unit | … |
| IR 98 |  | `BatCurrent_BMS`, 0.1 A, high | `BatCurrent_BMS`, 0.1 A, very high | `BatCurrent_BMS`, 0.1 A, high | `BatCurrent_BMS`, 0.1 A, medium | … |
| IR 99 |  | `FaultCode_BMS`, bits, high | `FaultCode_BMS`, bits, very high | `FaultCode_BMS`, bits, high | `FaultCode_BMS`, bits, medium | … |
| IR 100 |  | `WarningCode_BMS`, bits, high | `WarningCode_BMS`, bits, very high | `WarningCode_BMS`, bits, high | `WarningCode_BMS`, bits, medium | … |
| IR 101 |  | `MaxCellVolt_BMS`, 0.001 V, very high | `MaxCellVolt_BMS`, 0.001 V, very high | `MaxCellVolt_BMS`, 0.001 V, very high | `MaxCellVolt_BMS`, 0.001 V, medium | … |
| IR 102 |  | `MinCellVolt_BMS`, 0.001 V, very high | `MinCellVolt_BMS`, 0.001 V, very high | `MinCellVolt_BMS`, 0.001 V, very high | `MinCellVolt_BMS`, 0.001 V, medium | … |
| IR 103 |  | `MaxCellTemp_BMS`, 0.1 °C, very high | `MaxCellTemp_BMS`, 0.1 °C, very high | `MaxCellTemp_BMS`, 0.1 °C, very high | `MaxCellTemp_BMS`, 0.1 °C, medium | … |
| IR 104 |  | `MinCellTemp_BMS`, 0.1 °C, very high | `MinCellTemp_BMS`, 0.1 °C, very high | `MinCellTemp_BMS`, 0.1 °C, very high | `MinCellTemp_BMS`, 0.1 °C, medium | … |
| IR 105 |  | `DspWord105`, low | `BMSFWUpdateState` (unconfirmed), low | `DspWord105`, low | `BMSFWUpdateState` (unconfirmed), low | … |
| IR 106 |  | `CycleCnt_BMS`, 1 count, very high | `CycleCnt_BMS`, 1 count, very high | `CycleCnt_BMS`, 1 count, very high | `CycleCnt_BMS`, 1 count, low | … |
| IR 107 |  | `BatVoltSample_INV`, 0.1 V, very high | `BatVoltSample_INV`, 0.1 V, very high | `BatVoltSample_INV`, 0.1 V, very high | `BatVoltSample_INV`, 0.1 V, medium | … |
| IR 108 |  | — | `T1`, 0.1 °C, high | — | `T1`, 0.1 °C, low name, medium unit | … |
| IR 109 |  | — | — | — | — | … |
| IR 110 |  | — | — | — | — | … |
| IR 111 |  | — | — | — | — | … |
| IR 112 |  | — | — | — | — | … |
| IR 113 | 📏 | b0-1 `MasterOrSlave`, 1 , conflict<br>b2-3 `SingleOrThreePhase`, 1 , high<br>b8-15 `ParallelNum`, 1 count, very high | b0-1 `MasterOrSlave`, 1 , very high<br>b2-3 `SingleOrThreePhase`, 1 , very high<br>b8-15 `ParallelNum`, 1 count, very high | b0-1 `MasterOrSlave`, 1 , medium<br>b2-3 `SingleOrThreePhase`, 1 , high<br>b8-15 `ParallelNum`, 1 count, very high | b0-1 `MasterOrSlave`, 1 , low<br>b2-3 `SingleOrThreePhase`, 1 , low<br>b8-15 `ParallelNum`, 1 count, low | … |
| IR 114 |  | — | `Pload_home`, 1 W, high | — | `Pload_home`, 1 W, low | … |
| IR 115 |  | `SerialNumber` word 1 of 5, ASCII, high | `SerialNumber` word 1 of 5, ASCII, high | `SerialNumber` word 1 of 5, ASCII, high | `SerialNumber` word 1 of 5, ASCII, low | … |
| IR 116 |  | `SerialNumber` word 2 of 5, ASCII, high | `SerialNumber` word 2 of 5, ASCII, high | `SerialNumber` word 2 of 5, ASCII, high | `SerialNumber` word 2 of 5, ASCII, low | … |
| IR 117 |  | `SerialNumber` word 3 of 5, ASCII, high | `SerialNumber` word 3 of 5, ASCII, high | `SerialNumber` word 3 of 5, ASCII, high | `SerialNumber` word 3 of 5, ASCII, low | … |
| IR 118 |  | `SerialNumber` word 4 of 5, ASCII, high | `SerialNumber` word 4 of 5, ASCII, high | `SerialNumber` word 4 of 5, ASCII, high | `SerialNumber` word 4 of 5, ASCII, low | … |
| IR 119 |  | `SerialNumber` word 5 of 5, ASCII, high | `SerialNumber` word 5 of 5, ASCII, high | `SerialNumber` word 5 of 5, ASCII, high | `SerialNumber` word 5 of 5, ASCII, low | … |
| IR 120 |  | `VBusP`, 0.1 V, very high | `VBusP`, 0.1 V, very high | `VBusP`, 0.1 V, very high | `VBusP`, 0.1 V, low name, medium unit | … |
| IR 121 |  | `GenVolt`, 0.1 V, very high | `GenVolt`, 0.1 V, very high | `GenVolt`, 0.1 V, very high | `GenVolt`, 0.1 V, low name, medium unit | always 0 |
| IR 122 | ⚠️ | `GenFreq`, 0.01 Hz, very high | `GenFreq`, 0.01 Hz, very high | `GenFreq`, 0.01 Hz, very high | `GenFreq`, 0.01 Hz, low | `FaultCode` low word, bits, medium |
| IR 123 | ⚠️ | `UptimeSeconds`, 1 s, medium | `GenPower`, 1 W, high (user override) | `GenPower` (unconfirmed), low | `GenPower`, 1 W, medium | `FaultCode` high word, bits, medium |
| IR 124 | ⚠️ | `StatusBytes`, bits, low | `Egen_day`, 0.1 kWh, high | `Egen_day` (unconfirmed), low | `Egen_day`, 0.1 kWh, medium | `WarningCode` low word, bits, medium |
| IR 125 | ⚠️ | `ArmFlags` low word, bits, low | `Egen_all` low word, 0.1 kWh, high | `ArmFlags` low word, bits, low | `Egen_all` low word, 0.1 kWh, medium | `WarningCode` high word, bits, medium |
| IR 126 | ⚠️ | `ArmFlags` high word, bits, low<br>b8 `ACFirstActive`, high (user override) | `Egen_all` high word, 0.1 kWh, high | `ArmFlags` high word, bits, low<br>b8 `ACFirstActive`, high (user override) | `Egen_all` high word, 0.1 kWh, medium | `ACSource`, code, medium |
| IR 127 |  | `EPSVoltL1N`, 0.1 V, very high | `EPSVoltL1N`, 0.1 V, very high | `EPSVoltL1N`, 0.1 V, very high | `EPSVoltL1N`, 0.1 V, medium | … |
| IR 128 |  | `EPSVoltL2N`, 0.1 V, very high | `EPSVoltL2N`, 0.1 V, very high | `EPSVoltL2N`, 0.1 V, very high | `EPSVoltL2N`, 0.1 V, medium | … |
| IR 129 |  | `Peps_L1N`, 1 W, very high | `Peps_L1N`, 1 W, very high | `Peps_L1N`, 1 W, very high | `Peps_L1N`, 1 W, medium | … |
| IR 130 |  | `Peps_L2N`, 1 W, very high | `Peps_L2N`, 1 W, very high | `Peps_L2N`, 1 W, very high | `Peps_L2N`, 1 W, medium | … |
| IR 131 |  | `Seps_L1N`, 1 VA, very high | `Seps_L1N`, 1 VA, very high | `Seps_L1N`, 1 VA, very high | `Seps_L1N`, 1 VA, low | … |
| IR 132 |  | `Seps_L2N`, 1 VA, very high | `Seps_L2N`, 1 VA, very high | `Seps_L2N`, 1 VA, very high | `Seps_L2N`, 1 VA, low | … |
| IR 133 |  | `EepsL1N_day`, 0.1 kWh, very high | `EepsL1N_day`, 0.1 kWh, very high | `EepsL1N_day`, 0.1 kWh, very high | `EepsL1N_day`, 0.1 kWh, low name, medium unit | … |
| IR 134 |  | `EepsL2N_day`, 0.1 kWh, very high | `EepsL2N_day`, 0.1 kWh, very high | `EepsL2N_day`, 0.1 kWh, very high | `EepsL2N_day`, 0.1 kWh, low name, medium unit | … |
| IR 135 |  | `EepsL1N_all` low word, 0.1 kWh, very high | `EepsL1N_all` low word, 0.1 kWh, very high | `EepsL1N_all` low word, 0.1 kWh, very high | `EepsL1N_all` low word, 0.1 kWh, low name, medium unit | … |
| IR 136 |  | `EepsL1N_all` high word, 0.1 kWh, very high | `EepsL1N_all` high word, 0.1 kWh, very high | `EepsL1N_all` high word, 0.1 kWh, very high | `EepsL1N_all` high word, 0.1 kWh, low name, medium unit | … |
| IR 137 |  | `EepsL2N_all` low word, 0.1 kWh, very high | `EepsL2N_all` low word, 0.1 kWh, very high | `EepsL2N_all` low word, 0.1 kWh, very high | `EepsL2N_all` low word, 0.1 kWh, low name, medium unit | … |
| IR 138 |  | `EepsL2N_all` high word, 0.1 kWh, very high | `EepsL2N_all` high word, 0.1 kWh, very high | `EepsL2N_all` high word, 0.1 kWh, very high | `EepsL2N_all` high word, 0.1 kWh, low name, medium unit | … |
| IR 139 |  | — | `ReactivePower` (unconfirmed), low | — | `ReactivePower`, 1 var, low | … |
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
