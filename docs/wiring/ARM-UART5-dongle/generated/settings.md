# Settings

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py). Do not edit by hand.

Ranges and defaults are raw register values. *Screen* is what the inverter's own screen offers, *manual* what
its manual allows, *write* what a Modbus write accepts. *Boot* is what survives a restart, and *pdf* what the Modbus PDF says.
*Site* is what EG4's Monitor Center page takes ([how it compares](../../../65-monitor-center-working-mode.md)). *App* is what the EG4 Connect app takes ([more](../../../66-eg4-connect-app.md)). A control should offer the strictest, *site* and *app* aside: one page or app serves every firmware. *Order* is the tranche in [`write-order.md`](../write-order.md).

## HR 0: Model code, low word

`ModelLow`. Low half of the 32-bit model code. Screens show the code in hex. The bit fields are listed separately.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | hex | — | — | — | — | — | 0x9ac0 | high | 1 | Writes are checked field by field. A change of battery type or power rating rewrites other settings, so write it first. |
| 18kPV | hex | — | — | — | — | — | 0xc0 | high | 1.2 | Writes are checked field by field. |
| 6000XP | hex | — | — | — | — | — | 0x9a80 | medium | 1 | Writes are checked field by field. A change of battery type or power rating rewrites other settings, so write it first. |
| XR 60 | hex | — | — | — | — | — | 0x0 | high | 1.1 |  |
| GridBOSS | hex | — | — | — | — | — | 0x0 | low | — | Refused with bits 8-9 = 3. An accepted write asks for a restart, so don't write it from a config. |

## HR 0 b0-4: Grid-protection default

`GridDefaultSel`. The grid rule, which picks the grid-protection defaults that the unit loads. The name is ours; the Monitor Center calls it Rule.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-16 | 0 | medium | 1 | 8 loads set A, anything else set B. Listed are the Monitor Center's names that this firmware bears out. App 0x05-0x06 accept 0-5, 0x03-0x04 0-3. |
| 18kPV | option | — | — | — | — | 0-20 | 0 | high | 1.2 | Only 0-4 when HR 1 bit 3 is set: UL 1741, HECO, Rule 21, LUMA and KIUC. With it clear the codes mean other standards. A write to HR 203 sets it. |
| 6000XP | option | — | — | — | — | 0-16 | 0 | low | 1 | 1 and 2 also set 240 V, 60 Hz; 3 and 4 set 120 V, 60 Hz (HR 90, 91); 8 loads the second set of grid limits. |
| XR 60 | option | — | — | — | — | 0-31 | 0 | low | 1.1 |  |
| GridBOSS | option | — | — | — | — | 0-20 | 0 | low | — | Only 0-4 when HR 1 bit 3 is set. |

- **12000XP:** 0 = EU, 50 Hz; 1 = US off-grid, 60 Hz; 2 = US, 60 Hz; 5 = EU off-grid, 50 Hz; 8 = CEI 0-21 (Italy)

## HR 0 b5-7: Power-rating code

`PowerRatingCode`. Which rated power the unit uses. The codes depend on the model. The name is ours; the Monitor Center calls it Power Rating.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 1-7 | 6 | high | 1 | 2 acts as 12 kW here, though the Monitor Center says 13 kW. From App 0x07 a new code also sets HR 101, 102, 176 and 177. App 0x05-0x06 accept 4-7, 0x03-0x04 only 6. |
| 18kPV | option | — | — | — | — | 0-7 | 6 | high | 1.2 | From App 0x1E this needs a service code that only the vendor has: without it, the write is acknowledged and changes nothing. |
| 6000XP | option | — | — | — | — | 1-7 | 4 | low | 1 | Codes 1-5 allow 110 A of charge and discharge current, 6 allows 125 A and 7 allows 140 A. |
| XR 60 | option | — | — | — | — | 0-7 | 0 | high | 1.1 | The low three bits of a four-bit code; the top one is HR 1 bit 8. The power limits set by code 12 are those of an 18 kW unit, and EG4's Monitor Center scripts take code 12 as this model's. |
| GridBOSS | — | — | — | — | — | 0-7 | 0 | n/a (inherited) | — |  |

- **12000XP:** 1 = 7.5 kW; 3 = 10 kW; 4 = 12.6 kW; 5 = 14 kW; 6 = 12 kW; 7 = 15 kW
- **18kPV:** 0 = 5 kW; 1 = 7.6 kW; 2 = 8 kW; 3 = 11.4 kW; 4 = 10 kW; 5 = 9.6 kW; 6 = 12 kW; 7 = 7 kW

## HR 0 b8-9: Battery type

`BatteryType`. The kind of battery.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-2 | — | 0-2 | — | 0-2 | 2 | high | 1 | A change reloads the battery defaults. 3 is refused. |
| 18kPV | option | 0-2 | — | 0-2 | — | 0-2 | 0 | high | 1.2 | A change loads no defaults. 3 is refused. |
| 6000XP | option | 0-2 | — | — | — | 0-2 | 2 | high | 1 | A change reloads HR 99, 120, 147 and 204. 3 is refused. |
| XR 60 | option | — | — | — | — | 0-3 | 0 | high | 1.1 | The firmware uses the BMS data only at 2 or more. |
| GridBOSS | option | — | — | — | — | 0-2 | 0 | n/a (inherited) | — |  |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = No battery; 1 = Lead-acid; 2 = Lithium

## HR 0 b10-14: Lithium battery brand

`LithiumType`. The brand of the lithium battery, which picks the protocol to talk to it. The names of the codes differ between sources.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-23 | — | 0-11, 14-22, 30-31 | — | 0-31 | 6 | high | 1 | When HR 0 bits 8-9 = 2. These are the screen's names. The manual says 1 for EG4 batteries. |
| 18kPV | option | — | — | 0-3, 5-6, 8, 11, 14, 18-22, 28, 30-31 | — | 0-31 | 0 | high | 1.2 | When HR 0 bits 8-9 = 2. The manual says 1 for EG4 batteries. |
| 6000XP | option | — | — | — | — | 0-31 | 6 | high | 1 | When HR 0 bits 8-9 = 2. Which brand each number means is uncertain: the manual gives both 0 and 1 for EG4. |
| XR 60 | option | — | — | — | — | 0-31 | 0 | high | 1.1 | When HR 0 bits 8-9 = 2. A real unit reads 3. Types 30 and 31 are lithium without battery communication. |
| GridBOSS | — | — | — | — | — | 0-31 | 0 | n/a (inherited) | — | When HR 0 bits 8-9 = 2. |

- **12000XP:** 0 = Standard; 1 = HinaESS; 2 = Pylon; 3 = Enopte; 4 = MSUN; 5 = GSL1; 6 = Lux; 7 = Aobo; 8 = Dyness; 9 = Stealth; 10 = TeLongMei; 11 = Merit; 12 = BYD; 13 = SHINWA; 14 = WeCo; 15 = Murata; 16 = BITek; 17 = OKSolar; 18 = GW; 19 = Beta; 20 = Revov; 21 = BeebeeJ; 22 = Naxin; 23 = Soltaro

## HR 0 b10-14: Lead-acid capacity

`LeadAcidCapacity`. The capacity of the lead-acid battery. Custom takes it from HR 147.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | 0-31 | — | 0-31 | 6 | high | 1 | When HR 0 bits 8-9 = 1. |
| 18kPV | option | — | — | 0-31 | — | 0-31 | — | high | 1.2 | When HR 0 bits 8-9 = 1. Index n is 50 x (n + 1) Ah. The inverter sets it itself from HR 204, rounded to 50 Ah; 31 means 1600 Ah or more. HR 204 is the value used. |
| 6000XP | option | — | — | — | — | 0-31 | 6 | high | 1 | When HR 0 bits 8-9 = 1. |
| XR 60 | option | — | — | — | — | 0-31 | 0 | medium | 1.1 | When HR 0 bits 8-9 = 1. Index n is 50 x (n + 1) Ah. The inverter sets it itself from HR 204, rounded to 50 Ah; 31 means 1600 Ah or more. HR 204 is the value used. |
| GridBOSS | — | — | — | — | — | 0-31 | 0 | n/a (inherited) | — | When HR 0 bits 8-9 = 1. |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = 50 Ah; 1 = 100 Ah; 2 = 150 Ah; 3 = 200 Ah; 4 = 250 Ah; 5 = 300 Ah; 6 = 350 Ah; 7 = 400 Ah; 8 = 450 Ah; 9 = 500 Ah; 10 = 550 Ah; 11 = 600 Ah; 12 = 650 Ah; 13 = 700 Ah; 14 = 750 Ah; 15 = 800 Ah; 16 = 850 Ah; 17 = 900 Ah; 18 = 950 Ah; 19 = 1000 Ah; 20 = 1050 Ah; 21 = 1100 Ah; 22 = 1150 Ah; 23 = 1200 Ah; 24 = 1250 Ah; 25 = 1300 Ah; 26 = 1350 Ah; 27 = 1400 Ah; 28 = 1450 Ah; 29 = 1500 Ah; 30 = 1550 Ah; 31 = Custom

## HR 0 b15: Model code, bit 15

`ModelLow_b15`. A bit of unknown meaning. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-1 | 1 | low | 1 | Set by the defaults. Nothing tests it. |
| 18kPV | — | — | — | — | — | 0-1 | 0 | — | 1.2 |  |
| 6000XP | — | — | — | — | — | 0-1 | 1 | low | 1 |  |
| XR 60 | — | — | — | — | — | 0-1 | 0 | low | 1.1 |  |
| GridBOSS | bool | — | — | — | — | 0-1 | 0 | low | — | After a grid voltage fault, 1 lets the grid come back only 10 V inside the first limits (HR 29, 30). |

## HR 1: Model code, high word

`ModelHigh`. High half of the 32-bit model code. Screens show the code in hex. The bit fields are listed separately.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | hex | — | — | — | — | 0-65535 | 0xb | high | 1 | The default is 3 on App 0x03-0x04. |
| 18kPV | hex | — | — | — | — | 0-65535 | 0x0 | high | 1.1 |  |
| 6000XP | hex | — | — | — | — | 0-65535 | 0xb | medium | 1 |  |
| XR 60 | hex | — | — | — | — | 0-65535 | 0x0 | high | 6 |  |
| GridBOSS | hex | — | — | — | — | 0-65535 | 0x0 | low | — |  |

## HR 1 b0: Meter or CT

`AFCIPollEn`. Whether the unit measures the grid with a meter or with CTs, or on some models whether it polls the arc-fault board. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-1 | 1 | medium | 1 | Gates the poll of the arc-fault board on UART4. A hidden screen label calls it Measurement: 0 Meter, 1 CT. |
| 18kPV | option | — | — | 0-1 | — | 0-1 | 0 | high | 1.1 |  |
| 6000XP | option | — | — | — | — | 0-1 | 1 | low | 1 | 0 = a grid meter is read on this port, 1 = the arc-fault board (while HR 179 bit 12 is on). |
| XR 60 | option | — | — | — | — | 0-1 | 0 | low | 6 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | low | — | Nothing is polled here. In a test mode, a write with function 0x10 clears energy counters. |

- **18kPV:** 0 = Meter; 1 = CT

## HR 1 b1-2: Meter brand

`MeterBrand`. The brand of the grid meter.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-3 | 1 | low | 1 | Which grid meter is wired to the meter port. It picks the line speed: 0 and 3 are 2400 baud, 1 and 2 are 9600. Used only while HR 1 bit 0 is 0. |
| 18kPV | option | — | — | 0-3 | — | 0-3 | 0 | high | 1.1 | 2 is reserved. Only the Monitor Center names 3. |
| 6000XP | — | — | — | — | — | 0-3 | 1 | low | 1 | Which grid meter is wired to the meter port. It picks the line speed: 0 and 3 are 2400 baud, 1 and 2 are 9600. Used only while HR 1 bit 0 is 0. |
| XR 60 | option | — | — | — | — | 0-3 | 0 | low | 6 | What it means here isn't traced. |
| GridBOSS | — | — | — | — | — | 0-3 | 0 | n/a (inherited) | — |  |

- **18kPV:** 0 = Eastron; 1 = WattNode; 3 = Chint

## HR 1 b3: Model code, bit 19

`ModelHigh_b3`. What it does differs by model. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-1 | 1 | low | 1 | Nothing reads it. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | high | 1.1 | The US version, by the Monitor Center. Limits the values that HR 0 bits 0-4, HR 203 and HR 205 take. |
| 6000XP | — | — | — | — | — | 0-1 | 1 | medium | 1 | Selects split-phase UPS readings (IR 127-130) instead of single ones (IR 20 and 24). |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 6 | The US version: EG4's demo unit has it set. |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | low | — | Limits the values that HR 0 bits 0-4 take. |

## HR 1 b15: Model code, bit 31

`ModelHigh_b15`. A bit of unknown meaning. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-1 | 0 | low | 1 | Test mode: forces the AC charge and generator charge requests. Cleared at every start. |
| 18kPV | — | — | — | — | — | 0-1 | 0 | — | 1.1 |  |
| 6000XP | — | — | — | — | — | 0-1 | 0 | low | 1 | Test mode: forces the AC charge and generator charge requests. Cleared at every start. |
| XR 60 | — | — | — | — | — | 0-1 | 0 | low | 6 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | low | — | Cleared at every start. |

## HR 2: Serial number

`SN`. The unit's serial number: ten ASCII characters, two per register, the first in the low byte. Treat it as private, and as plain text: nothing uses the meaning of the characters.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | ASCII | — | — | — | — | — | — | very high | — | Takes only one 0x10 write of all five registers, with the characters 0-9, A-Z and a-z. |
| 18kPV | ASCII | — | — | — | — | 0-65535 | 0 | very high | 6 |  |
| 6000XP | ASCII | — | — | — | — | read-only | — | very high | — |  |
| XR 60 | ASCII | — | — | — | — | any value; not stored | 0 | low | — |  |
| GridBOSS | ASCII | — | — | — | — | 0-65535 | — | high | — |  |

## HR 7: Firmware family

`FWCode`. Four ASCII characters, two per register, the first in the low byte. It is the part of the firmware version before the dash. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | ASCII | — | — | — | — | read-only | — | high | — | ceaa. |
| 18kPV | ASCII | — | — | — | — | read-only | — | high | — | FAAB. |
| 6000XP | ASCII | — | — | — | — | read-only | — | high | — | ccaa. |
| XR 60 | ASCII | — | — | — | — | any value; not stored | — | high | — |  |
| GridBOSS | ASCII | — | — | — | — | read-only | — | high | — | IAAB. |

## HR 9 b0-7: Safety CPU firmware version

`SlaveVer`. Firmware version of the redundant (safety) CPU.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | — | — | n/a (not served) | — |  |
| 18kPV | — | — | — | — | — | read-only | 0 | medium | — | 0 in emulation. |
| 6000XP | — | — | — | — | — | read-only | 0 | high | — |  |
| XR 60 | — | — | — | — | — | any value; not stored | — | low | — |  |
| GridBOSS | — | — | — | — | — | read-only | 0 | n/a (unused) | — |  |

## HR 9 b8-15: ARM firmware version

`ComVer`. Firmware version of the communication CPU (ARM), a constant of each build. It decides the unit of HR 176.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | hex | — | — | — | — | read-only | 0x7 | medium | — |  |
| 18kPV | hex | — | — | — | — | read-only | 0x1b | medium | — |  |
| 6000XP | hex | — | — | — | — | read-only | 0x12 | high | — |  |
| XR 60 | hex | — | — | — | — | any value; not stored | — | high | — |  |
| GridBOSS | hex | — | — | — | — | read-only | 0x16 | medium | — |  |

## HR 10 b0-7: DSP firmware version

`CntlVer`. Firmware version of the control CPU (DSP). Screens show it as two hex digits at the end of the version.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | read-only | 0 | high | — | Relayed from the DSP by the safety CPU. |
| 18kPV | — | — | — | — | — | read-only | — | high | — |  |
| 6000XP | — | — | — | — | — | read-only | 0 | high | — |  |
| XR 60 | — | — | — | — | — | any value; not stored | — | high | — |  |
| GridBOSS | — | — | — | — | — | read-only | 0 | n/a (unused) | — |  |

## HR 10 b8-15: Firmware version code

`FWVer`. A constant 1 of unknown meaning. No screen shows it.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | read-only | 1 | low | — |  |
| 18kPV | — | — | — | — | — | read-only | 1 | low | — |  |
| 6000XP | — | — | — | — | — | read-only | 1 | low | — |  |
| XR 60 | — | — | — | — | — | any value; not stored | — | low | — |  |
| GridBOSS | — | — | — | — | — | read-only | 1 | low | — |  |

## HR 11 b0: Clear the energy counters

`ResetSetting_EnergyRecordClr`. Clears the energy counters and the running time. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | — | — | write-only command | — | medium | 0 cmd | Clears the energy counters and the running time. |
| 18kPV | command | — | — | — | — | write-only command | — | medium | 0 cmd | The register reads 1. |
| 6000XP | command | — | — | — | — | write-only command | — | medium | 0 cmd |  |
| XR 60 | command | — | — | — | — | write-only command | — | medium | 0 cmd | An ordinary write is accepted but does nothing: the request also needs a service key. |
| GridBOSS | command | — | — | — | — | write-only command | — | medium | — |  |

## HR 11 b1: Restore default settings

`ResetSetting_AlltoDefault`. Puts all settings back to their defaults. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | — | — | write-only command | — | high | 0 cmd |  |
| 18kPV | command | — | — | — | — | write-only command | — | high | 0 cmd |  |
| 6000XP | command | — | — | — | — | write-only command | — | high | 0 cmd |  |
| XR 60 | command | — | — | — | — | write-only command | — | high | 0 cmd |  |
| GridBOSS | command | — | — | — | — | write-only command | — | high | — |  |

## HR 11 b2: Reset the correction coefficients

`ResetSetting_AdjRatioClr`. Puts the measurement corrections back to 1.0. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | — | — | write-only command | — | medium | 0 cmd | Sets the 30 correction factors back to 1.0. |
| 18kPV | command | — | — | — | — | write-only command | — | medium | 0 cmd |  |
| 6000XP | command | — | — | — | — | write-only command | — | medium | 0 cmd |  |
| XR 60 | command | — | — | — | — | write-only command | — | medium | 0 cmd | An ordinary write is accepted but does nothing: the request also needs a service key. |
| GridBOSS | command | — | — | — | — | write-only command | — | low | — |  |

## HR 11 b3: Clear the fault record

`ResetSetting_FaultRecordClr`. Clears the fault record. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | — | — | write-only command | — | medium | 0 cmd | Clears the warning history too. |
| 18kPV | command | — | — | — | — | write-only command | — | medium | 0 cmd | Keeps the alarm record. |
| 6000XP | command | — | — | — | — | write-only command | — | medium | 0 cmd | Clears the warning history too. |
| XR 60 | command | — | — | — | — | write-only command | — | medium | 0 cmd | An ordinary write is accepted but does nothing: the request also needs a service key. |
| GridBOSS | command | — | — | — | — | write-only command | — | low | — |  |

## HR 11 b4: Clear offline monitoring records

`ResetSetting_MonitorData`. Clears the offline monitoring records, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | — | — | write-only command | — | n/a (unused) | 0 cmd | Accepted, but does nothing. |
| 18kPV | command | — | — | — | — | write-only command | — | low | 0 cmd | Stored, but nothing acts on it. |
| 6000XP | command | — | — | — | — | write-only command | — | n/a (unused) | 0 cmd |  |
| XR 60 | command | — | — | — | — | write-only command | — | n/a (unused) | 0 cmd | Accepted, but does nothing. |
| GridBOSS | command | — | — | — | — | write-only command | — | n/a (inherited) | — |  |

## HR 11 b5: Turn on the BMS charge switch

`ResetSetting_BMSChgSWOn`. Asks the BMS to turn on its charge switch, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | — | — | write-only command | — | n/a (unused) | 0 cmd | Accepted, but does nothing. |
| 18kPV | command | — | — | — | — | write-only command | — | low | 0 cmd | Stored, but nothing acts on it. |
| 6000XP | command | — | — | — | — | write-only command | — | n/a (unused) | 0 cmd |  |
| XR 60 | command | — | — | — | — | write-only command | — | n/a (unused) | 0 cmd | Accepted, but does nothing. |
| GridBOSS | command | — | — | — | — | write-only command | — | n/a (inherited) | — |  |

## HR 11 b6: Turn on the BMS discharge switch

`ResetSetting_BMSDischgSWOn`. Asks the BMS to turn on its discharge switch, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | — | — | write-only command | — | n/a (unused) | 0 cmd | Accepted, but does nothing. |
| 18kPV | command | — | — | — | — | write-only command | — | low | 0 cmd | Stored, but nothing acts on it. |
| 6000XP | command | — | — | — | — | write-only command | — | n/a (unused) | 0 cmd |  |
| XR 60 | command | — | — | — | — | write-only command | — | n/a (unused) | 0 cmd | Accepted, but does nothing. |
| GridBOSS | command | — | — | — | — | write-only command | — | n/a (inherited) | — |  |

## HR 11 b7: Restart

`ResetSetting_InvReboot`. Restarts the unit. Write 1 to run it. It is a command, not a stored bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | command | — | — | — | — | write-only command | — | high | 0 cmd |  |
| 18kPV | command | — | — | — | — | write-only command | — | very high | 0 cmd |  |
| 6000XP | command | — | — | — | — | write-only command | — | high | 0 cmd |  |
| XR 60 | command | — | — | — | — | write-only command | — | high | 0 cmd |  |
| GridBOSS | command | — | — | — | — | write-only command | — | medium | — |  |

## HR 11 b8-15: Reserved

`ResetSetting_rsvd`. Reserved.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | write-only command | — | n/a (unused) | 0 cmd | Accepted, but does nothing. |
| 18kPV | — | — | — | — | — | write-only command | — | low | 0 cmd |  |
| 6000XP | — | — | — | — | — | write-only command | — | n/a (unused) | 0 cmd |  |
| XR 60 | — | — | — | — | — | write-only command | — | n/a (unused) | 0 cmd | Accepted, but does nothing. |
| GridBOSS | — | — | — | — | — | write-only command | — | n/a (inherited) | — |  |

## HR 12 b0-7: Clock: year

`Time_Year`. Year minus 2000. Set the six clock bytes together, with one 0x10 write.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 year | — | — | — | 17-255 | 20-255; pdf 17-255 | 20 | very high | 6 |  |
| 18kPV | 1 year | — | — | — | 17-255 | 19-255 | — | very high | 6 |  |
| 6000XP | 1 year | — | — | — | 17-255 | 20-255 | 20 | very high | 6 |  |
| XR 60 | 1 year | — | — | — | 17-255 | 19-255 | 17 | high | 6 |  |
| GridBOSS | 1 year | — | — | — | — | 19-255 | 17 | high | — |  |

## HR 12 b8-15: Clock: month

`Time_Month`. Month. Set the six clock bytes together, with one 0x10 write.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 month | — | — | — | 1-12 | 1-12; pdf 1-12 | 1 | very high | 6 |  |
| 18kPV | 1 month | — | — | — | 1-12 | 1-12 | — | very high | 6 |  |
| 6000XP | 1 month | — | — | — | 1-12 | 1-12 | 1 | very high | 6 |  |
| XR 60 | 1 month | — | — | — | 1-12 | 1-12 | 1 | high | 6 |  |
| GridBOSS | 1 month | — | — | — | — | 1-12 | 1 | high | — |  |

## HR 13 b0-7: Clock: day

`Time_Date`. Day of the month. Set the six clock bytes together, with one 0x10 write.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 day | — | — | — | 1-31 | 1-31; pdf 1-31 | — | very high | 6 |  |
| 18kPV | 1 day | — | — | — | 1-31 | 1-31 | — | very high | 6 |  |
| 6000XP | 1 day | — | — | — | 1-31 | 1-31 | 1 | very high | 6 |  |
| XR 60 | 1 day | — | — | — | 1-31 | 1-31 | 1 | high | 6 |  |
| GridBOSS | 1 day | — | — | — | — | 1-31 | 1 | high | — |  |

## HR 13 b8-15: Clock: hour

`Time_Hour`. Hour. Set the six clock bytes together, with one 0x10 write.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | — | 0-23 | 0-23; pdf 0-23 | — | very high | 6 |  |
| 18kPV | 1 h | — | — | — | 0-23 | 0-23 | — | very high | 6 |  |
| 6000XP | 1 h | — | — | — | 0-23 | 0-23 | 0 | very high | 6 |  |
| XR 60 | 1 h | — | — | — | 0-23 | 0-23 | 0 | high | 6 |  |
| GridBOSS | 1 h | — | — | — | — | 0-23 | 0 | high | — |  |

## HR 14 b0-7: Clock: minute

`Time_Minute`. Minute. Set the six clock bytes together, with one 0x10 write.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | — | 0-59 | 0-59; pdf 0-59 | — | very high | 6 |  |
| 18kPV | 1 min | — | — | — | 0-59 | 0-59 | — | very high | 6 |  |
| 6000XP | 1 min | — | — | — | 0-59 | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 min | — | — | — | 0-59 | 0-59 | 0 | high | 6 |  |
| GridBOSS | 1 min | — | — | — | — | 0-59 | 0 | high | — |  |

## HR 14 b8-15: Clock: second

`Time_Second`. Second. Set the six clock bytes together, with one 0x10 write.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 s | — | — | — | — | 0-59; pdf 0-59 | — | very high | 6 |  |
| 18kPV | 1 s | — | — | — | — | 0-59 | — | very high | 6 |  |
| 6000XP | 1 s | — | — | — | — | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 s | — | — | — | — | 0-59 | 0 | medium | 6 |  |
| GridBOSS | 1 s | — | — | — | — | 0-59 | 0 | high | — |  |

## HR 15: Modbus address

`ComAddr`. The unit's own Modbus address. After a write it answers at the new one.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-150; boot 1-150 | 1 | medium | 6 | A 0 becomes 1 at boot. |
| 18kPV | — | — | — | — | — | 0-150 | 1 | very high | 6 |  |
| 6000XP | — | — | — | — | — | 0-150 | 1 | medium | 6 |  |
| XR 60 | — | — | — | — | — | 0-150 | 1 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 0-150 | 1 | medium | — |  |

## HR 16: Display language

`Language`. Language of the display, by the Modbus PDF. Nothing that was traced reads it, and the names of the codes are unproven.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | read-only; boot 0-5 | 1 | n/a (unused) | — | Refuses every write, and nothing reads it. |
| 18kPV | option | — | — | — | — | 0-1 | 1 | n/a (unused) | 6 | Stored, but nothing uses it. |
| 6000XP | option | — | — | — | — | read-only | 1 | n/a (unused) | — | Refuses every write, and nothing reads it. |
| XR 60 | option | — | — | — | — | 0-1 | 1 | n/a (unused) | 6 | Stored, but nothing uses it. |
| GridBOSS | — | — | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = English; 1 = German

## HR 17: Service flag

`ServiceFlag`. When set at boot it turns off an abnormal-voltage check and doubles the energy-save limit. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bool | — | — | — | — | 0-1 | 0 | low | — | Read from a copy taken at boot, so a write shows after a restart. |

## HR 18: Factory test mode

`FactoryTest`. Nonzero puts the unit in a factory test that drives the relays from HR 170. Lost at a restart. Never write it.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | option | — | — | — | — | 0-10 | 0 | low | — |  |

## HR 19 b0-7: Device type

`DeviceType`. Always 50 on this device.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 code | — | — | — | — | read-only | 50 | medium | — |  |

## HR 19 b8-15: Brand or region code

`BrandCode`. Twice the code written to HR 19. Code 1 changes a set of defaults.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 0.5 code | — | — | — | — | 0-15 | 0 | low | — | Written as the whole register: 1 reads back 0x0232. From 16 up a write is refused. |

## HR 20: PV input mode

`PVInputModel`. How the PV inputs are wired.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0, 3, 4 | — | 0, 3, 4 | 0-4 | 0-4; boot 0, 3, 4 | 4 | high | 6 | Any other value becomes 4 at boot. |
| 18kPV | option | — | — | 0-7 | — | 0-7 | 0 | very high | 6 | On App 0x2A only the low byte is the setting; mask the rest. |
| 6000XP | option | 0, 3, 4 | — | — | 0-4 | 0-4 | 4 | very high | 6 | The screen shows other values as blank. |
| XR 60 | option | — | — | — | — | 0-7 | 0 | high | 6 | The names are the Modbus PDF's. No value was seen to change anything. |

- **12000XP, 6000XP:** 0 = DC source input; 3 = both MPPTs on one string; 4 = two separate strings
- **18kPV, XR 60:** 0 = No PV; 1 = PV1 only; 2 = PV2 only; 3 = PV3 only; 4 = PV1 and PV2 separate; 5 = PV1 and PV3 separate; 6 = PV2 and PV3 separate; 7 = PV1, PV2 and PV3 separate

## HR 20 b0-1: Smart port 1 mode

`SmartPort1Mode`. What smart port 1 is used for. Changing it switches off the port's enable.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | option | — | 0-2 | 0-2 | 0-2 | 0-3 | 0 | high | — | No code handles a 3, though a write takes it. |

