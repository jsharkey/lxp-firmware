# Grid voltage, frequency and type

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP IR 13; 18kPV IR 12-15, 193-194, HR 203, 205; 6000XP IR 14, 193-194, HR 146; XR 60 HR 146, 203, 205.

**Also on this subject:**

- [arc-fault](arc-fault.md): IR 140 Grid L1-N voltage; IR 141 Grid L2-N voltage

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 12 | VacR | all | Grid voltage | Grid voltage. L1-L2 on a split-phase unit. **12000XP:** The safety CPU's own sample. **6000XP:** The LCD shows only the two legs (IR 193 and 194). | HMI trace |
| IR 13 | GenVoltMirror | 12000XP, 6000XP | Generator voltage (copy) | The same word as GenVolt (IR 121), so publish only one of them. | HMI trace |
| IR 13 | NoDisChgReason | XR 60 | No-discharge / no-charge reason | Two debug codes for why the battery may not discharge or charge. **XR 60:** Low byte: why discharging isn't allowed. High byte: why charging isn't. The codes are listed under XR 60 in the IR 12-14 file. 0 = none since the start. It keeps the last reason after charging or discharging is allowed again. | HMI trace |
| IR 13 b0-7 | NoDisChgReason | 18kPV | No-discharge / no-charge reason | Two debug codes for why the battery may not discharge or charge. **18kPV:** The last reason why the battery wasn't allowed to discharge, which the LCD shows as two digits. The high byte is the last reason why it wasn't allowed to charge. Neither is cleared when the reason has gone. Discharge: 1 not permitted, 2 the battery voltage reading collapsed (under about 4 V), 3 the battery converter's DC bus reading is over 20 V above the main one, 4 at start-up the DC bus wasn't 6 times the battery voltage, 5 the on-grid cut-off. Charge: 1 not permitted, 2 as discharge 4, 4 battery over 61.0 V. Before App 0x17 the two bytes are the other way round. | HMI trace |
| IR 14 | StatusFlags | 12000XP, 6000XP | Status flags | Battery and charging flags from the DSP. Bit 0 battery present, bits 1 and 5 battery low by voltage and SOC, bits 2 and 3 cut-off by voltage and SOC, bits 4 and 6 battery voltage too high, bit 10 generator charging wanted, bit 11 discharging allowed, bit 12 charging allowed, bit 13 grid charging wanted, bit 14 generator charging wanted, bit 15 on-grid discharge ended. **12000XP:** Bit 12 usually equals IR 95 bit 0, because charging needs the battery's permission. **6000XP:** The same bits as on the 12000XP. A flag word, not a voltage. | firmware trace |
| IR 14 | GridOnOffCount | 18kPV, XR 60 | Grid on/off count | How often the unit has switched between grid-tied and off-grid, counting both ways. Wraps at 65535. **XR 60:** Counts moves between grid and off-grid running. | HMI trace |
| IR 15 | Fac | all | Grid frequency | Grid frequency. **12000XP:** The safety CPU's own sample. | HMI trace |
| IR 193 | VgridL1N | all | Grid L1-N voltage | Split-phase grid voltage, L1 to neutral. **18kPV/XR 60:** Not served. | HMI trace |
| IR 194 | VgridL2N | all | Grid L2-N voltage | Split-phase grid voltage, L2 to neutral. **18kPV/XR 60:** Not served. | HMI trace |

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 146 | LineMode | AC input range | The AC input voltages that the inverter accepts: wide (90-280 V) for appliances, or narrow (170-280 V) with a faster transfer. 0 = APL (wide); 1 = UPS (narrow). **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |
| HR 203 | GridRegulation | Grid regulation | The grid safety standard. A write reloads the grid-protection settings. 0 = UL 1741 & IEEE 1547; 1 = HECO (Hawaii); 2 = California Rule 21; 3 = South Africa; 4 = General; 5 = LUMA (Puerto Rico); 6 = KIUC (Kauai); 7 = VDE 0126; 8 = AS 4777 (Australia); 9 = New Zealand; 10 = CGC (China); 11 = G99 (UK); 12 = G98 (UK); 13 = VDE-AR-N 4105 (Germany); 14 = CEI 0-21 (Italy); 15 = EN 50438; 16 = EN 50438 (Finland); 17 = Japan; 18 = PEA (Thailand); 19 = MEA (Thailand); 20 = EN 50438 (Ireland); 21 = Czech Republic; 22 = Barbados; 23 = CEI 0-21 Areti (Italy); 24 = EN 50549; 25 = Denmark; 26 = Regulation 1; 27 = Regulation 2; 28 = Regulation 3; 29 = Regulation 4; 30 = Regulation 5; 31 = Regulation 6. **18kPV:** With HR 1 bit 3 set, a write takes only 0, 1, 2, 5 and 6; with it clear, 3, 4 and from 7 on, without a check at 31. ⚠️ The same number selects another grid standard on App 0x0A and 0x0D (from 7 up), from 0x1F (10) and from 0x27 (7, 10, and 26 and up). **XR 60:** With HR 1 bit 3 clear, the default. A write from 7 on isn't checked. EG4 Connect's codes differ from 3 up: 3 is Puerto Rico, 4 Kauai and 5 Brazil there. **GridBOSS:** An accepted write also restarts the unit, even with the value it already had. It changes HR 0 and HR 25-62. **12000XP/6000XP:** Not served. | HMI trace |
| HR 205 | GridType | Grid type | The nominal voltage and layout of the grid. 0 = 240/120 V; 1 = 208/120 V; 2 = 240 V; 3 = 230 V; 4 = 200/100 V. **18kPV:** With HR 1 bit 3 set, a write takes 0 and 1; with it clear, 3 and 4. It never takes 2. Writing 0 also sets HR 90 to 240. **XR 60:** With HR 1 bit 3 set, a write takes 0 and 1; with it clear, 3 and 4. Writing 4 also changes HR 90. **GridBOSS:** Reloads HR 25-62: 0 for 240 V, 1 for 208 V. **12000XP/6000XP:** Not served. | HMI trace |

<!-- End of the generated part. -->

### IR 12-14 — VacR / VacS / VacT (grid voltage)

