# Settings

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.

Ranges and defaults are raw register values. *Screen* is what the inverter's own screen offers, *manual* what
its manual allows, *write* what a Modbus write accepts. *Boot* is what survives a restart, and *pdf* what the Modbus PDF says. A control should offer the strictest. *Order* is the tranche in [`write-order.md`](../write-order.md).

## HR 0: Model code, low word

`ModelLow`. Low half of the 32-bit model code. Screens show the code in hex. The bit fields are listed separately.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | hex | — | — | — | 0x9ac0 | high | 1 | Writes are checked field by field. A change of battery type or power rating rewrites other settings, so write it first. |
| 18kPV | hex | — | — | — | 0xc0 | high | 1.2 | Writes are checked field by field. |
| 6000XP | hex | — | — | — | 0x9a80 | high | 1 | Writes are checked field by field. A change of battery type or power rating rewrites other settings, so write it first. |
| XR 60 | hex | — | — | — | 0x0 | low | 1.1 |  |
| GridBOSS | hex | — | — | — | 0x0 | low | — | Refused with bits 8-9 = 3. An accepted write asks for a restart, so don't write it from a config. |

## HR 0 b0-4: Grid-protection default

`GridDefaultSel`. Which set of grid-protection defaults the unit loads. The name is ours.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | 0-16 | 0 | medium | 1 | 8 loads set A, anything else set B. |
| 18kPV | — | — | — | 0-20 | 0 | — | 1.2 | Only 0-4 when HR 1 bit 3 is set. |
| 6000XP | option | — | — | 0-16 | 0 | low | 1 |  |
| XR 60 | option | — | — | 0-31 | 0 | low | 1.1 |  |
| GridBOSS | option | — | — | 0-20 | 0 | low | — | Only 0-4 when HR 1 bit 3 is set. |

## HR 0 b5-7: Power-rating code

`PowerRatingCode`. Which rated power the unit uses. The name is ours.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | 1-7 | 6 | medium | 1 | It also sets the current limits in HR 101 and HR 102. |
| 18kPV | option | — | — | — | 6 | medium | 1.2 |  |
| 6000XP | option | — | — | 1-7 | 4 | low | 1 |  |
| XR 60 | option | — | — | 0-7 | 0 | low | 1.1 |  |
| GridBOSS | — | — | — | 0-7 | 0 | — | — |  |

## HR 0 b8-9: Battery type

`BatteryType`. The kind of battery.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-2 | — | 0-2 | 2 | high | 1 | A change reloads the battery defaults. 3 is refused. |
| 18kPV | option | 0-2 | — | 0-2 | 0 | high | 1.2 | A change loads no defaults. 3 is refused. |
| 6000XP | option | 0-2 | — | 0-2 | 2 | high | 1 | A change reloads HR 99, 120, 147 and 204. 3 is refused. |
| XR 60 | option | — | — | 0-3 | 0 | low | 1.1 | The firmware uses the BMS data only at 2 or more. |
| GridBOSS | option | — | — | 0-2 | 0 | — | — |  |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = No battery; 1 = Lead-acid; 2 = Lithium

## HR 0 b10-14: Lithium battery brand

`LithiumType`. The brand of the lithium battery, which picks the protocol to talk to it. The names of the codes differ between sources.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-23 | — | 0-31 | 6 | high | 1 | When HR 0 bits 8-9 = 2. These are the screen's names. The manual says 1 for EG4 batteries. |
| 18kPV | option | — | — | 0-31 | 0 | high | 1.2 | When HR 0 bits 8-9 = 2. The manual says 1 for EG4 batteries. |
| 6000XP | option | — | — | 0-31 | 6 | high | 1 | When HR 0 bits 8-9 = 2. Which brand each number means is uncertain: the manual gives both 0 and 1 for EG4. |
| XR 60 | option | — | — | 0-31 | 0 | low | 1.1 | When HR 0 bits 8-9 = 2. |
| GridBOSS | — | — | — | 0-31 | 0 | — | — | When HR 0 bits 8-9 = 2. |

- **12000XP:** 0 = Standard; 1 = HinaESS; 2 = Pylon; 3 = Enopte; 4 = MSUN; 5 = GSL1; 6 = Lux; 7 = Aobo; 8 = Dyness; 9 = Stealth; 10 = TeLongMei; 11 = Merit; 12 = BYD; 13 = SHINWA; 14 = WeCo; 15 = Murata; 16 = BITek; 17 = OKSolar; 18 = GW; 19 = Beta; 20 = Revov; 21 = BeebeeJ; 22 = Naxin; 23 = Soltaro

## HR 0 b10-14: Lead-acid capacity

`LeadAcidCapacity`. The capacity of the lead-acid battery. Custom takes it from HR 147.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | 0-31 | 6 | high | 1 | When HR 0 bits 8-9 = 1. |
| 18kPV | — | — | — | — | — | low | 1.2 | When HR 0 bits 8-9 = 1. Not used for this here: the capacity is HR 204. |
| 6000XP | option | — | — | 0-31 | 6 | high | 1 | When HR 0 bits 8-9 = 1. |
| XR 60 | option | — | — | 0-31 | 0 | low | 1.1 | When HR 0 bits 8-9 = 1. No use of these bits for lead-acid was traced. |
| GridBOSS | — | — | — | 0-31 | 0 | — | — | When HR 0 bits 8-9 = 1. |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = 50 Ah; 1 = 100 Ah; 2 = 150 Ah; 3 = 200 Ah; 4 = 250 Ah; 5 = 300 Ah; 6 = 350 Ah; 7 = 400 Ah; 8 = 450 Ah; 9 = 500 Ah; 10 = 550 Ah; 11 = 600 Ah; 12 = 650 Ah; 13 = 700 Ah; 14 = 750 Ah; 15 = 800 Ah; 16 = 850 Ah; 17 = 900 Ah; 18 = 950 Ah; 19 = 1000 Ah; 20 = 1050 Ah; 21 = 1100 Ah; 22 = 1150 Ah; 23 = 1200 Ah; 24 = 1250 Ah; 25 = 1300 Ah; 26 = 1350 Ah; 27 = 1400 Ah; 28 = 1450 Ah; 29 = 1500 Ah; 30 = 1550 Ah; 31 = Custom

## HR 0 b15: Model code, bit 15

`ModelLow_b15`. A bit of unknown meaning. The name is ours.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-1 | 1 | low | 1 | Set by the defaults. Nothing reads it. |
| 18kPV | — | — | — | 0-1 | 0 | — | 1.2 |  |
| 6000XP | — | — | — | 0-1 | 1 | low | 1 |  |
| XR 60 | — | — | — | 0-1 | 0 | low | 1.1 |  |
| GridBOSS | — | — | — | 0-1 | 0 | — | — |  |

## HR 1: Model code, high word

`ModelHigh`. High half of the 32-bit model code. Screens show the code in hex. The bit fields are listed separately.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | hex | — | — | 0-65535 | 0xb | high | 1 |  |
| 18kPV | hex | — | — | 0-65535 | 0x0 | high | 1.1 |  |
| 6000XP | hex | — | — | 0-65535 | 0xb | high | 1 |  |
| XR 60 | hex | — | — | 0-65535 | 0x0 | low | 6 |  |
| GridBOSS | hex | — | — | 0-65535 | 0x0 | low | — |  |

## HR 1 b0: Meter or CT

`AFCIPollEn`. Whether the unit measures the grid with a meter or with CTs, or on some models whether it polls the arc-fault board. The name is ours.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | 0-1 | 1 | medium | 1 | Gates the poll of the arc-fault board on UART4. A hidden screen label calls it Measurement: 0 Meter, 1 CT. |
| 18kPV | option | — | — | 0-1 | 0 | high | 1.1 |  |
| 6000XP | option | — | — | 0-1 | 1 | low | 1 |  |
| XR 60 | option | — | — | 0-1 | 0 | low | 6 |  |
| GridBOSS | — | — | — | 0-1 | 0 | — | — |  |

- **18kPV:** 0 = Meter; 1 = CT

## HR 1 b1-2: Meter brand

`MeterBrand`. The brand of the grid meter.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-3 | 1 | low | 1 | Only the UART4 task reads it. What it means here isn't traced. |
| 18kPV | option | — | — | 0-3 | 0 | high | 1.1 | 2 and 3 have no name. |
| 6000XP | — | — | — | 0-3 | 1 | low | 1 | What it means here isn't traced. |
| XR 60 | option | — | — | 0-3 | 0 | low | 6 | What it means here isn't traced. |
| GridBOSS | — | — | — | 0-3 | 0 | — | — |  |

- **18kPV:** 0 = Eastron; 1 = WattNode

## HR 1 b3: Model code, bit 19

`ModelHigh_b3`. What it does differs by model. The name is ours.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-1 | 1 | low | 1 | Nothing reads it. |
| 18kPV | — | — | — | 0-1 | 0 | — | 1.1 | Limits the values that HR 0 bits 0-4 take. |
| 6000XP | — | — | — | 0-1 | 1 | medium | 1 | Selects split-phase UPS readings (IR 127-130) instead of single ones (IR 20 and 24). |
| XR 60 | — | — | — | 0-1 | 0 | low | 6 |  |
| GridBOSS | — | — | — | 0-1 | 0 | low | — | Limits the values that HR 0 bits 0-4 take. |

