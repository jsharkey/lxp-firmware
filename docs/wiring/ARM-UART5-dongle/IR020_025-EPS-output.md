# IR 20-25 — EPS (off-grid) output

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 20 | VepsR | all | EPS output voltage | Measured output voltage of the backup (EPS, UPS) port, L1-L2. Not a setting. **12000XP:** On-grid it reads a volt or two under the grid voltage. **6000XP:** The LCD shows only the two legs (IR 127 and 128). | HMI trace |
| IR 21 | RunTrace_NextStatus | 12000XP, 6000XP | Run trace and next status | Two debug codes. No source lists the values. Bits 0-7: Next status; Bits 8-15: Run trace. | HMI trace |
| IR 21 | ExitReason1 | 18kPV, XR 60 | Exit reason 1 | A raw debug code. No source lists the values. **XR 60:** Four 4-bit codes, one for each of four on-grid states: why the unit last left it. 1 = stop ordered, 2 = fault, 3 = over-current or parallel stop, 7 or 8 = grid lost. | HMI trace |
| IR 22 | ExitReason2 | 12000XP, 18kPV, XR 60 | Exit reason 2 | A raw debug code. No source lists the values. **12000XP:** The upper 12 bits only. The low four hold a second status that nobody has explained. **XR 60:** Bits 4-7 are set on leaving on-grid running, bits 12-15 on leaving off-grid. | HMI trace |
| IR 22 | VepsT | 6000XP (unconfirmed) | EPS voltage T | The Modbus PDF's name. No model is known to serve it. **6000XP:** The low four bits are an access level that the LCD menu checks, so it isn't a plain voltage. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 23 | Feps | all | EPS output frequency | Frequency of the backup (EPS) output. **XR 60:** On grid it follows the AC input. Off grid it is the set frequency (HR 91), not a measurement. | HMI trace |
| IR 24 | Peps | all | EPS active power | Active power of the backup (EPS) output. One of the two terms of the total load (IR 170). **12000XP:** Off-grid only. On-grid, the EPS port's power is in IR 211. | HMI trace |
| IR 25 | Seps | all | EPS apparent power | Apparent power of the backup (EPS) output. **12000XP:** Off-grid only. | HMI trace |

