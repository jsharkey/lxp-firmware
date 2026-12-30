# Reactive power and frequency response

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP HR 125; 18kPV HR 92-93, 97, 124-125; 6000XP HR 125; XR 60 HR 92-97, 121, 124-125, 181-193.

**Also on this subject:**

- [diagnostics](diagnostics.md): IR 139 Reactive power
- [function-switches-2](function-switches-2.md): HR 179 b4 Volt-watt, enable

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | all | Power factor curve, lock-in voltage | The power factor curve starts above this grid voltage. **18kPV:** Acts only with the Italian grid rule (HR 0 bits 0-4 = 8, HR 1 bit 3 clear), so not on a US unit: with HR 59 = 2, reactive power starts above this voltage. **XR 60:** Used with HR 59 = 2 and grid type 8. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 93 | LockOutGridVForPFCurve | all | Power factor curve, lock-out voltage | The power factor curve stops below this grid voltage. **18kPV:** Acts only with the Italian grid rule (HR 0 bits 0-4 = 8, HR 1 bit 3 clear), so not on a US unit: with HR 59 = 2, reactive power stops below this voltage. **XR 60:** Used with HR 59 = 2 and grid type 8. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 94 | LockInPowerForQVCurve | all | Q(V) curve, lock-in power | The Q(V) curve starts above this output power. **18kPV:** Acts only with the Italian grid rule (HR 0 bits 0-4 = 8, HR 1 bit 3 clear), so not on a US unit: with HR 59 = 6 or 7, reactive power starts above this output power. **XR 60:** Used only with grid type 8. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 95 | LockOutPowerForQVCurve | all | Q(V) curve, lock-out power | The Q(V) curve stops below this output power. **18kPV:** Acts only with the Italian grid rule (HR 0 bits 0-4 = 8, HR 1 bit 3 clear), so not on a US unit: with HR 59 = 6 or 7, reactive power stops below this output power. **XR 60:** Used only with grid type 8. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 96 | DelayTimeForQVCurve | all | Q(V) curve, delay | How long the Q(V) curve waits before it responds. **18kPV:** With HR 1 bit 3 set (US), a smoothing time in seconds. With it clear, Q(V) waits this many mains cycles. **XR 60:** Seconds on the US version (HR 1 bit 3 on), as a filter. Otherwise a delay in mains cycles. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 97 | DelayTimeForOverFDerate | all | Over-frequency derating, delay | How slowly the active power follows a high grid frequency. **18kPV:** With HR 1 bit 3 set (US), a smoothing time of about 4 ms per count at 50 Hz. With it clear, a wait of 0.5 ms per count before the derating starts. **XR 60:** A filter that settles in about this many mains cycles. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 121 | Q2_QV | all | Q(V) curve, Q2 | The reactive power at an inner point of the Q(V) curve. The Modbus PDF gives 0.1 V, which doesn't fit what a write accepts. **18kPV:** The reactive power at the inner points of the Q(V) curve, HR 55 and HR 57. With HR 1 bit 3 set also the first point of the Q(P) curve (HR 59 = 2). **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 124 | OVFDerateEndPoint | all | Over-frequency derating, end | The grid frequency at which the derating ends. **XR 60:** Only for grid type 8. Others use the slope in HR 136. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 125 | SOCLowLimitForEPSDischg | all | Off-grid discharge cut-off SOC | Off grid, the battery stops discharging at this SOC. The voltage form is HR 100. | HMI trace |
| HR 181 | VoltWatt_V1 | all | Volt-watt curve, V1 | Above this grid voltage the output power falls. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 182 | VoltWatt_V2 | all | Volt-watt curve, V2 | The grid voltage at which the power has fallen to P2 (HR 184). **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 183 | VoltWatt_DelayTime | all | Volt-watt response time | How slowly the power follows the volt-watt curve. **18kPV:** Time to settle after a voltage change. 10000 is about 167 s at 60 Hz. The Modbus PDF says ms. **XR 60:** A filter that settles in about this many cycles. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 184 | VoltWatt_P2 | all | Volt-watt curve, P2 | The output power at V2. **18kPV:** The power at the voltage of HR 182. Above that the line goes on down to 0, so it isn't a lowest level as on the XR 60. HR 181-184 only work on a US grid setting; on others HR 57 and 58 set the line. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 185 | Vref_QV | all | Q(V) reference voltage | The centre voltage of the Q(V) curve. **18kPV:** The default is 2080 or 2400, by grid standard. **XR 60:** Only reported (SunSpec model 705). It doesn't move the curve. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 186 | Vref_filtertime | all | Q(V) reference filter time | The time constant with which the Q(V) reference voltage follows the grid. **18kPV:** Used with HR 59 = 7 on US units. It has settled after about this time. **XR 60:** Used only while HR 59 is 7. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 187 | Q3_QP | 12000XP, 18kPV, 6000XP | Q(P) curve, Q3 | The reactive power at the last point of the Q(P) curve (HR 191) and above. The Modbus PDF puts it in the Q(V) curve. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 187 | Q3_QV | XR 60 | Q(V) curve, Q3 | The reactive power at an inner point of the Q(V) curve, by the Modbus PDF. **XR 60:** It is the reactive power at the last point of the Q(P) curve, not of Q(V). | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 188 | Q4_QV | all | Q(V) curve, Q4 | The reactive power at the outer point of the Q(V) curve, by the Modbus PDF. **18kPV:** Stored, but nothing uses it: the curve has three points. **XR 60:** Changing it changed nothing: the Q(P) curve stops at the third point. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 189 | P1_QP | all | Q(P) curve, P1 | Power point P1 of the Q(P) curve, by the Modbus PDF. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 190 | P2_QP | all | Q(P) curve, P2 | Power point P2 of the Q(P) curve, by the Modbus PDF. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 191 | P3_QP | all | Q(P) curve, P3 | Power point P3 of the Q(P) curve, by the Modbus PDF. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 192 | P4_QP | all | Q(P) curve, P4 | Power point P4 of the Q(P) curve, by the Modbus PDF. **18kPV:** Stored, but nothing uses it: the curve has three points. **XR 60:** Changing it changed nothing: the Q(P) curve stops at the third point. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 193 | UVFIncreaseRatio | all | Under-frequency response, slope | How steeply the power rises as the frequency falls. **18kPV:** % of rated power per 0.6 Hz, as HR 136. The Modbus PDF says per Hz. **XR 60:** The Modbus PDF says per Hz. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

<!-- End of the generated part. -->

## Behavior

### HR 92-97 — reactive-power curve (PF / Q(V)) parameters

- **Only the 18kPV and the XR 60 serve these.** The 12000XP and 6000XP return a constant 0.
- **What they are for, by the Modbus PDF:** the lock-in/lock-out points and delays of the cos φ(P) and Q(V) grid-code curves,
  which set when the inverter trims power factor, or injects or absorbs reactive power, as grid voltage moves.
