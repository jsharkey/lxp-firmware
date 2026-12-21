# HR 9-10 — firmware versions (per processor)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg·byte | field | processor | value in ceaa-07xx |
|---|---|---|---|
| 9 low | Slave/Redundant CPU ver | safety CPU | const `0x00` (not populated on 12000XP) |
| 9 high | Communication CPU ver | **this STM32 ARM** | const `0x07` (the `07` in `ceaa-07xx`) |
| 10 low | Control CPU ver | TI C2000 **DSP** | from USART2 bank `BANK+2` (`0x2000ce5e`; bank base corrected to `0x2000ce5c` in T02a) |
| 10 high | FW version code | — (ARM build code) | const `0x01` |

## Where the data comes from

These live in the *holding* space but are effectively **read-back status**, each a
FW version byte. Traced in the factory image via the holding getter `fn_ceaa`
([`docs/32`](../../32-firmware-version-registers.md)):

- The **only** version read from another processor at runtime is the **Control CPU
  (DSP) version, HR 10 low** — it comes from the **USART2 bank byte +2**, written
  by the USART2 parser `sub_080241a8`. So the DSP's version reaches the dongle the
  same relayed way as its mode/telemetry: **over USART2 via the safety CPU**, not
  on the direct USART3/DSP link. See [`docs/wiring/ARM-USART2`](../../wiring/ARM-USART2-safety.md).
- The redundant-CPU field (HR 9 low) is `0x00` on the 12000XP `ceaa` — consistent
  with that build folding redundancy differently from the 18kPV.

**W008 is a model-IDENTITY compare, not a numeric version compare** (pinned once the
USART2 wire ran — T02b; see [`IR060_063-FaultCode_WarningCode`](IR060_063-FaultCode_WarningCode.md)).
The classifier (`sub_0801a93a`) case-insensitively compares the **peer identity** the
safety CPU relays in its tag-0 record (frame `+0x15..+0x18` → bank `+3..6`) against the
model code **"ceaa"**, and sets the "version-OK" bit (health word `0x2000d890` **bit 10**)
only on a match. A non-matching identity leaves that bit clear. This is proven both
directions on the factory (`test_usart2_identity_drives_version_health_bit`): "ceaa"
→ bit 10 set, "zzzz" → bit 10 clear. **Open (T06b-adjacent):** in the bare harness the
health bit does **not** surface as a WarningCode bit at `STATE+0x9c` (it stays 0 either
way), so how the version-OK bit gates into the Modbus WarningCode is not yet pinned.

