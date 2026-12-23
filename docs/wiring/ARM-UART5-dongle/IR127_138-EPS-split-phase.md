# IR 127-138 — EPS split-phase (L1N/L2N)

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 127 | EPSVoltL1N | EPS L1 voltage | Voltage of the backup (EPS) output, L1 to neutral. | HMI trace |
| IR 128 | EPSVoltL2N | EPS L2 voltage | Voltage of the backup (EPS) output, L2 to neutral. | HMI trace |
| IR 129 | Peps_L1N | EPS L1 active power | Active power of the backup (EPS) output, leg L1. | HMI trace |
| IR 130 | Peps_L2N | EPS L2 active power | Active power of the backup (EPS) output, leg L2. | HMI trace |
| IR 131 | Seps_L1N | EPS L1 apparent power | Apparent power of the backup (EPS) output, leg L1. **XR 60:** Leg voltage times leg current, off grid on split phase only. Otherwise 0. | HMI trace |
| IR 132 | Seps_L2N | EPS L2 apparent power | Apparent power of the backup (EPS) output, leg L2. **XR 60:** Leg voltage times leg current, off grid on split phase only. Otherwise 0. | HMI trace |
| IR 133 | EepsL1N_day | EPS L1 energy today | Energy from the backup (EPS) output today, leg L1. | HMI trace |
| IR 134 | EepsL2N_day | EPS L2 energy today | Energy from the backup (EPS) output today, leg L2. | HMI trace |
| IR 135/136 | EepsL1N_all | EPS L1 energy lifetime | Energy from the backup (EPS) output over the unit's life, leg L1. | HMI trace |
| IR 137/138 | EepsL2N_all | EPS L2 energy lifetime | Energy from the backup (EPS) output over the unit's life, leg L2. | HMI trace |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 131 there is a copy of the [smart-port mode](GB-HR020-SmartPortMode.md), and IR 127-130
  are [a factory-test byte and three frequencies](GB-IR120_130-status-frequency.md).
- **Same units on every model:** 0.1 V, 1 W, 1 VA, 0.1 kWh. The totals (IR 135-138) are u32 pairs, low word first.
- **Per-leg detail of the EPS output.** The aggregate values are [IR 20-25](IR020_025-EPS-output.md).
- **Powers are truncated to whole watts** (0.1 W internally ÷ 10), so a panel can show a decimal the register doesn't carry.
- **"EPS", "UPS" and "load" mean the same output here:** the Modbus PDF and the 12000XP HMI say EPS (`VepsL1N`), the 18kPV LCD
  says UPS (`VupsL1N`), and the 12000XP manual calls it the load.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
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

### Where the data comes from

| reg | served from | shown as (Data › UPS) |
|---|---|---|
| IR 127, 128 | u16 `0x2000ce5c+0x30`, `+0x32` raw: the USART2 bank ([`docs/33`](../../33-usart2-telemetry-bank.md)) | p1 row 2 `VepsL1N:` / `VepsL2N:`, 0.1 V, 1 dp (1203 → `120.3V`) |
| IR 129, 130 | u32 `0x2000d0e4+0x64`, `+0x68` (0.1 W) ÷ 10, truncated; ARM-computed | p1 `PepsL1N:` / `PepsL2N:`, 1 dp from the RAM (6001 → `600.1W`; the register reads 600) |
| IR 131, 132 | u16 `0x2000d0e4+0x8a`, `+0x8c` raw (1 VA); ARM-computed | p1 `SepsL1N:` / `SepsL2N:`, with a tenth that is always 0 (700 → `700.0VA`) |
| IR 133, 134 | u16 `0x2000c95c+0x36`, `+0x38` raw; ARM-accumulated | p2/2 `EepsL1N_day:` / `EepsL2N_day:`, 0.1 kWh, 1 dp |
| IR 135/136, 137/138 | u32 `0x2000c95c+0x72`, `+0x76`, low then high word; ARM-accumulated | p2/2 `EepsL1N_all:` / `EepsL2N_all:`, 0.1 kWh, 1 dp; switches to MWh at large values ([energy counters](IR028_059-energy-counters.md)) |

### Why these ratings