- **HR 97 is an active-power setting,** the delay of the over-frequency derate, despite this file's grouping.
- **HR 96 and 97 are in "main periods",** a unit the Modbus PDF doesn't define.
- **No model shows any of them on a screen.**

### HR 181-193 — volt-watt / Q(V) / Q(P) curves, under-frequency slope (not served on 12000XP)

- **Served only on the 18kPV and the XR 60.** The 12000XP and 6000XP return a constant 0 for all of HR 181-193.
- **They are grid-support curve settings:** volt-watt (HR 181-184), Q(V) (185-188), Q(P) (189-192) and the under-frequency loading
  slope (193). The volt-watt enable is `uFunctionEn2.VoltWattEn`, HR 179 bit 4
  ([function-switches-2](function-switches-2.md)).
- **The 18kPV's write limits differ from the Modbus PDF's** ([Conflicts](#conflicts)). The PDF's ranges are:

| reg | field | Modbus PDF unit | Modbus PDF range |
|---|---|---|---|
| HR 181 | VoltWatt_V1 | 0.1 V | 1.05-1.09 Vn, default 1.06 Vn |
| HR 182 | VoltWatt_V2 | 0.1 V | (V1 + 0.01 Vn)-1.10 Vn, default 1.10 Vn |
| HR 183 | VoltWatt_DelayTime | ms | 500-60000, default 10000 |
| HR 184 | VoltWatt_P2 | % | 0-200 |
| HR 185 | Vref_QV | 0.1 V | — |
| HR 186 | Vref_filtertime | s | 300-5000 |
| HR 187-188 | Q3_QV, Q4_QV | % | — |
| HR 189-192 | P1_QP-P4_QP | % | — |
| HR 193 | UVFIncreaseRatio | %Pm/Hz | 1-100 |

### HR 121-125 — Q2_QV / OVFDerateEnd / SOCLowLimitForEPS (Discharge Cut-off SOC)

- **HR 125 is on all three models**, in whole %. It is the SOC where off-grid battery discharge stops, and the SOC-mode
  counterpart of HR 100 `CutVoltForDischg`.
- **HR 125 must not exceed the on-grid cut-off, HR 105.** On the 12000XP and 6000XP it must also be ≤ HR 164.
- **HR 121 and HR 124 are served only on the 18kPV.** The 12000XP and 6000XP return a constant 0.
- **HR 121** is the reactive power, in %, at the two inner points of the Q(V) curve ([18kPV](#what-the-18kpv-does-with-hr-92-97-and-the-qv-curve)).
  **HR 124** is the end of the over-frequency derate that HR 115 `OVFDerateStartPoint` starts.
- **HR 122-123 are reserved:** they aren't in the published map.

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | — | — | — | no | n/a (not served) | — |
| HR 93 | LockOutGridVForPFCurve | — | — | — | no | n/a (not served) | — |
| HR 94 | LockInPowerForQVCurve | — | — | — | no | n/a (not served) | — |
| HR 95 | LockOutPowerForQVCurve | — | — | — | no | n/a (not served) | — |
| HR 96 | DelayTimeForQVCurve | — | — | — | no | n/a (not served) | — |
| HR 97 | DelayTimeForOverFDerate | — | — | — | no | n/a (not served) | — |
| HR 121 | Q2_QV | — | — | — | no | n/a (not served) | — |
| HR 124 | OVFDerateEndPoint | — | — | — | no | n/a (not served) | — |
| HR 125 | SOCLowLimitForEPSDischg | % | 1 | 0 | yes | very high | HMI 0-100; manual 0-90; Modbus 0-100; follows HR 105, HR 164; Monitor Center 0-90; EG4 Connect 0-90 (15) |
| HR 181 | VoltWatt_V1 | — | — | — | no | n/a (not served) | — |
| HR 182 | VoltWatt_V2 | — | — | — | no | n/a (not served) | — |
| HR 183 | VoltWatt_DelayTime | — | — | — | no | n/a (not served) | — |
| HR 184 | VoltWatt_P2 | — | — | — | no | n/a (not served) | — |
| HR 185 | Vref_QV | — | — | — | no | n/a (not served) | — |
| HR 186 | Vref_filtertime | — | — | — | no | n/a (not served) | — |
| HR 187 | Q3_QP | — | — | — | no | n/a (not served) | — |
| HR 188 | Q4_QV | — | — | — | no | n/a (not served) | — |
| HR 189 | P1_QP | — | — | — | no | n/a (not served) | — |
| HR 190 | P2_QP | — | — | — | no | n/a (not served) | — |
| HR 191 | P3_QP | — | — | — | no | n/a (not served) | — |
| HR 192 | P4_QP | — | — | — | no | n/a (not served) | — |
| HR 193 | UVFIncreaseRatio | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 92-97 — reactive-power curve (PF / Q(V)) parameters

> Firmware: `ceaa-07xx`.

- **Served from:** nothing. The getter returns a constant 0 for all six without reading RAM, so there is nothing to persist.
- **Shown as:** nothing: no screen and no label string.
- **Writes:** refused. Every value tried (21 from 0 to 0xffff, emulated `sub_0801f438`) gets exception 2 and changes no RAM.

#### Why these ratings

| field | basis |
|---|---|
| HR 92-97 | **n/a (not served):** constant 0 on `ceaa-07xx`, writes refused. Modbus PDF only (p.19-20). The 12000XP manual doesn't mention them (LCD §14 and Monitor Center §16, pp.65-72; searched: reactive, power factor, Q(V), lock-in); it has only the spec sheet's PF 0.99 (p.4) |

### HR 181-193 — volt-watt / Q(V) / Q(P) curves, under-frequency slope (not served on 12000XP)

- **Served from:** nothing. The getter returns a constant 0 without reading RAM (`reads=[]`). The 12000XP is off-grid (no export).
- **Shown as:** nothing. No Settings field is a grid-support curve, and the volt-watt enable (HR 179 bit 4) has no HMI field either.
- **Writes:** not tested. Whether one is dropped silently or refused isn't known.

**Why these ratings, n/a (not served):** constant 0 on ceaa-07xx, and the 12000XP manual is silent.

### HR 121-125 — Q2_QV / OVFDerateEnd / SOCLowLimitForEPS (Discharge Cut-off SOC)

- **HR 125 served from:** u8 `0x2000c8e4` (settings `+0x88`), raw; a persisted setting.
- **HR 125 shown as:** `Discharge Cut-off SOC :`, Settings › DisCharge p1/3 row 4 (Use SOC), whole %.
- **HR 125 writes:** the HMI editor (`sub_08009e00`) and the Modbus write (`sub_0801f596` @0x08020eba) have the same limits,
  min 0 and max `min(HR 105, HR 164, 100)`. In turn HR 105 and HR 164 must be ≥ HR 125, on the HMI and over Modbus.
- **HR 121-124:** the getter reads no RAM (`reads=[]`) and returns 0. They aren't settings that default to off; there is
  no backing field.
- **Our firmware** boots HR 125 at 0, not 15: a settings-defaults gap (T03/T12), listed as "known-diff: no HR default" in the
  T23 sweep ([`regsweep_expected.py`](../../../../tests/regsweep_expected.py)).

#### Why these ratings (HR 121-125)

| field | basis |
|---|---|
| HR 121, HR 124 | **n/a (not served):** constant 0 on ceaa-07xx, no HMI field, and the 12000XP manual doesn't mention them |
| HR 125 | **very high:** HMI `Discharge Cut-off SOC` in 1 % + 12000XP manual p.70 (§16.4: off-grid stop SOC, should be ≤ the on-grid cut-off) + Modbus PDF. **Range:** high on the rule (the Modbus PDF's "0-EOD" and the manual's "≤ on-grid" both match the firmware); conflict on the maximum ([Conflicts](#conflicts-hr-121-125)). **Default medium:** 15 %, from an unseeded render and the getter's boot value; no manual states it |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | V | 0.1 | 1 | no | medium | Modbus 0-3000; PDF 2300-3000 (2415) |
| HR 93 | LockOutGridVForPFCurve | V | 0.1 | 1 | no | medium | Modbus 0-3000; PDF 1500-3000 (2300) |
| HR 94 | LockInPowerForQVCurve | % | 1 | 0 | no | medium | Modbus 0-100 (20) |
| HR 95 | LockOutPowerForQVCurve | % | 1 | 0 | no | medium | Modbus 0-100 (5) |
| HR 96 | DelayTimeForQVCurve | s or mains cycles | 1 | 0 | no | medium | Modbus 0-65535; PDF 0-2000 (5) |
| HR 97 | DelayTimeForOverFDerate | 4 ms or 0.5 ms | 1 | 0 | no | medium | Modbus 0-1000 (0) |
| HR 121 | Q2_QV | — | — | — | no | medium | Modbus 0-80 (0) |
| HR 124 | OVFDerateEndPoint | Hz | 0.01 | 2 | no | medium | Modbus 5002-6700; follows HR 115; PDF 5000-5200 (6304) |
| HR 125 | SOCLowLimitForEPSDischg | % | 1 | 0 | yes | very high | manual 0-90; Modbus 0-90; follows HR 105; Monitor Center 0-90; EG4 Connect 0-90 (0) |
| HR 181 | VoltWatt_V1 | V | 0.1 | 1 | no | medium | Modbus 2520-2616; follows HR 182 (2544) |
| HR 182 | VoltWatt_V2 | V | 0.1 | 1 | no | medium | Modbus 2544-2640; follows HR 181 (2640) |
| HR 183 | VoltWatt_DelayTime | mains cycles | 1 | 0 | no | medium | Modbus 0-65535 (10) |
| HR 184 | VoltWatt_P2 | % | 1 | 0 | no | medium | Modbus 0-200 (20) |
| HR 185 | Vref_QV | V | 0.1 | 1 | no | n/a (unused) | Modbus 0-65535 (2400) |
| HR 186 | Vref_filtertime | s | 1 | 0 | no | medium | Modbus 0-8000; PDF 300-5000 (300) |
| HR 187 | Q3_QP | % | 1 | 0 | no | medium | Modbus 0-80 (0) |
| HR 188 | Q4_QV | % | 1 | 0 | no | n/a (unused) | Modbus 0-80 (44) |
| HR 189 | P1_QP | % | 1 | 0 | no | medium | Modbus 0-100 (0) |
| HR 190 | P2_QP | % | 1 | 0 | no | medium | Modbus 0-100 (50) |
| HR 191 | P3_QP | % | 1 | 0 | no | medium | Modbus 0-100 (100) |
| HR 192 | P4_QP | % | 1 | 0 | no | n/a (unused) | Modbus 0-100 (100) |
| HR 193 | UVFIncreaseRatio | %Pm/Hz | 1 | 0 | no | medium | Modbus 0-100; PDF 1-100 (20) |

<!-- End of the generated part. -->

### HR 92-97 — reactive-power curve (PF / Q(V)) parameters

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 92 98 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | served from | writes accepted | Modbus PDF range |
|---|---|---|---|
| HR 92 | u16 `0x20008984` | 0-3000 | 2300-3000 |
| HR 93 | u16 `0x20008986` | 0-3000 | 1500-3000 |
| HR 94 | u16 `0x20008988` | 0-100 | 0-100 |
| HR 95 | u16 `0x2000898a` | 0-100 | 0-100 |
| HR 96 | u16 `0x2000898c` | 0-65535 | 0-2000 |
| HR 97 | u16 `0x2000898e` | 0-1000 | 0-1000 |

- **Stored** in the settings struct. Writes above the accepted range are refused.
- **Shown as:** nothing. None of the `51xx` settings VPs reads `0x20008984`-`0x2000898f` (`tools/dwin_vp_trace.py --settings`),
  and the Advanced page's grid-regulation block shows only the trip levels.

#### What the 18kPV does with HR 92-97 and the Q(V) curve

✅ ARM frame builder and DSP parser, then the DSP's own functions, run together with `tools/settings18k.py dsp` on `FAAB-1Bxx` and
`FAAB-xx1C_Para075_20240619`. The method and the numbers are in [docs/70](../../../70-18kpv-settings-traced.md).

- **Q(V) curve (HR 59 = 6):** no reactive power between HR 55 and HR 57. From there it goes from HR 121 % at the inner points to HR 54 % at HR 56 (low voltage) and
  HR 58 (high voltage, opposite sign), and stays there beyond them.
- **HR 92 / 93** act only with HR 59 = 2, HR 1 bit 3 clear and HR 0 bits 0-4 = 8 (Italy's CEI 0-21): reactive power starts above HR 92 and stops below HR 93.
- **HR 94 / 95** act under the same grid rule with HR 59 = 6 or 7: Q(V) starts above HR 94 % output power and stops below HR 95 %.
- **HR 96** delays Q(V). With HR 1 bit 3 set (US) it is a filter that settles in about HR 96 seconds; with it clear, a wait of HR 96 mains cycles.
- **HR 97** delays the over-frequency derating. With HR 1 bit 3 set it is a filter of about 4 ms per count at 50 Hz; with it clear, a wait of
  (HR 97 + 1) × 0.5 ms, used for HR 0 bits 0-4 = 2, 3, 7-10 and 14-17.
- **So a US unit ignores HR 92-95.**

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 92-97 | **medium:** firmware trace + Modbus PDF; no LCD field. The 18kPV manual has no setting for them (searched: power factor, reactive, Q(V), cos φ, lock-in, derate, delay). It only gives the reactive adjust range ±0.8 on the spec sheet (p.1) and describes frequency-watt in general terms (p.29) |

### HR 181-193 — volt-watt / Q(V) / Q(P) curves, under-frequency slope (not served on 12000XP)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 181 194 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

| reg | field | served from |
|---|---|---|
| HR 181 | VoltWatt_V1 | `0x200089b8` |
| HR 182 | VoltWatt_V2 | `0x200089ba` |
| HR 183 | VoltWatt_DelayTime | `0x200089bc` |
| HR 184 | VoltWatt_P2 | `0x200089a9` |
| HR 185 | Vref_QV | `0x20008996` |
| HR 186 | Vref_filtertime | `0x20008998` |
| HR 187 | Q3_QV | `0x200089a4` |
| HR 188 | Q4_QV | `0x200089a5` |
| HR 189 | P1_QP | `0x2000899a` |
| HR 190 | P2_QP | `0x2000899b` |
| HR 191 | P3_QP | `0x2000899c` |
| HR 192 | P4_QP | `0x2000899d` |
| HR 193 | UVFIncreaseRatio | `0x200089a3` |

- **Shown as:** nothing. No LCD VP reads `0x20008996`-`0x200089bc` (every shadow filler, `trace18k.py`).
- **Writes:** the limits in the table were taken with the defaults loaded. HR 181 and HR 182 bound each other (V1 < V2), so
  HR 182's floor follows V1.

#### Why these ratings (18kPV, HR 181-193)

| field | basis |
|---|---|
| HR 181 | **medium.** Lux p.50 volt-watt `V1`: default 106 %Vnom, adjustable 105-109 %Vnom. At 240 V that is 254.4 V within 252.0-261.6 V, exactly the firmware's 2544 default and write window |
| HR 182 | **medium.** Lux p.50 volt-watt `V2`: default 1.10 Vn (264.0 V at 240 V, the firmware's 2640 default and ceiling), adjustable from 1.04 Vn. The firmware's 256.8 V floor follows V1, so Lux's 1.04 Vn floor can't be reached with the defaults loaded |
| HR 183 | **medium.** Lux p.50 volt-watt `Open Loop Response Time`: default 10 s, 0.5-60 s, the same window and default as the Modbus PDF. The firmware has the default but doesn't enforce the window |
| HR 184 | **medium.** Lux p.50 volt-watt `P2` = Pmin, the power at V2 (it should approach 0), listed as not adjustable: agrees on name and meaning. The firmware's 20 default and 0-200 writes go beyond Lux |
| HR 185 | **n/a (unused):** the only ARM code touching `0x20008996` is the grid-standard defaults `sub_08016d04`, plus the Modbus writer and serializer. The defaults code stores the constant 2080 or 2400 (208.0 / 240.0 V at 0.1 V: a hint at the unit, not proof). Two different values move no byte of any ARM → DSP config block 0-7 (`tools/dsppush18k.py`, HR 21 b1 control), and there is no LCD field ([rule](../provenance.md#never-used-fields-owner-decision-2026-12)). Lux p.47 Q(V) `Vref`, default 100 %Vnom, adjustable 95-105 %Vnom, agrees on name and meaning |
| HR 186 | **medium.** Lux p.47 Q(V) `Vref adjustment time constant` in s: default 300, 300-5000, as in the Modbus PDF |
| HR 187 | **medium:** Modbus PDF + run: the reactive power at and above the last point of the Q(P) curve, not of Q(V) ([docs/76](../../../76-raising-confidence.md)) |
| HR 188, HR 192 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): neither changes any output of the Q(P) curve, which has three points; the DSP stores HR 188 and never reads it ([docs/76](../../../76-raising-confidence.md)) |
| HR 189-193 | **medium.** No Lux entry matched |

Every medium rests on the firmware trace (served RAM, write limits) plus the Modbus PDF's name and unit. "Lux" is the
LXP-LB-US 12K manual (Rule 21 tables). The 18kPV manual has no volt-watt, Q(V) or Q(P) setting (searched: volt-watt, Q(V), Q(P),
reactive, under-frequency, Grid regulation). The Advanced-page figure on its p.50 shows only grid type, regulation, frequency,
reconnect time and the HV/LV/HF/LF trip points, and its only reactive-power mention is the spec table's ±0.8 adjust range.

### HR 121-125 — Q2_QV / OVFDerateEnd / SOCLowLimitForEPS (Discharge Cut-off SOC)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 121 126 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 121 | byte `0x200089a6` | — | — |
| HR 124 | u16 `0x200089be` | — | — |
| HR 125 | byte `0x200089a8` | `5132` low byte | discharge page (p22, p30) `Off-grid Cut-off(%)`, u8 3.0 |

- **HR 121 writes:** 0-80 (`tools/write6k.py --18kpv`).
- **HR 124 writes:** 5026-6700, and above the derate start (HR 115).
- **HR 125 writes:** 0 up to HR 105, so 0-10 with the defaults loaded (HR 105 default 10) and 0-90 at most. The portal figure of v2.4.2
  (p.52) gives 0-90 % too.

#### Why these ratings (18kPV, HR 121-125)

| field | basis |
|---|---|
| HR 121 | **medium:** firmware bounds + Modbus PDF name. The 0-80 byte is the same window as Q3/Q4 (HR 187/188), which fits a Q(V) point in %. The Lux LXP-LB-US 12K manual p.47 (Rule 21) has a Q(V) curve point `Q2`, default 0, in % of nameplate apparent power (−60 to 60): it agrees on the name and on a % unit, not on the Modbus PDF's 0.1 V. Lux's negative half has no firmware counterpart here |
| HR 124 | **medium:** firmware (default 52.00 Hz, bounds, and the HR 115 rule) + Modbus PDF |
| HR 125 | **very high:** LCD `Off-grid Cut-off(%)` in 1 % + 18kPV manual p.48 (Discharge Setting: the SOC where discharge stops off-grid; its figure shows the field next to `On-grid Cut-off(%)`) + Modbus PDF |

HR 121 and HR 124 have no LCD field: no `51xx` settings VP reads `0x200089a6` or `0x200089be`. The 18kPV manual doesn't mention
them (searched: Q(V), reactive, bus voltage, over-frequency, derate).

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | — | — | — | no | n/a (not served) | — |
| HR 93 | LockOutGridVForPFCurve | — | — | — | no | n/a (not served) | — |
| HR 94 | LockInPowerForQVCurve | — | — | — | no | n/a (not served) | — |
| HR 95 | LockOutPowerForQVCurve | — | — | — | no | n/a (not served) | — |
| HR 96 | DelayTimeForQVCurve | — | — | — | no | n/a (not served) | — |
| HR 97 | DelayTimeForOverFDerate | — | — | — | no | n/a (not served) | — |
| HR 121 | Q2_QV | — | — | — | no | n/a (not served) | — |
| HR 124 | OVFDerateEndPoint | — | — | — | no | n/a (not served) | — |
| HR 125 | SOCLowLimitForEPSDischg | % | 1 | 0 | yes | very high | manual 0-90; Modbus 0-100; follows HR 105, HR 164; EG4 Connect 0-90 (15) |
| HR 181 | VoltWatt_V1 | — | — | — | no | n/a (not served) | — |
| HR 182 | VoltWatt_V2 | — | — | — | no | n/a (not served) | — |
| HR 183 | VoltWatt_DelayTime | — | — | — | no | n/a (not served) | — |
| HR 184 | VoltWatt_P2 | — | — | — | no | n/a (not served) | — |
| HR 185 | Vref_QV | — | — | — | no | n/a (not served) | — |
| HR 186 | Vref_filtertime | — | — | — | no | n/a (not served) | — |
| HR 187 | Q3_QP | — | — | — | no | n/a (not served) | — |
| HR 188 | Q4_QV | — | — | — | no | n/a (not served) | — |
| HR 189 | P1_QP | — | — | — | no | n/a (not served) | — |
| HR 190 | P2_QP | — | — | — | no | n/a (not served) | — |
| HR 191 | P3_QP | — | — | — | no | n/a (not served) | — |
| HR 192 | P4_QP | — | — | — | no | n/a (not served) | — |
| HR 193 | UVFIncreaseRatio | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 92-97 — reactive-power curve (PF / Q(V)) parameters

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

- **Served from:** nothing. The getter returns a constant 0 for all six without reading RAM.
- **Shown as:** nothing. None is on the emulated segment LCD (`tools/seg6k.py`).

**Why these ratings (6000XP):** not served, so there is no factory field to rate.

### HR 181-193 — volt-watt / Q(V) / Q(P) curves, under-frequency slope (not served on 12000XP)

- **Served from:** nothing: a constant 0, no RAM read. Nothing on the emulated segment LCD (`tools/seg6k.py`).

**Why these ratings, n/a (not served):** constant 0 on ccaa-xx12xx.

### HR 121-125 — Q2_QV / OVFDerateEnd / SOCLowLimitForEPS (Discharge Cut-off SOC)

#### Where each register lives (6000XP)

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
| --- | --- | --- | --- | --- |
| HR 125 | SOCLowLimitForEPSDischg | byte `0x20006434` raw | `15` | p.42 setting 11 `CutOFF` cut-off SOC, default 15 % (= emulated code default 15) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 125 | SOCLowLimitForEPSDischg | setting 11 (area 3 (battery) shows the byte: seeded 1/2/37/86 → 1/2/37/86 %) |

**Writes** (`tools/write6k.py`): HR 125 accepts 0 % up to the lower of HR 105 and HR 164.

HR 121 and HR 124 aren't served (constant, no RAM read).

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 121, HR 124 | **n/a (not served):** constant 0 on ccaa-xx12xx |
| HR 125 | **very high:** LCD trace (setting 11) + 6000XP manual p.42 `CutOFF` + Modbus PDF. The manual's default matches the code's |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | V | 0.1 | 1 | no | medium | Modbus 0-3000 (2415) |
| HR 93 | LockOutGridVForPFCurve | V | 0.1 | 1 | no | medium | Modbus 0-3000 (2300) |
| HR 94 | LockInPowerForQVCurve | % | 1 | 0 | no | medium | Modbus 0-100 (20) |
| HR 95 | LockOutPowerForQVCurve | % | 1 | 0 | no | medium | Modbus 0-100 (5) |
| HR 96 | DelayTimeForQVCurve | s | 1 | 0 | no | medium | Modbus 0-65535 (5) |
| HR 97 | DelayTimeForOverFDerate | mains cycles | 1 | 0 | no | medium | Modbus 0-1000 (0) |
| HR 121 | Q2_QV | % | 1 | 0 | no | medium | Modbus 0-80, 100-180 (0) |
| HR 124 | OVFDerateEndPoint | Hz | 0.01 | 2 | no | medium | Modbus 5002-6700; follows HR 115 (6304) |
| HR 125 | SOCLowLimitForEPSDischg | % | 1 | 0 | no | high | Modbus 0-100; follows HR 105; EG4 Connect 0-90 (0) |
| HR 181 | VoltWatt_V1 | V | 0.1 | 1 | no | medium | Modbus 2520-2616; follows HR 182 (2544) |
| HR 182 | VoltWatt_V2 | V | 0.1 | 1 | no | medium | Modbus 2544-2640; follows HR 181 (2640) |
| HR 183 | VoltWatt_DelayTime | mains cycles | — | — | no | medium | Modbus 0-65535 (10) |
| HR 184 | VoltWatt_P2 | % | 1 | 0 | no | medium | Modbus 0-200 (20) |
| HR 185 | Vref_QV | V | 0.1 | 1 | no | medium | Modbus 0-65535 (2400) |
| HR 186 | Vref_filtertime | s | 1 | 0 | no | medium | Modbus 0-8000 (300) |
| HR 187 | Q3_QV | % | 1 | 0 | no | medium | Modbus 0-80, 100-180 (0) |
| HR 188 | Q4_QV | % | 1 | 0 | no | low | Modbus 0-80 (44) |
| HR 189 | P1_QP | % | 1 | 0 | no | medium | Modbus 0-100 (0) |
| HR 190 | P2_QP | % | 1 | 0 | no | medium | Modbus 0-100 (50) |
| HR 191 | P3_QP | % | 1 | 0 | no | medium | Modbus 0-100 (100) |
| HR 192 | P4_QP | % | 1 | 0 | no | n/a (unused) | Modbus 0-100 (100) |
| HR 193 | UVFIncreaseRatio | % of rated power per 0.6 Hz | — | — | no | medium | Modbus 0-100 (20) |

<!-- End of the generated part. -->

### HR 92-97 — reactive-power curve (PF / Q(V)) parameters

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 92 | `0x2000d608` u16 |
| HR 93 | `0x2000d60a` u16 |
| HR 94 | `0x2000d60c` u16 |
| HR 95 | `0x2000d60e` u16 |
| HR 96 | `0x2000d610` u16 |
| HR 97 | `0x2000d612` u16 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 92 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py reactive`): in mode 2 with grid type 8 the curve starts only above this grid voltage, 0.1 V |
| HR 93 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py response`): with HR 59 = 2 and grid type 8, the mode starts above HR 92 and stops below this voltage |
| HR 94, HR 95 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py response`): with grid type 8, the Q(V) modes start when the output passes HR 94 % and stop below HR 95 %. Other grid types ignore both |
| HR 96 unit | **medium:** seconds on the US version, otherwise mains cycles, both run ([docs/76](../../../76-raising-confidence.md)) |
| HR 96 | **medium name, low unit:** black-box on the ARM and DSP together (`tools/xr60_behave.py response`): it delays Q(V) by that many calls, one per mains cycle, and the ARM's SunSpec table turns it into seconds as mains cycles too (300 = 5.00 s at 60 Hz, 6.00 s at 50 Hz). With bit 3 of the DSP's system type set it is a filter that settles in about that many **seconds** instead, so the unit depends on the grid standard |
| HR 97 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py response`): a filter 1/(1 + HR 97/5) on the frequency-derating limit, run once per mains cycle, so it settles in about HR 97 cycles. For grid type 8 it is read as a plain delay (📖) |

### HR 181-193 — volt-watt / Q(V) / Q(P) curves, under-frequency slope (not served on 12000XP)

#### Where each register lives (XR 60, HR 181-193)

| reg | served from |
|---|---|
| HR 181 | `0x2000d63c` u16 |
| HR 182 | `0x2000d63e` u16 |
| HR 183 | `0x2000d640` u16 |
| HR 184 | `0x2000d62d` u8 |
| HR 185 | `0x2000d61a` u16 |
| HR 186 | `0x2000d61c` u16 |
| HR 187 | `0x2000d628` u8 |
| HR 188 | `0x2000d629` u8 |
| HR 189 | `0x2000d61e` u8 |
| HR 190 | `0x2000d61f` u8 |
| HR 191 | `0x2000d620` u8 |
| HR 192 | `0x2000d621` u8 |
| HR 193 | `0x2000d627` u8 |

#### Why these ratings (XR 60, HR 181-193)

| field | basis |
|---|---|
| HR 181, HR 182 | **medium:** limits of 252.0-264.0 V are 105-110 % of the 240 V output, where a volt-watt curve sits |
| HR 183 unit | **medium:** mains cycles, run: it is a filter that settles in about that many ([docs/76](../../../76-raising-confidence.md)) |
| HR 183 | **medium name, low unit:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): slows the Volt-Watt response. The DSP uses it as a filter, not a plain delay, so the ms is not confirmed |
| HR 184 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): the power limit at HR 182, % of rated power; it falls in a straight line from 100 % at HR 181 |
| HR 185 | **medium:** black-box on the ARM (`tools/xr60_trace.py armonly`): the SunSpec Volt-VAr model (705) reports it as VRef in % of the nominal grid voltage (2300 at 240.0 V = 95 %), which gives the 0.1 V scale. The DSP never gets it, so it does not move the curve |
| HR 186 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py response`): with HR 59 = 7 the DSP holds each new reference voltage for exactly this many seconds |
| HR 187 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py reactive`): the reactive power at the last point of the Q(P) curve, % of rated power |
| HR 192 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): it reaches the DSP, which keeps nothing of it ([docs/76](../../../76-raising-confidence.md)) |
| HR 188 | **low:** Modbus PDF only. They reach the DSP, but changing them changed nothing: its Q(P) curve stops at the third point |
| HR 189, HR 190, HR 191 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py reactive`): the load points of the Q(P) curve, % of rated power. The matching reactive powers are HR 121, HR 54 and HR 187 |
| HR 193 unit | **medium:** % of rated power per 0.6 Hz, as HR 136 ([docs/76](../../../76-raising-confidence.md)) |
| HR 193 | **medium name, low unit:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): sets the under-frequency slope below HR 134, with the same odd unit as HR 136: 20 gives about 33 % of rated power per Hz |

### HR 121-125 — Q2_QV / OVFDerateEnd / SOCLowLimitForEPS (Discharge Cut-off SOC)

#### Where each register lives (XR 60, HR 121-125)

| reg | served from |
|---|---|
| HR 121 | `0x2000d62a` u8 |
| HR 124 | `0x2000d642` u16 |
| HR 125 | `0x2000d62c` u8 |

#### Why these ratings (XR 60, HR 121-125)

| field | basis |
|---|---|
| HR 121 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py reactive`): the reactive power, in % of rated power, at the two inner points of the Q(V) curve |
| HR 124 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py response`): for grid type 8, power falls in a straight line from HR 115 and reaches full charging at this frequency. Other grid types use the slope in HR 136 |
| HR 125 | **high:** EG4 Connect (XR 60) has "Off-Grid Cut-Off" here. Also percentage limits, capped by HR 105 (the on-grid cut-off) |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 92 | LockInGridVForPFCurve | — | — | — | no | n/a (inherited) | Modbus 0-3000 (0) |
| HR 93 | LockOutGridVForPFCurve | — | — | — | no | n/a (inherited) | Modbus 0-3000 (0) |
| HR 94 | LockInPowerForQVCurve | — | — | — | no | n/a (inherited) | Modbus 0-100 (0) |
| HR 95 | LockOutPowerForQVCurve | — | — | — | no | n/a (inherited) | Modbus 0-100 (0) |
| HR 96 | DelayTimeForQVCurve | — | — | — | no | n/a (inherited) | Modbus 0-65535 (5) |
| HR 97 | DelayTimeForOverFDerate | — | — | — | no | n/a (inherited) | Modbus 0-1000 (0) |
| HR 121 | Q2_QV | — | — | — | no | n/a (inherited) | Modbus 0-80 (0) |
| HR 124 | OVFDerateEndPoint | — | — | — | no | n/a (inherited) | Modbus 6005-6700 (6304) |
| HR 125 | SOCLowLimitForEPSDischg | — | — | — | no | n/a (inherited) | Modbus 0-10 (0) |
| HR 181 | VoltWatt_V1 | — | — | — | no | n/a (inherited) | Modbus 2520-2616 (2544) |
| HR 182 | VoltWatt_V2 | — | — | — | no | n/a (inherited) | Modbus 2568-2640 (2640) |
| HR 183 | VoltWatt_DelayTime | — | — | — | no | n/a (inherited) | Modbus 0-65535 (10) |
| HR 184 | VoltWatt_P2 | — | — | — | no | n/a (inherited) | Modbus 0-200 (20) |
| HR 185 | Vref_QV | — | — | — | no | n/a (inherited) | Modbus 0-65535 (2400) |
| HR 186 | Vref_filtertime | — | — | — | no | n/a (inherited) | Modbus 0-8000 (300) |
| HR 187 | Q3_QV | — | — | — | no | n/a (inherited) | Modbus 0-80 (0) |
| HR 188 | Q4_QV | — | — | — | no | n/a (inherited) | Modbus 0-80 (44) |
| HR 189 | P1_QP | — | — | — | no | n/a (inherited) | Modbus 0-100 (0) |
| HR 190 | P2_QP | — | — | — | no | n/a (inherited) | Modbus 0-100 (50) |
| HR 191 | P3_QP | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) |
| HR 192 | P4_QP | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) |
| HR 193 | UVFIncreaseRatio | — | — | — | no | n/a (inherited) | Modbus 0-100 (20) |

<!-- End of the generated part. -->

### HR 92-97 — reactive-power curve (PF / Q(V)) parameters

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

### HR 181-193 — volt-watt / Q(V) / Q(P) curves, under-frequency slope (not served on 12000XP)

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS, HR 181-193)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

### HR 121-125 — Q2_QV / OVFDerateEnd / SOCLowLimitForEPS (Discharge Cut-off SOC)

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS, HR 121-125)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### HR 92-97 — reactive-power curve (PF / Q(V)) parameters

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 92 LockInGridVForPFCurve | Modbus PDF p.19 | `LockInGridVForPFCurve` | cos φ(P) curve lock-in voltage, 0.1 V, 2300-3000 |
| HR 93 LockOutGridVForPFCurve | Modbus PDF p.19 | `LockOutGridVForPFCurve` | cos φ(P) curve lock-out voltage, 0.1 V, 1500-3000 |
| HR 94 LockInPowerForQVCurve | Modbus PDF p.19 | `LockInPowerForQVCurve` | Q(V) lock-in power, %, 0-100 |
| HR 95 LockOutPowerForQVCurve | Modbus PDF p.20 | `LockOutPowerForQVCurve` | Q(V) lock-out power, %, 0-100 |
| HR 96 DelayTimeForQVCurve | Modbus PDF p.20 | `DelayTimeForQVCurve` | Q(V) time delay, "main period", 0-2000 |
| HR 97 DelayTimeForOverFDerate | Modbus PDF p.20 | `DelayTimeForOverFDerate` | delay before over-frequency load reduction, "main period", 0-1000 |
| HR 92-97 | others | — | silent (no screen on any model; no manual, Lux or Monitor Center entry) |

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: HR 92 LockInGridVForPFCurve, HR 93 LockOutGridVForPFCurve, HR 94 LockInPowerForQVCurve, HR 95 LockOutPowerForQVCurve, HR 96 DelayTimeForQVCurve, HR 97 DelayTimeForOverFDerate.

#### Trace evidence (12000XP)

- **Modbus end:** holding getter `sub_0801d48c` cases 92-97 read no RAM (`reads=[]`). Boot and probe both give 0
  (`/home/user/trace/hr_ram.txt`). With no RAM there is nothing for `tools/ramxref.py` to cross-reference.
- **Factory vs ours:** both read 0 at boot, so the group is in the "match" bucket of the
  [T23 scoreboard](../regsweep-scoreboard.md) ([`regsweep_expected.py`](../../../../tests/regsweep_expected.py)). That match is only
  0 == 0. Our firmware doesn't carry these in its persistence map ([`settings_map.h`](../../../../include/inv/settings_map.h)).
- **HMI end and render check:** none, as there is no screen.
- **No link to a grid-standard setting is traced.** HR 16 is `Language` by the Modbus PDF.

### HR 181-193 — volt-watt / Q(V) / Q(P) curves, under-frequency slope (not served on 12000XP)

#### Labels by source (HR 181-193)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 181 VoltWatt_V1 | Modbus PDF p.25 | `VoltWatt_V1` | volt-watt V1, 0.1 V, 1.05-1.09 Vn, default 1.06 Vn |
|  | Lux LXP-LB-US 12K manual p.50 (18kPV) | `V1` (Voltage-Watt table) | voltage above which output power follows the grid voltage; default 106 %Vnom, 105-109 %Vnom |
| HR 182 VoltWatt_V2 | Modbus PDF p.25 | `VoltWatt_V2` | volt-watt V2, 0.1 V, from V1 + 0.01 Vn up to 1.10 Vn, default 1.10 Vn |
|  | Lux LXP-LB-US 12K manual p.50 (18kPV) | `V2` (Voltage-Watt table) | second curve voltage, default 1.1 Un, 1.04-1.10 Vn |
| HR 183 VoltWatt_DelayTime | Modbus PDF p.25 | `VoltWatt_DelayTime` | volt-watt delay, 500-60000 ms, default 10000 ms |
|  | Lux LXP-LB-US 12K manual p.50 (18kPV) | `Open Loop Response Time` (Voltage-Watt table) | default 10 s, 0.5-60 s |
| HR 184 VoltWatt_P2 | Modbus PDF p.25 | `VoltWatt_P2` | volt-watt P2, %, 0-200 |
|  | Lux LXP-LB-US 12K manual p.50 (18kPV) | `P2` (Voltage-Watt table) | the minimum power at V2, which should be near 0; not adjustable |
| HR 185 Vref_QV | Modbus PDF p.25 | `Vref_QV` | Q(V) reference voltage, 0.1 V |
|  | Lux LXP-LB-US 12K manual p.47 (18kPV) | `Vref` (Q(V) table) | default 100 %Vnom, 95-105 %Vnom |
| HR 186 Vref_filtertime | Modbus PDF p.25 | `Vref_filtertime` | reference filter time, s, 300-5000 |
|  | Lux LXP-LB-US 12K manual p.47 (18kPV) | `Vref adjustment time constant` (Q(V) table) | default 300 s, 300-5000 s |
| HR 187 Q3_QV | Modbus PDF p.26 | `Q3_QV` | Q(V) point Q3, % |
|  | Lux LXP-LB-US 12K manual p.47 (18kPV) | `Q3` (Q(V) table) | reactive power at V3, default 0, ±60 % of nameplate apparent power |
| HR 188 Q4_QV | Modbus PDF p.26 | `Q4_QV` | Q(V) point Q4, % |
|  | Lux LXP-LB-US 12K manual p.47 (18kPV) | `Q4` (Q(V) table) | reactive power at V4, default 44 % of nameplate apparent power, ±60 %; same magnitude as Q1 |
| HR 189 P1_QP | Modbus PDF p.26 | `P1_QP` | Q(P) point P1, % |
| HR 190 P2_QP | Modbus PDF p.26 | `P2_QP` | Q(P) point P2, % |
| HR 191 P3_QP | Modbus PDF p.26 | `P3_QP` | Q(P) point P3, % |
| HR 192 P4_QP | Modbus PDF p.26 | `P4_QP` | Q(P) point P4, % |
| HR 193 UVFIncreaseRatio | Modbus PDF p.26 | `UVFIncreaseRatio` | under-frequency loading slope, %Pm/Hz, 1-100 |
| HR 181-193 | others | — | silent (no screen on any model; no EG4 manual or Monitor Center entry) |

The Monitor Center is silent on HR 181-193.

#### Trace evidence (12000XP, HR 181-193)

- **Modbus end:** HR getter `sub_0801d48c` cases 181-193 read no RAM and return 0 (`tools/reg_ram_trace.py hr 181 194`).
- **HMI end:** none of the 122 Settings field-table entries (`0x200008d0`) is a volt-watt / Q(V) / Q(P) field.

#### Names and terminology

- Modbus PDF HR 183's unit cell reads "Main cnt" next to the ms range — a table-layout artefact; the range/default are in ms.

#### Conflicts

Where the 18kPV firmware's write limits differ from the Modbus PDF (p.25-26):

- **HR 183:** the PDF says 500-60000 ms; the firmware accepts any word.
- **HR 186:** the PDF and Lux say 300-5000 s; the firmware accepts 0-8000.
- **HR 193:** the PDF says 1-100; the firmware accepts 0-100.

### HR 121-125 — Q2_QV / OVFDerateEnd / SOCLowLimitForEPS (Discharge Cut-off SOC)

#### Labels by source (HR 121-125)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 121 Q2_QV | Modbus PDF p.21 | `BusVoltHighEE Q2_QV` | no description; unit printed `0.1V %`, 4500-5500 |
|  | Lux LXP-LB-US 12K manual p.47 (18kPV) | `Q2` | Rule 21 volt-var curve point, % of nameplate apparent power, −60 to 60, default 0 |
| HR 124 OVFDerateEndPoint | Modbus PDF p.21 | `OVFDerateEndPoint` | over-frequency load-reduction end point, 0.01 Hz, 5000-5200 |
|  | others | — | silent (no screen, no manual entry) |
| HR 125 SOCLowLimitForEPSDischg | Modbus PDF p.21 | `SOCLowLimitForEPSDischg` | SOC low limit for EPS discharge, %, 0 to EOD |
|  | 12000XP HMI | `Discharge Cut-off SOC :` Settings › DisCharge p1/3 (Use SOC) | whole %, default 15 |
|  | 18kPV LCD | `Off-grid Cut-off(%)` discharge page (p22, p30) | whole % entry |
|  | 18kPV manual p.48; LCD Menu Map | `Off-grid Cut-off (%)` / `Off-Grid Cut-off (%)/(V)` | SOC where discharge stops off grid |
|  | 6000XP LCD | setting 11, area 3 | whole % |
|  | 6000XP manual p.42 | setting 11 `CutOFF` | cut-off SOC from 0 up to the on-grid EOD SOC, default 15 % |
|  | Monitor Center Overview p.25, p.37; 18kPV manual v2.4.2 p.46, p.52 | `Off-Grid Cut-Off SOC(%)/Volt(V)` | battery stops discharging below this point while off grid |
|  | Monitor Center: 12000XP manual §16 p.70; 6000XP manual v1.6.3 p.26, p.31 | `Discharge Cut-off SOC(%)` | off-grid stop SOC, ≤ the on-grid cut-off, 0-90 %; 12000XP adds force-charge 3 %, resume after 5 % |

| field | our description vs the Monitor Center |
|---|---|
| HR 125 SOCLowLimitForEPSDischg | adds: the HR 105 / HR 164 bounds and the code; corrects: the 12000XP firmware's ceiling is 100 %, not 90 %. The 12000XP chapter's force-charge/resume rule maps to HR 253, not this register |

The Monitor Center is silent on: HR 121 Q2_QV, HR 124 OVFDerateEndPoint.

#### Trace evidence (12000XP, HR 121-125)

- **Modbus end:** HR getter `sub_0801d48c` reads `0x2000c8e4` (settings `+0x88`, u8, raw).
- **HMI end:** editor `sub_08009e00` points the u8 cursor `0x2000d8b4` at `+0x88`, menu object `0x20000e9c` = label `Discharge Cut-off SOC :` (labels set in `sub_08005830`).
- **Render check:** seeded `0x2000c8e4 = 12` → `Discharge Cut-off SOC : 12%` on Settings › DisCharge p1 (Use SOC).

#### Names and terminology (HR 121-125)

- Modbus PDF "SOC low limit for **EPS** discharge" vs 12000XP HMI/manual "**Discharge Cut-off** SOC" and 18kPV LCD/manual "**Off-grid Cut-off(%)**" — same setting. Its volt sibling `Discharge Cut-off Volt` is HR 100 `CutVoltForDischg` (seeded `0x2000c8de = 431` → `43.1V`).
- The 12000XP manual's resume behaviour for this cut-off ("force charge 3 %, restore after 5 %") corresponds on the 07 image to the HMI `Recovery Threshold SOC` (served by HR 253, default 10 %), see [discharge-limits](discharge-limits.md).

#### Conflicts (HR 121-125)

- **HR 125 range (12000XP):** the 12000XP manual (p.70) says 0-90 %, the firmware accepts up to 100. The `≤ HR 164` bound
  appears in no document.
- **HR 121 unit (18kPV), settled 2026-12 as % of rated power:** the Modbus PDF (p.21) prints `0.1V %` with a range of 4500-5500, which is ambiguous. The firmware's
  0-80 byte and the Lux manual point to %.
- **HR 124 range (18kPV):** the Modbus PDF (p.21) says 5000-5200, the firmware accepts 5026-6700.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

### HR 92-97 — reactive-power curve (PF / Q(V)) parameters

- **Whole-surface parity (T23):** HR 92-97 are read on both images from one seeded
  state and diffed in [`test_regsweep.py`](../../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../../tests/regsweep_expected.py) — they land in the
  **match** bucket (ours == factory == 0 at boot). No focused write-semantics/persistence
  vector yet (they are off by default and grid-code-gated); add one with the grid-code
  work if a standard that drives the reactive curve is wired (hand-off).

### HR 181-193 — volt-watt / Q(V) / Q(P) curves, under-frequency slope (not served on 12000XP)

- **No test yet.**

### HR 121-125 — Q2_QV / OVFDerateEnd / SOCLowLimitForEPS (Discharge Cut-off SOC)

- **Whole-surface parity (T23):** HR 121-125 are read on both images and diffed in
  [`test_regsweep.py`](../../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../../tests/regsweep_expected.py): HR 125 is a tracked
  **known-diff: no-default** (ours boots 0), HR 121/124 match at 0. Adding HR 125 to the
  T03 persistence vectors (EPS low-SOC floor) is the natural follow-on.

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): the XR 60 settings that the app has went from medium to high.

### HR 92-97 — reactive-power curve (PF / Q(V)) parameters

- 2026-12: 12000XP HR 92-97 went from low to n/a (not served): proven to read a constant 0 whatever the state, and to refuse writes.
- **Corrected:** the field names here used to be placeholders with no units. The names, units and ranges are now the Modbus PDF's
  (p.19-20).
- **Corrected:** the 12000XP's 0 was described as a persisted grid-code setpoint, off by default and selected by an
  `OutputStandard` in HR 16, and as a settings-defaults gap (T03/T12) in our firmware. The trace shows constants with nothing
  to persist.
- 2026-12: the GridBOSS section was added.

### HR 181-193 — volt-watt / Q(V) / Q(P) curves, under-frequency slope (not served on 12000XP)

- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 185 on the 18kPV went from medium to n/a (unused).
- 2026-12: the GridBOSS section was added.

### HR 121-125 — Q2_QV / OVFDerateEnd / SOCLowLimitForEPS (Discharge Cut-off SOC)

- **Corrected:** HR 121 and HR 124 on the 12000XP were described as "default-off params"; the getter shows no backing field.
- 2026-12: the GridBOSS section was added.
