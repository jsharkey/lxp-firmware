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

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 28 | Epv1_day | PV1 energy today | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 29 | Epv2_day | PV2 energy today | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 30 | Epv3_day | PV3 energy today | kWh | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 31 | Einv_day | inverter output energy today | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 32 | Erec_day | AC-charge rectified energy today | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 33 | Echg_day | battery charge energy today | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 34 | Edischg_day | battery discharge energy today | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 35 | Eeps_day | EPS output energy today | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 36 | Etogrid_day | export energy today | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 37 | Etouser_day | import energy today | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 40/41 | Epv1_all (L/H pair, u32) | PV1 energy total | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 42/43 | Epv2_all (L/H pair, u32) | PV2 energy total | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 44/45 | Epv3_all (L/H pair) | PV3 energy total | kWh | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 46/47 | Einv_all (L/H pair, u32) | inverter output energy total | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 48/49 | Erec_all (L/H pair, u32) | AC-charge rectified energy total | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 50/51 | Echg_all (L/H pair, u32) | battery charge energy total | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 52/53 | Edischg_all (L/H pair, u32) | battery discharge energy total | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 54/55 | Eeps_all (L/H pair, u32) | EPS output energy total | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 56/57 | Etogrid_all (L/H pair, u32) | export energy total | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 58/59 | Etouser_all (L/H pair, u32) | import energy total | kWh | 0.1 | 1 | yes | very high | — | — | HMI trace |

