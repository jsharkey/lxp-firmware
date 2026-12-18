# HR 149-151 — lead-acid equalization

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md). Spec-only (`idx`) group documented under T26.

| reg | name | unit | settings offset (ours) |
|---|---|---|---|
| HR 149 | EqualizationVolt | 0.1 V (PDF prints no unit; range 500-590) | (factory-persisted; not in ours) |
| HR 150 | EqualizationInterval | day | (factory-persisted; not in ours) |
| HR 151 | EqualizationTime | hour (PDF + manual; earlier "min" was wrong) | `+0x7c` |

The **lead-acid equalization charge** parameters: the equalization target voltage
(HR 149), how often an equalization cycle runs (HR 150, in days), and how long it lasts
(HR 151, in hours, 0-24). Equalization is a periodic controlled overcharge that balances
flooded/lead-acid cells; lithium packs ignore it.

## Classification / provenance

**Persisted settings.** HR 151 (EqualizationTime, `+0x7c`) is in our persistence map
([`settings_map.h`](../../../include/inv/settings_map.h)) and the shared persistence
contract. HR 149 and HR 150 show **"known-diff: no HR default"** in the T23 sweep
([`regsweep_expected.py`](../../../tests/regsweep_expected.py)) — the factory powers up
with provisioned equalization voltage/interval while ours boots `0`, a
**settings-defaults gap** (ours persists only the time).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 149 | EqualizationVolt | equalization voltage | V | 0.1 | 1 | no | medium | no | low (not served: reads constant 0, writes refused) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 150 | EqualizationInterval | equalization interval | day | 1 | 0 | no | medium | no | low (not served: reads constant 0; writes acknowledged and not stored) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 151 | EqualizationTime | equalization duration | h | 1 | 0 | no | medium | no | low (not served: reads constant 0; writes acknowledged and not stored) | EG4-18KPV-12LV-Modbus-Protocol.pdf |

"medium" here = PDF and the manual's **portal** list agree, the register's RAM is traced, but there is **no LCD field** to render (§14 has no equalization item; the factory HMI code never touches this RAM).

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| EqualizationVolt (HR 149) | name | `EqualizationVolt`, cell balancing voltage (protocol p.23) | no field | "Equalization Voltage(V)", lead-acid only (portal §16.3, p.68) | medium |
|  | unit / scale | unit column blank; range 500-590 → 0.1 V | — (served raw, boot **588** = 58.8 V) | V, 50-59 V; set 0 for lithium in lead-acid mode | medium (scale inferred from range + boot value + manual's volts) |
| EqualizationInterval (HR 150) | name | `EqualizationInterval` (p.23) | no field | "Equalization Period(Days)" (p.68) | medium |
|  | unit / range | day, 0-365 | — (boot **30**) | days, 0-365 | medium |
| EqualizationTime (HR 151) | name | `EqualizationTime`, duration (p.23) | no field | "Equalization Time(Hours)" (p.68) | medium |
|  | unit / range | **hour**, 0-24 | — (boot 0) | hours, 0-24 | medium — **this file previously said minutes; no source supports that** |

### Trace evidence

- **Modbus end:** `sub_0801d48c` HR 149/150/151 → `0x2000c8d4/d6/d8` (settings `+0x78/+0x7a/+0x7c`, u16 raw, probe `0x1234 → 0x1234`).
- **Other readers:** `tools/ramxref.py` lists only config load/save (`sub_08012cd8`, `sub_08013808`), getter, setter, the DSP-push builders `sub_08024716` / `sub_08025028`, and (HR 150/151) `sub_08034158`. No HMI (0x0800xxxx editor) code.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 149 152 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 149-151 aren't served: they read constant 0. HR 149 writes are refused; HR 150/151 writes are acknowledged and not stored.

### Terminology / discrepancies

- PDF "cell balancing voltage / equilibrium duration" vs manual "Equalization Voltage / Period / Time" — same settings.
- Unit of HR 151: PDF and manual both say hours; the earlier "min" in this file is corrected.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Flash persistence (T03):** HR 151 (EqualizationTime, `+0x7c`) is pinned in the
  shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py))
  and round-trips **cross-image** in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py)
  (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`).
- **Whole-surface parity (T23):** HR 149-151 are read on both images and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py): HR 149/150 are tracked
  **known-diff: no-default** (ours boots 0), HR 151 round-trips. Adding HR 149/150 to
  the persistence map closes the remaining equalization defaults gap.
