# IR 12-14 — VacR / VacS / VacT (grid voltage)

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 12 | VacR | all | Grid voltage | Grid voltage. L1-L2 on a split-phase unit. **12000XP:** The safety CPU's own sample. **6000XP:** The LCD shows only the two legs (IR 193 and 194). | HMI trace |
| IR 13 | GenVoltMirror | 12000XP, 6000XP | Generator voltage (copy) | The same word as GenVolt (IR 121), so publish only one of them. | HMI trace |
| IR 13 | NoDisChgReason | XR 60 | No-discharge / no-charge reason | Two debug codes for why the battery may not discharge or charge. **XR 60:** Low byte: why discharging isn't allowed. High byte: why charging isn't. The codes are listed under XR 60 in the IR 12-14 file. | HMI trace |
| IR 13 b0-7 | NoDisChgReason | 18kPV | No-discharge / no-charge reason | Two debug codes for why the battery may not discharge or charge. **18kPV:** Both reasons are here, as the two decimal digits that the LCD shows. No screen shows the high byte, so it has no name. The codes aren't decoded. | HMI trace |
| IR 14 | StatusFlags | 12000XP | Status flags | A status word. Bit 10 is generator charging active; bit 11 is a confirmation flag that the generator-charge logic tests. The other bits aren't traced. | firmware trace |
| IR 14 | GridOnOffCount | 18kPV, XR 60 | Grid on/off count | How often the unit has switched between grid-tied and off-grid, counting both ways. Wraps at 65535. | HMI trace |
| IR 14 | VacT | 6000XP (unconfirmed) | T-phase mains voltage | The Modbus PDF's name. No model is known to serve it. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