`models` says where a row applies; a register with two meanings has two rows ([rules](provenance.md#registers-whose-meaning-differs)).

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 20-25 there are [the currents of smart ports 2-4](GB-IR001_025-voltages-currents.md).
- **IR 21 and IR 22 aren't EPS voltages on any of these models.** The Modbus PDF calls them the S and T phase voltages, but they
  carry debug and exit-reason codes. The per-leg EPS voltages are IR 127/128
  ([IR 127-138](IR127_138-EPS-split-phase.md)).
- **IR 21 and IR 22 differ per model:**

  | | 12000XP | 18kPV | 6000XP | XR 60 |
  |---|---|---|---|---|
  | IR 21 | `Run_Trace` (high byte), `NextStatus` (low byte) | `ExitReason1` | as the 12000XP | `ExitReason1`: one 4-bit code for each of four on-grid states |
  | IR 22 | `ExitReason2` upper 12 bits + an unexplained low nibble | `ExitReason2` | low nibble = access level, rest not traced | bits 4-7 = why it left on-grid, bits 12-15 = why it left off-grid |

- **IR 20 isn't zero on-grid.** It is the voltage at the load port, whatever feeds it. Don't use it to tell whether EPS is
  active: use IR 0, or on the 12000XP IR 21's `NextStatus` byte `0x40` ([details](#ir-20-on-grid)).
- **IR 24 and IR 25 read 0 on-grid on the 12000XP** and carry the load off-grid.
- **Units are the same on every model:** 0.1 V, 0.01 Hz, 1 W, 1 VA. Only the decimals shown on screen differ.
- The 18kPV LCD says "UPS" where the Modbus PDF says EPS.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 20 | VepsR | V | 0.1 | 1 | yes | very high | yes (area 5, EPS V) |
| IR 21 | RunTrace_NextStatus | — | 1 | 0 | yes | high | no |
| IR 22 | ExitReason2 | — | 1 | 0 | no | medium | no |
| IR 23 | Feps | Hz | 0.01 | 2 (HMI shows 1) | yes | very high | yes (area 5, EPS Hz) |
| IR 24 | Peps | W | 1 | 0 | yes | very high | yes (area 5, EPS W) |
| IR 25 | Seps | VA | 1 | 0 | yes | very high | no |

### Where the data comes from

| reg | served from | shown as |
|---|---|---|
| IR 20 | USART2 bank `BANK+0x22` (`0x2000ce7e`), raw | `Veps:` Data › UPS p1/2 row 1, 0.1 V, 1 dp (`240.1V`); overview area 5 middle line, whole V, **rounded** (`2406` → `241V`) |
| IR 21 | USART2 bank bytes `BANK+0xd8` (high, `0x2000cf34`) and `BANK+0xdb` (low, `0x2000cf37`) | `Run_Trace:` (high byte) and `NextStatus:` (low byte), Data › Other, plain integers |
| IR 22 | `0x2000bb6a & 0xfff0` \| (`0x2000bb6c & 0xf`) | upper 12 bits: `ExitReason2:` Data › Other; low nibble: nothing |
| IR 23 | USART2 bank `BANK+0x60` (`0x2000cebc`), raw, 0.01 Hz | `Feps:` Data › UPS p1, ÷10, 1 dp, truncated (`6002` → `60.0Hz`); overview area 5 bottom line, 0.1 Hz rounded (`5996` → `60.0Hz`) |
| IR 24 | u32 `0x2000d144` (0.1 W) ÷ 10, truncated | `Peps:` Data › UPS p1, 0.1 W, 1 dp (`12345` → `1234.5W`, register `1234`); overview area 5 top line, whole W rounded (`1235W`) |
| IR 25 | u16 `0x2000d16c` (1 VA), raw | `Seps:` Data › UPS p1, with a tenth that is always 0 (`1500` → `1500.0VA`) |

- **Voltage and frequency (IR 20, IR 23)** are measured and relayed over USART2 ([`docs/33`](../../33-usart2-telemetry-bank.md)).
- **Powers (IR 24, IR 25)** are ARM-computed, in the state struct `0x2000d0e4` (`+0x60` u32 Peps, `+0x88` u16 Seps).
- **IR 24 is the home screen's EPS block** (area 5, 12000XP manual p.44 Fig 14.2). It is non-zero only off-grid: in every
  emulator case it read 0 on-grid (modes `0x04`/`0x10`) even with EPS-port power present, which goes to IR 211 instead.
  Off-grid it followed the EPS-port bank word (`+0x64`) when set, else the inverter word (`+0x70`); that rule is not pinned.
- **IR 24 is one of the two addends of IR 170** (total load); see
  [Load powers](IR153_235-beyond-spec.md#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived).

### Why these ratings

| field | basis |
|---|---|
| IR 20 | **very high:** HMI `Veps` in 0.1 V + 12000XP manual p.50 (Fig 14.10), p.44 + Modbus PDF p.8 |
| IR 21 | **high:** HMI rows `Run_Trace` and `NextStatus`, table-traced + 12000XP manual p.51 (Fig 14.13), which lists both as status and debug fields. Raw integer codes, no unit. The Modbus PDF's EPS-voltage meaning doesn't apply, which the trace settles |
| IR 22 | **medium:** the upper 12 bits are the HMI's `ExitReason2` (12000XP manual p.51), but the low nibble's source `0x2000bb6c` has no HMI row or manual entry, so the word as a whole isn't tied to that row. The Modbus PDF's EPS voltage T doesn't apply here. See [IR 22's low nibble](#ir-22s-low-nibble-vs-the-18kpv) |
| IR 23 | **very high:** HMI `Feps` + 12000XP manual p.50 (Fig 14.10), p.44 + Modbus PDF p.8. The register is 0.01 Hz, the HMI shows 0.1 Hz |
| IR 24 | **very high:** HMI `Peps` in W + 12000XP manual p.50 (Fig 14.10), p.44 + Modbus PDF p.8 |
| IR 25 | **very high:** HMI `Seps` in VA + 12000XP manual p.50 (Fig 14.10) + Modbus PDF p.8 |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 20 26` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 20 | VepsR | V | 0.1 | 1 | yes | very high | yes (UPS V, VP `505B`) |
| IR 21 | ExitReason1 | — | 1 | 0 | yes | high | no |
| IR 22 | ExitReason2 | — | 1 | 0 | yes | high | no |
| IR 23 | Feps | Hz | 0.01 | 2 | yes | very high | yes (UPS Hz, VP `505E`) |
| IR 24 | Peps | W | 1 | 0 | yes | very high | yes (UPS W, VP `505F`) |
| IR 25 | Seps | VA | 1 | 0 | yes | very high | no |

### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 20 | u16 `0x200099fc` | `505B` | Data › UPS (p15) `Vups`, u16 4.1 `V`; home (p8) 3.1 `V` |
| IR 21 | u16 `0x20009a2e` | `5084` | Data › Other (p16) `ExitReason1/2`, first value, u16 5.0 |
| IR 22 | u16 `0x20009a30` | `5085` | p16 `ExitReason1/2`, second value |
| IR 23 | u16 `0x20009a08` | `505E` | p15 `Fups`, u16 4.2 `Hz`; p8 2.2 `Hz` |
| IR 24 | u32 `0x200098a4` ÷ 10 | `505F` | home (p8) only, UPS block: 4.1 `kW` in our `14_` files (Q16), whole `W` on the panel photo. The p15 `Pups` field is another VP, `5073`, which this filler doesn't fill from RAM |
| IR 25 | u32 `0x200098a8` ÷ 10 | `5064` | p15 `Sups`, u16 5.0 `VA` |

IR 21 and IR 22 carry the DSP's exit-reason words. No manual lists the code values.

### Why these ratings (18kPV)

The 18kPV manual v2.7.6 doesn't describe the Data › UPS or Data › Other pages (searched: UPS, EPS, backup, load voltage,
apparent power, exit reason). The older revisions show both.

| field | basis |
|---|---|
| IR 20, IR 23 | **very high:** LCD + 18kPV manual + Modbus PDF p.8, units and decimals included. The manual's home-screen figure (p.30) shows `237.4V` over `49.99Hz` beside the UPS socket icon: the home fields `505B` and `505E`, which `trace18k.py` proves equal these registers |
| IR 21, IR 22 | **high:** LCD `ExitReason1/2` + the older manuals' Data › Other figure (v2.4.2 p.76, v2.1 p.81, v1.3.0 p.57), same label in the same place. The Modbus PDF's EPS voltages S/T don't apply on this image ([scale](provenance.md#confidence-scale)). Raw codes |
| IR 24 | **very high:** a [photo of a unit's home page](provenance.md#18kpv-panel-photo) running FAAB-1Bxx shows the field as `0W`, whole watts, in the UPS block beside `252.9V` / `59.99Hz` + 18kPV manual v2.4.2 p.59 Chart glossary `P Backup Output(W)` + Modbus PDF `Peps`, 1 W. The photo's value is 0, so it proves the format (W, 0 dp), not a magnitude. It overrides the `kW` 1 dp in our LCD files |
| IR 25 | **very high:** LCD `Sups` in VA + 18kPV manual + Modbus PDF. The older revisions' Data › UPS figure (v2.4.2 p.76, v2.1 p.81, v1.3.0 p.57) labels `Sups` where LCD p15 has it, and their Chart glossary (v2.4.2 p.59, v2.1 p.61, v1.3.0 p.44) defines `S Backup Output(VA)` as the load's apparent power |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 20 | VepsR | V | 0.1 | 1 | yes (per-leg rule: IR 127 + IR 128 (`UPS1`/`UPS2 V`, LCD area 5, 6000XP manual p.38; UPS = EPS) equal IR 20 within 0.46% on the real-unit captures (`tools/parity6k.py legs`)) | very high | no |
| IR 21 | RunTrace_NextStatus | — | 1 | 0 | no | high | no |
| IR 22 | VepsT | — | 1 | 0 | no | low | no |
| IR 23 | Feps | Hz | 0.01 | 2 (LCD shows 1) | yes | very high | yes (area 5 (UPS), page 2; LCD traced) |
| IR 24 | Peps | W | 1 | 0 | no | very high | no |
| IR 25 | Seps | VA | 1 | 0 | no | very high | no |

### Where each register lives (6000XP)

| reg | served from | 6000XP manual |
|---|---|---|
| IR 20 | u16 `0x20006a9a` raw | the LCD lists per-leg `UPS1`/`UPS2 V` only (p.38 area 5), not the line voltage |
| IR 21 | byte `0x20006b30` (high) + byte `0x20006b33` (low) | silent; what the 6000XP does with it is not traced |
| IR 22 | u16 `0x20005a5e` + byte `0x20005a60` | silent |
| IR 23 | u16 `0x20006ac6` raw | p.38 LCD area 5 (UPS cycle) `UPS1 Hz` (one frequency for both legs) |
| IR 24 | u32 `0x20006b94` ÷ 10 | the LCD lists per-leg UPS1/UPS2 kW only (p.38 area 5), not a total |
| IR 25 | u16 `0x20006bbc` raw | silent |

- **IR 22's low nibble is the access level the LCD menu checks:** settings 26-29, 31 and 32 are offered only when it is 2 or
  more (`0x0800b002`; `tools/seg6k.py`). The byte `0x20005a60` is unpacked at `0x080202f6` from a received frame, likely the DSP's
  (inferred). The upper 12 bits' use is not traced.
- **LCD trace** (areas are the manual's p.37 LCD areas; `tools/seg6k.py`): IR 23 is area 5 (UPS) page 2 of 5. Seeding `0x20006ac6`
  with 456/5678/271 shows 4.6/56.8/2.7 (= register × 0.01).

### Why these ratings (6000XP)

*Rule A* is the [ARM-parity lift rule](provenance.md#6000xp-lift-rules-owner-decision-2026-12): the 12000XP's rating carries over where
both images handle the same DSP frames alike ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). For IR 20,
21, 24 and 25 the Modbus PDF is otherwise the only source.

| field | basis |
|---|---|
| IR 20 | **very high** by rule A, kind 1: both `0x49` tag parsers store it from tag 2 `+0x1b` (BE16) and both getters apply the same transform (`tools/tag49_map.py`). Per-leg rule: IR 127 + IR 128 (`UPS1`/`UPS2 V`, LCD area 5, 6000XP manual p.38; UPS = EPS) equal IR 20 within 0.46% on the real-unit captures (`tools/parity6k.py legs`). 6000XP panel photo 2 shows `UPS Enable` `234 V` |
| IR 21 | **high** by rule A, kind 1: both parsers store the high byte from tag 2 `+0x15` (u8) and the low byte from tag 5 `+0x18` (u8), and both getters apply the same transform (`tools/tag49_map.py`) |
| IR 22 | **low:** Modbus PDF only, and its meaning isn't confirmed here; only the low nibble's use is traced |
| IR 23 | **very high:** LCD trace + 6000XP manual p.38 `UPS1 Hz` + Modbus PDF |
| IR 24, IR 25 | **very high** by rule A, kind 3: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 10 (`tools/parity6k.py power`) |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 20 | VepsR | V | 0.1 | 1 | no | medium | no |
| IR 21 | ExitReason1 | — | — | — | no | low | no |
| IR 22 | ExitReason2 | — | — | — | no | low | no |
| IR 23 | Feps | Hz | 0.01 | 2 | no | medium | no |
| IR 24 | Peps | W | 1 | 0 | no | medium | no |
| IR 25 | Seps | VA | 1 | 0 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 20 | `0x2000ea0e` u16 |
| IR 21 | `0x2000ea4a` u16 |
| IR 22 | `0x2000ea4c` u16 |
| IR 23 | `0x2000ea1a` u16 |
| IR 24 | `0x2000e898` u32 ÷ 10 |
| IR 25 | `0x2000e8a0` u32 ÷ 10 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 20 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py offgrid`): the DSP compares it with 95 %, 87.5 %, 80 %, 75 % and 70 % of the set output voltage (HR 90) for its under-voltage fault |
| IR 21 | **low:** black-box on the ARM and DSP together (`tools/xr60_behave.py status`): four 4-bit codes, one for each of four on-grid DSP states (`0x04`, `0x0c`, `0x10`, `0x14`, lowest nibble first), saying why the unit last left that state. 1 = the ARM ordered a stop, 2 = fault, 3 = over-current or a parallel stop, 7 or 8 = grid lost; the other codes are not decoded. No XR 60 document names it |
| IR 22 | **low:** firmware only (📖 DSP code): bits 4-7 are set on leaving on-grid or grid-charge running (1, 3, 7, 10, 11), bits 12-15 on leaving off-grid (4, 5, 6, 12). What each value means isn't decoded, and no document names it |
| IR 23 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): on grid it follows IR 15, or IR 122 while the generator is the source; off grid it is the **set** frequency (HR 91), not a measurement |
| IR 24 | **medium:** `0x0806b47c` copies the word that feeds the EPS energy counter (IR 35); the energy counters give its unit: the word behind it adds up to 0.1 kWh in the matching counter. If the power flows don't add up, the firmware shows an estimate instead |
| IR 25 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): off grid it is output voltage × current (238.0 V × 10.00 A = 2380), or the sum of IR 131 and 132 on split phase. The word is 0 on grid |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 20 VepsR | Modbus PDF p.8 | `VepsR` | R-phase off-grid output voltage, 0.1 V |
|  | 12000XP HMI | `Veps:` Data › UPS p1; overview area 5 middle line (no label) | 0.1 V, 1 dp; the overview rounds to whole V |
|  | 12000XP manual p.50, p.44 | `Veps` (UPS tab); area 5 `UPS/EPS output` | load voltage |
|  | Lux SNA-US 12K manual p.29 | `UPS (1)` (Data page) | the page carries the load voltage |
|  | 18kPV LCD | `Vups` Data › UPS (p15); home (p8) UPS block | 0.1 V, 1 dp |
|  | 18kPV manual p.30; LCD Menu Map p.14 | home figure `237.4V` by the UPS socket; `Vups` (glossary) | the L1-L2 voltage at the load terminals, RMS |
|  | Monitor Center Overview p.12, p.14 | `V Backup Output r(V)` (Chart › Backup Output); `Vo/Po/So` (Data History) | calls it the load's rated voltage; the history trio is for checking the load type and overload |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39) | `V Backup Output(V)` / `V Backup Output r (V)`; `Vo/Po/So` | as the Overview |
| IR 21 VepsS | Modbus PDF p.8 | `VepsS` | S-phase off-grid output voltage, 0.1 V |
|  | 12000XP HMI | `Run_Trace:` (high byte) and `NextStatus:` (low byte), Data › Other | two plain integers |
|  | 12000XP manual p.51 | `Run_Trace`; `NextStatus` (Other tab) | an engineering debug value; the inverter's next status |
|  | 18kPV LCD | `ExitReason1/2` Data › Other (p16), first value | a raw code |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `ExitReason1/2` (Data › Other figure); `ExitReason1/2` (glossary) | manufacturer's debug data; the map says the monitoring site shows the pair as `Vepss` and `Vepst` |
| IR 22 VepsT | Modbus PDF p.8 | `VepsT` | T-phase off-grid output voltage, 0.1 V |
|  | 12000XP HMI | `ExitReason2:` Data › Other (upper 12 bits only) | a plain integer |
|  | 12000XP manual p.51 | `ExitReason2` (Other tab) | engineering debug, normally blank |
|  | 18kPV LCD | `ExitReason1/2` Data › Other (p16), second value | a raw code |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `ExitReason1/2`; `ExitReason1/2` | as IR 21 |
| IR 23 Feps | Modbus PDF p.8 | `Feps` | off-grid output frequency, 0.01 Hz |
|  | 12000XP HMI | `Feps:` Data › UPS p1; overview area 5 bottom line | 1 dp (Data tab truncates, overview rounds) |
|  | 12000XP manual p.50, p.44 | `Feps` (UPS tab); area 5 | load frequency |
|  | Lux SNA-US 12K manual p.29 | `UPS (1)` (Data page) | the page carries the load frequency |
|  | 18kPV LCD | `Fups` Data › UPS (p15); home (p8) UPS block | 2 dp |
|  | 18kPV manual p.30; LCD Menu Map p.14 | home figure `49.99Hz`; `Fups` (glossary) | frequency at the load terminals, Hz |
|  | 6000XP LCD | area 5 (UPS), page 2 (no label) | 1 dp |
|  | 6000XP manual p.38 | `UPS1 Hz` (area 5 cycle) | one frequency for both legs (no UPS2 Hz) |
|  | Monitor Center Overview p.12 | `F Backup Output(Hz)` (Chart › Backup Output) | the frequency at the load |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59; 6000XP manual v1.1.7 p.29 (v1.6.3 p.37) | `F Backup Output(Hz)` / `F Backup Output (Hz)` | as the Overview |
| IR 24 Peps | Modbus PDF p.8 | `Peps` | off-grid inverter power, 1 W |
|  | 12000XP HMI | `Peps:` Data › UPS p1; overview area 5 top line | 0.1 W, 1 dp on the Data tab; whole W (rounded) on the overview |
|  | 12000XP manual p.50, p.44 | `Peps` (UPS tab); area 5 | active power of the load |
|  | Lux SNA-US 12K manual p.29 | `UPS (1)` (Data page) | the page carries the load's active power |
|  | 18kPV LCD | home (p8) UPS block power (no label; not the p15 `Pups` field) | whole W on a real unit |
|  | Monitor Center Overview p.12, p.14 | `P Backup Output(W)` (Chart › Backup Output); `Vo/Po/So` (Data History) | the power delivered to the load |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39) | `P Backup Output(W)` / `P Backup Output (W)`; `Vo/Po/So` | as the Overview |
| IR 25 Seps | Modbus PDF p.8 | `Seps` | off-grid apparent power, 1 VA |
|  | 12000XP HMI | `Seps:` Data › UPS p1 | shown with a tenth that is always 0 |
|  | 12000XP manual p.50 | `Seps` (UPS tab) | apparent power of the load |
|  | Lux SNA-US 12K manual p.29 | `UPS (1)` (Data page) | the page carries the load's apparent power |
|  | 18kPV LCD | `Sups` Data › UPS (p15) | whole VA |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Sups` (Data › UPS figure); `Sups` (glossary) | apparent power at the load terminals, VA |
|  | Monitor Center Overview p.12, p.14 | `S Backup Output(VA)` (Chart › Backup Output); `Vo/Po/So` (Data History) | the apparent power delivered to the load |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39) | `S Backup Output(VA)` / `S Backup Output (VA)`; `Vo/Po/So` | as the Overview |

| field | our description vs the Monitor Center |
|---|---|
| IR 20 VepsR | corrects: the glossaries call it the load's rated voltage; it is the measured EPS output voltage |
| IR 21 VepsS | — (silent; the 18kPV LCD Menu Map says the site labels it `Vepss`) |
| IR 22 VepsT | — (silent; the 18kPV LCD Menu Map says the site labels it `Vepst`) |
| IR 23 Feps | adds: the 0.01 Hz scale |
| IR 24 Peps | adds: the 1 W scale and that it reads 0 on-grid |
| IR 25 Seps | adds: the 1 VA scale |

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec`: case 20 `ldrh [0x2000ce5c+0x22]` (`0x2000ce7e`) raw; case 21 `(byte[+0xd8] << 8) | byte[+0xdb]` (`0x2000cf34`/`0x2000cf37`); case 22 `(u16[0x2000b910+0x25a] & 0xfff0) | (byte[+0x25c] & 0xf)`; case 23 `ldrh [+0x60]` (`0x2000cebc`) raw; case 24 `u32[0x2000d0e4+0x60] / 10`; case 25 `ldrh [0x2000d0e4+0x88]` raw (probe `reg_ram_trace.py`: `0x1234→0x1234`, `0x01d2` for ÷10).
- **HMI end:** UPS filler `sub_0800e3ba` (rows at `0x20001bd8…`) copies `+0x22` raw → `Veps` (fmt 0), `+0x60`×0xcccd>>19 (÷10) → `Feps` (fmt 10), `u32 d0e4+0x60` raw → `Peps` (fmt 3), `u16 d0e4+0x88`×10 → `Seps` (fmt 11). `Run_Trace`/`NextStatus` rows (Other tab) read `0x2000cf34`/`0x2000cf37`; `ExitReason2` reads `0x2000bb6a` (`hmi_data_trace.py`). IR 22's low nibble `0x2000bb6c` (byte) is written only by the USART2 tag parser `sub_08025ab8` (`0x08025f72`) and read only by the IR getter (`tools/ramxref.py 0x2000bb6c 0x2000bb6e`): no HMI row shows it, which is why IR 22 is only medium.
- **Overview (area 5):** `sub_0800b350` prints `(Peps+5)` digits 5..1 + `W`, `(Veps+5)` digits 5..1 + `V`, `(Feps+5)/10` as `NN.N` + `Hz` — i.e. all three rounded, not truncated (contrast the PV block, which truncates). It also shows an EPS icon when the bank mode byte is `0x40`/`0x80`/`0x88` (off-grid modes).
- **Overview (area 7, load):** `sub_0800b46c` prints `u32 0x2000d0e4+0x70` (the Data › Grid `Pload` source) truncated to whole W (`23456` → `2345W`) and animates the flow arrows when it is ≥ 501 (50.1 W). **No input register in IR 0-199 serves `0x2000d154`** (IR 170 serves the Data › LOAD `Pload`, `0x2000d168` — a different value), so area 7 has no register counterpart here.
- **Render check** (`/home/user/trace/ir-ups/run2.py`, `run4.py`, seeds re-applied on filler entry): `ce7e=2401, cebc=6002, ce8c=1203, ce8e=1198, d144=12345, d16c=1500, d148=6001, d14c=6344, d16e=700, d170=800` → Data › UPS p1 shows `Veps: 240.1V  Feps: 60.0Hz / VepsL1N: 120.3V  VepsL2N: 119.8V / Peps: 1234.5W  Seps: 1500.0VA / PepsL1N: 600.1W  SepsL1N: 700.0VA / PepsL2N: 634.4W  SepsL2N: 800.0VA`. Overview with `ce7e=2406, cebc=5996, d144=12345, d154=23456` → area 5 `1235W / 241V / 60.0Hz`, area 7 `2345W`.

