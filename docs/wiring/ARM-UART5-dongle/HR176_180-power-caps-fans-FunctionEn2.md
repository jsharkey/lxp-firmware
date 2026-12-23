# HR 176-180 — grid/generator power caps, fan 1/2 config, FunctionEn2, AFCI threshold

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

> ⚠️ **HR 176's unit changed in a firmware update. Read HR 9 (high byte) before scaling or writing it.**
>
> | model | HR 9 high | HR 176 unit | 24 kW / 8 kW is |
> |---|---|---|---|
> | 12000XP | `0x03`-`0x06` | **1 W** | 24000 / 8000 |
> | 12000XP | `0x07` | **0.1 kW** | 240 / 80 |
> | 6000XP | `0x0D`, `0x10` | **1 W** | — / 8000 |
> | 6000XP | `0x12`, `0x15` | **0.1 kW** | — / 80 |
>
> The register gives no error when the wrong scale is written low: 240 on an older 12000XP is accepted and
> means **240 W**, not 24 kW. Other versions weren't checked. Details: [by firmware version](#hr-176-and-177-by-firmware-version).

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 176 | MaxGridInputPower | Max grid input power | Cap on the power drawn from the grid. How the firmware keeps to it is not traced. **12000XP:** The limit is worked out as it runs. Setting HR 112 to a parallel type also sets this to 9990. **6000XP:** The limit is worked out as it runs. The manual's 9 kW is its spec table's (PDF p.4), not a setting's range. **XR 60:** 65535 is no limit. | HMI trace |
| HR 177 | GenRatePower | Generator input power, limit | The most power to take from the generator. The unit depends on the model. **12000XP:** Before ceaa-07xx a single unit accepts up to 18000 W, its default then. The screen goes in steps of 500 W, a write in 1 W. Setting HR 112 to a parallel type also sets this to 65534. **18kPV:** Warning bit 10 comes on after 60 s at 500 W above it. The manual's range is the most that the generator input takes, 21.6 kW. **6000XP:** The limit is worked out as it runs. **XR 60:** Sent to the DSP in place of HR 176 while the generator is the source. **GridBOSS:** Sent to the inverters. Only the low byte is kept, so 25.5 kW is the most. | HMI trace |
| HR 178 b0 | Fan1Slope | Fan 1 custom limit, enable | Holds fan 1 to its speed limit. While it is off, the limit is 100 %. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |
| HR 178 b1-7 | Fan1MaxSpeed | Fan 1 speed limit | The highest speed of fan 1, while its custom limit is on. **12000XP:** A restart resets a speed under 11 % to 70 %. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |
| HR 178 b8 | Fan2Slope | Fan 2 custom limit, enable | Holds fan 2 to its speed limit. While it is off, the limit is 100 %. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |
| HR 178 b9-15 | Fan2MaxSpeed | Fan 2 speed limit | The highest speed of fan 2, while its custom limit is on. **12000XP:** A restart resets a speed under 11 % to 70 %. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |
| HR 179 b0 | ACCTDirection | Grid CT direction | For a grid CT that is fitted backwards. 0 = normal; 1 = reversed. **12000XP:** The screen shows it only while HR 226 bit 2 (grid CT connection) is on. Refused while HR 0 bits 0-4 are 1. **6000XP:** Refused while HR 0 bits 0-4 are 1. **XR 60:** 1 flips the sign of the measured grid power. | HMI trace |
| HR 179 b1 | PVCTDirection | PV CT direction | For a PV CT that is fitted backwards, by the Modbus PDF. 0 = normal; 1 = reversed. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b2 | AFCIAlarmClr | Clear PV arc fault | Writing 1 clears a latched arc fault. **12000XP:** The firmware sets it back to 0 once the fault is cleared. **18kPV:** Stays 1 until a restart, so write 0 afterwards. **GridBOSS:** Cleared at every start. | HMI trace |
| HR 179 b3 | BatWakeupEn | Battery wake-up | Enables waking the battery, by the Modbus PDF. **12000XP:** The screen's Battery Wake up entry doesn't touch this bit. **6000XP:** Its manual has a setting of that name (17), but that doesn't touch this bit. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b4 | VoltWattEn | Volt-watt, enable | Cuts the output power as the grid voltage rises (HR 181-184). | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b5 | TriptimeUnit | Trip-time unit | Changes the unit of the grid trip times. **18kPV:** The ARM never uses it: trip times stay in 0.01 s. **XR 60:** 1 makes every trip time ten times longer. **GridBOSS:** 1 makes every trip time ten times longer. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b6 | ActPowerCMDEn | Active-power command, enable | Enables the active-power command, by the Modbus PDF. **XR 60:** While it is 0, HR 60 is ignored and the limit is 100 %. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b7 | GridPeakShavingEn | Grid peak shaving, enable | The battery helps to keep the grid import under a set power. The Modbus PDF doesn't name this bit. **18kPV:** Without it, writes to HR 206 and 232 are refused. **XR 60:** Without it, writes to HR 206 and 232 are refused. | HMI trace |
| HR 179 b8 | GenBoostEn | Generator boost, enable | PV and the battery help the generator, so that it stays within HR 177. The Modbus PDF doesn't name this bit. **12000XP:** While it is off, only AC charging is held back, so the loads can go above HR 177. **18kPV:** On no screen. Needs release FAAB-1818 (2024-02) or later. **6000XP:** While it is off, only AC charging is held back, so the loads can go above HR 177. **XR 60:** Holds the generator under HR 177 by cutting battery charging. | HMI trace |
| HR 179 b9 | ACChgOperatingMode | AC charge control by | What starts and stops charging from the grid and from the generator. The Modbus PDF doesn't name this bit. 0 = SOC; 1 = battery voltage. **12000XP:** HR 120 makes this choice. **6000XP:** HR 120 makes this choice. **GridBOSS:** Decides for the generator and for the AC-couple ports. | HMI trace |
| HR 179 b10 | DischgOperatingMode | Discharge control by | What stops the battery's discharge. The Modbus PDF doesn't name this bit. 0 = SOC; 1 = battery voltage. **12000XP:** HR 120 bits 4-5 make this choice. **6000XP:** HR 120 bits 4-5 make this choice. **XR 60:** Used by forced discharge and the smart load. **GridBOSS:** Decides for the smart loads. | HMI trace |
| HR 179 b11 | ACCoupleEn | AC couple, enable | For a grid-tie inverter on the generator or smart-load port. It can't be on together with bit 13. The Modbus PDF doesn't name this bit. **18kPV:** Setting it also sets HR 110 bit 9. **XR 60:** Setting it also sets HR 110 bit 9. | HMI trace |
| HR 179 b12 | PVArcEn | PV arc detection, enable | Enables the detection of arcs in the PV wiring (AFCI). The Modbus PDF doesn't name this bit. **12000XP:** On ceaa-07xx only the screen can set it, and any accepted write to HR 179 turns it off. Older versions take a write. **6000XP:** The manual gives enabled as the default. | HMI trace |
| HR 179 b13 | SmartLoadEn | Smart load, enable | Uses the generator port as a smart-load output. It can't be on together with bit 11. The Modbus PDF doesn't name this bit. | HMI trace |
| HR 179 b14 | RSDDisable | Rapid shutdown, disable | 1 turns rapid shutdown off. A switch that says "enable" must invert it. The Modbus PDF doesn't name this bit. | HMI trace |
| HR 179 b15 | GridAlwaysOn | Smart load always on with the grid | Keeps the smart-load output on whenever the grid is present. The Modbus PDF doesn't name this bit. | HMI trace |
| HR 180 | AFCIArcThreshold | Arc threshold | An arc reading above this latches an arc fault (IR 144). It is in the units of IR 145-148. **12000XP:** A restart resets 0, and anything from 32768, to 150. **XR 60:** Always reads 0. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

The Modbus PDF names only HR 179 bits 0-6 and leaves HR 178's row blank. The names for HR 178 and HR 179
bits 7-15 are ours, from the HMI and LCD labels.

## Behavior

### Field layout

