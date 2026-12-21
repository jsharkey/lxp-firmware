# IR 12-14 — VacR / VacS / VacT (grid voltage)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | bank offset |
|---|---|---|---|---|
| IR 12 | VacR (grid, `Vgrid`) | 0.1 V | 0-65535 | `BANK+0x20` |
| IR 13 | VacS | 0.1 V | 0-65535 | `BANK+0x28` — on the 12000XP this is the word the HMI shows as **`Vgen`** (generator voltage); same RAM as IR 121 |
| IR 14 | VacT | (spec 0.1 V) | 0-65535 | `BANK+0xb6` **with bit 10 overwritten** by the ARM gen-charge-active flag — a status/flags word on this image, not a voltage (see below) |

> **18kPV: IR 14 holds the grid on/off count, and only that.** It is one 16-bit counter that goes up
> each time the DSP's operating state switches between grid-tied and off-grid. The 18kPV LCD row
> `OCP/Grid OnOff Cnt` shows **two registers side by side**: the first value is IR 67 (OCP count,
> [IR 64-67](IR064_067-temperatures.md#dsp-source-ir-67-is-one-16-bit-ocp-trip-counter-2026-12)),
> the second is IR 14. Neither register packs both counts. See [18kPV › DSP source](#dsp-source-ir-14-is-one-16-bit-grid-onoff-counter-2026-12).

## Where the data comes from

**The USART2 bank — the safety CPU's own grid-voltage measurement**, relayed to
the ARM over USART2 at the offsets above
([`docs/33`](../../33-usart2-telemetry-bank.md),
[`docs/wiring/ARM-USART2`](../../wiring/ARM-USART2-safety.md)). Not DSP-relayed; the safety
CPU samples the grid independently ([`docs/29`](../../29-safety-cpu.md)). IR 13's
offset `BANK+0x28` is also read for generator voltage (IR 121).

> **Corrections from the provenance trace (ceaa-07xx):**
> - **IR 13 is not an L2 / split-phase leg voltage on this image.** The HMI's
>   `VgridL1N`/`VgridL2N` rows come from `BANK+0x2c`/`+0x2e` (served as IR 193/194);
>   `BANK+0x28` is rendered only as **`Vgen`** (Data › Grid) and as the voltage under the
>   generator icon on the overview. So IR 13 == IR 121 == generator-port voltage.
> - **IR 14 is not a plain voltage on this image.** The getter serves `BANK+0xb6` with
>   bit 10 replaced by `0x2000d9ca` bit 3 (generator-charge-active, docs/18 / HR194-198),
>   and the gen-charge logic `sub_08035050` tests `BANK+0xb6` **bit 11** as a DSP/safety
>   confirmation flag. Nothing on the HMI renders it. Treat IR 14 as a status word on the
>   12000XP (meaning of the other bits open); a 3-phase "T" voltage does not exist on a
>   split-phase unit.


## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| IR 12 | VacR | Grid voltage | V | 0.1 | 1 | yes | very high (HMI `Vgrid` 0.1 V + 12000XP manual p.50 + Modbus PDF p.8) | yes | very high (LCD `Vgrid` 0.1 V, and home VP `5034` 0.1 V proven to carry IR 12 + 18kPV manual p.30 home figure grid voltage `237.6V` + Modbus PDF p.8) | yes (per-leg rule: IR 193 + IR 194 (`Grid1`/`Grid2 Voltage`, LCD area 8, 6000XP manual p.38) equal IR 12 within 0.42% on the real-unit captures (`tools/parity6k.py legs`)) | very high (ARM-parity rule A, kind 1: both `0x49` tag parsers store it from tag 2 `+0x17` (BE16) and both getters apply the same transform (`tools/tag49_map.py`); and per-leg rule: IR 193 + IR 194 (`Grid1`/`Grid2 Voltage`, LCD area 8, 6000XP manual p.38) equal IR 12 within 0.42% on the real-unit captures (`tools/parity6k.py legs`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x20006a98` raw; the 6000XP manual's LCD lists per-leg `Grid1`/`Grid2 Voltage` only (p.38 area 8), not the line voltage; 6000XP panel photo 2: `GRIDA` `234 V`) | HMI trace | yes (area 6, grid V (grid branch)) | yes (grid V, VP `5034`) | no |
| IR 13 | VacS | **Generator voltage** on 12000XP (Modbus PDF: S-phase mains voltage) | V | 0.1 | 1 | yes | high (name: HMI `Vgen` + 12000XP manual p.50 generator voltage agree; the Modbus PDF's S-phase meaning does not apply, resolved by the trace); very high (unit: HMI 0.1 V + 12000XP manual + Modbus PDF) | no | high (low byte, name: LCD Data › Other `NoDis/chgReason`, from the same byte `0x20009b27`, split into two decimal digits + 18kPV manual v2.4.2 p.76 Data › Other figure, same label and place; the Modbus PDF's VacS meaning doesn't apply on this image; raw reason codes, not decoded); the high byte (`0x20009b28`) reaches no LCD field. Was low | no | high (ARM-parity rule A, kind 1: both `0x49` tag parsers store it from tag 2 `+0x23` (BE16) and both getters apply the same transform (`tools/tag49_map.py`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: medium (generator voltage, as on the 12000XP: served from u16 `0x20006aa0`, the same RAM as IR 121 (firmware trace), and 6000XP manual p.38 LCD area 8 cycles `Gen1/Gen2 Voltage`; the Modbus PDF's S-phase meaning does not apply; LCD trace: the area 8 Gen1/Gen2 V pages show IR 195/196, not this RAM, which no LCD page follows) | HMI trace | yes (area 6, V in the generator branch: the same RAM as IR 121) | no | no (LCD trace: the area 8 Gen1/Gen2 V pages show IR 195/196, not this RAM) |
| IR 14 | VacT | T-phase mains voltage (Modbus PDF) — **status/flags word** on 12000XP — **grid on/off count only** on 18kPV (one u16; the OCP count is IR 67) | — | 1 | 0 | no | conflict (firmware uses it as a flags word; Modbus PDF says T-phase voltage; no HMI row, 12000XP manual silent) | yes | high (name: LCD `Grid OnOff Cnt`, a count + 18kPV manual v2.4.2 p.76 Data › Other figure, same label and place (also v2.1 p.81, v1.3.0 p.57) (`OCP/Grid OnOff Cnt`: the second of its two values; the first is IR 67); the Modbus PDF's VacT meaning doesn't apply on this image; raw count, no unit. DSP trace (2026-12): one u16 counter of grid-tied ↔ off-grid state changes, sent whole; not packed with the OCP count) | no | low (Modbus PDF only: served from u16 `0x20006b0e` + u16 `0x200072ce`; the 12000XP uses this slot as a flags word, the 18kPV as a grid on/off count; the 6000XP's use is not traced) | HMI trace | no | no | no |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| IR 12 VacR | Grid voltage (L1-L2 on these split-phase units), 0.1 V per count, 1 dp. On the 12000XP it is the safety CPU's own grid sample; the 6000XP serves the same value (its LCD shows only the per-leg IR 193/194). | corrects: the glossaries call `Vacr` the voltage of the AC output; on these models it is the grid-port voltage (`Vgrid`), and the backup output is IR 20 |
| IR 13 VacS | Not an S-phase voltage on these models. 12000XP and 6000XP: the generator-port voltage, 0.1 V, 1 dp (the same RAM as IR 121). 18kPV: a packed byte pair; the low byte is the no-discharge / no-charge reason shown as two digits on the LCD (codes not decoded), the high byte reaches no screen. | narrows: `GenVolt` is this register's meaning on the 12000XP and 6000XP only; which register the site reads (IR 13 or IR 121) isn't known |
| IR 14 VacT | Not a T-phase voltage on these models. 12000XP: a status word with bit 10 = generator charging active (set by the ARM) and bit 11 a confirmation flag the generator-charge logic tests; the other bits aren't traced. 18kPV: a count of grid on/off switches (the DSP's state moving between grid-tied and off-grid, either way), one u16, raw, wraps at 65535. It holds only that count; the OCP count printed next to it on the LCD is IR 67. 6000XP: served, not traced. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| VacR (IR 12) | name | `VacR`, R-phase mains voltage (Modbus PDF p.8) | `Vgrid:` Data › Grid p1 row 1; overview area (6), voltage under the pylon icon (grid branch) | `Vgrid` grid voltage (12000XP manual p.50, Fig 14.9); Table 14.1 area 6 "grid and generator information" (12000XP manual p.44, Fig 14.2) | very high (wording differs, see Terminology) |
|  | unit / scale | 0.1 V, 0-65535 | 0.1 V, 1 dp on both Data › Grid (`240.5V`) and overview (`240.5V`) | V (12000XP manual Fig 14.9 `0.0V`) | very high |
| VacS (IR 13) | name | `VacS`, S-phase mains voltage (Modbus PDF p.8) | same RAM renders as **`Vgen:`** (Data › Grid p1) and as the overview area-6 voltage when the AC source is the generator (IR 77 bit 0 = 1, generator icon) | `Vgen` generator voltage (12000XP manual p.50, Fig 14.9) | **high** — HMI + 12000XP manual agree on generator voltage and the trace ties the register to that RAM, so the Modbus PDF's grid S-phase meaning is resolved as not applying to the 12000XP; the Modbus PDF name is kept as the key (was conflict before the provenance.md rule change) |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`237.8V`) on both screens | V | very high |
| VacT (IR 14) | name | `VacT`, T-phase mains voltage (Modbus PDF p.8) | not rendered on any screen | not mentioned | conflict (firmware uses it as flags) |
|  | unit / scale | 0.1 V | — | — | conflict: getter injects a flag into bit 10 and firmware tests bit 11 — not a voltage on ceaa-07xx |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 12 reads `0x2000ce7c` (bank `0x2000ce5c+0x20`) raw; case 13 reads `0x2000ce84` (`+0x28`) raw — the same instruction pattern case 121 uses; case 14 (`0x0801e576`) reads `+0xb6` then `bfi` bit 10 := `(0x2000d9ca & 0xff) >> 3 & 1`.
- **HMI end:** Grid-tab table (filler `sub_0800e1e0`): `Vgrid:` ← `0x2000ce7c`, `Vgen:` ← `0x2000ce84`, `VgridL1N:`/`VgridL2N:` ← `0x2000ce88`/`ce8a` (IR 193/194, not IR 13), all raw, fmt 0 (0.1 V). Overview area 6 `sub_0800b51c`: if `0x2000d0e6` (IR 77) bit 0 clear → prints `+0x20` as `ddd.dV` with the grid icon; if set → prints `+0x28` with the generator icon.
- **`BANK+0xb6` usage:** `sub_08035050` (gen-charge stop gate) tests `ubfx #11` on it at `0x080350be`/`0x080351c0` — flag semantics, not a measurement.
- **Render check** (seeds injected at draw-function entry, since telemetry is recomputed): `ce7c=2405`, `ce84=2378`, `ce88=1201`, `ce8a=1204` → Data › Grid `Vgrid: 240.5V`, `Vgen: 237.8V`, `VgridL1N: 120.1V`, `VgridL2N: 120.4V`; overview `240.5V` (IR 77=0, pylon icon) and `237.8V` (IR 77=1, generator icon).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 12 15`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 12 | u16 `0x200099ee` | `5032`; home `5034` (copy, gated) | Data › Grid (p14) `Vgrid`, u16 4.1 digits `V`; home (p8) beside the pylon, u16 3.1 `V` |
| IR 13 | low byte `0x20009b27`, high byte `0x20009b28` | `5083` (low byte only, split into decimal digits) | Data › Other (p16) `NoDis/chgReason`: first value (x 660) = low byte % 10, second value (x 730) = low byte ÷ 10, u8 5.0 each |
| IR 14 | u16 `0x20009a34` | `5081` | Data › Other (p16) `OCP/Grid OnOff Cnt`, **second** value (x 436; the first, VP `5080`, is the OCP count), u16 5.0 |

On the 18kPV, IR 14 is a grid on/off event counter. The Modbus PDF calls it the T-phase voltage, and on the 12000XP it is a status/flags word.

#### DSP source: IR 14 is one 16-bit grid on/off counter (2026-12)

Same images and method as the IR 67 trace ([IR 64-67](IR064_067-temperatures.md#dsp-source-ir-67-is-one-16-bit-ocp-trip-counter-2026-12),
which also covers the DSP setup). DSP addresses are Ghidra word addresses for `fAAB-xx1C_Para375_20240619`; `FAAB-xx1C_Para075_20240619` matches.

| hop | where | what happens to the value | evidence |
|---|---|---|---|
| DSP counter | word `0x1043b` | adds 1 (`INC` at `0x91566`, in `FUN_00090976`) when the state byte `0x10428` and a second state byte `0x10429` (by its use, the previous state; inferred) disagree on being in a grid-tied state (bit 7 or bit 6 set in one, both clear in the other) | static; the only write in Ghidra's reference list for `0x1043b` |
| DSP frame | tag-5 record, bytes 3–4 | the record builder `FUN_0009717c` sends it big-endian (`0x976b6`/`0x976bd`) | static |
| ARM RAM | u16 `0x20009a34` | the parser `sub_08021b9c` stores `hi*256 + lo` (`0x080229d2`) | **dynamic** (Unicorn, numbered frame: tag 5 bytes 3/4 → `0x20009a34`) |
| IR 14 / LCD | IR 14; VP `5081` | served and shown as that u16, unchanged | trace18k (above) |

- **No code clears it.** It is a free-running u16 that wraps 65535 → 0 and presumably starts at 0 when the DSP boots
  (not checked), so it counts since the last DSP reset. One full off-grid-and-back cycle adds 2.
- Which state codes bits 6 and 7 of `0x10428` stand for isn't decoded here. "Grid-tied" follows the label (`Grid OnOff`)
  and the manual's glossary (switches between on-grid and off-grid), not a decoded state table.
- **The DSP's event log packs it; the dongle doesn't.** One DSP event-log record type (`FUN_00093861`) stores
  `0x1043b` in a high byte over the state byte `0x10428`. That record doesn't reach IR 14. IR 14 is the whole counter.
- **Rating:** unchanged at **high**. The DSP trace confirms the LCD + manual reading and rules out packing.


**Home-page grid voltage (deeper trace, this pass).** `trace18k.py` lists only VP `5032` for IR 12,
because its same-RAM probe also writes the gate byte `0x20009b25` non-zero. Seeding the RAM with the
gate at 0 (`dwin_vp_trace.run`, `0x200099ee = 2376`, `0x20009a02 = 4999`) gives home VP `5034 = 2376`
and `5035 = 4999`, the same values as `5032`/`5033`; with the gate non-zero both home VPs read 0. So
the home page's grid voltage (u16 3.1 `V`, beside the pylon) is IR 12.

**18kPV rating.** The 18kPV manual does not describe the Data pages, but its home-screen figure
(18kPV manual p.30, "Parallel Information Display") shows the grid block as `237.6V` over `49.99Hz`
beside the pylon. That is the home field just traced, in the same 0.1 V format: LCD + 18kPV manual
+ Modbus PDF (`VacR`, 0.1 V) agree, **very high** (was high). The figure comes from an LCD build whose
layout differs a little from V18 (V18 puts the Hz above the V), so the match is by block and format.
IR 13 is not a voltage on the 18kPV (corrects the earlier "no LCD field, low", 2026-12; see below). IR 14 is the grid on/off counter, rated **high** and 18kPV-traced. v2.7.6's text is
silent on it (searched: on/off count, OCP), but the older revisions' Data › Other figure (18kPV manual
v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57) labels `OCP/Grid OnOff Cnt` in the same place as LCD p16.
LCD + manual agree, so the Modbus PDF's `VacT` meaning is set aside on this image
([provenance.md](provenance.md#confidence-scale)). The value is a raw count, rendered u16 5.0.

**IR 13 on the 18kPV: the no-discharge / no-charge reason (found 2026-12).** `trace18k.py ir 13 14 --follow`
lists VP `5083` as following byte `0x20009b27`. Seeding the two bytes alone (bank serializer and telemetry
filler `sub_08033d4c`, emulated):

| `0x20009b27` | `0x20009b28` | IR 13 | VP `5083` (hi, lo) |
|---|---|---|---|
| 1 | 0 | `0x0001` | 0, 1 |
| 0 | 1 | `0x0100` | 0, 0 |
| 5 | 3 | `0x0305` | 0, 5 |
| 0x12 | 0x34 | `0x3412` | 1, 8 |
| 200 | 7 | `0x07c8` | 20, 0 |

- **IR 13 = `0x20009b28` << 8 | `0x20009b27`.** Both bytes are stored one after the other by the frame
  parser `sub_08021b9c` (`0x08022cea`, `0x08022cf6`), which copies them from a received frame (the peer
  isn't traced here).
- **The LCD shows only the low byte**, as two decimal digits: the filler stores `b27 ÷ 10` in VP
  `5083`'s high byte and `b27 % 10` in its low byte (`0x08035270`-`0x0803528e`, `sdiv`/`mls` by 10).
  Data › Other (p16) draws the low half at x 660 and the high half at x 730, on the row labelled
  `NoDis/chgReason`. So, reading the label left to right, the no-discharge reason is the units digit and
  the no-charge reason the tens digit. That pairing follows the label order only; what each code means
  isn't decoded.
- **18kPV manual:** the older revisions' Data › Other figure (18kPV manual v2.4.2 p.76) labels
  `NoDis/chgReason` in the same place as LCD p16, as for IR 14 (`OCP/Grid OnOff Cnt`) and IR 21/22
  (`ExitReason1/2`). LCD + manual agree, so the Modbus PDF's VacS meaning is set aside on this image
  ([provenance.md](provenance.md#confidence-scale)): **high** for the low byte, 18kPV-traced. The high
  byte reaches no LCD field and has no meaning yet.

### Real-unit monitoring log (12000XP)

> Source: [real-unit monitoring log](provenance.md#real-unit-monitoring-log). It covers one day
> at about 4-minute samples, on a unit with no generator. The raw IR 14 word is the server's
> `vact` column ×10. This is black-box evidence: it doesn't change the ratings above.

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

### Terminology / discrepancies

- Modbus PDF `VacR` "R-phase mains voltage" vs HMI `Vgrid` vs 12000XP manual "grid voltage" — same quantity. On the split-phase 12000XP the per-leg values are separate rows (`VgridL1N`/`VgridL2N`, IR 193/194), so `Vgrid` is presumably the L1-L2 voltage — inferred from the layout, not measured.
- Modbus PDF `VacS` vs HMI/12000XP manual `Vgen` — **meaning differs on this model**; downstream maps for the 12000XP should label IR 13 as generator voltage (duplicate of IR 121), not "grid L2".
- Modbus PDF `VacT` — no T phase on a split-phase unit; firmware repurposes the slot as a flags word.
- **18kPV `OCP/Grid OnOff Cnt` is two registers, not one.** The LCD label (and the 18kPV manual's figure) joins two names because the row shows two values: **IR 67 = OCP count**, **IR 14 = grid on/off count**. Each is a whole u16. Don't decode IR 14 as a packed pair, and don't look for the OCP count in it ([DSP source](#dsp-source-ir-14-is-one-16-bit-grid-onoff-counter-2026-12)).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 12 / 13 / 14 (VacR/S/T):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`grid_r`/`grid_s`/`grid_t`), asserted by `test_safety_cpu_telemetry_reaches_modbus`. Engine read path (regs 12-15 in one read) in [`test_modbus.c`](../../../tests/test_modbus.c).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 12 | VacR | u16 `0x20006a98` raw | — | the 6000XP manual's LCD lists per-leg `Grid1`/`Grid2 Voltage` only (p.38 area 8), not the line voltage |
| IR 13 | VacS | u16 `0x20006aa0` raw | — | see the confidence cell |
| IR 14 | VacT | u16 `0x20006b0e` + u16 `0x200072ce` | — | the 12000XP uses this slot as a flags word, the 18kPV as a grid on/off count; the 6000XP's use is not traced |
