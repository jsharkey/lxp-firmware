# docs/76 — Raising confidence in the registers rated below high

A pass over every register rated low, medium or conflict on the five models (2026-12): the vendor documents were searched again, and what the documents leave open was run in
the factory firmware. This page lists what changed, what the words turned out to mean, and what stays open. The ratings themselves are in
[the register data](wiring/ARM-UART5-dongle/README.md); how they are given is in [provenance](wiring/ARM-UART5-dongle/provenance.md#which-sources-can-earn-which-rating).

> **Everything here comes from emulating or reading firmware, and from vendor documents.** Nothing was tried on a real unit, except where a stored capture is named.

> ⚠️ **Writes that do harm:**
> - **18kPV and XR 60, HR 133 while HR 132 is 0 (its default):** the write sets the lead-acid charge voltage (HR 99) to 6543.6 V and the cut-off voltage (HR 100) to 0.
> - **12000XP and 6000XP, HR 170:** any value but 0 switches a manual relay test mode on, and writing 0 doesn't end it. Only a restart does.
> - **XR 60, HR 226 bit 4:** closes a neutral-ground relay whenever the grid relay is open. The manual says this model never makes that bond.
> - **GridBOSS, HR 2102 bit 0:** EG4 Connect offers it as the installation location, but setting it (*main panel*) turns the busbar protection off.
> - **18kPV, HR 179 bit 5:** makes every grid trip time ten times longer.

## Why many traced words stay low

A firmware trace shows what a register does. The rating asks for more: a second source that names it. **With no screen, manual, EG4 page or Modbus PDF entry, a register stays low
however well its behaviour is known.** So many rows got a real name and a description here and still say low. A real unit wouldn't change that either; a document would.

Two more rules were applied strictly:

- **"Never used" needs every copy accounted for.** A bit that reaches the DSP inside a packed word stays low, even though no code tests it. That covers the XP models' HR 21 bits 1, 4, 6, 10 and 11
  and HR 120 bit 6, and the 18kPV's HR 64 and HR 120 bits 0 and 4-7. HR 179 bits 9 and 10 on the 12000XP stay low because EG4 Connect offers them, although App 0x07 never reads them.
- **Another model is not evidence.**

## What rose to high

| Model | Register | What it is | What settled it |
|---|---|---|---|
| 18kPV, XR 60 | HR 179 b3 | Export PV only (was a conflict with the Modbus PDF's battery wake-up) | EG4 Connect + run on ARM and DSP |
| XR 60 | HR 110 b14 | Off-grid mode | EG4 Connect + run on the DSP |
| 18kPV | HR 21 b1, b5, b6 | Over-frequency derating, neutral detection, soft start: their switches | 18kPV manual, *Installer Settings* + run |
| 18kPV | HR 226 b10 | GridBOSS enable | the LCD's page 56 + EG4 Connect |
| 18kPV | HR 110 b12-13 | the upper bits of the CT ratio | the LCD's CT ratio, run on App 0x2A |
| 18kPV | IR 6 high byte | Run trace | the LCD's *Run Trace* row and Debug pages |
| 18kPV | IR 77 b1, IR 105 b0-1 | AC couple delivers; battery firmware update | the Monitor Center's pages for this model |
| 12000XP, 6000XP | IR 400-403, 1000-1003 (each record) | date, time and code of the fault and warning history | the screens' record pages + manual |
| 12000XP | HR 256-259 | generator time windows | the Monitor Center's page + the windows were run |
| 6000XP | HR 133 high byte | battery packs in parallel | panel setting 03 + manual |
| 12000XP, 6000XP, XR 60 | IR 5003 (each pack) | pack capacity | the Monitor Center's battery page |
| 18kPV, XR 60 | IR 95, HR 0 b10-14 | battery permits; battery brand or lead-acid capacity | the Monitor Center for these models |
| 6000XP | HR 178 b0, b8 | fan 1 and fan 2 slope | the LCD's setting 24 has `FAN1 SLOP` and `FAN2 SLOP` views whose enable/disable icons follow the bits + the 6000XP and Lux manuals' setting 24 |

**One went down: IR 87 on the 12000XP and 6000XP, high to medium.** Its rating rested on the Monitor Center's *BMS Charge* and *BMS Discharge*, but the site takes those from **IR 95**. Use IR 95 to see whether
the battery may charge and discharge: it also has the App's later limits.

## New meanings

### 12000XP and 6000XP

Reference: App 0x07 with DSP 0x09, and App 0x12 with DSP 0x12. All run, unless it says *read*.

| Register | What it does | Where |
|---|---|---|
| HR 229, HR 226 b6 | Offline timeout, 0.1 h: standby after that long without a Modbus request on the dongle port; the second request starts it again | 12000XP 0801aa56; 6000XP 08013b40 |
| HR 226 b5 | keeps the unit in standby | same |
| HR 603 | 0 = the output frequency follows a 50 or 60 Hz grid, 1 = it doesn't. **The other way round than EG4's name** | DSP 988ab; 3ed10c |
| HR 604 | fan speed in %, 0 = automatic; lost at a restart | 080172d0; 08010abc |
| HR 605 | phase order of the second leg at 120/208 V; the unit measures and sets it | DSP 9c3e9; 3edc79 |
| HR 606 b0 | beeps while W026 is on | 08017022; 08010818 |
| HR 610 (12000XP) | lowers the charge current near the BMS voltage limit, battery type 1 | 08033c10 |
| HR 126-131 | mark 1 allows AC charge in its half hour, while HR 120 bits 1-3 aren't 0; marks 2 and 3 do nothing | 08034590; 08019e54 |
| HR 1 b1-2 | meter line speed: 0 and 3 are 2400 baud, 1 and 2 are 9600 | 0803dd04; 08026540 |
| IR 579 (12000XP) | insulation resistance of the PV wiring; under 100 five times in a row raises W020. The unit is probably kΩ | DSP |
| IR 586-588 (12000XP) | load in 0.1 % of the rated power | DSP |
| IR 546-549, 553 | inverter and output current by leg, 0.1 A | DSP |
| IR 568-576 (12000XP) | the factory's external three-phase meter | 0803dd04 |
| IR 3, 64, 67, 105 (6000XP) | the PV controller's bus voltage and two temperatures, and a second battery voltage | calibration writers |

**The 6000XP's PV controller talks straight to the App** (USART1, frames that start `4D 01`), not through the DSP. *Read* from both ends; the start bytes were run.

### 18kPV

Reference: App 0x1B with DSP 0x1C, and App 0x2A with DSP 0x2B. `tools/behave18k.py` and `tools/words18k.py` rerun it.

| Register | What it does | Where |
|---|---|---|
| HR 110 b7 | runs the generator for about 20 minutes without charging, then clears itself. Not the buzzer that other models have here | 1B 080130dc |
| HR 110 b10, HR 241 | needed for the grid-tied states (*read*). **HR 241 = 1 sets the bit, 0 clears it** | DSP 1C 89406 |
| HR 179 b4, HR 181-184 | volt-watt curve: 254.4, 259.2 and 264.0 V give 100, 60 and 20 % | DSP 1C 8a8e7 |
| HR 183 | counts mains cycles, not ms | same |
| HR 187 | belongs to the Q(P) curve, not Q(V). HR 188 and 192 do nothing | DSP 1C 89f4e |
| HR 236 | lead-acid: when the charge power falls under this share of the capacity, charging goes to the float voltage | DSP 2B 9d24c, 9199a |
| HR 21 b2, HR 21 b3 | demand response inputs (grid rules 2 and 3 only); ride-through outside 120.0-264.0 V | 1B 08010e04; DSP 1C 88af9 |
| IR 139 | reactive power, always positive: √(S² − P²) from IR 12, IR 18 and IR 16 or 17 | 1B 08011850 |
| IR 71-75 | the grid self-test: eight steps, run in full. Only with grid codes 8 and 18 | 1B 080125d8 |
| IR 174 | counts settings changes that came from the DSP or the parallel master | 1B 08026e44 |
| IR 78 | hardware version pins (*read*) | DSP 1C 9985b |

**IR 13, low byte (no discharge):** 1 not permitted; 2 the battery voltage reading collapsed, under about 4 V; 3 the battery converter's bus reading is over 20 V above the main one; 4 at start-up the bus wasn't
6 times the battery voltage; 5 the on-grid cut-off. **High byte (no charge):** 1 not permitted; 2 as discharge 4; 4 battery over 61.0 V.

**IR 148** is about the **grid relay**. Low byte, why it last opened: 1 grid not wanted, 2 grid not accepted, 3 fast grid loss, 4 fault, 5 the generator is used instead. Code 6 never occurs. High byte: 2 never
occurs, 3 the grid's waveform is far off its expected shape, 11 ready for off-grid running, 12 open.

**IR 6 high byte, the run trace.** The LCD's four Debug pages turn it into an answer (decimal codes):

- **Why no discharge:** 1 standby. 2, 31, 39, 40, 45, 52-55, 67 scheduled to charge. 3, 4, 7, 8, 11, 12, 14 qualifying the grid. 5, 18-20, 23, 24, 26, 27, 32, 34, 42, 62 battery can't discharge (cut-off). 6, 25, 28-30, 44 no use sensed, check the CTs. 9, 15, 36 grid not normal. 10, 37 discharge power limited to 0. 13 forced discharge off. 16, 17, 35 EPS off. 21, 33, 38, 43, 63-65 switching. 22 test. 41 charge first. 46-51 ready. 56-61 PV covers the EPS load.
- **Why no charge:** 2, 3, 5-7, 47, 51 not enough PV or grid unstable. 4, 9-15, 17-19, 24-28, 30-32, 50, 62 the battery says it can't charge. 8 syncing. 21 battery feeds EPS. 23, 29, 42, 43, 46, 48, 49, 59, 60 PV goes to the load. 34-41, 44, 45, 52-55, 61 ready.
- **Why no power from the grid terminals:** 3, 4, 7, 8, 11, 14, 36 qualifying. 5 BMS limits. 9, 12, 15 syncing. 10, 37 limited to 0. 16-21, 34, 35, 56-62 grid not stable. 22-32, 39-51, 65 output limited, check the settings. 52-55, 66 AC charging.
- **Why no EPS output:** 2-15, 23-33, 36-53, 55, 65-67 EPS on bypass. 16, 17, 35, 54 EPS off. 18, 20 no source and "No Batteries" off. 19 waiting for PV only. 34 grid off, battery low. 56-62 EPS running.

**The self-test's pages (App 0x2A, IR 1002-1026):**

Powers are in 0.1 kW, voltages in 0.1 V, frequencies in 0.01 Hz.

| Step | IR 1003 bits | IR 1004 and up |
|---|---|---|
| 1 battery | 0 not in standby; 1 warning bit 0; 2-4 warning bits 25-27; 5 / 6 battery forbids charge / discharge; 7 no battery type; 8 / 9 not good enough for the discharge / charge steps | 1004-05 warnings, 1006-07 faults, 1008 battery V, 1009 SOC |
| 2 grid | 0 not in standby; 1 warning bit 16; 2 voltage or 3 frequency outside the limits; 4 warning bit 3 | 1005-06 warnings, 1007-08 faults, 1009 Hz, 1010-11 L1 / L2 (IR 140/141), 1012 grid V (IR 12), 1013-14 IR 127/128, 1015 off-grid V, 1016 power, 1017 grid reason |
| 3 PV | 0 not in standby; 1 all inputs too low; 2 over the limit; 3 warning bit 23; 4 a fault bit. Skipped when all are under 20.0 V | 1004-05 warnings, 1006-07 faults, 1008 bus V, 1009-11 PV V |
| 4-10 | 0 not run; 1 state not reached; 2 power or voltage not reached | 1004 = IR 145 with bytes swapped, 1005-09 = IR 142, 143, 144, 146, 148, 1010 run trace |
| 4 PV charge | | 1011-13 PV V, 1014-16 PV power, 1017 battery power |
| 5 AC charge | | 1011 charger input, 1012 charge, 1013 grid import |
| 6 discharge | | 1011 battery, 1012 inverter, 1013 export |
| 7 off-grid | | 1011 battery, 1012 V, 1013 load |
| 8 AC couple | | 1011 V, 1012 Hz, 1013 power, 1014-18 GridBOSS answers |
| 9 smart load | | 1011 V, 1012 Hz, 1013 power, 1014-18 GridBOSS answers |
| 10 generator | | 1011 V, 1012 Hz, 1013 generator power, 1014 charge power |

### XR 60

Reference: App 07 with DSP xx09. App 06 and DSP xx08 weren't run.

| Register | What it does | Where |
|---|---|---|
| HR 11 b0, b2, b3 | clear the energy counters, the correction factors and the fault record, but only for a request that also carries a service key. An ordinary write is accepted and does nothing | 08057758 |
| HR 110 b7 | as on the 18kPV | 0806caec |
| HR 179 b9, b10 | end of charge by SOC (HR 227) or voltage (HR 228); limits of discharge by SOC (HR 105, 125) or voltage (HR 169, 100) | 08067568, 0806736e |
| HR 136, 193 | % of rated power per 0.6 Hz, not per Hz | DSP 8a809 |
| HR 96 | seconds on the US version, otherwise mains cycles | DSP 89e11 |
| IR 114, 170, 171-172 | 0, or not counting, up to 100 W | 08067d6c |
| IR 133-138 | always the backup output's total, never one leg | 0806850c |

### GridBOSS

Run on App 0x13, 0x14 and 0x16; `tools/gridboss_behave.py` reruns it. App 0x11 wasn't run.

- **IR 126:** 2 only when the grid is unusable and the generator is good, otherwise 1.
- **Over-current trips:** grid, non-backup and backup 220 A; generator and port 1 137.5 A; port 2 80 A; ports 3 and 4 66 A. The time in seconds is open.
- **IR 560-563** are instantaneous values, not RMS: a normal 120 V leg reads about 170 V.
- **IR 573** is an average over about 200 seconds, so it is too low after a restart. **IR 578 bit 8** is the busbar's first stage; **IR 599** is 4 at the first limit and 6 at the second.
- **HR 24 and 29-53:** the unit itself trips on these, with times in 10 ms, and it also checks each leg.

### Opening reasons (IR 514-519)

High byte, grid and generator relays (518, 519): 1 = no usable source, or the source is changing; 2 = the other source is in use; 3 = the inverter finds the grid not acceptable;
4 = inverters run off-grid; 5 = rapid shutdown; 6 = generator over-current; 7 = grid over-current; 8 = non-backup load over-current; 11 = manual outputs (HR 4500); 12 = factory test (HR 18).

High byte, port relays (514-517): 5 = port not in use, or its mode changed; 9 = inverter refuses AC couple; 10 = port fault or an update; 11 and 12 as above; 13 = smart load no longer wanted;
14 = AC couple not wanted (with grid); 15 = the same without grid (read only); 16 = no source.

Low byte, all: 1 = fast trip, 2 = fault or update, 3 = manual or test, 4 = normal control, 5 = AC couple conditions missing, 6 = port not in use.

Codes 1 and 2 share a case: when a good generator takes over, the grid relay shows 0x0204; it shows 0x0104 when no source is left. A backup or generator over-current doesn't open the grid relay.

### Grid rules (HR 203), 240 V

| HR 203 | HR 0 b0-4 | first limits, Hz | second and third limits, Hz | second low limit, V | third limits, V |
|---|---|---|---|---|---|
| 0 | 0 | 58.50 / 61.20 | 56.50 / 62.00 | 120 | 120 / 288 |
| 1 | 1 | 57.00 / 63.00 | 50.00 / 65.00 | 24 | 24 / 288 |
| 2 | 2 | 58.50 / 61.20 | 56.50 / 62.00, then 56.00 / 64.00 | 120 | 108 / 298 |
| 5 | 3 | 59.20 / 60.50 | 57.50 / 61.50 | 144 | 108 / 288 |
| 6 | 4 | as 1 | as 1 | as 1 | as 1 |

First voltage limits are 211.2 / 264.0 V and the second high limit is 288 V for all. The sets look like IEEE 1547, HECO, Rule 21 and so on, but those names come from another model, so they are only a guess here.

## Never used

- **12000XP:** HR 11 b4-6 and b8-15, 16, 64-66, 110 b1, b2, b4 and b12-13, 133, 148, 179 b1 and b3-7, 224, 225, 226 b3, 255, 608, 609.
- **6000XP:** HR 16, 46, 47, 50, 51, 120 b0, 224, 255.
- **18kPV:** HR 16, 133 high byte, 188, 192.
- **XR 60:** HR 11 b4-6 and b8-15, 16, 64, 120 b0 and b4-7, 133 high byte, 192, 225, 253, 254.

## Still open, and what would settle it

| Open | What would settle it |
|---|---|
| The names of most traced words (IR 521-598, HR 604, 605, 610, HR 110 b7) | a vendor document or screen that names them; a real unit wouldn't |
| 12000XP and 6000XP meter brand names (HR 1 b1-2); what the website calls HR 603 = 1 | the site's page beside a unit |
| GridBOSS HR 2101 b0 or HR 2102 b0 as the installation location | reading both on a real unit before and after changing the location on the site |
| GridBOSS HR 4509 as the Dry 2 contacts | a meter on Dry 2, or a photo of the board |
| Unit of IR 579 | a known resistance on the PV input |
| 18kPV IR 252 and 254: which one is export | a unit with the production meter |
| 18kPV HR 336 | the Monitor Center's page for a unit on App 0x27 or later |
| 18kPV IR 105 b5, IR 148 high code 12; GridBOSS IR 578 b9 | more tracing |
| 6000XP: the words of the PV controller (IR 520-526, 577, 578, 588) | running that chip's code; there is no setup for it yet |

## Rerun

    python3 tools/behave18k.py          # 18kPV settings; needs REGVER_DIR, DSP_1C and DSP_2B
    python3 tools/words18k.py           # 18kPV status words; the same
    python3 tools/gridboss_behave.py    # GRIDBOSS_IMAGES or image paths

The XP, XR 60 and battery results were run with one-off scripts on top of `arm_sim`, `dsp_emu`, `hist_inject`, `seg6k`, `xr60_behave` and `xr60_dsp`; the addresses above are the way back in.
