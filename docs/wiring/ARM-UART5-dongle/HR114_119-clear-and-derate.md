# HR 114-119 — ClearFunction + derate / offset settings

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 114 | ClearFunction | Clear parallel fault (command) | Writing 1 clears the fault code of the parallel system, by the Modbus PDF. **XR 60:** It clears some fault and warning bits; which ones isn't worked out. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 115 | OVFDerateStartPoint | Over-frequency derating, start | Power falls above this grid frequency. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 116 | PtoUserStartdischg | Grid import that starts discharge | The battery starts discharging for the loads once the grid import is above this. **18kPV:** The v2.7.6 manual gives only the minimum, 50; the range is v2.4.2's. While HR 117 is still at its default, -50, a write of 0 is accepted too. **XR 60:** Discharge starts 50 W below it. **12000XP/6000XP:** Not served. | HMI trace |
| HR 118 | VbatStartDerating | Discharge derating, start voltage | Below this voltage the discharge power of a lead-acid battery is reduced. **12000XP/6000XP:** Not served. | HMI trace |
| HR 119 | wCT_PowerOffset | CT power offset | Added to the power that the grid CT measures. Import is positive. **12000XP:** The screen goes in steps of 5 W. **6000XP:** The Lux version's manual gives -200 to 200. | HMI trace |

## Behavior

- **Only HR 119 is served on every model.** HR 114-118 are served on the 18kPV; on the 12000XP and 6000XP they read a
  constant 0.
- **HR 119 is a signed 16-bit value** in whole W, import positive. Its limits and default differ per model.
- **HR 114 is a command, not a setting:** write 1 to clear the parallel-system fault code.
- **HR 118 applies to lead-acid batteries only.**
- **HR 117** isn't in the published map.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 114 | ClearFunction | — | — | — | no | n/a (not served) | — |
| HR 115 | OVFDerateStartPoint | — | — | — | no | n/a (not served) | — |
| HR 116 | PtoUserStartdischg | — | — | — | no | n/a (not served) | — |
| HR 118 | VbatStartDerating | — | — | — | no | n/a (not served) | — |
| HR 119 | wCT_PowerOffset | W | 1 (signed) | 0 | yes | very high | HMI -200..200; Modbus -199..199 (0) |

- **HR 119, served from:** `0x2000c88b` u16 raw (settings `+0x2f`, [`settings_map.h`](../../../include/inv/settings_map.h)).
- **HR 119, shown as:** `CT Power Offset:`, Settings › Other row 1, signed W (`-45W`).
- **HR 114-118:** constant 0. The getter reads no RAM for them, so there is no backing field.

### Writes and side-effects

- **HR 119 over Modbus** (`sub_0801f596` @0x08020e5e): −199..+199 W accepted, stored and persisted.
- **HR 119 on the HMI** (editor `sub_08008182`): −200..+200 W in 5 W steps.
- **HR 114-118:** whether a write is accepted isn't pinned.

### Why these ratings

