# AC First windows

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): XR 60 HR 152-157.

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 152 b0-7 | ACFirstStartHour | AC First P1 start, hour | The hour that AC First window P1 starts. The grid supplies the loads inside the window. The start is included and the end isn't; equal times mean no window. **12000XP:** IR 126 bit 8 shows that a window is active. **6000XP:** IR 126 bit 8 shows that a window is active. **18kPV/XR 60:** Not served. | HMI trace |
| HR 152 b8-15 | ACFirstStartMinute | AC First P1 start, minute | The minute that AC First window P1 starts. **18kPV/XR 60:** Not served. | HMI trace |
| HR 153 b0-7 | ACFirstEndHour | AC First P1 end, hour | The hour that AC First window P1 ends. **18kPV/XR 60:** Not served. | HMI trace |
| HR 153 b8-15 | ACFirstEndMinute | AC First P1 end, minute | The minute that AC First window P1 ends. **18kPV/XR 60:** Not served. | HMI trace |
| HR 154 b0-7 | ACFirstStartHour1 | AC First P2 start, hour | The hour that AC First window P2 starts. It works as window P1 does. **18kPV/XR 60:** Not served. | HMI trace |
| HR 154 b8-15 | ACFirstStartMinute1 | AC First P2 start, minute | The minute that AC First window P2 starts. **18kPV/XR 60:** Not served. | HMI trace |
| HR 155 b0-7 | ACFirstEndHour1 | AC First P2 end, hour | The hour that AC First window P2 ends. It works as window P1 does. **18kPV/XR 60:** Not served. | HMI trace |
| HR 155 b8-15 | ACFirstEndMinute1 | AC First P2 end, minute | The minute that AC First window P2 ends. **18kPV/XR 60:** Not served. | HMI trace |
| HR 156 b0-7 | ACFirstStartHour2 | AC First P3 start, hour | The hour that AC First window P3 starts. It works as window P1 does. **18kPV/XR 60:** Not served. | HMI trace |
| HR 156 b8-15 | ACFirstStartMinute2 | AC First P3 start, minute | The minute that AC First window P3 starts. **18kPV/XR 60:** Not served. | HMI trace |
| HR 157 b0-7 | ACFirstEndHour2 | AC First P3 end, hour | The hour that AC First window P3 ends. It works as window P1 does. **18kPV/XR 60:** Not served. | HMI trace |
| HR 157 b8-15 | ACFirstEndMinute2 | AC First P3 end, minute | The minute that AC First window P3 ends. **18kPV/XR 60:** Not served. | HMI trace |

<!-- End of the generated part. -->

## Behavior

- **Three windows, P1-P3.** Each start and each end is one register: low byte = hour, high byte = minute.

  | window | start | end |
  |---|---|---|
  | P1 | HR 152 | HR 153 |
  | P2 | HR 154 | HR 155 |
  | P3 | HR 156 | HR 157 |