## HR 1 b15: Model code, bit 31

`ModelHigh_b15`. A bit of unknown meaning. The name is ours.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-1 | 0 | low | 1 | Cleared at every boot. It looks like a test mode. |
| 18kPV | — | — | — | 0-1 | 0 | — | 1.1 |  |
| 6000XP | — | — | — | 0-1 | 0 | low | 1 | Lights an unnamed icon. |
| XR 60 | — | — | — | 0-1 | 0 | low | 6 |  |
| GridBOSS | — | — | — | 0-1 | 0 | — | — |  |

## HR 2: Serial number

`SN`. The unit's serial number: ten ASCII characters, two per register, the first in the low byte. Treat it as private, and as plain text: nothing uses the meaning of the characters.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | ASCII | — | — | — | — | very high | — | Takes only one 0x10 write of all five registers, with the characters 0-9, A-Z and a-z. |
| 18kPV | ASCII | — | — | 0-65535 | 0 | very high | 6 |  |
| 6000XP | ASCII | — | — | read-only | — | very high | — |  |
| XR 60 | ASCII | — | — | any value; not stored | 0 | low | — |  |
| GridBOSS | ASCII | — | — | 0-65535 | — | high | — |  |

## HR 7: Firmware family

`FWCode`. Four ASCII characters, two per register, the first in the low byte. It is the part of the firmware version before the dash. The name is ours.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | ASCII | — | — | read-only | — | high | — | ceaa. |
| 18kPV | ASCII | — | — | read-only | — | high | — | FAAB. |
| 6000XP | ASCII | — | — | read-only | — | high | — | ccaa. |
| XR 60 | ASCII | — | — | any value; not stored | — | medium | — |  |
| GridBOSS | ASCII | — | — | read-only | — | high | — | IAAB. |

## HR 9 b0-7: Safety CPU firmware version

`SlaveVer`. Firmware version of the redundant (safety) CPU.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | n/a (not served) | — |  |
| 18kPV | — | — | — | read-only | 0 | medium | — | 0 in emulation. |
| 6000XP | — | — | — | read-only | 0 | high | — |  |
| XR 60 | — | — | — | any value; not stored | — | low | — |  |
| GridBOSS | — | — | — | read-only | 0 | n/a (unused) | — |  |

## HR 9 b8-15: ARM firmware version

`ComVer`. Firmware version of the communication CPU (ARM), a constant of each build. It decides the unit of HR 176.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | hex | — | — | read-only | 0x7 | medium | — |  |
| 18kPV | hex | — | — | read-only | 0x1b | medium | — |  |
| 6000XP | hex | — | — | read-only | 0x12 | high | — |  |
| XR 60 | hex | — | — | any value; not stored | — | medium | — |  |
| GridBOSS | hex | — | — | read-only | 0x16 | medium | — |  |

## HR 10 b0-7: DSP firmware version

`CntlVer`. Firmware version of the control CPU (DSP). Screens show it as two hex digits at the end of the version.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | read-only | 0 | high | — | Relayed from the DSP by the safety CPU. |
| 18kPV | — | — | — | read-only | — | high | — |  |
| 6000XP | — | — | — | read-only | 0 | high | — |  |
| XR 60 | — | — | — | any value; not stored | — | low | — |  |
| GridBOSS | — | — | — | read-only | 0 | n/a (unused) | — |  |

## HR 10 b8-15: Firmware version code

`FWVer`. A constant 1 of unknown meaning. No screen shows it.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | read-only | 1 | low | — |  |
| 18kPV | — | — | — | read-only | 1 | low | — |  |
| 6000XP | — | — | — | read-only | 1 | low | — |  |
| XR 60 | — | — | — | any value; not stored | — | low | — |  |
| GridBOSS | — | — | — | read-only | 1 | low | — |  |

## HR 11 b0: Clear the energy counters

`ResetSetting_EnergyRecordClr`. Clears the energy counters and the running time. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | write-only command | — | low | 0 cmd | What it does here isn't traced. |
| 18kPV | command | — | — | write-only command | — | medium | 0 cmd | The register reads 1. |
| 6000XP | command | — | — | write-only command | — | medium | 0 cmd |  |
| XR 60 | command | — | — | write-only command | — | low | 0 cmd |  |
| GridBOSS | command | — | — | write-only command | — | medium | — |  |

## HR 11 b1: Restore default settings

`ResetSetting_AlltoDefault`. Puts all settings back to their defaults. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | write-only command | — | high | 0 cmd |  |
| 18kPV | command | — | — | write-only command | — | high | 0 cmd |  |
| 6000XP | command | — | — | write-only command | — | high | 0 cmd |  |
| XR 60 | command | — | — | write-only command | — | medium | 0 cmd |  |
| GridBOSS | command | — | — | write-only command | — | medium | — |  |

## HR 11 b2: Reset the correction coefficients

`ResetSetting_AdjRatioClr`. Puts the measurement corrections back to 1.0. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | write-only command | — | low | 0 cmd | What it does here isn't traced. |
| 18kPV | command | — | — | write-only command | — | medium | 0 cmd |  |
| 6000XP | command | — | — | write-only command | — | medium | 0 cmd |  |
| XR 60 | command | — | — | write-only command | — | low | 0 cmd |  |
| GridBOSS | command | — | — | write-only command | — | low | — |  |

## HR 11 b3: Clear the fault record

`ResetSetting_FaultRecordClr`. Clears the fault record. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | write-only command | — | low | 0 cmd | What it does here isn't traced. |
| 18kPV | command | — | — | write-only command | — | medium | 0 cmd | Keeps the alarm record. |
| 6000XP | command | — | — | write-only command | — | medium | 0 cmd | Clears the warning history too. |
| XR 60 | command | — | — | write-only command | — | low | 0 cmd |  |
| GridBOSS | command | — | — | write-only command | — | low | — |  |

## HR 11 b4: Clear offline monitoring records

`ResetSetting_MonitorData`. Clears the offline monitoring records, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | write-only command | — | low | 0 cmd | What it does here isn't traced. |
| 18kPV | command | — | — | write-only command | — | low | 0 cmd | What it does here isn't traced. |
| 6000XP | command | — | — | write-only command | — | n/a (unused) | 0 cmd |  |
| XR 60 | command | — | — | write-only command | — | low | 0 cmd |  |
| GridBOSS | command | — | — | write-only command | — | — | — |  |

## HR 11 b5: Turn on the BMS charge switch

`ResetSetting_BMSChgSWOn`. Asks the BMS to turn on its charge switch, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | write-only command | — | low | 0 cmd | What it does here isn't traced. |
| 18kPV | command | — | — | write-only command | — | low | 0 cmd | What it does here isn't traced. |
| 6000XP | command | — | — | write-only command | — | n/a (unused) | 0 cmd |  |
| XR 60 | command | — | — | write-only command | — | low | 0 cmd |  |
| GridBOSS | command | — | — | write-only command | — | — | — |  |

## HR 11 b6: Turn on the BMS discharge switch

`ResetSetting_BMSDischgSWOn`. Asks the BMS to turn on its discharge switch, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | write-only command | — | low | 0 cmd | What it does here isn't traced. |
| 18kPV | command | — | — | write-only command | — | low | 0 cmd | What it does here isn't traced. |
| 6000XP | command | — | — | write-only command | — | n/a (unused) | 0 cmd |  |
| XR 60 | command | — | — | write-only command | — | low | 0 cmd |  |
| GridBOSS | command | — | — | write-only command | — | — | — |  |

## HR 11 b7: Restart

`ResetSetting_InvReboot`. Restarts the unit. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | write-only command | — | high | 0 cmd |  |
| 18kPV | command | — | — | write-only command | — | very high | 0 cmd |  |
| 6000XP | command | — | — | write-only command | — | high | 0 cmd |  |
| XR 60 | command | — | — | write-only command | — | low | 0 cmd |  |
| GridBOSS | command | — | — | write-only command | — | medium | — |  |

## HR 11 b8-15: Reserved

`ResetSetting_rsvd`. Reserved.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | write-only command | — | low | 0 cmd |  |
| 18kPV | — | — | — | write-only command | — | low | 0 cmd |  |
| 6000XP | — | — | — | write-only command | — | n/a (unused) | 0 cmd |  |
| XR 60 | — | — | — | write-only command | — | low | 0 cmd |  |
| GridBOSS | — | — | — | write-only command | — | — | — |  |

## HR 12 b0-7: Clock: year

`Time_Year`. Year minus 2000. Set the six clock bytes together, with one 0x10 write.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 year | — | — | —; pdf 17-255 | 20 | very high | 6 |  |
| 18kPV | 1 year | — | — | 19-255 | — | very high | 6 |  |
| 6000XP | 1 year | — | — | 20-255 | 20 | very high | 6 |  |
| XR 60 | 1 year | — | — | 19-255 | 17 | medium | 6 |  |
| GridBOSS | 1 year | — | — | 19-255 | 17 | high | — |  |

