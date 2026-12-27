# docs/78 — Which settings move the write range of other settings

A search for every case where the values that a holding register accepts depend on another setting, on all five models and all 47 archived App
versions (2026-12). [write-order](wiring/ARM-UART5-dongle/write-order.md) has the rules for the reference versions, in the form a client needs.
This page has the versions and the evidence.

> **Emulated only.** Each image's own function 0x06 handler was run. Nothing was tried on a real unit.

## In short

- **Grid type matters a lot on the 18kPV and XR 60.** The US bit (HR 1 bit 3) and HR 205 move the middle of the grid voltage range between 208, 220, 230 and 240 V.
- **Battery type matters little.** It opens HR 144 on the 12000XP and 6000XP, and blocks HR 110 bit 0 on the XR 60 and on App 0x2A of the 18kPV. No other range follows it, and none follows the battery brand.
- **The rating moves current and power limits** on every hybrid model, but which ones differs by version.
- **A running 18kPV, XR 60 or GridBOSS refuses HR 0, 1, 112 and 113.**
- The rest is pairs of registers that limit each other, and switches that open a register.

## Method

- **Search.** For HR 0-399 and 1000-1039 (0-259 on the 12000XP and 6000XP), every RAM cell that the handler read during a write was changed, and the accepted range was measured again.
  This was done in full on at least one image of each model. A cell was tied to its register by writing that register.
- **Check on all versions.** Each cause found, and every selector value of grid type, rating, battery type and brand, system type and run state, was then set on all 47
  images, and the range of every register was measured again. Pairs of registers were run separately, from both sides.
- **After a restart.** Some limits are only worked out at start (18kPV, XR 60) or in a periodic pass (12000XP, 6000XP). That routine was run too, and is marked *start* below.
- **Packed registers** were tested by single bits and by pairs of bits.
- [`tools/hr_dependencies.py`](../tools/hr_dependencies.py) repeats the check; it also lists the cells behind one register.

"From" is the first App version by HR 9's high byte. No version means all versions.

## 18kPV

App 0x0A to 0x2A, 26 images. Handler: `0x0801C704` on `lux0860_FAAB-1Bxx_20240528_App`, `0x08048D10` on `lux1452_FAAB-2Axx_20261012_App`.

### Grid type

| cause | effect | from |
|---|---|---|
| HR 1 bit 3 (US) and HR 205 | HR 25, 29, 56 end 0.1 V below, and HR 26, 30, 41, 58 start 0.1 V above, a middle voltage: 230 V with bit 3 clear; with it set 240 V (HR 205 = 0), 208 V (1), 220 V (5) | all; HR 205 = 5 from 0x1F |
| HR 205 | a write reloads the grid table, so HR 29-38 and 182 also get new neighbours. HR 182 starts at 256.8, 222.9 or 235.6 V for 0, 1 and 5 (5 before App 0x21: 222.9 V) | all |
| HR 1 bit 3 | HR 0 bits 0-4: 0-4 when set (0-3 on 0x0A and 0x0D), 0-20 when clear | all |
| HR 1 bit 3 | HR 203: 0-2, 5, 6 when set, also 10 from 0x1F and 7 from 0x27. Otherwise 3, 4 and from 7 up, without the codes that moved to the US list | all |
| HR 1 bit 3 | HR 205: 0, 1 when set, also 5 from 0x1F; 3, 4 when clear, also 2 from 0x25 | all |
| HR 203 = 26-31, *start* | loads a 60 Hz table and sets HR 1 bit 3, so everything above changes. From 0x27 only 28-31 do; 26 and 27 load their table and leave the bit clear | all |
| HR 91 | HR 42, 43, 50, 51, 124 and 135 move, because a write reloads the frequency limits | 0x18 |
| HR 91 | HR 27 ends 0.01 Hz below, and HR 28 starts 0.01 Hz above, 50 or 60 Hz | 0x23 |
| HR 110 bit 2 (micro-grid) | HR 42, 43, 46, 47, 50, 51 go to 45 and 65 Hz. Up to 0x17 HR 103 is refused too | all |
| HR 0 bits 0-4 = 8 (Italy) | HR 104 takes 0-2; otherwise it is refused | seen from 0x0E |

### Rating (HR 0 bits 5-7), *start*

| code | HR 66, 74, 82 (0.1 kW) | HR 101, 102 (A), 0x0D-0x1C |
|---|---|---|
| 0 | 50 | 104 |
| 1 | 76 | 158 |
| 2 | 80 | 167 |
| 3 | 114 (90 on 0x0A and 0x0D) | 238 (188 on 0x0D) |
| 4 | 100 | 208 |
| 5 | 96 (110 up to 0x11) | 200 (229 up to 0x11) |
| 6 | 120 | 250 |
| 7 | 70 (100 on 0x0A and 0x0D) | 146 (208 on 0x0D) |

