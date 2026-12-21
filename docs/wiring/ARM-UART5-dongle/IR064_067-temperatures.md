# IR 64-67 — temperatures

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | source |
|---|---|---|---|---|
| IR 64 | Tinner | 1 °C (s16) | — | **not served on ceaa-07xx — constant 0** |
| IR 65 | Tradiator1 | 1 °C (s16) | — | USART2 bank `BANK+0x1e`, ÷10 — HMI/manual **`T1`** (I/O board) |
| IR 66 | Tradiator2 | 1 °C (s16) | — | USART2 bank `BANK+0x1c`, ÷10 — HMI/manual **`T2`** (motherboard) |
| IR 67 | Tbat | 1 °C (s16) | — | **not served on ceaa-07xx — constant 0** |

> **18kPV: IR 67 holds the OCP count, and only that.** It is one 16-bit counter of the DSP's
> hardware over-current trips, not a temperature. The 18kPV LCD row `OCP/Grid OnOff Cnt` shows
> **two registers side by side**: the first value is IR 67 (OCP count), the second is IR 14
> (grid on/off count, [IR 12-14](IR012_014-VacR_VacS_VacT.md#18kpv)). The combined label does
> **not** mean the two counts are packed into one register. Each is a separate full u16, traced
> end to end through the ARM and the DSP (2026-12). See [18kPV › DSP source](#dsp-source-ir-67-is-one-16-bit-ocp-trip-counter-2026-12).

## Where the data comes from

**Radiator temps (IR 65/66): the USART2 bank** at `BANK+0x1e`/`+0x1c`
([`docs/33`](../../33-usart2-telemetry-bank.md)). The bank holds them in **0.1 °C,
signed**; the IR getter divides by 10 (signed, truncating toward zero), so the register
is whole °C while the HMI shows the same value to 0.1 °C.

**Tinner (IR 64) and Tbat (IR 67) are constants on this image:** their getter cases
read no RAM (`reads=[]`). This corrects the earlier notes ("not yet traced" /
"likely BMS over CAN1"): there is no source to trace. Battery temperatures that *are*
served come from the BMS as max/min cell temperature on IR 103/104
([`IR081_106-BMS`](IR081_106-BMS.md)).

## Over-temperature warning and fault: who raises them

> **Question:** the 12000XP manual (v1.2.2 p.51) gives limits for these sensors. T1: normal below 87 °C, warning above 87 °C, fault at 95 °C or more. T2: normal below 90 °C, warning above 90 °C, fault at 105 °C or more. Does the **ARM** firmware compare T1/T2 against those limits and raise the matching bits in IR 60-63? The two bits that matter are **W013** (warning bit 13, HMI `OverTempr`, manual "over temperature") and **E025** (fault bit 25, `TemprOverRange` / *Temperature fault*).
>
> **Answer, on all three ARM images: no.** No ARM image compares a temperature with those limits. On every model, W013 and E025 come into the ARM already set, as bits of a word received from another processor, and the ARM only passes them on to IR 60-63. On the 6000XP the ARM can also set E025 itself, but only from a sensor-plausibility check, not from an over-temperature limit. On all three models the ARM uses the temperatures for **fan control**, and the 12000XP and 6000XP also force the fans to full speed when the incoming W013 is set. The limits themselves must be checked on the processor that sends the word. That code is not traced (this pass read only the ARM images).

Method: static disassembly (capstone) of each ARM image; `tools/ramxref.py` for every reader and writer of the temperature RAM and of the fault/warning words; and a linear sweep of each image for compare or move instructions with the limits as immediates (0.1 °C: 870, 900, 920, 950, 1050). The only hits are on 870 and 900, and none of them is a temperature compare: 870 (`0x366`) is one entry of a per-mode constant pair (12000XP `0x08016246`, 6000XP `0x080052f8`), and 900 (`0x384`) closes a 600-900 register-number range check (12000XP `0x0801f2b0`, 6000XP `0x08036392`). A linear sweep can miss code that sits behind data, but the RAM cross-reference does not depend on it. Not checked: limits held in RAM or settings instead of immediates, and the peer processors' own images.

| model (image) | over-temp limit checked on the ARM? | W013 over-temp warning | E025 temperature fault | what the ARM does with the temperatures | confidence |
|---|---|---|---|---|---|
| **12000XP** (ceaa-07xx) | **no** | **relayed.** USART2 bank `+0xd4` bit 13. The classifier `sub_0801a678` keeps bits 10-31 from the frame (`lsr/lsl #10`, `0x0801a69e`), so W013 cannot be ARM-set | **relayed.** USART2 bank `+0xd0` bit 25. The ARM-local mask is `~0xfffdfffe` = bits 0 and 17 only (`0x0801a686`), so E025 cannot be ARM-set | fan demand `sub_080172d0` (`0x0801794a…0x080179a2`): 100 % when T2 ≥ 80.0 °C, T1 ≥ 73.0 °C **or the relayed W013 is set**; 0 once T2 < 70.0 °C and T1 < 63.0 °C | high (static; every reader of the temps and of both words read) |
| **18kPV** (FAAB-1Bxx) | **no** | **no such bit.** Warning bit 13 is `Para no BM set` on this model, and none of the 32 warning bits is an over-temperature warning (see [IR 60-63](IR060_063-FaultCode_WarningCode.md#18kpv)). Warning bits 12-15 are copied from telemetry frame byte `0x24` (`0x08024a04…0x08024a22`) | **relayed.** Fault bits 16-31 are copied from telemetry frame bytes 4-5 (`0x0802486c…0x08024890`; frame = the 40-byte `0x44` frame received into `0x2000952c` by `sub_080245cc`); E025 is frame byte 4 bit 1. The ARM's own writes to the fault word only change byte 0 (bits 0-7) and clear bits 14 and 22 | fan demand `sub_080136f8`: takes the highest of the four temps (`0x20009a14…1a`). At 75.0 °C or more the duty is 30 + 7·(T − 75.0 °C)/2 %. Below 65.1 °C it drops to 0. Load also raises the duty | high (static) |
| **6000XP** (ccaa-xx12xx, 2025-08-06) | **no** | **relayed.** `WarningCode = (A+0x34 & ~0x1ff) \| (B+0xb4 & ~0x3ff) \| (local & 0x3ff)` (`sub_08013674`, `0x080136a4`), so bit 13 can come from either frame, never from the ARM | **relayed, and also ARM-set by a plausibility check.** `FaultCode = (A+0x30 & ~0x20001) \| (B+0xb0 & ~0x20001) \| (local 0x20007108 & 0x02020001)` (`0x08013682`). The local mask includes bit 25. The one local writer of bit 25 is `sub_080143ac` (`0x080145e0…0x080146ea`), described below | fan demand (`0x0801101c…0x08011094`): 100 when T1 or T2 ≥ 84.0 °C **or the relayed W013** (B `+0xb4` bit 13) is set; 0 when both are below 60.0 °C; 30 when either is ≥ 65.0 °C and a second input is below 3000. A ramp in `sub_08010abc` (`0x08010bce…`) works on the hotter of T1/T2 with breakpoints at 65.0, 70.0 and 74.0 °C | high (static) |

A = the 6000XP's USART1 frame at `0x20006e0c` (RX buffer `0x20004e58`, parser `sub_080272f8`). B = its USART2 frame at `0x20006a78` (RX buffer `0x20004af0`, parser `sub_0801fec4`). B fills the same role as the 12000XP's USART2 bank: same `+0x1c`/`+0x1e` temperature offsets, same `ldrsh`/÷10 getter. See [6000XP](#6000xp) below.

**The 6000XP's local E025 is a sensor-plausibility check, not a limit check.** `sub_080143ac` reads both temperature pairs: B `+0x1c`/`+0x1e` (IR 66/65) and A `+0x1c`/`+0x1e` (IR 64/67). It counts toward setting E025 when the readings disagree in a way that suggests a bad sensor (all values 0.1 °C):
- within B's pair: one sensor reads below −10.0 °C while the other reads 10.1 °C or more;
- within A's pair: one sensor reads below −5.0 °C while the other reads 10.1 °C or more;
- across the pairs, using each pair's lower reading: B's below −10.0 °C with A's at 10.1 °C or more; B's at 20.1 °C or more with A's below −5.0 °C; or B's at 10.1 °C or more with A's below −10.0 °C.

E025 is set after 50 consecutive passes that meet one of these conditions (counter `0x200073e4`) and cleared after 50 passes that meet none (`0x200073e6`). This matches the 6000XP manual's second E025 cause, an NTC open circuit, which reads about −25 °C (6000XP manual v1.7.3 p.59). It does not implement the manual's first cause, a temperature above 92 °C (same page), or W013 at above 87 °C (p.56). Those must be checked by the sending processor.

**Manual limits per model** (for comparison; not checked by any ARM):

| model | W013 over temperature | E025 temperature fault | source |
|---|---|---|---|
| 12000XP | T1 above 87 °C, T2 above 90 °C | T1 at 95 °C or more, T2 at 105 °C or more | 12000XP manual v1.2.2 p.51 (Fig 14.13); E025/W013 rows p.74/p.75 give no number |
| 6000XP | NTC above 87 °C | NTC above 92 °C, or NTC open (−25 °C) | 6000XP manual v1.7.3 p.56 (W013), p.59 (E025) |
| 18kPV | — (no such warning) | heat-sink temperature too high, no number given | 18kPV manual v2.4.2 p.84 (*Temperature fault*) |

**What is open.** The sending processors were not read in this pass: the USART2 peer on the 12000XP and the 6000XP, the USART1 peer on the 6000XP, and the 18kPV's telemetry-frame source. Whether one of them enforces the manual's limits, with what hysteresis or debounce, and on which sensor, is untraced. It is the next thing to check: search those images for 870/900/920/950/1050. A dynamic check would also help: seed T1 at 96.0 °C in the RTOS harness and confirm that IR 60-63 stay unchanged on the ARM alone.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv); 6000XP (ccaa-xx12xx) notes in [6000XP](#6000xp).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 64 | Tinner | Internal ring temperature | °C | 1 (signed) | 0 | no | n/a (reads constant 0 on ceaa-07xx) | yes | high (name: LCD `T0` + 18kPV LCD Menu Map p.15 glossary `T0/T1(°C)`: T0 is the test point on the low-voltage board (BDC(L)), + 18kPV manual v2.4.2 p.76 figure, same label and place; the Modbus PDF's `Tinner` internal-ring name is set aside); very high (unit: LCD 0.1 °C, served = that RAM ÷ 10, + the figure's `(°C)` + the Menu Map's °C + Modbus PDF 1 °C). Was medium | no | medium (name and unit rest on the 12000XP analogy + Modbus PDF: served s16 A `+0x1c` = `0x20006e28` ÷ 10 from the USART1 frame; the 6000XP manual gives NTC limits (p.56 W013, p.59 E025) but no reading; see [6000XP](#6000xp)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |
| IR 65 | Tradiator1 | Radiator temperature 1 (HMI `T1`, I/O board) | °C | 1 (signed) | 0 | yes | very high (HMI `T1:` 0.1 °C + 12000XP manual p.51 + Modbus PDF; name: high — wording differs) | yes | high (name: LCD `T1` + 18kPV LCD Menu Map p.15 glossary `T0/T1(°C)`: T1 is the transformer test point (BDC(TF)); the Modbus PDF's `Tradiator1` is set aside); very high (unit: as IR 64). Was medium | no | very high (ARM-parity rule A, kind 4: the ARMs read opposite frame offsets (IR 65 ← 6000XP frame `+0x22` / 12000XP `+0x20`) and the two DSPs swap the same pair the other way, so on both units this IR is the thermistor channel owning over-temperature bits 0/2/4 ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#ir-6566-the-arm-swap-restores-the-same-sensor-role) §5); the 12000XP's rating carried over, name: high — wording differs; the physical sensor on the 6000XP board is not proven); was: medium (name and unit rest on the 12000XP analogy + Modbus PDF: served s16 B `+0x1e` = `0x20006a96` ÷ 10, the 12000XP's T1 layout; the 6000XP manual gives NTC limits (p.56 W013, p.59 E025) but no reading; see [6000XP](#6000xp)) | HMI trace | no | no | no |
| IR 66 | Tradiator2 | Radiator temperature 2 (HMI `T2`, motherboard) | °C | 1 (signed) | 0 | yes | very high (HMI `T2:` 0.1 °C + 12000XP manual p.51 + Modbus PDF; name: high — wording differs) | yes | high (name: LCD `T2` + 18kPV LCD Menu Map p.15 glossary `T2/T3(°C)`: T2 is the inverter-board test point (INV); the Modbus PDF's `Tradiator2` is set aside); very high (unit: as IR 64). Was medium | no | very high (ARM-parity rule A, kind 4: the ARMs read opposite frame offsets (IR 66 ← 6000XP frame `+0x20` / 12000XP `+0x22`) and the two DSPs swap the same pair the other way, so on both units this IR is the thermistor channel owning over-temperature bits 1/3/5 ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#ir-6566-the-arm-swap-restores-the-same-sensor-role) §5); the 12000XP's rating carried over, name: high — wording differs; the physical sensor on the 6000XP board is not proven); was: medium (name and unit rest on the 12000XP analogy + Modbus PDF: served s16 B `+0x1c` = `0x20006a94` ÷ 10, the 12000XP's T2 layout; the 6000XP manual gives NTC limits (p.56 W013, p.59 E025) but no reading; see [6000XP](#6000xp)) | HMI trace | no | no | no |
| IR 67 | Tbat | Battery temperature (Modbus PDF) — **OCP count only** on 18kPV (one u16; the grid on/off count is IR 14) | °C | 1 (signed) | 0 | no | n/a (reads constant 0 on ceaa-07xx) | yes | high (name: LCD `OCP` count, from `0x20009a32` + 18kPV manual v2.4.2 p.76 Data › Other figure, same label and place (also v2.1 p.81, v1.3.0 p.57) (`OCP/Grid OnOff Cnt`: the first of its two values; the second is IR 14); the Modbus PDF's battery-temperature meaning doesn't apply on this image; raw count, no unit. DSP trace (2026-12): one u16 counter of ePWM1 cycle-by-cycle trips, sent whole; not packed with the grid on/off count) | no | medium (live here, unlike the 12000XP: s16 A `+0x1e` = `0x20006e2a` ÷ 10 from the USART1 frame, a temperature by the plausibility check; which sensor, so whether it is the battery temperature, is not traced; see [6000XP](#6000xp)) | HMI trace | no | no | no |

`decimals = 0` because the register itself carries whole degrees; the HMI's 1 dp
comes from the unscaled RAM, which is not reachable over Modbus.

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 64 Tinner | Modbus PDF p.9 | `Tinner` | internal ring temperature, °C |
|  | 18kPV LCD | `T0/T1(°C)` Data › Other (p16), first value | 0.1 °C reading |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.15) | `T0/T1(°C)` (Data › Other figure); Menu Map glossary `T0/T1(°C)` | T0 is the test point on the low-voltage board, BDC(L) |
| IR 65 Tradiator1 | Modbus PDF p.9 | `Tradiator1` | radiator temperature 1, °C |
|  | 12000XP HMI | `T1:` Data › Other, row 7 left | 0.1 °C, signed |
|  | 12000XP manual p.51 | `T1` (Other Tab, Fig 14.13) | I/O-board temperature, highest value; normal below 87 °C, warning above 87, fault at 95 or more |
|  | 18kPV LCD | `T0/T1(°C)` Data › Other (p16), second value | 0.1 °C reading |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.15) | `T0/T1(°C)`; Menu Map glossary | T1 is the transformer test point, BDC(TF) |
| IR 66 Tradiator2 | Modbus PDF p.9 | `Tradiator2` | radiator temperature 2, °C |
|  | 12000XP HMI | `T2:` Data › Other, row 7 right | 0.1 °C, signed |
|  | 12000XP manual p.51 | `T2` (Other Tab, Fig 14.13) | motherboard temperature, highest value; normal below 90 °C, warning above 90, fault at 105 or more |
|  | 18kPV LCD | `T2/T3(°C)` Data › Other (p16), first value | 0.1 °C reading |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.15) | `T2/T3(°C)`; Menu Map glossary | T2 is the inverter (INV) board test point |
| IR 67 Tbat | Modbus PDF p.9 | `Tbat` | battery temperature, °C |
|  | 18kPV LCD | `OCP/Grid OnOff Cnt` Data › Other (p16), first value (the `OCP` half of the label; the `Grid OnOff` half is IR 14) | raw count, u16 |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.15) | `OCP/Grid OnOff Cnt` (figure); Menu Map glossary `OCP/Grid OnOffCnt` | the glossary describes only the on-grid/off-grid switch count, not the OCP value |
| IR 64-67 | 6000XP manual v1.7.3 p.56, p.59 | `Over temperature` (W013) and `Temperature too high` (E025) rows | NTC limits (warning above 87 °C; fault above 92 °C or an open NTC, about −25 °C); no reading of any sensor |
|  | Monitor Center | — | silent (its temperature items, p.9 `Min. Temp` / `Max. Temp`, are battery cell temperatures: IR 103/104) |

| field | description | vs Monitor Center |
|---|---|---|
| IR 64 Tinner | A board temperature in whole °C, signed (the inverter holds it at 0.1 °C; the register truncates). 12000XP: not served (constant 0). 18kPV: the LCD's T0, the low-voltage (BDC) board, so not the Modbus PDF's "internal ring". 6000XP: a temperature from the USART1 frame; which sensor isn't traced. | — (silent) |
| IR 65 Tradiator1 | Power-stage temperature in whole °C, signed. 12000XP: HMI and manual `T1`, the I/O board; 18kPV: LCD `T1`, the transformer (BDC(TF)) point; 6000XP: the thermistor channel in the same role as the 12000XP's (physical sensor not proven). The manual's warning/fault limits aren't checked on the ARM: the over-temperature bits come in already set from another processor. | — (silent) |
| IR 66 Tradiator2 | Power-stage temperature in whole °C, signed. 12000XP: HMI and manual `T2`, the motherboard; 18kPV: LCD `T2`, the inverter board; 6000XP: the same role as the 12000XP's channel (physical sensor not proven). Limits not checked on the ARM, as for IR 65. | — (silent) |
| IR 67 Tbat | Model-dependent. 12000XP: not served (constant 0). 18kPV: not a temperature but the OCP count: one 16-bit counter of the DSP's hardware over-current (cycle-by-cycle) trips, raw, no unit, wraps at 65535. It holds only that count; the grid on/off count printed next to it on the LCD is IR 14. 6000XP: a temperature from the USART1 frame; whether it's the battery's isn't traced. Battery cell temperatures come from the BMS on IR 103/104. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Tinner (IR 64) | name | `Tinner`, internal ring temperature (Modbus PDF p.9) | no row; the Other tab's hidden `T0:` row has no source either | not mentioned | low |
|  | unit / scale | °C, signed (green row, Modbus PDF p.9) | — (`reads=[]`) | — | low |
| Tradiator1 (IR 65) | name | `Tradiator1`, radiator temperature 1 (Modbus PDF p.9) | `T1:` Data › Other, row 7 left | `T1` = I/O-board temperature, highest value (12000XP manual p.51, Fig 14.13) | high (three names for one RAM word) |
|  | unit / scale | °C (1 °C), signed (green row) | 0.1 °C, 1 dp, signed (`45.6°C`, `-12.3°C`); the register is that value ÷10 | °C | very high |
|  | range / thresholds | 0-65535 (as printed) | — | Normal < 87 °C, Warning > 87 °C, Fault ≥ 95 °C (12000XP manual p.51) | medium (12000XP manual only). Not checked on the ARM: W013/E025 are relayed, see [who raises them](#over-temperature-warning-and-fault-who-raises-them) |
| Tradiator2 (IR 66) | name | `Tradiator2`, radiator temperature 2 (Modbus PDF p.9) | `T2:` Data › Other, row 7 right | `T2` = motherboard temperature, highest value (12000XP manual p.51, Fig 14.13) | high |
|  | unit / scale | °C, signed | 0.1 °C, 1 dp, signed; register = ÷10 | °C | very high |
|  | range / thresholds | 0-65535 | — | Normal < 90 °C, Warning > 90 °C, Fault ≥ 105 °C (12000XP manual p.51) | medium (12000XP manual only). Not checked on the ARM, as for T1 |
| Tbat (IR 67) | name | `Tbat`, battery temperature (Modbus PDF p.9) | no row reads a source for it | not mentioned | low |
|  | unit / scale | °C, signed | — (`reads=[]`) | — | low |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 65: `ldrsh [0x2000ce5c+0x1e]` (`0x2000ce7a`), `sdiv` by 10; case 66: `ldrsh [+0x1c]` (`0x2000ce78`), `sdiv` by 10 (probe `0x1234 → 0x01d2`). Cases 64 and 67 read no RAM (probe `0x0000`).
- **HMI end:** Other-tab filler `sub_0800e60a` loads `BANK+0x1e` signed into row `T1:` and `BANK+0x1c` into `T2:`; a negative value is negated and the row switched from fmt 7 to fmt 8 (the minus-sign variant of 0.1 °C).
- **Render check:** seeded `0x2000ce7a = 456`, `0x2000ce78 = -123` (`--reseed`) → `T1: 45.6°C`, `T2: -12.3°C`. Expected IR 65 = 45, IR 66 = -12 (0xFFF4) by the getter's `sdiv` — derived, not read over Modbus in this pass.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 64 68`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 64 | s16 `0x20009a18` ÷ 10 (flag byte `0x20009b2c` read too) | `507C` = RAM (reg × 10) | Data › Other (p16) `T0/T1(°C)`, first value, s16 3.1 digits |
| IR 65 | `0x20009a14` ÷ 10 | `507D` | p16 `T0/T1(°C)`, second value |
| IR 66 | `0x20009a16` ÷ 10 | `507E` | p16 `T2/T3(°C)`, first value |
| IR 67 | u16 `0x20009a32` | `5080` | p16 `OCP/Grid OnOff Cnt`, first value, u16 5.0 |

- **Scale:** the LCD keeps 0.1 °C, while the register serves whole °C. All four IR 64-66 temperatures are live on the 18kPV (IR 64 reads 0 on the 12000XP).
- **IR 67:** it also reads the battery-temperature candidates `0x200099d6` / `0x200098fe` (chosen by bit 1 of `0x200088ed`), but seeding them leaves IR 67 unchanged. Only `0x20009a32` reaches it, and that's the LCD's OCP event counter (the DSP's u16 over-current trip count, [below](#dsp-source-ir-67-is-one-16-bit-ocp-trip-counter-2026-12)). On this image IR 67 is not the battery temperature the Modbus PDF documents. It is rated **high** and 18kPV-traced: v2.7.6 never mentions an OCP counter, but the older revisions' Data › Other figure (18kPV manual v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57) labels `OCP/Grid OnOff Cnt` in the same place as LCD p16. LCD + manual agree, so the Modbus PDF's battery-temperature meaning is set aside on this image ([provenance.md](provenance.md#confidence-scale)).
- **IR 64-66 on the 18kPV, before the Menu Map:** the LCD trace is solid (same RAM, `T0/T1/T2` at 0.1 °C), but the 18kPV manual's own text has no Data › Other description; the only temperature hit is the *Temperature fault* in §12.4 (p.70), which names no sensor.

- **Older 18kPV manual revisions** ([provenance.md](provenance.md#older-18kpv-manual-revisions)): their Data › Other figure (18kPV manual v2.4.2 p.76; also v2.1 p.81 and v1.3.0 p.57, where the degree sign didn't render) labels `T0/T1(°C)` and `T2/T3(°C)` in the same place as LCD p16. That's manual agreement on the **unit**: with the LCD's 0.1 °C (the register is that ÷ 10) and the Modbus PDF's 1 °C, IR 64-66 unit is **very high** (was medium). The name stayed medium then: the manual repeats the LCD's generic `T0`/`T1`/`T2` and no revision says which sensor each one is, so the Modbus PDF's names (internal ring, radiator 1/2) still rest on the Modbus PDF alone. Untraced.

- **18kPV LCD Menu Map (2026-12):** the 18kPV manual links this map from its p.52 QR code, and it counts as part of the manual ([provenance.md](provenance.md#the-18kpv-lcd-menu-map)). Its glossary covers IR 64-66: the p.15 glossary names the sensors: T0 is the low-voltage board BDC(L), T1 the transformer BDC(TF), T2 the inverter (INV) board. That is a manual signal for the **name**, so with the LCD the name is **high**. The Modbus PDF's names (`Tinner`, `Tradiator1/2`) describe different places and are set aside, which caps the name at high.

#### DSP source: IR 67 is one 16-bit OCP trip counter (2026-12)

> **Question:** the LCD label `OCP/Grid OnOff Cnt` names two counts. Does IR 67 hold both, packed
> into one word (for example one count per byte)?
>
> **Answer: no.** IR 67 is one full 16-bit counter, the OCP count. The grid on/off count is a
> separate counter that reaches the dongle as **IR 14**. The LCD prints the two registers next to
> each other under one label.

Images: ARM `FAAB-1Bxx_20240528_App`; DSP `fAAB-xx1C_Para375_20240619` and
`FAAB-xx1C_Para075_20240619` (the DSP pair of the same release, in the private
`lxp-factory/18kpv/dsp-firmware/`). The DSPs were decompiled with Ghidra 12.1.2 + `ghidra-tms320c28x`
([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used) recipe, base `0x80000`,
`SetupF28377D.java CPU1`). DSP addresses are Ghidra's word addresses for that import.

**The path, hop by hop:**

| hop | where | what happens to the value | evidence |
|---|---|---|---|
| DSP counter | word `0x10417` | the DSP's control code tests ePWM1's trip-zone flag register (`0x4093`) for bit 1, the cycle-by-cycle (CBC) trip flag. If it is set, it clears the flag through `0x4097` and adds 1 to `0x10417` (`INC` at `0x84fe1`, in `FUN_00084f95`) | static; Ghidra's reference list for `0x10417` has exactly 3 entries: this one write and two reads |
| DSP frame | tag-5 record, bytes 5–6 | the record builder `FUN_0009717c` (tag 5) sends `0x10417` as big-endian high byte then low byte (the two reads, `0x976c4`/`0x976cc`). The same record carries the grid on/off count `0x1043b` in bytes 3–4 | static |
| ARM RAM | u16 `0x20009a32` | the frame parser `sub_08021b9c` stores bytes 5–6 as `hi*256 + lo` (`0x080229f4`), and bytes 3–4 into `0x20009a34` (IR 14) | **dynamic**: the parser emulated in Unicorn with a numbered frame. Tag 5 puts bytes 5/6 in `0x20009a32` and 3/4 in `0x20009a34`; tag values 0–4 and 6–7 (the ones tried) touch neither |
| IR 67 / LCD | IR 67; VP `5080` | served and shown as that u16, unchanged | trace18k (above) |

**What the count means:**
- It counts **ePWM1 cycle-by-cycle trip events**. ePWM1's trip setup (`FUN_000992ad`) enables the
  CBC trip inputs TZ1–TZ3 and sets the trip action to force both outputs low. A cycle-by-cycle trip
  is the usual pulse-by-pulse hardware current limit, which fits the label `OCP`. Which comparator
  or board signal drives TZ1–TZ3 is **not traced**, so "over-current" rests on the label and the
  trip type.
- It goes up by at most 1 per pass of the control routine that checks the flag. So it counts passes
  that found a trip latched, not separate fault episodes: one long over-current burst can add many.
- **No code clears it or writes any other value.** It is a free-running u16, wrapping 65535 → 0. It
  presumably starts at 0 when the DSP boots (C start-up zeroing, not checked), so it is a count since
  the last DSP reset, not a lifetime total.
- The same check also feeds a second, separate counter (`0x1034e`) that sets a flag bit (`0x80` of
  `0x10349`) after 10,000 trips and starts again. Nothing shows that one on the dongle.
- **Para075 matches Para375**: same increment on the same flag and the same tag-5 layout. The two
  images differ byte-wise, but these routines decompile alike.

**Where packing *does* exist, so it isn't confused with IR 67:** the DSP's own event-log records
(`FUN_00093861` and its neighbours, written through `FUN_0009b9af`) pack a counter into a high byte
over a state byte (`0x10428`): the grid on/off count `0x1043b` in one record type, another counter
(`0x10418`) in another. Neither the ARM nor the dongle reads those records as IR 14 or IR 67. The
dongle registers carry the counters whole.

**Rating:** unchanged at **high**. The DSP trace is firmware evidence. It confirms the LCD + manual
reading (one count, the OCP one) and rules out packing, but it doesn't change the rating signals
([provenance.md](provenance.md#confidence-scale)).

### 6000XP

> Image `ccaa-xx12xx_comm_250806` (monolithic, vectors at `0x08000000`; flat md5 `b7935ab74339cdff8e984a276c377974`), from the private `lxp-factory/6000xp/`. Static read when written. **Update (2026-12):** `tools/reg_ram_trace.py` now runs the 6000XP getter in the emulator, and it confirms the getter rows below: IR 64-67 read `0x20006e28`, `0x20006a96`, `0x20006a94` and `0x20006e2a`, each ÷ 10 (see [6000XP serving](#6000xp-serving-ccaa-xx12xx)). The rest of this section is still static only.

**IR getter.** `sub_08035088(reg)` is the same if-chain as the 12000XP's `sub_0801deec`. Its case targets were found by walking the `subs r0,#n; beq` chain:

| reg | case target | source | served |
|---|---|---|---|
| IR 64 | `0x0803591c` | s16 A `+0x1c` = `0x20006e28` | ÷ 10 (signed) |
| IR 65 | `0x0803592c` | s16 B `+0x1e` = `0x20006a96` | ÷ 10 |
| IR 66 | `0x0803593c` | s16 B `+0x1c` = `0x20006a94` | ÷ 10 |
| IR 67 | `0x0803594c` | s16 A `+0x1e` = `0x20006e2a` | ÷ 10 |

- **IR 65/66** come from **B**, the USART2 frame `0x20006a78`: parser `sub_0801fec4` reads the USART2 RX buffer `0x20004af0` and does `strh +0x1c/+0x1e`. That is the 12000XP's layout too: bank `+0x1e` → IR 65, `+0x1c` → IR 66, both ÷10.
  ⚠️ **But not on the wire** ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md) §2, `tools/tag49_map.py`, dynamic on both images): the 6000XP stores tag 0's frame word `+0x20` into `+0x1c` (IR 66) and `+0x22` into `+0x1e` (IR 65). The 12000XP's parser does the reverse (`+0x20` → IR 65, `+0x22` → IR 66). The DSPs swap them as well ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md) §5, Ghidra): on both models IR 65 ends up as the thermistor channel that owns over-temperature bits 0/2/4 and IR 66 the one with bits 1/3/5, so the two swaps cancel. That is the same sensor *role*; which physical sensor it is on each board is not proven (the thresholds differ: 75/81 °C vs 95/105 °C on the 12000XP, 87/95 °C for both channels on the 6000XP).
- **IR 64 and IR 67 are live here**, unlike the 12000XP, where both are constant 0. They come from **A**, a second frame `0x20006e0c` that `sub_080272f8` parses from the USART1 RX buffer `0x20004e58`. On the 12000XP, USART1 is not brought up ([ARM-USART1](../ARM-USART1-open.md)), so this is a 6000XP-only link.
  - The plausibility check above handles A's pair just like B's, so both words are temperatures.
  - Which sensor each one is, and so whether IR 67 really is a battery temperature here, is **not traced**.
  - The USART1 peer is unidentified. A hint: the USART1 receive task `sub_08027902` also sets and clears the ARM-local E017 (shown as `ComLossMppt` on the 12000XP HMI). That suggests the MPPT controller, but this is an inference, not proven.
- **Confidence:** the register-to-RAM mapping is high (static getter read, same pattern as the 12000XP's proven getter). Names and units are medium: they rest on the 12000XP analogy and the Modbus PDF only, because the 6000XP's HMI strings are not in the com image ([`docs/12`](../../12-6000xp.md#the-hmi-strings-are-not-in-the-com-mcu-firmware)), so no screen label can be tied to them.

### Terminology / discrepancies

- **Three names per sensor:** Modbus PDF `Tradiator1` = HMI `T1` = manual "I/O board temperature"; Modbus PDF `Tradiator2` = HMI `T2` = manual "motherboard temperature". The link is the shared RAM word, not the wording — the manual never says "radiator".
- **Not IR 108:** the Modbus PDF's IR 108 is *also* named `T1` ("12K BT temperature") but is a dormant constant on this image ([`IR108_112`](IR108_112-aux-temps-dormant.md)). Key HMI `T1`/`T2` to IR 65/66.
- **Resolution loss:** the inverter has the temperature at 0.1 °C; Modbus truncates to whole °C (toward zero, so −0.9 °C reads 0).
- The Modbus PDF's range column (0-65535) contradicts its own "signed" marking; treat as s16.
- **Thresholds (12000XP):** the ARM doesn't check the 12000XP manual's T1/T2 warning/fault limits (p.51). `tools/ramxref.py` on `0x2000ce7a`/`0x2000ce78` finds four users: the IR getter, the Other-tab filler, the bank writer `sub_08025ab8`, and `sub_080172d0`. That last one is a fan-speed hysteresis (static read, `0x0801794a…0x080179a2`): it writes 100 to two fan-demand bytes when T2 ≥ 80.0 °C or T1 ≥ 73.0 °C (or bank `+0xd4` bit 13 is set), and 0 once T2 < 70.0 °C and T1 < 63.0 °C. Those are not the manual's 87/90/95/105 °C, so the warning/fault limits live elsewhere (DSP/safety side) and stay medium (manual only). **Extended (2026-12):** the over-temperature bits themselves (W013/E025) are relayed on every model, and the 18kPV and 6000XP ARM don't check the limits either. See [who raises them](#over-temperature-warning-and-fault-who-raises-them).
- **18kPV `OCP/Grid OnOff Cnt` is two registers, not one.** The LCD label (and the 18kPV manual's figure) joins two names because the row shows two values: **IR 67 = OCP count**, **IR 14 = grid on/off count**. Each is a whole u16. Don't decode IR 67 as a packed pair, and don't map the grid on/off count to IR 67 ([DSP source](#dsp-source-ir-67-is-one-16-bit-ocp-trip-counter-2026-12)).
- Earlier "range 0-65535" in this file's top table dropped; earlier "Tbat likely BMS/CAN1" and "Tinner not yet traced" corrected to *constant 0*.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 65 / 66 (Tradiator1/2):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`t_rad1`/`t_rad2`, **served /10**), asserted by `test_safety_cpu_telemetry_reaches_modbus`.
- **IR 64 (Tinner) / IR 67 (Tbat):** _No automated test exercises these registers yet_ — they read constant 0 on ceaa-07xx (getter `reads=[]`); a dormant-parity test like IR 108-112's would pin that.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 64 | Tinner | u16 `0x20006e28` ÷ 10 | — | see the confidence cell |
| IR 65 | Tradiator1 | u16 `0x20006a96` ÷ 10 | — | see the confidence cell |
| IR 66 | Tradiator2 | u16 `0x20006a94` ÷ 10 | — | see the confidence cell |
| IR 67 | Tbat | u16 `0x20006e2a` ÷ 10 | — | see the confidence cell |
