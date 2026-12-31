# Function switches: HR 21, 110 and 120

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP HR 21, 110, 120; 18kPV HR 21, 110, 120; 6000XP HR 21, 110, 120; XR 60 HR 21, 110, 120.

**Also on this subject:**

- [function-switches-2](function-switches-2.md): HR 226 b10 Smart port box, enable

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| HR 21 b0 | FuncEn.EPSEn | all | Off-grid (EPS) output | Enables the backup output. | HMI trace |
| HR 21 b1 | FuncEn.OVFLoadDerateEn | all | Over-frequency derating | Lowers the power at high grid frequency, by the Modbus PDF. **12000XP:** Reaches the DSP, which never tests it in any version we have. **18kPV:** Off, power isn't lowered at high frequency (HR 115, 124, 136). **6000XP:** Reaches the DSP, which never tests it in any version we have. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 b2 | FuncEn.DRMSEn | all | Demand response (DRMS) | Enables demand response, by the Modbus PDF. **18kPV:** Demand response inputs work only while this is on, with grid rule 2 or 3 (Australia, New Zealand) and HR 1 bit 3 clear, so not on a US unit. **XR 60:** Only with grid type 2 or 3: demand response inputs then stop the unit or limit its power to 0, 75 or 100 %. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 b3 | FuncEn.LVRTEn | all | Low-voltage ride-through | Enables low-voltage ride-through, by the Modbus PDF. **18kPV:** On US units: below 120.0 V or above 264.0 V the inverter stays connected with its output held back. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 b4 | FuncEn.AntiIslandEn | all | Anti-islanding | Enables anti-islanding protection, by the Modbus PDF. **12000XP:** Reaches the DSP, which never tests it in any version we have. **18kPV:** Turns on the active test for a lost grid. Read in the DSP's code, not run. **6000XP:** Reaches the DSP, which never tests it in any version we have. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 b5 | FuncEn.NeutralDetectEn | all | Neutral detection | Enables the check of the neutral or ground connection, by the Modbus PDF. **18kPV:** Off, the inverter skips the neutral check (E023, limit HR 242). | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 b6 | FuncEn.GridOnPowerSSEn | all | Soft start on the grid | Raises the power slowly after connecting to the grid, by the Modbus PDF. **12000XP:** Reaches the DSP, which never tests it in any version we have. **18kPV:** The DSP ramps the power up (HR 63) only while it is set. **6000XP:** Reaches the DSP, which never tests it in any version we have. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 b7 | FuncEn.ACChargeEn | all | AC charging | Lets the grid charge the battery. **12000XP:** HR 120 bits 1-3 decide it instead. | HMI trace |
| HR 21 b8 | FuncEn.SWSeamlesslyEn | all | Seamless off-grid switching | Switches to backup output without a gap when the grid fails. | HMI trace |
| HR 21 b9 | FuncEn.SetToStandby | all | Normal or standby | The run state. 0 = Standby; 1 = Normal. **12000XP:** Standby doesn't survive a restart. **GridBOSS:** Every boot sets it back to 1, and it has no effect. | HMI trace |
| HR 21 b10 | FuncEn.ForcedDischgEn | all | Forced discharge | Enables forced discharge in its time windows (HR 82-89). **12000XP:** Reaches the DSP, but its time windows aren't served here. If bits 10 and 11 are both set, a restart clears both. **6000XP:** If bits 10 and 11 are both set, a restart clears both. | HMI trace |
| HR 21 b11 | FuncEn.ForcedChgEn | all | PV charge priority | Charges the battery from PV first. The Modbus PDF calls it forced charging. **12000XP:** Reaches the DSP, which never acts on it. PV priority is AC First here (HR 152-157). **6000XP:** Reaches the DSP, which never acts on it. PV priority is AC First here (HR 152-157). | HMI trace |
| HR 21 b12 | FuncEn.ISOEn | all | PV insulation check | Checks the insulation resistance of the PV strings. **18kPV:** Off, the DSP skips the insulation test. | HMI trace |
| HR 21 b13 | FuncEn.GFCIEn | all | Ground-fault detection | Enables ground-fault (GFCI) detection, by the Modbus PDF. **12000XP:** Reaches the DSP from App 0x07, but DSP 0x09 never tests it. **18kPV:** Off, the DSP clears W021. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 b14 | FuncEn.DCIEn | all | DC-injection check | Enables the DC-injection check, by the Modbus PDF. **18kPV:** Off, there is no W022. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 b15 | FuncEn.FeedInGridEn | all | Export to grid | Allows export to the grid. **12000XP:** Not published: the owner's decision. Grid defaults 1 and 5 clear it. **18kPV:** Clearing it zeroes HR 103. **6000XP:** Not published: the owner's decision. **XR 60:** Clearing it zeroes HR 103. | HMI trace |
| HR 110 b0 | FunctionEn1.ubPVGridOffEn | all | Off-grid without a battery | Lets the inverter supply its off-grid output from PV alone, with no battery. **18kPV:** The screen calls it No Battery. | HMI trace |
| HR 110 b1 | FunctionEn1.ubFastZeroExport | all | Fast zero export | Tightens the control that keeps power from being exported. **12000XP:** Stored, but nothing uses it. **18kPV:** The DSP's export limit goes to 0 W. **XR 60:** Sets the export limit to 0. Writing it also clears HR 21 bit 15 and HR 103. | HMI trace |
| HR 110 b2 | FunctionEn1.ubMicroGridEn | all | Micro-grid | For a generator wired to the grid terminal. **12000XP:** Stored, but nothing uses it. **18kPV:** Exports nothing, takes 45-65 Hz, caps the input at HR 177 and charges to HR 197 or HR 195, after about 5 minutes. **XR 60:** Widens the grid frequency window to 45-65 Hz. **GridBOSS:** Setting it opens the frequency limits (HR 27, 28, 42, 43, 46, 47, 50, 51) to 45-65 Hz and clears several bits of HR 21. Clearing it doesn't bring them back. | HMI trace |
| HR 110 b3 | FunctionEn1.ubBatShared | all | Shared battery | The units of a parallel system share one battery bank. **12000XP:** Writing HR 112 sets or clears it. While HR 112 isn't 0, it widens the limits of HR 101 and 102 to the whole system. | HMI trace |
| HR 110 b4 | FunctionEn1.ubChgLastEn | all | Charge last | Battery charging gets PV power last. **12000XP:** Stored, but nothing uses it. **18kPV:** The battery gets PV only when the inverter can't put out more: its output is within about 50 W of its limit. **XR 60:** While it is set and nothing asks for charging, the battery gets no charge power, even from surplus PV. | HMI trace |
| HR 110 b5-6 | FunctionEn1.CTSampleRatio | all | CT ratio | The winding ratio of the grid CT. **12000XP:** 0 = 1000:1; 1 = 3000:1; 2 = 2000:1. The screen shows it only while HR 226 bit 2 (grid CT connection) is on. **18kPV:** 0 = 1000:1; 1 = 3000:1; 2 = 2000:1. The CT that comes with it is 3000:1. From DSP 0x1F it forms one number with bits 12-13: bits 12-13 times 4 plus this. 3 is then 4000:1 and 4 is 6000:1. **6000XP:** 0 = 1000:1; 1 = 3000:1; 2 = 2000:1. Works only with HR 226 bit 2 on, from DSP 0x0E. **XR 60:** 0 = 1000:1; 1 = 3000:1; 2 = 2000:1. 3 is on no list. The DSP scales it like 1000:1. **GridBOSS:** ⚠️ Changing it restarts the unit. | HMI trace |
| HR 110 b7 | FunctionEn1 bit 7 (unnamed in the Modbus PDF) | 12000XP, 6000XP | Buzzer | Enables the buzzer. The Modbus PDF doesn't name this bit. **GridBOSS:** Cleared at every start. | HMI trace |
| HR 110 b7 | GeneratorTestRun | 18kPV, XR 60 | Generator test run | Runs the generator for a while without charging from it, then clears itself. The name is ours. **18kPV:** 1 starts the generator although the battery doesn't need it, for about 20 minutes, without charging from it. It clears itself then, or if no generator power comes within 2 minutes, and at every start. Other models have the buzzer switch here. **XR 60:** Starts the generator for 20 minutes, then clears itself. Not the buzzer that other models have here. | firmware trace |
| HR 110 b10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | all | Hybrid mode | Enables hybrid mode. The Modbus PDF doesn't name this bit. **12000XP:** Never published: the owner's decision. Exporting also needs HR 21 bit 15. **18kPV:** Off, the DSP doesn't go into the grid-tied states. On by default, and HR 241 writes it. Don't change it. On no screen; read in the DSP's code, not run. **6000XP:** Never published: the owner's decision. **XR 60:** While it is clear, the inverter doesn't connect to the grid. | HMI trace |
| HR 110 b12-13 | FunctionEn1.PVCTSampleRatio | 12000XP, 6000XP | PV CT ratio | The winding ratio of a CT on the PV side, by the Modbus PDF. 0 = 1000:1; 1 = 3000:1. **12000XP:** Stored, but nothing uses it. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 110 b12-13 | CTSampleRatio_high | 18kPV, XR 60 | CT ratio, upper part | The upper two bits of the CT ratio. The Modbus PDF calls them the ratio of a PV CT. **18kPV:** With bits 5-6 one number: 0 = 1000:1, 1 = 3000:1, 2 = 2000:1, 3 = 4000:1, 4 = 6000:1. From DSP 0x1F; before, it has no effect. **XR 60:** With bits 5-6 one number: bits 12-13 times 4 plus bits 5-6. | firmware trace |
| HR 110 b14 | FunctionEn1 bit 14 (unnamed in the Modbus PDF) | 12000XP, 6000XP | Green function | Saves power by switching off an idle off-grid output. The Modbus PDF doesn't name this bit. **12000XP:** Off grid, the output goes off after 10 s under 2.5 W, then tests for a load for 0.2 s every 3 s. The 60 W and 10 minutes in the manuals aren't in the firmware. **6000XP:** Off grid, the output goes off after 10 s under 1.0 W, then tests for a load for 0.2 s every 3 s. The 60 W and 10 minutes in the manual aren't in the firmware. | HMI trace |
| HR 110 b14 | OffGridMode | 18kPV, XR 60 | Off-grid mode | Runs from PV and battery, with the grid as a backup only. It isn't a grid outage. The Modbus PDF doesn't name this bit. **18kPV:** On no screen. With DSP 0x12-0x25 it works all day. From App 0x26 only in the time windows of HR 269-274, which cover the whole day by default. The other models have the green function here. **XR 60:** Stays off the grid while the battery is above the on-grid discharge limit (HR 105, or HR 169 by voltage), and connects again below it. | EG4 Connect app |
| HR 110 b15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | all | Battery ECO | Switches to bypass once the battery is down to the on-grid cut-off while AC charging is off. The Modbus PDF doesn't name this bit. **18kPV:** The DSP takes it once at power-up, and it changes how the relays are switched. The inverter clears it at start with some DSP versions. On no screen. **XR 60:** Not Battery ECO here: read once at start on single units, where it changes the order in which the relays are switched. | HMI trace |
| HR 120 b0 | stSysEnable.HalfHourACChrStartEn | all | Half-hour AC-charge start enable | By the Modbus PDF, the enable for the half-hour schedule table in HR 126-131. No reader is traced. **18kPV:** Stored, but nothing uses it. **6000XP:** Stored, but nothing uses it. **XR 60:** Stored, but nothing uses it. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 120 b1-3 | stSysEnable.ACChargeType | 12000XP, 6000XP, XR 60 | AC charge based on | What decides when the battery charges from the grid. 0 = off; 1 = time windows (HR 68-73); 2 = battery voltage (HR 158/159); 3 = SOC (HR 160/161); 4 = voltage and time; 5 = SOC and time. **12000XP:** 6 and 7 become 1 at boot. **6000XP:** The screen shows 6 and 7 as time windows. **XR 60:** 0 = time; 1 = SOC or voltage; 2 = time and SOC or voltage. Some values stop the AC-charge time windows from applying, which fits 1. EG4 Connect offers only 0-2. | HMI trace |
| HR 120 b1-3 | ACChargeWaitForStart | 18kPV | AC charge waits for the start threshold | Whether charging from the grid waits until the battery falls to the start threshold (HR 160 or HR 158), at any hour, or follows the time windows. These are the Modbus PDF's ACChargeType bits, with another meaning. 0 = in the time windows, whenever below the stop limit; 1 = at any time, once at the start threshold. **18kPV:** Also 2 = in the time windows, once at the start threshold (from App 0x20). With 0 the battery charges inside the time windows, HR 68-73. With 1 the windows don't count: it charges at any hour, once the start threshold is reached. 2-7 act as 0, but from App 0x20 2 means both, the windows and the start threshold. HR 179 bit 9 picks SOC or voltage. | HMI trace |
| HR 120 b4-5 | stSysEnable.DischgCtrlType | all | Discharge control | Whether the discharge limits are read as battery voltage or as SOC. 0 = voltage; 1 = SOC. **12000XP:** 2 and 3 become 0 or 1 at boot, by battery type. Also switches the On Grid EOD row on the screen. **18kPV:** Stored, not shown. HR 179 bit 10 is the discharge page's selector. **6000XP:** The screen follows bit 4 only. **XR 60:** Stored, but nothing uses it: HR 179 bits 9 and 10 make this choice. | HMI trace |
| HR 120 b6 | stSysEnable.OnGridEODType | all | On-grid end of discharge based on | By the Modbus PDF, whether the on-grid end of discharge uses SOC (HR 105) or voltage (HR 169). No screen shows it. 0 = voltage; 1 = SOC. **12000XP:** Reaches the DSP, which never tests it. **18kPV:** Stored, but nothing uses it. **6000XP:** Reaches the DSP, which never tests it. **XR 60:** Stored, but nothing uses it. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 120 b7 | stSysEnable.GenChargeType | all | Generator charge based on | Whether generator charging starts and stops on battery voltage or on SOC (HR 194-197). 0 = voltage; 1 = SOC. **18kPV:** Stored, but nothing acts on it. HR 179 bit 9 makes this choice. **6000XP:** The default is the emulated code's; the manual says voltage. **XR 60:** Stored, but nothing uses it: HR 179 bits 9 and 10 make this choice. **GridBOSS:** HR 179 bit 9 makes this choice. | HMI trace |

<!-- End of the generated part. -->

## Behavior

### HR 21 — FuncEn (function-enable bitfield)

- **Write HR 21 as read-modify-write.** One word holds 16 independent enables.
- **Bit 9 is the run state:** 0 = Standby, 1 = Normal. On the 12000XP, Standby doesn't survive a reboot: the boot check sets the
  bit again.
- **Many bits do nothing on some models.** Bits 0, 2, 3, 7, 8 and 14 have no function on the 12000XP and 6000XP. Neither has
  bit 5 on the 12000XP or bit 13 on the 6000XP. The 18kPV has a screen field for bits 0, 7-11 and 15 only.
