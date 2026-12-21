# IR 28-59 — energy counters (daily + cumulative)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

**Daily (16-bit, 0.1 kWh):** IR 28-37 — Epv1/2/3_day, Einv_day, Erec_day,
Echg_day, Edischg_day, Eeps_day, Etogrid_day, Etouser_day.

**Cumulative (32-bit L/H pairs, 0.1 kWh):** IR 40-59 — Epv1/2/3_all, Einv_all,
Erec_all, Echg_all, Edischg_all, Eeps_all, Etogrid_all, Etouser_all (see
[`modbus_map.h`](../../../include/inv/modbus_map.h) for the exact pairing).

*(IR 38-39 Vbus1/2 sit between the two blocks — see
[`IR038_039-Vbus1_Vbus2`](IR038_039-Vbus1_Vbus2.md).)*

## Where the data comes from

**ARM-accumulated.** These are energy integrals the ARM maintains over time in its
own RAM/flash (07 image: the energy struct `0x2000c95c` — daily u16 at
`+0x22…+0x34`, cumulative u32 at `+0x4a…+0x6e`; the `0x20009954` address quoted
earlier from [`docs/33`](../../33-usart2-telemetry-bank.md) is the older-image
location); they are **not** instantaneous bank
fields and are **not** battery/CAN data. 32-bit values obey the dongle's
word+byte-swapped encoding ([index](registers.md)).

> Signedness/accumulation reset: the daily counters roll at day boundary; the
> cumulative counters can be cleared via `HR 11` ResetSetting.EnergyRecordClr
> ([`HR011-ResetSetting`](HR011-ResetSetting.md)).

## How the counters accumulate

The energy routine `sub_08036274` builds every counter but PV. For each counter it adds the
matching power-block slot (`0x2000d0e4+off`, 0.1 W, the value the power register
serves ÷10) **halved** into a u32 fraction in the energy struct. When the fraction
reaches 3,600,001 it steps the daily u16 and the cumulative u32 by one (0.1 kWh) and
subtracts 3,600,000. 3,600,000 × 0.1 W·s = 0.1 kWh, so each call adds half a
second of energy: the routine must run twice a second. That rate follows from the
units; the caller's timer isn't traced.

Each counter only runs while the safety CPU's primary mode byte (`0x2000ce5c+0`, the
mode before the IR 0 merge) is in its list. Below mode 3 nothing counts.

| counter (daily / total) | integrates (power register) | slot | fraction | counts in modes |
|---|---|---|---|---|
| Einv IR 31 / 46-47 | Pinv IR 16 | `+0x30` | `+0xc6` | `0x04`, `0x10` |
| Erec IR 32 / 48-49 | Prec IR 17 | `+0x3c` | `+0xbe` | `0x10` only |
| Etouser IR 37 / 58-59 | Ptouser IR 27 | `+0x34` | `+0xb6` | `0x04`, `0x10`, `0x11`, `0x19` |
| Etogrid IR 36 / 56-57 | Ptogrid IR 26 | `+0x38` | `+0xba` | `0x04`, `0x10`, `0x11`, `0x19` |
| Eeps IR 35 / 54-55 | Peps IR 24 | `+0x60` | `+0xb2` | `0x40`, `0x80` (off-grid) |
| EepsL1N IR 133 / 135-136 | EPS L1-N power (`d148`) | `+0x64` | `+0xca` | `0x40`, `0x80` |
| EepsL2N IR 134 / 137-138 | EPS L2-N power (`d14c`) | `+0x68` | `+0xce` | `0x40`, `0x80` |
| Echg IR 33 / 50-51 | battery charge power (`d108`) | `+0x24` | `+0xa2` | `0x08`, `0x10`, `0x19`, `0x40` |
| Edischg IR 34 / 52-53 | battery discharge power (`d104`) | `+0x20` | `+0xa6` | `0x08`, `0x10`, `0x19`, `0x40` |
| Eaccouple IR 233 / 234-235 | Paccouple IR 153 (`d160`) | `+0x7c` | `+0xd2` | `0x04`, `0x10`, `0x11`, `0x19`, `0x40` |

The PV counters (IR 28/29, 40-43) are built elsewhere (`sub_08036538`) and aren't listed.

