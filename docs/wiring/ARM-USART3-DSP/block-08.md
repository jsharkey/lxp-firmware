# Block 8 — two more calibration gains + two reserved (`0xABDx`/`0xABEx`)

> **ARM→DSP** config block, id `8`, `SOF 0x41`. Sets `DAT_0000b300 |= 0x100`.
> Payload from `0x15`, all BE16. Shortest block (4 fields). See the [index](fields.md).

## What this block is — inferred (**medium-high confidence**)

The first two fields continue the **measurement calibration-gain** table of
[`block-02`](block-02.md)/[`block-07`](block-07.md): `0xABDC` and `0xABDD` are both
hard-defaulted to **`0x400` = 1024 (unity)** by `FUN_0009C44E`, the hallmark of a
Q10 calibration coefficient. The last two (`0xABE4`/`0xABE5`) are **stored by the
deserialiser but never read** anywhere in the 12kXP image — reserved / inert here.

| off | → DSP target | ARM src | role | confidence |
|---|---|---|---|---|
| `0x15` | `0xABDC` | ext-settings `0x2000990A` | calibration gain (unity-default) | **med-high** |
| `0x17` | `0xABDD` | ext-settings `0x2000990C` | calibration gain (unity-default) | **med-high** |
| `0x19` | `0xABE4` | **status** `0x2000A936` | received, **not consumed in this image** (reserved) | **med** |
| `0x1B` | `0xABE5` | ext-settings `0x20009910` | received, **not consumed in this image** (reserved) | **med** |

Note `0xABE4`'s ARM source is a **status** word (`0x2000A936`), not an ext-setting
— so even if a variant consumed it, it would be a live value rather than a trim.
Because neither `0xABE4` nor `0xABE5` is read by the DSP here, their purpose can't
be pinned from this image; a build that activates more measurement channels (or the
18kPV image) may consume them.

Source map: [`docs/10`](../../10-dsp-config-field-map.md); ARM provenance:
[`field-provenance`](field-provenance.md). Mechanism + evidence:
[`block-02`](block-02.md).

## Reimplementation (ours) — T10

Our firmware emits the **four words as unity** (`0x0400`), built in
[`src/dsp/dsp_config.c`](../../../src/dsp/dsp_config.c) (`block8_cal`). The first
two are the calibration gains (unity default); the last two (`0xABE4`←status
`0x2000A936`, `0xABE5`←ext-setting) are **received but not consumed** in this image
and read unity at boot, so emitting the default keeps the default-state frame
**byte-identical** to the factory's and nothing downstream is affected (block-08
above; [`block-02` §Reimplementation](block-02.md) for the rationale). The status
word `0xABE4` is a live value that could differ at runtime, but since the DSP never
reads it here that does not affect behaviour. Proven by
[`tests/test_dsp_push.py`](../../../tests/test_dsp_push.py)
`::test_ours_calibration_gains_match_factory`, `make test-sim`.

## 6000XP block 8 (2026-12): a different block

The 6000XP's block 8 shares only the id with the 12000XP's. It carries settings (sweep: `tools/dsppush6k.py`; static on `ccaa-xx15xx`):

| off | content |
|---|---|
| `0x15` | HR 63 (u8) |
| `0x16` / `0x17` / `0x18` | HR 59 / HR 61 / HR 60 (u8 each) |
| `0x19`-`0x1c` | HR 24, HR 23: one byte each at `0x19`/`0x1a` on `ccaa-xx12xx`; BE16 each on `ccaa-xx15xx` |
| `0x1d`/`0x1e` | HR 62 (BE16) |
| `0x1f`- | grid trip points (HR 28-30, 33, 34, 38, 42, 43) |

DSP `CCAA-xxxx12` has no block-8 case and drops it. `CCAA-xxxx15` reads only `0x15`-`0x1c`: `0x9b08` (HR 63/59/61/60), which nothing reads, and `0x9b0a` (HR 23/24), a connect/reconnect timer. Trace: [HR025_062](../ARM-UART5-dongle/HR025_062-grid-protection.md#hr-59-62-never-used-on-either-model-2026-12).
