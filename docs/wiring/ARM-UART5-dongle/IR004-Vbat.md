# IR 4 — Vbat (battery voltage)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 4 | Vbat | Battery voltage | Battery voltage. Where it comes from can depend on the battery type: the BMS on lithium, the inverter's own sample on lead-acid. **12000XP:** Lithium with BMS link: the pack voltage, rounded to 0.1 V. Lead-acid: the inverter's own sample, as IR 107. No battery: 0. A parallel slave that shares a battery serves the master's. **18kPV:** The LCD Menu Map describes the BMS and lead-acid split; the switch isn't traced. **6000XP:** The switch by battery type isn't traced. | HMI trace |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 4 there is [the grid L1 voltage](GB-IR001_025-voltages-currents.md).
- **Same encoding on every model:** 0.1 V per count, shown with 1 decimal, 0-65535.
- **The source depends on the battery type** (traced on the 12000XP only): the BMS pack voltage on lithium, the
  inverter's own sample on lead-acid, 0 with no battery. For the inverter's sample on any battery type, read
  [IR 107](IR107-BatVoltSample_INV.md).
- **A battery-sharing parallel slave can serve its master's voltage** (12000XP, when its own BMS link is lost).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 4 | Vbat | V | 0.1 | 1 | yes | very high | yes (area 4, battery V) |

- **Served from:** u16 `0x2000d7b2` raw, part of the battery-summary block.
- **Shown as:** `Vbat:` Data › Battery p1 row 1 (`53.2V`), and the volts figure after the SOC in overview area 4
  (`53.2V`, 3 integer digits). Both 1 dp.

### Where the data comes from

`fn_FreedWON` (`0x080359dc`) refreshes the block. It picks the source from the battery-type field (bits 9:8 of the word
at `0x2000c867`, the same word HR 0 serves):

| battery type | `0x2000d7b2` (= IR 4) | code |
|---|---|---|
| lithium (2), BMS comms up | BMS pack voltage `0x2000c49a`, `(x + 50) / 100` (rounded to 0.1 V) | `0x08035b66` |
| lead-acid (1) | inverter sample, USART2 bank `+0x0a` ÷ 10: **the same value as [IR 107](IR107-BatVoltSample_INV.md)** | `0x08035da2` |
| no battery (0) | 0 | `0x08035dee` |

- **Lithium:** IR 4 is the **BMS-reported** pack voltage, received over CAN ([`docs/20`](../../20-battery-bms-firmware.md)).
- **BMS link lost in lithium mode on a paralleled, battery-shared unit** (HR 112 ≠ 0 and HR 110 bit 3 set): the battery
  block `0x2000d7b0` is reloaded from `0x2000d7c4` (`sub_08005130` copy at `0x08035cbc`). That is the 20-byte battery image
  relayed from the parallel master in USART2 tag 7, so the slave serves the master's voltage on IR 4 (dynamic: 4444
  relayed → IR 4 = 4444; [docs/52](../../52-parallel-operation.md) §3).

### Why these ratings

| field | basis |
|---|---|
| IR 4 | **very high:** HMI `Vbat:` 0.1 V + 12000XP manual p.49 (Fig 14.7), p.44 (area 4, Fig 14.2 / Table 14.1, example `51.2V`) + Modbus PDF. **Source switch by battery type, medium:** firmware trace only. The HMI, the manual and the Modbus PDF don't mention it; p.49 only lists `Vbat` and `Vbat_Inv` side by side (searched: BMS, Vbat_Inv, battery voltage) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 4 5` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 4 | Vbat | V | 0.1 | 1 | yes | very high | yes (battery V, VP `5013`) |

| reg | RAM | VP | LCD |
|---|---|---|---|
| IR 4 | u16 `0x200099e0` | `5013` | Data › Battery (p13) `Vbat`, u16 3.1 digits `V`; home (p8), under the battery SOC, 4.1 `V` |

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 4 | **very high:** LCD + 18kPV manual p.30 + Modbus PDF (0.1 V). `trace18k.py` seeds `0x200099e0` and reads IR 4 = VP `5013`, which the LCD formats with 1 decimal next to `V`. The rating covers name, unit and decimals; the battery-type switch isn't traced |

**18kPV manual:** no text names `Vbat` (searched: Vbat, battery voltage, Bat V; only as a charge/discharge control
basis, p.47-48). Its home-screen figure (p.30, *Parallel Information Display*) shows `75%` over `51.9V` beside the battery
icon, the same place and format as LCD p8's `5012` (SOC) and `5013` (Vbat). It is the only battery voltage on the home
screen, so the identification is unambiguous.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 4 | Vbat | V | 0.1 | 1 | yes | very high | yes (area 3 (battery), page 1; LCD traced) |