Consequences:
- **No counter runs in mode `0x20` (AC charge)**, not even Erec.
- **The gates differ per term.** For example, in `0x19` import counts but rectifier energy does not. A sum of counters, such as a downstream load energy (see [IR 153-235 › Load powers](IR153_235-beyond-spec.md#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived)), can therefore drift from the integral of the live power in those modes.
- **Not traced:** which physical states map to which primary-mode codes.

Verified by `test_energy_counter_integrands_and_mode_gates` (all ten counters × nine modes, one call each).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 28 | Epv1_day | PV1 energy today | kWh | 0.1 | 1 | yes | very high (HMI `Epv1_day` 0.1 kWh + 12000XP manual p.49 + Modbus PDF p.8) | yes | very high (LCD `Epv1_day` 0.1 kWh + v2.4.2 p.76 Data › Solar figure `Epv1_day` + 18kPV manual v2.4.2 p.60 Energy glossary `E_pv1(kWh)`, PV string 1 energy + Modbus PDF) | yes | very high (LCD trace: area 2 (PV) page 5 of 8; seeding `0x200064d2` with 456/5678/271 shows 45.6/567/27.1 (= register × 0.1); 6000XP manual p.37 LCD area 2 (PV cycle) `PV1 Energy (day)`; served from u16 `0x200064d2` raw; Modbus PDF agrees; `tools/seg6k.py`) | HMI trace | no | yes (summed into `PV Energy` Today, VP `500C`) | yes (area 2 (PV), page 5; LCD traced) |
| IR 29 | Epv2_day | PV2 energy today | kWh | 0.1 | 1 | yes | very high (HMI `Epv2_day` 0.1 kWh + 12000XP manual p.49 + Modbus PDF p.8) | yes | very high (LCD `Epv2_day` 0.1 kWh + v2.4.2 p.76 Data › Solar figure `Epv2_day` + 18kPV manual v2.4.2 p.60 Energy glossary `E_pv2(kWh)`, PV string 2 energy + Modbus PDF) | yes | very high (LCD trace: area 2 (PV) page 6 of 8; seeding `0x200064d4` with 456/5678/271 shows 45.6/567/27.1 (= register × 0.1); 6000XP manual p.37 LCD area 2 (PV cycle) `PV2 Energy (day)`; served from u16 `0x200064d4` raw; Modbus PDF agrees; `tools/seg6k.py`) | HMI trace | no | yes (summed into `PV Energy` Today, VP `500C`) | yes (area 2 (PV), page 6; LCD traced) |
| IR 30 | Epv3_day | PV3 energy today | kWh | 0.1 | 1 | no | n/a (not served: constant 0 on ceaa-07xx) | yes | very high (name: LCD `Epv3_day` + 18kPV manual v2.4.2 p.76 Data › Solar figure `Epv3_day` + 18kPV LCD Menu Map p.14 glossary + Modbus PDF); very high (unit: LCD 0.1 kWh + 18kPV LCD Menu Map p.14 glossary `Epv3_day` in kWh + Modbus PDF). On evidence; the owner's 2026-12 override (high) is no longer needed | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | yes (summed into `PV Energy` Today, VP `500C`) | no |
| IR 31 | Einv_day | inverter output energy today | kWh | 0.1 | 1 | yes | very high (HMI `Einv_day` 0.1 kWh + 12000XP manual p.50 + Modbus PDF p.8) | yes | very high (LCD `Einv_day` 0.1 kWh + v2.4.2 p.76 Data › Grid figure `Einv_day` + 18kPV manual v2.4.2 p.60 Energy glossary `E_inv(kWh)`, energy out of the AC output + Modbus PDF) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 63 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x200064e0` raw; 6000XP manual silent) | HMI trace | no | no | no |
| IR 32 | Erec_day | AC-charge rectified energy today | kWh | 0.1 | 1 | yes | very high (HMI `Erec_day` 0.1 kWh + 12000XP manual p.50 + Modbus PDF p.8) | yes | very high (LCD `Erec_day` 0.1 kWh + v2.4.2 p.76 Data › Grid figure `Erec_day` + 18kPV manual v2.4.2 p.60 Energy glossary `E_rec(kWh)`, AC-charge energy + Modbus PDF) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 69 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x200064dc` raw; 6000XP manual silent) | HMI trace | no | no | no |
| IR 33 | Echg_day | battery charge energy today | kWh | 0.1 | 1 | yes | very high (HMI `Echg_day` 0.1 kWh + 12000XP manual p.49 + Modbus PDF p.8) | yes | very high (name: LCD `Echg_day` + home `Charge Energy` Today + 18kPV manual p.47 battery charge energy + Modbus PDF); very high (unit: LCD `kWh` 1 dp + 18kPV manual v2.4.2 p.60 Energy glossary `E_charge(kWh)` + Modbus PDF) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 69 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x200064ce` raw; 6000XP manual silent) | HMI trace | no | yes (`Charge Energy` Today, VP `501E`) | no |
| IR 34 | Edischg_day | battery discharge energy today | kWh | 0.1 | 1 | yes | very high (HMI `Edischg_day` 0.1 kWh + 12000XP manual p.49 + Modbus PDF p.8) | yes | very high (name: LCD `Edischg_day` + 18kPV manual p.47 battery discharge energy, daily/accumulated + Modbus PDF); very high (unit: LCD `kWh` 1 dp + 18kPV manual v2.4.2 p.60 Energy glossary `E_discharge(kWh)` + Modbus PDF) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 67 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x200064d0` raw; 6000XP manual silent) | HMI trace | no | no | no |
| IR 35 | Eeps_day | EPS output energy today | kWh | 0.1 | 1 | yes | very high (HMI `Eeps_day` 0.1 kWh + 12000XP manual p.51 + Modbus PDF p.8) | yes | very high (LCD `Eups_day` 0.1 kWh + v2.4.2 p.76 Data › UPS figure `Eups_day` + 18kPV manual v2.4.2 p.60 Energy glossary `E_ebackupPower(kWh)`, backup (load) output energy + Modbus PDF) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 67 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x200064d6` raw; 6000XP manual silent) | HMI trace | no | no | no |
| IR 36 | Etogrid_day | export energy today | kWh | 0.1 | 1 | yes | very high (HMI `Eexport_day` 0.1 kWh + 12000XP manual p.50 + Modbus PDF p.8) | yes | very high (name: LCD `Eexport_day` + home `Export` Today + 18kPV manual p.47 grid export energy + Modbus PDF); very high (unit: LCD `kWh` 1 dp + 18kPV manual v2.4.2 p.60 Energy glossary `EnergyToGrid(kWh)` + Modbus PDF) | no | very high (ARM-parity rule A, kind 3: with the same feed-in settings on both (HR 21 b15, HR 110 b10, HR 103), the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 57 (`tools/parity6k.py energy --settings export`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x200064da` raw; 6000XP manual silent) | HMI trace | no | yes (`Export` Today, VP `5040`) | no |
| IR 37 | Etouser_day | import energy today | kWh | 0.1 | 1 | yes | very high (HMI `Eimport_day` 0.1 kWh + 12000XP manual p.50 + Modbus PDF p.8) | yes | very high (name: LCD `Eimport_day` + 18kPV manual p.47 grid import energy, daily/accumulated + Modbus PDF); very high (unit: LCD `kWh` 1 dp + 18kPV manual v2.4.2 p.60 Energy glossary `EnergyToUser(kWh)` + Modbus PDF) | yes | very high (LCD trace: area 8 (grid/generator) page 8 of 9; seeding `0x200064d8` with 456/5678/271 shows 45.6/567/27.1 (= register × 0.1); 6000XP manual p.38 LCD area 8 (grid/generator cycle) `Grid Energy (day)` (direction not stated; taken as import); served from u16 `0x200064d8` raw; Modbus PDF agrees; `tools/seg6k.py`) | HMI trace | no | no | yes (area 8 (grid/generator), page 8; LCD traced) |
| IR 40/41 | Epv1_all (L/H pair, u32) | PV1 energy total | kWh | 0.1 | 1 | yes | very high (HMI `Epv1_all` 0.1 kWh + 12000XP manual p.49 + Modbus PDF p.9) | yes | very high (LCD `Epv1_all` 0.1 kWh + v2.4.2 p.76 Data › Solar figure `Epv1_all` + 18kPV manual v2.4.2 p.60 Energy glossary `E_pv1(kWh)`, PV string 1 energy + Modbus PDF) | yes | very high (LCD trace: area 2 (PV) page 7 of 8; seeding `0x200064fe` with 456/5678/87654 shows 45.6/567/8.76 (= register × 0.1, auto-ranged); 6000XP manual p.37 LCD area 2 (PV cycle) `PV1 Energy (total to-date)`; served from `0x200064fe` (all registers live); Modbus PDF agrees; `tools/seg6k.py`) | HMI trace | no | yes (summed into `PV Energy` Total, VP `500D`) | yes (area 2 (PV), page 7; LCD traced) |
| IR 42/43 | Epv2_all (L/H pair, u32) | PV2 energy total | kWh | 0.1 | 1 | yes | very high (HMI `Epv2_all` 0.1 kWh + 12000XP manual p.49 + Modbus PDF p.9) | yes | very high (LCD `Epv2_all` 0.1 kWh + v2.4.2 p.76 Data › Solar figure `Epv2_all` + 18kPV manual v2.4.2 p.60 Energy glossary `E_pv2(kWh)`, PV string 2 energy + Modbus PDF) | yes | very high (LCD trace: area 2 (PV) page 8 of 8; seeding `0x20006502` with 456/5678/87654 shows 45.6/567/8.76 (= register × 0.1, auto-ranged); 6000XP manual p.37 LCD area 2 (PV cycle) `PV2 Energy (total to-date)`; served from `0x20006502` (all registers live); Modbus PDF agrees; `tools/seg6k.py`) | HMI trace | no | yes (summed into `PV Energy` Total, VP `500D`) | yes (area 2 (PV), page 8; LCD traced) |
| IR 44/45 | Epv3_all (L/H pair) | PV3 energy total | kWh | 0.1 | 1 | no | n/a (not served: constant 0 on ceaa-07xx) | yes | very high (name: LCD `Epv3_all` + 18kPV manual v2.4.2 p.76 Data › Solar figure `Epv3_all` + 18kPV LCD Menu Map p.14 glossary + Modbus PDF); very high (unit: LCD 0.1 kWh + 18kPV LCD Menu Map p.14 glossary `Epv3_all` in kWh + Modbus PDF). On evidence; the owner's 2026-12 override (high) is no longer needed | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | yes (summed into `PV Energy` Total, VP `500D`) | no |
| IR 46/47 | Einv_all (L/H pair, u32) | inverter output energy total | kWh | 0.1 | 1 | yes | very high (HMI `Einv_all` 0.1 kWh + 12000XP manual p.50 + Modbus PDF p.9) | yes | very high (LCD `Einv_all` 0.1 kWh + v2.4.2 p.76 Data › Grid figure `Einv_all` + 18kPV manual v2.4.2 p.60 Energy glossary `E_inv(kWh)`, energy out of the AC output + Modbus PDF) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 63 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from `0x2000651a` (all registers live); 6000XP manual silent) | HMI trace | no | no | no |
| IR 48/49 | Erec_all (L/H pair, u32) | AC-charge rectified energy total | kWh | 0.1 | 1 | yes | very high (HMI `Erec_all` 0.1 kWh + 12000XP manual p.50 + Modbus PDF p.9) | yes | very high (LCD `Erec_all` 0.1 kWh + v2.4.2 p.76 Data › Grid figure `Erec_all` + 18kPV manual v2.4.2 p.60 Energy glossary `E_rec(kWh)`, AC-charge energy + Modbus PDF) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 69 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from `0x20006512` (all registers live); 6000XP manual silent) | HMI trace | no | no | no |
| IR 50/51 | Echg_all (L/H pair, u32) | battery charge energy total | kWh | 0.1 | 1 | yes | very high (HMI `Echg_all` 0.1 kWh + 12000XP manual p.49 + Modbus PDF p.9) | yes | very high (name: LCD `Echg_all` + home `Charge Energy` Total + 18kPV manual p.47 battery charge energy + Modbus PDF); very high (unit: LCD `kWh` 1 dp + 18kPV manual v2.4.2 p.60 Energy glossary `E_charge(kWh)` + Modbus PDF) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 69 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from `0x200064f6` (all registers live); 6000XP manual silent) | HMI trace | no | yes (`Charge Energy` Total, VP `501F`) | no |
| IR 52/53 | Edischg_all (L/H pair, u32) | battery discharge energy total | kWh | 0.1 | 1 | yes | very high (HMI `Edischg_all` 0.1 kWh + 12000XP manual p.49 + Modbus PDF p.9) | yes | very high (name: LCD `Edischg_all` + 18kPV manual p.47 battery discharge energy, daily/accumulated + Modbus PDF); very high (unit: LCD `kWh` 1 dp + 18kPV manual v2.4.2 p.60 Energy glossary `E_discharge(kWh)` + Modbus PDF) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 67 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from `0x200064fa` (all registers live); 6000XP manual silent) | HMI trace | no | no | no |
| IR 54/55 | Eeps_all (L/H pair, u32) | EPS output energy total | kWh | 0.1 | 1 | yes | very high (HMI `Eeps_all` 0.1 kWh + 12000XP manual p.51 + Modbus PDF p.9) | yes | very high (LCD `Eups_all` 0.1 kWh + v2.4.2 p.76 Data › UPS figure `Eups_all` + 18kPV manual v2.4.2 p.60 Energy glossary `E_ebackupPower(kWh)`, backup (load) output energy + Modbus PDF) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 67 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from `0x20006506` (all registers live); 6000XP manual silent) | HMI trace | no | no | no |
| IR 56/57 | Etogrid_all (L/H pair, u32) | export energy total | kWh | 0.1 | 1 | yes | very high (HMI `Eexport_all` 0.1 kWh + 12000XP manual p.50 + Modbus PDF p.9) | yes | very high (name: LCD `Eexport_all` + home `Export` Total + 18kPV manual p.47 grid export energy + Modbus PDF); very high (unit: LCD `kWh` 1 dp + 18kPV manual v2.4.2 p.60 Energy glossary `EnergyToGrid(kWh)` + Modbus PDF) | no | very high (ARM-parity rule A, kind 3: with the same feed-in settings on both (HR 21 b15, HR 110 b10, HR 103), the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 57 (`tools/parity6k.py energy --settings export`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from `0x2000650e` (all registers live); 6000XP manual silent) | HMI trace | no | yes (`Export` Total, VP `5041`) | no |
| IR 58/59 | Etouser_all (L/H pair, u32) | import energy total | kWh | 0.1 | 1 | yes | very high (HMI `Eimport_all` 0.1 kWh + 12000XP manual p.50 + Modbus PDF p.9) | yes | very high (name: LCD `Eimport_all` + 18kPV manual p.47 grid import energy, daily/accumulated + Modbus PDF); very high (unit: LCD `kWh` 1 dp + 18kPV manual v2.4.2 p.60 Energy glossary `EnergyToUser(kWh)` + Modbus PDF) | yes | very high (LCD trace: area 8 (grid/generator) page 9 of 9; seeding `0x2000650a` with 456/5678/87654 shows 45.6/567/8.76 (= register × 0.1, auto-ranged); 6000XP manual p.38 LCD area 8 (grid/generator cycle) `Grid Energy (total to-date)` (direction not stated; taken as import); served from `0x2000650a` (all registers live); Modbus PDF agrees; `tools/seg6k.py`) | HMI trace | no | no | yes (area 8 (grid/generator), page 9; LCD traced) |

32-bit pairs: value = `IR[L] + 65536 × IR[H]` (×0.1 kWh), L at the lower register number.

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 28, 40/41 Epv1 | Modbus PDF p.8, p.9 | `Epv1_day`; `Epv1_all L` / `Epv1_all H` | PV1 generation today; lifetime, as a low/high word pair; 0.1 kWh |
|  | 12000XP HMI | `Epv1_day:` / `Epv1_all:` Data › Solar | 0.1 kWh, 1 dp; the total switches to MWh when large |
|  | 12000XP manual p.49 | `Epv1_day` / `Epv1_all` (Solar tab) | MPPT 1 generation in one day / in total |
|  | Lux SNA-US 12K manual p.28 | `Solar` (Data page) | the page carries PV1's daily and total generation |
|  | 18kPV LCD | `Epv1_day` / `Epv1_all` Data › Solar (p12) | kWh, 1 dp |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Epv1_day` / `Epv1_all` (Data › Solar figure; glossary) | energy made by PV string 1 today / over the unit's life, kWh |
|  | 6000XP LCD | area 2 (PV), pages 5 / 7 (no label) | kWh, 1 dp, auto-ranged |
|  | 6000XP manual p.37 | `PV1 Energy (day)` / `PV1 Energy (total to-date)` (area 2 cycle) | as the label says |
|  | Monitor Center Overview p.13 | `E_pv1(kWh)` (Data › Energy) | energy from PV string 1, charted by day, month or year |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.60; 6000XP manual v1.1.7 p.30 (v1.6.3 p.38) | `E_pv1(kWh)` | as the Overview |
| IR 29, 42/43 Epv2 | Modbus PDF p.8, p.9 | `Epv2_day`; `Epv2_all L` / `Epv2_all H` | PV2 generation today / lifetime, 0.1 kWh |
|  | 12000XP HMI | `Epv2_day:` / `Epv2_all:` Data › Solar | as Epv1 |
|  | 12000XP manual p.49 | `Epv2_day` / `Epv2_all` (Solar tab) | MPPT 2 generation in one day / in total |
|  | Lux SNA-US 12K manual p.28 | `Solar` (Data page) | the page carries PV2's daily and total generation |
|  | 18kPV LCD | `Epv2_day` / `Epv2_all` Data › Solar (p12) | kWh, 1 dp |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Epv2_day` / `Epv2_all` | energy made by PV string 2, kWh |
|  | 6000XP LCD | area 2 (PV), pages 6 / 8 (no label) | kWh, 1 dp, auto-ranged |
|  | 6000XP manual p.37 | `PV2 Energy (day)` / `PV2 Energy (total to-date)` | as the label says |
|  | Monitor Center Overview p.13 | `E_pv2(kWh)` (Data › Energy) | energy from PV string 2 |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.60; 6000XP manual v1.1.7 p.30 (v1.6.3 p.38) | `E_pv2(kWh)` | as the Overview |
| IR 30, 44/45 Epv3 | Modbus PDF p.8, p.9 | `Epv3_day`; `Epv3_all L` / `Epv3_all H` | PV3 generation today / lifetime, 0.1 kWh |
|  | 18kPV LCD | `Epv3_day` / `Epv3_all` Data › Solar (p12) | kWh, 1 dp |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Epv3_day` / `Epv3_all` | energy made by PV string 3, kWh |
|  | others | — | silent per string: the Monitor Center glossaries stop at string 2 (the Overview's `E_pv_all(kWh)`, p.13, is the whole array) |
| IR 31, 46/47 Einv | Modbus PDF p.8, p.9 | `Einv_day`; `Einv_all L` / `Einv_all H` | inverter output energy today / lifetime, 0.1 kWh |
|  | 12000XP HMI | `Einv_day:` / `Einv_all:` Data › Grid p2 | 0.1 kWh, 1 dp |
|  | 12000XP manual p.50 | `Einv_day` (Grid tab; `Einv_all` in the figure only) | the inverted energy in a day |
|  | Lux SNA-US 12K manual p.29 | `Grid (2)` (Data page) | the page carries the inverter's output for the day |
|  | 18kPV LCD | `Einv_day` / `Einv_all` Data › Grid (p14) | kWh, 1 dp |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Einv_day` / `Einv_all` | energy made by the inverter today / over its life, kWh |
|  | Monitor Center Overview p.13 | `E_inv(kWh)` (Data › Energy) | energy put out through the AC output |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.60; 6000XP manual v1.1.7 p.30 (v1.6.3 p.38) | `E_inv(kWh)` | as the Overview |
| IR 32, 48/49 Erec | Modbus PDF p.8, p.9 | `Erec_day`; `Erec_all L` / `Erec_all H` | AC-charging rectified energy today / lifetime, 0.1 kWh |
|  | 12000XP HMI | `Erec_day:` / `Erec_all:` Data › Grid p2 | 0.1 kWh, 1 dp |
|  | 12000XP manual p.50 | `Erec_day` (Grid tab; `Erec_all` in the figure only) | the rectified energy in a day |
|  | Lux SNA-US 12K manual p.29 | `Grid (2)` (Data page) | the page carries the day's rectified energy |
|  | 18kPV LCD | `Erec_day` / `Erec_all` Data › Grid (p14) | kWh, 1 dp |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Erec_day` / `Erec_all` | energy made by the rectifier today / over its life, kWh |
|  | Monitor Center Overview p.13 | `E_rec(kWh)` (Data › Energy) | energy taken in for AC charging |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.60; 6000XP manual v1.1.7 p.30 (v1.6.3 p.38) | `E_rec(kWh)` | as the Overview |
| IR 33, 50/51 Echg | Modbus PDF p.8, p.9 | `Echg_day`; `Echg_all L` / `Echg_all H` | energy charged today / lifetime, 0.1 kWh |
|  | 12000XP HMI | `Echg_day:` / `Echg_all:` Data › Battery p2 | 0.1 kWh, 1 dp |
|  | 12000XP manual p.49 | `Echg_day` / `Echg_all` (Battery tab) | charge in a day (worded "power") / total charge |
|  | Lux SNA-US 12K manual p.28 | `Battery (2)` (Data page) | the page carries the day's and the total charge |
|  | 18kPV LCD | `Echg_day` / `Echg_all` Data › Battery (p13); home (p8) `Charge Energy` `Today:` / `Total:` | kWh, 1 dp |
|  | 18kPV manual p.47; LCD Menu Map p.14 | home page battery charged energy, daily and accumulated; `Echg_day` / `Echg_All` (glossary) | energy used to charge the batteries today / over the unit's life |
|  | Monitor Center Overview p.13, p.5, p.10 | `E_charge(kWh)` (Data › Energy); §2.2 `BATTERY DISCHARGE/CHARGE` (Monitor tab); `Battery Charged` (Energy Overview) | energy used for battery charging; the Monitor tab gives today's and the since-commissioning total |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.60, p.57; 6000XP manual v1.1.7 p.30 (v1.6.3 p.38) | `E_charge(kWh)`; `Battery Discharging/Charging` | as the Overview |
| IR 34, 52/53 Edischg | Modbus PDF p.8, p.9 | `Edischg_day`; `Edischg_all L` / `Edischg_all H` | energy discharged today / lifetime, 0.1 kWh |
|  | 12000XP HMI | `Edischg_day:` / `Edischg_all:` Data › Battery p2 | 0.1 kWh, 1 dp |
|  | 12000XP manual p.49 | `Edischg_day` / `Edischg_all` (Battery tab) | discharge in a day / in total (worded "power") |
|  | Lux SNA-US 12K manual p.28 | `Battery (2)` (Data page) | the page carries the day's and the total discharge |
|  | 18kPV LCD | `Edischg_day` / `Edischg_all` Data › Battery (p13) | kWh, 1 dp |
|  | 18kPV manual p.47; LCD Menu Map p.14 | home page battery discharged energy, daily and accumulated; `Edischg_day` / `Edischg_All` (glossary) | energy the batteries discharged today / over the unit's life |
|  | Monitor Center Overview p.13, p.5, p.10 | `E_discharge(kWh)`; §2.2 `BATTERY DISCHARGE/CHARGE`; `Battery Discharged` | energy put out by battery discharge; today's and the total on the Monitor tab |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.60, p.57; 6000XP manual v1.1.7 p.30 (v1.6.3 p.38) | `E_discharge(kWh)`; `Battery Discharging/Charging` | as the Overview |
| IR 35, 54/55 Eeps | Modbus PDF p.8, p.9 | `Eeps_day`; `Eeps_all L` / `Eeps_all H` | off-grid output energy today / lifetime, 0.1 kWh |
|  | 12000XP HMI | `Eeps_day:` / `Eeps_all:` Data › UPS p2 | 0.1 kWh, 1 dp |
|  | 12000XP manual p.51 | `Eeps_day` / `Eeps_all` (UPS tab) | the load's (L1-L2) output energy in a day / in total |
|  | Lux SNA-US 12K manual p.30 | `UPS (2)` (Data page) | the page carries the load's daily and total output |
|  | 18kPV LCD | `Eups_day` / `Eups_all` Data › UPS (p15) | kWh, 1 dp |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Eups_day` / `Eups_all` | energy delivered to the load terminals today / over the unit's life |
|  | Monitor Center Overview p.13 | `E_backupPower(kWh)` (Data › Energy) | energy delivered to the load |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.60; 6000XP manual v1.1.7 p.30 (v1.6.3 p.38) | `E_ebackupPower(kWh)` (18kPV); `E_backupPower(kWh)` (6000XP) | as the Overview |
| IR 36, 56/57 Etogrid | Modbus PDF p.8, p.9 | `Etogrid_day`; `Etogrid_all L` / `Etogrid_all H` | energy exported to the grid today / lifetime, 0.1 kWh |
|  | 12000XP HMI | `Eexport_day:` / `Eexport_all:` Data › Grid p2 | 0.1 kWh, 1 dp |
|  | 12000XP manual p.50 | `Eexport_day` / `Eexport_all` (Grid tab) | energy exported to the grid in a day / in total; should be 0 on this off-grid inverter |
|  | Lux SNA-US 12K manual p.29 | `Grid (2)` (Data page) | the page carries the day's and the total export |
|  | 18kPV LCD | `Eexport_day` / `Eexport_all` Data › Grid (p14); home (p8) `Export` `Today:` / `Total:` | kWh, 1 dp |
|  | 18kPV manual p.47; LCD Menu Map p.14 | home page grid exported energy, daily and accumulated; `Eexport_day` / `Eexport_all` | energy exported to the grid today / over the unit's life |
|  | Monitor Center Overview p.13, p.5, p.10 | `EnergyToGrid(kWh)` (Data › Energy); §2.3 `FEED-IN ENERGY/IMPORT` (Monitor tab); `Export to Grid` (Energy Overview) | energy fed into the grid; today's and the since-commissioning total |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.60, p.57; 6000XP manual v1.1.7 p.30 | `EnergyToGrid(kWh)`; `Feed-in Energy/Import` | as the Overview |
| IR 37, 58/59 Etouser | Modbus PDF p.8, p.9 | `Etouser_day`; `Etouser_all L` / `Etouser_all H` | energy imported from the grid today / lifetime, 0.1 kWh |
|  | 12000XP HMI | `Eimport_day:` / `Eimport_all:` Data › Grid p2 | 0.1 kWh, 1 dp |
|  | 12000XP manual p.50 | `Eimport_day` / `Eimport_all` (Grid tab) | energy imported from the grid in a day / in total |
|  | Lux SNA-US 12K manual p.29 | `Grid (2)` (Data page) | the page carries the day's and the total import |
|  | 18kPV LCD | `Eimport_day` / `Eimport_all` Data › Grid (p14) | kWh, 1 dp |
|  | 18kPV manual p.47; LCD Menu Map p.14 | home page grid imported energy, daily and accumulated; `Eimport_day` / `Eimport_all` | energy imported from the grid today / over the unit's life |
|  | 6000XP LCD | area 8 (grid/generator), pages 8 / 9 (no label) | kWh, 1 dp, auto-ranged |
|  | 6000XP manual p.38 | `Grid Energy (day)` / `Grid Energy (total to-date)` (area 8 cycle) | as the label says |
|  | Monitor Center Overview p.13, p.5, p.10 | `EnergyFrom Grid(kWh)` (Data › Energy); §2.3 `FEED-IN ENERGY/IMPORT` (Monitor tab); `Import to User` (Energy Overview) | energy imported from the grid; today's and the since-commissioning total |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.60, p.57; 6000XP manual v1.1.7 p.30 (v1.6.3 p.38) | `EnergyToUser(kWh)`; `Feed-in Energy/Import` | as the Overview |

All daily counters are u16 and restart each day; each lifetime counter is a u32 split low word (even register) / high word (odd register), and HR 11 can clear them. Both count in 0.1 kWh.

| field | description | vs Monitor Center |
|---|---|---|
| IR 28 Epv1_day | PV input 1 energy today, 0.1 kWh per count. Served on all three models. | adds: the 0.1 kWh scale and the daily reset |
| IR 29 Epv2_day | PV input 2 energy today, 0.1 kWh per count. Served on all three models. | adds: the 0.1 kWh scale and the daily reset |
| IR 30 Epv3_day | PV input 3 energy today, 0.1 kWh per count. Live on the 18kPV only; the 12000XP and 6000XP serve a constant 0. | — (silent per string) |
| IR 31 Einv_day | Energy the inverter delivered on its AC side today, the running integral of Pinv (IR 16), 0.1 kWh per count. It counts only in some states: 12000XP primary modes `0x04` and `0x10`; 18kPV states `0x04`, `0x0C`, `0x10`, `0x14`. | adds: the scale and the state gating |
| IR 32 Erec_day | Energy drawn from the AC side to charge the battery today, the integral of Prec (IR 17), 0.1 kWh per count. The 12000XP counts it only in primary mode `0x10`, not in `0x20` (AC charge); the 18kPV in `0x20` and `0x28`. | adds: the scale and the state gating (the 12000XP doesn't count it in AC-charge mode) |
| IR 33 Echg_day | Battery charge energy today, the integral of the charge power (IR 10), 0.1 kWh per count; counted only in certain states (12000XP primary modes `0x08`, `0x10`, `0x19`, `0x40`; 18kPV: the charging states). | adds: the scale and the state gating |
| IR 34 Edischg_day | Battery discharge energy today, the integral of the discharge power (IR 11), 0.1 kWh per count; counted only in certain states (12000XP primary modes `0x08`, `0x10`, `0x19`, `0x40`; 18kPV: `0x10`, `0x14`, `0x40`, `0xC0`). | adds: the scale and the state gating |
| IR 35 Eeps_day | EPS (backup / UPS) output energy today, the integral of Peps (IR 24), 0.1 kWh per count; counted only off-grid (12000XP primary modes `0x40`, `0x80`; 18kPV `0x40`, `0x80`, `0x88`, `0xC0`). | adds: the scale and that only off-grid output counts |
| IR 36 Etogrid_day | Energy exported to the grid today, the integral of Ptogrid (IR 26), 0.1 kWh per count. 12000XP: counted in primary modes `0x04`, `0x10`, `0x11`, `0x19`; 18kPV: in any state while the export power is over 100 W. | adds: the scale and the gating |
| IR 37 Etouser_day | Energy imported from the grid today, the integral of Ptouser (IR 27), 0.1 kWh per count. Same gating as IR 36 on each model. | adds: the scale and the gating |
| IR 40/41 Epv1_all | PV input 1 lifetime energy, u32 in 0.1 kWh (IR 40 low word, IR 41 high word). Served on all three models. | adds: the scale and the word pairing |
| IR 42/43 Epv2_all | PV input 2 lifetime energy, u32 in 0.1 kWh (IR 42 low, IR 43 high). | adds: the scale and the word pairing |
| IR 44/45 Epv3_all | PV input 3 lifetime energy, u32 in 0.1 kWh (IR 44 low, IR 45 high). Live on the 18kPV only. | — (silent per string) |
| IR 46/47 Einv_all | Inverter AC-side output energy over the unit's life, u32 in 0.1 kWh (IR 46 low, IR 47 high); same gating as IR 31. | adds: the scale, the word pairing and the gating |
| IR 48/49 Erec_all | Lifetime AC-charging (rectifier) energy, u32 in 0.1 kWh (IR 48 low, IR 49 high); same gating as IR 32. | adds: the scale, the word pairing and the gating |
| IR 50/51 Echg_all | Lifetime battery charge energy, u32 in 0.1 kWh (IR 50 low, IR 51 high); same gating as IR 33. | adds: the scale and the word pairing |
| IR 52/53 Edischg_all | Lifetime battery discharge energy, u32 in 0.1 kWh (IR 52 low, IR 53 high); same gating as IR 34. | adds: the scale and the word pairing |
| IR 54/55 Eeps_all | Lifetime EPS output energy, u32 in 0.1 kWh (IR 54 low, IR 55 high); off-grid only, as IR 35. | adds: the scale and the word pairing |
| IR 56/57 Etogrid_all | Lifetime grid export energy, u32 in 0.1 kWh (IR 56 low, IR 57 high); same gating as IR 36. | adds: the scale and the word pairing |
| IR 58/59 Etouser_all | Lifetime grid import energy, u32 in 0.1 kWh (IR 58 low, IR 59 high); same gating as IR 37. | adds: the scale and the word pairing |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Epv1_day (IR 28) | name | `Epv1_day`, PV1 generation today (Modbus PDF p.8) | `Epv1_day:` Data › Solar | `Epv1_day` MPPT1 generation in one day (12000XP manual p.49, Fig 14.8) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c982` u16 raw → fmt 2 (0.1 kWh, 1 dp); rendered `235` → `23.5kWh` | kWh | very high |
| Epv2_day (IR 29) | name | `Epv2_day`, PV2 generation today (Modbus PDF p.8) | `Epv2_day:` Data › Solar | `Epv2_day` (12000XP manual p.49, Fig 14.8) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c984` u16 raw → fmt 2 (0.1 kWh, 1 dp); rendered `643` → `64.3kWh` | kWh | very high |
| Epv3_day (IR 30) | name / unit | `Epv3_day` 0.1 kWh (Modbus PDF p.8) | not on any 12000XP screen — getter `reads=[]`, **reads constant 0 on ceaa-07xx** | not mentioned (2-MPPT unit) | low |
| Einv_day (IR 31) | name | `Einv_day`, grid-connected inverter output today (Modbus PDF p.8) | `Einv_day:` Data › Grid p2 | `Einv_day` inverted energy in a day (12000XP manual p.50, Fig 14.9) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c990` u16 raw → fmt 2 (0.1 kWh, 1 dp); table-traced | kWh | very high |
| Erec_day (IR 32) | name | `Erec_day`, AC-charging rectified energy today (Modbus PDF p.8) | `Erec_day:` Data › Grid p2 | `Erec_day` rectified energy in a day (12000XP manual p.50, Fig 14.9) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c98c` u16 raw → fmt 2 (0.1 kWh, 1 dp); table-traced | kWh | very high |
| Echg_day (IR 33) | name | `Echg_day`, charged today (Modbus PDF p.8) | `Echg_day:` Data › Battery p2 | `Echg_day` charge in a day (12000XP manual p.49, Fig 14.7) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c97e` u16 raw → fmt 2 (0.1 kWh, 1 dp); table-traced | kWh | very high |
| Edischg_day (IR 34) | name | `Edischg_day`, discharged today (Modbus PDF p.8) | `Edischg_day:` Data › Battery p2 | `Edischg_day` (12000XP manual p.49, Fig 14.7) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c980` u16 raw → fmt 2 (0.1 kWh, 1 dp); table-traced | kWh | very high |
| Eeps_day (IR 35) | name | `Eeps_day`, off-grid output today (Modbus PDF p.8) | `Eeps_day:` Data › UPS p2 | `Eeps_day` daily load (L1-L2) output (12000XP manual p.51, Fig 14.11) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c986` u16 raw → fmt 2 (0.1 kWh, 1 dp); table-traced | kWh | very high |
| Etogrid_day (IR 36) | name | `Etogrid_day`, export to grid today (Modbus PDF p.8) | `Eexport_day:` Data › Grid p2 | `Eexport_day` (12000XP manual p.50, Fig 14.9) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c98a` u16 raw → fmt 2 (0.1 kWh, 1 dp); table-traced | kWh | very high |
| Etouser_day (IR 37) | name | `Etouser_day`, import from grid today (Modbus PDF p.8) | `Eimport_day:` Data › Grid p2 | `Eimport_day` (12000XP manual p.50, Fig 14.9) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c988` u16 raw → fmt 2 (0.1 kWh, 1 dp); table-traced | kWh | very high |
| Epv1_all (IR 40/41) | name | `Epv1_all L`/`H`, cumulative (Modbus PDF p.9) | `Epv1_all:` Data › Solar | `Epv1_all` MPPT1 total (12000XP manual p.49, Fig 14.8; figure `34.5MWh`) | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9ae` u32 → fmt 2; rendered `345000` → `34.5MWh`; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); medium (L/H split: getter trace + Modbus PDF p.9; the HMI shows only the whole u32 and the 12000XP manual is silent on the split) |
| Epv2_all (IR 42/43) | name | `Epv2_all L`/`H`, cumulative (Modbus PDF p.9) | `Epv2_all:` Data › Solar | `Epv2_all` (12000XP manual p.49, Fig 14.8; figure `855.6kWh`) | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9b2` u32 → fmt 2; rendered `8556` → `855.6kWh`; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); medium (L/H split: getter trace + Modbus PDF p.9; the HMI shows only the whole u32 and the 12000XP manual is silent on the split) |
| Epv3_all (IR 44/45) | name / unit | `Epv3_all L/H` 0.1 kWh (Modbus PDF p.9) | not shown — getter `reads=[]`, **reads constant 0 on ceaa-07xx** | not mentioned | low |
| Einv_all (IR 46/47) | name | `Einv_all L`/`H`, cumulative (Modbus PDF p.9) | `Einv_all:` Data › Grid p2 | shown in Fig 14.9 (12000XP manual p.50) but **not described** in the text | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9ca` u32 → fmt 2; table-traced; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); medium (L/H split: getter trace + Modbus PDF p.9; the HMI shows only the whole u32 and the 12000XP manual is silent on the split) |
| Erec_all (IR 48/49) | name | `Erec_all L`/`H`, cumulative (Modbus PDF p.9) | `Erec_all:` Data › Grid p2 | shown in Fig 14.9 (12000XP manual p.50), not described in the text | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9c2` u32 → fmt 2; table-traced; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); medium (L/H split: getter trace + Modbus PDF p.9; the HMI shows only the whole u32 and the 12000XP manual is silent on the split) |
| Echg_all (IR 50/51) | name | `Echg_all L`/`H`, cumulative (Modbus PDF p.9) | `Echg_all:` Data › Battery p2 | `Echg_all` total charge (12000XP manual p.49, Fig 14.7) | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9a6` u32 → fmt 2; table-traced; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); medium (L/H split: getter trace + Modbus PDF p.9; the HMI shows only the whole u32 and the 12000XP manual is silent on the split) |
| Edischg_all (IR 52/53) | name | `Edischg_all L`/`H`, cumulative (Modbus PDF p.9) | `Edischg_all:` Data › Battery p2 | `Edischg_all` (12000XP manual p.49, Fig 14.7; figure `89.7MWh`) | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9aa` u32 → fmt 2; table-traced; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); medium (L/H split: getter trace + Modbus PDF p.9; the HMI shows only the whole u32 and the 12000XP manual is silent on the split) |
| Eeps_all (IR 54/55) | name | `Eeps_all L`/`H`, cumulative (Modbus PDF p.9) | `Eeps_all:` Data › UPS p2 | `Eeps_all` total load (L1-L2) output (12000XP manual p.51, Fig 14.11; figure `8753.5kWh`) | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9b6` u32 → fmt 2; table-traced; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); medium (L/H split: getter trace + Modbus PDF p.9; the HMI shows only the whole u32 and the 12000XP manual is silent on the split) |
| Etogrid_all (IR 56/57) | name | `Etogrid_all L`/`H`, cumulative (Modbus PDF p.9) | `Eexport_all:` Data › Grid p2 | `Eexport_all` (12000XP manual p.50, Fig 14.9) | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9be` u32 → fmt 2; table-traced; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); medium (L/H split: getter trace + Modbus PDF p.9; the HMI shows only the whole u32 and the 12000XP manual is silent on the split) |
| Etouser_all (IR 58/59) | name | `Etouser_all L`/`H`, cumulative (Modbus PDF p.9) | `Eimport_all:` Data › Grid p2 | `Eimport_all` (12000XP manual p.50, Fig 14.9) | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9ba` u32 → fmt 2; table-traced; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); medium (L/H split: getter trace + Modbus PDF p.9; the HMI shows only the whole u32 and the 12000XP manual is silent on the split) |

