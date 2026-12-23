# HR 106-109 — lead-acid temperature limits

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 106 | TemprLowerLimitDischg | Discharge temperature, lowest | The lowest battery temperature for discharging. It is for lead-acid batteries, by the Modbus PDF. **18kPV:** What it does isn't traced. **XR 60:** The firmware compares it with a temperature, with a margin of 5 °C. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 107 | TemprUpperLimitDischg | Discharge temperature, highest | The highest battery temperature for discharging. It is for lead-acid batteries, by the Modbus PDF. **18kPV:** What it does isn't traced. **XR 60:** The firmware compares it with a temperature, with a margin of 5 °C. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 108 | TemprLowerLimitChg | Charge temperature, lowest | The lowest battery temperature for charging. It is for lead-acid batteries, by the Modbus PDF. **18kPV:** What it does isn't traced. **XR 60:** The firmware compares it with a temperature, with a margin of 5 °C. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 109 | TemprUpperLimitChg | Charge temperature, highest | The highest battery temperature for charging. It is for lead-acid batteries, by the Modbus PDF. **18kPV:** What it does isn't traced. **XR 60:** The firmware compares it with a temperature, with a margin of 5 °C. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- **Signed, 0.1 °C.** The Modbus PDF prints the range as `0-65536`, which is a typo (65535) and wrong in kind: the value is int16, so
  the default −20.0 °C reads as 65336 if taken as unsigned.
- **They set a lead-acid temperature window:** HR 106/107 for discharge, HR 108/109 for charge. Lithium packs report their own limits
  over the BMS CAN.
- **Unused on the 12000XP and 6000XP:** both store and serve the values, but nothing acts on them. On the 18kPV the effect isn't traced.
- **On no screen** of any model.
- **Same defaults and write limits on all three models:**

  | reg | default | writes accept (raw) |
  |---|---|---|
  | HR 106 | −200 (−20.0 °C) | any negative value up to 100 (10.0 °C) |
  | HR 107 | 550 (55.0 °C) | 300-32767 (30.0 °C and up) |
  | HR 108 | 0 (0.0 °C) | as HR 106 |
  | HR 109 | 400 (40.0 °C) | as HR 107 |

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 106 | TemprLowerLimitDischg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus -32768..100 (-200) |
| HR 107 | TemprUpperLimitDischg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus 300-32767 (550) |
| HR 108 | TemprLowerLimitChg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus -32768..100 (0) |
| HR 109 | TemprUpperLimitChg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus 300-32767 (400) |

### Where each register lives

| reg | served from (raw) | settings offset | in our persistence map |
|---|---|---|---|
| HR 106 | u16 `0x2000c8fb` | `+0x9f` | no |
| HR 107 | u16 `0x2000c8fd` | `+0xa1` | yes |
| HR 108 | u16 `0x2000c8ff` | `+0xa3` | no |
| HR 109 | u16 `0x2000c901` | `+0xa5` | yes |

