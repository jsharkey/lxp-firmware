# Grid protection

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP HR 46-53; 18kPV HR 23-43, 46-47, 50-51, 57, 59-61; 6000XP IR 71-75, HR 23-40, 42-53, 59-62; XR 60 HR 23-62; GridBOSS HR 24.

**Also on this subject:**

- [diagnostics](diagnostics.md): HR 242 Neutral fault voltage limit
- [function-switches](function-switches.md): HR 21 b1 Over-frequency derating; HR 21 b2 Demand response (DRMS); HR 21 b3 Low-voltage ride-through; HR 21 b4 Anti-islanding; HR 21 b5 Neutral detection; HR 21 b6 Soft start on the grid; HR 21 b13 Ground-fault detection; HR 21 b14 DC-injection check
- [function-switches-2](function-switches-2.md): HR 179 b5 Trip-time unit

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 71 b0-3 | AutoTestStart | Self-test started | Whether the grid-protection self-test has been started. 0 = no; 1 = yes. **18kPV:** Runs only with grid codes 8 and 18 (HR 0 bits 0-4) or in factory mode, so it reads 0 on a US unit. **12000XP/6000XP:** Always 0. | firmware trace |
| IR 71 b4-7 | ubAutoTestStatus | Self-test status | How the grid-protection self-test stands. The codes are the Modbus PDF's, and the firmware uses them. 0 = waiting; 1 = testing; 2 = failed; 3 = voltage test passed; 4 = frequency test passed; 5 = passed. **18kPV:** Runs only with grid codes 8 and 18 (HR 0 bits 0-4) or in factory mode, so it reads 0 on a US unit. **12000XP/6000XP:** Always 0. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 71 b8-11 | ubAutoTestStep | Self-test step | Which trip point the self-test is on: a voltage (V) or frequency (F) limit, low (L) or high (H). The codes are the Modbus PDF's and aren't traced. 1 = V1L; 2 = V1H; 3 = F1L; 4 = F1H; 5 = V2L; 6 = V2H; 7 = F2L; 8 = F2H. **18kPV:** Runs only with grid codes 8 and 18 (HR 0 bits 0-4) or in factory mode, so it reads 0 on a US unit. **12000XP/6000XP:** Always 0. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 72 | wAutoTestLimit | Self-test limit | Trip limit of the current step. The unit follows the step (IR 71 bits 8-11). **18kPV:** Starts at the limit in the settings and moves toward the measured value by 2.0 V or 0.10 Hz a step. Runs only with grid codes 8 and 18 (HR 0 bits 0-4) or in factory mode, so it reads 0 on a US unit. **XR 60:** Starts at the step's trip limit and moves toward the grid value. **12000XP/6000XP:** Always 0. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 73 | uwAutoTestDefaultTime | Self-test set trip time | Set trip time of the current step, copied from the step's holding register. **18kPV:** In 0.01 s, not the Modbus PDF's ms. Runs only with grid codes 8 and 18 (HR 0 bits 0-4) or in factory mode, so it reads 0 on a US unit. **XR 60:** In 0.01 s, not the Modbus PDF's ms. **12000XP/6000XP:** Always 0. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 74 | uwAutoTestTripValue | Self-test trip value | The value at which the step tripped. The unit follows the step (IR 71 bits 8-11). **18kPV:** The grid voltage or frequency at the trip. Runs only with grid codes 8 and 18 (HR 0 bits 0-4) or in factory mode, so it reads 0 on a US unit. **XR 60:** The grid value at the trip. **12000XP/6000XP:** Always 0. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 75 | uwAutoTestTripTime | Self-test trip time | How long the step took to trip. **18kPV:** Latched from a 1 ms counter at the trip. Runs only with grid codes 8 and 18 (HR 0 bits 0-4) or in factory mode, so it reads 0 on a US unit. **12000XP/6000XP:** Always 0. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 23 | ConnectTime | Grid connect delay | How long the grid must stay within its limits (HR 25-28) before the unit first connects. **12000XP:** Not used: the DSP in this firmware never takes the value. **6000XP:** From App 0x0D. App 0x15 accepts 1-65535, with default 1. Not published: the owner's decision. The DSP uses it from version 0x14, with HR 0 bits 0-4 at 3 or 4. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 24 | ReconnectTime | Grid reconnect delay | How long the unit waits after a grid trip before it connects again. **12000XP:** Not used: the DSP in this firmware never takes the value. **6000XP:** Up to App 0x0C this register is another setting, 0-100 %. App 0x15 accepts 1-65535, with default 1. Not published: the owner's decision. The DSP uses it from version 0x14, with HR 0 bits 0-4 at 3 or 4. **GridBOSS:** App 0x13 stores it but doesn't use it. | HMI trace |
| HR 25 | GridVoltConnLow | Grid connect voltage, low | The grid voltage must be above this for the unit to connect. **18kPV:** On a US unit (HR 1 bit 3 set) the highest value is 239.9 V, or 207.9 V with HR 205 = 1 and 219.9 V with 5. Only for connecting; the value itself is refused. **XR 60:** On a US unit (HR 1 bit 3 set) the highest value is 239.9 V, or 207.9 V with HR 205 = 1 and 219.9 V with 5. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 26 | GridVoltConnHigh | Grid connect voltage, high | The grid voltage must be below this for the unit to connect. **18kPV:** On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. Only for connecting; the value itself is refused. **XR 60:** On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 27 | GridFreqConnLow | Grid connect frequency, low | The grid frequency must be above this for the unit to connect. **18kPV:** Only for connecting; the value itself is accepted. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 28 | GridFreqConnHigh | Grid connect frequency, high | The grid frequency must be below this for the unit to connect. **18kPV:** Only for connecting; the value itself is accepted. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 29 | GridVoltLimit1Low | Grid under-voltage trip point, level 1 | The unit trips when the voltage stays below this for the level 1 trip time (HR 31). **18kPV:** On a US unit (HR 1 bit 3 set) the highest value is 239.9 V, or 207.9 V with HR 205 = 1 and 219.9 V with 5. **XR 60:** On a US unit (HR 1 bit 3 set) the highest value is 239.9 V, or 207.9 V with HR 205 = 1 and 219.9 V with 5. **GridBOSS:** The range is with the defaults loaded. | HMI trace |
| HR 30 | GridVoltLimit1High | Grid over-voltage trip point, level 1 | The unit trips when the voltage stays above this for the level 1 trip time (HR 32). **18kPV:** On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. **XR 60:** On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. **GridBOSS:** The range is with the defaults loaded. | HMI trace |
| HR 31 | GridVoltLimit1LowTime | Grid under-voltage trip time, level 1 | How long the voltage must stay past the level 1 trip point (HR 29) before the unit trips. **12000XP:** Its unit isn't known. **6000XP:** Its unit isn't known. **XR 60:** 0.1 s with HR 179 bit 5 set. **GridBOSS:** 0.1 s with HR 179 bit 5 set. | HMI trace |
| HR 32 | GridVoltLimit1HighTime | Grid over-voltage trip time, level 1 | How long the voltage must stay past the level 1 trip point (HR 30) before the unit trips. **12000XP:** Its unit isn't known. **6000XP:** Its unit isn't known. **XR 60:** 0.1 s with HR 179 bit 5 set. **GridBOSS:** 0.1 s with HR 179 bit 5 set. | HMI trace |
| HR 33 | GridVoltLimit2Low | Grid under-voltage trip point, level 2 | The unit trips when the voltage stays below this for the level 2 trip time (HR 35). **GridBOSS:** The range is with the defaults loaded. | HMI trace |
| HR 34 | GridVoltLimit2High | Grid over-voltage trip point, level 2 | The unit trips when the voltage stays above this for the level 2 trip time (HR 36). **GridBOSS:** The range is with the defaults loaded. | HMI trace |
| HR 35 | GridVoltLimit2LowTime | Grid under-voltage trip time, level 2 | How long the voltage must stay past the level 2 trip point (HR 33) before the unit trips. **12000XP:** Its unit isn't known. **6000XP:** Its unit isn't known. **XR 60:** 0.1 s with HR 179 bit 5 set. **GridBOSS:** 0.1 s with HR 179 bit 5 set. | HMI trace |
| HR 36 | GridVoltLimit2HighTime | Grid over-voltage trip time, level 2 | How long the voltage must stay past the level 2 trip point (HR 34) before the unit trips. **12000XP:** Its unit isn't known. **6000XP:** Its unit isn't known. **XR 60:** 0.1 s with HR 179 bit 5 set. **GridBOSS:** 0.1 s with HR 179 bit 5 set. | HMI trace |
| HR 37 | GridVoltLimit3Low | Grid under-voltage trip point, level 3 | The unit trips when the voltage stays below this for the level 3 trip time (HR 39). **GridBOSS:** Also the lowest generator voltage that is accepted. The range is with the defaults loaded. | HMI trace |
| HR 38 | GridVoltLimit3High | Grid over-voltage trip point, level 3 | The unit trips when the voltage stays above this for the level 3 trip time (HR 40). **GridBOSS:** Also the highest generator voltage that is accepted. The range is with the defaults loaded. | HMI trace |
| HR 39 | GridVoltLimit3LowTime | Grid under-voltage trip time, level 3 | How long the voltage must stay past the level 3 trip point (HR 37) before the unit trips. **12000XP:** Its unit isn't known. **6000XP:** Its unit isn't known. **XR 60:** 0.1 s with HR 179 bit 5 set. **GridBOSS:** 0.1 s with HR 179 bit 5 set. | HMI trace |
| HR 40 | GridVoltLimit3HighTime | Grid over-voltage trip time, level 3 | How long the voltage must stay past the level 3 trip point (HR 38) before the unit trips. **12000XP:** Its unit isn't known. **6000XP:** Its unit isn't known. **XR 60:** 0.1 s with HR 179 bit 5 set. **GridBOSS:** 0.1 s with HR 179 bit 5 set. | HMI trace |
| HR 41 | GridVoltMovAvgHigh | Grid over-voltage, moving average | Over-voltage trip point for a moving average of the grid voltage. **18kPV:** Compared with the average grid voltage over 30,000 mains cycles: 10 minutes at 50 Hz, a bit over 8 at 60 Hz. The unit disconnects when the average reaches it. On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. **XR 60:** On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 42 | GridFreqLimit1Low | Grid under-frequency trip point, level 1 | The unit trips when the frequency stays below this for the level 1 trip time (HR 44). **GridBOSS:** The range is with the defaults loaded. | HMI trace |
| HR 43 | GridFreqLimit1High | Grid over-frequency trip point, level 1 | The unit trips when the frequency stays above this for the level 1 trip time (HR 45). **GridBOSS:** The range is with the defaults loaded. | HMI trace |
| HR 44 | GridFreqLimit1LowTime | Grid under-frequency trip time, level 1 | How long the frequency must stay past the level 1 trip point (HR 42) before the unit trips. **12000XP:** Its unit isn't known. **6000XP:** Its unit isn't known. **XR 60:** 0.1 s with HR 179 bit 5 set. **GridBOSS:** 0.1 s with HR 179 bit 5 set. | HMI trace |
| HR 45 | GridFreqLimit1HighTime | Grid over-frequency trip time, level 1 | How long the frequency must stay past the level 1 trip point (HR 43) before the unit trips. **12000XP:** Its unit isn't known. **6000XP:** Its unit isn't known. **XR 60:** 0.1 s with HR 179 bit 5 set. **GridBOSS:** 0.1 s with HR 179 bit 5 set. | HMI trace |
| HR 46 | GridFreqLimit2Low | Grid under-frequency trip point, level 2 | The unit trips when the frequency stays below this for the level 2 trip time (HR 48). **6000XP:** Stored, but nothing uses it. **GridBOSS:** The range is with the defaults loaded. | HMI trace |
| HR 47 | GridFreqLimit2High | Grid over-frequency trip point, level 2 | The unit trips when the frequency stays above this for the level 2 trip time (HR 49). **6000XP:** Stored, but nothing uses it. **GridBOSS:** The range is with the defaults loaded. | HMI trace |
| HR 48 | GridFreqLimit2LowTime | Grid under-frequency trip time, level 2 | How long the frequency must stay past the level 2 trip point (HR 46) before the unit trips. **12000XP:** Its unit isn't known. **6000XP:** Its unit isn't known. **XR 60:** 0.1 s with HR 179 bit 5 set. **GridBOSS:** 0.1 s with HR 179 bit 5 set. | HMI trace |
| HR 49 | GridFreqLimit2HighTime | Grid over-frequency trip time, level 2 | How long the frequency must stay past the level 2 trip point (HR 47) before the unit trips. **12000XP:** Its unit isn't known. **6000XP:** Its unit isn't known. **XR 60:** 0.1 s with HR 179 bit 5 set. **GridBOSS:** 0.1 s with HR 179 bit 5 set. | HMI trace |
| HR 50 | GridFreqLimit3Low | Grid under-frequency trip point, level 3 | The unit trips when the frequency stays below this for the level 3 trip time (HR 52). **6000XP:** Stored, but nothing uses it. **GridBOSS:** The range is with the defaults loaded. | HMI trace |
| HR 51 | GridFreqLimit3High | Grid over-frequency trip point, level 3 | The unit trips when the frequency stays above this for the level 3 trip time (HR 53). **6000XP:** Stored, but nothing uses it. **GridBOSS:** The range is with the defaults loaded. | HMI trace |
| HR 52 | GridFreqLimit3LowTime | Grid under-frequency trip time, level 3 | How long the frequency must stay past the level 3 trip point (HR 50) before the unit trips. **12000XP:** Its unit isn't known. **6000XP:** Its unit isn't known. **XR 60:** 0.1 s with HR 179 bit 5 set. **GridBOSS:** 0.1 s with HR 179 bit 5 set. | HMI trace |
| HR 53 | GridFreqLimit3HighTime | Grid over-frequency trip time, level 3 | How long the frequency must stay past the level 3 trip point (HR 51) before the unit trips. **12000XP:** Its unit isn't known. **6000XP:** Its unit isn't known. **XR 60:** 0.1 s with HR 179 bit 5 set. **GridBOSS:** 0.1 s with HR 179 bit 5 set. | HMI trace |
| HR 54 | MaxQPercentForQV | Q(V) curve, most reactive power | The largest reactive power of the Q(V) curve, in % of rated power. **18kPV:** The reactive power at and beyond the outer points of the Q(V) curve, HR 56 and HR 58. With HR 1 bit 3 set also a point of the Q(P) curve (HR 59 = 2). **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 55 | V1L | Q(V) curve, low voltage 1 | The first under-voltage point of the Q(V) curve. **18kPV:** Q(V) curve (HR 59 = 6): below this voltage reactive power starts, at HR 121 %. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 56 | V2L | Q(V) curve, low voltage 2 | The second under-voltage point of the Q(V) curve. **18kPV:** Q(V) curve (HR 59 = 6): at and below this voltage reactive power is HR 54 %. On a US unit (HR 1 bit 3 set) the highest value is 239.9 V, or 207.9 V with HR 205 = 1 and 219.9 V with 5. **XR 60:** On a US unit (HR 1 bit 3 set) the highest value is 239.9 V, or 207.9 V with HR 205 = 1 and 219.9 V with 5. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 57 | V1H | Q(V) curve, high voltage 1 | The first over-voltage point of the Q(V) curve. **18kPV:** Q(V) curve (HR 59 = 6): above this voltage reactive power starts, at HR 121 %, with the opposite sign to the low side. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 58 | V2H | Q(V) curve, high voltage 2 | The second over-voltage point of the Q(V) curve. **18kPV:** Q(V) curve (HR 59 = 6): at and above this voltage reactive power is HR 54 %, with the opposite sign to the low side. On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. **XR 60:** On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 59 | ReactivePowerCMDType | Reactive power mode | How the unit chooses its reactive power. 0 = Unity power factor; 1 = Fixed power factor (HR 62); 2 = Watt-var curve; 3 = Custom power factor curve; 4 = Capacitive reactive power (HR 61); 5 = Inductive reactive power (HR 61); 6 = Volt-var curve; 7 = Dynamic volt-var curve. **18kPV:** 0 = Unity power factor; 1 = Fixed power factor (HR 62); 2 = Watt-var curve; 4 = Capacitive reactive power (HR 61); 5 = Inductive reactive power (HR 61); 6 = Volt-var curve; 7 = Dynamic volt-var curve. A write of 3 is accepted, but the DSP ignores it. **XR 60:** 3 did nothing in the test. 2 also depends on the grid type. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 60 | ActivePowerPercentCMD | Active power limit | The most active power the unit puts out, in % of rated power. **18kPV:** With grid type 2 and soft start on (HR 21 bit 6), lowering it brings the power down at the speed of HR 63. Otherwise it acts at once. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 61 | ReactivePowerPercentCMD | Reactive power setpoint | The reactive power for modes 4 and 5 of HR 59, in % of rated power. **18kPV:** The default is outside the range that a write accepts. In % of rated power. Works from 1 to 80 and above about 5 % load, so the default gives none. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 62 | PFCMD | Power factor setpoint | The power factor for mode 1 of HR 59. 750-1000 is one direction and 1750-2000 the other, where 1000 and 2000 are a power factor of 1. **18kPV:** The other direction was refused with the defaults loaded. Used only with HR 59 = 1. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

<!-- End of the generated part. -->

## Behavior

### HR 23-24 — ConnectTime / ReconnectTime

- **Whole seconds on every model.** The accepted range differs, and the Modbus PDF's ranges (30-600 and 0-900) hold on none:

  | | 12000XP, 6000XP | 18kPV |
  |---|---|---|
  | storage | one byte | 16 bits |
  | HR 23 | 1-255 | 0-600 |
  | HR 24 | 1-255 | 0-3600 |
