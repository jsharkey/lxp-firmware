# HR 152-157 — AC-First load time windows

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

Three AC-First windows, each start/end packed `low=hour(0-23)`, `high=minute(0-59)`:

| window | start | end |
|---|---|---|
| 0 | HR 152 | HR 153 |
| 1 | HR 154 | HR 155 |
| 2 | HR 156 | HR 157 |

## Side-effects of writing

**Persisted to config flash and evaluated ARM-side against the clock** — this is
the proven AC-First observable. `sub_080352d0` reads the RTC and walks these three
windows (config buffer `0x2000c85c+0x64` = HR 152-157); a window is active iff
`start ≤ now < end` (start-inclusive, end-exclusive, with midnight wrap). The
result funnels to **IR 126 bit 8** ("AC-First window active now") and is **not
pushed to the DSP** — the derived verdict stays ARM-side. Full trace, including the
black-box test: [`docs/25`](../../25-modbus-register-spaces.md) §3.

This controls *when* AC-first applies. The Modbus PDF's separate *priority mode*
[`HR145-OutputPrioConfig`](HR145-OutputPrioConfig.md) (value 2) is not served on the 12000XP (reads 0), see below.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (12000XP); FAAB-1Bxx (18kPV, see [18kPV](#18kpv)).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 152 lo | ACFirstStartHour | AC First P1 start hour | h | 1 | 0 | yes | very high (HMI `AC First` P1-P3 + 12000XP manual p.54 + Modbus PDF) | no | n/a (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field; 18kPV manual silent) | yes | very high (LCD trace: setting 15 (`P1 hhmm` start time: seeding the low byte `0x20006410` with 12 shows `1200`); 6000XP manual p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3; served from u16 `0x20006410` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`): this byte accepts 0..23 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 152 hi | ACFirstStartMinute | AC First P1 start minute | min | 1 | 0 | yes | very high (HMI `AC First` P1-P3 + 12000XP manual p.54 + Modbus PDF) | no | n/a (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field; 18kPV manual silent) | yes | very high (LCD trace: setting 15 (`P1 hhmm` start time: seeding the high byte `0x20006411` with 34 shows `0034`); 6000XP manual p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3; served from u16 `0x20006410` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`): this byte accepts 0..59 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 153 lo | ACFirstEndHour | AC First P1 end hour | h | 1 | 0 | yes | very high (HMI `AC First` P1-P3 + 12000XP manual p.54 + Modbus PDF) | no | n/a (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field; 18kPV manual silent) | yes | very high (LCD trace: setting 15, `P1 hhmm` end time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006412` (this register's low byte) is the hour; 6000XP manual p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3; Modbus PDF agrees; served from u16 `0x20006412` raw; `tools/seg6k.py`; writes (`tools/write6k.py`): this byte accepts 0..23 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 153 hi | ACFirstEndMinute | AC First P1 end minute | min | 1 | 0 | yes | very high (HMI `AC First` P1-P3 + 12000XP manual p.54 + Modbus PDF) | no | n/a (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field; 18kPV manual silent) | yes | very high (LCD trace: setting 15, `P1 hhmm` end time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006413` (this register's high byte) is the minute; 6000XP manual p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3; Modbus PDF agrees; served from u16 `0x20006412` raw; `tools/seg6k.py`; writes (`tools/write6k.py`): this byte accepts 0..59 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 154 lo | ACFirstStartHour1 | AC First P2 start hour | h | 1 | 0 | yes | very high (HMI `AC First` P1-P3 + 12000XP manual p.54 + Modbus PDF) | no | n/a (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field; 18kPV manual silent) | yes | very high (LCD trace: setting 15, `P2 hhmm` start time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006414` (this register's low byte) is the hour; 6000XP manual p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3; Modbus PDF agrees; served from u16 `0x20006414` raw; `tools/seg6k.py`; writes (`tools/write6k.py`): this byte accepts 0..23 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 154 hi | ACFirstStartMinute1 | AC First P2 start minute | min | 1 | 0 | yes | very high (HMI `AC First` P1-P3 + 12000XP manual p.54 + Modbus PDF) | no | n/a (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field; 18kPV manual silent) | yes | very high (LCD trace: setting 15, `P2 hhmm` start time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006415` (this register's high byte) is the minute; 6000XP manual p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3; Modbus PDF agrees; served from u16 `0x20006414` raw; `tools/seg6k.py`; writes (`tools/write6k.py`): this byte accepts 0..59 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 155 lo | ACFirstEndHour1 | AC First P2 end hour | h | 1 | 0 | yes | very high (HMI `AC First` P1-P3 + 12000XP manual p.54 + Modbus PDF) | no | n/a (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field; 18kPV manual silent) | yes | very high (LCD trace: setting 15, `P2 hhmm` end time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006416` (this register's low byte) is the hour; 6000XP manual p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3; Modbus PDF agrees; served from u16 `0x20006416` raw; `tools/seg6k.py`; writes (`tools/write6k.py`): this byte accepts 0..23 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 155 hi | ACFirstEndMinute1 | AC First P2 end minute | min | 1 | 0 | yes | very high (HMI `AC First` P1-P3 + 12000XP manual p.54 + Modbus PDF) | no | n/a (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field; 18kPV manual silent) | yes | very high (LCD trace: setting 15, `P2 hhmm` end time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006417` (this register's high byte) is the minute; 6000XP manual p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3; Modbus PDF agrees; served from u16 `0x20006416` raw; `tools/seg6k.py`; writes (`tools/write6k.py`): this byte accepts 0..59 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 156 lo | ACFirstStartHour2 | AC First P3 start hour | h | 1 | 0 | yes | very high (HMI `AC First` P1-P3 + 12000XP manual p.54 + Modbus PDF) | no | n/a (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field; 18kPV manual silent) | yes | very high (LCD trace: setting 15, `P3 hhmm` start time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006418` (this register's low byte) is the hour; 6000XP manual p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3; Modbus PDF agrees; served from u16 `0x20006418` raw; `tools/seg6k.py`; writes (`tools/write6k.py`): this byte accepts 0..23 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 156 hi | ACFirstStartMinute2 | AC First P3 start minute | min | 1 | 0 | yes | very high (HMI `AC First` P1-P3 + 12000XP manual p.54 + Modbus PDF) | no | n/a (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field; 18kPV manual silent) | yes | very high (LCD trace: setting 15, `P3 hhmm` start time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006419` (this register's high byte) is the minute; 6000XP manual p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3; Modbus PDF agrees; served from u16 `0x20006418` raw; `tools/seg6k.py`; writes (`tools/write6k.py`): this byte accepts 0..59 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 157 lo | ACFirstEndHour2 | AC First P3 end hour | h | 1 | 0 | yes | very high (HMI `AC First` P1-P3 + 12000XP manual p.54 + Modbus PDF) | no | n/a (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field; 18kPV manual silent) | yes | very high (LCD trace: setting 15, `P3 hhmm` end time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x2000641a` (this register's low byte) is the hour; 6000XP manual p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3; Modbus PDF agrees; served from u16 `0x2000641a` raw; `tools/seg6k.py`; writes (`tools/write6k.py`): this byte accepts 0..23 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 157 hi | ACFirstEndMinute2 | AC First P3 end minute | min | 1 | 0 | yes | very high (HMI `AC First` P1-P3 + 12000XP manual p.54 + Modbus PDF) | no | n/a (not served on FAAB-1B: reads 0, writes ignored or refused; no LCD field; 18kPV manual silent) | yes | very high (LCD trace: setting 15, `P3 hhmm` end time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x2000641b` (this register's high byte) is the minute; 6000XP manual p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3; Modbus PDF agrees; served from u16 `0x2000641a` raw; `tools/seg6k.py`; writes (`tools/write6k.py`): this byte accepts 0..59 with the rest of the word at its boot value) | HMI trace | — | — | — |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| HR 152 lo ACFirstStartHour | Start hour (0-23) of AC-First window P1, the low byte of HR 152. Inside a window (start inclusive, end exclusive, wrapping past midnight) the grid takes the loads; on the 12000XP the ARM's window verdict is IR 126 bit 8. What the power stages then do is not traced here. Served on the 12000XP and 6000XP; not on the 18kPV (reads 0). | — (silent) |
| HR 152 hi ACFirstStartMinute | Start minute (0-59) of window P1, the high byte of HR 152. Otherwise as HR 152 lo. | — (silent) |
| HR 153 lo ACFirstEndHour | End hour (0-23) of window P1, low byte of HR 153. Otherwise as HR 152 lo. | — (silent) |
| HR 153 hi ACFirstEndMinute | End minute (0-59) of window P1, high byte of HR 153. Otherwise as HR 152 lo. | — (silent) |
| HR 154 lo ACFirstStartHour1 | Start hour of window P2, low byte of HR 154. Otherwise as HR 152 lo. | — (silent) |
| HR 154 hi ACFirstStartMinute1 | Start minute of window P2, high byte of HR 154. Otherwise as HR 152 lo. | — (silent) |
| HR 155 lo ACFirstEndHour1 | End hour of window P2, low byte of HR 155. Otherwise as HR 152 lo. | — (silent) |
| HR 155 hi ACFirstEndMinute1 | End minute of window P2, high byte of HR 155. Otherwise as HR 152 lo. | — (silent) |
| HR 156 lo ACFirstStartHour2 | Start hour of window P3, low byte of HR 156. Otherwise as HR 152 lo. | — (silent) |
| HR 156 hi ACFirstStartMinute2 | Start minute of window P3, high byte of HR 156. Otherwise as HR 152 lo. | — (silent) |
| HR 157 lo ACFirstEndHour2 | End hour of window P3, low byte of HR 157. Otherwise as HR 152 lo. | — (silent) |
| HR 157 hi ACFirstEndMinute2 | End minute of window P3, high byte of HR 157. Otherwise as HR 152 lo. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ACFirstStart/End{,1,2}Hour/Minute (HR 152-157) | name | `ACFirstStartHour` … `ACFirstEndMinute2`, AC-load start/end time (Modbus PDF p.23-24) | `AC First` page, Settings › Application p2/4: `P1 Start:`/`End:` = HR 152/153, `P2` = 154/155, `P3` = 156/157 | `AC First` Start/End (12000XP manual p.54, Fig 14.20, Application page 2/3); §16.2 "AC first Start/End Time (1-3)" (12000XP manual p.67) | very high |
|  | packing | low byte = hour, high byte = minute | `HH:MM` shows low byte as hour, high byte as minute (rendered) | `00:00` format | very high |
|  | range | hour 0-23, minute 0-59 | shared `HH:MM` editor `sub_08007078` (static, 2026-12): hour wraps 24 → 0 and below 0 → 23 (@`0x080071e4`), minute wraps 60 → 0 and below 0 → 59 (@`0x08007238`), so the editor holds 0-23 / 0-59; not render-tested | 00:00-23:59 | very high (HMI editor limits, static trace + 12000XP manual + Modbus PDF agree). Was high with the editor limits untested |
|  | default | — | `00:00` for all six (cold boot) | 00:00 / 00:00 | high |
|  | semantics | AC load start/end time | — | the windows in which only AC powers the loads and PV charges the battery | high (12000XP manual + firmware window test: start-inclusive, end-exclusive, midnight wrap) |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c` cases 152-157 return the u16s at `0x2000c8c0 … 0x2000c8ca` (`0x2000c85c+0x64 … +0x6e`) raw (probe `0x1234 → 0x1234`).
- **HMI end:** the AC First page editors `sub_08008c10` … `sub_08008cf0` point the edit cursor at each of `+0x64 … +0x6e` and render low byte as hour, high byte as minute.
- **Render check:** seeded 152 = `0x1e07`, 153 = `0x2d08`, 154 = `0x0010`, 155 = `0x3b17`, 156 = `0x0501`, 157 = `0x0c02` → p2 shows `P1 Start 07:30 End 08:45`, `P2 Start 16:00 End 23:59`, `P3 Start 01:05 End 02:12`.

### Terminology / discrepancies

- The Modbus PDF says "AC load" time; HMI and 12000XP manual call it `AC First`. Modbus PDF slot suffixes `""/1/2` = HMI `P1/P2/P3`.
- Output priority itself (Modbus PDF HR 145) is **not** a setting on the 12000XP ([HR145](HR145-OutputPrioConfig.md) reads constant 0). On this image the windows alone decide AC First.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (FAAB-1B1C), LCD `…_V18_18KPV_…_20241114`. Method: [`docs/49`](../../49-18kpv-dwin-hmi.md).

**The AC-First windows do not exist on this 18kPV image.** They are proven on the
12000XP above, and on the 18kPV they're absent end to end:

- **Read:** the HR bank serializer `sub_0803ab14` reads **no RAM** for HR 145-157
  and serves constant 0 (`reg_ram_trace.py hr 145 158` on the 18kPV image).
  HR 158 (`0x20008a4a`) is the next served register.
- **Write** (emulated func-06 frames into the write handler `sub_0801c704`):
  - HR **152** and **155** have a switch case that goes straight to the shared
    accept-and-do-nothing exit (`0x08020a3e`). The write is **acknowledged and
    dropped**: no setting RAM changes and the config-dirty flag `0x20009a1c` is not set.
  - HR **153, 154, 156, 157** have **no case**. The handler sets `0x20009a7d`,
    and the dispatcher `sub_0801bf78` answers with the 17-byte **exception
    reply** instead of the 18-byte echo.
  - Control: an HR 68 write (AC-charge window) in the same harness stores
    hour/minute to `0x2000890c/0d` and sets `0x20009a1c`, so the harness works.
- **LCD:** no AC-First page. The 18kPV's time-window settings are "AC charge"
  Time 1-3 and "Charge first (PV)" Time 1-3 (Charge tab) and "Forced discharge"
  Time 1-3 (Discharge tab). Those map to other HR groups, not this one. The 18kPV manual has no AC-First setting either (searched: AC first, AC load; its Charge and Discharge pages, 18kPV manual p.47-48, list only those windows).
- The mixed accept/refuse pattern inside one six-register group is recorded as
  a factory quirk in [`docs/31`](../../31-factory-quirks.md).

> Only App 1B has been examined. Newer 18kPV Apps (e.g. `FAAB-27xx`) may add the
> feature. Re-run the two commands above on any newer image before generalising.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Evaluated vs RTC (HR 152-157):** [`test_timewindow.py`](../../../tests/test_timewindow.py) / [`timewindow_contract.py`](../../../tests/timewindow_contract.py) `acfirst` (all three slots, midnight wrap, start-incl/end-excl edges).
- **DSP push (HR 152-157 → config block 5):** [`test_dsp_push.py`](../../../tests/test_dsp_push.py) / [`dsppush_contract.py`](../../../tests/dsppush_contract.py) `DSP_PUSH`.
- **End-to-end over the wire (HR 152/153 → IR 126 bit 8):** [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_modbus_acfirst_window_tracks_rtc`.
- **Pure predicate:** [`test_acfirst.c`](../../../tests/test_acfirst.c).
- **Persistence (HR 152-157, slot 0 `+0x64..+0x6e`):** [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) / [`settings_persist_contract.py`](../../../tests/settings_persist_contract.py) — written, journaled, and read back across both images. Offsets pinned by the T03 probe (not in docs/23's original table).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 152 lo | ACFirstStartHour | u16 `0x20006410` raw | `0` | p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3 |
| HR 152 hi | ACFirstStartMinute | u16 `0x20006410` raw | `0` | p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3 |
| HR 153 lo | ACFirstEndHour | u16 `0x20006412` raw | `0` | p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3 |
| HR 153 hi | ACFirstEndMinute | u16 `0x20006412` raw | `0` | p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3 |
| HR 154 lo | ACFirstStartHour1 | u16 `0x20006414` raw | `0` | p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3 |
| HR 154 hi | ACFirstStartMinute1 | u16 `0x20006414` raw | `0` | p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3 |
| HR 155 lo | ACFirstEndHour1 | u16 `0x20006416` raw | `0` | p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3 |
| HR 155 hi | ACFirstEndMinute1 | u16 `0x20006416` raw | `0` | p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3 |
| HR 156 lo | ACFirstStartHour2 | u16 `0x20006418` raw | `0` | p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3 |
| HR 156 hi | ACFirstStartMinute2 | u16 `0x20006418` raw | `0` | p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3 |
| HR 157 lo | ACFirstEndHour2 | u16 `0x2000641a` raw | `0` | p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3 |
| HR 157 hi | ACFirstEndMinute2 | u16 `0x2000641a` raw | `0` | p.44 setting 15 `AC Input Load Timer`: grid supplies the load in start/end times 1-3 |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 152 lo | ACFirstStartHour | setting 15 (`P1 hhmm` start time: seeding the low byte `0x20006410` with 12 shows `1200`) |
| HR 152 hi | ACFirstStartMinute | setting 15 (`P1 hhmm` start time: seeding the high byte `0x20006411` with 34 shows `0034`) |
| HR 153 lo | ACFirstEndHour | setting 15, `P1 hhmm` end time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006412` (this register's low byte) is the hour |
| HR 153 hi | ACFirstEndMinute | setting 15, `P1 hhmm` end time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006413` (this register's high byte) is the minute |
| HR 154 lo | ACFirstStartHour1 | setting 15, `P2 hhmm` start time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006414` (this register's low byte) is the hour |
| HR 154 hi | ACFirstStartMinute1 | setting 15, `P2 hhmm` start time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006415` (this register's high byte) is the minute |
| HR 155 lo | ACFirstEndHour1 | setting 15, `P2 hhmm` end time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006416` (this register's low byte) is the hour |
| HR 155 hi | ACFirstEndMinute1 | setting 15, `P2 hhmm` end time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006417` (this register's high byte) is the minute |
| HR 156 lo | ACFirstStartHour2 | setting 15, `P3 hhmm` start time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006418` (this register's low byte) is the hour |
| HR 156 hi | ACFirstStartMinute2 | setting 15, `P3 hhmm` start time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x20006419` (this register's high byte) is the minute |
| HR 157 lo | ACFirstEndHour2 | setting 15, `P3 hhmm` end time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x2000641a` (this register's low byte) is the hour |
| HR 157 hi | ACFirstEndMinute2 | setting 15, `P3 hhmm` end time: with bytes `0x20006410`…`0x2000641b` seeded 1…12, the twelve views show P1 `0102`/`0304`, P2 `0506`/`0708`, P3 `0910`/`1112`, so byte `0x2000641b` (this register's high byte) is the minute |
