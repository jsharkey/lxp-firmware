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

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 106 | TemprLowerLimitDischg | Lead-acid discharge low-temperature limit | °C | 0.1 (int16 signed) | 1 | no | medium (unit/sign), low (name) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 107 | TemprUpperLimitDischg | Lead-acid discharge high-temperature limit | °C | 0.1 (int16 signed) | 1 | no | medium (unit/sign), low (name) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 108 | TemprLowerLimitChg | Lead-acid charge low-temperature limit | °C | 0.1 (int16 signed) | 1 | no | medium (unit/sign), low (name) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 109 | TemprUpperLimitChg | Lead-acid charge high-temperature limit | °C | 0.1 (int16 signed) | 1 | no | medium (unit/sign), low (name) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| HR 106-109 | name | `TemprLowerLimitDischg` / `TemprUpperLimitDischg` / `TemprLowerLimitChg` / `TemprUpperLimitChg`, lead-acid temperature low/high limits for discharge/charge (protocol p.20) | not on any 12000XP screen (no HMI function touches `+0x9f..+0xa6`; `ramxref` finds only the flash loader `sub_08012cd8`, the getter and the write handler) | not mentioned | low |
|  | unit / scale | 0.1 °C, range printed `0-65536` (unsigned) | — ; firmware: write handler compares signed (`≥ 0x8000` treated as negative), factory boot values −200 / 550 / 0 / 400 read naturally as −20.0 / 55.0 / 0.0 / 40.0 °C | — | medium (firmware + PDF agree on 0.1 °C; PDF's unsigned range is wrong — the value is int16) |
|  | range | 0-65536 | Modbus write (`sub_0801f596` @0x08020bf0..0x08020cac): lower limits (106, 108) accept any negative value or ≤ +10.0 °C (raw ≤ 100); upper limits (107, 109) accept +30.0 °C .. +3276.7 °C (raw 300..0x7fff) | — | medium (firmware only) |
|  | default | — | factory boot −20.0 / 55.0 / 0.0 / 40.0 °C (`reg_ram_trace`) | — | medium (firmware only) |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c` reads `0x2000c8fb` / `c8fd` / `c8ff` / `c901` (settings `+0x9f/+0xa1/+0xa3/+0xa5`, u16, raw — probe `0x1234 → 0x1234`).
- **Write end:** `sub_0801f596` stores each to the same offset after the signed window checks above and sets the settings-dirty flag (`0x2000db4f |= 1`), i.e. they persist.
- **HMI end:** none — no Settings or Data field renders these on the 12000XP.

### Terminology / discrepancies

- **Corrected:** HR 108's factory boot value is 0 (0.0 °C), which ours also boots, so only HR 106 is a visible defaults gap; both lower limits are still missing from our persistence map.
- PDF range `0-65536` is both a typo (65535) and wrong in kind: the firmware treats these as signed.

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
