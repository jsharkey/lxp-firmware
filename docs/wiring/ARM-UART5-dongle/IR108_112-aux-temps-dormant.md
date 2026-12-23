# IR 108-112 — auxiliary temperatures (dormant on ceaa-07xx)

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 108 | T1 | 12K BT temperature (aux) | 18kPV only: the T3 temperature test point on the DC high-voltage (BDC(H)) board, signed 0.1 °C, served raw. Constant 0 on the 12000XP and 6000XP (no sensor read). The Modbus PDF's `T1` "12K BT" name doesn't match the LCD and is set aside; not the HMI `T1` row (that is IR 65). | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 109 | T2 | reserved | not served on any model (reads 0); Modbus PDF meaning: reserved temperature slot, 0.1 °C | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 110 | T3 | reserved | not served on any model (reads 0); Modbus PDF meaning: reserved temperature slot, 0.1 °C | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 111 | T4 | reserved | not served on any model (reads 0); Modbus PDF meaning: reserved temperature slot, 0.1 °C | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 112 | T5 | reserved | not served on any model (reads 0); Modbus PDF meaning: reserved temperature slot, 0.1 °C | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 108-112 there are [AC-couple energy totals](GB-IR042_119-energy.md).
- **Only IR 108 on the 18kPV carries data:** the `T3` board temperature, signed, 0.1 °C, served raw. IR 64-66 next to it on
  that LCD page are served ÷ 10 instead.
- **Everything else reads 0:** IR 108 on the 12000XP and 6000XP, and IR 109-112 on every model.
- **Don't key "T1" to IR 108.** The Modbus PDF names IR 108-112 `T1`-`T5`, but the `T1`/`T2` on the 12000XP's Data › Other page
  are IR 65/66, which the Modbus PDF names radiator temperatures ([`IR064_067`](IR064_067-temperatures.md)).

## 12000XP

> Firmware: `ceaa-07xx`.

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 108 | T1 | — | — | — | no | n/a (not served) | no |
| IR 109 | T2 | — | — | — | no | n/a (not served) | no |
| IR 110 | T3 | — | — | — | no | n/a (not served) | no |
| IR 111 | T4 | — | — | — | no | n/a (not served) | no |
| IR 112 | T5 | — | — | — | no | n/a (not served) | no |

### Where each register lives

**These registers are dormant placeholders:** they read `0` and nothing was found to fill them. They sit at the tail of the
IR 81-112 BMS block. The Modbus PDF's "12K BT" sensor isn't wired on the 12000XP build.