## HR 12 b8-15: Clock: month

`Time_Month`. Month. Set the six clock bytes together, with one 0x10 write.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 month | — | — | —; pdf 1-12 | 1 | very high | 6 |  |
| 18kPV | 1 month | — | — | 1-12 | — | very high | 6 |  |
| 6000XP | 1 month | — | — | 1-12 | 1 | very high | 6 |  |
| XR 60 | 1 month | — | — | 1-12 | 1 | medium | 6 |  |
| GridBOSS | 1 month | — | — | 1-12 | 1 | high | — |  |

## HR 13 b0-7: Clock: day

`Time_Date`. Day of the month. Set the six clock bytes together, with one 0x10 write.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 day | — | — | —; pdf 1-31 | — | very high | 6 |  |
| 18kPV | 1 day | — | — | 1-31 | — | very high | 6 |  |
| 6000XP | 1 day | — | — | 1-31 | 1 | very high | 6 |  |
| XR 60 | 1 day | — | — | 1-31 | 1 | medium | 6 |  |
| GridBOSS | 1 day | — | — | 1-31 | 1 | high | — |  |

## HR 13 b8-15: Clock: hour

`Time_Hour`. Hour. Set the six clock bytes together, with one 0x10 write.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | —; pdf 0-23 | — | very high | 6 |  |
| 18kPV | 1 h | — | — | 0-23 | — | very high | 6 |  |
| 6000XP | 1 h | — | — | 0-23 | 0 | very high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | 0 | medium | 6 |  |
| GridBOSS | 1 h | — | — | 0-23 | 0 | high | — |  |

## HR 14 b0-7: Clock: minute

`Time_Minute`. Minute. Set the six clock bytes together, with one 0x10 write.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | —; pdf 0-59 | — | very high | 6 |  |
| 18kPV | 1 min | — | — | 0-59 | — | very high | 6 |  |
| 6000XP | 1 min | — | — | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | 1 min | — | — | 0-59 | 0 | high | — |  |

## HR 14 b8-15: Clock: second

`Time_Second`. Second. Set the six clock bytes together, with one 0x10 write.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 s | — | — | —; pdf 0-59 | — | very high | 6 |  |
| 18kPV | 1 s | — | — | 0-59 | — | very high | 6 |  |
| 6000XP | 1 s | — | — | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 s | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | 1 s | — | — | 0-59 | 0 | high | — |  |

## HR 15: Modbus address

`ComAddr`. The unit's own Modbus address. After a write it answers at the new one.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-150; boot 1-150 | 1 | medium | 6 | A 0 becomes 1 at boot. |
| 18kPV | — | — | — | 0-150 | — | very high | 6 |  |
| 6000XP | — | — | — | 0-150 | 1 | medium | 6 |  |
| XR 60 | — | — | — | 0-150 | 1 | medium | 6 |  |
| GridBOSS | — | — | — | 0-150 | 1 | medium | — |  |

## HR 16: Display language

`Language`. Language of the display, by the Modbus PDF. Nothing that was traced reads it, and the names of the codes are unproven.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | —; boot 0-5 | 1 | low | — |  |
| 18kPV | option | — | — | 0-1 | — | medium | 6 |  |
| 6000XP | option | — | — | read-only | 1 | low | — |  |
| XR 60 | option | — | — | 0-1 | 0 | low | 6 |  |
| GridBOSS | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = English; 1 = German

## HR 20: PV input mode

`PVInputModel`. How the PV inputs are wired.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0, 3, 4 | — | 0-7; boot 0, 3, 4 | 4 | high | 6 | Any other value becomes 4 at boot. |
| 18kPV | option | — | — | 0-7 | — | medium | 6 |  |
| 6000XP | option | 0, 3, 4 | — | 0-4 | 4 | very high | 6 | The screen shows other values as blank. |
| XR 60 | option | — | — | 0-7 | 0 | low | 6 | The names are the Modbus PDF's. No value was seen to change anything. |

- **12000XP, 6000XP:** 0 = DC source input; 3 = both MPPTs on one string; 4 = two separate strings
- **18kPV, XR 60:** 0 = No PV; 1 = PV1 only; 2 = PV2 only; 3 = PV3 only; 4 = PV1 and PV2 separate; 5 = PV1 and PV3 separate; 6 = PV2 and PV3 separate; 7 = PV1, PV2 and PV3 separate

## HR 21 b0: Off-grid (EPS) output

`FuncEn_EPSEn`. Enables the backup output.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | 0-1 | 0 | very high | 3.4 |  |
| 6000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| XR 60 | bool | — | — | 0-1 | 1 | medium | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 21 b1: Over-frequency derating

`FuncEn_OVFLoadDerateEn`. Lowers the power at high grid frequency, by the Modbus PDF.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | 0-1 | 0 | low | 6 | Reaches the DSP. Its effect isn't traced. |
| 18kPV | bool | — | — | 0-1 | 0 | low | 3.4 |  |
| 6000XP | bool | — | — | 0-1 | 0 | low | 6 |  |
| XR 60 | bool | — | — | 0-1 | 0 | medium | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 21 b2: Demand response (DRMS)

`FuncEn_DRMSEn`. Enables demand response, by the Modbus PDF.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | 0-1 | 0 | low | 3.4 |  |
| 6000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| XR 60 | bool | — | — | 0-1 | 1 | low | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 21 b3: Low-voltage ride-through

`FuncEn_LVRTEn`. Enables low-voltage ride-through, by the Modbus PDF.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | 0-1 | 0 | low | 3.4 |  |
| 6000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| XR 60 | bool | — | — | 0-1 | 0 | medium | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 21 b4: Anti-islanding

`FuncEn_AntiIslandEn`. Enables anti-islanding protection, by the Modbus PDF.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | 0-1 | 0 | low | 6 | Reaches the DSP. Its effect isn't traced. |
| 18kPV | bool | — | — | 0-1 | 0 | low | 3.4 |  |
| 6000XP | bool | — | — | 0-1 | 0 | low | 6 |  |
| XR 60 | bool | — | — | 0-1 | 1 | medium | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 21 b5: Neutral detection

`FuncEn_NeutralDetectEn`. Enables the check of the neutral or ground connection, by the Modbus PDF.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | 0-1 | 0 | low | 3.4 |  |
| 6000XP | bool | — | — | 0-1 | 0 | low | 6 |  |
| XR 60 | bool | — | — | 0-1 | 0 | medium | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 21 b6: Soft start on the grid

`FuncEn_GridOnPowerSSEn`. Raises the power slowly after connecting to the grid, by the Modbus PDF.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | 0-1 | 0 | low | 6 | Reaches the DSP. Its effect isn't traced. |
| 18kPV | bool | — | — | 0-1 | 0 | low | 3.4 |  |
| 6000XP | bool | — | — | 0-1 | 0 | low | 6 |  |
| XR 60 | bool | — | — | 0-1 | 1 | medium | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 21 b7: AC charging

`FuncEn_ACChargeEn`. Lets the grid charge the battery.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | n/a (unused) | 6 | HR 120 bits 1-3 decide it instead. |
| 18kPV | bool | — | — | 0-1 | 0 | very high | 3.4 |  |
| 6000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| XR 60 | bool | — | — | 0-1 | 0 | medium | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 21 b8: Seamless off-grid switching

`FuncEn_SWSeamlesslyEn`. Switches to backup output without a gap when the grid fails.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | 0-1 | 0 | very high | 3.4 |  |
| 6000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| XR 60 | bool | — | — | 0-1 | 0 | medium | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 21 b9: Normal or standby

`FuncEn_SetToStandby`. The run state.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | 0-1; boot 1-1 | 1 | very high | 6 | Standby doesn't survive a restart. |
| 18kPV | option | — | — | 0-1 | 1 | very high | 3.4 |  |
| 6000XP | option | — | — | 0-1 | 1 | high | 6 |  |
| XR 60 | option | — | — | 0-1 | 1 | medium | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 1 | n/a (inherited) | — | Every boot sets it back to 1, and it has no effect. |

- **12000XP:** 1 = Normal
- **18kPV, 6000XP, XR 60, GridBOSS:** 0 = Standby; 1 = Normal

## HR 21 b10: Forced discharge

`FuncEn_ForcedDischgEn`. Enables forced discharge in its time windows (HR 82-89).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | 0-1 | 0 | low | 6 | Reaches the DSP, but its time windows aren't served here. If bits 10 and 11 are both set, a restart clears both. |
| 18kPV | bool | — | — | 0-1 | 0 | very high | 3.4 |  |
| 6000XP | bool | — | — | 0-1 | 0 | low | 6 | Setting it reads back 0. |
| XR 60 | bool | — | — | 0-1 | 0 | medium | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 21 b11: PV charge priority