- **GridBOSS:** 0 = unused; 1 = smart load; 2 = AC couple

## HR 20 b2-3: Smart port 2 mode

`SmartPort2Mode`. As SmartPort1Mode, for smart port 2.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | option | — | 0-2 | 0-2 | 0-2 | 0-3 | 0 | high | — |  |

- **GridBOSS:** 0 = unused; 1 = smart load; 2 = AC couple

## HR 20 b4-5: Smart port 3 mode

`SmartPort3Mode`. As SmartPort1Mode, for smart port 3.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | option | — | 0-2 | 0-2 | 0-2 | 0-3 | 0 | high | — |  |

- **GridBOSS:** 0 = unused; 1 = smart load; 2 = AC couple

## HR 20 b6-7: Smart port 4 mode

`SmartPort4Mode`. As SmartPort1Mode, for smart port 4.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | option | — | 0-2 | 0-2 | 0-2 | 0-3 | 0 | high | — |  |

- **GridBOSS:** 0 = unused; 1 = smart load; 2 = AC couple

## HR 21 b0: Off-grid (EPS) output

`FuncEn_EPSEn`. Enables the backup output.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 1 | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | — | — | 0-1 | 1 | very high | 3.4 |  |
| 6000XP | bool | — | — | — | — | 0-1 | 1 | n/a (unused) | 6 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 1 | high | 3.4 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 21 b1: Over-frequency derating

`FuncEn_OVFLoadDerateEn`. Lowers the power at high grid frequency, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | low | 6 | Reaches the DSP, which never tests it in any version we have. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | high | 3.4 | Off, power isn't lowered at high frequency (HR 115, 124, 136). |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | low | 6 | Reaches the DSP, which never tests it in any version we have. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | medium | 3.4 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 21 b2: Demand response (DRMS)

`FuncEn_DRMSEn`. Enables demand response, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | — | — | 0-1 | 1 | medium | 3.4 | Demand response inputs work only while this is on, with grid rule 2 or 3 (Australia, New Zealand) and HR 1 bit 3 clear, so not on a US unit. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 6 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 1 | medium | 3.4 | Only with grid type 2 or 3: demand response inputs then stop the unit or limit its power to 0, 75 or 100 %. |
| GridBOSS | — | — | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 21 b3: Low-voltage ride-through

`FuncEn_LVRTEn`. Enables low-voltage ride-through, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | medium | 3.4 | On US units: below 120.0 V or above 264.0 V the inverter stays connected with its output held back. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 6 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | medium | 3.4 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 21 b4: Anti-islanding

`FuncEn_AntiIslandEn`. Enables anti-islanding protection, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | low | 6 | Reaches the DSP, which never tests it in any version we have. |
| 18kPV | bool | — | — | — | — | 0-1 | 1 | medium | 3.4 | Turns on the active test for a lost grid. Read in the DSP's code, not run. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | low | 6 | Reaches the DSP, which never tests it in any version we have. |
| XR 60 | bool | — | — | — | — | 0-1 | 1 | medium | 3.4 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 21 b5: Neutral detection

`FuncEn_NeutralDetectEn`. Enables the check of the neutral or ground connection, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | — | 0-1 | 0-1 | 0 | high | 3.4 | Off, the inverter skips the neutral check (E023, limit HR 242). |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | low | 6 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.4 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 21 b6: Soft start on the grid

`FuncEn_GridOnPowerSSEn`. Raises the power slowly after connecting to the grid, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | low | 6 | Reaches the DSP, which never tests it in any version we have. |
| 18kPV | bool | — | — | — | — | 0-1 | 1 | high | 3.4 | The DSP ramps the power up (HR 63) only while it is set. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | low | 6 | Reaches the DSP, which never tests it in any version we have. |
| XR 60 | bool | — | — | — | — | 0-1 | 1 | medium | 3.4 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 21 b7: AC charging

`FuncEn_ACChargeEn`. Lets the grid charge the battery.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 1 | n/a (unused) | 6 | HR 120 bits 1-3 decide it instead. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | very high | 3.4 |  |
| 6000XP | bool | — | — | — | — | 0-1 | 1 | n/a (unused) | 6 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.4 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 21 b8: Seamless off-grid switching

`FuncEn_SWSeamlesslyEn`. Switches to backup output without a gap when the grid fails.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 1 | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | very high | 3.4 |  |
| 6000XP | bool | — | — | — | — | 0-1 | 1 | n/a (unused) | 6 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.4 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 21 b9: Normal or standby

`FuncEn_SetToStandby`. The run state.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-1; boot 1-1 | 1 | very high | 6 | Standby doesn't survive a restart. |
| 18kPV | option | — | — | — | — | 0-1 | 1 | very high | 3.4 |  |
| 6000XP | option | — | — | — | — | 0-1 | 1 | high | 6 |  |
| XR 60 | option | — | — | — | — | 0-1 | 1 | high | 3.4 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 1 | n/a (inherited) | — | Every boot sets it back to 1, and it has no effect. |

- **12000XP:** 1 = Normal
- **18kPV, 6000XP, XR 60, GridBOSS:** 0 = Standby; 1 = Normal

## HR 21 b10: Forced discharge

`FuncEn_ForcedDischgEn`. Enables forced discharge in its time windows (HR 82-89).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | low | 6 | Reaches the DSP, but its time windows aren't served here. If bits 10 and 11 are both set, a restart clears both. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | very high | 3.4 |  |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | low | 6 | If bits 10 and 11 are both set, a restart clears both. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.4 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 21 b11: PV charge priority

`FuncEn_ForcedChgEn`. Charges the battery from PV first. The Modbus PDF calls it forced charging.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | low | 6 | Reaches the DSP, which never acts on it. PV priority is AC First here (HR 152-157). |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | high | 3.4 |  |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | low | 6 | Reaches the DSP, which never acts on it. PV priority is AC First here (HR 152-157). |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.4 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 21 b12: PV insulation check

`FuncEn_ISOEn`. Checks the insulation resistance of the PV strings.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | very high | 6 |  |
| 18kPV | bool | — | — | — | — | 0-1 | 1 | medium | 3.4 | Off, the DSP skips the insulation test. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | high | 6 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 1 | medium | 3.4 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 21 b13: Ground-fault detection

`FuncEn_GFCIEn`. Enables ground-fault (GFCI) detection, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | low | 6 | Reaches the DSP from App 0x07, but DSP 0x09 never tests it. |
| 18kPV | bool | — | — | — | — | 0-1 | 1 | medium | 3.4 | Off, the DSP clears W021. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 6 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 1 | medium | 3.4 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 21 b14: DC-injection check

`FuncEn_DCIEn`. Enables the DC-injection check, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | — | — | 0-1 | 1 | medium | 3.4 | Off, there is no W022. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 6 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 1 | medium | 3.4 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 21 b15: Export to grid

`FuncEn_FeedInGridEn`. Allows export to the grid.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | low (user override) | 6 | Not published: the owner's decision. Grid defaults 1 and 5 clear it. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | very high | 3.4 | Clearing it zeroes HR 103. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | low (user override) | 6 | Not published: the owner's decision. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.4 | Clearing it zeroes HR 103. |
| GridBOSS | — | — | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 22: PV start voltage

`StartPVVolt`. The PV voltage at which the unit starts to use PV.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | 900-3700 | 900-5000 | 1400-4500; pdf 900-5000 | 2000 | very high | 6 |  |
| XR 60 | 0.1 V | — | — | — | 900-5000 | 1000-3700 | 1200 | high | 6 | App 0x06 accepts up to 4500. |
| GridBOSS | — | — | — | — | — | 1400-4500 | 1400 | n/a (inherited) | — |  |

## HR 23: Grid connect delay

`ConnectTime`. How long the grid must stay within its limits (HR 25-28) before the unit first connects.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 s | — | — | — | — | 1-255 | 30 | n/a (unused) | 6 | Not used: the DSP in this firmware never takes the value. |
| 18kPV | 1 s | — | 30-600 | — | — | 0-600; pdf 30-600 | 300 | high | 6 |  |
| 6000XP | 1 s | — | — | — | — | 1-255 | 30 | low (user override) | 6 | From App 0x0D. App 0x15 accepts 1-65535, with default 1. Not published: the owner's decision. The DSP uses it from version 0x14, with HR 0 bits 0-4 at 3 or 4. |
| XR 60 | 1 s | — | — | — | — | 0-600 | 300 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 0-600 | 300 | n/a (inherited) | — |  |

## HR 24: Grid reconnect delay

`ReconnectTime`. How long the unit waits after a grid trip before it connects again.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 s | — | — | — | — | 1-255 | 60 | n/a (unused) | 6 | Not used: the DSP in this firmware never takes the value. |
| 18kPV | 1 s | — | 0-600 | — | — | 0-3600; pdf 0-900 | 300 | very high | 6 |  |
| 6000XP | 1 s | — | — | — | — | 1-255 | 60 | low (user override) | 6 | Up to App 0x0C this register is another setting, 0-100 %. App 0x15 accepts 1-65535, with default 1. Not published: the owner's decision. The DSP uses it from version 0x14, with HR 0 bits 0-4 at 3 or 4. |
| XR 60 | 1 s | — | — | — | — | 0-3600 | 300 | medium | 6 |  |
| GridBOSS | 1 s | — | — | — | — | 0-3600 | 300 | medium | — | App 0x13 stores it but doesn't use it. |

## HR 25: Grid connect voltage, low

`GridVoltConnLow`. The grid voltage must be above this for the unit to connect.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | — | — | 0-2299 | 1955 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | — | — | 0-2299 | 2200 | high | 6 | On a US unit (HR 1 bit 3 set) the highest value is 239.9 V, or 207.9 V with HR 205 = 1 and 219.9 V with 5. Only for connecting; the value itself is refused. |
| 6000XP | 0.1 V | — | — | — | — | 0-2299 | 1955 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | — | — | 0-2299 | 2200 | medium | 6 | On a US unit (HR 1 bit 3 set) the highest value is 239.9 V, or 207.9 V with HR 205 = 1 and 219.9 V with 5. |
| GridBOSS | — | — | — | — | — | 0-2399 | 2200 | n/a (inherited) | — |  |

## HR 26: Grid connect voltage, high

`GridVoltConnHigh`. The grid voltage must be below this for the unit to connect.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | — | — | 2301-2999 | 2530 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | — | — | 2301-3200 | 2520 | high | 6 | On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. Only for connecting; the value itself is refused. |
| 6000XP | 0.1 V | — | — | — | — | 2301-2999 | 2530 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | — | — | 2301-3200 | 2520 | medium | 6 | On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. |
| GridBOSS | — | — | — | — | — | 2401-3200 | 2520 | n/a (inherited) | — |  |

## HR 27: Grid connect frequency, low

`GridFreqConnLow`. The grid frequency must be above this for the unit to connect.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | — | — | 4501-5999 | 4700 | n/a (unused) | 6 |  |
| 18kPV | 0.01 Hz | — | — | — | — | 4500-5999 | 4950 | high | 6 | Only for connecting; the value itself is accepted. |
| 6000XP | 0.01 Hz | — | — | — | — | 4501-5999 | 4700 | n/a (unused) | 6 |  |
| XR 60 | 0.01 Hz | — | — | — | — | 4500-5999 | 4950 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 4500-5999 | 5950 | n/a (inherited) | — |  |

## HR 28: Grid connect frequency, high

`GridFreqConnHigh`. The grid frequency must be below this for the unit to connect.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | — | — | 5001-6499 | 5050 | n/a (unused) | 6 |  |
| 18kPV | 0.01 Hz | — | — | — | — | 5001-6700 | 5010 | high | 6 | Only for connecting; the value itself is accepted. |
| 6000XP | 0.01 Hz | — | — | — | — | 5001-6499 | 5050 | n/a (unused) | 6 |  |
| XR 60 | 0.01 Hz | — | — | — | — | 5001-6700 | 5010 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 5001-6700 | 6010 | n/a (inherited) | — |  |

## HR 29: Grid under-voltage trip point, level 1

`GridVoltLimit1Low`. The unit trips when the voltage stays below this for the level 1 trip time (HR 31).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | — | — | 0-2299 | 1955 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | — | — | 0-2299 | 2112 | very high | 4 grid-uv | On a US unit (HR 1 bit 3 set) the highest value is 239.9 V, or 207.9 V with HR 205 = 1 and 219.9 V with 5. Follows HR 33: see Linked limits. |
| 6000XP | 0.1 V | — | — | — | — | 0-2299 | 1955 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | — | — | 0-2299 | 2112 | medium | 4 grid-uv | On a US unit (HR 1 bit 3 set) the highest value is 239.9 V, or 207.9 V with HR 205 = 1 and 219.9 V with 5. Follows HR 33: see Linked limits. |
| GridBOSS | 0.1 V | — | — | — | — | 1200-2399 | 2112 | medium | — | The range is with the defaults loaded. |

## HR 30: Grid over-voltage trip point, level 1

`GridVoltLimit1High`. The unit trips when the voltage stays above this for the level 1 trip time (HR 32).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | — | — | 2301-2999 | 2530 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | — | — | 2301-3200 | 2640 | very high | 4 grid-ov | On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. Follows HR 34: see Linked limits. |
| 6000XP | 0.1 V | — | — | — | — | 2301-2999 | 2530 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | — | — | 2301-3200 | 2640 | medium | 4 grid-ov | On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. Follows HR 34: see Linked limits. |
| GridBOSS | 0.1 V | — | — | — | — | 2401-2880 | 2640 | medium | — | The range is with the defaults loaded. |

## HR 31: Grid under-voltage trip time, level 1

`GridVoltLimit1LowTime`. How long the voltage must stay past the level 1 trip point (HR 29) before the unit trips.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-65535 | 500 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | — | — | 1-65535 | 2100 | very high | 6 |  |
| 6000XP | — | — | — | — | — | 0-65535 | 500 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | — | — | 1-65535 | 2100 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | — | — | 1-65535 | 2100 | high | — | 0.1 s with HR 179 bit 5 set. |

## HR 32: Grid over-voltage trip time, level 1

`GridVoltLimit1HighTime`. How long the voltage must stay past the level 1 trip point (HR 30) before the unit trips.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-65535 | 2000 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | — | — | 1-65535 | 1300 | very high | 6 |  |
| 6000XP | — | — | — | — | — | 0-65535 | 2000 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | — | — | 1-65535 | 1300 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | — | — | 1-65535 | 1300 | high | — | 0.1 s with HR 179 bit 5 set. |

## HR 33: Grid under-voltage trip point, level 2

`GridVoltLimit2Low`. The unit trips when the voltage stays below this for the level 2 trip time (HR 35).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | — | — | 0-2299 | 1150 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | — | — | 0-2299 | 1200 | very high | 4 grid-uv | Follows HR 29, HR 37: see Linked limits. |
| 6000XP | 0.1 V | — | — | — | — | 0-2299 | 1150 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | — | — | 0-2299 | 1200 | medium | 4 grid-uv | Follows HR 29, HR 37: see Linked limits. |
| GridBOSS | 0.1 V | — | — | — | — | 1200-2112 | 1200 | medium | — | The range is with the defaults loaded. |

## HR 34: Grid over-voltage trip point, level 2

`GridVoltLimit2High`. The unit trips when the voltage stays above this for the level 2 trip time (HR 36).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | — | — | 2301-2999 | 2645 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | — | — | 2301-3200 | 2880 | very high | 4 grid-ov | Follows HR 30, HR 38: see Linked limits. |
| 6000XP | 0.1 V | — | — | — | — | 2301-2999 | 2645 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | — | — | 2301-3200 | 2880 | medium | 4 grid-ov | Follows HR 30, HR 38: see Linked limits. |
| GridBOSS | 0.1 V | — | — | — | — | 2640-2880 | 2880 | medium | — | The range is with the defaults loaded. |

## HR 35: Grid under-voltage trip time, level 2

`GridVoltLimit2LowTime`. How long the voltage must stay past the level 2 trip point (HR 33) before the unit trips.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-65535 | 10 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | — | — | 1-65535 | 200 | very high | 6 |  |
| 6000XP | — | — | — | — | — | 0-65535 | 10 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | — | — | 1-65535 | 200 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | — | — | 1-65535 | 200 | high | — | 0.1 s with HR 179 bit 5 set. |

## HR 36: Grid over-voltage trip time, level 2

`GridVoltLimit2HighTime`. How long the voltage must stay past the level 2 trip point (HR 34) before the unit trips.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-65535 | 100 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | — | — | 1-65535 | 16 | very high | 6 |  |
| 6000XP | — | — | — | — | — | 0-65535 | 100 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | — | — | 1-65535 | 16 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | — | — | 1-65535 | 16 | high | — | 0.1 s with HR 179 bit 5 set. |

## HR 37: Grid under-voltage trip point, level 3

`GridVoltLimit3Low`. The unit trips when the voltage stays below this for the level 3 trip time (HR 39).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | — | — | 0-2299 | 0 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | — | — | 0-2299 | 1200 | very high | 4 grid-uv | Follows HR 33: see Linked limits. |
| 6000XP | 0.1 V | — | — | — | — | 0-2299 | 0 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | — | — | 0-2299 | 1200 | medium | 4 grid-uv | Follows HR 33: see Linked limits. |
| GridBOSS | 0.1 V | — | — | — | — | 0-1200 | 1200 | medium | — | Also the lowest generator voltage that is accepted. The range is with the defaults loaded. |

## HR 38: Grid over-voltage trip point, level 3

`GridVoltLimit3High`. The unit trips when the voltage stays above this for the level 3 trip time (HR 40).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | — | — | 2301-2999 | 2760 | n/a (unused) | 6 |  |
| 18kPV | 0.1 V | — | — | — | — | 2301-3200 | 2880 | very high | 4 grid-ov | Follows HR 34: see Linked limits. |
| 6000XP | 0.1 V | — | — | — | — | 2301-2999 | 2760 | n/a (unused) | 6 |  |
| XR 60 | 0.1 V | — | — | — | — | 2301-3200 | 2880 | medium | 4 grid-ov | Follows HR 34: see Linked limits. |
| GridBOSS | 0.1 V | — | — | — | — | 2880-3200 | 2880 | medium | — | Also the highest generator voltage that is accepted. The range is with the defaults loaded. |

## HR 39: Grid under-voltage trip time, level 3

`GridVoltLimit3LowTime`. How long the voltage must stay past the level 3 trip point (HR 37) before the unit trips.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | — | — | 1-65535 | 200 | very high | 6 |  |
| 6000XP | — | — | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | — | — | 1-65535 | 200 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | — | — | 1-65535 | 200 | high | — | 0.1 s with HR 179 bit 5 set. |

## HR 40: Grid over-voltage trip time, level 3

`GridVoltLimit3HighTime`. How long the voltage must stay past the level 3 trip point (HR 38) before the unit trips.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-65535 | 8 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | — | — | 1-65535 | 16 | very high | 6 |  |
| 6000XP | — | — | — | — | — | 0-65535 | 8 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | — | — | 1-65535 | 16 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | — | — | 1-65535 | 16 | high | — | 0.1 s with HR 179 bit 5 set. |

## HR 41: Grid over-voltage, moving average

`GridVoltMovAvgHigh`. Over-voltage trip point for a moving average of the grid voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | — | — | 2301-3200 | 2640 | high | 6 | Compared with the average grid voltage over 30,000 mains cycles: 10 minutes at 50 Hz, a bit over 8 at 60 Hz. The unit disconnects when the average reaches it. On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. |
| XR 60 | 0.1 V | — | — | — | — | 2301-3200 | 2640 | medium | 6 | On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. |
| GridBOSS | 0.1 V | — | — | — | — | 2401-3200 | 2640 | medium | — |  |

## HR 42: Grid under-frequency trip point, level 1

`GridFreqLimit1Low`. The unit trips when the frequency stays below this for the level 1 trip time (HR 44).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | — | — | 4501-5999 | 4700 | n/a (unused) | 6 |  |
| 18kPV | 0.01 Hz | — | — | — | — | 4500-5999 | 4850 | very high | 4 grid-uf | Follows HR 46: see Linked limits. |
| 6000XP | 0.01 Hz | — | — | — | — | 4501-5999 | 4700 | n/a (unused) | 6 |  |
| XR 60 | 0.01 Hz | — | — | — | — | 4500-5999 | 4850 | medium | 4 grid-uf | Follows HR 46: see Linked limits. |
| GridBOSS | 0.01 Hz | — | — | — | — | 5650-5999 | 5850 | medium | — | The range is with the defaults loaded. |

## HR 43: Grid over-frequency trip point, level 1

`GridFreqLimit1High`. The unit trips when the frequency stays above this for the level 1 trip time (HR 45).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | — | — | 5001-6499 | 5200 | n/a (unused) | 6 |  |
| 18kPV | 0.01 Hz | — | — | — | — | 5001-6700 | 5120 | very high | 4 grid-of | Follows HR 47: see Linked limits. |
| 6000XP | 0.01 Hz | — | — | — | — | 5001-6499 | 5200 | n/a (unused) | 6 |  |
| XR 60 | 0.01 Hz | — | — | — | — | 5001-6700 | 5120 | medium | 4 grid-of | Follows HR 47: see Linked limits. |
| GridBOSS | 0.01 Hz | — | — | — | — | 5001-6200 | 6120 | medium | — | The range is with the defaults loaded. |

## HR 44: Grid under-frequency trip time, level 1

`GridFreqLimit1LowTime`. How long the frequency must stay past the level 1 trip point (HR 42) before the unit trips.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-65535 | 10 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | — | — | 1-65535 | 30000 | very high | 6 |  |
| 6000XP | — | — | — | — | — | 0-65535 | 10 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | — | — | 1-65535 | 30000 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | — | — | 1-65535 | 30000 | high | — | 0.1 s with HR 179 bit 5 set. |

## HR 45: Grid over-frequency trip time, level 1

`GridFreqLimit1HighTime`. How long the frequency must stay past the level 1 trip point (HR 43) before the unit trips.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-65535 | 215 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | — | — | 1-65535 | 30000 | very high | 6 |  |
| 6000XP | — | — | — | — | — | 0-65535 | 215 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | — | — | 1-65535 | 30000 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | — | — | 1-65535 | 30000 | high | — | 0.1 s with HR 179 bit 5 set. |

## HR 46: Grid under-frequency trip point, level 2

`GridFreqLimit2Low`. The unit trips when the frequency stays below this for the level 2 trip time (HR 48).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | — | — | 4501-5999 | 0 | n/a (unused) | 6 |  |
| 18kPV | 0.01 Hz | — | — | — | — | 4500-5999 | 4650 | very high | 4 grid-uf | Follows HR 42, HR 50: see Linked limits. |
| 6000XP | 0.01 Hz | — | — | — | — | 4501-5999 | 0 | n/a (unused) | 6 | Stored, but nothing uses it. |
| XR 60 | 0.01 Hz | — | — | — | — | 4500-5999 | 4650 | medium | 4 grid-uf | Follows HR 42, HR 50: see Linked limits. |
| GridBOSS | 0.01 Hz | — | — | — | — | 5650-5850 | 5650 | medium | — | The range is with the defaults loaded. |

## HR 47: Grid over-frequency trip point, level 2

`GridFreqLimit2High`. The unit trips when the frequency stays above this for the level 2 trip time (HR 49).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | — | — | 5001-6499 | 0 | n/a (unused) | 6 |  |
| 18kPV | 0.01 Hz | — | — | — | — | 5001-6700 | 5200 | very high | 4 grid-of | Follows HR 43, HR 51: see Linked limits. |
| 6000XP | 0.01 Hz | — | — | — | — | 5001-6499 | 0 | n/a (unused) | 6 | Stored, but nothing uses it. |
| XR 60 | 0.01 Hz | — | — | — | — | 5001-6700 | 5200 | medium | 4 grid-of | Follows HR 43, HR 51: see Linked limits. |
| GridBOSS | 0.01 Hz | — | — | — | — | 6120-6200 | 6200 | medium | — | The range is with the defaults loaded. |

## HR 48: Grid under-frequency trip time, level 2

`GridFreqLimit2LowTime`. How long the frequency must stay past the level 2 trip point (HR 46) before the unit trips.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | — | — | 1-65535 | 16 | very high | 6 |  |
| 6000XP | — | — | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | — | — | 1-65535 | 16 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | — | — | 1-65535 | 16 | high | — | 0.1 s with HR 179 bit 5 set. |

## HR 49: Grid over-frequency trip time, level 2

`GridFreqLimit2HighTime`. How long the frequency must stay past the level 2 trip point (HR 47) before the unit trips.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | — | — | 1-65535 | 16 | very high | 6 |  |
| 6000XP | — | — | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | — | — | 1-65535 | 16 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | — | — | 1-65535 | 16 | high | — | 0.1 s with HR 179 bit 5 set. |

## HR 50: Grid under-frequency trip point, level 3

`GridFreqLimit3Low`. The unit trips when the frequency stays below this for the level 3 trip time (HR 52).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | — | — | 4501-5999 | 0 | n/a (unused) | — |  |
| 18kPV | 0.01 Hz | — | — | — | — | 4500-5999 | 4650 | very high | 4 grid-uf | Follows HR 46: see Linked limits. |
| 6000XP | 0.01 Hz | — | — | — | — | 4501-5999 | 0 | n/a (unused) | — | Stored, but nothing uses it. |
| XR 60 | 0.01 Hz | — | — | — | — | 4500-5999 | 4650 | medium | 4 grid-uf | Follows HR 46: see Linked limits. |
| GridBOSS | 0.01 Hz | — | — | — | — | 4500-5650 | 5650 | medium | — | The range is with the defaults loaded. |

## HR 51: Grid over-frequency trip point, level 3

`GridFreqLimit3High`. The unit trips when the frequency stays above this for the level 3 trip time (HR 53).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.01 Hz | — | — | — | — | 5001-6499 | 0 | n/a (unused) | — |  |
| 18kPV | 0.01 Hz | — | — | — | — | 5001-6700 | 5200 | very high | 4 grid-of | Follows HR 47: see Linked limits. |
| 6000XP | 0.01 Hz | — | — | — | — | 5001-6499 | 0 | n/a (unused) | — | Stored, but nothing uses it. |
| XR 60 | 0.01 Hz | — | — | — | — | 5001-6700 | 5200 | medium | 4 grid-of | Follows HR 47: see Linked limits. |
| GridBOSS | 0.01 Hz | — | — | — | — | 6200-6700 | 6200 | medium | — | The range is with the defaults loaded. |

## HR 52: Grid under-frequency trip time, level 3

`GridFreqLimit3LowTime`. How long the frequency must stay past the level 3 trip point (HR 50) before the unit trips.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | — | — | 1-65535 | 16 | very high | 6 |  |
| 6000XP | — | — | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | — | — | 1-65535 | 16 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | — | — | 1-65535 | 16 | high | — | 0.1 s with HR 179 bit 5 set. |

## HR 53: Grid over-frequency trip time, level 3

`GridFreqLimit3HighTime`. How long the frequency must stay past the level 3 trip point (HR 51) before the unit trips.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| 18kPV | 0.01 s | — | — | — | — | 1-65535 | 16 | very high | 6 |  |
| 6000XP | — | — | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Its unit isn't known. |
| XR 60 | 0.01 s | — | — | — | — | 1-65535 | 16 | medium | 6 | 0.1 s with HR 179 bit 5 set. |
| GridBOSS | 0.01 s | — | — | — | — | 1-65535 | 16 | high | — | 0.1 s with HR 179 bit 5 set. |

## HR 54: Q(V) curve, most reactive power

`MaxQPercentForQV`. The largest reactive power of the Q(V) curve, in % of rated power.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | — | — | — | 0-80 | 44 | medium | 6 | The reactive power at and beyond the outer points of the Q(V) curve, HR 56 and HR 58. With HR 1 bit 3 set also a point of the Q(P) curve (HR 59 = 2). |
| XR 60 | 1 % | — | — | — | — | 0-80, 100-180 | 44 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 0-80 | 44 | n/a (inherited) | — |  |

## HR 55: Q(V) curve, low voltage 1

`V1L`. The first under-voltage point of the Q(V) curve.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | — | — | 0-65535 | 2352 | medium | 6 | Q(V) curve (HR 59 = 6): below this voltage reactive power starts, at HR 121 %. |
| XR 60 | 0.1 V | — | — | — | — | 0-65535 | 2352 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 0-65535 | 2352 | n/a (inherited) | — |  |

## HR 56: Q(V) curve, low voltage 2

`V2L`. The second under-voltage point of the Q(V) curve.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | — | — | 0-2299 | 2208 | medium | 6 | Q(V) curve (HR 59 = 6): at and below this voltage reactive power is HR 54 %. On a US unit (HR 1 bit 3 set) the highest value is 239.9 V, or 207.9 V with HR 205 = 1 and 219.9 V with 5. |
| XR 60 | 0.1 V | — | — | — | — | 0-2299 | 2208 | medium | 6 | On a US unit (HR 1 bit 3 set) the highest value is 239.9 V, or 207.9 V with HR 205 = 1 and 219.9 V with 5. |
| GridBOSS | — | — | — | — | — | 0-2399 | 2208 | n/a (inherited) | — |  |

## HR 57: Q(V) curve, high voltage 1

