# Generator

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP HR 177, 198, 237, 256-259; 18kPV IR 121-126, 195-196, HR 177, 194-198, 237, 256-259; 6000XP IR 195-196, HR 177, 194-198, 237, 256-259; XR 60 IR 123, HR 177, 194-198, 237, 256-259.

**Also on this subject:**

- [bms](bms.md): IR 105 b2-15 Generator and fan flags
- [function-switches](function-switches.md): HR 110 b2 Micro-grid; HR 120 b7 Generator charge based on; HR 110 b7 Generator test run
- [function-switches-2](function-switches-2.md): HR 179 b8 Generator boost, enable; HR 226 b15 Generator quick charge, start
- [gridboss-energy](gridboss-energy.md): IR 50 Generator energy today; IR 84 Generator energy lifetime
- [gridboss-status](gridboss-status.md): IR 130 Generator frequency
- [gridboss-voltages-powers](gridboss-voltages-powers.md): IR 3 Generator voltage

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 121 | GenVolt | all | Generator voltage | Voltage at the generator port. **12000XP:** The same word as IR 13: the generator input shares the S-phase sense. **18kPV:** From App 0x21, with the generator as AC input and HR 110 bit 2 on: the grid input's value. **6000XP:** The same RAM as IR 13. Which leg or line it is isn't traced. | HMI trace |
| IR 122 | GenFreq | all | Generator frequency | Frequency at the generator port. **18kPV:** From App 0x21, with the generator as AC input and HR 110 bit 2 on: the grid input's value. | HMI trace |
| IR 123 | UptimeSeconds | 12000XP, 6000XP | Uptime counter | Free-running seconds counter that wraps at 65536. | firmware trace |
| IR 123 | GenPower | 18kPV, XR 60 | Generator power | Power at the GEN port. The port also carries AC-coupled PV, so it isn't always a generator's. **18kPV:** The generator's power on generator input, the AC-coupled power while AC couple is on. Which of the two it carries in mixed cases isn't proven. From App 0x1F only inbound power; outbound goes to IR 232. With a GridBOSS (DSP 0x1D and later): this unit's share of the GridBOSS's generator or AC-couple power, whatever HR 179 bits 11 and 13 say. **XR 60:** The power that the generator energy counters add up. | firmware trace |
| IR 124 | StatusBytes | 12000XP, 6000XP | Status bytes | Two unrelated status bytes, both only read in the code. Bits 8-15: Message number of this unit on the parallel link; Bits 0-7: Failed saves to the storage chip, 0 when all are saved: bit 0 settings, bit 1 energy counters, bits 3-5 other settings blocks. | firmware trace |
| IR 124 | Egen_day | 18kPV, XR 60 | Generator energy today | Today's energy at the GEN port, from the same power as GenPower. **18kPV:** Counted while a generator is the AC input or AC coupling is engaged, above 100 W. **XR 60:** Counted while the generator flag is set. | firmware trace |
| IR 125/126 | ArmFlags | 12000XP, 6000XP | ARM flag word | The App's own flags. First register: bit 8 remote stop contact, bit 12 quick charge running, bit 13 DSP link ready, bit 15 inside a generator charging window. Second: bit 3 firmware update running, bit 6 lithium battery full, bit 7 AC charge window, bit 8 AC First window. | firmware trace |
| IR 125/126 | Egen_all | 18kPV, XR 60 | Generator energy lifetime | Lifetime energy at the GEN port, counted as Egen_day. **18kPV:** Counted as IR 124. **XR 60:** Counted as IR 124. | firmware trace |
| IR 126 b8 | ACFirstActive | 12000XP, 6000XP | AC First window active | 1 while the inverter's clock is inside any AC First window (HR 152-157). It compares only the clock and the windows, so it doesn't say that the grid is carrying the loads. | firmware trace |
| IR 195 | GenVoltL1N | all | Generator L1 voltage | Generator voltage, L1 to neutral. Reads 0 under 10.0 V. **12000XP:** No screen shows it. **18kPV/XR 60:** Not served. | HMI trace |
| IR 196 | GenVoltL2N | all | Generator L2 voltage | Generator voltage, L2 to neutral. Reads 0 under 10.0 V. **12000XP:** No screen shows it. **18kPV/XR 60:** Not served. | HMI trace |

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 177 | GenRatePower | Generator input power, limit | The most power to take from the generator. The unit depends on the model. **12000XP:** Before ceaa-07xx a single unit accepts up to 18000 W, its default then. The screen goes in steps of 500 W, a write in 1 W. Setting HR 112 to a parallel type also sets this to 65534. EG4 Connect sends 0.1 kW steps, so its number is wrong here. The DSP also uses it to limit battery charging from the generator, from version 0x08. **18kPV:** Warning bit 10 comes on after 60 s at 500 W above it. The manual's range is the most that the generator input takes, 21.6 kW. App 0x0A-0x13 accept at most 255. The DSP uses it from version 0x0E at the latest. **6000XP:** The limit is worked out as it runs. EG4 Connect sends 0.1 kW steps, so its number is wrong here. **XR 60:** Sent to the DSP in place of HR 176 while the generator is the source. **GridBOSS:** Sent to the inverters. Only the low byte is kept, so 25.5 kW is the most. EG4 Connect sends whole watts, so its number is wrong here. | HMI trace |
| HR 194 | GenChgStartVolt | Generator charge start voltage | Generator charging starts below this battery voltage, when it goes by voltage. **12000XP:** Also closes the generator's start contact, in a generator window and without a good grid. **6000XP:** Also closes the generator's start contact, in a generator window and without a good grid. **GridBOSS:** Must stay below HR 195. | HMI trace |
| HR 195 | GenChgEndVolt | Generator charge end voltage | Generator charging stops at or above this battery voltage, when it goes by voltage. **12000XP:** The stop also waits for the DSP to confirm, so charging can run past it. Also ends the start contact, after 2 minutes of unloaded run. **6000XP:** Also ends the start contact, after 2 minutes of unloaded run. **GridBOSS:** Must stay above HR 194. | HMI trace |
| HR 196 | GenChgStartSOC | Generator charge start SOC | Generator charging starts below this SOC, when it goes by SOC. **12000XP:** Also closes the generator's start contact, in a generator window and without a good grid. **6000XP:** Also closes the generator's start contact, in a generator window and without a good grid. **GridBOSS:** Must stay below HR 197. | HMI trace |
| HR 197 | GenChgEndSOC | Generator charge end SOC | Generator charging stops at or above this SOC, when it goes by SOC. **12000XP:** The stop also waits for the DSP to confirm, so charging can run past it. Also ends the start contact, after 2 minutes of unloaded run. **6000XP:** Also ends the start contact, after 2 minutes of unloaded run. **GridBOSS:** Must stay above HR 196. | HMI trace |
| HR 198 | MaxGenChgBatCurr | Generator charge current | The most battery current while charging from the generator. **12000XP:** The 250 A is worked out as it runs. From App 0x07 the highest value follows the rating (HR 0 bits 5-7): 180 A at 7.5 kW, 230 A at 10 kW, 270 A at 14 kW, else 250 A. **18kPV:** The manual's 250 A is its highest charge current (v2.7.6 p.2), not a range for this setting. **XR 60:** Does nothing on the grid. **GridBOSS:** Sent to the inverters. | HMI trace |
| HR 237 | GenCoolTime | Generator cool-down time | How long to leave the generator's input alone after a run has ended. A fixed unloaded run of 2 minutes comes before it. **12000XP:** The screen goes to 99.9 min, but only one byte is stored. The DSP never uses it. Starts when the generator's start contact opens: for this time the inverter refuses the generator's input. The unloaded warm-up and cool-down runs, with the contact closed, are fixed at 2 minutes each. **18kPV:** Values under 4 act as 4 (0.4 min). Needs release FAAB-1818 or later. No screen shows it. **6000XP:** No screen shows it. The DSP never uses it. Starts when the generator's start contact opens: for this time the inverter refuses the generator's input. The unloaded warm-up and cool-down runs, with the contact closed, are fixed at 2 minutes each. **XR 60:** Values under 4 act as 4 (0.4 min). | HMI trace |
| HR 256 b0-7 | GenT1StartHour | Generator window 1 start, hour | The hour that generator run window 1 starts. **6000XP:** Setting 25 on the panel, as P1 and P2. **18kPV:** Not served. | firmware trace |
| HR 256 b8-15 | GenT1StartMinute | Generator window 1 start, minute | The minute that generator run window 1 starts. **6000XP:** Setting 25 on the panel, as P1 and P2. **18kPV:** Not served. | firmware trace |
| HR 257 b0-7 | GenT1EndHour | Generator window 1 end, hour | The hour that generator run window 1 ends. **6000XP:** Setting 25 on the panel, as P1 and P2. **18kPV:** Not served. | firmware trace |
| HR 257 b8-15 | GenT1EndMinute | Generator window 1 end, minute | The minute that generator run window 1 ends. **6000XP:** Setting 25 on the panel, as P1 and P2. **18kPV:** Not served. | firmware trace |
| HR 258 b0-7 | GenT2StartHour | Generator window 2 start, hour | The hour that generator run window 2 starts. **6000XP:** Setting 25 on the panel, as P1 and P2. **18kPV:** Not served. | firmware trace |
| HR 258 b8-15 | GenT2StartMinute | Generator window 2 start, minute | The minute that generator run window 2 starts. **6000XP:** Setting 25 on the panel, as P1 and P2. **18kPV:** Not served. | firmware trace |
| HR 259 b0-7 | GenT2EndHour | Generator window 2 end, hour | The hour that generator run window 2 ends. **6000XP:** Setting 25 on the panel, as P1 and P2. **18kPV:** Not served. | firmware trace |
| HR 259 b8-15 | GenT2EndMinute | Generator window 2 end, minute | The minute that generator run window 2 ends. **6000XP:** Setting 25 on the panel, as P1 and P2. **18kPV:** Not served. | firmware trace |

<!-- End of the generated part. -->

### IR 121-126 — generator telemetry