`models` says where a row applies; a register with two meanings has two rows ([rules](provenance.md#registers-whose-meaning-differs)).

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 12-14 there are [load and generator currents](GB-IR001_025-voltages-currents.md).
- **Only IR 12 is a grid voltage,** in 0.1 V, on every model. IR 13 and 14 aren't the Modbus PDF's S- and T-phase voltages
  on any traced model.
- **IR 13 and 14 mean different things per model:**

  | | 12000XP | 18kPV | 6000XP | XR 60 |
  |---|---|---|---|---|
  | IR 13 | generator voltage, 0.1 V (= IR 121) | packed byte pair, low byte = no-discharge / no-charge reason | generator voltage, 0.1 V (= IR 121) | low byte = no-discharge reason, high byte = no-charge reason |
  | IR 14 | status flags | grid on/off event count | served, not traced | grid on/off event count |

- **Per-leg grid voltages** are elsewhere: IR 193/194 on the 12000XP and 6000XP, IR 140/141 on the 18kPV
  ([IR 153-235](IR153_235-beyond-spec.md)).
- **The 18kPV's `OCP/Grid OnOff Cnt` row is two registers,** IR 67 (OCP count) then IR 14. Each is a whole u16; don't decode
  IR 14 as a packed pair.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 12 | VacR | V | 0.1 | 1 | yes | very high | yes (area 6, grid V (grid branch)) |
| IR 13 | GenVoltMirror | V | 0.1 | 1 | yes | high | yes (area 6, V in the generator branch: the same RAM as IR 121) |
| IR 14 | StatusFlags | bitfield | — | — | no | low | no |

### Where the data comes from

| reg | served from | shown as |
|---|---|---|
| IR 12 | u16 `0x2000ce7c` raw (`BANK+0x20`) | `Vgrid:` Data › Grid p1 row 1; overview area 6 under the pylon icon; 0.1 V, 1 dp on both |
| IR 13 | u16 `0x2000ce84` raw (`BANK+0x28`), the same RAM as IR 121 | `Vgen:` Data › Grid p1; overview area 6 when the AC source is the generator (IR 77 bit 0 = 1, generator icon); 0.1 V, 1 dp |
| IR 14 | u16 `BANK+0xb6`, with bit 10 replaced by the ARM | nothing |

- **The bank is the safety CPU's own grid measurement,** relayed over USART2
  ([`docs/33`](../../33-usart2-telemetry-bank.md), [`docs/wiring/ARM-USART2`](../../wiring/ARM-USART2-safety.md)). It isn't
  DSP-relayed: the safety CPU samples the grid independently ([`docs/29`](../../29-safety-cpu.md)).
- **IR 13 isn't a grid leg.** The HMI's `VgridL1N`/`VgridL2N` rows come from `BANK+0x2c`/`+0x2e` (IR 193/194).
- **IR 14 is a status word:**
  - **bit 10** = generator charging active, set by the ARM from `0x2000d9ca` bit 3 (docs/18, HR 194-198);
  - **bit 11** = a DSP/safety confirmation flag, tested by the generator-charge logic `sub_08035050`;
  - the other bits aren't traced. A real unit's log suggests [bits 12 and 13](#real-unit-monitoring-log-12000xp).

### Why these ratings

| field | basis |
|---|---|
| IR 12 | **very high,** name and unit: HMI `Vgrid` 0.1 V + 12000XP manual p.50 (Fig 14.9), p.44 (Fig 14.2, Table 14.1 area 6 "grid and generator information") + Modbus PDF p.8 |
| IR 13 | **high name:** HMI `Vgen` + 12000XP manual p.50 (Fig 14.9) agree on generator voltage, and the trace ties the register to that RAM, so the Modbus PDF's S-phase meaning doesn't apply. **Unit very high:** HMI 0.1 V + 12000XP manual + Modbus PDF |
| IR 14 | **low:** firmware trace only, and only two bits are known. No HMI row; 12000XP manual silent. The Modbus PDF's T-phase voltage doesn't apply here |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 12 15` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 12 | VacR | V | 0.1 | 1 | yes | very high | yes (grid V, VP `5034`) |
| IR 13 b0-7 | NoDisChgReason | — | 1 | 0 | no | high | no |
| IR 14 | GridOnOffCount | — | 1 | 0 | yes | high | no |

### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 12 | u16 `0x200099ee` | `5032`; home `5034` (copy, gated) | Data › Grid (p14) `Vgrid`, u16 4.1 digits `V`; home (p8) beside the pylon, u16 3.1 `V` |
| IR 13 | low byte `0x20009b27`, high byte `0x20009b28` | `5083` (low byte only, split into decimal digits) | Data › Other (p16) `NoDis/chgReason`: first value (x 660) = low byte % 10, second value (x 730) = low byte ÷ 10, u8 5.0 each |
| IR 14 | u16 `0x20009a34` | `5081` | Data › Other (p16) `OCP/Grid OnOff Cnt`, **second** value (x 436; the first, VP `5080`, is the OCP count, [IR 67](IR064_067-temperatures.md#dsp-source-ir-67-is-one-16-bit-ocp-trip-counter)), u16 5.0 |

- **IR 13:** by label order, the units digit is the no-discharge reason and the tens digit the no-charge reason. The codes aren't
  decoded, and the high byte reaches no LCD field ([trace](#ir-13-on-the-18kpv-the-no-discharge--no-charge-reason)).
- **IR 14** goes up by 1 each time the DSP's operating state switches between grid-tied and off-grid, in either direction. It
  wraps at 65535, and no code clears it ([DSP source](#dsp-source-ir-14-is-one-16-bit-grid-onoff-counter)).
- **The home-page grid voltage is IR 12** ([trace](#the-18kpv-home-page-grid-voltage-is-ir-12)). It is blanked while the AC input
  is a generator.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 12 | **very high:** LCD `Vgrid` 0.1 V, and home VP `5034` in 0.1 V, proven to carry IR 12 + 18kPV manual p.30 home figure (`237.6V` over `49.99Hz` beside the pylon) + Modbus PDF p.8. The manual describes no Data pages, and its figure comes from an LCD build laid out a little differently (V18 puts the Hz above the V), so the match is by block and format |
| IR 13 | **high** for the low byte's name: LCD `NoDis/chgReason` + 18kPV manual v2.4.2 p.76 (Data › Other figure, same label and place). LCD and manual agree, so the Modbus PDF's VacS meaning is [set aside](provenance.md#confidence-scale) on this image. The high byte has no meaning yet |
| IR 14 | **high:** LCD `Grid OnOff Cnt`, a count + 18kPV manual v2.4.2 p.76 (same label and place; also v2.1 p.81, v1.3.0 p.57). v2.7.6's text is silent (searched: on/off count, OCP). The Modbus PDF's VacT meaning is set aside in the same way. The DSP trace confirms the reading: one u16 counter, sent whole, not packed with the OCP count |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 12 | VacR | V | 0.1 | 1 | yes (per-leg rule: IR 193 + IR 194 (`Grid1`/`Grid2 Voltage`, LCD area 8, 6000XP manual p.38) equal IR 12 within 0.42% on the real-unit captures (`tools/parity6k.py legs`)) | very high | no |
| IR 13 | GenVoltMirror | V | 0.1 | 1 | no | high | no (LCD trace: the area 8 Gen1/Gen2 V pages show IR 195/196, not this RAM) |
| IR 14 | VacT | — | 1 | 0 | no | low | no |

### Where each register lives (6000XP)

| reg | served from | 6000XP manual |
|---|---|---|
| IR 12 | u16 `0x20006a98` raw | p.38 LCD area 8 lists the per-leg `Grid1`/`Grid2 Voltage` only, not the line voltage |
| IR 13 | u16 `0x20006aa0` raw, the same RAM as IR 121 | p.38 LCD area 8 cycles `Gen1/Gen2 Voltage` |
| IR 14 | u16 `0x20006b0e` + u16 `0x200072ce` | silent |

- **Shown as:** nothing. No emulated segment-LCD page follows this RAM (`tools/seg6k.py`). The area 8 pages show the per-leg IR 193/194
  and, for Gen1/Gen2, IR 195/196.
- **IR 14's use isn't traced.** Whether it matches the 12000XP's flags word or the 18kPV's count isn't known.

### Why these ratings (6000XP)

IR 12 and 13 carry the 12000XP's ratings over by ARM-parity rule A, kind 1
([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)): both `0x49` tag parsers store the value from the
same place in the tag, and both getters apply the same transform (`tools/tag49_map.py`).

| field | basis |
|---|---|
| IR 12 | **very high:** rule A (tag 2 `+0x17`, BE16). Also the per-leg rule: IR 193 + IR 194 (`Grid1`/`Grid2 Voltage`, LCD area 8, 6000XP manual p.38) equal IR 12 within 0.42% on the real-unit captures (`tools/parity6k.py legs`). [6000XP panel photo](provenance.md#6000xp-panel-photos) 2 shows `GRIDA` `234 V` |
| IR 13 | **high:** rule A (tag 2 `+0x23`, BE16) + 6000XP manual p.38 `Gen1/Gen2 Voltage`. The Modbus PDF's S-phase meaning doesn't apply |
| IR 14 | **low:** Modbus PDF only |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 12 | VacR | V | 0.1 | 1 | no | medium | no |
| IR 13 | NoDisChgReason | — | — | — | no | low | no |
| IR 14 | GridOnOffCount | count | 1 | 0 | no | low | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 12 | `0x2000ea00` u16 |
| IR 13 | `0x2000eb97` u8, `0x2000eb98` u8 |
| IR 14 | `0x2000ea50` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 12 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py grid`): the DSP checks this value against the connection limits HR 25 and 26 |
| IR 13 | **low:** firmware only (📖 DSP code; the path to the register is black-box). No document names it |
| IR 14 | **low:** firmware only: the DSP adds one each time it moves between grid-tied and off-grid, either way. No document names it |

### IR 13 codes (XR 60)

📖 Read from the DSP code. 0 = allowed.

| code | low byte: discharging isn't allowed because | high byte: charging isn't allowed because |
|---|---|---|
| 1 | the battery or a limit has turned it off | the battery or a limit has turned it off |
| 2 | low battery voltage cut-off | a DSP status flag, not decoded |
| 3 | a second PV / battery bus flag, not decoded | the power stage isn't ready |
| 4 | the same DSP status flag as the high byte's 2 | the battery voltage reading is too high |
| 5 | the grid or parallel state | — |
| 6 | the power stage isn't ready | — |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 12 VacR | Modbus PDF p.8 | `VacR` | R-phase mains voltage, 0.1 V |
|  | 12000XP HMI | `Vgrid:` Data › Grid p1; overview area 6 under the pylon (no label) | 0.1 V, 1 dp on both |
|  | 12000XP manual p.50, p.44 | `Vgrid` (Grid tab); area 6 `Grid and Generator information` | grid voltage |
|  | Lux SNA-US 12K manual p.29 | `Grid (1)` (Data page) | the page carries the grid voltage |
|  | 18kPV LCD | `Vgrid` Data › Grid (p14); home (p8) beside the pylon | 0.1 V, 1 dp |
|  | 18kPV manual p.30; LCD Menu Map p.14 | home figure `237.6V` beside the pylon; `Vgrid` (glossary) | the grid's L1-L2 voltage, RMS |
|  | Monitor Center Overview p.12, p.14 | `Vacr(V)` (Chart › AC Side); `Vac/Fac` (Data History) | calls it the voltage of the AC output; the history pair is for judging the grid and the voltage/frequency window |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39) | `Vacr` / `Vacr (V)`; `Vac/Fac` | as the Overview; the 18kPV chapter reads the `r` as phase U |
| IR 13 VacS | Modbus PDF p.8 | `VacS` | S-phase mains voltage, 0.1 V |
|  | 12000XP HMI | `Vgen:` Data › Grid p1; overview area 6 voltage under the generator icon | 0.1 V, 1 dp |
|  | 12000XP manual p.50 | `Vgen` (Grid tab) | generator voltage |
|  | Lux SNA-US 12K manual p.29 | `Grid (1)` (Data page) | the page carries the generator voltage |
|  | 18kPV LCD | `NoDis/chgReason` Data › Other (p16) | two digits from the low byte only |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `NoDis/chgReason` (Data › Other figure); `NoDis/chgReason` (glossary) | manufacturer's debug data |
|  | Monitor Center Overview p.12 | `GenVolt(V)` (Chart › Gen Side) | voltage of the generator on the inverter (12000XP and 6000XP meaning only; IR 121 carries the same value) |
| IR 14 VacT | Modbus PDF p.8 | `VacT` | T-phase mains voltage, 0.1 V |
|  | 18kPV LCD | `OCP/Grid OnOff Cnt` Data › Other (p16), second value (the `Grid OnOff` half of the label; the `OCP` half is IR 67) | a raw count |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `OCP/Grid OnOff Cnt` (Data › Other figure); `OCP/Grid OnOffCnt` (glossary) | count of on-grid / off-grid switches |
|  | others | — | silent (no 12000XP or 6000XP screen; no 12000XP, 6000XP or Lux manual entry; no Monitor Center item) |

| field | our description vs the Monitor Center |
|---|---|
| IR 12 VacR | corrects: the glossaries call `Vacr` the voltage of the AC output; on these models it is the grid-port voltage (`Vgrid`), and the backup output is IR 20 |
| IR 13 VacS | narrows: `GenVolt` is this register's meaning on the 12000XP and 6000XP only; which register the site reads (IR 13 or IR 121) isn't known |

The Monitor Center is silent on: IR 14 VacT.

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 12 reads `0x2000ce7c` (bank `0x2000ce5c+0x20`) raw; case 13 reads `0x2000ce84` (`+0x28`) raw — the same instruction pattern case 121 uses; case 14 (`0x0801e576`) reads `+0xb6` then `bfi` bit 10 := `(0x2000d9ca & 0xff) >> 3 & 1`.
- **HMI end:** Grid-tab table (filler `sub_0800e1e0`): `Vgrid:` ← `0x2000ce7c`, `Vgen:` ← `0x2000ce84`, `VgridL1N:`/`VgridL2N:` ← `0x2000ce88`/`ce8a` (IR 193/194, not IR 13), all raw, fmt 0 (0.1 V). Overview area 6 `sub_0800b51c`: if `0x2000d0e6` (IR 77) bit 0 clear → prints `+0x20` as `ddd.dV` with the grid icon; if set → prints `+0x28` with the generator icon.
- **`BANK+0xb6` usage:** `sub_08035050` (gen-charge stop gate) tests `ubfx #11` on it at `0x080350be`/`0x080351c0` — flag semantics, not a measurement.
- **Render check** (seeds injected at draw-function entry, since telemetry is recomputed): `ce7c=2405`, `ce84=2378`, `ce88=1201`, `ce8a=1204` → Data › Grid `Vgrid: 240.5V`, `Vgen: 237.8V`, `VgridL1N: 120.1V`, `VgridL2N: 120.4V`; overview `240.5V` (IR 77=0, pylon icon) and `237.8V` (IR 77=1, generator icon).

### DSP source: IR 14 is one 16-bit grid on/off counter

Same images and method as the IR 67 trace ([IR 64-67](IR064_067-temperatures.md#dsp-source-ir-67-is-one-16-bit-ocp-trip-counter),
which also covers the DSP setup). DSP addresses are Ghidra word addresses for `fAAB-xx1C_Para375_20240619`; `FAAB-xx1C_Para075_20240619` matches.

| hop | where | what happens to the value | evidence |
|---|---|---|---|
| DSP counter | word `0x1043b` | adds 1 (`INC` at `0x91566`, in `FUN_00090976`) when the state byte `0x10428` and a second state byte `0x10429` (by its use, the previous state; inferred) disagree on being in a grid-tied state (bit 7 or bit 6 set in one, both clear in the other) | static; the only write in Ghidra's reference list for `0x1043b` |
| DSP frame | tag-5 record, bytes 3–4 | the record builder `FUN_0009717c` sends it big-endian (`0x976b6`/`0x976bd`) | static |
| ARM RAM | u16 `0x20009a34` | the parser `sub_08021b9c` stores `hi*256 + lo` (`0x080229d2`) | **dynamic** (Unicorn, numbered frame: tag 5 bytes 3/4 → `0x20009a34`) |
| IR 14 / LCD | IR 14; VP `5081` | served and shown as that u16, unchanged | `trace18k.py` |

- **No code clears it.** It is a free-running u16 that wraps 65535 → 0 and presumably starts at 0 when the DSP boots
  (not checked), so it counts since the last DSP reset. One full off-grid-and-back cycle adds 2.
- **Bits 6 and 7 are the off-grid states** (`0x40`, `0x60`, `0x80`, `0x88`, `0xC0`), decoded in
  [IR 0](IR000-State.md#the-18kpv-dsps-state-machine-static-trace--emulated). So the counter steps each time the unit enters or leaves off-grid operation.
- **The DSP's event log packs it; the dongle doesn't.** One DSP event-log record type (`FUN_00093861`) stores
  `0x1043b` in a high byte over the state byte `0x10428`. That record doesn't reach IR 14. IR 14 is the whole counter.

### IR 13 on the 18kPV: the no-discharge / no-charge reason

`trace18k.py ir 13 14 --follow` lists VP `5083` as following byte `0x20009b27`. Seeding the two bytes alone (bank serializer and telemetry filler `sub_08033d4c`, emulated):

| `0x20009b27` | `0x20009b28` | IR 13 | VP `5083` (hi, lo) |
|---|---|---|---|
| 1 | 0 | `0x0001` | 0, 1 |
| 0 | 1 | `0x0100` | 0, 0 |
| 5 | 3 | `0x0305` | 0, 5 |
| 0x12 | 0x34 | `0x3412` | 1, 8 |
| 200 | 7 | `0x07c8` | 20, 0 |

- **IR 13 = `0x20009b28` << 8 | `0x20009b27`.** Both bytes are stored one after the other by the frame parser `sub_08021b9c`
  (`0x08022cea`, `0x08022cf6`), which copies them from a received frame. The sender isn't traced here.
- **The LCD shows only the low byte,** as two decimal digits. The filler stores `b27 ÷ 10` in VP `5083`'s high byte and `b27 % 10` in
  its low byte (`0x08035270`-`0x0803528e`, `sdiv`/`mls` by 10). Data › Other (p16) draws the low half at x 660 and the high half at
  x 730, on the row labelled `NoDis/chgReason`. Which digit is which reason follows the label order only.

### The 18kPV home page grid voltage is IR 12

`trace18k.py` lists only VP `5032` for IR 12, because its same-RAM probe also writes the gate byte `0x20009b25` non-zero. Seeding the
RAM with the gate at 0 (`dwin_vp_trace.run`, `0x200099ee = 2376`, `0x20009a02 = 4999`) gives home VP `5034 = 2376` and `5035 = 4999`, the
same values as `5032`/`5033`. With the gate non-zero both home VPs read 0.

### Real-unit monitoring log (12000XP)

> Source: [real-unit monitoring log](provenance.md#real-unit-monitoring-log). It covers one day
> at about 4-minute samples, on a unit with no generator. The raw IR 14 word is the server's
> `vact` column ×10. This is black-box evidence and doesn't count towards the ratings.

- ✅ **IR 13 (Vgen) reads 0 all day**, as expected with no generator connected.
- ✅ **IR 14 is a flags word on real hardware, not a voltage.** The server shows it as a
  "voltage" of 204.9, 614.5 or 1433.7 V. Those are the words `0x0801`, `0x1801` and `0x3801`.
  - **Bit 11** (the DSP/safety confirmation flag `sub_08035050` tests) is set on every sample.
  - **Bit 10** (generator charging active) is **never** set, which is right with no generator.
  - **Bit 0** is always set; its meaning is open.
  - **Bits 12 and 13** move. Their meaning is **inferred only** (one day, no trace):

  | IR 14 | from | what changed on the unit |
  |---|---|---|
  | `0x1801` (bits 0, 11, 12) | 00:01 | on-grid, SOC 88% |
  | `0x3801` (+ bit 13) | 09:01 | AC charging begins |
  | `0x0801` (bits 12 and 13 cleared) | 09:37 | AC charging stopped: SOC reached 100% |
  | `0x1801` (+ bit 12) | 17:21 | off-grid, SOC dropped to 99% |

  Bit 13 matches AC charging exactly. Bit 12 is set whenever SOC is below 100% and clear at 100%,
  so it may mean the battery isn't full.
- **IR 12 (Vgrid)** reads 239.6-250.2 V. It stays live in the off-grid stretch too (243-247 V),
  so that stretch wasn't a grid outage (see [IR 20-25](IR020_025-EPS-output.md#real-unit-monitoring-log-12000xp)).

### Where the Modbus PDF is wrong

- **IR 14 on the 12000XP:** the firmware puts a flag in bit 10 and tests bit 11, so it isn't a voltage on `ceaa-07xx`; the Modbus PDF
  says T-phase voltage, 0.1 V. Nothing on the HMI or in the manual settles a name.

### Names and terminology

- **`VacR`** (Modbus PDF, "R-phase mains voltage"), HMI `Vgrid` and 12000XP manual "grid voltage" are the same quantity. The per-leg
  values are separate rows on the split-phase 12000XP (`VgridL1N`/`VgridL2N`, IR 193/194), so `Vgrid` is presumably the L1-L2 voltage
  (inferred from the layout, not measured).
- **`VacS`** is the generator voltage (HMI and manual `Vgen`) on the 12000XP. Downstream maps should label it so, as a duplicate of
  IR 121, not "grid L2".
- **`VacT`:** a split-phase unit has no T phase. The firmware reuses the slot.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 12 / 13 / 14 (VacR/S/T):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`grid_r`/`grid_s`/`grid_t`), asserted by `test_safety_cpu_telemetry_reaches_modbus`. Engine read path (regs 12-15 in one read) in [`test_modbus.c`](../../../tests/test_modbus.c).

## History

- 2026-12: IR 13 and 14 were split into one row per meaning. The 12000XP's IR 14 went from conflict to low as `StatusFlags`: the evidence
  didn't change, the conflict was only with the Modbus PDF's name.
- 2026-12: IR 12 on the 6000XP went from low to very high, and IR 13 from medium to high, by ARM-parity rule A (IR 12 also by the
  per-leg rule).
- IR 12 on the 18kPV went from high to very high, once the home-page field was traced to it and matched to the manual's figure.
- 2026-12, **corrected:** IR 13 on the 18kPV was listed as having no LCD field, and rated low. It drives `NoDis/chgReason`.
- IR 13's name on the 12000XP was a conflict until the [rating rules](provenance.md#confidence-scale) let the HMI and manual outvote a
  Modbus PDF meaning that the trace rules out.
- **Corrected:** on the 12000XP, IR 13 was described as an L2 (split-phase leg) voltage and IR 14 as a plain voltage.