| field | basis |
|---|---|
| IR 127, 128 | **very high** (name, unit): HMI `VepsL1N` / `VepsL2N` + 12000XP manual p.50 (Fig 14.10, V) + Modbus PDF p.11 |
| IR 129, 130 | **very high** (name, unit): HMI `PepsL1N` / `PepsL2N` + 12000XP manual p.50 (W) + Modbus PDF p.11 |
| IR 131, 132 | **very high** (name, unit): HMI `SepsL1N` / `SepsL2N` + 12000XP manual p.50 (VA) + Modbus PDF p.11-12 |
| IR 133, 134 | **very high** (name, unit): HMI `EepsL1N_day` / `EepsL2N_day` + 12000XP manual p.51 (Fig 14.11, `5.4kWh`, `15.6kWh`) + Modbus PDF p.12 |
| IR 135/136, 137/138 | **very high** (name, unit): HMI `EepsL1N_all` / `EepsL2N_all` + 12000XP manual p.51 (`3574.0kWh`; its text calls the L2N total "(L1-N)", a typo) + Modbus PDF p.12. **L/H split high:** proven only statically (case 135 `u32`, case 136 `u32 >> 16`), not by a rendered value on this page |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 127 139` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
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

### Where the data comes from (18kPV)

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

### Why these ratings (18kPV)

All ten fields are **very high**, on the same three sources:

- **LCD:** Data › UPS (p15), label, unit and decimals as in the table above.
- **Manual, names:** the Data › UPS figure in the older 18kPV manual v2.4.2 p.76 (also v2.1 p.81, v1.3.0 p.57;
  [older revisions](provenance.md#older-18kpv-manual-revisions)) has every one of these labels in the same place as LCD p15. It
  shows no values.
- **Manual, units:** the [18kPV LCD Menu Map](provenance.md#the-18kpv-lcd-menu-map), which counts as part of the manual, covers
  them all in its p.14 glossary: `VupsL1N`/`VupsL2N` in Vrms, `PupsL1N`/`PupsL2N` in W, `SupsL1N`/`SupsL2N` in VA, and
  `EupsL1N_day/_all`, `EupsL2N_day/_all` in kWh.
- **Modbus PDF** p.11-12: same names and units.

The current 18kPV manual has no Data pages. Its §9.2 LCD chapter (pp.46-52) shows only the home screen and the settings pages, and
its home figure (p.30) shows only the aggregate UPS voltage and frequency, which is IR 20-25 (searched: "L1N", "L2N", "UPS",
"EPS", "backup"). The Monitor Center glossaries' backup-output entries (`V`/`P`/`S Backup Output`, `E_ebackupPower`) are totals,
not per leg.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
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

### Where each register lives (6000XP)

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

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 127-130 | **very high:** LCD trace + 6000XP manual p.38 (area 5) + Modbus PDF. For IR 128, 6000XP panel photo 1 also shows `UPS` mark `2`, `120 V` |
| IR 131, 132 | **very high** by ARM-parity rule A, kind 3: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 10 (`tools/parity6k.py power`) |
| IR 133-138 | **very high** by ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator give the same served value in 70/70 runs, non-zero in 67 (`tools/parity6k.py energy`). The sub-accumulator residuals are equal too |

For IR 131-138 the 12000XP's rating carries over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results));
the 6000XP's own LCD doesn't show them and its manual is silent.

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 127 | EPSVoltL1N | V | 0.1 | 1 | no | medium | no |
| IR 128 | EPSVoltL2N | V | 0.1 | 1 | no | medium | no |
| IR 129 | Peps_L1N | W | 1 | 0 | no | medium | no |
| IR 130 | Peps_L2N | W | 1 | 0 | no | medium | no |
| IR 131 | Seps_L1N | VA | 1 | 0 | no | medium | no |
| IR 132 | Seps_L2N | VA | 1 | 0 | no | medium | no |
| IR 133 | EepsL1N_day | kWh | 0.1 | 1 | no | low name, medium unit | no |
| IR 134 | EepsL2N_day | kWh | 0.1 | 1 | no | low name, medium unit | no |
| IR 135/136 | EepsL1N_all | kWh | 0.1 | 1 | no | low name, medium unit | no |
| IR 137/138 | EepsL2N_all | kWh | 0.1 | 1 | no | low name, medium unit | no |

### Where each register lives (XR 60)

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

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 127, IR 128 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py offgrid`): the DSP compares each with half of the set output voltage (HR 90), in the same steps as IR 20 |
| IR 129, IR 130 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py offgrid`): the off-grid overload counts each against 8.1, 10 and 12 kW, half of the levels for the total (16.2, 20 and 24 kW), so watts per leg |
| IR 131, IR 132 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): on split phase and off grid, leg voltage × leg current (120.0 V × 10.00 A = 1200). 0 on grid, and 0 on a unit not set to split phase |
| IR 133 to IR 137/138 | **low name, medium unit:** black-box: counts 0.1 kWh, but from the total EPS power word, so L1 and L2 always read the same as IR 35. It is not a per-leg figure in the states run |

## Evidence

### Labels by source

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

The Monitor Center is silent on: IR 127 EPSVoltL1N, IR 128 EPSVoltL2N, IR 131 Seps_L1N, IR 132 Seps_L2N, IR 133 EepsL1N_day, IR 134 EepsL2N_day, IR 135/136 EepsL1N_all, IR 137/138 EepsL2N_all.

### Trace evidence (12000XP)

- **Modbus end:** `sub_0801deec` case 127/128 `ldrh [0x2000ce5c+0x30/+0x32]` raw; 129/130 `u32 [0x2000d0e4+0x64/+0x68] / 10`; 131/132 `ldrh [d0e4+0x8a/+0x8c]` raw; 133/134 `ldrh [0x2000c95c+0x36/+0x38]` (`0x2000c992/…994`); 135/136 `u32 [c95c+0x72]` and `>> 16`; 137/138 `u32 [c95c+0x76]` and `>> 16` (`reg_ram_trace.py`: IR 135 probe `0x1234`, IR 136 `0x0000` — low/high halves).
- **HMI end:** UPS filler `sub_0800e3ba` fills p1 from the same addresses (L1N/L2N V raw; P raw 0.1 W; S ×10) and p2 from `c95c+0x2a/+0x5a/+0x36/+0x72/+0x38/+0x76` (Eeps_day/all, EepsL1N_day/all, EepsL2N_day/all), all fmt 2.
- **Render check:** Data › UPS p1 rendered with seeds (see [IR020_025](IR020_025-EPS-output.md) render line): `VepsL1N: 120.3V  VepsL2N: 119.8V`, `PepsL1N: 600.1W  SepsL1N: 700.0VA`, `PepsL2N: 634.4W  SepsL2N: 800.0VA`. Page 2 not rendered (harness cannot page inside Data tabs); the fmt-2 rendering itself, including u32 values above 0xFFFF, is proven on Data › Solar.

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

## History

- 2026-12: all fields on the 18kPV raised from medium to very high. First the names, from the older manuals' Data › UPS figure;
  then the units, from the LCD Menu Map. Before that the LCD was the only rating source.
- 2026-12: IR 131-138 on the 6000XP raised from low to very high by ARM-parity rule A.
