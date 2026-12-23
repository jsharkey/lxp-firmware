# HR 194-198 — generator charge settings

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 194 | GenChgStartVolt | Generator charge start voltage | Generator charging starts below this battery voltage, when it goes by voltage. **GridBOSS:** Must stay below HR 195. | HMI trace |
| HR 195 | GenChgEndVolt | Generator charge end voltage | Generator charging stops at or above this battery voltage, when it goes by voltage. **12000XP:** The stop also waits for the DSP to confirm, so charging can run past it. **GridBOSS:** Must stay above HR 194. | HMI trace |
| HR 196 | GenChgStartSOC | Generator charge start SOC | Generator charging starts below this SOC, when it goes by SOC. **GridBOSS:** Must stay below HR 197. | HMI trace |
| HR 197 | GenChgEndSOC | Generator charge end SOC | Generator charging stops at or above this SOC, when it goes by SOC. **12000XP:** The stop also waits for the DSP to confirm, so charging can run past it. **GridBOSS:** Must stay above HR 196. | HMI trace |
| HR 198 | MaxGenChgBatCurr | Generator charge current | The most battery current while charging from the generator. **12000XP:** The 250 A is worked out as it runs. **18kPV:** The manual's 250 A is its highest charge current (v2.7.6 p.2), not a range for this setting. **XR 60:** Does nothing on the grid. **GridBOSS:** Sent to the inverters. | HMI trace |

## Behavior

