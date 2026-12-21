# HR 106-109 — lead-acid temperature limits

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md). Spec-only (`idx`) group documented under T26.

| reg | name | unit | factory settings offset | factory boot | settings offset (ours) |
|---|---|---|---|---|---|
| HR 106 | TemprLowerLimitDischg | 0.1 °C, **signed** | `+0x9f` | −200 (−20.0 °C) | (not in ours) |
| HR 107 | TemprUpperLimitDischg | 0.1 °C, signed | `+0xa1` | 550 (55.0 °C) | `+0xa1` |
| HR 108 | TemprLowerLimitChg | 0.1 °C, **signed** | `+0xa3` | 0 (0.0 °C) | (not in ours) |
| HR 109 | TemprUpperLimitChg | 0.1 °C, signed | `+0xa5` | 400 (40.0 °C) | `+0xa5` |

The **lead-acid battery temperature window** — the lower/upper limits for discharge
(HR 106/107) and charge (HR 108/109). Outside the window the inverter inhibits the
corresponding battery operation (a lead-acid protection; lithium packs report their
own limits over the BMS CAN).

## Classification / provenance

**Persisted settings.** HR 107 (`+0xa1`) and HR 109 (`+0xa5`) are in our persistence
map ([`settings_map.h`](../../../include/inv/settings_map.h)) and survive a cold boot;
their offsets were pinned by the T03 probe (the docs/23 note "+0xa4 was wrong" for
HR 109 is corrected here to `+0xa5`). HR 106 shows **"known-diff: no HR default"** in
the T23 sweep ([`regsweep_expected.py`](../../../tests/regsweep_expected.py)) — the
factory powers up with a provisioned default while ours boots `0`, so HR 106 (and its
charge-side twin HR 108) are a **settings-defaults gap** in ours (T03/T12): the factory
persists all four, ours currently persists only the two upper limits.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 106 | TemprLowerLimitDischg | Lead-acid discharge low-temperature limit | °C | 0.1 (int16 signed) | 1 | no | n/a (unused: ARM readers only config load, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (unit/sign), low (name)) | no | medium (firmware: s16 `0x200089f0`, default −200 = −20.0 °C; writes: any signed value up to 100 = 10.0 °C (`tools/write6k.py --18kpv`); no LCD field) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept a signed value up to 100 = 10.0 °C (0.1 °C), a low-temperature limit (`tools/write6k.py`); served from u16 `0x2000644b` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 107 | TemprUpperLimitDischg | Lead-acid discharge high-temperature limit | °C | 0.1 (int16 signed) | 1 | no | n/a (unused: ARM readers only config load, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (unit/sign), low (name)) | no | medium (firmware: s16 `0x200089f2`, default 550 = 55.0 °C, writes 300-32767; no LCD field) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept 300-32767 = 30.0 °C and up (0.1 °C), a high-temperature limit (`tools/write6k.py`); served from u16 `0x2000644d` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 108 | TemprLowerLimitChg | Lead-acid charge low-temperature limit | °C | 0.1 (int16 signed) | 1 | no | n/a (unused: ARM readers only config load, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (unit/sign), low (name)) | no | medium (firmware: s16 `0x200089f4`, default 0; writes: any signed value up to 100 = 10.0 °C (`tools/write6k.py --18kpv`); no LCD field) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept a signed value up to 100 = 10.0 °C (0.1 °C), a low-temperature limit (`tools/write6k.py`); served from u16 `0x2000644f` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 109 | TemprUpperLimitChg | Lead-acid charge high-temperature limit | °C | 0.1 (int16 signed) | 1 | no | n/a (unused: ARM readers only config load, getter, writer; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was medium (unit/sign), low (name)) | no | medium (firmware: s16 `0x200089f6`, default 400 = 40.0 °C, writes 300-32767; no LCD field) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept 300-32767 = 30.0 °C and up (0.1 °C), a high-temperature limit (`tools/write6k.py`); served from u16 `0x20006451` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 106 TemprLowerLimitDischg | Modbus PDF p.20 | `TemprLowerLimitDischg` | lead-acid low-temperature limit for discharge, 0.1 °C, 0-65536 |
| HR 107 TemprUpperLimitDischg | Modbus PDF p.20 | `TemprUpperLimitDischg` | lead-acid high-temperature limit for discharge, 0.1 °C, 0-65536 |
| HR 108 TemprLowerLimitChg | Modbus PDF p.20 | `TemprLowerLimitChg` | lead-acid low-temperature limit for charge, 0.1 °C, 0-65536 |
| HR 109 TemprUpperLimitChg | Modbus PDF p.20 | `TemprUpperLimitChg` | lead-acid high-temperature limit for charge, 0.1 °C, 0-65536 |
| HR 106-109 | others | — | silent (no screen on any model; no EG4 or Lux manual entry; not in the Monitor Center Overview) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 106 TemprLowerLimitDischg | Lowest battery temperature for discharge (lead-acid, per the Modbus PDF), signed 0.1 °C. Default −20.0 °C; writes take any negative value up to +10.0 °C on all three models. What the inverter does at the limit is not traced. | — (silent) |
| HR 107 TemprUpperLimitDischg | Highest battery temperature for discharge, signed 0.1 °C. Default 55.0 °C; writes take 30.0 °C and up (raw 300-32767). Effect not traced. | — (silent) |
| HR 108 TemprLowerLimitChg | Lowest battery temperature for charge, signed 0.1 °C. Default 0.0 °C; writes take any negative value up to +10.0 °C. Effect not traced. | — (silent) |
| HR 109 TemprUpperLimitChg | Highest battery temperature for charge, signed 0.1 °C. Default 40.0 °C; writes take 30.0 °C and up (raw 300-32767). Effect not traced. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| HR 106-109 | name | `TemprLowerLimitDischg` / `TemprUpperLimitDischg` / `TemprLowerLimitChg` / `TemprUpperLimitChg`, lead-acid temperature low/high limits for discharge/charge (Modbus PDF p.20) | not on any 12000XP screen with either battery type (2026-12 lead-acid re-crawl of every Settings and Data page; no HMI function touches `+0x9f..+0xa6`, and the image holds no literal pointer into it; `ramxref` finds only the flash loader `sub_08012cd8`, the getter and the write handler) | not mentioned (12000XP manual §14 and the portal §16 have no battery temperature-limit setting; searched: temperature, °C, lead-acid) | low |
|  | unit / scale | 0.1 °C, range printed `0-65536` (unsigned) | — ; firmware: write handler compares signed (`≥ 0x8000` treated as negative), factory boot values −200 / 550 / 0 / 400 read naturally as −20.0 / 55.0 / 0.0 / 40.0 °C | — | medium (firmware + Modbus PDF agree on 0.1 °C, no rating signal: no HMI field, 12000XP manual silent; the Modbus PDF's unsigned range is wrong — the value is int16) |
|  | range | 0-65536 | Modbus write (`sub_0801f596` @0x08020bf0..0x08020cac): lower limits (106, 108) accept any negative value or ≤ +10.0 °C (raw ≤ 100); upper limits (107, 109) accept +30.0 °C .. +3276.7 °C (raw 300..0x7fff). **Black-box confirmed** (fresh boot per value): HR 106 −3276.8 / −20.0 / 0 / +10.0 °C accept, +10.1 / +3276.7 reject:3; HR 108 −0.1 / +10.0 accept, +10.1 reject:3; HR 107 0 / 29.9 reject:3, 30.0 / 55.0 / 3276.7 accept, 0x8000 (−3276.8) reject:3; HR 109 29.9 reject:3, 30.0 accept, 0x8000 reject:3. The window does not depend on the battery type | — | medium (static + black-box; no document gives a range but the Modbus PDF's meaningless 0-65536) |
|  | default | — | factory boot −20.0 / 55.0 / 0.0 / 40.0 °C (`reg_ram_trace`) | — | medium (firmware only) |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c` reads `0x2000c8fb` / `c8fd` / `c8ff` / `c901` (settings `+0x9f/+0xa1/+0xa3/+0xa5`, u16, raw — probe `0x1234 → 0x1234`).
- **Write end:** `sub_0801f596` stores each to the same offset after the signed window checks above and sets the settings-dirty flag (`0x2000db4f |= 1`), i.e. they persist.
- **HMI end:** none. No Settings or Data field renders these on the 12000XP, in lithium **or lead-acid** mode (2026-12 re-crawl with Battery Type = Lead-Acid, set through the HMI's own Common › SET; see [HR147_148](HR147_148-battery-capacity.md#how-the-battery-type-is-selected)). Selecting lead-acid does not change them either: no lead-acid defaults exist for these four.
- **No consumer found on the ARM:** besides config load, getter and setter, `ramxref` finds no reader. Block copies such as a DSP config snapshot are not resolved by that tool, so this alone did not prove "unused". The 2026-12 DSP sweep below closes that gap.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 106 110 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 106-109 are stored as s16 at `0x200089f0`-`0x200089f6`. The factory defaults are −200, 550, 0 and 400 (0.1 °C).

- **Write checks:** the lower limits (106, 108) are checked byte by byte (low byte ≤ 100). The upper limits (107, 109) need 300-32767.
- No LCD variable carries them: no `51xx` settings VP reads `0x200089f0`-`0x200089f7` (`tools/dwin_vp_trace.py --settings`), and the LCD's `Lead-acid` block (p26/p33) has only Absorb, Float and Start-derate voltages.
- The 18kPV manual has no temperature-limit setting either. It mentions only an optional lead-acid temperature sensor (18kPV manual p.23); searched: temperature, °C, lead-acid, limit. So they stay **medium** (firmware trace + Modbus PDF).

### Never used on the 12000XP (2026-12)

HR 106-109 now rate **n/a (unused)** on the 12000XP under the [never used](provenance.md#never-used-fields-owner-decision-2026-12) rule. This closes the gap noted above (block copies weren't resolved): HR 106 0 vs 10, HR 107 450 vs 500, HR 108 0 vs 10 and HR 109 350 vs 400 each store and move no byte of any DSP block. Sweep: each value written on its own fresh boot of ceaa-07xx, then DSP config blocks 0-11 built and compared over the full 64-byte frame, residue offsets included; control HR 21 bit 1 moves block 0 `0x2c` in the same run. The Modbus PDF names are kept in the description rows.

### Never used on the 6000XP (2026-12)

HR 106-109 also rate **n/a (unused)** on the 6000XP: only the defaults write them, nothing reads them besides the getter and writer, and no DSP byte moves. Rule: [never used](provenance.md#never-used-fields-owner-decision-2026-12). Method and evidence: [provenance.md, 6000XP pass](provenance.md#never-used-fields-owner-decision-2026-12).

### Terminology / discrepancies

- **Corrected:** HR 108's factory boot value is 0 (0.0 °C), which ours also boots, so only HR 106 is a visible defaults gap; both lower limits are still missing from our persistence map.
- Modbus PDF range `0-65536` is both a typo (65535) and wrong in kind: the firmware treats these as signed.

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

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 106 | TemprLowerLimitDischg | u16 `0x2000644b` raw | `65336` | silent |
| HR 107 | TemprUpperLimitDischg | u16 `0x2000644d` raw | `550` | silent |
| HR 108 | TemprLowerLimitChg | u16 `0x2000644f` raw | `0` | silent |
| HR 109 | TemprUpperLimitChg | u16 `0x20006451` raw | `400` | silent |
