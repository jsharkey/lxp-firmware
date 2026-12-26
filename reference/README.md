# Reference images & the 05-vs-07 address convention (read this first)

Analysis in this repo has historically mixed **two** factory ARM "com" images for
the 12000XP, which confuses agents. This is the single source of truth for which
is which. For the full byte-level delta see
[`docs/11-12000xp-revisions.md`](../docs/11-12000xp-revisions.md).

## The committed, canonical image is the **07-series**

| | value |
|---|---|
| file | **`reference/ceaa-07xx_vE_260214.bin`** (converted from `…_ceaa-07xx_vE_260214_Br7k5_2.hex`) |
| md5 (flat .bin) | `fc5b44bd13f6e3494e6f6cd67d70ad38` |
| size | 522 240 bytes |
| layout | **App over a ~20 KB bootloader**; App vectors at **`0x08005000`** |
| loaded in the emulator at | base `0x08000000` (so file offset `0x5000` = App `0x08005000`) |

**Whenever a doc, test, or tool says "the factory image" / "the image we test
against" without qualification, it means this 07 image.** All `tests/` factory
oracles default to it.

## The 05-series is historical / comparison only (NOT committed)

| | value |
|---|---|
| name | `ceaa-05xx_com_vE_250325.bin` (lives in the private `lxp-factory`, not here) |
| layout | **bootloader + App in one file** (244 080 bytes present): bootloader vectors at `0x08000000`, App vectors at **`0x08005000`** (SP `0x2000ae70`, reset `0x0802efb9`). ⚠️ Earlier docs called this "monolithic, App at `0x08000000`"; corrected in [`docs/54`](../docs/54-luxpower-vs-eg4-firmware.md) §5 |
| used by | `docs/11` (the 05↔07 delta), `docs/36`/`docs/37` (05-era energy/RTC decode), `tools/emu_acfirst.py` / `tools/emu_gpio_acfirst.py` (05 experiments) |

An address found in the 05 image does **not** transfer to the 07 image, and vice
versa — the base and RAM layout both moved.

> **Naming rule:** never write `com_flat.bin`. It was a generic flat-bin name
> reused across the 05→07 switch and is the root of most of the confusion. Name
> the actual image (`ceaa-07xx_vE_260214.bin` or `ceaa-05xx_com_vE_250325.bin`).

## The 18kPV reference image (FAAB-1Bxx)

| | value |
|---|---|
| file | **`reference/FAAB-1Bxx_20240528_App.bin`** (converted from the private `lxp-factory/18kpv/FAAB-1Bxx_20240528_App.hex`) |
| md5 (flat .bin) | `b1ef44e018c474dcdacbb080c4f33dcb` |
| size | 260 096 bytes (flat from `0x08000000`; 208 896 present) |
| layout | **App over a ~50 KB bootloader**; App vectors at **`0x0800C800`**, top `0x0803F800` |
| why this one | App `1B` = the com version on the maintainer's unit (display **FAAB-1B1C**, DSP/param `1C`) |
| used by | [`docs/49`](../docs/49-18kpv-dwin-hmi.md), the `### 18kPV` sections of `docs/wiring/ARM-UART5-dongle/`, `tools/reg_ram_trace.py` (18kPV bank mode), `tools/dwin_vp_trace.py` |

The 18kPV's HMI is a separate DWIN LCD whose own files (`LCD_HMI/*`, read by
`tools/dgus.py`) also live only in `lxp-factory`. **No 18kPV address transfers to
the 12000XP or back.** Tag every 18kPV address with the image.

### Newer image: FAAB-2727 (FlexBOSS21 and 18kPV)

Three images, fetched from EG4's local-update list (records 252-254) on 2026-12-23. The flat files are ours, padded with `0xFF`.

| file | md5 (flat .bin) | what |
|---|---|---|
| `reference/FAAB-27xx_20260330_App.bin` | `49f19a27014d74ca56d768daf1b03c87` | ARM com. App vectors at **`0x08010000`**, flat from `0x08000000` |
| `reference/DSP075_FAAB-xx27_Para075_20260330.bin` | `261d9fea6904825dabda00a2220970b8` | C28x DSP, word base `0x80000`. Words are byte-swapped in the file: swap each pair before importing. Only the mode logic and telemetry page 5 have been read (docs/69, IR 6) |
| `reference/DSP375_fAAB-xx27_Para375_20260330.bin` | `8fa1f21cda731d682e76af14ff119685` | C28x DSP, word base `0x80000`. Words are byte-swapped in the file: swap each pair before importing. Only the mode logic and telemetry page 5 have been read (docs/69, IR 6) |

The server also sends a `crc32`, but no common CRC-32 variant reproduces it, so it wasn't used as a check. No `FAAB-1Bxx` address
transfers to this image. Used by [`docs/69`](../docs/69-flexboss21-faab-2727.md) and `tools/reg_ram_trace.py`.

## The 6000XP reference image (ccaa-xx12xx)

