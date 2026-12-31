# Off-grid (EPS) output

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 18kPV IR 24-25, 129-130, 175, HR 90-91; 6000XP IR 22, 25, 131-132, HR 90; XR 60 HR 90-91, 145; GridBOSS IR 132-138.

**Also on this subject:**

- [diagnostics](diagnostics.md): HR 605 Phase order at 120/208 V
- [function-switches](function-switches.md): HR 21 b0 Off-grid (EPS) output; HR 21 b8 Seamless off-grid switching; HR 110 b0 Off-grid without a battery; HR 110 b14 Green function
- [function-switches-2](function-switches-2.md): HR 226 b4 Neutral-ground bond

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 20 | VepsR | all | EPS output voltage | Measured output voltage of the backup (EPS, UPS) port, L1-L2. Not a setting. **12000XP:** On-grid it reads a volt or two under the grid voltage. **6000XP:** The LCD shows only the two legs (IR 127 and 128). | HMI trace |
| IR 21 | RunTrace_NextStatus | 12000XP, 6000XP | Run trace and next status | Two debug codes. No source lists the values. Bits 0-7: Next status; Bits 8-15: Run trace. | HMI trace |
| IR 21 | ExitReason1 | 18kPV, XR 60 | Exit reason 1 | A raw debug code. No source lists the values. **XR 60:** Four 4-bit codes, one for each of four on-grid states: why the unit last left it. 1 = stop ordered, 2 = fault, 3 = over-current or parallel stop, 7 or 8 = grid lost. | HMI trace |
| IR 22 | ExitReason2 | all | Exit reason 2 | A raw debug code. No source lists the values. **12000XP:** The upper 12 bits only. The low four hold a second status that nobody has explained. **6000XP:** The upper 12 bits only. The low four are the access level that unlocks settings 26-29, 31 and 32 on the screen at 2 or more. **XR 60:** Bits 4-7: why it last left charging from the grid (6 = AC charge no longer wanted, 4 or 5 = charging no longer allowed). Bits 12-15: off-grid states. The rest stays 0. | HMI trace |
| IR 23 | Feps | all | EPS output frequency | Frequency of the backup (EPS) output. **XR 60:** On grid it follows the AC input. Off grid it is the set frequency (HR 91), not a measurement. | HMI trace |
| IR 24 | Peps | all | EPS active power | Active power of the backup (EPS) output. One of the two terms of the total load (IR 170). **12000XP:** Off-grid only. On-grid, the EPS port's power is in IR 211. **18kPV:** From App 0x1E, on the parallel master or with a GridBOSS: the group load divided by the number of units. | HMI trace |
| IR 25 | Seps | all | EPS apparent power | Apparent power of the backup (EPS) output. **12000XP:** Off-grid only. | HMI trace |
| IR 127 | EPSVoltL1N | all | EPS L1 voltage | Voltage of the backup (EPS) output, L1 to neutral. | HMI trace |
| IR 128 | EPSVoltL2N | all | EPS L2 voltage | Voltage of the backup (EPS) output, L2 to neutral. | HMI trace |
| IR 129 | Peps_L1N | all | EPS L1 active power | Active power of the backup (EPS) output, leg L1. | HMI trace |
| IR 130 | Peps_L2N | all | EPS L2 active power | Active power of the backup (EPS) output, leg L2. | HMI trace |
| IR 131 | Seps_L1N | all | EPS L1 apparent power | Apparent power of the backup (EPS) output, leg L1. **XR 60:** Leg voltage times leg current, off grid on split phase only. Otherwise 0. | HMI trace |
| IR 132 | Seps_L2N | all | EPS L2 apparent power | Apparent power of the backup (EPS) output, leg L2. **XR 60:** Leg voltage times leg current, off grid on split phase only. Otherwise 0. | HMI trace |
| IR 133 | EepsL1N_day | all | EPS L1 energy today | Energy from the backup (EPS) output today, leg L1. **XR 60:** Always the same as the backup output's total, not one leg. | HMI trace |
| IR 134 | EepsL2N_day | all | EPS L2 energy today | Energy from the backup (EPS) output today, leg L2. **XR 60:** Always the same as the backup output's total, not one leg. | HMI trace |
| IR 135/136 | EepsL1N_all | all | EPS L1 energy lifetime | Energy from the backup (EPS) output over the unit's life, leg L1. **XR 60:** Always the same as the backup output's total, not one leg. | HMI trace |
| IR 137/138 | EepsL2N_all | all | EPS L2 energy lifetime | Energy from the backup (EPS) output over the unit's life, leg L2. **XR 60:** Always the same as the backup output's total, not one leg. | HMI trace |
| IR 175 | EpsRetryCountdown | all | EPS overload retry countdown | Seconds until the inverter tries again after an overload of the backup (EPS) output. The name is ours. **18kPV:** The LCD shows it on the alarm page while W028 is active. From App 0x18; 0 before. **XR 60:** Runs only while warning 28 is set. **12000XP/6000XP:** Not served. | firmware trace + LCD |

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 90 | EPSVoltageSet | Off-grid output voltage | The voltage of the off-grid (EPS) output. Only the listed values are accepted. **12000XP:** `0x7F` = 127/220 V; `0xC8` = 200/100 V; `0xD0` = 208/120 V; `0xDC` = 220/110 V; `0xE6` = 230/115 V; `0xF0` = 240/120 V. 127 is per phase, for the three-phase 127/220 V option. **18kPV:** `0xCA` = 202 V; `0xD0` = 208 V; `0xDC` = 220 V; `0xE6` = 230 V; `0xF0` = 240 V. Off grid, below 70 % of it the output is taken as failed. **6000XP:** `0x7F` = 127/220 V; `0xC8` = 200 V; `0xD0` = 208 V; `0xDC` = 220 V; `0xE6` = 230 V; `0xF0` = 240 V. 127 is per phase, for the three-phase 127/220 V option. The screen has it, the manual doesn't. The default is for a US unit. **XR 60:** `0xCA` = 202 V; `0xD0` = 208 V; `0xDC` = 220 V; `0xE6` = 230 V; `0xF0` = 240 V. **GridBOSS:** `0xCA` = 202 V; `0xD0` = 208 V; `0xDC` = 220 V; `0xE6` = 230 V; `0xF0` = 240 V. | HMI trace |
| HR 91 | EPSFreqSet | Off-grid output frequency | The frequency of the off-grid (EPS) output. `0x32` = 50 Hz; `0x3C` = 60 Hz. **12000XP:** A cold boot reads 50, but the manual says 60. **18kPV:** ⚠️ Writing 60 also reloads the 60 Hz grid protection (HR 25-62) and HR 21. The screen calls it Grid Freq. ⚠️ From App 0x18 a write also resets the grid frequency limits and times to their defaults. **6000XP:** The default is for a US unit. | HMI trace |
| HR 145 | — | not served | Not served on any model: reads 0. | firmware trace |

<!-- End of the generated part. -->

### IR 20-25 — EPS (off-grid) output

