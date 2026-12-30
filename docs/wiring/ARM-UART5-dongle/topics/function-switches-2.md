# Function switches: HR 179 and 226

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP HR 179, 226; 18kPV HR 179, 226; 6000XP HR 179, 226; XR 60 HR 179, 226.

**Also on this subject:**

- [diagnostics](diagnostics.md): HR 229 Offline timeout

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| HR 179 b0 | ACCTDirection | all | Grid CT direction | For a grid CT that is fitted backwards. 0 = normal; 1 = reversed. **12000XP:** The screen shows it only while HR 226 bit 2 (grid CT connection) is on. From App 0x07 it is refused while HR 0 bits 0-4 are 1 or 5. **6000XP:** Refused while HR 0 bits 0-4 are 1. Works only with HR 226 bit 2 on, from DSP 0x0E. **XR 60:** 1 flips the sign of the measured grid power. | HMI trace |
| HR 179 b1 | PVCTDirection | all | PV CT direction | For a PV CT that is fitted backwards, by the Modbus PDF. 0 = normal; 1 = reversed. **12000XP:** Stored, but nothing uses it. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b2 | AFCIAlarmClr | all | Clear PV arc fault | Writing 1 clears a latched arc fault. **12000XP:** The firmware sets it back to 0 once the fault is cleared. **18kPV:** Stays 1 until a restart, so write 0 afterwards. **GridBOSS:** Cleared at every start. | HMI trace |
| HR 179 b3 | BatWakeupEn | 12000XP, 6000XP | Battery wake-up | Enables waking the battery, by the Modbus PDF. **12000XP:** Stored, but nothing uses it. The screen's Battery Wake up entry doesn't touch this bit. **6000XP:** Its manual has a setting of that name (17), but that doesn't touch this bit. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b3 | ExportPVOnly | 18kPV, XR 60 | Export PV only | Inside the forced discharge windows, sends the PV power to the grid while the battery only covers the loads. The Modbus PDF calls this bit battery wake-up. **18kPV:** Works only inside the forced discharge windows (HR 84-89, or half-hour mark 3), also with HR 21 bit 10 off, and only above the forced discharge stop limit. The export is set to equal the PV power, and the battery isn't charged. **XR 60:** Works only inside the forced discharge windows, also with HR 21 bit 10 off. The battery runs the home and isn't charged from PV. Taken only with HR 21 bit 15 on and HR 103 above 0. | EG4 Connect app |
| HR 179 b4 | VoltWattEn | all | Volt-watt, enable | Cuts the output power as the grid voltage rises (HR 181-184). **12000XP:** Stored, but nothing uses it. **18kPV:** On US units, the output power falls in a line from 100 % at HR 181 to HR 184 at HR 182. Some grid rules turn it on. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b5 | TriptimeUnit | all | Trip-time unit | Changes the unit of the grid trip times. **12000XP:** Stored, but nothing uses it. **18kPV:** 0 = 0.01 s; 1 = 0.1 s. ⚠️ 1 makes every trip time (HR 29-50) ten times longer. **XR 60:** 1 makes every trip time ten times longer. **GridBOSS:** 1 makes every trip time ten times longer. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b6 | ActPowerCMDEn | all | Active-power command, enable | Enables the active-power command, by the Modbus PDF. **12000XP:** Stored, but nothing uses it. **XR 60:** While it is 0, HR 60 is ignored and the limit is 100 %. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b7 | GridPeakShavingEn | all | Grid peak shaving, enable | The battery helps to keep the grid import under a set power. The Modbus PDF doesn't name this bit. **12000XP:** Stored, but nothing uses it. **18kPV:** Without it, writes to HR 206 and 232 are refused. **XR 60:** Without it, writes to HR 206 and 232 are refused. | HMI trace |
| HR 179 b8 | GenBoostEn | all | Generator boost, enable | PV and the battery help the generator, so that it stays within HR 177. The Modbus PDF doesn't name this bit. **12000XP:** While it is off, only AC charging is held back, so the loads can go above HR 177. **18kPV:** On no screen. Needs release FAAB-1818 (2024-02) or later. **6000XP:** While it is off, only AC charging is held back, so the loads can go above HR 177. Works from DSP 0x0D. **XR 60:** Holds the generator under HR 177 by cutting battery charging. | HMI trace |
| HR 179 b9 | ACChgOperatingMode | all | AC charge control by | What starts and stops charging from the grid and from the generator. The Modbus PDF doesn't name this bit. 0 = SOC; 1 = battery voltage. **12000XP:** HR 120 makes this choice. EG4 Connect offers this one, but App 0x07 never reads it. **18kPV:** ⚠️ From App 0x20 this bit and bit 10 are tied: a write that changes one gives the other the same value. **6000XP:** HR 120 makes this choice. **XR 60:** Charging ends at HR 227 (SOC) or HR 228 (voltage). Also used for the generator. **GridBOSS:** Decides for the generator and for the AC-couple ports. | HMI trace |
| HR 179 b10 | DischgOperatingMode | all | Discharge control by | What stops the battery's discharge. The Modbus PDF doesn't name this bit. 0 = SOC; 1 = battery voltage. **12000XP:** HR 120 bits 4-5 make this choice. EG4 Connect offers this one, but App 0x07 never reads it. **18kPV:** ⚠️ From App 0x20 this bit and bit 9 are tied: a write that changes one gives the other the same value. It also picks SOC or voltage for AC couple (HR 220-223) and smart load (HR 213-216). **6000XP:** HR 120 bits 4-5 make this choice. **XR 60:** The discharge limits: HR 105 and 125 (SOC), or HR 169 and 100 (voltage). Also used by the smart load. **GridBOSS:** Decides for the smart loads. | HMI trace |
| HR 179 b11 | ACCoupleEn | all | AC couple, enable | For a grid-tie inverter on the generator or smart-load port. It can't be on together with bit 13. The Modbus PDF doesn't name this bit. **18kPV:** Setting it also sets HR 110 bit 9. **6000XP:** Works from DSP 0x0E. **XR 60:** Setting it also sets HR 110 bit 9. | HMI trace |
| HR 179 b12 | PVArcEn | all | PV arc detection, enable | Enables the detection of arcs in the PV wiring (AFCI). The Modbus PDF doesn't name this bit. **12000XP:** On ceaa-07xx only the screen can set it, and any accepted write to HR 179 turns it off. Older versions take a write. **6000XP:** The manual gives enabled as the default. The DSP gets it and never uses it. | HMI trace |
| HR 179 b13 | SmartLoadEn | all | Smart load, enable | Uses the generator port as a smart-load output. It can't be on together with bit 11. The Modbus PDF doesn't name this bit. **6000XP:** Works from DSP 0x0E. | HMI trace |
| HR 179 b14 | RSDDisable | all | Rapid shutdown, disable | 1 turns rapid shutdown off. A switch that says "enable" must invert it. The Modbus PDF doesn't name this bit. **6000XP:** The DSP gets it and never uses it. | HMI trace |
| HR 179 b15 | GridAlwaysOn | all | Smart load always on with the grid | Keeps the smart-load output on whenever the grid is present. The Modbus PDF doesn't name this bit. **6000XP:** Works from DSP 0x0E. | HMI trace |
| HR 226 b2 | GridCTConnection | all | Grid CT connected | Says that a current transformer measures the grid connection. **12000XP:** Shows the CT ratio and direction rows on the screen. In a parallel system it also makes the units share their CT readings (DSP code, not run). From App 0x07 a change also sets HR 119 (0 when on, 20 when off), and it is refused while HR 0 bits 0-4 are 1 or 5. **18kPV:** Stored. No screen shows it. **6000XP:** Setting 23 on the screen. | HMI trace |
| HR 226 b3 | RunWithoutGrid | all | Run without grid | For a system with no AC input. **12000XP:** Stored, but nothing uses it. **18kPV:** Hides the three grid warnings, W016-W018 (no AC, voltage, frequency). It changes nothing else that was found. **6000XP:** No screen shows it. **XR 60:** While on, warnings 16-18 are kept out of IR 63. | HMI trace |
| HR 226 b4 | NPEConnectInner | all | Neutral-ground bond | Bonds neutral to ground inside the inverter while it runs off grid. The relay opens as soon as the grid or the generator is connected. **12000XP:** A dynamic bond: the relay closes only while the inverter makes its own output, on the parallel master. **18kPV:** Stored. No screen shows it. From DSP 0x17 it closes a relay output on the parallel master. It closes only while the grid relay is open, and only on boards that have the strap for it. **6000XP:** The factory restore leaves it off. The v1.7.3 manual gives Enable as the default, the LuxPower manual Disable. A dynamic bond: the relay closes only while the inverter makes its own output, on the parallel master. **XR 60:** ⚠️ Don't set it. While on, the unit closes a neutral-ground relay whenever the grid relay is open; the manual says this model never makes that bond. | HMI trace |
| HR 226 b5 | ForceStandby | 12000XP, 6000XP | Force standby | Puts the inverter in standby. | firmware trace |
| HR 226 b6 | OfflineTimeoutEn | 12000XP, 6000XP | Offline timeout, enable | Goes to standby when no Modbus request has come for the set time. **12000XP:** The time is in HR 229. **6000XP:** The time is in HR 229. | firmware trace |
| HR 226 b7 | ParaSettingsSync | 18kPV, XR 60 | Parallel settings sync | Sends this unit's settings to the other units of a parallel system. The name is ours. **18kPV:** Sends this unit's settings to the other units of a parallel system, a few at a time. HR 0, 1, 21, 90, 91, 110 and 179 go whatever it says. No screen shows it. The name is ours. **XR 60:** Sends this unit's settings to the other units of a parallel system, as on the 18kPV. Read in the code, not run. | firmware trace |
| HR 226 b10 | GridBossEnable | 18kPV, XR 60 | Smart port box, enable | Says that EG4's smart port box is connected, by the name EG4's apps give it. **18kPV:** EG4 Connect calls it GridBOSS Enable.  From App 0x1E it only stays on with DSP firmware 0x1D or later, on a single or master unit. It tells the DSP (0x1E and up) that a GridBOSS is there. Also a switch on the inverter's own screen (Advanced, page 2, Grid Boss). **XR 60:** EG4 Connect calls it GridBOSS Enable. What it switches isn't traced. | EG4 Connect app |
| HR 226 b15 | GenQuickChargeStart | all | Generator quick charge, start | Starts a generator charge of 20 minutes, then clears itself. **12000XP:** Starts a 20-minute generator charge and clears itself. It isn't saved. **18kPV:** Stored. No screen shows it. **6000XP:** Starts a 20-minute generator charge and clears itself. It isn't saved. | firmware trace |