- **Bit 7 doesn't enable AC charge on the 12000XP.** HR 120 bits 1-3 do.
- **Bits 10 and 11 can't both stay set** on the 12000XP: the boot check clears both.
- **Bit 11 is PV-first charging** on the 18kPV LCD (`Charge first(PV)`), despite the Modbus PDF's "force charge" name.
- **HR 21 and HR 110 share one 32-bit RAM word** on the 12000XP, HR 21 being the low half.
- ⚠️ **Bit 4 (anti-islanding), 18kPV and XR 60:** it can read on while the disturbance has faded to nothing
  ([docs/31 Q64](../../../31-factory-quirks.md)).

### HR 110 — FunctionEn1 (bitfield)

- **One u16 of feature flags on all three models.** Read-modify-write it: every bit shares the word.
- **Bits 7, 10, 14 and 15 aren't in the Modbus PDF.** Their names come from the 12000XP HMI (`Buzzer Enable`, `Hybrid Mode`,
  `Green Function Enable`, `Battery ECO Enable`).
- **CT ratio (bits 5-6) has three values:** 0 = 1000:1, 1 = 3000:1, 2 = 2000:1. The Modbus PDF lists only 0 and 1.
- **18kPV from DSP `0x1F`: bits 12-13 belong to the CT ratio.** The DSP reads bits 12-13 × 4 + bits 5-6: 3 = 4000:1, 4 = 6000:1, and any other new
  value acts as 1000:1. So setting bits 12-13 changes the grid CT's scale. On older DSP versions they do nothing. It is never a PV CT ratio.
- **What each model has:** bits 0, 3 and 5-6 are used on all three. Bits 1, 2 and 4 are shown only on the 18kPV and are unused on the
  6000XP. Bits 7, 14 and 15 are named only on the 12000XP and 6000XP, and bit 10 only on the 12000XP. No model shows the PV CT ratio (bits
  12-13).
- The further feature word `uFunctionEn2` is HR 179 ([function-switches-2](function-switches-2.md)).
- ⚠️ **Bit 2 (micro-grid), 18kPV, XR 60 and GridBOSS:** turning it off doesn't restore the frequency limits or the
  HR 21 bits it changed ([docs/31 Q54](../../../31-factory-quirks.md)).

### HR 120 — stSysEnable (bitfield)

- **One word of mode selectors.** They choose how AC charging, discharging, the on-grid end of discharge and generator
  charging decide their thresholds, i.e. whether the voltage or the SOC threshold registers are active.
- **ACChargeType (bits 1-3) has six values on the 12000XP and 6000XP.** 4 (voltage and time) and 5 (SOC and time) aren't in
  the Modbus PDF, so a downstream enum should carry 0-5.
- **On the 18kPV ACChargeType is one bit.** 1 means "start from the SOC/voltage start threshold, at any hour", not "by time", and 2-7 act as 0. Newer firmware adds 2, for both.
- **DischgCtrlType 2 ("both") exists only in the Modbus PDF.** Offer 0 and 1.
- **Bit 6 has no control on any model's screen, and bit 0 has no reader on the 12000XP.**
- **On the 18kPV only bits 1-3 have a traced use.** The register is stored as one byte, so the high byte of a write is dropped.

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 21 b0 | FuncEn.EPSEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (1) |
| HR 21 b1 | FuncEn.OVFLoadDerateEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 21 b2 | FuncEn.DRMSEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 21 b3 | FuncEn.LVRTEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 21 b4 | FuncEn.AntiIslandEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 21 b5 | FuncEn.NeutralDetectEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 21 b6 | FuncEn.GridOnPowerSSEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 21 b7 | FuncEn.ACChargeEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (1) |
| HR 21 b8 | FuncEn.SWSeamlesslyEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (1) |
| HR 21 b9 | FuncEn.SetToStandby | enum | — | — | yes | very high | Modbus 0-1; kept at boot 1-1 (1) |
| HR 21 b10 | FuncEn.ForcedDischgEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 21 b11 | FuncEn.ForcedChgEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 21 b12 | FuncEn.ISOEn | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 21 b13 | FuncEn.GFCIEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 21 b14 | FuncEn.DCIEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 21 b15 | FuncEn.FeedInGridEn | bool | — | — | yes | low (user override) | Modbus 0-1 (0) |
| HR 110 b0 | FunctionEn1.ubPVGridOffEn | bool | — | — | yes | very high | Modbus 0-1 (1) |
| HR 110 b1 | FunctionEn1.ubFastZeroExport | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 110 b2 | FunctionEn1.ubMicroGridEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 110 b3 | FunctionEn1.ubBatShared | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 110 b4 | FunctionEn1.ubChgLastEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 110 b5-6 | FunctionEn1.CTSampleRatio | enum | — | — | yes | high | HMI 0-2; Modbus 0-2 (0) |
| HR 110 b7 | FunctionEn1 bit 7 (unnamed in the Modbus PDF) | bool | — | — | yes | high | Modbus 0-1 (1) |
| HR 110 b10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | bool | — | — | no | low (user override) | Modbus 0-1 (0) |
| HR 110 b12-13 | FunctionEn1.PVCTSampleRatio | enum | — | — | no | n/a (unused) | Modbus 0-3; PDF 0-1 (0) |
| HR 110 b14 | FunctionEn1 bit 14 (unnamed in the Modbus PDF) | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 110 b15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 120 b0 | stSysEnable.HalfHourACChrStartEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 120 b1-3 | stSysEnable.ACChargeType | enum | — | — | yes | very high | HMI 0-5; Modbus 0-7; Monitor Center 0-5; EG4 Connect 0-5 (0) |
| HR 120 b4-5 | stSysEnable.DischgCtrlType | enum | — | — | yes | very high | HMI 0-1; Modbus 0-3; Monitor Center 0-1 (1) |
| HR 120 b6 | stSysEnable.OnGridEODType | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 120 b7 | stSysEnable.GenChargeType | enum | — | — | yes | very high | HMI 0-1; Modbus 0-1; Monitor Center 0-1; EG4 Connect 0-1 (1) |

<!-- End of the generated part. -->

### HR 21 — FuncEn (function-enable bitfield)

> Firmware: `ceaa-07xx`.