### IR 22's low nibble vs the 18kPV

The 18kPV serves IR 22 as one plain u16
(`0x20009a30`, written whole by its frame parser `sub_08021b9c` as `hi*256+lo`), which its LCD shows as
`ExitReason2`. The 12000XP doesn't: its getter (`0x0801e600`-`0x0801e612`) takes
`0x2000bb6a & 0xfff0` and ORs in `0x2000bb6c & 0xf`. In the USART2 tag parser `sub_08025ab8`,
`0x2000bb6c` is a **separate byte** of the same frame, stored right after `NextStatus`
(`0x2000cf37`) and two bytes to `0x2000db49`/`0x2000db4a`, and followed by `0x2000bb6d`. So the
12000XP's IR 22 splices a second status field into ExitReason2's low nibble, and the HMI
`ExitReason2` row (which shows `0x2000bb6a` whole) differs from IR 22 in those 4 bits. The
18kPV evidence therefore doesn't explain the nibble. It confirms the splice is specific to the
12000XP image ([docs/31](../../31-factory-quirks.md) Q23).

### IR 20 on-grid

**IR 20 tracks grid voltage a little low.** On-grid, IR 20 reads close to IR 12, about 1-2 V under it (about 1.3 V in the [monitoring log](#real-unit-monitoring-log-12000xp); a user report on another 12000XP saw about 2 V). Off-grid it reads the inverter's own output.

**Traced:** the ARM doesn't cause this. The IR 20 getter is a raw `ldrh` of bank `+0x22` with no mode test, and `+0x22` comes from its own field of the USART2 tag-2 frame (frame `+0x1b`), separate from grid R (`+0x17` → IR 12) ([docs/33](../../33-usart2-telemetry-bank.md)). Any on-grid substitution would have to happen upstream in the DSP or safety CPU, and those images aren't traced for this field.

**Inference, not proven:** on-grid, the transfer relay ties the EPS/load port to the grid ([docs/18](../../18-power-path-relays.md)). The EPS sense channel then measures grid voltage through the relay, and the small gap is relay/wiring drop plus a calibration mismatch between the two channels.

**Read IR 20 as "voltage at the load port, whatever feeds it", not "inverter output, 0 when idle".** Downstream maps shouldn't use IR 20 ≠ 0 to tell whether EPS is active; use the mode (IR 0, or IR 21's `NextStatus` byte `0x40`) instead.

**To settle it,** log IR 12/20/193/194/127/128 together. A gap that grows with backup-load current (per leg) points to relay drop, a gap that's a fixed percentage of grid voltage points to gain mismatch, and an exactly constant volt offset would point to an upstream computed value (then record it in [docs/31](../../31-factory-quirks.md)).

### Real-unit monitoring log (12000XP)

> Source: [real-unit monitoring log](provenance.md#real-unit-monitoring-log). It covers one day
> at about 4-minute samples. It includes about 1.7 h off-grid, 17:01 to the end of the log. The raw
> IR 21/22 words are the server's `vepss`/`vepst` columns ×10. This is black-box evidence: it
> doesn't change the ratings.

- ✅ **IR 21 is two debug bytes (`Run_Trace << 8 | NextStatus`), not a voltage.** The server
  shows 513.6, 1281.6 or 1004.8 V. Those are the words below:

  | IR 21 | Run_Trace | NextStatus | when |
  |---|---|---|---|
  | `0x1410` | `0x14` | `0x10` | on-grid, battery idle |
  | `0x3210` | `0x32` | `0x10` | on-grid, AC charging (09:01-09:33) |
  | `0x2740` | `0x27` | `0x40` | off-grid (from 17:01) |

  NextStatus `0x10` on-grid and `0x40` off-grid match the bank mode bytes the trace gives
  (on-grid `0x04`/`0x10`; the overview's EPS icon for `0x40`/`0x80`/`0x88`).
- ✅ **IR 22 is a constant status word.** It reads `0x1040` on every sample, across on-grid,
  AC-charge and off-grid. That fits an ExitReason2-derived word with nothing to report. It doesn't
  explain the low nibble (`0x0`).
- ✅ **IR 24/25 (Peps/Seps) read 0 on every on-grid sample and carry the load off-grid**
  (Peps up to about 1.1 kW), matching the emulator's "non-zero only off-grid". Seps ≥ Peps on
  every off-grid sample.
- ✅ **IR 20 vs IR 127/128:** Veps is L1N + L2N to within 0.8 V on every sample.
- ✅ **IR 23 vs IR 15:** off-grid, the unit was really islanded and not just relabelled.
  IR 12 stayed at 243-247 V the whole time while grid import (IR 27) was 0. The
  gap between IR 12 and IR 20 grew from about 1.3 V on-grid to about 7 V, and Feps drifted from
  Fac. The switch happened at the same sample where IR 126 bit 8 (AC-First active) cleared
  ([IR 121-126](IR121_126-generator.md#real-unit-monitoring-log-12000xp)). The likely cause is an
  AC-First window ending at 17:00, but that's an inference: the log doesn't carry HR 152-157.

### Names and terminology

- **IR 20:** the Modbus PDF's `VepsR` "R-phase off-grid voltage", the HMI's `Veps` and the 12000XP manual's "load voltage" are the same quantity, the 12000XP's L1-L2 split-phase output. The Modbus PDF's R/S/T naming is the 3-phase 18kPV superset.
- **IR 24:** the Modbus PDF's "off-grid inverter power" and the 12000XP manual's "active power of load" are the same `Peps`.
- **IR 21/22:** whether a 3-phase image serves real S/T voltages here is not resolved.

### Where the Modbus PDF is wrong

- **IR 22 on the 12000XP:** the Modbus PDF says EPS voltage T; the image serves `ExitReason2`'s upper 12 bits with an unexplained low nibble (`0x2000bb6c`). The nibble is still open.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Load-power derivation (factory oracle):** `test_load_power_derivation` in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) seeds the signed safety-CPU bank words and checks IR 24 (Peps = 0 on-grid; follows the EPS-port word off-grid) on-grid and off-grid.
- **IR 20 (VepsR) / IR 23 (Feps):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`veps_r`, `feps`), asserted by `test_safety_cpu_telemetry_reaches_modbus`.
- **IR 24 (Peps) / IR 25 (Seps):** ARM-computed, served (T07) — [`test_telemetry.py`](../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../tests/telemetry_contract.py): **Peps** is scaled `IR = (uint16_t)(internal_0.1W / 10)`; **Seps** (apparent power) is served **1:1 in VA** (no /10 — its getter reads a u16 source). Host [`test_telemetry.c`](../../../tests/test_telemetry.c).
- **IR 21 / 22 (VepsS / VepsT):** _No automated test exercises this register yet — a focused test is welcome._

## History

- 2026-12: IR 21 and 22 were split into one row per meaning. The 12000XP's IR 22 went from conflict to medium as `ExitReason2`: the evidence
  didn't change, the conflict was with the Modbus PDF's name, and the unexplained low nibble keeps it from high.
- 2026-12, [ARM-parity rule A](provenance.md#6000xp-lift-rules-owner-decision-2026-12): IR 20, IR 24, IR 25 on the 6000XP went from low to very high, and IR 21 from low to high.
- IR 21 and IR 22 were labelled "EPS voltage S / L2 (two bytes combined)", here and in docs/33 §2. That was the Modbus PDF name applied to an unexplained byte pair. IR 21 on the 12000XP was rated conflict until the trace resolved it.
- IR 23 on the 12000XP was called "ARM-derived". The getter reads the bank directly.
- 18kPV: IR 25 was medium until the older manual revisions were read, and IR 24 was medium until the photo of a unit's home page settled its unit.
