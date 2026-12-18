# HR 147-148 — battery capacity / nominal voltage

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | range | note |
|---|---|---|---|---|
| HR 147 | Battery capacity | Ah | 0-10000 | for unmatched batteries |
| HR 148 | Battery nominal Voltage | 0.1 V | 400-590 | for unmatched batteries |

## Side-effects of writing

**Manual battery parameters for "unmatched" (non-BMS) packs** — persisted to
config flash and used by the charge/discharge control (pushed to the DSP in the
config snapshot). For BMS packs these come from the pack over CAN1 instead
([`IR081_106-BMS`](IR081_106-BMS.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 147 | Battery capacity | battery capacity (HMI: Lead-acid Capacity) | Ah | 1 | 0 | no | medium | no | low (not served: reads constant 0, writes refused) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 148 | Battery nominal Voltage | battery nominal voltage | V | 0.1 | 1 | no | low | no | low (not served: reads constant 0, writes refused) | EG4-18KPV-12LV-Modbus-Protocol.pdf |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Battery capacity (HR 147) | name | "Battery capacity", for unmatched batteries (protocol p.23) | `Lead-acid Capacity:` Settings › Common p1/2, shown only when `Battery Type: Lead-Acid battery`; editor `sub_080092ac` loads `0x2000c8cc` (HR 147's RAM) into a staging buffer (`0x2000d7e8+8`) and writes it back on SET | "Lead-acid Capacity", total bank capacity (portal §16.1, p.66); not described in §14 | medium (label + RAM link static; value not render-proven) |
|  | unit / scale | Ah, 0-10000 | `Ah`, whole (`350Ah` drawn from the staging buffer) | — | medium |
|  | default | — | boot 150 (getter); the one lead-acid render showed `350Ah` (staging buffer not reloaded after a late battery-type seed) | — | low |
| Battery nominal Voltage (HR 148) | name | "Battery nominal Voltage", for unmatched batteries (p.23) | no HMI code touches `0x2000c8ce` (only config load/save, getter, setter) | not mentioned | low |
|  | unit / scale | 0.1 V, 400-590 | — (served raw; boot 480 = 48.0 V) | — | medium (factory write check enforces exactly 400-590 — black-box test + PDF agree; meaning still PDF-only) |

### Trace evidence

- **Modbus end:** `sub_0801d48c` HR 147 → `0x2000c8cc` (settings `+0x70`, u16 raw), HR 148 → `0x2000c8ce` (`+0x72`, raw). The getter's HR 204 case reads the same `0x2000c8cc` (boot 150) — an alias.
- **HMI end:** `sub_080092ac` case 0 copies `+0x70` → staging `0x2000d7e8+8` together with the battery-type bits of `0x2000c867`; a later case stores it back to `+0x70`.
- **Render attempts:** Common p1 with `Battery Type` = lead-acid seeded late showed `Lead-acid Capacity: 350Ah` (staged value, not the seeded `c8cc`); seeding `c8cc=234` with lead-acid at boot made the emulated draw stop after the Battery Type row (harness gap). So the HR 147 ⇄ field link is static only.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 147 149 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 147/148 read constant 0 and every write is refused on FAAB-1Bxx. The LCD's `Bat capacity` field (Data › Battery) is BMS data; see [`IR081_106`](IR081_106-BMS.md#18kpv) IR 97.

### Terminology / discrepancies

- PDF "Battery capacity" vs HMI/manual "Lead-acid Capacity"; the 12000XP only exposes it for lead-acid packs. The Data › Battery `BatCapacity` row is the BMS-reported capacity (IR side), a different quantity.
- HR 204 serves the same RAM as HR 147 on this image.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Flash persistence (T03):** HR 147 (BatCapacity) is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)). HR 148 (BatNominalVolt) is not pinned — no test yet.
