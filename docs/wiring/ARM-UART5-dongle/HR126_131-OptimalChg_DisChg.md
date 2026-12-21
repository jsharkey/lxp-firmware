# HR 126-131 — OptimalChg_DisChg (48-slot time table)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

A **48-slot × 2-bit** table packed across 6 registers: each half-hour of the day
(`00:00-00:30`, …, `23:30-00:00`) carries a mark **0 no action, 1 charging,
2 discharging** (default 0). The marks pack **8 per register, 2 bits each,
least-significant first** — `Time0` in bits 0-1, `Time1` in bits 2-3, … `Time7`
in bits 14-15 (per the Modbus PDF). Slot *k* covers minutes
`[30·k, 30·k+30)`.

| reg | slots | time span |
|---|---|---|
| HR 126 | Time0-7 | 00:00-04:00 |
| HR 127 | Time8-15 | 04:00-08:00 |
| HR 128 | Time16-23 | 08:00-12:00 |
| HR 129 | Time24-31 | 12:00-16:00 |
| HR 130 | Time32-39 | 16:00-20:00 |
| HR 131 | Time40-47 | 20:00-00:00 |

## Side-effects of writing

**A configuration time-table, stored in ARM RAM.** It is the classic register
that makes the **"126 trap"** concrete: **HR 126-131 is this config table**,
while **IR 126 is an unrelated status word** (generator energy / AC-First active
bit) — different space, different meaning ([`docs/25`](../../25-modbus-register-spaces.md)).

Writing it over the dongle stores the six words at a dedicated RAM block
(`0x2000D814`, next to the RTC calendar), and a `0x03` read serves them back from
there — `0x06`/`0x10` writes and `0x03` reads round-trip cleanly.

### Dormant in ceaa-07xx (proven only with AC charging disabled — see Provenance)

> **2026-12 provenance pass:** a static read of `sub_08034590` shows the table *is*
> unpacked and its "charging" marks evaluated against the RTC once `AC Chg Based On`
> (HR 120 bits 1-3) is non-zero; the dormancy evidence below may only cover the
> default disabled state. Treat this section as disputed until re-run.

Despite the spec describing a half-hour charge/discharge schedule, this factory
image **never evaluates the table against the clock.** The feature is nominally
gated by **`stSysEnable.HalfHourACChrStartEn` (HR 120 bit 0)**, but even with that
enabled the table is not consumed:

- **Static:** the only code that references the `0x2000D814` block is the config
  clear/init (`sub_080147ac`), the Modbus holding **getter** (`sub_0801d48c`, the
  `0x03` read path) and **setter** (`sub_0801f596`, the `0x06`/`0x10` write path).
  No function computes a slot index from the RTC and reads a mark.
- **Dynamic:** a `UC_HOOK_MEM_READ` over `0x2000D814-0x2000D81F` across a long
  run sees **zero** reads during normal operation; the hook fires only when a
  dongle `0x03` of HR 126-131 runs the getter (6 reads, from `sub_0801d48c`).
- **Not pushed to the DSP:** writing the table (all-zero vs all-charge) moves
  **no** byte of any of the 9 DSP config-push blocks; and the DSP never evaluates
  time windows anyway ([`docs/wiring/ARM-USART3-DSP/clock.md`](../../wiring/ARM-USART3-DSP/clock.md)).

