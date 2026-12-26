# 69 — FAAB-2727 on a FlexBOSS21: what differs from the 18kPV's FAAB-1Bxx

The FlexBOSS21 runs the same FAAB firmware family as the 18kPV. This note lists what `FAAB-27xx_20260330_App`, the com image of FAAB-2727, does differently from
`FAAB-1Bxx`, the 18kPV image that our [register data](wiring/ARM-UART5-dongle/data/models/18kpv.yaml) describes.

**These are differences between firmware versions.** The same image runs on an 18kPV, so expect them there too. What belongs to the FlexBOSS21 itself is under
[The unit](#the-unit). For IR 67 and IR 151, which version changed is [known](68-ocp-trip-counter.md). For the rest it was some version between 1B and 27.

**The ones that would trip up a client:**

- **HR 115 and HR 134 are now in 0.001 Hz**, ten times finer. HR 124 and HR 135, their end points, are still in 0.01 Hz.
- **IR 67 is no longer the over-current count.** That is IR 151.
- **HR 101 and 102 are no longer capped at 250 A.** A write takes up to 4000.
- **The CT ratio has two more values**, spread over four bits of HR 110.
- **HR 612-723 read as 0 even when they hold a schedule** ([quirk Q48](31-factory-quirks.md)).

✅ = ran in emulation on this image. 📖 = read in its code only. 🔌 = seen on a real FlexBOSS21 with FAAB-2727 and a GridBOSS (one unit, December 2026, run by the
[ESPHome_EG4-BOSS](https://github.com/snarfattack/ESPHome_EG4-BOSS) project). 🟡 = the name or meaning comes from
[pylxpweb's register map](https://github.com/joyfulhouse/pylxpweb/blob/main/docs/registers/register-map.yaml), which ties EG4's website names to registers.

**How it was compared.** Every write range and switch in our 18kPV data was tried on this image, at the 18kPV's rating code. The `1Bxx` column is that data: we don't have the
older image here, so nothing was run on both side by side.

## Same register, different meaning or unit

| register | FAAB-1Bxx | FAAB-2727 |
|---|---|---|
| IR 67 | over-current trip count | battery temperature. Reads a constant 5 with most lithium brands ([docs/68](68-ocp-trip-counter.md)) 🔌 |
| IR 151 | another word | over-current trip count ✅. Reads 16 on the real unit, not compared with its LCD |
| HR 115 over-frequency derating, start | 0.01 Hz, default 5025 | **0.001 Hz**, default 50250 ✅. 5025 is refused. It must stay above 50.000 Hz and below HR 124 |
| HR 134 under-frequency response, start | 0.01 Hz, 0-6000 | **0.001 Hz**, 0-60000 ✅ (the unit is inferred from the limits: HR 135 may go up to a tenth of HR 134) |
| HR 110 b5-6 and b12-13 | b5-6 is the CT ratio, 0-2. b12-13 is rated as a PV CT ratio | one 4-bit CT ratio, b12-13 on top: 0 = 1000:1, 1 = 3000:1, 2 = 2000:1, 3 = 4000:1, 4 = 6000:1 🔌 (all five website options) |
| IR 186-245 | can echo HR 186-245 | don't 🔌 |

More registers whose usual names are wrong here: [below](#status-words-ir-105-146-152-174-and-180-185).

## Different write limits

✅ all. Limits that follow another setting were tested with that setting moved out of the way.

| register | FAAB-1Bxx | FAAB-2727 |
|---|---|---|
| HR 67 AC charge stop SOC | 1-100 | 1-**101** 🔌. The check is at `0x08046980`: HR 160 + 1 up to 101 |
| HR 99, 144 charge and float voltage | from 50.0 V | from **48.0 V** |
| HR 101, 102 charge and discharge current | 0-250 | 0-**4000**, at rating codes 6, 8 and 10 (also in [docs/67](67-firmware-family-rating-codes.md) for 2A) |
| HR 105 discharge cut-off SOC | 0-90 | 0-**100** |
| HR 119 CT power offset | any word | **-9999 to 9999** |
| HR 234 quick charge minutes | 0-65535 | **0 is refused** |
| HR 226 b10 GridBOSS enable | stored | a write is accepted, but **the bit doesn't change**. So do b11 and b12. A unit with a GridBOSS must get b10 some other way (inferred) |
| HR 1 b3, b15 | stored | a write is accepted, but **the bit doesn't change**. The same goes for b8 and b14 |

**Grid codes.** As before, HR 1 b3 (the US version) decides which ones a write takes. It was set in RAM, followed by the boot routine:

| HR 1 b3 | register | FAAB-1Bxx | FAAB-2727 |
|---|---|---|---|
| set | HR 203 | 0, 1, 2, 5, 6 | 0, 1, 2, 5, 6, **7, 10** |
| set | HR 205 | 0, 1 | 0, 1, **5**, which also sets HR 90 to 220 |
| clear | HR 203 | 3, 4, 7 and up | 3, 4, 8, 9, 11 and up |
| clear | HR 205 | 3, 4 | **2**, 3, 4 |

This agrees with the Monitor Center's names for the new US codes: HR 203 = 7 is New England and HR 205 = 5 is 220/127 V. It gives no US name for 10.

**Defaults** after a settings restore ✅, against the 1Bxx ones, which come from a plain boot, so the method differs: HR 61 0 (was 100), HR 63 1000 (0), HR 107 600 (550),
HR 109 500 (400).

## Registers that are new

It serves IR 0-108, 113-185, 210, 232, 239 and 5000-5120, and HR 0-137, 144, 158-160, 169-170, 176-177, 179-198, 200-229, 231-234, 236-242, 244-245, 252-254,
256-261, 264-266, 268-274, 336, 500-723 and 5000-5017 ✅. Anything else reads 0, except HR 275-335, which repeat HR 274 as filler ✅ (`0x08060224`). No register that the 18kPV data lists as served is missing.

**Not served by FAAB-1Bxx:**

| registers | what it is | what we know |
|---|---|---|
| HR 256-259 | generator run windows | ✅ two windows. 📖 read by the generator logic `sub_0801c458` |
| HR 253, 254 | discharge recovery margins, SOC and voltage | ✅ 5-80 (default 5) and 20-100 (default 20). 🟡 % and 0.1 V |
| HR 229 | offline timeout | ✅ 1-65535, default 360. 🟡 scale 0.1 |
| IR 85-95 | battery status | ✅🔌 [below](#battery-status-ir-85-95). FAAB-1Bxx may serve them too |
| IR 210 | 🟡 quick charge, seconds left | |
| IR 232 | smart load power | 📖 has code that writes it |

**Not in the 18kPV data at all,** so they may be older than 27:

| registers | what it is | what we know |
|---|---|---|
| HR 500-723 | weekly schedule | [below](#weekly-schedule-hr-500-723) |
| HR 269-274 | scheduled off-grid, three windows | 📖 `sub_080230e8` compares them with the clock, only while HR 110 b14 (Off-Grid Mode) is on. 🔌 times and switch match EG4's website |
| HR 233 b1 | battery backup | 🔌 turning it on sets HR 67 to 100 %, and turning it off doesn't restore it. 📖 while b0 or b1 is set the charge logic skips the clock check (`0x08018cd6`), so it charges at any hour, seen with AC charge off 🔌 |
| HR 233 b3 | weekly schedule on | 🟡 name. 📖 tested by four charge and discharge functions |
| HR 233 b12 | 🟡 sporadic charge | 📖 tested in `sub_080153a2` |
| HR 238-240, HR 226 b8 | 🟡 dark start: a window and a power, and its switch | 📖 the logic runs only with the switch on |
| HR 252 | 🟡 busbar current, A | ✅ 50-5000, default 240 |
| HR 260 | 🟡 bus 1 protection voltage | a wrong value could defeat a protection |
| HR 268 | 🟡 export lock power, 0.1 kW | ✅ 1-255, default 255 |
| HR 336 | 🟡 normal ramp rate, 0.1 A | ✅ 1-1000, default 1000 |
| IR 239, HR 231, 236, 241, 242, 244, 245, 261, 264-266 | not identified | |

Time registers hold the hour in the low byte and the minute in the high byte, as on the 18kPV.

## The unit

- **Rating code 8** 🔌 (HR 0 b5-7 plus HR 1 b8), as [docs/67](67-firmware-family-rating-codes.md) inferred. Every limit above was the same at codes 6 (18kPV) and 8 ✅.
- **HR 66, 74 and 82 stop at 12.0 kW** ✅, the same as an 18kPV. 🔌 The real unit refused 16.0 kW and more. The exact edge was only seen in emulation.
- **HR 179 b9 and b10 move together** 🔌✅: changing the charge or the discharge control type changes both.
- **IR 14, 140 and 141 mean what they do on the 18kPV** 🔌: at a grid-off test IR 14 went from 144 to 146, and the grid voltages read 0.

## Weekly schedule, HR 500-723

Four tables of 56 registers: AC charge 500, forced charge 556, forced discharge 612, peak shaving 668 (✅ the first two, 🟡 the last two names). Each covers 7 days (✅ Monday first) with 2 slots a day.

**Writing ✅.** Only a dongle-frame func 0x10 (`sub_08043468`) works, with exactly 8 registers (one day of one table) starting at a multiple of 8 from the
table's first register. Func 06, plain func 0x10, any other count and any other start are refused. It is accepted with the weekly schedule (HR 233 b3) off.
The day is two slots of four registers:

| register | content |
|---|---|
| +0 | low byte power (0.1 kW), high byte SOC limit (%) |
| +1 | battery voltage limit (0.1 V) |
| +2, +3 | start, end: hour in the low byte, minute in the high byte |
| +4 to +7 | the same for slot 2 |

**EG4's own app builds the same message 📖.** The older EG4 Monitor app (Android, 1.5.0) has a func 0x10 write for its local connection (`WriteMultiCommand`): address 0, func, 10-byte serial,
first register at byte 12, count at 14, byte count at 16, data from 17, then the CRC. That is the layout we used. The app uses it only to set the clock, and it has no weekly schedule, so it
confirms the message and not the content of the table.

An all-zero slot is accepted and clears it. An end before the start is refused. Overlapping slots are accepted.
Accepted ranges at rating code 8 with default settings. Some limits move with other settings:

| table | power (0.1 kW) | SOC % | voltage (0.1 V) |
|---|---|---|---|
| AC charge | 0-120 | 6-100 | 420-590 |
| forced charge | 0-120 | 0-100 | 480-590 |
| forced discharge | 0-120 | 0-100 | 400-560 |
| peak shaving | 0-254 | 10-100 | 401-590 |

**Reading ✅ gives a different layout.** A read returns the table as stored, grouped by field and not by day. For each slot, 28 registers (slot 2 follows slot 1):
7 power bytes, 7 SOC bytes, 7 voltage registers, then 7 bytes each of start hour, start minute, end hour and end minute. Within a register the low byte comes first.

**Checked on a real FlexBOSS21 (FAAB-2727, 2026-12-26) ✅.** With the weekly mode off, one AC charge slot was set on EG4's website: Tuesday T1, 1.7 kW, 54.0 V, 89 %,
01:10-02:20. HR 500-611 had read all 0. Afterwards these changed, over plain Modbus, and HR 233 stayed 0:

| register | value | content |
|---|---|---|
| HR 500 | `0x1100` | Tuesday power, 17 = 1.7 kW |
| HR 504 | `0x0059` | Tuesday SOC, 89 % |
| HR 508 | `0x021c` | Tuesday voltage, 540 = 54.0 V |
| HR 514, 518 | `0x0100`, `0x000a` | start hour 1, start minute 10 |
| HR 521, 525 | `0x0200`, `0x0014` | end hour 2, end minute 20 |

Then a PV Charge Priority slot, Sunday T2, 2.3 kW, 55.0 V, 77 %, 03:25-04:35: HR 587 `0x0017`, 590 `0x4d00`, 597 `0x0226`, 601 `0x0003`, 604 `0x1900`, 608 `0x0004`,
611 `0x2300`. The AC charge table kept its slot.

In both tables all 56 registers are identical to the emulator's for the same slots. So the first two tables, Monday first to Sunday last, both slots, the units and the read
layout are confirmed. Not checked on a real unit: forced discharge and peak shaving, our own write message, and what the schedule does when it is on. The website calls the switch
*Week Daily Working Mode* and lists the tables as AC Charge, PV Charge Priority, Forced Discharge and PeakShaving.

**HR 612-723 read as 0 over plain Modbus ✅.** A dongle-frame read that starts at 612 works ([docs/31 Q48](31-factory-quirks.md)). So a plain client can't tell an empty discharge
schedule from an unreadable one.

**The LCD has no weekly schedule 📖.** None of the FlexBOSS LCD V25 pages shows one, only the daily windows. In the ARM code the table is used directly by the dongle-frame write,
the read serializer, four charge and discharge functions and the flash load and save code, and by nothing that serves the screen.

## IR 6 "Internal Fault": two packed bytes, mostly not a fault

Our 18kPV data has no source for this register, so this may hold for FAAB-1Bxx too.

Sources: ARM `FAAB-27xx_20260330_App`, DSP `Para375` and `Para075` (`20260330`; both write the same codes). DSP addresses are Para375 word
addresses. ✅ = run in the emulator, 📖 = read from the code, ❓ = inferred.

**High byte: which branch the mode logic last took while staying in its mode.** The DSP's mode handlers store a fixed number in `0x107eb`
each time they decide *not* to change mode 📖. It goes out as byte 16 of telemetry page 5 (builder `FUN_0009b089`) 📖, and the ARM copies it
unchanged to `0x2000ec71` and IR 6 ✅. Each mode has its own numbers, so the byte follows IR 0. A mode change doesn't write it, so the old
number stays until the new mode's handler stores one.

| high byte | mode (IR 0) | handler |
|---|---|---|
| `01`-`15`, `43` | Standby (`00`) | `0x962aa` |
| `16`-`21` | PV on-grid (`04`) | `0x96590` |
| `22`-`26` | PV charge (`08`) | `0x967a6` |
| `27`-`2D` | PV charge + on-grid (`0C`) | `0x968cd` |
| `2E`, `2F`, `41` | Battery on-grid (`10`) | `0x96a97` |
| `30`-`33` | PV + battery on-grid (`14`) | `0x96c21` |
| `34`, `35`, `42` | AC charge (`20`) | `0x96dbe` |
| `36`, `37` | PV + AC charge (`28`) | `0x96ed8` |
| `38`, `39` | Battery off-grid (`40`) | `0x9707c` |
| `3A`-`3C` | PV + battery off-grid (`C0`) | `0x9718c` |
| `3D` | PV charge + off-grid (`88`) | `0x972b7` |
| `3E` | PV off-grid (`80`) | `0x9741b` |
| `3F` | Fault (`01`): the fault dword is still set | `0x97613` |
| `40` | Programming (`02`) | `0x97627` |

No code was found for mode `60`. Conditions behind some codes 📖 (the condition names are ❓, matched to the
[18kPV DSP's](wiring/ARM-UART5-dongle/topics/operating-state.md) tests):

| code | condition |
|---|---|
| `01` | Standby: the checks before any mode decision haven't passed |
| `05` / `06` | Standby, grid good, no PV: the battery may not discharge / it may, but nothing asks for it |
| `0D` | Standby: AC charge is requested, but the battery may not charge and there is no PV |
| `10` | Standby, no grid: off-grid output isn't available and there is no PV |
| `2E` / `2F` | Battery on-grid: PV is usable / not usable |
| `34` / `35` | AC charge: PV is usable / not usable |
| `38` / `39` | Battery off-grid: PV is usable / not usable |

**Low byte: flags.**

| bit | meaning | set by |
|---|---|---|
| 0 | warning bit 24 (GFCI module fault on the 18kPV), removed from IR 62/63 | ARM ✅ |
| 1 | fault bit 22 (hardware over-current on the 18kPV), removed from IR 60/61 | ARM ✅ |
| 2-4 | the DSP's PWM trip inputs 1-3 at the most recent trip: `EPWM1_TZCBCFLG` for a cycle-by-cycle trip, `EPWM1_TZOSTFLG` for a one-shot trip. They stay on until the next trip or a DSP restart. Which current each input watches isn't traced | DSP 📖, ARM ✅ |
| 5 | fault bit 14 (bus short circuit on the 18kPV), removed from IR 60/61 | ARM ✅ |
| 6 | `0x2000ec70` = 1. No writer found, so probably always 0 | ARM ✅ |
| 7 | the ARM's AFCI link isn't answering (❓ from its pairing with warning bit 1) | ARM 📖 |

⚠️ **Bits 0, 1 and 5 are the only trace of those three events.** The ARM strips them before the fault and warning registers. If bit 1's or
bit 5's fault is the only one, it also sets IR 0 to Standby instead of Fault ✅.

**On a real FlexBOSS21 (FAAB-2727):** the mode ranges hold. In 7 days of Home Assistant history, 487 of 491 changes of the high byte matched the
working mode. A grid-off test on 2026-12-26 showed `3D`, `3B`, `24` and `31`, each in its own mode. Not seen yet: battery off-grid, PV off-grid
and fault. Of the flags only bit 2 was seen, always on, so their meanings are unchecked.

## Status words: IR 105, 146-152, 174 and 180-185

The Modbus PDF calls IR 146-152 arc levels, IR 105 a BMS update state and IR 180-185 per-phase power. On this image only IR 152 and the two lowest bits of IR 105 fit their names. Our 18kPV data has
IR 105, 146-152 and 174 as unconfirmed and doesn't list IR 180-185, so these may hold for FAAB-1Bxx too.

✅ here means a change to the RAM behind the register showed up in the emulated read. The meanings come from the code 📖 unless noted.

| register | served from | what it is |
|---|---|---|
| IR 105 | five values added together | battery firmware update state and other flags, [below](#ir-105-bit-by-bit) ✅ |
| IR 146 | `0x2000eb34` ✅ | a word from the DSP. The [XR 60](wiring/ARM-UART5-dongle/topics/arc-fault.md) has a generator relay change count here ❓ |
| IR 147 | `0x2000ec52` ✅ | a byte from the DSP, not identified. 🔌 0 |
| IR 148 | `0x2000ec73` low byte ✅, `0x2000ec74` high byte | two bytes from the DSP, on the XR 60 a relay-open and a grid-reject reason ❓. 🔌 the high byte changed from 3 to 5 at one grid-off test and from 5 to 3 at another, which fits |
| IR 149 | `0x2000e838` ✅ | flags set by the update code at `0x080369a0`-`0x08036b9a`: bits 0-4 and 5-9 are pairs for five cases, as in the XR 60's battery firmware update result (done, failed) |
| IR 150 | `0x2000e83c` | flags set by the start-up and DSP update code. Not decoded |
| IR 151 | `0x2000eb30` | over-current trip count ([docs/68](68-ocp-trip-counter.md)) |
| IR 152 | `0x2000e562` | **maximum arc level CH4**, from the arc-fault board, with its two bytes swapped ✅: `0x0144` in the board's reply reads as `0x4401`. The XR 60 has an event counter here |
| IR 174 | `0x2000e564` ✅ | how often the ARM gave up sending its settings to the DSP after 8 tries (`0x08058412`), as on the XR 60 |
| IR 180-184 | `0x2000e570`-`0x2000e578` | working values that a routine at `0x0803c280`-`0x0803c4b0` stores: IR 180 is a small flag byte, IR 181-183 are values divided by 10. It looks like a meter calibration ❓. IR 184's writer wasn't found |
| IR 185 | `0x2000ec5e` low byte, `0x2000ec5d` high byte ✅ | **fan speed in %**, from which the ARM sets all four TIM1 PWM channels (`0x0801d30c`), and more fan-stuck flags |

The arc-fault parser (`0x08014b3a`) stores all four channels' arc and maximum arc levels, but only the CH4 maximum reaches Modbus ✅. IR 147 and 148 load
the CH3 and CH4 arc levels and then overwrite them with the DSP bytes 📖.

### IR 105, bit by bit

| bits | served from | what it is |
|---|---|---|
| 0-1 | `0x2000ec7d` | **battery firmware update over CAN**, with the Modbus PDF's codes: 1 upgrading, 2 successful, 3 failed ✅. 0 means none since boot, as no code was found that sets it back to 0 |
| 2 | `0x2000e971` b4 | set and cleared by the generator logic 📖 (`0x0801c8f0`), not named |
| 3 | `0x2000ec6d` | the generator logic wants the generator running 📖 |
| 4 | `0x20000191` | input pin PC7 ✅, read once at start-up (`0x0803fa9c`). It also picks the external flash addresses 📖 |
| 8-15 | `0x2000ec5c` | fan-stuck flags, which raise warning bit 9 📖 |

- **Mask it.** The whole register idles at `0x0010` in emulation, so comparing it with 1, 2 or 3 never matches.
- **Checked ✅** by giving the update routine (`0x0802c664`) battery replies: a good block reply gives `0x0011`, the last one `0x0012` and a bad one `0x0013`. No real update was seen.
- **Only lithium brands 1 and 6** reach that routine 📖 (`0x0802f5e4`), while the transfer state `0x2000ec57` is 8.
- **3 may not be final:** the routine starts over after a failure, up to about 1000 times 📖.

## Battery status, IR 85-95

Our 18kPV data lists these as not served, and so did an earlier version of this note. They're copied through a temporary array on the stack (filled at
`0x0805d0ba`-`0x0805d348`), which a trace of RAM reads misses. The 18kPV's FAAB-1Bxx could have been misread the same way. We don't have that image here to check.

With lithium brand 0, 1, 2, 5, 6, 18 or 19 and CAN ✅ (battery frames run through the image's own CAN task):

| register | content |
|---|---|
| IR 85-89 | 0 in these runs |
| IR 90 | battery frame `0x35C`, byte 0, unchanged |
| IR 91-94 | battery frame `0x359`, bytes 0-3: protection, then alarm bits |
| IR 95 | the ARM's summary of `0x35C` byte 0 (`0x2000c184` + `0xe5`), one bit per request |

| `0x35C` byte 0 | IR 95 |
|---|---|
| bit 7, charge allowed | `0x01` |
| bit 6, discharge allowed | `0x02` |
| bit 5 or 4, force charge | `0x10` |
| bit 3, full charge request | `0x20` |

The bit names are the usual ones for this frame, not from this image. 🔌 A real unit on brand 1 reads IR 90 = 192 (`0xC0`) and IR 95 = 3: both allowed.

- **Other brands ✅:** 8, 14 and 22 leave IR 85-94 at 0. Brand 20 fills IR 85, 86, 88 and 89 instead. Brand 21 fills IR 85-92 from other frames.
- **IR 90 with RS-485** comes from `0x2000c184` + `0x94` 📖 (inferred: `0x2000ec60` marks RS-485).
- **IR 95 📖** comes from `0x2000ec42` while `0x2000ec3a` is 1 (❓ a parallel slave using the master's battery data), and from the inverter's own flags on brands 30 and 31.

## The screen's Data › Other page, by register

From EG4's FlexBOSS screen files, LCD V25 ([public download](https://eg4electronics.com/wp-content/uploads/2026/04/FlexBOSS-Screen-Kit-LCD-Firmware.zip), sha256 `06ed0901…`). On this image
the OCP count in the third row is IR 151 📖, from VP `5080`; the 18kPV's `FAAB-1Bxx` has it at IR 67.

Labels from the page image, slots from its `14ShowFile.bin`, sources from the ARM's screen-buffer routine 📖, register bytes ✅.
Codes with two decimal digits hold two reasons in one byte. No code list was found.

| row | first value | second value |
|---|---|---|
| `T0/T1` | IR 64 | IR 65 |
| `T2/T3` | IR 66 | IR 108 |
| `OCP/Grid OnOff Cnt` | IR 151 | IR 14 |
| `ExitReason1/2` | IR 21 | IR 22 |
| `InnerFlag/Run Trace` | IR 6 low byte, bits 2-4 moved down to 0-2 | IR 6 high byte |
| `NoDis/chgReason` | IR 13 low byte, ones digit | IR 13 low byte, tens digit |
| `Dis/chg LimitReason` | IR 144 high byte, tens digit | IR 144 high byte, ones digit |
| `Dis/chg CurrLimit` (A) | IR 143 low byte | IR 143 high byte |
| `Inv/Rec LimitReason` | IR 144 low byte, tens digit | IR 144 low byte, ones digit |
| `Inv/Rec CurrLimit` (A) | IR 142 low byte | IR 142 high byte |

## Where the Modbus code is

| what | address |
|---|---|
| IR / HR serializer | `0x0805c61c` / `0x0805e73c`, buffer `0x20009dbc` |
| func 03 handler, plain / dongle frame | `0x08042510` / `0x08042c58` |
| func 04 handler, plain / dongle frame | `0x08042e10` / `0x08042f80` |
| writes: func 06 and 0x16, and plain func 0x10 | `0x08044440` |
| writes: dongle-frame func 0x10 | `0x08043468` |
| settings in RAM | from `0x2000d488` |

## Reproduce

    LXP_FACTORY_IMAGE=reference/FAAB-27xx_20260330_App.bin python3 tools/reg_ram_trace.py hr 200 256

The range comparison, write, weekly-table and gating checks used throwaway scripts that aren't in the repo. They write one register at a time through the image's own handler
and read it back. The boot routine `sub_08027f04` must run first, or HR 66, 74 and 82 refuse every value. Images and hashes: [`reference/README.md`](../reference/README.md).

## Open

1. Read HR 115 and HR 134 on a real unit. A 60 Hz unit should show five digits in HR 115, such as 60250.
2. Run the same comparison on an image between 1B and 27, to date each change.
3. Read the weekly forced discharge and peak shaving tables on a real unit. That needs a dongle-frame read.
4. Trace the 🟡 bits of HR 226 and 233, and what sets HR 226 b10.
5. On a real unit, compare IR 185's low byte with the fans' speed.
6. Compare the DSP images with `fAAB-xx1C`. Only the parts behind IR 6, 14 and 151 were read.
