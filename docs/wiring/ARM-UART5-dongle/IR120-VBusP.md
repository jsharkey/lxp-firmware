# IR 120 — VBusP (half-bus voltage)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 120 | VBusP | Positive half-bus voltage | Voltage of the positive half of the DC bus. **12000XP:** The negative half is IR 554. | HMI trace |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 120 there is [always 0](GB-IR120_130-status-frequency.md).
- **0.1 V, 1 dp, on every model.**
- **It is the positive half only,** not the whole bus. The negative half (`VbusN`) has no register in IR 0-199: the
  12000XP serves it as **IR 554** ([`IR521_598`](IR521_598-extended-block.md)), and the 18kPV doesn't serve it.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 120 | VBusP | V | 0.1 | 1 | yes | very high | no |

- **Served from:** u16 `0x2000ce6e`, raw: the USART2 bank at `BANK+0x12`, relayed over USART2
  ([`docs/33`](../../33-usart2-telemetry-bank.md)).
- **Shown as:** `VbusP:` Data › Other, row 6 left, 0.1 V, 1 dp (`120.3V`).

### Why these ratings

| field | basis |
|---|---|
| IR 120 | **very high:** HMI `VbusP` 0.1 V + 12000XP manual p.51 (Fig 14.13) + Modbus PDF p.11. The wording differs ([names](#names-and-terminology)) but the field is the same |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 120 121` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 120 | VBusP | V | 0.1 | 1 | yes | very high | no |

- **Served from:** u16 `0x200099ea`; VP `507A` carries the same value (same-RAM proven).
- **Shown as:** Data › Other (p16) `VbusP/VbusN`, first value, u16 3.1 `V`.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 120 | **very high.** **Name:** LCD `VbusP/VbusN`, first value + 18kPV manual v2.4.2 p.76 (Data › Other figure, same label in the same place; also v2.1 p.81, v1.3.0 p.57; [older revisions](provenance.md#older-18kpv-manual-revisions)) + Modbus PDF. **Unit:** LCD 0.1 V, 1 dp + [18kPV LCD Menu Map](provenance.md#the-18kpv-lcd-menu-map) p.15 glossary (`VbusP/VbusN`, bus voltages in V) + Modbus PDF |

The current 18kPV manual names no bus-voltage reading. Its §9.2 LCD chapter (pp.46-52) has no Data pages, and the p.30
home figure has no bus voltage. Its only bus mention is the fault "Vbus over range" (DC bus voltage too high, p.69). The
older figure shows no value, so it supports the name and not the unit. The LCD Menu Map counts as part of the manual, which
links it from its p.52 QR code.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 120 | VBusP | V | 0.1 | 1 | no | very high | no |

- **Served from:** u16 `0x20006a88`, raw.
- **Shown as:** nothing. It isn't on the emulated segment LCD (`tools/seg6k.py`), and the 6000XP manual is silent.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 120 | **very high:** the 12000XP's rating carries over by ARM-parity rule A, kind 1 ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)): both `0x49` tag parsers store it from tag 1 `+0x25` (BE16), and both getters apply the same transform (`tools/tag49_map.py`). On this model alone the only source is the Modbus PDF |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 120 | VBusP | V | 0.1 | 1 | no | low name, medium unit | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 120 | `0x2000e9fc` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 120 | **low name, medium unit:** the DSP converts it with the same factor as IR 38 (📖), so 0.1 V. That it is half the bus is Modbus PDF only |

## Evidence

### Labels by source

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

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 120 reads `0x2000ce6e` (u16, `BANK+0x12`), raw copy (probe `0x1234 → 0x1234`).
- **HMI end:** Other-tab filler `sub_0800e60a` copies `BANK+0x12` raw into `VbusP:` (fmt 0).
- **Render check:** seeded `0x2000ce6a=3801`, `0x2000ce6c=3902`, `0x2000ce6e=1203`, `0x2000ce70=1104` (with `--reseed`) → Data › Other shows `Vbus1: 380.1V`, `Vbus2: 390.2V`, `VbusP: 120.3V`, `VbusN: 110.4V`.

### Names and terminology

- Modbus PDF "half BUS voltage", 12000XP manual "positive BUS voltage" and HMI/LCD `VbusP` are the same field, the positive
  half of a split DC bus.
- **`VbusN`:** the 12000XP HMI's `VbusN:` row reads `BANK+0x14` (`0x2000ce70`, 0.1 V; 12000XP manual "negative BUS voltage",
  p.51). No IR 0-199 getter case reads that address (`tools/reg_ram_trace.py` sweep). IR 121, the next slot, is GenVolt.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 120 (VBusP):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`vbus_p`, half-BUS voltage), asserted by `test_safety_cpu_telemetry_reaches_modbus`.

## History

- 2026-12: IR 120 on the 18kPV went from medium to very high. The name rose with the older manual revisions' Data › Other
  figure, and the unit with the LCD Menu Map; before those, the LCD was the only rating signal.
- 2026-12: IR 120 on the 6000XP went from low to very high, by ARM-parity rule A.