So there is **no RTC-evaluated verdict and no DSP push** for this table on this
image — the one black-box observable is the **store/read-back round-trip**. Our
firmware therefore keeps a tested *pure* evaluator (`optchg_slot_mode()`) but
deliberately does **not** wire it into the loop, matching the factory's dormancy.
(See [`docs/31` Q5](../../31-factory-quirks.md).)

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 126 | OptimalChg_DisChg.Time0-Time7 | half-hour charge/discharge marks 00:00-04:00 (2 bits/slot) | enum ×8 | 1 | 0 | no | low | no | low (stored as u16 `0x20008a3c`, any word accepted; no LCD field) | no | low (Modbus PDF only: served from u16 `0x20007114` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | half-hour charge/discharge marks 04:00-08:00 (2 bits/slot) | enum ×8 | 1 | 0 | no | low | no | low (stored as u16 `0x20008a3e`, any word accepted; no LCD field) | no | low (Modbus PDF only: served from u16 `0x20007116` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | half-hour charge/discharge marks 08:00-12:00 (2 bits/slot) | enum ×8 | 1 | 0 | no | low | no | low (stored as u16 `0x20008a40`, any word accepted; no LCD field) | no | low (Modbus PDF only: served from u16 `0x20007118` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | half-hour charge/discharge marks 12:00-16:00 (2 bits/slot) | enum ×8 | 1 | 0 | no | low | no | low (stored as u16 `0x20008a42`, any word accepted; no LCD field) | no | low (Modbus PDF only: served from u16 `0x2000711a` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | half-hour charge/discharge marks 16:00-20:00 (2 bits/slot) | enum ×8 | 1 | 0 | no | low | no | low (stored as u16 `0x20008a44`, any word accepted; no LCD field) | no | low (Modbus PDF only: served from u16 `0x2000711c` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | half-hour charge/discharge marks 20:00-00:00 (2 bits/slot) | enum ×8 | 1 | 0 | no | low | no | low (stored as u16 `0x20008a46`, any word accepted; no LCD field) | no | low (Modbus PDF only: served from u16 `0x2000711e` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

Each slot field is a 2-bit sub-field (`Time<k>` at bits `2·(k mod 8)` … `+1` of HR `126 + k div 8`); publish as 48 enum sub-fields if needed.

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 126-131 OptimalChg_DisChg.Time0-Time47 | Modbus PDF p.21-22 | `OptimalChg_DisChg.Time0` … `OptimalChg_DisChg.Time47` | one 2-bit mark per half-hour of the day: 0 no action, 1 charge, 2 discharge |
|  | others | — | silent (no HMI/LCD field on any model; no manual or Lux entry; the Monitor Center's `Weekly Set` is a different scheduler, two periods per day per working mode) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 126 OptimalChg_DisChg.Time0-Time7 | Half-hour marks for 00:00-04:00, two bits per slot, least-significant slot first (0 none, 1 charge, 2 discharge, per the Modbus PDF). Stored and read back on all three models; whether any model acts on it is not settled (12000XP dormancy disputed, see above; 18kPV and 6000XP consumers not traced). | — (silent) |
| HR 127 OptimalChg_DisChg.Time8-Time15 | As HR 126, for 04:00-08:00. | — (silent) |
| HR 128 OptimalChg_DisChg.Time16-Time23 | As HR 126, for 08:00-12:00. | — (silent) |
| HR 129 OptimalChg_DisChg.Time24-Time31 | As HR 126, for 12:00-16:00. | — (silent) |
| HR 130 OptimalChg_DisChg.Time32-Time39 | As HR 126, for 16:00-20:00. | — (silent) |
| HR 131 OptimalChg_DisChg.Time40-Time47 | As HR 126, for 20:00-00:00. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| OptimalChg_DisChg.Time0-47 (HR 126-131) | name | `OptimalChg_DisChg.Time<k>`, one mark per half hour (Modbus PDF p.21-22) | no HMI field (no Settings code touches `0x2000d814-81f`) | not mentioned (no half-hour schedule in 12000XP manual §14 or §16) | low |
|  | values | 2-bit: 0 no action, 1 charging, 2 discharging; default 0 | — (static: evaluator `sub_08034590` acts on value 1 only, as an extra AC-charge window) | — | low (Modbus PDF; mark 1 firmware-consistent, mark 2 unused) |
|  | packing | Time0 bits 0-1 … Time7 bits 14-15 per register | — (static: evaluator unpacks `(w >> 2k) & 3`, slot = minute-of-day / 30 — same LSB-first layout) | — | medium (Modbus PDF + firmware static trace agree; no rating signal) |
|  | storage | — | served raw from `0x2000d814 + 2·(reg-126)`; dongle write/read round-trips (black-box test, both images) | — | medium (store/read-back only) |

### Trace evidence

- **Modbus end:** `sub_0801d48c` HR 126…131 → `0x2000d814…0x2000d81e` (u16, raw; probe `0x1234 → 0x1234`); setter `sub_0801f596` writes the same block.
- **Consumer found statically (contradicts the "dormant" section above — unresolved):** the AC-charge evaluator `sub_08034590` (the same function `timewindow_contract.py` profiles for HR 68-73) reads the table. After its entry gate — **HR 120 bits 1-3 (`AC Chg Based On`) ≠ 0**, *not* bit 0 `HalfHourACChrStartEn` — it (a) compares each of the six words with a shadow copy at `0x2000d820` and, on change, unpacks the 2-bit marks LSB-first (`(w >> 2k) & 3`) into a 48-byte array at `0x2000d59c` (`+0x00/08/10/18/20/28` per register); (b) computes `slot = (60·hour + minute) / 30` from the RTC bytes `0x2000d850+2/+1`; (c) if `array[slot] == 1` (charging) sets **bit 4 of `0x2000dbb7`**, else clears it; (d) any set bit of `0x2000dbb7` (bits 0-2 are the three HR 68-73 windows) sets bit 23 of `0x2000d890`. Mark `2` (discharging) is never tested. The earlier dynamic read-hook was presumably run with the default `AC Chg Based On = Disable` (HR 120 = `0x90`), where the function returns before step (a) — which would explain zero reads. **Not dynamically re-verified in this pass** (hand-off: rerun the read-hook / a timewindow profile with HR 120 bits 1-3 ≠ 0 and a mark-1 slot at the RTC time).
- No HMI end exists, so nothing can be rendered.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 126 132 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 126-131 are six u16s at `0x20008a3c`-`0x20008a47`, served and writable (any word), with factory default 0. No LCD variable carries them. The LCD's time-of-use pages use the HR 64-89 windows instead, so the half-hour slot meaning isn't confirmed here. The 18kPV manual's only schedule-like feature outside the LCD windows is the Monitor Center's time-of-use / weather-optimisation charge plan (18kPV manual p.52-53). It doesn't name a register or a half-hour grid, so it can't be tied to these words. No `51xx` settings VP reads `0x20008a3c`-`0x20008a47`. They stay **low**.

### Terminology / discrepancies

- The "126 trap": HR 126-131 (this table) vs IR 126 (status word) — different spaces.
- The Modbus PDF names the gate `stSysEnable.HalfHourACChrStartEn` (HR 120 bit 0); the static trace shows the evaluator gated by `ACChargeType` (bits 1-3) instead and never testing bit 0. **Conflict** with the earlier dynamic "dormant" result — open.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Slot lookup (HR 126-131 → current half-hour mark):** host unit test
  [`test_optchg.c`](../../../tests/test_optchg.c) against the pure evaluator
  `optchg_slot_mode()` ([`include/inv/optchg.h`](../../../include/inv/optchg.h),
  [`src/sched/optchg.c`](../../../src/sched/optchg.c)) — slot indexing, the
  8-slots-per-register / 2-bits-per-slot LSB-first packing, all three marks, the
  register boundaries, the midnight edges, and reads past the end of the table.
  Toolchain-free and deterministic, the same tier as `test_acfirst.c`.

- **Store/read-back over the dongle (HR 126-131):** common black-box test
  [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_modbus_optchg_table_roundtrip`
  writes a distinct 2-bit pattern into each of the six table registers and reads
  all six back — the same code against both images (factory + ours). This is the
  **only** black-box observable the table has on ceaa-07xx (see the dormancy
  finding above): there is no RTC-evaluated verdict and no DSP push to assert, so
  no `optchg` profile is added to [`timewindow_contract.py`](../../../tests/timewindow_contract.py).
  If a later image is found to evaluate the table, that is where its oracle goes.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 126 | OptimalChg_DisChg.Time0-Time7 | u16 `0x20007114` raw | `0` | silent |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | u16 `0x20007116` raw | `0` | silent |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | u16 `0x20007118` raw | `0` | silent |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | u16 `0x2000711a` raw | `0` | silent |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | u16 `0x2000711c` raw | `0` | silent |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | u16 `0x2000711e` raw | `0` | silent |