32-bit pairs: value = `IR[L] + 65536 × IR[H]` (×0.1 kWh), L at the lower register number.

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Epv1_day (IR 28) | name | `Epv1_day`, PV1 generation today (protocol p.8) | `Epv1_day:` Data › Solar | `Epv1_day` MPPT1 generation in one day (p.49, Fig 14.8) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c982` u16 raw → fmt 2 (0.1 kWh, 1 dp); rendered `235` → `23.5kWh` | kWh | very high |
| Epv2_day (IR 29) | name | `Epv2_day`, PV2 generation today (protocol p.8) | `Epv2_day:` Data › Solar | `Epv2_day` (p.49, Fig 14.8) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c984` u16 raw → fmt 2 (0.1 kWh, 1 dp); rendered `643` → `64.3kWh` | kWh | very high |
| Epv3_day (IR 30) | name / unit | `Epv3_day` 0.1 kWh (protocol p.8) | not on any 12000XP screen — getter `reads=[]`, **reads constant 0 on ceaa-07xx** | not mentioned (2-MPPT unit) | low |
| Einv_day (IR 31) | name | `Einv_day`, grid-connected inverter output today (protocol p.8) | `Einv_day:` Data › Grid p2 | `Einv_day` inverted energy in a day (p.50, Fig 14.9) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c990` u16 raw → fmt 2 (0.1 kWh, 1 dp); table-traced | kWh | very high |
| Erec_day (IR 32) | name | `Erec_day`, AC-charging rectified energy today (protocol p.8) | `Erec_day:` Data › Grid p2 | `Erec_day` rectified energy in a day (p.50, Fig 14.9) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c98c` u16 raw → fmt 2 (0.1 kWh, 1 dp); table-traced | kWh | very high |
| Echg_day (IR 33) | name | `Echg_day`, charged today (protocol p.8) | `Echg_day:` Data › Battery p2 | `Echg_day` charge in a day (p.49, Fig 14.7) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c97e` u16 raw → fmt 2 (0.1 kWh, 1 dp); table-traced | kWh | very high |
| Edischg_day (IR 34) | name | `Edischg_day`, discharged today (protocol p.8) | `Edischg_day:` Data › Battery p2 | `Edischg_day` (p.49, Fig 14.7) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c980` u16 raw → fmt 2 (0.1 kWh, 1 dp); table-traced | kWh | very high |
| Eeps_day (IR 35) | name | `Eeps_day`, off-grid output today (protocol p.8) | `Eeps_day:` Data › UPS p2 | `Eeps_day` daily load (L1-L2) output (p.51, Fig 14.11) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c986` u16 raw → fmt 2 (0.1 kWh, 1 dp); table-traced | kWh | very high |
| Etogrid_day (IR 36) | name | `Etogrid_day`, export to grid today (protocol p.8) | `Eexport_day:` Data › Grid p2 | `Eexport_day` (p.50, Fig 14.9) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c98a` u16 raw → fmt 2 (0.1 kWh, 1 dp); table-traced | kWh | very high |
| Etouser_day (IR 37) | name | `Etouser_day`, import from grid today (protocol p.8) | `Eimport_day:` Data › Grid p2 | `Eimport_day` (p.50, Fig 14.9) | very high |
|  | unit / scale | 0.1 kWh, u16 | `0x2000c988` u16 raw → fmt 2 (0.1 kWh, 1 dp); table-traced | kWh | very high |
| Epv1_all (IR 40/41) | name | `Epv1_all L`/`H`, cumulative (protocol p.9) | `Epv1_all:` Data › Solar | `Epv1_all` MPPT1 total (p.49, Fig 14.8; figure `34.5MWh`) | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9ae` u32 → fmt 2; rendered `345000` → `34.5MWh`; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); high (L/H split: static) |
| Epv2_all (IR 42/43) | name | `Epv2_all L`/`H`, cumulative (protocol p.9) | `Epv2_all:` Data › Solar | `Epv2_all` (p.49, Fig 14.8; figure `855.6kWh`) | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9b2` u32 → fmt 2; rendered `8556` → `855.6kWh`; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); high (L/H split: static) |
| Epv3_all (IR 44/45) | name / unit | `Epv3_all L/H` 0.1 kWh (protocol p.9) | not shown — getter `reads=[]`, **reads constant 0 on ceaa-07xx** | not mentioned | low |
| Einv_all (IR 46/47) | name | `Einv_all L`/`H`, cumulative (protocol p.9) | `Einv_all:` Data › Grid p2 | shown in Fig 14.9 (p.50) but **not described** in the text | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9ca` u32 → fmt 2; table-traced; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); high (L/H split: static) |
| Erec_all (IR 48/49) | name | `Erec_all L`/`H`, cumulative (protocol p.9) | `Erec_all:` Data › Grid p2 | shown in Fig 14.9 (p.50), not described in the text | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9c2` u32 → fmt 2; table-traced; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); high (L/H split: static) |
| Echg_all (IR 50/51) | name | `Echg_all L`/`H`, cumulative (protocol p.9) | `Echg_all:` Data › Battery p2 | `Echg_all` total charge (p.49, Fig 14.7) | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9a6` u32 → fmt 2; table-traced; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); high (L/H split: static) |
| Edischg_all (IR 52/53) | name | `Edischg_all L`/`H`, cumulative (protocol p.9) | `Edischg_all:` Data › Battery p2 | `Edischg_all` (p.49, Fig 14.7; figure `89.7MWh`) | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9aa` u32 → fmt 2; table-traced; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); high (L/H split: static) |
| Eeps_all (IR 54/55) | name | `Eeps_all L`/`H`, cumulative (protocol p.9) | `Eeps_all:` Data › UPS p2 | `Eeps_all` total load (L1-L2) output (p.51, Fig 14.11; figure `8753.5kWh`) | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9b6` u32 → fmt 2; table-traced; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); high (L/H split: static) |
| Etogrid_all (IR 56/57) | name | `Etogrid_all L`/`H`, cumulative (protocol p.9) | `Eexport_all:` Data › Grid p2 | `Eexport_all` (p.50, Fig 14.9) | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9be` u32 → fmt 2; table-traced; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); high (L/H split: static) |
| Etouser_all (IR 58/59) | name | `Etouser_all L`/`H`, cumulative (protocol p.9) | `Eimport_all:` Data › Grid p2 | `Eimport_all` (p.50, Fig 14.9) | very high |
|  | unit / scale / pairing | 0.1 kWh, low word at the even reg, high word at the odd reg | `0x2000c9ba` u32 → fmt 2; table-traced; getter serves `u32 & 0xffff` / `u32 >> 16` | kWh (MWh for large totals) | very high (unit); high (L/H split: static) |

### Trace evidence

