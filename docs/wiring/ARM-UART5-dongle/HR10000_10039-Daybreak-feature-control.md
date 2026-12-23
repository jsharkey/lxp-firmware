# HR 10000–10039 — Daybreak feature control (feature-enable mask + command)

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`/`0x10`). Authoritative. [Index](registers.md) (see its "Address-space allocation" section) · [method and rating scale](provenance.md) · [all fields](fields.md)

> **Daybreak-only.** These registers exist only in our firmware built with `ENABLE_DAYBREAK=1`; the factory firmware doesn't
> have them. Design rationale: [`docs/51`](../../51-daybreak-feature-flags.md).
> **Status: ⬜ allocated, not implemented** (tasks T29/T30 in [`docs/39`](../../39-parity-roadmap.md)). No factory image
> serves these, so no downstream map should publish them yet.

This is Daybreak **block 0, HR side**: the switchboard for every Daybreak
feature. With every bit clear (the default), our firmware is the factory mirror.
The matching read-only view is
[`IR10000_10039-Daybreak-capability.md`](IR10000_10039-Daybreak-capability.md).

## Fields

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 10000-10007 | FEAT_EN[0..7] | running feature-enable mask | Running Daybreak feature-enable mask, 128 feature IDs (feature *n* = bit `n % 16` of word `n / 16`); default 0 = pure factory mirror. A write is validated as a whole mask (supported IDs only, bit 0 reserved, `requires`/`conflict` rules) and refused with exception 3 if invalid; RAM-only until `FEAT_CMD = SAVE`. Design only, not implemented. | design (ours, not implemented) |
| HR 10016 | FEAT_CMD | control-plane command (SAVE / RELOAD / CLEAR …) | Daybreak control-plane command, write-only (reads 0): `0x5341` SAVE, `0x524C` RELOAD, `0x434C` CLEAR; any other value gives exception 3. Design only, not implemented. | design (ours, not implemented) |

## Behavior

This section describes our firmware's design. `FEAT_EN` and `FEAT_CMD` are plain words: a bitfield and an enum, scale 1.

### Map

| HR | name | access | meaning |
|---|---|---|---|
| 10000–10007 | `FEAT_EN[0..7]` | RW | **running feature-enable mask**, 128 feature IDs. Feature *n* = bit `n % 16` of `FEAT_EN[n / 16]`. Default `0`. |
| 10008–10015 | — | rsvd | reserved for growth to 256 IDs (`FEAT_EN[8..15]`). Reads `0`; a write of `0` is accepted, non-zero gives exception 3. |
| 10016 | `FEAT_CMD` | W (reads `0`) | control-plane command, see [`FEAT_CMD`](#feat_cmd-hr-10016) |
| 10017–10039 | — | rsvd | reserved for control-plane growth. Reads `0`; writes give exception 2. |

### `FEAT_EN` write semantics

- **Atomic per request.** A `0x06` write of one word, or a `0x10` write of any run
  inside 10000–10015, is staged and **validated as a whole mask** before anything
  is applied. If it's invalid, **nothing changes** and the reply is
  **exception 3** (illegal data value). T29 adds an end-of-write commit hook to
  the transport-agnostic engine `src/modbus/modbus.c` for this.
- **What makes a mask invalid** (checked against the registry
  `include/inv/daybreak_features.h`, which mirrors the docs/51 §3.2 claims table):
  - a bit for an ID that isn't in `FEAT_SUPPORTED` (compiled out, not
    applicable to this variant, unclaimed, or a 🪦 tombstone);
  - **bit 0** (ID 0 is reserved and never a feature);
  - a feature whose `requires` aren't set in the same resulting mask. Clearing a
    prerequisite while a dependent is still set is likewise refused;
  - two features that `conflict`.
- **Registry rule that keeps incremental writes simple:** a feature may only
  `require` a **lower-numbered** ID.
- **In safe mode** (docs/51 §7), every `FEAT_EN`/`FEAT_CMD` write is refused with
  **exception 4** until the next reboot.
- **RAM-only.** A write changes the *running* mask, which takes effect from the
  next scheduler tick. It is **not persisted**: a power cycle restores the saved
  snapshot. Persist it with `FEAT_CMD = SAVE`.
- **Read-back** returns the running mask exactly as written. Whether each feature
  is actually running is reported in IR 10016–10023 `FEAT_ACTIVE`, and tests and
  clients must check that instead.
- **`0x10` is allowed here.** The EG4 spec limits write-multiple to SN and time
  (HR 2-6, 12-14). The Daybreak window deliberately accepts it too, so a
  multi-word mask lands in one atomic request. The factory-surface restriction is
  unchanged.

### `FEAT_CMD` (HR 10016)

`FEAT_CMD` acts on the **whole Daybreak state**: the mask plus every Daybreak
register whose registry descriptor says `persist`.

| value | name | effect |
|---|---|---|
| `0x5341` (`"SA"`) | SAVE | write the running Daybreak state as one new **snapshot generation** to the Daybreak settings ring ([`docs/51`](../../51-daybreak-feature-flags.md) §4.3: sparse `(reg, value)` pairs, non-default only, `"DAYB"`/`0x5A` pages). Clears `DAYBREAK_CTL_STATUS.dirty`. On a flash error, sets `save_failed` and replies exception 4; the previous generation stays in force. |
| `0x524C` (`"RL"`) | RELOAD | running state ← newest complete saved generation (discards un-saved changes) |
| `0x434C` (`"CL"`) | CLEAR | running state **and** saved state ← defaults (mask 0, carried unknown entries dropped, every feature-owned ring erased). The unit is durably back to the pure mirror state. |
| anything else | — | exception 3 |

The ASCII-mnemonic values are deliberate. A stray small integer, or a client that
mistakes this register for a mask word, can't trigger a flash write or a wipe.

### Side-effects of writing

- **Mask change:** within one scheduler tick, newly-ACTIVE features start, and
  features that left ACTIVE release their leases and peripherals and stop altering
  any factory-surface value ([`docs/51`](../../51-daybreak-feature-flags.md) §5 rule 4).
- **No factory-surface side-effects.** Nothing is pushed to the DSP over USART3, and
  nothing is written to the factory config slots (docs/21/23). Daybreak data lives
  only in the docs/24 region, at `0x010000–0x03FFFF`.
- **HR 11 `AlltoDefault`** (factory reset) is proposed to also perform `CLEAR`
  (docs/51 §7, open item 5).

## 12000XP

> Firmware: factory `ceaa-07xx`. Our own firmware's behaviour is under [Behavior](#behavior).

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 10000-10007 | FEAT_EN[0..7] | — | — | — | no | n/a (not served) | — |
| HR 10016 | FEAT_CMD | — | — | — | no | n/a (not served) | — |

Dynamic, over the USART3 register slave (2026-11-08): a **read** of HR 10000–10047 returns `0`, and a **write-single** to
HR 10000 or HR 10016 is refused with **exception 2** and stores nothing (docs/51 §2.2). A client that writes flags to a
factory unit is therefore harmless. ⚠️ The real UART5 task is ~ inferred to behave the same (T02).

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App`.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 10000-10007 | FEAT_EN[0..7] | — | — | — | no | — | — |
| HR 10016 | FEAT_CMD | — | — | — | no | — | — |

