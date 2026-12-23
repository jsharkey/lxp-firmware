# Settings

**Generated** by [`tools/dongle_data.py`](../../../../../tools/dongle_data.py). Do not edit by hand.

Ranges and defaults are raw register values. *Screen* is what the inverter's own screen offers, *manual* what
its manual allows, *write* what a Modbus write accepts. A control should offer the strictest of the three. *Order* is the tranche in [`write-order.md`](../../write-order.md).

## HR 103: Export (feed-in) power limit

`MaxBackFlow`. Cap on the power sent out to the grid. It only matters while export is enabled (HR 21 bit 15).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 0-100 | — | 0-255 | — | low (user override) | 6 | Clearing HR 21 bit 15 on the screen zeroes it. |
| 18kPV | 0.1 kW | — | 0-255 | 0-255 | 120 | very high | 5 | Needs HR 21 bit 15. Clearing HR 21 bit 15, or setting HR 110 bit 1, zeroes it. |
| 6000XP | — | — | — | 0-255 | 0 | low (user override) | 6 | No screen or manual shows it, so its unit isn't traced. |
| XR 60 | 0.1 kW | — | — | 0-4095 | 120 | medium | 5 | Needs HR 21 bit 15. Clearing HR 21 bit 15, or setting HR 110 bit 1 or 2, zeroes it. |

## HR 120 b0: Half-hour AC-charge start enable

`stSysEnable_HalfHourACChrStartEn`. By the Modbus PDF, the enable for the half-hour schedule table in HR 126-131. No reader is traced.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | 0-1 | 0 | low | 6 |  |
| 6000XP | bool | — | — | 0-1 | 0 | low | 6 |  |
| XR 60 | bool | — | — | 0-1 | 0 | low | 6 |  |

## HR 120 b1-3: AC charge based on

`stSysEnable_ACChargeType`. What decides when the battery charges from the grid.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-5 | — | — | 0 | very high | 6 | 6 and 7 become 1 at boot. |
| 18kPV | option | 0-1 | — | 0-7 | 0 | high | 6 | 2-7 act as 0. HR 179 bit 9 picks SOC or voltage. |
| 6000XP | option | 0-5 | — | 0-7 | 0 | very high | 6 | The screen shows 6 and 7 as time windows. |
| XR 60 | option | — | — | 0-7 | 0 | medium | 6 | Some values stop the AC-charge time windows from applying. |

- **12000XP, 6000XP, XR 60:** 0 = off; 1 = time windows (HR 68-73); 2 = battery voltage (HR 158/159); 3 = SOC (HR 160/161); 4 = voltage and time; 5 = SOC and time
- **18kPV:** 0 = charge whenever below the stop limit; 1 = wait for the start threshold (HR 160 or HR 158)

## HR 120 b4-5: Discharge control

`stSysEnable_DischgCtrlType`. Whether the discharge limits are read as battery voltage or as SOC.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-1 | — | — | 1 | very high | 6 | 2 and 3 become 0 or 1 at boot, by battery type. Also switches the On Grid EOD row on the screen. |
| 18kPV | option | — | — | 0-3 | 0 | low | 6 | Stored, not shown. HR 179 bit 10 is the discharge page's selector. |
| 6000XP | option | 0-1 | — | 0-3 | 1 | very high | 6 | The screen follows bit 4 only. |
| XR 60 | option | — | — | 0-3 | 0 | low | 6 |  |

- **12000XP, 18kPV, 6000XP, XR 60:** 0 = voltage; 1 = SOC

## HR 120 b6: On-grid end of discharge based on

`stSysEnable_OnGridEODType`. By the Modbus PDF, whether the on-grid end of discharge uses SOC (HR 105) or voltage (HR 169). No screen shows it.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | 0-1 | 0 | low | 6 | Reaches the DSP; its use there is not traced. |
| 18kPV | option | — | — | 0-1 | 0 | low | 6 |  |
| 6000XP | option | — | — | 0-1 | 0 | low | 6 |  |
| XR 60 | option | — | — | 0-1 | 0 | low | 6 |  |

- **12000XP, 18kPV, 6000XP, XR 60:** 0 = voltage; 1 = SOC

## HR 120 b7: Generator charge based on

`stSysEnable_GenChargeType`. Whether generator charging starts and stops on battery voltage or on SOC (HR 194-197).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-1 | — | — | 1 | very high | 6 |  |
| 18kPV | option | — | — | 0-1 | 0 | low | 6 | Stored, but nothing acts on it. HR 179 bit 9 makes this choice. |
| 6000XP | option | — | — | 0-1 | 1 | very high | 6 | The default is the emulated code's; the manual says voltage. |
| XR 60 | option | — | — | 0-1 | 0 | low | 6 |  |

- **12000XP, 18kPV, 6000XP, XR 60:** 0 = voltage; 1 = SOC

## HR 176: Max grid input power

`MaxGridInputPower`. Cap on the power drawn from the grid. How the firmware keeps to it is not traced.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP from HR 9 high = 0x07 | 0.1 kW | 0-240 | 0-240 | 0-240 (0-9990 in parallel) | 240 | high | 5 | The limit is worked out as it runs. Setting HR 112 to a parallel type also sets this to 9990. |
| 12000XP, HR 9 high 0x03-0x06 | 1 W | — | — | 0-24000 | 24000 |  |  |  |
| 18kPV | kW | — | — | 0-65535 | 65535 | high name, medium unit | 6 |  |
| 6000XP from HR 9 high = 0x12 | 0.1 kW | — | 0-90 | 0-80 | 80 | high | 5 | The limit is worked out as it runs. The manual's 9 kW is its spec table's (PDF p.4), not a setting's range. |
| 6000XP, HR 9 high 0x0D, 0x10 | 1 W | — | — | 0-8000 | 9000 |  |  |  |
| XR 60 | 0.1 kW | — | — | 0-65535 | 65535 | medium | 6 | 65535 is no limit. |