### Trace evidence

- **Modbus end:** `sub_0801deec` serves every daily counter as a raw `ldrh` of the energy struct `0x2000c95c` and every cumulative pair as `u32` (even reg) / `u32 >> 16` (odd reg) of the same struct (`reg_ram_trace.py`: even reg probe `0x1234`, odd reg `0x0000`). Mapping, register → RAM: 28 `c982`, 29 `c984`, 30 none, 31 `c990`, 32 `c98c`, 33 `c97e`, 34 `c980`, 35 `c986`, 36 `c98a`, 37 `c988`; 40/41 `c9ae`, 42/43 `c9b2`, 44/45 none, 46/47 `c9ca`, 48/49 `c9c2`, 50/51 `c9a6`, 52/53 `c9aa`, 54/55 `c9b6`, 56/57 `c9be`, 58/59 `c9ba`. (The RAM order differs from the register order — e.g. Echg is first in RAM — so a consumer must not infer RAM layout from register numbers.)
- **HMI end:** the Solar (`sub_0800dd7c`), Battery, Grid and UPS (`sub_0800e3ba`) fillers copy exactly these addresses into the rows listed above, all with fmt 2 (`hmi_data_fields.txt`). Every one of the 18 served counters appears on the HMI under its own label; no row reads a counter the register does not.
- **Render check** (Data › Solar, `/home/user/trace/ir-ups/run1.py`): `c982=235, c984=643, c9ae=345000 (u32), c9b2=8556 (u32)` → `Epv1_day:23.5kWh  Epv1_all:34.5MWh / Epv2_day:64.3kWh  Epv2_all:855.6kWh`. This proves fmt 2 = 0.1 kWh and that the HMI reads the full u32 (345000 > 0xFFFF). Battery p2 / Grid p2 / UPS p2 rows are table-traced, not rendered (harness cannot page inside Data tabs).
- **MWh auto-range:** fmt 2 switches to `MWh` with 1 dp for large values: `8556` → `855.6kWh`, 12000XP manual's figure `8753.5kWh` (87535), `345000` → `34.5MWh`. The switch point lies between 87536 and 345000 raw (most likely 10 000 kWh); it is not pinned. Displays wanting HMI parity should do the same; the register itself always carries 0.1 kWh resolution.
- **Not registers:** Data › Grid p2 table also has `Eload_day`/`Eload_all` rows whose filler reads no RAM (`src=[]`, always 0) and which the 12000XP manual's Fig 14.9 does not show — no IR counterpart.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 28 60`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 28 | u16 `0x20007ef6` | `5006` | p12 `Epv1_day`, u16 5.1 digits `kWh` |
| IR 29 | u16 `0x20007fec` | `5009` | p12 `Epv2_day`, u16 5.1 digits `kWh` |
| IR 30 | u16 `0x200080ec` | `504E` | p12 `Epv3_day`, u16 5.1 digits `kWh` |
| IR 31 | u16 `0x200081ec` | `5047` | p14 `Einv_day`, u16 5.1 digits `kWh` |
| IR 32 | u16 `0x200082ec` | `504A` | p14 `Erec_day`, u16 5.1 digits `kWh` |
| IR 33 | u16 `0x20007cec` | `501E` | p13 `Echg_day`, u16 5.1 digits `kWh` |
| IR 34 | u16 `0x20007dec` | `501B` | p13 `Edischg_day`, u16 5.1 digits `kWh` |
| IR 35 | u16 `0x200083ec` | `5067` | p15 `Eups_day`, u16 5.1 digits `kWh` |
| IR 36 | u16 `0x200085ec` | `5040` | p14 `Eexport_day`, u16 5.1 digits `kWh` |
| IR 37 | u16 `0x200084ec` | `503D` | p14 `Eimport_day`, u16 5.1 digits `kWh` |
| IR 40/41 | u32 `0x20007f90` | `5007`-`5008` (high word first) | p12 `Epv1_all`, u32 9.1 digits `kWh` |
| IR 42/43 | u32 `0x20008088` | `500A`-`500B` (high word first) | p12 `Epv2_all`, u32 9.1 digits `kWh` |
| IR 44/45 | u32 `0x20008188` | `502F`-`5030` (high word first) | p12 `Epv3_all`, u32 9.1 digits `kWh` |
| IR 46/47 | u32 `0x20008288` | `5048`-`5049` (high word first) | p14 `Einv_all`, u32 9.1 digits `kWh` |
| IR 48/49 | u32 `0x20008388` | `504B`-`504C` (high word first) | p14 `Erec_all`, u32 9.1 digits `kWh` |
| IR 50/51 | u32 `0x20007d88` | `501F`-`5020` (high word first) | p13 `Echg_all`, u32 9.1 digits `kWh` |
| IR 52/53 | u32 `0x20007e88` | `501C`-`501D` (high word first) | p13 `Edischg_all`, u32 9.1 digits `kWh` |
| IR 54/55 | u32 `0x20008488` | `5068`-`5069` (high word first) | p15 `Eups_all`, u32 9.1 digits `kWh` |
| IR 56/57 | u32 `0x20008688` | `5041`-`5042` (high word first) | p14 `Eexport_all`, u32 9.1 digits `kWh` |
| IR 58/59 | u32 `0x20008588` | `503E`-`503F` (high word first) | p14 `Eimport_all`, u32 9.1 digits `kWh` |