| field | basis |
|---|---|
| HR 114-116, HR 118 | **n/a (not served):** constant 0. The HMI has no field for them, and the 12000XP manual doesn't mention them |
| HR 119 | **very high:** HMI, seeded and rendered as signed 1 W + 12000XP manual p.59 (Fig 14.27, `0W`) + Modbus PDF. **Range medium:** HMI editor only; the manual gives none, and the Modbus PDF's ±1000 W doesn't match this firmware. **Default high:** 0 W in the manual and on an unseeded HMI render, but see [Conflicts](#conflicts) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 114 120 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 114 | ClearFunction | — | 1 | 0 | no | medium | write-only command |
| HR 115 | OVFDerateStartPoint | Hz | 0.01 | 2 | no | medium | Modbus 5001-6699; follows HR 124; PDF 5000-5200 (5025) |
| HR 116 | PtoUserStartdischg | W | 1 | 0 | yes | very high | manual 50-100; Modbus 1-65535; follows HR 117 |
| HR 118 | VbatStartDerating | V | 0.1 | 1 | yes | very high | Modbus 400-569; follows HR 99 |
| HR 119 | wCT_PowerOffset | W | 1 (signed) | 0 | no | medium | Modbus -32768..32767 (-400) |

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 114 | `0x20009af6` | — | nothing |
| HR 115 | u16 `0x2000894c` | — | nothing |
| HR 116 | u16 `0x200089f8` | `513F` | discharge page (p22, p30) `Discharge start power(W)`, 5.0 |
| HR 118 | u16 `0x200089fc` | `513E` | Charge › Lead-acid block (p26, p33) `Start derate Volt(V)`, 2.1 |
| HR 119 | s16 `0x20008a3a` | — | nothing |

**Writes** (with the defaults loaded):

- **HR 114** accepts only 1, and nothing is stored: a one-shot command.
- **HR 115** accepts 5001-5199 (50.01-51.99 Hz): the top is one step below HR 124, so it reaches 66.99 Hz once that is raised. The Modbus PDF
  gives 5000-5200.
- **HR 116** must be above HR 117, compared as signed numbers. HR 117 is −50 by default, so 0 is accepted; after HR 117 = 40 the lowest is 41
  (`tools/hr_write_order.py --model 18k seq 116=100,117=40 116 0 130`). The 18kPV manual and the Modbus PDF give a minimum of 50 W, and manual
  v2.4.2 (p.52) a range of 50-100.
- **HR 118** accepts 400-529 (40.0-52.9 V): the top is 2.1 V below HR 99, so it reaches 56.9 V with HR 99 at 59.0 V. The Modbus PDF wants it above `CutVoltForDischg` + 2 V.
- **HR 119** accepts any word.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 114, HR 115, HR 119 | **medium:** firmware + Modbus PDF. No LCD field: no `51xx` settings VP reads their RAM (`tools/dwin_vp_trace.py --settings`). The 18kPV manual is silent (searched: clear, parallel fault, derate, over-frequency, frequency-watt settings, CT offset/compensation) |
| HR 116 | **very high:** LCD, 1 W + 18kPV manual p.48 (Discharge Setting: the battery starts discharging once grid import exceeds it, minimum 50) + Modbus PDF `PtoUserStartdischg` ("50 W-") |
| HR 118 | **very high:** LCD, 0.1 V + 18kPV manual p.48 (Charge page figure, `Lead-acid` block, as on LCD p26) + Modbus PDF. The manual's text only says to follow the battery maker's recommendation |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 114 | ClearFunction | — | — | — | no | n/a (not served) | — |
| HR 115 | OVFDerateStartPoint | — | — | — | no | n/a (not served) | — |
| HR 116 | PtoUserStartdischg | — | — | — | no | n/a (not served) | — |
| HR 118 | VbatStartDerating | — | — | — | no | n/a (not served) | — |
| HR 119 | wCT_PowerOffset | W | 1 (signed) | 0 | yes | very high | Modbus -199..199 (20) |

- **HR 119, served from:** u16 `0x200063db` raw.
- **HR 119, shown as:** setting 23 `CT SET`, third view `CT nnn`, signed W. Setting 23 isn't in the 6000XP manual v1.7.3's
  list.
- **HR 119, writes** (`tools/write6k.py`): −199..+199 signed; anything else gets exception 3.
- **HR 114-118:** constant 0, no RAM read.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 114-116, HR 118 | **n/a (not served):** constant 0 |
| HR 119 | **very high** (name and unit): LCD trace + Lux SNA-US 6000 manual p.33 (setting 23 `CT Offset` › `Internal CT Offset`, −200~200 W, default 20 W) + Modbus PDF agree on the name and on signed 1 W. The emulated default and the [factory restore](provenance.md#6000xp-factory-restore-defaults) value are also 20. **Range medium:** the Lux manual's ±200 W and the firmware's ±199 W differ by one step at each edge. The Modbus PDF's ±1000 W doesn't apply, and the LCD edit range is untraced |

**LCD trace** (`tools/seg6k.py`): seeding u16 `0x200063db` with 200 / −100 (65436) shows `200` / `-100`. 1000 overflows the
3-digit field (`A00`).

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 114 | ClearFunction | — | 1 | 0 | no | medium | write-only command (0) |
| HR 115 | OVFDerateStartPoint | Hz | 0.01 | 2 | no | medium | Modbus 5001-6699; follows HR 124 (5025) |
| HR 116 | PtoUserStartdischg | W | 1 | 0 | no | medium | Modbus 1-65535; follows HR 117 (100) |
| HR 118 | VbatStartDerating | V | 0.1 | 1 | no | medium | Modbus 750-1159; follows HR 99, HR 100 (750) |
| HR 119 | wCT_PowerOffset | W | 1 (signed) | 0 | no | medium | Modbus -9999..9999 (0) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 114 | `0x2000eb61` u8 |
| HR 115 | `0x2000d5d0` u16 |
| HR 116 | `0x2000d67c` u16 |
| HR 118 | `0x2000d680` u16 |
| HR 119 | `0x2000d6be` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 114 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): writing 1 clears some latched bits of the DSP fault and warning words. Which faults they are is not worked out |
| HR 115 | **medium:** the write limits (50.01-51.99) are an over-frequency range in 0.01 Hz |
| HR 116 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): discharge starts once the grid import is above this value less 50 W |
| HR 118 | **medium:** limits 75.0-102.9 V fit the roughly 100 V battery |
| HR 119 | **medium:** signed ±9999, and the manual names a CT power offset in W |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 114 | ClearFunction | — | — | — | no | n/a (inherited) | Modbus 0-0 (0) |
| HR 115 | OVFDerateStartPoint | — | — | — | no | n/a (inherited) | Modbus 5001-6303 (6004) |
| HR 116 | PtoUserStartdischg | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 118 | VbatStartDerating | — | — | — | no | n/a (inherited) | Modbus 400-529 (0) |
| HR 119 | wCT_PowerOffset | — | — | — | no | n/a (inherited) | Modbus -9999..9999 (0) |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 114 ClearFunction | Modbus PDF p.21 | `ClearFunction` | write 1 to clear the parallel-connection fault code |
|  | others | — | silent (no screen, no manual entry) |
| HR 115 OVFDerateStartPoint | Modbus PDF p.21 | `OVFDerateStartPoint` | over-frequency derating start point, 0.01 Hz, 5000-5200 |
|  | others | — | silent (no screen, no manual entry) |
| HR 116 PtoUserStartdischg | Modbus PDF p.21 | `PtoUserStartdischg` | grid-to-user power above which the battery is used, 1 W, from 50 W |
|  | 18kPV LCD | `Discharge start power(W)` discharge page (p22, p30) | whole W entry |
|  | 18kPV manual p.48; LCD Menu Map | `Discharge start power(W)` / `Discharge Start Power (W)` | battery starts discharging once grid import passes it; minimum 50 |
|  | Lux LXP-LB-US 12K manual p.36 (18kPV) | `Discharge start power(W)` | minimum 50 |
|  | Monitor Center Overview p.25, p.37; 18kPV manual v2.4.2 p.52 | `Start Discharge P_Import(W)` | battery takes the load once grid import exceeds it; default 100 W, adjustable 50-100 |
| HR 118 VbatStartDerating | Modbus PDF p.21 | `VbatStartDerating` | lead-acid: cut discharge power along a curve below this voltage; above the cut-off + 2 V |
|  | 18kPV LCD | `Start derate Volt(V)` Charge › Lead-acid block (p26, p33) | 0.1 V entry |
|  | 18kPV manual p.48; LCD Menu Map | `Start derate Volt(V)` / `Start Derate Volt(V)` | the lead-acid derating voltage |
| HR 119 wCT_PowerOffset | Modbus PDF p.21 | `wCT_PowerOffset` | signed CT power compensation, 1 W, ±1000 W, import positive |
|  | 12000XP HMI | `CT Power Offset:` Settings › Other row 1 | signed whole W, −200..+200 in 5 W steps |
|  | 12000XP manual p.59 | `CT Power Offset` (Fig 14.27) | configure the CT power offset, 0 W |
|  | 6000XP LCD | setting 23 `CT SET`, view `CT nnn` | signed whole W |
|  | Lux SNA-US 6000 manual p.33 (6000XP) | setting 23 `CT Offset` › `Internal CT Offset` | −200~200 W, default 20 W |