| | value |
|---|---|
| file | **`reference/ccaa-xx12xx_comm_250806.bin`** (converted from the private `lxp-factory/6000xp/ccaa-xx12xx_comm_250806.hex`) |
| md5 (flat .bin) | `b7935ab74339cdff8e984a276c377974` |
| size | 260 096 bytes (flat from `0x08000000`; 199 036 present) |
| layout | **bootloader + App in one image**: a small bootloader's vectors at `0x08000000` (SP `0x200008d0`, reset `0x080028f5`) and the App's at **`0x08005000`** (SP `0x20007928`, reset `0x08028f0d`); top `0x0803F7FF`. Run the App with VTOR = `0x08005000` (`tools/seg6k.py`) |
| why this one | the com image of the `ccaa-1C1212` firmware triple (MPPT `CBAA-1C`, DSP `CCAA-xxxx12`) in `lxp-factory/6000xp/` |
| used by | the `6000XP` columns and `### 6000XP serving` sections of `docs/wiring/ARM-UART5-dongle/`, `tools/reg_ram_trace.py` (6000XP mode: IR getter `sub_08035088`, HR getter `sub_0803468c`, handler `sub_0803604c`), `tools/seg6k.py` (segment-LCD emulation) |

### Second 6000XP image (ccaa-xx15xx, static use only)

| | value |
|---|---|
| file | `reference/ccaa-xx15xx_260519.bin` (`tools/hex2bin.py` from the private `lxp-factory/6000xp/ccaa-xx15xx_260519.hex`) |
| md5 (flat .bin) | `7b15dc80e4a568991a52e581d126bdfb` |
| why | the com image of the newer `ccaa-1E1515` triple (DSP `CCAA-xxxx15`) |
| used by | the HR 59-62 / block-8 trace in [`grid-protection`](../docs/wiring/ARM-UART5-dongle/topics/grid-protection.md#hr-59-62-never-used-on-either-model) (static: settings base `0x20009df8`, HR getter `0x08036750`, block-8 staging `0x08020ee4`). No emulator harness targets it yet |

**No 6000XP address transfers to the 12000XP or back**, even though the code is a
close sibling ([`docs/12`](../docs/12-6000xp.md)). Tag every 6000XP address with the image.

## The XR 60 image (FCAA-07xx)

| | value |
|---|---|
| file | `reference/FCAA-07xx_M3_App_20260713.bin` (`tools/hex2bin.py` from the private `lxp-factory/xr60/FCAA-07xx_M3_App_20260713.hex`) |
| md5 (flat .bin) | `e21bec8080e6ba19fc9b4db569d21e96` |
| layout | App vectors at **`0x0800C800`**, top `0x0807F800` |
| used by | [`docs/58`](../docs/58-xr60-modbus-feasibility.md), [`docs/59`](../docs/59-xr60-firmware-findings.md), [`docs/60`](../docs/60-xr60-dsp-and-per-pack.md), [`docs/61`](../docs/61-xr60-dsp-emulator.md), [`docs/63`](../docs/63-xr60-settings-traced.md), `tools/reg_ram_trace.py` (bank mode), `tools/xr60_trace.py`, `tools/write6k.py --xr60` |

## Our own open firmware

Our rebuild is a **monolithic image at `0x08000000`** (`ldscripts/stm32f103ve.ld`
`ORIGIN = 0x08000000`; `SCB->VTOR = inv_variant()->vector_addr`, which is
`0x08000000` for the 12000XP variant). So the 12000XP variant descriptor's
`0x08000000` / monolithic is correct **for our build** — it is *not* describing a factory
App base (05 and 07 factory Apps both sit at `0x08005000`, see [`docs/54`](../docs/54-luxpower-vs-eg4-firmware.md) §5).

## Key address deltas 05 → 07 (verified where tests cover them)

| thing | 05-series | 07-series (committed) |
|---|---|---|
| App vector base | `0x08000000` | `0x08005000` |
| settings / slot-config buffer | `0x20009854` (+offset) | `0x2000c85c` (+offset) — AC-First `+0x64`, AC-charge `+0x3a` |
| RTC calendar | `0x2000a718` | `0x2000d850` |
| AC-First evaluator → status bit | `0x0801ece8` → `0x2000a758` bit 24 | `0x080352d0` → `0x2000d890` bit 24 |
| AC-charge evaluator → verdict | (combined `sub_0801ed28` → bytes `0x2000aa5f/60/61`) | `0x08034590` → mask `0x2000dbb7` |
| USART2 telemetry bank | `0x20009e54` | `0x2000ce5c` (the 07 bank with 22 refs; `0x20009e54` has zero on 07) |

These are what `tests/timewindow_contract.py` (`ceaa05`/`ceaa07` profiles) and the
`tests/` factory oracles encode; the 07 rows are exercised green against the
committed image.

> ⚠️ **Known unresolved ambiguity — `0x20009854`.** Besides being the 05 settings
> base, `0x20009854` is also cited in *07-scoped* docs as a "settings store" /
> "DSP-push source struct" read by 07 handlers (`sub_0802afe2`, `sub_08024dfc` —
> see [`docs/wiring/ARM-USART3-DSP/field-provenance.md`](../docs/wiring/ARM-USART3-DSP/field-provenance.md)).
> Whether that is a genuine distinct 07 struct or a stale-05 carry-over is **not
> yet verified** — treat `0x20009854` in a 07 context with suspicion until an
> emulation pins it. The time-window/config evaluators definitively use
> `0x2000c85c` on 07.

## The committed `reference/` analysis artifacts

`symbols.csv`, `symbols_named.csv`, `callgraph.txt`, `strings_xref.csv`,
`func_string_xref.csv`, `string_catalog.txt`, `dispatch_tables.txt`,
`ghidra_rename.py` — all regenerated from the **07** image (App `0x08005000`).
