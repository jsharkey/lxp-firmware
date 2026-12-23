# HR 132-143 — BatCell params / under-frequency derate / 0.1 % power commands

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 132 b0-7 | BatCellVoltLow | Cell voltage, lower limit | The lowest cell voltage, by the Modbus PDF. Which byte it is isn't stated. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 132 b8-15 | BatCellVoltHigh | Cell voltage, upper limit | The highest cell voltage, by the Modbus PDF. Which byte it is isn't stated. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 133 b0-7 | BatCellSerialNum | Cells in series | The number of battery cells in series. **18kPV:** A write also rewrites HR 99 and 100. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 133 b8-15 | BatCellParaNum | Cells in parallel | The number of battery cells in parallel. **18kPV:** A write also rewrites HR 99 and 100. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 134 | UVFDerateStartPoint | Under-frequency response, start | Below this grid frequency the inverter changes its power. **XR 60:** Needs HR 21 bit 1. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 135 | UVFDerateEndPoint | Under-frequency response, end | The grid frequency at which that change is complete. **XR 60:** For grid type 8: full output at this frequency. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 136 | OVFDerateRatio | Frequency derating, slope | How steeply the power follows the frequency. The Modbus PDF names it over-frequency but describes under-frequency. **XR 60:** A value of 40 gives about 67 % of rated power per Hz, which doesn't fit the PDF's unit. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 137 | SpecLoadCompensate | Special-load compensation, limit | The most power of the special-load compensation, by the Modbus PDF. **12000XP/6000XP/GridBOSS:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 138-143 | — | not served | Not served on any model: reads 0. | firmware trace |

## Behavior

- **HR 133 is the only register here that all three models serve:** two cell counts in one word, series in the low byte and
  parallel in the high byte. The 6000XP's write bounds confirm that split; elsewhere it is inferred.
- **HR 132 and HR 134-137 are served on the 18kPV only**, and of those only HR 134-136 can be changed by a write.
- **HR 138-143 (0.1 % power commands) aren't served on any model.** They read 0.
- **On the 18kPV, writing HR 133 also rewrites HR 99 and HR 100**, and HR 135 must stay at or below HR 134.
- **No screen on any model shows any of them**, and no manual describes them.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 132 b0-7 | BatCellVoltLow | — | — | — | no | n/a (not served) | — |
| HR 132 b8-15 | BatCellVoltHigh | — | — | — | no | n/a (not served) | — |
| HR 133 b0-7 | BatCellSerialNum | — | 1 | 0 | no | low | (15) |
| HR 133 b8-15 | BatCellParaNum | — | 1 | 0 | no | low | (1) |
| HR 134 | UVFDerateStartPoint | — | — | — | no | n/a (not served) | — |
| HR 135 | UVFDerateEndPoint | — | — | — | no | n/a (not served) | — |
| HR 136 | OVFDerateRatio | — | — | — | no | n/a (not served) | — |
| HR 137 | SpecLoadCompensate | — | — | — | no | n/a (not served) | — |
| HR 138-143 | — | — | — | — | no | n/a (not served) | — |

### Where each register lives

- **HR 133** is the only register in this block the 12000XP implements. It serves the low 16 bits of the word at `0x2000cdd8`
  (struct base `0x2000cd5c` `+0x7c`); the high 16 bits are HR 176.
- **HR 133's default** is 271 = `0x010F`, consistent with low byte = 15 cells in series and high byte = 1 in parallel. In our
  firmware it boots `0`, the T23 "known-diff: no HR default"
  ([`regsweep_expected.py`](../../../tests/regsweep_expected.py)).
- **HR 132 and HR 134-143** have no backing field: the getter reads no RAM (`reads=[]`) and returns constant 0.

### Why these ratings

| field | basis |
|---|---|
| HR 133 | **low:** served, but the meaning and byte split come from the Modbus PDF and the boot value only. The PDF doesn't state the byte order, no HMI field shows it and the 12000XP manual doesn't mention it |
| HR 132, HR 134-143 | **n/a (not served):** constant 0 on ceaa-07xx; Modbus PDF only |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 132 144 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 132 b0-7 | BatCellVoltLow | V | 0.1 | 1 | no | low | read-only (0) |
| HR 132 b8-15 | BatCellVoltHigh | V | 0.1 | 1 | no | low | read-only (0) |
| HR 133 b0-7 | BatCellSerialNum | — | 1 | 0 | no | medium | Modbus 1-200 |
| HR 133 b8-15 | BatCellParaNum | — | 1 | 0 | no | medium | Modbus 1-200 |
| HR 134 | UVFDerateStartPoint | Hz | 0.01 | 2 | no | medium | Modbus 0-6000; follows HR 135 |
| HR 135 | UVFDerateEndPoint | Hz | 0.01 | 2 | no | medium | Modbus 0-6000; follows HR 134 |
| HR 136 | OVFDerateRatio | %Pm/Hz | 1 | 0 | no | medium | Modbus 0-100 |
| HR 137 | SpecLoadCompensate | W | 1 | 0 | no | low | any value; not stored |
| HR 138-143 | — | — | — | — | no | n/a (not served) | — |

