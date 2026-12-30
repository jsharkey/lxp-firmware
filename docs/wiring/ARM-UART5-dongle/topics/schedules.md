# Charge and discharge schedules

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP HR 75, 201; 18kPV HR 66-67, 74-75, 77, 82-83, 201; 6000XP HR 64-67, 74-89, 201; XR 60 HR 64-89, 201.

**Also on this subject:**

- [function-switches](function-switches.md): HR 21 b10 Forced discharge; HR 21 b11 PV charge priority; HR 110 b4 Charge last

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 64 | ChargePowerPercentCMD | Charge power limit | The most charging power, in % of rated power. **12000XP:** Stored, but nothing uses it. **18kPV:** Stored and copied to parallel units, but nothing uses it. **XR 60:** Stored, but nothing uses it. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 65 | DischgPowerPercentCMD | Discharge power limit | The most discharging power, in % of rated power. **12000XP:** Stored, but nothing uses it. **18kPV:** Limits battery discharge, except while forced discharge is active. Then HR 82 is the limit. **XR 60:** No effect from App 0x08 or DSP 0x0B on: then nothing but forced discharge has a power limit (HR 82). | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 66 | ACChgPowerCMD | AC charge power | The most power taken from the grid to charge the battery. **12000XP:** Stored, but nothing uses it. **18kPV:** A write goes up to the rated power: 120 on the 12 kW model. It limits charging from the grid at all times. On generator input HR 198 is used instead. **XR 60:** A write goes up to a limit set by the rated power: 165 at 18 kW, and 50 until the rating is set. | HMI trace |
| HR 67 | ACChgSOCLimit | AC charge stop SOC | The SOC at which charging from the grid stops. **12000XP/6000XP:** Not served. | HMI trace |
| HR 68 b0-7 | ACChgStartHour | AC charge window 1, start hour | The hour at which AC charge window 1 starts. **12000XP:** Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). | HMI trace |
| HR 68 b8-15 | ACChgStartMinute | AC charge window 1, start minute | The minute at which AC charge window 1 starts. **12000XP:** Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). | HMI trace |
| HR 69 b0-7 | ACChgEndHour | AC charge window 1, end hour | The hour at which AC charge window 1 ends. **12000XP:** Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). | HMI trace |
| HR 69 b8-15 | ACChgEndMinute | AC charge window 1, end minute | The minute at which AC charge window 1 ends. **12000XP:** Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). | HMI trace |
| HR 70 b0-7 | ACChgStartHour1 | AC charge window 2, start hour | The hour at which AC charge window 2 starts. **12000XP:** Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). | HMI trace |
| HR 70 b8-15 | ACChgStartMinute1 | AC charge window 2, start minute | The minute at which AC charge window 2 starts. **12000XP:** Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). | HMI trace |
| HR 71 b0-7 | ACChgEndHour1 | AC charge window 2, end hour | The hour at which AC charge window 2 ends. **12000XP:** Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). | HMI trace |
| HR 71 b8-15 | ACChgEndMinute1 | AC charge window 2, end minute | The minute at which AC charge window 2 ends. **12000XP:** Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). | HMI trace |
| HR 72 b0-7 | ACChgStartHour2 | AC charge window 3, start hour | The hour at which AC charge window 3 starts. **12000XP:** Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). | HMI trace |
| HR 72 b8-15 | ACChgStartMinute2 | AC charge window 3, start minute | The minute at which AC charge window 3 starts. **12000XP:** Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). | HMI trace |
| HR 73 b0-7 | ACChgEndHour2 | AC charge window 3, end hour | The hour at which AC charge window 3 ends. **12000XP:** Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). | HMI trace |
| HR 73 b8-15 | ACChgEndMinute2 | AC charge window 3, end minute | The minute at which AC charge window 3 ends. **12000XP:** Used only in the time modes of HR 120 bits 1-3 (1, 4 and 5). | HMI trace |
| HR 74 | ChgFirstPowerCMD | PV charge priority power | The most PV power that charges the battery ahead of the loads. **18kPV:** A write goes up to the rated power: 120 on the 12 kW model. It applies only while charge first is active. **XR 60:** A write goes up to a limit set by the rated power: 165 at 18 kW, and 50 until the rating is set. **12000XP/6000XP:** Not served. | HMI trace |
| HR 75 | ChgFirstSOCLimit | PV charge priority stop SOC | The SOC at which PV stops charging the battery ahead of the loads. **12000XP:** Never published: the owner's decision. It acts only inside an AC First window (HR 152-157) and needs hybrid mode (HR 110 bit 10). 101 never stops. **6000XP:** Never published: the owner's decision. It acts only inside an AC First window (HR 152-157) and needs hybrid mode (HR 110 bit 10). 101 never stops. Without hybrid mode, older firmware wastes the PV. | HMI trace |
| HR 76 b0-7 | ChgFirstStartHour | PV charge priority window 1, start hour | The hour at which PV charge priority window 1 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 76 b8-15 | ChgFirstStartMinute | PV charge priority window 1, start minute | The minute at which PV charge priority window 1 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 77 b0-7 | ChgFirstEndHour | PV charge priority window 1, end hour | The hour at which PV charge priority window 1 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 77 b8-15 | ChgFirstEndMinute | PV charge priority window 1, end minute | The minute at which PV charge priority window 1 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 78 b0-7 | ChgFirstStartHour1 | PV charge priority window 2, start hour | The hour at which PV charge priority window 2 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 78 b8-15 | ChgFirstStartMinute1 | PV charge priority window 2, start minute | The minute at which PV charge priority window 2 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 79 b0-7 | ChgFirstEndHour1 | PV charge priority window 2, end hour | The hour at which PV charge priority window 2 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 79 b8-15 | ChgFirstEndMinute1 | PV charge priority window 2, end minute | The minute at which PV charge priority window 2 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 80 b0-7 | ChgFirstStartHour2 | PV charge priority window 3, start hour | The hour at which PV charge priority window 3 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 80 b8-15 | ChgFirstStartMinute2 | PV charge priority window 3, start minute | The minute at which PV charge priority window 3 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 81 b0-7 | ChgFirstEndHour2 | PV charge priority window 3, end hour | The hour at which PV charge priority window 3 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 81 b8-15 | ChgFirstEndMinute2 | PV charge priority window 3, end minute | The minute at which PV charge priority window 3 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 82 | ForcedDischgPowerCMD | Forced discharge power | The most power of a forced discharge. **18kPV:** A write goes up to the rated power: 120 on the 12 kW model. It applies only while forced discharge is active; otherwise HR 65 is the limit. **XR 60:** A write goes up to a limit set by the rated power: 165 at 18 kW, and 50 until the rating is set. With App 0x08 on DSP 0x08 or 0x09 it limits every discharge. **12000XP/6000XP:** Not served. | HMI trace |
| HR 83 | ForcedDischgSOCLimit | Forced discharge stop SOC | The SOC at which a forced discharge stops. **XR 60:** Discharge resumes 5 % higher. **12000XP/6000XP:** Not served. | HMI trace |
| HR 84 b0-7 | ForcedDischgStartHour | Forced discharge window 1, start hour | The hour at which forced discharge window 1 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 84 b8-15 | ForcedDischgStartMinute | Forced discharge window 1, start minute | The minute at which forced discharge window 1 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 85 b0-7 | ForcedDischgEndHour | Forced discharge window 1, end hour | The hour at which forced discharge window 1 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 85 b8-15 | ForcedDischgEndMinute | Forced discharge window 1, end minute | The minute at which forced discharge window 1 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 86 b0-7 | ForcedDischgStartHour1 | Forced discharge window 2, start hour | The hour at which forced discharge window 2 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 86 b8-15 | ForcedDischgStartMinute1 | Forced discharge window 2, start minute | The minute at which forced discharge window 2 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 87 b0-7 | ForcedDischgEndHour1 | Forced discharge window 2, end hour | The hour at which forced discharge window 2 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 87 b8-15 | ForcedDischgEndMinute1 | Forced discharge window 2, end minute | The minute at which forced discharge window 2 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 88 b0-7 | ForcedDischgStartHour2 | Forced discharge window 3, start hour | The hour at which forced discharge window 3 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 88 b8-15 | ForcedDischgStartMinute2 | Forced discharge window 3, start minute | The minute at which forced discharge window 3 starts. **12000XP/6000XP:** Not served. | HMI trace |
| HR 89 b0-7 | ForcedDischgEndHour2 | Forced discharge window 3, end hour | The hour at which forced discharge window 3 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 89 b8-15 | ForcedDischgEndMinute2 | Forced discharge window 3, end minute | The minute at which forced discharge window 3 ends. **12000XP/6000XP:** Not served. | HMI trace |
| HR 201 | PVChgFirstStopVolt | PV charge priority, stop voltage | Charging the battery from PV before supplying the loads stops at this battery voltage. The SOC form is HR 75. **12000XP:** Acts only inside an AC First window (HR 152-157) and in hybrid mode. There, PV above this voltage supplies the loads instead of the battery. **6000XP:** Acts only inside an AC First window (HR 152-157) and in hybrid mode. There, PV above this voltage supplies the loads instead of the battery. | HMI trace |

<!-- End of the generated part. -->

## Behavior

### HR 64-89 — charge/discharge schedule

#### Field layout

- **Three parallel features**, each a power limit, a stop SOC and three time windows (HR 64/65 are the general charge and
  discharge power percentages):

  | feature | power | SOC | windows (start/end ×3) |
  |---|---|---|---|
  | AC charge | 66 | 67 | 68-69, 70-71, 72-73 |
  | Charge priority (PV first) | 74 | 75 | 76-77, 78-79, 80-81 |
  | Forced discharge | 82 | 83 | 84-85, 86-87, 88-89 |
- **Every window register packs low byte = hour (0-23), high byte = minute (0-59)**, on every model that serves it.

#### Rules a register map needs

- **HR 66, 74 and 82 are in 0.1 kW on the 18kPV**, not the Modbus PDF's %. HR 74 and 82 aren't served elsewhere. Don't apply
  the kW scaling to HR 66 on the 12000XP or 6000XP: they take 0-100, and its unit isn't proven there.
