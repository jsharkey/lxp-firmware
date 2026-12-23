# HR 147-148 — battery capacity / nominal voltage

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 147 | Battery capacity | Battery capacity (setting) | The capacity of a battery without BMS communication, such as lead-acid. **12000XP:** It follows the capacity index in HR 0 bits 10-14. Set it directly only when that index is 31, custom. Choosing lead-acid sets 350. **6000XP:** Used only when the capacity index in HR 0 bits 10-14 is 31, custom. **18kPV/XR 60:** Not served. | HMI trace |
| HR 148 | Battery nominal Voltage | Battery nominal voltage | The nominal voltage of a battery without BMS communication, by the Modbus PDF. **12000XP:** What uses it isn't traced. **18kPV/XR 60:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- **Both describe a battery without BMS comms** (lead-acid, "unmatched" in the Modbus PDF). With a BMS pack these values come
  over CAN1 instead ([`IR081_106-BMS`](IR081_106-BMS.md)).
- **HR 147 usually follows HR 0.** On the 12000XP and 6000XP, HR 0 bits 10-14 hold the `Lead-acid Capacity` index. Set HR 147
  directly only when that index is 31 (custom). On the 12000XP the next HR 0 change overwrites it otherwise.
- **HR 148 is served on the 12000XP and 6000XP but shown on neither**, and nothing on the 6000XP uses it.
- **The 18kPV serves neither.** They read 0, and its LCD's `Lead capacity(Ah)` is another register.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 147 | Battery capacity | Ah | 1 | 0 | yes | very high | Modbus 1-65535; PDF 0-10000 (150) |
| HR 148 | Battery nominal Voltage | V | 0.1 | 1 | no | low | Modbus 400-590 (480) |

### Where each register lives

| reg | served from | shown as |
|---|---|---|
| HR 147 | u16 `0x2000c8cc` raw (settings `+0x70`); HR 204 serves the same RAM | `Lead-acid Capacity:` Settings › Common p1/2, only with `Battery Type: Lead-Acid battery`; `Customized Capacity` when that is `Custom`; Data › Battery p2 `BatCapacity`, 1 dp, in lead-acid mode |
| HR 148 | u16 `0x2000c8ce` raw (settings `+0x72`) | nothing, with either battery type |

### Writes and side-effects

