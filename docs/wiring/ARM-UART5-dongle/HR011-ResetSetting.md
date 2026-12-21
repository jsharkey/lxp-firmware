# HR 11 — ResetSetting (command bitfield)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 11 bit 0 | ResetSetting.EnergyRecordClr | Clear energy + running-time records | Write 1 to clear the energy and running-time counters. Traced on the 18kPV (zeroes the day and total energy blocks IR 28-59 read); the 12000XP handler isn't traced. The register reads back a constant (12000XP 0, 18kPV 1). 6000XP: not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 11 bit 1 | ResetSetting.AlltoDefault | Restore settings to defaults | Write 1 to restore the settings defaults (both images re-run the defaults routine and save). It is a command, not a stored bit. 6000XP: not served. | firmware trace |
| HR 11 bit 2 | ResetSetting.AdjRatioClr | Correction coefficients to default | Write 1 to put the correction-coefficient table back to 1.0 (18kPV traced; 12000XP not traced). | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 11 bit 3 | ResetSetting.FaultRecordClr | Clear fault record | Write 1 to clear the fault record; on the 18kPV the alarm record is kept. 12000XP not traced. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 11 bit 4 | ResetSetting.MonitorData | Clear offline monitoring records | Write 1 to clear offline monitoring records, per the Modbus PDF; on the 18kPV it only latches a pending-command bit, handler not traced. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 11 bit 5 | ResetSetting.BMSChgSWOn | Turn on BMS charge switch | Write 1 to ask the BMS to turn its charge switch on, per the Modbus PDF; handler not traced on either image. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 11 bit 6 | ResetSetting.BMSDischgSWOn | Turn on BMS discharge switch | Write 1 to ask the BMS to turn its discharge switch on, per the Modbus PDF; handler not traced. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 11 bit 7 | ResetSetting.InvReboot | Restart inverter | Write 1 to reboot the inverter (12000XP: a Cortex-M system reset; 18kPV: the same reboot request the LCD's `Restart inverter` sets). 6000XP: not served. | HMI trace |
| HR 11 bits 8-15 | ResetSetting.rsvd | reserved | Reserved. On the 18kPV bit 8 latches a pending-command bit like bits 4-6; 9-15 do nothing. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- **A one-shot command, not a stored value.** Each bit you write as 1 triggers an action, so map it as buttons, not
  switches.
- **The read value is a constant:** 0 on the 12000XP, 1 on the 18kPV.
- **A write of 0 is refused on the 18kPV.**
- **On the 6000XP it is rated not served:** it reads a constant 0. Whether writes act there is under [Conflicts](#conflicts).
- **Only bits 1 and 7 have a traced handler on both the 12000XP and the 18kPV.** Bits 0, 2 and 3 are traced on the 18kPV
  only; bits 4-6 on neither.

## 12000XP

> Firmware: `ceaa-07xx`.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 11 bit 0 | ResetSetting.EnergyRecordClr | — (command) | — | — | no | low | 0-1 (reads 0) |
| HR 11 bit 1 | ResetSetting.AlltoDefault | — (command) | — | — | no | high | 0-1 (reads 0) |
| HR 11 bit 2 | ResetSetting.AdjRatioClr | — (command) | — | — | no | low | 0-1 (reads 0) |
| HR 11 bit 3 | ResetSetting.FaultRecordClr | — (command) | — | — | no | low | 0-1 (reads 0) |
| HR 11 bit 4 | ResetSetting.MonitorData | — (command) | — | — | no | low | 0-1 (reads 0) |
| HR 11 bit 5 | ResetSetting.BMSChgSWOn | — (command) | — | — | no | low | 0-1 (reads 0) |
| HR 11 bit 6 | ResetSetting.BMSDischgSWOn | — (command) | — | — | no | low | 0-1 (reads 0) |
| HR 11 bit 7 | ResetSetting.InvReboot | — (command) | — | — | no | high | 0-1 (reads 0) |
| HR 11 bits 8-15 | ResetSetting.rsvd | — | — | — | no | low | — |

### Writes and side-effects

| bit | field | effect | handler |
|---|---|---|---|
| 0 | EnergyRecordClr | clears the energy ([`IR028_059`](IR028_059-energy-counters.md)) and running-time ([`IR069_070`](IR069_070-RunningTime.md)) counters | not traced |
| 1 | AlltoDefault | restores the settings defaults, which are saved to config flash | reinitialises the settings structs and marks the slots dirty, so the writer re-flushes them |
| 2 | AdjRatioClr | correction coefficients → default (1) | not traced |
| 3 | FaultRecordClr | clears the fault record | not traced |
| 4 | MonitorData | clears the offline monitoring records | not traced |
| 5, 6 | BMSChgSWOn, BMSDischgSWOn | turn on the battery charge / discharge switch, passed to the BMS over CAN1 ([`docs/wiring/ARM-CAN1`](../../wiring/ARM-CAN1-BMS.md)) | not traced |
| 7 | InvReboot | restarts the inverter | `sub_08035fe2`, a Cortex-M `SYSRESETREQ` (`SCB->AIRCR 0xE000ED0C ← 0x05FA0004`; both constants are in the 07 image) |
| 8-15 | rsvd | — | — |

- **Where a handler isn't traced, the effect is the Modbus PDF's.**
- **The write is flag-driven** (docs/23 §Reset-to-default): it sets request flags that the super-loop (`sub_0801b3dc`)
  subsystems consume.
- **Reads:** a constant 0 with no RAM behind it (getter `sub_0801d48c` case 11), as expected of a one-shot command. Rated
  medium.
- **No HMI item writes it.**
- **No crash or hang from any bit pattern**, including bits 1 and 7 ([details](#crash-and-freeze-check)).

### Why these ratings

| field | basis |
|---|---|
| HR 11 bit 0, bits 2-6 | **low:** Modbus PDF only (p.13). The 12000XP manual has no front-panel or Monitor Center item for them (searched clear, record, coefficient, BMS, switch) |
| HR 11 bit 1 | **high:** firmware trace + Monitor Center *Reset* › `All to Default` (12000XP manual §16.6 p.71, Fig 16.6; Overview p.26 `Reset`, p.41 `All to Default`) + Modbus PDF p.13. No HMI item |
| HR 11 bit 7 | **high:** firmware trace (`SYSRESETREQ`) + Monitor Center `Restart inverter` (12000XP manual §16.1 p.66; Overview p.20, p.28) + Modbus PDF p.13. No HMI item |
| HR 11 bits 8-15 | **low:** Modbus PDF only (p.14) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 11 bit 0 | ResetSetting.EnergyRecordClr | — (command) | — | — | no | medium | 0-1 (reads 1) |
| HR 11 bit 1 | ResetSetting.AlltoDefault | — (command) | — | — | no | high | 0-1 (reads 0) |
| HR 11 bit 2 | ResetSetting.AdjRatioClr | — (command) | — | — | no | medium | 0-1 (reads 0) |
| HR 11 bit 3 | ResetSetting.FaultRecordClr | — (command) | — | — | no | medium | 0-1 (reads 0) |
| HR 11 bit 4 | ResetSetting.MonitorData | — (command) | — | — | no | low | 0-1 (reads 0) |
| HR 11 bit 5 | ResetSetting.BMSChgSWOn | — (command) | — | — | no | low | 0-1 (reads 0) |
| HR 11 bit 6 | ResetSetting.BMSDischgSWOn | — (command) | — | — | no | low | 0-1 (reads 0) |
| HR 11 bit 7 | ResetSetting.InvReboot | — (command) | — | — | yes | very high | 0-1 (reads 0) |
| HR 11 bits 8-15 | ResetSetting.rsvd | — | — | — | no | low | — |

### Writes and side-effects (18kPV)

- **It reads back 1**, a constant.
- **A write of 0 is refused** with an exception. Any nonzero value is accepted.

Effect of a single-bit write, from a diff of every RAM write against a bit-15 write:

| bit | effect |
|---|---|
| 0 | zeroes the five 0x100-byte energy blocks `0x20007cec`-`0x200085eb` (day + total counters; the PV/charge/import/… blocks IR 28-59 read) |
| 1 | re-runs the settings defaults (197 writes into the settings struct, e.g. HR 15 → 1; writes `0x200088fa`, `0x200088fc`) |
| 2 | writes `0x400` (1.0) to the correction-coefficient table from `0x200089c0` |
| 3 | zeroes the fault record `0x200086ec`-`0x200087eb` (history + counter); the alarm record at `0x200087ec` is kept |
| 4, 5, 6, 8 | set their bit in the pending-command word `0x2000988c`; what handles it isn't traced |
| 7 | sets the reboot request `0x20009b14`, as the LCD's `Restart inverter` does ([trace](#trace-evidence-18kpv)) |
| 9-15 | nothing: the bits are dropped |

**No LCD key does what bits 0-6 do.** None of the other `517E`/`517F` bits re-runs the defaults, zeroes the energy or fault
records, or writes the coefficient table. The 18kPV manual has no reset or clear item either (searched reset, default, clear,
record, restore); only the older v2.4.2 lists one (p.53 `Reset`, Installer Settings).

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 11 bits 0, 2, 3 | **medium:** firmware trace + Modbus PDF. No LCD key, 18kPV manual silent |
| HR 11 bit 1 | **high:** firmware trace + Monitor Center Overview p.26 `Reset`, p.41 `All to Default` + Modbus PDF. No LCD key, 18kPV manual silent |
| HR 11 bits 4-6 | **low:** Modbus PDF only; the handler isn't traced |
| HR 11 bit 7 | **very high:** LCD Basic › `Restart inverter` › `Reset` › `Yes` sets the same reboot request + 18kPV manual p.47 (*Basic Settings*) text and figure `Restart Inverter` + Modbus PDF |
| HR 11 bits 8-15 | **low:** Modbus PDF only |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 11 bit 0 | ResetSetting.EnergyRecordClr | — | — | — | no | n/a (not served) | — |
| HR 11 bit 1 | ResetSetting.AlltoDefault | — | — | — | no | n/a (not served) | — |
| HR 11 bit 2 | ResetSetting.AdjRatioClr | — | — | — | no | n/a (not served) | — |
| HR 11 bit 3 | ResetSetting.FaultRecordClr | — | — | — | no | n/a (not served) | — |
| HR 11 bit 4 | ResetSetting.MonitorData | — | — | — | no | n/a (not served) | — |
| HR 11 bit 5 | ResetSetting.BMSChgSWOn | — | — | — | no | n/a (not served) | — |
| HR 11 bit 6 | ResetSetting.BMSDischgSWOn | — | — | — | no | n/a (not served) | — |
| HR 11 bit 7 | ResetSetting.InvReboot | — | — | — | no | n/a (not served) | — |
| HR 11 bits 8-15 | ResetSetting.rsvd | — | — | — | no | n/a (not served) | — |

**Not served:** the whole register reads a constant 0 with no RAM behind it (writes: see [Conflicts](#conflicts)).

- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`), and the 6000XP manual v1.7.3 is silent.
- **Older 6000XP manuals** (v1.6.3, Monitor Center chapters) list `Reset`, `All to Default` and `Restart Inverter`.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| all bits | **n/a (not served):** constant 0 |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 11 bit 0 EnergyRecordClr | Modbus PDF p.13 | `ResetSetting.EnergyRecordClr` | resets the energy and running-time records |
|  | others | — | silent |
| HR 11 bit 1 AlltoDefault | Modbus PDF p.13 | `ResetSetting.AlltoDefault` | puts the system settings back to defaults |
|  | 12000XP manual §16.6 p.71 (Monitor Center chapter) | `All to Default` | resets every inverter setting to default |
|  | 18kPV manual v2.4.2 p.53 (Installer Settings) | `Reset` | resets all settings to default |
|  | 6000XP manual v1.6.3 p.27, p.32 (Monitor Center chapters) | `Reset`; `All to Default` | resets all settings to factory values (the 6000XP doesn't serve HR 11) |
|  | Monitor Center Overview p.26, p.41 | `Reset`; `All to Default` | puts all settings back to default / manufacturer settings |
| HR 11 bit 2 AdjRatioClr | Modbus PDF p.13 | `ResetSetting.AdjRatioClr` | correction coefficients back to their default (1) |
|  | others | — | silent |
| HR 11 bit 3 FaultRecordClr | Modbus PDF p.13 | `ResetSetting.FaultRecordClr` | clears the fault record |
|  | others | — | silent |
| HR 11 bit 4 MonitorData | Modbus PDF p.13 | `ResetSetting.MonitorData` | clears the offline monitoring records |
|  | others | — | silent |
| HR 11 bit 5 BMSChgSWOn | Modbus PDF p.13 | `ResetSetting. BMSChgSWOn` | 1 turns on the battery charge switch |
|  | others | — | silent |
| HR 11 bit 6 BMSDischgSWOn | Modbus PDF p.13 | `ResetSetting. BMSDischgSWOn` | 1 turns on the battery discharge switch |
|  | others | — | silent |
| HR 11 bit 7 InvReboot | Modbus PDF p.13 | `ResetSetting. InvReboot` | 1 restarts the inverter |
|  | 12000XP manual §16.1 p.66 (Monitor Center chapter) | `Restart inverter` | restarts the inverter |
|  | 18kPV LCD | `Restart inverter` › `Reset` › `Yes` Basic (p20, p31) | confirmation overlay `Restart inverter?` |
|  | 18kPV manual p.47; LCD Menu Map p.17 | `Restart Inverter` | restarts the system; power may drop meanwhile |
|  | Lux LXP-LB-US 12K manual PDF page 39 (18kPV) | `Restart inverter` | the same Basic-page item |
|  | 6000XP manual v1.6.3 p.27 (Monitor Center chapter) | `Restart Inverter` | restarts the inverter (the 6000XP doesn't serve HR 11) |
|  | Monitor Center Overview p.20, p.28; 18kPV manual v2.4.2 p.48 | `Restart Inverter` | restarts the inverter |
| HR 11 bits 8-15 rsvd | Modbus PDF p.14 | `ResetSetting.rsvd` | reserved |
|  | others | — | silent |

| field | our description vs the Monitor Center |
|---|---|
| HR 11 bit 1 AlltoDefault | agrees |
| HR 11 bit 5 BMSChgSWOn | — (silent; the Overview's `Restart battery module` is a different action) |
| HR 11 bit 7 InvReboot | agrees |

The Monitor Center is silent on: HR 11 bit 0 EnergyRecordClr, HR 11 bit 2 AdjRatioClr, HR 11 bit 3 FaultRecordClr, HR 11 bit 4 MonitorData, HR 11 bit 6 BMSDischgSWOn, HR 11 bits 8-15 rsvd.

### Trace evidence (12000XP)

- **Modbus end:** read getter serves constant 0 for HR 11 (`reads=[]`, boot 0, probe 0). Write side: flag-driven, see [Writes and side-effects](#writes-and-side-effects); only bits 1 and 7 have a pinned handler.
- **HMI end:** none found. No Settings item is labelled after a ResetSetting bit; the only `Clear` action on the panel is Application p1 `PV Arc Fault Clear`, whose link to HR 11 (if any) was not traced.

### Trace evidence (18kPV)

**LCD → bit 7.** The Basic page (p20) has a `Restart inverter` row with a `Reset` key. It opens p31, which overlays the
icon `Restart inverter?` / `Yes` (icon 45). Its `Yes` key is a DWIN key on VP `517F` with mode `0x1e` (set bit 14).
Emulated: uploading `517F = 0x4000` through the RX parser `sub_0803a152` arms the apply flag `0x20009a8e`, and the apply
`sub_08038018` (called directly in the harness) then stores **1 into `0x20009b14`** (at `0x0803a0e4`: bit 14 of the uploaded
word → `strb 1, [0x20009b14]`), the same reboot request a dongle write of bit 7 sets. No other `517E`/`517F` bit touches
`0x20009b14` (each of the 32 bits emulated). The 18kPV manual's figure (p.47) matches LCD p20 (`Standby:`,
`Restart inverter`, `Reset`).

### Crash and freeze check

This is the dongle's main remote-disruption lever, so the factory image was checked for wedge and crash behaviour. A `0x06`
write of **any** HR 11 bit pattern, including bit 7 `InvReboot` and bit 1 `AlltoDefault`, echoes and leaves the ARM
responsive in the RTOS emulation: no fault, no hang, and the reboot did not show up as a crash in emulation. Full audit:
[`docs/44`](../../44-dongle-modbus-crash-surface.md), [`docs/31` Q14](../../31-factory-quirks.md).

### Our firmware

HR 11 is a one-shot command (`src/state/command.c` + `inv_command_apply`): the register is **not stored** and reads back 0
after the action. It sits behind an explicit writable-register allow-list rather than a plain write.

- **Wired:** bit 0 → clear energy/runtime counters (`energy_reset_all`); bits 5/6 → BMS charge/discharge switch requests;
  bit 7 → `SCB->AIRCR` reboot.
- **Accepted and ignored:** bits 1-4 (defaults, adj-ratio, fault and monitor records), rather than faked (docs/23 open
  items). See [`docs/31`](../../31-factory-quirks.md) "OSS behaviour decisions".

### Names and terminology

- 12000XP: the manual describes bits 1 and 7 only as Monitor Center actions (`All to Default`, `Restart inverter`), which reach the inverter through the dongle. It doesn't name the register, so the link to HR 11 rests on the Modbus PDF and the firmware trace.
- 18kPV: Modbus PDF `InvReboot` = LCD `Restart inverter` = 18kPV manual `Restart Inverter`.

### Conflicts

- **6000XP, bit 1:** this file rates the register not served, from its constant-0 read. But
  [provenance.md](provenance.md#6000xp-factory-restore-defaults) traces a 6000XP HR 11 write handler that runs `All to Default`
  when bit 1 is set (`0x08036eca`), and drives it with HR 11 = 2.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Command dispatch (per bit):** [`test_command.c`](../../../tests/test_command.c) (`make test`) — each bit invokes exactly its op, NULL (unsupported) ops are skipped, reserved bits ignored, reboot runs last.
- **One-shot over the wire:** [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_hr11_resetsetting_is_one_shot_command` — a dongle write is acknowledged and the register reads back 0 (not stored).

## History

- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 11 bit 1, bit 7 on the 12000XP went from medium to high.
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 11 bit 1 on the 18kPV went from medium to high.