- **Served from:** no RAM; constants ([trace](#trace-evidence-12000xp)).
- **Shown as:** nothing. The HMI's Data › Other `T1:` row is IR 65.
- **For BMS pack temperatures** use IR 103/104, the max/min cell temperatures (`0x2000c546`/`0x2000c548`, the same RAM as the
  HMI's `Tcellmax`/`Tcellmin` rows). IR 105 isn't one: its getter reads the USART2 bank `+0x0c` ÷ 10, which has no BMS writer.
  Nor is IR 67 (Tbat), a constant 0 on this image (getter `reads=[]`, [`IR064_067-temperatures`](IR064_067-temperatures.md)).

### Why these ratings

| field | basis |
|---|---|
| IR 108 | **n/a (not served):** reads constant 0. Only the Modbus PDF names it (`T1`, "12K BT", 0.1 °C, not marked signed: no green background). The 12000XP manual doesn't mention it; its `T1` (p.51) is the Other-tab I/O-board temperature, IR 65 |
| IR 109-112 | **n/a (not served):** reads constant 0. The Modbus PDF marks them reserved (`T2`-`T5`, 0.1 °C); no HMI row or manual text |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 108 113` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 108 | T1 | °C | 0.1 | 1 | yes | high | no |
| IR 109 | T2 | — | — | — | no | n/a (not served) | no |
| IR 110 | T3 | — | — | — | no | n/a (not served) | no |
| IR 111 | T4 | — | — | — | no | n/a (not served) | no |
| IR 112 | T5 | — | — | — | no | n/a (not served) | no |

### Where each register lives (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 108 | s16 `0x20009a1a` raw | `507F` | Data › Other (p16), second value of `T2/T3(°C)`, so `T3`; s16 3.1 digits, 0.1 °C |
| IR 109-112 | constant 0 | — | nothing |

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 108 name | **high:** LCD `T3` + 18kPV LCD Menu Map, whose p.15 glossary names T3 as the DC high-voltage board test point (BDC(H)). The 18kPV manual links the map from its p.52 QR code, so it [counts as part of the manual](provenance.md#the-18kpv-lcd-menu-map). The Modbus PDF calls the register `T1` "12K BT", which doesn't match and is set aside |
| IR 108 unit | **very high:** LCD 0.1 °C from the same RAM + the Menu Map's °C and the `(°C)` in the Data › Other figure of [older 18kPV manuals](provenance.md#older-18kpv-manual-revisions) (v2.4.2 p.76, v2.1 p.81, v1.3.0 p.57) + Modbus PDF 0.1 °C |
| IR 109-112 | **n/a (not served):** reads 0, no LCD field; Modbus PDF only |

The current 18kPV manual itself is silent: its LCD chapter (§9.2, pp.46-52) shows only the home screen and the settings pages,
and it never names a `T3` or "12K BT" sensor (searched "temperature", "T3", "sensor": only the lead-acid battery temperature
sensor input, p.23, and the ambient ratings). The older manuals' figure only repeats the `T3` label.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 108 | T1 | — | — | — | no | n/a (not served) | no |
| IR 109 | T2 | — | — | — | no | n/a (not served) | no |
| IR 110 | T3 | — | — | — | no | n/a (not served) | no |
| IR 111 | T4 | — | — | — | no | n/a (not served) | no |
| IR 112 | T5 | — | — | — | no | n/a (not served) | no |

Not served: every register is a constant with no RAM read. Nothing shows them on the emulated segment LCD (`tools/seg6k.py`),
and the 6000XP manual v1.7.3 is silent.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 108-112 | **n/a (not served):** constant 0 on ccaa-xx12xx |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 108 | T1 | °C | 0.1 | 1 | no | low name, medium unit | no |
| IR 109 | T2 | — | — | — | no | n/a (not served) | no |
| IR 110 | T3 | — | — | — | no | n/a (not served) | no |
| IR 111 | T4 | — | — | — | no | n/a (not served) | no |
| IR 112 | T5 | — | — | — | no | n/a (not served) | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 108 | `0x2000ea2e` u16 |
| IR 109 | constant 0 |
| IR 110 | constant 0 |
| IR 111 | constant 0 |
| IR 112 | constant 0 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 108 | **low name, medium unit:** black-box on the ARM and DSP together (`tools/xr60_behave.py offgrid`): the over-temperature fault comes on when IR 64 or IR 108 goes 5.0 °C over its limit or below −40.0 °C; IR 65 is the third reading the same routine is given (📖). The DSP word is 0.1 °C. Which sensor each one is stays open |
| IR 109 to IR 112 | **n/a (not served):** the register answers a constant and reads no RAM |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 108 T1 | Modbus PDF p.11 | `T1` | "12K BT" temperature, 0.1 °C |
|  | 18kPV LCD | `T3` Data › Other (p16), second value of `T2/T3(°C)` | 0.1 °C, 1 dp |
|  | 18kPV manual v2.4.2 p.76 (Data › Other figure); LCD Menu Map p.15 | `T2/T3(°C)` | T3 is the temperature test point on the DC high-voltage board (BDC(H)), in °C |
|  | others | — | silent (no 12000XP/6000XP screen or manual entry; Monitor Center Overview silent) |
| IR 109-112 T2-T5 | Modbus PDF p.11 | `T2` … `T5` | reserved, 0.1 °C |

The Monitor Center is silent on IR 108-112.

### Trace evidence (12000XP)

- **Modbus end:** `tools/reg_ram_trace.py` — IR 108-112 read no RAM (`reads=[]`, probe `0x0000`): constants on this image.
- **HMI end:** no Data-menu row sources these registers (the Other tab's hidden `T0:`/`T3:` rows also have no source, `src=[]`).

- **Black box (T26):** booting the RTOS harness on the factory image and reading IR 104-120 returns `0` for IR 108-112. Feeding a
  USART2 safety frame doesn't move them, and they aren't in the safety-CPU getter sweep
  ([`docs/33`](../../33-usart2-telemetry-bank.md) / `SAFETY_TELEMETRY`).
- **Our firmware:** `IR_T1` (108) is referenced nowhere outside the register map, so both images serve `0`: not a parity gap.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Dormant parity (T26):** [`test_arm_sim.py`](../../../tests/test_arm_sim.py)
  `test_aux_temp_regs_dormant` reads IR 108-112 on both images and asserts they are all
  `0` (no phantom data) — the externally observable fact for a dormant register.
- **Whole-surface parity (T23):** also read and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) (the **match** bucket, both `0`).

## History

- 2026-12: 18kPV IR 108 name raised from medium to high, once the LCD Menu Map counted as part of the manual; its unit raised from
  medium to very high on the older manuals' `(°C)` figure.
- IR 109-112 were first called unnamed; the Modbus PDF does name them (p.11).
- The BMS pack temperatures were first placed at IR 105 or IR 67; they are at IR 103/104.
