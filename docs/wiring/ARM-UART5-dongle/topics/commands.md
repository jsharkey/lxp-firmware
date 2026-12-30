# Reset and restart commands

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP HR 11; 18kPV HR 11; 6000XP HR 11; XR 60 HR 11.

**Also on this subject:**

- [function-switches](function-switches.md): HR 21 b9 Normal or standby

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 11 b0 | ResetSetting.EnergyRecordClr | Clear the energy counters | Clears the energy counters and the running time. Write 1 to run it. It is a command, not a stored bit. **12000XP:** Clears the energy counters and the running time. **18kPV:** The register reads 1. **XR 60:** An ordinary write is accepted but does nothing: the request also needs a service key. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 11 b1 | ResetSetting.AlltoDefault | Restore default settings | Puts all settings back to their defaults. Write 1 to run it. It is a command, not a stored bit. | firmware trace |
| HR 11 b2 | ResetSetting.AdjRatioClr | Reset the correction coefficients | Puts the measurement corrections back to 1.0. Write 1 to run it. It is a command, not a stored bit. **12000XP:** Sets the 30 correction factors back to 1.0. **XR 60:** An ordinary write is accepted but does nothing: the request also needs a service key. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 11 b3 | ResetSetting.FaultRecordClr | Clear the fault record | Clears the fault record. Write 1 to run it. It is a command, not a stored bit. **12000XP:** Clears the warning history too. **18kPV:** Keeps the alarm record. **6000XP:** Clears the warning history too. **XR 60:** An ordinary write is accepted but does nothing: the request also needs a service key. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 11 b4 | ResetSetting.MonitorData | Clear offline monitoring records | Clears the offline monitoring records, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit. **12000XP:** Accepted, but does nothing. **18kPV:** Stored, but nothing acts on it. **XR 60:** Accepted, but does nothing. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 11 b5 | ResetSetting.BMSChgSWOn | Turn on the BMS charge switch | Asks the BMS to turn on its charge switch, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit. **12000XP:** Accepted, but does nothing. **18kPV:** Stored, but nothing acts on it. **XR 60:** Accepted, but does nothing. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 11 b6 | ResetSetting.BMSDischgSWOn | Turn on the BMS discharge switch | Asks the BMS to turn on its discharge switch, by the Modbus PDF. Write 1 to run it. It is a command, not a stored bit. **12000XP:** Accepted, but does nothing. **18kPV:** Stored, but nothing acts on it. **XR 60:** Accepted, but does nothing. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 11 b7 | ResetSetting.InvReboot | Restart | Restarts the unit. Write 1 to run it. It is a command, not a stored bit. | HMI trace |
| HR 11 b8-15 | ResetSetting.rsvd | Reserved | Reserved. **12000XP:** Accepted, but does nothing. **XR 60:** Accepted, but does nothing. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

<!-- End of the generated part. -->

## Behavior

- **A one-shot command, not a stored value.** Each bit you write as 1 triggers an action, so map it as buttons, not
  switches.
- **The read value is a constant:** 0 on the 12000XP and 6000XP, 1 on the 18kPV.
- **A write of 0 is refused on the 18kPV and the 6000XP.**
- **Bits 1 and 7 have a traced handler on all three models.** Bits 0, 2 and 3 are traced on the 18kPV and 6000XP only. Bits 4-6
  aren't traced on the 12000XP or 18kPV, and do nothing on the 6000XP.

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 11 b0 | ResetSetting.EnergyRecordClr | command | — | — | no | medium | write-only command |
| HR 11 b1 | ResetSetting.AlltoDefault | command | — | — | no | high | write-only command |
| HR 11 b2 | ResetSetting.AdjRatioClr | command | — | — | no | medium | write-only command |
| HR 11 b3 | ResetSetting.FaultRecordClr | command | — | — | no | medium | write-only command |
| HR 11 b4 | ResetSetting.MonitorData | command | — | — | no | n/a (unused) | write-only command |
| HR 11 b5 | ResetSetting.BMSChgSWOn | command | — | — | no | n/a (unused) | write-only command |
| HR 11 b6 | ResetSetting.BMSDischgSWOn | command | — | — | no | n/a (unused) | write-only command |
| HR 11 b7 | ResetSetting.InvReboot | command | — | — | no | high | write-only command |
| HR 11 b8-15 | ResetSetting.rsvd | — | — | — | no | n/a (unused) | write-only command |

<!-- End of the generated part. -->

> Firmware: `ceaa-07xx`.

### Writes and side-effects

