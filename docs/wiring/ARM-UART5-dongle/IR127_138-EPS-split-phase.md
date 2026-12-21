# IR 127-138 — EPS split-phase (L1N/L2N)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | source |
|---|---|---|---|
| IR 127 | EPSVoltL1N | 0.1 V | USART2 bank `BANK+0x30` |
| IR 128 | EPSVoltL2N | 0.1 V | USART2 bank `BANK+0x32` |
| IR 129-130 | Peps_L1N / L2N | 1 W | ARM-computed `0x2000d0e4+0x64/+0x68` (0.1 W) ÷ 10 |
| IR 131-132 | Seps_L1N / L2N | 1 VA | ARM-computed `0x2000d0e4+0x8a/+0x8c` (1 VA) |
| IR 133-134 | EepsL1N/L2N_day | 0.1 kWh | ARM-accumulated `0x2000c95c+0x36/+0x38` |
| IR 135-138 | EepsL1N/L2N_all L/H | 0.1 kWh | ARM-accumulated u32 `0x2000c95c+0x72/+0x76` (L = low 16, H = high 16) |

## Where the data comes from

**Voltages (IR 127/128): the USART2 bank** at `BANK+0x30`/`+0x32`
([`docs/33`](../../33-usart2-telemetry-bank.md)). **Powers/energies: ARM-computed /
accumulated.** This is the per-leg detail of the aggregate EPS output at
[`IR020_025-EPS-output`](IR020_025-EPS-output.md).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (12000XP); FAAB-1Bxx (18kPV, see [18kPV](#18kpv)).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 127 | EPSVoltL1N | EPS L1-N voltage | V | 0.1 | 1 | yes | very high (HMI `VepsL1N` + 12000XP manual p.50 + Modbus PDF p.11) | yes | very high (name: LCD `VupsL1N` + 18kPV manual v2.4.2 p.76 Data › UPS figure `VupsL1N` + Modbus PDF); very high (unit: LCD 0.1 V + 18kPV LCD Menu Map p.14 glossary `VupsL1N` in Vrms + Modbus PDF; was medium) | yes | very high (LCD trace: area 5 (UPS) page 1 of 5; seeding `0x20006aa8` with 456/5678/271 shows 46/568/27 (= register × 0.1); 6000XP manual p.38 LCD area 5 (UPS cycle) `UPS1 V` (UPS1 = L1); served from u16 `0x20006aa8` raw; Modbus PDF agrees; `tools/seg6k.py`) | HMI trace | no | no | yes (area 5 (UPS), page 1; LCD traced) |
| IR 128 | EPSVoltL2N | EPS L2-N voltage | V | 0.1 | 1 | yes | very high (HMI `VepsL2N` + 12000XP manual p.50 + Modbus PDF p.11) | yes | very high (name: LCD `VupsL2N` + 18kPV manual v2.4.2 p.76 Data › UPS figure `VupsL2N` + Modbus PDF); very high (unit: LCD 0.1 V + 18kPV LCD Menu Map p.14 glossary `VupsL2N` in Vrms + Modbus PDF; was medium) | yes | very high (LCD trace: area 5 (UPS) page 4 of 5; seeding `0x20006aaa` with 456/5678/271 shows 46/568/27 (= register × 0.1); 6000XP manual p.38 LCD area 5 (UPS cycle) `UPS2 V` (UPS2 = L2); served from u16 `0x20006aaa` raw; Modbus PDF agrees; `tools/seg6k.py`; 6000XP panel photo 1: `UPS` mark `2`, `120 V`) | HMI trace | no | no | yes (area 5 (UPS), page 4; LCD traced) |
| IR 129 | Peps_L1N | EPS L1-N active power | W | 1 | 0 | yes | very high (HMI `PepsL1N` + 12000XP manual p.50 + Modbus PDF p.11) | yes | very high (name: LCD `PupsL1N` + 18kPV manual v2.4.2 p.76 Data › UPS figure `PupsL1N` + Modbus PDF); very high (unit: LCD `W` + 18kPV LCD Menu Map p.14 glossary `PupsL1N` in W + Modbus PDF; was medium) | yes | very high (LCD trace: area 5 (UPS) page 3 of 5; seeding `0x20006b98` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); 6000XP manual p.38 LCD area 5 (UPS cycle) `UPS1 kW`; served from u32 `0x20006b98` ÷ 10; Modbus PDF agrees; `tools/seg6k.py`) | HMI trace | no | no | yes (area 5 (UPS), page 3; LCD traced) |
| IR 130 | Peps_L2N | EPS L2-N active power | W | 1 | 0 | yes | very high (HMI `PepsL2N` + 12000XP manual p.50 + Modbus PDF p.11) | yes | very high (name: LCD `PupsL2N` + 18kPV manual v2.4.2 p.76 Data › UPS figure `PupsL2N` + Modbus PDF); very high (unit: LCD `W` + 18kPV LCD Menu Map p.14 glossary `PupsL2N` in W + Modbus PDF; was medium) | yes | very high (LCD trace: area 5 (UPS) page 5 of 5; seeding `0x20006b9c` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); 6000XP manual p.38 LCD area 5 (UPS cycle) `UPS2 kW`; served from u32 `0x20006b9c` ÷ 10; Modbus PDF agrees; `tools/seg6k.py`) | HMI trace | no | no | yes (area 5 (UPS), page 5; LCD traced) |
| IR 131 | Seps_L1N | EPS L1-N apparent power | VA | 1 | 0 | yes | very high (HMI `SepsL1N` + 12000XP manual p.50 + Modbus PDF p.11) | yes | very high (name: LCD `SupsL1N` + 18kPV manual v2.4.2 p.76 Data › UPS figure `SupsL1N` + Modbus PDF); very high (unit: LCD `VA` + 18kPV LCD Menu Map p.14 glossary `SupsL1N` in VA + Modbus PDF; was medium) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 10 (`tools/parity6k.py power`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x20006bbe` raw; 6000XP manual silent) | HMI trace | no | no | no |
| IR 132 | Seps_L2N | EPS L2-N apparent power | VA | 1 | 0 | yes | very high (HMI `SepsL2N` + 12000XP manual p.50 + Modbus PDF p.12) | yes | very high (name: LCD `SupsL2N` + 18kPV manual v2.4.2 p.76 Data › UPS figure `SupsL2N` + Modbus PDF); very high (unit: LCD `VA` + 18kPV LCD Menu Map p.14 glossary `SupsL2N` in VA + Modbus PDF; was medium) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 10 (`tools/parity6k.py power`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x20006bc0` raw; 6000XP manual silent) | HMI trace | no | no | no |
| IR 133 | EepsL1N_day | EPS L1-N energy today | kWh | 0.1 | 1 | yes | very high (HMI `EepsL1N_day` + 12000XP manual p.51 + Modbus PDF p.12) | yes | very high (name: LCD `EupsL1N_day` + 18kPV manual v2.4.2 p.76 Data › UPS figure `EupsL1N_day` + Modbus PDF); very high (unit: LCD 0.1 kWh + 18kPV LCD Menu Map p.14 glossary `EupsL1N_day` in kWh + Modbus PDF; was medium) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 67 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x200064e2` raw; 6000XP manual silent) | HMI trace | no | no | no |
| IR 134 | EepsL2N_day | EPS L2-N energy today | kWh | 0.1 | 1 | yes | very high (HMI `EepsL2N_day` + 12000XP manual p.51 + Modbus PDF p.12) | yes | very high (name: LCD `EupsL2N_day` + 18kPV manual v2.4.2 p.76 Data › UPS figure `EupsL2N_day` + Modbus PDF); very high (unit: LCD 0.1 kWh + 18kPV LCD Menu Map p.14 glossary `EupsL2N_day` in kWh + Modbus PDF; was medium) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 67 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x200064e4` raw; 6000XP manual silent) | HMI trace | no | no | no |
| IR 135/136 | EepsL1N_all (L/H pair, u32) | EPS L1-N energy total | kWh | 0.1 | 1 | yes | very high (HMI `EepsL1N_all` + 12000XP manual p.51 + Modbus PDF p.12) | yes | very high (name: LCD `EupsL1N_all` + 18kPV manual v2.4.2 p.76 Data › UPS figure `EupsL1N_all` + Modbus PDF); very high (unit: LCD 0.1 kWh + 18kPV LCD Menu Map p.14 glossary `EupsL1N_all` in kWh + Modbus PDF; was medium) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 67 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from `0x2000651e` (all registers live); 6000XP manual silent) | HMI trace | no | no | no |
| IR 137/138 | EepsL2N_all (L/H pair, u32) | EPS L2-N energy total | kWh | 0.1 | 1 | yes | very high (HMI `EepsL2N_all` + 12000XP manual p.51 + Modbus PDF p.12) | yes | very high (name: LCD `EupsL2N_all` + 18kPV manual v2.4.2 p.76 Data › UPS figure `EupsL2N_all` + Modbus PDF); very high (unit: LCD 0.1 kWh + 18kPV LCD Menu Map p.14 glossary `EupsL2N_all` in kWh + Modbus PDF; was medium) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 67 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from `0x20006522` (all registers live); 6000XP manual silent) | HMI trace | no | no | no |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| IR 127 EPSVoltL1N | Backup (EPS/UPS) output voltage, L1 to neutral, 0.1 V, at the load terminals. | — (silent) |
| IR 128 EPSVoltL2N | Backup output voltage, L2 to neutral, 0.1 V. | — (silent) |
| IR 129 Peps_L1N | Active power on the backup output's L1 leg, whole W (the 12000XP computes it in 0.1 W and serves it ÷ 10, truncated). | adds: unit and scale; it says only "watts on each line" |
| IR 130 Peps_L2N | Active power on the backup output's L2 leg, whole W. | adds: unit and scale |
| IR 131 Seps_L1N | Apparent power on the backup output's L1 leg, VA. | — (silent) |
| IR 132 Seps_L2N | Apparent power on the backup output's L2 leg, VA. | — (silent) |
| IR 133 EepsL1N_day | Energy delivered on the backup output's L1 leg today, 0.1 kWh. | — (silent) |
| IR 134 EepsL2N_day | Energy delivered on the backup output's L2 leg today, 0.1 kWh. | — (silent) |
| IR 135/136 EepsL1N_all | Lifetime energy on the backup output's L1 leg, 0.1 kWh, u32 as low word (135) then high word (136). | — (silent) |
| IR 137/138 EepsL2N_all | Lifetime energy on the backup output's L2 leg, 0.1 kWh, u32 as low word (137) then high word (138). | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| EPSVoltL1N / L2N (IR 127/128) | name | `EPSVoltL1N`/`L2N`, EPS L1N/L2N voltage (Modbus PDF p.11) | `VepsL1N:` / `VepsL2N:` Data › UPS p1, row 2 | `VepsL1N`/`VepsL2N` L1-N / L2-N load voltage (12000XP manual p.50, Fig 14.10) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`1203` → `120.3V`, `1198` → `119.8V`) | V (12000XP manual figure `0.0V`) | very high |
| Peps_L1N / L2N (IR 129/130) | name | `Peps_L1N`/`L2N`, active power (Modbus PDF p.11) | `PepsL1N:` / `PepsL2N:` Data › UPS p1 | `PepsL1N`/`PepsL2N` (12000XP manual p.50) | very high |
|  | unit / scale | W | RAM 0.1 W, shown 1 dp (`6001` → `600.1W`); register = RAM ÷ 10 truncated (600 W) | W (12000XP manual figure `0.0W`) | very high |
| Seps_L1N / L2N (IR 131/132) | name | `Seps_L1N`/`L2N`, apparent power (Modbus PDF p.11-12) | `SepsL1N:` / `SepsL2N:` Data › UPS p1 | `SepsL1N`/`SepsL2N` (12000XP manual p.50) | very high |
|  | unit / scale | VA | RAM 1 VA; filler ×10 into fmt 11 (`700` → `700.0VA`) | VA | very high |
| EepsL1N_day / L2N_day (IR 133/134) | name | `EepsL1N_day`/`L2N_day`, daily energy (Modbus PDF p.12) | `EepsL1N_day:` / `EepsL2N_day:` Data › UPS p2/2 (table-traced, not rendered) | same labels, L1-N / L2-N daily output (12000XP manual p.51, Fig 14.11) | very high |
|  | unit / scale | 0.1 kWh | fmt 2 = 0.1 kWh, 1 dp | kWh (12000XP manual figure `5.4kWh`, `15.6kWh`) | very high |
| EepsL1N_all / L2N_all (IR 135-138) | name | `EepsL1N_all L/H`, `EepsL2N_all L/H` (Modbus PDF p.12) | `EepsL1N_all:` / `EepsL2N_all:` Data › UPS p2 (table-traced) | same labels (12000XP manual p.51); manual text calls the L2N total "(L1-N)" — a typo | very high |
|  | unit / scale / pairing | 0.1 kWh, low word then high word | u32 0.1 kWh; fmt 2 (auto-switches to MWh at large values — see [energy counters](IR028_059-energy-counters.md)); L/H split proven only statically (case 135 `u32`, case 136 `u32 >> 16`), not by a rendered value on this page (the u32 → fmt 2 path is rendered >0xFFFF on Data › Solar) | kWh (12000XP manual figure `3574.0kWh`) | very high (unit); high (L/H split: static) |