`V1H`. The first over-voltage point of the Q(V) curve.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | — | — | 0-3200 | 2448 | medium | 6 | Q(V) curve (HR 59 = 6): above this voltage reactive power starts, at HR 121 %, with the opposite sign to the low side. |
| XR 60 | 0.1 V | — | — | — | — | 0-3200 | 2448 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 0-3200 | 2448 | n/a (inherited) | — |  |

## HR 58: Q(V) curve, high voltage 2

`V2H`. The second over-voltage point of the Q(V) curve.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | — | — | 2301-3200 | 2592 | medium | 6 | Q(V) curve (HR 59 = 6): at and above this voltage reactive power is HR 54 %, with the opposite sign to the low side. On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. |
| XR 60 | 0.1 V | — | — | — | — | 2301-3200 | 2592 | medium | 6 | On a US unit (HR 1 bit 3 set) the lowest value is 240.1 V, or 208.1 V with HR 205 = 1 and 220.1 V with 5. |
| GridBOSS | — | — | — | — | — | 2401-3200 | 2592 | n/a (inherited) | — |  |

## HR 59: Reactive power mode

`ReactivePowerCMDType`. How the unit chooses its reactive power.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-6 | 0 | n/a (unused) | 6 |  |
| 18kPV | option | — | — | — | — | 0-7 | 0 | high | 6 | A write of 3 is accepted, but the DSP ignores it. |
| 6000XP | option | — | — | — | — | 0-6 | 0 | n/a (unused) | 6 |  |
| XR 60 | option | — | — | — | — | 0-7 | 0 | medium | 6 | 3 did nothing in the test. 2 also depends on the grid type. |
| GridBOSS | — | — | — | — | — | 0-7 | 0 | n/a (inherited) | — |  |

- **12000XP, 6000XP:** 0 = Unity power factor; 1 = Fixed power factor (HR 62); 2 = Watt-var curve; 3 = Custom power factor curve; 4 = Capacitive reactive power (HR 61); 5 = Inductive reactive power (HR 61); 6 = Volt-var curve
- **18kPV:** 0 = Unity power factor; 1 = Fixed power factor (HR 62); 2 = Watt-var curve; 4 = Capacitive reactive power (HR 61); 5 = Inductive reactive power (HR 61); 6 = Volt-var curve; 7 = Dynamic volt-var curve
- **XR 60, GridBOSS:** 0 = Unity power factor; 1 = Fixed power factor (HR 62); 2 = Watt-var curve; 3 = Custom power factor curve; 4 = Capacitive reactive power (HR 61); 5 = Inductive reactive power (HR 61); 6 = Volt-var curve; 7 = Dynamic volt-var curve

## HR 60: Active power limit

`ActivePowerPercentCMD`. The most active power the unit puts out, in % of rated power.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | — | — | 0-100 | 100 | n/a (unused) | 6 |  |
| 18kPV | 1 % | — | 0-100 | — | — | 0-100 | 100 | high | 6 | With grid type 2 and soft start on (HR 21 bit 6), lowering it brings the power down at the speed of HR 63. Otherwise it acts at once. |
| 6000XP | 1 % | — | — | — | — | 0-100 | 100 | n/a (unused) | 6 |  |
| XR 60 | 1 % | — | — | — | — | 0-100 | 100 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 0-100 | 100 | n/a (inherited) | — |  |

## HR 61: Reactive power setpoint

`ReactivePowerPercentCMD`. The reactive power for modes 4 and 5 of HR 59, in % of rated power.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | — | — | 0-60 | 0 | n/a (unused) | 6 |  |
| 18kPV | 1 % | — | 0-60 | — | — | 0-80; pdf 0-60 | 100 | high | 6 | The default is outside the range that a write accepts. In % of rated power. Works from 1 to 80 and above about 5 % load, so the default gives none. |
| 6000XP | 1 % | — | — | — | — | 0-60 | 0 | n/a (unused) | 6 |  |
| XR 60 | 1 % | — | — | — | — | 0-80 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 0-80 | 100 | n/a (inherited) | — |  |

## HR 62: Power factor setpoint

`PFCMD`. The power factor for mode 1 of HR 59. 750-1000 is one direction and 1750-2000 the other, where 1000 and 2000 are a power factor of 1.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 750-1000, 1750-2000 | 1000 | n/a (unused) | 6 |  |
| 18kPV | — | — | 750-1000, 1750-2000 | — | — | 750-1000, 1750-2000 | 1000 | high | 6 | The other direction was refused with the defaults loaded. Used only with HR 59 = 1. |
| 6000XP | — | — | — | — | — | 750-1000, 1750-2000 | 1000 | n/a (unused) | 6 |  |
| XR 60 | — | — | — | — | — | 750-1000, 1750-2000 | 1000 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 750-1000, 1750-2000 | 1000 | n/a (inherited) | — |  |

## HR 63: Power soft-start rate

`PowerSoftStartSlope`. How fast the output power rises after the unit connects.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 ‰/min | — | — | — | — | 0-1000 | 100 | n/a (unused) | 6 | Kept in steps of 10. |
| 18kPV | 1 ‰/min | — | — | — | — | 0-60000 | 1000 | high | 6 | 1000 means from zero to full power in one minute. Works only with HR 21 bit 6 on. Some grid standards set another default, 100 to 200. The Modbus PDF's 1-4000 doesn't hold. |
| 6000XP | 1 ‰/min | — | — | — | — | 0-1000 | 100 | n/a (unused) | 6 | Kept in steps of 10. |
| XR 60 | 1 ‰/min | — | — | — | — | 0-60000 | 1000 | medium | 6 | Used only with HR 21 bit 6 set. |
| GridBOSS | — | — | — | — | — | 0-60000 | 1000 | n/a (inherited) | — |  |

## HR 64: Charge power limit

`ChargePowerPercentCMD`. The most charging power, in % of rated power.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | — | — | 0-100 | 100 | n/a (unused) | 6 | Stored, but nothing uses it. |
| 18kPV | 1 % | — | — | — | — | 0-100 | 100 | medium | 6 | Stored and copied to parallel units, but nothing uses it. |
| 6000XP | 1 % | — | — | — | — | 0-100 | 100 | n/a (unused) | 6 |  |
| XR 60 | 1 % | — | — | — | — | 0-100 | 100 | n/a (unused) | 6 | Stored, but nothing uses it. |
| GridBOSS | — | — | — | — | — | 0-100 | 100 | n/a (inherited) | — |  |

## HR 65: Discharge power limit

`DischgPowerPercentCMD`. The most discharging power, in % of rated power.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | — | — | 0-100 | 100 | n/a (unused) | 6 | Stored, but nothing uses it. |
| 18kPV | 1 % | — | — | — | — | 0-100 | 100 | medium | 6 | Limits battery discharge, except while forced discharge is active. Then HR 82 is the limit. |
| 6000XP | 1 % | — | — | — | — | 0-100 | 100 | n/a (unused) | 6 |  |
| XR 60 | 1 % | — | — | — | — | 0-100 | 100 | medium | 6 | No effect from App 0x08 or DSP 0x0B on: then nothing but forced discharge has a power limit (HR 82). |
| GridBOSS | — | — | — | — | — | 0-100 | 100 | n/a (inherited) | — |  |

## HR 66: AC charge power

`ACChgPowerCMD`. The most power taken from the grid to charge the battery.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | — | — | 0-100 | 100 | n/a (unused) | 6 | Stored, but nothing uses it. |
| 18kPV | 0.1 kW | — | 0-255 | 0-255 | 0-255 | 0-120 | — | very high | 6 | A write goes up to the rated power: 120 on the 12 kW model. It limits charging from the grid at all times. On generator input HR 198 is used instead. |
| 6000XP | 1 % | — | — | — | — | 0-100 | 100 | n/a (unused) | 6 |  |
| XR 60 | 0.1 kW | — | — | 0-540 | 0-255 | 0-165 | 50 | high | 6 | A write goes up to a limit set by the rated power: 165 at 18 kW, and 50 until the rating is set. |
| GridBOSS | — | — | — | — | — | 0-50 | 50 | n/a (inherited) | — |  |

## HR 67: AC charge stop SOC

`ACChgSOCLimit`. The SOC at which charging from the grid stops.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | 0-100 | 0-100 | 0-100 | 1-100 | 100 | very high | 4 ac-chg-soc | Follows HR 160: see Linked limits. |
| XR 60 | 1 % | — | — | — | 0-100 | 1-100 | 100 | high | 4 ac-chg-soc | Follows HR 160: see Linked limits. |
| GridBOSS | — | — | — | — | — | 1-100 | 100 | n/a (inherited) | — |  |

## HR 68 b0-7: AC charge window 1, start hour

`ACChgStartHour`. The hour at which AC charge window 1 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | 0-23 | — | 0-23 | 0 | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| 6000XP | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 68 b8-15: AC charge window 1, start minute

`ACChgStartMinute`. The minute at which AC charge window 1 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | 0-59 | — | 0-59 | 0 | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| 6000XP | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 69 b0-7: AC charge window 1, end hour

`ACChgEndHour`. The hour at which AC charge window 1 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | 0-23 | — | 0-23 | 0 | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| 6000XP | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 69 b8-15: AC charge window 1, end minute

`ACChgEndMinute`. The minute at which AC charge window 1 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | 0-59 | — | 0-59 | 0 | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| 6000XP | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 70 b0-7: AC charge window 2, start hour

`ACChgStartHour1`. The hour at which AC charge window 2 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | 0-23 | — | 0-23 | 0 | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| 6000XP | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 70 b8-15: AC charge window 2, start minute

`ACChgStartMinute1`. The minute at which AC charge window 2 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | 0-59 | — | 0-59 | 0 | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| 6000XP | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 71 b0-7: AC charge window 2, end hour

`ACChgEndHour1`. The hour at which AC charge window 2 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | 0-23 | — | 0-23 | 0 | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| 6000XP | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 71 b8-15: AC charge window 2, end minute

`ACChgEndMinute1`. The minute at which AC charge window 2 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | 0-59 | — | 0-59 | 0 | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| 6000XP | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 72 b0-7: AC charge window 3, start hour

`ACChgStartHour2`. The hour at which AC charge window 3 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | 0-23 | — | 0-23 | 0 | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| 6000XP | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 72 b8-15: AC charge window 3, start minute

`ACChgStartMinute2`. The minute at which AC charge window 3 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | 0-59 | — | 0-59 | 0 | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| 6000XP | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 73 b0-7: AC charge window 3, end hour

`ACChgEndHour2`. The hour at which AC charge window 3 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | 0-23 | — | 0-23 | 0 | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| 6000XP | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 73 b8-15: AC charge window 3, end minute

`ACChgEndMinute2`. The minute at which AC charge window 3 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | 0-59 | — | 0-59 | 0 | very high | 6 | Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). |
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| 6000XP | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 74: PV charge priority power

`ChgFirstPowerCMD`. The most PV power that charges the battery ahead of the loads.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 kW | — | 0-255 | 0-255 | 0-120 | 0-120 | — | very high | 6 | A write goes up to the rated power: 120 on the 12 kW model. It applies only while charge first is active. |
| XR 60 | 0.1 kW | — | — | 0-540 | 0-160 | 0-165 | 50 | high | 6 | A write goes up to a limit set by the rated power: 165 at 18 kW, and 50 until the rating is set. |
| GridBOSS | — | — | — | — | — | 50-50 | 50 | n/a (inherited) | — |  |

## HR 75: PV charge priority stop SOC

`ChgFirstSOCLimit`. The SOC at which PV stops charging the battery ahead of the loads.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | 1-101 | — | 1-101 | 101 | low (user override) | 6 | Never published: the owner's decision. It acts only inside an AC First window (HR 152-157) and needs hybrid mode (HR 110 bit 10). 101 never stops. |
| 18kPV | 1 % | — | 0-100 | 0-100 | 0-100 | 0-100 | 100 | very high | 6 |  |
| 6000XP | 1 % | — | — | — | — | 1-101 | 101 | low (user override) | 6 | Never published: the owner's decision. It acts only inside an AC First window (HR 152-157) and needs hybrid mode (HR 110 bit 10). 101 never stops. Without hybrid mode, older firmware wastes the PV. |
| XR 60 | 1 % | — | — | — | 0-100 | 0-100 | 100 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-100 | 100 | n/a (inherited) | — |  |

## HR 76 b0-7: PV charge priority window 1, start hour

`ChgFirstStartHour`. The hour at which PV charge priority window 1 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 76 b8-15: PV charge priority window 1, start minute

`ChgFirstStartMinute`. The minute at which PV charge priority window 1 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 77 b0-7: PV charge priority window 1, end hour

`ChgFirstEndHour`. The hour at which PV charge priority window 1 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 23 | very high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 23 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 77 b8-15: PV charge priority window 1, end minute

`ChgFirstEndMinute`. The minute at which PV charge priority window 1 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 59 | very high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 59 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 78 b0-7: PV charge priority window 2, start hour

`ChgFirstStartHour1`. The hour at which PV charge priority window 2 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 78 b8-15: PV charge priority window 2, start minute

`ChgFirstStartMinute1`. The minute at which PV charge priority window 2 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 79 b0-7: PV charge priority window 2, end hour

`ChgFirstEndHour1`. The hour at which PV charge priority window 2 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 79 b8-15: PV charge priority window 2, end minute

`ChgFirstEndMinute1`. The minute at which PV charge priority window 2 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 80 b0-7: PV charge priority window 3, start hour

`ChgFirstStartHour2`. The hour at which PV charge priority window 3 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 80 b8-15: PV charge priority window 3, start minute

`ChgFirstStartMinute2`. The minute at which PV charge priority window 3 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 81 b0-7: PV charge priority window 3, end hour

`ChgFirstEndHour2`. The hour at which PV charge priority window 3 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 81 b8-15: PV charge priority window 3, end minute

`ChgFirstEndMinute2`. The minute at which PV charge priority window 3 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 82: Forced discharge power

`ForcedDischgPowerCMD`. The most power of a forced discharge.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 kW | — | 0-255 | 0-255 | 0-120 | 0-120 | — | very high | 6 | A write goes up to the rated power: 120 on the 12 kW model. It applies only while forced discharge is active; otherwise HR 65 is the limit. |
| XR 60 | 0.1 kW | — | — | 0-500 | 0-160 | 0-165 | 50 | high | 6 | A write goes up to a limit set by the rated power: 165 at 18 kW, and 50 until the rating is set. With App 0x08 on DSP 0x08 or 0x09 it limits every discharge. |
| GridBOSS | — | — | — | — | — | 50-50 | 50 | n/a (inherited) | — |  |

## HR 83: Forced discharge stop SOC

`ForcedDischgSOCLimit`. The SOC at which a forced discharge stops.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | 0-100 | 0-100 | 0-100 | 0-100 | 20 | very high | 6 |  |
| XR 60 | 1 % | — | — | — | 0-100 | 0-100 | 20 | high | 6 | Discharge resumes 5 % higher. |
| GridBOSS | — | — | — | — | — | 0-100 | 20 | n/a (inherited) | — |  |

## HR 84 b0-7: Forced discharge window 1, start hour

`ForcedDischgStartHour`. The hour at which forced discharge window 1 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 84 b8-15: Forced discharge window 1, start minute

`ForcedDischgStartMinute`. The minute at which forced discharge window 1 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 85 b0-7: Forced discharge window 1, end hour

`ForcedDischgEndHour`. The hour at which forced discharge window 1 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 85 b8-15: Forced discharge window 1, end minute

`ForcedDischgEndMinute`. The minute at which forced discharge window 1 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 86 b0-7: Forced discharge window 2, start hour

`ForcedDischgStartHour1`. The hour at which forced discharge window 2 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 86 b8-15: Forced discharge window 2, start minute

`ForcedDischgStartMinute1`. The minute at which forced discharge window 2 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 87 b0-7: Forced discharge window 2, end hour

`ForcedDischgEndHour1`. The hour at which forced discharge window 2 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 87 b8-15: Forced discharge window 2, end minute

`ForcedDischgEndMinute1`. The minute at which forced discharge window 2 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 88 b0-7: Forced discharge window 3, start hour

`ForcedDischgStartHour2`. The hour at which forced discharge window 3 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 88 b8-15: Forced discharge window 3, start minute

`ForcedDischgStartMinute2`. The minute at which forced discharge window 3 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 89 b0-7: Forced discharge window 3, end hour

`ForcedDischgEndHour2`. The hour at which forced discharge window 3 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 89 b8-15: Forced discharge window 3, end minute

`ForcedDischgEndMinute2`. The minute at which forced discharge window 3 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 90: Off-grid output voltage

`EPSVoltageSet`. The voltage of the off-grid (EPS) output. Only the listed values are accepted.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 V | 127, 200, 208, 220, 230, 240 | — | — | 208, 220, 230, 240, 277 | 127, 200, 208, 220, 230, 240 | 220 | high | 6 | 127 is per phase, for the three-phase 127/220 V option. |
| 18kPV | 1 V | — | — | — | 208, 220, 230, 240, 277 | 202, 208, 220, 230, 240 | 240 | high | 6 | Off grid, below 70 % of it the output is taken as failed. |
| 6000XP | 1 V | 127, 200, 208, 220, 230, 240 | — | — | 208, 220, 230, 240, 277 | 127, 200, 208, 220, 230, 240 | 240 | very high | 6 | 127 is per phase, for the three-phase 127/220 V option. The screen has it, the manual doesn't. The default is for a US unit. |
| XR 60 | 1 V | — | — | — | 208, 220, 230, 240, 277 | 202, 208, 220, 230, 240 | 240 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 202, 208, 220, 230, 240 | 240 | n/a (inherited) | — |  |

- **12000XP:** 127 = 127/220 V; 200 = 200/100 V; 208 = 208/120 V; 220 = 220/110 V; 230 = 230/115 V; 240 = 240/120 V
- **18kPV, XR 60, GridBOSS:** 202 = 202 V; 208 = 208 V; 220 = 220 V; 230 = 230 V; 240 = 240 V
- **6000XP:** 127 = 127/220 V; 200 = 200 V; 208 = 208 V; 220 = 220 V; 230 = 230 V; 240 = 240 V

## HR 91: Off-grid output frequency

`EPSFreqSet`. The frequency of the off-grid (EPS) output.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 Hz | 50, 60 | — | — | — | 50, 60 | 50 | very high | 6 | A cold boot reads 50, but the manual says 60. |
| 18kPV | 1 Hz | 50, 60 | — | — | — | 50, 60 | 50 | very high | 6 | ⚠️ Writing 60 also reloads the 60 Hz grid protection (HR 25-62) and HR 21. The screen calls it Grid Freq. ⚠️ From App 0x18 a write also resets the grid frequency limits and times to their defaults. |
| 6000XP | 1 Hz | 50, 60 | — | — | — | 50, 60 | 60 | very high | 6 | The default is for a US unit. |
| XR 60 | 1 Hz | — | — | — | — | 50, 60 | 50 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 50, 60 | 60 | n/a (inherited) | — |  |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 50 = 50 Hz; 60 = 60 Hz

## HR 92: Power factor curve, lock-in voltage

`LockInGridVForPFCurve`. The power factor curve starts above this grid voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | — | — | 0-3000; pdf 2300-3000 | 2415 | medium | 6 | Acts only with the Italian grid rule (HR 0 bits 0-4 = 8, HR 1 bit 3 clear), so not on a US unit: with HR 59 = 2, reactive power starts above this voltage. |
| XR 60 | 0.1 V | — | — | — | — | 0-3000 | 2415 | medium | 6 | Used with HR 59 = 2 and grid type 8. |
| GridBOSS | — | — | — | — | — | 0-3000 | 0 | n/a (inherited) | — |  |

## HR 93: Power factor curve, lock-out voltage

`LockOutGridVForPFCurve`. The power factor curve stops below this grid voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | — | — | 0-3000; pdf 1500-3000 | 2300 | medium | 6 | Acts only with the Italian grid rule (HR 0 bits 0-4 = 8, HR 1 bit 3 clear), so not on a US unit: with HR 59 = 2, reactive power stops below this voltage. |
| XR 60 | 0.1 V | — | — | — | — | 0-3000 | 2300 | medium | 6 | Used with HR 59 = 2 and grid type 8. |
| GridBOSS | — | — | — | — | — | 0-3000 | 0 | n/a (inherited) | — |  |

## HR 94: Q(V) curve, lock-in power

`LockInPowerForQVCurve`. The Q(V) curve starts above this output power.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | — | — | — | 0-100 | 20 | medium | 6 | Acts only with the Italian grid rule (HR 0 bits 0-4 = 8, HR 1 bit 3 clear), so not on a US unit: with HR 59 = 6 or 7, reactive power starts above this output power. |
| XR 60 | 1 % | — | — | — | — | 0-100 | 20 | medium | 6 | Used only with grid type 8. |
| GridBOSS | — | — | — | — | — | 0-100 | 0 | n/a (inherited) | — |  |

## HR 95: Q(V) curve, lock-out power

`LockOutPowerForQVCurve`. The Q(V) curve stops below this output power.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | — | — | — | 0-100 | 5 | medium | 6 | Acts only with the Italian grid rule (HR 0 bits 0-4 = 8, HR 1 bit 3 clear), so not on a US unit: with HR 59 = 6 or 7, reactive power stops below this output power. |
| XR 60 | 1 % | — | — | — | — | 0-100 | 5 | medium | 6 | Used only with grid type 8. |
| GridBOSS | — | — | — | — | — | 0-100 | 0 | n/a (inherited) | — |  |

## HR 96: Q(V) curve, delay

`DelayTimeForQVCurve`. How long the Q(V) curve waits before it responds.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 s or mains cycles | — | — | — | — | 0-65535; pdf 0-2000 | 5 | medium | 6 | With HR 1 bit 3 set (US), a smoothing time in seconds. With it clear, Q(V) waits this many mains cycles. |
| XR 60 | 1 s | — | — | — | — | 0-65535 | 5 | medium | 6 | Seconds on the US version (HR 1 bit 3 on), as a filter. Otherwise a delay in mains cycles. |
| GridBOSS | — | — | — | — | — | 0-65535 | 5 | n/a (inherited) | — |  |

## HR 97: Over-frequency derating, delay

`DelayTimeForOverFDerate`. How slowly the active power follows a high grid frequency.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 4 ms or 0.5 ms | — | — | — | — | 0-1000 | 0 | medium | 6 | With HR 1 bit 3 set (US), a smoothing time of about 4 ms per count at 50 Hz. With it clear, a wait of 0.5 ms per count before the derating starts. |
| XR 60 | 1 mains cycles | — | — | — | — | 0-1000 | 0 | medium | 6 | A filter that settles in about this many mains cycles. |
| GridBOSS | — | — | — | — | — | 0-1000 | 0 | n/a (inherited) | — |  |

## HR 98: Leftover word 98

`LeftoverWord98`. Reads 0 and stores nothing but 0. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | — | — | — | — | — | read-only | 0 | n/a (inherited) | — |  |

## HR 99: Charge voltage

`ChargeVoltRef_holding`. The lead-acid charge (absorb) voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | 480-590 | 500-590 | 500-580 | 500-590 | 480-590 | 574 | very high | 6 | It also caps the charge voltage that a lithium battery asks for (IR 83). Choosing lead-acid sets it to 56.4 V. Before App 0x07 the minimum is 50.0 V. |
| 18kPV | 0.1 V | — | — | 500-590 | — | 500-590 | 550 | very high | 4 float | Follows HR 144: see Linked limits. |
| 6000XP | 0.1 V | — | 500-590 | — | 500-590 | 480-590 | 574 | very high | 6 |  |
| XR 60 | 0.1 V | — | — | 750-1180 | — | 800-1180 | 1050 | high | 4 float | Follows HR 144: see Linked limits. |
| GridBOSS | — | — | — | — | — | 540-590 | 550 | n/a (inherited) | — |  |

## HR 100: Off-grid discharge cut-off voltage

`CutVoltForDischg`. Off grid, the battery stops discharging at this voltage. It counts only when discharge is controlled by voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | 400-560 | 400-560 | 400-520 | 400-560 | 420 | very high | 4 volt-cutoff | Follows HR 162, HR 169: see Linked limits. |
| 18kPV | 0.1 V | — | 400-520 | 400-560 | 400-520 | 400-560 | 400 | very high | 4 volt-cutoff | Follows HR 169: see Linked limits. |
| 6000XP | 0.1 V | — | 400-560 | — | 400-520 | 400-560 | 420 | very high | 4 volt-cutoff | Follows HR 162, HR 169: see Linked limits. |
| XR 60 | 0.1 V | — | — | 750-1180 | — | 750-1180 | 750 | high | 4 volt-cutoff | Follows HR 169: see Linked limits. |
| GridBOSS | — | — | — | — | — | 400-400 | 400 | n/a (inherited) | — |  |

## HR 101: Charge current limit

`ChargeCurr`. The most battery charging current, for lithium and lead-acid.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 A | — | 0-250 | 0-250 | 0-250 | 0-250 (0-3520 in parallel) | 250 | very high | 6 | With a shared battery, the master's value is for the whole system. From App 0x07 the highest value follows the rating (HR 0 bits 5-7): 180 A at 7.5 kW, 230 A at 10 kW, 270 A at 14 kW, else 250 A. |
| 18kPV | 1 A | — | 0-250 | 0-4000 | 0-250 | 0-250 | — | very high | 6 | Up to App 0x1C the highest value follows the rating (250 only at 12 kW). From 0x1E it is 4000. |
| 6000XP | 1 A | — | 0-125 | 0-140 | 0-250 | 0-110 (0-3520 in parallel) | 110 | very high | 6 | Up to 125 A on rating codes 6 and 7 (HR 0 bits 5-7), and up to 3520 A in parallel. |
| XR 60 | 1 A | — | — | 0-160 | 0-250 | 0-2240 | 120 | high | 6 | The inverter and battery limits are far below the write range. |
| GridBOSS | — | — | — | — | — | 0-104 | 104 | n/a (inherited) | — |  |

## HR 102: Discharge current limit

`DischgCurr`. The most battery discharging current.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 A | — | 1-250 | 0-250 | 0-250 | 0-250 (0-3520 in parallel) | 250 | very high | 6 | With a shared battery, the master's value is for the whole system. From App 0x07 the highest value follows the rating (HR 0 bits 5-7): 180 A at 7.5 kW, 230 A at 10 kW, 270 A at 14 kW, else 250 A. |
| 18kPV | 1 A | — | 0-250 | 0-4000 | 0-250 | 0-250 | — | very high | 6 | Up to App 0x1C the highest value follows the rating (250 only at 12 kW). From 0x1E it is 4000. |
| 6000XP | 1 A | — | 10-140 | 0-140 | 0-250 | 0-110 (0-3520 in parallel) | 110 | very high | 6 | EG4's Monitor Center scripts also give 140 A, but a write above 110 is refused on rating codes 1-5. Codes 6 and 7 accept 140 A, and a parallel system up to 3520 A. |
| XR 60 | 1 A | — | — | 0-655 | 0-250 | 0-2240 | 120 | high | 6 | The inverter and battery limits are far below the write range. |
| GridBOSS | — | — | — | — | — | 0-104 | 104 | n/a (inherited) | — |  |

## HR 103: Export (feed-in) power limit

`MaxBackFlow`. Cap on the power sent out to the grid. It only matters while export is enabled (HR 21 bit 15).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 0-100 | — | 0-100 | — | 0-255 | 0 | low (user override) | 6 | Clearing HR 21 bit 15 on the screen zeroes it. |
| 18kPV | 0.1 kW | — | 0-255 | 0-255 | 0-255 | 0-255 | 0 | very high | 5 | Needs HR 21 bit 15. Clearing HR 21 bit 15, or setting HR 110 bit 1, zeroes it. |
| 6000XP | — | — | — | — | — | 0-255 | 0 | low (user override) | 6 | No screen or manual shows it, so its unit isn't traced. |
| XR 60 | 0.1 kW | — | — | 0-540 | 0-180 | 0-4095 | 0 | high | 5 | Needs HR 21 bit 15. Clearing HR 21 bit 15, or setting HR 110 bit 1 or 2, zeroes it. |
| GridBOSS | — | — | — | — | — | 0-255 | 120 | n/a (inherited) | — |  |

## HR 104: Switch between charge and discharge (command)

`DischgChgSWCMD`. Flips the direction of the battery power, by the Modbus PDF. No model takes a write or shows an effect.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | option | — | — | — | — | read-only | 0 | low | — | Refused unless HR 0 bits 0-4 are 8 (Italy); then 0-2. |
| XR 60 | — | — | — | — | — | read-only | 0 | low | — | Refused unless HR 0 bits 0-4 are 8 (Italy); then 0-2. |
| GridBOSS | — | — | — | — | — | 0-0 | 0 | n/a (inherited) | — |  |

- **18kPV, XR 60:** 0 = none; 1 = discharge to charge; 2 = charge to discharge
- **GridBOSS:** 0 = none

## HR 105: On-grid discharge cut-off SOC