| bit | field | effect | handler |
|---|---|---|---|
| 0 | EnergyRecordClr | clears the energy ([`energy`](energy.md)) and running-time ([`diagnostics`](diagnostics.md)) counters | not traced |
| 1 | AlltoDefault | restores the settings defaults, which are saved to config flash | reinitialises the settings structs and marks the slots dirty, so the writer re-flushes them |
| 2 | AdjRatioClr | correction coefficients → default (1) | not traced |
| 3 | FaultRecordClr | clears the fault record | not traced |
| 4 | MonitorData | clears the offline monitoring records | not traced |
| 5, 6 | BMSChgSWOn, BMSDischgSWOn | turn on the battery charge / discharge switch, passed to the BMS over CAN1 ([`docs/wiring/ARM-CAN1`](../../ARM-CAN1-BMS.md)) | not traced |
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
| HR 11 bits 0, 2, 3 | **medium:** firmware trace, run, + Modbus PDF. Bit 0 clears 128 bytes of counters, bit 2 sets 30 correction factors to 1.0, bit 3 clears the fault and warning history ([docs/76](../../../76-raising-confidence.md)) |
| HR 11 bits 4-6 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): the write is accepted and no RAM changes ([docs/76](../../../76-raising-confidence.md)) |
| HR 11 bit 1 | **high:** firmware trace + Monitor Center *Reset* › `All to Default` (12000XP manual §16.6 p.71, Fig 16.6) + Modbus PDF p.13. No HMI item |
| HR 11 bit 7 | **high:** firmware trace (`SYSRESETREQ`) + Monitor Center `Restart inverter` (12000XP manual §16.1 p.66) + Modbus PDF p.13. No HMI item |
| HR 11 bits 8-15 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): the write is accepted and no RAM changes ([docs/76](../../../76-raising-confidence.md)) |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 11 b0 | ResetSetting.EnergyRecordClr | command | — | — | no | medium | write-only command |
| HR 11 b1 | ResetSetting.AlltoDefault | command | — | — | no | high | write-only command |
| HR 11 b2 | ResetSetting.AdjRatioClr | command | — | — | no | medium | write-only command |
| HR 11 b3 | ResetSetting.FaultRecordClr | command | — | — | no | medium | write-only command |
| HR 11 b4 | ResetSetting.MonitorData | command | — | — | no | low | write-only command |
| HR 11 b5 | ResetSetting.BMSChgSWOn | command | — | — | no | low | write-only command |
| HR 11 b6 | ResetSetting.BMSDischgSWOn | command | — | — | no | low | write-only command |
| HR 11 b7 | ResetSetting.InvReboot | command | — | — | yes | very high | write-only command |
| HR 11 b8-15 | ResetSetting.rsvd | — | — | — | no | low | write-only command |

<!-- End of the generated part. -->

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build.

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
| HR 11 bit 1 | **high:** firmware trace + the Monitor Center's 18kPV *Remote Set* page, `Reset` › `All to Default` + Modbus PDF. No LCD key, 18kPV manual silent |
| HR 11 bits 4-6 | **low:** Modbus PDF only; the handler isn't traced |
| HR 11 bit 7 | **very high:** LCD Basic › `Restart inverter` › `Reset` › `Yes` sets the same reboot request + 18kPV manual p.47 (*Basic Settings*) text and figure `Restart Inverter` + Modbus PDF |
| HR 11 bits 8-15 | **low:** Modbus PDF only |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 11 b0 | ResetSetting.EnergyRecordClr | command | — | — | no | medium | write-only command |
| HR 11 b1 | ResetSetting.AlltoDefault | command | — | — | no | high | write-only command |
| HR 11 b2 | ResetSetting.AdjRatioClr | command | — | — | no | medium | write-only command |
| HR 11 b3 | ResetSetting.FaultRecordClr | command | — | — | no | medium | write-only command |
| HR 11 b4 | ResetSetting.MonitorData | command | — | — | no | n/a (unused) | write-only command |
| HR 11 b5 | ResetSetting.BMSChgSWOn | command | — | — | no | n/a (unused) | write-only command |
| HR 11 b6 | ResetSetting.BMSDischgSWOn | command | — | — | no | n/a (unused) | write-only command |
| HR 11 b7 | ResetSetting.InvReboot | command | — | — | no | high | write-only command |
| HR 11 b8-15 | ResetSetting.rsvd | — | — | — | no | n/a (unused) | write-only command |

<!-- End of the generated part. -->

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

### Writes and side-effects (6000XP)

