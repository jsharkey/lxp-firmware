# HR 162-165 — battery-low *warning* points (BatLow) + warning recovery (BatLowBack)

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 162 | BatLowVoltage | Low-battery warning voltage | The inverter warns at this battery voltage, when discharge control goes by voltage. It isn't the cut-off, which is HR 100. **12000XP:** What raises the warning isn't traced. **6000XP:** What raises the warning isn't traced. **18kPV/XR 60:** Not served. | HMI trace |
| HR 164 | BatLowSOC | Low-battery warning SOC | The inverter warns at this SOC, when discharge control goes by SOC. It isn't the cut-off, which is HR 125. **12000XP:** What raises the warning isn't traced. **6000XP:** What raises the warning isn't traced. **18kPV/XR 60:** Not served. | HMI trace |
| HR 163 | — | not served | Not served on any model: reads 0. | firmware trace |
| HR 165 | — | not served | Not served on any model: reads 0. | firmware trace |

## Behavior

- **HR 162/164 are warning points, not the discharge cut-off.** The related settings:

  | setting | voltage | SOC |
  |---|---|---|
  | low-battery warning | **HR 162** | **HR 164** |
  | discharge cut-off (off-grid) | HR 100 `Discharge Cut-off Volt` | HR 125 `Discharge Cut-off SOC` |
  | on-grid floor | HR 169 `On Grid EOD Volt` | HR 105 `On Grid EOD SOC` |
  | resume delta | HR 254 `Recovery Threshold Volt` | HR 253 `Recovery Threshold SOC` |

- **HR 120 bits 4-5 (DischgCtrlType) choose the family** that is shown and used: 0 voltage, 1 SOC, 2 both
  ([`HR120`](HR120-SysEnable.md)).
- **The lower bound moves with the cut-off:** HR 162 must be ≥ HR 100 (and ≥ 40.0 V), HR 164 must be ≥ HR 125.
- **HR 163/165 are served on no model**, and none of the four is served on the 18kPV.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 162 | BatLowVoltage | V | 0.1 | 1 | yes | very high | HMI 400-560; manual 400-560; Modbus 400-560; follows HR 100 (440) |
| HR 164 | BatLowSOC | % | 1 | 0 | yes | very high | HMI 0-100; manual 0-90; Modbus 0-100; follows HR 125 (20) |
| HR 163 | — | — | — | — | no | n/a (not served) | — |
| HR 165 | — | — | — | — | no | n/a (not served) | — |

### Where each register lives

| reg | served from | shown as |
|---|---|---|
| HR 162 | u16 `0x2000c8da` raw (settings `+0x7e`) | `Battery Warning Volt:` Settings › DisCharge p1/3 row 3, while Discharge Control = Use Vol; 0.1 V, 1 dp |
| HR 164 | u8 `0x2000c8e2` raw (settings `+0x86`) | `Battery Warning SOC :` same row, while Discharge Control = Use SOC; whole % |
| HR 163, 165 | constant 0 | nothing |

### Writes and side-effects