`EOD`. With the grid present, the battery stops discharging at this SOC. The voltage form is HR 169.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 10-100 | — | 10-90 | 10-90 | 10-100; pdf 10-90 | 15 | very high | 4 soc-cutoff | HR 120 bits 4-5 choose between this and the voltage. App 0x03-0x04 accept at most 90. Follows HR 125: see Linked limits. |
| 18kPV | 1 % | — | 0-90 | 0-90 | 10-90 | 0-90 | 10 | very high | 4 soc-cutoff | HR 179 bit 10 chooses between this and the voltage. Up to 100 from App 0x1F. Follows HR 125: see Linked limits. |
| 6000XP | 1 % | — | 0-90 | — | 10-90 | 10-100 | 15 | very high | 4 soc-cutoff | HR 120 bits 4-5 choose between this and the voltage. Follows HR 125: see Linked limits. |
| XR 60 | 1 % | — | — | — | 10-90 | 0-100 | 10 | high | 4 soc-cutoff | Follows HR 125: see Linked limits. |
| GridBOSS | — | — | — | — | — | 0-90 | 10 | n/a (inherited) | — |  |

## HR 106: Discharge temperature, lowest

`TemprLowerLimitDischg`. The lowest battery temperature for discharging. It is for lead-acid batteries, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 °C | — | — | — | — | -32768..100 | -200 | n/a (unused) | 6 |  |
| 18kPV | 0.1 °C | — | — | — | — | -32768..100 | -200 | medium | 6 | Acts only with lead-acid, HR 1 bit 3 clear and HR 0 bits 0-4 = 2 or 3 (Australia, New Zealand), so not on a US unit. Discharging stops below it and is allowed again 5 °C above. |
| 6000XP | 0.1 °C | — | — | — | — | -32768..100 | -200 | n/a (unused) | 6 |  |
| XR 60 | 0.1 °C | — | — | — | — | -32768..100 | -200 | medium | 6 | The firmware compares it with a temperature, with a margin of 5 °C. |
| GridBOSS | — | — | — | — | — | -32768..100 | -200 | n/a (inherited) | — |  |

## HR 107: Discharge temperature, highest

`TemprUpperLimitDischg`. The highest battery temperature for discharging. It is for lead-acid batteries, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 °C | — | — | — | — | 300-32767 | 550 | n/a (unused) | 6 |  |
| 18kPV | 0.1 °C | — | — | — | — | 300-32767 | 550 | medium | 6 | Acts only with lead-acid, HR 1 bit 3 clear and HR 0 bits 0-4 = 2 or 3 (Australia, New Zealand), so not on a US unit. Discharging stops above it and is allowed again 5 °C below. |
| 6000XP | 0.1 °C | — | — | — | — | 300-32767 | 550 | n/a (unused) | 6 |  |
| XR 60 | 0.1 °C | — | — | — | — | 300-32767 | 550 | medium | 6 | The firmware compares it with a temperature, with a margin of 5 °C. |
| GridBOSS | — | — | — | — | — | 300-32767 | 550 | n/a (inherited) | — |  |

## HR 108: Charge temperature, lowest

`TemprLowerLimitChg`. The lowest battery temperature for charging. It is for lead-acid batteries, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 °C | — | — | — | — | -32768..100 | 0 | n/a (unused) | 6 |  |
| 18kPV | 0.1 °C | — | — | — | — | -32768..100 | 0 | medium | 6 | Acts only with lead-acid, HR 1 bit 3 clear and HR 0 bits 0-4 = 2 or 3 (Australia, New Zealand), so not on a US unit. Charging stops below it and is allowed again 5 °C above. |
| 6000XP | 0.1 °C | — | — | — | — | -32768..100 | 0 | n/a (unused) | 6 |  |
| XR 60 | 0.1 °C | — | — | — | — | -32768..100 | 0 | medium | 6 | The firmware compares it with a temperature, with a margin of 5 °C. |
| GridBOSS | — | — | — | — | — | -32768..100 | 0 | n/a (inherited) | — |  |

## HR 109: Charge temperature, highest

`TemprUpperLimitChg`. The highest battery temperature for charging. It is for lead-acid batteries, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 °C | — | — | — | — | 300-32767 | 400 | n/a (unused) | 6 |  |
| 18kPV | 0.1 °C | — | — | — | — | 300-32767 | 400 | medium | 6 | Acts only with lead-acid, HR 1 bit 3 clear and HR 0 bits 0-4 = 2 or 3 (Australia, New Zealand), so not on a US unit. Charging stops above it and is allowed again 5 °C below. |
| 6000XP | 0.1 °C | — | — | — | — | 300-32767 | 400 | n/a (unused) | 6 |  |
| XR 60 | 0.1 °C | — | — | — | — | 300-32767 | 400 | medium | 6 | The firmware compares it with a temperature, with a margin of 5 °C. |
| GridBOSS | — | — | — | — | — | 300-32767 | 400 | n/a (inherited) | — |  |

## HR 110 b0: Off-grid without a battery

`FunctionEn1_ubPVGridOffEn`. Lets the inverter supply its off-grid output from PV alone, with no battery.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 1 | very high | 3 |  |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | very high | 3.3 | The screen calls it No Battery. |
| 6000XP | bool | — | — | — | — | 0-1 | 1 | high | 3 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | medium | 3.3 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 110 b1: Fast zero export

`FunctionEn1_ubFastZeroExport`. Tightens the control that keeps power from being exported.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 | Stored, but nothing uses it. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | very high | 3.3 | The DSP's export limit goes to 0 W. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.3 | Sets the export limit to 0. Writing it also clears HR 21 bit 15 and HR 103. |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 110 b2: Micro-grid

`FunctionEn1_ubMicroGridEn`. For a generator wired to the grid terminal.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 | Stored, but nothing uses it. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | very high | 3.3 | Exports nothing, takes 45-65 Hz, caps the input at HR 177 and charges to HR 197 or HR 195, after about 5 minutes. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.3 | Widens the grid frequency window to 45-65 Hz. |
| GridBOSS | bool | — | — | — | — | 0-1 | 0 | medium | — | Setting it opens the frequency limits (HR 27, 28, 42, 43, 46, 47, 50, 51) to 45-65 Hz and clears several bits of HR 21. Clearing it doesn't bring them back. |

## HR 110 b3: Shared battery

`FunctionEn1_ubBatShared`. The units of a parallel system share one battery bank.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | very high | 3 | Writing HR 112 sets or clears it. While HR 112 isn't 0, it widens the limits of HR 101 and 102 to the whole system. |
| 18kPV | bool | — | — | — | — | 0-1 | 1 | very high | 3.3 |  |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 1 | medium | 3.3 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 110 b4: Charge last

`FunctionEn1_ubChgLastEn`. Battery charging gets PV power last.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 | Stored, but nothing uses it. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | very high | 3.3 | The battery gets PV only when the inverter can't put out more: its output is within about 50 W of its limit. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.3 | While it is set and nothing asks for charging, the battery gets no charge power, even from surplus PV. |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 110 b5-6: CT ratio

`FunctionEn1_CTSampleRatio`. The winding ratio of the grid CT.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-2 | — | — | — | 0-2 | 0 | high | 3 | The screen shows it only while HR 226 bit 2 (grid CT connection) is on. |
| 18kPV | option | 0-2 | — | 0-2 | 0-2 | 0-2 | 0 | very high | 3.3 | The CT that comes with it is 3000:1. From DSP 0x1F it forms one number with bits 12-13: bits 12-13 times 4 plus this. 3 is then 4000:1 and 4 is 6000:1. |
| 6000XP | option | 0-2 | — | — | — | 0-2 | 0 | high (user override) | 3 | Works only with HR 226 bit 2 on, from DSP 0x0E. |
| XR 60 | option | — | — | — | 0-2 | 0-3 | 0 | high | 3.3 | 3 is on no list. The DSP scales it like 1000:1. |
| GridBOSS | — | — | — | — | — | 0-3 | 1 | n/a (inherited) | — | ⚠️ Changing it restarts the unit. |

- **12000XP, 18kPV, 6000XP, XR 60:** 0 = 1000:1; 1 = 3000:1; 2 = 2000:1

## HR 110 b7: Buzzer

`FunctionEn1_b7`. Enables the buzzer. The Modbus PDF doesn't name this bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 1 | high | 3 |  |
| 6000XP | bool | — | — | — | — | 0-1 | 1 | high | 3 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — | Cleared at every start. |

## HR 110 b10: Hybrid mode

`FunctionEn1_b10`. Enables hybrid mode. The Modbus PDF doesn't name this bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | low (user override) | 3 | Never published: the owner's decision. Exporting also needs HR 21 bit 15. |
| 18kPV | bool | — | — | — | — | 0-1 | 1 | low | 3.3 | Off, the DSP doesn't go into the grid-tied states. On by default, and HR 241 writes it. Don't change it. On no screen; read in the DSP's code, not run. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | low (user override) | 3 | Never published: the owner's decision. |
| XR 60 | bool | — | — | — | — | 0-1 | 1 | low | 3.3 | While it is clear, the inverter doesn't connect to the grid. |
| GridBOSS | — | — | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 110 b12-13: PV CT ratio

`FunctionEn1_PVCTSampleRatio`. The winding ratio of a CT on the PV side, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-3; pdf 0-1 | 0 | n/a (unused) | 3 | Stored, but nothing uses it. |
| 6000XP | option | — | — | — | — | 0-3 | 0 | n/a (unused) | 3 |  |
| GridBOSS | — | — | — | — | — | 0-3 | 0 | n/a (inherited) | — |  |

- **12000XP, 6000XP, GridBOSS:** 0 = 1000:1; 1 = 3000:1

## HR 110 b14: Green function

`FunctionEn1_b14`. Saves power by switching off an idle off-grid output. The Modbus PDF doesn't name this bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 | Off grid, the output goes off after 10 s under 2.5 W, then tests for a load for 0.2 s every 3 s. The 60 W and 10 minutes in the manuals aren't in the firmware. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 | Off grid, the output goes off after 10 s under 1.0 W, then tests for a load for 0.2 s every 3 s. The 60 W and 10 minutes in the manual aren't in the firmware. |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 110 b15: Battery ECO

`FunctionEn1_b15`. Switches to bypass once the battery is down to the on-grid cut-off while AC charging is off. The Modbus PDF doesn't name this bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 |  |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | low | 3.3 | The DSP takes it once at power-up, and it changes how the relays are switched. The inverter clears it at start with some DSP versions. On no screen. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | low | 3.3 | Not Battery ECO here: read once at start on single units, where it changes the order in which the relays are switched. |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 110 b7: Generator test run

`GeneratorTestRun`. Runs the generator for a while without charging from it, then clears itself. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | bool | — | — | — | — | 0-1 | 0 | low | 3.3 | 1 starts the generator although the battery doesn't need it, for about 20 minutes, without charging from it. It clears itself then, or if no generator power comes within 2 minutes, and at every start. Other models have the buzzer switch here. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | low | 3.3 | Starts the generator for 20 minutes, then clears itself. Not the buzzer that other models have here. |

## HR 110 b12-13: CT ratio, upper part

`CTSampleRatio_high`. The upper two bits of the CT ratio. The Modbus PDF calls them the ratio of a PV CT.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | option | — | — | — | — | 0-3 | 0 | high | 3.3 | With bits 5-6 one number: 0 = 1000:1, 1 = 3000:1, 2 = 2000:1, 3 = 4000:1, 4 = 6000:1. From DSP 0x1F; before, it has no effect. |
| XR 60 | option | — | — | — | — | 0-3 | 0 | low | 3.3 | With bits 5-6 one number: bits 12-13 times 4 plus bits 5-6. |

## HR 110 b14: Off-grid mode

`OffGridMode`. Runs from PV and battery, with the grid as a backup only. It isn't a grid outage. The Modbus PDF doesn't name this bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | bool | — | — | — | — | 0-1 | 0 | high | 3.3 | On no screen. With DSP 0x12-0x25 it works all day. From App 0x26 only in the time windows of HR 269-274, which cover the whole day by default. The other models have the green function here. |
| XR 60 | bool | — | — | — | 0-1 | 0-1 | 0 | high | 3.3 | Stays off the grid while the battery is above the on-grid discharge limit (HR 105, or HR 169 by voltage), and connects again below it. |

## HR 111: Send stored history (command)

`HistoryDays`. Days of stored records to send again, 1-90. Goes back to 0 by itself.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 days | — | — | — | — | 0-90 | 0 | low | — |  |

## HR 112: Parallel system type

`SetSystemType`. This unit's role in a parallel system. The codes depend on the model.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0, 1, 3 | 0, 1, 3 | 0-1, 3 | 0-4 | 0, 1, 3 | 0 | very high | 2 | A write also sets HR 110 bit 3 and HR 113, and from App 0x07 HR 176 and HR 177. |
| 18kPV | option | 0-3 | — | 1-4 | 0-4 | 1-4 | 1 | very high | 6 | A single unit uses 1, the manual's default. A write of 0 is refused. From App 0x16, 4 sets 2 x 208 master: it is stored as 0, and a stored 0 (also one set on the LCD) reads 4. Before, 4 is refused and it reads 0. |
| 6000XP | option | 0, 1, 3 | 0, 1, 3 | — | 0-4 | 0, 1, 3 | 0 | very high | 2 | A write also sets HR 110 bit 3 and HR 113, and HR 176 and HR 177. |
| XR 60 | option | — | — | — | 0-4 | 1-4 | 1 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 1-4 | 1 | n/a (inherited) | — |  |

- **12000XP, 6000XP:** 0 = not parallel; 1 = single-phase; 3 = three-phase
- **18kPV:** 0 = 2 x 208 master; 1 = 1-phase master; 2 = slave; 3 = 3-phase master
- **XR 60:** 1 = 1-phase master; 2 = slave; 3 = 3-phase master; 4 = 2 x 208 master

## HR 113: Phase in a parallel system

`SetComposedPhase`. This unit's output phase in a three-phase parallel system. 0 is unset.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | 1-3 | — | 1-3 | 1 | very high | 3 | A write needs HR 112 = 3. With HR 112 = 1 only 1 is accepted. |
| 18kPV | option | — | — | 1-3 | — | any value; not stored | — | very high | — | The inverter finds its phase by itself: a write is acknowledged and changes nothing. |
| 6000XP | option | — | — | — | — | 1-3 | 1 | very high | 3 | A write needs HR 112 = 3. With HR 112 = 1 only 1 is accepted. |
| XR 60 | option | — | — | — | — | any value; not stored | 1 | high | — |  |
| GridBOSS | — | — | — | — | — | any value; not stored | 17 | n/a (inherited) | — |  |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 1 = U (R); 2 = V (S); 3 = W (T)

## HR 114: Clear parallel fault (command)

`ClearFunction`. Writing 1 clears the fault code of the parallel system, by the Modbus PDF. EG4's site has it as the Clear Function button.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | — | — | — | — | — | write-only command | — | high | — | A read gives 1 while the parallel bus is in use, else 0; a write is a command. |
| XR 60 | — | — | — | — | — | write-only command | 0 | medium | 6 | It clears the seven parallel-system faults (E008-E011, E015, E028, E029) and the three parallel warnings (W012-W014), and nothing else. |
| GridBOSS | — | — | — | — | — | 0-0 | 0 | n/a (inherited) | — |  |

## HR 115: Over-frequency derating, start

`OVFDerateStartPoint`. Power falls above this grid frequency.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.01 Hz | — | — | — | — | 5001-6699; pdf 5000-5200 | 5004 | medium | 4 ovf-derate | ⚠️ From App 0x25 the unit is 0.001 Hz, not 0.01 Hz. Follows HR 124: see Linked limits. |
| XR 60 | 0.01 Hz | — | — | — | — | 5001-6699 | 5004 | medium | 4 ovf-derate | Follows HR 124: see Linked limits. |
| GridBOSS | — | — | — | — | — | 5001-6303 | 6004 | n/a (inherited) | — |  |

## HR 116: Grid import that starts discharge

`PtoUserStartdischg`. The battery starts discharging for the loads once the grid import is above this.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 W | — | 50-100 | — | 0-65535 | 1-65535 | 100 | very high | 4 dischg-start | The v2.7.6 manual gives only the minimum, 50; the range is v2.4.2's. While HR 117 is still at its default, -50, a write of 0 is accepted too. From 3277 W on the DSP wraps and the battery discharges (docs/31 Q154). Follows HR 117: see Linked limits. |
| XR 60 | 1 W | — | — | — | 0-65535 | 1-65535 | 100 | high | 4 dischg-start | Discharge starts 50 W below it. From App 0x08 a write goes up to 32767. Follows HR 117: see Linked limits. |
| GridBOSS | — | — | — | — | — | 0-65535 | 100 | n/a (inherited) | — |  |

## HR 117: Leftover word 117

`LeftoverWord117`. Reads 0 and stores nothing but 0. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | — | — | — | — | — | 0-99 | -50 | n/a (inherited) | — |  |

## HR 118: Discharge derating, start voltage

`VbatStartDerating`. Below this voltage the discharge power of a lead-acid battery is reduced.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | 0-1000 | — | 400-569 | 400 | very high | 5 | Follows HR 99, HR 100: see Linked limits. |
| XR 60 | 0.1 V | — | — | — | — | 750-1159 | 750 | medium | 5 | Follows HR 99, HR 100: see Linked limits. |
| GridBOSS | — | — | — | — | — | 400-529 | 400 | n/a (inherited) | — |  |

## HR 119: CT power offset

`wCT_PowerOffset`. Added to the power that the grid CT measures. Import is positive.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 W | -200..200 | — | -199..199 | — | -199..199 | 20 | very high | 5 | The screen goes in steps of 5 W. |
| 18kPV | 1 W | — | — | -1000..1000 | -1000..1000 | -9999..9999 | -400 | high | 6 | A write takes any word. The Monitor Center allows -1000 to 1000. |
| 6000XP | 1 W | — | — | — | — | -199..199 | 20 | very high | 5 | The Lux version's manual gives -200 to 200. |
| XR 60 | 1 W | — | — | — | -1000..1000 | -9999..9999 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | -9999..9999 | 0 | n/a (inherited) | — |  |

## HR 120 b0: Half-hour AC-charge start enable

`stSysEnable_HalfHourACChrStartEn`. By the Modbus PDF, the enable for the half-hour schedule table in HR 126-131. No reader is traced.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 6 |  |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | low | 6 | Stored, but nothing uses it. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 6 | Stored, but nothing uses it. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 6 | Stored, but nothing uses it. |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 120 b1-3: AC charge based on

`stSysEnable_ACChargeType`. What decides when the battery charges from the grid.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-5 | — | 0-5 | 0-5 | 0-7 | 0 | very high | 6 | 6 and 7 become 1 at boot. |
| 6000XP | option | 0-5 | — | — | 0-5 | 0-7 | 0 | very high | 6 | The screen shows 6 and 7 as time windows. |
| XR 60 | option | — | — | — | 0-2 | 0-7 | 0 | high | 6 | Some values stop the AC-charge time windows from applying, which fits 1. EG4 Connect offers only 0-2. |
| GridBOSS | — | — | — | — | — | 0-7 | 0 | n/a (inherited) | — |  |

- **12000XP, 6000XP, GridBOSS:** 0 = off; 1 = time windows (HR 68-73); 2 = battery voltage (HR 158/159); 3 = SOC (HR 160/161); 4 = voltage and time; 5 = SOC and time
- **XR 60:** 0 = time; 1 = SOC or voltage; 2 = time and SOC or voltage

## HR 120 b4-5: Discharge control

`stSysEnable_DischgCtrlType`. Whether the discharge limits are read as battery voltage or as SOC.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-1 | — | 0-1 | — | 0-3 | 1 | very high | 6 | 2 and 3 become 0 or 1 at boot, by battery type. Also switches the On Grid EOD row on the screen. |
| 18kPV | option | — | — | — | — | 0-3 | 0 | low | 6 | Stored, not shown. HR 179 bit 10 is the discharge page's selector. |
| 6000XP | option | 0-1 | — | — | — | 0-3 | 1 | very high | 6 | The screen follows bit 4 only. |
| XR 60 | option | — | — | — | — | 0-3 | 0 | n/a (unused) | 6 | Stored, but nothing uses it: HR 179 bits 9 and 10 make this choice. |
| GridBOSS | — | — | — | — | — | 0-3 | 0 | n/a (inherited) | — |  |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = voltage; 1 = SOC

## HR 120 b6: On-grid end of discharge based on

`stSysEnable_OnGridEODType`. By the Modbus PDF, whether the on-grid end of discharge uses SOC (HR 105) or voltage (HR 169). No screen shows it.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-1 | 0 | low | 6 | Reaches the DSP, which never tests it. |
| 18kPV | option | — | — | — | — | 0-1 | 0 | low | 6 | Stored, but nothing uses it. |
| 6000XP | option | — | — | — | — | 0-1 | 0 | low | 6 | Reaches the DSP, which never tests it. |
| XR 60 | option | — | — | — | — | 0-1 | 0 | n/a (unused) | 6 | Stored, but nothing uses it. |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = voltage; 1 = SOC

## HR 120 b7: Generator charge based on

`stSysEnable_GenChargeType`. Whether generator charging starts and stops on battery voltage or on SOC (HR 194-197).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-1 | — | 0-1 | 0-1 | 0-1 | 1 | very high | 6 |  |
| 18kPV | option | — | — | — | 0-1 | 0-1 | 0 | low | 6 | Stored, but nothing acts on it. HR 179 bit 9 makes this choice. |
| 6000XP | option | — | — | — | 0-1 | 0-1 | 1 | very high | 6 | The default is the emulated code's; the manual says voltage. |
| XR 60 | option | — | — | — | — | 0-1 | 0 | n/a (unused) | 6 | Stored, but nothing uses it: HR 179 bits 9 and 10 make this choice. |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — | HR 179 bit 9 makes this choice. |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = voltage; 1 = SOC

## HR 120 b1-3: AC charge waits for the start threshold

`ACChargeWaitForStart`. Whether charging from the grid waits until the battery falls to the start threshold (HR 160 or HR 158), at any hour, or follows the time windows. These are the Modbus PDF's ACChargeType bits, with another meaning.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | option | 0-1 | — | — | 0-2 | 0-7 | 0 | high | 6 | With 0 the battery charges inside the time windows, HR 68-73. With 1 the windows don't count: it charges at any hour, once the start threshold is reached. 2-7 act as 0, but from App 0x20 2 means both, the windows and the start threshold. HR 179 bit 9 picks SOC or voltage. |

- **18kPV:** 0 = in the time windows, whenever below the stop limit; 1 = at any time, once at the start threshold

## HR 121: Q(V) curve, Q2

`Q2_QV`. The reactive power at an inner point of the Q(V) curve. The Modbus PDF gives 0.1 V, which doesn't fit what a write accepts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | — | — | — | — | — | 0-80 | 0 | medium | 6 | The reactive power at the inner points of the Q(V) curve, HR 55 and HR 57. With HR 1 bit 3 set also the first point of the Q(P) curve (HR 59 = 2). |
| XR 60 | 1 % | — | — | — | — | 0-80, 100-180 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 0-80 | 0 | n/a (inherited) | — |  |

## HR 122: Leftover word 122

`LeftoverWord122`. Stored and read back; nothing uses it. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | — | — | — | — | — | 0-65535 | 0 | n/a (inherited) | — |  |

## HR 123: Region and service flags

`RegionFlags`. Bit 0 says 60 Hz, bit 1 marks two of the grid standards, bit 2 keeps HR 17 across a restart. Writes have no effect.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bits | — | — | — | — | 0-1 | 0 | low | — |  |

## HR 124: Over-frequency derating, end

`OVFDerateEndPoint`. The grid frequency at which the derating ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.01 Hz | — | — | — | — | 5002-6700; pdf 5000-5200 | 6304 | medium | 4 ovf-derate | Follows HR 115: see Linked limits. |
| XR 60 | 0.01 Hz | — | — | — | — | 5002-6700 | 6304 | medium | 4 ovf-derate | Only for grid type 8. Others use the slope in HR 136. Follows HR 115: see Linked limits. |
| GridBOSS | — | — | — | — | — | 6005-6700 | 6304 | n/a (inherited) | — |  |

## HR 125: Off-grid discharge cut-off SOC

`SOCLowLimitForEPSDischg`. Off grid, the battery stops discharging at this SOC. The voltage form is HR 100.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 0-100 | 0-90 | 0-90 | 0-90 | 0-100 | 15 | very high | 4 soc-cutoff | Follows HR 105, HR 164: see Linked limits. |
| 18kPV | 1 % | — | 0-90 | 0-90 | 0-90 | 0-90 | 0 | very high | 4 soc-cutoff | Follows HR 105: see Linked limits. |
| 6000XP | 1 % | — | 0-90 | — | 0-90 | 0-100 | 15 | very high | 4 soc-cutoff | Follows HR 105, HR 164: see Linked limits. |
| XR 60 | 1 % | — | — | — | 0-90 | 0-100 | 0 | high | 4 soc-cutoff | Follows HR 105: see Linked limits. |
| GridBOSS | — | — | — | — | — | 0-10 | 0 | n/a (inherited) | — |  |

## HR 126: Half-hour marks, 00:00-04:00

`OptimalChg_DisChg_Time0_7`. Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-65535 | 0 | medium | 6 | 1 allows AC charging in that half hour; 0, 2 and 3 do nothing. Used only while HR 120 bits 1-3 aren't 0, so when AC charging goes by time. |
| 18kPV | option | — | — | — | — | 0-65535 | 0 | medium | 6 | Mark 1 = AC charge, 2 = charge first, 3 = forced discharge in that half hour, each only while its switch is on (HR 21 bit 7, 11, 10). AC charge also needs HR 120 bits 1-3 other than 1. |
| 6000XP | option | — | — | — | — | 0-65535 | 0 | medium | 6 | 1 allows AC charging in that half hour; 0, 2 and 3 do nothing. Used only while HR 120 bits 1-3 aren't 0, so when AC charging goes by time. |
| XR 60 | option | — | — | — | — | 0-65535 | 0 | medium | 6 | Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. |
| GridBOSS | — | — | — | — | — | 0-65535 | 0 | n/a (inherited) | — |  |

## HR 127: Half-hour marks, 04:00-08:00

`OptimalChg_DisChg_Time8_15`. Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-65535 | 0 | medium | 6 | As HR 126. |
| 18kPV | option | — | — | — | — | 0-65535 | 0 | medium | 6 | Mark 1 = AC charge, 2 = charge first, 3 = forced discharge in that half hour, each only while its switch is on (HR 21 bit 7, 11, 10). AC charge also needs HR 120 bits 1-3 other than 1. |
| 6000XP | option | — | — | — | — | 0-65535 | 0 | medium | 6 | As HR 126. |
| XR 60 | option | — | — | — | — | 0-65535 | 0 | medium | 6 | Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. |
| GridBOSS | — | — | — | — | — | 0-65535 | 0 | n/a (inherited) | — |  |

## HR 128: Half-hour marks, 08:00-12:00

`OptimalChg_DisChg_Time16_23`. Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-65535 | 0 | medium | 6 | As HR 126. |
| 18kPV | option | — | — | — | — | 0-65535 | 0 | medium | 6 | Mark 1 = AC charge, 2 = charge first, 3 = forced discharge in that half hour, each only while its switch is on (HR 21 bit 7, 11, 10). AC charge also needs HR 120 bits 1-3 other than 1. |
| 6000XP | option | — | — | — | — | 0-65535 | 0 | medium | 6 | As HR 126. |
| XR 60 | option | — | — | — | — | 0-65535 | 0 | medium | 6 | Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. |
| GridBOSS | — | — | — | — | — | 0-65535 | 0 | n/a (inherited) | — |  |

## HR 129: Half-hour marks, 12:00-16:00

`OptimalChg_DisChg_Time24_31`. Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-65535 | 0 | medium | 6 | As HR 126. |
| 18kPV | option | — | — | — | — | 0-65535 | 0 | medium | 6 | Mark 1 = AC charge, 2 = charge first, 3 = forced discharge in that half hour, each only while its switch is on (HR 21 bit 7, 11, 10). AC charge also needs HR 120 bits 1-3 other than 1. |
| 6000XP | option | — | — | — | — | 0-65535 | 0 | medium | 6 | As HR 126. |
| XR 60 | option | — | — | — | — | 0-65535 | 0 | medium | 6 | Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. |
| GridBOSS | — | — | — | — | — | 0-65535 | 0 | n/a (inherited) | — |  |

## HR 130: Half-hour marks, 16:00-20:00

`OptimalChg_DisChg_Time32_39`. Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-65535 | 0 | medium | 6 | As HR 126. |
| 18kPV | option | — | — | — | — | 0-65535 | 0 | medium | 6 | Mark 1 = AC charge, 2 = charge first, 3 = forced discharge in that half hour, each only while its switch is on (HR 21 bit 7, 11, 10). AC charge also needs HR 120 bits 1-3 other than 1. |
| 6000XP | option | — | — | — | — | 0-65535 | 0 | medium | 6 | As HR 126. |
| XR 60 | option | — | — | — | — | 0-65535 | 0 | medium | 6 | Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. |
| GridBOSS | — | — | — | — | — | 0-65535 | 0 | n/a (inherited) | — |  |

## HR 131: Half-hour marks, 20:00-00:00