**Served from:** the low half of the u32 at `0x2000c86f` (settings `+0x13`), unmodified. The high half is
[HR 110](#hr-110--functionen1-bitfield).

| bit | shown as |
|---|---|
| 9 | `Normal/Standby:` Settings › Common p1/2 row 1: 0 → `Standby`, 1 → `Normal` |
| 12 | `ISO Enable:` checkbox, Settings › Common p1/2 last row |
| 15 | `Export to Grid:` checkbox, Settings › Application p3/4 (Hybrid Setting) |
| 0-8, 10, 11, 13, 14 | nothing: no Settings item reads them |

#### Writes and side-effects

- **Persisted** to config flash and pushed to the DSP in the config snapshot over the internal DSP link
  ([`docs/08`](../../../08-arm-dsp-config-protocol.md)). Only the live bits (1, 4, 6, 9-13, 15) reach it
  ([bit by bit](#which-bits-the-12000xp-uses-prompted-by-the-18kpv)).
- **Bit 9:** Standby set over Modbus or on the panel **doesn't survive a reboot**. The boot sanitiser `sub_08013808` forces 0 → 1,
  so a value read after a cold boot always has `0x200` set. The getter itself adds nothing
  ([docs/31 Q8](../../../31-factory-quirks.md)).
- **Bits 10 and 11:** the boot sanitiser clears both if both are set. They are pushed to the DSP, but the windows they enable
  (HR 74-89) aren't served on this image.
- **Bit 15:** the regional-defaults routine `sub_08012f06` clears it on grid-default selector 1 or 5. The Modbus write is still accepted on
  selector 1 (emulated). Normal export also needs HR 110 bit 10, which selector 1 refuses, but with AC couple on this bit acts alone
  ([details](#is-hybrid-mode-dead-12000xp-and-6000xp)).
- **Defaults:** `sub_0801319a` sets bits 0, 7, 8 and 9, so HR 21 = `0x0381` (897, also the boot read).

#### Why these ratings

| field | basis |
|---|---|
| bits 0, 2, 3, 5, 7, 8, 14 | **n/a (unused):** no ARM reader extracts them, the settings sync never touches them, and no byte of DSP config blocks 0-11 moves. No HMI field reads them; the Modbus PDF names them. [Rule](../provenance.md#never-used-fields-owner-decision-2026-12), [evidence](#which-bits-the-12000xp-uses-prompted-by-the-18kpv) |
| bits 1, 4, 6, 10, 11, 13 | **low:** Modbus PDF only (p.14-15). They have a consumer, which shows that a bit is live, not what it means |
| bit 9 | **very high** (name, values, default): HMI, rendered both ways + 12000XP manual p.53 (Fig 14.17, `Normal` is the default), p.66 + Modbus PDF p.14 |
| bit 12 | **very high** (name, values, default): HMI, rendered both ways + 12000XP manual p.53 (Fig 14.17, PV insulation detection, `Disable` is the default) + Modbus PDF p.15 |
| bit 15 | **low by user override: never publish** ([overrides](../provenance.md#user-overrides)). **Evidence alone: very high.** **Name very high:** HMI, render-traced on the served word + Lux SNA-US 12K manual p.33 (Application (3), export-to-grid enable) + Modbus PDF p.15. **Values high:** rendered checked/unchecked = 1/0 + the Lux manual's enable item, which gives no default; Modbus PDF 0/1. The 12000XP manual is silent (its Application tab predates the 4th page; searched: export, feed-in, zero, Hybrid) |

The defaults of the bits without a screen field are **medium** (firmware only).

### HR 110 — FunctionEn1 (bitfield)

- **Served from:** the upper half of the 32-bit config word `0x2000c86f` (`0x2000c85c+0x13`), raw. The lower half is HR 21 FuncEn.

| bit | shown as | rendered |
|---|---|---|
| 0 | `PV Grid Off:` checkbox, Settings › Application p1/4 row 4 | both ways |
| 3 | `Battery Shared:` checkbox, Application p4/4 row 3 | both ways |
| 5-6 | `CT Sample Ratio:` Application p3/4 (Hybrid Setting) row 5, only while `Grid CT Connection` (HR 226 b2) is checked | 0 `1000:1`, 1 `3000:1`, 2 `2000:1`, 3 `-` (no option) |
| 7 | `Buzzer Enable:` checkbox, Common p2/2 row 2 | both ways |
| 10 | `Hybrid Mode:` checkbox, Application p3/4 (Hybrid Setting) row 1 | both ways |
| 14 | `Green Function Enable:` checkbox, Common p1/2 | both ways |
| 15 | `Battery ECO Enable:` checkbox, Common p1/2 | both ways |
| 1, 2, 4, 12-13 | not on any 12000XP screen | — |

#### Writes and side-effects (HR 110)

- **Persisted** to config flash and **pushed to the DSP** in the config snapshot over the internal DSP link
  ([`docs/08`](../../../08-arm-dsp-config-protocol.md)). The CT ratios affect how metering currents are scaled.
- **HR 112 changes bit 3:** writing SetSystemType 1 or 3 sets it, writing 0 clears it ([parallel](parallel.md)).
- **A region/grid-code default routine** (`sub_08012f06`) sets or clears bit 0.
- **Normal export needs Hybrid Mode:** `sub_08018d44` tests the word against mask `0x04008000`, i.e. HR 21 bit 15 (`Export to Grid`) **and**
  bit 10 both set, plus HR 103 ≠ 0, before it serves export power (static read, behaviour not driven). HR 21 bit 15 also has a
  use without bit 10, in AC coupling: see [Is Hybrid Mode dead?](#is-hybrid-mode-dead-12000xp-and-6000xp).
- **Defaults:** bit 0 is set at cold boot (`PV Grid Off` checked on the factory screen); that is the image's default, not a commissioned
  unit's. The defaults of bits 3, 7 and 14 are the 12000XP manual's, and the CT ratio's is the Lux SNA-US 12K manual's.

#### Why these ratings (HR 110)

| field | basis |
|---|---|
| bit 0 | **very high:** HMI `PV Grid Off` + 12000XP manual p.54 (Fig 14.19), p.67 (§16.2), Disable/Enable + Modbus PDF p.20 |
| bit 3 | **very high:** HMI `Battery Shared` + 12000XP manual p.55 (Fig 14.21; also p.40, p.67), default Disabled + Modbus PDF p.20 |
| bits 5-6 | **high:** HMI `CT Sample Ratio:`, all codes rendered + Lux SNA-US 12K manual p.33, Application (3): CT ratio 1000:1 (default), 2000:1 or 3000:1. The Modbus PDF's 0/1 agrees but omits 2, so no boost. The 12000XP manual is silent (searched: CT ratio, CT sample, 3000) |
| bit 7 | **high:** HMI + 12000XP manual p.53 (Fig 14.18), alarm incl. key beeps, default Enable (also p.37 first power-up, p.66). The Modbus PDF is silent on the bit |
| bit 10 | **low by user override: never publish** ([overrides](../provenance.md#user-overrides)). **Evidence alone: medium:** HMI only. The 12000XP manual names "hybrid mode" only in the status table (p.76), not as a setting, and the Modbus PDF is silent |
| bit 14 | **high:** HMI + 12000XP manual p.53 (Fig 14.17), EPS idle power saving, default Disable. The Modbus PDF is silent on the bit |
| bit 15 | **high:** HMI + 12000XP manual p.53 (Fig 14.17) and p.66: bypass once On-Grid EOD is reached with AC charge off. The Modbus PDF is silent on the bit |
| bits 1, 2, 4, 12-13 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): stored only: they aren't sent to the DSP and no App code reads them ([docs/76](../../../76-raising-confidence.md)) |

### HR 120 — stSysEnable (bitfield)

Served from u16 `0x2000c88f` raw (settings `+0x33`). Boot value `0x0090`: ACChargeType 0, DischgCtrlType 1, GenChargeType 1.

| bits | shown as | values |
|---|---|---|
| 0 | nothing | would gate the half-hour table ([HR 126-131](ac-charge.md)); **dormant in ceaa-07xx** (docs/31 Q5) |
| 1-3 | `AC Chg Based On:` Settings › Charge p2/4 | 0 `Disable`, 1 `According to time`, 2 `According to Bat Volt`, 3 `According to Bat SOC`, 4 `Battery Volt and Time`, 5 `Battery SOC  and Time` |
| 4-5 | `Discharge Control:` Settings › DisCharge p1/3 | 0 `Use Vol`, 1 `Use SOC` |
| 6 | nothing | Modbus PDF: 0 by voltage, 1 by SOC |
| 7 | `Generator Charge Type:` Settings › Charge p3/4 | 0 `Use Vol`, 1 `Use SOC` |
| 8-15 | nothing | not defined in the Modbus PDF; the boot sanitiser clears bit 9 (low) |

**Which rows the HMI shows depends on these bits:**

- **ACChargeType** (Charge p2): 0 none; 1 P1-P3 time windows; 2 voltage start/end; 3 SOC start/end; 4 time windows + voltage
  start/end; 5 time windows + SOC start/end.
- **DischgCtrlType** (DisCharge p1): Battery Warning, Cut-off, **On Grid EOD** and Recovery switch between `…Volt` and `…SOC`.
  So the On Grid EOD row follows bits 4-5, not bit 6.
- **GenChargeType** (Charge p3): the `Gen Charge Start/End Bat` rows switch between `Volt` and `SOC`.

#### Writes and side-effects (HR 120)

- **Persisted** to config flash and pushed to the DSP in the config snapshot over the internal DSP link
  ([`docs/08`](../../../08-arm-dsp-config-protocol.md)). Bit 0 is masked out of the push; bit 6 is in it.
- **The boot sanitiser rewrites invalid values:** ACChargeType 6 and 7 become 1; DischgCtrlType 2 and 3 become 0 or 1,
  depending on the battery type (`0x2000c867` bits 8-9).

#### Why these ratings (HR 120)

| field | basis |
|---|---|
| bit 0 | **n/a (unused)** ([rule](../provenance.md#never-used-fields-owner-decision-2026-12)): no ARM reader extracts it, it is masked out of the DSP push, and [flipping it moves no byte of DSP blocks 0-11](#bit-0-is-never-used-on-the-12000xp). No HMI field; the 12000XP manual doesn't mention it |
| bits 1-3 | **very high** (values 0-3): HMI `AC Chg Based On`, each value rendered, + 12000XP manual p.55 (Charge tab p2/3; per-mode sub-options p.56-57) + Modbus PDF. **Values 4, 5 high:** HMI + 12000XP manual; the Modbus PDF stops at 3 |
| bits 4-5 | **very high** (values 0, 1): HMI `Discharge Control` + 12000XP manual p.58, p.70 + Modbus PDF. **Default 1 high:** cold boot, and `Use SOC` is underlined on p.58. **Value 2 low:** Modbus PDF only. The HMI and the manual list two options and the boot sanitiser rewrites it |
| bit 6 | **low:** Modbus PDF only. No HMI field and no ARM reader, but it reaches the DSP in the config push (it moves block 0 `0x19`), so it isn't unused. The manual ties the on-grid EOD to the Discharge Control mode |
| bit 7 | **very high:** HMI `Generator Charge Type`, both values rendered, + 12000XP manual p.57, p.69 + Modbus PDF |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 21 b0 | FuncEn.EPSEn | bool | — | — | yes | very high | Modbus 0-1 (1) |
| HR 21 b1 | FuncEn.OVFLoadDerateEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 21 b2 | FuncEn.DRMSEn | bool | — | — | no | medium | Modbus 0-1 (1) |
| HR 21 b3 | FuncEn.LVRTEn | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 21 b4 | FuncEn.AntiIslandEn | bool | — | — | no | medium | Modbus 0-1 (1) |
| HR 21 b5 | FuncEn.NeutralDetectEn | bool | — | — | no | high | Modbus 0-1; EG4 Connect 0-1 (0) |
| HR 21 b6 | FuncEn.GridOnPowerSSEn | bool | — | — | no | high | Modbus 0-1 (1) |
| HR 21 b7 | FuncEn.ACChargeEn | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 21 b8 | FuncEn.SWSeamlesslyEn | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 21 b9 | FuncEn.SetToStandby | enum | — | — | yes | very high | Modbus 0-1 (1) |
| HR 21 b10 | FuncEn.ForcedDischgEn | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 21 b11 | FuncEn.ForcedChgEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 21 b12 | FuncEn.ISOEn | bool | — | — | no | medium | Modbus 0-1 (1) |
| HR 21 b13 | FuncEn.GFCIEn | bool | — | — | no | medium | Modbus 0-1 (1) |
| HR 21 b14 | FuncEn.DCIEn | bool | — | — | no | medium | Modbus 0-1 (1) |
| HR 21 b15 | FuncEn.FeedInGridEn | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 110 b0 | FunctionEn1.ubPVGridOffEn | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 110 b1 | FunctionEn1.ubFastZeroExport | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 110 b2 | FunctionEn1.ubMicroGridEn | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 110 b3 | FunctionEn1.ubBatShared | bool | — | — | yes | very high | Modbus 0-1 (1) |
| HR 110 b4 | FunctionEn1.ubChgLastEn | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 110 b5-6 | FunctionEn1.CTSampleRatio | enum | — | — | yes | very high | LCD 0-2; Modbus 0-2; Monitor Center 0-2; EG4 Connect 0-2 (0) |
| HR 110 b7 | GeneratorTestRun | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 110 b10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | bool | — | — | no | low | Modbus 0-1 (1) |
| HR 110 b12-13 | CTSampleRatio_high | enum | — | — | yes | high | Modbus 0-3 (0) |
| HR 110 b14 | OffGridMode | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 110 b15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 120 b0 | stSysEnable.HalfHourACChrStartEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 120 b1-3 | ACChargeWaitForStart | enum | — | — | yes | high | LCD 0-1; Modbus 0-7; EG4 Connect 0-2 (0) |
| HR 120 b4-5 | stSysEnable.DischgCtrlType | enum | — | — | no | low | Modbus 0-3 (0) |
| HR 120 b6 | stSysEnable.OnGridEODType | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 120 b7 | stSysEnable.GenChargeType | enum | — | — | no | low | Modbus 0-1; EG4 Connect 0-1 (0) |

<!-- End of the generated part. -->

### HR 21 — FuncEn (function-enable bitfield)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 21 22` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

HR 21 is the u16 at `0x200088fc` (cold boot `0x0200`: only bit 9 set). Writes accept any word. No VP carries the whole word, but
the settings filler `sub_08035600` copies single bits into LCD variables. Each bit was flipped and every VP diffed:

| bit | VP | LCD |
|---|---|---|
| 0 EPSEn | `5110` bit 0; `5111` | Advanced (p19) `Offgrid output` checkbox; home page (p8) UPS icon: 0 → grey (icon 101), 1 → green (icon 100) |
| 7 ACChargeEn | `511D` | Charge (p21, p29) `AC charge` checkbox |
| 8 SWSeamlesslyEn | `5110` bit 6 | Advanced (p19) `Seamless switch` checkbox |
| 9 SetToStandby | `5116`, inverted (bit 0 → 1) | Basic (p20, p28, p31) `Standby:` checkbox |
| 10 ForcedDischgEn | `5134` | Discharge (p22, p30) `Forced discharge` checkbox |
| 11 ForcedChgEn | `5125` | Charge (p26, p33) `Charge first(PV)` checkbox |
| 15 FeedInGridEn | `510D` bit 0 | Advanced, export section (p56-p61) `Export to Grid` checkbox |

- **Bits 1-6 and 12-14 reach no VP.** They're stored, but no LCD field shows them.
- **VP `5110` is a packed checkbox word:** its other bits come from other registers, e.g. `CT direction reversed` and `Charge last`
  on p19.
- **Bit 11** matches the HR 76-89 windows, which the LCD also labels "Charge first"
  ([`schedules`](schedules.md#18kpv)).

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| bit 0 | **very high:** LCD + 18kPV manual p.50 text and Advanced figure `Off-grid output` + Modbus PDF "off-grid mode enabled" |
| bit 7 | **very high:** LCD + 18kPV manual p.47 text and Charge figure `AC Charge` + Modbus PDF |
| bit 8 | **very high:** LCD + 18kPV manual p.50 text and Advanced figure + Modbus PDF |
| bit 9 | **very high:** LCD, ticked when the bit is 0 + 18kPV manual p.47 text and Basic figure `Standby` + Modbus PDF |
| bit 10 | **very high:** LCD + 18kPV manual p.48 text and Discharge figure + Modbus PDF |
| bit 11 | **high:** LCD + 18kPV manual p.48 text and Charge figure `Charge first (PV)`. The Modbus PDF's "force charge" wording doesn't clearly mean PV-first charging, so it adds nothing |
| bit 15 | **very high:** LCD + 18kPV manual p.51 text and Advanced figure + Modbus PDF `FeedInGridEn` |
| bit 6 | **high:** 18kPV manual v2.4.2 *Installer Settings*, `Grid Soft Start` + the DSP was run: the power ramp of HR 63 works only while it is set ([docs/70](../../../70-18kpv-settings-traced.md)) |
| bits 1, 5 | **high:** firmware run + 18kPV manual v2.4.2 *Installer Settings*, `OVF Load Derate Enable` (bit 1) and `Neutral Detect` (bit 5); EG4 Connect has bit 5 too ([docs/76](../../../76-raising-confidence.md)) |
| bits 2-4, 12-14 | **medium:** Modbus PDF + firmware trace, run except for bit 4. No LCD field; the 18kPV manual is silent ([docs/76](../../../76-raising-confidence.md)) |

### HR 110 — FunctionEn1 (bitfield)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 110 111 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

HR 110 is the u16 at `0x2000899e` (factory default `0x0400`). Writes accept any word. Each bit was flipped and every VP diffed:

| bit | VP (hop 2) | LCD (hop 3) |
|---|---|---|
| 0 | `5110` bit 1 | Basic (p19) `No Battery` checkbox |
| 1 | `510D` bit 2 | export page (p56-p61) `Zero Export` checkbox |
| 2 | `5110` bit 2 | Basic (p19) `Micro-grid` checkbox |
| 3 | `5110` bit 11 | parallel page (p56) `Share battery` checkbox |
| 4 | `5110` bit 5 | Basic (p19) `Charge last` checkbox |
| 5-6 | `5107` (value 0-2) | Basic (p19, p46, p54) `CT ratio` drop-down: 0 `1/1000`, 1 `1/3000`, 2 `1:2000` |

Bits 7-15 reach no VP. That includes the Modbus PDF's PV CT ratio at bits 12-13; the 18kPV manual has no PV CT setting either.

#### Why these ratings (18kPV, HR 110)

| field | basis |
|---|---|
| bit 0 | **very high:** LCD `No Battery` + 18kPV manual p.50 (Advanced Settings) + Modbus PDF `ubPVGridOffEn` |
| bit 1 | **very high:** LCD `Zero Export` + 18kPV manual p.51, p.62 (with `Export to Grid`) + Modbus PDF `ubFastZeroExport` |
| bit 2 | **very high:** LCD `Micro-grid` + 18kPV manual p.50 + Modbus PDF |
| bit 3 | **very high:** LCD `Share battery` + 18kPV manual p.51, p.31 (parallel set-up step 7) + Modbus PDF `ubBatShared` |
| bit 4 | **very high:** LCD `Charge last` + 18kPV manual p.50 + Modbus PDF |
| bits 5-6 | **very high:** LCD `CT ratio`, three values + 18kPV manual p.26 (CT Clamp Ratio: 1000:1, 2000:1 and 3000:1, with 3000:1 supplied; the p.50 figure shows the drop-down) + Modbus PDF 0/1. **Value 2 high:** the Modbus PDF omits it |
| bit 14 | **high:** EG4 Connect (18KPV) has "Off-Grid Mode" here. Also firmware trace: DSP 0x12-0x25 treats the unit as one without a grid while it is set, and App 0x26 and later does so in the windows of HR 269-274. That is only for joining the grid: on DSP 0x1C a connected unit stayed connected, and with a good grid it still left battery off-grid ([docs/80](../../../80-simulating-a-grid-outage.md)). No LCD field |
| bits 7, 10, 15 | **low:** traced, but no document names them and no LCD field shows them ([docs/76](../../../76-raising-confidence.md)) |
| bits 12-13 | **high:** the LCD's CT ratio (page 19) is one number made of these and bits 5-6, run on App `0x2A` + 18kPV manual ([docs/76](../../../76-raising-confidence.md)) |

### HR 120 — stSysEnable (bitfield)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 120 121 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** one byte at `0x20008a48` (default 0).
- **Writes** accept any word but keep only the low byte: 256 stores 0.
- **Shown as:** only bit 1 reaches the LCD, as `510E` bit 1: the AC-charge page's (p21) `According to SOC/Volt` checkbox. Bits
  0 and 2-7 reach no VP (each bit seeded and the settings filler re-run).
- **LCD writes:** ticking the box stores ACChargeType = 1 and clearing it stores 0. Either way bits 2-3 are cleared.

**What ACChargeType does on the 18kPV** ([trace](#ac-charge-evaluator-on-the-18kpv)):

| `Operating Mode` (HR 179 b9) | ACChargeType = 1 | any other value | stops at |
|---|---|---|---|
| 0, SOC | starts below HR 160 `ACChgStartSOC` | starts below HR 67 `ACChgSOCLimit` | HR 67 |
| 1, voltage | starts at HR 158 `ACChgStartVolt` | starts at HR 159 `ACChgEndVolt` − 2.0 V | HR 159 |

So 1 means "start AC charging from the SOC/voltage start threshold", and 0 charges whenever the battery is below the stop
limit. Values 2-7 can only arrive over Modbus.

**The time windows (HR 68-73) don't count with value 1:** the battery then charges at any hour. With any other value it charges only
inside a window. From App 0x20, **2** means both: inside a window, and from the start threshold. Proof: the AC-charge task run at hours
inside and outside a window with each value, on App `0x1B` (`0800fe50`) and `0x2A` (`0805f30c`, `tools/regs18k2a.py types`). The versions between were only read:
`0x1E` and `0x1F` test for 1 alone, and `0x21`, `0x25` and `0x27` for 1 or 2.

**Bits 4-5 aren't the LCD's `Operating Mode: Use SOC % / Use Bat V` selector** (18kPV manual p.47, p.48), though the name sounds
like it. The selectors are HR 179 bits: b9 on the charge page (VP `510E` bit 0) and b10 on the discharge page (VP `510F`
bit 0) ([trace](function-switches-2.md#18kpv)). Seeding HR 120 moves neither.

#### Why these ratings (18kPV, HR 120)

| field | basis |
|---|---|
| bits 1-3 | **high** (values 0, 1): LCD checkbox + 18kPV manual p.47 figure (Charge page), the same checkbox next to `AC charge`, with no text for it. The firmware uses value 1 the way the label says. The Modbus PDF's 1 = by time doesn't apply on this image ([scale](../provenance.md#confidence-scale)). The Monitor Center chapter (p.56) offers "AC Charge Based On (SOC/Volt/Time)", but that is the web portal, not this register. **Values 2-7 low:** not offered on the LCD, act as 0. From App 0x20 value 2 works, as EG4 Connect lists it for the 18kPV |
| bits 0, 4-5, 6 | **low:** stored, but on no LCD field. The 18kPV manual has nothing on on-grid EOD type or half-hour AC charge |
| bit 7 | **low:** stored, but nothing acts on it ([trace](#generator-charge-type-on-the-18kpv)). It can't be raised as a generator charge type, because the 18kPV makes that choice with HR 179 bit 9. n/a (unused) isn't claimed: the byte is copied for settings sync, and the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12) counts copies as readers |

<a id="generator-charge-type-on-the-18kpv"></a>

#### Generator charge type on the 18kPV: HR 179 bit 9, not HR 120 bit 7

The start/stop evaluator `sub_080130dc` picks SOC or voltage from **HR 179 bit 9** (`0x200089b7` bit 1, the AC-charge page's
`Operating Mode`), so one selector covers both grid and generator charging. Emulated with HR 194-197 = 50.0 V, 56.0 V, 30 %, 80 %;
flipping HR 120 bit 7 changed none of the eight results:

| state | battery | HR 179 b9 = 0 (SOC) | HR 179 b9 = 1 (voltage) |
|---|---|---|---|
| generator running | 85 %, 52.0 V | stops | keeps running |
| generator running | 50 %, 57.0 V | keeps running | stops |
| generator idle | 20 %, 53.0 V | starts | stays off |
| generator idle | 50 %, 49.0 V | stays off | starts |

- **Every access to the byte `0x20008a48`** (literal-pool scan of the whole image): `sub_0800fe50` and the LCD filler take bits 1-3
  only; the sanitizer (`0x08018798`) and the LCD apply (`0x0803851e`) keep bit 7 unchanged; the Modbus serializer and writer.
- **The remaining accesses are a settings sync.** `0x08026d46` compares the byte with a shadow copy (`0x200093d5`) and on a change
  queues it as a parameter record (`0x2000962c`), and `sub_08026e44` stores the same record when one is received. It looks like
  the link between paralleled units (inferred). Nothing else reads the shadow.
- **DSP config:** no byte of blocks 0-7 moves with bit 7 (`tools/dsppush18k.py 120=0,0x80`). The queued record does pass through
  the DSP, which hands it on (`FUN_00093b29`).

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 21 b0 | FuncEn.EPSEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (1) |
| HR 21 b1 | FuncEn.OVFLoadDerateEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 21 b2 | FuncEn.DRMSEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 21 b3 | FuncEn.LVRTEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 21 b4 | FuncEn.AntiIslandEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 21 b5 | FuncEn.NeutralDetectEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 21 b6 | FuncEn.GridOnPowerSSEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 21 b7 | FuncEn.ACChargeEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (1) |
| HR 21 b8 | FuncEn.SWSeamlesslyEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (1) |
| HR 21 b9 | FuncEn.SetToStandby | enum | — | — | no | high | Modbus 0-1 (1) |
| HR 21 b10 | FuncEn.ForcedDischgEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 21 b11 | FuncEn.ForcedChgEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 21 b12 | FuncEn.ISOEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 21 b13 | FuncEn.GFCIEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 21 b14 | FuncEn.DCIEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 21 b15 | FuncEn.FeedInGridEn | bool | — | — | no | low (user override) | Modbus 0-1 (0) |
| HR 110 b0 | FunctionEn1.ubPVGridOffEn | bool | — | — | no | high | Modbus 0-1 (1) |
| HR 110 b1 | FunctionEn1.ubFastZeroExport | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 110 b2 | FunctionEn1.ubMicroGridEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 110 b3 | FunctionEn1.ubBatShared | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 110 b4 | FunctionEn1.ubChgLastEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 110 b5-6 | FunctionEn1.CTSampleRatio | enum | — | — | no | high (user override) | LCD 0-2; Modbus 0-2 (0) |
| HR 110 b7 | FunctionEn1 bit 7 (unnamed in the Modbus PDF) | bool | — | — | yes | high | Modbus 0-1 (1) |
| HR 110 b10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | bool | — | — | no | low (user override) | Modbus 0-1 (0) |
| HR 110 b12-13 | FunctionEn1.PVCTSampleRatio | enum | — | — | no | n/a (unused) | Modbus 0-3 (0) |
| HR 110 b14 | FunctionEn1 bit 14 (unnamed in the Modbus PDF) | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 110 b15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 120 b0 | stSysEnable.HalfHourACChrStartEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 120 b1-3 | stSysEnable.ACChargeType | enum | — | — | yes | very high | LCD 0-5; Modbus 0-7; EG4 Connect 0-5 (0) |
| HR 120 b4-5 | stSysEnable.DischgCtrlType | enum | — | — | yes | very high | LCD 0-1; Modbus 0-3 (1) |
| HR 120 b6 | stSysEnable.OnGridEODType | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 120 b7 | stSysEnable.GenChargeType | enum | — | — | yes | very high | Modbus 0-1; EG4 Connect 0-1 (1) |

<!-- End of the generated part. -->

### HR 21 — FuncEn (function-enable bitfield)

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

**Served from:** the low half of the u32 at `0x200063bf`. The boot default is `897` (`0x0381`: bits 0, 7, 8 and 9 set).

| bit | 6000XP manual |
|---|---|
| 7 | p.44 setting 14 `AC Charge Setting` (enable AC charging first). The LCD neither reads nor edits this bit, so that setting edits some other field |
| 9 | v1.6.3 p.27 `Normal / Standby`, a web setting (Installer Settings › Common, also v1.1.7-v1.6.0; dropped from v1.7.x). Normal runs the inverter, Standby halts all power input and output |
| 12 | p.48 setting 27 `PV Isolation Protection`, enable/disable, default disable |
| others | silent |

- **Shown as:** no bit is traced to the emulated segment LCD (`tools/seg6k.py`).
- **Writes** (`tools/write6k.py`): every bit can be set and cleared, except **bit 10**: a write that sets it reads back with it
  clear.
- **Bits read by the firmware:** 1, 4, 5, 6, 9-12 and 15. Unlike on the 12000XP, bit 5 is live (`sub_0802725c` packs it into a peer
  frame), and bit 13 isn't pushed.

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| bits 0, 2, 3, 7, 8, 13, 14 | **n/a (unused):** no ARM reader extracts them, the LCD neither reads nor edits them, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control). [Rule and method](../provenance.md#never-used-fields-owner-decision-2026-12). The Modbus PDF names them; for bit 7 so do the 6000XP manual p.44 and the Monitor Center Overview p.23, p.33 (`AC Charge Enable`) |
| bits 1, 4, 5, 6, 10, 11, 15 | **low:** Modbus PDF only; the 6000XP manual is silent |
| bit 9 | **high:** 6000XP manual v1.6.3 p.27 `Normal / Standby`, a Monitor Center chapter. It gives no values, so 0 Standby / 1 Normal rests on the Modbus PDF. The default has the bit set = Normal |
| bit 12 | **high:** 6000XP manual p.48 (setting 27) + Monitor Center (6000XP manual v1.6.3 p.27, web setting `ISO Enable`) |

**Bit 12's default is disable.** The [factory restore](../provenance.md#6000xp-factory-restore-defaults) `All to Default` writes
HR 21 = `0x0381` whole, bit 12 clear, on every grid-type selector. That agrees with the 6000XP manual v1.7.3 p.48, and with
v1.3 on. Manual v1.1.7 p.52 printed the default as enable, and so does the Lux SNA-US 6000 manual p.35 (setting 27); the EG4
manual wins.

### HR 110 — FunctionEn1 (bitfield)

#### Where each register lives (6000XP)

**Served from:** the high half of u32 `0x200063bf`, all bits. Code default `129` (`0x0081`): bits 0 and 7 set.

| bit | 6000XP manual v1.7.3 | LCD trace |
|---|---|---|
| 0 | p.45 setting 19 `PV Off-Grid` enable/disable, default disable | — |
| 3 | p.46 setting 21 `Battery Share`, default disable; p.27 commissioning | — |
| 5-6 | — | setting 23 `CT SET`, third view: `CT r` with `11000` / `13000` / `12000` for 0 / 1 / 2 (seeded byte `0x200063c1` bits 5-6) |
| 7 | p.41 setting 5 `Buzzer Enable`, default enable | home screen: icon 26.08 on while the bit is set, off while clear (byte `0x200063c1` bit 7, code `0x0800f95e`). Settings menu: setting 05's views draw the same icon, flashing while selected (`0x0800f926`, screen modes 0x32/0x33), and no other setting does |
| 14 | p.45 setting 20 `Power Save Function`: Green Function, default disabled | — |
| 15 | p.45 setting 20 `Power Save Function`: ECO Mode, default disabled | — |

The manual is silent on the other bits. Apart from bits 5-6, they light nothing on the home screen (`tools/seg6k.py icons`), and the views of settings 05, 19, 20
and 21 show no change when their bits are flipped.

#### Writes and side-effects (6000XP)

From `tools/write6k.py`:

- **Single bits** can each be set and cleared, including the unused ones.
- **Bits 5-6** accept 0-2; 3 is refused.
- **Bits 12-13** accept 0-3 with the rest of the word at its boot value.
- **Factory restore:** `All to Default` writes HR 110 = `0x0081` whole on every grid-type selector
  ([trace](../provenance.md#6000xp-factory-restore-defaults)).

#### Why these ratings (6000XP, HR 110)

| field | basis |
|---|---|
| bit 0 | **high:** 6000XP manual p.45 setting 19 + manual v1.6.3 p.28 web setting `PV Grid Off` (a Monitor Center chapter), described as battery-less off-grid. LCD untraced. **Default enable:** the factory restore sets the bit, which agrees with the Lux SNA-US 6000 manual p.32 setting 19 and EG4 v1.1.7 p.49, so Lux wins over v1.7.3 p.45's disable (v1.3 changed it; see [Q32](../../../31-factory-quirks.md)) |
| bit 3 | **high:** 6000XP manual p.46 setting 21 + manual v1.6.3 p.28 web setting `Battery Shared` (a Monitor Center chapter). LCD untraced |
| bits 5-6 | **high by user override** ([overrides](../provenance.md#user-overrides)). **Evidence alone: medium:** LCD setting 23 `CT SET`, all three values rendered + Modbus PDF for 0 and 1. The EG4 and Lux manuals are silent on a ratio. Pushed to the DSP in block 0 `0x1a`. Was low, as the LCD view had been missed |
| bit 7 | **high:** LCD trace + 6000XP manual p.41 setting 5 |
| bit 10 | **low by user override: never publish** ([overrides](../provenance.md#user-overrides)). **Evidence alone: low:** the Modbus PDF doesn't name it and the 6000XP manual is silent. It isn't only stored: the ARM and DSP read it, but it is [locked out on selector 1](#is-hybrid-mode-dead-12000xp-and-6000xp) |
| bit 14 | **high:** 6000XP manual p.45 setting 20 + manual v1.6.3 p.27 web setting `Green Function Enable` (a Monitor Center chapter). LCD untraced |
| bit 15 | **high:** 6000XP manual p.45 setting 20 + manual v1.6.3 p.27 web setting `Battery ECO Enable` (a Monitor Center chapter). LCD untraced |
| bits 1, 2, 4, 12-13 | **n/a (unused):** the word `0x200063bf` is read only for HR 110 bits 0, 3, 5-7, 10, 14 and 15. The LCD neither reads nor edits these, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control). [Rule and method](../provenance.md#never-used-fields-owner-decision-2026-12) |

### HR 120 — stSysEnable (bitfield)

#### Where each register lives (6000XP, HR 120)

Served from u16 `0x200063df` raw. Code default 144 (`0x90`): ACChargeType 0, DischgCtrlType 1, GenChargeType 1.

| bits | shown as (LCD trace, `tools/seg6k.py`) | 6000XP manual | writes accept |
|---|---|---|---|
| 0 | nothing | silent | 0-1 |
| 1-3 | setting 14 `AcCh`: 0 `dIS`, 1 `TIME`, 2 `VOL`, 3 `SOC`, 4 `VOL-TIME` (`U-T`), 5 `SOC-TIME` (`S-T`); 6 and 7 show `TIME` | p.44 setting 14: AC charge by voltage, SOC or start/end times; code values not given | 0-7 |
| 4-5 | setting 10 `TEOd`: bit 4 clear shows `VOL`, set shows `SOC`; bit 5 changes nothing | p.42 setting 10 `TEOd` discharge control by voltage or SOC | 0-3 |
| 6 | nothing | silent | 0-1 |
| 7 | setting 25 `GENC`: clear shows `VOL`, set shows `SOC` | p.47 setting 25 generator charge control `VOL` or `SOC`, default VOL ([the emulated default differs](#conflicts-hr-120)) | 0-1 |

Writes were tried with the rest of the word at its boot value (`tools/write6k.py`).

#### Why these ratings (6000XP, HR 120)

| field | basis |
|---|---|
| bits 1-3 | **very high:** LCD trace + 6000XP manual p.44 + Modbus PDF for 0-3 |
| bits 4-5 | **very high:** LCD trace + 6000XP manual p.42 + Modbus PDF |
| bit 7 | **very high:** LCD trace + 6000XP manual p.47 + Modbus PDF |
| bit 0 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): the packer `0x0801e80a` masks it out, and the half-hour marks work without it ([docs/76](../../../76-raising-confidence.md)) |
| bit 6 | **low:** Modbus PDF only |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 21 b0 | FuncEn.EPSEn | bool | — | — | no | high | Modbus 0-1 (1) |
| HR 21 b1 | FuncEn.OVFLoadDerateEn | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 21 b2 | FuncEn.DRMSEn | bool | — | — | no | medium | Modbus 0-1 (1) |
| HR 21 b3 | FuncEn.LVRTEn | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 21 b4 | FuncEn.AntiIslandEn | bool | — | — | no | medium | Modbus 0-1 (1) |
| HR 21 b5 | FuncEn.NeutralDetectEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 21 b6 | FuncEn.GridOnPowerSSEn | bool | — | — | no | medium | Modbus 0-1 (1) |
| HR 21 b7 | FuncEn.ACChargeEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 21 b8 | FuncEn.SWSeamlesslyEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 21 b9 | FuncEn.SetToStandby | enum | — | — | no | high | Modbus 0-1 (1) |
| HR 21 b10 | FuncEn.ForcedDischgEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 21 b11 | FuncEn.ForcedChgEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 21 b12 | FuncEn.ISOEn | bool | — | — | no | medium | Modbus 0-1 (1) |
| HR 21 b13 | FuncEn.GFCIEn | bool | — | — | no | medium | Modbus 0-1 (1) |
| HR 21 b14 | FuncEn.DCIEn | bool | — | — | no | medium | Modbus 0-1 (1) |
| HR 21 b15 | FuncEn.FeedInGridEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 110 b0 | FunctionEn1.ubPVGridOffEn | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 110 b1 | FunctionEn1.ubFastZeroExport | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 110 b2 | FunctionEn1.ubMicroGridEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 110 b3 | FunctionEn1.ubBatShared | bool | — | — | no | medium | Modbus 0-1 (1) |
| HR 110 b4 | FunctionEn1.ubChgLastEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 110 b5-6 | FunctionEn1.CTSampleRatio | enum | — | — | no | high | Modbus 0-3; EG4 Connect 0-2 (0) |
| HR 110 b7 | GeneratorTestRun | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 110 b10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | bool | — | — | no | low | Modbus 0-1 (1) |
| HR 110 b12-13 | CTSampleRatio_high | enum | — | — | no | low | Modbus 0-3 (0) |
| HR 110 b14 | OffGridMode | bool | — | — | no | high | Modbus 0-1; EG4 Connect 0-1 (0) |
| HR 110 b15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 120 b0 | stSysEnable.HalfHourACChrStartEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 120 b1-3 | stSysEnable.ACChargeType | enum | — | — | no | high | Modbus 0-7; EG4 Connect 0-2 (0) |
| HR 120 b4-5 | stSysEnable.DischgCtrlType | enum | — | — | no | n/a (unused) | Modbus 0-3 (0) |
| HR 120 b6 | stSysEnable.OnGridEODType | enum | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 120 b7 | stSysEnable.GenChargeType | enum | — | — | no | n/a (unused) | Modbus 0-1 (0) |

<!-- End of the generated part. -->

### HR 21 — FuncEn (function-enable bitfield)

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 21 | `0x2000d580` u16 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 21 bit 0 | **high:** EG4 Connect (XR 60) has "Power Backup" here. Also black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): off-grid running is allowed only while it is set, and bit 8 does nothing without it |
| HR 21 bit 1 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): power falls with frequency only while it is set |
| HR 21 bit 2 | **medium:** Modbus PDF p.14 + run on the ARM: with grid type 2 or 3 the demand response inputs act only while it is set ([docs/76](../../../76-raising-confidence.md)) |
| HR 21 bit 3 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): the DSP enters its ride-through state on a low or high grid voltage only while it is set |
| HR 21 bit 4 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): the DSP adds a disturbance to its frequency only while it is set, and only when the mains period drifts. That is how anti-islanding works |
| HR 21 bit 5 | **high:** EG4 Connect (XR 60) has "Neutral Detection" here. Also black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): the neutral fault can only be raised while it is set. The limit is HR 242 |
| HR 21 bit 6 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): turns the HR 63 power ramp on |
| HR 21 bit 7 | **high:** EG4 Connect (XR 60) has "Enable AC Charge" here. Also black-box on the ARM: inside its time window, the AC charge request (`0x08069714`) is raised only while this bit is set |
| HR 21 bit 8 | **high:** EG4 Connect (XR 60) has "Seamless EPS Switching" here. Also black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): the fast grid-loss check, 40 calls of the sampling routine, runs only while bits 8 and 0 are both set. The transfer itself was not run |
| HR 21 bit 9 | **high:** EG4 Connect (XR 60) has "Standby" here. Also black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): with it clear the DSP keeps its run flag at 0 even when the ARM orders a run, so 0 = standby and 1 = on |
| HR 21 bit 10 | **high:** EG4 Connect (XR 60) has "Enable Forced Discharge" here. Also black-box on the ARM: inside its time window, the forced discharge request (`0x08068c02`) is raised only while this bit is set |
| HR 21 bit 11 | **high:** EG4 Connect (XR 60) has "Enable PV Priority" here. Also black-box on the ARM: inside its time window, the PV first request (`0x08069100`) is raised only while this bit is set |
| HR 21 bit 12 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): with it clear the DSP skips the insulation (ISO) self-test |
| HR 21 bit 13 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): with it clear the DSP drops the GFCI fault |
| HR 21 bit 14 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): the DCI (DC injection) fault is raised only while it is set |
| HR 21 bit 15 | **high:** EG4 Connect (XR 60) has "Grid Sell Back" here. Also black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): clearing it sets the export limit to 0, and the ARM also zeroes HR 103 |

### HR 110 — FunctionEn1 (bitfield)

#### Where each register lives (XR 60, HR 110)

| reg | served from |
|---|---|
| HR 110 | `0x2000d622` u16 |

#### Why these ratings (XR 60, HR 110)

| field | basis |
|---|---|
| HR 110 bit 0 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): with no grid and no battery but good PV, the DSP moves on to its off-grid state only while it is set |
| HR 110 bit 1 | **high:** EG4 Connect (XR 60) has "Fast Zero Export" here. Also black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): sets the export limit to 0. Writing it also clears HR 21 bit 15 and HR 103 |
| HR 110 bit 2 | **high:** EG4 Connect (XR 60) has "Micro-Grid" here. Also black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): widens the grid frequency window to 45.00-65.00 Hz. The manual has a Microgrid Link setting |
| HR 110 bit 3 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): marks the battery as shared in the data exchanged with parallel units. What a second unit does with it was not run |
| HR 110 bit 4 | **high:** EG4 Connect (XR 60) has "Charge Last" here. Also black-box on the ARM and DSP together (`tools/xr60_behave.py peak`): while it is set and nothing on the ARM asks for charging, the DSP gives the battery no charge power, even with surplus being exported |
| HR 110 bits 5-6 | **high:** EG4 Connect (XR 60) has "CT Sample Ratio" here, with 0 = 1/1000, 1 = 1/3000 and 2 = 1/2000. Also black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): picks one of the DSP's CT scale factors, and the manual names a CT ratio setting. Codes 1, 2 and 3 scale as 3 : 2 : 1, which fits the app's list and the manual's 3000:1, 2000:1 and 1000:1, but not the Modbus PDF's. Code 3 scales like 0 and is on no list |
| HR 110 bit 7 | **low:** run: it starts the generator for 20 minutes and clears itself. No document gives the register ([docs/76](../../../76-raising-confidence.md)) |
| HR 110 bit 10 | **low:** the Modbus PDF does not name this bit. Black-box: the DSP does not connect to the grid while it is clear, which fits our name from other models, Hybrid mode |
| HR 110 bits 12-13 | **low:** goes to the DSP with bits 5-6 and extends the same CT scale code (📖). That it is a PV CT ratio is Modbus PDF only |
| HR 110 bit 14 | **high:** EG4 Connect (XR 60) "Off-Grid Mode" + run on the DSP: above the on-grid discharge limit the unit stays off the grid, below it it connects ([docs/76](../../../76-raising-confidence.md)) |
| HR 110 bit 15 | **low:** the Modbus PDF does not name this bit; the name comes from other models and its use is not traced |

### HR 120 — stSysEnable (bitfield)

#### Where each register lives (XR 60, HR 120)

| reg | served from |
|---|---|
| HR 120 | `0x2000d6cc` u8 |

#### Why these ratings (XR 60, HR 120)

| field | basis |
|---|---|
| HR 120 bit 0 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): the readers use bits 1-3 only, and it is in no DSP frame. The half-hour marks (HR 126-131) work without it ([docs/76](../../../76-raising-confidence.md)) |
| HR 120 bits 1-3 | **high:** EG4 Connect (XR 60) has "AC Charge Based On" here. Also black-box: some values of these bits stop the AC-charge time windows from applying |
| HR 120 bits 4-5, HR 120 bit 6, HR 120 bit 7 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): as bit 0. HR 179 bits 9 and 10 make these choices ([docs/76](../../../76-raising-confidence.md)) |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 21 b0 | FuncEn.EPSEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) |
| HR 21 b1 | FuncEn.OVFLoadDerateEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 21 b2 | FuncEn.DRMSEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) |
| HR 21 b3 | FuncEn.LVRTEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 21 b4 | FuncEn.AntiIslandEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) |
| HR 21 b5 | FuncEn.NeutralDetectEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 21 b6 | FuncEn.GridOnPowerSSEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) |
| HR 21 b7 | FuncEn.ACChargeEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 21 b8 | FuncEn.SWSeamlesslyEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 21 b9 | FuncEn.SetToStandby | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) |
| HR 21 b10 | FuncEn.ForcedDischgEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 21 b11 | FuncEn.ForcedChgEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 21 b12 | FuncEn.ISOEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) |
| HR 21 b13 | FuncEn.GFCIEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) |
| HR 21 b14 | FuncEn.DCIEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) |
| HR 21 b15 | FuncEn.FeedInGridEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) |
| HR 110 b0 | FunctionEn1.ubPVGridOffEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 110 b1 | FunctionEn1.ubFastZeroExport | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 110 b2 | FunctionEn1.ubMicroGridEn | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 110 b3 | FunctionEn1.ubBatShared | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 110 b4 | FunctionEn1.ubChgLastEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 110 b5-6 | FunctionEn1.CTSampleRatio | — | — | — | no | n/a (inherited) | Modbus 0-3 (1) |
| HR 110 b7 | FunctionEn1 bit 7 (unnamed in the Modbus PDF) | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 110 b10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) |
| HR 110 b12-13 | FunctionEn1.PVCTSampleRatio | — | — | — | no | n/a (inherited) | Modbus 0-3 (0) |
| HR 110 b14 | FunctionEn1 bit 14 (unnamed in the Modbus PDF) | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 110 b15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 120 b0 | stSysEnable.HalfHourACChrStartEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 120 b1-3 | stSysEnable.ACChargeType | — | — | — | no | n/a (inherited) | Modbus 0-7 (0) |
| HR 120 b4-5 | stSysEnable.DischgCtrlType | — | — | — | no | n/a (inherited) | Modbus 0-3 (0) |
| HR 120 b6 | stSysEnable.OnGridEODType | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 120 b7 | stSysEnable.GenChargeType | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |

<!-- End of the generated part. -->

### HR 21 — FuncEn (function-enable bitfield)

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- ⚠️ **No bit was found to control anything on a GridBOSS, standby included.** The word is stored at `0x2000A3F8` and saved.
  - **Bit 9** (standby on an inverter) is copied to a flag that nothing reads, and every boot sets it back to 1.
  - **Bit 0** going from 0 to 1 asks for a **reboot**.
  - **Bit 15** going from 1 to 0 clears another setting (`0x2000A490`).
- **Don't publish these as switches.** A standby or export switch here would look as if it worked.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all bits | **n/a (inherited):** only the defaults, start-up, firmware-update and write code touches the word, in both images ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). The side-effects of bits 0 and 15 were run in emulation; HR 103, which bit 15 clears, is unused too |

### HR 110 — FunctionEn1 (bitfield)

- **Bit 2 (micro-grid) is live.** Setting it opens the frequency limits to 45.00-65.00 Hz (HR 27/28, 42/43, 46/47, 50/51) and clears several bits of HR 21. Start-up does the same while the bit is set. Clearing it doesn't bring the old limits back.
- ⚠️ **Changing bits 5-6 restarts the unit:** it raises the restart request of [HR 320](gridboss-smart-ports.md). Write the word back with those two bits as you read them.
- **The other bits are stored and do nothing.** The buzzer bit (7) is cleared at every start.

