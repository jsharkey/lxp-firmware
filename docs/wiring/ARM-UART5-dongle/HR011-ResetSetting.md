# HR 11 — ResetSetting (command bitfield)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| bit | field | effect |
|---|---|---|
| 0 | EnergyRecordClr | power + running-time reset |
| 1 | AlltoDefault | restore system settings to defaults |
| 2 | AdjRatioClr | correction coefficient → default (1) |
| 3 | FaultRecordClr | clear fault record |
| 4 | MonitorData | clear offline monitoring records |
| 5 | BMSChgSWOn | turn on charge switch |
| 6 | BMSDischgSWOn | turn on discharge switch |
| 7 | InvReboot | restart inverter |
| 8-15 | rsvd | |

## Side-effects of writing

**Command register — each bit triggers an ARM-side action**, not a stored value.
Notably: bit 0 clears the energy/runtime counters
([`IR028_059-energy-counters`](IR028_059-energy-counters.md),
[`IR069_070-RunningTime`](IR069_070-RunningTime.md)); bit 7 reboots; bits
5/6 drive the **battery charge/discharge switches** which propagate to the BMS over
CAN1 ([`docs/wiring/ARM-CAN1`](../../wiring/ARM-CAN1-BMS.md)). Settings changes (bit 1)
are persisted to config flash.

**Factory handler (grounded).** docs/23 §Reset-to-default shows the write is
*flag-driven*: it sets request flags consumed by the super-loop (`sub_0801b3dc`)
subsystems. **Bit 7 (InvReboot)** is serviced by `sub_08035fe2`, a Cortex-M
`SYSRESETREQ` (`SCB->AIRCR 0xE000ED0C ← 0x05FA0004`) — both constants confirmed
present in the 07 image (T12). **Bit 1 (AlltoDefault)** reinitialises the settings
structs and marks the slots dirty so the writer re-flushes them. The remaining bits
match the table above (intent from the Modbus PDF); a bit-exact per-bit handler
trace for bits 0/2/3/4/5/6 is not done.

**Our firmware (T12).** HR 11 is handled as a one-shot command (`src/state/command.c`
+ `inv_command_apply`): the register is **not stored** and reads back 0 after the
action. Wired: bit 0 → clear energy/runtime counters (`energy_reset_all`), bit 5/6 →
BMS charge/discharge switch requests, bit 7 → `SCB->AIRCR` reboot. Bits 1/2/3/4
(defaults / adj-ratio / fault & monitor records) are accepted and ignored for now
(docs/23 open items) rather than faked. See [`docs/31`](../../31-factory-quirks.md)
"OSS behaviour decisions".

