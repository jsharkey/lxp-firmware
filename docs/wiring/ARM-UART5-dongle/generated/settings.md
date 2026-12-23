# Settings

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.

Ranges and defaults are raw register values. *Screen* is what the inverter's own screen offers, *manual* what
its manual allows, *write* what a Modbus write accepts. A control should offer the strictest of the three. *Order* is the tranche in [`write-order.md`](../write-order.md).

## HR 103: Export (feed-in) power limit

`MaxBackFlow`. Cap on the power sent out to the grid. It only matters while export is enabled (HR 21 bit 15).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 0-100 | — | 0-255 | — | low (user override) | 6 | Clearing HR 21 bit 15 on the screen zeroes it. |
| 18kPV | 0.1 kW | — | 0-255 | 0-255 | 120 | very high | 5 | Needs HR 21 bit 15. Clearing HR 21 bit 15, or setting HR 110 bit 1, zeroes it. |
| 6000XP | — | — | — | 0-255 | 0 | low (user override) | 6 | No screen or manual shows it, so its unit isn't traced. |
| XR 60 | 0.1 kW | — | — | 0-4095 | 120 | medium | 5 | Needs HR 21 bit 15. Clearing HR 21 bit 15, or setting HR 110 bit 1 or 2, zeroes it. |
| GridBOSS | — | — | — | 0-255 | 120 | n/a (inherited) | — |  |

## HR 120 b0: Half-hour AC-charge start enable

`stSysEnable_HalfHourACChrStartEn`. By the Modbus PDF, the enable for the half-hour schedule table in HR 126-131. No reader is traced.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | 0-1 | 0 | low | 6 |  |
| 6000XP | bool | — | — | 0-1 | 0 | low | 6 |  |
| XR 60 | bool | — | — | 0-1 | 0 | low | 6 |  |
| GridBOSS | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 120 b1-3: AC charge based on

`stSysEnable_ACChargeType`. What decides when the battery charges from the grid.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-5 | — | — | 0 | very high | 6 | 6 and 7 become 1 at boot. |
| 6000XP | option | 0-5 | — | 0-7 | 0 | very high | 6 | The screen shows 6 and 7 as time windows. |
| XR 60 | option | — | — | 0-7 | 0 | medium | 6 | Some values stop the AC-charge time windows from applying. |
| GridBOSS | — | — | — | 0-7 | 0 | n/a (inherited) | — |  |

- **12000XP, 6000XP, XR 60, GridBOSS:** 0 = off; 1 = time windows (HR 68-73); 2 = battery voltage (HR 158/159); 3 = SOC (HR 160/161); 4 = voltage and time; 5 = SOC and time

## HR 120 b4-5: Discharge control

`stSysEnable_DischgCtrlType`. Whether the discharge limits are read as battery voltage or as SOC.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-1 | — | — | 1 | very high | 6 | 2 and 3 become 0 or 1 at boot, by battery type. Also switches the On Grid EOD row on the screen. |
| 18kPV | option | — | — | 0-3 | 0 | low | 6 | Stored, not shown. HR 179 bit 10 is the discharge page's selector. |
| 6000XP | option | 0-1 | — | 0-3 | 1 | very high | 6 | The screen follows bit 4 only. |
| XR 60 | option | — | — | 0-3 | 0 | low | 6 |  |
| GridBOSS | — | — | — | 0-3 | 0 | n/a (inherited) | — |  |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = voltage; 1 = SOC

## HR 120 b6: On-grid end of discharge based on

`stSysEnable_OnGridEODType`. By the Modbus PDF, whether the on-grid end of discharge uses SOC (HR 105) or voltage (HR 169). No screen shows it.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | 0-1 | 0 | low | 6 | Reaches the DSP; its use there is not traced. |
| 18kPV | option | — | — | 0-1 | 0 | low | 6 |  |
| 6000XP | option | — | — | 0-1 | 0 | low | 6 |  |
| XR 60 | option | — | — | 0-1 | 0 | low | 6 |  |
| GridBOSS | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = voltage; 1 = SOC

## HR 120 b7: Generator charge based on