### Trace evidence

- **Modbus end:** `sub_0801deec` case 127/128 `ldrh [0x2000ce5c+0x30/+0x32]` raw; 129/130 `u32 [0x2000d0e4+0x64/+0x68] / 10`; 131/132 `ldrh [d0e4+0x8a/+0x8c]` raw; 133/134 `ldrh [0x2000c95c+0x36/+0x38]` (`0x2000c992/…994`); 135/136 `u32 [c95c+0x72]` and `>> 16`; 137/138 `u32 [c95c+0x76]` and `>> 16` (`reg_ram_trace.py`: IR 135 probe `0x1234`, IR 136 `0x0000` — low/high halves).
- **HMI end:** UPS filler `sub_0800e3ba` fills p1 from the same addresses (L1N/L2N V raw; P raw 0.1 W; S ×10) and p2 from `c95c+0x2a/+0x5a/+0x36/+0x72/+0x38/+0x76` (Eeps_day/all, EepsL1N_day/all, EepsL2N_day/all), all fmt 2.
- **Render check:** Data › UPS p1 rendered with seeds (see [IR020_025](IR020_025-EPS-output.md) render line): `VepsL1N: 120.3V  VepsL2N: 119.8V`, `PepsL1N: 600.1W  SepsL1N: 700.0VA`, `PepsL2N: 634.4W  SepsL2N: 800.0VA`. Page 2 not rendered (harness cannot page inside Data tabs); the fmt-2 rendering itself is proven on Data › Solar.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 127 139`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3), all on Data › UPS (p15) |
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

- **Rating (all IR 127-138 medium on the 18kPV):** every LCD trace is complete. Each register
  carries the same value as its VP (`trace18k.py` same-RAM proof), and the formats agree with
  the Modbus PDF: 0.1 V, 1 W, 1 VA, 0.1 kWh (u32 pairs low word first). But the **18kPV manual
  is silent**. It has no Data pages (its §9.2 LCD chapter, 18kPV manual pp.46-52, shows only the
  home screen and the settings pages). The home-screen figure (18kPV manual p.30) shows only the
  aggregate UPS voltage/frequency, which is IR 20-25, not the per-leg values (searched also
  "L1N", "L2N", "UPS", "EPS", "backup"). One rating signal → medium, untraced.

**Older 18kPV manual revisions** ([provenance.md](provenance.md#older-18kpv-manual-revisions)): their Data › UPS figure (18kPV manual v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57) labels every one of these labels (`VupsL1N`/`VupsL2N`, `PupsL1N`/`PupsL2N`, `SupsL1N`/`SupsL2N`, `EupsL1N_day`/`EupsL2N_day`, `EupsL1N_all`/`EupsL2N_all`) in the same place as LCD p15. With the Modbus PDF, every IR 127-138 **name is very high** (was medium). The **units stay medium** (LCD only): the figure shows no values, and the Monitor Center glossaries' backup-output entries (`V`/`P`/`S Backup Output`, `E_ebackupPower`) are totals, not per leg. None is 18kPV-traced.

- **18kPV LCD Menu Map (2026-12):** the 18kPV manual links this map from its p.52 QR code, and it counts as part of the manual ([provenance.md](provenance.md#the-18kpv-lcd-menu-map)). Its glossary covers IR 127-138: `VupsL1N`/`VupsL2N` in Vrms, `PupsL1N`/`PupsL2N` in W, `SupsL1N`/`SupsL2N` in VA, and `EupsL1N_day/_all`, `EupsL2N_day/_all` in kWh, p.14. With the LCD and the Modbus PDF, those units are now **very high** (were medium: no manual figure showed a value).

### Terminology / discrepancies

- Modbus PDF `EPSVoltL1N` vs 12000XP HMI/manual `VepsL1N` vs 18kPV LCD `VupsL1N`; Modbus PDF `Peps_L1N`/`Seps_L1N` vs HMI `PepsL1N`/`SepsL1N` (no underscore) vs LCD `PupsL1N`/`SupsL1N` — same fields (the 18kPV LCD says "UPS" where the 12000XP HMI says "eps"; its tab is also `UPS`).
- The 12000XP manual calls these "load" quantities and the energies "power output"; they are the EPS-port per-leg values (energy in kWh).
- HMI shows a decimal on `PepsL*N`/`SepsL*N` that the register does not carry (P truncated ÷10; S tenths always 0).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 127 / 128 (EPSVoltL1N / L2N):** live safety-bank mirrors (`+0x30` / `+0x32`),
  served verbatim. In the shared `SAFETY_TELEMETRY` contract
  ([`arm_sim_contract.py`](../../../tests/arm_sim_contract.py)) and asserted ours==factory
  by `test_safety_cpu_telemetry_reaches_modbus` and the per-image
  `test_arm_sim_self_only.py` / `test_arm_sim_factory_only.py` sweeps (T27). Our
  firmware serves them from the bank in [`safety_cpu.c`](../../../src/safety/safety_cpu.c)
  (`PUT(IR_EPS_VOLT_L1N/L2N, +0x30/+0x32)`); verified on ceaa-07xx.
- **IR 129-138 (Peps / Seps / Eeps L1N/L2N):** ARM-computed / accumulated per leg —
  like the gen power/energy (IR 123-125), these need the EPS power path + accumulator
  exercised, not reachable through telemetry ingest alone. A characterized hand-off.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 127 | EPSVoltL1N | u16 `0x20006aa8` raw | — | p.38 LCD area 5 (UPS cycle) `UPS1 V` (UPS1 = L1) |
| IR 128 | EPSVoltL2N | u16 `0x20006aaa` raw | — | p.38 LCD area 5 (UPS cycle) `UPS2 V` (UPS2 = L2) |
| IR 129 | Peps_L1N | u32 `0x20006b98` ÷ 10 | — | p.38 LCD area 5 (UPS cycle) `UPS1 kW` |
| IR 130 | Peps_L2N | u32 `0x20006b9c` ÷ 10 | — | p.38 LCD area 5 (UPS cycle) `UPS2 kW` |
| IR 131 | Seps_L1N | u16 `0x20006bbe` raw | — | silent |
| IR 132 | Seps_L2N | u16 `0x20006bc0` raw | — | silent |
| IR 133 | EepsL1N_day | u16 `0x200064e2` raw | — | silent |
| IR 134 | EepsL2N_day | u16 `0x200064e4` raw | — | silent |
| IR 135/136 | EepsL1N_all (L/H pair, u32) | `0x2000651e` (all registers live) | — | silent |
| IR 137/138 | EepsL2N_all (L/H pair, u32) | `0x20006522` (all registers live) | — | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| IR 127 | EPSVoltL1N | area 5 (UPS) page 1 of 5; seeding `0x20006aa8` with 456/5678/271 shows 46/568/27 (= register × 0.1) |
| IR 128 | EPSVoltL2N | area 5 (UPS) page 4 of 5; seeding `0x20006aaa` with 456/5678/271 shows 46/568/27 (= register × 0.1) |
| IR 129 | Peps_L1N | area 5 (UPS) page 3 of 5; seeding `0x20006b98` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001) |
| IR 130 | Peps_L2N | area 5 (UPS) page 5 of 5; seeding `0x20006b9c` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001) |