`OptimalChg_DisChg_Time40_47`. Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-65535 | 0 | medium | 6 | As HR 126. |
| 18kPV | option | — | — | — | — | 0-65535 | 0 | medium | 6 | Mark 1 = AC charge, 2 = charge first, 3 = forced discharge in that half hour, each only while its switch is on (HR 21 bit 7, 11, 10). AC charge also needs HR 120 bits 1-3 other than 1. |
| 6000XP | option | — | — | — | — | 0-65535 | 0 | medium | 6 | As HR 126. |
| XR 60 | option | — | — | — | — | 0-65535 | 0 | medium | 6 | Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. |
| GridBOSS | — | — | — | — | — | 0-65535 | 0 | n/a (inherited) | — |  |

## HR 132 b0-7: Cell voltage, lower limit

`BatCellVoltLow`. The lowest cell voltage, by the Modbus PDF. Which byte it is isn't stated.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | — | — | 1-200 | 0 | medium | — | Must stay below the upper limit in use, so every write is refused while the register is 0. A write sets HR 100 to this times the cells in series (HR 133). |
| XR 60 | 0.1 V | — | — | — | — | 1-200 | 0 | medium | — | Must stay below the upper limit in use, so every write is refused while the register is 0. A write sets HR 100 to this times the cells in series (HR 133). |
| GridBOSS | — | — | — | — | — | 0-0 | 0 | n/a (inherited) | — |  |

## HR 132 b8-15: Cell voltage, upper limit

`BatCellVoltHigh`. The highest cell voltage, by the Modbus PDF. Which byte it is isn't stated.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | — | — | 1-200 | 0 | medium | — | Must stay above the lower limit in use, so every write is refused while the register is 0. A write sets HR 99 to this times the cells in series, less 10.0 V. |
| XR 60 | 0.1 V | — | — | — | — | 1-200 | 0 | medium | — | Must stay above the lower limit in use, so every write is refused while the register is 0. A write sets HR 99 to this times the cells in series, less 10.0 V. |
| GridBOSS | — | — | — | — | — | 0-0 | 0 | n/a (inherited) | — |  |

## HR 133 b0-7: Cells in series

`BatCellSerialNum`. The number of battery cells in series.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 15-16 | 15 | n/a (unused) | 6 | Stored and range-checked, but nothing uses it. |
| 18kPV | — | — | — | — | — | 1-200 | 0 | medium | 2.3 | **Don't write it while HR 132 is 0, its default:** the write then sets HR 99 to 65436 and HR 100 to 0. A write sets HR 99 to the upper cell voltage times the cells, less 10.0 V, and HR 100 to the lower cell voltage times the cells. |
| 6000XP | — | — | — | — | — | 15-16 | 15 | medium | 6 | Choosing lithium type 30 sets 15, and type 31 sets 16. Without battery communication, the inverter uses it to scale the battery voltage to 16 cells. |
| XR 60 | — | — | — | — | — | 1-200 | 0 | medium | 2.3 | **Don't write it while HR 132 is 0, its default:** the write then sets HR 99 to 65436 and HR 100 to 0. A write sets HR 99 to the upper cell voltage times the cells, less 10.0 V, and HR 100 to the lower cell voltage times the cells. |
| GridBOSS | — | — | — | — | — | 0-200 | 0 | n/a (inherited) | — |  |

## HR 133 b8-15: Cells in parallel

`BatCellParaNum`. The number of battery cells in parallel.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 1-10 | 1 | n/a (unused) | 6 | Stored and range-checked, but nothing uses it. |
| 18kPV | — | — | — | — | — | 1-200 | 0 | n/a (unused) | 2.3 | Stored, but its value changes nothing. Writing the register still rewrites HR 99 and 100 from the low byte. |
| 6000XP | — | 1-10 | — | — | — | 1-10 | 1 | high | 6 | Setting 03 shows it as BAT PAR after the capacity, only for lithium types 30 and 31 (no battery communication). The inverter multiplies the capacity by it when it counts the state of charge itself. |
| XR 60 | — | — | — | — | — | 1-200 | 0 | n/a (unused) | 2.3 | Its value changes neither HR 99 nor 100, and no other use was found. |
| GridBOSS | — | — | — | — | — | 0-200 | 0 | n/a (inherited) | — |  |

## HR 134: Under-frequency response, start

`UVFDerateStartPoint`. Below this grid frequency the inverter changes its power.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.01 Hz | — | — | — | — | 0-6000 | 4996 | medium | 4 uvf-derate | ⚠️ From App 0x25 the unit is 0.001 Hz, not 0.01 Hz, and the range 0-60000. Follows HR 135: see Linked limits. |
| XR 60 | 0.01 Hz | — | — | — | — | 0-6000 | 4996 | medium | 4 uvf-derate | Needs HR 21 bit 1. Follows HR 135: see Linked limits. |
| GridBOSS | — | — | — | — | — | 5696-6000 | 5996 | n/a (inherited) | — |  |

## HR 135: Under-frequency response, end

`UVFDerateEndPoint`. The grid frequency at which that change is complete.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.01 Hz | — | — | — | — | 0-6000 | 5696 | medium | 4 uvf-derate | Follows HR 134: see Linked limits. |
| XR 60 | 0.01 Hz | — | — | — | — | 0-6000 | 5696 | medium | 4 uvf-derate | For grid type 8: full output at this frequency. Follows HR 134: see Linked limits. |
| GridBOSS | — | — | — | — | — | 0-5996 | 5696 | n/a (inherited) | — |  |

## HR 136: Frequency derating, slope

`OVFDerateRatio`. How steeply the power follows the frequency. The Modbus PDF names it over-frequency but describes under-frequency.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 %Pm/Hz | — | — | — | — | 0-100 | 20 | medium | 6 | Run on the DSP: % of rated power per 0.6 Hz, so 40 takes away 66.7 % per Hz. The Modbus PDF says per Hz. |
| XR 60 | % of rated power per 0.6 Hz | — | — | — | — | 0-100 | 20 | medium | 6 | 20 is a 5 % droop. The Modbus PDF says per Hz. |
| GridBOSS | — | — | — | — | — | 0-100 | 20 | n/a (inherited) | — |  |

## HR 137: Special-load compensation, limit

`SpecLoadCompensate`. The most power of the special-load compensation, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 W | — | — | — | — | any value; not stored | — | low | — |  |
| XR 60 | 1 W | — | — | — | — | any value; not stored | 0 | low | — | Read-only here: an averaged analog input, not this setting. |

## HR 144: Float voltage

`FloatChargeVolt`. The lead-acid float voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | 500-580 | 500-580 | 500-560 | 480-580 | 540 | very high | 5 | Refused unless the battery type is lead-acid. Before App 0x07 the minimum is 50.0 V. Follows HR 99: see Linked limits. |
| 18kPV | 0.1 V | — | — | 500-560 | — | 500-590 | 540 | very high | 4 float | From 48.0 V from App 0x23. Follows HR 99: see Linked limits. |
| 6000XP | 0.1 V | — | 500-560 | — | 500-560 | 480-580 | 540 | very high | 5 | Refused unless the battery type is lead-acid. Follows HR 99: see Linked limits. |
| XR 60 | 0.1 V | — | — | 750-1180 | — | 800-1180 | 1000 | high | 4 float | Follows HR 99: see Linked limits. |
| GridBOSS | — | — | — | — | — | 500-550 | 540 | n/a (inherited) | — |  |

## HR 146: AC input range

`LineMode`. The AC input voltages that the inverter accepts: wide (90-280 V) for appliances, or narrow (170-280 V) with a faster transfer.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | 0-1 | — | 0-1 | 0-2 | 0-1 | 0 | very high | 6 |  |
| 6000XP | option | 0-1 | — | — | 0-2 | 0-1 | 0 | very high | 6 |  |

- **12000XP, 6000XP:** 0 = APL (wide); 1 = UPS (narrow)

## HR 147: Battery capacity (setting)

`BatteryCapacity`. The capacity of a battery without BMS communication, such as lead-acid.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 Ah | — | — | — | — | 1-65535; pdf 0-10000 | 150 | very high | 6 | It follows the capacity index in HR 0 bits 10-14. Set it directly only when that index is 31, custom. Choosing lead-acid sets 350. |
| 6000XP | 1 Ah | — | — | — | — | 1-65535; pdf 0-10000 | 150 | very high | 6 | Used only when the capacity index in HR 0 bits 10-14 is 31, custom. |

## HR 148: Battery nominal voltage

`BatteryNominalVoltage`. The nominal voltage of a battery without BMS communication, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | — | — | 400-590 | 480 | n/a (unused) | 6 | Stored, but nothing uses it. |
| 6000XP | 0.1 V | — | — | — | — | 400-590 | 480 | n/a (unused) | 6 |  |

## HR 149: Equalization voltage

`EqualizationVolt`. The charge voltage while a lead-acid battery equalizes.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | 500-590 | 500-590 | 500-590 | 480-590 | 588 | high | 6 | 0 is refused, though the manual asks for it with lithium. Before App 0x07 the minimum is 50.0 V. |
| 6000XP | 0.1 V | — | 500-590 | — | 500-590 | 480-590 | 588 | high | 6 | 0 is refused, though the manual asks for it with lithium. |

## HR 150: Equalization interval

`EqualizationInterval`. The days between two equalizations.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 d | — | 0-365 | 0-365 | 0-365 | 0-365 | 30 | high | 6 |  |
| 6000XP | 1 d | — | 0-365 | — | 0-365 | 0-365 | 30 | high | 6 |  |

## HR 151: Equalization duration

`EqualizationTime`. How long an equalization lasts. 0 turns equalization off.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | 0-24 | 0-24 | 0-24 | 0-24 | 0 | high | 6 |  |
| 6000XP | 1 h | — | 0-24 | — | 0-24 | 0-24 | 0 | high | 6 |  |

## HR 152 b0-7: AC First P1 start, hour

`ACFirstStartHour`. The hour that AC First window P1 starts. The grid supplies the loads inside the window. The start is included and the end isn't; equal times mean no window.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | 0-23 | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 | IR 126 bit 8 shows that a window is active. |
| 6000XP | 1 h | — | 0-23 | — | — | 0-23 | 0 | very high | 6 | IR 126 bit 8 shows that a window is active. |

## HR 152 b8-15: AC First P1 start, minute

`ACFirstStartMinute`. The minute that AC First window P1 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | 0-59 | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| 6000XP | 1 min | — | 0-59 | — | — | 0-59 | 0 | very high | 6 |  |

## HR 153 b0-7: AC First P1 end, hour

`ACFirstEndHour`. The hour that AC First window P1 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | 0-23 | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| 6000XP | 1 h | — | 0-23 | — | — | 0-23 | 0 | very high | 6 |  |

## HR 153 b8-15: AC First P1 end, minute

`ACFirstEndMinute`. The minute that AC First window P1 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | 0-59 | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| 6000XP | 1 min | — | 0-59 | — | — | 0-59 | 0 | very high | 6 |  |

## HR 154 b0-7: AC First P2 start, hour

`ACFirstStartHour1`. The hour that AC First window P2 starts. It works as window P1 does.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | 0-23 | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| 6000XP | 1 h | — | 0-23 | — | — | 0-23 | 0 | very high | 6 |  |

## HR 154 b8-15: AC First P2 start, minute

`ACFirstStartMinute1`. The minute that AC First window P2 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | 0-59 | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| 6000XP | 1 min | — | 0-59 | — | — | 0-59 | 0 | very high | 6 |  |

## HR 155 b0-7: AC First P2 end, hour

`ACFirstEndHour1`. The hour that AC First window P2 ends. It works as window P1 does.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | 0-23 | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| 6000XP | 1 h | — | 0-23 | — | — | 0-23 | 0 | very high | 6 |  |

## HR 155 b8-15: AC First P2 end, minute

`ACFirstEndMinute1`. The minute that AC First window P2 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | 0-59 | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| 6000XP | 1 min | — | 0-59 | — | — | 0-59 | 0 | very high | 6 |  |

## HR 156 b0-7: AC First P3 start, hour

`ACFirstStartHour2`. The hour that AC First window P3 starts. It works as window P1 does.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | 0-23 | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| 6000XP | 1 h | — | 0-23 | — | — | 0-23 | 0 | very high | 6 |  |

## HR 156 b8-15: AC First P3 start, minute

`ACFirstStartMinute2`. The minute that AC First window P3 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | 0-59 | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| 6000XP | 1 min | — | 0-59 | — | — | 0-59 | 0 | very high | 6 |  |

## HR 157 b0-7: AC First P3 end, hour

`ACFirstEndHour2`. The hour that AC First window P3 ends. It works as window P1 does.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | 0-23 | 0-23 | 0-23 | — | 0-23 | 0 | very high | 6 |  |
| 6000XP | 1 h | — | 0-23 | — | — | 0-23 | 0 | very high | 6 |  |

## HR 157 b8-15: AC First P3 end, minute

`ACFirstEndMinute2`. The minute that AC First window P3 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | 0-59 | 0-59 | 0-59 | — | 0-59 | 0 | very high | 6 |  |
| 6000XP | 1 min | — | 0-59 | — | — | 0-59 | 0 | very high | 6 |  |

## HR 158: AC charge start voltage

`ACChgStartVolt`. Charging from the grid starts at or below this battery voltage, when it goes by voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | 384-570 | 384-570 | 384-570 | 385-520 | 384-570 | 464 | very high | 4 ac-chg-volt | Follows HR 159: see Linked limits. |
| 18kPV | 0.1 V | — | 400-570 | 400-570 | 385-520 | 400-570 | 400 | very high | 4 ac-chg-volt | Used only when HR 120 bit 1 is set and HR 179 bit 9 selects voltage. Follows HR 159: see Linked limits. |
| 6000XP | 0.1 V | — | 354-520 | — | 385-520 | 384-570 | 464 | very high | 4 ac-chg-volt | Follows HR 159: see Linked limits. |
| XR 60 | 0.1 V | — | — | 750-1180 | — | 750-1130 | 750 | high | 4 ac-chg-volt | Follows HR 159: see Linked limits. |
| GridBOSS | — | — | — | — | — | 385-520 | 385 | n/a (inherited) | — | Raised to 385 or more at every start. |

## HR 159: AC charge end voltage

`ACChgEndVolt`. Charging from the grid stops at this battery voltage, when it goes by voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | 480-590 | 480-590 | 480-590 | 480-590 | 480-590 | 480 | very high | 4 ac-chg-volt | Follows HR 158: see Linked limits. |
| 18kPV | 0.1 V | — | 420-590 | 420-590 | 480-590 | 420-590 | 560 | very high | 4 ac-chg-volt | Follows HR 158: see Linked limits. |
| 6000XP | 0.1 V | — | 480-590 | — | 480-590 | 480-590 | 480 | very high | 4 ac-chg-volt | Follows HR 158: see Linked limits. |
| XR 60 | 0.1 V | — | — | 750-1180 | — | 800-1180 | 1050 | high | 4 ac-chg-volt | Follows HR 158: see Linked limits. |
| GridBOSS | — | — | — | — | — | 480-590 | 560 | n/a (inherited) | — |  |

## HR 160: AC charge start SOC

`ACChgStartSOC`. Charging from the grid starts at or below this SOC, when it goes by SOC.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 1-90 | 1-90 | 1-90 | 0-90 | 1-90 | 20 | very high | 4 ac-chg-soc | Follows HR 161: see Linked limits. |
| 18kPV | 1 % | — | 0-90 | 0-100 | 0-90 | 0-90; boot 5-90 | 5 | very high | 4 ac-chg-soc | Used only when HR 120 bit 1 is set and HR 179 bit 9 selects SOC. The stop SOC is HR 67. Follows HR 67: see Linked limits. |
| 6000XP | 1 % | — | 1-90 | — | 0-90 | 1-90 | 20 | very high | 4 ac-chg-soc | Follows HR 161: see Linked limits. |
| XR 60 | 1 % | — | — | — | 0-90 | 0-90; boot 5-90 | 5 | high | 4 ac-chg-soc | The stop SOC is HR 67. Follows HR 67: see Linked limits. |
| GridBOSS | — | — | — | — | — | 0-90 | 5 | n/a (inherited) | — |  |

## HR 161: AC charge end SOC

`ACChgEndSOC`. Charging from the grid stops at this SOC, when it goes by SOC.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 20-100 | 20-100 | 20-101 | — | 20-100 | 100 | very high | 4 ac-chg-soc | Follows HR 160: see Linked limits. |
| 6000XP | 1 % | — | 20-100 | — | — | 20-100 | 100 | very high | 4 ac-chg-soc | Follows HR 160: see Linked limits. |

## HR 162: Low-battery warning voltage

`BatLowVoltage`. The inverter warns at this battery voltage, when discharge control goes by voltage. It isn't the cut-off, which is HR 100.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | 400-560 | 400-560 | 400-560 | 400-500 | 400-560 | 440 | very high | 4 volt-cutoff | Raises the low-battery warning, IR 14 bit 1. It shows as W026 (IR 62-63 bit 26) after 1 s, and clears HR 254 above the value. Follows HR 100: see Linked limits. |
| 6000XP | 0.1 V | — | 400-560 | — | 400-500 | 400-560 | 440 | very high | 4 volt-cutoff | Raises the low-battery warning, IR 14 bit 1. It shows as W026 (IR 62-63 bit 26) after 1 s, and clears HR 254 above the value. Follows HR 100: see Linked limits. |

## HR 164: Low-battery warning SOC

`BatLowSOC`. The inverter warns at this SOC, when discharge control goes by SOC. It isn't the cut-off, which is HR 125.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 0-100 | 0-90 | 0-90 | 0-90 | 0-100 | 20 | very high | 4 soc-cutoff | Raises the low-battery warning, IR 14 bit 5. App 0x03-0x04 accept at most 90. It shows as W026 (IR 62-63 bit 26) after 1 s, and clears HR 253 above the value. Follows HR 125: see Linked limits. |
| 6000XP | 1 % | — | 0-90 | — | 0-90 | 0-100 | 20 | very high | 4 soc-cutoff | Raises the low-battery warning, IR 14 bit 5. It shows as W026 (IR 62-63 bit 26) after 1 s, and clears HR 253 above the value. Follows HR 125: see Linked limits. |

## HR 168: AC charge current

`ACChgBatCurrent`. The most battery current while charging from the grid.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 A | 0-250 | 0-250 | 0-250 | 0-140 | 0-250 | 30 | very high | 6 | The 250 A is worked out as it runs. The manual gives 0-250 A twice and 0-100 A once. From App 0x07 the highest value follows the rating (HR 0 bits 5-7): 180 A at 7.5 kW, 230 A at 10 kW, 270 A at 14 kW, else 250 A. |
| 6000XP | 1 A | — | 0-125 | 0-125 | 0-140 | 0-110 | 30 | very high | 6 | Same limit as HR 101. |

## HR 169: On-grid discharge cut-off voltage

`OngridEOD_Voltage`. With the grid present, the battery stops discharging at this voltage, when discharge control goes by voltage. The SOC form is HR 105.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | 400-580 | — | 400-560 | 400-560 | 400-580 | 420 | very high | 4 volt-cutoff | The manual gives no range. Works whether or not the inverter runs beside the grid. Follows HR 100: see Linked limits. |
| 18kPV | 0.1 V | — | 400-560 | 400-560 | 400-560 | 400-560 | 400 | very high | 4 volt-cutoff | Follows HR 100: see Linked limits. |
| 6000XP | 0.1 V | — | 400-580 | — | 400-560 | 400-580 | 420 | very high | 4 volt-cutoff | Works whether or not the inverter runs beside the grid. Follows HR 100: see Linked limits. |
| XR 60 | 0.1 V | — | — | 750-1180 | — | 750-1180 | 750 | high | 4 volt-cutoff | Follows HR 100: see Linked limits. |
| GridBOSS | — | — | — | — | — | 400-560 | 400 | n/a (inherited) | — |  |

## HR 170: Relay override (service command)

`RelayOverrideCmd`. A service word whose bits drive relays directly. It isn't a user setting. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 bits | — | — | — | — | 0-65535 | 0 | low | 6 | ⚠️ Don't write it. Any value but 0 switches the manual test mode on by itself, and it stays on until a restart, even after 0 is written. Bit 0 is PB3, bit 1 PA12, bit 4 PB2 and PC6 (the fans). |
| 18kPV | 1 bits | — | — | — | — | 0-65535 | 0 | low | 6 | For factory tests. Bit 0: generator relay. Bit 2: the relay that AC couple and the generator use. Bit 3: a 30 s fan test. Bit 4: screen and key test. From App 0x1E this needs a service code that only the vendor has: without it, the write is refused. |
| 6000XP | 1 bits | — | — | — | — | 0-65535 | 0 | low | 6 | ⚠️ Don't write it. Any value but 0 switches the manual test mode on by itself, and it stays on until a restart, even after 0 is written. Bit 0 is PB3, bit 1 PA12, bit 4 PB2 and PC6 (the fans). |
| XR 60 | 1 bits | — | — | — | — | read-only | 0 | low | — | What uses it isn't traced. |
| GridBOSS | bits | — | — | — | — | 0-65535 | 0 | low | — | ⚠️ Works only in the factory test (HR 18): bit 0 closes the grid relay, bit 1 the generator relay, and 3 closes both. |

## HR 176: Max grid input power

`MaxGridInputPower`. Cap on the power drawn from the grid. How the firmware keeps to it is not traced.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP from HR 9 high = 0x07 | 0.1 kW | 0-240 | 0-240 | — | — | 0-240 (0-9990 in parallel) | 240 | high | 5 | The limit is worked out as it runs. Setting HR 112 to a parallel type also sets this to 9990. The DSP uses it from version 0x09; before, the AC input limit is fixed at the rated power plus 12 kW (DSP 0x08) or missing. |
| 12000XP, HR 9 high 0x03-0x06 | 1 W | — | — | — | — | 0-24000 | 24000 |  |  |  |
| 18kPV | 0.1 kW | — | — | 0-65535 | 0-65534 | 0-65535 | 65535 | high | 6 | 65535 is no limit. |
| 6000XP from HR 9 high = 0x12 | 0.1 kW | — | 0-90 | — | — | 0-80 | 80 | high (user override) | 5 | The limit is worked out as it runs. Rating code 6 (HR 0 bits 5-7) accepts 90 and code 7 accepts 95, and in parallel there is no limit. The DSP uses it from version 0x12; before, the AC input limit is fixed. |
| 6000XP, HR 9 high 0x0D, 0x10 | 1 W | — | — | — | — | 0-8000 | 9000 |  |  |  |
| XR 60 | 0.1 kW | — | — | — | 0-65534 | 0-65535 | 65535 | high | 6 | 65535 is no limit. |
| GridBOSS | — | — | — | — | — | 0-65535 | 65535 | n/a (inherited) | — |  |

## HR 177: Generator input power, limit

`GenRatePower`. The most power to take from the generator. The unit depends on the model.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 W | 0-15000 | 0-15000 | 0-15000 | 0-255 | 0-15000 (0-65534 in parallel) | 15000 | very high | 5 | Before ceaa-07xx a single unit accepts up to 18000 W, its default then. The screen goes in steps of 500 W, a write in 1 W. Setting HR 112 to a parallel type also sets this to 65534. EG4 Connect sends 0.1 kW steps, so its number is wrong here. The DSP also uses it to limit battery charging from the generator, from version 0x08. |
| 18kPV | 0.1 kW | — | 0-216 | 0-65535 | 0-255 | 0-65535 | 120 | very high | 6 | Warning bit 10 comes on after 60 s at 500 W above it. The manual's range is the most that the generator input takes, 21.6 kW. App 0x0A-0x13 accept at most 255. The DSP uses it from version 0x0E at the latest. |
| 6000XP | 1 W | — | 0-7369 | 0-7370 | 0-255 | 0-7370 (0-65534 in parallel) | 7370 | very high | 5 | The limit is worked out as it runs. EG4 Connect sends 0.1 kW steps, so its number is wrong here. |
| XR 60 | 0.1 kW | — | — | — | 0-190 | 0-65535 | 120 | high | 6 | Sent to the DSP in place of HR 176 while the generator is the source. |
| GridBOSS | 0.1 kW | — | 0-255 | 0-255 | 0-65535 | 0-255 | 120 | high | — | Sent to the inverters. Only the low byte is kept, so 25.5 kW is the most. EG4 Connect sends whole watts, so its number is wrong here. |

## HR 178 b0: Fan 1 custom limit, enable

`Fan1Slope`. Holds fan 1 to its speed limit. While it is off, the limit is 100 %.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-1 | — | high | 6 |  |
| 6000XP | — | — | — | — | — | 0-1 | 0 | high | 6 |  |

## HR 178 b1-7: Fan 1 speed limit

`Fan1MaxSpeed`. The highest speed of fan 1, while its custom limit is on.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 10-100 | 10-100 | 10-100 | — | 10-100 | 70 | high | 6 | A restart resets a speed under 11 % to 70 %. |
| 6000XP | 1 % | — | 20-100 | — | — | 20-100 | 70 | very high | 6 |  |

## HR 178 b8: Fan 2 custom limit, enable

`Fan2Slope`. Holds fan 2 to its speed limit. While it is off, the limit is 100 %.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-1 | — | high | 6 |  |
| 6000XP | — | — | — | — | — | 0-1 | 0 | high | 6 |  |

## HR 178 b9-15: Fan 2 speed limit

`Fan2MaxSpeed`. The highest speed of fan 2, while its custom limit is on.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 10-100 | 10-100 | 10-100 | — | 10-100 | 70 | high | 6 | A restart resets a speed under 11 % to 70 %. |
| 6000XP | 1 % | — | 20-100 | — | — | 20-100 | 70 | very high | 6 |  |

## HR 179 b0: Grid CT direction

`ACCTDirection`. For a grid CT that is fitted backwards.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-1 | 0 | medium | 3 | The screen shows it only while HR 226 bit 2 (grid CT connection) is on. From App 0x07 it is refused while HR 0 bits 0-4 are 1 or 5. |
| 18kPV | option | — | — | — | — | 0-1 | 0 | very high | 3.2 |  |
| 6000XP | option | — | — | — | — | 0-1 | 0 | medium | 3 | Refused while HR 0 bits 0-4 are 1. Works only with HR 226 bit 2 on, from DSP 0x0E. |
| XR 60 | option | — | — | — | — | 0-1 | 0 | high | 3.2 | 1 flips the sign of the measured grid power. |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = normal; 1 = reversed

## HR 179 b1: PV CT direction

`PVCTDirection`. For a PV CT that is fitted backwards, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 | Stored, but nothing uses it. |
| 18kPV | option | — | — | — | — | 0-1 | 0 | low | 3.2 |  |
| 6000XP | option | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 |  |
| XR 60 | option | — | — | — | — | 0-1 | 0 | low | 3.2 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = normal; 1 = reversed

## HR 179 b2: Clear PV arc fault

`AFCIAlarmClr`. Writing 1 clears a latched arc fault.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-1 | 0 | very high | 3 | The firmware sets it back to 0 once the fault is cleared. |
| 18kPV | option | — | — | — | — | 0-1 | 0 | very high | 3.2 | Stays 1 until a restart, so write 0 afterwards. |
| 6000XP | option | — | — | — | — | 0-1 | 0 | high | 3 |  |
| XR 60 | option | — | — | — | — | 0-1 | 1 | high | 3.2 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — | Cleared at every start. |

## HR 179 b3: Battery wake-up

`BatWakeupEn`. Enables waking the battery, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 | Stored, but nothing uses it. The screen's Battery Wake up entry doesn't touch this bit. |
| 6000XP | option | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 | Its manual has a setting of that name (17), but that doesn't touch this bit. |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 179 b4: Volt-watt, enable

`VoltWattEn`. Cuts the output power as the grid voltage rises (HR 181-184).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 | Stored, but nothing uses it. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | medium | 3.2 | On US units, the output power falls in a line from 100 % at HR 181 to HR 184 at HR 182. Some grid rules turn it on. |
| 6000XP | option | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 |  |
| XR 60 | option | — | — | — | — | 0-1 | 0 | medium | 3.2 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 179 b5: Trip-time unit

`TriptimeUnit`. Changes the unit of the grid trip times.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 | Stored, but nothing uses it. |
| 18kPV | option | — | — | — | — | 0-1 | 0 | medium | 3.2 | ⚠️ 1 makes every trip time (HR 29-50) ten times longer. |
| 6000XP | option | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 |  |
| XR 60 | option | — | — | — | — | 0-1 | 0 | medium | 3.2 | 1 makes every trip time ten times longer. |
| GridBOSS | option | — | — | — | — | 0-1 | 0 | high | — | 1 makes every trip time ten times longer. |

- **18kPV:** 0 = 0.01 s; 1 = 0.1 s

## HR 179 b6: Active-power command, enable

`ActPowerCMDEn`. Enables the active-power command, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 | Stored, but nothing uses it. |
| 18kPV | option | — | — | — | — | 0-1 | 1 | low | 3.2 |  |
| 6000XP | option | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 |  |
| XR 60 | option | — | — | — | — | 0-1 | 1 | medium | 3.2 | While it is 0, HR 60 is ignored and the limit is 100 %. |
| GridBOSS | — | — | — | — | — | 0-1 | 1 | n/a (inherited) | — |  |

## HR 179 b7: Grid peak shaving, enable