`FuncEn_ForcedChgEn`. Charges the battery from PV first. The Modbus PDF calls it forced charging.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | 0-1 | 0 | low | 6 | Reaches the DSP, which never acts on it. PV priority is AC First here (HR 152-157). |
| 18kPV | bool | — | — | 0-1 | 0 | high | 3.4 |  |
| 6000XP | bool | — | — | 0-1 | 0 | low | 6 | Reaches the DSP, which never acts on it. PV priority is AC First here (HR 152-157). |
| XR 60 | bool | — | — | 0-1 | 0 | medium | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 21 b12: PV insulation check

`FuncEn_ISOEn`. Checks the insulation resistance of the PV strings.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | 0-1 | 0 | very high | 6 |  |
| 18kPV | bool | — | — | 0-1 | 0 | low | 3.4 |  |
| 6000XP | bool | — | — | 0-1 | 0 | high | 6 |  |
| XR 60 | bool | — | — | 0-1 | 1 | medium | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 21 b13: Ground-fault detection

`FuncEn_GFCIEn`. Enables ground-fault (GFCI) detection, by the Modbus PDF.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | 0-1 | 0 | low | 6 | Reaches the DSP. Its effect isn't traced. |
| 18kPV | bool | — | — | 0-1 | 0 | low | 3.4 |  |
| 6000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| XR 60 | bool | — | — | 0-1 | 1 | medium | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 21 b14: DC-injection check

`FuncEn_DCIEn`. Enables the DC-injection check, by the Modbus PDF.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | 0-1 | 0 | low | 3.4 |  |
| 6000XP | bool | — | — | — | — | n/a (unused) | 6 |  |
| XR 60 | bool | — | — | 0-1 | 1 | medium | 3.4 |  |
| GridBOSS | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 21 b15: Export to grid

`FuncEn_FeedInGridEn`. Allows export to the grid.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | 0-1 | 0 | low (user override) | 6 | Not published: the owner's decision. Grid defaults 1 and 5 clear it. |
| 18kPV | bool | — | — | 0-1 | 0 | very high | 3.4 | Clearing it zeroes HR 103. |
| 6000XP | bool | — | — | 0-1 | 0 | low (user override) | 6 | Not published: the owner's decision. |
| XR 60 | bool | — | — | 0-1 | 1 | medium | 3.4 | Clearing it zeroes HR 103. |
| GridBOSS | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 22: PV start voltage

`StartPVVolt`. The PV voltage at which the unit starts to use PV.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | 1400-4500; pdf 900-5000 | — | very high | 6 |  |
| XR 60 | 0.1 V | — | — | 1000-3700 | 1200 | medium | 6 |  |
| GridBOSS | — | — | — | 1400-4500 | 1400 | n/a (inherited) | — |  |

## HR 23: Grid connect delay

`ConnectTime`. How long the grid must stay within its limits (HR 25-28) before the unit first connects.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 s | — | — | 1-255 | 30 | n/a (unused) | 6 |  |
| 18kPV | 1 s | — | 30-600 | 0-600; pdf 30-600 | — | high | 6 |  |
| 6000XP | 1 s | — | — | 1-255 | 0 | low (user override) | 6 | Only newer firmware uses it, with grid default 3 or 4. Not published: the owner's decision. |
| XR 60 | 1 s | — | — | 0-600 | 30 | medium | 6 |  |
| GridBOSS | — | — | — | 0-600 | 300 | n/a (inherited) | — |  |

## HR 24: Grid reconnect delay

`ReconnectTime`. How long the unit waits after a grid trip before it connects again.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 s | — | — | 1-255 | 60 | n/a (unused) | 6 |  |
| 18kPV | 1 s | — | 0-600 | 0-3600; pdf 0-900 | — | very high | 6 |  |
| 6000XP | 1 s | — | — | 1-255 | 60 | low (user override) | 6 | Only newer firmware uses it, with grid default 3 or 4. Not published: the owner's decision. |
| XR 60 | 1 s | — | — | 0-3600 | 30 | medium | 6 |  |
| GridBOSS | 1 s | — | — | 0-3600 | 300 | high | — |  |

## HR 25: Grid connect voltage, low

`GridVoltConnLow`. The grid voltage must be above this for the unit to connect.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | 0-2299 | 1955 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | 0-2299 | 1920 | high | 6 |  |
| 6000XP | 0.1 V | — | — | 0-2299 | 1955 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | 0-2299 | 1920 | medium | 6 |  |
| GridBOSS | — | — | — | 0-2399 | 2200 | n/a (inherited) | — |  |

## HR 26: Grid connect voltage, high

`GridVoltConnHigh`. The grid voltage must be below this for the unit to connect.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | 2301-2999 | 2530 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | 2301-3200 | 2600 | high | 6 |  |
| 6000XP | 0.1 V | — | — | 2301-2999 | 2530 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | 2301-3200 | 2600 | medium | 6 |  |
| GridBOSS | — | — | — | 2401-3200 | 2520 | n/a (inherited) | — |  |

## HR 27: Grid connect frequency, low

`GridFreqConnLow`. The grid frequency must be above this for the unit to connect.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | 4501-5999 | 4700 | n/a (unused) | 6 |  |
| 18kPV | 0.01 Hz | — | — | 4500-5999 | 4750 | high | 6 |  |
| 6000XP | 0.01 Hz | — | — | 4501-5999 | 4700 | n/a (unused) | 6 |  |
| XR 60 | 0.01 Hz | — | — | 4500-4999 | 4750 | medium | 6 |  |
| GridBOSS | — | — | — | 4500-5999 | 5950 | n/a (inherited) | — |  |

## HR 28: Grid connect frequency, high

`GridFreqConnHigh`. The grid frequency must be below this for the unit to connect.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | 5001-6499 | 5050 | n/a (unused) | 6 |  |
| 18kPV | 0.01 Hz | — | — | 5001-6700 | 5150 | high | 6 |  |
| 6000XP | 0.01 Hz | — | — | 5001-6499 | 5050 | n/a (unused) | 6 |  |
| XR 60 | 0.01 Hz | — | — | 5001-6700 | 5150 | medium | 6 |  |
| GridBOSS | — | — | — | 5001-6700 | 6010 | n/a (inherited) | — |  |

## HR 29: Grid under-voltage trip point, level 1

`GridVoltLimit1Low`. The unit trips when the voltage stays below this for the level 1 trip time (HR 31).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | 0-2299 | 1955 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | 0-2299 | 1840 | very high | 4 grid-uv | Follows HR 33: see Linked limits. |
| 6000XP | 0.1 V | — | — | 0-2299 | 1955 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | 0-2299 | 1840 | medium | 4 grid-uv | Follows HR 33: see Linked limits. |
| GridBOSS | 0.1 V | — | — | 1200-2399 | 2112 | medium | — | The range is with the defaults loaded. |

## HR 30: Grid over-voltage trip point, level 1

`GridVoltLimit1High`. The unit trips when the voltage stays above this for the level 1 trip time (HR 32).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | 2301-2999 | 2530 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | 2301-3200 | 2645 | very high | 4 grid-ov | Follows HR 34: see Linked limits. |
| 6000XP | 0.1 V | — | — | 2301-2999 | 2530 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | 2301-3200 | 2645 | medium | 4 grid-ov | Follows HR 34: see Linked limits. |
| GridBOSS | 0.1 V | — | — | 2401-2880 | 2640 | medium | — | The range is with the defaults loaded. |

## HR 31: Grid under-voltage trip time, level 1

`GridVoltLimit1LowTime`. How long the voltage must stay past the level 1 trip point (HR 29) before the unit trips.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-65535 | 500 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | 1-65535 | 6 | very high | 6 |  |
| 6000XP | — | — | — | 0-65535 | 500 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | 1-65535 | 6 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | 1-65535 | 2100 | medium | — | 0.1 s with HR 179 bit 5 set. |

## HR 32: Grid over-voltage trip time, level 1

`GridVoltLimit1HighTime`. How long the voltage must stay past the level 1 trip point (HR 30) before the unit trips.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-65535 | 2000 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | 1-65535 | 6 | very high | 6 |  |
| 6000XP | — | — | — | 0-65535 | 2000 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | 1-65535 | 6 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | 1-65535 | 1300 | medium | — | 0.1 s with HR 179 bit 5 set. |

## HR 33: Grid under-voltage trip point, level 2

`GridVoltLimit2Low`. The unit trips when the voltage stays below this for the level 2 trip time (HR 35).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | 0-2299 | 1150 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | 0-2299 | 1840 | very high | 4 grid-uv | Follows HR 29, HR 37: see Linked limits. |
| 6000XP | 0.1 V | — | — | 0-2299 | 1150 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | 0-2299 | 1840 | medium | 4 grid-uv | Follows HR 29, HR 37: see Linked limits. |
| GridBOSS | 0.1 V | — | — | 1200-2112 | 1200 | medium | — | The range is with the defaults loaded. |

## HR 34: Grid over-voltage trip point, level 2

