# 18kPV: what the untraced settings do

[docs/69](69-registers-by-firmware.md) showed which settings reach the 18kPV's DSP. For several of them our tables still said "what it does isn't
traced". This note closes that list: HR 54-58, 92-97, 106-109, 121, 126-131, 202, and the peak-shaving group HR 206-212, 218, 219 and 232.

Marks: ✅ ran in an emulator, 📖 read in the code only, ⚠️ open. **No real unit was used.**

## Short answers

| HR | what it does | acts on a US unit? |
|---|---|---|
| 55, 57 | the grid voltages between which Q(V) gives no reactive power ✅ | yes, with HR 59 = 6 |
| 54, 56, 58 | HR 54 % reactive power at and beyond the outer voltages HR 56 and HR 58 ✅ | yes, with HR 59 = 6 |
| 121 | the reactive power, in %, at the inner voltages HR 55 and HR 57 ✅ | yes, with HR 59 = 6 |
| 92, 93 | grid voltage that starts and stops reactive power in mode HR 59 = 2 ✅ | **no**, Italian rule only |
| 94, 95 | output power that starts and stops Q(V) ✅ | **no**, Italian rule only |
| 96 | delay of Q(V): a filter on US units, a wait on others ✅ | yes |
| 97 | delay of the over-frequency derating: a filter on US units, a wait on others ✅ | yes |
| 106-109 | lead-acid temperature limits for discharging and charging ✅ | **no**, Australia and New Zealand only |
| 126-131 | a mark per half hour: 1 AC charge, 2 charge first, 3 forced discharge ✅ | yes |
| 202 | battery voltage that stops forced discharge, while HR 179 bit 10 is set ✅ | yes |
| 206-212, 218, 219, 232 | two peak-shaving windows, each with a power, a start SOC and a start voltage ✅ | yes |

- **"US unit"** means HR 1 bit 3 set. With it clear, HR 0 bits 0-4 pick the grid rule: 2 Australia, 3 New Zealand, 8 Italy (CEI 0-21).
- **The Modbus PDF has the half-hour marks wrong.** It says 2 is discharge. On the 18kPV 2 is charge first and 3 is forced discharge. The XR 60 acts on
  mark 1 only.
- **Peak shaving stops grid charging only while it is active,** not for the whole window, unless the battery asks for a forced charge.

## Images and method

- ARM `FAAB-1Bxx_20240528_App`, DSP `FAAB-xx1C_Para075_20240619`.
- `tools/settings18k.py` writes the holding registers through the factory's own Modbus handler, then:
  - `arm` seeds the clock, SOC, voltage or temperature and calls the App's routine;
  - `dsp` lets the App build its settings frames (`sub_08023064`), gives them to the DSP's parser (`FUN_000966c1`) in Ghidra's emulator, and calls one DSP routine.