- **Modbus end:** `sub_0801deec` serves every daily counter as a raw `ldrh` of the energy struct `0x2000c95c` and every cumulative pair as `u32` (even reg) / `u32 >> 16` (odd reg) of the same struct (`reg_ram_trace.py`: even reg probe `0x1234`, odd reg `0x0000`). Mapping, register → RAM: 28 `c982`, 29 `c984`, 30 none, 31 `c990`, 32 `c98c`, 33 `c97e`, 34 `c980`, 35 `c986`, 36 `c98a`, 37 `c988`; 40/41 `c9ae`, 42/43 `c9b2`, 44/45 none, 46/47 `c9ca`, 48/49 `c9c2`, 50/51 `c9a6`, 52/53 `c9aa`, 54/55 `c9b6`, 56/57 `c9be`, 58/59 `c9ba`. (The RAM order differs from the register order — e.g. Echg is first in RAM — so a consumer must not infer RAM layout from register numbers.)
- **HMI end:** the Solar (`sub_0800dd7c`), Battery, Grid and UPS (`sub_0800e3ba`) fillers copy exactly these addresses into the rows listed above, all with fmt 2 (`hmi_data_fields.txt`). Every one of the 18 served counters appears on the HMI under its own label; no row reads a counter the register does not.
- **Render check** (Data › Solar, `/home/user/trace/ir-ups/run1.py`): `c982=235, c984=643, c9ae=345000 (u32), c9b2=8556 (u32)` → `Epv1_day:23.5kWh  Epv1_all:34.5MWh / Epv2_day:64.3kWh  Epv2_all:855.6kWh`. This proves fmt 2 = 0.1 kWh and that the HMI reads the full u32 (345000 > 0xFFFF). Battery p2 / Grid p2 / UPS p2 rows are table-traced, not rendered (harness cannot page inside Data tabs).
- **MWh auto-range:** fmt 2 switches to `MWh` with 1 dp for large values: `8556` → `855.6kWh`, manual figure `8753.5kWh` (87535), `345000` → `34.5MWh`. The switch point lies between 87536 and 345000 raw (most likely 10 000 kWh); it is not pinned. Displays wanting HMI parity should do the same; the register itself always carries 0.1 kWh resolution.
- **Not registers:** Data › Grid p2 table also has `Eload_day`/`Eload_all` rows whose filler reads no RAM (`src=[]`, always 0) and which the manual's Fig 14.9 does not show — no IR counterpart.

### Terminology / discrepancies

- PDF `Etogrid_day/_all` = HMI/manual `Eexport_day/_all`; PDF `Etouser_day/_all` = HMI/manual `Eimport_day/_all` (proven by shared RAM `c98a`/`c9be` and `c988`/`c9ba`). Downstream maps keyed on PDF names should carry the HMI label as an alias.
- The manual words most counters as "power" ("Charge power in a day", "MPPT1 power generation"); they are energies in kWh.
- The manual says the export counters "should be 0kWh since this is an off-grid inverter"; the firmware still accumulates and serves them.
- `Einv_all`/`Erec_all` appear in the manual's Grid figure but are missing from its description list.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 30 / 44 / 45 (EPV3 day/all):** [`test_variant.c`](../../../tests/test_variant.c) asserts these PV3 energy slots are gated off on the 12000XP.
- **Epv1 day/all (IR 28 / 40 / 41, T07):** the accumulator is driven and read back by [`test_energy.py`](../../../tests/test_energy.py) / host [`test_energy.c`](../../../tests/test_energy.c) ([`energy_contract.py`](../../../tests/energy_contract.py)): IR 28 (Epv1_day) and IR 40/41 (Epv1_all, u32 split) accumulate per tick gated on a running state, and the **midnight daily reset** zeroes IR 28 while IR 40/41 persist (the shared rollover spec, docs/37).
- **All ten channels — publish mapping + 32-bit carry (T27):** host [`test_energy.c`](../../../tests/test_energy.c) drives all `ENERGY_NCH = 10` channels and asserts each maps to its own daily register (IR 28+ch) and its own 32-bit L/H cumulative pair (IR 40+2·ch / 41+2·ch) with the high word carried past `0xFFFF`, distinct value per channel (a swapped index is caught), and that undriven channels stay 0 (no cross-channel leakage in the per-tick accumulation loop). This covers IR 29, 31-37 (daily) and IR 42-43, 46-59 (cumulative) beyond the Epv1 channel-0 arithmetic parity above. (IR 30/44/45 EPV3 are variant-gated, above.)
