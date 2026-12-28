# The 18kPV family's over-current (OCP) trip count, and IR 67 by firmware version

A FlexBOSS21 owner on FAAB-2727 reported that IR 67, which we called the OCP trip count, always reads 5. They were right about their
firmware. This note says what each register holds on every firmware version we have, and proves what the OCP count counts.

**Short answers**

- **IR 67 is the OCP trip count up to App 25xx. From App 26xx (2025-12-29) it is a battery temperature, and the count is at IR 151.**
- **The count goes up when a hardware trip signal has shut the power transistors off.** Three input pins of the DSP carry that signal. While
  it lasts, the count goes up once per PWM period, 20,000 times a second. It is not a count of separate faults.
- **It is really over-current:** the same trips, once there are too many, raise fault E022, which the LCD calls `Hard over curr`. The 18kPV
  manual explains that fault as over-current at hardware level.
- **Not proven:** the current at which it trips, and which current it is. The circuit that drives the three pins is outside the DSP, so the
  firmware can't tell. Nobody has compared IR 151 with the LCD on a real unit yet.

Marks: ✅ ran in an emulator or read directly from the machine code, 🟡 inferred, ⚠️ open.

## By firmware version

A release name such as FAAB-2727 is the App (ARM) version, then the DSP version. The two change separately: the App decides **which register**
shows the count, the DSP decides **what is counted**. IR 67 = OCP does not depend on the battery setting on any of these versions.

### App: which register

✅ All 28 archived App images: a DSP record with a marked count was given to the image's own parser, then its own register code was run
(`tools/ocp_trip.py arm`). The grid on/off count is at IR 14 on all of them.

| App | file date | IR 67 | IR 151 |
|---|---|---|---|
| 0Axx | 2023-02-25 | OCP count | other |
| 0Dxx | 2023-05-13 | OCP count | other |
| 0Exx | 2023-05-18 | OCP count | other |
| 10xx, 11xx | 2023-07-01 | OCP count | other |
| 13xx | 2023-08-09 | OCP count | other |
| 16xx | 2023-10-18 | OCP count | other |
| 17xx | 2024-01-16 | OCP count | other |
| 18xx | 2024-02-20 | OCP count | other |
| 19xx | 2024-03-07 | OCP count | other |
| 1Bxx | 2024-05-28 | OCP count | other |
| 1Exx V3, V4, V6 (LUMA) | 2024-11-20, 12-17, 12-30 | OCP count | other |
| 1Cxx V2 (LUMA) | 2024-12-31 | OCP count | other |
| 1Fxx | 2025-01-13 | OCP count | other |
| 20xx V0B, V0C | 2025-02-25, 2025-04-02 | OCP count | other |
| 21xx (three builds) | 2025-04-09, 04-29, 05-21 | OCP count | other |
| 23xx | 2025-08-01 | OCP count | other |
| 25xx | 2025-09-25 | OCP count | other |
| **26xx** | **2025-12-29** | **battery temperature** | **OCP count** |
| 27xx | 2026-03-30 | battery temperature | OCP count |
| 2Axx | 2026-10-12 | battery temperature | OCP count |

Not in the archive, so not checked: 1Axx, 1Dxx, 22xx, 24xx, 28xx and 29xx. Since the
versions around them agree, 1A-24 almost certainly match them, and 28-29 match 27xx (🟡).

