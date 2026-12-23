# HR 224-255 — charge limits, generator cool-down, fans 3-5 and other settings past the Modbus PDF

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

HR 199-223 are in [HR199_223-beyond-spec](HR199_223-beyond-spec.md).

⚠️ **On a GridBOSS, HR 224-322 are the smart-port settings** ([GB-HR224_322](GB-HR224_322-smart-ports.md)), nothing like the
fields below. Check the device type before you write any of them.

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 224 | HoldWord224 | Unknown setting 224 | A holding register of unknown meaning. The name is ours. **12000XP:** A runtime word. What a write does isn't known. **18kPV:** Refuses every write. **6000XP:** Refuses every write. | firmware trace |
| HR 225 | HoldWord225 | Unknown setting 225 | A holding register of unknown meaning. The name is ours. **12000XP:** A stored setting. **18kPV:** Stores any word. **6000XP:** Stores any word. Nothing reads it. **XR 60:** Stores any word. | firmware trace |
| HR 226 b2 | GridCTConnection | Grid CT connected | Says that a current transformer measures the grid connection. **12000XP:** Shows the CT ratio and direction rows on the screen. In a parallel system it also makes the units share their CT readings (DSP code, not run). **18kPV:** Stored. No screen shows it. **6000XP:** Setting 23 on the screen. | HMI trace |
| HR 226 b3 | RunWithoutGrid | Run without grid | For a system with no AC input. **12000XP:** No screen shows it. **18kPV:** What it does isn't traced. **6000XP:** No screen shows it. **XR 60:** While on, warnings 16-18 are kept out of IR 63. | HMI trace |
| HR 226 b4 | NPEConnectInner | Neutral-ground bond | Turns the internal bond between neutral and ground on or off. It is a fixed bond, by the manuals. **18kPV:** Stored. No screen shows it. **6000XP:** The factory restore leaves it off. The v1.7.3 manual gives Enable as the default, the LuxPower manual Disable. | HMI trace |
| HR 226 b15 | GenQuickChargeStart | Generator quick charge, start | A command or state flag. What it starts isn't traced. **12000XP:** Read from a runtime byte that the screen and the firmware both write, not from a stored setting. **18kPV:** Stored. No screen shows it. **6000XP:** Stored. No screen shows it. | firmware trace |
| HR 227 | SystemChargeSOCLimit | System charge limit, SOC | Charging stops at this SOC, whatever the source, when it goes by SOC. 101 means no limit. **12000XP:** Whether the limit is held isn't traced. **18kPV:** No screen shows it. **6000XP:** Setting 36 on the screen. Whether the limit is held isn't traced. **XR 60:** Charging starts again 5 points below it. | HMI trace |
| HR 228 | SystemChargeVoltLimit | System charge limit, voltage | Charging stops at this battery voltage, whatever the source, when it goes by voltage. **12000XP:** Whether the limit is held isn't traced. **18kPV:** No screen shows it. **6000XP:** Setting 36 on the screen. Whether the limit is held isn't traced. **XR 60:** Used with HR 179 bit 9 set. Charging starts again 2.0 V below it. | HMI trace |
| HR 229 | HoldWord229 | Unknown setting 229 | A holding register of unknown meaning. The name is ours. **12000XP:** A stored setting. **18kPV/XR 60:** Not served. | firmware trace |
| HR 232 | PeakShavingPower2 | Grid peak shaving, power 2 | The most power to take from the grid while peak shaving, set 2. **18kPV:** Refused unless HR 179 bit 7 is set. How the limit is held isn't traced. **XR 60:** Refused unless HR 179 bit 7 is set. **12000XP/6000XP:** Not served. | HMI trace |
| HR 234 | HoldWord234 | Unknown setting 234 | A holding register of unknown meaning. The name is ours. **12000XP:** A runtime word. **18kPV:** Refuses every write. | firmware trace |
| HR 237 | GenCoolTime | Generator cool-down time | How long to leave the generator's input alone after a run has ended. A fixed unloaded run of 2 minutes comes before it. **12000XP:** The screen goes to 99.9 min, but only one byte is stored. What each timer holds off isn't traced. **18kPV:** Values under 4 act as 4 (0.4 min). Needs release FAAB-1818 or later. No screen shows it. **6000XP:** No screen shows it. What each timer holds off isn't traced. **XR 60:** Values under 4 act as 4 (0.4 min). | HMI trace |
| HR 246 b0 | Fan3Slope | Fan 3 custom limit, enable | Holds fan 3 to its speed limit. While it is off, the limit is 100 %. **12000XP:** The fan task never reads it, and no screen shows it. **18kPV/6000XP/XR 60:** Not served. | firmware trace |
| HR 246 b1-7 | Fan3MaxSpeed | Fan 3 speed limit | The highest speed of fan 3, while its custom limit is on. **12000XP:** As its enable bit: no effect. HR 246 is refused unless both of its bytes hold a speed of 10-100 %. **18kPV/6000XP/XR 60:** Not served. | firmware trace |
| HR 246 b8 | Fan4Slope | Fan 4 custom limit, enable | Holds fan 4 to its speed limit. While it is off, the limit is 100 %. **18kPV/6000XP/XR 60:** Not served. | HMI trace |
| HR 246 b9-15 | Fan4MaxSpeed | Fan 4 speed limit | The highest speed of fan 4, while its custom limit is on. **12000XP:** HR 246 is refused unless both of its bytes hold a speed of 10-100 %. **18kPV/6000XP/XR 60:** Not served. | HMI trace |
| HR 247 b0 | Fan5Slope | Fan 5 custom limit, enable | Holds fan 5 to its speed limit. While it is off, the limit is 100 %. | HMI trace |
| HR 247 b1-7 | Fan5MaxSpeed | Fan 5 speed limit | The highest speed of fan 5, while its custom limit is on. **12000XP:** Only the low byte of HR 247 is checked and stored. | HMI trace |
| HR 253 | RecoveryThresholdSOC | Discharge recovery margin, SOC | How far the SOC must rise above the discharge cut-off before discharging starts again. It isn't the Modbus PDF's BatLowBackSOC (HR 165). **12000XP:** The manual gives a margin of 5 %. **6000XP:** The manual gives the same 10 % as a fixed margin, not as a setting. **XR 60:** Changing it changed nothing. **18kPV:** Not served. | HMI trace |
| HR 254 | RecoveryThresholdVolt | Discharge recovery margin, voltage | How far the battery voltage must rise above the discharge cut-off before discharging starts again. It isn't the Modbus PDF's BatLowBackVoltage (HR 163). **12000XP:** The manual gives a margin of 2 V. **6000XP:** The manual gives the same 3 V as a fixed margin, not as a setting. **XR 60:** Its limits look like a percentage, not a voltage. Changing it changed nothing. **18kPV:** Not served. | HMI trace |
| HR 255 | HoldWord255 | Unknown setting 255 | A holding register of unknown meaning. The name is ours. **12000XP:** A runtime byte. **6000XP:** A runtime byte. Refuses every write. **18kPV/XR 60:** Not served. | firmware trace |
| HR 230-231 | — | unnamed | Nothing names it. **12000XP/6000XP:** Not served. **18kPV/XR 60:** Not assessed. | firmware trace |
| HR 233 | — | unnamed | Nothing names it. **12000XP/6000XP:** Not served. **18kPV/XR 60:** Not assessed. | firmware trace |
| HR 235-236 | — | unnamed | Nothing names it. **12000XP/6000XP:** Not served. **18kPV/XR 60:** Not assessed. | firmware trace |
| HR 238-245 | — | unnamed | Nothing names it. **12000XP/6000XP:** Not served. **18kPV/XR 60:** Not assessed. | firmware trace |
| HR 248-252 | — | unnamed | Nothing names it. **12000XP/6000XP:** Not served. **18kPV/XR 60:** Not assessed. | firmware trace |

