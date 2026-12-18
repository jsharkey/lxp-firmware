# Dongle register fields — combined provenance table

**Generated** by [`tools/dongle_fields.py`](../../../tools/dongle_fields.py)
from the `### Summary` table of every per-register file in this directory —
do not edit by hand; edit the owning file (last column) and regenerate.
Column meanings, the confidence scale and what *traced* means are defined in
[`provenance.md`](provenance.md). Firmware: ceaa-07xx (12000XP) and
FAAB-1Bxx (18kPV); `—` in an 18kPV column = not yet assessed on 18kPV.

450 fields. 12000XP: 166 traced (an HMI attribute backed by a
firmware trace and rated high or very high).
18kPV: 89 assessed, 70 traced (an LCD field backed by a
firmware trace through the DWIN VP shadow; see provenance.md).

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source | file |
|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 0 | State | Operating state (working mode) | — (enum) | 1 | 0 | yes | high (enum text: very high for the 15 PDF codes; 0x11/0x19 high) | yes | high (name: PDF + LCD `Status`; the LCD shows the raw number, so the enum texts are not checked) | HMI trace | [IR000-State](IR000-State.md) |
| IR 1 | Vpv1 | PV1 voltage | V | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Vpv1`, 0.1 V) | HMI trace | [IR001_003-Vpv1_Vpv3](IR001_003-Vpv1_Vpv3.md) |
| IR 2 | Vpv2 | PV2 voltage | V | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Vpv2`, 0.1 V) | HMI trace | [IR001_003-Vpv1_Vpv3](IR001_003-Vpv1_Vpv3.md) |
| IR 3 | Vpv3 | PV3 voltage | V | 0.1 | 1 | no | low | yes | high (PDF + LCD `Vpv3`, 0.1 V; **PV3 is live on the 18kPV**) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR001_003-Vpv1_Vpv3](IR001_003-Vpv1_Vpv3.md) |
| IR 4 | Vbat | Battery voltage | V | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Vbat`, 0.1 V) | HMI trace | [IR004-Vbat](IR004-Vbat.md) |
| IR 5 high byte | SOH | State of health | % | 1 | 0 | yes | very high (lithium); medium otherwise — see detail | yes | high (PDF + LCD `SOC/SOH`, second value, %) | HMI trace | [IR005-SOC_SOH](IR005-SOC_SOH.md) |
| IR 5 low byte | SOC | State of charge | % | 1 | 0 | yes | very high | yes | high (PDF + LCD `SOC/SOH`, first value, %) | HMI trace | [IR005-SOC_SOH](IR005-SOC_SOH.md) |
| IR 6 | InternalFault | Internal DTC (safety-CPU diagnostic word) | — (raw code) | 1 | 0 | no | medium (source traced; no HMI or manual counterpart; meaning of the code values unknown) | no | low (served from bytes `0x20009b2a`/`0x20009628`; no LCD field) | firmware trace | [IR006-InternalFault](IR006-InternalFault.md) |
| IR 7 | Ppv1 | PV1 power | W | 1 | 0 | yes | very high | yes | high (name: PDF + LCD label agree); **conflict** (unit: LCD renders kW 1 dp, see 18kPV) | HMI trace | [IR007_009-Ppv1_Ppv3](IR007_009-Ppv1_Ppv3.md) |
| IR 8 | Ppv2 | PV2 power | W | 1 | 0 | yes | very high | yes | high (name: PDF + LCD label agree); **conflict** (unit: LCD renders kW 1 dp, see 18kPV) | HMI trace | [IR007_009-Ppv1_Ppv3](IR007_009-Ppv1_Ppv3.md) |
| IR 9 | Ppv3 | PV3 power | W | 1 | 0 | no | low | yes | high (name: PDF + LCD label agree); **conflict** (unit: LCD renders kW 1 dp, see 18kPV) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR007_009-Ppv1_Ppv3](IR007_009-Ppv1_Ppv3.md) |
| IR 10 | Pcharge | Battery charge power | W | 1 | 0 | yes | very high | yes | high (PDF + LCD `Pchg`, W) | HMI trace | [IR010_011-Pcharge_Pdischarge](IR010_011-Pcharge_Pdischarge.md) |
| IR 11 | Pdischarge | Battery discharge power | W | 1 | 0 | yes | very high | yes | high (PDF + LCD `Pdischg`, W) | HMI trace | [IR010_011-Pcharge_Pdischarge](IR010_011-Pcharge_Pdischarge.md) |
| IR 12 | VacR | Grid voltage | V | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Vgrid`, 0.1 V) | HMI trace | [IR012_014-VacR_VacS_VacT](IR012_014-VacR_VacS_VacT.md) |
| IR 13 | VacS | **Generator voltage** on 12000XP (PDF: S-phase mains voltage) | V | 0.1 | 1 | yes | conflict (name); very high (unit) | no | low (served from bytes `0x20009b27/28`; no LCD field) | HMI trace | [IR012_014-VacR_VacS_VacT](IR012_014-VacR_VacS_VacT.md) |
| IR 14 | VacT | T-phase mains voltage (PDF) — **status/flags word** on 12000XP | — | 1 | 0 | no | conflict | yes | conflict (LCD: `Grid OnOff Cnt`, a counter; PDF: VacT) | firmware trace (PDF name/unit not applicable) | [IR012_014-VacR_VacS_VacT](IR012_014-VacR_VacS_VacT.md) |
| IR 15 | Fac | Grid frequency | Hz | 0.01 | 2 (HMI shows 1) | yes | very high | yes | high (PDF + LCD `Fgrid`, 0.01 Hz) | HMI trace | [IR015-Fac](IR015-Fac.md) |
| IR 16 | Pinv | Inverter output power (inverted power) | W | 1 | 0 | yes | very high | yes | high (PDF + LCD `Pinv`, W) | HMI trace | [IR016_017-Pinv_Prec](IR016_017-Pinv_Prec.md) |
| IR 17 | Prec | AC-charging rectified power | W | 1 | 0 | yes | very high | yes | high (PDF + LCD `Prec`, W) | HMI trace | [IR016_017-Pinv_Prec](IR016_017-Pinv_Prec.md) |
| IR 18 | IinvRMS | Inverter current RMS | A | 0.01 | 2 (effective resolution 0.1 A) | no | medium | no | low (served from u16 `0x200099f6`; no LCD field) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR018-IinvRMS](IR018-IinvRMS.md) |
| IR 19 | PF | Power factor (encoded: 0-1000 = x/1000, 1000-2000 = (1000-x)/1000) | — | 0.001 | 3 | no | medium | no | low (served from u16 `0x200099fa`; no LCD field) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR019-PF](IR019-PF.md) |
| IR 20 | VepsR | EPS (off-grid) output voltage (L1-L2) | V | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Vups`, 0.1 V) | HMI trace | [IR020_025-EPS-output](IR020_025-EPS-output.md) |
| IR 21 | VepsS | PDF: EPS voltage S — 12000XP serves `Run_Trace`<<8 \| `NextStatus` (debug bytes) | — | 1 | 0 | no | conflict | yes | conflict (LCD: `ExitReason1`; PDF: EPS voltage S) | firmware trace | [IR020_025-EPS-output](IR020_025-EPS-output.md) |
| IR 22 | VepsT | PDF: EPS voltage T — 12000XP serves an `ExitReason2`-derived word | — | 1 | 0 | no | conflict | yes | conflict (LCD: `ExitReason2`; PDF: EPS voltage T) | firmware trace | [IR020_025-EPS-output](IR020_025-EPS-output.md) |
| IR 23 | Feps | EPS output frequency | Hz | 0.01 | 1 (HMI) / 2 (register) | yes | very high | yes | high (PDF + LCD `Fups`, 0.01 Hz) | HMI trace | [IR020_025-EPS-output](IR020_025-EPS-output.md) |
| IR 24 | Peps | EPS active power | W | 1 | 0 | yes | very high | no | medium (served; reaches only the home page's unlabelled kW field; the UPS page's `Pups` is a different VP) | HMI trace | [IR020_025-EPS-output](IR020_025-EPS-output.md) |
| IR 25 | Seps | EPS apparent power | VA | 1 | 0 | yes | very high | yes | high (PDF + LCD `Sups`, VA) | HMI trace | [IR020_025-EPS-output](IR020_025-EPS-output.md) |
| IR 26 | Ptogrid | Export power to grid (HMI `Pexport`) | W | 1 | 0 | yes | very high | yes | high (PDF + LCD `Pexport`, W) | HMI trace | [IR026_027-Ptogrid_Ptouser](IR026_027-Ptogrid_Ptouser.md) |
| IR 27 | Ptouser | Import power from grid (HMI `Pimport`) | W | 1 | 0 | yes | very high | yes | high (PDF + LCD `Pimport`, W) | HMI trace | [IR026_027-Ptogrid_Ptouser](IR026_027-Ptogrid_Ptouser.md) |
| IR 28 | Epv1_day | PV1 energy today | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Epv1_day`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 29 | Epv2_day | PV2 energy today | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Epv2_day`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 30 | Epv3_day | PV3 energy today | kWh | 0.1 | 1 | no | low | yes | high (PDF + LCD `Epv3_day`, 0.1 kWh) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 31 | Einv_day | inverter output energy today | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Einv_day`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 32 | Erec_day | AC-charge rectified energy today | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Erec_day`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 33 | Echg_day | battery charge energy today | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Echg_day`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 34 | Edischg_day | battery discharge energy today | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Edischg_day`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 35 | Eeps_day | EPS output energy today | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Eups_day`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 36 | Etogrid_day | export energy today | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Eexport_day`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 37 | Etouser_day | import energy today | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Eimport_day`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 38 | Vbus1 | DC bus 1 voltage | V | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Vbus1`, 0.1 V) | HMI trace | [IR038_039-Vbus1_Vbus2](IR038_039-Vbus1_Vbus2.md) |
| IR 39 | Vbus2 | DC bus 2 voltage | V | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Vbus2`, 0.1 V) | HMI trace | [IR038_039-Vbus1_Vbus2](IR038_039-Vbus1_Vbus2.md) |
| IR 40/41 | Epv1_all (L/H pair, u32) | PV1 energy total | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Epv1_all`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 42/43 | Epv2_all (L/H pair, u32) | PV2 energy total | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Epv2_all`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 44/45 | Epv3_all (L/H pair) | PV3 energy total | kWh | 0.1 | 1 | no | low | yes | high (PDF + LCD `Epv3_all`, 0.1 kWh) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 46/47 | Einv_all (L/H pair, u32) | inverter output energy total | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Einv_all`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 48/49 | Erec_all (L/H pair, u32) | AC-charge rectified energy total | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Erec_all`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 50/51 | Echg_all (L/H pair, u32) | battery charge energy total | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Echg_all`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 52/53 | Edischg_all (L/H pair, u32) | battery discharge energy total | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Edischg_all`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 54/55 | Eeps_all (L/H pair, u32) | EPS output energy total | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Eups_all`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 56/57 | Etogrid_all (L/H pair, u32) | export energy total | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Eexport_all`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 58/59 | Etouser_all (L/H pair, u32) | import energy total | kWh | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Eimport_all`, 0.1 kWh) | HMI trace | [IR028_059-energy-counters](IR028_059-energy-counters.md) |
| IR 60 | FaultCode L | Fault bitfield, bits 0-15 | — (bitfield) | 1 | 0 | yes | high (bit names: see table — mixed) | yes | high (word: PDF + LCD `FaultCode` hex + Fault status bits; per-bit ratings in 18kPV) | HMI trace | [IR060_063-FaultCode_WarningCode](IR060_063-FaultCode_WarningCode.md) |
| IR 61 | FaultCode H | Fault bitfield, bits 16-31 | — (bitfield) | 1 | 0 | yes | high | yes | high (as IR 60) | HMI trace | [IR060_063-FaultCode_WarningCode](IR060_063-FaultCode_WarningCode.md) |
| IR 62 | WarningCode L | Warning bitfield, bits 0-15 | — (bitfield) | 1 | 0 | yes | high (bit names: PDF only except W006/W008) | yes | high (word: PDF `WarningCode` = LCD `AlarmCode` + Alarm status bits; per-bit ratings in 18kPV) | HMI trace | [IR060_063-FaultCode_WarningCode](IR060_063-FaultCode_WarningCode.md) |
| IR 63 | WarningCode H | Warning bitfield, bits 16-31 | — (bitfield) | 1 | 0 | yes | high | yes | high (as IR 62) | HMI trace | [IR060_063-FaultCode_WarningCode](IR060_063-FaultCode_WarningCode.md) |
| IR 64 | Tinner | Internal ring temperature | °C | 1 (signed) | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR064_067-temperatures](IR064_067-temperatures.md) |
| IR 65 | Tradiator1 | Radiator temperature 1 (HMI `T1`, I/O board) | °C | 1 (signed) | 0 | yes | very high (name: high — wording differs) | — | — | HMI trace | [IR064_067-temperatures](IR064_067-temperatures.md) |
| IR 66 | Tradiator2 | Radiator temperature 2 (HMI `T2`, motherboard) | °C | 1 (signed) | 0 | yes | very high (name: high — wording differs) | — | — | HMI trace | [IR064_067-temperatures](IR064_067-temperatures.md) |
| IR 67 | Tbat | Battery temperature | °C | 1 (signed) | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR064_067-temperatures](IR064_067-temperatures.md) |
| IR 68 | (blank in PDF) | UART4 peripheral status bits | — | — | — | no | low | — | — | firmware trace | [IR068_139-reserved-gaps](IR068_139-reserved-gaps.md) |
| IR 69 | RunningTime L | Running time (low word of u32) | s | 1 | 0 | no | medium (firmware trace + PDF; no HMI/manual counterpart) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR069_070-RunningTime](IR069_070-RunningTime.md) |
| IR 70 | RunningTime H | Running time (high word of u32) | s | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR069_070-RunningTime](IR069_070-RunningTime.md) |
| IR 71 b0-3 | AutoTestStart | self-test started (0 no, 1 yes) | enum | 1 | 0 | no | medium | — | — | firmware trace | [IR071_075-AutoTest](IR071_075-AutoTest.md) |
| IR 71 b4-7 | ubAutoTestStatus | self-test status (0 waiting, 1 testing, 2 fail, 3 V OK, 4 F OK, 5 pass) | enum | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR071_075-AutoTest](IR071_075-AutoTest.md) |
| IR 71 b8-11 | ubAutoTestStep | self-test step (1 V1L … 8 F2H) | enum | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR071_075-AutoTest](IR071_075-AutoTest.md) |
| IR 72 | wAutoTestLimit | limit of the current step | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR071_075-AutoTest](IR071_075-AutoTest.md) |
| IR 73 | uwAutoTestDefaultTime | default trip time of the step | ms | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR071_075-AutoTest](IR071_075-AutoTest.md) |
| IR 74 | uwAutoTestTripValue | measured trip value | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR071_075-AutoTest](IR071_075-AutoTest.md) |
| IR 75 | uwAutoTestTripTime | measured trip time | ms | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR071_075-AutoTest](IR071_075-AutoTest.md) |
| IR 76 | (blank in PDF) | internal status bits | — | — | — | no | low | — | — | firmware trace | [IR068_139-reserved-gaps](IR068_139-reserved-gaps.md) |
| IR 77 bit 0 | ACInputType | AC input source (0 = Grid, 1 = Generator) | enum | 1 | 0 | yes | high | — | — | HMI trace | [IR077-ACInputType](IR077-ACInputType.md) |
| IR 77 bit 1 | — | AC-couple power present (bit 2 ∧ IR 153 ≠ 0) | bool | — | — | no | medium | — | — | firmware trace | [IR077-ACInputType](IR077-ACInputType.md) |
| IR 77 bit 2 | — | AC Couple active (HR 179 b11 ∧ controller engaged); gates the home-screen AC-couple block | bool | — | — | no | medium | — | — | HMI trace | [IR077-ACInputType](IR077-ACInputType.md) |
| IR 77 bit 3 | — | Smart-load power present (bit 4 ∧ IR 232 ≠ 0) | bool | — | — | no | low | — | — | firmware trace | [IR077-ACInputType](IR077-ACInputType.md) |
| IR 77 bit 4 | — | Smart Load active (HR 179 b13 ∧ engaged) | bool | — | — | no | low | — | — | firmware trace | [IR077-ACInputType](IR077-ACInputType.md) |
| IR 77 bit 5 | — | always set by `sub_0801a678` (boot `0x20`) | bool | — | — | no | low | — | — | firmware trace | [IR077-ACInputType](IR077-ACInputType.md) |
| IR 77 bits 6-15 | — | not traced | bitfield | — | — | no | low | — | — | firmware trace | [IR077-ACInputType](IR077-ACInputType.md) |
| IR 78 | (blank in PDF) | not served (constant 0) | — | — | — | no | low | — | — | firmware trace | [IR068_139-reserved-gaps](IR068_139-reserved-gaps.md) |
| IR 79 | (blank in PDF) | BMS pack-group count (low byte) + valid (bit 8) | — | 1 | 0 | no | low | — | — | firmware trace | [IR068_139-reserved-gaps](IR068_139-reserved-gaps.md) |
| IR 80 | (blank in PDF) | battery type / lithium brand echo (packed) | — | — | — | no | low | — | — | firmware trace | [IR068_139-reserved-gaps](IR068_139-reserved-gaps.md) |
| IR 81 | MaxChgCurr | BMS max charge current | A | 0.1 | 1 | yes (table-traced) | high (PDF scale conflicts) | — | — | HMI trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 82 | MaxDischgCurr | BMS max discharge current | A | 0.1 | 1 | yes (table-traced) | high (PDF scale conflicts) | — | — | HMI trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 83 | ChargeVoltRef | working charge voltage (charge cut-off) | V | 0.1 | 1 | yes | very high | — | — | HMI trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 84 | DischgCutVolt | discharge cut-off voltage | V | 0.1 | 1 | yes | very high (reads 0 live) | — | — | HMI trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 85 | BatStatus0_BMS | BMS status 0 | — | 1 | 0 | no | low (never populated) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 86 | BatStatus1_BMS | BMS status 1 | — | 1 | 0 | no | low (never populated) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 87 | BatStatus2_BMS | `0x35C` request-flags word | bitfield | 1 | 0 | no | medium | — | — | black-box test | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 88 | BatStatus3_BMS | protection bits (= IR 99) | bitfield | 1 | 0 | no | medium | — | — | black-box test | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 89 | BatStatus4_BMS | alarm bits (= IR 100) | bitfield | 1 | 0 | no | medium | — | — | black-box test | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 90-91 | BatStatus5/6_BMS | safety-CPU u32 (bank `+0xbc`), **not BMS** | — | 1 | 0 | no | conflict | — | — | firmware trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 92-93 | BatStatus7/8_BMS | safety-CPU u32 (bank `+0xb8`), **not BMS** | — | 1 | 0 | no | conflict | — | — | firmware trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 94 | BatStatus9_BMS | safety-CPU u16 (bank `+0xc4`), **not BMS** | — | 1 | 0 | no | conflict | — | — | firmware trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 95 | BatStatus_INV | battery state (inverter summary) | bitfield | 1 | 0 | yes | high | — | — | HMI trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 96 | BatParallelNum | packs in parallel | count | 1 | 0 | no | medium | — | — | black-box test | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 97 | BatCapacity | battery capacity | Ah | 1 | 0 | yes (table-traced) | very high | — | — | HMI trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 98 | BatCurrent_BMS | BMS battery current (s16) | A | 0.01 (PDF) / 0.1 (CAN map) | 2 | no | conflict | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 99 | FaultCode_BMS | BMS fault/protection word (HMI `BMSEvent1`) | bitfield | 1 | 0 | yes (table-traced) | high | — | — | HMI trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 100 | WarningCode_BMS | BMS warning/alarm word (HMI `BMSEvent2`) | bitfield | 1 | 0 | yes (table-traced) | high | — | — | HMI trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 101 | MaxCellVolt_BMS | highest cell voltage | V | 0.001 | 1 (HMI; register resolves 3) | yes | very high | — | — | HMI trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 102 | MinCellVolt_BMS | lowest cell voltage | V | 0.001 | 1 (HMI; register resolves 3) | yes | very high | — | — | HMI trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 103 | MaxCellTemp_BMS | highest cell temperature (s16) | °C | 0.1 | 1 | yes | very high | — | — | HMI trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 104 | MinCellTemp_BMS | lowest cell temperature (s16) | °C | 0.1 | 1 | yes | very high | — | — | HMI trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 105 | BMSFWUpdateState | (PDF) BMS FW update state | — | — | 0 | no | conflict (serves USART2 bank `+0x0c` ÷10) | — | — | firmware trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 106 | CycleCnt_BMS | charge/discharge cycle count | count | 1 | 0 | yes (table-traced) | very high | — | — | HMI trace | [IR081_106-BMS](IR081_106-BMS.md) |
| IR 107 | BatVoltSample_INV | Inverter-sampled battery voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace | [IR107-BatVoltSample_INV](IR107-BatVoltSample_INV.md) |
| IR 108 | T1 | 12K BT temperature (aux) | °C | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR108_112-aux-temps-dormant](IR108_112-aux-temps-dormant.md) |
| IR 109 | T2 | reserved | °C | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR108_112-aux-temps-dormant](IR108_112-aux-temps-dormant.md) |
| IR 110 | T3 | reserved | °C | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR108_112-aux-temps-dormant](IR108_112-aux-temps-dormant.md) |
| IR 111 | T4 | reserved | °C | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR108_112-aux-temps-dormant](IR108_112-aux-temps-dormant.md) |
| IR 112 | T5 | reserved | °C | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR108_112-aux-temps-dormant](IR108_112-aux-temps-dormant.md) |
| IR 113 b0-1 | MasterOrSlave | parallel role (1 master, 2 slave; 12000XP master reports HR 112 value) | enum | 1 | 0 | no | conflict | — | — | firmware trace | [IR113-ParallelInfo](IR113-ParallelInfo.md) |
| IR 113 b2-3 | SingleOrThreePhase | parallel phase (1 R/U, 2 S/V, 3 T/W) | enum | 1 | 0 | yes | high | — | — | HMI trace | [IR113-ParallelInfo](IR113-ParallelInfo.md) |
| IR 113 b8-15 | ParallelNum | number of parallel inverters | count | 1 | 0 | yes | very high | — | — | HMI trace | [IR113-ParallelInfo](IR113-ParallelInfo.md) |
| IR 114 | (blank in PDF) | not served (constant 0) | — | — | — | no | low | — | — | firmware trace | [IR068_139-reserved-gaps](IR068_139-reserved-gaps.md) |
| IR 115-119 | (blank in PDF) | SN[0..9] mirror of HR 2-6 | ASCII | — | — | no | medium | — | — | firmware trace (same RAM as HR 2-6) | [IR068_139-reserved-gaps](IR068_139-reserved-gaps.md) |
| IR 120 | VBusP | Positive half-bus voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace | [IR120-VBusP](IR120-VBusP.md) |
| IR 121 | GenVolt | Generator voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace | [IR121_126-generator](IR121_126-generator.md) |
| IR 122 | GenFreq | Generator frequency | Hz | 0.01 | 2 (HMI shows 1) | yes | very high | — | — | HMI trace | [IR121_126-generator](IR121_126-generator.md) |
| IR 123 | GenPower | (PDF: generator power) — uptime seconds counter on 12000XP | s | 1 | 0 | no | conflict | — | — | firmware trace | [IR121_126-generator](IR121_126-generator.md) |
| IR 124 | Egen_day | (PDF: daily generator energy) — two status bytes on 12000XP | — | — | — | no | conflict | — | — | firmware trace | [IR121_126-generator](IR121_126-generator.md) |
| IR 125 | Egen_all L | (PDF: total generator energy low) — ARM health word `d890` bits 0-15 | bitfield | — | — | no | conflict | — | — | firmware trace | [IR121_126-generator](IR121_126-generator.md) |
| IR 126 | Egen_all H | (PDF: total generator energy high) — `d890` bits 16-31; bit 8 = AC-First window active | bitfield | — | — | no | conflict (bit 8: medium, black-box + firmware) | — | — | firmware trace | [IR121_126-generator](IR121_126-generator.md) |
| IR 127 | EPSVoltL1N | EPS L1-N voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace | [IR127_138-EPS-split-phase](IR127_138-EPS-split-phase.md) |
| IR 128 | EPSVoltL2N | EPS L2-N voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace | [IR127_138-EPS-split-phase](IR127_138-EPS-split-phase.md) |
| IR 129 | Peps_L1N | EPS L1-N active power | W | 1 | 0 | yes | very high | — | — | HMI trace | [IR127_138-EPS-split-phase](IR127_138-EPS-split-phase.md) |
| IR 130 | Peps_L2N | EPS L2-N active power | W | 1 | 0 | yes | very high | — | — | HMI trace | [IR127_138-EPS-split-phase](IR127_138-EPS-split-phase.md) |
| IR 131 | Seps_L1N | EPS L1-N apparent power | VA | 1 | 0 | yes | very high | — | — | HMI trace | [IR127_138-EPS-split-phase](IR127_138-EPS-split-phase.md) |
| IR 132 | Seps_L2N | EPS L2-N apparent power | VA | 1 | 0 | yes | very high | — | — | HMI trace | [IR127_138-EPS-split-phase](IR127_138-EPS-split-phase.md) |
| IR 133 | EepsL1N_day | EPS L1-N energy today | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace | [IR127_138-EPS-split-phase](IR127_138-EPS-split-phase.md) |
| IR 134 | EepsL2N_day | EPS L2-N energy today | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace | [IR127_138-EPS-split-phase](IR127_138-EPS-split-phase.md) |
| IR 135/136 | EepsL1N_all (L/H pair, u32) | EPS L1-N energy total | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace | [IR127_138-EPS-split-phase](IR127_138-EPS-split-phase.md) |
| IR 137/138 | EepsL2N_all (L/H pair, u32) | EPS L2-N energy total | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace | [IR127_138-EPS-split-phase](IR127_138-EPS-split-phase.md) |
| IR 139 | (blank in PDF) | not served (constant 0) | — | — | — | no | low | — | — | firmware trace | [IR068_139-reserved-gaps](IR068_139-reserved-gaps.md) |
| IR 140 | AFCI_CurrCH1 | AFCI current CH1 | mA | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR140_152-AFCI](IR140_152-AFCI.md) |
| IR 141 | AFCI_CurrCH2 | AFCI current CH2 | mA | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR140_152-AFCI](IR140_152-AFCI.md) |
| IR 142 | AFCI_CurrCH3 | AFCI current CH3 | mA | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR140_152-AFCI](IR140_152-AFCI.md) |
| IR 143 | AFCI_CurrCH4 | AFCI current CH4 | mA | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR140_152-AFCI](IR140_152-AFCI.md) |
| IR 144 b0-3 | AFCIFlag.ArcAlarmCH1-4 | arc alarm CH1..CH4 (latched) | — | — | — | no | medium | — | — | firmware trace + EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR140_152-AFCI](IR140_152-AFCI.md) |
| IR 144 b4-7 | AFCIFlag.SelfTestResultCH1-4 | AFCI self-test fail CH1..CH4 | — | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf (never set on ceaa-07xx) | [IR140_152-AFCI](IR140_152-AFCI.md) |
| IR 145-148 | AFCI_ArcCH1-4 | real-time arc level CH1..CH4 | raw | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR140_152-AFCI](IR140_152-AFCI.md) |
| IR 149-152 | AFCI_MaxArcCH1-4 | max arc level CH1..CH4 | raw | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [IR140_152-AFCI](IR140_152-AFCI.md) |
| IR 153 | ACCouplePower | AC-couple power (into the Smart Load port, AC Couple active) | W | 1 | 0 | no | medium | — | — | HMI trace | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| IR 170 | Pload (LOAD) | load power | W | 1 | 0 | no | medium | — | — | HMI trace | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| IR 174 | — | status bits d0e8 | — | — | — | no | low | — | — | firmware trace | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| IR 193 | VgridL1N | grid L1-N voltage | V | 0.1 | 1 | yes | high | — | — | HMI trace | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| IR 194 | VgridL2N | grid L2-N voltage | V | 0.1 | 1 | yes | high | — | — | HMI trace | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| IR 195 | — | split-phase word bank+0x44 | — | — | — | no | low | — | — | firmware trace | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| IR 196 | — | split-phase word bank+0x46 | — | — | — | no | low | — | — | firmware trace | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| IR 197-204 | — | power slots d124/d134/d130/d140/d12c/d13c/d128/d138 | W | 1 | 0 | no | low | — | — | firmware trace | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| IR 210 | — | d178 (transformed) | — | — | — | no | low | — | — | firmware trace | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| IR 211 | Peps_port | EPS-port power | W | 1 | 0 | no | medium | — | — | HMI trace | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| IR 212 | Pgrid_side | grid-side power | W | 1 | 0 | no | medium | — | — | HMI trace | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| IR 213 | — | c06e | — | — | — | no | low | — | — | firmware trace | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| IR 232 | Psmart | smart-port power | W | 1 | 0 | no | medium | — | — | HMI trace | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| IR 233 | — | daily energy slot c996 | kWh | 0.1 | 1 | no | low | — | — | firmware trace (placement only) | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| IR 234-235 | — | total energy slot c9d6 L/H | kWh | 0.1 | 1 | no | low | — | — | firmware trace (placement only) | [IR153_235-beyond-spec](IR153_235-beyond-spec.md) |
| all other IR 521-598 | — | see table above | — | — | — | no | low | — | — | firmware trace | [IR521_598-extended-block](IR521_598-extended-block.md) |
| IR 554 | VbusN | negative BUS voltage | V | 0.1 | 1 | yes | high | — | — | HMI trace (table-traced) | [IR521_598-extended-block](IR521_598-extended-block.md) |
| IR 568-576 | — | UART4 meter raw values | — | — | — | no | low | — | — | firmware trace | [IR521_598-extended-block](IR521_598-extended-block.md) |
| IR 582 | ExitReason1 | engineering exit reason 1 | — | 1 | 0 | yes | high | — | — | HMI trace (table-traced) | [IR521_598-extended-block](IR521_598-extended-block.md) |
| IR 5000-5001 | PP_S0_W0/W1 | (unknown) | — | 1 | 0 | no | low (0 live) | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5002 | PP_S0_W2 | pack status/flags | bitfield | 1 | 0 | no | low | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5003 | PP_S0_W3 | pack capacity (prob.) | Ah | 1 | 0 | no | low (sum matches IR 97) | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5004 | PP_S1_W0 | charge-voltage reference | V | 0.1 | 1 | no | medium (= IR 83) | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5005 | PP_S1_W1 | charge-current limit (prob.) | A | 0.1 | 1 | no | low (sum matches IR 81) | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5006 | PP_S1_W2 | discharge-current limit (prob.) | A | 0.1 | 1 | no | low (sum matches IR 82) | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5007 | PP_S1_W3 | (limit, unpinned) | — | — | — | no | low | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5008 | PP_S2_W0 | pack voltage | V | 0.01 | 2 | no | medium (≈ IR 4 ×10) | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5009 | PP_S2_W1 | pack current (s16) | A | 0.1 (prob.) | 1 | no | low (0 live, idle) | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5010 | PP_S2_W2 | SOC (lo byte) / SOH (hi byte) | % | 1 | 0 | no | medium (= IR 5) | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5011 | PP_S2_W3 | cycle count (prob.) | count | 1 | 0 | no | medium (max = IR 106) | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5012 | PP_S3_W0 | max cell temperature | °C | 0.1 | 1 | no | medium (max = IR 103) | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5013 | PP_S3_W1 | min cell temperature | °C | 0.1 | 1 | no | medium (min = IR 104) | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5014 | PP_S3_W2 | max cell voltage | V | 0.001 | 3 | no | medium (max = IR 101) | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5015 | PP_S3_W3 | min cell voltage | V | 0.001 | 3 | no | medium (min = IR 102) | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5016 | PP_S4_W0 | status/flags | — | 1 | 0 | no | low | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5017 | PP_S4_W1 | firmware/version | — | 1 | 0 | no | low | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5018 | PP_S4_W2 | version/protocol | — | 1 | 0 | no | low | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| IR 5019-5026 | PP_S5/S6 | ASCII pack id (2 chars/reg, low byte first) | text | — | — | no | medium (live string) | — | — | firmware trace | [IR5000_5126-perpack](IR5000_5126-perpack.md) |
| HR 2-6 | SN[0..9] | Serial number (10 ASCII chars, SN[2n-2] low byte / SN[2n-1] high byte of HR n) | — (ASCII) | — | — | yes | very high | — | — | HMI trace | [HR002_006-SN](HR002_006-SN.md) |
| HR 9 high | Com Ver | Communication-CPU (ARM) FW version | — | 1 | 0 | no | medium | — | — | firmware trace | [HR009_010-FW-versions](HR009_010-FW-versions.md) |
| HR 9 low | Slave Ver | Redundant-CPU FW version | — | 1 | 0 | no | low (constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR009_010-FW-versions](HR009_010-FW-versions.md) |
| HR 10 high | FWVer | FW version code | — | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR009_010-FW-versions](HR009_010-FW-versions.md) |
| HR 10 low | Cntl Ver | Control-CPU (DSP) FW version | — | 1 | 0 (shown as 2 hex digits) | yes | high | — | — | HMI trace | [HR009_010-FW-versions](HR009_010-FW-versions.md) |
| HR 11 bit 0 | ResetSetting.EnergyRecordClr | Clear energy + running-time records | — (command) | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bit 1 | ResetSetting.AlltoDefault | Restore settings to defaults | — (command) | — | — | no | medium | — | — | firmware trace | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bit 2 | ResetSetting.AdjRatioClr | Correction coefficients to default | — (command) | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bit 3 | ResetSetting.FaultRecordClr | Clear fault record | — (command) | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bit 4 | ResetSetting.MonitorData | Clear offline monitoring records | — (command) | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bit 5 | ResetSetting.BMSChgSWOn | Turn on BMS charge switch | — (command) | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bit 6 | ResetSetting.BMSDischgSWOn | Turn on BMS discharge switch | — (command) | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bit 7 | ResetSetting.InvReboot | Restart inverter | — (command) | — | — | no | medium | — | — | firmware trace | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 11 bits 8-15 | ResetSetting.rsvd | reserved | — | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR011-ResetSetting](HR011-ResetSetting.md) |
| HR 12 high | Time_Month | Month | month | 1 | 0 | yes | very high | — | — | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 12 low | Time_Year | Year (offset from 2000) | year | 1 (+2000) | 0 | yes | very high | — | — | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 13 high | Time_Hour | Hour | h | 1 | 0 | yes | very high | — | — | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 13 low | Time_Date | Day of month | day | 1 | 0 | yes | very high | — | — | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 14 high | Time_Second | Second | s | 1 | 0 | yes | very high | — | — | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 14 low | Time_Minute | Minute | min | 1 | 0 | yes | very high | — | — | HMI trace | [HR012_014-Time](HR012_014-Time.md) |
| HR 15 | Com Addr | Modbus slave address | — | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR015-ComAddr](HR015-ComAddr.md) |
| HR 16 | Language | Language (0 English, 1 German) | enum | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR016-Language](HR016-Language.md) |
| HR 20 | PVInputModel | PV input mode (0 DC source input, 3 both MPPTs on one string, 4 two independent strings) | enum | 1 | 0 | yes | high | — | — | HMI trace | [HR020-PVInputModel](HR020-PVInputModel.md) |
| HR 21 bit 0 | FuncEn.EPSEn | Off-grid (EPS) mode enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 1 | FuncEn.OVFLoadDerateEn | Over-frequency load derate enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 10 | FuncEn.ForcedDischgEn | Forced discharge enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 11 | FuncEn.ForcedChgEn | Forced charge enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 12 | FuncEn.ISOEn | ISO (PV insulation) detection enable | bool | — | — | yes | very high | — | — | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 13 | FuncEn.GFCIEn | GFCI enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 14 | FuncEn.DCIEn | DCI enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 15 | FuncEn.FeedInGridEn | Export to grid enable | bool | — | — | no | medium | — | — | HMI trace + EG4-18KPV-12LV-Modbus-Protocol.pdf (manual silent) | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 2 | FuncEn.DRMSEn | DRMS enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 3 | FuncEn.LVRTEn | Low-voltage ride-through enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 4 | FuncEn.AntiIslandEn | Anti-islanding enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 5 | FuncEn.NeutralDetectEn | Neutral (zero-ground) detect enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 6 | FuncEn.GridOnPowerSSEn | Grid-connect power soft-start enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 7 | FuncEn.ACChargeEn | AC charge enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 8 | FuncEn.SWSeamlesslyEn | Seamless off-grid switching enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 21 bit 9 | FuncEn.SetToStandby | Normal/Standby (0 Standby, 1 Normal) | enum | — | — | yes | very high | — | — | HMI trace | [HR021-FuncEn](HR021-FuncEn.md) |
| HR 22 | StartPVVolt | PV start voltage | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR022-StartPVVolt](HR022-StartPVVolt.md) |
| HR 23 | ConnectTime | grid connection waiting time | s | 1 | 0 | no | conflict (range); name/unit low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR023_024-ConnectTime_ReconnectTime](HR023_024-ConnectTime_ReconnectTime.md) |
| HR 24 | ReconnectTime | grid reconnection waiting time | s | 1 | 0 | no | conflict (range); name/unit low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR023_024-ConnectTime_ReconnectTime](HR023_024-ConnectTime_ReconnectTime.md) |
| HR 25 | GridVoltConnLow | grid-connect voltage range, low | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 26 | GridVoltConnHigh | grid-connect voltage range, high | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 27 | GridFreqConnLow | grid-connect frequency range, low | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 28 | GridFreqConnHigh | grid-connect frequency range, high | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 29 | GridVoltLimit1Low | grid UV level 1 trip point | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 30 | GridVoltLimit1High | grid OV level 1 trip point | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 31 | GridVoltLimit1LowTime | grid UV level 1 trip time | main period (PDF; real unit unknown) | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 32 | GridVoltLimit1HighTime | grid OV level 1 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 33 | GridVoltLimit2Low | grid UV level 2 trip point | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 34 | GridVoltLimit2High | grid OV level 2 trip point | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 35 | GridVoltLimit2LowTime | grid UV level 2 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 36 | GridVoltLimit2HighTime | grid OV level 2 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 37 | GridVoltLimit3Low | grid UV level 3 trip point | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 38 | GridVoltLimit3High | grid OV level 3 trip point | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 39 | GridVoltLimit3LowTime | grid UV level 3 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 40 | GridVoltLimit3HighTime | grid OV level 3 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 41 | GridVoltMovAvgHigh | sliding-average OV point | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 42 | GridFreqLimit1Low | grid UF level 1 trip point | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 43 | GridFreqLimit1High | grid OF level 1 trip point | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 44 | GridFreqLimit1LowTime | grid UF level 1 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 45 | GridFreqLimit1HighTime | grid OF level 1 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 46 | GridFreqLimit2Low | grid UF level 2 trip point | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 47 | GridFreqLimit2High | grid OF level 2 trip point | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 48 | GridFreqLimit2LowTime | grid UF level 2 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 49 | GridFreqLimit2HighTime | grid OF level 2 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 50 | GridFreqLimit3Low | grid UF level 3 trip point | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 51 | GridFreqLimit3High | grid OF level 3 trip point | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 52 | GridFreqLimit3LowTime | grid UF level 3 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 53 | GridFreqLimit3HighTime | grid OF level 3 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 54 | MaxQPercentForQV | Q(V) max reactive power | % | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 55 | V1L | Q(V) curve undervoltage 1 | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 56 | V2L | Q(V) curve undervoltage 2 | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 57 | V1H | Q(V) curve overvoltage 1 | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 58 | V2H | Q(V) curve overvoltage 2 | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 59 | ReactivePowerCMDType | reactive-power command mode | enum | — | — | no | conflict (value 7); 0-6 medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 60 | ActivePowerPercentCMD | active-power limit | % | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 61 | ReactivePowerPercentCMD | reactive-power setpoint | % | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 62 | PFCMD | power-factor setpoint | — (PF) | 0.001 | 3 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR025_062-grid-protection](HR025_062-grid-protection.md) |
| HR 63 | PowerSoftStartSlope | power soft-start (loading) rate | ‰/min | 1 (factory resolution 10) | 0 | no | conflict (range); name/unit low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR063-PowerSoftStartSlope](HR063-PowerSoftStartSlope.md) |
| HR 64 | ChargePowerPercentCMD | charge power percent | % | 1 | 0 | no | low | no | medium (served, write range 0-100 matches PDF; no LCD field, manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 65 | DischgPowerPercentCMD | discharge power percent | % | 1 | 0 | no | low | no | medium (served, write range 0-100 matches PDF; no LCD field, manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 66 | ACChgPowerCMD | AC-charge power percent | % | 1 | 0 | no | low | yes | high (name: PDF + LCD `AC charge power(kW)` + manual p.47 agree; unit is **0.1 kW** on 18kPV, not the PDF's %, see 18kPV) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 67 | ACChgSOCLimit | AC-charge SOC limit (not served) | % | 1 | 0 | no | low | yes | very high (PDF + LCD `Stop AC charge SOC(%)` + manual p.47) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 68 hi | ACChgStartMinute | AC charge P1 start minute | min | 1 | 0 | yes | very high | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 68 lo | ACChgStartHour | AC charge P1 start hour | h | 1 | 0 | yes | very high | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 69 hi | ACChgEndMinute | AC charge P1 end minute | min | 1 | 0 | no | medium | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 69 lo | ACChgEndHour | AC charge P1 end hour | h | 1 | 0 | no | medium | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 70 hi | ACChgStartMinute1 | AC charge P2 start minute | min | 1 | 0 | yes | very high | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 70 lo | ACChgStartHour1 | AC charge P2 start hour | h | 1 | 0 | yes | very high | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 71 hi | ACChgEndMinute1 | AC charge P2 end minute | min | 1 | 0 | no | medium | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 71 lo | ACChgEndHour1 | AC charge P2 end hour | h | 1 | 0 | no | medium | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 72 hi | ACChgStartMinute2 | AC charge P3 start minute | min | 1 | 0 | yes | very high | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 72 lo | ACChgStartHour2 | AC charge P3 start hour | h | 1 | 0 | yes | very high | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 73 hi | ACChgEndMinute2 | AC charge P3 end minute | min | 1 | 0 | no | medium | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 73 lo | ACChgEndHour2 | AC charge P3 end hour | h | 1 | 0 | no | medium | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 74 | ChgFirstPowerCMD | charge-priority power percent (not served) | % | 1 | 0 | no | low | yes | high (name: PDF + LCD `Charge first power(kW)` + manual p.48 agree; unit **0.1 kW**, not %, see 18kPV) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 75 | ChgFirstSOCLimit | PV-charge-first stop SOC (HMI `PVChg First Stop SOC`); 101 = disabled | % | 1 | 0 | no | medium (HMI render + PDF name; manual silent) | yes | very high (PDF + LCD `Stop charge first SOC(%)` + manual p.48) | HMI trace | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 76-81 | ChgFirstStart/End{Hour,Minute}{,1,2} | charge-priority windows (not served) | h / min | 1 | 0 | no | low | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.48; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 82 | ForcedDischgPowerCMD | forced-discharge power percent (not served) | % | 1 | 0 | no | low | yes | high (name: PDF + LCD `Discharge power(kW)` + manual p.48/58 agree; unit **0.1 kW**, not %, see 18kPV) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 83 | ForcedDischgSOCLimit | forced-discharge SOC limit (not served) | % | 1 | 0 | no | low | yes | very high (PDF + LCD `Stop discharge SOC(%)` + manual p.48/58) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 84-89 | ForcedDischgStart/End{Hour,Minute}{,1,2} | forced-discharge windows (not served) | h / min | 1 | 0 | no | low | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.48/58; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR064_089-charge-discharge-schedule](HR064_089-charge-discharge-schedule.md) |
| HR 90 | EPSVoltageSet | EPS (off-grid) output voltage set | V | 1 | 0 | yes | high (enum: conflict with PDF on the value list) | — | — | HMI trace | [HR090_091-EPS-output](HR090_091-EPS-output.md) |
| HR 91 | EPSFreqSet | EPS (off-grid) output frequency set | Hz | 1 | 0 | yes | very high | — | — | HMI trace | [HR090_091-EPS-output](HR090_091-EPS-output.md) |
| HR 92 | LockInGridVForPFCurve | cos φ(P) lock-in voltage | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR092_097-reactive-power-curve](HR092_097-reactive-power-curve.md) |
| HR 93 | LockOutGridVForPFCurve | cos φ(P) lock-out voltage | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR092_097-reactive-power-curve](HR092_097-reactive-power-curve.md) |
| HR 94 | LockInPowerForQVCurve | Q(V) lock-in power | % | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR092_097-reactive-power-curve](HR092_097-reactive-power-curve.md) |
| HR 95 | LockOutPowerForQVCurve | Q(V) lock-out power | % | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR092_097-reactive-power-curve](HR092_097-reactive-power-curve.md) |
| HR 96 | DelayTimeForQVCurve | Q(V) time delay | main period (unit undefined) | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR092_097-reactive-power-curve](HR092_097-reactive-power-curve.md) |
| HR 97 | DelayTimeForOverFDerate | over-frequency derate delay | main period (unit undefined) | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR092_097-reactive-power-curve](HR092_097-reactive-power-curve.md) |
| HR 99 | ChargeVoltRef | lead-acid charge voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace | [HR099_102-leadacid-charge](HR099_102-leadacid-charge.md) |
| HR 100 | CutVoltForDischg | discharge cut-off voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace | [HR099_102-leadacid-charge](HR099_102-leadacid-charge.md) |
| HR 101 | ChargeCurr | charge current limit | A | 1 | 0 | yes | high | — | — | HMI trace | [HR099_102-leadacid-charge](HR099_102-leadacid-charge.md) |
| HR 102 | DischgCurr | discharge current limit | A | 1 | 0 | yes | high | — | — | HMI trace | [HR099_102-leadacid-charge](HR099_102-leadacid-charge.md) |
| HR 103 | MaxBackFlow | Export (feed-in) power percent | % | 1 | 0 | yes | medium (HMI + PDF; manual silent) | — | — | HMI trace | [HR103-MaxBackFlow](HR103-MaxBackFlow.md) |
| HR 104 | DischgChgSWCMD | discharge/charge switch command | enum | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR104-DischgChgSWCMD](HR104-DischgChgSWCMD.md) |
| HR 105 | EOD | On-grid end-of-discharge SOC | % | 1 | 0 | yes | very high (range: conflict) | — | — | HMI trace | [HR105-EOD](HR105-EOD.md) |
| HR 106 | TemprLowerLimitDischg | Lead-acid discharge low-temperature limit | °C | 0.1 (int16 signed) | 1 | no | medium (unit/sign), low (name) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR106_109-leadacid-temp-limits](HR106_109-leadacid-temp-limits.md) |
| HR 107 | TemprUpperLimitDischg | Lead-acid discharge high-temperature limit | °C | 0.1 (int16 signed) | 1 | no | medium (unit/sign), low (name) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR106_109-leadacid-temp-limits](HR106_109-leadacid-temp-limits.md) |
| HR 108 | TemprLowerLimitChg | Lead-acid charge low-temperature limit | °C | 0.1 (int16 signed) | 1 | no | medium (unit/sign), low (name) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR106_109-leadacid-temp-limits](HR106_109-leadacid-temp-limits.md) |
| HR 109 | TemprUpperLimitChg | Lead-acid charge high-temperature limit | °C | 0.1 (int16 signed) | 1 | no | medium (unit/sign), low (name) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR106_109-leadacid-temp-limits](HR106_109-leadacid-temp-limits.md) |
| HR 110 bit 0 | FunctionEn1.ubPVGridOffEn | PV grid-off (battery-less off-grid) enable | bool | — | — | yes | very high | — | — | HMI trace | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bit 1 | FunctionEn1.ubFastZeroExport | Fast zero-export enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bit 2 | FunctionEn1.ubMicroGridEn | Micro-grid enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bit 3 | FunctionEn1.ubBatShared | Battery shared (parallel) enable | bool | — | — | yes | very high | — | — | HMI trace | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bit 4 | FunctionEn1.ubChgLastEn | Charge-last enable | bool | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bits 12-13 | FunctionEn1.PVCTSampleRatio | PV CT sample ratio (0 = 1/1000, 1 = 1/3000) | enum | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 110 bits 5-6 | FunctionEn1.CTSampleRatio | CT sample ratio (0 = 1/1000, 1 = 1/3000) | enum | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR110-FunctionEn1](HR110-FunctionEn1.md) |
| HR 112 | SetSystemType | Parallel system type | — (enum) | 1 | 0 | yes | very high (0/1/3); value 2 low | — | — | HMI trace | [HR112-SetSystemType](HR112-SetSystemType.md) |
| HR 113 | SetComposedPhase | Composed (output) phase in a parallel system | — (enum) | 1 | 0 | yes | high (1/2/3; PDF names the phases differently) | — | — | HMI trace | [HR113-SetComposedPhase](HR113-SetComposedPhase.md) |
| HR 114 | ClearFunction | Clear parallel fault code (command) | — | 1 | 0 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR114_119-clear-and-derate](HR114_119-clear-and-derate.md) |
| HR 115 | OVFDerateStartPoint | Over-frequency derate start | Hz | 0.01 | 2 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR114_119-clear-and-derate](HR114_119-clear-and-derate.md) |
| HR 116 | PtoUserStartdischg | Grid import level to start battery discharge | W | 1 | 0 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR114_119-clear-and-derate](HR114_119-clear-and-derate.md) |
| HR 118 | VbatStartDerating | Lead-acid discharge derate start voltage | V | 0.1 | 1 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR114_119-clear-and-derate](HR114_119-clear-and-derate.md) |
| HR 119 | wCT_PowerOffset | CT power offset | W | 1 (int16 signed) | 0 | yes | very high (range: conflict) | — | — | HMI trace | [HR114_119-clear-and-derate](HR114_119-clear-and-derate.md) |
| HR 120 bit 0 | stSysEnable.HalfHourACChrStartEn | Half-hour AC-charge start enable | bool | — | — | no | low (no ARM reader; masked out of the DSP push) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR120-SysEnable](HR120-SysEnable.md) |
| HR 120 bit 6 | stSysEnable.OnGridEODType | On-grid EOD by (0 voltage, 1 SOC) | enum | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR120-SysEnable](HR120-SysEnable.md) |
| HR 120 bit 7 | stSysEnable.GenChargeType | Generator charge type (0 voltage, 1 SOC) | enum | — | — | yes | very high | — | — | HMI trace | [HR120-SysEnable](HR120-SysEnable.md) |
| HR 120 bits 1-3 | stSysEnable.ACChargeType | AC charge based on (0-5) | enum | — | — | yes | high | — | — | HMI trace | [HR120-SysEnable](HR120-SysEnable.md) |
| HR 120 bits 4-5 | stSysEnable.DischgCtrlType | Discharge control (0 voltage, 1 SOC) | enum | — | — | yes | very high (0, 1); conflict (2) | — | — | HMI trace | [HR120-SysEnable](HR120-SysEnable.md) |
| HR 121 | Q2_QV | Q(V) curve point 2 (bus-volt-high EE) | V | 0.1 | 1 | no | low (not served: reads constant 0 on ceaa-07xx; PDF unit ambiguous) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR121_125-reactive-derate-eps](HR121_125-reactive-derate-eps.md) |
| HR 124 | OVFDerateEndPoint | Over-frequency derate end | Hz | 0.01 | 2 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR121_125-reactive-derate-eps](HR121_125-reactive-derate-eps.md) |
| HR 125 | SOCLowLimitForEPSDischg | Off-grid discharge cut-off SOC | % | 1 | 0 | yes | very high (range: conflict) | — | — | HMI trace | [HR121_125-reactive-derate-eps](HR121_125-reactive-derate-eps.md) |
| HR 126 | OptimalChg_DisChg.Time0-Time7 | half-hour charge/discharge marks 00:00-04:00 (2 bits/slot) | enum ×8 | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR126_131-OptimalChg_DisChg](HR126_131-OptimalChg_DisChg.md) |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | half-hour charge/discharge marks 04:00-08:00 (2 bits/slot) | enum ×8 | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR126_131-OptimalChg_DisChg](HR126_131-OptimalChg_DisChg.md) |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | half-hour charge/discharge marks 08:00-12:00 (2 bits/slot) | enum ×8 | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR126_131-OptimalChg_DisChg](HR126_131-OptimalChg_DisChg.md) |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | half-hour charge/discharge marks 12:00-16:00 (2 bits/slot) | enum ×8 | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR126_131-OptimalChg_DisChg](HR126_131-OptimalChg_DisChg.md) |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | half-hour charge/discharge marks 16:00-20:00 (2 bits/slot) | enum ×8 | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR126_131-OptimalChg_DisChg](HR126_131-OptimalChg_DisChg.md) |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | half-hour charge/discharge marks 20:00-00:00 (2 bits/slot) | enum ×8 | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR126_131-OptimalChg_DisChg](HR126_131-OptimalChg_DisChg.md) |
| HR 132 (byte order unstated) | BatCellVoltLow | Battery cell voltage lower limit | V | 0.1 | 1 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 132 (byte order unstated) | BatCellVoltHigh | Battery cell voltage upper limit | V | 0.1 | 1 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 133 high byte (inferred) | BatCellParaNum | Battery cells in parallel | — | 1 | 0 | no | low (as above) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 133 low byte (inferred) | BatCellSerialNum | Battery cells in series | — | 1 | 0 | no | low (served; meaning + byte split from PDF and boot value only) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 134 | UVFDerateStartPoint | Under-frequency derate start | Hz | 0.01 | 2 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 135 | UVFDerateEndPoint | Under-frequency derate end | Hz | 0.01 | 2 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 136 | OVFDerateRatio | Frequency derate slope | %Pm/Hz | 1 | 0 | no | low (not served; PDF name/description disagree) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 137 | SpecLoadCompensate | Special-load compensation max | W | 1 | 0 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 138 | ChargePowerPercentCMD | Charge power percent | % | 0.1 | 1 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 139 | DischgPowerPercentCMD | Discharge power percent | % | 0.1 | 1 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 140 | ACChgPowerCMD | AC-charge power percent | % | 0.1 | 1 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 141 | ChgFirstPowerCMD | Charge-first power percent | % | 0.1 | 1 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 142 | ForcedDischgPowerCMD | Forced-discharge power percent | % | 0.1 | 1 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 143 | ActivePowerPercentCMD | Active power percent | % | 0.1 | 1 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR132_143-batcell-derate-powercmd](HR132_143-batcell-derate-powercmd.md) |
| HR 144 | FloatChargeVolt | lead-acid floating voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace | [HR099_102-leadacid-charge](HR099_102-leadacid-charge.md) |
| HR 145 | OutputPrioConfig | Output priority | — (enum) | 1 | 0 | no | low (not served on 12000XP: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR145-OutputPrioConfig](HR145-OutputPrioConfig.md) |
| HR 146 | LineMode | AC input range (line mode) | — (enum) | 1 | 0 | yes | very high (values 0/1); value 2 low (PDF only, not storable) | — | — | HMI trace | [HR146-LineMode](HR146-LineMode.md) |
| HR 147 | Battery capacity | battery capacity (HMI: Lead-acid Capacity) | Ah | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR147_148-battery-capacity](HR147_148-battery-capacity.md) |
| HR 148 | Battery nominal Voltage | battery nominal voltage | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR147_148-battery-capacity](HR147_148-battery-capacity.md) |
| HR 149 | EqualizationVolt | equalization voltage | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR149_151-equalization](HR149_151-equalization.md) |
| HR 150 | EqualizationInterval | equalization interval | day | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR149_151-equalization](HR149_151-equalization.md) |
| HR 151 | EqualizationTime | equalization duration | h | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR149_151-equalization](HR149_151-equalization.md) |
| HR 152 hi | ACFirstStartMinute | AC First P1 start minute | min | 1 | 0 | yes | very high | no | low (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field) | HMI trace | [HR152_157-ACFirst-windows](HR152_157-ACFirst-windows.md) |
| HR 152 lo | ACFirstStartHour | AC First P1 start hour | h | 1 | 0 | yes | very high | no | low (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field) | HMI trace | [HR152_157-ACFirst-windows](HR152_157-ACFirst-windows.md) |
| HR 153 hi | ACFirstEndMinute | AC First P1 end minute | min | 1 | 0 | yes | very high | no | low (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field) | HMI trace | [HR152_157-ACFirst-windows](HR152_157-ACFirst-windows.md) |
| HR 153 lo | ACFirstEndHour | AC First P1 end hour | h | 1 | 0 | yes | very high | no | low (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field) | HMI trace | [HR152_157-ACFirst-windows](HR152_157-ACFirst-windows.md) |
| HR 154 hi | ACFirstStartMinute1 | AC First P2 start minute | min | 1 | 0 | yes | very high | no | low (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field) | HMI trace | [HR152_157-ACFirst-windows](HR152_157-ACFirst-windows.md) |
| HR 154 lo | ACFirstStartHour1 | AC First P2 start hour | h | 1 | 0 | yes | very high | no | low (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field) | HMI trace | [HR152_157-ACFirst-windows](HR152_157-ACFirst-windows.md) |
| HR 155 hi | ACFirstEndMinute1 | AC First P2 end minute | min | 1 | 0 | yes | very high | no | low (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field) | HMI trace | [HR152_157-ACFirst-windows](HR152_157-ACFirst-windows.md) |
| HR 155 lo | ACFirstEndHour1 | AC First P2 end hour | h | 1 | 0 | yes | very high | no | low (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field) | HMI trace | [HR152_157-ACFirst-windows](HR152_157-ACFirst-windows.md) |
| HR 156 hi | ACFirstStartMinute2 | AC First P3 start minute | min | 1 | 0 | yes | very high | no | low (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field) | HMI trace | [HR152_157-ACFirst-windows](HR152_157-ACFirst-windows.md) |
| HR 156 lo | ACFirstStartHour2 | AC First P3 start hour | h | 1 | 0 | yes | very high | no | low (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field) | HMI trace | [HR152_157-ACFirst-windows](HR152_157-ACFirst-windows.md) |
| HR 157 hi | ACFirstEndMinute2 | AC First P3 end minute | min | 1 | 0 | yes | very high | no | low (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field) | HMI trace | [HR152_157-ACFirst-windows](HR152_157-ACFirst-windows.md) |
| HR 157 lo | ACFirstEndHour2 | AC First P3 end hour | h | 1 | 0 | yes | very high | no | low (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field) | HMI trace | [HR152_157-ACFirst-windows](HR152_157-ACFirst-windows.md) |
| HR 158 | ACChgStartVolt | AC charge start battery voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace | [HR158_161-ACChg-V-SOC-thresholds](HR158_161-ACChg-V-SOC-thresholds.md) |
| HR 159 | ACChgEndVolt | AC charge end battery voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace | [HR158_161-ACChg-V-SOC-thresholds](HR158_161-ACChg-V-SOC-thresholds.md) |
| HR 160 | ACChgStartSOC | AC charge start SOC | % | 1 | 0 | yes | very high (drawer trace here; render by the hr-charge group) | — | — | HMI trace | [HR158_161-ACChg-V-SOC-thresholds](HR158_161-ACChg-V-SOC-thresholds.md) |
| HR 161 | ACChgEndSOC | AC charge end SOC | % | 1 | 0 | yes | very high (drawer trace here; render by the hr-charge group) | — | — | HMI trace | [HR158_161-ACChg-V-SOC-thresholds](HR158_161-ACChg-V-SOC-thresholds.md) |
| HR 162 | BatLowVoltage | Battery low-warning voltage | V | 0.1 | 1 | yes | very high (range: conflict) | — | — | HMI trace | [HR162_165-BatLow-discharge-cutoff](HR162_165-BatLow-discharge-cutoff.md) |
| HR 163 | BatLowBackVoltage | Battery low-warning recovery voltage | V | 0.1 | 1 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR162_165-BatLow-discharge-cutoff](HR162_165-BatLow-discharge-cutoff.md) |
| HR 164 | BatLowSOC | Battery low-warning SOC | % | 1 | 0 | yes | very high (range: conflict) | — | — | HMI trace | [HR162_165-BatLow-discharge-cutoff](HR162_165-BatLow-discharge-cutoff.md) |
| HR 165 | BatLowBackSOC | Battery low-warning recovery SOC | % | 1 | 0 | no | low (not served: reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR162_165-BatLow-discharge-cutoff](HR162_165-BatLow-discharge-cutoff.md) |
| HR 166 | BatLowtoUtilityVoltage | battery-low-to-utility voltage | V | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD](HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD.md) |
| HR 167 | BatLowtoUtilitySOC | battery-low-to-utility SOC | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD](HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD.md) |
| HR 168 | ACChgBatCurrent | AC charge battery current | A | 1 | 0 | yes | very high | — | — | HMI trace | [HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD](HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD.md) |
| HR 169 | OngridEOD_Voltage | on-grid EOD voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace | [HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD](HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD.md) |
| HR 170 | (unnamed) | relay-override command word | bits | 1 | 0 | no | medium (firmware trace only; PDF blank, no HMI/manual) | — | — | firmware trace | [HR170_175-relay-override-SOCCurve](HR170_175-relay-override-SOCCurve.md) |
| HR 171 | SOCCurve_BatVolt1 | SOC curve battery voltage 1 | V | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR170_175-relay-override-SOCCurve](HR170_175-relay-override-SOCCurve.md) |
| HR 172 | SOCCurve_BatVolt2 | SOC curve battery voltage 2 | V | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR170_175-relay-override-SOCCurve](HR170_175-relay-override-SOCCurve.md) |
| HR 173 | SOCCurve_SOC1 | SOC curve SOC 1 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR170_175-relay-override-SOCCurve](HR170_175-relay-override-SOCCurve.md) |
| HR 174 | SOCCurve_SOC2 | SOC curve SOC 2 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR170_175-relay-override-SOCCurve](HR170_175-relay-override-SOCCurve.md) |
| HR 175 | SOCCurve_InnerResistance | battery inner resistance | mΩ | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR170_175-relay-override-SOCCurve](HR170_175-relay-override-SOCCurve.md) |
| HR 176 | MaxGridInputPower | Max grid input power | kW | 0.1 | 1 | no | medium (HMI render + PDF name; unit conflicts with PDF; manual silent) | — | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 177 | GenRatePower | Max generator input power | W | 1 | 0 | yes | very high | — | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 178 hi bit 0 | Fan2Slope | Fan 2 slope enable | — | 1 | 0 | yes | high | — | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 178 hi bits 1-7 | Fan2MaxSpeed | Fan 2 max speed | % | 1 | 0 | yes | high | — | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 178 lo bit 0 | Fan1Slope | Fan 1 slope enable | — | 1 | 0 | yes | high | — | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 178 lo bits 1-7 | Fan1MaxSpeed | Fan 1 max speed | % | 1 | 0 | yes | high | — | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b0 | ACCTDirection | AC CT direction reversed | enum | — | — | no | medium (PDF + drawer trace; field not on a 12000XP page) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b1 | PVCTDirection | PV CT direction | enum | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b11 | ACCoupleEn | AC couple enable | bool | — | — | no | medium (drawer trace; only the clear state rendered) | — | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b12 | PVArcEn | PV arc (AFCI) enable | bool | — | — | yes | high | — | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b13 | SmartLoadEn | Smart load enable | bool | — | — | yes | high | — | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b14 | RSDDisable | Rapid shutdown **disable** (0 = RSD enabled) | bool | — | — | yes | high | — | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b15 | GridAlwaysOn | Smart-load port grid always on | bool | — | — | yes | high | — | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b2 | AFCIAlarmClr | PV arc fault clear (write 1 to clear) | enum | — | — | no | medium (PDF + drawer trace; HMI shows the action text `Clear`, value not rendered) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b3 | BatWakeupEn | battery wake-up enable | enum | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b4 | VoltWattEn | volt-watt enable | enum | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b5 | TriptimeUnit | trip-time unit | enum | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b6 | ActPowerCMDEn | active-power command enable | enum | — | — | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 179 b8 | GenBoostEn | Generator boost enable | bool | — | — | yes | high | — | — | HMI trace | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 180 | AFCIArcThreshold | AFCI arc threshold | — | 1 | 0 | no | low (PDF name only; served raw, no HMI/manual) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR176_180-power-caps-fans-FunctionEn2](HR176_180-power-caps-fans-FunctionEn2.md) |
| HR 181 | VoltWatt_V1 | volt-watt V1 | V | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 182 | VoltWatt_V2 | volt-watt V2 | V | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 183 | VoltWatt_DelayTime | volt-watt delay | ms | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 184 | VoltWatt_P2 | volt-watt P2 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 185 | Vref_QV | Q(V) reference voltage | V | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 186 | Vref_filtertime | Q(V) reference filter time | s | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 187 | Q3_QV | Q(V) Q3 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 188 | Q4_QV | Q(V) Q4 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 189 | P1_QP | Q(P) P1 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 190 | P2_QP | Q(P) P2 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 191 | P3_QP | Q(P) P3 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 192 | P4_QP | Q(P) P4 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 193 | UVFIncreaseRatio | under-frequency loading slope | %Pm/Hz | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf | [HR181_193-VoltWatt-QV-QP-unserved](HR181_193-VoltWatt-QV-QP-unserved.md) |
| HR 194 | GenChgStartVolt | generator charge start battery voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace | [HR194_198-generator-charge](HR194_198-generator-charge.md) |
| HR 195 | GenChgEndVolt | generator charge end battery voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace | [HR194_198-generator-charge](HR194_198-generator-charge.md) |
| HR 196 | GenChgStartSOC | generator charge start battery SOC | % | 1 | 0 | yes | very high | — | — | HMI trace | [HR194_198-generator-charge](HR194_198-generator-charge.md) |
| HR 197 | GenChgEndSOC | generator charge end battery SOC | % | 1 | 0 | yes | very high | — | — | HMI trace | [HR194_198-generator-charge](HR194_198-generator-charge.md) |
| HR 198 | MaxGenChgBatCurr | generator charge battery current | A | 1 | 0 | yes | high | — | — | HMI trace | [HR194_198-generator-charge](HR194_198-generator-charge.md) |
| HR 201 | PVChgFirstStopVolt | PV-charge-first stop voltage | V | 0.1 | 1 | no | medium (HMI render; manual + PDF silent) | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 204 | BatCapacityMirror | battery capacity (mirror of HR 147) | Ah | 1 | 0 | no | medium (firmware trace: same RAM as HR 147) | — | — | firmware trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 213 | SmartLoadStartVolt | Smart load start voltage | V | 0.1 | 1 | yes | high | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 214 | SmartLoadEndVolt | Smart load end voltage | V | 0.1 | 1 | yes | high | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 215 | SmartLoadStartSOC | Smart load start SOC | % | 1 | 0 | yes | high (drawer trace + unseeded screen shows the getter's boot value = manual default; not seeded) | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 216 | SmartLoadEndSOC | Smart load end SOC | % | 1 | 0 | yes | high (drawer trace + unseeded screen shows the getter's boot value = manual default; not seeded) | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 217 | SmartLoadStartPVPower | Smart load start PV power | kW | 0.1 | 1 | yes | high | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 220 | ACCoupleStartSOC | AC couple start SOC | % | 1 | 0 | yes | high (drawer trace + unseeded screen shows the getter's boot value = manual default; not seeded) | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 221 | ACCoupleEndSOC | AC couple end SOC | % | 1 | 0 | yes | high (drawer trace + unseeded screen shows the getter's boot value = manual default; not seeded) | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 222 | ACCoupleStartVolt | AC couple start voltage | V | 0.1 | 1 | yes | high | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 223 | ACCoupleEndVolt | AC couple end voltage | V | 0.1 | 1 | yes | high | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 224 | (unknown) | runtime word `0x2000d0ea` | — | 1 | 0 | no | low (firmware trace only, meaning unknown) | — | — | firmware trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 225 | (unknown) | settings word `+0x2c` | — | 1 | 0 | no | low (firmware trace only, meaning unknown) | — | — | firmware trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 226 b15 | GenQuickChargeStart | Generator quick charge start | bool | — | — | no | medium (HMI render; manual silent) | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 226 b2 | GridCTConnection | Grid CT connection | bool | — | — | no | medium (HMI render; manual + PDF silent) | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 226 b4 | NPEConnectInner | N-PE connect (inner) | bool | — | — | yes | high | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 227 | SystemChargeSOCLimit | System charge SOC limit | % | 1 | 0 | no | medium (HMI render; manual + PDF silent) | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 228 | SystemChargeVoltLimit | System charge voltage limit | V | 0.1 | 1 | no | medium (HMI render; manual + PDF silent) | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 229 | (unknown) | settings word `+0x84` | — | 1 | 0 | no | low (firmware trace only; boot 360) | — | — | firmware trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 234 | (unknown) | runtime word `0x2000d178` | — | 1 | 0 | no | low (firmware trace only) | — | — | firmware trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 237 | GenCoolTime | Generator cool-down time | min | 0.1 | 1 | no | medium (HMI render; manual silent) | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 246 hi b0 | Fan4Slope | Fan 4 slope enable | bool | — | — | yes | high | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 246 hi b1-7 | Fan4MaxSpeed | Fan 4 max speed | % | 1 | 0 | yes | high | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 246 lo b0 | Fan3Slope | Fan 3 slope enable | bool | — | — | no | medium (drawer trace + manual "Fan1-Fan5"; Fan3 not on the 12000XP page) | — | — | firmware trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 246 lo b1-7 | Fan3MaxSpeed | Fan 3 max speed | % | 1 | 0 | no | medium (same) | — | — | firmware trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 247 b0 | Fan5Slope | Fan 5 slope enable | bool | — | — | yes | high | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 247 b1-7 | Fan5MaxSpeed | Fan 5 max speed | % | 1 | 0 | yes | high | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 253 | RecoveryThresholdSOC | Discharge recovery threshold SOC | % | 1 | 0 | no | medium (drawer trace + unseeded screen `10%` = getter boot 10; manual silent on the field) | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 254 | RecoveryThresholdVolt | Discharge recovery threshold voltage | V | 0.1 | 1 | no | medium (HMI render; manual names only the +2 V behaviour, not the field) | — | — | HMI trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| HR 255 | (unknown) | runtime byte `0x2000d190` | — | 1 | 0 | no | low (firmware trace only) | — | — | firmware trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
| other 199-252 | — | not served | — | — | — | no | low (reads constant 0 on ceaa-07xx) | — | — | firmware trace | [HR199_255-beyond-spec](HR199_255-beyond-spec.md) |
