# 63 — XR 60: the settings that were still open, traced and run

[docs/61](61-xr60-dsp-emulator.md) left two lists open: settings that never seemed to reach the DSP, and settings that had only been read
in the DSP code. This note runs both. Per-register facts and ratings live in the
[per-register files](wiring/ARM-UART5-dongle/registers.md), which are authoritative.

✅ = shown by running the firmware, 📖 = read from the code only. **No real XR 60 was observed**, and the limits of the emulators in
docs/61 apply here too.

## Settings the ARM applies itself ✅

| setting | what it does |
|---|---|
| HR 126-131 | 48 half-hour marks. **Mark 1 asks for AC charge** in that half hour, if HR 21 bit 7 is set and HR 120 bits 1-3 are not 1. Marks 2 and 3 do nothing, so the Modbus PDF's 2 = discharge doesn't hold |
| HR 198 | generator charge current in whole amps, turned into a power with the battery voltage. No effect on grid |
| HR 227, 228 | charging stops at this SOC, or at this voltage with HR 179 bit 9 set, and resumes 5 points or 2.0 V lower. The default of 101 never stops it |
| HR 179 bit 6 | HR 60 applies only while it is set; otherwise the DSP is sent 100 % |
| HR 185 | only reported, as the reference voltage in the SunSpec Volt-VAr model (705). The DSP never gets it |

## Peak shaving ✅

HR 179 bit 7 turns it on. Two windows, each with its own limit and start point:

| | window | limit, 0.1 kW | start SOC | start voltage |
|---|---|---|---|---|
| 1 | HR 209-210 | HR 206 | HR 207 | HR 208 |
| 2 | HR 211-212 | HR 232 | HR 218 | HR 219 |

- It starts when the battery is **at or below** the start SOC and stops 5 points above it. With HR 179 bit 10 set it goes by voltage and stops 2.0 V above.
- While it is active the battery starts discharging when grid import passes the limit less 200 W, and battery charging is cut to keep import
  under the limit less 400 W.
- **Gen Boost** (HR 179 bit 8) uses the same code with the generator limit HR 177 in place of the peak limit.
- **Charge last** (HR 110 bit 4): the DSP gives the battery no charge power while nothing on the ARM asks for charging, even with surplus
  being exported.

The manual's name for this is most likely the schedule's "Peak Limit" block.

## Settings run on the DSP ✅

| setting | what it does |
|---|---|
| HR 93 | lock-out voltage that goes with HR 92, for HR 59 = 2 and grid type 8 |
| HR 94, 95 | output power that starts and stops the Q(V) modes, grid type 8 only |
| HR 96 | delay of Q(V) in mains cycles. Where the DSP's system type has bit 3 set, a filter that settles in about that many seconds instead |
| HR 97 | filter on the frequency derating, settling in about that many mains cycles |
| HR 124, 135 | frequency where over-frequency derating reaches full charging, and under-frequency support full output. Grid type 8 only |
| HR 186 | seconds the DSP holds each new reference voltage, HR 59 = 7 |
| HR 21 bit 0 | allows off-grid running |
| HR 21 bit 4 | adds the anti-islanding disturbance |
| HR 21 bit 8 | fast grid-loss check, needs bit 0 |
| HR 21 bit 9 | 0 = standby |
| HR 110 bit 0 | off-grid from PV with no battery |
| HR 110 bit 3 | marks the battery as shared between parallel units |
| HR 114 | clears some latched fault and warning bits |
| HR 179 bit 0 | flips the sign of the measured grid power |

## Settings that change nothing

- ✅ **No effect seen on the ARM or in any DSP frame:** HR 16, 64, 120 bits 0 and 4-7, 185 (apart from SunSpec), 225, 234, 253 and 254. Each was changed in 100 random
  states and all RAM was compared. A use outside the main loop, or in a state the test didn't reach, would be missed.
- ✅ **HR 20 (PV input model):** all eight values give the same result. The DSP works the wiring out from the voltages.
- 📖 **Sent to the DSP, but no reader found there:** HR 21 bit 2, HR 179 bits 1-3.

## Correction to docs/61

- HR 135 and HR 198 do reach the DSP frames. HR 135 stays 0 until HR 134 is raised, and HR 198 needs the generator as the source.

## Still open

- HR 137 and 204: what they are for.
- HR 21 bit 2, HR 179 bits 1-3: whether anything uses them.
- HR 96: which grid standards set the DSP's system-type bit 3, and so which unit applies.
- HR 114: which faults the cleared bits are.
- HR 199-255: most names still come from other models only.
- Readings: the list in docs/61.

## Reproduce

    python3 tools/xr60_trace.py armonly
    python3 tools/xr60_trace.py unused
    python3 tools/xr60_behave.py response enables peak
