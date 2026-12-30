# Inverter power, current and bus voltage

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 18kPV IR 19, HR 63; 6000XP HR 63; XR 60 HR 63.

**Also on this subject:**

- [diagnostics](diagnostics.md): IR 554 Negative half-bus voltage

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 16 | Pinv | Inverter output power | Power from DC to AC that the inverter puts out on its AC side. **12000XP:** The positive half of one signed word, so it is 0 while Prec isn't. **18kPV:** Non-zero only in states that invert. | HMI trace |
| IR 17 | Prec | AC-charging power | Power that the inverter draws from its AC side to charge the battery. **12000XP:** The negative half of the word Pinv comes from. **18kPV:** Non-zero only in states that charge from AC. | HMI trace |
| IR 18 | IinvRMS | Inverter output current | Inverter output current, RMS. Which point of the circuit it measures isn't traced. **12000XP:** Moves in steps of 0.1 A. Leg L1 only: the same measurement as IR 546. **18kPV:** Leg 1 on split phase. The firmware multiplies it by the grid voltage (IR 12) to get the apparent power, which confirms the scale. **6000XP:** Moves in steps of 0.1 A. Leg L1 only: the same measurement as IR 546. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 19 | PF | Power factor | Power factor, encoded in two ranges by the Modbus PDF: 0-1000 is x / 1000, and 1000-2000 is (1000 - x) / 1000, taken as the other sign. The encoding is untested on the inverters with a screen. **12000XP:** Always 0: nothing was found that writes it. **18kPV:** Not a measurement: the power factor that the DSP is told to keep by the reactive-power settings (HR 59 and the HR 53-62 curves). From DSP 0x0E on at most 2000. **6000XP:** Always 0. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 38 | Vbus1 | DC bus 1 voltage | Voltage of internal DC bus 1. A diagnostic reading; no source says which physical bus it is. **18kPV:** In the state the emulator boots in, the same RAM feeds the LCD's VbusN. | HMI trace |
| IR 39 | Vbus2 | DC bus 2 voltage | Voltage of internal DC bus 2. A diagnostic reading. The half-bus voltage is IR 120. | HMI trace |
| IR 120 | VBusP | Positive half-bus voltage | Voltage of the positive half of the DC bus. **12000XP:** The negative half is IR 554. | HMI trace |

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | Power soft-start rate | How fast the output power rises after the unit connects. **12000XP:** Kept in steps of 10. **18kPV:** 1000 means from zero to full power in one minute. Works only with HR 21 bit 6 on. Some grid standards set another default, 100 to 200. The Modbus PDF's 1-4000 doesn't hold. **6000XP:** Kept in steps of 10. **XR 60:** Used only with HR 21 bit 6 set. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

<!-- End of the generated part. -->

## Behavior

### IR 16-17 — Pinv / Prec

- ⚠️ **Not on a GridBOSS.** IR 16 and 17 there are [the UPS currents](gridboss-voltages-powers.md).
- **1 W per count on every model.** Each value is held internally in 0.1 W and served ÷ 10.
- **Pinv is DC → AC, Prec is AC → DC.** On the 12000XP they are the two halves of one signed word, so they are never both
  non-zero.
- **The 18kPV publishes them by mode:** Pinv only in modes that invert, Prec in AC-charge modes
  ([IR 0](operating-state.md)).
- **Neither is grid import or export:** those are [IR 26-27](grid-power.md).

### IR 18 — IinvRMS (inverter current RMS)

- ⚠️ **Not on a GridBOSS.** IR 18 there is [the smart port 1 L1 current](gridboss-voltages-powers.md).
- **0.01 A per count, but 0.1 A real resolution** on the 12000XP and 6000XP: the firmware serves a 0.1 A word × 10, so the
  last digit is always 0. The 18kPV's source isn't traced, so neither is its resolution.
- **On no screen** of any model, and only the Modbus PDF names it. Which point of the circuit it measures isn't traced.

### IR 19 — PF (power factor)

- ⚠️ **Not on a GridBOSS.** IR 19 there is [the smart port 1 L2 current](gridboss-voltages-powers.md).
- **Decode the two ranges yourself:** 0-1000 is `x/1000`, and above 1000 is `(1000 - x)/1000`, the other sign
  (leading/capacitive). This comes only from the Modbus PDF, and no screen on any model shows PF.
- **Served raw on every model.** The source is traced only on the 12000XP (the safety CPU).

### IR 38-39 — Vbus1 / Vbus2

