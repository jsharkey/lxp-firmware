# Energy counters

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 18kPV IR 56-59; XR 60 IR 50-53.

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 28 | Epv1_day | PV1 energy today | Energy from PV input 1 today. | HMI trace |
| IR 29 | Epv2_day | PV2 energy today | Energy from PV input 2 today. | HMI trace |
| IR 30 | Epv3_day | PV3 energy today | Energy from PV input 3 today. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 31 | Einv_day | Inverter output energy today | Energy the inverter put out on its AC side today. Pinv added up, in some operating states only. **12000XP:** Counted in states 0x04 and 0x10. **18kPV:** Counted in states 0x04, 0x0C, 0x10 and 0x14. | HMI trace |
| IR 32 | Erec_day | AC-charging energy today | Energy drawn from the AC side to charge the battery today. Prec added up, in some operating states only. **12000XP:** Counted in state 0x10 only, not in 0x20 (AC charge). **18kPV:** Counted in states 0x20 and 0x28. | HMI trace |
| IR 33 | Echg_day | Battery charge energy today | Energy into the battery today. Pcharge added up, in some operating states only. **12000XP:** Counted in states 0x08, 0x10, 0x19 and 0x40. **18kPV:** Counted in the charging states. | HMI trace |
| IR 34 | Edischg_day | Battery discharge energy today | Energy out of the battery today. Pdischarge added up, in some operating states only. **12000XP:** Counted in states 0x08, 0x10, 0x19 and 0x40. **18kPV:** Counted in states 0x10, 0x14, 0x40 and 0xC0. | HMI trace |
| IR 35 | Eeps_day | EPS output energy today | Energy from the backup (EPS) output today. Peps added up, in some operating states only. **12000XP:** Counted in states 0x40 and 0x80. **18kPV:** Counted in states 0x40, 0x80, 0x88 and 0xC0. | HMI trace |
| IR 36 | Etogrid_day | Export energy today | Energy sent to the grid today. Ptogrid added up, in some operating states only. **12000XP:** Counted in states 0x04, 0x10, 0x11 and 0x19. **18kPV:** Counted in any state while the power is over 100 W. App 0x0A and 0x0D count from 50 W. | HMI trace |
| IR 37 | Etouser_day | Import energy today | Energy drawn from the grid today. Ptouser added up, in some operating states only. **12000XP:** Counted in states 0x04, 0x10, 0x11 and 0x19. **18kPV:** Counted in any state while the power is over 100 W. App 0x0A and 0x0D count from 50 W. | HMI trace |
| IR 40/41 | Epv1_all | PV1 energy lifetime | Energy from PV input 1 over the unit's life. | HMI trace |
| IR 42/43 | Epv2_all | PV2 energy lifetime | Energy from PV input 2 over the unit's life. | HMI trace |
| IR 44/45 | Epv3_all | PV3 energy lifetime | Energy from PV input 3 over the unit's life. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 46/47 | Einv_all | Inverter output energy lifetime | Energy the inverter put out on its AC side over the unit's life. Counted in the same states as Einv_day. | HMI trace |
| IR 48/49 | Erec_all | AC-charging energy lifetime | Energy drawn from the AC side to charge the battery over the unit's life. Counted in the same states as Erec_day. | HMI trace |
| IR 50/51 | Echg_all | Battery charge energy lifetime | Energy into the battery over the unit's life. Counted in the same states as Echg_day. | HMI trace |
| IR 52/53 | Edischg_all | Battery discharge energy lifetime | Energy out of the battery over the unit's life. Counted in the same states as Edischg_day. | HMI trace |
| IR 54/55 | Eeps_all | EPS output energy lifetime | Energy from the backup (EPS) output over the unit's life. Counted in the same states as Eeps_day. | HMI trace |
| IR 56/57 | Etogrid_all | Export energy lifetime | Energy sent to the grid over the unit's life. Counted in the same states as Etogrid_day. **18kPV:** From App 0x1E, with a WattNode meter: the meter's own total. | HMI trace |
| IR 58/59 | Etouser_all | Import energy lifetime | Energy drawn from the grid over the unit's life. Counted in the same states as Etouser_day. **18kPV:** From App 0x1E, with a WattNode meter: the meter's own total. | HMI trace |