`models` says where a row applies; a register with two meanings has two rows ([rules](../provenance.md#registers-whose-meaning-differs)).

## Behavior

### IR 12-14 — VacR / VacS / VacT (grid voltage)

- ⚠️ **Not on a GridBOSS.** IR 12-14 there are [load and generator currents](gridboss-voltages-powers.md).
- **Only IR 12 is a grid voltage,** in 0.1 V, on every model. IR 13 and 14 aren't the Modbus PDF's S- and T-phase voltages
  on any traced model.
- **IR 13 and 14 mean different things per model:**

  | | 12000XP | 18kPV | 6000XP | XR 60 |
  |---|---|---|---|---|
  | IR 13 | generator voltage, 0.1 V (= IR 121) | packed byte pair, low byte = no-discharge / no-charge reason | generator voltage, 0.1 V (= IR 121) | low byte = no-discharge reason, high byte = no-charge reason |
  | IR 14 | status flags | grid on/off event count | served, not traced | grid on/off event count |
- **Per-leg grid voltages** are elsewhere: IR 193/194 on the 12000XP and 6000XP, IR 140/141 on the 18kPV
  ([IR 153-235](#ir-193-194--grid-leg-voltages)).
- **The 18kPV's `OCP/Grid OnOff Cnt` row is two registers,** IR 67 (OCP count) then IR 14. Each is a whole u16; don't decode
  IR 14 as a packed pair.

### IR 15 — Fac (grid frequency)

- ⚠️ **Not on a GridBOSS.** IR 15 there is [the generator L2 current](gridboss-voltages-powers.md).
- **The register is always 0.01 Hz per count**, on all three models. Publish 2 dp.
- **Screens differ only in decimals:** the 12000XP and 6000XP show 1 dp, the 18kPV 2 dp. For parity with the 12000XP HMI use
  1 dp; its two screens round differently (the Data tab truncates, the overview rounds half up).

### HR 146 — LineMode

- **Only 0 and 1 can be written:** 0 = `APL`, 1 = `UPS`. The 12000XP and 6000XP store a single bit, so the Modbus PDF's
  2 = GEN can't be stored in any state.
- **Not served on the 18kPV:** it reads 0, and a write is acknowledged but not stored.
- **What it does:** sets the accepted AC input voltage window and how fast the inverter transfers.

| value | text | input window | transfer time (Modbus PDF only) |
|---|---|---|---|
| 0 | `APL` | 90-280 V | 20 ms |
| 1 | `UPS` | 170-280 V | 10 ms |

### IR 193-194 — grid leg voltages

The Modbus PDF's input table **ends at IR 152** (p.12), so it is silent on every register here. The IR 521-598 block is
in [`diagnostics`](diagnostics.md).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 12 | VacR | V | 0.1 | 1 | yes | very high | yes (area 6, grid V (grid branch)) |
| IR 13 | GenVoltMirror | V | 0.1 | 1 | yes | high | yes (area 6, V in the generator branch: the same RAM as IR 121) |
| IR 14 | StatusFlags | bits | — | — | no | medium | no |
| IR 15 | Fac | Hz | 0.01 | 2 (HMI shows 1) | yes | very high | yes (area 6, grid Hz (grid branch)) |
| IR 193 | VgridL1N | V | 0.1 | 1 | yes | high | no |
| IR 194 | VgridL2N | V | 0.1 | 1 | yes | high | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 146 | LineMode | enum | 1 | 0 | yes | very high | HMI 0-1; Modbus 0-1; Monitor Center 0-1; EG4 Connect 0-2 (0) |
| HR 203 | GridRegulation | — | — | — | no | n/a (not served) | — |
| HR 205 | GridType | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 12-14 — VacR / VacS / VacT (grid voltage)

> Firmware: `ceaa-07xx`.

#### Where the data comes from

| reg | served from | shown as |
|---|---|---|
| IR 12 | u16 `0x2000ce7c` raw (`BANK+0x20`) | `Vgrid:` Data › Grid p1 row 1; overview area 6 under the pylon icon; 0.1 V, 1 dp on both |
| IR 13 | u16 `0x2000ce84` raw (`BANK+0x28`), the same RAM as IR 121 | `Vgen:` Data › Grid p1; overview area 6 when the AC source is the generator (IR 77 bit 0 = 1, generator icon); 0.1 V, 1 dp |
| IR 14 | u16 `BANK+0xb6`, with bit 10 replaced by the ARM | nothing |

- **The bank arrives over USART2** and was taken for a safety CPU's own measurement
  ([`docs/33`](../../../33-usart2-telemetry-bank.md), [`docs/wiring/ARM-USART2`](../../ARM-USART2-safety.md)). ⚠️ The
  frame has the DSP's own layout, and IR 14 is a DSP variable ([docs/71](../../../71-xp-status-words.md)), so the DSP is the likely source of all of it.
- **IR 13 isn't a grid leg.** The HMI's `VgridL1N`/`VgridL2N` rows come from `BANK+0x2c`/`+0x2e` (IR 193/194).
- **IR 14 is a status word:**
  - **bit 10** = generator charging active, set by the ARM from `0x2000d9ca` bit 3 (docs/18, HR 194-198);
  - **bit 11** = discharging allowed, set by the DSP and tested by the generator-charge logic `sub_08035050`;
  - all bits are listed in [docs/71](../../../71-xp-status-words.md#ir-14-both-bit-10-comes-from-the-app-the-rest-from-the-dsp). Bits 12 and 13 fit a
    [real unit's log](#real-unit-monitoring-log-12000xp).

#### Why these ratings

| field | basis |
|---|---|
| IR 12 | **very high,** name and unit: HMI `Vgrid` 0.1 V + 12000XP manual p.50 (Fig 14.9), p.44 (Fig 14.2, Table 14.1 area 6 "grid and generator information") + Modbus PDF p.8 |
| IR 13 | **high name:** HMI `Vgen` + 12000XP manual p.50 (Fig 14.9) agree on generator voltage, and the trace ties the register to that RAM, so the Modbus PDF's S-phase meaning doesn't apply. **Unit very high:** HMI 0.1 V + 12000XP manual + Modbus PDF |
| IR 14 | **medium:** firmware trace, and the captures from a real unit vary with the mode as it says. No HMI row; 12000XP manual silent. The Modbus PDF's T-phase voltage doesn't apply here |

### IR 15 — Fac (grid frequency)

- **Served from:** the USART2 safety bank, `BANK+0x5e` (`0x2000ceba`), raw, 0-65535. It is the safety CPU's own
  grid-frequency measurement ([`docs/33`](../../../33-usart2-telemetry-bank.md)).
- **Shown as:** `Fgrid:` Data › Grid p1 row 1 (right), 0.1 Hz truncated (`6005 → 60.0Hz`); and overview area (6), above
  the grid voltage, `xx.xHz` rounded (`6005 → 60.1Hz`), on the grid branch only (IR 77 bit 0 = 0).

#### Why these ratings (IR 15)

| field | basis |
|---|---|
| IR 15 | **very high:** HMI `Fgrid` + 12000XP manual p.50 (Fig 14.9, `0.0Hz`) and p.44 (area 6, Table 14.1 / Fig 14.2) + Modbus PDF p.8 (0.01 Hz). The render check proves the HMI's 1 dp against the register's 0.01 Hz |

### HR 146 — LineMode

- **Served from:** bit 5 of the packed config byte `0x2000c86d`, shared with HR 90 (bits 0-2) and HR 91 (bit 3).
- **Shown as:** `AC Input Range:`, Settings › Application p1/4 row 3, `APL` or `UPS` (both rendered). There is no GEN option.
- **Writes:** 0-1 accepted; anything else gets exception 3. That is structural, not a precondition: the field is one bit wide.
- **Side-effects:** persisted to config flash and pushed to the DSP in the config snapshot
  ([`docs/08`](../../../08-arm-dsp-config-protocol.md)). It governs the AC-input window and transfer timing, and relates to
  generator handling ([`ac-couple-smart-load`](ac-couple-smart-load.md)).

#### Why these ratings (HR 146)

| field | basis |
|---|---|
| HR 146 values 0, 1 | **very high:** HMI + 12000XP manual p.54 (Fig 14.19: `UPS: 170-280`, `APL: 90-280`) + Modbus PDF p.23. The PDF's `LineMode` is the same field in other words. The Monitor Center chapter has it too (§16.2, p.67) |
| HR 146 value 2 | **low:** Modbus PDF only (`2-GEN (90-280V 20ms)`). The HMI's option table has 2 entries and the manual lists no GEN |
| default | **high:** `APL` on a cold boot (HR 146 reads 0), and underlined as the default in the 12000XP manual p.54 |
| transfer time | **medium:** the 12000XP manual p.54 says only that APL switches over more slowly. The HMI shows no time, and the 20/10 ms figures are the Modbus PDF's |

### IR 193-194 — grid leg voltages

#### Where the data comes from (IR 193-194)

| reg | served from | shown as |
|---|---|---|
| IR 193, 194 | u16 `0x2000ce88`, `0x2000ce8a` raw (bank `+0x2c/+0x2e`) | Data › Grid p1 `VgridL1N:`, `VgridL2N:`, 0.1 V |

- **USART2 safety-CPU bank** (`0x2000ce5c`, [`docs/33`](../../../33-usart2-telemetry-bank.md)): the tag-`0x0b` record
  (`sub_08025ab8` `0x080264fa-0x080265b8`) writes, in order, `+0x2c/+0x2e` (IR 193/194), `+0x30/+0x32` (IR 127/128 EPS
  L1N/L2N), `+0x3c/+0x3e`, `+0x38/+0x3a`, `+0x34/+0x36` (IR 544-549) and `+0x44/+0x46` (IR 195/196, the last pair of the
  split-phase record).

#### Why these ratings (IR 193-194)

Where the 12000XP HMI is the only source and the 12000XP manual is silent, the rating is **medium (HMI only)**: the
register-to-screen link is proven, but no document defines the label. Such rows aren't *traced* in the provenance.md sense.

| field | basis |
|---|---|
| IR 193, 194 | **high:** HMI + 12000XP manual p.50 (Fig 14.9), name and unit |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 12 | VacR | V | 0.1 | 1 | yes | very high | yes (grid V, VP `5034`) |
| IR 13 b0-7 | NoDisChgReason | — | 1 | 0 | no | high | no |
| IR 14 | GridOnOffCount | — | 1 | 0 | yes | high | no |
| IR 15 | Fac | Hz | 0.01 | 2 | yes | very high | yes (grid Hz, VP `5035`) |
| IR 193 | VgridL1N | — | — | — | no | n/a (not served) | no |
| IR 194 | VgridL2N | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 146 | LineMode | — | — | — | no | n/a (not served) | — |
| HR 203 | GridRegulation | enum | — | — | yes | high | LCD 0-31; Modbus 0-31; EG4 Connect 0-5 (0) |
| HR 205 | GridType | enum | — | — | yes | high | LCD 0-4; Modbus 0-1, 3-4; Monitor Center 0-4; EG4 Connect 0-4 (0) |

<!-- End of the generated part. -->

### IR 12-14 — VacR / VacS / VacT (grid voltage)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 12 15` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 12 | u16 `0x200099ee` | `5032`; home `5034` (copy, gated) | Data › Grid (p14) `Vgrid`, u16 4.1 digits `V`; home (p8) beside the pylon, u16 3.1 `V` |
| IR 13 | low byte `0x20009b27`, high byte `0x20009b28` | `5083` (low byte only, split into decimal digits) | Data › Other (p16) `NoDis/chgReason`: first value (x 660) = low byte % 10, second value (x 730) = low byte ÷ 10, u8 5.0 each |
| IR 14 | u16 `0x20009a34` | `5081` | Data › Other (p16) `OCP/Grid OnOff Cnt`, **second** value (x 436; the first, VP `5080`, is the OCP count, [IR 67](temperatures-fans.md#dsp-source-ir-67-is-one-16-bit-ocp-trip-counter)), u16 5.0 |

- **IR 13:** the low byte is the last reason why the battery wasn't allowed to discharge, the high byte the last reason why it wasn't allowed to charge
  ([codes](../../../74-18kpv-status-words.md#ir-13)). **Corrected 2026-12:** this read the LCD's two digits as the two reasons, by label order. Both come from the low
  byte, and the high byte reaches no LCD field ([trace](#ir-13-on-the-18kpv-the-no-discharge--no-charge-reason)).
- **IR 14** goes up by 1 each time the DSP's operating state switches between grid-tied and off-grid, in either direction. It
  wraps at 65535, and no code clears it ([DSP source](#dsp-source-ir-14-is-one-16-bit-grid-onoff-counter)).
- **The home-page grid voltage is IR 12** ([trace](#the-18kpv-home-page-grid-voltage-is-ir-12)). It is blanked while the AC input
  is a generator.

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 12 | **very high:** LCD `Vgrid` 0.1 V, and home VP `5034` in 0.1 V, proven to carry IR 12 + 18kPV manual p.30 home figure (`237.6V` over `49.99Hz` beside the pylon) + Modbus PDF p.8. The manual describes no Data pages, and its figure comes from an LCD build laid out a little differently (V18 puts the Hz above the V), so the match is by block and format |
| IR 13 | **high** for the low byte's name: LCD `NoDis/chgReason` + 18kPV manual v2.4.2 p.76 (Data › Other figure, same label and place). LCD and manual agree, so the Modbus PDF's VacS meaning is [set aside](../provenance.md#confidence-scale) on this image. The high byte has no meaning yet |
| IR 14 | **high:** LCD `Grid OnOff Cnt`, a count + 18kPV manual v2.4.2 p.76 (same label and place; also v2.1 p.81, v1.3.0 p.57). v2.7.6's text is silent (searched: on/off count, OCP). The Modbus PDF's VacT meaning is set aside in the same way. The DSP trace confirms the reading: one u16 counter, sent whole, not packed with the OCP count |

### IR 15 — Fac (grid frequency)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 15 16` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 15 | u16 `0x20009a02` | `5033`; home `5035` (copy, gated by byte `0x20009b25` = 0) | Data › Grid (p14) `Fgrid`, u16 4.2 digits `Hz` (two decimals, unlike the 12000XP's one); home (p8) beside the pylon, u16 2.2 `Hz` |

The gate makes the home field read 0: `0x20009a02 = 4999` with `0x20009b25` at 0 gives `5035 = 4999` (= IR 15 = VP `5033`),
and 0 when the gate is non-zero. `trace18k.py`'s probe misses this link because it sets the gate.

#### Why these ratings (18kPV, IR 15)

| field | basis |
|---|---|
| IR 15 | **very high:** LCD `Fgrid` (0.01 Hz, 2 dp) and home VP `5035`, proven to carry IR 15 + 18kPV manual p.30 home figure, `49.99Hz` under the grid voltage beside the pylon + Modbus PDF p.8 (0.01 Hz). The manual's text never mentions this reading: its "Grid Frequency" item (p.50) is the 50/60 Hz setting |

### HR 146 — LineMode

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 146 147 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** nothing; HR 146 reads constant 0. The 12000XP's line-mode setting doesn't exist on this image.
- **Writes:** acknowledged and not stored.
- **Shown as:** nothing: no `51xx` settings VP covers it.

#### Why these ratings (18kPV, HR 146)

| field | basis |
|---|---|
| HR 146 | **n/a (not served):** reads constant 0. The 18kPV manual has no such setting (searched: AC input range, APL, UPS, line mode) |

### HR 203, 205 — grid regulation and type

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 199 256 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 203 | byte `0x200089a7` | `5176` low byte | Advanced (p43-p45) `Grid regulation` drop-down: 32 options (icons 340-371: 0 `UL1741&IEEE1547`, 1 `HECO`, 2 `USA(rule21)`, … 31 `Regulation6`) |
| HR 205 | byte `0x200089a1` | `5112` low byte | Advanced (p43-p45) `Grid type`: 0 `240V/120V`, 1 `208V/120V`, 2 `240V`, 3 `230V`, 4 `200V/100V` |

#### Writes and side-effects (18kPV)

The gates were found by diffing the write handler's executed path for an accepted and a refused value.

- **HR 203 and HR 205 depend on HR 1 bit 3** (settings byte `0x200088ee`). It's a factory flag, not a setting, and appears to
  mark split-phase (US) hardware:

  | HR 1 bit 3 | HR 203 accepts | HR 205 accepts |
  |---|---|---|
  | set | 0 UL1741&IEEE1547, 1 HECO, 2 USA(rule21), 5 PR-LUMA, 6 KIUC | 0 240V/120V, 1 208V/120V |
  | clear | 3 SouthAfrica, 4 General, 7-31 (the rest) | 3 230V, 4 200V/100V |

  Grid type 2 (`240V`) is accepted with neither. The emulator boots with the flag clear. A US 18kPV would normally have it
  set, and the Monitor Center agrees: it calls this part of the model code the US version, and lists a real EG4 18kPV as one.
- ⚠️ **Only write a code from the list.** With HR 1 bit 3 = 0, HR 203 also takes some codes past the end of the table, and
  the next power cycle then wipes every setting ([docs/31 Q57](../../../31-factory-quirks.md)). The XR 60 does the same.
- **Writing HR 203 also sets HR 0 bits 0-4**, the [grid rule](identity.md#the-grid-rule-hr-0-bits-0-4-on-the-18kpv). A write to HR 0 bits 0-4
  doesn't change HR 203.
- **`Regulation1` to `Regulation5` have names** in the Monitor Center: 26 Poland (type A), 27 Spain, 28 C10/11, 29 TOR and 30 Denmark DK2. It
  disagrees with itself on 31 (CGC or Brazil).
- **HR 1 bit 3 and HR 205 also move the grid voltage limits** that a write accepts, to a middle of 208, 220, 230 or 240 V, and other settings follow the grid type
  as well: [docs/78](../../../78-setting-dependencies.md).
- **`Regulation1` to `Regulation6` load limits for a 60 Hz grid, also on a 50 Hz unit.** With HR 1 bit 3 clear and HR 91 at 50 Hz, 26-31 on
  App 0x1B set HR 27 to 57.50-59.50 Hz and HR 28 to 60.15-61.50 Hz, where 4 (General) sets 47.50 and 51.50 Hz. The number runs past the
  50 Hz table. From App 0x27 it is 28 and up, and 26 and 27 load what 10 and 7 did on 0x1B: the limits of `CGC` and `VDE 0126`. The
  Monitor Center's names for 26 and 27 are Poland and Spain, so it isn't settled what the two are.
- **Newer firmware has more codes.** From App 0x27, a US unit takes HR 203 = 7, with limits of its own; the name New England is the Monitor
  Center's. From App 0x1F, a US unit also takes HR 203 = 10, a 50 Hz standard with no sure name, and HR 205 = 5, which the Monitor Center
  calls 220/127 V. All three were written in the emulator.
- **Writing HR 205 = 0 also sets the EPS voltage (HR 90) to 240.**

#### Why these ratings (18kPV, HR 203, 205)

The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with
the same label counts as manual agreement even when the text skips it.

| field | basis |
|---|---|
| HR 203 | **high:** LCD drop-down with its 32 values + 18kPV manual p.31, p.50 figure |
| HR 205 | **high:** LCD with its 5 values + 18kPV manual p.31, p.50 figure |

### IR 193-194 — grid leg voltages

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 153 186` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where the data comes from (18kPV, IR 193-194)

- The split-phase grid voltages the 12000XP serves at IR 193/194 sit at **IR 140/141** here
  (see [`arc-fault`](arc-fault.md#18kpv)).

#### Why these ratings (18kPV, IR 193-194)

| field | basis |
|---|---|
| IR 193-235 | **n/a:** not served as these fields (previous section) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 12 | VacR | V | 0.1 | 1 | yes (per-leg rule: IR 193 + IR 194 (`Grid1`/`Grid2 Voltage`, LCD area 8, 6000XP manual p.38) equal IR 12 within 0.42% on the real-unit captures (`tools/parity6k.py legs`)) | very high | no |
| IR 13 | GenVoltMirror | V | 0.1 | 1 | no | high | no (LCD trace: the area 8 Gen1/Gen2 V pages show IR 195/196, not this RAM) |
| IR 14 | StatusFlags | bits | — | — | no | medium | no |
| IR 15 | Fac | Hz | 0.01 | 2 (LCD shows 1) | yes | very high | yes (area 8 (grid/generator), page 3; LCD traced) |
| IR 193 | VgridL1N | V | 0.1 | 1 | yes | high | yes (area 8 (grid/generator), page 1; LCD traced) |
| IR 194 | VgridL2N | V | 0.1 | 1 | yes | high | yes (area 8 (grid/generator), page 2; LCD traced) |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 146 | LineMode | enum | 1 | 0 | yes | very high | LCD 0-1; Modbus 0-1; EG4 Connect 0-2 (0) |
| HR 203 | GridRegulation | — | — | — | no | n/a (not served) | — |
| HR 205 | GridType | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 12-14 — VacR / VacS / VacT (grid voltage)

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

#### Where each register lives (6000XP)

| reg | served from | 6000XP manual |
|---|---|---|
| IR 12 | u16 `0x20006a98` raw | p.38 LCD area 8 lists the per-leg `Grid1`/`Grid2 Voltage` only, not the line voltage |
| IR 13 | u16 `0x20006aa0` raw, the same RAM as IR 121 | p.38 LCD area 8 cycles `Gen1/Gen2 Voltage` |
| IR 14 | u16 `0x20006b0e` + u16 `0x200072ce` | silent |

- **Shown as:** nothing. No emulated segment-LCD page follows this RAM (`tools/seg6k.py`). The area 8 pages show the per-leg IR 193/194
  and, for Gen1/Gen2, IR 195/196.
- **IR 14 is a flag word,** like the 12000XP's: bits 1, 2, 3 and 5 are low-battery flags, bit 10 follows the generator, and bits 13 and 14 the grid and generator
  inputs (📖 [by firmware version](../generated/by-firmware.md)). The other bits are open.

#### Why these ratings (6000XP)

IR 12 and 13 carry the 12000XP's ratings over by ARM-parity rule A, kind 1
([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)): both `0x49` tag parsers store the value from the
same place in the tag, and both getters apply the same transform (`tools/tag49_map.py`).

| field | basis |
|---|---|
| IR 12 | **very high:** rule A (tag 2 `+0x17`, BE16). Also the per-leg rule: IR 193 + IR 194 (`Grid1`/`Grid2 Voltage`, LCD area 8, 6000XP manual p.38) equal IR 12 within 0.42% on the real-unit captures (`tools/parity6k.py legs`). [6000XP panel photo](../provenance.md#6000xp-panel-photos) 2 shows `GRIDA` `234 V` |
| IR 13 | **high:** rule A (tag 2 `+0x23`, BE16) + 6000XP manual p.38 `Gen1/Gen2 Voltage`. The Modbus PDF's S-phase meaning doesn't apply |
| IR 14 | **medium:** the same DSP field as the 12000XP's (rule A kind 1) |

### IR 15 — Fac (grid frequency)

#### Where each register lives (6000XP, IR 15)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| IR 15 | Fac | u16 `0x20006ac4` raw | p.38 LCD area 8 (grid/generator cycle) `Grid Hz` |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| IR 15 | Fac | area 8 (grid/generator) page 3 of 9; seeding `0x20006ac4` with 456/5678/271 shows 4.6/56.8/2.7 (= register × 0.01) |

#### Why these ratings (6000XP, IR 15)

| field | basis |
|---|---|
| IR 15 | **very high:** LCD trace (area 8, page 3) + 6000XP manual p.38 + Modbus PDF |

### HR 146 — LineMode

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

- **Served from:** byte `0x200063bd` (probe `0x1234` → `0x0001`).
- **Shown as:** setting 13 `AC In`: with the register's bit 0 clear the LCD shows `APL`, set it shows `UPS` (`tools/seg6k.py`).
- **Writes** (`tools/write6k.py`): 0-1, the manual's `APL`/`UPS`.

#### Why these ratings (6000XP, HR 146)

| field | basis |
|---|---|
| HR 146 | **very high:** LCD trace (setting 13) + 6000XP manual p.43 (setting 13 `AC In` voltage range, `APL` 90-280 V / `UPS` 170-280 V; it gives no code values) + Modbus PDF |

### IR 193-194 — grid leg voltages

#### Where the data comes from (6000XP)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| IR 193 | VgridL1N | u16 `0x20006aa4` raw | p.38 LCD area 8 (grid/generator cycle) `Grid1 Voltage` (Grid1 = L1) |
| IR 194 | VgridL2N | u16 `0x20006aa6` raw | p.38 LCD area 8 (grid/generator cycle) `Grid2 Voltage` (Grid2 = L2) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| IR 193 | VgridL1N | area 8 (grid/generator) page 1 of 9; seeding `0x20006aa4` with 456/5678/271 shows 45/567/27 (= register × 0.1) |
| IR 194 | VgridL2N | area 8 (grid/generator) page 2 of 9; seeding `0x20006aa6` with 456/5678/271 shows 45/567/27 (= register × 0.1) |

#### Why these ratings (6000XP, IR 193-194)

*Rule A* is the [ARM-parity lift rule](../provenance.md#6000xp-lift-rules-owner-decision-2026-12): the same DSP frames through both images.

| field | basis |
|---|---|
| IR 193, 194 | **high:** LCD trace + 6000XP manual p.38 (`Grid1` = L1, `Grid2` = L2). The Modbus PDF's input table ends at IR 152, so it is silent |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 12 | VacR | V | 0.1 | 1 | no | high | no |
| IR 13 | NoDisChgReason | — | — | — | no | low | no |
| IR 14 | GridOnOffCount | count | 1 | 0 | no | low | no |
| IR 15 | Fac | Hz | 0.01 | 2 | no | high | no |
| IR 193 | VgridL1N | — | — | — | no | n/a (not served) | no |
| IR 194 | VgridL2N | — | — | — | no | n/a (not served) | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 146 | LineMode | — | — | — | no | n/a (not served) | — |
| HR 203 | GridRegulation | enum | — | — | no | high name, conflict unit | Modbus 0-65535; EG4 Connect 0-5 (0) |
| HR 205 | GridType | enum | — | — | no | high | Modbus 0-1, 3-5; EG4 Connect 0-4 (0) |

<!-- End of the generated part. -->

### IR 12-14 — VacR / VacS / VacT (grid voltage)

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 12 | `0x2000ea00` u16 |
| IR 13 | `0x2000eb97` u8, `0x2000eb98` u8 |
| IR 14 | `0x2000ea50` u16 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 12 | **high:** Monitor Center (XR 60) shows `Vac(V)`, about 234 V for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM and DSP together (`tools/xr60_behave.py grid`): the DSP checks this value against the connection limits HR 25 and 26 |
| IR 13 | **low:** firmware only (📖 DSP code; the path to the register is black-box). No document names it |
| IR 14 | **low:** firmware only: the DSP adds one each time it moves between grid-tied and off-grid, either way. No document names it |

#### IR 13 codes (XR 60)

📖 Read from the DSP code. 0 = none since the start. The word keeps its last reason after charging or discharging is allowed again.

| code | low byte: discharging isn't allowed because | high byte: charging isn't allowed because |
|---|---|---|
| 1 | the battery or a limit has turned it off | the battery or a limit has turned it off |
| 2 | low battery voltage cut-off | a DSP status flag, not decoded |
| 3 | a second PV / battery bus flag, not decoded | the power stage isn't ready |
| 4 | the same DSP status flag as the high byte's 2 | the battery voltage reading is too high |
| 5 | the grid or parallel state | — |
| 6 | the power stage isn't ready | — |

### IR 15 — Fac (grid frequency)

#### Where each register lives (XR 60, IR 15)

| reg | served from |
|---|---|
| IR 15 | `0x2000ea14` u16 |

#### Why these ratings (XR 60, IR 15)

| field | basis |
|---|---|
| IR 15 | **high:** Monitor Center (XR 60) shows `Fac(Hz)`, 60 Hz for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM and DSP together (`tools/xr60_behave.py grid`): the DSP checks this value against the connection limits HR 27 and 28 |

### HR 146 — LineMode

#### Where each register lives (XR 60, HR 146)

| reg | served from |
|---|---|
| HR 146 | constant 0 |

#### Why these ratings (XR 60, HR 146)

| field | basis |
|---|---|
| HR 146 | **n/a (not served):** the register answers a constant and reads no RAM |

### HR 203, 205 — grid regulation and type

#### Where each register lives (XR 60, HR 203, 205)

| reg | served from |
|---|---|
| HR 203 | `0x2000d62b` u8 |
| HR 205 | `0x2000d625` u8 |

#### Why these ratings (XR 60, HR 203, 205)

| field | basis |
|---|---|
| HR 203 | **high name, conflict in the codes:** EG4 Connect (XR 60) has "Grid Regulation" here. Its codes 0-2 are ours, but 3 is Puerto Rico, 4 Kauai and 5 Brazil there, where the 18kPV's list has South Africa, General and Puerto Rico. Black-box: a write reloads the grid-protection registers (HR 23-58 and more), which fits |
| HR 205 | **high:** EG4 Connect (XR 60) has "Grid Type" here, with the same codes. Also the DSP takes different voltage thresholds from it (📖), and writing 4 changes HR 90, which fits |

### IR 193-194 — grid leg voltages

#### Where each register lives (XR 60, IR 193-194)

| reg | served from |
|---|---|
| IR 193 | constant 0 |
| IR 194 | constant 0 |

#### Why these ratings (XR 60, IR 193-194)

| field | basis |
|---|---|
| IR 193, IR 194, IR 195, IR 196, IR 197-204 | **n/a (not served):** the register answers a constant and reads no RAM |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 146 | LineMode | — | — | — | no | n/a (not served) | — |
| HR 203 | GridRegulation | enum | — | — | no | low | Modbus 0-2, 5-6 (0) |
| HR 205 | GridType | enum | — | — | no | low | Modbus 0-1 (0) |

<!-- End of the generated part. -->

### HR 203, 205 — grid regulation and type

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- ⚠️ **HR 203 and HR 205 are live, and a write changes the grid protection.** Each reloads HR 25-62 from a built-in table: HR 203 picks the grid standard (it also changes HR 0), and HR 205 picks 240 V (0) or 208 V (1). In emulation HR 205 = 1 moved the level-1 low limit from 211.2 to 183.0 V.
- ⚠️ **Any accepted write to HR 203 also restarts the unit**, even with the value it already had ([HR 320](gridboss-smart-ports.md)).

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 203, HR 205 | **low:** the effect was run in emulation, but the names come from the 18kPV screen. The Modbus PDF and the GridBOSS manual don't have them, and the site's GridBOSS page doesn't offer them |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### IR 12-14 — VacR / VacS / VacT (grid voltage)

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 12 VacR | Modbus PDF p.8 | `VacR` | R-phase mains voltage, 0.1 V |
|  | 12000XP HMI | `Vgrid:` Data › Grid p1; overview area 6 under the pylon (no label) | 0.1 V, 1 dp on both |
|  | 12000XP manual p.50, p.44 | `Vgrid` (Grid tab); area 6 `Grid and Generator information` | grid voltage |
|  | Lux SNA-US 12K manual p.29 | `Grid (1)` (Data page) | the page carries the grid voltage |
|  | 18kPV LCD | `Vgrid` Data › Grid (p14); home (p8) beside the pylon | 0.1 V, 1 dp |
|  | 18kPV manual p.30; LCD Menu Map p.14 | home figure `237.6V` beside the pylon; `Vgrid` (glossary) | the grid's L1-L2 voltage, RMS |
|  | Monitor Center Overview p.12, p.14 | `Vacr(V)` (Chart › AC Side); `Vac/Fac` (Data History) | calls it the voltage of the AC output; the history pair is for judging the grid and the voltage/frequency window |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39) | `Vacr` / `Vacr (V)`; `Vac/Fac` | as the Overview; the 18kPV chapter reads the `r` as phase U |
| IR 13 VacS | Modbus PDF p.8 | `VacS` | S-phase mains voltage, 0.1 V |
|  | 12000XP HMI | `Vgen:` Data › Grid p1; overview area 6 voltage under the generator icon | 0.1 V, 1 dp |
|  | 12000XP manual p.50 | `Vgen` (Grid tab) | generator voltage |
|  | Lux SNA-US 12K manual p.29 | `Grid (1)` (Data page) | the page carries the generator voltage |
|  | 18kPV LCD | `NoDis/chgReason` Data › Other (p16) | two digits from the low byte only |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `NoDis/chgReason` (Data › Other figure); `NoDis/chgReason` (glossary) | manufacturer's debug data |
|  | Monitor Center Overview p.12 | `GenVolt(V)` (Chart › Gen Side) | voltage of the generator on the inverter (12000XP and 6000XP meaning only; IR 121 carries the same value) |
| IR 14 VacT | Modbus PDF p.8 | `VacT` | T-phase mains voltage, 0.1 V |
|  | 18kPV LCD | `OCP/Grid OnOff Cnt` Data › Other (p16), second value (the `Grid OnOff` half of the label; the `OCP` half is IR 67) | a raw count |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `OCP/Grid OnOff Cnt` (Data › Other figure); `OCP/Grid OnOffCnt` (glossary) | count of on-grid / off-grid switches |
|  | others | — | silent (no 12000XP or 6000XP screen; no 12000XP, 6000XP or Lux manual entry; no Monitor Center item) |

| field | our description vs the Monitor Center |
|---|---|
| IR 12 VacR | corrects: the glossaries call `Vacr` the voltage of the AC output; on these models it is the grid-port voltage (`Vgrid`), and the backup output is IR 20 |
| IR 13 VacS | narrows: `GenVolt` is this register's meaning on the 12000XP and 6000XP only; which register the site reads (IR 13 or IR 121) isn't known |

The Monitor Center's documents are silent on IR 14. Its data page heads it `Vact(V)`, the Modbus PDF's name, which is wrong on our models
([docs/65](../../../65-monitor-center-working-mode.md#the-live-data-page-and-the-stored-history)).

#### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 12 reads `0x2000ce7c` (bank `0x2000ce5c+0x20`) raw; case 13 reads `0x2000ce84` (`+0x28`) raw — the same instruction pattern case 121 uses; case 14 (`0x0801e576`) reads `+0xb6` then `bfi` bit 10 := `(0x2000d9ca & 0xff) >> 3 & 1`.
- **HMI end:** Grid-tab table (filler `sub_0800e1e0`): `Vgrid:` ← `0x2000ce7c`, `Vgen:` ← `0x2000ce84`, `VgridL1N:`/`VgridL2N:` ← `0x2000ce88`/`ce8a` (IR 193/194, not IR 13), all raw, fmt 0 (0.1 V). Overview area 6 `sub_0800b51c`: if `0x2000d0e6` (IR 77) bit 0 clear → prints `+0x20` as `ddd.dV` with the grid icon; if set → prints `+0x28` with the generator icon.
- **`BANK+0xb6` usage:** `sub_08035050` (gen-charge stop gate) tests `ubfx #11` on it at `0x080350be`/`0x080351c0` — flag semantics, not a measurement.
- **Render check** (seeds injected at draw-function entry, since telemetry is recomputed): `ce7c=2405`, `ce84=2378`, `ce88=1201`, `ce8a=1204` → Data › Grid `Vgrid: 240.5V`, `Vgen: 237.8V`, `VgridL1N: 120.1V`, `VgridL2N: 120.4V`; overview `240.5V` (IR 77=0, pylon icon) and `237.8V` (IR 77=1, generator icon).

#### DSP source: IR 14 is one 16-bit grid on/off counter

Same images and method as the IR 67 trace ([IR 64-67](temperatures-fans.md#dsp-source-ir-67-is-one-16-bit-ocp-trip-counter),
which also covers the DSP setup). DSP addresses are Ghidra word addresses for `fAAB-xx1C_Para375_20240619`; `FAAB-xx1C_Para075_20240619` matches.

| hop | where | what happens to the value | evidence |
|---|---|---|---|
| DSP counter | word `0x1043b` | adds 1 (`INC` at `0x91566`, in `FUN_00090976`) when the state byte `0x10428` and a second state byte `0x10429` (by its use, the previous state; inferred) disagree on being in a grid-tied state (bit 7 or bit 6 set in one, both clear in the other) | static; the only write in Ghidra's reference list for `0x1043b` |
| DSP frame | tag-5 record, bytes 3–4 | the record builder `FUN_0009717c` sends it big-endian (`0x976b6`/`0x976bd`) | static |
| ARM RAM | u16 `0x20009a34` | the parser `sub_08021b9c` stores `hi*256 + lo` (`0x080229d2`) | **dynamic** (Unicorn, numbered frame: tag 5 bytes 3/4 → `0x20009a34`) |
| IR 14 / LCD | IR 14; VP `5081` | served and shown as that u16, unchanged | `trace18k.py` |

- **No code clears it.** It is a free-running u16 that wraps 65535 → 0 and presumably starts at 0 when the DSP boots
  (not checked), so it counts since the last DSP reset. One full off-grid-and-back cycle adds 2.
- **Bits 6 and 7 are the off-grid states** (`0x40`, `0x60`, `0x80`, `0x88`, `0xC0`), decoded in
  [IR 0](operating-state.md#the-18kpv-dsps-state-machine-static-trace--emulated). So the counter steps each time the unit enters or leaves off-grid operation.
- **The DSP's event log packs it; the dongle doesn't.** One DSP event-log record type (`FUN_00093861`) stores
  `0x1043b` in a high byte over the state byte `0x10428`. That record doesn't reach IR 14. IR 14 is the whole counter.

#### IR 13 on the 18kPV: the no-discharge / no-charge reason

`trace18k.py ir 13 14 --follow` lists VP `5083` as following byte `0x20009b27`. Seeding the two bytes alone (bank serializer and telemetry filler `sub_08033d4c`, emulated):

| `0x20009b27` | `0x20009b28` | IR 13 | VP `5083` (hi, lo) |
|---|---|---|---|
| 1 | 0 | `0x0001` | 0, 1 |
| 0 | 1 | `0x0100` | 0, 0 |
| 5 | 3 | `0x0305` | 0, 5 |
| 0x12 | 0x34 | `0x3412` | 1, 8 |
| 200 | 7 | `0x07c8` | 20, 0 |

- **IR 13 = `0x20009b28` << 8 | `0x20009b27`.** Both bytes are stored one after the other by the frame parser `sub_08021b9c`
  (`0x08022cea`, `0x08022cf6`), which copies them from record 6 of the DSP's frame.
- **The LCD shows only the low byte,** as two decimal digits. The filler stores `b27 ÷ 10` in VP `5083`'s high byte and `b27 % 10` in
  its low byte (`0x08035270`-`0x0803528e`, `sdiv`/`mls` by 10). Data › Other (p16) draws the low half at x 660 and the high half at
  x 730, on the row labelled `NoDis/chgReason`. Both digits are the no-discharge code
  ([docs/74](../../../74-18kpv-status-words.md#ir-13)).

#### The 18kPV home page grid voltage is IR 12

`trace18k.py` lists only VP `5032` for IR 12, because its same-RAM probe also writes the gate byte `0x20009b25` non-zero. Seeding the
RAM with the gate at 0 (`dwin_vp_trace.run`, `0x200099ee = 2376`, `0x20009a02 = 4999`) gives home VP `5034 = 2376` and `5035 = 4999`, the
same values as `5032`/`5033`. With the gate non-zero both home VPs read 0.

#### Real-unit monitoring log (12000XP)

> Source: [real-unit monitoring log](../provenance.md#real-unit-monitoring-log). It covers one day
> at about 4-minute samples, on a unit with no generator. The raw IR 14 word is the server's
> `vact` column ×10. This is black-box evidence and doesn't count towards the ratings.

- ✅ **IR 13 (Vgen) reads 0 all day**, as expected with no generator connected.
- ✅ **IR 14 is a flags word on real hardware, not a voltage.** The server shows it as a
  "voltage" of 204.9, 614.5 or 1433.7 V. Those are the words `0x0801`, `0x1801` and `0x3801`.
  - **Bit 11** (discharging allowed, which `sub_08035050` tests) is set on every sample.
  - **Bit 10** (generator charging active) is **never** set, which is right with no generator.
  - **Bit 0** is always set: battery present.
  - **Bits 12 and 13** move. They are charging allowed and grid charging wanted ([docs/71](../../../71-xp-status-words.md)), which fits:

  | IR 14 | from | what changed on the unit |
  |---|---|---|
  | `0x1801` (bits 0, 11, 12) | 00:01 | on-grid, SOC 88% |
  | `0x3801` (+ bit 13) | 09:01 | AC charging begins |
  | `0x0801` (bits 12 and 13 cleared) | 09:37 | AC charging stopped: SOC reached 100% |
  | `0x1801` (+ bit 12) | 17:21 | off-grid, SOC dropped to 99% |

  Bit 13 matches AC charging exactly. Bit 12 is set whenever SOC is below 100% and clear at 100%,
  so it may mean the battery isn't full.
- ✅ **Two more units' worth of data settle bits 12 and 13 further** (2026-12-23, [the site's stored history](../../../65-monitor-center-working-mode.md#the-live-data-page-and-the-stored-history):
  1042 samples, `ceaa-0202` and `ceaa-0507`, two days each). Bit 13 matched AC charging in all of them. **Bit 12 equalled IR 95 bit 0 in all of them**, so it is
  the battery-state bit and not "SOC below 100%": it stayed clear in 5 samples where the SOC had already dropped to 99%.
- **IR 12 (Vgrid)** reads 239.6-250.2 V. It stays live in the off-grid stretch too (243-247 V),
  so that stretch wasn't a grid outage (see [IR 20-25](off-grid-output.md#real-unit-monitoring-log-12000xp)).

#### Where the Modbus PDF is wrong

- **IR 14 on the 12000XP:** the firmware puts a flag in bit 10 and tests bit 11, so it isn't a voltage on `ceaa-07xx`; the Modbus PDF
  says T-phase voltage, 0.1 V. Nothing on the HMI or in the manual settles a name.

#### Names and terminology

- **`VacR`** (Modbus PDF, "R-phase mains voltage"), HMI `Vgrid` and 12000XP manual "grid voltage" are the same quantity. The per-leg
  values are separate rows on the split-phase 12000XP (`VgridL1N`/`VgridL2N`, IR 193/194), so `Vgrid` is presumably the L1-L2 voltage
  (inferred from the layout, not measured).
- **`VacS`** is the generator voltage (HMI and manual `Vgen`) on the 12000XP. Downstream maps should label it so, as a duplicate of
  IR 121, not "grid L2".
- **`VacT`:** a split-phase unit has no T phase. The firmware reuses the slot.

### IR 15 — Fac (grid frequency)

#### Labels by source (IR 15)

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 15 Fac | Modbus PDF p.8 | `Fac` | mains frequency, 0.01 Hz |
|  | 12000XP HMI | `Fgrid:` Data › Grid p1; overview area 6 `xx.xHz` (grid branch, no label) | 1 dp: the Data tab truncates, the overview rounds |
|  | 12000XP manual p.50, p.44 | `Fgrid` (Grid tab); area 6 `Grid and Generator information` | grid frequency |
|  | Lux SNA-US 12K manual p.29 | `Grid (1)` (Data page) | the page carries the grid frequency |
|  | 18kPV LCD | `Fgrid` Data › Grid (p14); home (p8) beside the pylon | 2 dp |
|  | 18kPV manual p.30; LCD Menu Map p.14 | home figure `49.99Hz` beside the pylon; `Fgrid` (glossary) | grid frequency, in Hz |
|  | 6000XP LCD | area 8 (grid/generator), page 3 (no label) | 1 dp |
|  | 6000XP manual p.38 | `Grid Hz` (area 8 cycle) | one of the grid area's readings |
|  | Monitor Center Overview p.14 | `Vac/Fac` (Data History) | the grid voltage and frequency, used to judge the grid and whether the voltage/frequency window suits it |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.61; 6000XP manual v1.1.7 p.31 (v1.6.3 p.39) | `Vac/Fac` | as the Overview |

| field | our description vs the Monitor Center |
|---|---|
| IR 15 Fac | adds: the 0.01 Hz scale |

#### Trace evidence (12000XP, IR 15)

- **Modbus end:** IR getter `sub_0801deec` case 15 (`0x0801e596`) reads `0x2000ceba` (bank `0x2000ce5c+0x5e`) raw (probe `0x1234 → 0x1234`).
- **HMI end:** Grid-tab row `Fgrid:` ← `0x2000ceba` ÷10 (probe `0x1234 → 0x1d2`), fmt 10 (0.1 Hz). Overview `sub_0800b51c` computes `(bank[+0x5e] + 5) / 10` and prints `dd.dHz`.
- **Composed transforms:** IR 15 raw `r` (0.01 Hz) ⇒ Data tab `floor(r/10)/10` Hz, overview `round(r/10)/10` Hz. Both consistent with 0.01 Hz on the register.
- **Render check** (seed injected at draw entry): `0x2000ceba = 6001` → `Fgrid: 60.0Hz`; `= 6005` → Data tab `60.0Hz`, overview `60.1Hz`.

#### Names and terminology (IR 15)

- Modbus PDF `Fac` "mains frequency" vs HMI/12000XP manual `Fgrid` "grid frequency" — same quantity.

### HR 146 — LineMode

#### Labels by source (HR 146)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 146 LineMode | Modbus PDF p.23 | `LineMode` | 0 APL (90-280 V, 20 ms), 1 UPS (170-280 V, 10 ms), 2 GEN (90-280 V, 20 ms) |
|  | 12000XP HMI | `AC Input Range:` Settings › Application p1/4 | 0 `APL`, 1 `UPS` |
|  | 12000XP manual p.54 | `AC Input Range` (Fig 14.19) | `UPS: 170-280` / `APL: 90-280`, APL default, APL switches over more slowly |
|  | 6000XP LCD | setting 13 `AC In` | bit 0 clear `APL`, set `UPS` |
|  | 6000XP manual p.43 | setting 13 `AC In` | `APL` 90-280 V / `UPS` 170-280 V |
|  | Monitor Center: 12000XP manual §16 p.67; 6000XP manual v1.6.3 p.28 | `AC Input Range` | sets the AC-input voltage range; slower switch-over with APL |

| field | our description vs the Monitor Center |
|---|---|
| HR 146 LineMode | adds: the codes, the 0-1 limit and 18kPV absence (Overview silent) |

#### Trace evidence (12000XP, HR 146)

- **Storage:** a single **bit** — bit 5 of the packed config byte `0x2000c86d` (`0x2000c85c+0x11`), shared with HR 90 (bits 0-2) and HR 91 (bit 3).
- **Modbus end:** HR getter `sub_0801d48c` case 146 returns `ubfx(+0x11, 5, 1)`. The write path in `sub_0801f596` accepts only values `< 2` and `bfi`s them into bit 5; anything else returns exception 3.
- **HMI end:** row drawer `sub_08008a18` reads bit 5 and indexes option table `0x0802ace0` (2 × 6-char strings ` APL `, ` UPS `); edit callback `sub_080089f4` writes the same bit.
- **Render check:** seeded bit 5 = 0 / 1 → Settings › Application p1 `AC Input Range:` shows `APL` / `UPS`.

#### Conflicts

- **GEN (value 2):** the Modbus PDF lists it, but no traced image can store it. It was put down as possibly an 18kPV-only
  option, yet the 18kPV image doesn't serve HR 146 at all.

### HR 203, 205 — grid regulation and type

#### Labels by source (HR 203, 205)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 203 GridRegulation | 18kPV LCD | `Grid regulation` drop-down, Advanced (p43-p45) | 32 options, 0 `UL1741&IEEE1547` … 31 `Regulation6` |
|  | 18kPV manual p.31, p.50 (+ p.50 figure) | `Grid Regulation` (p.50) | p.31: choose grid type and regulation on the Advanced page and keep them consistent; p.50: pick the grid safety standard |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Grid Regulation` | selects the grid regulation |
|  | Lux LXP-LB-US 12K manual p.14 (18kPV) | `Grid type and regulation selection` | US standards it passed (IEEE 1547, Rule 21, HECO 14H), chosen on the Advanced page |
|  | Monitor Center Overview p.22, p.40 | `Grid Regulation` | select the grid safety regulation |
|  | Monitor Center: 18kPV manual v2.4.2 p.49 | `Grid Regulation` | same |
| HR 205 GridType | 18kPV LCD | `Grid type`, Advanced (p43-p45) | 0 `240V/120V`, 1 `208V/120V`, 2 `240V`, 3 `230V`, 4 `200V/100V` |
|  | 18kPV manual p.31, p.50 (+ p.50 figure) | `Grid type` (p.50) | 240/120 V or 220/208 (p.50) |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Grid Type` | split phase 240/120 VAC, three phase, etc. |
|  | Lux LXP-LB-US 12K manual p.14, p.36 (18kPV) | `Grid type` | 240/120 V or 208/120 V |
|  | Monitor Center Overview p.22, p.40 | `Grid Type` | pick the grid type, e.g. split phase 240/120 or 208/120 V |
|  | Monitor Center: 18kPV manual v2.4.2 p.49 | `Grid Type` | same |

| field | our description vs the Monitor Center |
|---|---|
| HR 203 GridRegulation | adds: encoding and the HR 1 bit 3 gate |
| HR 205 GridType | adds: encoding, gate and the HR 90 side-effect |

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

### IR 193-194 — grid leg voltages

#### Labels by source (IR 193-194)

The Modbus PDF is silent on every register here, so no row cites it.

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 193 VgridL1N | 12000XP HMI | `VgridL1N:` Data › Grid p1 | 0.1 V |
|  | 12000XP manual p.50 | `VgridL1N` (Grid tab, Fig 14.9) | split-phase L1-N voltage |
|  | 18kPV LCD Menu Map p.7, p.14 | `VgridL1N` | grid L1-N RMS voltage (an 18kPV LCD row; the 18kPV serves it at IR 140, not IR 193) |
|  | 6000XP LCD | area 8 (grid/generator) page 1 of 9 | register × 0.1, whole volts |
|  | 6000XP manual p.38 | `Grid1 Voltage` (LCD area 8 cycle) | grid leg 1 voltage |
| IR 194 VgridL2N | 12000XP HMI | `VgridL2N:` Data › Grid p1 | 0.1 V |
|  | 12000XP manual p.50 | `VgridL2N` (Grid tab, Fig 14.9) | split-phase L2-N voltage |
|  | 18kPV LCD Menu Map p.7, p.14 | `VgridL2N` | grid L2-N RMS voltage (an 18kPV LCD row; served at IR 141 there) |
|  | 6000XP LCD | area 8 (grid/generator) page 2 of 9 | register × 0.1, whole volts |
|  | 6000XP manual p.38 | `Grid2 Voltage` (LCD area 8 cycle) | grid leg 2 voltage |

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **HR 176, grid power limit while charging, 6000XP (factory):** [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py) (`make test-regressions`) `test_grid_power_limit_holds_while_charging`: 3 kW hold from DSP `12`, not with App `10` and DSP `11`.
- **Grid limits of the 6000XP (factory):** [`test_6000xp_link_factory_only.py`](../../../../tests/test_6000xp_link_factory_only.py) (`make test-6000xp-link`) `test_grid_limits`: 95-278 V and 64.8 Hz stay, 85 V, 286 V and 65.4 Hz leave.

### IR 12-14 — VacR / VacS / VacT (grid voltage)

- **IR 12 / 13 / 14 (VacR/S/T):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`grid_r`/`grid_s`/`grid_t`), asserted by `test_safety_cpu_telemetry_reaches_modbus`. Engine read path (regs 12-15 in one read) in [`test_modbus.c`](../../../../tests/test_modbus.c).

### IR 15 — Fac (grid frequency)

- **IR 15 (Fac):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`freq`, 0.01 Hz), asserted by `test_safety_cpu_telemetry_reaches_modbus`. Engine read path in [`test_modbus.c`](../../../../tests/test_modbus.c).

### HR 146 — LineMode

- **What it does on the 12000XP, both CPUs running:** [`test_dsp_grid_factory_only.py`](../../../../tests/test_dsp_grid_factory_only.py) `hr146_170V_limit_*` (0: leaves the grid under 90 V, 1: under 170 V); `test_measurements_reach_modbus` checks IR 12 and 15.
- **DSP config-push (T25/T10):** LINE_MODE is packed into config-frame **block 0 @0x1a** (low byte of DSP `0xAD83`, alongside the EPS voltage-select enum and the 60 Hz bit): value `1` (UPS) sets bit `0x20` (GEN=2 is not dongle-writable in the bare boot, so its bit is unconfirmed). Found by resolving the T25 1-value registers; routing verified ours==factory in [`test_dsp_push.py`](../../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`), encoding locked in [`test_dsp_config.c`](../../../../tests/test_dsp_config.c). See the [HR→push matrix](../../ARM-USART3-DSP/hr-push-matrix.md).
- **Write validation (T24/T24b):** the whole-HR sweep
  ([`test_wrsem_sweep.py`](../../../../tests/test_wrsem_sweep.py) /
  [`wrsem_expected.py`](../../../../tests/wrsem_expected.py)) found the factory accepts
  0/1 but **rejects 2 (GEN) and 3** (exception 3 — not a precondition: the
  field is a single bit, see Provenance above; docs/31 Q11); ours replicates `[0, 1]`, pinned at the host
  level by [`test_settings_validate.c`](../../../../tests/test_settings_validate.c).

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): on the XR 60, HR 205 and the name of HR 203 went from low to high.

### IR 12-14 — VacR / VacS / VacT (grid voltage)

- 2026-12: IR 13 and 14 were split into one row per meaning. The 12000XP's IR 14 went from conflict to low as `StatusFlags`: the evidence
  didn't change, the conflict was only with the Modbus PDF's name.
- 2026-12: IR 12 on the 6000XP went from low to very high, and IR 13 from medium to high, by ARM-parity rule A (IR 12 also by the
  per-leg rule).
- IR 12 on the 18kPV went from high to very high, once the home-page field was traced to it and matched to the manual's figure.
- 2026-12, **corrected:** IR 13 on the 18kPV was listed as having no LCD field, and rated low. It drives `NoDis/chgReason`.
- IR 13's name on the 12000XP was a conflict until the [rating rules](../provenance.md#confidence-scale) let the HMI and manual outvote a
  Modbus PDF meaning that the trace rules out.
- **Corrected:** on the 12000XP, IR 13 was described as an L2 (split-phase leg) voltage and IR 14 as a plain voltage.

### IR 15 — Fac (grid frequency)

- 18kPV raised from high to very high, once the manual's home figure was matched to home VP `5035`.

### HR 146 — LineMode

- The write sweep's refusal of 2 was first put down to a likely GEN precondition. The trace showed the field is one bit wide.

### HR 203, 205 — grid regulation and type

- 18kPV: an early probe saw every HR 203 / 205 write of a US value refused, because the emulator boots with HR 1 bit 3 clear.
- 2026-12: the GridBOSS section was added.

### IR 193-194 — grid leg voltages

- 2026-12, **corrected:** IR 193 and 194 on the 6000XP went from very high to high. The very high cited the Modbus PDF, which has
  no row for them.