On 0x0D HR 177 and 198 follow it as well. From 0x1E HR 101 and 102 go to 4000 at any rating. From 0x2A HR 275, 276, 337, 338, 343 and 344 (periods 2 and 3) have the
limit of HR 66. The rating can't be written from 0x1E on without the service code ([Q50](31-factory-quirks.md)).

### Battery

| cause | effect | from |
|---|---|---|
| HR 0 bits 8-9 not 0 | HR 110 bit 0 (no battery) can't be set | 0x2A |
| HR 133 | recalculates HR 99 and 100, and so moves HR 118, 144 and 169. ⚠️ Not with HR 132 at 0 ([docs/76](76-raising-confidence.md)) | all |
| HR 1000 = 1, 2 | HR 180 takes 1-126 or 1-20 | 0x2A |

### Switches

| cause | effect | from |
|---|---|---|
| HR 21 bit 15 clear | HR 103 is refused | all |
| HR 110 bit 1 (zero export) | HR 21 bit 15 can't be set, and HR 103 is refused | 0x16 |
| HR 179 bit 7 | opens HR 206, and from 0x18 HR 232 | all |
| HR 233 bit 0 | opens HR 234 | 0x18 |
| HR 268 | HR 103 ends at it | 0x25 |

### Pairs

| pair | rule | from |
|---|---|---|
| HR 220, 221 | HR 221 above HR 220. HR 221 checks from 0x0E, HR 220 on every version | see rule |
| HR 222, 223 | HR 222 at most HR 223 up to 0x0D, 0.1 V below it from 0x0E, 2.0 V from 0x16 | see rule |
| HR 100, 118 | HR 118 starts at HR 100, not at 40.0 V | all |
| HR 158, 159 | a gap of 2.0 V, on HR 159 too from 0x16 | see rule |
| HR 67, 160 | HR 160 below HR 67 | 0x0E |
| HR 254 | the gap (instead of 2.0 V) of HR 158/159, 194/195, 213/214, 222/223, 345/347 and 346/348 | 0x2A |
| HR 253 | the gap (instead of 5 %) of HR 215/216 | 0x2A |
| HR 125 | at most the lowest of HR 105, 83, 279 and 280, and they can't go below HR 125. Before, only HR 105 | 0x2A |
| HR 100 | at most the lowest of HR 169, 202, 277 and 278, and they can't go below HR 100. Before, only HR 169 | 0x2A |
| HR 220, 222 | also at least 1 below HR 227 and 228. A write of HR 227 or 228 doesn't check back | 0x2A |
| HR 349/351, 350/352 | start below stop | 0x2A |