- **HR 178:** low byte = **fan 1**, high byte = **fan 2**. In each byte bit 0 = `Slope` enable and bits 1-7 =
  `Max Speed` in % (`(speed << 1) | slope`). Fans 3-5 use the same byte format in **HR 246/247**
  ([HR224_255](HR224_255-beyond-spec.md)). 12000XP and 6000XP only.
- **HR 179:** the low half of a 32-bit word on the 12000XP and 6000XP; the 12000XP serves the high half as HR 226
  ([HR224_255](HR224_255-beyond-spec.md)).

### Rules a register map needs

- **HR 177's unit depends on the model:** 1 W on the 12000XP and 6000XP, 0.1 kW on the 18kPV, like HR 66/74/82
  and HR 103 ([Q17](../../31-factory-quirks.md)).
- **Only the 18kPV ARM checks generator power against HR 177** ([18kPV](#generator-over-limit-warning-18kpv)). The 12000XP
  and 6000XP ARMs only store it and pass it on ([evidence](#no-generator-over-limit-check-on-the-xps)).
- **On the 12000XP and 6000XP the DSP applies HR 177** ([trace](#what-the-xp-dsps-do-with-hr-177)): it always caps AC charging
  from the generator, and caps the generator's total power only with Generator Boost (HR 179 bit 8) on. The 18kPV's DSP is
  not traced.
- **HR 176 is in 0.1 kW, not the Modbus PDF's W**, on the 12000XP and 6000XP images rated here. No scale is traced on the 18kPV.
- **Older firmware keeps HR 176 in whole W, and allows a higher HR 177 on the 12000XP** ([by version](#hr-176-and-177-by-firmware-version)).
  A register map has to pick the scale by HR 9's high byte: 0.1 kW from `0x07` (12000XP) and `0x12` (6000XP).
- **HR 179 bits 11 and 13 exclude each other.** The 12000XP and 6000XP refuse a word with both set.
- **HR 179 bit 14 is a disable flag:** a switch labelled "RSD Enable" must invert it.
- **HR 179 bit 2 is write-1-to-clear** on the 12000XP and always reads back 0 once handled.
- **HR 179 bits 7, 9 and 10 have a function only on the 18kPV.** Bit 8 has one only on the 12000XP and 6000XP.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 176 | MaxGridInputPower | kW | 0.1 | 1 | yes | high | HMI 0-240; manual 0-240; Modbus 0-240, 0-9990 parallel (240); **before HR 9 high byte 0x07: whole W, Modbus 0-24000 (24000)** |
| HR 177 | GenRatePower | W | 1 | 0 | yes | very high | HMI 0-15000; manual 0-15000; Modbus 0-15000, 0-65534 parallel (15000) |
| HR 178 b0 | Fan1Slope | — | 1 | 0 | yes | high | Modbus 0-1 |
| HR 178 b1-7 | Fan1MaxSpeed | % | 1 | 0 | yes | high | HMI 10-100; manual 10-100; Modbus 10-100 (70) |
| HR 178 b8 | Fan2Slope | — | 1 | 0 | yes | high | Modbus 0-1 |
| HR 178 b9-15 | Fan2MaxSpeed | % | 1 | 0 | yes | high | HMI 10-100; manual 10-100; Modbus 10-100 (70) |
| HR 179 b0 | ACCTDirection | enum | — | — | no | medium | Modbus 0-1 (0) |
| HR 179 b1 | PVCTDirection | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b2 | AFCIAlarmClr | enum | — | — | yes | very high | Modbus 0-1 (0) |
| HR 179 b3 | BatWakeupEn | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b4 | VoltWattEn | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b5 | TriptimeUnit | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b6 | ActPowerCMDEn | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b7 | GridPeakShavingEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b8 | GenBoostEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b9 | ACChgOperatingMode | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b10 | DischgOperatingMode | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b11 | ACCoupleEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b12 | PVArcEn | bool | — | — | yes | high | HMI 0-1 (0) |
| HR 179 b13 | SmartLoadEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b14 | RSDDisable | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b15 | GridAlwaysOn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 180 | AFCIArcThreshold | — | 1 | 0 | no | medium | Modbus 0-65535 (150) |

### Where each register lives

| reg | served from | shown as |
|---|---|---|
| HR 176 | `0x2000cdd8` u32, bits 16-31 | `Max Grid In Power:` Settings › Common p2/2 row 4, 0.1 kW, 1 dp; step 1 (0.1 kW), min 0, max = runtime limit `0x2000d0f0` |
| HR 177 | `0x2000c905` u16 raw (settings `+0xa9`) | `Max. Gen Input Power:` Settings › Charge p3/4, whole W; **step 500 W**, min 0, max = runtime limit `0x2000d0f2` |
| HR 178 | `0x2000c883` (low), `0x2000c884` (high) | `Fan1/Fan2 Slope` + `Max Speed`, Settings › Other (single page) rows 2-3; speed 10-100 % in 5 % steps (drawer `sub_080082a8` passes step 5 / min 10 / max 100 to `sub_08006a38`) |
| HR 179 | `0x2000c87f` u32, bits 0-15 (settings `+0x23`) | checkboxes, [table below](#hr-179-bits-on-the-12000xp) |
| HR 180 | `0x2000c8dc` u16 raw (settings `+0x80`) | nothing: no Settings page reads it |

### HR 179 bits on the 12000XP

| bit | shown as | evidence |
|---|---|---|
| 0 | `CT Direction Reversed:` Application p3 (Hybrid Setting) row 6, only while `Grid CT Connection` (HR 226 b2) is checked | field-table entry 34, drawer `sub_08008148` (byte `& 1`); rendered both ways |
| 1 | — | Modbus PDF only |
| 2 | `PV Arc Fault Clear: Clear` Application p1, an action button | drawer `sub_080089bc` (`ubfx #2,#1`); **driven**: Enter on `Clear` sets the bit (`0x080089a6`), and `0x0801ad9a` clears it again |
| 3 | — (see [`Battery Wake up`](#names-and-terminology)) | Modbus PDF only |
| 4, 5, 6 | — | Modbus PDF only |
| 7, 9, 10 | — | no HMI drawer reads them |
| 8 | `Generator Boost Enable:` Charge p3 | drawer `sub_08008faa`; **rendered** |
| 11 | `AC Couple Enable:` DisCharge p3 | drawer `sub_0800a1c0`; **rendered** both ways. Runtime: gates IR 77 bit 2 and IR 153 AC-couple power ([IR153_235](IR153_235-beyond-spec.md#ir-153--ac-couple-power)) |
| 12 | `PV Arc:` Application p1 (AFCI enable) | drawer `sub_08008976`; **rendered** |
| 13 | `Smart Load Enable:` DisCharge p2 | drawer `sub_08009f82`; **rendered** |
| 14 | `RSD Enable:` Application p1, **inverted: bit set = RSD disabled** | drawer `sub_08008930` (`>>14 & 1 ^ 1`); editor `sub_08008900` sets the bit when the box is cleared; **rendered both ways** |
| 15 | `Grid Always On:` DisCharge p2 | drawer `sub_0800a014`; **rendered** |

### HR 176 and 177 by firmware version

Measured in emulation (2026-12) with func 03/06 on each com image's USART3 slave, standalone (HR 112 = 0). A value over
the maximum is refused and the old one kept.

| com image | HR 9 high | HR 176 default | HR 176 accepted | HR 177 accepted |
|---|---|---|---|---|
| `ceaa-03xx_241104`, `-04xx_241219`, `-05xx_250325`, `-06xx_260117` (Lux) | `0x03`-`0x06` | **24000** | 0-24000 (**W**) | 0-**18000** |
| `ceaa-07xx_260214` | `0x07` | **240** | 0-240 (**0.1 kW**) | 0-**15000** |
| 6000XP `ccaa-xx0Dxx_240809`, `-xx10xx_250322` | `0x0D`, `0x10` | **9000** | 8000 yes, 8001 no (**W**) | not probed |
| 6000XP `ccaa-xx12xx_250806`, `-xx15xx_260519` | `0x12`, `0x15` | **80** | 80 yes, 81 no (**0.1 kW**) | not probed on `0x15` |

- The unit on the old images is inferred from the default and limit (24000 = the manual's 24000 W spec), the Modbus PDF's W,
  and a real 12000XP that serves 24000 and 18000 (owner report, 2026-12, firmware version not recorded). Their HMI has no
  `Max Grid In Power:` field to render it.
- 6000XP `ccaa-xx0Cxx_240204` reads 0 on HR 176; it probably predates the setting.
- With HR 112 = 1 the 03-06 images store HR 176 = 24001 and HR 177 = 65534 too.
- EG4's 12000XP manual lowered the HR 177 limit from 18000 to 15000 W in v1.1.4 (2024-12), before the firmware did.

### Writes and side-effects

- **HR 176/177 limits follow parallel mode** ([docs/52](../../52-parallel-operation.md) §4). The maxima `0x2000d0f0` and
  `0x2000d0f2` are rewritten every cycle by `sub_0801af20`: 240 / 15000 standalone, **9990 / 65534** once HR 112 ≠ 0.
  That matches the 12000XP manual's "0-15,000 W single, 0-65,534 W parallel". Writing HR 112 = 1/3 also *sets*
  HR 176 = 9990 and HR 177 = 65534; writing HR 112 = 0 restores 240 / 15000. Dynamic: standalone HR 176 = 5000 and
  HR 177 = 40000 are refused, and both are stored with HR 112 = 1 (`tools/parallel_probe.py limits`).
- **HR 177's 500 W step is only the HMI's; nothing rounds the value.** All emulated on ceaa-07xx, standalone:
  - Modbus stores any whole watt from 0 to 15000 as written (1, 249, 501, 1234, 5250, 7777, 14999 read back unchanged), and
    1234 and 5250 go to the DSP unchanged. A value over the maximum is refused and the old one kept (5250, then 15001 or
    40000: still 5250), not clamped.
  - The HMI editor (`sub_08006a38`, step argument 500 from `sub_08008f44`) opens at the exact stored value and adds or
    subtracts 500, clamped to 0 and the maximum: 5250 → 5750 → 6250; 1234 → 734 → 234 → 0; 14800 → 15000. It stores only on
    Enter, and Enter with no change keeps 5250. An off-step value returns to multiples of 500 only after reaching either end.
  - The sanitizer (`0x08013bc2`) replaces only a value over the maximum, with the maximum (static).
- **DSP push:** HR 177 goes out in config **block 3 @0x19** (BE16; fresh-boot diff of 10000 vs 12000). HR 176 goes to no
  block, and no push of the fan bytes was found.
- **HR 178** (probed over the dongle write path, fresh boot per value) is accepted only if **both** bytes have
  `Max Speed` in **10-100**; the slope bit is free. Otherwise exception 3 and neither byte is stored (`0x8d12`,
  `0x138d`, `0xcbca`, `0x0100`, `0xffff` rejected; `0x1514`, `0xc9c8`, `0x8d14`, `0x8dc9` stored byte for byte). HR 246/247
  follow the same rule ([HR224_255](HR224_255-beyond-spec.md#writes-and-side-effects)).
- **A 10 % fan speed wouldn't survive a reboot.** The boot sanitizer `sub_08013808` resets a stored speed **< 11 or
  > 100** to 70 % and keeps the slope bit (static; not exercised on a persisted value).
- **HR 179 with bits 11 and 13 both set** gets exception 3 (`0x08021658`) and the register keeps its value. Each bit
  alone is accepted.
- **HR 179 bit 12** can't be set over Modbus on `ceaa-07`, only on the HMI, and any accepted HR 179 write clears it. `ceaa-03` to
  `-06` store it as written ([docs/31 Q20](../../31-factory-quirks.md)).
- **HR 179 shares its RAM word with HR 226:** a write to one should leave the other half alone (untested).
- **HR 180** takes 0-65535 with no check (write case `0x08021696`; 0, 1, 149-151, 32767, 32768 and 65535 all read back). At
  boot the sanitizer `0x08013e9a` resets a value `< 1` as s16 (0 or ≥ 32768) to 150. Until then the compare is signed, so 0
  latches any arc ≥ 1 and a value ≥ 32768 latches every channel, even at arc 0 ([docs/31 Q20](../../31-factory-quirks.md)).
- **Not characterised:** HR 176, 177, 179 and 180 have no boundary vectors in `wrsem_expected.py` and no `SETTINGS_MAP` slot.

### What the fan bytes do

Static read. The fan task `sub_080172d0` (called from the main loop `sub_0801b3dc`) reads the Fan1, Fan2, Fan4 and Fan5
bytes, never Fan3. Per fan it clamps `Max Speed` to 10-100 %. If `Slope` is **clear** the cap is 100 %; if **set** the
cap is the configured `Max Speed`. So `Slope` effectively enables the custom cap. The computed duty targets
(`0x2000db80/81`, `0x2000db85-88`) are limited to that cap with a 10 % floor, and `sub_08017d24` ramps four channels into
TIM1 CCR1-4 (`sub_0803357c`…`sub_080335d0`, compare < 4801), the four fan PWM pins PE9/PE11/PE13/PE14
([docs/16](../../16-arm-io-map.md)). Which fan feeds which TIM1 channel is not traced.

### Why these ratings

| field | basis |
|---|---|
| HR 176 | **high:** HMI, render-proven in 0.1 kW + Monitor Center Overview p.21, p.28 `Max. AC Input Power(kW)`. The 12000XP manual doesn't describe the setting: its Common Tab 2 figure (p.53, Fig 14.18) is an older layout with only Set Time and Buzzer Enable. Its spec table gives max. AC input power 24000 W (p.4), which matches the 24.0 kW boot value |
| HR 177 | **very high:** HMI in whole W + 12000XP manual p.57 (Fig 14.24), p.69 (§16.3) + Modbus PDF. The boot value 15000 is the manual's default |
| HR 178 | **high:** seeded HMI render + 12000XP manual p.59 Fig 14.27, p.71. Very high isn't reachable, because the Modbus PDF row is blank |
| HR 179 b0 | **medium:** HMI, rendered both ways + Modbus PDF 0 normal / 1 reversed. The 12000XP manual is silent |
| HR 179 b2 | **very high:** driven HMI action + 12000XP manual p.54 (Fig 14.19), p.67 (§16.2) + Modbus PDF 1 = clear |
| HR 179 b1, b3-b6 | **low:** Modbus PDF only |
| HR 179 b7, b9, b10 | **low:** not in the 12000XP trace |
| HR 179 b8, b11-b15 | **high:** HMI render + 12000XP manual (b8 p.69; b11 p.59, p.70; b12 and b14 p.54, p.67; b13 and b15 p.58). The Modbus PDF has no row |
| HR 180 | **medium:** `sub_0803d90c` latches IR 144 bit *n* when `(s16)` arc CH *n+1* `>` `(s16)` HR 180, and black-box 151 latches while 150 doesn't ([IR140_152-AFCI](IR140_152-AFCI.md)); the Modbus PDF names it. No HMI field, and the manual's PV Arc settings (p.54) have no threshold. **Unit low:** raw, in the AFCI board's arc units, as IR 145-148. Default medium (init `0x08013358`) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 176 181 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 176 | MaxGridInputPower | kW | — | — | no | high name, medium unit | Modbus 0-65535 (65535) |
| HR 177 | GenRatePower | kW | 0.1 | 1 | yes | very high | manual 0-216; Modbus 0-65535 (120) |
| HR 178 b0 | Fan1Slope | — | — | — | no | n/a (not served) | — |
| HR 178 b1-7 | Fan1MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 178 b8 | Fan2Slope | — | — | — | no | n/a (not served) | — |
| HR 178 b9-15 | Fan2MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 179 b0 | ACCTDirection | enum | — | — | yes | very high | Modbus 0-1 (0) |
| HR 179 b1 | PVCTDirection | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b2 | AFCIAlarmClr | enum | — | — | yes | very high | Modbus 0-1 (0) |
| HR 179 b3 | BatWakeupEn | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b4 | VoltWattEn | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b5 | TriptimeUnit | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b6 | ActPowerCMDEn | enum | — | — | no | low | Modbus 0-1 (1) |
| HR 179 b7 | GridPeakShavingEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b8 | GenBoostEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 179 b9 | ACChgOperatingMode | enum | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b10 | DischgOperatingMode | enum | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b11 | ACCoupleEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b12 | PVArcEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b13 | SmartLoadEn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b14 | RSDDisable | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 179 b15 | GridAlwaysOn | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 180 | AFCIArcThreshold | — | 1 | 0 | no | n/a (unused) | Modbus 0-65535 (100) |

**HR 178 and the fan bytes aren't served.** They read 0 and writes are refused, so the 18kPV has no dongle fan settings.

### Where each register lives (18kPV)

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

### Generator over-limit warning (18kPV)

The 20 ms control task `sub_08014194` runs `sub_08012fec`, which compares a measured power with HR 177. It is the generator's
power, not the load's.

- **Which power:** with a generator as the AC input (`0x20009b25` = 1, IR 77 bit 0), the GEN-port power u32 `0x20009858`
  (IR 123's RAM). With Micro-grid on (HR 110 bit 2, a generator wired to the grid terminals) and bit 2 of `0x200098d5`
  clear, the grid-port power `0x20009878` (IR 27's RAM). Otherwise it never trips.
- **Limit:** `HR 177 × 1000 + 5000` in 0.1 W (@`0x08013004`), i.e. HR 177 + 500 W.
- **Trip:** 3001 checks in a row over the limit (about 60 s) set bit 2 of `0x20009619`, which is **warning bit 10** (IR 62),
  `AC over load` on the LCD ([IR 60-63](IR060_063-FaultCode_WarningCode.md#18kpv)). The next check at or under the limit
  clears it, and any dip restarts the 60 s. Emulated at HR 177 = 120: 12500 W never trips; 12501 W trips on call 3001
  (`tools/genlimit18k.py --time`).
- **What the ARM does with the warning:** it serves, shows and logs it, and copies warning bits 8-11 into the low nibble of
  byte `0x25` of the DSP config frame (@`0x080244d6`). A static search of the warning word's readers found no ARM code that
  opens a relay, drops the load or cuts power because of bit 10.
- **The limit goes to the DSP as well**, warning or not: config block 3 bytes `0x1c`-`0x1d` (BE16) carry HR 177 when the AC
  input is a generator or Micro-grid is on, and **HR 176 otherwise** (@`0x08023940`; emulated by changing each register in
  each state). The shared slot suggests HR 176 is in 0.1 kW here too; that is a lead, not a rating.
- **Open:** what the DSP does with the limit or the nibble. The 18kPV manual v2.4.2 (PDF p.49) says battery charging is
  limited by the load and the generator limit; that is not traced.
- **Other App builds:** the same `× 1000 + 5000` instructions are in 1Exx (V3, V4), 20xx (V0B, V0C) and 21xx (both). They are
  not in 10xx or 11xx, where HR 177 was not traced.

**HR 177 writes:** any word is accepted, stored and read back (`trace18k.py hr 177 178 --writes --defaults`, plus every value
0-399), so the firmware gives no useful maximum. The 18kPV manual v2.4.2 bounds the generator input instead: generator
capacity 6-21.6 kW (PDF p.26), up to 90 A (PDF p.28).

<a id="generator-boost-18kpv"></a>

### PV arc-fault clear stays set (18kPV)

**HR 179 bit 2 doesn't clear itself while the 18kPV runs**, unlike the 12000XP. On `FAAB-1Bxx`, the only code that touches the bit
(`0x200089b6`, bit 2), besides the Modbus writer and serializer, is:

- the boot settings loader `sub_08017d54` (`0x08017f1c`), which clears a stored 1;
- the factory-default loader `sub_08016590`, which clears it;
- the LCD handler `sub_08038018` (`0x0803939e`), which copies the checkbox into it.

So a Modbus write of 1 reads back 1 until a restart, a factory reset, the LCD, or a write of 0. The bit reaches the DSP inside FunctionEn2
(block 7 bytes `0x11`-`0x12`), but in `FAAB-xx1C_Para075_20240619` no code tests it, so what acts on it isn't traced. It could be the safety
processor. Whether a bit left at 1 holds off a later arc fault is therefore unknown: write 0 after the clear.

### Generator boost (18kPV)

- **ARM:** `sub_08010780` tests the bit (@`0x0801094a`, byte `0x200089b7` bit 0). Boost goes active (`0x200098dc` bit 4) when the
  bit is set **and** either the AC input is a generator (`0x20009b25` = 1, IR 77 bit 0) or Micro-grid is on (HR 110 bit 2) with
  bit 2 of `0x200098d5` clear. Emulated over boost × generator × Micro-grid × AC couple: active only in those cases.
- **While active,** the two AC-charge evaluators (`sub_0800f908`, `sub_0800fe50`) drop their own charge requests, so ordinary AC
  charging stands aside. The AC-couple path at `0x08010a0c` also runs only with boost off (static).
- **DSP:** the raw bit rides config block 7 byte `0x11` (`tools/dsppush18k.py 179:0x100`). The *active* flag rides block 4 byte
  `0x1a` bit 4, which the DSP (`FAAB-xx1C_Para075`) unpacks into `0x11543` bit 13 (@`0x96afb`) and tests in 18 places. What
  the DSP then does with the power isn't traced on this model.
- **Release:** the vendor's release notes introduce Gen Boost in FAAB-1818 (2024-02-26). The image rated here is later.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 176 | **name high:** Monitor Center Overview p.21, p.28 `Max. AC Input Power(kW)`. **Unit medium:** kW per the Overview, but the firmware accepts any word and no scale is traced. No LCD VP reads `0x20008a12` (every shadow filler checked), and the 18kPV manual has no grid-input-power cap (searched: max grid, grid input, import) |
| HR 177 | **very high:** the register equals VP `5131` (same-RAM seed), and the LCD formats it with one decimal next to `Gen rated power(kW)`. The 18kPV manual p.49 figure has the same label, and its text calls it the generator peak-shaving power. The Modbus PDF agrees on the meaning; its W is noted, not a conflict. The unit also holds without the LCD, which got other power units wrong ([Q16](../../31-factory-quirks.md)): the over-limit check compares HR 177 × 1000 with IR 123's RAM, which is 0.1 W (served ÷ 10 as whole watts, settled by a [panel photo](provenance.md#18kpv-ac-couple-screenshot)), so one count is 100 W (`tools/genlimit18k.py`) |
| HR 179 b0, b2 | **very high:** LCD trace + 18kPV manual p.50 (Advanced page) with the same label (b0 also its text) + a Modbus PDF row with the same meaning |
| HR 179 b7, b9-b15 | **high:** LCD trace + 18kPV manual (b7 p.49, p.55; b9 p.47; b10 p.48; b11 p.29, p.49, p.50; b12-b14 p.50; b13 and b15 p.49). No Modbus PDF row |
| HR 179 b8 | **high:** 18kPV manual v2.4.2 p.45, p.51 `Generator Boost` + Monitor Center Overview p.24, p.38, p.39 + firmware trace ([below](#generator-boost-18kpv)). Not marked traced: no LCD field shows it |
| HR 179 b1, b3-b6 | **low:** stored in `0x200089b6`, on no LCD field |
| HR 180 | **n/a (unused):** the only ARM code touching `0x20008a1a` is the sanitizer, which stores the default 100, plus the Modbus writer and serializer. Two different values move no byte of any ARM → DSP config block 0-7 (`tools/dsppush18k.py`, HR 21 b1 control). No LCD field; the manual has no arc threshold (searched: arc, AFCI, threshold). Rule: [never used](provenance.md#never-used-fields-owner-decision-2026-12) |

The page our LCD trace calls p19 carries the checkboxes the manual shows on its Advanced tab.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 176 | MaxGridInputPower | kW | 0.1 | 1 | yes | high | manual 0-90; Modbus 0-80 (80); **before HR 9 high byte 0x12: whole W, Modbus 0-8000 (9000)** |
| HR 177 | GenRatePower | W | 1 | 0 | yes | very high | manual 0-7369; Modbus 0-7370 (7370) |
| HR 178 b0 | Fan1Slope | — | 1 | 0 | no | medium | Modbus 0-1 (0) |
| HR 178 b1-7 | Fan1MaxSpeed | % | 1 | 0 | yes | very high | manual 20-100; Modbus 20-100 (70) |
| HR 178 b8 | Fan2Slope | — | 1 | 0 | no | medium | Modbus 0-1 (0) |
| HR 178 b9-15 | Fan2MaxSpeed | % | 1 | 0 | yes | very high | manual 20-100; Modbus 20-100 (70) |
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
| HR 180 | AFCIArcThreshold | — | 1 | 0 | no | low | Modbus 0-65535 (150) |

### Where each register lives (6000XP)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 176 | u32 `0x20006928` high half | silent (setting 35 isn't in its list) |
| HR 177 | u16 `0x20006455` raw | p.45 setting 18 `Max Generator Input Power` 0-7369 W, default 7369 (the emulated default is one more) |
| HR 178 | bytes `0x200063cd` (low), `0x200063ce` (high) | p.47 setting 24 `Fan Speed Setting`: Fan1/2 slope enable/disable, default disable; speed 20-100 %, default 70 % (both match the emulated `0x8C8C`) |
| HR 179 b2 | u32 `0x200063cf` low half (all HR 179 bits) | p.55 warning 02 `AFCI High`: the arc fault is cleared on the LCD (this bit is the remote clear per the Modbus PDF) |
| HR 179 b3 | as b2 | p.45 setting 17 `Battery Wakeup` enable/disable (the LCD item doesn't touch this bit) |
| HR 179 b8 | as b2 | p.49 setting 30 `GEN Boost` enable/disable, no default given |
| HR 179 b11 | as b2 | p.51 setting 32 `AC Couple` enable/disable, default disable; also p.24 |
| HR 179 b12 | as b2 | p.48 setting 29 `AFCI Protection` enable/disable, **default enable** (the emulated default 0 = disabled differs) |
| HR 179 b13 | as b2 | p.49 setting 31 `Smart Load` enable/disable, default disable |
| HR 179 b14 | as b2 | p.48 setting 28 `RSD Function` enable/disable, default enable (= bit 0) |
| HR 179 b15 | as b2 | p.49 setting 31 `Grid On` enable/disable, default disable |
| HR 180 | u16 `0x2000642c` raw | silent |

The manual is silent on HR 179 bits 0, 1, 4-7, 9 and 10.

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 177 | GenRatePower | setting 18 (`GEN nnnn`: seeding u16 `0x20006455` with 456/5678/271 shows 456/5678/271 W (= register × 1)) |
| HR 176 | MaxGridInputPower | setting 35 `P-grd`, area 5 (grid): seeding the low byte of u32 `0x20006928`'s high half (`0x2000692a`) with 37/86 shows 3.70/8.60, i.e. the register in 0.1 kW (code default 80 = 8.00); the Modbus PDF's unit is W, which the LCD contradicts as the 12000XP HMI does |
| HR 178 lo bits 1-7 | Fan1MaxSpeed | setting 24, `FAN1 nnn` view: seeding `0x200063cd` (this register byte, getter-checked) shows bits 1-7 (142 → `071`, 86 → `043`, 12 → `006`) |
| HR 178 hi bits 1-7 | Fan2MaxSpeed | setting 24, `FAN2 nnn` view: seeding `0x200063ce` (this register byte, getter-checked) shows bits 1-7 (142 → `071`, 86 → `043`, 12 → `006`) |

**Writes** (`tools/write6k.py`):

- **HR 176** accepts 0-80 (8.0 kW): the limit is RAM `0x20006b42`, which boot fills with 80.
- **HR 177** accepts 0-7370 W: the limit is RAM `0x20006b44`, which boot fills with 7370. The older manual's web setting
  `Max. Generator Input Power(W)` (v1.6.3 p.30, also v1.1.7-v1.6.0) gives 0-7,370 W for one inverter, exactly that limit,
  and 0-65,534 W in parallel. It is pushed to the DSP in config block 3 @`0x19` (BE16; `tools/dsppush6k.py 177=5000,6000`).
- **HR 178** accepts 20-100 % per fan, the manual's range (the byte 40-201 with the slope bit free).
- **HR 179** bits can each be set and cleared, but a word with bits 11 and 13 both set is refused.
- **HR 180** accepts any word.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 176 | **high:** LCD trace (setting 35 `P-grd`) + Monitor Center Overview p.21, p.28 `Max. AC Input Power(kW)`, in kW as the LCD shows. The Modbus PDF's W is contradicted by the LCD, as by the 12000XP HMI |
| HR 177 | **very high:** LCD trace (setting 18) + 6000XP manual p.45 + Modbus PDF |
| HR 178 slope bits | **medium:** 6000XP manual p.47 only; not traced on the LCD |
| HR 178 speeds | **very high:** LCD trace (setting 24) + 6000XP manual p.47 + Modbus PDF |
| HR 179 b2, b8, b11-b15 | **high:** 6000XP manual (table above) + Monitor Center Overview (b2, b12, b14 p.20, p.29; b8 p.24, p.39; b11 p.26, p.39; b13, b15 p.26, p.40). Not traced on the LCD. For b2, the Lux SNA-US 6000 manual p.36 setting 29 names the LCD item the EG4 manual omits (`AFCI Protection` › `Clear AFCI Fault`); for b8, its p.36 setting 30 gives default disable (= emulated default 0) and p.15 has the web `Generator Boost` |
| HR 179 b0 | **medium:** LCD setting 23 `CT SET`, fourth view `CT REV`: the bit toggles the icon. No manual names it on this model |
| HR 179 b1, b3-b7, b9, b10 | **n/a (unused):** the word is read for bits 0, 2, 8, 11-15, 18 and 20-22 (and the DSP filler reads the high half), never for these eight. The LCD neither reads nor edits them, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control). [Rule and method](provenance.md#never-used-fields-owner-decision-2026-12) |
| HR 180 | **low:** Modbus PDF only, but it has a real consumer, the AFCI check `sub_080255f8` |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 176 | MaxGridInputPower | kW | 0.1 | 1 | no | medium | Modbus 0-65535 (65535) |
| HR 177 | GenRatePower | kW | 0.1 | 1 | no | medium | Modbus 0-65535 (120) |
| HR 178 b0 | Fan1Slope | — | — | — | no | n/a (not served) | — |
| HR 178 b1-7 | Fan1MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 178 b8 | Fan2Slope | — | — | — | no | n/a (not served) | — |
| HR 178 b9-15 | Fan2MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 179 b0 | ACCTDirection | enum | — | — | no | medium | Modbus 0-1 (0) |
| HR 179 b1 | PVCTDirection | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b2 | AFCIAlarmClr | enum | — | — | no | low | Modbus 0-1 (1) |
| HR 179 b3 | BatWakeupEn | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b4 | VoltWattEn | enum | — | — | no | medium | Modbus 0-1 (0) |
| HR 179 b5 | TriptimeUnit | enum | — | — | no | medium | Modbus 0-1 (0) |
| HR 179 b6 | ActPowerCMDEn | enum | — | — | no | medium | Modbus 0-1 (1) |
| HR 179 b7 | GridPeakShavingEn | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 179 b8 | GenBoostEn | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 179 b9 | ACChgOperatingMode | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b10 | DischgOperatingMode | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b11 | ACCoupleEn | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 179 b12 | PVArcEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b13 | SmartLoadEn | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 179 b14 | RSDDisable | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 179 b15 | GridAlwaysOn | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 180 | AFCIArcThreshold | — | — | — | no | low | any value; not stored (0) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 176 | `0x2000d696` u16 |
| HR 177 | `0x2000d692` u16 |
| HR 178 | constant 0 |
| HR 179 | `0x2000d63a` u16 |
| HR 180 | `0x200000be`, masked to 0 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 176 | **medium:** Modbus PDF + firmware: the ARM sends it raw (black-box) and the DSP multiplies it by 100 W (📖), so 0.1 kW. 65535 is no limit |
| HR 177 | **medium:** the manual names a rated generator power. Black-box (`tools/xr60_trace.py scales`): it is sent in the same place as HR 176, instead of it, while the generator is the source, so it has the same 0.1 kW scale |
| HR 178 lo bit 0, HR 178 lo bits 1-7, HR 178 hi bit 0, HR 178 hi bits 1-7 | **n/a (not served):** the register answers a constant and reads no RAM |
| HR 179 b0 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): 1 flips the sign of the measured grid power |
| HR 179 b1, HR 179 b2, HR 179 b3 | **low:** Modbus PDF only. They reach the DSP, but nothing there was found to read them, and they change nothing else on the ARM (`tools/xr60_trace.py unused`) |
| HR 179 b6 | **medium:** black-box on the ARM (`tools/xr60_trace.py armonly`): with it clear the ARM sends the DSP 100 % whatever HR 60 says |
| HR 179 b4 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): power falls with grid voltage only while it is set |
| HR 179 b5 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py grid`): multiplies every trip time by 10, so 0 = 10 ms and 1 = 0.1 s per count |
| HR 179 b7 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py peak`): turns peak shaving on (HR 206-212, 218, 219, 232). The Modbus PDF does not name this bit; the XR 60 manual lists Peak Limit as a schedule block type, which is what it does |
| HR 179 b8 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py peak`): with the generator running, it holds generator load under the generator limit (HR 177) by cutting battery charging. The Modbus PDF does not name this bit; the manual describes Gen Boost as the battery helping the generator |
| HR 179 b9 | **low:** the Modbus PDF does not name this bit. The charge routines `0x08069100` and `0x08069714` do use SOC when it is clear and battery voltage when it is set |
| HR 179 b10 | **low:** the Modbus PDF does not name this bit. The forced-discharge and smart-load routines do use SOC when it is clear and battery voltage when it is set |
| HR 179 b11 | **medium:** the routine that compares SOC with HR 220/221 runs only when it is set (`0x0806a87c`), and the manual names the feature (Existing PV Link) |
| HR 179 b12 | **low:** the Modbus PDF does not name this bit; the name comes from other models and its use is not traced |
| HR 179 b13 | **medium:** black-box (`tools/xr60_trace.py settings`): the smart load works only when it is set. The manual names the feature |
| HR 179 b14 | **low:** the Modbus PDF does not name this bit; the name comes from other models and its use is not traced |
| HR 179 b15 | **medium:** black-box (`tools/xr60_trace.py settings`): it keeps the smart load on whatever the SOC, unless the generator is the source. The manual names it (Smart Load Grid Always On) |
| HR 180 | **low:** accepts writes but always reads 0 |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 176 | MaxGridInputPower | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 177 | GenRatePower | kW | 0.1 | 1 | no | high | manual 0-255; Modbus 0-255 |
| HR 178 b0 | Fan1Slope | — | — | — | no | n/a (not served) | — |
| HR 178 b1-7 | Fan1MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 178 b8 | Fan2Slope | — | — | — | no | n/a (not served) | — |
| HR 178 b9-15 | Fan2MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 179 b0 | ACCTDirection | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b1 | PVCTDirection | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b2 | AFCIAlarmClr | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b3 | BatWakeupEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b4 | VoltWattEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 179 b5 | TriptimeUnit | enum | — | — | no | medium | Modbus 0-1 (0) |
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
| HR 180 | AFCIArcThreshold | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |

- **HR 177** is the generator's rated power. `0x0802FE2C` sends it, with HR 198, to the inverters over CAN. Only the low byte exists here, so 25.5 kW is the most it can hold.
- **HR 179 bit 9** picks what starts and stops the generator and the AC-couple ports: 0 SOC, 1 battery voltage. **Bit 10** does the same for the smart loads. **Bit 5** makes every grid trip time ten times longer.
- **The other HR 179 bits do nothing.** Bit 2 is cleared at every start.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 177 | **high:** traced to the CAN frame; GridBOSS manual v2.0.8 §10.1 (its Monitor Center chapter) has `Gen Rated Power(kW)` 0-25.5, and the 0.1 kW scale is what makes the byte fit that range |
| HR 179 b9, b10 | **high:** both controllers were run in emulation with each value, and §10.1 has the choice of control by voltage or SOC |
| HR 179 b5 | **medium:** the ×10 is in both protection routines, and the Modbus PDF names the bit |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |
| the rest | **n/a (not served):** the settings serializer never fills this number in |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 176 MaxGridInputPower | Modbus PDF p.25 | `MaxGridInputPower` | maximum grid input power, W, no range |
|  | 12000XP HMI | `Max Grid In Power:` Settings › Common p2/2 row 4 | editable, 0.1 kW |
|  | 12000XP manual p.4 (spec table) | `MAX. AC INPUT POWER` | 24000 W spec value; doesn't name a setting |
|  | 6000XP LCD | setting 35 `P-grd` (area 5) | 0.1 kW |
|  | Monitor Center Overview p.21, p.28; 18kPV manual v2.4.2 p.48 | `Max. AC Input Power(kW)` | the inverter trims its charge power from the measured load so the AC input stays under this limit |
| HR 177 GenRatePower | Modbus PDF p.25 | `GenRatePower` | generator rated power, W |
|  | 12000XP HMI | `Max. Gen Input Power:` Settings › Charge p3/4 | editable, whole watts, 500 W steps |
|  | 12000XP manual p.57 (Fig 14.24) | `Max. Gen Input Power` | caps generator draw (to 90 % of its rating); 15000 W in the figure |
|  | 18kPV LCD | `Gen rated power(kW)` generator page (p50) | editable, 0.1 kW |
|  | 18kPV manual p.49; LCD Menu Map p.10, p.17 | `Gen Rated Power(kW)` | generator's rated output in kW; the text calls it the generator peak-shaving power |
|  | 6000XP LCD | setting 18 `GEN nnnn` | whole watts |
|  | 6000XP manual p.45 | setting 18 `Max Generator Input Power` | 0-7369 W, default 7369 |
|  | Monitor Center: 12000XP manual §16.3 p.69; 6000XP manual v1.1.7 p.20, p.23, v1.6.3 p.25, p.30 | `Max. Generator Input Power(W)` | caps the power taken from the generator (90 % of its capacity); 0-15,000 W (12000XP) or 0-7,370 W (6000XP) single, 0-65,534 W parallel |
|  | Monitor Center Overview p.24, p.38, p.39; 18kPV manual v2.4.2 p.45, p.51 | `Gen Rated Power(kW)` | battery charge power is limited from the measured load and the generator's power limit |
| HR 178 lo bit 0 Fan1Slope / hi bit 0 Fan2Slope | Modbus PDF p.25 | — (row number only) | no name |
|  | 12000XP HMI | `Fan1 Slope:` / `Fan2 Slope:` Settings › Other rows 2-3 | checkbox |
|  | 12000XP manual p.59 (Fig 14.27) | `Fan1 – Fan5 Slope` | turns a custom fan-speed slope on or off per fan |
|  | 6000XP manual p.47 | setting 24 `Fan Speed Setting` › `Fan1/2 Slope` | enable/disable, default disable |
|  | Lux SNA-US 6000 manual p.34 | `Fan1 Speed New Slope` | fan slope option, default disable |
|  | Monitor Center: 12000XP manual §16.5 p.71 | `Fan speed slope 1 – 5` | choose the default or a new slope |
| HR 178 lo bits 1-7 Fan1MaxSpeed / hi bits 1-7 Fan2MaxSpeed | Modbus PDF p.25 | — (row number only) | no name |
|  | 12000XP HMI | `Fan1 Max Speed:` / `Fan2 Max Speed:` Settings › Other rows 2-3 | editable %, 5 % steps |
|  | 12000XP manual p.59 (Fig 14.27) | `Fan1 – Fan5 Max Speed` | each fan's top speed; 70 % default, 0-100 % |
|  | 6000XP LCD | setting 24 `FAN1 nnn` / `FAN2 nnn` views | % |
|  | 6000XP manual p.47 | setting 24 `Fan Speed Setting` | fan speed 20-100 %, default 70 % |
|  | Lux SNA-US 6000 manual p.34 | `Fan1 Speed Percent` / `Fan2 Speed Percent` | fan speed setting |
|  | Monitor Center: 12000XP manual §16.5 p.71; 6000XP manual v1.1.7 p.24, v1.6.3 p.32 | `Fan 1 – 5 Max Speed` (12000XP); `Fan 1 Max Speed(%)` / `Fan 2 Max Speed(%)` (6000XP) | sets the cooling fan's maximum speed; 10-100 % (12000XP), 50-100 % (6000XP) |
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
| HR 180 AFCIArcThreshold | Modbus PDF p.25 | `AFCIArcThreshold` | arc threshold, no unit or range |
|  | others | — | silent (no screen on any model; no manual or Monitor Center entry) |

| field | our description vs the Monitor Center |
|---|---|
| HR 176 MaxGridInputPower | adds: the 0.1 kW scale and the per-model write limits; its charge-trimming behaviour is not traced |
| HR 177 GenRatePower | corrects: the Overview's kW holds only for the 18kPV; the 12000XP and 6000XP serve watts. Adds: per-model range |
| HR 178 lo bit 0 Fan1Slope | adds: what the bit does in the fan task (the 12000XP chapter's "default or new slope" doesn't say) |
| HR 178 lo bits 1-7 Fan1MaxSpeed | corrects: the 6000XP chapters' 50-100 % is narrower than the 6000XP's 20-100 % writes. Adds: the bit packing and the boot reset |
| HR 178 hi bit 0 Fan2Slope | adds: as Fan1Slope |
| HR 178 hi bits 1-7 Fan2MaxSpeed | corrects: as Fan1MaxSpeed |
| HR 179 b2 AFCIAlarmClr | adds: write-1, self-clearing |
| HR 179 b7 GridPeakShavingEn | narrows: the Overview's peak-shaving feature also spans power, SOC/volt and time settings in other registers |
| HR 179 b8 GenBoostEn | agrees; adds: when it goes active on the 18kPV |
| HR 179 b11 ACCoupleEn | adds: the b11/b13 exclusion and the runtime link |
| HR 179 b12 PVArcEn | adds: the 12000XP write restriction |
| HR 179 b13 SmartLoadEn | adds: the b11/b13 exclusion and the runtime link |
| HR 179 b14 RSDDisable | adds: the inverted polarity |
| HR 179 b15 GridAlwaysOn | agrees |

The Monitor Center is silent on: HR 179 b0 ACCTDirection, HR 179 b1 PVCTDirection, HR 179 b3 BatWakeupEn, HR 179 b4 VoltWattEn, HR 179 b5 TriptimeUnit, HR 179 b6 ActPowerCMDEn, HR 179 b9 ACChgOperatingMode, HR 179 b10 DischgOperatingMode, HR 180 AFCIArcThreshold.

### Names and terminology

- Modbus PDF `AFCIAlarmClr` = 12000XP HMI `PV Arc Fault Clear` = 18kPV LCD `PV Arc fault clear`.
- **`Battery Wake up` on the 12000XP isn't HR 179 bit 3.** No Settings page draws that field-table entry in any battery type;
  its drawer reads HR 0's battery-type bits only to grey itself. Rendered by swapping it onto a page, it is a `YES?` button
  that only shows "set ok" and writes nothing.
- **`TriptimeUnit` (HR 179 b5)** is unused on the 6000XP. On the 18kPV ARM the bit is never tested
  ([trace](HR025_062-grid-protection.md#18kpv-trip-time-unit-firmware-trace)); a DSP-side effect isn't ruled out.

### Trace evidence (12000XP)

- **Modbus end (bit-walks, `sub_0801d48c`):** HR 176 ← `0x2000cdd8` bits 16-31; HR 177 ← `0x2000c905` 1:1; HR 178 ← `0x2000c883` (bits 0-7) | `0x2000c884` (bits 8-15); HR 179 ← `0x2000c87f` bits 0-15; HR 180 ← `0x2000c8dc` 1:1.
- **HMI end (Settings field table `0x200008d0`, drawer at entry `+0xc`):** 16 `Max Grid In Power:` → `sub_08008600` (`0x2000cdd8 >> 16`, fmt 0x0b); 100 `Max. Gen Input Power:` → `sub_08008f44` (`0x2000c905`, fmt 9); 19/20 `Fan1 Max Speed/Slope` → `sub_080082a8`/`sub_080082f4` (`0x2000c883`); 21/22 Fan2 → `sub_0800833a`/`sub_0800853c` (`0x2000c884`); FunctionEn2 bits as in the [bit table](#hr-179-bits-on-the-12000xp).
- **Settings › Other page (`sub_0800d5dc`):** straight-line, no branches — draws field ids 0x11 (CT Power Offset), 0x14/0x13 (Fan1 Slope/Max), 0x16/0x15 (Fan2), 0x1a/0x19 (Fan4), 0x1c/0x1b (Fan5) through `sub_08010760`. Fan3 (ids 0x17/0x18) is passed by **no** `sub_08010760` call site in the image (all 95 checked), and after the Other page renders its field-table entries are the only fan entries with no screen box written (`+0x14..0x17` stay 0). So Fan3 is left off by a fixed layout, not hidden by a model, variant or fan-count flag.
- **Fan task (`sub_080172d0`):** reads settings `+0x27/+0x28/+0x21/+0x22` (Fan1/2/4/5) only; what it does is under [12000XP](#what-the-fan-bytes-do). A scan of every function for byte/half/word loads of settings `+0x21/22/27/28/29` (`0x2000c85c` base) finds only this task, the HR getter `sub_0801d48c`, the default init `sub_0801319a`, the boot sanitizer `sub_08013808` and the HMI drawers/editors.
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
  - **Runtime (dynamic):** bit 11 enables the AC-couple controller (IR 77 b2, IR 153), and bit 13 the Smart Load controller (IR 77 b4, IR 232). Bit 15 (Grid Always On) engages the Smart Load port on-grid (`0x04/0x10/0x11/0x19`). See [the controller test](IR153_235-beyond-spec.md#smart-load-port-controllers-vs-the-manual-dynamic-test).
- **PV arc-fault clear:** on Application p1 (cursor Enter, Enter, Down, Down, Enter, Down, Enter from the tab), `PV Arc Fault
  Clear: Clear` sets settings `+0x23` bit 2 (`0x080089a6`) and a flag byte bit 0; the AFCI task clears bit 2 again
  (`0x0801ad9a`-`0x0801adb0`). The screen shows `Clear` whatever the bit (rendered with bit 2 = 0 and 1: identical screens).
- **CT direction:** the Application p3 (Hybrid Setting) layout adds two rows, `CT Sample Ratio:` (HR 110 bits 5-6) and
  `CT Direction Reversed:`, once `Grid CT Connection` (settings word `0x2000c87f` bit 18 = HR 226 b2) is checked. Render
  check: bits 18+0 set → `CT Direction Reversed` checked; bit 18 only → unchecked. None of the 95 static page-draw calls to
  `sub_08010760` passes its id 0x22, so a static search misses it.

### No generator over-limit check on the XPs

`tools/genlimit_xp.py` boots each factory image under its RTOS and keeps the DSP telemetry showing a generator on the AC input
(IR 77 bit 0 = 1; IR 27 carries the generator's power). With HR 177 = 1000 W it logs every read of HR 177, of its
parallel-sync copy and of IR 27's RAM, and watches IR 60-63. Emulated, on both models:

- **Same result over and under the limit.** 5000 W and 500 W give the same readers and the same fault and warning words, over
  72 s in state `0x10` and 66 s in state `0x11`. The only bits that appear are the harness's missing links (fault 0,
  warning 0) and warning bit 6, set from the start.
- **What reads HR 177 in those runs:** only the parallel-settings sync (12000XP `sub_080243c0` @`0x0802464c`/`0x0802468c`,
  copy at `0x2000d35a`; 6000XP `sub_0801e7a0` @`0x0801ea28`/`0x0801ea68`, copy at `0x20006da6`). Static search adds the
  screen, the sanitizer and the Modbus getter and writer. None of them looks at power.
- **The limiting is the DSP's** ([next section](#what-the-xp-dsps-do-with-hr-177)). Both send HR 177 in config block 3 @`0x19`.
- **Warnings the DSP could still raise:** warning bits 10-31 are relayed from its frames on the 12000XP. Bit 10 is unnamed on
  the XPs: the 12000XP HMI has the placeholder `WarnCode10`, and both manuals skip code 10. The nearest named one is W028,
  inverter / EPS overload, which is about the output, not the generator.
- **Not covered:** other inverter states, and real hardware.

### What the XP DSPs do with HR 177

Images `CEAA-xx09_vE_260113` (12000XP) and `CCAA-xxxx12_dsp_251010_3` (6000XP), decompiled in Ghidra
([setup](../../56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used)). The two do the same thing. The DSP's own functions were
then run in Ghidra's C28x emulator, from the ARM's block 3 to the resulting power (`tools/ghidra/EmuGenLimit.java`).

| step | 12000XP | 6000XP |
|---|---|---|
| block 3 parser; HR 177 stored (DSP default 7370) | `FUN_00092f59` → `0xae1d` | `FUN_003ee572` → `0x9b13` |
| per-unit copy: ÷ the parallel unit count | `FUN_00096e38` → `0xb30b` | `FUN_003f1e9e` → `0x9c53` |
| 1. AC-charge power cap | `FUN_0009a32e` | `FUN_003f228b` |
| 2. inverter output controller | `FUN_000980a1` | `FUN_003f237c` |
| 3. battery power command | `FUN_0009740a` | `FUN_003f278d` |
| "generator is the AC source" bit | `0xadc1` bit 3 | `0x9ac4` bit 8 |
| Generator Boost, HR 179 bit 8 (block 0 @`0x1b` bit 7) | `0xae04` bit 15 | `0x9b05` bit 15 |

Those three are the only readers of the per-unit copy. The stored value's other readers are the parser's change check, the
parallel sync and the telemetry echo. None of them raises a warning or fault.

1. **AC charging, always on.** With a generator as the source, charge power ≤ **95 % of HR 177 − load** (`HR 177 × 19 / 2` in
   0.1 W), and at most 15 kW on the 12000XP or 7 kW on the 6000XP before the load is taken off. At or above 95 % load,
   charging stops. Emulated at HR 177 = 5000: 4750 W with no load, 2750 W at 2000 W, 0 W at 6000 W.
2. **Total generator power, only with Generator Boost on.** The controller adds inverter power (battery or PV) until the
   generator is back at HR 177 (100 %, plus the HR 119 CT offset). Emulated with a 6000 W load and HR 177 = 3000:
   generator 3000 W and inverter 3000 W with boost on; **generator 6000 W and inverter 0 W with boost off**.
   It also needs a battery voltage of 40-60 V to have been seen (`0xb2c0` / `0x9c07` bit 0) and status bit 5 of
   `0xadd2` / `0x9ad2`, which looks like the end of a start-up ramp; with either clear the generator carries everything.
   One more status bit (`0xadd3` / `0x9ad3` bit 8, not named) turns it off when set. It runs in states `0x04` and `0x10`.
3. **Battery command.** `FUN_0009740a` / `FUN_003f278d` compute the matching battery power from the same balance, in state
   `0x10` (static only).

- **The manuals say 90 %** (12000XP p.57, 6000XP v1.6.3 "Max. Generator Input Power"); the code uses 95 % for charging and 100 %
  for boost.
- **Limits of this trace:** the emulation holds the other limits (battery current, ratings) open and models the AC side as
  "generator = load − inverter output". It shows the control targets, not dynamics or a real unit's accuracy. Other DSP
  versions, including `CCAA-xxxx15`, were not checked.

### Boot values (12000XP)

- **HR 178:** the factory-default init `sub_0801319a` writes `0x8D` (70 %, slope set) to all five fan bytes, which is what the
  short getter-sim boot serves (`0x8D8D`). Later in boot the settings load (`0x8016788`) puts 0 in them in the emulator, and
  the sanitizer resets any speed outside 11-100 to `(byte & 1) | 0x8C`, giving 70 % with slope **clear**. The full HMI boot and
  the Modbus write harness both see `0x8C`. On a unit the result depends on its stored settings. The 12000XP manual's
  Fig 14.27 shows the slope boxes clear (speeds 70/70/75/80 %).
- **HR 177:** an early unseeded crawl showed `Max. Gen Input Power: 0W` while the register read 15000, because the HMI clamps to
  the runtime maximum `0x2000d0f2`, which was 0 in that run. A later boot reads 15000 there. It isn't a register difference.

### Conflicts

- **HR 177's unit on the 18kPV:** the EG4 manuals and the LCD say kW; the LuxPower LXP-LB-US 12K manual (UM-LXPUS02001E01,
  2025-10-11, PDF p.39) says `Gen peak shaving power(W)`. The firmware's arithmetic settles it as 0.1 kW.

- **12000XP fan ranges, manual vs itself:** p.59 gives Max Speed 0-100 % (and a 10-100 % range under the Slope checkbox); p.71
  gives 10-100 % (portal field hint `[10, 100]`). The firmware accepts 10-100 on both the HMI and Modbus paths, so p.71 is right.
- **12000XP manual fan rows:** Fig 14.27 shows `Fan1`, `Fan2`, `Fan4`, `Fan5` Slope + Max Speed, as the HMI does; its text says
  "Fan1 – Fan5". The portal (§16.5, Fig 16.5) has `Fan 1/2 Max Speed(%)` and `Fan speed slope 1/2` with "Default / New Slope" buttons.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 179 b0 `CT Direction Reversed` render:** no test yet (render check only, gated on HR 226 b2).
- **HR 178:** [`tests/test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_fan_cfg_write_validator` — factory oracle: the per-byte 10-100 % write range, slope bit free, reject = exception 3 with nothing stored, and the byte → RAM placement (shared with HR 246/247). Factory-only: our firmware's write validator is not checked against it yet.
- **HR 180 (and HR 179 bits 2/12):** [`tests/test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_afci_uart4_poll_threshold_latch_and_clear`. Factory oracle checks: HR 180 reads 150 at boot; an arc of 151 latches IR 144 and 150 does not; a Modbus write cannot set HR 179 bit 12; HR 179 bit 2 clears the latch and self-clears. The HR 180 write range was probed by hand (above), not in a test.
- **HR 179 bits 11/13 (and HR 120 bits 4-5, HR 213/214/217, HR 222/223 as controller inputs):** [`tests/test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_ac_couple_controller_and_ir153` / `test_smart_load_controller_and_ir232`. They check the runtime effect of each enable, and that writing b11|b13 together is refused with the register unchanged.
- HR 177: no test yet; `tools/genlimit18k.py` and `tools/genlimit_xp.py` are hand-run probes.
- HR 176, 179 (other bits): **no test yet.** They are not in `wrsem_expected.py`, `SETTINGS_MAP`, or any contract.

## History

- 2026-12: added HR 176/177 by firmware version. The 0.1 kW scale had been stated for all 12000XP and 6000XP firmware.
- 2026-12: HR 179 b8 on the 18kPV went from low to high. It was rated on the missing LCD field alone; the 18kPV manual v2.4.2 and the Overview
  both name it, and the ARM and DSP both use it.
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision): raised from medium to
  high: HR 176 on all three models (18kPV: name only) and HR 179 b2, b8, b11-b15 on the 6000XP.
- 2026-12, [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): HR 179 b1, b3-b7, b9, b10 on the 6000XP (were low; b3
  medium, from the manual's setting 17) and HR 180 on the 18kPV (was medium) became n/a.
- 2026-12, **corrected:** HR 179 b0 *is* shown on the 12000XP HMI. An earlier version said no 07 screen shows it.
- Earlier versions called the 18kPV's LCD page p19 "Basic"; the manual shows it as the Advanced tab.
- 2026-12: the GridBOSS section was added.