- **Persisted to config flash on every model.**
- **No effect on the 12000XP:** the values are stored, but nothing acts on them.
- **On the 6000XP the effect depends on the release and the grid selector:** only the newer DSP `CCAA-xxxx15` uses them, as its connect
  and reconnect delays, and only while HR 0 bits 0-4 are 3 or 4 ([details](#6000xp-where-they-go)).
- **Not published on the 12000XP or 6000XP** (owner decision, 2026-12, [overrides](../provenance.md#user-overrides)).

### HR 25-62 — grid-code protection + reactive

- **Only the 18kPV shows and uses this block.** The 12000XP and 6000XP store the values and serve them back, but nothing was found to act on
  them (not proven for HR 46, 47, 50 and 51 on the 6000XP). A real 12000XP runs on a 60 Hz grid while holding 50 Hz limits, so don't
  publish them there as enforced limits.
- **What the registers are** (level 1, 2 and 3 are stages of the same protection):

  | registers | meaning | unit |
  |---|---|---|
  | HR 25-28 | voltage and frequency window for connecting to the grid | 0.1 V, 0.01 Hz |
  | HR 29-30, 33-34, 37-38 | under/over-voltage trip points, levels 1-3 | 0.1 V |
  | HR 42-43, 46-47, 50-51 | under/over-frequency trip points, levels 1-3 | 0.01 Hz |
  | HR 31-32, 35-36, 39-40, 44-45, 48-49, 52-53 | the trip time of each of those points | 0.01 s on the 18kPV |
  | HR 41 | over-voltage point on a sliding average | 0.1 V |
  | HR 54-58 | Q(V) curve points | %, 0.1 V |
  | HR 59-62 | reactive-power mode, active-power %, reactive-power %, power factor | enum, %, %, 0.001 |
- **Trip times are 0.01 s, proven on the 18kPV only** ([trace](#18kpv-trip-time-unit-firmware-trace)). The Modbus PDF's "main period" is never
  defined, and on the 12000XP and 6000XP nothing uses the values, so there is no unit to measure.
- **HR 41 and HR 54-58 are served only on the 18kPV.** The other two read 0.
- **On the 18kPV the trip points of one kind bound each other** (UV1 ≥ UV2 ≥ UV3, OV1 ≤ OV2 ≤ OV3, the same for frequency), so the write order
  matters: see [write-order.md](../write-order.md).
- **Related:** HR 92-97 are the reactive curve's lock-in/out points.
- ⚠️ **18kPV, XR 60: the frequency limits can be left at 45/65 Hz**, by a generator run behind a GridBOSS or by
  turning micro-grid (HR 110 bit 2) on and off; the latter also on the GridBOSS ([docs/31 Q53, Q54](../../../31-factory-quirks.md)).
- ⚠️ **18kPV, XR 60: the trips themselves stay off** if the GridBOSS link is lost during an outage
  ([docs/31 Q55](../../../31-factory-quirks.md)).

### IR 71-75 — AutoTest (grid-protection self-test)

- ⚠️ **Not on a GridBOSS.** IR 72 and 73 there are [the backup load energy total](gridboss-energy.md), and the rest are 0.
- **Started from HR 98** `AutoTestStart` (0-1). IR 71-75 report the progress and results.
- **IR 72 and 74 change unit with the step,** so decode IR 71 bits 8-11 first: voltage steps 1, 2, 5, 6 are in 0.1 V,
  frequency steps 3, 4, 7, 8 in 0.01 Hz.
- **IR 73's unit depends on the model:** 0.01 s on the 18kPV (traced), not the Modbus PDF's ms. The 12000XP and 6000XP
  aren't traced.
- **Not on any screen,** on any model. Whether the 12000XP ever runs the test isn't shown.

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 71 b0-3 | AutoTestStart | — | — | — | no | n/a (unused) | no |
| IR 71 b4-7 | ubAutoTestStatus | — | — | — | no | n/a (unused) | no |
| IR 71 b8-11 | ubAutoTestStep | — | — | — | no | n/a (unused) | no |
| IR 72 | wAutoTestLimit | — | — | — | no | n/a (unused) | no |
| IR 73 | uwAutoTestDefaultTime | — | — | — | no | n/a (unused) | no |
| IR 74 | uwAutoTestTripValue | — | — | — | no | n/a (unused) | no |
| IR 75 | uwAutoTestTripTime | — | — | — | no | n/a (unused) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 23 | ConnectTime | s | 1 | 0 | no | n/a (unused) | Modbus 1-255 (30) |
| HR 24 | ReconnectTime | s | 1 | 0 | no | n/a (unused) | Modbus 1-255 (60) |
| HR 25 | GridVoltConnLow | V | 0.1 | 1 | no | n/a (unused) | Modbus 0-2299 (1955) |
| HR 26 | GridVoltConnHigh | V | 0.1 | 1 | no | n/a (unused) | Modbus 2301-2999 (2530) |
| HR 27 | GridFreqConnLow | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 4501-5999 (4700) |
| HR 28 | GridFreqConnHigh | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 5001-6499 (5050) |
| HR 29 | GridVoltLimit1Low | V | 0.1 | 1 | no | n/a (unused) | Modbus 0-2299 (1955) |
| HR 30 | GridVoltLimit1High | V | 0.1 | 1 | no | n/a (unused) | Modbus 2301-2999 (2530) |
| HR 31 | GridVoltLimit1LowTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (500) |
| HR 32 | GridVoltLimit1HighTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (2000) |
| HR 33 | GridVoltLimit2Low | V | 0.1 | 1 | no | n/a (unused) | Modbus 0-2299 (1150) |
| HR 34 | GridVoltLimit2High | V | 0.1 | 1 | no | n/a (unused) | Modbus 2301-2999 (2645) |
| HR 35 | GridVoltLimit2LowTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (10) |
| HR 36 | GridVoltLimit2HighTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (100) |
| HR 37 | GridVoltLimit3Low | V | 0.1 | 1 | no | n/a (unused) | Modbus 0-2299 (0) |
| HR 38 | GridVoltLimit3High | V | 0.1 | 1 | no | n/a (unused) | Modbus 2301-2999 (2760) |
| HR 39 | GridVoltLimit3LowTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (0) |
| HR 40 | GridVoltLimit3HighTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (8) |
| HR 41 | GridVoltMovAvgHigh | — | — | — | no | n/a (not served) | — |
| HR 42 | GridFreqLimit1Low | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 4501-5999 (4700) |
| HR 43 | GridFreqLimit1High | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 5001-6499 (5200) |
| HR 44 | GridFreqLimit1LowTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (10) |
| HR 45 | GridFreqLimit1HighTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (215) |
| HR 46 | GridFreqLimit2Low | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 4501-5999 (0) |
| HR 47 | GridFreqLimit2High | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 5001-6499 (0) |
| HR 48 | GridFreqLimit2LowTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (0) |
| HR 49 | GridFreqLimit2HighTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (0) |
| HR 50 | GridFreqLimit3Low | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 4501-5999 (0) |
| HR 51 | GridFreqLimit3High | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 5001-6499 (0) |
| HR 52 | GridFreqLimit3LowTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (0) |
| HR 53 | GridFreqLimit3HighTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (0) |
| HR 54 | MaxQPercentForQV | — | — | — | no | n/a (not served) | — |
| HR 55 | V1L | — | — | — | no | n/a (not served) | — |
| HR 56 | V2L | — | — | — | no | n/a (not served) | — |
| HR 57 | V1H | — | — | — | no | n/a (not served) | — |
| HR 58 | V2H | — | — | — | no | n/a (not served) | — |
| HR 59 | ReactivePowerCMDType | enum | — | — | no | n/a (unused) | Modbus 0-6 (0) |
| HR 60 | ActivePowerPercentCMD | % | 1 | 0 | no | n/a (unused) | Modbus 0-100 (100) |
| HR 61 | ReactivePowerPercentCMD | % | 1 | 0 | no | n/a (unused) | Modbus 0-60 (0) |
| HR 62 | PFCMD | — | 0.001 | 3 | no | n/a (unused) | Modbus 750-1000, 1750-2000 (1000) |

<!-- End of the generated part. -->

### HR 23-24 — ConnectTime / ReconnectTime

> Firmware: `ceaa-07xx`.

- **Served from:** bytes `0x2000cd61` (HR 23) and `0x2000cd62` (HR 24), raw.
- **Shown as:** nothing. They are on no HMI screen and have no label string.
- **Writes:** 1-255 are accepted in any state. 0 and 256 and up get exception 3. Use 1-255 for write validation.
- **A stored 0** is replaced by the default (30 s / 60 s) on config load.
- **Side-effects:** none beyond config flash. They aren't pushed to the DSP. The newest DSP `CEAA-xx09` has a
  connect/reconnect delay timer, but nothing sets its delays ([trace](#12000xp-dsp-a-timer-nothing-feeds)).

#### Why these ratings

| field | basis |
|---|---|
| HR 23, 24 | **n/a (unused)** under the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): the ARM's only readers are the defaults, sanitizer, getter and writer, and no byte of DSP blocks 0-15 moves (full frames, HR 21 b1 control). [Evidence](#never-used-on-the-12000xp-used-on-the-newer-6000xp) |

- **Name and unit** come from the Modbus PDF. The Monitor Center Overview (p.22, p.40) has the same two settings, as background.
  The 12000XP manual doesn't mention them (LCD §14 and Monitor Center §16, pp.65-72, checked).
- **Range: medium** (firmware + black-box). The Modbus PDF's maxima don't fit in one byte, and its HR 24 minimum of 0 is refused.

### HR 25-62 — grid-code protection + reactive

#### Where each register lives

Each register is its own field, served raw. Set B is the default set of a bare boot and of the [real unit](#real-unit-capture-12000xp). Set A
loads when the low 5 bits of HR 0 are 8 ([defaults](#trace-evidence-12000xp-hr-25-62)).

| kind | reg | RAM | set B | set A | writes accept |
|---|---|---|---|---|---|
| low voltage (connect, UV1-3) | HR 25, 29, 33, 37 | `0x2000cd98`, `cd6c`, `cd6e`, `cd70` | 1955, 1955, 1150, 0 | 1955, 1955, 345, 0 | 0-2299 |
| high voltage (connect, OV1-3) | HR 26, 30, 34, 38 | `0x2000cd96`, `cd66`, `cd68`, `cd6a` | 2530, 2530, 2645, 2760 | same | 2301-2999 |
| low frequency (connect, UF1-3) | HR 27, 42, 46, 50 | `0x2000cd9c`, `cd84`, `cd86`, `cd88` | 4700, 4700, 0, 0 | 4990, 4980, 4750, 0 | 4501-5999 |
| high frequency (connect, OF1-3) | HR 28, 43, 47, 51 | `0x2000cd9a`, `cd7e`, `cd80`, `cd82` | 5050, 5200, 0, 0 | 5010, 5020, 5150, 0 | 5001-6499 |
| voltage trip times (UV1, OV1, UV2, OV2, UV3, OV3) | HR 31, 32, 35, 36, 39, 40 | `0x2000cd78`, `cd72`, `cd7a`, `cd74`, `cd7c`, `cd76` | 500, 2000, 10, 100, 0, 8 | 75, 100, 10, 10, 0, 8 | any word |
| frequency trip times (UF1, OF1, UF2, OF2, UF3, OF3) | HR 44, 45, 48, 49, 52, 53 | `0x2000cd90`, `cd8a`, `cd92`, `cd8c`, `cd94`, `cd8e` | 10, 215, 0, 0, 0, 0 | 5, 5, 5, 5, 0, 0 | any word |
| reactive-power mode | HR 59 | u8 `0x2000cd63` | 0 | — | 0-6 |
| active power % | HR 60 | u8 `0x2000cd5c` | 100 | — | 0-100 |
| reactive power % | HR 61 | u8 `0x2000cd5d` | 0 | — | 0-60 |
| power factor | HR 62 | u16 `0x2000cd9e` | 1000 | — | 750-1000, 1750-2000 |
| sliding-average OV, Q(V) curve | HR 41, 54-58 | none, constant 0 | — | — | no writer case |

- **Shown as:** nothing. No Settings or Data field, no label string, and no HMI function reads the RAM.

#### Writes and side-effects

- **Outside the accepted window** a write gets exception 3. The verdict for HR 41 and 54-58 is untested (not in the T24 sweep).
- **Persisted** to config flash. **Not sent to the DSP:** no config block carries any of them ([trace](#12000xp-trip-times-have-no-consumer)).
- **At load** the sanitizer resets HR 59 ≥ 7 to 0, HR 60 > 100 to 100, HR 61 > 60 to 0 and an HR 62 outside its two bands to 1000. It doesn't
  re-check the voltage and frequency points or the times.
- **HR 59 = 7** (`QV_Dynamic`) is refused: `59:7` reject:3 ([docs/31 Q11](../../../31-factory-quirks.md)). The Modbus PDF lists it and the 18kPV takes it.

#### Why these ratings (HR 25-62)

| field | basis |
|---|---|
| HR 25-40, 42-53, 59-62 | **n/a (unused):** the only ARM code touching them is the defaults writer, the flash check, the getter, the writer and (HR 59-62 only) the sanitizer. No byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control; HR 59-62 also tested on blocks 0-15) ([trace](#12000xp-trip-times-have-no-consumer), [HR 59-62](#hr-59-62-never-used-on-either-model), [rule](../provenance.md#never-used-fields-owner-decision-2026-12)) |
| HR 41, 54-58 | **n/a (not served):** constant 0, no RAM read; Modbus PDF only |

What the names rest on:

- **Modbus PDF pp.15-17** for all of them. The write bounds and defaults of the voltage and frequency points only make sense at the PDF's
  0.1 V / 0.01 Hz: low limits sit below nominal and high ones above. HR 60-62 have the PDF's ranges. The PDF never defines its trip-time unit, and HR 59's option meanings are the PDF's alone.
- **Monitor Center Overview**, as background only, for HR 25-28 (p.22, p.40-41 "Grid Volt Connect Low(V)" / "High(V)", "Grid Freq Connect Low(Hz)" / "High(Hz)") and
  HR 60 (p.22, p.41 "Active Power Percent(%)", the maximum output power).
- **The 12000XP manual is silent:** its LCD §14 and Monitor Center §16 (pp.65-72) have no grid-protection, connect-range, Q(V) or PF setting.
  The nearest text is the fault list's "AC voltage out of range" / "AC frequency out of range" (p.75), which doesn't define a limit.

### IR 71-75 — AutoTest (grid-protection self-test)

#### Where the data comes from

| reg | served from |
|---|---|
| IR 71 b0-3 | byte `0x2000d0e4+0xad`, the same byte the HR getter serves as **HR 98 AutoTestStart** (`hr_ram.txt`), so this nibble mirrors the start command |
| IR 71 b4-7 | byte `0x2000d7f9` << 4, unmasked: a value above 15 would spill into bits 8 and up |
| IR 71 b8-11 | byte `0x2000d7f8` << 8 |
| IR 72 | u16 `0x2000d804` raw |
| IR 73 | u16 `0x2000d800` raw |
| IR 74 | u16 `0x2000d7fe` raw |
| IR 75 | u16 `0x2000d7fc` raw |

- **ARM-local:** the block is ARM RAM, not a relayed bank field. No writer has been found
  ([trace](#trace-evidence-12000xp-ir-71-75)), so where the self-test engine sits is open.
- **Shown as:** nothing. No Data or Settings screen renders these.

#### Why these ratings (IR 71-75)

| field | basis |
|---|---|
| IR 71 b0-3 | **medium:** firmware trace (same byte as HR 98) + Modbus PDF. No HMI field; 12000XP manual silent |
| IR 71 b4-7, b8-11, IR 72-75 | **low:** Modbus PDF only (p.10). The step and status codes and the V/Hz unit switch rest on it alone; nothing renders them and there is no black-box test |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 71 b0-3 | AutoTestStart | enum | 1 | 0 | no | medium | no |
| IR 71 b4-7 | ubAutoTestStatus | enum | 1 | 0 | no | medium | no |
| IR 71 b8-11 | ubAutoTestStep | enum | 1 | 0 | no | medium | no |
| IR 72 | wAutoTestLimit | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | medium | no |
| IR 73 | uwAutoTestDefaultTime | s | 0.01 | 2 | no | medium | no |
| IR 74 | uwAutoTestTripValue | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | medium | no |
| IR 75 | uwAutoTestTripTime | ms | 1 | 0 | no | medium | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 23 | ConnectTime | s | 1 | 0 | no | high | manual 30-600; Modbus 0-600; PDF 30-600 (300) |
| HR 24 | ReconnectTime | s | 1 | 0 | yes | very high | manual 0-600; Modbus 0-3600; PDF 0-900 (300) |
| HR 25 | GridVoltConnLow | V | 0.1 | 1 | no | high | Modbus 0-2299 (2200) |
| HR 26 | GridVoltConnHigh | V | 0.1 | 1 | no | high | Modbus 2301-3200 (2520) |
| HR 27 | GridFreqConnLow | Hz | 0.01 | 2 | no | high | Modbus 4500-5999 (4950) |
| HR 28 | GridFreqConnHigh | Hz | 0.01 | 2 | no | high | Modbus 5001-6700 (5010) |
| HR 29 | GridVoltLimit1Low | V | 0.1 | 1 | yes | very high | Modbus 0-2299; follows HR 33 (2112) |
| HR 30 | GridVoltLimit1High | V | 0.1 | 1 | yes | very high | Modbus 2301-3200; follows HR 34 (2640) |
| HR 31 | GridVoltLimit1LowTime | s | 0.01 | 2 | yes | very high | Modbus 1-65535 (2100) |
| HR 32 | GridVoltLimit1HighTime | s | 0.01 | 2 | yes | very high | Modbus 1-65535 (1300) |
| HR 33 | GridVoltLimit2Low | V | 0.1 | 1 | yes | very high | Modbus 0-2299; follows HR 29, HR 37 (1200) |
| HR 34 | GridVoltLimit2High | V | 0.1 | 1 | yes | very high | Modbus 2301-3200; follows HR 30, HR 38 (2880) |
| HR 35 | GridVoltLimit2LowTime | s | 0.01 | 2 | yes | very high | Modbus 1-65535 (200) |
| HR 36 | GridVoltLimit2HighTime | s | 0.01 | 2 | yes | very high | Modbus 1-65535 (16) |
| HR 37 | GridVoltLimit3Low | V | 0.1 | 1 | yes | very high | Modbus 0-2299; follows HR 33 (1200) |
| HR 38 | GridVoltLimit3High | V | 0.1 | 1 | yes | very high | Modbus 2301-3200; follows HR 34 (2880) |
| HR 39 | GridVoltLimit3LowTime | s | 0.01 | 2 | yes | very high | Modbus 1-65535 (200) |
| HR 40 | GridVoltLimit3HighTime | s | 0.01 | 2 | yes | very high | Modbus 1-65535 (16) |
| HR 41 | GridVoltMovAvgHigh | V | 0.1 | 1 | no | high | Modbus 2301-3200 (2640) |
| HR 42 | GridFreqLimit1Low | Hz | 0.01 | 2 | yes | very high | Modbus 4500-5999; follows HR 46 (4850) |
| HR 43 | GridFreqLimit1High | Hz | 0.01 | 2 | yes | very high | Modbus 5001-6700; follows HR 47 (5120) |
| HR 44 | GridFreqLimit1LowTime | s | 0.01 | 2 | yes | very high | Modbus 1-65535 (30000) |
| HR 45 | GridFreqLimit1HighTime | s | 0.01 | 2 | yes | very high | Modbus 1-65535 (30000) |
| HR 46 | GridFreqLimit2Low | Hz | 0.01 | 2 | yes | very high | Modbus 4500-5999; follows HR 42, HR 50 (4650) |
| HR 47 | GridFreqLimit2High | Hz | 0.01 | 2 | yes | very high | Modbus 5001-6700; follows HR 43, HR 51 (5200) |
| HR 48 | GridFreqLimit2LowTime | s | 0.01 | 2 | yes | very high | Modbus 1-65535 (16) |
| HR 49 | GridFreqLimit2HighTime | s | 0.01 | 2 | yes | very high | Modbus 1-65535 (16) |
| HR 50 | GridFreqLimit3Low | Hz | 0.01 | 2 | yes | very high | Modbus 4500-5999; follows HR 46 (4650) |
| HR 51 | GridFreqLimit3High | Hz | 0.01 | 2 | yes | very high | Modbus 5001-6700; follows HR 47 (5200) |
| HR 52 | GridFreqLimit3LowTime | s | 0.01 | 2 | yes | very high | Modbus 1-65535 (16) |
| HR 53 | GridFreqLimit3HighTime | s | 0.01 | 2 | yes | very high | Modbus 1-65535 (16) |
| HR 54 | MaxQPercentForQV | % | 1 | 0 | no | medium | Modbus 0-80 (44) |
| HR 55 | V1L | V | 0.1 | 1 | no | medium | Modbus 0-65535 (2352) |
| HR 56 | V2L | V | 0.1 | 1 | no | medium | Modbus 0-2299 (2208) |
| HR 57 | V1H | V | 0.1 | 1 | no | medium | Modbus 0-3200 (2448) |
| HR 58 | V2H | V | 0.1 | 1 | no | medium | Modbus 2301-3200 (2592) |
| HR 59 | ReactivePowerCMDType | enum | — | — | no | high | Modbus 0-7 (0) |
| HR 60 | ActivePowerPercentCMD | % | 1 | 0 | no | high | manual 0-100; Modbus 0-100 (100) |
| HR 61 | ReactivePowerPercentCMD | % | 1 | 0 | no | high | manual 0-60; Modbus 0-80; PDF 0-60 (100) |
| HR 62 | PFCMD | — | 0.001 | 3 | no | high | manual 750-1000, 1750-2000; Modbus 750-1000, 1750-2000 (1000) |

<!-- End of the generated part. -->

### HR 23-24 — ConnectTime / ReconnectTime

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 23 25` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 23 | u16 `0x200088fe` | — | nothing |
| HR 24 | u16 `0x20008900` | `516E` | Advanced grid-regulation pages (p43 editable; p44, p45 shown) `Reconnect time(S)`, s16 3.0 entry |

**Writes:** HR 23 accepts 0-600 and HR 24 accepts 0-3600. Both refuse anything above.

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 23 | **high:** 18kPV manual v2.4.2 p.49 web setting `Connect Time(s)`, 30-600 (also v2.1) + Lux LXP-LB-US 12K manual p.45 (Rule 21 enter service, `Connection delay time` in s, default 300, 1-600), which agrees on name, unit and the 600 s ceiling + firmware trace + Modbus PDF. The firmware also accepts 0, and 300 s is the Rule 21 profile's default. No LCD field (`dwin_vp_trace.py --settings` lists no reader of `0x200088fe`), and the current 18kPV manual is silent (searched: connect, waiting, wait time). |
| HR 24 | **very high:** LCD Advanced › `Reconnect time(S)` in whole seconds + 18kPV manual p.50 (the Advanced figure is LCD p43 and shows it next to `Grid regulation`) + Modbus PDF `ReconnectTime`. The manual's text describes only the grid-regulation choice, not this field, and gives no range. The portal figure of v2.4.2 (p.49) gives 0-600 |

### HR 25-62 — grid-code protection + reactive

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 25 63 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

**Trip points and times** are on the Advanced grid-regulation pages (p43 editable, p44/p45 shown), one row per level with a threshold field and an
`S` time field. The RAM is the settings struct `0x20008912`-`0x20008940`, and all 24 links were proven by seeding it (`= reg`).

| level | threshold reg → VP | time reg → VP | LCD format |
|---|---|---|---|
| `LV1` / `LV2` / `LV3` | HR 29 → `515C`, 33 → `515E`, 37 → `5160` | HR 31 → `515D`, 35 → `515F`, 39 → `5161` | threshold s16 3.1 `V`; time u16 3.2 `S` |
| `HV1` / `HV2` / `HV3` | HR 30 → `5156`, 34 → `5158`, 38 → `515A` | HR 32 → `5157`, 36 → `5159`, 40 → `515B` | as above |
| `LF1` / `LF2` / `LF3` | HR 42 → `5168`, 46 → `516A`, 50 → `516C` | HR 44 → `5169`, 48 → `516B`, 52 → `516D` | threshold s16 2.2 `Hz`; time 3.2 `S` |
| `HF1` / `HF2` / `HF3` | HR 43 → `5162`, 47 → `5164`, 51 → `5166` | HR 45 → `5163`, 49 → `5165`, 53 → `5167` | as above |

**The rest** are on no LCD page (`tools/dwin_vp_trace.py --settings` finds no VP for their RAM):

| reg | served from |
|---|---|
| HR 25, 26 | `0x20008946`, `0x20008944` |
| HR 27, 28 | `0x2000894a`, `0x20008948` |
| HR 41 | `0x20008942` |
| HR 54 | `0x2000895c` |
| HR 55-58 | `0x20008952`, `0x20008954`, `0x20008956`, `0x20008958` |
| HR 59, 60, 61 | `0x20008905`, `0x20008906`, `0x20008907` |
| HR 62 | `0x2000894e` |

#### Write limits (18kPV)

Tested with the factory defaults loaded (`trace18k.py --defaults`). Those defaults are 50 Hz-style values (47.50/51.50 Hz); a unit set up for a 60 Hz
grid standard holds different ones. The 0.06 s trip-time default is short for a trip delay; a provisioned unit's grid standard overwrites it.

| reg | default | accepted with the defaults loaded |
|---|---|---|
| HR 25 / 56 | 1920 | 0-2299 |
| HR 26 / 41 / 58 | 2600 | 2301-3200 |
| HR 27 | 4750 | 4500-5999 |
| HR 28 | 5150 | 5001-6700 |
| HR 29 / 33 / 37 (UV1-3) | 1840 | 1840-2299 / 1840 / 0-1840: UV1 ≥ UV2 ≥ UV3 |
| HR 30 / 34 / 38 (OV1-3) | 2645 | 2301-2645 / 2645 / 2645-3200: OV1 ≤ OV2 ≤ OV3 |
| HR 42 / 46 / 50 (UF1-3) | 4750 | 4750-5999 / 4750 / 4500-4750 |
| HR 43 / 47 / 51 (OF1-3) | 5150 | 5001-5150 / 5150 / 5150-6700 |
| all trip times | 6 (0.06 s) | 1-65535 |
| HR 54 | 30 | 0-80 |
| HR 55 | — | any word |
| HR 57 | 2520 | 0-3200 |
| HR 59 | 0 | 0-7 |
| HR 60 | 100 | 0-100 |
| HR 61 | 100 | 0-80 (see [Conflicts](#conflicts-hr-25-62)) |
| HR 62 | 1000 | 750-1000 |

Putting HR 43 under 60 Hz makes the 18kPV and XR 60 leave a good grid, on purpose: [docs/80](../../../80-simulating-a-grid-outage.md).

**Outer bounds** of the trip points: UV ≤ 229.9 V, OV 230.1-320.0 V, UF 45.00-59.99 Hz, OF 50.01-67.00 Hz.

#### Why these ratings (18kPV, HR 25-62)

| field | basis |
|---|---|
| HR 29, 30, 33, 34, 37, 38 | **very high:** LCD grid table (`LV1`-`LV3`, `HV1`-`HV3`; s16 3.1 `V`, so 0.1 V) + 18kPV manual p.50 Advanced figure (the same labels with unit `V`) + Modbus PDF |
| HR 42, 43, 46, 47, 50, 51 | **very high:** LCD grid table (`LF1`-`LF3`, `HF1`-`HF3`; s16 2.2 `Hz`, so 0.01 Hz) + the same manual figure with unit `Hz` + Modbus PDF |
| trip times (HR 31, 32, 35, 36, 39, 40, 44, 45, 48, 49, 52, 53) | **very high:** LCD grid table (u16 3.2 `S`; the VP is the register unchanged, so raw 6 renders `0.06`) + the same manual figure (= LCD p43), each level with an `S` box + the Modbus PDF's meaning. The PDF's "main period" is a unit difference only, which [the rendering overrides](../provenance.md#which-sources-can-earn-which-rating). The [firmware trace](#18kpv-trip-time-unit-firmware-trace) agrees on 0.01 s. A real-unit reading would still be a welcome cross-check |
| HR 25 | **high:** 18kPV manual v2.4.2 p.49 web setting `Grid Volt Connect Low (V)` + firmware bounds + Modbus PDF. Lux p.45 enter service `Applicable voltage low`, 91.7 %Vnom (fixed), is the same limit (220.1 V at 240 V, inside the accepted range) |
| HR 26 | **high:** 18kPV manual v2.4.2 p.49 `Grid Volt Connect High (V)` + firmware bounds + Modbus PDF. Lux p.45 `Applicable voltage high`, 105 %Vnom, adjustable 105-106 (252.0-254.4 V at 240 V, inside the accepted range) |
| HR 27 | **high:** 18kPV manual v2.4.2 p.49 `Grid Freq Connect Low (Hz)` + firmware bounds + Modbus PDF. Lux p.45 `Applicable frequency low`, default 59.5 Hz, adjustable 59.0-59.9, inside the accepted range; EG4's 20xx V0C loads 59.50 and Lux V0B 59.00 in one profile (docs/54 §8b) |
| HR 28 | **high:** 18kPV manual v2.4.2 p.49 `Grid Freq Connect High (Hz)` + firmware bounds + Modbus PDF. Lux p.45 `Applicable frequency high`, default 60.1 Hz, adjustable 60.1-61.0, inside the accepted range; V0C loads 60.10 and V0B 61.00 in one profile (docs/54 §8b) |
| HR 41 | **high:** Monitor Center: 18kPV manual v2.4.2 p.50 web setting `Grid Volt Mov Avg High(V)` + firmware bounds + Modbus PDF |
| HR 54-58 | **medium:** firmware bounds + Modbus PDF only |
| HR 59 | **high:** Monitor Center: 18kPV manual v2.4.2 p.49 web setting `Reactive Power Type` (its screenshot shows option `0 - Unit power factor`) + firmware bounds + Modbus PDF + the [DSP trace](#hr-59-on-the-18kpv-what-the-dsp-does-with-each-mode), which confirms the meaning of every value but 3 |
| HR 60 | **high:** 18kPV manual v2.4.2 p.49 web setting `Active Power Percent (%)`, the maximum AC output + firmware bounds + Modbus PDF. Lux p.50 active power limit mode `Maximum Active Power(%)`, default 100, 0-100, agrees on name, unit, range and default |
| HR 61 | **high:** Monitor Center: 18kPV manual v2.4.2 p.49 web setting `Reactive Power Percent (%)` + firmware bounds + Modbus PDF. Lux p.48 `Constant Reactive Power`, % of nameplate apparent power, default 44, 0-60, agrees on meaning and unit; its range lies inside the firmware's 0-80 |
| HR 62 | **high:** Monitor Center: 18kPV manual v2.4.2 p.49 web setting `PF CMD` + firmware bounds + Modbus PDF. Lux p.46 `Constant Power Factor`, default 1, 0.8-1, agrees on meaning and default (1000 = 1.000); its floor is 0.8 against the firmware's 0.750 |

- **Lux** here is the LXP-LB-US 12K manual's Rule 21 settings. It makes under-/over-excited a separate choice (HR 61, 62).
- **v2.4.2 pages** are the Installer Settings, a Monitor Center chapter.
- **The emulated defaults of HR 25-28 are a 50 Hz profile**, so they don't contradict the Lux values.
- **The current 18kPV manual** says only to pick the grid regulation (p.50). It gives no trip values or ranges, so the write limits are
  firmware-only, and it doesn't mention HR 25-28, 41 or 54-62 (searched: connect range, Q(V), power factor, reactive, active power, PF).
- **The portal figure of v2.4.2** (p.49) prints ranges inside some input boxes: HR 60 0-100 %, HR 61 0-60 %, HR 62 750-1000 and 1750-2000.
  The boxes of the connect and trip points are empty.

### IR 71-75 — AutoTest (grid-protection self-test)

#### Where the data comes from (18kPV)

| reg | served from |
|---|---|
| IR 71 | bytes `0x20009b1d` (b0-3), `0x20009b1e` (b4-7), `0x20009b1c` (b8-11) |
| IR 72 | u16 `0x20009a22` |
| IR 73 | u16 `0x20009a26`: the step's trip-time holding register, copied raw |
| IR 74 | u16 `0x20009a28` |
| IR 75 | u16 `0x20009a2a`: the 1 ms counter `0x20009a2c`, latched at the trip |

- **Trip-time units (firmware trace):** IR 73 is in **0.01 s**, the unit of the holding register it copies, so the Modbus
  PDF's "ms" is wrong for this model. IR 75 is in **ms**, as the Modbus PDF says.
  [How they were traced](#trip-time-units-18kpv).
- **Shown as:** nothing. No DWIN filler reads this RAM (`tools/dwin_vp_trace.py`, 50xx and 51xx blocks).

#### Why these ratings (18kPV, IR 71-75)

| field | basis |
|---|---|
| IR 71-75 | **medium:** Modbus PDF + the whole self-test was run, eight steps, all five registers checked. No LCD field, and the 18kPV manual has no AutoTest section ([docs/76](../../../76-raising-confidence.md)) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 71 b0-3 | AutoTestStart | — | — | — | no | n/a (unused) | no |
| IR 71 b4-7 | ubAutoTestStatus | — | — | — | no | n/a (unused) | no |
| IR 71 b8-11 | ubAutoTestStep | — | — | — | no | n/a (unused) | no |
| IR 72 | wAutoTestLimit | — | — | — | no | n/a (unused) | no |
| IR 73 | uwAutoTestDefaultTime | — | — | — | no | n/a (unused) | no |
| IR 74 | uwAutoTestTripValue | — | — | — | no | n/a (unused) | no |
| IR 75 | uwAutoTestTripTime | — | — | — | no | n/a (unused) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 23 | ConnectTime | s | 1 | 0 | no | low (user override) | Modbus 1-255 (30) |
| HR 24 | ReconnectTime | s | 1 | 0 | no | low (user override) | Modbus 1-255 (60) |
| HR 25 | GridVoltConnLow | V | 0.1 | 1 | no | n/a (unused) | Modbus 0-2299 (1955) |
| HR 26 | GridVoltConnHigh | V | 0.1 | 1 | no | n/a (unused) | Modbus 2301-2999 (2530) |
| HR 27 | GridFreqConnLow | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 4501-5999 (4700) |
| HR 28 | GridFreqConnHigh | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 5001-6499 (5050) |
| HR 29 | GridVoltLimit1Low | V | 0.1 | 1 | no | n/a (unused) | Modbus 0-2299 (1955) |
| HR 30 | GridVoltLimit1High | V | 0.1 | 1 | no | n/a (unused) | Modbus 2301-2999 (2530) |
| HR 31 | GridVoltLimit1LowTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (500) |
| HR 32 | GridVoltLimit1HighTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (2000) |
| HR 33 | GridVoltLimit2Low | V | 0.1 | 1 | no | n/a (unused) | Modbus 0-2299 (1150) |
| HR 34 | GridVoltLimit2High | V | 0.1 | 1 | no | n/a (unused) | Modbus 2301-2999 (2645) |
| HR 35 | GridVoltLimit2LowTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (10) |
| HR 36 | GridVoltLimit2HighTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (100) |
| HR 37 | GridVoltLimit3Low | V | 0.1 | 1 | no | n/a (unused) | Modbus 0-2299 (0) |
| HR 38 | GridVoltLimit3High | V | 0.1 | 1 | no | n/a (unused) | Modbus 2301-2999 (2760) |
| HR 39 | GridVoltLimit3LowTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (0) |
| HR 40 | GridVoltLimit3HighTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (8) |
| HR 41 | GridVoltMovAvgHigh | — | — | — | no | n/a (not served) | — |
| HR 42 | GridFreqLimit1Low | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 4501-5999 (4700) |
| HR 43 | GridFreqLimit1High | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 5001-6499 (5200) |
| HR 44 | GridFreqLimit1LowTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (10) |
| HR 45 | GridFreqLimit1HighTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (215) |
| HR 46 | GridFreqLimit2Low | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 4501-5999 (0) |
| HR 47 | GridFreqLimit2High | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 5001-6499 (0) |
| HR 48 | GridFreqLimit2LowTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (0) |
| HR 49 | GridFreqLimit2HighTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (0) |
| HR 50 | GridFreqLimit3Low | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 4501-5999 (0) |
| HR 51 | GridFreqLimit3High | Hz | 0.01 | 2 | no | n/a (unused) | Modbus 5001-6499 (0) |
| HR 52 | GridFreqLimit3LowTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (0) |
| HR 53 | GridFreqLimit3HighTime | — | — | — | no | n/a (unused) | Modbus 0-65535 (0) |
| HR 54 | MaxQPercentForQV | — | — | — | no | n/a (not served) | — |
| HR 55 | V1L | — | — | — | no | n/a (not served) | — |
| HR 56 | V2L | — | — | — | no | n/a (not served) | — |
| HR 57 | V1H | — | — | — | no | n/a (not served) | — |
| HR 58 | V2H | — | — | — | no | n/a (not served) | — |
| HR 59 | ReactivePowerCMDType | enum | — | — | no | n/a (unused) | Modbus 0-6 (0) |
| HR 60 | ActivePowerPercentCMD | % | 1 | 0 | no | n/a (unused) | Modbus 0-100 (100) |
| HR 61 | ReactivePowerPercentCMD | % | 1 | 0 | no | n/a (unused) | Modbus 0-60 (0) |
| HR 62 | PFCMD | — | 0.001 | 3 | no | n/a (unused) | Modbus 750-1000, 1750-2000 (1000) |

<!-- End of the generated part. -->

### HR 23-24 — ConnectTime / ReconnectTime

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

#### Where each register lives (6000XP)

| reg | served from | code default |
|---|---|---|
| HR 23 | byte `0x200068b1` raw | `0` |
| HR 24 | byte `0x200068b2` raw | `60` |

- **Shown as:** nothing. Neither is on the emulated segment LCD (`tools/seg6k.py`).
- **Writes** (`tools/write6k.py`): 1-255.
- **Effect:** none on `ccaa-xx12xx` + `CCAA-xxxx12`, where the DSP drops block 8. On `ccaa-xx15xx` + `CCAA-xxxx15` they ride
  block 8 into a DSP connect/reconnect timer ([trace](#6000xp-where-they-go)).

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 23, 24 | **low by user override: don't publish** ([overrides](../provenance.md#user-overrides)). **Evidence alone: medium:** firmware bounds + Modbus PDF; 6000XP manual silent. They have no effect on `ccaa-xx12xx`, but the newest release uses them, and part 4 of the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12) keeps the rating when a release does |

### HR 25-62 — grid-code protection + reactive

#### Where each register lives (6000XP, HR 25-62)

| reg | field | served from (raw) | default |
|---|---|---|---|
| HR 25 | GridVoltConnLow | u16 `0x200068e8` | 1955 |
| HR 26 | GridVoltConnHigh | u16 `0x200068e6` | 2530 |
| HR 27 | GridFreqConnLow | u16 `0x200068ec` | 4700 |
| HR 28 | GridFreqConnHigh | u16 `0x200068ea` | 5050 |
| HR 29 | GridVoltLimit1Low | u16 `0x200068bc` | 1955 |
| HR 30 | GridVoltLimit1High | u16 `0x200068b6` | 2530 |
| HR 31 | GridVoltLimit1LowTime | u16 `0x200068c8` | 500 |
| HR 32 | GridVoltLimit1HighTime | u16 `0x200068c2` | 2000 |
| HR 33 | GridVoltLimit2Low | u16 `0x200068be` | 1150 |
| HR 34 | GridVoltLimit2High | u16 `0x200068b8` | 2645 |
| HR 35 | GridVoltLimit2LowTime | u16 `0x200068ca` | 10 |
| HR 36 | GridVoltLimit2HighTime | u16 `0x200068c4` | 100 |
| HR 37 | GridVoltLimit3Low | u16 `0x200068c0` | 0 |
| HR 38 | GridVoltLimit3High | u16 `0x200068ba` | 2760 |
| HR 39 | GridVoltLimit3LowTime | u16 `0x200068cc` | 0 |
| HR 40 | GridVoltLimit3HighTime | u16 `0x200068c6` | 8 |
| HR 42 | GridFreqLimit1Low | u16 `0x200068d4` | 4700 |
| HR 43 | GridFreqLimit1High | u16 `0x200068ce` | 5200 |
| HR 44 | GridFreqLimit1LowTime | u16 `0x200068e0` | 10 |
| HR 45 | GridFreqLimit1HighTime | u16 `0x200068da` | 215 |
| HR 46 | GridFreqLimit2Low | u16 `0x200068d6` | 0 |
| HR 47 | GridFreqLimit2High | u16 `0x200068d0` | 0 |
| HR 48 | GridFreqLimit2LowTime | u16 `0x200068e2` | 0 |
| HR 49 | GridFreqLimit2HighTime | u16 `0x200068dc` | 0 |
| HR 50 | GridFreqLimit3Low | u16 `0x200068d8` | 0 |
| HR 51 | GridFreqLimit3High | u16 `0x200068d2` | 0 |
| HR 52 | GridFreqLimit3LowTime | u16 `0x200068e4` | 0 |
| HR 53 | GridFreqLimit3HighTime | u16 `0x200068de` | 0 |
| HR 59 | ReactivePowerCMDType | byte `0x200068b3` | 0 |
| HR 60 | ActivePowerPercentCMD | byte `0x200068ac` | 100 |
| HR 61 | ReactivePowerPercentCMD | byte `0x200068ad` | 0 |
| HR 62 | PFCMD | u16 `0x200068ee` | 1000 |
| HR 41, 54-58 | — | constant, no RAM read | — |

- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`). The 6000XP manual v1.7.3 is silent.
- **Sent to the DSP and ignored:** the ARM packs HR 27-36, 38-40, 42-45, 48, 49 and 59-62 into config blocks 8 and 10. No DSP release we have uses
  them ([trip points and times](#6000xp-the-dsp-discards-the-trip-times), [HR 59-62](#hr-59-62-never-used-on-either-model)).

#### Writes (6000XP)

From `tools/write6k.py`:

| reg | accepted |
|---|---|
| HR 25, 29, 33, 37 | 0-2299 (0-229.9 V) |
| HR 26, 30, 34, 38 | 2301-2999 (230.1-299.9 V) |
| HR 27, 42, 46, 50 | 4501-5999 (45.01-59.99 Hz) |
| HR 28, 43, 47, 51 | 5001-6499 (50.01-64.99 Hz) |
| all trip times | any word |
| HR 59 | 0-6, as on the 12000XP |
| HR 60 | 0-100 % |
| HR 61 | 0-60 % |
| HR 62 | 750-1000 and 1750-2000: a power factor of 0.750-1.000 either way (the second band read as the other sign, inferred) |

#### Why these ratings (6000XP, HR 25-62)

| field | basis |
|---|---|
| HR 25, 26, 37, 52, 53 | **n/a (unused):** the only ARM code touching them is the defaults, sanitizer, getter and writer, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control). [Rule and method](../provenance.md#never-used-fields-owner-decision-2026-12) |
| HR 27-36, 38-40, 42-45, 48, 49 | **n/a (unused):** the only ARM code touching them is the defaults, block filler, getter and writer. They are pushed in DSP blocks 8 and 10, which the `CCAA-xxxx12` DSP's config parser discards, and `CCAA-xxxx15` doesn't read them either ([receive-side proof](#6000xp-the-dsp-discards-the-trip-times)) |
| HR 46, 47, 50, 51 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 50 and 51 aren't sent, and HR 46 and 47 go in block 10, which no DSP from `0x0A` to `0x15` reads ([docs/76](../../../76-raising-confidence.md)) |
| HR 59, 60, 61 | **n/a (unused):** the only ARM code touching them is the defaults, sanitizer, flash load, getter, writer and the block-8 staging and filler (`0x16`, `0x18`, `0x17`). DSP `CCAA-xxxx12` has no block-8 case. On `ccaa-xx15xx` + `CCAA-xxxx15` the block is parsed into `0x9b08`, which nothing reads; the [rule](../provenance.md#never-used-fields-owner-decision-2026-12) accepts that proof ([trace](#hr-59-62-never-used-on-either-model)) |
| HR 62 | **n/a (unused):** as HR 59-61, with block 8 `0x1d`/`0x1e` and no staging. The block-8 case of `CCAA-xxxx15` stops at `0x1c`, so it never reads them |
| HR 41, 54-58 | **n/a (not served):** constant 0 on ccaa-xx12xx |

The names rest on the Modbus PDF. The Monitor Center Overview, as background, has HR 25-28 (p.22, p.40-41 "Grid Volt Connect Low(V)" / "High(V)", "Grid Freq
Connect Low(Hz)" / "High(Hz)") and HR 60 (p.22, p.41 "Active Power Percent(%)").

### IR 71-75 — AutoTest (grid-protection self-test)

#### Where each register lives (6000XP, IR 71-75)

| reg | served from |
|---|---|
| IR 71 | bytes `0x200070f8`, `0x200070f9` and `0x20006bde` combined |
| IR 72 | u16 `0x20007104` raw |
| IR 73 | u16 `0x20007100` raw |
| IR 74 | u16 `0x200070fe` raw |
| IR 75 | u16 `0x200070fc` raw |

**Shown as:** nothing. None is on the emulated segment LCD (`tools/seg6k.py`).

#### Why these ratings (6000XP, IR 71-75)

| field | basis |
|---|---|
| IR 71-75 | **low:** Modbus PDF only; 6000XP manual silent |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 71 b0-3 | AutoTestStart | enum | 1 | 0 | no | medium | no |
| IR 71 b4-7 | ubAutoTestStatus | enum | 1 | 0 | no | medium | no |
| IR 71 b8-11 | ubAutoTestStep | enum | 1 | 0 | no | medium | no |
| IR 72 | wAutoTestLimit | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | medium | no |
| IR 73 | uwAutoTestDefaultTime | s | 0.01 | 2 | no | medium | no |
| IR 74 | uwAutoTestTripValue | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | medium | no |
| IR 75 | uwAutoTestTripTime | ms | 1 | 0 | no | medium | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 23 | ConnectTime | s | 1 | 0 | no | medium | Modbus 0-600 (300) |
| HR 24 | ReconnectTime | s | 1 | 0 | no | medium | Modbus 0-3600 (300) |
| HR 25 | GridVoltConnLow | V | 0.1 | 1 | no | medium | Modbus 0-2299 (2200) |
| HR 26 | GridVoltConnHigh | V | 0.1 | 1 | no | medium | Modbus 2301-3200 (2520) |
| HR 27 | GridFreqConnLow | Hz | 0.01 | 2 | no | medium | Modbus 4500-5999 (4950) |
| HR 28 | GridFreqConnHigh | Hz | 0.01 | 2 | no | medium | Modbus 5001-6700 (5010) |
| HR 29 | GridVoltLimit1Low | V | 0.1 | 1 | no | medium | Modbus 0-2299; follows HR 33 (2112) |
| HR 30 | GridVoltLimit1High | V | 0.1 | 1 | no | medium | Modbus 2301-3200; follows HR 34 (2640) |
| HR 31 | GridVoltLimit1LowTime | s | 0.01 | 2 | no | medium | Modbus 1-65535 (2100) |
| HR 32 | GridVoltLimit1HighTime | s | 0.01 | 2 | no | medium | Modbus 1-65535 (1300) |
| HR 33 | GridVoltLimit2Low | V | 0.1 | 1 | no | medium | Modbus 0-2299; follows HR 29, HR 37 (1200) |
| HR 34 | GridVoltLimit2High | V | 0.1 | 1 | no | medium | Modbus 2301-3200; follows HR 30, HR 38 (2880) |
| HR 35 | GridVoltLimit2LowTime | s | 0.01 | 2 | no | medium | Modbus 1-65535 (200) |
| HR 36 | GridVoltLimit2HighTime | s | 0.01 | 2 | no | medium | Modbus 1-65535 (16) |
| HR 37 | GridVoltLimit3Low | V | 0.1 | 1 | no | medium | Modbus 0-2299; follows HR 33 (1200) |
| HR 38 | GridVoltLimit3High | V | 0.1 | 1 | no | medium | Modbus 2301-3200; follows HR 34 (2880) |
| HR 39 | GridVoltLimit3LowTime | s | 0.01 | 2 | no | medium | Modbus 1-65535 (200) |
| HR 40 | GridVoltLimit3HighTime | s | 0.01 | 2 | no | medium | Modbus 1-65535 (16) |
| HR 41 | GridVoltMovAvgHigh | V | 0.1 | 1 | no | medium | Modbus 2301-3200 (2640) |
| HR 42 | GridFreqLimit1Low | Hz | 0.01 | 2 | no | medium | Modbus 4500-5999; follows HR 46 (4850) |
| HR 43 | GridFreqLimit1High | Hz | 0.01 | 2 | no | medium | Modbus 5001-6700; follows HR 47 (5120) |
| HR 44 | GridFreqLimit1LowTime | s | 0.01 | 2 | no | medium | Modbus 1-65535 (30000) |
| HR 45 | GridFreqLimit1HighTime | s | 0.01 | 2 | no | medium | Modbus 1-65535 (30000) |
| HR 46 | GridFreqLimit2Low | Hz | 0.01 | 2 | no | medium | Modbus 4500-5999; follows HR 42, HR 50 (4650) |
| HR 47 | GridFreqLimit2High | Hz | 0.01 | 2 | no | medium | Modbus 5001-6700; follows HR 43, HR 51 (5200) |
| HR 48 | GridFreqLimit2LowTime | s | 0.01 | 2 | no | medium | Modbus 1-65535 (16) |
| HR 49 | GridFreqLimit2HighTime | s | 0.01 | 2 | no | medium | Modbus 1-65535 (16) |
| HR 50 | GridFreqLimit3Low | Hz | 0.01 | 2 | no | medium | Modbus 4500-5999; follows HR 46 (4650) |
| HR 51 | GridFreqLimit3High | Hz | 0.01 | 2 | no | medium | Modbus 5001-6700; follows HR 47 (5200) |
| HR 52 | GridFreqLimit3LowTime | s | 0.01 | 2 | no | medium | Modbus 1-65535 (16) |
| HR 53 | GridFreqLimit3HighTime | s | 0.01 | 2 | no | medium | Modbus 1-65535 (16) |
| HR 54 | MaxQPercentForQV | % | 1 | 0 | no | medium | Modbus 0-80, 100-180 (44) |
| HR 55 | V1L | V | 0.1 | 1 | no | medium | Modbus 0-65535 (2352) |
| HR 56 | V2L | V | 0.1 | 1 | no | medium | Modbus 0-2299 (2208) |
| HR 57 | V1H | V | 0.1 | 1 | no | medium | Modbus 0-3200 (2448) |
| HR 58 | V2H | V | 0.1 | 1 | no | medium | Modbus 2301-3200 (2592) |
| HR 59 | ReactivePowerCMDType | enum | — | — | no | medium | Modbus 0-7 (0) |
| HR 60 | ActivePowerPercentCMD | % | 1 | 0 | no | medium | Modbus 0-100 (100) |
| HR 61 | ReactivePowerPercentCMD | % | 1 | 0 | no | medium | Modbus 0-80 (0) |
| HR 62 | PFCMD | — | 0.001 | 3 | no | medium | Modbus 750-1000, 1750-2000 (1000) |

<!-- End of the generated part. -->

### HR 23-24 — ConnectTime / ReconnectTime

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 23 | `0x2000d582` u16 |
| HR 24 | `0x2000d584` u16 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 23, HR 24 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py grid`): they set the countdown before connecting to the grid, two half-second counts per unit. HR 24 is the one used after a fault, HR 23 otherwise |

### HR 25-62 — grid-code protection + reactive

#### Where each register lives (XR 60, HR 25-62)

| reg | served from |
|---|---|
| HR 25 | `0x2000d5ca` u16 |
| HR 26 | `0x2000d5c8` u16 |
| HR 27 | `0x2000d5ce` u16 |
| HR 28 | `0x2000d5cc` u16 |
| HR 29 | `0x2000d59a` u16 |
| HR 30 | `0x2000d596` u16 |
| HR 31 | `0x2000d59c` u16 |
| HR 32 | `0x2000d598` u16 |
| HR 33 | `0x2000d5a2` u16 |
| HR 34 | `0x2000d59e` u16 |
| HR 35 | `0x2000d5a4` u16 |
| HR 36 | `0x2000d5a0` u16 |
| HR 37 | `0x2000d5aa` u16 |
| HR 38 | `0x2000d5a6` u16 |
| HR 39 | `0x2000d5ac` u16 |
| HR 40 | `0x2000d5a8` u16 |
| HR 41 | `0x2000d5c6` u16 |
| HR 42 | `0x2000d5b2` u16 |
| HR 43 | `0x2000d5ae` u16 |
| HR 44 | `0x2000d5b4` u16 |
| HR 45 | `0x2000d5b0` u16 |
| HR 46 | `0x2000d5ba` u16 |
| HR 47 | `0x2000d5b6` u16 |
| HR 48 | `0x2000d5bc` u16 |
| HR 49 | `0x2000d5b8` u16 |
| HR 50 | `0x2000d5c2` u16 |
| HR 51 | `0x2000d5be` u16 |
| HR 52 | `0x2000d5c4` u16 |
| HR 53 | `0x2000d5c0` u16 |
| HR 54 | `0x2000d5e0` u8 |
| HR 55 | `0x2000d5d6` u16 |
| HR 56 | `0x2000d5d8` u16 |
| HR 57 | `0x2000d5da` u16 |
| HR 58 | `0x2000d5dc` u16 |
| HR 59 | `0x2000d589` u8 |
| HR 60 | `0x2000d58a` u8 |
| HR 61 | `0x2000d58b` u8 |
| HR 62 | `0x2000d5d2` u16 |

#### Why these ratings (XR 60, HR 25-62)

| field | basis |
|---|---|
| HR 25, HR 26, HR 27, HR 28 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py grid`): the DSP allows connection only between these limits, 0.1 V and 0.01 Hz |
| HR 29, HR 30 | **medium:** the firmware compares it with the grid voltage, IR 12 |
| HR 31, HR 32, HR 35, HR 36, HR 39, HR 40, HR 44, HR 45, HR 48, HR 49, HR 52, HR 53 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py grid`): each limit trips after its own time, and the count works out at value × 10 ms at 50 Hz. The DSP counts mains cycles, so 60 Hz needs more of them. With HR 179 bit 5 set the same number means 0.1 s |
| HR 33, HR 34 | **medium:** the write limits place it on the same scale and on the correct side of the other trip points |
| HR 37, HR 38 | **medium:** the write limits place it on the same scale and on the correct side of the other trip points |
| HR 41 | **medium:** the write limits place it on the same scale and on the correct side of the other trip points |
| HR 42, HR 43 | **medium:** the firmware compares it with the grid frequency, IR 15 |
| HR 46, HR 47 | **medium:** the write limits place it on the same scale and on the correct side of the other trip points |
| HR 50, HR 51 | **medium:** the write limits place it on the same scale and on the correct side of the other trip points |
| HR 54 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py reactive`): the largest reactive power of the Q(V) curve, % of rated power |
| HR 55, HR 56, HR 57, HR 58 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py reactive`): moving them moves the corners of the Q(V) curve, 0.1 V |
| HR 59 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py reactive`): 0 = unity, 1 = fixed power factor (HR 62), 4 and 5 = fixed reactive power of either sign (HR 61), 6 = Q(V). 2 follows a load curve that also depends on the grid type, 3 did nothing, 7 is a second Q(V) mode (📖) |
| HR 60 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): sets the active power limit, % of rated power |
| HR 61 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py reactive`): sets the reactive power in modes 4 and 5, % of rated power |
| HR 62 | **medium:** the write limits (750-1000 and 1750-2000) are the Modbus PDF's power-factor encoding |

### IR 71-75 — AutoTest (grid-protection self-test)

#### Where each register lives (XR 60, IR 71-75)

| reg | served from |
|---|---|
| IR 71 | `0x2000eb8b` u8, `0x2000eb8c` u8, `0x2000eb8a` u8 |
| IR 72 | `0x2000ea3c` u16 |
| IR 73 | `0x2000ea40` u16 |
| IR 74 | `0x2000ea42` u16 |
| IR 75 | `0x2000ea44` u16 |

#### Why these ratings (XR 60, IR 71-75)

| field | basis |
|---|---|
| IR 71 b0-3, IR 71 b4-7, IR 71 b8-11 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): HR 98 = 1 starts it, steps 1-8 run in the order the Modbus PDF lists, and the status goes 0, 1, then 3 (voltage) or 4 (frequency), and 5 at the end. A trip that is too slow gives 2 |
| IR 72, IR 74 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): IR 72 starts at the step's trip limit and moves toward the grid value, 0.1 V or 0.01 Hz per count; IR 74 is the grid value when it trips |
| IR 73 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): the step's trip-time setting copied raw. It counts 10 ms, not the Modbus PDF's ms: a setting of 6 passes with a measured 60 ms and fails with 200 ms |
| IR 75 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): the trip time the DSP measured, in ms |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 23 | ConnectTime | — | — | — | no | n/a (inherited) | Modbus 0-600 (300) |
| HR 24 | ReconnectTime | s | 1 | 0 | no | medium | Modbus 0-3600 (300) |
| HR 25 | GridVoltConnLow | — | — | — | no | n/a (inherited) | Modbus 0-2399 (2200) |
| HR 26 | GridVoltConnHigh | — | — | — | no | n/a (inherited) | Modbus 2401-3200 (2520) |
| HR 27 | GridFreqConnLow | — | — | — | no | n/a (inherited) | Modbus 4500-5999 (5950) |
| HR 28 | GridFreqConnHigh | — | — | — | no | n/a (inherited) | Modbus 5001-6700 (6010) |
| HR 29 | GridVoltLimit1Low | V | 0.1 | 1 | no | medium | Modbus 1200-2399 (2112) |
| HR 30 | GridVoltLimit1High | V | 0.1 | 1 | no | medium | Modbus 2401-2880 (2640) |
| HR 31 | GridVoltLimit1LowTime | s | 0.01 | 2 | no | high | Modbus 1-65535 (2100) |
| HR 32 | GridVoltLimit1HighTime | s | 0.01 | 2 | no | high | Modbus 1-65535 (1300) |
| HR 33 | GridVoltLimit2Low | V | 0.1 | 1 | no | medium | Modbus 1200-2112 (1200) |
| HR 34 | GridVoltLimit2High | V | 0.1 | 1 | no | medium | Modbus 2640-2880 (2880) |
| HR 35 | GridVoltLimit2LowTime | s | 0.01 | 2 | no | high | Modbus 1-65535 (200) |
| HR 36 | GridVoltLimit2HighTime | s | 0.01 | 2 | no | high | Modbus 1-65535 (16) |
| HR 37 | GridVoltLimit3Low | V | 0.1 | 1 | no | medium | Modbus 0-1200 (1200) |
| HR 38 | GridVoltLimit3High | V | 0.1 | 1 | no | medium | Modbus 2880-3200 (2880) |
| HR 39 | GridVoltLimit3LowTime | s | 0.01 | 2 | no | high | Modbus 1-65535 (200) |
| HR 40 | GridVoltLimit3HighTime | s | 0.01 | 2 | no | high | Modbus 1-65535 (16) |
| HR 41 | GridVoltMovAvgHigh | V | 0.1 | 1 | no | medium | Modbus 2401-3200 (2640) |
| HR 42 | GridFreqLimit1Low | Hz | 0.01 | 2 | no | medium | Modbus 5650-5999 (5850) |
| HR 43 | GridFreqLimit1High | Hz | 0.01 | 2 | no | medium | Modbus 5001-6200 (6120) |
| HR 44 | GridFreqLimit1LowTime | s | 0.01 | 2 | no | high | Modbus 1-65535 (30000) |
| HR 45 | GridFreqLimit1HighTime | s | 0.01 | 2 | no | high | Modbus 1-65535 (30000) |
| HR 46 | GridFreqLimit2Low | Hz | 0.01 | 2 | no | medium | Modbus 5650-5850 (5650) |
| HR 47 | GridFreqLimit2High | Hz | 0.01 | 2 | no | medium | Modbus 6120-6200 (6200) |
| HR 48 | GridFreqLimit2LowTime | s | 0.01 | 2 | no | high | Modbus 1-65535 (16) |
| HR 49 | GridFreqLimit2HighTime | s | 0.01 | 2 | no | high | Modbus 1-65535 (16) |
| HR 50 | GridFreqLimit3Low | Hz | 0.01 | 2 | no | medium | Modbus 4500-5650 (5650) |
| HR 51 | GridFreqLimit3High | Hz | 0.01 | 2 | no | medium | Modbus 6200-6700 (6200) |
| HR 52 | GridFreqLimit3LowTime | s | 0.01 | 2 | no | high | Modbus 1-65535 (16) |
| HR 53 | GridFreqLimit3HighTime | s | 0.01 | 2 | no | high | Modbus 1-65535 (16) |
| HR 54 | MaxQPercentForQV | — | — | — | no | n/a (inherited) | Modbus 0-80 (44) |
| HR 55 | V1L | — | — | — | no | n/a (inherited) | Modbus 0-65535 (2352) |
| HR 56 | V2L | — | — | — | no | n/a (inherited) | Modbus 0-2399 (2208) |
| HR 57 | V1H | — | — | — | no | n/a (inherited) | Modbus 0-3200 (2448) |
| HR 58 | V2H | — | — | — | no | n/a (inherited) | Modbus 2401-3200 (2592) |
| HR 59 | ReactivePowerCMDType | — | — | — | no | n/a (inherited) | Modbus 0-7 (0) |
| HR 60 | ActivePowerPercentCMD | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) |
| HR 61 | ReactivePowerPercentCMD | — | — | — | no | n/a (inherited) | Modbus 0-80 (100) |
| HR 62 | PFCMD | — | — | — | no | n/a (inherited) | Modbus 750-1000, 1750-2000 (1000) |

<!-- End of the generated part. -->

### HR 23-24 — ConnectTime / ReconnectTime

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **HR 24 is live.** After the grid comes back, `0x08036160` counts HR 24 × 100 passes before the relay logic (`0x080278FC`) may close the grid relay again. In emulation 1, 30 and 300 took 100, 3000 and 30 000 passes.
- **HR 23 does nothing here.** The first connection after a start doesn't use it.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 24 | **medium:** the countdown was run in emulation, and the shared settings block and the Modbus PDF give the name. The GridBOSS manual is silent, and the site's GridBOSS script has only a parameter name for it. Seconds fit a pass of 10 ms, as the trip times do |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

### HR 25-62 — grid-code protection + reactive

- **HR 29-53 are live: the GridBOSS runs its own grid protection.** `0x08035268` checks the voltage and `0x08035A68` the frequency, each against three levels. Tripping raises warnings W017 and W018 ([gridboss-status](gridboss-status.md)).
- **Trip times are 0.01 s**, or 0.1 s with [HR 179 bit 5](function-switches-2.md#gridboss) set. The defaults read that way are the IEEE 1547 times: 21 s, 13 s, 2 s and 0.16 s for voltage, 300 s and 0.16 s for frequency.
- **The defaults above are for a 240 V, 60 Hz US setup.** [HR 203 and HR 205](grid.md#gridboss) reload the whole set, so read the unit's own values.
- **HR 37 and 38** also set the accepted generator voltage ([Q41](../../../31-factory-quirks.md#q41--gridboss-generator-limits-differ-from-the-manual)).
- **The connection window (HR 25-28) is not used.** Neither is anything from HR 54 up.
- ⚠️ **Don't offer these for writing.** They are the grid code's protection limits.

#### Why these ratings (GridBOSS, HR 25-62)

| field | basis |
|---|---|
| HR 31-32, 35-36, 39-40, 44-45, 48-49, 52-53 | **high:** as below, and the Monitor Center site script for the GridBOSS shows these times divided by 100, or by 10 with `FUNC_TRIP_TIME_UNIT` on. That is our 0.01 s, and 0.1 s with HR 179 bit 5 |
| the trip points, HR 29-30, 33-34, 37-38, 41-43, 46-47, 50-51 | **medium:** both checks were run in emulation on both images, and GridBOSS manual v2.0.8 §12.3 (p.71) describes W017 and W018 by the three limits, their times and `Grid Volt Mov Avg High`. Its Monitor Center chapter doesn't list them. The site script reads them too, but gives only their parameter names, which don't count |
| trip-time unit | **medium:** the count is in passes. 10 ms a pass is inferred from HR 24 and from the match with the IEEE 1547 times |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### HR 23-24 — ConnectTime / ReconnectTime

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 23 ConnectTime | Modbus PDF p.15 | `ConnectTime` | grid connection waiting time, 30-600 s |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Connection delay time` | Rule 21 enter-service delay: default 300 s, adjustable 1-600 s |
|  | Monitor Center Overview p.22, p.40 | `Connect Time(s)` | how long the inverter waits to connect once PV is ready and the grid is inside the connect voltage and frequency window |
|  | others | — | silent (no screen on any model; no EG4 manual entry) |
| HR 24 ReconnectTime | Modbus PDF p.15 | `ReconnectTime` | reconnection waiting time, 0-900 s |
|  | 18kPV LCD | `Reconnect time(S)` Advanced grid-regulation page (p43; shown on p44, p45) | editable, whole seconds |
|  | 18kPV manual p.50 | `Reconnect time(S)` (Advanced figure) | label only, next to `Grid regulation` |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Reconnection delay time` | Rule 21 table: default 300 s, adjustable 1-600 s |
|  | Monitor Center Overview p.22, p.40 | `Reconnect Time(s)` | after an abnormal grid event (voltage or frequency swings), the wait before the inverter tries to reconnect |

| field | our description vs the Monitor Center |
|---|---|
| HR 23 ConnectTime | adds: the per-model range and default, and the link to HR 25-28. Its "once PV is ready" condition isn't traced |
| HR 24 ReconnectTime | adds: the per-model range and default |

#### Trace evidence (12000XP)

- **Modbus end (read):** getter `sub_0801d48c` reads `0x2000cd61` (HR 23) / `0x2000cd62` (HR 24), u8 zero-extended (probe `0x34 → 0x0034`). Bare-boot values 30 / 60.
- **Modbus end (write):** writer `sub_0801f596` @`0x080200c8` (HR 23) / `0x08020104` (HR 24): reject `0` and `≥0x100` with exception 3, else `strb` to the byte and set a change flag (bit 6) if the value differs.
- **Defaults / sanitizer:** `sub_08012f06` stores 30 / 60; `sub_08013808` (config-load check) rewrites a stored `0` to 30 / 60.
- **HMI end:** `tools/ramxref.py 0x2000cd5c 0x2000cda0` finds only six functions touching this block — defaults, sanitizer, flash validator `sub_08016652`, the HR getter and writer, and `sub_0801319a` (writes neighbour `0x2000cd65` only). **No HMI function reads it.**
- **Render check:** not applicable (no screen).

#### 12000XP write range (black-box)

- Fresh-boot factory writes: HR 23 = 0/1/255/256 give reject:3 / accept / accept / reject:3. HR 24 = 1/60/255/256 give
  accept ×3 / reject:3.
- The T24 sweep agrees: `23:29` is accepted and `23:600` is reject:3. Its HR 24 probes (0, 900, 901) all fall outside 1-255, which
  can look like a missing precondition ([docs/31 Q11](../../../31-factory-quirks.md)). There is none.

#### Names and terminology

Ours stores HR 23 as one byte too ([`settings_map.h`](../../../../include/inv/settings_map.h)), so it matches the factory width, and
our validator enforces 1-255 for both.

#### Never used on the 12000XP, used on the newer 6000XP

**12000XP (`ceaa-07xx`):**

- **Readers** of `0x2000cd61`/`cd62`: the defaults writer `sub_08012f06`, the sanitizer `sub_08013808`, the getter `sub_0801d48c` and
  the writer `sub_0801f596`. Other loads of the block base use offsets `+0x44` and up.
- **DSP push:** a single-write sweep over DSP blocks 0-15, full frames, each value on its own fresh boot (HR 23 and HR 24 each 29 vs
  200 and 1 vs 255): no byte moves. Block 9 `0x17`-`0x1b` is clock residue and is left out. Control: HR 21 bit 1 moves block 0
  `0x2c`. The [push matrix](../../ARM-USART3-DSP/hr-push-matrix.md) lists HR 23 the same way, as stored-only.

**Latest 12000XP releases checked (2026-12-21).** Whether a newer 12000XP build starts using HR 23/24 the way `CCAA-xxxx15` does on the 6000XP:

- **EG4's update server** (`monitor.eg4electronics.com`, records 140-420): its newest 12000XP files are `ceaa-05xx_com_vE_250325` and `CEAA-xx07_dsp_vE_250325`. Both are older than the `ceaa-07xx_vE_260214` / `CEAA-xx09_vE_260113` pair this doc rates.
- **LuxPower's update server** (`server.luxpowertek.com`, records 1400-1700, and its 12000XP list): no 12000XP record newer than `ceaa-06xx_vE_260117` (Lux 1375) and `CEAA-xx08_vE_260128` (Lux 1376).
- **Lux `ceaa-06xx_vE_260117`** (static only; flat md5 `9ee5203e46612da601ad87483843d6d8`): HR 23/24 are the bytes `0x2000d219`/`d21a`. The getter's HR 23/24 cases are at `0x08032448`, from base `0x2000d214`. Their readers are only the defaults writer `sub_08012576`, the sanitizer `sub_08012ec0`, the getter `sub_08032000` and the writer `sub_080341ce`. There is no block-8 staging like the 6000XP's, so nothing carries them to the DSP.
- So no 12000XP build on either server acts on HR 23/24. A later release could still change that; recheck when one appears.

#### 12000XP DSP: a timer nothing feeds

Static analysis (Ghidra C28x decompile, 2026-12-22) of `CEAA-xx09_vE_260113`, the DSP of release `EG4_ceaa-0709` (ARM `07`, DSP `09`):

- **The timer:** `FUN_0009b2f5` is the counterpart of the 6000XP `CCAA-xxxx15`'s `FUN_003f0872`. It counts at `0xab81` up to a limit at
  `0xab82` = 50 × one of two bytes in the long at `0xae0a`: the top byte while state bit `0xadc0 & 0x80` is set, else bits 16-23. When it
  expires it sets `0xadc0 |= 0x40`, which `FUN_0009673b` needs before it copies a requested mode (`0xade8` high byte, `0x10` or `4`) into
  `0xb05f`. It is called from `0x9b488`, in the task registered from `0x9b42f`.
- **It is gated:** only with `0xae00 & 0x1f` (HR 0 bits 0-4, block 0 `0x18`) equal to 8 or 16. With any other selector the bit is set at
  once and there is no delay.
- **Nothing writes `0xae0a`:** all resolved references are the timer's two reads. The config parser `FUN_00092f59` (blocks 0-9) and the
  settings defaults `FUN_00099731` skip it, none of the 537 `.cinit` records covers it, `tools/ghidra/Gaps.java` finds no other
  reference, and every pointer loaded with `0xae00` is used only for reads at offsets 0-4.
- **Inferred:** the delays are therefore whatever that RAM holds at power-up, probably 0 (no delay). It looks like the DSP half of a
  feature whose ARM half hasn't shipped in `ceaa-07xx`.
- **Older DSPs have no such timer:** in `CEAA-xx03_DSP_vE_241106` (`FUN_0009707b`) and `CEAA-xx08_vE_260128` (`FUN_0009732e`) the same mode
  copy has no wait bit.
- **ARM re-check on `ceaa-07xx`** (emulated, 5 vs 200, fresh boot each): HR 23 and 24 store and read back, and no byte of blocks 0-15 moves
  with HR 0 bits 0-4 at 0, 1, 8 or 16. About 50 s of steady running after boot reads neither byte.
- **Recheck on a newer release:** an EG4 forum post (March 2026) mentions a beta `ceaa-00080a`, by the naming ARM `08` with DSP `0A`. It
  isn't on either update server (checked 2026-12-22).

#### 6000XP: where they go

**`ccaa-xx12xx` + `CCAA-xxxx12`: no effect.**

- The ARM readers are storage only (defaults `sub_08014d28`, sanitizer `sub_080157ec`, getter, writer) plus the block-8 staging
  routine `0x0801f0da`, which the filler calls. It puts HR 24 at block 8 `0x19` and HR 23 at `0x1a`. `ramxref` files that routine under
  the preceding `sub_0801f092`, which can make the two bytes look live on the ARM
  ([grid-protection](#6000xp-the-dsp-discards-the-trip-times)).
- The DSP drops block 8, and it has no wait bit: its mode copy `FUN_003f3342` tests none. On its own, this release would meet the never-used rule's receive-side case.

**`ccaa-xx15xx_260519` + `CCAA-xxxx15`: connect and reconnect delays.**

- **ARM:** HR 23 and 24 are u16s at settings `+0x94`/`+0x96` (base `0x20009df8`) and fill block 8 `0x19`-`0x1c` as two BE16s, HR 24
  first. The readers have the same roles: defaults `sub_08014e98`, sanitizer `sub_08015b00`, getter `sub_08036750`, writer
  `sub_08038750`, staging `0x08020ee4`.
- **DSP timer:** the DSP parses them into `0x9b0a`. `FUN_003f0872` sets a timer's count limit (`0x9683`) to 50 × HR 23, or × HR 24 when
  state bit `0x9ac5 & 0x80` is set. When the count reaches it, the routine sets `0x9ac5 |= 0x40`.
- **It is gated by the grid selector:** the delay runs only while `0x9b00 & 0x1f` (HR 0 bits 0-4, block 0 `0x18`) is 3 or 4. Otherwise the
  routine sets `0x9ac5 |= 0x40` at once, so there is no delay. Our unit readings show selector 1.
- **What it holds back:** in `FUN_003f3412` that bit gates whether a requested mode (`0x9ae0` high byte, values `0x10`/`4`) is copied
  into `0x9961`'s high byte, so the delay holds back that mode change.
- **It runs:** `FUN_003f0872` runs from the code at `0x3f147e`, which `FUN_003f5180` registers as a task (slot 2, period `0x12c`) on the
  path from the reset vector (`0x3e9033` → `FUN_003f52c8` → `FUN_003f540e` → `FUN_003f5170` → `FUN_003f5180`).
- **Inferred:** the meanings of the bits and modes, and a 20 ms tick (from the × 50), which makes the delays seconds.

Full trace: [HR 59-62 section](#hr-59-62-never-used-on-either-model).

#### Conflicts

- **12000XP range:** the Modbus PDF says 30-600 s and 0-900 s; the factory accepts 1-255 s in one byte. Rated medium rather than
  conflict, because only the Modbus PDF disagrees and the firmware range is confirmed black-box.
- **6000XP HR 23 default:** the code default is 0, a value its own write path refuses.

### HR 25-62 — grid-code protection + reactive

#### Labels by source (HR 25-62)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 25 GridVoltConnLow | Modbus PDF p.15 | `GridVoltConnLow` | low end of the allowed grid-connect voltage, 0.1 V, set by the grid regulation |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Applicable voltage low` | Rule 21 enter-service limit, fixed at 91.7 %Vnom |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings, a Monitor Center chapter) | `Grid Volt Connect Low (V)` | one of the four limits the grid must be inside before the inverter connects |
|  | Monitor Center Overview p.22, p.40 | `Grid Volt Connect Low(V)` | the grid-connect voltage range; p.40: from 0 up to the nominal, which follows the grid-voltage setting (208 or 240 V) |
| HR 26 GridVoltConnHigh | Modbus PDF p.15 | `GridVoltConnHigh` | high end of the allowed grid-connect voltage, 0.1 V |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Applicable voltage high` | default 105 %Vnom, adjustable 105-106 %Vnom |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Grid Volt Connect High (V)` | as for the low limit |
|  | Monitor Center Overview p.22, p.40 | `Grid Volt Connect High(V)` | the grid-connect voltage range; p.40: from the nominal up to 320 |
| HR 27 GridFreqConnLow | Modbus PDF p.15 | `GridFreqConnLow` | low end of the grid-connect range, 0.01 Hz (its text says voltage range) |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Applicable frequency low` | default 59.5 Hz, adjustable 59.0-59.9 Hz |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Grid Freq Connect Low (Hz)` | as for the voltage limits |
|  | Monitor Center Overview p.22, p.41 | `Grid Freq Connect Low(Hz)` | the grid-connect frequency range; p.41: from 45 up to the nominal (50 or 60 Hz) |
| HR 28 GridFreqConnHigh | Modbus PDF p.15 | `GridFreqConnHigh` | high end of the grid-connect range, 0.01 Hz (its text says voltage range) |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Applicable frequency high` | default 60.1 Hz, adjustable 60.1-61.0 Hz |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Grid Freq Connect High (Hz)` | as for the voltage limits |
|  | Monitor Center Overview p.22, p.40 | `Grid Freq Connect High(Hz)` | p.22: the grid-connect frequency range; p.40 repeats the voltage line instead (a voltage range from nominal to 320) |
| HR 29/33/37 GridVoltLimit1/2/3Low | Modbus PDF p.15-16 | `GridVoltLimit1Low` / `GridVoltLimit2Low` / `GridVoltLimit3Low` | level 1/2/3 undervoltage protection point, 0.1 V |
|  | 18kPV LCD | `LV1` / `LV2` / `LV3` threshold box, Advanced grid table (p43 editable; shown on p44, p45) | 0.1 V, `V` |
|  | 18kPV manual p.50 | `LV1` / `LV2` / `LV3` (Advanced figure) | label and unit box only |
|  | 18kPV LCD Menu Map | `Low Voltage (LV1-3) Voltage(V)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Volt Limit1 Low(V)` (LV1), `Grid Volt Limit2 Low(V)` (LV2) | UL 1741 SA trip table: LV1 default 88 %Vnom (0-88), LV2 50 %Vnom (0-50); no level 3 |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Grid Volt Limit 1-3 Low (V)` | the lowest grid voltage the inverter accepts |
| HR 30/34/38 GridVoltLimit1/2/3High | Modbus PDF p.15-16 | `GridVoltLimit1High` / `GridVoltLimit2High` / `GridVoltLimit3High` | level 1/2/3 overvoltage protection point, 0.1 V |
|  | 18kPV LCD | `HV1` / `HV2` / `HV3` threshold box, Advanced grid table (p43 editable; shown on p44, p45) | 0.1 V, `V` |
|  | 18kPV manual p.50 | `HV1` / `HV2` / `HV3` (Advanced figure) | label and unit box only |
|  | 18kPV LCD Menu Map | `High Voltage (HV1-3) Voltage(V)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Volt Limit1 High(V)` (HV1), `Grid Volt Limit2 High(V)` (HV2) | HV1 default 110 %Vnom (110-120), HV2 fixed 120 %Vnom; no level 3 |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Grid Volt Limit 1-3 High (V)` | the highest grid voltage the inverter accepts |
| HR 31/35/39 GridVoltLimit1/2/3LowTime | Modbus PDF p.15-16 | `GridVoltLimit1LowTime` / `GridVoltLimit2LowTime` / `GridVoltLimit3LowTime` | level 1/2/3 undervoltage protection time, in an undefined "main period" |
|  | 18kPV LCD | `LV1` / `LV2` / `LV3` time box, Advanced grid table (p43; p44, p45) | `S`, two decimals (0.01 s) |
|  | 18kPV manual p.50 | `LV1` / `LV2` / `LV3` time box (Advanced figure) | unit `S` |
|  | 18kPV LCD Menu Map | `Low Voltage (LV1-3) Voltage(V)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Volt Limit1 Low Time`, `Grid Volt Limit2 Low Time` | LV1 default 21 s (2-50 s), LV2 2 s (160 ms-21 s); a note says times are entered as a count of grid cycles; no level 3 |
| HR 32/36/40 GridVoltLimit1/2/3HighTime | Modbus PDF p.15-16 | `GridVoltLimit1HighTime` / `GridVoltLimit2HighTime` / `GridVoltLimit3HighTime` | level 1/2/3 overvoltage protection time, in an undefined "main period" |
|  | 18kPV LCD | `HV1` / `HV2` / `HV3` time box, Advanced grid table (p43; p44, p45) | `S`, two decimals (0.01 s) |
|  | 18kPV manual p.50 | `HV1` / `HV2` / `HV3` time box (Advanced figure) | unit `S` |
|  | 18kPV LCD Menu Map | `High Voltage (HV1-3) Voltage(V)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Volt Limit1 High Time`, `Grid Volt Limit2 High Time` | HV1 default 13 s (1-13 s), HV2 fixed 160 ms; same cycles note; no level 3 |
| HR 41 GridVoltMovAvgHigh | Modbus PDF p.16 | `GridVoltMovAvgHigh` | over-voltage protection point on the sliding-average grid voltage, 0.1 V |
|  | 18kPV manual v2.4.2 p.50 (Installer Settings) | `Grid Volt Mov Avg High(V)` | label only |
| HR 42/46/50 GridFreqLimit1/2/3Low | Modbus PDF p.16-17 | `GridFreqLimit1Low` / `GridFreqLimit2Low` / `GridFreqLimit3Low` | level 1/2/3 under-frequency protection point, 0.01 Hz |
|  | 18kPV LCD | `LF1` / `LF2` / `LF3` threshold box, Advanced grid table (p43 editable; shown on p44, p45) | 0.01 Hz, `Hz` |
|  | 18kPV manual p.50 | `LF1` / `LF2` / `LF3` (Advanced figure) | label and unit box only |
|  | 18kPV LCD Menu Map | `Low Freq (LF1-3) Freq(Hz)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Freq Limit1 Low(V)` (LF1), `Grid Freq Limit2 Low(V)` (LF2) | LF1 default 58.5 Hz (50.0-59.0), LF2 56.5 Hz (50.0-57.0); the labels carry `(V)` though the values are Hz; no level 3 |
|  | 18kPV manual v2.4.2 p.50 (Installer Settings) | `Grid Freq Limit 1-3 Low (Hz)` | the lowest grid frequency the inverter accepts |
| HR 43/47/51 GridFreqLimit1/2/3High | Modbus PDF p.16-17 | `GridFreqLimit1High` / `GridFreqLimit2High` / `GridFreqLimit3High` | level 1/2/3 over-frequency protection point, 0.01 Hz |
|  | 18kPV LCD | `HF1` / `HF2` / `HF3` threshold box, Advanced grid table (p43 editable; shown on p44, p45) | 0.01 Hz, `Hz` |
|  | 18kPV manual p.50 | `HF1` / `HF2` / `HF3` (Advanced figure) | label and unit box only |
|  | 18kPV LCD Menu Map | `High Freq (HF1-3) Freq(Hz)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Freq Limit1 High(V)` (HF1), `Grid Freq Limit2 High(V)` (HF2) | HF1 default 61.2 Hz (61.0-66.0), HF2 62.0 Hz (61.8-66.0); `(V)` as above; no level 3 |
|  | 18kPV manual v2.4.2 p.50 (Installer Settings) | `Grid Freq Limit 1-3 High (Hz)` | the highest grid frequency the inverter accepts |
| HR 44/48/52 GridFreqLimit1/2/3LowTime | Modbus PDF p.16-17 | `GridFreqLimit1LowTime` / `GridFreqLimit2LowTime` / `GridFreqLimit3LowTime` | level 1/2/3 under-frequency protection time, in an undefined "main period" |
|  | 18kPV LCD | `LF1` / `LF2` / `LF3` time box, Advanced grid table (p43; p44, p45) | `S`, two decimals (0.01 s) |
|  | 18kPV manual p.50 | `LF1` / `LF2` / `LF3` time box (Advanced figure) | unit `S` |
|  | 18kPV LCD Menu Map | `Low Freq (LF1-3) Freq(Hz)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Freq Limit1 Low Time`, `Grid Freq Limit2 Low Time` | LF1 default 300 s (180-1000 s), LF2 160 ms (160 ms-1000 s); same cycles note; no level 3 |
| HR 45/49/53 GridFreqLimit1/2/3HighTime | Modbus PDF p.16-17 | `GridFreqLimit1HighTime` / `GridFreqLimit2HighTime` / `GridFreqLimit3HighTime` | level 1/2/3 over-frequency protection time, in an undefined "main period" |
|  | 18kPV LCD | `HF1` / `HF2` / `HF3` time box, Advanced grid table (p43; p44, p45) | `S`, two decimals (0.01 s) |
|  | 18kPV manual p.50 | `HF1` / `HF2` / `HF3` time box (Advanced figure) | unit `S` |
|  | 18kPV LCD Menu Map | `High Freq (HF1-3) Freq(Hz)/Time(S)` | the level's threshold and time |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Grid Freq Limit1 High Time`, `Grid Freq Limit2 High Time` | HF1 default 300 s (180-1000 s), HF2 160 ms (160 ms-1000 s); same cycles note; no level 3 |
| HR 54 MaxQPercentForQV | Modbus PDF p.17 | `MaxQPercentForQV` | maximum reactive power of the Q(V) curve, % |
| HR 55 V1L | Modbus PDF p.17 | `V1L` | Q(V) curve undervoltage point 1, 0.1 V |
| HR 56 V2L | Modbus PDF p.17 | `V2L` | Q(V) curve undervoltage point 2, 0.1 V |
| HR 57 V1H | Modbus PDF p.17 | `V1H` | Q(V) curve overvoltage point 1, 0.1 V |
| HR 58 V2H | Modbus PDF p.17 | `V2H` | Q(V) curve overvoltage point 2, 0.1 V |
| HR 59 ReactivePowerCMDType | Modbus PDF p.17 | `ReactivePowerCMDType` | reactive-power command type 0-7: unity PF, fixed PF, default PF curve (US: Q(P)), custom PF curve, capacitive Q %, inductive Q %, Q(V) curve, Q(V) dynamic |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Reactive Power Type` | the screenshot shows one option, `0 - Unit power factor` |
| HR 60 ActivePowerPercentCMD | Modbus PDF p.17 | `ActivePowerPercentCMD` | active-power percentage setting, %, 0-100 |
|  | Lux LXP-LB-US 12K manual p.50 (18kPV) | `Maximum Active Power(%)` | Rule 21 active power limit mode: default 100, 0-100 |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Active Power Percent (%)` | the inverter's maximum AC output, as a percentage |
|  | Monitor Center Overview p.22, p.41 | `Active Power Percent(%)` | caps the inverter's output power; p.41: on an 18kPV 100 % is 12 kW, 50 % is 6 kW |
| HR 61 ReactivePowerPercentCMD | Modbus PDF p.17 | `ReactivePowerPercentCMD` | reactive-power percentage setting, %, 0-60 |
|  | Lux LXP-LB-US 12K manual p.48 (18kPV) | `Constant Reactive Power` | constant reactive power mode: default 44 % of nameplate apparent power, 0-60 %; under/over-excited picked separately |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `Reactive Power Percent (%)` | label only |
| HR 62 PFCMD | Modbus PDF p.17 | `PFCMD` | power-factor setting at 0.001: 750-1000 under-excited, 1750-2000 over-excited |
|  | Lux LXP-LB-US 12K manual p.46 (18kPV) | `Constant Power Factor` | specified power factor mode: default 1, 0.8-1; under/over-excited picked separately |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings) | `PF CMD` | label only |
| HR 25-62 | others | — | silent (no screen on the 12000XP or 6000XP; the 12000XP and 6000XP manuals and the Lux SNA-US manuals name none of them) |

| field | our description vs the Monitor Center |
|---|---|
| HR 25 GridVoltConnLow | adds: the 0.1 V scale and the write window. The Overview's 0-to-nominal agrees, but the traced windows split at a fixed 230 V rather than at a nominal that follows the grid setting (tested with defaults only) |
| HR 26 GridVoltConnHigh | corrects: the Overview's 320 V ceiling holds on the 18kPV only; the 12000XP and 6000XP stop at 299.9 V. Adds: the 0.1 V scale |
| HR 27 GridFreqConnLow | agrees (45 Hz to nominal). Adds: the 0.01 Hz scale |
| HR 28 GridFreqConnHigh | corrects: p.40 gives it a voltage range up to 320; it's a frequency, 50.01-64.99 or 67.00 Hz. Adds: the 0.01 Hz scale |
| HR 29 GridVoltLimit1Low | adds: the three levels, each with its own trip time (HR 31), the scale and the write limits |
| HR 30 GridVoltLimit1High | adds: the three levels, each with its own trip time (HR 32), the scale and the write limits |
| HR 33 GridVoltLimit2Low | adds: the three levels, each with its own trip time (HR 35), the scale and the write limits |
| HR 34 GridVoltLimit2High | adds: the three levels, each with its own trip time (HR 36), the scale and the write limits |
| HR 37 GridVoltLimit3Low | adds: the three levels, each with its own trip time (HR 39), the scale and the write limits |
| HR 38 GridVoltLimit3High | adds: the three levels, each with its own trip time (HR 40), the scale and the write limits |
| HR 41 GridVoltMovAvgHigh | adds: everything but the label (v2.4.2 gives the label only) |
| HR 42 GridFreqLimit1Low | adds: the three levels, each with its own trip time (HR 44), the scale and the write limits |
| HR 43 GridFreqLimit1High | adds: the three levels, each with its own trip time (HR 45), the scale and the write limits |
| HR 46 GridFreqLimit2Low | adds: the three levels, each with its own trip time (HR 48), the scale and the write limits |
| HR 47 GridFreqLimit2High | adds: the three levels, each with its own trip time (HR 49), the scale and the write limits |
| HR 50 GridFreqLimit3Low | adds: the three levels, each with its own trip time (HR 52), the scale and the write limits |
| HR 51 GridFreqLimit3High | adds: the three levels, each with its own trip time (HR 53), the scale and the write limits |
| HR 59 ReactivePowerCMDType | adds: values 1-7 (v2.4.2 gives the label and option 0) |
| HR 60 ActivePowerPercentCMD | agrees. Adds: the range and default |
| HR 61 ReactivePowerPercentCMD | adds: everything but the label (v2.4.2 gives the label only) |
| HR 62 PFCMD | adds: everything but the label (v2.4.2 gives the label only) |

The Monitor Center is silent on the trip times (HR 31, 32, 35, 36, 39, 40, 44, 45, 48, 49, 52, 53) and HR 54-58.

#### Trace evidence (12000XP, HR 25-62)

- **Modbus end (read):** holding getter `sub_0801d48c` serves each register from its own field in the block `0x2000cd5c..0x2000cd9f`, raw. u16 fields probe `0x1234 → 0x1234`; HR 59-61 are u8, zero-extended (`0x34 → 0x0034`). HR 41 and HR 54-58: `reads=[]`, constant 0 (`/home/user/trace/hr_ram.txt`).
- **Modbus end (write):** writer `sub_0801f596`, cases from `0x080201b4` (HR 27) to `0x08020746` (HR 62), in register order. Bounds as [tabled](#where-each-register-lives); a changed value sets a change flag (bit 6). No case exists for HR 41 or HR 54-58. **Their write verdict is untested** (not in the T24 sweep).
- **Defaults:** `sub_08012f06` picks one of two default sets from the low 5 bits of `0x2000c867` (the byte served as HR 0's low byte): `== 8` → set A, else set B. The bare-boot emulator state uses set B. Both sets hold 50 Hz-grid values (e.g. connect 47.00-50.50 Hz) even though the 12000XP ships at 60 Hz. A real 12000XP running on a 60 Hz grid still holds set B (see [Real-unit capture](#real-unit-capture-12000xp)), so on this model they are what ships.
- **Sanitizer:** `sub_08013808` (config-load check) clamps only HR 59-62 (and HR 23/24/63/64-66). The V/F points and times are not re-checked on load.
- **HMI end:** `tools/ramxref.py 0x2000cd5c 0x2000cda0` → six functions: defaults, sanitizer, flash validator `sub_08016652`, getter, writer, `sub_0801319a` (`cd65` only). **No HMI reader or editor.** No grid-protection label in `reference/strings_xref.csv`.
- **Render check:** not applicable (no screen shows these fields).

#### Real-unit capture (12000XP)

`lxp-factory/dongle-packet-dumps/12000xp-init.pcap` (the dongle's cloud upload of a physical
12000XP, decoded with `tools/lxp_pcap.py`; black-box, not a rating signal) carries one func-`0x03`
read of HR 0-79 next to func-`0x04` reads of IR 0-380. The unit was in IR 0 state `0x10`
(Battery on-grid), with IR 15 = 6000/6010 (60.00/60.10 Hz) and IR 12 = 241.8 V. Its holding
registers in this range are **exactly default set B**:

| HR | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34 | 35 | 36 | 37 | 38 | 39 | 40 | 42 | 43 | 44 | 45 | 46-58 | 59 | 60 | 61 | 62 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| value | 1955 | 2530 | 4700 | 5050 | 1955 | 2530 | 500 | 2000 | 1150 | 2645 | 10 | 100 | 0 | 2760 | 0 | 8 | 4700 | 5200 | 10 | 215 | 0 | 0 | 100 | 0 | 1000 |

- **A 60 Hz grid is outside every frequency window here.** Connect range 47.00-50.50 Hz (HR 27/28)
  and OF1 52.00 Hz (HR 43), yet the unit is on the grid at 60.0 Hz. So on the 12000XP these
  registers don't decide whether the grid is accepted. Inference (not proven): the 12000XP is an
  off-grid inverter that never exports, and it qualifies its AC input by `AC Input Range` (HR 146,
  APL/UPS) instead. The grid-code tables are kept from the hybrid platform, where the 18kPV uses and
  shows them ([18kPV](#18kpv)).
- **So the 18kPV's 0.01 s trip-time unit can't be tested on this unit:** its trip times were never
  set for a real grid code. **They never reach the DSP** ([12000XP: no consumer](#12000xp-trip-times-have-no-consumer)), so on the 12000XP these fields are stored and served only.
- Catalogued as [docs/31 Q24](../../../31-factory-quirks.md).

#### 12000XP: trip times have no consumer

The question was what the Modbus PDF's "main period" means on the 12000XP. The 18kPV answer (0.01 s) doesn't carry over, because no 12000XP image has the 18kPV's preset table. The trace shows that no code on the 12000XP ever acts on these values, so the "unit" has no behaviour to measure.

**1. The ARM never sends them to the DSP.**

- Image: `ceaa-07xx_vE_260214`. Harness: the `tools/dsp_push_matrix.py` method, with each value written on its own fresh boot and every config block built afterwards.
- Every one of HR 25-40, 42-53 and 59-62 stores both of two different test values. None of them changes a single byte of any config block 0-11, across the full 64-byte frame, not only the 0x15-0x34 payload the standard sweep compares. HR 41 is inert.
- Control in the same run: HR 21 = 1 vs 2 moves block 0 `0x2c`, its known slot.
- So the DSP config push carries none of the grid-connect points, trip points or trip times.

**2. Nothing on the ARM reads the trip times either.**

- `tools/ramxref.py 0x2000cd5c 0x2000cda0` lists six functions: the defaults writer `sub_08012cd8`, the sanitizer `sub_08013808`, the flash validator `sub_08016652`, the getter `sub_0801d48c`, the writer `sub_0801f438`, and `sub_0801319a`, which writes `cd65` only.
- The sanitizer reads only the byte fields `cd5c`-`cd64` and the PF word `cd9e`. None of the trip-time words (`cd72`-`cd7c`, `cd8a`-`cd94`) has a reader other than the Modbus getter.
- Every other literal-pool load of the block's base address (`0x2000cd5c`) uses offsets `+0x44` and up (`+0x6c` and up in the trip-time search),
  which are other fields.
- The byte fields also have inits at `0x08013012`, and the getter and writer are the Modbus ones.

**3. The DSP has no copy to act on.**

- The 12000XP DSP (`CEAA-xx09_vE_260113`, decompiled with Ghidra and the C28x module, [docs/56 §5 setup](../../../56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used)) gets its settings only through those config blocks. So it cannot see HR 25-53.
- It raises W018 (grid frequency out of range) from its own internal flag word (`0xAFA1` bits `0x400`/`0x800`, in `FUN_0009752b`), not from any Modbus-set limit. Of the 12000XP's ARM default values (1955, 2530, 4700, 5050, 2645, 2760, 5200), none appears as a compared limit in the DSP decompile. The only hit is one unrelated assignment, `0xAF31 = 5200`, so the default set isn't duplicated on the DSP as a constant table either.
- ✅ The DSP uses fixed limits of its own, about 0.2 s after they are passed: 280 V, 90 or 170 V by `AC Input Range` (HR 146), and 55-65 Hz (40-55 Hz with HR 91 = 50).
  See [docs/85](../../../85-12000xp-grid-switchover.md), run with both CPUs.

**So on the 12000XP** the trip times and the other HR 25-53 points are **stored-only**: written, saved to flash and served back, with no effect on
the ARM or the DSP. The unit's grid acceptance is decided elsewhere, which fits the off-grid inference in the [capture](#real-unit-capture-12000xp).

#### 18kPV trip-time unit: firmware trace

The Lux 18kPV manual (p.46/50) says trip times are entered as a count of grid cycles. One 60 Hz cycle is 16.7 ms, close enough to 0.01 s to need proving. FAAB-1Bxx's bytecode settles it: **the register is 0.01 s on the 18kPV.** The cycle counts are real, but they live one step earlier, in how the factory grid-standard presets were worked out.

**1. The self-test times a trip-time unit as 10 ms.**

- SysTick is set up with a reload of 72000 at 72 MHz (`sub_0802ab4a(0x11940)`), so it ticks every **1 ms**. Its handler is `sub_08028e98` (vector 15 → `0x08028f17`). It counts `0x20009978` to 1000 for a 1 s job, and runs the task table at `0x20008bdc` (stride 0x14, period at +0xa).
- The control task `sub_08014194` re-arms its own slot with period **20 ticks (20 ms)** (`strh #0x14 → [0x20008bdc+0x5a]`). Every 20 ms it calls `sub_08011850` and the self-test step loader `sub_080125d8`.
- The step loader copies the trip-time register **raw** into `0x20009a26` (IR 73). For example, step 1 is HR 31: `ldrh [0x200088ec+0x2c]` → `strh 0x20009a26`, with no scaling.
- The comparator `sub_0801221c` (run from that 20 ms task) sets its count limit to `IR73 >> 1`. It counts 20 ms passes while the measured value is past the limit. When the count passes the limit, it trips.
- So the trip happens after (T/2) × 20 ms = **T × 10 ms**, where T is the raw register value.
- **The measured trip time is in real ms.** While a test step runs (`0x20009b1f` = 1), SysTick adds 1 to `0x20009a2c` every 1 ms. At the trip this is copied to `0x20009a2a` (IR 75). The step result `0x20009b1e` is set to 3 only if (T/2 − 1) × 20 ≤ IR 75 ≤ (T/2 + 1) × 20 ms, otherwise to 2. 3 reads as pass.
- With T = 1298 (Rule 21 HV1), the self-test expects a trip at 12.98 s ± 20 ms. If T were 60 Hz cycles, the inverter would trip at 21.6 s and its own self-test would fail.

**2. The factory presets were authored as cycle counts and stored as 0.01 s.**

- The preset tables are at `0x0802b1ec` (208 V base) and `0x0802b3cc` (240 V base), followed by level-2 and level-3 tables. Each record is 8 u16: V low / V high (0.1 V), F low / F high (0.01 Hz), then the four trip times.
- The 240 V Rule 21 record matches the photographed 18kPV LCD exactly: L1 `2112 2640 5850 6120 2098 1298 29248 30598`.
- Each Rule 21 time is floor(N × 100 / 60) for a whole number N of 60 Hz cycles. For example, 1298 = 779 cycles, 2098 = 1259, 29248 = 17549 and 30598 = 18359. The level-2 and level-3 times work the same way (13 = 8 cycles, 198 = 119, 933 = 560, 1066 = 640).
- A 50 Hz record (48.50/51.20 Hz) holds `2518 1558 29098 30718`, which is the **same** cycle counts divided by 50: 1259, 779, 14549 and 15359. The cycle counts were converted to 0.01 s for each grid's nominal frequency before they went into the table.
- Generic records use round 0.01 s values (2100, 1300, 30000, 18000, 200, 16, 120).
- The ARM never multiplies by a cycle period at run time. The trip time is compared, displayed (LCD u16 3.2 `S`) and self-tested as the raw value.
- The same Rule 21 record is in every 18kPV ARM release in lxp-factory and luxpower_firmware (FAAB-10xx/11xx 2023 through 21xx 2025). The 12000XP and 6000XP ARM and DSP images don't contain it, so this proves nothing for them.

**3. HR 179 b5 `TriptimeUnit` doesn't switch anything on the ARM.**

- Bit 5 of settings byte `+0xca` (`0x200089b6`) is never tested: no `ubfx #5`, no `tst #0x20` and no shift to bit 5 among the 45 byte accesses.
- It is only cleared (`ands #0xdf`) by the factory-default loader `sub_08016590`, so it defaults to 0. It still reaches the DSP inside the whole FunctionEn2 word, and the 18kPV DSP image isn't in lxp-factory, so a DSP-side effect isn't ruled out.

**So** the LCD rendering and the firmware agree on 0.01 s, and Lux's cycles describe how the presets were worked out, not a second unit. IR 73 is in
0.01 s too, not the Modbus PDF's ms ([IR 71-75](#ir-71-75--autotest-grid-protection-self-test)).

#### 6000XP: the DSP discards the trip times

The 6000XP does send its trip times to the DSP. The question was what the DSP does with them. The answer is nothing: its config parser has no case for the block that carries them, nor for the block carrying the trip points. So the "main period" has no unit to find on this model either.

**1. Where the ARM puts them.**

- Image: `ccaa-xx12xx_comm_250806`. Harness: `tools/dsppush6k.py` (filler `sub_08020a50`).
- **Block 10** carries the trip times raw, BE16, at frame offsets `0x15` HR 27, `0x17` HR 32, `0x19` HR 36, `0x1b` HR 40, `0x1d` HR 31, `0x1f` HR 35, `0x21` HR 39, `0x27` HR 45, `0x29` HR 44, `0x2b` HR 49, `0x2d` HR 48. HR 31 = `0x1234` and HR 44 = `0x0abc` land byte for byte, so the ARM sends the register value unchanged.
- **Block 8** carries HR 23 (`0x1a`), HR 24 (`0x19`), HR 28, 29, 30, 33, 34, 38, 42 and 43.
- Every grid-protection field the sweep sees move lands in block 8 or 10 and nowhere else.

**2. The DSP drops blocks 8 and 10.**

- Image: `CCAA-xxxx12_dsp_251010_3`, decompiled with Ghidra and the C28x module ([docs/56 §5 setup](../../../56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used)).
- The parser is `FUN_003ee572`, called as `FUN_003ee572(0x14)` from `FUN_003eea74`. It reads the block id from its receive buffer `0x98c0` at `+0x14`.
- The machine code tests that id against 0, 1, 2, 3, 4, 5, 6, 7 and 9 in turn (`BF 0x3ee6a7,NEQ` at `0x3ee57c`, then `CMPB AL,#n` at `0x3ee6a7` … `0x3eea4c`). When the test for 9 fails it branches straight to the function's return (`0x3eea72`). There is no comparison with 8 or 10, so those blocks are received and ignored. The decompile agrees: it has branches for ids 0-7 and 9 only. (The `CMPB AL,#8` at `0x3ee5ed` tests a field inside block 0, not the block id.)
- The DSP block-9 branch reads BE16 + byte + BE32, which is the exact shape of the ARM's block 9 (`00 00 02 00 00 00 00`), so the ids line up one to one.
- No other function reads that receive buffer. The other code nearby is the transmit copy into `0x98fc` (`FUN_003f5165`) and a buffer clear (`FUN_003f515e`).

**3. The ARM doesn't use the trip times itself.**

- RAM: `0x200068c2`-`0x200068cc` (HR 32, 36, 40, 31, 35, 39) and `0x200068da`-`0x200068e2` (HR 45, 49, 44, 48), found by writing test values.
- `tools/ramxref.py` and a scan for loads through the settings base pointer list four functions only: the defaults writer `sub_08014d28`, the block filler `sub_08020a50`, the Modbus getter `sub_0803468c` and the Modbus writer `sub_08036524`.
- The block-8 points (HR 28-30, 33, 34, 38, 42, 43) have the same four readers.
- **HR 23 and HR 24 have no ARM consumer either.** `ramxref` files a read of their bytes (`0x200068b1`/`b2`) under `sub_0801f092`, but the code at
  `0x0801f0da` is a separate routine with no prologue that starts right after that function's return. Its only caller is the block-8 filler
  (`0x08021442`). It packs HR 23/24 (and HR 59-61, 63) into the block-8 staging words `0x200071d8`/`0x200071dc`, so on `ccaa-xx12xx` they only ride
  block 8 ([HR 59-62 trace](#hr-59-62-never-used-on-either-model)).

**4. The newer DSP doesn't use them either.** `CCAA-xxxx15_260519` (paired with ARM `ccaa-xx15xx_260519`) has a block-8 case, but it reads only bytes
`0x15`-`0x1c`. The trip points sit after that and are never read, and block 10 still has no case ([details](#hr-59-62-never-used-on-either-model)).

**So on the 6000XP** the trip times and trip points are **sent but ignored**. Bytes do move in the config blocks, but the
[never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12) accepts this receive-side proof. HR 23/24 aren't covered: `CCAA-xxxx15` does use them. HR 46, 47, 50 and 51 store only
one test value, so the sweep proves nothing for them. The ARM defaults give no hint at the trip-time unit.

#### HR 59-62: never used on either model

**Question:** HR 59-62 (reactive-power type, active-power %, reactive-power %, PF) reach the DSP on some units. Does the DSP use them, or pass them on to another processor? **Answer:** no, on every image in lxp-factory for both models. They are stored and served, and nothing acts on them.

**12000XP (`ceaa-07xx_vE_260214`): they never leave the ARM.**

- Readers of `cd5c`/`cd5d` (HR 60/61), `cd63` (HR 59) and `cd9e` (HR 62), from `tools/ramxref.py`: the defaults writer `sub_08012f06`, the sanitizer `sub_08013808`, the flash check `sub_08016652` (HR 60/61 only), the getter `sub_0801d48c` and the writer `sub_0801f596`. No staging copy, no block filler.
- Re-swept with blocks 0-15 (not just 0-11), full frames, two values per register on separate fresh boots (HR 59 1/5, HR 60 37/90, HR 61 10/50, HR 62 800/1900): no byte moves. Block 9 `0x17`-`0x1b` differs between any two boots, even with the same value written twice, so it is clock-driven residue. Control: HR 21 bit 1 moves block 0 `0x2c`.
- So the DSP and any processor behind it never see these values. Which processor sits on the far end of USART2 or USART3 (the [contested](../../ARM-USART2-safety.md) peer question) doesn't change this.

**6000XP: they reach the DSP in block 8, and the DSP doesn't use them.**

- **ARM, both releases.** `ccaa-xx12xx_comm_250806` (`tools/dsppush6k.py`): HR 59 → block 8 `0x16`, HR 61 → `0x17`, HR 60 → `0x18`, HR 62 → `0x1d`/`0x1e`, and nowhere else in blocks 0-15. The path is the staging routine `0x0801f0da`, which builds `0x200071d8` = {HR 60, HR 61, HR 59, HR 63} and `0x200071d8+4` = {HR 24, HR 23 in the top bytes}; the filler `sub_08020a50` writes both words big-endian at `0x15`/`0x19`, then HR 62. `ccaa-xx15xx_260519` (static) has the same shape: staging `0x08020ee4` (only caller, the block-8 filler at `0x0802328a`) from settings base `0x20009df8`. The getter's cases there confirm the offsets: HR 59 +7, HR 60 +0, HR 61 +1, HR 62 +`0x42`, HR 63 +8, HR 23 +`0x94`, HR 24 +`0x96`. In that release HR 23/24 are u16s, and they fill the whole second word.
- **Other ARM readers, both releases:** the defaults writer, the sanitizer, the config-flash load, the getter and the writer. None of them feeds another link, including the USART1 PV link.
- **DSP `CCAA-xxxx12_dsp_251010_3`:** the parser `FUN_003ee572` has no block-8 case ([trace](#6000xp-the-dsp-discards-the-trip-times)). Block 8 is received and dropped.
- **DSP `CCAA-xxxx15_260519`:** the parser `FUN_003ee56d` adds a block-8 case. It reads two big-endian u32s, `0x15`-`0x18` into `0x9b08` and `0x19`-`0x1c` into `0x9b0a`, sets the received bit `0x9d00 |= 0x100`, and reads no further. So HR 62 (`0x1d`) isn't read off the frame at all.
  - `0x9b0a` (HR 23/24) is live. `FUN_003f0872` loads its low or high word (HR 23 or HR 24, chosen by state bit `0x9ac5 & 0x80`) × 50 into the count limit `0x9683` of a timer. This fits a connect/reconnect delay counted in 20 ms steps (inferred).
  - `0x9b08` (HR 63/59/61/60) has **no reader**. Across every Ghidra-resolved reference in the image, it appears only as the destination of the two `MOVL` stores in the parser. Every non-blank word outside the analysed code was also force-disassembled (`tools/ghidra/Gaps.java`): no reference, and no direct-page access to `@0x8`/`@0x9` under `DP 0x26c`. The image's one unresolved `@0x8` access (`FUN_003f2176`) follows a call to `FUN_003f14dd`, which leaves `DP` at `0x271`, so it touches `0x9c48`. No `XARn` is loaded with an address in `0x9b00`-`0x9b0f`.
- **No relay to another processor.** The xx15 DSP's only communication peripherals in use (peripheral frames as mapped for the F2803x) are SCI-A, the ARM link (TX copy `FUN_003f5289` from the frame built at `0x9d0b`), and eCAN-A, which docs take as the parallel link. No SPI, I2C or LIN registers are referenced, and no CLA instructions appear. A relay would first have to read `0x9b08`, and nothing does. The xx12 DSP never stores the block at all: its receive buffer `0x98c0` is read only by the frame handler (header bytes up to `+0x13`) and the parser.
- **Part 3:** no 6000XP LCD field shows any of the four (6000XP traced: no).

**What follows:**

- **HR 23/24** are used by the xx15 DSP, but not on the 12000XP: see [grid-protection](#never-used-on-the-12000xp-used-on-the-newer-6000xp).
- **HR 63** rides in the same dead word on the 6000XP (block 8 `0x15`) and is unused on both models ([inverter-power](inverter-power.md#never-used-on-the-12000xp-or-6000xp)).
- **Physical cross-check (suggested):** set HR 60 to 10 % on a loaded 6000XP and a 12000XP. If the trace is right, output power isn't capped on either.

#### HR 59 on the 18kPV: what the DSP does with each mode

**Question:** do the Modbus PDF's meanings for HR 59 hold on the 18kPV? No LCD page shows the register. **Answer:** yes, for every
value but 3, which the DSP skips.

- **ARM → DSP.** `tools/dsppush18k.py` on `FAAB-1Bxx`: HR 59 moves block 0 byte `0x10`, HR 60 `0x11`, HR 61 `0x12`, HR 62 `0x14`, and HR 1
  bits 0-7 byte `0x8`.
- **DSP** (decompiled as in [docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used), image `FAAB-xx1C_Para075_20240619`; word addresses). The block-0 case of
  `FUN_000966c1` stores the mode at `0x116ce`, HR 61 at `0x116cc`, HR 62 at `0x116cf` and HR 1 at `0x116c1`. `FUN_00089fd5` branches on the
  mode and sets the reactive command:

| HR 59 | what the DSP does | Modbus PDF |
|---|---|---|
| 0 | power factor 1.000, reactive command 0 | unity PF: **agrees** |
| 1 | power factor from HR 62: 750-1000 gives one sign, 1750-1999 the other; anything else gives PF 1 | fixed PF: **agrees** |
| 2 | reactive power follows output power: a built-in line on non-US units, a settable three-point curve (`FUN_00089f4e`) with HR 1 bit 3 set | default PF curve (US: Q(P)): **agrees** |
| 3 | nothing: an explicit test (`0x8a27d`) skips every branch, so the last command is held | custom PF curve: **not implemented** |
| 4 | a constant HR 61 % of rated, same sign as HR 62 1750-1999; 0 or above 80 gives none | capacitive %: **agrees** |
| 5 | the same with the other sign, as HR 62 750-1000 | inductive %: **agrees** |
| 6 | reactive power from the grid voltage against four voltage points (`FUN_00089c11`) | Q(V) curve: **agrees** |
| 7 | the same around a moving average of the grid voltage (`FUN_00089da4`); returns 0 unless HR 1 bit 3 is set | QV_Dynamic: **agrees** |

- **Not settled:** which sign leaves the inverter as leading or lagging. High grid voltage in mode 6 gives the same internal sign as mode 4,
  so the PDF's "capacitive" and "inductive" may be named from the grid's side. A power-quality meter on a real unit would tell.
- Static reading only; no real unit was tested in these modes.

#### Names and terminology (HR 25-62)

- Modbus PDF wording swaps "level" and "class" for the same protection tier (p.16-17). Both mean stage 1/2/3.
- Modbus PDF HR 27/28 describe themselves as a *voltage* range though they're the frequency (0.01 Hz) connect limits (p.15). Copy-paste in the Modbus PDF; the fw bounds (45-65 Hz) confirm frequency.
- "Main period" (trip times) is never defined in the Modbus PDF. The Lux 18kPV manual's "grid cycles" are how the factory presets were worked out before
  being stored as 0.01 s ([trace](#18kpv-trip-time-unit-firmware-trace)).
- 12000XP and 6000XP HR 46, 47, 50 and 51 boot at 0, outside their own write windows (4501-5999 / 5001-6499). Most likely 0 means "level unused", but
  that's not proven.

#### Conflicts (HR 25-62)

- **18kPV HR 61 default:** the emulated default is 100, but writes accept only 0-80. Not explained.
- **12000XP function names:** the traces place the defaults writer at `sub_08012f06` or `sub_08012cd8`, and the Modbus writer at `sub_0801f596` or
  `sub_0801f438`. One known cause of such a mismatch: `ramxref` can file an access under the function before it, as it did for `sub_0801f092` on the 6000XP.

### IR 71-75 — AutoTest (grid-protection self-test)

#### Labels by source (IR 71-75)

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 71 b0-3 AutoTestStart | Modbus PDF p.10 | `AutoTestStart` | 0 not activated, 1 activated |
| IR 71 b4-7 ubAutoTestStatus | Modbus PDF p.10 | `ubAutoTestStatus` | 0 waiting, 1 testing, 2 test fail, 3 V test OK, 4 F test OK, 5 test pass |
| IR 71 b8-11 ubAutoTestStep | Modbus PDF p.10 | `ubAutoTestStep` | which test is running: 1 V1L, 2 V1H, 3 F1L, 4 F1H, 5 V2L, 6 V2H, 7 F2L, 8 F2H |
| IR 72 wAutoTestLimit | Modbus PDF p.10 | `wAutoTestLimit` | the step's voltage limit (steps 1, 2, 5, 6; 0.1 V) or frequency limit (steps 3, 4, 7, 8; 0.01 Hz) |
| IR 73 uwAutoTestDefaultTime | Modbus PDF p.10 | `uwAutoTestDefaultTime` | ms, no description |
| IR 74 uwAutoTestTripValue | Modbus PDF p.10 | `uwAutoTestTripValue` | 0.1 V / 0.01 Hz by step; its text repeats IR 72's "limit" wording |
| IR 75 uwAutoTestTripTime | Modbus PDF p.10 | `uwAutoTestTripTime` | ms, no description |
| IR 71-75 | others | — | silent (no HMI/LCD field on any model; no EG4 or Lux manual entry; no Monitor Center item. The only AutoTest labels on screens and in manuals are the W005 warning bit's, in [IR 60-63](faults.md)) |

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: IR 71 b0-3 AutoTestStart, IR 71 b4-7 ubAutoTestStatus, IR 71 b8-11 ubAutoTestStep, IR 72 wAutoTestLimit, IR 73 uwAutoTestDefaultTime, IR 74 uwAutoTestTripValue, IR 75 uwAutoTestTripTime.

#### Trace evidence (12000XP, IR 71-75)

- **Modbus end:** `sub_0801deec` case 71 `(byte[0x2000d7f8] << 8) | (byte[0x2000d7f9] << 4) | byte[0x2000d0e4+0xad]` (probe → `0x3774`); cases 72-75 raw `ldrh` of `0x2000d7f8 + 0xc / +0x8 / +0x6 / +0x4`. All are served (not constant 0) on ceaa-07xx.
- **Writers not found:** `ramxref.py` finds **no constant-base store** to `0x2000d7f8…0x2000d805` or to `0x2000d0e4+0xad`, so they are written through an indexed or copy path that isn't resolved here. The block's only other reader is `sub_0802e420`, which ticks a counter at `0x2000d7fa` while bit 8 of `0x2000d806` is set (likely a step timer, inferred).
- **`sub_0801f596` isn't shown to be the engine.** It has the self-test path also used for the manual relay override
  ([`docs/18`](../../../18-power-path-relays.md)) and reads the EPS voltage, but it touches no AutoTest field by constant base.
- **HMI:** none of IR 71-75 is rendered on any 12000XP Data or Settings screen, and there is no AutoTest menu in the 12000XP manual's §14.

#### Trip-time units (18kPV)

Firmware trace; the full chain is in [grid-protection](#18kpv-trip-time-unit-firmware-trace).

- **IR 73:** the step loader `sub_080125d8` copies the step's trip-time register raw into `0x20009a26` (step 1: HR 31
  `0x200088ec+0x2c`).
- **IR 75:** SysTick (1 ms, `sub_08028e98`) adds 1 to `0x20009a2c` every tick while a step runs (`0x20009b1f` = 1).
- **IR 71 result:** the comparator `sub_0801221c` runs every 20 ms. It trips after IR 73 / 2 passes and sets the result byte
  `0x20009b1e` to 3 when IR 75 is within ±20 ms of IR 73 × 10 ms, otherwise to 2.

#### Searched for more rating signals

- Neither manual describes an AutoTest: the 12000XP and 18kPV manual texts were searched for "auto test", "self-test",
  "trip time" and "grid protection test".
- The only AutoTest item on either screen is the *warning* bit W005 (`AutoTestFail` on the 12000XP Alarm Status,
  `Auto test failure` on the 18kPV LCD; [`faults`](faults.md)). That is a different register.

#### Conflicts (IR 71-75)

- **IR 75 on the 18kPV:** rated low, although the firmware trace and the Modbus PDF agree on ms. The same pair of sources earns
  medium elsewhere (for example [HR 92-97](reactive-power.md#why-these-ratings-18kpv)).
- **IR 73 on the 18kPV:** the Modbus PDF says ms, the firmware 0.01 s. The table uses the firmware's.
- **IR 71 b4-7:** the field's description says the status values aren't traced. On the 18kPV the trace shows the firmware
  writing 2 and 3, which fit the Modbus PDF's "test fail" and "V test OK".

#### Names and terminology (IR 71-75)

The Modbus PDF names IR 71 b0-3 `AutoTestStart`, the same name as HR 98. On the 12000XP the nibble is the HR 98 byte itself,
so the reuse is consistent.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **HR 37 on the 18kPV at 208 V (factory):** `test_a_low_hr_37_keeps_a_208_v_grid` in [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py). ⚠️ Under about 17.4 V it throws DSP 0x2B off a good 208 or 220 V grid ([docs/31 Q155](../../../31-factory-quirks.md)).

### HR 91, HR 146 — the 12000XP DSP's own limits

- [`test_dsp_grid_factory_only.py`](../../../../tests/test_dsp_grid_factory_only.py) trips and holds the factory pair on both sides of each limit;
  [`test_dsp_capture_factory_only.py`](../../../../tests/test_dsp_capture_factory_only.py) compares its measurements with a field unit's.

### HR 23-24 — ConnectTime / ReconnectTime

- **GridBOSS HR 24:** [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py): the wait after an outage, with an 18kPV and two batteries, on App 13, 14 and 16.
- **Flash persistence (T03):** HR 23 (ConnectTime) is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../../tests/test_arm_sim.py)). HR 24 (ReconnectTime) is not pinned — no persistence test yet.
- **Write bounds:** [`test_settings_validate.c`](../../../../tests/test_settings_validate.c) checks HR 23/24 accept 1-255 and reject 0 / 256 / 900 (exception 3); the whole-surface sweep [`test_wrsem_sweep.py`](../../../../tests/test_wrsem_sweep.py) now finds ours equal to the factory on HR 24 (it was an `OURS_DEVIATIONS` entry).

### HR 25-62 — grid-code protection + reactive

- **18kPV HR 24, 42, 43, 45:** lxp-esphome's `tools/test_offgrid_on_bench.py` runs on the `18kpv` bench here: HR 43 under HR 42 trips a good 60 Hz grid after HR 45, and the unit returns after HR 24 once HR 43 is
  restored ([docs/80](../../../80-simulating-a-grid-outage.md#18kpv-from-end-to-end)). It isn't part of `make test-linked`.
- **Flash persistence (T03):** the grid-protection registers pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py) — HR 25-40, 43-49, 51-53, 59-61 of this range) round-trip **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../../tests/test_arm_sim.py)). Registers in this range not in `SETTINGS_MAP` (e.g. HR 62) have no persistence test.

### IR 71-75 — AutoTest (grid-protection self-test)

_No automated test exercises this register yet — a focused test is welcome._

## History

- 2026-12, the [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12) was narrowed (owner decision): the Overview is background only, and a page fetched for a
  model counts like its manual. HR 23 and 24 on the 6000XP (evidence alone) and HR 24 on the GridBOSS went from high to medium. HR 25-28 and 60 on the 18kPV stay high, on its manual v2.4.2.

### HR 23-24 — ConnectTime / ReconnectTime

- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 23, HR 24 on the 12000XP went from high to n/a (unused).
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 23 on the 18kPV went from medium to high.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 23, HR 24 on the 6000XP went from medium to high.
- 2026-12, **corrected:** the 12000XP was said to push these to the DSP; it only stores them.
- 2026-12, **corrected:** [docs/31 Q11](../../../31-factory-quirks.md) called HR 24 precondition-gated. It accepts 1-255 in any state.
- **Corrected:** on the 6000XP's `ccaa-xx12xx` the two bytes were called live on the ARM. `ramxref` had filed the block-8 staging
  routine under the wrong function.
- 2026-12: the GridBOSS section was added.

### HR 25-62 — grid-code protection + reactive

- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12), 12000XP to n/a (unused): HR 25-28 and 60 from high; HR 29, 30, 33, 34, 37, 38, 42, 43,
  46, 47, 50, 51, 59, 61 and 62 from medium; the trip times (HR 31, 32, 35, 36, 39, 40, 44, 45, 48, 49, 52, 53) from low.
- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12), 6000XP to n/a (unused): HR 25-28 and 60 from high; HR 29, 30, 33, 34, 37, 38, 42, 43, 59,
  61 and 62 from medium; the trip times from low. For the 19 trip cells in DSP blocks 8 and 10, and then HR 59-62, the owner extended the rule to accept
  receive-side proof.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): 18kPV HR 25-28, 41 and 59-62 from medium to high.
- 2026-12: the 18kPV's HR 59 values were first taken from the Modbus PDF alone; the DSP trace now backs all but 3.
- The file first said the DSP enforces these limits from the config snapshot ([`docs/08`](../../../08-arm-dsp-config-protocol.md),
  [`docs/10`](../../../10-dsp-config-field-map.md)), with the offsets still open. On the 12000XP and 6000XP the DSP never acts on them.
- HR 41 and 54-58 were first listed as live on the 12000XP; the trace found no RAM behind them.
- The 12000XP's 50 Hz defaults were first assumed to be overridden on a provisioned unit. The capture shows a real unit holding them.
- 2026-12: HR 23/24 were first said to have an ARM reader (`sub_0801f092`) on the 6000XP; that code belongs to the block-8 filler.
- 2026-12: only one 6000XP DSP release was available at first; `CCAA-xxxx15_260519` was checked later and changed nothing here.
- 2026-12: the GridBOSS section was added.

### IR 71-75 — AutoTest (grid-protection self-test)

- **Corrected:** `sub_0801f596` was named as the self-test engine on the 12000XP. A re-check found no constant-base access to an
  AutoTest field there.
- 2026-12: IR 73's unit on the 18kPV was given as ms, from the Modbus PDF; the firmware trace showed 0.01 s.
