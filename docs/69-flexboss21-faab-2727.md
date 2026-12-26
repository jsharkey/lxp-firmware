# 69 — FlexBOSS21 firmware FAAB-2727: what it serves, and what an ESPHome config can add

First pass over `FAAB-27xx_20260330_App`, the com image of FAAB-2727. The question was which registers and features
[ESPHome_EG4-BOSS](https://github.com/snarfattack/ESPHome_EG4-BOSS), an ESPHome config for the FlexBOSS21 and GridBOSS, didn't use yet (December 2026). "The project" below
means that one, and its registers are in [`flexboss21.yaml`](https://github.com/snarfattack/ESPHome_EG4-BOSS/blob/main/flexboss21.yaml). Of the two DSP images, only the parts behind IR 6, 14 and 151 were read.

✅ = seen in this image, in emulation. 📖 = read in its code only. 🟡 = the name or meaning comes from
[pylxpweb's register map](https://github.com/joyfulhouse/pylxpweb/blob/main/docs/registers/register-map.yaml), which ties EG4's portal names to registers with live
reads of an 18kPV and a FlexBOSS21 on FAAB-2727. Only two things were checked on a real FlexBOSS21, both by reading: the
[weekly schedule](#weekly-schedule-hr-500-723) (HR 500-611) and the [rating code](#limits).

Images and hashes: [`reference/README.md`](../reference/README.md).

## Where the Modbus code is

| what | address |
|---|---|
| IR / HR serializer | `0x0805c61c` / `0x0805e73c`, buffer `0x20009dbc` |
| func 03 handler, plain / dongle frame | `0x08042510` / `0x08042c58` |
| func 04 handler, plain / dongle frame | `0x08042e10` / `0x08042f80` |
| writes: func 06 and 0x16, and plain func 0x10 | `0x08044440` |
| writes: dongle-frame func 0x10 | `0x08043468` |
| settings in RAM | from `0x2000d488` |

## What it serves

| space | registers |
|---|---|
| IR | 0-84, 96-108, 113-185, 210, 232, 239, and per-pack data at 5000-5120 |
| HR | 0-137, 144, 158-160, 169-170, 176-177, 179-198, 200-229, 231-234, 236-242, 244-245, 252-254, 256-261, 264-266, 268-274, 336, 500-723, 5000-5017 |

A register outside this list reads 0. New against the `FAAB-1Bxx` reference: IR 210, 232 and 239, HR 252-254, 256-261, 264-266, 268-274, 336 and 500-723.

## Features the project doesn't use

### Worth adding

| feature | registers | what we know |
|---|---|---|
| **Quick charge** | HR 233 b0, HR 234, IR 210 | ✅ Turning b0 on sets HR 234 to 60, off sets it to 0. HR 234 takes a write only while b0 is on. 🟡 HR 234 is minutes, IR 210 the seconds left |
| **Battery backup** | HR 233 b1 | ✅ stored, and tested by the charge logic `sub_0801843c`. 🟡 name. The effect isn't traced |
| **Scheduled off-grid** | HR 269-274, switch HR 110 b14 | ✅ three windows, start then end. 📖 `sub_080230e8` compares them with the clock, only while HR 110 b14 is on. 🟡 the names |
| **Grid peak shaving** | HR 206-212, 218, 219, 232 | ✅ HR 206 and 232 (0.1 kW) are refused until HR 179 b7 is on. SOC limits HR 207 and 218, voltage limits HR 208 and 219, windows HR 209-212. The project has the switch but none of its settings |
| **Generator run windows** | HR 256-259 | ✅ two windows. 📖 read by the generator logic `sub_0801c458` |
| **Weekly schedule on?** | HR 233 b3 | 🟡 on = the weekly table (HR 500-723) replaces the daily windows (HR 68-89). 📖 tested by four charge and discharge functions. Useful to show, as the daily windows would then do nothing |

Time registers hold the hour in the low byte and the minute in the high byte. ✅ Ranges are 0-23 and 0-59.

### Useful in some setups

| feature | registers | what we know |
|---|---|---|
| SOC and voltage hysteresis | HR 253, 254 | ✅ 5-80 (default 5) and 20-100 (default 20). 🟡 % and 0.1 V |
| Export lock power | HR 268 | ✅ 1-255, default 255. 🟡 0.1 kW |
| Normal ramp rate | HR 336 | ✅ 1-1000, default 1000. 🟡 0.1 A |
| Busbar current | HR 252 | ✅ 50-5000, default 240. 🟡 A |
| Dark start | HR 238-240, switch HR 226 b8 | ✅ a window and a power. 📖 the logic runs only with HR 226 b8 on. 🟡 the names |
| Sporadic charge | HR 233 b12 | 🟡 name. 📖 tested in `sub_080153a2` |
| Smart load, AC couple | HR 213-217, 220-223 | On a system with a GridBOSS these belong to its ports instead |
| Smart load power, off-grid retry countdown | IR 232, 175 | 📖 both have code that writes them |
| Offline timeout | HR 229 | ✅ 1-65535, default 360. 🟡 scale 0.1 |

### Best left alone

- **Grid-code settings:** HR 181-193 (volt-watt, reactive power), 203, 205.
- **HR 260**, 🟡 bus 1 protection voltage. A wrong value could defeat a protection.
- **Commands and service words:** HR 11 (resets), 170 (relay override), 225 (LCD password), 231, 241, 242.
- **No use found:** IR 154-169, which nothing in the image was seen to write (🟡 the LuxPower table calls them auto-test results), HR 126-133, 180, 264-266, 5000-5017.
- **Identity:** HR 224 (LCD version), 244, 245.

### Weekly schedule, HR 500-723

Four tables of 56 registers: AC charge 500, forced charge 556, forced discharge 612, peak shaving 668 (✅ the first two, 🟡 the last two names). Each covers 7 days (✅ Monday first) with 2 slots a day.

⚠️ Corrected 2026-12-26: this section used to say that no write is accepted. Our func 0x10 test frames were malformed.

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

## What it means for the settings the project already has

- **Battery charge and discharge control are one setting.** ✅ The firmware keeps HR 179 b9 and b10 equal: changing either one changes both. Two selects can't differ.
  pylxpweb read the same rule in the code.
- **HR 110 b14 looks mislabelled.** The project calls it Absolute Zero Export. 📖 Here it switches the scheduled off-grid windows, and 🟡 EG4's portal calls it
  Green or Off-Grid Mode, confirmed on an 18kPV by a recorded setting change.
- **Some registers in the YAML aren't served and read 0:** HR 138-143, 145-151, 161-168 and 178; IR 85-95, 186, 187, 190-192, 195, 196 and 205.
  The project already hides many of them. Some may only be there to join read blocks.

## Limits

- **Power limits follow the rating code** (HR 0 b5-7 plus HR 1 b8, [docs/67](67-firmware-family-rating-codes.md)), and only after the boot routine `sub_08027f04` runs.
  Our first sweep skipped that, so HR 66 was refused. ✅ With code 6, 8 or 10 and the routine run, HR 66, 74 and 82 each accept 0-120 (12.0 kW) and
  refuse 121 and up. HR 101 and 102 accept up to 4000, the highest value tried, at those codes. A real FlexBOSS21 on FAAB-2727 reads code 8 (HR 0 and HR 1 over Modbus, 2026-12-26), as docs/67 inferred. The 12.0 kW limit itself was only seen in emulation.
- **HR 226 b10-12 are still dropped** at codes 6, 8 and 10 ✅, though b10 (🟡 GridBOSS enable) surely works on a unit with a GridBOSS.
- **Write ranges** come from about 100 sample values each, so an edge can be off by a little.
- **A name is not a trace.** Compare each value with the EG4 portal before writing it.
- **"No use found" is a static search** for direct addressing. Code that goes through a pointer would be missed.

## Next

1. On the real unit, read HR 206-274, 336 and IR 175, 210, 232 and compare them with the portal. Reading is safe.
2. Trace HR 233 b1 (battery backup) and the 🟡 bits of HR 226 and 233.
3. Check the weekly forced discharge and peak shaving tables on a real unit. That needs a dongle-frame read, as plain Modbus reads them as 0.
4. Compare the DSP images with `fAAB-xx1C`.

## IR 6 "Internal Fault": two packed bytes, mostly not a fault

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

Not checked against a real unit.

## IR 67 reads 5, and the over-current count is IR 151

[docs/68](68-ocp-trip-counter.md) has the full account, by firmware version: from FAAB-26xx on, IR 67 is a battery temperature that reads a constant 5 with most
lithium brands, and the over-current trip count moved to IR 151. Our own trace of this image agrees. Two things to add:

- **The LCD** 📖: the routine that fills the screen buffer copies `0x2000eb30` (IR 151) and `0x2000eb32` (IR 14) to its words `0x80` and `0x81`, which are VP `5080` and
  `5081`. In EG4's FlexBOSS screen files (LCD V25, [public download](https://eg4electronics.com/wp-content/uploads/2026/04/FlexBOSS-Screen-Kit-LCD-Firmware.zip), sha256
  `06ed0901…`) Data › Other (page 16) prints them side by side in the row `OCP/Grid OnOff Cnt`. The routine doesn't read either IR 67 word.
- **A real unit:** one FlexBOSS21 on FAAB-2727 reads a constant 5 in IR 67 and 16 in IR 151. The 16 hasn't been compared with the LCD row.

## The screen's Data › Other page, by register

Labels from the FlexBOSS LCD V25 page image, slots from its `14ShowFile.bin`, sources from the ARM's screen-buffer routine 📖, register bytes ✅.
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

## Reproduce

    LXP_FACTORY_IMAGE=reference/FAAB-27xx_20260330_App.bin python3 tools/reg_ram_trace.py hr 200 256

The write, weekly-table and gating checks used throwaway scripts that aren't in the repo.
