# IR 400-519, 600-899, 1000-1119: fault and warning history, and an unidentified table

> **Dongle Modbus**, input registers (func `0x04`, read-only). **Undocumented**: none of these is in
> the EG4 18kPV-12LV Modbus PDF or in `modbus_map.h`. See the [index](registers.md). Found in the
> 6000XP `ccaa-xx12xx` pass (2026-12, [docs/57](../../57-6000xp-modbus-surface.md#modbus-surface-black-box-emulated-2026-12))
> and confirmed on the 12000XP `ceaa-07xx`.

## Where the data comes from

The function-`0x04` read handler checks these ranges **before** it calls the per-register getter
(6000XP `0x08036248`-`0x080363ea`; 12000XP `0x0801f16a`-`0x0801f2b0`). The getter-only sweep in
`tools/reg_ram_trace.py` therefore never saw them, and listed them as unserved:

| range | source (6000XP / 12000XP) | layout |
|---|---|---|
| IR 154-169 | struct `0x200068ac` / `0x2000cd5c`, +0x44..+0x63 | see [IR 153-235](IR153_235-beyond-spec.md) |
| **IR 400-519** | `0x200066ac` / `0x2000cb5c` | **fault history**, 20 entries × 6 registers |
| IR 600-899 | `0x20005804` / `0x2000b910` | 300 words (3 blocks of 100), cleared at boot; no writer found |
| **IR 1000-1119** | `0x200067ac` / `0x2000cc5c` | **warning history**, 20 entries × 6 registers |
| IR 5000-5126 | `sub_0803a288` / per-pack path | [per-pack bank](IR5000_5126-perpack.md) |

**Proven by emulation on both images:** each table's RAM was seeded with a pattern and read back through
Modbus (`tests/arm_sim_modbus.py` `ModbusDsp`). Every range maps one register to one word, in order.

### The history writer (6000XP `0x080134a8` / `0x08013580`; 12000XP `0x0801a4ac` / `0x0801a584`)

> Correction (2026-12): the 12000XP addresses listed here before, `0x0801a538` / `0x0801a610`, are the
> entry-store sequences inside these two functions, not their entry points.

The caller (`0x08013908`) passes the fault word (IR 60/61, `0x20006bcc`) to the first writer and the
warning word (IR 62/63, `0x20006bd0`) to the second. For each bit that is set now but wasn't set in the
copy from the last call:

1. the 19 older entries shift down by one (oldest dropped);
2. entry 0 gets the RTC's six bytes (`0x20007168`) and the bit number.

The writer runs only while bit 7 of `0x200071a8` is set. Emulated on the 6000XP: with the RTC at
HR 12-14 = `0x5566 / 0x3344 / 0x1122`, firing bit 5 then bit 9 gives entry 0 =
`5566 3344 1122 0009 0000 0000` and entry 1 the same with `0005`.

Two more readers of the tables, from static reading only:
- The LCD can page through the fault history: renderer branch `0x0800e85a`, selector `0x5e`, entries 1-20.
- The firmware keeps a checksum over the first 250 bytes of each table (`0x0801c410`, stored at +0xfa).
  It is part of the save record described under
  [Saving](#saving-to-non-volatile-memory-6000xp-static-reading--emulation).

## How events start, end and get logged (injected events, 2026-12)

**Method.** `tools/hist_inject.py 6000xp|12000xp` boots the factory image, waits until the history is
armed, then writes synthetic bits into the source words that the fault/warning builder combines each
task-loop pass (6000XP `0x08013674`, 12000XP `0x0801a678`). After each change it lets the builder run
3 passes and reads IR 60-63, HR 12-14 and both history tables over the emulated dongle UART.
**All checks pass on both images** (22 on the 6000XP, 21 on the 12000XP, which has no second fault
source). Everything below holds for both models unless a difference is named.

**The live words (IR 60-63) are not latched.** They are rebuilt from their sources every pass:

| | 6000XP | 12000XP |
|---|---|---|
| IR 60/61 from the DSP record | `0x20006e0c`+0x30, bits 0 and 17 masked out | `0x2000ce5c`+0xd0, bits 0 and 17 masked out |
| IR 60/61, second source | `0x20006a78`+0xb0 | none |
| IR 60/61, ARM-own | `0x20007108`+0, bits 0, 17, 25 | `0x2000d808`+0, bits 0, 17 |
| IR 60/61, computed bits | — | bit 16 from DSP +0xb8 bits 22-23 or +0xd0 bit 16; extra bits from DSP +0xb4 while the state byte is 6; bit 9 from `0x2000d6f0`+0x16 |
| IR 62/63 from the DSP record | +0x34, bits 9+ | +0xd4, bits 10+ |
| IR 62/63, second source | `0x20006a78`+0xb4, bits 10+ | none |
| IR 62/63, ARM-own | +4, bits 0-9 | +4, bits 0-9 |

Checked on both: DSP warning bit 8 (6000XP) / bit 9 (12000XP) is masked; ARM-own fault bit 25 (6000XP)
/ bit 17 (12000XP) reaches IR 60/61 and is logged. The rest of the table is static reading.
- A bit shows up on the first pass its source is set, and goes away on the first pass it is clear.
  Nothing holds a fault or warning after its cause ends. The ARM-own words are themselves recomputed
  each pass (for example warning bit 6, RSD active, is set at `0x08013e32`).

**The history is a fixed-depth, newest-first list, not a ring buffer.**

- There is no head index. Each new event moves entries 0-18 down to 1-19, the old entry 19 is
  dropped, and the new event goes into entry 0. So IR 400-405 (and IR 1000-1005) is always the most
  recent event, and the list is in time order.
- Depth is 20 per table. 22 events after a part-filled log left exactly 20, the last one first.
- An empty entry is all zeros. On a fresh unit, count the entries with a non-zero word.

**When an entry is written.**

- Only on a **rising edge**: a bit set now that was clear on the previous pass. A bit that stays set
  logs once. Clearing it logs nothing: entries record when an event **started**, never when it ended.
- Setting the same bit again after it cleared logs a new entry.
- Several bits rising in the same pass give one entry each, written lowest bit first. The highest bit
  therefore ends up in entry 0 (5+9+12 together → entries 12, 9, 5).
- **Fault bit 31** appears in IR 61 but is never logged: the writer's bit loop stops at 30. The warning
  writer has the same 0-30 loop.
- Nothing is logged until bit 7 of `0x200071a8` is set. In emulation that took 45 builder passes after
  boot (`sub_080102fc`, called every 25 task-loop passes, sets it on its second call). Events present
  at that moment are logged then, so warning bit 6 (RSD active, set at boot) is in the log from the start.
- The last-seen copies (`0x2000724c` / `0x20007250`) are zeroed when the task starts, so every bit
  that is already set when the history arms is logged once after each boot.

**What an entry holds.**

| word | content |
|---|---|
| +0 | HR 12 at the event: low byte year − 2000, high byte month |
| +1 | HR 13: low day, high hour |
| +2 | HR 14: low minute, high second |
| +3 | bit number of IR 60/61 (fault table) or IR 62/63 (warning table) |
| +4, +5 | 0 |

The time is the RTC copy at `0x20007168`, taken in the pass that saw the edge. Emulated: an event at
2026-12-20 12:30:17 gave `0c1a 0c14 111e 0005 0000 0000`, the same three words HR 12-14 returned.

### Saving to non-volatile memory (6000XP static reading + emulation)

Each new entry also schedules a save:

- After logging, the fault writer sets bit 2 and the warning writer bit 3 of a pending-save byte
  (6000XP `0x20007499`; 12000XP `0x2000db4f`).
- **Emulated on both:** the next task-loop pass clears that bit (6000XP `0x0803356c`, 12000XP
  `0x0801d0ea`), so the save runs about one pass after the event.
- **6000XP, static reading:** the saver (`0x08033538`) walks bits 0-7 and calls the block writer
  `0x080332ba`, which calls `0x0801c394(block)`. Block 2 is the fault table, block 3 the warning table.
  It writes a 256-byte record: the table, the checksum at +0xfa and the marker `0xA5A5A5A5` at +0xfc.
  The record goes to the block's 8 KB area of a separate store, block 2 at `0x4000`-`0x5fff` and block 3
  at `0x6000`-`0x7fff` (table at `0x08028dcc`). A per-block write pointer (`0x20007084` / `0x20007088`)
  suggests successive records go to successive slots. The writer then appears to read the record back
  to check it; on failure the saver tries again on later passes and gives up after the 4th.
- So the history very probably survives a power cycle. The boot path that reads it back hasn't been
  traced, and the emulator doesn't model the store, so a restart has not been demonstrated.
- The 12000XP's saver was not read; only the set-and-clear of its pending bit was seen.

**Not established.**

- IR 0 stayed `0x00` throughout. The injected bits alone don't move the state machine, so this run
  says nothing about how IR 0 reacts to a real fault.
- Restoring at boot (see [Saving](#saving-to-non-volatile-memory-6000xp-static-reading--emulation)), and whether any command clears the history.
- After the 22-event loop the fault word read bit 0 set; source A bit 0 is masked, so it came from
  another source. Not traced.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (12000XP); FAAB-1Bxx (18kPV, see [18kPV](#18kpv)); ccaa-xx12xx (6000XP, see [6000XP](#6000xp)).

### Summary (for downstream register maps)

Entry `k` = 0 (newest) … 19 (oldest).

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 400+6k | FaultHist time word 1 | fault event time, as HR 12 (year / month bytes) | — | 1 | 0 | no | medium (firmware trace: table serve and writer emulated with injected events, `tools/hist_inject.py`; 0 on the real-unit capture, which polls only IR 0-380 and 5000+) | no | n/a (not served: IR 400-499 read 0, and a read ending past IR 500 gets exception 3; the 18kPV keeps its history for the LCD only) | no | medium (firmware trace + writer emulated with injected events, `tools/hist_inject.py`; LCD history page not traced; no manual or Modbus PDF entry) | firmware trace | no | no | no |
| IR 401+6k | FaultHist time word 2 | fault event time, as HR 13 (day / hour bytes) | — | 1 | 0 | no | medium (as IR 400) | no | n/a (not served: IR 400-499 read 0, and a read ending past IR 500 gets exception 3; the 18kPV keeps its history for the LCD only) | no | medium (as IR 400) | firmware trace | no | no | no |
| IR 402+6k | FaultHist time word 3 | fault event time, as HR 14 (minute / second bytes) | — | 1 | 0 | no | medium (as IR 400) | no | n/a (not served: IR 400-499 read 0, and a read ending past IR 500 gets exception 3; the 18kPV keeps its history for the LCD only) | no | medium (as IR 400) | firmware trace | no | no | no |
| IR 403+6k | FaultHist code | fault bit number (bit of IR 60/61) | — | 1 | 0 | no | medium (as IR 400) | no | n/a (not served: IR 400-499 read 0, and a read ending past IR 500 gets exception 3; the 18kPV keeps its history for the LCD only) | no | medium (as IR 400) | firmware trace | no | no | no |
| IR 404+6k, 405+6k | FaultHist spare | written 0 | — | 1 | 0 | no | medium (as IR 400) | no | n/a (not served: IR 400-499 read 0, and a read ending past IR 500 gets exception 3; the 18kPV keeps its history for the LCD only) | no | medium (as IR 400) | firmware trace | no | no | no |
| IR 600-899 | (unidentified table) | 300 words, cleared at boot | — | — | — | no | low (served; no writer found; reads 0 in emulation) | no | n/a (not served: exception 3) | no | low (as the 12000XP) | firmware trace | no | no | no |
| IR 1000+6k | WarnHist time word 1 | warning event time, as HR 12 | — | 1 | 0 | no | medium (as IR 400) | no | n/a (not served: exception 3; the 18kPV keeps its history for the LCD only) | no | medium (as IR 400) | firmware trace | no | no | no |
| IR 1001+6k | WarnHist time word 2 | warning event time, as HR 13 | — | 1 | 0 | no | medium (as IR 400) | no | n/a (not served: exception 3; the 18kPV keeps its history for the LCD only) | no | medium (as IR 400) | firmware trace | no | no | no |
| IR 1002+6k | WarnHist time word 3 | warning event time, as HR 14 | — | 1 | 0 | no | medium (as IR 400) | no | n/a (not served: exception 3; the 18kPV keeps its history for the LCD only) | no | medium (as IR 400) | firmware trace | no | no | no |
| IR 1003+6k | WarnHist code | warning bit number (bit of IR 62/63) | — | 1 | 0 | no | medium (as IR 400) | no | n/a (not served: exception 3; the 18kPV keeps its history for the LCD only) | no | medium (as IR 400) | firmware trace | no | no | no |
| IR 1004+6k, 1005+6k | WarnHist spare | written 0 | — | 1 | 0 | no | medium (as IR 400) | no | n/a (not served: exception 3; the 18kPV keeps its history for the LCD only) | no | medium (as IR 400) | firmware trace | no | no | no |

### Trace evidence

- **Serve, both images:** each table was seeded with `tag<<12 | index` and read back.
  - IR 400-519 returned `0x2000`-`0x2077`; IR 1000-1119 returned `0x3000`-`0x3077`.
  - IR 600-899 returned `0x4000`-`0x412b`.
  - IR 154-169 returned words 0x22-0x31 of the struct.
  - IR 520 and IR 900+ are outside the tables.
- **Writer, both images:** emulated end to end with injected events
  ([How events start, end and get logged](#how-events-start-end-and-get-logged-injected-events-2026-12)).

### 6000XP

The table bases, writer and caller are in [Where the data comes from](#where-the-data-comes-from).
The history needs bit 7 of `0x200071a8`, which no input register serves. On a cold emulated boot every
history register reads 0.

### 18kPV

> Image `FAAB-1Bxx_20240528_App`. Checks: `python3 tools/hist_inject.py 18kpv` (16 checks, all pass).

**None of these ranges is served.** The 18kPV's func-04 handler (`sub_0801c5a8`) has none of the
ARM images' pre-dispatch ranges. It accepts a read only if it ends at or below IR 500, or lies within
IR 5000-5126, with a count of 1-127; anything else gets **exception 3**.
- IR 400-499 read 0: the serializer never writes that part of the buffer.
- IR 500-519, 600-899 and 1000-1119 get exception 3.
- (IR 186-245 aren't always 0 either: they echo HR 186-245, see [IR 153-235](IR153_235-beyond-spec.md#18kpv).)

**The 18kPV keeps its own history, for the LCD only.** The fault and alarm record pages show the last
20 events from a different table (`0x200086ec`; layout in
[IR 60-63](IR060_063-FaultCode_WarningCode.md#18kpv)). Driving its writer with injected words shows how it
differs from the 6000XP and 12000XP:

| | 6000XP / 12000XP (IR 400-519, 1000-1119) | 18kPV (LCD record pages only) |
|---|---|---|
| on Modbus | yes | no |
| depth, order | 20, newest first, shifted | same |
| entry | 6 words: time as HR 12-14, bit number, 0, 0 | 10 bytes: bit number, active flag, year…second, a context word |
| when a bit rises | new entry | new entry |
| when a bit falls | nothing | clears the active flag of matching records 0-18 |
| bit 31 | never logged | logged |
| bits rising together | lowest first (highest ends newest) | same |
| event counter | none | u16 at +0xC8, counts every record, stops at 0xFFFF |
| save | pending bit per table, saved next pass | config-dirty bit 10 (`0x20009a1c`) |

**Quirk: the active flag stays with the slot, not the event.** The shift copies each record's code,
time and context but not byte +1. So when a new event arrives, the older records keep the active
flags their slots already had. With bit 5 on and then bit 9 rising, record 1 (bit 5) shows inactive
although bit 5 is still set. Only record 0's flag is reliable.

**Not established:** the writer skips everything while `0x20009aef` = 0 and `0x20009aee` = 1;
what sets those bytes wasn't traced.

### Terminology / discrepancies

- The time words copy the RTC bytes in the same order HR 12-14 serve them; how a reader splits them
  into year, month, day and so on follows [HR 12-14](HR012_014-Time.md).
- The code is the **bit number** of the fault or warning word, the same number the 6000XP LCD shows
  as its 2-digit code ([docs/12](../../12-6000xp.md)).

## Test coverage

`tools/hist_inject.py 6000xp|12000xp` checks the writer's behaviour on each image (needs the private images; not
part of `make test`). To reproduce the serve mapping, seed the tables and read them through `ModbusDsp`; the steps are in
[docs/57](../../57-6000xp-modbus-surface.md#modbus-surface-black-box-emulated-2026-12).