- **HR 75 or HR 201 hands the PV from the battery to the loads**, with hybrid mode on ([trace](schedules.md#what-hr-75-and-hr-201-stop-on-the-xps)).
- **Inside a window the grid takes the loads.** The start is included, the end isn't, and a window can wrap past midnight.
  Equal start and end means no window. A window that leaves out one minute (00:00-23:59, or an end one minute before the start) is active
  all day, that minute included ([Q36](../../../31-factory-quirks.md)).
- **Not served on the 18kPV,** where a write to HR 152 or 155 is still acknowledged and then dropped.
- **They set when AC First applies, not the output priority.** The Modbus PDF's priority mode is
  [HR 145](off-grid-output.md) (value 2).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 152 b0-7 | ACFirstStartHour | h | 1 | 0 | yes | very high | HMI 0-23; manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 152 b8-15 | ACFirstStartMinute | min | 1 | 0 | yes | very high | HMI 0-59; manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 153 b0-7 | ACFirstEndHour | h | 1 | 0 | yes | very high | HMI 0-23; manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 153 b8-15 | ACFirstEndMinute | min | 1 | 0 | yes | very high | HMI 0-59; manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 154 b0-7 | ACFirstStartHour1 | h | 1 | 0 | yes | very high | HMI 0-23; manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 154 b8-15 | ACFirstStartMinute1 | min | 1 | 0 | yes | very high | HMI 0-59; manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 155 b0-7 | ACFirstEndHour1 | h | 1 | 0 | yes | very high | HMI 0-23; manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 155 b8-15 | ACFirstEndMinute1 | min | 1 | 0 | yes | very high | HMI 0-59; manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 156 b0-7 | ACFirstStartHour2 | h | 1 | 0 | yes | very high | HMI 0-23; manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 156 b8-15 | ACFirstStartMinute2 | min | 1 | 0 | yes | very high | HMI 0-59; manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 157 b0-7 | ACFirstEndHour2 | h | 1 | 0 | yes | very high | HMI 0-23; manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 157 b8-15 | ACFirstEndMinute2 | min | 1 | 0 | yes | very high | HMI 0-59; manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |

<!-- End of the generated part. -->

> Firmware: `ceaa-07xx`.

- **Served from:** u16 `0x2000c8c0`..`0x2000c8ca` (settings `0x2000c85c` `+0x64`..`+0x6e`) raw.
- **Shown as:** the `AC First` page, Settings › Application p2/4: `P1 Start:` / `End:`, then `P2` and `P3`, as `HH:MM`.
- **Editor limits:** the hour holds 0-23 and the minute 0-59, each wrapping at both ends
  ([trace](#trace-evidence-12000xp)).

### Writes and side-effects

- **Persisted to config flash.**
- **Evaluated on the ARM against the clock** ([HR 12-14](device-settings.md)): `sub_080352d0` reads the RTC and walks the
  three windows. A window is active if `start ≤ now < end`, with midnight wrap.
- **The verdict is IR 126 bit 8** ("AC-First window active now"). It also goes to the DSP, in bit 4 of every config
  frame's header byte `0x0e` ([frame header](../../ARM-USART3-DSP/frame-header.md)); the window settings go out in config block 5
  ([Test coverage](#test-coverage)). Full trace, with the black-box
  test: [`docs/25`](../../../25-modbus-register-spaces.md) §3.
- **The windows alone decide AC First.** HR 145 isn't served here (reads 0).

### Why these ratings

| field | basis |
|---|---|
| name and packing | **very high:** HMI `AC First` P1-P3 + 12000XP manual p.54 (Fig 14.20, Application page 2/3), p.67 (§16.2 `AC first Start/End Time (1-3)`) + Modbus PDF p.23-24 |
| range | **very high:** HMI editor limits (static trace, not render-tested) + 12000XP manual 00:00-23:59 + Modbus PDF |
| default | **high:** `00:00` for all six on a cold boot + 12000XP manual 00:00 / 00:00 |
| meaning | **high:** 12000XP manual (only AC powers the loads and all PV charges the battery) + the firmware window test |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 152 b0-7 | ACFirstStartHour | — | — | — | no | n/a (not served) | — |
| HR 152 b8-15 | ACFirstStartMinute | — | — | — | no | n/a (not served) | — |
| HR 153 b0-7 | ACFirstEndHour | — | — | — | no | n/a (not served) | — |
| HR 153 b8-15 | ACFirstEndMinute | — | — | — | no | n/a (not served) | — |
| HR 154 b0-7 | ACFirstStartHour1 | — | — | — | no | n/a (not served) | — |
| HR 154 b8-15 | ACFirstStartMinute1 | — | — | — | no | n/a (not served) | — |
| HR 155 b0-7 | ACFirstEndHour1 | — | — | — | no | n/a (not served) | — |
| HR 155 b8-15 | ACFirstEndMinute1 | — | — | — | no | n/a (not served) | — |
| HR 156 b0-7 | ACFirstStartHour2 | — | — | — | no | n/a (not served) | — |
| HR 156 b8-15 | ACFirstStartMinute2 | — | — | — | no | n/a (not served) | — |
| HR 157 b0-7 | ACFirstEndHour2 | — | — | — | no | n/a (not served) | — |
| HR 157 b8-15 | ACFirstEndMinute2 | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build.

**Not served.** The AC-First windows don't exist on this image, in the firmware or on the LCD:

- **Read:** the HR bank serializer `sub_0803ab14` reads **no RAM** for HR 145-157 and serves constant 0
  (`reg_ram_trace.py hr 145 158` on the 18kPV image). HR 158 (`0x20008a4a`) is the next served register.
- **Write to HR 152 or 155:** **acknowledged and dropped.** Their switch case goes straight to the shared
  accept-and-do-nothing exit (`0x08020a3e`): no setting RAM changes and the config-dirty flag `0x20009a1c` isn't set.
- **Write to HR 153, 154, 156 or 157:** **exception.** They have no case, so the handler sets `0x20009a7d` and the
  dispatcher `sub_0801bf78` answers with the 17-byte exception reply instead of the 18-byte echo. The mix inside one group
  is a factory quirk ([`docs/31`](../../../31-factory-quirks.md)).
- **How the writes were tested:** emulated func-06 frames into the write handler `sub_0801c704`. As a control, an HR 68 write
  (AC-charge window) in the same harness stores hour/minute to `0x2000890c/0d` and sets `0x20009a1c`.
- **LCD:** no AC-First page ([method](../../../49-18kpv-dwin-hmi.md)). Its time windows are "AC charge" Time 1-3 and "Charge
  first (PV)" Time 1-3 (Charge tab) and "Forced discharge" Time 1-3 (Discharge tab), which map to other HR groups.
- **Only App 1B has been examined.** Newer 18kPV Apps (e.g. `FAAB-27xx`) may add the feature. Repeat the read and write
  checks on any newer image before generalising.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| all | **n/a (not served):** reads 0, writes ignored or refused, no LCD field. The 18kPV manual has no AC-First setting either (searched: AC first, AC load; its Charge and Discharge pages, p.47-48, list only the windows above) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 152 b0-7 | ACFirstStartHour | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23 (0) |
| HR 152 b8-15 | ACFirstStartMinute | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59 (0) |
| HR 153 b0-7 | ACFirstEndHour | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23 (0) |
| HR 153 b8-15 | ACFirstEndMinute | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59 (0) |
| HR 154 b0-7 | ACFirstStartHour1 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23 (0) |
| HR 154 b8-15 | ACFirstStartMinute1 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59 (0) |
| HR 155 b0-7 | ACFirstEndHour1 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23 (0) |
| HR 155 b8-15 | ACFirstEndMinute1 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59 (0) |
| HR 156 b0-7 | ACFirstStartHour2 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23 (0) |
| HR 156 b8-15 | ACFirstStartMinute2 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59 (0) |
| HR 157 b0-7 | ACFirstEndHour2 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23 (0) |
| HR 157 b8-15 | ACFirstEndMinute2 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59 (0) |

<!-- End of the generated part. -->

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

### Where each register lives (6000XP)

| reg | served from (raw) | shown as |
|---|---|---|
| HR 152 | u16 `0x20006410` | setting 15, `P1 hhmm` start |
| HR 153 | u16 `0x20006412` | setting 15, `P1 hhmm` end |
| HR 154 | u16 `0x20006414` | setting 15, `P2 hhmm` start |
| HR 155 | u16 `0x20006416` | setting 15, `P2 hhmm` end |
| HR 156 | u16 `0x20006418` | setting 15, `P3 hhmm` start |
| HR 157 | u16 `0x2000641a` | setting 15, `P3 hhmm` end |

**LCD trace** (seeded register RAM → what the panel shows; `tools/seg6k.py`): seeding `0x20006410` with 12 shows `1200`, and
`0x20006411` with 34 shows `0034`. With the bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1
`0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`. So in every register the low byte is the hour and the high byte the minute.

**Writes** (`tools/write6k.py`, the other byte of the word at its boot value): hour 0-23, minute 0-59.

**Evaluated on the ARM against the clock,** as on the 12000XP: `sub_0801aba8` is the same code, and its verdict is IR 126 bit 8
([trace](generator.md#ac-first-window-active-ir-126-bit-8)).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| all | **very high:** LCD trace (setting 15) + 6000XP manual v1.7.3 p.44 (setting 15 `AC Input Load Timer`: the grid supplies the load in start/end times 1-3) + Modbus PDF |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 152 b0-7 | ACFirstStartHour | — | — | — | no | n/a (not served) | — |
| HR 152 b8-15 | ACFirstStartMinute | — | — | — | no | n/a (not served) | — |
| HR 153 b0-7 | ACFirstEndHour | — | — | — | no | n/a (not served) | — |
| HR 153 b8-15 | ACFirstEndMinute | — | — | — | no | n/a (not served) | — |
| HR 154 b0-7 | ACFirstStartHour1 | — | — | — | no | n/a (not served) | — |
| HR 154 b8-15 | ACFirstStartMinute1 | — | — | — | no | n/a (not served) | — |
| HR 155 b0-7 | ACFirstEndHour1 | — | — | — | no | n/a (not served) | — |
| HR 155 b8-15 | ACFirstEndMinute1 | — | — | — | no | n/a (not served) | — |
| HR 156 b0-7 | ACFirstStartHour2 | — | — | — | no | n/a (not served) | — |
| HR 156 b8-15 | ACFirstStartMinute2 | — | — | — | no | n/a (not served) | — |
| HR 157 b0-7 | ACFirstEndHour2 | — | — | — | no | n/a (not served) | — |
| HR 157 b8-15 | ACFirstEndMinute2 | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 152 | constant 0 |
| HR 153 | constant 0 |
| HR 154 | constant 0 |
| HR 155 | constant 0 |
| HR 156 | constant 0 |
| HR 157 | constant 0 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 152 lo to HR 157 hi | **n/a (not served):** the register answers a constant and reads no RAM |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 152-157 ACFirstStart/End{Hour,Minute}{,1,2} | Modbus PDF p.23-24 | `ACFirstStartHour` … `ACFirstEndMinute2` | AC load start/end time, hour 0-23 and minute 0-59, three windows |
|  | 12000XP HMI | `AC First` page, Settings › Application p2/4: `P1 Start:` / `End:`, `P2`, `P3` | `HH:MM`, hour from the low byte |
|  | 12000XP manual p.54 (Fig 14.20) | `AC First: Start 00:00 - End 00:00` | the time when only AC powers the loads and all PV charges the battery, 00:00-23:59 |
|  | 12000XP manual p.67 (§16.2, Monitor Center chapter); p.72 | `AC first Start Time (1 – 3)`, `AC first End Time (1 – 3)`; working mode `AC First Mode` | start and end of the AC-only-to-loads period, three of them; the mode has grid power the loads before battery or PV |
|  | 6000XP LCD | setting 15, `P1`-`P3` `hhmm` start/end | shows hour then minute |
|  | 6000XP manual v1.7.3 p.44 | `AC Input Load Timer Settings` (setting 15) | start/end times 1-3 in which the grid supplies the load, default 00:00-00:00 |
|  | 6000XP manual v1.6.3 p.24, p.28 (End User / Installer Settings, Monitor Center chapters) | `AC first Start Time 1, 2, 3` / `AC first End Time 1, 2, 3` (p.24); `AC first Start Time 1-3` / `AC first Stop Time 1-3` (p.28) | the periods in which the inverter passes grid power through to the loads |
|  | Lux SNA-US 12K manual PDF page 27 (12000XP); Lux SNA-US 6000 manual PDF page 27 (6000XP) | `AC First` | in the set time AC carries the load first and solar charges the battery |
|  | others | — | silent (18kPV LCD, 18kPV manuals, Lux 18kPV twin; the Monitor Center Overview has no AC First setting) |

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: HR 152 lo ACFirstStartHour, HR 152 hi ACFirstStartMinute, HR 153 lo ACFirstEndHour, HR 153 hi ACFirstEndMinute, HR 154 lo ACFirstStartHour1, HR 154 hi ACFirstStartMinute1, HR 155 lo ACFirstEndHour1, HR 155 hi ACFirstEndMinute1, HR 156 lo ACFirstStartHour2, HR 156 hi ACFirstStartMinute2, HR 157 lo ACFirstEndHour2, HR 157 hi ACFirstEndMinute2.

### Trace evidence (12000XP)

- **Modbus end:** HR getter `sub_0801d48c` cases 152-157 return the u16s at `0x2000c8c0 … 0x2000c8ca` (`0x2000c85c+0x64 … +0x6e`) raw (probe `0x1234 → 0x1234`).
- **HMI end:** the AC First page editors `sub_08008c10` … `sub_08008cf0` point the edit cursor at each of `+0x64 … +0x6e` and render low byte as hour, high byte as minute.
- **Render check:** seeded 152 = `0x1e07`, 153 = `0x2d08`, 154 = `0x0010`, 155 = `0x3b17`, 156 = `0x0501`, 157 = `0x0c02` → p2 shows `P1 Start 07:30 End 08:45`, `P2 Start 16:00 End 23:59`, `P3 Start 01:05 End 02:12`.
- **Editor limits** (static): the shared `HH:MM` editor `sub_08007078` wraps the hour 24 → 0 and below 0 → 23
  (@`0x080071e4`), and the minute 60 → 0 and below 0 → 59 (@`0x08007238`). Not render-tested.

### Names and terminology

- The Modbus PDF says "AC load" time; HMI and 12000XP manual call it `AC First`. Modbus PDF slot suffixes `""/1/2` = HMI `P1/P2/P3`.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **Evaluated vs RTC (HR 152-157):** [`test_timewindow.py`](../../../../tests/test_timewindow.py) / [`timewindow_contract.py`](../../../../tests/timewindow_contract.py) `acfirst` (all three slots, midnight wrap, start-incl/end-excl edges), on the 12000XP and both 6000XP images.
- **DSP push (HR 152-157 → config block 5):** [`test_dsp_push.py`](../../../../tests/test_dsp_push.py) / [`dsppush_contract.py`](../../../../tests/dsppush_contract.py) `DSP_PUSH`.
- **End-to-end over the wire (HR 152/153 → IR 126 bit 8):** [`test_arm_sim.py`](../../../../tests/test_arm_sim.py) `test_modbus_acfirst_window_tracks_rtc`.
- **What the unit does (HR 152/153, factory):** [`test_clock_factory_only.py`](../../../../tests/test_clock_factory_only.py) (`make test-clock`): with ARM and DSP linked, it leaves the grid for the battery when the window ends and returns when it starts, also over midnight.
- **Pure predicate:** [`test_acfirst.c`](../../../../tests/test_acfirst.c).
- **Persistence (HR 152-157, slot 0 `+0x64..+0x6e`):** [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py) / [`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py) — written, journaled, and read back across both images. Offsets pinned by the T03 probe (not in docs/23's original table).

## History

- 2026-12, **corrected:** the window verdict was said to stay on the ARM. It is in the header of every ARM → DSP config frame.
- 2026-12: 12000XP range raised from high to very high, once the HMI editor limits were traced.