`models` says where a row applies; a register with two meanings has two rows ([rules](../provenance.md#registers-whose-meaning-differs)).

## Behavior

### IR 20-25 — EPS (off-grid) output

- ⚠️ **Not on a GridBOSS.** IR 20-25 there are [the currents of smart ports 2-4](gridboss-voltages-powers.md).
- **IR 21 and IR 22 aren't EPS voltages on any of these models.** The Modbus PDF calls them the S and T phase voltages, but they
  carry debug and exit-reason codes. The per-leg EPS voltages are IR 127/128
  ([IR 127-138](#ir-127-138--eps-split-phase-l1nl2n)).
- **IR 21 and IR 22 differ per model:**

  | | 12000XP | 18kPV | 6000XP | XR 60 |
  |---|---|---|---|---|
  | IR 21 | `Run_Trace` (high byte), `NextStatus` (low byte) | `ExitReason1` | as the 12000XP | `ExitReason1`: one 4-bit code for each of four on-grid states |
  | IR 22 | `ExitReason2` upper 12 bits + an unexplained low nibble | `ExitReason2` | low nibble = access level, rest not traced | bits 4-7 = why it left on-grid, bits 12-15 = why it left off-grid |
- **IR 20 isn't zero on-grid.** It is the voltage at the load port, whatever feeds it. Don't use it to tell whether EPS is
  active: use IR 0, or on the 12000XP IR 21's `NextStatus` byte `0x40` ([details](#ir-20-on-grid)).
- **IR 24 and IR 25 read 0 on-grid on the 12000XP** and carry the load off-grid.
- **Units are the same on every model:** 0.1 V, 0.01 Hz, 1 W, 1 VA. Only the decimals shown on screen differ.
- The 18kPV LCD says "UPS" where the Modbus PDF says EPS.

### IR 127-138 — EPS split-phase (L1N/L2N)

- ⚠️ **Not on a GridBOSS.** IR 131 there is a copy of the [smart-port mode](gridboss-smart-ports.md), and IR 127-130
  are [a factory-test byte and three frequencies](gridboss-status.md).
- **Same units on every model:** 0.1 V, 1 W, 1 VA, 0.1 kWh. The totals (IR 135-138) are u32 pairs, low word first.
- **Per-leg detail of the EPS output.** The aggregate values are [IR 20-25](#ir-20-25--eps-off-grid-output).
- **Powers are truncated to whole watts** (0.1 W internally ÷ 10), so a panel can show a decimal the register doesn't carry.
- **"EPS", "UPS" and "load" mean the same output here:** the Modbus PDF and the 12000XP HMI say EPS (`VepsL1N`), the 18kPV LCD
  says UPS (`VupsL1N`), and the 12000XP manual calls it the load.

### HR 90-91 — EPS output V/F set

- **Same units everywhere:** HR 90 in whole volts, HR 91 in whole Hz (50 or 60).
- **HR 90 takes only a fixed list, and the list depends on the model:** the 12000XP and 6000XP take 127, 200, 208, 220, 230 and 240; the
  18kPV takes 202, 208, 220, 230 and 240. Anything else is refused, including the Modbus PDF's 277.
- **HR 90 = 127 is a line-to-neutral value**, the three-phase `127/220 V` option. The split-phase values are line-to-line.
- **HR 91 = 60 has a big side-effect on the 18kPV:** it reloads the whole grid-protection table (HR 25-62) and HR 21. There the LCD
  calls it `Grid Freq`.

### HR 145 — OutputPrioConfig (output priority)

- **Not supported on any model.** It reads a constant 0 everywhere, and the 12000XP and 18kPV refuse writes.
- **The enum comes only from the Modbus PDF:** 0 battery first, 1 PV first, 2 AC first (its range is 0-3, with 3 undefined).
- **Priorities are set elsewhere:** the AC First time windows are [HR 152-157](ac-first.md), and the
  18kPV uses working modes and the Charge first / AC charge windows.
- **HR 145 = 2 (AC first) has nothing to do with `State == 2`** (Programming,
  [`docs/18`](../../../18-power-path-relays.md)).

### IR 175 — EPS overload countdown

The Modbus PDF's input table **ends at IR 152** (p.12), so it is silent on every register here. The IR 521-598 block is
in [`diagnostics`](diagnostics.md).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 20 | VepsR | V | 0.1 | 1 | yes | very high | yes (area 5, EPS V) |
| IR 21 | RunTrace_NextStatus | — | 1 | 0 | yes | high | no |
| IR 22 | ExitReason2 | — | 1 | 0 | no | medium | no |
| IR 23 | Feps | Hz | 0.01 | 2 (HMI shows 1) | yes | very high | yes (area 5, EPS Hz) |
| IR 24 | Peps | W | 1 | 0 | yes | very high | yes (area 5, EPS W) |
| IR 25 | Seps | VA | 1 | 0 | yes | very high | no |
| IR 127 | EPSVoltL1N | V | 0.1 | 1 | yes | very high | no |
| IR 128 | EPSVoltL2N | V | 0.1 | 1 | yes | very high | no |
| IR 129 | Peps_L1N | W | 1 | 0 | yes | very high | no |
| IR 130 | Peps_L2N | W | 1 | 0 | yes | very high | no |
| IR 131 | Seps_L1N | VA | 1 | 0 | yes | very high | no |
| IR 132 | Seps_L2N | VA | 1 | 0 | yes | very high | no |
| IR 133 | EepsL1N_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 134 | EepsL2N_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 135/136 | EepsL1N_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 137/138 | EepsL2N_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 175 | EpsRetryCountdown | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 90 | EPSVoltageSet | V | 1 | 0 | yes | high | HMI 127, 200, 208, 220, 230, 240; Modbus 127, 200, 208, 220, 230, 240; EG4 Connect 208, 220, 230, 240, 277 (220) |
| HR 91 | EPSFreqSet | Hz | 1 | 0 | yes | very high | HMI 50, 60; Modbus 50, 60 (50) |
| HR 145 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 20-25 — EPS (off-grid) output

> Firmware: `ceaa-07xx`.

#### Where the data comes from

| reg | served from | shown as |
|---|---|---|
| IR 20 | USART2 bank `BANK+0x22` (`0x2000ce7e`), raw | `Veps:` Data › UPS p1/2 row 1, 0.1 V, 1 dp (`240.1V`); overview area 5 middle line, whole V, **rounded** (`2406` → `241V`) |
| IR 21 | USART2 bank bytes `BANK+0xd8` (high, `0x2000cf34`) and `BANK+0xdb` (low, `0x2000cf37`) | `Run_Trace:` (high byte) and `NextStatus:` (low byte), Data › Other, plain integers |
| IR 22 | `0x2000bb6a & 0xfff0` \| (`0x2000bb6c & 0xf`) | upper 12 bits: `ExitReason2:` Data › Other; low nibble: nothing |
| IR 23 | USART2 bank `BANK+0x60` (`0x2000cebc`), raw, 0.01 Hz | `Feps:` Data › UPS p1, ÷10, 1 dp, truncated (`6002` → `60.0Hz`); overview area 5 bottom line, 0.1 Hz rounded (`5996` → `60.0Hz`) |
| IR 24 | u32 `0x2000d144` (0.1 W) ÷ 10, truncated | `Peps:` Data › UPS p1, 0.1 W, 1 dp (`12345` → `1234.5W`, register `1234`); overview area 5 top line, whole W rounded (`1235W`) |
| IR 25 | u16 `0x2000d16c` (1 VA), raw | `Seps:` Data › UPS p1, with a tenth that is always 0 (`1500` → `1500.0VA`) |

- **Voltage and frequency (IR 20, IR 23)** are measured and relayed over USART2 ([`docs/33`](../../../33-usart2-telemetry-bank.md)).
- **Powers (IR 24, IR 25)** are ARM-computed, in the state struct `0x2000d0e4` (`+0x60` u32 Peps, `+0x88` u16 Seps).
- **IR 24 is the home screen's EPS block** (area 5, 12000XP manual p.44 Fig 14.2). It is non-zero only off-grid: in every
  emulator case it read 0 on-grid (modes `0x04`/`0x10`) even with EPS-port power present, which goes to IR 211 instead.
  Off-grid it followed the EPS-port bank word (`+0x64`) when set, else the inverter word (`+0x70`); that rule is not pinned.
- **IR 24 is one of the two addends of IR 170** (total load); see
  [Load powers](load-power.md#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived).

#### Why these ratings

| field | basis |
|---|---|
| IR 20 | **very high:** HMI `Veps` in 0.1 V + 12000XP manual p.50 (Fig 14.10), p.44 + Modbus PDF p.8 |
| IR 21 | **high:** HMI rows `Run_Trace` and `NextStatus`, table-traced + 12000XP manual p.51 (Fig 14.13), which lists both as status and debug fields. Raw integer codes, no unit. The Modbus PDF's EPS-voltage meaning doesn't apply, which the trace settles |
| IR 22 | **medium:** the upper 12 bits are the HMI's `ExitReason2` (12000XP manual p.51), but the low nibble's source `0x2000bb6c` has no HMI row or manual entry, so the word as a whole isn't tied to that row. The Modbus PDF's EPS voltage T doesn't apply here. See [IR 22's low nibble](#ir-22s-low-nibble-vs-the-18kpv) |
| IR 23 | **very high:** HMI `Feps` + 12000XP manual p.50 (Fig 14.10), p.44 + Modbus PDF p.8. The register is 0.01 Hz, the HMI shows 0.1 Hz |
| IR 24 | **very high:** HMI `Peps` in W + 12000XP manual p.50 (Fig 14.10), p.44 + Modbus PDF p.8 |
| IR 25 | **very high:** HMI `Seps` in VA + 12000XP manual p.50 (Fig 14.10) + Modbus PDF p.8 |

### IR 127-138 — EPS split-phase (L1N/L2N)

#### Where the data comes from (IR 127-138)

| reg | served from | shown as (Data › UPS) |
|---|---|---|
| IR 127, 128 | u16 `0x2000ce5c+0x30`, `+0x32` raw: the USART2 bank ([`docs/33`](../../../33-usart2-telemetry-bank.md)) | p1 row 2 `VepsL1N:` / `VepsL2N:`, 0.1 V, 1 dp (1203 → `120.3V`) |
| IR 129, 130 | u32 `0x2000d0e4+0x64`, `+0x68` (0.1 W) ÷ 10, truncated; ARM-computed | p1 `PepsL1N:` / `PepsL2N:`, 1 dp from the RAM (6001 → `600.1W`; the register reads 600) |
| IR 131, 132 | u16 `0x2000d0e4+0x8a`, `+0x8c` raw (1 VA); ARM-computed | p1 `SepsL1N:` / `SepsL2N:`, with a tenth that is always 0 (700 → `700.0VA`) |
| IR 133, 134 | u16 `0x2000c95c+0x36`, `+0x38` raw; ARM-accumulated | p2/2 `EepsL1N_day:` / `EepsL2N_day:`, 0.1 kWh, 1 dp |
| IR 135/136, 137/138 | u32 `0x2000c95c+0x72`, `+0x76`, low then high word; ARM-accumulated | p2/2 `EepsL1N_all:` / `EepsL2N_all:`, 0.1 kWh, 1 dp; switches to MWh at large values ([energy counters](energy.md)) |

#### Why these ratings (IR 127-138)

| field | basis |
|---|---|
| IR 127, 128 | **very high** (name, unit): HMI `VepsL1N` / `VepsL2N` + 12000XP manual p.50 (Fig 14.10, V) + Modbus PDF p.11 |
| IR 129, 130 | **very high** (name, unit): HMI `PepsL1N` / `PepsL2N` + 12000XP manual p.50 (W) + Modbus PDF p.11 |
| IR 131, 132 | **very high** (name, unit): HMI `SepsL1N` / `SepsL2N` + 12000XP manual p.50 (VA) + Modbus PDF p.11-12 |
| IR 133, 134 | **very high** (name, unit): HMI `EepsL1N_day` / `EepsL2N_day` + 12000XP manual p.51 (Fig 14.11, `5.4kWh`, `15.6kWh`) + Modbus PDF p.12 |
| IR 135/136, 137/138 | **very high** (name, unit): HMI `EepsL1N_all` / `EepsL2N_all` + 12000XP manual p.51 (`3574.0kWh`; its text calls the L2N total "(L1-N)", a typo) + Modbus PDF p.12. **L/H split high:** proven only statically (case 135 `u32`, case 136 `u32 >> 16`), not by a rendered value on this page |

### HR 90-91 — EPS output V/F set

#### Where each register lives

Both live in one packed config byte, `0x2000c86d` (`0x2000c85c+0x11`): bits 0-2 = voltage code, bit 3 = 60 Hz flag (bit 5 is HR 146
LineMode, [grid](grid.md)).

| reg | shown as |
|---|---|
| HR 90 | `EPS Voltage Set:` Settings › Application p1/4 row 1 |
| HR 91 | `EPS Frequency Set:` Settings › Application p1/4 row 2, `50Hz` / `60Hz` |

| HR 90 | stored code | HMI text | DSP per-leg setpoint `adf0` |
|---|---|---|---|
| 208 | 0 | `208/120 V` | 120.0 V, three-phase wye |
| 220 | 1 | `220/110 V` | 110.0 V |
| 230 | 2 | `230/115 V` | 115.0 V |
| 240 | 3 | `240/120 V` | 120.0 V |
| 200 | 4 | `200/100 V` | 100.0 V |
| 127 | 5 | `127/220 V` | 127.0 V, three-phase wye |

#### Writes and side-effects

- **Accepted values:** exactly the ones in the table, else exception 3. HR 90 is also rejected while status byte
  `0x2000d0e4+0xa0 == 2` (what that state means isn't identified).
- **Persisted** to config flash, and **pushed to the DSP**, which generates the off-grid output, in the config snapshot
  ([`docs/08`](../../../08-arm-dsp-config-protocol.md)). The push byte carries the stored code itself.
- **In the DSP** (xx09; static, `FUN_0009c87e`) the HR 90 code selects the per-leg output-voltage setpoint `adf0` (0.1 V). The 208
  and 127 codes also select three-phase wye with a √3/2 factor. In a parallel system the master runs the output-voltage loop around
  this setpoint for every unit ([docs/52](../../../52-parallel-operation.md) §9.1).

#### Why these ratings (HR 90-91)

| field | basis |
|---|---|
| HR 90 | **high:** HMI `EPS Voltage Set`, all six options rendered + 12000XP manual p.54 (Fig 14.19, Application page 1/3), the same six. **Name and unit, very high:** the Modbus PDF (p.19) agrees too. **Values, high:** the Modbus PDF's list differs, and the model's own sources settle it ([Names](#names-and-terminology-hr-90-91)). **Default, high:** `220/110 V` at cold boot, underlined as default in the manual. **Write rule, medium:** firmware only |
| HR 91 | **very high:** HMI `EPS Frequency Set`, 50/60 both rendered + 12000XP manual p.54 (Fig 14.19) + Modbus PDF p.19. **Default, conflict:** see [Conflicts](#conflicts) |

The manual's Monitor Center chapter also has both settings (§16.2, p.67, Fig 16.2).

### HR 145 — OutputPrioConfig (output priority)

- **Served from:** nothing. The HR getter `sub_0801d48c` has no case 145, so it falls to the default and returns 0.
- **Shown as:** nothing. The HMI has no output-priority setting. The only related item is the `AC First` time windows
  (Settings › Application p2/4, [HR 152-157](ac-first.md)).
- **Writes:** 0, 2 and 3 all get exception 2 (`tests/wrsem_expected.py`, [docs/31](../../../31-factory-quirks.md)).
- **Not pushed to the DSP:** config block 0 byte `0x1E` is a constant 3 ([details](#dsp-push-byte-0x1e)).

#### Why these ratings (HR 145)

| field | basis |
|---|---|
| HR 145 | **n/a (not served):** constant 0, writes refused. The name and values are in the Modbus PDF only (evidence alone: low). The 12000XP manual has no front-panel setting: §14.3 (p.46) says the inverter picks its working mode automatically, and Monitor Center §16.7 (p.72, Fig 16.7) has *working-mode presets* (AC Charge / AC First / Self Consumption), not an output-priority enum |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 20 | VepsR | V | 0.1 | 1 | yes | very high | yes (UPS V, VP `505B`) |
| IR 21 | ExitReason1 | — | 1 | 0 | yes | high | no |
| IR 22 | ExitReason2 | — | 1 | 0 | yes | high | no |
| IR 23 | Feps | Hz | 0.01 | 2 | yes | very high | yes (UPS Hz, VP `505E`) |
| IR 24 | Peps | W | 1 | 0 | yes | very high | yes (UPS W, VP `505F`) |
| IR 25 | Seps | VA | 1 | 0 | yes | very high | no |
| IR 127 | EPSVoltL1N | V | 0.1 | 1 | yes | very high | no |
| IR 128 | EPSVoltL2N | V | 0.1 | 1 | yes | very high | no |
| IR 129 | Peps_L1N | W | 1 | 0 | yes | very high | no |
| IR 130 | Peps_L2N | W | 1 | 0 | yes | very high | no |
| IR 131 | Seps_L1N | VA | 1 | 0 | yes | very high | no |
| IR 132 | Seps_L2N | VA | 1 | 0 | yes | very high | no |
| IR 133 | EepsL1N_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 134 | EepsL2N_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 135/136 | EepsL1N_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 137/138 | EepsL2N_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 175 | EpsRetryCountdown | s | 1 | 0 | no | high | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 90 | EPSVoltageSet | V | 1 | 0 | no | high | Modbus 202, 208, 220, 230, 240; EG4 Connect 208, 220, 230, 240, 277 (240) |
| HR 91 | EPSFreqSet | Hz | 1 | 0 | yes | very high | LCD 50, 60; Modbus 50, 60 (50) |
| HR 145 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 20-25 — EPS (off-grid) output

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 20 26` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 20 | u16 `0x200099fc` | `505B` | Data › UPS (p15) `Vups`, u16 4.1 `V`; home (p8) 3.1 `V` |
| IR 21 | u16 `0x20009a2e` | `5084` | Data › Other (p16) `ExitReason1/2`, first value, u16 5.0 |
| IR 22 | u16 `0x20009a30` | `5085` | p16 `ExitReason1/2`, second value |
| IR 23 | u16 `0x20009a08` | `505E` | p15 `Fups`, u16 4.2 `Hz`; p8 2.2 `Hz` |
| IR 24 | u32 `0x200098a4` ÷ 10 | `505F` | home (p8) only, UPS block: 4.1 `kW` in our `14_` files (Q16), whole `W` on the panel photo. The p15 `Pups` field is another VP, `5073`, which this filler doesn't fill from RAM |
| IR 25 | u32 `0x200098a8` ÷ 10 | `5064` | p15 `Sups`, u16 5.0 `VA` |

IR 21 and IR 22 carry the DSP's exit-reason words. No manual lists the code values.

#### Why these ratings (18kPV)

The 18kPV manual v2.7.6 doesn't describe the Data › UPS or Data › Other pages (searched: UPS, EPS, backup, load voltage,
apparent power, exit reason). The older revisions show both.

| field | basis |
|---|---|
| IR 20, IR 23 | **very high:** LCD + 18kPV manual + Modbus PDF p.8, units and decimals included. The manual's home-screen figure (p.30) shows `237.4V` over `49.99Hz` beside the UPS socket icon: the home fields `505B` and `505E`, which `trace18k.py` proves equal these registers |
| IR 21, IR 22 | **high:** LCD `ExitReason1/2` + the older manuals' Data › Other figure (v2.4.2 p.76, v2.1 p.81, v1.3.0 p.57), same label in the same place. The Modbus PDF's EPS voltages S/T don't apply on this image ([scale](../provenance.md#confidence-scale)). Raw codes |
| IR 24 | **very high:** a [photo of a unit's home page](../provenance.md#18kpv-panel-photo) running FAAB-1Bxx shows the field as `0W`, whole watts, in the UPS block beside `252.9V` / `59.99Hz` + 18kPV manual v2.4.2 p.59 Chart glossary `P Backup Output(W)` + Modbus PDF `Peps`, 1 W. The photo's value is 0, so it proves the format (W, 0 dp), not a magnitude. It overrides the `kW` 1 dp in our LCD files |
| IR 25 | **very high:** LCD `Sups` in VA + 18kPV manual + Modbus PDF. The older revisions' Data › UPS figure (v2.4.2 p.76, v2.1 p.81, v1.3.0 p.57) labels `Sups` where LCD p15 has it, and their Chart glossary (v2.4.2 p.59, v2.1 p.61, v1.3.0 p.44) defines `S Backup Output(VA)` as the load's apparent power |

### IR 127-138 — EPS split-phase (L1N/L2N)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 127 139` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where the data comes from (18kPV, IR 127-138)

| reg | served from | VP | shown as (Data › UPS, p15) |
|---|---|---|---|
| IR 127 | u16 `0x200099fe` | `505C` | `VupsL1N`, u16 4.1 `V` |
| IR 128 | u16 `0x20009a00` | `505D` | `VupsL2N` |
| IR 129 | u32 `0x20009844` (scaled) | `5062` | `PupsL1N`, 5.0 `W` |
| IR 130 | u32 `0x20009848` (scaled) | `5063` | `PupsL2N` |
| IR 131 | u32 `0x20009850` (scaled) | `5065` | `SupsL1N`, 5.0 `VA` |
| IR 132 | u32 `0x20009854` (scaled) | `5066` | `SupsL2N` |
| IR 133 | u16 `0x200083ee` | `506A` | `EupsL1N_day`, 5.1 `kWh` |
| IR 134 | u16 `0x20008494` | `506D` | `EupsL2N_day` |
| IR 135/136 | u32 `0x20008496` | `506B`-`506C` | `EupsL1N_all`, u32 9.1 `kWh` |
| IR 137/138 | u32 `0x2000849e` | `506E`-`506F` | `EupsL2N_all` |

Every register carries the same value as its VP (`trace18k.py` same-RAM proof).

#### Why these ratings (18kPV, IR 127-138)

All ten fields are **very high**, on the same three sources:

- **LCD:** Data › UPS (p15), label, unit and decimals as in the table above.
- **Manual, names:** the Data › UPS figure in the older 18kPV manual v2.4.2 p.76 (also v2.1 p.81, v1.3.0 p.57;
  [older revisions](../provenance.md#older-18kpv-manual-revisions)) has every one of these labels in the same place as LCD p15. It
  shows no values.
- **Manual, units:** the [18kPV LCD Menu Map](../provenance.md#the-18kpv-lcd-menu-map), which counts as part of the manual, covers
  them all in its p.14 glossary: `VupsL1N`/`VupsL2N` in Vrms, `PupsL1N`/`PupsL2N` in W, `SupsL1N`/`SupsL2N` in VA, and
  `EupsL1N_day/_all`, `EupsL2N_day/_all` in kWh.
- **Modbus PDF** p.11-12: same names and units.

The current 18kPV manual has no Data pages. Its §9.2 LCD chapter (pp.46-52) shows only the home screen and the settings pages, and
its home figure (p.30) shows only the aggregate UPS voltage and frequency, which is IR 20-25 (searched: "L1N", "L2N", "UPS",
"EPS", "backup"). The Monitor Center glossaries' backup-output entries (`V`/`P`/`S Backup Output`, `E_ebackupPower`) are totals,
not per leg.

### HR 90-91 — EPS output V/F set

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 90 92 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 90 | u16 `0x2000895a` | — | nothing |
| HR 91 | byte `0x2000895d` (raw, 50 or 60) | `5113` (1 when the byte is 60, else 0) | Advanced page (p43-45, top right; toggle entry on p43), icon 212 `50` / 213 `60` next to the painted label `Grid Freq` |

- **HR 91's LCD link:** the settings filler `sub_08035600` writes VP `5113`. Seeded with `tools/dwin_vp_trace.py`'s emulator: 50 → `0`,
  60 → `1`, 0 → `0`, 1 → `0`. `trace18k.py` misses the link because the VP is a transform, not a byte copy.
- **`Grid type` isn't HR 90:** that Advanced-page dropdown (18kPV manual p.50: 240/120V or 220/208) is VP `5112`, which reads
  `0x200089a1`.

#### Writes and side-effects (18kPV)

- **HR 90** accepts exactly 202, 208, 220, 230 and 240; any other value gets an exception.
- **HR 91** accepts 50 and 60. **Writing 60 rewrites the whole grid-protection table** ([`grid-protection`](grid-protection.md#18kpv))
  with 60 Hz values: the frequency trips become 57.50/61.50 Hz, the trip times 5, the derate points 60.25/62.00 Hz, and so on. HR 21 is
  rewritten too.

#### Why these ratings (18kPV, HR 90-91)

| field | basis |
|---|---|
| HR 90 | **high:** firmware + 18kPV manual v2.4.2 p.47 (also v2.1), which names `EPS Voltage Set(V)`, the inverter's output voltage, in its web *Installer Settings*, a Monitor Center chapter. The value is the voltage itself. The manual lists no choices: 202, 208, 220, 230 and 240 are what the firmware accepts, and the Monitor Center Overview (p.28), as background, has the same five ([older revisions](../provenance.md#older-18kpv-manual-revisions)). No LCD variable reads `0x2000895a` (every VP of the `51xx` settings block checked with `tools/dwin_vp_trace.py --settings`), and manual v2.7.6 has no such setting (searched: EPS voltage, output voltage, off-grid output, 202/208/230) |
| HR 91 | **very high:** LCD Advanced `Grid Freq` 50/60 + 18kPV manual p.50 (Advanced Settings, "Grid Frequency", 50Hz or 60Hz: set 60 Hz by hand when the loads are 60 Hz devices and there is no grid; the figure shows the same dropdown) + Modbus PDF 50/60 |

### HR 145 — OutputPrioConfig (output priority)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 145 146 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

HR 145 reads a constant 0 and every write is refused.

#### Why these ratings (18kPV, HR 145)

| field | basis |
|---|---|
| HR 145 | **n/a (not served):** constant 0, writes refused. The 18kPV manual has no output-priority enum either: its priorities are working modes set in the Monitor Center (p.54-59) and the LCD's Charge first / AC charge windows, which are other registers |

### IR 175 — EPS overload countdown

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 153 186` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where the data comes from (18kPV, IR 175)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 175 | u16 `0x20009a4c` raw | `50B9` | alarm page (p49) `EPS overload clear in: N S`, only while W028 (IR 63 bit 12) is set |

#### Why these ratings (18kPV, IR 175)

| field | basis |
|---|---|
| IR 175 | **high** (Monitor Center live-data page: an EPS overload recovery time that counts down each second; the LCD's countdown, proven by seeding) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). The 18kPV manual names the `Off-grid overload` alarm (W028) but no countdown |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 20 | VepsR | V | 0.1 | 1 | yes (per-leg rule: IR 127 + IR 128 (`UPS1`/`UPS2 V`, LCD area 5, 6000XP manual p.38; UPS = EPS) equal IR 20 within 0.46% on the real-unit captures (`tools/parity6k.py legs`)) | very high | no |
| IR 21 | RunTrace_NextStatus | — | 1 | 0 | no | high | no |
| IR 22 | ExitReason2 | — | 1 | 0 | no | low | no |
| IR 23 | Feps | Hz | 0.01 | 2 (LCD shows 1) | yes | very high | yes (area 5 (UPS), page 2; LCD traced) |
| IR 24 | Peps | W | 1 | 0 | no | very high | no |
| IR 25 | Seps | VA | 1 | 0 | no | very high | no |
| IR 127 | EPSVoltL1N | V | 0.1 | 1 | yes | very high | yes (area 5 (UPS), page 1; LCD traced) |
| IR 128 | EPSVoltL2N | V | 0.1 | 1 | yes | very high | yes (area 5 (UPS), page 4; LCD traced) |
| IR 129 | Peps_L1N | W | 1 | 0 | yes | very high | yes (area 5 (UPS), page 3; LCD traced) |
| IR 130 | Peps_L2N | W | 1 | 0 | yes | very high | yes (area 5 (UPS), page 5; LCD traced) |
| IR 131 | Seps_L1N | VA | 1 | 0 | no | very high | no |
| IR 132 | Seps_L2N | VA | 1 | 0 | no | very high | no |
| IR 133 | EepsL1N_day | kWh | 0.1 | 1 | no | very high | no |
| IR 134 | EepsL2N_day | kWh | 0.1 | 1 | no | very high | no |
| IR 135/136 | EepsL1N_all | kWh | 0.1 | 1 | no | very high | no |
| IR 137/138 | EepsL2N_all | kWh | 0.1 | 1 | no | very high | no |
| IR 175 | EpsRetryCountdown | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 90 | EPSVoltageSet | V | 1 | 0 | yes | very high | LCD 127, 200, 208, 220, 230, 240; Modbus 127, 200, 208, 220, 230, 240; EG4 Connect 208, 220, 230, 240, 277 (240) |
| HR 91 | EPSFreqSet | Hz | 1 | 0 | yes | very high | LCD 50, 60; Modbus 50, 60 (60) |
| HR 145 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 20-25 — EPS (off-grid) output

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

#### Where each register lives (6000XP)

| reg | served from | 6000XP manual |
|---|---|---|
| IR 20 | u16 `0x20006a9a` raw | the LCD lists per-leg `UPS1`/`UPS2 V` only (p.38 area 5), not the line voltage |
| IR 21 | byte `0x20006b30` (high) + byte `0x20006b33` (low) | silent; what the 6000XP does with it is not traced |
| IR 22 | u16 `0x20005a5e` + byte `0x20005a60` | silent |
| IR 23 | u16 `0x20006ac6` raw | p.38 LCD area 5 (UPS cycle) `UPS1 Hz` (one frequency for both legs) |
| IR 24 | u32 `0x20006b94` ÷ 10 | the LCD lists per-leg UPS1/UPS2 kW only (p.38 area 5), not a total |
| IR 25 | u16 `0x20006bbc` raw | silent |

- **IR 22's low nibble is the access level the LCD menu checks:** settings 26-29, 31 and 32 are offered only when it is 2 or
  more (`0x0800b002`; `tools/seg6k.py`). The byte `0x20005a60` is unpacked at `0x080202f6` from a received frame, likely the DSP's
  (inferred). The upper 12 bits' use is not traced.
- **LCD trace** (areas are the manual's p.37 LCD areas; `tools/seg6k.py`): IR 23 is area 5 (UPS) page 2 of 5. Seeding `0x20006ac6`
  with 456/5678/271 shows 4.6/56.8/2.7 (= register × 0.01).

#### Why these ratings (6000XP)

*Rule A* is the [ARM-parity lift rule](../provenance.md#6000xp-lift-rules-owner-decision-2026-12): the 12000XP's rating carries over where
both images handle the same DSP frames alike ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). For IR 20,
21, 24 and 25 the Modbus PDF is otherwise the only source.

| field | basis |
|---|---|
| IR 20 | **very high** by rule A, kind 1: both `0x49` tag parsers store it from tag 2 `+0x1b` (BE16) and both getters apply the same transform (`tools/tag49_map.py`). Per-leg rule: IR 127 + IR 128 (`UPS1`/`UPS2 V`, LCD area 5, 6000XP manual p.38; UPS = EPS) equal IR 20 within 0.46% on the real-unit captures (`tools/parity6k.py legs`). 6000XP panel photo 2 shows `UPS Enable` `234 V` |
| IR 21 | **high** by rule A, kind 1: both parsers store the high byte from tag 2 `+0x15` (u8) and the low byte from tag 5 `+0x18` (u8), and both getters apply the same transform (`tools/tag49_map.py`) |
| IR 22 | **low:** Modbus PDF only, and its meaning isn't confirmed here; only the low nibble's use is traced |
| IR 23 | **very high:** LCD trace + 6000XP manual p.38 `UPS1 Hz` + Modbus PDF |
| IR 24, IR 25 | **very high** by rule A, kind 3: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 10 (`tools/parity6k.py power`) |

### IR 127-138 — EPS split-phase (L1N/L2N)

#### Where each register lives (6000XP, IR 127-138)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| IR 127 | EPSVoltL1N | u16 `0x20006aa8` raw | p.38 LCD area 5 (UPS cycle) `UPS1 V` (UPS1 = L1) |
| IR 128 | EPSVoltL2N | u16 `0x20006aaa` raw | p.38 LCD area 5 (UPS cycle) `UPS2 V` (UPS2 = L2) |
| IR 129 | Peps_L1N | u32 `0x20006b98` ÷ 10 | p.38 LCD area 5 (UPS cycle) `UPS1 kW` |
| IR 130 | Peps_L2N | u32 `0x20006b9c` ÷ 10 | p.38 LCD area 5 (UPS cycle) `UPS2 kW` |
| IR 131 | Seps_L1N | u16 `0x20006bbe` raw | silent |
| IR 132 | Seps_L2N | u16 `0x20006bc0` raw | silent |
| IR 133 | EepsL1N_day | u16 `0x200064e2` raw | silent |
| IR 134 | EepsL2N_day | u16 `0x200064e4` raw | silent |
| IR 135/136 | EepsL1N_all (L/H pair, u32) | u32 `0x2000651e` | silent |
| IR 137/138 | EepsL2N_all (L/H pair, u32) | u32 `0x20006522` | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| IR 127 | EPSVoltL1N | area 5 (UPS) page 1 of 5; seeding `0x20006aa8` with 456/5678/271 shows 46/568/27 (= register × 0.1) |
| IR 128 | EPSVoltL2N | area 5 (UPS) page 4 of 5; seeding `0x20006aaa` with 456/5678/271 shows 46/568/27 (= register × 0.1) |
| IR 129 | Peps_L1N | area 5 (UPS) page 3 of 5; seeding `0x20006b98` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001) |
| IR 130 | Peps_L2N | area 5 (UPS) page 5 of 5; seeding `0x20006b9c` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001) |

#### Why these ratings (6000XP, IR 127-138)

| field | basis |
|---|---|
| IR 127-130 | **very high:** LCD trace + 6000XP manual p.38 (area 5) + Modbus PDF. For IR 128, 6000XP panel photo 1 also shows `UPS` mark `2`, `120 V` |
| IR 131, 132 | **very high** by ARM-parity rule A, kind 3: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 10 (`tools/parity6k.py power`) |
| IR 133-138 | **very high** by ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator give the same served value in 70/70 runs, non-zero in 67 (`tools/parity6k.py energy`). The sub-accumulator residuals are equal too |

For IR 131-138 the 12000XP's rating carries over ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results));
the 6000XP's own LCD doesn't show them and its manual is silent.

### HR 90-91 — EPS output V/F set

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

#### Where each register lives (6000XP, HR 90-91)

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
| --- | --- | --- | --- | --- |
| HR 90 | EPSVoltageSet | byte `0x200063bd` bits 0-2, through a lookup (probe `0x1234` → `0x00c8`) | `220` | p.40 setting 4: AC output voltage 200/208/220/230/240 VAC, default 240 |
| HR 91 | EPSFreqSet | byte `0x200063bd` bit 3 (probe `0x1234` → `0x0032`) | `50` | p.40 setting 4: AC output frequency 50/60 Hz, default 60 |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 90 | EPSVoltageSet | setting 04, UPS area, first view: bits 0-2 of `0x200063bd` index the same table the HR 90 getter uses (0 208, 1 220, 2 230, 3 240, 4 200, 5 127, 6/7 230 V), and the view shows the volts HR 90 serves |
| HR 91 | EPSFreqSet | setting 04, UPS area, second view: bit 3 of `0x200063bd` shows `50.0` / `60.0`, the Hz HR 91 serves |

**Writes** (`tools/write6k.py`):

- **HR 90** accepts exactly 127, 200, 208, 220, 230 and 240, the LCD's table. 127 isn't in the manual.
- **HR 91** accepts 50 and 60; anything else gets exception 3, illegal value.

**Defaults on a US grid profile: 240 V and 60 Hz.** From the [factory restore](../provenance.md#6000xp-factory-restore-defaults) trace,
`All to Default` (HR 11 bit 1) loads them by grid-type selector (HR 0 bits 0-4):

| selector | HR 90 | HR 91 |
|---|---|---|
| 1 or 2 | 240 V | 60 Hz |
| 3 or 4 | 127 V | 60 Hz |
| other | 220 V (230 V only behind an unidentified flag) | 50 Hz |

These agree with the EG4 manual, so it wins over the Lux SNA-US 6000 manual p.28 (230 V, 50 Hz). The shipped selector is inferred, not
captured.

#### Why these ratings (6000XP, HR 90-91)

| field | basis |
|---|---|
| HR 90, HR 91 | **very high:** LCD trace (setting 04) + 6000XP manual p.40 setting 4 + Modbus PDF |

### HR 145 — OutputPrioConfig (output priority)

HR 145 reads a constant 0 (no RAM read) and isn't on the segment LCD (`tools/seg6k.py`).

#### Why these ratings (6000XP, HR 145)

| field | basis |
|---|---|
| HR 145 | **n/a (not served):** constant 0 on ccaa-xx12xx |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 20 | VepsR | V | 0.1 | 1 | no | high | no |
| IR 21 | ExitReason1 | — | — | — | no | low | no |
| IR 22 | ExitReason2 | — | — | — | no | low | no |
| IR 23 | Feps | Hz | 0.01 | 2 | no | high | no |
| IR 24 | Peps | W | 1 | 0 | no | high | no |
| IR 25 | Seps | VA | 1 | 0 | no | high | no |
| IR 127 | EPSVoltL1N | V | 0.1 | 1 | no | high | no |
| IR 128 | EPSVoltL2N | V | 0.1 | 1 | no | high | no |
| IR 129 | Peps_L1N | W | 1 | 0 | no | high | no |
| IR 130 | Peps_L2N | W | 1 | 0 | no | high | no |
| IR 131 | Seps_L1N | VA | 1 | 0 | no | high | no |
| IR 132 | Seps_L2N | VA | 1 | 0 | no | high | no |
| IR 133 | EepsL1N_day | kWh | 0.1 | 1 | no | low name, medium unit | no |
| IR 134 | EepsL2N_day | kWh | 0.1 | 1 | no | low name, medium unit | no |
| IR 135/136 | EepsL1N_all | kWh | 0.1 | 1 | no | low name, medium unit | no |
| IR 137/138 | EepsL2N_all | kWh | 0.1 | 1 | no | low name, medium unit | no |
| IR 175 | EpsRetryCountdown | s | 1 | 0 | no | low | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 90 | EPSVoltageSet | V | 1 | 0 | no | high | Modbus 202, 208, 220, 230, 240; EG4 Connect 208, 220, 230, 240, 277 (240) |
| HR 91 | EPSFreqSet | Hz | 1 | 0 | no | high | Modbus 50, 60 (50) |
| HR 145 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 20-25 — EPS (off-grid) output

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 20 | `0x2000ea0e` u16 |
| IR 21 | `0x2000ea4a` u16 |
| IR 22 | `0x2000ea4c` u16 |
| IR 23 | `0x2000ea1a` u16 |
| IR 24 | `0x2000e898` u32 ÷ 10 |
| IR 25 | `0x2000e8a0` u32 ÷ 10 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 20 | **high:** Monitor Center (XR 60) shows `Veps(V)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), equal to the two legs added. Also black-box on the ARM and DSP together (`tools/xr60_behave.py offgrid`): the DSP compares it with 95 %, 87.5 %, 80 %, 75 % and 70 % of the set output voltage (HR 90) for its under-voltage fault |
| IR 21 | **low:** black-box on the ARM and DSP together (`tools/xr60_behave.py status`): four 4-bit codes, one for each of four on-grid DSP states (`0x04`, `0x0c`, `0x10`, `0x14`, lowest nibble first), saying why the unit last left that state. 1 = the ARM ordered a stop, 2 = fault, 3 = over-current or a parallel stop, 7 or 8 = grid lost; the other codes are not decoded. No XR 60 document names it |
| IR 22 | **low:** firmware only (📖 DSP code): bits 4-7 are set on leaving on-grid or grid-charge running (1, 3, 7, 10, 11), bits 12-15 on leaving off-grid (4, 5, 6, 12). What each value means isn't decoded, and no document names it |
| IR 23 | **high:** Monitor Center (XR 60) shows `Feps(Hz)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM (`tools/xr60_trace.py inputs`): on grid it follows IR 15, or IR 122 while the generator is the source; off grid it is the **set** frequency (HR 91), not a measurement |
| IR 24 | **high:** Monitor Center (XR 60) shows `Peps(W)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also `0x0806b47c` copies the word that feeds the EPS energy counter (IR 35); the energy counters give its unit: the word behind it adds up to 0.1 kWh in the matching counter. If the power flows don't add up, the firmware shows an estimate instead |
| IR 25 | **high:** Monitor Center (XR 60) shows `Seps(VA)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM (`tools/xr60_trace.py inputs`): off grid it is output voltage × current (238.0 V × 10.00 A = 2380), or the sum of IR 131 and 132 on split phase. The word is 0 on grid |

### IR 127-138 — EPS split-phase (L1N/L2N)

#### Where each register lives (XR 60, IR 127-138)

| reg | served from |
|---|---|
| IR 127 | `0x2000ea10` u16 |
| IR 128 | `0x2000ea12` u16 |
| IR 129 | `0x2000e804` u32 ÷ 10 |
| IR 130 | `0x2000e808` u32 ÷ 10 |
| IR 131 | `0x2000e810` u32 ÷ 10 |
| IR 132 | `0x2000e814` u32 ÷ 10 |
| IR 133 | `0x2000d072` u16 |
| IR 134 | `0x2000d118` u16 |
| IR 135-136 | `0x2000d11a` u32 |
| IR 137-138 | `0x2000d122` u32 |

#### Why these ratings (XR 60, IR 127-138)

| field | basis |
|---|---|
| IR 127, IR 128 | **high:** Monitor Center (XR 60) shows `epsVoltL1N(V)` and `epsVoltL2N(V)`, about 117 V each for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM and DSP together (`tools/xr60_behave.py offgrid`): the DSP compares each with half of the set output voltage (HR 90), in the same steps as IR 20 |
| IR 129, IR 130 | **high:** Monitor Center (XR 60) shows `pEpsL1N(W)` and `pEpsL2N(W)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM and DSP together (`tools/xr60_behave.py offgrid`): the off-grid overload counts each against 8.1, 10 and 12 kW, half of the levels for the total (16.2, 20 and 24 kW), so watts per leg |
| IR 131, IR 132 | **high:** Monitor Center (XR 60) shows `sEpsL1N(VA)` and `sEpsL2N(VA)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM (`tools/xr60_trace.py inputs`): on split phase and off grid, leg voltage × leg current (120.0 V × 10.00 A = 1200). 0 on grid, and 0 on a unit not set to split phase |
| IR 133 to IR 137/138 | **low name, medium unit:** black-box: counts 0.1 kWh, but from the total EPS power word, so L1 and L2 always read the same as IR 35. It is not a per-leg figure in the states run |

### HR 90-91 — EPS output V/F set

#### Where each register lives (XR 60, HR 90-91)

| reg | served from |
|---|---|
| HR 90 | `0x2000d5de` u16 |
| HR 91 | `0x2000d5e1` u8 |

#### Why these ratings (XR 60, HR 90-91)

| field | basis |
|---|---|
| HR 90 | **high:** EG4 Connect (XR 60) has "EPS Voltage" here. Also accepts only 202, 208, 220, 230 and 240 |
| HR 91 | **high:** EG4 Connect (XR 60) has "Grid Frequency" here. Also accepts only 50 and 60 |

### HR 145 — OutputPrioConfig (output priority)

#### Where each register lives (XR 60, HR 145)

| reg | served from |
|---|---|
| HR 145 | constant 0 |

#### Why these ratings (XR 60, HR 145)

| field | basis |
|---|---|
| HR 145 | **n/a (not served):** the register answers a constant and reads no RAM |

### IR 175 — EPS overload countdown

#### Where each register lives (XR 60, IR 175)

| reg | served from |
|---|---|
| IR 175 | `0x2000ea70` u16 |

#### Why these ratings (XR 60, IR 175)

| field | basis |
|---|---|
| IR 175 | **low:** firmware only: the DSP counts it down after an off-grid overload, and only while warning 28 is set (📖). No document names it |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 90 | EPSVoltageSet | — | — | — | no | n/a (inherited) | Modbus 202, 208, 220, 230, 240 (240) |
| HR 91 | EPSFreqSet | — | — | — | no | n/a (inherited) | Modbus 50, 60 (60) |
| HR 145 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 90-91 — EPS output V/F set

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### IR 20-25 — EPS (off-grid) output

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 20 VepsR | Modbus PDF p.8 | `VepsR` | R-phase off-grid output voltage, 0.1 V |
|  | 12000XP HMI | `Veps:` Data › UPS p1; overview area 5 middle line (no label) | 0.1 V, 1 dp; the overview rounds to whole V |
|  | 12000XP manual p.50, p.44 | `Veps` (UPS tab); area 5 `UPS/EPS output` | load voltage |
|  | Lux SNA-US 12K manual p.29 | `UPS (1)` (Data page) | the page carries the load voltage |
|  | 18kPV LCD | `Vups` Data › UPS (p15); home (p8) UPS block | 0.1 V, 1 dp |
|  | 18kPV manual p.30; LCD Menu Map p.14 | home figure `237.4V` by the UPS socket; `Vups` (glossary) | the L1-L2 voltage at the load terminals, RMS |
|  | Monitor Center Overview p.12, p.14 | `V Backup Output r(V)` (Chart › Backup Output); `Vo/Po/So` (Data History) | calls it the load's rated voltage; the history trio is for checking the load type and overload |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39) | `V Backup Output(V)` / `V Backup Output r (V)`; `Vo/Po/So` | as the Overview |
| IR 21 VepsS | Modbus PDF p.8 | `VepsS` | S-phase off-grid output voltage, 0.1 V |
|  | 12000XP HMI | `Run_Trace:` (high byte) and `NextStatus:` (low byte), Data › Other | two plain integers |
|  | 12000XP manual p.51 | `Run_Trace`; `NextStatus` (Other tab) | an engineering debug value; the inverter's next status |
|  | 18kPV LCD | `ExitReason1/2` Data › Other (p16), first value | a raw code |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `ExitReason1/2` (Data › Other figure); `ExitReason1/2` (glossary) | manufacturer's debug data; the map says the monitoring site shows the pair as `Vepss` and `Vepst` |
| IR 22 VepsT | Modbus PDF p.8 | `VepsT` | T-phase off-grid output voltage, 0.1 V |
|  | 12000XP HMI | `ExitReason2:` Data › Other (upper 12 bits only) | a plain integer |
|  | 12000XP manual p.51 | `ExitReason2` (Other tab) | engineering debug, normally blank |
|  | 18kPV LCD | `ExitReason1/2` Data › Other (p16), second value | a raw code |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `ExitReason1/2`; `ExitReason1/2` | as IR 21 |
| IR 23 Feps | Modbus PDF p.8 | `Feps` | off-grid output frequency, 0.01 Hz |
|  | 12000XP HMI | `Feps:` Data › UPS p1; overview area 5 bottom line | 1 dp (Data tab truncates, overview rounds) |
|  | 12000XP manual p.50, p.44 | `Feps` (UPS tab); area 5 | load frequency |
|  | Lux SNA-US 12K manual p.29 | `UPS (1)` (Data page) | the page carries the load frequency |
|  | 18kPV LCD | `Fups` Data › UPS (p15); home (p8) UPS block | 2 dp |
|  | 18kPV manual p.30; LCD Menu Map p.14 | home figure `49.99Hz`; `Fups` (glossary) | frequency at the load terminals, Hz |
|  | 6000XP LCD | area 5 (UPS), page 2 (no label) | 1 dp |
|  | 6000XP manual p.38 | `UPS1 Hz` (area 5 cycle) | one frequency for both legs (no UPS2 Hz) |
|  | Monitor Center Overview p.12 | `F Backup Output(Hz)` (Chart › Backup Output) | the frequency at the load |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59; 6000XP manual v1.1.7 p.29 (v1.6.3 p.37) | `F Backup Output(Hz)` / `F Backup Output (Hz)` | as the Overview |
| IR 24 Peps | Modbus PDF p.8 | `Peps` | off-grid inverter power, 1 W |
|  | 12000XP HMI | `Peps:` Data › UPS p1; overview area 5 top line | 0.1 W, 1 dp on the Data tab; whole W (rounded) on the overview |
|  | 12000XP manual p.50, p.44 | `Peps` (UPS tab); area 5 | active power of the load |
|  | Lux SNA-US 12K manual p.29 | `UPS (1)` (Data page) | the page carries the load's active power |
|  | 18kPV LCD | home (p8) UPS block power (no label; not the p15 `Pups` field) | whole W on a real unit |
|  | Monitor Center Overview p.12, p.14 | `P Backup Output(W)` (Chart › Backup Output); `Vo/Po/So` (Data History) | the power delivered to the load |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39) | `P Backup Output(W)` / `P Backup Output (W)`; `Vo/Po/So` | as the Overview |
| IR 25 Seps | Modbus PDF p.8 | `Seps` | off-grid apparent power, 1 VA |
|  | 12000XP HMI | `Seps:` Data › UPS p1 | shown with a tenth that is always 0 |
|  | 12000XP manual p.50 | `Seps` (UPS tab) | apparent power of the load |
|  | Lux SNA-US 12K manual p.29 | `UPS (1)` (Data page) | the page carries the load's apparent power |
|  | 18kPV LCD | `Sups` Data › UPS (p15) | whole VA |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Sups` (Data › UPS figure); `Sups` (glossary) | apparent power at the load terminals, VA |
|  | Monitor Center Overview p.12, p.14 | `S Backup Output(VA)` (Chart › Backup Output); `Vo/Po/So` (Data History) | the apparent power delivered to the load |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39) | `S Backup Output(VA)` / `S Backup Output (VA)`; `Vo/Po/So` | as the Overview |

| field | our description vs the Monitor Center |
|---|---|
| IR 20 VepsR | corrects: the glossaries call it the load's rated voltage; it is the measured EPS output voltage |
| IR 21 VepsS | — (silent; the 18kPV LCD Menu Map says the site labels it `Vepss`) |
| IR 22 VepsT | — (silent; the 18kPV LCD Menu Map says the site labels it `Vepst`) |
| IR 23 Feps | adds: the 0.01 Hz scale |
| IR 24 Peps | adds: the 1 W scale and that it reads 0 on-grid |
| IR 25 Seps | adds: the 1 VA scale |

#### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec`: case 20 `ldrh [0x2000ce5c+0x22]` (`0x2000ce7e`) raw; case 21 `(byte[+0xd8] << 8) | byte[+0xdb]` (`0x2000cf34`/`0x2000cf37`); case 22 `(u16[0x2000b910+0x25a] & 0xfff0) | (byte[+0x25c] & 0xf)`; case 23 `ldrh [+0x60]` (`0x2000cebc`) raw; case 24 `u32[0x2000d0e4+0x60] / 10`; case 25 `ldrh [0x2000d0e4+0x88]` raw (probe `reg_ram_trace.py`: `0x1234→0x1234`, `0x01d2` for ÷10).
- **HMI end:** UPS filler `sub_0800e3ba` (rows at `0x20001bd8…`) copies `+0x22` raw → `Veps` (fmt 0), `+0x60`×0xcccd>>19 (÷10) → `Feps` (fmt 10), `u32 d0e4+0x60` raw → `Peps` (fmt 3), `u16 d0e4+0x88`×10 → `Seps` (fmt 11). `Run_Trace`/`NextStatus` rows (Other tab) read `0x2000cf34`/`0x2000cf37`; `ExitReason2` reads `0x2000bb6a` (`hmi_data_trace.py`). IR 22's low nibble `0x2000bb6c` (byte) is written only by the USART2 tag parser `sub_08025ab8` (`0x08025f72`) and read only by the IR getter (`tools/ramxref.py 0x2000bb6c 0x2000bb6e`): no HMI row shows it, which is why IR 22 is only medium.
- **Overview (area 5):** `sub_0800b350` prints `(Peps+5)` digits 5..1 + `W`, `(Veps+5)` digits 5..1 + `V`, `(Feps+5)/10` as `NN.N` + `Hz` — i.e. all three rounded, not truncated (contrast the PV block, which truncates). It also shows an EPS icon when the bank mode byte is `0x40`/`0x80`/`0x88` (off-grid modes).
- **Overview (area 7, load):** `sub_0800b46c` prints `u32 0x2000d0e4+0x70` (the Data › Grid `Pload` source) truncated to whole W (`23456` → `2345W`) and animates the flow arrows when it is ≥ 501 (50.1 W). **No input register in IR 0-199 serves `0x2000d154`** (IR 170 serves the Data › LOAD `Pload`, `0x2000d168` — a different value), so area 7 has no register counterpart here.
- **Render check** (`/home/user/trace/ir-ups/run2.py`, `run4.py`, seeds re-applied on filler entry): `ce7e=2401, cebc=6002, ce8c=1203, ce8e=1198, d144=12345, d16c=1500, d148=6001, d14c=6344, d16e=700, d170=800` → Data › UPS p1 shows `Veps: 240.1V  Feps: 60.0Hz / VepsL1N: 120.3V  VepsL2N: 119.8V / Peps: 1234.5W  Seps: 1500.0VA / PepsL1N: 600.1W  SepsL1N: 700.0VA / PepsL2N: 634.4W  SepsL2N: 800.0VA`. Overview with `ce7e=2406, cebc=5996, d144=12345, d154=23456` → area 5 `1235W / 241V / 60.0Hz`, area 7 `2345W`.

#### IR 22's low nibble vs the 18kPV

The 18kPV serves IR 22 as one plain u16
(`0x20009a30`, written whole by its frame parser `sub_08021b9c` as `hi*256+lo`), which its LCD shows as
`ExitReason2`. The 12000XP doesn't: its getter (`0x0801e600`-`0x0801e612`) takes
`0x2000bb6a & 0xfff0` and ORs in `0x2000bb6c & 0xf`. In the USART2 tag parser `sub_08025ab8`,
`0x2000bb6c` is a **separate byte** of the same frame, stored right after `NextStatus`
(`0x2000cf37`) and two bytes to `0x2000db49`/`0x2000db4a`, and followed by `0x2000bb6d`. So the
12000XP's IR 22 splices a second status field into ExitReason2's low nibble, and the HMI
`ExitReason2` row (which shows `0x2000bb6a` whole) differs from IR 22 in those 4 bits. The
18kPV evidence therefore doesn't explain the nibble. It confirms the splice is specific to the
12000XP image ([docs/31](../../../31-factory-quirks.md) Q23).

#### IR 20 on-grid

**IR 20 tracks grid voltage a little low.** On-grid, IR 20 reads close to IR 12, about 1-2 V under it (about 1.3 V in the [monitoring log](#real-unit-monitoring-log-12000xp); a user report on another 12000XP saw about 2 V). Off-grid it reads the inverter's own output.

**Traced:** the ARM doesn't cause this. The IR 20 getter is a raw `ldrh` of bank `+0x22` with no mode test, and `+0x22` comes from its own field of the USART2 tag-2 frame (frame `+0x1b`), separate from grid R (`+0x17` → IR 12) ([docs/33](../../../33-usart2-telemetry-bank.md)). Any on-grid substitution would have to happen upstream in the DSP or safety CPU, and those images aren't traced for this field.

**Inference, not proven:** on-grid, the transfer relay ties the EPS/load port to the grid ([docs/18](../../../18-power-path-relays.md)). The EPS sense channel then measures grid voltage through the relay, and the small gap is relay/wiring drop plus a calibration mismatch between the two channels.

**Read IR 20 as "voltage at the load port, whatever feeds it", not "inverter output, 0 when idle".** Downstream maps shouldn't use IR 20 ≠ 0 to tell whether EPS is active; use the mode (IR 0, or IR 21's `NextStatus` byte `0x40`) instead.

**To settle it,** log IR 12/20/193/194/127/128 together. A gap that grows with backup-load current (per leg) points to relay drop, a gap that's a fixed percentage of grid voltage points to gain mismatch, and an exactly constant volt offset would point to an upstream computed value (then record it in [docs/31](../../../31-factory-quirks.md)).

#### Real-unit monitoring log (12000XP)

> Source: [real-unit monitoring log](../provenance.md#real-unit-monitoring-log). It covers one day
> at about 4-minute samples. It includes about 1.7 h off-grid, 17:01 to the end of the log. The raw
> IR 21/22 words are the server's `vepss`/`vepst` columns ×10. This is black-box evidence: it
> doesn't change the ratings.

- ✅ **IR 21 is two debug bytes (`Run_Trace << 8 | NextStatus`), not a voltage.** The server
  shows 513.6, 1281.6 or 1004.8 V. Those are the words below:

  | IR 21 | Run_Trace | NextStatus | when |
  |---|---|---|---|
  | `0x1410` | `0x14` | `0x10` | on-grid, battery idle |
  | `0x3210` | `0x32` | `0x10` | on-grid, AC charging (09:01-09:33) |
  | `0x2740` | `0x27` | `0x40` | off-grid (from 17:01) |

  NextStatus `0x10` on-grid and `0x40` off-grid match the bank mode bytes the trace gives
  (on-grid `0x04`/`0x10`; the overview's EPS icon for `0x40`/`0x80`/`0x88`).
- ✅ **IR 22 is a constant status word.** It reads `0x1040` on every sample, across on-grid,
  AC-charge and off-grid. That fits an ExitReason2-derived word with nothing to report. It doesn't
  explain the low nibble (`0x0`).
- ✅ **IR 24/25 (Peps/Seps) read 0 on every on-grid sample and carry the load off-grid**
  (Peps up to about 1.1 kW), matching the emulator's "non-zero only off-grid". Seps ≥ Peps on
  every off-grid sample.
- ✅ **IR 20 vs IR 127/128:** Veps is L1N + L2N to within 0.8 V on every sample.
- ✅ **IR 23 vs IR 15:** off-grid, the unit was really islanded and not just relabelled.
  IR 12 stayed at 243-247 V the whole time while grid import (IR 27) was 0. The
  gap between IR 12 and IR 20 grew from about 1.3 V on-grid to about 7 V, and Feps drifted from
  Fac. The switch happened at the same sample where IR 126 bit 8 (AC-First active) cleared
  ([IR 121-126](generator.md#real-unit-monitoring-log-12000xp)). The likely cause is an
  AC-First window ending at 17:00, but that's an inference: the log doesn't carry HR 152-157.
  ✅ Confirmed 2026-12-23: a `ceaa-0507` with AC First windows 00:00-17:00 and 21:00-23:59 (HR 152-155, read live) went off-grid at 17:00 and came back at 21:00.

#### Names and terminology

- **IR 20:** the Modbus PDF's `VepsR` "R-phase off-grid voltage", the HMI's `Veps` and the 12000XP manual's "load voltage" are the same quantity, the 12000XP's L1-L2 split-phase output. The Modbus PDF's R/S/T naming is the 3-phase 18kPV superset.
- **IR 24:** the Modbus PDF's "off-grid inverter power" and the 12000XP manual's "active power of load" are the same `Peps`.
- **IR 21/22:** whether a 3-phase image serves real S/T voltages here is not resolved.

#### Where the Modbus PDF is wrong

- **IR 22 on the 12000XP:** the Modbus PDF says EPS voltage T; the image serves `ExitReason2`'s upper 12 bits with an unexplained low nibble (`0x2000bb6c`). The nibble is still open.

### IR 127-138 — EPS split-phase (L1N/L2N)

#### Labels by source (IR 127-138)

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 127-128 EPSVoltL1N / L2N | Modbus PDF p.11 | `EPSVoltL1N` / `EPSVoltL2N` | EPS L1-N / L2-N voltage, 0.1 V |
|  | 12000XP HMI | `VepsL1N:` / `VepsL2N:` Data › UPS p1 | 0.1 V, 1 dp |
|  | 12000XP manual p.50 (Fig 14.10) | `VepsL1N` / `VepsL2N` | load-side L1-N / L2-N voltage |
|  | 18kPV LCD | `VupsL1N` / `VupsL2N` Data › UPS (p15) | 0.1 V, 1 dp |
|  | 18kPV manual v2.4.2 p.76 (Data › UPS figure); LCD Menu Map p.14 | `VupsL1N` / `VupsL2N` | each leg-to-neutral voltage at the load terminals, Vrms |
|  | 6000XP LCD | area 5 (UPS) pages 1 / 4 | whole volts |
|  | 6000XP manual p.38 (LCD area 5) | `UPS1 V` / `UPS2 V` | UPS1 = L1, UPS2 = L2 |
|  | Lux SNA-US 12K manual PDF page 33 (12000XP) | UPS (1) page | lists L1-N and L2-N load voltages |
| IR 129-130 Peps_L1N / L2N | Modbus PDF p.11 | `Peps_L1N` / `Peps_L2N` | EPS L1-N / L2-N active power, W |
|  | 12000XP HMI | `PepsL1N:` / `PepsL2N:` Data › UPS p1 | shown at 0.1 W from the RAM |
|  | 12000XP manual p.50 | `PepsL1N` / `PepsL2N` | per-leg active power of the load |
|  | 18kPV LCD | `PupsL1N` / `PupsL2N` Data › UPS (p15) | whole W |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `PupsL1N` / `PupsL2N` | per-leg real power at the load terminals, W |
|  | 6000XP LCD | area 5 (UPS) pages 3 / 5 | kW, 2 dp |
|  | 6000XP manual p.38 (LCD area 5) | `UPS1 kW` / `UPS2 kW` | per-leg UPS output power |
|  | Lux SNA-US 12K manual PDF page 33 (12000XP) | UPS (1) page | lists L1-N and L2-N load active power |
|  | Monitor Center Overview p.7 (Monitor › System Information, EPS) | `EPS L1N` / `L2N` | watts consumed on each output line |
| IR 131-132 Seps_L1N / L2N | Modbus PDF p.11-12 | `Seps_L1N` / `Seps_L2N` | EPS L1-N / L2-N apparent power, VA |
|  | 12000XP HMI | `SepsL1N:` / `SepsL2N:` Data › UPS p1 | VA |
|  | 12000XP manual p.50 | `SepsL1N` / `SepsL2N` | per-leg apparent power of the load |
|  | 18kPV LCD | `SupsL1N` / `SupsL2N` Data › UPS (p15) | whole VA |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `SupsL1N` / `SupsL2N` | per-leg apparent power at the load terminals, VA |
|  | Lux SNA-US 12K manual PDF page 33 (12000XP) | UPS (1) page | lists L1-N and L2-N load apparent power |
| IR 133-134 EepsL1N_day / L2N_day | Modbus PDF p.12 | `EepsL1N_day` / `EepsL2N_day` | per-leg EPS energy today, 0.1 kWh |
|  | 12000XP HMI | `EepsL1N_day:` / `EepsL2N_day:` Data › UPS p2 | 0.1 kWh |
|  | 12000XP manual p.51 (Fig 14.11) | `EepsL1N_day` / `EepsL2N_day` | per-leg load output for the day |
|  | 18kPV LCD | `EupsL1N_day` / `EupsL2N_day` Data › UPS (p15) | 0.1 kWh |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `EupsL1N_day` / `EupsL2N_day` | per-leg energy delivered today, kWh |
|  | Lux SNA-US 12K manual PDF page 34 (12000XP) | UPS (2) page | lists per-leg daily load output |
| IR 135-138 EepsL1N_all / L2N_all | Modbus PDF p.12 | `EepsL1N_all L/H` / `EepsL2N_all L/H` | per-leg lifetime EPS energy, 0.1 kWh, low then high word |
|  | 12000XP HMI | `EepsL1N_all:` / `EepsL2N_all:` Data › UPS p2 | 0.1 kWh |
|  | 12000XP manual p.51 | `EepsL1N_all` / `EepsL2N_all` | per-leg lifetime load output (the L2N line says "L1-N", a typo) |
|  | 18kPV LCD | `EupsL1N_all` / `EupsL2N_all` Data › UPS (p15) | 0.1 kWh |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `EupsL1N_all` / `EupsL2N_all` | per-leg energy delivered over the lifetime, kWh |
|  | Lux SNA-US 12K manual PDF page 34 (12000XP) | UPS (2) page | lists per-leg lifetime load output |

| field | our description vs the Monitor Center |
|---|---|
| IR 129 Peps_L1N | adds: unit and scale; it says only "watts on each line" |
| IR 130 Peps_L2N | adds: unit and scale |

The Monitor Center documents above are silent on: IR 127 EPSVoltL1N, IR 128 EPSVoltL2N, IR 131 Seps_L1N, IR 132 Seps_L2N, IR 133 EepsL1N_day, IR 134 EepsL2N_day, IR 135/136 EepsL1N_all, IR 137/138 EepsL2N_all. The site's data page has them, as `epsVoltL1N(V)`, `sEpsL1N(VA)`,
`eEpsL1NDay(kWh)` and so on, and agrees.

#### Trace evidence (12000XP, IR 127-138)

- **Modbus end:** `sub_0801deec` case 127/128 `ldrh [0x2000ce5c+0x30/+0x32]` raw; 129/130 `u32 [0x2000d0e4+0x64/+0x68] / 10`; 131/132 `ldrh [d0e4+0x8a/+0x8c]` raw; 133/134 `ldrh [0x2000c95c+0x36/+0x38]` (`0x2000c992/…994`); 135/136 `u32 [c95c+0x72]` and `>> 16`; 137/138 `u32 [c95c+0x76]` and `>> 16` (`reg_ram_trace.py`: IR 135 probe `0x1234`, IR 136 `0x0000` — low/high halves).
- **HMI end:** UPS filler `sub_0800e3ba` fills p1 from the same addresses (L1N/L2N V raw; P raw 0.1 W; S ×10) and p2 from `c95c+0x2a/+0x5a/+0x36/+0x72/+0x38/+0x76` (Eeps_day/all, EepsL1N_day/all, EepsL2N_day/all), all fmt 2.
- **Render check:** Data › UPS p1 rendered with seeds (see [IR 20-25](#ir-20-25--eps-off-grid-output) render line): `VepsL1N: 120.3V  VepsL2N: 119.8V`, `PepsL1N: 600.1W  SepsL1N: 700.0VA`, `PepsL2N: 634.4W  SepsL2N: 800.0VA`. Page 2 not rendered (harness cannot page inside Data tabs); the fmt-2 rendering itself, including u32 values above 0xFFFF, is proven on Data › Solar.

### HR 90-91 — EPS output V/F set

#### Labels by source (HR 90-91)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 90 EPSVoltageSet | Modbus PDF p.19 | `EPSVoltageSet` | off-grid output voltage level, 1 V: 230, 240, 277, 208 |
|  | 12000XP HMI | `EPS Voltage Set:` Settings › Application p1/4, row 1 | six options, each rendered: `208/120 V`, `220/110 V`, `230/115 V`, `240/120 V`, `200/100 V`, `127/220 V` |
|  | 12000XP manual p.54 | `EPS Voltage Set` (Application tab, page 1/3) | sets the output voltage; the same six options, 110/220 marked default |
|  | 6000XP LCD | setting `04`, UPS area, first view | shows the volts HR 90 serves (208/220/230/240/200/127) |
|  | 6000XP manual p.40 | setting 4 `UPS Output Voltage and Frequency`, `AC Output Voltage:` | 200, 208, 220, 230, 240 VAC, default 240 |
|  | Lux SNA-US 12K manual p.32 (12000XP) | `Application` page 1 | LOAD output voltage options 240, 230, 220, 208, 200 |
|  | Lux SNA-US 6000 manual p.28 (6000XP) | setting 4 `UPS Output voltage and frequency`, `AC Output voltage` | 200, 208, 220, 230, 240 V, default 230 |
|  | 12000XP manual p.67 (§16 Monitor Center) | `EPS Voltage Set(V)` | set to suit the rated grid voltage |
|  | 6000XP manual v1.6.3 p.24, p.28; v1.1.7 p.18, p.21 (End User / Installer Settings) | `EPS Voltage Set(V)` | the inverter's output voltage |
|  | 18kPV manual v2.4.2 p.47 (Installer Settings, a Monitor Center chapter) | `EPS Voltage Set(V)` | the inverter's output voltage; no values |
|  | Monitor Center Overview p.20, p.28 | `EPS Voltage Set(V)` | set to suit the (rated) grid voltage; p.28 options 202, 208, 220, 230, 240 |
| HR 91 EPSFreqSet | Modbus PDF p.19 | `EPSFreqSet` | off-grid output frequency, 1 Hz: 50, 60 |
|  | 12000XP HMI | `EPS Frequency Set:` Settings › Application p1/4, row 2 | `50Hz` / `60Hz`, both rendered |
|  | 12000XP manual p.54 | `EPS Frequency Set` (Application tab, page 1/3) | sets the output frequency; 60Hz marked default |
|  | 18kPV LCD | `Grid Freq` Advanced page (p43 editable; shown on p44, p45) | icon `50` / `60` |
|  | 18kPV manual p.50 | `Grid Frequency` (Advanced Settings; figure `Grid Freq`) | the rated grid frequency; set 60 Hz by hand when there is no grid and the loads are 60 Hz |
|  | 18kPV LCD Menu Map | `Grid Freq` | the grid's frequency in Hz |
|  | 6000XP LCD | setting `04`, UPS area, second view | `50.0` / `60.0` |
|  | 6000XP manual p.40 | setting 4, `AC Output Frequency:` | 50, 60 Hz, default 60 |
|  | Lux SNA-US 12K manual p.32 (12000XP) | `Application` page 1 | LOAD output frequency 50 or 60 Hz |
|  | Lux SNA-US 6000 manual p.28 (6000XP) | `AC Output frequency` | 50 Hz (default) or 60 Hz |
|  | 12000XP manual p.67 (§16 Monitor Center) | `EPS Frequency Set(Hz)` | the inverter's output frequency |
|  | 6000XP manual v1.6.3 p.24, p.28; v1.1.7 p.18, p.21 (End User / Installer Settings) | `EPS Frequency Set(Hz)` | the inverter's output frequency |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings, a Monitor Center chapter) | `Grid Frequency` | same meaning as the v2.7.6 text |
|  | Monitor Center Overview p.22, p.40 | `Grid Frequency(Hz)` / `Grid Frequency` | the rated grid frequency (the 18kPV's wording for this register); follows a 50 Hz grid by itself, set 60 Hz by hand with no grid and 60 Hz loads |

| field | our description vs the Monitor Center |
|---|---|
| HR 90 EPSVoltageSet | corrects: the Overview's p.28 list (with 202) is the 18kPV's; the 12000XP and 6000XP take 200 and 127 instead. Adds: the per-model defaults |
| HR 91 EPSFreqSet | adds: the 12000XP/6000XP EPS meaning (the Overview lists no EPS frequency setting) and the 18kPV table reload. Its "follows a 50 Hz grid automatically" is not traced |

#### Trace evidence (12000XP, HR 90-91)

- **Storage:** both live in one packed config byte `0x2000c86d` (`0x2000c85c+0x11`): bits 0-2 = EPS-voltage **code** 0-5, bit 3 = 60 Hz flag (bit 5 is HR 146 LineMode, see [grid](grid.md)).
- **Modbus end:** HR getter `sub_0801d48c` case 90 reads `+0x11 & 7` and decodes through `sub_0801288a`: code `0→208, 1→220, 2→230, 3→240, 4→200, 5→127` (codes 6/7 → 230). Case 91 reads bit 3 through `sub_08012902`: `0→50, 1→60`. The write path in `sub_0801f596` checks the value is one of the six voltages / 50 or 60, re-encodes (`sub_080128c4` / `sub_08012920`) and stores the code / bit back into `+0x11`.
- **HMI end:** row drawers `sub_08008dc0` (voltage: `+0x11 & 7`, option table `0x0802ad00`, 6 × 10-char strings) and `sub_08008e2a` (frequency: bit 3, table `0x0802ad10`); their edit callbacks `sub_08008d34` / `sub_08008e08` write the same bits (`bfi` into `+0x11`). The option string index **is** the stored code, so register value ⇄ HMI text is fixed by the code table on both sides.
- **Render check:** seeded `+0x11` with codes 0-5 (alternating the 60 Hz bit) → Settings › Application p1 shows `208/120 V`, `220/110 V`, `230/115 V`, `240/120 V`, `200/100 V`, `127/220 V` in order, and `50Hz`/`60Hz` following bit 3.

#### Names and terminology (HR 90-91)

- **HMI writes the pair larger-first** (`240/120 V`), the 12000XP manual smaller-first (`120/240`); same option. The register value is the HMI's *first* number — L-L for split-phase options, but `127` (L-N) for the three-phase `127/220 V` option.
- **Modbus PDF vs firmware value list:** the Modbus PDF lists `277`; the 12000XP rejects it, and the HMI and 12000XP manual both give the six-value list. Downstream maps should use the six firmware/HMI values.
- **18kPV wording:** the 18kPV LCD and manual call HR 91 `Grid Freq` / "Grid Frequency", the Modbus PDF `EPSFreqSet` (off-grid output frequency). Same setting: on the 18kPV it sets both the off-grid output frequency and, by reloading the grid-protection table, the rated grid frequency.
- **DSP push encoding:** the push byte is the config code itself. Capturing block 0 `0x1a` on the factory after each single HR 90 write gave `208→0, 220→1, 230→2, 240→3, 200→4, 127→5`. A write of 277 is rejected and leaves the default 220, so the byte then reads `0x01`; that isn't a code for 277. [block-00](../../ARM-USART3-DSP/block-00-output-priority.md) and our encoder (`dsp_eps_volt_sel`, `src/dsp/dsp_config.c`) use these codes.

#### Conflicts

- **HR 91 default (12000XP):** the cold-boot config reads 50, but the 12000XP manual (p.54) underlines 60Hz as the default, while its
  own Fig 14.19 screenshot shows `50Hz`. Cosmetic: a commissioned US unit is set to 60.

### HR 145 — OutputPrioConfig (output priority)

#### Labels by source (HR 145)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 145 OutputPrioConfig | Modbus PDF p.23 | `OutputPrioConfig` | output priority, 0-3: 0 battery first, 1 PV first, 2 AC first |

| field | our description vs the Monitor Center |
|---|---|
| HR 145 OutputPrioConfig | — |

#### Trace evidence (12000XP, HR 145)

- **Modbus end:** no RAM behind the register (`reads=[]`, probe `→ 0x0000`); the write handler `sub_0801f596` rejects it as not writable (exception 2, black-box sweep T24).
- **HMI end:** none. No string in the image contains "Prio", "Output Priority", "Bat First", "PV First" or "SBU". A scan finds only `AC First` (the window page title), `PVChg First Stop Volt/SOC`, and the fault text `OutputVoltHigh`.
- **Where AC-First is decided on this image:** by the AC-First time windows evaluated ARM-side against the RTC (HR 152-157 → IR 126 bit 8), not by a stored priority enum.

#### DSP push byte `0x1E`

The ARM → DSP type-1 push ([`docs/08`](../../../08-arm-dsp-config-protocol.md),
[`docs/10`](../../../10-dsp-config-field-map.md), [`ARM-USART3-DSP`](../../ARM-USART3-DSP/README.md)) carries an output
priority at config block 0 frame offset `0x1E` → DSP `0xADA8`, but not HR 145:

- Emulating the block-0 filler `0x08026830` on `ceaa-07xx_vE_260214.bin` shows the byte is written from an **immediate 3**
  (`movs r2,#3` @`0x080268c6`) with no RAM read. It is 3 at boot and after every HR 90 write tried.
- Our firmware sends the same constant (`src/dsp/dsp_config.c`).
- The DSP does have the enum (`0xADA8 == 2` ⇒ AC First), but the 12000XP ARM never sends 2 there.
- See also [block-00](../../ARM-USART3-DSP/block-00-output-priority.md) and
  [hr-controlled-fields](../../ARM-USART3-DSP/hr-controlled-fields.md).

### IR 175 — EPS overload countdown

#### Labels by source (IR 175)

The Modbus PDF is silent on every register here, so no row cites it.

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 175 | 18kPV LCD | `EPS overload clear in:` … `S` alarm page (p49) top bar, VP `50B9` | shown only while W028 is set |
|  | 18kPV manual p.72 | `Off-grid overload` (alarm table) | overload on the LOAD terminal; no countdown |
|  | 18kPV LCD Menu Map p.9, p.16 | `Offgrid overload` | as the manual; no countdown |
|  | Monitor Center live-data page | `EPS overload recovery time` | a countdown in seconds, only when the unit has one running |

#### IR 175: the EPS-overload recovery countdown

18kPV. Found by listing the RAM that the 18kPV's LCD code loads only behind a condition (a static sweep of
the telemetry filler `sub_08033d4c`, the settings filler `sub_08035600` and the helpers they and
`sub_08037400` call, compared with a cold emulated run). IR 175 is served raw from u16 `0x20009a4c`.
The helper `sub_080354cc` (called from `sub_08037400` @`0x08037912`, not from the cold filler run):

- if bit 4 of byte `0x2000961b` (= IR 63 bit 12, **W028 EPS overload**) is set and `0x20009a4c` ≠ 0,
  it writes that word, byte-swapped, to VP `50B9` and clears VP `50BA`;
- otherwise it writes `50B9` = 0 and `50BA` = 1.

Seeded and run directly: W028 clear, 30 → `50B9` 0, `50BA` 1; W028 set, 30 / 299 / 4660 →
`50B9` 30 / 299 / 4660, `50BA` 0; W028 set, 0 → `50B9` 0, `50BA` 1. IR 175 serves the same values.
VP `50B9` is the top bar of the alarm page (p49), u16 5.0 with unit `S`, after the painted text
`EPS overload clear in:`. VP `50BA` (icon 237) is drawn at the bar's left edge while there is nothing
to count (by the look of it a mask over the text; the icon wasn't checked). So IR 175 is the seconds
left before the inverter retries after an EPS overload. The home page (p8) has the same pair one VP
lower, `50B7`/`50B8` with unit `S`, filled by `sub_08035468` from `0x20009a06` while `0x20009b09` = 1
(a `Connect in: xxx S` countdown, per the LCD Menu Map's home image); no input register serves
`0x20009a06`.

**Rating: medium.** LCD only: the 18kPV manual lists the `Off-grid overload` alarm (W028) but no
countdown, and the Modbus PDF has no IR 175 row. On the 12000XP IR 175 reads 0.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **IR 24 and overload on the 6000XP (factory):** [`test_6000xp_power_factory_only.py`](../../../../tests/test_6000xp_power_factory_only.py) (`make test-6000xp-power`) `test_load_in_an_outage_comes_from_the_battery` (2 kW) and `test_overload_in_an_outage_stops_the_output` (9 kW: W028, then off).
- **HR 226 bit 4, neutral bond, 6000XP (factory):** [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py) (`make test-regressions`) `test_neutral_bond_closes_off_grid`: the relay closes off grid on DSP `0C`, `0E` and `15`, never on `0D`.

### IR 20-25 — EPS (off-grid) output

- **Load-power derivation (factory oracle):** `test_load_power_derivation` in [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) seeds the signed safety-CPU bank words and checks IR 24 (Peps = 0 on-grid; follows the EPS-port word off-grid) on-grid and off-grid.
- **IR 20 (VepsR) / IR 23 (Feps):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`veps_r`, `feps`), asserted by `test_safety_cpu_telemetry_reaches_modbus`.
- **IR 24 (Peps) / IR 25 (Seps):** ARM-computed, served (T07) — [`test_telemetry.py`](../../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../../tests/telemetry_contract.py): **Peps** is scaled `IR = (uint16_t)(internal_0.1W / 10)`; **Seps** (apparent power) is served **1:1 in VA** (no /10 — its getter reads a u16 source). Host [`test_telemetry.c`](../../../../tests/test_telemetry.c).
- **IR 21 / 22 (VepsS / VepsT):** _No automated test exercises this register yet — a focused test is welcome._

### IR 127-138 — EPS split-phase (L1N/L2N)

- **IR 127 / 128 (EPSVoltL1N / L2N):** live safety-bank mirrors (`+0x30` / `+0x32`),
  served verbatim. In the shared `SAFETY_TELEMETRY` contract
  ([`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py)) and asserted ours==factory
  by `test_safety_cpu_telemetry_reaches_modbus` and the per-image
  `test_arm_sim_self_only.py` / `test_arm_sim_factory_only.py` sweeps (T27). Our
  firmware serves them from the bank in [`safety_cpu.c`](../../../../src/safety/safety_cpu.c)
  (`PUT(IR_EPS_VOLT_L1N/L2N, +0x30/+0x32)`); verified on ceaa-07xx.
- **IR 129-138 (Peps / Seps / Eeps L1N/L2N):** ARM-computed / accumulated per leg —
  like the gen power/energy (IR 123-125), these need the EPS power path + accumulator
  exercised, not reachable through telemetry ingest alone. A characterized hand-off.

### HR 90-91 — EPS output V/F set

- **Parallel settings sync (HR 91, group 1):** [`tools/parallel_probe.py`](../../../../tools/parallel_probe.py) `overwrite` (factory ARM, emulator). On a slave, a dongle write HR 91 = 60 is stored and sets the "changed locally" bit; the master's value 50 arriving with adopt bit 1 puts HR 91 back to 50, and without the bit it is ignored ([docs/52](../../../52-parallel-operation.md) §6). Not in `make test` (probe tool).
- **HR 90 (EPSVoltageSet):** HMI enum edit — [`test_hmi.c`](../../../../tests/test_hmi.c) (`HR_EPS_VOLT_SET`, clamp + write).
- **DSP config-push (T10/T25):** HR 90 and HR 91 share the packed config-frame byte **block 0 @0x1a** (low byte of DSP `0xAD83`): HR 90 EPS voltage → the 3-bit config code (`208→0, 220→1, 230→2, 240→3, 200→4, 127→5`, factory-captured per value), HR 91 EPS frequency → bit `0x08` when 60 Hz (factory-decoded). Routing verified ours==factory in [`test_dsp_push.py`](../../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`), and the value byte-for-byte in `test_ours_matches_factory_absolute` (HR 90 = 127 → code 5). All six codes and the freq bit are locked in [`test_dsp_config.c`](../../../../tests/test_dsp_config.c). See the [HR→push matrix](../../ARM-USART3-DSP/hr-push-matrix.md).

### HR 145 — OutputPrioConfig (output priority)

- **HR 145 (OutputPrioConfig):** [`test_settings_validate.c`](../../../../tests/test_settings_validate.c) checks the write is refused (exception 2, matching the factory sweep in [`wrsem_expected.py`](../../../../tests/wrsem_expected.py)). [`test_dsp_config.c`](../../../../tests/test_dsp_config.c) checks block 0 `0x1e` is the constant 3 whatever HR 145 holds, and [`test_dsp_push.py`](../../../../tests/test_dsp_push.py) `test_ours_matches_factory_absolute` compares that byte ours-vs-factory.
- **Not covered:** our own HMI model (`src/hmi/hmi_model.c`) still offers an `Output Prio` item writing HR 145. The factory HMI has no such item. Left as an our-firmware design choice.

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): the XR 60 settings that the app has went from medium to high.

### IR 20-25 — EPS (off-grid) output

- 2026-12: IR 21 and 22 were split into one row per meaning. The 12000XP's IR 22 went from conflict to medium as `ExitReason2`: the evidence
  didn't change, the conflict was with the Modbus PDF's name, and the unexplained low nibble keeps it from high.
- 2026-12, [ARM-parity rule A](../provenance.md#6000xp-lift-rules-owner-decision-2026-12): IR 20, IR 24, IR 25 on the 6000XP went from low to very high, and IR 21 from low to high.
- IR 21 and IR 22 were labelled "EPS voltage S / L2 (two bytes combined)", here and in docs/33 §2. That was the Modbus PDF name applied to an unexplained byte pair. IR 21 on the 12000XP was rated conflict until the trace resolved it.
- IR 23 on the 12000XP was called "ARM-derived". The getter reads the bank directly.
- 18kPV: IR 25 was medium until the older manual revisions were read, and IR 24 was medium until the photo of a unit's home page settled its unit.

### IR 127-138 — EPS split-phase (L1N/L2N)

- 2026-12: all fields on the 18kPV raised from medium to very high. First the names, from the older manuals' Data › UPS figure;
  then the units, from the LCD Menu Map. Before that the LCD was the only rating source.
- 2026-12: IR 131-138 on the 6000XP raised from low to very high by ARM-parity rule A.

### HR 90-91 — EPS output V/F set

- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 90 on the 18kPV went from medium to high.
- 2026-12, **corrected:** the DSP push byte was recorded as `277→1`. The write of 277 had been refused, and the byte showed the
  default 220.
- 2026-12: HR 91's link to the 18kPV LCD (VP `5113`) was found.
- 2026-12: the GridBOSS section was added.

### HR 145 — OutputPrioConfig (output priority)

- 2026-12: this file, [block-00](../../ARM-USART3-DSP/block-00-output-priority.md) and
  [hr-controlled-fields](../../ARM-USART3-DSP/hr-controlled-fields.md) used to say HR 145 is dongle-writable, persisted to
  config flash, stored at `0x2000a343` and pushed as byte `0x1E`. The block-0 emulation disproved it. The `0x2000a343`
  address came from an earlier address map.
- An earlier relay-gating draft confused HR 145 = 2 with `State == 2`; corrected in
  [`docs/18`](../../../18-power-path-relays.md).
