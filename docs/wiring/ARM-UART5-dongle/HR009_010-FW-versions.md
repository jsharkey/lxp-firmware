# HR 9-10 — firmware versions (per processor)

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 9 b0-7 | Slave Ver | Safety CPU firmware version | Firmware version of the redundant (safety) CPU. **18kPV:** 0 in emulation. | HMI trace |
| HR 9 b8-15 | Com Ver | ARM firmware version | Firmware version of the communication CPU (ARM), a constant of each build. It decides the unit of HR 176. | HMI trace |
| HR 10 b0-7 | Cntl Ver | DSP firmware version | Firmware version of the control CPU (DSP). Screens show it as two hex digits at the end of the version. **12000XP:** Relayed from the DSP by the safety CPU. | HMI trace |
| HR 10 b8-15 | FWVer | Firmware version code | A constant 1 of unknown meaning. No screen shows it. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- **Read-only status, one version byte per processor.** The 12000XP and 6000XP refuse writes (exception 4); the 18kPV
  acknowledges them and stores nothing.
- **HR 10 low (the DSP version) should be shown as two hex digits**, as every panel does (`0x34` → `34`).
- **HR 9 high is a constant of each image:** `0x07` on `ceaa-07xx`, `0x1B` on `FAAB-1Bxx`, `0x12` on `ccaa-xx12xx`.
- **HR 9 high decides how to read HR 176:** its unit changed from W to 0.1 kW at `0x07` (12000XP) and `0x12` (6000XP)
  ([table](HR176_180-power-caps-fans-FunctionEn2.md#hr-176-and-177-by-firmware-version)). Older images serve `0x03`-`0x06` (12000XP) and `0x0D`, `0x10` (6000XP) here.
- **HR 9 low is always 0 on the 12000XP.** The 18kPV and 6000XP serve it from RAM.
- **HR 10 high reads 1 on every model**, and its meaning isn't traced.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 9 b0-7 | Slave Ver | — | — | — | no | n/a (not served) | — |
| HR 9 b8-15 | Com Ver | hex | 1 | 0 | no | medium | read-only (0x7) |
| HR 10 b0-7 | Cntl Ver | — | 1 | 0 | yes | high | read-only (0) |
| HR 10 b8-15 | FWVer | — | 1 | 0 | no | low | read-only (1) |

### Where each register lives

| reg | processor | served from | shown as |
|---|---|---|---|
| HR 9 low | safety CPU (redundant) | constant `0x00`, not populated on the 12000XP | nothing |
| HR 9 high | **this STM32 ARM** (communication) | constant `0x07`, the `07` in `ceaa-07xx` | Settings › Basic `FW: ceaa-07xx`; the `07` there is a separate build constant |
| HR 10 low | TI C2000 **DSP** (control) | USART2 bank byte `+2` (`0x2000ce5e`; bank `0x2000ce5c`) | Settings › Basic `FW:`, last two characters, in hex |
| HR 10 high | — (ARM build code) | constant `0x01` | nothing |

- **HR 10 low is the only version read from another processor at runtime.** The USART2 parser `sub_080241a8` writes it, so
  the DSP's version reaches the dongle the same relayed way as its mode and telemetry: **over USART2 via the safety CPU**,
  not on the direct USART3/DSP link ([`ARM-USART2`](../../wiring/ARM-USART2-safety.md)).
- **HR 9 low = 0** is consistent with this build folding redundancy differently from the 18kPV.
- **Writes** get exception 4 and store nothing.
- **Related warning W008** compares model identity, not these version numbers
  ([details](#w008-compares-model-identity-not-version-numbers)).
- Getter analysis: `fn_ceaa` in [`docs/32`](../../32-firmware-version-registers.md).

### Why these ratings

| field | basis |
|---|---|
| HR 9 low | **n/a (not served):** the getter returns a constant `0x0700`, so the low byte is always 0. Named in the Modbus PDF only |
| HR 9 high | **medium:** HMI `FW: ceaa-07xx` + 12000XP manual p.59 (Fig 14.29) `FW:` + Modbus PDF, but the `07` digit and HR 9 high are separate build constants, not one RAM |
| HR 10 low | **high:** HMI `FW:` last 2 chars + 12000XP manual p.59 (Fig 14.29) `FW:`; the manual names only the whole string, so no Modbus PDF boost |
| HR 10 high | **low:** constant 1; Modbus PDF only, not on the HMI or in the manual |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 9 11` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 9 b0-7 | Slave Ver | — | 1 | 0 | no | medium | read-only (0) |
| HR 9 b8-15 | Com Ver | hex | 1 | 0 | no | medium | read-only (0x1b) |
| HR 10 b0-7 | Cntl Ver | — | 1 | 0 | yes | high | read-only |
| HR 10 b8-15 | FWVer | — | 1 | 0 | no | low | read-only (1) |

### Where each register lives (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 9 low | byte `0x20009b0b` | — | nothing |
| HR 9 high | constant `0x1B` (HR 9 boots as `0x1B00`) | — | nothing linked; the LCD prints its own `1B` constant |
| HR 10 low | u16 `0x20009a0a`, low byte | `514E` low byte, as 2 hex ASCII chars | Device info (p24, p32) `Build version`, the second 4-char text field (VP 514D-514E) |
| HR 10 high | u16 `0x20009a0a`, high byte | — | nothing |

**Writes** to HR 9/10 are acknowledged and not stored. How the panel builds its version string:
[Evidence](#the-18kpvs-version-string).

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 9 low | **medium:** firmware trace + Modbus PDF: served from `0x20009b0b`, reads 0 in emulation; no LCD field. The 18kPV manual has no row for it (searched: version, firmware, build, slave, redundant) |
| HR 9 high | **medium:** LCD Device info › `Build version` chars 5-6 = `1B` + 18kPV manual p.52 `Build version` row; the LCD's `1B` and HR 9 high are separate `0x1B` constants, not one RAM, as with the 12000XP's `07` |
| HR 10 low | **high:** LCD Device info › `Build version` last 2 chars = this byte as hex + 18kPV manual p.52 Device-info figure, read-only `Firmware version` and `Build version` rows; it doesn't split either string per CPU, so no Modbus PDF boost |
| HR 10 high | **low:** high byte of u16 `0x20009a0a`, reads `0x01` in emulation; meaning from the Modbus PDF only; no LCD field, and no row in the 18kPV manual (same search) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 9 b0-7 | Slave Ver | — | 1 | 0 | yes | high | read-only (0) |
| HR 9 b8-15 | Com Ver | hex | 1 | 0 | yes | high | read-only (0x12) |
| HR 10 b0-7 | Cntl Ver | — | 1 | 0 | yes | high | read-only (0) |
| HR 10 b8-15 | FWVer | — | 1 | 0 | no | low | read-only (1) |

### Where each register lives (6000XP)

| reg | served from | 6000XP manual |
|---|---|---|
| HR 9 low | byte `0x20006e0d` | silent |
| HR 9 high | constant `0x12` (probe of `0x20006e0d` with `0x1234` → HR 9 = `0x1234`) | p.37 LCD area 1 cycles the firmware version. `0x12` matches the image's `xx12xx` com code |
| HR 10 low | byte `0x20006a79` | p.37 LCD area 1 cycles the firmware version (whole string; which byte is which is not stated) |
| HR 10 high | 1, whatever `0x20006a79` holds (probe `0x1234` → HR 10 = `0x0134`) | silent |

Emulated boot: HR 9 = `4608` (`0x1200`), HR 10 = `256` (`0x0100`). **Writes** (`tools/write6k.py`): every value is refused
(exception 4: not writable).

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 9 low | Slave Ver | home screen, area 1 information page (Up/Down) firmware version, phase `SOFB`: seeding `0x20006e0d` with `0x31` turns `SOFB 0012` into `SOFB 3112` (this byte, then HR 9 high, in hex); which CPU it is rests on the Modbus PDF |
| HR 9 high | Com Ver | home screen, area 1 information page (Up/Down) firmware version, phase `SOFB`: the last two hex digits show `12`, the value HR 9 high serves (a constant of the image, so not seedable) |
| HR 10 low | Cntl Ver | home screen, area 1 information page (Up/Down) firmware version, phase `SOFC`: seeding `0x20006a79` with `0x31` shows `SOFC 31` (hex); which CPU it is rests on the Modbus PDF |

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 9 low, HR 9 high, HR 10 low | **high:** LCD trace + 6000XP manual p.37, which names only the whole version. Which CPU each byte belongs to rests on the Modbus PDF |
| HR 10 high | **low:** Modbus PDF only; the 6000XP manual is silent |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 9 b0-7 | Slave Ver | — | 1 | 0 | no | low | any value; not stored |
| HR 9 b8-15 | Com Ver | hex | 1 | 0 | no | medium | any value; not stored |
| HR 10 b0-7 | Cntl Ver | — | 1 | 0 | no | low | any value; not stored |
| HR 10 b8-15 | FWVer | — | 1 | 0 | no | low | any value; not stored |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 9 | `0x2000eb78` u8 |
| HR 10 | `0x2000ea1e` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 9 low | **low:** Modbus PDF only; filled from another CPU at run time |
| HR 9 high | **medium:** serves 7, matching the image's own file name (`FCAA-07xx`) |
| HR 10 low, HR 10 high | **low:** Modbus PDF only; filled from another CPU at run time |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 9 b0-7 | Slave Ver | — | 1 | 0 | no | n/a (unused) | read-only (0) |
| HR 9 b8-15 | Com Ver | hex | 1 | 0 | no | medium | read-only (0x16) |
| HR 10 b0-7 | Cntl Ver | — | 1 | 0 | no | n/a (unused) | read-only (0) |
| HR 10 b8-15 | FWVer | — | 1 | 0 | no | low | read-only (1) |

- **HR 9 high is the version to check:** `0x16` on IAAB-16, `0x13` on IAAB-13, `0x11` on IAAB-11. Read it as hex, like the file name. The input registers from IR 555 up
  move between those versions ([which layout a unit has](GB-IR500_599-diagnostics.md#which-layout-a-unit-has)).
- **HR 9 low is a constant 0 and HR 10 low a byte nothing writes.** The GridBOSS has no redundant CPU or DSP image.
- Writes to both registers are acknowledged and ignored.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 9 high | **medium:** a build constant that matches the version in both file names |
| HR 9 low, HR 10 low | **n/a (unused):** a constant, and a byte with no writer |
| HR 10 high | **low:** a constant 1, as on the inverters; meaning not traced |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 9 low Slave Ver | Modbus PDF p.13 | `Slave Ver` | redundant-CPU firmware version, 0-255 |
|  | 6000XP LCD | `SOFB` area 1 firmware page | first two hex digits |
| HR 9 high Com Ver | Modbus PDF p.13 | `Com Ver` | communication-CPU firmware version, 0-255 |
|  | 12000XP HMI | `FW:` Settings › Basic | `ceaa-07xx`: the `07` is this value, from a separate build constant |
|  | 18kPV LCD | `Build version` Device info (p24, p32) | chars 5-6 `1B`, a separate constant equal to this value |
|  | 6000XP LCD | `SOFB` area 1 firmware page | last two hex digits |
| HR 10 low Cntl Ver | Modbus PDF p.13 | `Cntl Ver` | control-CPU firmware version, 0-255 |
|  | 12000XP HMI | `FW:` Settings › Basic | last two characters, in hex |
|  | 18kPV LCD | `Build version` Device info (p24, p32) | last two characters, in hex |
|  | 6000XP LCD | `SOFC` area 1 firmware page | this byte in hex |
| HR 9-10 (whole version) | 12000XP manual p.59 (Fig 14.29) | `FW:` | displays the inverter firmware version, one string |
|  | 18kPV manual p.52 (Device Info figure); LCD Menu Map p.19 | `Firmware version`, `Build version`; `Firmware Version`, `Build Version` | read-only version rows; not split per CPU |
|  | 6000XP manual p.37 | — (LCD area 1) | the area cycles through, among others, the firmware version |
|  | Lux SNA-US 12K manual p.38 (12000XP) | `FW` (Basic page) | the firmware version; `cEaa` = US build, `cFaa` = EU build |
|  | Monitor Center Overview p.19, p.28 | `Firmware version` | shows the inverter's current firmware version |
| HR 10 high FWVer | Modbus PDF p.13 | `FWVer` | firmware version code, 0-255 |
|  | others | — | silent |

| field | our description vs the Monitor Center |
|---|---|
| HR 9 low Slave Ver | narrows: the Overview shows one version string; this is one CPU's byte |
| HR 9 high Com Ver | narrows: as for HR 9 low |
| HR 10 low Cntl Ver | narrows: as for HR 9 low |

The Monitor Center is silent on: HR 10 high FWVer.

### Trace evidence (12000XP)

- **Modbus end:** holding getter `sub_0801d48c` case 9 = `mov r0,#0x700` (constant: high 7, low 0); case 10 = `ldrb [0x2000ce5c+2]` + `0x100` (DSP version byte from the USART2 bank in the low byte, constant 1 in the high byte). Boot reads: HR 9 = `0x0700`, HR 10 = `0x0100`.
- **HMI end:** Settings › Basic `FW:` row = firmware family code (`ceaa`, [HR 7-8](HR007_008-FW-code.md)) + `-` + `07` + the bank byte as hex.
- **Render check:** seeded `0x2000ce5e = 0x34` → `FW: ceaa-0734` (default/blank `ceaa-0700`).

The manual's single `FW` string is the model code, the ARM version and the DSP version joined together. The Modbus PDF
splits it per processor.

### The 18kPV's version string

Device info › `Build version` reads `FAAB-1B1C` on the maintainer's unit (8 characters plus the separator):

| part | VP | source |
|---|---|---|
| `FAAB` | `514B`-`514C` | `0x20000044` |
| `-` | `7003` | LCD-local text |
| `1B` | `514D` | an **immediate `0x1B`**: the settings filler does `movs r0,#0x1b; bl 0x0803a5d4` (number to hex text into `0x20009674`) at `0x08036448`, then copies the two chars |
| `1C` | `514E` | HR 10 low in hex (seed `0x1c` → `1C`, `0xa5c3` → `C3`) |

So the LCD's `1B` is a build constant with the same value as HR 9 high, but a separate one, as on the 12000XP.

**Emulator trap:** with a RAM-wide memory-write hook, Unicorn leaked the IT state from the memcpy tail
(`itt mi; …; bx lr`) into the caller and skipped the `movs r0, #0x1b` at `0x08036448`, so VP `514D` read `86`. That is fixed
in `tools/arm_sim.py`; every run now yields `1B`, and the static code agrees.

### W008 compares model identity, not version numbers

- **Factory:** the classifier (`sub_0801a93a`) case-insensitively compares the **peer identity** that the safety CPU relays in
  its tag-0 record (frame `+0x15..+0x18` → bank `+3..6`) with the model code **"ceaa"**. It sets the "version-OK" bit (health
  word `0x2000d890` **bit 10**) only on a match.
- **Proven both ways on the factory** (T02b, `test_usart2_identity_drives_version_health_bit`): "ceaa" → bit 10 set, "zzzz" →
  bit 10 clear.
- **Open (T06b-adjacent):** in the bare harness the health bit does **not** surface as a WarningCode bit at `STATE+0x9c` (0
  either way), so how it gates into the Modbus WarningCode isn't pinned. See
  [`IR060_063-FaultCode_WarningCode`](IR060_063-FaultCode_WarningCode.md).

### Our firmware

- **T12:** we report our *own* build identity, not the factory constants. On boot HR 9 high is seeded from `OSS_ARM_COMMS_VER`
  and HR 10 high from `OSS_FW_VERSION_CODE` (both `0x01` for now, in the high byte to match the factory layout). HR 9 low stays
  `0x00`.
- **HR 10 low** is a live read-back of the relayed USART2 bank byte (`bank+2`), refreshed each loop in `main.c`, as the
  factory sources it (`test_usart2_dsp_version_reaches_hr10_low`).
- **W008** (`src/safety/safety_cpu.c`): the same case-insensitive compare against the active variant's `model_code` ("ceaa" on
  the 12000XP). It raises W008 (WarningCode bit 8) until the relayed identity matches, then stays **latched** clear, like the
  factory's health bit. Because the factory's gating into the WarningCode is unconfirmed, this is a spec-aligned
  interpretation (`WARN_FW_VERSION_MISMATCH`, `inv/faults.h`), noted in [`docs/31`](../../31-factory-quirks.md) "OSS behaviour
  decisions".

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Write validation (T04):** [`test_settings_validate.py`](../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../tests/settings_contract.py) — these are **read-only**; a dongle write draws Modbus exception 4 (SLAVE_FAILURE) and stores nothing. Host [`test_settings_validate.c`](../../../tests/test_settings_validate.c) covers both HR 9 and HR 10.
- **W008 identity compare + DSP version (T12):** host [`test_w008.c`](../../../tests/test_w008.c) (`make test`) covers the case-insensitive identity match, the latch, and the `bank+2` DSP-version read. Factory oracle: [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_usart2_identity_drives_version_health_bit` (identity → health bit 10, both directions) and `test_usart2_dsp_version_reaches_hr10_low` (relayed DSP version → HR 10 low over Modbus). Ours: [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_w008_tracks_relayed_peer_identity`.

## History

- T02a corrected the USART2 bank base to `0x2000ce5c`, which puts the DSP version at `0x2000ce5e`.
- An earlier 18kPV run read VP `514D` as `86`; that was an emulator bug
  ([details](#the-18kpvs-version-string)).
