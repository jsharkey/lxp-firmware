# HR 25-62 — grid-code protection + reactive

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

Large block (set per grid code). Groups:

- **25-28** GridVolt/FreqConnLow/High — allowed grid connection V/F range.
- **29-41** GridVoltLimit1/2/3 Low/High + times, GridVoltMovAvgHigh — over/under-
  voltage protection points & times (levels 1-3).
- **42-53** GridFreqLimit1/2/3 Low/High + times — over/under-frequency protection.
- **54-58** MaxQPercentForQV, V1L/V2L/V1H/V2H — Q(V) curve points.
- **59** ReactivePowerCMDType (0-7), **60** ActivePowerPercentCMD (%),
  **61** ReactivePowerPercentCMD (%), **62** PFCMD (0.001).

Units/ranges "according to grid regulation"; see spec pages 15-17 for each.

## Side-effects of writing

**Grid-protection & reactive-power configuration for the DSP.** These define the
protection curves the real-time power FSM enforces, so they are persisted to
config flash and pushed to the DSP in the config snapshot over USART3
([`docs/08`](../../08-arm-dsp-config-protocol.md)/[`docs/10`](../../10-dsp-config-field-map.md)).
The ARM stores/forwards them; the DSP acts on them. Related reactive-curve
lock-in/out params are HR 92-97 (index-only). **Open:** per-field offsets in the
DSP config block (the field-level map in [`docs/10`](../../10-dsp-config-field-map.md)
is still being completed).

> **Correction (ceaa-07xx trace):** six registers in this block have **no RAM
> behind them** on the 07 image and serve constant 0: **HR 41**
> (GridVoltMovAvgHigh) and **HR 54-58** (MaxQPercentForQV, V1L, V2L, V1H, V2H —
> the Q(V) curve points). The writer has no case for them either. Everything else
> (HR 25-40, 42-53, 59-62) is real RAM in the block `0x2000cd5c..0x2000cd9f`.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image).

None of these registers is on the factory 12000XP HMI: no Settings or Data field,
no label string, and no HMI function reads the RAM. Nor are they in the manual:
the LCD §14 and Monitor Center §16 (pp.65-72) have no grid-protection,
connect-range, Q(V) or PF setting. The only related manual text is the fault list's
"AC voltage out of range" / "AC frequency out of range" (p.75), which is a
consequence of these limits, not their definition. So **nothing here is traced**.
Name and unit come from the PDF (p.15-17). Where the factory writer's bounds or
defaults only make sense at the PDF scale, scale/range is rated *medium*
(firmware + PDF).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 25 | GridVoltConnLow | grid-connect voltage range, low | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 26 | GridVoltConnHigh | grid-connect voltage range, high | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 27 | GridFreqConnLow | grid-connect frequency range, low | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 28 | GridFreqConnHigh | grid-connect frequency range, high | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 29 | GridVoltLimit1Low | grid UV level 1 trip point | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 30 | GridVoltLimit1High | grid OV level 1 trip point | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 31 | GridVoltLimit1LowTime | grid UV level 1 trip time | main period (PDF; real unit unknown) | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 32 | GridVoltLimit1HighTime | grid OV level 1 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 33 | GridVoltLimit2Low | grid UV level 2 trip point | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 34 | GridVoltLimit2High | grid OV level 2 trip point | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 35 | GridVoltLimit2LowTime | grid UV level 2 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 36 | GridVoltLimit2HighTime | grid OV level 2 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 37 | GridVoltLimit3Low | grid UV level 3 trip point | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 38 | GridVoltLimit3High | grid OV level 3 trip point | V | 0.1 | 1 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 39 | GridVoltLimit3LowTime | grid UV level 3 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 40 | GridVoltLimit3HighTime | grid OV level 3 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 41 | GridVoltMovAvgHigh | sliding-average OV point | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 42 | GridFreqLimit1Low | grid UF level 1 trip point | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 43 | GridFreqLimit1High | grid OF level 1 trip point | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 44 | GridFreqLimit1LowTime | grid UF level 1 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 45 | GridFreqLimit1HighTime | grid OF level 1 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 46 | GridFreqLimit2Low | grid UF level 2 trip point | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 47 | GridFreqLimit2High | grid OF level 2 trip point | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 48 | GridFreqLimit2LowTime | grid UF level 2 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 49 | GridFreqLimit2HighTime | grid OF level 2 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 50 | GridFreqLimit3Low | grid UF level 3 trip point | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 51 | GridFreqLimit3High | grid OF level 3 trip point | Hz | 0.01 | 2 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 52 | GridFreqLimit3LowTime | grid UF level 3 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 53 | GridFreqLimit3HighTime | grid OF level 3 trip time | main period | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 54 | MaxQPercentForQV | Q(V) max reactive power | % | 1 | 0 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 55 | V1L | Q(V) curve undervoltage 1 | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 56 | V2L | Q(V) curve undervoltage 2 | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 57 | V1H | Q(V) curve overvoltage 1 | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 58 | V2H | Q(V) curve overvoltage 2 | V | 0.1 | 1 | no | low | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 59 | ReactivePowerCMDType | reactive-power command mode | enum | — | — | no | conflict (value 7); 0-6 medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 60 | ActivePowerPercentCMD | active-power limit | % | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 61 | ReactivePowerPercentCMD | reactive-power setpoint | % | 1 | 0 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 62 | PFCMD | power-factor setpoint | — (PF) | 0.001 | 3 | no | medium | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |

HR 41 and HR 54-58 **read constant 0 on ceaa-07xx** (not served, `reads=[]`).

### Per-source detail

Manual and HMI columns are the same for every row (manual: not mentioned; HMI:
no screen, no RAM reader), so each row shows only what differs. "fw bounds" =
the factory writer's accept window. Out-of-window writes get exception 3.
"dflt B" = the bare-boot value, the default set in use when the HR 0 low-byte
selector ≠ 8. "dflt A" = the other default set. Both are `sub_08012f06`.

| field(s) | attribute | protocol PDF (p.15-17) | firmware (Modbus end) | rating |
|---|---|---|---|---|
| HR 25/29/33/37 — `*Low` voltage points (connect-low, UV1-3) | name | `GridVoltConnLow`, `GridVoltLimit{1,2,3}Low`: grid-connect low / UV level n trip point | distinct u16 each (`cd98`, `cd6c`, `cd6e`, `cd70`) | low (PDF only) |
|  | unit / scale / range | 0.1 V, "per grid regulation" | fw bounds **0-2299** (< 230.0 V); dflt B 1955 / 1955 / 1150 / 0; dflt A 1955 / 1955 / 345 / 0 | medium — bounds are 0.1 V-scale and sit below nominal, as a low limit should |
| HR 26/30/34/38 — `*High` voltage points (connect-high, OV1-3) | name | `GridVoltConnHigh`, `GridVoltLimit{1,2,3}High` | u16 `cd96`, `cd66`, `cd68`, `cd6a` | low |
|  | unit / scale / range | 0.1 V, per grid regulation | fw bounds **2301-2999** (230.1-299.9 V); dflt (A = B) 2530 / 2530 / 2645 / 2760 | medium |
| HR 27/42/46/50 — `*Low` frequency points (connect-low, UF1-3) | name | `GridFreqConnLow`, `GridFreqLimit{1,2,3}Low` | u16 `cd9c`, `cd84`, `cd86`, `cd88` | low |
|  | unit / scale / range | 0.01 Hz, per grid regulation | fw bounds **4501-5999** (45.01-59.99 Hz); dflt B 4700 / 4700 / 0 / 0; dflt A 4990 / 4980 / 4750 / 0 | medium |
| HR 28/43/47/51 — `*High` frequency points (connect-high, OF1-3) | name | `GridFreqConnHigh`, `GridFreqLimit{1,2,3}High` | u16 `cd9a`, `cd7e`, `cd80`, `cd82` | low |
|  | unit / scale / range | 0.01 Hz, per grid regulation | fw bounds **5001-6499** (50.01-64.99 Hz); dflt B 5050 / 5200 / 0 / 0; dflt A 5010 / 5020 / 5150 / 0 | medium |
| HR 31/32/35/36/39/40 — voltage trip times (UV/OV 1-3) | name | `GridVoltLimit{1,2,3}{Low,High}Time` | u16 `cd78`, `cd72`, `cd7a`, `cd74`, `cd7c`, `cd76`; **no bounds check** (any u16 accepted) | low |
|  | unit / scale / range | "main period" (unit not defined in the PDF) | dflt B 500 / 2000 / 10 / 100 / 0 / 8; dflt A 75 / 100 / 10 / 10 / 0 / 8 | low — unit unproven |
| HR 44/45/48/49/52/53 — frequency trip times (UF/OF 1-3) | name | `GridFreqLimit{1,2,3}{Low,High}Time` | u16 `cd90`, `cd8a`, `cd92`, `cd8c`, `cd94`, `cd8e`; no bounds check | low |
|  | unit / scale / range | "main period" | dflt B 10 / 215 / 0 / 0 / 0 / 0; dflt A 5 / 5 / 5 / 5 / 0 / 0 | low |
| GridVoltMovAvgHigh (HR 41) | all | `GridVoltMovAvgHigh`, 0.1 V, sliding-average OV point (p.16) | **not served** — getter `reads=[]`, constant 0; no writer case between HR 40's and HR 42's | low (constant 0 on ceaa-07xx) |
| MaxQPercentForQV, V1L, V2L, V1H, V2H (HR 54-58) | all | %, 0.1 V ×4, Q(V) curve points (p.17) | **not served** — `reads=[]`, constant 0; no writer case between HR 53's and HR 59's | low (constant 0 on ceaa-07xx) |
| ReactivePowerCMDType (HR 59) | name | `ReactivePowerCMDType` (p.17) | u8 `cd63` | low |
|  | values / enum | 0 unity PF, 1 fixed PF, 2 default PF curve (US: Q(P)), 3 custom PF curve, 4 capacitive Q %, 5 inductive Q %, 6 Q(V) curve, 7 Q(V) dynamic | fw bounds **0-6**; sanitizer: stored ≥7 → 0; default 0. Black-box: `59:7` reject:3 ([docs/31 Q11](../../31-factory-quirks.md)) | 0-6: medium (fw window + PDF); **7 = conflict** (PDF lists it, factory rejects it). Option meanings: low (PDF only — no HMI text to render) |
| ActivePowerPercentCMD (HR 60) | name / unit / range | `ActivePowerPercentCMD`, %, 0-100 (p.17) | u8 `cd5c`; fw bounds **0-100**; sanitizer >100 → 100; default 100 | name low; unit/range medium (fw = PDF) |
| ReactivePowerPercentCMD (HR 61) | name / unit / range | `ReactivePowerPercentCMD`, %, 0-60 (p.17) | u8 `cd5d`; fw bounds **0-60**; sanitizer >60 → 0; default 0 | name low; unit/range medium (fw = PDF) |
| PFCMD (HR 62) | name / scale / range | `PFCMD`, 0.001, 750-1000 (under-excited) or 1750-2000 (over-excited) (p.17) | u16 `cd9e`; fw accepts **750-1000 ∪ 1750-2000** exactly; sanitizer outside → 1000; default 1000 | name low; scale/range medium (fw = PDF) |