#### Why these ratings (GridBOSS, HR 110)

| field | basis |
|---|---|
| bit 2 | **medium:** run in emulation; the limits it changes are the ones the protection checks. The Modbus PDF names the bit. The GridBOSS manual and the site's GridBOSS page don't have the setting; the Monitor Center Overview's `Micro-Grid` is background only |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

### HR 120 — stSysEnable (bitfield)

- **The byte is stored and nothing acts on it.** The generator's voltage or SOC choice is HR 179 bit 9 here, not bit 7.

#### Why these ratings (GridBOSS, HR 120)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### HR 21 — FuncEn (function-enable bitfield)

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 21 bit 0 EPSEn | Modbus PDF p.14 | `FuncEn.EPSEn` | off-grid mode enable |
|  | 18kPV LCD | `Offgrid output` Advanced (p19); home-page UPS icon | checkbox; the UPS icon turns green when set |
|  | 18kPV manual p.50; LCD Menu Map p.19 | `Off-grid output`; `Offgrid Output` | when on, the inverter supplies backup power if the grid is lost |
|  | Lux LXP-LB-US 12K manual PDF page 40 (18kPV) | `Offgrid output` | the same Advanced item |
|  | Monitor Center Overview p.20, p.28; 18kPV manual v2.4.2 p.47 | `Power Backup` | keeps the LOAD output alive through a grid outage; it says this is the web name of the LCD's `Off-Grid Output` |
| HR 21 bit 1 OVFLoadDerateEn | Modbus PDF p.14 | `FuncEn.OVFLoadDerateEn` | over-frequency load reduction enable |
|  | others | — | silent |
| HR 21 bit 2 DRMSEn | Modbus PDF p.14 | `FuncEn.DRMSEn` | DRMS enable |
|  | others | — | silent |
| HR 21 bit 3 LVRTEn | Modbus PDF p.14 | `FuncEn.LVRTEn` | low-voltage ride-through enable |
|  | others | — | silent |
| HR 21 bit 4 AntiIslandEn | Modbus PDF p.14 | `FuncEn.AntiIslandEn` | anti-islanding enable |
|  | others | — | silent |
| HR 21 bit 5 NeutralDetectEn | Modbus PDF p.14 | `FuncEn.NeutralDetectEn` | zero-ground detection enable |
|  | Monitor Center Overview p.19, p.30; 18kPV manual v2.4.2 p.46 | `Neutral Detect Enable`; `Neutral Detect Enable/Disable` | checks that the grid neutral and ground are connected; faults if not |
| HR 21 bit 6 GridOnPowerSSEn | Modbus PDF p.14 | `FuncEn.GridOnPowerSSEn` | soft start of power when grid-connected |
|  | others | — | silent |
| HR 21 bit 7 ACChargeEn | Modbus PDF p.14 | `FuncEn.ACChargeEn` | AC charge enable |
|  | 18kPV LCD | `AC charge` Charge (p21, p29) | checkbox |
|  | 18kPV manual p.47; LCD Menu Map p.17 | `AC Charge` | lets the grid charge the battery |
|  | 6000XP manual p.44 setting 14 | `AC Charge Setting` | AC charging must be enabled first, then its limits and periods |
|  | Monitor Center Overview p.23, p.33 | `AC Charge Enable` | turn on before setting AC charge power, SOC/volt limits and periods |
| HR 21 bit 8 SWSeamlesslyEn | Modbus PDF p.14 | `FuncEn.SWSeamlesslyEn` | seamless switching to off-grid enable |
|  | 18kPV LCD | `Seamless switch` Advanced (p19) | checkbox |
|  | 18kPV manual p.50; LCD Menu Map p.19 | `Seamless switch`; `Seamless Switch` | needed for the load to move to backup power without a gap |
|  | Monitor Center Overview p.20, p.28; 18kPV manual v2.4.2 p.47 | `Seamless EPS Switching` | switch to EPS without a gap on an outage; advises turning it off where grid voltage wobbles |
| HR 21 bit 9 SetToStandby | Modbus PDF p.14 | `FuncEn.SetToStandby` | 0 Standby, 1 Power on |
|  | 12000XP HMI | `Normal/Standby:` Settings › Common p1/2 | `Standby` / `Normal` |
|  | 12000XP manual p.53 (Fig 14.17) | `Normal/Standby` | `Standby` \| `Normal` (default); in Standby PV and battery stop and, with grid present, the bypass relay powers the loads |
|  | 18kPV LCD | `Standby:` Basic (p20, p28, p31) | checkbox, ticked when the bit is 0 |
|  | 18kPV manual p.47; LCD Menu Map p.17 | `Standby` | choose normal or standby; standby stops charging, discharging and feed-in |
|  | Lux LXP-LB-US 12K manual PDF page 39 (18kPV) | `Standby:` | the same Basic item |
|  | Monitor Center Overview p.20, p.28; 12000XP manual §16.1 p.66; 18kPV manual v2.4.2 p.48; 6000XP manual v1.6.3 p.27 | `Normal/Standby`; `Normal / Standby` | Standby stops feed-in, charge and discharge; Normal runs the system automatically |
| HR 21 bit 10 ForcedDischgEn | Modbus PDF p.15 | `FuncEn.ForcedDischgEn` | forced discharge enable |
|  | 18kPV LCD | `Forced discharge` Discharge (p22, p30) | checkbox |
|  | 18kPV manual p.48; LCD Menu Map p.18 | `Forced discharge`; `Forced Discharge` | discharge the battery at a set power in set periods until a stop SOC or voltage |
|  | Monitor Center Overview p.25, p.35 | `Forced Discharge Enable/Disable` | the same, with power and periods set alongside |
| HR 21 bit 11 ForcedChgEn | Modbus PDF p.15 | `FuncEn.ForcedChgEn` | force charge enable |
|  | 18kPV LCD | `Charge first(PV)` Charge (p26, p33) | checkbox |
|  | 18kPV manual p.48; LCD Menu Map p.17 | `Charge first (PV)`; `Charge First PV` | PV charges the battery first |
|  | Monitor Center Overview p.23, p.34 | `PV Charge Priority` | solar charges the battery before loads and export, in up to three periods ("charge first" periods) |
| HR 21 bit 12 ISOEn | Modbus PDF p.15 | `FuncEn.ISOEn` | ISO enabled |
|  | 12000XP HMI | `ISO Enable:` Settings › Common p1/2 | checkbox |
|  | 12000XP manual p.53 (Fig 14.17) | `ISO Enable` | `Disable` (default) \| `Enable`; detects PV insulation below the safety limit |
|  | 6000XP manual p.48 setting 27 | `PV Isolation Protection` | enable/disable, default disable |
|  | Lux SNA-US 12K manual p.32 (12000XP) | Common page | insulation impedance check enable |
|  | 6000XP manual v1.6.3 p.27 (Installer Settings, a Monitor Center chapter) | `ISO Enable` | turns a PV ground-fault interrupter on or off |
| HR 21 bit 13 GFCIEn | Modbus PDF p.15 | `FuncEn.GFCIEn` | GFCI enable |
|  | others | — | silent |
| HR 21 bit 14 DCIEn | Modbus PDF p.15 | `FuncEn.DCIEn` | DCI enable |
|  | others | — | silent |
| HR 21 bit 15 FeedInGridEn | Modbus PDF p.15 | `FuncEn.FeedInGridEn` | 0 disable, 1 enable |
|  | 12000XP HMI | `Export to Grid:` Settings › Application p3/4 | checkbox |
|  | 18kPV LCD | `Export to Grid` Advanced, export section (p56-p61) | checkbox |
|  | 18kPV manual p.51; LCD Menu Map p.19 | `Export to Grid` | allows export; with it off the inverter avoids exporting; a max export power goes with it |
|  | Lux SNA-US 12K manual p.33 (12000XP) | Application (3) page | export-to-grid enable |

