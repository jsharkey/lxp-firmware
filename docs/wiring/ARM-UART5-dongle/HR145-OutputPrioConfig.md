# HR 145 — OutputPrioConfig (output priority)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | values |
|---|---|---|
| HR 145 | OutputPrioConfig | 0 bat-first, 1 PV-first, 2 AC-first (Modbus PDF only; **reads constant 0 and is not writable on ceaa-07xx**) |

## Side-effects of writing

**Pushed to the DSP — this is one of the few config bytes whose DSP offset is
pinned.** Output priority lands at **frame offset `0x1E`** of config block 0 in the
ARM→DSP type-1 push over USART3
([`docs/08`](../../08-arm-dsp-config-protocol.md)/[`docs/10`](../../10-dsp-config-field-map.md),
[`docs/wiring/ARM-USART3`](../../wiring/ARM-USART3-DSP/README.md)). Persisted to config flash and
forwarded to the DSP, which enacts the priority.

> **Caveat (ceaa-07xx trace):** on the current 12000XP flat image the factory
> getter serves no RAM for HR 145 (constant 0) and dongle writes return exception 2,
> and the DSP push byte it was thought to feed is a constant 3, so the chain above
> does not exist on the factory ARM. See *Provenance & confidence*.

## Nuance

The value `2` here = **AC-first output priority**. Unrelated to `State == 2`
(Programming) — an earlier relay-gating draft confused the two; corrected in
[`docs/18`](../../18-power-path-relays.md). The AC-First *time windows* (when AC-first
applies) are separate — [`HR152_157-ACFirst-windows`](HR152_157-ACFirst-windows.md).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 145 | OutputPrioConfig | Output priority | — (enum) | 1 | 0 | no | n/a (not served on 12000XP: reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

Enum `0` battery first, `1` PV first, `2` AC first: **Modbus PDF only**. No value was rendered or can be: the 12000XP HMI has no output-priority setting.

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 145 OutputPrioConfig | Modbus PDF p.23 | `OutputPrioConfig` | output priority, 0-3: 0 battery first, 1 PV first, 2 AC first |

| field | description | vs Monitor Center |
|---|---|---|
| HR 145 OutputPrioConfig | not served on any model; Modbus PDF meaning: output-priority enum (0 battery first, 1 PV first, 2 AC first). Priorities are set instead through working modes and the AC-first / charge-first windows, which are other registers. | — |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| OutputPrioConfig (HR 145) | name | `OutputPrioConfig` (Modbus PDF p.23) | **not on any screen.** No string in the image contains "Prio", "Output Priority", "Bat First", "PV First" or "SBU". The only related HMI item is the `AC First` time windows (Settings › Application p2/4, [HR152-157](HR152_157-ACFirst-windows.md)) | no front-panel setting. §14.3 (12000XP manual p.46) says the inverter picks its working mode automatically. Monitor Center §16.7 (12000XP manual p.72, Fig 16.7) has *working-mode presets* (AC Charge / AC First / Self Consumption), not an output-priority enum | low |
|  | values / enum | range `0-3`; `0-bat first 1-PV first 2-AC first` (3 undefined) | — | — | low (Modbus PDF only) |
|  | served? | — | HR getter `sub_0801d48c` has **no case 145**: falls to the default and returns 0 (`reg_ram_trace`: `reads=[]`). Write sweep: 0, 2, 3 all **exception 2** (`tests/wrsem_expected.py`, docs/31) | — | low: reads constant 0 on ceaa-07xx |

### Trace evidence

- **Modbus end:** no RAM behind the register (`reads=[]`, probe `→ 0x0000`); the write handler `sub_0801f596` rejects it as not writable (exception 2, black-box sweep T24).
- **HMI end:** none. A string scan of the image finds only `AC First` (the window page title), `PVChg First Stop Volt/SOC`, and the fault text `OutputVoltHigh`.
- **Where AC-First is decided on this image:** by the AC-First time windows evaluated ARM-side against the RTC (HR 152-157 → IR 126 bit 8), not by a stored priority enum.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 145 146 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 145 reads constant 0 and every write is refused on FAAB-1Bxx. The 18kPV manual has no output-priority enum either: its priorities are working modes set in the Monitor Center (18kPV manual p.54-59) and the LCD's Charge first / AC charge windows, which are other registers.

### Terminology / discrepancies

- **Resolved (2026-12): the DSP push does not carry HR 145.** [block-00](../ARM-USART3-DSP/block-00-output-priority.md) and [hr-controlled-fields](../ARM-USART3-DSP/hr-controlled-fields.md) used to say that HR 145 is dongle-writable, is stored at `0x2000a343` and feeds push byte `0x1E` → DSP `0xADA8`. Emulating the block-0 filler `0x08026830` on `ceaa-07xx_vE_260214.bin` shows frame `0x1E` is written from an **immediate 3** (`movs r2,#3` @`0x080268c6`) with no RAM read. That is 3 at boot and after every HR 90 write tried. Those docs now carry the correction, and our firmware sends the same constant (`src/dsp/dsp_config.c`). The `0x2000a343` address came from an earlier address map. The DSP enum (`0xADA8 == 2` ⇒ AC First) is unchanged, but the 12000XP ARM never sends 2 there.
- The "Nuance" section above describes **our** firmware's design and the DSP enum. For the 12000XP factory dongle interface, treat HR 145 as unsupported (always 0).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 145 (OutputPrioConfig):** [`test_settings_validate.c`](../../../tests/test_settings_validate.c) checks the write is refused (exception 2, matching the factory sweep in [`wrsem_expected.py`](../../../tests/wrsem_expected.py)). [`test_dsp_config.c`](../../../tests/test_dsp_config.c) checks block 0 `0x1e` is the constant 3 whatever HR 145 holds, and [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_ours_matches_factory_absolute` compares that byte ours-vs-factory.
- **Not covered:** our own HMI model (`src/hmi/hmi_model.c`) still offers an `Output Prio` item writing HR 145. The factory HMI has no such item. Left as an our-firmware design choice.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 145 | OutputPrioConfig | not served (constant, no RAM read) | `0` | silent |