### Trace evidence

- **Modbus end (read):** holding getter `sub_0801d48c` serves each register from its own field in the block `0x2000cd5c..0x2000cd9f`, raw. u16 fields probe `0x1234 → 0x1234`; HR 59-61 are u8, zero-extended (`0x34 → 0x0034`). HR 41 and HR 54-58: `reads=[]`, constant 0 (`/home/user/trace/hr_ram.txt`).
- **Modbus end (write):** writer `sub_0801f596`, cases from `0x080201b4` (HR 27) to `0x08020746` (HR 62), in register order. Bounds as tabled; a changed value sets a change flag (bit 6). No case exists for HR 41 or HR 54-58. **Their write verdict is untested** (not in the T24 sweep).
- **Defaults:** `sub_08012f06` picks one of two default sets from the low 5 bits of `0x2000c867` (the byte served as HR 0's low byte): `== 8` → set A, else set B. The bare-boot emulator state uses set B. Both sets hold 50 Hz-grid values (e.g. connect 47.00-50.50 Hz) even though the 12000XP ships at 60 Hz. A provisioned unit's config flash will override them, so don't treat them as product defaults.
- **Sanitizer:** `sub_08013808` (config-load check) clamps only HR 59-62 (and HR 23/24/63/64-66). The V/F points and times are not re-checked on load.
- **HMI end:** `tools/ramxref.py 0x2000cd5c 0x2000cda0` → six functions: defaults, sanitizer, flash validator `sub_08016652`, getter, writer, `sub_0801319a` (`cd65` only). **No HMI reader or editor.** No grid-protection label in `reference/strings_xref.csv`.
- **Render check:** not applicable (no screen shows these fields).

### Terminology / discrepancies

- PDF wording swaps "level" and "class" for the same protection tier (p.16-17). Both mean stage 1/2/3.
- PDF HR 27/28 describe themselves as a *voltage* range though they're the frequency (0.01 Hz) connect limits (p.15). Copy-paste in the PDF; the fw bounds (45-65 Hz) confirm frequency.
- "Main period" is never defined in the PDF. Times can't be converted to seconds from this evidence.
- HR 59 value 7 (`QV_Dynamic`): PDF lists it, factory rejects it.
- HR 46-51 boot 0 under set B is outside the writer's window (4501-5999 / 5001-6499). Most likely 0 means "level unused", but that's not proven.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Flash persistence (T03):** the grid-protection registers pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py) — HR 25-40, 43-49, 51-53, 59-61 of this range) round-trip **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)). Registers in this range not in `SETTINGS_MAP` (e.g. HR 62) have no persistence test.