`GridVoltLimit2High`. The unit trips when the voltage stays above this for the level 2 trip time (HR 36).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | 2301-2999 | 2645 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | 2301-3200 | 2645 | very high | 4 grid-ov | Follows HR 30, HR 38: see Linked limits. |
| 6000XP | 0.1 V | — | — | 2301-2999 | 2645 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | 2301-3200 | 2645 | medium | 4 grid-ov | Follows HR 30, HR 38: see Linked limits. |
| GridBOSS | 0.1 V | — | — | 2640-2880 | 2880 | medium | — | The range is with the defaults loaded. |

## HR 35: Grid under-voltage trip time, level 2

`GridVoltLimit2LowTime`. How long the voltage must stay past the level 2 trip point (HR 33) before the unit trips.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-65535 | 10 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | 1-65535 | 6 | very high | 6 |  |
| 6000XP | — | — | — | 0-65535 | 10 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | 1-65535 | 6 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | 1-65535 | 200 | medium | — | 0.1 s with HR 179 bit 5 set. |

## HR 36: Grid over-voltage trip time, level 2

`GridVoltLimit2HighTime`. How long the voltage must stay past the level 2 trip point (HR 34) before the unit trips.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-65535 | 100 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | 1-65535 | 6 | very high | 6 |  |
| 6000XP | — | — | — | 0-65535 | 100 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | 1-65535 | 6 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | 1-65535 | 16 | medium | — | 0.1 s with HR 179 bit 5 set. |

## HR 37: Grid under-voltage trip point, level 3

`GridVoltLimit3Low`. The unit trips when the voltage stays below this for the level 3 trip time (HR 39).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | 0-2299 | 0 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | 0-2299 | 1840 | very high | 4 grid-uv | Follows HR 33: see Linked limits. |
| 6000XP | 0.1 V | — | — | 0-2299 | 0 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | 0-2299 | 1840 | medium | 4 grid-uv | Follows HR 33: see Linked limits. |
| GridBOSS | 0.1 V | — | — | 0-1200 | 1200 | medium | — | Also the lowest generator voltage that is accepted. The range is with the defaults loaded. |

## HR 38: Grid over-voltage trip point, level 3

`GridVoltLimit3High`. The unit trips when the voltage stays above this for the level 3 trip time (HR 40).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | 2301-2999 | 2760 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | 2301-3200 | 2645 | very high | 4 grid-ov | Follows HR 34: see Linked limits. |
| 6000XP | 0.1 V | — | — | 2301-2999 | 2760 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | 2301-3200 | 2645 | medium | 4 grid-ov | Follows HR 34: see Linked limits. |
| GridBOSS | 0.1 V | — | — | 2880-3200 | 2880 | medium | — | Also the highest generator voltage that is accepted. The range is with the defaults loaded. |

## HR 39: Grid under-voltage trip time, level 3

`GridVoltLimit3LowTime`. How long the voltage must stay past the level 3 trip point (HR 37) before the unit trips.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | 1-65535 | 6 | very high | 6 |  |
| 6000XP | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | 1-65535 | 6 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | 1-65535 | 200 | medium | — | 0.1 s with HR 179 bit 5 set. |

## HR 40: Grid over-voltage trip time, level 3

`GridVoltLimit3HighTime`. How long the voltage must stay past the level 3 trip point (HR 38) before the unit trips.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-65535 | 8 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | 1-65535 | 6 | very high | 6 |  |
| 6000XP | — | — | — | 0-65535 | 8 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | 1-65535 | 6 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | 1-65535 | 16 | medium | — | 0.1 s with HR 179 bit 5 set. |

## HR 41: Grid over-voltage, moving average

`GridVoltMovAvgHigh`. Over-voltage trip point for a moving average of the grid voltage.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | 2301-3200 | 2600 | high | 6 | The averaging isn't traced. |
| XR 60 | 0.1 V | — | — | 2301-3200 | 2600 | medium | 6 |  |
| GridBOSS | 0.1 V | — | — | 2401-3200 | 2640 | medium | — |  |

## HR 42: Grid under-frequency trip point, level 1

`GridFreqLimit1Low`. The unit trips when the frequency stays below this for the level 1 trip time (HR 44).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | 4501-5999 | 4700 | n/a (unused) | 6 |  |
| 18kPV | 0.01 Hz | — | — | 4500-5999 | 4750 | very high | 4 grid-uf | Follows HR 46: see Linked limits. |
| 6000XP | 0.01 Hz | — | — | 4501-5999 | 4700 | n/a (unused) | 6 |  |
| XR 60 | 0.01 Hz | — | — | 4500-5999 | 4750 | medium | 4 grid-uf | Follows HR 46: see Linked limits. |
| GridBOSS | 0.01 Hz | — | — | 5650-5999 | 5850 | medium | — | The range is with the defaults loaded. |

## HR 43: Grid over-frequency trip point, level 1

`GridFreqLimit1High`. The unit trips when the frequency stays above this for the level 1 trip time (HR 45).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | 5001-6499 | 5200 | n/a (unused) | 6 |  |
| 18kPV | 0.01 Hz | — | — | 5001-6700 | 5150 | very high | 4 grid-of | Follows HR 47: see Linked limits. |
| 6000XP | 0.01 Hz | — | — | 5001-6499 | 5200 | n/a (unused) | 6 |  |
| XR 60 | 0.01 Hz | — | — | 5001-6700 | 5150 | medium | 4 grid-of | Follows HR 47: see Linked limits. |
| GridBOSS | 0.01 Hz | — | — | 5001-6200 | 6120 | medium | — | The range is with the defaults loaded. |

## HR 44: Grid under-frequency trip time, level 1

`GridFreqLimit1LowTime`. How long the frequency must stay past the level 1 trip point (HR 42) before the unit trips.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-65535 | 10 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | 1-65535 | 6 | very high | 6 |  |
| 6000XP | — | — | — | 0-65535 | 10 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | 1-65535 | 6 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | 1-65535 | 30000 | medium | — | 0.1 s with HR 179 bit 5 set. |

## HR 45: Grid over-frequency trip time, level 1

`GridFreqLimit1HighTime`. How long the frequency must stay past the level 1 trip point (HR 43) before the unit trips.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-65535 | 215 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | 1-65535 | 6 | very high | 6 |  |
| 6000XP | — | — | — | 0-65535 | 215 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | 1-65535 | 6 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | 1-65535 | 30000 | medium | — | 0.1 s with HR 179 bit 5 set. |

## HR 46: Grid under-frequency trip point, level 2

`GridFreqLimit2Low`. The unit trips when the frequency stays below this for the level 2 trip time (HR 48).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | 4501-5999 | 0 | n/a (unused) | 6 |  |
| 18kPV | 0.01 Hz | — | — | 4500-5999 | 4750 | very high | 4 grid-uf | Follows HR 42, HR 50: see Linked limits. |
| 6000XP | 0.01 Hz | — | — | 4501-5999 | 0 | medium | 6 |  |
| XR 60 | 0.01 Hz | — | — | 4500-5999 | 4750 | medium | 4 grid-uf | Follows HR 42, HR 50: see Linked limits. |
| GridBOSS | 0.01 Hz | — | — | 5650-5850 | 5650 | medium | — | The range is with the defaults loaded. |

## HR 47: Grid over-frequency trip point, level 2

`GridFreqLimit2High`. The unit trips when the frequency stays above this for the level 2 trip time (HR 49).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | 5001-6499 | 0 | n/a (unused) | 6 |  |
| 18kPV | 0.01 Hz | — | — | 5001-6700 | 5150 | very high | 4 grid-of | Follows HR 43, HR 51: see Linked limits. |
| 6000XP | 0.01 Hz | — | — | 5001-6499 | 0 | medium | 6 |  |
| XR 60 | 0.01 Hz | — | — | 5001-6700 | 5150 | medium | 4 grid-of | Follows HR 43, HR 51: see Linked limits. |
| GridBOSS | 0.01 Hz | — | — | 6120-6200 | 6200 | medium | — | The range is with the defaults loaded. |

## HR 48: Grid under-frequency trip time, level 2

`GridFreqLimit2LowTime`. How long the frequency must stay past the level 2 trip point (HR 46) before the unit trips.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | 1-65535 | 6 | very high | 6 |  |
| 6000XP | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | 1-65535 | 6 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | 1-65535 | 16 | medium | — | 0.1 s with HR 179 bit 5 set. |

## HR 49: Grid over-frequency trip time, level 2

`GridFreqLimit2HighTime`. How long the frequency must stay past the level 2 trip point (HR 47) before the unit trips.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | 1-65535 | 6 | very high | 6 |  |
| 6000XP | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | 1-65535 | 6 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | 1-65535 | 16 | medium | — | 0.1 s with HR 179 bit 5 set. |

## HR 50: Grid under-frequency trip point, level 3

`GridFreqLimit3Low`. The unit trips when the frequency stays below this for the level 3 trip time (HR 52).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | 4501-5999 | 0 | n/a (unused) | — |  |
| 18kPV | 0.01 Hz | — | — | 4500-5999 | 4750 | very high | 4 grid-uf | Follows HR 46: see Linked limits. |
| 6000XP | 0.01 Hz | — | — | 4501-5999 | 0 | medium | — |  |
| XR 60 | 0.01 Hz | — | — | 4500-5999 | 4750 | medium | 4 grid-uf | Follows HR 46: see Linked limits. |
| GridBOSS | 0.01 Hz | — | — | 4500-5650 | 5650 | medium | — | The range is with the defaults loaded. |

