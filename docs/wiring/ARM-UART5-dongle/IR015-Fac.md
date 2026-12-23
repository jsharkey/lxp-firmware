# IR 15 — Fac (grid frequency)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 15 | Fac | Grid frequency | Grid frequency. **12000XP:** The safety CPU's own sample. | HMI trace |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 15 there is [the generator L2 current](GB-IR001_025-voltages-currents.md).
- **The register is always 0.01 Hz per count**, on all three models. Publish 2 dp.
- **Screens differ only in decimals:** the 12000XP and 6000XP show 1 dp, the 18kPV 2 dp. For parity with the 12000XP HMI use
  1 dp; its two screens round differently (the Data tab truncates, the overview rounds half up).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 15 | Fac | Hz | 0.01 | 2 (HMI shows 1) | yes | very high | yes (area 6, grid Hz (grid branch)) |

- **Served from:** the USART2 safety bank, `BANK+0x5e` (`0x2000ceba`), raw, 0-65535. It is the safety CPU's own
  grid-frequency measurement ([`docs/33`](../../33-usart2-telemetry-bank.md)).
- **Shown as:** `Fgrid:` Data › Grid p1 row 1 (right), 0.1 Hz truncated (`6005 → 60.0Hz`); and overview area (6), above
  the grid voltage, `xx.xHz` rounded (`6005 → 60.1Hz`), on the grid branch only (IR 77 bit 0 = 0).

### Why these ratings

| field | basis |
|---|---|
| IR 15 | **very high:** HMI `Fgrid` + 12000XP manual p.50 (Fig 14.9, `0.0Hz`) and p.44 (area 6, Table 14.1 / Fig 14.2) + Modbus PDF p.8 (0.01 Hz). The render check proves the HMI's 1 dp against the register's 0.01 Hz |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 15 16` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 15 | Fac | Hz | 0.01 | 2 | yes | very high | yes (grid Hz, VP `5035`) |

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 15 | u16 `0x20009a02` | `5033`; home `5035` (copy, gated by byte `0x20009b25` = 0) | Data › Grid (p14) `Fgrid`, u16 4.2 digits `Hz` (two decimals, unlike the 12000XP's one); home (p8) beside the pylon, u16 2.2 `Hz` |

The gate makes the home field read 0: `0x20009a02 = 4999` with `0x20009b25` at 0 gives `5035 = 4999` (= IR 15 = VP `5033`),
and 0 when the gate is non-zero. `trace18k.py`'s probe misses this link because it sets the gate.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 15 | **very high:** LCD `Fgrid` (0.01 Hz, 2 dp) and home VP `5035`, proven to carry IR 15 + 18kPV manual p.30 home figure, `49.99Hz` under the grid voltage beside the pylon + Modbus PDF p.8 (0.01 Hz). The manual's text never mentions this reading: its "Grid Frequency" item (p.50) is the 50/60 Hz setting |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 15 | Fac | Hz | 0.01 | 2 (LCD shows 1) | yes | very high | yes (area 8 (grid/generator), page 3; LCD traced) |

### Where each register lives (6000XP)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| IR 15 | Fac | u16 `0x20006ac4` raw | p.38 LCD area 8 (grid/generator cycle) `Grid Hz` |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| IR 15 | Fac | area 8 (grid/generator) page 3 of 9; seeding `0x20006ac4` with 456/5678/271 shows 4.6/56.8/2.7 (= register × 0.01) |

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 15 | **very high:** LCD trace (area 8, page 3) + 6000XP manual p.38 + Modbus PDF |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 15 | Fac | Hz | 0.01 | 2 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 15 | `0x2000ea14` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 15 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py grid`): the DSP checks this value against the connection limits HR 27 and 28 |

## Evidence

### Labels by source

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

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 15 (`0x0801e596`) reads `0x2000ceba` (bank `0x2000ce5c+0x5e`) raw (probe `0x1234 → 0x1234`).
- **HMI end:** Grid-tab row `Fgrid:` ← `0x2000ceba` ÷10 (probe `0x1234 → 0x1d2`), fmt 10 (0.1 Hz). Overview `sub_0800b51c` computes `(bank[+0x5e] + 5) / 10` and prints `dd.dHz`.
- **Composed transforms:** IR 15 raw `r` (0.01 Hz) ⇒ Data tab `floor(r/10)/10` Hz, overview `round(r/10)/10` Hz. Both consistent with 0.01 Hz on the register.
- **Render check** (seed injected at draw entry): `0x2000ceba = 6001` → `Fgrid: 60.0Hz`; `= 6005` → Data tab `60.0Hz`, overview `60.1Hz`.

### Names and terminology

- Modbus PDF `Fac` "mains frequency" vs HMI/12000XP manual `Fgrid` "grid frequency" — same quantity.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 15 (Fac):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`freq`, 0.01 Hz), asserted by `test_safety_cpu_telemetry_reaches_modbus`. Engine read path in [`test_modbus.c`](../../../tests/test_modbus.c).

## History

- 18kPV raised from high to very high, once the manual's home figure was matched to home VP `5035`.