**What 26xx changed (✅).** The older code works out a battery temperature, `(t ± 5) / 10`, and then overwrites it with the OCP count. The newer code
dropped the overwrite and the division but kept the ± 5. With a lithium battery, only brands 17 and 21 supply a temperature. Every other brand
gives 0 + 5 = **5**. The details are in
[temperatures-fans](wiring/ARM-UART5-dongle/topics/temperatures-fans.md#ir-67-changed-at-faab-26xx). The vendor's release notes don't mention
the move. The one for FAAB-2626 does add charge-voltage adjustment from the battery temperature probe, which may be why (🟡).

**The fan logic changed in the same build.** ✅ The App's fan routine was run at no load on 1B, 21, 23, 25, 26, 27 and 2A (`tools/fan18k.py`):

| temperature (register) | App 1B-25: starts at | full speed at | App 26-2A: starts at | full speed at |
|---|---|---|---|---|
| IR 64, 66, 108 | 75.0 °C, 30 % | 95.0 °C | **65.0 °C, 10 %** | **80.0 °C** |
| IR 65 (transformer) | 75.0 °C, 30 % | 95.0 °C | 75.0 °C, 10 % | 90.0 °C |

- The new routine takes 10.0 °C off the transformer temperature before it picks the hottest one (`0x0801ccc4` on 26xx). IR 65 itself isn't changed.
- Its instructions are the same on 21, 23 and 25, and the same on 26 and 27.
- **The two changes share a build, not code:** on no version does the fan routine read the OCP count or the temperature that feeds IR 67. So
  the fan change isn't the direct cause of the move. Whether both came from one piece of work can't be seen in the images (⚠️).
- **The release notes make it look like a 2727 change.** EG4's own notes go from FAAB-2525 straight to FAAB-2727, and the 2727 one lists fans that start
  at a lower temperature. The change was already in FAAB-2626, whose notes (not EG4's) only mention less fan noise.

**For a client:** HR 9's high byte is the App version. Below `0x26` read IR 67, from `0x26` read IR 151.

### DSP: what is counted

✅ All 51 archived DSP images, both chip variants (`Para075` and `Para375`, which agree on every version), matched on their machine code
(`tools/ocp_trip.py dsp`).

| DSP | file date | the three trip pins act as | adds 1 | fault E022 after |
|---|---|---|---|---|
| 09 | 2023-01-14 | one-shot trips | each one-shot trip | more than 100 trips, or 1 on pin GPIO24 |
| 0E | 2023-05-13 | one-shot | same | same |
| 10 | 2023-07-01 | one-shot | same | same |
| **12** | **2023-08-01** | **cycle-by-cycle trips** | each PWM period with a trip, plus each one-shot trip | **more than 60,000** periods |
| **16** | **2023-10-20** | cycle-by-cycle | same | **more than 10,000** periods |
| 17, 18, 19 | 2024-01-12, 02-26, 03-07 (`Para375` 03-11) | cycle-by-cycle | same | 10,000 |
| 04 (a separate line) | 2024-04-15 | cycle-by-cycle | same | 10,000 |
| 1B, 1C, 1E | 2024-05-23, 06-19, 11-13 | cycle-by-cycle | same | 10,000 |
| 1F, 20, 21 | 2025-01-10, 02-25, 03-04 | cycle-by-cycle | same | 10,000 |
| 22 (two builds) | 2025-04-09, 04-28 | cycle-by-cycle | same | 10,000 |
| 23, 25, 26 | 2025-07-30, 09-25, 12-29 | cycle-by-cycle | same | 10,000 |
| 27, 28, 2B | 2026-03-30, 04-14, 09-28 | cycle-by-cycle | same | 10,000 |

- **Counts from before and after DSP 12 can't be compared.** Before, one trip event added 1 and kept the outputs off for about 5 periods. After,
  a trip only cuts the rest of the current period, and a long one adds 1 per period.
- The release notes for FAAB-1312, the first release with DSP 12, list better surge power off-grid. Trips that no longer stop the output would
  help there (🟡).
- The pins, the PWM period and the place in the record to the ARM never changed.
- The XR 60 (DSP `FCAA-xx08`, `xx09`) has the same pins, trip type, two increments and 10,000 limit (✅). Its count is at IR 67 on both Apps we have.

## What adds 1, step by step

Addresses are word addresses in `fAAB-xx1C_Para375_20240619`. The interrupt code is copied from flash `0x82800` to RAM `0xb000` at start-up; the flash
address is given.

**The signal.**

1. The DSP's input X-BAR takes GPIO27, GPIO26 and GPIO24 (`0x98ecc`-`0x98ed0`) as INPUT1-INPUT3. On this chip those are the trip inputs TZ1, TZ2 and
   TZ3 [1]. They are active-low [2]. The three pins get pull-ups and skip the input filter, so nothing delays them (✅).
2. All ten PWM modules in use (1-4, 6-10, 12) take the three inputs as cycle-by-cycle trips (`0x992bc` for the first). On a trip, modules 1-4, 6 and
   10 force both outputs low at once, in hardware. Module 12 does so for one output. Modules 7-9 are set to ignore it (✅).
3. A cycle-by-cycle trip ends at the start of the next PWM period if the pin has gone back [3].

So something outside the DSP decides that there is an over-current. In the image traced, no code touches the DSP's own comparators or DACs by a
direct address. No setting
changes the limit either: these pins only ever reach the trip inputs.

**Path 1, the normal one: the PWM interrupt** (`0x84f92`, vector INT3.1 = ePWM1).

- It runs once per PWM period: 120 MHz system clock ÷ 2, counting up and down to 1500, is **20 kHz, every 50 µs** (✅).
- It tests ePWM1's cycle-by-cycle trip flag (`0x4093` bit 1). If set, it clears the flag (`0x4097`) and adds 1 to the OCP count `0x10417`
  (`INC` at `0x84fe1`) and to a second counter, `0x1034e`.
- The hardware keeps that flag set until software clears it [3], so a trip shorter than 50 µs is still seen, and several within one period add 1 in all.
  If the pin is still active, the flag sets again at once [4], so a steady over-current adds 1 every 50 µs.

**Path 2: the one-shot trip interrupt** (`0x85159`, vector INT2.1 = ePWM1 trip).

- Every run adds 1 to both counters (`INC` at `0x851a4`), records the cause, and marks the outputs to be switched on again after 5 periods.
- On DSP 09-10 this was the only path, fed by the three pins. From DSP 12 the pins no longer cause one-shot trips. What is left is a debugger halting
  the CPU (input TZ6 [2]) and one trip that the start-up code forces itself (`0x99304`) with this interrupt switched on.
- So a unit should read **at least 1** soon after it starts (🟡: the emulator has no PWM hardware to show it).

**When it goes back to 0.** No code sets or clears it. The C start-up table leaves it out on every version, but the chip's boot ROM clears all RAM on
power-up, external reset and watchdog reset [5]. So it counts since the DSP last started. It wraps from 65535 to 0, which takes 3.3 s of steady
over-current.

## Why it is over-current, and not just some trip

The second counter, `0x1034e`, goes up in the same places. It leads to a fault with a name (✅ except where marked):

1. Over 10,000 (path 1), over 100 (path 2), or one one-shot trip on GPIO24: bit 7 of `0x10349` is set.
2. `0x92a7d` turns that into fault bit 22 (`0x10433` bit 6).
3. The frame to the ARM carries the fault word, and the ARM takes it in. ⚠️ **Corrected 2026-12:** App 0x1B doesn't serve
   it at IR 60/61, as this said, but at IR 6 bit 1, and IR 0 then reads 0 ([docs/74](74-18kpv-status-words.md)). Bit 22 is E022: `Hard over curr` on the 18kPV's LCD,
   over-current protection in the Modbus PDF, over-current at hardware level in the 18kPV manual.
4. The fault is cleared after 120 s. The second counter alone is cleared after 30 minutes without the fault (3,600 passes of a 0.5 s task). The OCP
   count is left alone both times.

Together with the LCD's own label for the count, `OCP`, that is EG4's own name for these trips, reached from both ends. 10,000 counts are 0.5 s of steady
over-current.

**A small count is therefore harmless by the firmware's own measure:** a few cut periods, 50 µs each, as a motor starting could cause (🟡). A count that
climbs by thousands is on its way to E022.

## Checks

| check | result |
|---|---|
| Path 1 run in Ghidra's emulator with each trip flag alone | only bit 1 adds 1; 65535 goes to 0 |
| Path 1 with the second counter at 9,999 | the next trip reaches 10,000 with no fault, the one after sets the fault bit |
| Path 2 run with each cause alone | always adds 1; GPIO24 sets the fault bit at once, others on trip 101 |
| Record builder run with count `0x1234`, then all 28 App images | the count leaves in bytes 5-6 of record 5, and comes out at the register in the table |
| Search for other writers | two `INC`s and one reader. The code that Ghidra had skipped was disassembled too |

## Corrections to what we published

- "Only one place adds 1": there are two. The one-shot interrupt was in code that Ghidra had not disassembled.
- "Which signal drives TZ1-TZ3 is not traced": it is GPIO27, 26 and 24. What drives those pins on the board is still open.
- "The other counter doesn't show on the dongle": it does, as fault E022.

## Open

- ⚠️ **Check on a real unit:** on App 26xx or newer, compare IR 151 with the first number of `OCP/Grid OnOff Cnt` on the LCD (Data › Other).
- ⚠️ **What drives GPIO24, 26 and 27**, and at what current. This needs the control board: follow the pins back to the comparators.
- ⚠️ Which pin tripped isn't reported: with cycle-by-cycle trips the firmware doesn't look.

## Sources for the chip

Quoted by a web search; the documents themselves were not opened here.

1. TI F2837x datasheet, input X-BAR table: INPUT1-3 feed TZ1-TZ3.
2. TI [F2837xD technical reference manual](https://coecsl.ece.illinois.edu/me461/Labs/EPWM_Peripheral.pdf), trip-zone chapter: TZ1-TZ3 through the input
   X-BAR, TZ6 from the CPU's emulation stop. The active-low polarity came from the same search, from another source.
3. TI [SPRAAR4](https://www.ti.com/lit/pdf/spraar4): a cycle-by-cycle trip ends when the PWM counter reaches zero, the flag stays until cleared.
4. TI E2E forum: the flag sets again at once if the event is still there.
5. TI [F2837xD technical reference manual](https://coecsl.ece.illinois.edu/me461/Labs/tms320f28379D_TechRefi.pdf): the boot ROM clears RAM after power-on,
   external, watchdog and hibernate resets.

The images are in the private `lxp-factory/firmware_archive/PCS/FAAB/` and `lxp-factory/xr60/`. Ghidra set-up: [docs/56](56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used).
