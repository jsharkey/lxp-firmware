# HR 23-24 — ConnectTime / ReconnectTime

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 23 | ConnectTime | Grid connect delay | How long the grid must stay within its limits (HR 25-28) before the unit first connects. **6000XP:** Only newer firmware uses it, with grid default 3 or 4. Not published: the owner's decision. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 24 | ReconnectTime | Grid reconnect delay | How long the unit waits after a grid trip before it connects again. **6000XP:** Only newer firmware uses it, with grid default 3 or 4. Not published: the owner's decision. | HMI trace |

## Behavior

- **Whole seconds on every model.** The accepted range differs, and the Modbus PDF's ranges (30-600 and 0-900) hold on none:

  | | 12000XP, 6000XP | 18kPV |
  |---|---|---|
  | storage | one byte | 16 bits |
  | HR 23 | 1-255 | 0-600 |
  | HR 24 | 1-255 | 0-3600 |

- **Persisted to config flash on every model.**
- **No effect on the 12000XP:** the values are stored, but nothing acts on them.
- **On the 6000XP the effect depends on the release and the grid selector:** only the newer DSP `CCAA-xxxx15` uses them, as its connect
  and reconnect delays, and only while HR 0 bits 0-4 are 3 or 4 ([details](#6000xp-where-they-go)).
- **Not published on the 12000XP or 6000XP** (owner decision, 2026-12, [overrides](provenance.md#user-overrides)).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 23 | ConnectTime | s | 1 | 0 | no | n/a (unused) | Modbus 1-255 (30) |
| HR 24 | ReconnectTime | s | 1 | 0 | no | n/a (unused) | Modbus 1-255 (60) |

- **Served from:** bytes `0x2000cd61` (HR 23) and `0x2000cd62` (HR 24), raw.
- **Shown as:** nothing. They are on no HMI screen and have no label string.
- **Writes:** 1-255 are accepted in any state. 0 and 256 and up get exception 3. Use 1-255 for write validation.
- **A stored 0** is replaced by the default (30 s / 60 s) on config load.
- **Side-effects:** none beyond config flash. They aren't pushed to the DSP. The newest DSP `CEAA-xx09` has a
  connect/reconnect delay timer, but nothing sets its delays ([trace](#12000xp-dsp-a-timer-nothing-feeds)).

### Why these ratings

| field | basis |
|---|---|
| HR 23, 24 | **n/a (unused)** under the [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): the ARM's only readers are the defaults, sanitizer, getter and writer, and no byte of DSP blocks 0-15 moves (full frames, HR 21 b1 control). [Evidence](#never-used-on-the-12000xp-used-on-the-newer-6000xp) |

- **Name and unit** come from the Modbus PDF and the Monitor Center Overview p.22, p.40 (`Connect Time(s)`, `Reconnect Time(s)`).
  The 12000XP manual doesn't mention them (LCD §14 and Monitor Center §16, pp.65-72, checked).
- **Range: medium** (firmware + black-box). The Modbus PDF's maxima don't fit in one byte, and its HR 24 minimum of 0 is refused.

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 23 25` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 23 | ConnectTime | s | 1 | 0 | no | high | manual 30-600; Modbus 0-600; PDF 30-600 |
| HR 24 | ReconnectTime | s | 1 | 0 | yes | very high | manual 0-600; Modbus 0-3600; PDF 0-900 |

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 23 | u16 `0x200088fe` | — | nothing |
| HR 24 | u16 `0x20008900` | `516E` | Advanced grid-regulation pages (p43 editable; p44, p45 shown) `Reconnect time(S)`, s16 3.0 entry |

**Writes:** HR 23 accepts 0-600 and HR 24 accepts 0-3600. Both refuse anything above.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 23 | **high:** Monitor Center Overview p.22, p.40 `Connect Time(s)` + Lux LXP-LB-US 12K manual p.45 (Rule 21 enter service, `Connection delay time` in s, default 300, 1-600), which agrees on name, unit and the 600 s ceiling + firmware trace + Modbus PDF. The firmware also accepts 0, and 300 s is the Rule 21 profile's default. No LCD field (`dwin_vp_trace.py --settings` lists no reader of `0x200088fe`), and the current 18kPV manual is silent (searched: connect, waiting, wait time). The portal figure of v2.4.2 (p.49) shows `Connect Time(s)` with the range 30-600 |
| HR 24 | **very high:** LCD Advanced › `Reconnect time(S)` in whole seconds + 18kPV manual p.50 (the Advanced figure is LCD p43 and shows it next to `Grid regulation`) + Modbus PDF `ReconnectTime`. The manual's text describes only the grid-regulation choice, not this field, and gives no range. The portal figure of v2.4.2 (p.49) gives 0-600 |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 23 | ConnectTime | s | 1 | 0 | no | low (user override) | Modbus 1-255 (0) |
| HR 24 | ReconnectTime | s | 1 | 0 | no | low (user override) | Modbus 1-255 (60) |

### Where each register lives (6000XP)

| reg | served from | code default |
|---|---|---|
| HR 23 | byte `0x200068b1` raw | `0` |
| HR 24 | byte `0x200068b2` raw | `60` |

- **Shown as:** nothing. Neither is on the emulated segment LCD (`tools/seg6k.py`).
- **Writes** (`tools/write6k.py`): 1-255.
- **Effect:** none on `ccaa-xx12xx` + `CCAA-xxxx12`, where the DSP drops block 8. On `ccaa-xx15xx` + `CCAA-xxxx15` they ride
  block 8 into a DSP connect/reconnect timer ([trace](#6000xp-where-they-go)).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 23, 24 | **low by user override: don't publish** ([overrides](provenance.md#user-overrides)). **Evidence alone: high:** Monitor Center Overview p.22, p.40 (`Connect Time(s)`, `Reconnect Time(s)`) + firmware bounds + Modbus PDF; 6000XP manual silent. They have no effect on `ccaa-xx12xx`, but the newest release uses them, and part 4 of the [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12) keeps the rating when a release does |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 23 | ConnectTime | s | 1 | 0 | no | medium | Modbus 0-600 (30) |
| HR 24 | ReconnectTime | s | 1 | 0 | no | medium | Modbus 0-3600 (30) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 23 | `0x2000d582` u16 |
| HR 24 | `0x2000d584` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 23, HR 24 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py grid`): they set the countdown before connecting to the grid, two half-second counts per unit. HR 24 is the one used after a fault, HR 23 otherwise |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 23 | ConnectTime | — | — | — | no | n/a (inherited) | Modbus 0-600 (300) |
| HR 24 | ReconnectTime | s | 1 | 0 | no | high | Modbus 0-3600 (300) |

- **HR 24 is live.** After the grid comes back, `0x08036160` counts HR 24 × 100 passes before the relay logic (`0x080278FC`) may close the grid relay again. In emulation 1, 30 and 300 took 100, 3000 and 30 000 passes.
- **HR 23 does nothing here.** The first connection after a start doesn't use it.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 24 | **high:** the countdown was run in emulation, the shared settings block and the Modbus PDF give the name, and the Monitor Center Overview p.22 and p.40 describe `Reconnect Time(s)`. Seconds fit a pass of 10 ms, as the trip times do |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 23 ConnectTime | Modbus PDF p.15 | `ConnectTime` | grid connection waiting time, 30-600 s |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Connection delay time` | Rule 21 enter-service delay: default 300 s, adjustable 1-600 s |
|  | Monitor Center Overview p.22, p.40 | `Connect Time(s)` | how long the inverter waits to connect once PV is ready and the grid is inside the connect voltage and frequency window |
|  | others | — | silent (no screen on any model; no EG4 manual entry) |
| HR 24 ReconnectTime | Modbus PDF p.15 | `ReconnectTime` | reconnection waiting time, 0-900 s |
|  | 18kPV LCD | `Reconnect time(S)` Advanced grid-regulation page (p43; shown on p44, p45) | editable, whole seconds |
|  | 18kPV manual p.50 | `Reconnect time(S)` (Advanced figure) | label only, next to `Grid regulation` |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Reconnection delay time` | Rule 21 table: default 300 s, adjustable 1-600 s |
|  | Monitor Center Overview p.22, p.40 | `Reconnect Time(s)` | after an abnormal grid event (voltage or frequency swings), the wait before the inverter tries to reconnect |

| field | our description vs the Monitor Center |
|---|---|
| HR 23 ConnectTime | adds: the per-model range and default, and the link to HR 25-28. Its "once PV is ready" condition isn't traced |
| HR 24 ReconnectTime | adds: the per-model range and default |

### Trace evidence (12000XP)

- **Modbus end (read):** getter `sub_0801d48c` reads `0x2000cd61` (HR 23) / `0x2000cd62` (HR 24), u8 zero-extended (probe `0x34 → 0x0034`). Bare-boot values 30 / 60.
- **Modbus end (write):** writer `sub_0801f596` @`0x080200c8` (HR 23) / `0x08020104` (HR 24): reject `0` and `≥0x100` with exception 3, else `strb` to the byte and set a change flag (bit 6) if the value differs.
- **Defaults / sanitizer:** `sub_08012f06` stores 30 / 60; `sub_08013808` (config-load check) rewrites a stored `0` to 30 / 60.
- **HMI end:** `tools/ramxref.py 0x2000cd5c 0x2000cda0` finds only six functions touching this block — defaults, sanitizer, flash validator `sub_08016652`, the HR getter and writer, and `sub_0801319a` (writes neighbour `0x2000cd65` only). **No HMI function reads it.**
- **Render check:** not applicable (no screen).

### 12000XP write range (black-box)

- Fresh-boot factory writes: HR 23 = 0/1/255/256 give reject:3 / accept / accept / reject:3. HR 24 = 1/60/255/256 give
  accept ×3 / reject:3.
- The T24 sweep agrees: `23:29` is accepted and `23:600` is reject:3. Its HR 24 probes (0, 900, 901) all fall outside 1-255, which
  can look like a missing precondition ([docs/31 Q11](../../31-factory-quirks.md)). There is none.

### Names and terminology

Ours stores HR 23 as one byte too ([`settings_map.h`](../../../include/inv/settings_map.h)), so it matches the factory width, and
our validator enforces 1-255 for both.

### Never used on the 12000XP, used on the newer 6000XP

**12000XP (`ceaa-07xx`):**

- **Readers** of `0x2000cd61`/`cd62`: the defaults writer `sub_08012f06`, the sanitizer `sub_08013808`, the getter `sub_0801d48c` and
  the writer `sub_0801f596`. Other loads of the block base use offsets `+0x44` and up.
- **DSP push:** a single-write sweep over DSP blocks 0-15, full frames, each value on its own fresh boot (HR 23 and HR 24 each 29 vs
  200 and 1 vs 255): no byte moves. Block 9 `0x17`-`0x1b` is clock residue and is left out. Control: HR 21 bit 1 moves block 0
  `0x2c`. The [push matrix](../ARM-USART3-DSP/hr-push-matrix.md) lists HR 23 the same way, as stored-only.

**Latest 12000XP releases checked (2026-12-21).** Whether a newer 12000XP build starts using HR 23/24 the way `CCAA-xxxx15` does on the 6000XP:

- **EG4's update server** (`monitor.eg4electronics.com`, records 140-420): its newest 12000XP files are `ceaa-05xx_com_vE_250325` and `CEAA-xx07_dsp_vE_250325`. Both are older than the `ceaa-07xx_vE_260214` / `CEAA-xx09_vE_260113` pair this doc rates.
- **LuxPower's update server** (`server.luxpowertek.com`, records 1400-1700, and its 12000XP list): no 12000XP record newer than `ceaa-06xx_vE_260117` (Lux 1375) and `CEAA-xx08_vE_260128` (Lux 1376).
- **Lux `ceaa-06xx_vE_260117`** (static only; flat md5 `9ee5203e46612da601ad87483843d6d8`): HR 23/24 are the bytes `0x2000d219`/`d21a`. The getter's HR 23/24 cases are at `0x08032448`, from base `0x2000d214`. Their readers are only the defaults writer `sub_08012576`, the sanitizer `sub_08012ec0`, the getter `sub_08032000` and the writer `sub_080341ce`. There is no block-8 staging like the 6000XP's, so nothing carries them to the DSP.
- So no 12000XP build on either server acts on HR 23/24. A later release could still change that; recheck when one appears.

### 12000XP DSP: a timer nothing feeds

Static analysis (Ghidra C28x decompile, 2026-12-22) of `CEAA-xx09_vE_260113`, the DSP of release `EG4_ceaa-0709` (ARM `07`, DSP `09`):

- **The timer:** `FUN_0009b2f5` is the counterpart of the 6000XP `CCAA-xxxx15`'s `FUN_003f0872`. It counts at `0xab81` up to a limit at
  `0xab82` = 50 × one of two bytes in the long at `0xae0a`: the top byte while state bit `0xadc0 & 0x80` is set, else bits 16-23. When it
  expires it sets `0xadc0 |= 0x40`, which `FUN_0009673b` needs before it copies a requested mode (`0xade8` high byte, `0x10` or `4`) into
  `0xb05f`. It is called from `0x9b488`, in the task registered from `0x9b42f`.
- **It is gated:** only with `0xae00 & 0x1f` (HR 0 bits 0-4, block 0 `0x18`) equal to 8 or 16. With any other selector the bit is set at
  once and there is no delay.
- **Nothing writes `0xae0a`:** all resolved references are the timer's two reads. The config parser `FUN_00092f59` (blocks 0-9) and the
  settings defaults `FUN_00099731` skip it, none of the 537 `.cinit` records covers it, `tools/ghidra/Gaps.java` finds no other
  reference, and every pointer loaded with `0xae00` is used only for reads at offsets 0-4.
- **Inferred:** the delays are therefore whatever that RAM holds at power-up, probably 0 (no delay). It looks like the DSP half of a
  feature whose ARM half hasn't shipped in `ceaa-07xx`.
- **Older DSPs have no such timer:** in `CEAA-xx03_DSP_vE_241106` (`FUN_0009707b`) and `CEAA-xx08_vE_260128` (`FUN_0009732e`) the same mode
  copy has no wait bit.
- **ARM re-check on `ceaa-07xx`** (emulated, 5 vs 200, fresh boot each): HR 23 and 24 store and read back, and no byte of blocks 0-15 moves
  with HR 0 bits 0-4 at 0, 1, 8 or 16. About 50 s of steady running after boot reads neither byte.
- **Recheck on a newer release:** an EG4 forum post (March 2026) mentions a beta `ceaa-00080a`, by the naming ARM `08` with DSP `0A`. It
  isn't on either update server (checked 2026-12-22).

### 6000XP: where they go

**`ccaa-xx12xx` + `CCAA-xxxx12`: no effect.**

- The ARM readers are storage only (defaults `sub_08014d28`, sanitizer `sub_080157ec`, getter, writer) plus the block-8 staging
  routine `0x0801f0da`, which the filler calls. It puts HR 24 at block 8 `0x19` and HR 23 at `0x1a`. `ramxref` files that routine under
  the preceding `sub_0801f092`, which can make the two bytes look live on the ARM
  ([HR025_062](HR025_062-grid-protection.md#6000xp-the-dsp-discards-the-trip-times)).
- The DSP drops block 8, and it has no wait bit: its mode copy `FUN_003f3342` tests none. On its own, this release would meet the never-used rule's receive-side case.

**`ccaa-xx15xx_260519` + `CCAA-xxxx15`: connect and reconnect delays.**

- **ARM:** HR 23 and 24 are u16s at settings `+0x94`/`+0x96` (base `0x20009df8`) and fill block 8 `0x19`-`0x1c` as two BE16s, HR 24
  first. The readers have the same roles: defaults `sub_08014e98`, sanitizer `sub_08015b00`, getter `sub_08036750`, writer
  `sub_08038750`, staging `0x08020ee4`.
- **DSP timer:** the DSP parses them into `0x9b0a`. `FUN_003f0872` sets a timer's count limit (`0x9683`) to 50 × HR 23, or × HR 24 when
  state bit `0x9ac5 & 0x80` is set. When the count reaches it, the routine sets `0x9ac5 |= 0x40`.
- **It is gated by the grid selector:** the delay runs only while `0x9b00 & 0x1f` (HR 0 bits 0-4, block 0 `0x18`) is 3 or 4. Otherwise the
  routine sets `0x9ac5 |= 0x40` at once, so there is no delay. Our unit readings show selector 1.
- **What it holds back:** in `FUN_003f3412` that bit gates whether a requested mode (`0x9ae0` high byte, values `0x10`/`4`) is copied
  into `0x9961`'s high byte, so the delay holds back that mode change.
- **It runs:** `FUN_003f0872` runs from the code at `0x3f147e`, which `FUN_003f5180` registers as a task (slot 2, period `0x12c`) on the
  path from the reset vector (`0x3e9033` → `FUN_003f52c8` → `FUN_003f540e` → `FUN_003f5170` → `FUN_003f5180`).
- **Inferred:** the meanings of the bits and modes, and a 20 ms tick (from the × 50), which makes the delays seconds.

Full trace: [HR 59-62 section](HR025_062-grid-protection.md#hr-59-62-never-used-on-either-model).

### Conflicts

- **12000XP range:** the Modbus PDF says 30-600 s and 0-900 s; the factory accepts 1-255 s in one byte. Rated medium rather than
  conflict, because only the Modbus PDF disagrees and the firmware range is confirmed black-box.
- **6000XP HR 23 default:** the code default is 0, a value its own write path refuses.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Flash persistence (T03):** HR 23 (ConnectTime) is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)). HR 24 (ReconnectTime) is not pinned — no persistence test yet.
- **Write bounds:** [`test_settings_validate.c`](../../../tests/test_settings_validate.c) checks HR 23/24 accept 1-255 and reject 0 / 256 / 900 (exception 3); the whole-surface sweep [`test_wrsem_sweep.py`](../../../tests/test_wrsem_sweep.py) now finds ours equal to the factory on HR 24 (it was an `OURS_DEVIATIONS` entry).

## History

- 2026-12, [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): HR 23, HR 24 on the 12000XP went from high to n/a (unused).
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 23 on the 18kPV went from medium to high.
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 23, HR 24 on the 6000XP went from medium to high.
- 2026-12, **corrected:** the 12000XP was said to push these to the DSP; it only stores them.
- 2026-12, **corrected:** [docs/31 Q11](../../31-factory-quirks.md) called HR 24 precondition-gated. It accepts 1-255 in any state.
- **Corrected:** on the 6000XP's `ccaa-xx12xx` the two bytes were called live on the ARM. `ramxref` had filed the block-8 staging
  routine under the wrong function.
- 2026-12: the GridBOSS section was added.
