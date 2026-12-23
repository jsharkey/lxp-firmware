# HR 126-131 — OptimalChg_DisChg (48-slot time table)

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 126 | OptimalChg_DisChg.Time0-Time7 | Half-hour marks, 00:00-04:00 | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. **12000XP:** Whether anything acts on it is disputed. **18kPV:** What uses it isn't traced. **6000XP:** What uses it isn't traced. **XR 60:** Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | Half-hour marks, 04:00-08:00 | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. **12000XP:** Whether anything acts on it is disputed. **18kPV:** What uses it isn't traced. **6000XP:** What uses it isn't traced. **XR 60:** Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | Half-hour marks, 08:00-12:00 | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. **12000XP:** Whether anything acts on it is disputed. **18kPV:** What uses it isn't traced. **6000XP:** What uses it isn't traced. **XR 60:** Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | Half-hour marks, 12:00-16:00 | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. **12000XP:** Whether anything acts on it is disputed. **18kPV:** What uses it isn't traced. **6000XP:** What uses it isn't traced. **XR 60:** Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | Half-hour marks, 16:00-20:00 | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. **12000XP:** Whether anything acts on it is disputed. **18kPV:** What uses it isn't traced. **6000XP:** What uses it isn't traced. **XR 60:** Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | Half-hour marks, 20:00-00:00 | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. **12000XP:** Whether anything acts on it is disputed. **18kPV:** What uses it isn't traced. **6000XP:** What uses it isn't traced. **XR 60:** Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- **48 slots of 2 bits:** each half-hour of the day has a mark, **0 no action, 1 charging, 2 discharging** (default 0), per the
  Modbus PDF. Slot *k* covers minutes `[30·k, 30·k+30)`.
- **Packing:** 8 slots per register, least-significant first. `Time<k>` is bits `2·(k mod 8)` and `+1` of HR `126 + k div 8`,
  so `Time0` is bits 0-1 of HR 126 and `Time7` bits 14-15. Publish 48 enum sub-fields if you need the slots.
- **All four models store it and read it back.** The XR 60 acts on mark 1 only: AC charge in that half hour. Whether the others act
  on it isn't settled ([12000XP](#conflicts); the 18kPV and 6000XP consumers aren't traced).
- **The "126 trap":** HR 126 is this table, while **IR 126 is an unrelated status word** (generator energy / AC-First active
  bit) in the other register space ([`docs/25`](../../25-modbus-register-spaces.md)).

| reg | slots | time span |
|---|---|---|
| HR 126 | Time0-7 | 00:00-04:00 |
| HR 127 | Time8-15 | 04:00-08:00 |
| HR 128 | Time16-23 | 08:00-12:00 |
| HR 129 | Time24-31 | 12:00-16:00 |
| HR 130 | Time32-39 | 16:00-20:00 |
| HR 131 | Time40-47 | 20:00-00:00 |

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 126 | OptimalChg_DisChg.Time0-Time7 | enum | 1 | 0 | no | low | (0) |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | enum | 1 | 0 | no | low | (0) |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | enum | 1 | 0 | no | low | (0) |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | enum | 1 | 0 | no | low | (0) |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | enum | 1 | 0 | no | low | (0) |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | enum | 1 | 0 | no | low | (0) |

### Writes and side-effects

- **Served from:** six u16 in ARM RAM, `0x2000d814 + 2·(reg-126)`, next to the RTC calendar, raw.
- **Shown as:** nothing. No Settings code touches `0x2000d814`-`0x2000d81f`.
- **Writes:** `0x06`/`0x10` writes and `0x03` reads round-trip.
- **DSP push:** none. All-zero vs all-charge moves no byte of the 9 DSP config-push blocks, and the DSP never evaluates
  time windows ([clock.md](../../wiring/ARM-USART3-DSP/clock.md)).
