# IR 5 — SOC / SOH

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | note |
|---|---|---|---|---|
| IR 5 | SOC (low byte) | % | 0-100 | state of charge |
| IR 5 | SOH (high byte) | % | 0-100 | state of health |

Per [`modbus_map.h`](../../../include/inv/modbus_map.h) `IR_SOC_SOH`, both pack into
**one** register (low=SOC, high=SOH). *(The spec prints them on adjacent rows; our
getter packs them into IR 5.)*

## Where the data comes from

**The battery BMS, over CAN1.** The pack publishes SOC/SOH in CAN frame `0x355`,
which the ARM's CAN parser `sub_0802a760` decodes and maps to IR 5
([`docs/20`](../../20-battery-bms-firmware.md) CAN→IR map,
[`docs/wiring/ARM-CAN1`](../../wiring/ARM-CAN1-BMS.md)). This is first-hand data — the
ARM reads the battery directly, not via the DSP or safety CPU.

## Nuance (firmware trace)

- The getter reads the battery-summary block, not the CAN decode directly:
  `fn_FreedWON` (`0x080359dc`) copies the BMS SOC `0x2000c53b` → `0x2000d7b0` and
  SOH `0x2000c53c` → `0x2000d7b1` (`0x08035b5a`-`0x08035b64`) when the battery type
  is lithium and the BMS link is up.
- **Lead-acid:** SOC is *estimated* from the battery voltage (`sub_08033a08`, called
  at `0x08035db0`) and written to `0x2000d7b0`; SOH is **not** refreshed in this
  branch, so IR 5's high byte keeps whatever was there. **No battery:** SOC = 0,
  SOH again left untouched.
- The HMI's `SOH:` row reads the BMS byte `0x2000c53c` directly, not the copy
  `0x2000d7b1` that IR 5 serves; the two agree whenever the lithium branch runs.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 5 low byte | SOC | State of charge | % | 1 | 0 | yes | very high (HMI `SOC:` 1 % + 12000XP manual p.49 + Modbus PDF) | yes | very high (LCD `SOC/SOH` first value and home `%`, 0 dp + 18kPV manual p.47 home shows battery SOC, p.30 figure `75%` + Modbus PDF) | yes | very high (LCD trace: area 3 (battery) page 2 of 4; seeding `0x200070d0` (the register's low byte) with 37/86 shows 37/86 (= register low byte × 1); seeding the high byte `0x200070d1` alone changes nothing (SOH isn't shown); 6000XP manual p.38 LCD area 3 (battery cycle, lithium) SOC (%); served from byte `0x200070d1` + byte `0x200070d0`; Modbus PDF agrees; `tools/seg6k.py`) | HMI trace | yes (area 4, battery %) | yes (battery %, VP `5012`; SOC icon VP `5015`) | yes (area 3 (battery), page 2; LCD traced) |
