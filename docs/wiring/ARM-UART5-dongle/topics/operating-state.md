# Operating state

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->
<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 0 | State | Operating state | The operating mode as one code, in the low byte. The running codes are built from mode bits. Publish the code and a text for it; don't decode the bits. `0x00` = standby; `0x01` = fault; `0x02` = firmware update; `0x04` = PV on-grid; `0x08` = PV charge; `0x0C` = PV charge and on-grid; `0x10` = battery on-grid; `0x14` = PV and battery on-grid; `0x20` = AC charge; `0x28` = PV and AC charge; `0x40` = battery off-grid; `0x80` = PV off-grid; `0x88` = PV charge and off-grid; `0xC0` = PV and battery off-grid. **12000XP:** Also `0x11` = bypass; `0x19` = PV charge and bypass. The DSP's mode, relayed by the safety CPU. A fault doesn't change it; read FaultCode instead. **18kPV:** Also `0x60` = off-grid with AC-coupled charging. The DSP's own state: fault when FaultCode isn't 0 or the DSP link is lost. No document names 0x60; its name is ours. The LCD shows the number only. **6000XP:** Also `0x11` = bypass; `0x19` = PV charge and bypass. The LCD shows the code in hex. | HMI trace |

<!-- End of the generated part. -->

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 0 there is [always 0](gridboss-status.md) and says nothing about its mode.
- **One code per mode**, a u8 in the low byte (high byte 0). It has no unit or scale.
- **The code sets differ per model.** The 12000XP adds `0x11` and `0x19` to the Modbus PDF's Table 9, and so does the 6000XP manual.
  The 18kPV never writes those two but also sends `0x60`, which no document names.
- **`0x02` is a firmware update, not "AC First".** Output priority is a holding register, [HR 145](off-grid-output.md).
- **A fault doesn't change IR 0 on the 12000XP;** read the FaultCode ([faults](faults.md)). On the 18kPV it
  does: the DSP enters `0x01` when FaultCode is non-zero, and the ARM sets `0x01` when the DSP link is lost.
- **Publish the raw code plus a per-code text.** That is what lxp-esphome does, with no bit decoding.

### Operating modes (spec Table 9)

| code | mode | code | mode |
|---|---|---|---|
| `0x00` | Standby | `0x19` | PV Charge + Bypass (not in Table 9) |
| `0x01` | Fault | `0x20` | AC Charge |
| `0x02` | Programming (FW update) | `0x28` | PV + AC charge |
| `0x04` | PV on-grid | `0x40` | Battery off-grid |
| `0x08` | PV Charge | `0x60` | 18kPV only, not in Table 9: off-grid with AC-coupled charging (name ours) |
| `0x0C` | PV Charge + on-grid | `0x80` | PV off-grid *(unstable, not advised)* |
| `0x10` | Battery on-grid | `0x88` | PV charge + off-grid |
| `0x11` | Bypass (not in Table 9) | `0xC0` | PV + battery off-grid |
| `0x14` | PV + Battery on-grid | | |

### Mode bits

The running codes are built from single bits, as [`include/inv/states.h`](../../../../include/inv/states.h),
[`docs/18`](../../../18-power-path-relays.md) and [`docs/22`](../../../22-arm-dsp-core-split.md) model them. These are findings, not rated
fields.

| bit | mask | part | single-bit code |
|---|---|---|---|
| 2 | `0x04` | PV on-grid (PV inverting to load/grid) | `0x04` PV on-grid |
| 3 | `0x08` | PV charging the battery | `0x08` PV Charge |
| 4 | `0x10` | battery on-grid (discharging, grid-tied), when bit 0 is clear | `0x10` Battery on-grid |
| 5 | `0x20` | AC charging (grid → battery) | `0x20` AC Charge |
| 6 | `0x40` | battery off-grid (discharging, islanded) | `0x40` Battery off-grid |
| 7 | `0x80` | PV off-grid (islanded) | `0x80` PV off-grid |
| 0 + 4 | `0x11` | bypass (12000XP and 6000XP) | `0x11` Bypass |

- **Composite codes name exactly the parts their bits give:** `0x0C` `PVChargeGridOn` = `0x08` PV charge + `0x04` PV on-grid, `0x14` =
  `0x10` + `0x04`, `0x28` = `0x20` + `0x08`, `0x88` = `0x80` + `0x08`, `0xC0` = `0x80` + `0x40`, and `0x19` `PVChargeBypass` = `0x11` Bypass
  + `0x08`.
