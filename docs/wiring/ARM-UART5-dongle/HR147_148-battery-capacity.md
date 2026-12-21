# HR 147-148 — battery capacity / nominal voltage

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | range | note |
|---|---|---|---|---|
| HR 147 | Battery capacity | Ah | 0-10000 (factory accepts 1-65535) | for unmatched batteries; the HMI's `Lead-acid Capacity` |
| HR 148 | Battery nominal Voltage | 0.1 V | 400-590 | for unmatched batteries |

## Side-effects of writing

**Manual battery parameters for "unmatched" (non-BMS) packs** — persisted to
config flash and used by the charge/discharge control (pushed to the DSP in the
config snapshot). For BMS packs these come from the pack over CAN1 instead
([`IR081_106-BMS`](IR081_106-BMS.md)).

In lead-acid mode the battery-summary aggregator `fn_FreedWON` copies HR 147 into
the block that IR 97 / Data › Battery `BatCapacity` serve (`0x2000d7c0`), so on a
lead-acid system **IR 97 reads back HR 147**. Selecting lead-acid (by the HMI or a
Modbus write of HR 0) loads the lead-acid default of **350 Ah** into HR 147.

**The lead-acid capacity is really an index in HR 0** (corrected 2026-12). For a
lead-acid battery, HR 0 bits 10-14 (the Lithium Type field for a lithium battery) hold
the `Lead-acid Capacity` choice. Values 0-30 mean **50 × (n + 1) Ah** (50-1550 Ah), and
31 means `Custom`. Whenever the battery defaults loader `sub_08012bae` runs (an HMI SET
or a Modbus HR 0 write that changes bits 8-9 or 10-14), it sets
`HR 147 = 50 × (n + 1)` if the battery type is 0 or 1 and n < 31 (`0x08012c7a`-`0x08012caa`).
The 350 Ah default is index 6, the value in the default HR 0 word `0x99c0`. With `Custom`,
the loader leaves HR 147 alone, and a second row, `Customized Capacity`, sets it directly
(below). A Modbus write of HR 147 alone is stored and used, but the HMI still shows the
index's value, and the next HR 0 change overwrites it unless the index is 31.

## How the battery type is selected

The **Battery Type** is bits 8-9 of the settings halfword at `0x2000c867`, which is
served raw as **HR 0** ([HR000_001](HR000_001-model-code.md); not in the Modbus PDF): **0** = no battery, **1** =
lead-acid, **2** = lithium (the bare-boot value `0x9ac0` is lithium, Lithium Type 6
`Lux` in bits 10-14). Two routes set it, and both end in the same defaults loader:

- **HMI:** Settings › Common p1, Battery Type group (wrench icon) → `Battery Type`
  → `Lead-Acid battery` → `SET` ("set ok" pop-up). The SET handler in
  `sub_080092ac` stores `0x99c0` to `0x2000c867`. It also writes the
  `Lead-acid Capacity` field's value to HR 147's RAM, and the config is saved to
  internal flash.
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

