# HR 104 — DischgChgSWCMD (discharge↔charge command)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 104 | DischgChgSWCMD | Switch between charge and discharge (command) | Flips the direction of the battery power, by the Modbus PDF. No model takes a write or shows an effect. 0 = none; 1 = discharge to charge; 2 = charge to discharge. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- **Don't use it.** No model gives it a visible effect: the 12000XP and 6000XP serve a constant 0. The 12000XP and the 18kPV
  refuse every write.
- **The meaning comes only from the Modbus PDF** (p.20): a one-shot command that switches the battery's power direction.
  0 = no action, 1 = switch from discharging to charging, 2 = switch from charging to discharging.
- **Not the same as** the `Forced Discharge` settings (HR 82-89) or `AC Charge`.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 104 | DischgChgSWCMD | — | — | — | no | n/a (not served) | — |

- **Served from:** nothing. The holding getter `sub_0801d48c` reads no RAM for it (`reads=[]`) and returns a constant 0,
  so the command has no observable state and no consumer is visible.
- **Writes:** refused. Every value tried (21 from 0 to 0xffff, emulated `sub_0801f438`) gets exception 2 and changes no RAM.
- **Shown as:** nothing. No HMI field; the 12000XP manual (§14, §16) doesn't mention it.
- **In our firmware:** it also reads 0, so it is in the T23 **match** bucket
  ([`regsweep-scoreboard.md`](regsweep-scoreboard.md) / [`regsweep_expected.py`](../../../tests/regsweep_expected.py)), not a
  "no-default" persisted setting. It isn't in our persistence map
  ([`settings_map.h`](../../../include/inv/settings_map.h)). How such a command would override the schedule gates belongs to
  the T15 charge/discharge gate work and is a hand-off.

### Why these ratings

| field | basis |
|---|---|
| HR 104 | **n/a (not served):** constant 0, writes refused. The name and the values are in the Modbus PDF only |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 104 105 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 104 | DischgChgSWCMD | enum | 1 | 0 | no | low | read-only (0) |

- **Served from:** `0x20009b20` (0 at boot).
- **Shown as:** nothing. No `51xx` settings VP reads `0x20009b20`.
- **Writes:** every one is refused with an exception (0-299, 256 and 512 tried), so the command can't be sent over the
  dongle on this image.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 104 | **low:** served, but no write can take effect, and only the Modbus PDF names it. The 18kPV manual has no charge/discharge switch command; its `Forced discharge` and `AC Charge` settings (p.47-48) are other registers |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 104 | DischgChgSWCMD | — | — | — | no | n/a (not served) | — |

HR 104 reads a constant 0 (no RAM read) and isn't on the segment LCD (`tools/seg6k.py`).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 104 | **n/a (not served):** constant 0 on ccaa-xx12xx |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 104 | DischgChgSWCMD | — | — | — | no | low | read-only (0) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 104 | `0x2000eb8e` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 104 | **low:** served, but every write is refused |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 104 | DischgChgSWCMD | — | — | — | no | n/a (inherited) | Modbus 0-0 (0) |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 104 DischgChgSWCMD | Modbus PDF p.20 | `DischgChgSWCMD` | command, 0-2: 0 nothing, 1 switch discharging to charging, 2 switch charging to discharging |
|  | others | — | silent (no HMI/LCD field on any model; no manual, Lux or Monitor Center entry; the Monitor Center's `Forced Discharge` settings are HR 82-89) |

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: HR 104 DischgChgSWCMD.

### Trace evidence (12000XP)

- **Modbus end:** `tools/reg_ram_trace.py hr` → `HR104 boot=0 reads=[] probe->0x0000`.
  The T23 "match" (ours == factory == 0) is therefore a constant, not the idle state of a live command.
- No RAM backing was found, so no HMI or consumer can be traced from this register on this image.

### Names and terminology

- The Modbus PDF describes a direction *switch*, not a "forced discharge" or "forced charge" mode.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Whole-surface parity (T23):** HR 104 is read on both images and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) — **match** (ours == factory ==
  0 idle). A behavioural test (command → forced power direction) needs the
  power-control consumer modelled (T15 follow-on), noted as a hand-off.

## History

- 2026-12: 12000XP HR 104 went from low to n/a (not served): proven to read a constant 0 whatever the state, and to refuse writes.
- The non-zero values used to be called "forced discharge" and "forced charge" here. The Modbus PDF's wording is a direction
  switch.
- This file used to say the command is consumed by the power-control path. That is unproven on `ceaa-07xx`: the getter
  doesn't even store it.
- 2026-12: the GridBOSS section was added.