> **Crash/freeze surface (confirmed).** This is the dongle's main remote-disruption
> lever, so it was checked for wedge/crash behaviour: a `0x06` write of **any** HR 11
> bit pattern — including bit 7 `InvReboot` and bit 1 `AlltoDefault` — echoes and
> leaves the ARM responsive in the RTOS emulation (no fault, no hang; the reboot did
> not manifest as a crash in-emu). It is a *command* register, not a stored value, so
> our reimplementation gates it behind an explicit writable-register allow-list rather
> than a plain write. Full audit: [`docs/44`](../../44-dongle-modbus-crash-surface.md),
> [`docs/31` Q14](../../31-factory-quirks.md).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 11 bit 0 | ResetSetting.EnergyRecordClr | Clear energy + running-time records | — (command) | — | — | no | low (Modbus PDF only; per-bit handler not traced) | no | medium (firmware trace + Modbus PDF: clears the five 0x100-byte energy blocks `0x20007cec`-`0x200085eb`; no LCD key, 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 11 bit 1 | ResetSetting.AlltoDefault | Restore settings to defaults | — (command) | — | — | no | high (Monitor Center: 12000XP manual §16.6 p.71 `All to Default` and Monitor Center Overview p.26 "Reset", p.41 "All to Default"; was medium: 12000XP manual p.71 Monitor Center *Reset* › `All to Default` + firmware trace; no HMI item) | no | high (Monitor Center Overview p.26 "Reset", p.41 "All to Default"; was medium: firmware trace + Modbus PDF: re-runs the settings defaults, e.g. writes `0x200088fa`, `0x200088fc`; no LCD key, 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | firmware trace | — | — | — |
| HR 11 bit 2 | ResetSetting.AdjRatioClr | Correction coefficients to default | — (command) | — | — | no | low (Modbus PDF only) | no | medium (firmware trace + Modbus PDF: writes `0x400` (1.0) to the correction-coefficient table from `0x200089c0`; no LCD key) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 11 bit 3 | ResetSetting.FaultRecordClr | Clear fault record | — (command) | — | — | no | low (Modbus PDF only) | no | medium (firmware trace + Modbus PDF: clears the fault record `0x200086ec`-`0x200087eb` only, not the alarm record; no LCD key) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 11 bit 4 | ResetSetting.MonitorData | Clear offline monitoring records | — (command) | — | — | no | low (Modbus PDF only) | no | low (Modbus PDF only; latched into the pending-command word `0x2000988c`; its handler wasn't traced) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 11 bit 5 | ResetSetting.BMSChgSWOn | Turn on BMS charge switch | — (command) | — | — | no | low (Modbus PDF only) | no | low (Modbus PDF only; latched into `0x2000988c`; handler not traced) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 11 bit 6 | ResetSetting.BMSDischgSWOn | Turn on BMS discharge switch | — (command) | — | — | no | low (Modbus PDF only) | no | low (Modbus PDF only; latched into `0x2000988c`; handler not traced) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 11 bit 7 | ResetSetting.InvReboot | Restart inverter | — (command) | — | — | no | high (Monitor Center: 12000XP manual §16 p.66 `Restart inverter` and Monitor Center Overview p.20, p.28 "Restart Inverter"; was medium: 12000XP manual p.66 Monitor Center `Restart inverter` + firmware trace `SYSRESETREQ`; no HMI item) | yes | very high (LCD Basic › `Restart inverter` › `Reset` › `Yes` sets the same reboot request `0x20009b14` + 18kPV manual p.47 text and figure `Restart Inverter` + Modbus PDF) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 11 bits 8-15 | ResetSetting.rsvd | reserved | — | — | — | no | low (Modbus PDF only) | no | low (Modbus PDF only; bit 8 latches into `0x2000988c` like bits 4-6; 9-15 do nothing) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ResetSetting (HR 11) | read value | each bit 0/1 (Modbus PDF p.13-14) | — | — | medium — getter `sub_0801d48c` case 11 reads no RAM (`reads=[]`): reads back constant 0, consistent with a one-shot command |
| bits 0, 2-6 | meaning | per the Modbus PDF table (Modbus PDF p.13) | no Settings-menu item writes HR 11 (no HMI path traced) | not described (no front-panel or Monitor Center item for these; searched clear, record, coefficient, BMS, switch) | low |
| bit 1 AlltoDefault | meaning | restore defaults (Modbus PDF p.13) | — | Monitor Center §16.6 *Reset* › `All to Default`: resets all settings to default (p.71, Fig 16.6) | medium (12000XP manual + docs/23 write-handler trace: re-runs the defaults and marks slots dirty; no HMI item) |
| bit 7 InvReboot | meaning | restart inverter (Modbus PDF p.13) | — | Monitor Center Common settings `Restart inverter` (p.66) | medium (12000XP manual + firmware: serviced by the `SYSRESETREQ` routine `sub_08035fe2`; no HMI item) |

### Trace evidence

- **Modbus end:** read getter serves constant 0 for HR 11 (`reads=[]`, boot 0, probe 0). Write side: flag-driven, see "Factory handler" above; only bits 1 and 7 have a pinned handler.
- **HMI end:** none found. No Settings item is labelled after a ResetSetting bit; the only `Clear` action on the panel is Application p1 `PV Arc Fault Clear`, whose link to HR 11 (if any) was not traced.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py None`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 11 is a one-shot command here too, with two differences from the 12000XP:

- **It reads back 1**, a constant. The 12000XP reads 0.
- **A write of 0 is refused** with an exception. Any nonzero value is accepted.

Per-bit effect of a single-bit write, from a diff of every RAM write against a bit-15 write:

| bit | effect on FAAB-1Bxx |
|---|---|
| 0 | zeroes the five 0x100-byte energy blocks `0x20007cec`-`0x200085eb` (day + total counters; the PV/charge/import/… blocks IR 28-59 read) |
| 1 | re-runs the settings defaults (197 writes into the settings struct, e.g. HR 15 → 1) |
| 2 | writes `0x400` to the correction-coefficient table from `0x200089c0` |
| 3 | zeroes the fault record `0x200086ec`-`0x200087eb` (history + counter); the alarm record at `0x200087ec` is kept |
| 4, 5, 6, 8 | set their bit in the pending-command word `0x2000988c` (bits 9-15 are dropped) |
| 7 | sets the reboot request `0x20009b14` |

**LCD → bit 7 (traced).** The Basic page (p20) has a `Restart inverter` row with a `Reset` key. It opens p31, which overlays the icon `Restart inverter?` / `Yes` (icon 45). Its `Yes` key is a DWIN key on VP `517F` with mode `0x1e` (set bit 14). Emulated: uploading `517F = 0x4000` through the RX parser `sub_0803a152` arms the apply flag `0x20009a8e`, and the apply `sub_08038018` (called directly in the harness) then stores **1 into `0x20009b14`** (at `0x0803a0e4`: bit 14 of the uploaded word → `strb 1, [0x20009b14]`), the same reboot request a dongle write of bit 7 sets. No other `517E`/`517F` bit touches `0x20009b14` (each of the 32 bits emulated). The 18kPV manual (p.47, *Basic Settings*) names the same item, `Restart Inverter`, and its figure matches LCD p20 (`Standby:`, `Restart inverter`, `Reset`). So bit 7 is LCD-traced and rated **very high**.

No LCD key does what bits 0-6 do: none of the other `517E`/`517F` bits re-runs the defaults, zeroes the energy or fault records, or writes the coefficient table. The 18kPV manual has no reset/clear item either (searched reset, default, clear, record, restore).

### Terminology / discrepancies

- 12000XP: the manual describes bits 1 and 7 only as Monitor Center actions (`All to Default`, `Restart inverter`), which reach the inverter through the dongle. It doesn't name the register, so the link to HR 11 rests on the Modbus PDF and the firmware trace. Per-bit handlers for bits 0/2/3/4/5/6 are still untraced on the 12000XP image.
- 18kPV: Modbus PDF `InvReboot` = LCD `Restart inverter` = 18kPV manual `Restart Inverter`.

### Monitor Center (2026-12)

Raised from medium to high under the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision, 2026-12): a concept a Monitor Center document defines, expands on or mentions raises a medium field to high. The per-source tables above predate it.

- **HR 11 bit 1** `ResetSetting.AlltoDefault`, 12000XP: 12000XP manual §16.6 p.71 `All to Default` and Monitor Center Overview p.26 "Reset", p.41 "All to Default".
- **HR 11 bit 1** `ResetSetting.AlltoDefault`, 18kPV: Monitor Center Overview p.26 "Reset", p.41 "All to Default".
- **HR 11 bit 7** `ResetSetting.InvReboot`, 12000XP: 12000XP manual §16 p.66 `Restart inverter` and Monitor Center Overview p.20, p.28 "Restart Inverter".

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Command dispatch (per bit):** [`test_command.c`](../../../tests/test_command.c) (`make test`) — each bit invokes exactly its op, NULL (unsupported) ops are skipped, reserved bits ignored, reboot runs last.
- **One-shot over the wire:** [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_hr11_resetsetting_is_one_shot_command` — a dongle write is acknowledged and the register reads back 0 (not stored).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 11 bit 0 | ResetSetting.EnergyRecordClr | not served (constant, no RAM read) | `0` | silent |
| HR 11 bit 1 | ResetSetting.AlltoDefault | not served (constant, no RAM read) | `0` | silent |
| HR 11 bit 2 | ResetSetting.AdjRatioClr | not served (constant, no RAM read) | `0` | silent |
| HR 11 bit 3 | ResetSetting.FaultRecordClr | not served (constant, no RAM read) | `0` | silent |
| HR 11 bit 4 | ResetSetting.MonitorData | not served (constant, no RAM read) | `0` | silent |
| HR 11 bit 5 | ResetSetting.BMSChgSWOn | not served (constant, no RAM read) | `0` | silent |
| HR 11 bit 6 | ResetSetting.BMSDischgSWOn | not served (constant, no RAM read) | `0` | silent |
| HR 11 bit 7 | ResetSetting.InvReboot | not served (constant, no RAM read) | `0` | silent |
| HR 11 bits 8-15 | ResetSetting.rsvd | not served (constant, no RAM read) | `0` | silent |