`stSysEnable_GenChargeType`. Whether generator charging starts and stops on battery voltage or on SOC (HR 194-197).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-1 | — | — | 1 | very high | 6 |  |
| 18kPV | option | — | — | 0-1 | 0 | low | 6 | Stored, but nothing acts on it. HR 179 bit 9 makes this choice. |
| 6000XP | option | — | — | 0-1 | 1 | very high | 6 | The default is the emulated code's; the manual says voltage. |
| XR 60 | option | — | — | 0-1 | 0 | low | 6 |  |
| GridBOSS | — | — | — | 0-1 | 0 | n/a (inherited) | — | HR 179 bit 9 makes this choice. |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = voltage; 1 = SOC

## HR 120 b1-3: AC charge waits for the start threshold

`ACChargeWaitForStart`. Whether charging from the grid waits until the battery falls to the start threshold (HR 160 or HR 158). These are the Modbus PDF's ACChargeType bits, with another meaning.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | option | 0-1 | — | 0-7 | 0 | high | 6 | 2-7 act as 0. HR 179 bit 9 picks SOC or voltage. |

- **18kPV:** 0 = charge whenever below the stop limit; 1 = wait for the start threshold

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
| GridBOSS | — | — | — | 0-65535 | 0 | n/a (inherited) | — |  |

## Linked limits