**Lead-acid-only screen rows** (2026-12 re-crawl of every Settings and Data page in
lead-acid mode, compared with the lithium crawl): Common p1 swaps
`Lithium Type` for `Lead-acid Capacity` (HR 0 bits 10-14, which sets HR 147), plus
`Customized Capacity` (HR 147 directly) when that is `Custom`; Charge p1 adds
`Lead-Acid Floating Voltage` (HR 144). Data › Battery shows `-` for SOH, Vcut,
Vcellmax/min, Tcellmax/min, CycleCnt and BMSEvent1/2, and `BatCapacity` /
`Vchgref` follow the HR settings (HR 147; HR 99/144/149 by charge stage).
DisCharge p1 shows the `Use Vol` rows only because the type change resets HR 120.
Nothing else changes. No row anywhere shows HR 148, HR 150/151 or HR 106-109.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 147 | Battery capacity | battery capacity (HMI: Lead-acid Capacity) | Ah | 1 | 0 | yes | very high (HMI `Lead-acid Capacity` Ah + 12000XP manual p.66, Fig 14.7 p.49 + Modbus PDF); range medium (firmware/HMI only) | no | n/a (not served: reads constant 0, writes refused) | yes | very high (LCD trace: lead-acid boot, setting 03 with HR 0 bits 10-14 = 31 (`CU5`, custom): the next view (area 3, battery) shows u16 `0x2000641c`: seeded 87/456/1234 show `87`/`456`/`1.23` (1 Ah; thousands auto-range) (`tools/seg6k.py capacity`); 6000XP manual p.40 setting 3: lead-acid battery capacity in Ah; Modbus PDF agrees (battery capacity, Ah); served from u16 `0x2000641c` raw; writes (`tools/write6k.py`) accept 1-65535 (no upper limit)) | HMI trace | — | — | — |
| HR 148 | Battery nominal Voltage | battery nominal voltage | V | 0.1 | 1 | no | low | no | n/a (not served: reads constant 0, writes refused) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept 40.0-59.0 V (0.1 V) (`tools/write6k.py`); served from u16 `0x2000641e` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| HR 147 Battery capacity | Battery capacity in whole Ah for a battery without BMS comms (lead-acid). On the 12000XP and 6000XP it is normally set from the `Lead-acid Capacity` index in HR 0 bits 10-14 (50 × (n + 1) Ah; 31 = custom, then HR 147 is set directly); a direct write takes 1-65535 and is overwritten by the next HR 0 change unless the index is custom. Selecting lead-acid loads 350 Ah. In lead-acid mode IR 97 reads it back. The 18kPV doesn't serve it. | adds: the HR 0 index link, the custom path, the range and default |
| HR 148 Battery nominal Voltage | Nominal voltage, 0.1 V, of a battery without BMS comms (Modbus PDF meaning). Served on the 12000XP and 6000XP (writes 40.0-59.0 V, default 48.0 V); no screen shows it and its use isn't traced. The 18kPV doesn't serve it. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Battery capacity (HR 147) | name | "Battery capacity", for unmatched batteries (Modbus PDF p.23) | `Lead-acid Capacity:` Settings › Common p1/2, shown only when `Battery Type: Lead-Acid battery`. Traced both ways: the value edited there is what SET writes to HR 147's RAM, and Data › Battery p2 `BatCapacity` renders HR 147's RAM in lead-acid mode | "Lead-acid Capacity", total capacity of a lead-acid bank (portal §16.1, 12000XP manual p.66); §14 (Fig 14.17, 12000XP manual p.53) lists only the Battery Type options | very high |
|  | unit / scale | Ah, 0-10000 | `Ah`, whole number on Common (`450Ah`); 1 dp on Data › Battery (`234.0Ah`) | no unit in the text; its Data › Battery figure (12000XP manual p.49, Fig 14.7 p2) prints `BatCapacity: 0.0Ah`, the field that renders HR 147's RAM in lead-acid mode | very high (HMI Ah on both fields + 12000XP manual figure Ah + Modbus PDF Ah). Was medium ("manual gives none") |
|  | range | 0-10000 | Modbus write: **1-65535** (0 → exception 3; 10001 and 65535 accepted). HMI: `Lead-acid Capacity` is a list of 50-1550 Ah in 50 Ah steps plus `Custom` (HR 0 bits 10-14). `Customized Capacity` edits HR 147 in **1 Ah** steps, limits 1-65535 in its drawer's arguments | — | medium (firmware + HMI only; 12000XP manual silent). The Modbus PDF's 0 is refused and its 10000 max is not enforced: noted, not a conflict with the model's own sources |
|  | default | — | lithium boot 150 (getter). Selecting lead-acid loads **350** (HMI or Modbus) | — | medium (firmware, black-box and HMI agree; documents silent) |
| Battery nominal Voltage (HR 148) | name | "Battery nominal Voltage", for unmatched batteries (Modbus PDF p.23) | no field with either battery type (lead-acid re-crawl, every Settings and Data page); no HMI code touches `0x2000c8ce` (only config load/save, getter, setter) | not mentioned | low |
|  | unit / scale | 0.1 V, 400-590 | — (served raw; boot 480 = 48.0 V) | — | medium (factory write check enforces exactly 400-590 — black-box test + Modbus PDF agree; meaning still Modbus-PDF-only) |

### Trace evidence