- **Same units on every model:** 0.1 V, whole % and whole A.
- **HR 120 bit 7 picks the pair in use on the 12000XP and 6000XP:** 0 = by voltage (HR 194/195), 1 = by SOC (HR 196/197). See
  [HR 120](HR120-SysEnable.md). **On the 18kPV it is HR 179 bit 9, the other way round:** 0 = by SOC, 1 = by voltage
  ([trace](HR120-SysEnable.md#generator-charge-type-on-the-18kpv)).
- **Generator charging starts below the start value and stops at or above the end value.** On the 12000XP the stop also
  needs the DSP to confirm, so charging can run past the end value ([gate](#the-generator-charge-startstop-gate-t16)).
- **Ranges and defaults differ per model.** HR 194 starts at 38.4 V on the 12000XP and 6000XP and at 40.0 V on the 18kPV. Its top follows
  HR 195 on all of them, and is 57.0 V at most.
- **Start and end limit each other:** HR 197 stays above HR 196 on the 18kPV, and HR 194 and HR 196 are capped by the end value on
  the 6000XP and in the 12000XP's HMI editors.
- **Cool-down is traced on the 18kPV** ([HR 237](HR224_255-beyond-spec.md#generator-cool-down)), as is its start/stop evaluator
  `sub_080130dc`. The dry-contact warm-up isn't traced on any model.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 194 | GenChgStartVolt | V | 0.1 | 1 | yes | very high | HMI 384-570; manual 384-570; Modbus 384-570; follows HR 195 (464) |
| HR 195 | GenChgEndVolt | V | 0.1 | 1 | yes | very high | HMI 480-590; manual 480-590; Modbus 480-590; follows HR 194 (480) |
| HR 196 | GenChgStartSOC | % | 1 | 0 | yes | very high | manual 0-90; Modbus 1-90; follows HR 197 (20) |
| HR 197 | GenChgEndSOC | % | 1 | 0 | yes | very high | HMI 20-100; manual 20-100; Modbus 20-100; follows HR 196 (100) |
| HR 198 | MaxGenChgBatCurr | A | 1 | 0 | yes | very high | manual 0-250; Modbus 1-250 (30) |

### Where each register lives

All are on Settings › Charge p3/4.

| reg | served from | shown as | HMI editor limits |
|---|---|---|---|
| HR 194 | u16 `0x2000c908` raw (settings `+0xac`) | `Gen Charge Start Bat Volt:`, 0.1 V, only with `Use Vol` | 38.4 V to min(end V, 57.0 V) |
| HR 195 | u16 `0x2000c90a` raw (`+0xae`) | `Gen Charge End Bat Volt:`, 0.1 V, only with `Use Vol` | max(start V, 48.0 V) to 59.0 V |
| HR 196 | byte `0x2000c90c` (`+0xb0`) | `Gen Charge Start Bat SOC :`, %, only with `Use SOC` (default) | up to min(end SOC, 90) |
| HR 197 | byte `0x2000c90d` (`+0xb1`) | `Gen Charge End Bat SOC :`, %, only with `Use SOC` | max(start SOC, 20) to 100 |
| HR 198 | u16 `0x2000c90e` ÷ 10 (stored in 0.1 A) | `Gen Charge Bat Current:`, whole A, in both modes | up to the runtime limit `0x2000d0fc` (2500 = 250 A after the HMI-harness boot) |

The same page's `Max. Gen Input Power` is **HR 177** (`0x2000c905`, [HR176_180](HR176_180-power-caps-fans-FunctionEn2.md#12000xp)). Also on
p3/p4 but not mapped here: `Generator Boost Enable`, `Gen Quick Charge Start` and `Gen Cool Time` (07-series additions,
[docs/11](../../11-12000xp-revisions.md)) and `Gen Charge Time` P1/P2 (p4).

### Writes and side-effects

| reg | Modbus write accepts | note |
|---|---|---|
| HR 194 | 384 up to HR 195, 570 at most | with the defaults (HR 195 = 480) it stops at 480, and with HR 195 = 590 at 570, as on the HMI (`tools/hr_write_order.py --model 12k seq 195=590 194 370 600`) |
| HR 195 | 480-590 | |
| HR 196 | 1-90 | 0 is refused |
| HR 197 | 20-100 | |
| HR 198 | 1-250 | 0 is refused. Values of 6555-6803 are accepted too: the ×10 overflows 16 bits, so 6555 is stored as 14 (1.4 A). Don't write them |

- **Persisted** to config flash and pushed to the DSP in the config snapshot over USART3
  ([`docs/08`](../../08-arm-dsp-config-protocol.md)). That is the DSP's copy for its own limiting; the start/stop decision is
  the ARM's ([gate](#the-generator-charge-startstop-gate-t16)).
- **Related:** [`IR077-ACInputType`](IR077-ACInputType.md) and [`HR146-LineMode`](HR146-LineMode.md) (GEN mode).

### Why these ratings

Every row has the HMI field, the 12000XP manual p.57 (Fig 14.24) with the same label, the Monitor Center chapter p.69, and the
Modbus PDF p.26.

| field | basis |
|---|---|
| HR 194 | **very high:** name and unit (HMI 0.1 V, 1 dp; manual V, default 46.4 V). **Range high:** the HMI editor and the manual agree on 38.4-57 V. The Modbus PDF's 52.0 V maximum is a range difference only |
| HR 195 | **very high:** name, unit and range (48-59 V in all three). The manual's default cell is a copy error: it shows the start-voltage range, "38.4V – 57V" |
| HR 196 | **very high:** name, unit and range (manual 0-90 %, default 20 %) |
| HR 197 | **very high:** name, unit and range (manual 20-100 %, default 100 %) |
| HR 198 | **very high:** name and unit (HMI whole A; manual A, default 30 A). **Range high:** HMI and manual 0-250 A; the Modbus PDF's 60 A is a range difference only |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 194 199 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 194 | GenChgStartVolt | V | 0.1 | 1 | yes | very high | manual 400-570; Modbus 400-570; follows HR 195 (400) |
| HR 195 | GenChgEndVolt | V | 0.1 | 1 | yes | very high | manual 420-590; Modbus 420-590; follows HR 194 (560) |
| HR 196 | GenChgStartSOC | % | 1 | 0 | yes | very high | manual 0-100; Modbus 0-99; follows HR 197 (10) |
| HR 197 | GenChgEndSOC | % | 1 | 0 | yes | very high | manual 0-100; Modbus 1-100; follows HR 196 (100) |
| HR 198 | MaxGenChgBatCurr | A | 1 | 0 | yes | very high | manual 0-250; Modbus 0-4000 (60) |

### Where each register lives (18kPV)

All are on the LCD's generator page (p50 editable, p51 shown). Each VP equals the register (same-RAM proof).

| reg | served from | VP | shown as | writes accept |
|---|---|---|---|---|
| HR 194 | u16 `0x20008a16` | `5130` | `Charge start Volt(V)`, u16 2.1 | 400-540 |
| HR 195 | u16 `0x20008a18` | `5140` | `Charge end Volt(V)`, u16 2.1 | 420-590 |
| HR 196 | byte `0x20008a1c` | `5141` high byte | `Charge start SOC(%)`, u8 3.0 | 0-99 |
| HR 197 | byte `0x20008a1d` | `5141` low byte | `Charge end SOC(%)`, u8 3.0 | above HR 196 (11-100 with start = 10) |
| HR 198 | u16 `0x20008a0a` | `5171` | `Charge current limit(A)`, u16 4.0 | 0-4000 |

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 194-198 | **very high:** the LCD, the 18kPV manual and the Modbus PDF agree on meaning and unit. The manual's generator-page figure (p.49) shows the same five labels with the same units. Its text says the generator starts below the start Volt/SOC and stops at the end Volt/SOC, with the current limit as the maximum generator charge current (p.49; also p.28). It gives no ranges or defaults |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 194 | GenChgStartVolt | V | 0.1 | 1 | yes | very high | manual 384-520; Modbus 384-570; follows HR 195 (464) |
| HR 195 | GenChgEndVolt | V | 0.1 | 1 | yes | very high | manual 480-590; Modbus 480-590; follows HR 194 (480) |
| HR 196 | GenChgStartSOC | % | 1 | 0 | yes | very high | manual 1-90; Modbus 1-90; follows HR 197 (20) |
| HR 197 | GenChgEndSOC | % | 1 | 0 | yes | very high | manual 20-100; Modbus 20-100; follows HR 196 (100) |
| HR 198 | MaxGenChgBatCurr | A | 1 | 0 | yes | very high | manual 0-110; Modbus 1-110 (30) |

### Where each register lives (6000XP)

| reg | served from | shown as | 6000XP manual | writes accept (`tools/write6k.py`) |
|---|---|---|---|---|
| HR 194 | u16 `0x20006458` raw | setting 25, first value, by voltage | p.47 setting 25: 38.4-52 V; p.23-24 | 38.4 V up to HR 195 |
| HR 195 | u16 `0x2000645a` raw | setting 25, second value, by voltage | p.47 setting 25: 48-59 V; p.23-24 | 48.0-59.0 V |
| HR 196 | byte `0x2000645c` raw | setting 25, first value, by SOC | p.47 setting 25: 1-90 % | 1 % up to HR 197 (90 % with the defaults) |
| HR 197 | byte `0x2000645d` raw | setting 25, second value, by SOC | p.47 setting 25: 20-100 % | 20-100 % |
| HR 198 | u16 `0x2000645e` ÷ 10 | setting 06, third view `Igc nnA` (digits `19c`) | p.41 setting 6 `Ic`: 0-110 A, default 30 A | 1-110 A (0 is refused) |

**LCD trace** (`tools/seg6k.py`, seeded register RAM → what the panel shows; setting 25's values are in area 3 (battery) of the
manual's p.37 LCD areas):

| reg | seeded | shows |
|---|---|---|
| HR 194 | 401 | `40.1` (= register × 0.1 V) |
| HR 195 | 567 | `56.7` (= register × 0.1 V) |
| HR 196, HR 197 | 1/2/37/86 | 1/2/37/86 |
| HR 198 | 456/5678/271 | 45/567/27 A (= register × 1) |

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 194-198 | **very high:** LCD trace + 6000XP manual (table above) + Modbus PDF |

- **HR 194:** the firmware accepts more than the manual's top of 52 V.
- **HR 198:** the write limit matches the current manual's 110 A. The older manual's web setting
  `Generator Charge Battery Current(A)` (v1.6.3 p.30, also v1.1.7-v1.6.0) gives 0-60 A.

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 194 | GenChgStartVolt | V | 0.1 | 1 | no | medium | Modbus 750-1130; follows HR 195 (750) |
| HR 195 | GenChgEndVolt | V | 0.1 | 1 | no | medium | Modbus 800-1180; follows HR 194 (1050) |
| HR 196 | GenChgStartSOC | % | 1 | 0 | no | medium | Modbus 0-99; follows HR 197 (10) |
| HR 197 | GenChgEndSOC | % | 1 | 0 | no | medium | Modbus 1-100; follows HR 196 (100) |
| HR 198 | MaxGenChgBatCurr | A | 1 | 0 | no | medium | Modbus 0-2240 (60) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 194 | `0x2000d69a` u16 |
| HR 195 | `0x2000d69c` u16 |
| HR 196 | `0x2000d6a0` u8 |
| HR 197 | `0x2000d6a1` u8 |
| HR 198 | `0x2000d68e` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 194, HR 195 | **medium:** the generator-charge code compares it with the battery voltage, IR 107 |
| HR 196, HR 197 | **medium:** the generator-charge code compares it with SOC |
| HR 198 | **medium:** black-box on the ARM (`tools/xr60_trace.py armonly`): with the generator as the source, the charge power sent to the DSP is this many amps × battery voltage (60 at 90.0 V = 30 % of 18.0 kW). It does nothing on grid |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis, plus readings from other owners' units where a basis says so ([live-report rule](provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)). Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 194 | GenChgStartVolt | V | 0.1 | 1 | no | high | Modbus 400-570 |
| HR 195 | GenChgEndVolt | V | 0.1 | 1 | no | high | Modbus 420-590 |
| HR 196 | GenChgStartSOC | % | 1 | 0 | no | high | Modbus 0-95 |
| HR 197 | GenChgEndSOC | % | 1 | 0 | no | high | Modbus 5-100 |
| HR 198 | MaxGenChgBatCurr | A | 1 | 0 | no | high | manual 0-250; Modbus 0-4000 |

- **HR 194-197 start and stop the generator**, in `0x080335D4`: start at or below the start value, stop at or above the end value. HR 224 bit 0 turns this on, and HR 179 bit 9 picks voltage (194, 195) or SOC (196, 197).
- **HR 198 is passed on, not used.** `0x0802FE2C` sends it to the inverters over CAN as it is stored.
- **No default is given:** the emulated start leaves them 0, and we haven't traced where a real unit gets its values.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 194-197 | **high:** the generator control was run in emulation, and GridBOSS manual v2.0.8 §10.1 (its Monitor Center chapter) has `Charge Start/End Volt` 40-59 V and `Charge Start/End SOC` |
| HR 198 | **high:** traced to the CAN frame, and §10.1 has `Batt Charge Current Limit(Adc)` 0-250. The scale is from a live unit: its owner changed the limit from 60 to 40 on the site, and the raw register followed ([live-report rule](provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12); a second-hand quote, firmware not stated). The firmware accepts up to 4000 |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 194 GenChgStartVolt | Modbus PDF p.26 | `GenChgStartVolt` | battery voltage that starts generator charging, used when generator charge is by voltage; 0.1 V, 38.4-52.0 V |
|  | 12000XP HMI | `Gen Charge Start Bat Volt:` Settings › Charge p3/4 (Use Vol) | editable, 0.1 V |
|  | 12000XP manual p.57 (Fig 14.24) | `Gen Charge Start Bat Volt` | 46.4 V in the figure |
|  | 18kPV LCD | `Charge start Volt(V)` generator page (p50; shown p51) | editable, 0.1 V |
|  | 18kPV manual p.49 (also p.28); LCD Menu Map p.10, p.17 | `Charge start Volt(V)`; `Charge Start Volt(V)/SOC(%)` | the generator starts charging when the battery falls below it |
|  | 6000XP LCD | setting 25, first value (voltage mode) | 0.1 V |
|  | 6000XP manual p.47 | setting 25 | generator charge start voltage, 38.4-52 V |
|  | Lux SNA-US 6000 manual p.14 | `Charge Start Volt(V)` | web setting |
|  | Monitor Center Overview p.24, p.38, p.39; 18kPV manual v2.4.2 p.45, p.51 | `Charge Starts Volt(V)/SOC(%)` / `Charge Start Volt(V)` | with generator auto-start, the dry contact starts the generator below this voltage (after a 2-minute warm-up) |
|  | Monitor Center: 12000XP manual §16.3 p.69; 6000XP manual v1.1.7 p.19, p.23, v1.6.3 p.25, p.30 | `Generator Charge Start Battery Voltage(V)` | starts the generator (via dry contacts) below this voltage; 38.4-57 V |
| HR 195 GenChgEndVolt | Modbus PDF p.26 | `GenChgEndVolt` | battery voltage that ends generator charging; 0.1 V, 48.0-59.0 V |
|  | 12000XP HMI | `Gen Charge End Bat Volt:` Settings › Charge p3/4 (Use Vol) | editable, 0.1 V |
|  | 12000XP manual p.57 (Fig 14.24) | `Gen Charge End Bat Volt` | figure value garbled |
|  | 18kPV LCD | `Charge end Volt(V)` generator page (p50) | editable, 0.1 V |
|  | 18kPV manual p.49 (also p.28); LCD Menu Map p.10, p.17 | `Charge end Volt(V)`; `Charge End Volt(V)/SOC(%)` | generator charging stops once the battery reaches it |
|  | 6000XP LCD | setting 25, second value (voltage mode) | 0.1 V |
|  | 6000XP manual p.47 | setting 25 | generator charge end voltage, 48-59 V |
|  | Lux SNA-US 6000 manual p.14 | `Charge End Volt(V)` | web setting |
|  | Monitor Center Overview p.24, p.38, p.39; 18kPV manual v2.4.2 p.45, p.51 | `Charge End Volt(V)/SOC(%)` / `Charge End Volt(V)` | with auto-start, the dry contact stops the generator above this voltage, after a cool-down |
|  | Monitor Center: 12000XP manual §16.3 p.69; 6000XP manual v1.1.7 p.19, p.23, v1.6.3 p.25, p.30 | `Generator Charge End Battery Voltage(V)` | stops the generator above this voltage; 48-59 V |
| HR 196 GenChgStartSOC | Modbus PDF p.26 | `GenChgStartSOC` | SOC that starts generator charging, used when generator charge is by SOC; %, 0-90 |
|  | 12000XP HMI | `Gen Charge Start Bat SOC :` Settings › Charge p3/4 (Use SOC) | editable, integer % |
|  | 12000XP manual p.57 (Fig 14.24) | `Gen Charge Start Bat SOC` | 20 % in the figure |
|  | 18kPV LCD | `Charge start SOC(%)` generator page (p50) | editable, integer % |
|  | 18kPV manual p.49 (also p.28); LCD Menu Map p.10, p.17 | `Charge start SOC(%)`; `Charge Start Volt(V)/SOC(%)` | the generator starts charging below it |
|  | 6000XP LCD | setting 25, first value (SOC mode) | integer % |
|  | 6000XP manual p.47 | setting 25 | generator charge start SOC, 1-90 % |
|  | Lux SNA-US 6000 manual p.14 | `Charge Start SOC(%)` | web setting |
|  | Monitor Center Overview p.24, p.38, p.39; 18kPV manual v2.4.2 p.45, p.51 | `Charge Starts Volt(V)/SOC(%)` / `Charge Start SOC(%)` | with auto-start, the dry contact starts the generator below this SOC |
|  | Monitor Center: 12000XP manual §16.3 p.69; 6000XP manual v1.1.7 p.19, p.23, v1.6.3 p.25, p.30 | `Generator Charge Start Battery SOC(%)` | starts the generator below this SOC; 0-90 % |
| HR 197 GenChgEndSOC | Modbus PDF p.26 | `GenChgEndSOC` | SOC that ends generator charging; %, 20-100 |
|  | 12000XP HMI | `Gen Charge End Bat SOC :` Settings › Charge p3/4 (Use SOC) | editable, integer % |
|  | 12000XP manual p.57 (Fig 14.24) | `Gen Charge End Bat SOC` | 100 % in the figure |
|  | 18kPV LCD | `Charge end SOC(%)` generator page (p50) | editable, integer % |
|  | 18kPV manual p.49 (also p.28); LCD Menu Map p.10, p.17 | `Charge end SOC(%)`; `Charge End Volt(V)/SOC(%)` | generator charging stops at it |
|  | 6000XP LCD | setting 25, second value (SOC mode) | integer % |
|  | 6000XP manual p.47 | setting 25 | generator charge end SOC, 20-100 % |
|  | Lux SNA-US 6000 manual p.14 | `Charge End SOC(%)` | web setting |
|  | Monitor Center Overview p.24, p.38, p.39; 18kPV manual v2.4.2 p.45, p.51 | `Charge End Volt(V)/SOC(%)` / `Charge End SOC(%)` | with auto-start, the dry contact stops the generator above this SOC, after a cool-down |
|  | Monitor Center: 12000XP manual §16.3 p.69; 6000XP manual v1.1.7 p.19, p.23, v1.6.3 p.25, p.30 | `Generator Charge End Battery SOC(%)` | stops the generator above this SOC; 20-100 % |
| HR 198 MaxGenChgBatCurr | Modbus PDF p.26 | `MaxGenChgBatCurr` | charge current from the generator, A, 0-60 |
|  | 12000XP HMI | `Gen Charge Bat Current:` Settings › Charge p3/4 | editable, whole amps |
|  | 12000XP manual p.57 (Fig 14.24) | `Gen Charge Bat Current` | 30 A in the figure; 0-250 A |
|  | 18kPV LCD | `Charge current limit(A)` generator page (p50) | editable, whole amps |
|  | 18kPV manual p.49 | `Charge current limit(A)` | maximum generator charge current |
|  | 6000XP LCD | setting 06, third view `Igc nnA` | whole amps |
|  | 6000XP manual p.41 | setting 6 `Ic` | generator charge current 0-110 A, default 30 A |
|  | Monitor Center Overview p.24, p.38, p.39; 18kPV manual v2.4.2 p.45, p.51 | `Batt Charge Current Limitation(Adc)` / `Batt Charge Current Limit(Adc)` | limit on battery charge current from the generator |
|  | Monitor Center: 12000XP manual §16.3 p.69; 6000XP manual v1.1.7 p.19, p.23, v1.6.3 p.25, p.30 | `Generator Charge Battery Current(A)` | generator charging current; 0-250 A (12000XP), 0-60 A (6000XP) |

| field | our description vs the Monitor Center |
|---|---|
| HR 194 GenChgStartVolt | adds: the per-model range and the HR 120 bit 7 selector; the dry-contact start and warm-up are not traced |
| HR 195 GenChgEndVolt | adds: the DSP-confirmed stop and the per-model range; the dry-contact stop and cool-down are not traced |
| HR 196 GenChgStartSOC | adds: the per-model range, the HR 197 ordering, and that a 0 write is refused on the 12000XP |
| HR 197 GenChgEndSOC | adds: the DSP-confirmed stop and the per-model range |
| HR 198 MaxGenChgBatCurr | adds: the per-model range (the Overview gives none; the 6000XP chapter's 0-60 A is narrower than its 110 A writes) |

### The generator-charge start/stop gate (T16)

The start/stop decision is **ARM-evaluated** (not left to the DSP): the factory
evaluator `sub_08035050` latches a "charge from generator now" verdict with a
**voltage hysteresis in the charge direction** — start when the battery is low, stop
when it is high — the mirror of the discharge gate ([`HR064-089`](../ARM-UART5-dongle/)
discharge, T15). Reverse-engineered on the canonical 07 image
(`ceaa-07xx_vE_260214.bin`) as the self-contained block `0x08035086 … 0x080350dc`,
verdict byte `0x2000dbc0`:

```
v = (uint16 safety-bank battery voltage @+0x0a) / 10      # signed divide
if (!active) active = (v <  start_v)                       # start charging when LOW
else         active = !(v >= end_v && stop_ok)             # stop only when HIGH *and* confirmed
```

- `start_v` = **HR 194** GenChgStartVolt, settings `+0xac` (0.1 V).
- `end_v`   = **HR 195** GenChgEndVolt, settings `+0xae` (0.1 V).
- The battery voltage is the safety/DSP telemetry bank word at `bank+0x0a` (0.1 V),
  zero-extended then **signed-divided by 10** before the signed compare — reproduce
  that exact divide, not a float.
- **`stop_ok`** gates the turn-OFF: the generator keeps charging past `end_v` until
  the system confirms it is safe to drop it — two DSP/safety-bank status bits,
  `bank+0xb6` **bit 11** AND `bank+0xbc` **bit 15**. Without the confirmation the
  gate stays latched ON even above `end_v`.
- **Mode select:** HR 120 **bit 7** GenChargeType (settings `+0x33` bit 7). `0` = by
  voltage (this gate, verdict `0x2000dbc0`); `1` = by SOC (the SOC sibling below,
  verdict `0x2000dbc1`). In SOC mode the evaluator force-clears the voltage verdict;
  in voltage mode the SOC verdict is left untouched.

### The SOC sibling (GenChargeType = 1)

Structurally identical, on the battery **SOC byte** instead of voltage — factory
block `0x08035198 … 0x080351de`, verdict byte `0x2000dbc1`:

```
soc = battery SOC byte @ 0x2000d7b0                       # relayed struct, %
if (!active) active = (soc <  start_soc)                   # start charging when LOW
else         active = !(soc >= end_soc && stop_ok)         # stop only when HIGH *and* confirmed
```

- `start_soc` = **HR 196** GenChgStartSOC, settings `+0xb0` (low byte of the `+0xb0`
  halfword); `end_soc` = **HR 197** GenChgEndSOC, settings `+0xb1` (high byte).
- The SOC is read as a **1-byte** value and compared **unsigned** (`blo`/`bhs`).
- The turn-OFF uses the **same** `stop_ok` DSP confirmation as the voltage gate
  (`bank+0xb6` bit 11 AND `bank+0xbc` bit 15).

Settings provenance pinned dynamically (ModbusDsp boot + dongle writes): HR 194 →
`+0xac`, HR 195 → `+0xae`, HR 196 → `+0xb0`, HR 197 → `+0xb1` (the two SOC bytes share
the `+0xb0` halfword). The same thresholds are *also* pushed to the DSP config
(block 6, see Test coverage) — that is the DSP's copy for its own limiting, distinct
from this ARM start/stop latch.

Our firmware reimplements both decisions as pure, host-testable functions in
[`src/sched/gen_charge.c`](../../../src/sched/gen_charge.c)
([`inv/gen_charge.h`](../../../include/inv/gen_charge.h)):
`inv_gen_charge_volt_gate()`, `inv_gen_charge_soc_gate()`, and
`inv_gen_charge_permit()` which selects between them on HR 120 bit 7. The caller holds
the latch and supplies the bank voltage / SOC, the thresholds and the `stop_ok`
confirmation.

### Two output request flags (the combine tail)

`sub_08035050` evaluates **two** gate families and folds each into a distinct output
flag (dynamically verified by driving the combine tail `0x08035232…0x080352ca`):

| output flag | set when | gate family |
|---|---|---|
| `0x2000d9ca` **bit 3** | `dbc0 \| dbc1 \| (settings+0xd bit15) \| (d9ca bit2)` | **primary** gates (voltage and SOC, confirmed stop) |
| `0x2000da3a` **bit 13** | `dbbe \| dbbf \| (settings+0xd bit15) \| (d9ca bit2)` | **shadow** gates |

The **shadow** gates (`0x2000dbbe` voltage `0x080350dc…`, `0x2000dbbf` SOC
`0x080351de…`) run the same hysteresis but with a **widened start band** — start also
when `v + 0x1e < end_v` (SOC: `soc + 2 < end_soc`) **if** `bank+0xbc` **bit 31** is set
— and a **plain stop** (`v >= end_v`, no `stop_ok` confirm). So `da3a` bit 13 is a
second, more eager request than the `d9ca` bit 3 primary.

**`0x2000d9ca` bit 3 is the generator-charge-active flag.** `sub_08035050` is its *only* functional writer (the other three
d9ca writers touch bits 1/2 or bulk-reset). So the AC-transfer enable in [`docs/18`](../../18-power-path-relays.md) (its
"ARM-local enable d9ca bit 3 provenance" question, T14) asserts because the generator is charging.

**What `da3a` bit 13 is.** `0x2000da3a` is the **generator-charge
status/command word**: its bits are assembled across `sub_08035050` (bit 3 → `d9ca`
bit 3 primary; bit 13 shadow) and `sub_08035474` (bits 4 and 6, `orr #0x10`/`#0x40`),
and the word is **mirrored to the Modbus input registers** — [`docs/25`](../../25-modbus-register-spaces.md)
traces `da3a` bit 4 → telemetry → **IR 126 bit 8**. So the shadow gate's `da3a`
bit 13 is a *reported* "secondary (more-eager) gen-charge request" status bit exposed
to the monitoring portal, **not** a quick-start timer. (The 07-series quick-start /
warm-up / cool-down **timers** are separate — their menu strings and settings-menu
slots are pinned in [`docs/11`](../../11-12000xp-revisions.md) §"Located: the
generator-timer strings".)

**Our shadow gate (T16)** is pure and oracle-pinned: `inv_gen_charge_volt_shadow()` / `inv_gen_charge_soc_shadow()`
(verdicts `0x2000dbbe`/`0x2000dbbf`), start = `(v < start_v) || (wide && v+30 < end_v)`,
plain stop `!(v >= end_v)`, where `wide` = `bank+0xbc` bit 31. A verified property: with
the **default** gen thresholds (start 464 / end 480, i.e. end < start+30) the widened
band collapses inside the normal start, so `wide` is **inert** — it only adds a start
region when `end_v > start_v + 30`.

**Not traced:** which Modbus **IR bit** `da3a` bit 13 lands on (it is in the `da3a`→telemetry mirror, like bit 4 → IR 126
bit 8), and the exact trigger for `bank+0xbc` bit 31 from the DSP.

### Trace evidence (12000XP)

- **Modbus end:** `sub_0801d48c` HR 194/195 → `0x2000c908/90a` (u16 raw), HR 196/197 → bytes `0x2000c90c/90d`, HR 198 → `0x2000c90e` **÷ 10** (`sdiv #10`; probe `0x1234 → 0x01d2`).
- **HMI end:** editors `sub_08009120` / `sub_08009168` (volt start/end, 1 dp, cross-bounded), `sub_080091ac` / `sub_080091ec` (SOC start/end), `sub_08009d18` (current, divisor 10, dynamic max from `0x2000d0e4+0x18` = `0x2000d0fc`, read as 2500 after the HMI-harness boot).
- **Render checks** (Settings › Charge p3/4, keys `PA11,PC9,PA11,PA8,PA8,PA11,PA8,PA8`): seeded `c908=437, c90a=562, c90c=23, c90d=87, c90e=345, c905=12345` with HR 120 = `0x10` → `Use Vol`, `34A`, `43.7V`, `56.2V`, `Max. Gen Input Power: 12345W`; with HR 120 = `0x90` → `Use SOC`, `34A`, `23%`, `87%`.

### Names and terminology

- **HR 198:** the Modbus PDF's `MaxGenChgBatCurr`, the 12000XP's `Gen Charge Bat Current` and the 18kPV's
  `Charge current limit(A)` (generator section) are the same setting.
- **HR 177 boot value:** the stored default-boot screen crawl shows `Max. Gen Input Power: 0W`, while the boot register read
  gives 15000, the 12000XP manual's default. The HMI clamps the value to the runtime limit `0x2000d0f2`, which a later
  HMI-harness boot reads as 15000, so the 0 W crawl looks stale.

### Conflicts

- **12000XP HR 194 range:** the HMI editor and the manual allow up to 57.0 V, and so does a Modbus write once HR 195 is that high. The Modbus PDF stops at
  52.0 V. (We once gave 51.9 V as the write limit: T24 tried 520 only with HR 195 at its default, 48.0 V.)
- **12000XP HR 196 = 0:** the manual and the Modbus PDF give 0-90 %, but the Modbus write refuses 0 (T24).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Generator-charge start/stop gate (T16):** the voltage hysteresis above (HR 194
  start-V → settings `+0xac`, HR 195 end-V → `+0xae`; start when `v < start_v`, stop
  when `v >= end_v` **and** `stop_ok`) **and** its SOC sibling (HR 196 start-SOC →
  `+0xb0`, HR 197 end-SOC → `+0xb1`). The factory blocks `0x08035086…0x080350dc`
  (verdict `0x2000dbc0`) and `0x08035198…0x080351de` (verdict `0x2000dbc1`) are driven
  in isolation on the canonical 07 image and checked against the shared spec in
  [`test_gen_charge.py`](../../../tests/test_gen_charge.py) `test_factory_matches_spec`
  / `test_factory_soc_matches_spec` / `test_factory_stop_needs_confirm` (`VECTORS`,
  `SOC_VECTORS` + the `stop_ok` DSP-confirm bits in
  [`gen_charge_contract.py`](../../../tests/gen_charge_contract.py)). Our pure
  `inv_gen_charge_volt_gate()` / `inv_gen_charge_soc_gate()` / `inv_gen_charge_permit()`
  are held to the **same** vectors by the toolchain-free host test
  [`test_gen_charge.c`](../../../tests/test_gen_charge.c) (parity by contract). The
  **shadow** pair (`0x080350dc…`/`0x080351de…`, verdicts `0x2000dbbe`/`0x2000dbbf` →
  `da3a` bit 13) is covered the same way: `test_factory_shadow_matches_spec` +
  `test_factory_shadow_wide_inert_at_default_thresholds` (`SHADOW_V_VECTORS` /
  `SHADOW_S_VECTORS`) vs our `inv_gen_charge_volt_shadow()` /
  `inv_gen_charge_soc_shadow()`.
- **DSP config-push (T10/T25):** the generator-charge parameters are packed into the ARM→DSP config frame, **block 6**: HR 194 start-V → `0x1d` (BE16, 0.1 V, clamped < end-V), HR 195 end-V → `0x1f` (BE16, 0.1 V), HR 196 start-SOC → `0x21` (u8 %), HR 197 end-SOC → `0x22` (u8 %), HR 198 max-charge-curr → `0x23` (BE16, A→0.1 A). Differentially pinned (single-write, fresh captures) and reproduced byte-for-byte by our firmware, verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH` in [`dsppush_contract.py`](../../../tests/dsppush_contract.py)); see the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md) and [block-03_06](../ARM-USART3-DSP/block-03_06-gridcharge-slots.md).
- **Write validation (T24/T24b):** the whole-HR sweep
  ([`test_wrsem_sweep.py`](../../../tests/test_wrsem_sweep.py) /
  [`wrsem_expected.py`](../../../tests/wrsem_expected.py)) pinned the factory's enforced
  ranges — HR 194 `384-519` (rejects the spec's 520), 195 `480-590`, 196 `1-90`
  (rejects 0), 197 `20-100`, 198 `≥1` one-sided (rejects 0, accepts above the spec's
  60); ours replicates them (host boundaries in
  [`test_settings_validate.c`](../../../tests/test_settings_validate.c)).

## History

- 2026-11-08: the shadow gates were reimplemented in our firmware (T16).
- 2026-12: the GridBOSS section was added.
- 2026-12, GridBOSS: HR 198's unit went from medium to high on an owner's before-and-after reading.
