# HR 145 — OutputPrioConfig (output priority)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 145 | — | not served | Not served on any model: reads 0. | firmware trace |

## Behavior

- **Not supported on any model.** It reads a constant 0 everywhere, and the 12000XP and 18kPV refuse writes.
- **The enum comes only from the Modbus PDF:** 0 battery first, 1 PV first, 2 AC first (its range is 0-3, with 3 undefined).
- **Priorities are set elsewhere:** the AC First time windows are [HR 152-157](HR152_157-ACFirst-windows.md), and the
  18kPV uses working modes and the Charge first / AC charge windows.
- **HR 145 = 2 (AC first) has nothing to do with `State == 2`** (Programming,
  [`docs/18`](../../18-power-path-relays.md)).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 145 | — | — | — | — | no | n/a (not served) | — |

- **Served from:** nothing. The HR getter `sub_0801d48c` has no case 145, so it falls to the default and returns 0.
- **Shown as:** nothing. The HMI has no output-priority setting. The only related item is the `AC First` time windows
  (Settings › Application p2/4, [HR 152-157](HR152_157-ACFirst-windows.md)).
- **Writes:** 0, 2 and 3 all get exception 2 (`tests/wrsem_expected.py`, [docs/31](../../31-factory-quirks.md)).
- **Not pushed to the DSP:** config block 0 byte `0x1E` is a constant 3 ([details](#dsp-push-byte-0x1e)).

### Why these ratings

| field | basis |
|---|---|
| HR 145 | **n/a (not served):** constant 0, writes refused. The name and values are in the Modbus PDF only (evidence alone: low). The 12000XP manual has no front-panel setting: §14.3 (p.46) says the inverter picks its working mode automatically, and Monitor Center §16.7 (p.72, Fig 16.7) has *working-mode presets* (AC Charge / AC First / Self Consumption), not an output-priority enum |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 145 146 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 145 | — | — | — | — | no | n/a (not served) | — |

HR 145 reads a constant 0 and every write is refused.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 145 | **n/a (not served):** constant 0, writes refused. The 18kPV manual has no output-priority enum either: its priorities are working modes set in the Monitor Center (p.54-59) and the LCD's Charge first / AC charge windows, which are other registers |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 145 | — | — | — | — | no | n/a (not served) | — |

HR 145 reads a constant 0 (no RAM read) and isn't on the segment LCD (`tools/seg6k.py`).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 145 | **n/a (not served):** constant 0 on ccaa-xx12xx |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 145 | — | — | — | — | no | n/a (not served) | — |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 145 | constant 0 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 145 | **n/a (not served):** the register answers a constant and reads no RAM |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 145 OutputPrioConfig | Modbus PDF p.23 | `OutputPrioConfig` | output priority, 0-3: 0 battery first, 1 PV first, 2 AC first |

| field | our description vs the Monitor Center |
|---|---|
| HR 145 OutputPrioConfig | — |

### Trace evidence (12000XP)

- **Modbus end:** no RAM behind the register (`reads=[]`, probe `→ 0x0000`); the write handler `sub_0801f596` rejects it as not writable (exception 2, black-box sweep T24).
- **HMI end:** none. No string in the image contains "Prio", "Output Priority", "Bat First", "PV First" or "SBU". A scan finds only `AC First` (the window page title), `PVChg First Stop Volt/SOC`, and the fault text `OutputVoltHigh`.
- **Where AC-First is decided on this image:** by the AC-First time windows evaluated ARM-side against the RTC (HR 152-157 → IR 126 bit 8), not by a stored priority enum.

### DSP push byte `0x1E`

The ARM → DSP type-1 push over USART3 ([`docs/08`](../../08-arm-dsp-config-protocol.md),
[`docs/10`](../../10-dsp-config-field-map.md), [`ARM-USART3-DSP`](../../wiring/ARM-USART3-DSP/README.md)) carries an output
priority at config block 0 frame offset `0x1E` → DSP `0xADA8`, but not HR 145:

- Emulating the block-0 filler `0x08026830` on `ceaa-07xx_vE_260214.bin` shows the byte is written from an **immediate 3**
  (`movs r2,#3` @`0x080268c6`) with no RAM read. It is 3 at boot and after every HR 90 write tried.
- Our firmware sends the same constant (`src/dsp/dsp_config.c`).
- The DSP does have the enum (`0xADA8 == 2` ⇒ AC First), but the 12000XP ARM never sends 2 there.
- See also [block-00](../ARM-USART3-DSP/block-00-output-priority.md) and
  [hr-controlled-fields](../ARM-USART3-DSP/hr-controlled-fields.md).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 145 (OutputPrioConfig):** [`test_settings_validate.c`](../../../tests/test_settings_validate.c) checks the write is refused (exception 2, matching the factory sweep in [`wrsem_expected.py`](../../../tests/wrsem_expected.py)). [`test_dsp_config.c`](../../../tests/test_dsp_config.c) checks block 0 `0x1e` is the constant 3 whatever HR 145 holds, and [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_ours_matches_factory_absolute` compares that byte ours-vs-factory.
- **Not covered:** our own HMI model (`src/hmi/hmi_model.c`) still offers an `Output Prio` item writing HR 145. The factory HMI has no such item. Left as an our-firmware design choice.

## History

- 2026-12: this file, [block-00](../ARM-USART3-DSP/block-00-output-priority.md) and
  [hr-controlled-fields](../ARM-USART3-DSP/hr-controlled-fields.md) used to say HR 145 is dongle-writable, persisted to
  config flash, stored at `0x2000a343` and pushed as byte `0x1E`. The block-0 emulation disproved it. The `0x2000a343`
  address came from an earlier address map.
- An earlier relay-gating draft confused HR 145 = 2 with `State == 2`; corrected in
  [`docs/18`](../../18-power-path-relays.md).
