# IR 153-235 — input registers served beyond the Modbus PDF

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

The Modbus PDF's input table **ends at IR 152** (p.12), so it is silent on every register here. The IR 521-598 block is
in [`IR521_598-extended-block`](IR521_598-extended-block.md).

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 153 | Paccouple | all | AC-couple power | Power coming in from an AC-coupled PV inverter. Never negative. The name is ours. **12000XP:** The filtered inbound power of the Smart Load port. 0 unless AC couple is enabled and engaged (IR 77 bit 2). The rating waits for a test on a real unit. **18kPV:** The GEN port's power, unfiltered, while the AC couple setting is on. Under 135 W it reads 0. The rating waits for a test on a real unit. **6000XP:** The filtered inbound power of the Smart Load port. 0 unless AC couple is enabled and engaged (IR 77 bit 2). The rating waits for a test on a real unit. **XR 60:** The power flowing in at the generator port with AC couple on, above about 135 W. | firmware trace + HMI render (untraced) |
| IR 170 | Pload | all | Load power | Total load power. Never negative. **12000XP:** Not the house figure of the home screen, so don't publish it: the owner's decision. Peps plus the on-grid load, minus the AC-couple inflow. **18kPV:** Worked out for one of three cases: grid, AC couple or generator. Differs from the load power that the LCD shows. **6000XP:** Served as on the 12000XP. **XR 60:** The energy counter IR 171 adds it up in every state. | firmware trace + HMI label (untraced) |
| IR 171 | Eload_day | all | Load energy today | Energy used by the load today. The inverter's own sum of Pload. The name is ours. **18kPV:** Doesn't count while Pload is 100 W or less. **XR 60:** Counts in every state. **12000XP/6000XP:** Not served. | HMI trace |
| IR 172/173 | Eload_all | all | Load energy lifetime | Energy used by the load over the unit's life. The inverter's own sum of Pload. The name is ours. **12000XP/6000XP:** Not served. | HMI trace |
| IR 174 | StatusBits174 | 12000XP, 18kPV (unconfirmed), 6000XP (unconfirmed) | Internal status bits | Internal status bits of unknown meaning. The name is ours. **12000XP:** Bit 15 is set at boot. Bit 8 copies an internal flag. | firmware trace |
| IR 174 | DspSettingsFail | XR 60 | DSP settings failures | How often the ARM gave up after sending its settings to the DSP 8 times without a match. Known from the code only. The name is ours. | firmware trace |
| IR 175 | EpsRetryCountdown | all | EPS overload retry countdown | Seconds until the inverter tries again after an overload of the backup (EPS) output. The name is ours. **18kPV:** The LCD shows it on the alarm page while W028 is active. **XR 60:** Runs only while warning 28 is set. **12000XP/6000XP:** Not served. | firmware trace + LCD |
| IR 193 | VgridL1N | all | Grid L1-N voltage | Split-phase grid voltage, L1 to neutral. **18kPV/XR 60:** Not served. | HMI trace |
| IR 194 | VgridL2N | all | Grid L2-N voltage | Split-phase grid voltage, L2 to neutral. **18kPV/XR 60:** Not served. | HMI trace |
| IR 195 | GenVoltL1N | all | Generator L1 voltage | Generator voltage, L1 to neutral. Reads 0 under 10.0 V. **12000XP:** No screen shows it. **18kPV/XR 60:** Not served. | HMI trace |
| IR 196 | GenVoltL2N | all | Generator L2 voltage | Generator voltage, L2 to neutral. Reads 0 under 10.0 V. **12000XP:** No screen shows it. **18kPV/XR 60:** Not served. | HMI trace |
| IR 197-204 | PowerSlot | all | Internal power | Eight internal powers. Which ones isn't traced. The name is ours. **18kPV/XR 60:** Not served. | firmware trace |
| IR 210 | Word210 | all | Unknown word 210 | An internal word, changed on the way out in a way that isn't decoded. The name is ours. **XR 60:** Always 0: nothing was found that writes it. **18kPV:** Not served. | firmware trace |
| IR 211 | Peps_port | all | EPS port power | Power out of the backup (EPS) port, on-grid and off-grid. **18kPV/XR 60:** Not served. | firmware trace + HMI label (untraced) |
| IR 212 | Pgrid_side | all | Grid-side load power | Load on the grid side: the on-grid load without the smart load (Psmart) and the EPS port (Peps_port). Never negative. **18kPV/XR 60:** Not served. | firmware trace + HMI label (untraced) |
| IR 213 | Word213 | all | Unknown word 213 | An internal word of unknown meaning. The name is ours. **18kPV/XR 60:** Not served. | firmware trace |
| IR 232 | Psmart | all | Smart load power | Power out of the port that feeds the smart load. **12000XP:** Filtered. 0 unless Smart Load is engaged (IR 77 bit 4). Never more than the total port output. **6000XP:** Filtered. 0 unless Smart Load is engaged (IR 77 bit 4). Never more than the total port output. The rating waits for a test on a real unit. **XR 60:** The power flowing out of the generator port. It shows with Smart Load off too, so check IR 77 bit 4 first. **18kPV:** Not served. | HMI trace |
| IR 233 | Eaccouple_day | all | AC-couple energy today | Energy from the AC-coupled PV inverter today. The inverter's own sum of Paccouple. The name is ours. **12000XP:** The rating waits for a test on a real unit. **6000XP:** The rating waits for a test on a real unit. **XR 60:** Always 0 as far as found: this model doesn't count AC-coupled energy. **18kPV:** Not served. | firmware trace (placement only) |
| IR 234/235 | Eaccouple_all | all | AC-couple energy lifetime | Energy from the AC-coupled PV inverter over the unit's life. The inverter's own sum of Paccouple. The name is ours. **12000XP:** The rating waits for a test on a real unit. **6000XP:** The rating waits for a test on a real unit. **XR 60:** Always 0 as far as found: this model doesn't count AC-coupled energy. **18kPV:** Not served. | firmware trace (placement only) |

## Behavior

- **AC-couple power (IR 153) means the same on every model, but the port and gate differ:**

  | | 12000XP, 6000XP | 18kPV |
  |---|---|---|
  | port | Smart Load port | GEN port |
  | non-zero while | AC Couple is enabled **and engaged** (IR 77 bit 2) | the `AC couple` setting is on and the power is ≥ 135 W |
  | filter | low-pass | none |
  | in the load equation | **subtracted**: the inverter word already includes it | **added**: `Pinv` doesn't include it |

