# The register explanations, by subject

One file per subject. Its tables are generated from [`data/`](../data/README.md), and the text around them is written by hand. To find a register by
number, use [`by-register.md`](../generated/by-register.md), or [`by-field.md`](../generated/by-field.md) by name.

| file | subject | registers |
|---|---|---|
| [operating-state](operating-state.md) | Operating state | IR 0 |
| [faults](faults.md) | Faults and warnings | IR 6, IR 60-63 |
| [event-history](event-history.md) | Fault and warning history | IR 400-519, IR 600-899, IR 1000-1119 |
| [pv](pv.md) | PV input | IR 1-3, IR 7-9, HR 20, HR 22 |
| [battery](battery.md) | Battery readings | IR 4-5, IR 10-11, IR 107 |
| [battery-setup](battery-setup.md) | Battery type, capacity and charge settings | HR 99-102, HR 106-109, HR 132-144, HR 147-151, HR 204, HR 227-228 |
| [bms](bms.md) | BMS data | IR 81-106 |
| [battery-packs](battery-packs.md) | Per-pack battery data | IR 5000-5026, IR 5030-5056, IR 5060-5086, IR 5090-5116 |
| [temperatures-fans](temperatures-fans.md) | Temperatures and fans | IR 64-67, IR 108-112, HR 178, HR 246-247 |
| [grid](grid.md) | Grid voltage, frequency and type | IR 12-15, IR 193-194, HR 146, HR 203, HR 205 |
| [grid-power](grid-power.md) | Grid import, export and peak shaving | IR 26-27, HR 103, HR 176, HR 206-212, HR 218-219, HR 232 |
| [grid-protection](grid-protection.md) | Grid protection | IR 71-75, HR 23-62 |
| [reactive-power](reactive-power.md) | Reactive power and frequency response | HR 92-97, HR 121, HR 124-125, HR 181-193 |
| [inverter-power](inverter-power.md) | Inverter power, current and bus voltage | IR 16-19, IR 38-39, IR 120, HR 63 |
| [off-grid-output](off-grid-output.md) | Off-grid (EPS) output | IR 20-25, IR 127-138, IR 175, HR 90-91, HR 145 |
| [energy](energy.md) | Energy counters | IR 28-37, IR 40-59 |
| [load-power](load-power.md) | Load power and energy | IR 170-173, IR 211-212 |
| [generator](generator.md) | Generator | IR 121-126, IR 195-196, HR 177, HR 194-198, HR 237 |
| [ac-first](ac-first.md) | AC First windows | HR 152-157 |
| [ac-charge](ac-charge.md) | AC charging | HR 126-131, HR 158-161 |
| [schedules](schedules.md) | Charge and discharge schedules | HR 64-89, HR 201 |
| [discharge-limits](discharge-limits.md) | Discharge limits and low-battery warnings | HR 104-105, HR 114-116, HR 118-119, HR 162-169, HR 202, HR 253-254 |
| [ac-couple-smart-load](ac-couple-smart-load.md) | AC couple and smart load | IR 77, IR 153, IR 232-235, HR 213-217, HR 220-223 |
| [arc-fault](arc-fault.md) | PV arc-fault detection (AFCI) | IR 140-152, HR 180 |
| [parallel](parallel.md) | Parallel operation | IR 113, HR 112-113 |
| [function-switches](function-switches.md) | Function switches: HR 21, 110 and 120 | HR 21, HR 110, HR 120 |
| [function-switches-2](function-switches-2.md) | Function switches: HR 179 and 226 | HR 179, HR 226 |
| [identity](identity.md) | Model, serial number and firmware versions | HR 0-10 |
| [device-settings](device-settings.md) | Clock, address and language | HR 12-16 |
| [commands](commands.md) | Reset and restart commands | HR 11 |
| [diagnostics](diagnostics.md) | Unnamed and internal registers | IR 68-70, IR 76, IR 78-80, IR 114-119, IR 139, IR 174, IR 197-204, IR 210, IR 213, IR 521-598, HR 170-175, HR 199-200, HR 224-225, HR 229-231, HR 233-236, HR 238-245, HR 248-252, HR 255 |
| [gridboss-smart-ports](gridboss-smart-ports.md) | GridBOSS: smart ports | IR 131, HR 20, HR 224-322, HR 2000-2107 |
| [gridboss-voltages-powers](gridboss-voltages-powers.md) | GridBOSS: voltages, currents and powers | IR 1-41 |
| [gridboss-energy](gridboss-energy.md) | GridBOSS: energy counters | IR 42, IR 44, IR 46, IR 48, IR 50, IR 52, IR 54, IR 56, IR 58, IR 60, IR 62, IR 64, IR 66, IR 68-69, IR 72-73, IR 76-77, IR 80-81, IR 84-85, IR 88-89, IR 92-93, IR 96-97, IR 100-101, IR 104-105, IR 108-109, IR 112-113, IR 116-117 |
| [gridboss-status](gridboss-status.md) | GridBOSS: status, relays and diagnostics | IR 0, IR 120-130, IR 500-519, IR 555-593, IR 595-599 |
| [gridboss-service](gridboss-service.md) | GridBOSS: service, calibration and leftovers | HR 17-19, HR 98, HR 111, HR 117, HR 122-123, HR 4097-4137, HR 4500-4509 |

