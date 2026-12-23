# HR 149-151 — lead-acid equalization

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 149 | EqualizationVolt | Equalization voltage | The charge voltage while a lead-acid battery equalizes. **12000XP:** 0 is refused, though the manual asks for it with lithium. **6000XP:** 0 is refused, though the manual asks for it with lithium. **18kPV/XR 60:** Not served. | HMI trace |
| HR 150 | EqualizationInterval | Equalization interval | The days between two equalizations. **18kPV/XR 60:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 151 | EqualizationTime | Equalization duration | How long an equalization lasts. 0 turns equalization off. **18kPV/XR 60:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- **What it does:** equalization is a periodic controlled overcharge that balances flooded/lead-acid cells. HR 149 is the
  target voltage, HR 150 how often a cycle runs (days) and HR 151 how long it lasts (hours). Lithium packs ignore it.
- **HR 151 = 0 disables equalization** on the 12000XP (traced).
- **12000XP and 6000XP accept the same ranges:** HR 149 48.0-59.0 V, HR 150 0-365, HR 151 0-24.
- **HR 149 can't be set to 0.** The manuals say to zero all three for a lithium pack in lead-acid mode, but only HR 150 and
  HR 151 take 0 ([Conflicts](#conflicts)).
- **Not served on the 18kPV.**

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 149 | EqualizationVolt | V | 0.1 | 1 | yes | high | manual 500-590; Modbus 480-590 (588) |
| HR 150 | EqualizationInterval | d | 1 | 0 | no | high | manual 0-365; Modbus 0-365 (30) |
| HR 151 | EqualizationTime | h | 1 | 0 | no | high | manual 0-24; Modbus 0-24 (0) |

### Where each register lives

| reg | served from | shown as |
|---|---|---|
| HR 149 | u16 `0x2000c8d4` raw (settings `+0x78`) | Data › Battery p1 `Vchgref:`, 0.1 V, 1 dp, only in the lead-acid equalize stage; also IR 83 |
| HR 150 | u16 `0x2000c8d6` raw (settings `+0x7a`) | nothing |
| HR 151 | u16 `0x2000c8d8` raw (settings `+0x7c`) | nothing |

- **No settings field:** none of the three can be edited on the 12000XP's own screen, even with the battery type set to
  lead-acid. §14 of the 12000XP manual has no equalization item either; only the web portal does.
- **What HR 150/151 drive:** the stage machine that starts and ends the equalize stage
  ([trace](#trace-evidence-12000xp)). No screen shows its day counter.

### Writes and side-effects

- **Accepted:** HR 149 480-590 (48.0-59.0 V), HR 150 0-365, HR 151 0-24, whatever the battery type. Anything else gets
  exception 3. All three persist.
- **Writing HR 151 stamps today's date** into settings. The stage machine counts HR 150's days from that stamp.
- **In our firmware** only HR 151 persists ([`settings_map.h`](../../../include/inv/settings_map.h)). HR 149/150 boot `0`,
  where the factory powers up with a provisioned voltage and interval: the "known-diff: no HR default" in the T23 sweep
  ([`regsweep_expected.py`](../../../tests/regsweep_expected.py)).

### Why these ratings

| field | basis |
|---|---|
| HR 149 | **high:** name: the HMI shows it as the equalize-stage charge target `Vchgref`, not under its own name, + 12000XP manual p.68. **Unit very high:** HMI 0.1 V (seeded 573 → `57.3V`) + 12000XP manual (V) + Modbus PDF (500-590). **Range:** [conflict](#conflicts) |
| HR 150 | **high:** Monitor Center chapter of the 12000XP manual, §16.3 p.68, `Equalization Period(Days)`. Firmware, Modbus PDF and manual agree on days and 0-365. No HMI field |
| HR 151 | **high:** Monitor Center chapter of the 12000XP manual, §16.3 p.68, `Equalization Time(Hours)`. Firmware, Modbus PDF and manual agree on hours and 0-24. No HMI field |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 149 152 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 149 | EqualizationVolt | — | — | — | no | n/a (not served) | — |
| HR 150 | EqualizationInterval | — | — | — | no | n/a (not served) | — |
| HR 151 | EqualizationTime | — | — | — | no | n/a (not served) | — |

**HR 149-151 aren't served.** They read constant 0. HR 149 writes are refused; HR 150/151 writes are acknowledged and not
stored.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 149-151 | **n/a (not served):** constant 0. The 18kPV manual has no equalization setting either (searched: equaliz, balancing) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 149 | EqualizationVolt | V | 0.1 | 1 | no | high | manual 500-590; Modbus 480-590 (588) |
| HR 150 | EqualizationInterval | d | 1 | 0 | no | high | manual 0-365; Modbus 0-365 (30) |
| HR 151 | EqualizationTime | h | 1 | 0 | no | high | manual 0-24; Modbus 0-24 (0) |

### Where each register lives (6000XP)

| reg | field | served from | 6000XP manual v1.6.3 p.29 (web, Installer Settings › Charge) |
|---|---|---|---|
| HR 149 | EqualizationVolt | u16 `0x20006424` raw | `Equalization Voltage(V)`, lead-acid, 50-59 V; 0 when a lithium battery runs in lead-acid mode |
| HR 150 | EqualizationInterval | u16 `0x20006426` raw | `Equalization Period(Days)`, lead-acid, 0-365 |
| HR 151 | EqualizationTime | u16 `0x20006428` raw | `Equalization Time(Hours)`, lead-acid, 0-24 |

- **Manual revisions:** v1.1.7-v1.6.0 have these settings too. They were dropped from v1.7.x, so v1.7.3 is silent.
- **Writes** (`tools/write6k.py`): HR 149 48.0-59.0 V (0.1 V), HR 150 0-365 days, HR 151 0-24 h.
- **LCD:** none of them is shown on the emulated segment LCD (`tools/seg6k.py`).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 149 | **high:** 6000XP manual v1.6.3 p.29 web setting (a Monitor Center chapter). The firmware's write floor, 48.0 V, is lower than the manual's 50 V |
| HR 150, HR 151 | **high:** 6000XP manual v1.6.3 p.29 web settings (a Monitor Center chapter); the firmware's write bounds agree |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 149 | EqualizationVolt | — | — | — | no | n/a (not served) | — |
| HR 150 | EqualizationInterval | — | — | — | no | n/a (not served) | — |
| HR 151 | EqualizationTime | — | — | — | no | n/a (not served) | — |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 149 | constant 0 |
| HR 150 | constant 0 |
| HR 151 | constant 0 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 149, HR 150, HR 151 | **n/a (not served):** the register answers a constant and reads no RAM |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 149 EqualizationVolt | Modbus PDF p.23 | `EqualizationVolt` | cell balancing voltage, 500-590, no unit printed |
|  | 12000XP HMI | Data › Battery p1 `Vchgref:` (lead-acid equalize stage only) | the equalize-stage charge target, 0.1 V |
|  | Monitor Center: 12000XP manual §16 p.68; 6000XP manual v1.6.3 p.29 | `Equalization Voltage(V)` | lead-acid 50-59 V; set 0 for lithium in lead-acid mode |
| HR 150 EqualizationInterval | Modbus PDF p.23 | `EqualizationInterval` | equalization interval, days, 0-365 |
|  | Monitor Center: 12000XP manual §16 p.68; 6000XP manual v1.6.3 p.29 | `Equalization Period(Days)` | lead-acid 0-365 days; 0 for lithium in lead-acid mode |
| HR 151 EqualizationTime | Modbus PDF p.23 | `EqualizationTime` | equilibrium duration, hours, 0-24 |
|  | Monitor Center: 12000XP manual §16 p.68; 6000XP manual v1.6.3 p.29 | `Equalization Time(Hours)` | lead-acid 0-24 h; 0 for lithium in lead-acid mode |
| HR 149-151 | others | — | silent (no settings screen on any model; 18kPV manual, 6000XP manual v1.7.3 and the Monitor Center Overview have no equalization setting) |

| field | our description vs the Monitor Center |
|---|---|
| HR 149 EqualizationVolt | corrects: 0 (the chapters' lithium setting) is refused and the floor is 48.0 V, not 50; adds: the IR 83 link |
| HR 150 EqualizationInterval | agrees on unit and range; adds: the default and the stage-machine link |
| HR 151 EqualizationTime | agrees; adds: 0 disables, default 0 |

### Trace evidence (12000XP)

- **Modbus end:** `sub_0801d48c` HR 149/150/151 → `0x2000c8d4/d6/d8` (settings `+0x78/+0x7a/+0x7c`, u16 raw, probe `0x1234 → 0x1234`).
- **Write end:** `sub_0801f596` @`0x08021094` (HR 149: `480 ≤ v < 591`), `0x080210d8` (HR 150: `v < 366`), `0x0802110c` (HR 151: `v < 25`); else exception 3. None of the three checks the battery type. A changed value sets the settings-dirty flag, so it persists. **Side effect of HR 151:** the write also stamps today's date from the RTC block (`0x2000d850`) into settings `+0x1d` (year, u16), `+0x1f` (month) and `+0x20` (day). The only other reader of that stamp is `sub_08034158`, which also reads HR 150/151. Reading it as "equalization period counted from this date" is an inference.
- **Equalization stage machine** `sub_08034158` (lead-acid charge stages, byte `0x2000d838`: 3 = float, 4 = equalize). If HR 151 = 0, the stage is forced to float and the counters are cleared, so **HR 151 = 0 disables equalization**. Otherwise, at each date change it counts the days from the `+0x1d` date stamp to today (`sub_08016460`). Once that count is ≥ HR 150, it enters stage 4 and re-stamps the date. In stage 4 a counter steps once per 18000 counts of a sub-counter. When it reaches HR 151 the stage drops back to float. That is consistent with HR 151 in hours, but the pass rate behind "18000 = 1 h" is not measured.
- **HMI end (HR 149):** `fn_FreedWON` @`0x08035d68`..`0x08035da0` (lead-acid branch) sets the charge-voltage target `0x2000d7b4` (= IR 83 `Vchgref`, drawn by `sub_0800ded2`) from the stage byte: stage 3 → HR 144 (`+0x76`), stage 4 → **HR 149** (`+0x78`), otherwise HR 99 (`+0x74`). **Render check:** lead-acid; seed `0x2000c8d4 = 573`, HR 151 RAM = 5, stage byte = 4 → Data › Battery p1 `Vchgref: 57.3V`. The same run with stage 3 and HR 144 RAM = 531 → `Vchgref: 53.1V`.
- **Black-box (fresh boot per value, factory on the USART3 register oracle):** HR 149 0/1/479 → reject:3, 480/498/499/500/590 → accept, 591 → reject:3; HR 150 0/365 accept, 366 reject:3; HR 151 0/24 accept, 25 reject:3. Pinned in `test_leadacid_hr_write_windows`.
- **Other readers:** `tools/ramxref.py` lists only config load/save (`sub_08012cd8`, `sub_08013808`), getter, setter, the DSP-push builders `sub_08024716` / `sub_08025028`, and (HR 150/151) `sub_08034158`. It misses `fn_FreedWON`, which reads `+0x78` through a base register the tool doesn't resolve (found by disassembly, HMI end). No HMI (0x0800xxxx) code reads these words directly, and there is no literal pointer to `0x2000c8d4..d9` anywhere in the image (so no table-driven HMI row either).
- **Lead-acid screen crawl:** battery type set to lead-acid the way the HMI does it (Common › Battery Type › SET → HR 0 `0x99c0`, see [HR147_148](HR147_148-battery-capacity.md#how-the-battery-type-is-selected)), then every Settings tab and page (Common 1-2, Application 1-4, Charge 1-4, DisCharge 1-3, Other, Basic) and every Data tab and page rendered. No equalization row on any of them.

### Names and terminology

The Modbus PDF's "cell balancing voltage / equilibrium duration" and the 12000XP manual's "Equalization Voltage / Period /
Time" are the same settings.

### Conflicts

- **HR 149 range:** the factory accepts 48.0-59.0 V on the 12000XP and 6000XP. The Modbus PDF (500-590) and both manuals
  (50-59 V) put the floor at 50 V, so 48.0-49.9 V is accepted but outside every document.
- **HR 149 = 0:** the manuals say to set the three equalization values to 0 when a lithium pack runs in lead-acid mode. The
  12000XP and 6000XP refuse 0 for HR 149, so the lowest settable voltage is 48.0 V.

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
- **Write windows (factory oracle):** [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py)
  `test_leadacid_hr_write_windows` pins HR 149 480-590 (0 and 479 refused), HR 150 0-365
  and HR 151 0-24, each on a fresh boot. `test_battery_type_write_loads_leadacid_defaults`
  checks that switching to lead-acid leaves HR 149-151 untouched. Not yet tested: our
  validator against these windows, and the HR 151 date stamp.

## History

- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 150, HR 151 on the 12000XP went from medium to high.
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 149, HR 150, HR 151 on the 6000XP went from medium to high.
- HR 151 was once listed here in minutes. No source supports that: the Modbus PDF and the 12000XP manual both say hours.
