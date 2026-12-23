# HR 146 — LineMode

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 146 | LineMode | AC input range | The AC input voltages that the inverter accepts: wide (90-280 V) for appliances, or narrow (170-280 V) with a faster transfer. 0 = APL (wide); 1 = UPS (narrow). **18kPV/XR 60:** Not served. | HMI trace |

## Behavior

- **Only 0 and 1 can be written:** 0 = `APL`, 1 = `UPS`. The 12000XP and 6000XP store a single bit, so the Modbus PDF's
  2 = GEN can't be stored in any state.
- **Not served on the 18kPV:** it reads 0, and a write is acknowledged but not stored.
- **What it does:** sets the accepted AC input voltage window and how fast the inverter transfers.

| value | text | input window | transfer time (Modbus PDF only) |
|---|---|---|---|
| 0 | `APL` | 90-280 V | 20 ms |
| 1 | `UPS` | 170-280 V | 10 ms |

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 146 | LineMode | enum | 1 | 0 | yes | very high | HMI 0-1; Modbus 0-1 (0) |

- **Served from:** bit 5 of the packed config byte `0x2000c86d`, shared with HR 90 (bits 0-2) and HR 91 (bit 3).
- **Shown as:** `AC Input Range:`, Settings › Application p1/4 row 3, `APL` or `UPS` (both rendered). There is no GEN option.
- **Writes:** 0-1 accepted; anything else gets exception 3. That is structural, not a precondition: the field is one bit wide.
- **Side-effects:** persisted to config flash and pushed to the DSP in the config snapshot over USART3
  ([`docs/08`](../../08-arm-dsp-config-protocol.md)). It governs the AC-input window and transfer timing, and relates to
  generator handling ([`IR077-ACInputType`](IR077-ACInputType.md)).

### Why these ratings

| field | basis |
|---|---|
| HR 146 values 0, 1 | **very high:** HMI + 12000XP manual p.54 (Fig 14.19: `UPS: 170-280`, `APL: 90-280`) + Modbus PDF p.23. The PDF's `LineMode` is the same field in other words. The Monitor Center chapter has it too (§16.2, p.67) |
| HR 146 value 2 | **low:** Modbus PDF only (`2-GEN (90-280V 20ms)`). The HMI's option table has 2 entries and the manual lists no GEN |
| default | **high:** `APL` on a cold boot (HR 146 reads 0), and underlined as the default in the 12000XP manual p.54 |
| transfer time | **medium:** the 12000XP manual p.54 says only that APL switches over more slowly. The HMI shows no time, and the 20/10 ms figures are the Modbus PDF's |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 146 147 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 146 | LineMode | — | — | — | no | n/a (not served) | — |

- **Served from:** nothing; HR 146 reads constant 0. The 12000XP's line-mode setting doesn't exist on this image.
- **Writes:** acknowledged and not stored.
- **Shown as:** nothing: no `51xx` settings VP covers it.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 146 | **n/a (not served):** reads constant 0. The 18kPV manual has no such setting (searched: AC input range, APL, UPS, line mode) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 146 | LineMode | enum | 1 | 0 | yes | very high | LCD 0-1; Modbus 0-1 (0) |

- **Served from:** byte `0x200063bd` (probe `0x1234` → `0x0001`).
- **Shown as:** setting 13 `AC In`: with the register's bit 0 clear the LCD shows `APL`, set it shows `UPS` (`tools/seg6k.py`).
- **Writes** (`tools/write6k.py`): 0-1, the manual's `APL`/`UPS`.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 146 | **very high:** LCD trace (setting 13) + 6000XP manual p.43 (setting 13 `AC In` voltage range, `APL` 90-280 V / `UPS` 170-280 V; it gives no code values) + Modbus PDF |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 146 | LineMode | — | — | — | no | n/a (not served) | — |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 146 | constant 0 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 146 | **n/a (not served):** the register answers a constant and reads no RAM |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 146 LineMode | Modbus PDF p.23 | `LineMode` | 0 APL (90-280 V, 20 ms), 1 UPS (170-280 V, 10 ms), 2 GEN (90-280 V, 20 ms) |
|  | 12000XP HMI | `AC Input Range:` Settings › Application p1/4 | 0 `APL`, 1 `UPS` |
|  | 12000XP manual p.54 | `AC Input Range` (Fig 14.19) | `UPS: 170-280` / `APL: 90-280`, APL default, APL switches over more slowly |
|  | 6000XP LCD | setting 13 `AC In` | bit 0 clear `APL`, set `UPS` |
|  | 6000XP manual p.43 | setting 13 `AC In` | `APL` 90-280 V / `UPS` 170-280 V |
|  | Monitor Center: 12000XP manual §16 p.67; 6000XP manual v1.6.3 p.28 | `AC Input Range` | sets the AC-input voltage range; slower switch-over with APL |

| field | our description vs the Monitor Center |
|---|---|
| HR 146 LineMode | adds: the codes, the 0-1 limit and 18kPV absence (Overview silent) |

### Trace evidence (12000XP)

- **Storage:** a single **bit** — bit 5 of the packed config byte `0x2000c86d` (`0x2000c85c+0x11`), shared with HR 90 (bits 0-2) and HR 91 (bit 3).
- **Modbus end:** HR getter `sub_0801d48c` case 146 returns `ubfx(+0x11, 5, 1)`. The write path in `sub_0801f596` accepts only values `< 2` and `bfi`s them into bit 5; anything else returns exception 3.
- **HMI end:** row drawer `sub_08008a18` reads bit 5 and indexes option table `0x0802ace0` (2 × 6-char strings ` APL `, ` UPS `); edit callback `sub_080089f4` writes the same bit.
- **Render check:** seeded bit 5 = 0 / 1 → Settings › Application p1 `AC Input Range:` shows `APL` / `UPS`.

### Conflicts

- **GEN (value 2):** the Modbus PDF lists it, but no traced image can store it. It was put down as possibly an 18kPV-only
  option, yet the 18kPV image doesn't serve HR 146 at all.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **DSP config-push (T25/T10):** LINE_MODE is packed into config-frame **block 0 @0x1a** (low byte of DSP `0xAD83`, alongside the EPS voltage-select enum and the 60 Hz bit): value `1` (UPS) sets bit `0x20` (GEN=2 is not dongle-writable in the bare boot, so its bit is unconfirmed). Found by resolving the T25 1-value registers; routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`), encoding locked in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md).
- **Write validation (T24/T24b):** the whole-HR sweep
  ([`test_wrsem_sweep.py`](../../../tests/test_wrsem_sweep.py) /
  [`wrsem_expected.py`](../../../tests/wrsem_expected.py)) found the factory accepts
  0/1 but **rejects 2 (GEN) and 3** (exception 3 — not a precondition: the
  field is a single bit, see Provenance above; docs/31 Q11); ours replicates `[0, 1]`, pinned at the host
  level by [`test_settings_validate.c`](../../../tests/test_settings_validate.c).

## History

- The write sweep's refusal of 2 was first put down to a likely GEN precondition. The trace showed the field is one bit wide.