- **Only the 18kPV serves all 26 registers.** The 12000XP and 6000XP serve HR 64-66, 68-73 and 75; the rest read 0.
- **HR 64-66 have no traced consumer on the 12000XP and are unused on the 6000XP.** On the 18kPV HR 64 is unused too, and HR 65 limits battery discharge
  ([docs/70](../../../70-18kpv-settings-traced.md#power-limits-and-ramps)).
- **On the 12000XP and 6000XP, PV charge priority is AC First.** HR 75 and HR 201 end it, and only inside an AC First window
  ([trace](#what-hr-75-and-hr-201-stop-on-the-xps)). HR 21 bit 11 and HR 74, 76-81 are the 18kPV's way to set it.
- **HR 75 = 101 is accepted on the 12000XP and 6000XP (1-101, 0 refused) but refused on the 18kPV (0-100).**
- **On the 12000XP the AC-charge windows apply only in the time modes** of [HR 120](function-switches.md) bits 1-3 (1, 4, 5).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 64 | ChargePowerPercentCMD | % | 1 | 0 | no | n/a (unused) | Modbus 0-100 (100) |
| HR 65 | DischgPowerPercentCMD | % | 1 | 0 | no | n/a (unused) | Modbus 0-100 (100) |
| HR 66 | ACChgPowerCMD | % | 1 | 0 | no | n/a (unused) | Modbus 0-100 (100) |
| HR 67 | ACChgSOCLimit | — | — | — | no | n/a (not served) | — |
| HR 68 b0-7 | ACChgStartHour | h | 1 | 0 | yes | very high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 68 b8-15 | ACChgStartMinute | min | 1 | 0 | yes | very high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 69 b0-7 | ACChgEndHour | h | 1 | 0 | yes | very high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 69 b8-15 | ACChgEndMinute | min | 1 | 0 | yes | very high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 70 b0-7 | ACChgStartHour1 | h | 1 | 0 | yes | very high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 70 b8-15 | ACChgStartMinute1 | min | 1 | 0 | yes | very high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 71 b0-7 | ACChgEndHour1 | h | 1 | 0 | yes | very high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 71 b8-15 | ACChgEndMinute1 | min | 1 | 0 | yes | very high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 72 b0-7 | ACChgStartHour2 | h | 1 | 0 | yes | very high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 72 b8-15 | ACChgStartMinute2 | min | 1 | 0 | yes | very high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 73 b0-7 | ACChgEndHour2 | h | 1 | 0 | yes | very high | Modbus 0-23; Monitor Center 0-23 (0) |
| HR 73 b8-15 | ACChgEndMinute2 | min | 1 | 0 | yes | very high | Modbus 0-59; Monitor Center 0-59 (0) |
| HR 74 | ChgFirstPowerCMD | — | — | — | no | n/a (not served) | — |
| HR 75 | ChgFirstSOCLimit | % | 1 | 0 | yes | low (user override) | Modbus 1-101; Monitor Center 1-101 (101) |
| HR 76 b0-7 | ChgFirstStartHour | — | — | — | no | n/a (not served) | — |
| HR 76 b8-15 | ChgFirstStartMinute | — | — | — | no | n/a (not served) | — |
| HR 77 b0-7 | ChgFirstEndHour | — | — | — | no | n/a (not served) | — |
| HR 77 b8-15 | ChgFirstEndMinute | — | — | — | no | n/a (not served) | — |
| HR 78 b0-7 | ChgFirstStartHour1 | — | — | — | no | n/a (not served) | — |
| HR 78 b8-15 | ChgFirstStartMinute1 | — | — | — | no | n/a (not served) | — |
| HR 79 b0-7 | ChgFirstEndHour1 | — | — | — | no | n/a (not served) | — |
| HR 79 b8-15 | ChgFirstEndMinute1 | — | — | — | no | n/a (not served) | — |
| HR 80 b0-7 | ChgFirstStartHour2 | — | — | — | no | n/a (not served) | — |
| HR 80 b8-15 | ChgFirstStartMinute2 | — | — | — | no | n/a (not served) | — |
| HR 81 b0-7 | ChgFirstEndHour2 | — | — | — | no | n/a (not served) | — |
| HR 81 b8-15 | ChgFirstEndMinute2 | — | — | — | no | n/a (not served) | — |
| HR 82 | ForcedDischgPowerCMD | — | — | — | no | n/a (not served) | — |
| HR 83 | ForcedDischgSOCLimit | — | — | — | no | n/a (not served) | — |
| HR 84 b0-7 | ForcedDischgStartHour | — | — | — | no | n/a (not served) | — |
| HR 84 b8-15 | ForcedDischgStartMinute | — | — | — | no | n/a (not served) | — |
| HR 85 b0-7 | ForcedDischgEndHour | — | — | — | no | n/a (not served) | — |
| HR 85 b8-15 | ForcedDischgEndMinute | — | — | — | no | n/a (not served) | — |
| HR 86 b0-7 | ForcedDischgStartHour1 | — | — | — | no | n/a (not served) | — |
| HR 86 b8-15 | ForcedDischgStartMinute1 | — | — | — | no | n/a (not served) | — |
| HR 87 b0-7 | ForcedDischgEndHour1 | — | — | — | no | n/a (not served) | — |
| HR 87 b8-15 | ForcedDischgEndMinute1 | — | — | — | no | n/a (not served) | — |
| HR 88 b0-7 | ForcedDischgStartHour2 | — | — | — | no | n/a (not served) | — |
| HR 88 b8-15 | ForcedDischgStartMinute2 | — | — | — | no | n/a (not served) | — |
| HR 89 b0-7 | ForcedDischgEndHour2 | — | — | — | no | n/a (not served) | — |
| HR 89 b8-15 | ForcedDischgEndMinute2 | — | — | — | no | n/a (not served) | — |
| HR 201 | PVChgFirstStopVolt | V | 0.1 | 1 | yes | low (user override) | HMI 400-595; Modbus 400-595; Monitor Center 400-595 (595) |

<!-- End of the generated part. -->

### HR 64-89 — charge/discharge schedule

> Firmware: `ceaa-07xx`.

#### Where each register lives

| reg | served from | shown as |
|---|---|---|
| HR 64, 65, 66 | bytes `0x2000cd5e`, `0x2000cd5f`, `0x2000cd60` raw | nothing |
| HR 68, 69 | u16 `0x2000c896`, `0x2000c898` raw | `P1 Start:`, `End:` |
| HR 70, 71 | u16 `0x2000c89a`, `0x2000c89c` raw | `P2 Start:`, `End:` |
| HR 72, 73 | u16 `0x2000c89e`, `0x2000c8a0` raw | `P3 Start:`, `End:` |
| HR 75 | bits 16-23 of the word at `0x2000cdd4` | `PVChg First Stop SOC`, Settings › Application p2, a plain % (101 shows `101%`) |

- **The windows** are under `AC Charge Time:`, Settings › Charge p2/4, as `HH:MM`, only when *AC Chg Based On* is a time mode
  ([layout per mode](#charge-p2-layout-per-ac-chg-based-on-hr-120-bits-1-3--the-selector-for-these-windows)).
- **HR 67, 74 and 76-89 read a constant 0** (getter `reads=[]`). The charge-priority and forced-discharge schedules are
  **absent** on this image, not merely untraced, and the HMI has no menu for them.
- **HR 75's low half-word is HR 201** `PVChg First Stop Volt` ([HR 201](#hr-201--pv-charge-priority-stop-voltage)). HR 75 is not the
  Charge p1 `System Charge SOC Limit`, which is HR 227 in the word at `0x2000cddc` (HR 228 is its other half).
  Seeding both words, p1 showed the `0x2000cddc` values.

#### What HR 75 and HR 201 stop on the XPs

**AC First is the XPs' PV charge priority.** Inside a window (HR 152-157) the grid carries the loads and all PV charges the
battery (12000XP manual p.67; 6000XP manual, status code 14). At HR 75 or HR 201 the battery stops taking PV, so that PV can power the
loads instead. That second half needs hybrid mode (HR 110 bit 10), so **with hybrid mode off a limit can only waste PV**.

| step | 12000XP (`ceaa-07xx`) | 6000XP (`ccaa-xx12xx`) |
|---|---|---|
| ARM evaluator | `sub_08035474` | `sub_0801ad48` |
| window active | `0x2000da3a` bit 4 | `0x200071d4` bit 4 |
| keep charging | `0x2000da3a` bit 6 | `0x200071d4` bit 16 |
| sent in every config frame's [header](../../ARM-USART3-DSP/frame-header.md) | `0x0e` bits 4 and 6 | `0x0e` bit 4, `0x09` bit 0 |
| DSP battery power command | `FUN_0009740a` (`CEAA-xx09`) | `FUN_003f278d` (`CCAA-xxxx12`) |
| DSP inverter output allowance | `FUN_000980a1` | `FUN_003f237c` |

- **"Keep charging" clears** only inside a window, when the battery is at the limit: SOC ≥ HR 75, or voltage ≥ HR 201.
  Outside a window it is always set. HR 120 picks SOC (bits 1-3 = 3 or 5, or bits 4-5 = 1) or voltage (anything else). SOC mode
  also needs the BMS online, and voltage mode a fresh DSP record; without them it keeps charging.
- **101 never stops:** SOC 100 doesn't reach it. This was run on both ARMs.

**What the DSP does** (its own functions, run in Ghidra's C28x emulator; both models give the same numbers). Seeded with 3000 W of PV
all going into the battery, the inverter idle and the grid carrying a 1000 W load:

| hybrid mode | keep charging | battery command | inverter output allowed | so the PV |
|---|---|---|---|---|
| off | yes | charge 3050 W | 0 W | charges the battery |
| off | no | charge 50 W | **0 W** | has no outlet, so it must be throttled (inferred) |
| on | yes | charge 3050 W | 1000 W | charges the battery |
| on | no | charge 50 W | 1000 W | powers the loads beside the grid |

- **End to end:** the same numbers come out when the settings are written over Modbus to the factory ARM, and the frames it
  then builds go through the DSP's own frame parser. SOC 80 against HR 75 = 80, AC First window open:

  | HR 0 selector, HR 110 bit 10 | 12000XP `07xx`: battery / inverter | 6000XP `xx12`: battery / inverter |
  |---|---|---|
  | 1, bit refused | 3050 W / 0 W (limit skipped) | **50 W / 0 W** |
  | 2, bit off | **50 W / 0 W** | **50 W / 0 W** |
  | 0, 2 or 8, bit on | 50 W / 1000 W | 50 W / 1000 W |
  | 5 | bit refused: 3050 W / 0 W (limit skipped) | bit accepted: 50 W / 1000 W |
  | bit on at 2, then selector 1 | bit cleared: 3050 W / 0 W | **bit stays on:** 50 W / 1000 W |
- **No other setting makes the limit useful.** Three other things can open the inverter output with hybrid mode off: HR 18 = 2,
  HR 17 bit 0 with HR 18 = 5 (12000XP, static), and Generator Boost (HR 179 bit 8) while a generator is running. The battery command ignores the
  limit in every one. In 4000 random mixes of settings, PV and load per model, the limit changed the battery command and the inverter
  could output in 493 (12000XP) and 478 (6000XP), and hybrid mode was on in all of them.
- **The allowance is a hard limit.** The DSP's current loop clamps its command to it on every pass (12000XP `0x90c17`, 6000XP
  `0x3e9b88`). In 4000 random loop states per model the command never passed it; at allowance 0 the most was a fixed 50 counts.
- **So the PV throttling is inferred from the energy balance:** neither the battery nor the inverter may take it. The MPPT loop
  itself wasn't run. The limit still does one thing without hybrid mode: it stops the battery filling past that SOC or voltage.
- **The inverter is synchronised but idle, not off.** With the grid healthy and the battery connected, AC First picks state `0x10`
  (on-grid) with hybrid mode on or off, not bypass (`0x11`). While charging, the DSP aims for about 50 W *into* the inverter, so the
  loads run on the grid. With PV present, IR 0 then reads `0x14`, the code the 6000XP manual gives for AC First.
- **This is how the Monitor Center describes it:** "If there is excess solar power after charging batteries, the excess solar will
  power the loads along with grid power" (Overview, PV Charge Priority). The 18kPV manual adds that Off-Grid mode must be disabled
  for it.

**Which firmware skips the limits.** Hybrid mode is refused on grid selector 1, and on most images also 5 (HR 0 bits 0-4;
[HR 110](function-switches.md#is-hybrid-mode-dead-12000xp-and-6000xp)). Newer images also skip both limits there and always keep charging:

| image | has HR 75/201 | skips them on selector 1 or 5 |
|---|---|---|
| 12000XP `ceaa-06xx_vE_260117` (Lux) | no (HR 75 and HR 201 read 0) | — |
| 12000XP `ceaa-07xx_vE_260214` | yes | yes (`0x08035496`) |
| 6000XP `ccaa-xx12xx_comm_250806` | yes | **no** |
| 6000XP `ccaa-xx15xx_260519`, `_260520` | yes | yes (`0x0801b200`) |

- **So the models don't differ; the 6000XP `xx12` image is just older.** The skip reads as a fix for the wasted PV (inferred; no changelog
  mentions it). `xx15xx` was read statically, the others were run.
- **On a 6000XP with `xx12` firmware and selector 1,** a limit below 101 in an AC First window throttles PV once the battery reaches it.
- **The one 12000XP and two 6000XPs we have readings from are on selector 1.** The 12000XP capture reads HR 75 = 0, which `07xx` can't
  hold, so it ran firmware from before the setting.
- **HR 21 bit 11 changes none of this** ([HR 21](function-switches.md#bits-10-and-11-do-nothing-on-the-xp-dsps)).
- **Rerun:** `python3 tools/acfirst_stop.py 12000xp` (or `6000xp`) for the ARM, `tools/ghidra/EmuAcFirst.java` for the DSP. For the end-to-end
  table, pass it the output of `python3 tools/acfirst_hybrid.py 12k` (or `6k`).

#### Writes and side-effects

| reg | writes accept |
|---|---|
| HR 64, 65, 66 | 0-100; 101 is refused |
| HR 75 | 1-101; 0 is refused (T24) |
| HR 67, 82, 83 | refused (exception 2) |
| HR 74 | refused |
| HR 76-81, 84-89 | refused or not stored |

- **Persisted** to config flash.
- **The ARM pushes the AC-charge window times to the DSP** (config block 4), and the DSP time-gates them. The ARM's own
  AC-charge verdict byte reflects the feature enable, not the window.
- **Contrast AC-First** (HR 152-157), which the ARM evaluates itself and surfaces at IR 126 bit 8
  ([`docs/25`](../../../25-modbus-register-spaces.md)).
- **The "active now" verdicts** of the three features come from one combined ARM evaluator, `sub_0801ed28`, decoded on the
  **05-series** image. They land in bytes `0x2000aa5f/60/61` (05-image addresses; AC charge / charge priority / forced
  discharge), gated by a master enable, the HR 120 mode bits, the window and SOC/limit/status
  ([`docs/41`](../../../41-charge-discharge-schedule-gates.md)). The committed 07 image's AC-charge window evaluator is
  `0x08034590`.

#### Where these reach the Control DSP (ARM→USART3 config push)

Traced register-exact through the ARM config builder in `ceaa-07xx_vE_260214.bin` (full chain in
[`docs/wiring/ARM-USART3-DSP/field-provenance.md`](../../ARM-USART3-DSP/field-provenance.md)):

- **AC-charge windows, HR 68-73: pushed.** Slot-committers `sub_08022fde`/`sub_08023044` → slot records
  `0x2000a370…a37a` → **DSP config block 4 `0x17…0x21`**, gated by the feature-enable bits in `0x2000a7a4`. It is an ARM push,
  not a DSP "pull". The **AC-First** windows (HR 152-157) reach **block 5 `0x17…0x21`** the same way.
- **HR 66/67, HR 74-81 and HR 82-89: not seen by this static trace.** They aren't in the `fn_ceaa` settings struct and no
  committer reads them. The method can't see register-indexed storage outside that struct, so this alone doesn't prove them
  absent; a live capture of the DSP link would settle it. See also [HR 64-66](#hr-64-66-on-the-12000xp-no-consumer-prompted-by-the-18kpv)
  and [Conflicts](#conflicts).

#### Why these ratings

| field | basis |
|---|---|
| HR 64, HR 65, HR 66 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): only the getter, the writer, the defaults and the range check read them ([docs/76](../../../76-raising-confidence.md)) |
| HR 68-73 | **very high:** HMI `P1`-`P3` `Start:`/`End:`, all six rendered, + 12000XP manual p.56 (Fig 14.23, three periods, 00:00-23:59), p.68 (starts) and p.69 (ends) + Modbus PDF p.18. The packing is render-proven; the PDF doesn't state the byte order |
| HR 75 | **low by user override: never publish** ([overrides](../provenance.md#user-overrides)). **Evidence alone: very high:** the Monitor Center's 12000XP Working Mode page `PV Charge Priority Stop SOC(%)` + HMI `PVChg First Stop SOC`, rendered, + Modbus PDF name. The 12000XP manual is silent (searched: PVChg, PV charge first, charge first, charge priority, stop SOC): it describes an older revision, whose Application p2 lists only AC First (p.54). **Range medium:** HMI only (editor max 101); the PDF's 0-100 is a range difference only |
| HR 67, HR 74, HR 76-89 | **n/a (not served):** constant 0; Modbus PDF only |

### HR 201 — PV charge priority, stop voltage

The Modbus ranges were measured in emulation (`tools/hr_write_order.py --model 12k`), and the defaults are the 07 boot values.

#### Where each register lives (HR 201)

| reg | served from | shown as (Settings › tab › page) |
|---|---|---|
| HR 201 | `0x2000cdd4` b0-15 | Application p2/4 `PVChg First Stop Volt:`, 0.1 V, 1 dp (`56.7V` from 567). Its SOC sibling, b16-23, is HR 75 |

#### What each field does

- **`PVChg First Stop SOC`,** the other half of HR 201's word, is served as **HR 75** `ChgFirstSOCLimit`: bit-walk 16-23 → 0-7,
  boot 101; see [HR 64-89](#hr-64-89--chargedischarge-schedule).

#### Why these ratings (HR 201)

| field | basis |
|---|---|
| HR 201 | **low by user override: never publish** ([overrides](../provenance.md#user-overrides)). **Evidence alone: high:** HMI render + the Monitor Center's 12000XP Working Mode page `PV Charge Priority Stop Volt(V)`. The 12000XP manual is silent (its Application tab, p.54, shows only AC First on p2; Fig 14.20 and §16.2 have no PVChg row) |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 64 | ChargePowerPercentCMD | % | 1 | 0 | no | medium | Modbus 0-100 (100) |
| HR 65 | DischgPowerPercentCMD | % | 1 | 0 | no | medium | Modbus 0-100 (100) |
| HR 66 | ACChgPowerCMD | kW | 0.1 | 1 | yes | very high | manual 0-255; Modbus 0-120; Monitor Center 0-255; EG4 Connect 0-255 |
| HR 67 | ACChgSOCLimit | % | 1 | 0 | yes | very high | manual 0-100; Modbus 1-100; follows HR 160; Monitor Center 0-100; EG4 Connect 0-100 (100) |
| HR 68 b0-7 | ACChgStartHour | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 68 b8-15 | ACChgStartMinute | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 69 b0-7 | ACChgEndHour | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 69 b8-15 | ACChgEndMinute | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 70 b0-7 | ACChgStartHour1 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 70 b8-15 | ACChgStartMinute1 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 71 b0-7 | ACChgEndHour1 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 71 b8-15 | ACChgEndMinute1 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 72 b0-7 | ACChgStartHour2 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 72 b8-15 | ACChgStartMinute2 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 73 b0-7 | ACChgEndHour2 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 73 b8-15 | ACChgEndMinute2 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 74 | ChgFirstPowerCMD | kW | 0.1 | 1 | yes | very high | manual 0-255; Modbus 0-120; Monitor Center 0-255; EG4 Connect 0-120 |
| HR 75 | ChgFirstSOCLimit | % | 1 | 0 | yes | very high | manual 0-100; Modbus 0-100; Monitor Center 0-100; EG4 Connect 0-100 (100) |
| HR 76 b0-7 | ChgFirstStartHour | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 76 b8-15 | ChgFirstStartMinute | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 77 b0-7 | ChgFirstEndHour | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (23) |
| HR 77 b8-15 | ChgFirstEndMinute | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (59) |
| HR 78 b0-7 | ChgFirstStartHour1 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 78 b8-15 | ChgFirstStartMinute1 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 79 b0-7 | ChgFirstEndHour1 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 79 b8-15 | ChgFirstEndMinute1 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 80 b0-7 | ChgFirstStartHour2 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 80 b8-15 | ChgFirstStartMinute2 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 81 b0-7 | ChgFirstEndHour2 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 81 b8-15 | ChgFirstEndMinute2 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 82 | ForcedDischgPowerCMD | kW | 0.1 | 1 | yes | very high | manual 0-255; Modbus 0-120; Monitor Center 0-255; EG4 Connect 0-120 |
| HR 83 | ForcedDischgSOCLimit | % | 1 | 0 | yes | very high | manual 0-100; Modbus 0-100; Monitor Center 0-100; EG4 Connect 0-100 (20) |
| HR 84 b0-7 | ForcedDischgStartHour | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 84 b8-15 | ForcedDischgStartMinute | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 85 b0-7 | ForcedDischgEndHour | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 85 b8-15 | ForcedDischgEndMinute | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 86 b0-7 | ForcedDischgStartHour1 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 86 b8-15 | ForcedDischgStartMinute1 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 87 b0-7 | ForcedDischgEndHour1 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 87 b8-15 | ForcedDischgEndMinute1 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 88 b0-7 | ForcedDischgStartHour2 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 88 b8-15 | ForcedDischgStartMinute2 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 89 b0-7 | ForcedDischgEndHour2 | h | 1 | 0 | yes | very high | manual 0-23; Modbus 0-23; Monitor Center 0-23 (0) |
| HR 89 b8-15 | ForcedDischgEndMinute2 | min | 1 | 0 | yes | very high | manual 0-59; Modbus 0-59; Monitor Center 0-59 (0) |
| HR 201 | PVChgFirstStopVolt | V | 0.1 | 1 | yes | high | manual 480-590; Modbus 480-590; Monitor Center 480-590; EG4 Connect 480-590 (560) |

<!-- End of the generated part. -->

**Newer firmware has more** ([docs/75](../../../75-18kpv-newer-registers.md)): from App 0x21 a weekly schedule (HR 500-723, switched on by HR 233 bit 3, which makes the unit ignore the
daily windows), and from App 0x2A a power and stop limits of their own for windows 2 and 3 (HR 275-280 and 337-352).

### HR 64-89 — charge/discharge schedule

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 63 90 --writes` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

The LCD edits all three features. Its values come from the shadow `0x200079ec` (filler `sub_08035600`); the registers come from the
settings bank (`sub_0803ab14`).

| reg | settings RAM | VP | LCD page › label | LCD entry format |
|---|---|---|---|---|
| 64 / 65 | `0x20008908` / `0x20008909` (byte) | — | not on the LCD | — |
| 66 | `0x2000890a` | `511E` hi | p21 *Charge* › `AC charge power(kW)` | 2.1 digits |
| 67 | `0x2000890b` | `511E` lo | p21 › `Stop AC charge SOC(%)` | 3.0 |
| 68 / 69 | `0x2000890c…0x2000890f` (lo/hi pairs) | `511F` / `5120` (hi = hour, lo = minute) | p21 › `Time 1` start/end | 2.0 + 2.0 |
| 70-73 | `0x2000895e…0x20008965` (lo/hi pairs) | `5121`-`5124` | p21 › `Time 2-3` start/end | 2.0 + 2.0 |
| 74 | `0x20008966` | `5126` hi | p26 *Charge first(PV)* › `Charge first power(kW)` (enable toggle `5125`) | 2.1 |
| 75 | `0x20008967` | `5126` lo | p26 › `Stop charge first SOC(%)` | 3.0 |
| 76-81 | `0x20008968…0x20008973` | `5127`-`512C` | p26 › `Time 1-3` | 2.0 + 2.0 |
| 82 | `0x20008974` | `5135` hi | p22 *Discharge* › `Forced discharge` › `Discharge power(kW)` (toggle `5134`) | 2.1 |
| 83 | `0x20008975` | `5135` lo | p22 › `Stop discharge SOC(%)` | 3.0 |
| 84-89 | `0x20008976…0x20008981` | `5136`-`513B` | p22 › `Time 1-3` | 2.0 + 2.0 |

- **HR 70-73 aren't contiguous with HR 68/69.** `trace18k.py` proves the same-RAM link for each.
- **Packing:** a VP word's **high byte is the lower RAM address**, so in a window VP hi = the register's low byte = hour.

#### Writes and side-effects (18kPV)

Dongle write validation (`sub_0801c704`, emulated func 06). Every accepted write sets the config-dirty flag `0x20009a1c`.

| reg | accepted | refused (exception) |
|---|---|---|
| 64, 65, 75, 83 | 0-100 | 101 |
| 67 | > byte `[0x200089ec+0x5d]` (HR 160, boot-clamped to ≥ 5, so 6 with the defaults) and ≤ 100 | 5, 101 |
| 66 | ≤ cap byte `0x20009b43` (rated 0.1 kW, derived from `0x20009b42`) | cap + 1 |
| 74, 82 | ≤ u32 `[0x200098bc]` / 1000 (written by `sub_08017d54`) | cap + 1 |
| windows | hour ≤ 23 and minute ≤ 59 | hour ≥ 24 or minute ≥ 60 |

- **HR 66/74/82 are capped at the rated power**, 0-120 on the 12.0 kW model ([how the cap is derived](#rated-power-caps-on-the-18kpv)).
- **After a write the firmware converts HR 66/74/82 to percent of rated** for its control path
  ([trace](#unit-of-hr-667482-on-the-18kpv-01-kw)).

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 64, HR 65 | **medium:** black-box + Modbus PDF: served, and the write range 0-100 matches. No VP reads them, and the 18kPV manual is silent (searched: power percent, charge power, discharge power, percent: only the kW settings) |
| HR 66 | **very high:** LCD + 18kPV manual p.47 "AC charge power (kW)", which limits grid charging power (also p.54, p.56), + Modbus PDF name |
| HR 67 | **very high:** LCD + 18kPV manual p.47 "Stop AC Charge SOC (%)", the grid-charge target SOC (also p.56), + Modbus PDF. The PDF's 0-100 is a range difference only |
| HR 68-73 | **very high:** LCD, with the [upload round trip](#lcd-to-arm-settings-path-18kpv) proven, + 18kPV manual p.47 (up to three AC charge periods; T1/T2/T3 on p.56) + Modbus PDF |
| HR 74 | **very high:** LCD + 18kPV manual p.48 "PV Charge Priority power (kW)", which limits PV charge power, p.57 "PV Charge Power(kW)" + Modbus PDF name |
| HR 75 | **very high:** LCD + 18kPV manual p.48 "Stop PV Charge Priority SOC(%)", p.57 + Modbus PDF |
| HR 76-81 | **very high:** LCD + 18kPV manual p.48 (up to three PV-charge periods), p.57 (T1/T2/T3) + Modbus PDF |
| HR 82 | **very high:** LCD + 18kPV manual p.48 and p.63 "Discharge power (kW)", p.58 "Forced Discharge Power(kW)" + Modbus PDF name |
| HR 83 | **very high:** LCD + 18kPV manual p.48 (discharge until the "Stop discharge" value), p.58 "Stop Discharge SOC (%)" + Modbus PDF |
| HR 84-89 | **very high:** LCD + 18kPV manual p.48 (the programmed period), p.58 (T1/T2/T3) + Modbus PDF. The upload round trip was run for the AC-charge set only |

**Manual ranges:** the portal figures of v2.4.2 (p.44, p.50, p.52) print them inside the input boxes: 0-25.5 kW for HR 66, 74 and 82,
0-100 % for HR 67, 75 and 83, 0-23 and 0-59 for the windows.

**Unit of HR 66, 74 and 82:** 0.1 kW, proven through the LCD and named in kW by the 18kPV manual. The Modbus PDF's % is a unit
difference only and doesn't block very high.

### HR 201 — PV charge priority, stop voltage

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 199 256 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV, HR 201)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 201 | u16 `0x20008a08` | `5170` | Charge › Charge first (PV) (p26, p33) `Stop charge first Volt(V)` (the Lead-acid block is lower on the same page) |

#### Why these ratings (18kPV, HR 201)

The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with
the same label counts as manual agreement even when the text skips it.

| field | basis |
|---|---|
| HR 201 | **high:** LCD in 0.1 V + 18kPV manual p.48 `Stop PV Charge Priority Volt(V)` and its figure |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 64 | ChargePowerPercentCMD | % | 1 | 0 | no | n/a (unused) | Modbus 0-100 (100) |
| HR 65 | DischgPowerPercentCMD | % | 1 | 0 | no | n/a (unused) | Modbus 0-100 (100) |
| HR 66 | ACChgPowerCMD | % | 1 | 0 | no | n/a (unused) | Modbus 0-100 (100) |
| HR 67 | ACChgSOCLimit | — | — | — | no | n/a (not served) | — |
| HR 68 b0-7 | ACChgStartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 68 b8-15 | ACChgStartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 69 b0-7 | ACChgEndHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 69 b8-15 | ACChgEndMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 70 b0-7 | ACChgStartHour1 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 70 b8-15 | ACChgStartMinute1 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 71 b0-7 | ACChgEndHour1 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 71 b8-15 | ACChgEndMinute1 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 72 b0-7 | ACChgStartHour2 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 72 b8-15 | ACChgStartMinute2 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 73 b0-7 | ACChgEndHour2 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 73 b8-15 | ACChgEndMinute2 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 74 | ChgFirstPowerCMD | — | — | — | no | n/a (not served) | — |
| HR 75 | ChgFirstSOCLimit | % | 1 | 0 | no | low (user override) | Modbus 1-101 (101) |
| HR 76 b0-7 | ChgFirstStartHour | — | — | — | no | n/a (not served) | — |
| HR 76 b8-15 | ChgFirstStartMinute | — | — | — | no | n/a (not served) | — |
| HR 77 b0-7 | ChgFirstEndHour | — | — | — | no | n/a (not served) | — |
| HR 77 b8-15 | ChgFirstEndMinute | — | — | — | no | n/a (not served) | — |
| HR 78 b0-7 | ChgFirstStartHour1 | — | — | — | no | n/a (not served) | — |
| HR 78 b8-15 | ChgFirstStartMinute1 | — | — | — | no | n/a (not served) | — |
| HR 79 b0-7 | ChgFirstEndHour1 | — | — | — | no | n/a (not served) | — |
| HR 79 b8-15 | ChgFirstEndMinute1 | — | — | — | no | n/a (not served) | — |
| HR 80 b0-7 | ChgFirstStartHour2 | — | — | — | no | n/a (not served) | — |
| HR 80 b8-15 | ChgFirstStartMinute2 | — | — | — | no | n/a (not served) | — |
| HR 81 b0-7 | ChgFirstEndHour2 | — | — | — | no | n/a (not served) | — |
| HR 81 b8-15 | ChgFirstEndMinute2 | — | — | — | no | n/a (not served) | — |
| HR 82 | ForcedDischgPowerCMD | — | — | — | no | n/a (not served) | — |
| HR 83 | ForcedDischgSOCLimit | — | — | — | no | n/a (not served) | — |
| HR 84 b0-7 | ForcedDischgStartHour | — | — | — | no | n/a (not served) | — |
| HR 84 b8-15 | ForcedDischgStartMinute | — | — | — | no | n/a (not served) | — |
| HR 85 b0-7 | ForcedDischgEndHour | — | — | — | no | n/a (not served) | — |
| HR 85 b8-15 | ForcedDischgEndMinute | — | — | — | no | n/a (not served) | — |
| HR 86 b0-7 | ForcedDischgStartHour1 | — | — | — | no | n/a (not served) | — |
| HR 86 b8-15 | ForcedDischgStartMinute1 | — | — | — | no | n/a (not served) | — |
| HR 87 b0-7 | ForcedDischgEndHour1 | — | — | — | no | n/a (not served) | — |
| HR 87 b8-15 | ForcedDischgEndMinute1 | — | — | — | no | n/a (not served) | — |
| HR 88 b0-7 | ForcedDischgStartHour2 | — | — | — | no | n/a (not served) | — |
| HR 88 b8-15 | ForcedDischgStartMinute2 | — | — | — | no | n/a (not served) | — |
| HR 89 b0-7 | ForcedDischgEndHour2 | — | — | — | no | n/a (not served) | — |
| HR 89 b8-15 | ForcedDischgEndMinute2 | — | — | — | no | n/a (not served) | — |
| HR 201 | PVChgFirstStopVolt | V | 0.1 | 1 | no | low (user override) | Modbus 400-595 (595) |

<!-- End of the generated part. -->

### HR 64-89 — charge/discharge schedule

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

#### Where each register lives (6000XP)

| reg | served from | writes accept (`tools/write6k.py`) | 6000XP manual |
|---|---|---|---|
| HR 64, 65, 66 | bytes `0x200068ae`, `0x200068af`, `0x200068b0` raw | 0-100 | silent |
| HR 68, 69 | u16 `0x200063e6`, `0x200063e8` raw | hour 0-23, minute 0-59 | p.44 setting 14 AC charge start/end time 1 |
| HR 70, 71 | u16 `0x200063ea`, `0x200063ec` raw | hour 0-23, minute 0-59 | p.44 setting 14 AC charge start/end time 2 |
| HR 72, 73 | u16 `0x200063ee`, `0x200063f0` raw | hour 0-23, minute 0-59 | p.44 setting 14 AC charge start/end time 3 |
| HR 75 | u32 `0x20006924` bits 16-23 | 1-101 (101 = off, as for HR 227) | silent |

- **HR 64-66 are stored but unused.** They hold 100 by default. The boot sanitizer resets a value above 100: HR 64 and 66 to
  100, HR 65 to 0.
- **Window writes** were tried one byte at a time, with the rest of the word at its boot value.
- **What HR 75 does:** as on the 12000XP, except that `ccaa-xx12xx` doesn't skip it on grid selector 1 or 5 ([trace](#what-hr-75-and-hr-201-stop-on-the-xps)).
- **LCD:** none of these is shown on the emulated segment LCD (`tools/seg6k.py`), so the windows are untraced there.
- **Not served** (constant 0, no RAM read): HR 67, 74, 76-81, 82, 83 and 84-89.

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 64-66 | **n/a (unused):** only the defaults, the sanitizer, the getter and the writer touch these bytes, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control). [Rule and method](../provenance.md#never-used-fields-owner-decision-2026-12). Evidence for HR 66 apart from that rule: medium (Modbus PDF + the write range; 0-100 fits % or 0.1 kW) |
| HR 68-73 | **high:** 6000XP manual p.44 setting 14 + manual v1.6.3 web settings `AC Charge Start Time 1-3` and `AC Charge End Time 1-3` (a Monitor Center chapter) |
| HR 75 | **low by user override: never publish** ([overrides](../provenance.md#user-overrides)). **Evidence alone: medium:** firmware bounds + Modbus PDF |
| HR 67, HR 74, HR 76-89 | **n/a (not served):** constant 0 on ccaa-xx12xx |

### HR 201 — PV charge priority, stop voltage

#### Where each register lives (6000XP, HR 201)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 201 | u32 `0x20006924` low half | silent |

#### Why these ratings (6000XP, HR 201)

| field | basis |
|---|---|
| HR 201 | **low by user override: never publish** ([overrides](../provenance.md#user-overrides)). **Evidence alone: low:** firmware bounds only: writes accept 40.0-59.5 V. No LCD field, 6000XP manual silent, no row in the Modbus PDF past HR 198, and no Monitor Center page fetched for this model |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 64 | ChargePowerPercentCMD | % | 1 | 0 | no | n/a (unused) | Modbus 0-100 (100) |
| HR 65 | DischgPowerPercentCMD | % | 1 | 0 | no | medium | Modbus 0-100 (100) |
| HR 66 | ACChgPowerCMD | kW | 0.1 | 1 | no | high | Modbus 0-165; Monitor Center 0-540; EG4 Connect 0-255 (50) |
| HR 67 | ACChgSOCLimit | % | 1 | 0 | no | high | Modbus 1-100; follows HR 160; EG4 Connect 0-100 (100) |
| HR 68 b0-7 | ACChgStartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 68 b8-15 | ACChgStartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 69 b0-7 | ACChgEndHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 69 b8-15 | ACChgEndMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 70 b0-7 | ACChgStartHour1 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 70 b8-15 | ACChgStartMinute1 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 71 b0-7 | ACChgEndHour1 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 71 b8-15 | ACChgEndMinute1 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 72 b0-7 | ACChgStartHour2 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 72 b8-15 | ACChgStartMinute2 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 73 b0-7 | ACChgEndHour2 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 73 b8-15 | ACChgEndMinute2 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 74 | ChgFirstPowerCMD | kW | 0.1 | 1 | no | high | Modbus 0-165; Monitor Center 0-540; EG4 Connect 0-160 (50) |
| HR 75 | ChgFirstSOCLimit | % | 1 | 0 | no | high | Modbus 0-100; EG4 Connect 0-100 (100) |
| HR 76 b0-7 | ChgFirstStartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 76 b8-15 | ChgFirstStartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 77 b0-7 | ChgFirstEndHour | h | 1 | 0 | no | high | Modbus 0-23 (23) |
| HR 77 b8-15 | ChgFirstEndMinute | min | 1 | 0 | no | high | Modbus 0-59 (59) |
| HR 78 b0-7 | ChgFirstStartHour1 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 78 b8-15 | ChgFirstStartMinute1 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 79 b0-7 | ChgFirstEndHour1 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 79 b8-15 | ChgFirstEndMinute1 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 80 b0-7 | ChgFirstStartHour2 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 80 b8-15 | ChgFirstStartMinute2 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 81 b0-7 | ChgFirstEndHour2 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 81 b8-15 | ChgFirstEndMinute2 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 82 | ForcedDischgPowerCMD | kW | 0.1 | 1 | no | high | Modbus 0-165; Monitor Center 0-500; EG4 Connect 0-160 (50) |
| HR 83 | ForcedDischgSOCLimit | % | 1 | 0 | no | high | Modbus 0-100; EG4 Connect 0-100 (20) |
| HR 84 b0-7 | ForcedDischgStartHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 84 b8-15 | ForcedDischgStartMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 85 b0-7 | ForcedDischgEndHour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 85 b8-15 | ForcedDischgEndMinute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 86 b0-7 | ForcedDischgStartHour1 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 86 b8-15 | ForcedDischgStartMinute1 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 87 b0-7 | ForcedDischgEndHour1 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 87 b8-15 | ForcedDischgEndMinute1 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 88 b0-7 | ForcedDischgStartHour2 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 88 b8-15 | ForcedDischgStartMinute2 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 89 b0-7 | ForcedDischgEndHour2 | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 89 b8-15 | ForcedDischgEndMinute2 | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 201 | PVChgFirstStopVolt | V | 0.1 | 1 | no | high | Modbus 800-1180; Monitor Center 800-1180 (1050) |

<!-- End of the generated part. -->

### HR 64-89 — charge/discharge schedule

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 64 | `0x2000d58c` u8 |
| HR 65 | `0x2000d58d` u8 |
| HR 66 | `0x2000d58e` u8 |
| HR 67 | `0x2000d58f` u8 |
| HR 68 | `0x2000d591` u8, `0x2000d590` u8 |
| HR 69 | `0x2000d593` u8, `0x2000d592` u8 |
| HR 70 | `0x2000d5e3` u8, `0x2000d5e2` u8 |
| HR 71 | `0x2000d5e5` u8, `0x2000d5e4` u8 |
| HR 72 | `0x2000d5e7` u8, `0x2000d5e6` u8 |
| HR 73 | `0x2000d5e9` u8, `0x2000d5e8` u8 |
| HR 74 | `0x2000d5ea` u8 |
| HR 75 | `0x2000d5eb` u8 |
| HR 76-81 | `0x2000d5ed` u8, `0x2000d5ec` u8; `0x2000d5ef` u8, `0x2000d5ee` u8; `0x2000d5f1` u8, `0x2000d5f0` u8; `0x2000d5f3` u8, `0x2000d5f2` u8; `0x2000d5f5` u8, `0x2000d5f4` u8; `0x2000d5f7` u8, `0x2000d5f6` u8 |
| HR 82 | `0x2000d5f8` u8 |
| HR 83 | `0x2000d5f9` u8 |
| HR 84-89 | `0x2000d5fb` u8, `0x2000d5fa` u8; `0x2000d5fd` u8, `0x2000d5fc` u8; `0x2000d5ff` u8, `0x2000d5fe` u8; `0x2000d601` u8, `0x2000d600` u8; `0x2000d603` u8, `0x2000d602` u8; `0x2000d605` u8, `0x2000d604` u8 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 64 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): only the settings code reads it, and it is in no DSP frame ([docs/76](../../../76-raising-confidence.md)) |
| HR 65 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): sets the discharge power limit, % |
| HR 66 | **high:** EG4 Connect (XR 60) has "AC Charge Power" here. Also read by the routine that checks the AC-charge time windows (`0x08069714`), and the manual names the setting in kW. Black-box (`tools/xr60_trace.py scales`): 0.1 kW, turned into a percentage of the unit's limit ([how](#power-settings-hr-66-74-82-xr-60)) |
| HR 67 | **high:** EG4 Connect (XR 60) has "End SOC" here. Also percentage limits that must stay above HR 160 (start SOC); the manual names the pair |
| HR 68 lo to HR 73 hi | **high:** EG4 Connect (XR 60) has "Charge Window 1 Start" to "Charge Window 3 End" here. Also black-box: the firmware switches AC charge on when the clock (HR 13/14) is inside this window |
| HR 74 | **high:** EG4 Connect (XR 60) has "PV Charge Power" here. Also read by the PV-first routine (`0x08069100`); scale as HR 66 |
| HR 75 | **high:** EG4 Connect (XR 60) has "Cut-Off SOC" here. Also black-box (`tools/xr60_trace.py settings`): PV-first charging stops at this SOC |
| HR 76-81 | **high:** EG4 Connect (XR 60) has "Charging Window 1 Start" to "Charging Window 3 End" here. Also black-box: the firmware switches PV-first charging on when the clock (HR 13/14) is inside this window |
| HR 82 | **high:** EG4 Connect (XR 60) has "Power Limit" here. Also read by the forced-discharge routine (`0x08068c02`); scale as HR 66 |
| HR 83 | **high:** EG4 Connect (XR 60) has "Cut-Off SOC" here. Also black-box (`tools/xr60_trace.py settings`): forced discharge stops at this SOC and resumes 5 % higher |
| HR 84-89 | **high:** EG4 Connect (XR 60) has "Discharge Window 1 Start" to "Discharge Window 3 End" here. Also black-box: the firmware switches the forced-discharge window flag on when the clock (HR 13/14) is inside this window |

#### Power settings HR 66, 74, 82 (XR 60)

✅ The ARM sends the DSP a percentage: `raw × 100 ÷ limit`, and refuses anything above the limit. The limit follows the unit's rated
power code, which the ARM builds from HR 0 / HR 1 data. With the code whose rating is 18.0 kW in the DSP's table, the limit is 165:

| raw | 20 | 45 | 80 | 100 | 150 | 165 | 166 |
|---|---|---|---|---|---|---|---|
| sent, % | 12 | 27 | 48 | 61 | 91 | 100 | refused |

- **0.1 kW** follows from the limit (165 = 16.5 kW, against 16 kW of rated output on the spec sheet) and the DSP's rated-power table.
- ❓ That a production XR 60 uses the 18.0 kW code is inferred from the spec sheet. Other codes have limits of 50-155.
- Before the rated power is set, the limit is 50.

### HR 201 — PV charge priority, stop voltage

#### Where each register lives (XR 60, HR 201)

| reg | served from |
|---|---|
| HR 201 | `0x2000d68c` u16 |

#### Why these ratings (XR 60, HR 201)

| field | basis |
|---|---|
| HR 201 | **high:** the Monitor Center writes it as `_12K_HOLD_CHARGE_FIRST_VOLT`, and its scripts give the XR 60 a range of its own, 80-118 V ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also the firmware does read it in the PV-first routine, which gives the 0.1 V scale |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 64 | ChargePowerPercentCMD | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) |
| HR 65 | DischgPowerPercentCMD | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) |
| HR 66 | ACChgPowerCMD | — | — | — | no | n/a (inherited) | Modbus 0-50 (50) |
| HR 67 | ACChgSOCLimit | — | — | — | no | n/a (inherited) | Modbus 1-100 (100) |
| HR 68 b0-7 | ACChgStartHour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 68 b8-15 | ACChgStartMinute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 69 b0-7 | ACChgEndHour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 69 b8-15 | ACChgEndMinute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 70 b0-7 | ACChgStartHour1 | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 70 b8-15 | ACChgStartMinute1 | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 71 b0-7 | ACChgEndHour1 | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 71 b8-15 | ACChgEndMinute1 | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 72 b0-7 | ACChgStartHour2 | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 72 b8-15 | ACChgStartMinute2 | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 73 b0-7 | ACChgEndHour2 | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 73 b8-15 | ACChgEndMinute2 | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 74 | ChgFirstPowerCMD | — | — | — | no | n/a (inherited) | Modbus 50-50 (50) |
| HR 75 | ChgFirstSOCLimit | — | — | — | no | n/a (inherited) | Modbus 0-100 (100) |
| HR 76 b0-7 | ChgFirstStartHour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 76 b8-15 | ChgFirstStartMinute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 77 b0-7 | ChgFirstEndHour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 77 b8-15 | ChgFirstEndMinute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 78 b0-7 | ChgFirstStartHour1 | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 78 b8-15 | ChgFirstStartMinute1 | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 79 b0-7 | ChgFirstEndHour1 | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 79 b8-15 | ChgFirstEndMinute1 | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 80 b0-7 | ChgFirstStartHour2 | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 80 b8-15 | ChgFirstStartMinute2 | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 81 b0-7 | ChgFirstEndHour2 | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 81 b8-15 | ChgFirstEndMinute2 | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 82 | ForcedDischgPowerCMD | — | — | — | no | n/a (inherited) | Modbus 50-50 (50) |
| HR 83 | ForcedDischgSOCLimit | — | — | — | no | n/a (inherited) | Modbus 0-100 (20) |
| HR 84 b0-7 | ForcedDischgStartHour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 84 b8-15 | ForcedDischgStartMinute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 85 b0-7 | ForcedDischgEndHour | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 85 b8-15 | ForcedDischgEndMinute | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 86 b0-7 | ForcedDischgStartHour1 | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 86 b8-15 | ForcedDischgStartMinute1 | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 87 b0-7 | ForcedDischgEndHour1 | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 87 b8-15 | ForcedDischgEndMinute1 | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 88 b0-7 | ForcedDischgStartHour2 | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 88 b8-15 | ForcedDischgStartMinute2 | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 89 b0-7 | ForcedDischgEndHour2 | — | — | — | no | n/a (inherited) | Modbus 0-23 (0) |
| HR 89 b8-15 | ForcedDischgEndMinute2 | — | — | — | no | n/a (inherited) | Modbus 0-59 (0) |
| HR 201 | PVChgFirstStopVolt | — | — | — | no | n/a (inherited) | Modbus 480-590 (560) |

<!-- End of the generated part. -->

### HR 64-89 — charge/discharge schedule

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

### HR 201 — PV charge priority, stop voltage

#### Why these ratings (GridBOSS, HR 201)

| field | basis |
|---|---|
| HR 203, HR 205 | **low:** the effect was run in emulation, but the names come from the 18kPV screen. The Modbus PDF and the GridBOSS manual don't have them, and the site's GridBOSS page doesn't offer them |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### HR 64-89 — charge/discharge schedule

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 64 ChargePowerPercentCMD | Modbus PDF p.18 | `ChargePowerPercentCMD` | charging power as a percentage, 0-100 % |
|  | others | — | silent (no HMI/LCD field on any model; no manual, Lux or Monitor Center entry) |
| HR 65 DischgPowerPercentCMD | Modbus PDF p.18 | `DischgPowerPercentCMD` | discharging power as a percentage, 0-100 % |
|  | others | — | silent (as HR 64) |
| HR 66 ACChgPowerCMD | Modbus PDF p.18 | `ACChgPowerCMD` | AC-charge percentage, 0-100 % |
|  | 18kPV LCD | `AC charge power(kW)` Charge page (p21) | two digits and one decimal, kW |
|  | 18kPV manual p.47; LCD Menu Map p.10, p.17 | `AC charge power (kW)`; `AC Charge Power (kW)` | caps the power drawn from the grid for charging |
|  | 18kPV manual p.54, p.56 (Monitor Center working modes) | `AC Charge Power(kW)` | most power to take from the grid for charging |
|  | Monitor Center Overview p.23, p.33 | `AC Charge Power (kW)`; `AC Charge Power(kW)` | the maximum grid charging power |
| HR 67 ACChgSOCLimit | Modbus PDF p.18 | `ACChgSOCLimit` | AC-charging SOC limit, 0-100 % |
|  | 18kPV LCD | `Stop AC charge SOC(%)` (p21) | whole % |
|  | 18kPV manual p.47; LCD Menu Map p.10, p.17 | `Stop AC Charge SOC (%)`; `Stop AC Charge SOC(%)/Volt(V)` | the SOC grid charging aims for |
|  | 18kPV manual p.56 (Monitor Center working modes) | `Start/Stop AC charge SOC (%)/Volt (V)` | start and stop points for grid charging |
|  | Lux LXP-LB-US 12K manual PDF page 39 (18kPV) | `Stop AC Charge SOC(%)` | target SOC of utility charging |
|  | Monitor Center Overview p.23, p.33 | `Stop AC Charge SOC (%)/Volt(V)`; `Start/Stop AC Charge SOC(%)` | the SOC at which grid charging stops |
| HR 68-73 ACChgStart/End{Hour,Minute}{,1,2} | Modbus PDF p.18 | `ACChgStartHour` … `ACChgEndMinute2` | AC charging start/end time, hour 0-23, minute 0-59, three windows |
|  | 12000XP HMI | `AC Charge Time:` › `P1 Start:` / `End:`, `P2`, `P3`, Settings › Charge p2/4 (time modes) | `HH:MM`, hour from the low byte |
|  | 12000XP manual p.56 (Fig 14.23); p.68-69 (§16.3, Monitor Center chapter) | `AC Chg Based On: According to time`; `AC Charge Start Time (1 – 3)`, `AC Charge End Time (1 – 3)` | up to three periods, 00:00-23:59; AC charges in any of them |
|  | 18kPV LCD | `Time 1`-`Time 3` start/end, Charge page (p21) | two-digit hour and minute |
|  | 18kPV manual p.47; LCD Menu Map p.10, p.17 | `AC Charge Start Time 1-3`, `AC Charge End Time 1-3` | up to three periods for grid charging |
|  | 18kPV manual p.56 (Monitor Center working modes) | `T1/T2/T3 Start and End` | the periods in which grid charging may run |
|  | 6000XP manual v1.7.3 p.44; v1.6.3 p.29 (Installer Settings, Monitor Center chapter) | `Start Time1-3` / `End Time1-3` (setting 14); `AC Charge Start Time 1-3`, `AC Charge End Time 1-3` | 00:00-23:59, default 00:00-00:00 |
|  | Lux SNA-US 6000 manual PDF page 35 (6000XP) | `Setting AC Charge time of 1 start` / `1 end` (setting 14) | 00:00-23:59, default 00:00-00:00 |
|  | Monitor Center Overview p.23, p.33 | `AC Charge Start Time 1-3`, `AC Charge End Time 1-3`; `T1/T2/T3 Start/End` | when grid charging starts and stops; p.23 adds that inside a period AC charges only while SOC and voltage are within the start/stop limits |
| HR 74 ChgFirstPowerCMD | Modbus PDF p.18 | `ChgFirstPowerCMD` | charging-priority percentage, 0-100 % |
|  | 18kPV LCD | `Charge first power(kW)` Charge first (PV) page (p26) | two digits and one decimal, kW |
|  | 18kPV manual p.48; LCD Menu Map p.10, p.17 | `PV Charge Priority power (kW)`; `Charge First Power (kW)` | caps PV charging power |
|  | 18kPV manual p.57 (Monitor Center working modes) | `PV Charge Power(kW)` | most power to charge the battery from solar |
|  | Lux LXP-LB-US 12K manual PDF page 39 (18kPV) | `charge first power(kW)` | limits PV charge power |
|  | Monitor Center Overview p.23, p.34 | `PV Charge Power(kW)` | the maximum solar charging power |
| HR 75 ChgFirstSOCLimit | Modbus PDF p.18 | `ChgFirstSOCLimit` | charging-priority SOC limit, 0-100 % |
|  | 12000XP HMI | `PVChg First Stop SOC` Settings › Application p2 | whole %, renders up to `101%` |
|  | 18kPV LCD | `Stop charge first SOC(%)` (p26) | whole % |
|  | 18kPV manual p.48; LCD Menu Map p.10, p.17 | `Stop PV Charge Priority SOC(%)`; `Stop Charge first SOC(%)/Volt(V)` | target SOC of PV charge priority |
|  | 18kPV manual p.57 (Monitor Center working modes) | `PV Charge Priority Stop SOC (%)` | stop point of the mode, by SOC |
|  | Lux LXP-LB-US 12K manual PDF page 39 (18kPV) | `Charge first SOC(%)` | target SOC for PV charge first |
|  | Monitor Center Overview p.23, p.34 | `PV Charge Priority Stop SOC (%)`; `PV Charge Priority Stop SOC(%)/Volt` | charge-first mode ends when SOC reaches it |
| HR 76-81 ChgFirstStart/End{Hour,Minute}{,1,2} | Modbus PDF p.18-19 | `ChgFirstStartHour` … `ChgFirstEndMinute2` | charging-priority start/end time, three windows |
|  | 18kPV LCD | `Time 1`-`Time 3` start/end (p26) | two-digit hour and minute |
|  | 18kPV manual p.48; LCD Menu Map p.10, p.17 | `Charge First Start Time 1-3`, `Charge First End Time 1-3` | up to three periods for PV charging first |
|  | 18kPV manual p.57 (Monitor Center working modes) | `T1/T2/T3` | three start/stop times for the mode |
|  | Monitor Center Overview p.23, p.34 | `Battery Priority Start Time 1-3`, `Battery Priority End Time 1-3`; `T1/T2/T3 Start/End` | when the charge-first setting starts and ends |
| HR 82 ForcedDischgPowerCMD | Modbus PDF p.19 | `ForcedDischgPowerCMD` | forced-discharge percentage, 0-100 % |
|  | 18kPV LCD | `Forced discharge` › `Discharge power(kW)` Discharge page (p22) | two digits and one decimal, kW |
|  | 18kPV manual p.48, p.63; LCD Menu Map p.11, p.18 | `Discharge power (kW)`; `Discharge Power(kW)` | the power the battery is forced out at |
|  | 18kPV manual p.58 (Monitor Center working modes) | `Forced Discharge Power(kW)` | upper limit of battery discharge power |
|  | Monitor Center Overview p.25, p.35 | `Forced Discharge Power(kW)` | the forced-discharge power limit |
| HR 83 ForcedDischgSOCLimit | Modbus PDF p.19 | `ForcedDischgSOCLimit` | forced-discharge SOC limit, 0-100 % |
|  | 18kPV LCD | `Stop discharge SOC(%)` (p22) | whole % |
|  | 18kPV manual p.48; LCD Menu Map p.11, p.18 | `Stop discharge` value; `Stop Discharge SOC(%)/Volt(V)` | forced discharge runs until SOC (or voltage) reaches it |
|  | 18kPV manual p.58 (Monitor Center working modes) | `Stop Discharge SOC (%)` | ends the forced discharge at this SOC |
|  | Monitor Center Overview p.25, p.35 | `Stop Discharge SOC(%)/Volt(V)`; `Stop Discharge SOC(%)/Volt` | below this SOC the forced discharge stops |
| HR 84-89 ForcedDischgStart/End{Hour,Minute}{,1,2} | Modbus PDF p.19 | `ForcedDischgStartHour` … `ForcedDischgEndMinute2` | forced-discharge start/end time, three windows |
|  | 18kPV LCD | `Time 1`-`Time 3` start/end (p22) | two-digit hour and minute |
|  | 18kPV manual p.48; LCD Menu Map p.11, p.18 | the programmed period; `Discharge Start Time 1-3`, `Discharge End Time 1-3` | up to three forced-discharge periods |
|  | 18kPV manual p.58 (Monitor Center working modes) | `T1/T2/T3` | three start/stop times for the mode |
|  | Monitor Center Overview p.25, p.35 | `Forced Discharge Start Time 1-3`, `Forced Discharge End Time 1-3`; `T1/T2/T3 Start/End` | when forced discharge starts and ends |

| field | our description vs the Monitor Center |
|---|---|
| HR 66 ACChgPowerCMD | adds: the 18kPV's 0.1 kW encoding and rated-power cap; the Overview's kW isn't borne out on the 12000XP or 6000XP |
| HR 67 ACChgSOCLimit | agrees (18kPV). narrows: on the 12000XP and 6000XP the Overview's `Stop AC Charge SOC` is HR 161 |
| HR 68 lo ACChgStartHour | adds: packing, the HR 120 mode gating and the DSP push |
| HR 68 hi ACChgStartMinute | adds: packing |
| HR 69 lo ACChgEndHour | adds: packing |
| HR 69 hi ACChgEndMinute | adds: packing |
| HR 70 lo ACChgStartHour1 | adds: packing |
| HR 70 hi ACChgStartMinute1 | adds: packing |
| HR 71 lo ACChgEndHour1 | adds: packing |
| HR 71 hi ACChgEndMinute1 | adds: packing |
| HR 72 lo ACChgStartHour2 | adds: packing |
| HR 72 hi ACChgStartMinute2 | adds: packing |
| HR 73 lo ACChgEndHour2 | adds: packing |
| HR 73 hi ACChgEndMinute2 | adds: packing |
| HR 74 ChgFirstPowerCMD | adds: the 0.1 kW encoding and cap |
| HR 75 ChgFirstSOCLimit | adds: per-model range and the HR 201 voltage partner |
| HR 76-81 ChgFirstStart/End{Hour,Minute}{,1,2} | agrees; the Overview's p.23 label `Battery Priority` is the same mode under another name |
| HR 82 ForcedDischgPowerCMD | adds: the 0.1 kW encoding and cap |
| HR 83 ForcedDischgSOCLimit | agrees on the SOC form (this register holds no voltage) |
| HR 84-89 ForcedDischgStart/End{Hour,Minute}{,1,2} | adds: packing |

The Monitor Center is silent on: HR 64 ChargePowerPercentCMD, HR 65 DischgPowerPercentCMD.

#### Charge p2 layout per *AC Chg Based On* (HR 120 bits 1-3) — the selector for these windows

| value | HMI option text (rendered) | 12000XP manual option (p.55) | Modbus PDF (HR 120 `ACChargeType`, p.21) | sub-fields drawn (rendered) |
|---|---|---|---|---|
| 0 | `Disable` | Disable (default) | 0 disable | AC Charge Battery Current only |
| 1 | `According to time` | According to Time | 1 according to time | + `AC Charge Time:` P1-P3 Start/End (HR 68-73) |
| 2 | `According to Bat Volt` | According to Bat Voltage | 2 according to voltage | + `AC Charge Battery Voltage:` Start/End (HR 158/159) |
| 3 | `According to Bat SOC` | According to Bat SOC | 3 according to SOC | + `AC Charge Battery SOC :` Start/End (HR 160/161) |
| 4 | `Battery Volt and Time` | Battery Volt and Time | **absent** | P1-P3 windows + Voltage Start/End |
| 5 | `Battery SOC  and Time` | Battery SOC and Time | **absent** | P1-P3 windows + `AC Charge Battery SOC :` Start/End |
| 6+ | `-` (out of table) | — | — | windows only |

Rating of the enum: values 0-3 **very high** (rendered text = 12000XP manual list = Modbus PDF), values 4/5 **high** (rendered text = 12000XP manual list; 12000XP extensions the Modbus PDF's 0-3 lacks). Value 3 was rendered with seed `0x2000c88f = 0x96`. This belongs to [function-switches](function-switches.md); recorded here because it gates the windows. Sub-field ⇄ register links proven in the same renders: `AC Charge Battery Current` = HR 168 (`0x2000c8ec`, 0.1 A RAM, shown whole A: 456 → `45A`), Voltage Start/End = HR 158/159 (`0x2000c8ee/f0`: 451/553 → `45.1V`/`55.3V`), SOC Start/End = HR 160/161 (`0x2000c8f2/f3`: 17/93 → `17%`/`93%`, in both mode 3 and mode 5) — see [ac-charge](ac-charge.md).

#### Trace evidence (12000XP)

- **Modbus end:** holding getter `sub_0801d48c` (`tools/reg_ram_trace.py hr 63 90`): HR 64/65/66 → bytes `0x2000cd5e/5f/60` (raw); HR 68-73 → half-words `0x2000c896…c8a0` (settings `+0x3a…+0x44`, raw); HR 75 → `ldr [0x2000cd5c+0x78]; lsr #16; and #0xff`; HR 67, 74, 76-89 → no RAM read (constant 0).
- **HMI end:** per-field editors `sub_08008b04` (P1 Start, `0x2000c896`), `sub_08008b30` (P1 End, `c898`), `sub_08008b60` (P2 Start, `c89a`), `sub_08008b90` (P2 End, `c89c`), `sub_08008bb8` (P3 Start, `c89e`), `sub_08008be4` (P3 End, `c8a0`) each split the half-word into `uxtb` (first argument = hour) and `>> 8` (minute). No HMI code touches `0x2000cd5e-60`.
- **Render checks** (seed → Settings › Charge p2/4, keys `PA11,PC9,PA11,PA8,PA8,PA11,PA8`): HR 120 (`0x2000c88f`) = `0x92` + HR 68 = `0x0001` → `P1 Start: 01:00`; `0x0501` → `01:05`; HR 70 = `0x0303` → `P2 Start: 03:03`; HR 72 = `0x0505` → `P3 Start: 05:05`. HR 69 alone = `0x0102` → `End: 02:01`; then all six at once, HR 68-73 = `0x0b01 0x1617 0x2103 0x2c0c 0x3705 0x3b10` → `P1 Start: 01:11 End: 23:22`, `P2 Start: 03:33 End: 12:44`, `P3 Start: 05:55 End: 16:59`. HR 120 = `0x90|(m<<1)` for m = 0…6 gives the option texts in the [Charge p2 table](#charge-p2-layout-per-ac-chg-based-on-hr-120-bits-1-3--the-selector-for-these-windows). Charge p1: seeding `0x2000cdd4 = 0x4d021f` (HR 75 = 77) and `0x2000cddc = 0x580209` showed `System Charge Volt Limit: 52.1V`, `SOC Limit: 88%`, the cddc copy, not HR 75's. Application p2 (keys `PA11,PC9,PA11,PA8,PA11,PA8`): `0x2000cdd4 = (101<<16)|595` → `PVChg First Stop SOC:101%`; `(1<<16)|595` → `1%`; `(88<<16)|567` → `PVChg First Stop Volt:56.7V`, `PVChg First Stop SOC: 88%`.
- **HR 75 editors:** `sub_08009b80/ba8` (volt, 40.0-59.5 V) and `sub_08009bd8/c04` (SOC, max 101) edit the word at `0x2000cdd4`.

#### HR 64-66 on the 12000XP: no consumer (prompted by the 18kPV)

The 18kPV proves HR 66/74/82 are **0.1 kW** through its LCD ([18kPV](#18kpv)). That doesn't
carry over to the 12000XP:

- **Bounds differ.** The 18kPV caps HR 66 at the rated power (`0..120` on a 12 kW model). The
  12000XP writer `sub_0801f596` takes a flat 0-100 and the boot sanitiser `sub_08013808` clamps to
  the same range, so a 12.0 kW value (120) is refused on a 12 kW unit. A 0-100 window fits the
  Modbus PDF's %, not 0.1 kW.
- **Nothing reads them.** `tools/ramxref.py 0x2000cd5e 0x2000cd61` finds only the defaults
  (`sub_08012f06`), the sanitiser, the getter and the writer. `tools/dsp_push_matrix.py` finds no
  DSP-push byte for HR 64/65/66 ([Test coverage](#test-coverage)). (ramxref resolves only
  constant-base accesses, so a block copy isn't ruled out. The push matrix covers the DSP side.)
- **Real unit:** `lxp-factory/dongle-packet-dumps/12000xp-init.pcap` reads HR 64/65/66 =
  100/100/100 (black-box, not a rating signal).

So on the 12000XP these three are stored settings with no observed effect, and their unit can't
be proven from behaviour.

#### LCD to ARM settings path (18kPV)

Proven by emulation. A touch entry
(`13_*.bin`, decoded by `tools/dgus.py touch`) uploads its VP with a DWIN `0x83`
frame. The ARM RX parser `sub_0803a152` stores any VP ≥ `5100` into the shadow.
The page's *Set* key writes VP `517E` = bit mask (bit 4 = AC-charge group), and that
arms flag `0x20009a8e`. The following `517F` upload runs the apply `sub_08038018`,
which byte-copies the shadow into the settings struct. Uploading
07:30-08:45 / 16:00-23:59 / 01:05-02:12 and then Set gave HR 68-73 =
`0x1e07 0x2d08 0x0010 0x3b17 0x0501 0x0c02`.

#### Rated-power caps on the 18kPV

The caps on HR 66/74/82 are derived at boot by the settings sanitizer `sub_08017d54` from the model code, the top 3 bits of HR 0
(settings byte `0x200088ec`). The cold emulator doesn't reach it, so `tools/trace18k.py` sets the model code and runs the
sanitizer itself.

- **Model 6** (12.0 kW, the only code that matches the 18kPV manual's 12000 W rated output): `trace18k.py hr 64 90 --writes`
  gives HR 66/74/82 `0..120`, HR 67 `6..100`, and the windows `lo ≤ 23, hi ≤ 59`.
- **Model 0** (5.0 kW): HR 66 is `0..50`.
- **Rated power by model code**, 0.1 kW, emulated for every code: 0→50, 1→76, 2→80, 3→114, 4→100, 5→96, 6→120, 7→70.

The same caps apply across the whole FAAB family (12kPV, 18kPV, FlexBOSS), keyed by rating code, and newer builds add 4-bit
codes 8-15 for the FlexBOSS ratings. The sanitizer also derives the reported `E`/`F` family letter from the code. The full
per-build tables are in [67-firmware-family-rating-codes.md](../../../67-firmware-family-rating-codes.md), reproducible with
`tools/rating_sweep.py`. Note HR 101/102 battery current is scaled by rating on 1B but **no longer clamped** by build 2A.

#### Unit of HR 66/74/82 on the 18kPV: 0.1 kW

- **Through the LCD:** the register's byte is the same RAM as the VP byte (`trace18k.py` seeds the RAM and compares), and the LCD
  displays and enters it as 2.1 digits next to a `(kW)` label. So raw 120 shows `12.0` kW, which matches the rated power. (Unlike
  IR 7-9, where the LCD's kW reading of a W register is implausible.)
- **Through the write cap:** it is the rated power in 0.1 kW.
- **Internally:** after a write the firmware converts the value to percent of rated with `sub_080364f8` (code 6:
  `(v·100 + 60) / 120`; 50 → 42 %, 120 → 100 %) and stores the result at `0x20000070` / `71` / `72` for the control path. The
  Modbus PDF's "%" describes that internal value, not the register.

#### Names and terminology

- **Windows:** the Modbus PDF's `ACChgStart/End…` with suffix none, `1`, `2` are the 12000XP HMI's `P1/P2/P3 Start/End` under
  `AC Charge Time:`, the 12000XP manual's "time period 1-3", the 18kPV LCD's `Time 1-3` and the 18kPV manual's "T1/T2/T3".
- **12000XP option texts:** the HMI says `According to Bat Volt` and `Battery SOC  and Time` (double space); the manual says
  "According to Bat Voltage" and "Battery SOC and Time".
- **Charge priority:** the Modbus PDF's `ChgFirst…` is `Charge first` on the 18kPV LCD, "PV Charge Priority" in its manual and
  `PVChg First` on the 12000XP HMI.
- **Forced discharge:** the Modbus PDF's `ForcedDischg…` is `Forced discharge` / `Discharge power(kW)` on the 18kPV LCD and
  "Forced Discharge Power(kW)" in its manual.
- **HR 138-143** may be 0.1 % versions of the power registers here (Modbus PDF p.23). No model serves them
  ([battery-setup](battery-setup.md)).
- **The 12000XP manual predates the factory 07 image:** its §14.7 (p.55) still shows `Lead-Acid Floating Voltage` on Charge p1,
  no System Charge limits and a page count of "x / 3", while the image has 4 Charge pages.

#### Conflicts

- **12000XP HR 66 and the DSP:** the static config-builder trace leaves its push unresolved, while `tools/dsp_push_matrix.py` and
  the `DSP_PUSH` test find that it isn't pushed.

### HR 201 — PV charge priority, stop voltage

#### Labels by source (HR 201)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 201 PVChgFirstStopVolt | 12000XP HMI | `PVChg First Stop Volt:` Application p2 | editable, 0.1 V |
|  | 18kPV LCD | `Stop charge first Volt(V)` Charge › Charge first (PV) (p26, p33) | editable, 0.1 V |
|  | 18kPV manual p.48 (+ p.48 figure) | `Stop PV Charge Priority Volt(V)` | battery voltage that is the target for PV charge priority |
|  | 18kPV LCD Menu Map PDF p.10, p.17 | `Stop Charge first SOC(%)/Volt(V)` | threshold where PV charging of the battery stops |
|  | Lux LXP-LB-US 12K manual p.35 (18kPV) | `Charge first Volt(V)` | target battery voltage for PV charge first |
|  | Monitor Center Overview p.23, p.34 | `PV Charge Priority Stop Volt (V)`; `PV Charge Priority Stop SOC(%)/Volt` | charge-first mode ends when the battery reaches this voltage |
|  | Monitor Center: 18kPV manual v2.4.2 p.45, p.51 (Installer Settings) | `PV Charge Priority Stop SOC (%)/Volt (V)` | battery charging stops once SOC or voltage goes past the limit |

| field | our description vs the Monitor Center |
|---|---|
| HR 201 PVChgFirstStopVolt | adds: per-model ranges and the HR 75 partner |

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

#### Names and terminology (HR 201)

- **HR 201:** 12000XP HMI `PVChg First Stop Volt`, 18kPV LCD `Stop charge first Volt(V)` and 18kPV manual "Stop PV Charge
  Priority Volt(V)" (p.48) are the same setting, the target battery voltage that ends PV-charge-first.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

### HR 64-89 — charge/discharge schedule

- **HR 75 / HR 201 in AC First:** no automated test. Emulation tools only: `tools/acfirst_stop.py` and `tools/acfirst_hybrid.py`
  (both ARMs) and `tools/ghidra/EmuAcFirst.java` (both DSPs).
- **Writability + DSP push (HR 64-73):** [`test_dsp_push.py`](../../../../tests/test_dsp_push.py) / [`dsppush_contract.py`](../../../../tests/dsppush_contract.py) — `WRITABLE_64_89`/`INERT_64_89` pin which registers store, and `DSP_PUSH` pins that HR 68-73 (AC-charge windows) push to config block 4 while HR 66 (power) is stored but not pushed.
- **AC-charge windows vs RTC (HR 68-73):** [`test_timewindow.py`](../../../../tests/test_timewindow.py) / [`timewindow_contract.py`](../../../../tests/timewindow_contract.py) `acchg` — the factory evaluator profile (`0x08034590`) runs on the committed `ceaa-07xx_vE_260214.bin`, where these tests **pass** (`test_acchg_factory_*`); they skip cleanly on images that lack it, e.g. the older 05-series image (see [`docs/41`](../../../41-charge-discharge-schedule-gates.md), [`docs/39`](../../../39-parity-roadmap.md) T15).
- **HR 67 + HR 74-89:** contract-asserted **inert** in the factory image (a dongle write does not store) — see `INERT_64_89`.
- **Write validation (HR 66, T04):** [`test_settings_validate.py`](../../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../../tests/settings_contract.py) — in-range `50` accepted, `101` (> max 100) rejected with Modbus exception 3 (not clamped, not stored); host [`test_settings_validate.c`](../../../../tests/test_settings_validate.c).
- **Flash persistence (T03):** HR 64-66, 68-73 and 75 are pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py)) and round-trip **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../../tests/test_arm_sim.py)). (HR 67 and 74/76-89 are inert/not pinned — see above.)

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): the XR 60 settings that the app has went from medium to high.
- 2026-12, the [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12) was narrowed (owner decision): the Overview is background only, and a page fetched for a
  model counts like its manual. The name of HR 66 on the 12000XP went from high to medium. Evidence alone, HR 75 went from high to very high on the 12000XP and to medium on the 6000XP.

### HR 64-89 — charge/discharge schedule

- 2026-12, [user override](../provenance.md#user-overrides): HR 75 on the 12000XP and 6000XP (high on evidence) is never published.
- 2026-12: the hybrid-mode dependency was checked end to end (ARM frames through the DSP parser, random settings, output clamp). It
  holds. New: 6000XP `xx12` firmware keeps hybrid mode on when the selector changes to 1.
- 2026-12, **corrected:** HR 75/201 hand the PV from the battery to the loads, which needs hybrid mode. An earlier version said only that
  PV charging drops to about 50 W, and that skipping the limits on selector 1 or 5 was a 12000XP trait; newer 6000XP firmware does it too.
- 2026-12: HR 75's effect on the 12000XP and 6000XP was traced: it ends PV charging inside AC First windows. Ratings unchanged.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 66 on the 12000XP went from medium to high name, medium unit.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 75 on the 12000XP went from medium to high.
- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 64, HR 65 on the 6000XP went from medium to n/a (unused).
- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 66 on the 6000XP went from high to n/a (unused).
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 68-73 and HR 75 on the 6000XP went from medium to high.
- 2026-12: HR 75's source on the 12000XP was corrected: it is bits 16-23 of the word at `0x2000cdd4`, shown as
  `PVChg First Stop SOC`, not the Charge p1 `System Charge SOC Limit` (HR 227).
- 2026-12: HR 70-73 on the 18kPV were listed as contiguous with HR 68/69. They live at `0x2000895e-65`.
- 2026-12: HR 69, 71 and 73 and HR 120 mode 3 on the 12000XP became render-proven. Older emulator runs blanked the screen for a
  non-zero *End* word, several windows together, or mode 3; the current `tools/arm_sim.py` renders all of them. HR 120 value 3 was
  medium until then.
- 2026-12: the GridBOSS section was added.

### HR 201 — PV charge priority, stop voltage

- 2026-12, [user override](../provenance.md#user-overrides): HR 201 on the 12000XP (high on evidence) and 6000XP is never published. It
  replaces the earlier override that published it on the 6000XP.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 201 on the 12000XP went from medium to high.
- 2026-12, **corrected:** HR 201 on the 6000XP went from high to low. Its medium rested on "firmware
  bounds + Modbus PDF", but the PDF has no row for it, so the Monitor Center rule had no medium to raise.
- 2026-12: HR 201 on the 6000XP went from low to high by user override.
