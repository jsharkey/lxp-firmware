# IR 5 — SOC / SOH

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 5 b0-7 | SOC | Battery state of charge | Battery state of charge, 0-100. The BMS's value on a lithium battery that talks to the inverter. **12000XP:** Lead-acid: estimated from the battery voltage. No battery: 0. | HMI trace |
| IR 5 b8-15 | SOH | Battery state of health | Battery state of health, from the BMS. **12000XP:** Refreshed only on lithium with a BMS link. Otherwise it keeps its last value. | HMI trace |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 5 there is [the grid L2 voltage](GB-IR001_025-voltages-currents.md).
- **Two values in one register:** SOC is the low byte and SOH the high byte, `(SOH << 8) | SOC`. Both are whole %, 0-100,
  on every model.
- **The source depends on the battery type** (traced on the 12000XP only): the BMS on lithium; on lead-acid SOC is
  estimated from the voltage, and SOH keeps its last value.
- **SOC is on every model's home screen.** SOH is shown on the 12000XP and 18kPV battery pages, and nowhere on the 6000XP.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 5 b0-7 | SOC | % | 1 | 0 | yes | very high | yes (area 4, battery %) |
| IR 5 b8-15 | SOH | % | 1 | 0 | yes | very high | no |

- **Served from:** the battery-summary block, `0x2000d7b0` (SOC) and `0x2000d7b1` (SOH). Our firmware's name for the
  register is `IR_SOC_SOH` ([`modbus_map.h`](../../../include/inv/modbus_map.h)).
- **Shown as:** `SOC:` and `SOH:` on Data › Battery p1 (0 dp, `87%`, `99%`). SOC is also the `NN%` before Vbat in overview
  area 4, on lithium only; SOH isn't on the overview.

### Where the data comes from

**The battery BMS, over CAN1**, on lithium. The pack publishes SOC/SOH in CAN frame `0x355`, which the ARM's CAN parser
`sub_0802a760` decodes ([`docs/20`](../../20-battery-bms-firmware.md) CAN→IR map,
[`docs/wiring/ARM-CAN1`](../../wiring/ARM-CAN1-BMS.md)). The ARM reads the battery directly, not via the DSP or safety CPU.
`fn_FreedWON` (`0x080359dc`) then fills the battery-summary block that the getter reads:

| battery type | SOC `0x2000d7b0` | SOH `0x2000d7b1` |
|---|---|---|
| lithium, BMS link up | copy of the BMS byte `0x2000c53b` | copy of the BMS byte `0x2000c53c` (both `0x08035b5a`-`0x08035b64`) |
| lead-acid | *estimated* from the battery voltage (`sub_08033a08`, called at `0x08035db0`) | **not refreshed:** keeps whatever was there |
| no battery | 0 | not refreshed |

The HMI's `SOH:` row reads the BMS byte `0x2000c53c` directly, not the copy that IR 5 serves. The two agree whenever the
lithium branch runs.

### Why these ratings

| field | basis |
|---|---|
| IR 5 low byte | **very high:** HMI `SOC:` 1 % + 12000XP manual p.49 (Fig 14.7), p.44 (Fig 14.2 / Table 14.1, example `70%`) + Modbus PDF |
| IR 5 high byte | **very high** on lithium: HMI `SOH:` + 12000XP manual p.49 (Fig 14.7, `0%`) + Modbus PDF. The link from the HMI's byte to the served copy is **high** on lithium, and **medium** on lead-acid or no battery, where the served byte is stale |
| byte order | **medium:** firmware trace + black-box CAN test. The Modbus PDF prints both in its reg-5 cell but doesn't state the order; neither the manual nor the HMI shows the packing |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 5 6` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 5 b0-7 | SOC | % | 1 | 0 | yes | very high | yes (battery %, VP `5012`; SOC icon VP `5015`) |
| IR 5 b8-15 | SOH | % | 1 | 0 | yes | very high | no |

| reg | RAM | VP | LCD |
|---|---|---|---|
| IR 5 lo (SOC) | byte `0x20009b04` | `5012` hi | Data › Battery (p13) `SOC/SOH` left value, u8 3.0 `%`; home (p8) |
| IR 5 hi (SOH) | byte `0x200077cc` (BMS side) | `5012` lo | p13 `SOC/SOH` right value, u8 3.0 `%` |

