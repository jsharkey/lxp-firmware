# IR 10000–10039 — Daybreak capability & feature status (discovery block)

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) (see its "Address-space allocation" section) · [method and rating scale](provenance.md) · [all fields](fields.md)

> **Daybreak-only.** These registers exist only in our firmware built with `ENABLE_DAYBREAK=1`; the factory firmware doesn't
> have them. Design rationale: [`docs/51`](../../51-daybreak-feature-flags.md).
> **Status: ⬜ allocated, not implemented** (task T29 in [`docs/39`](../../39-parity-roadmap.md)). No factory image
> serves these, so no downstream map should publish them yet.

This is Daybreak **block 0, IR side**: the only Daybreak block that answers while
every feature flag is clear, and it holds no feature behaviour. It tells a client
(1) whether it is talking to Daybreak at all, and (2) which features exist, which
are switched on, and which are actually running. The write side is
[`HR10000_10039-Daybreak-feature-control.md`](HR10000_10039-Daybreak-feature-control.md).

## Fields

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 10000-10001 | DAYBREAK_MAGIC | Daybreak magic `"DAYB"` | Magic words `0x4441`, `0x5942` (ASCII `"DAYB"`) that identify our firmware with Daybreak built in; a factory unit reads `0, 0`. Design only, not implemented. | design (ours, not implemented) |
| IR 10002 | DAYBREAK_SCHEMA | register-schema version (major << 8 \| minor) | Daybreak register-schema version, `major << 8 \| minor`; `major` changes only on an incompatible block-0 change. Design only. | design (ours, not implemented) |
| IR 10003 | DAYBREAK_CTL_STATUS | control-plane status bits | Control-plane status bits: b0 safe mode, b1 running state differs from saved, b2 last `FEAT_EN`/`FEAT_CMD` write refused, b3 last SAVE failed, b4 saved store degraded; b5-15 reserved. Design only. | design (ours, not implemented) |
| IR 10008-10015 | FEAT_SUPPORTED[0..7] | features in this build and variant | Mask of features compiled into this build and applicable to this variant; constant per image and variant. Design only. | design (ours, not implemented) |
| IR 10016-10023 | FEAT_ACTIVE[0..7] | features actually running | Mask of features enabled and actually running now (subset of `FEAT_EN` and SUPPORTED); recomputed each scheduler tick. Design only. | design (ours, not implemented) |
| IR 10024-10031 | FEAT_SAVED[0..7] | feature mask in the saved snapshot | Feature mask in the newest complete saved snapshot, i.e. what the next boot loads. Design only. | design (ours, not implemented) |

## Behavior

This section describes our firmware's design. All fields are plain words, scale 1: the status and mask words are bitfields.

### Map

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

### How a client uses it

1. Read IR 10000–10039 (one query).
2. If IR 10000–10001 ≠ `"DAYB"`, the unit runs factory firmware, or our firmware
   built without Daybreak (`ENABLE_DAYBREAK=0`). Stop: there are no Daybreak
   features.
3. Otherwise, offer the features in `FEAT_SUPPORTED`. After writing `FEAT_EN`,
   confirm through `FEAT_ACTIVE`. After `FEAT_CMD = SAVE`, confirm through
   `FEAT_SAVED`.

### Where the data comes from

ARM-local. SUPPORTED comes from the compiled registry (`include/inv/daybreak_features.h`, T29) filtered by variant. ACTIVE is
recomputed each scheduler tick. SAVED mirrors the Daybreak settings ring ([`docs/51`](../../51-daybreak-feature-flags.md) §4.3,
in the [`docs/24`](../../24-oss-settings-region.md) region).

## 12000XP

> Firmware: factory `ceaa-07xx`. Our own firmware's behaviour is under [Behavior](#behavior).

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 10000-10001 | DAYBREAK_MAGIC | — | — | — | no | n/a (not served) | no |
| IR 10002 | DAYBREAK_SCHEMA | — | — | — | no | n/a (not served) | no |
| IR 10003 | DAYBREAK_CTL_STATUS | — | — | — | no | n/a (not served) | no |
| IR 10008-10015 | FEAT_SUPPORTED[0..7] | — | — | — | no | n/a (not served) | no |
| IR 10016-10023 | FEAT_ACTIVE[0..7] | — | — | — | no | n/a (not served) | no |
| IR 10024-10031 | FEAT_SAVED[0..7] | — | — | — | no | n/a (not served) | no |

Dynamic, over the USART3 register slave (2026-11-08): a read of IR 10000–10047 returns all `0`. That makes the magic a clean
discriminator (docs/51 §2.2; registers.md › Address-space allocation). ⚠️ The real UART5 task is ~ inferred to behave the
same (T02).

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App`.

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 10000-10001 | DAYBREAK_MAGIC | — | — | — | no | — | no |
| IR 10002 | DAYBREAK_SCHEMA | — | — | — | no | — | no |
| IR 10003 | DAYBREAK_CTL_STATUS | — | — | — | no | — | no |
| IR 10008-10015 | FEAT_SUPPORTED[0..7] | — | — | — | no | — | no |
| IR 10016-10023 | FEAT_ACTIVE[0..7] | — | — | — | no | — | no |
| IR 10024-10031 | FEAT_SAVED[0..7] | — | — | — | no | — | no |

Not assessed. No factory firmware defines these registers.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 10000-10001 | DAYBREAK_MAGIC | — | — | — | no | n/a (not served) | no |
| IR 10002 | DAYBREAK_SCHEMA | — | — | — | no | n/a (not served) | no |
| IR 10003 | DAYBREAK_CTL_STATUS | — | — | — | no | n/a (not served) | no |
| IR 10008-10015 | FEAT_SUPPORTED[0..7] | — | — | — | no | n/a (not served) | no |
| IR 10016-10023 | FEAT_ACTIVE[0..7] | — | — | — | no | n/a (not served) | no |
| IR 10024-10031 | FEAT_SAVED[0..7] | — | — | — | no | n/a (not served) | no |

Reads `0`. The LCD (`tools/seg6k.py`) and the 6000XP manual have nothing here.

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, and its settings also on the EG4 Connect app; the XR 60 has no LCD, so nothing is traced, and only a setting the app lists can be above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 10000-10001 | DAYBREAK_MAGIC | — | — | — | — | — | no |
| IR 10002 | DAYBREAK_SCHEMA | — | — | — | — | — | no |
| IR 10003 | DAYBREAK_CTL_STATUS | — | — | — | — | — | no |
| IR 10008-10015 | FEAT_SUPPORTED[0..7] | — | — | — | — | — | no |
| IR 10016-10023 | FEAT_ACTIVE[0..7] | — | — | — | — | — | no |
| IR 10024-10031 | FEAT_SAVED[0..7] | — | — | — | — | — | no |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 10000-10001, IR 10002, IR 10003, IR 10008-10015, IR 10016-10023, IR 10024-10031 | not assessed: outside the factory register range |

## Evidence

Source for every field: **Daybreak (ours)**, [`docs/51`](../../51-daybreak-feature-flags.md). No vendor document, screen or
Monitor Center page names these registers.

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

## History

No corrections yet.
