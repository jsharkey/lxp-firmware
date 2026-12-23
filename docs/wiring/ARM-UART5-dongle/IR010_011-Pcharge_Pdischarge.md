# IR 10-11 — Pcharge / Pdischarge

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 10 | Pcharge | Battery charge power | Power into the battery. 0 while discharging. **12000XP:** Whether it uses the BMS's current or the inverter's isn't traced. **18kPV:** Non-zero only in states that charge. | HMI trace |
| IR 11 | Pdischarge | Battery discharge power | Power out of the battery. 0 while charging. **18kPV:** Non-zero only in states that discharge. | HMI trace |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 10 and 11 there are [the grid currents](GB-IR001_025-voltages-currents.md).
- **1 W per count, 0 decimals, on every model.** Each value is held internally in 0.1 W and served ÷ 10.
- **Battery power split by direction into two unsigned registers:** IR 10 is charge, IR 11 is discharge, and the idle
  direction reads 0.
- **The 18kPV publishes them by mode:** IR 10 only in modes that charge, IR 11 only in battery-discharge modes
  ([IR 0](IR000-State.md)).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 10 | Pcharge | W | 1 | 0 | yes | very high | yes (area 4, battery W while charging) |
| IR 11 | Pdischarge | W | 1 | 0 | yes | very high | yes (area 4, battery W while discharging) |

### Where the data comes from

| reg | served from | shown as |
|---|---|---|
| IR 10 | u32 `0x2000d108` (0.1 W) ÷ 10, truncated | `Pchg:` Data › Battery p1 row 2 left, 0.1 W, 1 dp (`1234.5W`); overview area 4 while charging, whole W (`1234W`) |
| IR 11 | u32 `0x2000d104` (0.1 W) ÷ 10, truncated | `Pdischg:` Data › Battery p1 row 2 right, 0.1 W, 1 dp (`678.9W`); overview area 4 while discharging, whole W (`678W`) |

- **The overview shows one battery-power figure**, the same number the register carries. Only its arrow animation gives
  the direction, and it runs from 50.0 W up.
- **ARM-computed**, with the other `P*` powers ([`docs/22`](../../22-arm-dsp-core-split.md)), from battery voltage ×
  current. Not a verbatim bank field. Range 0-65535 (Modbus PDF, IR 10).
- **Open:** the current it uses (BMS CAN or the bank sample) isn't pinned. `ramxref.py` finds no static store to
  `0x2000d104`/`0x2000d108`, because they are written through a computed pointer. The link between register and HMI
  doesn't depend on it.

### Why these ratings