| field | our description vs the Monitor Center |
|---|---|
| HR 21 bit 0 EPSEn | agrees (18kPV); its LOAD-output behaviour is not traced |
| HR 21 bit 5 NeutralDetectEn | agrees on the meaning; that the web setting writes this bit is not traced |
| HR 21 bit 7 ACChargeEn | adds: the 12000XP ignores it |
| HR 21 bit 8 SWSeamlesslyEn | agrees (18kPV) |
| HR 21 bit 9 SetToStandby | adds: the coding and the reboot behaviour |
| HR 21 bit 10 ForcedDischgEn | agrees (18kPV) |
| HR 21 bit 11 ForcedChgEn | agrees with the LCD; corrects the Modbus PDF's wording |
| HR 21 bit 12 ISOEn | corrects: the 6000XP v1.6.3 web text calls it a ground-fault interrupter, which is a separate bit (13) in the Modbus PDF |
| HR 21 bit 15 FeedInGridEn | — (no item we can tie to this bit) |

The Monitor Center is silent on: HR 21 bit 1 OVFLoadDerateEn, HR 21 bit 2 DRMSEn, HR 21 bit 3 LVRTEn, HR 21 bit 4 AntiIslandEn, HR 21 bit 6 GridOnPowerSSEn, HR 21 bit 13 GFCIEn, HR 21 bit 14 DCIEn.

#### Trace evidence (12000XP)

- **Modbus end:** holding getter case 21 does `ldr.w [0x2000c85c+0x13]` (32-bit word at `0x2000c86f`) and returns its low 16 bits **unmodified**. The same word's high half is **HR 110** (getter case 110 returns `word >> 16`), so HR 21 and HR 110 share one 32-bit RAM field.
- **HMI end (per bit):** each Settings field has a display function (`lsr`/`and` of the word) and an edit callback (`bfi`):
  - bit 9 — display `sub_080088cc` (option table `0x0802acd0`: 0 `Standby`, 1 `Normal`), edit `sub_080088b4`.
  - bit 12 — display `sub_08008894` (checkbox), edit `sub_08008874`.
  - bit 15 — display `sub_080086f8` (checkbox), edit `sub_080086c2`.
  - Every other HMI field on this word reads bits 16-31 (HR 110) — e.g. `PV Grid Off` follows bit 16 = HR 110 bit 0.