- **Served from:** u16 `0x200070d2` raw.
- **Shown as:** LCD area 3 (battery), page 1 of 4, 1 dp. Values too large for the panel clamp at `999`.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 4 | **very high:** LCD trace + 6000XP manual p.38 (area 3, lithium battery cycle: battery voltage in V) + Modbus PDF. Seeding `0x200070d2` with 456/5678/271 shows 45.6/999/27.1, i.e. register × 0.1 (`tools/seg6k.py`; areas are the manual's p.37 LCD areas). 6000XP panel photos 1 and 2 show `BAT.` `53.5 V`, `49.9 V`, `Li-ion` |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 4 | Vbat | V | 0.1 | 1 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 4 | (battery voltage + 0.5 V, 0.01 V units) ÷ 10 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 4 | **medium:** the battery's CAN frame `0x356` word 0 (pack voltage, 0.01 V) comes out here as 0.1 V |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 4 Vbat | Modbus PDF p.8 | `Vbat` | battery voltage, 0.1 V |
|  | 12000XP HMI | `Vbat:` Data › Battery p1; overview area 4 (no label) | 0.1 V, 1 dp on both |
|  | 12000XP manual p.49, p.44 | `Vbat` (Battery tab); area 4 `Battery information and data` | battery voltage, listed apart from the inverter-sampled `Vbat_Inv` |
|  | Lux SNA-US 12K manual p.28 | `Battery (1)` (Data page) | the page carries the battery voltage |
|  | 18kPV LCD | `Vbat` Data › Battery (p13); home (p8) under the SOC | 0.1 V, 1 dp |
|  | 18kPV manual p.30; LCD Menu Map p.14 | home figure `51.9V` beside the battery icon; `Vbat` (glossary) | battery voltage in V, taken from the BMS or, in lead-acid mode, the inverter |
|  | 6000XP LCD | area 3 (battery), page 1 (no label) | 0.1 V, 1 dp (clamps at `999`) |
|  | 6000XP manual p.38 | area 3 `Voltage (V)` (lithium cycle) | the battery area cycles voltage, SOC, power and capacity |
|  | Monitor Center Overview p.12, p.14 | `vBat(V)` (Chart › Battery); `Vb/SOC` (Data History) | battery voltage; the history pair is for spotting over-charge or over-discharge |
|  | Monitor Center chapters: 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39); 18kPV manual v2.4.2 p.61 | `vBat (V)`; `Vb/SOC` | as the Overview |

| field | our description vs the Monitor Center |
|---|---|
| IR 4 Vbat | adds: the 0.1 V scale and the battery-type source switch |

### Trace evidence (12000XP)

- **Modbus end:** `sub_0801deec` case 4 (`0x0801e4e4`) = `ldrh [0x2000d7b2]`, raw (probe `0x1234 → 0x1234`).
- **HMI end:** Battery-tab filler `sub_0800ded2` copies `0x2000d7b2` raw into row `Vbat:` (fmt 0 = 0.1 V). Overview battery block `sub_0800af68` prints it via the digit helper as `NN.N` + `V` (`0x0800b0b8`), and on lead-acid also uses it for the gauge level (thresholds 46.9/48.1/49.3/50.5 V → 20/40/60/80/100 %, `0x0800b060`).
- **Render check** (seeding at draw-function entry, since `fn_FreedWON` rewrites the block): lithium, `0x2000d7b2 = 532` → `Vbat: 53.2V` (Data › Battery) and `87% 53.2V` (overview); lead-acid seed → overview `53.2V` with no SOC text.

### Names and terminology

- The Modbus PDF, the 12000XP HMI and the 12000XP manual all use `Vbat`. None of them says that the value is BMS-sourced
  on lithium and inverter-sampled on lead-acid.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 4 (Vbat):** battery CAN — [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_can_battery_telemetry_reaches_modbus` (0x356 voltage, 0.01 V → 0.1 V); decoder unit test [`test_bms_can.c`](../../../tests/test_bms_can.c) (0x356 voltage).

## History

- The block a slave reloads when its BMS link is lost was once described as "a 20-byte default image". It is the
  battery image relayed from the parallel master (docs/52).
- An early note called the source of IR 4 "not yet pinned", with an open item to trace the getter. Both are closed by the
  battery-type table.