**18kPV rating.** The 18kPV manual does not describe the Data pages. Its only LCD text (18kPV manual
p.47, home screen) says the right-hand side shows daily and accumulated solar energy, battery
charge/discharge energy, grid import/export energy and load consumption; its home-screen figure has the
headings `PV Energy`, `Charge Energy`, `Export` and `Consumption`, each with `Today:`/`Total:`. The p.30 home-screen figure has the same right-hand panel, and both match our page 8 background (`tools/dgus.py images`, V10 image file) label for label. Neither figure shows a value in those fields, so they give no unit.
- **Charge (IR 33, 50/51) and export (IR 36, 56/57):** the home page's `Charge Energy` and `Export`
  `Today:`/`Total:` fields are VPs `501E`/`501F` and `5040`/`5041`, the very VPs `trace18k.py` proves
  equal to these registers. LCD + 18kPV manual (text and figure) + Modbus PDF agree on the name:
  **very high**.
- **Discharge (IR 34, 52/53) and import (IR 37, 58/59):** the 18kPV manual's text names both as shown,
  daily and accumulated, but this LCD build's home page shows only charge and export; the LCD shows
  them on Data › Battery / Grid. LCD + 18kPV manual text + Modbus PDF agree on the name: **very high**
  (the weaker of the two groups: the 18kPV manual's statement is about the home page).
- **PV (IR 28-30, 40-45):** v2.7.6 mentions only total solar energy. The home `PV Energy` VPs
  `500C`/`500D` move with each of IR 28/29/30, so they are a sum (or a copy) of the three inputs, not one
  input, and aren't used here. The older revisions cover single trackers (see below).
- **Inverter, rectifier and UPS energy (IR 31, 32, 35, 46-49, 54/55):** not in v2.7.6 (searched: inverted,
  rectified, UPS, EPS, backup energy); covered by the older revisions (below).
- **Unit, in v2.7.6:** no unit or decimals for any displayed value.

**Older 18kPV manual revisions** ([provenance.md](provenance.md#older-18kpv-manual-revisions)):

- **Data-page figures** (18kPV manual v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57) picture Data › Solar,
  Battery, Grid and UPS with every label in the table above, in the same rows as LCD p12-p15. That is
  manual agreement on each counter's **name**. They show no values, so no unit.
- **The Monitor Center Energy glossary** (v2.4.2 p.60; v2.1 p.62, v1.3.0 p.45) lists `E_pv1(kWh)` and
  `E_pv2(kWh)` (energy of PV string 1 / 2), `E_inv(kWh)` (energy out of the AC output), `E_rec(kWh)`
  (AC-charge energy) and `E_ebackupPower(kWh)` (load energy on the backup output). It names the same
  quantity and unit as the LCD's `Epv1`/`Epv2`, `Einv`, `Erec` and `Eups` counters.
- **IR 28/29, 40-43 (PV1/PV2), IR 31/46/47 (Einv), IR 32/48/49 (Erec), IR 35/54/55 (Eups):** LCD
  (`kWh`, 1 dp, VP = raw register) + the figure label + the glossary's quantity and `kWh` + the Modbus PDF's
  0.1 kWh: name and unit **very high** (were medium). The scale and decimals are proven by the LCD
  rendering; the glossary gives the unit, not the decimals. These rows are now **18kPV-traced**.
- **IR 30, 44/45 (PV3):** the figure labels `Epv3_day`/`Epv3_all`, but the glossary stops at PV string 2.
  Name **very high** (LCD + figure + Modbus PDF); unit stays **medium** (LCD only). Not traced.
  Rated **high** by user override (owner decision, 2026-12), so a downstream PV energy sum covers all
  three strings; see [User overrides](provenance.md#user-overrides).
- **Charge, discharge, export and import (IR 33/34/36/37, 50-53, 56-59):** their names were already very
  high. The Energy glossary gives their unit: `E_charge(kWh)`, `E_discharge(kWh)`, `EnergyToGrid(kWh)`
  (feed-in) and `EnergyToUser(kWh)` (imported from the grid). With the LCD's `kWh` 1 dp and the Modbus
  PDF's 0.1 kWh, unit **very high** (was medium), so these rows are now **18kPV-traced** too.

Pages: p12 Data › Solar, p13 Battery, p14 Grid, p15 UPS. The LCD names follow the Modbus PDF's,
except that to-grid/to-user become `Eexport`/`Eimport` and EPS becomes `Eups`. The home page (p8) also shows
`Today:`/`Total:` PV, charge, export and consumption figures (VPs `500C`-`500E`, `501E`, `5020`, `5040`-`5042`, …).
The PV ones share RAM with each PV input, but the trace can't tell a per-input copy from a sum,
so they are not used as per-input evidence. The charge and export ones are the Data-page VPs themselves. IR 30 and 44/45 (PV3) are live on the 18kPV.

#### How the 18kPV counters accumulate (static trace + emulated, 2026-12)

The 18kPV's energy routine is `sub_0800e0e4` (`FAAB-1Bxx_20240528_App`). Each counter has a 0x100-byte
block: the daily u16 at `+0`, an accumulator u32 at `+0xa0`, and the lifetime u32 at `+0x9c`. The 18kPV
adds the **whole** 0.1 W power each call, not half of it. At 7,200,001 it steps the counters by 0.1 kWh
and subtracts 7,200,000, which is the same half-second call rate as the 12000XP. The grid-import block
`0x200084ec` holds three more accumulators: Pgen at `+0xa8` and Pload at `+0xb0`, with their own
day/lifetime words (see below). Two kinds of gate apply:

| counter (daily / total) | integrates | gate |
|---|---|---|
| Epv1-3 IR 28-30 / 40-45 | Ppv1-3 (`0x20009860`-`68`) | IR 0 ∈ {`04`,`08`,`0C`,`14`,`28`,`80`,`88`,`C0`} (any PV bit) |
| Einv IR 31 / 46-47 | Pinv (`0x20009830`) | IR 0 ∈ {`04`,`0C`,`10`,`14`} |
| Erec IR 32 / 48-49 | Prec (`0x20009834`) | IR 0 ∈ {`20`,`28`} — bit 5 set **and IR 0 ≠ `0x60`** |
| Echg IR 33 / 50-51 | Pcharge (`0x2000986c`) | IR 0 ∈ {`08`,`0C`,`20`,`28`,`60`,`88`} |
| Edischg IR 34 / 52-53 | Pdischarge (`0x20009870`) | IR 0 ∈ {`10`,`14`,`40`,`C0`} |
| Eeps IR 35 / 54-55 | Peps (`0x20009840`) | IR 0 ∈ {`40`,`80`,`88`,`C0`} — bit 7, or bit 6 **and IR 0 ≠ `0x60`** |
| Etogrid IR 36 / 56-57 | Ptogrid IR 26 (`0x20009874`) | any state, **only while the power is > 100 W** |
| Etouser IR 37 / 58-59 | Ptouser IR 27 (`0x20009878`) | any state, only while > 100 W |
| **Egen IR 124 / 125-126** | Pgen IR 123 (`0x20009858`) | generator input (`0x20009b25` = 1, IR 77 bit 0) **or** `0x200098dc` bit 6 (AC couple engaged) or bit 7; only while > 100 W |
| **Eload IR 171 / 172-173** | Pload IR 170 (`0x2000985c`) | any state, only while > 100 W |

Evidence: the state gates come from the disassembly, and an emulated pass of `sub_0800e0e4` over the
codes with every source power non-zero agreed (`python3 tools/emu18k_power.py gates`; `0x00`-`0x03` move only Etogrid;
Epv2/Epv3 are emulated, Epv1 is static only). The "IR 0 ∈" lists name the Table 9 codes. Some gates test bits
rather than exact codes, so off-table codes move counters too: `0x11` moves Einv and Edischg, and `0x19` moves Echg, PV
and Einv. Run the tool for any other code. The Egen and Eload steps
and their gates were checked by emulation too: preset the accumulator one tick below the step, then one
call (`tools/emu18k_power.py steps`). Pgen 500 W steps IR 124 and IR 125 with generator input, with bit 6 or with bit 7, but not
with all three clear. 90 W never steps it. Pload 500 W steps IR 171/172 in state `0x10` and in `0x00`;
90 W doesn't.

Consequences for a downstream load energy:
- **The 18kPV integrates its own load energy and generator energy.** IR 171-173 and IR 124-126 are
  live here, unlike the 12000XP (see [IR 153-235](IR153_235-beyond-spec.md#load-energy-on-the-18kpv-ir-171-173)
  and [IR 121-126](IR121_126-generator.md#18kpv)).
- **The grid, load and generator counters ignore any power at or below 100 W.** A half-second tick
  with 100 W or less adds nothing at all, so a steady low load or a trickle import never accumulates.
  A sum of these counters reads lower than the integral of the live powers ([docs/31](../../31-factory-quirks.md)).
- **State `0x60`** publishes Prec and Peps (see [IR 0 › 18kPV](IR000-State.md#18kpv)), but neither
  Erec nor Eeps runs in it. Echg does.

- **18kPV LCD Menu Map (2026-12):** the 18kPV manual links this map from its p.52 QR code, and it counts as part of the manual ([provenance.md](provenance.md#the-18kpv-lcd-menu-map)). Its glossary covers IR 30 `Epv3_day` and IR 44/45 `Epv3_all`, in kWh, p.14. This retires the owner's override that had set them to high (provenance.md, *Overrides*). With the LCD and the Modbus PDF, those units are now **very high** (were medium: no manual figure showed a value).

### Terminology / discrepancies

- Modbus PDF `Etogrid_day/_all` = HMI/12000XP manual `Eexport_day/_all`; Modbus PDF `Etouser_day/_all` = HMI/12000XP manual `Eimport_day/_all` (proven by shared RAM `c98a`/`c9be` and `c988`/`c9ba`). Downstream maps keyed on Modbus PDF names should carry the HMI label as an alias.
- The 12000XP manual words most counters as "power" ("Charge power in a day", "MPPT1 power generation"); they are energies in kWh.
- The 12000XP manual says the export counters "should be 0kWh since this is an off-grid inverter"; the firmware still accumulates and serves them.
- `Einv_all`/`Erec_all` appear in the 12000XP manual's Grid figure but are missing from its description list.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **18kPV (no test yet):** the counter gates and the 100 W floor are reproduced by `tools/emu18k_power.py gates` / `steps`, a probe rather than a test.
- **All counters (integrand slot, 0.1 kWh step, mode gates):** `test_energy_counter_integrands_and_mode_gates` in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) (factory-only oracle, calls `sub_08036274` directly).
- **IR 30 / 44 / 45 (EPV3 day/all):** [`test_variant.c`](../../../tests/test_variant.c) asserts these PV3 energy slots are gated off on the 12000XP.
- **Epv1 day/all (IR 28 / 40 / 41, T07):** the accumulator is driven and read back by [`test_energy.py`](../../../tests/test_energy.py) / host [`test_energy.c`](../../../tests/test_energy.c) ([`energy_contract.py`](../../../tests/energy_contract.py)): IR 28 (Epv1_day) and IR 40/41 (Epv1_all, u32 split) accumulate per tick gated on a running state, and the **midnight daily reset** zeroes IR 28 while IR 40/41 persist (the shared rollover spec, docs/37).
- **All ten channels — publish mapping + 32-bit carry (T27):** host [`test_energy.c`](../../../tests/test_energy.c) drives all `ENERGY_NCH = 10` channels and asserts each maps to its own daily register (IR 28+ch) and its own 32-bit L/H cumulative pair (IR 40+2·ch / 41+2·ch) with the high word carried past `0xFFFF`, distinct value per channel (a swapped index is caught), and that undriven channels stay 0 (no cross-channel leakage in the per-tick accumulation loop). This covers IR 29, 31-37 (daily) and IR 42-43, 46-59 (cumulative) beyond the Epv1 channel-0 arithmetic parity above. (IR 30/44/45 EPV3 are variant-gated, above.)

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 28 | Epv1_day | u16 `0x200064d2` raw | — | p.37 LCD area 2 (PV cycle) `PV1 Energy (day)` |
| IR 29 | Epv2_day | u16 `0x200064d4` raw | — | p.37 LCD area 2 (PV cycle) `PV2 Energy (day)` |
| IR 30 | Epv3_day | not served (constant, no RAM read) | — | silent |
| IR 31 | Einv_day | u16 `0x200064e0` raw | — | silent |
| IR 32 | Erec_day | u16 `0x200064dc` raw | — | silent |
| IR 33 | Echg_day | u16 `0x200064ce` raw | — | silent |
| IR 34 | Edischg_day | u16 `0x200064d0` raw | — | silent |
| IR 35 | Eeps_day | u16 `0x200064d6` raw | — | silent |
| IR 36 | Etogrid_day | u16 `0x200064da` raw | — | silent |
| IR 37 | Etouser_day | u16 `0x200064d8` raw | — | p.38 LCD area 8 (grid/generator cycle) `Grid Energy (day)` (direction not stated; taken as import) |
| IR 40/41 | Epv1_all (L/H pair, u32) | `0x200064fe` (all registers live) | — | p.37 LCD area 2 (PV cycle) `PV1 Energy (total to-date)` |
| IR 42/43 | Epv2_all (L/H pair, u32) | `0x20006502` (all registers live) | — | p.37 LCD area 2 (PV cycle) `PV2 Energy (total to-date)` |
| IR 44/45 | Epv3_all (L/H pair) | not served (constant, no RAM read) | — | silent |
| IR 46/47 | Einv_all (L/H pair, u32) | `0x2000651a` (all registers live) | — | silent |
| IR 48/49 | Erec_all (L/H pair, u32) | `0x20006512` (all registers live) | — | silent |
| IR 50/51 | Echg_all (L/H pair, u32) | `0x200064f6` (all registers live) | — | silent |
| IR 52/53 | Edischg_all (L/H pair, u32) | `0x200064fa` (all registers live) | — | silent |
| IR 54/55 | Eeps_all (L/H pair, u32) | `0x20006506` (all registers live) | — | silent |
| IR 56/57 | Etogrid_all (L/H pair, u32) | `0x2000650e` (all registers live) | — | silent |
| IR 58/59 | Etouser_all (L/H pair, u32) | `0x2000650a` (all registers live) | — | p.38 LCD area 8 (grid/generator cycle) `Grid Energy (total to-date)` (direction not stated; taken as import) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| IR 28 | Epv1_day | area 2 (PV) page 5 of 8; seeding `0x200064d2` with 456/5678/271 shows 45.6/567/27.1 (= register × 0.1) |
| IR 29 | Epv2_day | area 2 (PV) page 6 of 8; seeding `0x200064d4` with 456/5678/271 shows 45.6/567/27.1 (= register × 0.1) |
| IR 37 | Etouser_day | area 8 (grid/generator) page 8 of 9; seeding `0x200064d8` with 456/5678/271 shows 45.6/567/27.1 (= register × 0.1) |
| IR 40/41 | Epv1_all (L/H pair, u32) | area 2 (PV) page 7 of 8; seeding `0x200064fe` with 456/5678/87654 shows 45.6/567/8.76 (= register × 0.1, auto-ranged) |
| IR 42/43 | Epv2_all (L/H pair, u32) | area 2 (PV) page 8 of 8; seeding `0x20006502` with 456/5678/87654 shows 45.6/567/8.76 (= register × 0.1, auto-ranged) |
| IR 58/59 | Etouser_all (L/H pair, u32) | area 8 (grid/generator) page 9 of 9; seeding `0x2000650a` with 456/5678/87654 shows 45.6/567/8.76 (= register × 0.1, auto-ranged) |