- ⚠️ **Not on a GridBOSS.** IR 38 and 39 there are [the smart port 3 powers](gridboss-voltages-powers.md).
- **Same scale everywhere:** 0.1 V per count, 0-65535, 1 dp, on all three models. Diagnostic readings.
- **The half-bus voltage is a separate register**, [IR 120](#ir-120--vbusp-half-bus-voltage).
- **No source says which physical bus "1" and "2" are.**

### IR 120 — VBusP (half-bus voltage)

- ⚠️ **Not on a GridBOSS.** IR 120 there is [always 0](gridboss-status.md).
- **0.1 V, 1 dp, on every model.**
- **It is the positive half only,** not the whole bus. The negative half (`VbusN`) has no register in IR 0-199: the
  12000XP serves it as **IR 554** ([`diagnostics`](diagnostics.md)), and the 18kPV doesn't serve it.

### HR 63 — PowerSoftStartSlope (loading rate)

- **Only the 18kPV does anything with it.** The 12000XP and 6000XP store it and serve it back, but nothing reads it.
- **The encoding differs.** The 12000XP and 6000XP keep one byte holding value ÷ 10, so a write is rounded down to a
  multiple of 10 (255 reads back as 250). The 18kPV stores the value as written.
- **The range differs:** 0-1000 on the 12000XP and 6000XP, 0-60000 on the 18kPV. The Modbus PDF's 1-4000 fits neither.
- **The unit is unsettled:** ‰/min (Modbus PDF), %/min (18kPV manual v2.4.2) or %Pn/min (Lux). See [Conflicts](#conflicts).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 16 | Pinv | W | 1 | 0 | yes | very high | no (user override: never on home; evidence alone: yes, area 6 flow-arrow choice) |
| IR 17 | Prec | W | 1 | 0 | yes | very high | no (user override: never on home; evidence alone: yes, area 6 flow-arrow choice) |
| IR 18 | IinvRMS | A | 0.01 | 2 | no | medium | no |
| IR 19 | PF | — | 0.001 | 3 | no | high name, low scale | no |
| IR 38 | Vbus1 | V | 0.1 | 1 | yes | very high | no |
| IR 39 | Vbus2 | V | 0.1 | 1 | yes | very high | no |
| IR 120 | VBusP | V | 0.1 | 1 | yes | very high | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | ‰/min | 1 | 0 | no | n/a (unused) | Modbus 0-1000 (100) |

<!-- End of the generated part. -->

### IR 16-17 — Pinv / Prec

> Firmware: `ceaa-07xx`.

#### Where the data comes from

| reg | served from | shown as |
|---|---|---|
| IR 16 | u32 `0x2000d114` ÷ 10 | `Pinv:` Data › Grid p1 row 5 left, 0.1 W, 1 dp (`2345.6W`) |
| IR 17 | u32 `0x2000d120` ÷ 10 | `Prec:` Data › Grid p1 row 5 right, 0.1 W, 1 dp (`3456.7W`) |

- **ARM-computed**, part of the derived `P*` telemetry ([`docs/22`](../../../22-arm-dsp-core-split.md)), not verbatim bank
  fields. Range 0-65535 (Modbus PDF, IR 16).
- **Source word** (traced, factory emulator): both come from one **signed** safety-CPU bank word (`0x2000ce5c+0x70`,
  0.1 W, filtered): positive → Pinv, negative → Prec. The same word feeds the load figures; see
  [Load powers](load-power.md#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived).
- **The register drops the tenth** of a watt that the HMI shows.
- **Not on the overview screen as a number:** its area 6 shows Pimport/Pexport ([IR 26-27](grid-power.md)).

#### Why these ratings

| field | basis |
|---|---|
| IR 16 | **very high, name and unit:** HMI `Pinv` + 12000XP manual p.50 (Fig 14.9, `0.0W`) + Modbus PDF p.8 (W) |
| IR 17 | **very high, name and unit:** HMI `Prec` + 12000XP manual p.50 (Fig 14.9, `0.0W`) + Modbus PDF p.8 (W) |

### IR 18 — IinvRMS (inverter current RMS)

- **Served from:** u16 `0x2000ce80` (`BANK+0x24` in the USART2 bank, [`docs/33`](../../../33-usart2-telemetry-bank.md)) × 10,
  truncated to 16 bits (`smulbb`). The bank word is 0.1 A and the register presents it at the Modbus PDF's 0.01 A.
- **Range:** 0-65535. A bank word above 6553 (655.3 A) would wrap, which isn't a practical concern.
- **Shown as:** nothing. No Data-menu row or overview element reads `0x2000ce80`.

#### Why these ratings (IR 18)

| field | basis |
|---|---|
| IR 18 | **medium**, name and unit: firmware trace + Modbus PDF p.8 (`IinvRMS`, 0.01 A). The getter's × 10 (probe `0x1234 → 0xb608`) is consistent with a 0.1 A bank word served at 0.01 A. No HMI row, and the 12000XP manual is silent (searched: inverter current, `Iinv`, RMS, output current) |

### IR 19 — PF (power factor)

- **Served from:** the USART2 bank word `BANK+0xaa` (`0x2000cf06`), raw. ⚠️ **It stays 0:** the App clears the word at start, no field of the DSP frame lands
  there, and no other writer was found, on the 12000XP and 6000XP ([docs/71](../../../71-xp-status-words.md)). An earlier note said it was relayed.
- **Shown as:** nothing.
- **Range and encoding (Modbus PDF):** 0-2000. `PF ∈ (0,1000] → x/1000`; `PF ∈ (1000,2000) → (1000-x)/1000`.

#### Why these ratings (IR 19)

| field | basis |
|---|---|
| IR 19 | **high name** (Monitor Center data page `PF(r)`; firmware trace + Modbus PDF p.8) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). No HMI row, and the 12000XP manual has power factor only as a spec-sheet rating. **Low scale:** the encoding is the Modbus PDF's alone, and nothing in the ARM decodes it |

### IR 38-39 — Vbus1 / Vbus2

| reg | served from | shown as |
|---|---|---|
| IR 38 | `0x2000ce6a` (`BANK+0x0e`) u16 raw | `Vbus1:` Data › Other row 5 left, 0.1 V, 1 dp |
| IR 39 | `0x2000ce6c` (`BANK+0x10`) u16 raw | `Vbus2:` Data › Other row 5 right, 0.1 V, 1 dp |

Both come from the USART2 safety bank ([`docs/33`](../../../33-usart2-telemetry-bank.md)).

#### Why these ratings (IR 38-39)

| field | basis |
|---|---|
| IR 38, IR 39 | **very high:** HMI `Vbus1:` / `Vbus2:` in 0.1 V + 12000XP manual p.51 (Fig 14.13, BUS1/BUS2 voltage in V, no example value) + Modbus PDF p.9 (0.1 V) |

### IR 120 — VBusP (half-bus voltage)

- **Served from:** u16 `0x2000ce6e`, raw: the USART2 bank at `BANK+0x12`, relayed over USART2
  ([`docs/33`](../../../33-usart2-telemetry-bank.md)).
- **Shown as:** `VbusP:` Data › Other, row 6 left, 0.1 V, 1 dp (`120.3V`).

#### Why these ratings (IR 120)

| field | basis |
|---|---|
| IR 120 | **very high:** HMI `VbusP` 0.1 V + 12000XP manual p.51 (Fig 14.13) + Modbus PDF p.11. The wording differs ([names](#names-and-terminology-ir-120)) but the field is the same |

### HR 63 — PowerSoftStartSlope (loading rate)

By name this is the soft-start loading rate: how fast the inverter ramps its output power after start-up or after a
disturbance (gentle re-connection), just below the grid-code protection block (HR 25-62) in the map. On this model the
stored value has no effect.

- **Served from:** byte `0x2000cd64` × 10. The default byte is 10, so HR 63 reads 100.
- **Shown as:** nothing.
- **Writes:** 0-1000 accepted and stored as value ÷ 10, truncated; 1001 and above get exception 3.
- **Config load:** a byte above 100 is reset to 10.
- **Ours differs:** the factory boots with 100, ours boots `0`. The T23 sweep lists it as **"known-diff: no HR default"**
  ([`regsweep_expected.py`](../../../../tests/regsweep_expected.py)), and it isn't yet in our persistence map
  ([`settings_map.h`](../../../../include/inv/settings_map.h)). That is a **settings-defaults gap** (T03/T12), not a live or
  computed register. To match, ours needs default 100 and the ÷10 byte store.

#### Why these ratings (HR 63)

| field | basis |
|---|---|
| HR 63 | **n/a (unused):** the only ARM code touching the byte is the defaults routine, sanitizer, getter and writer, and no byte of DSP blocks 0-15 moves ([sweep](#never-used-on-the-12000xp-or-6000xp)). **Name alone: medium** (a served, validated, persisted setting + Modbus PDF p.18). **Unit alone: low** (Modbus PDF only). **Range alone: conflict** ([Conflicts](#conflicts)). No HMI field or label string. The 12000XP manual is silent (searched: soft, ramp, slope, loading rate, reconnect, gradient; LCD §14, Monitor Center §16 pp.65-72; its only "slope" hits are the fan-speed slopes, p.59/p.71) |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 16 | Pinv | W | 1 | 0 | yes | very high | no (user override: never on home; evidence alone: yes, inverter flow arrow VP `5045`) |
| IR 17 | Prec | W | 1 | 0 | yes | very high | no (user override: never on home; evidence alone: yes, inverter flow arrow VP `5045`) |
| IR 18 | IinvRMS | A | 0.01 | 2 | no | medium | no |
| IR 19 | PF | — | 0.001 | 3 | no | low | no |
| IR 38 | Vbus1 | V | 0.1 | 1 | yes | very high | no |
| IR 39 | Vbus2 | V | 0.1 | 1 | yes | very high | no |
| IR 120 | VBusP | V | 0.1 | 1 | yes | very high | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | ‰/min | 1 | 0 | no | high | Modbus 0-60000 (1000) |

<!-- End of the generated part. -->

### IR 16-17 — Pinv / Prec

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 16 18` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 16 | u32 `0x200098b0` ÷ 10 | `5043` | Data › Grid (p14) `Pinv`, u16 5.0 digits, `W` |
| IR 17 | u32 `0x2000989c` ÷ 10 | `5044` | Data › Grid (p14) `Prec`, u16 5.0 digits, `W` |

On the home page (p8) both pick the inverter flow arrow, VP `5045` (1 = Pinv, 2 = Prec, 0 = neither; emulated). IR 16 is
also a term of the house figure VP `504D`, which is IR 114 ([IR 68-139](diagnostics.md)).

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 16, 17 | **Name, very high:** LCD `Pinv` / `Prec` + the Data › Grid figure of the [older manual revisions](../provenance.md#older-18kpv-manual-revisions) (v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57), which has both in row 5, as on LCD p14 + Modbus PDF.<br>**Unit, very high:** LCD `W` + [LCD Menu Map](../provenance.md#the-18kpv-lcd-menu-map) p.14 glossary (both in W; linked from the 18kPV manual's p.52 QR code, so it counts as part of the manual) + Modbus PDF |

- **Manual v2.7.6 is silent:** it doesn't describe the Data pages, and its home-screen text (p.47) lists grid import and
  export power but not these (searched: inverted, rectified, inverter power, `Pinv`, `Prec`). The older revisions' figure
  shows no value, no revision's text gives a unit, and the Monitor Center glossaries don't list either power.
- **VP `504D` is not evidence:** it is an unlabelled `kW` 4.1 field fed from IR 16 and IR 27, and carries the open Q16
  scale question.

### IR 18 — IinvRMS (inverter current RMS)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 6 60` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** u16 `0x200099f6`. What fills it isn't traced.
- **Shown as:** nothing. No LCD VP is filled from it.

#### Why these ratings (18kPV, IR 18)

| field | basis |
|---|---|
| IR 18 | **medium:** firmware trace (leg 1 on split phase, times the grid voltage gives the apparent power, [docs/74](../../../74-18kpv-status-words.md)) + Modbus PDF. The 18kPV manual is silent |

### IR 19 — PF (power factor)

- **Served from:** u16 `0x200099fa`.
- **Shown as:** nothing; no LCD VP is filled from that RAM (`tools/trace18k.py ir 6 60`).

#### Why these ratings (18kPV, IR 19)

| field | basis |
|---|---|
| IR 19 | **low:** Modbus PDF only. The 18kPV manual has power factor only in its spec table (full-load PF, reactive-power adjust range), not as a displayed value |

### IR 38-39 — Vbus1 / Vbus2

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 38 40` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 38 | u16 `0x200099e8` (selected by flag byte `0x20009b2c`) | `5078` | Data › Other (p16) `Vbus1/Vbus2`, first value, u16 3.1 `V` |
| IR 39 | u16 `0x200099ec` | `5079` | p16 `Vbus1/Vbus2`, second value |

The same RAM as IR 38 also fills `507B`, the second value of `VbusP/VbusN`. So on this build
the LCD's Vbus1 and VbusN show the same source, at least in the flag state the emulator boots in.

#### Why these ratings (18kPV, IR 38-39)

| field | basis |
|---|---|
| IR 38, IR 39 | **Name, very high:** LCD `Vbus1/Vbus2` (first and second value) + 18kPV manual v2.4.2 p.76, whose Data › Other figure has the same label in the same place (also v2.1 p.81, v1.3.0 p.57; [older revisions](../provenance.md#older-18kpv-manual-revisions)) + Modbus PDF p.9. **Unit, very high:** LCD 0.1 V + 18kPV LCD Menu Map p.15 glossary, bus voltages in V ([part of the manual](../provenance.md#the-18kpv-lcd-menu-map), linked from its p.52 QR code) + Modbus PDF 0.1 V |

The current 18kPV manual has no Data › Other description (searched: `Vbus`, "bus voltage", "BUS1"). Its figures show only
the home screen (p.30, p.47) and the settings pages (pp.47-52). Its one DC-bus mention is the *Vbus over range* fault
(§12.4, p.69), which names the fault, not this reading. No manual revision's figures give a value or unit.

### IR 120 — VBusP (half-bus voltage)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 120 121` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** u16 `0x200099ea`; VP `507A` carries the same value (same-RAM proven).
- **Shown as:** Data › Other (p16) `VbusP/VbusN`, first value, u16 3.1 `V`.

#### Why these ratings (18kPV, IR 120)

| field | basis |
|---|---|
| IR 120 | **very high.** **Name:** LCD `VbusP/VbusN`, first value + 18kPV manual v2.4.2 p.76 (Data › Other figure, same label in the same place; also v2.1 p.81, v1.3.0 p.57; [older revisions](../provenance.md#older-18kpv-manual-revisions)) + Modbus PDF. **Unit:** LCD 0.1 V, 1 dp + [18kPV LCD Menu Map](../provenance.md#the-18kpv-lcd-menu-map) p.15 glossary (`VbusP/VbusN`, bus voltages in V) + Modbus PDF |

The current 18kPV manual names no bus-voltage reading. Its §9.2 LCD chapter (pp.46-52) has no Data pages, and the p.30
home figure has no bus voltage. Its only bus mention is the fault "Vbus over range" (DC bus voltage too high, p.69). The
older figure shows no value, so it supports the name and not the unit. The LCD Menu Map counts as part of the manual, which
links it from its p.52 QR code.

### HR 63 — PowerSoftStartSlope (loading rate)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 63 64 --writes` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** u16 `0x20008950`, as written, with no ÷10 rounding.
- **Shown as:** nothing. No VP carries it.
- **Writes:** 0-60000 accepted; anything above is refused. The portal figure of the v2.4.2 manual (p.49) gives 1-100 %/min.
- **Used:** `RAMXREF_FW=reference/FAAB-1Bxx_20240528_App.bin tools/ramxref.py 0x20008950` finds a reader `sub_080232b4` that
  copies it big-endian into bytes `0x19`/`0x1a` of an outbound frame, right after a byte that is HR 65 (`0x20008909`) or a
  constant 100, depending on mode flags. That is block 0 of the settings frames to the DSP.
- **Unit, ✅ traced 2026-12:** 0.1 % of rated power per minute, with HR 21 bit 6 on. The DSP's step per mains cycle was run at 50 and 60 Hz
  ([docs/70](../../../70-18kpv-settings-traced.md#power-limits-and-ramps)).

#### Why these ratings (18kPV, HR 63)

| field | basis |
|---|---|
| HR 63 name | **high:** Monitor Center (18kPV manual v2.4.2 p.50, Installer Settings, `Power Soft Start Slope(%/min)`) + firmware trace + Modbus PDF + Lux LXP-LB-US 12K manual p.45 (Rule 21 enter service, `Ramp rate`: the output-power rise at start-up). No LCD field, and the 18kPV manual is silent (searched: soft, ramp, slope, loading rate, reconnect, gradient) |
| HR 63 unit | **high:** the DSP's ramp was run and gives 0.1 % of rated power per minute; the Monitor Center says %/min. Lux gives %Pn/min, default 20, adjustable 6-6000 (its min/max columns are swapped). The firmware's 60000 ceiling equals 6000 %Pn/min at 0.1 %/min, which is the Modbus PDF's ‰/min, not its "percent per minute" wording |
| HR 63 range | The firmware's ceiling agrees with Lux; the Modbus PDF's 1-4000 does not hold. The firmware also accepts 0-5, below Lux's minimum |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 16 | Pinv | W | 1 | 0 | no | very high | no |
| IR 17 | Prec | W | 1 | 0 | no | very high | no |
| IR 18 | IinvRMS | A | 0.01 | 2 | no | medium | no |
| IR 19 | PF | — | — | — | no | n/a (unused) | no |
| IR 38 | Vbus1 | V | 0.1 | 1 | no | very high | no |
| IR 39 | Vbus2 | V | 0.1 | 1 | no | very high | no |
| IR 120 | VBusP | V | 0.1 | 1 | no | very high | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | ‰/min | 1 | 0 | no | n/a (unused) | Modbus 0-1000 (100) |

<!-- End of the generated part. -->

### IR 16-17 — Pinv / Prec

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

- **Served from:** IR 16 u32 `0x20006b64` ÷ 10; IR 17 u32 `0x20006b70` ÷ 10.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`), and the 6000XP manual v1.7.3 is silent.

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 16, 17 | **very high** by [rule A](../provenance.md#6000xp-lift-rules-owner-decision-2026-12), kind 3, which carries the 12000XP's rating over: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 12 (IR 16) and 8 (IR 17) (`tools/parity6k.py power`; [docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). On their own, only the Modbus PDF names them |

### IR 18 — IinvRMS (inverter current RMS)

- **Served from:** u16 `0x20006a9c` × 10 (probe `0x1234` → `0xb608`), as on the 12000XP.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`). The 6000XP manual v1.7.3 is silent.

#### Why these ratings (6000XP, IR 18)

| field | basis |
|---|---|
| IR 18 | **medium** by [ARM-parity rule A](../provenance.md#6000xp-lift-rules-owner-decision-2026-12), kind 1: both `0x49` tag parsers store it from tag 2 `+0x21` (BE16) and both getters apply the same transform (`tools/tag49_map.py`), so the 12000XP's rating carries over ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). On its own the Modbus PDF is the only source |

### IR 19 — PF (power factor)

- **Served from:** u16 `0x20006b02` raw.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`).

#### Why these ratings (6000XP, IR 19)

| field | basis |
|---|---|
| IR 19 | **low:** Modbus PDF only; the 6000XP manual is silent |

### IR 38-39 — Vbus1 / Vbus2

#### Where each register lives (6000XP)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| IR 38 | Vbus1 | u16 `0x20006a84` raw | fault E017/E019 (p.58-59) mention BUS1/BUS2 voltage, but no reading of it |
| IR 39 | Vbus2 | u16 `0x20006a86` raw | fault E019 (p.59) mentions BUS2 voltage, but no reading of it |

Neither is shown on the emulated segment LCD (`tools/seg6k.py`).

#### Why these ratings (6000XP, IR 38-39)

| field | basis |
|---|---|
| IR 38, IR 39 | **very high:** the 12000XP's rating carries over by ARM-parity rule A, kind 1: both `0x49` tag parsers store them from tag 1 `+0x1b` and `+0x1d` (BE16), and both getters apply the same transform (`tools/tag49_map.py`, [docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). Of the 6000XP's own sources, only the Modbus PDF names them |

### IR 120 — VBusP (half-bus voltage)

- **Served from:** u16 `0x20006a88`, raw.
- **Shown as:** nothing. It isn't on the emulated segment LCD (`tools/seg6k.py`), and the 6000XP manual is silent.

#### Why these ratings (6000XP, IR 120)

| field | basis |
|---|---|
| IR 120 | **very high:** the 12000XP's rating carries over by ARM-parity rule A, kind 1 ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)): both `0x49` tag parsers store it from tag 1 `+0x25` (BE16), and both getters apply the same transform (`tools/tag49_map.py`). On this model alone the only source is the Modbus PDF |

### HR 63 — PowerSoftStartSlope (loading rate)

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

- **Served from:** byte `0x200068b4` × 10 (probe `0x1234` → `0x0208`).
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`).
- **Writes** (`tools/write6k.py`): 0-1000 accepted and rounded down to a multiple of 10, as on the 12000XP.
- **DSP push:** it goes out in block 8 `0x15`, which the DSP drops or never reads.

#### Why these ratings (6000XP, HR 63)

| field | basis |
|---|---|
| HR 63 | **n/a (unused):** the only ARM code touching the byte is the defaults routine, sanitizer, getter, writer and the block-8 staging. DSP `CCAA-xxxx12` has no block-8 case. On `ccaa-xx15xx` + `CCAA-xxxx15` the block is parsed into `0x9b08`, which nothing reads; the [rule](../provenance.md#never-used-fields-owner-decision-2026-12) accepts that proof ([sweep](#never-used-on-the-12000xp-or-6000xp)). The Modbus PDF is the only source for the name, its 1-4000 range doesn't match, and the 6000XP manual is silent |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 16 | Pinv | W | 1 | 0 | no | high | no |
| IR 17 | Prec | W | 1 | 0 | no | high | no |
| IR 18 | IinvRMS | A | 0.01 | 2 | no | medium | no |
| IR 19 | PF | — | 0.001 | 3 | no | high | no |
| IR 38 | Vbus1 | V | 0.1 | 1 | no | high | no |
| IR 39 | Vbus2 | V | 0.1 | 1 | no | high | no |
| IR 120 | VBusP | V | 0.1 | 1 | no | high | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | ‰/min | 1 | 0 | no | medium | Modbus 0-60000 (1000) |

<!-- End of the generated part. -->

### IR 16-17 — Pinv / Prec

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 16 | `0x2000e8a8` u32 ÷ 10 |
| IR 17 | `0x2000e890` u32 ÷ 10 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 16 | **high:** Monitor Center (XR 60) shows `Pinv(W)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also `0x0806b47c` copies the word that feeds the inverter energy counter (IR 31); the energy counters give its unit: the word behind it adds up to 0.1 kWh in the matching counter. If the power flows don't add up, the firmware shows an estimate instead |
| IR 17 | **high:** Monitor Center (XR 60) shows `Prec(W)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also `0x0806b47c` copies the word that feeds the AC-charge energy counter (IR 32); the energy counters give its unit: the word behind it adds up to 0.1 kWh in the matching counter |

### IR 18 — IinvRMS (inverter current RMS)

#### Where each register lives (XR 60, IR 18)

| reg | served from |
|---|---|
| IR 18 | `0x2000ea08` u16 |

#### Why these ratings (XR 60, IR 18)

| field | basis |
|---|---|
| IR 18 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py readings`): the DSP multiplies it by the off-grid voltage to get apparent power in 0.1 VA, which works out only with 0.01 A per count |

### IR 19 — PF (power factor)

#### Where each register lives (XR 60, IR 19)

| reg | served from |
|---|---|
| IR 19 | `0x2000ea0c` u16 |

#### Why these ratings (XR 60, IR 19)

| field | basis |
|---|---|
| IR 19 | **high:** Monitor Center (XR 60) shows `PF` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM and DSP together (`tools/xr60_behave.py reactive`): with a fixed power factor of 900, 1900, 800 or 1000 in HR 62 it reads the same number, and the reactive power matches it. So below 1000 is one sign and 1000-2000 the other |

### IR 38-39 — Vbus1 / Vbus2

#### Where each register lives (XR 60, IR 38-39)

| reg | served from |
|---|---|
| IR 38 | `0x2000eb9f` u8, `0x2000e9fa` u16 |
| IR 39 | `0x2000e9fe` u16 |

#### Why these ratings (XR 60, IR 38-39)

| field | basis |
|---|---|
| IR 38 | **high:** Monitor Center (XR 60) shows `vBus1(V)`, 370 V for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM and DSP together (`tools/xr60_behave.py readings`): the bus sample fault comes on when a PV input is more than 50.0 V above it. The manual describes that fault as the DC bus reading lower than the PV input |
| IR 39 | **high:** Monitor Center (XR 60) shows `vBus2(V)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also black-box on the ARM and DSP together (`tools/xr60_behave.py readings`): the same fault comes on when it is more than 50.0 V above IR 38, so it is a second bus reading on the same 0.1 V scale |

### IR 120 — VBusP (half-bus voltage)

#### Where each register lives (XR 60, IR 120)

| reg | served from |
|---|---|
| IR 120 | `0x2000e9fc` u16 |

#### Why these ratings (XR 60, IR 120)

| field | basis |
|---|---|
| IR 120 | **high:** Monitor Center (XR 60) shows `vBusP(V)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), and it is exactly half of IR 38 in all 200 stored samples. Also the DSP converts it with the same factor as IR 38 (📖), so 0.1 V. That it is half the bus is Modbus PDF only |

### HR 63 — PowerSoftStartSlope (loading rate)

#### Where each register lives (XR 60, HR 63)

| reg | served from |
|---|---|
| HR 63 | `0x2000d5d4` u16 |

#### Why these ratings (XR 60, HR 63)

| field | basis |
|---|---|
| HR 63 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): the power limit climbs by exactly this many ‰ of rated power per minute, at 50 and 60 Hz. HR 21 bit 6 turns the ramp on |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | — | — | — | no | n/a (inherited) | Modbus 0-60000 (1000) |

<!-- End of the generated part. -->

### HR 63 — PowerSoftStartSlope (loading rate)

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### IR 16-17 — Pinv / Prec

#### Labels by source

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
|  | others | — | silent (6000XP; no item in the Monitor Center's chart glossary: its `E_rec` p.13 is the energy counter, IR 32 and IR 48-49) |

The Monitor Center's data page has both, as `Pinv(r)(W)` and `Prec(r)(W)`, and agrees.

#### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 16 (`0x0801e5a2`) = `u32 [0x2000d0e4+0x30]` (`0x2000d114`) `udiv 10`; case 17 = `[0x2000d0e4+0x3c]` (`0x2000d120`) `udiv 10` (probe `0x1234 → 0x1d2`).
- **HMI end:** Grid-tab rows `Pinv:` ← `0x2000d114`, `Prec:` ← `0x2000d120`, raw, fmt 3 (0.1 W).
- **Composed:** IR = floor(RAM/10) W; HMI = RAM/10 W with one decimal — the register drops the tenth.
- **Render check:** the ARM recomputes these words every tick, so seeds were re-applied at entry of the Grid filler `sub_0800e1e0`: `d114=23456`, `d120=34567` → `Pinv: 2345.6W`, `Prec: 3456.7W`.

#### Names and terminology

- The Modbus PDF ("inverter output power (grid port)", "AC charging rectified power"), the 12000XP manual ("inverted" and
  "rectified" power) and the HMI (`Pinv`, `Prec`) mean the same quantities. The HMI uses the Modbus PDF's short names.

### IR 18 — IinvRMS (inverter current RMS)

#### Labels by source (IR 18)

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 18 IinvRMS | Modbus PDF p.8 | `IinvRMS` | inverter current RMS, 0.01 A |
|  | others | — | silent (no HMI/LCD field on any model; no EG4 or Lux manual entry; no Monitor Center item) |

The Monitor Center is silent on IR 18.

#### Trace evidence (12000XP, IR 18)

- **Modbus end:** IR getter `sub_0801deec` case 18 (`0x0801e5c2`): `ldrh [0x2000ce5c+0x24]` (`0x2000ce80`), `smulbb ×10`.
- **HMI end:** none — `hmi_data_trace.py` lists no row sourced from `0x2000ce80`; not rendered. `tools/ramxref.py 0x2000ce80` finds only the getter, the USART2 tag parser `sub_08025ab8` (writer) and the UART4 meter code `sub_0803cd88` (`0x0803d87a`, compares a value against it and bank `+0x34`/`+0x36` to set a status bit), none of them a display.

### IR 19 — PF (power factor)

#### Labels by source (IR 19)

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 19 PF | Modbus PDF p.8 | `PF` | power factor, 0.001 steps, 0-2000: up to 1000 reads as x/1000, above 1000 as (1000 − x)/1000 |
|  | others | — | silent (no HMI/LCD field on any model; the manuals give power factor only as a spec-sheet rating) |
|  | Monitor Center data page | `PF(r)` | shown for every model, no explanation of the number |

The Monitor Center's data page agrees on the name and doesn't explain the encoding.

#### Trace evidence (12000XP, IR 19)

- **Modbus end:** IR getter `sub_0801deec` case 19 (`0x0801e5d2`): `ldrh [0x2000ce5c+0xaa]` (`0x2000cf06`), raw
  (probe `0x1234 → 0x1234`).
- **HMI end:** none. No Data-menu row reads `0x2000cf06`; `tools/ramxref.py 0x2000cf06` finds only the IR getter (its
  writer is not resolved by the constant-base xref).

### IR 38-39 — Vbus1 / Vbus2

#### Labels by source (IR 38-39)

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 38 Vbus1 | Modbus PDF p.9 | `Vbus1` | bus 1 voltage, 0.1 V |
|  | 12000XP HMI | `Vbus1:` Data › Other | 0.1 V, 1 dp |
|  | 12000XP manual p.51 | `Vbus1` (Other tab) | voltage of BUS1 |
|  | Lux SNA-US 12K manual p.30 | `Other` (Data page) | the page carries the BUS1 voltage |
|  | 18kPV LCD | `Vbus1/Vbus2` Data › Other (p16), first value | 0.1 V, 1 dp |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `Vbus1/Vbus2` (Data › Other figure); `Vbus1/Vbus2` (glossary) | the voltage on the inverter's internal BUS1 |
|  | Monitor Center Overview p.12 | `vBus1(V)` (Chart › Internal Sample 1) | the first sample of the high-voltage bus |
| IR 39 Vbus2 | Modbus PDF p.9 | `Vbus2` | bus 2 voltage, 0.1 V |
|  | 12000XP HMI | `Vbus2:` Data › Other | 0.1 V, 1 dp |
|  | 12000XP manual p.51 | `Vbus2` (Other tab) | voltage of BUS2 |
|  | Lux SNA-US 12K manual p.30 | `Other` (Data page) | the page carries the BUS2 voltage |
|  | 18kPV LCD | `Vbus1/Vbus2` Data › Other (p16), second value | 0.1 V, 1 dp |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `Vbus1/Vbus2`; `Vbus1/Vbus2` | the voltage on the internal BUS2 |
|  | Monitor Center Overview p.12 | `vBus2(V)` (Chart › Internal Sample 1) | the second sample of the high-voltage bus |

| field | our description vs the Monitor Center |
|---|---|
| IR 38 Vbus1 | agrees (adds the 0.1 V scale) |
| IR 39 Vbus2 | agrees (adds the 0.1 V scale) |

#### Trace evidence (12000XP, IR 38-39)

- **Modbus end:** IR getter `sub_0801deec` cases 38/39 read `0x2000ce6a` / `0x2000ce6c` (u16, `BANK+0x0e`/`+0x10`), raw copies (probe `0x1234 → 0x1234`).
- **HMI end:** Other-tab filler `sub_0800e60a` copies `BANK+0x0e`/`+0x10` raw into rows `Vbus1:`/`Vbus2:` (fmt 0 = 0.1 V).
- **Render check:** seeded `0x2000ce6a=3801`, `0x2000ce6c=3902`, `0x2000ce6e=1203`, `0x2000ce70=1104` (with `--reseed`) → Data › Other shows `Vbus1: 380.1V`, `Vbus2: 390.2V`, `VbusP: 120.3V`, `VbusN: 110.4V`.

#### Names and terminology (IR 38-39)

- The Modbus PDF, the 12000XP HMI/manual and the 18kPV LCD all use `Vbus1`/`Vbus2`. Which physical bus (e.g. the two DC-link capacitor banks or the two DC/DC stages) "1" and "2" denote is not stated by any source.

### IR 120 — VBusP (half-bus voltage)

#### Labels by source (IR 120)

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 120 VBusP | Modbus PDF p.11 | `VBusP` | half of the DC bus voltage, 0.1 V |
|  | 12000XP HMI | `VbusP:` Data › Other, row 6 left | 0.1 V, 1 dp |
|  | 12000XP manual p.51 (Fig 14.13) | `VbusP` | the positive bus voltage |
|  | 18kPV LCD | `VbusP/VbusN` Data › Other (p16), first value | 0.1 V, 1 dp |
|  | 18kPV manual v2.4.2 p.76 (Data › Other figure); LCD Menu Map p.15 | `VbusP/VbusN` | positive half of the BUS1 voltage (VbusN the negative half), in V |
|  | Lux SNA-US 12K manual PDF page 34 (12000XP) | Other page | lists a positive bus voltage among the page's readings |
|  | Monitor Center Overview p.12 (Data › Chart, Internal Sample 1) | `vBusP(V)` | the total high-voltage (bus) sample |

| field | our description vs the Monitor Center |
|---|---|
| IR 120 VBusP | corrects: it calls this the *total* bus sample; the Modbus PDF, 12000XP manual and LCD Menu Map all say the positive half (a live magnitude isn't traced) |

#### Trace evidence (12000XP, IR 120)

- **Modbus end:** IR getter `sub_0801deec` case 120 reads `0x2000ce6e` (u16, `BANK+0x12`), raw copy (probe `0x1234 → 0x1234`).
- **HMI end:** Other-tab filler `sub_0800e60a` copies `BANK+0x12` raw into `VbusP:` (fmt 0).
- **Render check:** seeded `0x2000ce6a=3801`, `0x2000ce6c=3902`, `0x2000ce6e=1203`, `0x2000ce70=1104` (with `--reseed`) → Data › Other shows `Vbus1: 380.1V`, `Vbus2: 390.2V`, `VbusP: 120.3V`, `VbusN: 110.4V`.

#### Names and terminology (IR 120)

- Modbus PDF "half BUS voltage", 12000XP manual "positive BUS voltage" and HMI/LCD `VbusP` are the same field, the positive
  half of a split DC bus.
- **`VbusN`:** the 12000XP HMI's `VbusN:` row reads `BANK+0x14` (`0x2000ce70`, 0.1 V; 12000XP manual "negative BUS voltage",
  p.51). No IR 0-199 getter case reads that address (`tools/reg_ram_trace.py` sweep). IR 121, the next slot, is GenVolt.

### HR 63 — PowerSoftStartSlope (loading rate)

#### Labels by source (HR 63)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 63 PowerSoftStartSlope | Modbus PDF p.18 | `PowerSoftStartSlope` | loading rate: output-power rise per minute, ‰/min, 1-4000 (its text says percent) |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Ramp rate` | Rule 21 enter-service table: output-power rise at normal start-up, default 20 %Pn/min, adjustable 6-6000 (min/max columns swapped) |
|  | 18kPV manual v2.4.2 p.50 (Installer Settings, a Monitor Center chapter) | `Power Soft Start Slope(%/min)` | how fast the inverter brings grid input back after an outage |
|  | others | — | silent (no screen on any model; 12000XP, 18kPV v2.7.6 and 6000XP manuals and the Monitor Center Overview don't mention it) |

| field | our description vs the Monitor Center |
|---|---|
| HR 63 PowerSoftStartSlope | adds: the per-model encoding and range. The v2.4.2 "after an outage" reading is not traced, and its %/min unit doesn't settle the ‰ vs % question |

#### Trace evidence (12000XP, HR 63)

- **Modbus end (read):** getter `sub_0801d48c` @`0x0801da96`: `ldrb [0x2000cd64]` then `smulbb ×10` (probe `0x34 → 0x0208`). Boot value 100 (`tools/reg_ram_trace.py hr 63 64`).
- **Modbus end (write):** writer `sub_0801f596` @`0x08020760`: reject `≥0x3e9` (1001) with exception 3, else `sdiv /10` → `strb 0x2000cd64`, then set the change flag.
- **Defaults / sanitizer:** `sub_08012f06` stores byte 10. `sub_08013808` resets a byte ≥101 to 10.
- **HMI end:** `tools/ramxref.py 0x2000cd64 0x2000cd65` finds only those four functions (defaults, sanitizer, getter, writer). No HMI code reads it. A register-indexed or memcpy copy into a DSP block would not show in this search; the [DSP sweep](#never-used-on-the-12000xp-or-6000xp) covers that.
- **Render check:** not applicable (no screen field).

#### Never used on the 12000XP or 6000XP

Reader search and DSP sweep behind both `n/a (unused)` ratings ([rule](../provenance.md#never-used-fields-owner-decision-2026-12)):

- **12000XP (`ceaa-07xx`).** Readers of `0x2000cd64`: the defaults writer `sub_08012f06`, the sanitizer `sub_08013808` (a byte ≥101 → 10, clamp only), the getter `sub_0801d48c` and the writer `sub_0801f596`. A single-write sweep over DSP blocks 0-15, full frames, with HR 63 = 100 vs 500 and 0 vs 1000, each on a fresh boot: no byte moves. Block 9 `0x17`-`0x1b` is clock residue and is left out. Control: HR 21 bit 1 moves block 0 `0x2c`.
- **6000XP, ARM.** `ccaa-xx12xx`, byte `0x200068b4`: defaults `sub_08014d28`, sanitizer `sub_080157ec` (the same clamp), getter `sub_0803468c`, writer `sub_08036524`, and the block-8 staging routine `0x0801f0da` (only caller: the block-8 filler). `tools/dsppush6k.py` with 100 vs 500 and 0 vs 1000 moves only block 8 `0x15`. `ccaa-xx15xx`, byte `0x20009e00` (settings base `0x20009df8` + 8): the same five roles (`sub_08014e98`, `sub_08015b00`, `sub_08036750`, `sub_08038750`, staging `0x08020ee4`).
- **6000XP, DSP.** `CCAA-xxxx12` drops block 8. `CCAA-xxxx15` parses `0x15`-`0x18` into `0x9b08`, with HR 63 as the top byte, and nothing in that image reads `0x9b08`/`0x9b09` ([trace](grid-protection.md#hr-59-62-never-used-on-either-model)).
- **HMI:** no screen field on either model (12000XP: no HMI reader; 6000XP traced: no).

#### Conflicts

- **Unit:** the Modbus PDF gives ‰/min next to a description of "percent power increase per minute", a factor of 10 apart. On
  the 18kPV the 60000 ceiling and Lux's 6000 %Pn/min fit ‰/min, but the Monitor Center label says %/min and the stored
  scale isn't traced. Nothing on the 12000XP decides it.
- **12000XP range:** the factory takes 0-1000 in steps of 10; the Modbus PDF says 1-4000, so the factory rejects values the
  PDF allows. With the unit unsettled this may be a scale difference, not just a range one. Neither the HMI nor the
  12000XP manual can decide it.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

### IR 16-17 — Pinv / Prec

- **Load-power derivation (factory oracle):** `test_load_power_derivation` in [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) seeds the signed safety-CPU bank words and checks IR 16 / 17 (Pinv for a positive word, Prec for a negative one) on-grid and off-grid.
- **IR 16 / IR 17 (Pinv/Prec):** ARM-computed, scaled on serve (T07) — [`test_telemetry.py`](../../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../../tests/telemetry_contract.py) confirm `IR = (uint16_t)(internal_0.1W / 10)`. Host [`test_telemetry.c`](../../../../tests/test_telemetry.c).

### IR 18 — IinvRMS (inverter current RMS)

- **IR 18 (IinvRMS):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`iinv`, **served ×10** — the scale is part of the contract), asserted by `test_safety_cpu_telemetry_reaches_modbus`.

### IR 19 — PF (power factor)

- **Bank → IR serve (T07b):** [`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY["pf"]` = bank `+0xaa` → IR 19, served **verbatim** (the raw 0-2000 encoded value; the client decodes the range). Our firmware's serve (`src/safety/safety_cpu.c`) is checked by [`test_arm_sim_self_only.py`](../../../../tests/test_arm_sim_self_only.py) `test_safety_cpu_telemetry_reaches_modbus`; the factory getter validates the same offset in [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) when run on a ceaa-07xx image.

### IR 38-39 — Vbus1 / Vbus2

- **IR 38 / 39 (Vbus1/Vbus2):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`vbus1`/`vbus2`), asserted by `test_safety_cpu_telemetry_reaches_modbus`. The engine group-boundary test in [`test_modbus.c`](../../../../tests/test_modbus.c) also starts at 38.

### IR 120 — VBusP (half-bus voltage)

- **IR 120 (VBusP):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`vbus_p`, half-BUS voltage), asserted by `test_safety_cpu_telemetry_reaches_modbus`.

### HR 63 — PowerSoftStartSlope (loading rate)

- **Whole-surface parity (T23):** HR 63 is read on both images and diffed in
  [`test_regsweep.py`](../../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../../tests/regsweep_expected.py) — a tracked
  **known-diff: no-default** (ours boots 0). Adding it to the T03 `SETTINGS_MAP`
  persistence vectors (and our persistence map) is the follow-on.

## History

### IR 16-17 — Pinv / Prec

- 2026-12: 18kPV raised from medium to very high: the names once the older manual revisions' figure counted, the units once
  the LCD Menu Map glossary did.
- 2026-12: 6000XP raised from low (Modbus PDF only) to very high by the ARM-parity rule.

### IR 18 — IinvRMS (inverter current RMS)

- 2026-12: 6000XP raised from low (Modbus PDF only) to medium by ARM-parity rule A.

### IR 19 — PF (power factor)

No corrections recorded.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): the name of IR 19 on the 12000XP went from medium to high. Its scale is now rated apart, as low.

### IR 38-39 — Vbus1 / Vbus2

- 2026-12: 18kPV raised from medium to very high: the name once an older manual revision's Data › Other figure was found, the
  unit once the LCD Menu Map counted as part of the manual.
- 2026-12: 6000XP raised from low to very high by ARM-parity rule A.

### IR 120 — VBusP (half-bus voltage)

- 2026-12: IR 120 on the 18kPV went from medium to very high. The name rose with the older manual revisions' Data › Other
  figure, and the unit with the LCD Menu Map; before those, the LCD was the only rating signal.
- 2026-12: IR 120 on the 6000XP went from low to very high, by ARM-parity rule A.

### HR 63 — PowerSoftStartSlope (loading rate)

- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 63 on the 12000XP went from conflict to n/a (unused).
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 63 on the 18kPV went from medium to high name, medium unit.
- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 63 on the 6000XP went from low to n/a (unused).
- 2026-12: the GridBOSS section was added.
