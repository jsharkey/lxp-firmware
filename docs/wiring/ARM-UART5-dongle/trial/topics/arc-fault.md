# PV arc-fault detector (AFCI)

> **TRIAL** ([README](../README.md)): how one topic file would read. [`IR140_152-AFCI.md`](../../IR140_152-AFCI.md) stays authoritative. The text below is
> copied from it; only the order, the headings and the links to other files are new.

| what | 12000XP, 6000XP | 18kPV | XR 60 |
|---|---|---|---|
| channel currents, arc levels, alarm flags | IR 140-152 | not found; IR 140-145 hold other things | not found; IR 140-146, 148 and 151 hold other things |

Units, scales and ratings: [by field](../generated/by-field.md), [by register](../generated/by-register.md). The settings (HR 179 bits 2 and 12,
HR 180, HR 602) aren't in the trial.

## Behavior

- **On the 12000XP and 6000XP everything reads 0** with PV Arc off (HR 179 bit 12) or no AFCI board.
- **Arc levels (IR 145-152) have no unit.** They are the AFCI board's own raw figures, in the same units as HR 180.
- **IR 144 bits 0-3 are latched alarms, and warning only.** They compare IR 145-148 with HR 180. Bits 8-15 are reserved in the
  Modbus PDF.
- **By default only CH2 and CH4 can raise an alarm** on the 12000XP and 6000XP (mask in the unpublished HR 602).

## Where the data comes from

