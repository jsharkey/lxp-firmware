# HR 16 — Language

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 16 | Language | Display language | Language of the display, by the Modbus PDF. Nothing that was traced reads it, and the names of the codes are unproven. 0 = English; 1 = German. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- **Stored and served on every model, but no traced panel reads it.** On the 12000XP it has no visible effect, and no panel
  item sets it on any model.
- **The value names are unproven.** The Modbus PDF says 0 English, 1 German, yet the 12000XP default is 1 on an
  English-only panel.
- **Writes differ:** the 18kPV takes 0-1, the 6000XP refuses every write, and the 12000XP's boot check keeps 0-5.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 16 | Language | enum | 1 | 0 | no | low | kept at boot 0-5 (1) |

- **Served from:** byte `0x2000c86b`, raw.
- **Shown as:** nothing. No 12000XP screen has a Language item.
- **Writes and side-effects:** persisted to config flash, with no inter-processor effect. By name it is the
  front-panel display's string set ([`docs/wiring/ARM-LCD`](../../wiring/ARM-LCD-panel.md)), but no HMI code reads it
  ([trace](#trace-evidence-12000xp)).
- **Boot check:** a stored value of 6 or more becomes 1, so 0-5 survive.

### Why these ratings

| field | basis |
|---|---|
| HR 16 | **low:** Modbus PDF only. The value is stored but has no visible effect, and the 12000XP manual is silent. Default and range held: medium, firmware only |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 16 17` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 16 | Language | enum | 1 | 0 | no | medium | Modbus 0-1 |

- **Served from:** byte `0x200088fb`.
- **Shown as:** nothing. No VP carries it (`dwin_vp_trace.py --settings` lists no reader of `0x200088fb`), and the DWIN pages
  appear to change language locally.
- **Writes:** 0 and 1 accepted, 2 and above refused.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 16 | **medium:** firmware trace + Modbus PDF. The accepted values 0-1 match the PDF's two languages. Not traced to the LCD, and the 18kPV manual has no language setting (searched: language, English, German, Deutsch) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 16 | Language | enum | 1 | 0 | no | low | read-only (1) |

- **Served from:** byte `0x200063bb`, raw.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`).
- **Writes** (`tools/write6k.py`): every value is refused with exception 2 (illegal address: not writable).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 16 | **low:** Modbus PDF only; the 6000XP manual is silent |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 16 | Language | enum | 1 | 0 | no | low | Modbus 0-1 (0) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 16 | `0x2000d57f` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 16 | **low:** Modbus PDF only. Black-box: changing it altered no RAM and no DSP frame byte in 100 random states (`tools/xr60_trace.py unused`) |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 16 | Language | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |

- **Stored and saved, and nothing found that reads it.** The GridBOSS has no screen. Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| Language | **n/a (inherited):** no code reads it, in either image ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)) |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 16 Language | Modbus PDF p.14 | `Language` | 0 English, 1 German; range 0-1 |
|  | others | — | silent (no panel item or manual entry on any model; the web pages' own language switch in the 6000XP manuals is not this) |

The Monitor Center is silent on: HR 16 Language.

### Trace evidence (12000XP)

- **Modbus end:** holding getter case 16 reads the byte `0x2000c86b` (raw).
- **Firmware:** only three functions touch it: defaults `sub_0801319a` (stores **1**), boot sanitiser `sub_08013808` (≥ 6 → 1) and the Modbus getter (the write path stores it by indexed addressing, which the xref tool does not resolve). No HMI reader.
- **HMI end:** the option tables (e.g. `PV Input Mode`, `Normal/Standby`) are indexed `table + lang*8` with `lang = byte 0x200006e4`; both entries point at the same English strings. `tools/ramxref.py` finds no constant-base writer of `0x200006e4` at all, so no copy from `0x2000c86b`.

### Names and terminology

- The 12000XP firmware keeps values up to 5, wider than the Modbus PDF's 0-1. This is firmware against the Modbus PDF, with no HMI or manual signal either way, so it isn't rated a conflict.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

_No automated test exercises this register yet — a focused test is welcome._

## History

No corrections recorded.
- 2026-12: on the GridBOSS, — became n/a (inherited).
