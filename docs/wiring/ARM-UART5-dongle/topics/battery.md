# Battery readings

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP IR 5, 10-11; 18kPV IR 5; 6000XP IR 4-5, 10-11; XR 60 IR 107.

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 4 | Vbat | Battery voltage | Battery voltage. Where it comes from can depend on the battery type: the BMS on lithium, the inverter's own sample on lead-acid. **12000XP:** Lithium with BMS link: the pack voltage as the battery sends it, in 0.1 V. It can be up to 0.1 V under the sum of the cells: the battery probably cuts it rather than rounding. Lead-acid: the inverter's own sample, as IR 107. No battery: 0. A parallel slave that shares a battery serves the master's. **18kPV:** Lithium: the battery's own value. Lead-acid, and lithium brands 30 and 31: the inverter's own sample. No battery: 0. On a parallel slave with HR 110 bit 3 on: the master's, even with a battery of its own. **6000XP:** Lithium: the battery's own value. Lead-acid: the inverter's own sample. No battery: 0. Lithium brands 30 and 31 use the inverter's sample too. **XR 60:** Reads 0.5 V more than the battery sends, and 0.5 V without a battery. | HMI trace |
| IR 5 b0-7 | SOC | Battery state of charge | Battery state of charge, 0-100. The BMS's value on a lithium battery that talks to the inverter. **12000XP:** Lead-acid: estimated from the battery voltage. No battery: 0. **6000XP:** Lead-acid: estimated from the battery voltage. No battery: 0. | HMI trace |
| IR 5 b8-15 | SOH | Battery state of health | Battery state of health, from the BMS. **12000XP:** Lithium with a BMS link only. 0 with lead-acid or no battery. **18kPV:** Only from the BMS. With lead-acid it is 0, or the last lithium battery's value until a restart. **6000XP:** Lithium with a BMS link only. 0 with lead-acid or no battery. | HMI trace |
| IR 10 | Pcharge | Battery charge power | Power into the battery. 0 while discharging. **12000XP:** From App 0x07, up to 50 W is shown as 0 in bypass (state 0x11). From the inverter's own voltage and current, not the BMS's. **18kPV:** Non-zero only in states that charge. | HMI trace |
| IR 11 | Pdischarge | Battery discharge power | Power out of the battery. 0 while charging. **12000XP:** From App 0x07 it reads 0 in bypass (state 0x11). From the inverter's own voltage and current, not the BMS's. Off grid without PV it is kept between 1.05 and 1.40 times the load. **18kPV:** Non-zero only in states that discharge. | HMI trace |
| IR 107 | BatVoltSample_INV | Battery voltage (inverter) | Battery voltage as the inverter measures it, not the BMS. **12000XP:** Lead-acid: Vbat (IR 4) shows the same value. | HMI trace |

<!-- End of the generated part. -->

## Behavior

### IR 4 — Vbat (battery voltage)