## Behavior

- **The Modbus PDF's holding table ends at HR 198,** so the field names here are ours, from the HMI and LCD labels, and no
  field can rate very high.
- **Some fields exist on one model only:**

  | fields | 12000XP | 18kPV | 6000XP |
  |---|---|---|---|
  | HR 232 (peak-shaving power 2) | — | served | — |
  | HR 246, 247 (fans 3-5) | served | — | — |
  | HR 253, 254 (recovery threshold) | served | — | served |

- **Fan bytes** (HR 246, 247) use HR 178's format: bit 0 = slope enable, bits 1-7 = max speed %
  ([HR176_180](HR176_180-power-caps-fans-FunctionEn2.md#field-layout)).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 224 | HoldWord224 | — | 1 | 0 | no | low | (0) |
| HR 225 | HoldWord225 | — | 1 | 0 | no | low | (0) |
| HR 226 b2 | GridCTConnection | bool | — | — | yes | high | HMI 0-1; Modbus 0-1 (0) |
| HR 226 b3 | RunWithoutGrid | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b4 | NPEConnectInner | bool | — | — | yes | high | HMI 0-1; Modbus 0-1 (0) |
| HR 226 b15 | GenQuickChargeStart | bool | — | — | no | medium | HMI 0-1; Modbus 0-1 (0) |
| HR 227 | SystemChargeSOCLimit | % | 1 | 0 | yes | high | HMI 10-101; Modbus 10-101 (101) |
| HR 228 | SystemChargeVoltLimit | V | 0.1 | 1 | yes | high | HMI 400-595; Modbus 400-595 (595) |
| HR 229 | HoldWord229 | — | 1 | 0 | no | low | (360) |
| HR 232 | PeakShavingPower2 | — | — | — | no | n/a (not served) | — |
| HR 234 | HoldWord234 | — | 1 | 0 | no | low | (0) |
| HR 237 | GenCoolTime | min | 0.1 | 1 | yes | high | HMI 0-999; Modbus 0-255 (0) |
| HR 246 b0 | Fan3Slope | bool | — | — | no | n/a (unused) | Modbus 0-1 (1) |
| HR 246 b1-7 | Fan3MaxSpeed | % | 1 | 0 | no | n/a (unused) | Modbus 10-100 (70) |
| HR 246 b8 | Fan4Slope | bool | — | — | yes | high | HMI 0-1; Modbus 0-1 (1) |
| HR 246 b9-15 | Fan4MaxSpeed | % | 1 | 0 | yes | high | HMI 10-100; manual 10-100; Modbus 10-100 (70) |
| HR 247 b0 | Fan5Slope | bool | — | — | yes | high | HMI 0-1; Modbus 0-1 (1) |
| HR 247 b1-7 | Fan5MaxSpeed | % | 1 | 0 | yes | high | HMI 10-100; manual 10-100; Modbus 10-100 (70) |
| HR 253 | RecoveryThresholdSOC | % | 1 | 0 | yes | high name, medium default | HMI 2-100; Modbus 2-100 (10) |
| HR 254 | RecoveryThresholdVolt | V | 0.1 | 1 | yes | high name, medium default | HMI 10-250; Modbus 10-250 (30) |
| HR 255 | HoldWord255 | — | 1 | 0 | no | low | (0) |
| HR 230-231 | — | — | — | — | no | n/a (not served) | — |
| HR 233 | — | — | — | — | no | n/a (not served) | — |
| HR 235-236 | — | — | — | — | no | n/a (not served) | — |
| HR 238-245 | — | — | — | — | no | n/a (not served) | — |
| HR 248-252 | — | — | — | — | no | n/a (not served) | — |

The Modbus ranges were measured in emulation (`tools/hr_write_order.py --model 12k`). They match the HMI editors' bounds, except HR 237. The
defaults are the 07 boot values; HR 246 boots as `0x8D8D` and HR 247 as 141.

### Where each register lives

| reg | served from | shown as (Settings › tab › page) |
|---|---|---|
| HR 224 | `0x2000d0ea` (runtime struct `+0x06`) | — |
| HR 225 | `0x2000c888` (settings `+0x2c`) | — |
| HR 226 | `0x2000c87f` b16-31; bit 15 from `0x2000d192` b0 | checkboxes, [table below](#hr-226-bits-on-the-12000xp) |
| HR 227 | `0x2000cddc` b16-23 | Charge p1 `System Charge SOC Limit:`, 1 % (`87%`; boot `101%`) |
| HR 228 | `0x2000cddc` b0-15 | Charge p1 `System Charge Volt Limit:`, 0.1 V (`57.3V`; boot `59.5V`) |
| HR 229 | `0x2000c8e0` (settings `+0x84`) | — |
| HR 234 | `0x2000d178` | — |
| HR 237 | `0x2000cdc8` b24-31 | Charge p3 `Gen Cool Time:`, 0.1 min, 1 dp (`4.2Min` from 42) |
| HR 246 lo (Fan3) | `0x2000c885` | no page draws it (field-table entries 23/24 exist, but the Other page's fixed layout skips them) |
| HR 246 hi (Fan4) | `0x2000c87d` | Other row 4 `Fan4 Slope:` / `Fan4 Max Speed:` |
| HR 247 (Fan5, low byte) | `0x2000c87e` | Other row 5 `Fan5 Slope:` / `Fan5 Max Speed:` |
| HR 253 | `0x2000cdc8` b8-15 (`0x2000cdc9`) | DisCharge p1 `Recovery Threshold SOC:` (SOC mode), 1 % (boot `10%`) |
| HR 254 | `0x2000cdc8` b0-7 | DisCharge p1 `Recovery Threshold Volt:` (Volt mode), 0.1 V (`2.7V` from 27) |
| HR 255 | `0x2000d190` (runtime byte) | — |

**Constant 0, no RAM read** (holding getter `sub_0801d48c`): 230-233, 235, 236, 238-245, 248-252. The served ones are mostly
the 12000XP's own Settings-menu features, the "appended 07-new block" of [`docs/39`](../../39-parity-roadmap.md) (#6).

### HR 226 bits on the 12000XP

| bit | shown as |
|---|---|
| 2 | `Grid CT Connection:` Application p3. Checking it reveals the `CT Sample Ratio` and `CT Direction Reversed` rows |
| 4 | `N-PE Connect (Inner):` Application p1 |
| 15 | `Gen Quick Charge Start:` Charge p3 |
| others | no HMI drawer |

- **HR 226 is the high half of the HR 179 word** (FunctionEn2), except bit 15.
- **Bit 15 is a command or state flag, not a stored setting.** It comes from the runtime byte `0x2000d192`, written by the
  quick-charge editor and by `sub_0801887c`.
- **Bit 2 reaches the DSP** as block 0 @`0x1b` bit 2 (DSP `ae04` bit 10; the ARM mirror's group-1 word 1 bit 10, found in the
  emulator by toggling each HR 226 bit on ceaa-07xx). On the xx09 DSP it enables **grid-CT sharing in a parallel system**:
  each unit reports its CT power, the master peak-holds it per phase and broadcasts it, and units without their own reading
  regulate on the shared value ([docs/52](../../52-parallel-operation.md) §9.2; DSP side static only).
- **HR 226 is in parallel settings-sync group 1** (docs/52 §5.3).

### What each field does

- **Recovery threshold (HR 253, 254)** is the margin above the discharge cut-off that must be regained before discharge
  resumes, not an absolute level. It is not the Modbus PDF's `BatLowBack*` (HR 163/165, "recovery point"), which read 0 and
  reject writes here ([`HR162_165`](HR162_165-BatLow-discharge-cutoff.md)).
- **HR 227 = 101** is the editor's "no limit" value, as for HR 75.
- **Fan 3 has no effect.** Its byte is stored, served and checked, but the fan task `sub_080172d0` reads only fans 1, 2, 4
  and 5, which matches the four fan PWM channels (TIM1 CH1-4). The fan task, boot default and sanitizer are described in
  [HR176_180](HR176_180-power-caps-fans-FunctionEn2.md#what-the-fan-bytes-do).

### HMI Settings fields with no holding register

| HMI field | RAM | why no HR |
|---|---|---|
| `Buzzer On ExCfg Enable` (Common p2) | `0x2000cdc8` b16-23 | HR 237/253/254 serve the other three bytes of the word; no getter case serves b16-23 |

### Writes and side-effects

- **HR 246** is accepted only if both bytes (Fan3 low, Fan4 high) have a max speed of 10-100 %; the slope bit is free.
  Otherwise it gets exception 3 and nothing is stored (`0x6f58`, `0x1514`, `0xc9c8` accepted; `0x8d12`, `0x128d`, `0xca8d`,
  `0x8dcb` rejected). Probed over the dongle write path, fresh boot per value.
- **HR 247** checks and stores only its low byte (Fan5): `0x6f6f` is accepted and stores `0x6f`; `0x0012`, `0x00ca` and
  `0x0100` (low byte 0 %) are rejected.
- **HR 227, 228, 237, 253 and 254** have plain ranges, given in the table. The unknown registers' writes aren't characterised. None of
  these is in `wrsem_expected.py` or `SETTINGS_MAP`.

### Why these ratings

| field | basis |
|---|---|
| HR 232, other 224-252 | **n/a (not served):** constant 0 on ceaa-07xx |
| HR 224, 225, 229, 234, 255 | **low:** firmware trace only, meaning unknown |
| HR 226 b2 | **high:** HMI checkbox, rendered when seeded (`0x2000c87f` bit 18) + Lux SNA-US 12K manual p.33 Application (3), which enables the CT function on the grid side. The 12000XP manual is silent: its Application tab has only 3 pages and no Hybrid page, and §16.2 has none either |
| HR 226 b3 | **low:** not in the 12000XP trace |
| HR 226 b4 | **high:** HMI checkbox, rendered when seeded + 12000XP manual p.54, p.67 |
| HR 226 b15 | **medium:** HMI render only (✓ when `0x2000d192 = 1`). The 12000XP manual is silent: its Charge p3 text and Fig 14.24 (p.57) end at Max. Gen Input Power, and §16.3 (p.69) lists only Generator Boost |
| HR 227, 228 | **high:** HMI render + Monitor Center Overview p.21, p.37 `System Charge SOC Limit(%)` / `System Charge Volt Limit(V)`. The 12000XP manual is silent: Charge p1 and Fig 14.22 (p.55) show only the current limit and lead-acid voltages, and §16.3 Fig 16.3 (p.68) has neither |
| HR 237 | **high:** HMI render + Monitor Center Overview p.24, p.38 `Generator Cool-Down Time(Min)`, in minutes as the render shows. The 12000XP manual is silent, incl. Fig 14.24 and §16.3 (searched cool, cool-down) |
| HR 246 lo (Fan3) | **n/a (unused)** by the [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12) on ceaa-07xx: the fan task never reads it, no page draws it, and no byte of DSP blocks 0-11 moves ([evidence](#hr-246-low-byte-fan-3-never-used-on-the-12000xp)). **Meaning, high:** firmware trace + 12000XP manual text "Fan1 – Fan5" (p.59) and its Monitor Center chapter (§16.5 p.71, `Fan speed slope 1 – 5`, `Fan 1 – 5 Max Speed` 10-100 %, the write range probed). Fig 14.27 has no Fan3 row |
| HR 246 hi, HR 247 | **high:** seeded render + 12000XP manual Fig 14.27 "Other Tab" (printed p.59), which has these rows. **Range 10-100 %, high:** probed Modbus writes and the HMI editor (step 5, the same `sub_08006a38` call as Fan1) + 12000XP manual p.71 (§16.5); its p.59 says 0-100 % |
| HR 253 | **Name, high:** drawer trace + the unseeded screen shows the boot value `10%` + 12000XP manual §16.4 p.70 (discharge resumes above the cut-off SOC by a margin) and Monitor Center Overview p.37 `SOC Hysteresis(%)`. **Default, medium:** the manual's +5 % (p.70) isn't the boot 10 %. No figure has a Recovery row (Fig 14.26 p.58, Fig 16.4 p.70) |
| HR 254 | **Name, high:** HMI render + 12000XP manual §16.4 p.70 (margin above the cut-off voltage) and Monitor Center Overview p.37 `Volt Hysteresis(V)`. **Default, medium:** the manual's +2 V "force charge" (p.58, p.70) isn't the boot 3.0 V |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 199 256 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 224 | HoldWord224 | — | 1 | 0 | no | low | read-only |
| HR 225 | HoldWord225 | — | 1 | 0 | no | low | Modbus 0-65535 |
| HR 226 b2 | GridCTConnection | bool | — | — | no | low | Modbus 0-1 |
| HR 226 b3 | RunWithoutGrid | bool | — | — | yes | high | LCD 0-1; Modbus 0-1 |
| HR 226 b4 | NPEConnectInner | bool | — | — | no | low | Modbus 0-1 |
| HR 226 b15 | GenQuickChargeStart | bool | — | — | no | low | Modbus 0-1 |
| HR 227 | SystemChargeSOCLimit | % | 1 | 0 | no | low | Modbus 10-255 (101) |
| HR 228 | SystemChargeVoltLimit | V | 0.1 | 1 | no | low | Modbus 400-595 (595) |
| HR 229 | HoldWord229 | — | — | — | no | n/a (not served) | — |
| HR 232 | PeakShavingPower2 | kW | 0.1 | 1 | yes | high | manual 0-255; Modbus 0-255 |
| HR 234 | HoldWord234 | — | 1 | 0 | no | low | read-only |
| HR 237 | GenCoolTime | min | 0.1 | 1 | no | high | manual 1-255; Modbus 1-255 (4) |
| HR 246 b0 | Fan3Slope | — | — | — | no | n/a (not served) | — |
| HR 246 b1-7 | Fan3MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 246 b8 | Fan4Slope | — | — | — | no | n/a (not served) | — |
| HR 246 b9-15 | Fan4MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 247 b0 | Fan5Slope | — | — | — | no | n/a (not served) | — |
| HR 247 b1-7 | Fan5MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 253 | RecoveryThresholdSOC | — | — | — | no | n/a (not served) | — |
| HR 254 | RecoveryThresholdVolt | — | — | — | no | n/a (not served) | — |
| HR 255 | HoldWord255 | — | — | — | no | n/a (not served) | — |
| HR 230-231 | — | — | — | — | no | — | — |
| HR 233 | — | — | — | — | no | — | — |
| HR 235-236 | — | — | — | — | no | — | — |
| HR 238-245 | — | — | — | — | no | — | — |
| HR 248-252 | — | — | — | — | no | — | — |

### Where each register lives (18kPV)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 232 | byte `0x20008a07` | `5172` hi | Discharge › Grid peak-shaving (p52, p53) `Power2(kW)` |
| HR 224 | `0x20009958` | — | nothing |
| HR 225 | u16 `0x200089fe` | — | nothing |
| HR 226 | `0x200089e2` | bit 3: `5110` bit 12 | bit 3: Advanced (p19) `Run without grid` checkbox (biticon at (555,335), right of the label). Bits 2, 4 and 15 reach no VP |
| HR 227 | byte `0x20008a4e` | — | nothing |
| HR 228 | u16 `0x20008a4c` | — | nothing |
| HR 234 | `0x20008a52` | — | nothing |
| HR 237 | byte `0x20008a4f` | — | nothing |

- **HR 232 is a grid peak-shaving setting,** with HR 206-212, 218 and 219 ([HR199_223](HR199_223-beyond-spec.md#18kpv)). HR 179 bit 7 enables them
  ([`HR176_180`](HR176_180-power-caps-fans-FunctionEn2.md#18kpv)).
- **HR 226 bits 2 and 4 have no 18kPV screen.** The Advanced page's `CT direction reversed` and `Meter or CT` are other fields.
- **Not served:** HR 229-231, 235, 238-240, 243 and 246-255 read 0 and refuse writes. That includes the fan bytes HR
  246/247 and the recovery thresholds HR 253/254.
- **Served, but nothing names them** (`trace18k.py hr 199 256`; no VP reads them, so they stay in the `other 224-252` row and
  aren't rated): HR 233 (`0x20008a50`), 236 (`0x200089e1`), 241 (`0x20008a54`), 242 (`0x20008a56`, boot
  300), 244 (`0x20009ae3`) and 245 (`0x200099c2`).

### Writes and side-effects (18kPV)

The gates were found by diffing the write handler's executed path for an accepted and a refused value.

- **HR 232 needs peak-shaving enabled,** as HR 206 does: a value ≤ 255 is accepted only while HR 179 bit 7 is set
  ([details](HR199_223-beyond-spec.md#writes-and-side-effects-18kpv)).
- **HR 224 and HR 234 refuse every write.**

### Why these ratings (18kPV)

The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with
the same label counts as manual agreement even when the text skips it.

| field | basis |
|---|---|
| HR 232 | **high:** LCD `Power2(kW)` + 18kPV manual p.55 `Grid Peak-Shaving Power2(kW)`, p.49 figure |
| HR 224, 234 | **low:** served, meaning unknown, writes refused |
| HR 225 | **low:** stored, meaning unknown, no LCD field |
| HR 226 b2, b4, b15 | **low:** stored, no LCD field |
| HR 226 b3 | **high:** LCD checkbox, bit traced + 18kPV manual p.50, whose second Advanced-page figure shows the same checkbox. The text doesn't define it |
| HR 227 | **low:** firmware only (served and range-checked). No LCD field, and the 18kPV manual is silent (searched: system charge, charge limit, quick charge) |
| HR 237 | **high:** 18kPV manual v2.4.2 p.45, p.51 `Generator Cool-Down Time (Min)` + Monitor Center Overview p.24, p.38, p.39 + DSP trace ([below](#generator-cool-down)), which also gives the 0.1 min scale. No LCD field |
| HR 228 | **low:** Monitor Center Overview p.21, p.37 `System Charge Volt Limit(V)` + firmware bounds: writes 400-595 (`tools/write6k.py --18kpv`) = 40.0-59.5 V, a battery-voltage window that fits a charge-voltage limit. No LCD field, 18kPV manual silent. The Modbus PDF has no row past HR 198, so the bounds have nothing to agree with, and the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) doesn't lift a low |
| HR 229, 246, 247, 253-255 | **n/a (not served):** constant 0, writes refused |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 224 | HoldWord224 | — | 1 | 0 | no | low | read-only (0) |
| HR 225 | HoldWord225 | — | 1 | 0 | no | n/a (unused) | Modbus 0-65535 (0) |
| HR 226 b2 | GridCTConnection | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 226 b3 | RunWithoutGrid | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b4 | NPEConnectInner | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 226 b15 | GenQuickChargeStart | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 227 | SystemChargeSOCLimit | % | 1 | 0 | yes | high | Modbus 10-101 (101) |
| HR 228 | SystemChargeVoltLimit | V | 0.1 | 1 | yes | high | Modbus 400-595 (595) |
| HR 229 | HoldWord229 | — | 1 | 0 | no | low | Modbus 1-65535 (360) |
| HR 232 | PeakShavingPower2 | — | — | — | no | n/a (not served) | — |
| HR 234 | HoldWord234 | — | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 237 | GenCoolTime | min | 0.1 | 1 | no | high (user override) | Modbus 0-255 (0) |
| HR 246 b0 | Fan3Slope | — | — | — | no | n/a (not served) | — |
| HR 246 b1-7 | Fan3MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 246 b8 | Fan4Slope | — | — | — | no | n/a (not served) | — |
| HR 246 b9-15 | Fan4MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 247 b0 | Fan5Slope | — | — | — | no | n/a (not served) | — |
| HR 247 b1-7 | Fan5MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 253 | RecoveryThresholdSOC | % | 1 | 0 | no | high | Modbus 2-100 (10) |
| HR 254 | RecoveryThresholdVolt | V | 0.1 | 1 | no | high | Modbus 10-250 (30) |
| HR 255 | HoldWord255 | — | 1 | 0 | no | low | read-only (0) |
| HR 230-231 | — | — | — | — | no | n/a (not served) | — |
| HR 233 | — | — | — | — | no | n/a (not served) | — |
| HR 235-236 | — | — | — | — | no | n/a (not served) | — |
| HR 238-245 | — | — | — | — | no | n/a (not served) | — |
| HR 248-252 | — | — | — | — | no | n/a (not served) | — |

### Where each register lives (6000XP)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 224 | u16 `0x20006b3e` raw | silent |
| HR 225 | u16 `0x200063d5` raw | silent |
| HR 226 | u32 `0x200063cf` high half + byte `0x20006bdf` | bit 4: p.47 setting 26 `Neutral-Ground Bonding`, default enable. Other bits: silent |
| HR 227 | u32 `0x2000692c` bits 16-23 | silent (setting 36 isn't in its list) |
| HR 228 | u32 `0x2000692c` low half | silent (as HR 227) |
| HR 229 | u16 `0x20006430` raw | silent |
| HR 234 | u16 `0x20006bc8` raw | silent |
| HR 237 | u32 `0x20006918` bits 24-31 | silent |
| HR 253 | u32 `0x20006918` bits 8-15 | p.2 spec table: low-DC cut-off return SOC = cut-off SOC + 10 % |
| HR 254 | byte `0x20006918` raw | p.2 spec table: lead-acid low-DC cut-off return voltage = cut-off + 3 V |
| HR 255 | byte `0x20006bdd` raw | silent |

**Not served** (constant 0, no RAM read): HR 232, 246, 247 and the other 224-252.

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 226 b2 | GridCTConnection | setting 23 `CT SET`, first view `CT-EH`: the bit toggles the enable/disable icon |
| HR 227 | SystemChargeSOCLimit | setting 36 `batChg`, second view, area 3 (battery): seeding byte `0x2000692e` (bits 16-23 of the same u32) with 37/86 shows 37/86 (%; code default 101) |
| HR 228 | SystemChargeVoltLimit | setting 36 `batChg`, first view, area 3 (battery): seeding the low byte of u32 `0x2000692c` with 37/86 shows 54.9/59.8 (register × 0.1 V; code default 595 = 59.5) |

**Writes** (`tools/write6k.py`; the accepted ranges are in the table, and HR 229, 237 and 254 were seen to answer anything else with
exception 3, illegal value):

- **HR 224 and HR 255 refuse every write** (exception 3).
- **HR 226** bits 2, 3, 4 and 15 can each be set and cleared.

### Why these ratings (6000XP)

Only HR 227 and 228 are traced on the LCD.

| field | basis |
|---|---|
| HR 232, 246, 247, other 224-252 | **n/a (not served):** constant 0 on ccaa-xx12xx |
| HR 224, 229, 234, 255 | **low:** served, meaning unknown, 6000XP manual silent |
| HR 225 | **n/a (unused)** by the [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12) on ccaa-xx12xx: no ARM reader besides the getter and writer, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control) |
| HR 226 b2 | **high:** LCD setting 23 `CT SET`, icon follows the bit + Lux SNA-US 6000 manual p.33 setting 23 `External Grid CT`, disable (default) / enable. The EG4 manual is silent. Pushed to the DSP in block 0 `0x1b`. Was low, as the LCD view had been missed |
| HR 226 b3, b15 | **low:** served, 6000XP manual silent |
| HR 226 b4 | **high:** 6000XP manual p.47 setting 26 + its Monitor Center chapters: v1.1.7 p.21 (to v1.3.1) names the web setting `N-PE Connect (Inner)`; v1.6.0 on calls it `N-PE Bond`; Lux SNA-US 6000 manual p.35 setting 26 calls it `N-PE Connect Function`.<br>**Default disable:** the [factory restore](provenance.md#6000xp-factory-restore-defaults) (`All to Default`) rebuilds the word at `0x200063cf` from zero, keeping only HR 226 bits 5-6, so bit 4 is clear on every grid-type selector. That agrees with Lux p.35, so Lux wins over the enable of the 6000XP manual p.47 ([Q32](../../31-factory-quirks.md)) |
| HR 227, 228 | **high:** LCD trace (setting 36) + Monitor Center Overview p.21, p.37 `System Charge SOC Limit(%)` / `System Charge Volt Limit(V)`. 6000XP manual silent |
| HR 237 | **high (user override: publish the cool-down time as on the 12000XP; evidence alone: low (served, 6000XP manual silent, no LCD field)).** The ARM runs the same timers as the 12000XP's ([trace](#generator-cool-down)) |
| HR 253, 254 | **high:** the 6000XP manual gives the margin twice: v1.6.3 p.26, p.31 (On Grid EOD, in its Monitor Center chapter; also v1.3-v1.6.0) resumes discharge above EOD SOC + 10 % or EOD voltage + 3 V, and v1.7.3 p.2 (table above) the same. Both equal the emulated defaults, 10 % and 3.0 V. It gives the margin, not a setting for it |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 224 | HoldWord224 | — | — | — | no | low | (0) |
| HR 225 | HoldWord225 | — | — | — | no | low | Modbus 0-65535 (0) |
| HR 226 b2 | GridCTConnection | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b3 | RunWithoutGrid | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b4 | NPEConnectInner | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b15 | GenQuickChargeStart | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 227 | SystemChargeSOCLimit | % | 1 | 0 | no | low name, medium unit | Modbus 10-255 (101) |
| HR 228 | SystemChargeVoltLimit | V | 0.1 | 1 | no | low name, medium unit | Modbus 750-1180 (1180) |
| HR 229 | HoldWord229 | — | — | — | no | n/a (not served) | — |
| HR 232 | PeakShavingPower2 | kW | 0.1 | 1 | no | medium | Modbus 0-255 (0) |
| HR 234 | HoldWord234 | — | — | — | no | low | (0) |
| HR 237 | GenCoolTime | min | 0.1 | 1 | no | medium | Modbus 1-255 (4) |
| HR 246 b0 | Fan3Slope | — | — | — | no | n/a (not served) | — |
| HR 246 b1-7 | Fan3MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 246 b8 | Fan4Slope | — | — | — | no | n/a (not served) | — |
| HR 246 b9-15 | Fan4MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 247 b0 | Fan5Slope | — | — | — | no | n/a (not served) | — |
| HR 247 b1-7 | Fan5MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 253 | RecoveryThresholdSOC | % | 1 | 0 | no | low | Modbus 5-80 (5) |
| HR 254 | RecoveryThresholdVolt | — | — | — | no | low | Modbus 20-100 (20) |
| HR 255 | HoldWord255 | — | — | — | no | n/a (not served) | — |
| HR 230-231 | — | — | — | — | no | — | — |
| HR 233 | — | — | — | — | no | — | — |
| HR 235-236 | — | — | — | — | no | — | — |
| HR 238-245 | — | — | — | — | no | — | — |
| HR 248-252 | — | — | — | — | no | — | — |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 224 | `0x2000e942` u16 |
| HR 225 | `0x2000d682` u16 |
| HR 226 | `0x2000d666` u16 |
| HR 227 | `0x2000d6d2` u8 |
| HR 228 | `0x2000d6d0` u16 |
| HR 229 | constant 0 |
| HR 232 | `0x2000d68b` u8 |
| HR 234 | `0x2000d6d6` u16 |
| HR 237 | `0x2000d6d3` u8 |
| HR 246 | constant 0 |
| HR 247 | constant 0 |
| HR 253 | `0x2000d6ec` u8 |
| HR 254 | `0x2000d6ea` u16 |
| HR 255 | constant 0 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 224, HR 225 | **low:** served, but the meaning is not traced |
| HR 226 b3 | **low:** the name comes from our work on other models, and no XR 60 document gives it. While it is on, the ARM drops the grid warnings 16-18 from IR 63 |
| HR 226 b2, HR 226 b4, HR 226 b15 | **low:** the name comes from our work on other models, and no XR 60 document gives it. Served; its use is not traced |
| HR 227, HR 228 | **low name, medium unit:** the name comes from our work on other models, and no XR 60 document gives it. Black-box (`tools/xr60_trace.py armonly`): charging stops at this SOC (HR 227) or, with HR 179 bit 9 set, at this battery voltage (HR 228), and resumes 5 points or 2.0 V below. At the default of 101 it never stops |
| HR 229 | **n/a (not served):** the register answers a constant and reads no RAM |
| HR 232 | **medium:** black-box on the ARM (`tools/xr60_trace.py armonly`): the same limit as HR 206, for peak-shaving window 2. Writes are refused until HR 179 bit 7 is set |
| HR 234 | **low:** served, but the meaning is not traced |
| HR 237 | **medium:** the manual names a generator cooldown time in minutes, and the DSP counts it as value × 60 000 ticks of 100 µs, so 0.1 min (📖, [below](#generator-cool-down)). It treats anything under 4 as 4 |
| HR 246 lo b0, HR 246 lo b1-7, HR 246 hi b0, HR 246 hi b1-7, HR 247 b0, HR 247 b1-7 | **n/a (not served):** the register answers a constant and reads no RAM |
| HR 253 | **low:** the name comes from our work on other models, and no XR 60 document gives it. Black-box: changing it altered no RAM and no DSP frame byte in 100 random states (`tools/xr60_trace.py unused`) |
| HR 254 | **low:** the name comes from our work on other models, and no XR 60 document gives it. Its limits of 20-100 look like a percentage, not a voltage. Black-box: changing it altered no RAM and no DSP frame byte in 100 random states (`tools/xr60_trace.py unused`) |
| HR 255 | **n/a (not served):** the register answers a constant and reads no RAM |
| other 224-252 | not assessed: outside the factory register range |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 224-255 (all) | Modbus PDF p.26 | — | holding table ends at HR 198 (`MaxGenChgBatCurr`); no row for any register here |
| HR 232 PeakShavingPower2 | 18kPV LCD | `Power2(kW)` Discharge › Grid peak-shaving (p52, p53) | editable, 0.1 kW |
|  | others | — | the manual, Menu Map and Monitor Center rows are the same as for [HR 206](HR199_223-beyond-spec.md#labels-by-source) |
| HR 224, 225, 229, 234, 255 (unknown) | others | — | silent: no HMI/LCD field, manual or Monitor Center entry names them |
| HR 226 b2 GridCTConnection | 12000XP HMI | `Grid CT Connection:` checkbox, Application p3 | checking it shows the `CT Sample Ratio` and `CT Direction Reversed` rows |
|  | Lux SNA-US 12K manual p.33 (12000XP) | `Application (3)` | enables the CT function on the grid side; CT ratio 1000:1 default |
|  | others | — | silent (12000XP manual, 18kPV and 6000XP sources, Monitor Center Overview) |
| HR 226 b3 RunWithoutGrid | 18kPV LCD | `Run without grid` checkbox, Advanced (p19) | on/off |
|  | 18kPV manual p.50 figure | same checkbox | figure only; text silent |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Run without Grid` | for a true off-grid system; clears the "No AC Connection" warning |
|  | Monitor Center: 18kPV manual v2.4.2 p.48 (Installer Settings) | `Run Without Grid` | for off-grid use with no AC input |
| HR 226 b4 NPEConnectInner | 12000XP HMI | `N-PE Connect (Inner):` checkbox, Application p1 | on/off |
|  | 12000XP manual p.54 | `N-PE Connect (Inner)` | turns the inverter's internal neutral-ground bond on or off (static, not dynamic) |
|  | 6000XP manual p.47 setting 26 | `Neutral-Ground Bonding Function` | internal N-G bond; standby needed to change; default printed Enable |
|  | Lux SNA-US 12K manual p.32 (12000XP) | `Application (1)` | lists N-PE enable on the first Application page |
|  | Lux SNA-US 6000 manual p.35 (6000XP) | `N-PE Connect Function` | Enable / Disable (default) |
|  | Monitor Center: 12000XP manual §16 p.67; 6000XP manual v1.1.7 p.21, v1.6.3 p.28 | `N-PE Bond` (12000XP p.67, 6000XP v1.6.3); `N-PE Connect (Inner)` (6000XP v1.1.7) | bonds AC neutral to ground inside the inverter |
| HR 226 b15 GenQuickChargeStart | 12000XP HMI | `Gen Quick Charge Start:` checkbox, Charge p3 | on/off, drawn from runtime byte `0x2000d192` |
|  | others | — | silent (12000XP manual incl. Fig 14.24 and §16.3; see the note under the second table) |
| HR 227 SystemChargeSOCLimit | 12000XP HMI | `System Charge SOC Limit:` Charge p1 | 1 %, boot `101%` |
|  | 6000XP LCD | setting 36 `batChg`, second view, area 3 | shows the % value |
|  | Monitor Center Overview p.21, p.37 | `System Charge SOC Limit(%)` | the SOC the battery is never charged past; a whole-system cap |
| HR 228 SystemChargeVoltLimit | 12000XP HMI | `System Charge Volt Limit:` Charge p1 | 0.1 V, boot `59.5V` |
|  | 6000XP LCD | setting 36 `batChg`, first view, area 3 | shows register × 0.1 V |
|  | Monitor Center Overview p.21, p.37 | `System Charge Volt Limit(V)` | the voltage the battery is never charged past; a whole-system cap |
| HR 237 GenCoolTime | 12000XP HMI | `Gen Cool Time:` Charge p3 | 0.1 min, 1 dp (`4.2Min` from 42) |
|  | 18kPV manual v2.4.2 p.45, p.51 | `Generator Cool-Down Time (Min)` | how long to let the generator cool before it is used again |
|  | Monitor Center Overview p.24, p.38, p.39 | `Generator Cool-Down Time(Min)` | p.24 and p.39: a rest period before the generator's output is taken again; p.38: how long the generator runs unloaded after the battery hits its stop point, before shutdown |
|  | Monitor Center: 18kPV manual v2.4.2 p.45, p.51 | `Generator Cool-Down Time (Min)` | the rest period before the generator output is re-engaged |
| HR 246 lo Fan3 (slope b0, max speed b1-7) | 12000XP HMI | `Fan3 Max Speed:` / `Fan3 Slope:` field-table entries 23/24 | labels exist, but no page draws them |
|  | 12000XP manual p.59 | `Fan1 – Fan5 Slope`; `Fan1 – Fan5 Max Speed` | per-fan slope enable and maximum speed; Fig 14.27 has no Fan3 row |
|  | Lux SNA-US 12K manual p.38 (12000XP) | `Other` | max speed and slope curve for five fans |
|  | Monitor Center: 12000XP manual §16.5 p.71 | `Fan 1 – 5 Max Speed`; `Fan speed slope 1 – 5` | max speed 10-100 %; slope default or new |
| HR 246 hi / HR 247 lo Fan4, Fan5 (slope b0, max speed b1-7) | 12000XP HMI | `Fan4 Slope:` / `Fan4 Max Speed:` (Other row 4); `Fan5 Slope:` / `Fan5 Max Speed:` (row 5) | checkbox + % |
|  | 12000XP manual p.59 (Fig 14.27) | `Fan1 – Fan5 Slope`; `Fan1 – Fan5 Max Speed` | per-fan slope enable and maximum speed (range printed 10-100 % for slope, 0-100 % for speed) |
|  | Lux SNA-US 12K manual p.38 (12000XP) | `Other` | max speed and slope curve for five fans |
|  | Monitor Center: 12000XP manual §16.5 p.71 | `Fan 1 – 5 Max Speed`; `Fan speed slope 1 – 5` | max speed 10-100 %; slope default or new |
| HR 253 RecoveryThresholdSOC | 12000XP HMI | `Recovery Threshold SOC:` DisCharge p1 (SOC mode) | 1 %, boot `10%` |
|  | 12000XP manual p.58 | — (no field) | resume rule after a cut-off, given as behaviour only |
|  | 6000XP manual v1.7.3 p.2 (spec table) | — (no field) | cut-off return SOC = cut-off SOC + 10 % |
|  | Monitor Center Overview p.37 | `SOC Hysteresis(%)` | a second SOC threshold that widens the band in which charging and discharging trigger |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.6.3 p.26, p.31 | `Discharge Cut-off SOC(%)` (12000XP); `On Grid EOD Voltage(V)/SOC(%)`, `On Grid EOD SOC(%)` (6000XP) | 12000XP: force-charge 3 %, discharge back after 5 %; 6000XP: discharge resumes above EOD SOC + 10 % |
| HR 254 RecoveryThresholdVolt | 12000XP HMI | `Recovery Threshold Volt:` DisCharge p1 (Volt mode) | 0.1 V, boot 3.0 V |
|  | 12000XP manual p.58 | — (no field) | force charge of +2 V after the cut-off voltage |
|  | 6000XP manual v1.7.3 p.2 (spec table) | — (no field) | lead-acid cut-off return voltage = cut-off + 3 V |
|  | Monitor Center Overview p.37 | `Volt Hysteresis(V)` | a second voltage threshold that widens the band in which charging and discharging trigger |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.6.3 p.26, p.31 | `Discharge Cut-off Voltage(V)` (12000XP); `On Grid EOD Voltage(V)/SOC(%)`, `On Grid EOD Voltage(V)` (6000XP) | 12000XP: force charge +2 V, discharge only above 48 V; 6000XP: discharge resumes above EOD voltage + 3 V |
| other 224-252 | others | — | silent |

| field | our description vs the Monitor Center |
|---|---|
| HR 226 b3 RunWithoutGrid | agrees (v2.4.2 Installer Settings) |
| HR 226 b4 NPEConnectInner | agrees (12000XP §16, 6000XP v1.1.7/v1.6.3); Overview silent |
| HR 226 b15 GenQuickChargeStart | — (silent; see note) |
| HR 227 SystemChargeSOCLimit | adds: the 101 = off sentinel and range |
| HR 228 SystemChargeVoltLimit | adds: unit, range and default |
| HR 232 PeakShavingPower2 | adds: unit, range, write gate |
| HR 237 GenCoolTime | adds: the 0.1 min scale; the Overview gives two different meanings (p.24/p.39 vs p.38), and the 18kPV follows the first |
| HR 246 lo b0 Fan3Slope | — (silent; 12000XP §16.5 names fans 1-5 as a range) |
| HR 246 lo b1-7 Fan3MaxSpeed | — (as above) |
| HR 246 hi b0 Fan4Slope | agrees (12000XP §16.5); Overview silent |
| HR 246 hi b1-7 Fan4MaxSpeed | agrees (12000XP §16.5 range 10-100); Overview silent |
| HR 247 b0 Fan5Slope | agrees (12000XP §16.5); Overview silent |
| HR 247 b1-7 Fan5MaxSpeed | agrees (12000XP §16.5); Overview silent |
| HR 253 RecoveryThresholdSOC | narrows: the Overview frames it as a general charge/discharge hysteresis; the 12000XP manual's +5 % resume doesn't match the 10 % default |
| HR 254 RecoveryThresholdVolt | narrows: as HR 253; the 12000XP manual's +2 V doesn't match the 3.0 V default |

The Monitor Center is silent on: HR 224 (unknown), HR 225 (unknown), HR 226 b2 GridCTConnection, HR 229 (unknown), HR 234 (unknown), HR 255 (unknown), other 224-252.

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

**Not cited as HR 226 b15:** the Overview's Monitor-tab buttons `GEN Quick Start` (runs the generator about 20 minutes) and
`Start Quick Charge` (an hour of AC charging, inverter in bypass) (p.7; also 6000XP manual v1.1.7 p.27, 18kPV manual v2.4.2
p.57). Either could be what `Gen Quick Charge Start` triggers; the trace doesn't show which.

### Trace evidence (12000XP)

- **Modbus end (bit-walks of `sub_0801d48c`):** each RAM bit of the sources above maps to the stated register bit; byte-wide sources fill bits 0-7; HR 226 takes `0x2000c87f` bits 16-31 and ORs `0x2000d192` bit 0 into bit 15; HR 227 = `0x2000cddc` bits 16-23; HR 237/253/254 = bytes 3/1/0 of `0x2000cdc8`.
- **HMI end:** Settings field table `0x200008d0` (122 entries × 0x1c; label pointer `+8`, value drawer `+0xc`; labels assigned by `sub_0800593e`). Drawers: 46 `System Charge Volt Limit` `sub_08009af4` (`0x2000cddc` u16, 400-595, fmt 6); 47 `System Charge SOC Limit` `sub_08009b54` (`>>16 & 0xff`, 10-101); 58 `Recovery Threshold SOC` `sub_0800a370` (`ubfx 0x2000cdc8, #8, #8`, 2-100); 59 `Recovery Threshold Volt` `sub_0800a3c4` (byte 0, 10-250, fmt 6); 102 `Gen Cool Time` `sub_08008650` (`>> 24`, 0-999, fmt 0x17); 15 `Buzzer On ExCfg Enable` `sub_080085c2` (`(w << 8) >> 24` = bits 16-23); 108 `Gen Quick Charge Start` `sub_0800909a` (`0x2000d0e4+0xae` = `0x2000d192`); 32 `Grid CT Connection` `sub_08008090` (`0x2000c87f` bit 18); 39 `N-PE Connect (Inner)` `sub_08008854` (bit 20); 25-28 Fan4/Fan5 (`0x2000c87d`/`0x2000c87e`); 23/24 Fan3 (`0x2000c885`). Fan3's entries are drawn by no page: the Other page `sub_0800d5dc` draws ids 0x11, 0x14/0x13, 0x16/0x15, 0x1a/0x19, 0x1c/0x1b without branching, and no `sub_08010760` call site passes 0x17/0x18 (details in [HR176_180](HR176_180-power-caps-fans-FunctionEn2.md#trace-evidence-12000xp)).
- <a id="render-checks"></a>**Render checks** (factory HMI in the emulator, RAM seeded after boot):
  - Charge p1: `0x2000cddc = (87<<16)|573` → `System Charge Volt Limit: 57.3V`, `System Charge SOC Limit: 87%`.
  - Common p2: `0x2000cdc8 = (42<<24)|(1<<16)|(33<<8)|27` → `Buzzer On ExCfg Enable: ✓`; Charge p3 → `Gen Cool Time: 4.2Min`.
  - Charge p3: `0x2000d192 = 1` → `Gen Quick Charge Start: ✓`.
  - Application p1/p3: `0x2000c881 = 0x14` (HR 226 b2, b4) → `N-PE Connect (Inner): ✓`, `Grid CT Connection: ✓`.
  - Other: `0x58` → `Fan4 ☐ 44%`, `0x6f` → `Fan5 ✓ 55%`, `(33<<1)|1` → ✓ 33 %, `(22<<1)` → ☐ 22 %; plus all five fans seeded at once (`0x2000c885 = 0x43`, `0x2000c87d = 0x58`, `0x2000c87e = 0x6f`) → `Fan4 ☐ 44%`, `Fan5 ✓ 55%`, and Fan3's 33 % on no screen.
  - DisCharge p1-p3, **Volt mode** (`0x2000c88f = 0x80`): `0x2000c8da = 455` → `Battery Warning Volt: 45.5V` (HR 162); `0x2000c8de = 410` → `Discharge Cut-off Volt: 41.0V` (HR 100); `0x2000c903 = 467` → `On Grid EOD Volt: 46.7V` (HR 169); `0x2000cdc8` byte 0 = 27 → `Recovery Threshold Volt: 2.7V`.
  - DisCharge **SOC mode**: seeded renders did not reach the page in the harness (the route landed on the Other page content three times — a harness gap, see provenance.md › Harness limits). The SOC fields rest on the drawer trace plus the unseeded crawl, which shows exactly the getter's boot values: `Battery Warning SOC 20%` (HR 164), `Recovery Threshold SOC 10%` (HR 253).

### HR 246 low byte (fan 3): never used on the 12000XP

- **Readers of `0x2000c885`:** the HR getter, default init, the boot sanitizer, and the drawers and editors
  `sub_08008394`/`sub_080083d8` that no page draws. The fan task `sub_080172d0` never reads it. A seeded `0x43` (✓ 33 %) appears
  on no Settings screen.
- **DSP:** flipping bit 0, or changing the max speed from 70 to 30 %, moves no byte. Each value was written on its own fresh
  boot of ceaa-07xx, then DSP config blocks 0-11 were built and compared over the full 64-byte frame, residue offsets included.
  Control: HR 21 bit 1 moves block 0 `0x2c` in the same run.
- **The high byte (Fan4) is live.**

### Names and terminology

- **HR 224, 225, 229, 234, 255:** no HMI field, Modbus PDF row or manual entry names them.
- **HR 253, 254:** the Modbus PDF's `BatLowBack*` (HR 163/165) and the HMI's `Recovery Threshold SOC/Volt` are different
  registers on the 12000XP. The 12000XP manual never names the field, only the resume behaviour (+2 V after a voltage cut-off,
  p.58/p.70; +5 % after an SOC cut-off, p.70), so its different margins aren't a conflict.

<a id="generator-cool-down"></a>

### Generator cool-down (HR 237)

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
- **Method:** static Ghidra decompile and disassembly (setup as [docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used)). The auto-analysis leaves
  `0x837ae` undisassembled; `tools/ghidra/Gaps.java` recovers it. No DSP was emulated and no unit was timed.

### Conflicts

- **HR 237, two meanings:** the Overview gives a rest period before the generator's output is taken again (p.24, p.39), and
  how long the generator runs unloaded before shutdown (p.38). The 18kPV trace settles it as the rest
  ([trace](#generator-cool-down)); on the XPs it is still open.
- **HR 237 on the 12000XP, range:** the HMI editor allows 0-999 (99.9 min), but the value is served from a single byte, which
  holds at most 255.
- **Number of served registers on the 12000XP, HR 199-255:** the trace summary counted 26 served and 31 constant 0, but the
  lists in this file and [HR199_223](HR199_223-beyond-spec.md) give 24 and 33.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 246, HR 247:** [`tests/test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_fan_cfg_write_validator` — factory oracle for the per-byte 10-100 % write range, HR 247's ignored high byte, and the byte → RAM placement (Fan3 `0x2000c885`, Fan4 `0x2000c87d`, Fan5 `0x2000c87e`).
- The rest of HR 224-255: **no test yet.** None is in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.

## History

- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 227, HR 228, HR 237 on the 12000XP went from medium to high.
- 2026-12, [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): HR 246 lo b0, lo b1-7 on the 12000XP went from high to n/a (unused).
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 253, HR 254 on the 12000XP went from medium to high name, medium default.
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 228 on the 18kPV went from medium to high.
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 226 b4, HR 227, HR 228, HR 253, HR 254 on the 6000XP went from medium to high.
- 2026-12, [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): HR 225 on the 6000XP went from low to n/a (unused).
- 18kPV: a note here put the `Run without grid` checkbox (HR 226 b3) on the Basic page. It is on the Advanced page.
- 2026-12, **corrected:** HR 228 on the 18kPV went from high to low. Its medium rested on "firmware
  bounds + Modbus PDF", but the PDF has no row for it, so the Monitor Center rule had no medium to raise.
- 2026-12, **corrected:** HR 237 on the 18kPV went from low to high. This file called the 18kPV manual silent; v2.4.2 names the setting
  on p.45 and p.51. The DSP trace added the scale and the meaning.
- 2026-12: HR 237 on the 6000XP went from low to high by user override.
- 2026-12, **corrected:** HR 237 on the XR 60 is in 0.1 min, not whole minutes. The first reading took the DSP's 100 µs tick for 1 ms.
- The two halves of this block were one file, `HR199_255-beyond-spec.md`, until the GridBOSS smart-port map showed that the numbers
  stop meaning the same thing at HR 224.