## HR 51: Grid over-frequency trip point, level 3

`GridFreqLimit3High`. The unit trips when the frequency stays above this for the level 3 trip time (HR 53).

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | 5001-6499 | 0 | n/a (unused) | — |  |
| 18kPV | 0.01 Hz | — | — | 5001-6700 | 5150 | very high | 4 grid-of | Follows HR 47: see Linked limits. |
| 6000XP | 0.01 Hz | — | — | 5001-6499 | 0 | medium | — |  |
| XR 60 | 0.01 Hz | — | — | 5001-6700 | 5150 | medium | 4 grid-of | Follows HR 47: see Linked limits. |
| GridBOSS | 0.01 Hz | — | — | 6200-6700 | 6200 | medium | — | The range is with the defaults loaded. |

## HR 52: Grid under-frequency trip time, level 3

`GridFreqLimit3LowTime`. How long the frequency must stay past the level 3 trip point (HR 50) before the unit trips.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | 1-65535 | 6 | very high | 6 |  |
| 6000XP | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | 1-65535 | 6 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | 1-65535 | 16 | medium | — | 0.1 s with HR 179 bit 5 set. |

## HR 53: Grid over-frequency trip time, level 3

`GridFreqLimit3HighTime`. How long the frequency must stay past the level 3 trip point (HR 51) before the unit trips.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | 1-65535 | 6 | very high | 6 |  |
| 6000XP | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | 1-65535 | 6 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | 1-65535 | 16 | medium | — | 0.1 s with HR 179 bit 5 set. |

## HR 54: Q(V) curve, most reactive power

`MaxQPercentForQV`. The largest reactive power of the Q(V) curve, in % of rated power.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | — | 0-80 | 30 | medium | 6 | How it is used isn't traced. |
| XR 60 | 1 % | — | — | 0-80, 100-180 | 30 | medium | 6 |  |
| GridBOSS | — | — | — | 0-80 | 44 | n/a (inherited) | — |  |

## HR 55: Q(V) curve, low voltage 1

`V1L`. The first under-voltage point of the Q(V) curve.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | 0-65535 | — | medium | 6 | How it is used isn't traced. |
| XR 60 | 0.1 V | — | — | 0-65535 | 2070 | medium | 6 |  |
| GridBOSS | — | — | — | 0-65535 | 2352 | n/a (inherited) | — |  |

## HR 56: Q(V) curve, low voltage 2

`V2L`. The second under-voltage point of the Q(V) curve.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | 0-2299 | 1920 | medium | 6 | How it is used isn't traced. |
| XR 60 | 0.1 V | — | — | 0-2299 | 1920 | medium | 6 |  |
| GridBOSS | — | — | — | 0-2399 | 2208 | n/a (inherited) | — |  |

## HR 57: Q(V) curve, high voltage 1

`V1H`. The first over-voltage point of the Q(V) curve.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | 0-3200 | 2520 | medium | 6 | How it is used isn't traced. |
| XR 60 | 0.1 V | — | — | 0-3200 | 2520 | medium | 6 |  |
| GridBOSS | — | — | — | 0-3200 | 2448 | n/a (inherited) | — |  |

## HR 58: Q(V) curve, high voltage 2

`V2H`. The second over-voltage point of the Q(V) curve.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | 2301-3200 | 2600 | medium | 6 | How it is used isn't traced. |
| XR 60 | 0.1 V | — | — | 2301-3200 | 2600 | medium | 6 |  |
| GridBOSS | — | — | — | 2401-3200 | 2592 | n/a (inherited) | — |  |

## HR 59: Reactive power mode

`ReactivePowerCMDType`. How the unit chooses its reactive power.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | 0-6 | 0 | n/a (unused) | 6 |  |
| 18kPV | option | — | — | 0-7 | 0 | high | 6 | A write of 3 is accepted, but the DSP ignores it. |
| 6000XP | option | — | — | 0-6 | 0 | n/a (unused) | 6 |  |
| XR 60 | option | — | — | 0-7 | 0 | medium | 6 | 3 did nothing in the test. 2 also depends on the grid type. |
| GridBOSS | — | — | — | 0-7 | 0 | n/a (inherited) | — |  |

- **12000XP, 6000XP:** 0 = Unity power factor; 1 = Fixed power factor (HR 62); 2 = Watt-var curve; 3 = Custom power factor curve; 4 = Capacitive reactive power (HR 61); 5 = Inductive reactive power (HR 61); 6 = Volt-var curve
- **18kPV:** 0 = Unity power factor; 1 = Fixed power factor (HR 62); 2 = Watt-var curve; 4 = Capacitive reactive power (HR 61); 5 = Inductive reactive power (HR 61); 6 = Volt-var curve; 7 = Dynamic volt-var curve
- **XR 60, GridBOSS:** 0 = Unity power factor; 1 = Fixed power factor (HR 62); 2 = Watt-var curve; 3 = Custom power factor curve; 4 = Capacitive reactive power (HR 61); 5 = Inductive reactive power (HR 61); 6 = Volt-var curve; 7 = Dynamic volt-var curve

## HR 60: Active power limit

`ActivePowerPercentCMD`. The most active power the unit puts out, in % of rated power.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | 0-100 | 100 | n/a (unused) | 6 |  |
| 18kPV | 1 % | — | 0-100 | 0-100 | 100 | high | 6 |  |
| 6000XP | 1 % | — | — | 0-100 | 100 | n/a (unused) | 6 |  |
| XR 60 | 1 % | — | — | 0-100 | 100 | medium | 6 |  |
| GridBOSS | — | — | — | 0-100 | 100 | n/a (inherited) | — |  |

## HR 61: Reactive power setpoint

`ReactivePowerPercentCMD`. The reactive power for modes 4 and 5 of HR 59, in % of rated power.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | 0-60 | 0 | n/a (unused) | 6 |  |
| 18kPV | 1 % | — | 0-60 | 0-80; pdf 0-60 | 100 | high | 6 | The default is outside the range that a write accepts. |
| 6000XP | 1 % | — | — | 0-60 | 0 | n/a (unused) | 6 |  |
| XR 60 | 1 % | — | — | 0-80 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-80, 100 | 100 | n/a (inherited) | — |  |

## HR 62: Power factor setpoint

`PFCMD`. The power factor for mode 1 of HR 59. 750-1000 is one direction and 1750-2000 the other, where 1000 and 2000 are a power factor of 1.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | 750-1000, 1750-2000 | 1000 | n/a (unused) | 6 |  |
| 18kPV | — | — | 750-1000, 1750-2000 | 750-1000 | 1000 | high | 6 | The other direction was refused with the defaults loaded. |
| 6000XP | — | — | — | 750-1000, 1750-2000 | 1000 | n/a (unused) | 6 |  |
| XR 60 | — | — | — | 750-1000, 1750-2000 | 1000 | medium | 6 |  |
| GridBOSS | — | — | — | 750-1000, 1750-2000 | 1000 | n/a (inherited) | — |  |

## HR 63: Power soft-start rate

`PowerSoftStartSlope`. How fast the output power rises after the unit connects.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 ‰/min | — | — | 0-1000 | 100 | n/a (unused) | 6 | Kept in steps of 10. |
| 18kPV | 1 ‰/min | — | — | 0-60000 | 0 | high name, medium unit | 6 | The unit isn't traced; the manual gives 1-100 %/min. The Modbus PDF's 1-4000 doesn't hold. |
| 6000XP | 1 ‰/min | — | — | 0-1000 | 100 | n/a (unused) | 6 | Kept in steps of 10. |
| XR 60 | 1 ‰/min | — | — | 0-60000 | 1000 | medium | 6 | Used only with HR 21 bit 6 set. |
| GridBOSS | — | — | — | 0-60000 | 1000 | n/a (inherited) | — |  |

## HR 64: Charge power limit

`ChargePowerPercentCMD`. The most charging power, in % of rated power.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | 0-100 | 100 | medium | 6 | What uses it isn't traced. |
| 18kPV | 1 % | — | — | 0-100 | — | medium | 6 | What uses it isn't traced. |
| 6000XP | 1 % | — | — | 0-100 | 100 | n/a (unused) | 6 |  |
| XR 60 | 1 % | — | — | 0-100 | 100 | low | 6 | Changing it did nothing in the tests. |
| GridBOSS | — | — | — | 0-100 | 100 | n/a (inherited) | — |  |

## HR 65: Discharge power limit

`DischgPowerPercentCMD`. The most discharging power, in % of rated power.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | 0-100 | 100 | medium | 6 | What uses it isn't traced. |
| 18kPV | 1 % | — | — | 0-100 | — | medium | 6 | What uses it isn't traced. |
| 6000XP | 1 % | — | — | 0-100 | 100 | n/a (unused) | 6 |  |
| XR 60 | 1 % | — | — | 0-100 | 100 | medium | 6 |  |
| GridBOSS | — | — | — | 0-100 | 100 | n/a (inherited) | — |  |