- **Bits 0 and 1 aren't independent bits.** `0x00`, `0x01` and `0x02` are whole values, with every part off. Bit 0 together with bit 4 is
  bypass (`0x11`, `0x19`), and then the battery on-grid part is off. A code with bit 0 or bit 1 set that is none of `0x01`, `0x02`, `0x11`,
  `0x19` has no bit reading: `0x03` is not a code (the `cmp #3` sites are `≥ 3` tests).
- **12000XP: exact over the 16 rated codes, an inference beyond them.** Each code's HMI and manual text names the same parts. No reader found
  so far tests a single IR 0 bit: the relay gates (`== 2`, `≥ 3`), the LED ring mapper and the classifier's merge switch all compare whole
  values, and the HMI renders an off-table code as a dash line.
- **18kPV: the factory firmware tests the bits.** The energy integrator `sub_0800e0e4` gates on bit 2 / bit 4 (on-grid inverting), bit 3 /
  bit 5 (charging) and bit 6 / bit 7 (off-grid), so off-table codes move counters too
  ([IR 28-59](energy.md#how-the-18kpv-counters-accumulate-static-trace--emulated)). IR 114 drops the `Pgen`
  term while bits 6-7 are set ([IR 153-235](load-power.md)). `0x60` (bits 5 + 6) splits correctly as charging from AC + battery
  off-grid ([trace](#0x60-off-grid-with-ac-coupled-charging)), but the AC comes from the output side, and the firmware forces PV to 0 and leaves it out of Erec and Eeps. There is no bypass part.
- **Rated as a bit split,** this would be **high** on the 12000XP for the 16 rated codes only (medium beyond them) and **medium** on the 18kPV
  (firmware trace + Modbus PDF).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 0 | State | enum | 1 | 0 | yes | very high | yes (area 3: state text, shown when no fault or warning is active) |

<!-- End of the generated part. -->

> Firmware: `ceaa-07xx`.

### Where the data comes from

- **Source:** the DSP. It computes the working-state byte and hands it to the **safety CPU** over SCI-C, which relays it to the ARM in the
  USART2 telemetry frame at **`BANK+0`** (frame offset `+4`). It is the one DSP-originated field in that bank.
  Paths: [`docs/33`](../../../33-usart2-telemetry-bank.md), [ARM-USART2](../../ARM-USART2-safety.md),
  [DSP-SCI-C](../../DSP-SCI-C-safety.md).
- **Normally verbatim.** The ARM's classifier `sub_0801a678` copies `BANK+0` into IR 0 (byte `0x2000d0e4+0xa0` = `0x2000d184`), with no
  canonicalisation and no fault override (pinned on the 07 oracle, docs/39 T06b). The DSP itself encodes Fault and Standby into the byte.
- **Two exceptions:** the ARM forces `0x02` during an update, and merges in a PV-charge flag while `BANK+1 = 8`
  ([Classifier exceptions](#classifier-exceptions-static-trace-of-sub_0801a678)).
- **ARM/DSP responsibility split:** [`docs/22`](../../../22-arm-dsp-core-split.md). The addresses `0x2000a0d8+0x90` / `sub_0801b480` in some notes
  are 05-series.

**Shown as:** `Status:` Data › Other row 1, as text; an unknown code shows a dash line. `NextStatus:` (row 2) is a different byte, the low
byte of IR 21.

### What it drives inside the ARM

- **The power-path relays:** run-enable follows the mode ([`docs/18`](../../../18-power-path-relays.md)).
- **The front-panel LED ring's colour:** the mapper at `0x08016fcc` reads this byte plus the two companion extended-status dwords
  (`+0x98`/`+0x9c`). A running state shows the green pattern, a warning the yellow/amber one. Full chain (PD15 / TIM4-CH4 PWM+DMA serial LED)
  in [`docs/40`](../../../40-led-ring.md).

### Codes on the 12000XP

The HMI texts were read off the screen through the shared status-text lookup: every code via `NextStatus`, and `0x01` also via the
`Status` row itself.

| code | Modbus PDF (Table 9) | HMI text | 12000XP manual (Table 17.3) | rating |
|---|---|---|---|---|
| `0x00` | Standby | `Standby` | Standby | very high |
| `0x01` | Fault | `Fault Status` | *(not listed; "Fault Status" appears in Fig 14.3, p.45)* | high |
| `0x02` | Programming | `Flash Status` | FW Updating | very high (wording differs) |
| `0x04` | PV on-grid | `PVGridOn` | PV On-grid | very high |
| `0x08` | PV Charge | `PVCharge` | PV Charge | very high |
| `0x0C` | PV Charge + on-grid | `PVChargeGridOn` | PV Charge On-grid | very high |
| `0x10` | Battery on-grid | `BatGridOn` | Battery On-grid | very high |
| `0x11` | — | `Bypass` | Bypass | high |
| `0x14` | PV + Battery on-grid | `PVBatGridOn` | PV & Battery On-grid | very high |
| `0x19` | — | `PVChargeBypass` | PV Charge + Bypass | high |
| `0x20` | AC Charge | `ACCharge` | AC Charge | very high |
| `0x28` | PV + AC charge | `PVACCharge` | PV & AC Charge | very high |
| `0x40` | Battery off-grid | `BatGridOff` | Battery Off-grid | very high |
| `0x80` | PV off-grid | `PVGridOff` | PV Off-grid | very high |
| `0x88` | PV charge + off-grid | `PVChargeGridOff` | PV Charge Off-grid | very high |
| `0xC0` | PV + battery off-grid | `PVBatGridOff` | PV & Battery Off-grid | very high |
| other (`0x03`, `0x05`, `0xFF` tried) | — | dash line `-------` | — | medium (HMI only; 12000XP manual silent on unlisted codes) |

### Why these ratings

| field | basis |
|---|---|
| IR 0 name | **very high:** HMI `Status:` + 12000XP manual p.51 (Fig 14.13), p.76 (Table 17.3), with the status colours on p.45 (Fig 14.3) + Modbus PDF p.7 |
| 14 codes that Table 9 also has | **very high:** HMI text + 12000XP manual Table 17.3 (p.76) + Modbus PDF pp.26-27 |
| `0x01` | **high:** HMI + the manual's `Fault Status` panel (Fig 14.3, p.45), whose text matches. The manual never ties it to a code (Table 17.3 leaves it out), so the Modbus PDF's `0x01` doesn't boost it to very high |
| `0x11`, `0x19` | **high:** HMI + 12000XP manual. The Modbus PDF is silent, and the ARM classifier produces both explicitly |
| unlisted codes | **medium:** HMI only |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 0 | State | enum | 1 | 0 | yes | high | yes (user override: downstream shows it as the status LED colour; evidence alone: no, the state number is on Data › Other only) |

<!-- End of the generated part. -->

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 0 1` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 0 | byte `0x20009aff` | `5070` hi | Data › Other (p16) `Status`, u8 3.0 digits (raw number) |

The neighbouring `StatusPre` (`5070` lo) is the DSP's previous state (frame byte 2, DSP word `0x10429`). `SubStatus` / `SubStatusPre` (`5071`) are LCD-only diagnostics.

- **Same-RAM proof:** `trace18k.py` seeds `0x20009aff` and reads IR 0 low byte = VP `5070` hi. p16 draws it next to the painted label
  `Status`, with no unit.
- **Only the number is ever shown.** VP `5070` appears on no other page (`dgus.py vars --vp 0x5070`), and the LCD has no status-to-text
  mapping.
- **Source:** the DSP's state machine ([decoded](#the-18kpv-dsps-state-machine-static-trace--emulated)). It arrives as frame byte 1 of a telemetry frame, copied verbatim, with no secondary-mode merge. The ARM changes it only for link loss
  (`0x01`), one fault-bit case (`0x00`) and an update (`0x02`)
  ([full trace](#where-the-18kpvs-ir-0-comes-from-static-trace--emulated)).

### Codes on the 18kPV

The LCD renders every code as a bare number.

| code | Modbus PDF (Table 9) | 18kPV firmware behaviour | 18kPV rating |
|---|---|---|---|
| `0x00` | Standby | no flows published; LEDs 1 and 2 off | very high (manual p.31 + Modbus PDF) |
| `0x01` | Fault | **DSP:** entered when its fault word (sent as FaultCode) is non-zero. Also written by the ARM with E000 on link loss; fault-LED branch; no flows | high (user override: the DSP state machine enters it as named; evidence alone: medium (firmware + Modbus PDF; the manual ties red to "fault", but not to this code)) |
| `0x02` | Programming | **DSP:** entered on the ARM's update request, then jumps to the boot code after 1000 passes. Also written by the ARM's update state machine; no flows | high (user override: the DSP state machine enters it as named; evidence alone: medium (firmware + Modbus PDF)) |
| `0x04` `0x0C` | PV on-grid / PV charge + on-grid | PV group ([power groups](#where-the-18kpvs-ir-0-comes-from-static-trace--emulated)) | high (the site's stored history of a real 18kPV + firmware + Modbus PDF) |
| `0x08` `0x80` `0x88` | PV charge / PV off-grid / PV charge + off-grid | PV group | high (user override: the DSP state machine enters it as named; evidence alone: medium (firmware + Modbus PDF)) |
| `0x10` `0x14` | Battery on-grid / PV + battery on-grid | battery-discharge group | high (as `0x04`) |
| `0x20` `0x28` | AC charge / PV + AC charge | rectifier-charge group | high (as `0x08`) |
| `0x40` `0xC0` | Battery off-grid / PV + battery off-grid | off-grid discharge group | high (as `0x08`) |
| `0x60` | — | a group of its own: Prec + Pcharge + Peps, **PV forced to 0**; excluded from Erec and Eeps. **DSP:** off-grid with AC-coupled power charging the battery ([trace](#0x60-off-grid-with-ac-coupled-charging)) | high (user override: the trace settles the meaning; evidence alone: low (no document lists the code; the name is ours)) |
| `0x11` `0x19` | — (12000XP: Bypass / PV charge + bypass) | never sent: no DSP state has these codes, and the ARM never writes them | n/a (not served) |

The DSP trace agrees with Table 9 on every one of its 14 codes, but it is still firmware evidence, so the scale alone stops at
medium. The owner raised 13 codes and `0x60` to high (2026-12, [User overrides](../provenance.md#user-overrides)). Four of them now have it on evidence: the Monitor Center's
stored history of a real 18kPV (`FAAB-1B1C`) prints a status text beside each code, `PV Grid on` for `0x04`, `PV Charge + Grid on` for `0x0C`, `Battery Grid on` for `0x10` and
`PV&Battery Grid on` for `0x14`. `0x00` reads `Standby` there. The other codes didn't come up.

Still open: the LED colours on a real unit.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 0 name | **high:** LCD `Status` raw number + 18kPV manual p.31: the parallel-configuration steps say to put the unit in standby and check that the inverter status reads `0` |
| `0x00` | **very high:** the same manual step + Modbus PDF Standby |
| `0x04`, `0x0C`, `0x10`, `0x14` | **high** (Monitor Center data page status text for this model, in the stored history; the DSP's state machine + Modbus PDF) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)) |
| `0x01`, `0x02`, `0x08`, `0x20`, `0x28`, `0x40`, `0x80`, `0x88`, `0xC0` | **high** by user override; evidence alone **medium:** the firmware writes or dispatches on each with matching behaviour, and the DSP's own state machine enters each under the conditions its name states + Modbus PDF |
| `0x60` | **high** by user override; evidence alone **low:** firmware trace only; no document lists the code |
| `0x11`, `0x19` | **n/a (not served):** neither processor has them |

No 18kPV manual page lists the other codes (searched: status, working mode, mode code, Standby; the lists on p.69-70 are
FaultCode/WarningCode). The 12000XP's Table 17.3 is not evidence for the 18kPV.

**Home:** the state number is on Data › Other only, so evidence alone: no.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 0 | State | enum | 1 | 0 | yes | high | yes (area 1, `STA nn` by default; LCD traced) |

<!-- End of the generated part. -->

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

### Where each register lives (6000XP)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| IR 0 | State | byte `0x20006bd4` raw | p.54 §13.1 status-code table: `00` standby, `02` FW updating, `08` PV charge, `10` battery on-grid, `11` bypass, `14` PV+battery on-grid, `19` PV charge+bypass, `20` AC charge, `40` battery off-grid, `80` PV off-grid, `C0` PV+battery off-grid, `88` PV charge off-grid (hex, as the Modbus PDF's codes); p.37 area 1 shows the status by default |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| IR 0 | State | area 1 (status line) shows `STA nn` by default, nn = the state byte in hex (seeded 37 → `25`, 86 → `56`), the form of the manual's status-code table |

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 0 | **high:** LCD trace (area 1) + 6000XP manual p.54 §13.1 status-code table, p.37. A photo of a 6000XP panel (photo 2) shows `STA : 11` (bypass) in area 1 |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 0 | State | enum | 1 | 0 | no | high | no |

<!-- End of the generated part. -->

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 0 | `0x2000eb6b` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 0 | **high:** Monitor Center (XR 60) shows `AC Charge` beside `0x20`, `Battery Grid on` beside `0x10` and `Standby` beside `0x00` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also the energy integrator `0x08067d6c` counts PV, charge, discharge, EPS and AC-charge energy only in the state codes the Modbus PDF gives those meanings |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 0 State | Modbus PDF p.7, pp.26-27 | `State` (operating mode table, Table 9) | the working mode as a code; 14 codes listed |
|  | 12000XP HMI | `Status:` Data › Other row 1 | rendered as text (`Standby`, `PVCharge`, `BatGridOn` …); an unknown code shows a dash line |
|  | 12000XP manual p.51, p.76, p.45 | `Status` (Other tab); Table 17.3 `STATUS DESCRIPTIONS`; Fig 14.3 `Inverter Status` | the inverter's current status; the code table adds Bypass and PV Charge + Bypass and leaves out Fault |
|  | Lux SNA-US 12K manual p.26, p.30 | `Inverter Status Display`; `Other` (Data page) | the status text in the overview's status box (e.g. PVCharge); the Other page carries the current status |
|  | 18kPV LCD | `Status` Data › Other (p16) | the raw code as a number, no text |
|  | 18kPV manual p.31; LCD Menu Map p.15 | inverter status `0` (parallel setup step); `Status` (glossary) | standby reads 0; the glossary calls it the inverter's work mode |
|  | 6000XP LCD | `STA nn` area 1 (status line) | the code in hex, shown by default |
|  | 6000XP manual p.54, p.37 | §13.1 `STATUS CODES`; area 1 | the code table (00, 02, 08, 10, 11, 14, 19, 20, 40, 80, C0, 88), each with an explanation |
|  | Lux SNA-US 6000 manual p.26 | `Inverter Status Display` (`running status 40`) | the running status shows as a code |
|  | Monitor Center Overview p.6 | `Status` (System Information, C) | the state the inverter is in, as a colour: grey offline, green normal, orange notice or warning, red fault |

| field | our description vs the Monitor Center |
|---|---|
| IR 0 State | adds: the code table and per-model behaviour. Its status colours also reflect warnings, faults and the cloud link, which aren't IR 0 values; how the site picks the colour isn't traced |

### Classifier exceptions (static trace of `sub_0801a678`)

On the 12000XP, IR 0 is a pure pass-through only while `BANK+1 ∉ {2, 8}` and no update flag is set. T06b fed only `BANK+0`, with the
secondary mode byte `BANK+0x01` (frame `+0d`) left at 0, so it doesn't see this. The code also branches on `BANK+0x01` and on four
update-progress flags (`0x2000bf24` `+0x0d..+0x10`, low 3 bits):

| condition (checked in this order) | IR 0 written |
|---|---|
| `BANK+0 == 2` **or** `BANK+1 == 2` **or** any update flag set | `0x02` (Programming) |
| `BANK+1 == 1` and `BANK+0 == 1` | `0x01` |
| `BANK+1 == 8` | `BANK+0` ∈ {`0x10`→`0x14`, `0x40`→`0xC0`, `0x04`, `0x80`, `0x88`, `0x19`, `0x11`} as shown; **any other `BANK+0` → `0x08`** (PV Charge) |
| otherwise | `BANK+0` verbatim |

So with `BANK+1 = 8` the ARM merges a "PV charging" indication into the state
(battery on-grid → PV+battery on-grid, battery off-grid → PV+battery off-grid,
standby/AC-charge → PV Charge). **Pinned black-box:** feeding frame
`+0x04` and `+0x0d` independently on the USART2 wire reproduces every row above (16
vectors; e.g. `BANK+1 = 8` with `BANK+0` `0x10` → `0x14`, `0x20` → `0x08`, `0x55` →
`0x08`). The update-flag branch is static only. Our firmware applies the same
merge (`inv_state_merge()`, `src/state/classify.c`). Who sets `BANK+1 = 8` (DSP or
safety CPU) is still open.

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 0 = `ldrb [0x2000d0e4+0xa0]` → `0x2000d184` (u8, zero-extended; probe `0x1234 → 0x0034`). Writer: only the classifier `sub_0801a678` (11 stores, see [Classifier exceptions](#classifier-exceptions-static-trace-of-sub_0801a678)).
- **HMI end:** Other-tab filler `sub_0800e60a` copies `0x2000d184` into the `Status:` row value (`0x20001708`, fmt 15) and `BANK+0xdb` (`0x2000cf37`) into `NextStatus:` (`0x20001718`). Both rows render through the same 16-entry text table.
- **Render check:** seeded `0x2000cf37` = each code above → `NextStatus:` shows the texts in [the table](#codes-on-the-12000xp); forced the classifier's output `0x2000d184 = 0x01` (code hook after its store) → `Status: Fault Status`. Default boot shows `Status: Standby`.
- **Overview area (3):** in every render it showed the active warning (`Warning:06`, from the harness's W006) rather than the state text, so the overview's mapping of State → text was not observed.
- `NextStatus` (`BANK+0xdb`) is **not** IR 0; on Modbus it is the low byte of IR 21 (`Run_Trace`<<8 | `NextStatus`, bytes `0x2000cf34`/`0x2000cf37`; see [off-grid-output](off-grid-output.md)).

### Where the 18kPV's IR 0 comes from (static trace + emulated)

**Writer.** Only two functions store `0x20009aff` (`tools/ramxref.py`):

- **`sub_080245cc`**, the task that receives the 40-byte telemetry frame into `0x2000952c` (header `0x44`, CRC
  checked; the frame that also carries `Pinv`/`Prec`/`Peps`, see [IR 153-235](load-power.md#load-power-on-the-18kpv-ir-170-ir-114--static-trace)).
  It copies **frame byte 1 verbatim** into IR 0 (`0x080246fa`). There is **no secondary-mode merge** like the
  12000XP's: frame byte 2 goes to `0x20009b00` and only decides when the LCD-side copy `0x20009b01` follows
  IR 0, and byte 3 goes to `0x20009b02`. The ARM changes IR 0 only in three places:
  - **link loss → `0x01`.** After 101 empty reads (`0x20009a76`), it sets FaultCode bit 0 (E000; the LCD and the
    18kPV manual p.69 call it `M3 Rx failure`, the ARM not receiving from the DSP) and writes IR 0 = 1 (`0x08024b48`).
    The 12000XP doesn't do this: a fault there never changes IR 0.
  - **FaultCode bit 22 or bit 14 alone → `0x00`.** When the frame sets one of them, the ARM clears that bit,
    latches it elsewhere (`0x20009628` bits 1 / 5), and, if FaultCode is then 0, writes IR 0 = 0
    (`0x080248cc`, `0x08024a7a`). What those two bits mean here isn't traced.
- **`sub_08024320`**, the update state machine (`0x20009b11` steps 3→4 and 5→6), writes IR 0 = **2** (`0x080243a4`,
  `0x080243c6`).

**Readers that branch on a code.** These are what make the codes more than numbers on the 18kPV:

- **Power publishing, `sub_08011850`** (emulated once per code, `python3 tools/emu18k_power.py publish`, with every source power seeded distinct and
  `0x200098dc` = 0). The ARM serves a live power register only when the mode says that flow exists:

  | IR 0 | Ppv IR 7-9 | Pcharge IR 10 | Pdischarge IR 11 | Pinv IR 16 | Prec IR 17 | Peps IR 24 |
  |---|---|---|---|---|---|---|
  | `04` `08` `0C` `80` `88` (PV …) | yes (rebalanced) | yes | 0 | yes | 0 | yes |
  | `10` `14` (battery on-grid) | yes | 0 | yes | yes (substitute) | 0 | 0 |
  | `20` `28` (AC charge) | yes | yes (substitute) | 0 | 0 | yes | 0 |
  | `40` `C0` (battery off-grid) | yes | 0 | yes | 0 | 0 | yes (substitute) |
  | **`60`** | **0** | yes | 0 | 0 | yes | yes |
  | `00` `01` `02` `03` `11` `19` `FF` … | 0 | 0 | 0 | 0 | 0 | 0 |

  Each Table 9 group publishes the flows its name implies: no discharge in PV-only modes, no inverter
  output while AC charging, and no grid terms off-grid. With `0x200098dc` bit 7 set, `80`/`88` publish
  `Prec` in place of `Pinv`.
- **Energy integration, `sub_0800e0e4`**: each counter runs only in certain IR 0 states (table in
  [IR 28-59](energy.md#how-the-18kpv-counters-accumulate-static-trace--emulated)).
  It tests the code as bits: bit 2 / bit 4 for on-grid inverting, bit 3 / bit 5 for charging, bit 6 / bit 7
  for off-grid, and `0x60` is singled out twice.
- **Front-panel LEDs, `sub_0800f110`** (`sub_08015634` drives LED 1 = PC10, LED 2 = PB11, LED 3 = PC8):
  IR 0 = 1 lights LED 2 only. IR 0 ≥ 3 (any running code) lights LED 1. IR 0 = 0 or 2 lights neither.
  LED 3 follows WarningCode ≠ 0. During an update (`0x20009b11` ≠ 0) LED 1 blinks. That matches the
  18kPV manual's LED table (p.68: green solid = normal, green flashing = upgrading, yellow = warning,
  red = fault) if LED 1 is green, LED 3 yellow and LED 2 red. The pin-to-colour mapping is inferred
  from that match, not traced.
- **`0x03` is not a code.** The three `cmp #3` sites (`0x0800f1d8`, `0x080138aa`, `0x08013ae2`) are `≥ 3`
  tests, meaning "running".

### The 18kPV DSP's state machine (static trace + emulated)

Images: `fAAB-xx1C_Para375_20240619` and `FAAB-xx1C_Para075_20240619`, the DSP pair of the `FAAB-1Bxx` release, imported as in
[docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used). Addresses are Para375's word addresses.

- **The byte on the wire (static).** The builder at `0x97a87` starts the 40-byte frame with `0x44`, then the state word `0x10428`, then the
  previous state `0x10429`; bytes 4-7 are the fault dword `0x10432`. The ARM copies byte 1 to IR 0.
- **One writer.** Only `FUN_00090976` (enter state) stores `0x10428`. The dispatcher at `0x92a34` has one handler per code, and each
  handler calls enter-state with its own code and the next one.
- **15 states: the 14 codes of Table 9 plus `0x60`.** `0x11` and `0x19` don't exist. Both images have the same 75 transitions at 207 call
  sites.

**What each code means to the DSP.** `tools/ghidra/EmuState18k.java` runs the handlers with random condition flags (2000 per state) and
records which conditions held on each transition. Both images print the same result. The conditions are the DSP's own tests: *PV* = a string voltage
above the start voltage and below 600 V (`0x11548` = 1); *grid* = `FUN_00090393`; *off-grid output allowed* = `FUN_0009035d`; *may
discharge* / *may charge* = `FUN_000902fa` / `FUN_00090344`, on the battery permission bits `0x11549`. The condition names are inferred from what
the tests read.

| code | entered from another state only when | Table 9 name |
|---|---|---|
| `0x04` | PV and grid | PV on-grid |
| `0x08` | from standby: PV and may charge | PV charge |
| `0x0C` | from `0x04` or `0x08`: PV, grid and may charge | PV charge + on-grid |
| `0x10` | grid; from standby and `0x14`, also may discharge | battery on-grid |
| `0x14` | grid and may discharge; from `0x10` (static), also PV | PV + battery on-grid |
| `0x20` | from standby (static): grid, may charge, a charge request; from `0x28`: PV lost, may charge; from `0x10`: grid | AC charge |
| `0x28` | from `0x08`: PV, grid and may charge; from `0x0C` and `0x20` (static): the same plus a charge request | PV + AC charge |
| `0x40` | off-grid output and may discharge; from a grid-tied state, the grid test fails; from a PV + battery state, PV lost | battery off-grid |
| `0x80` | PV and off-grid output, the grid test fails, may **not** charge | PV off-grid |
| `0x88` | off-grid output and may discharge; from `0x08` and `0x0C`, also PV; from `0xC0`, PV and may charge | PV charge + off-grid |
| `0xC0` | off-grid output and may discharge; from `0x40` and the on-grid states, also PV | PV + battery off-grid |
| `0x01` | the fault dword is non-zero (`0x04`, `0x10` and `0x14` can pass through `0x00` first; off-grid states can wait on an exit check) | Fault |
| `0x02` | from `0x00` or `0x01`: the ARM's update request (config frame byte 1, low nibble 1-3) | Programming |

- **Coverage:** the random trials reached 53 of the 59 transitions between running states and standby. The other six (`0x00`→`0x20`, `0x10`→`0x14`,
  `0x20`→`0x28`, `0x0C`→`0x28`, `0x88`→`0x80`, `0xC0`→`0x80`) were read from the disassembly instead, and their guards fit the names too. The
  charge request is `0x10be7` bits 7-9 all set (name inferred).
- **Rare rows:** `0x14` (2 entries) and `0x28` (3) were hit only a few times. One of the `0x14` entries, from `0x0C`, came with PV already gone.
- **Limits:** the flags were seeded, not produced by the DSP's measurement code, so this proves the decisions, not the thresholds behind them.
  Parallel systems and the time delays inside each state weren't exercised.

#### 0x60: off-grid with AC-coupled charging

`0x60` is entered at one place only, from `0x40` (`0x923c8`), when all of these hold:

1. off-grid output is allowed and the battery may discharge (the `0x40` conditions);
2. there is **no** PV on the unit's own inputs (`0x11548` ≠ 1), and the battery may charge;
3. the off-grid control flag `0x10341` = 2: a measured level (`0x10146`) is more than 100 counts above its `0x40` reference. Inferred to be the DC
   bus rising because power flows in from the AC side;
4. the ARM's **AC-couple charge flag** is set (DSP `0x11544` bit 11).

It leaves to `0x88` when PV appears, back to `0x40`, or to standby.

The flag in step 4 (**emulated**, `python3 tools/accouple18k.py`): the ARM's `sub_08010a08` sets `0x200098dc` bit 7 while AC couple is enabled
([HR 179](function-switches-2.md) bit 11) and SOC has fallen to HR 220 (AC couple start), and clears it when SOC reaches HR 221
(end). In volt mode it uses HR 222 / 223 (static). The filler `sub_08023064` sends it in config block 4, frame byte `0x1a` bit 7, and the DSP's block
parser `FUN_000966d9` stores it (static).

This fits what the ARM publishes for `0x60`: rectifier, charge and EPS power, with PV forced to 0. In `0x88` the same flag swaps `Pinv` for `Prec`.

### Names and terminology

- Modbus PDF "operating mode" / 12000XP manual "status" / HMI `Status` / 18kPV LCD `Status` — same field. HMI texts are camel-case abbreviations (`BatGridOn` = Battery on-grid).
- **0x02:** Modbus PDF "Programming", 12000XP manual "FW Updating", HMI "Flash Status" — all firmware update.
- **0x11, 0x19:** in the 12000XP manual, the 6000XP manual and the HMI, absent from the Modbus PDF's Table 9.
- **0x01 Fault:** in the Modbus PDF and HMI, missing from the 12000XP manual's Table 17.3.

### Conflicts

- **Which function serves IR 0 on the 12000XP:** the notes behind [docs/22](../../../22-arm-dsp-core-split.md) name the getter `sub_0803289c`; the
  register trace finds it in `sub_0801deec` case 0. Both read the same byte.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **18kPV (no test yet):** the IR 0 power-publish groups are reproduced by `tools/emu18k_power.py publish`, a probe rather than a test. So are the DSP state machine (`tools/ghidra/EmuState18k.java`) and the AC-couple flag (`tools/accouple18k.py`).
- **State classifier:** [`test_classify.c`](../../../../tests/test_classify.c) (`make test`) covers `inv_classify()` — IR 0 is a **pure pass-through** of the mode byte (canonical, LCD 0x11/0x19, and non-canonical bytes alike), and a relayed/local fault composes into the FaultCode without changing IR 0 (docs/22, T06a/T06b). `main.c` publishes IR 0 via `state_publish()`. The same file checks `inv_state_merge()` (the secondary-mode-byte merge) against the 16 factory-probed vectors.
- **Factory oracle + ours e2e (T06b):** [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) `test_usart2_classifier_is_pure_passthrough` + `test_usart2_mode_reaches_ir_state` (mode byte on the USART2 wire → IR_STATE verbatim; fault → FaultCode, not IR 0); ours [`test_arm_sim_self_only.py`](../../../../tests/test_arm_sim_self_only.py) `test_usart2_mode_classified_passthrough_e2e`.
- **Secondary-mode merge:** factory oracle `test_usart2_classifier_secondary_mode_merge` ([`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py)) and ours `test_usart2_secondary_mode_merge_e2e` ([`test_arm_sim_self_only.py`](../../../../tests/test_arm_sim_self_only.py)), sharing `STATE_MERGE_VECTORS` in [`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py).
- **IR 0 (State):** engine read path — [`test_modbus.c`](../../../../tests/test_modbus.c) reads `IR_STATE`. Also the run-enable relay contract: [`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py) `RUN_STATES`/`NONRUN_STATES` drive PC6 from the State value, held by `test_relay_follows_working_mode` in [`test_arm_sim_self_only.py`](../../../../tests/test_arm_sim_self_only.py) / [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py).

## History

- 2026-12: a short-lived owner override that raised the mode bits to high was withdrawn.
- 18kPV: `0x01`, `0x02` and the 11 running codes raised from low to medium by the firmware trace.
- 18kPV: the DSP state machine decoded (2026-12). It confirms Table 9, explains `0x60` as off-grid AC-coupled charging, and moves `0x11` / `0x19`
  from low to n/a. On that trace the owner raised `0x01`, `0x02`, the 11 running codes and `0x60` to high (user override).
- **Corrected:** T06b's "pure pass-through" claim on the 12000XP holds only in the normal case; see Classifier exceptions.
- **Corrected** in [`docs/18`](../../../18-power-path-relays.md) / [`docs/16`](../../../16-arm-io-map.md): a relay-gating draft read `State == 2` as
  AC-First output priority.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): the evidence for `0x04`, `0x0C`, `0x10` and `0x14` on the 18kPV went from medium to high, from the site's stored history.
