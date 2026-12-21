# HR 149-151 — lead-acid equalization

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md). Spec-only (`idx`) group documented under T26.

| reg | name | unit | settings offset (ours) |
|---|---|---|---|
| HR 149 | EqualizationVolt | 0.1 V (the Modbus PDF prints no unit; range 500-590) | (factory-persisted; not in ours) |
| HR 150 | EqualizationInterval | day | (factory-persisted; not in ours) |
| HR 151 | EqualizationTime | hour (Modbus PDF + 12000XP manual; earlier "min" was wrong) | `+0x7c` |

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

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 149 | EqualizationVolt | equalization voltage | V | 0.1 | 1 | yes | high (name: HMI `Vchgref` in the equalize stage + 12000XP manual p.68); very high (unit: HMI 0.1 V + 12000XP manual + Modbus PDF); range conflict (factory accepts 48.0-59.0 V, 12000XP manual 50-59 V) | no | n/a (not served: reads constant 0, writes refused) | no | high (Monitor Center: 6000XP manual v1.6.3 p.29 web setting (Installer Settings, a Monitor Center chapter); was medium: 6000XP manual v1.6.3 p.29 (Installer Settings › Charge, also v1.1.7-v1.6.0; dropped from v1.7.x) `Equalization Voltage(V)`, lead-acid, 50-59 V, 0 when a lithium battery runs in lead-acid mode; firmware bounds: writes accept 48.0-59.0 V (0.1 V) (`tools/write6k.py`), a lower floor than the manual's 50 V; served from u16 `0x20006424` raw; LCD untraced) | HMI trace | — | — | — |
| HR 150 | EqualizationInterval | equalization interval | day | 1 | 0 | no | high (Monitor Center: 12000XP manual §16.3 p.68 web setting `Equalization Period(Days)` (its Monitor Center chapter); was medium: 12000XP manual p.68 only; no HMI field) | no | n/a (not served: reads constant 0; writes acknowledged and not stored) | no | high (Monitor Center: 6000XP manual v1.6.3 p.29 web setting (Installer Settings, a Monitor Center chapter); was medium: 6000XP manual v1.6.3 p.29 `Equalization Period(Days)`, 0-365 days for lead-acid (also v1.1.7-v1.6.0; dropped from v1.7.x); firmware bounds agree: writes accept 0-365 days (`tools/write6k.py`); served from u16 `0x20006426` raw; LCD untraced) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 151 | EqualizationTime | equalization duration | h | 1 | 0 | no | high (Monitor Center: 12000XP manual §16.3 p.68 web setting `Equalization Time(Hours)` (its Monitor Center chapter); was medium: 12000XP manual p.68 only; no HMI field) | no | n/a (not served: reads constant 0; writes acknowledged and not stored) | no | high (Monitor Center: 6000XP manual v1.6.3 p.29 web setting (Installer Settings, a Monitor Center chapter); was medium: 6000XP manual v1.6.3 p.29 `Equalization Time(Hours)`, 0-24 h for lead-acid (also v1.1.7-v1.6.0; dropped from v1.7.x); firmware bounds agree: writes accept 0-24 h (`tools/write6k.py`); served from u16 `0x20006428` raw; LCD untraced) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

None of the three has a settings field on the 12000XP's own screen, even with the battery type set to **lead-acid** (2026-12 re-crawl of every Settings and Data page). §14 of the 12000XP manual has no equalization item either; only the web portal does. **HR 149's value does render, though:** in lead-acid mode, during the equalization charge stage, Data › Battery `Vchgref` (and IR 83) shows HR 149 (see Trace evidence). That traced render, plus the 12000XP manual and the Modbus PDF, lifts HR 149 to high/very high. HR 150/151 only drive the stage machine that starts and ends that stage. Their meaning is now firmware-traced and agrees with both documents, but no screen shows them, so they stay medium: the 12000XP manual (portal §16.3, p.68) is their only rating signal. Searched again 2026-12 for an HMI field: no Settings or Data row, hidden or mode-dependent, reads `+0x7a`/`+0x7c` (`ramxref` + the lead-acid re-crawl below), and the stage machine's day counter isn't shown either.

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| HR 149 EqualizationVolt | Lead-acid equalization charge voltage, 0.1 V: the charge target during the equalize stage (shown then as `Vchgref` / IR 83). 12000XP and 6000XP accept 48.0-59.0 V (0 refused), default 58.8 V; the 18kPV doesn't serve it. | corrects: 0 (the chapters' lithium setting) is refused and the floor is 48.0 V, not 50; adds: the IR 83 link |
| HR 150 EqualizationInterval | Days between equalization cycles, counted from a date stamp written when HR 151 is set (the date link is inferred). 12000XP and 6000XP accept 0-365, default 30; the 18kPV doesn't serve it. | agrees on unit and range; adds: the default and the stage-machine link |
| HR 151 EqualizationTime | Length of the equalize stage in hours (the hour rate isn't measured); 0 disables equalization. 12000XP and 6000XP accept 0-24, default 0; the 18kPV doesn't serve it. | agrees; adds: 0 disables, default 0 |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| EqualizationVolt (HR 149) | name | `EqualizationVolt`, cell balancing voltage (Modbus PDF p.23) | no settings field. Its value is shown as Data › Battery `Vchgref:` (the charge-voltage target) **only in the lead-acid equalization stage** | "Equalization Voltage(V)", lead-acid only (portal §16.3, 12000XP manual p.68) | high (the HMI shows it as the equalize-stage charge target, not under its own name) |
|  | unit / scale | unit column blank; range 500-590 → 0.1 V | 0.1 V, 1 dp: seeded 573 → `Vchgref: 57.3V` (boot **588** = 58.8 V) | V, 50-59 V; set 0 for lithium in lead-acid mode | very high |
|  | range | 500-590 | write validator: **480-590** (48.0-59.0 V), any battery type; 0 and 479 → exception 3 | 50-59 V; "0" for lithium | **conflict**: the factory takes 48.0-49.9 V, which both documents exclude, and refuses the 12000XP manual's 0 |
| EqualizationInterval (HR 150) | name | `EqualizationInterval` (Modbus PDF p.23) | no field, lithium or lead-acid. Firmware: the stage machine compares it with the days elapsed since the last equalization | "Equalization Period(Days)" (12000XP manual p.68) | medium (12000XP manual + firmware + Modbus PDF agree; no HMI) |
|  | unit / range | day, 0-365 | — (boot **30**); write validator **0-365**, 366 → exception 3 | days, 0-365 | medium (firmware, Modbus PDF and 12000XP manual all agree; no HMI field) |
| EqualizationTime (HR 151) | name | `EqualizationTime`, duration (Modbus PDF p.23) | no field, lithium or lead-acid. Firmware: the length of the equalize stage; 0 disables equalization | "Equalization Time(Hours)" (12000XP manual p.68) | medium (12000XP manual + firmware + Modbus PDF agree; no HMI) |
|  | unit / range | **hour**, 0-24 | — (boot 0); write validator **0-24**, 25 → exception 3 | hours, 0-24 | medium (firmware, Modbus PDF and 12000XP manual agree; no HMI field) — **this file previously said minutes; no source supports that** |

### Trace evidence

- **Modbus end:** `sub_0801d48c` HR 149/150/151 → `0x2000c8d4/d6/d8` (settings `+0x78/+0x7a/+0x7c`, u16 raw, probe `0x1234 → 0x1234`).
- **Write end:** `sub_0801f596` @`0x08021094` (HR 149: `480 ≤ v < 591`), `0x080210d8` (HR 150: `v < 366`), `0x0802110c` (HR 151: `v < 25`); else exception 3. None of the three checks the battery type. A changed value sets the settings-dirty flag, so it persists. **Side effect of HR 151:** the write also stamps today's date from the RTC block (`0x2000d850`) into settings `+0x1d` (year, u16), `+0x1f` (month) and `+0x20` (day). The only other reader of that stamp is `sub_08034158`, which also reads HR 150/151. Reading it as "equalization period counted from this date" is an inference.
- **Equalization stage machine** `sub_08034158` (lead-acid charge stages, byte `0x2000d838`: 3 = float, 4 = equalize). If HR 151 = 0, the stage is forced to float and the counters are cleared, so **HR 151 = 0 disables equalization**. Otherwise, at each date change it counts the days from the `+0x1d` date stamp to today (`sub_08016460`). Once that count is ≥ HR 150, it enters stage 4 and re-stamps the date. In stage 4 a counter steps once per 18000 counts of a sub-counter. When it reaches HR 151 the stage drops back to float. That is consistent with HR 151 in hours, but the pass rate behind "18000 = 1 h" is not measured.
- **HMI end (HR 149):** `fn_FreedWON` @`0x08035d68`..`0x08035da0` (lead-acid branch) sets the charge-voltage target `0x2000d7b4` (= IR 83 `Vchgref`, drawn by `sub_0800ded2`) from the stage byte: stage 3 → HR 144 (`+0x76`), stage 4 → **HR 149** (`+0x78`), otherwise HR 99 (`+0x74`). **Render check:** lead-acid; seed `0x2000c8d4 = 573`, HR 151 RAM = 5, stage byte = 4 → Data › Battery p1 `Vchgref: 57.3V`. The same run with stage 3 and HR 144 RAM = 531 → `Vchgref: 53.1V`.
- **Black-box (fresh boot per value, factory on the USART3 register oracle):** HR 149 0/1/479 → reject:3, 480/498/499/500/590 → accept, 591 → reject:3; HR 150 0/365 accept, 366 reject:3; HR 151 0/24 accept, 25 reject:3. Pinned in `test_leadacid_hr_write_windows`.
- **Other readers:** `tools/ramxref.py` lists only config load/save (`sub_08012cd8`, `sub_08013808`), getter, setter, the DSP-push builders `sub_08024716` / `sub_08025028`, and (HR 150/151) `sub_08034158`. It misses `fn_FreedWON`, which reads `+0x78` through a base register the tool doesn't resolve (found by disassembly, above). No HMI (0x0800xxxx) code reads these words directly, and there is no literal pointer to `0x2000c8d4..d9` anywhere in the image (so no table-driven HMI row either).
- **Lead-acid re-crawl (2026-12):** battery type set to lead-acid the way the HMI does it (Common › Battery Type › SET → HR 0 `0x99c0`, see [HR147_148](HR147_148-battery-capacity.md#how-the-battery-type-is-selected)), then every Settings tab and page (Common 1-2, Application 1-4, Charge 1-4, DisCharge 1-3, Other, Basic) and every Data tab and page rendered. No equalization row on any of them.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 149 152 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 149-151 aren't served: they read constant 0. HR 149 writes are refused; HR 150/151 writes are acknowledged and not stored. The 18kPV manual has no equalization setting (searched: equaliz, balancing).

### Terminology / discrepancies

- Modbus PDF "cell balancing voltage / equilibrium duration" vs 12000XP manual "Equalization Voltage / Period / Time" — same settings.
- Unit of HR 151: Modbus PDF and 12000XP manual both say hours; the earlier "min" in this file is corrected.
- **HR 149 range:** the factory's floor is 48.0 V, not the 50.0 V of the Modbus PDF (500) and 12000XP manual (50 V). The 12000XP manual also says to set the three equalization values to 0 when a lithium pack runs in lead-acid mode. HR 150/151 take 0, but HR 149 refuses it, so the lowest settable voltage is 48.0 V.

### Monitor Center (2026-12)

Raised from medium to high under the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision, 2026-12): a concept a Monitor Center document defines, expands on or mentions raises a medium field to high. The per-source tables above predate it.

- **HR 149** `EqualizationVolt`, 6000XP: 6000XP manual v1.6.3 p.29 web setting (Installer Settings, a Monitor Center chapter).
- **HR 150** `EqualizationInterval`, 6000XP: 6000XP manual v1.6.3 p.29 web setting (Installer Settings, a Monitor Center chapter).
- **HR 151** `EqualizationTime`, 6000XP: 6000XP manual v1.6.3 p.29 web setting (Installer Settings, a Monitor Center chapter).
- **HR 150** `EqualizationInterval`, 12000XP: 12000XP manual §16.3 p.68 web setting `Equalization Period(Days)` (its Monitor Center chapter).
- **HR 151** `EqualizationTime`, 12000XP: 12000XP manual §16.3 p.68 web setting `Equalization Time(Hours)` (its Monitor Center chapter).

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

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 149 | EqualizationVolt | u16 `0x20006424` raw | `588` | v1.6.3 p.29 `Equalization Voltage(V)` 50-59 V (v1.7.3 silent) |
| HR 150 | EqualizationInterval | u16 `0x20006426` raw | `30` | v1.6.3 p.29 `Equalization Period(Days)` 0-365 (v1.7.3 silent) |
| HR 151 | EqualizationTime | u16 `0x20006428` raw | `0` | v1.6.3 p.29 `Equalization Time(Hours)` 0-24 (v1.7.3 silent) |