<!-- End of the generated part. -->

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 28-41 there are [load, generator, UPS and smart-port powers](gridboss-voltages-powers.md), and IR 42-59 count [different energies](gridboss-energy.md).
- **Every counter is in 0.1 kWh, 1 dp, on every model.** Today counters are u16 (IR 28-37), lifetime counters u32 pairs (IR 40-59).
- **Pairs:** value = `IR[L] + 65536 × IR[H]`, with L at the lower register number. 32-bit values obey the dongle's word+byte-swapped
  encoding ([index](../registers.md)); [`modbus_map.h`](../../../../include/inv/modbus_map.h) has the exact pairing. IR 38-39 between the two
  blocks are [Vbus1/2](inverter-power.md).
- **PV3 (IR 30, 44/45) is live on the 18kPV only.** The 12000XP and 6000XP serve a constant 0.
- **Each counter integrates a power register,** and only in certain states, which differ per counter and per model
  ([12000XP](#how-the-counters-accumulate), [18kPV](#how-the-18kpv-counters-accumulate-static-trace--emulated)). A sum of counters, such as a
  downstream load energy, can drift from the integral of the live powers.
- **Load and generator energy:** the 18kPV keeps its own, in IR 171-173 and [IR 124-126](generator.md#18kpv). The 12000XP doesn't.
- **Resets:** the daily counters roll at the day boundary. The lifetime counters can be cleared through HR 11
  `ResetSetting.EnergyRecordClr` ([`commands`](commands.md)).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 28 | Epv1_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 29 | Epv2_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 30 | Epv3_day | — | — | — | no | n/a (not served) | no |
| IR 31 | Einv_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 32 | Erec_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 33 | Echg_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 34 | Edischg_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 35 | Eeps_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 36 | Etogrid_day | kWh | 0.1 | 1 | yes | low (user override) | no |
| IR 37 | Etouser_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 40/41 | Epv1_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 42/43 | Epv2_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 44/45 | Epv3_all | — | — | — | no | n/a (not served) | no |
| IR 46/47 | Einv_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 48/49 | Erec_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 50/51 | Echg_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 52/53 | Edischg_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 54/55 | Eeps_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 56/57 | Etogrid_all | kWh | 0.1 | 1 | yes | low (user override) | no |
| IR 58/59 | Etouser_all | kWh | 0.1 | 1 | yes | very high | no |

<!-- End of the generated part. -->

> Firmware: `ceaa-07xx`.

### Where the data comes from

**Accumulated by the ARM** in its energy struct `0x2000c95c` (daily u16 at `+0x22…+0x34`, lifetime u32 at `+0x4a…+0x6e`) and flash. They aren't instantaneous bank fields and aren't battery/CAN data.
([`docs/33`](../../../33-usart2-telemetry-bank.md) quotes `0x20009954`, the older image's location.)

| reg | served from | shown as | 12000XP manual |
|---|---|---|---|
| IR 28 | u16 `0x2000c982` | `Epv1_day:` Data › Solar | p.49, Fig 14.8 |
| IR 29 | u16 `0x2000c984` | `Epv2_day:` Data › Solar | p.49, Fig 14.8 |
| IR 31 | u16 `0x2000c990` | `Einv_day:` Data › Grid p2 | p.50, Fig 14.9 |
| IR 32 | u16 `0x2000c98c` | `Erec_day:` Data › Grid p2 | p.50, Fig 14.9 |
| IR 33 | u16 `0x2000c97e` | `Echg_day:` Data › Battery p2 | p.49, Fig 14.7 |
| IR 34 | u16 `0x2000c980` | `Edischg_day:` Data › Battery p2 | p.49, Fig 14.7 |
| IR 35 | u16 `0x2000c986` | `Eeps_day:` Data › UPS p2 | p.51, Fig 14.11 |
| IR 36 | u16 `0x2000c98a` | `Eexport_day:` Data › Grid p2 | p.50, Fig 14.9 |
| IR 37 | u16 `0x2000c988` | `Eimport_day:` Data › Grid p2 | p.50, Fig 14.9 |
| IR 40/41 | u32 `0x2000c9ae` | `Epv1_all:` Data › Solar | p.49, Fig 14.8 (figure `34.5MWh`) |
| IR 42/43 | u32 `0x2000c9b2` | `Epv2_all:` Data › Solar | p.49, Fig 14.8 (figure `855.6kWh`) |
| IR 46/47 | u32 `0x2000c9ca` | `Einv_all:` Data › Grid p2 | p.50, Fig 14.9 (figure only) |
| IR 48/49 | u32 `0x2000c9c2` | `Erec_all:` Data › Grid p2 | p.50, Fig 14.9 (figure only) |
| IR 50/51 | u32 `0x2000c9a6` | `Echg_all:` Data › Battery p2 | p.49, Fig 14.7 |
| IR 52/53 | u32 `0x2000c9aa` | `Edischg_all:` Data › Battery p2 | p.49, Fig 14.7 (figure `89.7MWh`) |
| IR 54/55 | u32 `0x2000c9b6` | `Eeps_all:` Data › UPS p2 | p.51, Fig 14.11 (figure `8753.5kWh`) |
| IR 56/57 | u32 `0x2000c9be` | `Eexport_all:` Data › Grid p2 | p.50, Fig 14.9 |
| IR 58/59 | u32 `0x2000c9ba` | `Eimport_all:` Data › Grid p2 | p.50, Fig 14.9 |
| IR 30, 44/45 | constant 0 | nothing | not mentioned (2-MPPT unit) |

- **Pairs** are served as `u32 & 0xffff` (even register) and `u32 >> 16` (odd register).
- **Display:** 0.1 kWh, 1 dp. Large totals switch to `MWh` ([auto-range](#trace-evidence-12000xp)); the register always carries 0.1 kWh.
- **RAM order differs from register order** (Echg is first in RAM), so don't infer one from the other.

### How the counters accumulate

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
- **The gates differ per term.** For example, in `0x19` import counts but rectifier energy does not. A sum of counters, such as a downstream load energy (see [IR 153-235 › Load powers](load-power.md#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived)), can therefore drift from the integral of the live power in those modes.
- **Not traced:** which physical states map to which primary-mode codes.

Verified by `test_energy_counter_integrands_and_mode_gates` (all ten counters × nine modes, one call each).

### Why these ratings

| field | basis |
|---|---|
| IR 28, 29, 31-37, 40-43, 46-59 | **very high,** name and unit: HMI row in 0.1 kWh + 12000XP manual (both in the table above) + Modbus PDF p.8 (today) / p.9 (lifetime). `Einv_all` and `Erec_all` are in the manual's Fig 14.9 but not described in its text |
| IR 36, 56/57 | **low by user override** ([overrides](../provenance.md#user-overrides)). **Evidence alone: very high**, as the row above |
| the L/H order of the pairs | **medium:** getter trace + Modbus PDF p.9. The HMI shows only the whole u32, and the 12000XP manual is silent on the split |
| IR 30, 44/45 | **n/a (not served):** constant 0 on ceaa-07xx (`reads=[]`). Only the Modbus PDF names them here |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 28 | Epv1_day | kWh | 0.1 | 1 | yes | very high | yes (summed into `PV Energy` Today, VP `500C`) |
| IR 29 | Epv2_day | kWh | 0.1 | 1 | yes | very high | yes (summed into `PV Energy` Today, VP `500C`) |
| IR 30 | Epv3_day | kWh | 0.1 | 1 | yes | very high | yes (summed into `PV Energy` Today, VP `500C`) |
| IR 31 | Einv_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 32 | Erec_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 33 | Echg_day | kWh | 0.1 | 1 | yes | very high | yes (`Charge Energy` Today, VP `501E`) |
| IR 34 | Edischg_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 35 | Eeps_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 36 | Etogrid_day | kWh | 0.1 | 1 | yes | very high | yes (`Export` Today, VP `5040`) |
| IR 37 | Etouser_day | kWh | 0.1 | 1 | yes | very high | no |
| IR 40/41 | Epv1_all | kWh | 0.1 | 1 | yes | very high | yes (summed into `PV Energy` Total, VP `500D`) |
| IR 42/43 | Epv2_all | kWh | 0.1 | 1 | yes | very high | yes (summed into `PV Energy` Total, VP `500D`) |
| IR 44/45 | Epv3_all | kWh | 0.1 | 1 | yes | very high | yes (summed into `PV Energy` Total, VP `500D`) |
| IR 46/47 | Einv_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 48/49 | Erec_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 50/51 | Echg_all | kWh | 0.1 | 1 | yes | very high | yes (`Charge Energy` Total, VP `501F`) |
| IR 52/53 | Edischg_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 54/55 | Eeps_all | kWh | 0.1 | 1 | yes | very high | no |
| IR 56/57 | Etogrid_all | kWh | 0.1 | 1 | yes | very high | yes (`Export` Total, VP `5041`) |
| IR 58/59 | Etouser_all | kWh | 0.1 | 1 | yes | very high | no |

<!-- End of the generated part. -->

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 28 60` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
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

- **Pages:** p12 Data › Solar, p13 Battery, p14 Grid, p15 UPS. The labels follow the Modbus PDF's, except that to-grid/to-user become
  `Eexport`/`Eimport` and EPS becomes `Eups`.
- **Home page (p8)** `Today:`/`Total:` figures (VPs `500C`-`500E`, `501E`, `5020`, `5040`-`5042`, …): `Charge Energy` and `Export` are the
  Data-page VPs themselves (`501E`/`501F`, `5040`/`5041`). `PV Energy` (`500C`/`500D`) moves with each of IR 28/29/30, so it is a sum of the three
  (the trace can't rule out a per-input copy) and isn't evidence for any one. There is also a `Consumption` figure (IR 171-173).
- **When they count:** [how the 18kPV counters accumulate](#how-the-18kpv-counters-accumulate-static-trace--emulated). The grid, load and
  generator counters ignore any power at or below 100 W.

### Why these ratings (18kPV)

Every row is **very high** in name and unit. All share two sources: the LCD (`kWh`, 1 dp, VP = raw register) and the Modbus PDF (0.1 kWh). The
18kPV manual side is below; "figure" is the older revisions' Data-page figure (v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57) and "glossary" their
Monitor Center Energy glossary (v2.4.2 p.60; v2.1 p.62, v1.3.0 p.45).

| field | manual, name | manual, unit |
|---|---|---|
| IR 28, 40/41 (PV1) | figure `Epv1_day` / `Epv1_all` | glossary `E_pv1(kWh)`, PV string 1 energy |
| IR 29, 42/43 (PV2) | figure `Epv2_day` / `Epv2_all` | glossary `E_pv2(kWh)`, PV string 2 energy |
| IR 30, 44/45 (PV3) | figure `Epv3_day` / `Epv3_all`; LCD Menu Map p.14 glossary | [LCD Menu Map](../provenance.md#the-18kpv-lcd-menu-map) p.14 glossary, kWh. The Energy glossary stops at PV string 2 |
| IR 31, 46/47 (Einv) | figure `Einv_day` / `Einv_all` | glossary `E_inv(kWh)`, energy out of the AC output |
| IR 32, 48/49 (Erec) | figure `Erec_day` / `Erec_all` | glossary `E_rec(kWh)`, AC-charge energy |
| IR 33, 50/51 (Echg) | p.47 battery charge energy; home `Charge Energy` | glossary `E_charge(kWh)` |
| IR 34, 52/53 (Edischg) | p.47 battery discharge energy, daily and accumulated | glossary `E_discharge(kWh)` |
| IR 35, 54/55 (Eeps) | figure `Eups_day` / `Eups_all` | glossary `E_ebackupPower(kWh)`, backup (load) output energy |
| IR 36, 56/57 (Etogrid) | p.47 grid export energy; home `Export` | glossary `EnergyToGrid(kWh)`, feed-in |
| IR 37, 58/59 (Etouser) | p.47 grid import energy, daily and accumulated | glossary `EnergyToUser(kWh)`, imported from the grid |

- **Current manual (v2.7.6):** it describes no Data pages. Its only LCD text (p.47, home screen) lists daily and accumulated solar,
  charge/discharge, import/export and load energy. The p.47 and p.30 home figures match our page 8 background label for label
  (`tools/dgus.py images`, V10 image file), but show no value, unit or decimals. It has nothing on inverter, rectifier or UPS energy (searched:
  inverted, rectified, UPS, EPS, backup energy).
- **Discharge and import** are the weaker names: the p.47 text is about the home page, and this LCD build shows them only on Data › Battery and
  Data › Grid.
- **Scale and decimals** are proven by the LCD rendering. The glossaries give the unit only, and the older figures show no values. The figures
  picture every label in the table above, in the same rows as LCD p12-p15 ([older revisions](../provenance.md#older-18kpv-manual-revisions)).
- The LCD Menu Map counts as part of the 18kPV manual, which links it from its p.52 QR code.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 28 | Epv1_day | kWh | 0.1 | 1 | yes | very high | yes (area 2 (PV), page 5; LCD traced) |
| IR 29 | Epv2_day | kWh | 0.1 | 1 | yes | very high | yes (area 2 (PV), page 6; LCD traced) |
| IR 30 | Epv3_day | — | — | — | no | n/a (not served) | no |
| IR 31 | Einv_day | kWh | 0.1 | 1 | no | very high | no |
| IR 32 | Erec_day | kWh | 0.1 | 1 | no | very high | no |
| IR 33 | Echg_day | kWh | 0.1 | 1 | no | very high | no |
| IR 34 | Edischg_day | kWh | 0.1 | 1 | no | very high | no |
| IR 35 | Eeps_day | kWh | 0.1 | 1 | no | very high | no |
| IR 36 | Etogrid_day | kWh | 0.1 | 1 | no | low (user override) | no |
| IR 37 | Etouser_day | kWh | 0.1 | 1 | yes | very high | yes (area 8 (grid/generator), page 8; LCD traced) |
| IR 40/41 | Epv1_all | kWh | 0.1 | 1 | yes | very high | yes (area 2 (PV), page 7; LCD traced) |
| IR 42/43 | Epv2_all | kWh | 0.1 | 1 | yes | very high | yes (area 2 (PV), page 8; LCD traced) |
| IR 44/45 | Epv3_all | — | — | — | no | n/a (not served) | no |
| IR 46/47 | Einv_all | kWh | 0.1 | 1 | no | very high | no |
| IR 48/49 | Erec_all | kWh | 0.1 | 1 | no | very high | no |
| IR 50/51 | Echg_all | kWh | 0.1 | 1 | no | very high | no |
| IR 52/53 | Edischg_all | kWh | 0.1 | 1 | no | very high | no |
| IR 54/55 | Eeps_all | kWh | 0.1 | 1 | no | very high | no |
| IR 56/57 | Etogrid_all | kWh | 0.1 | 1 | no | low (user override) | no |
| IR 58/59 | Etouser_all | kWh | 0.1 | 1 | yes | very high | yes (area 8 (grid/generator), page 9; LCD traced) |

<!-- End of the generated part. -->

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

### Where each register lives (6000XP)

| reg | served from (raw) | shown as (LCD trace) | 6000XP manual |
|---|---|---|---|
| IR 28 | u16 `0x200064d2` | area 2 (PV) page 5 of 8 | p.37 area 2 `PV1 Energy (day)` |
| IR 29 | u16 `0x200064d4` | area 2 (PV) page 6 of 8 | p.37 area 2 `PV2 Energy (day)` |
| IR 31 | u16 `0x200064e0` | — | silent |
| IR 32 | u16 `0x200064dc` | — | silent |
| IR 33 | u16 `0x200064ce` | — | silent |
| IR 34 | u16 `0x200064d0` | — | silent |
| IR 35 | u16 `0x200064d6` | — | silent |
| IR 36 | u16 `0x200064da` | — | silent |
| IR 37 | u16 `0x200064d8` | area 8 (grid/generator) page 8 of 9 | p.38 area 8 `Grid Energy (day)` |
| IR 40/41 | u32 `0x200064fe` | area 2 (PV) page 7 of 8 | p.37 area 2 `PV1 Energy (total to-date)` |
| IR 42/43 | u32 `0x20006502` | area 2 (PV) page 8 of 8 | p.37 area 2 `PV2 Energy (total to-date)` |
| IR 46/47 | u32 `0x2000651a` | — | silent |
| IR 48/49 | u32 `0x20006512` | — | silent |
| IR 50/51 | u32 `0x200064f6` | — | silent |
| IR 52/53 | u32 `0x200064fa` | — | silent |
| IR 54/55 | u32 `0x20006506` | — | silent |
| IR 56/57 | u32 `0x2000650e` | — | silent |
| IR 58/59 | u32 `0x2000650a` | area 8 (grid/generator) page 9 of 9 | p.38 area 8 `Grid Energy (total to-date)` |
| IR 30, 44/45 | constant 0, no RAM read | — | — |

- **LCD trace** (`tools/seg6k.py`; areas are the manual's p.37 LCD areas), all = register × 0.1. Seeding a today counter with 456/5678/271 shows
  45.6/567/27.1. Seeding a total with 456/5678/87654 shows 45.6/567/8.76, auto-ranged.
- **`Grid Energy` is taken as import.** The manual doesn't state the direction.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 28, 29, 37, 40-43, 58/59 | **very high:** LCD trace + 6000XP manual (both in the table above) + Modbus PDF |
| IR 31-35, 46-55 | **very high:** the 12000XP's rating carries over by ARM-parity rule A, kind 3 ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). The same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs (`tools/parity6k.py energy`). Runs with a non-zero value: Einv 63, Erec 69, Echg 69, Edischg 67, Eeps 67. On this model alone the only source is the Modbus PDF |
| IR 36, 56/57 | **low by user override** ([overrides](../provenance.md#user-overrides)). **Evidence alone: very high:** the same rule, run with the same feed-in settings on both (HR 21 b15, HR 110 b10, HR 103): 70/70 runs equal, non-zero in 57 (`tools/parity6k.py energy --settings export`) |
| IR 30, 44/45 | **n/a (not served):** constant 0 on ccaa-xx12xx |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 28 | Epv1_day | kWh | 0.1 | 1 | no | high | no |
| IR 29 | Epv2_day | kWh | 0.1 | 1 | no | high | no |
| IR 30 | Epv3_day | kWh | 0.1 | 1 | no | high | no |
| IR 31 | Einv_day | kWh | 0.1 | 1 | no | high | no |
| IR 32 | Erec_day | kWh | 0.1 | 1 | no | high | no |
| IR 33 | Echg_day | kWh | 0.1 | 1 | no | high | no |
| IR 34 | Edischg_day | kWh | 0.1 | 1 | no | high | no |
| IR 35 | Eeps_day | kWh | 0.1 | 1 | no | high | no |
| IR 36 | Etogrid_day | kWh | 0.1 | 1 | no | high | no |
| IR 37 | Etouser_day | kWh | 0.1 | 1 | no | high | no |
| IR 40/41 | Epv1_all | kWh | 0.1 | 1 | no | high | no |
| IR 42/43 | Epv2_all | kWh | 0.1 | 1 | no | high | no |
| IR 44/45 | Epv3_all | kWh | 0.1 | 1 | no | high | no |
| IR 46/47 | Einv_all | kWh | 0.1 | 1 | no | high | no |
| IR 48/49 | Erec_all | kWh | 0.1 | 1 | no | high | no |
| IR 50/51 | Echg_all | kWh | 0.1 | 1 | no | high | no |
| IR 52/53 | Edischg_all | kWh | 0.1 | 1 | no | high | no |
| IR 54/55 | Eeps_all | kWh | 0.1 | 1 | no | high | no |
| IR 56/57 | Etogrid_all | kWh | 0.1 | 1 | no | high | no |
| IR 58/59 | Etouser_all | kWh | 0.1 | 1 | no | high | no |

<!-- End of the generated part. -->

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 28 | `0x2000cb7a` u16 |
| IR 29 | `0x2000cc70` u16 |
| IR 30 | `0x2000cd70` u16 |
| IR 31 | `0x2000ce70` u16 |
| IR 32 | `0x2000cf70` u16 |
| IR 33 | `0x2000c970` u16 |
| IR 34 | `0x2000ca70` u16 |
| IR 35 | `0x2000d070` u16 |
| IR 36 | `0x2000d270` u16 |
| IR 37 | `0x2000d170` u16 |
| IR 40-41 | `0x2000cc14` u32 |
| IR 42-43 | `0x2000cd0c` u32 |
| IR 44-45 | `0x2000ce0c` u32 |
| IR 46-47 | `0x2000cf0c` u32 |
| IR 48-49 | `0x2000d00c` u32 |
| IR 50-51 | `0x2000d571` u8, `0x2000ca0c` u32; `0x2000ca0c` u32 |
| IR 52-53 | `0x2000cb0c` u32 |
| IR 54-55 | `0x2000d10c` u32 |
| IR 56-57 | `0x2000d572` u8, `0x2000d30c` u32; `0x2000d30c` u32 |
| IR 58-59 | `0x2000d20c` u32 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 28 to IR 58/59 | **high:** Monitor Center (XR 60) shows each one by name in kWh for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), and over two days the powers add up to those that moved, within about 2 % (charge, discharge, import, export, inverter, AC charge). Also black-box: a steady power word makes it count at exactly 0.1 kWh per step (1 ms tick, 0.5 s integration), in the state codes that match its name |

## Evidence

### Labels by source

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

| field | our description vs the Monitor Center |
|---|---|
| IR 28 Epv1_day | adds: the 0.1 kWh scale and the daily reset |
| IR 29 Epv2_day | adds: the 0.1 kWh scale and the daily reset |
| IR 30 Epv3_day | — (silent per string) |
| IR 31 Einv_day | adds: the scale and the state gating |
| IR 32 Erec_day | adds: the scale and the state gating (the 12000XP doesn't count it in AC-charge mode) |
| IR 33 Echg_day | adds: the scale and the state gating |
| IR 34 Edischg_day | adds: the scale and the state gating |
| IR 35 Eeps_day | adds: the scale and that only off-grid output counts |
| IR 36 Etogrid_day | adds: the scale and the gating |
| IR 37 Etouser_day | adds: the scale and the gating |
| IR 40/41 Epv1_all | adds: the scale and the word pairing |
| IR 42/43 Epv2_all | adds: the scale and the word pairing |
| IR 44/45 Epv3_all | — (silent per string) |
| IR 46/47 Einv_all | adds: the scale, the word pairing and the gating |
| IR 48/49 Erec_all | adds: the scale, the word pairing and the gating |
| IR 50/51 Echg_all | adds: the scale and the word pairing |
| IR 52/53 Edischg_all | adds: the scale and the word pairing |
| IR 54/55 Eeps_all | adds: the scale and the word pairing |
| IR 56/57 Etogrid_all | adds: the scale and the word pairing |
| IR 58/59 Etouser_all | adds: the scale and the word pairing |

### Trace evidence (12000XP)

- **Modbus end:** `sub_0801deec` serves every daily counter as a raw `ldrh` of the energy struct `0x2000c95c` and every cumulative pair as `u32` (even reg) / `u32 >> 16` (odd reg) of the same struct (`reg_ram_trace.py`: even reg probe `0x1234`, odd reg `0x0000`). The addresses are in [Where the data comes from](#where-the-data-comes-from).
- **HMI end:** the Solar (`sub_0800dd7c`), Battery, Grid and UPS (`sub_0800e3ba`) fillers copy exactly these addresses into their rows, all with fmt 2 (`hmi_data_fields.txt`). Every one of the 18 served counters appears on the HMI under its own label; no row reads a counter the register does not.
- **Render check** (Data › Solar, `/home/user/trace/ir-ups/run1.py`): `c982=235, c984=643, c9ae=345000 (u32), c9b2=8556 (u32)` → `Epv1_day:23.5kWh  Epv1_all:34.5MWh / Epv2_day:64.3kWh  Epv2_all:855.6kWh`. This proves fmt 2 = 0.1 kWh and that the HMI reads the full u32 (345000 > 0xFFFF). Battery p2 / Grid p2 / UPS p2 rows are table-traced, not rendered (harness cannot page inside Data tabs).
- **MWh auto-range:** fmt 2 switches to `MWh` with 1 dp for large values: `8556` → `855.6kWh`, 12000XP manual's figure `8753.5kWh` (87535), `345000` → `34.5MWh`. The switch point lies between 87536 and 345000 raw (most likely 10 000 kWh); it is not pinned. Displays wanting HMI parity should do the same; the register itself always carries 0.1 kWh resolution.
- **Not registers:** Data › Grid p2 table also has `Eload_day`/`Eload_all` rows whose filler reads no RAM (`src=[]`, always 0) and which the 12000XP manual's Fig 14.9 does not show — no IR counterpart.

### How the 18kPV counters accumulate (static trace + emulated)

The 18kPV's energy routine is `sub_0800e0e4` (`FAAB-1Bxx_20240528_App`). Each counter has a 0x100-byte
block: the daily u16 at `+0`, an accumulator u32 at `+0xa0`, and the lifetime u32 at `+0x9c`. The 18kPV
adds the **whole** 0.1 W power each call, not half of it. At 7,200,001 it steps the counters by 0.1 kWh
and subtracts 7,200,000, which is the same half-second call rate as the 12000XP. The grid-import block
`0x200084ec` also holds the accumulators for Pgen at `+0xa8` and Pload at `+0xb0`, with their own
day/lifetime words (IR 124-126 and IR 171-173). Two kinds of gate apply:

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
  live here, unlike the 12000XP (see [IR 153-235](load-power.md#load-energy-on-the-18kpv-ir-171-173)
  and [IR 121-126](generator.md#18kpv)).
- **The grid, load and generator counters ignore any power at or below 100 W.** A half-second tick
  with 100 W or less adds nothing at all, so a steady low load or a trickle import never accumulates.
  A sum of these counters reads lower than the integral of the live powers ([docs/31](../../../31-factory-quirks.md)).
- **State `0x60`** publishes Prec and Peps (see [IR 0 › 18kPV](operating-state.md#18kpv)), but neither
  Erec nor Eeps runs in it. Echg does.

### Conflicts

- **18kPV gates in states `0x00`-`0x03`:** the gate table lets Etogrid, Etouser and Eload run in any state above 100 W, but the emulated
  gate pass is recorded as moving only Etogrid there.

### Names and terminology

- Modbus PDF `Etogrid_day/_all` = HMI/12000XP manual `Eexport_day/_all`; Modbus PDF `Etouser_day/_all` = HMI/12000XP manual `Eimport_day/_all` (proven by shared RAM `c98a`/`c9be` and `c988`/`c9ba`). Downstream maps keyed on Modbus PDF names should carry the HMI label as an alias.
- The 12000XP manual words most counters as "power" ("Charge power in a day", "MPPT1 power generation"); they are energies in kWh.
- The 12000XP manual says the export counters "should be 0kWh since this is an off-grid inverter"; the firmware still accumulates and serves them.
- `Einv_all`/`Erec_all` appear in the 12000XP manual's Grid figure but are missing from its description list.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **18kPV (no test yet):** the counter gates and the 100 W floor are reproduced by `tools/emu18k_power.py gates` / `steps`, a probe rather than a test.
- **All counters (integrand slot, 0.1 kWh step, mode gates):** `test_energy_counter_integrands_and_mode_gates` in [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) (factory-only oracle, calls `sub_08036274` directly).
- **IR 30 / 44 / 45 (EPV3 day/all):** [`test_variant.c`](../../../../tests/test_variant.c) asserts these PV3 energy slots are gated off on the 12000XP.
- **Epv1 day/all (IR 28 / 40 / 41, T07):** the accumulator is driven and read back by [`test_energy.py`](../../../../tests/test_energy.py) / host [`test_energy.c`](../../../../tests/test_energy.c) ([`energy_contract.py`](../../../../tests/energy_contract.py)): IR 28 (Epv1_day) and IR 40/41 (Epv1_all, u32 split) accumulate per tick gated on a running state, and the **midnight daily reset** zeroes IR 28 while IR 40/41 persist (the shared rollover spec, docs/37).
- **All ten channels — publish mapping + 32-bit carry (T27):** host [`test_energy.c`](../../../../tests/test_energy.c) drives all `ENERGY_NCH = 10` channels and asserts each maps to its own daily register (IR 28+ch) and its own 32-bit L/H cumulative pair (IR 40+2·ch / 41+2·ch) with the high word carried past `0xFFFF`, distinct value per channel (a swapped index is caught), and that undriven channels stay 0 (no cross-channel leakage in the per-tick accumulation loop). This covers IR 29, 31-37 (daily) and IR 42-43, 46-59 (cumulative) beyond the Epv1 channel-0 arithmetic parity above. (IR 30/44/45 EPV3 are variant-gated, above.)

## History

- 2026-12, [user override](../provenance.md#user-overrides): IR 36 and IR 56-57 on the 12000XP and 6000XP went from very high to low.
- 2026-12: IR 31-36 and IR 46-57 on the 6000XP went from low to very high, by ARM-parity rule A.
- 18kPV, PV1, PV2, Einv, Erec and Eups: name and unit went from medium to very high, with the older manual revisions' figure and glossary.
- 18kPV, charge, discharge, export and import: the unit went from medium to very high, with the older revisions' Energy glossary.
- 2026-12, 18kPV PV3 (IR 30, 44/45): the unit was medium, and the owner had overridden the rating to high so that a downstream PV sum covers all
  three strings ([overrides](../provenance.md#user-overrides)). The LCD Menu Map glossary then gave the unit, and the rating is very high on evidence.
- The energy struct's address was quoted as `0x20009954`, which is the older image's.
