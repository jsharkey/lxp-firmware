# HR 23-24 — ConnectTime / ReconnectTime

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | range | note |
|---|---|---|---|---|
| HR 23 | ConnectTime | s | 30-600 (Modbus PDF); 12000XP factory 1-255; 18kPV 0-600 | grid connection waiting time |
| HR 24 | ReconnectTime | s | 0-900 (Modbus PDF); 12000XP factory 1-255; 18kPV 0-3600 | reconnection waiting time |

## Side-effects of writing

**Grid-connect delays.** Persisted to config flash on every model. *(Corrected 2026-12:)* the
12000XP does **not** push them to the DSP and nothing on it acts on them (stored-only). The
6000XP pushes them in config block 8, and only the newer DSP `CCAA-xxxx15` uses them,
as its connect/reconnect delay ([details](#never-used-on-the-12000xp-used-on-the-newer-6000xp-2026-12)).

**Factory storage is one byte each** (`0x2000cd61` / `0x2000cd62`), so the
factory accepts only **1-255 s** — narrower than the Modbus PDF's 30-600 / 0-900 (see
below). A stored `0` is replaced by the default on config load (30 s / 60 s).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 23 | ConnectTime | grid connection waiting time | s | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (full frames, HR 21 b1 control); ceaa-07xx; was high (Monitor Center Overview p.22, p.40 "Connect Time(s)"; was medium: firmware trace + black-box: served, 1-255, default 30; name and unit from the Modbus PDF; its 30-600 range doesn't hold, see discrepancies)) | no | high (Monitor Center Overview p.22, p.40 "Connect Time(s)"; was medium: firmware trace + Modbus PDF: u16 `0x200088fe`, writes 0-600; no LCD field, 18kPV manual silent; Lux LXP-LB-US 12K manual p.45 Rule 21 enter service `Connection delay time` in s, default 300, 1-600, agrees on name, unit and the 600 s ceiling; firmware also accepts 0; 300 s is the Rule 21 profile default) | no | high (Monitor Center Overview p.22, p.40 "Connect Time(s)"; was medium: firmware bounds + Modbus PDF: writes accept 1-255 s (`tools/write6k.py`); served from byte `0x200068b1` raw; 6000XP manual silent); used: on ccaa-xx15xx + CCAA-xxxx15 it rides block 8 into a DSP connect/reconnect timer (on ccaa-xx12xx + CCAA-xxxx12 block 8 is dropped, so it has no effect there) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 24 | ReconnectTime | grid reconnection waiting time | s | 1 | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (full frames, HR 21 b1 control); ceaa-07xx; was high (Monitor Center Overview p.22, p.40 "Reconnect Time(s)"; was medium: firmware trace + black-box: served, 1-255, default 60; name and unit from the Modbus PDF; its 0-900 range doesn't hold, see discrepancies)) | yes | very high (LCD Advanced › `Reconnect time(S)`, s16 3.0 + 18kPV manual p.50 Advanced figure `Reconnect time(S)` + Modbus PDF `ReconnectTime` s; writes 0-3600) | no | high (Monitor Center Overview p.22, p.40 "Reconnect Time(s)"; was medium: firmware bounds + Modbus PDF: writes accept 1-255 s (`tools/write6k.py`); served from byte `0x200068b2` raw; 6000XP manual silent); used: on ccaa-xx15xx + CCAA-xxxx15 it rides block 8 into a DSP connect/reconnect timer (on ccaa-xx12xx + CCAA-xxxx12 block 8 is dropped, so it has no effect there) | HMI trace | — | — | — |