<!-- End of the generated part. -->

### HR 179 — FunctionEn2 (bitfield)

The Modbus PDF names only HR 179 bits 0-6 and leaves HR 178's row blank. The names for HR 178 and HR 179
bits 7-15 are ours, from the HMI and LCD labels.

## Behavior

### HR 179 — FunctionEn2 (bitfield)

#### Field layout

- **HR 179:** the low half of a 32-bit word on the 12000XP and 6000XP; the 12000XP serves the high half as HR 226
  ([HR 226](#hr-226--high-half-of-functionen2)).

#### Rules a register map needs

- **HR 179 bits 11 and 13 exclude each other.** The 12000XP and 6000XP refuse a word with both set.
- **HR 179 bit 14 is a disable flag:** a switch labelled "RSD Enable" must invert it.
- **HR 179 bit 2 is write-1-to-clear** on the 12000XP and always reads back 0 once handled.
- **HR 179 bits 7, 9 and 10 have a function only on the 18kPV.** Bit 8 has one only on the 12000XP and 6000XP.

### HR 226 — high half of FunctionEn2

⚠️ **On a GridBOSS, HR 224-322 are the smart-port settings** ([gridboss-smart-ports](gridboss-smart-ports.md)), nothing like the
fields below. Check the device type before you write any of them.

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 179 b0 | ACCTDirection | enum | — | — | no | medium | Modbus 0-1 (0) |
| HR 179 b1 | PVCTDirection | enum | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 179 b2 | AFCIAlarmClr | enum | — | — | yes | very high | Modbus 0-1 (0) |
| HR 179 b3 | BatWakeupEn | enum | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 179 b4 | VoltWattEn | enum | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 179 b5 | TriptimeUnit | enum | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 179 b6 | ActPowerCMDEn | enum | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 179 b7 | GridPeakShavingEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 179 b8 | GenBoostEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b9 | ACChgOperatingMode | enum | — | — | no | low | Modbus 0-1; EG4 Connect 0-1 (0) |
| HR 179 b10 | DischgOperatingMode | enum | — | — | no | low | Modbus 0-1; EG4 Connect 0-1 (0) |
| HR 179 b11 | ACCoupleEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b12 | PVArcEn | bool | — | — | yes | high | HMI 0-1 (0) |
| HR 179 b13 | SmartLoadEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b14 | RSDDisable | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b15 | GridAlwaysOn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 226 b2 | GridCTConnection | bool | — | — | yes | high | HMI 0-1; Modbus 0-1 (0) |
| HR 226 b3 | RunWithoutGrid | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 226 b4 | NPEConnectInner | bool | — | — | yes | high | HMI 0-1; Modbus 0-1 (0) |
| HR 226 b5 | ForceStandby | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b6 | OfflineTimeoutEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b15 | GenQuickChargeStart | bool | — | — | no | medium | HMI 0-1; Modbus 0-1 (0) |

<!-- End of the generated part. -->

### HR 179 — FunctionEn2 (bitfield)

> Firmware: `ceaa-07xx`.

#### Where each register lives

| reg | served from | shown as |
|---|---|---|
| HR 176 | `0x2000cdd8` u32, bits 16-31 | `Max Grid In Power:` Settings › Common p2/2 row 4, 0.1 kW, 1 dp; step 1 (0.1 kW), min 0, max = runtime limit `0x2000d0f0` |
| HR 177 | `0x2000c905` u16 raw (settings `+0xa9`) | `Max. Gen Input Power:` Settings › Charge p3/4, whole W; **step 500 W**, min 0, max = runtime limit `0x2000d0f2` |
| HR 178 | `0x2000c883` (low), `0x2000c884` (high) | `Fan1/Fan2 Slope` + `Max Speed`, Settings › Other (single page) rows 2-3; speed 10-100 % in 5 % steps (drawer `sub_080082a8` passes step 5 / min 10 / max 100 to `sub_08006a38`) |
| HR 179 | `0x2000c87f` u32, bits 0-15 (settings `+0x23`) | checkboxes, [table below](#hr-179-bits-on-the-12000xp) |
| HR 180 | `0x2000c8dc` u16 raw (settings `+0x80`) | nothing: no Settings page reads it |

#### HR 179 bits on the 12000XP

| bit | shown as | evidence |
|---|---|---|
| 0 | `CT Direction Reversed:` Application p3 (Hybrid Setting) row 6, only while `Grid CT Connection` (HR 226 b2) is checked | field-table entry 34, drawer `sub_08008148` (byte `& 1`); rendered both ways |
| 1 | — | Modbus PDF only |
| 2 | `PV Arc Fault Clear: Clear` Application p1, an action button | drawer `sub_080089bc` (`ubfx #2,#1`); **driven**: Enter on `Clear` sets the bit (`0x080089a6`), and `0x0801ad9a` clears it again |
| 3 | — (see [`Battery Wake up`](#names-and-terminology)) | Modbus PDF only |
| 4, 5, 6 | — | Modbus PDF only |
| 7, 9, 10 | — | no HMI drawer reads them |
| 8 | `Generator Boost Enable:` Charge p3 | drawer `sub_08008faa`; **rendered** |
| 11 | `AC Couple Enable:` DisCharge p3 | drawer `sub_0800a1c0`; **rendered** both ways. Runtime: gates IR 77 bit 2 and IR 153 AC-couple power ([ac-couple-smart-load](ac-couple-smart-load.md#ir-153--ac-couple-power)) |
| 12 | `PV Arc:` Application p1 (AFCI enable) | drawer `sub_08008976`; **rendered** |
| 13 | `Smart Load Enable:` DisCharge p2 | drawer `sub_08009f82`; **rendered** |
| 14 | `RSD Enable:` Application p1, **inverted: bit set = RSD disabled** | drawer `sub_08008930` (`>>14 & 1 ^ 1`); editor `sub_08008900` sets the bit when the box is cleared; **rendered both ways** |
| 15 | `Grid Always On:` DisCharge p2 | drawer `sub_0800a014`; **rendered** |

#### Writes and side-effects

- **HR 179 with bits 11 and 13 both set** gets exception 3 (`0x08021658`) and the register keeps its value. Each bit
  alone is accepted.
- **HR 179 bit 12** can't be set over Modbus on `ceaa-07`, only on the HMI, and any accepted HR 179 write clears it. `ceaa-03` to
  `-06` store it as written ([docs/31 Q20](../../../31-factory-quirks.md)).
- **HR 179 shares its RAM word with HR 226:** a write to one should leave the other half alone (untested).

#### Why these ratings

| field | basis |
|---|---|
| HR 179 b0 | **medium:** HMI, rendered both ways + Modbus PDF 0 normal / 1 reversed. The 12000XP manual is silent |
| HR 179 b2 | **very high:** driven HMI action + 12000XP manual p.54 (Fig 14.19), p.67 (§16.2) + Modbus PDF 1 = clear |
| HR 179 b1, b3-b6 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): stored only: they aren't sent to the DSP and no App code reads them ([docs/76](../../../76-raising-confidence.md)) |
| HR 179 b7 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): as bits 1 and 3-6 ([docs/76](../../../76-raising-confidence.md)) |
| HR 179 b9, b10 | **low:** not in the 12000XP trace |
| HR 179 b8, b11-b15 | **high:** HMI render + 12000XP manual (b8 p.69; b11 p.59, p.70; b12 and b14 p.54, p.67; b13 and b15 p.58). The Modbus PDF has no row |

### HR 226 — high half of FunctionEn2

The Modbus ranges were measured in emulation (`tools/hr_write_order.py --model 12k`). They match the HMI editors' bounds, except HR 237. The
defaults are the 07 boot values; HR 246 boots as `0x8D8D` and HR 247 as 141.

#### Where each register lives (HR 226)

| reg | served from | shown as (Settings › tab › page) |
|---|---|---|
| HR 226 | `0x2000c87f` b16-31; bit 15 from `0x2000d192` b0 | checkboxes, [table below](#hr-226-bits-on-the-12000xp) |

#### HR 226 bits on the 12000XP

| bit | shown as |
|---|---|
| 2 | `Grid CT Connection:` Application p3. Checking it reveals the `CT Sample Ratio` and `CT Direction Reversed` rows |
| 4 | `N-PE Connect (Inner):` Application p1 |
| 15 | `Gen Quick Charge Start:` Charge p3 |
| others | no HMI drawer |

- **HR 226 is the high half of the HR 179 word** (FunctionEn2), except bit 15.
- **Bit 15 is a command or state flag, not a stored setting.** It comes from the runtime byte `0x2000d192`, written by the
  quick-charge editor and by `sub_0801887c`.
- **Bit 2 reaches the DSP** as block 0 @`0x1b` bit 2 (DSP `ae04` bit 10; the ARM mirror's group-1 word 1 bit 10, found in the
  emulator by toggling each HR 226 bit on ceaa-07xx). On the xx09 DSP it enables **grid-CT sharing in a parallel system**:
  each unit reports its CT power, the master peak-holds it per phase and broadcasts it, and units without their own reading
  regulate on the shared value ([docs/52](../../../52-parallel-operation.md) §9.2; DSP side static only).
- **HR 226 is in parallel settings-sync group 1** (docs/52 §5.3).

#### Why these ratings (HR 226)

| field | basis |
|---|---|
| HR 226 b2 | **high:** HMI checkbox, rendered when seeded (`0x2000c87f` bit 18) + Lux SNA-US 12K manual p.33 Application (3), which enables the CT function on the grid side. The 12000XP manual is silent: its Application tab has only 3 pages and no Hybrid page, and §16.2 has none either |
| HR 226 b3 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): stored only: it isn't sent to the DSP and no App code reads it ([docs/76](../../../76-raising-confidence.md)) |
| HR 226 b5 | **low:** run on the image: the run request drops while it is set. No document names it ([docs/76](../../../76-raising-confidence.md)) |
| HR 226 b6 | **low:** as HR 229 ([docs/76](../../../76-raising-confidence.md)) |
| HR 226 b4 | **high:** HMI checkbox, rendered when seeded + 12000XP manual p.54, p.67 |
| HR 226 b15 | **medium:** HMI render only (✓ when `0x2000d192 = 1`). The 12000XP manual is silent: its Charge p3 text and Fig 14.24 (p.57) end at Max. Gen Input Power, and §16.3 (p.69) lists only Generator Boost |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 179 b0 | ACCTDirection | enum | — | — | yes | very high | Modbus 0-1 (0) |
| HR 179 b1 | PVCTDirection | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b2 | AFCIAlarmClr | enum | — | — | yes | very high | Modbus 0-1 (0) |
| HR 179 b3 | ExportPVOnly | bool | — | — | no | high | Modbus 0-1; EG4 Connect 0-1 (0) |
| HR 179 b4 | VoltWattEn | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 179 b5 | TriptimeUnit | enum | — | — | no | medium | Modbus 0-1 (0) |
| HR 179 b6 | ActPowerCMDEn | enum | — | — | no | low | Modbus 0-1 (1) |
| HR 179 b7 | GridPeakShavingEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b8 | GenBoostEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b9 | ACChgOperatingMode | enum | — | — | yes | high | Modbus 0-1; EG4 Connect 0-1 (0) |
| HR 179 b10 | DischgOperatingMode | enum | — | — | yes | high | Modbus 0-1; EG4 Connect 0-1 (0) |
| HR 179 b11 | ACCoupleEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b12 | PVArcEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b13 | SmartLoadEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b14 | RSDDisable | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b15 | GridAlwaysOn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 226 b2 | GridCTConnection | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b3 | RunWithoutGrid | bool | — | — | yes | high | LCD 0-1; Modbus 0-1 (0) |
| HR 226 b4 | NPEConnectInner | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b7 | ParaSettingsSync | — | — | — | no | medium | Modbus 0-1 (1) |
| HR 226 b10 | GridBossEnable | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 226 b15 | GenQuickChargeStart | bool | — | — | no | low | Modbus 0-1 (0) |

<!-- End of the generated part. -->

### HR 179 — FunctionEn2 (bitfield)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 176 181 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 176 | u16 `0x20008a12` | — | nothing |
| HR 177 | u16 `0x20008a0e` | `5131` (= reg) | generator page (p50) `Gen rated power(kW)`, u16 4.1 |
| HR 178 | constant 0 | — | not served |
| HR 179 | u16 `0x200089b6` (default `0x0040`) | `5154` (raw word, not displayed) plus the bits below | see below |
| HR 180 | u16 `0x20008a1a` | — | nothing |

**HR 179 bits** (each bit flipped and every VP diffed):

| bit | VP | LCD |
|---|---|---|
| 0 ACCTDirection | `5110` bit 7 | settings page p19 `CT direction reversed` (18kPV manual p.50 figure, Advanced page; text: tick it when both CTs are installed backwards) |
| 2 AFCIAlarmClr | `5110` bit 4 | p19 `PV Arc fault clear` (18kPV manual p.50 figure) |
| 7 (no Modbus PDF row) | `510F` bit 1 | smart-load page (p52) `Grid peak-shaving` (18kPV manual p.49 figure + text) |
| 9 (no Modbus PDF row) | `510E` bit 0 | AC-charge page (p21, p29) `Operating Mode`: `Use SOC %` / `Use Bat V` (two icons on one bit; 18kPV manual p.47 figure + text) |
| 10 (no Modbus PDF row) | `510F` bit 0 | discharge page (p22) `Operating Mode`: `Use SOC %` / `Use Bat V` (18kPV manual p.48 figure + text) |
| 11 ACCoupleEn | `5110` bit 8; `505A` | p19 `AC couple` (18kPV manual p.50 figure; p.29 text); home page (p8) AC-couple icon |
| 12 PVArcEn | `5110` bit 3 | p19 `PV Arc` (18kPV manual p.50 figure) |
| 13 SmartLoadEn | `5110` bit 10 | p19 `Smart load` (18kPV manual p.50 figure) |
| 14 RSDDisable | `5110` bit 9 | p19 `RSD disable` (18kPV manual p.50 figure) |
| 15 GridAlwaysOn | `510F` bit 2 | p52 `On Grid always on` (18kPV manual p.49 figure) |

Bits 1, 3-6 and 8 reach only the raw word VP `5154`, which no LCD field displays. For bits 9 and 10 the left icon
`Use SOC %` is ticked at 0 and the right `Use Bat V` at 1. The LCD writes them back the same way: in the apply
`sub_08038018`, toggling `510E` bit 0 moves only bit 9, and `510F` bit 0 only bit 10. Bit 7 also gates writes to HR 206/232.

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 179 b0, b2 | **very high:** LCD trace + 18kPV manual p.50 (Advanced page) with the same label (b0 also its text) + a Modbus PDF row with the same meaning |
| HR 179 b7, b9-b15 | **high:** LCD trace + 18kPV manual (b7 p.49, p.55; b9 p.47; b10 p.48; b11 p.29, p.49, p.50; b12-b14 p.50; b13 and b15 p.49). No Modbus PDF row |
| HR 179 b8 | **high:** 18kPV manual v2.4.2 p.45, p.51 `Generator Boost` + the Monitor Center's 18kPV pages + firmware trace ([below](generator.md#generator-boost-18kpv)). Not marked traced: no LCD field shows it |
| HR 179 b1, b4-b6 | **low:** stored in `0x200089b6`, on no LCD field |
| HR 179 b3 | **high:** EG4 Connect (18KPV) "Export PV Only" + run on ARM and DSP: the battery takes what the loads need, and the export equals the PV power. Nothing uses it as the Modbus PDF's battery wake-up ([docs/76](../../../76-raising-confidence.md)) |
| HR 179 b4, b5 | **medium:** firmware trace, run, + Modbus PDF. Bit 4 turns the volt-watt curve on; bit 5 makes the trip times ten times longer ([docs/76](../../../76-raising-confidence.md)) |

The page our LCD trace calls p19 carries the checkboxes the manual shows on its Advanced tab.

### HR 226 — high half of FunctionEn2

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 199 256 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV, HR 226)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 226 | `0x200089e2` | bit 3: `5110` bit 12 | bit 3: Advanced (p19) `Run without grid` checkbox (biticon at (555,335), right of the label). Bits 2, 4 and 15 reach no VP |

- **HR 226 bits 2 and 4 have no 18kPV screen.** The Advanced page's `CT direction reversed` and `Meter or CT` are other fields.

#### Why these ratings (18kPV, HR 226)

The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with
the same label counts as manual agreement even when the text skips it.

| field | basis |
|---|---|
| HR 226 b2, b4, b15 | **low:** stored, no LCD field |
| HR 226 b10 | **high:** the LCD's page 56 has `Grid Boss` beside the switch this bit drives + EG4 Connect (18KPV) "GridBOSS Enable" ([docs/76](../../../76-raising-confidence.md)) |
| HR 226 b3 | **high:** LCD checkbox, bit traced + 18kPV manual p.50, whose second Advanced-page figure shows the same checkbox. The text doesn't define it |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 179 b0 | ACCTDirection | enum | — | — | yes | medium | Modbus 0-1 (0) |
| HR 179 b1 | PVCTDirection | enum | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 179 b2 | AFCIAlarmClr | enum | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b3 | BatWakeupEn | enum | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 179 b4 | VoltWattEn | enum | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 179 b5 | TriptimeUnit | enum | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 179 b6 | ActPowerCMDEn | enum | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 179 b7 | GridPeakShavingEn | bool | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 179 b8 | GenBoostEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b9 | ACChgOperatingMode | enum | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 179 b10 | DischgOperatingMode | enum | — | — | no | n/a (unused) | Modbus 0-1 (0) |
| HR 179 b11 | ACCoupleEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b12 | PVArcEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b13 | SmartLoadEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b14 | RSDDisable | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b15 | GridAlwaysOn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 226 b2 | GridCTConnection | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 226 b3 | RunWithoutGrid | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b4 | NPEConnectInner | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 226 b5 | ForceStandby | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b6 | OfflineTimeoutEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b15 | GenQuickChargeStart | bool | — | — | no | low | Modbus 0-1 (0) |

<!-- End of the generated part. -->

### HR 179 — FunctionEn2 (bitfield)

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

#### Where each register lives (6000XP)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 179 b2 | u32 `0x200063cf` low half (all HR 179 bits) | p.55 warning 02 `AFCI High`: the arc fault is cleared on the LCD (this bit is the remote clear per the Modbus PDF) |
| HR 179 b3 | as b2 | p.45 setting 17 `Battery Wakeup` enable/disable (the LCD item doesn't touch this bit) |
| HR 179 b8 | as b2 | p.49 setting 30 `GEN Boost` enable/disable, no default given |
| HR 179 b11 | as b2 | p.51 setting 32 `AC Couple` enable/disable, default disable; also p.24 |
| HR 179 b12 | as b2 | p.48 setting 29 `AFCI Protection` enable/disable, **default enable** (the emulated default 0 = disabled differs) |
| HR 179 b13 | as b2 | p.49 setting 31 `Smart Load` enable/disable, default disable |
| HR 179 b14 | as b2 | p.48 setting 28 `RSD Function` enable/disable, default enable (= bit 0) |
| HR 179 b15 | as b2 | p.49 setting 31 `Grid On` enable/disable, default disable |

The manual is silent on HR 179 bits 0, 1, 4-7, 9 and 10.

**Writes** (`tools/write6k.py`):

- **HR 179** bits can each be set and cleared, but a word with bits 11 and 13 both set is refused.

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 179 b2, b8, b11-b15 | **high:** 6000XP manual (table above) + the Monitor Center chapters of its v1.6.3: `PV Arc Fault Clear` (b2), `Generator Boost` (b8), `AC Couple` (b11), `PV Arc` (b12), `Smart Load` (b13), `On Grid Always On` (b15); `RSD` (b14). Not traced on the LCD. For b2, the Lux SNA-US 6000 manual p.36 setting 29 names the LCD item the EG4 manual omits (`AFCI Protection` › `Clear AFCI Fault`); for b8, its p.36 setting 30 gives default disable (= emulated default 0) and p.15 has the web `Generator Boost` |
| HR 179 b0 | **medium:** LCD setting 23 `CT SET`, fourth view `CT REV`: the bit toggles the icon. No manual names it on this model |
| HR 179 b1, b3-b7, b9, b10 | **n/a (unused):** the word is read for bits 0, 2, 8, 11-15, 18 and 20-22 (and the DSP filler reads the high half), never for these eight. The LCD neither reads nor edits them, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control). [Rule and method](../provenance.md#never-used-fields-owner-decision-2026-12) |

### HR 226 — high half of FunctionEn2

#### Where each register lives (6000XP, HR 226)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 226 | u32 `0x200063cf` high half + byte `0x20006bdf` | bit 4: p.47 setting 26 `Neutral-Ground Bonding`, default enable. Other bits: silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 226 b2 | GridCTConnection | setting 23 `CT SET`, first view `CT-EH`: the bit toggles the enable/disable icon |

**Writes** (`tools/write6k.py`; the accepted ranges are in the table, and HR 229, 237 and 254 were seen to answer anything else with
exception 3, illegal value):

- **HR 226** bits 2, 3, 4 and 15 can each be set and cleared.

#### Why these ratings (6000XP, HR 226)

| field | basis |
|---|---|
| HR 226 b2 | **high:** LCD setting 23 `CT SET`, icon follows the bit + Lux SNA-US 6000 manual p.33 setting 23 `External Grid CT`, disable (default) / enable. The EG4 manual is silent. Pushed to the DSP in block 0 `0x1b`. Was low, as the LCD view had been missed |
| HR 226 b6 | **low:** as on the 12000XP ([docs/76](../../../76-raising-confidence.md)) |
| HR 226 b3, b5, b15 | **low:** served, 6000XP manual silent |
| HR 226 b4 | **high:** 6000XP manual p.47 setting 26 + its Monitor Center chapters: v1.1.7 p.21 (to v1.3.1) names the web setting `N-PE Connect (Inner)`; v1.6.0 on calls it `N-PE Bond`; Lux SNA-US 6000 manual p.35 setting 26 calls it `N-PE Connect Function`.<br>**Default disable:** the [factory restore](../provenance.md#6000xp-factory-restore-defaults) (`All to Default`) rebuilds the word at `0x200063cf` from zero, keeping only HR 226 bits 5-6, so bit 4 is clear on every grid-type selector. That agrees with Lux p.35, so Lux wins over the enable of the 6000XP manual p.47 ([Q32](../../../31-factory-quirks.md)) |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 179 b0 | ACCTDirection | enum | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b1 | PVCTDirection | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b2 | AFCIAlarmClr | enum | — | — | no | high | Modbus 0-1 (1) |
| HR 179 b3 | ExportPVOnly | bool | — | — | no | high | Modbus 0-1; EG4 Connect 0-1 (0) |
| HR 179 b4 | VoltWattEn | enum | — | — | no | medium | Modbus 0-1 (0) |
| HR 179 b5 | TriptimeUnit | enum | — | — | no | medium | Modbus 0-1 (0) |
| HR 179 b6 | ActPowerCMDEn | enum | — | — | no | medium | Modbus 0-1 (1) |
| HR 179 b7 | GridPeakShavingEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b8 | GenBoostEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b9 | ACChgOperatingMode | enum | — | — | no | medium | Modbus 0-1 (0) |
| HR 179 b10 | DischgOperatingMode | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b11 | ACCoupleEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b12 | PVArcEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b13 | SmartLoadEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b14 | RSDDisable | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b15 | GridAlwaysOn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 226 b2 | GridCTConnection | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b3 | RunWithoutGrid | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b4 | NPEConnectInner | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 226 b7 | ParaSettingsSync | — | — | — | no | low | Modbus 0-1 |
| HR 226 b10 | GridBossEnable | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 226 b15 | GenQuickChargeStart | bool | — | — | no | low | Modbus 0-1 (0) |

<!-- End of the generated part. -->

### HR 179 — FunctionEn2 (bitfield)

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 179 | `0x2000d63a` u16 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 176 | **high:** EG4 Connect (XR 60) has "Max AC Input Power" here. Also Modbus PDF + firmware: the ARM sends it raw (black-box) and the DSP multiplies it by 100 W (📖), so 0.1 kW. 65535 is no limit |
| HR 177 | **high:** EG4 Connect (XR 60) has "Max. Generator Input Power" here. Also the manual names a rated generator power. Black-box (`tools/xr60_trace.py scales`): it is sent in the same place as HR 176, instead of it, while the generator is the source, so it has the same 0.1 kW scale |
| HR 178 lo bit 0, HR 178 lo bits 1-7, HR 178 hi bit 0, HR 178 hi bits 1-7 | **n/a (not served):** the register answers a constant and reads no RAM |
| HR 179 b0 | **high:** EG4 Connect (XR 60) has "CT Direction Reversed" here. Also black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): 1 flips the sign of the measured grid power |
| HR 179 b2 | **high:** EG4 Connect (XR 60) has a "Clear Arc Fault" action that sets it, and the Modbus PDF names it. It reaches the DSP, but nothing there was found to read it. The app naming it is enough on a model with no screen ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)) |
| HR 179 b3 | **high:** EG4 Connect (XR 60) "Export PV Only" + run: 5000 W of PV with 0, 1000, 3000 and 5000 W exported takes 5000, 4000, 2000 and 0 W from the battery ([docs/76](../../../76-raising-confidence.md)) |
| HR 179 b1 | **low:** Modbus PDF only. It reaches the DSP, but nothing there was found to read it, and it changes nothing else on the ARM (`tools/xr60_trace.py unused`) |
| HR 179 b6 | **medium:** black-box on the ARM (`tools/xr60_trace.py armonly`): with it clear the ARM sends the DSP 100 % whatever HR 60 says |
| HR 179 b4 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): power falls with grid voltage only while it is set |
| HR 179 b5 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py grid`): multiplies every trip time by 10, so 0 = 10 ms and 1 = 0.1 s per count |
| HR 179 b7 | **high:** EG4 Connect (XR 60) has "Enable Peak Shaving" here. Also black-box on the ARM and DSP together (`tools/xr60_behave.py peak`): turns peak shaving on (HR 206-212, 218, 219, 232). The Modbus PDF does not name this bit; the XR 60 manual lists Peak Limit as a schedule block type, which is what it does |
| HR 179 b8 | **high:** EG4 Connect (XR 60) has "Generator Boost" here. Also black-box on the ARM and DSP together (`tools/xr60_behave.py peak`): with the generator running, it holds generator load under the generator limit (HR 177) by cutting battery charging. The Modbus PDF does not name this bit; the manual describes Gen Boost as the battery helping the generator |
| HR 179 b9 | **medium:** XR 60 manual p.62-63 "Under Charge Based On, select SOC%" + run: charging ends at HR 227 or HR 228 ([docs/76](../../../76-raising-confidence.md)) |
| HR 179 b10 | **low:** the Modbus PDF does not name this bit. The forced-discharge and smart-load routines do use SOC when it is clear and battery voltage when it is set |
| HR 179 b11 | **high:** EG4 Connect (XR 60) has "AC Couple" here. Also the routine that compares SOC with HR 220/221 runs only when it is set (`0x0806a87c`), and the manual names the feature (Existing PV Link) |
| HR 179 b12 | **high:** EG4 Connect (XR 60) has "PV Arc Protection" here. Its use is not traced. The app naming it is enough on a model with no screen ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)) |
| HR 179 b13 | **high:** EG4 Connect (XR 60) has "Smart Load" here. Also black-box (`tools/xr60_trace.py settings`): the smart load works only when it is set. The manual names the feature |
| HR 179 b14 | **high:** EG4 Connect (XR 60) has "RSD Enabled" here. Its use is not traced. The app naming it is enough on a model with no screen ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)) |
| HR 179 b15 | **high:** EG4 Connect (XR 60) has "Grid Always On" here. Also black-box (`tools/xr60_trace.py settings`): it keeps the smart load on whatever the SOC, unless the generator is the source. The manual names it (Smart Load Grid Always On) |
| HR 180 | **low:** accepts writes but always reads 0 |

### HR 226 — high half of FunctionEn2

#### Where each register lives (XR 60, HR 226)

| reg | served from |
|---|---|
| HR 226 | `0x2000d666` u16 |

#### Why these ratings (XR 60, HR 226)

| field | basis |
|---|---|
| HR 226 b3 | **low:** the name comes from our work on other models, and no XR 60 document gives it. While it is on, the ARM drops the grid warnings 16-18 from IR 63 |
| HR 226 b10 | **high:** EG4 Connect (XR 60) has "GridBOSS Enable" here; EG4 Monitor calls it `FUNC_MIDBOX_EN`. It is `0x2000d667` bit 2, which many routines read (📖), but what it switches isn't worked out. The app naming it is enough on a model with no screen ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)) |
| HR 226 b2, HR 226 b4, HR 226 b15 | **low:** the name comes from our work on other models, and no XR 60 document gives it. Served; its use is not traced |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 179 b0 | ACCTDirection | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b1 | PVCTDirection | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b2 | AFCIAlarmClr | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b3 | BatWakeupEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b4 | VoltWattEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b5 | TriptimeUnit | enum | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b6 | ActPowerCMDEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) |
| HR 179 b7 | GridPeakShavingEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b8 | GenBoostEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b9 | ACChgOperatingMode | enum | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b10 | DischgOperatingMode | enum | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b11 | ACCoupleEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b12 | PVArcEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b13 | SmartLoadEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b14 | RSDDisable | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b15 | GridAlwaysOn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |

<!-- End of the generated part. -->

### HR 179 — FunctionEn2 (bitfield)

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **HR 179 bit 9** picks what starts and stops the generator and the AC-couple ports: 0 SOC, 1 battery voltage. **Bit 10** does the same for the smart loads. **Bit 5** makes every grid trip time ten times longer.
- **The other HR 179 bits do nothing.** Bit 2 is cleared at every start.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 177 | **high:** traced to the CAN frame; GridBOSS manual v2.0.8 §10.1 (its Monitor Center chapter) has `Gen Rated Power(kW)` 0-25.5, and the 0.1 kW scale is what makes the byte fit that range |
| HR 179 b9, b10 | **high:** both controllers were run in emulation with each value, and §10.1 has the choice of control by voltage or SOC |
| HR 179 b5 | **high:** the ×10 is in both protection routines, the Modbus PDF names the bit, and the Monitor Center site script for the GridBOSS divides the trip times by 10 with it set and by 100 without |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |
| the rest | **n/a (not served):** the settings serializer never fills this number in |

## Evidence

### HR 179 — FunctionEn2 (bitfield)

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 179 b0 ACCTDirection | Modbus PDF p.25 | `uFunctionEn2.ACCTDirection` | 0 normal, 1 reversed |
|  | 12000XP HMI | `CT Direction Reversed:` Application p3 (only with `Grid CT Connection` on) | checkbox |
|  | 18kPV LCD | `CT direction reversed` settings page p19 | checkbox |
|  | 18kPV manual p.50 | `CT direction reversed` | tick it when both CTs are fitted the wrong way round |
| HR 179 b1 PVCTDirection | Modbus PDF p.25 | `uFunctionEn2.PVCTDirection` | 0 normal, 1 reversed |
|  | others | — | silent (no screen on any model; no manual or Monitor Center entry) |
| HR 179 b2 AFCIAlarmClr | Modbus PDF p.25 | `uFunctionEn2.AFCIAlarmClr` | 0 nothing, 1 clear |
|  | 12000XP HMI | `PV Arc Fault Clear: Clear` Application p1 | action button |
|  | 12000XP manual p.54 (Fig 14.19) | `PV Arc Fault Clear: Clear` | clears a PV arc fault |
|  | 18kPV LCD | `PV Arc fault clear` p19 | checkbox |
|  | 18kPV manual p.50; LCD Menu Map p.12, p.19 | `PV Arc Fault Clear` | clears the PV arc-fault records |
|  | 6000XP manual p.55 | warning 02 `AFCI High` | arc fault is cleared on the LCD |
|  | Lux SNA-US 6000 manual p.36 | setting 29 `AFCI Protection` › `Clear AFCI Fault` | LCD clear item |
|  | Monitor Center Overview p.20, p.29; 12000XP manual §16.2 p.67; 18kPV manual v2.4.2 p.48; 6000XP manual v1.1.7 p.21, v1.6.3 p.28 | `PV Arc Fault Clear` | clears the stored PV arc-fault records |
| HR 179 b3 BatWakeupEn | Modbus PDF p.25 | `uFunctionEn2.BatWakeupEn` | 0 disable, 1 enable |
|  | 6000XP manual p.45 | setting 17 `Battery Wakeup` | enable/disable |
|  | Lux SNA-US 6000 manual p.32 | `Battery Wakeup` | LCD item |
| HR 179 b4 VoltWattEn | Modbus PDF p.25 | `uFunctionEn2.VoltWattEn` | 0 disable, 1 enable |
|  | others | — | silent |
| HR 179 b5 TriptimeUnit | Modbus PDF p.25 | `uFunctionEn2.TriptimeUnit` | 0 disable, 1 enable |
|  | others | — | silent |
| HR 179 b6 ActPowerCMDEn | Modbus PDF p.25 | `uFunctionEn2.ActPowerCMDEn` | 0 disable, 1 enable |
|  | others | — | silent |
| HR 179 b7 GridPeakShavingEn | 18kPV LCD | `Grid peak-shaving` smart-load page (p52) | checkbox |
|  | 18kPV manual p.49, p.55; LCD Menu Map p.11, p.18 | `Grid Peak-Shaving` | turns grid peak-shaving on |
|  | Monitor Center Overview p.25, p.32; 18kPV manual v2.4.2 p.53 | `Grid Peak-Shaving` | limits grid draw during set periods to avoid demand charges |
| HR 179 b8 GenBoostEn | 12000XP HMI | `Generator Boost Enable:` Charge p3 | checkbox |
|  | 6000XP manual p.49 | setting 30 `GEN Boost` | enable/disable |
|  | Lux SNA-US 6000 manual p.15, p.36 | `Generator Boost`; setting 30 `GEN BOOST` | enable/disable, default disable |
|  | Monitor Center Overview p.24, p.38, p.39; 12000XP manual §16.3 p.69; 18kPV manual v2.4.2 p.45, p.51; 6000XP manual v1.6.3 p.25, p.30 | `Generator Boost Enable/Disable` / `Generator Boost` | lets PV and battery add power when the generator alone can't carry the loads |
| HR 179 b9 ACChgOperatingMode | 18kPV LCD | `Operating Mode` `Use SOC %` / `Use Bat V`, AC-charge page (p21, p29) | two-icon choice |
|  | 18kPV manual p.47; LCD Menu Map p.10, p.17 | `Operating Mode`; `Operating Mode (SOC/V)` | choose SOC or battery voltage as the AC-charge threshold |
| HR 179 b10 DischgOperatingMode | 18kPV LCD | `Operating Mode` `Use SOC %` / `Use Bat V`, discharge page (p22) | two-icon choice |
|  | 18kPV manual p.48; LCD Menu Map p.11, p.18 | `Operating Mode`; `Operating Mode (SOC/V)` | choose SOC or battery voltage to control discharge |
| HR 179 b11 ACCoupleEn | 12000XP HMI | `AC Couple Enable:` DisCharge p3 | checkbox |
|  | 12000XP manual p.59 (p.43 text) | `AC Couple Enable: Disable \| Enable` | turn on when an existing grid-tie inverter feeds the smart-load port |
|  | 18kPV LCD | `AC couple` p19; home-page AC-couple icon | checkbox |
|  | 18kPV manual p.29, p.49, p.50; LCD Menu Map p.19 | `AC Couple` | enables AC coupling |
|  | 6000XP manual p.24, p.51 | setting 32 `AC Couple` | enable/disable, default disable |
|  | Monitor Center Overview p.26, p.39; 12000XP manual §16.4 p.70; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.31 | `AC Couple Enable/Disable` / `AC Couple` | must be on when an existing grid-tie system is wired to the GEN terminal |
| HR 179 b12 PVArcEn | 12000XP HMI | `PV Arc:` Application p1 | checkbox |
|  | 12000XP manual p.54 (Fig 14.19) | `PV Arc: Disable \| Enable` | AFCI on/off |
|  | 18kPV LCD | `PV Arc` p19 | checkbox |
|  | 18kPV manual p.50; LCD Menu Map p.12, p.19 | `PV Arc` | PV arc-fault detection |
|  | 6000XP manual p.48 | setting 29 `AFCI Protection` | enable/disable, default enable |
|  | Monitor Center Overview p.20, p.29; 12000XP manual §16.2 p.67; 18kPV manual v2.4.2 p.48; 6000XP manual v1.1.7 p.21, v1.6.3 p.28 | `PV Arc` | detects arc faults on the PV inputs to protect the inverter |
| HR 179 b13 SmartLoadEn | 12000XP HMI | `Smart Load Enable:` DisCharge p2 | checkbox |
|  | 12000XP manual p.58 (p.43 text) | `Smart Load Enable: Disable \| Enable` | smart-load port on/off |
|  | 18kPV LCD | `Smart load` p19 | checkbox |
|  | 18kPV manual p.49, p.50; LCD Menu Map p.19 | `Smart Load` | GEN terminal reused as a smart-load output |
|  | 6000XP manual p.49 | setting 31 `Smart Load` | enable/disable, default disable |
|  | Monitor Center Overview p.26, p.40; 12000XP manual §16.4 p.71; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.26, p.31 | `Smart Load Enable/Disable` / `Smart Load` | GEN terminal becomes a smart-load output driven by the smart-load settings |
| HR 179 b14 RSDDisable | 12000XP HMI | `RSD Enable:` Application p1 (checkbox shows the inverse of the bit) | checkbox |
|  | 12000XP manual p.54 (Fig 14.19) | `RSD Enable: Enable \| Disable` | rapid shutdown on/off |
|  | 18kPV LCD | `RSD disable` p19 | checkbox |
|  | 18kPV manual p.50; LCD Menu Map p.12, p.19 | `RSD Disable` / `RSD Disabler` | turns rapid shutdown off |
|  | 6000XP manual p.48 | setting 28 `RSD Function` | enable/disable, default enable |
|  | Monitor Center Overview p.20, p.29; 12000XP manual §16.2 p.67; 18kPV manual v2.4.2 p.48; 6000XP manual v1.1.7 p.21, v1.6.3 p.28 | `RSD` | rapid-shutdown detection on the PV inputs |
| HR 179 b15 GridAlwaysOn | 12000XP HMI | `Grid Always On:` DisCharge p2 | checkbox |
|  | 12000XP manual p.58 | `Grid Always On: Disable \| Enable` | smart-load port option |
|  | 18kPV LCD | `On Grid always on` smart-load page (p52) | checkbox |
|  | 18kPV manual p.49; LCD Menu Map p.11, p.18 | `On Grid Always On` / `On-Grid Always On` | smart load stays on whenever the grid is up |
|  | 6000XP manual p.49 | setting 31 `Grid On` | enable/disable, default disable |
|  | Monitor Center Overview p.26, p.40; 12000XP manual §16.4 p.71; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.26, p.31 | `On Grid Always On` / `Grid Always On` | smart load is powered whenever grid power is present |

| field | our description vs the Monitor Center |
|---|---|
| HR 179 b2 AFCIAlarmClr | adds: write-1, self-clearing |
| HR 179 b7 GridPeakShavingEn | narrows: the Overview's peak-shaving feature also spans power, SOC/volt and time settings in other registers |
| HR 179 b8 GenBoostEn | agrees; adds: when it goes active on the 18kPV |
| HR 179 b11 ACCoupleEn | adds: the b11/b13 exclusion and the runtime link |
| HR 179 b12 PVArcEn | adds: the 12000XP write restriction |
| HR 179 b13 SmartLoadEn | adds: the b11/b13 exclusion and the runtime link |
| HR 179 b14 RSDDisable | adds: the inverted polarity |
| HR 179 b15 GridAlwaysOn | agrees |

HR 179 b5: only the site's scripts have it, as `FUNC_TRIP_TIME_UNIT`. The Monitor Center is silent on: HR 179 b0 ACCTDirection, HR 179 b1 PVCTDirection, HR 179 b3 BatWakeupEn, HR 179 b4 VoltWattEn, HR 179 b6 ActPowerCMDEn, HR 179 b9 ACChgOperatingMode, HR 179 b10 DischgOperatingMode, HR 180 AFCIArcThreshold.

#### Names and terminology

- Modbus PDF `AFCIAlarmClr` = 12000XP HMI `PV Arc Fault Clear` = 18kPV LCD `PV Arc fault clear`.
- **`Battery Wake up` on the 12000XP isn't HR 179 bit 3.** No Settings page draws that field-table entry in any battery type;
  its drawer reads HR 0's battery-type bits only to grey itself. Rendered by swapping it onto a page, it is a `YES?` button
  that only shows "set ok" and writes nothing.
- **`TriptimeUnit` (HR 179 b5)** is unused on the 6000XP. On the 18kPV ARM the bit is never tested
  ([trace](grid-protection.md#18kpv-trip-time-unit-firmware-trace)); a DSP-side effect isn't ruled out.

#### Trace evidence (12000XP)

- **Modbus end (bit-walks, `sub_0801d48c`):** HR 176 ← `0x2000cdd8` bits 16-31; HR 177 ← `0x2000c905` 1:1; HR 178 ← `0x2000c883` (bits 0-7) | `0x2000c884` (bits 8-15); HR 179 ← `0x2000c87f` bits 0-15; HR 180 ← `0x2000c8dc` 1:1.
- **HMI end (Settings field table `0x200008d0`, drawer at entry `+0xc`):** 16 `Max Grid In Power:` → `sub_08008600` (`0x2000cdd8 >> 16`, fmt 0x0b); 100 `Max. Gen Input Power:` → `sub_08008f44` (`0x2000c905`, fmt 9); 19/20 `Fan1 Max Speed/Slope` → `sub_080082a8`/`sub_080082f4` (`0x2000c883`); 21/22 Fan2 → `sub_0800833a`/`sub_0800853c` (`0x2000c884`); FunctionEn2 bits as in the [bit table](#hr-179-bits-on-the-12000xp).
- **Render checks** (seeded after boot, `tools/hmi_trace.py` Tracer):
  - `0x2000cdd8 = 123<<16` → `Max Grid In Power: 12.3kW`.
  - `0x2000c905 = 2500` (with `0x2000d0f2 = 20000`) → `Max. Gen Input Power: 2500W`.
  - `0x2000c883 = 0x6f`, `0x2000c884 = 0x58` → Fan1 ✓ 55 %, Fan2 ☐ 44 %.
  - All five fans at once (`0x2000c883/84/85/7d/7e = 0x17/0x2c/0x43/0x58/0x6f`, `crawl --menu settings`) → Other: `Fan1 ✓ 11%`, `Fan2 ☐ 22%`, `Fan4 ☐ 44%`, `Fan5 ✓ 55%`; Fan3's `✓ 33%` is on no screen. The item cursor visits the eight fan fields in turn and skips Fan3.
  - Editor (Other, cursor on `Fan1 Max Speed`, Enter, Up/Down, Enter): `0x17` −2 steps → `0x15` (10 %, clamped, slope kept); `0xc6` +2 → `0xc8` (100 %, clamped); `0x16` +2 → `0x2a` (21 %).
  - `0x2000c880 = 0xA9` (HR 179 bits 8, 11, 13, 15) → `Generator Boost Enable: ✓`.
  - `0x2000c880 = 0x10` (bit 12 only) → Application p1 `PV Arc: ✓`, `RSD Enable: ✓`; `0x2000c880 = 0x40` (bit 14 only) → `PV Arc: ☐`, `RSD Enable: ☐` — bit 14 is an inverted (disable) flag.
  - Volt-mode DisCharge run with `0x2000c880 = 0xA0` (bits 13, 15) → `Smart Load Enable: ✓`, `Grid Always On: ✓`, `AC Couple Enable: ☐`.
  - DisCharge p3 (navigated first, then `0x2000c880` set and the page redrawn): `0x08` (bit 11) → `AC Couple Enable: ✓`; `0x00` → `☐`. That matches 12000XP manual p.59 Fig 14.28 (Disable | Enable). Seeding `c880` before navigating landed on the Other tab, a key-path quirk of the harness.
  - **Write validator:** HR 179 with bits 11 and 13 both set is refused with exception 3 (`sub_0801f596` @`0x08021658`, `(v & 0x2800) == 0x2800`), and the register keeps its value. This is the firmware side of 12000XP manual p.43's warning that Smart Load and an AC-coupled input can't share the port. Each bit alone is accepted.
  - **Runtime (dynamic):** bit 11 enables the AC-couple controller (IR 77 b2, IR 153), and bit 13 the Smart Load controller (IR 77 b4, IR 232). Bit 15 (Grid Always On) engages the Smart Load port on-grid (`0x04/0x10/0x11/0x19`). See [the controller test](ac-couple-smart-load.md#smart-load-port-controllers-vs-the-manual-dynamic-test).
- **CT direction:** the Application p3 (Hybrid Setting) layout adds two rows, `CT Sample Ratio:` (HR 110 bits 5-6) and
  `CT Direction Reversed:`, once `Grid CT Connection` (settings word `0x2000c87f` bit 18 = HR 226 b2) is checked. Render
  check: bits 18+0 set → `CT Direction Reversed` checked; bit 18 only → unchecked. None of the 95 static page-draw calls to
  `sub_08010760` passes its id 0x22, so a static search misses it.

### HR 226 — high half of FunctionEn2

#### Labels by source (HR 226)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 226 b2 GridCTConnection | 12000XP HMI | `Grid CT Connection:` checkbox, Application p3 | checking it shows the `CT Sample Ratio` and `CT Direction Reversed` rows |
|  | Lux SNA-US 12K manual p.33 (12000XP) | `Application (3)` | enables the CT function on the grid side; CT ratio 1000:1 default |
|  | others | — | silent (12000XP manual, 18kPV and 6000XP sources, Monitor Center Overview) |
| HR 226 b3 RunWithoutGrid | 18kPV LCD | `Run without grid` checkbox, Advanced (p19) | on/off |
|  | 18kPV manual p.50 figure | same checkbox | figure only; text silent |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Run without Grid` | for a true off-grid system; clears the "No AC Connection" warning |
|  | Monitor Center: 18kPV manual v2.4.2 p.48 (Installer Settings) | `Run Without Grid` | for off-grid use with no AC input |
| HR 226 b4 NPEConnectInner | 12000XP HMI | `N-PE Connect (Inner):` checkbox, Application p1 | on/off |
|  | 12000XP manual p.54 | `N-PE Connect (Inner)` | turns the inverter's internal neutral-ground bond on or off (static, not dynamic) |
|  | 6000XP manual p.47 setting 26 | `Neutral-Ground Bonding Function` | internal N-G bond; standby needed to change; default printed Enable |
|  | Lux SNA-US 12K manual p.32 (12000XP) | `Application (1)` | lists N-PE enable on the first Application page |
|  | Lux SNA-US 6000 manual p.35 (6000XP) | `N-PE Connect Function` | Enable / Disable (default) |
|  | Monitor Center: 12000XP manual §16 p.67; 6000XP manual v1.1.7 p.21, v1.6.3 p.28 | `N-PE Bond` (12000XP p.67, 6000XP v1.6.3); `N-PE Connect (Inner)` (6000XP v1.1.7) | bonds AC neutral to ground inside the inverter |
| HR 226 b15 GenQuickChargeStart | 12000XP HMI | `Gen Quick Charge Start:` checkbox, Charge p3 | on/off, drawn from runtime byte `0x2000d192` |
|  | others | — | silent (12000XP manual incl. Fig 14.24 and §16.3; see the note under the second table) |

| field | our description vs the Monitor Center |
|---|---|
| HR 226 b3 RunWithoutGrid | agrees (v2.4.2 Installer Settings) |
| HR 226 b4 NPEConnectInner | agrees (12000XP §16, 6000XP v1.1.7/v1.6.3); Overview silent |
| HR 226 b15 GenQuickChargeStart | — (silent; see note) |

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

**Not cited as HR 226 b15:** the Overview's Monitor-tab buttons `GEN Quick Start` (runs the generator about 20 minutes) and
`Start Quick Charge` (an hour of AC charging, inverter in bypass) (p.7; also 6000XP manual v1.1.7 p.27, 18kPV manual v2.4.2
p.57). Either could be what `Gen Quick Charge Start` triggers; the trace doesn't show which.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

### HR 179 — FunctionEn2 (bitfield)

- **HR 179 b0 `CT Direction Reversed` render:** no test yet (render check only, gated on HR 226 b2).
- **HR 179 bits 11/13 (and HR 120 bits 4-5, HR 213/214/217, HR 222/223 as controller inputs):** [`tests/test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) `test_ac_couple_controller_and_ir153` / `test_smart_load_controller_and_ir232`. They check the runtime effect of each enable, and that writing b11|b13 together is refused with the register unchanged.
- **HR 179 bit 14, 12000XP:** [`test_dsp_grid_factory_only.py`](../../../../tests/test_dsp_grid_factory_only.py) `test_rsd_*` (the inverter) and
  [`test_bms_packs_factory_only.py`](../../../../tests/test_bms_packs_factory_only.py) `test_not_pressed_or_turned_off_sends_nothing` (no message to the batteries). **Factory images only.**
- **HR 179 bits 11 and 13 with a generator, 12000XP:** [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py)
  `test_generator_starts_with_ac_couple_on` and `test_generator_starts_with_smart_load_on`: with either on, App 0x06 never starts the generator; 0x05 and 0x07 do. **Factory images only.**

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): on the XR 60, HR 179 b2, b12 and b14 went from low to medium and the other bits the app has from medium to high. b3 became a conflict
  there and on the 18kPV. HR 226 b10 is new.

### HR 179 — FunctionEn2 (bitfield)

- 2026-12: HR 179 b8 on the 18kPV went from low to high. It was rated on the missing LCD field alone; the 18kPV manual v2.4.2 and the Overview
  both name it, and the ARM and DSP both use it.
- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 179 b1, b3-b7, b9, b10 on the 6000XP (were low; b3
  medium, from the manual's setting 17) and HR 180 on the 18kPV (was medium) became n/a.
- 2026-12, **corrected:** HR 179 b0 *is* shown on the 12000XP HMI. An earlier version said no 07 screen shows it.
- Earlier versions called the 18kPV's LCD page p19 "Basic"; the manual shows it as the Advanced tab.
- 2026-12: the GridBOSS section was added.

### HR 226 — high half of FunctionEn2

- 18kPV: a note here put the `Run without grid` checkbox (HR 226 b3) on the Basic page. It is on the Advanced page.