- **Shown as:** nothing, with either battery type ([trace](#trace-evidence-12000xp)).

### Writes and side-effects

- **Accepted values** are the ones under [Behavior](#behavior); anything else gets exception 3. The check (`sub_0801f596`
  `0x08020bf0`-`0x08020cac`) compares signed. The window doesn't depend on the battery type.
- **Black box** (fresh boot per value):

  | reg | accepted (°C) | exception 3 (°C) |
  |---|---|---|
  | HR 106 | −3276.8, −20.0, 0, 10.0 | 10.1, 3276.7 |
  | HR 107 | 30.0, 55.0, 3276.7 | 0, 29.9, −3276.8 (`0x8000`) |
  | HR 108 | −0.1, 10.0 | 10.1 |
  | HR 109 | 30.0 | 29.9, −3276.8 (`0x8000`) |

- **Persisted:** the factory keeps all four over a cold boot. Selecting lead-acid doesn't change them: there are no lead-acid defaults
  for them.
- **Gap in our firmware (T03/T12):** ours persists only HR 107 and HR 109 ([`settings_map.h`](../../../include/inv/settings_map.h)).
  HR 106 boots `0` in ours, listed as **"known-diff: no HR default"** in the T23 sweep
  ([`regsweep_expected.py`](../../../tests/regsweep_expected.py)). HR 108 has the same gap, but it doesn't show because its default is 0.

### Why these ratings

| field | basis |
|---|---|
| HR 106-109 | **n/a (unused):** the only ARM readers are the config load, the getter and the writer, and no byte of DSP blocks 0-11 moves ([sweep](#no-dsp-block-carries-them-12000xp); [rule](provenance.md#never-used-fields-owner-decision-2026-12)). The names are the Modbus PDF's (p.20) alone: no HMI field, and the 12000XP manual §14 and portal §16 have no battery temperature limit (searched: temperature, °C, lead-acid) |
| unit, range, default | **medium:** the signed compare and the boot values (`reg_ram_trace`) fit the Modbus PDF's 0.1 °C. No other document gives a range or default |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 106 110 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 106 | TemprLowerLimitDischg | °C | 0.1 (signed) | 1 | no | medium | Modbus -32768..100 (-200) |
| HR 107 | TemprUpperLimitDischg | °C | 0.1 (signed) | 1 | no | medium | Modbus 300-32767 (550) |
| HR 108 | TemprLowerLimitChg | °C | 0.1 (signed) | 1 | no | medium | Modbus -32768..100 (0) |
| HR 109 | TemprUpperLimitChg | °C | 0.1 (signed) | 1 | no | medium | Modbus 300-32767 (400) |

- **Served from:** s16 `0x200089f0` (HR 106), `0x200089f2` (HR 107), `0x200089f4` (HR 108), `0x200089f6` (HR 109).
- **Shown as:** nothing. No `51xx` settings VP reads `0x200089f0`-`0x200089f7` (`tools/dwin_vp_trace.py --settings`), and the LCD's
  `Lead-acid` block (p26/p33) has only Absorb, Float and Start-derate voltages.
- **Writes** (`tools/write6k.py --18kpv`): HR 106 and 108 take any signed value up to 100 (see [Conflicts](#conflicts)); HR 107 and 109
  take 300-32767.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 106-109 | **medium:** firmware trace + Modbus PDF. No LCD field, and the 18kPV manual has no temperature-limit setting; it mentions only an optional lead-acid temperature sensor (p.23; searched: temperature, °C, lead-acid, limit) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 106 | TemprLowerLimitDischg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus -32768..100 (-200) |
| HR 107 | TemprUpperLimitDischg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus 300-32767 (550) |
| HR 108 | TemprLowerLimitChg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus -32768..100 (0) |
| HR 109 | TemprUpperLimitChg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus 300-32767 (400) |

### Where each register lives (6000XP)

| reg | served from (raw) | default |
|---|---|---|
| HR 106 | u16 `0x2000644b` | 65336 (= −200) |
| HR 107 | u16 `0x2000644d` | 550 |
| HR 108 | u16 `0x2000644f` | 0 |
| HR 109 | u16 `0x20006451` | 400 |

- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`). The 6000XP manual v1.7.3 is silent.
- **Writes** (`tools/write6k.py`): HR 106 and 108 take a signed value up to 100 (10.0 °C); HR 107 and 109 take 300-32767 (30.0 °C and up).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 106-109 | **n/a (unused):** the only ARM code touching them is the defaults, the sanitizer, the getter and the writer, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control). [Rule and method](provenance.md#never-used-fields-owner-decision-2026-12) |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 106 | TemprLowerLimitDischg | °C | 0.1 (signed) | 1 | no | medium | Modbus -32768..100 (-200) |
| HR 107 | TemprUpperLimitDischg | °C | 0.1 (signed) | 1 | no | medium | Modbus 300-32767 (550) |
| HR 108 | TemprLowerLimitChg | °C | 0.1 (signed) | 1 | no | medium | Modbus -32768..100 (0) |
| HR 109 | TemprUpperLimitChg | °C | 0.1 (signed) | 1 | no | medium | Modbus 300-32767 (400) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 106 | `0x2000d674` u16 |
| HR 107 | `0x2000d676` u16 |
| HR 108 | `0x2000d678` u16 |
| HR 109 | `0x2000d67a` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 106 to HR 109 | **medium:** the firmware compares it with a temperature, with a 5.0 °C margin |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 106 | TemprLowerLimitDischg | — | — | — | no | n/a (inherited) | Modbus -32768..100 (0) |
| HR 107 | TemprUpperLimitDischg | — | — | — | no | n/a (inherited) | Modbus 300-32767 (0) |
| HR 108 | TemprLowerLimitChg | — | — | — | no | n/a (inherited) | Modbus -32768..100 (0) |
| HR 109 | TemprUpperLimitChg | — | — | — | no | n/a (inherited) | Modbus 300-32767 (0) |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 106 TemprLowerLimitDischg | Modbus PDF p.20 | `TemprLowerLimitDischg` | lead-acid low-temperature limit for discharge, 0.1 °C, 0-65536 |
| HR 107 TemprUpperLimitDischg | Modbus PDF p.20 | `TemprUpperLimitDischg` | lead-acid high-temperature limit for discharge, 0.1 °C, 0-65536 |
| HR 108 TemprLowerLimitChg | Modbus PDF p.20 | `TemprLowerLimitChg` | lead-acid low-temperature limit for charge, 0.1 °C, 0-65536 |
| HR 109 TemprUpperLimitChg | Modbus PDF p.20 | `TemprUpperLimitChg` | lead-acid high-temperature limit for charge, 0.1 °C, 0-65536 |
| HR 106-109 | others | — | silent (no screen on any model; no EG4 or Lux manual entry; not in the Monitor Center Overview) |

The Monitor Center is silent on HR 106-109.

### Trace evidence (12000XP)

- **Modbus end:** HR getter `sub_0801d48c` reads `0x2000c8fb` / `c8fd` / `c8ff` / `c901` (settings `+0x9f/+0xa1/+0xa3/+0xa5`, u16, raw — probe `0x1234 → 0x1234`).
- **Write end:** `sub_0801f596` stores each to the same offset after the signed window checks ([limits](#writes-and-side-effects)) and sets the settings-dirty flag (`0x2000db4f |= 1`), i.e. they persist.
- **HMI end:** none. No Settings or Data field renders these on the 12000XP, in lithium **or lead-acid** mode (every page crawled with
  Battery Type = Lead-Acid, set through the HMI's own Common › SET; see [HR147_148](HR147_148-battery-capacity.md#how-the-battery-type-is-selected)).
  No HMI function touches `+0x9f..+0xa6`, and the image holds no literal pointer into it.
- **ARM readers:** `ramxref` finds only the flash loader `sub_08012cd8`, the getter and the write handler. It doesn't resolve block
  copies such as a DSP config snapshot, so the DSP sweep is what proves them unused.

### No DSP block carries them (12000XP)

HR 106 0 vs 10, HR 107 450 vs 500, HR 108 0 vs 10 and HR 109 350 vs 400 each store and move no byte of any DSP block. Each value was
written on its own fresh boot of ceaa-07xx, then DSP config blocks 0-11 were built and compared over the full 64-byte frame, residue
offsets included. The control, HR 21 bit 1, moves block 0 `0x2c` in the same run.

### Conflicts

- **18kPV lower limits (HR 106, 108):** the static read of the write handler says the value is checked byte by byte (low byte ≤ 100),
  while the emulated writes accept any signed value up to 100. Not reconciled.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Flash persistence (T03):** HR 107 (`+0xa1`) and HR 109 (`+0xa5`) are pinned in the
  shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py))
  and round-trip **cross-image** in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py)
  (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`).
- **Whole-surface parity (T23):** HR 106-109 are read on both images and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py): HR 106 is a tracked
  **known-diff: no-default** (ours boots 0), HR 107-109 match once seeded. Adding HR
  106/108 to the persistence map is the follow-on that closes the lower-limit defaults gap.
- **Write windows (factory oracle):** [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py)
  `test_leadacid_hr_write_windows` pins the signed windows above (HR 106/108 ≤ +10.0 °C
  incl. negatives; HR 107/109 30.0-3276.7 °C), each on a fresh boot.
  `test_battery_type_write_loads_leadacid_defaults` checks that a battery-type change leaves
  all four alone. Not yet tested: our validator against these windows.

## History

- 2026-12, [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): HR 106-109 went from medium (unit and sign; the
  12000XP name was low) to n/a (unused) on the 12000XP and 6000XP.
- HR 109's settings offset is `+0xa5` (T03 probe); docs/23 had `+0xa4`.
- HR 108 was first listed as a visible defaults gap in ours like HR 106. The factory boots it at 0, as ours does.
- The intro first said the inverter inhibits charge or discharge outside the window. No trace shows that on any model.
- 2026-12: the GridBOSS section was added.