`GridPeakShavingEn`. The battery helps to keep the grid import under a set power. The Modbus PDF doesn't name this bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 | Stored, but nothing uses it. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | high | 3.2 | Without it, writes to HR 206 and 232 are refused. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.2 | Without it, writes to HR 206 and 232 are refused. |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 179 b8: Generator boost, enable

`GenBoostEn`. PV and the battery help the generator, so that it stays within HR 177. The Modbus PDF doesn't name this bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 | While it is off, only AC charging is held back, so the loads can go above HR 177. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | high | 3.2 | On no screen. Needs release FAAB-1818 (2024-02) or later. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 | While it is off, only AC charging is held back, so the loads can go above HR 177. Works from DSP 0x0D. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.2 | Holds the generator under HR 177 by cutting battery charging. |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 179 b9: AC charge control by

`ACChgOperatingMode`. What starts and stops charging from the grid and from the generator. The Modbus PDF doesn't name this bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | 0-1 | 0-1 | 0 | low | 3 | HR 120 makes this choice. EG4 Connect offers this one, but App 0x07 never reads it. |
| 18kPV | option | — | — | — | 0-1 | 0-1 | 0 | high | 3.2 | ⚠️ From App 0x20 this bit and bit 10 are tied: a write that changes one gives the other the same value. |
| 6000XP | option | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 | HR 120 makes this choice. |
| XR 60 | option | — | — | — | — | 0-1 | 0 | medium | 3.2 | Charging ends at HR 227 (SOC) or HR 228 (voltage). Also used for the generator. |
| GridBOSS | option | — | — | — | — | 0-1 | 0 | high | — | Decides for the generator and for the AC-couple ports. |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = SOC; 1 = battery voltage

## HR 179 b10: Discharge control by

`DischgOperatingMode`. What stops the battery's discharge. The Modbus PDF doesn't name this bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | 0-1 | 0-1 | 0 | low | 3 | HR 120 bits 4-5 make this choice. EG4 Connect offers this one, but App 0x07 never reads it. |
| 18kPV | option | — | — | — | 0-1 | 0-1 | 0 | high | 3.2 | ⚠️ From App 0x20 this bit and bit 9 are tied: a write that changes one gives the other the same value. It also picks SOC or voltage for AC couple (HR 220-223) and smart load (HR 213-216). |
| 6000XP | option | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 | HR 120 bits 4-5 make this choice. |
| XR 60 | option | — | — | — | — | 0-1 | 0 | low | 3.2 | The discharge limits: HR 105 and 125 (SOC), or HR 169 and 100 (voltage). Also used by the smart load. |
| GridBOSS | option | — | — | — | — | 0-1 | 0 | high | — | Decides for the smart loads. |

- **12000XP, 18kPV, 6000XP, XR 60, GridBOSS:** 0 = SOC; 1 = battery voltage

## HR 179 b11: AC couple, enable

`ACCoupleEn`. For a grid-tie inverter on the generator or smart-load port. It can't be on together with bit 13. The Modbus PDF doesn't name this bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 |  |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | high | 3.2 | Setting it also sets HR 110 bit 9. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 | Works from DSP 0x0E. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.2 | Setting it also sets HR 110 bit 9. |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 179 b12: PV arc detection, enable

`PVArcEn`. Enables the detection of arcs in the PV wiring (AFCI). The Modbus PDF doesn't name this bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | 0-1 | — | — | — | — | 0 | high | 3 | On ceaa-07xx only the screen can set it, and any accepted write to HR 179 turns it off. Older versions take a write. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | high | 3.2 |  |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 | The manual gives enabled as the default. The DSP gets it and never uses it. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.2 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 179 b13: Smart load, enable

`SmartLoadEn`. Uses the generator port as a smart-load output. It can't be on together with bit 11. The Modbus PDF doesn't name this bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 |  |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | high | 3.2 |  |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 | Works from DSP 0x0E. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.2 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 179 b14: Rapid shutdown, disable

`RSDDisable`. 1 turns rapid shutdown off. A switch that says "enable" must invert it. The Modbus PDF doesn't name this bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 |  |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | high | 3.2 |  |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 | The DSP gets it and never uses it. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.2 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 179 b15: Smart load always on with the grid

`GridAlwaysOn`. Keeps the smart-load output on whenever the grid is present. The Modbus PDF doesn't name this bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 |  |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | high | 3.2 |  |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 | Works from DSP 0x0E. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.2 |  |
| GridBOSS | — | — | — | — | — | 0-1 | 0 | n/a (inherited) | — |  |

## HR 179 b3: Export PV only

`ExportPVOnly`. Inside the forced discharge windows, sends the PV power to the grid while the battery only covers the loads. The Modbus PDF calls this bit battery wake-up.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | bool | — | — | — | 0-1 | 0-1 | 0 | high | 3.2 | Works only inside the forced discharge windows (HR 84-89, or half-hour mark 3), also with HR 21 bit 10 off, and only above the forced discharge stop limit. The export is set to equal the PV power, and the battery isn't charged. |
| XR 60 | bool | — | — | — | 0-1 | 0-1 | 0 | high | 3.2 | Works only inside the forced discharge windows, also with HR 21 bit 10 off. The battery runs the home and isn't charged from PV. Taken only with HR 21 bit 15 on and HR 103 above 0. |

## HR 180: Arc threshold

`AFCIArcThreshold`. An arc reading above this latches an arc fault (IR 144). It is in the units of IR 145-148.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-65535 | 150 | medium | 6 | A restart resets 0, and anything from 32768, to 150. |
| 18kPV | — | — | — | — | — | 0-65535 | 100 | n/a (unused) | 6 | No effect on App 0x0D-0x23. On 0x2A it is read-only and follows the arc-fault board. |
| 6000XP | — | — | — | — | — | 0-65535 | 150 | medium | 6 | An arc reading above it raises the alarm (IR 144), for the channels in HR 602. |
| XR 60 | — | — | — | — | — | any value; not stored | 0 | low | — | 0 until HR 1000 is set: then 40 for 1 and 10 for 2. |
| GridBOSS | — | — | — | — | — | 0-65535 | 100 | n/a (inherited) | — |  |

## HR 181: Volt-watt curve, V1

`VoltWatt_V1`. Above this grid voltage the output power falls.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | — | — | 2520-2616 | 2544 | medium | 4 volt-watt | Follows HR 182: see Linked limits. |
| XR 60 | 0.1 V | — | — | — | — | 2520-2616 | 2544 | medium | 4 volt-watt | Follows HR 182: see Linked limits. |
| GridBOSS | — | — | — | — | — | 2520-2616 | 2544 | n/a (inherited) | — |  |

## HR 182: Volt-watt curve, V2

`VoltWatt_V2`. The grid voltage at which the power has fallen to P2 (HR 184).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | — | — | 2544-2640 | 2640 | medium | 4 volt-watt | Follows HR 181: see Linked limits. |
| XR 60 | 0.1 V | — | — | — | — | 2544-2640 | 2640 | medium | 4 volt-watt | Follows HR 181: see Linked limits. |
| GridBOSS | — | — | — | — | — | 2568-2640 | 2640 | n/a (inherited) | — |  |

## HR 183: Volt-watt response time

`VoltWatt_DelayTime`. How slowly the power follows the volt-watt curve.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 mains cycles | — | — | — | — | 0-65535 | 10 | medium | 6 | Time to settle after a voltage change. 10000 is about 167 s at 60 Hz. The Modbus PDF says ms. |
| XR 60 | mains cycles | — | — | — | — | 0-65535 | 10 | medium | 6 | A filter that settles in about this many cycles. |
| GridBOSS | — | — | — | — | — | 0-65535 | 10 | n/a (inherited) | — |  |

## HR 184: Volt-watt curve, P2

`VoltWatt_P2`. The output power at V2.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | — | — | — | 0-200 | 20 | medium | 6 | The power at the voltage of HR 182. Above that the line goes on down to 0, so it isn't a lowest level as on the XR 60. HR 181-184 only work on a US grid setting; on others HR 57 and 58 set the line. |
| XR 60 | 1 % | — | — | — | — | 0-200 | 20 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 0-200 | 20 | n/a (inherited) | — |  |

## HR 185: Q(V) reference voltage

`Vref_QV`. The centre voltage of the Q(V) curve.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | — | — | 0-65535 | 2400 | n/a (unused) | 6 | The default is 2080 or 2400, by grid standard. |
| XR 60 | 0.1 V | — | — | — | — | 0-65535 | 2400 | medium | 6 | Only reported (SunSpec model 705). It doesn't move the curve. |
| GridBOSS | — | — | — | — | — | 0-65535 | 2400 | n/a (inherited) | — |  |

## HR 186: Q(V) reference filter time

`Vref_filtertime`. The time constant with which the Q(V) reference voltage follows the grid.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 s | — | — | — | — | 0-8000; pdf 300-5000 | 300 | medium | 6 | Used with HR 59 = 7 on US units. It has settled after about this time. |
| XR 60 | 1 s | — | — | — | — | 0-8000 | 300 | medium | 6 | Used only while HR 59 is 7. |
| GridBOSS | — | — | — | — | — | 0-8000 | 300 | n/a (inherited) | — |  |

## HR 187: Q(P) curve, Q3

`Q3_QP`. The reactive power at the last point of the Q(P) curve (HR 191) and above. The Modbus PDF puts it in the Q(V) curve.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | — | — | — | 0-80 | 0 | medium | 6 |  |

## HR 187: Q(V) curve, Q3

`Q3_QV`. The reactive power at an inner point of the Q(V) curve, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| XR 60 | 1 % | — | — | — | — | 0-80, 100-180 | 0 | medium | 6 | It is the reactive power at the last point of the Q(P) curve, not of Q(V). |
| GridBOSS | — | — | — | — | — | 0-80 | 0 | n/a (inherited) | — |  |

## HR 188: Q(V) curve, Q4

`Q4_QV`. The reactive power at the outer point of the Q(V) curve, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | — | — | — | 0-80 | 44 | n/a (unused) | 6 | Stored, but nothing uses it: the curve has three points. |
| XR 60 | 1 % | — | — | — | — | 0-80 | 44 | low | 6 | Changing it changed nothing: the Q(P) curve stops at the third point. |
| GridBOSS | — | — | — | — | — | 0-80 | 44 | n/a (inherited) | — |  |

## HR 189: Q(P) curve, P1

`P1_QP`. Power point P1 of the Q(P) curve, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | — | — | — | 0-100 | 0 | medium | 6 |  |
| XR 60 | 1 % | — | — | — | — | 0-100 | 0 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 0-100 | 0 | n/a (inherited) | — |  |

## HR 190: Q(P) curve, P2

`P2_QP`. Power point P2 of the Q(P) curve, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | — | — | — | 0-100 | 50 | medium | 6 |  |
| XR 60 | 1 % | — | — | — | — | 0-100 | 50 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 0-100 | 50 | n/a (inherited) | — |  |

## HR 191: Q(P) curve, P3

`P3_QP`. Power point P3 of the Q(P) curve, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | — | — | — | 0-100 | 100 | medium | 6 |  |
| XR 60 | 1 % | — | — | — | — | 0-100 | 100 | medium | 6 |  |
| GridBOSS | — | — | — | — | — | 0-100 | 100 | n/a (inherited) | — |  |

## HR 192: Q(P) curve, P4

`P4_QP`. Power point P4 of the Q(P) curve, by the Modbus PDF.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | — | — | — | 0-100 | 100 | n/a (unused) | 6 | Stored, but nothing uses it: the curve has three points. |
| XR 60 | 1 % | — | — | — | — | 0-100 | 100 | n/a (unused) | 6 | Changing it changed nothing: the Q(P) curve stops at the third point. |
| GridBOSS | — | — | — | — | — | 0-100 | 100 | n/a (inherited) | — |  |

## HR 193: Under-frequency response, slope

`UVFIncreaseRatio`. How steeply the power rises as the frequency falls.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 %Pm/Hz | — | — | — | — | 0-100; pdf 1-100 | 20 | medium | 6 | % of rated power per 0.6 Hz, as HR 136. The Modbus PDF says per Hz. |
| XR 60 | % of rated power per 0.6 Hz | — | — | — | — | 0-100 | 20 | medium | 6 | The Modbus PDF says per Hz. |
| GridBOSS | — | — | — | — | — | 0-100 | 20 | n/a (inherited) | — |  |

## HR 194: Generator charge start voltage

`GenChgStartVolt`. Generator charging starts below this battery voltage, when it goes by voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | 384-570 | 384-570 | 384-570 | 384-520 | 384-570 | 464 | very high | 4 gen-chg-volt | Also closes the generator's start contact, in a generator window and without a good grid. Follows HR 195: see Linked limits. |
| 18kPV | 0.1 V | — | 400-570 | 400-570 | 384-520 | 400-570 | 400 | very high | 4 gen-chg-volt | Follows HR 195: see Linked limits. |
| 6000XP | 0.1 V | — | 384-520 | — | 384-520 | 384-570 | 464 | very high | 4 gen-chg-volt | Also closes the generator's start contact, in a generator window and without a good grid. Follows HR 195: see Linked limits. |
| XR 60 | 0.1 V | — | — | 750-1180 | — | 750-1130 | 750 | high | 4 gen-chg-volt | Follows HR 195: see Linked limits. |
| GridBOSS | 0.1 V | — | — | 400-570 | 384-520 | 400-570 | 400 | high | — | Must stay below HR 195. |

## HR 195: Generator charge end voltage

`GenChgEndVolt`. Generator charging stops at or above this battery voltage, when it goes by voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | 480-590 | 480-590 | 480-590 | 480-590 | 480-590 | 480 | very high | 4 gen-chg-volt | The stop also waits for the DSP to confirm, so charging can run past it. Also ends the start contact, after 2 minutes of unloaded run. Follows HR 194: see Linked limits. |
| 18kPV | 0.1 V | — | 420-590 | 420-590 | 480-590 | 420-590 | 560 | very high | 4 gen-chg-volt | Follows HR 194: see Linked limits. |
| 6000XP | 0.1 V | — | 480-590 | — | 480-590 | 480-590 | 480 | very high | 4 gen-chg-volt | Also ends the start contact, after 2 minutes of unloaded run. Follows HR 194: see Linked limits. |
| XR 60 | 0.1 V | — | — | 800-1180 | — | 800-1180 | 1050 | high | 4 gen-chg-volt | Follows HR 194: see Linked limits. |
| GridBOSS | 0.1 V | — | — | 420-590 | 480-590 | 420-590 | 560 | high | — | Must stay above HR 194. |

## HR 196: Generator charge start SOC

`GenChgStartSOC`. Generator charging starts below this SOC, when it goes by SOC.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | 0-90 | 1-90 | 0-90 | 1-90 | 20 | very high | 4 gen-chg-soc | Also closes the generator's start contact, in a generator window and without a good grid. Follows HR 197: see Linked limits. |
| 18kPV | 1 % | — | 0-100 | 0-100 | 0-90 | 0-99 | 10 | very high | 4 gen-chg-soc | Follows HR 197: see Linked limits. |
| 6000XP | 1 % | — | 1-90 | — | 0-90 | 1-90 | 20 | very high | 4 gen-chg-soc | Also closes the generator's start contact, in a generator window and without a good grid. Follows HR 197: see Linked limits. |
| XR 60 | 1 % | — | — | — | 0-90 | 0-99 | 10 | high | 4 gen-chg-soc | Follows HR 197: see Linked limits. |
| GridBOSS | 1 % | — | — | — | 0-90 | 0-95 | 10 | high | — | Must stay below HR 197. |

## HR 197: Generator charge end SOC

`GenChgEndSOC`. Generator charging stops at or above this SOC, when it goes by SOC.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 20-100 | 20-100 | 20-100 | 20-100 | 20-100 | 100 | very high | 4 gen-chg-soc | The stop also waits for the DSP to confirm, so charging can run past it. Also ends the start contact, after 2 minutes of unloaded run. Follows HR 196: see Linked limits. |
| 18kPV | 1 % | — | 0-100 | 0-100 | 20-100 | 1-100 | 100 | very high | 4 gen-chg-soc | Follows HR 196: see Linked limits. |
| 6000XP | 1 % | — | 20-100 | — | 20-100 | 20-100 | 100 | very high | 4 gen-chg-soc | Also ends the start contact, after 2 minutes of unloaded run. Follows HR 196: see Linked limits. |
| XR 60 | 1 % | — | — | — | 20-100 | 1-100 | 100 | high | 4 gen-chg-soc | Follows HR 196: see Linked limits. |
| GridBOSS | 1 % | — | — | 0-100 | 20-100 | 5-100 | 100 | high | — | Must stay above HR 196. |

## HR 198: Generator charge current

`MaxGenChgBatCurr`. The most battery current while charging from the generator.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 A | — | 0-250 | 0-250 | 0-4000 | 1-250 | 30 | very high | 6 | The 250 A is worked out as it runs. From App 0x07 the highest value follows the rating (HR 0 bits 5-7): 180 A at 7.5 kW, 230 A at 10 kW, 270 A at 14 kW, else 250 A. |
| 18kPV | 1 A | — | 0-250 | 0-4000 | 0-4000 | 0-4000 | 60 | very high | 6 | The manual's 250 A is its highest charge current (v2.7.6 p.2), not a range for this setting. |
| 6000XP | 1 A | — | 0-110 | 0-110 | 0-4000 | 1-110 | 30 | very high | 6 |  |
| XR 60 | 1 A | — | — | — | 0-4000 | 0-2240 | 60 | high | 6 | Does nothing on the grid. |
| GridBOSS | 1 A | — | 0-250 | 0-250 | 0-250 | 0-4000 | 60 | high | — | Sent to the inverters. |

## HR 201: PV charge priority, stop voltage

`PVChgFirstStopVolt`. Charging the battery from PV before supplying the loads stops at this battery voltage. The SOC form is HR 75.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | 400-595 | — | 400-595 | — | 400-595 | 595 | low (user override) | 6 | Acts only inside an AC First window (HR 152-157) and in hybrid mode. There, PV above this voltage supplies the loads instead of the battery. |
| 18kPV | 0.1 V | — | 480-590 | 480-590 | 480-590 | 480-590 | 560 | high | 6 |  |
| 6000XP | 0.1 V | — | — | — | — | 400-595 | 595 | low (user override) | 6 | Acts only inside an AC First window (HR 152-157) and in hybrid mode. There, PV above this voltage supplies the loads instead of the battery. |
| XR 60 | 0.1 V | — | — | 800-1180 | — | 800-1180 | 1050 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 480-590 | 560 | n/a (inherited) | — |  |

## HR 202: Forced discharge stop voltage

`ForcedDischgStopVolt`. Forced discharge stops when the battery falls to this voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | 400-560 | 400-560 | 400-560 | 400-560 | 400 | high | 6 | Used while HR 179 bit 10 is on; otherwise HR 83 stops it by SOC. Discharging can start again 2.0 V above. |
| XR 60 | 0.1 V | — | — | 750-1150 | — | 750-1180 | 750 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 400-560 | 400 | n/a (inherited) | — |  |

## HR 203: Grid regulation

`GridRegulation`. The grid safety standard. A write reloads the grid-protection settings.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | option | 0-31 | — | — | 0-5 | 0-31 | 0 | high | 2.2 | With HR 1 bit 3 set, a write takes only 0, 1, 2, 5 and 6; with it clear, 3, 4 and from 7 on, without a check at 31. ⚠️ The same number selects another grid standard on App 0x0A and 0x0D (from 7 up), from 0x1F (10) and from 0x27 (7, 10, and 26 and up). |
| XR 60 | option | — | — | — | 0-5 | 0-65535 | 0 | high name, conflict unit | 2.2 | With HR 1 bit 3 clear, the default. A write from 7 on isn't checked. EG4 Connect's codes differ from 3 up: 3 is Puerto Rico, 4 Kauai and 5 Brazil there. |
| GridBOSS | option | — | — | — | — | 0-2, 5-6 | 0 | low | — | An accepted write also restarts the unit, even with the value it already had. It changes HR 0 and HR 25-62. |

- **18kPV, XR 60:** 0 = UL 1741 & IEEE 1547; 1 = HECO (Hawaii); 2 = California Rule 21; 3 = South Africa; 4 = General; 5 = LUMA (Puerto Rico); 6 = KIUC (Kauai); 7 = VDE 0126; 8 = AS 4777 (Australia); 9 = New Zealand; 10 = CGC (China); 11 = G99 (UK); 12 = G98 (UK); 13 = VDE-AR-N 4105 (Germany); 14 = CEI 0-21 (Italy); 15 = EN 50438; 16 = EN 50438 (Finland); 17 = Japan; 18 = PEA (Thailand); 19 = MEA (Thailand); 20 = EN 50438 (Ireland); 21 = Czech Republic; 22 = Barbados; 23 = CEI 0-21 Areti (Italy); 24 = EN 50549; 25 = Denmark; 26 = Regulation 1; 27 = Regulation 2; 28 = Regulation 3; 29 = Regulation 4; 30 = Regulation 5; 31 = Regulation 6
- **GridBOSS:** 0 = UL 1741 & IEEE 1547; 1 = HECO (Hawaii); 2 = California Rule 21; 5 = LUMA (Puerto Rico); 6 = KIUC (Kauai)

## HR 204: Lead-acid battery capacity (HR 204)

`BatCapacityMirror`. The capacity of a lead-acid battery bank. On some models it is the same store as HR 147.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 Ah | — | — | 1-65535 | 50-5000 | 1-65535 | 150 | high | 6 | The same store as HR 147. The Ah is rated only medium: the manual gives no unit. |
| 18kPV | 1 Ah | — | — | 50-5000 | 50-5000 | 50-5000 | — | high | 2.4 | A store of its own: HR 147 isn't served. Up to 850 before App 0x17, 1600 on 0x17, 5000 from 0x18. For lead-acid, or lithium types 30 and 31, a write also sets HR 101 and 102 to half of it, at most 250 A. |
| 6000XP | 1 Ah | — | — | — | 50-5000 | 1-65535 | 150 | high | 6 | The same store as HR 147. |
| XR 60 | 1 Ah | — | — | — | — | 50-5000 | 0 | medium | 6 | For lead-acid, or lithium types 30 and 31, a write also sets HR 101 and 102 to half of it, at most 250 A. |
| GridBOSS | — | — | — | — | — | 50-850 | 0 | n/a (inherited) | — |  |

## HR 205: Grid type

`GridType`. The nominal voltage and layout of the grid.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | option | 0-4 | — | 0-4 | 0-4 | 0-1, 3-4 | 0 | high | 2.1 | With HR 1 bit 3 set, a write takes 0 and 1; with it clear, 3 and 4. It never takes 2. Writing 0 also sets HR 90 to 240. |
| XR 60 | option | — | — | — | 0-4 | 0-1, 3-5 | 0 | high | 2.1 | With HR 1 bit 3 set, a write takes 0 and 1; with it clear, 3 and 4. Writing 4 also changes HR 90. |
| GridBOSS | option | — | — | — | — | 0-1 | 0 | low | — | Reloads HR 25-62: 0 for 240 V, 1 for 208 V. |

- **18kPV:** 0 = 240/120 V; 1 = 208/120 V; 2 = 240 V; 3 = 230 V; 4 = 200/100 V
- **XR 60:** 0 = 240/120 V; 1 = 208/120 V; 3 = 230 V; 4 = 200/100 V
- **GridBOSS:** 0 = 240/120 V; 1 = 208/120 V

## HR 206: Grid peak shaving, power 1

`PeakShavingPower1`. The most power to take from the grid while peak shaving, set 1.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 kW | — | 0-255 | 0-255 | 0-255 | 0-255 | 0 | high | 5 | Needs HR 179 bit 7. The battery starts discharging when the grid import is 200 W under it (100 W up to DSP 0x1C), and charging is held back to keep the import 400 W under it (200 W). A value under 0.4 kW acts as 0.4 kW (0.2 kW from DSP 0x12 to 0x1C). |
| XR 60 | 0.1 kW | — | — | 0-540 | 0-255 | 0-255 | 0 | high | 5 | Needs HR 179 bit 7. The battery starts discharging 200 W below it, and charging is cut to stay 400 W below it. |
| GridBOSS | — | — | — | — | — | 0-255 | 0 | n/a (inherited) | — |  |

## HR 207: Grid peak shaving, start SOC 1

`PeakShavingStartSOC1`. Peak shaving starts at or below this SOC, when it goes by SOC, set 1.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | 0-100 | 0-100 | 0-100 | 1-100 | 50 | high | 5 | Follows HR 105: see Linked limits. |
| XR 60 | 1 % | — | — | — | 0-100 | 1-100 | 50 | high | 5 | Stops 5 points above it. Follows HR 105: see Linked limits. |
| GridBOSS | — | — | — | — | — | 11-100 | 50 | n/a (inherited) | — |  |

## HR 208: Grid peak shaving, start voltage 1

`PeakShavingStartVolt1`. Peak shaving starts at or below this battery voltage, when it goes by voltage, set 1.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | 480-590 | 400-590 | 480-590 | 401-590 | 520 | high | 5 | Follows HR 169: see Linked limits. |
| XR 60 | 0.1 V | — | — | 750-1180 | — | 751-1180 | 1000 | high | 5 | Stops 2.0 V above it. HR 179 bit 10 selects voltage. Follows HR 169: see Linked limits. |
| GridBOSS | — | — | — | — | — | 400-590 | 520 | n/a (inherited) | — |  |

## HR 209 b0-7: Peak shaving window 1 start, hour

`PeakShavingT1StartHour`. The hour that peak-shaving window 1 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | 6 | Peak shaving can run only inside the window, once the battery is at or below its start SOC or voltage. While it runs, AC charge and charge first are off, unless the battery asks for a forced charge. |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 | Peak shaving runs inside the window; the end isn't included. |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 209 b8-15: Peak shaving window 1 start, minute

`PeakShavingT1StartMinute`. The minute that peak-shaving window 1 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 210 b0-7: Peak shaving window 1 end, hour

`PeakShavingT1EndHour`. The hour that peak-shaving window 1 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 210 b8-15: Peak shaving window 1 end, minute

`PeakShavingT1EndMinute`. The minute that peak-shaving window 1 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 211 b0-7: Peak shaving window 2 start, hour

`PeakShavingT2StartHour`. The hour that peak-shaving window 2 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 211 b8-15: Peak shaving window 2 start, minute

`PeakShavingT2StartMinute`. The minute that peak-shaving window 2 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 212 b0-7: Peak shaving window 2 end, hour

`PeakShavingT2EndHour`. The hour that peak-shaving window 2 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | 6 |  |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-23 | 0 | n/a (inherited) | — |  |

## HR 212 b8-15: Peak shaving window 2 end, minute

`PeakShavingT2EndMinute`. The minute that peak-shaving window 2 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | 6 |  |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-59 | 0 | n/a (inherited) | — |  |

## HR 213: Smart load start voltage

`SmartLoadStartVolt`. The smart load goes on at or above this battery voltage, when it goes by voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | 400-590 | 480-590 | 420-590 | 540 | high | 4 smart-load-volt | Follows HR 214: see Linked limits. |
| 18kPV | 0.1 V | — | 400-590 | 400-590 | 480-590 | 420-590 | 540 | high | 4 smart-load-volt | Follows HR 214: see Linked limits. |
| 6000XP | 0.1 V | — | 400-590 | — | 480-590 | 420-590 | 540 | high | 4 smart-load-volt | Follows HR 214: see Linked limits. |
| XR 60 | 0.1 V | — | — | 750-1180 | — | 800-1180 | 1000 | high | 4 smart-load-volt | Follows HR 214: see Linked limits. |
| GridBOSS | — | — | — | — | — | 400-590 | 540 | n/a (inherited) | — |  |

## HR 214: Smart load end voltage

`SmartLoadEndVolt`. The smart load goes off below this battery voltage, when it goes by voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | — | 400-590 | 400-520 | 400-570 | 480 | high | 4 smart-load-volt | At exactly this voltage it stays on. Follows HR 213: see Linked limits. |
| 18kPV | 0.1 V | — | 400-590 | 400-590 | 400-520 | 400-570 | 480 | high | 4 smart-load-volt | Goes off at the value itself, not only below it. Follows HR 213: see Linked limits. |
| 6000XP | 0.1 V | — | 400-590 | — | 400-520 | 400-570 | 480 | high | 4 smart-load-volt | Follows HR 213: see Linked limits. |
| XR 60 | 0.1 V | — | — | 750-1180 | — | 750-1130 | 800 | high | 4 smart-load-volt | Follows HR 213: see Linked limits. |
| GridBOSS | — | — | — | — | — | 400-570 | 480 | n/a (inherited) | — |  |

## HR 215: Smart load start SOC

`SmartLoadStartSOC`. The smart load goes on at or above this SOC, when it goes by SOC.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | 0-100 | 0-100 | 5-100 | 90 | high | 4 smart-load-soc | Follows HR 216: see Linked limits. |
| 18kPV | 1 % | — | 0-100 | 0-100 | 0-100 | 5-100 | 90 | high | 4 smart-load-soc | Follows HR 216: see Linked limits. |
| 6000XP | 1 % | — | 0-100 | — | 0-100 | 5-100 | 90 | high | 4 smart-load-soc | Follows HR 216: see Linked limits. |
| XR 60 | 1 % | — | — | — | 0-100 | 5-100 | 90 | high | 4 smart-load-soc | Follows HR 216: see Linked limits. |
| GridBOSS | — | — | — | — | — | 5-100 | 90 | n/a (inherited) | — |  |

