# IR 10-11 — Pcharge / Pdischarge

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | note |
|---|---|---|---|---|
| IR 10 | Pcharge | 1 W | 0-65535 | incoming battery power |
| IR 11 | Pdischarge | 1 W | 0-65535 | outflow battery power |

## Where the data comes from

**ARM-computed battery power** (sign split into charge vs discharge). Derived from
battery voltage × current inside the ARM's telemetry computation, alongside the
other `P*` powers ([`docs/22`](../../22-arm-dsp-core-split.md)); not a verbatim bank
field. **Open:** pin the exact current source (BMS CAN vs bank sample).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 10 | Pcharge | Battery charge power | W | 1 | 0 | yes | very high (HMI `Pchg` 1 W + 12000XP manual p.49 + Modbus PDF p.8) | yes | very high (name: LCD `Pchg` + 18kPV manual p.47 home-screen battery charging power + Modbus PDF; unit: LCD Data `W` 0 dp + the panel photo's home battery power `19W` + 18kPV manual p.30 home figure `5117W` + Modbus PDF 1 W; resolved by a photo of a physical unit, see 18kPV) | yes | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 31 (`tools/parity6k.py power`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: high (LCD trace: area 3 (battery) page 3 of 4; seeding `0x20006b58` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); IR 11 feeds the same page; each lights its own flow icon; 6000XP manual p.38 LCD area 3 (battery cycle, lithium) battery power (kW; direction not stated); served from u32 `0x20006b58` ÷ 10; `tools/seg6k.py`) | HMI trace | yes (area 4, battery W while charging) | yes (battery W, VP `5018`) | yes (area 3 (battery), page 3; LCD traced) |
| IR 11 | Pdischarge | Battery discharge power | W | 1 | 0 | yes | very high (HMI `Pdischg` 1 W + 12000XP manual p.49 + Modbus PDF p.8) | yes | very high (name: LCD `Pdischg` + 18kPV manual p.47 home-screen battery discharging power + Modbus PDF; unit: LCD Data `W` 0 dp + the panel photo's home battery power `19W` + 18kPV manual p.30 home figure `5117W` + Modbus PDF 1 W; resolved by a photo of a physical unit, see 18kPV) | yes | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 19 (`tools/parity6k.py power`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: high (LCD trace: area 3 (battery) page 3 of 4; seeding `0x20006b54` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); IR 10 feeds the same page; each lights its own flow icon; 6000XP manual p.38 LCD area 3 (battery cycle, lithium) battery power (kW; direction not stated); served from u32 `0x20006b54` ÷ 10; `tools/seg6k.py`) | HMI trace | yes (area 4, battery W while discharging) | yes (battery W, VP `5018`) | yes (area 3 (battery), page 3; LCD traced) |

**Scale vs HMI precision (reconciled):** the ARM holds both powers as u32 in
**0.1 W** — charge at `0x2000d108`, discharge at `0x2000d104`. Data › Battery
prints them directly at 0.1 W, 1 dp (`1234.5W`); the IR getters divide by 10
(unsigned, truncating) and serve **1 W** (`1234`). Use scale 1 W, **0 decimals**
downstream. The overview shows one battery-power figure in whole watts, the same
number the register carries.

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 10 Pcharge | Modbus PDF p.8 | `Pcharge` | charging power (into the battery), 1 W |
|  | 12000XP HMI | `Pchg:` Data › Battery p1; overview area 4 battery power (no label, arrows into the battery) | 0.1 W, 1 dp on the Data tab (the internal value); whole W on the overview |
|  | 12000XP manual p.49, p.44 | `Pchg` (Battery tab); area 4 `Battery information and data` | battery charge power |
|  | Lux SNA-US 12K manual p.28 | `Battery (1)` (Data page) | the page carries the battery charge power |
|  | 18kPV LCD | `Pchg` Data › Battery (p13); home (p8) battery power | whole W |
|  | 18kPV manual p.47, p.30; LCD Menu Map p.14 | home page battery charging/discharging power; home figure `5117W`; `Pchg` (glossary) | charge power, in W |
|  | 6000XP LCD | area 3 (battery), page 3 (no label), with a charge-flow icon | kW, 2 dp |
|  | 6000XP manual p.38 | area 3 `Power (kW)` (lithium cycle) | battery power; direction not stated |
|  | Monitor Center Overview p.12, p.10 | `Charge Power(W)` (Chart › Battery); `Battery` (Input & Output Power chart, B) | the total power going into the battery, in W |
|  | Monitor Center chapters: 6000XP manual v1.1.7 p.29 (v1.6.3 p.37) | `Charge Power (W)` | battery charging power |
| IR 11 Pdischarge | Modbus PDF p.8 | `Pdischarge` | discharge power (out of the battery), 1 W |
|  | 12000XP HMI | `Pdischg:` Data › Battery p1; overview area 4 battery power (arrows out of the battery) | as IR 10 |
|  | 12000XP manual p.49, p.44 | `Pdischg` (Battery tab); area 4 | battery discharge power |
|  | Lux SNA-US 12K manual p.28 | `Battery (1)` (Data page) | the page carries the battery discharge power |
|  | 18kPV LCD | `Pdischg` Data › Battery (p13); home (p8) battery power | whole W |
|  | 18kPV manual p.47, p.30; LCD Menu Map p.14 | home page battery charging/discharging power; home figure; `Pdischg` (glossary) | discharge power, in W |
|  | 6000XP LCD | area 3 (battery), page 3, with a discharge-flow icon | kW, 2 dp |
|  | 6000XP manual p.38 | area 3 `Power (kW)` | as IR 10 |
|  | Monitor Center Overview p.12, p.10 | `Discharge Power(W)` (Chart › Battery); `Battery` (Input & Output Power chart, B) | the total power coming out of the battery, in W |
|  | Monitor Center chapters: 6000XP manual v1.1.7 p.29 (v1.6.3 p.37) | `Discharge Power (W)` | battery discharging power |

| field | description | vs Monitor Center |
|---|---|---|
| IR 10 Pcharge | Battery charging power, 1 W per count, 0 dp, unsigned (0 while discharging). The inverter holds it at 0.1 W and the register is that ÷ 10, truncated. Which current it is computed from on the 12000XP (BMS or the inverter's sample) isn't traced; on the 18kPV it is published only in modes that charge (see IR 0). | adds: the 1 W scale and the split into two unsigned registers |
| IR 11 Pdischarge | Battery discharging power, 1 W per count, 0 dp, unsigned (0 while charging); same handling as IR 10. On the 18kPV it is published only in battery-discharge modes. | adds: the 1 W scale and the split into two unsigned registers |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Pcharge (IR 10) | name | `Pcharge`, charging power (Modbus PDF p.8) | `Pchg:` Data › Battery p1 row 2 left; overview area (4) power figure while charging | `Pchg` battery charge power (12000XP manual p.49, Fig 14.7); area 4 "input/output power" (12000XP manual p.44, Fig 14.2 / Table 14.1) | very high (HMI + 12000XP manual + Modbus PDF) |
|  | unit / scale | W, 0-65535 | RAM 0.1 W shown 1 dp (`1234.5W`); overview whole W (`1234W`); register = RAM ÷ 10 → 1 W | W (12000XP manual Fig 14.7 `0.0W`; Fig 14.2 `0W`) | very high |
| Pdischarge (IR 11) | name | `Pdischarge`, discharge power (Modbus PDF p.8) | `Pdischg:` Data › Battery p1 row 2 right; overview area (4) while discharging | `Pdischg` battery discharge power (12000XP manual p.49, Fig 14.7); Fig 14.2 area 4 | very high |
|  | unit / scale | W | RAM 0.1 W, 1 dp (`678.9W`); overview `678W` | W | very high |
|  | sign | both unsigned, split by direction | both unsigned; direction shown only by the overview arrow animation (on above 50.0 W) | — | very high |

### Trace evidence

- **Modbus end:** `sub_0801deec` case 10 (`0x0801e542`) = `ldr [0x2000d108]; udiv #10`; case 11 (`0x0801e552`) = `ldr [0x2000d104]; udiv #10` (probe `0x1234 → 0x01d2`).
- **HMI end:** Battery-tab filler `sub_0800ded2` (`0x0800dee8`-`0x0800defc`) loads `0x2000d104` and `0x2000d108` together, stores `0x2000d108` → row `Pchg:` and `0x2000d104` → row `Pdischg:` (fmt 3 = 0.1 W), and derives row `Ibat:` = `(Pdischg + Pchg) × 10 / Vbat` (unsigned, 0.1 A). That is why `tools/hmi_data_trace.py` lists both RAMs against `Pchg:` and none against `Pdischg:`, an artefact of the probe, not two sources. Overview `sub_0800af68` (`0x0800b108`) prints `0x2000d104` if non-zero, else `0x2000d108`, ÷ 10, whole W; the arrow direction is chosen by which of the two is ≥ 500 (50.0 W).
- **Render check** (seeded at draw entry): `0x2000d108 = 12345`, `0x2000d104 = 0`, `Vbat = 53.2 V` → `Pchg: 1234.5W`, `Pdischg: 0.0W`, `Ibat: 23.2A`; overview `1234W` with arrows into the battery. `0x2000d104 = 6789`, `0x2000d108 = 0` → `Pchg: 0.0W`, `Pdischg: 678.9W`, `Ibat: 12.7A`; overview `678W`, arrows out of the battery.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 10 12`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 10 | u32 `0x200098a0` (÷10) | `5017` | Data › Battery (p13) `Pchg`, u16 5.0 digits `W` |
| IR 11 | u32 `0x200098ac` (÷10) | `5016` | p13 `Pdischg`, 5.0 `W` |

Both also feed the home page's battery power VP `5018` (`trace18k.py` shows `5018 = reg` for each). Our `14_` LCD files describe that field as 4.1 `kW`, but a photo of a physical unit shows it as `19W` (see below). The Data page shows these in **W**, which agrees with the Modbus PDF.

**18kPV rating.** *Name:* the 18kPV manual's LCD section (18kPV manual p.47, home screen) says the
home page shows battery charging/discharging power; on this LCD that is VP `5018`, proven to carry
the same value as IR 10/11, and Data › Battery labels the two `Pchg`/`Pdischg`. LCD + 18kPV manual
+ Modbus PDF agree on meaning: **very high**. *Unit:* the 18kPV manual's home-screen figure
(18kPV manual p.30) shows the battery power as `5117W`, whole watts, which agrees with Data › Battery
(`W`, 0 dp) and with the Modbus PDF's 1 W: **very high** (was high). It was held at high because our V18
LCD files format the home field (VP `5018`) as `kW` 1 dp. A photo of the home page on a physical unit
running FAAB-1Bxx ([provenance.md](provenance.md#18kpv-panel-photo)) shows it as `19W`, whole watts,
so the home field agrees too. That also happens to match the Modbus PDF's 1 W.

### Terminology / discrepancies

- Modbus PDF `Pcharge` / `Pdischarge` vs HMI and 12000XP manual `Pchg` / `Pdischg` (18kPV LCD the same) vs 18kPV manual "battery charging/discharging power" — same quantities.
- HMI `Ibat` is not a measured current here: the Battery tab works it out from power ÷ voltage and it has no sign. There is no IR for it in this range.
- The power source for the internal 0.1 W values (BMS CAN current vs a bank sample) is still not pinned: no static store to `0x2000d104`/`0x2000d108` was found by `ramxref.py` (written through a computed pointer). The register ⇄ HMI link above does not depend on it.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 10 / IR 11 (Pcharge/Pdischarge):** ARM-computed sign-split of the battery power, scaled on serve (T07) — [`test_telemetry.py`](../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../tests/telemetry_contract.py) confirm `IR = (uint16_t)(internal_0.1W / 10)`. The getter applies no sign clamp of its own, so the charge/discharge split (each ≥ 0) is done upstream in the compute. Host [`test_telemetry.c`](../../../tests/test_telemetry.c).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 10 | Pcharge | u32 `0x20006b58` ÷ 10 | — | p.38 LCD area 3 (battery cycle, lithium) battery power (kW; direction not stated) |
| IR 11 | Pdischarge | u32 `0x20006b54` ÷ 10 | — | p.38 LCD area 3 (battery cycle, lithium) battery power (kW; direction not stated) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| IR 10 | Pcharge | area 3 (battery) page 3 of 4; seeding `0x20006b58` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); IR 11 feeds the same page; each lights its own flow icon |
| IR 11 | Pdischarge | area 3 (battery) page 3 of 4; seeding `0x20006b54` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); IR 10 feeds the same page; each lights its own flow icon |