Served on ceaa-07xx (real RAM, writable), but on no HMI screen and not in the
12000XP manual, so name and unit rest on the Modbus PDF alone. Use the **factory range 1-255**
for write validation; default 30 / 60.

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| HR 23 ConnectTime | Grid connect delay, in whole seconds: how long the grid must sit inside the connect window (HR 25-28) before the inverter first connects. The 12000XP and 6000XP store it in one byte (1-255 s; 12000XP default 30, a stored 0 becomes 30 at load); the 18kPV takes 0-600 s. | adds: the per-model range and default, and the link to HR 25-28. Its "once PV is ready" condition isn't traced |
| HR 24 ReconnectTime | Reconnect delay, in whole seconds: how long the inverter waits after a grid trip before reconnecting. 12000XP and 6000XP: one byte, 1-255 s (default 60); 18kPV: 0-3600 s (the Lux manual's 1-600 is narrower than the firmware). | adds: the per-model range and default |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ConnectTime (HR 23) | name | `ConnectTime`, grid connection waiting time (Modbus PDF p.15) | not on any screen; no RAM reader in HMI code; no label string | not mentioned (LCD §14 and Monitor Center §16, pp.65-72, checked) | low (Modbus PDF only) |
|  | unit / scale | s, raw | — (firmware: raw byte copy both ways) | — | low (Modbus PDF only) |
|  | range / default | 30-600 | — (firmware: write accepts 1-255, `0` and ≥256 → exception 3; defaults 30; load-time sanitizer `0` → 30) | — | medium (firmware + black-box) — the Modbus PDF's max 600 can't be stored; black-box agrees with firmware (`23:29` accept, `23:600` reject:3). Firmware against the Modbus PDF only, so a discrepancy, not a rating conflict |
| ReconnectTime (HR 24) | name | `ReconnectTime`, reconnection waiting time (Modbus PDF p.15) | as HR 23 | not mentioned | low |
|  | unit / scale | s, raw | — (raw byte) | — | low |
|  | range / default | 0-900 | — (firmware: write accepts 1-255; default 60; sanitizer `0` → 60) | — | medium (firmware + black-box) — the Modbus PDF's 0 and 900 are both rejected (`reject:3`), as the static bounds predict |

### Trace evidence

- **Modbus end (read):** getter `sub_0801d48c` reads `0x2000cd61` (HR 23) / `0x2000cd62` (HR 24), u8 zero-extended (probe `0x34 → 0x0034`). Bare-boot values 30 / 60.
- **Modbus end (write):** writer `sub_0801f596` @`0x080200c8` (HR 23) / `0x08020104` (HR 24): reject `0` and `≥0x100` with exception 3, else `strb` to the byte and set a change flag (bit 6) if the value differs.
- **Defaults / sanitizer:** `sub_08012f06` stores 30 / 60; `sub_08013808` (config-load check) rewrites a stored `0` to 30 / 60.
- **HMI end:** `tools/ramxref.py 0x2000cd5c 0x2000cda0` finds only six functions touching this block — defaults, sanitizer, flash validator `sub_08016652`, the HR getter and writer, and `sub_0801319a` (writes neighbour `0x2000cd65` only). **No HMI function reads it.**
- **Render check:** not applicable (no screen).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 23 25`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 23 | u16 `0x200088fe` | — | — |
| HR 24 | u16 `0x20008900` | `516E` | Advanced grid-regulation pages (p43 editable; p44, p45 shown) `Reconnect time(S)`, s16 3.0 entry |

Writes: HR 23 accepts 0-600 and HR 24 accepts 0-3600; both refuse anything above.

**18kPV manual:** the Advanced-settings figure (18kPV manual p.50) is LCD p43 and shows `Reconnect time(S)` next to `Grid regulation`. So HR 24's name and unit (whole seconds) are LCD + manual + Modbus PDF = **very high**. The text describes only the grid-regulation choice, not this field, and gives no range. HR 23 has no LCD field (`dwin_vp_trace.py --settings` lists no reader of `0x200088fe`) and no manual entry (searched connect, waiting, wait time): it stays **medium**.

### Terminology / discrepancies

- **Range discrepancy (12000XP):** Modbus PDF 30-600 s and 0-900 s vs factory 1-255 s (one-byte store). Rated medium rather than conflict: only the Modbus PDF disagrees, and the firmware range is black-box confirmed. The 18kPV stores 16 bits and takes 0-600 / 0-3600. The T24 verdicts already show this. [docs/31 Q11](../../31-factory-quirks.md) used to call HR 24 precondition-gated. **The static trace disagrees:** HR 24 accepts 1-255 in any state; the sweep's probes (0 / 900 / 901) just all fall outside that window. Confirmed black-box (2026-12): fresh-boot factory writes of HR 23 = 0/1/255/256 and HR 24 = 1/60/255/256 give reject:3 / accept / accept / reject:3 and accept ×3 / reject:3. Q11 is corrected, and our validator now enforces 1-255 for both.
- Ours stores HR 23 as one byte too ([`settings_map.h`](../../../include/inv/settings_map.h)), so it matches the factory width.

### Monitor Center (2026-12)

Raised from medium to high under the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision, 2026-12): a concept a Monitor Center document defines, expands on or mentions raises a medium field to high. The per-source tables above predate it.

- **HR 23** `ConnectTime`, 12000XP: Monitor Center Overview p.22, p.40 "Connect Time(s)".
- **HR 23** `ConnectTime`, 18kPV: Monitor Center Overview p.22, p.40 "Connect Time(s)".
- **HR 23** `ConnectTime`, 6000XP: Monitor Center Overview p.22, p.40 "Connect Time(s)".
- **HR 24** `ReconnectTime`, 12000XP: Monitor Center Overview p.22, p.40 "Reconnect Time(s)".
- **HR 24** `ReconnectTime`, 6000XP: Monitor Center Overview p.22, p.40 "Reconnect Time(s)".

### Never used on the 12000XP; used on the newer 6000XP (2026-12)

**12000XP (`ceaa-07xx`): n/a (unused)** under the [never used](provenance.md#never-used-fields-owner-decision-2026-12) rule. The old high ratings (Monitor Center) stay in the cells as "was …".
- Readers of `0x2000cd61`/`cd62`: the defaults writer `sub_08012f06`, the sanitizer `sub_08013808` (`0` → 30 / 60), the getter `sub_0801d48c` and the writer `sub_0801f596`. Other loads of the block base use offsets `+0x44` and up.
- A single-write sweep over DSP blocks 0-15, full frames, each value on its own fresh boot (HR 23 and HR 24 each 29 vs 200 and 1 vs 255): no byte moves. Block 9 `0x17`-`0x1b` is clock residue and is left out. Control: HR 21 bit 1 moves block 0 `0x2c`.
- No HMI field (see Trace evidence). So the 12000XP's grid-connect delay, if it has one, comes from the DSP's own settings, as with the trip points and times in [HR025_062](HR025_062-grid-protection.md#12000xp-trip-times-have-no-consumer-2026-12). The [push matrix](../ARM-USART3-DSP/hr-push-matrix.md) listed HR 23 as ARM-local; it is stored-only.

**Latest 12000XP releases checked (2026-12-21).** Whether a newer 12000XP build starts using HR 23/24 the way `CCAA-xxxx15` does on the 6000XP:
- **EG4's update server** (`monitor.eg4electronics.com`, records 140-420): its newest 12000XP files are `ceaa-05xx_com_vE_250325` and `CEAA-xx07_dsp_vE_250325`. Both are older than the `ceaa-07xx_vE_260214` / `CEAA-xx09_vE_260113` pair this doc rates.
- **LuxPower's update server** (`server.luxpowertek.com`, records 1400-1700, and its 12000XP list): no 12000XP record newer than `ceaa-06xx_vE_260117` (Lux 1375) and `CEAA-xx08_vE_260128` (Lux 1376).
- **Lux `ceaa-06xx_vE_260117`** (static only; flat md5 `9ee5203e46612da601ad87483843d6d8`): HR 23/24 are the bytes `0x2000d219`/`d21a`. The getter's HR 23/24 cases are at `0x08032448`, from base `0x2000d214`. Their readers are only the defaults writer `sub_08012576`, the sanitizer `sub_08012ec0`, the getter `sub_08032000` and the writer `sub_080341ce`. There is no block-8 staging like the 6000XP's, so nothing carries them to the DSP.
- So no 12000XP build on either server acts on HR 23/24. A later 12000XP release could still change that; recheck when one appears.

**6000XP: ratings kept, because the newest release uses them.**
- `ccaa-xx12xx` + `CCAA-xxxx12`: the ARM readers are storage only (defaults `sub_08014d28`, sanitizer `sub_080157ec`, getter, writer) plus the block-8 staging `0x0801f0da`, and that DSP drops block 8. On that release they would meet the receive-side rule.
- `ccaa-xx15xx` + `CCAA-xxxx15`: u16 fields at `+0x94`/`+0x96` (base `0x20009df8`). The readers are the same roles: defaults `sub_08014e98`, sanitizer `sub_08015b00`, getter `sub_08036750`, writer `sub_08038750`, staging `0x08020ee4`. The DSP parses them into `0x9b0a`, and `FUN_003f0872` sets a timer limit to 50 × HR 23, or × HR 24 when state bit `0x9ac5 & 0x80` is set. When the count reaches it, the routine sets `0x9ac5 |= 0x40`. In `FUN_003f3412` that bit gates whether a requested mode (`0x9ae0` high byte, values `0x10`/`4`) is copied into `0x9961`'s high byte, so the delay holds back that mode change. `FUN_003f0872` runs from the code at `0x3f147e`, which `FUN_003f5180` registers as a task (slot 2, period `0x12c`) on the path from the reset vector (`0x3e9033` → `FUN_003f52c8` → `FUN_003f540e` → `FUN_003f5170` → `FUN_003f5180`).
- Under part 4 of the rule, a release that uses a field reverses the rating for that release. The newest 6000XP set uses them, so the cells keep their ratings, with the release split noted. Meanings of the bits and modes are inferred; a 20 ms tick is inferred from the × 50.

### 6000XP: where they go (2026-12)

- **ARM.** On `ccaa-xx12xx` the two bytes (`0x200068b1`/`b2`) have no ARM consumer. The only reader outside the defaults, sanitizer, getter and writer is the block-8 staging routine `0x0801f0da`, which the filler calls. It puts HR 24 at block 8 `0x19` and HR 23 at `0x1a`. An earlier note called them "live on the ARM"; that came from `ramxref` filing the routine under the preceding `sub_0801f092` ([correction](HR025_062-grid-protection.md#6000xp-the-dsp-discards-the-trip-times-2026-12)).
- **`ccaa-xx15xx_260519` widens them.** HR 23 and 24 are u16s at settings `+0x94`/`+0x96` (base `0x20009df8`), and fill block 8 `0x19`-`0x1c` as two BE16s (HR 24 first).
- **DSP.** `CCAA-xxxx12` drops block 8, so on that release neither value is used. `CCAA-xxxx15` parses `0x19`-`0x1c` into `0x9b0a`. `FUN_003f0872` then sets a timer's count limit (`0x9683`) to 50 × HR 23, or × HR 24 when state bit `0x9ac5 & 0x80` is set. Fifty counts a second suggests a 20 ms tick (inferred), so on that release they act as connect/reconnect delays in seconds. Ratings are unchanged.
- Full trace: [HR 59-62 section](HR025_062-grid-protection.md#hr-59-62-never-used-on-either-model-2026-12).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Flash persistence (T03):** HR 23 (ConnectTime) is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)). HR 24 (ReconnectTime) is not pinned — no persistence test yet.
- **Write bounds:** [`test_settings_validate.c`](../../../tests/test_settings_validate.c) checks HR 23/24 accept 1-255 and reject 0 / 256 / 900 (exception 3); the whole-surface sweep [`test_wrsem_sweep.py`](../../../tests/test_wrsem_sweep.py) now finds ours equal to the factory on HR 24 (it was an `OURS_DEVIATIONS` entry).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 23 | ConnectTime | byte `0x200068b1` raw | `0` | silent |
| HR 24 | ReconnectTime | byte `0x200068b2` raw | `60` | silent |
