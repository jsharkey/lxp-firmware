# IR 108-112 — auxiliary temperatures (dormant on ceaa-07xx)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md). Modbus-PDF-only (`idx`) group documented under T26.

| reg | name | unit | note |
|---|---|---|---|
| IR 108 | T1 | 0.1 °C | "12K BT" auxiliary temperature (Modbus PDF name) |
| IR 109-112 | T2-T5 | 0.1 °C | named in the Modbus PDF but marked reserved |

The tail of the IR 81-112 **BMS block**. IR 108 is the Modbus PDF's "T1 / 12K BT"
auxiliary temperature; IR 109-112 are its `T2`-`T5`, all marked reserved.
(Earlier text called IR 109-112 unnamed; the Modbus PDF does name them, p.11.)

## Classification / provenance — dormant

**These read `0` and have no observed source on ceaa-07xx** (empirically verified,
T26). Booting the RTOS harness on the factory image and reading IR 104-120 returns
`0` for IR 108-112, and feeding a USART2 safety frame does not move them (they are not
in the safety-CPU getter sweep, [`docs/33`](../../33-usart2-telemetry-bank.md) /
`SAFETY_TELEMETRY`). The BMS pack temperatures the firmware *does* serve are the max/min cell
temperatures on IR 103/104 (`0x2000c546`/`0x2000c548`, the same RAM as the HMI's
`Tcellmax`/`Tcellmin` rows) — **not** IR 105 or IR 67 as an earlier version of this
note said: the IR 105 getter reads the USART2 bank `+0x0c` ÷10 (no BMS writer), and
IR 67 (Tbat) is a constant 0 on this image (getter `reads=[]`, see
[`IR064_067-temperatures`](IR064_067-temperatures.md)). In our firmware `IR_T1` (108)
is referenced nowhere outside the register map, and the factory leaves it `0` as well. So IR 108-112
are **dormant placeholders** on this image (the "12K BT" sensor is not wired on the
12000XP build); they are not a parity gap.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (12000XP); FAAB-1Bxx (18kPV, see [18kPV](#18kpv)).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 108 | T1 | 12K BT temperature (aux) | °C | 0.1 | 1 | no | n/a (Modbus PDF only; reads constant 0 on ceaa-07xx) | yes | high (name: LCD `T3` + 18kPV LCD Menu Map p.15 glossary `T2/T3(°C)`: T3 is the DC high-voltage board test point (BDC(H)); the Modbus PDF's `T1` "12K BT" is set aside); very high (unit: LCD 0.1 °C, same RAM `0x20009a1a`, + the figure's `(°C)` + the Menu Map's °C + Modbus PDF 0.1 °C). Was medium | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |
| IR 109 | T2 | reserved | °C | 0.1 | 1 | no | n/a (Modbus PDF only; reads constant 0 on ceaa-07xx) | no | n/a (Modbus PDF only; not served: reads 0) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |
| IR 110 | T3 | reserved | °C | 0.1 | 1 | no | n/a (Modbus PDF only; reads constant 0 on ceaa-07xx) | no | n/a (Modbus PDF only; not served: reads 0) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |
| IR 111 | T4 | reserved | °C | 0.1 | 1 | no | n/a (Modbus PDF only; reads constant 0 on ceaa-07xx) | no | n/a (Modbus PDF only; not served: reads 0) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |
| IR 112 | T5 | reserved | °C | 0.1 | 1 | no | n/a (Modbus PDF only; reads constant 0 on ceaa-07xx) | no | n/a (Modbus PDF only; not served: reads 0) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 108 T1 | Modbus PDF p.11 | `T1` | "12K BT" temperature, 0.1 °C |
|  | 18kPV LCD | `T3` Data › Other (p16), second value of `T2/T3(°C)` | 0.1 °C, 1 dp |
|  | 18kPV manual v2.4.2 p.76 (Data › Other figure); LCD Menu Map p.15 | `T2/T3(°C)` | T3 is the temperature test point on the DC high-voltage board (BDC(H)), in °C |
|  | others | — | silent (no 12000XP/6000XP screen or manual entry; Monitor Center Overview silent) |
| IR 109-112 T2-T5 | Modbus PDF p.11 | `T2` … `T5` | reserved, 0.1 °C |

| field | description | vs Monitor Center |
|---|---|---|
| IR 108 T1 | 18kPV only: the T3 temperature test point on the DC high-voltage (BDC(H)) board, signed 0.1 °C, served raw. Constant 0 on the 12000XP and 6000XP (no sensor read). The Modbus PDF's `T1` "12K BT" name doesn't match the LCD and is set aside; not the HMI `T1` row (that is IR 65). | — (silent) |
| IR 109 T2 | not served on any model (reads 0); Modbus PDF meaning: reserved temperature slot, 0.1 °C | — (silent) |
| IR 110 T3 | not served on any model (reads 0); Modbus PDF meaning: reserved temperature slot, 0.1 °C | — (silent) |
| IR 111 T4 | not served on any model (reads 0); Modbus PDF meaning: reserved temperature slot, 0.1 °C | — (silent) |
| IR 112 T5 | not served on any model (reads 0); Modbus PDF meaning: reserved temperature slot, 0.1 °C | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| T1 (IR 108) | name | `T1`, "12K BT temperature" (Modbus PDF p.11) | no row reads it. **Not** the HMI's Data › Other `T1:` row — that one is IR 65 (see [`IR064_067`](IR064_067-temperatures.md)) | not mentioned (the 12000XP manual's `T1`, p.51, is the Other-tab I/O-board temperature = IR 65) | low |
|  | unit / scale | 0.1 °C; not marked signed (no green background) | — (getter `reads=[]`, constant 0) | — | low |
| T2-T5 (IR 109-112) | name | `T2`..`T5`, "reserved" (Modbus PDF p.11) | none | none | low |
|  | unit / scale | 0.1 °C | — (`reads=[]`) | — | low |

### Trace evidence

- **Modbus end:** `tools/reg_ram_trace.py` — IR 108-112 read no RAM (`reads=[]`, probe `0x0000`): constants on this image.
- **HMI end:** no Data-menu row sources these registers (the Other tab's hidden `T0:`/`T3:` rows also have no source, `src=[]`).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 108 113`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

IR 108 serves s16 `0x20009a1a` **raw** (0.1 °C, unlike IR 64-66, which are ÷ 10), and the LCD shows the same RAM as `T3` (Data › Other (p16), `T2/T3(°C)` second value, VP `507F`, s16 3.1 digits). IR 109-112 read 0, as on the 12000XP.

- **Rating (medium):** the LCD trace is complete (same RAM, 0.1 °C, 1 dp), but the
  **18kPV manual is silent**: it has no Data pages (its §9.2 LCD chapter, 18kPV manual
  pp.46-52, shows only the home screen and the settings pages) and never names a
  `T3` or "12K BT" sensor (searched "temperature", "T3", "sensor": only the
  lead-acid battery temperature sensor input, 18kPV manual p.23, and the ambient ratings). The
  Modbus PDF agrees on 0.1 °C but names it differently (`T1` "12K BT"), so the label
  is a terminology difference, not a second signal. The value stays untraced.

- **Older 18kPV manual revisions** ([provenance.md](provenance.md#older-18kpv-manual-revisions)): their Data › Other figure (18kPV manual v2.4.2 p.76; v2.1 p.81, v1.3.0 p.57) labels `T2/T3(°C)` where LCD p16 shows `T3`. With the LCD's 0.1 °C and the Modbus PDF's 0.1 °C, the **unit is very high** (was medium). The **name stays medium**: the manual only repeats the generic `T3` label, and never names a "12K BT" sensor. Untraced.

- **18kPV LCD Menu Map (2026-12):** the 18kPV manual links this map from its p.52 QR code, and it counts as part of the manual ([provenance.md](provenance.md#the-18kpv-lcd-menu-map)). Its glossary covers IR 108: the p.15 glossary names `T3` as the DC high-voltage board BDC(H), so with the LCD the name is **high** (the Modbus PDF name set aside). IR 109-112 have no LCD field and don't move.

### Terminology / discrepancies

- **Name collision:** Modbus PDF IR 108-112 are named `T1`-`T5`, but the 12000XP HMI/manual `T1`/`T2` (Data › Other) are the radiator temperatures served on **IR 65/66**. A downstream map must not key "T1" to IR 108.
- **18kPV label:** Modbus PDF `T1` "12K BT temperature" vs 18kPV LCD `T3` (Data › Other, the fourth of `T0`-`T3`). Same register, same 0.1 °C scale; the LCD gives no sensor location.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Dormant parity (T26):** [`test_arm_sim.py`](../../../tests/test_arm_sim.py)
  `test_aux_temp_regs_dormant` reads IR 108-112 on both images and asserts they are all
  `0` (no phantom data) — the externally observable fact for a dormant register.
- **Whole-surface parity (T23):** also read and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) (the **match** bucket, both `0`).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 108 | T1 | not served (constant, no RAM read) | — | silent |
| IR 109 | T2 | not served (constant, no RAM read) | — | silent |
| IR 110 | T3 | not served (constant, no RAM read) | — | silent |
| IR 111 | T4 | not served (constant, no RAM read) | — | silent |
| IR 112 | T5 | not served (constant, no RAM read) | — | silent |