| IR 5 high byte | SOH | State of health | % | 1 | 0 | yes | very high (lithium: HMI `SOH:` + 12000XP manual p.49 + Modbus PDF); medium otherwise — see detail | yes | very high (name: LCD `SOC/SOH` second value + 18kPV manual v2.4.2 p.76 Data › Battery figure `SOC/SOH` + Modbus PDF); very high (unit: LCD `%` + 18kPV LCD Menu Map p.14 glossary `SOC/SOH` in % + Modbus PDF; was medium) | no | very high (ARM-parity rule A, kind 2: the same BMS CAN frames through both images' CAN1 receive path give the same served value in 12/12 runs, varying in 10 (`tools/parity6k.py can`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from byte `0x200070d1` + byte `0x200070d0`; 6000XP manual silent) | HMI trace | no | no | no |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| IR 5 low byte SOC | Battery state of charge, whole %, 0-100, in the low byte (SOH is the high byte). On a lithium battery with BMS comms it is the BMS's value from CAN; on lead-acid the 12000XP estimates it from the battery voltage; with no battery it is 0 (12000XP trace; the other models' lead-acid path isn't traced). | adds: the byte packing and the per-battery-type source |
| IR 5 high byte SOH | Battery state of health, whole %, from the BMS (CAN), in the high byte. On the 12000XP it is refreshed only on lithium with BMS comms; on lead-acid or no battery it keeps its last value. | — (silent: the Overview's `SOH` p.9 is a per-battery row of the battery list, not this inverter-level byte) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| SOC (IR 5 lo) | name | `SOC`, "battery capacity" (Modbus PDF p.8) | `SOC:` Data › Battery p1; overview area (4), the `NN%` before Vbat (lithium only) | `SOC` battery remaining power (p.49, Fig 14.7); overview area 4 lists SOC (p.44, Fig 14.2 / Table 14.1) | very high |
|  | unit / scale | %, 0-100 | 1 %, fmt 4, 0 dp (`87%`); overview `87%` / `100%` | % (Fig 14.2 example `70%`) | very high |
| SOH (IR 5 hi) | name | `SOH`, state of health (Modbus PDF p.8) | `SOH:` Data › Battery p1 (not on the overview) | `SOH` battery health (p.49, Fig 14.7) | very high |
|  | unit / scale | %, 0-100 | 1 %, fmt 4, 0 dp (`99%`) | % (`0%` in Fig 14.7) | very high |
|  | RAM link | — | HMI reads `0x2000c53c`; IR reads the copy `0x2000d7b1` (proven copy, lithium branch only) | — | high (lithium); medium on lead-acid / no battery, where IR 5 hi is stale |
| packing | byte order | SOC and SOH printed in the one reg-5 cell; byte order not stated | — | — | medium (firmware trace: getter `(SOH << 8) \| SOC`, plus black-box CAN test; Modbus PDF agrees on co-location only; neither manual nor HMI shows the packing) |

### Trace evidence

- **Modbus end:** `sub_0801deec` case 5 (`0x0801e4ee`): `ldrb r1,[0x2000d7b1]; lsl #8; ldrb r0,[0x2000d7b0]; uxtab` → `(SOH << 8) | SOC` (probe bytes `0x34/0x34 → 0x3434`).
- **HMI end:** `sub_0800ded2` stores `0x2000d7b0` into row `SOC:` and `0x2000c53c` into row `SOH:` (both fmt 4). The overview `sub_0800af68` prints SOC as two digits + `%` (or `100%`) only when the battery type is not lead-acid, and uses it for the 5-step battery gauge.
- **Render check** (seeded at draw entry): lithium, `0x2000d7b0 = 87`, `0x2000c53c = 99` → `SOC: 87%`, `SOH: 99%` (Data › Battery), `87%` on the overview; `0x2000d7b0 = 100` → overview `100%`, full gauge. Lead-acid → overview shows no SOC text.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 5 6`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 5 lo (SOC) | byte `0x20009b04` | `5012` hi | Data › Battery (p13) `SOC/SOH` left value, u8 3.0 `%`; home (p8) |
| IR 5 hi (SOH) | byte `0x200077cc` | `5012` lo | p13 `SOC/SOH` right value, u8 3.0 `%` |

The VP holds the two bytes swapped (VP hi = SOC), so a straight word copy would swap them on screen; the filler swaps.

**Same-RAM proof:** `trace18k.py` seeds both bytes and reads IR 5 = VP `5012` byte-swapped; DGUS formats u8hi 3.0 `%` (SOC, p13 and home p8) and u8lo 3.0 `%` (SOH, p13 only). Raw 1 % → 0 dp % is proven through the LCD.

**18kPV manual:** SOC is covered — the home page shows "battery SOC" (18kPV manual p.47), and the home-screen figure (p.30, *Parallel Information Display*) shows `75%` beside the battery icon, where LCD p8 places `5012` hi. With the Modbus PDF's `SOC` %, that is very high. **SOH** is not in v2.7.6's text (searched: SOH, health, state of health), nor in the older revisions' text. But their Data › Battery figure (18kPV manual v2.4.2 p.76; v2.1 p.81, v1.3.0 p.57) labels `SOC/SOH` in row 4, as on LCD p13: with the Modbus PDF the SOH **name is very high**. The figure shows no value, so the **unit stays medium** (LCD `%` only) and SOH stays untraced. The SOH RAM `0x200077cc` is a BMS-side byte; we have not traced its lead-acid behaviour on the 18kPV.

- **18kPV LCD Menu Map (2026-12):** the 18kPV manual links this map from its p.52 QR code, and it counts as part of the manual ([provenance.md](provenance.md#the-18kpv-lcd-menu-map)). Its glossary covers IR 5 high byte (SOH): `SOC/SOH` in %, p.14. With the LCD and the Modbus PDF, those units are now **very high** (were medium: no manual figure showed a value).

### Terminology / discrepancies

- Modbus PDF calls SOC "battery capacity", the 12000XP manual "battery remaining power", the 18kPV manual "battery SOC"; all mean state of charge (the HMI/LCD just says `SOC`).
- On lead-acid, SOC is the firmware's voltage-based estimate, not a BMS value; no document says so.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 5 (SOC/SOH):** battery CAN — [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_can_battery_telemetry_reaches_modbus` (0x355 → `(SOH<<8)|SOC`); decoder [`test_bms_can.c`](../../../tests/test_bms_can.c) (0x355).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 5 low byte | SOC | byte `0x200070d1` + byte `0x200070d0` | — | p.38 LCD area 3 (battery cycle, lithium) SOC (%) |
| IR 5 high byte | SOH | byte `0x200070d1` + byte `0x200070d0` | — | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| IR 5 low byte | SOC | area 3 (battery) page 2 of 4; seeding `0x200070d0` (the register's low byte) with 37/86 shows 37/86 (= register low byte × 1); seeding the high byte `0x200070d1` alone changes nothing (SOH isn't shown) |
