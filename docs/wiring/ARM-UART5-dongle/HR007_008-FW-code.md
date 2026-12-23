# HR 7-8 — firmware family code

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 7/8 | FWCode[0..3] | Firmware family | Four ASCII characters, two per register, the first in the low byte. It is the part of the firmware version before the dash. The name is ours. **12000XP:** ceaa. **18kPV:** FAAB. **6000XP:** ccaa. **GridBOSS:** IAAB. | HMI trace |

## Behavior

- **Encoding, all models:** four ASCII characters, two per register, the first in the **low** byte of HR 7, like the
  [serial number](HR002_006-SN.md). `ceaa` → HR 7 = `0x6563`, HR 8 = `0x6161`.
- **The field name is ours.** The Modbus PDF leaves both registers blank (p.13).
- **Read-only.** The 6000XP refuses writes (exception 4); the 18kPV acknowledges them and stores nothing.
- **Whole version string:** this code, `-`, then bytes of [HR 9-10](HR009_010-FW-versions.md):

  | model | after the dash | example |
  |---|---|---|
  | 12000XP | HR 9 high, HR 10 low | `ceaa-0202` (real unit, dongle capture) |
  | 18kPV | HR 9 high, HR 10 low | `FAAB-1B1C` (the maintainer's unit) |
  | 6000XP | never drawn as one string: pages `SOFA` (this code), `SOFB` (HR 9 low, HR 9 high), `SOFC` (HR 10 low) | `SOFAccaa` / `SOFB0012` / `SOFC00` (emulated boot) |

  Each byte is two hex digits. On the 12000XP and 18kPV the panel prints its own build constant for the HR 9 high part, with
  the same value as the register.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 7/8 | FWCode[0..3] | ASCII | — | — | yes | high | read-only |

- **Served from:** the flash constant at `0x0803f7f8`.
- **Shown as:** `FW:` Settings › Basic, the four characters before the dash.

### Why these ratings

| field | basis |
|---|---|
| HR 7-8 | **high:** HMI `FW:`, drawn from the same flash constant the register serves + 12000XP manual p.59 (Fig 14.29) `FW:`, which names only the whole string. The Modbus PDF is silent |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 7 9` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 7/8 | FWCode[0..3] | ASCII | — | — | yes | high | read-only |

### Where each register lives (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 7 | bytes `0x20000044`-`0x20000045` | `514B` (byte-swapped), also `5133` | Device info (p24, p32) `Build version`, chars 1-2 |
| HR 8 | bytes `0x20000046`-`0x20000047` | `514C` | Device info (p24, p32) `Build version`, chars 3-4 |

- **A second copy** at `0x2000003c` is served, and shown, instead while the flag byte `0x20009b0c` is 1 (static:
  `0x0803abfe`). Both hold `FAAB` after an emulated boot, with the flag 0. What sets the flag on a real unit isn't traced.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 7-8 | **high:** LCD Device info › `Build version` first 4 chars, same-RAM proof + 18kPV manual p.52 Device-info figure `Build version`, which doesn't split the string. The Modbus PDF is silent |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 7/8 | FWCode[0..3] | ASCII | — | — | yes | high | read-only |

- **Served from:** the flash constant at `0x08028f44`.
- **LCD trace** (`tools/seg6k.py`): home screen, area 1 information page (Up/Down), firmware version, phase `SOFA`: `SOFAccaa`.
  The register and the LCD load the same constant, so it can't be seeded.
- **Writes** (`tools/write6k.py`): every value is refused (exception 4: not writable).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 7-8 | **high:** LCD trace (`SOFA`), the same flash constant the register serves + 6000XP manual p.37, which names only the whole version. The Modbus PDF is silent |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 7/8 | FWCode[0..3] | ASCII | — | — | no | medium | any value; not stored |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 7-8 | `0x2000eb79` u8, `0x20000084` u8, `0x20000085` u8; `0x20000086` u8, `0x20000087` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 7-8 | **medium:** serves `FCAA`, the family code in the image's own file name |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis, plus readings from other owners' units where a basis says so ([live-report rule](provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)). Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 7/8 | FWCode[0..3] | ASCII | — | — | no | high | read-only |

- **Reads `IAAB`** (HR 7 = `0x4149`, HR 8 = `0x4241`). This is the simplest way to tell a GridBOSS from an inverter.
- **Writes are acknowledged and change nothing**, on every one of 47 test values.
- The code can also serve a second string, chosen by a flag (`0x2000B79E`) that nothing sets.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| FWCode | **high:** read in emulation from both images, and it matches the family code in the vendor's file names. On a real IAAB-1600 it decodes to the code the site shows ([pylxpweb live report](https://github.com/joyfulhouse/pylxpweb/blob/f634bdfde672148efedb9ddfd77592e66db04430/docs/registers/live/REPORT.md); [live-report rule](provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)) |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 7-8 FWCode[0..3] | Modbus PDF p.13 | — | both registers are listed with no name |
|  | 12000XP HMI | `FW:` Settings › Basic | the four characters before the dash |
|  | 12000XP manual p.59 (Fig 14.29) | `FW:` | displays the inverter firmware version, one string |
|  | 18kPV LCD | `Build version` Device info (p24, p32) | chars 1-4 |
|  | 18kPV manual p.52 (Device Info figure); LCD Menu Map p.19 | `Build version`; `Build Version` | read-only version row |
|  | 6000XP LCD | `SOFA` area 1 firmware page | the four characters |
|  | 6000XP manual p.37 | — (LCD area 1) | the area cycles through, among others, the firmware version |
|  | Lux SNA-US 12K manual p.38 (12000XP) | `FW` (Basic page) | the firmware version; `cEaa` = US build, `cFaa` = EU build |
|  | Monitor Center Overview p.19, p.28 | `Firmware version` | shows the inverter's current firmware version |

| field | our description vs the Monitor Center |
|---|---|
| HR 7-8 FWCode[0..3] | narrows: the Overview shows one version string; this is its first part |

### Trace evidence

- **12000XP:** the holding getter `sub_0801d48c` (`0x0801d8ee`) and the HMI's Settings › Basic drawing code (`0x0800748c`)
  both load `0x0803f7f8`. Emulated reads: HR 7 = `0x6563`, HR 8 = `0x6161`. A real unit's dongle capture reads the same.
- **6000XP:** the getter (`0x08034ac6`) and the code at `0x0800db62`, in the LCD information pages' range, both load `0x08028f44`.
  Emulated reads: HR 7 = `0x6363`, HR 8 = `0x6161`.
- **18kPV:** emulated reads: HR 7 = `0x4146`, HR 8 = `0x4241`.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- No test asserts these values yet. The register sweep lists HR 7 as a known difference in
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py).

## History

- No rating change or correction recorded.
- 2026-12, GridBOSS: medium to high on another owner's live readings.
