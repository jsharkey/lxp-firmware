# GridBOSS: smart ports

> **Dongle Modbus** (GridBOSS only). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): GridBOSS HR 225, 228, 234-241, 246-253, 262-269, 321, 2004, 2013-2020, 2025-2032, 2041-2048, 2099-2104.

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 131 | SmartPortMode_input | Smart port modes (read-only copy) | The same byte as HR 20, served as an input register. | black-box test |

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 20 b0-1 | SmartPort1Mode | Smart port 1 mode | What smart port 1 is used for. Changing it switches off the port's enable. 0 = unused; 1 = smart load; 2 = AC couple. No code handles a 3, though a write takes it. | firmware trace |
| HR 20 b2-3 | SmartPort2Mode | Smart port 2 mode | As SmartPort1Mode, for smart port 2. 0 = unused; 1 = smart load; 2 = AC couple. | firmware trace |
| HR 20 b4-5 | SmartPort3Mode | Smart port 3 mode | As SmartPort1Mode, for smart port 3. 0 = unused; 1 = smart load; 2 = AC couple. | firmware trace |
| HR 20 b6-7 | SmartPort4Mode | Smart port 4 mode | As SmartPort1Mode, for smart port 4. 0 = unused; 1 = smart load; 2 = AC couple. | firmware trace |
| HR 224 b0 | GenSOCVoltEnable | Generator start by SOC or voltage | Lets battery SOC or voltage start and stop the generator, using the thresholds in HR 194-197. | firmware trace |
| HR 225 | GenRemoteStart | Generator remote start | Write 1 to start the generator, 0 to stop it. Goes back to 0 by itself after the time in HR 228. A command, not a stored setting. Keeps the low byte of a larger value. | firmware trace |
| HR 226 | GenWarmUpTime | Generator warm-up time | How long the generator's output must be good before the generator relay closes. | firmware trace |
| HR 227 | GenCoolDownTime | Generator cool-down time | How long the generator keeps running after the stop condition. | firmware trace |
| HR 228 | GenRemoteOffTime | Generator remote auto turn-off time | Run time after which a remote start (HR 225) ends by itself. On App 0x11 and 0x13 a time over 21 min never ends. | firmware trace |
| HR 229 b0-3 | SmartLoadEnable | Smart load enable (ports 1-4) | One bit per port. Only a port in smart-load mode keeps its bit. An enable for the wrong port mode is acknowledged and dropped. | firmware trace |
| HR 229 b4-7 | SmartLoadGridAlwaysOn | Smart load on whenever grid is present (ports 1-4) | One bit per port. Keeps the port on while the grid is connected, whatever the SOC, voltage, PV or time. | firmware trace |
| HR 229 b8-11 | ACCoupleEnable | AC couple enable (ports 1-4) | One bit per port. Only a port in AC-couple mode keeps its bit. An enable for the wrong port mode is acknowledged and dropped. | firmware trace |
| HR 229 b12-15 | SheddingEnable | Smart load shedding mode (ports 1-4) | One bit per port. Also uses PV power (HR 254-257) to switch the port. | firmware trace |
| HR 230-233 b0-7 | SmartLoadStartSOC | Smart load start SOC | The smart load goes on at or above this SOC, when it goes by SOC. One per smart port, 1-4 in order. At least 5 above the end SOC, in the same register. | firmware trace |
| HR 230-233 b8-15 | SmartLoadEndSOC | Smart load end SOC | The smart load goes off below this SOC, when it goes by SOC. At least 5 below the start SOC. At exactly the end value the port goes off. | firmware trace |
| HR 234, 236, 238, 240 | SmartLoadStartVolt | Smart load start voltage | The smart load goes on at or above this battery voltage, when it goes by voltage. One per smart port, 1-4 in order. Write first the half that widens the gap. | firmware trace |
| HR 235, 237, 239, 241 | SmartLoadEndVolt | Smart load end voltage | The smart load goes off below this battery voltage, when it goes by voltage. At exactly the end value the port goes off. | firmware trace |
| HR 242-245 b0-7 | ACCoupleStartSOC | AC couple start SOC | AC coupling goes on at or below this SOC, when it goes by SOC. One per smart port, 1-4 in order. At least 5 below the end SOC, in the same register. | firmware trace |
| HR 242-245 b8-15 | ACCoupleEndSOC | AC couple end SOC | AC coupling goes off at or above this SOC, when it goes by SOC. At least 5 above the start SOC. An end above 100 is accepted but never reached. | firmware trace |
| HR 246, 248, 250, 252 | ACCoupleStartVolt | AC couple start voltage | AC coupling goes on at or below this battery voltage, when it goes by voltage. One per smart port, 1-4 in order. | firmware trace |
| HR 247, 249, 251, 253 | ACCoupleEndVolt | AC couple end voltage | AC coupling goes off at or above this battery voltage, when it goes by voltage. | firmware trace |
| HR 254-257 | SheddingStartPVPower | Shedding start PV power (ports 1-4) | PV power from which the shedding thresholds below replace the normal smart-load ones. Keeps the low byte of a larger value. | firmware trace |
| HR 258-261 b0-7 | SheddingStartSOC | Shedding start SOC (ports 1-4) | As the smart load start SOC, used while PV is at or above HR 254-257. At least 5 above the end SOC, in the same register. | firmware trace |
| HR 258-261 b8-15 | SheddingEndSOC | Shedding end SOC (ports 1-4) | As the smart load end SOC, used while PV is at or above HR 254-257. | firmware trace |
| HR 262, 264, 266, 268 | SheddingStartVolt | Shedding start voltage (ports 1-4) | As the smart load start voltage, used while PV is at or above HR 254-257. | firmware trace |
| HR 263, 265, 267, 269 | SheddingEndVolt | Shedding end voltage (ports 1-4) | As the smart load end voltage, used while PV is at or above HR 254-257. | firmware trace |
| HR 270, 276, 282, 288 b0-7 | SmartLoadT1StartHour | Smart load window 1 start, hour (ports 1-4) | The hour that time window 1 starts, for smart ports 1-4 in order. The start is included and the end isn't. 00:00 to 00:00 is never active. | firmware trace |
| HR 270, 276, 282, 288 b8-15 | SmartLoadT1StartMinute | Smart load window 1 start, minute (ports 1-4) | The minute that time window 1 starts, for smart ports 1-4 in order. | firmware trace |
| HR 271, 277, 283, 289 b0-7 | SmartLoadT1EndHour | Smart load window 1 end, hour (ports 1-4) | The hour that time window 1 ends, for smart ports 1-4 in order. | firmware trace |
| HR 271, 277, 283, 289 b8-15 | SmartLoadT1EndMinute | Smart load window 1 end, minute (ports 1-4) | The minute that time window 1 ends, for smart ports 1-4 in order. | firmware trace |
| HR 272, 278, 284, 290 b0-7 | SmartLoadT2StartHour | Smart load window 2 start, hour (ports 1-4) | The hour that time window 2 starts, for smart ports 1-4 in order. | firmware trace |
| HR 272, 278, 284, 290 b8-15 | SmartLoadT2StartMinute | Smart load window 2 start, minute (ports 1-4) | The minute that time window 2 starts, for smart ports 1-4 in order. | firmware trace |
| HR 273, 279, 285, 291 b0-7 | SmartLoadT2EndHour | Smart load window 2 end, hour (ports 1-4) | The hour that time window 2 ends, for smart ports 1-4 in order. | firmware trace |
| HR 273, 279, 285, 291 b8-15 | SmartLoadT2EndMinute | Smart load window 2 end, minute (ports 1-4) | The minute that time window 2 ends, for smart ports 1-4 in order. | firmware trace |
| HR 274, 280, 286, 292 b0-7 | SmartLoadT3StartHour | Smart load window 3 start, hour (ports 1-4) | The hour that time window 3 starts, for smart ports 1-4 in order. | firmware trace |
| HR 274, 280, 286, 292 b8-15 | SmartLoadT3StartMinute | Smart load window 3 start, minute (ports 1-4) | The minute that time window 3 starts, for smart ports 1-4 in order. | firmware trace |
| HR 275, 281, 287, 293 b0-7 | SmartLoadT3EndHour | Smart load window 3 end, hour (ports 1-4) | The hour that time window 3 ends, for smart ports 1-4 in order. | firmware trace |
| HR 275, 281, 287, 293 b8-15 | SmartLoadT3EndMinute | Smart load window 3 end, minute (ports 1-4) | The minute that time window 3 ends, for smart ports 1-4 in order. | firmware trace |
| HR 294, 300, 306, 312 b0-7 | ACCoupleT1StartHour | AC couple window 1 start, hour (ports 1-4) | The hour that time window 1 starts, for smart ports 1-4 in order. The start is included and the end isn't. 00:00 to 00:00 is never active. | firmware trace |
| HR 294, 300, 306, 312 b8-15 | ACCoupleT1StartMinute | AC couple window 1 start, minute (ports 1-4) | The minute that time window 1 starts, for smart ports 1-4 in order. | firmware trace |
| HR 295, 301, 307, 313 b0-7 | ACCoupleT1EndHour | AC couple window 1 end, hour (ports 1-4) | The hour that time window 1 ends, for smart ports 1-4 in order. | firmware trace |
| HR 295, 301, 307, 313 b8-15 | ACCoupleT1EndMinute | AC couple window 1 end, minute (ports 1-4) | The minute that time window 1 ends, for smart ports 1-4 in order. | firmware trace |
| HR 296, 302, 308, 314 b0-7 | ACCoupleT2StartHour | AC couple window 2 start, hour (ports 1-4) | The hour that time window 2 starts, for smart ports 1-4 in order. | firmware trace |
| HR 296, 302, 308, 314 b8-15 | ACCoupleT2StartMinute | AC couple window 2 start, minute (ports 1-4) | The minute that time window 2 starts, for smart ports 1-4 in order. | firmware trace |
| HR 297, 303, 309, 315 b0-7 | ACCoupleT2EndHour | AC couple window 2 end, hour (ports 1-4) | The hour that time window 2 ends, for smart ports 1-4 in order. | firmware trace |
| HR 297, 303, 309, 315 b8-15 | ACCoupleT2EndMinute | AC couple window 2 end, minute (ports 1-4) | The minute that time window 2 ends, for smart ports 1-4 in order. | firmware trace |
| HR 298, 304, 310, 316 b0-7 | ACCoupleT3StartHour | AC couple window 3 start, hour (ports 1-4) | The hour that time window 3 starts, for smart ports 1-4 in order. | firmware trace |
| HR 298, 304, 310, 316 b8-15 | ACCoupleT3StartMinute | AC couple window 3 start, minute (ports 1-4) | The minute that time window 3 starts, for smart ports 1-4 in order. | firmware trace |
| HR 299, 305, 311, 317 b0-7 | ACCoupleT3EndHour | AC couple window 3 end, hour (ports 1-4) | The hour that time window 3 ends, for smart ports 1-4 in order. | firmware trace |
| HR 299, 305, 311, 317 b8-15 | ACCoupleT3EndMinute | AC couple window 3 end, minute (ports 1-4) | The minute that time window 3 ends, for smart ports 1-4 in order. | firmware trace |
| HR 318 | GridFrequency | Nominal grid frequency | The firmware overwrites it when it detects or receives another value. 0 = 50 Hz; 1 = 60 Hz. | firmware trace |
| HR 319 | LeftoverWord319 | Leftover word 319 | Stored and served; no reader found. The name is ours. | black-box test |
| HR 320 | RestartRequest | Save and restart (command) | Writing 1 saves the energy counters and then restarts the unit, like HR 11 bit 7. Nothing is cleared. Changing some settings raises it too. | firmware trace |
| HR 321 | BusbarRating | Busbar current rating | The busbar's rated current. The protection acts when the measured current goes over 80 % of it. On App 0x11 and 0x13 the unit is 0.1 A, not A. 0x14 still has the default 8000, so its protection never trips. The update to 0x16 sets it to 240 A once, whatever was set before: write your value down and set it again. | firmware trace |
| HR 322 | PendingSaveMask | Settings waiting to be saved | Bits set when a setting changes and still has to be written to storage. Writes are acknowledged and ignored. | firmware trace |
| HR 2002 | SmartPortMode_alias | Smart port modes (second address) | The same byte as HR 20, read and write. | black-box test |
| HR 2003-2097 | SmartPort_alias | Smart port settings (second address) | The same settings as HR 224-319: HR 2003 + n is HR 224 + n. HR 2032 checks its limit against HR 252 the wrong way round, so write HR 253 instead. Ranges and defaults as at the first address, HR 224-318. EG4 Connect uses these addresses, so each counts as high where the first one does. | black-box test |
| HR 2098 | SmartPort_alias | Smart port settings (second address) | The same settings as HR 224-319: HR 2003 + n is HR 224 + n. HR 2032 checks its limit against HR 252 the wrong way round, so write HR 253 instead. | black-box test |
| HR 2099 | BusbarRating_alias | Second address of HR 321 | Same word as HR 321. | black-box test |
| HR 2100 | RestartRequest_alias | Second address of HR 320 | Same byte as HR 320. | black-box test |
| HR 2101 b0 | BusbarProtectionEn | Busbar (NEC) protection enable | Turns on the 80 % busbar check against HR 321. Cleared while HR 2102 bit 0 is set. Checks inverter current plus export minus import, per leg, against 80 % of HR 321. For a unit at the main panel. Forced off while HR 2102 bit 0 is 1. Before App 0x14 the protection always works, and this bit only picks what it measures. | firmware trace |
| HR 2101 b1-4 | SmartLoadBySOCVolt | Smart load based on SOC/Volt (ports 1-4) | One bit per port. The port follows its start and end SOC or voltage and ignores the time windows. | firmware trace |
| HR 2101 b5-8 | SmartLoadByTimeAndSOCVolt | Smart load based on Time + SOC/Volt (ports 1-4) | One bit per port. The port is on only inside a time window and while SOC or voltage is above the end value. No effect before App 0x14. | firmware trace |
| HR 2102 b0 | InverterCommBypass | Run without inverter data | Hides warning W000, bypasses the generator SOC and voltage control, fixes AC couple to on with grid and off without, and forces the busbar protection off. ⚠️ EG4 Connect offers it as the installation location, 1 = main panel, but that isn't what it does: 1 turns the busbar protection (HR 2101 bit 0) off and starts the generator without inverter data. | firmware trace |
| HR 2102 b1 | GridWarningOff | Hide grid warnings | Hides the grid warnings W016, W017 and W018. No effect before IAAB-14. | firmware trace |
| HR 2103 | ShedPriority | Smart-load shedding order | Four bits per port, port 1 lowest. Bits 0-1 are the rank: 0 highest priority, 1 high, 2 low, 3 lowest, and the lowest priority is shed first. Bit 2 marks a port to shed only after the unmarked ones. The default is 0x3210. The ranks must all differ. Needs App 0x14. | firmware trace |
| HR 2104 | ShedPowerLimit | Smart-load total power limit | When the smart loads together draw more than this, ports are switched off one at a time. Needs App 0x14. | firmware trace |
| HR 2105 | LastSave_YearMonth | Last save: year, month | Packed like HR 12: year low, month high. Needs App 0x14. | firmware trace |
| HR 2106 | LastSave_DayHour | Last save: day, hour | Packed like HR 13: day low, hour high. Needs App 0x14. | firmware trace |
| HR 2107 | LastSave_MinuteSecond | Last save: minute, second | Packed like HR 14: minute low, second high. Needs App 0x14. | firmware trace |
| HR 2000-2001 | — | unnamed | Not assessed. | firmware trace |

