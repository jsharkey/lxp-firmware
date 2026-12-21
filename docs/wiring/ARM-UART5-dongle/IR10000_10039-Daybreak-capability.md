# IR 10000–10039 — Daybreak capability & feature status (discovery block)

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative.
> See the [index](registers.md) and its "Address-space allocation" section.
> **Daybreak-only.** These registers exist only in our firmware built with
> `ENABLE_DAYBREAK=1`; the factory firmware doesn't have them. Design rationale:
> [`docs/51`](../../51-daybreak-feature-flags.md).
> **Status: ⬜ allocated, not implemented** (task T29 in [`docs/39`](../../39-parity-roadmap.md)).

This is Daybreak **block 0, IR side**: the only Daybreak block that answers while
every feature flag is clear, and it holds no feature behaviour. It tells a client
(1) whether it is talking to Daybreak at all, and (2) which features exist, which
are switched on, and which are actually running. The write side is
[`HR10000_10039-Daybreak-feature-control.md`](HR10000_10039-Daybreak-feature-control.md).

## Map

| IR | name | meaning |
|---|---|---|
| 10000–10001 | `DAYBREAK_MAGIC` | `0x4441`, `0x5942`: ASCII `"DA"`, `"YB"` (high byte first in each word's value; on the little-endian dongle wire the bytes appear as `41 44 42 59`). **The factory reads `0, 0`.** |
| 10002 | `DAYBREAK_SCHEMA` | Daybreak register-schema version, `major << 8 \| minor`. `major` bumps only on an incompatible change to block 0. |
| 10003 | `DAYBREAK_CTL_STATUS` | bit 0 `safe_mode`: booted with the mask forced to 0 (front-panel chord, docs/51 §7) · bit 1 `dirty`: running state ≠ saved snapshot · bit 2 `last_rejected`: the most recent `FEAT_EN`/`FEAT_CMD` write was refused · bit 3 `save_failed`: the last SAVE didn't reach flash · bit 4 `store_degraded`: the loaded snapshot had out-of-range values (defaults used) or no complete generation was found after a torn write · bits 5–15 rsvd |
| 10004–10007 | — | rsvd (reads `0`) |
| 10008–10015 | `FEAT_SUPPORTED[0..7]` | features compiled into this build **and** applicable to this variant (`variant.h`). Constant for a given image + variant. |
| 10016–10023 | `FEAT_ACTIVE[0..7]` | features enabled **and** whose `requires` and runtime preconditions currently hold, i.e. actually running. ACTIVE ⊆ `FEAT_EN` ∩ SUPPORTED. |
| 10024–10031 | `FEAT_SAVED[0..7]` | the mask in the newest complete saved snapshot (what the next boot loads) |
| 10032–10039 | — | rsvd (reads `0`) |

Every mask uses the `FEAT_EN` numbering: feature *n* = bit `n % 16` of word
`n / 16`. They are plain 16-bit registers, **not** 32-bit L/H pairs, so the
dongle's reversed-word rule doesn't apply. The block is exactly one 40-register
group, so one spec-legal read fetches it all.

## How a client uses it

1. Read IR 10000–10039 (one query).
2. If IR 10000–10001 ≠ `"DAYB"`, the unit runs factory firmware, or our firmware
   built without Daybreak (`ENABLE_DAYBREAK=0`). Stop: there are no Daybreak
   features.
3. Otherwise, offer the features in `FEAT_SUPPORTED`. After writing `FEAT_EN`,
   confirm through `FEAT_ACTIVE`. After `FEAT_CMD = SAVE`, confirm through
   `FEAT_SAVED`.

## Provenance

### Summary (for downstream register maps)

> Daybreak-only design (our firmware, `ENABLE_DAYBREAK=1`), **not implemented**: no factory image serves these, so no downstream map should publish them yet.

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 10000-10001 | DAYBREAK_MAGIC | Daybreak magic `"DAYB"` | — | 1 | 0 | no | n/a (Daybreak-only, not served by the factory: reads `0` on ceaa-07xx, see registers.md › Address-space allocation) | no | — | no | n/a (Daybreak-only, not served by the factory: reads `0` on ccaa-xx12xx) | design (ours, not implemented) | no | no | no |
| IR 10002 | DAYBREAK_SCHEMA | register-schema version (major << 8 \| minor) | — | 1 | 0 | no | n/a (Daybreak-only, not served by the factory: reads `0` on ceaa-07xx, see registers.md › Address-space allocation) | no | — | no | n/a (Daybreak-only, not served by the factory: reads `0` on ccaa-xx12xx) | design (ours, not implemented) | no | no | no |
| IR 10003 | DAYBREAK_CTL_STATUS | control-plane status bits | bitfield | 1 | 0 | no | n/a (Daybreak-only, not served by the factory: reads `0` on ceaa-07xx, see registers.md › Address-space allocation) | no | — | no | n/a (Daybreak-only, not served by the factory: reads `0` on ccaa-xx12xx) | design (ours, not implemented) | no | no | no |
| IR 10008-10015 | FEAT_SUPPORTED[0..7] | features in this build and variant | bitfield | 1 | 0 | no | n/a (Daybreak-only, not served by the factory: reads `0` on ceaa-07xx, see registers.md › Address-space allocation) | no | — | no | n/a (Daybreak-only, not served by the factory: reads `0` on ccaa-xx12xx) | design (ours, not implemented) | no | no | no |
| IR 10016-10023 | FEAT_ACTIVE[0..7] | features actually running | bitfield | 1 | 0 | no | n/a (Daybreak-only, not served by the factory: reads `0` on ceaa-07xx, see registers.md › Address-space allocation) | no | — | no | n/a (Daybreak-only, not served by the factory: reads `0` on ccaa-xx12xx) | design (ours, not implemented) | no | no | no |
| IR 10024-10031 | FEAT_SAVED[0..7] | feature mask in the saved snapshot | bitfield | 1 | 0 | no | n/a (Daybreak-only, not served by the factory: reads `0` on ceaa-07xx, see registers.md › Address-space allocation) | no | — | no | n/a (Daybreak-only, not served by the factory: reads `0` on ccaa-xx12xx) | design (ours, not implemented) | no | no | no |


**Daybreak-defined, ARM-local.** SUPPORTED comes from the compiled registry
(`include/inv/daybreak_features.h`, T29) filtered by variant. ACTIVE is recomputed
each scheduler tick. SAVED mirrors the Daybreak settings ring
([`docs/51`](../../51-daybreak-feature-flags.md) §4.3, in the
[`docs/24`](../../24-oss-settings-region.md) region).

On the factory `ceaa-07xx` image (USART3 register slave, dynamic, 2026-11-08), a
read of IR 10000–10047 returns all `0`. That makes the magic a clean discriminator
(docs/51 §2.2). ⚠️ The real UART5 task is ~ inferred to behave the same (T02).

### Labels & descriptions

Source for every field: **Daybreak (ours)**, [`docs/51`](../../51-daybreak-feature-flags.md). No vendor document, screen or Monitor Center page names these registers.

| field | description | vs Monitor Center |
|---|---|---|
| IR 10000-10001 DAYBREAK_MAGIC | Magic words `0x4441`, `0x5942` (ASCII `"DAYB"`) that identify our firmware with Daybreak built in; a factory unit reads `0, 0`. Design only, not implemented. | — (silent) |
| IR 10002 DAYBREAK_SCHEMA | Daybreak register-schema version, `major << 8 \| minor`; `major` changes only on an incompatible block-0 change. Design only. | — (silent) |
| IR 10003 DAYBREAK_CTL_STATUS | Control-plane status bits: b0 safe mode, b1 running state differs from saved, b2 last `FEAT_EN`/`FEAT_CMD` write refused, b3 last SAVE failed, b4 saved store degraded; b5-15 reserved. Design only. | — (silent) |
| IR 10008-10015 FEAT_SUPPORTED[0..7] | Mask of features compiled into this build and applicable to this variant; constant per image and variant. Design only. | — (silent) |
| IR 10016-10023 FEAT_ACTIVE[0..7] | Mask of features enabled and actually running now (subset of `FEAT_EN` and SUPPORTED); recomputed each scheduler tick. Design only. | — (silent) |
| IR 10024-10031 FEAT_SAVED[0..7] | Feature mask in the newest complete saved snapshot, i.e. what the next boot loads. Design only. | — (silent) |

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **None yet.** Not implemented (T29). Planned, per
  [`docs/51`](../../51-daybreak-feature-flags.md) §6.4:
  - sim (ours) `test_daybreak_control.py`:
    - magic and schema served with the mask at 0;
    - ACTIVE tracks EN, and drops a feature whose runtime precondition fails;
    - SAVED reflects SAVE/CLEAR across a reboot;
    - `safe_mode` is set after the UP+DOWN chord;
  - sim (factory-only): IR 10000–10039 reads all `0` (the discovery contract);
  - host `test_daybreak_features.c`: ACTIVE ⊆ EN ∩ SUPPORTED for every mask.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 10000-10001 | DAYBREAK_MAGIC | not served (Daybreak range) | — | silent |
| IR 10002 | DAYBREAK_SCHEMA | not served (Daybreak range) | — | silent |
| IR 10003 | DAYBREAK_CTL_STATUS | not served (Daybreak range) | — | silent |
| IR 10008-10015 | FEAT_SUPPORTED[0..7] | not served (Daybreak range) | — | silent |
| IR 10016-10023 | FEAT_ACTIVE[0..7] | not served (Daybreak range) | — | silent |
| IR 10024-10031 | FEAT_SAVED[0..7] | not served (Daybreak range) | — | silent |