- **Modbus end:** `sub_0801d48c` HR 147 → `0x2000c8cc` (settings `+0x70`, u16 raw), HR 148 → `0x2000c8ce` (`+0x72`, raw). The getter's HR 204 case reads the same `0x2000c8cc` (boot 150) — an alias.
- **HMI end (write direction):** on Settings entry `sub_080092ac` case 0 stages HR 0 bits 8-9 → `0x2000d7e8`, bits 10-14 → `0x2000d7e9` (lead-acid) / `0x2000d7ea` (lithium), and HR 147 (`+0x70`) → `0x2000d7f0`. The `Lead-acid Capacity` drawer `sub_08009970` shows the `0x2000d7e9` index (0-31; 3 → `200Ah`, 30 → `1550Ah`, 31 → `Custom`, all seeded renders). The `Customized Capacity` drawer `sub_080099c8` (field-table entry 8) shows `0x2000d7f0` and is drawn only for index 31. On `SET`, the handler writes the index into HR 0 bits 10-14 (`0x08009578`) and, for index 31, copies `0x2000d7f0` into HR 147 (`0x08009588`). It then calls the defaults loader, which sets HR 147 = 50 × (n + 1) for any other index. *(Corrected 2026-12: this used to say the field was a free number widget at `0x20001318` that SET copied into HR 147. The 450 Ah check below fits the index reading: index 8.)* **Custom render-and-write check:** seed HR 0 = `0x7dc1` (lead-acid, index 31) → Common p1 shows `Lead-acid Capacity: Custom` and `Customized Capacity: 150Ah`. Step it down three times (1 Ah per press) to 147, then press SET: HR 147's RAM went 150 → **147**. **Render-and-write check:** select lead-acid, step the field up with PA8 (350 → 400 → 450 → 500 → back to 450 with PC9; 50 Ah per press), then press SET. HR 147's RAM (`0x2000c8cc`) went 150 → **450**, and the screen showed `Lead-acid Capacity: 450Ah`.
- **HMI end (read direction):** in lead-acid mode `fn_FreedWON` copies `+0x70` → `0x2000d7c0` (@`0x08035d68`), which the Battery filler `sub_0800ded2` draws as `BatCapacity` (and IR 97 serves). **Render check:** lead-acid, then seed `0x2000c8cc = 234` → Data › Battery p2 `BatCapacity: 234.0Ah`. Over Modbus: `HR 0 = 0x99c0`, `HR 147 = 234` → IR 97 reads 234 (lithium boot: 0).
- **Write end:** black-box, fresh boot per value: HR 147 = 0 → reject:3; 1 / 50 / 10000 / 10001 / 0x8000 / 0xffff → accept, read back unchanged. HR 148 399 → reject:3, 400 / 590 accept, 591 → reject:3. HR 148 does not depend on the battery type.
- **Earlier render attempts:** the Common p1 field showing `350Ah` after a seeded `c8cc` was the widget's own value, not a stale staging buffer as this file used to say. The "draw stopped" runs were a harness bug, now fixed in `tools/arm_sim.py` (an exception taken inside a Thumb IT block; see docs/28).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 147 149 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 147/148 read constant 0 and every write is refused on FAAB-1Bxx. The 18kPV LCD does have a `Lead capacity(Ah)` field on the Advanced page (18kPV manual p.50 text and figure), but it is served by another register: the HR bank serializer reads nothing for HR 147. The LCD's `Bat capacity` field (Data › Battery) is BMS data; see [`IR081_106`](IR081_106-BMS.md#18kpv) IR 97.

### Never used on the 6000XP (2026-12)

HR 148 now rates **n/a (unused)** on the 6000XP. The sanitizer resets it to 48.0 V when it falls outside 40.0-60.0 V, and the defaults set 48.0 V; nothing else reads it, and no DSP byte moves. HR 147 is shown on the LCD and keeps its rating. Rule: [never used](provenance.md#never-used-fields-owner-decision-2026-12). Method and evidence: [provenance.md, 6000XP pass](provenance.md#never-used-fields-owner-decision-2026-12).

### Terminology / discrepancies

- Modbus PDF "Battery capacity" vs HMI/12000XP manual "Lead-acid Capacity": the same setting. The 12000XP only exposes it for lead-acid packs.
- **Corrected:** this file said Data › Battery `BatCapacity` (IR 97) is always the BMS-reported capacity. That holds for lithium. In lead-acid mode the firmware fills it from HR 147.
- HR 204 serves the same RAM as HR 147 on this image.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Flash persistence (T03):** HR 147 (BatCapacity) is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)). HR 148 (BatNominalVolt) is not pinned — no test yet.
- **Write windows / battery type (factory oracle):** [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py)
  `test_leadacid_hr_write_windows` pins HR 147 (0 refused; 1, 10001, 0xffff accepted) and
  HR 148 (400-590). `test_battery_type_write_loads_leadacid_defaults` pins the HR 0
  lead-acid write and the defaults it loads (HR 147 → 350, HR 99 → 564, HR 120 → 0, HR 148 unchanged).
  Not yet tested: the HMI SET path (manual render only, above) and IR 97 = HR 147 in lead-acid mode.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual; every other rating rests on the manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 147 | Battery capacity | u16 `0x2000641c` raw | `150` | p.40 setting 3: lead-acid battery capacity in Ah |
| HR 148 | Battery nominal Voltage | u16 `0x2000641e` raw | `480` | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 147 | Battery capacity | lead-acid boot, setting 03 with HR 0 bits 10-14 = 31 (`CU5`, custom): the next view (area 3, battery) shows u16 `0x2000641c`: seeded 87/456/1234 show `87`/`456`/`1.23` (1 Ah; thousands auto-range) (`tools/seg6k.py capacity`). With any other index the view shows the preset instead (HR 0 b10-14, [HR000](HR000_001-model-code.md#6000xp-serving-ccaa-xx12xx)), which is why the default boot shows `350` whatever this register holds |
