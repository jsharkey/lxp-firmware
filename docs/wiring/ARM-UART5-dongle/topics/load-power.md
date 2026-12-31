# Load power and energy

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP IR 170, 211-212; 18kPV IR 170, 211-212; 6000XP IR 170, 211-212.

**Also on this subject:**

- [diagnostics](diagnostics.md): IR 114 Load power on the home page

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 170 | Pload | Load power | Total load power. Never negative. **12000XP:** Not the house figure of the home screen, so don't publish it: the owner's decision. Peps plus the on-grid load, minus the AC-couple inflow. **18kPV:** Worked out for one of three cases: grid, AC couple or generator. Differs from the load power that the LCD shows. 0.1 W on App 0x0A and 0x0D. On 0x0E-0x11 it wraps above 6553 W. From 0x21, in parallel, it is the group load divided by the number of units. **6000XP:** Served as on the 12000XP. **XR 60:** The energy counter IR 171 adds it up in every state. Reads 0 up to 100 W. | firmware trace + HMI label (untraced) |
| IR 171 | Eload_day | Load energy today | Energy used by the load today. The inverter's own sum of Pload. The name is ours. **18kPV:** Doesn't count while Pload is 100 W or less. **XR 60:** Counts in every state. Counts only above 100 W. **12000XP/6000XP:** Not served. | HMI trace |
| IR 172/173 | Eload_all | Load energy lifetime | Energy used by the load over the unit's life. The inverter's own sum of Pload. The name is ours. **XR 60:** Counts only above 100 W. **12000XP/6000XP:** Not served. | HMI trace |
| IR 211 | Peps_port | EPS port power | Power out of the backup (EPS) port, on-grid and off-grid. **18kPV/XR 60:** Not served. | firmware trace + HMI label (untraced) |
| IR 212 | Pgrid_side | Grid-side load power | Load on the grid side: the on-grid load without the smart load (Psmart) and the EPS port (Peps_port). Never negative. **18kPV/XR 60:** Not served. | firmware trace + HMI label (untraced) |

<!-- End of the generated part. -->

## Behavior

The Modbus PDF's input table **ends at IR 152** (p.12), so it is silent on every register here. The IR 521-598 block is
in [`diagnostics`](diagnostics.md).