- **Load energy:** the 18kPV integrates its own (IR 171-173). The 12000XP and 6000XP serve 0 there, so a downstream
  figure has to be summed from other counters ([Load powers](#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived)).
- **IR 154-169** (not listed above) are served by the read handler from a RAM struct, before the getter is called
  (12000XP `0x2000cd5c` +0x44..+0x63, `0x0801f16a`; 6000XP `0x200068ac`). They read 0 on the emulated boot and in the
  real-unit capture, and no writer has been identified ([IR 400-1119](IR400_1119-event-history.md#where-the-data-comes-from)).
- **Other IR 170-235** not listed above read a constant 0 on the 12000XP.
- **The 18kPV has no fields of its own at IR 186-245.** Those addresses can echo holding registers
  ([details](#what-the-18kpv-serves-at-ir-153-499)).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 153 | Paccouple | W | 1 | 0 | no | high (user override, provisional) | yes (AC-couple block W, while IR 77 bit 2) |
| IR 170 | Pload | W | 1 | 0 | no | low (user override) | no |
| IR 171 | Eload_day | — | — | — | no | n/a (not served) | no |
| IR 172/173 | Eload_all | — | — | — | no | n/a (not served) | no |
| IR 174 | StatusBits174 | — | — | — | no | low | no |
| IR 175 | EpsRetryCountdown | — | — | — | no | n/a (not served) | no |
| IR 193 | VgridL1N | V | 0.1 | 1 | yes | high | no |
| IR 194 | VgridL2N | V | 0.1 | 1 | yes | high | no |
| IR 195 | GenVoltL1N | V | 0.1 | 1 | no | high | no |
| IR 196 | GenVoltL2N | V | 0.1 | 1 | no | high | no |
| IR 197-204 | PowerSlot | W | 1 | 0 | no | low | no |
| IR 210 | Word210 | — | — | — | no | low | no |
| IR 211 | Peps_port | W | 1 | 0 | no | medium | no |
| IR 212 | Pgrid_side | W | 1 | 0 | no | medium | no |
| IR 213 | Word213 | — | — | — | no | low | no |
| IR 232 | Psmart | W | 1 | 0 | yes | high | no |
| IR 233 | Eaccouple_day | kWh | 0.1 | 1 | no | high (user override, provisional) | no |
| IR 234/235 | Eaccouple_all | kWh | 0.1 | 1 | no | high (user override, provisional) | no |

### Where the data comes from

| reg | served from | shown as |
|---|---|---|
| IR 153 | u32 `0x2000d160` ÷ 10 | home-screen AC-couple block, `NNNNW`, no text label |
| IR 170 | u32 `0x2000d168` ÷ 10 | Data › LOAD row 4 `Pload:`, 1 W |
| IR 174 | u16 `0x2000d0e8` | — |
| IR 193, 194 | u16 `0x2000ce88`, `0x2000ce8a` raw (bank `+0x2c/+0x2e`) | Data › Grid p1 `VgridL1N:`, `VgridL2N:`, 0.1 V |
| IR 195, 196 | u16 `0x2000cea0`, `0x2000cea2` raw (bank `+0x44/+0x46`) | — |
| IR 197-204 | u32 `0x2000d124, d134, d130, d140, d12c, d13c, d128, d138` ÷ 10 | — |
| IR 210 | u16 `0x2000d178`, transform not decoded (probe `0x1234 → 0x4430`) | — |
| IR 211, 212 | u32 `0x2000d150`, `0x2000d158` ÷ 10 | Data › LOAD rows 2, 3 `Peps_port:`, `Pgrid_side:`, 1 W |
| IR 213 | u16 `0x2000c06e` raw | — |
| IR 232 | u32 `0x2000d164` ÷ 10 | Data › LOAD row 1 `Psmart:`, 1 W |
| IR 233 | u16 `0x2000c996` raw | — |
| IR 234-235 | u32 `0x2000c9d6` low/high word | — |

- **Power block `0x2000d104-0x2000d16f`** (u32, 0.1 W): the ARM's computed powers, the same struct as IR 7-11, 16-17, 24,
  26-27 and the UPS/Grid/LOAD tabs. The getter serves each slot **÷10 → 1 W** (probe `0x1234 → 0x01d2`); the LOAD-tab rows
  show the same slot ÷10 with format 22 (1 W). Writers use indexed stores (not resolved by `tools/ramxref.py`); the slot
  meanings come from the HMI labels where a row exists.
- **USART2 safety-CPU bank** (`0x2000ce5c`, [`docs/33`](../../33-usart2-telemetry-bank.md)): the tag-`0x0b` record
  (`sub_08025ab8` `0x080264fa-0x080265b8`) writes, in order, `+0x2c/+0x2e` (IR 193/194), `+0x30/+0x32` (IR 127/128 EPS
  L1N/L2N), `+0x3c/+0x3e`, `+0x38/+0x3a`, `+0x34/+0x36` (IR 544-549) and `+0x44/+0x46` (IR 195/196, the last pair of the
  split-phase record).
- **IR 153 and IR 232 split one signed measurement:** USART2 bank `+0x88` (BE s32, 0.1 W, the Smart Load port power; tag-3
  record, `sub_08025ab8` @`0x08025de8`; also served unprocessed ÷10 as IR 583). The inbound (negative) part becomes IR 153
  while AC Couple is active, and the outbound (positive) part becomes IR 232 while Smart Load is engaged. Details:
  [IR 153](#ir-153--ac-couple-power), [port controllers](#smart-load-port-controllers-vs-the-manual-dynamic-test).
- **IR 170, 211, 212:** [Load powers](#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived).
- **IR 233-235** integrate IR 153: the energy routine `sub_08036274` adds its slot `0x2000d160`, the same way it builds every
  other counter ([how the counters accumulate](IR028_059-energy-counters.md#how-the-counters-accumulate)).
- **IR 174** is `0x2000d0e4+4` (the struct IR 113 / IR 77 are served from): init `sub_080147ac` sets bit 15; `sub_0801ae14`
  copies `0x2000d890` bit 18 into bit 8.
- The reply builder `sub_0801ef68` hands any input address outside 5000-5126 to the getter; we saw no upper bound check for
  func `0x04` there (black-box untested).

### Why these ratings

Where the 12000XP HMI is the only source and the 12000XP manual is silent, the rating is **medium (HMI only)**: the
register-to-screen link is proven, but no document defines the label. Such rows aren't *traced* in the provenance.md sense.

| field | basis |
|---|---|
| IR 153 | **high by user override, provisional**, pending a real-unit test with an AC-coupled inverter ([overrides](provenance.md#user-overrides)). **Evidence alone: medium.** Firmware trace + HMI render, but the block has no text label, and no document names the value. The 12000XP manual describes the feature (p.43 §13.2; terminal "Smart Load/AC Coupling" p.30 Fig 10.5; port p.18 Fig 8.1, p.20; enabled on DisCharge p3, p.59 Fig 14.28, and in the Monitor Center, p.70 Fig 16.4), and the engage rules match it with [the exceptions listed](#smart-load-port-controllers-vs-the-manual-dynamic-test), but its home-screen figure (Fig 14.2, p.44) has no such area. High on evidence would need the manual to define an AC-couple power reading, or an HMI label |
| IR 170 | **low by user override: never publish on the 12000XP** ([overrides](provenance.md#user-overrides)). It is easily confused with the home-screen house figure. Downstream derives load power from the terms of this equation, which the energy counters also integrate, so power and energy agree. **Evidence alone: medium (HMI only).** The manual has no LOAD-tab definitions: its Data menu lists only Solar, Battery, Grid, UPS, Parallel and Other (pp.49-51). It describes both addends (Fig 14.2 areas 5 and 7) but never the sum |
| IR 171-173, 175 | **n/a:** constant 0 |
| IR 193, 194 | **high:** HMI + 12000XP manual p.50 (Fig 14.9), name and unit |
| IR 211, 212 | **medium (HMI only)** |
| IR 232 | **high:** the HMI's `Psmart:` row (1 W, same RAM) + the Lux SNA-US 12K manual p.41, whose specification table gives *smart load power* as a share of the total output and the Smart Load port's own output, both in W. The EG4 manual names no such power, so the [twin manual](provenance.md#luxpower-twin-manuals-owner-decision-2026-12) fills the gap. It names the quantity and unit, not a live reading, much as a spec table names HR 164 on the 6000XP. Sign, gating and cap were read back over Modbus and match the EG4 manual's Smart Load rules (p.43) |
| IR 233-235 | **high by user override, provisional**, pending a real-unit test ([overrides](provenance.md#user-overrides)). **Evidence alone: medium:** firmware trace only; no HMI row and no manual text |
| IR 197-204 | **low:** the ÷10 → 1 W transform is proven, the meaning unknown; no Data row reads these slots |
| IR 195, 196 | **high** by [ARM/DSP parity with the 6000XP](provenance.md#parity-from-the-6000xp) (owner decision, 2026-12): the same DSP routine, scale and frame field feed them on both models ([trace](#ir-195-and-196-on-the-12000xp)). No HMI row and no 12000XP manual text |
| IR 174, 210, 213 | **low:** meaning not established |

<a id="ir-195-and-196-on-the-12000xp"></a>

### IR 195 and 196 on the 12000XP: the 6000XP's generator legs

Both links of the chain match the 6000XP, whose LCD shows the two words as `Gen1 Voltage` and `Gen2 Voltage`:

| step | 12000XP (DSP `CEAA-xx09`, ARM `ceaa-07xx`) | 6000XP (DSP `CCAA-xxxx12`, ARM `ccaa-xx12xx`) |
|---|---|---|
| DSP measures | `FUN_0009c640`: legs `0xabe1`, `0xabe2`; generator voltage `0xabd1` | `FUN_003f091d`: legs `0x96dd`, `0x96de`; generator voltage `0x96cd` |
| DSP sends | tag 11 `+0x29`, `+0x2b`, BE16 (`FUN_00092110`) | same (`FUN_003eeab6`) |
| ARM stores | `0x2000cea0`, `0x2000cea2`, raw | `0x20006abc`, `0x20006abe`, raw |
| ARM serves | IR 195, 196, raw | same |

- **The DSP routine is the same, step for step:** square root of the averaged input (`FUN_0009c5f7` / `FUN_003f4556`, the same
  algorithm), times a calibration gain, shifted right by 10; under 100 counts (10.0 V) becomes 0; and all three read 0 without samples.
- **The third output pins the meaning on the 12000XP itself.** It goes out as tag 2 `+0x23`, which is IR 13 and **IR 121
  `GenVolt`**, very high on this model. So the legs are measured beside a proven generator voltage, not a grid or EPS one.
- **Limits:** static on the DSP side. No capture with a generator running has been compared, so a check that
  IR 195 + IR 196 ≈ IR 121 on a real unit is still worth having.

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 153 186` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 153 | Paccouple | W | 1 | 0 | no | high (user override, provisional) | yes (AC-couple block W, VP `5056`, beside icon VP `505A`; drawn only while AC couple is enabled) |
| IR 170 | Pload | W | 1 | 0 | no | high (user override) | no |
| IR 171 | Eload_day | kWh | 0.1 | 1 | yes | high | yes (`Consumption` Today, VP `5051`) |
| IR 172/173 | Eload_all | kWh | 0.1 | 1 | yes | high | yes (`Consumption` Total, VP `5052`) |
| IR 174 | StatusBits174 | — | — | — | no | low | no |
| IR 175 | EpsRetryCountdown | s | 1 | 0 | no | medium | no |
| IR 193 | VgridL1N | — | — | — | no | n/a (not served) | no |
| IR 194 | VgridL2N | — | — | — | no | n/a (not served) | no |
| IR 195 | GenVoltL1N | — | — | — | no | n/a (not served) | no |
| IR 196 | GenVoltL2N | — | — | — | no | n/a (not served) | no |
| IR 197-204 | PowerSlot | — | — | — | no | n/a (not served) | no |
| IR 210 | Word210 | — | — | — | no | n/a (not served) | no |
| IR 211 | Peps_port | — | — | — | no | n/a (not served) | no |
| IR 212 | Pgrid_side | — | — | — | no | n/a (not served) | no |
| IR 213 | Word213 | — | — | — | no | n/a (not served) | no |
| IR 232 | Psmart | — | — | — | no | n/a (not served) | no |
| IR 233 | Eaccouple_day | — | — | — | no | n/a (not served) | no |
| IR 234/235 | Eaccouple_all | — | — | — | no | n/a (not served) | no |

### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 153 | u32 `0x200098b8` ÷ 10 | `5056` (icon `505A`, arrow `50AA`) | home (p8) AC-couple block and Data › Grid (p14) `Pgen`; whole `W` on a real panel |
| IR 170 | u32 `0x2000985c` ÷ 10 | — | nothing ([comparison with the LCD's load figures](#does-ir-170-match-what-the-lcd-draws-emulated)) |
| IR 171 | u16 `0x200085a4` | `5051` | home `Consumption` `Today:`, `kWh`, 1 dp; also Data › Grid p14 |
| IR 172-173 | u32 `0x200085a0` | `5052`/`5053` | home `Consumption` `Total:`, `kWh`, 1 dp; also Data › Grid p14 |
| IR 174 | `0x200095b4` (flag `0x20009b2c`) | — | — |
| IR 175 | u16 `0x20009a4c` raw | `50B9` | alarm page (p49) `EPS overload clear in: N S`, only while W028 (IR 63 bit 12) is set |

- **IR 153 is the LCD's `Pgen`.** VP `5056` is the same RAM ÷ 10 (Data › Grid (p14) @634,223 and home (p8) @392,117, both u16
  4.1 `kW` in the config files). The shadow filler `sub_08033d4c` writes `0x200098b8` itself just before it fills the VP
  (`0x08034c90`-`0x08034ce4`):
  - with HR 179 bit 11 (`0x200089b7` bit 3, the LCD's `AC couple` checkbox) set, it copies the GEN-port power `0x20009858`
    (IR 123's RAM), else it writes 0;
  - a value below 1350 (135.0 W) is zeroed.

  Seeding `0x200098b8` alone never shows, because the filler overwrites it. Seeding the source `0x20009858` = 54321 with the
  gate set gives IR 153 = VP `5056` = 5432. With the gate clear, both read 0; at 1349 both read 0, and at 1350 both read 135.
  The value is never negative (a negative source is zeroed).
- **What it means:** AC-coupled PV enters through the GEN port (18kPV manual p.28, §7.6), so IR 153 is the AC-coupled power
  read at that port while AC couple is enabled.
- The split-phase grid voltages the 12000XP serves at IR 193/194 sit at **IR 140/141** here
  (see [`IR140_152`](IR140_152-AFCI.md#18kpv)).

### What the 18kPV serves at IR 153-499

**IR 153-185 are served from the bank. IR 186-245 echo HR 186-245, and IR 246-499 read 0.** The IR serializer writes IR 0-185
only, and the func-04 handler copies the requested window out of the buffer `0x20005d58`. The **HR** serializer
(`sub_0803ab14`) fills the same buffer with HR 0-245 on every holding-register read, and an IR read doesn't overwrite words
186-245. So after any HR read, IR 186-245 return HR 186-245 (most of them settings), until the next HR read refreshes them.
Before the first HR read they read 0. Words 246-499 are written by nothing and read 0. See
[docs/31 Q34](../../31-factory-quirks.md).

**Emulated:** HR 186's RAM (`0x20008998`) seeded with `0xBEEF`; IR 186 read 0 before the HR bank ran and `0xBEEF` after it, and
still after an IR 0-1 read (`tools/hist_inject.py 18kpv`).

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 153 | **high by user override, provisional** (owner decision, 2026-12), pending a real-unit reading against the dongle; undone if that disagrees ([overrides](provenance.md#user-overrides)). **Evidence alone: medium.** The name has one signal, the LCD (`Pgen` label and the AC-couple block); the 18kPV manual describes the feature (p.28) but shows no value, and its home figure (p.30) has no such number. The unit, 1 W, is on the panel itself ([screenshot](#the-ac-couple-block-on-the-18kpv-home-page-screenshot--lcd-files)). IR 123 agrees: IR 153 carries its number, and in generator mode the home page prints IR 123 in a field the [panel photo](provenance.md#18kpv-panel-photo) shows as whole `W` ([IR 121-126](IR121_126-generator.md#18kpv)) |
| IR 170 | **high by user override: publish it directly.** The 18kPV integrates it into IR 171-173, so power and energy agree. It differs from the LCD's IR 114 + IR 24 except while AC couple is enabled. **Evidence alone: low:** the equation is proven by emulation, but no LCD field shows it and no manual defines it |
| IR 171-173 | **high:** LCD home `Consumption`, label read off the [18kPV panel photo](provenance.md#18kpv-panel-photo) + 18kPV manual p.47 (the home screen's right side shows daily and accumulated load consumption) |
| IR 175 | **medium:** LCD only, proven by seeding. The 18kPV manual names the `Off-grid overload` alarm (W028) but no countdown |
| IR 174 | **low:** no LCD field |
| IR 193-235 | **n/a:** not served as these fields (previous section) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 153 | Paccouple | W | 1 | 0 | yes | high (user override, provisional) | yes (area 8 (grid/generator), page 10, only while IR 77 bit 2 is set; LCD traced) |
| IR 170 | Pload | W | 1 | 0 | no | low | no |
| IR 171 | Eload_day | — | — | — | no | n/a (not served) | no |
| IR 172/173 | Eload_all | — | — | — | no | n/a (not served) | no |
| IR 174 | StatusBits174 | — | — | — | no | low | no |
| IR 175 | EpsRetryCountdown | — | — | — | no | n/a (not served) | no |
| IR 193 | VgridL1N | V | 0.1 | 1 | yes | high | yes (area 8 (grid/generator), page 1; LCD traced) |
| IR 194 | VgridL2N | V | 0.1 | 1 | yes | high | yes (area 8 (grid/generator), page 2; LCD traced) |
| IR 195 | GenVoltL1N | V | 0.1 | 1 | yes | high | yes (area 8 (grid/generator), page 4; Gen1 V; LCD traced) |
| IR 196 | GenVoltL2N | V | 0.1 | 1 | yes | high | yes (area 8 (grid/generator), page 5; Gen2 V; LCD traced) |
| IR 197-204 | PowerSlot | W | 1 | 0 | no | low | no |
| IR 210 | Word210 | — | — | — | no | low | no |
| IR 211 | Peps_port | W | 1 | 0 | no | medium | no |
| IR 212 | Pgrid_side | W | 1 | 0 | no | medium | no |
| IR 213 | Word213 | — | — | — | no | low | no |
| IR 232 | Psmart | W | 1 | 0 | no | high (user override, provisional) | no |
| IR 233 | Eaccouple_day | kWh | 0.1 | 1 | no | high (user override, provisional) | no |
| IR 234/235 | Eaccouple_all | kWh | 0.1 | 1 | no | high (user override, provisional) | no |

### Where the data comes from (6000XP)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| IR 153 | Paccouple | u32 `0x20006bb0` ÷ 10 | silent |
| IR 170 | Pload (LOAD) | u32 `0x20006bb8` ÷ 10 | the 6000XP manual's area 7 load consumption (p.38) is not tied to a register; on the 12000XP that figure is unserved |
| IR 174 | — | u16 `0x20006b3c` raw | silent |
| IR 193 | VgridL1N | u16 `0x20006aa4` raw | p.38 LCD area 8 (grid/generator cycle) `Grid1 Voltage` (Grid1 = L1) |
| IR 194 | VgridL2N | u16 `0x20006aa6` raw | p.38 LCD area 8 (grid/generator cycle) `Grid2 Voltage` (Grid2 = L2) |
| IR 195 | GenVoltL1N | u16 `0x20006abc` raw | p.38 LCD area 8 `Gen1 Voltage` (LCD trace below) |
| IR 196 | GenVoltL2N | u16 `0x20006abe` raw | p.38 LCD area 8 `Gen2 Voltage` (LCD trace below) |
| IR 197-204 | — | `0x20006b74`…`0x20006b90` (8 addresses) (all registers live) | silent |
| IR 210 | — | u16 `0x20006bc8` (probe `0x1234` → `0x4430`) | silent |
| IR 211 | Peps_port | u32 `0x20006ba0` ÷ 10 | silent |
| IR 212 | Pgrid_side | u32 `0x20006ba8` ÷ 10 | silent |
| IR 213 | — | u16 `0x20005f4a` raw | silent |
| IR 232 | Psmart | u32 `0x20006bb4` ÷ 10 | silent |
| IR 233 | Eaccouple_day | u16 `0x200064e6` raw | silent |
| IR 234-235 | Eaccouple_all (L/H pair, u32) | `0x20006526` (all registers live) | silent |

IR 171-173 and 175 read a constant 0 (no RAM read). The LCD truncates the area 8 voltages to whole volts; the register holds 0.1 V.

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| IR 153 | Paccouple | area 8 (grid/generator) page 10, present only while [IR 77 bit 2](IR077-ACInputType.md#trace-evidence-6000xp) is set; holding `0x20006bb0` at 5670/12340 shows 0.56/1.23 (= register in kW, truncated) (`tools/seg6k.py accouple`) |
| IR 193 | VgridL1N | area 8 (grid/generator) page 1 of 9; seeding `0x20006aa4` with 456/5678/271 shows 45/567/27 (= register × 0.1) |
| IR 194 | VgridL2N | area 8 (grid/generator) page 2 of 9; seeding `0x20006aa6` with 456/5678/271 shows 45/567/27 (= register × 0.1) |
| IR 195 | GenVoltL1N | area 8 (grid/generator) page 4 of 9; seeding `0x20006abc` with 456/5678/271 shows 45/567/27 (= register × 0.1) = Gen1 V |
| IR 196 | GenVoltL2N | area 8 (grid/generator) page 5 of 9; seeding `0x20006abe` with 456/5678/271 shows 45/567/27 (= register × 0.1) = Gen2 V |

### Why these ratings (6000XP)

*Rule A* is the [ARM-parity lift rule](provenance.md#6000xp-lift-rules-owner-decision-2026-12): the same DSP frames through both images.

| field | basis |
|---|---|
| IR 153, 233, 234-235 | **high by user override, provisional** (owner decision, 2026-12): published as on the 12000XP, pending a real-unit test with an AC-coupled inverter ([overrides](provenance.md#user-overrides)). **Evidence alone: low.** The two ARMs agree in 70/70 runs only once the DSPs' opposite signs are modelled, which rule A doesn't cover ([trace](#the-6000xp-reads-the-smart-load-port-power-with-the-opposite-sign)). Since then, IR 153 is LCD traced: the panel shows it in kW on a page that exists only while AC couple is engaged, which supports the meaning and the 1 W unit. The rating stays with the override; the DSP's sign is still static evidence |
| IR 170 | **low.** Same served value as the 12000XP in 70/70 power runs, non-zero in 27 (`tools/parity6k.py power`), so it uses the 12000XP's equation; rule A lifts nothing, because the 12000XP's own rating is low by override. The LCD's area 7 load figure is `0x20006ba4`, the unserved Grid-tab `Pload` (`tools/seg6k.py`), not IR 170 ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#43-the-dsp-version-byte-picks-the-6000xps-grid-power-source-2026-12)) |
| IR 193, 194 | **high:** LCD trace + 6000XP manual p.38 (`Grid1` = L1, `Grid2` = L2). The Modbus PDF's input table ends at IR 152, so it is silent |
| IR 195, 196 | **high:** LCD trace + 6000XP manual p.38, where the cycle order (Grid1 V, Grid2 V, Grid Hz, Gen1 V, Gen2 V, Gen Hz, …) makes these pages `Gen1 Voltage` and `Gen2 Voltage`. The Modbus PDF's input table ends at IR 152, so it is silent |
| IR 211 | **medium** by rule A, kind 3: same value as the 12000XP in 70/70 runs, non-zero in 37 (`tools/parity6k.py power`; [docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)) |
| IR 212 | **medium** by rule A, kind 3: same value in 70/70 runs, non-zero in 14, and in 70/70 with `--settings export`, each image given its own DSP's tag-0 version byte ([docs/56 §4.3](../../56-6000xp-dsp-ingest-vs-12000xp.md#43-the-dsp-version-byte-picks-the-6000xps-grid-power-source-2026-12)) |
| IR 174, 197-204, 210, 213 | **low:** served, but the 6000XP manual is silent and no LCD field shows them |
| IR 232 | **high by user override, provisional** (owner decision, 2026-12), pending a real-unit test with a smart load running ([overrides](provenance.md#user-overrides)). **Evidence alone: low:** the 6000XP manual names no smart load power and no LCD field shows it. Its ARM does compute the 12000XP's `Psmart` ([trace](#ir-232-on-the-6000xp)), but only once the DSPs' opposite signs are modelled, which no rule A kind covers. The same gap as IR 153 |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 153 | Paccouple | W | 1 | 0 | no | medium | no |
| IR 170 | Pload | W | 1 | 0 | no | low name, medium unit | no |
| IR 171 | Eload_day | kWh | 0.1 | 1 | no | low name, medium unit | no |
| IR 172/173 | Eload_all | kWh | 0.1 | 1 | no | low name, medium unit | no |
| IR 174 | DspSettingsFail | — | — | — | no | low | no |
| IR 175 | EpsRetryCountdown | s | 1 | 0 | no | low | no |
| IR 193 | VgridL1N | — | — | — | no | n/a (not served) | no |
| IR 194 | VgridL2N | — | — | — | no | n/a (not served) | no |
| IR 195 | GenVoltL1N | — | — | — | no | n/a (not served) | no |
| IR 196 | GenVoltL2N | — | — | — | no | n/a (not served) | no |
| IR 197-204 | PowerSlot | — | — | — | no | n/a (not served) | no |
| IR 210 | Word210 | — | — | — | no | low | no |
| IR 211 | Peps_port | — | — | — | no | n/a (not served) | no |
| IR 212 | Pgrid_side | — | — | — | no | n/a (not served) | no |
| IR 213 | Word213 | — | — | — | no | n/a (not served) | no |
| IR 232 | Psmart | W | 1 | 0 | no | medium | no |
| IR 233 | Eaccouple_day | kWh | 0.1 | 1 | no | low | no |
| IR 234/235 | Eaccouple_all | kWh | 0.1 | 1 | no | low | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 153 | `0x2000e8b0` u32 ÷ 10 |
| IR 170 | `0x2000e828` u32 ÷ 10 |
| IR 171 | `0x2000d228` u16 |
| IR 172-173 | `0x2000d224` u32 |
| IR 174 | `0x2000eb9f` u8, `0x2000e57c` u16 |
| IR 175 | `0x2000ea70` u16 |
| IR 193 | constant 0 |
| IR 194 | constant 0 |
| IR 195 | constant 0 |
| IR 196 | constant 0 |
| IR 197-204 | constant 0 |
| IR 210 | `0x2000ea48` u16 |
| IR 211 | constant 0 |
| IR 212 | constant 0 |
| IR 213 | constant 0 |
| IR 232 | (`0x2000e820` + `0x2000e824`) ÷ 10 |
| IR 233 | `0x2000e4d6` u16 |
| IR 234-235 | `0x2000e4d8` u16; `0x2000e4da` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 153 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): power flowing **in** at the generator port, only with AC couple on (HR 179 bit 11) and above about 135 W. IR 123 shows the same power |
| IR 170 | **low name, medium unit:** the name comes from our work on other models, and no XR 60 document gives it. Its 0.1 W word adds up in the energy counter IR 171, in every state |
| IR 171, IR 172-173 | **low name, medium unit:** the name comes from our work on other models, and no XR 60 document gives it. Black-box: it counts 0.1 kWh from IR 170's word, in every state |
| IR 174 | **low:** firmware only (📖): counts how often the ARM gave up after sending its settings to the DSP 8 times without a match. In a debug view (`0x2000eb9f` = 1) it shows something else |
| IR 175 | **low:** firmware only: the DSP counts it down after an off-grid overload, and only while warning 28 is set (📖). No document names it |
| IR 193, IR 194, IR 195, IR 196, IR 197-204 | **n/a (not served):** the register answers a constant and reads no RAM |
| IR 210 | **low:** always 0: nothing in the image writes its word (📖) |
| IR 211, IR 212, IR 213 | **n/a (not served):** the register answers a constant and reads no RAM |
| IR 232 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): power flowing **out** of the generator port. It shows with smart load off as well, so check IR 77 bit 4 before calling it smart load |
| IR 233, IR 234-235 | **low:** always 0 as far as found: neither the energy counters nor any DSP record moves it, and nothing in the image was found to write it (📖). AC-coupled energy is not counted here |

## Evidence

### Labels by source

The Modbus PDF is silent on every register here, so no row cites it.

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 153 Paccouple | 12000XP HMI | no text label: home-screen AC-couple block (PV + string-inverter icon, `NNNNW`) | whole watts, drawn only while AC couple is engaged |
|  | 6000XP LCD | no text label: area 8 (grid/generator) page 10 | kW, two decimals; the page exists only while AC couple is engaged |
|  | 12000XP manual p.43 | `AC COUPLING` (§13.2) | an existing grid-tied PV system feeds the Smart Load port, up to 62.5 A; no power reading named |
|  | 18kPV LCD | `Pgen` Data › Grid (p14); home AC-couple block VP `5056` (p8) | same RAM; whole `W` on the AC-couple screenshot |
|  | 18kPV manual p.28 | `AC COUPLING INSTALLATION CONNECTION` (§7.6) | AC-coupled PV comes in on the GEN port once `AC couple` is enabled; no power reading named |
|  | Monitor Center Overview p.12 | `pACoupling(W)` (Chart glossary) | total power taken from the AC-coupled system |
|  | Monitor Center Overview p.10 | `AC Couple/Generator` (Input & Output Power chart) | one chart line for AC-couple or generator power |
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
| IR 174 | others | — | silent |
| IR 175 | 18kPV LCD | `EPS overload clear in:` … `S` alarm page (p49) top bar, VP `50B9` | shown only while W028 is set |
|  | 18kPV manual p.72 | `Off-grid overload` (alarm table) | overload on the LOAD terminal; no countdown |
|  | 18kPV LCD Menu Map p.9, p.16 | `Offgrid overload` | as the manual; no countdown |
| IR 193 VgridL1N | 12000XP HMI | `VgridL1N:` Data › Grid p1 | 0.1 V |
|  | 12000XP manual p.50 | `VgridL1N` (Grid tab, Fig 14.9) | split-phase L1-N voltage |
|  | 18kPV LCD Menu Map p.7, p.14 | `VgridL1N` | grid L1-N RMS voltage (an 18kPV LCD row; the 18kPV serves it at IR 140, not IR 193) |
|  | 6000XP LCD | area 8 (grid/generator) page 1 of 9 | register × 0.1, whole volts |
|  | 6000XP manual p.38 | `Grid1 Voltage` (LCD area 8 cycle) | grid leg 1 voltage |
| IR 194 VgridL2N | 12000XP HMI | `VgridL2N:` Data › Grid p1 | 0.1 V |
|  | 12000XP manual p.50 | `VgridL2N` (Grid tab, Fig 14.9) | split-phase L2-N voltage |
|  | 18kPV LCD Menu Map p.7, p.14 | `VgridL2N` | grid L2-N RMS voltage (an 18kPV LCD row; served at IR 141 there) |
|  | 6000XP LCD | area 8 (grid/generator) page 2 of 9 | register × 0.1, whole volts |
|  | 6000XP manual p.38 | `Grid2 Voltage` (LCD area 8 cycle) | grid leg 2 voltage |
| IR 195 GenVoltL1N | 6000XP LCD | area 8 (grid/generator) page 4 of 9 | register × 0.1, whole volts |
|  | 6000XP manual p.38 | `Gen1 Voltage` (LCD area 8 cycle) | generator leg 1 voltage |
| IR 196 GenVoltL2N | 6000XP LCD | area 8 (grid/generator) page 5 of 9 | register × 0.1, whole volts |
|  | 6000XP manual p.38 | `Gen2 Voltage` (LCD area 8 cycle) | generator leg 2 voltage |
| IR 197-204, 210, 213 | others | — | silent |
| IR 211 Peps_port | 12000XP HMI | `Peps_port:` Data › LOAD row 2 | 1 W |
|  | others | — | silent |
| IR 212 Pgrid_side | 12000XP HMI | `Pgrid_side:` Data › LOAD row 3 | 1 W |
|  | others | — | silent |
| IR 232 Psmart | 12000XP HMI | `Psmart:` Data › LOAD row 1 | 1 W |
|  | 12000XP manual p.43 | `SMART LOAD` (§13.1) | when the Smart Load port switches on and off; no power reading named |
|  | Lux SNA-US 12K manual p.41 (12000XP) | `smart load power`, `Max. Smart load Port Output` (specification table) | the rated output covers load and smart load power together; the port alone can put out 6000 W L-N, 12000 W L-L |
|  | others | — | silent (the Monitor Center covers the Smart Load settings, not its power) |
| IR 233 Eaccouple_day | Monitor Center Overview p.10 | `AC couple/Generator` (Energy Overview) | AC-couple or generator energy, per day/month/year |
|  | others | — | silent (no HMI row, no manual text) |
| IR 234-235 Eaccouple_all | Monitor Center Overview p.10 | `AC couple/Generator` (Energy Overview, Total) | as IR 233, totals per year |
|  | others | — | silent |

| field | our description vs the Monitor Center |
|---|---|
| IR 153 Paccouple | agrees (meaning); adds: the per-model port, gating and 135 W floor. The p.10 chart line also covers the generator, which is IR 123, not IR 153 |
| IR 170 Pload (LOAD) | — (not cited: the Chart glossary's `pLoad(W)` isn't tied to this register) |
| IR 171 *Eload_day* | agrees; adds: it integrates IR 170, and the 100 W floor. Whether the Monitor Center reads this register or computes its own figure is not traced |
| IR 172-173 *Eload_all* | agrees; adds: as IR 171 |
| IR 233 Eaccouple_day | narrows: the Monitor Center lumps AC couple with the generator; this register is the AC-couple part only (generator energy is IR 124-126) |
| IR 234-235 Eaccouple_all | narrows: as IR 233 |

The Monitor Center is silent on: IR 174, IR 175, IR 193 VgridL1N, IR 194 VgridL2N, IR 195 GenVoltL1N, IR 196 GenVoltL2N, IR 197-204, IR 210, IR 211 Peps_port, IR 212 Pgrid_side, IR 213, IR 232 Psmart.

### Names and terminology

- **Two different `Pload` rows on the 12000XP.** Data › Grid `Pload` (`0x2000d154`, 0.1 W) has **no
  input register**: it is the on-grid load, and the home-screen house figure (Fig 14.2
  area 7). Data › LOAD `Pload` (`0x2000d168`) is **IR 170** = Peps + Grid-tab `Pload`,
  the total load. Downstream maps should name IR 170 "Load power" (total) and not reuse
  the Grid-tab definition; the on-grid load alone is IR 170 − IR 24.
- **IR 153 naming.** Other ESPHome projects, and later 18kPV Modbus PDF revisions, label IR 153 `Pac_couple` (AC-couple
  power), which matches what we traced. *Paccouple* is ours, in the style of its peers (`Pinv`, `Psmart`), with
  *Eaccouple_day/all* for IR 233-235. On the 12000XP, "AC couple" means an AC-coupled PV inverter on the **Smart Load
  port**. It is not a grid-side CT reading.
- **IR 153 vs IR 232 vs IR 583.** All three come from one signed reading (bank `+0x88`): IR 583 is the unfiltered signed
  value, IR 232 the filtered outbound part, and IR 153 the filtered inbound part. The firmware does not report both
  directions at once, because the two features are mutually exclusive (12000XP manual p.43).
- **Signedness** of the 1 W power slots is untested (only positive seeds rendered). IR 153 is the exception: it is unsigned
  by construction (inbound magnitude only).

### IR 153 — AC-couple power

12000XP.

**Writer chain (static, ceaa-07xx; the dynamic checks are under [Trace evidence](#trace-evidence-12000xp)):**

1. **Source:** USART2 bank `0x2000ce5c+0x88` (`0x2000cee4`), a BE s32 from the
   safety CPU's tag-3 record (`sub_08025ab8`, store @`0x08025dec`). This is the
   Smart Load port's power in 0.1 W: positive means power flowing out to a smart
   load, negative means power flowing in from an AC-coupled inverter.
2. **AC-couple gate, [IR 77](IR077-ACInputType.md) bit 2** (`0x2000d0e6` bit 2, set in `sub_0801a678` at
   `0x0801a86a-0x0801a89c`). It is set only when HR 179 bit 11 **ACCoupleEn**
   (`0x2000c85c+0x23` bit 11) **and** `0x2000d9c8` bit 6 are both set. Bit 6 means
   "AC couple engaged". The AC-couple controller `sub_08035724` sets it only while
   ACCoupleEn is on, in one of two cases:
   - the SOC/voltage hysteresis has latched *on* and the state (IR 0) is `0x40`
     Battery off-grid. The hysteresis follows HR 120 DischgCtrlType: in volt mode
     it uses battery voltage against HR 222/223 (`0x2000dbc5`); in SOC mode it
     uses the BMS SOC against HR 220/221 (`0x2000dbc6`).
   - HR 21 bit 15 (FeedInGridEn) is set and IR 0 is one of `0x04`, `0x10`, `0x11`
     or `0x19`.
3. **Filter:** `sub_08018d44` (`0x08018da0-0x08018e16`). When the gate is set and
   bank `+0x88` is negative, `0x2000d9b0` (float) is updated as
   `0.95·prev + 0.05·(−bank+0x88)`, a first-order low-pass. If the gate is clear or
   the value is ≥ 0, it is forced to 0.
4. **Slot:** `sub_0801a1f0` @`0x0801a3e8` stores `(u32)d9b0` into `0x2000d160`
   (`0x2000d0e4+0x7c`). Negatives clamp to 0, so the slot is always a magnitude
   ≥ 0. The IR getter serves it **÷10 → 1 W**.
5. **Status flag:** right after that, `sub_0801a678` @`0x0801a8d2` sets **IR 77 bit 1**
   when bit 2 is set and the slot is non-zero.

The Smart Load direction mirrors this one. `0x2000d9b4` → `0x2000d164` (**IR 232
Psmart**) is the filtered *positive* part of the same `+0x88`, gated by
`0x2000d9c8` bit 5 (Smart Load engaged, set by `sub_08035590`). It is then
**capped** at the filtered total output power, bank `+0x64` (`d99c`, also served
raw as IR 527), at `0x08019712-0x08019724`. `Peps_port` (IR 211, `d9a0`) is the
filtered difference, total output − Psmart. IR 77 bit 4 = HR 179 bit 13
SmartLoadEn ∧ `d9c8` bit 5, and bit 3 = bit 4 ∧ Psmart ≠ 0. The AC-couple float `d9b0` also feeds the per-state power-balance arithmetic
in `sub_08018d44` (for states `0x40`, `0x04`, `0x88`).

**Where the HMI shows it.** No Data tab row shows it: `hmi_data_trace.py` lists no
row whose source is `0x2000d160`, and a read-watch over every Data tab and page saw
no Data filler read it. The **home screen** does draw it, but only while IR 77 bit 2
is set:

- `sub_0800bb04` (gated on `d0e6` bit 2) draws an extra **AC-couple block**: a
  PV-panel-plus-string-inverter icon with the slot's value printed in whole watts
  and a down arrow toward the inverter. The arrow animates when the slot is
  ≥ 501 (50.1 W). `sub_0800b1c8` moves the PV block aside to make room for it.
  There is **no text label**, only the icon and the `NNNNW` value.
- `sub_0800b51c` @`0x0800b704`: AC-couple power ≥ 50.1 W picks the same
  inverter ↔ grid arrow frames as **Prec** (IR 17, power into the inverter from AC).

The 12000XP manual's home-screen figure (Fig 14.2, 12000XP manual p.44) and its working-mode screens
(Table 14.2, 12000XP manual pp.46-47) show the normal layout only; they never show this block.

**Why a 12000XP usually reads IR 153 = 0.** All of these must hold before it reads
non-zero:

- AC Couple Enable is on (HR 179 b11).
- The controller has engaged it (SOC/volt at or below the HR 220-223 start
  threshold while in Battery off-grid, or the FeedInGridEn case above).
- Power is actually flowing *into* the Smart Load port (bank `+0x88` < 0).

If any of these fails, the firmware writes 0. Nothing is mis-detected. To see the
block on the factory HMI, the gate (IR 77 bit 2) must be set; a non-zero slot is
not enough.

### Smart Load port controllers vs the manual (dynamic test)

12000XP. *("The manual" in this section is the 12000XP manual.)*

*Method:* factory image, Modbus over the reachable
register port (`ModbusDsp`). All settings go in as Modbus writes. The "physics"
is re-seeded at the top of each control pass (`sub_080359b8`), since no USART2
stream runs in the harness:

| input | where |
|---|---|
| battery voltage | bank `+0x0a`, 0.01 V |
| mode byte | bank `+0` (IR 0) |
| PV power | `+0x94`/`+0x98`, 0.1 W |
| port power | `+0x88` |
| total output | `+0x64` |
| record-fresh bits | `0x2000da3c` |
| BMS SOC | `0x2000d7b0`, with online bit `0x2000d7c3` b0 |

IR 77 / 153 / 232 / 583 / 597 were read back over Modbus. Two harness gaps had to be worked around:

- Internal-flash programming (the settings save after an HR write) spins on
  `FLASH_SR` BSY, so that register is modelled as "done".
- Long runs can hit the docs/28 return-into-RAM crash (an exception taken inside
  a Thumb IT block). The tests skip with that message when it happens. The factory-only tests
  `test_ac_couple_controller_and_ir153` and `test_smart_load_controller_and_ir232`
  pin the core of it.

**AC Couple (`sub_08035724` → `d9c8` b6 → IR 77 b2), with HR 179 b11 set:**

- **Voltage vs SOC follows HR 120 DischgCtrlType** (bits 4-5).
  - Use Volt (0): battery voltage, truncated to 0.1 V, is compared with HR 222 / 223.
    It latches on at **≤ start** (start 50.0 V: on at 50.09 V, off-state kept at
    50.10 V) and off at **≥ end** (on at 53.99 V, off at 54.00 V). This needs the
    tag-1 record fresh (`da3c` bit 2); with it stale the latch stays off.
  - Use SOC (1): the BMS SOC is compared with HR 220 / 221. It is on at
    **≤ start** (50 % on, 51 % off) and off at **≥ end** (89 % on, 90 % off). If
    the BMS is offline the latch is cleared.
- **State gate.** A latched start only engages in **Battery off-grid** (`0x40`).
  It stays off in `0x00`, `0x04`, `0x08`, `0x0c`, `0x10`, `0x14`, `0x80`, `0x88`
  and `0xc0`.
- **Second engage path.** **HR 21 b15 (Export to Grid)** engages the port in
  `0x04`, `0x10`, `0x11` and `0x19` whatever the SOC (95 % tested). It does not
  engage in `0x0c`, `0x14` or `0x40`.
- **No engage delay on the ARM.** The flag and IR 77 b2 follow on the next
  control pass. There is no counter on the path; three passes always sufficed.
  The engaged state leaves the ARM as `0x2000d810` b2, which is IR 597 b2 (set by
  `sub_0801ae14` when `d9c8` b5 or b6 is set). That byte is sent as byte
  `+0x13` of the DSP config push `sub_080273b4`. Read back: IR 597 is `0x07`
  while engaged and `0x03` when not. If the 12000XP manual's ~5-minute delay exists, it
  is downstream (DSP or safety CPU); it is not on the ARM.
- **IR 153 over Modbus:**

  | bank `+0x88` | after | IR 153 | IR 583 | IR 77 |
  |---|---|---|---|---|
  | −55550 | 220 passes | 5554 (≈ 5555 W) | `0xEA4D` = −5555 (signed s32 ÷10) | `0x26` |
  | −12345 | — | 1234 (÷10, truncated) | — | — |
  | +55550 (outbound) | — | 0 | — | `0x24` |
  | −12345, controller disengaged (55.0 V) | — | 0 | — | `0x20` |

  The filter ramps from 0: 277 at pass 3, 4014 at 27, 5127 at 52, 5436 at 77.
  IR 232 stays 0 throughout.

**Smart Load (`sub_08035590` → `d9c8` b5 → IR 77 b4), with HR 179 b13 set:**

- **Use Volt.** It latches on at **≥ start** (HR 213 54.0 V: 53.99 V off, 54.00 V
  on) and off at **< end** (HR 214 48.0 V: 48.00 V still on, 47.99 V off).
- **Use SOC.** It is on at ≥ HR 215 (89 % off, 90 % on) and off at < HR 216
  (60 % on, 59 % off). If the BMS is offline it is off.
- **PV gate**, evaluated every pass while latched: engaged only if
  ⌊(Ppv1 + Ppv2) / 100 W⌋ > HR 217. With start 0.5 kW: 600 W on, 599 W / 500 W /
  0 W off, and back on at 1000 W. **Off-grid states bypass the PV gate:** `0x40`
  and `0x80` stay engaged at 0 W PV; `0x04`, `0x14` and `0xc0` do not.
- **HR 179 b15 Grid Always On** engages the port in `0x04`, `0x10`, `0x11` and
  `0x19` with the latch off; not in `0x14` or `0x40`.
- **IR 232 over Modbus:**

  | bank `+0x88` | total out (`+0x64`) | IR 232 | IR 77 |
  |---|---|---|---|
  | +12345 | 3000 W | 1234 | `0x38` (bit 3 set) |
  | +55550 | 3000 W | 2999 | — |
  | +55550 | 2000 W | 2000 (the cap) | — |
  | −12345 (inbound) | — | 0 | `0x30` |

  When PV drops to 0 W on-grid it disengages: IR 77 `0x20`, IR 232 0. IR 153
  stays 0 throughout.

**Both enables.** A Modbus write of HR 179 with b11 and b13 together is
**refused** (validator `0x08021658`: `(v & 0x2800) == 0x2800` → exception 3), and
the register is unchanged. Single-bit writes are accepted. If both are forced in
RAM, each controller runs independently. In the AC conditions the AC side
engaged (IR 77 `0x26`, IR 153 1174 after 60 passes); with outbound power, IR 153
was 0. Only the Modbus path was tested; the HMI checkbox editor was not.

**Against the 12000XP manual (§13, 12000XP manual pp.43-44; settings p.58 Fig 14.25, p.59 Fig 14.28):**

| 12000XP manual | firmware | verdict |
|---|---|---|
| AC coupling engages when SOC/voltage gets **below** the start value | engages at **≤** start, and voltage is compared after truncation to 0.1 V | boundary detail |
| AC coupling stops once the battery is charged to the limit | the latch clears at ≥ end | matches |
| about 5 min before AC coupling turns on | no delay on the ARM side | not reproduced (downstream if it exists) |
| (not stated) | AC coupling only engages in Battery off-grid, or on-grid with Export to Grid on | gates the 12000XP manual does not describe |
| Smart Load on when PV **exceeds** Start PV power **and** SOC/voltage reaches start | latched on at ≥ start; PV must exceed start in 0.1 kW steps | matches |
| Smart Load off at end SOC/voltage | off only **below** end (at end it stays on) | boundary detail |
| Smart Load off when PV drops below Start PV power | matches on-grid | in off-grid `0x40`/`0x80` the PV gate is skipped |
| Smart Load and AC coupled input are exclusive (warning) | enforced on the Modbus write path (exception 3) | matches; the HMI editor was not tested |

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
| `+0x7c` grid power | Ptouser, grid import (IR 27) | nothing seen. Ptogrid (IR 26, slot `0x2000d11c`, which IR 36/56-57 integrate) stayed 0 in every case here, as the 12000XP manual expects ("should be 0 … off-grid inverter", p.50 Fig 14.9); its writer is the power calculation's export branch, gated on the feed-in settings ([IR 26-27](IR026_027-Ptogrid_Ptouser.md#export-writer-and-its-gate)), which these probes left off |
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
- The counters only add up in certain modes, which differ per term ([how the counters accumulate](IR028_059-energy-counters.md#how-the-counters-accumulate)), so the sum can drift from the live load in modes like `0x19`.
- Each counter steps in 0.1 kWh.

The matching load power is `Peps + max(0, Pinv − Prec + Ptouser − Ptogrid − Paccouple)`.

**Probe method.**
- **One word at a time:** each bank word in `+0x64…+0x98` was set to 1000 W alone, with the others 0, on-grid and off-grid. 250 control passes each.
- **Signed values and pairs:** tested on top of that, in the cases in the table above.
- **Read-back:** every IR value was read over the dongle Modbus path, not from RAM.
- **Unexplained:** in mode `0x20` (AC charge), inverter −3000 W with grid +4000 W gave 0 on every load register, IR 17 and IR 27 included. Not explained.

### Trace evidence (12000XP)

- **Modbus end:** `tools/reg_ram_trace.py ir 0 236`: IR 153 `0x2000d160/4`, 170
  `d168/4`, 197 `d124/4`, 198 `d134/4`, 199 `d130/4`, 200 `d140/4`, 201 `d12c/4`,
  202 `d13c/4`, 203 `d128/4`, 204 `d138/4`, 211 `d150/4`, 212 `d158/4`, 232 `d164/4`
  (all probe `0x1234 → 0x01d2`, ÷10); 174 `d0e8/2`, 193 `ce88/2`, 194 `ce8a/2`, 195
  `cea0/2`, 196 `cea2/2`, 213 `c06e/2`, 233 `c996/2` (raw); 234/235 `c9d6/4` low/high
  word; 210 `d178/2` (probe `→ 0x4430`). Every other IR 154-235: `reads=[]` from the getter, but IR 154-169 are served by the read handler itself ([Behavior](#behavior)).
- **HMI end:** LOAD filler `sub_0800e470` reads `0x2000d164/d150/d158/d168` (rows
  Psmart, Peps_port, Pgrid_side, Pload; fmt 22, ÷10); Grid filler `sub_0800e1e0`
  reads `0x2000ce88/ce8a` raw (VgridL1N/L2N; fmt 0). Home-screen AC-couple block
  `sub_0800bb04` (gated `ldrh [d0e4+2]; ubfx #2,#1`) prints `[d0e4+0x7c]` through
  `sub_08005f48` + `W`, and animates the arrow at `≥ 0x1f5`; `sub_0800b51c`
  `0x0800b704` tests `[+0x3c]` (Prec) or `[+0x7c]` `≥ 0x1f5` for the shared arrow.
- **IR 153 writer (dynamic, 07 image):** a write-watch on `0x2000d104-0x2000d16f`
  after the cached boot shows every power-block slot written by `sub_0801a1f0`
  (IR 153's `d160` @`0x0801a3f0`, 182 passes in 20 M instructions). A read-watch while
  walking all Data tabs/pages with the slot seeded saw `d160` read only by
  `sub_0801a678` @`0x0801a8de` (the IR 77 bit 1 flag) and the overview
  `sub_0800b51c` @`0x0800b70a`; no Data filler read it.
- **IR 153 gate + source render (07 image; seeds re-applied at `0x0801a86a`, i.e.
  before the gate is computed, so the firmware derives `d160` itself):**
  - bank `+0x88 = −55550`, `c880 = 0x08` (HR 179 b11), `d9c8 = 0x40`, `d9b0 = 55550.0f`:
    the firmware computes `d160 = 55550` and IR 77 (`d0e6`) `= 0x26` (bits 1, 2, 5).
    The home screen shows the AC-couple block reading `5555W` with the Prec-direction
    arrow.
  - The same with `d9b0` starting from 0: the filter ramps up (`d160 = 54533` after
    ~12 M instructions); the block reads `5169W` mid-ramp.
  - `c880 = 0` (AC Couple off): `d160 = 0`, `d0e6 = 0x20`, normal home screen.
  - `d9c8 = 0` (not engaged): `d160 = 0`, `d0e6 = 0x20`.
  - bank `+0x88 = +55550` (outbound): `d160 = 0`, `d0e6 = 0x24` (gate set, power 0).
  - Seeding `d160 = 55550` directly at `sub_0800b51c` entry, without the gate, gives
    the same arrow frames as seeding `d120` (Prec), unlike idle or `d114` (Pinv);
    no number is printed.
- **Manual (12000XP, printed pages):** §13 Smart Port pp.43-44 (Smart Load and AC
  Couple are mutually exclusive on the one port; the inverter must be in standby to
  change the setting; about 5 min before AC coupling engages; up to 62.5 A
  AC-coupled input alongside 24 kW of MPPT PV; an off-grid unit does not export the
  coupled PV to the grid). Wiring: p.30 Fig 10.5 terminal A "Smart Load/AC
  Coupling". LCD settings: DisCharge p3/3 p.59 Fig 14.28. Monitor Center: p.70
  Fig 16.4. Display: Fig 14.2 p.44, no AC-couple area.
- **Render check (07 image):** LOAD tab with the RAM re-seeded at filler entry
  (`d164=11110, d150=22220, d158=33330, d168=44440`) → `Psmart: 1111W`,
  `Peps_port: 2222W`, `Pgrid_side: 3333W`, `Pload: 4444W`. Grid tab with
  `ce88=1201, ce8a=1199` → `VgridL1N: 120.1V`, `VgridL2N: 119.9V`. Register values
  for the same seeds follow from the getter transforms (÷10 / raw); not read back
  over the dongle in the same run.

### The AC-couple block on the 18kPV home page (screenshot + LCD files)

A screenshot of a physical 18kPV's home page with AC couple running (the [second panel photo](provenance.md#18kpv-ac-couple-screenshot),
`LCD Version: 14`, off-grid) shows the block: a PV-panel-over-string-inverter icon in a dashed box, top middle,
with `1407W` beside it and an animated arrow running down to the inverter. Matched against the V18 page-8 config
(`dgus.py vars --page 8`; the photo scales about 1.24 px per LCD px):

| on the screenshot | VP | LCD config | fed by |
|---|---|---|---|
| the icon | `505A` @308,91 | value 0 → icon 250 (an empty slot: nothing drawn), 1 → **icon 382**, which is this icon in the `48_` library | the AC-couple setting, `0x200089b7` bit 3 (HR 179 bit 11) only; `0x200098e0`, which the filler also reads, doesn't change it |
| `1407W` | `5056` @392,117 | u16 4.1 `kW` in our files, but **whole `W` on the panel** | IR 153 (`0x200098b8` ÷ 10) |
| the arrow under the icon | `50AA` @337,181 | animation | `0x200098e1` bit 1 = IR 77 bit 1 |

So the block is drawn **only once AC couple is enabled in settings**, and its number is IR 153. Seeding the source
`0x20009858` = 14070 with the setting on gives VP `5056` = 1407, the screenshot's figure; with the setting off the
icon and number are both blank (`505A` = 0, `5056` = 0), as on the [first panel photo](provenance.md#18kpv-panel-photo).

What it settles, and what it doesn't:
- **Unit: proven on the panel itself.** The `Pgen` field renders whole watts with no decimal (`1407W`), not the
  config's `kW` 1 dp. The figures add up as watts: the off-grid unit takes 1407 W in on the GEN port and shows
  381 W of UPS load and 1066 W into the battery, 1447 W in all, about 3 % apart (the fields are sampled at
  different moments). So IR 153 is 1 W on the LCD's own rendering, no longer by way of IR 123.
- **Name: still one signal.** The icon says what the field is (AC-coupled solar), and the 18kPV manual describes
  AC-coupled solar entering on the GEN port once the `AC couple` setting is enabled (p.28, §7.6; the same in
  v2.4.2, v2.1 and v1.3.0). But no revision names or pictures a power reading for it, the same gap that keeps
  the 12000XP's IR 153 at medium. The screenshot is LCD evidence, not a reading against the dongle, so it isn't a
  second rating signal ([confidence scale](provenance.md#confidence-scale)). On evidence alone IR 153 is **medium** on the 18kPV.

### Load power on the 18kPV (IR 170, IR 114) — static trace

Read from the disassembly of `FAAB-1Bxx_20240528_App`; the comparison with the LCD is [emulated](#does-ir-170-match-what-the-lcd-draws-emulated). All terms are 0.1 W
in RAM and served ÷10 as 1 W (IR 114 probe `0x1234` → `0x01d2`, like IR 16).

**IR 170** (`0x2000985c`, written by `sub_08020b8e` at `0x080219f4`-`0x08021ac0`, clamped at 0,
not filtered):

| condition | IR 170 = |
|---|---|
| AC input is a generator: byte `0x20009b25` ≠ 0 (IR 77's low byte, see [IR 77](IR077-ACInputType.md#18kpv)) | `Pgen − Prec + Peps` |
| else HR 179 bit 11 AC couple enabled (settings byte `0x200089b7` bit 3) | `IR 114 + Peps` |
| else | `Pinv − Prec + Ptouser − Ptogrid + Peps` |

The terms:
- `Pinv`, `Prec` and `Peps` are the raw safety-CPU words `0x20009830`, `0x20009834` and `0x20009840`, big-endian s32 from the receive buffer `0x2000952c` (`sub_08021b9c`). `sub_08011850` copies them into IR 16 / 17 / 24 in the common states, but serves 0 or a substitute (`0x200097f4`/`0x200097f8`) in some others.
- `Ptouser` / `Ptogrid` are the served IR 27 / IR 26 RAM.
- `Pgen` is `0x20009858`, the GEN-port power that [IR 123](IR121_126-generator.md#18kpv) serves.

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
- **The 18kPV counts load and GEN-port energy itself**. IR 171-173 integrate IR 170 ([trace](#load-energy-on-the-18kpv-ir-171-173)). IR 124-126 integrate Pgen on generator input or while AC coupling is engaged ([IR 121-126](IR121_126-generator.md#18kpv)). The 18kPV's energy routine and its mode gates are traced in [IR 28-59](IR028_059-energy-counters.md#how-the-18kpv-counters-accumulate-static-trace--emulated).

### Does IR 170 match what the LCD draws? (emulated)

**No LCD field shows IR 170** (`trace18k.py`: no VP reads `0x2000985c`). The home page draws the load as
two figures:
- the **house icon's power, VP `504D` = IR 114** (written by the same filler, `0x08034bb4`, ÷10, byte-swapped);
- the **UPS block's power, VP `505F` = IR 24** (served Peps, see [IR 20-25](IR020_025-EPS-output.md#18kpv)).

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
  the raw word: Pinv in `04`/`08`/`0C`/`80`/`88`, Prec in `20`/`28`/`60` (see [IR 0 › 18kPV](IR000-State.md#18kpv)).
  They disagree in battery on-grid (`10`/`14`), where IR 16 is a substitute, and wherever IR 16/17 are
  zeroed but the raw word isn't.
- **On generator input they differ by design.** The LCD counts the inverter's output plus the
  generator. IR 170 counts the generator minus the rectifier, plus EPS. Which one matches the house
  isn't settled by any document.
- **IR 170 is the figure the 18kPV integrates into IR 171-173**, so a downstream Pload that has to agree
  with the inverter's own Consumption energy should use IR 170 (or the ESPHome `Pload_calc` that
  reproduces it). A Pload that has to agree with the LCD's power figures is IR 114 + IR 24.
- **Rating:** IR 114 is 18kPV-traced (high; [IR 68-139](IR068_139-reserved-gaps.md)). IR 170 on the
  18kPV is **high by user override** (owner decision, 2026-12; [provenance.md](provenance.md#user-overrides)):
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
  `Today:`/`Total:` pair. The [panel photo](provenance.md#18kpv-panel-photo) labels that block
  `Consumption` (`Today: 15.5kWh`, `Total: 285.4kWh`). The same VPs also sit on Data › Grid p14 (@334,391
  and @634,391).

So **on the 18kPV a downstream load energy doesn't have to be summed from other counters**: IR 171-173
are the inverter's own, and they follow IR 170's three branches, generator and AC couple included. Two
caveats: ticks with Pload ≤ 100 W aren't counted ([docs/31](../../31-factory-quirks.md)), and IR 170 is
clamped at 0, so the energy only ever counts up.

### IR 175: the EPS-overload recovery countdown

18kPV. Found by listing the RAM that the 18kPV's LCD code loads only behind a condition (a static sweep of
the telemetry filler `sub_08033d4c`, the settings filler `sub_08035600` and the helpers they and
`sub_08037400` call, compared with a cold emulated run). IR 175 is served raw from u16 `0x20009a4c`.
The helper `sub_080354cc` (called from `sub_08037400` @`0x08037912`, not from the cold filler run):

- if bit 4 of byte `0x2000961b` (= IR 63 bit 12, **W028 EPS overload**) is set and `0x20009a4c` ≠ 0,
  it writes that word, byte-swapped, to VP `50B9` and clears VP `50BA`;
- otherwise it writes `50B9` = 0 and `50BA` = 1.

Seeded and run directly: W028 clear, 30 → `50B9` 0, `50BA` 1; W028 set, 30 / 299 / 4660 →
`50B9` 30 / 299 / 4660, `50BA` 0; W028 set, 0 → `50B9` 0, `50BA` 1. IR 175 serves the same values.
VP `50B9` is the top bar of the alarm page (p49), u16 5.0 with unit `S`, after the painted text
`EPS overload clear in:`. VP `50BA` (icon 237) is drawn at the bar's left edge while there is nothing
to count (by the look of it a mask over the text; the icon wasn't checked). So IR 175 is the seconds
left before the inverter retries after an EPS overload. The home page (p8) has the same pair one VP
lower, `50B7`/`50B8` with unit `S`, filled by `sub_08035468` from `0x20009a06` while `0x20009b09` = 1
(a `Connect in: xxx S` countdown, per the LCD Menu Map's home image); no input register serves
`0x20009a06`.

**Rating: medium.** LCD only: the 18kPV manual lists the `Off-grid overload` alarm (W028) but no
countdown, and the Modbus PDF has no IR 175 row. On the 12000XP IR 175 reads 0.

### The 6000XP reads the Smart Load port power with the opposite sign

`tools/parity6k.py power|energy N --settings accouple` sets HR 179 bit 11 (ACCoupleEn) and the
controller's engaged flag bit 6 on both images (12000XP `0x2000d9c8`, 6000XP `0x200072cc`; the
AC-couple controller itself is not run), then pushes the same DSP frames. IR 77 bit 2 sets on both
(the classifiers' gates match instruction for instruction: 12k `0x0801a86a`, 6k `0x08013848`), but
without a sign correction IR 153, 233 and 234 **differ in every run**: wherever one image serves a non-zero AC-couple power,
the other serves 0.

The cause is in the power calculation's AC-couple filter. Both ARMs store the same frame field, DSP
tag 3 `+0x2b` BE32 (`tools/tag49_map.py`), in their bank: 12000XP `0x2000ce5c+0x88`, 6000XP
`0x20006a78+0x78`. Then:

| | 12000XP `sub_08018d44` | 6000XP `sub_08011dd8` |
|---|---|---|
| filter input | `bank+0x88` when **< 0**, negated (`0x08018db2`-`0x08018dc6`, × −1.0) | `bank+0x78` when **≥ 1**, as is (`0x08011e40`-`0x08011e4c`) |
| otherwise | float `0x2000d9b0` (the filter state) forced to 0 | float `0x200072b8` (the filter state) forced to 0 |

So the 12000XP counts power flowing **into** the port when the DSP sends a negative value, and the
6000XP when it sends a positive one.

**The two DSPs cancel this.** They fold this quantity into their output and grid powers with
opposite signs (the 12000XP DSP adds it where the 6000XP DSP subtracts it), so for one physical flow the
6000XP's value is the negative of the 12000XP's. With the field negated in the 6000XP's frame
(`--dsp-sign`), IR 153, 233, 234, 170 and the rest agree in 70/70 runs
([docs/56 §5](../../56-6000xp-dsp-ingest-vs-12000xp.md#tag-3-0x2b-the-two-dsps-use-opposite-signs-2026-12)).
That is static DSP evidence, and no rule A kind covers a sign flipped on both sides, so rule A lifts nothing. The
owner published the three rows at high (provisional) instead, as on the 12000XP.

<a id="ir-232-on-the-6000xp"></a>

### IR 232 on the 6000XP: the same calculation

The outbound half works like the inbound one above. Images: `ceaa-07xx` and `ccaa-xx12xx`.

| step | 12000XP | 6000XP |
|---|---|---|
| engage (thresholds, PV gate, HR 179 b15) | `sub_08035590` → `0x2000d9c8` bit 5 | `0x0801ae40` → `0x200072cc` bit 5, the same tests in the same order |
| filter, only while engaged | `bank+0x88` when **> 0** → float `0x2000d9b4` | `bank+0x78` when **< 0**, negated → float `0x200072bc` (`0x08011e9a`-`0x08011efc`) |
| served | `0x2000d164` ÷ 10 | `0x20006bb4` ÷ 10 |

- **Whole path from DSP frames** (`tools/parity6k.py power 70 --settings smartload --dsp-sign`, engaged flag forced):
  IR 232 and IR 77 agree in 70/70 runs, IR 232 non-zero in 17. IR 211 and 212, which subtract it, agree too.
- **With the engage controllers run for real** (`tools/parity6k.py port 300`, two seeds): random settings, battery, PV, mode and
  port power, many right at a threshold. IR 232 and IR 77 bits 3 and 4 agree in 600/600 steps (IR 232 non-zero in 104), and
  neither image breaks the rules documented [above](#smart-load-port-controllers-vs-the-manual-dynamic-test).
- **Control:** without the DSP sign, IR 232 and IR 77 bit 3 differ, so the result rests on the
  [static DSP finding](../../56-6000xp-dsp-ingest-vs-12000xp.md#tag-3-0x2b-the-two-dsps-use-opposite-signs-2026-12). Bit 4 doesn't use it.
- **Not covered:** the runs write PV power and battery values into each image's RAM, and no real unit with a smart load has been read.
- **`ccaa-xx15xx`** has the same engage and flag code and serves IR 232 from its matching slot (static).

### Older 12000XP firmware

The Smart Load *readings* are new in `07xx`; the *settings* aren't. `ceaa-06xx` has the engage controller (`0x0801ebc6`), but no
`Psmart:` label, and no read of the engaged bit like the ones `07xx` uses for IR 232 and IR 77 bit 4 was found (static, by code
pattern). IR 77 reads 0 there ([docs/54](../../54-luxpower-vs-eg4-firmware.md)), and the real-unit captures, from a unit whose HR 9 is
`0x0200`, read IR 77 = 0 and IR 232 = 0 in every poll. So before `07xx`, expect 0 whatever the port does. IR 232 itself couldn't be
probed on `06xx`: the emulated image didn't answer.

### Conflicts

- [`docs/33`](../../33-usart2-telemetry-bank.md) §2's "parsed but not mapped" list is stale for `+0x14, +0x16, +0x18, +0x26,
  +0x2a, +0x2c…+0x3e, +0x40/+0x42, +0x44/+0x46, +0x50/+0x52, +0x56/+0x58, +0x64…+0xa8, +0xb0, +0xc0` (its sweep stopped at
  IR 159). These are served at IR 193-196 and in IR 521-598.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 114 / 170 / 171-173 on the 18kPV (no test yet):** `tools/emu18k_power.py load` (IR 114 = VP `504D` vs IR 170) and `steps` (the Eload integral), probes rather than tests.
- **IR 153, IR 232 (and IR 77 b1-b4, IR 583):** [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py)
  `test_ac_couple_controller_and_ir153` (AC-couple threshold, state gate and
  readback, HR 179 b11|b13 refusal) and `test_smart_load_controller_and_ir232`
  (Smart Load threshold, PV gate, off-grid bypass, readback and total-output cap).
  Both are factory-only oracles; our firmware does not serve these registers yet.
  The 6000XP has no test, only a probe: `tools/parity6k.py port` (engage controllers, IR 232, IR 77 b3/b4, both images).
- **IR 170, 211, 212 (and IR 16/17/24/27, Grid-tab `Pload`):** `test_load_power_derivation`
  in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py)
  (factory-only oracle: signed bank words → each load value, on-grid and off-grid).
- **IR 233-235 (Eaccouple):** `test_energy_counter_integrands_and_mode_gates` in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) (IR 153's slot is the integrand; mode gates).
- No test yet for IR 174, 193-210, 213. (The whole-surface sweep
  `test_regsweep.py` stops at IR 159.)

## History

- **Corrected:** IR 153 was first listed as a "power slot, meaning not established", and IR 233-235 as a guessed "Esmart".
- 2026-12, **corrected:** IR 154-169 aren't constant on the 12000XP and 6000XP. The getter-only sweep missed them.
- 2026-12, **corrected:** IR 186-499 were said always to read 0 on the 18kPV. A cold emulated boot with no HR read showed that.
- **Corrected:** the 18kPV's `Pgen` was said to stay 0 in emulation; the run had seeded the wrong RAM.
- 2026-12, **corrected:** the 18kPV was said to have no GEN-port energy counter. IR 124-126 are that counter.
- 2026-12: IR 153's unit on the 18kPV was a conflict ([docs/31 Q16](../../31-factory-quirks.md)); settled at 1 W, first through IR 123 and then
  on the panel screenshot.
- 2026-12, 6000XP: IR 211 and 212 raised from low to medium by rule A. IR 153 and 233-235 first stayed low under rule A, until
  the DSP sign was found; then the owner override raised them.
- 2026-12, **corrected:** IR 193 and 194 on the 6000XP went from very high to high. The very high cited the Modbus PDF, which has
  no row for them.
- 2026-12: IR 195 and 196 got the names `GenVoltL1N` and `GenVoltL2N`. On the 12000XP they went from low to high by parity with the
  6000XP; on the 6000XP they are now marked traced, which had waited only for a name.
- 2026-12: IR 232 on the 12000XP raised from medium to high on the Lux SNA-US 12K manual's specification table. On the 6000XP its
  meaning is now traced; the evidence stays low, and the owner override raised it to high.