- **HR 147** accepts 1-65535 (0 gets exception 3). **HR 148** accepts raw 400-590, whatever the battery type.
- Both are **manual battery parameters for "unmatched" (non-BMS) packs**, persisted to config flash and used by the
  charge/discharge control (pushed to the DSP in the config snapshot). For HR 148 that use [isn't traced](#conflicts).
- **IR 97 reads back HR 147 on a lead-acid system.** The battery-summary aggregator `fn_FreedWON` copies HR 147 into the
  block that IR 97 / Data › Battery `BatCapacity` serve (`0x2000d7c0`).
- **Selecting lead-acid** (on the HMI or by a Modbus write of HR 0) loads **350 Ah** into HR 147.

**The lead-acid capacity is really an index in HR 0.** For a lead-acid battery, HR 0 bits 10-14 (the Lithium Type field for a
lithium battery) hold the `Lead-acid Capacity` choice:

| index n | HR 147 |
|---|---|
| 0-30 | **50 × (n + 1) Ah** (50-1550 Ah). 350 Ah is index 6, the value in the default HR 0 word `0x99c0` |
| 31 | `Custom`: HR 147 is left alone, and a second HMI row, `Customized Capacity`, sets it directly in 1 Ah steps, 1-65535 |

The battery defaults loader `sub_08012bae` sets HR 147 from the index if the battery type is 0 or 1 and n < 31
(`0x08012c7a`-`0x08012caa`). It runs on an HMI SET or a Modbus HR 0 write that changes bits 8-9 or 10-14. So a Modbus write
of HR 147 alone is stored and used, but the HMI still shows the index's value, and the next HR 0 change overwrites it
unless the index is 31.

### How the battery type is selected

The **Battery Type** is bits 8-9 of the settings halfword at `0x2000c867`, which is
served raw as **HR 0** ([HR000_001](HR000_001-model-code.md); not in the Modbus PDF): **0** = no battery, **1** =
lead-acid, **2** = lithium (the bare-boot value `0x9ac0` is lithium, Lithium Type 6
`Lux` in bits 10-14). Two routes set it, and both end in the same defaults loader:

- **HMI:** Settings › Common p1, Battery Type group (wrench icon) → `Battery Type`
  → `Lead-Acid battery` → `SET` ("set ok" pop-up). The SET handler in
  `sub_080092ac` stores `0x99c0` to `0x2000c867` (with the default capacity index, 6), which also
  sets HR 147 ([above](#writes-and-side-effects)), and the config is saved to internal flash.
- **Modbus:** a func-`0x06` write of HR 0 (`sub_0801f596` @`0x0801fa74`). If bits
  8-9 or 10-14 change, the handler calls `sub_08012bae`, the battery-type
  defaults loader. Black-box, a fresh boot then `HR 0 = 0x99c0` is accepted and
  reads back as `0x99c0`.

Either route makes the same changes. HR 99 goes 57.4 → 56.4 V, HR 120's low byte
`0x90` → `0` (Discharge Control `Use SOC` → `Use Vol`) and HR 147 150 → 350 Ah.
HR 100-102, 106-109, 144 and 148-151 do not change. This matches the manual's
note that changing the battery type resets the other settings to their defaults
(12000XP manual §16.1, p.66). The battery type gates other things too: HR 144 is writable only in
lead-acid mode ([HR099_102](HR099_102-leadacid-charge.md)), IR 4 changes source
([IR004](IR004-Vbat.md)), and Data › Battery greys out the BMS-only rows
([IR081_106](IR081_106-BMS.md)).

**Lead-acid-only screen rows** (crawl of every Settings and Data page in
lead-acid mode, compared with the lithium crawl): Common p1 swaps
`Lithium Type` for `Lead-acid Capacity` (HR 0 bits 10-14, which sets HR 147), plus
`Customized Capacity` (HR 147 directly) when that is `Custom`; Charge p1 adds
`Lead-Acid Floating Voltage` (HR 144). Data › Battery shows `-` for SOH, Vcut,
Vcellmax/min, Tcellmax/min, CycleCnt and BMSEvent1/2, and `BatCapacity` /
`Vchgref` follow the HR settings (HR 147; HR 99/144/149 by charge stage).
DisCharge p1 shows the `Use Vol` rows only because the type change resets HR 120.
Nothing else changes. No row anywhere shows HR 148, HR 150/151 or HR 106-109.

### Why these ratings

| field | basis |
|---|---|
| HR 147 | **very high:** HMI `Lead-acid Capacity` in Ah + 12000XP manual + Modbus PDF p.23. The manual names it for a lead-acid bank (§16.1, p.66), and its p.49 figure (Fig 14.7) prints `BatCapacity: 0.0Ah`, the field that renders HR 147's RAM in lead-acid mode. **Range: medium** (firmware and HMI only; the manual is silent). The Modbus PDF's 0-10000 differs at both ends (0 is refused, 10001 accepted), which isn't a conflict with the model's own sources. **Defaults: medium** (firmware, black-box and HMI agree; documents silent) |
| HR 148 | **low:** the meaning is from the Modbus PDF p.23 only. No screen shows it, no HMI code touches its RAM (only config load/save, getter and setter), and the 12000XP manual doesn't mention it. **Unit and range alone: medium** (the factory write check enforces exactly the PDF's 400-590) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 147 149 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 147 | Battery capacity | — | — | — | no | n/a (not served) | — |
| HR 148 | Battery nominal Voltage | — | — | — | no | n/a (not served) | — |

**Neither is served.** Both read a constant 0 and every write is refused.

- The LCD's `Lead capacity(Ah)` field on the Advanced page (18kPV manual p.50 text and figure) is served by another register:
  the HR bank serializer reads nothing for HR 147.
- The LCD's `Bat capacity` field (Data › Battery) is BMS data, IR 97 ([`IR081_106`](IR081_106-BMS.md#18kpv)).

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 147, HR 148 | **n/a (not served):** constant 0, writes refused |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 147 | Battery capacity | Ah | 1 | 0 | yes | very high | Modbus 1-65535; PDF 0-10000 (150) |
| HR 148 | Battery nominal Voltage | V | 0.1 | 1 | no | n/a (unused) | Modbus 400-590 (480) |

### Where each register lives (6000XP)

| reg | served from | 6000XP manual |
|---|---|---|
| HR 147 | u16 `0x2000641c` raw | p.40 setting 3: lead-acid battery capacity in Ah |
| HR 148 | u16 `0x2000641e` raw | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py capacity`):

| reg | field | LCD trace |
|---|---|---|
| HR 147 | Battery capacity | lead-acid boot, setting 03 with HR 0 bits 10-14 = 31 (`CU5`, custom): the next view (area 3, battery) shows u16 `0x2000641c`: seeded 87/456/1234 show `87`/`456`/`1.23` (1 Ah; thousands auto-range). With any other index the view shows the preset instead (HR 0 b10-14, [HR000](HR000_001-model-code.md#6000xp-serving-ccaa-xx12xx)), which is why the default boot shows `350` whatever this register holds |

**Writes** (`tools/write6k.py`):

- **HR 147** accepts 1-65535, with no upper limit.
- **HR 148** accepts 40.0-59.0 V (0.1 V). The boot sanitizer resets it to 48.0 V when it falls outside 40.0-60.0 V.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 147 | **very high:** LCD trace (setting 03) + 6000XP manual p.40 + Modbus PDF (battery capacity, Ah) |
| HR 148 | **n/a (unused):** the only ARM code touching it is the defaults routine, sanitizer, getter and writer, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control). [Rule and method](provenance.md#never-used-fields-owner-decision-2026-12). The Modbus PDF is the only source for the name |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 147 | Battery capacity | — | — | — | no | n/a (not served) | — |
| HR 148 | Battery nominal Voltage | — | — | — | no | n/a (not served) | — |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 147 | constant 0 |
| HR 148 | constant 0 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 147, HR 148 | **n/a (not served):** the register answers a constant and reads no RAM |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 147 Battery capacity | Modbus PDF p.23 | `Battery capacity` | battery capacity for unmatched batteries, Ah, 0-10000 |
|  | 12000XP HMI | `Lead-acid Capacity:` Settings › Common p1/2 (lead-acid only); `Customized Capacity` (index `Custom`); Data › Battery p2 `BatCapacity` | 50-1550 Ah list + `Custom`; whole Ah; Data shows 1 dp |
|  | 12000XP manual p.49 | `BatCapacity` (Fig 14.7, Data › Battery p2) | label with Ah |
|  | 6000XP LCD | setting 03, capacity view (with `CU5`) | whole Ah |
|  | 6000XP manual p.40 | setting 3 `Battery` | lead-acid step 2: enter the battery capacity (Ah) |
|  | Monitor Center Overview p.19, p.37 | `Battery Type` | for a battery without comms, pick its capacity after the type; a type change resets other settings |
|  | Monitor Center: 12000XP manual §16 p.66; 6000XP manual v1.6.3 p.27 | `Lead-acid Capacity` | total capacity of the lead-acid bank |
| HR 148 Battery nominal Voltage | Modbus PDF p.23 | `Battery nominal Voltage` | rated voltage for unmatched batteries, 0.1 V, 400-590 |
|  | others | — | silent (no screen on any model; no manual entry) |

| field | our description vs the Monitor Center |
|---|---|
| HR 147 Battery capacity | adds: the HR 0 index link, the custom path, the range and default |

The Monitor Center is silent on: HR 148 Battery nominal Voltage.

### Trace evidence (12000XP)

- **Modbus end:** `sub_0801d48c` HR 147 → `0x2000c8cc` (settings `+0x70`, u16 raw), HR 148 → `0x2000c8ce` (`+0x72`, raw). The getter's HR 204 case reads the same `0x2000c8cc` (boot 150) — an alias.
- **HMI end (write direction):** on Settings entry `sub_080092ac` case 0 stages HR 0 bits 8-9 → `0x2000d7e8`, bits 10-14 → `0x2000d7e9` (lead-acid) / `0x2000d7ea` (lithium), and HR 147 (`+0x70`) → `0x2000d7f0`. The `Lead-acid Capacity` drawer `sub_08009970` shows the `0x2000d7e9` index (0-31; 3 → `200Ah`, 30 → `1550Ah`, 31 → `Custom`, all seeded renders). The `Customized Capacity` drawer `sub_080099c8` (field-table entry 8) shows `0x2000d7f0` and is drawn only for index 31. On `SET`, the handler writes the index into HR 0 bits 10-14 (`0x08009578`) and, for index 31, copies `0x2000d7f0` into HR 147 (`0x08009588`). It then calls the defaults loader, which sets HR 147 = 50 × (n + 1) for any other index. **Custom render-and-write check:** seed HR 0 = `0x7dc1` (lead-acid, index 31) → Common p1 shows `Lead-acid Capacity: Custom` and `Customized Capacity: 150Ah`. Step it down three times (1 Ah per press) to 147, then press SET: HR 147's RAM went 150 → **147**. **Render-and-write check:** select lead-acid, step the field up with PA8 (350 → 400 → 450 → 500 → back to 450 with PC9; 50 Ah per press), then press SET. HR 147's RAM (`0x2000c8cc`) went 150 → **450**, and the screen showed `Lead-acid Capacity: 450Ah` (index 8).
- **HMI end (read direction):** in lead-acid mode `fn_FreedWON` copies `+0x70` → `0x2000d7c0` (@`0x08035d68`), which the Battery filler `sub_0800ded2` draws as `BatCapacity` (and IR 97 serves). **Render check:** lead-acid, then seed `0x2000c8cc = 234` → Data › Battery p2 `BatCapacity: 234.0Ah`. Over Modbus: `HR 0 = 0x99c0`, `HR 147 = 234` → IR 97 reads 234 (lithium boot: 0).
- **Write end:** black-box, fresh boot per value: HR 147 = 0 → reject:3; 1 / 50 / 10000 / 10001 / 0x8000 / 0xffff → accept, read back unchanged. HR 148 399 → reject:3, 400 / 590 accept, 591 → reject:3. HR 148 does not depend on the battery type.
- **Seeding trap:** the Common p1 field is a staged widget value, so it keeps showing `350Ah` after `c8cc` is seeded.

### Names and terminology

- The Modbus PDF's "Battery capacity" and the HMI's and 12000XP manual's "Lead-acid Capacity" are the same setting. The 12000XP exposes it only for lead-acid packs. The manual's §14 (Fig 14.17, p.53) lists only the Battery Type options.
- Data › Battery `BatCapacity` (IR 97) is the BMS-reported capacity for lithium. In lead-acid mode the firmware fills it from HR 147.

### Conflicts

- **HR 148 on the 12000XP:** this file says both registers are used by the charge/discharge control and pushed to the DSP, but the field's description says its use isn't traced, and on the 6000XP no DSP byte moves with it.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Flash persistence (T03):** HR 147 (BatCapacity) is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)). HR 148 (BatNominalVolt) is not pinned — no test yet.
- **Write windows / battery type (factory oracle):** [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py)
  `test_leadacid_hr_write_windows` pins HR 147 (0 refused; 1, 10001, 0xffff accepted) and
  HR 148 (400-590). `test_battery_type_write_loads_leadacid_defaults` pins the HR 0
  lead-acid write and the defaults it loads (HR 147 → 350, HR 99 → 564, HR 120 → 0, HR 148 unchanged).
  Not yet tested: the HMI SET path (manual render only, above) and IR 97 = HR 147 in lead-acid mode.

## History

- 2026-12, [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): HR 148 on the 6000XP went from medium to n/a (unused).
- 2026-12: the 12000XP `Lead-acid Capacity` row was described as a free number widget at `0x20001318` that SET copied into HR 147. It is an index in HR 0 bits 10-14.
- 12000XP: HR 147's unit was rated medium ("manual gives none") before the p.49 figure's Ah was counted.
- Data › Battery `BatCapacity` (IR 97) was said to be always BMS-reported. In lead-acid mode it is HR 147.
- The Common p1 field's `350Ah` after a seeded `c8cc` was put down to a stale staging buffer. The "draw stopped" runs were a harness bug, now fixed in `tools/arm_sim.py` (an exception taken inside a Thumb IT block; see docs/28).
