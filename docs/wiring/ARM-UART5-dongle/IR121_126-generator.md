# IR 121-126 — generator telemetry

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 121 | GenVolt | all | Generator voltage | Voltage at the generator port. **12000XP:** The same word as IR 13: the generator input shares the S-phase sense. **6000XP:** The same RAM as IR 13. Which leg or line it is isn't traced. | HMI trace |
| IR 122 | GenFreq | all | Generator frequency | Frequency at the generator port. | HMI trace |
| IR 123 | UptimeSeconds | 12000XP | Uptime counter | Free-running seconds counter that wraps at 65536. | firmware trace |
| IR 123 | GenPower | 18kPV, 6000XP (unconfirmed), XR 60 | Generator power | Power at the GEN port. The port also carries AC-coupled PV, so it isn't always a generator's. **18kPV:** The generator's power on generator input, the AC-coupled power while AC couple is on. Which of the two it carries in mixed cases isn't proven. **XR 60:** The power that the generator energy counters add up. | firmware trace |
| IR 124 | StatusBytes | 12000XP | Status bytes | Two unrelated status bytes. Bits 8-15: A byte from the safety processor; meaning open; Bits 0-7: Failure bits of the settings-flash writer. | firmware trace |
| IR 124 | Egen_day | 18kPV, 6000XP (unconfirmed), XR 60 | Generator energy today | Today's energy at the GEN port, from the same power as GenPower. **18kPV:** Counted while a generator is the AC input or AC coupling is engaged, above 100 W. **XR 60:** Counted while the generator flag is set. | firmware trace |
| IR 125/126 | ArmFlags | 12000XP, 6000XP | ARM flag word | The communication CPU's own flag word. Only some bits are known. | firmware trace |
| IR 125/126 | Egen_all | 18kPV, XR 60 | Generator energy lifetime | Lifetime energy at the GEN port, counted as Egen_day. **18kPV:** Counted as IR 124. **XR 60:** Counted as IR 124. | firmware trace |
| IR 126 b8 | ACFirstActive | 12000XP, 6000XP | AC First window active | 1 while the inverter's clock is inside any AC First window (HR 152-157). It compares only the clock and the windows, so it doesn't say that the grid is carrying the loads. | firmware trace |