- **Load energy:** the 18kPV integrates its own (IR 171-173). The 12000XP and 6000XP serve 0 there, so a downstream
  figure has to be summed from other counters ([Load powers](#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived)).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 170 | Pload | W | 1 | 0 | no | low (user override) | no |
| IR 171 | Eload_day | — | — | — | no | n/a (not served) | no |
| IR 172/173 | Eload_all | — | — | — | no | n/a (not served) | no |
| IR 211 | Peps_port | W | 1 | 0 | no | high | no |
| IR 212 | Pgrid_side | W | 1 | 0 | no | high | no |

<!-- End of the generated part. -->

> Firmware: `ceaa-07xx`.

### Where the data comes from

| reg | served from | shown as |
|---|---|---|
| IR 170 | u32 `0x2000d168` ÷ 10 | Data › LOAD row 4 `Pload:`, 1 W |
| IR 211, 212 | u32 `0x2000d150`, `0x2000d158` ÷ 10 | Data › LOAD rows 2, 3 `Peps_port:`, `Pgrid_side:`, 1 W |

- **Power block `0x2000d104-0x2000d16f`** (u32, 0.1 W): the ARM's computed powers, the same struct as IR 7-11, 16-17, 24,
  26-27 and the UPS/Grid/LOAD tabs. The getter serves each slot **÷10 → 1 W** (probe `0x1234 → 0x01d2`); the LOAD-tab rows
  show the same slot ÷10 with format 22 (1 W). Writers use indexed stores (not resolved by `tools/ramxref.py`); the slot
  meanings come from the HMI labels where a row exists.
- **IR 170, 211, 212:** [Load powers](#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived).

### Why these ratings

Where the 12000XP HMI is the only source and the 12000XP manual is silent, the rating is **medium (HMI only)**: the
register-to-screen link is proven, but no document defines the label. Such rows aren't *traced* in the provenance.md sense.

| field | basis |
|---|---|
| IR 170 | **low by user override: never publish on the 12000XP** ([overrides](../provenance.md#user-overrides)). It is easily confused with the home-screen house figure. Downstream derives load power from the terms of this equation, which the energy counters also integrate, so power and energy agree. **Evidence alone: medium (HMI only).** The manual has no LOAD-tab definitions: its Data menu lists only Solar, Battery, Grid, UPS, Parallel and Other (pp.49-51). It describes both addends (Fig 14.2 areas 5 and 7) but never the sum |
| IR 171-173, 175 | **n/a:** constant 0 |
| IR 211, 212 | **high** (Monitor Center live-data page `epsLoadPower`, `gridLoadPower`, in W, shown on this model from firmware 06; the HMI's `Peps_port:` and `Pgrid_side:` rows) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). The manual is silent. Both read 0 on the site for the unit we could see, so no value was compared |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 170 | Pload | W | 1 | 0 | no | high (user override) | no |
| IR 171 | Eload_day | kWh | 0.1 | 1 | yes | high | yes (`Consumption` Today, VP `5051`) |
| IR 172/173 | Eload_all | kWh | 0.1 | 1 | yes | high | yes (`Consumption` Total, VP `5052`) |
| IR 211 | Peps_port | — | — | — | no | n/a (not served) | no |
| IR 212 | Pgrid_side | — | — | — | no | n/a (not served) | no |

<!-- End of the generated part. -->

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 153 186` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 170 | u32 `0x2000985c` ÷ 10 | — | nothing ([comparison with the LCD's load figures](#does-ir-170-match-what-the-lcd-draws-emulated)) |
| IR 171 | u16 `0x200085a4` | `5051` | home `Consumption` `Today:`, `kWh`, 1 dp; also Data › Grid p14 |
| IR 172-173 | u32 `0x200085a0` | `5052`/`5053` | home `Consumption` `Total:`, `kWh`, 1 dp; also Data › Grid p14 |

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 170 | **high by user override: publish it directly.** The 18kPV integrates it into IR 171-173, so power and energy agree. It differs from the LCD's IR 114 + IR 24 except while AC couple is enabled. **Evidence alone: low:** the equation is proven by emulation, but no LCD field shows it and no manual defines it |
| IR 171-173 | **high:** LCD home `Consumption`, label read off the [18kPV panel photo](../provenance.md#18kpv-panel-photo) + 18kPV manual p.47 (the home screen's right side shows daily and accumulated load consumption) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 170 | Pload | W | 1 | 0 | no | low | no |
| IR 171 | Eload_day | — | — | — | no | n/a (not served) | no |
| IR 172/173 | Eload_all | — | — | — | no | n/a (not served) | no |
| IR 211 | Peps_port | W | 1 | 0 | no | high | no |
| IR 212 | Pgrid_side | W | 1 | 0 | no | high | no |

<!-- End of the generated part. -->

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

### Where the data comes from (6000XP)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| IR 170 | Pload (LOAD) | u32 `0x20006bb8` ÷ 10 | the 6000XP manual's area 7 load consumption (p.38) is not tied to a register; on the 12000XP that figure is unserved |
| IR 211 | Peps_port | u32 `0x20006ba0` ÷ 10 | silent |
| IR 212 | Pgrid_side | u32 `0x20006ba8` ÷ 10 | silent |

IR 171-173 and 175 read a constant 0 (no RAM read). The LCD truncates the area 8 voltages to whole volts; the register holds 0.1 V.

### Why these ratings (6000XP)

*Rule A* is the [ARM-parity lift rule](../provenance.md#6000xp-lift-rules-owner-decision-2026-12): the same DSP frames through both images.

| field | basis |
|---|---|
| IR 170 | **low.** Same served value as the 12000XP in 70/70 power runs, non-zero in 27 (`tools/parity6k.py power`), so it uses the 12000XP's equation; rule A lifts nothing, because the 12000XP's own rating is low by override. The LCD's area 7 load figure is `0x20006ba4`, the unserved Grid-tab `Pload` (`tools/seg6k.py`), not IR 170 ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#43-the-dsp-version-byte-picks-the-6000xps-grid-power-source-2026-12)) |
| IR 211 | **high** by rule A, kind 3: same value as the 12000XP, where the site's page makes it high, in 70/70 runs, non-zero in 37 (`tools/parity6k.py power`; [docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)) |
| IR 212 | **high** by rule A, kind 3: same value in 70/70 runs, non-zero in 14, and in 70/70 with `--settings export`, each image given its own DSP's tag-0 version byte ([docs/56 §4.3](../../../56-6000xp-dsp-ingest-vs-12000xp.md#43-the-dsp-version-byte-picks-the-6000xps-grid-power-source-2026-12)) |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 170 | Pload | W | 1 | 0 | no | low name, medium unit | no |
| IR 171 | Eload_day | kWh | 0.1 | 1 | no | low name, medium unit | no |
| IR 172/173 | Eload_all | kWh | 0.1 | 1 | no | low name, medium unit | no |
| IR 211 | Peps_port | — | — | — | no | n/a (not served) | no |
| IR 212 | Pgrid_side | — | — | — | no | n/a (not served) | no |

<!-- End of the generated part. -->

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 170 | `0x2000e828` u32 ÷ 10 |
| IR 171 | `0x2000d228` u16 |
| IR 172-173 | `0x2000d224` u32 |
| IR 211 | constant 0 |
| IR 212 | constant 0 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 170 | **low name, medium unit:** the Monitor Center heads it `pload170(W)`, but for a real XR 60 it was 0 while the site's own sum of the other powers gave 52 W of load ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), so which load it means stays open. Its 0.1 W word adds up in the energy counter IR 171, in every state |
| IR 171, IR 172-173 | **low name, medium unit:** the name comes from our work on other models, and no XR 60 document gives it. Black-box: it counts 0.1 kWh from IR 170's word, in every state |
| IR 211, IR 212, IR 213 | **n/a (not served):** the register answers a constant and reads no RAM |

## Evidence

### Labels by source

The Modbus PDF is silent on every register here, so no row cites it.

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 170 Pload (LOAD) | 12000XP HMI | `Pload:` Data › LOAD row 4 | 1 W |
|  | others | — | silent (the 12000XP manual's `Pload` is the Grid-tab row, a different value with no IR; no 18kPV or 6000XP screen shows IR 170) |
| IR 171 *Eload_day* | 18kPV LCD | `Consumption` `Today:` home (p8, VP `5051`; label from the panel photo); also on Data › Grid (p14) | kWh, 1 dp |
|  | 18kPV manual p.47 | home screen text | the right side shows daily and total load consumption |
|  | 18kPV LCD Menu Map p.7, p.14 | `Eload_day` (Grid page) | energy delivered to the inverter's load today |
|  | 18kPV manual v2.4.2 p.57 (Monitor Center chapter) | `Consumption` | the property's energy use today and since commissioning |
|  | Monitor Center Overview p.5, p.10 | `Consumption` (Monitor tab; Energy Overview) | the site's energy use today and since commissioning; per day/month/year in the Energy Overview |
| IR 172-173 *Eload_all* | 18kPV LCD | `Consumption` `Total:` home (p8, VP `5052`/`5053`); also on Data › Grid (p14) | kWh, 1 dp |
|  | 18kPV manual p.47 | home screen text | as IR 171 (accumulated) |
|  | 18kPV LCD Menu Map p.7, p.14 | `Eload_all` (Grid page) | energy delivered to the inverter's load over its lifetime |
|  | 18kPV manual v2.4.2 p.57 (Monitor Center chapter) | `Consumption` | as IR 171 (since commissioning) |
|  | Monitor Center Overview p.5, p.10 | `Consumption` | as IR 171 (since commissioning; Total view) |
| IR 211 Peps_port | 12000XP HMI | `Peps_port:` Data › LOAD row 2 | 1 W |
|  | Monitor Center live-data page | `epsLoadPower` | W |
|  | others | — | silent |
| IR 212 Pgrid_side | 12000XP HMI | `Pgrid_side:` Data › LOAD row 3 | 1 W |
|  | Monitor Center live-data page | `gridLoadPower` | W |
|  | others | — | silent |

| field | our description vs the Monitor Center |
|---|---|
| IR 170 Pload (LOAD) | — (not cited: the Chart glossary's `pLoad(W)` isn't tied to this register) |
| IR 171 *Eload_day* | agrees; adds: it integrates IR 170, and the 100 W floor. Whether the Monitor Center reads this register or computes its own figure is not traced |
| IR 172-173 *Eload_all* | agrees; adds: as IR 171 |

### Names and terminology

- **Two different `Pload` rows on the 12000XP.** Data › Grid `Pload` (`0x2000d154`, 0.1 W) has **no
  input register**: it is the on-grid load, and the home-screen house figure (Fig 14.2
  area 7). Data › LOAD `Pload` (`0x2000d168`) is **IR 170** = Peps + Grid-tab `Pload`,
  the total load. Downstream maps should name IR 170 "Load power" (total) and not reuse
  the Grid-tab definition; the on-grid load alone is IR 170 − IR 24.

### Load powers: how IR 170 / 211 / 212 and the Grid-tab Pload are derived

12000XP. The control pass `sub_0801a1f0` fills the power block at `0x2000d0e4` (all slots
0.1 W, served ÷10 as 1 W) from low-pass-filtered floats (0.95 × previous + 0.05 × new
per pass). Those floats are built from **signed** USART2 bank words
(`0x2000ce5c+off`, 0.1 W) sent by the safety CPU. We name the bank words by the
registers they feed; their physical meaning is inferred from that, not traced to
hardware:

| bank word | positive part feeds | negative part feeds |
|---|---|---|
| `+0x70` inverter AC power | Pinv (IR 16) | Prec (IR 17) |
| `+0x7c` grid power | Ptouser, grid import (IR 27) | nothing seen. Ptogrid (IR 26, slot `0x2000d11c`, which IR 36/56-57 integrate) stayed 0 in every case here, as the 12000XP manual expects ("should be 0 … off-grid inverter", p.50 Fig 14.9); its writer is the power calculation's export branch, gated on the feed-in settings ([IR 26-27](grid-power.md#export-writer-and-its-gate)), which these probes left off |
| `+0x64` EPS-port power | Peps_port (IR 211). **Off-grid** also Peps (IR 24) | — |

Derived values:

| value | RAM | IR | formula |
|---|---|---|---|
| **Grid-tab `Pload`** | `0x2000d154` (float `0x2000d988`) | **none** | max(0, `+0x70` + `+0x7c` − AC-couple inflow) — inverter output plus grid import, minus AC-coupled power coming in through the Smart Load port (the same filtered inflow as IR 153) |
| Peps | `0x2000d144` | IR 24 | EPS output; non-zero only off-grid in every emulator case (on-grid it read 0 even with `+0x64` set). Off-grid it followed `+0x64` when set, else `+0x70`; the exact rule is not pinned |
| **LOAD-tab `Pload`** | `0x2000d168` | **IR 170** | Peps + Grid-tab `Pload` (`0x0801a40c`: `[+0x60] + [+0x70]` → `[+0x84]`) |
| Peps_port | `0x2000d150` (float `0x2000d9a0`) | IR 211 | bank `+0x64` |
| Pgrid_side | `0x2000d158` | IR 212 | max(0, Grid-tab `Pload` − Psmart − Peps_port) (`0x0801a416..0x0801a436`) |

So **IR 170 is the total load in either mode**: on-grid it is the Grid-tab `Pload`
(Peps is 0), off-grid it is Peps (the Grid-tab `Pload` is 0). It equals the common
downstream formula Ptouser − Ptogrid + Pinv − Prec + Peps, except that the firmware
also subtracts AC-couple inflow, clamps at 0 and filters.

**Home screen (12000XP manual p.44, Fig 14.2 / Table 14.1).** Rendered with the bank
words re-seeded every control pass:

- **Area (5)** "UPS/EPS output … LOAD voltage, frequency, power" is **Peps (IR 24)**.
- **Area (7)** "Load consumption … in the On-grid Mode" (the house icon) is the
  **Grid-tab `Pload`**, which no register serves.

| case | inverter `+0x70` | grid `+0x7c` | EPS `+0x64` | area (5) | area (7) | IR 170 |
|---|---|---|---|---|---|---|
| on-grid (`0x10`) | 1234 W | 567 W | 0 | `0W` | `1800W` | 1800 |
| off-grid (`0x40`) | 1111 W | 0 | 2345 W | `2345W` | `0W` | 2345 |

**No load energy.** Nothing on the 12000XP accumulates load energy:

- IR 171/172 (`Eload_day` / `Eload_all`) read a constant 0 on the 12000XP. On the 18kPV they are live, see [Load energy on the 18kPV](#load-energy-on-the-18kpv-ir-171-173).
- The Data filler table has `Eload_day` / `Eload_all` entries (`0x20001bb0`, `0x20001bc0`) with no RAM source, and no page draws them. Data › Grid p2 shows exactly the rows of Fig 14.9 page 2: Eexport, Eimport, Einv and Erec, day and total.

A downstream load-energy figure has to be built by hand. Every term of the load
equation has its own firmware energy counter, so the cleanest form is

`Eload = Einv − Erec + Etouser − Etogrid + Eeps − Eaccouple`

using the `_day` set (IR 31, 32, 37, 36, 35, 233) or the `_all` set (IR 46/47, 48/49,
58/59, 56/57, 54/55, 234/235). The inverter builds those counters from its internal 0.1 W values (twice a second, by
the units), on its own clock. Two limits:

- The counters only add up in certain modes, which differ per term ([how the counters accumulate](energy.md#how-the-counters-accumulate)), so the sum can drift from the live load in modes like `0x19`.
- Each counter steps in 0.1 kWh.

The matching load power is `Peps + max(0, Pinv − Prec + Ptouser − Ptogrid − Paccouple)`.

**Probe method.**

- **One word at a time:** each bank word in `+0x64…+0x98` was set to 1000 W alone, with the others 0, on-grid and off-grid. 250 control passes each.
- **Signed values and pairs:** tested on top of that, in the cases in the table above.
- **Read-back:** every IR value was read over the dongle Modbus path, not from RAM.
- **Unexplained:** in mode `0x20` (AC charge), inverter −3000 W with grid +4000 W gave 0 on every load register, IR 17 and IR 27 included. Not explained.

### Trace evidence (12000XP)

- **HMI end:** LOAD filler `sub_0800e470` reads `0x2000d164/d150/d158/d168` (rows
  Psmart, Peps_port, Pgrid_side, Pload; fmt 22, ÷10); Grid filler `sub_0800e1e0`
  reads `0x2000ce88/ce8a` raw (VgridL1N/L2N; fmt 0). Home-screen AC-couple block
  `sub_0800bb04` (gated `ldrh [d0e4+2]; ubfx #2,#1`) prints `[d0e4+0x7c]` through
  `sub_08005f48` + `W`, and animates the arrow at `≥ 0x1f5`; `sub_0800b51c`
  `0x0800b704` tests `[+0x3c]` (Prec) or `[+0x7c]` `≥ 0x1f5` for the shared arrow.

### Load power on the 18kPV (IR 170, IR 114) — static trace

Read from the disassembly of `FAAB-1Bxx_20240528_App`; the comparison with the LCD is [emulated](#does-ir-170-match-what-the-lcd-draws-emulated). All terms are 0.1 W
in RAM and served ÷10 as 1 W (IR 114 probe `0x1234` → `0x01d2`, like IR 16).

**IR 170** (`0x2000985c`, written by `sub_08020b8e` at `0x080219f4`-`0x08021ac0`, clamped at 0,
not filtered):

| condition | IR 170 = |
|---|---|
| AC input is a generator: byte `0x20009b25` ≠ 0 (IR 77's low byte, see [IR 77](ac-couple-smart-load.md#18kpv)) | `Pgen − Prec + Peps` |
| else HR 179 bit 11 AC couple enabled (settings byte `0x200089b7` bit 3) | `IR 114 + Peps` |
| else | `Pinv − Prec + Ptouser − Ptogrid + Peps` |

The terms:

- `Pinv`, `Prec` and `Peps` are the raw safety-CPU words `0x20009830`, `0x20009834` and `0x20009840`, big-endian s32 from the receive buffer `0x2000952c` (`sub_08021b9c`). `sub_08011850` copies them into IR 16 / 17 / 24 in the common states, but serves 0 or a substitute (`0x200097f4`/`0x200097f8`) in some others.
- `Ptouser` / `Ptogrid` are the served IR 27 / IR 26 RAM.
- `Pgen` is `0x20009858`, the GEN-port power that [IR 123](generator.md#18kpv) serves.

**IR 114** (`0x200098c0`, written by the LCD shadow filler `sub_08033d4c` at
`0x08034af2`-`0x08034b98`, clamped at 0) is a second load figure without the EPS term:

| condition | IR 114 = |
|---|---|
| generator input (`0x20009b25` ≠ 0) | `Pinv − Prec + Pgen` |
| else AC coupling engaged (`0x200098dc` bit 6) and `0x20009aff` bits 6-7 clear | `Pinv − Prec + Ptouser − Ptogrid + Pgen` |
| else | `Pinv − Prec + Ptouser − Ptogrid` |

Here `Pinv`/`Prec` are the served IR 16/17 RAM. The filler then passes the value (÷10, byte-swapped) to its
VP shadow at `0x20007028+0x9a`, which is VP `504D`, the home page's house-icon load.

**Compared with the 12000XP** ([Load powers](#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived)):

- **No AC couple, grid input:** both models use the same equation, `Pinv − Prec + Ptouser − Ptogrid + Peps`.
- **AC couple has the opposite sign.** The 12000XP takes AC-coupled power in through the Smart Load port, and its inverter word already includes it, so it **subtracts** the inflow. The 18kPV takes it in through the GEN port, which `Pinv` doesn't include, so it **adds** `Pgen`.
- **On generator input** the 18kPV uses `Pgen` in place of `Pinv` and the grid terms.
- **The 18kPV counts load and GEN-port energy itself**. IR 171-173 integrate IR 170 ([trace](#load-energy-on-the-18kpv-ir-171-173)). IR 124-126 integrate Pgen on generator input or while AC coupling is engaged ([IR 121-126](generator.md#18kpv)). The 18kPV's energy routine and its mode gates are traced in [IR 28-59](energy.md#how-the-18kpv-counters-accumulate-static-trace--emulated).

### Does IR 170 match what the LCD draws? (emulated)

**No LCD field shows IR 170** (`trace18k.py`: no VP reads `0x2000985c`). The home page draws the load as
two figures:

- the **house icon's power, VP `504D` = IR 114** (written by the same filler, `0x08034bb4`, ÷10, byte-swapped);
- the **UPS block's power, VP `505F` = IR 24** (served Peps, see [IR 20-25](off-grid-output.md#18kpv)).

The LCD's own consumption total is therefore IR 114 + IR 24. The LCD's **Consumption energy**
(IR 171-173) integrates IR 170, not that sum.

Emulated (`python3 tools/emu18k_power.py load`): run the filler `sub_08033d4c`, then the IR 170 tail of `sub_08020b8e`
(`0x08021a54`-`0x08021ac0`). The raw safety-CPU words and the served IR 16/17/24 were seeded with different
values so that the two sources can be told apart:

| case | home load (VP `504D`) | IR 114 | IR 170 − Peps | agrees with the LCD? |
|---|---|---|---|---|
| grid input, AC couple off | `IR16 − IR17 + Ptouser − Ptogrid` | same | `Pinv_raw − Prec_raw + Ptouser − Ptogrid` | **same equation, different inputs**: raw words vs the mode-gated IR 16/17 |
| AC couple enabled, not engaged | as above | same | = IR 114 | **yes, exactly** |
| AC couple enabled and engaged, on-grid | as above + `Pgen` | same | = IR 114 | **yes, exactly** |
| AC couple engaged, off-grid (IR 0 bit 6/7) | without `Pgen` | same | = IR 114 | **yes, exactly** |
| generator input | `IR16 − IR17 + Pgen` | same | `Pgen − Prec_raw` | **no**: a different equation (inverter output vs EPS output) |

VP `504D` equalled IR 114 in every case, and IR 114 ≥ 0 is clamped like IR 170.

What this means for a downstream Pload:

- **IR 170 matches the LCD (IR 114 + IR 24) exactly only while the AC-couple setting is on.** With it off,
  the difference is just raw vs served Pinv/Prec. The two agree in the modes where `sub_08011850` serves
  the raw word: Pinv in `04`/`08`/`0C`/`80`/`88`, Prec in `20`/`28`/`60` (see [IR 0 › 18kPV](operating-state.md#18kpv)).
  They disagree in battery on-grid (`10`/`14`), where IR 16 is a substitute, and wherever IR 16/17 are
  zeroed but the raw word isn't.
- **On generator input they differ by design.** The LCD counts the inverter's output plus the
  generator. IR 170 counts the generator minus the rectifier, plus EPS. Which one matches the house
  isn't settled by any document.
- **IR 170 is the figure the 18kPV integrates into IR 171-173**, so a downstream Pload that has to agree
  with the inverter's own Consumption energy should use IR 170 (or the ESPHome `Pload_calc` that
  reproduces it). A Pload that has to agree with the LCD's power figures is IR 114 + IR 24.
- **Rating:** IR 114 is 18kPV-traced (high; [IR 68-139](diagnostics.md)). IR 170 on the
  18kPV is **high by user override** (owner decision, 2026-12; [provenance.md](../provenance.md#user-overrides)):
  downstream publishes it with IR 171-173, which integrate it. On the evidence alone it is low, because
  no LCD field shows it and no manual defines it. The override doesn't make it traced.

### What the 18kPV manual says about the GEN port (for the load equation)

These manual passages back the branch structure above. They are paraphrased, with page numbers from 18kPV manual v2.7.6 and v2.4.2:

- **Generator on the GEN port** (v2.7.6 p.27; v2.4.2 p.23): once the generator runs, the loads on the
  LOAD terminals run from it while it also charges the battery. It is the inverter's primary source,
  through a 90 A pass-through relay. If it is too small, the battery makes up the difference (Generator
  Boost also lets PV and battery top it up, v2.4.2 p.45). This matches the generator branch
  `Pgen − Prec + Peps`: the generator's power minus what is rectified into the battery, plus what the
  inverter adds.
- **AC couple on the GEN port** (v2.7.6 p.28; v2.4.2 p.24): the existing grid-tied inverter is wired
  to the GEN terminal. In v2.4.2's wording, with the grid up the GEN terminal is tied to the GRID
  terminal inside the inverter, so the AC-coupled power reaches the grid and the loads without passing
  through the inverter, which is why `Pinv` and the grid CT don't include it and IR 114 **adds** `Pgen`.
  With the grid down it is tied to the LOAD terminal, and the inverter becomes the reference for the
  micro-grid. IR 114 then drops the `Pgen` term (its condition requires IR 0 bits 6-7 clear),
  presumably because `Peps` is measured where the GEN power has already joined. That is inferred: no
  page says where Peps is measured.
- **Generator on the GRID port** (v2.7.6 p.28; v2.4.2 p.24): a purely off-grid site may put the AC-coupled
  inverter on the GEN port and the generator on the GRID port. The `Micro-grid` option (v2.7.6
  p.50; v2.4.2 p.80) is meant for exactly this, and it stops export through the GRID terminal. Then the
  generator's power shows up in the grid terms (`Ptouser`), and `Pgen` is the AC-coupled inverter. Which
  IR 170 branch the firmware takes in this wiring depends on `0x20009b25` (a bit of a received
  telemetry frame, `sub_08021b9c` `0x080224ce`), which wasn't traced to the Micro-grid setting.
- **The monitoring glossary** (v2.4.2 p.60) lists no generator or load energy. The app's "Consumption"
  (v2.4.2 p.57) is a whole-property figure, defined only in words.

### Load energy on the 18kPV (IR 171-173)

**IR 171 = Eload_day, IR 172/173 = Eload_all (L/H)**: the 18kPV's own integral of IR 170. The energy
routine `sub_0800e0e4` (`0x0800e39e`-`0x0800e424`) adds `0x2000985c` (IR 170's RAM) into the accumulator
`0x200084ec+0xb0`. Each 0.1 kWh step increments u16 `+0xb8` (IR 171) and u32 `+0xb4` (IR 172/173). It runs
in every IR 0 state, but only on ticks where IR 170 is above 100 W. Emulated: Pload 500 W steps it in states
`0x10` and `0x00`; 90 W doesn't.

- **Hop 1:** `trace18k.py ir 170 174`: IR 171 = u16 `0x200085a4`, IR 172/173 = u32 `0x200085a0`.
- **Hop 2 (same-RAM proof):** VP `5051` = IR 171; VP `5052`/`5053` = IR 173/172.
- **Hop 3:** home page p8 `5051` @647,359 (u16 5.1 `kWh`) and `5052` @647,396 (u32 9.1 `kWh`), the fourth
  `Today:`/`Total:` pair. The [panel photo](../provenance.md#18kpv-panel-photo) labels that block
  `Consumption` (`Today: 15.5kWh`, `Total: 285.4kWh`). The same VPs also sit on Data › Grid p14 (@334,391
  and @634,391).

So **on the 18kPV a downstream load energy doesn't have to be summed from other counters**: IR 171-173
are the inverter's own, and they follow IR 170's three branches, generator and AC couple included. Two
caveats: ticks with Pload ≤ 100 W aren't counted ([docs/31](../../../31-factory-quirks.md)), and IR 170 is
clamped at 0, so the energy only ever counts up.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **IR 170 on the 6000XP (factory):** [`test_6000xp_power_factory_only.py`](../../../../tests/test_6000xp_power_factory_only.py) (`make test-6000xp-power`) `test_load_on_grid_is_read`: 500 and 3000 W on grid.
- **IR 114 / 170 / 171-173 on the 18kPV (no test yet):** `tools/emu18k_power.py load` (IR 114 = VP `504D` vs IR 170) and `steps` (the Eload integral), probes rather than tests.
- **IR 170, 211, 212 (and IR 16/17/24/27, Grid-tab `Pload`):** `test_load_power_derivation`
  in [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py)
  (factory-only oracle: signed bank words → each load value, on-grid and off-grid).

## History

- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): IR 211 and 212 on the 12000XP and 6000XP went from medium to high.
