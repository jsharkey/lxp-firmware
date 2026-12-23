# HR 2000-2001 and 2101-2107 on a GridBOSS — smart-load basis, load shedding, options

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`), **GridBOSS only**. Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all GridBOSS fields](fields-gridboss.md)

The rest of this block, HR 2002-2100, repeats lower registers: [HR 20](GB-HR020-SmartPortMode.md) and [HR 224-321](GB-HR224_322-smart-ports.md).

⚠️ **HR 2103-2107 need IAAB-16.** IAAB-13 reads them as 0 and acknowledges writes without storing them.

## Fields

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 2000 | (unnamed) | unused word | Refuses every write. | firmware trace |
| HR 2001 | (unnamed) | unused word | Refuses every write. | firmware trace |
| HR 2101 bit 0 | BusbarProtectionEn | Busbar (NEC) protection enable | Turns on the 80 % busbar check against HR 321. Cleared while HR 2102 bit 0 is set. | firmware trace |
| HR 2101 bits 1-4 | SmartLoadBySOCVolt | Smart load based on SOC or voltage | One bit per port, 1-4. The port follows its start and end SOC or voltage and ignores the time windows. | firmware trace |
| HR 2101 bits 5-8 | SmartLoadByTime | Smart load based on time | One bit per port, 1-4. The port follows its time windows, and turns off below the end SOC or voltage. | firmware trace |
| HR 2102 bit 0 | InverterCommBypass | Run without inverter data | Hides warning W000, bypasses the generator SOC and voltage control, fixes AC couple to on with grid and off without, and forces the busbar protection off. | firmware trace |
| HR 2102 bit 1 | GridWarningOff | Hide grid warnings | Stops the no-grid warning W016 and, on IAAB-16, clears W017 and W018. | firmware trace |
| HR 2103 | ShedPriority | Smart-load shedding order | Four bits per port, port 1 lowest. Bits 0-1 are the rank: the highest rank is shed first. Bit 2 marks a port to shed only after the unmarked ones. | firmware trace |
| HR 2104 | ShedPowerLimit | Smart-load total power limit | When the smart loads together draw more than this, ports are switched off one at a time. | firmware trace |
| HR 2105 | LastSave_YearMonth | Last save: year, month | Packed like HR 12: year low, month high. | firmware trace |
| HR 2106 | LastSave_DayHour | Last save: day, hour | Packed like HR 13: day low, hour high. | firmware trace |
| HR 2107 | LastSave_MinuteSecond | Last save: minute, second | Packed like HR 14: minute low, second high. | firmware trace |

## Behavior

- **Smart load based on (HR 2101).** The manual's three choices are two bits per port. For port 1, with start 80 and end 40:

  | choice | bit 1 | bit 5 | inside a window | outside |
  |---|---|---|---|---|
  | Empty (default) | 0 | 0 | grid up: on. Grid down: on from 40, start ignored | off |
  | SOC/Volt | 1 | 0 | on at 80, off at 40 | the same |
  | Time | 0 | 1 | on from 40, start ignored | off |
  | not in the manual | 1 | 1 | on from 40, start ignored | the same |

- **For a proper SOC or voltage band, choose SOC/Volt.** The start value is ignored in the other three.
- **Load shedding (HR 2103, 2104) isn't in the manual.** On IAAB-16:
  - it adds up both legs of every smart-load port that is on;
  - over the limit, it switches one port off after 15 000 passes at 50 Hz or 18 750 at 60 Hz, then counts again;
  - back under the limit, it brings ports back one at a time after the same delay, last one shed first;
  - while any port is held off, warning bit 3 is set (IR 124, value 8).
- **The default limit is 80.0 kW**, so shedding is off in practice until someone lowers it. The default order sheds port 4 first and port 1 last.
- ⚠️ **It can cycle.** Shedding a port lowers the total, so the port returns after the delay and may trip again.
- **HR 2103 examples:** `0x3210` is the default. `0x7210` protects port 4, so ports 3, 2 and 1 go first.

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 2000 | (unnamed) | — | — | — | no | — | writes refused (0) |
| HR 2001 | (unnamed) | — | — | — | no | — | writes refused (0) |
| HR 2101 bit 0 | BusbarProtectionEn | bool | 1 | 0 | no | medium | 0-1 (0) |
| HR 2101 bits 1-4 | SmartLoadBySOCVolt | bits | 1 | 0 | no | medium | 0-15 (0) |
| HR 2101 bits 5-8 | SmartLoadByTime | bits | 1 | 0 | no | medium | 0-15 (0) |
| HR 2102 bit 0 | InverterCommBypass | bool | 1 | 0 | no | low | 0-1 (0) |
| HR 2102 bit 1 | GridWarningOff | bool | 1 | 0 | no | low | 0-1 (0) |
| HR 2103 | ShedPriority | bits | 1 | 0 | no | low | ranks must all differ (0x3210) |
| HR 2104 | ShedPowerLimit | kW | 0.1 | 1 | no | low | 10-65535 (800) |
| HR 2105 | LastSave_YearMonth | — | — | — | no | low | writes ignored (0) |
| HR 2106 | LastSave_DayHour | — | — | — | no | low | writes ignored (0) |
| HR 2107 | LastSave_MinuteSecond | — | — | — | no | low | writes ignored (0) |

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
| SmartLoadBySOCVolt, SmartLoadByTime | **medium:** the manual (PDF p.54) lists `Smart load based on` with `Empty`, `Time` and `SOC/Volt`, and the controller run with each bit behaves that way |
| ShedPriority, ShedPowerLimit | **low:** run in emulation on IAAB-16 with a clear result, but no document mentions them. Units are firmware-proven |
| HR 2102 | **low:** read from the code; bit 0's effect on W000 was run |
| HR 2105-2107 | **low:** read from the code |
| HR 2000, 2001 | **—:** nothing reads them |

## Evidence

### Shedding runs

`0x08039130` on IAAB-16, four smart loads of 2000 W each, called once per pass with the relay feedback following its decision:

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