- **Limit of the method:** each routine is called on its own, so results are counted in calls. The times come from the call rates in [the second round](#how-often-the-dsp-runs-these-routines-), which were read, not run.

| setting | routine |
|---|---|
| HR 54-58, 121, and the delay of HR 96 | DSP `0x89c11` |
| HR 92-95 | DSP `0x89fd5` |
| HR 97 | DSP `0x8a4b7` (US filter), `0x99abd` (wait on other units) |
| HR 106-109 | ARM `0x08012bfc` |
| HR 126-131 | ARM `0x0800fc70` unpacks the marks; `0x0800fe50`, `0x0800f908` and `0x0800f444` act on them |
| HR 202 | ARM `0x0800f444` |
| HR 206-212, 218, 219, 232 | ARM `0x08010780`, `0x08010658` |

## Results

**Q(V), HR 59 = 6.** Reactive power in % of rated, at each grid voltage:

| settings | 190 V | 200 | 205 | 230 | 245 | 255 | 265 |
|---|---|---|---|---|---|---|---|
| defaults | −30.0 | −14.0 | −4.0 | 0 | 0 | 11.2 | 30.0 |
| HR 54 = 40 | −40.0 | −18.7 | −5.4 | 0 | 0 | 15.0 | 40.0 |
| HR 121 = 10 | −30.0 | −19.3 | −12.6 | 0 | 0 | 17.5 | 30.0 |

The signs are the DSP's own. Which one is leading at the terminals is still [open](wiring/ARM-UART5-dongle/topics/grid-protection.md).

**HR 92-95.** Under the Italian rule with HR 59 = 2, reactive power came on at 242.0 V and went off at 229.5 V (HR 92 = 241.5 V, HR 93 = 230.0 V). With HR 59 = 6 it came on
at 25 % load and went off at 3 % (HR 94 = 20 %, HR 95 = 5 %). Under two other rules, one of them US, neither pair changed anything.

**HR 96**, calls until 63 % of the final value: 12, 76, 138 and 319 for 0, 1, 2 and 5 on a US unit; 12, 12, 13 and 16 otherwise. The US filter has about 62 calls per count at
60 Hz, and the routine runs [once per mains cycle](#how-often-the-dsp-runs-these-routines-), so HR 96 is in seconds.

**HR 97**, calls: 1, 2, 6 and 11 for 0, 5, 25 and 50 on a US unit, which fits a filter of HR 97 / 5 calls; 10, 60 and 510 for 0, 5 and 50 otherwise, which is
(HR 97 + 1) × 10. [In time](#how-often-the-dsp-runs-these-routines-), that is about 4 ms per count and 0.5 ms per count.

**HR 106-109.** Limits 0 and 40 °C for discharging, 10 and 30 °C for charging, warming up from −32 °C: discharging came on by 5.3 °C and off by 35.5 °C, charging on by
15.3 °C and off by 25.5 °C, so each has to be 5 °C inside its limits to come on. Lithium, another rule or a US unit always gave both.

**HR 202** = 48.0 V: off at 48.0, still off at 49.9, on at 50.0. With HR 179 bit 10 clear it never stopped.

**Peak shaving**, windows 08:00-12:00 (5.0 kW, SOC 50) and 18:00-20:00 (7.0 kW, SOC 60): at SOC 55 only the second window was active; at 45 both; at 80 neither. 08:00 is
in the window, 12:00 is out. An AC charge that a half-hour mark asked for was dropped while shaving was active.

## Second round

`tools/settings18k_more.py` runs the rest of the settings that people use. App 0x2A and DSP 0x2B were compared by reading only 📖 and behave the same
unless a line says otherwise.

### Power limits and ramps

| HR | what it does |
|---|---|
| 63 | soft start: 0.1 % of rated power per minute, so 1000 takes one minute to full power. Needs HR 21 bit 6 ✅. The AC-charge ramp uses a fixed 50 Hz constant and is 1.2 times faster at 60 Hz ✅ |
| 64 | nothing: it is stored and copied to parallel units, and never reaches the DSP ✅ |
| 65 | limits battery discharge, in %, except while forced discharge is active ✅ |
| 66 | limits charging from the AC side at all times, not only in an AC-charge window ✅. On generator input, or with HR 110 bit 2 on, a limit from HR 198 takes its place 📖 |
| 74 | limits battery charging, only while charge first is active ✅ |
| 82 | takes the place of HR 65 while forced discharge is active ✅ |
| 336 | DSP 0x27 and later: how fast output comes back after another limit, 0.1 % of rated power per second 📖 |

The DSP takes the lowest of all limits that apply.

### Other settings

| HR | what it does |
|---|---|
| 11 bits 4-6 | nothing: the command handler acts on bits 0-3 and 7 only (0x2A also on bit 8) 📖 |
| 41 | limit for the average grid voltage over 30,000 mains cycles: 10 min at 50 Hz, 8 min 20 s at 60 Hz. The averaging ran ✅; the disconnection was read 📖 |
| 170 | factory tests. Bit 0 generator relay, bit 2 the relay that AC couple and the generator use (inferred from its other conditions), bit 4 screen and key test 📖; bit 3 a fan test, 15 s on and 15 s off ✅ |
| 220-223 | AC couple goes on at or below the start value and off at or above the end value ✅. The defaults 255 % and 80.0 V can't be reached, so they mean "never off" |
| 226 bit 3 | hides the three grid warnings W016-W018 ✅ |
| 226 bits 8, 11-13 | nothing on App 0x1B. On 0x2A: bit 8 generator start logic, bits 11-12 a two-bit choice of what AC couple follows with a GridBOSS, bit 13 a lead-acid charge voltage that follows the battery temperature 📖 |

### How often the DSP runs these routines 📖

- The 20 kHz half of the DSP's main interrupt keeps the mains phase and wakes one task each time it passes 360°. That task calls the routines of HR 41, 63, 92-96
  and the US filter of HR 97, so **once per mains cycle**.
- `0x99abd` runs at 20 kHz itself. So the wait of HR 97 on non-US units is (HR 97 + 1) × 0.5 ms, and the US filter is about 4 ms per count at 50 Hz.
- That makes HR 96 seconds on US units, and mains cycles on others.
- On DSP 0x2B the once-per-cycle part was confirmed; the 20 kHz rate wasn't checked again.

## Corrected along the way

- **18kPV IR 85-95 are served,** from different battery bytes per brand. Our notes said they weren't, because they read 0 until a battery speaks
  ([bms](wiring/ARM-UART5-dongle/topics/bms.md#ir-85-95-on-the-18kpv)).
- **IR 600-899** on the 12000XP and 6000XP are filled by the DSP's frame tag 5. Our notes said nothing writes them 📖.
- **IR 154-169** aren't shown to be auto-test results: the routine we cited only clears them 📖.
- **Two bugs in the Ghidra C28x module** affected floating-point results ([docs/56](56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used)).
- `dongle_data.py --check` now fails when a note calls a setting's effect untraced while `versions/` says the DSP never uses it.

## Still open

- ⚠️ The names of HR 226 bits 11-12 on App 0x2A, and what HR 170 bit 5 does there. HR 11 bit 8 clears the first-start date
  ([docs/75](75-18kpv-newer-registers.md)).
- ⚠️ Other versions weren't run. docs/69 found HR 92-97 sent the same way and used by the same DSP functions from 0x09 to 0x2B, which doesn't prove the behavior.
- ✅ The bits of IR 85-94 are in [docs/72](72-battery-status-words.md), and the contents of IR 600-899 in [docs/73](73-dsp-debug-table.md).
- ⚠️ A test on a real 18kPV. HR 126-131 are the easiest to check: set one mark and watch for AC charging.