- **Effect:** disputed. A static read finds mark 1 acting as an extra AC-charge window once `AC Chg Based On` (HR 120 bits
  1-3) is non-zero; a dynamic run saw no read of the table ([Conflicts](#conflicts)).

### Why these ratings

| field | basis |
|---|---|
| HR 126-131 | **low:** the name and the marks come from the Modbus PDF only (p.21-22). There is no HMI field, and the 12000XP manual has no half-hour schedule (§14, §16). Mark 1 fits the static firmware trace; mark 2 is unused there. **Packing medium:** Modbus PDF + the static trace agree. **Storage medium:** store and read-back only, black-box on both images |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 126 132 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 126 | OptimalChg_DisChg.Time0-Time7 | enum | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | enum | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | enum | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | enum | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | enum | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | enum | 1 | 0 | no | low | Modbus 0-65535 (0) |

- **Served from:** six u16 at `0x20008a3c`-`0x20008a47`, in register order.
- **Shown as:** nothing. No `51xx` settings VP reads them; the LCD's time-of-use pages use the HR 64-89 windows instead.
- **Writes:** any word.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 126-131 | **low:** Modbus PDF only. The half-hour slot meaning isn't confirmed here. The 18kPV manual's only schedule-like feature outside the LCD windows is the Monitor Center's time-of-use / weather-optimisation charge plan (p.52-53), which names no register or half-hour grid, so it can't be tied to these words |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 126 | OptimalChg_DisChg.Time0-Time7 | enum | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | enum | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | enum | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | enum | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | enum | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | enum | 1 | 0 | no | low | Modbus 0-65535 (0) |

- **Served from:** six u16 at `0x20007114`-`0x2000711f`, in register order, raw. Code default 0.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`); the 6000XP manual is silent.
- **Writes** (`tools/write6k.py`): any word.

**Why these ratings, low:** Modbus PDF only.

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 126 | OptimalChg_DisChg.Time0-Time7 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 126 | `0x2000d6c0` u16 |
| HR 127 | `0x2000d6c2` u16 |
| HR 128 | `0x2000d6c4` u16 |
| HR 129 | `0x2000d6c6` u16 |
| HR 130 | `0x2000d6c8` u16 |
| HR 131 | `0x2000d6ca` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 126 to HR 131 | **medium:** black-box on the ARM (`tools/xr60_trace.py armonly`): in all 48 slots, mark 1 asks for AC charge in its own half hour and no other. It needs HR 21 bit 7, and HR 120 bits 1-3 = 1 turns it off. **Marks 2 and 3 do nothing**, so the PDF's 2 = discharge does not hold here |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 126 | OptimalChg_DisChg.Time0-Time7 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 126-131 OptimalChg_DisChg.Time0-Time47 | Modbus PDF p.21-22 | `OptimalChg_DisChg.Time0` … `OptimalChg_DisChg.Time47` | one 2-bit mark per half-hour of the day: 0 no action, 1 charge, 2 discharge |
|  | others | — | silent (no HMI/LCD field on any model; no manual or Lux entry; the Monitor Center's `Weekly Set` is a different scheduler, two periods per day per working mode) |

The Monitor Center is silent on HR 126-131.

### Dormancy evidence (12000XP)

The case that this image never evaluates the table against the clock. It may only cover the default state, with AC charging
disabled ([Conflicts](#conflicts)).

- **Static:** the code found to reference the `0x2000d814` block is the config clear/init (`sub_080147ac`), the Modbus holding
  getter (`sub_0801d48c`, the `0x03` read path) and setter (`sub_0801f596`, the `0x06`/`0x10` write path). That search
  missed the evaluator described in the next section.
- **Dynamic:** a `UC_HOOK_MEM_READ` over `0x2000D814-0x2000D81F` across a long run sees **zero** reads in normal operation. The
  hook fires only when a dongle `0x03` of HR 126-131 runs the getter (6 reads, from `sub_0801d48c`).
- **Gate:** the table was reported unused even with `stSysEnable.HalfHourACChrStartEn` (HR 120 bit 0) enabled.
- **Our firmware** keeps a tested pure evaluator (`optchg_slot_mode()`) but deliberately doesn't wire it into the loop, to match
  the dormancy ([`docs/31` Q5](../../31-factory-quirks.md)). The one black-box observable is the store/read-back round-trip.

### Trace evidence (12000XP)

- **Modbus end:** `sub_0801d48c` HR 126…131 → `0x2000d814…0x2000d81e` (u16, raw; probe `0x1234 → 0x1234`); setter `sub_0801f596` writes the same block.
- **Consumer, static only:** the AC-charge evaluator `sub_08034590` (the function `timewindow_contract.py` profiles for HR 68-73)
  reads the table. Its entry gate is **HR 120 bits 1-3 (`AC Chg Based On`) ≠ 0**; it never tests bit 0
  `HalfHourACChrStartEn`. Then it:
  1. compares each of the six words with a shadow copy at `0x2000d820` and, on change, unpacks the 2-bit marks LSB-first
     (`(w >> 2k) & 3`) into a 48-byte array at `0x2000d59c` (`+0x00/08/10/18/20/28` per register);
  2. computes `slot = (60·hour + minute) / 30` from the RTC bytes `0x2000d850+2/+1`;
  3. sets **bit 4 of `0x2000dbb7`** if `array[slot] == 1` (charging), else clears it;
  4. sets bit 23 of `0x2000d890` if any bit of `0x2000dbb7` is set (bits 0-2 are the three HR 68-73 windows).

  Mark `2` (discharging) is never tested.
- No HMI end exists, so nothing can be rendered.

### Conflicts

- **Does the 12000XP act on the table?** The static trace says yes, for mark 1, once HR 120 bits 1-3 are non-zero. The dynamic
  read-hook saw no reads. It was presumably run with the default `AC Chg Based On = Disable` (HR 120 = `0x90`), where the
  function returns before it reads the table, which would explain that. **Not re-verified dynamically.** To settle it, rerun
  the read-hook or a timewindow profile with HR 120 bits 1-3 ≠ 0 and a mark-1 slot at the RTC time.
- **Gate:** the Modbus PDF names `stSysEnable.HalfHourACChrStartEn` (HR 120 bit 0). The static trace shows `ACChargeType` (bits
  1-3) instead.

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

## History

- 2026-12: this file used to call the table dormant on the 12000XP outright. A static read of `sub_08034590` found a consumer, so
  the question is open again.
- 2026-12: the GridBOSS section was added.