Not assessed. No factory firmware defines these registers.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 10000-10007 | FEAT_EN[0..7] | — | — | — | no | n/a (not served) | — |
| HR 10016 | FEAT_CMD | — | — | — | no | n/a (not served) | — |

Reads `0`. The LCD (`tools/seg6k.py`) and the 6000XP manual have nothing here.

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, and its settings also on the EG4 Connect app; the XR 60 has no LCD, so nothing is traced, and only a setting the app lists can be above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 10000-10007 | FEAT_EN[0..7] | — | — | — | — | — | — |
| HR 10016 | FEAT_CMD | — | — | — | — | — | — |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 10000-10007, HR 10016 | not assessed: outside the factory register range |

## Evidence

Source for every field: **Daybreak (ours)**, [`docs/51`](../../51-daybreak-feature-flags.md). No vendor document, screen or
Monitor Center page names these registers.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **None yet.** Not implemented (T29/T30). Planned, per
  [`docs/51`](../../51-daybreak-feature-flags.md) §6.4:
  - host `test_daybreak_features.c`: mask validation (unsupported bit, bit 0,
    `requires`/`conflicts` ⇒ exception 3, all-or-nothing) and SAVE/RELOAD/CLEAR;
  - host `test_daybreak_store.c`: sparse snapshot packing, torn-SAVE recovery,
    unknown-key carry, ring wrap;
  - sim (ours) `test_daybreak_control.py`: a RAM-only enable is lost on reboot, a
    SAVE'd enable survives it, CLEAR returns to the mirror, safe mode refuses
    writes;
  - sim (factory-only): HR 10000+ reads `0` and writes get exception 2 (the
    safe-on-factory contract).
- Every feature test sets these registers as its **precondition**
  (`tests/daybreak_helpers.py::daybreak_enable`). Such tests are listed in the
  feature's own block file, not here.

## History

No corrections yet.