## HR 216: Smart load end SOC

`SmartLoadEndSOC`. The smart load goes off below this SOC, when it goes by SOC.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | 0-100 | 0-100 | 0-95 | 60 | high | 4 smart-load-soc | At exactly this SOC it stays on. Follows HR 215: see Linked limits. |
| 18kPV | 1 % | — | 0-100 | 0-100 | 0-100 | 0-95 | 60 | high | 4 smart-load-soc | Goes off at the value itself, not only below it. Follows HR 215: see Linked limits. |
| 6000XP | 1 % | — | 0-100 | — | 0-100 | 0-95 | 60 | high | 4 smart-load-soc | Follows HR 215: see Linked limits. |
| XR 60 | 1 % | — | — | — | 0-100 | 0-95 | 60 | high | 4 smart-load-soc | Follows HR 215: see Linked limits. |
| GridBOSS | — | — | — | — | — | 0-95 | 60 | n/a (inherited) | — |  |

## HR 217: Smart load start PV power

`SmartLoadStartPVPower`. The smart load also needs this much PV power.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 kW | 0-255 | — | 0-255 | 0-120 | 0-255 | 5 | high | 6 | Stays on while the PV power, in whole steps of 100 W, is above it: 600 W is on and 599 W off at the default. Not checked in Battery or PV off-grid. |
| 18kPV | 0.1 kW | — | 0-255 | 0-255 | 0-120 | 0-255 | 5 | high | 6 |  |
| 6000XP | 0.1 kW | — | 0-255 | — | 0-120 | 0-255 | 5 | high | 6 | The manual prints the default as .05 kW, a misprint. |
| XR 60 | 0.1 kW | — | — | — | 0-120 | 0-255 | 5 | high | 6 |  |
| GridBOSS | — | — | — | — | — | 0-255 | 5 | n/a (inherited) | — |  |

## HR 218: Grid peak shaving, start SOC 2

`PeakShavingStartSOC2`. Peak shaving starts at or below this SOC, when it goes by SOC, set 2. Some sources call it the SOC at which peak shaving stops.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | 0-100 | 0-100 | 0-100 | 1-100 | 50 | high | 5 | Follows HR 105: see Linked limits. |
| XR 60 | 1 % | — | — | — | 0-100 | 0-100 | 50 | high | 5 | Stops 5 points above it. Follows HR 105: see Linked limits. |
| GridBOSS | — | — | — | — | — | 11-100 | 50 | n/a (inherited) | — |  |

## HR 219: Grid peak shaving, start voltage 2

`PeakShavingStartVolt2`. Peak shaving starts at or below this battery voltage, when it goes by voltage, set 2. Some sources call it the voltage at which peak shaving stops.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | 480-590 | 400-590 | 480-590 | 401-590 | 520 | high | 5 | Follows HR 169: see Linked limits. |
| XR 60 | 0.1 V | — | — | 750-1180 | — | 751-1180 | 1000 | high | 5 | Stops 2.0 V above it. HR 179 bit 10 selects voltage. Follows HR 169: see Linked limits. |
| GridBOSS | — | — | — | — | — | 400-590 | 520 | n/a (inherited) | — |  |

## HR 220: AC couple start SOC

`ACCoupleStartSOC`. AC coupling goes on at or below this SOC, when it goes by SOC.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | 0-99 | 0-80 | 0-99 | 0-101 | 50 | high | 4 ac-couple-soc | Works only in Battery off-grid, unless HR 21 bit 15 (export) is on. The 99 % is the manual's advice; its portal picture shows a range that ends at 80 %. Follows HR 221: see Linked limits. |
| 18kPV | 1 % | — | 0-99 | 0-100 | 0-99 | 0-100 | 100 | high | 4 ac-couple-soc | The factory default is above the manual's range. The 99 % is the newest manual's advice for frequency shifting; an older portal picture ends at 80 %. Before App 0x17: 0-89, default 50. Follows HR 221: see Linked limits. |
| 6000XP | 1 % | — | 0-101 | — | 0-99 | 0-101 | 50 | high | 4 ac-couple-soc | Follows HR 221: see Linked limits. |
| XR 60 | 1 % | — | — | 0-80 | 0-99 | 0-100 | 100 | high | 4 ac-couple-soc | Follows HR 221: see Linked limits. |
| GridBOSS | — | — | — | — | — | 0-99 | 50 | n/a (inherited) | — |  |

## HR 221: AC couple end SOC

`ACCoupleEndSOC`. AC coupling goes off at or above this SOC, when it goes by SOC.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | 0-100 | 0-100 | 0-100 | 0-101 | 90 | high | 4 ac-couple-soc | 101 means never. Follows HR 220: see Linked limits. |
| 18kPV | 1 % | — | 0-100 | 0-255 | 0-100 | 1-255 | 255 | high | 4 ac-couple-soc | Above 100 the AC coupling never goes off by SOC, so the default 255 means never. Before App 0x17: up to 100, default 90. Follows HR 220: see Linked limits. |
| 6000XP | 1 % | — | 0-101 | — | 0-100 | 0-101 | 90 | high | 4 ac-couple-soc | 101 means never. Follows HR 220: see Linked limits. |
| XR 60 | 1 % | — | — | 0-100 | 0-100 | 1-255 | 255 | high | 4 ac-couple-soc | Follows HR 220: see Linked limits. |
| GridBOSS | — | — | — | — | — | 0-100 | 90 | n/a (inherited) | — |  |

## HR 222: AC couple start voltage

`ACCoupleStartVolt`. AC coupling goes on at or below this battery voltage, when it goes by voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | 400-595 | 400-520 | 400-595 | 400-590 | 500 | high | 4 ac-couple-volt | Follows HR 223: see Linked limits. |
| 18kPV | 0.1 V | — | 400-520 | 400-595 | 400-595 | 400-595 | 595 | high | 4 ac-couple-volt | The factory default is 59.5 V. Before App 0x17: default 50.0 V. Follows HR 223: see Linked limits. |
| 6000XP | 0.1 V | — | 400-590 | — | 400-595 | 400-590 | 500 | high | 4 ac-couple-volt | Follows HR 223: see Linked limits. |
| XR 60 | 0.1 V | — | — | 750-1180 | — | 750-1130 | 750 | high | 4 ac-couple-volt | Follows HR 223: see Linked limits. |
| GridBOSS | — | — | — | — | — | 400-589 | 500 | n/a (inherited) | — |  |

## HR 223: AC couple end voltage

`ACCoupleEndVolt`. AC coupling goes off at or above this battery voltage, when it goes by voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | — | 420-800 | 400-560 | 420-800 | 400-590 | 540 | high | 4 ac-couple-volt | Follows HR 222: see Linked limits. |
| 18kPV | 0.1 V | — | 400-560 | 420-800 | 420-800 | 420-800 | 800 | high | 4 ac-couple-volt | A 48 V battery never reaches the default 80.0 V, so it means never. Before App 0x17: default 54.0 V. Follows HR 222: see Linked limits. |
| 6000XP | 0.1 V | — | 400-590 | — | 420-800 | 400-590 | 540 | high | 4 ac-couple-volt | Follows HR 222: see Linked limits. |
| XR 60 | 0.1 V | — | — | 750-1180 | — | 800-1180 | 1180 | high | 4 ac-couple-volt | The default is 1130 from App 0x08; the update keeps a stored value. Follows HR 222: see Linked limits. |
| GridBOSS | — | — | — | — | — | 0-590 | 540 | n/a (inherited) | — |  |

## HR 224: Unknown setting 224

`HoldWord224`. A holding register of unknown meaning. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | read-only | 0 | n/a (unused) | — | Refuses every write, and nothing reads it. |
| 18kPV | — | — | — | — | — | read-only | 0 | low | — | Refuses every write. |
| 6000XP | — | — | — | — | — | read-only | 0 | n/a (unused) | — | Refuses every write, and nothing reads it. |
| XR 60 | — | — | — | — | — | read-only | 0 | low | — |  |

## HR 224 b0: Generator start by SOC or voltage

`GenSOCVoltEnable`. Lets battery SOC or voltage start and stop the generator, using the thresholds in HR 194-197.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bool | — | — | — | — | 0-1 | 0 | high | — |  |

## HR 225: Unknown setting 225

`HoldWord225`. A holding register of unknown meaning. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Stored, but nothing uses it. |
| 6000XP | — | — | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Stores any word. Nothing reads it. |
| XR 60 | — | — | — | — | — | 0-65535 | 0 | n/a (unused) | 6 | Stored, but nothing uses it. |

## HR 225: Service page password

`LCDServicePassword`. The number that opens a protected page of the inverter's own screen.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | — | — | — | — | — | 0-65535 | 0 | medium | 6 | Typed on the screen, it opens a protected page. Anyone on the Modbus port can read it. |

## HR 225: Generator remote start

`GenRemoteStart`. Write 1 to start the generator, 0 to stop it. Goes back to 0 by itself after the time in HR 228. A command, not a stored setting.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bool | — | — | — | — | 0-1 | 0 | high | — | Keeps the low byte of a larger value. |

## HR 226 b2: Grid CT connected

`GridCTConnection`. Says that a current transformer measures the grid connection.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | 0-1 | — | — | — | 0-1 | 0 | high | 3 | Shows the CT ratio and direction rows on the screen. In a parallel system it also makes the units share their CT readings (DSP code, not run). From App 0x07 a change also sets HR 119 (0 when on, 20 when off), and it is refused while HR 0 bits 0-4 are 1 or 5. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | low | 6 | Stored. No screen shows it. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 | Setting 23 on the screen. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | low | 6 |  |

## HR 226 b3: Run without grid

`RunWithoutGrid`. For a system with no AC input.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | n/a (unused) | 3 | Stored, but nothing uses it. |
| 18kPV | bool | 0-1 | — | — | — | 0-1 | 0 | high | 6 | Hides the three grid warnings, W016-W018 (no AC, voltage, frequency). It changes nothing else that was found. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | low | 3 | No screen shows it. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | low | 6 | While on, warnings 16-18 are kept out of IR 63. |

## HR 226 b4: Neutral-ground bond

`NPEConnectInner`. Bonds neutral to ground inside the inverter while it runs off grid. The relay opens as soon as the grid or the generator is connected.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | 0-1 | — | — | — | 0-1 | 0 | high | 3 | A dynamic bond: the relay closes only while the inverter makes its own output, on the parallel master. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | low | 6 | Stored. No screen shows it. From DSP 0x17 it closes a relay output on the parallel master. It closes only while the grid relay is open, and only on boards that have the strap for it. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | high | 3 | The factory restore leaves it off. The v1.7.3 manual gives Enable as the default, the LuxPower manual Disable. A dynamic bond: the relay closes only while the inverter makes its own output, on the parallel master. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | low | 6 | ⚠️ Don't set it. While on, the unit closes a neutral-ground relay whenever the grid relay is open; the manual says this model never makes that bond. |

## HR 226 b5: Force standby

`ForceStandby`. Puts the inverter in standby.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | low | 3 |  |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | low | 3 |  |

## HR 226 b6: Offline timeout, enable

`OfflineTimeoutEn`. Goes to standby when no Modbus request has come for the set time.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | low | 3 | The time is in HR 229. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | low | 3 | The time is in HR 229. |

## HR 226 b15: Generator quick charge, start

`GenQuickChargeStart`. Starts a generator charge of 20 minutes, then clears itself.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | 0-1 | — | — | — | 0-1 | 0 | medium | 3 | Starts a 20-minute generator charge and clears itself. It isn't saved. |
| 18kPV | bool | — | — | — | — | 0-1 | 0 | low | 6 | Stored. No screen shows it. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | low | 3 | Starts a 20-minute generator charge and clears itself. It isn't saved. |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | low | 6 |  |

## HR 226 b7: Parallel settings sync

`ParaSettingsSync`. Sends this unit's settings to the other units of a parallel system. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | — | — | — | — | — | 0-1 | 1 | medium | 6 | Sends this unit's settings to the other units of a parallel system, a few at a time. HR 0, 1, 21, 90, 91, 110 and 179 go whatever it says. No screen shows it. The name is ours. |
| XR 60 | — | — | — | — | — | 0-1 | — | low | 6 | Sends this unit's settings to the other units of a parallel system, as on the 18kPV. Read in the code, not run. |

## HR 226 b10: Smart port box, enable

`GridBossEnable`. Says that EG4's smart port box is connected, by the name EG4's apps give it.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | bool | — | — | — | — | 0-1 | 0 | high | 6 | EG4 Connect calls it GridBOSS Enable.  From App 0x1E it only stays on with DSP firmware 0x1D or later, on a single or master unit. It tells the DSP (0x1E and up) that a GridBOSS is there. Also a switch on the inverter's own screen (Advanced, page 2, Grid Boss). |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 6 | EG4 Connect calls it GridBOSS Enable. What it switches isn't traced. |

## HR 226: Generator warm-up time

`GenWarmUpTime`. How long the generator's output must be good before the generator relay closes.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 s | — | — | 30-600 | 30-600 | 30-600 | 120 | high | — |  |

## HR 227: System charge limit, SOC

`SystemChargeSOCLimit`. Charging stops at this SOC, whatever the source, when it goes by SOC. 101 means no limit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 10-101 | — | 10-101 | 10-101 | 10-101 | 101 | high | 6 | On lithium the App stops charging at the limit (IR 95 bit 0 goes off). |
| 18kPV | 1 % | — | — | 10-101 | 10-101 | 10-255 | 101 | high | 6 | No screen shows it. |
| 6000XP | 1 % | — | — | — | 10-101 | 10-101 | 101 | high | 6 | Setting 36 on the screen. Whether the limit is held isn't traced. The DSP never uses it. |
| XR 60 | 1 % | — | — | — | 10-101 | 10-255 | 101 | high | 6 | Charging starts again 5 points below it. |

## HR 227: Generator cool-down time

`GenCoolDownTime`. How long the generator keeps running after the stop condition.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 s | — | — | — | 30-600 | 30-600 | 120 | high | — |  |

## HR 228: System charge limit, voltage

`SystemChargeVoltLimit`. Charging stops at this battery voltage, whatever the source, when it goes by voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | 400-595 | — | 400-595 | 400-595 | 400-595 | 595 | high | 6 | On lithium the App stops charging at the limit (IR 95 bit 0 goes off). Don't write it before App 0x07: only the low byte is stored, and that blocks charging until the next start. |
| 18kPV | 0.1 V | — | — | 400-595 | 400-595 | 400-595 | 595 | high | 6 | No screen shows it. |
| 6000XP | 0.1 V | — | — | — | 400-595 | 400-595 | 595 | high | 6 | Setting 36 on the screen. Whether the limit is held isn't traced. The DSP never uses it. |
| XR 60 | 0.1 V | — | — | 750-1180 | — | 750-1180 | 1180 | high | 6 | Used with HR 179 bit 9 set. Charging starts again 2.0 V below it. |

## HR 228: Generator remote auto turn-off time

`GenRemoteOffTime`. Run time after which a remote start (HR 225) ends by itself.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 min | — | — | 5-20 | 5-30 | 5-30 | 20 | high | — | On App 0x11 and 0x13 a time over 21 min never ends. |

## HR 229: Offline timeout

`OfflineTimeout`. How long the inverter keeps running without a Modbus request before it goes to standby, when that is switched on. It starts again at the second request.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 h | — | — | — | — | 1-65535 | 360 | low | 6 | Used only with HR 226 bit 6. How long the unit runs without a Modbus request on the dongle port before it goes to standby. It starts again at the second request. 360 is 36 hours. |
| 6000XP | 0.1 h | — | — | — | — | 1-65535 | 360 | low | 6 | Used only with HR 226 bit 6. How long the unit runs without a Modbus request on the dongle port before it goes to standby. It starts again at the second request. 360 is 36 hours. |

## HR 229 b0-3: Smart load enable (ports 1-4)

`SmartLoadEnable`. One bit per port. Only a port in smart-load mode keeps its bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bits | — | — | — | — | 0-15 | 0 | high | — | An enable for the wrong port mode is acknowledged and dropped. |

## HR 229 b4-7: Smart load on whenever grid is present (ports 1-4)

`SmartLoadGridAlwaysOn`. One bit per port. Keeps the port on while the grid is connected, whatever the SOC, voltage, PV or time.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bits | — | — | — | — | 0-15 | 0 | high | — |  |

## HR 229 b8-11: AC couple enable (ports 1-4)

`ACCoupleEnable`. One bit per port. Only a port in AC-couple mode keeps its bit.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bits | — | — | — | — | 0-15 | 0 | high | — | An enable for the wrong port mode is acknowledged and dropped. |

## HR 229 b12-15: Smart load shedding mode (ports 1-4)

`SheddingEnable`. One bit per port. Also uses PV power (HR 254-257) to switch the port.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bits | — | — | — | — | 0-15 | 0 | high | — |  |

## HR 230-233 b0-7: Smart load start SOC

`SmartLoadStartSOC`. The smart load goes on at or above this SOC, when it goes by SOC.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 % | — | — | 0-100 | 0-100 | 5-100 | 90 | high | — | One per smart port, 1-4 in order. At least 5 above the end SOC, in the same register. |

## HR 230-233 b8-15: Smart load end SOC

`SmartLoadEndSOC`. The smart load goes off below this SOC, when it goes by SOC.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 % | — | — | 0-100 | 0-100 | 0-95 | 60 | high | — | At least 5 below the start SOC. At exactly the end value the port goes off. |

## HR 232: Grid peak shaving, power 2

`PeakShavingPower2`. The most power to take from the grid while peak shaving, set 2.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 kW | — | 0-255 | 0-255 | 0-255 | 0-255 | 0 | high | 5 | Needs HR 179 bit 7. Takes the place of HR 206 in window 2; the DSP gets whichever applies in the same byte. |
| XR 60 | 0.1 kW | — | — | 0-540 | 0-255 | 0-255 | 0 | high | 5 | Needs HR 179 bit 7. |

## HR 233 b0: Quick charge, enable

`QuickChargeEnable`. Starts a quick charge of the battery. The time is in HR 234.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | bool | — | — | — | — | 0-1 | 0 | high | 3.5 |  |
| XR 60 | bool | — | — | — | — | 0-1 | 0 | high | 3.5 |  |

## HR 233 b1: Battery backup

`BatteryBackupCharge`. Charges the battery from the grid at once, up to a full battery.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | bool | — | — | — | — | 0-1 | 0 | high | 3.5 | ⚠️ Turning it on also sets HR 67 to 100, or HR 159 to 57.6 V, and ends a quick charge. |

## HR 234: Quick charge minutes

`QuickChargeMinutes`. How many minutes of the quick charge are left, which also sets how long it lasts. EG4's website calls it SNA_HOLD_QUICK_CHARGE_MINUTE.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | — | — | 0-65535 | 0 | high | 6 | Writing it starts a quick charge from the grid at once, for that many minutes, and 0 ends it. IR 210 counts it down, in seconds. |
| 18kPV | 1 min | — | — | — | 0-65535 | 1-65535 | 0 | high | 5 | Needs HR 233 bit 0. Turning quick charge on sets it to 60, and off to 0. It falls by 1 a minute, and at 0 quick charge turns itself off (run on App 0x2A). |
| 6000XP | 1 min | — | — | — | — | 0-65535 | 0 | high | 6 | Writing it starts a quick charge from the grid at once, for that many minutes, and 0 ends it. IR 210 counts it down, in seconds. |
| XR 60 | 1 min | — | — | — | 0-65535 | 1-65535 | 0 | high | 5 | Needs HR 233 bit 0. Turning quick charge on sets it to 60, and off to 0. It falls by 1 a minute, and at 0 quick charge turns itself off. |

## HR 234, 236, 238, 240: Smart load start voltage

`SmartLoadStartVolt`. The smart load goes on at or above this battery voltage, when it goes by voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 0.1 V | — | — | 400-590 | 400-590 | 420-590 | 540 | high | — | One per smart port, 1-4 in order. Write first the half that widens the gap. Follows HR 235, HR 237, HR 239, HR 241: see Linked limits. |

## HR 235, 237, 239, 241: Smart load end voltage

`SmartLoadEndVolt`. The smart load goes off below this battery voltage, when it goes by voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 0.1 V | — | — | 400-590 | 400-590 | 400-570 | 480 | high | — | At exactly the end value the port goes off. Follows HR 234, HR 236, HR 238, HR 240: see Linked limits. |

## HR 236: Absorption end current

`AbsorptionEndCurrent`. Lead-acid: the share of the battery capacity (HR 204) under which charging goes over from the charge voltage to the float voltage. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 1 % | — | — | — | — | 1-255 | 1 | low | — | Lead-acid only. When the charge power stays below this share of the capacity (HR 204) at the charge voltage (HR 99), charging goes over to the float voltage (HR 144). The limit is never below 100 W. |

## HR 237: Generator cool-down time

`GenCoolTime`. How long to leave the generator's input alone after a run has ended. A fixed unloaded run of 2 minutes comes before it.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 min | 0-999 | — | 1-255 | — | 0-255 | 0 | high | 6 | The screen goes to 99.9 min, but only one byte is stored. The DSP never uses it. Starts when the generator's start contact opens: for this time the inverter refuses the generator's input. The unloaded warm-up and cool-down runs, with the contact closed, are fixed at 2 minutes each. |
| 18kPV | 0.1 min | — | 1-255 | 1-255 | 1-255 | 1-255 | 4 | high | 6 | Values under 4 act as 4 (0.4 min). Needs release FAAB-1818 or later. No screen shows it. |
| 6000XP | 0.1 min | — | — | — | — | 0-255 | 0 | high (user override) | 6 | No screen shows it. The DSP never uses it. Starts when the generator's start contact opens: for this time the inverter refuses the generator's input. The unloaded warm-up and cool-down runs, with the contact closed, are fixed at 2 minutes each. |
| XR 60 | 0.1 min | — | — | — | 1-255 | 1-255; boot 4-255 | 4 | high | 6 | Values under 4 act as 4 (0.4 min). |

## HR 241: Unknown switch 241

`HoldWord241`. The opposite of one unnamed function switch. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | bool | — | — | — | — | 0-1 | 1 | low | — | 1 sets HR 110 bit 10 and 0 clears it. Higher values are answered but not stored. |

## HR 242: Neutral fault voltage limit

`NeutralFaultVolt`. The voltage at which the inverter reports a neutral fault (E023).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 18kPV | 0.1 V | — | — | — | — | 0-65535; boot 1-65535 | 300 | low | — | Used with DSP 0x1B or later; before, the limit was 30.0 V. ⚠️ A write is not checked. |

## HR 242-245 b0-7: AC couple start SOC

`ACCoupleStartSOC`. AC coupling goes on at or below this SOC, when it goes by SOC.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 % | — | — | 0-100 | 0-100 | 0-250 | 50 | high | — | One per smart port, 1-4 in order. At least 5 below the end SOC, in the same register. |

## HR 242-245 b8-15: AC couple end SOC

`ACCoupleEndSOC`. AC coupling goes off at or above this SOC, when it goes by SOC.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 % | — | — | 0-100 | 0-100 | 5-255 | 90 | high | — | At least 5 above the start SOC. An end above 100 is accepted but never reached. |

## HR 246 b0: Fan 3 custom limit, enable

`Fan3Slope`. Holds fan 3 to its speed limit. While it is off, the limit is 100 %.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 1 | n/a (unused) | 6 | The fan task never reads it, and no screen shows it. |

## HR 246 b1-7: Fan 3 speed limit

`Fan3MaxSpeed`. The highest speed of fan 3, while its custom limit is on.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | — | — | 10-100 | 70 | n/a (unused) | 6 | As its enable bit: no effect. HR 246 is refused unless both of its bytes hold a speed of 10-100 %. |

## HR 246 b8: Fan 4 custom limit, enable

`Fan4Slope`. Holds fan 4 to its speed limit. While it is off, the limit is 100 %.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | 0-1 | — | — | — | 0-1 | 1 | high | 6 |  |

## HR 246 b9-15: Fan 4 speed limit

`Fan4MaxSpeed`. The highest speed of fan 4, while its custom limit is on.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 10-100 | 10-100 | — | — | 10-100 | 70 | high | 6 | HR 246 is refused unless both of its bytes hold a speed of 10-100 %. |

## HR 246, 248, 250, 252: AC couple start voltage

`ACCoupleStartVolt`. AC coupling goes on at or below this battery voltage, when it goes by voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 0.1 V | — | — | 400-520 | 400-520 | 400-570 | 500 | high | — | One per smart port, 1-4 in order. Follows HR 247, HR 249, HR 251, HR 253: see Linked limits. |

## HR 247 b0: Fan 5 custom limit, enable

`Fan5Slope`. Holds fan 5 to its speed limit. While it is off, the limit is 100 %.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | 0-1 | — | — | — | 0-1 | 1 | high | 6 |  |
| 18kPV | — | — | — | — | — | — | 0 | n/a (not served) | — |  |
| 6000XP | — | — | — | — | — | — | — | n/a (not served) | — |  |
| XR 60 | — | — | — | — | — | — | 0 | n/a (not served) | — |  |

## HR 247 b1-7: Fan 5 speed limit

`Fan5MaxSpeed`. The highest speed of fan 5, while its custom limit is on.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 10-100 | 10-100 | — | — | 10-100 | 70 | high | 6 | Only the low byte of HR 247 is checked and stored. |
| 18kPV | — | — | — | — | — | — | 0 | n/a (not served) | — |  |
| 6000XP | — | — | — | — | — | — | — | n/a (not served) | — |  |
| XR 60 | — | — | — | — | — | — | 0 | n/a (not served) | — |  |

## HR 247, 249, 251, 253: AC couple end voltage

`ACCoupleEndVolt`. AC coupling goes off at or above this battery voltage, when it goes by voltage.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 0.1 V | — | — | 480-590 | 480-590 | 420-590 | 540 | high | — | Follows HR 246, HR 248, HR 250, HR 252: see Linked limits. |

## HR 253: Discharge recovery margin, SOC

`RecoveryThresholdSOC`. How far the SOC must rise above the discharge cut-off before discharging starts again. It isn't the Modbus PDF's BatLowBackSOC (HR 165).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | 2-100 | — | — | — | 2-100 | 10 | high name, medium default | 6 | The manual gives a margin of 5 %. Works only from DSP 0x09. Before, the margin is fixed at 10 %. |
| 6000XP | 1 % | — | — | — | — | 2-100 | 10 | high | 6 | The manual gives the same 10 % as a fixed margin, not as a setting. Works only from DSP 0x12. Before, the margin is fixed at 10 %. |
| XR 60 | 1 % | — | — | — | — | 5-80 | 5 | n/a (unused) | 6 | Stored, but nothing uses it. |

## HR 254: Discharge recovery margin, voltage

`RecoveryThresholdVolt`. How far the battery voltage must rise above the discharge cut-off before discharging starts again. It isn't the Modbus PDF's BatLowBackVoltage (HR 163).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 0.1 V | 10-250 | — | — | — | 10-250 | 30 | high name, medium default | 6 | The manual gives a margin of 2 V. Works only from DSP 0x09. Before, the margins are fixed at 3.0 V (HR 100, 169) and 2.0 V (HR 162). |
| 6000XP | 0.1 V | — | — | — | — | 10-250 | 30 | high | 6 | The manual gives the same 3 V as a fixed margin, not as a setting. Works only from DSP 0x12. Before, the margins are fixed at 3.0 V (HR 100, 169) and 2.0 V (HR 162). |
| XR 60 | — | — | — | — | — | 20-100 | 20 | n/a (unused) | 6 | Stored, but nothing uses it. |

## HR 254-257: Shedding start PV power (ports 1-4)

`SheddingStartPVPower`. PV power from which the shedding thresholds below replace the normal smart-load ones.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 0.1 kW | — | — | 0-255 | 0-255 | 0-255 | 0 | high | — | Keeps the low byte of a larger value. |

## HR 255: Unknown setting 255

`HoldWord255`. A holding register of unknown meaning. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | read-only | 0 | n/a (unused) | — | Refuses every write, and nothing reads it. |
| 6000XP | — | — | — | — | — | read-only | 0 | n/a (unused) | — | Refuses every write, and nothing reads it. |

## HR 256 b0-7: Generator window 1 start, hour

`GenT1StartHour`. The hour that generator run window 1 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| 6000XP | 1 h | — | — | — | — | 0-23 | 0 | medium | 6 | Setting 25 on the panel, as P1 and P2. |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |

## HR 256 b8-15: Generator window 1 start, minute

`GenT1StartMinute`. The minute that generator run window 1 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| 6000XP | 1 min | — | — | — | — | 0-59 | 0 | medium | 6 | Setting 25 on the panel, as P1 and P2. |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |

## HR 257 b0-7: Generator window 1 end, hour