The other chains are as in [write-order](wiring/ARM-UART5-dongle/write-order.md#18kpv).

## XR 60

App 0x06 and 0x07. The rules are the 18kPV's, with these differences:

- HR 323 follows the middle voltage too, on 0x07.
- HR 27 and 28 follow HR 91 on 0x07 only.
- HR 110 bit 0 is blocked by a battery type, and HR 180 follows HR 1000, on both versions.
- HR 179 bit 3 can't be set while HR 103 is 0, which it is after HR 21 bit 15 is cleared.
- HR 66, 74 and 82 follow the rating as in the table above. After HR 203 = 26-31 and a start they go to 16.5 kW. HR 101 and 102 don't follow it.
- The later rules of App 0x2A for HR 125, 100, 220, 222, 253, 254 and 268 aren't there.

## GridBOSS

App 0x11, 0x13, 0x14 and 0x16 have the same dependencies.

- HR 1 bit 3 and HR 205 move the grid voltage limits as on the 18kPV. HR 205 = 5 is refused. HR 91 moves nothing, and neither does the battery type.
- HR 110 bit 1 blocks HR 21 bit 15. HR 21 bit 15 opens HR 103, HR 179 bit 7 opens HR 206, and HR 4500 opens HR 4501-4509.
- Start and stop voltages of the smart ports keep 2.0 V apart: HR 234/235 to 240/241, 246/247 to 252/253 and 262/263 to 268/269. At the second addresses
  (HR 2003 + n) the gap of the AC couple and generator pairs is 0.1 V.
- ⚠️ HR 2032, the second address of HR 253, checks the wrong way round ([Q51](31-factory-quirks.md)).

## 12000XP and 6000XP

12000XP App 0x03-0x07 (5 images), 6000XP App 0x0A-0x15 (10 images). Handlers: `0x0801F438` on `ceaa-07xx_vE_260214`, `0x08036524` on `ccaa-xx12xx_comm_250806`.

| cause | effect | 12000XP | 6000XP |
|---|---|---|---|
| HR 0 bits 5-7 (rating) | HR 101, 102, 168, 198 end at 180 A (7.5 kW), 230 A (10 kW), 270 A (14 kW), else 250 A. Before, 250 A at every rating | 0x07 | – |
| the same | HR 101 / 102 / 168 end at 110 A, or at 125 / 140 / 125 A with codes 6 and 7. On 0x0A all three and HR 198 go to 140 A, and on 0x0B build com_2 to 125 A | – | all |
| the same | HR 176 ends at 8.0 kW, 9.0 with code 6 and, from 0x12, 9.5 with code 7 | – | 0x0D |
| the same | HR 82 ends at 3.0, 5.0, 6.0 or 6.5 kW | – | 0x14 |
| HR 0 bits 8-9 = 1 (lead-acid) | opens HR 144: 48.0 V to HR 99, from 50.0 V on older versions | all; 48.0 V from 0x07 | all; 48.0 V from 0x12 |
| HR 0 bits 0-4 = 1 | HR 110 bit 10 and HR 226 bit 2 can't be set, nor HR 179 bit 0 | all | all; HR 179 from 0x0D |
| HR 0 bits 0-4 = 5 | the same three | 0x07 | only HR 110 bit 10, from 0x14 |
| HR 112 | HR 113 takes 1 at HR 112 = 1, 1-3 at 3, and is refused otherwise | all | all |
| HR 112 = 1, 3 | HR 101 and 102 up to 3520 A, while HR 110 bit 3 is set (the write sets it) | all | all |
| HR 112 = 1, 3 or HR 18 = 6 | HR 176 up to 9990, on older versions 65534. HR 177 up to 65534 | all; 9990 from 0x07 | all; 9990 from 0x12 |
| HR 105, HR 169 | HR 83 starts at HR 105, HR 202 at HR 169 | – | 0x14 |
| HR 110 bits 5 and 6 | can't both be set | all | 0x0D |
| HR 179 bits 11 and 13 | can't both be set | all | 0x0D |
| HR 226 bits 0 and 1 | can't both be set | – | all |

HR 213-216 and 220-223 limit each other as in write-order, and aren't there on the 6000XP 0x0A-0x0C. HR 164 starts at HR 125 except on 6000XP 0x0A and 0x0B build com_2.

⚠️ HR 101, 102 and 168 also take some values far above the limit, because the check overflows 16 bits ([Q52](31-factory-quirks.md)).

## Run state

| model | IR 0 | effect |
|---|---|---|
| 18kPV, XR 60, GridBOSS | any but 0 and 1 (standby, fault) | HR 0, 1, 112 and 113 are refused, and so is a write that sets HR 110 bit 0 or 15 |
| 18kPV, XR 60 | 4, 12, 16, 17, 20, 25 | HR 98 takes 0-1; it is refused in every other state |
| 12000XP, 6000XP | 2 (firmware update) | HR 0, 1, 90, 91 and 111 are refused |
| 12000XP, 6000XP | a save of the settings is pending | every write gets exception 6. That is "busy", not a wrong value: send it again |

This is the same on all versions.

## Corrections to earlier docs

- [write-order](wiring/ARM-UART5-dongle/write-order.md) and the register data gave 229.9 and 230.1 V as fixed ends of the 18kPV's grid voltage limits. They hold only with HR 1 bit 3 clear, so **not on a US unit**.
- write-order called the 18kPV's HR 221 and 223, and the XR 60's HR 221, one-sided. HR 220 and 222 check back. It also let HR 118 start at 40.0 V instead of at HR 100.
- [docs/67](67-firmware-family-rating-codes.md) said that the 12000XP takes the same HR 101 and 102 at every rating. That is right up to App 0x06 and wrong from 0x07.
- The register pages said "Refused unless" for registers that are stored at any time and only have no effect: HR 229, and on the newer 18kPV HR 238-240, 248-251, 269-274 and 370-375.
- They also said that the GridBOSS's HR 2032 can't be written.

## What this doesn't show

- A rule that needs live values from the DSP, BMS or a second inverter would be missed. The DSP may also limit a value that the App has accepted.
- A register needing two unusual conditions at once is only found if the search reached one of them. On versions not searched in full, a rule that exists only there could be missed.
- Function 0x10 wasn't run here.

## For a client

1. On an 18kPV or XR 60, read HR 1 bit 3 and HR 205 before offering a grid voltage limit.
2. Offer the current limits of the 12000XP by rating, not 0-250 A.
3. Write HR 0, 1, 112 and 113 in standby.
4. On exception 6, retry. On exception 3, read the settings named above.