**An external AFCI board polled by the ARM over UART4** (`0x40004c00`, the "open"
RS-485 link in [`ARM-UART4-open`](../../../ARM-UART4-open.md)). This identifies one
UART4 peer: when the config bit `0x2000c869` bit 0 is set (the low bit of the
unpublished HR 1, default `11` → set; the factory's hidden Settings › Debug tab labels
this bit `Measurement`, `Meter` = 0 / `CT` = 1, see
[provenance.md](../../provenance.md#settings-mode-re-crawl-which-fields-no-page-draws-2026-12))
**and PV Arc is on** (HR 179 bit 12), the
UART4 task `sub_0803dd04` runs as a **Modbus RTU master**. Every third task tick
the builder `sub_0803d96c` sends a standard RTU read, `01 03 <start> 0004 <CRC>`,
and the parser stores the 4-word reply:

| poll (`0x2000db61` state) | board registers | RAM written | served as |
|---|---|---|---|
| 0 → 5 | 0-3 | `0x2000d6d0..d6d7` | IR 140-143 currents |
| 5 → 12 | 5-8 | `0x2000d6da..d6e1` | IR 145-148 real-time arc |
| 12 → 0 | 12-15 | `0x2000d6e8..d6ef` | IR 149-152 max arc |

Each response word is big-endian on the wire (standard Modbus RTU, `01 03 08 …`).
The UART4 frame parser `sub_0803da78` stores it in host order, and the IR getter
serves it **raw**. **Proven black-box**: a fake board on UART4
([`tests/arm_sim_uart4.py`](../../../../../tests/arm_sim_uart4.py)) answers the factory's
own polls, and the values come back unchanged over Modbus ([Test coverage](#test-coverage)).

**Nothing on screen shows the values.** No Data-menu row shows any IR 140-152 value, and no Settings page reads HR 180 (watched RAM
reads over a full Settings crawl). The HMI shows only the [warnings](#warnings).

## How IR 144 works

- **Computed on the ARM, not read from the board.** After each real-time-arc poll, `sub_0803d90c` sets bit *n* when
  `(s16) AFCI_ArcCH(n+1) > (s16) HR 180` (**strictly greater, signed**).
- **Masked by the channel-enable byte `0x2000c88e`**, then **ORed** into the latch byte `0x2000db62`, unless `0x2000c876` bit 0 is
  set. (The getters of HR 17 and the unpublished HR 607 also read that byte; which of their bits is bit 0 was not traced.)
- **The mask is the unpublished HR 602:** default `10` = `0b1010`. A write accepts 1-15 and refuses 0 and 16, and the boot
  sanitizer resets 0 or ≥16 to 10. **So on a default unit only CH2 and CH4 can latch**, although the Modbus PDF implies all four
  can. An arc on CH1 or CH3 above the threshold is ignored ([`docs/31` Q20](../../../../31-factory-quirks.md)). Measured: arcs
  `151, 150, 151, 151` against 150 give IR 144 = `0x08` (CH1/CH3 masked, CH2 not over).
- **The latch clears only** on `AFCIAlarmClr` (HR 179 bit 2, `sub_0801ad9a`), when the AFCI function goes off, or at boot. **It
  doesn't clear on link loss.**
- **Bits 4-7 (self-test results) can never be set on this image.** Every writer of `0x2000db62` stores 0, or ORs in `bits & mask`
  with both values ≤ 15.

## AFCI off, link loss and clearing

| event | effect |
|---|---|
| PV Arc off (HR 179 bit 12 = 0) | no polls. The first off-tick zeroes the 32-byte block `0x2000d6d0` (IR 140-143, 145-152), the latch (IR 144) and W001/W002/W003 |
| board stops answering for 20 ticks, three times running | sets **W001** (`0x2000d80c` bit 1) and zeroes the block, but leaves the latch and W002. A good frame clears W001 |
| `AFCIAlarmClr` (HR 179 bit 2) | clears the latch and with it W002 (IR 62 bit 2); the bit self-clears and reads back 0. An arc still above the threshold re-latches on the next arc poll if PV Arc is still on (the HMI clear path) |
| any HR 179 write over Modbus (`ceaa-07`; not `ceaa-03` to `-06`) | also turns PV Arc off, so the block and W001 are cleared too. The write case (`0x08021614`) always clears bit 12 (`bics #0x1000`) before storing, and writing `0x1000` reads back 0 ([`docs/31` Q20](../../../../31-factory-quirks.md)). Only the HMI can switch PV Arc on |

The HMI settings are `PV Arc:` (HR 179 bit 12, editor `sub_08008954`) and `PV Arc Fault Clear: Clear` (editor `sub_0800899c` sets
bit 2), on Settings › Application p1.

## Warnings

- **Warning only, no protective action.** A non-zero latch sets bit 2 of the ARM-local warning word `0x2000d80c`, which
  `sub_0801a678` copies into the served WarningCode (IR 62 bit 2 = **W002**). The only readers of the latch and the arc block are
  the IR getter, the warning setter and the UART4 task, so the ARM takes **no derate or shutdown action** on an arc and sets no
  FaultCode bit. The 12000XP manual's W002 text still calls it a "fault" to clear on the LCD.
- **`0x2000d890` bit 28** (IR 126 bit 12) can also raise W002. Its setter is not found.
- **On the HMI** the latch shows as **`Warning:02`** on the overview header and **`AfciHigh`** in Notice › Alarm Status. W001 shows
  as **`AfciComFail`** ([renders](#trace-evidence-12000xp)). The 12000XP manual calls them W001 "AFCI Com failure" and W002
  "AFCI High".

## 6000XP differences

[How IR 144 works](#how-ir-144-works) holds here too, with these addresses:

| part | 6000XP |
|---|---|
| UART4 task / poll builder | `0x08026560` on, builder `sub_080261a0` (`01 03`, start 0, 5, 12, count 4) |
| runs while | HR 1 bit 0 (`0x200063b9`) and HR 179 bit 12 are set |
| threshold and latch | `sub_0802614e`: `(s16) arc > (s16) HR 180` (`0x2000642c`), masked by HR 602 (`0x200063de`, default 10), ORed into `0x200074ab` |
| warning | `0x08013eb6` sets W002 (bit 2 of `0x2000710c`) while the latch is non-zero |
| clear | `AFCIAlarmClr` (HR 179 bit 2) empties the latch and clears its own bit; so does PV Arc off or a boot |

**Run on the image** with a fake AFCI board (`tools/afci6k.py`), HR 180 = 150 and mask 10:

| step | IR 140-143 | IR 144 | IR 145-148 | LCD code |
|---|---|---|---|---|
| PV Arc off | 0 | 0, no polls | 0 | — |
| arcs `151,150,151,151` | board words, raw | `0x08` | raw | `02` shown |
| arcs gone | raw | `0x08` (latched) | 0 | — |
| `AFCIAlarmClr` | raw | 0 | 0 | `02` gone |
| PV Arc off | 0 | 0 | 0 | — |

- **CH1 and CH3 can't raise an alarm by default** (mask 10), as on the 12000XP.
- **One difference: Modbus writes keep PV Arc.** HR 179 bit 12 can be set over Modbus here, and `AFCIAlarmClr` leaves it on
  (`tools/write6k.py 179 --value=4100` reads back `0x1004`). The 12000XP drops bit 12 on every HR 179 write.

### Where each register lives (6000XP)

| reg | served from |
|---|---|
| IR 140, 141, 142, 143 | u16 `0x20007004`, `0x20007006`, `0x20007008`, `0x2000700a` raw |
| IR 144 | byte `0x200074ab` raw |
| IR 145 | u16 `0x2000700e` raw |
| IR 146-148 | `0x20007010`, `0x20007012`, `0x20007014` (all live) |
| IR 149-152 | `0x2000701c`…`0x20007022` (4 addresses, all live) |

The segment LCD (`tools/seg6k.py`) shows none of the values, only the warning codes `01` and `02`.

## Why these ratings

### 12000XP

| field | basis |
|---|---|
| IR 140-143 | **medium:** firmware trace + black-box UART4 test (board regs 0-3 → IR raw) agree with Modbus PDF p.12. Scale 1 is medium too, since the word passes unchanged. **The unit mA is Modbus PDF only:** the board defines it and nothing on the ARM confirms it |
| IR 144 b0-3 | **high** for the meaning "an arc alarm is latched": latch fed from UART4 frames → HMI `AfciHigh` / `Warning:02` + 12000XP manual p.75 (Table 17.2) W002 "AFCI High" (check each PV string, then clear it on the LCD) + Modbus PDF p.12. Not very high, because the HMI renders one aggregate warning, not the per-channel bits. **Latch and clear behaviour: high** (`PV Arc Fault Clear` + 12000XP manual p.54 Fig 14.19, p.67 §16.2). **Bit *n* = CH *n+1*: medium** (firmware + black-box). **Enable mask: medium** |
| IR 144 b4-7 | **low:** Modbus PDF only; constant 0 |
| IR 145-148 | **medium:** firmware trace + black-box UART4 test (board regs 5-8 → IR raw) + Modbus PDF p.12. The firmware compares them with HR 180, which fits "real-time arc". **Unit low:** none given, same units as HR 180 |
| IR 149-152 | **medium:** firmware trace + black-box UART4 test (board regs 12-15 → IR raw) + Modbus PDF p.12. "Max" is the board's own figure; the ARM computes no maximum. **Unit low:** none given |

**IR 140-143 and 145-152 can't reach high:** no factory screen renders them, and the manual lists AFCI only as a feature ("PV Arc
Fault Protection", p.18, §8.1), with no per-channel current or arc level. Raising them would need a value on a screen, or a real AFCI
board read against the dongle, with its datasheet for the unit.

### 6000XP

| field | basis |
|---|---|
| IR 144 b0-3 | **high** for "an arc alarm is latched": fed from UART4 frames → LCD code `02` + 6000XP manual p.55 warning 02 "AFCI High" (PV arc fault detected, clear it on the LCD) + Modbus PDF p.12. Not very high, because the LCD shows one aggregate code. **Bit *n* = CH *n+1*: medium** (firmware + fake board) |
| IR 144 b4-7 | **low:** Modbus PDF only; constant 0 |
| IR 140-143, 145-152 | **medium:** firmware trace + fake AFCI board (words served raw) + Modbus PDF p.12. **Units:** mA is Modbus PDF only; the arc levels have none |

### 18kPV and XR 60

**Low:** the Modbus PDF is the only source for the name on the registers marked `(unconfirmed)`.

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 140-143 AFCI_CurrCH1-4 | Modbus PDF p.12 | `AFCI_CurrCH1` … `AFCI_CurrCH4` | AFCI channel current, mA |
|  | 12000XP manual p.18 (§8.1) | `PV Arc Fault Protection` | feature list only; no per-channel value |
| IR 144 AFCIFlag | Modbus PDF p.12 | `ArcAlarmCH1-4` (b0-3), `SelfTestResultCH1-4` (b4-7) | per-channel arc alarm and self-test fail flags |
|  | 12000XP HMI | `AfciHigh` Notice › Alarm Status; `Warning:02` overview header | shown when the latch is non-zero (aggregate, not per channel) |
|  | 12000XP manual p.75 (Table 17.2), p.54 (Fig 14.19) | W002 `AFCI High`; `PV Arc Fault Clear` | arc detected, check the strings and clear it; the clear setting empties the arc record |
| IR 145-148 AFCI_ArcCH1-4 | Modbus PDF p.12 | `AFCI_ArcCH1` … `AFCI_ArcCH4` | real-time arc level, no unit |
| IR 149-152 AFCI_MaxArcCH1-4 | Modbus PDF p.12 | `AFCI_MaxArcCH1` … `AFCI_MaxArcCH4` | maximum arc level, no unit |
|  | others | — | silent (no screen, manual or Monitor Center entry shows a per-channel value; the Monitor Center Overview p.20, p.29 covers only the `PV Arc` / `PV Arc Fault Clear` settings, HR 179) |

| field | our description vs the Monitor Center |
|---|---|
| IR 144 b0-3 AFCIFlag.ArcAlarmCH1-4 | — (silent; its PV Arc Fault Clear text describes HR 179 bit 2, which empties this latch) |

The Monitor Center is silent on: IR 140 AFCI_CurrCH1, IR 141 AFCI_CurrCH2, IR 142 AFCI_CurrCH3, IR 143 AFCI_CurrCH4, IR 144 b4-7 AFCIFlag.SelfTestResultCH1-4, IR 145 AFCI_ArcCH1, IR 146-148 AFCI_ArcCH2-4, IR 149-152 AFCI_MaxArcCH1-4.

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` cases 140-143 read `0x2000d6d0/d2/d4/d6`,
  145-148 `0x2000d6da..d6e0`, 149-152 `0x2000d6e8..d6ee` (u16, raw: probe
  `0x1234 → 0x1234`); case 144 reads the byte `0x2000db62` (probe `0x34`). `0x2000d6d8`
  and `0x2000d6e2..e7` are in the block but not served.
- **Poll:** `sub_0803dca4` calls the builder `sub_0803d96c` every third tick, only
  while `0x2000c869` bit 0 and HR 179 bit 12 are set. The request is `01 03`,
  start = `0x2000db61`, count 4, CRC low byte first. TX/RX are interrupt-driven on
  IRQ52 (`sub_0801c3c4`: TXE → `sub_0801c358`, RXNE → `sub_0801c20c`). An
  inter-byte silence detector posts event bit 1 to the UART4 task
  (`sub_08014af0(9, 2)`).
- **Writer:** the UART4 task `sub_0803dd04` checks the CRC on the RX buffer
  `0x2000bd84`, then calls the parser `sub_0803da78`. For a reply of 4 words in AFCI
  mode (`0x2000c869` bit 0 = 1, 2-byte words) it stores word *i* at
  `0x2000d6d0 + 2·(state + i)`. On func `03` it then steps `state` = `0x2000db61`
  0 → 5 → 12 → 0, calling `sub_0803d90c` on the 5 → 12 step.
- **Flags:** `sub_0803d90c`: `for n in 0..3: if (s16)HR180 < (s16)ArcCH[n]: bits |= 1<<n`;
  then `db62 |= bits & [0x2000c88e]` unless `0x2000c876` bit 0. Clear: `sub_0801ad9a`
  (HR 179 bit 2: clears the bit and the latch), the AFCI-off branch of `sub_0803dd04`
  (`0x0803df66`), and `sub_080147ac` (init). Mask default: `0x08013360` writes 10, and
  the boot sanitizer `0x08013eb8` resets 0 or ≥16 to 10. HR 602 write case
  `0x08021fd0` accepts 1-15.
- **Warnings:** `sub_0801ad9a` sets `0x2000d80c` bit 2 while `db62 ≠ 0` (or
  `0x2000d890` bit 28). `sub_0803dd04` sets bit 1 after three 20-tick windows with
  no frame (`0x2000db6a`/`db6b`), and clears it on each good frame.
  `sub_0801a678` merges `0x2000d80c & 0x3ff` into `0x2000d180` (IR 62).
- **Black-box:** `test_afci_uart4_poll_threshold_latch_and_clear` ([Test coverage](#test-coverage)).
  The factory polls the fake board for registers 0, 5 and 12. IR 140-152 read back
  raw over Modbus, IR 144 = `0x08`, IR 62 bit 2 is set and bit 1 clear. After an
  HR 179 bit-2 write, IR 144, W002 and IR 140-152 read 0 and HR 179 reads 0.
- **HMI render (`tools/hmi_trace.py` Tracer + the same fake board, PNGs
  in scratch only):**
  - wire-fed latch `0x08` → overview `Warning:02`;
  - latch seeded with the link counters held → Alarm Status `AfciHigh` only;
  - PV Arc on with no board → `AfciComFail` only (genuine timeout);
  - PV Arc off → `RsdActive` only;
  - a full Settings crawl never reads `0x2000c8dc` (HR 180).

### Conflicts

- **Self-test bits (IR 144 b4-7), 12000XP:** the Modbus PDF lists them, but the firmware never sets them. No observation contradicts
  either.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../../AGENTS.md))._

- **AFCI path, end to end (factory oracle):**
  [`test_arm_sim_factory_only.py`](../../../../../tests/test_arm_sim_factory_only.py)
  `test_afci_uart4_poll_threshold_latch_and_clear`. A fake AFCI board on UART4
  ([`arm_sim_uart4.py`](../../../../../tests/arm_sim_uart4.py) `AfciBoard`) answers the
  factory's polls. The test checks, over Modbus:
  - IR 140-143, 145-148 and 149-152 are served raw;
  - IR 144 = `0x08` for arcs `151,150,151,151` against HR 180 = 150 (strict `>`, mask `0x0A`);
  - W002 (IR 62 bit 2) is set and W001 clear;
  - HR 179 bit 12 is stripped on a Modbus write;
  - AFCIAlarmClr clears IR 144 and W002 and self-clears, and AFCI off zeroes IR 140-152.

  Factory-only: our firmware has no UART4 AFCI master yet. Not covered: link-loss W001
  (too slow for the test budget; seen on the HMI only) and the HR 602 mask over Modbus.
- **6000XP:** no pytest yet; `tools/afci6k.py` runs the same scenario on the 6000XP image and prints each step.
- **Whole-surface parity (T23):** IR 140-152 are read and diffed (both images, no AFCI
  board → `0`) by [`test_regsweep.py`](../../../../../tests/test_regsweep.py), which sweeps IR 0-159.
