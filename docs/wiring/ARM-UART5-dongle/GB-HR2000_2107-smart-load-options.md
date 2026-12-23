# HR 2000-2001 and 2101-2107 on a GridBOSS — smart-load basis, load shedding, options

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`), **GridBOSS only**. Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all GridBOSS fields](fields-gridboss.md)

The rest of this block, HR 2002-2100, repeats lower registers: [HR 20](GB-HR020-SmartPortMode.md) and [HR 224-321](GB-HR224_322-smart-ports.md).

⚠️ **HR 2103-2107 need IAAB-16.** IAAB-13 reads them as 0 and acknowledges writes without storing them.

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 2101 b0 | BusbarProtectionEn | Busbar (NEC) protection enable | Turns on the 80 % busbar check against HR 321. Cleared while HR 2102 bit 0 is set. | firmware trace |
| HR 2101 b1-4 | SmartLoadBySOCVolt | Smart load based on SOC/Volt (ports 1-4) | One bit per port. The port follows its start and end SOC or voltage and ignores the time windows. | firmware trace |
| HR 2101 b5-8 | SmartLoadByTimeAndSOCVolt | Smart load based on Time + SOC/Volt (ports 1-4) | One bit per port. The port is on only inside a time window and while SOC or voltage is above the end value. | firmware trace |
| HR 2102 b0 | InverterCommBypass | Run without inverter data | Hides warning W000, bypasses the generator SOC and voltage control, fixes AC couple to on with grid and off without, and forces the busbar protection off. | firmware trace |
| HR 2102 b1 | GridWarningOff | Hide grid warnings | Stops the no-grid warning W016 and, on IAAB-16, clears W017 and W018. | firmware trace |
| HR 2103 | ShedPriority | Smart-load shedding order | Four bits per port, port 1 lowest. Bits 0-1 are the rank: the highest rank is shed first. Bit 2 marks a port to shed only after the unmarked ones. The default is 0x3210. The ranks must all differ. Needs IAAB-16. | firmware trace |
| HR 2104 | ShedPowerLimit | Smart-load total power limit | When the smart loads together draw more than this, ports are switched off one at a time. Needs IAAB-16. | firmware trace |
| HR 2105 | LastSave_YearMonth | Last save: year, month | Packed like HR 12: year low, month high. Needs IAAB-16. | firmware trace |
| HR 2106 | LastSave_DayHour | Last save: day, hour | Packed like HR 13: day low, hour high. Needs IAAB-16. | firmware trace |
| HR 2107 | LastSave_MinuteSecond | Last save: minute, second | Packed like HR 14: minute low, second high. Needs IAAB-16. | firmware trace |
| HR 2000-2001 | — | unnamed | Not assessed. | firmware trace |

## Behavior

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
- **Load shedding (HR 2103, 2104)** isn't a setting in the manual, which mentions it only as warning W003. On IAAB-16:
  - it adds up both legs of every smart-load port that is on;
  - over the limit, it switches one port off after 15 000 passes at 50 Hz or 18 750 at 60 Hz, then counts again;
  - back under the limit, it brings ports back one at a time after the same delay, last one shed first;
  - while any port is held off, warning bit 3 is set (IR 124, value 8).
- **The default limit is 80.0 kW**, so shedding is off in practice until someone lowers it. The default order sheds port 4 first and port 1 last.
- ⚠️ **It can cycle.** Shedding a port lowers the total, so the port returns after the delay and may trip again.
- **HR 2103 examples:** `0x3210` is the default. `0x7210` protects port 4, so ports 3, 2 and 1 go first.

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 2101 b0 | BusbarProtectionEn | bool | 1 | 0 | no | medium | Modbus 0-1 (0) |
| HR 2101 b1-4 | SmartLoadBySOCVolt | bits | 1 | 0 | no | high | Modbus 0-15 (0) |
| HR 2101 b5-8 | SmartLoadByTimeAndSOCVolt | bits | 1 | 0 | no | high | Modbus 0-15 (0) |
| HR 2102 b0 | InverterCommBypass | bool | 1 | 0 | no | low | Modbus 0-1 (0) |
| HR 2102 b1 | GridWarningOff | bool | 1 | 0 | no | low | Modbus 0-1 (0) |
| HR 2103 | ShedPriority | bits | 1 | 0 | no | low | (12816) |
| HR 2104 | ShedPowerLimit | kW | 0.1 | 1 | no | medium | Modbus 10-65535 (800) |
| HR 2105 | LastSave_YearMonth | — | — | — | no | low | any value; not stored (0) |
| HR 2106 | LastSave_DayHour | — | — | — | no | low | any value; not stored (0) |
| HR 2107 | LastSave_MinuteSecond | — | — | — | no | low | any value; not stored (0) |
| HR 2000-2001 | — | — | — | — | no | — | — |

### Where each register lives

| reg | IAAB-16 |
|---|---|
| HR 2000, 2001 | `0x2000A6A0`, `0x2000A6A2` |
| HR 2101, 2102 | `0x2000A6A4`, `0x2000A6A6` |
| HR 2103, 2104 | `0x2000A6A8`, `0x2000A6AA` |
| HR 2105-2107 | `0x2000A6AC`, `0x2000A6AE`, `0x2000A6B0` |

### Why these ratings

| field | basis |
|---|---|
| BusbarProtectionEn | **medium:** gates the check behind the manual's error E003 |
| SmartLoadBySOCVolt, SmartLoadByTimeAndSOCVolt | **high:** the controller was run with all four bit pairs, in and out of the window, with and without grid. The manual's Monitor Center chapter (v2.0.8 §10.1) lists `Smart load based on` with `Time`, `SOC/Volt` and `Time + SOC/Volt` ([Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12)) |
| ShedPowerLimit | **medium:** run in emulation on IAAB-16, and manual v2.0.8 §12.3 describes W003 as going over the configured load-shedding power limit. The unit is firmware-proven |
| ShedPriority | **low:** run in emulation on IAAB-16 with a clear result, but only the vendor's changelog mentions a priority |
| HR 2102 | **low:** read from the code; bit 0's effect on W000 and on the smart loads was run. The cloud's name for bit 0 is a separate-panel mode, for bit 1 running without grid; cloud names aren't a rating signal |
| HR 2105-2107 | **low:** read from the code |
| HR 2000, 2001 | **—:** nothing reads them |

## Evidence

### Smart-load basis runs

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

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 2101 bits 1-8 | GridBOSS manual v2.0.8 §10.1; v1.1.6 §8.1 (without the last choice) | `Smart load based on` | `Empty`, `Time`, `SOC/Volt`, `Time + SOC/Volt` |
|  | community map (`eg4_web_monitor`, live cloud names) | `BIT_SMART_LOAD_BASE_ON_n`, `BIT_SMART_LOAD_BASE_ON_TIME_SOC_VOLT_n` | the same two bits per port |
| HR 2101 bit 0 | community map | `BIT_MID_INSTALL_POSITION` | where the GridBOSS is installed: behind a main panel or not |
| HR 2102 bits 0, 1 | community map | `FUNC_INDEPENDENT_MIDBOX_MODE`, `FUNC_RUN_WITHOUT_GRID_MIDBOX` | separate-panel mode; run without grid |
| HR 2103 | community map | `BIT_SMART_LOAD_SHEDDING_PRIORITY_n`, `FUNC_SMART_LOAD_NEVER_OFF_EN_n` | rank in bits 0-1 of each group, never-off in bit 2 |
| HR 2104 | GridBOSS manual v2.0.8 §12.3 | `W003` | over the configured load-shedding power limit |
|  | community map | `HOLD_LOAD_SHEDDING_POWER_RATING` | — |

### Shedding runs

`0x08039130` on IAAB-16, four smart loads of 2000 W each, called once per pass with the relay output following its decision:

| limit | order | result |
|---|---|---|
| 8.0 kW | `0x3210` | nothing: 8000 W isn't over |
| 7.9 kW | `0x3210` | port 4 off at pass 15 001 |
| 3.0 kW, load then removed | `0x3210` | off 4, 3, 2; back 2, 3, 4 |
| 3.0 kW, load then removed | `0x7210` | off 3, 2, 1; back 1, 2, 3; port 4 untouched |
| 3.0 kW at 60 Hz | `0x0123` | port 1 off at pass 18 751 |

- **HR 2103** accepted exactly the 24 orders with four different ranks. Bits 2 and 3 of each group are stored freely; nothing was found that uses bit 3.
- **Each shed port also counts up** in IR 506-509 ([GB-IR500_599](GB-IR500_599-diagnostics.md)).
- It starts working once the port controllers have run after boot, and leaves out a port with an active over-current fault.

### Other code

- **HR 2000, 2001:** their check is a function that always returns "refuse" (`0x0801974E`, `0x08019752`), [Q42](../../31-factory-quirks.md#q42--gridboss-hr-2000-and-2001-refuse-every-write).
- **HR 2101:** the basis bits are read by `0x08033D60`, bit 0 by `0x080396C4`.
- **HR 2102 bit 0:** `0x080335D4` (generator), `0x08034A74` (AC couple: sets the on-grid request, clears the off-grid ones), the input serializer (W000). **Bit 1:** `0x0802D92C`, `0x08035268`, `0x08035A68`.
- **HR 2105-2107:** `0x0801E240` stamps them, and start-up compares them with the clock to decide whether to reset today's energy.

## Test coverage

- **None.** The checks above ran in throwaway scripts on the private images. We have no GridBOSS firmware of our own to test.

## History

- [GB-HR224_322](GB-HR224_322-smart-ports.md) first listed the HR 2101 behaviour without claiming the register.
- 2026-12, **corrected:** both bits clear was called `Empty` and bits 5-8 `Time`. Both clear is Time, and bits 5-8 are Time + SOC/Volt, the choice manual v1.2.2 added; the field was renamed. The re-entry margin was missing.
