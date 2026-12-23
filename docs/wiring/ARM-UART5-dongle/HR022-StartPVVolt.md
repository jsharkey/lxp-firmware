# HR 22 — StartPVVolt (PV start voltage)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 22 | StartPVVolt | PV start voltage | The PV voltage at which the unit starts to use PV. **12000XP/6000XP:** Not served. | HMI trace |

## Behavior

- **Only the 18kPV has this setting.** The 12000XP and 6000XP serve a constant 65, which isn't a voltage. A register map
  should mark HR 22 unsupported on those two.
- **Range:** the 18kPV takes 140.0-450.0 V, narrower than the Modbus PDF's 90.0-500.0 V (900-5000).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 22 | StartPVVolt | — | — | — | no | n/a (not served) | — |

- **Served from:** nothing. The getter returns a constant 65 without reading RAM.
- **Shown as:** nothing: no Settings or Data field and no label string.
- **Writes:** every func-`0x06` write is refused with exception 2
  ([docs/31 Q7/Q11](../../31-factory-quirks.md)), so nothing is stored or sent to the DSP through HR 22.
- **What the Modbus PDF intends** is a DSP power-stage setting: persisted to config flash and pushed to the DSP in the config
  snapshot over USART3 ([`docs/08`](../../08-arm-dsp-config-protocol.md), [`docs/10`](../../10-dsp-config-field-map.md),
  [`docs/wiring/ARM-USART3`](../../wiring/ARM-USART3-DSP/README.md)). Whether the DSP has its own PV-start threshold, fed some
  other way, isn't traced.

### Why these ratings

| field | basis |
|---|---|
| HR 22 | **n/a (not served):** constant 65, writes refused. Only the Modbus PDF names it: the HMI has no string for it (`reference/strings_xref.csv`), and the 12000XP manual has no such setting |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 22 23` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 22 | StartPVVolt | V | 0.1 | 1 | yes | very high | Modbus 1400-4500; PDF 900-5000 |

- **Served from:** u16 `0x20008902`, VP `5105`.
- **Shown as:** Advanced (p19, p54) `Vpv start (V)`, u16 3.1 entry field; shown on p27, p46 and p55.
- **Writes:** 1400-4500 are accepted and stored. Everything else is refused, including the cold-boot value 0.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 22 | **very high,** name and unit: LCD `Vpv start (V)`, one decimal, so 0.1 V + 18kPV manual p.50 (the Advanced figure is LCD p19 and shows the same box with its unit) + Modbus PDF (`StartPVVolt`, 0.1 V). The manual's text neither describes the setting nor gives a range, so the 140.0-450.0 V window is firmware-only |

The 18kPV manual's "unit startup voltage 100 VDC" (p.18) is the voltage at which the LCD powers up, not this setting.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 22 | StartPVVolt | — | — | — | no | n/a (not served) | — |

- **Served from:** nothing. The getter returns a constant 65 without reading RAM.
- **Shown as:** nothing. It isn't on the emulated segment LCD (`tools/seg6k.py`).

**Why this rating (6000XP):** not served, so there is no factory field to rate.

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 22 | StartPVVolt | V | 0.1 | 1 | no | medium | Modbus 1000-3700 (1200) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 22 | `0x2000d586` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 22 | **medium:** its write limits, 100.0-370.0 V, suit a PV start voltage (the manual gives 150 V as this unit's start voltage) |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 22 | StartPVVolt | — | — | — | no | n/a (inherited) | Modbus 1400-4500 (1400) |

- **Nothing uses it.** The GridBOSS has no solar input. Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 22 StartPVVolt | Modbus PDF p.15 | `StartPVVolt` | PV voltage at which the inverter starts working, 0.1 V, 900-5000 |
|  | 12000XP manual p.4 | — (spec table) | a fixed minimum startup voltage of 100 VDC; a product spec, not a setting |
|  | 18kPV LCD | `Vpv start (V)` Advanced (p19, p54; shown on p27, p46, p55) | editable, one decimal |
|  | 18kPV manual p.50 (Advanced figure); LCD Menu Map p.19 | `Vpv start (V)`; `Vpv Start (V)` | the lowest PV voltage the inverter accepts |
|  | Monitor Center Overview p.19, p.30 | `Start PV Volt (V)` | the PV voltage at which the MPPT starts using solar for loads and charging |

| field | our description vs the Monitor Center |
|---|---|
| HR 22 StartPVVolt | adds: the 18kPV range; narrows: on the 12000XP and 6000XP this register doesn't hold it |

### Trace evidence (12000XP)

- **Modbus end:** holding getter `sub_0801d48c` case 22 reads no RAM (`reads=[]`) and returns a constant `65` (`0x0041`),
  whatever the probe (`/home/user/trace/hr_ram.txt`). Black-box T24 sweep: writes of 899, 900, 5000 and 5001 are all
  `reject:2` ([`wrsem_expected.py`](../../../tests/wrsem_expected.py)).
- **HMI end and render check:** none, as there is no screen.

### Names and terminology

- The 12000XP manual's 100 VDC "min. startup voltage" (p.4) is the same concept the Modbus PDF register would configure
  (about raw `1000` at 0.1 V, inside the Modbus PDF's range). It is a product spec, and nothing ties it to HR 22 on this image.
- The Modbus PDF says writable, 900-5000. The 12000XP factory doesn't implement it (exception 2); ours does, an intentional
  divergence ([Q7](../../31-factory-quirks.md)).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Write probe (T04):** on `ceaa-07xx_vE_260214.bin` a func-`0x06` write to HR 22 returns
  Modbus exception 2 (ILLEGAL_ADDRESS) for any value and a read returns `65` — the
  register appears unimplemented/remapped on this image. Recorded as
  [`docs/31`](../../31-factory-quirks.md) **Q7**; not asserted in the common
  write-semantics test (ours implements HR 22, so the two intentionally differ).

## History

- **Corrected:** HR 22 was described as persisted and pushed to the DSP on the 12000XP. That is the Modbus PDF's intent; the
  `ceaa-07xx` trace found no RAM behind the register.
- 2026-12: the GridBOSS section was added.