- The VP holds the two bytes in the opposite order to IR 5 (VP high = SOC); the filler swaps them.
- SOH's behaviour on lead-acid isn't traced on this model.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 5 low byte | **very high:** LCD, 0 dp + 18kPV manual p.47 (the home page shows "battery SOC") and p.30 (*Parallel Information Display* figure: `75%` beside the battery icon, where LCD p8 places `5012` hi) + Modbus PDF |
| IR 5 high byte | **very high.** Name: LCD `SOC/SOH` second value + Data › Battery figure (row 4 `SOC/SOH`) in the 18kPV manual v2.4.2 p.76, v2.1 p.81, v1.3.0 p.57 + Modbus PDF. Unit: LCD `%` + [18kPV LCD Menu Map](provenance.md#the-18kpv-lcd-menu-map) p.14 glossary (`SOC/SOH` in %; the manual links the map from its p.52 QR code) + Modbus PDF. The figures show no value, and no revision's text mentions SOH (searched v2.7.6: SOH, health, state of health) |

**Same-RAM proof:** `trace18k.py` seeds both bytes and reads IR 5 = VP `5012` byte-swapped. The LCD formats both as whole
numbers next to `%`.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 5 b0-7 | SOC | % | 1 | 0 | yes | very high | yes (area 3 (battery), page 2; LCD traced) |
| IR 5 b8-15 | SOH | % | 1 | 0 | no | very high | no |

- **Served from:** byte `0x200070d0` (SOC) and byte `0x200070d1` (SOH).
- **Shown as:** SOC only, on LCD area 3 (battery), page 2 of 4.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 5 low byte | **very high:** LCD trace + 6000XP manual p.38 (area 3, lithium battery cycle: SOC in %) + Modbus PDF. Seeding `0x200070d0` with 37/86 shows 37/86; seeding `0x200070d1` alone changes nothing (`tools/seg6k.py`; areas are the manual's p.37 LCD areas) |
| IR 5 high byte | **very high:** ARM-parity rule A, kind 2: the same BMS CAN frames through both images' CAN1 receive path give the same served value in 12/12 runs, varying in 10 (`tools/parity6k.py can`), so the 12000XP's rating carries over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). The Modbus PDF is the only document naming it; the 6000XP manual is silent |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 5 b0-7 | SOC | % | 1 | 0 | no | medium | no |
| IR 5 b8-15 | SOH | % | 1 | 0 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 5 | `0x2000eb70` u8, `0x2000c350` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 5 low byte, IR 5 high byte | **medium:** CAN frame `0x355` SOC and SOH bytes come out here; seeded 67 and 93 read back `0x5d43` |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 5 low byte SOC | Modbus PDF p.8 | `SOC` | battery capacity, 0-100 % |
|  | 12000XP HMI | `SOC:` Data › Battery p1; overview area 4 `NN%` (no label) | whole %, lithium only on the overview |
|  | 12000XP manual p.49, p.44 | `SOC` (Battery tab); area 4 `Battery information and data` | the battery's remaining charge |
|  | Lux SNA-US 12K manual p.28 | `Battery (1)` (Data page) | the page carries the battery's remaining charge |
|  | 18kPV LCD | `SOC/SOH` Data › Battery (p13), first value; home (p8) `%` | whole % |
|  | 18kPV manual p.47, p.30; v2.4.2 p.76; LCD Menu Map p.14 | home page battery SOC; home figure `75%`; `SOC/SOH` (Data › Battery figure); `SOC/SOH` (glossary) | state of charge, in % |
|  | Lux LXP-LB-US 12K manual p.33 | `Home Page` | the home diagram shows battery SOC |
|  | 6000XP LCD | area 3 (battery), page 2 (no label) | whole % |
|  | 6000XP manual p.38 | area 3 `SOC (%)` (lithium cycle) | one of the battery area's readings |
|  | Monitor Center Overview p.12, p.10, p.14 | `SOC(%)` (Chart › Battery); `SOC` (Input & Output Power chart, E); `Vb/SOC` (Data History) | battery state of charge, charted over the day; the history pair is for spotting over-charge or over-discharge |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39) | `SOC(%)` / `SOC (%)`; `Vb/SOC` | as the Overview |
| IR 5 high byte SOH | Modbus PDF p.8 | `SOH` | state of health, 0-100 % |
|  | 12000XP HMI | `SOH:` Data › Battery p1 | whole % |
|  | 12000XP manual p.49 | `SOH` (Battery tab) | battery health |
|  | Lux SNA-US 12K manual p.28 | `Battery (1)` (Data page) | the page carries the battery health |
|  | 18kPV LCD | `SOC/SOH` Data › Battery (p13), second value | whole % |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `SOC/SOH` (Data › Battery figure); `SOC/SOH` (glossary) | state of health, in % |

| field | our description vs the Monitor Center |
|---|---|
| IR 5 low byte SOC | adds: the byte packing and the per-battery-type source |
| IR 5 high byte SOH | — (silent: the Overview's `SOH` p.9 is a per-battery row of the battery list, not this inverter-level byte) |

### Trace evidence (12000XP)

- **Modbus end:** `sub_0801deec` case 5 (`0x0801e4ee`): `ldrb r1,[0x2000d7b1]; lsl #8; ldrb r0,[0x2000d7b0]; uxtab` → `(SOH << 8) | SOC` (probe bytes `0x34/0x34 → 0x3434`).
- **HMI end:** `sub_0800ded2` stores `0x2000d7b0` into row `SOC:` and `0x2000c53c` into row `SOH:` (both fmt 4). The overview `sub_0800af68` prints SOC as two digits + `%` (or `100%`) only when the battery type is not lead-acid, and uses it for the 5-step battery gauge.
- **Render check** (seeded at draw entry): lithium, `0x2000d7b0 = 87`, `0x2000c53c = 99` → `SOC: 87%`, `SOH: 99%` (Data › Battery), `87%` on the overview; `0x2000d7b0 = 100` → overview `100%`, full gauge. Lead-acid → overview shows no SOC text.

### Names and terminology

- Modbus PDF calls SOC "battery capacity", the 12000XP manual "battery remaining power", the 18kPV manual "battery SOC"; all mean state of charge (the HMI/LCD just says `SOC`).
- On lead-acid, SOC is the firmware's voltage-based estimate, not a BMS value; no document says so.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 5 (SOC/SOH):** battery CAN — [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_can_battery_telemetry_reaches_modbus` (0x355 → `(SOH<<8)|SOC`); decoder [`test_bms_can.c`](../../../tests/test_bms_can.c) (0x355).

## History

- 2026-12: 18kPV SOH raised from medium to very high. No manual figure shows a value, but the LCD Menu Map, which counts
  as part of the manual, gives its unit as %.
- 2026-12: 6000XP SOH raised from low (Modbus PDF only) to very high by ARM-parity rule A.