- **It reads back a constant 0**, with no RAM behind it.
- **A write of 0 is refused** (exception 3). Any nonzero value is accepted.
- **Nothing on the front panel does this:** no field on the emulated segment LCD (`tools/seg6k.py`), and the 6000XP manual
  v1.7.3 is silent.

Effect of a single-bit write (write handler `sub_08036524`, HR 11 case at `0x08036e7e`):

| bit | effect |
|---|---|
| 0 | zeroes the energy counters (IR 28, 29, 31-37, 40-43, 46-59) and the running time (IR 69/70), then queues a save |
| 1 | runs the defaults routine `0x080151f8` ([what it writes](../provenance.md#6000xp-factory-restore-defaults)), then queues a save |
| 2 | writes `0x400` (1.0) to the 31-word correction-coefficient table at `0x20006462`, then queues a save |
| 3 | zeroes the fault history (`0x200066ac`, IR 400-519) and the warning history (`0x200067ac`, IR 1000-1119), then queues their saves. The 18kPV keeps its alarm record |
| 4-6, 8-15 | nothing: the write is acknowledged, but no RAM or peripheral is written |
| 7 | restarts the ARM ([trace](#restart-trace-6000xp)) |

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 11 bits 0, 2, 3 | **medium:** firmware trace + Modbus PDF p.13. 6000XP manual silent |
| HR 11 bit 1 | **high:** firmware trace + 6000XP manual v1.6.3 §7.8 (a Monitor Center chapter), `Reset` › `All to Default` + Modbus PDF p.13 |
| HR 11 bit 7 | **high:** firmware trace to the CPU reset + 6000XP manual v1.6.3 (its Monitor Center chapter), `Restart Inverter` + Modbus PDF p.13 |
| HR 11 bits 4-6, 8-15 | **n/a (unused):** on `ccaa-xx12xx` the handler tests only bits 0-3 and 7. A write of any other bit stores nothing, so no code, DSP block or LCD field can see it. Rule: [never used](../provenance.md#never-used-fields-owner-decision-2026-12) |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 11 b0 | ResetSetting.EnergyRecordClr | command | — | — | no | medium | write-only command |
| HR 11 b1 | ResetSetting.AlltoDefault | command | — | — | no | high | write-only command |
| HR 11 b2 | ResetSetting.AdjRatioClr | command | — | — | no | medium | write-only command |
| HR 11 b3 | ResetSetting.FaultRecordClr | command | — | — | no | medium | write-only command |
| HR 11 b4 | ResetSetting.MonitorData | command | — | — | no | n/a (unused) | write-only command |
| HR 11 b5 | ResetSetting.BMSChgSWOn | command | — | — | no | n/a (unused) | write-only command |
| HR 11 b6 | ResetSetting.BMSDischgSWOn | command | — | — | no | n/a (unused) | write-only command |
| HR 11 b7 | ResetSetting.InvReboot | command | — | — | no | high | write-only command |
| HR 11 b8-15 | ResetSetting.rsvd | — | — | — | no | n/a (unused) | write-only command |

<!-- End of the generated part. -->

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 11 | constant 1 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 11 bits 0, 2, 3 | **medium:** firmware trace, run, + Modbus PDF. They act only when the request also carries a service key; an ordinary write is accepted and does nothing ([docs/76](../../../76-raising-confidence.md)) |
| HR 11 bit 1 | **high:** EG4 Connect (XR 60) has a reset-to-defaults action that sets it. Also black-box: writing it reloads the factory defaults at once |
| HR 11 bit 7 | **high:** EG4 Connect (XR 60) has a restart action that sets it, as in the Modbus PDF. Accepted and queued; its effect is not shown. The app naming it is enough on a model with no screen ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)) |
| HR 11 bits 4-6, 8-15 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): a write sets a flag that no code reads ([docs/76](../../../76-raising-confidence.md)) |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 11 b0 | ResetSetting.EnergyRecordClr | command | — | — | no | medium | write-only command |
| HR 11 b1 | ResetSetting.AlltoDefault | command | — | — | no | high | write-only command |
| HR 11 b2 | ResetSetting.AdjRatioClr | command | — | — | no | low | write-only command |
| HR 11 b3 | ResetSetting.FaultRecordClr | command | — | — | no | low | write-only command |
| HR 11 b4 | ResetSetting.MonitorData | command | — | — | no | n/a (inherited) | write-only command |
| HR 11 b5 | ResetSetting.BMSChgSWOn | command | — | — | no | n/a (inherited) | write-only command |
| HR 11 b6 | ResetSetting.BMSDischgSWOn | command | — | — | no | n/a (inherited) | write-only command |
| HR 11 b7 | ResetSetting.InvReboot | command | — | — | no | medium | write-only command |
| HR 11 b8-15 | ResetSetting.rsvd | — | — | — | no | n/a (inherited) | write-only command |

<!-- End of the generated part. -->

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **Reads a constant 1.** Writing 0 is refused.
- **What each bit does here:**

  | bit | effect |
  |---|---|
  | 0 | clears the energy counters ([gridboss-energy](gridboss-energy.md)) |
  | 1 | restores the defaults, **smart-port settings included** (HR 20 and HR 224 up), and saves |
  | 2 | puts the measurement correction ratios back to their default |
  | 3 | clears two stored record blocks (likely fault and warning history) |
  | 7 | asks for a reboot |
  | 4-6, 8-15 | accepted; only latched in a pending word, with no effect found |
- ⚠️ **Bit 1 turns every smart port off**, because the default mode is unused.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| bit 1 | **high:** EG4 Connect (GridBOSS) has a reset-to-defaults action that sets it. Also written in emulation: it changed the memory and save flags it should |
| bits 0, 7 | **medium:** written one at a time in emulation. Bit 0 changed the memory and save flags it should; bit 7 set the reboot request, which saves the energy counters and then raises GPIOE pin 2 ([trace](gridboss-smart-ports.md#hr-320-is-a-restart)); the reset itself wasn't run |
| bits 2, 3 | **low:** the clear was seen or read in the code, but which records bit 3 covers is inferred |
| bits 4-6, 8-15 | **—:** only a pending word changes |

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
[`docs/44`](../../../44-dongle-modbus-crash-surface.md), [`docs/31` Q14](../../../31-factory-quirks.md).

### Our firmware

HR 11 is a one-shot command (`src/state/command.c` + `inv_command_apply`): the register is **not stored** and reads back 0
after the action. It sits behind an explicit writable-register allow-list rather than a plain write.

- **Wired:** bit 0 → clear energy/runtime counters (`energy_reset_all`); bits 5/6 → BMS charge/discharge switch requests;
  bit 7 → `SCB->AIRCR` reboot.
- **Accepted and ignored:** bits 1-4 (defaults, adj-ratio, fault and monitor records), rather than faked (docs/23 open
  items). See [`docs/31`](../../../31-factory-quirks.md) "OSS behaviour decisions".

### Restart trace (6000XP)

Emulated on `ccaa-xx12xx_comm_250806`, from the write to the reset:

1. The write handler sets bit 3 of the flag word `0x200071a8` (`0x08036f5c`).
2. Once the pending-save byte `0x20007499` is 0, the save task sets bit 25 of the same word (`0x0803352e`).
3. The super-loop then runs its shutdown steps and calls `0x0801b990`, which writes `0x05FA0004` (`SYSRESETREQ`) to
   `SCB->AIRCR` (`0xE000ED0C`).

With the flag set, a booted App (`tools/seg6k.py`) reached `0x0801b990` within 6 million instructions. The same run without the
flag didn't in 30 million. So the restart waits for any pending save, and what the DSP does meanwhile isn't traced.

### Names and terminology

- 12000XP: the manual describes bits 1 and 7 only as Monitor Center actions (`All to Default`, `Restart inverter`), which reach the inverter through the dongle. It doesn't name the register, so the link to HR 11 rests on the Modbus PDF and the firmware trace.
- 18kPV: Modbus PDF `InvReboot` = LCD `Restart inverter` = 18kPV manual `Restart Inverter`.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **Command dispatch (per bit):** [`test_command.c`](../../../../tests/test_command.c) (`make test`) — each bit invokes exactly its op, NULL (unsupported) ops are skipped, reserved bits ignored, reboot runs last.
- **One-shot over the wire:** [`test_arm_sim_self_only.py`](../../../../tests/test_arm_sim_self_only.py) `test_hr11_resetsetting_is_one_shot_command` — a dongle write is acknowledged and the register reads back 0 (not stored).

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): HR 11 b1 on the XR 60 and GridBOSS went from medium to high, and b7 on the XR 60 from low to medium.
- 2026-12, the [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12) was narrowed (owner decision): the Overview is background only, and a page fetched for a
  model counts like its manual. The ratings stay, now on the models' own manuals and pages.

- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 11 bit 1, bit 7 on the 12000XP went from medium to high.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 11 bit 1 on the 18kPV went from medium to high.
- 2026-12, **corrected:** the 6000XP was rated n/a (not served) on every bit, from its constant-0 read. Emulated writes act on
  bits 0-3 and 7, so bits 0, 2 and 3 are now medium, bits 1 and 7 high, and the rest n/a (unused).
