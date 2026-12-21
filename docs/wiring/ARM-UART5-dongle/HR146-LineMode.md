# HR 146 — LineMode

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | values |
|---|---|---|
| HR 146 | LineMode | 0 APL (90-280V 20ms), 1 UPS (170-280V 10ms); the Modbus PDF's 2 GEN is **not storable** on the 12000XP (1-bit field) |

## Side-effects of writing

**Input-voltage window / transfer behaviour selector** — persisted to config flash
and pushed to the DSP in the config snapshot over USART3
([`docs/08`](../../08-arm-dsp-config-protocol.md)). Governs the AC-input acceptance
window and transfer timing (and relates to generator handling, cf.
[`IR077-ACInputType`](IR077-ACInputType.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 146 | LineMode | AC input range (line mode) | — (enum) | 1 | 0 | yes | very high (values 0/1: HMI `AC Input Range` + 12000XP manual p.54 + Modbus PDF); value 2 low (Modbus PDF only, not storable) | no | n/a (not served: reads constant 0; writes acknowledged and not stored) | yes | very high (LCD trace: setting 13 (`AC In`: the register's bit 0 clear shows `APL`, set shows `UPS`); 6000XP manual p.43 setting 13 `AC In` voltage range `APL` (90-280 V) / `UPS` (170-280 V); code values not given; served from byte `0x200063bd` (probe `0x1234` → `0x0001`); Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 0-1, the manual's `APL`/`UPS`) | HMI trace | — | — | — |

Enum (register value → HMI text, both rendered): `0` → `APL`, `1` → `UPS`. `2` (GEN) does not exist on this image.

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 146 LineMode | Modbus PDF p.23 | `LineMode` | 0 APL (90-280 V, 20 ms), 1 UPS (170-280 V, 10 ms), 2 GEN (90-280 V, 20 ms) |
|  | 12000XP HMI | `AC Input Range:` Settings › Application p1/4 | 0 `APL`, 1 `UPS` |
|  | 12000XP manual p.54 | `AC Input Range` (Fig 14.19) | `UPS: 170-280` / `APL: 90-280`, APL default, APL switches over more slowly |
|  | 6000XP LCD | setting 13 `AC In` | bit 0 clear `APL`, set `UPS` |
|  | 6000XP manual p.43 | setting 13 `AC In` | `APL` 90-280 V / `UPS` 170-280 V |
|  | Monitor Center: 12000XP manual §16 p.67; 6000XP manual v1.6.3 p.28 | `AC Input Range` | sets the AC-input voltage range; slower switch-over with APL |

| field | description | vs Monitor Center |
|---|---|---|
| HR 146 LineMode | AC input voltage window / line mode: 0 = APL (wide, 90-280 V), 1 = UPS (narrow, 170-280 V, faster transfer). 12000XP and 6000XP store one bit, so only 0-1 are writable (the Modbus PDF's 2 = GEN can't be stored); default APL. The 18kPV doesn't serve it (reads 0). The 20/10 ms transfer times are the Modbus PDF's, not traced. | adds: the codes, the 0-1 limit and 18kPV absence (Overview silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| LineMode (HR 146) | name | `LineMode` (Modbus PDF p.23) | `AC Input Range:` Settings › Application p1/4, row 3 | `AC Input Range` (12000XP manual p.54, Fig 14.19); Monitor Center §16.2 (12000XP manual p.67) | very high (HMI = 12000XP manual; the Modbus PDF's `LineMode` is the same field in other words, see terminology) |
|  | value 0 | `0-APL (90-280V 20ms)` | `APL` (rendered) | `APL: 90-280` | very high |
|  | value 1 | `1-UPS (170-280V 10ms)` | `UPS` (rendered) | `UPS: 170-280` | very high |
|  | value 2 | `2-GEN (90-280V 20ms)` | no option; the option table has only 2 entries | not listed | low (Modbus PDF only; not storable — write of 2 returns exception 3) |
|  | default | — | `APL` (cold-boot, HR 146 reads 0) | APL underlined as default (12000XP manual p.54) | high |
|  | transfer time | 20 ms APL / 10 ms UPS | — | APL switch-over is slower (12000XP manual p.54) | medium (12000XP manual only, qualitatively; the HMI shows no transfer time, and the 20/10 ms figures are the Modbus PDF's) |

### Trace evidence

- **Storage:** a single **bit** — bit 5 of the packed config byte `0x2000c86d` (`0x2000c85c+0x11`), shared with HR 90 (bits 0-2) and HR 91 (bit 3).
- **Modbus end:** HR getter `sub_0801d48c` case 146 returns `ubfx(+0x11, 5, 1)`. The write path in `sub_0801f596` accepts only values `< 2` and `bfi`s them into bit 5; anything else returns exception 3.
- **HMI end:** row drawer `sub_08008a18` reads bit 5 and indexes option table `0x0802ace0` (2 × 6-char strings ` APL `, ` UPS `); edit callback `sub_080089f4` writes the same bit.
- **Render check:** seeded bit 5 = 0 / 1 → Settings › Application p1 `AC Input Range:` shows `APL` / `UPS`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 146 147 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 146 reads constant 0. Writes are acknowledged and not stored, so the 12000XP's line-mode setting doesn't exist on this image. No `51xx` settings VP and no 18kPV manual setting covers it (searched: AC input range, APL, UPS, line mode).

### Terminology / discrepancies

- Modbus PDF `LineMode` vs HMI/12000XP manual `AC Input Range` — same field.
- **Correction:** the write-sweep note below described the reject of 2 as "likely GEN precondition-gated". The trace shows it is **structural**: the field is one bit wide, so GEN cannot be stored in any state on this image. The Modbus PDF's GEN option is 18kPV-only (or unimplemented) for the 12000XP.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **DSP config-push (T25/T10):** LINE_MODE is packed into config-frame **block 0 @0x1a** (low byte of DSP `0xAD83`, alongside the EPS voltage-select enum and the 60 Hz bit): value `1` (UPS) sets bit `0x20` (GEN=2 is not dongle-writable in the bare boot, so its bit is unconfirmed). Found by resolving the T25 1-value registers; routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`), encoding locked in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md).
- **Write validation (T24/T24b):** the whole-HR sweep
  ([`test_wrsem_sweep.py`](../../../tests/test_wrsem_sweep.py) /
  [`wrsem_expected.py`](../../../tests/wrsem_expected.py)) found the factory accepts
  0/1 but **rejects 2 (GEN) and 3** (exception 3 — not a precondition: the
  field is a single bit, see Provenance above; docs/31 Q11); ours replicates `[0, 1]`, pinned at the host
  level by [`test_settings_validate.c`](../../../tests/test_settings_validate.c).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 146 | LineMode | byte `0x200063bd` (probe `0x1234` → `0x0001`) | `0` | p.43 setting 13 `AC In` voltage range `APL` (90-280 V) / `UPS` (170-280 V); code values not given (served from byte `0x200063bd`) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 146 | LineMode | setting 13 (`AC In`: the register's bit 0 clear shows `APL`, set shows `UPS`) |