### Where each register lives (18kPV)

| reg | served from | writes |
|---|---|---|
| HR 132 | bytes `0x200089ec`/`0x200089ed` | refused |
| HR 133 | bytes `0x200089ee` (low), `0x200089ef` (high) | 1-200 in each byte, checked apart (`tools/write6k.py --18kpv`, defaults loaded) |
| HR 134 | u16 `0x200089b2` | 0-6000 |
| HR 135 | u16 `0x200089b4` | 0 up to HR 134 (`tools/write6k.py --18kpv --after=134=N`: 0-500 after HR 134 = 500, 0-1000 after 1000, 0-4800 after 4800; only 0 with the defaults) |
| HR 136 | byte `0x200089a2` | 0-100 |
| HR 137 | u32 `0x20009820` | acknowledged, not stored |
| HR 138 | constant 0 | acknowledged, not stored |
| HR 139-143 | constant 0 | refused |

- **An accepted HR 133 write also rewrites the lead-acid voltages** HR 99 (`0x20008990`) and HR 100 (`0x20008910`). That fits a
  series/parallel cell-count setting that rescales per-cell voltages.
- **Shown as:** nothing. No `51xx` settings VP reads any of these addresses (`tools/dwin_vp_trace.py --settings`).

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 132 | **low:** Modbus PDF only; served, default 0, every write refused |
| HR 133 | **medium:** Modbus PDF + firmware: the write bounds and the HR 99/100 recompute fit cell counts |
| HR 134, HR 136 | **medium:** Modbus PDF + firmware write bounds |
| HR 135 | **medium:** Modbus PDF + firmware bounds: the end point is held at or below the start point, the derate window the PDF's start/end pair describes |
| HR 137 | **low:** Modbus PDF only; served, writes not stored |
| HR 138-143 | **n/a (not served):** constant 0 |

None has an LCD field. The 18kPV manual has no cell-count, cell-voltage, under-frequency derate or load-compensation setting
(searched: cell, series, parallel cells, under-frequency, derate, compensate). The only battery size the LCD offers is
`Lead capacity(Ah)` on the Advanced page (18kPV manual p.50 figure), which is a capacity, not a cell count.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 132 b0-7 | BatCellVoltLow | — | — | — | no | n/a (not served) | — |
| HR 132 b8-15 | BatCellVoltHigh | — | — | — | no | n/a (not served) | — |
| HR 133 b0-7 | BatCellSerialNum | — | 1 | 0 | no | medium | Modbus 15-16 (15) |
| HR 133 b8-15 | BatCellParaNum | — | 1 | 0 | no | medium | Modbus 1-10 (1) |
| HR 134 | UVFDerateStartPoint | — | — | — | no | n/a (not served) | — |
| HR 135 | UVFDerateEndPoint | — | — | — | no | n/a (not served) | — |
| HR 136 | OVFDerateRatio | — | — | — | no | n/a (not served) | — |
| HR 137 | SpecLoadCompensate | — | — | — | no | n/a (not served) | — |
| HR 138-143 | — | — | — | — | no | n/a (not served) | — |

### Where each register lives (6000XP)

- **HR 133** is served from the low half of u32 `0x20006928`: series in the low byte, parallel in the high byte. The default is
  271 (`0x010F`).