The window a Modbus write accepts, with the other registers at their current values. A window starts at the
highest value on its left and ends at the lowest on its right. Registers in one group check each other, so a write can be
refused until its neighbour moves: [`write-order.md`](../write-order.md#how-a-writer-uses-this) has the order. A
*one-sided* limit is checked only when that register is written.

| group | register | 12000XP | 18kPV | 6000XP | XR 60 |
|---|---|---|---|---|---|
| soc-cutoff | HR 125 | 0 … HR 105, HR 164 | 0 … HR 105 | 0 … HR 105, HR 164 | 0 … HR 105 |
| soc-cutoff | HR 105 | 10, HR 125 … 100 | HR 125 … 90 | 10, HR 125 … 100 | HR 125 … 100 |
| soc-cutoff | HR 164 | HR 125 … 100 | — | HR 125 … 100 | — |
| volt-cutoff | HR 100 | 400 … HR 162, HR 169 | 400 … HR 169 | 400 … HR 162, HR 169 | 750 … HR 169 |
| volt-cutoff | HR 162 | 400, HR 100 … 560 | — | 400, HR 100 … 560 | — |
| volt-cutoff | HR 169 | 400, HR 100 … 580 | 400, HR 100 … 560 | 400, HR 100 … 580 | HR 100 … 1180 |
| ac-chg-volt | HR 158 | 384 … HR 159, 570 | 400 … HR 159 - 20 | 384 … HR 159, 570 | 750 … HR 159 - 50 |
| ac-chg-volt | HR 159 | 480, HR 158 … 590 | HR 158 + 20 … 590 | 480, HR 158 … 590 | HR 158 + 50 … 1180 |
| ac-chg-soc | HR 160 | 1 … HR 161, 90 | 0 … HR 67 - 1 | 1 … HR 161, 90 | 0 … HR 67 - 1, 90 |
| ac-chg-soc | HR 161 | 20, HR 160 … 100 | — | 20, HR 160 … 100 | — |
| gen-chg-volt | HR 194 | 384 … HR 195, 570 | 400 … HR 195 - 20 | 384 … HR 195, 570 | 750 … HR 195 - 50 |
| gen-chg-volt | HR 195 | 480, HR 194 … 590 | HR 194 + 20 … 590 | 480, HR 194 … 590 | HR 194 + 50 … 1180 |
| gen-chg-soc | HR 196 | 1 … HR 197, 90 | 0 … HR 197 - 1 | 1 … HR 197, 90 | 0 … HR 197 - 1 |
| gen-chg-soc | HR 197 | 20, HR 196 … 100 | HR 196 + 1 … 100 | 20, HR 196 … 100 | HR 196 + 1 … 100 |
| smart-load-volt | HR 214 | 400 … HR 213 - 20 | 400 … HR 213 - 20 | 400 … HR 213 - 20 | 750 … HR 213 - 50 |
| smart-load-volt | HR 213 | HR 214 + 20 … 590 | HR 214 + 20 … 590 | HR 214 + 20 … 590 | HR 214 + 50 … 1180 |
| smart-load-soc | HR 216 | 0 … HR 215 - 5 | 0 … HR 215 - 5 | 0 … HR 215 - 5 | 0 … HR 215 - 5 |
| smart-load-soc | HR 215 | HR 216 + 5 … 100 | HR 216 + 5 … 100 | HR 216 + 5 … 100 | HR 216 + 5 … 100 |
| ac-couple-soc | HR 220 | 0 … HR 221, 100 | — | 0 … HR 221, 100 | — |
| ac-couple-soc | HR 221 | HR 220 … 101 | — | HR 220 … 101 | — |
| ac-couple-volt | HR 222 | 400 … HR 223, 580 | — | 400 … HR 223, 580 | 750 … HR 223 - 50 |
| ac-couple-volt | HR 223 | HR 222 … 590 | — | HR 222 … 590 | HR 222 + 50 … 1180 |
| float | HR 144 | — | 500 … HR 99, 580 | — | 800 … HR 99 |
| float | HR 99 | — | 500, HR 144 … 590 | — | HR 144 … 1180 |
| ac-chg-soc | HR 67 | — | HR 160 + 1 … 100 | — | HR 160 + 1 … 100 |
| grid-uv | HR 37 | — | 0 … HR 33 | — | 0 … HR 33 |
| grid-uv | HR 33 | — | HR 37 … HR 29 | — | HR 37 … HR 29 |
| grid-uv | HR 29 | — | HR 33 … 2299 | — | HR 33 … 2299 |
| grid-ov | HR 30 | — | 2301 … HR 34 | — | 2301 … HR 34 |
| grid-ov | HR 34 | — | HR 30 … HR 38 | — | HR 30 … HR 38 |
| grid-ov | HR 38 | — | HR 34 … 3200 | — | HR 34 … 3200 |
| grid-uf | HR 50 | — | 4500 … HR 46 | — | 4500 … HR 46 |
| grid-uf | HR 46 | — | HR 50 … HR 42 | — | HR 50 … HR 42 |
| grid-uf | HR 42 | — | HR 46 … 5999 | — | HR 46 … 5999 |
| grid-of | HR 43 | — | 5001 … HR 47 | — | 5001 … HR 47 |
| grid-of | HR 47 | — | HR 43 … HR 51 | — | HR 43 … HR 51 |
| grid-of | HR 51 | — | HR 47 … 6700 | — | HR 47 … 6700 |
| ovf-derate | HR 115 | — | 5001 … HR 124 - 1 | — | 5001 … HR 124 - 1 |
| ovf-derate | HR 124 | — | HR 115 + 1 … 6700 | — | HR 115 + 1 … 6700 |
| uvf-derate | HR 135 | — | 0 … HR 134 | — | 0 … HR 134 |
| uvf-derate | HR 134 | — | HR 135 … 6000 | — | HR 135 … 6000 |
| dischg-start | HR 117 | — | 0 … HR 116 - 1 | — | 0 … HR 116 - 1 |
| dischg-start | HR 116 | — | HR 117 + 1 … 65535 | — | HR 117 + 1 … 65535 |
| volt-watt | HR 181 | — | 2520 … HR 182 - 24 | — | 2520 … HR 182 - 24 |
| volt-watt | HR 182 | — | HR 181 + 24 … 2640 | — | HR 181 + 24 … 2640 |
| one-sided | HR 144 | 480 … HR 99, 580 | — | 480 … HR 99, 580 | — |
| one-sided | HR 207 | — | HR 105 + 1 … 100 | — | HR 105 + 1 … 100 |
| one-sided | HR 218 | — | HR 105 + 1 … 100 | — | HR 105 … 100 |
| one-sided | HR 208 | — | HR 169 + 1 … 590 | — | HR 169 + 1 … 1180 |
| one-sided | HR 219 | — | HR 169 + 1 … 590 | — | HR 169 + 1 … 1180 |
| one-sided | HR 221 | — | HR 220 + 1 … 255 | — | HR 220 + 1 … 255 |
| one-sided | HR 223 | — | HR 222 + 20 … 800 | — | — |
| one-sided | HR 118 | — | 400 … HR 99 - 21 | — | HR 100 … HR 99 - 21 |