| field | our description vs the Monitor Center |
|---|---|
| HR 115 OVFDerateStartPoint | — (silent; the 18kPV v2.4.2 chapter's `OVF Load Derate Enable` is a separate on/off) |
| HR 116 PtoUserStartdischg | adds: 18kPV only and the write range. Its default 100 W and 50-100 W range are not enforced on the Modbus path; default not traced |

The Monitor Center is silent on: HR 114 ClearFunction, HR 118 VbatStartDerating, HR 119 wCT_PowerOffset.

### Trace evidence (12000XP)

- **Modbus end:** HR getter `sub_0801d48c` reads `0x2000c88b` (settings `+0x2f`, u16, raw); write handler stores the signed value there after the ±199 check and marks settings dirty.
- **HMI end:** editor `sub_08008182` loads `ldrsh [+0x2f]`, adds 200 and edits that (step 5, 0..400) with setter `sub_08008166` (`value − 200 → +0x2f`).
- **Render check:** seeded `0x2000c88b = 0xffd3` → Settings › Other `CT Power Offset: -45W`.

### Conflicts

- **HR 119 default on the 12000XP:** the manual (p.59) and an unseeded HMI render give 0 W, but the boot snapshot of
  `reg_ram_trace` read 20. Which boot state is canonical is unresolved.
- **HR 119 range:** the Modbus PDF says ±1000 W. The 12000XP firmware takes ±200 on the HMI and ±199 over Modbus, the 6000XP
  takes ±199, and the 18kPV takes any word.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Flash persistence (T03):** HR 119 (wCT_PowerOffset, `+0x2f`) is pinned in the
  shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py))
  and round-trips **cross-image** in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py)
  (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`).
- **Whole-surface parity (T23):** HR 114-119 are read on both images and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py) — all in the **match**
  bucket (ours == factory at boot: HR 119 offset 0, the derates off, the command idle).
  Focused vectors (HR 119 persistence; HR 114 clear-fault effect; the derate knees) are
  hand-offs to T03 / the protection-logic work.

## History

- An earlier version described HR 114-118 on the 12000XP as default-off derate settings that power up at 0. There is no
  backing field to default.
- An earlier version placed the 18kPV's HR 118 on the Debug page. It is on Charge › Lead-acid (p26/p33).
- 2026-12: the GridBOSS section was added.