## HR 66: AC charge power

`ACChgPowerCMD`. The most power taken from the grid to charge the battery.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | 0-100 | 100 | high name, medium unit | 6 | What uses it isn't traced, and its unit isn't proven. Don't read it as 0.1 kW. |
| 18kPV | 0.1 kW | — | 0-255 | 0-120 | — | very high | 6 | A write goes up to the rated power: 120 on the 12 kW model. |
| 6000XP | 1 % | — | — | 0-100 | 100 | n/a (unused) | 6 |  |
| XR 60 | 0.1 kW | — | — | 0-165 | 50 | medium | 6 | A write goes up to a limit set by the rated power: 165 at 18 kW, and 50 until the rating is set. |
| GridBOSS | — | — | — | 0-50 | 50 | n/a (inherited) | — |  |

## HR 67: AC charge stop SOC

`ACChgSOCLimit`. The SOC at which charging from the grid stops.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | 0-100 | 1-100 | — | very high | 4 ac-chg-soc | Follows HR 160: see Linked limits. |
| XR 60 | 1 % | — | — | 1-100 | 100 | medium | 4 ac-chg-soc | Follows HR 160: see Linked limits. |
| GridBOSS | — | — | — | 1-100 | 100 | n/a (inherited) | — |  |

## HR 68 b0-7: AC charge window 1, start hour

`ACChgStartHour`. The hour at which AC charge window 1 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | 0-23 | — | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| 6000XP | 1 h | — | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 68 b8-15: AC charge window 1, start minute

`ACChgStartMinute`. The minute at which AC charge window 1 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | 0-59 | — | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| 6000XP | 1 min | — | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 69 b0-7: AC charge window 1, end hour

`ACChgEndHour`. The hour at which AC charge window 1 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | 0-23 | — | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| 6000XP | 1 h | — | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 69 b8-15: AC charge window 1, end minute

`ACChgEndMinute`. The minute at which AC charge window 1 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | 0-59 | — | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| 6000XP | 1 min | — | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 70 b0-7: AC charge window 2, start hour

`ACChgStartHour1`. The hour at which AC charge window 2 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | 0-23 | — | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| 6000XP | 1 h | — | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 70 b8-15: AC charge window 2, start minute

`ACChgStartMinute1`. The minute at which AC charge window 2 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | 0-59 | — | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| 6000XP | 1 min | — | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 71 b0-7: AC charge window 2, end hour

`ACChgEndHour1`. The hour at which AC charge window 2 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | 0-23 | — | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| 6000XP | 1 h | — | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 71 b8-15: AC charge window 2, end minute

`ACChgEndMinute1`. The minute at which AC charge window 2 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | 0-59 | — | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| 6000XP | 1 min | — | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 72 b0-7: AC charge window 3, start hour

`ACChgStartHour2`. The hour at which AC charge window 3 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | 0-23 | — | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| 6000XP | 1 h | — | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 72 b8-15: AC charge window 3, start minute

`ACChgStartMinute2`. The minute at which AC charge window 3 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | 0-59 | — | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| 6000XP | 1 min | — | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 73 b0-7: AC charge window 3, end hour

`ACChgEndHour2`. The hour at which AC charge window 3 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | 0-23 | — | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| 6000XP | 1 h | — | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 73 b8-15: AC charge window 3, end minute

`ACChgEndMinute2`. The minute at which AC charge window 3 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | 0-59 | — | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| 6000XP | 1 min | — | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 74: PV charge priority power

`ChgFirstPowerCMD`. The most PV power that charges the battery ahead of the loads.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 kW | — | 0-255 | 0-120 | — | very high | 6 | A write goes up to the rated power: 120 on the 12 kW model. |
| XR 60 | 0.1 kW | — | — | 0-165 | 50 | medium | 6 | A write goes up to a limit set by the rated power: 165 at 18 kW, and 50 until the rating is set. |
| GridBOSS | — | — | — | 50-50 | 50 | n/a (inherited) | — |  |

## HR 75: PV charge priority stop SOC

`ChgFirstSOCLimit`. The SOC at which PV stops charging the battery ahead of the loads.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | 1-101 | 101 | low (user override) | 6 | Never published: the owner's decision. It acts only inside an AC First window (HR 152-157) and needs hybrid mode (HR 110 bit 10). 101 never stops. |
| 18kPV | 1 % | — | 0-100 | 0-100 | — | very high | 6 |  |
| 6000XP | 1 % | — | — | 1-101 | 101 | low (user override) | 6 | Never published: the owner's decision. It acts only inside an AC First window (HR 152-157) and needs hybrid mode (HR 110 bit 10). 101 never stops. Without hybrid mode, older firmware wastes the PV. |
| XR 60 | 1 % | — | — | 0-100 | 100 | medium | 6 |  |
| GridBOSS | — | — | — | 0-100 | 100 | n/a (inherited) | — |  |

## HR 76 b0-7: PV charge priority window 1, start hour

`ChgFirstStartHour`. The hour at which PV charge priority window 1 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | — | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 76 b8-15: PV charge priority window 1, start minute

`ChgFirstStartMinute`. The minute at which PV charge priority window 1 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | — | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 77 b0-7: PV charge priority window 1, end hour

`ChgFirstEndHour`. The hour at which PV charge priority window 1 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | — | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 77 b8-15: PV charge priority window 1, end minute

`ChgFirstEndMinute`. The minute at which PV charge priority window 1 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | — | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 78 b0-7: PV charge priority window 2, start hour

`ChgFirstStartHour1`. The hour at which PV charge priority window 2 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | — | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 78 b8-15: PV charge priority window 2, start minute

`ChgFirstStartMinute1`. The minute at which PV charge priority window 2 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | — | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 79 b0-7: PV charge priority window 2, end hour

`ChgFirstEndHour1`. The hour at which PV charge priority window 2 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | — | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 79 b8-15: PV charge priority window 2, end minute

`ChgFirstEndMinute1`. The minute at which PV charge priority window 2 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | — | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 80 b0-7: PV charge priority window 3, start hour

`ChgFirstStartHour2`. The hour at which PV charge priority window 3 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | — | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 80 b8-15: PV charge priority window 3, start minute

`ChgFirstStartMinute2`. The minute at which PV charge priority window 3 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | — | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 81 b0-7: PV charge priority window 3, end hour

`ChgFirstEndHour2`. The hour at which PV charge priority window 3 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | — | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 81 b8-15: PV charge priority window 3, end minute

`ChgFirstEndMinute2`. The minute at which PV charge priority window 3 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | — | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 82: Forced discharge power

`ForcedDischgPowerCMD`. The most power of a forced discharge.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 kW | — | 0-255 | 0-120 | — | very high | 6 | A write goes up to the rated power: 120 on the 12 kW model. |
| XR 60 | 0.1 kW | — | — | 0-165 | 50 | medium | 6 | A write goes up to a limit set by the rated power: 165 at 18 kW, and 50 until the rating is set. |
| GridBOSS | — | — | — | 50-50 | 50 | n/a (inherited) | — |  |

## HR 83: Forced discharge stop SOC

`ForcedDischgSOCLimit`. The SOC at which a forced discharge stops.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | 0-100 | 0-100 | — | very high | 6 |  |
| XR 60 | 1 % | — | — | 0-100 | 20 | medium | 6 | Discharge resumes 5 % higher. |
| GridBOSS | — | — | — | 0-100 | 20 | n/a (inherited) | — |  |

## HR 84 b0-7: Forced discharge window 1, start hour

`ForcedDischgStartHour`. The hour at which forced discharge window 1 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 84 b8-15: Forced discharge window 1, start minute

`ForcedDischgStartMinute`. The minute at which forced discharge window 1 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 85 b0-7: Forced discharge window 1, end hour

`ForcedDischgEndHour`. The hour at which forced discharge window 1 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 85 b8-15: Forced discharge window 1, end minute

`ForcedDischgEndMinute`. The minute at which forced discharge window 1 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 86 b0-7: Forced discharge window 2, start hour

`ForcedDischgStartHour1`. The hour at which forced discharge window 2 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 86 b8-15: Forced discharge window 2, start minute

`ForcedDischgStartMinute1`. The minute at which forced discharge window 2 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 87 b0-7: Forced discharge window 2, end hour

`ForcedDischgEndHour1`. The hour at which forced discharge window 2 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 87 b8-15: Forced discharge window 2, end minute

`ForcedDischgEndMinute1`. The minute at which forced discharge window 2 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 88 b0-7: Forced discharge window 3, start hour

`ForcedDischgStartHour2`. The hour at which forced discharge window 3 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 88 b8-15: Forced discharge window 3, start minute

`ForcedDischgStartMinute2`. The minute at which forced discharge window 3 starts.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 89 b0-7: Forced discharge window 3, end hour

`ForcedDischgEndHour2`. The hour at which forced discharge window 3 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | very high | 6 |  |
| XR 60 | 1 h | — | — | 0-23 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 89 b8-15: Forced discharge window 3, end minute