`GenT1EndHour`. The hour that generator run window 1 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | — | — | 0-23 | 23 | high | 6 |  |
| 6000XP | 1 h | — | — | — | — | 0-23 | 23 | medium | 6 | Setting 25 on the panel, as P1 and P2. |
| XR 60 | 1 h | — | — | — | — | 0-23 | 23 | high | 6 |  |

## HR 257 b8-15: Generator window 1 end, minute

`GenT1EndMinute`. The minute that generator run window 1 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | — | — | 0-59 | 59 | high | 6 |  |
| 6000XP | 1 min | — | — | — | — | 0-59 | 59 | medium | 6 | Setting 25 on the panel, as P1 and P2. |
| XR 60 | 1 min | — | — | — | — | 0-59 | 59 | high | 6 |  |

## HR 258 b0-7: Generator window 2 start, hour

`GenT2StartHour`. The hour that generator run window 2 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| 6000XP | 1 h | — | — | — | — | 0-23 | 0 | medium | 6 | Setting 25 on the panel, as P1 and P2. |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |

## HR 258 b8-15: Generator window 2 start, minute

`GenT2StartMinute`. The minute that generator run window 2 starts.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| 6000XP | 1 min | — | — | — | — | 0-59 | 0 | medium | 6 | Setting 25 on the panel, as P1 and P2. |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |

## HR 258-261 b0-7: Shedding start SOC (ports 1-4)

`SheddingStartSOC`. As the smart load start SOC, used while PV is at or above HR 254-257.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 % | — | — | 0-100 | 0-100 | 5-100 | 90 | high | — | At least 5 above the end SOC, in the same register. |

## HR 258-261 b8-15: Shedding end SOC (ports 1-4)

`SheddingEndSOC`. As the smart load end SOC, used while PV is at or above HR 254-257.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 % | — | — | 0-100 | 0-100 | 0-95 | 60 | high | — |  |

## HR 259 b0-7: Generator window 2 end, hour

`GenT2EndHour`. The hour that generator run window 2 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |
| 6000XP | 1 h | — | — | — | — | 0-23 | 0 | medium | 6 | Setting 25 on the panel, as P1 and P2. |
| XR 60 | 1 h | — | — | — | — | 0-23 | 0 | high | 6 |  |

## HR 259 b8-15: Generator window 2 end, minute

`GenT2EndMinute`. The minute that generator run window 2 ends.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |
| 6000XP | 1 min | — | — | — | — | 0-59 | 0 | medium | 6 | Setting 25 on the panel, as P1 and P2. |
| XR 60 | 1 min | — | — | — | — | 0-59 | 0 | high | 6 |  |

## HR 262, 264, 266, 268: Shedding start voltage (ports 1-4)

`SheddingStartVolt`. As the smart load start voltage, used while PV is at or above HR 254-257.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 0.1 V | — | — | 400-520 | 400-520 | 420-590 | 540 | high | — | Follows HR 263, HR 265, HR 267, HR 269: see Linked limits. |

## HR 263, 265, 267, 269: Shedding end voltage (ports 1-4)

`SheddingEndVolt`. As the smart load end voltage, used while PV is at or above HR 254-257.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 0.1 V | — | — | 480-590 | 480-590 | 400-570 | 480 | high | — | Follows HR 262, HR 264, HR 266, HR 268: see Linked limits. |

## HR 270, 276, 282, 288 b0-7: Smart load window 1 start, hour (ports 1-4)

`SmartLoadT1StartHour`. The hour that time window 1 starts, for smart ports 1-4 in order. The start is included and the end isn't. 00:00 to 00:00 is never active.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | — |  |

## HR 270, 276, 282, 288 b8-15: Smart load window 1 start, minute (ports 1-4)

`SmartLoadT1StartMinute`. The minute that time window 1 starts, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | — |  |

## HR 271, 277, 283, 289 b0-7: Smart load window 1 end, hour (ports 1-4)

`SmartLoadT1EndHour`. The hour that time window 1 ends, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | — |  |

## HR 271, 277, 283, 289 b8-15: Smart load window 1 end, minute (ports 1-4)

`SmartLoadT1EndMinute`. The minute that time window 1 ends, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | — |  |

## HR 272, 278, 284, 290 b0-7: Smart load window 2 start, hour (ports 1-4)

`SmartLoadT2StartHour`. The hour that time window 2 starts, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | — |  |

## HR 272, 278, 284, 290 b8-15: Smart load window 2 start, minute (ports 1-4)

`SmartLoadT2StartMinute`. The minute that time window 2 starts, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | — |  |

## HR 273, 279, 285, 291 b0-7: Smart load window 2 end, hour (ports 1-4)

`SmartLoadT2EndHour`. The hour that time window 2 ends, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | — |  |

## HR 273, 279, 285, 291 b8-15: Smart load window 2 end, minute (ports 1-4)

`SmartLoadT2EndMinute`. The minute that time window 2 ends, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | — |  |

## HR 274, 280, 286, 292 b0-7: Smart load window 3 start, hour (ports 1-4)

`SmartLoadT3StartHour`. The hour that time window 3 starts, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | — |  |

## HR 274, 280, 286, 292 b8-15: Smart load window 3 start, minute (ports 1-4)

`SmartLoadT3StartMinute`. The minute that time window 3 starts, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | — |  |

## HR 275, 281, 287, 293 b0-7: Smart load window 3 end, hour (ports 1-4)

`SmartLoadT3EndHour`. The hour that time window 3 ends, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | — |  |

## HR 275, 281, 287, 293 b8-15: Smart load window 3 end, minute (ports 1-4)

`SmartLoadT3EndMinute`. The minute that time window 3 ends, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | — |  |

## HR 294, 300, 306, 312 b0-7: AC couple window 1 start, hour (ports 1-4)

`ACCoupleT1StartHour`. The hour that time window 1 starts, for smart ports 1-4 in order. The start is included and the end isn't. 00:00 to 00:00 is never active.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | — |  |

## HR 294, 300, 306, 312 b8-15: AC couple window 1 start, minute (ports 1-4)

`ACCoupleT1StartMinute`. The minute that time window 1 starts, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | — |  |

## HR 295, 301, 307, 313 b0-7: AC couple window 1 end, hour (ports 1-4)

`ACCoupleT1EndHour`. The hour that time window 1 ends, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | — |  |

## HR 295, 301, 307, 313 b8-15: AC couple window 1 end, minute (ports 1-4)

`ACCoupleT1EndMinute`. The minute that time window 1 ends, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | — |  |

## HR 296, 302, 308, 314 b0-7: AC couple window 2 start, hour (ports 1-4)

`ACCoupleT2StartHour`. The hour that time window 2 starts, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | — |  |

## HR 296, 302, 308, 314 b8-15: AC couple window 2 start, minute (ports 1-4)

`ACCoupleT2StartMinute`. The minute that time window 2 starts, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | — |  |

## HR 297, 303, 309, 315 b0-7: AC couple window 2 end, hour (ports 1-4)

`ACCoupleT2EndHour`. The hour that time window 2 ends, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | — |  |

## HR 297, 303, 309, 315 b8-15: AC couple window 2 end, minute (ports 1-4)

`ACCoupleT2EndMinute`. The minute that time window 2 ends, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | — |  |

## HR 298, 304, 310, 316 b0-7: AC couple window 3 start, hour (ports 1-4)

`ACCoupleT3StartHour`. The hour that time window 3 starts, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | — |  |

## HR 298, 304, 310, 316 b8-15: AC couple window 3 start, minute (ports 1-4)

`ACCoupleT3StartMinute`. The minute that time window 3 starts, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | — |  |

## HR 299, 305, 311, 317 b0-7: AC couple window 3 end, hour (ports 1-4)

`ACCoupleT3EndHour`. The hour that time window 3 ends, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 h | — | — | 0-23 | — | 0-23 | 0 | high | — |  |

## HR 299, 305, 311, 317 b8-15: AC couple window 3 end, minute (ports 1-4)

`ACCoupleT3EndMinute`. The minute that time window 3 ends, for smart ports 1-4 in order.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 min | — | — | 0-59 | — | 0-59 | 0 | high | — |  |

## HR 318: Nominal grid frequency

`GridFrequency`. The firmware overwrites it when it detects or receives another value.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | option | — | — | — | 0-1 | 0-1 | 1 | high | — |  |

- **GridBOSS:** 0 = 50 Hz; 1 = 60 Hz

## HR 319: Leftover word 319

`LeftoverWord319`. Stored and served; no reader found. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | — | — | — | — | — | 0-65535 | 0 | n/a (inherited) | — |  |

## HR 320: Save and restart (command)

`RestartRequest`. Writing 1 saves the energy counters and then restarts the unit, like HR 11 bit 7. Nothing is cleared. Changing some settings raises it too.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bool | — | — | — | — | 0-1 | 0 | low | — |  |

## HR 321: Busbar current rating

`BusbarRating`. The busbar's rated current. The protection acts when the measured current goes over 80 % of it.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 A | — | — | — | — | 50-5000 | 240 | high | — | On App 0x11 and 0x13 the unit is 0.1 A, not A. 0x14 still has the default 8000, so its protection never trips. The update to 0x16 sets it to 240 A once, whatever was set before: write your value down and set it again. |

## HR 322: Settings waiting to be saved

`PendingSaveMask`. Bits set when a setting changes and still has to be written to storage. Writes are acknowledged and ignored.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bits | — | — | — | — | any value; not stored | 0 | low | — |  |

## HR 600: Clear the exit reasons

`ClearExitReasons`. Clears both exit reasons, over and over, until 0 is written. Leave it at 0, as it removes what you need to find out why the inverter stopped. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | low | — | IR 600-603 stay as they are. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | low | — | IR 600-603 stay as they are. |

## HR 601: Battery voltage sampling, disable

`BatVoltSampleDisable`. EG4's website calls it HOLD_BATT_VOLT_SAMPLE_DISABLE. What it does isn't traced.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 6000XP | — | — | — | 0-2 | — | 0-2 | 0 | low | — |  |

## HR 602: PV arc-fault channels

`AFCIChannelMask`. Which PV inputs can raise the arc-fault alarm, one bit per channel. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bits | — | — | — | — | 1-15 | 10 | low | — | Bit 0 is channel 1. By default only channels 2 and 4 can raise the alarm. |
| 6000XP | bits | — | — | — | — | 1-15 | 10 | low | — | Bit 0 is channel 1. By default only channels 2 and 4 can raise the alarm. |

## HR 603: Frequency self-adaptation, enable

`FreqSelfAdaptEn`. Whether the output frequency follows the grid's. EG4's website calls it FUNC_FREQUENCY_SELF_ADAPTATION_EN.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | 0 | low | — | ⚠️ The other way round than its name: 0 lets the output frequency (HR 91) follow a 50 or 60 Hz grid, 1 keeps it as set. |
| 6000XP | bool | — | — | — | — | 0-1 | 0 | low | — | ⚠️ The other way round than its name: 0 lets the output frequency (HR 91) follow a 50 or 60 Hz grid, 1 keeps it as set. |

## HR 604: Fan speed, manual

`FanSpeedManual`. Fixes the fan speed. 0 is automatic. A restart sets it back to 0. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | 1 % | — | — | — | — | 0-100 | 0 | low | — | 0 is automatic. All five fan outputs follow it. |
| 6000XP | 1 % | — | — | — | — | 0-100 | 0 | low | — | 0 is automatic. Two of the three fan outputs follow it. HR 24 held it before App 0x0D. |

## HR 605: Phase order at 120/208 V

`OutputPhaseOrder`. Which way round the second leg runs when the output is 120/208 V. The unit measures the grid and sets this itself. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | option | — | — | — | — | 0-1 | 0 | low | — | No effect at 120/240 V. |
| 6000XP | option | — | — | — | — | 0-1 | 0 | low | — | No effect at 120/240 V. |

- **12000XP, 6000XP:** 0 = 120 degrees behind; 1 = 120 degrees ahead

## HR 606: Battery warning buzzer, enable

`BatWarningBuzzerEn`. Beeps while the low battery warning is on. EG4's website calls it FUNC_BATTERY_WARNING_BUZZER_EN.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-255 | 0 | low | — | Bit 0 makes the unit beep while warning W026 (battery voltage low) is on: for up to 30 s. The other bits do nothing. Needs the buzzer on (HR 110 bit 7). |
| 6000XP | bool | — | — | — | — | 0-255 | 0 | low | — | Bit 0 makes the unit beep while warning W026 (battery voltage low) is on: for up to 30 s. The other bits do nothing. Needs the buzzer on (HR 110 bit 7). |

## HR 607: Unknown switch 607

`HoldWord607`. The same bit as HR 17 bit 2. What for is not known. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-1 | 0 | low | — | The same bit as HR 17 bit 2. Goes to the DSP, which never tests it. |

## HR 608: Unknown setting 608

`HoldWord608`. A stored setting that goes to the DSP. What for is not known. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-200 | 50 | n/a (unused) | — | Stored, but nothing uses it. |

## HR 609: Unknown switch 609

`HoldWord609`. A stored setting that goes to the DSP. What for is not known. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | — | — | — | — | — | 0-1 | — | n/a (unused) | — | Stored, but nothing uses it. |

## HR 610: Taper charging near the BMS limit

`BMSChgTaperEn`. Lowers the charge current as the battery nears the charge voltage its BMS allows. The name is ours.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 12000XP | bool | — | — | — | — | 0-1 | — | low | — | Battery type 1 (HR 0 bits 8-9) only; for lithium the App decides by itself. It isn't saved. |

## HR 2002: Smart port modes (second address)

`SmartPortMode_alias`. The same byte as HR 20, read and write.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bits | — | — | — | — | 0-255 | 0 | high | — |  |

## HR 2003-2097: Smart port settings (second address)

`SmartPort_alias`. The same settings as HR 224-319: HR 2003 + n is HR 224 + n. HR 2032 checks its limit against HR 252 the wrong way round, so write HR 253 instead.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | — | — | — | — | — | — | — | medium | — | Ranges and defaults as at the first address, HR 224-318. EG4 Connect uses these addresses, so each counts as high where the first one does. |

## HR 2098: Smart port settings (second address)

`SmartPort_alias`. The same settings as HR 224-319: HR 2003 + n is HR 224 + n. HR 2032 checks its limit against HR 252 the wrong way round, so write HR 253 instead.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | — | — | — | — | — | 0-65535 | 0 | n/a (inherited) | — |  |

## HR 2099: Second address of HR 321

`BusbarRating_alias`. Same word as HR 321.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 A | — | — | — | — | 50-5000 | 240 | high | — |  |

## HR 2100: Second address of HR 320

`RestartRequest_alias`. Same byte as HR 320.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bool | — | — | — | — | 0-1 | — | low | — |  |

## HR 2101 b0: Busbar (NEC) protection enable

`BusbarProtectionEn`. Turns on the 80 % busbar check against HR 321. Cleared while HR 2102 bit 0 is set.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bool | — | — | — | — | 0-1 | 0 | medium | — | Checks inverter current plus export minus import, per leg, against 80 % of HR 321. For a unit at the main panel. Forced off while HR 2102 bit 0 is 1. Before App 0x14 the protection always works, and this bit only picks what it measures. |

## HR 2101 b1-4: Smart load based on SOC/Volt (ports 1-4)

`SmartLoadBySOCVolt`. One bit per port. The port follows its start and end SOC or voltage and ignores the time windows.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bits | — | — | — | — | 0-15 | 0 | high | — |  |

## HR 2101 b5-8: Smart load based on Time + SOC/Volt (ports 1-4)

`SmartLoadByTimeAndSOCVolt`. One bit per port. The port is on only inside a time window and while SOC or voltage is above the end value.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bits | — | — | — | — | 0-15 | 0 | high | — | No effect before App 0x14. |

## HR 2102 b0: Run without inverter data

`InverterCommBypass`. Hides warning W000, bypasses the generator SOC and voltage control, fixes AC couple to on with grid and off without, and forces the busbar protection off.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bool | — | — | — | 0-1 | 0-1 | 0 | low | — | ⚠️ EG4 Connect offers it as the installation location, 1 = main panel, but that isn't what it does: 1 turns the busbar protection (HR 2101 bit 0) off and starts the generator without inverter data. |

## HR 2102 b1: Hide grid warnings

`GridWarningOff`. Hides the grid warnings W016, W017 and W018. No effect before IAAB-14.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bool | — | — | — | — | 0-1 | 0 | low | — |  |

## HR 2103: Smart-load shedding order

`ShedPriority`. Four bits per port, port 1 lowest. Bits 0-1 are the rank: 0 highest priority, 1 high, 2 low, 3 lowest, and the lowest priority is shed first. Bit 2 marks a port to shed only after the unmarked ones.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bits | — | — | — | — | — | 12816 | high | — | The default is 0x3210. The ranks must all differ. Needs App 0x14. |

## HR 2104: Smart-load total power limit

`ShedPowerLimit`. When the smart loads together draw more than this, ports are switched off one at a time.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 0.1 kW | — | — | — | — | 10-65535 | 800 | medium | — | Needs App 0x14. |

## HR 2105: Last save: year, month

`LastSave_YearMonth`. Packed like HR 12: year low, month high.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | — | — | — | — | — | any value; not stored | 0 | low | — | Needs App 0x14. |

## HR 2106: Last save: day, hour

`LastSave_DayHour`. Packed like HR 13: day low, hour high.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | — | — | — | — | — | any value; not stored | 0 | low | — | Needs App 0x14. |

## HR 2107: Last save: minute, second

`LastSave_MinuteSecond`. Packed like HR 14: minute low, second high.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | — | — | — | — | — | any value; not stored | 0 | low | — | Needs App 0x14. |

## HR 4097-4121: Voltage and current calibration

`CalibVI`. The gain behind IR 1-25: HR 4096 + n is IR n. Reads as gain × 1024.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | — | — | — | — | — | — | 1024 | low | — | Reads 922-1229. ⚠️ A write is a reference reading, not a gain, and is refused if the gain would leave 0.90-1.20. |

## HR 4122-4137: Power calibration

`CalibPower`. The gain behind each power, L1 then L2: grid, non-backup load, generator, backup load, smart ports 1-4. Same encoding.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | — | — | — | — | — | — | 1024 | low | — | Reads 922-1229. ⚠️ A write is a reference reading, not a gain, and is refused if the gain would leave 0.90-1.20. |

## HR 4500: Manual output control

`ManualOutputs`. While 1, the generator control stops and HR 4501-4509 can be written.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bool | — | — | — | — | 0-1 | 0 | low | — | 0 after a restart. |

## HR 4501: Grid relay

`GridRelay`. Reads the relay's output pin. Writing 0 or 1 asks for open or closed.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bool | — | — | — | — | 0-1 | — | low | — | Needs HR 4500. |

## HR 4502: Generator relay

`GenRelay`. As GridRelay, for the generator relay.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bool | — | — | — | — | 0-1 | — | low | — | Needs HR 4500. |

## HR 4503-4506: Smart port relays (ports 1-4)

`PortRelay`. As GridRelay, one register per port.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bool | — | — | — | — | 0-1 | — | low | — | Needs HR 4500. |

## HR 4507: Save and restart (command)

`RestartManual`. Writing 1 does what HR 320 does. Reads 0.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | — | — | — | — | — | write-only command | — | low | — | Needs HR 4500. |

## HR 4508: Generator start output

`GenStartOutput`. The output the generator control switches (GPIOE pin 1).

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bool | — | — | — | — | 0-1 | — | low | — | Needs HR 4500. Probably the Dry 1 contacts. |

## HR 4509: Unknown output

`OutputD6`. GPIOD pin 6. Not decoded.

| model | unit | screen | manual | site | app | write | default | rating | order | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GridBOSS | 1 bool | — | — | — | — | 0-1 | — | low | — | Needs HR 4500. Nothing drives it outside the manual and factory modes. Perhaps the Dry 2 contacts. |

## Linked limits

The window a Modbus write accepts, with the other registers at their current values. A window starts at the
highest value on its left and ends at the lowest on its right. Registers in one group check each other, so a write can be
refused until its neighbour moves: [`write-order.md`](../write-order.md#how-a-writer-uses-this) has the order. A
*one-sided* limit is checked only when that register is written.

| group | register | 12000XP | 18kPV | 6000XP | XR 60 | GridBOSS |
|---|---|---|---|---|---|---|
| soc-cutoff | HR 125 | 0 … HR 105, HR 164 | 0 … HR 105 | 0 … HR 105, HR 164 | 0 … HR 105 | — |
| soc-cutoff | HR 105 | 10, HR 125 … 100 | HR 125 … 90 | 10, HR 125 … 100 | HR 125 … 100 | — |
| soc-cutoff | HR 164 | HR 125 … 100 | — | HR 125 … 100 | — | — |
| volt-cutoff | HR 100 | 400 … HR 162, HR 169 | 400 … HR 169 | 400 … HR 162, HR 169 | 750 … HR 169 | — |
| volt-cutoff | HR 162 | 400, HR 100 … 560 | — | 400, HR 100 … 560 | — | — |
| volt-cutoff | HR 169 | 400, HR 100 … 580 | 400, HR 100 … 560 | 400, HR 100 … 580 | HR 100 … 1180 | — |
| ac-chg-volt | HR 158 | 384 … HR 159, 570 | 400 … HR 159 - 20 | 384 … HR 159, 570 | 750 … HR 159 - 50 | — |
| ac-chg-volt | HR 159 | 480, HR 158 … 590 | HR 158 + 20 … 590 | 480, HR 158 … 590 | HR 158 + 50 … 1180 | — |
| ac-chg-soc | HR 160 | 1 … HR 161, 90 | 0 … HR 67 - 1, 90 | 1 … HR 161, 90 | 0 … HR 67 - 1, 90 | — |
| ac-chg-soc | HR 161 | 20, HR 160 … 100 | — | 20, HR 160 … 100 | — | — |
| gen-chg-volt | HR 194 | 384 … HR 195, 570 | 400 … HR 195 - 20 | 384 … HR 195, 570 | 750 … HR 195 - 50 | — |
| gen-chg-volt | HR 195 | 480, HR 194 … 590 | HR 194 + 20 … 590 | 480, HR 194 … 590 | HR 194 + 50 … 1180 | — |
| gen-chg-soc | HR 196 | 1 … HR 197, 90 | 0 … HR 197 - 1 | 1 … HR 197, 90 | 0 … HR 197 - 1 | — |
| gen-chg-soc | HR 197 | 20, HR 196 … 100 | HR 196 + 1 … 100 | 20, HR 196 … 100 | HR 196 + 1 … 100 | — |
| smart-load-volt | HR 214 | 400 … HR 213 - 20 | 400 … HR 213 - 20 | 400 … HR 213 - 20 | 750 … HR 213 - 50 | — |
| smart-load-volt | HR 213 | HR 214 + 20 … 590 | HR 214 + 20 … 590 | HR 214 + 20 … 590 | HR 214 + 50 … 1180 | — |
| smart-load-soc | HR 216 | 0 … HR 215 - 5 | 0 … HR 215 - 5 | 0 … HR 215 - 5 | 0 … HR 215 - 5 | — |
| smart-load-soc | HR 215 | HR 216 + 5 … 100 | HR 216 + 5 … 100 | HR 216 + 5 … 100 | HR 216 + 5 … 100 | — |
| ac-couple-soc | HR 220 | 0 … HR 221, 101 | 0 … HR 221 - 1, 100 | 0 … HR 221, 101 | 0 … HR 221 - 1, 100 | — |
| ac-couple-soc | HR 221 | HR 220 … 101 | HR 220 + 1 … 255 | HR 220 … 101 | HR 220 + 1 … 255 | — |
| ac-couple-volt | HR 222 | 400 … HR 223, 590 | 400 … HR 223 - 20, 595 | 400 … HR 223, 590 | 750 … HR 223 - 50 | — |
| ac-couple-volt | HR 223 | HR 222 … 590 | HR 222 + 20 … 800 | HR 222 … 590 | HR 222 + 50 … 1180 | — |
| float | HR 144 | — | 500 … HR 99 | — | 800 … HR 99 | — |
| float | HR 99 | — | 500, HR 144 … 590 | — | HR 144 … 1180 | — |
| ac-chg-soc | HR 67 | — | HR 160 + 1 … 100 | — | HR 160 + 1 … 100 | — |
| grid-uv | HR 37 | — | 0 … HR 33 | — | 0 … HR 33 | — |
| grid-uv | HR 33 | — | HR 37 … HR 29 | — | HR 37 … HR 29 | — |
| grid-uv | HR 29 | — | HR 33 … 2299 | — | HR 33 … 2299 | — |
| grid-ov | HR 30 | — | 2301 … HR 34 | — | 2301 … HR 34 | — |
| grid-ov | HR 34 | — | HR 30 … HR 38 | — | HR 30 … HR 38 | — |
| grid-ov | HR 38 | — | HR 34 … 3200 | — | HR 34 … 3200 | — |
| grid-uf | HR 50 | — | 4500 … HR 46 | — | 4500 … HR 46 | — |
| grid-uf | HR 46 | — | HR 50 … HR 42 | — | HR 50 … HR 42 | — |
| grid-uf | HR 42 | — | HR 46 … 5999 | — | HR 46 … 5999 | — |
| grid-of | HR 43 | — | 5001 … HR 47 | — | 5001 … HR 47 | — |
| grid-of | HR 47 | — | HR 43 … HR 51 | — | HR 43 … HR 51 | — |
| grid-of | HR 51 | — | HR 47 … 6700 | — | HR 47 … 6700 | — |
| ovf-derate | HR 115 | — | 5001 … HR 124 - 1 | — | 5001 … HR 124 - 1 | — |
| ovf-derate | HR 124 | — | HR 115 + 1 … 6700 | — | HR 115 + 1 … 6700 | — |
| uvf-derate | HR 135 | — | 0 … HR 134 | — | 0 … HR 134 | — |
| uvf-derate | HR 134 | — | HR 135 … 6000 | — | HR 135 … 6000 | — |
| dischg-start | HR 117 | — | 0 … HR 116 - 1 | — | 0 … HR 116 - 1 | — |
| dischg-start | HR 116 | — | HR 117 + 1 … 65535 | — | HR 117 + 1 … 65535 | — |
| volt-watt | HR 181 | — | 2520 … HR 182 - 24 | — | 2520 … HR 182 - 24 | — |
| volt-watt | HR 182 | — | HR 181 + 24 … 2640 | — | HR 181 + 24 … 2640 | — |
| smart-load-volt | HR 234 | — | — | — | — | HR 235 + 20 … 590 |
| smart-load-volt | HR 235 | — | — | — | — | 400 … HR 234 - 20 |
| smart-load-volt | HR 236 | — | — | — | — | HR 237 + 20 … 590 |
| smart-load-volt | HR 237 | — | — | — | — | 400 … HR 236 - 20 |
| smart-load-volt | HR 238 | — | — | — | — | HR 239 + 20 … 590 |
| smart-load-volt | HR 239 | — | — | — | — | 400 … HR 238 - 20 |
| smart-load-volt | HR 240 | — | — | — | — | HR 241 + 20 … 590 |
| smart-load-volt | HR 241 | — | — | — | — | 400 … HR 240 - 20 |
| ac-couple-volt | HR 246 | — | — | — | — | 400 … HR 247 - 20 |
| ac-couple-volt | HR 247 | — | — | — | — | HR 246 + 20 … 590 |
| ac-couple-volt | HR 248 | — | — | — | — | 400 … HR 249 - 20 |
| ac-couple-volt | HR 249 | — | — | — | — | HR 248 + 20 … 590 |
| ac-couple-volt | HR 250 | — | — | — | — | 400 … HR 251 - 20 |
| ac-couple-volt | HR 251 | — | — | — | — | HR 250 + 20 … 590 |
| ac-couple-volt | HR 252 | — | — | — | — | 400 … HR 253 - 20 |
| ac-couple-volt | HR 253 | — | — | — | — | HR 252 + 20 … 590 |
| shedding-volt | HR 262 | — | — | — | — | HR 263 + 20 … 590 |
| shedding-volt | HR 263 | — | — | — | — | 400 … HR 262 - 20 |
| shedding-volt | HR 264 | — | — | — | — | HR 265 + 20 … 590 |
| shedding-volt | HR 265 | — | — | — | — | 400 … HR 264 - 20 |
| shedding-volt | HR 266 | — | — | — | — | HR 267 + 20 … 590 |
| shedding-volt | HR 267 | — | — | — | — | 400 … HR 266 - 20 |
| shedding-volt | HR 268 | — | — | — | — | HR 269 + 20 … 590 |
| shedding-volt | HR 269 | — | — | — | — | 400 … HR 268 - 20 |
| one-sided | HR 144 | 480 … HR 99, 580 | — | 480 … HR 99, 580 | — | — |
| one-sided | HR 207 | — | HR 105 + 1 … 100 | — | HR 105 + 1 … 100 | — |
| one-sided | HR 218 | — | HR 105 + 1 … 100 | — | HR 105 … 100 | — |
| one-sided | HR 208 | — | HR 169 + 1 … 590 | — | HR 169 + 1 … 1180 | — |
| one-sided | HR 219 | — | HR 169 + 1 … 590 | — | HR 169 + 1 … 1180 | — |
| one-sided | HR 118 | — | HR 100 … HR 99 - 21 | — | HR 100 … HR 99 - 21 | — |