- **HR 162** takes `max(400, HR 100)` to 560, which is 420-560 at the default HR 100. **HR 164** takes HR 125 to 100, which is 15-100 at
  the default HR 125. Anything else gets exception 3. The HMI editors apply the same limits
  ([sweep](#factory-bounds-are-cross-field-not-fixed)).
- **HR 163/165** refuse every value with exception 2 ([details](#the-dongle-rejects-the-two-recovery-registers-t17)).
- **Not known:** whether HR 162/164 persist to the config flash, and which code raises the warning
  ([open points](#factory-bounds-are-cross-field-not-fixed)).

### Why these ratings

| field | basis |
|---|---|
| HR 162 | **very high:** HMI in 0.1 V + 12000XP manual p.58 (Fig 14.26), p.70 (§16.4) + Modbus PDF p.24. The PDF's "undervoltage alarm point" is the same setting in other words |
| HR 162 range | **high:** the HMI editor, the Modbus write check and the manual (40-56 V) all stop at 56.0 V. The Modbus PDF's 40.0-50.0 V is a range difference only |
| HR 162 default | **high:** 440 at boot + 44.0 V in the manual (p.58) |
| HR 164 | **very high:** HMI in whole % + 12000XP manual p.70 (§16.4) + Modbus PDF p.24 |
| HR 164 range | **conflict:** see [Conflicts](#conflicts) |
| HR 164 default | **medium (HMI only):** 20 % at boot and in an unseeded render. The manual gives none (searched p.58 Fig 14.26, drawn in Volt mode, and §16.4 p.70) |
| HR 163, 165 | **n/a (not served):** constant 0 (getter `reads=[]`), no HMI field, not in the manual. The Modbus PDF (p.24) has them as alarm recovery points, 42.0-52.0 V and 20-100 % |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 162 166 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 162 | BatLowVoltage | — | — | — | no | n/a (not served) | — |
| HR 164 | BatLowSOC | — | — | — | no | n/a (not served) | — |
| HR 163 | — | — | — | — | no | n/a (not served) | — |
| HR 165 | — | — | — | — | no | n/a (not served) | — |

- **Served from:** nothing; HR 162-165 read constant 0.
- **Writes:** every write is refused.
- **Shown as:** nothing.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 162-165 | **n/a (not served):** reads constant 0. The 18kPV manual's settings chapter (p.47-51) has no battery-warning setting either |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 162 | BatLowVoltage | V | 0.1 | 1 | yes | very high | manual 400-560; Modbus 400-560; follows HR 100 (440) |
| HR 164 | BatLowSOC | % | 1 | 0 | yes | very high | manual 0-90; Modbus 0-100; follows HR 125 (20) |
| HR 163 | — | — | — | — | no | n/a (not served) | — |
| HR 165 | — | — | — | — | no | n/a (not served) | — |

### Where each register lives (6000XP)

| reg | served from | shown as (`tools/seg6k.py`) |
|---|---|---|
| HR 162 | u16 `0x2000642a` raw | setting 34, area 3 (battery), while discharge control is by voltage (HR 120 bit 4 clear): seeding 456/271 shows 45.6/27.1 (register × 0.1 V) |
| HR 164 | byte `0x20006432` raw | setting 34 `batLow`, area 3 (battery), while discharge control is by SOC: seeding 37/86 shows 37/86 % |
| HR 163, 165 | constant, no RAM read | nothing |

- **Writes** (`tools/write6k.py`): HR 162 takes HR 100 up to 56.0 V, with HR 100's own floor at 40.0 V. HR 164 takes HR 125 up to 100 %.
- Areas are the 6000XP manual's p.37 LCD areas. Setting 34 isn't in that manual's (v1.7.3) list.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 162 | **very high:** LCD trace + 6000XP manual p.1 (spec table: lead-acid low-DC warning voltage 44.0 V, configurable, equal to the emulated default 440) + Modbus PDF. The Lux SNA-US 6000 manual p.23 web `Battery Warning Voltage(V)` [40,56] agrees with the write window |
| HR 164 | **very high:** LCD trace + 6000XP manual p.2 (spec table: low-DC warning SOC 20 %, configurable, equal to the emulated default 20) + Modbus PDF. The Lux SNA-US 6000 manual p.23 web `Battery Warning SOC(%)` stops at 90, below the 100 % that writes accept |
| HR 163, 165 | **n/a (not served):** constant 0 on ccaa-xx12xx |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 162 | BatLowVoltage | — | — | — | no | n/a (not served) | — |
| HR 164 | BatLowSOC | — | — | — | no | n/a (not served) | — |
| HR 163 | — | — | — | — | no | n/a (not served) | — |
| HR 165 | — | — | — | — | no | n/a (not served) | — |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 162 | constant 0 |
| HR 163 | constant 0 |
| HR 164 | constant 0 |
| HR 165 | constant 0 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 162 to HR 165 | **n/a (not served):** the register answers a constant and reads no RAM |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 162 BatLowVoltage | Modbus PDF p.24 | `BatLowVoltage` | battery under-voltage alarm point, used when discharge control is by voltage or both; 0.1 V, 40.0-50.0 V |
|  | 12000XP HMI | `Battery Warning Volt:` Settings › DisCharge p1/3 row 3 (Use Vol) | editable, 0.1 V |
|  | 12000XP manual p.58 (Fig 14.26) | `Battery Warning Volt` | LCD shows a low-battery warning at this voltage; 44.0 V in the figure |
|  | 6000XP LCD | setting 34 (area 3, voltage control) | editable, 0.1 V |
|  | 6000XP manual p.1 (spec table) | `LOW DC WARNING VOLTAGE (LEAD-ACID)` | lead-acid low-DC warning voltage, configurable |
|  | Lux SNA-US 6000 manual p.23 | `Battery Warning Voltage(V)` | web setting, range 40-56 V |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.1.7 p.23, v1.6.3 p.30 | `Battery Warning Voltage(V)` | the inverter raises a low-battery warning when the voltage falls to this value; 40-56 V (12000XP), 40-50 V (6000XP v1.1.7) |
| HR 163 BatLowBackVoltage | Modbus PDF p.24 | `BatLowBackVoltage` | recovery point for the under-voltage alarm; 0.1 V, 42.0-52.0 V |
| HR 164 BatLowSOC | Modbus PDF p.24 | `BatLowSOC` | battery under-voltage alarm point, used when discharge control is by SOC or both; %, 0-90 |
|  | 12000XP HMI | `Battery Warning SOC :` Settings › DisCharge p1/3 row 3 (Use SOC) | editable, integer % |
|  | 6000XP LCD | setting 34 `batLow` (area 3, SOC control) | editable, integer % |
|  | 6000XP manual p.2 (spec table) | `LOW DC WARNING SOC` | low-DC warning SOC, 20 %, configurable |
|  | Lux SNA-US 6000 manual p.23 | `Battery Warning SOC(%)` | web setting, range 0-90 % |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.1.7 p.23, v1.6.3 p.30 | `Battery Warning SOC(%)` | the inverter raises a low-battery warning when SOC falls to this value; 0-90 % |
| HR 165 BatLowBackSOC | Modbus PDF p.24 | `BatLowBackSOC` | recovery point for the SOC alarm; %, 20-100 |

| field | our description vs the Monitor Center |
|---|---|
| HR 162 BatLowVoltage | adds: the dynamic lower bound (HR 100) and that the 18kPV doesn't serve it; the warning action itself is not traced |
| HR 164 BatLowSOC | adds: the dynamic lower bound (HR 125) and the 100 % top the firmware accepts; the warning action itself is not traced |

The Monitor Center is silent on HR 163 and HR 165.

### The dongle rejects the two *recovery* registers (T17)

On the canonical 07 image (`ceaa-07xx_vE_260214`), a `0x06` write to **HR 163** or
**HR 165** is answered with **exception 2 (ILLEGAL_ADDRESS) for every value** — tested
across the whole spec range and across all four DischgCtrlType modes (0/1/2/3), none
of which opens them. Their reads also return a constant 0 (`reads=[]`). So on this
firmware the BatLowBack pair is simply **not implemented**; the HMI's recovery
thresholds live elsewhere ([HR 253/254](#recovery-thresholds-hr-253254)). (Raw reply: `… func|0x80 … reg 0x00a3/0x00a5 02`.)

### Factory bounds are cross-field, not fixed

The black-box sweep (fresh boot per value, T17) found **HR 162** accepting `[420, 560]`
and **HR 164** `[15, 100]`. The write handler shows why: the lower bounds are the
*current values of the cut-off siblings* — HR 162 must be `≥ HR 100` (default 420) and
`≥ 400`, `≤ 560`; HR 164 must be `≥ HR 125` (default 15) and `≤ 100`. The HMI editors
apply the same rule (min `max(40.0 V, HR 100)`, max 56.0 V; min `HR 125`, max 100 %).
So the T17 bounds are the defaults-state instance of a dynamic rule: with a different
HR 100 / HR 125 the accepted window moves. (Out-of-range → exception 3.)

**Not yet pinned:** whether HR 162/164 persist to the config flash (and at
what slot offset), and the ARM warning/alarm path that consumes them (it runs in the
RTOS main loop, not reachable by injecting a dongle write — the same limit the
relay/gate RE hit, [`docs/19`](../../19-gpio-test-harness.md)). The discharge
voltage/SOC hysteresis *mechanism* is reimplemented generically in
[`src/sched/dischg_gate.c`](../../../src/sched/dischg_gate.c) (T15,
[`docs/41`](../../41-charge-discharge-schedule-gates.md)); its cut-off thresholds should
come from HR 100/125/105/169 and its resume deltas from HR 253/254, not from these
registers.

### Recovery thresholds (HR 253/254)

The 07-series changelog item **#6/#7 "Configurable Discharge Resume SOC (+5 % / +2 V)"** ([`docs/11`](../../11-12000xp-revisions.md),
T17) is **not** HR 163/165. The HMI's `Recovery Threshold SOC` / `Recovery Threshold Volt` rows edit bytes `0x2000cdc9` / `0x2000cdc8` of a
different config struct (base `0x2000cd5c`), served by **HR 253 / HR 254**.

- **12000XP manual §16.4** describes resuming after an off-grid cut-off as "force-charge, restore after +5 %" (SOC) and "+2 V" (volt).
  On the 07 image those deltas are these two rows, default 10 % / 3.0 V by getter boot.
- **Editors:** `sub_0800a370` (`Recovery Threshold SOC`, byte 1 of word `0x2000cdc8`, range 2-100) and
  `sub_0800a3c4` (`Recovery Threshold Volt`, byte 0, raw 10-250 at 0.1 V). Seeded `0x2000cdc9 = 7` → `7%`; `0x2000cdc8 = 27` → `2.7V`. Unseeded default `10%`.
- **Getter** (`reg_ram_trace`): HR 253 reads `0x2000cdc8` (probe → byte 1, boot 10), HR 254 reads `0x2000cdc8/1` (boot 30 = 3.0 V).

### Trace evidence (12000XP)

- **Modbus end:** HR getter `sub_0801d48c`: HR 162 reads `0x2000c8da` (`+0x7e`, u16, raw); HR 164 reads `0x2000c8e2` (`+0x86`, u8, raw); HR 163 / 165 read no RAM.
- **Write end:** pinned black-box by writing over the dongle and reading the struct at `0x2000c85c` back (T17), and statically:
  `sub_0801f596` @0x080213d2 (HR 162: `≥ +0x82`, `≥ 400`, `≤ 560`) and @0x0802141c (HR 164: `≥ +0x88`, `≤ 100`).
- **HMI end:** editors `sub_08009edc` (u16 cursor `0x2000d8b8` → `0x2000c8da`, menu object `0x20000ef0` = `Battery Warning Volt:`) and `sub_08009f1c` (u8 cursor `0x2000d8b4` → `0x2000c8e2`, object `0x20000f0c` = `Battery Warning SOC :`); labels assigned in `sub_08005830`.
- **Render checks:** Use SOC (HR 120 low byte `0x90`): seeded `0x2000c8e2 = 23` → `Battery Warning SOC : 23%`. Use Volt (seeded `0x2000c88f = 0x80`): `0x2000c8da = 457` → `Battery Warning Volt: 45.7V`.
- **"Both" isn't rendered:** with DischgCtrlType = 2 the harness showed no usable DisCharge page (header DisCharge, body of the Other
  tab), so what the HMI shows for value 2 is unproven.

### Conflicts

- **12000XP, top of the HR 164 range:** the HMI editor `sub_08009f1c` and the Modbus write check accept up to 100 %; the 12000XP manual
  (p.70) and the Modbus PDF stop at 90 %.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Write validation (T17, extends T24/T24b):** the whole-HR write-semantics sweep
  ([`test_wrsem_sweep.py`](../../../tests/test_wrsem_sweep.py) /
  [`wrsem_contract.py`](../../../tests/wrsem_contract.py) /
  [`wrsem_expected.py`](../../../tests/wrsem_expected.py)) pins the factory's dongle
  verdicts — HR 162 `[420,560]`, HR 164 `[15,100]` (out-of-range → exc 3), HR 163/165
  → exc 2 at every boundary — and holds ours' `settings_validate` to the same. Ours'
  side is also checked toolchain-free in
  [`test_settings_validate.c`](../../../tests/test_settings_validate.c) (HR 162/164
  boundary accept/reject; HR 163/165 not-writable exc 2).

## History

- HR 162/164 were first documented as the discharge cut-off, here and in `registers.md`. The Modbus PDF and the HMI both make them warning
  points; the cut-off is HR 100/125.
- HR 163/165 were first linked to the changelog's "Configurable Discharge Resume SOC". That is HR 253/254.
- HR 162's 12000XP range was a conflict; a range difference with the Modbus PDF alone no longer counts as one.