`models` says where a row applies; a register with two meanings has two rows ([rules](provenance.md#registers-whose-meaning-differs)).

## Behavior

- ⚠️ **Not on a GridBOSS.** There, IR 122-125 are [fault and warning bits](GB-IR120_130-status-frequency.md), IR 126 is the selected source, and the generator's voltage and frequency are [IR 3](GB-IR001_025-voltages-currents.md) and IR 130.
- **Meaning by model:**

  | | 12000XP | 18kPV | 6000XP | XR 60 |
  |---|---|---|---|---|
  | IR 121, 122 | generator voltage, frequency | the same | the same | the same (unconfirmed) |
  | IR 123 | uptime, seconds | GEN-port power, 1 W | served, not traced | GEN-port power, 1 W |
  | IR 124 | two status bytes | energy today, 0.1 kWh | served, not traced | energy today, 0.1 kWh |
  | IR 125/126 | flag word `0x2000d890` | lifetime energy, u32 L/H, 0.1 kWh | flag word `0x200071a8` | lifetime energy, u32 L/H, 0.1 kWh |

- **Don't publish IR 123-126 as W or kWh on the 12000XP or the 6000XP.** The Modbus PDF's generator power and energy hold on the
  18kPV and the XR 60 only.
- **IR 126 bit 8 is *AC First window active*** on the 12000XP and 6000XP: the clock (HR 12-14) is inside an AC First window
  ([HR 152-157](HR152_157-ACFirst-windows.md), [trace](#ac-first-window-active-ir-126-bit-8)).
- **Generator power on the 12000XP** is IR 27 (`Ptouser`) while IR 77 bit 0 = 1, the word the overview prints in its generator
  branch.
- **IR 121 = IR 13** on the 12000XP and 6000XP: both are served from the same RAM.
- **The 18kPV's power and energy cover the whole GEN port,** AC-coupled PV as well as a generator.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 121 | GenVolt | V | 0.1 | 1 | yes | very high | yes (area 6, generator V (generator branch)) |
| IR 122 | GenFreq | Hz | 0.01 | 2 (HMI shows 1) | yes | very high | yes (area 6, generator Hz (generator branch)) |
| IR 123 | UptimeSeconds | s | 1 | 0 | no | medium | no |
| IR 124 | StatusBytes | bitfield | — | — | no | low | no |
| IR 125/126 | ArmFlags | bitfield | — | — | no | low | no |
| IR 126 b8 | ACFirstActive | — | — | — | no | high (user override) | no |

### Where the data comes from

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
  ([`safety_cpu.c`](../../../src/safety/safety_cpu.c) `PUT(IR_GEN_VOLT, +0x28)`). The safety bank is described in
  [`docs/33`](../../33-usart2-telemetry-bank.md).
- **IR 123:** the only writer, `sub_08018bc0`, increments it in step with the ARM calendar's seconds byte `0x2000d850`. It wraps at
  65536, and is [confirmed on a real unit](#real-unit-monitoring-log-12000xp). It is the same counter in every mode.
- **IR 124:** the high byte is copied from a USART2 frame byte by the distributor `sub_08025ab8` (`0x08025f56`). The low byte is the
  config-flash writer's per-slot failure bits (`sub_0801ce32`, docs/23).
- **IR 125/126:** `d890` bit 10 = version OK, bit 13 = DSP-link health, bit 24 = AC-First window active (docs/25, docs/30). So **IR 126
  bit 8 is AC-First active**. On a quiescent image IR 126 reads e.g. `0x10`. The `da3a` bit-4 mirror that
  [`docs/25`](../../25-modbus-register-spaces.md) describes is a parallel telemetry copy, not the word the getter reads.

### Why these ratings

| field | basis |
|---|---|
| IR 121 | **very high,** name and unit: HMI `Vgen` 0.1 V + 12000XP manual p.50 (Fig 14.9), p.44 (area 6) + Modbus PDF p.11 |
| IR 122 | **very high,** name and unit: HMI `Fgen` + 12000XP manual p.50 (Fig 14.9) + Modbus PDF p.11. 0.01 Hz is proven through the HMI's ÷ 10 |
| IR 123 | **medium:** firmware trace + black-box: a seconds counter in every mode (emulated with grid, generator input and AC couple active). No screen or manual shows it. The Modbus PDF's generator power doesn't apply here |
| IR 124 | **low:** firmware trace only, and what the high byte means is open. The Modbus PDF's 0.1 kWh doesn't apply here |
| IR 125, 126 | **low:** firmware trace only, and most bits are unknown. The Modbus PDF's 32-bit 0.1 kWh doesn't apply here |
| IR 126 b8 | **high by user override** ([overrides](provenance.md#user-overrides)). **Evidence alone: medium:** firmware trace + black-box ([trace](#ac-first-window-active-ir-126-bit-8)). No HMI page or manual shows it, and the Modbus PDF calls the register energy |

The 12000XP manual mentions no generator energy, and Data › Grid p2 has no Egen rows. Its area 6 generator input power (p.44) is IR 27's
word (`0x2000d118`), not IR 123.

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 121 127` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 121 | GenVolt | V | 0.1 | 1 | yes | very high | no |
| IR 122 | GenFreq | Hz | 0.01 | 2 | yes | very high | no |
| IR 123 | GenPower | W | 1 | 0 | no | high (user override) | yes (grid-block W, VP `503A`, while the AC input is a generator; `Pgen` W, VP `5056`, while AC couple is enabled) |
| IR 124 | Egen_day | kWh | 0.1 | 1 | no | high | no |
| IR 125/126 | Egen_all | kWh | 0.1 | 1 | no | high | no |

### Where the data comes from (18kPV)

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
  (static trace, [IR 153-235 › Load power on the 18kPV](IR153_235-beyond-spec.md#load-power-on-the-18kpv-ir-170-ir-114--static-trace)).
- **Its source is probably a received telemetry frame:** the RAM has no constant-base writer (`tools/ramxref.py`), like the PV powers just
  after it (`0x20009860`), which arrive that way.
- **IR 124-126 integrate IR 123.** They count only while the power is above 100 W, and while the AC input is a generator, AC coupling is
  engaged, or `0x200098dc` bit 7 is set ([trace](#generator-energy-on-the-18kpv-ir-124-126)).
- **For a downstream load energy,** use these counters, or IR 171-173 (the inverter's own load energy), rather than integrating IR 123.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 121 | **very high.** **Name:** LCD `Vgen` + 18kPV manual v2.4.2 p.76 (Data › Grid figure, row 3, same label and place; also v2.1 p.81, v1.3.0 p.57) + Modbus PDF. **Unit:** LCD 0.1 V + [18kPV LCD Menu Map](provenance.md#the-18kpv-lcd-menu-map) p.14 glossary (`Vgen` in Vrms) + Modbus PDF |
| IR 122 | **very high.** **Name:** LCD `Fgen` + the same v2.4.2 figure (`Fgen`) + Modbus PDF. **Unit:** LCD 0.01 Hz + LCD Menu Map p.14 (`Fgen` in Hz) + Modbus PDF |
| IR 123 | **high by user override** (owner decision, 2026-12), to publish it. **Evidence alone: medium. Name:** LCD `Pgen` + Modbus PDF; the 18kPV manual has no generator reading in its home figure (p.30) or home text (p.47; v2.4.2 and v2.1 say the same). **Unit:** 1 W, from the LCD alone. VP `503A` carries IR 123's value on generator input, and the [panel photo](provenance.md#18kpv-panel-photo) shows that field as whole `W`. The AC-couple block shows the same number as whole `W` on the [second panel photo](provenance.md#18kpv-ac-couple-screenshot) |
| IR 124 | **high:** Monitor Center Overview p.10 (Energy Overview, `AC couple/Generator`, Month view = per day) + firmware trace, emulated (the day word of the Pgen integrator, 0.1 kWh steps) + Modbus PDF. No LCD build shows it; 18kPV manual silent |
| IR 125, 126 | **high:** Monitor Center Overview p.10 (the same item, Total) + firmware trace (the lifetime word of the same integrator) + Modbus PDF. Not displayed; 18kPV manual silent |

The current 18kPV manual names no displayed generator voltage or frequency: its §9.2 LCD chapter (pp.46-52) has no Data pages, and the
generator chapter (§7.4, p.27) and Generator settings (p.49) give only charge and power-rating settings. The
[older revisions'](provenance.md#older-18kpv-manual-revisions) figure shows no value, so it supports the names and not the units. It has no
`Pgen` beside `Pload` (V18's p14 does), so it is no evidence for IR 153. The LCD Menu Map counts as part of the manual, which links it from
its p.52 QR code.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 121 | GenVolt | V | 0.1 | 1 | no | very high | no (LCD trace: the area 8 Gen1/Gen2 V pages show IR 195/196, not this RAM) |
| IR 122 | GenFreq | Hz | 0.01 | 2 (LCD shows 1) | yes | very high | yes (area 8 (grid/generator), page 6; LCD traced) |
| IR 123 | GenPower | — | — | — | no | low | no |
| IR 124 | Egen_day | — | — | — | no | low | no |
| IR 125/126 | ArmFlags | bitfield | — | — | no | low | no |
| IR 126 b8 | ACFirstActive | — | — | — | no | high (user override) | no |

### Where each register lives (6000XP)

| reg | served from | shown as | 6000XP manual |
|---|---|---|---|
| IR 121 | u16 `0x20006aa0` raw, the same RAM as IR 13 | nothing: the area 8 Gen1/Gen2 V pages show IR 195/196 | p.38 LCD area 8 `Gen1 Voltage`/`Gen2 Voltage` (per leg; which leg or line IR 121 is, is not traced) |
| IR 122 | u16 `0x20006ac8` raw | area 8 (grid/generator) page 6 of 9; seeding 456/5678/271 shows 4.6/56.8/2.7 (= register × 0.01) | p.38 LCD area 8 `Gen Hz` |
| IR 123 | u16 `0x200070ca` raw | nothing | silent |
| IR 124 | byte `0x20007469` + byte `0x2000749b` | nothing | silent |
| IR 125/126 | u32 `0x200071a8`, low / high half | nothing | silent |

LCD facts are from the emulated segment LCD (`tools/seg6k.py`); areas are the manual's p.37 LCD areas.

**IR 123 and 124 aren't traced here.** The Modbus PDF says generator power and energy, and the 12000XP serves a counter and status bytes. Which of
the two holds on the 6000XP isn't known, so no unit is given.

**IR 125/126 are a flag word, as on the 12000XP.** Known bits of `0x200071a8`: 3 (reset request), 7 (event history armed), 16 (one-chip LCD
board) and 24 (AC First window active, IR 126 bit 8).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 121 | **very high:** the 12000XP's rating carries over by ARM-parity rule A, kind 1 ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)): both `0x49` tag parsers store it from tag 2 `+0x23` (BE16), and both getters apply the same transform (`tools/tag49_map.py`) |
| IR 122 | **very high:** LCD trace + 6000XP manual p.38 `Gen Hz` + Modbus PDF. [6000XP panel photo](provenance.md#6000xp-panel-photos) 1 shows `GEN` `0 Hz`, with no decimal point at zero |
| IR 123, 124 | **low:** Modbus PDF only |
| IR 125, 126 | **low:** firmware trace only, and most bits are unknown. The Modbus PDF's 32-bit 0.1 kWh doesn't apply here |
| IR 126 b8 | **high by user override** ([overrides](provenance.md#user-overrides)). **Evidence alone: medium:** firmware trace + black-box ([trace](#ac-first-window-active-ir-126-bit-8)), as on the 12000XP. The LCD and the manual don't show it. No real-unit check |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 121 | GenVolt | V | 0.1 | 1 | no | medium | no |
| IR 122 | GenFreq | Hz | 0.01 | 2 | no | medium | no |
| IR 123 | GenPower | W | 1 | 0 | no | medium | no |
| IR 124 | Egen_day | kWh | 0.1 | 1 | no | medium | no |
| IR 125/126 | Egen_all | kWh | 0.1 | 1 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 121 | `0x2000ea72` u8, `0x2000ea02` u16 |
| IR 122 | `0x2000ea16` u16 |
| IR 123 | `0x2000e818` u32 ÷ 10 |
| IR 124 | `0x2000d172` u16 |
| IR 125 | `0x2000d21c` u32 |
| IR 126 | `0x2000d21c` u32 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 121 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py status`) and `readings`: 0.1 V, converted with the same factor as the grid voltage IR 12, and set to 0 together with IR 122 while that input has no signal, separately from the grid pair IR 12 and 15 |
| IR 122 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): the output frequency IR 23 switches from the grid's IR 15 to this one while the generator is the source (IR 77 bit 0), in the same 0.01 Hz |
| IR 123 | **medium:** its word adds up in the energy counter that runs only while the generator flag is set (IR 124) |
| IR 124, IR 125, IR 126 | **medium:** black-box: counts 0.1 kWh from IR 123's word, and only while the generator flag is set |

## Evidence

### Labels by source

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

### AC First window active (IR 126 bit 8)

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
  carrying the loads". The window edge cases are in [HR 152-157](HR152_157-ACFirst-windows.md#behavior).
- **Where it goes next (6000XP):** the caller `sub_0801ad48` copies it to `0x200071d4` bit 4, the counterpart of the 12000XP's
  `0x2000da3a` bit 4.

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` cases at `0x0801e9b8…0x0801e9f4`: 121 = `[0x2000ce5c+0x28]` (`0x2000ce84`, same word as IR 13); 122 = `[+0x62]` (`0x2000cebe`); 123 = `[0x2000d6f0+0x1a]`; 124 = `db49<<8 | db51`; 125 = `u32 [0x2000d890]` truncated to 16 bits; 126 = `[0x2000d890] >> 16`.
- **HMI end:** Grid-tab rows `Vgen:` ← `0x2000ce84` raw (fmt 0), `Fgen:` ← `0x2000cebe` ÷10 (fmt 10). Overview `sub_0800b51c` generator branch (IR 77 bit 0 set) prints `+0x28` / `(+0x62 + 5)/10`.
- **Render check** (seeds injected at draw entry): `ce84=2378`, `cebe=5987` → `Vgen: 237.8V`, `Fgen: 59.8Hz`; overview with `d0e6=1` → generator icon, `59.9Hz`, `237.8V`.

- **IR 123 is the same counter in every mode (emulated getter).** `sub_0801deec(123)` was called with
  `0x2000d70a` seeded to 0x1111 and 0x2222 under four states: default; AC input = generator (`d0e6` = 0x21);
  AC Couple active (`d0e6` = 0x24, IR 153 = 5555); generator with import power seeded. IR 123 returned the seeded
  counter every time, and the getter reads no mode byte (`reg_ram_trace.py`: `reads=[0x2000d70a]`). So on the
  12000XP there is no mode in which IR 123 becomes generator power.

### Where the 18kPV LCD shows IR 123

**As `Pgen`, while AC couple is enabled.** The shadow filler `sub_08033d4c` (`0x08034c90`-`0x08034d04`) builds VP `5056` this way:

1. If HR 179 bit 11 (settings byte `0x200089b7` bit 3, the LCD's Basic › `AC couple` checkbox, see
   [`HR176_180`](HR176_180-power-caps-fans-FunctionEn2.md)) is set, it copies u32 `0x20009858` (IR 123's RAM) into `0x200098b8`.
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
- **The unit is 1 W.** VP `503A` is the field the [panel photo](provenance.md#18kpv-panel-photo) shows as `10527W`: whole watts, no decimal.
  IR 123 carries the same number (RAM ÷ 10).
- **`Pgen` agrees.** VP `5056` carries the same number again (IR 153), and a [second panel photo](provenance.md#18kpv-ac-couple-screenshot)
  shows it as whole `W` too (`1407W`, [IR 153-235](IR153_235-beyond-spec.md#the-ac-couple-block-on-the-18kpv-home-page-screenshot--lcd-files)).
  The LCD files describe that field as u16 4.1 `kW`, the case in [`docs/31` Q16](../../31-factory-quirks.md).

### Generator energy on the 18kPV (IR 124-126)

- **Where:** the words sit inside the grid-import block `0x200084ec` but belong to a separate integrator that shares it. The energy routine
  `sub_0800e0e4` (`0x0800e424`-`0x0800e4ba`) adds Pgen (`0x20009858`, IR 123's RAM) into the accumulator `+0xa8`. Each 0.1 kWh step
  increments u16 `+0x02` (IR 124) and u32 `+0xac` (IR 125/126).
- **Gates:** the AC input is a generator (`0x20009b25` = 1, IR 77 bit 0), **or** `0x200098dc` bit 6 (AC coupling engaged) or bit 7 is set. The
  power must also be above 100 W.
- **Emulated:** one call with the accumulator one tick short of the step moves IR 124 and IR 125 by 1 for Pgen = 500 W under each of the
  three gates. It doesn't move them with every gate clear, or at 90 W. The table is in
  [IR 28-59 › How the 18kPV counters accumulate](IR028_059-energy-counters.md#how-the-18kpv-counters-accumulate-static-trace--emulated).

### Real-unit monitoring log (12000XP)

> Source: [real-unit monitoring log](provenance.md#real-unit-monitoring-log). It covers one day,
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

### Where the Modbus PDF is wrong

- **IR 123-126 on the 12000XP:** the Modbus PDF says generator power and energy; the getter serves a seconds counter, two status bytes and
  a flag word, and a real unit's log agrees with the getter. **IR 125/126 on the 6000XP** are a flag word too.

### Names and terminology

- Modbus PDF `GenVolt`/`GenFreq`, HMI/LCD `Vgen`/`Fgen` and 12000XP manual "generator voltage/frequency" are the same fields.
- IR 121 duplicates IR 13 (Modbus PDF `VacS`) on the 12000XP; see [IR012_014](IR012_014-VacR_VacS_VacT.md).
- **IR 123 (18kPV):** Modbus PDF `GenPower` and LCD `Pgen` mean the same. AC-coupled PV enters through the GEN port (18kPV manual p.28),
  which fits. Which of generator or AC-coupled input the RAM carries isn't proven.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 124-126 on the 18kPV (no test yet):** the Egen gates are reproduced by `tools/emu18k_power.py steps`.
- **IR 122 (Fgen):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`gen_freq`), asserted by `test_safety_cpu_telemetry_reaches_modbus`.
- **IR 126 bit 8 (AC-First active), 12000XP and 6000XP:** [`test_timewindow.py`](../../../tests/test_timewindow.py) `test_acfirst_factory_matches_spec` (profiles `ceaa07`, `ccaa12`, `ccaa15`): the factory evaluator alone, every window vector.
- **IR 126 bit 8 (AC-First active):** [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_modbus_acfirst_window_tracks_rtc` — the only externally observable AC-First signal, swept across the window edges vs the RTC.
- **IR 121 (Vgen):** the live mirror of IR 13 — [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_gen_volt_mirrors_grid_s` feeds a USART2 tag-2 frame and asserts IR 121 == IR 13 == the fed grid_s, on **both** images (factory oracle + ours).
- **IR 123 / 124 / 125 (Modbus PDF GenPower, Egen day/all; on ceaa-07xx a seconds counter, two status bytes, and the low half of `d890`):** _no focused test; a parity test should target the real sources named in the correction above — test welcome._

## History

- 2026-12: IR 123-126 were split into one row per meaning. The 12000XP's IR 123 went from conflict to medium as `UptimeSeconds`, and
  its IR 124-126 and the 6000XP's IR 125-126 from conflict to low as `StatusBytes` and `ArmFlags`. The evidence didn't change: the
  conflict was only with the Modbus PDF's name, which now has its own rows.
- 2026-12: IR 126 bit 8 became a field of its own, high by user override on the 12000XP and 6000XP. The 6000XP was traced for it; its
  IR 125 and 126 went from low to conflict, as they are a flag word there too.
- 2026-12: IR 121, IR 122 on the 18kPV went from medium to very high. The names rose with the older manual revisions' Data › Grid figure,
  and the units with the LCD Menu Map.
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): IR 124, IR 125, IR 126 on the 18kPV went from medium to high.
- 2026-12: IR 121 on the 6000XP went from medium to very high, by ARM-parity rule A.
- 2026-12, **corrected:** IR 124-126 on the 18kPV were described as not generator energy, and IR 124 and 125 rated low. They are the GEN-port
  energy.
- IR 123's unit on the 18kPV was a conflict, the open `Pgen` case of [docs/31 Q16](../../31-factory-quirks.md), until the generator-mode home
  page settled it at 1 W.
- **Corrected:** IR 123's RAM on the 18kPV was said not to be what the LCD's `Pgen` shows. It is, through a gated copy.
- **Corrected:** IR 123-125 on the 12000XP were described as ARM-computed generator power and energy, with IR 125 a persisted accumulator read
  back from config flash and IR 126 only doubling as a status word. The getter disassembly showed a seconds counter and status words.
- **Corrected:** IR 121 was noted as only sharing a source with VacS, by inference; a fed frame proved the live mirror.
