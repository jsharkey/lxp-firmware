# IR 4 — Vbat (battery voltage)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range |
|---|---|---|---|
| IR 4 | Vbat | 0.1 V | 0-65535 |

## Where the data comes from

**Selected by battery type** (now traced; this closes the old "Open: trace the IR 4
getter"). The IR 4 getter (`sub_0801deec` case 4) serves the halfword
`0x2000d7b2` raw. That RAM is the battery-summary block refreshed by
`fn_FreedWON` (`0x080359dc`), which picks the source from the battery-type field
(bits 9:8 of the word at `0x2000c867` — the same word HR 0 serves):

| battery type | `0x2000d7b2` (= IR 4) | code |
|---|---|---|
| lithium (2), BMS comms up | BMS pack voltage `0x2000c49a`, `(x + 50) / 100` (rounded to 0.1 V) | `0x08035b66` |
| lead-acid (1) | inverter sample, USART2 bank `+0x0a` ÷ 10 — i.e. **the same value as IR 107** | `0x08035da2` |
| no battery (0) | 0 | `0x08035dee` |

So on a lithium system IR 4 is the **BMS-reported** pack voltage (CAN, see
[`docs/20`](../../20-battery-bms-firmware.md)); on lead-acid it equals
[`IR107-BatVoltSample_INV`](IR107-BatVoltSample_INV.md). When the BMS link is lost
in lithium mode on a **paralleled, battery-shared** unit, the battery block `0x2000d7b0`
is reloaded from `0x2000d7c4` (`sub_08005130` copy at `0x08035cbc`). *Correction
(docs/52):* this was described as "a 20-byte default image". It is the battery image
relayed from the parallel master in USART2 tag 7, and the copy only happens when
HR 112 ≠ 0 and HR 110 bit 3 is set. A slave then serves the master's voltage on IR 4 (dynamic: 4444 relayed → IR 4 = 4444) ([docs/52](../../52-parallel-operation.md) §3).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 4 | Vbat | Battery voltage | V | 0.1 | 1 | yes | very high (HMI `Vbat:` 0.1 V + 12000XP manual p.49 + Modbus PDF; source switch by battery type: medium, firmware trace only) | yes | very high (LCD `Vbat` 0.1 V + 18kPV manual p.30 home-screen figure, battery `51.9V` + Modbus PDF) | yes | very high (LCD trace: area 3 (battery) page 1 of 4; seeding `0x200070d2` with 456/5678/271 shows 45.6/999/27.1 (= register × 0.1); 5678 clamps to `999`; 6000XP manual p.38 LCD area 3 (battery cycle, lithium) battery voltage (V); served from u16 `0x200070d2` raw; Modbus PDF agrees; `tools/seg6k.py`; 6000XP panel photos 1 and 2: `BAT.` `53.5 V`, `49.9 V`, `Li-ion`) | HMI trace | yes (area 4, battery V) | yes (battery V, VP `5013`) | yes (area 3 (battery), page 1; LCD traced) |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| IR 4 Vbat | Battery voltage, 0.1 V per count, 1 dp. On the 12000XP the source follows the battery type: lithium with BMS comms → the BMS pack voltage (rounded to 0.1 V); lead-acid → the inverter's own sample (the same value as IR 107); no battery → 0. A battery-sharing parallel slave serves the master's value. The 18kPV LCD Menu Map describes the same BMS / lead-acid split; on the 18kPV and 6000XP the switch isn't traced. | adds: the 0.1 V scale and the battery-type source switch |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Vbat (IR 4) | name | `Vbat`, battery voltage (Modbus PDF p.8) | `Vbat:` Data › Battery p1 row 1; overview area (4), the volts figure after SOC | `Vbat` battery voltage (p.49, Fig 14.7); overview area 4 "battery information and data" (p.44, Fig 14.2 / Table 14.1) | very high |
|  | unit / scale | 0.1 V, 0-65535 | 0.1 V, 1 dp on Data › Battery (`53.2V`); overview also 1 dp (`53.2V`, 3 integer digits) | V (Fig 14.2 example `51.2V`; Fig 14.7 `0.0V`) | very high |
|  | source / semantics | "battery voltage" (no source stated) | lithium: BMS pack voltage; lead-acid: inverter sample (= IR 107); none: 0 (firmware trace above) | Vbat listed separately from `Vbat_Inv` | medium (firmware trace only; HMI, 12000XP manual and Modbus PDF all silent on the type switch) |

### Trace evidence

- **Modbus end:** `sub_0801deec` case 4 (`0x0801e4e4`) = `ldrh [0x2000d7b2]`, raw (probe `0x1234 → 0x1234`).
- **HMI end:** Battery-tab filler `sub_0800ded2` copies `0x2000d7b2` raw into row `Vbat:` (fmt 0 = 0.1 V). Overview battery block `sub_0800af68` prints it via the digit helper as `NN.N` + `V` (`0x0800b0b8`), and on lead-acid also uses it for the gauge level (thresholds 46.9/48.1/49.3/50.5 V → 20/40/60/80/100 %, `0x0800b060`).
- **Render check** (seeding at draw-function entry, since `fn_FreedWON` rewrites the block): lithium, `0x2000d7b2 = 532` → `Vbat: 53.2V` (Data › Battery) and `87% 53.2V` (overview); lead-acid seed → overview `53.2V` with no SOC text.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 4 5`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 4 | u16 `0x200099e0` | `5013` | Data › Battery (p13) `Vbat`, u16 3.1 digits `V`; home (p8) 4.1 `V` |

**Same-RAM proof:** `trace18k.py` seeds `0x200099e0` and reads IR 4 = VP `5013`; DGUS format u16 x.1 + `V` on p13 (label `Vbat`) and p8 (home, under the battery SOC). Raw 0.1 V → 1 dp V is proven through the LCD.

**18kPV manual:** no text names `Vbat` (searched: Vbat, battery voltage, Bat V — only as a charge/discharge control basis, p.47-48). Its home-screen figure (18kPV manual p.30, *Parallel Information Display*) shows `75%` over `51.9V` beside the battery icon: the same place and format as LCD p8's `5012` (SOC) and `5013` (Vbat, 1 dp). There is only one battery voltage on the home screen, so the identification is unambiguous: LCD + manual agree, and the Modbus PDF agrees (0.1 V) → very high.

### Terminology / discrepancies

- Modbus PDF, 12000XP HMI and 12000XP manual all use `Vbat`. None of them says that the value is BMS-sourced on lithium and inverter-sampled on lead-acid — that is from the firmware trace only (hence medium for that attribute; searched the 12000XP manual for BMS / Vbat_Inv / battery voltage: p.49 only lists `Vbat` and `Vbat_Inv` side by side).
- The 18kPV battery-type switch was not traced; the 18kPV rating covers name, unit and decimals only.
- The earlier "not yet pinned" note in this file is superseded by the table above.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 4 (Vbat):** battery CAN — [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_can_battery_telemetry_reaches_modbus` (0x356 voltage, 0.01 V → 0.1 V); decoder unit test [`test_bms_can.c`](../../../tests/test_bms_can.c) (0x356 voltage).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 4 | Vbat | u16 `0x200070d2` raw | — | p.38 LCD area 3 (battery cycle, lithium) battery voltage (V) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| IR 4 | Vbat | area 3 (battery) page 1 of 4; seeding `0x200070d2` with 456/5678/271 shows 45.6/999/27.1 (= register × 0.1); 5678 clamps to `999` |