**Our firmware (T12).** We report our *own* build identity rather than mimicking the
factory constants: on boot HR 9 high (Communication CPU) is seeded from
`OSS_ARM_COMMS_VER` and HR 10 high (FW version code) from `OSS_FW_VERSION_CODE`
(both `0x01` for now, placed in the high byte to match the factory byte layout). HR 9
low (redundant CPU) stays `0x00`, and **HR 10 low (DSP version) is a live read-back of
the relayed USART2 bank byte** (`bank+2`), refreshed each loop in `main.c` — exactly as
the factory sources it (proven by `test_usart2_dsp_version_reaches_hr10_low`). **W008**
is now implemented (`src/safety/safety_cpu.c`): we run the same case-insensitive
identity compare against the active variant's `model_code` ("ceaa" on the 12000XP) and
raise W008 (WarningCode bit 8) while the relayed identity has not matched, **latched**
clear once it does — mirroring the factory's latched health bit. The factory's own
gating of that bit into the Modbus WarningCode is unconfirmed (see above), so this is a
spec-aligned interpretation (`WARN_FW_VERSION_MISMATCH`, `inv/faults.h`), noted in
[`docs/31`](../../31-factory-quirks.md) "OSS behaviour decisions".

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 9 low | Slave Ver | Redundant-CPU FW version | — | 1 | 0 | no | n/a (not served: constant 0 on ceaa-07xx) | no | medium (firmware trace + Modbus PDF: served from `0x20009b0b`, reads 0 in emulation; no LCD field, 18kPV manual silent) | yes | high (LCD trace: home screen, area 1 information page (Up/Down) firmware version, phase `SOFB`: seeding `0x20006e0d` with `0x31` turns `SOFB 0012` into `SOFB 3112` (this byte, then HR 9 high, in hex); which CPU it is rests on the Modbus PDF; 6000XP manual p.37 LCD area 1 cycles the firmware version; served from byte `0x20006e0d` (probe `0x1234` → `0x1234`); `tools/seg6k.py`; writes (`tools/write6k.py`): every value is refused (exception 4: not writable)) | HMI trace | — | — | — |
| HR 9 high | Com Ver | Communication-CPU (ARM) FW version | — | 1 | 0 | no | medium (HMI `FW: ceaa-07xx` + 12000XP manual p.59 `FW:`, but the `07` digit and HR 9 high are separate build constants, not one RAM) | no | medium (LCD Device info › `Build version` chars 5-6 = `1B` + 18kPV manual p.52 `Build version` row; the LCD's `1B` and HR 9 high are separate `0x1B` constants, not one RAM) | yes | high (LCD trace: home screen, area 1 information page (Up/Down) firmware version, phase `SOFB`: the last two hex digits show `12`, the value HR 9 high serves (a constant of the image, so not seedable); 6000XP manual p.37 LCD area 1 cycles the firmware version; emulated boot value `0x12` matches the image's `xx12xx` com code; served from byte `0x20006e0d` (probe `0x1234` → `0x1234`); `tools/seg6k.py`; writes (`tools/write6k.py`): every value is refused (exception 4: not writable)) | HMI trace | — | — | — |
| HR 10 low | Cntl Ver | Control-CPU (DSP) FW version | — | 1 | 0 (shown as 2 hex digits) | yes | high (HMI `FW:` last 2 chars + 12000XP manual p.59 `FW:`; the manual names only the whole string, so no Modbus PDF boost) | yes | high (LCD Device info › `Build version` last 2 chars = this byte as hex + 18kPV manual p.52 `Build version` row; the manual names only the whole string, so no Modbus PDF boost) | yes | high (LCD trace: home screen, area 1 information page (Up/Down) firmware version, phase `SOFC`: seeding `0x20006a79` with `0x31` shows `SOFC 31` (hex); which CPU it is rests on the Modbus PDF; 6000XP manual p.37 LCD area 1 cycles the firmware version (whole string; which byte is which is not stated); served from byte `0x20006a79` (probe `0x1234` → `0x0134`); `tools/seg6k.py`; writes (`tools/write6k.py`): every value is refused (exception 4: not writable)) | HMI trace | — | — | — |
| HR 10 high | FWVer | FW version code | — | 1 | 0 | no | low (constant 1; Modbus PDF only) | no | low (high byte of u16 `0x20009a0a`, reads `0x01` in emulation; meaning from the Modbus PDF only; no LCD field) | no | low (Modbus PDF only: served from byte `0x20006a79` (probe `0x1234` → `0x0134`); 6000XP manual silent; writes (`tools/write6k.py`): every value is refused (exception 4: not writable)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| HR 9 low Slave Ver | Redundant (safety) CPU firmware version byte, read-only. 12000XP: constant 0 (not served); 18kPV: served, 0 in emulation; 6000XP: shown on the LCD's `SOFB` page. | narrows: the Overview shows one version string; this is one CPU's byte |
| HR 9 high Com Ver | Communication (ARM) CPU firmware version byte, read-only, a build constant: `0x07` on ceaa-07xx, `0x1B` on FAAB-1Bxx, `0x12` on ccaa-xx12xx. The panel prints the same number from its own constant. | narrows: as for HR 9 low |
| HR 10 low Cntl Ver | Control (DSP) CPU firmware version byte, read-only; on the 12000XP relayed from the DSP via the safety CPU. Panels print it as two hex digits at the end of the version string. | narrows: as for HR 9 low |
| HR 10 high FWVer | "FW version code" per the Modbus PDF; a constant 1 on the 12000XP and 18kPV. Meaning not traced; no panel shows it. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Slave Ver (HR 9 low) | name / value | `Slave Ver`, redundant CPU FW version, 0-255 (Modbus PDF p.13) | not shown | not mentioned | low — getter returns constant `0x0700`, low byte always 0 |
| Com Ver (HR 9 high) | name / value | `Com Ver`, communication CPU FW version, 0-255 (Modbus PDF p.13) | `FW: ceaa-07xx` — the `07` matches the constant 7, but the HMI digit is not RAM-linked to the register (both are build constants) | `FW:` "inverter firmware version" (p.59, Fig 14.29) | medium |
| Cntl Ver (HR 10 low) | name / value | `Cntl Ver`, control CPU FW version, 0-255 (Modbus PDF p.13) | last two characters of `FW: ceaa-07`**`xx`**, printed as 2 hex digits | `FW:` (p.59, Fig 14.29) — no per-CPU breakdown | high |
| FWVer (HR 10 high) | name / value | `FWVer`, FW version code, 0-255 (Modbus PDF p.13) | not shown | not mentioned | low — constant 1 |

### Trace evidence

- **Modbus end:** holding getter `sub_0801d48c` case 9 = `mov r0,#0x700` (constant: high 7, low 0); case 10 = `ldrb [0x2000ce5c+2]` + `0x100` (DSP version byte from the USART2 bank in the low byte, constant 1 in the high byte). Boot reads: HR 9 = `0x0700`, HR 10 = `0x0100`.
- **HMI end:** Settings › Basic `FW:` row = model code (`ceaa`, HR 7-8) + `-` + `07` + the bank byte as hex.
- **Render check:** seeded `0x2000ce5e = 0x34` → `FW: ceaa-0734` (default/blank `ceaa-0700`).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 9 11`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 9 | lo: byte `0x20009b0b`; hi: constant `0x1B` | — | — |
| HR 10 | u16 `0x20009a0a` (lo = control-CPU version) | `514E` low byte, as 2 hex ASCII chars | Device info (p24, p32) `Build version`, the second 4-char text field (VP 514D-514E) |

- **The 8-char LCD version string** (Device info › `Build version`, read as `FAAB-1B1C` on the maintainer's unit): VP `514B`-`514C` hold `FAAB` (from `0x20000044`). VP `514D` holds the 2 hex chars of an **immediate `0x1B`**: the settings filler does `movs r0,#0x1b; bl 0x0803a5d4` (number-to-hex text into `0x20009674`) at `0x08036448`, then copies the two chars into the VP. So the LCD's `1B` is a build constant, the same value HR 9 high serves, but a separate constant, as on the 12000XP. VP `514E` holds HR 10's low byte in hex (seed `0x1c` → `1C`, `0xa5c3` → `C3`). The separator between `FAAB` and `1B` is LCD-local text (VP `7003`).
- **Emulator note:** an earlier run read VP `514D` as `86`. That was an emulator bug, now fixed in `tools/arm_sim.py`. With a RAM-wide memory-write hook, Unicorn leaked the IT state from the memcpy tail (`itt mi; …; bx lr`) into the caller, so `movs r0, #0x1b` at `0x08036448` was skipped. Every run now yields `1B`, and the static code agrees.
- **HR 9 hi reads `0x1B`** (boot `0x1B00`), the same value as the LCD's `1B`. Both are constants in this image, so the LCD and the register agree without sharing a RAM: rated **medium**, the same as the 12000XP's `07`.
- **18kPV manual:** the Device-info figure (18kPV manual p.52) lists `Firmware version` and `Build version` rows among the read-only inverter information. It doesn't break either string into per-CPU parts, so it supports HR 10 low only as "part of the build version" (high, no Modbus PDF boost). Slave Ver and FWVer have no row: searched the 18kPV manual for version, firmware, build, slave, redundant.
- Writes to HR 9/10 are acknowledged and not stored.

### Terminology / discrepancies

- The 12000XP manual's single "FW" string is the concatenation of model code, ARM version and DSP version; the Modbus PDF splits it per processor. The ARM part (`07`) comes from the image itself, which is why it is the `07` in `ceaa-07xx`.
- The DSP byte is shown in **hex** (`0x34` → `34`), so a display of HR 10 low wanting HMI parity should format it as 2 hex digits.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Write validation (T04):** [`test_settings_validate.py`](../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../tests/settings_contract.py) — these are **read-only**; a dongle write draws Modbus exception 4 (SLAVE_FAILURE) and stores nothing. Host [`test_settings_validate.c`](../../../tests/test_settings_validate.c) covers both HR 9 and HR 10.
- **W008 identity compare + DSP version (T12):** host [`test_w008.c`](../../../tests/test_w008.c) (`make test`) covers the case-insensitive identity match, the latch, and the `bank+2` DSP-version read. Factory oracle: [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_usart2_identity_drives_version_health_bit` (identity → health bit 10, both directions) and `test_usart2_dsp_version_reaches_hr10_low` (relayed DSP version → HR 10 low over Modbus). Ours: [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_w008_tracks_relayed_peer_identity`.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 9 low | Slave Ver | byte `0x20006e0d` (probe `0x1234` → `0x1234`) | `4608` | silent |
| HR 9 high | Com Ver | byte `0x20006e0d` (probe `0x1234` → `0x1234`) | `4608` | p.37 LCD area 1 cycles the firmware version; emulated boot value `0x12` matches the image's `xx12xx` com code |
| HR 10 low | Cntl Ver | byte `0x20006a79` (probe `0x1234` → `0x0134`) | `256` | p.37 LCD area 1 cycles the firmware version (whole string; which byte is which is not stated) |
| HR 10 high | FWVer | byte `0x20006a79` (probe `0x1234` → `0x0134`) | `256` | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 9 low | Slave Ver | home screen, area 1 information page (Up/Down) firmware version, phase `SOFB`: seeding `0x20006e0d` with `0x31` turns `SOFB 0012` into `SOFB 3112` (this byte, then HR 9 high, in hex); which CPU it is rests on the Modbus PDF |
| HR 9 high | Com Ver | home screen, area 1 information page (Up/Down) firmware version, phase `SOFB`: the last two hex digits show `12`, the value HR 9 high serves (a constant of the image, so not seedable) |
| HR 10 low | Cntl Ver | home screen, area 1 information page (Up/Down) firmware version, phase `SOFC`: seeding `0x20006a79` with `0x31` shows `SOFC 31` (hex); which CPU it is rests on the Modbus PDF |