## Where the old files went

Until December 2026 there was one file per register or group. Links in older commits and notes use those names.

| old file | now in |
|---|---|
| `IR000-State.md` | [operating-state](operating-state.md) |
| `IR001_003-Vpv1_Vpv3.md` | [pv](pv.md) |
| `IR004-Vbat.md` | [battery](battery.md) |
| `IR005-SOC_SOH.md` | [battery](battery.md) |
| `IR006-InternalFault.md` | [faults](faults.md) |
| `IR007_009-Ppv1_Ppv3.md` | [pv](pv.md) |
| `IR010_011-Pcharge_Pdischarge.md` | [battery](battery.md) |
| `IR012_014-VacR_VacS_VacT.md` | [grid](grid.md) |
| `IR015-Fac.md` | [grid](grid.md) |
| `IR016_017-Pinv_Prec.md` | [inverter-power](inverter-power.md) |
| `IR018-IinvRMS.md` | [inverter-power](inverter-power.md) |
| `IR019-PF.md` | [inverter-power](inverter-power.md) |
| `IR020_025-EPS-output.md` | [off-grid-output](off-grid-output.md) |
| `IR026_027-Ptogrid_Ptouser.md` | [grid-power](grid-power.md) |
| `IR028_059-energy-counters.md` | [energy](energy.md) |
| `IR038_039-Vbus1_Vbus2.md` | [inverter-power](inverter-power.md) |
| `IR060_063-FaultCode_WarningCode.md` | [faults](faults.md) |
| `IR064_067-temperatures.md` | [temperatures-fans](temperatures-fans.md) |
| `IR068_139-reserved-gaps.md` | [diagnostics](diagnostics.md) |
| `IR069_070-RunningTime.md` | [diagnostics](diagnostics.md) |
| `IR071_075-AutoTest.md` | [grid-protection](grid-protection.md) |
| `IR077-ACInputType.md` | [ac-couple-smart-load](ac-couple-smart-load.md) |
| `IR081_106-BMS.md` | [bms](bms.md) |
| `IR107-BatVoltSample_INV.md` | [battery](battery.md) |
| `IR108_112-aux-temps-dormant.md` | [temperatures-fans](temperatures-fans.md) |
| `IR113-ParallelInfo.md` | [parallel](parallel.md) |
| `IR120-VBusP.md` | [inverter-power](inverter-power.md) |
| `IR121_126-generator.md` | [generator](generator.md) |
| `IR127_138-EPS-split-phase.md` | [off-grid-output](off-grid-output.md) |
| `IR140_152-AFCI.md` | [arc-fault](arc-fault.md) |
| `IR153_235-beyond-spec.md` | [grid](grid.md), [off-grid-output](off-grid-output.md), [load-power](load-power.md), [generator](generator.md), [ac-couple-smart-load](ac-couple-smart-load.md), [diagnostics](diagnostics.md) |
| `IR400_1119-event-history.md` | [event-history](event-history.md) |
| `IR521_598-extended-block.md` | [diagnostics](diagnostics.md) |
| `IR5000_5126-perpack.md` | [battery-packs](battery-packs.md) |
| `HR000_001-model-code.md` | [identity](identity.md) |
| `HR002_006-SN.md` | [identity](identity.md) |
| `HR007_008-FW-code.md` | [identity](identity.md) |
| `HR009_010-FW-versions.md` | [identity](identity.md) |
| `HR011-ResetSetting.md` | [commands](commands.md) |
| `HR012_014-Time.md` | [device-settings](device-settings.md) |
| `HR015-ComAddr.md` | [device-settings](device-settings.md) |
| `HR016-Language.md` | [device-settings](device-settings.md) |
| `HR020-PVInputModel.md` | [pv](pv.md) |
| `HR021-FuncEn.md` | [function-switches](function-switches.md) |
| `HR022-StartPVVolt.md` | [pv](pv.md) |
| `HR023_024-ConnectTime_ReconnectTime.md` | [grid-protection](grid-protection.md) |
| `HR025_062-grid-protection.md` | [grid-protection](grid-protection.md) |
| `HR063-PowerSoftStartSlope.md` | [inverter-power](inverter-power.md) |
| `HR064_089-charge-discharge-schedule.md` | [schedules](schedules.md) |
| `HR090_091-EPS-output.md` | [off-grid-output](off-grid-output.md) |
| `HR092_097-reactive-power-curve.md` | [reactive-power](reactive-power.md) |
| `HR099_102-leadacid-charge.md` | [battery-setup](battery-setup.md) |
| `HR103-MaxBackFlow.md` | [grid-power](grid-power.md) |
| `HR104-DischgChgSWCMD.md` | [discharge-limits](discharge-limits.md) |
| `HR105-EOD.md` | [discharge-limits](discharge-limits.md) |
| `HR106_109-leadacid-temp-limits.md` | [battery-setup](battery-setup.md) |
| `HR110-FunctionEn1.md` | [function-switches](function-switches.md) |
| `HR112-SetSystemType.md` | [parallel](parallel.md) |
| `HR113-SetComposedPhase.md` | [parallel](parallel.md) |
| `HR114_119-clear-and-derate.md` | [discharge-limits](discharge-limits.md) |
| `HR120-SysEnable.md` | [function-switches](function-switches.md) |
| `HR121_125-reactive-derate-eps.md` | [reactive-power](reactive-power.md) |
| `HR126_131-OptimalChg_DisChg.md` | [ac-charge](ac-charge.md) |
| `HR132_143-batcell-derate-powercmd.md` | [battery-setup](battery-setup.md) |
| `HR145-OutputPrioConfig.md` | [off-grid-output](off-grid-output.md) |
| `HR146-LineMode.md` | [grid](grid.md) |
| `HR147_148-battery-capacity.md` | [battery-setup](battery-setup.md) |
| `HR149_151-equalization.md` | [battery-setup](battery-setup.md) |
| `HR152_157-ACFirst-windows.md` | [ac-first](ac-first.md) |
| `HR158_161-ACChg-V-SOC-thresholds.md` | [ac-charge](ac-charge.md) |
| `HR162_165-BatLow-discharge-cutoff.md` | [discharge-limits](discharge-limits.md) |
| `HR166_169-BatLowtoUtility-ACChgCurr-OngridEOD.md` | [discharge-limits](discharge-limits.md) |
| `HR170_175-relay-override-SOCCurve.md` | [diagnostics](diagnostics.md) |
| `HR176_180-power-caps-fans-FunctionEn2.md` | [temperatures-fans](temperatures-fans.md), [grid-power](grid-power.md), [generator](generator.md), [arc-fault](arc-fault.md), [function-switches-2](function-switches-2.md) |
| `HR181_193-VoltWatt-QV-QP-unserved.md` | [reactive-power](reactive-power.md) |
| `HR194_198-generator-charge.md` | [generator](generator.md) |
| `HR199_223-beyond-spec.md` | [battery-setup](battery-setup.md), [grid](grid.md), [grid-power](grid-power.md), [schedules](schedules.md), [discharge-limits](discharge-limits.md), [ac-couple-smart-load](ac-couple-smart-load.md), [diagnostics](diagnostics.md) |
| `HR224_255-beyond-spec.md` | [battery-setup](battery-setup.md), [temperatures-fans](temperatures-fans.md), [grid-power](grid-power.md), [generator](generator.md), [discharge-limits](discharge-limits.md), [function-switches-2](function-switches-2.md), [diagnostics](diagnostics.md) |
| `GB-HR017_019-test-mode-device-type.md` | [gridboss-service](gridboss-service.md) |
| `GB-HR020-SmartPortMode.md` | [gridboss-smart-ports](gridboss-smart-ports.md) |
| `GB-HR098_123-leftover-settings.md` | [gridboss-service](gridboss-service.md) |
| `GB-HR224_322-smart-ports.md` | [gridboss-smart-ports](gridboss-smart-ports.md) |
| `GB-HR2000_2107-smart-load-options.md` | [gridboss-smart-ports](gridboss-smart-ports.md) |
| `GB-HR4097_4509-calibration-service.md` | [gridboss-service](gridboss-service.md) |
| `GB-IR001_025-voltages-currents.md` | [gridboss-voltages-powers](gridboss-voltages-powers.md) |
| `GB-IR026_041-powers.md` | [gridboss-voltages-powers](gridboss-voltages-powers.md) |
| `GB-IR042_119-energy.md` | [gridboss-energy](gridboss-energy.md) |
| `GB-IR120_130-status-frequency.md` | [gridboss-status](gridboss-status.md) |
| `GB-IR500_599-diagnostics.md` | [gridboss-status](gridboss-status.md) |