| field | basis |
|---|---|
| IR 10 | **very high, name and unit:** HMI `Pchg` + 12000XP manual p.49 (Fig 14.7 `Pchg`, `0.0W`) and p.44 (Fig 14.2 / Table 14.1 area 4, "input/output power", `0W`) + Modbus PDF p.8 (W) |
| IR 11 | **very high, name and unit:** HMI `Pdischg` + 12000XP manual p.49 (Fig 14.7) and Fig 14.2 area 4 + Modbus PDF p.8 (W) |
| IR 10, 11 sign | **very high:** the Modbus PDF and the HMI both have two unsigned values split by direction |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 10 12` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 10 | Pcharge | W | 1 | 0 | yes | very high | yes (battery W, VP `5018`) |
| IR 11 | Pdischarge | W | 1 | 0 | yes | very high | yes (battery W, VP `5018`) |

### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 10 | u32 `0x200098a0` ÷ 10 | `5017` | Data › Battery (p13) `Pchg`, u16 5.0 digits, `W` |
| IR 11 | u32 `0x200098ac` ÷ 10 | `5016` | Data › Battery (p13) `Pdischg`, u16 5.0 digits, `W` |

Both also feed the home page's battery power, VP `5018` (`trace18k.py` shows `5018 = reg` for each). Our `14_` LCD files
(V18) format that field as 4.1 `kW`, but a [photo of a physical unit](provenance.md#18kpv-panel-photo) running FAAB-1Bxx
shows it as `19W`, whole watts.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 10, 11 | **Name, very high:** LCD `Pchg` / `Pdischg` + 18kPV manual p.47 (the home screen shows battery charging/discharging power, which on this LCD is VP `5018`) + Modbus PDF.<br>**Unit, very high:** Data › Battery in `W`, 0 dp, and the panel photo's `19W` + 18kPV manual p.30 home figure `5117W` + Modbus PDF 1 W |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 10 | Pcharge | W | 1 | 0 | yes | very high | yes (area 3 (battery), page 3; LCD traced) |
| IR 11 | Pdischarge | W | 1 | 0 | yes | very high | yes (area 3 (battery), page 3; LCD traced) |

### Where the data comes from (6000XP)

| reg | field | served from (6000XP RAM) | 6000XP manual v1.7.3 |
| --- | --- | --- | --- |
| IR 10 | Pcharge | u32 `0x20006b58` ÷ 10 | p.38 LCD area 3 (battery cycle, lithium) battery power (kW; direction not stated) |
| IR 11 | Pdischarge | u32 `0x20006b54` ÷ 10 | p.38 LCD area 3 (battery cycle, lithium) battery power (kW; direction not stated) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| IR 10 | Pcharge | area 3 (battery) page 3 of 4; seeding `0x20006b58` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); IR 11 feeds the same page |
| IR 11 | Pdischarge | area 3 (battery) page 3 of 4; seeding `0x20006b54` with 456/5678/87654 shows 0.04/0.56/8.76 (= register × 0.001); IR 10 feeds the same page |

Each register lights its own flow icon (charge or discharge). The LCD shows kW with 2 dp; the register holds 1 W.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 10, 11 | **very high** by [rule A](provenance.md#6000xp-lift-rules-owner-decision-2026-12), kind 3, which carries the 12000XP's rating over: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 31 (IR 10) and 19 (IR 11) (`tools/parity6k.py power`; [docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). The LCD trace and the 6000XP manual p.38 (battery power in kW, direction not stated) back it up |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 10 | Pcharge | W | 1 | 0 | no | medium | no |
| IR 11 | Pdischarge | W | 1 | 0 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 10 | `0x2000e894` u32 ÷ 10 |
| IR 11 | `0x2000e8a4` u32 ÷ 10 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 10 | **medium:** `0x0806b47c` copies the word that feeds the charge energy counter (IR 33); the energy counters give its unit: the word behind it adds up to 0.1 kWh in the matching counter. If the power flows don't add up, the firmware shows an estimate instead |
| IR 11 | **medium:** `0x0806b47c` copies the word that feeds the discharge energy counter (IR 34); the energy counters give its unit: the word behind it adds up to 0.1 kWh in the matching counter |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 10 Pcharge | Modbus PDF p.8 | `Pcharge` | charging power (into the battery), 1 W |
|  | 12000XP HMI | `Pchg:` Data › Battery p1; overview area 4 battery power (no label, arrows into the battery) | 0.1 W, 1 dp on the Data tab (the internal value); whole W on the overview |
|  | 12000XP manual p.49, p.44 | `Pchg` (Battery tab); area 4 `Battery information and data` | battery charge power |
|  | Lux SNA-US 12K manual p.28 | `Battery (1)` (Data page) | the page carries the battery charge power |
|  | 18kPV LCD | `Pchg` Data › Battery (p13); home (p8) battery power | whole W |
|  | 18kPV manual p.47, p.30; LCD Menu Map p.14 | home page battery charging/discharging power; home figure `5117W`; `Pchg` (glossary) | charge power, in W |
|  | 6000XP LCD | area 3 (battery), page 3 (no label), with a charge-flow icon | kW, 2 dp |
|  | 6000XP manual p.38 | area 3 `Power (kW)` (lithium cycle) | battery power; direction not stated |
|  | Monitor Center Overview p.12, p.10 | `Charge Power(W)` (Chart › Battery); `Battery` (Input & Output Power chart, B) | the total power going into the battery, in W |
|  | Monitor Center chapters: 6000XP manual v1.1.7 p.29 (v1.6.3 p.37) | `Charge Power (W)` | battery charging power |
| IR 11 Pdischarge | Modbus PDF p.8 | `Pdischarge` | discharge power (out of the battery), 1 W |
|  | 12000XP HMI | `Pdischg:` Data › Battery p1; overview area 4 battery power (arrows out of the battery) | as IR 10 |
|  | 12000XP manual p.49, p.44 | `Pdischg` (Battery tab); area 4 | battery discharge power |
|  | Lux SNA-US 12K manual p.28 | `Battery (1)` (Data page) | the page carries the battery discharge power |
|  | 18kPV LCD | `Pdischg` Data › Battery (p13); home (p8) battery power | whole W |
|  | 18kPV manual p.47, p.30; LCD Menu Map p.14 | home page battery charging/discharging power; home figure; `Pdischg` (glossary) | discharge power, in W |
|  | 6000XP LCD | area 3 (battery), page 3, with a discharge-flow icon | kW, 2 dp |
|  | 6000XP manual p.38 | area 3 `Power (kW)` | as IR 10 |
|  | Monitor Center Overview p.12, p.10 | `Discharge Power(W)` (Chart › Battery); `Battery` (Input & Output Power chart, B) | the total power coming out of the battery, in W |
|  | Monitor Center chapters: 6000XP manual v1.1.7 p.29 (v1.6.3 p.37) | `Discharge Power (W)` | battery discharging power |

| field | our description vs the Monitor Center |
|---|---|
| IR 10 Pcharge | adds: the 1 W scale and the split into two unsigned registers |
| IR 11 Pdischarge | adds: the 1 W scale and the split into two unsigned registers |

### Trace evidence (12000XP)

- **Modbus end:** `sub_0801deec` case 10 (`0x0801e542`) = `ldr [0x2000d108]; udiv #10`; case 11 (`0x0801e552`) = `ldr [0x2000d104]; udiv #10` (probe `0x1234 → 0x01d2`).
- **HMI end:** Battery-tab filler `sub_0800ded2` (`0x0800dee8`-`0x0800defc`) loads `0x2000d104` and `0x2000d108` together, stores `0x2000d108` → row `Pchg:` and `0x2000d104` → row `Pdischg:` (fmt 3 = 0.1 W), and derives row `Ibat:` = `(Pdischg + Pchg) × 10 / Vbat` (unsigned, 0.1 A). That is why `tools/hmi_data_trace.py` lists both RAMs against `Pchg:` and none against `Pdischg:`, an artefact of the probe, not two sources. Overview `sub_0800af68` (`0x0800b108`) prints `0x2000d104` if non-zero, else `0x2000d108`, ÷ 10, whole W; the arrow direction is chosen by which of the two is ≥ 500 (50.0 W).
- **Render check** (seeded at draw entry): `0x2000d108 = 12345`, `0x2000d104 = 0`, `Vbat = 53.2 V` → `Pchg: 1234.5W`, `Pdischg: 0.0W`, `Ibat: 23.2A`; overview `1234W` with arrows into the battery. `0x2000d104 = 6789`, `0x2000d108 = 0` → `Pchg: 0.0W`, `Pdischg: 678.9W`, `Ibat: 12.7A`; overview `678W`, arrows out of the battery.

### Names and terminology

- The Modbus PDF's `Pcharge` / `Pdischarge`, the `Pchg` / `Pdischg` of the HMI, the 12000XP manual and the 18kPV LCD, and the
  18kPV manual's "battery charging/discharging power" are the same quantities.
- HMI `Ibat` is not a measured current here: the Battery tab works it out from power ÷ voltage and it has no sign. There is no IR for it in this range.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 10 / IR 11 (Pcharge/Pdischarge):** ARM-computed sign-split of the battery power, scaled on serve (T07) — [`test_telemetry.py`](../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../tests/telemetry_contract.py) confirm `IR = (uint16_t)(internal_0.1W / 10)`. The getter applies no sign clamp of its own, so the charge/discharge split (each ≥ 0) is done upstream in the compute. Host [`test_telemetry.c`](../../../tests/test_telemetry.c).

## History

- 18kPV unit raised from high to very high. It was held back because the V18 LCD files format the home field (VP `5018`)
  as `kW`, 1 dp; the panel photo shows whole watts.
- 2026-12: 6000XP raised from high (LCD trace + manual) to very high by the ARM-parity rule.
