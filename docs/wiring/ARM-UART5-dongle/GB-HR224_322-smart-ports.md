# HR 224-322 on a GridBOSS — smart ports, generator timing, busbar rating

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`), **GridBOSS only**. Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all GridBOSS fields](fields-gridboss.md)

⚠️ **On an inverter these numbers mean something else:** HR 224-255 are charge limits, generator cool-down and fans
([HR224_255](HR224_255-beyond-spec.md)). Check the device type before you read or write any of them. HR 2003-2100 are the same
settings at numbers with no other known meaning.

Each port's mode is in [HR 20](GB-HR020-SmartPortMode.md). Set it first.

## Fields

Where a row lists four registers or four bits, they are smart ports 1, 2, 3, 4 in that order.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 224 b0 | GenSOCVoltEnable | Generator start by SOC or voltage | Lets battery SOC or voltage start and stop the generator, using the thresholds in HR 194-197. | firmware trace |
| HR 225 | GenRemoteStart | Generator remote start | Write 1 to start the generator, 0 to stop it. Goes back to 0 by itself after the time in HR 228. A command, not a stored setting. Keeps the low byte of a larger value. | firmware trace |
| HR 226 | GenWarmUpTime | Generator warm-up time | How long the generator's output must be good before the generator relay closes. | firmware trace |
| HR 227 | GenCoolDownTime | Generator cool-down time | How long the generator keeps running after the stop condition. | firmware trace |
| HR 228 | GenRemoteOffTime | Generator remote auto turn-off time | Run time after which a remote start (HR 225) ends by itself. | firmware trace |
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
| HR 321 | BusbarRating | Busbar current rating | The busbar's rated current. The protection acts when the measured current goes over 80 % of it. IAAB-13 accepts 0-8000. | firmware trace |
| HR 322 | PendingSaveMask | Settings waiting to be saved | Bits set when a setting changes and still has to be written to storage. Writes are acknowledged and ignored. | firmware trace |
| HR 2003-2098 | SmartPort_alias | Smart port settings (second address) | The same settings as HR 224-319: HR 2003 + n is HR 224 + n. HR 2032 can be read but not written. Ranges and defaults as at the first address. | black-box test |
| HR 2099 | BusbarRating_alias | Second address of HR 321 | Same word as HR 321. | black-box test |
| HR 2100 | RestartRequest_alias | Second address of HR 320 | Same byte as HR 320. | black-box test |

## Behavior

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
  [at exactly the end value](HR199_223-beyond-spec.md#runtime-behaviour-of-the-smart-load--ac-couple-thresholds-12000xp-dynamic).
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
- ⚠️ **HR 320 restarts the unit.** So do some other writes: any accepted one to [HR 203](HR199_223-beyond-spec.md#gridboss), and a change of bits 5-6 of [HR 110](HR110-FunctionEn1.md#gridboss).
- **HR 319, 320 and 322 aren't settings to publish.** Leave them alone.

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 224 b0 | GenSOCVoltEnable | bool | 1 | 0 | no | high | Modbus 0-1 (0) |
| HR 225 | GenRemoteStart | bool | 1 | 0 | no | high | Modbus 0-1 (0) |
| HR 226 | GenWarmUpTime | s | 1 | 0 | no | high | Modbus 30-600 (120) |
| HR 227 | GenCoolDownTime | s | 1 | 0 | no | high name, medium unit | Modbus 30-600 (120) |
| HR 228 | GenRemoteOffTime | min | 1 | 0 | no | high | Modbus 5-30 (20) |
| HR 229 b0-3 | SmartLoadEnable | bits | 1 | 0 | no | high | Modbus 0-15 (0) |
| HR 229 b4-7 | SmartLoadGridAlwaysOn | bits | 1 | 0 | no | high | Modbus 0-15 (0) |
| HR 229 b8-11 | ACCoupleEnable | bits | 1 | 0 | no | high | Modbus 0-15 (0) |
| HR 229 b12-15 | SheddingEnable | bits | 1 | 0 | no | high | Modbus 0-15 (0) |
| HR 230-233 b0-7 | SmartLoadStartSOC | % | 1 | 0 | no | high | Modbus 5-100 (90) |
| HR 230-233 b8-15 | SmartLoadEndSOC | % | 1 | 0 | no | high | Modbus 0-95 (60) |
| HR 234, 236, 238, 240 | SmartLoadStartVolt | V | 0.1 | 1 | no | high | Modbus 420-590; follows HR 235, HR 237, HR 239, HR 241 (540) |
| HR 235, 237, 239, 241 | SmartLoadEndVolt | V | 0.1 | 1 | no | high | Modbus 400-570; follows HR 234, HR 236, HR 238, HR 240 (480) |
| HR 242-245 b0-7 | ACCoupleStartSOC | % | 1 | 0 | no | high | Modbus 0-250 (50) |
| HR 242-245 b8-15 | ACCoupleEndSOC | % | 1 | 0 | no | high | Modbus 5-255 (90) |
| HR 246, 248, 250, 252 | ACCoupleStartVolt | V | 0.1 | 1 | no | high | Modbus 400-570; follows HR 247, HR 249, HR 251, HR 253 (500) |
| HR 247, 249, 251, 253 | ACCoupleEndVolt | V | 0.1 | 1 | no | high | Modbus 420-590; follows HR 246, HR 248, HR 250, HR 252 (540) |
| HR 254-257 | SheddingStartPVPower | kW | 0.1 | 1 | no | high | Modbus 0-255 (0) |
| HR 258-261 b0-7 | SheddingStartSOC | % | 1 | 0 | no | high | Modbus 5-100 (90) |
| HR 258-261 b8-15 | SheddingEndSOC | % | 1 | 0 | no | high | Modbus 0-95 (60) |
| HR 262, 264, 266, 268 | SheddingStartVolt | V | 0.1 | 1 | no | high | Modbus 420-590; follows HR 263, HR 265, HR 267, HR 269 (540) |
| HR 263, 265, 267, 269 | SheddingEndVolt | V | 0.1 | 1 | no | high | Modbus 400-570; follows HR 262, HR 264, HR 266, HR 268 (480) |
| HR 270, 276, 282, 288 b0-7 | SmartLoadT1StartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 270, 276, 282, 288 b8-15 | SmartLoadT1StartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 271, 277, 283, 289 b0-7 | SmartLoadT1EndHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 271, 277, 283, 289 b8-15 | SmartLoadT1EndMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 272, 278, 284, 290 b0-7 | SmartLoadT2StartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 272, 278, 284, 290 b8-15 | SmartLoadT2StartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 273, 279, 285, 291 b0-7 | SmartLoadT2EndHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 273, 279, 285, 291 b8-15 | SmartLoadT2EndMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 274, 280, 286, 292 b0-7 | SmartLoadT3StartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 274, 280, 286, 292 b8-15 | SmartLoadT3StartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 275, 281, 287, 293 b0-7 | SmartLoadT3EndHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 275, 281, 287, 293 b8-15 | SmartLoadT3EndMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 294, 300, 306, 312 b0-7 | ACCoupleT1StartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 294, 300, 306, 312 b8-15 | ACCoupleT1StartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 295, 301, 307, 313 b0-7 | ACCoupleT1EndHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 295, 301, 307, 313 b8-15 | ACCoupleT1EndMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 296, 302, 308, 314 b0-7 | ACCoupleT2StartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 296, 302, 308, 314 b8-15 | ACCoupleT2StartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 297, 303, 309, 315 b0-7 | ACCoupleT2EndHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 297, 303, 309, 315 b8-15 | ACCoupleT2EndMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 298, 304, 310, 316 b0-7 | ACCoupleT3StartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 298, 304, 310, 316 b8-15 | ACCoupleT3StartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 299, 305, 311, 317 b0-7 | ACCoupleT3EndHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 299, 305, 311, 317 b8-15 | ACCoupleT3EndMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 318 | GridFrequency | enum | 1 | 0 | no | low | Modbus 0-1 (1) |
| HR 319 | LeftoverWord319 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 320 | RestartRequest | bool | 1 | 0 | no | low | Modbus 0-1 (0) |
| HR 321 | BusbarRating | A | 1 | 0 | no | high | Modbus 50-5000 (240) |
| HR 322 | PendingSaveMask | bits | 1 | 0 | no | low | any value; not stored (0) |
| HR 2003-2098 | SmartPort_alias | — | — | — | no | medium | — |
| HR 2099 | BusbarRating_alias | A | 1 | 0 | no | high | Modbus 50-5000 (240) |
| HR 2100 | RestartRequest_alias | bool | 1 | 0 | no | low | Modbus 0-1 |

### Where each register lives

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

### Writes and side-effects

- **Each pair is checked against its partner.** Start and end must stay 5 % or 2.0 V apart. A SOC pair is one register, so write both
  bytes together. For a voltage pair, write first the half that widens the gap.
- ⚠️ **From all zeros, only one half of each voltage pair can be written first:** the start for smart load and shedding, the end for
  AC couple. The other half is refused until then.
- ⚠️ **AC couple SOC has no 100 % limit.** Start 100 with end 105 is accepted, up to end 255. An end above 100 can never be reached,
  so SOC never turns the port off. The smart load and shedding pairs stop at 100.
- **HR 321 accepts 0-8000 on IAAB-13** and 50-5000 on IAAB-16. The other limits are the same in both.
- **HR 254-257 and HR 225 keep the low byte** of whatever is written, so 256 stores 0.
- **HR 229:** an enable for the wrong mode is acknowledged and dropped
  ([docs/31 Q38](../../31-factory-quirks.md#q38--gridboss-hr-229-accepts-a-port-enable-it-then-drops)). Bits 4-7 and 12-15 are stored in any mode.
- **HR 2032**, the second address of HR 253, refuses every write
  ([docs/31 Q37](../../31-factory-quirks.md#q37--gridboss-hr-2032-refuses-every-write)).

### Why these ratings

**High** is the ceiling: there is no screen to trace and no vendor Modbus document. Manual pages are v2.0.8's; its §10.1 is the Monitor Center chapter ([Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12)).

| field | basis |
|---|---|
| HR 224, 226, 228 | **high:** §10.1 names them, and the code does what it says |
| HR 225 | **high:** §10.1 names it; the auto-off timer that clears it is HR 228 |
| HR 227 | **high name, medium unit:** the code counts it after the stop. The GridBOSS manual (p.32) describes a cool-down but lists no setting; the Monitor Center Overview has `Generator Cool-Down Time` (p.24), in minutes for the inverters. Seconds here are firmware only |
| HR 229-317 | **high:** §10.1 (pp.61-64) names each setting, and the two controllers were run through every one of them, on all four ports |
| HR 318 | **low:** not in the manual. The meaning itself is firmware-proven: the write path stores 60 for 1 and 50 for 0 |
| HR 319 | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). The cloud calls it `npe_relay_en` |
| HR 320 | **low:** run in emulation ([below](#hr-320-is-a-restart)), but no document names the register |
| HR 321 | **high:** the manual's NEC error trips above 80 % of the busbar setting, which is the comparison in the code, and the Monitor Center Overview p.30 has `Busbar PCS Rating(A)` with the same 80 % |
| HR 322 | **low:** firmware only |

## Evidence

### Labels by source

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

### Monitor Center

- **GridBOSS manual v2.0.8 §10.1** (pp.61-65; the same labels in v1.1.6 §8.1) names HR 224-226, 228 and 229-317. All went from medium to high.
- **Monitor Center Overview** p.30 `Busbar PCS Rating(A)` raised HR 321 and HR 2099, and p.24 `Generator Cool-Down Time` raised the name of HR 227.
- **Not raised:** HR 2003-2098 stay medium as a block, because part of it is HR 319. HR 318 has no medium to raise.

### Controller runs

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

### How the firmware uses it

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
  SOC, and HR 194 and 195 for voltage. Run in emulation with start 20 and end 90: on at 20 %, off at 90 %; and with 46.0 and 56.0 V: on at 46.0, off at 56.0. With bit 0 clear it never starts ([HR 194-198](HR194_198-generator-charge.md#gridboss)).
- **HR 226:** a counter runs up to HR 226 × 100 while the generator's output is good, and only then sets the ready flag
  `0x2000B79D`. **HR 227:** once a stop is asked for, `0x080335D4` counts to HR 227 × 50 before it drops the start output. Reading both as
  seconds means passes of 10 and 20 ms, which fits the manual's 30-600 s.
- **HR 228:** the remote run ends at HR 228 × 3000 passes, minutes at the same 20 ms.
- **HR 318:** the write value goes to `0x0801AA60`, which stores 60 or 50. Elsewhere it picks 320 or 384 as the sample count of a
  cycle, the ratio of 60 to 50 Hz. `0x080385D4` overwrites it with a detected or received value.
- **HR 321:** `0x080396C4` compares the summed current on each leg with 0.8 × HR 321. It runs only while HR 2101 bit 0 is set, and that
  bit is 0 by default.
- **HR 322:** each accepted setting ORs in the bit of its group: 1 for the main block, 4 for the port settings.

### HR 320 is a restart

Emulated on IAAB-16 with known energy counters, then the energy pass and the save routine (`0x0801E240`) with the flash write stubbed:

| write | flag `0x2000B7A5` | blocks saved | counters | then |
|---|---|---|---|---|
| HR 320 = 1, or HR 2100 = 1 | 1 | the three energy blocks | unchanged | `0x2000B7A4` = 1 |
| HR 11 = `0x80` (restart) | 1 | the same | unchanged | the same |
| HR 11 = 1 (clear energy) | 0 | the same | zeroed | nothing |
| HR 110, bit 5 or 6 changed | 1 | settings and energy | unchanged | `0x2000B7A4` = 1 |
| HR 203, any accepted value | 1 | settings and energy | unchanged | the same |

With `0x2000B7A4` set, `0x0802805A` raises GPIOE pin 2. That this pin resets the board is inferred, from HR 11 bit 7 ending in the same place.

### HR 2101 and HR 2102

What a smart load is based on (time, or SOC and voltage), the busbar switch and the options that bypass the generator control now have their own file:
[GB-HR2000_2107](GB-HR2000_2107-smart-load-options.md). So does load shedding by total power, which can also switch a smart load off.

### Conflicts

- **HR 228:** the manual says 5-20 min, the firmware accepts 5-30.
- **HR 234-241:** the manual's 48-59 V and 40-52 V are narrower than the firmware's 40.0-59.0 V with a 2.0 V gap.
- **HR 254-257:** the manual stops at 25.2 kW, the byte at 25.5.
- **AC couple on grid:** the manual says SOC and voltage are ignored on grid and the inverter's `Export to Grid` decides. We ran only the
  battery and time conditions; what combines them with the grid state isn't traced.

## Test coverage

- **None.** The checks above ran in throwaway scripts on the private images. We have no GridBOSS firmware of our own to test.

## History

- [docs/62](../../62-gridboss-iaab.md) first listed the block with untraced names, read `PS` as peak shaving, and gave HR 321 an upper limit
  of 999. The limit is 5000.
- 2026-12, **corrected:** HR 320 was called a clear-energy command. It saves the counters and restarts the unit.
- 2026-12: most settings went from medium to high, and HR 319 from — to n/a (inherited).