- **HR 133 writes** (`tools/write6k.py`) check the two bytes apart: 15-16 in series, 1-10 in parallel.
- **HR 132 and HR 134-143** aren't served: constant 0, no RAM read.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`), and the 6000XP manual is silent on all of them.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 133 | **medium:** firmware bounds + Modbus PDF: 15-16 are the cells in series of a 48 V LFP pack, 1-10 the cells in parallel. The separate bounds also confirm the byte split |
| HR 132, HR 134-143 | **n/a (not served):** constant 0 on ccaa-xx12xx |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 132 b0-7 | BatCellVoltLow | V | 0.1 | 1 | no | low | read-only (0) |
| HR 132 b8-15 | BatCellVoltHigh | V | 0.1 | 1 | no | low | read-only (0) |
| HR 133 b0-7 | BatCellSerialNum | — | 1 | 0 | no | low | Modbus 1-200 (0) |
| HR 133 b8-15 | BatCellParaNum | — | 1 | 0 | no | low | Modbus 1-200 (0) |
| HR 134 | UVFDerateStartPoint | Hz | 0.01 | 2 | no | medium | Modbus 0-6000; follows HR 135 (0) |
| HR 135 | UVFDerateEndPoint | Hz | 0.01 | 2 | no | medium | Modbus 0-6000; follows HR 134 (0) |
| HR 136 | OVFDerateRatio | — | — | — | no | medium name, low unit | Modbus 0-100 (0) |
| HR 137 | SpecLoadCompensate | W | 1 | 0 | no | low | any value; not stored (0) |
| HR 138-143 | — | — | — | — | no | n/a (not served) | — |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 132 | `0x2000d670` u8, `0x2000d671` u8 |
| HR 133 | `0x2000d672` u8, `0x2000d673` u8 |
| HR 134 | `0x2000d636` u16 |
| HR 135 | `0x2000d638` u16 |
| HR 136 | `0x2000d626` u8 |
| HR 137 | `0x2000e7ec` u32 |
| HR 138 | constant 0 |
| HR 139 | constant 0 |
| HR 140 | constant 0 |
| HR 141 | constant 0 |
| HR 142 | constant 0 |
| HR 143 | constant 0 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 132 (byte order unstated), HR 133 low byte (inferred), HR 133 high byte (inferred), HR 137 | **low:** Modbus PDF only; the register is served and its use is not traced |
| HR 134 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): with HR 21 bit 1 on, the output changes once the frequency falls below this value, 0.01 Hz |
| HR 135 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py response`): for grid type 8, below HR 134 power rises in a straight line and reaches full output at this frequency. Raise HR 134 first, or the write is refused |
| HR 136 | **medium name, low unit:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): sets how steeply power falls above HR 115. **The unit does not fit the Modbus PDF:** in the branch run, 40 gives about 67 % of rated power per Hz, i.e. value ÷ 60 of rated power per Hz |
| HR 138 to HR 143 | **n/a (not served):** the register answers a constant and reads no RAM |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 132 b0-7 | BatCellVoltLow | — | — | — | no | n/a (inherited) | Modbus 0-0 (0) |
| HR 132 b8-15 | BatCellVoltHigh | — | — | — | no | n/a (inherited) | Modbus 0-0 (0) |
| HR 133 b0-7 | BatCellSerialNum | — | — | — | no | n/a (inherited) | Modbus 0-200 (0) |
| HR 133 b8-15 | BatCellParaNum | — | — | — | no | n/a (inherited) | Modbus 0-200 (0) |
| HR 134 | UVFDerateStartPoint | — | — | — | no | n/a (inherited) | Modbus 5696-6000 (5996) |
| HR 135 | UVFDerateEndPoint | — | — | — | no | n/a (inherited) | Modbus 0-5996 (5696) |
| HR 136 | OVFDerateRatio | — | — | — | no | n/a (inherited) | Modbus 0-100 (20) |
| HR 137 | SpecLoadCompensate | — | — | — | no | n/a (not served) | — |
| HR 138-143 | — | — | — | — | no | n/a (not served) | — |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| the served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |
| the rest | **n/a (not served):** the settings serializer never fills this number in |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 132 BatCellVoltLow | Modbus PDF p.22 | `BatCellVoltLow` | battery cell voltage lower limit, 0.1 V, 0-200 |
| HR 132 BatCellVoltHigh | Modbus PDF p.22 | `BatCellVoltHigh` | battery cell voltage upper limit, 0.1 V, 0-200 |
| HR 133 BatCellSerialNum | Modbus PDF p.23 | `BatCellSerialNum` | number of cells in series, 0-200 |
| HR 133 BatCellParaNum | Modbus PDF p.23 | `BatCellParaNum` | number of cells in parallel, 0-200 |
| HR 134 UVFDerateStartPoint | Modbus PDF p.23 | `UVFDerateStartPoint` | under-frequency load-reduction start point, 0.01 Hz, 4500-5000 |
| HR 135 UVFDerateEndPoint | Modbus PDF p.23 | `UVFDerateEndPoint` | under-frequency derating end point, 0.01 Hz, 4500-5000 |
| HR 136 OVFDerateRatio | Modbus PDF p.23 | `OVFDerateRatio` | load-shedding slope, %Pm/Hz, 1-100 (described as under-frequency) |
| HR 137 SpecLoadCompensate | Modbus PDF p.23 | `SpecLoadCompensate` | maximum compensation for a specific load, W, 0-65535 |
| HR 138 ChargePowerPercentCMD | Modbus PDF p.23 | `ChargePowerPercentCMD` | charging power percentage, 0.1 %, 0-1000 |
| HR 139 DischgPowerPercentCMD | Modbus PDF p.23 | `DischgPowerPercentCMD` | discharge power percentage, 0.1 %, 0-1000 |
| HR 140 ACChgPowerCMD | Modbus PDF p.23 | `ACChgPowerCMD` | AC charge percentage, 0.1 %, 0-1000 |
| HR 141 ChgFirstPowerCMD | Modbus PDF p.23 | `ChgFirstPowerCMD` | charge-priority percentage, 0.1 %, 0-1000 |
| HR 142 ForcedDischgPowerCMD | Modbus PDF p.23 | `ForcedDischgPowerCMD` | forced-discharge percentage, 0.1 %, 0-1000 |
| HR 143 ActivePowerPercentCMD | Modbus PDF p.23 | `ActivePowerPercentCMD` | inverter active-power percentage, 0.1 %, 0-1000 |
| HR 132-137 | others | — | silent (no screen on any model; no EG4 or Lux manual entry; not in the Monitor Center Overview) |

| field | our description vs the Monitor Center |
|---|---|
| HR 138 ChargePowerPercentCMD | — |
| HR 139 DischgPowerPercentCMD | — |
| HR 140 ACChgPowerCMD | — |
| HR 141 ChgFirstPowerCMD | — |
| HR 142 ForcedDischgPowerCMD | — |
| HR 143 ActivePowerPercentCMD | — |

The Monitor Center is silent on: HR 132 BatCellVoltLow, HR 132 BatCellVoltHigh, HR 133 BatCellSerialNum, HR 133 BatCellParaNum, HR 134 UVFDerateStartPoint, HR 135 UVFDerateEndPoint, HR 136 OVFDerateRatio, HR 137 SpecLoadCompensate.

### Trace evidence (12000XP)

- **Modbus end:** HR getter `sub_0801d48c` @0x0801dc12 (HR 133): `ldr [0x2000cd5c+0x7c]`, keeps bits 8-31, ORs the low byte, returns u16 → the low halfword of `0x2000cdd8`. HR 176's case @0x0801dce0 returns the same word `>> 16`. All other registers in 132-143 read no RAM.
- **HMI end:** none. The HMI functions that write `0x2000cdd8` (`sub_080085e0`, `sub_0800a898`) only touch bits 16-31 (HR 176's half).

### Names and terminology

- **HR 138-143** may be 0.1 % versions of HR 60 / 64-66 / 74 / 82. That is our inference from the names; the Modbus PDF doesn't
  say so, and it can't be checked because no model serves them.
- **HR 132 and HR 133:** the Modbus PDF lists two fields each without stating which is the low byte.

### Conflicts

- **HR 136:** the Modbus PDF's name `OVFDerateRatio` says over-frequency, but its description says under-frequency, and it sits
  after the under-frequency start/end points. Unresolved.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Whole-surface parity (T23):** HR 132-143 are read on both images and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py): HR 133 is a tracked
  **known-diff: no-default**, the rest **match** at 0. Focused vectors (HR 133
  persistence; the hi-res power commands vs their coarse twins) are hand-offs to T03 /
  the power-command work.

## History

- HR 132-143 were first described differently here, then matched to the Modbus PDF p.22-23: HR 132-133 are cell parameters,
  HR 134-136 the under-frequency derate, HR 137 the load-compensation cap and HR 138-143 power commands. HR 138-143 had been
  listed as higher-resolution variants of HR 60 / 64-66 / 74 / 82, which is only an inference from the names.
- 12000XP: HR 132 and HR 134-143 were once called "default-off settings" or "idle commands". They have no backing field.
- 18kPV: HR 133's write range was first given as roughly 3-198 per byte, from a 3-step sample. The full scan shows 1-200.
- 2026-12: the GridBOSS section was added.
