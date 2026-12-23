# HR 170-175 — unnamed HR 170 (relay-override word) + SOC-curve block (not served)

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 170 | RelayOverrideCmd | Relay override (service command) | A service word whose bits drive relays directly. It isn't a user setting. The name is ours. **12000XP:** Works only in the manual test mode: bit 0 is PB3, bit 1 PA12, bit 4 PB2 and PC6. **18kPV:** What it drives isn't traced. **6000XP:** What it drives isn't traced. **XR 60:** What uses it isn't traced. **GridBOSS:** Works only while HR 18 isn't 0: bit 0 selects the grid, bit 1 the generator, and others override relays. | firmware trace |
| HR 171-175 | — | not served | Not served on any model: reads 0. | firmware trace |

## Behavior

- **HR 170 is a service register, not a user setting.** On the 12000XP its bits command relays directly. The Modbus PDF
  leaves its row blank, so a downstream map should name it something like `RelayOverrideCmd` and mark it
  **firmware-trace only**.
- **HR 171-175 aren't served on any model:** they read constant 0. The Modbus PDF describes them as a voltage-to-SOC
  estimation curve for batteries without a BMS.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 170 | RelayOverrideCmd | bits | 1 | 0 | no | medium | (0) |
| HR 171-175 | — | — | — | — | no | n/a (not served) | — |

### Where each register lives

| reg | served from | shown as |
|---|---|---|
| HR 170 | `0x2000da6c` u16 raw, the AutoTest/manual **relay-override word** | nothing |
| HR 171-175 | constant 0 (no RAM read) | nothing |

### Writes and side-effects

- **HR 170 is a direct relay command**, honoured only while the manual/AutoTest flag `0x2000d0e4+0xa9` is set: bit 0 → PB3,
  bit 1 → PA12, bit 4 → PB2+PC6 ([`docs/18`](../../18-power-path-relays.md), [`docs/16`](../../16-arm-io-map.md)).
- The dongle write handler `sub_0801f596` writes the word. Write acceptance and bounds aren't black-box tested.

### Why these ratings

| field | basis |
|---|---|
| HR 170 | **medium:** firmware trace only (relay-command bits; the pin→function names are medium in docs/18). The Modbus PDF row is blank, no HMI field shows it, and the 12000XP manual has no relay-override or AutoTest setting |
| HR 171-175 | **n/a (not served):** constant 0. The names and units come only from the Modbus PDF; the HMI and the 12000XP manual have nothing |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 170 176 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 170 | RelayOverrideCmd | bits | 1 | 0 | no | low | any value; not stored |
| HR 171-175 | — | — | — | — | no | n/a (not served) | — |

- **HR 170:** served from `0x20009888`. Writes are acknowledged but not stored in settings. Whether they drive relays as on
  the 12000XP isn't traced. No LCD VP reads it.
- **HR 171-175:** constant 0, and every write is refused.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 170 | **low:** served, but no LCD field, and the 18kPV manual has no such setting |
| HR 171-175 | **n/a (not served):** constant 0, writes refused. The 18kPV manual has no SOC-curve settings (its lead-acid settings on p.48 are absorb/float/derate voltages) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 170 | RelayOverrideCmd | bits | 1 | 0 | no | low | Modbus 0-65535 (0) |
| HR 171-175 | — | — | — | — | no | n/a (not served) | — |

- **HR 170:** served from u16 `0x20007378` raw. Writes accept any word (`tools/write6k.py`). What it drives isn't traced.
- **HR 171-175:** constant 0, no RAM read.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 170 | **low:** served, but the Modbus PDF's row is blank and the 6000XP manual is silent |
| HR 171-175 | **n/a (not served):** constant 0 |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 170 | RelayOverrideCmd | bits | 1 | 0 | no | low | read-only (0) |
| HR 171-175 | — | — | — | — | no | n/a (not served) | — |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 170 | `0x2000ea32` u16 |
| HR 171 | constant 0 |
| HR 172 | constant 0 |
| HR 173 | constant 0 |
| HR 174 | constant 0 |
| HR 175 | constant 0 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 170 | **low:** the Modbus PDF does not name it; its use is not traced |
| HR 171 to HR 175 | **n/a (not served):** the register answers a constant and reads no RAM |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 170 | RelayOverrideCmd | bits | — | — | no | low | Modbus 0-65535 (0) |
| HR 171-175 | — | — | — | — | no | n/a (not served) | — |

- **Factory test only.** While [HR 18](GB-HR017_019-test-mode-device-type.md) is not 0, bit 0 selects the grid and bit 1 the generator as the source, and other bits override relays. Otherwise the word is ignored. Don't publish it.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 170 | **low:** the source choice was run in emulation, the relay bits are read from the code, and no document describes it |
| the rest | **n/a (not served):** the settings serializer never fills this number in |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 170 (unnamed) | Modbus PDF p.25 | — (row number only) | no name, unit or meaning |
|  | others | — | silent (no screen on any model; no manual, Lux or Monitor Center entry) |
| HR 171 SOCCurve_BatVolt1 | Modbus PDF p.25 | `SOCCurve_BatVolt1` | first voltage point of a voltage-to-SOC curve; 0.1 V, 40.0-60.0 V |
| HR 172 SOCCurve_BatVolt2 | Modbus PDF p.25 | `SOCCurve_BatVolt 2` | second voltage point; 0.1 V, 40.0-60.0 V |
| HR 173 SOCCurve_SOC1 | Modbus PDF p.25 | `SOCCurve_SOC1` | SOC paired with voltage point 1; %, 0-100 |
| HR 174 SOCCurve_SOC2 | Modbus PDF p.25 | `SOCCurve_SOC2` | SOC paired with voltage point 2; %, 0-100 |
| HR 175 SOCCurve_InnerResistance | Modbus PDF p.25 | `SOCCurve_InnerResistance` | battery internal resistance for the curve; mΩ, 0-100 |

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: HR 170 (unnamed), HR 171 SOCCurve_BatVolt1, HR 172 SOCCurve_BatVolt2, HR 173 SOCCurve_SOC1, HR 174 SOCCurve_SOC2, HR 175 SOCCurve_InnerResistance.

### Trace evidence (12000XP)

- **Modbus end:** HR getter `sub_0801d48c` case 170 reads u16 `0x2000da6c` (bit-walk: each RAM bit 0-15 → same register
  bit). Cases 171-175 read no RAM.
- **HMI end:** no Settings field-table entry (`0x200008d0`, 122 entries) has a drawer that touches `0x2000da6c`.
  `tools/ramxref.py 0x2000da6c` lists only relay/control and Modbus functions.
- **Readers of `0x2000da6c`:** the relay drivers `sub_08016ec6`, `sub_08018a7c`, `sub_080187ea`, `sub_080172d0`,
  `sub_08016af0`, `sub_08017d24`, `sub_0801b2c0`, `sub_080147ac`, plus `sub_0803cd88`/`sub_0803dd04`. None is in the HMI.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **No test yet.** HR 170-175 are not in `wrsem_expected.py` or any contract.

## History

No corrections recorded.
- 2026-12: the GridBOSS section was added.
