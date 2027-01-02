# By register

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.

What each number holds on each model. ⚠️ marks a number that means different things; an unconfirmed name
doesn't count. 📏 marks the same field with another unit, scale or
codes on some model or firmware. A `—` isn't served.
`…` isn't in our docs on that model, so it can't be compared. `400+6k x20` is a block of 6 registers, 20 times.

⚠️ Some numbers depend on the firmware. The table has the newest one's:

- **GridBOSS, HR 9 high byte 0x13:** IR 555-593 is at IR 556-594; IR 595-598 is at IR 596-599; IR 599 isn't served.
- **GridBOSS, HR 9 high byte 0x11:** IR 567-583 is at IR 132-148; IR 585-593 is at IR 152-160; IR 595-599 is at IR 162-166; IR 500-519, 555-566 isn't served. Reads from IR 500 up are answered with leftover data. IR 144 also holds IR 584, IR 149-150 hold IR 555-556 (0 in later versions), and IR 151 has over-current trip bits that later versions don't have.

| reg | | 12000XP | 18kPV | 6000XP | XR 60 | GridBOSS |
|---|---|---|---|---|---|---|
| IR 0 |  | `State`, 1 , very high | `State`, 1 , high | `State`, 1 , high | `State`, 1 , high | always 0 |
| IR 1 | ⚠️ | `Vpv1`, 0.1 V, very high | `Vpv1`, 0.1 V, very high | `Vpv1`, 0.1 V, very high | `Vpv1`, 0.1 V, high | `Vgrid`, 0.1 V, high |
| IR 2 | ⚠️ | `Vpv2`, 0.1 V, very high | `Vpv2`, 0.1 V, very high | `Vpv2`, 0.1 V, very high | `Vpv2`, 0.1 V, high | `Vups`, 0.1 V, high |
| IR 3 | ⚠️ | — | `Vpv3`, 0.1 V, very high | `VbusPvController`, 0.1 V, low | `Vpv3`, 0.1 V, high | `GenVolt`, 0.1 V, high |
| IR 4 | ⚠️ | `Vbat`, 0.1 V, very high | `Vbat`, 0.1 V, very high | `Vbat`, 0.1 V, very high | `Vbat`, 0.1 V, high | `Vgrid_L1`, 0.1 V, high |
| IR 5 | ⚠️ | b0-7 `SOC`, 1 %, very high<br>b8-15 `SOH`, 1 %, very high | b0-7 `SOC`, 1 %, very high<br>b8-15 `SOH`, 1 %, very high | b0-7 `SOC`, 1 %, very high<br>b8-15 `SOH`, 1 %, very high | b0-7 `SOC`, 1 %, high<br>b8-15 `SOH`, 1 %, high | `Vgrid_L2`, 0.1 V, high |
| IR 6 | ⚠️ | `InternalFault`, raw, medium | b0-7 `InternalFault`, bits, medium<br>b8-15 `RunTrace`, 1 , high | `InternalFault`, raw, medium | `InternalFault`, raw, low | `Vups_L1`, 0.1 V, high |
| IR 7 | ⚠️ | `Ppv1`, 1 W, very high | `Ppv1`, 1 W, very high | `Ppv1`, 1 W, very high | `Ppv1`, 1 W, high | `Vups_L2`, 0.1 V, high |
| IR 8 | ⚠️ | `Ppv2`, 1 W, very high | `Ppv2`, 1 W, very high | `Ppv2`, 1 W, very high | `Ppv2`, 1 W, high | `Vgen_L1`, 0.1 V, high |
| IR 9 | ⚠️ | — | `Ppv3`, 1 W, very high | — | `Ppv3`, 1 W, high | `Vgen_L2`, 0.1 V, high |
| IR 10 | ⚠️ | `Pcharge`, 1 W, very high | `Pcharge`, 1 W, very high | `Pcharge`, 1 W, very high | `Pcharge`, 1 W, high | `Igrid_L1`, 0.1 A, high |
| IR 11 | ⚠️ | `Pdischarge`, 1 W, very high | `Pdischarge`, 1 W, very high | `Pdischarge`, 1 W, very high | `Pdischarge`, 1 W, high | `Igrid_L2`, 0.1 A, high |
| IR 12 | ⚠️ | `VacR`, 0.1 V, very high | `VacR`, 0.1 V, very high | `VacR`, 0.1 V, very high | `VacR`, 0.1 V, high | `Iload_L1`, 0.1 A, high |
| IR 13 | ⚠️ | `GenVoltMirror`, 0.1 V, high | b0-7 `NoDisChgReason`, 1 , high | `GenVoltMirror`, 0.1 V, high | `NoDisChgReason`, low | `Iload_L2`, 0.1 A, high |
| IR 14 | ⚠️ | `StatusFlags`, bits, medium | `GridOnOffCount`, 1 , high | `StatusFlags`, bits, medium | `GridOnOffCount`, 1 count, low | `Igen_L1`, 0.1 A, high |
| IR 15 | ⚠️ | `Fac`, 0.01 Hz, very high | `Fac`, 0.01 Hz, very high | `Fac`, 0.01 Hz, very high | `Fac`, 0.01 Hz, high | `Igen_L2`, 0.1 A, high |
| IR 16 | ⚠️ | `Pinv`, 1 W, very high | `Pinv`, 1 W, very high | `Pinv`, 1 W, very high | `Pinv`, 1 W, high | `Iups_L1`, 0.1 A, high |
| IR 17 | ⚠️ | `Prec`, 1 W, very high | `Prec`, 1 W, very high | `Prec`, 1 W, very high | `Prec`, 1 W, high | `Iups_L2`, 0.1 A, high |
| IR 18 | ⚠️ | `IinvRMS`, 0.01 A, medium | `IinvRMS`, 0.01 A, medium | `IinvRMS`, 0.01 A, medium | `IinvRMS`, 0.01 A, medium | `Iport1_L1`, 0.1 A, high |
| IR 19 | ⚠️ | `PF`, 0.001 , high name, low scale | `PF`, 0.001 , low | always 0 | `PF`, 0.001 , high | `Iport1_L2`, 0.1 A, high |
| IR 20 | ⚠️ | `VepsR`, 0.1 V, very high | `VepsR`, 0.1 V, very high | `VepsR`, 0.1 V, very high | `VepsR`, 0.1 V, high | `Iport2_L1`, 0.1 A, high |
| IR 21 | ⚠️ | `RunTrace_NextStatus`, 1 , high | `ExitReason1`, 1 , high | `RunTrace_NextStatus`, 1 , high | `ExitReason1`, low | `Iport2_L2`, 0.1 A, high |
| IR 22 | ⚠️ | `ExitReason2`, 1 , medium | `ExitReason2`, 1 , high | `ExitReason2`, 1 , low | `ExitReason2`, low | `Iport3_L1`, 0.1 A, high |
| IR 23 | ⚠️ | `Feps`, 0.01 Hz, very high | `Feps`, 0.01 Hz, very high | `Feps`, 0.01 Hz, very high | `Feps`, 0.01 Hz, high | `Iport3_L2`, 0.1 A, high |
| IR 24 | ⚠️ | `Peps`, 1 W, very high | `Peps`, 1 W, very high | `Peps`, 1 W, very high | `Peps`, 1 W, high | `Iport4_L1`, 0.1 A, high |
| IR 25 | ⚠️ | `Seps`, 1 VA, very high | `Seps`, 1 VA, very high | `Seps`, 1 VA, very high | `Seps`, 1 VA, high | `Iport4_L2`, 0.1 A, high |
| IR 26 | ⚠️ | `Ptogrid`, 1 W, low (user override) | `Ptogrid`, 1 W, very high | `Ptogrid`, 1 W, low (user override) | `Ptogrid`, 1 W, high | `Pgrid_L1`, 1 W, high |
| IR 27 | ⚠️ | `Ptouser`, 1 W, very high | `Ptouser`, 1 W, very high | `Ptouser`, 1 W, very high | `Ptouser`, 1 W, high | `Pgrid_L2`, 1 W, high |
| IR 28 | ⚠️ | `Epv1_day`, 0.1 kWh, very high | `Epv1_day`, 0.1 kWh, very high | `Epv1_day`, 0.1 kWh, very high | `Epv1_day`, 0.1 kWh, high | `Pload_L1`, 1 W, high |
| IR 29 | ⚠️ | `Epv2_day`, 0.1 kWh, very high | `Epv2_day`, 0.1 kWh, very high | `Epv2_day`, 0.1 kWh, very high | `Epv2_day`, 0.1 kWh, high | `Pload_L2`, 1 W, high |
| IR 30 | ⚠️ | — | `Epv3_day`, 0.1 kWh, very high | — | `Epv3_day`, 0.1 kWh, high | `Pgen_L1`, 1 W, high |
| IR 31 | ⚠️ | `Einv_day`, 0.1 kWh, very high | `Einv_day`, 0.1 kWh, very high | `Einv_day`, 0.1 kWh, very high | `Einv_day`, 0.1 kWh, high | `Pgen_L2`, 1 W, high |
| IR 32 | ⚠️ | `Erec_day`, 0.1 kWh, very high | `Erec_day`, 0.1 kWh, very high | `Erec_day`, 0.1 kWh, very high | `Erec_day`, 0.1 kWh, high | `Pups_L1`, 1 W, high |
| IR 33 | ⚠️ | `Echg_day`, 0.1 kWh, very high | `Echg_day`, 0.1 kWh, very high | `Echg_day`, 0.1 kWh, very high | `Echg_day`, 0.1 kWh, high | `Pups_L2`, 1 W, high |
| IR 34 | ⚠️ | `Edischg_day`, 0.1 kWh, very high | `Edischg_day`, 0.1 kWh, very high | `Edischg_day`, 0.1 kWh, very high | `Edischg_day`, 0.1 kWh, high | `Pport1_L1`, 1 W, high |
| IR 35 | ⚠️ | `Eeps_day`, 0.1 kWh, very high | `Eeps_day`, 0.1 kWh, very high | `Eeps_day`, 0.1 kWh, very high | `Eeps_day`, 0.1 kWh, high | `Pport1_L2`, 1 W, high |
| IR 36 | ⚠️ | `Etogrid_day`, 0.1 kWh, low (user override) | `Etogrid_day`, 0.1 kWh, very high | `Etogrid_day`, 0.1 kWh, low (user override) | `Etogrid_day`, 0.1 kWh, high | `Pport2_L1`, 1 W, high |
| IR 37 | ⚠️ | `Etouser_day`, 0.1 kWh, very high | `Etouser_day`, 0.1 kWh, very high | `Etouser_day`, 0.1 kWh, very high | `Etouser_day`, 0.1 kWh, high | `Pport2_L2`, 1 W, high |
| IR 38 | ⚠️ | `Vbus1`, 0.1 V, very high | `Vbus1`, 0.1 V, very high | `Vbus1`, 0.1 V, very high | `Vbus1`, 0.1 V, high | `Pport3_L1`, 1 W, high |
| IR 39 | ⚠️ | `Vbus2`, 0.1 V, very high | `Vbus2`, 0.1 V, very high | `Vbus2`, 0.1 V, very high | `Vbus2`, 0.1 V, high | `Pport3_L2`, 1 W, high |
| IR 40 | ⚠️ | `Epv1_all` low word, 0.1 kWh, very high | `Epv1_all` low word, 0.1 kWh, very high | `Epv1_all` low word, 0.1 kWh, very high | `Epv1_all` low word, 0.1 kWh, high | `Pport4_L1`, 1 W, high |
| IR 41 | ⚠️ | `Epv1_all` high word, 0.1 kWh, very high | `Epv1_all` high word, 0.1 kWh, very high | `Epv1_all` high word, 0.1 kWh, very high | `Epv1_all` high word, 0.1 kWh, high | `Pport4_L2`, 1 W, high |
| IR 42 | ⚠️ | `Epv2_all` low word, 0.1 kWh, very high | `Epv2_all` low word, 0.1 kWh, very high | `Epv2_all` low word, 0.1 kWh, very high | `Epv2_all` low word, 0.1 kWh, high | `EloadNB_day`, 0.1 kWh, high |
| IR 43 |  | `Epv2_all` high word, 0.1 kWh, very high | `Epv2_all` high word, 0.1 kWh, very high | `Epv2_all` high word, 0.1 kWh, very high | `Epv2_all` high word, 0.1 kWh, high | — |
| IR 44 | ⚠️ | — | `Epv3_all` low word, 0.1 kWh, very high | — | `Epv3_all` low word, 0.1 kWh, high | `Eups_day`, 0.1 kWh, high |
| IR 45 |  | — | `Epv3_all` high word, 0.1 kWh, very high | — | `Epv3_all` high word, 0.1 kWh, high | — |
| IR 46 | ⚠️ | `Einv_all` low word, 0.1 kWh, very high | `Einv_all` low word, 0.1 kWh, very high | `Einv_all` low word, 0.1 kWh, very high | `Einv_all` low word, 0.1 kWh, high | `Eexport_day`, 0.1 kWh, high |
| IR 47 |  | `Einv_all` high word, 0.1 kWh, very high | `Einv_all` high word, 0.1 kWh, very high | `Einv_all` high word, 0.1 kWh, very high | `Einv_all` high word, 0.1 kWh, high | — |
| IR 48 | ⚠️ | `Erec_all` low word, 0.1 kWh, very high | `Erec_all` low word, 0.1 kWh, very high | `Erec_all` low word, 0.1 kWh, very high | `Erec_all` low word, 0.1 kWh, high | `Eimport_day`, 0.1 kWh, high |
| IR 49 |  | `Erec_all` high word, 0.1 kWh, very high | `Erec_all` high word, 0.1 kWh, very high | `Erec_all` high word, 0.1 kWh, very high | `Erec_all` high word, 0.1 kWh, high | — |
| IR 50 | ⚠️ | `Echg_all` low word, 0.1 kWh, very high | `Echg_all` low word, 0.1 kWh, very high | `Echg_all` low word, 0.1 kWh, very high | `Echg_all` low word, 0.1 kWh, high | `Egen_day`, 0.1 kWh, high |
| IR 51 |  | `Echg_all` high word, 0.1 kWh, very high | `Echg_all` high word, 0.1 kWh, very high | `Echg_all` high word, 0.1 kWh, very high | `Echg_all` high word, 0.1 kWh, high | — |
| IR 52 | ⚠️ | `Edischg_all` low word, 0.1 kWh, very high | `Edischg_all` low word, 0.1 kWh, very high | `Edischg_all` low word, 0.1 kWh, very high | `Edischg_all` low word, 0.1 kWh, high | `Eport1_load_day`, 0.1 kWh, high |
| IR 53 |  | `Edischg_all` high word, 0.1 kWh, very high | `Edischg_all` high word, 0.1 kWh, very high | `Edischg_all` high word, 0.1 kWh, very high | `Edischg_all` high word, 0.1 kWh, high | — |
| IR 54 | ⚠️ | `Eeps_all` low word, 0.1 kWh, very high | `Eeps_all` low word, 0.1 kWh, very high | `Eeps_all` low word, 0.1 kWh, very high | `Eeps_all` low word, 0.1 kWh, high | `Eport2_load_day`, 0.1 kWh, high |
| IR 55 |  | `Eeps_all` high word, 0.1 kWh, very high | `Eeps_all` high word, 0.1 kWh, very high | `Eeps_all` high word, 0.1 kWh, very high | `Eeps_all` high word, 0.1 kWh, high | — |
| IR 56 | ⚠️ | `Etogrid_all` low word, 0.1 kWh, low (user override) | `Etogrid_all` low word, 0.1 kWh, very high | `Etogrid_all` low word, 0.1 kWh, low (user override) | `Etogrid_all` low word, 0.1 kWh, high | `Eport3_load_day`, 0.1 kWh, high |
| IR 57 |  | `Etogrid_all` high word, 0.1 kWh, low (user override) | `Etogrid_all` high word, 0.1 kWh, very high | `Etogrid_all` high word, 0.1 kWh, low (user override) | `Etogrid_all` high word, 0.1 kWh, high | — |
| IR 58 | ⚠️ | `Etouser_all` low word, 0.1 kWh, very high | `Etouser_all` low word, 0.1 kWh, very high | `Etouser_all` low word, 0.1 kWh, very high | `Etouser_all` low word, 0.1 kWh, high | `Eport4_load_day`, 0.1 kWh, high |
| IR 59 |  | `Etouser_all` high word, 0.1 kWh, very high | `Etouser_all` high word, 0.1 kWh, very high | `Etouser_all` high word, 0.1 kWh, very high | `Etouser_all` high word, 0.1 kWh, high | — |
| IR 60 | ⚠️ | `FaultCode` low word, bits, very high | `FaultCode` low word, bits, very high | `FaultCode` low word, bits, very high low word, high high word | `FaultCode` low word, bits, high | `Eport1_ac_day`, 0.1 kWh, high |
| IR 61 |  | `FaultCode` high word, bits, very high | `FaultCode` high word, bits, very high | `FaultCode` high word, bits, very high low word, high high word | `FaultCode` high word, bits, high | — |
| IR 62 | ⚠️ | `WarningCode` low word, bits, very high | `WarningCode` low word, bits, very high | `WarningCode` low word, bits, very high | `WarningCode` low word, bits, high | `Eport2_ac_day`, 0.1 kWh, high |
| IR 63 |  | `WarningCode` high word, bits, very high | `WarningCode` high word, bits, very high | `WarningCode` high word, bits, very high | `WarningCode` high word, bits, high | — |
| IR 64 | ⚠️ | — | `Tinner`, 1 °C, high | `TpvController`, 1 °C, medium | `Tinner`, 1 °C, high | `Eport3_ac_day`, 0.1 kWh, high |
| IR 65 |  | `Tradiator1`, 1 °C, very high | `Tradiator1`, 1 °C, high | `Tradiator1`, 1 °C, very high | `Tradiator1`, 1 °C, high | — |
| IR 66 | ⚠️ | `Tradiator2`, 1 °C, very high | `Tradiator2`, 1 °C, high | `Tradiator2`, 1 °C, very high | `Tradiator2`, 1 °C, high | `Eport4_ac_day`, 0.1 kWh, high |
| IR 67 | ⚠️ | — | `OcpCount`, 1 , high<br>`Tbat`, 0.1 °C, medium | `TpvController2`, 1 °C, medium | `OcpCount`, 1 count, low | — |
| IR 68 | ⚠️ | `Uart4Status`, low | `Uart4Status`, low | `Uart4Status`, low | `Uart4Status` (unconfirmed), low | `EloadNB_all` low word, 0.1 kWh, high |
| IR 69 | ⚠️ | `RunningTime` low word, 1 s, medium | `RunningTime` low word, 1 s, medium | `RunningTime` low word, 1 s, medium | `RunningTime` low word, 1 s, medium | `EloadNB_all` high word, 0.1 kWh, high |
| IR 70 |  | `RunningTime` high word, 1 s, medium | `RunningTime` high word, 1 s, medium | `RunningTime` high word, 1 s, medium | `RunningTime` high word, 1 s, medium | — |
| IR 71 |  | always 0 | b0-3 `AutoTestStart`, 1 , medium<br>b4-7 `ubAutoTestStatus`, 1 , medium<br>b8-11 `ubAutoTestStep`, 1 , medium | always 0 | b0-3 `AutoTestStart`, 1 , medium<br>b4-7 `ubAutoTestStatus`, 1 , medium<br>b8-11 `ubAutoTestStep`, 1 , medium | — |
| IR 72 | ⚠️ | always 0 | `wAutoTestLimit`, 0.1 V / 0.01 Hz (by step), medium | always 0 | `wAutoTestLimit`, 0.1 V / 0.01 Hz (by step), medium | `Eups_all` low word, 0.1 kWh, high |
| IR 73 | ⚠️ | always 0 | `uwAutoTestDefaultTime`, 0.01 s, medium | always 0 | `uwAutoTestDefaultTime`, 0.01 s, medium | `Eups_all` high word, 0.1 kWh, high |
| IR 74 |  | always 0 | `uwAutoTestTripValue`, 0.1 V / 0.01 Hz (by step), medium | always 0 | `uwAutoTestTripValue`, 0.1 V / 0.01 Hz (by step), medium | — |
| IR 75 |  | always 0 | `uwAutoTestTripTime`, 1 ms, medium | always 0 | `uwAutoTestTripTime`, 1 ms, medium | — |
| IR 76 | ⚠️ | `StatusBits76`, low | `StatusBits76`, low | `StatusBits76`, low | `StatusBits76` (unconfirmed), low | `Eexport_all` low word, 0.1 kWh, high |
| IR 77 | ⚠️ | b0 `ACInputType`, 1 , high<br>b1 `ACCoupleFlow`, high<br>b2 `ACCoupleActive`, high<br>b3 `SmartLoadFlow`, low<br>b4 `SmartLoadActive`, high (user override, provisional)<br>b5 `StatusBit77_5`, low<br>b6-15 `StatusBits77_6`, bits, low | b0 `ACInputType`, 1 , high<br>b1 `ACCoupleFlow`, high<br>b2 `ACCoupleActive`, high<br>b3 `SmartLoadFlow`, low<br>b4 `SmartLoadActive`, low<br>b5 `StatusBit77_5` (unconfirmed), low<br>b6-15 `StatusBits77_6`, bits, low | b0 `ACInputType`, 1 , high<br>b1 `ACCoupleFlow`, low<br>b2 `ACCoupleActive`, high<br>b3 `SmartLoadFlow`, low<br>b4 `SmartLoadActive`, high (user override, provisional)<br>b5 `StatusBit77_5`, low<br>b6-15 `StatusBits77_6`, bits, low | b0 `ACInputType`, 1 , high<br>b1 `ACCoupleFlow`, high<br>b2 `ACCoupleActive`, medium<br>b3 `SmartLoadFlow`, medium<br>b4 `SmartLoadActive`, medium<br>b5 `StatusBit77_5` (unconfirmed), low<br>b6-15 `StatusBits77_6`, bits, low | `Eexport_all` high word, 0.1 kWh, high |
| IR 78 |  | — | `HardwareStraps`, low | — | `HardwareStraps`, low | — |
| IR 79 |  | `BatPackGroups`, 1 , low | `BatPackGroups`, 1 , low | `BatPackGroups` (unconfirmed), 1 , low | `BatPackGroups`, 1 , low | — |
| IR 80 | ⚠️ | `BatTypeEcho`, medium | `BatTypeEcho`, medium | `BatTypeEcho`, low | `BatTypeEcho`, low | `Eimport_all` low word, 0.1 kWh, high |
| IR 81 | ⚠️ | `MaxChgCurr`, 0.1 A, very high | `MaxChgCurr`, 0.1 A, very high | `MaxChgCurr`, 0.1 A, very high | `MaxChgCurr`, 0.1 A, high | `Eimport_all` high word, 0.1 kWh, high |
| IR 82 | 📏 | `MaxDischgCurr`, 0.1 A, high | `MaxDischgCurr`, 0.1 A, very high | `MaxDischgCurr`, 0.1 A, high | `MaxDischgCurr`, 0.1 A, high | — |
| IR 83 |  | `ChargeVoltRef`, 0.1 V, very high | `ChargeVoltRef`, 0.1 V, very high | `ChargeVoltRef`, 0.1 V, very high | `ChargeVoltRef`, 0.1 V, high | — |
| IR 84 | ⚠️ | `DischgCutVolt`, 0.1 V, very high | `DischgCutVolt`, 0.1 V, very high | `DischgCutVolt`, 0.1 V, very high | `DischgCutVolt`, 0.1 V, high | `Egen_all` low word, 0.1 kWh, high |
| IR 85 | ⚠️ | `BatStatus0_BMS`, 1 , low | `BatStatus0_BMS`, 1 , low | `BatStatus0_BMS`, 1 , low | `BatStatus0_BMS`, 1 , low | `Egen_all` high word, 0.1 kWh, high |
| IR 86 |  | `BatStatus1_BMS`, 1 , low | `BatStatus1_BMS`, 1 , low | `BatStatus1_BMS`, 1 , low | `BatStatus1_BMS`, 1 , low | — |
| IR 87 | 📏 | `BatStatus2_BMS`, bits, medium | `BatStatus2_BMS`, 1 , low | `BatStatus2_BMS`, bits, medium | `BatStatus2_BMS`, bits, low | — |
| IR 88 | ⚠️ | `BatStatus3_BMS`, bits, medium | `BatStatus3_BMS`, 1 , low | `BatStatus3_BMS`, bits, medium | `BatStatus3_BMS`, bits, low | `Eport1_load_all` low word, 0.1 kWh, high |
| IR 89 | ⚠️ | `BatStatus4_BMS`, bits, medium | `BatStatus4_BMS`, 1 , low | `BatStatus4_BMS`, bits, medium | `BatStatus4_BMS`, bits, low | `Eport1_load_all` high word, 0.1 kWh, high |
| IR 90 | ⚠️ | `DspStatus1` high word, bits, medium | `BatStatus5_BMS`, 1 , medium | `DspStatus1` high word, bits, medium | `BatStatus5_BMS`, 1 , medium | — |
| IR 91 | ⚠️ | `DspStatus1` low word, bits, medium | `BatStatus6_BMS`, 1 , medium | `DspStatus1` low word, bits, medium | `BatStatus6_BMS`, 1 , medium | — |
| IR 92 | ⚠️ | `DspStatus2` high word, bits, medium | `BatStatus7_BMS`, 1 , medium | `DspStatus2` high word, bits, medium | `BatStatus7_BMS`, 1 , medium | `Eport2_load_all` low word, 0.1 kWh, high |
| IR 93 | ⚠️ | `DspStatus2` low word, bits, medium | `BatStatus8_BMS`, 1 , medium | `DspStatus2` low word, bits, medium | `BatStatus8_BMS`, 1 , medium | `Eport2_load_all` high word, 0.1 kWh, high |
| IR 94 | ⚠️ | `AppRequest`, bits, medium | `BatStatus9_BMS`, 1 , medium | `AppRequest`, bits, low | `BatStatus9_BMS`, 1 , medium | — |
| IR 95 |  | `BatStatus_INV`, bits, high | `BatStatus_INV`, bits, high | b0, 2-3, 5-15 `BatStatus_INV`, bits, medium<br>b1, 4 `BatStatus_INV`, bits, high | `BatStatus_INV`, bits, high | — |
| IR 96 | ⚠️ | `BatParallelNum`, 1 count, high | `BatParallelNum`, 1 count, high | `BatParallelNum`, 1 count, high | `BatParallelNum`, 1 count, medium | `Eport3_load_all` low word, 0.1 kWh, high |
| IR 97 | ⚠️ | `BatCapacity`, 1 Ah, very high | `BatCapacity`, 1 Ah, very high | `BatCapacity`, 1 Ah, very high | `BatCapacity`, 1 Ah, high | `Eport3_load_all` high word, 0.1 kWh, high |
| IR 98 | 📏 | `BatCurrent_BMS`, 0.1 A, high | `BatCurrent_BMS`, 0.1 A, very high | `BatCurrent_BMS`, 0.1 A, high | `BatCurrent_BMS`, 0.1 A, high | — |
| IR 99 |  | `FaultCode_BMS`, bits, high | `FaultCode_BMS`, bits, very high | `FaultCode_BMS`, bits, high | `FaultCode_BMS`, bits, high | — |
| IR 100 | ⚠️ | `WarningCode_BMS`, bits, high | `WarningCode_BMS`, bits, very high | `WarningCode_BMS`, bits, high | `WarningCode_BMS`, bits, high | `Eport4_load_all` low word, 0.1 kWh, high |
| IR 101 | ⚠️ | `MaxCellVolt_BMS`, 0.001 V, very high | `MaxCellVolt_BMS`, 0.001 V, very high | `MaxCellVolt_BMS`, 0.001 V, very high | `MaxCellVolt_BMS`, 0.001 V, high | `Eport4_load_all` high word, 0.1 kWh, high |
| IR 102 |  | `MinCellVolt_BMS`, 0.001 V, very high | `MinCellVolt_BMS`, 0.001 V, very high | `MinCellVolt_BMS`, 0.001 V, very high | `MinCellVolt_BMS`, 0.001 V, high | — |
| IR 103 |  | `MaxCellTemp_BMS`, 0.1 °C, very high | `MaxCellTemp_BMS`, 0.1 °C, very high | `MaxCellTemp_BMS`, 0.1 °C, very high | `MaxCellTemp_BMS`, 0.1 °C, high | — |
| IR 104 | ⚠️ | `MinCellTemp_BMS`, 0.1 °C, very high | `MinCellTemp_BMS`, 0.1 °C, very high | `MinCellTemp_BMS`, 0.1 °C, very high | `MinCellTemp_BMS`, 0.1 °C, high | `Eport1_ac_all` low word, 0.1 kWh, high |
| IR 105 | ⚠️ | always 0 | b0-1 `BMSFWUpdateState`, 1 , high<br>b2-15 `GeneratorFanFlags`, bits, medium | `Vbat2`, 0.1 V, low | `BMSFWUpdateState`, low | `Eport1_ac_all` high word, 0.1 kWh, high |
| IR 106 |  | `CycleCnt_BMS`, 1 count, very high | `CycleCnt_BMS`, 1 count, very high | `CycleCnt_BMS`, 1 count, very high | `CycleCnt_BMS`, 1 count, high | — |
| IR 107 |  | `BatVoltSample_INV`, 0.1 V, very high | `BatVoltSample_INV`, 0.1 V, very high | `BatVoltSample_INV`, 0.1 V, very high | `BatVoltSample_INV`, 0.1 V, high | — |
| IR 108 | ⚠️ | — | `T1`, 0.1 °C, high | — | `T1`, 0.1 °C, high | `Eport2_ac_all` low word, 0.1 kWh, high |
| IR 109 |  | — | always 0 | — | — | `Eport2_ac_all` high word, 0.1 kWh, high |
| IR 110-111 |  | — | always 0 | — | — | — |
| IR 112 |  | — | always 0 | — | — | `Eport3_ac_all` low word, 0.1 kWh, high |
| IR 113 | ⚠️ | b0-1 `MasterOrSlave`, 1 , conflict<br>b2-3 `SingleOrThreePhase`, 1 , high<br>b8-15 `ParallelNum`, 1 count, very high | b0-1 `MasterOrSlave`, 1 , very high<br>b2-3 `SingleOrThreePhase`, 1 , very high<br>b8-15 `ParallelNum`, 1 count, very high | b0-1 `MasterOrSlave`, 1 , medium<br>b2-3 `SingleOrThreePhase`, 1 , high<br>b8-15 `ParallelNum`, 1 count, very high | b0-1 `MasterOrSlave`, 1 , medium<br>b2-3 `SingleOrThreePhase`, 1 , medium<br>b8-15 `ParallelNum`, 1 count, medium | `Eport3_ac_all` high word, 0.1 kWh, high |
| IR 114 |  | — | `Pload_home`, 1 W, high | — | `Pload_home`, 1 W, low | — |
| IR 115 |  | `SerialNumber` word 1 of 5, ASCII, high | `SerialNumber` word 1 of 5, ASCII, high | `SerialNumber` word 1 of 5, ASCII, high | `SerialNumber` word 1 of 5, ASCII, low | — |
| IR 116 | ⚠️ | `SerialNumber` word 2 of 5, ASCII, high | `SerialNumber` word 2 of 5, ASCII, high | `SerialNumber` word 2 of 5, ASCII, high | `SerialNumber` word 2 of 5, ASCII, low | `Eport4_ac_all` low word, 0.1 kWh, high |
| IR 117 | ⚠️ | `SerialNumber` word 3 of 5, ASCII, high | `SerialNumber` word 3 of 5, ASCII, high | `SerialNumber` word 3 of 5, ASCII, high | `SerialNumber` word 3 of 5, ASCII, low | `Eport4_ac_all` high word, 0.1 kWh, high |
| IR 118 |  | `SerialNumber` word 4 of 5, ASCII, high | `SerialNumber` word 4 of 5, ASCII, high | `SerialNumber` word 4 of 5, ASCII, high | `SerialNumber` word 4 of 5, ASCII, low | — |
| IR 119 |  | `SerialNumber` word 5 of 5, ASCII, high | `SerialNumber` word 5 of 5, ASCII, high | `SerialNumber` word 5 of 5, ASCII, high | `SerialNumber` word 5 of 5, ASCII, low | — |
| IR 120 |  | `VBusP`, 0.1 V, very high | `VBusP`, 0.1 V, very high | `VBusP`, 0.1 V, very high | `VBusP`, 0.1 V, high | always 0 |
| IR 121 |  | `GenVolt`, 0.1 V, very high | `GenVolt`, 0.1 V, very high | `GenVolt`, 0.1 V, very high | `GenVolt`, 0.1 V, high | always 0 |
| IR 122 | ⚠️ | `GenFreq`, 0.01 Hz, very high | `GenFreq`, 0.01 Hz, very high | `GenFreq`, 0.01 Hz, very high | `GenFreq`, 0.01 Hz, high | `FaultCode` low word, bits, high |
| IR 123 | ⚠️ | `UptimeSeconds`, 1 s, medium | `GenPower`, 1 W, high | `UptimeSeconds`, 1 s, low | `GenPower`, 1 W, high | `FaultCode` high word, bits, high |
| IR 124 | ⚠️ | `StatusBytes`, bits, low | `Egen_day`, 0.1 kWh, high | `StatusBytes`, bits, low | `Egen_day`, 0.1 kWh, high | `WarningCode` low word, bits, high |
| IR 125 | ⚠️ | `ArmFlags` low word, bits, low | `Egen_all` low word, 0.1 kWh, high | `ArmFlags` low word, bits, low | `Egen_all` low word, 0.1 kWh, high | `WarningCode` high word, bits, high |
| IR 126 | ⚠️ | `ArmFlags` high word, bits, low<br>b8 `ACFirstActive`, high (user override) | `Egen_all` high word, 0.1 kWh, high | `ArmFlags` high word, bits, low<br>b8 `ACFirstActive`, high (user override) | `Egen_all` high word, 0.1 kWh, high | `ACSource`, code, medium |
| IR 127 | ⚠️ | `EPSVoltL1N`, 0.1 V, very high | `EPSVoltL1N`, 0.1 V, very high | `EPSVoltL1N`, 0.1 V, very high | `EPSVoltL1N`, 0.1 V, high | `FactoryTestResult`, bits, low |
| IR 128 | ⚠️ | `EPSVoltL2N`, 0.1 V, very high | `EPSVoltL2N`, 0.1 V, very high | `EPSVoltL2N`, 0.1 V, very high | `EPSVoltL2N`, 0.1 V, high | `Fpll`, 0.01 Hz, high |
| IR 129 | ⚠️ | `Peps_L1N`, 1 W, very high | `Peps_L1N`, 1 W, very high | `Peps_L1N`, 1 W, very high | `Peps_L1N`, 1 W, high | `Fgrid`, 0.01 Hz, high |
| IR 130 | ⚠️ | `Peps_L2N`, 1 W, very high | `Peps_L2N`, 1 W, very high | `Peps_L2N`, 1 W, very high | `Peps_L2N`, 1 W, high | `GenFreq`, 0.01 Hz, high |
| IR 131 | ⚠️ | `Seps_L1N`, 1 VA, very high | `Seps_L1N`, 1 VA, very high | `Seps_L1N`, 1 VA, very high | `Seps_L1N`, 1 VA, high | `SmartPortMode_input`, bits, high |
| IR 132 |  | `Seps_L2N`, 1 VA, very high | `Seps_L2N`, 1 VA, very high | `Seps_L2N`, 1 VA, very high | `Seps_L2N`, 1 VA, high | — |
| IR 133 |  | `EepsL1N_day`, 0.1 kWh, very high | `EepsL1N_day`, 0.1 kWh, very high | `EepsL1N_day`, 0.1 kWh, very high | `EepsL1N_day`, 0.1 kWh, low name, medium unit | — |
| IR 134 |  | `EepsL2N_day`, 0.1 kWh, very high | `EepsL2N_day`, 0.1 kWh, very high | `EepsL2N_day`, 0.1 kWh, very high | `EepsL2N_day`, 0.1 kWh, low name, medium unit | — |
| IR 135 |  | `EepsL1N_all` low word, 0.1 kWh, very high | `EepsL1N_all` low word, 0.1 kWh, very high | `EepsL1N_all` low word, 0.1 kWh, very high | `EepsL1N_all` low word, 0.1 kWh, low name, medium unit | — |
| IR 136 |  | `EepsL1N_all` high word, 0.1 kWh, very high | `EepsL1N_all` high word, 0.1 kWh, very high | `EepsL1N_all` high word, 0.1 kWh, very high | `EepsL1N_all` high word, 0.1 kWh, low name, medium unit | — |
| IR 137 |  | `EepsL2N_all` low word, 0.1 kWh, very high | `EepsL2N_all` low word, 0.1 kWh, very high | `EepsL2N_all` low word, 0.1 kWh, very high | `EepsL2N_all` low word, 0.1 kWh, low name, medium unit | — |
| IR 138 |  | `EepsL2N_all` high word, 0.1 kWh, very high | `EepsL2N_all` high word, 0.1 kWh, very high | `EepsL2N_all` high word, 0.1 kWh, very high | `EepsL2N_all` high word, 0.1 kWh, low name, medium unit | — |
| IR 139 | 📏 | — | `ReactivePower`, 1 VAr, low | — | `ReactivePower`, 1 var, low | — |
| IR 140 | ⚠️ | `AFCI_CurrCH1`, 1 mA, medium | `VgridL1N`, 0.1 V, high | `AFCI_CurrCH1`, 1 mA, medium | `VgridL1N`, 0.1 V, low name, medium unit | — |
| IR 141 | ⚠️ | `AFCI_CurrCH2`, 1 mA, medium | `VgridL2N`, 0.1 V, high | `AFCI_CurrCH2`, 1 mA, medium | `VgridL2N`, 0.1 V, low name, medium unit | — |
| IR 142 | ⚠️ | `AFCI_CurrCH3`, 1 mA, medium | `InvRecCurrLimit`, 1 A, high name, medium unit | `AFCI_CurrCH3`, 1 mA, medium | `InvRecCurrLimit`, 1 A, low | — |
| IR 143 | ⚠️ | `AFCI_CurrCH4`, 1 mA, medium | `DisChgCurrLimit`, 1 A, high name, medium unit | `AFCI_CurrCH4`, 1 mA, medium | `DisChgCurrLimit`, 1 A, low | — |
| IR 144 | ⚠️ | b0-3 `AFCIFlag_ArcAlarm`, high<br>b4-7 `AFCIFlag_SelfTestResult`, low | `LimitReason`, high | b0-3 `AFCIFlag_ArcAlarm`, high<br>b4-7 `AFCIFlag_SelfTestResult`, low | `LimitReason`, low | — |
| IR 145 | ⚠️ | `AFCI_ArcCH1`, raw, medium | `StatusPre_SubStatus`, raw, high | `AFCI_ArcCH1`, raw, medium | `StatusPre_SubStatus`, low | — |
| IR 146 | ⚠️ | `AFCI_ArcCH2`, raw, medium | `AFCI_ArcCH2` (unconfirmed), raw, low | `AFCI_ArcCH2`, raw, medium | `GenRelayCount`, 1 count, low | — |
| IR 147 | ⚠️ | `AFCI_ArcCH3`, raw, medium | `AFCI_ArcCH3` (unconfirmed), raw, low<br>`BuildNumbers`, low | `AFCI_ArcCH3`, raw, medium | always 0 | — |
| IR 148 | ⚠️ | `AFCI_ArcCH4`, raw, medium | `AFCI_ArcCH4` (unconfirmed), raw, low<br>`RelayGridReason`, low | `AFCI_ArcCH4`, raw, medium | `RelayGridReason`, low | — |
| IR 149 | ⚠️ | `AFCI_MaxArcCH1`, raw, medium | `AFCI_MaxArcCH1` (unconfirmed), raw, low<br>`LcdUpdateResult`, low | `AFCI_MaxArcCH1`, raw, medium | `BatFWUpdateResult`, low | — |
| IR 150 | ⚠️ | `AFCI_MaxArcCH2`, raw, medium | `AFCI_MaxArcCH2` (unconfirmed), raw, low | `AFCI_MaxArcCH2`, raw, medium | `DspStartFlags`, low | — |
| IR 151 | ⚠️ | `AFCI_MaxArcCH3`, raw, medium | `AFCI_MaxArcCH3` (unconfirmed), raw, low<br>`OcpCount`, 1 , high | `AFCI_MaxArcCH3`, raw, medium | `ParallelStartReason`, low | — |
| IR 152 | ⚠️ | `AFCI_MaxArcCH4`, raw, medium | `AFCI_MaxArcCH4` (unconfirmed), raw, low | `AFCI_MaxArcCH4`, raw, medium | `ArmEventCount`, 1 count, low | — |
| IR 153 |  | `Paccouple`, 1 W, high | `Paccouple`, 1 W, high | `Paccouple`, 1 W, high (user override, provisional) | `Paccouple`, 1 W, high | — |
| IR 170 |  | `Pload`, 1 W, low (user override) | `Pload`, 1 W, high (user override) | `Pload`, 1 W, low | `Pload`, 1 W, low name, medium unit | — |
| IR 171 |  | — | `Eload_day`, 0.1 kWh, high | — | `Eload_day`, 0.1 kWh, low name, medium unit | — |
| IR 172 |  | — | `Eload_all` low word, 0.1 kWh, high | — | `Eload_all` low word, 0.1 kWh, low name, medium unit | — |
| IR 173 |  | — | `Eload_all` high word, 0.1 kWh, high | — | `Eload_all` high word, 0.1 kWh, low name, medium unit | — |
| IR 174 | ⚠️ | `StatusBits174`, low | `SettingsSyncCount`, low | `StatusBits174`, low | `DspSettingsFail`, low | — |
| IR 175 |  | — | `EpsRetryCountdown`, 1 s, high | — | `EpsRetryCountdown`, 1 s, low | — |
| IR 193 |  | `VgridL1N`, 0.1 V, high | — | `VgridL1N`, 0.1 V, high | — | — |
| IR 194 |  | `VgridL2N`, 0.1 V, high | — | `VgridL2N`, 0.1 V, high | — | — |
| IR 195 |  | `GenVoltL1N`, 0.1 V, high | — | `GenVoltL1N`, 0.1 V, high | — | — |
| IR 196 |  | `GenVoltL2N`, 0.1 V, high | — | `GenVoltL2N`, 0.1 V, high | — | — |
| IR 197-204 |  | `PowerSlot`, 1 W, low | — | `PowerSlot`, 1 W, low | — | — |
| IR 210 |  | `QuickChargeRemaining`, 1 s, high | — | `QuickChargeRemaining`, 1 s, high | always 0 | — |
| IR 211 |  | `Peps_port`, 1 W, high | — | `Peps_port`, 1 W, high | — | — |
| IR 212 |  | `Pgrid_side`, 1 W, high | — | `Pgrid_side`, 1 W, high | — | — |
| IR 213 |  | `UpdateProgress`, bits, low | — | `UpdateProgress`, bits, low | — | — |
| IR 232 |  | `Psmart`, 1 W, high | — | `Psmart`, 1 W, high (user override, provisional) | `Psmart`, 1 W, medium | — |
| IR 233 |  | `Eaccouple_day`, 0.1 kWh, high | — | `Eaccouple_day`, 0.1 kWh, high (user override, provisional) | always 0 | — |
| IR 234 |  | `Eaccouple_all` low word, 0.1 kWh, high | — | `Eaccouple_all` low word, 0.1 kWh, high (user override, provisional) | always 0 | — |
| IR 235 |  | `Eaccouple_all` high word, 0.1 kWh, high | — | `Eaccouple_all` high word, 0.1 kWh, high (user override, provisional) | always 0 | — |
| IR 400+6k x20 |  | `FaultHistTime1`, 1 , high | — | `FaultHistTime1`, 1 , high | — | — |
| IR 401+6k x20 |  | `FaultHistTime2`, 1 , high | — | `FaultHistTime2`, 1 , high | — | — |
| IR 402+6k x20 |  | `FaultHistTime3`, 1 , high | — | `FaultHistTime3`, 1 , high | — | — |
| IR 403+6k x20 |  | `FaultHistCode`, 1 , high | — | `FaultHistCode`, 1 , high | — | — |
| IR 404+6k x20 |  | `FaultHistSpare`, 1 , low | — | `FaultHistSpare`, 1 , low | — | — |
| IR 405+6k x20 |  | `FaultHistSpare`, 1 , low | — | `FaultHistSpare`, 1 , low | — | — |
| IR 521-522 |  | always 0 | — | `PvControllerWord`, low | not assessed | — |
| IR 523-524 | ⚠️ | `EngineeringWord`, low | — | `PvControllerWord`, low | not assessed | — |
| IR 525-526 |  | `PpvInternal`, 1 W, low | — | `PpvInternal`, 1 W, low | not assessed | — |
| IR 527 |  | `PoutTotal`, 1 W, low | — | `PoutTotal`, 1 W, low | not assessed | — |
| IR 528 |  | `PinvSigned`, 1 W, low | — | `PinvSigned`, 1 W, low | not assessed | — |
| IR 529 |  | `PbatSigned`, 1 W, low | — | `PbatSigned`, 1 W, low | not assessed | — |
| IR 530 | ⚠️ | `SoutTotal`, 1 VA, low | — | `EngineeringWord`, low | not assessed | — |
| IR 531 |  | always 0 | — | `EngineeringWord`, low | not assessed | — |
| IR 532-535 |  | `EngineeringWord`, low | — | `EngineeringWord`, low | not assessed | — |
| IR 536 |  | `PoutL1_raw`, 1 W, low | — | `PoutL1_raw`, 1 W, low | not assessed | — |
| IR 537 |  | `PoutL2_raw`, 1 W, low | — | `PoutL2_raw`, 1 W, low | not assessed | — |
| IR 538 |  | `PinvL1_raw`, 1 W, low | — | `PinvL1_raw`, 1 W, low | not assessed | — |
| IR 539 |  | `PinvL2_raw`, 1 W, low | — | `PinvL2_raw`, 1 W, low | not assessed | — |
| IR 540 |  | `GridCtL1_raw`, low | — | `GridCtL1_raw`, low | not assessed | — |
| IR 541 |  | `GridCtL2_raw`, low | — | `GridCtL2_raw`, low | not assessed | — |
| IR 542 | ⚠️ | `PgridInternal`, 1 W, low | — | `EngineeringWord`, low | not assessed | — |
| IR 543 |  | `VinvL1L2`, 0.1 V, low | — | `VinvL1L2`, 0.1 V, low | not assessed | — |
| IR 544 |  | `VinvL1N`, 0.1 V, low | — | `VinvL1N`, 0.1 V, low | not assessed | — |
| IR 545 |  | `VinvL2N`, 0.1 V, low | — | `VinvL2N`, 0.1 V, low | not assessed | — |
| IR 546 |  | `IinvL1`, 0.1 A, low | — | `IinvL1`, 0.1 A, low | not assessed | — |
| IR 547 |  | `IinvL2`, 0.1 A, low | — | `IinvL2`, 0.1 A, low | not assessed | — |
| IR 548 |  | `IoutL1`, 0.1 A, low | — | `IoutL1`, 0.1 A, low | not assessed | — |
| IR 549 |  | `IoutL2`, 0.1 A, low | — | `IoutL2`, 0.1 A, low | not assessed | — |
| IR 550-551 |  | `IpvInternal`, low | — | `IpvInternal`, low | not assessed | — |
| IR 552 |  | `IbusConverter`, low | — | `IbusConverter`, low | not assessed | — |
| IR 553 |  | `IoutL1_copy`, 0.1 A, low | — | `IoutL1_copy`, 0.1 A, low | not assessed | — |
| IR 554 |  | `VbusN`, 0.1 V, high | — | `VbusN`, 0.1 V, high | — | — |
| IR 555 | ⚠️ | `PgridL1_raw`, 1 W, low | — | `EngineeringWord`, low | not assessed | always 0 |
| IR 556 | ⚠️ | `PgridL2_raw`, 1 W, low | — | `EngineeringWord`, low | not assessed | always 0 |
| IR 557 |  | `EngineeringWord`, low | — | — | not assessed | always 0 |
| IR 558-559 |  | `EngineeringWord`, low | — | `EngineeringWord`, low | not assessed | always 0 |
| IR 560 | ⚠️ | `EngineeringWord`, low | — | `EngineeringWord`, low | not assessed | `VlegA_imbalance`, 0.1 V, low |
| IR 561 | ⚠️ | `EngineeringWord`, low | — | `EngineeringWord`, low | not assessed | `VlegB_imbalance`, 0.1 V, low |
| IR 562 | ⚠️ | `EngineeringWord`, low | — | `EngineeringWord`, low | not assessed | `VlegA_max`, 0.1 V, low |
| IR 563 | ⚠️ | `EngineeringWord`, low | — | `EngineeringWord`, low | not assessed | `VlegB_max`, 0.1 V, low |
| IR 564-566 |  | `BatMakerName`, ASCII, medium | — | `BatMakerName`, ASCII, medium | not assessed | always 0 |
| IR 567 | ⚠️ | `BatMakerName`, ASCII, medium | — | `BatMakerName`, ASCII, medium | not assessed | `PLLState`, code, low |
| IR 568 | ⚠️ | `MeterRaw`, low | — | `MeterRaw`, low | — | `GridLost`, 1 , medium |
| IR 569 | ⚠️ | `MeterRaw`, low | — | `MeterRaw`, low | — | `GenLost`, 1 , medium |
| IR 570 | ⚠️ | `MeterRaw`, low | — | `MeterRaw`, low | — | `GridFreqKnown`, 1 , low |
| IR 571 | ⚠️ | `MeterRaw`, low | — | `MeterRaw`, low | — | `GenFreqKnown`, 1 , low |
| IR 572 | ⚠️ | `MeterRaw`, low | — | `MeterRaw`, low | — | `ACSource_copy`, code, medium |
| IR 573 | ⚠️ | `MeterRaw`, low | — | `MeterRaw`, low | — | `VgridAvg`, 0.1 V, low |
| IR 574 | ⚠️ | `MeterRaw`, low | — | `MeterRaw`, low | — | `GridIs60Hz`, 1 , low |
| IR 575 | ⚠️ | `MeterRaw`, low | — | `MeterRaw`, low | — | `GenIs60Hz`, 1 , low |
| IR 576 | ⚠️ | `MeterRaw`, low | — | `MeterRaw`, low | — | `GridFrequency_copy`, 1 , low |
| IR 577 | ⚠️ | `EngineeringWord`, low | — | `PvControllerWord`, low | not assessed | `InverterStatusWord`, bits, low |
| IR 578 | ⚠️ | `EngineeringWord`, low | — | `PvControllerWord`, low | not assessed | b0-1 `ACSource_bits`, code, medium<br>b10 `GridRelayOn`, 1 , medium<br>b11 `GenRelayOn`, 1 , medium<br>b2-9, 12-15 `SystemBits`, bits, low |
| IR 579 | ⚠️ | `PvInsulation`, low | — | `PvInsulation`, low | not assessed | b0-3 `PortRelayOn`, bits, medium<br>b4-15 `SourceBits`, bits, low |
| IR 580 | ⚠️ | always 0 | — | `PvInsulationRaw`, low | not assessed | `BatterySOC`, 1 %, high |
| IR 581 | ⚠️ | `ChgCurrLimitBat`, low | — | `EngineeringWord`, low | not assessed | `BatteryVoltage`, 0.1 V, high |
| IR 582 | ⚠️ | `ExitReason1`, 1 , high | — | `HardwareVariant`, 1 , low | — | `PVPower`, 1 W, high |
| IR 583 | ⚠️ | `EngineeringWord`, low | — | `GenChargeFlags`, bits, low | not assessed | `ACCoupleRequest`, bits, low |
| IR 584 | ⚠️ | `PgenPortLeg`, 1 W, low | — | `EngineeringWord`, low | not assessed | `PortRelayOn_copy`, bits, medium |
| IR 585 | ⚠️ | `PgenPortLeg`, 1 W, low | — | `EngineeringWord`, low | not assessed | `CommWaitBits`, bits, low |
| IR 586 | ⚠️ | `OutputLoad`, 0.1 %, low | — | `EngineeringWord`, low | not assessed | `InverterModel_L`, 1 hex, low |
| IR 587 | ⚠️ | `OutputLoadL1`, 0.1 %, low | — | `EngineeringWord`, low | not assessed | `BatteryPermission`, bits, low |
| IR 588 | ⚠️ | `OutputLoadL2`, 0.1 %, low | — | `PvControllerWord`, low | not assessed | `GenWarmUpDone`, 1 , low |
| IR 589 | ⚠️ | `EngineeringWord`, low | — | `EngineeringWord`, low | not assessed | `SettingsVersion`, 1 , low |
| IR 590 | ⚠️ | `FanDuty`, 1 %, low | — | — | not assessed | `SamplesPerCycle`, 1 count, low |
| IR 591 | ⚠️ | `FanDuty`, 1 %, low | — | — | not assessed | `SamplesPerCycle_grid`, 1 count, low |
| IR 592 | ⚠️ | `FanDuty`, 1 %, low | — | — | not assessed | `SamplesPerCycle_gen`, 1 count, low |
| IR 593 | ⚠️ | `FanDuty`, 1 %, low | — | — | not assessed | `SamplingTimer`, 1 count, low |
| IR 594 |  | `EngineeringWord`, low | — | — | not assessed | — |
| IR 595 | ⚠️ | `EngineeringWord`, low | — | — | not assessed | `ClockChipState`, bits, low |
| IR 596 |  | always 0 | — | — | not assessed | `Constant596`, n/a (unused) |
| IR 597 | ⚠️ | `EngineeringWord`, low | — | — | not assessed | `UpdateReady`, 1 , low |
| IR 598 | ⚠️ | `GenChargeFlags`, bits, low | — | — | not assessed | `UpdateState`, code, low |
| IR 599 |  | … | … | … | … | `BusbarOverLimit`, bits, low |
| IR 600-603 |  | `StopBits`, bits, low | — | `StopBits`, bits, low | — | — |
| IR 604 | ⚠️ | `DspFaultCount`, 1 , low | — | `DspSpare`, low | — | — |
| IR 605-627 |  | always 0 | — | always 0 | — | — |
| IR 628 |  | `InvPowerAvg` low word, 0.1 W, low | — | always 0 | — | — |
| IR 629 |  | `InvPowerAvg` high word, 0.1 W, low | — | always 0 | — | — |
| IR 630 |  | `BatPowerAvg` low word, 0.1 W, low | — | always 0 | — | — |
| IR 631 |  | `BatPowerAvg` high word, 0.1 W, low | — | always 0 | — | — |
| IR 632 |  | `GridCurrLimitNeg`, 0.1 A, low | — | always 0 | — | — |
| IR 633 |  | `GridCurrLimitPos`, 0.1 A, low | — | always 0 | — | — |
| IR 634 |  | `BatCurrSet`, 0.01 A, low | — | always 0 | — | — |
| IR 635 |  | `BatCurrMax`, 0.01 A, low | — | always 0 | — | — |
| IR 636 |  | `BatCurrMin`, 0.01 A, low | — | always 0 | — | — |
| IR 637-639 |  | always 0 | — | always 0 | — | — |
| IR 640 |  | `OutputProtection`, bits, low | — | always 0 | — | — |
| IR 641 |  | `OutputLockout`, bits, low | — | always 0 | — | — |
| IR 642 |  | `TempProtection`, bits, low | — | always 0 | — | — |
| IR 643-644 |  | always 0 | — | always 0 | — | — |
| IR 645 |  | `Pv1VoltSet`, 0.1 V, low | — | always 0 | — | — |
| IR 646 |  | `Pv2VoltSet`, 0.1 V, low | — | always 0 | — | — |
| IR 647 |  | `PvStatus_copy`, bits, low | — | always 0 | — | — |
| IR 648 |  | `PvOverLimit`, bits, low | — | always 0 | — | — |
| IR 649 |  | `ConverterStages`, bits, low | — | always 0 | — | — |
| IR 650 |  | `PvControl`, bits, low | — | always 0 | — | — |
| IR 651 |  | `PvInsulationResult`, bits, low | — | always 0 | — | — |
| IR 652 |  | `BusVoltSet`, 0.1 V, low | — | always 0 | — | — |
| IR 653 |  | `BusVoltSetPv`, 0.1 V, low | — | always 0 | — | — |
| IR 654 |  | `BusVoltForPv`, 0.1 V, low | — | always 0 | — | — |
| IR 655 |  | `BusVoltNeeded`, 0.1 V, low | — | always 0 | — | — |
| IR 656 |  | `PvInputModeNow`, 1 , low | — | always 0 | — | — |
| IR 657 |  | `PowerStageFlags`, bits, low | — | always 0 | — | — |
| IR 658 |  | `StatusFlags_copy`, bits, low | — | always 0 | — | — |
| IR 659 |  | `ParallelLink_copy` low word, bits, low | — | always 0 | — | — |
| IR 660 |  | `ParallelLink_copy` high word, bits, low | — | always 0 | — | — |
| IR 661 |  | `DspStatus1_copy` low word, bits, low | — | always 0 | — | — |
| IR 662 |  | `DspStatus1_copy` high word, bits, low | — | always 0 | — | — |
| IR 663 |  | `AppCommands`, bits, low | — | always 0 | — | — |
| IR 664 |  | `ParallelCommands`, bits, low | — | always 0 | — | — |
| IR 665 |  | `ConverterStatus_copy`, bits, low | — | always 0 | — | — |
| IR 666 |  | `AppRequest_copy`, bits, low | — | always 0 | — | — |
| IR 667 |  | `InternalFault_copy`, bits, low | — | always 0 | — | — |
| IR 668 |  | `RunFlags`, bits, low | — | always 0 | — | — |
| IR 669 |  | `BatCurrRef`, 0.01 A, low | — | always 0 | — | — |
| IR 670 |  | `GridCurrRef`, 0.1 A, low | — | always 0 | — | — |
| IR 671-899 |  | always 0 | — | always 0 | — | — |
| IR 1000+6k x20 |  | `WarnHistTime1`, 1 , high | — | `WarnHistTime1`, 1 , high | — | — |
| IR 1001+6k x20 |  | `WarnHistTime2`, 1 , high | — | `WarnHistTime2`, 1 , high | — | — |
| IR 1002+6k x20 |  | `WarnHistTime3`, 1 , high | — | `WarnHistTime3`, 1 , high | — | — |
| IR 1003+6k x20 |  | `WarnHistCode`, 1 , high | — | `WarnHistCode`, 1 , high | — | — |
| IR 1004+6k x20 |  | `WarnHistSpare`, 1 , low | — | `WarnHistSpare`, 1 , low | — | — |
| IR 1005+6k x20 |  | `WarnHistSpare`, 1 , low | — | `WarnHistSpare`, 1 , low | — | — |
| IR 5000+30k x4 |  | `PackProtection`, bits, medium | `PackProtection`, bits, medium | `PackProtection`, bits, medium | `PackProtection`, low | — |
| IR 5001+30k x4 |  | `PackAlarm`, bits, medium | `PackAlarm`, bits, medium | `PackAlarm`, bits, medium | `PackAlarm`, low | — |
| IR 5002+30k x4 |  | `PackStatus`, bits, medium | `PackStatus`, bits, medium | `PackStatus`, bits, medium | `PackStatus`, low | — |
| IR 5003+30k x4 |  | `PackCapacity`, 1 Ah, high | `PackCapacity`, 1 Ah, medium | `PackCapacity`, 1 Ah, high | `PackCapacity`, 1 Ah, high | — |
| IR 5004+30k x4 |  | `PackChargeVolt`, 0.1 V, medium | `PackChargeVolt`, 0.1 V, medium | `PackChargeVolt`, 0.1 V, medium | `PackChargeVolt`, 0.1 V, medium | — |
| IR 5005+30k x4 |  | `PackMaxChgCurr`, 0.1 A, medium | `PackMaxChgCurr`, 0.1 A, medium | `PackMaxChgCurr`, 0.1 A, medium | `PackMaxChgCurr`, 0.1 A, medium | — |
| IR 5006+30k x4 |  | `PackMaxDischgCurr`, 0.1 A, medium | `PackMaxDischgCurr`, 0.1 A, medium | `PackMaxDischgCurr`, 0.1 A, medium | `PackMaxDischgCurr`, low | — |
| IR 5007+30k x4 |  | `PackDischgCutVolt`, 0.1 V, medium | `PackDischgCutVolt`, 0.1 V, medium | `PackDischgCutVolt`, 0.1 V, medium | `PackDischgCutVolt`, low | — |
| IR 5008+30k x4 |  | `PackVolt`, 0.01 V, high | `PackVolt`, 0.01 V, high | `PackVolt`, 0.01 V, high | `PackVolt`, 0.01 V, high | — |
| IR 5009+30k x4 |  | `PackCurrent`, 0.1 A, high | `PackCurrent`, 0.1 A, high | `PackCurrent`, 0.1 A, high | `PackCurrent`, 0.1 A, high | — |
| IR 5010+30k x4 |  | `PackSOC_SOH`, 1 %, high | `PackSOC_SOH`, 1 %, high | `PackSOC_SOH`, 1 %, high | `PackSOC_SOH`, 1 %, high | — |
| IR 5011+30k x4 |  | `PackCycles`, 1 count, high | `PackCycles`, 1 count, high | `PackCycles`, 1 count, high | `PackCycles`, 1 count, high | — |
| IR 5012+30k x4 |  | `PackMaxCellTemp`, 0.1 °C, high | `PackMaxCellTemp`, 0.1 °C, high | `PackMaxCellTemp`, 0.1 °C, high | `PackMaxCellTemp`, 0.1 °C, high | — |
| IR 5013+30k x4 |  | `PackMinCellTemp`, 0.1 °C, high | `PackMinCellTemp`, 0.1 °C, high | `PackMinCellTemp`, 0.1 °C, high | `PackMinCellTemp`, 0.1 °C, high | — |
| IR 5014+30k x4 |  | `PackMaxCellVolt`, 0.001 V, high | `PackMaxCellVolt`, 0.001 V, high | `PackMaxCellVolt`, 0.001 V, high | `PackMaxCellVolt`, 0.001 V, high | — |
| IR 5015+30k x4 |  | `PackMinCellVolt`, 0.001 V, high | `PackMinCellVolt`, 0.001 V, high | `PackMinCellVolt`, 0.001 V, high | `PackMinCellVolt`, 0.001 V, high | — |
| IR 5016+30k x4 |  | `PackCellTempSensors`, 1 , high | `PackCellTempSensors`, 1 , high | `PackCellTempSensors`, 1 , high | `PackCellTempSensors`, 1 , high | — |
| IR 5017+30k x4 |  | `PackCellNumbers`, 1 , high | `PackCellNumbers`, 1 , high | `PackCellNumbers`, 1 , high | `PackCellNumbers`, 1 , high | — |
| IR 5018+30k x4 |  | `PackFirmware`, 1 , high | `PackFirmware`, 1 , high | `PackFirmware`, 1 , high | `PackFirmware`, 1 , high | — |
| IR 5019+30k x4 |  | `PackName` word 1 of 8, ASCII, high | `PackName` word 1 of 8, ASCII, high | `PackName` word 1 of 8, ASCII, high | `PackName` word 1 of 8, ASCII, high | — |
| IR 5020+30k x4 |  | `PackName` word 2 of 8, ASCII, high | `PackName` word 2 of 8, ASCII, high | `PackName` word 2 of 8, ASCII, high | `PackName` word 2 of 8, ASCII, high | — |
| IR 5021+30k x4 |  | `PackName` word 3 of 8, ASCII, high | `PackName` word 3 of 8, ASCII, high | `PackName` word 3 of 8, ASCII, high | `PackName` word 3 of 8, ASCII, high | — |
| IR 5022+30k x4 |  | `PackName` word 4 of 8, ASCII, high | `PackName` word 4 of 8, ASCII, high | `PackName` word 4 of 8, ASCII, high | `PackName` word 4 of 8, ASCII, high | — |
| IR 5023+30k x4 |  | `PackName` word 5 of 8, ASCII, high | `PackName` word 5 of 8, ASCII, high | `PackName` word 5 of 8, ASCII, high | `PackName` word 5 of 8, ASCII, high | — |
| IR 5024+30k x4 |  | `PackName` word 6 of 8, ASCII, high | `PackName` word 6 of 8, ASCII, high | `PackName` word 6 of 8, ASCII, high | `PackName` word 6 of 8, ASCII, high | — |
| IR 5025+30k x4 |  | `PackName` word 7 of 8, ASCII, high | `PackName` word 7 of 8, ASCII, high | `PackName` word 7 of 8, ASCII, high | `PackName` word 7 of 8, ASCII, high | — |
| IR 5026+30k x4 |  | `PackName` word 8 of 8, ASCII, high | `PackName` word 8 of 8, ASCII, high | `PackName` word 8 of 8, ASCII, high | `PackName` word 8 of 8, ASCII, high | — |
| HR 0 | 📏 | `ModelLow`, 1 hex, high<br>b0-4 `GridDefaultSel`, medium<br>b5-7 `PowerRatingCode`, high<br>b8-9 `BatteryType`, high<br>b10-14 `LithiumType`, high<br>b10-14 `LeadAcidCapacity`, high<br>b15 `ModelLow_b15`, low | `ModelLow`, 1 hex, high<br>b0-4 `GridDefaultSel`, high<br>b5-7 `PowerRatingCode`, high<br>b8-9 `BatteryType`, high<br>b10-14 `LithiumType`, high<br>b10-14 `LeadAcidCapacity`, high<br>b15 `ModelLow_b15`, — | `ModelLow`, 1 hex, medium<br>b0-4 `GridDefaultSel`, low<br>b5-7 `PowerRatingCode`, low<br>b8-9 `BatteryType`, high<br>b10-14 `LithiumType`, high<br>b10-14 `LeadAcidCapacity`, high<br>b15 `ModelLow_b15`, low | `ModelLow`, 1 hex, high<br>b0-4 `GridDefaultSel`, low<br>b5-7 `PowerRatingCode`, high<br>b8-9 `BatteryType`, high<br>b10-14 `LithiumType`, high<br>b10-14 `LeadAcidCapacity`, medium<br>b15 `ModelLow_b15`, low | `ModelLow`, 1 hex, low<br>b0-4 `GridDefaultSel`, low<br>b5-7 `PowerRatingCode`, n/a (inherited)<br>b8-9 `BatteryType`, n/a (inherited)<br>b10-14 `LithiumType`, n/a (inherited)<br>b10-14 `LeadAcidCapacity`, n/a (inherited)<br>b15 `ModelLow_b15`, low |
| HR 1 | 📏 | `ModelHigh`, 1 hex, high<br>b0 `AFCIPollEn`, medium<br>b1-2 `MeterBrand`, low<br>b3 `ModelHigh_b3`, low<br>b15 `ModelHigh_b15`, low | `ModelHigh`, 1 hex, high<br>b0 `AFCIPollEn`, high<br>b1-2 `MeterBrand`, high<br>b3 `ModelHigh_b3`, high<br>b15 `ModelHigh_b15`, — | `ModelHigh`, 1 hex, medium<br>b0 `AFCIPollEn`, low<br>b1-2 `MeterBrand`, low<br>b3 `ModelHigh_b3`, medium<br>b15 `ModelHigh_b15`, low | `ModelHigh`, 1 hex, high<br>b0 `AFCIPollEn`, low<br>b1-2 `MeterBrand`, low<br>b3 `ModelHigh_b3`, high<br>b15 `ModelHigh_b15`, low | `ModelHigh`, 1 hex, low<br>b0 `AFCIPollEn`, low<br>b1-2 `MeterBrand`, n/a (inherited)<br>b3 `ModelHigh_b3`, low<br>b15 `ModelHigh_b15`, low |
| HR 2 |  | `SN` word 1 of 5, ASCII, very high | `SN` word 1 of 5, ASCII, very high | `SN` word 1 of 5, ASCII, very high | `SN` word 1 of 5, ASCII, low | `SN` word 1 of 5, ASCII, high |
| HR 3 |  | `SN` word 2 of 5, ASCII, very high | `SN` word 2 of 5, ASCII, very high | `SN` word 2 of 5, ASCII, very high | `SN` word 2 of 5, ASCII, low | `SN` word 2 of 5, ASCII, high |
| HR 4 |  | `SN` word 3 of 5, ASCII, very high | `SN` word 3 of 5, ASCII, very high | `SN` word 3 of 5, ASCII, very high | `SN` word 3 of 5, ASCII, low | `SN` word 3 of 5, ASCII, high |
| HR 5 |  | `SN` word 4 of 5, ASCII, very high | `SN` word 4 of 5, ASCII, very high | `SN` word 4 of 5, ASCII, very high | `SN` word 4 of 5, ASCII, low | `SN` word 4 of 5, ASCII, high |
| HR 6 |  | `SN` word 5 of 5, ASCII, very high | `SN` word 5 of 5, ASCII, very high | `SN` word 5 of 5, ASCII, very high | `SN` word 5 of 5, ASCII, low | `SN` word 5 of 5, ASCII, high |
| HR 7 |  | `FWCode` low word, ASCII, high | `FWCode` low word, ASCII, high | `FWCode` low word, ASCII, high | `FWCode` low word, ASCII, high | `FWCode` low word, ASCII, high |
| HR 8 |  | `FWCode` high word, ASCII, high | `FWCode` high word, ASCII, high | `FWCode` high word, ASCII, high | `FWCode` high word, ASCII, high | `FWCode` high word, ASCII, high |
| HR 9 | 📏 | b0-7 `SlaveVer`, n/a (not served)<br>b8-15 `ComVer`, 1 hex, medium | b0-7 `SlaveVer`, 1 , medium<br>b8-15 `ComVer`, 1 hex, medium | b0-7 `SlaveVer`, 1 , high<br>b8-15 `ComVer`, 1 hex, high | b0-7 `SlaveVer`, 1 , low<br>b8-15 `ComVer`, 1 hex, high | b0-7 `SlaveVer`, 1 , n/a (unused)<br>b8-15 `ComVer`, 1 hex, medium |
| HR 10 |  | b0-7 `CntlVer`, 1 , high<br>b8-15 `FWVer`, 1 , low | b0-7 `CntlVer`, 1 , high<br>b8-15 `FWVer`, 1 , low | b0-7 `CntlVer`, 1 , high<br>b8-15 `FWVer`, 1 , low | b0-7 `CntlVer`, 1 , high<br>b8-15 `FWVer`, 1 , low | b0-7 `CntlVer`, 1 , n/a (unused)<br>b8-15 `FWVer`, 1 , low |
| HR 11 |  | b0 `ResetSetting_EnergyRecordClr`, command, medium<br>b1 `ResetSetting_AlltoDefault`, command, high<br>b2 `ResetSetting_AdjRatioClr`, command, medium<br>b3 `ResetSetting_FaultRecordClr`, command, medium<br>b4 `ResetSetting_MonitorData`, command, n/a (unused)<br>b5 `ResetSetting_BMSChgSWOn`, command, n/a (unused)<br>b6 `ResetSetting_BMSDischgSWOn`, command, n/a (unused)<br>b7 `ResetSetting_InvReboot`, command, high<br>b8-15 `ResetSetting_rsvd`, n/a (unused) | b0 `ResetSetting_EnergyRecordClr`, command, medium<br>b1 `ResetSetting_AlltoDefault`, command, high<br>b2 `ResetSetting_AdjRatioClr`, command, medium<br>b3 `ResetSetting_FaultRecordClr`, command, medium<br>b4 `ResetSetting_MonitorData`, command, low<br>b5 `ResetSetting_BMSChgSWOn`, command, low<br>b6 `ResetSetting_BMSDischgSWOn`, command, low<br>b7 `ResetSetting_InvReboot`, command, very high<br>b8-15 `ResetSetting_rsvd`, low | b0 `ResetSetting_EnergyRecordClr`, command, medium<br>b1 `ResetSetting_AlltoDefault`, command, high<br>b2 `ResetSetting_AdjRatioClr`, command, medium<br>b3 `ResetSetting_FaultRecordClr`, command, medium<br>b4 `ResetSetting_MonitorData`, command, n/a (unused)<br>b5 `ResetSetting_BMSChgSWOn`, command, n/a (unused)<br>b6 `ResetSetting_BMSDischgSWOn`, command, n/a (unused)<br>b7 `ResetSetting_InvReboot`, command, high<br>b8-15 `ResetSetting_rsvd`, n/a (unused) | b0 `ResetSetting_EnergyRecordClr`, command, medium<br>b1 `ResetSetting_AlltoDefault`, command, high<br>b2 `ResetSetting_AdjRatioClr`, command, medium<br>b3 `ResetSetting_FaultRecordClr`, command, medium<br>b4 `ResetSetting_MonitorData`, command, n/a (unused)<br>b5 `ResetSetting_BMSChgSWOn`, command, n/a (unused)<br>b6 `ResetSetting_BMSDischgSWOn`, command, n/a (unused)<br>b7 `ResetSetting_InvReboot`, command, high<br>b8-15 `ResetSetting_rsvd`, n/a (unused) | b0 `ResetSetting_EnergyRecordClr`, command, medium<br>b1 `ResetSetting_AlltoDefault`, command, high<br>b2 `ResetSetting_AdjRatioClr`, command, low<br>b3 `ResetSetting_FaultRecordClr`, command, low<br>b4 `ResetSetting_MonitorData`, command, n/a (inherited)<br>b5 `ResetSetting_BMSChgSWOn`, command, n/a (inherited)<br>b6 `ResetSetting_BMSDischgSWOn`, command, n/a (inherited)<br>b7 `ResetSetting_InvReboot`, command, medium<br>b8-15 `ResetSetting_rsvd`, n/a (inherited) |
| HR 12 | 📏 | b0-7 `Time_Year`, 1 year, very high<br>b8-15 `Time_Month`, 1 month, very high | b0-7 `Time_Year`, 1 year, very high<br>b8-15 `Time_Month`, 1 month, very high | b0-7 `Time_Year`, 1 year, very high<br>b8-15 `Time_Month`, 1 month, very high | b0-7 `Time_Year`, 1 year, high<br>b8-15 `Time_Month`, 1 month, high | b0-7 `Time_Year`, 1 year, high<br>b8-15 `Time_Month`, 1 month, high |
| HR 13 | 📏 | b0-7 `Time_Date`, 1 day, very high<br>b8-15 `Time_Hour`, 1 h, very high | b0-7 `Time_Date`, 1 day, very high<br>b8-15 `Time_Hour`, 1 h, very high | b0-7 `Time_Date`, 1 day, very high<br>b8-15 `Time_Hour`, 1 h, very high | b0-7 `Time_Date`, 1 day, high<br>b8-15 `Time_Hour`, 1 h, high | b0-7 `Time_Date`, 1 day, high<br>b8-15 `Time_Hour`, 1 h, high |
| HR 14 | 📏 | b0-7 `Time_Minute`, 1 min, very high<br>b8-15 `Time_Second`, 1 s, very high | b0-7 `Time_Minute`, 1 min, very high<br>b8-15 `Time_Second`, 1 s, very high | b0-7 `Time_Minute`, 1 min, very high<br>b8-15 `Time_Second`, 1 s, very high | b0-7 `Time_Minute`, 1 min, high<br>b8-15 `Time_Second`, 1 s, medium | b0-7 `Time_Minute`, 1 min, high<br>b8-15 `Time_Second`, 1 s, high |
| HR 15 |  | `ComAddr`, 1 , medium | `ComAddr`, 1 , very high | `ComAddr`, 1 , medium | `ComAddr`, 1 , medium | `ComAddr`, 1 , medium |
| HR 16 |  | `Language`, 1 , n/a (unused) | `Language`, 1 , n/a (unused) | `Language`, 1 , n/a (unused) | `Language`, 1 , n/a (unused) | `Language`, n/a (inherited) |
| HR 17 |  | … | … | … | … | `ServiceFlag`, 1 , low |
| HR 18 |  | … | … | … | … | `FactoryTest`, 1 , low |
| HR 19 | 📏 | … | … | … | … | b0-7 `DeviceType`, code, medium<br>b8-15 `BrandCode`, code, low |
| HR 20 | ⚠️ | `PVInputModel`, 1 , high | `PVInputModel`, 1 , very high | `PVInputModel`, 1 , very high | `PVInputModel`, 1 , high | b0-1 `SmartPort1Mode`, 1 , high<br>b2-3 `SmartPort2Mode`, 1 , high<br>b4-5 `SmartPort3Mode`, 1 , high<br>b6-7 `SmartPort4Mode`, 1 , high |
| HR 21 |  | b0 `FuncEn_EPSEn`, n/a (unused)<br>b1 `FuncEn_OVFLoadDerateEn`, low<br>b2 `FuncEn_DRMSEn`, n/a (unused)<br>b3 `FuncEn_LVRTEn`, n/a (unused)<br>b4 `FuncEn_AntiIslandEn`, low<br>b5 `FuncEn_NeutralDetectEn`, n/a (unused)<br>b6 `FuncEn_GridOnPowerSSEn`, low<br>b7 `FuncEn_ACChargeEn`, n/a (unused)<br>b8 `FuncEn_SWSeamlesslyEn`, n/a (unused)<br>b9 `FuncEn_SetToStandby`, very high<br>b10 `FuncEn_ForcedDischgEn`, low<br>b11 `FuncEn_ForcedChgEn`, low<br>b12 `FuncEn_ISOEn`, very high<br>b13 `FuncEn_GFCIEn`, low<br>b14 `FuncEn_DCIEn`, n/a (unused)<br>b15 `FuncEn_FeedInGridEn`, low (user override) | b0 `FuncEn_EPSEn`, very high<br>b1 `FuncEn_OVFLoadDerateEn`, high<br>b2 `FuncEn_DRMSEn`, medium<br>b3 `FuncEn_LVRTEn`, medium<br>b4 `FuncEn_AntiIslandEn`, medium<br>b5 `FuncEn_NeutralDetectEn`, high<br>b6 `FuncEn_GridOnPowerSSEn`, high<br>b7 `FuncEn_ACChargeEn`, very high<br>b8 `FuncEn_SWSeamlesslyEn`, very high<br>b9 `FuncEn_SetToStandby`, very high<br>b10 `FuncEn_ForcedDischgEn`, very high<br>b11 `FuncEn_ForcedChgEn`, high<br>b12 `FuncEn_ISOEn`, medium<br>b13 `FuncEn_GFCIEn`, medium<br>b14 `FuncEn_DCIEn`, medium<br>b15 `FuncEn_FeedInGridEn`, very high | b0 `FuncEn_EPSEn`, n/a (unused)<br>b1 `FuncEn_OVFLoadDerateEn`, low<br>b2 `FuncEn_DRMSEn`, n/a (unused)<br>b3 `FuncEn_LVRTEn`, n/a (unused)<br>b4 `FuncEn_AntiIslandEn`, low<br>b5 `FuncEn_NeutralDetectEn`, low<br>b6 `FuncEn_GridOnPowerSSEn`, low<br>b7 `FuncEn_ACChargeEn`, n/a (unused)<br>b8 `FuncEn_SWSeamlesslyEn`, n/a (unused)<br>b9 `FuncEn_SetToStandby`, high<br>b10 `FuncEn_ForcedDischgEn`, low<br>b11 `FuncEn_ForcedChgEn`, low<br>b12 `FuncEn_ISOEn`, high<br>b13 `FuncEn_GFCIEn`, n/a (unused)<br>b14 `FuncEn_DCIEn`, n/a (unused)<br>b15 `FuncEn_FeedInGridEn`, low (user override) | b0 `FuncEn_EPSEn`, high<br>b1 `FuncEn_OVFLoadDerateEn`, medium<br>b2 `FuncEn_DRMSEn`, medium<br>b3 `FuncEn_LVRTEn`, medium<br>b4 `FuncEn_AntiIslandEn`, medium<br>b5 `FuncEn_NeutralDetectEn`, high<br>b6 `FuncEn_GridOnPowerSSEn`, medium<br>b7 `FuncEn_ACChargeEn`, high<br>b8 `FuncEn_SWSeamlesslyEn`, high<br>b9 `FuncEn_SetToStandby`, high<br>b10 `FuncEn_ForcedDischgEn`, high<br>b11 `FuncEn_ForcedChgEn`, high<br>b12 `FuncEn_ISOEn`, medium<br>b13 `FuncEn_GFCIEn`, medium<br>b14 `FuncEn_DCIEn`, medium<br>b15 `FuncEn_FeedInGridEn`, high | b0 `FuncEn_EPSEn`, n/a (inherited)<br>b1 `FuncEn_OVFLoadDerateEn`, n/a (inherited)<br>b2 `FuncEn_DRMSEn`, n/a (inherited)<br>b3 `FuncEn_LVRTEn`, n/a (inherited)<br>b4 `FuncEn_AntiIslandEn`, n/a (inherited)<br>b5 `FuncEn_NeutralDetectEn`, n/a (inherited)<br>b6 `FuncEn_GridOnPowerSSEn`, n/a (inherited)<br>b7 `FuncEn_ACChargeEn`, n/a (inherited)<br>b8 `FuncEn_SWSeamlesslyEn`, n/a (inherited)<br>b9 `FuncEn_SetToStandby`, n/a (inherited)<br>b10 `FuncEn_ForcedDischgEn`, n/a (inherited)<br>b11 `FuncEn_ForcedChgEn`, n/a (inherited)<br>b12 `FuncEn_ISOEn`, n/a (inherited)<br>b13 `FuncEn_GFCIEn`, n/a (inherited)<br>b14 `FuncEn_DCIEn`, n/a (inherited)<br>b15 `FuncEn_FeedInGridEn`, n/a (inherited) |
| HR 22 |  | — | `StartPVVolt`, 0.1 V, very high | — | `StartPVVolt`, 0.1 V, high | `StartPVVolt`, n/a (inherited) |
| HR 23 |  | `ConnectTime`, 1 s, n/a (unused) | `ConnectTime`, 1 s, high | `ConnectTime`, 1 s, low (user override) | `ConnectTime`, 1 s, medium | `ConnectTime`, n/a (inherited) |
| HR 24 |  | `ReconnectTime`, 1 s, n/a (unused) | `ReconnectTime`, 1 s, very high | `ReconnectTime`, 1 s, low (user override) | `ReconnectTime`, 1 s, medium | `ReconnectTime`, 1 s, medium |
| HR 25 |  | `GridVoltConnLow`, 0.1 V, n/a (unused) | `GridVoltConnLow`, 0.1 V, high | `GridVoltConnLow`, 0.1 V, n/a (unused) | `GridVoltConnLow`, 0.1 V, medium | `GridVoltConnLow`, n/a (inherited) |
| HR 26 |  | `GridVoltConnHigh`, 0.1 V, n/a (unused) | `GridVoltConnHigh`, 0.1 V, high | `GridVoltConnHigh`, 0.1 V, n/a (unused) | `GridVoltConnHigh`, 0.1 V, medium | `GridVoltConnHigh`, n/a (inherited) |
| HR 27 |  | `GridFreqConnLow`, 0.01 Hz, n/a (unused) | `GridFreqConnLow`, 0.01 Hz, high | `GridFreqConnLow`, 0.01 Hz, n/a (unused) | `GridFreqConnLow`, 0.01 Hz, medium | `GridFreqConnLow`, n/a (inherited) |
| HR 28 |  | `GridFreqConnHigh`, 0.01 Hz, n/a (unused) | `GridFreqConnHigh`, 0.01 Hz, high | `GridFreqConnHigh`, 0.01 Hz, n/a (unused) | `GridFreqConnHigh`, 0.01 Hz, medium | `GridFreqConnHigh`, n/a (inherited) |
| HR 29 |  | `GridVoltLimit1Low`, 0.1 V, n/a (unused) | `GridVoltLimit1Low`, 0.1 V, very high | `GridVoltLimit1Low`, 0.1 V, n/a (unused) | `GridVoltLimit1Low`, 0.1 V, medium | `GridVoltLimit1Low`, 0.1 V, medium |
| HR 30 |  | `GridVoltLimit1High`, 0.1 V, n/a (unused) | `GridVoltLimit1High`, 0.1 V, very high | `GridVoltLimit1High`, 0.1 V, n/a (unused) | `GridVoltLimit1High`, 0.1 V, medium | `GridVoltLimit1High`, 0.1 V, medium |
| HR 31 |  | `GridVoltLimit1LowTime`, n/a (unused) | `GridVoltLimit1LowTime`, 0.01 s, very high | `GridVoltLimit1LowTime`, n/a (unused) | `GridVoltLimit1LowTime`, 0.01 s, medium | `GridVoltLimit1LowTime`, 0.01 s, high |
| HR 32 |  | `GridVoltLimit1HighTime`, n/a (unused) | `GridVoltLimit1HighTime`, 0.01 s, very high | `GridVoltLimit1HighTime`, n/a (unused) | `GridVoltLimit1HighTime`, 0.01 s, medium | `GridVoltLimit1HighTime`, 0.01 s, high |
| HR 33 |  | `GridVoltLimit2Low`, 0.1 V, n/a (unused) | `GridVoltLimit2Low`, 0.1 V, very high | `GridVoltLimit2Low`, 0.1 V, n/a (unused) | `GridVoltLimit2Low`, 0.1 V, medium | `GridVoltLimit2Low`, 0.1 V, medium |
| HR 34 |  | `GridVoltLimit2High`, 0.1 V, n/a (unused) | `GridVoltLimit2High`, 0.1 V, very high | `GridVoltLimit2High`, 0.1 V, n/a (unused) | `GridVoltLimit2High`, 0.1 V, medium | `GridVoltLimit2High`, 0.1 V, medium |
| HR 35 |  | `GridVoltLimit2LowTime`, n/a (unused) | `GridVoltLimit2LowTime`, 0.01 s, very high | `GridVoltLimit2LowTime`, n/a (unused) | `GridVoltLimit2LowTime`, 0.01 s, medium | `GridVoltLimit2LowTime`, 0.01 s, high |
| HR 36 |  | `GridVoltLimit2HighTime`, n/a (unused) | `GridVoltLimit2HighTime`, 0.01 s, very high | `GridVoltLimit2HighTime`, n/a (unused) | `GridVoltLimit2HighTime`, 0.01 s, medium | `GridVoltLimit2HighTime`, 0.01 s, high |
| HR 37 |  | `GridVoltLimit3Low`, 0.1 V, n/a (unused) | `GridVoltLimit3Low`, 0.1 V, very high | `GridVoltLimit3Low`, 0.1 V, n/a (unused) | `GridVoltLimit3Low`, 0.1 V, medium | `GridVoltLimit3Low`, 0.1 V, medium |
| HR 38 |  | `GridVoltLimit3High`, 0.1 V, n/a (unused) | `GridVoltLimit3High`, 0.1 V, very high | `GridVoltLimit3High`, 0.1 V, n/a (unused) | `GridVoltLimit3High`, 0.1 V, medium | `GridVoltLimit3High`, 0.1 V, medium |
| HR 39 |  | `GridVoltLimit3LowTime`, n/a (unused) | `GridVoltLimit3LowTime`, 0.01 s, very high | `GridVoltLimit3LowTime`, n/a (unused) | `GridVoltLimit3LowTime`, 0.01 s, medium | `GridVoltLimit3LowTime`, 0.01 s, high |
| HR 40 |  | `GridVoltLimit3HighTime`, n/a (unused) | `GridVoltLimit3HighTime`, 0.01 s, very high | `GridVoltLimit3HighTime`, n/a (unused) | `GridVoltLimit3HighTime`, 0.01 s, medium | `GridVoltLimit3HighTime`, 0.01 s, high |
| HR 41 |  | — | `GridVoltMovAvgHigh`, 0.1 V, high | — | `GridVoltMovAvgHigh`, 0.1 V, medium | `GridVoltMovAvgHigh`, 0.1 V, medium |
| HR 42 |  | `GridFreqLimit1Low`, 0.01 Hz, n/a (unused) | `GridFreqLimit1Low`, 0.01 Hz, very high | `GridFreqLimit1Low`, 0.01 Hz, n/a (unused) | `GridFreqLimit1Low`, 0.01 Hz, medium | `GridFreqLimit1Low`, 0.01 Hz, medium |
| HR 43 |  | `GridFreqLimit1High`, 0.01 Hz, n/a (unused) | `GridFreqLimit1High`, 0.01 Hz, very high | `GridFreqLimit1High`, 0.01 Hz, n/a (unused) | `GridFreqLimit1High`, 0.01 Hz, medium | `GridFreqLimit1High`, 0.01 Hz, medium |
| HR 44 |  | `GridFreqLimit1LowTime`, n/a (unused) | `GridFreqLimit1LowTime`, 0.01 s, very high | `GridFreqLimit1LowTime`, n/a (unused) | `GridFreqLimit1LowTime`, 0.01 s, medium | `GridFreqLimit1LowTime`, 0.01 s, high |
| HR 45 |  | `GridFreqLimit1HighTime`, n/a (unused) | `GridFreqLimit1HighTime`, 0.01 s, very high | `GridFreqLimit1HighTime`, n/a (unused) | `GridFreqLimit1HighTime`, 0.01 s, medium | `GridFreqLimit1HighTime`, 0.01 s, high |
| HR 46 |  | `GridFreqLimit2Low`, 0.01 Hz, n/a (unused) | `GridFreqLimit2Low`, 0.01 Hz, very high | `GridFreqLimit2Low`, 0.01 Hz, n/a (unused) | `GridFreqLimit2Low`, 0.01 Hz, medium | `GridFreqLimit2Low`, 0.01 Hz, medium |
| HR 47 |  | `GridFreqLimit2High`, 0.01 Hz, n/a (unused) | `GridFreqLimit2High`, 0.01 Hz, very high | `GridFreqLimit2High`, 0.01 Hz, n/a (unused) | `GridFreqLimit2High`, 0.01 Hz, medium | `GridFreqLimit2High`, 0.01 Hz, medium |
| HR 48 |  | `GridFreqLimit2LowTime`, n/a (unused) | `GridFreqLimit2LowTime`, 0.01 s, very high | `GridFreqLimit2LowTime`, n/a (unused) | `GridFreqLimit2LowTime`, 0.01 s, medium | `GridFreqLimit2LowTime`, 0.01 s, high |
| HR 49 |  | `GridFreqLimit2HighTime`, n/a (unused) | `GridFreqLimit2HighTime`, 0.01 s, very high | `GridFreqLimit2HighTime`, n/a (unused) | `GridFreqLimit2HighTime`, 0.01 s, medium | `GridFreqLimit2HighTime`, 0.01 s, high |
| HR 50 |  | `GridFreqLimit3Low`, 0.01 Hz, n/a (unused) | `GridFreqLimit3Low`, 0.01 Hz, very high | `GridFreqLimit3Low`, 0.01 Hz, n/a (unused) | `GridFreqLimit3Low`, 0.01 Hz, medium | `GridFreqLimit3Low`, 0.01 Hz, medium |
| HR 51 |  | `GridFreqLimit3High`, 0.01 Hz, n/a (unused) | `GridFreqLimit3High`, 0.01 Hz, very high | `GridFreqLimit3High`, 0.01 Hz, n/a (unused) | `GridFreqLimit3High`, 0.01 Hz, medium | `GridFreqLimit3High`, 0.01 Hz, medium |
| HR 52 |  | `GridFreqLimit3LowTime`, n/a (unused) | `GridFreqLimit3LowTime`, 0.01 s, very high | `GridFreqLimit3LowTime`, n/a (unused) | `GridFreqLimit3LowTime`, 0.01 s, medium | `GridFreqLimit3LowTime`, 0.01 s, high |
| HR 53 |  | `GridFreqLimit3HighTime`, n/a (unused) | `GridFreqLimit3HighTime`, 0.01 s, very high | `GridFreqLimit3HighTime`, n/a (unused) | `GridFreqLimit3HighTime`, 0.01 s, medium | `GridFreqLimit3HighTime`, 0.01 s, high |
| HR 54 |  | — | `MaxQPercentForQV`, 1 %, medium | — | `MaxQPercentForQV`, 1 %, medium | `MaxQPercentForQV`, n/a (inherited) |
| HR 55 |  | — | `V1L`, 0.1 V, medium | — | `V1L`, 0.1 V, medium | `V1L`, n/a (inherited) |
| HR 56 |  | — | `V2L`, 0.1 V, medium | — | `V2L`, 0.1 V, medium | `V2L`, n/a (inherited) |
| HR 57 |  | — | `V1H`, 0.1 V, medium | — | `V1H`, 0.1 V, medium | `V1H`, n/a (inherited) |
| HR 58 |  | — | `V2H`, 0.1 V, medium | — | `V2H`, 0.1 V, medium | `V2H`, n/a (inherited) |
| HR 59 | 📏 | `ReactivePowerCMDType`, n/a (unused) | `ReactivePowerCMDType`, high | `ReactivePowerCMDType`, n/a (unused) | `ReactivePowerCMDType`, medium | `ReactivePowerCMDType`, n/a (inherited) |
| HR 60 |  | `ActivePowerPercentCMD`, 1 %, n/a (unused) | `ActivePowerPercentCMD`, 1 %, high | `ActivePowerPercentCMD`, 1 %, n/a (unused) | `ActivePowerPercentCMD`, 1 %, medium | `ActivePowerPercentCMD`, n/a (inherited) |
| HR 61 |  | `ReactivePowerPercentCMD`, 1 %, n/a (unused) | `ReactivePowerPercentCMD`, 1 %, high | `ReactivePowerPercentCMD`, 1 %, n/a (unused) | `ReactivePowerPercentCMD`, 1 %, medium | `ReactivePowerPercentCMD`, n/a (inherited) |
| HR 62 |  | `PFCMD`, 0.001 , n/a (unused) | `PFCMD`, 0.001 , high | `PFCMD`, 0.001 , n/a (unused) | `PFCMD`, 0.001 , medium | `PFCMD`, n/a (inherited) |
| HR 63 |  | `PowerSoftStartSlope`, 1 ‰/min, n/a (unused) | `PowerSoftStartSlope`, 1 ‰/min, high | `PowerSoftStartSlope`, 1 ‰/min, n/a (unused) | `PowerSoftStartSlope`, 1 ‰/min, medium | `PowerSoftStartSlope`, n/a (inherited) |
| HR 64 |  | `ChargePowerPercentCMD`, 1 %, n/a (unused) | `ChargePowerPercentCMD`, 1 %, medium | `ChargePowerPercentCMD`, 1 %, n/a (unused) | `ChargePowerPercentCMD`, 1 %, n/a (unused) | `ChargePowerPercentCMD`, n/a (inherited) |
| HR 65 |  | `DischgPowerPercentCMD`, 1 %, n/a (unused) | `DischgPowerPercentCMD`, 1 %, medium | `DischgPowerPercentCMD`, 1 %, n/a (unused) | `DischgPowerPercentCMD`, 1 %, medium | `DischgPowerPercentCMD`, n/a (inherited) |
| HR 66 | 📏 | `ACChgPowerCMD`, 1 %, n/a (unused) | `ACChgPowerCMD`, 0.1 kW, very high | `ACChgPowerCMD`, 1 %, n/a (unused) | `ACChgPowerCMD`, 0.1 kW, high | `ACChgPowerCMD`, n/a (inherited) |
| HR 67 |  | — | `ACChgSOCLimit`, 1 %, very high | — | `ACChgSOCLimit`, 1 %, high | `ACChgSOCLimit`, n/a (inherited) |
| HR 68 | 📏 | b0-7 `ACChgStartHour`, 1 h, very high<br>b8-15 `ACChgStartMinute`, 1 min, very high | b0-7 `ACChgStartHour`, 1 h, very high<br>b8-15 `ACChgStartMinute`, 1 min, very high | b0-7 `ACChgStartHour`, 1 h, high<br>b8-15 `ACChgStartMinute`, 1 min, high | b0-7 `ACChgStartHour`, 1 h, high<br>b8-15 `ACChgStartMinute`, 1 min, high | b0-7 `ACChgStartHour`, n/a (inherited)<br>b8-15 `ACChgStartMinute`, n/a (inherited) |
| HR 69 | 📏 | b0-7 `ACChgEndHour`, 1 h, very high<br>b8-15 `ACChgEndMinute`, 1 min, very high | b0-7 `ACChgEndHour`, 1 h, very high<br>b8-15 `ACChgEndMinute`, 1 min, very high | b0-7 `ACChgEndHour`, 1 h, high<br>b8-15 `ACChgEndMinute`, 1 min, high | b0-7 `ACChgEndHour`, 1 h, high<br>b8-15 `ACChgEndMinute`, 1 min, high | b0-7 `ACChgEndHour`, n/a (inherited)<br>b8-15 `ACChgEndMinute`, n/a (inherited) |
| HR 70 | 📏 | b0-7 `ACChgStartHour1`, 1 h, very high<br>b8-15 `ACChgStartMinute1`, 1 min, very high | b0-7 `ACChgStartHour1`, 1 h, very high<br>b8-15 `ACChgStartMinute1`, 1 min, very high | b0-7 `ACChgStartHour1`, 1 h, high<br>b8-15 `ACChgStartMinute1`, 1 min, high | b0-7 `ACChgStartHour1`, 1 h, high<br>b8-15 `ACChgStartMinute1`, 1 min, high | b0-7 `ACChgStartHour1`, n/a (inherited)<br>b8-15 `ACChgStartMinute1`, n/a (inherited) |
| HR 71 | 📏 | b0-7 `ACChgEndHour1`, 1 h, very high<br>b8-15 `ACChgEndMinute1`, 1 min, very high | b0-7 `ACChgEndHour1`, 1 h, very high<br>b8-15 `ACChgEndMinute1`, 1 min, very high | b0-7 `ACChgEndHour1`, 1 h, high<br>b8-15 `ACChgEndMinute1`, 1 min, high | b0-7 `ACChgEndHour1`, 1 h, high<br>b8-15 `ACChgEndMinute1`, 1 min, high | b0-7 `ACChgEndHour1`, n/a (inherited)<br>b8-15 `ACChgEndMinute1`, n/a (inherited) |
| HR 72 | 📏 | b0-7 `ACChgStartHour2`, 1 h, very high<br>b8-15 `ACChgStartMinute2`, 1 min, very high | b0-7 `ACChgStartHour2`, 1 h, very high<br>b8-15 `ACChgStartMinute2`, 1 min, very high | b0-7 `ACChgStartHour2`, 1 h, high<br>b8-15 `ACChgStartMinute2`, 1 min, high | b0-7 `ACChgStartHour2`, 1 h, high<br>b8-15 `ACChgStartMinute2`, 1 min, high | b0-7 `ACChgStartHour2`, n/a (inherited)<br>b8-15 `ACChgStartMinute2`, n/a (inherited) |
| HR 73 | 📏 | b0-7 `ACChgEndHour2`, 1 h, very high<br>b8-15 `ACChgEndMinute2`, 1 min, very high | b0-7 `ACChgEndHour2`, 1 h, very high<br>b8-15 `ACChgEndMinute2`, 1 min, very high | b0-7 `ACChgEndHour2`, 1 h, high<br>b8-15 `ACChgEndMinute2`, 1 min, high | b0-7 `ACChgEndHour2`, 1 h, high<br>b8-15 `ACChgEndMinute2`, 1 min, high | b0-7 `ACChgEndHour2`, n/a (inherited)<br>b8-15 `ACChgEndMinute2`, n/a (inherited) |
| HR 74 |  | — | `ChgFirstPowerCMD`, 0.1 kW, very high | — | `ChgFirstPowerCMD`, 0.1 kW, high | `ChgFirstPowerCMD`, n/a (inherited) |
| HR 75 |  | `ChgFirstSOCLimit`, 1 %, low (user override) | `ChgFirstSOCLimit`, 1 %, very high | `ChgFirstSOCLimit`, 1 %, low (user override) | `ChgFirstSOCLimit`, 1 %, high | `ChgFirstSOCLimit`, n/a (inherited) |
| HR 76 | 📏 | — | b0-7 `ChgFirstStartHour`, 1 h, very high<br>b8-15 `ChgFirstStartMinute`, 1 min, very high | — | b0-7 `ChgFirstStartHour`, 1 h, high<br>b8-15 `ChgFirstStartMinute`, 1 min, high | b0-7 `ChgFirstStartHour`, n/a (inherited)<br>b8-15 `ChgFirstStartMinute`, n/a (inherited) |
| HR 77 | 📏 | — | b0-7 `ChgFirstEndHour`, 1 h, very high<br>b8-15 `ChgFirstEndMinute`, 1 min, very high | — | b0-7 `ChgFirstEndHour`, 1 h, high<br>b8-15 `ChgFirstEndMinute`, 1 min, high | b0-7 `ChgFirstEndHour`, n/a (inherited)<br>b8-15 `ChgFirstEndMinute`, n/a (inherited) |
| HR 78 | 📏 | — | b0-7 `ChgFirstStartHour1`, 1 h, very high<br>b8-15 `ChgFirstStartMinute1`, 1 min, very high | — | b0-7 `ChgFirstStartHour1`, 1 h, high<br>b8-15 `ChgFirstStartMinute1`, 1 min, high | b0-7 `ChgFirstStartHour1`, n/a (inherited)<br>b8-15 `ChgFirstStartMinute1`, n/a (inherited) |
| HR 79 | 📏 | — | b0-7 `ChgFirstEndHour1`, 1 h, very high<br>b8-15 `ChgFirstEndMinute1`, 1 min, very high | — | b0-7 `ChgFirstEndHour1`, 1 h, high<br>b8-15 `ChgFirstEndMinute1`, 1 min, high | b0-7 `ChgFirstEndHour1`, n/a (inherited)<br>b8-15 `ChgFirstEndMinute1`, n/a (inherited) |
| HR 80 | 📏 | — | b0-7 `ChgFirstStartHour2`, 1 h, very high<br>b8-15 `ChgFirstStartMinute2`, 1 min, very high | — | b0-7 `ChgFirstStartHour2`, 1 h, high<br>b8-15 `ChgFirstStartMinute2`, 1 min, high | b0-7 `ChgFirstStartHour2`, n/a (inherited)<br>b8-15 `ChgFirstStartMinute2`, n/a (inherited) |
| HR 81 | 📏 | — | b0-7 `ChgFirstEndHour2`, 1 h, very high<br>b8-15 `ChgFirstEndMinute2`, 1 min, very high | — | b0-7 `ChgFirstEndHour2`, 1 h, high<br>b8-15 `ChgFirstEndMinute2`, 1 min, high | b0-7 `ChgFirstEndHour2`, n/a (inherited)<br>b8-15 `ChgFirstEndMinute2`, n/a (inherited) |
| HR 82 |  | — | `ForcedDischgPowerCMD`, 0.1 kW, very high | — | `ForcedDischgPowerCMD`, 0.1 kW, high | `ForcedDischgPowerCMD`, n/a (inherited) |
| HR 83 |  | — | `ForcedDischgSOCLimit`, 1 %, very high | — | `ForcedDischgSOCLimit`, 1 %, high | `ForcedDischgSOCLimit`, n/a (inherited) |
| HR 84 | 📏 | — | b0-7 `ForcedDischgStartHour`, 1 h, very high<br>b8-15 `ForcedDischgStartMinute`, 1 min, very high | — | b0-7 `ForcedDischgStartHour`, 1 h, high<br>b8-15 `ForcedDischgStartMinute`, 1 min, high | b0-7 `ForcedDischgStartHour`, n/a (inherited)<br>b8-15 `ForcedDischgStartMinute`, n/a (inherited) |
| HR 85 | 📏 | — | b0-7 `ForcedDischgEndHour`, 1 h, very high<br>b8-15 `ForcedDischgEndMinute`, 1 min, very high | — | b0-7 `ForcedDischgEndHour`, 1 h, high<br>b8-15 `ForcedDischgEndMinute`, 1 min, high | b0-7 `ForcedDischgEndHour`, n/a (inherited)<br>b8-15 `ForcedDischgEndMinute`, n/a (inherited) |
| HR 86 | 📏 | — | b0-7 `ForcedDischgStartHour1`, 1 h, very high<br>b8-15 `ForcedDischgStartMinute1`, 1 min, very high | — | b0-7 `ForcedDischgStartHour1`, 1 h, high<br>b8-15 `ForcedDischgStartMinute1`, 1 min, high | b0-7 `ForcedDischgStartHour1`, n/a (inherited)<br>b8-15 `ForcedDischgStartMinute1`, n/a (inherited) |
| HR 87 | 📏 | — | b0-7 `ForcedDischgEndHour1`, 1 h, very high<br>b8-15 `ForcedDischgEndMinute1`, 1 min, very high | — | b0-7 `ForcedDischgEndHour1`, 1 h, high<br>b8-15 `ForcedDischgEndMinute1`, 1 min, high | b0-7 `ForcedDischgEndHour1`, n/a (inherited)<br>b8-15 `ForcedDischgEndMinute1`, n/a (inherited) |
| HR 88 | 📏 | — | b0-7 `ForcedDischgStartHour2`, 1 h, very high<br>b8-15 `ForcedDischgStartMinute2`, 1 min, very high | — | b0-7 `ForcedDischgStartHour2`, 1 h, high<br>b8-15 `ForcedDischgStartMinute2`, 1 min, high | b0-7 `ForcedDischgStartHour2`, n/a (inherited)<br>b8-15 `ForcedDischgStartMinute2`, n/a (inherited) |
| HR 89 | 📏 | — | b0-7 `ForcedDischgEndHour2`, 1 h, very high<br>b8-15 `ForcedDischgEndMinute2`, 1 min, very high | — | b0-7 `ForcedDischgEndHour2`, 1 h, high<br>b8-15 `ForcedDischgEndMinute2`, 1 min, high | b0-7 `ForcedDischgEndHour2`, n/a (inherited)<br>b8-15 `ForcedDischgEndMinute2`, n/a (inherited) |
| HR 90 | 📏 | `EPSVoltageSet`, 1 V, high | `EPSVoltageSet`, 1 V, high | `EPSVoltageSet`, 1 V, very high | `EPSVoltageSet`, 1 V, high | `EPSVoltageSet`, n/a (inherited) |
| HR 91 |  | `EPSFreqSet`, 1 Hz, very high | `EPSFreqSet`, 1 Hz, very high | `EPSFreqSet`, 1 Hz, very high | `EPSFreqSet`, 1 Hz, high | `EPSFreqSet`, n/a (inherited) |
| HR 92 |  | — | `LockInGridVForPFCurve`, 0.1 V, medium | — | `LockInGridVForPFCurve`, 0.1 V, medium | `LockInGridVForPFCurve`, n/a (inherited) |
| HR 93 |  | — | `LockOutGridVForPFCurve`, 0.1 V, medium | — | `LockOutGridVForPFCurve`, 0.1 V, medium | `LockOutGridVForPFCurve`, n/a (inherited) |
| HR 94 |  | — | `LockInPowerForQVCurve`, 1 %, medium | — | `LockInPowerForQVCurve`, 1 %, medium | `LockInPowerForQVCurve`, n/a (inherited) |
| HR 95 |  | — | `LockOutPowerForQVCurve`, 1 %, medium | — | `LockOutPowerForQVCurve`, 1 %, medium | `LockOutPowerForQVCurve`, n/a (inherited) |
| HR 96 | 📏 | — | `DelayTimeForQVCurve`, 1 s or mains cycles, medium | — | `DelayTimeForQVCurve`, 1 s, medium | `DelayTimeForQVCurve`, n/a (inherited) |
| HR 97 | 📏 | — | `DelayTimeForOverFDerate`, 1 4 ms or 0.5 ms, medium | — | `DelayTimeForOverFDerate`, 1 mains cycles, medium | `DelayTimeForOverFDerate`, n/a (inherited) |
| HR 98 |  | … | … | … | … | `LeftoverWord98`, n/a (inherited) |
| HR 99 |  | `ChargeVoltRef_holding`, 0.1 V, very high | `ChargeVoltRef_holding`, 0.1 V, very high | `ChargeVoltRef_holding`, 0.1 V, very high | `ChargeVoltRef_holding`, 0.1 V, high | `ChargeVoltRef_holding`, n/a (inherited) |
| HR 100 |  | `CutVoltForDischg`, 0.1 V, very high | `CutVoltForDischg`, 0.1 V, very high | `CutVoltForDischg`, 0.1 V, very high | `CutVoltForDischg`, 0.1 V, high | `CutVoltForDischg`, n/a (inherited) |
| HR 101 |  | `ChargeCurr`, 1 A, very high | `ChargeCurr`, 1 A, very high | `ChargeCurr`, 1 A, very high | `ChargeCurr`, 1 A, high | `ChargeCurr`, n/a (inherited) |
| HR 102 |  | `DischgCurr`, 1 A, very high | `DischgCurr`, 1 A, very high | `DischgCurr`, 1 A, very high | `DischgCurr`, 1 A, high | `DischgCurr`, n/a (inherited) |
| HR 103 | 📏 | `MaxBackFlow`, 1 %, low (user override) | `MaxBackFlow`, 0.1 kW, very high | `MaxBackFlow`, low (user override) | `MaxBackFlow`, 0.1 kW, high | `MaxBackFlow`, n/a (inherited) |
| HR 104 |  | — | `DischgChgSWCMD`, 1 , low | — | `DischgChgSWCMD`, low | `DischgChgSWCMD`, n/a (inherited) |
| HR 105 |  | `EOD`, 1 %, very high | `EOD`, 1 %, very high | `EOD`, 1 %, very high | `EOD`, 1 %, high | `EOD`, n/a (inherited) |
| HR 106 |  | `TemprLowerLimitDischg`, 0.1 °C, n/a (unused) | `TemprLowerLimitDischg`, 0.1 °C, medium | `TemprLowerLimitDischg`, 0.1 °C, n/a (unused) | `TemprLowerLimitDischg`, 0.1 °C, medium | `TemprLowerLimitDischg`, n/a (inherited) |
| HR 107 |  | `TemprUpperLimitDischg`, 0.1 °C, n/a (unused) | `TemprUpperLimitDischg`, 0.1 °C, medium | `TemprUpperLimitDischg`, 0.1 °C, n/a (unused) | `TemprUpperLimitDischg`, 0.1 °C, medium | `TemprUpperLimitDischg`, n/a (inherited) |
| HR 108 |  | `TemprLowerLimitChg`, 0.1 °C, n/a (unused) | `TemprLowerLimitChg`, 0.1 °C, medium | `TemprLowerLimitChg`, 0.1 °C, n/a (unused) | `TemprLowerLimitChg`, 0.1 °C, medium | `TemprLowerLimitChg`, n/a (inherited) |
| HR 109 |  | `TemprUpperLimitChg`, 0.1 °C, n/a (unused) | `TemprUpperLimitChg`, 0.1 °C, medium | `TemprUpperLimitChg`, 0.1 °C, n/a (unused) | `TemprUpperLimitChg`, 0.1 °C, medium | `TemprUpperLimitChg`, n/a (inherited) |
| HR 110 | ⚠️ | b0 `FunctionEn1_ubPVGridOffEn`, very high<br>b1 `FunctionEn1_ubFastZeroExport`, n/a (unused)<br>b2 `FunctionEn1_ubMicroGridEn`, n/a (unused)<br>b3 `FunctionEn1_ubBatShared`, very high<br>b4 `FunctionEn1_ubChgLastEn`, n/a (unused)<br>b5-6 `FunctionEn1_CTSampleRatio`, high<br>b7 `FunctionEn1_b7`, high<br>b10 `FunctionEn1_b10`, low (user override)<br>b12-13 `FunctionEn1_PVCTSampleRatio`, n/a (unused)<br>b14 `FunctionEn1_b14`, high<br>b15 `FunctionEn1_b15`, high | b0 `FunctionEn1_ubPVGridOffEn`, very high<br>b1 `FunctionEn1_ubFastZeroExport`, very high<br>b2 `FunctionEn1_ubMicroGridEn`, very high<br>b3 `FunctionEn1_ubBatShared`, very high<br>b4 `FunctionEn1_ubChgLastEn`, very high<br>b5-6 `FunctionEn1_CTSampleRatio`, very high<br>b7 `GeneratorTestRun`, low<br>b10 `FunctionEn1_b10`, low<br>b12-13 `CTSampleRatio_high`, high<br>b14 `OffGridMode`, high<br>b15 `FunctionEn1_b15`, low | b0 `FunctionEn1_ubPVGridOffEn`, high<br>b1 `FunctionEn1_ubFastZeroExport`, n/a (unused)<br>b2 `FunctionEn1_ubMicroGridEn`, n/a (unused)<br>b3 `FunctionEn1_ubBatShared`, high<br>b4 `FunctionEn1_ubChgLastEn`, n/a (unused)<br>b5-6 `FunctionEn1_CTSampleRatio`, high (user override)<br>b7 `FunctionEn1_b7`, high<br>b10 `FunctionEn1_b10`, low (user override)<br>b12-13 `FunctionEn1_PVCTSampleRatio`, n/a (unused)<br>b14 `FunctionEn1_b14`, high<br>b15 `FunctionEn1_b15`, high | b0 `FunctionEn1_ubPVGridOffEn`, medium<br>b1 `FunctionEn1_ubFastZeroExport`, high<br>b2 `FunctionEn1_ubMicroGridEn`, high<br>b3 `FunctionEn1_ubBatShared`, medium<br>b4 `FunctionEn1_ubChgLastEn`, high<br>b5-6 `FunctionEn1_CTSampleRatio`, high<br>b7 `GeneratorTestRun`, low<br>b10 `FunctionEn1_b10`, low<br>b12-13 `CTSampleRatio_high`, low<br>b14 `OffGridMode`, high<br>b15 `FunctionEn1_b15`, low | b0 `FunctionEn1_ubPVGridOffEn`, n/a (inherited)<br>b1 `FunctionEn1_ubFastZeroExport`, n/a (inherited)<br>b2 `FunctionEn1_ubMicroGridEn`, medium<br>b3 `FunctionEn1_ubBatShared`, n/a (inherited)<br>b4 `FunctionEn1_ubChgLastEn`, n/a (inherited)<br>b5-6 `FunctionEn1_CTSampleRatio`, n/a (inherited)<br>b7 `FunctionEn1_b7`, n/a (inherited)<br>b10 `FunctionEn1_b10`, n/a (inherited)<br>b12-13 `FunctionEn1_PVCTSampleRatio`, n/a (inherited)<br>b14 `FunctionEn1_b14`, n/a (inherited)<br>b15 `FunctionEn1_b15`, n/a (inherited) |
| HR 111 |  | … | … | … | … | `HistoryDays`, 1 days, low |
| HR 112 | 📏 | `SetSystemType`, 1 , very high | `SetSystemType`, 1 , very high | `SetSystemType`, 1 , very high | `SetSystemType`, 1 , high | `SetSystemType`, n/a (inherited) |
| HR 113 |  | `SetComposedPhase`, 1 , very high | `SetComposedPhase`, 1 , very high | `SetComposedPhase`, 1 , very high | `SetComposedPhase`, 1 , high | `SetComposedPhase`, n/a (inherited) |
| HR 114 |  | — | `ClearFunction`, 1 , high | — | `ClearFunction`, 1 , medium | `ClearFunction`, n/a (inherited) |
| HR 115 |  | — | `OVFDerateStartPoint`, 0.01 Hz, medium | — | `OVFDerateStartPoint`, 0.01 Hz, medium | `OVFDerateStartPoint`, n/a (inherited) |
| HR 116 |  | — | `PtoUserStartdischg`, 1 W, very high | — | `PtoUserStartdischg`, 1 W, high | `PtoUserStartdischg`, n/a (inherited) |
| HR 117 |  | … | … | … | … | `LeftoverWord117`, n/a (inherited) |
| HR 118 |  | — | `VbatStartDerating`, 0.1 V, very high | — | `VbatStartDerating`, 0.1 V, medium | `VbatStartDerating`, n/a (inherited) |
| HR 119 |  | `wCT_PowerOffset`, 1 W, very high | `wCT_PowerOffset`, 1 W, high | `wCT_PowerOffset`, 1 W, very high | `wCT_PowerOffset`, 1 W, high | `wCT_PowerOffset`, n/a (inherited) |
| HR 120 | ⚠️ | b0 `stSysEnable_HalfHourACChrStartEn`, n/a (unused)<br>b1-3 `stSysEnable_ACChargeType`, very high<br>b4-5 `stSysEnable_DischgCtrlType`, very high<br>b6 `stSysEnable_OnGridEODType`, low<br>b7 `stSysEnable_GenChargeType`, very high | b0 `stSysEnable_HalfHourACChrStartEn`, low<br>b1-3 `ACChargeWaitForStart`, high<br>b4-5 `stSysEnable_DischgCtrlType`, low<br>b6 `stSysEnable_OnGridEODType`, low<br>b7 `stSysEnable_GenChargeType`, low | b0 `stSysEnable_HalfHourACChrStartEn`, n/a (unused)<br>b1-3 `stSysEnable_ACChargeType`, very high<br>b4-5 `stSysEnable_DischgCtrlType`, very high<br>b6 `stSysEnable_OnGridEODType`, low<br>b7 `stSysEnable_GenChargeType`, very high | b0 `stSysEnable_HalfHourACChrStartEn`, n/a (unused)<br>b1-3 `stSysEnable_ACChargeType`, high<br>b4-5 `stSysEnable_DischgCtrlType`, n/a (unused)<br>b6 `stSysEnable_OnGridEODType`, n/a (unused)<br>b7 `stSysEnable_GenChargeType`, n/a (unused) | b0 `stSysEnable_HalfHourACChrStartEn`, n/a (inherited)<br>b1-3 `stSysEnable_ACChargeType`, n/a (inherited)<br>b4-5 `stSysEnable_DischgCtrlType`, n/a (inherited)<br>b6 `stSysEnable_OnGridEODType`, n/a (inherited)<br>b7 `stSysEnable_GenChargeType`, n/a (inherited) |
| HR 121 |  | — | `Q2_QV`, medium | — | `Q2_QV`, 1 %, medium | `Q2_QV`, n/a (inherited) |
| HR 122 |  | … | … | … | … | `LeftoverWord122`, n/a (inherited) |
| HR 123 |  | … | … | … | … | `RegionFlags`, bits, low |
| HR 124 |  | — | `OVFDerateEndPoint`, 0.01 Hz, medium | — | `OVFDerateEndPoint`, 0.01 Hz, medium | `OVFDerateEndPoint`, n/a (inherited) |
| HR 125 |  | `SOCLowLimitForEPSDischg`, 1 %, very high | `SOCLowLimitForEPSDischg`, 1 %, very high | `SOCLowLimitForEPSDischg`, 1 %, very high | `SOCLowLimitForEPSDischg`, 1 %, high | `SOCLowLimitForEPSDischg`, n/a (inherited) |
| HR 126 |  | `OptimalChg_DisChg_Time0_7`, 1 , medium | `OptimalChg_DisChg_Time0_7`, 1 , medium | `OptimalChg_DisChg_Time0_7`, 1 , medium | `OptimalChg_DisChg_Time0_7`, 1 , medium | `OptimalChg_DisChg_Time0_7`, n/a (inherited) |
| HR 127 |  | `OptimalChg_DisChg_Time8_15`, 1 , medium | `OptimalChg_DisChg_Time8_15`, 1 , medium | `OptimalChg_DisChg_Time8_15`, 1 , medium | `OptimalChg_DisChg_Time8_15`, 1 , medium | `OptimalChg_DisChg_Time8_15`, n/a (inherited) |
| HR 128 |  | `OptimalChg_DisChg_Time16_23`, 1 , medium | `OptimalChg_DisChg_Time16_23`, 1 , medium | `OptimalChg_DisChg_Time16_23`, 1 , medium | `OptimalChg_DisChg_Time16_23`, 1 , medium | `OptimalChg_DisChg_Time16_23`, n/a (inherited) |
| HR 129 |  | `OptimalChg_DisChg_Time24_31`, 1 , medium | `OptimalChg_DisChg_Time24_31`, 1 , medium | `OptimalChg_DisChg_Time24_31`, 1 , medium | `OptimalChg_DisChg_Time24_31`, 1 , medium | `OptimalChg_DisChg_Time24_31`, n/a (inherited) |
| HR 130 |  | `OptimalChg_DisChg_Time32_39`, 1 , medium | `OptimalChg_DisChg_Time32_39`, 1 , medium | `OptimalChg_DisChg_Time32_39`, 1 , medium | `OptimalChg_DisChg_Time32_39`, 1 , medium | `OptimalChg_DisChg_Time32_39`, n/a (inherited) |
| HR 131 |  | `OptimalChg_DisChg_Time40_47`, 1 , medium | `OptimalChg_DisChg_Time40_47`, 1 , medium | `OptimalChg_DisChg_Time40_47`, 1 , medium | `OptimalChg_DisChg_Time40_47`, 1 , medium | `OptimalChg_DisChg_Time40_47`, n/a (inherited) |
| HR 132 |  | — | b0-7 `BatCellVoltLow`, 0.1 V, medium<br>b8-15 `BatCellVoltHigh`, 0.1 V, medium | — | b0-7 `BatCellVoltLow`, 0.1 V, medium<br>b8-15 `BatCellVoltHigh`, 0.1 V, medium | b0-7 `BatCellVoltLow`, n/a (inherited)<br>b8-15 `BatCellVoltHigh`, n/a (inherited) |
| HR 133 |  | b0-7 `BatCellSerialNum`, 1 , n/a (unused)<br>b8-15 `BatCellParaNum`, 1 , n/a (unused) | b0-7 `BatCellSerialNum`, 1 , medium<br>b8-15 `BatCellParaNum`, 1 , n/a (unused) | b0-7 `BatCellSerialNum`, 1 , medium<br>b8-15 `BatCellParaNum`, 1 , high | b0-7 `BatCellSerialNum`, 1 , medium<br>b8-15 `BatCellParaNum`, 1 , n/a (unused) | b0-7 `BatCellSerialNum`, n/a (inherited)<br>b8-15 `BatCellParaNum`, n/a (inherited) |
| HR 134 |  | — | `UVFDerateStartPoint`, 0.01 Hz, medium | — | `UVFDerateStartPoint`, 0.01 Hz, medium | `UVFDerateStartPoint`, n/a (inherited) |
| HR 135 |  | — | `UVFDerateEndPoint`, 0.01 Hz, medium | — | `UVFDerateEndPoint`, 0.01 Hz, medium | `UVFDerateEndPoint`, n/a (inherited) |
| HR 136 |  | — | `OVFDerateRatio`, 1 %Pm/Hz, medium | — | `OVFDerateRatio`, % of rated power per 0.6 Hz, medium | `OVFDerateRatio`, n/a (inherited) |
| HR 137 |  | — | `SpecLoadCompensate`, 1 W, low | — | `SpecLoadCompensate`, 1 W, low | — |
| HR 138-143 |  | — | — | — | — | — |
| HR 144 |  | `FloatChargeVolt`, 0.1 V, very high | `FloatChargeVolt`, 0.1 V, very high | `FloatChargeVolt`, 0.1 V, very high | `FloatChargeVolt`, 0.1 V, high | `FloatChargeVolt`, n/a (inherited) |
| HR 145 |  | — | — | — | — | — |
| HR 146 |  | `LineMode`, 1 , very high | — | `LineMode`, 1 , very high | — | — |
| HR 147 |  | `BatteryCapacity`, 1 Ah, very high | — | `BatteryCapacity`, 1 Ah, very high | — | — |
| HR 148 |  | `BatteryNominalVoltage`, 0.1 V, n/a (unused) | — | `BatteryNominalVoltage`, 0.1 V, n/a (unused) | — | — |
| HR 149 |  | `EqualizationVolt`, 0.1 V, high | — | `EqualizationVolt`, 0.1 V, high | — | — |
| HR 150 |  | `EqualizationInterval`, 1 d, high | — | `EqualizationInterval`, 1 d, high | — | — |
| HR 151 |  | `EqualizationTime`, 1 h, high | — | `EqualizationTime`, 1 h, high | — | — |
| HR 152 | 📏 | b0-7 `ACFirstStartHour`, 1 h, very high<br>b8-15 `ACFirstStartMinute`, 1 min, very high | — | b0-7 `ACFirstStartHour`, 1 h, very high<br>b8-15 `ACFirstStartMinute`, 1 min, very high | — | — |
| HR 153 | 📏 | b0-7 `ACFirstEndHour`, 1 h, very high<br>b8-15 `ACFirstEndMinute`, 1 min, very high | — | b0-7 `ACFirstEndHour`, 1 h, very high<br>b8-15 `ACFirstEndMinute`, 1 min, very high | — | — |
| HR 154 | 📏 | b0-7 `ACFirstStartHour1`, 1 h, very high<br>b8-15 `ACFirstStartMinute1`, 1 min, very high | — | b0-7 `ACFirstStartHour1`, 1 h, very high<br>b8-15 `ACFirstStartMinute1`, 1 min, very high | — | — |
| HR 155 | 📏 | b0-7 `ACFirstEndHour1`, 1 h, very high<br>b8-15 `ACFirstEndMinute1`, 1 min, very high | — | b0-7 `ACFirstEndHour1`, 1 h, very high<br>b8-15 `ACFirstEndMinute1`, 1 min, very high | — | — |
| HR 156 | 📏 | b0-7 `ACFirstStartHour2`, 1 h, very high<br>b8-15 `ACFirstStartMinute2`, 1 min, very high | — | b0-7 `ACFirstStartHour2`, 1 h, very high<br>b8-15 `ACFirstStartMinute2`, 1 min, very high | — | — |
| HR 157 | 📏 | b0-7 `ACFirstEndHour2`, 1 h, very high<br>b8-15 `ACFirstEndMinute2`, 1 min, very high | — | b0-7 `ACFirstEndHour2`, 1 h, very high<br>b8-15 `ACFirstEndMinute2`, 1 min, very high | — | — |
| HR 158 |  | `ACChgStartVolt`, 0.1 V, very high | `ACChgStartVolt`, 0.1 V, very high | `ACChgStartVolt`, 0.1 V, very high | `ACChgStartVolt`, 0.1 V, high | `ACChgStartVolt`, n/a (inherited) |
| HR 159 |  | `ACChgEndVolt`, 0.1 V, very high | `ACChgEndVolt`, 0.1 V, very high | `ACChgEndVolt`, 0.1 V, very high | `ACChgEndVolt`, 0.1 V, high | `ACChgEndVolt`, n/a (inherited) |
| HR 160 |  | `ACChgStartSOC`, 1 %, very high | `ACChgStartSOC`, 1 %, very high | `ACChgStartSOC`, 1 %, very high | `ACChgStartSOC`, 1 %, high | `ACChgStartSOC`, n/a (inherited) |
| HR 161 |  | `ACChgEndSOC`, 1 %, very high | — | `ACChgEndSOC`, 1 %, very high | — | — |
| HR 162 |  | `BatLowVoltage`, 0.1 V, very high | — | `BatLowVoltage`, 0.1 V, very high | — | — |
| HR 163 |  | — | — | — | — | — |
| HR 164 |  | `BatLowSOC`, 1 %, very high | — | `BatLowSOC`, 1 %, very high | — | — |
| HR 165-167 |  | — | — | — | — | — |
| HR 168 |  | `ACChgBatCurrent`, 1 A, very high | — | `ACChgBatCurrent`, 1 A, very high | — | — |
| HR 169 |  | `OngridEOD_Voltage`, 0.1 V, very high | `OngridEOD_Voltage`, 0.1 V, very high | `OngridEOD_Voltage`, 0.1 V, very high | `OngridEOD_Voltage`, 0.1 V, high | `OngridEOD_Voltage`, n/a (inherited) |
| HR 170 |  | `RelayOverrideCmd`, bits, low | `RelayOverrideCmd`, bits, low | `RelayOverrideCmd`, bits, low | `RelayOverrideCmd`, bits, low | `RelayOverrideCmd`, bits, low |
| HR 171-175 |  | — | — | — | — | — |
| HR 176 | 📏 | `MaxGridInputPower`, 0.1 kW, high | `MaxGridInputPower`, 0.1 kW, high | `MaxGridInputPower`, 0.1 kW, high (user override) | `MaxGridInputPower`, 0.1 kW, high | `MaxGridInputPower`, n/a (inherited) |
| HR 177 | 📏 | `GenRatePower`, 1 W, very high | `GenRatePower`, 0.1 kW, very high | `GenRatePower`, 1 W, very high | `GenRatePower`, 0.1 kW, high | `GenRatePower`, 0.1 kW, high |
| HR 178 | 📏 | b0 `Fan1Slope`, 1 , high<br>b1-7 `Fan1MaxSpeed`, 1 %, high<br>b8 `Fan2Slope`, 1 , high<br>b9-15 `Fan2MaxSpeed`, 1 %, high | — | b0 `Fan1Slope`, 1 , high<br>b1-7 `Fan1MaxSpeed`, 1 %, very high<br>b8 `Fan2Slope`, 1 , high<br>b9-15 `Fan2MaxSpeed`, 1 %, very high | — | — |
| HR 179 | ⚠️ | b0 `ACCTDirection`, medium<br>b1 `PVCTDirection`, n/a (unused)<br>b2 `AFCIAlarmClr`, very high<br>b3 `BatWakeupEn`, n/a (unused)<br>b4 `VoltWattEn`, n/a (unused)<br>b5 `TriptimeUnit`, n/a (unused)<br>b6 `ActPowerCMDEn`, n/a (unused)<br>b7 `GridPeakShavingEn`, n/a (unused)<br>b8 `GenBoostEn`, high<br>b9 `ACChgOperatingMode`, low<br>b10 `DischgOperatingMode`, low<br>b11 `ACCoupleEn`, high<br>b12 `PVArcEn`, high<br>b13 `SmartLoadEn`, high<br>b14 `RSDDisable`, high<br>b15 `GridAlwaysOn`, high | b0 `ACCTDirection`, very high<br>b1 `PVCTDirection`, low<br>b2 `AFCIAlarmClr`, very high<br>b3 `ExportPVOnly`, high<br>b4 `VoltWattEn`, medium<br>b5 `TriptimeUnit`, medium<br>b6 `ActPowerCMDEn`, low<br>b7 `GridPeakShavingEn`, high<br>b8 `GenBoostEn`, high<br>b9 `ACChgOperatingMode`, high<br>b10 `DischgOperatingMode`, high<br>b11 `ACCoupleEn`, high<br>b12 `PVArcEn`, high<br>b13 `SmartLoadEn`, high<br>b14 `RSDDisable`, high<br>b15 `GridAlwaysOn`, high | b0 `ACCTDirection`, medium<br>b1 `PVCTDirection`, n/a (unused)<br>b2 `AFCIAlarmClr`, high<br>b3 `BatWakeupEn`, n/a (unused)<br>b4 `VoltWattEn`, n/a (unused)<br>b5 `TriptimeUnit`, n/a (unused)<br>b6 `ActPowerCMDEn`, n/a (unused)<br>b7 `GridPeakShavingEn`, n/a (unused)<br>b8 `GenBoostEn`, high<br>b9 `ACChgOperatingMode`, n/a (unused)<br>b10 `DischgOperatingMode`, n/a (unused)<br>b11 `ACCoupleEn`, high<br>b12 `PVArcEn`, high<br>b13 `SmartLoadEn`, high<br>b14 `RSDDisable`, high<br>b15 `GridAlwaysOn`, high | b0 `ACCTDirection`, high<br>b1 `PVCTDirection`, low<br>b2 `AFCIAlarmClr`, high<br>b3 `ExportPVOnly`, high<br>b4 `VoltWattEn`, medium<br>b5 `TriptimeUnit`, medium<br>b6 `ActPowerCMDEn`, medium<br>b7 `GridPeakShavingEn`, high<br>b8 `GenBoostEn`, high<br>b9 `ACChgOperatingMode`, medium<br>b10 `DischgOperatingMode`, low<br>b11 `ACCoupleEn`, high<br>b12 `PVArcEn`, high<br>b13 `SmartLoadEn`, high<br>b14 `RSDDisable`, high<br>b15 `GridAlwaysOn`, high | b0 `ACCTDirection`, n/a (inherited)<br>b1 `PVCTDirection`, n/a (inherited)<br>b2 `AFCIAlarmClr`, n/a (inherited)<br>b3 `BatWakeupEn`, n/a (inherited)<br>b4 `VoltWattEn`, n/a (inherited)<br>b5 `TriptimeUnit`, high<br>b6 `ActPowerCMDEn`, n/a (inherited)<br>b7 `GridPeakShavingEn`, n/a (inherited)<br>b8 `GenBoostEn`, n/a (inherited)<br>b9 `ACChgOperatingMode`, high<br>b10 `DischgOperatingMode`, high<br>b11 `ACCoupleEn`, n/a (inherited)<br>b12 `PVArcEn`, n/a (inherited)<br>b13 `SmartLoadEn`, n/a (inherited)<br>b14 `RSDDisable`, n/a (inherited)<br>b15 `GridAlwaysOn`, n/a (inherited) |
| HR 180 |  | `AFCIArcThreshold`, 1 , medium | `AFCIArcThreshold`, 1 , n/a (unused) | `AFCIArcThreshold`, 1 , medium | `AFCIArcThreshold`, low | `AFCIArcThreshold`, n/a (inherited) |
| HR 181 |  | — | `VoltWatt_V1`, 0.1 V, medium | — | `VoltWatt_V1`, 0.1 V, medium | `VoltWatt_V1`, n/a (inherited) |
| HR 182 |  | — | `VoltWatt_V2`, 0.1 V, medium | — | `VoltWatt_V2`, 0.1 V, medium | `VoltWatt_V2`, n/a (inherited) |
| HR 183 |  | — | `VoltWatt_DelayTime`, 1 mains cycles, medium | — | `VoltWatt_DelayTime`, mains cycles, medium | `VoltWatt_DelayTime`, n/a (inherited) |
| HR 184 |  | — | `VoltWatt_P2`, 1 %, medium | — | `VoltWatt_P2`, 1 %, medium | `VoltWatt_P2`, n/a (inherited) |
| HR 185 |  | — | `Vref_QV`, 0.1 V, n/a (unused) | — | `Vref_QV`, 0.1 V, medium | `Vref_QV`, n/a (inherited) |
| HR 186 |  | — | `Vref_filtertime`, 1 s, medium | — | `Vref_filtertime`, 1 s, medium | `Vref_filtertime`, n/a (inherited) |
| HR 187 | ⚠️ | — | `Q3_QP`, 1 %, medium | — | `Q3_QV`, 1 %, medium | `Q3_QV`, n/a (inherited) |
| HR 188 |  | — | `Q4_QV`, 1 %, n/a (unused) | — | `Q4_QV`, 1 %, low | `Q4_QV`, n/a (inherited) |
| HR 189 |  | — | `P1_QP`, 1 %, medium | — | `P1_QP`, 1 %, medium | `P1_QP`, n/a (inherited) |
| HR 190 |  | — | `P2_QP`, 1 %, medium | — | `P2_QP`, 1 %, medium | `P2_QP`, n/a (inherited) |
| HR 191 |  | — | `P3_QP`, 1 %, medium | — | `P3_QP`, 1 %, medium | `P3_QP`, n/a (inherited) |
| HR 192 |  | — | `P4_QP`, 1 %, n/a (unused) | — | `P4_QP`, 1 %, n/a (unused) | `P4_QP`, n/a (inherited) |
| HR 193 |  | — | `UVFIncreaseRatio`, 1 %Pm/Hz, medium | — | `UVFIncreaseRatio`, % of rated power per 0.6 Hz, medium | `UVFIncreaseRatio`, n/a (inherited) |
| HR 194 |  | `GenChgStartVolt`, 0.1 V, very high | `GenChgStartVolt`, 0.1 V, very high | `GenChgStartVolt`, 0.1 V, very high | `GenChgStartVolt`, 0.1 V, high | `GenChgStartVolt`, 0.1 V, high |
| HR 195 |  | `GenChgEndVolt`, 0.1 V, very high | `GenChgEndVolt`, 0.1 V, very high | `GenChgEndVolt`, 0.1 V, very high | `GenChgEndVolt`, 0.1 V, high | `GenChgEndVolt`, 0.1 V, high |
| HR 196 |  | `GenChgStartSOC`, 1 %, very high | `GenChgStartSOC`, 1 %, very high | `GenChgStartSOC`, 1 %, very high | `GenChgStartSOC`, 1 %, high | `GenChgStartSOC`, 1 %, high |
| HR 197 |  | `GenChgEndSOC`, 1 %, very high | `GenChgEndSOC`, 1 %, very high | `GenChgEndSOC`, 1 %, very high | `GenChgEndSOC`, 1 %, high | `GenChgEndSOC`, 1 %, high |
| HR 198 |  | `MaxGenChgBatCurr`, 1 A, very high | `MaxGenChgBatCurr`, 1 A, very high | `MaxGenChgBatCurr`, 1 A, very high | `MaxGenChgBatCurr`, 1 A, high | `MaxGenChgBatCurr`, 1 A, high |
| HR 199-200 |  | — | not assessed | — | not assessed | — |
| HR 201 |  | `PVChgFirstStopVolt`, 0.1 V, low (user override) | `PVChgFirstStopVolt`, 0.1 V, high | `PVChgFirstStopVolt`, 0.1 V, low (user override) | `PVChgFirstStopVolt`, 0.1 V, high | `PVChgFirstStopVolt`, n/a (inherited) |
| HR 202 |  | — | `ForcedDischgStopVolt`, 0.1 V, high | — | `ForcedDischgStopVolt`, 0.1 V, high | `ForcedDischgStopVolt`, n/a (inherited) |
| HR 203 |  | — | `GridRegulation`, high | — | `GridRegulation`, high name, conflict unit | `GridRegulation`, low |
| HR 204 |  | `BatCapacityMirror`, 1 Ah, high | `BatCapacityMirror`, 1 Ah, high | `BatCapacityMirror`, 1 Ah, high | `BatCapacityMirror`, 1 Ah, medium | `BatCapacityMirror`, n/a (inherited) |
| HR 205 |  | — | `GridType`, high | — | `GridType`, high | `GridType`, low |
| HR 206 |  | — | `PeakShavingPower1`, 0.1 kW, high | — | `PeakShavingPower1`, 0.1 kW, high | `PeakShavingPower1`, n/a (inherited) |
| HR 207 |  | — | `PeakShavingStartSOC1`, 1 %, high | — | `PeakShavingStartSOC1`, 1 %, high | `PeakShavingStartSOC1`, n/a (inherited) |
| HR 208 |  | — | `PeakShavingStartVolt1`, 0.1 V, high | — | `PeakShavingStartVolt1`, 0.1 V, high | `PeakShavingStartVolt1`, n/a (inherited) |
| HR 209 | 📏 | — | b0-7 `PeakShavingT1StartHour`, 1 h, high<br>b8-15 `PeakShavingT1StartMinute`, 1 min, high | — | b0-7 `PeakShavingT1StartHour`, 1 h, high<br>b8-15 `PeakShavingT1StartMinute`, 1 min, high | b0-7 `PeakShavingT1StartHour`, n/a (inherited)<br>b8-15 `PeakShavingT1StartMinute`, n/a (inherited) |
| HR 210 | 📏 | — | b0-7 `PeakShavingT1EndHour`, 1 h, high<br>b8-15 `PeakShavingT1EndMinute`, 1 min, high | — | b0-7 `PeakShavingT1EndHour`, 1 h, high<br>b8-15 `PeakShavingT1EndMinute`, 1 min, high | b0-7 `PeakShavingT1EndHour`, n/a (inherited)<br>b8-15 `PeakShavingT1EndMinute`, n/a (inherited) |
| HR 211 | 📏 | — | b0-7 `PeakShavingT2StartHour`, 1 h, high<br>b8-15 `PeakShavingT2StartMinute`, 1 min, high | — | b0-7 `PeakShavingT2StartHour`, 1 h, high<br>b8-15 `PeakShavingT2StartMinute`, 1 min, high | b0-7 `PeakShavingT2StartHour`, n/a (inherited)<br>b8-15 `PeakShavingT2StartMinute`, n/a (inherited) |
| HR 212 | 📏 | — | b0-7 `PeakShavingT2EndHour`, 1 h, high<br>b8-15 `PeakShavingT2EndMinute`, 1 min, high | — | b0-7 `PeakShavingT2EndHour`, 1 h, high<br>b8-15 `PeakShavingT2EndMinute`, 1 min, high | b0-7 `PeakShavingT2EndHour`, n/a (inherited)<br>b8-15 `PeakShavingT2EndMinute`, n/a (inherited) |
| HR 213 |  | `SmartLoadStartVolt`, 0.1 V, high | `SmartLoadStartVolt`, 0.1 V, high | `SmartLoadStartVolt`, 0.1 V, high | `SmartLoadStartVolt`, 0.1 V, high | `SmartLoadStartVolt`, n/a (inherited) |
| HR 214 |  | `SmartLoadEndVolt`, 0.1 V, high | `SmartLoadEndVolt`, 0.1 V, high | `SmartLoadEndVolt`, 0.1 V, high | `SmartLoadEndVolt`, 0.1 V, high | `SmartLoadEndVolt`, n/a (inherited) |
| HR 215 |  | `SmartLoadStartSOC`, 1 %, high | `SmartLoadStartSOC`, 1 %, high | `SmartLoadStartSOC`, 1 %, high | `SmartLoadStartSOC`, 1 %, high | `SmartLoadStartSOC`, n/a (inherited) |
| HR 216 |  | `SmartLoadEndSOC`, 1 %, high | `SmartLoadEndSOC`, 1 %, high | `SmartLoadEndSOC`, 1 %, high | `SmartLoadEndSOC`, 1 %, high | `SmartLoadEndSOC`, n/a (inherited) |
| HR 217 |  | `SmartLoadStartPVPower`, 0.1 kW, high | `SmartLoadStartPVPower`, 0.1 kW, high | `SmartLoadStartPVPower`, 0.1 kW, high | `SmartLoadStartPVPower`, 0.1 kW, high | `SmartLoadStartPVPower`, n/a (inherited) |
| HR 218 |  | — | `PeakShavingStartSOC2`, 1 %, high | — | `PeakShavingStartSOC2`, 1 %, high | `PeakShavingStartSOC2`, n/a (inherited) |
| HR 219 |  | — | `PeakShavingStartVolt2`, 0.1 V, high | — | `PeakShavingStartVolt2`, 0.1 V, high | `PeakShavingStartVolt2`, n/a (inherited) |
| HR 220 |  | `ACCoupleStartSOC`, 1 %, high | `ACCoupleStartSOC`, 1 %, high | `ACCoupleStartSOC`, 1 %, high | `ACCoupleStartSOC`, 1 %, high | `ACCoupleStartSOC`, n/a (inherited) |
| HR 221 |  | `ACCoupleEndSOC`, 1 %, high | `ACCoupleEndSOC`, 1 %, high | `ACCoupleEndSOC`, 1 %, high | `ACCoupleEndSOC`, 1 %, high | `ACCoupleEndSOC`, n/a (inherited) |
| HR 222 |  | `ACCoupleStartVolt`, 0.1 V, high | `ACCoupleStartVolt`, 0.1 V, high | `ACCoupleStartVolt`, 0.1 V, high | `ACCoupleStartVolt`, 0.1 V, high | `ACCoupleStartVolt`, n/a (inherited) |
| HR 223 |  | `ACCoupleEndVolt`, 0.1 V, high | `ACCoupleEndVolt`, 0.1 V, high | `ACCoupleEndVolt`, 0.1 V, high | `ACCoupleEndVolt`, 0.1 V, high | `ACCoupleEndVolt`, n/a (inherited) |
| HR 224 | ⚠️ | `HoldWord224`, 1 , n/a (unused) | `HoldWord224`, 1 , low | `HoldWord224`, 1 , n/a (unused) | `HoldWord224`, low | b0 `GenSOCVoltEnable`, 1 , high |
| HR 225 | ⚠️ | `HoldWord225`, 1 , n/a (unused) | `LCDServicePassword`, 1 , medium | `HoldWord225`, 1 , n/a (unused) | `HoldWord225`, n/a (unused) | `GenRemoteStart`, 1 , high |
| HR 226 | ⚠️ | b2 `GridCTConnection`, high<br>b3 `RunWithoutGrid`, n/a (unused)<br>b4 `NPEConnectInner`, high<br>b5 `ForceStandby`, low<br>b6 `OfflineTimeoutEn`, low<br>b15 `GenQuickChargeStart`, medium | b2 `GridCTConnection`, low<br>b3 `RunWithoutGrid`, high<br>b4 `NPEConnectInner`, low<br>b7 `ParaSettingsSync`, medium<br>b10 `GridBossEnable`, high<br>b15 `GenQuickChargeStart`, low | b2 `GridCTConnection`, high<br>b3 `RunWithoutGrid`, low<br>b4 `NPEConnectInner`, high<br>b5 `ForceStandby`, low<br>b6 `OfflineTimeoutEn`, low<br>b15 `GenQuickChargeStart`, low | b2 `GridCTConnection`, low<br>b3 `RunWithoutGrid`, low<br>b4 `NPEConnectInner`, low<br>b7 `ParaSettingsSync`, low<br>b10 `GridBossEnable`, high<br>b15 `GenQuickChargeStart`, low | `GenWarmUpTime`, 1 s, high |
| HR 227 | ⚠️ | `SystemChargeSOCLimit`, 1 %, high | `SystemChargeSOCLimit`, 1 %, high | `SystemChargeSOCLimit`, 1 %, high | `SystemChargeSOCLimit`, 1 %, high | `GenCoolDownTime`, 1 s, high |
| HR 228 | ⚠️ | `SystemChargeVoltLimit`, 0.1 V, high | `SystemChargeVoltLimit`, 0.1 V, high | `SystemChargeVoltLimit`, 0.1 V, high | `SystemChargeVoltLimit`, 0.1 V, high | `GenRemoteOffTime`, 1 min, high |
| HR 229 | ⚠️ | `OfflineTimeout`, 0.1 h, low | — | `OfflineTimeout`, 0.1 h, low | — | b0-3 `SmartLoadEnable`, bits, high<br>b4-7 `SmartLoadGridAlwaysOn`, bits, high<br>b8-11 `ACCoupleEnable`, bits, high<br>b12-15 `SheddingEnable`, bits, high |
| HR 230-231 |  | — | not assessed | — | not assessed | b0-7 `SmartLoadStartSOC`, 1 %, high<br>b8-15 `SmartLoadEndSOC`, 1 %, high |
| HR 232 | ⚠️ | — | `PeakShavingPower2`, 0.1 kW, high | — | `PeakShavingPower2`, 0.1 kW, high | b0-7 `SmartLoadStartSOC`, 1 %, high<br>b8-15 `SmartLoadEndSOC`, 1 %, high |
| HR 233 | ⚠️ | — | b0 `QuickChargeEnable`, high<br>b1 `BatteryBackupCharge`, high | — | b0 `QuickChargeEnable`, high | b0-7 `SmartLoadStartSOC`, 1 %, high<br>b8-15 `SmartLoadEndSOC`, 1 %, high |
| HR 234 | ⚠️ | `QuickChargeMinutes`, 1 min, high | `QuickChargeMinutes`, 1 min, high | `QuickChargeMinutes`, 1 min, high | `QuickChargeMinutes`, 1 min, high | `SmartLoadStartVolt`, 0.1 V, high |
| HR 235 |  | — | not assessed | — | not assessed | `SmartLoadEndVolt`, 0.1 V, high |
| HR 236 | ⚠️ | — | `AbsorptionEndCurrent`, 1 %, low | — | not assessed | `SmartLoadStartVolt`, 0.1 V, high |
| HR 237 | ⚠️ | `GenCoolTime`, 0.1 min, high | `GenCoolTime`, 0.1 min, high | `GenCoolTime`, 0.1 min, high (user override) | `GenCoolTime`, 0.1 min, high | `SmartLoadEndVolt`, 0.1 V, high |
| HR 238 |  | — | not assessed | — | not assessed | `SmartLoadStartVolt`, 0.1 V, high |
| HR 239 |  | — | not assessed | — | not assessed | `SmartLoadEndVolt`, 0.1 V, high |
| HR 240 |  | — | not assessed | — | not assessed | `SmartLoadStartVolt`, 0.1 V, high |
| HR 241 | ⚠️ | — | `HoldWord241`, low | — | not assessed | `SmartLoadEndVolt`, 0.1 V, high |
| HR 242 | ⚠️ | — | `NeutralFaultVolt`, 0.1 V, low | — | not assessed | b0-7 `ACCoupleStartSOC`, 1 %, high<br>b8-15 `ACCoupleEndSOC`, 1 %, high |
| HR 243-245 |  | — | not assessed | — | not assessed | b0-7 `ACCoupleStartSOC`, 1 %, high<br>b8-15 `ACCoupleEndSOC`, 1 %, high |
| HR 246 | ⚠️ | b0 `Fan3Slope`, n/a (unused)<br>b1-7 `Fan3MaxSpeed`, 1 %, n/a (unused)<br>b8 `Fan4Slope`, high<br>b9-15 `Fan4MaxSpeed`, 1 %, high | — | — | — | `ACCoupleStartVolt`, 0.1 V, high |
| HR 247 | ⚠️ | b0 `Fan5Slope`, high<br>b1-7 `Fan5MaxSpeed`, 1 %, high | b0 `Fan5Slope`, n/a (not served)<br>b1-7 `Fan5MaxSpeed`, n/a (not served) | b0 `Fan5Slope`, n/a (not served)<br>b1-7 `Fan5MaxSpeed`, n/a (not served) | b0 `Fan5Slope`, n/a (not served)<br>b1-7 `Fan5MaxSpeed`, n/a (not served) | `ACCoupleEndVolt`, 0.1 V, high |
| HR 248 |  | — | not assessed | — | not assessed | `ACCoupleStartVolt`, 0.1 V, high |
| HR 249 |  | — | not assessed | — | not assessed | `ACCoupleEndVolt`, 0.1 V, high |
| HR 250 |  | — | not assessed | — | not assessed | `ACCoupleStartVolt`, 0.1 V, high |
| HR 251 |  | — | not assessed | — | not assessed | `ACCoupleEndVolt`, 0.1 V, high |
| HR 252 |  | — | not assessed | — | not assessed | `ACCoupleStartVolt`, 0.1 V, high |
| HR 253 | ⚠️ | `RecoveryThresholdSOC`, 1 %, high name, medium default | — | `RecoveryThresholdSOC`, 1 %, high | `RecoveryThresholdSOC`, 1 %, n/a (unused) | `ACCoupleEndVolt`, 0.1 V, high |
| HR 254 | ⚠️ | `RecoveryThresholdVolt`, 0.1 V, high name, medium default | — | `RecoveryThresholdVolt`, 0.1 V, high | `RecoveryThresholdVolt`, n/a (unused) | `SheddingStartPVPower`, 0.1 kW, high |
| HR 255 | ⚠️ | `HoldWord255`, 1 , n/a (unused) | — | `HoldWord255`, 1 , n/a (unused) | — | `SheddingStartPVPower`, 0.1 kW, high |
| HR 256 | ⚠️ | b0-7 `GenT1StartHour`, 1 h, high<br>b8-15 `GenT1StartMinute`, 1 min, high | — | b0-7 `GenT1StartHour`, 1 h, medium<br>b8-15 `GenT1StartMinute`, 1 min, medium | b0-7 `GenT1StartHour`, 1 h, high<br>b8-15 `GenT1StartMinute`, 1 min, high | `SheddingStartPVPower`, 0.1 kW, high |
| HR 257 | ⚠️ | b0-7 `GenT1EndHour`, 1 h, high<br>b8-15 `GenT1EndMinute`, 1 min, high | — | b0-7 `GenT1EndHour`, 1 h, medium<br>b8-15 `GenT1EndMinute`, 1 min, medium | b0-7 `GenT1EndHour`, 1 h, high<br>b8-15 `GenT1EndMinute`, 1 min, high | `SheddingStartPVPower`, 0.1 kW, high |
| HR 258 | ⚠️ | b0-7 `GenT2StartHour`, 1 h, high<br>b8-15 `GenT2StartMinute`, 1 min, high | — | b0-7 `GenT2StartHour`, 1 h, medium<br>b8-15 `GenT2StartMinute`, 1 min, medium | b0-7 `GenT2StartHour`, 1 h, high<br>b8-15 `GenT2StartMinute`, 1 min, high | b0-7 `SheddingStartSOC`, 1 %, high<br>b8-15 `SheddingEndSOC`, 1 %, high |
| HR 259 | ⚠️ | b0-7 `GenT2EndHour`, 1 h, high<br>b8-15 `GenT2EndMinute`, 1 min, high | — | b0-7 `GenT2EndHour`, 1 h, medium<br>b8-15 `GenT2EndMinute`, 1 min, medium | b0-7 `GenT2EndHour`, 1 h, high<br>b8-15 `GenT2EndMinute`, 1 min, high | b0-7 `SheddingStartSOC`, 1 %, high<br>b8-15 `SheddingEndSOC`, 1 %, high |
| HR 260-261 |  | … | … | … | … | b0-7 `SheddingStartSOC`, 1 %, high<br>b8-15 `SheddingEndSOC`, 1 %, high |
| HR 262 |  | … | … | … | … | `SheddingStartVolt`, 0.1 V, high |
| HR 263 |  | … | … | … | … | `SheddingEndVolt`, 0.1 V, high |
| HR 264 |  | … | … | … | … | `SheddingStartVolt`, 0.1 V, high |
| HR 265 |  | … | … | … | … | `SheddingEndVolt`, 0.1 V, high |
| HR 266 |  | … | … | … | … | `SheddingStartVolt`, 0.1 V, high |
| HR 267 |  | … | … | … | … | `SheddingEndVolt`, 0.1 V, high |
| HR 268 |  | … | … | … | … | `SheddingStartVolt`, 0.1 V, high |
| HR 269 |  | … | … | … | … | `SheddingEndVolt`, 0.1 V, high |
| HR 270 | 📏 | … | … | … | … | b0-7 `SmartLoadT1StartHour`, 1 h, high<br>b8-15 `SmartLoadT1StartMinute`, 1 min, high |
| HR 271 | 📏 | … | … | … | … | b0-7 `SmartLoadT1EndHour`, 1 h, high<br>b8-15 `SmartLoadT1EndMinute`, 1 min, high |
| HR 272 | 📏 | … | … | … | … | b0-7 `SmartLoadT2StartHour`, 1 h, high<br>b8-15 `SmartLoadT2StartMinute`, 1 min, high |
| HR 273 | 📏 | … | … | … | … | b0-7 `SmartLoadT2EndHour`, 1 h, high<br>b8-15 `SmartLoadT2EndMinute`, 1 min, high |
| HR 274 | 📏 | … | … | … | … | b0-7 `SmartLoadT3StartHour`, 1 h, high<br>b8-15 `SmartLoadT3StartMinute`, 1 min, high |
| HR 275 | 📏 | … | … | … | … | b0-7 `SmartLoadT3EndHour`, 1 h, high<br>b8-15 `SmartLoadT3EndMinute`, 1 min, high |
| HR 276 | 📏 | … | … | … | … | b0-7 `SmartLoadT1StartHour`, 1 h, high<br>b8-15 `SmartLoadT1StartMinute`, 1 min, high |
| HR 277 | 📏 | … | … | … | … | b0-7 `SmartLoadT1EndHour`, 1 h, high<br>b8-15 `SmartLoadT1EndMinute`, 1 min, high |
| HR 278 | 📏 | … | … | … | … | b0-7 `SmartLoadT2StartHour`, 1 h, high<br>b8-15 `SmartLoadT2StartMinute`, 1 min, high |
| HR 279 | 📏 | … | … | … | … | b0-7 `SmartLoadT2EndHour`, 1 h, high<br>b8-15 `SmartLoadT2EndMinute`, 1 min, high |
| HR 280 | 📏 | … | … | … | … | b0-7 `SmartLoadT3StartHour`, 1 h, high<br>b8-15 `SmartLoadT3StartMinute`, 1 min, high |
| HR 281 | 📏 | … | … | … | … | b0-7 `SmartLoadT3EndHour`, 1 h, high<br>b8-15 `SmartLoadT3EndMinute`, 1 min, high |
| HR 282 | 📏 | … | … | … | … | b0-7 `SmartLoadT1StartHour`, 1 h, high<br>b8-15 `SmartLoadT1StartMinute`, 1 min, high |
| HR 283 | 📏 | … | … | … | … | b0-7 `SmartLoadT1EndHour`, 1 h, high<br>b8-15 `SmartLoadT1EndMinute`, 1 min, high |
| HR 284 | 📏 | … | … | … | … | b0-7 `SmartLoadT2StartHour`, 1 h, high<br>b8-15 `SmartLoadT2StartMinute`, 1 min, high |
| HR 285 | 📏 | … | … | … | … | b0-7 `SmartLoadT2EndHour`, 1 h, high<br>b8-15 `SmartLoadT2EndMinute`, 1 min, high |
| HR 286 | 📏 | … | … | … | … | b0-7 `SmartLoadT3StartHour`, 1 h, high<br>b8-15 `SmartLoadT3StartMinute`, 1 min, high |
| HR 287 | 📏 | … | … | … | … | b0-7 `SmartLoadT3EndHour`, 1 h, high<br>b8-15 `SmartLoadT3EndMinute`, 1 min, high |
| HR 288 | 📏 | … | … | … | … | b0-7 `SmartLoadT1StartHour`, 1 h, high<br>b8-15 `SmartLoadT1StartMinute`, 1 min, high |
| HR 289 | 📏 | … | … | … | … | b0-7 `SmartLoadT1EndHour`, 1 h, high<br>b8-15 `SmartLoadT1EndMinute`, 1 min, high |
| HR 290 | 📏 | … | … | … | … | b0-7 `SmartLoadT2StartHour`, 1 h, high<br>b8-15 `SmartLoadT2StartMinute`, 1 min, high |
| HR 291 | 📏 | … | … | … | … | b0-7 `SmartLoadT2EndHour`, 1 h, high<br>b8-15 `SmartLoadT2EndMinute`, 1 min, high |
| HR 292 | 📏 | … | … | … | … | b0-7 `SmartLoadT3StartHour`, 1 h, high<br>b8-15 `SmartLoadT3StartMinute`, 1 min, high |
| HR 293 | 📏 | … | … | … | … | b0-7 `SmartLoadT3EndHour`, 1 h, high<br>b8-15 `SmartLoadT3EndMinute`, 1 min, high |
| HR 294 | 📏 | … | … | … | … | b0-7 `ACCoupleT1StartHour`, 1 h, high<br>b8-15 `ACCoupleT1StartMinute`, 1 min, high |
| HR 295 | 📏 | … | … | … | … | b0-7 `ACCoupleT1EndHour`, 1 h, high<br>b8-15 `ACCoupleT1EndMinute`, 1 min, high |
| HR 296 | 📏 | … | … | … | … | b0-7 `ACCoupleT2StartHour`, 1 h, high<br>b8-15 `ACCoupleT2StartMinute`, 1 min, high |
| HR 297 | 📏 | … | … | … | … | b0-7 `ACCoupleT2EndHour`, 1 h, high<br>b8-15 `ACCoupleT2EndMinute`, 1 min, high |
| HR 298 | 📏 | … | … | … | … | b0-7 `ACCoupleT3StartHour`, 1 h, high<br>b8-15 `ACCoupleT3StartMinute`, 1 min, high |
| HR 299 | 📏 | … | … | … | … | b0-7 `ACCoupleT3EndHour`, 1 h, high<br>b8-15 `ACCoupleT3EndMinute`, 1 min, high |
| HR 300 | 📏 | … | … | … | … | b0-7 `ACCoupleT1StartHour`, 1 h, high<br>b8-15 `ACCoupleT1StartMinute`, 1 min, high |
| HR 301 | 📏 | … | … | … | … | b0-7 `ACCoupleT1EndHour`, 1 h, high<br>b8-15 `ACCoupleT1EndMinute`, 1 min, high |
| HR 302 | 📏 | … | … | … | … | b0-7 `ACCoupleT2StartHour`, 1 h, high<br>b8-15 `ACCoupleT2StartMinute`, 1 min, high |
| HR 303 | 📏 | … | … | … | … | b0-7 `ACCoupleT2EndHour`, 1 h, high<br>b8-15 `ACCoupleT2EndMinute`, 1 min, high |
| HR 304 | 📏 | … | … | … | … | b0-7 `ACCoupleT3StartHour`, 1 h, high<br>b8-15 `ACCoupleT3StartMinute`, 1 min, high |
| HR 305 | 📏 | … | … | … | … | b0-7 `ACCoupleT3EndHour`, 1 h, high<br>b8-15 `ACCoupleT3EndMinute`, 1 min, high |
| HR 306 | 📏 | … | … | … | … | b0-7 `ACCoupleT1StartHour`, 1 h, high<br>b8-15 `ACCoupleT1StartMinute`, 1 min, high |
| HR 307 | 📏 | … | … | … | … | b0-7 `ACCoupleT1EndHour`, 1 h, high<br>b8-15 `ACCoupleT1EndMinute`, 1 min, high |
| HR 308 | 📏 | … | … | … | … | b0-7 `ACCoupleT2StartHour`, 1 h, high<br>b8-15 `ACCoupleT2StartMinute`, 1 min, high |
| HR 309 | 📏 | … | … | … | … | b0-7 `ACCoupleT2EndHour`, 1 h, high<br>b8-15 `ACCoupleT2EndMinute`, 1 min, high |
| HR 310 | 📏 | … | … | … | … | b0-7 `ACCoupleT3StartHour`, 1 h, high<br>b8-15 `ACCoupleT3StartMinute`, 1 min, high |
| HR 311 | 📏 | … | … | … | … | b0-7 `ACCoupleT3EndHour`, 1 h, high<br>b8-15 `ACCoupleT3EndMinute`, 1 min, high |
| HR 312 | 📏 | … | … | … | … | b0-7 `ACCoupleT1StartHour`, 1 h, high<br>b8-15 `ACCoupleT1StartMinute`, 1 min, high |
| HR 313 | 📏 | … | … | … | … | b0-7 `ACCoupleT1EndHour`, 1 h, high<br>b8-15 `ACCoupleT1EndMinute`, 1 min, high |
| HR 314 | 📏 | … | … | … | … | b0-7 `ACCoupleT2StartHour`, 1 h, high<br>b8-15 `ACCoupleT2StartMinute`, 1 min, high |
| HR 315 | 📏 | … | … | … | … | b0-7 `ACCoupleT2EndHour`, 1 h, high<br>b8-15 `ACCoupleT2EndMinute`, 1 min, high |
| HR 316 | 📏 | … | … | … | … | b0-7 `ACCoupleT3StartHour`, 1 h, high<br>b8-15 `ACCoupleT3StartMinute`, 1 min, high |
| HR 317 | 📏 | … | … | … | … | b0-7 `ACCoupleT3EndHour`, 1 h, high<br>b8-15 `ACCoupleT3EndMinute`, 1 min, high |
| HR 318 |  | … | … | … | … | `GridFrequency`, 1 , high |
| HR 319 |  | … | … | … | … | `LeftoverWord319`, n/a (inherited) |
| HR 320 |  | … | … | … | … | `RestartRequest`, 1 , low |
| HR 321 |  | … | … | … | … | `BusbarRating`, 1 A, high |
| HR 322 |  | … | … | … | … | `PendingSaveMask`, bits, low |
| HR 600 |  | `ClearExitReasons`, low | — | `ClearExitReasons`, low | not assessed | — |
| HR 601 |  | — | — | `BatVoltSampleDisable`, low | not assessed | — |
| HR 602 |  | `AFCIChannelMask`, bits, low | — | `AFCIChannelMask`, bits, low | not assessed | — |
| HR 603 |  | `FreqSelfAdaptEn`, low | — | `FreqSelfAdaptEn`, low | not assessed | — |
| HR 604 |  | `FanSpeedManual`, 1 %, low | — | `FanSpeedManual`, 1 %, low | not assessed | — |
| HR 605 |  | `OutputPhaseOrder`, low | — | `OutputPhaseOrder`, low | not assessed | — |
| HR 606 |  | `BatWarningBuzzerEn`, low | — | `BatWarningBuzzerEn`, low | not assessed | — |
| HR 607 |  | `HoldWord607`, low | — | — | not assessed | — |
| HR 608 |  | `HoldWord608`, n/a (unused) | — | — | not assessed | — |
| HR 609 |  | `HoldWord609`, n/a (unused) | — | — | not assessed | — |
| HR 610 |  | `BMSChgTaperEn`, low | — | — | not assessed | — |
| HR 2000-2001 |  | … | … | … | … | not assessed |
| HR 2002 |  | … | … | … | … | `SmartPortMode_alias`, bits, high |
| HR 2003-2097 |  | … | … | … | … | `SmartPort_alias`, medium |
| HR 2098 |  | … | … | … | … | `SmartPort_alias`, n/a (inherited) |
| HR 2099 |  | … | … | … | … | `BusbarRating_alias`, 1 A, high |
| HR 2100 |  | … | … | … | … | `RestartRequest_alias`, 1 , low |
| HR 2101 | 📏 | … | … | … | … | b0 `BusbarProtectionEn`, 1 , medium<br>b1-4 `SmartLoadBySOCVolt`, bits, high<br>b5-8 `SmartLoadByTimeAndSOCVolt`, bits, high |
| HR 2102 |  | … | … | … | … | b0 `InverterCommBypass`, 1 , low<br>b1 `GridWarningOff`, 1 , low |
| HR 2103 |  | … | … | … | … | `ShedPriority`, bits, high |
| HR 2104 |  | … | … | … | … | `ShedPowerLimit`, 0.1 kW, medium |
| HR 2105 |  | … | … | … | … | `LastSave_YearMonth`, low |
| HR 2106 |  | … | … | … | … | `LastSave_DayHour`, low |
| HR 2107 |  | … | … | … | … | `LastSave_MinuteSecond`, low |
| HR 4097-4121 |  | … | … | … | … | `CalibVI`, low |
| HR 4122-4137 |  | … | … | … | … | `CalibPower`, low |
| HR 4500 |  | … | … | … | … | `ManualOutputs`, 1 , low |
| HR 4501 |  | … | … | … | … | `GridRelay`, 1 , low |
| HR 4502 |  | … | … | … | … | `GenRelay`, 1 , low |
| HR 4503-4506 |  | … | … | … | … | `PortRelay`, 1 , low |
| HR 4507 |  | … | … | … | … | `RestartManual`, low |
| HR 4508 |  | … | … | … | … | `GenStartOutput`, 1 , low |
| HR 4509 |  | … | … | … | … | `OutputD6`, 1 , low |