`models` says where a row applies; a register with two meanings has two rows ([rules](../provenance.md#registers-whose-meaning-differs)).

## Behavior

### IR 121-126 — generator telemetry

- ⚠️ **Not on a GridBOSS.** There, IR 122-125 are [fault and warning bits](gridboss-status.md), IR 126 is the selected source, and the generator's voltage and frequency are [IR 3](gridboss-voltages-powers.md) and IR 130.
- **Meaning by model:**

  | | 12000XP | 18kPV | 6000XP | XR 60 |
  |---|---|---|---|---|
  | IR 121, 122 | generator voltage, frequency | the same | the same | the same (unconfirmed) |
  | IR 123 | uptime, seconds | GEN-port power, 1 W | uptime, seconds | GEN-port power, 1 W |
  | IR 124 | two status bytes | energy today, 0.1 kWh | two status bytes | energy today, 0.1 kWh |
  | IR 125/126 | flag word `0x2000d890` | lifetime energy, u32 L/H, 0.1 kWh | flag word `0x200071a8` | lifetime energy, u32 L/H, 0.1 kWh |
- **Don't publish IR 123-126 as W or kWh on the 12000XP or the 6000XP.** The Modbus PDF's generator power and energy hold on the
  18kPV and the XR 60 only.
- **IR 126 bit 8 is *AC First window active*** on the 12000XP and 6000XP: the clock (HR 12-14) is inside an AC First window
  ([HR 152-157](ac-first.md), [trace](#ac-first-window-active-ir-126-bit-8)).
- **Generator power on the 12000XP** is IR 27 (`Ptouser`) while IR 77 bit 0 = 1, the word the overview prints in its generator
  branch.
- **IR 121 = IR 13** on the 12000XP and 6000XP: both are served from the same RAM.
- **The 18kPV's power and energy cover the whole GEN port,** AC-coupled PV as well as a generator.

### HR 194-198 — generator charge settings

- **Same units on every model:** 0.1 V, whole % and whole A.
- **HR 120 bit 7 picks the pair in use on the 12000XP and 6000XP:** 0 = by voltage (HR 194/195), 1 = by SOC (HR 196/197). See
  [HR 120](function-switches.md). **On the 18kPV it is HR 179 bit 9, the other way round:** 0 = by SOC, 1 = by voltage
  ([trace](function-switches.md#generator-charge-type-on-the-18kpv)).
- **Generator charging starts below the start value and stops at or above the end value.** On the 12000XP the stop also
  needs the DSP to confirm, so charging can run past the end value ([gate](#the-generator-charge-startstop-gate-t16)).
- **Ranges and defaults differ per model.** HR 194 starts at 38.4 V on the 12000XP and 6000XP and at 40.0 V on the 18kPV. Its top follows
  HR 195 on all of them, and is 57.0 V at most.
- **Start and end limit each other:** HR 197 stays above HR 196 on the 18kPV, and HR 194 and HR 196 are capped by the end value on
  the 6000XP and in the 12000XP's HMI editors.
- **Cool-down is traced on the 18kPV** ([HR 237](#generator-cool-down)), as is its start/stop evaluator
  `sub_080130dc`. The dry-contact warm-up isn't traced on any model.

### HR 177 — generator power cap, and generator boost

- ⚠️ **6000XP App `0x12`: HR 177 (and HR 176) goes back to its maximum at every restart**
  ([docs/31 Q71](../../../31-factory-quirks.md)).

#### Rules a register map needs

- **HR 177's unit depends on the model:** 1 W on the 12000XP and 6000XP, 0.1 kW on the 18kPV, like HR 66/74/82
  and HR 103 ([Q17](../../../31-factory-quirks.md)).
- **Only the 18kPV ARM checks generator power against HR 177** ([18kPV](#generator-over-limit-warning-18kpv)). The 12000XP
  and 6000XP ARMs only store it and pass it on ([evidence](#no-generator-over-limit-check-on-the-xps)).
- **On the 12000XP and 6000XP the DSP applies HR 177** ([trace](#what-the-xp-dsps-do-with-hr-177)): it always caps AC charging
  from the generator, and caps the generator's total power only with Generator Boost (HR 179 bit 8) on. The 18kPV's DSP is
  not traced.

### HR 237 — generator cool-down

⚠️ **On a GridBOSS, HR 224-322 are the smart-port settings** ([gridboss-smart-ports](gridboss-smart-ports.md)), nothing like the
fields below. Check the device type before you write any of them.

### IR 195-196 — generator leg voltages

The Modbus PDF's input table **ends at IR 152** (p.12), so it is silent on every register here. The IR 521-598 block is
in [`diagnostics`](diagnostics.md).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 121 | GenVolt | V | 0.1 | 1 | yes | very high | yes (area 6, generator V (generator branch)) |
| IR 122 | GenFreq | Hz | 0.01 | 2 (HMI shows 1) | yes | very high | yes (area 6, generator Hz (generator branch)) |
| IR 123 | UptimeSeconds | s | 1 | 0 | no | medium | no |
| IR 124 | StatusBytes | bits | — | — | no | low | no |
| IR 125/126 | ArmFlags | bits | — | — | no | low | no |
| IR 126 b8 | ACFirstActive | — | — | — | no | high (user override) | no |
| IR 195 | GenVoltL1N | V | 0.1 | 1 | no | high | no |
| IR 196 | GenVoltL2N | V | 0.1 | 1 | no | high | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 177 | GenRatePower | W | 1 | 0 | yes | very high | HMI 0-15000; manual 0-15000; Modbus 0-15000, 0-65534 parallel; Monitor Center 0-15000; EG4 Connect 0-255 (15000) |
| HR 194 | GenChgStartVolt | V | 0.1 | 1 | yes | very high | HMI 384-570; manual 384-570; Modbus 384-570; follows HR 195; Monitor Center 384-570; EG4 Connect 384-520 (464) |
| HR 195 | GenChgEndVolt | V | 0.1 | 1 | yes | very high | HMI 480-590; manual 480-590; Modbus 480-590; follows HR 194; Monitor Center 480-590; EG4 Connect 480-590 (480) |
| HR 196 | GenChgStartSOC | % | 1 | 0 | yes | very high | manual 0-90; Modbus 1-90; follows HR 197; Monitor Center 1-90; EG4 Connect 0-90 (20) |
| HR 197 | GenChgEndSOC | % | 1 | 0 | yes | very high | HMI 20-100; manual 20-100; Modbus 20-100; follows HR 196; Monitor Center 20-100; EG4 Connect 20-100 (100) |
| HR 198 | MaxGenChgBatCurr | A | 1 | 0 | yes | very high | manual 0-250; Modbus 1-250; Monitor Center 0-250; EG4 Connect 0-4000 (30) |
| HR 237 | GenCoolTime | min | 0.1 | 1 | yes | high | HMI 0-999; Modbus 0-255; Monitor Center 1-255 (0) |
| HR 256 b0-7 | GenT1StartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 256 b8-15 | GenT1StartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 257 b0-7 | GenT1EndHour | h | 1 | 0 | no | high | Modbus 0-23 (23) |
| HR 257 b8-15 | GenT1EndMinute | min | 1 | 0 | no | high | Modbus 0-59 (59) |
| HR 258 b0-7 | GenT2StartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 258 b8-15 | GenT2StartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 259 b0-7 | GenT2EndHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 259 b8-15 | GenT2EndMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |

<!-- End of the generated part. -->

### IR 121-126 — generator telemetry

> Firmware: `ceaa-07xx`.

#### Where the data comes from

| reg | served from | shown as |
|---|---|---|
| IR 121 | u16 `0x2000ce84` raw (safety bank `+0x28`), the word IR 13 (VacS) is served from | `Vgen:` Data › Grid p1 row 3, 0.1 V, 1 dp; overview area 6 under the generator icon (IR 77 bit 0 = 1) |
| IR 122 | u16 `0x2000cebe` raw (safety bank `+0x62`) | `Fgen:` Data › Grid p1 row 3 right, ÷ 10 **truncated** (`5987 → 59.8Hz`); overview area 6, `(RAM+5)/10` **rounded** (`59.9Hz`) |
| IR 123 | u16 `0x2000d70a` raw: a free-running seconds counter | nothing |
| IR 124 | `0x2000db49` << 8 \| `0x2000db51`: two status bytes | nothing |
| IR 125 | low half of u32 `0x2000d890`, the ARM health/request word | nothing |
| IR 126 | high half of the same word | nothing |

- **IR 121 is a live mirror of IR 13.** The generator input shares the grid S-phase sense. Feeding a USART2 tag-2 frame with
  `grid_s` at `+0x23` makes both read the fed value on the factory image, and our firmware serves the same mirror
  ([`safety_cpu.c`](../../../../src/safety/safety_cpu.c) `PUT(IR_GEN_VOLT, +0x28)`). The safety bank is described in
  [`docs/33`](../../../33-usart2-telemetry-bank.md).
- **IR 123:** the only writer, `sub_08018bc0`, increments it in step with the ARM calendar's seconds byte `0x2000d850`. It wraps at
  65536, and is [confirmed on a real unit](#real-unit-monitoring-log-12000xp). It is the same counter in every mode.
- **IR 124:** the high byte is copied from a USART2 frame byte by the distributor `sub_08025ab8` (`0x08025f56`). The low byte is the
  config-flash writer's per-slot failure bits (`sub_0801ce32`, docs/23).
- **IR 125/126:** `d890` bit 10 = version OK, bit 13 = DSP-link health, bit 24 = AC-First window active (docs/25, docs/30). So **IR 126
  bit 8 is AC-First active**. On a quiescent image IR 126 reads e.g. `0x10`. The `da3a` bit-4 mirror that
  [`docs/25`](../../../25-modbus-register-spaces.md) describes is a parallel telemetry copy, not the word the getter reads.

#### Why these ratings

| field | basis |
|---|---|
| IR 121 | **very high,** name and unit: HMI `Vgen` 0.1 V + 12000XP manual p.50 (Fig 14.9), p.44 (area 6) + Modbus PDF p.11 |
| IR 122 | **very high,** name and unit: HMI `Fgen` + 12000XP manual p.50 (Fig 14.9) + Modbus PDF p.11. 0.01 Hz is proven through the HMI's ÷ 10 |
| IR 123 | **medium:** firmware trace + black-box: a seconds counter in every mode (emulated with grid, generator input and AC couple active). No screen or manual shows it. The Modbus PDF's generator power doesn't apply here |
| IR 124 | **low:** firmware trace only, and what the high byte means is open. The Modbus PDF's 0.1 kWh doesn't apply here |
| IR 125, 126 | **low:** firmware trace only, and most bits are unknown. The Modbus PDF's 32-bit 0.1 kWh doesn't apply here |
| IR 126 b8 | **high by user override** ([overrides](../provenance.md#user-overrides)). **Evidence alone: medium:** firmware trace + black-box ([trace](#ac-first-window-active-ir-126-bit-8)). No HMI page or manual shows it, and the Modbus PDF calls the register energy |

The 12000XP manual mentions no generator energy, and Data › Grid p2 has no Egen rows. Its area 6 generator input power (p.44) is IR 27's
word (`0x2000d118`), not IR 123.

### HR 194-198 — generator charge settings

#### Where each register lives

All are on Settings › Charge p3/4.

| reg | served from | shown as | HMI editor limits |
|---|---|---|---|
| HR 194 | u16 `0x2000c908` raw (settings `+0xac`) | `Gen Charge Start Bat Volt:`, 0.1 V, only with `Use Vol` | 38.4 V to min(end V, 57.0 V) |
| HR 195 | u16 `0x2000c90a` raw (`+0xae`) | `Gen Charge End Bat Volt:`, 0.1 V, only with `Use Vol` | max(start V, 48.0 V) to 59.0 V |
| HR 196 | byte `0x2000c90c` (`+0xb0`) | `Gen Charge Start Bat SOC :`, %, only with `Use SOC` (default) | up to min(end SOC, 90) |
| HR 197 | byte `0x2000c90d` (`+0xb1`) | `Gen Charge End Bat SOC :`, %, only with `Use SOC` | max(start SOC, 20) to 100 |
| HR 198 | u16 `0x2000c90e` ÷ 10 (stored in 0.1 A) | `Gen Charge Bat Current:`, whole A, in both modes | up to the runtime limit `0x2000d0fc` (2500 = 250 A after the HMI-harness boot) |

The same page's `Max. Gen Input Power` is **HR 177** (`0x2000c905`, [generator](#12000xp)). Also on
p3/p4 but not mapped here: `Generator Boost Enable`, `Gen Quick Charge Start` and `Gen Cool Time` (07-series additions,
[docs/11](../../../11-12000xp-revisions.md)) and `Gen Charge Time` P1/P2 (p4).

#### Writes and side-effects

| reg | Modbus write accepts | note |
|---|---|---|
| HR 194 | 384 up to HR 195, 570 at most | with the defaults (HR 195 = 480) it stops at 480, and with HR 195 = 590 at 570, as on the HMI (`tools/hr_write_order.py --model 12k seq 195=590 194 370 600`) |
| HR 195 | 480-590 | |
| HR 196 | 1-90 | 0 is refused |
| HR 197 | 20-100 | |
| HR 198 | 1-250 | 0 is refused. Values of 6555-6803 are accepted too: the ×10 overflows 16 bits, so 6555 is stored as 14 (1.4 A). Don't write them |

- **Persisted** to config flash and pushed to the DSP in the config snapshot
  ([`docs/08`](../../../08-arm-dsp-config-protocol.md)). That is the DSP's copy for its own limiting; the start/stop decision is
  the ARM's ([gate](#the-generator-charge-startstop-gate-t16)).
- **Related:** [`ac-couple-smart-load`](ac-couple-smart-load.md) and [`grid`](grid.md) (GEN mode).

#### Why these ratings (HR 194-198)

Every row has the HMI field, the 12000XP manual p.57 (Fig 14.24) with the same label, the Monitor Center chapter p.69, and the
Modbus PDF p.26.

| field | basis |
|---|---|
| HR 194 | **very high:** name and unit (HMI 0.1 V, 1 dp; manual V, default 46.4 V). **Range high:** the HMI editor and the manual agree on 38.4-57 V. The Modbus PDF's 52.0 V maximum is a range difference only |
| HR 195 | **very high:** name, unit and range (48-59 V in all three). The manual's default cell is a copy error: it shows the start-voltage range, "38.4V – 57V" |
| HR 196 | **very high:** name, unit and range (manual 0-90 %, default 20 %) |
| HR 197 | **very high:** name, unit and range (manual 20-100 %, default 100 %) |
| HR 198 | **very high:** name and unit (HMI whole A; manual A, default 30 A). **Range high:** HMI and manual 0-250 A; the Modbus PDF's 60 A is a range difference only |

### HR 177 — generator power cap, and generator boost

#### Writes and side-effects (HR 177)

- **HR 177's 500 W step is only the HMI's; nothing rounds the value.** All emulated on ceaa-07xx, standalone:
  - Modbus stores any whole watt from 0 to 15000 as written (1, 249, 501, 1234, 5250, 7777, 14999 read back unchanged), and
    1234 and 5250 go to the DSP unchanged. A value over the maximum is refused and the old one kept (5250, then 15001 or
    40000: still 5250), not clamped.
  - The HMI editor (`sub_08006a38`, step argument 500 from `sub_08008f44`) opens at the exact stored value and adds or
    subtracts 500, clamped to 0 and the maximum: 5250 → 5750 → 6250; 1234 → 734 → 234 → 0; 14800 → 15000. It stores only on
    Enter, and Enter with no change keeps 5250. An off-step value returns to multiples of 500 only after reaching either end.
  - The sanitizer (`0x08013bc2`) replaces only a value over the maximum, with the maximum (static).
- **DSP push:** HR 177 goes out in config **block 3 @0x19** (BE16; fresh-boot diff of 10000 vs 12000). HR 176 goes to no
  block, and no push of the fan bytes was found.

#### Why these ratings (HR 177)

| field | basis |
|---|---|
| HR 177 | **very high:** HMI in whole W + 12000XP manual p.57 (Fig 14.24), p.69 (§16.3) + Modbus PDF. The boot value 15000 is the manual's default |

### HR 237 — generator cool-down

The Modbus ranges were measured in emulation (`tools/hr_write_order.py --model 12k`). They match the HMI editors' bounds, except HR 237. The
defaults are the 07 boot values; HR 246 boots as `0x8D8D` and HR 247 as 141.

#### Where each register lives (HR 237)

| reg | served from | shown as (Settings › tab › page) |
|---|---|---|
| HR 237 | `0x2000cdc8` b24-31 | Charge p3 `Gen Cool Time:`, 0.1 min, 1 dp (`4.2Min` from 42) |

#### Why these ratings (HR 237)

| field | basis |
|---|---|
| HR 237 | **high:** HMI render + the Monitor Center's 12000XP Working Mode page `Generator Cool-Down Time(Min)`, in minutes as the render shows. The 12000XP manual is silent, incl. Fig 14.24 and §16.3 (searched cool, cool-down) |

### HR 256-259 — generator run windows

Two windows: start and end of the first in HR 256 and 257, of the second in 258 and 259. The hour is the low byte and the minute the high byte, as in
the AC-charge windows. A write takes hours 0-23 and minutes 0-59 and refuses anything else (exception 3), and HR 255 below them refuses every write.
The first window defaults to 0:00-23:59, the second to 0:00-0:00.

#### Where each register lives (12000XP, HR 256-259)

| reg | served from |
|---|---|
| HR 256-259 | `0x2000cdcc-0x2000cdd3`, a u16 each |

#### Why these ratings (12000XP, HR 256-259)

| field | basis |
|---|---|
| HR 256-259 | **high:** the Monitor Center's 12000XP Working Mode page has two generator windows with these limits, a [live read](../../../65-monitor-center-working-mode.md#a-live-read-of-a-12000xp-2026-12-23) ties its names to these registers, and the windows were run: the generator start follows them ([docs/76](../../../76-raising-confidence.md)) |

### IR 195-196 — generator leg voltages

#### Where the data comes from (IR 195-196)

| reg | served from | shown as |
|---|---|---|
| IR 195, 196 | u16 `0x2000cea0`, `0x2000cea2` raw (bank `+0x44/+0x46`) | — |

#### Why these ratings (IR 195-196)

Where the 12000XP HMI is the only source and the 12000XP manual is silent, the rating is **medium (HMI only)**: the
register-to-screen link is proven, but no document defines the label. Such rows aren't *traced* in the provenance.md sense.

| field | basis |
|---|---|
| IR 195, 196 | **high** by [ARM/DSP parity with the 6000XP](../provenance.md#parity-from-the-6000xp) (owner decision, 2026-12): the same DSP routine, scale and frame field feed them on both models ([trace](#ir-195-and-196-on-the-12000xp)). No HMI row and no 12000XP manual text |

<a id="ir-195-and-196-on-the-12000xp"></a>

#### IR 195 and 196 on the 12000XP: the 6000XP's generator legs

Both links of the chain match the 6000XP, whose LCD shows the two words as `Gen1 Voltage` and `Gen2 Voltage`:

| step | 12000XP (DSP `CEAA-xx09`, ARM `ceaa-07xx`) | 6000XP (DSP `CCAA-xxxx12`, ARM `ccaa-xx12xx`) |
|---|---|---|
| DSP measures | `FUN_0009c640`: legs `0xabe1`, `0xabe2`; generator voltage `0xabd1` | `FUN_003f091d`: legs `0x96dd`, `0x96de`; generator voltage `0x96cd` |
| DSP sends | tag 11 `+0x29`, `+0x2b`, BE16 (`FUN_00092110`) | same (`FUN_003eeab6`) |
| ARM stores | `0x2000cea0`, `0x2000cea2`, raw | `0x20006abc`, `0x20006abe`, raw |
| ARM serves | IR 195, 196, raw | same |

- **The DSP routine is the same, step for step:** square root of the averaged input (`FUN_0009c5f7` / `FUN_003f4556`, the same
  algorithm), times a calibration gain, shifted right by 10; under 100 counts (10.0 V) becomes 0; and all three read 0 without samples.
- **The third output pins the meaning on the 12000XP itself.** It goes out as tag 2 `+0x23`, which is IR 13 and **IR 121
  `GenVolt`**, very high on this model. So the legs are measured beside a proven generator voltage, not a grid or EPS one.
- **Limits:** static on the DSP side. No capture with a generator running has been compared, so a check that
  IR 195 + IR 196 ≈ IR 121 on a real unit is still worth having.

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 121 | GenVolt | V | 0.1 | 1 | yes | very high | no |
| IR 122 | GenFreq | Hz | 0.01 | 2 | yes | very high | no |
| IR 123 | GenPower | W | 1 | 0 | no | high | yes (grid-block W, VP `503A`, while the AC input is a generator; `Pgen` W, VP `5056`, while AC couple is enabled) |
| IR 124 | Egen_day | kWh | 0.1 | 1 | no | high | no |
| IR 125/126 | Egen_all | kWh | 0.1 | 1 | no | high | no |
| IR 195 | GenVoltL1N | — | — | — | no | n/a (not served) | no |
| IR 196 | GenVoltL2N | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 177 | GenRatePower | kW | 0.1 | 1 | yes | very high | manual 0-216; Modbus 0-65535; Monitor Center 0-65535; EG4 Connect 0-255 (120) |
| HR 194 | GenChgStartVolt | V | 0.1 | 1 | yes | very high | manual 400-570; Modbus 400-570; follows HR 195; Monitor Center 400-570; EG4 Connect 384-520 (400) |
| HR 195 | GenChgEndVolt | V | 0.1 | 1 | yes | very high | manual 420-590; Modbus 420-590; follows HR 194; Monitor Center 420-590; EG4 Connect 480-590 (560) |
| HR 196 | GenChgStartSOC | % | 1 | 0 | yes | very high | manual 0-100; Modbus 0-99; follows HR 197; Monitor Center 0-100; EG4 Connect 0-90 (10) |
| HR 197 | GenChgEndSOC | % | 1 | 0 | yes | very high | manual 0-100; Modbus 1-100; follows HR 196; Monitor Center 0-100; EG4 Connect 20-100 (100) |
| HR 198 | MaxGenChgBatCurr | A | 1 | 0 | yes | very high | manual 0-250; Modbus 0-4000; Monitor Center 0-4000; EG4 Connect 0-4000 (60) |
| HR 237 | GenCoolTime | min | 0.1 | 1 | no | high | manual 1-255; Modbus 1-255; Monitor Center 1-255; EG4 Connect 1-255 (4) |
| HR 256 b0-7 | GenT1StartHour | — | — | — | no | n/a (not served) | — |
| HR 256 b8-15 | GenT1StartMinute | — | — | — | no | n/a (not served) | — |
| HR 257 b0-7 | GenT1EndHour | — | — | — | no | n/a (not served) | — |
| HR 257 b8-15 | GenT1EndMinute | — | — | — | no | n/a (not served) | — |
| HR 258 b0-7 | GenT2StartHour | — | — | — | no | n/a (not served) | — |
| HR 258 b8-15 | GenT2StartMinute | — | — | — | no | n/a (not served) | — |
| HR 259 b0-7 | GenT2EndHour | — | — | — | no | n/a (not served) | — |
| HR 259 b8-15 | GenT2EndMinute | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 121-126 — generator telemetry

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 121 127` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 121 | u16 `0x200099f0` | `5054` (= reg) | Data › Grid (p14) `Vgen`, u16 4.1 digits `V` |
| IR 122 | u16 `0x20009a04` | `5055` (= reg) | p14 `Fgen`, 4.2 `Hz` |
| IR 123 | u32 `0x20009858` ÷ 10 | `503A` on generator input; `5056` through a gated copy | home (p8) grid-block power, or p14 `Pgen` and home @392,117; whole `W` on a real panel |
| IR 124 | u16 `0x200084ee` | `5057` | nothing (none of the 8 LCD builds places `5057`-`5059`) |
| IR 125/126 | u32 `0x20008598` (L/H) | `5059`/`5058` | nothing |

- **IR 123 is the GEN-port power.** The home page prints it in the grid block while the AC input is a generator, and as `Pgen` while AC
  couple is enabled and the power is at least 135.0 W ([trace](#where-the-18kpv-lcd-shows-ir-123)).
- **Load equations use the same RAM:** IR 170 on generator input, and IR 114 on generator input or while AC coupling is engaged
  (static trace, [IR 153-235 › Load power on the 18kPV](load-power.md#load-power-on-the-18kpv-ir-170-ir-114--static-trace)).
- **Its source is probably a received telemetry frame:** the RAM has no constant-base writer (`tools/ramxref.py`), like the PV powers just
  after it (`0x20009860`), which arrive that way.
- **IR 124-126 integrate IR 123.** They count only while the power is above 100 W, and while the AC input is a generator, AC coupling is
  engaged, or `0x200098dc` bit 7 is set ([trace](#generator-energy-on-the-18kpv-ir-124-126)).
- **For a downstream load energy,** use these counters, or IR 171-173 (the inverter's own load energy), rather than integrating IR 123.

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 121 | **very high.** **Name:** LCD `Vgen` + 18kPV manual v2.4.2 p.76 (Data › Grid figure, row 3, same label and place; also v2.1 p.81, v1.3.0 p.57) + Modbus PDF. **Unit:** LCD 0.1 V + [18kPV LCD Menu Map](../provenance.md#the-18kpv-lcd-menu-map) p.14 glossary (`Vgen` in Vrms) + Modbus PDF |
| IR 122 | **very high.** **Name:** LCD `Fgen` + the same v2.4.2 figure (`Fgen`) + Modbus PDF. **Unit:** LCD 0.01 Hz + LCD Menu Map p.14 (`Fgen` in Hz) + Modbus PDF |
| IR 123 | **high** (Monitor Center data page `GenPower(r)(W)`, shown for this model; LCD `Pgen` + Modbus PDF) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). The 18kPV manual has no generator reading in its home figure (p.30) or home text (p.47; v2.4.2 and v2.1 say the same). **Unit:** 1 W, on the LCD and on the site. VP `503A` carries IR 123's value on generator input, and the [panel photo](../provenance.md#18kpv-panel-photo) shows that field as whole `W`. The AC-couple block shows the same number as whole `W` on the [second panel photo](../provenance.md#18kpv-ac-couple-screenshot) |
| IR 124 | **high:** the Monitor Center's live-data page, whose usage sum for this model adds today's generator energy, `eGen`, in kWh + firmware trace, emulated (the day word of the Pgen integrator, 0.1 kWh steps) + Modbus PDF. No LCD build shows it; 18kPV manual silent |
| IR 125, 126 | **high:** the same sum for all time + firmware trace (the lifetime word of the same integrator) + Modbus PDF. Not displayed; 18kPV manual silent |

The current 18kPV manual names no displayed generator voltage or frequency: its §9.2 LCD chapter (pp.46-52) has no Data pages, and the
generator chapter (§7.4, p.27) and Generator settings (p.49) give only charge and power-rating settings. The
[older revisions'](../provenance.md#older-18kpv-manual-revisions) figure shows no value, so it supports the names and not the units. It has no
`Pgen` beside `Pload` (V18's p14 does), so it is no evidence for IR 153. The LCD Menu Map counts as part of the manual, which links it from
its p.52 QR code.

### HR 194-198 — generator charge settings

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 194 199 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

All are on the LCD's generator page (p50 editable, p51 shown). Each VP equals the register (same-RAM proof).

| reg | served from | VP | shown as | writes accept |
|---|---|---|---|---|
| HR 194 | u16 `0x20008a16` | `5130` | `Charge start Volt(V)`, u16 2.1 | 400-540 |
| HR 195 | u16 `0x20008a18` | `5140` | `Charge end Volt(V)`, u16 2.1 | 420-590 |
| HR 196 | byte `0x20008a1c` | `5141` high byte | `Charge start SOC(%)`, u8 3.0 | 0-99 |
| HR 197 | byte `0x20008a1d` | `5141` low byte | `Charge end SOC(%)`, u8 3.0 | above HR 196 (11-100 with start = 10) |
| HR 198 | u16 `0x20008a0a` | `5171` | `Charge current limit(A)`, u16 4.0 | 0-4000 |

#### Why these ratings (18kPV, HR 194-198)

| field | basis |
|---|---|
| HR 194-198 | **very high:** the LCD, the 18kPV manual and the Modbus PDF agree on meaning and unit. The manual's generator-page figure (p.49) shows the same five labels with the same units. Its text says the generator starts below the start Volt/SOC and stops at the end Volt/SOC, with the current limit as the maximum generator charge current (p.49; also p.28). It gives no ranges or defaults |

### HR 177 — generator power cap, and generator boost

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 176 181 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Generator over-limit warning (18kPV)

The 20 ms control task `sub_08014194` runs `sub_08012fec`, which compares a measured power with HR 177. It is the generator's
power, not the load's.

- **Which power:** with a generator as the AC input (`0x20009b25` = 1, IR 77 bit 0), the GEN-port power u32 `0x20009858`
  (IR 123's RAM). With Micro-grid on (HR 110 bit 2, a generator wired to the grid terminals) and bit 2 of `0x200098d5`
  clear, the grid-port power `0x20009878` (IR 27's RAM). Otherwise it never trips.
- **Limit:** `HR 177 × 1000 + 5000` in 0.1 W (@`0x08013004`), i.e. HR 177 + 500 W.
- **Trip:** 3001 checks in a row over the limit (about 60 s) set bit 2 of `0x20009619`, which is **warning bit 10** (IR 62),
  `AC over load` on the LCD ([IR 60-63](faults.md#18kpv)). The next check at or under the limit
  clears it, and any dip restarts the 60 s. Emulated at HR 177 = 120: 12500 W never trips; 12501 W trips on call 3001
  (`tools/genlimit18k.py --time`).
- **What the ARM does with the warning:** it serves, shows and logs it, and copies warning bits 8-11 into the low nibble of
  byte `0x25` of the DSP config frame (@`0x080244d6`). A static search of the warning word's readers found no ARM code that
  opens a relay, drops the load or cuts power because of bit 10.
- **The limit goes to the DSP as well**, warning or not: config block 3 bytes `0x1c`-`0x1d` (BE16) carry HR 177 when the AC
  input is a generator or Micro-grid is on, and **HR 176 otherwise** (@`0x08023940`; emulated by changing each register in
  each state). The shared slot suggests HR 176 is in 0.1 kW here too; that is a lead, not a rating.
- **Open:** what the DSP does with the limit or the nibble. The 18kPV manual v2.4.2 (PDF p.49) says battery charging is
  limited by the load and the generator limit; that is not traced.
- **Other App builds:** the same `× 1000 + 5000` instructions are in 1Exx (V3, V4), 20xx (V0B, V0C) and 21xx (both). They are
  not in 10xx or 11xx, where HR 177 was not traced.

**HR 177 writes:** any word is accepted, stored and read back (`trace18k.py hr 177 178 --writes --defaults`, plus every value
0-399), so the firmware gives no useful maximum. The 18kPV manual v2.4.2 bounds the generator input instead: generator
capacity 6-21.6 kW (PDF p.26), up to 90 A (PDF p.28).

<a id="generator-boost-18kpv"></a>

#### Generator boost (18kPV)

- **ARM:** `sub_08010780` tests the bit (@`0x0801094a`, byte `0x200089b7` bit 0). Boost goes active (`0x200098dc` bit 4) when the
  bit is set **and** either the AC input is a generator (`0x20009b25` = 1, IR 77 bit 0) or Micro-grid is on (HR 110 bit 2) with
  bit 2 of `0x200098d5` clear. Emulated over boost × generator × Micro-grid × AC couple: active only in those cases.
- **While active,** the two AC-charge evaluators (`sub_0800f908`, `sub_0800fe50`) drop their own charge requests, so ordinary AC
  charging stands aside. The AC-couple path at `0x08010a0c` also runs only with boost off (static).
- **DSP:** the raw bit rides config block 7 byte `0x11` (`tools/dsppush18k.py 179:0x100`). The *active* flag rides block 4 byte
  `0x1a` bit 4, which the DSP (`FAAB-xx1C_Para075`) unpacks into `0x11543` bit 13 (@`0x96afb`) and tests in 18 places. What
  the DSP then does with the power isn't traced on this model.
- **Release:** the vendor's release notes introduce Gen Boost in FAAB-1818 (2024-02-26). The image rated here is later.

#### Why these ratings (18kPV, HR 177)

| field | basis |
|---|---|
| HR 177 | **very high:** the register equals VP `5131` (same-RAM seed), and the LCD formats it with one decimal next to `Gen rated power(kW)`. The 18kPV manual p.49 figure has the same label, and its text calls it the generator peak-shaving power. The Modbus PDF agrees on the meaning; its W is noted, not a conflict. The unit also holds without the LCD, which got other power units wrong ([Q16](../../../31-factory-quirks.md)): the over-limit check compares HR 177 × 1000 with IR 123's RAM, which is 0.1 W (served ÷ 10 as whole watts, settled by a [panel photo](../provenance.md#18kpv-ac-couple-screenshot)), so one count is 100 W (`tools/genlimit18k.py`) |

### HR 237 — generator cool-down

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 199 256 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV, HR 237)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 237 | byte `0x20008a4f` | — | nothing |

#### Why these ratings (18kPV, HR 237)

The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with
the same label counts as manual agreement even when the text skips it.

| field | basis |
|---|---|
| HR 237 | **high:** 18kPV manual v2.4.2 p.45, p.51 `Generator Cool-Down Time (Min)` + the Monitor Center's 18kPV pages + DSP trace ([below](#generator-cool-down)), which also gives the 0.1 min scale. No LCD field |

### HR 256-259 — generator run windows

EG4 Connect lists these for the 18kPV, but `FAAB-1Bxx` doesn't serve them: they read 0 and refuse every write.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 121 | GenVolt | V | 0.1 | 1 | no | very high | no (LCD trace: the area 8 Gen1/Gen2 V pages show IR 195/196, not this RAM) |
| IR 122 | GenFreq | Hz | 0.01 | 2 (LCD shows 1) | yes | very high | yes (area 8 (grid/generator), page 6; LCD traced) |
| IR 123 | UptimeSeconds | s | 1 | 0 | no | low | no |
| IR 124 | StatusBytes | bits | — | — | no | low | no |
| IR 125/126 | ArmFlags | bits | — | — | no | low | no |
| IR 126 b8 | ACFirstActive | — | — | — | no | high (user override) | no |
| IR 195 | GenVoltL1N | V | 0.1 | 1 | yes | high | yes (area 8 (grid/generator), page 4; Gen1 V; LCD traced) |
| IR 196 | GenVoltL2N | V | 0.1 | 1 | yes | high | yes (area 8 (grid/generator), page 5; Gen2 V; LCD traced) |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 177 | GenRatePower | W | 1 | 0 | yes | very high | manual 0-7369; Modbus 0-7370, 0-65534 parallel; Monitor Center 0-7370; EG4 Connect 0-255 (7370) |
| HR 194 | GenChgStartVolt | V | 0.1 | 1 | yes | very high | manual 384-520; Modbus 384-570; follows HR 195; EG4 Connect 384-520 (464) |
| HR 195 | GenChgEndVolt | V | 0.1 | 1 | yes | very high | manual 480-590; Modbus 480-590; follows HR 194; EG4 Connect 480-590 (480) |
| HR 196 | GenChgStartSOC | % | 1 | 0 | yes | very high | manual 1-90; Modbus 1-90; follows HR 197; EG4 Connect 0-90 (20) |
| HR 197 | GenChgEndSOC | % | 1 | 0 | yes | very high | manual 20-100; Modbus 20-100; follows HR 196; EG4 Connect 20-100 (100) |
| HR 198 | MaxGenChgBatCurr | A | 1 | 0 | yes | very high | manual 0-110; Modbus 1-110; Monitor Center 0-110; EG4 Connect 0-4000 (30) |
| HR 237 | GenCoolTime | min | 0.1 | 1 | no | high (user override) | Modbus 0-255 (0) |
| HR 256 b0-7 | GenT1StartHour | h | 1 | 0 | yes | medium | Modbus 0-23 (0) |
| HR 256 b8-15 | GenT1StartMinute | min | 1 | 0 | yes | medium | Modbus 0-59 (0) |
| HR 257 b0-7 | GenT1EndHour | h | 1 | 0 | yes | medium | Modbus 0-23 (23) |
| HR 257 b8-15 | GenT1EndMinute | min | 1 | 0 | yes | medium | Modbus 0-59 (59) |
| HR 258 b0-7 | GenT2StartHour | h | 1 | 0 | yes | medium | Modbus 0-23 (0) |
| HR 258 b8-15 | GenT2StartMinute | min | 1 | 0 | yes | medium | Modbus 0-59 (0) |
| HR 259 b0-7 | GenT2EndHour | h | 1 | 0 | yes | medium | Modbus 0-23 (0) |
| HR 259 b8-15 | GenT2EndMinute | min | 1 | 0 | yes | medium | Modbus 0-59 (0) |

<!-- End of the generated part. -->

### IR 121-126 — generator telemetry

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

#### Where each register lives (6000XP)

| reg | served from | shown as | 6000XP manual |
|---|---|---|---|
| IR 121 | u16 `0x20006aa0` raw, the same RAM as IR 13 | nothing: the area 8 Gen1/Gen2 V pages show IR 195/196 | p.38 LCD area 8 `Gen1 Voltage`/`Gen2 Voltage` (per leg; which leg or line IR 121 is, is not traced) |
| IR 122 | u16 `0x20006ac8` raw | area 8 (grid/generator) page 6 of 9; seeding 456/5678/271 shows 4.6/56.8/2.7 (= register × 0.01) | p.38 LCD area 8 `Gen Hz` |
| IR 123 | u16 `0x200070ca` raw | nothing | silent |
| IR 124 | byte `0x20007469` + byte `0x2000749b` | nothing | silent |
| IR 125/126 | u32 `0x200071a8`, low / high half | nothing | silent |

LCD facts are from the emulated segment LCD (`tools/seg6k.py`); areas are the manual's p.37 LCD areas.

**IR 123 and 124 are what the 12000XP has there,** not the Modbus PDF's generator power and energy: a free-running seconds counter that wraps, and
status bytes, one of them from the DSP. This holds on every archived version (`0x0A` to `0x15`; static).

**IR 125/126 are a flag word, as on the 12000XP.** Known bits of `0x200071a8`: 3 (reset request), 7 (event history armed), 16 (one-chip LCD
board) and 24 (AC First window active, IR 126 bit 8).

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 121 | **very high:** the 12000XP's rating carries over by ARM-parity rule A, kind 1 ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)): both `0x49` tag parsers store it from tag 2 `+0x23` (BE16), and both getters apply the same transform (`tools/tag49_map.py`) |
| IR 122 | **very high:** LCD trace + 6000XP manual p.38 `Gen Hz` + Modbus PDF. [6000XP panel photo](../provenance.md#6000xp-panel-photos) 1 shows `GEN` `0 Hz`, with no decimal point at zero |
| IR 123, 124 | **medium** and **low:** as on the 12000XP, by firmware trace |
| IR 125, 126 | **low:** firmware trace only, and most bits are unknown. The Modbus PDF's 32-bit 0.1 kWh doesn't apply here |
| IR 126 b8 | **high by user override** ([overrides](../provenance.md#user-overrides)). **Evidence alone: medium:** firmware trace + black-box ([trace](#ac-first-window-active-ir-126-bit-8)), as on the 12000XP. The LCD and the manual don't show it. No real-unit check |

### HR 194-198 — generator charge settings

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

#### Where each register lives (6000XP, HR 194-198)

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

#### Why these ratings (6000XP, HR 194-198)

| field | basis |
|---|---|
| HR 194-198 | **very high:** LCD trace + 6000XP manual (table above) + Modbus PDF |

- **HR 194:** the firmware accepts more than the manual's top of 52 V.
- **HR 198:** the write limit matches the current manual's 110 A. The older manual's web setting
  `Generator Charge Battery Current(A)` (v1.6.3 p.30, also v1.1.7-v1.6.0) gives 0-60 A.

### HR 177 — generator power cap, and generator boost

#### Where each register lives (6000XP, HR 177)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 177 | u16 `0x20006455` raw | p.45 setting 18 `Max Generator Input Power` 0-7369 W, default 7369 (the emulated default is one more) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 177 | GenRatePower | setting 18 (`GEN nnnn`: seeding u16 `0x20006455` with 456/5678/271 shows 456/5678/271 W (= register × 1)) |

**Writes** (`tools/write6k.py`):

- **HR 177** accepts 0-7370 W: the limit is RAM `0x20006b44`, which boot fills with 7370. The older manual's web setting
  `Max. Generator Input Power(W)` (v1.6.3 p.30, also v1.1.7-v1.6.0) gives 0-7,370 W for one inverter, exactly that limit,
  and 0-65,534 W in parallel. It is pushed to the DSP in config block 3 @`0x19` (BE16; `tools/dsppush6k.py 177=5000,6000`).

#### Why these ratings (6000XP, HR 177)

| field | basis |
|---|---|
| HR 177 | **very high:** LCD trace (setting 18) + 6000XP manual p.45 + Modbus PDF |

### HR 237 — generator cool-down

#### Where each register lives (6000XP, HR 237)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 237 | u32 `0x20006918` bits 24-31 | silent |

**Writes** (`tools/write6k.py`; the accepted ranges are in the table, and HR 229, 237 and 254 were seen to answer anything else with
exception 3, illegal value):

#### Why these ratings (6000XP, HR 237)

| field | basis |
|---|---|
| HR 237 | **high (user override: publish the cool-down time as on the 12000XP; evidence alone: low (served, 6000XP manual silent, no LCD field)).** The ARM runs the same timers as the 12000XP's ([trace](#generator-cool-down)) |

### HR 256-259 — generator run windows

Two windows: start and end of the first in HR 256 and 257, of the second in 258 and 259. The hour is the low byte and the minute the high byte, as in
the AC-charge windows. A write takes hours 0-23 and minutes 0-59 and refuses anything else (exception 3), and HR 255 below them refuses every write.
The first window defaults to 0:00-23:59, the second to 0:00-0:00.

#### Where each register lives (6000XP, HR 256-259)

| reg | served from |
|---|---|
| HR 256-259 | `0x2000691c-0x20006923`, a u16 each |

#### Why these ratings (6000XP, HR 256-259)

| field | basis |
|---|---|
| HR 256-259 | **medium:** LCD trace: the panel's setting 25 shows them as P1 and P2. The 6000XP manual is silent on the times ([docs/76](../../../76-raising-confidence.md)) |

### IR 195-196 — generator leg voltages

#### Where the data comes from (6000XP)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| IR 195 | GenVoltL1N | u16 `0x20006abc` raw | p.38 LCD area 8 `Gen1 Voltage` (LCD trace below) |
| IR 196 | GenVoltL2N | u16 `0x20006abe` raw | p.38 LCD area 8 `Gen2 Voltage` (LCD trace below) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| IR 195 | GenVoltL1N | area 8 (grid/generator) page 4 of 9; seeding `0x20006abc` with 456/5678/271 shows 45/567/27 (= register × 0.1) = Gen1 V |
| IR 196 | GenVoltL2N | area 8 (grid/generator) page 5 of 9; seeding `0x20006abe` with 456/5678/271 shows 45/567/27 (= register × 0.1) = Gen2 V |

#### Why these ratings (6000XP, IR 195-196)

*Rule A* is the [ARM-parity lift rule](../provenance.md#6000xp-lift-rules-owner-decision-2026-12): the same DSP frames through both images.

| field | basis |
|---|---|
| IR 195, 196 | **high:** LCD trace + 6000XP manual p.38, where the cycle order (Grid1 V, Grid2 V, Grid Hz, Gen1 V, Gen2 V, Gen Hz, …) makes these pages `Gen1 Voltage` and `Gen2 Voltage`. The Modbus PDF's input table ends at IR 152, so it is silent |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 121 | GenVolt | V | 0.1 | 1 | no | high | no |
| IR 122 | GenFreq | Hz | 0.01 | 2 | no | high | no |
| IR 123 | GenPower | W | 1 | 0 | no | high | no |
| IR 124 | Egen_day | kWh | 0.1 | 1 | no | high | no |
| IR 125/126 | Egen_all | kWh | 0.1 | 1 | no | high | no |
| IR 195 | GenVoltL1N | — | — | — | no | n/a (not served) | no |
| IR 196 | GenVoltL2N | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 177 | GenRatePower | kW | 0.1 | 1 | no | high | Modbus 0-65535; EG4 Connect 0-190 (120) |
| HR 194 | GenChgStartVolt | V | 0.1 | 1 | no | high | Modbus 750-1130; follows HR 195; Monitor Center 750-1180 (750) |
| HR 195 | GenChgEndVolt | V | 0.1 | 1 | no | high | Modbus 800-1180; follows HR 194; Monitor Center 800-1180 (1050) |
| HR 196 | GenChgStartSOC | % | 1 | 0 | no | high | Modbus 0-99; follows HR 197; EG4 Connect 0-90 (10) |
| HR 197 | GenChgEndSOC | % | 1 | 0 | no | high | Modbus 1-100; follows HR 196; EG4 Connect 20-100 (100) |
| HR 198 | MaxGenChgBatCurr | A | 1 | 0 | no | high | Modbus 0-2240; EG4 Connect 0-4000 (60) |
| HR 237 | GenCoolTime | min | 0.1 | 1 | no | high | Modbus 1-255; kept at boot 4-255; EG4 Connect 1-255 (4) |
| HR 256 b0-7 | GenT1StartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 256 b8-15 | GenT1StartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 257 b0-7 | GenT1EndHour | h | 1 | 0 | no | high | Modbus 0-23 (23) |
| HR 257 b8-15 | GenT1EndMinute | min | 1 | 0 | no | high | Modbus 0-59 (59) |
| HR 258 b0-7 | GenT2StartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 258 b8-15 | GenT2StartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 259 b0-7 | GenT2EndHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 259 b8-15 | GenT2EndMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |

<!-- End of the generated part. -->

### IR 121-126 — generator telemetry

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 121 | `0x2000ea72` u8, `0x2000ea02` u16 |
| IR 122 | `0x2000ea16` u16 |
| IR 123 | `0x2000e818` u32 ÷ 10 |
| IR 124 | `0x2000d172` u16 |
| IR 125 | `0x2000d21c` u32 |
| IR 126 | `0x2000d21c` u32 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 121 | **high:** Monitor Center (XR 60) shows `GenVolt(V)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM and DSP together (`tools/xr60_behave.py status`) and `readings`: 0.1 V, converted with the same factor as the grid voltage IR 12, and set to 0 together with IR 122 while that input has no signal, separately from the grid pair IR 12 and 15 |
| IR 122 | **high:** Monitor Center (XR 60) shows `GenFreq(Hz)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM (`tools/xr60_trace.py inputs`): the output frequency IR 23 switches from the grid's IR 15 to this one while the generator is the source (IR 77 bit 0), in the same 0.01 Hz |
| IR 123 | **high:** Monitor Center (XR 60) shows `GenPower(W)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also its word adds up in the energy counter that runs only while the generator flag is set (IR 124) |
| IR 124, IR 125, IR 126 | **high:** Monitor Center (XR 60) shows `eGenDay(kWh)` and `eGenAll(kWh)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box: counts 0.1 kWh from IR 123's word, and only while the generator flag is set |

### HR 194-198 — generator charge settings

#### Where each register lives (XR 60, HR 194-198)

| reg | served from |
|---|---|
| HR 194 | `0x2000d69a` u16 |
| HR 195 | `0x2000d69c` u16 |
| HR 196 | `0x2000d6a0` u8 |
| HR 197 | `0x2000d6a1` u8 |
| HR 198 | `0x2000d68e` u16 |

#### Why these ratings (XR 60, HR 194-198)

| field | basis |
|---|---|
| HR 194, HR 195 | **high:** the Monitor Center writes it as `OFF_GRID_HOLD_GEN_CHG_START_VOLT` and `…_END_VOLT`, and its scripts give the XR 60 a range of its own, 75-118 V and 80-118 V ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also the generator-charge code compares it with the battery voltage, IR 107 |
| HR 196, HR 197 | **high:** EG4 Connect (XR 60) has "Charge Start SOC", "Charge End SOC" here. Also the generator-charge code compares it with SOC |
| HR 198 | **high:** EG4 Connect (XR 60) has "Generator Charge Current" here. Also black-box on the ARM (`tools/xr60_trace.py armonly`): with the generator as the source, the charge power sent to the DSP is this many amps × battery voltage (60 at 90.0 V = 30 % of 18.0 kW). It does nothing on grid |

### HR 177 — generator power cap, and generator boost

#### Where each register lives (XR 60, HR 177)

| reg | served from |
|---|---|
| HR 177 | `0x2000d692` u16 |

### HR 237 — generator cool-down

#### Where each register lives (XR 60, HR 237)

| reg | served from |
|---|---|
| HR 237 | `0x2000d6d3` u8 |

#### Why these ratings (XR 60, HR 237)

| field | basis |
|---|---|
| HR 237 | **high:** EG4 Connect (XR 60) has "Generator Cool-Down Time" here. Also the manual names a generator cooldown time in minutes, and the DSP counts it as value × 60 000 ticks of 100 µs, so 0.1 min (📖, [below](#generator-cool-down)). It treats anything under 4 as 4 |

### HR 256-259 — generator run windows

Two windows: start and end of the first in HR 256 and 257, of the second in 258 and 259. The hour is the low byte and the minute the high byte, as in
the AC-charge windows. A write takes hours 0-23 and minutes 0-59 and refuses anything else (exception 3), and HR 255 below them refuses every write.
The first window defaults to 0:00-23:59, the second to 0:00-0:00.

#### Where each register lives (XR 60, HR 256-259)

| reg | served from |
|---|---|
| HR 256-259 | `0x2000d6f0-0x2000d6f7`, a u16 each |

#### Why these ratings (XR 60, HR 256-259)

| field | basis |
|---|---|
| HR 256-259 | **high:** EG4 Connect (XR 60) has "Generator Window 1" and "Generator Window 2", start and end, here. Also `sub_0806caec` compares the clock's hour and minute with both windows, and it reads the generator-charge SOC limits HR 196 and 197 too (📖) |

### IR 195-196 — generator leg voltages

#### Where each register lives (XR 60, IR 195-196)

| reg | served from |
|---|---|
| IR 195 | constant 0 |
| IR 196 | constant 0 |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 177 | GenRatePower | kW | 0.1 | 1 | no | high | manual 0-255; Modbus 0-255; Monitor Center 0-255; EG4 Connect 0-65535 (120) |
| HR 194 | GenChgStartVolt | V | 0.1 | 1 | no | high | Modbus 400-570; Monitor Center 400-570; EG4 Connect 384-520 (400) |
| HR 195 | GenChgEndVolt | V | 0.1 | 1 | no | high | Modbus 420-590; Monitor Center 420-590; EG4 Connect 480-590 (560) |
| HR 196 | GenChgStartSOC | % | 1 | 0 | no | high | Modbus 0-95; EG4 Connect 0-90 (10) |
| HR 197 | GenChgEndSOC | % | 1 | 0 | no | high | Modbus 5-100; Monitor Center 0-100; EG4 Connect 20-100 (100) |
| HR 198 | MaxGenChgBatCurr | A | 1 | 0 | no | high | manual 0-250; Modbus 0-4000; Monitor Center 0-250; EG4 Connect 0-250 (60) |

<!-- End of the generated part. -->

### HR 194-198 — generator charge settings

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis, plus readings from other owners' units where a basis says so ([live-report rule](../provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)). Addresses are IAAB-16's.

- **HR 194-197 start and stop the generator**, in `0x080335D4`: start at or below the start value, stop at or above the end value. HR 224 bit 0 turns this on, and HR 179 bit 9 picks voltage (194, 195) or SOC (196, 197).
- **HR 198 is passed on, not used.** `0x0802FE2C` sends it to the inverters over CAN as it is stored.
- **No default is given:** the emulated start leaves them 0, and we haven't traced where a real unit gets its values.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 194-197 | **high:** the generator control was run in emulation, and GridBOSS manual v2.0.8 §10.1 (its Monitor Center chapter) has `Charge Start/End Volt` 40-59 V and `Charge Start/End SOC` |
| HR 198 | **high:** traced to the CAN frame, and §10.1 has `Batt Charge Current Limit(Adc)` 0-250. The scale is from a live unit: its owner changed the limit from 60 to 40 on the site, and the raw register followed ([live-report rule](../provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12); a second-hand quote, firmware not stated). The firmware accepts up to 4000 |

### HR 177 — generator power cap, and generator boost

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **HR 177** is the generator's rated power. `0x0802FE2C` sends it, with HR 198, to the inverters over CAN. Only the low byte exists here, so 25.5 kW is the most it can hold.

#### Why these ratings (GridBOSS, HR 177)

| field | basis |
|---|---|
| HR 177 | **high:** traced to the CAN frame; GridBOSS manual v2.0.8 §10.1 (its Monitor Center chapter) has `Gen Rated Power(kW)` 0-25.5, and the 0.1 kW scale is what makes the byte fit that range |
| HR 179 b9, b10 | **high:** both controllers were run in emulation with each value, and §10.1 has the choice of control by voltage or SOC |
| HR 179 b5 | **high:** the ×10 is in both protection routines, and the Modbus PDF names the bit |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |
| the rest | **n/a (not served):** the settings serializer never fills this number in |

## Evidence

### IR 121-126 — generator telemetry

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 121 GenVolt | Modbus PDF p.11 | `GenVolt` | generator voltage, 0.1 V |
|  | 12000XP HMI | `Vgen:` Data › Grid p1; overview area 6 (generator branch) | 0.1 V, 1 dp |
|  | 12000XP manual p.50 (Fig 14.9), p.44 | `Vgen` | generator voltage |
|  | 18kPV LCD | `Vgen` Data › Grid (p14) | 0.1 V, 1 dp |
|  | 18kPV manual v2.4.2 p.76 (Data › Grid figure); LCD Menu Map p.14 | `Vgen` | generator L1-L2 voltage, Vrms |
|  | 6000XP manual p.38 (LCD area 8) | `Gen1 Voltage` / `Gen2 Voltage` | per-leg generator voltages in the grid/generator cycle (not this RAM on the LCD) |
|  | Lux SNA-US 12K manual PDF page 33 (12000XP) | Grid (1) page | lists generator voltage |
|  | Monitor Center Overview p.12 (Data › Chart, Gen Side) | `GenVolt(V)` | voltage of the generator connected to the inverter |
| IR 122 GenFreq | Modbus PDF p.11 | `GenFreq` | generator frequency, 0.01 Hz |
|  | 12000XP HMI | `Fgen:` Data › Grid p1; overview area 6 | Data tab truncates to 0.1 Hz, overview rounds |
|  | 12000XP manual p.50 (Fig 14.9) | `Fgen` | generator frequency |
|  | 18kPV LCD | `Fgen` Data › Grid (p14) | 0.01 Hz, 2 dp |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Fgen` | generator frequency in Hz |
|  | 6000XP LCD | area 8 page 6 of 9 | 0.1 Hz shown |
|  | 6000XP manual p.38 (LCD area 8) | `Gen Hz` | generator frequency |
|  | Lux SNA-US 12K manual PDF page 33 (12000XP) | Grid (1) page | lists generator frequency |
|  | Monitor Center Overview p.12 (Data › Chart, Gen Side) | `GenFreq(Hz)` | frequency of the generator connected to the inverter |
| IR 123 GenPower | Modbus PDF p.11 | `GenPower` | generator power, W |
|  | 18kPV LCD | `Pgen` Data › Grid (p14); home grid-block W (generator input); home `Pgen` W (AC couple on) | whole W on the home page |
|  | 12000XP manual p.44 | area 6 generator input power | that figure is IR 27's word, not IR 123 |
|  | Monitor Center Overview p.12 (Data › Chart, Gen Side); p.10 (Input & Output Power) | `GenPower(W)`; `AC Couple/Generator` | power drawn from the generator; a power curve for AC couple / generator |
|  | Monitor Center data page | `GenPower(r)(W)` | shown for the 18kPV series |
| IR 124 Egen_day | Modbus PDF p.11 | `Egen_day` | generator energy today, 0.1 kWh |
|  | Monitor Center Overview p.10 (Energy Overview, Month view) | `AC couple/Generator` | per-day AC-couple/generator energy |
| IR 125-126 Egen_all L/H | Modbus PDF p.11 | `Egen_all L` / `Egen_all H` | lifetime generator energy, low / high word, 0.1 kWh |
|  | Monitor Center Overview p.10 (Energy Overview, Total) | `AC couple/Generator` | lifetime AC-couple/generator energy |
|  | others | — | silent (no LCD build or EG4 manual shows a generator energy) |

| field | our description vs the Monitor Center |
|---|---|
| IR 121 GenVolt | adds: scale; the IR 13 mirror on the 12000XP |
| IR 122 GenFreq | adds: scale |
| IR 123 GenPower | narrows: holds on the 18kPV and XR 60; the 12000XP has a different field there |
| IR 124 Egen_day | narrows: 18kPV and XR 60 only; adds: the gates. That the Monitor Center chart reads this register is not traced |
| IR 125 Egen_all L | narrows: 18kPV and XR 60 only |
| IR 126 Egen_all H | narrows: 18kPV and XR 60 only |

The Monitor Center and the Modbus PDF are silent on: IR 123 UptimeSeconds, IR 124 StatusBytes, IR 125/126 ArmFlags, IR 126 b8
ACFirstActive. Those names are ours.

#### AC First window active (IR 126 bit 8)

The 12000XP and 6000XP run the same evaluator. It is the same code instruction for instruction, and only the RAM addresses and one
literal-load encoding differ:

| image | evaluator | clock | windows | per-window mask | verdict |
|---|---|---|---|---|---|
| 12000XP `ceaa-07xx_vE_260214` | `sub_080352d0` | `0x2000d850` | `0x2000c8c0` | `0x2000dbc2` | `0x2000d890` bit 24 |
| 6000XP `ccaa-xx12xx_comm_250806` | `sub_0801aba8` | `0x20007168` | `0x20006410` | `0x20007511` | `0x200071a8` bit 24 |
| 6000XP `ccaa-xx15xx_260519` | `sub_0801b040` | `0x2000a7b8` | `0x2000995c` | `0x2000ab6c` | `0x2000a7f8` bit 24 |

- **Served:** IR 126 is the high half of the verdict word, so its bit 24 is IR 126 bit 8.
- **Black-box:** `tools/acfirst_window.py 6000xp` (and `6000xp-15`) writes the windows and the clock over Modbus. All three windows give
  05:59 clear, 06:00 set, 07:59 set, 08:00 clear, a 23:00-01:00 window wraps midnight, and no window leaves the bit clear.
  IR 126 bit 8 is the only bit of IR 0-255 that follows the window.
- **Clock and windows only.** The evaluator reads no grid, load or battery state, so the bit means "inside a window", not "the grid is
  carrying the loads". The window edge cases are in [HR 152-157](ac-first.md#behavior).
- **Where it goes next (6000XP):** the caller `sub_0801ad48` copies it to `0x200071d4` bit 4, the counterpart of the 12000XP's
  `0x2000da3a` bit 4.

#### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` cases at `0x0801e9b8…0x0801e9f4`: 121 = `[0x2000ce5c+0x28]` (`0x2000ce84`, same word as IR 13); 122 = `[+0x62]` (`0x2000cebe`); 123 = `[0x2000d6f0+0x1a]`; 124 = `db49<<8 | db51`; 125 = `u32 [0x2000d890]` truncated to 16 bits; 126 = `[0x2000d890] >> 16`.
- **HMI end:** Grid-tab rows `Vgen:` ← `0x2000ce84` raw (fmt 0), `Fgen:` ← `0x2000cebe` ÷10 (fmt 10). Overview `sub_0800b51c` generator branch (IR 77 bit 0 set) prints `+0x28` / `(+0x62 + 5)/10`.
- **Render check** (seeds injected at draw entry): `ce84=2378`, `cebe=5987` → `Vgen: 237.8V`, `Fgen: 59.8Hz`; overview with `d0e6=1` → generator icon, `59.9Hz`, `237.8V`.
- **IR 123 is the same counter in every mode (emulated getter).** `sub_0801deec(123)` was called with
  `0x2000d70a` seeded to 0x1111 and 0x2222 under four states: default; AC input = generator (`d0e6` = 0x21);
  AC Couple active (`d0e6` = 0x24, IR 153 = 5555); generator with import power seeded. IR 123 returned the seeded
  counter every time, and the getter reads no mode byte (`reg_ram_trace.py`: `reads=[0x2000d70a]`). So on the
  12000XP there is no mode in which IR 123 becomes generator power.

#### Where the 18kPV LCD shows IR 123

**As `Pgen`, while AC couple is enabled.** The shadow filler `sub_08033d4c` (`0x08034c90`-`0x08034d04`) builds VP `5056` this way:

1. If HR 179 bit 11 (settings byte `0x200089b7` bit 3, the LCD's Basic › `AC couple` checkbox, see
   [HR 177](#hr-177--generator-power-cap-and-generator-boost)) is set, it copies u32 `0x20009858` (IR 123's RAM) into `0x200098b8`.
   Otherwise it writes 0 there.
2. A value below 1350 (135.0 W) is zeroed.
3. VP `5056` = `0x200098b8` ÷ 10, the same transform as IR 123.

Seeded through the filler and then the serializer (`0x20009858` = 54321): with the gate set, IR 123 = VP `5056` = IR 153 = 5432. With it
clear, IR 123 = 5432 and VP `5056` = 0. 1349 gives VP 0 and IR 123 = 134; 1350 gives 135 on both. A negative source zeroes the VP, and
IR 123 serves the low word (`0xFE0C` for −5000).

**As the grid-block power, on generator input.** The same filler was run with the grid and generator RAM seeded (`0x200099ee` = 2376,
`0x20009a02` = 4999, `0x200099f0` = 2401, `0x20009a04` = 6002, `0x20009858` = 54321) and the AC-input byte `0x20009b25` (IR 77 bit 0) set to
0, then 1 (seed and call as `tools/dwin_vp_trace.py`'s `run()` does):

| AC input | grid icon `5031` | grid V `5034` | grid Hz `5035` | grid-block W `503A` | `Pgen` `5056` |
|---|---|---|---|---|---|
| grid (0) | 0 (pylon) | 2376 | 4999 | Ptogrid + Ptouser | 0, or IR 123 while AC couple is enabled |
| generator (1) | 1 (generator) | 0 | 0 | **5432 = IR 123** | as above |

- With a generator on the GEN port the home page swaps the pylon for the generator icon, blanks the grid voltage and frequency (it doesn't
  show IR 121/122 in their place), and prints the generator power in the grid block's power field.
- **The unit is 1 W.** VP `503A` is the field the [panel photo](../provenance.md#18kpv-panel-photo) shows as `10527W`: whole watts, no decimal.
  IR 123 carries the same number (RAM ÷ 10).
- **`Pgen` agrees.** VP `5056` carries the same number again (IR 153), and a [second panel photo](../provenance.md#18kpv-ac-couple-screenshot)
  shows it as whole `W` too (`1407W`, [IR 153-235](ac-couple-smart-load.md#the-ac-couple-block-on-the-18kpv-home-page-screenshot--lcd-files)).
  The LCD files describe that field as u16 4.1 `kW`, the case in [`docs/31` Q16](../../../31-factory-quirks.md).

#### Generator energy on the 18kPV (IR 124-126)

- **Where:** the words sit inside the grid-import block `0x200084ec` but belong to a separate integrator that shares it. The energy routine
  `sub_0800e0e4` (`0x0800e424`-`0x0800e4ba`) adds Pgen (`0x20009858`, IR 123's RAM) into the accumulator `+0xa8`. Each 0.1 kWh step
  increments u16 `+0x02` (IR 124) and u32 `+0xac` (IR 125/126).
- **Gates:** the AC input is a generator (`0x20009b25` = 1, IR 77 bit 0), **or** `0x200098dc` bit 6 (AC coupling engaged) or bit 7 is set. The
  power must also be above 100 W.
- **Emulated:** one call with the accumulator one tick short of the step moves IR 124 and IR 125 by 1 for Pgen = 500 W under each of the
  three gates. It doesn't move them with every gate clear, or at 90 W. The table is in
  [IR 28-59 › How the 18kPV counters accumulate](energy.md#how-the-18kpv-counters-accumulate-static-trace--emulated).

#### Real-unit monitoring log (12000XP)

> Source: [real-unit monitoring log](../provenance.md#real-unit-monitoring-log). It covers one day,
> 279 samples about 242 s apart, on a unit with no generator. Raw words are the server's
> `genPower` / `eGenDay` / `eGenAll` columns with the Modbus PDF scaling undone. This is
> black-box evidence and doesn't count towards the ratings.

It confirms the getter trace: on a real 12000XP, IR 123-126 aren't generator power or energy.

- ✅ **IR 123 is an uptime-seconds counter.** It changes on every sample. Each step equals
  the wall-clock gap between samples within ±2 s (the server's timestamp jitter); that held for
  all 278 gaps. It wraps at 65536 partway through the day. So the counter is
  **black-box timed on real hardware**.
- ✅ **IR 124 is two status bytes, not an energy count.** The low byte (config-flash writer
  per-slot failure bits) is `0x00` all day. The high byte (USART2 frame byte) takes three
  values: `0x05` on-grid, `0x09` from soon after the battery reached 100%, and `0x07` once the
  unit went off-grid. Its meaning is still open.
- ✅ **IR 125 is the low half of `0x2000d890`.** It reads `0x3CC1` all day (bits 0, 6, 7 and
  10-13). Bit 10 (version OK) and bit 13 (DSP-link health) are set, as expected on a healthy unit.
- ✅ **IR 126 is the high half of `d890`, a status word.** On this unit, bits 2 and 4 are always
  set (`0x0010` is the quiescent value the emulator shows). Bit 8 (AC-First active, `d890`
  bit 24) is set from the first sample, just after midnight, until 16:57. It is clear from
  17:01, the sample where the unit went off-grid. Two more bits move, but their meaning is
  **inferred only** (one day, no trace):

  | IR 126 | from | what changed on the unit |
  |---|---|---|
  | `0x0114` (bits 2, 4, 8) | 00:01 | on-grid, idle battery, SOC 88% |
  | `0x0194` (+ bit 7) | 09:01 | AC charging begins (Prec about 5.6 kW) |
  | `0x01D4` (+ bit 6) | 09:37 | AC charging stopped: SOC reached 100% |
  | `0x0054` (bits 7 and 8 cleared) | 17:01 | unit switched to off-grid, though grid voltage stayed present |

  Bit 7 stays set after charging stopped at 09:37 and clears together with bit 8 at 17:00. So it
  tracks a window more than the charging itself, maybe the AC-charge time window (HR 68-73). Bit 6
  looks like a battery-full / charge-complete flag. Both need the HR 68-73 / HR 152-157 settings
  (not in the log) and a trace to settle.

#### Where the Modbus PDF is wrong

- **IR 123-126 on the 12000XP:** the Modbus PDF says generator power and energy; the getter serves a seconds counter, two status bytes and
  a flag word, and a real unit's log agrees with the getter. **IR 125/126 on the 6000XP** are a flag word too.

#### Names and terminology

- Modbus PDF `GenVolt`/`GenFreq`, HMI/LCD `Vgen`/`Fgen` and 12000XP manual "generator voltage/frequency" are the same fields.
- IR 121 duplicates IR 13 (Modbus PDF `VacS`) on the 12000XP; see [grid](grid.md).
- **IR 123 (18kPV):** Modbus PDF `GenPower` and LCD `Pgen` mean the same. AC-coupled PV enters through the GEN port (18kPV manual p.28),
  which fits. Which of generator or AC-coupled input the RAM carries isn't proven.

### HR 194-198 — generator charge settings

#### Labels by source (HR 194-198)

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

#### The generator-charge start/stop gate (T16)

The start/stop decision is **ARM-evaluated** (not left to the DSP): the factory
evaluator `sub_08035050` latches a "charge from generator now" verdict with a
**voltage hysteresis in the charge direction** — start when the battery is low, stop
when it is high — the mirror of the discharge gate ([`HR064-089`](..)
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

#### The SOC sibling (GenChargeType = 1)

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
[`src/sched/gen_charge.c`](../../../../src/sched/gen_charge.c)
([`inv/gen_charge.h`](../../../../include/inv/gen_charge.h)):
`inv_gen_charge_volt_gate()`, `inv_gen_charge_soc_gate()`, and
`inv_gen_charge_permit()` which selects between them on HR 120 bit 7. The caller holds
the latch and supplies the bank voltage / SOC, the thresholds and the `stop_ok`
confirmation.

#### Two output request flags (the combine tail)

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
d9ca writers touch bits 1/2 or bulk-reset). So the AC-transfer enable in [`docs/18`](../../../18-power-path-relays.md) (its
"ARM-local enable d9ca bit 3 provenance" question, T14) asserts because the generator is charging.

**What `da3a` bit 13 is.** `0x2000da3a` is the **generator-charge
status/command word**: its bits are assembled across `sub_08035050` (bit 3 → `d9ca`
bit 3 primary; bit 13 shadow) and `sub_08035474` (bits 4 and 6, `orr #0x10`/`#0x40`),
and the word is **mirrored to the Modbus input registers** — [`docs/25`](../../../25-modbus-register-spaces.md)
traces `da3a` bit 4 → telemetry → **IR 126 bit 8**. So the shadow gate's `da3a`
bit 13 is a *reported* "secondary (more-eager) gen-charge request" status bit exposed
to the monitoring portal, **not** a quick-start timer. (The 07-series quick-start /
warm-up / cool-down **timers** are separate — their menu strings and settings-menu
slots are pinned in [`docs/11`](../../../11-12000xp-revisions.md) §"Located: the
generator-timer strings".)

**Our shadow gate (T16)** is pure and oracle-pinned: `inv_gen_charge_volt_shadow()` / `inv_gen_charge_soc_shadow()`
(verdicts `0x2000dbbe`/`0x2000dbbf`), start = `(v < start_v) || (wide && v+30 < end_v)`,
plain stop `!(v >= end_v)`, where `wide` = `bank+0xbc` bit 31. A verified property: with
the **default** gen thresholds (start 464 / end 480, i.e. end < start+30) the widened
band collapses inside the normal start, so `wide` is **inert** — it only adds a start
region when `end_v > start_v + 30`.

**Not traced:** which Modbus **IR bit** `da3a` bit 13 lands on (it is in the `da3a`→telemetry mirror, like bit 4 → IR 126
bit 8), and the exact trigger for `bank+0xbc` bit 31 from the DSP.

#### Trace evidence (12000XP, HR 194-198)

- **Modbus end:** `sub_0801d48c` HR 194/195 → `0x2000c908/90a` (u16 raw), HR 196/197 → bytes `0x2000c90c/90d`, HR 198 → `0x2000c90e` **÷ 10** (`sdiv #10`; probe `0x1234 → 0x01d2`).
- **HMI end:** editors `sub_08009120` / `sub_08009168` (volt start/end, 1 dp, cross-bounded), `sub_080091ac` / `sub_080091ec` (SOC start/end), `sub_08009d18` (current, divisor 10, dynamic max from `0x2000d0e4+0x18` = `0x2000d0fc`, read as 2500 after the HMI-harness boot).
- **Render checks** (Settings › Charge p3/4, keys `PA11,PC9,PA11,PA8,PA8,PA11,PA8,PA8`): seeded `c908=437, c90a=562, c90c=23, c90d=87, c90e=345, c905=12345` with HR 120 = `0x10` → `Use Vol`, `34A`, `43.7V`, `56.2V`, `Max. Gen Input Power: 12345W`; with HR 120 = `0x90` → `Use SOC`, `34A`, `23%`, `87%`.

#### Names and terminology (HR 194-198)

- **HR 198:** the Modbus PDF's `MaxGenChgBatCurr`, the 12000XP's `Gen Charge Bat Current` and the 18kPV's
  `Charge current limit(A)` (generator section) are the same setting.
- **HR 177 boot value:** the stored default-boot screen crawl shows `Max. Gen Input Power: 0W`, while the boot register read
  gives 15000, the 12000XP manual's default. The HMI clamps the value to the runtime limit `0x2000d0f2`, which a later
  HMI-harness boot reads as 15000, so the 0 W crawl looks stale.

#### Conflicts

- **12000XP HR 194 range:** the HMI editor and the manual allow up to 57.0 V, and so does a Modbus write once HR 195 is that high. The Modbus PDF stops at
  52.0 V. (We once gave 51.9 V as the write limit: T24 tried 520 only with HR 195 at its default, 48.0 V.)
- **12000XP HR 196 = 0:** the manual and the Modbus PDF give 0-90 %, but the Modbus write refuses 0 (T24).

### HR 177 — generator power cap, and generator boost

#### Labels by source (HR 177)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 177 GenRatePower | Modbus PDF p.25 | `GenRatePower` | generator rated power, W |
|  | 12000XP HMI | `Max. Gen Input Power:` Settings › Charge p3/4 | editable, whole watts, 500 W steps |
|  | 12000XP manual p.57 (Fig 14.24) | `Max. Gen Input Power` | caps generator draw (to 90 % of its rating); 15000 W in the figure |
|  | 18kPV LCD | `Gen rated power(kW)` generator page (p50) | editable, 0.1 kW |
|  | 18kPV manual p.49; LCD Menu Map p.10, p.17 | `Gen Rated Power(kW)` | generator's rated output in kW; the text calls it the generator peak-shaving power |
|  | 6000XP LCD | setting 18 `GEN nnnn` | whole watts |
|  | 6000XP manual p.45 | setting 18 `Max Generator Input Power` | 0-7369 W, default 7369 |
|  | Monitor Center: 12000XP manual §16.3 p.69; 6000XP manual v1.1.7 p.20, p.23, v1.6.3 p.25, p.30 | `Max. Generator Input Power(W)` | caps the power taken from the generator (90 % of its capacity); 0-15,000 W (12000XP) or 0-7,370 W (6000XP) single, 0-65,534 W parallel |
|  | Monitor Center Overview p.24, p.38, p.39; 18kPV manual v2.4.2 p.45, p.51 | `Gen Rated Power(kW)` | battery charge power is limited from the measured load and the generator's power limit |

| field | our description vs the Monitor Center |
|---|---|
| HR 177 GenRatePower | corrects: the Overview's kW holds only for the 18kPV; the 12000XP and 6000XP serve watts. Adds: per-model range |

#### No generator over-limit check on the XPs

`tools/genlimit_xp.py` boots each factory image under its RTOS and keeps the DSP telemetry showing a generator on the AC input
(IR 77 bit 0 = 1; IR 27 carries the generator's power). With HR 177 = 1000 W it logs every read of HR 177, of its
parallel-sync copy and of IR 27's RAM, and watches IR 60-63. Emulated, on both models:

- **Same result over and under the limit.** 5000 W and 500 W give the same readers and the same fault and warning words, over
  72 s in state `0x10` and 66 s in state `0x11`. The only bits that appear are the harness's missing links (fault 0,
  warning 0) and warning bit 6, set from the start.
- **What reads HR 177 in those runs:** only the parallel-settings sync (12000XP `sub_080243c0` @`0x0802464c`/`0x0802468c`,
  copy at `0x2000d35a`; 6000XP `sub_0801e7a0` @`0x0801ea28`/`0x0801ea68`, copy at `0x20006da6`). Static search adds the
  screen, the sanitizer and the Modbus getter and writer. None of them looks at power.
- **The limiting is the DSP's** ([next section](#what-the-xp-dsps-do-with-hr-177)). Both send HR 177 in config block 3 @`0x19`.
- **Warnings the DSP could still raise:** warning bits 10-31 are relayed from its frames on the 12000XP. Bit 10 is unnamed on
  the XPs: the 12000XP HMI has the placeholder `WarnCode10`, and both manuals skip code 10. The nearest named one is W028,
  inverter / EPS overload, which is about the output, not the generator.
- **Not covered:** other inverter states, and real hardware.

#### What the XP DSPs do with HR 177

Images `CEAA-xx09_vE_260113` (12000XP) and `CCAA-xxxx12_dsp_251010_3` (6000XP), decompiled in Ghidra
([setup](../../../56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used)). The two do the same thing. The DSP's own functions were
then run in Ghidra's C28x emulator, from the ARM's block 3 to the resulting power (`tools/ghidra/EmuGenLimit.java`).

| step | 12000XP | 6000XP |
|---|---|---|
| block 3 parser; HR 177 stored (DSP default 7370) | `FUN_00092f59` → `0xae1d` | `FUN_003ee572` → `0x9b13` |
| per-unit copy: ÷ the parallel unit count | `FUN_00096e38` → `0xb30b` | `FUN_003f1e9e` → `0x9c53` |
| 1. AC-charge power cap | `FUN_0009a32e` | `FUN_003f228b` |
| 2. inverter output controller | `FUN_000980a1` | `FUN_003f237c` |
| 3. battery power command | `FUN_0009740a` | `FUN_003f278d` |
| "generator is the AC source" bit | `0xadc1` bit 3 | `0x9ac4` bit 8 |
| Generator Boost, HR 179 bit 8 (block 0 @`0x1b` bit 7) | `0xae04` bit 15 | `0x9b05` bit 15 |

Those three are the only readers of the per-unit copy. The stored value's other readers are the parser's change check, the
parallel sync and the telemetry echo. None of them raises a warning or fault.

1. **AC charging, always on.** With a generator as the source, charge power ≤ **95 % of HR 177 − load** (`HR 177 × 19 / 2` in
   0.1 W), and at most 15 kW on the 12000XP or 7 kW on the 6000XP before the load is taken off. At or above 95 % load,
   charging stops. Emulated at HR 177 = 5000: 4750 W with no load, 2750 W at 2000 W, 0 W at 6000 W.
2. **Total generator power, only with Generator Boost on.** The controller adds inverter power (battery or PV) until the
   generator is back at HR 177 (100 %, plus the HR 119 CT offset). Emulated with a 6000 W load and HR 177 = 3000:
   generator 3000 W and inverter 3000 W with boost on; **generator 6000 W and inverter 0 W with boost off**.
   It also needs a battery voltage of 40-60 V to have been seen (`0xb2c0` / `0x9c07` bit 0) and status bit 5 of
   `0xadd2` / `0x9ad2`, which looks like the end of a start-up ramp; with either clear the generator carries everything.
   One more status bit (`0xadd3` / `0x9ad3` bit 8, not named) turns it off when set. It runs in states `0x04` and `0x10`.
3. **Battery command.** `FUN_0009740a` / `FUN_003f278d` compute the matching battery power from the same balance, in state
   `0x10` (static only).
- **The manuals say 90 %** (12000XP p.57, 6000XP v1.6.3 "Max. Generator Input Power"); the code uses 95 % for charging and 100 %
  for boost.
- **Limits of this trace:** the emulation holds the other limits (battery current, ratings) open and models the AC side as
  "generator = load − inverter output". It shows the control targets, not dynamics or a real unit's accuracy. Other DSP
  versions, including `CCAA-xxxx15`, were not checked.

#### Boot values (12000XP)

- **HR 177:** an early unseeded crawl showed `Max. Gen Input Power: 0W` while the register read 15000, because the HMI clamps to
  the runtime maximum `0x2000d0f2`, which was 0 in that run. A later boot reads 15000 there. It isn't a register difference.

#### Conflicts (HR 177)

- **HR 177's unit on the 18kPV:** the EG4 manuals and the LCD say kW; the LuxPower LXP-LB-US 12K manual (UM-LXPUS02001E01,
  2025-10-11, PDF p.39) says `Gen peak shaving power(W)`. The firmware's arithmetic settles it as 0.1 kW.

### HR 237 — generator cool-down

#### Labels by source (HR 237)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 237 GenCoolTime | 12000XP HMI | `Gen Cool Time:` Charge p3 | 0.1 min, 1 dp (`4.2Min` from 42) |
|  | 18kPV manual v2.4.2 p.45, p.51 | `Generator Cool-Down Time (Min)` | how long to let the generator cool before it is used again |
|  | Monitor Center Overview p.24, p.38, p.39 | `Generator Cool-Down Time(Min)` | p.24 and p.39: a rest period before the generator's output is taken again; p.38: how long the generator runs unloaded after the battery hits its stop point, before shutdown |
|  | Monitor Center: 18kPV manual v2.4.2 p.45, p.51 | `Generator Cool-Down Time (Min)` | the rest period before the generator output is re-engaged |

| field | our description vs the Monitor Center |
|---|---|
| HR 237 GenCoolTime | adds: the 0.1 min scale; the Overview gives two different meanings (p.24/p.39 vs p.38), and the 18kPV follows the first |

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

#### Names and terminology (HR 237)

<a id="generator-cool-down"></a>

#### Generator cool-down (HR 237)

**Every model scales it the same way: one count is 6 s (0.1 min).**

| model | where the timer runs | scale |
|---|---|---|
| 12000XP (`ceaa-07xx`) | ARM `sub_0801887c`, limit `0x2000d954`, counter `0x2000d95c` | HR 237 × 300 ticks of 20 ms |
| 6000XP (`ccaa-xx12xx`; same code in `ccaa-xx15xx`) | ARM @`0x0801190c`, limit `0x2000725c`, counter `0x20007264`; not pushed to the DSP | HR 237 × 300 ticks of 20 ms |
| 18kPV (`FAAB-1Bxx` + DSP `FAAB-xx1C`) | DSP `0x83878`, value `0x11737`, counter `0x10056` | HR 237 × 60 000 ticks of 100 µs |
| XR 60 (`FCAA-07xx` + DSP `FCAA-xx09`) | DSP `FUN_0000bf43`, value `0x12b3f`, counter `0x11b28` | HR 237 × 60 000 ticks of 100 µs |

**The 18kPV sequence.** The ARM starts and stops the generator; the DSP applies HR 237.

1. **Stop condition met.** `sub_080130dc` sees SOC or voltage reach the end limit and sets `0x200098dd` bit 4 (@`0x080133e4`). It
   goes to the DSP as config block 5 byte `0xb` bit 4 and lands in `0x11544` bit 9.
2. **Unloaded run.** The DSP sets `0x1034a` bit 10 (@`0x83871`, if its own inverter-ready checks pass), and its AC-input check
   `FUN_00090382` then reports the input as not usable. Once the inverter's state shows it off the input (`0x20009aff` bits 6-7), the
   ARM counts a fixed 6000 ticks (2 min, @`0x080134ea`), ends the generator run and clears the bit.
3. **Hold.** From that moment the DSP counts HR 237 × 60 000 ticks before it clears `0x1034a` bit 10. Until then it won't take the
   AC input, so a generator that is still spinning down isn't picked up again.

So on the 18kPV HR 237 is the **rest before the input is used again**, the meaning in the 18kPV manual and the Overview's p.24 and
p.39. The unloaded run (Overview p.38) exists too, but its 2 min are fixed.

- **Value path:** block 3 byte `0x20` (`tools/dsppush18k.py 237=1,3`), stored by the DSP parser `FUN_000966c1` @`0x969f5`, which
  raises anything under 4 to 4. So writes of 1-3 act as 0.4 min.
- **Tick:** `0x83878` is in the routine loaded at `0x837ae` that runs from RAM `0xbfae`. The ePWM1 interrupt calls it on every second
  pass (toggle `0x10029`). TBPRD is 1500, up-down, one interrupt per period, on a 60 MHz ePWM clock: 20 kHz, halved to 10 kHz. The
  120 MHz system clock behind that is the one the firmware passes to its own timer setup.
- **Tick on the XR 60:** the same arrangement. The ePWM1 interrupt `FUN_0000d7f0` runs the routine on every second pass (toggle `0x11af4`),
  with TBPRD 1500, up-down, on SYSCLK / 2. SYSCLK is 120 MHz: it makes the DSP's own serial dividers come out at 9600 and 38400 baud.
- **When the hold applies:** the check uses the flag with Micro-grid on (HR 110 bit 2) or with `0x10be9` bit 15 set, which looks
  like "input is the generator port" (inferred).
- **Other DSP builds:** `Para375` xx1C has the same code at `0x83879`, and `Para375` xx27 has the same timer at `0x83921`. It wasn't
  found by pattern in xx17 or xx18, which weren't followed further, although the release notes introduce the setting in FAAB-1818.
- **The XPs** run the same pair of timers in the same order: a fixed 6000 ticks, then HR 237. What each phase holds off isn't traced
  there, so the 18kPV reading is likely but not shown for them.
- **Method:** static Ghidra decompile and disassembly (setup as [docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used)). The auto-analysis leaves
  `0x837ae` undisassembled; `tools/ghidra/Gaps.java` recovers it. No DSP was emulated and no unit was timed.

#### Conflicts (HR 237)

- **HR 237, two meanings:** the Overview gives a rest period before the generator's output is taken again (p.24, p.39), and
  how long the generator runs unloaded before shutdown (p.38). The 18kPV trace settles it as the rest
  ([trace](#generator-cool-down)); on the XPs it is still open.
- **HR 237 on the 12000XP, range:** the HMI editor allows 0-999 (99.9 min), but the value is served from a single byte, which
  holds at most 255.

### IR 195-196 — generator leg voltages

#### Labels by source (IR 195-196)

The Modbus PDF is silent on every register here, so no row cites it.

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 195 GenVoltL1N | 6000XP LCD | area 8 (grid/generator) page 4 of 9 | register × 0.1, whole volts |
|  | 6000XP manual p.38 | `Gen1 Voltage` (LCD area 8 cycle) | generator leg 1 voltage |
| IR 196 GenVoltL2N | 6000XP LCD | area 8 (grid/generator) page 5 of 9 | register × 0.1, whole volts |
|  | 6000XP manual p.38 | `Gen2 Voltage` (LCD area 8 cycle) | generator leg 2 voltage |

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

### IR 121-126 — generator telemetry

- **IR 124-126 on the 18kPV (no test yet):** the Egen gates are reproduced by `tools/emu18k_power.py steps`.
- **IR 122 (Fgen):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`gen_freq`), asserted by `test_safety_cpu_telemetry_reaches_modbus`.
- **IR 126 bit 8 (AC-First active), 12000XP and 6000XP:** [`test_timewindow.py`](../../../../tests/test_timewindow.py) `test_acfirst_factory_matches_spec` (profiles `ceaa07`, `ccaa12`, `ccaa15`): the factory evaluator alone, every window vector.
- **IR 126 bit 8 (AC-First active):** [`test_arm_sim.py`](../../../../tests/test_arm_sim.py) `test_modbus_acfirst_window_tracks_rtc` — the only externally observable AC-First signal, swept across the window edges vs the RTC.
- **IR 121 (Vgen):** the live mirror of IR 13 — [`test_arm_sim.py`](../../../../tests/test_arm_sim.py) `test_gen_volt_mirrors_grid_s` feeds a USART2 tag-2 frame and asserts IR 121 == IR 13 == the fed grid_s, on **both** images (factory oracle + ours).
- **IR 123 / 124 / 125 (Modbus PDF GenPower, Egen day/all; on ceaa-07xx a seconds counter, two status bytes, and the low half of `d890`):** _no focused test; a parity test should target the real sources named in the correction above — test welcome._

### HR 194-198 — generator charge settings

- **HR 196 and the start contact, 12000XP App 0x05-0x07:** [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py)
  `test_generator_starts_with_*`: in an outage, with HR 120 bit 7 = 1 and HR 196 = 50, no start at 60 % and a start at 40 %. **Factory images only.**
- **Generator-charge start/stop gate (T16):** the voltage hysteresis above (HR 194
  start-V → settings `+0xac`, HR 195 end-V → `+0xae`; start when `v < start_v`, stop
  when `v >= end_v` **and** `stop_ok`) **and** its SOC sibling (HR 196 start-SOC →
  `+0xb0`, HR 197 end-SOC → `+0xb1`). The factory blocks `0x08035086…0x080350dc`
  (verdict `0x2000dbc0`) and `0x08035198…0x080351de` (verdict `0x2000dbc1`) are driven
  in isolation on the canonical 07 image and checked against the shared spec in
  [`test_gen_charge.py`](../../../../tests/test_gen_charge.py) `test_factory_matches_spec`
  / `test_factory_soc_matches_spec` / `test_factory_stop_needs_confirm` (`VECTORS`,
  `SOC_VECTORS` + the `stop_ok` DSP-confirm bits in
  [`gen_charge_contract.py`](../../../../tests/gen_charge_contract.py)). Our pure
  `inv_gen_charge_volt_gate()` / `inv_gen_charge_soc_gate()` / `inv_gen_charge_permit()`
  are held to the **same** vectors by the toolchain-free host test
  [`test_gen_charge.c`](../../../../tests/test_gen_charge.c) (parity by contract). The
  **shadow** pair (`0x080350dc…`/`0x080351de…`, verdicts `0x2000dbbe`/`0x2000dbbf` →
  `da3a` bit 13) is covered the same way: `test_factory_shadow_matches_spec` +
  `test_factory_shadow_wide_inert_at_default_thresholds` (`SHADOW_V_VECTORS` /
  `SHADOW_S_VECTORS`) vs our `inv_gen_charge_volt_shadow()` /
  `inv_gen_charge_soc_shadow()`.
- **DSP config-push (T10/T25):** the generator-charge parameters are packed into the ARM→DSP config frame, **block 6**: HR 194 start-V → `0x1d` (BE16, 0.1 V, clamped < end-V), HR 195 end-V → `0x1f` (BE16, 0.1 V), HR 196 start-SOC → `0x21` (u8 %), HR 197 end-SOC → `0x22` (u8 %), HR 198 max-charge-curr → `0x23` (BE16, A→0.1 A). Differentially pinned (single-write, fresh captures) and reproduced byte-for-byte by our firmware, verified ours==factory in [`test_dsp_push.py`](../../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH` in [`dsppush_contract.py`](../../../../tests/dsppush_contract.py)); see the [HR→push matrix](../../ARM-USART3-DSP/hr-push-matrix.md) and [block-03_06](../../ARM-USART3-DSP/block-03_06-gridcharge-slots.md).
- **Write validation (T24/T24b):** the whole-HR sweep
  ([`test_wrsem_sweep.py`](../../../../tests/test_wrsem_sweep.py) /
  [`wrsem_expected.py`](../../../../tests/wrsem_expected.py)) pinned the factory's enforced
  ranges — HR 194 `384-519` (rejects the spec's 520), 195 `480-590`, 196 `1-90`
  (rejects 0), 197 `20-100`, 198 `≥1` one-sided (rejects 0, accepts above the spec's
  60); ours replicates them (host boundaries in
  [`test_settings_validate.c`](../../../../tests/test_settings_validate.c)).

### HR 177 — generator power cap, and generator boost

- HR 177: no test yet; `tools/genlimit18k.py` and `tools/genlimit_xp.py` are hand-run probes.

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): HR 256-259 were added, and HR 196-198 and 237 on the XR 60 went from medium to high.

### IR 121-126 — generator telemetry

- 2026-12: IR 123-126 were split into one row per meaning. The 12000XP's IR 123 went from conflict to medium as `UptimeSeconds`, and
  its IR 124-126 and the 6000XP's IR 125-126 from conflict to low as `StatusBytes` and `ArmFlags`. The evidence didn't change: the
  conflict was only with the Modbus PDF's name, which now has its own rows.
- 2026-12: IR 126 bit 8 became a field of its own, high by user override on the 12000XP and 6000XP. The 6000XP was traced for it; its
  IR 125 and 126 went from low to conflict, as they are a flag word there too.
- 2026-12: IR 121, IR 122 on the 18kPV went from medium to very high. The names rose with the older manual revisions' Data › Grid figure,
  and the units with the LCD Menu Map.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): IR 124, IR 125, IR 126 on the 18kPV went from medium to high.
- 2026-12: IR 121 on the 6000XP went from medium to very high, by ARM-parity rule A.
- 2026-12, **corrected:** IR 124-126 on the 18kPV were described as not generator energy, and IR 124 and 125 rated low. They are the GEN-port
  energy.
- IR 123's unit on the 18kPV was a conflict, the open `Pgen` case of [docs/31 Q16](../../../31-factory-quirks.md), until the generator-mode home
  page settled it at 1 W.
- **Corrected:** IR 123's RAM on the 18kPV was said not to be what the LCD's `Pgen` shows. It is, through a gated copy.
- **Corrected:** IR 123-125 on the 12000XP were described as ARM-computed generator power and energy, with IR 125 a persisted accumulator read
  back from config flash and IR 126 only doubling as a status word. The getter disassembly showed a seconds counter and status words.
- **Corrected:** IR 121 was noted as only sharing a source with VacS, by inference; a fed frame proved the live mirror.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): IR 123's evidence on the 18kPV went from medium to high, so its user override was retired.

### HR 194-198 — generator charge settings

- 2026-11-08: the shadow gates were reimplemented in our firmware (T16).
- 2026-12: the GridBOSS section was added.
- 2026-12, GridBOSS: HR 198's unit went from medium to high on an owner's before-and-after reading.

### HR 237 — generator cool-down

- 2026-12, **corrected:** HR 237 on the 18kPV went from low to high. This file called the 18kPV manual silent; v2.4.2 names the setting
  on p.45 and p.51. The DSP trace added the scale and the meaning.
- 2026-12: HR 237 on the 6000XP went from low to high by user override.
- 2026-12, **corrected:** HR 237 on the XR 60 is in 0.1 min, not whole minutes. The first reading took the DSP's 100 µs tick for 1 ms.

### IR 195-196 — generator leg voltages

- 2026-12: IR 195 and 196 got the names `GenVoltL1N` and `GenVoltL2N`. On the 12000XP they went from low to high by parity with the
  6000XP; on the 6000XP they are now marked traced, which had waited only for a name.
