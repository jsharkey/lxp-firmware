# IR 16-17 — Pinv / Prec

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 16 | Pinv | Inverter output power | Power from DC to AC that the inverter puts out on its AC side. **12000XP:** The positive half of one signed word, so it is 0 while Prec isn't. **18kPV:** Non-zero only in states that invert. | HMI trace |
| IR 17 | Prec | AC-charging power | Power that the inverter draws from its AC side to charge the battery. **12000XP:** The negative half of the word Pinv comes from. **18kPV:** Non-zero only in states that charge from AC. | HMI trace |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 16 and 17 there are [the UPS currents](GB-IR001_025-voltages-currents.md).
- **1 W per count on every model.** Each value is held internally in 0.1 W and served ÷ 10.
- **Pinv is DC → AC, Prec is AC → DC.** On the 12000XP they are the two halves of one signed word, so they are never both
  non-zero.
- **The 18kPV publishes them by mode:** Pinv only in modes that invert, Prec in AC-charge modes
  ([IR 0](IR000-State.md)).
- **Neither is grid import or export:** those are [IR 26-27](IR026_027-Ptogrid_Ptouser.md).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 16 | Pinv | W | 1 | 0 | yes | very high | no (user override: never on home; evidence alone: yes, area 6 flow-arrow choice) |
| IR 17 | Prec | W | 1 | 0 | yes | very high | no (user override: never on home; evidence alone: yes, area 6 flow-arrow choice) |

### Where the data comes from

| reg | served from | shown as |
|---|---|---|
| IR 16 | u32 `0x2000d114` ÷ 10 | `Pinv:` Data › Grid p1 row 5 left, 0.1 W, 1 dp (`2345.6W`) |
| IR 17 | u32 `0x2000d120` ÷ 10 | `Prec:` Data › Grid p1 row 5 right, 0.1 W, 1 dp (`3456.7W`) |

- **ARM-computed**, part of the derived `P*` telemetry ([`docs/22`](../../22-arm-dsp-core-split.md)), not verbatim bank
  fields. Range 0-65535 (Modbus PDF, IR 16).