`ForcedDischgEndMinute2`. The minute at which forced discharge window 3 ends.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | very high | 6 |  |
| XR 60 | 1 min | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 90: Off-grid output voltage

`EPSVoltageSet`. The voltage of the off-grid (EPS) output. Only the listed values are accepted.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 V | 127, 200, 208, 220, 230, 240 | — | 127, 200, 208, 220, 230, 240 | 220 | high | 6 | 127 is per phase, for the three-phase 127/220 V option. |
| 18kPV | 1 V | — | — | 202, 208, 220, 230, 240 | 230 | high | 6 |  |
| 6000XP | 1 V | 127, 200, 208, 220, 230, 240 | — | 127, 200, 208, 220, 230, 240 | 240 | very high | 6 | 127 is per phase, for the three-phase 127/220 V option. The screen has it, the manual doesn't. The default is for a US unit. |
| XR 60 | 1 V | — | — | 202, 208, 220, 230, 240 | 230 | medium | 6 |  |
| GridBOSS | — | — | — | 202, 208, 220, 230, 240 | 240 | n/a (inherited) | — |  |

- **12000XP:** 127 = 127/220 V; 200 = 200/100 V; 208 = 208/120 V; 220 = 220/110 V; 230 = 230/115 V; 240 = 240/120 V
- **18kPV, XR 60, GridBOSS:** 202 = 202 V; 208 = 208 V; 220 = 220 V; 230 = 230 V; 240 = 240 V
- **6000XP:** 127 = 127/220 V; 200 = 200 V; 208 = 208 V; 220 = 220 V; 230 = 230 V; 240 = 240 V

## HR 91: Off-grid output frequency

`EPSFreqSet`. The frequency of the off-grid (EPS) output.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 Hz | 50, 60 | — | 50, 60 | 50 | very high | 6 | A cold boot reads 50, but the manual says 60. |
| 18kPV | 1 Hz | 50, 60 | — | 50, 60 | 50 | very high | 6 | ⚠️ Writing 60 also reloads the 60 Hz grid protection (HR 25-62) and HR 21. The screen calls it Grid Freq. |
| 6000XP | 1 Hz | 50, 60 | — | 50, 60 | 60 | very high | 6 | The default is for a US unit. |
| XR 60 | 1 Hz | — | — | 50, 60 | 50 | medium | 6 |  |
| GridBOSS | — | — | — | 50, 60 | 60 | n/a (inherited) | — |  |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 50 = 50 Hz; 60 = 60 Hz

## HR 92: Power factor curve, lock-in voltage

`LockInGridVForPFCurve`. The power factor curve starts above this grid voltage.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | 0-3000; pdf 2300-3000 | 2415 | medium | 6 | How it is used isn't traced. |
| XR 60 | 0.1 V | — | — | 0-3000 | 2415 | medium | 6 | Used with HR 59 = 2 and grid type 8. |
| GridBOSS | — | — | — | 0-3000 | 0 | n/a (inherited) | — |  |

## HR 93: Power factor curve, lock-out voltage

`LockOutGridVForPFCurve`. The power factor curve stops below this grid voltage.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | 0-3000; pdf 1500-3000 | 2300 | medium | 6 | How it is used isn't traced. |
| XR 60 | 0.1 V | — | — | 0-3000 | 2300 | medium | 6 | Used with HR 59 = 2 and grid type 8. |
| GridBOSS | — | — | — | 0-3000 | 0 | n/a (inherited) | — |  |

## HR 94: Q(V) curve, lock-in power

`LockInPowerForQVCurve`. The Q(V) curve starts above this output power.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | — | 0-100 | 20 | medium | 6 | How it is used isn't traced. |
| XR 60 | 1 % | — | — | 0-100 | 20 | medium | 6 | Used only with grid type 8. |
| GridBOSS | — | — | — | 0-100 | 0 | n/a (inherited) | — |  |

## HR 95: Q(V) curve, lock-out power

`LockOutPowerForQVCurve`. The Q(V) curve stops below this output power.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | — | 0-100 | 5 | medium | 6 | How it is used isn't traced. |
| XR 60 | 1 % | — | — | 0-100 | 5 | medium | 6 | Used only with grid type 8. |
| GridBOSS | — | — | — | 0-100 | 0 | n/a (inherited) | — |  |

## HR 96: Q(V) curve, delay

`DelayTimeForQVCurve`. How long the Q(V) curve waits before it responds.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 main period (unit undefined) | — | — | 0-65535; pdf 0-2000 | 0 | medium | 6 | How it is used isn't traced. |
| XR 60 | 1 main period (unit undefined) | — | — | 0-65535 | 0 | medium name, low unit | 6 | It looks like mains cycles. |
| GridBOSS | — | — | — | 0-65535 | 5 | n/a (inherited) | — |  |

## HR 97: Over-frequency derating, delay

`DelayTimeForOverFDerate`. How slowly the active power follows a high grid frequency.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 main period (unit undefined) | — | — | 0-1000 | 0 | medium | 6 | How it is used isn't traced. |
| XR 60 | 1 mains cycles | — | — | 0-1000 | 0 | medium | 6 | A filter that settles in about this many mains cycles. |
| GridBOSS | — | — | — | 0-1000 | 0 | n/a (inherited) | — |  |

## HR 99: Charge voltage

`ChargeVoltRef_holding`. The lead-acid charge (absorb) voltage.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | 480-590 | 500-590 | 480-590 | 574 | very high | 6 | It also caps the charge voltage that a lithium battery asks for (IR 83). Choosing lead-acid sets it to 56.4 V. |
| 18kPV | 0.1 V | — | — | 500-590 | — | very high | 4 float | Follows HR 144: see Linked limits. |
| 6000XP | 0.1 V | — | 500-590 | 480-590 | 574 | very high | 6 |  |
| XR 60 | 0.1 V | — | — | 800-1180 | 1050 | medium | 4 float | Follows HR 144: see Linked limits. |
| GridBOSS | — | — | — | 540-590 | 550 | n/a (inherited) | — |  |

## HR 100: Off-grid discharge cut-off voltage

`CutVoltForDischg`. Off grid, the battery stops discharging at this voltage. It counts only when discharge is controlled by voltage.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | 400-560 | 400-560 | 420 | very high | 4 volt-cutoff | Follows HR 162, HR 169: see Linked limits. |
| 18kPV | 0.1 V | — | 400-520 | 400-560 | 400 | very high | 4 volt-cutoff | Follows HR 169: see Linked limits. |
| 6000XP | 0.1 V | — | 400-560 | 400-560 | 420 | very high | 4 volt-cutoff | Follows HR 162, HR 169: see Linked limits. |
| XR 60 | 0.1 V | — | — | 750-1180 | 750 | medium | 4 volt-cutoff | Follows HR 169: see Linked limits. |
| GridBOSS | — | — | — | 400-400 | 400 | n/a (inherited) | — |  |

## HR 101: Charge current limit

`ChargeCurr`. The most battery charging current, for lithium and lead-acid.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 A | — | 0-250 | 0-250 (0-3520 in parallel) | 250 | very high | 6 | With a shared battery, the master's value is for the whole system. |
| 18kPV | 1 A | — | 0-250 | 0-250 | — | very high | 6 |  |
| 6000XP | 1 A | — | 0-125 | 0-110 | 110 | very high | 6 |  |
| XR 60 | 1 A | — | — | 0-2240 | 120 | medium | 6 | The inverter and battery limits are far below the write range. |
| GridBOSS | — | — | — | 0-104 | 104 | n/a (inherited) | — |  |

## HR 102: Discharge current limit

`DischgCurr`. The most battery discharging current.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 A | — | 1-250 | 0-250 (0-3520 in parallel) | 250 | very high | 6 | With a shared battery, the master's value is for the whole system. |
| 18kPV | 1 A | — | 0-250 | 0-250 | — | very high | 6 |  |
| 6000XP | 1 A | — | 10-140 | 0-110 | 110 | very high | 6 | The manual's top of 140 A looks like a mistake. |
| XR 60 | 1 A | — | — | 0-2240 | 120 | medium | 6 | The inverter and battery limits are far below the write range. |
| GridBOSS | — | — | — | 0-104 | 104 | n/a (inherited) | — |  |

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

## HR 144: Float voltage

`FloatChargeVolt`. The lead-acid float voltage.

| model | unit | screen | manual | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | 500-580 | 480-580 | 540 | very high | 5 | Refused unless the battery type is lead-acid. Follows HR 99: see Linked limits. |
| 18kPV | 0.1 V | — | — | 500-590 | — | very high | 4 float | Follows HR 99: see Linked limits. |
| 6000XP | 0.1 V | — | 500-560 | 480-580 | 540 | very high | 5 | Refused unless the battery type is lead-acid. Follows HR 99: see Linked limits. |
| XR 60 | 0.1 V | — | — | 800-1180 | 1000 | medium | 4 float | Follows HR 99: see Linked limits. |
| GridBOSS | — | — | — | 500-550 | 540 | n/a (inherited) | — |  |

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
| float | HR 144 | — | 500 … HR 99 | — | 800 … HR 99 |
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