<!-- End of the generated part. -->

### HR 224-322 — smart ports, generator timing, busbar rating

Where a row lists four registers or four bits, they are smart ports 1, 2, 3, 4 in that order.

## Behavior

### HR 20 — SmartPortMode

⚠️ **On an inverter HR 20 is the PV input mode** ([pv](pv.md)), and IR 131 is an EPS apparent power
([off-grid-output](off-grid-output.md)). Check the device type before you read or write either. HR 2002 is the same
setting at a number with no other known meaning.

- **One byte, two bits per port**, port 1 lowest: `mode = (HR20 >> (2 * (port - 1))) & 3`.

  | value | mode | power it counts | enable bit it needs |
  |---|---|---|---|
  | 0 | unused | none | none |
  | 1 | smart load | positive (out to the load) | [HR 229](#hr-224-322--smart-ports-generator-timing-busbar-rating) bit `port - 1` |
  | 2 | AC couple | negative (in from the inverter) | HR 229 bit `port + 7` |
  | 3 | not offered; no code handles it | none | none |
- **To change one port,** read HR 20, replace that port's two bits and write the whole byte back.
- ⚠️ **Set the mode first, then the enable.** A write to HR 20 clears any HR 229 enable bit that doesn't fit the new mode and
  never sets one. Switching to AC couple and back leaves the port disabled. An HR 229 write for the wrong mode is
  accepted, but the bit stays 0 ([docs/31 Q38](../../../31-factory-quirks.md#q38--gridboss-hr-229-accepts-a-port-enable-it-then-drops)).

### HR 224-322 — smart ports, generator timing, busbar rating

⚠️ **On an inverter these numbers mean something else:** HR 224-255 are charge limits, generator cool-down and fans
([diagnostics](diagnostics.md)). Check the device type before you read or write any of them. HR 2003-2100 are the same
settings at numbers with no other known meaning.

Each port's mode is in [HR 20](#hr-20--smartportmode). Set it first.

**Finding a port's register** (port 1-4, window 1-3):

| setting | register |
|---|---|
| smart load SOC pair | `229 + port` |
| smart load start / end voltage | `232 + 2*port` / `233 + 2*port` |
| AC couple SOC pair | `241 + port` |
| AC couple start / end voltage | `244 + 2*port` / `245 + 2*port` |
| shedding start PV power | `253 + port` |
| shedding SOC pair | `257 + port` |
| shedding start / end voltage | `260 + 2*port` / `261 + 2*port` |
| smart load window start / end | `262 + 6*port + 2*window` / `+ 1` |
| AC couple window start / end | `286 + 6*port + 2*window` / `+ 1` |

- **SOC or voltage** is one choice for all four ports, in HR 179: bit 10 picks voltage for smart load and shedding, bit 9 for AC
  couple and the generator. 0 is SOC.
- **Smart load:** on at or above start, off at or below end. The inverters differ: they stay on
  [at exactly the end value](ac-couple-smart-load.md#runtime-behaviour-of-the-smart-load--ac-couple-thresholds-12000xp-dynamic).
- **AC couple:** on at or below start, off at or above end.
- ⚠️ **Time windows default to 00:00-00:00, which is never active.** An enabled AC-couple port does nothing until a window is set. A
  smart-load port does the same unless HR 2101 is changed ([below](#hr-2101-and-hr-2102)). For all day, use 00:00 to 23:59.
- **Windows** include their start and exclude their end, so 10:15-11:30 ends at 11:30. An end before the start runs past midnight.
  Any one of the three windows is enough.
- **Shedding** (HR 229 bits 12-15): at or above the port's PV power, the shedding pair decides. Below it, the normal smart-load
  pair does.
- **After turning off, a smart load stays off** for 15 000 control passes, about 5 minutes if a pass is 20 ms (inferred).
- **Generator sequence:** start, then warm-up (HR 226) with good output, then the relay closes. Stop, then cool-down (HR 227), then
  the generator is released.
- ⚠️ **HR 320 restarts the unit.** So do some other writes: any accepted one to [HR 203](grid.md#gridboss), and a change of bits 5-6 of [HR 110](function-switches.md#gridboss).
- **HR 319, 320 and 322 aren't settings to publish.** Leave them alone.

### HR 2000-2001 and 2101-2107 — smart-load basis, load shedding, options

The rest of this block, HR 2002-2100, repeats lower registers: [HR 20](#hr-20--smartportmode) and [HR 224-321](#hr-224-322--smart-ports-generator-timing-busbar-rating).

⚠️ **HR 2103-2107 need IAAB-14 or later.** Older versions read them as 0 and acknowledge writes without storing them. IAAB-11 does the same with HR 2102.

⚠️ **HR 2101-2107 can't be read in standard Modbus**, without the serial number: the reply holds what the last reply left behind, and no error. Read them with the dongle's framing. Never change a bit of HR 2101 from a standard read ([docs/31 Q80](../../../31-factory-quirks.md)).

⚠️ **HR 2101 changed at IAAB-14.** Before it, the busbar protection always works, and bit 0 only picks what it measures. Bits 5-8 were stored but had no effect.

- **HR 2000 and 2001** read 0 and refuse every write, and nothing in the firmware reads them.
- **Smart load based on (HR 2101).** The manual's choices are two bits per port. For port 1, with start 80 and end 40:

  | choice | bit 1 | bit 5 | inside a window | outside |
  |---|---|---|---|---|
  | Time (default) | 0 | 0 | grid up: on. Grid down: on only above 40 | off |
  | SOC/Volt | 1 | 0 | on at 80, off at 40 | the same |
  | Time + SOC/Volt | 0 | 1 | on only above 40, start ignored | off |
  | not in the manual | 1 | 1 | on only above 40, start ignored | the same |
- **Only SOC/Volt uses the start value.** The manual's example for Time + SOC (v2.0.8 p.51) sets an end SOC and no start, which fits.
- **Coming back on after an end-value stop needs a margin** where start is ignored: end + 5 %, or end + 2.0 V. The first turn-on after a restart needs no margin.
- **`Empty` in the manual's list** has no code of its own. It is likely the cloud's blank for "not read yet" (guess).
- **Separate-panel mode (HR 2102 bit 0)** drops the battery test: a port based on time is on through the whole window.
- **Load shedding (HR 2103, 2104)** isn't a setting in the manual, which mentions it only as warning W003. From IAAB-14 on:
  - it adds up both legs of every smart-load port that is on;
  - over the limit, it switches one port off after 15 000 passes at 50 Hz or 18 750 at 60 Hz, then counts again;
  - back under the limit, it brings ports back one at a time after the same delay, last one shed first;
  - while any port is held off, warning bit 3 is set (IR 124, value 8).
- **The default limit is 80.0 kW**, so shedding is off in practice until someone lowers it. The default order sheds port 4 first and port 1 last.
- ⚠️ **It can cycle.** Shedding a port lowers the total, so the port returns after the delay and may trip again.
- **HR 2103 examples:** `0x3210` is the default. `0x7210` protects port 4, so ports 3, 2 and 1 go first.

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| IR 131 | SmartPortMode_input | bits | 1 | 0 | no | high | read-only |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 20 b0-1 | SmartPort1Mode | enum | 1 | 0 | no | high | manual 0-2; Modbus 0-3; Monitor Center 0-2; EG4 Connect 0-2 (0) |
| HR 20 b2-3 | SmartPort2Mode | enum | 1 | 0 | no | high | manual 0-2; Modbus 0-3; Monitor Center 0-2; EG4 Connect 0-2 (0) |
| HR 20 b4-5 | SmartPort3Mode | enum | 1 | 0 | no | high | manual 0-2; Modbus 0-3; Monitor Center 0-2; EG4 Connect 0-2 (0) |
| HR 20 b6-7 | SmartPort4Mode | enum | 1 | 0 | no | high | manual 0-2; Modbus 0-3; Monitor Center 0-2; EG4 Connect 0-2 (0) |
| HR 224 b0 | GenSOCVoltEnable | bool | 1 | 0 | no | high | Modbus 0-1 (0) |
| HR 225 | GenRemoteStart | bool | 1 | 0 | no | high | Modbus 0-1 (0) |
| HR 226 | GenWarmUpTime | s | 1 | 0 | no | high | Modbus 30-600; Monitor Center 30-600; EG4 Connect 30-600 (120) |
| HR 227 | GenCoolDownTime | s | 1 | 0 | no | high | Modbus 30-600; EG4 Connect 30-600 (120) |
| HR 228 | GenRemoteOffTime | min | 1 | 0 | no | high | Modbus 5-30; Monitor Center 5-20; EG4 Connect 5-30 (20) |
| HR 229 b0-3 | SmartLoadEnable | bits | 1 | 0 | no | high | Modbus 0-15 (0) |
| HR 229 b4-7 | SmartLoadGridAlwaysOn | bits | 1 | 0 | no | high | Modbus 0-15 (0) |
| HR 229 b8-11 | ACCoupleEnable | bits | 1 | 0 | no | high | Modbus 0-15 (0) |
| HR 229 b12-15 | SheddingEnable | bits | 1 | 0 | no | high | Modbus 0-15 (0) |
| HR 230-233 b0-7 | SmartLoadStartSOC | % | 1 | 0 | no | high | Modbus 5-100; Monitor Center 0-100; EG4 Connect 0-100 (90) |
| HR 230-233 b8-15 | SmartLoadEndSOC | % | 1 | 0 | no | high | Modbus 0-95; Monitor Center 0-100; EG4 Connect 0-100 (60) |
| HR 234, 236, 238, 240 | SmartLoadStartVolt | V | 0.1 | 1 | no | high | Modbus 420-590; follows HR 235, HR 237, HR 239, HR 241; Monitor Center 400-590; EG4 Connect 400-590 (540) |
| HR 235, 237, 239, 241 | SmartLoadEndVolt | V | 0.1 | 1 | no | high | Modbus 400-570; follows HR 234, HR 236, HR 238, HR 240; Monitor Center 400-590; EG4 Connect 400-590 (480) |
| HR 242-245 b0-7 | ACCoupleStartSOC | % | 1 | 0 | no | high | Modbus 0-250; Monitor Center 0-100; EG4 Connect 0-100 (50) |
| HR 242-245 b8-15 | ACCoupleEndSOC | % | 1 | 0 | no | high | Modbus 5-255; Monitor Center 0-100; EG4 Connect 0-100 (90) |
| HR 246, 248, 250, 252 | ACCoupleStartVolt | V | 0.1 | 1 | no | high | Modbus 400-570; follows HR 247, HR 249, HR 251, HR 253; Monitor Center 400-520; EG4 Connect 400-520 (500) |
| HR 247, 249, 251, 253 | ACCoupleEndVolt | V | 0.1 | 1 | no | high | Modbus 420-590; follows HR 246, HR 248, HR 250, HR 252; Monitor Center 480-590; EG4 Connect 480-590 (540) |
| HR 254-257 | SheddingStartPVPower | kW | 0.1 | 1 | no | high | Modbus 0-255; Monitor Center 0-255; EG4 Connect 0-255 (0) |
| HR 258-261 b0-7 | SheddingStartSOC | % | 1 | 0 | no | high | Modbus 5-100; Monitor Center 0-100; EG4 Connect 0-100 (90) |
| HR 258-261 b8-15 | SheddingEndSOC | % | 1 | 0 | no | high | Modbus 0-95; Monitor Center 0-100; EG4 Connect 0-100 (60) |
| HR 262, 264, 266, 268 | SheddingStartVolt | V | 0.1 | 1 | no | high | Modbus 420-590; follows HR 263, HR 265, HR 267, HR 269; Monitor Center 400-520; EG4 Connect 400-520 (540) |
| HR 263, 265, 267, 269 | SheddingEndVolt | V | 0.1 | 1 | no | high | Modbus 400-570; follows HR 262, HR 264, HR 266, HR 268; Monitor Center 480-590; EG4 Connect 480-590 (480) |
| HR 270, 276, 282, 288 b0-7 | SmartLoadT1StartHour | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 270, 276, 282, 288 b8-15 | SmartLoadT1StartMinute | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 271, 277, 283, 289 b0-7 | SmartLoadT1EndHour | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 271, 277, 283, 289 b8-15 | SmartLoadT1EndMinute | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 272, 278, 284, 290 b0-7 | SmartLoadT2StartHour | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 272, 278, 284, 290 b8-15 | SmartLoadT2StartMinute | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 273, 279, 285, 291 b0-7 | SmartLoadT2EndHour | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 273, 279, 285, 291 b8-15 | SmartLoadT2EndMinute | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 274, 280, 286, 292 b0-7 | SmartLoadT3StartHour | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 274, 280, 286, 292 b8-15 | SmartLoadT3StartMinute | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 275, 281, 287, 293 b0-7 | SmartLoadT3EndHour | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 275, 281, 287, 293 b8-15 | SmartLoadT3EndMinute | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 294, 300, 306, 312 b0-7 | ACCoupleT1StartHour | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 294, 300, 306, 312 b8-15 | ACCoupleT1StartMinute | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 295, 301, 307, 313 b0-7 | ACCoupleT1EndHour | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 295, 301, 307, 313 b8-15 | ACCoupleT1EndMinute | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 296, 302, 308, 314 b0-7 | ACCoupleT2StartHour | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 296, 302, 308, 314 b8-15 | ACCoupleT2StartMinute | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 297, 303, 309, 315 b0-7 | ACCoupleT2EndHour | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 297, 303, 309, 315 b8-15 | ACCoupleT2EndMinute | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 298, 304, 310, 316 b0-7 | ACCoupleT3StartHour | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 298, 304, 310, 316 b8-15 | ACCoupleT3StartMinute | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 299, 305, 311, 317 b0-7 | ACCoupleT3EndHour | h | 1 | 0 | no | high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 299, 305, 311, 317 b8-15 | ACCoupleT3EndMinute | min | 1 | 0 | no | high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 318 | GridFrequency | enum | 1 | 0 | no | high | Modbus 0-1; EG4 Connect 0-1 (1) |
| HR 319 | LeftoverWord319 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 320 | RestartRequest | bool | 1 | 0 | no | low | Modbus 0-1 (0) |
| HR 321 | BusbarRating | A | 1 | 0 | no | high | Modbus 50-5000 (240) |
| HR 322 | PendingSaveMask | bits | 1 | 0 | no | low | any value; not stored (0) |
| HR 2002 | SmartPortMode_alias | bits | 1 | 0 | no | high | Modbus 0-255 (0) |
| HR 2003-2097 | SmartPort_alias | — | — | — | no | medium | — |
| HR 2098 | SmartPort_alias | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 2099 | BusbarRating_alias | A | 1 | 0 | no | high | Modbus 50-5000 (240) |
| HR 2100 | RestartRequest_alias | bool | 1 | 0 | no | low | Modbus 0-1 |
| HR 2101 b0 | BusbarProtectionEn | bool | 1 | 0 | no | medium | Modbus 0-1 (0) |
| HR 2101 b1-4 | SmartLoadBySOCVolt | bits | 1 | 0 | no | high | Modbus 0-15 (0) |
| HR 2101 b5-8 | SmartLoadByTimeAndSOCVolt | bits | 1 | 0 | no | high | Modbus 0-15 (0) |
| HR 2102 b0 | InverterCommBypass | bool | 1 | 0 | no | low | Modbus 0-1; EG4 Connect 0-1 (0) |
| HR 2102 b1 | GridWarningOff | bool | 1 | 0 | no | low | Modbus 0-1 (0) |
| HR 2103 | ShedPriority | bits | 1 | 0 | no | high | (12816) |
| HR 2104 | ShedPowerLimit | kW | 0.1 | 1 | no | medium | Modbus 10-65535 (800) |
| HR 2105 | LastSave_YearMonth | — | — | — | no | low | any value; not stored (0) |
| HR 2106 | LastSave_DayHour | — | — | — | no | low | any value; not stored (0) |
| HR 2107 | LastSave_MinuteSecond | — | — | — | no | low | any value; not stored (0) |
| HR 2000-2001 | — | — | — | — | no | — | — |

<!-- End of the generated part. -->

### HR 20 — SmartPortMode

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **Served from:** byte `0x2000A59A` (settings struct `+0x1B2`), raw. IAAB-13: `0x20007062`, the same offset.
- **Writes:** 0-255 accepted, 256 and up refused. HR 2002 behaves the same.
- **Default:** 0, every port unused, set at `0x0801C768`. The manual gives the same default.
- **Side-effects:** the HR 229 clearing above, plus two bits set in the save mask
  ([HR 322](#how-the-firmware-uses-it-hr-224-322)).

#### Why these ratings

| field | basis |
|---|---|
| all | **high:** the firmware trace, plus the setting in the manual's own Monitor Center chapter ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12); [what was raised](#monitor-center)). Very high is out of reach without a screen or a vendor Modbus document |
| layout | proven: the firmware picks out bits 0-1, 2-3, 4-5 and 6-7 and treats them as four ports |
| values 0, 1, 2 | the manual lists the three modes in this order but gives no codes. The firmware agrees with 1 = smart load and 2 = AC couple by the direction of the power it counts (inferred: positive is out). The community map gives the same codes |
| port numbers | inferred: the firmware's ports 0-3 are taken as the printed 1-4. The community map says the same. Not checked against the terminals |

### HR 224-322 — smart ports, generator timing, busbar rating

#### Where each register lives

The port settings are one struct at `0x2000A5E8`, `+0x200` from HR 0's. Offsets below are from it, and are the same in IAAB-13.

| reg | offset | shape |
|---|---|---|
| HR 224 | `+0x36` | byte |
| HR 225 | `0x2000B7B4` | runtime byte |
| HR 226, 227, 228 | `+0x3A`, `+0x3C`, `+0x37` | words |
| HR 229 | `+0x1C`, `+0x1D` | low byte, high byte |
| HR 230-233, 234-241 | `+0x00` + 6 per port | start volt word, start SOC byte, end SOC byte, end volt word |
| HR 242-245, 246-253 | `+0x1E` + 6 per port | same order |
| HR 254-257 | `+0x18` + 1 per port | byte |
| HR 258-261, 262-269 | `+0x9E` + 6 per port | same order as the first pair |
| HR 270-293 | `+0x3E` + `0x18` per port | 6 × hour byte, minute byte |
| HR 294-317 | `+0x4A` + `0x18` per port | same |
| HR 318 | `+0x39` bit 0 | bit |
| HR 319 | `0x2000A4DE` | word |
| HR 320 | `0x2000B7A5` | runtime byte |
| HR 321 | `+0xB6` | word |
| HR 322 | `0x2000B70E` | runtime word |

- **Defaults** are set by `0x0801C7C8` and were read by running it in the emulator. An emulated cold boot without it serves zeros.

#### Writes and side-effects

- **Each pair is checked against its partner.** Start and end must stay 5 % or 2.0 V apart. A SOC pair is one register, so write both
  bytes together. For a voltage pair, write first the half that widens the gap.
- ⚠️ **From all zeros, only one half of each voltage pair can be written first:** the start for smart load and shedding, the end for
  AC couple. The other half is refused until then.
- ⚠️ **AC couple SOC has no 100 % limit.** Start 100 with end 105 is accepted, up to end 255. An end above 100 can never be reached,
  so SOC never turns the port off. The smart load and shedding pairs stop at 100.
- ⚠️ **HR 321 (and HR 2099) changed its unit at IAAB-14.** The same busbar currents were run through each version's check:

  | version | unit | accepted | default | 200 A is written as |
  |---|---|---|---|---|
  | IAAB-11, IAAB-13 | 0.1 A | 0-8000 | 8000 (800 A) | 2000 |
  | IAAB-14 | 1 A | 50-65535 | 8000 (8000 A) | 200 |
  | IAAB-16 | 1 A | 50-5000 | 240 | 200 |

  On IAAB-14 the default is so high that the protection never trips until someone lowers it.
- **The voltage pairs HR 234-241, 246-253 and 262-269** must be 40.0-59.0 V from IAAB-13 on. IAAB-11 only checks their order.
- **HR 254-257 and HR 225 keep the low byte** of whatever is written, so 256 stores 0.
- **HR 229:** an enable for the wrong mode is acknowledged and dropped
  ([docs/31 Q38](../../../31-factory-quirks.md#q38--gridboss-hr-229-accepts-a-port-enable-it-then-drops)). Bits 4-7 and 12-15 are stored in any mode.
- **HR 2032**, the second address of HR 253, refuses every write
  ([docs/31 Q37](../../../31-factory-quirks.md#q37--gridboss-hr-2032-refuses-every-write)).

#### Why these ratings (HR 224-322)

**High** is the ceiling: there is no screen to trace and no vendor Modbus document. Manual pages are v2.0.8's; its §10.1 is the Monitor Center chapter ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)).

| field | basis |
|---|---|
| HR 224, 226, 228 | **high:** §10.1 names them, and the code does what it says |
| HR 225 | **high:** §10.1 names it; the auto-off timer that clears it is HR 228 |
| HR 227 | **high:** EG4 Connect (GridBOSS) has "Generator Cool-Down Time" here, 30-600 s, the same limits as a write. Also the code counts it after the stop. The GridBOSS manual (p.32) says that a cool-down time can be configured but lists no setting for it, and the site's GridBOSS page hasn't one either |
| HR 229-317 | **high:** §10.1 (pp.61-64) names each setting, and the two controllers were run through every one of them, on all four ports |
| HR 318 | **high:** EG4 Connect (GridBOSS) has "Grid Frequency" here, with the same two options. Not in the manual. The meaning is firmware-proven: the write path stores 60 for 1 and 50 for 0 |
| HR 319 | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). The cloud calls it `npe_relay_en` |
| HR 320 | **low:** run in emulation ([below](#hr-320-is-a-restart)), but no document names the register |
| HR 321 | **high:** EG4 Connect (GridBOSS) has "NEC 120% Busbar Current Limit" at its second address, HR 2099. Also the manual's NEC error trips above 80 % of the busbar setting, which is the comparison in the code. The manual's Monitor Center chapter and the site's GridBOSS page don't have the setting; the Monitor Center Overview does (p.30), as background only |
| HR 322 | **low:** firmware only |

### HR 2000-2001 and 2101-2107 — smart-load basis, load shedding, options

#### Where each register lives (HR 2000-2001 and 2101-2107)

| reg | IAAB-16 |
|---|---|
| HR 2000, 2001 | `0x2000A6A0`, `0x2000A6A2` |
| HR 2101, 2102 | `0x2000A6A4`, `0x2000A6A6` |
| HR 2103, 2104 | `0x2000A6A8`, `0x2000A6AA` |
| HR 2105-2107 | `0x2000A6AC`, `0x2000A6AE`, `0x2000A6B0` |

#### Why these ratings (HR 2000-2001 and 2101-2107)

| field | basis |
|---|---|
| BusbarProtectionEn | **medium:** gates the check behind the manual's error E003 |
| SmartLoadBySOCVolt, SmartLoadByTimeAndSOCVolt | **high:** the controller was run with all four bit pairs, in and out of the window, with and without grid. The manual's Monitor Center chapter (v2.0.8 §10.1) lists `Smart load based on` with `Time`, `SOC/Volt` and `Time + SOC/Volt` ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)) |
| ShedPowerLimit | **medium:** run in emulation on IAAB-16, and manual v2.0.8 §12.3 describes W003 as going over the configured load-shedding power limit. The unit is firmware-proven |
| ShedPriority | **high:** run in emulation on IAAB-16 with a clear result, and the site's GridBOSS page has `Smart Load 1 Priority` to `4`, 0 `Highest` to 3 `Lowest`, the same four ranks per port ([docs/65](../../../65-monitor-center-working-mode.md#the-gridboss), [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). **Bit 2** is firmware only |
| HR 2102 | **low:** read from the code; bit 0's effect on W000 and on the smart loads was run. The cloud's name for bit 0 is a separate-panel mode, for bit 1 running without grid; cloud names aren't a rating signal. EG4 Connect calls bit 0 the installation location, 0 at the meter and 1 at the main panel, which we haven't tied to that effect |
| HR 2105-2107 | **low:** read from the code |
| HR 2000, 2001 | **—:** nothing reads them |

## Evidence

### HR 20 — SmartPortMode

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 20 SmartPort1Mode-SmartPort4Mode | GridBOSS manual v1.1.6 §8.1 (PDF pp.53-56) | `Smart Port Mode` | `Unused` \| `Smart Load` \| `AC Couple`, set for each of ports 1-4 from the Monitor Center; default `Unused` |
|  | community map (`pylxpweb` 0.9.40) | `BIT_MIDBOX_SP_MODE_1` … `_4` | two bits per port, port 1 lowest; 0 off, 1 smart load, 2 AC couple |
| HR 2002, IR 131 | others | — | silent |

#### Monitor Center

- **GridBOSS manual v2.0.8 §10.1** (p.61; v1.1.6 §8.1) has `Smart Port Mode`, with `Unused`, `Smart Load` and `AC Couple`, for each port. HR 20 and its two copies went from medium to high.
- The manual gives no codes. Those come from the firmware.

#### How the firmware uses it

A static scan finds 103 instructions that read or write the byte in IAAB-16 and 107 in IAAB-13. None of those readers compares
a port's value with 3.

| function | what it does with a port's mode |
|---|---|
| `0x0803A404` | loops over four ports: 1 calls `0x08033D60`, 2 calls `0x08034A74`, anything else clears the port's bits in `0x2000B524` |
| `0x08033D60` | the smart-load controller; reads the smart-load thresholds (from HR 230) |
| `0x08034A74` | the AC-couple controller; reads the AC-couple thresholds (from HR 242) |
| `0x08032214` | energy counters: mode 1 adds the port's power to one total, mode 2 to another |
| `0x080279C0` | relay timing, a branch each for modes 1 and 2 |
| `0x08038FB8` | sets a flag if any AC-couple port's GPIOE output is on (pins 8, 7, 15, 14 for ports 1-4) |

**Energy check (IAAB-16).** `0x08032214` was called with one port's L1 and L2 power seeded at +20000 or -20000 each, for every
port and mode:

| mode | +20000 | -20000 |
|---|---|---|
| 0, 3 | nothing | nothing |
| 1 | first total +40000 | nothing |
| 2 | nothing | second total +40000 |

#### HR 229, as far as HR 20 shows it

HR 229 itself is in [HR 224-322](#hr-224-322--smart-ports-generator-timing-busbar-rating). Bits 0-3 enable the smart loads of ports 1-4 and bits 8-11 the AC
couples. From a fresh boot, on both images:

| all ports in mode | HR 229 after writing `0x0F0F` |
|---|---|
| 0 or 3 | `0x0000` |
| 1 | `0x000F` |
| 2 | `0x0F00` |

#### Conflicts

- None. A capture from a real unit with different modes on its ports would settle the port numbering.

### HR 224-322 — smart ports, generator timing, busbar rating

#### Labels by source (HR 224-322)

Manual: GridBOSS manual v1.1.6, printed page numbers. Community map: `pylxpweb` 0.9.40, not a rating signal.

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 224 GenSOCVoltEnable | manual p.55 | `Generator SOC/Vbat Enable` | without it, only the remote switch controls the generator |
|  | community map | `MIDBOX_HOLD_GEN_VOLT_SOC_ENABLE` | — |
| HR 225 GenRemoteStart | manual p.55 | `Generator Remote Turn On/Off` | manual control of dry contact 1 |
|  | community map | `MIDBOX_HOLD_GEN_REMOTE_CTRL` | — |
| HR 226 GenWarmUpTime | manual p.55 | `Generator Warm Up Time(s)` | 30-600; the relay closes after it, and bad voltage restarts it |
|  | community map | `MIDBOX_HOLD_GEN_WARN_UP_TIME` | — |
| HR 227 GenCoolDownTime | manual p.26 | `cool-down time` | must complete before the relay opens and the generator stops |
|  | community map | `MIDBOX_HOLD_GEN_COOL_DOWN_TIME` | — |
| HR 228 GenRemoteOffTime | manual p.55 | `Generator Remote Auto Turn off time(m)` | 5-20; also usable to exercise the generator |
|  | community map | `MIDBOX_HOLD_GEN_REMOTE_TURN_OFF_TIME` | — |
| HR 229 | manual pp.52-54 | `Smart Load Enable`, `Smart Load Grid Always On`, `AC Couple Enable`, `Smart Load Use Shedding Mode` | set for each port |
|  | community map | `FUNC_SMART_LOAD_EN_n`, `FUNC_SMART_LOAD_GRID_ON_n`, `FUNC_AC_COUPLE_EN_n`, `FUNC_SHEDDING_MODE_EN_n` | — |
| HR 230-241 smart load | manual p.53 | `Smart Load Start & End SOC(%)`, `Smart Load Start Volt`, `Smart Load End Volt` | 0-100 %; start 48-59 V, end 40-52 V |
|  | community map | `MIDBOX_HOLD_SL_START_SOC_n` and the like | — |
| HR 242-253 AC couple | manual p.54 | `AC Couple Start & End SOC(%)`, `AC Couple Start Volt`, `AC Couple End Volt` | 0-100 %; 40-59 V; on below start, off above end |
|  | community map | `MIDBOX_HOLD_AC_START_SOC_n` and the like | — |
| HR 254-269 shedding | manual p.53 | `Smart Load Power Shedding Start PV Power(W)`, `… Start & End SOC`, `… Start Volt (V)`, `… End Volt (V)` | 0-25.2 kW, 0-100 %, 40-59 V |
|  | community map | `MIDBOX_HOLD_SL_START_PV_P_n`, `MIDBOX_HOLD_SL_PS_START_SOC_n` and the like | `PS` is power shedding, not peak shaving |
| HR 270-317 windows | manual pp.53-54 | `Smart Load Start Time` / `End Time`, `AC Couple Start Time` / `End Time` | three windows a port; any one is enough |
|  | community map | `HOLD_MIDBOX_SL_n_START_HOUR_k`, `HOLD_MIDBOX_AC_COUPLE_n_…` | — |
| HR 321 BusbarRating | manual, error E003 | `busbar current setting value` | trips when the load is over 80 % of it |
| HR 318, 319, 320, 322 | all | — | silent |

#### Monitor Center (HR 224-322)

- **GridBOSS manual v2.0.8 §10.1** (pp.61-65; the same labels in v1.1.6 §8.1) names HR 224-226, 228 and 229-317. All went from medium to high.
- **The site's GridBOSS page** raised HR 2103. The Monitor Center Overview's `Busbar PCS Rating(A)` (p.30) and `Generator Cool-Down Time` (p.24) fit HR 321, 2099 and 227, but are background only.
- **Not raised:** HR 2003-2098 stay medium as a block, because part of it is HR 319. HR 318 has no medium to raise.

#### Controller runs

IAAB-16, all four ports, with the defaults loaded, the inputs seeded and the controller called once per step. Every port gave the same result.

| test | settings | result |
|---|---|---|
| smart load, SOC swept 0-100-0 | start 80, end 40 | on at 80, off at 40 |
| smart load, voltage swept 40.0-59.9-40.0 V | start 55.0, end 47.0 | on at 55.0, off at 47.0 |
| smart load, all 1440 minutes, each window alone | 10:15-11:30 | on at 10:15, off at 11:30 |
| grid always on | outside every window | on with grid, off without |
| shedding, PV swept 0-3000 W at SOC 80 | 1.6 kW, start 70, end 30 | on at 1600 W |
| shedding, SOC swept at 2000 W | same | on at 70, off at 30 |
| AC couple, SOC swept | start 45, end 85 | off at 85, on again at 45 |
| AC couple, voltage swept | start 49.0, end 56.0 | off at 56.0, on again at 49.0 |
| AC couple, all 1440 minutes, each window alone | 10:15-11:30 | on at 10:15, off at 11:30 |

The smart-load SOC and voltage rows had the port's HR 2101 SOC/voltage bit set, so the window didn't matter. These runs check the
controllers' decisions, not the relays, and used shared-battery data. With separate batteries the code looks at each inverter's battery in turn;
that path is read, not run.

#### How the firmware uses it (HR 224-322)

| function | role |
|---|---|
| `0x08033D60` | smart-load controller, called with port 0-3; result in `0x2000B520` |
| `0x08034A74` | AC-couple controller, called with port 0-3; result in `0x2000B524` |
| `0x080334E0` | time-window check for both |
| `0x080335D4` | generator start, stop and cool-down |
| `0x08039960` | generator warm-up, @`0x0803A1C0` |
| `0x080396C4` | busbar protection |
| `0x0801AA60` | applies the nominal frequency |

- **HR 224:** `0x080335D4` starts on the SOC/voltage request only with bit 0 set. The thresholds are HR 196 (start) and 197 (end) for
  SOC, and HR 194 and 195 for voltage. Run in emulation with start 20 and end 90: on at 20 %, off at 90 %; and with 46.0 and 56.0 V: on at 46.0, off at 56.0. With bit 0 clear it never starts ([HR 194-198](generator.md#gridboss)).
- **HR 226:** a counter runs up to HR 226 × 100 while the generator's output is good, and only then sets the ready flag
  `0x2000B79D`. **HR 227:** once a stop is asked for, `0x080335D4` counts to HR 227 × 50 before it drops the start output. Reading both as
  seconds means passes of 10 and 20 ms, which fits the manual's 30-600 s.
- **HR 228:** the remote run ends at HR 228 × 3000 passes, minutes at the same 20 ms.
- **HR 318:** the write value goes to `0x0801AA60`, which stores 60 or 50. Elsewhere it picks 320 or 384 as the sample count of a
  cycle, the ratio of 60 to 50 Hz. `0x080385D4` overwrites it with a detected or received value.
- **HR 321:** `0x080396C4` compares the summed current on each leg with 0.8 × HR 321. It runs only while HR 2101 bit 0 is set, and that
  bit is 0 by default.
- **HR 322:** each accepted setting ORs in the bit of its group: 1 for the main block, 4 for the port settings.

#### HR 320 is a restart

Emulated on IAAB-16 with known energy counters, then the energy pass and the save routine (`0x0801E240`) with the flash write stubbed:

| write | flag `0x2000B7A5` | blocks saved | counters | then |
|---|---|---|---|---|
| HR 320 = 1, or HR 2100 = 1 | 1 | the three energy blocks | unchanged | `0x2000B7A4` = 1 |
| HR 11 = `0x80` (restart) | 1 | the same | unchanged | the same |
| HR 11 = 1 (clear energy) | 0 | the same | zeroed | nothing |
| HR 110, bit 5 or 6 changed | 1 | settings and energy | unchanged | `0x2000B7A4` = 1 |
| HR 203, any accepted value | 1 | settings and energy | unchanged | the same |

With `0x2000B7A4` set, `0x0802805A` raises GPIOE pin 2. That this pin resets the board is inferred, from HR 11 bit 7 ending in the same place.

#### HR 2101 and HR 2102

What a smart load is based on (time, or SOC and voltage), the busbar switch and the options that bypass the generator control now have their own file:
[HR 2000-2001 and 2101-2107](#hr-2000-2001-and-2101-2107--smart-load-basis-load-shedding-options). So does load shedding by total power, which can also switch a smart load off.

#### Conflicts (HR 224-322)

- **HR 228:** the manual says 5-20 min, the firmware accepts 5-30. ⚠️ On IAAB-11 and IAAB-13 a run of 22 minutes or more never ends, because its counter is too small.
- **HR 234-241:** the manual's 48-59 V and 40-52 V are narrower than the firmware's 40.0-59.0 V with a 2.0 V gap.
- **HR 254-257:** the manual stops at 25.2 kW, the byte at 25.5.
- **AC couple on grid:** the manual says SOC and voltage are ignored on grid and the inverter's `Export to Grid` decides. We ran only the
  battery and time conditions; what combines them with the grid state isn't traced.

### HR 2000-2001 and 2101-2107 — smart-load basis, load shedding, options

#### Smart-load basis runs

`0x08033D60` on IAAB-16, port 1, start 80 and end 40, SOC stepped through 30, 39, 40, 41, 79, 80, 60, 41, 40, 43, 44, 45, 46, 81, 39, 45 (bits clear with grid down turn on at 41 only on the second pass there):

| bits 1, 5 | window | grid | on at |
|---|---|---|---|
| 0, 0 | in | up | every step |
| 0, 0 | in | down | 79, 80, 60, 41, then not until 45, 46, 81, 45 |
| 1, 0 | either | either | 80, 60, 41, then not until 81 |
| 0, 1 | in | either | as 0, 0 with the grid down |
| 1, 1 | either | either | the same |
| 0, 0 or 0, 1 | out | either | never |

Port 1 with start 80 and end 40 was off at 40-44 after its first stop, though the first turn-on needs only more than 40.

#### Labels by source (HR 2000-2001 and 2101-2107)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 2101 bits 1-8 | GridBOSS manual v2.0.8 §10.1; v1.1.6 §8.1 (without the last choice) | `Smart load based on` | `Empty`, `Time`, `SOC/Volt`, `Time + SOC/Volt` |
|  | community map (`eg4_web_monitor`, live cloud names) | `BIT_SMART_LOAD_BASE_ON_n`, `BIT_SMART_LOAD_BASE_ON_TIME_SOC_VOLT_n` | the same two bits per port |
| HR 2101 bit 0 | community map | `BIT_MID_INSTALL_POSITION` | where the GridBOSS is installed: behind a main panel or not |
| HR 2102 bits 0, 1 | community map | `FUNC_INDEPENDENT_MIDBOX_MODE`, `FUNC_RUN_WITHOUT_GRID_MIDBOX` | separate-panel mode; run without grid |
| HR 2103 | community map | `BIT_SMART_LOAD_SHEDDING_PRIORITY_n`, `FUNC_SMART_LOAD_NEVER_OFF_EN_n` | rank in bits 0-1 of each group, never-off in bit 2 |
| HR 2104 | GridBOSS manual v2.0.8 §12.3 | `W003` | over the configured load-shedding power limit |
|  | community map | `HOLD_LOAD_SHEDDING_POWER_RATING` | — |

#### Shedding runs

`0x08039130` on IAAB-16, four smart loads of 2000 W each, called once per pass with the relay output following its decision:

| limit | order | result |
|---|---|---|
| 8.0 kW | `0x3210` | nothing: 8000 W isn't over |
| 7.9 kW | `0x3210` | port 4 off at pass 15 001 |
| 3.0 kW, load then removed | `0x3210` | off 4, 3, 2; back 2, 3, 4 |
| 3.0 kW, load then removed | `0x7210` | off 3, 2, 1; back 1, 2, 3; port 4 untouched |
| 3.0 kW at 60 Hz | `0x0123` | port 1 off at pass 18 751 |

- **HR 2103** accepted exactly the 24 orders with four different ranks. Bits 2 and 3 of each group are stored freely; nothing was found that uses bit 3.
- **Each shed port also counts up** in IR 506-509 ([gridboss-status](gridboss-status.md)).
- It starts working once the port controllers have run after boot, and leaves out a port with an active over-current fault.

#### Other code

- **HR 2000, 2001:** their check is a function that always returns "refuse" (`0x0801974E`, `0x08019752`), [Q42](../../../31-factory-quirks.md#q42--gridboss-hr-2000-and-2001-refuse-every-write).
- **HR 2101:** the basis bits are read by `0x08033D60`, bit 0 by `0x080396C4`.
- **HR 2102 bit 0:** `0x080335D4` (generator), `0x08034A74` (AC couple: sets the on-grid request, clears the off-grid ones), the input serializer (W000). **Bit 1:** `0x0802D92C`, `0x08035268`, `0x08035A68`.
- **HR 2105-2107:** `0x0801E240` stamps them, and start-up compares them with the clock to decide whether to reset today's energy.

## Test coverage

### HR 20 — SmartPortMode

- [`test_gridboss_link_factory_only.py`](../../../../tests/test_gridboss_link_factory_only.py): all four ports as smart loads, each closing its own relay. On the factory image; we have no GridBOSS firmware of our own.

### HR 224-322 — smart ports, generator timing, busbar rating

- [`test_gridboss_link_factory_only.py`](../../../../tests/test_gridboss_link_factory_only.py): a smart load on and off by the batteries' charge (HR 229, 230). On the factory image; we have no GridBOSS firmware of our own.
- [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py): a scheduled smart load with a low battery (HR 271), the busbar limit HR 321 at its default, on the App versions around each change.

### HR 2000-2001 and 2101-2107 — smart-load basis, load shedding, options

- [`test_gridboss_link_factory_only.py`](../../../../tests/test_gridboss_link_factory_only.py): HR 2101 bit 1. On the factory image; we have no GridBOSS firmware of our own.
- [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py): HR 2101 bit 0 with HR 321, and HR 2102 bit 0 with AC couple on one port.

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): HR 227, 321 and 2099 went from medium to high, and HR 318 from low to high.
- 2026-12, the [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12) was narrowed (owner decision): the Overview is background only, and a page fetched for a
  model counts like its manual. HR 2103 went from low to high. HR 321, HR 2099 and the name of HR 227 went from high to medium.

### HR 20 — SmartPortMode

- [docs/62](../../../62-gridboss-iaab.md) first listed the bits as untraced.
- 2026-12: medium to high. This file first called medium the ceiling, which overlooked the [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12).

### HR 224-322 — smart ports, generator timing, busbar rating

- [docs/62](../../../62-gridboss-iaab.md) first listed the block with untraced names, read `PS` as peak shaving, and gave HR 321 an upper limit
  of 999. The limit is 5000.
- 2026-12, **corrected:** HR 320 was called a clear-energy command. It saves the counters and restarts the unit.
- 2026-12: most settings went from medium to high, and HR 319 from — to n/a (inherited).

### HR 2000-2001 and 2101-2107 — smart-load basis, load shedding, options

- [HR 224-322](#hr-224-322--smart-ports-generator-timing-busbar-rating) first listed the HR 2101 behaviour without claiming the register.
- 2026-12, **corrected:** both bits clear was called `Empty` and bits 5-8 `Time`. Both clear is Time, and bits 5-8 are Time + SOC/Volt, the choice manual v1.2.2 added; the field was renamed. The re-entry margin was missing.