- **Source word** (traced, factory emulator): both come from one **signed** safety-CPU bank word (`0x2000ce5c+0x70`,
  0.1 W, filtered): positive → Pinv, negative → Prec. The same word feeds the load figures; see
  [Load powers](IR153_235-beyond-spec.md#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived).
- **The register drops the tenth** of a watt that the HMI shows.
- **Not on the overview screen as a number:** its area 6 shows Pimport/Pexport ([IR 26-27](IR026_027-Ptogrid_Ptouser.md)).

### Why these ratings

| field | basis |
|---|---|
| IR 16 | **very high, name and unit:** HMI `Pinv` + 12000XP manual p.50 (Fig 14.9, `0.0W`) + Modbus PDF p.8 (W) |
| IR 17 | **very high, name and unit:** HMI `Prec` + 12000XP manual p.50 (Fig 14.9, `0.0W`) + Modbus PDF p.8 (W) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 16 18` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 16 | Pinv | W | 1 | 0 | yes | very high | no (user override: never on home; evidence alone: yes, inverter flow arrow VP `5045`) |
| IR 17 | Prec | W | 1 | 0 | yes | very high | no (user override: never on home; evidence alone: yes, inverter flow arrow VP `5045`) |

### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 16 | u32 `0x200098b0` ÷ 10 | `5043` | Data › Grid (p14) `Pinv`, u16 5.0 digits, `W` |
| IR 17 | u32 `0x2000989c` ÷ 10 | `5044` | Data › Grid (p14) `Prec`, u16 5.0 digits, `W` |

On the home page (p8) both pick the inverter flow arrow, VP `5045` (1 = Pinv, 2 = Prec, 0 = neither; emulated). IR 16 is
also a term of the house figure VP `504D`, which is IR 114 ([IR 68-139](IR068_139-reserved-gaps.md)).

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 16, 17 | **Name, very high:** LCD `Pinv` / `Prec` + the Data › Grid figure of the [older manual revisions](provenance.md#older-18kpv-manual-revisions) (v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57), which has both in row 5, as on LCD p14 + Modbus PDF.<br>**Unit, very high:** LCD `W` + [LCD Menu Map](provenance.md#the-18kpv-lcd-menu-map) p.14 glossary (both in W; linked from the 18kPV manual's p.52 QR code, so it counts as part of the manual) + Modbus PDF |

- **Manual v2.7.6 is silent:** it doesn't describe the Data pages, and its home-screen text (p.47) lists grid import and
  export power but not these (searched: inverted, rectified, inverter power, `Pinv`, `Prec`). The older revisions' figure
  shows no value, no revision's text gives a unit, and the Monitor Center glossaries don't list either power.
- **VP `504D` is not evidence:** it is an unlabelled `kW` 4.1 field fed from IR 16 and IR 27, and carries the open Q16
  scale question.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 16 | Pinv | W | 1 | 0 | no | very high | no |
| IR 17 | Prec | W | 1 | 0 | no | very high | no |

- **Served from:** IR 16 u32 `0x20006b64` ÷ 10; IR 17 u32 `0x20006b70` ÷ 10.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`), and the 6000XP manual v1.7.3 is silent.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 16, 17 | **very high** by [rule A](provenance.md#6000xp-lift-rules-owner-decision-2026-12), kind 3, which carries the 12000XP's rating over: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 12 (IR 16) and 8 (IR 17) (`tools/parity6k.py power`; [docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). On their own, only the Modbus PDF names them |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 16 | Pinv | W | 1 | 0 | no | medium | no |
| IR 17 | Prec | W | 1 | 0 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 16 | `0x2000e8a8` u32 ÷ 10 |
| IR 17 | `0x2000e890` u32 ÷ 10 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 16 | **medium:** `0x0806b47c` copies the word that feeds the inverter energy counter (IR 31); the energy counters give its unit: the word behind it adds up to 0.1 kWh in the matching counter. If the power flows don't add up, the firmware shows an estimate instead |
| IR 17 | **medium:** `0x0806b47c` copies the word that feeds the AC-charge energy counter (IR 32); the energy counters give its unit: the word behind it adds up to 0.1 kWh in the matching counter |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 16 Pinv | Modbus PDF p.8 | `Pinv` | inverter output power (grid port), 1 W |
|  | 12000XP HMI | `Pinv:` Data › Grid p1 | 0.1 W, 1 dp (the internal value) |
|  | 12000XP manual p.50 | `Pinv` (Grid tab) | inverted power |
|  | Lux SNA-US 12K manual p.29 | `Grid (1)` (Data page) | the page carries the inverter power |
|  | 18kPV LCD | `Pinv` Data › Grid (p14) | whole W |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Pinv` (Data › Grid figure); `Pinv` (glossary) | the power the inverter turns from DC into AC, in W |
|  | others | — | silent (6000XP screen and manuals; no Monitor Center chart item: its `E_inv` p.13 is the energy counter, IR 31 and IR 46-47) |
| IR 17 Prec | Modbus PDF p.8 | `Prec` | AC-charging rectified power, 1 W |
|  | 12000XP HMI | `Prec:` Data › Grid p1 | 0.1 W, 1 dp |
|  | 12000XP manual p.50 | `Prec` (Grid tab) | rectified power |
|  | Lux SNA-US 12K manual p.29 | `Grid (1)` (Data page) | the page carries the rectified power |
|  | 18kPV LCD | `Prec` Data › Grid (p14) | whole W |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Prec` (Data › Grid figure); `Prec` (glossary) | rectifier power in W (the map's "DC to AC" wording is backwards for a rectifier) |
|  | others | — | silent (6000XP; no Monitor Center chart item: its `E_rec` p.13 is the energy counter, IR 32 and IR 48-49) |

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: IR 16 Pinv, IR 17 Prec.

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 16 (`0x0801e5a2`) = `u32 [0x2000d0e4+0x30]` (`0x2000d114`) `udiv 10`; case 17 = `[0x2000d0e4+0x3c]` (`0x2000d120`) `udiv 10` (probe `0x1234 → 0x1d2`).
- **HMI end:** Grid-tab rows `Pinv:` ← `0x2000d114`, `Prec:` ← `0x2000d120`, raw, fmt 3 (0.1 W).
- **Composed:** IR = floor(RAM/10) W; HMI = RAM/10 W with one decimal — the register drops the tenth.
- **Render check:** the ARM recomputes these words every tick, so seeds were re-applied at entry of the Grid filler `sub_0800e1e0`: `d114=23456`, `d120=34567` → `Pinv: 2345.6W`, `Prec: 3456.7W`.

### Names and terminology

- The Modbus PDF ("inverter output power (grid port)", "AC charging rectified power"), the 12000XP manual ("inverted" and
  "rectified" power) and the HMI (`Pinv`, `Prec`) mean the same quantities. The HMI uses the Modbus PDF's short names.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Load-power derivation (factory oracle):** `test_load_power_derivation` in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) seeds the signed safety-CPU bank words and checks IR 16 / 17 (Pinv for a positive word, Prec for a negative one) on-grid and off-grid.
- **IR 16 / IR 17 (Pinv/Prec):** ARM-computed, scaled on serve (T07) — [`test_telemetry.py`](../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../tests/telemetry_contract.py) confirm `IR = (uint16_t)(internal_0.1W / 10)`. Host [`test_telemetry.c`](../../../tests/test_telemetry.c).

## History

- 2026-12: 18kPV raised from medium to very high: the names once the older manual revisions' figure counted, the units once
  the LCD Menu Map glossary did.
- 2026-12: 6000XP raised from low (Modbus PDF only) to very high by the ARM-parity rule.
