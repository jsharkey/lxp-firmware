# IR 15 — Fac (grid frequency)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | bank offset |
|---|---|---|---|---|
| IR 15 | Fac | 0.01 Hz | 0-65535 | `BANK+0x5e` |

## Where the data comes from

**The USART2 bank** (`BANK+0x5e`) — the safety CPU's own grid-frequency
measurement, relayed over USART2 ([`docs/33`](../../33-usart2-telemetry-bank.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 15 | Fac | Grid frequency | Hz | 0.01 | 2 (HMI shows 1) | yes | very high (HMI `Fgrid` + 12000XP manual p.50 + Modbus PDF p.8; register 0.01 Hz, HMI shows 0.1 Hz) | yes | very high (LCD `Fgrid` 0.01 Hz 2 dp, and home VP `5035` proven to carry IR 15 + 18kPV manual p.30 home figure grid `49.99Hz` + Modbus PDF p.8) | yes | very high (LCD trace: area 8 (grid/generator) page 3 of 9; seeding `0x20006ac4` with 456/5678/271 shows 4.6/56.8/2.7 (= register × 0.01); 6000XP manual p.38 LCD area 8 (grid/generator cycle) `Grid Hz`; served from u16 `0x20006ac4` raw; Modbus PDF agrees; `tools/seg6k.py`) | HMI trace | yes (area 6, grid Hz (grid branch)) | yes (grid Hz, VP `5035`) | yes (area 8 (grid/generator), page 3; LCD traced) |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| IR 15 Fac | Grid frequency, 0.01 Hz per count. The 12000XP and 6000XP screens show 1 dp, the 18kPV's 2 dp; the register always carries 0.01 Hz. On the 12000XP it is the safety CPU's own grid sample. | adds: the 0.01 Hz scale |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Fac (IR 15) | name | `Fac`, mains frequency (Modbus PDF p.8) | `Fgrid:` Data › Grid p1 row 1 (right); overview area (6) `xx.xHz` above the grid voltage (grid branch, IR 77 bit 0 = 0) | `Fgrid` grid frequency (12000XP manual p.50, Fig 14.9); area 6 (12000XP manual p.44, Table 14.1 / Fig 14.2) | very high |
|  | unit / scale | 0.01 Hz, 0-65535 | register = RAM raw = **0.01 Hz**; Data tab shows RAM ÷10 **truncated** at 0.1 Hz (`6005 → 60.0Hz`); overview shows `(RAM+5) ÷10` = **rounded** to 0.1 Hz (`6005 → 60.1Hz`) | Hz (12000XP manual Fig 14.9 `0.0Hz`) | very high (the HMI's 1 dp vs the register's 0.01 Hz is proven by the render check) |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 15 (`0x0801e596`) reads `0x2000ceba` (bank `0x2000ce5c+0x5e`) raw (probe `0x1234 → 0x1234`).
- **HMI end:** Grid-tab row `Fgrid:` ← `0x2000ceba` ÷10 (probe `0x1234 → 0x1d2`), fmt 10 (0.1 Hz). Overview `sub_0800b51c` computes `(bank[+0x5e] + 5) / 10` and prints `dd.dHz`.
- **Composed transforms:** IR 15 raw `r` (0.01 Hz) ⇒ Data tab `floor(r/10)/10` Hz, overview `round(r/10)/10` Hz. Both consistent with 0.01 Hz on the register.
- **Render check** (seed injected at draw entry): `0x2000ceba = 6001` → `Fgrid: 60.0Hz`; `= 6005` → Data tab `60.0Hz`, overview `60.1Hz`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 15 16`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 15 | u16 `0x20009a02` | `5033`; home `5035` (copy, gated by byte `0x20009b25` = 0) | Data › Grid (p14) `Fgrid`, u16 4.2 digits `Hz` (two decimals, unlike the 12000XP's one); home (p8) beside the pylon, u16 2.2 `Hz` |

**18kPV rating: very high** (was high). The 18kPV manual's text never mentions the grid frequency reading (its "Grid Frequency" item, 18kPV manual p.50, is the 50/60 Hz setting), but its home-screen figure (18kPV manual p.30) shows `49.99Hz` under the grid voltage beside the pylon: two decimals, as the LCD formats it. The home field is VP `5035`; seeding `0x20009a02 = 4999` with the gate byte `0x20009b25` at 0 gives `5035 = 4999` (= IR 15 = VP `5033`), and 0 when the gate is non-zero (`trace18k.py`'s probe misses it because it sets the gate). LCD + 18kPV manual + Modbus PDF (0.01 Hz) agree.

### Terminology / discrepancies

- Modbus PDF `Fac` "mains frequency" vs HMI/12000XP manual `Fgrid` "grid frequency" — same quantity.
- Displays wanting HMI parity: 1 dp; the register itself carries 2 dp. The two HMI screens round differently (truncate vs round-half-up).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 15 (Fac):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`freq`, 0.01 Hz), asserted by `test_safety_cpu_telemetry_reaches_modbus`. Engine read path in [`test_modbus.c`](../../../tests/test_modbus.c).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 15 | Fac | u16 `0x20006ac4` raw | — | p.38 LCD area 8 (grid/generator cycle) `Grid Hz` |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| IR 15 | Fac | area 8 (grid/generator) page 3 of 9; seeding `0x20006ac4` with 456/5678/271 shows 4.6/56.8/2.7 (= register × 0.01) |