- **Render checks:** Common p1 with word = `0x0000FDFF` → `Normal/Standby: Standby`, `ISO Enable` checked, Green Function / Battery ECO unchecked; word = `0x00000200` → `Normal`, ISO unchecked. Common p2 with `0x0000FFFF` → Buzzer / Buzzer On ExCfg unchecked. Application p3 with `0x0000FFFF` → `Export to Grid` checked (default screen: unchecked), `Hybrid Mode` / `Grid CT Connection` unchanged. Application p1 with `0x0000FFFF` (high half 0) → `PV Grid Off` goes unchecked, `RSD Enable` unchanged.
- **Boot sanitiser** `sub_08013808` (runs after the config loader): if bits 10 and 11 are both set, it clears both; if bit 9 is 0, it sets it.
- **Not HR 21 bits:** the 12000XP manual's Green Function, Battery ECO, Buzzer and Hybrid Mode are HR 110 bits 14 / 15 / 7 / 10 in
  the same RAM word ([HR 110](#hr-110--functionen1-bitfield)). No Application p1 toggle reads HR 21 either; `PV Grid Off` is HR 110 bit 0.

#### Which bits the 12000XP uses (prompted by the 18kPV)

The 18kPV LCD labels bits 0, 7, 8, 10 and 11 ([18kPV](#18kpv)), so each bit was checked for a
consumer on ceaa-07xx. Method: fresh boot per value, one write of HR 21 = `0x0381` (the default)
with a single bit flipped, all nine DSP config blocks built and diffed, payload `0x15`-`0x33`
**including** the `0x15`/`0x16` offsets that `tools/dsp_push_matrix.py` treats as residue
(`FactoryBackend` from `tests/dsppush_contract.py`, black-box). Then every reader of the word
`0x2000c86f` from `tools/ramxref.py` was read for its bit mask (static).

| bit | DSP push (block 0) | ARM reader besides HMI/getter/defaults | verdict |
|---|---|---|---|
| 1, 4, 6, 10, 11 | `0x2c`: `0x10`, `0x08`, `0x04`, `0x20`, `0x40` | settings sync `sub_08024d34` | **live** |
| 9 | `0x1c` bit 1 | sanitiser; `sub_0801ab40`; sync | **live** |
| 12 | `0x1b` bit 4 | sync | **live** |
| 13 | `0x2b` bit 0 | sync | **live** |
| 15 | `0x1c` bit 0 | `sub_08018d44` (mask `0x04008000`, with HR 110 bit 10); sync | **live** |
| 0, 2, 3, 5, 7, 8, 14 | none | none | **no consumer found**: stored, persisted, served, never read |

- `sub_08024d34` writes back exactly the live set (bits 1, 4, 6, 9-13, 15, and HR 110 bits) one
  `bfi` at a time. It never touches bits 0, 2, 3, 5, 7, 8 or 14.
- **Bit 7 (ACChargeEn) is ignored even when AC charge is set up.** With HR 120 = AC charge by
  time and an HR 68/69 window programmed, flipping bit 7 changes no byte of any block. On the
  12000XP, AC charge is governed by HR 120 bits 1-3 (`AC Chg Based On`, which has its own
  `Disable` value), not by this bit.
- Bits 0, 7 and 8 are set by the factory defaults (`0x0381`, also read back from a real unit in
  `lxp-factory/dongle-packet-dumps/12000xp-init.pcap`), yet nothing acts on them.
- Bits 10/11 reach the DSP (and the sanitiser keeps them exclusive), but [it doesn't act on them](#bits-10-and-11-do-nothing-on-the-xp-dsps), and the windows they
  enable (HR 74-89) are not served on this image. The 12000XP manual's Monitor Center working-mode
  list (p.72, Fig 16.7) offers only AC Charge, AC First and Self Consumption.
- **Wider sweep, to the never-used rule's bar:** each bit flipped from the boot word `0x0200`, each value written on its own fresh
  boot, then DSP config blocks 0-11 built and compared over the full 64-byte frame, residue offsets included. None of the seven
  no-consumer bits moves a byte. Control: HR 21 bit 1 moves block 0 `0x2c` in the same run.
- A downstream map can hide the no-consumer bits on the 12000XP.
- ⚠️ **Parity note (ours, not verified here; [docs/31 Q25](../../../31-factory-quirks.md)):** [`src/dsp/dsp_slots.c`](../../../../src/dsp/dsp_slots.c)
  gates the AC-charge slot-active mask on bit 7. The factory doesn't read bit 7, so ours may differ
  when bit 7 is clear. This wasn't run against our image (no ARM toolchain in that session).

#### Bits 10 and 11 do nothing on the XP DSPs

Both ARMs push bit 10 as `0x20` and bit 11 as `0x40` of block 0 `0x2c`. The DSP stores that word at `0xae05` (12000XP, `CEAA-xx09`)
or `0x9b06` (6000XP, `CCAA-xxxx12`). Every resolved reader was listed from the decompiled images:

- the control code tests only bits 0, 1 and 7 (and 8 on the 6000XP) of the word;
- everything else handles the whole word: the parser's change check, the parallel sync, the telemetry echo and the reset.

So setting bit 11 doesn't turn PV charge priority on. On both models that is [AC First](schedules.md#what-hr-75-and-hr-201-stop-on-the-xps).
The rating stays low rather than n/a (unused), because the [rule](../provenance.md#never-used-fields-owner-decision-2026-12) counts
the sync and echo copies as readers.

#### Names and terminology

- **Bit 9 = 1** is "Power on" in the Modbus PDF and `Normal` on the 12000XP HMI and in its manual. The 18kPV's checkbox is
  `Standby:`, ticked at 0; its manual describes the same normal/standby choice.
- **Bit 15** is `FeedInGridEn` in the Modbus PDF and `Export to Grid` on the 12000XP HMI, the 18kPV LCD and in the 18kPV manual
  p.51.
- **18kPV pages:** the page images' tab bars and the matching manual figures put `Offgrid output` and `Seamless switch` on
  *Advanced* (p19), and `Forced discharge` on *Discharge* (p22).

#### Conflicts

- **The 12000XP's boot word:** the defaults routine, the boot read and a real-unit capture give `0x0381`, but the blocks 0-11 sweep
  ([above](#which-bits-the-12000xp-uses-prompted-by-the-18kpv)) started from a boot word of `0x0200`.

### HR 110 — FunctionEn1 (bitfield)

#### Labels by source (HR 110)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 110 bit 0 ubPVGridOffEn | Modbus PDF p.20 | `FunctionEn1.ubPVGridOffEn` | 0 disable / 1 enable |
|  | 12000XP HMI | `PV Grid Off:` checkbox, Settings › Application p1/4 | checkbox |
|  | 12000XP manual p.54 | `PV Grid Off` (Fig 14.19) | Disable / Enable |
|  | 18kPV LCD | `No Battery` checkbox, Basic (p19) | checkbox |
|  | 18kPV manual p.50; LCD Menu Map | `No Battery` | run off grid with no battery installed |
|  | 6000XP manual p.45 | setting 19 `PV Off-Grid` | enable / disable, default disable (v1.1.7 printed enable) |
|  | Lux SNA-US 6000 manual p.32 (6000XP) | setting 19 | default enable |
|  | Monitor Center Overview p.20, p.28 | `No Batteries` | lets the unit go off grid on solar alone, with no battery |
|  | Monitor Center: 12000XP manual §16 p.67; 18kPV manual v2.4.2 p.47; 6000XP manual v1.6.3 p.28 | `PV Grid Off` | off-grid output from PV with no battery; output may be unstable |
| HR 110 bit 1 ubFastZeroExport | Modbus PDF p.20 | `FunctionEn1.ubFastZeroExport` | 0 disable / 1 enable |
|  | 18kPV LCD | `Zero Export` checkbox, export page (p56-p61) | checkbox |
|  | 18kPV manual p.51, p.62; LCD Menu Map | `Zero Export` | stop export to the grid |
|  | Monitor Center Overview p.20, p.29; 18kPV manual v2.4.2 p.43, p.48 | `Fast Zero Export` | adjust output faster than the normal 5 s step to avoid export |
| HR 110 bit 2 ubMicroGridEn | Modbus PDF p.20 | `FunctionEn1.ubMicroGridEn` | 0 disable / 1 enable |
|  | 18kPV LCD | `Micro-grid` checkbox, Basic (p19) | checkbox |
|  | 18kPV manual p.50; LCD Menu Map | `Micro-grid` / `Micro-Grid` | for a generator wired to the grid terminal |
|  | Monitor Center Overview p.21, p.38, p.39 | `Micro-Grid` | only with a generator on the grid terminal: charge from that AC and export nothing |
| HR 110 bit 3 ubBatShared | Modbus PDF p.20 | `FunctionEn1. ubBatShared` | 0 disable / 1 enable |
|  | 12000XP HMI | `Battery Shared:` checkbox, Settings › Application p4/4 | checkbox |
|  | 12000XP manual p.55 | `Battery Shared` (Fig 14.21; also p.40) | Disabled / Enabled, default Disabled |
|  | 18kPV LCD | `Share battery` checkbox, parallel page (p56) | checkbox |
|  | 18kPV manual p.51, p.31 | `Share battery` | enable on every paralleled unit on one battery bank |
|  | 6000XP manual p.46, p.27 | setting 21 `Battery Share` | default disable |
|  | Monitor Center Overview p.21 | `Share Battery` | parallel units on one bank; the master broadcasts the battery data |
|  | Monitor Center: 12000XP manual §16 p.67; 18kPV manual v2.4.2 p.43, p.48; 6000XP manual v1.6.3 p.28 | `Battery Shared` / `Share Battery` | as the Overview; 6000XP: the unit wired to the battery broadcasts its data |
| HR 110 bit 4 ubChgLastEn | Modbus PDF p.20 | `FunctionEn1. ubChgLastEn` | 0 disable / 1 enable |
|  | 18kPV LCD | `Charge last` checkbox, Basic (p19) | checkbox |
|  | 18kPV manual p.50; LCD Menu Map | `Charge last` / `Charge Last` | solar to loads and export first, battery last |
|  | Monitor Center Overview p.23, p.37 | `Charge Last` | battery gets the lowest charge priority, for oversized PV |
| HR 110 bits 5-6 CTSampleRatio | Modbus PDF p.20 | `FunctionEn1. CTSampleRatio` | 0 = 1/1000, 1 = 1/3000 |
|  | 12000XP HMI | `CT Sample Ratio:` Settings › Application p3/4 (only with `Grid CT Connection` on) | 0 `1000:1`, 1 `3000:1`, 2 `2000:1`, 3 `-` |
|  | 18kPV LCD | `CT ratio` drop-down, Basic (p19, p46, p54) | 0 `1/1000`, 1 `1/3000`, 2 `1:2000` |
|  | 18kPV manual p.26; LCD Menu Map | `CT Ratio` | three CT winding ratios, 1000:1, 2000:1, 3000:1 |
|  | Lux SNA-US 12K manual p.33 (12000XP) | — (Application (3) prose) | CT ratio 1000:1 default, or 2000:1 / 3000:1 |
|  | Monitor Center Overview p.19, p.30; 18kPV manual v2.4.2 p.47 | `Measurement` | pick meter type or CT sample ratio to match the installed device; default 1000/1 |
| HR 110 bit 7 | Modbus PDF | — | not listed |
|  | 12000XP HMI | `Buzzer Enable:` checkbox, Settings › Common p2/2 | checkbox |
|  | 12000XP manual p.53 | `Buzzer Enable` (Fig 14.18) | alarm (incl. key beeps) on/off, default Enable |
|  | 6000XP LCD | setting 05 / home icon 26.08 | icon lit while set |
|  | 6000XP manual p.41 | setting 5 `Buzzer Enable` | default enable |
|  | Monitor Center: 12000XP manual §16 p.66; 6000XP manual v1.6.3 p.27 | `Buzzer Enable` | alarm buzzer on/off |
| HR 110 bit 10 | Modbus PDF | — | not listed |
|  | 12000XP HMI | `Hybrid Mode:` checkbox, Settings › Application p3/4 (Hybrid Setting) | checkbox |
|  | 12000XP manual p.76 | — | "hybrid mode" appears only in the status table, not as a setting |
| HR 110 bits 12-13 PVCTSampleRatio | Modbus PDF p.20 | `FunctionEn1. PVCTSampleRatio` | 0 = 1/1000, 1 = 1/3000 |
|  | others | — | silent |
| HR 110 bit 14 | Modbus PDF | — | not listed |
|  | 12000XP HMI | `Green Function Enable:` checkbox, Settings › Common p1/2 | checkbox |
|  | 12000XP manual p.53 | `Green Function Enable` (Fig 14.17) | EPS idle power saving, default Disable |
|  | 6000XP manual p.45 | setting 20 `Power Save Function` (Green Function) | default disabled |
|  | Monitor Center: 6000XP manual v1.6.3 p.27 | `Green Function Enable` | cut output if the load stays under 60 W for over 10 min |
|  | ✅ DSP, emulated (12000XP `0x09`, 6000XP `0x12`) | — | off grid only: output off after 10 s under 2.5 W (6000XP 1.0 W), then a 0.2 s test for a load every 3 s; the manual's 60 W and 10 min aren't in the firmware |
| HR 110 bit 15 | Modbus PDF | — | not listed |
|  | 12000XP HMI | `Battery ECO Enable:` checkbox, Settings › Common p1/2 | checkbox |
|  | 12000XP manual p.53 | `Battery ECO Enable` (Fig 14.17) | go to bypass once On-Grid EOD is reached with AC charge off |
|  | 6000XP manual p.45 | setting 20 `Power Save Function` (ECO Mode) | default disabled |
|  | Monitor Center: 12000XP manual §16 p.66; 6000XP manual v1.6.3 p.27 | `Battery ECO Enable` | bypass at On-Grid EOD with AC charge off, until recharged; switch-over up to 15 ms |

| field | our description vs the Monitor Center |
|---|---|
| HR 110 bit 0 ubPVGridOffEn | agrees |
| HR 110 bit 1 ubFastZeroExport | adds: which models show it |
| HR 110 bit 2 ubMicroGridEn | agrees on meaning; behaviour not traced |
| HR 110 bit 3 ubBatShared | adds: the HR 112 side-effect and the HR 101/102 link |
| HR 110 bit 4 ubChgLastEn | agrees |
| HR 110 bits 5-6 CTSampleRatio | narrows: the Overview's `Measurement` also covers the meter type, which is not this field; adds: the numeric codes and value 2 |
| HR 110 bit 7 | agrees (manual chapters; Overview silent) |
| HR 110 bit 14 | agrees (6000XP chapter); its threshold not traced |
| HR 110 bit 15 | agrees (manual chapters) |

The Monitor Center is silent on: HR 110 bit 10, HR 110 bits 12-13 PVCTSampleRatio.

#### Trace evidence (12000XP, HR 110)

- **Storage:** HR 110 is the **upper half** of the 32-bit config word at `0x2000c86f` (`0x2000c85c+0x13`); the lower half is HR 21 FuncEn. So HR 110 bit *n* = word bit *n*+16 (raw u16 at `0x2000c871`, which is why `ramxref.py 0x2000c871` finds nothing — every access is a word access at `+0x13`).
- **Modbus end:** HR getter `sub_0801d48c` case 110 returns `word(+0x13) >> 16` raw.
- **HMI end:** `PV Grid Off` drawer `sub_08008790` / editor `sub_0800876a` read/`bfi` word bit 16; `Battery Shared` drawer `sub_0800ac14` / editor `sub_0800ab88` word bit 19.
- **Render check:** toggling word bit 16 flips the p1 `PV Grid Off` checkbox; setting word bit 19 checks p4 `Battery Shared`.
- **More HMI fields on this word (found by joining every HR getter's RAM against the HMI-band readers from `tools/ramxref.py`):** the Settings field table `0x200008d0` (label `+8`, value drawer `+0xc`; dumped after boot) names the drawer for each:

  | entry | label | drawer / editor | word bit | HR 110 bit |
  |---|---|---|---|---|
  | 10 | `Green Function Enable:` | `sub_08008814` / `sub_080087f2` | 30 | 14 |
  | 11 | `Battery ECO Enable:` | `sub_080087d4` / `sub_080087b2` | 31 | 15 |
  | 12 | `Buzzer Enable:` | `sub_08008580` / `sub_0800855c` | 23 | 7 |
  | 29 | `Hybrid Mode:` | `sub_080086a0` / `sub_0800867c` | 26 | 10 |
  | 33 | `CT Sample Ratio:` | `sub_080080e0` / `sub_080080b4` (2-bit, option list via `sub_0800acc2`) | 21-22 | 5-6 |

  A Settings crawl with a code hook ran each drawer on the matching page. Render checks (seeded word `0x2000c86f`, keys from [provenance.md](../provenance.md#factory-hmi-screen-map-07-image-and-key-paths)): bits 30+31 set → Common p1 `Green Function Enable` and `Battery ECO Enable` checked, clear → unchecked; bit 23 set → Common p2 `Buzzer Enable` checked; bit 26 set → Application p3 `Hybrid Mode` checked. With `0x2000c87f` bit 18 (HR 226 b2 `Grid CT Connection`) set, Application p3 grows two rows, `CT Sample Ratio:` and `CT Direction Reversed:` (HR 179 b0, see [function-switches-2](function-switches-2.md)); bits 21-22 = 0/1/2/3 render `1000:1` / `3000:1` / `2000:1` / `-`.

#### Names and terminology (HR 110)

- Modbus PDF `ubBatShared` = 12000XP HMI/manual `Battery Shared` = 18kPV LCD/manual `Share battery`; Modbus PDF `ubPVGridOffEn` = 12000XP `PV Grid Off` = 18kPV `No Battery`; Modbus PDF `ubFastZeroExport` = 18kPV `Zero Export`.

#### Conflicts (HR 110)

- **Bit 0 default (12000XP):** set at cold boot, while the 12000XP manual default was noted as Disable.
- **Bit 0 default (18kPV):** the description gives the default as set, but the 18kPV's factory default `0x0400` has bit 0 clear.
- **Bit 0 default (6000XP):** manual v1.7.3 p.45 says disable; the code default, the factory restore, manual v1.1.7 and the Lux manual say enable.
- **Bit 7 default (6000XP):** the manual (enable) matches the short-boot code default, but the full emulated boot holds the bit clear.

#### Is Hybrid Mode dead? (12000XP and 6000XP)

**No: the code is live, but refused on grid-default selector 1** (HR 0 bits 0-4), the value on the one 12000XP and the two
6000XPs we have readings from. Images: 12000XP com `ceaa-07xx`, DSP `CEAA-xx09`; 6000XP com `ccaa-xx12xx`, DSP `CCAA-xxxx12`.

| | 12000XP | 6000XP |
|---|---|---|
| write gate (emulated) | setting bit 10 is refused (exception 3) on selector 1 or 5 (`0x08020cbc`); accepted on 0 and 2 | refused on selector 1 only (`0x08037d84`); accepted on 0, 2, 5 and 8. `xx15xx` refuses 1 and 5 (`0x0803a1be`, static) |
| changing the selector to 1 or 5 with bit 10 on (emulated) | clears it (`0x08012fca`) | **`xx12xx` leaves it on.** `xx15xx` clears it (`0x08015240`, static) |
| routes that skip the gate (static) | parallel sync adopts a peer's bit (`0x08024dd2`); the panel's own setter has no check (`sub_0800867c`), but its page is hidden; the settings check at boot doesn't clear a stored bit (emulated) | parallel sync (`0x0801f1e6`) |
| panel | the Hybrid Setting page isn't in the menu on selector 1 or 5 (`sub_0800cd9c`; rendered: 3 Application pages on 1, 4 on 0) | the LCD's hybrid/export/percent views are skipped on selector 1 (`0x08009d2e`, static) |
| defaults | selector 1 or 5 clears bit 10, HR 21 bit 15 and HR 103 (`0x08012fca`, static) | `xx12xx`: nothing on the selector. HR 19 (device type) bits 9-12 = 5 turns bit 10 and HR 21 bit 15 **on**, at 50 % (`0x08015170`, static); a 6000XP is device type 38, where that field is 0 |
| ARM reader | power calculation `sub_08018d44` (`0x08019650`, `0x08019804`) | power calculation (`0x080125f4`) |
| sent to the DSP | config block 0 `0x1c` bit 5; HR 21 bit 15 is bit 0 of the same byte | same |
| DSP readers of bit 5 (static) | flags word `0xae04`: grid power loop, status codes, on-grid transition checks (e.g. `0x9740a`, `0x980a1`, `0x987d7`) | flags word `0x9b05`: seven functions (e.g. `0x3ef6a8`, `0x3ef7f8`, `0x3f237c`) |

- **Not `n/a (unused)`:** both ARMs and both DSPs read it, so the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12)
  doesn't apply.
- **Hardware:** firmware can't show whether these units have the hardware to run on-grid in hybrid mode. The only defaults that turn it
  on are for another device type, so the code is likely shared with a different product (inferred).
- **HR 21 bit 15 is not locked, and has a use of its own.** On selector 1 both ARMs accept writes to it and to HR 103 (emulated).
  With HR 179 bit 11 (AC couple) on, both DSPs test it, without bit 10, in the grid-present states `0x04`, `0x10`, `0x11` and
  `0x19`, before they switch an output that looks like the AC-couple/Smart Load port relay (`FUN_0009c718`; 6000XP `FUN_003efda0`;
  static, the output isn't traced to a part). The 12000XP ARM's [AC-couple controller](ac-couple-smart-load.md#ir-153--ac-couple-power)
  has the same condition. Emulated on the 12000XP with HR 0 = `0x1ac1`, bit 10 off and HR 179 bit 11 on: IR 77 bit 2 (AC couple engaged)
  sets in states `0x04`, `0x10`, `0x11` and `0x19` with HR 21 bit 15 on, and in none of them with it off. So it lets AC-coupled PV
  stay connected while the grid is present. Surplus reaching the grid is inferred, but the [export reading](grid-power.md)
  (IR 26) has its own branch for exactly this case, on both models. HR 103 isn't tested on this path.
- **Don't change the selector to unlock bit 10:** it also reloads the grid-protection limits ([HR 0](identity.md)).

### HR 120 — stSysEnable (bitfield)

#### Labels by source (HR 120)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 120 bit 0 HalfHourACChrStartEn | Modbus PDF p.21 | `stSysEnable.bit.HalfHourACChrStartEn` | 0 disable, 1 enable, default 0 |
|  | others | — | silent (no HMI/LCD field on any model; no manual, Lux or Monitor Center entry) |
| HR 120 bits 1-3 ACChargeType | Modbus PDF p.21 | `stSysEnable.bit.ACChargeType` | 0 disable, 1 by time, 2 by voltage, 3 by SOC |
|  | 12000XP HMI | `AC Chg Based On:` Settings › Charge p2/4 | six options: `Disable`, `According to time`, `According to Bat Volt`, `According to Bat SOC`, `Battery Volt and Time`, `Battery SOC  and Time` |
|  | 12000XP manual p.55-57; p.68 (§16.3, Monitor Center chapter) | `AC Chg Based On`; `AC Charge Based On` | the same six options; each picks which time windows and start/end limits apply |
|  | 18kPV LCD | `According to SOC/Volt` checkbox, AC-charge page (p21) | a single on/off box (bit 1 only) |
|  | 18kPV manual p.47 figure; LCD Menu Map p.10, p.17 | `According to SOC/Volt` | AC charging governed by SOC (lithium) or voltage (lead-acid) |
|  | 18kPV manual p.56 (Monitor Center working modes) | `AC Charge Based On (SOC/Volt/Time)` | choose voltage points, SOC or time for grid charging |
|  | 6000XP LCD | setting 14 `AcCh`: `dIS`, `TIME`, `VOL`, `SOC`, `U-T`, `S-T` | shows the 0-5 value |
|  | 6000XP manual v1.7.3 p.44; v1.6.3 p.29 (Installer Settings, Monitor Center chapter) | `AC Charge Setting` (setting 14); `AC Charge Based On` | charge by voltage, SOC or start/end times; v1.6.3 lists Time, Voltage, SOC, Voltage and Time, SOC and Time |
|  | Lux SNA-US 6000 manual PDF page 27, 35 (6000XP) | `AC Charge Based On` (portal); setting 14 `DIS`/`TIM`/`VOL`/`SOC` (LCD) | the LCD list has four options, no combined modes |
|  | Monitor Center Overview p.23, p.33 | `AC Charge Based On`; `AC Charge Based On (SOC/Volt/Time)` | pick time, voltage or SOC as what governs grid charging |
| HR 120 bits 4-5 DischgCtrlType | Modbus PDF p.21 | `stSysEnable.bit.DischgCtrlType` | 0 by voltage, 1 by SOC, 2 both |
|  | 12000XP HMI | `Discharge Control:` Settings › DisCharge p1/3 | `Use Vol` / `Use SOC` |
|  | 12000XP manual p.58; p.70 (§16.4, Monitor Center chapter) | `Discharge Control: Use Vol \| Use SOC`; `Discharge Control` | voltage for lead-acid, SOC for a communicating lithium battery |
|  | 6000XP LCD | setting 10 `TEOd`: `VOL` / `SOC` | bit 4 only |
|  | 6000XP manual v1.7.3 p.42; v1.6.3 p.30 (Installer Settings, Monitor Center chapter) | `TEOd: Discharge Control Type (Volt/SOC)`; `Discharge Control` | selects voltage or SOC as the discharge trigger |
|  | Lux SNA-US 6000 manual PDF page 27, 34 (6000XP) | `Discharge Control` Volt/SOC (portal); `TEOd` (LCD) | same choice |
|  | Monitor Center Overview p.25, p.37 | `Batt Discharge Control` | SOC with a closed-loop lithium battery, VOLT for lead-acid or no communication |
| HR 120 bit 6 OnGridEODType | Modbus PDF p.21 | `stSysEnable.bit.OnGridEODType` | 0 by voltage, 1 by SOC |
|  | others | — | silent (no HMI/LCD field; the manuals and Monitor Center tie the on-grid cut-off's SOC/Volt form to Discharge Control) |
| HR 120 bit 7 GenChargeType | Modbus PDF p.21 | `stSysEnable.bit. GenChargeType` | 0 by battery voltage, 1 by battery SOC |
|  | 12000XP HMI | `Generator Charge Type:` Settings › Charge p3/4 | `Use Vol` / `Use SOC` |
|  | 12000XP manual p.57; p.69 (§16.3, Monitor Center chapter) | `Generator Charge Type: Use Vol \| Use SOC`; `Generator Charge Type` | generator charging follows battery voltage or SOC |
|  | 6000XP LCD | setting 25 `GENC`: `VOL` / `SOC` | bit 7 |
|  | 6000XP manual v1.7.3 p.47; v1.6.3 p.30 (Installer Settings, Monitor Center chapter) | `Generator Charge Control Type: VOL or SOC`; `Generator Charge Type` | default VOL |
|  | Lux SNA-US 6000 manual PDF page 18 (6000XP) | `Generator Charge Type` | portal setting, lead-acid by voltage, lithium by SOC |

| field | our description vs the Monitor Center |
|---|---|
| HR 120 bits 1-3 ACChargeType | adds: the numeric codes, the combined modes 4/5, and the 18kPV's one-bit meaning. narrows: on the 18kPV the Monitor Center's SOC/Volt/Time choice isn't this register |
| HR 120 bits 4-5 DischgCtrlType | adds: the codes and the per-model handling of 2 |
| HR 120 bit 7 GenChargeType | — (silent: the Overview's generator page names only the start/end Volt/SOC limits) |

The Monitor Center is silent on: HR 120 bit 0 HalfHourACChrStartEn, HR 120 bit 6 OnGridEODType.

#### Trace evidence (12000XP, HR 120)

- **Modbus end:** holding getter case 120 reads the halfword `0x2000c88f` (= `0x2000c85c+0x33`), raw. Boot value `0x0090` = DischgCtrlType 1, GenChargeType 1, ACChargeType 0.
- **HMI end:** display/edit pairs `sub_08008a78`/`sub_08008a4c` (bits 1-3, `ubfx #1,#3` / `bfi #1,#3`), `sub_08009d72`/`sub_08009d50` (bits 4-5), `sub_080090e8`/`sub_080090c0` (bit 7). Layout gates `sub_0800cea6` (bits 1-3), `sub_0800d092` (bit 7), `sub_0800d274`, `fn_Smart_Load`, `fn_AC_Couple` (bits 4-5). Option tables: `0x0802acf0` (bits 1-3, 6 entries), `0x0802ad50` (bits 4-5, 2 entries, no text for 2), `0x0802ad20` (bit 7). Of every reader of `0x2000c88f` in the image, none extracts bit 0 or bit 6.
- **Render checks:** `0x2000c88f` = `0x92` → `According to time` + P1-P3 Start/End rows; `0x96` → `According to Bat SOC` + SOC Start/End rows (both with keys `PA11,PC9,PA11,PA8,PA8,PA11,PA8`); `0x94` → `According to Bat Volt`; `0x98` → `Battery Volt and Time`; `0x9a` → `Battery SOC  and Time`; `0x90` (boot) → `Disable` (Charge p2). `0x10` → `Generator Charge Type: Use Vol` + Volt rows; `0x90` → `Use SOC` + SOC rows (Charge p3). `0x80` → `Discharge Control: Use Vol` + Volt rows; `0x90` → `Use SOC` + SOC rows (DisCharge p1).
- **Boot sanitiser** `sub_08013808`: ACChargeType ≥ 6 → 1; a range check on GenChargeType (bit 7 ≥ 2, never true); DischgCtrlType ≥ 2 → 0 or 1 by battery type; HR 120 bit 9 cleared.

#### Bit 0 is never used on the 12000XP

Flipping bit 0 from the boot word `0x0090` moves no byte. Each value was written on its own fresh boot of ceaa-07xx, then DSP
config blocks 0-11 were built and compared over the full 64-byte frame, residue offsets included. The control, HR 21 bit 1,
moves block 0 `0x2c` in the same run, and bit 6 moves block 0 `0x19`.

#### AC-charge evaluator on the 18kPV

Static read, plus the settings filler re-run for each bit.

- **RAM → LCD:** the settings filler (`sub_08035600`) puts bit 1 into `510E` bit 1.
- **LCD → RAM:** the apply (`sub_08038018` @`0x0803851e`-`0x08038534`, AC-charge group = bit 4) writes the byte back as
  `(old & 0xF1) | (shadow & 2)`.
- **Evaluator:** `sub_0800fe50` extracts the full value (`ubfx #1,#3` @`0x08010036` / `0x0801005e`) and only ever tests `== 1`.
  It doesn't read the time windows itself.
- **SOC mode** (HR 179 b9 `ACChgOperatingMode` = 0, `0x200089b7` bit 1 clear): the start flag `0x20009acc` sets when SOC
  (`0x20009b04`) falls below HR 160 (`0x20008a49`) if the value is 1, and below HR 67 (`0x2000890b`) otherwise. It clears when
  SOC reaches HR 67 (`0x080100a0`-`0x080100c8`).
- **Voltage mode** (HR 179 b9 = 1): the flag `0x20000066` sets when the battery voltage (`0x200099de`) falls to HR 158
  (`0x20008a4a`) if the value is 1, and to HR 159 − 2.0 V otherwise. It clears at HR 159 (`0x080100f6`-`0x08010182`).

#### Names and terminology (HR 120)

The HMI and 12000XP manual's `Use Vol` / `Use SOC` are the Modbus PDF's "according to voltage / SOC". The manual's Charge p2
says `According to Bat Voltage`; the HMI string is `According to Bat Volt`.

#### Conflicts (HR 120)

- **6000XP bit 7 default:** the manual (p.47) says VOL, but the emulated code default has the bit set (SOC).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

### HR 21 — FuncEn (function-enable bitfield)

- **HR 21 bit 12 on the 6000XP (factory):** [`test_6000xp_pv_factory_only.py`](../../../../tests/test_6000xp_pv_factory_only.py) (`make test-6000xp-pv`) `test_insulation_check_before_the_start` and `test_good_insulation_starts`: the check through App, DSP and PV controller, W020 and IR 523.
- **HR 21 (FuncEn):** [`test_dsp_config.c`](../../../../tests/test_dsp_config.c) sets `HR_FUNC_EN` (ACChargeEn) and confirms it flows into the config push.
- **DSP config-push (T10/T25):** FuncEn is bit-remapped into the config frame **block 0 @0x2c** (→ DSP `0xAD85` low byte): bit1→`0x10`, bit4→`0x08`, bit6→`0x04`, bit10→`0x20`, bit11→`0x40` (factory-decoded). Routing verified ours==factory in [`test_dsp_push.py`](../../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`); the bit remap is locked in [`test_dsp_config.c`](../../../../tests/test_dsp_config.c). See the [HR→push matrix](../../ARM-USART3-DSP/hr-push-matrix.md).
- **Persistence (slot 0 `+0x13`):** [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py) round-trips it cross-image. NB after a cold boot the factory reads FuncEn back with bit 9 set: its boot sanitiser `sub_08013808` forces `SetToStandby` (bit 9) to 1. The getter itself returns the stored word unchanged (see Trace evidence). So the test checks `(got & written) == written`. See [`docs/31`](../../../31-factory-quirks.md) Q8 (resolved).

### HR 110 — FunctionEn1 (bitfield)

- **HMI render (bits 5-6, 7, 10, 14, 15):** no test yet. Proven by render checks only (`tools/hmi_trace.py shot`, seeded `0x2000c86f`); see Trace evidence.
- **DSP config-push (T10/T25):** FunctionEn1 is bit-remapped into config-frame **block 0 @0x1c** (low byte of the DSP `0xAD84` flags word, over a `0x02` base): bit0→`0x80`, bit7→`0x10`, bit10→`0x20` (factory-decoded). (The AC-charge-enable bit `0x08` comes from HR 112 `SET_SYSTEM_TYPE` bit0, not FunctionEn1.) Routing verified ours==factory in [`test_dsp_push.py`](../../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`). Note: `0x1c` also carries a `0x02` "FuncEn-not-configured" latch that the factory clears on the first HR 21 write; ours is always configured so it omits `0x02`, making `0x1c` byte-exact ours==factory in the configured state. See the [HR→push matrix](../../ARM-USART3-DSP/hr-push-matrix.md) and [block-00](../../ARM-USART3-DSP/block-00-output-priority.md).
- **Flash persistence (T03):** HR 110 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../../tests/test_arm_sim.py)).

### HR 120 — stSysEnable (bitfield)

- **HR 120 (stSysEnable):** [`test_dsp_config.c`](../../../../tests/test_dsp_config.c) sets `HR_SYS_ENABLE` into the config push. Its **ACChargeType** field is exercised as the AC-charge gate (config +0x33) by [`test_timewindow.py`](../../../../tests/test_timewindow.py) / [`timewindow_contract.py`](../../../../tests/timewindow_contract.py) `acchg`.
- **DSP config-push (T10/T25):** SysEnable is pushed to config-frame **block 0 @0x19** as `value & 0xFE` (bit0 cleared; high byte of DSP `0xAD83`). Routing verified ours==factory in [`test_dsp_push.py`](../../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`); the mask is locked in [`test_dsp_config.c`](../../../../tests/test_dsp_config.c). See the [HR→push matrix](../../ARM-USART3-DSP/hr-push-matrix.md).
- **DischgCtrlType (bits 4-5):** selects the discharge-control gate mode. The **by-voltage** gate (`sub_0801ed28`, latched hysteresis on battery voltage vs `settings+0x46/+0x48`) is reverse-engineered + reproduced in [`test_dischg_gate.py`](../../../../tests/test_dischg_gate.py) / [`dischg_gate_contract.py`](../../../../tests/dischg_gate_contract.py) (factory oracle) and ours' [`test_dischg_gate.c`](../../../../tests/test_dischg_gate.c) (`inv_dischg_volt_gate`); see [`docs/41`](../../../41-charge-discharge-schedule-gates.md). The by-SOC mode depends on the battery-limit struct (T11).
- **Flash persistence (T03):** HR 120 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../../tests/test_arm_sim.py)).

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): on the XR 60, twelve rows went from medium to high, and HR 110 b5-6 to high with its codes settled.
- 2026-12, the [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12) was narrowed (owner decision): the Overview is background only, and a page fetched for a
  model counts like its manual. HR 110 bits 5-6 on the 6000XP and bit 2 on the GridBOSS went from high to medium. The 6000XP's is high again by user override.

### HR 21 — FuncEn (function-enable bitfield)

- 2026-12: bits 10 and 11 were traced into the 12000XP and 6000XP DSPs: stored, never acted on. Ratings unchanged.
- 2026-12, [user override](../provenance.md#user-overrides): bit 15 on the 12000XP (was very high) and 6000XP (low on evidence too) is never published.
- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): 12000XP bits 0, 2, 3, 5, 7, 8 and 14 went from
  low to n/a (unused).
- 2026-12, same rule: 6000XP bits 0, 2, 3, 8, 13 and 14 went from low to n/a (unused), and bit 7 from high. Bit 7's high had come
  from the manual's setting 14 and the Monitor Center.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): 6000XP bits 9 and 12 went from
  medium to high.
- An earlier version said that several Application-tab toggles live in FuncEn. That isn't true for HR 21.
- An earlier version put the 18kPV's `Offgrid output` and `Seamless switch` on a "Basic" page and `Forced discharge` on "Advanced".
- The per-bit mapping into the DSP config block was listed as open. The bit table under Evidence answers it.
- 2026-12: the GridBOSS bits went from — to n/a (inherited).

### HR 110 — FunctionEn1 (bitfield)

- 2026-12: "Is Hybrid Mode dead?" gained the selector-change test and the routes around the write gate. "Locked out on selector 1" has
  one exception over Modbus: on 6000XP `xx12` firmware, bit 10 set on another selector stays on after changing to 1.
- 2026-12, [user override](../provenance.md#user-overrides): bit 10 on the 12000XP (was medium) and 6000XP (low on evidence too) is never published.
- 2026-12: a first version of "Is Hybrid Mode dead?" said 6000XP selector 5 turns hybrid mode on. The field tested there is HR 19
  bits 9-12, not HR 0.
- 2026-12: the 12000XP section said export needs Hybrid Mode, full stop. HR 21 bit 15 also acts alone in AC coupling. The 6000XP
  rating note called bit 10 "stored only"; its ARM and DSP read it.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 110 bit 0, bit 3, bit 14, bit 15 on the 6000XP went from medium to high.
- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 110 bit 1, bit 2, bit 4, bits 12-13 on the 6000XP went from low to n/a (unused).
- 2026-12: the GridBOSS section was added.

### HR 120 — stSysEnable (bitfield)

- 2026-12: bits 1-3 were split into one row per meaning. The 18kPV's 1 is "wait for the start threshold", not "time windows", so it
  has a name of ours. No rating changed.
- 2026-12: HR 120 bit 7 on the 18kPV was traced and stays low. HR 179 bit 9 is the selector the firmware uses.
- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 120 bit 0 on the 12000XP went from low to n/a (unused).
- 12000XP: DischgCtrlType value 2 went from conflict to low. The model's own sources agree that it doesn't exist, so it is a
  Modbus-PDF-only value.
- 2026-12: the 18kPV's ACChargeType value 1 was settled by a static trace of the AC-charge evaluator. Until then the LCD
  checkbox and the Modbus PDF's "by time" stood against each other.
- 2026-12, **corrected:** this file put the 18kPV's `Operating Mode` selector at VP `510E` bit 0 for both pages. The discharge
  page's is `510F` bit 0.
- 2026-12: the GridBOSS section was added.