- ⚠️ **Not on a GridBOSS.** IR 4 there is [the grid L1 voltage](gridboss-voltages-powers.md).
- **Same encoding on every model:** 0.1 V per count, shown with 1 decimal, 0-65535.
- **The source depends on the battery type** (traced on the 12000XP only): the BMS pack voltage on lithium, the
  inverter's own sample on lead-acid, 0 with no battery. For the inverter's sample on any battery type, read
  [IR 107](#ir-107--batvoltsample_inv).
- **A battery-sharing parallel slave can serve its master's voltage** (12000XP, when its own BMS link is lost).

### IR 5 — SOC / SOH

- ⚠️ **Not on a GridBOSS.** IR 5 there is [the grid L2 voltage](gridboss-voltages-powers.md).
- **Two values in one register:** SOC is the low byte and SOH the high byte, `(SOH << 8) | SOC`. Both are whole %, 0-100,
  on every model.
- **The source depends on the battery type** (traced on the 12000XP only): the BMS on lithium; on lead-acid SOC is
  estimated from the voltage, and SOH keeps its last value.
- **SOC is on every model's home screen.** SOH is shown on the 12000XP and 18kPV battery pages, and nowhere on the 6000XP.

### IR 10-11 — Pcharge / Pdischarge

- ⚠️ **Not on a GridBOSS.** IR 10 and 11 there are [the grid currents](gridboss-voltages-powers.md).
- **1 W per count, 0 decimals, on every model.** Each value is held internally in 0.1 W and served ÷ 10.
- **Battery power split by direction into two unsigned registers:** IR 10 is charge, IR 11 is discharge, and the idle
  direction reads 0.
- **The 18kPV publishes them by mode:** IR 10 only in modes that charge, IR 11 only in battery-discharge modes
  ([IR 0](operating-state.md)).

### IR 107 — BatVoltSample_INV

- **The same 0.1 V value on every model.** It is the inverter's own measurement of pack voltage, not the
  BMS-reported one.
- **On lead-acid systems [IR 4 Vbat](#ir-4--vbat-battery-voltage) serves the same value** (12000XP trace).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 4 | Vbat | V | 0.1 | 1 | yes | very high | yes (area 4, battery V) |
| IR 5 b0-7 | SOC | % | 1 | 0 | yes | very high | yes (area 4, battery %) |
| IR 5 b8-15 | SOH | % | 1 | 0 | yes | very high | no |
| IR 10 | Pcharge | W | 1 | 0 | yes | very high | yes (area 4, battery W while charging) |
| IR 11 | Pdischarge | W | 1 | 0 | yes | very high | yes (area 4, battery W while discharging) |
| IR 107 | BatVoltSample_INV | V | 0.1 | 1 | yes | very high | no |

<!-- End of the generated part. -->

### IR 4 — Vbat (battery voltage)

> Firmware: `ceaa-07xx`.

- **Served from:** u16 `0x2000d7b2` raw, part of the battery-summary block.
- **Shown as:** `Vbat:` Data › Battery p1 row 1 (`53.2V`), and the volts figure after the SOC in overview area 4
  (`53.2V`, 3 integer digits). Both 1 dp.

#### Where the data comes from

`fn_FreedWON` (`0x080359dc`) refreshes the block. It picks the source from the battery-type field (bits 9:8 of the word
at `0x2000c867`, the same word HR 0 serves):

| battery type | `0x2000d7b2` (= IR 4) | code |
|---|---|---|
| lithium (2), BMS comms up | BMS pack voltage `0x2000c49a`, `(x + 50) / 100` (rounded to 0.1 V) | `0x08035b66` |
| lead-acid (1) | inverter sample, USART2 bank `+0x0a` ÷ 10: **the same value as [IR 107](#ir-107--batvoltsample_inv)** | `0x08035da2` |
| no battery (0) | 0 | `0x08035dee` |

- **Lithium:** IR 4 is the **BMS-reported** pack voltage, received over CAN ([`docs/20`](../../../20-battery-bms-firmware.md)).
- **BMS link lost in lithium mode on a paralleled, battery-shared unit** (HR 112 ≠ 0 and HR 110 bit 3 set): the battery
  block `0x2000d7b0` is reloaded from `0x2000d7c4` (`sub_08005130` copy at `0x08035cbc`). That is the 20-byte battery image
  relayed from the parallel master in USART2 tag 7, so the slave serves the master's voltage on IR 4 (dynamic: 4444
  relayed → IR 4 = 4444; [docs/52](../../../52-parallel-operation.md) §3).

#### Why these ratings

| field | basis |
|---|---|
| IR 4 | **very high:** HMI `Vbat:` 0.1 V + 12000XP manual p.49 (Fig 14.7), p.44 (area 4, Fig 14.2 / Table 14.1, example `51.2V`) + Modbus PDF. **Source switch by battery type, medium:** firmware trace only. The HMI, the manual and the Modbus PDF don't mention it; p.49 only lists `Vbat` and `Vbat_Inv` side by side (searched: BMS, Vbat_Inv, battery voltage) |

### IR 5 — SOC / SOH

- **Served from:** the battery-summary block, `0x2000d7b0` (SOC) and `0x2000d7b1` (SOH). Our firmware's name for the
  register is `IR_SOC_SOH` ([`modbus_map.h`](../../../../include/inv/modbus_map.h)).
- **Shown as:** `SOC:` and `SOH:` on Data › Battery p1 (0 dp, `87%`, `99%`). SOC is also the `NN%` before Vbat in overview
  area 4, on lithium only; SOH isn't on the overview.

#### Where the data comes from (IR 5)

**The battery BMS, over CAN1**, on lithium. The pack publishes SOC/SOH in CAN frame `0x355`, which the ARM's CAN parser
`sub_0802a760` decodes ([`docs/20`](../../../20-battery-bms-firmware.md) CAN→IR map,
[`docs/wiring/ARM-CAN1`](../../ARM-CAN1-BMS.md)). The ARM reads the battery directly, not via the DSP or safety CPU.
`fn_FreedWON` (`0x080359dc`) then fills the battery-summary block that the getter reads:

| battery type | SOC `0x2000d7b0` | SOH `0x2000d7b1` |
|---|---|---|
| lithium, BMS link up | copy of the BMS byte `0x2000c53b` | copy of the BMS byte `0x2000c53c` (both `0x08035b5a`-`0x08035b64`) |
| lead-acid | *estimated* from the battery voltage (`sub_08033a08`, called at `0x08035db0`) | **not refreshed:** keeps whatever was there |
| no battery | 0 | not refreshed |

The HMI's `SOH:` row reads the BMS byte `0x2000c53c` directly, not the copy that IR 5 serves. The two agree whenever the
lithium branch runs.

#### Why these ratings (IR 5)

| field | basis |
|---|---|
| IR 5 low byte | **very high:** HMI `SOC:` 1 % + 12000XP manual p.49 (Fig 14.7), p.44 (Fig 14.2 / Table 14.1, example `70%`) + Modbus PDF |
| IR 5 high byte | **very high** on lithium: HMI `SOH:` + 12000XP manual p.49 (Fig 14.7, `0%`) + Modbus PDF. The link from the HMI's byte to the served copy is **high** on lithium, and **medium** on lead-acid or no battery, where the served byte is stale |
| byte order | **medium:** firmware trace + black-box CAN test. The Modbus PDF prints both in its reg-5 cell but doesn't state the order; neither the manual nor the HMI shows the packing |

### IR 10-11 — Pcharge / Pdischarge

#### Where the data comes from (IR 10-11)

| reg | served from | shown as |
|---|---|---|
| IR 10 | u32 `0x2000d108` (0.1 W) ÷ 10, truncated | `Pchg:` Data › Battery p1 row 2 left, 0.1 W, 1 dp (`1234.5W`); overview area 4 while charging, whole W (`1234W`) |
| IR 11 | u32 `0x2000d104` (0.1 W) ÷ 10, truncated | `Pdischg:` Data › Battery p1 row 2 right, 0.1 W, 1 dp (`678.9W`); overview area 4 while discharging, whole W (`678W`) |

- **The overview shows one battery-power figure**, the same number the register carries. Only its arrow animation gives
  the direction, and it runs from 50.0 W up.
- **ARM-computed**, with the other `P*` powers ([`docs/22`](../../../22-arm-dsp-core-split.md)), from battery voltage ×
  current. Not a verbatim bank field. Range 0-65535 (Modbus PDF, IR 10).
- **Open:** the current it uses (BMS CAN or the bank sample) isn't pinned. `ramxref.py` finds no static store to
  `0x2000d104`/`0x2000d108`, because they are written through a computed pointer. The link between register and HMI
  doesn't depend on it.

#### Why these ratings (IR 10-11)

| field | basis |
|---|---|
| IR 10 | **very high, name and unit:** HMI `Pchg` + 12000XP manual p.49 (Fig 14.7 `Pchg`, `0.0W`) and p.44 (Fig 14.2 / Table 14.1 area 4, "input/output power", `0W`) + Modbus PDF p.8 (W) |
| IR 11 | **very high, name and unit:** HMI `Pdischg` + 12000XP manual p.49 (Fig 14.7) and Fig 14.2 area 4 + Modbus PDF p.8 (W) |
| IR 10, 11 sign | **very high:** the Modbus PDF and the HMI both have two unsigned values split by direction |

### IR 107 — BatVoltSample_INV

- **Served from:** the USART2 bank word `0x2000ce66` (`BANK+0x0a`) ÷ 10. The safety CPU relays its battery-voltage
  sample there ([`docs/33`](../../../33-usart2-telemetry-bank.md)). The bank word is in **0.01 V**, so the register is
  not a verbatim copy of it.
- **Shown as:** `Vbat_Inv:`, Data › Battery p1 row 3 left, 0.1 V, 1 dp (`53.2V`). Not on the overview screen.

#### Why these ratings (IR 107)

| field | basis |
|---|---|
| IR 107 | **very high, name and unit:** HMI `Vbat_Inv` in 0.1 V + 12000XP manual p.49 (Fig 14.7, `0.0V`) + Modbus PDF p.11 (0.1 V, no range printed) |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 4 | Vbat | V | 0.1 | 1 | yes | very high | yes (battery V, VP `5013`) |
| IR 5 b0-7 | SOC | % | 1 | 0 | yes | very high | yes (battery %, VP `5012`; SOC icon VP `5015`) |
| IR 5 b8-15 | SOH | % | 1 | 0 | yes | very high | no |
| IR 10 | Pcharge | W | 1 | 0 | yes | very high | yes (battery W, VP `5018`) |
| IR 11 | Pdischarge | W | 1 | 0 | yes | very high | yes (battery W, VP `5018`) |
| IR 107 | BatVoltSample_INV | V | 0.1 | 1 | yes | very high | no |

<!-- End of the generated part. -->

### IR 4 — Vbat (battery voltage)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 4 5` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | RAM | VP | LCD |
|---|---|---|---|
| IR 4 | u16 `0x200099e0` | `5013` | Data › Battery (p13) `Vbat`, u16 3.1 digits `V`; home (p8), under the battery SOC, 4.1 `V` |

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 4 | **very high:** LCD + 18kPV manual p.30 + Modbus PDF (0.1 V). `trace18k.py` seeds `0x200099e0` and reads IR 4 = VP `5013`, which the LCD formats with 1 decimal next to `V`. The rating covers name, unit and decimals; the battery-type switch isn't traced |

**18kPV manual:** no text names `Vbat` (searched: Vbat, battery voltage, Bat V; only as a charge/discharge control
basis, p.47-48). Its home-screen figure (p.30, *Parallel Information Display*) shows `75%` over `51.9V` beside the battery
icon, the same place and format as LCD p8's `5012` (SOC) and `5013` (Vbat). It is the only battery voltage on the home
screen, so the identification is unambiguous.

### IR 5 — SOC / SOH

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 5 6` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | RAM | VP | LCD |
|---|---|---|---|
| IR 5 lo (SOC) | byte `0x20009b04` | `5012` hi | Data › Battery (p13) `SOC/SOH` left value, u8 3.0 `%`; home (p8) |
| IR 5 hi (SOH) | byte `0x200077cc` (BMS side) | `5012` lo | p13 `SOC/SOH` right value, u8 3.0 `%` |

- The VP holds the two bytes in the opposite order to IR 5 (VP high = SOC); the filler swaps them.
- SOH's behaviour on lead-acid isn't traced on this model.

#### Why these ratings (18kPV, IR 5)

| field | basis |
|---|---|
| IR 5 low byte | **very high:** LCD, 0 dp + 18kPV manual p.47 (the home page shows "battery SOC") and p.30 (*Parallel Information Display* figure: `75%` beside the battery icon, where LCD p8 places `5012` hi) + Modbus PDF |
| IR 5 high byte | **very high.** Name: LCD `SOC/SOH` second value + Data › Battery figure (row 4 `SOC/SOH`) in the 18kPV manual v2.4.2 p.76, v2.1 p.81, v1.3.0 p.57 + Modbus PDF. Unit: LCD `%` + [18kPV LCD Menu Map](../provenance.md#the-18kpv-lcd-menu-map) p.14 glossary (`SOC/SOH` in %; the manual links the map from its p.52 QR code) + Modbus PDF. The figures show no value, and no revision's text mentions SOH (searched v2.7.6: SOH, health, state of health) |

**Same-RAM proof:** `trace18k.py` seeds both bytes and reads IR 5 = VP `5012` byte-swapped. The LCD formats both as whole
numbers next to `%`.

### IR 10-11 — Pcharge / Pdischarge

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 10 12` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 10 | u32 `0x200098a0` ÷ 10 | `5017` | Data › Battery (p13) `Pchg`, u16 5.0 digits, `W` |
| IR 11 | u32 `0x200098ac` ÷ 10 | `5016` | Data › Battery (p13) `Pdischg`, u16 5.0 digits, `W` |

Both also feed the home page's battery power, VP `5018` (`trace18k.py` shows `5018 = reg` for each). Our `14_` LCD files
(V18) format that field as 4.1 `kW`, but a [photo of a physical unit](../provenance.md#18kpv-panel-photo) running FAAB-1Bxx
shows it as `19W`, whole watts.

#### Why these ratings (18kPV, IR 10-11)

| field | basis |
|---|---|
| IR 10, 11 | **Name, very high:** LCD `Pchg` / `Pdischg` + 18kPV manual p.47 (the home screen shows battery charging/discharging power, which on this LCD is VP `5018`) + Modbus PDF.<br>**Unit, very high:** Data › Battery in `W`, 0 dp, and the panel photo's `19W` + 18kPV manual p.30 home figure `5117W` + Modbus PDF 1 W |

### IR 107 — BatVoltSample_INV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 107 108` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** u16 `0x200099de`; VP `5011` carries the same value (same-RAM proven).
- **Shown as:** Data › Battery (p13) `Vbat_Inv`, u16 3.1 digits, `V`.

#### Why these ratings (18kPV, IR 107)

| field | basis |
|---|---|
| IR 107 | **Name, very high:** LCD `Vbat_Inv` + the Data › Battery figure of the [older manual revisions](../provenance.md#older-18kpv-manual-revisions) (v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57), which has the label in the same place as LCD p13 + Modbus PDF.<br>**Unit, very high:** LCD 0.1 V, 1 dp + [LCD Menu Map](../provenance.md#the-18kpv-lcd-menu-map) p.14 glossary (`Vbat_Inv`, in V; linked from the 18kPV manual's p.52 QR code, so it counts as part of the manual) + Modbus PDF 0.1 V |

The current 18kPV manual is silent: it has no Data pages (its §9.2 LCD chapter, pp.46-52, shows only the home screen and
the settings pages; searched also for "sampl", "battery voltage", "Vbat"). The older revisions' figure shows no value, and
no revision's text describes this sample.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 4 | Vbat | V | 0.1 | 1 | yes | very high | yes (area 3 (battery), page 1; LCD traced) |
| IR 5 b0-7 | SOC | % | 1 | 0 | yes | very high | yes (area 3 (battery), page 2; LCD traced) |
| IR 5 b8-15 | SOH | % | 1 | 0 | no | very high | no |
| IR 10 | Pcharge | W | 1 | 0 | yes | very high | yes (area 3 (battery), page 3; LCD traced) |
| IR 11 | Pdischarge | W | 1 | 0 | yes | very high | yes (area 3 (battery), page 3; LCD traced) |
| IR 107 | BatVoltSample_INV | V | 0.1 | 1 | no | very high | no |

<!-- End of the generated part. -->

### IR 4 — Vbat (battery voltage)

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

- **Served from:** u16 `0x200070d2` raw.
- **Shown as:** LCD area 3 (battery), page 1 of 4, 1 dp. Values too large for the panel clamp at `999`.

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 4 | **very high:** LCD trace + 6000XP manual p.38 (area 3, lithium battery cycle: battery voltage in V) + Modbus PDF. Seeding `0x200070d2` with 456/5678/271 shows 45.6/999/27.1, i.e. register × 0.1 (`tools/seg6k.py`; areas are the manual's p.37 LCD areas). 6000XP panel photos 1 and 2 show `BAT.` `53.5 V`, `49.9 V`, `Li-ion` |

### IR 5 — SOC / SOH

- **Served from:** byte `0x200070d0` (SOC) and byte `0x200070d1` (SOH).
- **Shown as:** SOC only, on LCD area 3 (battery), page 2 of 4.

#### Why these ratings (6000XP, IR 5)

| field | basis |
|---|---|
| IR 5 low byte | **very high:** LCD trace + 6000XP manual p.38 (area 3, lithium battery cycle: SOC in %) + Modbus PDF. Seeding `0x200070d0` with 37/86 shows 37/86; seeding `0x200070d1` alone changes nothing (`tools/seg6k.py`; areas are the manual's p.37 LCD areas) |
| IR 5 high byte | **very high:** ARM-parity rule A, kind 2: the same BMS CAN frames through both images' CAN1 receive path give the same served value in 12/12 runs, varying in 10 (`tools/parity6k.py can`), so the 12000XP's rating carries over ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). The Modbus PDF is the only document naming it; the 6000XP manual is silent |

### IR 10-11 — Pcharge / Pdischarge

#### Where the data comes from (6000XP)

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

#### Why these ratings (6000XP, IR 10-11)

| field | basis |
|---|---|
| IR 10, 11 | **very high** by [rule A](../provenance.md#6000xp-lift-rules-owner-decision-2026-12), kind 3, which carries the 12000XP's rating over: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 31 (IR 10) and 19 (IR 11) (`tools/parity6k.py power`; [docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). The LCD trace and the 6000XP manual p.38 (battery power in kW, direction not stated) back it up |

### IR 107 — BatVoltSample_INV

- **Served from:** u16 `0x20006a80` ÷ 10.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`), and the 6000XP manual v1.7.3 is silent.

#### Why these ratings (6000XP, IR 107)

| field | basis |
|---|---|
| IR 107 | **very high** by [rule A](../provenance.md#6000xp-lift-rules-owner-decision-2026-12), kind 1, which carries the 12000XP's rating over: both `0x49` tag parsers store it from tag 1 `+0x15` (BE16) and both getters apply the same transform (`tools/tag49_map.py`; [docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). On its own, only the Modbus PDF names it |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 4 | Vbat | V | 0.1 | 1 | no | high | no |
| IR 5 b0-7 | SOC | % | 1 | 0 | no | high | no |
| IR 5 b8-15 | SOH | % | 1 | 0 | no | high | no |
| IR 10 | Pcharge | W | 1 | 0 | no | high | no |
| IR 11 | Pdischarge | W | 1 | 0 | no | high | no |
| IR 107 | BatVoltSample_INV | V | 0.1 | 1 | no | high | no |

<!-- End of the generated part. -->

### IR 4 — Vbat (battery voltage)

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 4 | battery voltage + 0.5 V: the App keeps the frame's 0.1 V word times 10, adds 50 and divides by 10 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 4 | **high:** Monitor Center (XR 60) shows `vBat(V)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), and its value times the battery current gives the battery power. Also the battery's CAN frame `0x356` word 0 comes out here plus 5, so it must be in 0.1 V; the 0.01 V of the other models reads ten times too high (emulated) |

### IR 5 — SOC / SOH

#### Where each register lives (XR 60, IR 5)

| reg | served from |
|---|---|
| IR 5 | `0x2000eb70` u8, `0x2000c350` u8 |

#### Why these ratings (XR 60, IR 5)

| field | basis |
|---|---|
| IR 5 low byte, IR 5 high byte | **high:** Monitor Center (XR 60) shows SOC and SOH in % for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also CAN frame `0x355` SOC and SOH bytes come out here; seeded 67 and 93 read back `0x5d43` |

### IR 10-11 — Pcharge / Pdischarge

#### Where each register lives (XR 60, IR 10-11)

| reg | served from |
|---|---|
| IR 10 | `0x2000e894` u32 ÷ 10 |
| IR 11 | `0x2000e8a4` u32 ÷ 10 |

#### Why these ratings (XR 60, IR 10-11)

| field | basis |
|---|---|
| IR 10 | **high:** Monitor Center (XR 60) shows `pCharge(W)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), and it adds up to the energy counter. Also `0x0806b47c` copies the word that feeds the charge energy counter (IR 33); the energy counters give its unit: the word behind it adds up to 0.1 kWh in the matching counter. If the power flows don't add up, the firmware shows an estimate instead |
| IR 11 | **high:** Monitor Center (XR 60) shows `pDisCharge(W)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), and it adds up to the energy counter. Also `0x0806b47c` copies the word that feeds the discharge energy counter (IR 34); the energy counters give its unit: the word behind it adds up to 0.1 kWh in the matching counter |

### IR 107 — BatVoltSample_INV

#### Where each register lives (XR 60, IR 107)

| reg | served from |
|---|---|
| IR 107 | `0x2000e9f0` u16 |

#### Why these ratings (XR 60, IR 107)

| field | basis |
|---|---|
| IR 107 | **high:** Monitor Center (XR 60) shows `Vbat_Inv(V)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), within 0.3 V of the battery's own figure. Also the firmware compares it with the battery voltage limits HR 194, 195, 213, 222 and 223, so it is on their 0.1 V scale |

## Evidence

### IR 4 — Vbat (battery voltage)

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 4 Vbat | Modbus PDF p.8 | `Vbat` | battery voltage, 0.1 V |
|  | 12000XP HMI | `Vbat:` Data › Battery p1; overview area 4 (no label) | 0.1 V, 1 dp on both |
|  | 12000XP manual p.49, p.44 | `Vbat` (Battery tab); area 4 `Battery information and data` | battery voltage, listed apart from the inverter-sampled `Vbat_Inv` |
|  | Lux SNA-US 12K manual p.28 | `Battery (1)` (Data page) | the page carries the battery voltage |
|  | 18kPV LCD | `Vbat` Data › Battery (p13); home (p8) under the SOC | 0.1 V, 1 dp |
|  | 18kPV manual p.30; LCD Menu Map p.14 | home figure `51.9V` beside the battery icon; `Vbat` (glossary) | battery voltage in V, taken from the BMS or, in lead-acid mode, the inverter |
|  | 6000XP LCD | area 3 (battery), page 1 (no label) | 0.1 V, 1 dp (clamps at `999`) |
|  | 6000XP manual p.38 | area 3 `Voltage (V)` (lithium cycle) | the battery area cycles voltage, SOC, power and capacity |
|  | Monitor Center Overview p.12, p.14 | `vBat(V)` (Chart › Battery); `Vb/SOC` (Data History) | battery voltage; the history pair is for spotting over-charge or over-discharge |
|  | Monitor Center chapters: 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39); 18kPV manual v2.4.2 p.61 | `vBat (V)`; `Vb/SOC` | as the Overview |

| field | our description vs the Monitor Center |
|---|---|
| IR 4 Vbat | adds: the 0.1 V scale and the battery-type source switch |

#### Trace evidence (12000XP)

- **Modbus end:** `sub_0801deec` case 4 (`0x0801e4e4`) = `ldrh [0x2000d7b2]`, raw (probe `0x1234 → 0x1234`).
- **HMI end:** Battery-tab filler `sub_0800ded2` copies `0x2000d7b2` raw into row `Vbat:` (fmt 0 = 0.1 V). Overview battery block `sub_0800af68` prints it via the digit helper as `NN.N` + `V` (`0x0800b0b8`), and on lead-acid also uses it for the gauge level (thresholds 46.9/48.1/49.3/50.5 V → 20/40/60/80/100 %, `0x0800b060`).
- **Render check** (seeding at draw-function entry, since `fn_FreedWON` rewrites the block): lithium, `0x2000d7b2 = 532` → `Vbat: 53.2V` (Data › Battery) and `87% 53.2V` (overview); lead-acid seed → overview `53.2V` with no SOC text.

#### Names and terminology

- The Modbus PDF, the 12000XP HMI and the 12000XP manual all use `Vbat`. None of them says that the value is BMS-sourced
  on lithium and inverter-sampled on lead-acid.

### IR 5 — SOC / SOH

#### Labels by source (IR 5)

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

#### Trace evidence (12000XP, IR 5)

- **Modbus end:** `sub_0801deec` case 5 (`0x0801e4ee`): `ldrb r1,[0x2000d7b1]; lsl #8; ldrb r0,[0x2000d7b0]; uxtab` → `(SOH << 8) | SOC` (probe bytes `0x34/0x34 → 0x3434`).
- **HMI end:** `sub_0800ded2` stores `0x2000d7b0` into row `SOC:` and `0x2000c53c` into row `SOH:` (both fmt 4). The overview `sub_0800af68` prints SOC as two digits + `%` (or `100%`) only when the battery type is not lead-acid, and uses it for the 5-step battery gauge.
- **Render check** (seeded at draw entry): lithium, `0x2000d7b0 = 87`, `0x2000c53c = 99` → `SOC: 87%`, `SOH: 99%` (Data › Battery), `87%` on the overview; `0x2000d7b0 = 100` → overview `100%`, full gauge. Lead-acid → overview shows no SOC text.

#### Names and terminology (IR 5)

- Modbus PDF calls SOC "battery capacity", the 12000XP manual "battery remaining power", the 18kPV manual "battery SOC"; all mean state of charge (the HMI/LCD just says `SOC`).
- On lead-acid, SOC is the firmware's voltage-based estimate, not a BMS value; no document says so.

### IR 10-11 — Pcharge / Pdischarge

#### Labels by source (IR 10-11)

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

#### Trace evidence (12000XP, IR 10-11)

- **Modbus end:** `sub_0801deec` case 10 (`0x0801e542`) = `ldr [0x2000d108]; udiv #10`; case 11 (`0x0801e552`) = `ldr [0x2000d104]; udiv #10` (probe `0x1234 → 0x01d2`).
- **HMI end:** Battery-tab filler `sub_0800ded2` (`0x0800dee8`-`0x0800defc`) loads `0x2000d104` and `0x2000d108` together, stores `0x2000d108` → row `Pchg:` and `0x2000d104` → row `Pdischg:` (fmt 3 = 0.1 W), and derives row `Ibat:` = `(Pdischg + Pchg) × 10 / Vbat` (unsigned, 0.1 A). That is why `tools/hmi_data_trace.py` lists both RAMs against `Pchg:` and none against `Pdischg:`, an artefact of the probe, not two sources. Overview `sub_0800af68` (`0x0800b108`) prints `0x2000d104` if non-zero, else `0x2000d108`, ÷ 10, whole W; the arrow direction is chosen by which of the two is ≥ 500 (50.0 W).
- **Render check** (seeded at draw entry): `0x2000d108 = 12345`, `0x2000d104 = 0`, `Vbat = 53.2 V` → `Pchg: 1234.5W`, `Pdischg: 0.0W`, `Ibat: 23.2A`; overview `1234W` with arrows into the battery. `0x2000d104 = 6789`, `0x2000d108 = 0` → `Pchg: 0.0W`, `Pdischg: 678.9W`, `Ibat: 12.7A`; overview `678W`, arrows out of the battery.

#### Names and terminology (IR 10-11)

- The Modbus PDF's `Pcharge` / `Pdischarge`, the `Pchg` / `Pdischg` of the HMI, the 12000XP manual and the 18kPV LCD, and the
  18kPV manual's "battery charging/discharging power" are the same quantities.
- HMI `Ibat` is not a measured current here: the Battery tab works it out from power ÷ voltage and it has no sign. There is no IR for it in this range.

### IR 107 — BatVoltSample_INV

#### Labels by source (IR 107)

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 107 BatVoltSample_INV | Modbus PDF p.11 | `BatVoltSample_INV` | battery voltage as the inverter samples it, 0.1 V |
|  | 12000XP HMI | `Vbat_Inv:` Data › Battery p1 | shown at 0.1 V, 1 dp |
|  | 12000XP manual p.49 (Fig 14.7) | `Vbat_Inv` | the inverter's own battery-voltage sample |
|  | 18kPV LCD | `Vbat_Inv` Data › Battery (p13) | 0.1 V, 1 dp |
|  | 18kPV manual v2.4.2 p.76 (Data › Battery figure); LCD Menu Map p.14 | `Vbat_Inv` | battery voltage in V, from the inverter's sampling (as opposed to the BMS reading) |
|  | Monitor Center Overview p.12 (Data › Chart, Internal Sample 1) | `Vbat_Inv(V)` | a battery voltage sample taken after the boost stage |

| field | our description vs the Monitor Center |
|---|---|
| IR 107 BatVoltSample_INV | corrects: its "after boost" doesn't fit — the same sample doubles as IR 4 Vbat on lead-acid, i.e. a pack-side voltage; adds: scale and source |

#### Trace evidence (12000XP, IR 107)

- **Modbus end:** `sub_0801deec` case 107 (`0x0801e964`) = `ldrh [0x2000ce66]` (USART2 bank `0x2000ce5c + 0x0a`), `sdiv #10` (probe `0x1234 → 0x01d2`). The bank word is written by the tag-1 parser `sub_08025ab8` (`0x08025bae`, a BE16 read of the frame).
- **HMI end:** Battery-tab filler `sub_0800ded2` (`0x0800df02`-`0x0800df0c`) loads the same halfword and multiplies by `0xcccd >> 19` (= ÷ 10) into row `Vbat_Inv:` (fmt 0 = 0.1 V).
- **Render check** (seeded at draw entry): `0x2000ce66 = 5321` → `Vbat_Inv: 53.2V`. **Black-box serve:** factory image, USART2 fake bank `+0x0a = 530` → IR 107 = 53
  (Vpv1, which is served verbatim, read back unchanged in the same run).

#### Names and terminology (IR 107)

- The Modbus PDF's `BatVoltSample_INV` and the `Vbat_Inv` of the HMI, the LCD and the 12000XP manual are the same quantity.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **IR 10, 11 and HR 101 on the 6000XP (factory):** [`test_6000xp_power_factory_only.py`](../../../../tests/test_6000xp_power_factory_only.py) (`make test-6000xp-power`) `test_sun_charges_the_battery`, `test_load_in_an_outage_comes_from_the_battery` and `test_full_battery_takes_nothing`: charge and discharge power, and no charging at the charge voltage.  HR 101 = 20 A with sun: [`test_6000xp_pv_factory_only.py`](../../../../tests/test_6000xp_pv_factory_only.py) `test_bus_voltage_limits_the_power`.
- **IR 4, 5, 10, 11 and 107 on the XR 60 (factory):** [`test_xr60_link_factory_only.py`](../../../../tests/test_xr60_link_factory_only.py) (`make test-xr60-link`) `test_battery_values_reach_modbus`, `test_charges_with_the_power_set`, `test_off_grid_output_and_load`; [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py) (`make test-regressions`) `test_a_lost_battery_warns`: charge level 0 after a minute without the battery.

### IR 4 — Vbat (battery voltage)

- **IR 4 (Vbat):** battery CAN — [`test_arm_sim.py`](../../../../tests/test_arm_sim.py) `test_can_battery_telemetry_reaches_modbus` (0x356 voltage, 0.01 V → 0.1 V); decoder unit test [`test_bms_can.c`](../../../../tests/test_bms_can.c) (0x356 voltage).

### IR 5 — SOC / SOH

- **IR 5 (SOC/SOH):** battery CAN — [`test_arm_sim.py`](../../../../tests/test_arm_sim.py) `test_can_battery_telemetry_reaches_modbus` (0x355 → `(SOH<<8)|SOC`); decoder [`test_bms_can.c`](../../../../tests/test_bms_can.c) (0x355).

### IR 10-11 — Pcharge / Pdischarge

- **IR 10 / IR 11 (Pcharge/Pdischarge):** ARM-computed sign-split of the battery power, scaled on serve (T07) — [`test_telemetry.py`](../../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../../tests/telemetry_contract.py) confirm `IR = (uint16_t)(internal_0.1W / 10)`. The getter applies no sign clamp of its own, so the charge/discharge split (each ≥ 0) is done upstream in the compute. Host [`test_telemetry.c`](../../../../tests/test_telemetry.c).

### IR 107 — BatVoltSample_INV

- **Bank → IR serve (T07b):** [`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY["batv_inv"]` = bank `+0x0a` → IR 107, **asserted at scale 0.1 (bank 0.01 V served ÷10, the factory's transform; corrected 2026-12)**. Our firmware's serve (`src/safety/safety_cpu.c`) is checked by [`test_arm_sim_self_only.py`](../../../../tests/test_arm_sim_self_only.py) `test_safety_cpu_telemetry_reaches_modbus`; the factory getter validates the same offset in [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) when run on a ceaa-07xx image. The tag-1 wire path (frame `+0x15` → bank `+0x0a`) is documented in [`docs/33`](../../../33-usart2-telemetry-bank.md).

## History

### IR 4 — Vbat (battery voltage)

- The block a slave reloads when its BMS link is lost was once described as "a 20-byte default image". It is the
  battery image relayed from the parallel master (docs/52).
- An early note called the source of IR 4 "not yet pinned", with an open item to trace the getter. Both are closed by the
  battery-type table.

### IR 5 — SOC / SOH

- 2026-12: 18kPV SOH raised from medium to very high. No manual figure shows a value, but the LCD Menu Map, which counts
  as part of the manual, gives its unit as %.
- 2026-12: 6000XP SOH raised from low (Modbus PDF only) to very high by ARM-parity rule A.

### IR 10-11 — Pcharge / Pdischarge

- 18kPV unit raised from high to very high. It was held back because the V18 LCD files format the home field (VP `5018`)
  as `kW`, 1 dp; the panel photo shows whole watts.
- 2026-12: 6000XP raised from high (LCD trace + manual) to very high by the ARM-parity rule.

### IR 107 — BatVoltSample_INV

- 2026-12: the bank word was found to be 0.01 V, served ÷ 10. [`docs/33`](../../../33-usart2-telemetry-bank.md) had listed
  bank `+0x0a` as 0.1 V, the contract [`tests/arm_sim_contract.py`](../../../../tests/arm_sim_contract.py) expected it served
  verbatim, and our firmware (`src/safety/safety_cpu.c`) served it verbatim, 10× the factory value. The factory run of
  `test_safety_cpu_telemetry_reaches_modbus` failed on it (raw 530 → IR 107 = 53). All three were fixed, and the test
  passes on both images.
- 2026-12: 18kPV raised from medium to very high: the name once the older manual revisions' figure counted, the unit once
  the LCD Menu Map glossary did.
- 2026-12: 6000XP raised from low (Modbus PDF only) to very high by the ARM-parity rule.
