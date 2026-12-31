# Battery type, capacity and charge settings

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP HR 99, 101-102, 144, 149, 227-228; 18kPV HR 99-102, 134-135, 144, 204, 227-228; 6000XP HR 99-102, 133, 144, 147, 149, 204, 227-228; XR 60 HR 99-102, 106-109, 132-144, 147-151, 204, 227-228.

**Also on this subject:**

- [diagnostics](diagnostics.md): HR 610 Taper charging near the BMS limit; HR 233 b0 Quick charge, enable; HR 233 b1 Battery backup; HR 236 Absorption end current
- [function-switches-2](function-switches-2.md): HR 179 b3 Battery wake-up

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 99 | ChargeVoltRef | Charge voltage | The lead-acid charge (absorb) voltage. **12000XP:** It also caps the charge voltage that a lithium battery asks for (IR 83). Choosing lead-acid sets it to 56.4 V. Before App 0x07 the minimum is 50.0 V. | HMI trace |
| HR 100 | CutVoltForDischg | Off-grid discharge cut-off voltage | Off grid, the battery stops discharging at this voltage. It counts only when discharge is controlled by voltage. | HMI trace |
| HR 101 | ChargeCurr | Charge current limit | The most battery charging current, for lithium and lead-acid. **12000XP:** With a shared battery, the master's value is for the whole system. From App 0x07 the highest value follows the rating (HR 0 bits 5-7): 180 A at 7.5 kW, 230 A at 10 kW, 270 A at 14 kW, else 250 A. **18kPV:** Up to App 0x1C the highest value follows the rating (250 only at 12 kW). From 0x1E it is 4000. **6000XP:** Up to 125 A on rating codes 6 and 7 (HR 0 bits 5-7), and up to 3520 A in parallel. **XR 60:** The inverter and battery limits are far below the write range. | HMI trace |
| HR 102 | DischgCurr | Discharge current limit | The most battery discharging current. **12000XP:** With a shared battery, the master's value is for the whole system. From App 0x07 the highest value follows the rating (HR 0 bits 5-7): 180 A at 7.5 kW, 230 A at 10 kW, 270 A at 14 kW, else 250 A. **18kPV:** Up to App 0x1C the highest value follows the rating (250 only at 12 kW). From 0x1E it is 4000. **6000XP:** EG4's Monitor Center scripts also give 140 A, but a write above 110 is refused on rating codes 1-5. Codes 6 and 7 accept 140 A, and a parallel system up to 3520 A. **XR 60:** The inverter and battery limits are far below the write range. | HMI trace |
| HR 106 | TemprLowerLimitDischg | Discharge temperature, lowest | The lowest battery temperature for discharging. It is for lead-acid batteries, by the Modbus PDF. **18kPV:** Acts only with lead-acid, HR 1 bit 3 clear and HR 0 bits 0-4 = 2 or 3 (Australia, New Zealand), so not on a US unit. Discharging stops below it and is allowed again 5 °C above. **XR 60:** The firmware compares it with a temperature, with a margin of 5 °C. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 107 | TemprUpperLimitDischg | Discharge temperature, highest | The highest battery temperature for discharging. It is for lead-acid batteries, by the Modbus PDF. **18kPV:** Acts only with lead-acid, HR 1 bit 3 clear and HR 0 bits 0-4 = 2 or 3 (Australia, New Zealand), so not on a US unit. Discharging stops above it and is allowed again 5 °C below. **XR 60:** The firmware compares it with a temperature, with a margin of 5 °C. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 108 | TemprLowerLimitChg | Charge temperature, lowest | The lowest battery temperature for charging. It is for lead-acid batteries, by the Modbus PDF. **18kPV:** Acts only with lead-acid, HR 1 bit 3 clear and HR 0 bits 0-4 = 2 or 3 (Australia, New Zealand), so not on a US unit. Charging stops below it and is allowed again 5 °C above. **XR 60:** The firmware compares it with a temperature, with a margin of 5 °C. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 109 | TemprUpperLimitChg | Charge temperature, highest | The highest battery temperature for charging. It is for lead-acid batteries, by the Modbus PDF. **18kPV:** Acts only with lead-acid, HR 1 bit 3 clear and HR 0 bits 0-4 = 2 or 3 (Australia, New Zealand), so not on a US unit. Charging stops above it and is allowed again 5 °C below. **XR 60:** The firmware compares it with a temperature, with a margin of 5 °C. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 132 b0-7 | BatCellVoltLow | Cell voltage, lower limit | The lowest cell voltage, by the Modbus PDF. Which byte it is isn't stated. **18kPV:** Must stay below the upper limit in use, so every write is refused while the register is 0. A write sets HR 100 to this times the cells in series (HR 133). **XR 60:** Must stay below the upper limit in use, so every write is refused while the register is 0. A write sets HR 100 to this times the cells in series (HR 133). **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 132 b8-15 | BatCellVoltHigh | Cell voltage, upper limit | The highest cell voltage, by the Modbus PDF. Which byte it is isn't stated. **18kPV:** Must stay above the lower limit in use, so every write is refused while the register is 0. A write sets HR 99 to this times the cells in series, less 10.0 V. **XR 60:** Must stay above the lower limit in use, so every write is refused while the register is 0. A write sets HR 99 to this times the cells in series, less 10.0 V. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 133 b0-7 | BatCellSerialNum | Cells in series | The number of battery cells in series. **12000XP:** Stored and range-checked, but nothing uses it. **18kPV:** **Don't write it while HR 132 is 0, its default:** the write then sets HR 99 to 65436 and HR 100 to 0. A write sets HR 99 to the upper cell voltage times the cells, less 10.0 V, and HR 100 to the lower cell voltage times the cells. **6000XP:** Choosing lithium type 30 sets 15, and type 31 sets 16. Without battery communication, the inverter uses it to scale the battery voltage to 16 cells. **XR 60:** **Don't write it while HR 132 is 0, its default:** the write then sets HR 99 to 65436 and HR 100 to 0. A write sets HR 99 to the upper cell voltage times the cells, less 10.0 V, and HR 100 to the lower cell voltage times the cells. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 133 b8-15 | BatCellParaNum | Cells in parallel | The number of battery cells in parallel. **12000XP:** Stored and range-checked, but nothing uses it. **18kPV:** Stored, but its value changes nothing. Writing the register still rewrites HR 99 and 100 from the low byte. **6000XP:** Setting 03 shows it as BAT PAR after the capacity, only for lithium types 30 and 31 (no battery communication). The inverter multiplies the capacity by it when it counts the state of charge itself. **XR 60:** Its value changes neither HR 99 nor 100, and no other use was found. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 134 | UVFDerateStartPoint | Under-frequency response, start | Below this grid frequency the inverter changes its power. **18kPV:** ⚠️ From App 0x25 the unit is 0.001 Hz, not 0.01 Hz, and the range 0-60000. **XR 60:** Needs HR 21 bit 1. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 135 | UVFDerateEndPoint | Under-frequency response, end | The grid frequency at which that change is complete. **XR 60:** For grid type 8: full output at this frequency. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 136 | OVFDerateRatio | Frequency derating, slope | How steeply the power follows the frequency. The Modbus PDF names it over-frequency but describes under-frequency. **18kPV:** Run on the DSP: % of rated power per 0.6 Hz, so 40 takes away 66.7 % per Hz. The Modbus PDF says per Hz. **XR 60:** 20 is a 5 % droop. The Modbus PDF says per Hz. **12000XP/6000XP:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 137 | SpecLoadCompensate | Special-load compensation, limit | The most power of the special-load compensation, by the Modbus PDF. **XR 60:** Read-only here: an averaged analog input, not this setting. **12000XP/6000XP/GridBOSS:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 144 | FloatChargeVolt | Float voltage | The lead-acid float voltage. **12000XP:** Refused unless the battery type is lead-acid. Before App 0x07 the minimum is 50.0 V. **18kPV:** From 48.0 V from App 0x23. **6000XP:** Refused unless the battery type is lead-acid. | HMI trace |
| HR 147 | Battery capacity | Battery capacity (setting) | The capacity of a battery without BMS communication, such as lead-acid. **12000XP:** It follows the capacity index in HR 0 bits 10-14. Set it directly only when that index is 31, custom. Choosing lead-acid sets 350. **6000XP:** Used only when the capacity index in HR 0 bits 10-14 is 31, custom. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |
| HR 148 | Battery nominal Voltage | Battery nominal voltage | The nominal voltage of a battery without BMS communication, by the Modbus PDF. **12000XP:** Stored, but nothing uses it. **18kPV/XR 60/GridBOSS:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 149 | EqualizationVolt | Equalization voltage | The charge voltage while a lead-acid battery equalizes. **12000XP:** 0 is refused, though the manual asks for it with lithium. Before App 0x07 the minimum is 50.0 V. **6000XP:** 0 is refused, though the manual asks for it with lithium. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |
| HR 150 | EqualizationInterval | Equalization interval | The days between two equalizations. **18kPV/XR 60/GridBOSS:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 151 | EqualizationTime | Equalization duration | How long an equalization lasts. 0 turns equalization off. **18kPV/XR 60/GridBOSS:** Not served. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 204 | BatCapacityMirror | Lead-acid battery capacity (HR 204) | The capacity of a lead-acid battery bank. On some models it is the same store as HR 147. **12000XP:** The same store as HR 147. The Ah is rated only medium: the manual gives no unit. **18kPV:** A store of its own: HR 147 isn't served. Up to 850 before App 0x17, 1600 on 0x17, 5000 from 0x18. For lead-acid, or lithium types 30 and 31, a write also sets HR 101 and 102 to half of it, at most 250 A. **6000XP:** The same store as HR 147. **XR 60:** For lead-acid, or lithium types 30 and 31, a write also sets HR 101 and 102 to half of it, at most 250 A. | HMI trace |
| HR 227 | SystemChargeSOCLimit | System charge limit, SOC | Charging stops at this SOC, whatever the source, when it goes by SOC. 101 means no limit. **12000XP:** On lithium the App stops charging at the limit (IR 95 bit 0 goes off). **18kPV:** No screen shows it. **6000XP:** Setting 36 on the screen. Whether the limit is held isn't traced. The DSP never uses it. **XR 60:** Charging starts again 5 points below it. | HMI trace |
| HR 228 | SystemChargeVoltLimit | System charge limit, voltage | Charging stops at this battery voltage, whatever the source, when it goes by voltage. **12000XP:** On lithium the App stops charging at the limit (IR 95 bit 0 goes off). Don't write it before App 0x07: only the low byte is stored, and that blocks charging until the next start. **18kPV:** No screen shows it. **6000XP:** Setting 36 on the screen. Whether the limit is held isn't traced. The DSP never uses it. **XR 60:** Used with HR 179 bit 9 set. Charging starts again 2.0 V below it. | HMI trace |
| HR 138-143 | — | not served | Not served on any model: reads 0. | firmware trace |

<!-- End of the generated part. -->

## Behavior

### HR 147-148 — battery capacity / nominal voltage

- **Both describe a battery without BMS comms** (lead-acid, "unmatched" in the Modbus PDF). With a BMS pack these values come
  over CAN1 instead ([`bms`](bms.md)).
- **HR 147 usually follows HR 0.** On the 12000XP and 6000XP, HR 0 bits 10-14 hold the `Lead-acid Capacity` index. Set HR 147
  directly only when that index is 31 (custom). On the 12000XP the next HR 0 change overwrites it otherwise.
- **HR 148 is served on the 12000XP and 6000XP but shown on neither**, and nothing on the 6000XP uses it.
- **The 18kPV serves neither.** They read 0, and its LCD's `Lead capacity(Ah)` is another register.

### HR 99-102, 144 — lead-acid charge/discharge

- **Same units on every model:** voltages (HR 99, 100, 144) in 0.1 V, currents (HR 101, 102) in whole A. The Modbus PDF's `%A`
  is a typo.
- **The write ranges differ per model and from the Modbus PDF.** Use the firmware-enforced range in each model's table, not the
  Modbus PDF's.
- **HR 101 applies to lithium too.** It is the general charge-current limit, not only a lead-acid setting as the Modbus PDF row
  suggests.
- **HR 99 is not only a lead-acid setpoint** on the 12000XP: it also caps the charge voltage a BMS pack asks for
  (IR 83 = min(pack limit, HR 99)).
- **HR 144 needs a lead-acid battery type** on the 12000XP and 6000XP. With lithium set, every write is refused.
- **HR 144 can't exceed HR 99** (float ≤ charge voltage), so to raise both, write HR 99 first.

### HR 106-109 — lead-acid temperature limits

- **Signed, 0.1 °C.** The Modbus PDF prints the range as `0-65536`, which is a typo (65535) and wrong in kind: the value is int16, so
  the default −20.0 °C reads as 65336 if taken as unsigned.
- **They set a lead-acid temperature window:** HR 106/107 for discharge, HR 108/109 for charge. Lithium packs report their own limits
  over the BMS CAN.
- **Unused on the 12000XP and 6000XP:** both store and serve the values, but nothing acts on them. On the 18kPV they act only on some
  non-US units with lead-acid ([below](#what-hr-106-109-do-on-the-18kpv)).
- **On no screen** of any model.
- **Same defaults and write limits on all three models:**

  | reg | default | writes accept (raw) |
  |---|---|---|
  | HR 106 | −200 (−20.0 °C) | any negative value up to 100 (10.0 °C) |
  | HR 107 | 550 (55.0 °C) | 300-32767 (30.0 °C and up) |
  | HR 108 | 0 (0.0 °C) | as HR 106 |
  | HR 109 | 400 (40.0 °C) | as HR 107 |

### HR 149-151 — lead-acid equalization

- **What it does:** equalization is a periodic controlled overcharge that balances flooded/lead-acid cells. HR 149 is the
  target voltage, HR 150 how often a cycle runs (days) and HR 151 how long it lasts (hours). Lithium packs ignore it.
- **HR 151 = 0 disables equalization** on the 12000XP (traced).
- **12000XP and 6000XP accept the same ranges:** HR 149 48.0-59.0 V, HR 150 0-365, HR 151 0-24.
- **HR 149 can't be set to 0.** The manuals say to zero all three for a lithium pack in lead-acid mode, but only HR 150 and
  HR 151 take 0 ([Conflicts](#conflicts-hr-149-151)).
- **Not served on the 18kPV.**
- ⚠️ **12000XP: the DSP stops charging above 58.4 V**, so the default of 58.8 V isn't held ([docs/31 Q141](../../../31-factory-quirks.md)). The same goes for HR 99.
- ⚠️ **12000XP and 6000XP: the HR 151 timer never ends equalization** ([docs/31 Q63](../../../31-factory-quirks.md)).

### HR 132-143 — BatCell params / under-frequency derate / 0.1 % power commands

- **HR 133 is the only register here that all three models serve:** two cell counts in one word, series in the low byte and
  parallel in the high byte. The 6000XP's write bounds confirm that split; elsewhere it is inferred.
- **HR 132 and HR 134-137 are served on the 18kPV only**, and of those only HR 134-136 can be changed by a write.
- **HR 138-143 (0.1 % power commands) aren't served on any model.** They read 0.
- **On the 18kPV, writing HR 133 also rewrites HR 99 and HR 100**, and HR 135 must stay at or below HR 134.
- **No screen on any model shows any of them**, and no manual describes them.

### HR 204 — lead-acid battery capacity

- **The Modbus PDF's holding table ends at HR 198,** so the field names here are ours, from the HMI and LCD labels, and no
  field can rate very high.
- **HR 204 is the same RAM as HR 147** on the 12000XP and 6000XP. The 18kPV doesn't serve HR 147, and stores HR 204 on its own.

### HR 227-228 — system charge limit

⚠️ **On a GridBOSS, HR 224-322 are the smart-port settings** ([gridboss-smart-ports](gridboss-smart-ports.md)), nothing like the
fields below. Check the device type before you write any of them.

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 99 | ChargeVoltRef | V | 0.1 | 1 | yes | very high | HMI 480-590; manual 500-590; Modbus 480-590; Monitor Center 500-580; EG4 Connect 500-590 (574) |
| HR 100 | CutVoltForDischg | V | 0.1 | 1 | yes | very high | manual 400-560; Modbus 400-560; follows HR 162, HR 169; Monitor Center 400-560; EG4 Connect 400-520 (420) |
| HR 101 | ChargeCurr | A | 1 | 0 | yes | very high | manual 0-250; Modbus 0-250, 0-3520 parallel; Monitor Center 0-250; EG4 Connect 0-250 (250) |
| HR 102 | DischgCurr | A | 1 | 0 | yes | very high | manual 1-250; Modbus 0-250, 0-3520 parallel; Monitor Center 0-250; EG4 Connect 0-250 (250) |
| HR 106 | TemprLowerLimitDischg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus -32768..100 (-200) |
| HR 107 | TemprUpperLimitDischg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus 300-32767 (550) |
| HR 108 | TemprLowerLimitChg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus -32768..100 (0) |
| HR 109 | TemprUpperLimitChg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus 300-32767 (400) |
| HR 132 b0-7 | BatCellVoltLow | — | — | — | no | n/a (not served) | — |
| HR 132 b8-15 | BatCellVoltHigh | — | — | — | no | n/a (not served) | — |
| HR 133 b0-7 | BatCellSerialNum | — | 1 | 0 | no | n/a (unused) | Modbus 15-16 (15) |
| HR 133 b8-15 | BatCellParaNum | — | 1 | 0 | no | n/a (unused) | Modbus 1-10 (1) |
| HR 134 | UVFDerateStartPoint | — | — | — | no | n/a (not served) | — |
| HR 135 | UVFDerateEndPoint | — | — | — | no | n/a (not served) | — |
| HR 136 | OVFDerateRatio | — | — | — | no | n/a (not served) | — |
| HR 137 | SpecLoadCompensate | — | — | — | no | n/a (not served) | — |
| HR 144 | FloatChargeVolt | V | 0.1 | 1 | yes | very high | manual 500-580; Modbus 480-580; follows HR 99; Monitor Center 500-580; EG4 Connect 500-560 (540) |
| HR 147 | Battery capacity | Ah | 1 | 0 | yes | very high | Modbus 1-65535; PDF 0-10000 (150) |
| HR 148 | Battery nominal Voltage | V | 0.1 | 1 | no | n/a (unused) | Modbus 400-590 (480) |
| HR 149 | EqualizationVolt | V | 0.1 | 1 | yes | high | manual 500-590; Modbus 480-590; Monitor Center 500-590; EG4 Connect 500-590 (588) |
| HR 150 | EqualizationInterval | d | 1 | 0 | no | high | manual 0-365; Modbus 0-365; Monitor Center 0-365; EG4 Connect 0-365 (30) |
| HR 151 | EqualizationTime | h | 1 | 0 | no | high | manual 0-24; Modbus 0-24; Monitor Center 0-24; EG4 Connect 0-24 (0) |
| HR 204 | BatCapacityMirror | Ah | 1 | 0 | yes | high | Modbus 1-65535; Monitor Center 1-65535; EG4 Connect 50-5000 (150) |
| HR 227 | SystemChargeSOCLimit | % | 1 | 0 | yes | high | HMI 10-101; Modbus 10-101; Monitor Center 10-101; EG4 Connect 10-101 (101) |
| HR 228 | SystemChargeVoltLimit | V | 0.1 | 1 | yes | high | HMI 400-595; Modbus 400-595; Monitor Center 400-595; EG4 Connect 400-595 (595) |
| HR 138-143 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 147-148 — battery capacity / nominal voltage

> Firmware: `ceaa-07xx`.

#### Where each register lives

| reg | served from | shown as |
|---|---|---|
| HR 147 | u16 `0x2000c8cc` raw (settings `+0x70`); HR 204 serves the same RAM | `Lead-acid Capacity:` Settings › Common p1/2, only with `Battery Type: Lead-Acid battery`; `Customized Capacity` when that is `Custom`; Data › Battery p2 `BatCapacity`, 1 dp, in lead-acid mode |
| HR 148 | u16 `0x2000c8ce` raw (settings `+0x72`) | nothing, with either battery type |

#### Writes and side-effects

- **HR 147** accepts 1-65535 (0 gets exception 3). **HR 148** accepts raw 400-590, whatever the battery type.
- Both are **manual battery parameters for "unmatched" (non-BMS) packs**, persisted to config flash and used by the
  charge/discharge control (pushed to the DSP in the config snapshot). That doesn't hold for HR 148: nothing uses it.
- **IR 97 reads back HR 147 on a lead-acid system.** The battery-summary aggregator `fn_FreedWON` copies HR 147 into the
  block that IR 97 / Data › Battery `BatCapacity` serve (`0x2000d7c0`).
- **Selecting lead-acid** (on the HMI or by a Modbus write of HR 0) loads **350 Ah** into HR 147.

**The lead-acid capacity is really an index in HR 0.** For a lead-acid battery, HR 0 bits 10-14 (the Lithium Type field for a
lithium battery) hold the `Lead-acid Capacity` choice:

| index n | HR 147 |
|---|---|
| 0-30 | **50 × (n + 1) Ah** (50-1550 Ah). 350 Ah is index 6, the value in the default HR 0 word `0x99c0` |
| 31 | `Custom`: HR 147 is left alone, and a second HMI row, `Customized Capacity`, sets it directly in 1 Ah steps, 1-65535 |

The battery defaults loader `sub_08012bae` sets HR 147 from the index if the battery type is 0 or 1 and n < 31
(`0x08012c7a`-`0x08012caa`). It runs on an HMI SET or a Modbus HR 0 write that changes bits 8-9 or 10-14. So a Modbus write
of HR 147 alone is stored and used, but the HMI still shows the index's value, and the next HR 0 change overwrites it
unless the index is 31.

#### How the battery type is selected

The **Battery Type** is bits 8-9 of the settings halfword at `0x2000c867`, which is
served raw as **HR 0** ([identity](identity.md); not in the Modbus PDF): **0** = no battery, **1** =
lead-acid, **2** = lithium (the bare-boot value `0x9ac0` is lithium, Lithium Type 6
`Lux` in bits 10-14). Two routes set it, and both end in the same defaults loader:

- **HMI:** Settings › Common p1, Battery Type group (wrench icon) → `Battery Type`
  → `Lead-Acid battery` → `SET` ("set ok" pop-up). The SET handler in
  `sub_080092ac` stores `0x99c0` to `0x2000c867` (with the default capacity index, 6), which also
  sets HR 147 ([above](#writes-and-side-effects)), and the config is saved to internal flash.
- **Modbus:** a func-`0x06` write of HR 0 (`sub_0801f596` @`0x0801fa74`). If bits
  8-9 or 10-14 change, the handler calls `sub_08012bae`, the battery-type
  defaults loader. Black-box, a fresh boot then `HR 0 = 0x99c0` is accepted and
  reads back as `0x99c0`.

Either route makes the same changes. HR 99 goes 57.4 → 56.4 V, HR 120's low byte
`0x90` → `0` (Discharge Control `Use SOC` → `Use Vol`) and HR 147 150 → 350 Ah.
HR 100-102, 106-109, 144 and 148-151 do not change. This matches the manual's
note that changing the battery type resets the other settings to their defaults
(12000XP manual §16.1, p.66). The battery type gates other things too: HR 144 is writable only in
lead-acid mode ([HR 99-102, 144](#hr-99-102-144--lead-acid-chargedischarge)), IR 4 changes source
([battery](battery.md)), and Data › Battery greys out the BMS-only rows
([bms](bms.md)).

**Lead-acid-only screen rows** (crawl of every Settings and Data page in
lead-acid mode, compared with the lithium crawl): Common p1 swaps
`Lithium Type` for `Lead-acid Capacity` (HR 0 bits 10-14, which sets HR 147), plus
`Customized Capacity` (HR 147 directly) when that is `Custom`; Charge p1 adds
`Lead-Acid Floating Voltage` (HR 144). Data › Battery shows `-` for SOH, Vcut,
Vcellmax/min, Tcellmax/min, CycleCnt and BMSEvent1/2, and `BatCapacity` /
`Vchgref` follow the HR settings (HR 147; HR 99/144/149 by charge stage).
DisCharge p1 shows the `Use Vol` rows only because the type change resets HR 120.
Nothing else changes. No row anywhere shows HR 148, HR 150/151 or HR 106-109.

#### Why these ratings

| field | basis |
|---|---|
| HR 147 | **very high:** HMI `Lead-acid Capacity` in Ah + 12000XP manual + Modbus PDF p.23. The manual names it for a lead-acid bank (§16.1, p.66), and its p.49 figure (Fig 14.7) prints `BatCapacity: 0.0Ah`, the field that renders HR 147's RAM in lead-acid mode. **Range: medium** (firmware and HMI only; the manual is silent). The Modbus PDF's 0-10000 differs at both ends (0 is refused, 10001 accepted), which isn't a conflict with the model's own sources. **Defaults: medium** (firmware, black-box and HMI agree; documents silent) |
| HR 148 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): the App only stores it and checks its range, and it is in no DSP block ([docs/76](../../../76-raising-confidence.md)) |

### HR 99-102, 144 — lead-acid charge/discharge

#### Where each register lives (HR 99-102, 144)

| reg | served from | shown as |
|---|---|---|
| HR 99 | `0x2000c8d0` raw (settings `+0x74`) | `Lead-Acid Charge Voltage:` Settings › Charge p1/4, both battery types, 1 dp |
| HR 100 | `0x2000c8de` raw (settings `+0x82`) | `Discharge Cut-off Volt:` Settings › DisCharge p1/3, only with `Discharge Control: Use Vol`, 1 dp |
| HR 101 | `0x2000c8e8` ÷ 10 (settings `+0x8c`, held in 0.1 A) | `Charge Current Limit:` Settings › Charge p1/4, whole A, truncated |
| HR 102 | `0x2000c8ea` ÷ 10 (settings `+0x8e`, held in 0.1 A) | `Discharge Current Limit:` Settings › DisCharge p1/3, whole A, truncated |
| HR 144 | `0x2000c8d2` raw (settings `+0x76`) | `Lead-Acid Floating Voltage:` Settings › Charge p1/4, **only when Battery Type = Lead-Acid**, 1 dp |

#### Writes and side-effects (HR 99-102, 144)

- **All five are persisted** to config flash and pushed to the DSP, which runs the charge controller, in the config snapshot
  over the internal DSP link ([`docs/08`](../../../08-arm-dsp-config-protocol.md)). For BMS (lithium) packs the equivalent limits are read from the
  pack over CAN1 ([`bms`](bms.md)).
- **HR 99 also caps the BMS charge voltage:** `IR 83 = min(pack 0x351 limit, HR 99)`. The power-on default 574 is why an
  out-of-range pack limit seems to "clamp" at about 57.4 V; writing HR 99 moves that ceiling. See
  [`bms` → Working charge-voltage derivation](bms.md#working-charge-voltage-derivation-t11a).
- **Selecting lead-acid** (HMI Common › SET, or a Modbus write of HR 0) resets HR 99 from 57.4 to **56.4 V**. HR 100-102 and
  HR 144 keep their values ([battery-setup](#how-the-battery-type-is-selected)).
- **HR 144 is refused (exception 3) unless HR 0 bits 8-9 = 1** (lead-acid). Then it takes 48.0 V up to min(HR 99, 58.0 V), the
  same window as the HMI editor (`sub_0801f596` @`0x08020fa0`). HR 99-102 have no battery-type gate.
- **HR 101/102 limits widen in a parallel, battery-shared system** ([docs/52](../../../52-parallel-operation.md) §4). The writer
  compares `value × 10` with the runtime maxima `0x2000d0fe` / `0x2000d100`, which `sub_0801af20` sets to **35200 (3520 A)** while
  HR 112 ≠ 0 and HR 110 bit 3 is set, and to 2500 (250 A) otherwise. The master's HR 101/102 are therefore **system totals**;
  the manual's p.37 parallel set-up says so for discharge. Dynamic: standalone HR 101 = 1000 and HR 102 = 3520 are refused. With
  HR 112 = 1 and battery sharing both are stored, and HR 102 = 3521 is refused.

#### Why these ratings (HR 99-102, 144)

Name, unit and scale are **very high** for all five: HMI render + 12000XP manual + Modbus PDF. p.68 and p.70 are the manual's portal chapter.

| field | 12000XP manual | default | range |
|---|---|---|---|
| HR 99 | p.55 (Fig 14.22), p.68 `Charge Voltage(V)` | **very high:** `57.4V` on the HMI and in the manual | **conflict** (see [Conflicts](#conflicts-hr-99-102-144)) |
| HR 100 | p.58 (Fig 14.26), p.70 | **high:** 42.0 V in the manual, 420 from the getter; the default screen wasn't rendered in Volt mode | **conflict** (see [Conflicts](#conflicts-hr-99-102-144)) |
| HR 101 | p.55 (Fig 14.22), p.68 | **high:** 250 A on the HMI and in the manual | **high:** manual 0-250 A single. The Modbus PDF's 0-140 is only noted ([docs/31](../../../31-factory-quirks.md) Q6). The HMI editor's maximum is dynamic (`0x2000d0e4+0x1a`) |
| HR 102 | p.58 (Fig 14.26), p.70 | 250 A on the HMI and in the manual | manual 1-250 A; Modbus PDF 0-140 |
| HR 144 | p.55 (Fig 14.22, `54.0V`), p.68 `Floating Voltage(V)` | 54.0 V in the manual, 540 from the getter | **conflict** on the floor only (see [Conflicts](#conflicts-hr-99-102-144)) |

The Modbus PDF prints the unit of HR 101 and 102 as `%A`; the rendering proves whole amps.

### HR 106-109 — lead-acid temperature limits

#### Where each register lives (HR 106-109)

| reg | served from (raw) | settings offset | in our persistence map |
|---|---|---|---|
| HR 106 | u16 `0x2000c8fb` | `+0x9f` | no |
| HR 107 | u16 `0x2000c8fd` | `+0xa1` | yes |
| HR 108 | u16 `0x2000c8ff` | `+0xa3` | no |
| HR 109 | u16 `0x2000c901` | `+0xa5` | yes |

- **Shown as:** nothing, with either battery type ([trace](#trace-evidence-12000xp-hr-106-109)).

#### Writes and side-effects (HR 106-109)

- **Accepted values** are the ones under [Behavior](#behavior); anything else gets exception 3. The check (`sub_0801f596`
  `0x08020bf0`-`0x08020cac`) compares signed. The window doesn't depend on the battery type.
- **Black box** (fresh boot per value):

  | reg | accepted (°C) | exception 3 (°C) |
  |---|---|---|
  | HR 106 | −3276.8, −20.0, 0, 10.0 | 10.1, 3276.7 |
  | HR 107 | 30.0, 55.0, 3276.7 | 0, 29.9, −3276.8 (`0x8000`) |
  | HR 108 | −0.1, 10.0 | 10.1 |
  | HR 109 | 30.0 | 29.9, −3276.8 (`0x8000`) |
- **Persisted:** the factory keeps all four over a cold boot. Selecting lead-acid doesn't change them: there are no lead-acid defaults
  for them.
- **Gap in our firmware (T03/T12):** ours persists only HR 107 and HR 109 ([`settings_map.h`](../../../../include/inv/settings_map.h)).
  HR 106 boots `0` in ours, listed as **"known-diff: no HR default"** in the T23 sweep
  ([`regsweep_expected.py`](../../../../tests/regsweep_expected.py)). HR 108 has the same gap, but it doesn't show because its default is 0.

#### Why these ratings (HR 106-109)

| field | basis |
|---|---|
| HR 106-109 | **n/a (unused):** the only ARM readers are the config load, the getter and the writer, and no byte of DSP blocks 0-11 moves ([sweep](#no-dsp-block-carries-them-12000xp); [rule](../provenance.md#never-used-fields-owner-decision-2026-12)). The names are the Modbus PDF's (p.20) alone: no HMI field, and the 12000XP manual §14 and portal §16 have no battery temperature limit (searched: temperature, °C, lead-acid) |
| unit, range, default | **medium:** the signed compare and the boot values (`reg_ram_trace`) fit the Modbus PDF's 0.1 °C. No other document gives a range or default |

### HR 149-151 — lead-acid equalization

#### Where each register lives (HR 149-151)

| reg | served from | shown as |
|---|---|---|
| HR 149 | u16 `0x2000c8d4` raw (settings `+0x78`) | Data › Battery p1 `Vchgref:`, 0.1 V, 1 dp, only in the lead-acid equalize stage; also IR 83 |
| HR 150 | u16 `0x2000c8d6` raw (settings `+0x7a`) | nothing |
| HR 151 | u16 `0x2000c8d8` raw (settings `+0x7c`) | nothing |

- **No settings field:** none of the three can be edited on the 12000XP's own screen, even with the battery type set to
  lead-acid. §14 of the 12000XP manual has no equalization item either; only the web portal does.
- **What HR 150/151 drive:** the stage machine that starts and ends the equalize stage
  ([trace](#trace-evidence-12000xp-hr-149-151)). No screen shows its day counter.

#### Writes and side-effects (HR 149-151)

- **Accepted:** HR 149 480-590 (48.0-59.0 V), HR 150 0-365, HR 151 0-24, whatever the battery type. Anything else gets
  exception 3. All three persist.
- **Writing HR 151 stamps today's date** into settings. The stage machine counts HR 150's days from that stamp.
- **In our firmware** only HR 151 persists ([`settings_map.h`](../../../../include/inv/settings_map.h)). HR 149/150 boot `0`,
  where the factory powers up with a provisioned voltage and interval: the "known-diff: no HR default" in the T23 sweep
  ([`regsweep_expected.py`](../../../../tests/regsweep_expected.py)).

#### Why these ratings (HR 149-151)

| field | basis |
|---|---|
| HR 149 | **high:** name: the HMI shows it as the equalize-stage charge target `Vchgref`, not under its own name, + 12000XP manual p.68. **Unit very high:** HMI 0.1 V (seeded 573 → `57.3V`) + 12000XP manual (V) + Modbus PDF (500-590). **Range:** [conflict](#conflicts-hr-149-151) |
| HR 150 | **high:** Monitor Center chapter of the 12000XP manual, §16.3 p.68, `Equalization Period(Days)`. Firmware, Modbus PDF and manual agree on days and 0-365. No HMI field |
| HR 151 | **high:** Monitor Center chapter of the 12000XP manual, §16.3 p.68, `Equalization Time(Hours)`. Firmware, Modbus PDF and manual agree on hours and 0-24. No HMI field |

### HR 132-143 — BatCell params / under-frequency derate / 0.1 % power commands

#### Where each register lives (HR 132-143)

- **HR 133** is the only register in this block the 12000XP implements. It serves the low 16 bits of the word at `0x2000cdd8`
  (struct base `0x2000cd5c` `+0x7c`); the high 16 bits are HR 176.
- **HR 133's default** is 271 = `0x010F`, consistent with low byte = 15 cells in series and high byte = 1 in parallel. In our
  firmware it boots `0`, the T23 "known-diff: no HR default"
  ([`regsweep_expected.py`](../../../../tests/regsweep_expected.py)).
- **HR 132 and HR 134-143** have no backing field: the getter reads no RAM (`reads=[]`) and returns constant 0.

#### Why these ratings (HR 132-143)

| field | basis |
|---|---|
| HR 133 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): DSP `CEAA-xx09` stores the block that carries it and never reads it, older DSPs drop the block, and no App code acts on it ([docs/76](../../../76-raising-confidence.md)) |
| HR 132, HR 134-143 | **n/a (not served):** constant 0 on ceaa-07xx; Modbus PDF only |

### HR 204 — lead-acid battery capacity

The Modbus ranges were measured in emulation (`tools/hr_write_order.py --model 12k`), and the defaults are the 07 boot values.

#### Where each register lives (HR 204)

| reg | served from | shown as (Settings › tab › page) |
|---|---|---|
| HR 204 | `0x2000c8cc` | no row of its own. As HR 147: `Lead-acid Capacity:` (Common p1, lead-acid) writes it, `BatCapacity` (Data › Battery p2) shows it ([battery-setup](#trace-evidence-12000xp)) |

#### Why these ratings (HR 204)

| field | basis |
|---|---|
| HR 204 | **Name, high:** the same RAM as HR 147, which HMI `Lead-acid Capacity` writes and `BatCapacity` shows + 12000XP manual p.66 (§16.1 `Lead-acid Capacity`). **Unit Ah, medium,** as for HR 147: the manual gives none |

### HR 227-228 — system charge limit

The Modbus ranges were measured in emulation (`tools/hr_write_order.py --model 12k`). They match the HMI editors' bounds, except HR 237. The
defaults are the 07 boot values; HR 246 boots as `0x8D8D` and HR 247 as 141.

#### Where each register lives (HR 227-228)

| reg | served from | shown as (Settings › tab › page) |
|---|---|---|
| HR 227 | `0x2000cddc` b16-23 | Charge p1 `System Charge SOC Limit:`, 1 % (`87%`; boot `101%`) |
| HR 228 | `0x2000cddc` b0-15 | Charge p1 `System Charge Volt Limit:`, 0.1 V (`57.3V`; boot `59.5V`) |

#### What each field does

- **HR 227 = 101** is the editor's "no limit" value, as for HR 75.

#### Writes and side-effects (HR 227-228)

- **HR 227, 228, 237, 253 and 254** have plain ranges, given in the table. The unknown registers' writes aren't characterised. None of
  these is in `wrsem_expected.py` or `SETTINGS_MAP`.

#### Why these ratings (HR 227-228)

| field | basis |
|---|---|
| HR 227, 228 | **high:** HMI render + the Monitor Center's 12000XP Working Mode page, `System Charge SOC Limit(%)` and `System Charge Volt Limit(V)`. The 12000XP manual is silent: Charge p1 and Fig 14.22 (p.55) show only the current limit and lead-acid voltages, and §16.3 Fig 16.3 (p.68) has neither |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 99 | ChargeVoltRef | V | 0.1 | 1 | yes | very high | Modbus 500-590; follows HR 144; Monitor Center 500-590 (550) |
| HR 100 | CutVoltForDischg | V | 0.1 | 1 | yes | very high | manual 400-520; Modbus 400-560; follows HR 169; Monitor Center 400-560; EG4 Connect 400-520 (400) |
| HR 101 | ChargeCurr | A | 1 | 0 | yes | very high | manual 0-250; Modbus 0-250; Monitor Center 0-4000; EG4 Connect 0-250 |
| HR 102 | DischgCurr | A | 1 | 0 | yes | very high | manual 0-250; Modbus 0-250; Monitor Center 0-4000; EG4 Connect 0-250 |
| HR 106 | TemprLowerLimitDischg | °C | 0.1 (signed) | 1 | no | medium | Modbus -32768..100 (-200) |
| HR 107 | TemprUpperLimitDischg | °C | 0.1 (signed) | 1 | no | medium | Modbus 300-32767 (550) |
| HR 108 | TemprLowerLimitChg | °C | 0.1 (signed) | 1 | no | medium | Modbus -32768..100 (0) |
| HR 109 | TemprUpperLimitChg | °C | 0.1 (signed) | 1 | no | medium | Modbus 300-32767 (400) |
| HR 132 b0-7 | BatCellVoltLow | V | 0.1 | 1 | no | medium | Modbus 1-200 (0) |
| HR 132 b8-15 | BatCellVoltHigh | V | 0.1 | 1 | no | medium | Modbus 1-200 (0) |
| HR 133 b0-7 | BatCellSerialNum | — | 1 | 0 | no | medium | Modbus 1-200 (0) |
| HR 133 b8-15 | BatCellParaNum | — | 1 | 0 | no | n/a (unused) | Modbus 1-200 (0) |
| HR 134 | UVFDerateStartPoint | Hz | 0.01 | 2 | no | medium | Modbus 0-6000; follows HR 135 (4996) |
| HR 135 | UVFDerateEndPoint | Hz | 0.01 | 2 | no | medium | Modbus 0-6000; follows HR 134 (5696) |
| HR 136 | OVFDerateRatio | %Pm/Hz | 1 | 0 | no | medium | Modbus 0-100 (20) |
| HR 137 | SpecLoadCompensate | W | 1 | 0 | no | low | any value; not stored |
| HR 144 | FloatChargeVolt | V | 0.1 | 1 | yes | very high | Modbus 500-590; follows HR 99; Monitor Center 500-560 (540) |
| HR 147 | Battery capacity | — | — | — | no | n/a (not served) | — |
| HR 148 | Battery nominal Voltage | — | — | — | no | n/a (not served) | — |
| HR 149 | EqualizationVolt | — | — | — | no | n/a (not served) | — |
| HR 150 | EqualizationInterval | — | — | — | no | n/a (not served) | — |
| HR 151 | EqualizationTime | — | — | — | no | n/a (not served) | — |
| HR 204 | BatCapacityMirror | Ah | 1 | 0 | yes | high | Modbus 50-5000; Monitor Center 50-5000; EG4 Connect 50-5000 |
| HR 227 | SystemChargeSOCLimit | % | 1 | 0 | no | high | Modbus 10-255; Monitor Center 10-101; EG4 Connect 10-101 (101) |
| HR 228 | SystemChargeVoltLimit | V | 0.1 | 1 | no | high | Modbus 400-595; Monitor Center 400-595; EG4 Connect 400-595 (595) |
| HR 138-143 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 147-148 — battery capacity / nominal voltage

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 147 149 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

**Neither is served.** Both read a constant 0 and every write is refused.

- The LCD's `Lead capacity(Ah)` field on the Advanced page (18kPV manual p.50 text and figure) is served by another register:
  the HR bank serializer reads nothing for HR 147.
- The LCD's `Bat capacity` field (Data › Battery) is BMS data, IR 97 ([`bms`](bms.md#18kpv)).

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 147, HR 148 | **n/a (not served):** constant 0, writes refused |

### HR 99-102, 144 — lead-acid charge/discharge

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 99 103 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 99 | u16 `0x20008990` | `512D` | lead-acid page (p26, p33) `Absorb voltage(V)`, 3.1 |
| HR 100 | u16 `0x20008910` | `513C` | discharge page (p22, p30) `Off-grid Cut-off(V)`, 2.1 |
| HR 101 | u16 `0x200089ae` | `512F` | charge page (p21, p29) `Bat charge current limit(A)`, 5.0 |
| HR 102 | u16 `0x200089b0` | `513D` | discharge page (p22, p30) `Discharge current limit(A)`, 5.0 |
| HR 144 | u16 `0x200089aa` | `512E` | lead-acid page (p26, p33) `Float voltage(V)`, s16 3.1 |

**Writes** (with the defaults loaded, and with the linked setting raised, `tools/hr_write_order.py --model 18k`):

- **HR 99** accepts 540-590 and **HR 144** accepts 500-550 (float ≤ absorb). They follow each other: with HR 99 at 590, HR 144 takes 500-590.
- **HR 100** accepts only its default, 400, because HR 169 holds it down. With HR 169 at 560 it takes 400-560.
- **HR 101 and 102** accept 0-250.

#### Why these ratings (18kPV, HR 99-102, 144)

All five are **very high:** LCD trace + 18kPV manual + Modbus PDF. The current manual (v2.7.6) gives no ranges or defaults for any of them.
The portal figures of v2.4.2 (p.44, p.50, p.52) print the ranges inside the input boxes: HR 100 40-52 V, HR 101 and 102 0-250 A.

| field | 18kPV manual |
|---|---|
| HR 99, HR 144 | p.48 Charge-page figure: the `Lead-acid` block has `Absorb voltage(V)`, `Float voltage(V)` and `Start derate Volt(V)`, with the same labels and units as the LCD. The text only says to set the parameters there |
| HR 100 | p.48: the `On-grid / Off-grid Cut-off` SOC and voltage fields |
| HR 101 | p.47: `Bat. charge current limit (A)`, the maximum charge current |
| HR 102 | p.48, p.62: `Discharge current limit(A)` |

### HR 106-109 — lead-acid temperature limits

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 106 110 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** s16 `0x200089f0` (HR 106), `0x200089f2` (HR 107), `0x200089f4` (HR 108), `0x200089f6` (HR 109).
- **Shown as:** nothing. No `51xx` settings VP reads `0x200089f0`-`0x200089f7` (`tools/dwin_vp_trace.py --settings`), and the LCD's
  `Lead-acid` block (p26/p33) has only Absorb, Float and Start-derate voltages.
- **Writes** (`tools/write6k.py --18kpv`): HR 106 and 108 take any signed value up to 100 (see [Conflicts](#conflicts-hr-106-109)); HR 107 and 109
  take 300-32767.

#### What HR 106-109 do on the 18kPV

✅ `sub_08012bfc`, run on `FAAB-1Bxx` with `tools/settings18k.py arm` ([docs/70](../../../70-18kpv-settings-traced.md)).

- **When:** HR 1 bit 3 clear, HR 0 bits 0-4 = 2 (Australia) or 3 (New Zealand), and a lead-acid battery (HR 0 bits 8-9 = 1). In every other case both
  charging and discharging stay allowed, so **on a US unit they do nothing**.
- **What:** the battery temperature sensor decides two permits that go to the DSP in place of a BMS's. A permit goes away at once outside its limits, and
  comes back only 5 °C inside both.
- **Example, run:** discharge limits 0 and 40 °C give discharging from 5.3 to 35 °C on the way back in, charge limits 10 and 30 °C charging from 15.3 to 25 °C.

#### Why these ratings (18kPV, HR 106-109)

| field | basis |
|---|---|
| HR 106-109 | **medium:** firmware trace + Modbus PDF. No LCD field, and the 18kPV manual has no temperature-limit setting; it mentions only an optional lead-acid temperature sensor (p.23; searched: temperature, °C, lead-acid, limit) |

### HR 149-151 — lead-acid equalization

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 149 152 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

**HR 149-151 aren't served.** They read constant 0. HR 149 writes are refused; HR 150/151 writes are acknowledged and not
stored.

#### Why these ratings (18kPV, HR 149-151)

| field | basis |
|---|---|
| HR 149-151 | **n/a (not served):** constant 0. The 18kPV manual has no equalization setting either (searched: equaliz, balancing) |

### HR 132-143 — BatCell params / under-frequency derate / 0.1 % power commands

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 132 144 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

| reg | served from | writes |
|---|---|---|
| HR 132 | bytes `0x200089ec`/`0x200089ed` | refused |
| HR 133 | bytes `0x200089ee` (low), `0x200089ef` (high) | 1-200 in each byte, checked apart (`tools/write6k.py --18kpv`, defaults loaded) |
| HR 134 | u16 `0x200089b2` | 0-6000 |
| HR 135 | u16 `0x200089b4` | 0 up to HR 134 (`tools/write6k.py --18kpv --after=134=N`: 0-500 after HR 134 = 500, 0-1000 after 1000, 0-4800 after 4800; only 0 with the defaults) |
| HR 136 | byte `0x200089a2` | 0-100 |
| HR 137 | u32 `0x20009820` | acknowledged, not stored |
| HR 138 | constant 0 | acknowledged, not stored |
| HR 139-143 | constant 0 | refused |

- **An accepted HR 133 write also rewrites the lead-acid voltages** HR 99 (`0x20008990`) and HR 100 (`0x20008910`). That fits a
  series/parallel cell-count setting that rescales per-cell voltages.
- **Shown as:** nothing. No `51xx` settings VP reads any of these addresses (`tools/dwin_vp_trace.py --settings`).

#### Why these ratings (18kPV, HR 132-143)

| field | basis |
|---|---|
| HR 132 | **medium:** Modbus PDF + run on App `0x2A`, which works out HR 99 and 100 from it. App `0x1B` refuses every write ([docs/76](../../../76-raising-confidence.md)) |
| HR 133 low byte | **medium:** Modbus PDF + firmware: the write bounds and the HR 99/100 recompute fit cell counts |
| HR 133 high byte | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): its value changes neither HR 99 nor 100, and no other reader was found ([docs/76](../../../76-raising-confidence.md)) |
| HR 134, HR 136 | **medium:** Modbus PDF + firmware write bounds |
| HR 135 | **medium:** Modbus PDF + firmware bounds: the end point is held at or below the start point, the derate window the PDF's start/end pair describes |
| HR 137 | **low:** Modbus PDF only; served, writes not stored |
| HR 138-143 | **n/a (not served):** constant 0 |

None has an LCD field. The 18kPV manual has no cell-count, cell-voltage, under-frequency derate or load-compensation setting
(searched: cell, series, parallel cells, under-frequency, derate, compensate). The only battery size the LCD offers is
`Lead capacity(Ah)` on the Advanced page (18kPV manual p.50 figure), which is a capacity, not a cell count.

### HR 204 — lead-acid battery capacity

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 199 256 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV, HR 204)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 204 | u16 `0x20008992` | `510C` | Advanced (p43-p45) `Lead capacity(Ah)`, s16 4.0 |

#### Why these ratings (18kPV, HR 204)

The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with
the same label counts as manual agreement even when the text skips it.

| field | basis |
|---|---|
| HR 204 | **high:** LCD `Lead capacity(Ah)` + 18kPV manual p.50 (lead-acid capacity) and its figure |

### HR 227-228 — system charge limit

#### Where each register lives (18kPV, HR 227-228)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 227 | byte `0x20008a4e` | — | nothing |
| HR 228 | u16 `0x20008a4c` | — | nothing |

#### Why these ratings (18kPV, HR 227-228)

The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with
the same label counts as manual agreement even when the text skips it.

| field | basis |
|---|---|
| HR 227 | **high:** EG4 Connect (18KPV) has "System Charge Limit" here, 10-101 %. Also the Monitor Center's 18kPV pages have `System Charge SOC Limit(%)`, 10-101 %, and the firmware agrees on the lowest value, 10, and has 101 as its default. What reads the register isn't traced. No LCD field, and the 18kPV manual is silent (searched: system charge, charge limit, quick charge) |
| HR 228 | **high:** EG4 Connect (18KPV) has the same setting here, 40.0-59.5 V. Also the Monitor Center's 18kPV pages have `System Charge Volt Limit(V)`, 40.0-59.5 V, which is exactly what a write accepts (400-595, `tools/write6k.py --18kpv`). What reads the register isn't traced. No LCD field, 18kPV manual silent, and the Modbus PDF has no row past HR 198 |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 99 | ChargeVoltRef | V | 0.1 | 1 | yes | very high | manual 500-590; Modbus 480-590; EG4 Connect 500-590 (574) |
| HR 100 | CutVoltForDischg | V | 0.1 | 1 | yes | very high | manual 400-560; Modbus 400-560; follows HR 162, HR 169; EG4 Connect 400-520 (420) |
| HR 101 | ChargeCurr | A | 1 | 0 | yes | very high | manual 0-125; Modbus 0-110, 0-3520 parallel; Monitor Center 0-140; EG4 Connect 0-250 (110) |
| HR 102 | DischgCurr | A | 1 | 0 | yes | very high | manual 10-140; Modbus 0-110, 0-3520 parallel; Monitor Center 0-140; EG4 Connect 0-250 (110) |
| HR 106 | TemprLowerLimitDischg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus -32768..100 (-200) |
| HR 107 | TemprUpperLimitDischg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus 300-32767 (550) |
| HR 108 | TemprLowerLimitChg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus -32768..100 (0) |
| HR 109 | TemprUpperLimitChg | °C | 0.1 (signed) | 1 | no | n/a (unused) | Modbus 300-32767 (400) |
| HR 132 b0-7 | BatCellVoltLow | — | — | — | no | n/a (not served) | — |
| HR 132 b8-15 | BatCellVoltHigh | — | — | — | no | n/a (not served) | — |
| HR 133 b0-7 | BatCellSerialNum | — | 1 | 0 | no | medium | Modbus 15-16 (15) |
| HR 133 b8-15 | BatCellParaNum | — | 1 | 0 | yes | high | LCD 1-10; Modbus 1-10 (1) |
| HR 134 | UVFDerateStartPoint | — | — | — | no | n/a (not served) | — |
| HR 135 | UVFDerateEndPoint | — | — | — | no | n/a (not served) | — |
| HR 136 | OVFDerateRatio | — | — | — | no | n/a (not served) | — |
| HR 137 | SpecLoadCompensate | — | — | — | no | n/a (not served) | — |
| HR 144 | FloatChargeVolt | V | 0.1 | 1 | yes | very high | manual 500-560; Modbus 480-580; follows HR 99; EG4 Connect 500-560 (540) |
| HR 147 | Battery capacity | Ah | 1 | 0 | yes | very high | Modbus 1-65535; PDF 0-10000 (150) |
| HR 148 | Battery nominal Voltage | V | 0.1 | 1 | no | n/a (unused) | Modbus 400-590 (480) |
| HR 149 | EqualizationVolt | V | 0.1 | 1 | no | high | manual 500-590; Modbus 480-590; EG4 Connect 500-590 (588) |
| HR 150 | EqualizationInterval | d | 1 | 0 | no | high | manual 0-365; Modbus 0-365; EG4 Connect 0-365 (30) |
| HR 151 | EqualizationTime | h | 1 | 0 | no | high | manual 0-24; Modbus 0-24; EG4 Connect 0-24 (0) |
| HR 204 | BatCapacityMirror | Ah | 1 | 0 | yes | high | Modbus 1-65535; EG4 Connect 50-5000 (150) |
| HR 227 | SystemChargeSOCLimit | % | 1 | 0 | yes | high | Modbus 10-101; EG4 Connect 10-101 (101) |
| HR 228 | SystemChargeVoltLimit | V | 0.1 | 1 | yes | high | Modbus 400-595; EG4 Connect 400-595 (595) |
| HR 138-143 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 147-148 — battery capacity / nominal voltage

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

#### Where each register lives (6000XP)

| reg | served from | 6000XP manual |
|---|---|---|
| HR 147 | u16 `0x2000641c` raw | p.40 setting 3: lead-acid battery capacity in Ah |
| HR 148 | u16 `0x2000641e` raw | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py capacity`):

| reg | field | LCD trace |
|---|---|---|
| HR 147 | Battery capacity | lead-acid boot, setting 03 with HR 0 bits 10-14 = 31 (`CU5`, custom): the next view (area 3, battery) shows u16 `0x2000641c`: seeded 87/456/1234 show `87`/`456`/`1.23` (1 Ah; thousands auto-range). With any other index the view shows the preset instead (HR 0 b10-14, [identity](identity.md#6000xp-serving-ccaa-xx12xx)), which is why the default boot shows `350` whatever this register holds |

**Writes** (`tools/write6k.py`):

- **HR 147** accepts 1-65535, with no upper limit.
- **HR 148** accepts 40.0-59.0 V (0.1 V). The boot sanitizer resets it to 48.0 V when it falls outside 40.0-60.0 V.

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 147 | **very high:** LCD trace (setting 03) + 6000XP manual p.40 + Modbus PDF (battery capacity, Ah) |
| HR 148 | **n/a (unused):** the only ARM code touching it is the defaults routine, sanitizer, getter and writer, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control). [Rule and method](../provenance.md#never-used-fields-owner-decision-2026-12). The Modbus PDF is the only source for the name |

### HR 99-102, 144 — lead-acid charge/discharge

#### Where each register lives (6000XP, HR 99-102, 144)

| reg | served from | shown as | 6000XP manual v1.7.3 |
|---|---|---|---|
| HR 99 | u16 `0x20006420` raw | setting 07 (lead-acid only), area 3 (battery), 0.1 V | p.41 setting 7 `ConChr`, 50.0-59.0 V, default 56.4 V (the emulated default is 57.4 V) |
| HR 100 | u16 `0x2000642e` raw | setting 11, only with discharge control by voltage (HR 120 bit 4 clear), area 3, 0.1 V | p.42 setting 11 `CutOFF`, from 40.0 V, default 42 V (= the emulated default) |
| HR 101 | u16 `0x20006438` ÷ 10 | setting 06, first view `Ic nnA` (digits `1c`), whole A | p.41 setting 6 `Ic`, 0-125 A, default 125 A (the emulated default is 110) |
| HR 102 | u16 `0x2000643a` ÷ 10 | setting 09 `Id nnA` (digits `1d`), whole A | p.42 setting 9 `Id`, 10-140 A, default 140 A (the emulated default is 110) |
| HR 144 | u16 `0x20006422` raw | setting 08 (lead-acid only), area 3, 0.1 V | p.42 setting 8 `FloChr`, 50.0-56.0 V, default 54.0 V (= the emulated default) |

**Writes** (`tools/write6k.py`):

- **HR 99** accepts 48.0-59.0 V. The manual's floor is 50.0 V.
- **HR 100** accepts 40.0 V up to the lower of HR 169 and HR 162 (42.0 V with the code defaults), as checked by writing those first.
- **HR 101 and 102** accept 0-110 A, not the manual's ranges.
- **HR 144** is refused with a lithium battery type. With lead-acid set (HR 0 bits 8-9 = 1) it accepts 48.0 V up to HR 99
  (56.4 V). The manual's range is 50.0-56.0 V.

#### Why these ratings (6000XP, HR 99-102, 144)

All five are **very high:** LCD trace + 6000XP manual (table above) + Modbus PDF.

- **HR 102 range:** it rests on the firmware and the Lux SNA-US 6000 manual p.29 (setting 9 `Id`, 0-110 A, default 110 A), which
  match the writes and the code default. The older EG4 manual's web setting `Discharge Current Limit(Adc)` (v1.6.3 p.30, also
  v1.1.7-v1.6.0) gives 1-110 A for a single battery. EG4 v1.7.3 has 10-140 A with default 140 A. EG4's
  Monitor Center scripts use the same 140 A ([docs/65](../../../65-monitor-center-working-mode.md#the-6000xp-from-the-12000xps-page)), so it isn't a slip, but this image refuses more than 110.

**LCD trace** (`tools/seg6k.py`; areas are the manual's p.37 LCD areas):

| reg | seeded | shows |
|---|---|---|
| HR 99 | low byte of `0x20006420` = 37/86 | 54.9/59.8 V. The high byte drives it past the field (`999`) |
| HR 100 | `0x2000642e` = 456/271 | 45.6/27.1 V; 5678 clamps to `999` |
| HR 101 | `0x20006438` = 456/5678/271 | 45/567/27 A (= register × 1) |
| HR 102 | `0x2000643a` = 456/5678/271 | 45/567/27 A (= register × 1) |
| HR 144 | low byte of `0x20006422` = 37/86 | 54.9/59.8 V |

### HR 106-109 — lead-acid temperature limits

#### Where each register lives (6000XP, HR 106-109)

| reg | served from (raw) | default |
|---|---|---|
| HR 106 | u16 `0x2000644b` | 65336 (= −200) |
| HR 107 | u16 `0x2000644d` | 550 |
| HR 108 | u16 `0x2000644f` | 0 |
| HR 109 | u16 `0x20006451` | 400 |

- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`). The 6000XP manual v1.7.3 is silent.
- **Writes** (`tools/write6k.py`): HR 106 and 108 take a signed value up to 100 (10.0 °C); HR 107 and 109 take 300-32767 (30.0 °C and up).

#### Why these ratings (6000XP, HR 106-109)

| field | basis |
|---|---|
| HR 106-109 | **n/a (unused):** the only ARM code touching them is the defaults, the sanitizer, the getter and the writer, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control). [Rule and method](../provenance.md#never-used-fields-owner-decision-2026-12) |

### HR 149-151 — lead-acid equalization

#### Where each register lives (6000XP, HR 149-151)

| reg | field | served from | 6000XP manual v1.6.3 p.29 (web, Installer Settings › Charge) |
|---|---|---|---|
| HR 149 | EqualizationVolt | u16 `0x20006424` raw | `Equalization Voltage(V)`, lead-acid, 50-59 V; 0 when a lithium battery runs in lead-acid mode |
| HR 150 | EqualizationInterval | u16 `0x20006426` raw | `Equalization Period(Days)`, lead-acid, 0-365 |
| HR 151 | EqualizationTime | u16 `0x20006428` raw | `Equalization Time(Hours)`, lead-acid, 0-24 |

- **Manual revisions:** v1.1.7-v1.6.0 have these settings too. They were dropped from v1.7.x, so v1.7.3 is silent.
- **Writes** (`tools/write6k.py`): HR 149 48.0-59.0 V (0.1 V), HR 150 0-365 days, HR 151 0-24 h.
- **LCD:** none of them is shown on the emulated segment LCD (`tools/seg6k.py`).

#### Why these ratings (6000XP, HR 149-151)

| field | basis |
|---|---|
| HR 149 | **high:** 6000XP manual v1.6.3 p.29 web setting (a Monitor Center chapter). The firmware's write floor, 48.0 V, is lower than the manual's 50 V |
| HR 150, HR 151 | **high:** 6000XP manual v1.6.3 p.29 web settings (a Monitor Center chapter); the firmware's write bounds agree |

### HR 132-143 — BatCell params / under-frequency derate / 0.1 % power commands

#### Where each register lives (6000XP, HR 132-143)

- **HR 133** is served from the low half of u32 `0x20006928`: series in the low byte, parallel in the high byte. The default is
  271 (`0x010F`).
- **HR 133 writes** (`tools/write6k.py`) check the two bytes apart: 15-16 in series, 1-10 in parallel.
- **HR 132 and HR 134-143** aren't served: constant 0, no RAM read.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`), and the 6000XP manual is silent on all of them.

#### Why these ratings (6000XP, HR 132-143)

| field | basis |
|---|---|
| HR 133 low byte | **medium:** firmware bounds + Modbus PDF: 15-16 are the cells in series of a 48 V LFP pack |
| HR 133 high byte | **high:** the panel's setting 03 shows it as `BAT PAR` + 6000XP manual ([docs/76](../../../76-raising-confidence.md)) |
| HR 132, HR 134-143 | **n/a (not served):** constant 0 on ccaa-xx12xx |

### HR 204 — lead-acid battery capacity

#### Where each register lives (6000XP, HR 204)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 204 | u16 `0x2000641c` raw, the same RAM as HR 147 | p.40 setting 3 asks for the battery capacity in Ah |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 204 | BatCapacityMirror | setting 03, custom-capacity view: seeded 87/456/1234 show `87`/`456`/`1.23` Ah (`tools/seg6k.py capacity`, see [HR 147](#6000xp-serving-ccaa-xx12xx)) |

**Writes** (`tools/write6k.py`; the accepted ranges are in the table):

- **HR 204** has no upper limit.

#### Why these ratings (6000XP, HR 204)

Only HR 204 is traced on the LCD.

| field | basis |
|---|---|
| HR 204 | **high:** LCD trace (setting 03) + 6000XP manual p.40 setting 3 |

### HR 227-228 — system charge limit

#### Where each register lives (6000XP, HR 227-228)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 227 | u32 `0x2000692c` bits 16-23 | silent (setting 36 isn't in its list) |
| HR 228 | u32 `0x2000692c` low half | silent (as HR 227) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 227 | SystemChargeSOCLimit | setting 36 `batChg`, second view, area 3 (battery): seeding byte `0x2000692e` (bits 16-23 of the same u32) with 37/86 shows 37/86 (%; code default 101) |
| HR 228 | SystemChargeVoltLimit | setting 36 `batChg`, first view, area 3 (battery): seeding the low byte of u32 `0x2000692c` with 37/86 shows 54.9/59.8 (register × 0.1 V; code default 595 = 59.5) |

**Writes** (`tools/write6k.py`; the accepted ranges are in the table, and HR 229, 237 and 254 were seen to answer anything else with
exception 3, illegal value):

#### Why these ratings (6000XP, HR 227-228)

Only HR 227 and 228 are traced on the LCD.

| field | basis |
|---|---|
| HR 227, 228 | **high:** LCD trace (setting 36) + EG4 Connect (6000XP) "System Charge Limit", with the limits a write takes ([rule](../provenance.md#eg4-connect-app-owner-decision-2026-12)). The 6000XP manual is silent |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 99 | ChargeVoltRef | V | 0.1 | 1 | no | high | Modbus 800-1180; follows HR 144; Monitor Center 750-1180 (1050) |
| HR 100 | CutVoltForDischg | V | 0.1 | 1 | no | high | Modbus 750-1180; follows HR 169; Monitor Center 750-1180 (750) |
| HR 101 | ChargeCurr | A | 1 | 0 | no | high | Modbus 0-2240; Monitor Center 0-160; EG4 Connect 0-250 (120) |
| HR 102 | DischgCurr | A | 1 | 0 | no | high | Modbus 0-2240; Monitor Center 0-655; EG4 Connect 0-250 (120) |
| HR 106 | TemprLowerLimitDischg | °C | 0.1 (signed) | 1 | no | medium | Modbus -32768..100 (-200) |
| HR 107 | TemprUpperLimitDischg | °C | 0.1 (signed) | 1 | no | medium | Modbus 300-32767 (550) |
| HR 108 | TemprLowerLimitChg | °C | 0.1 (signed) | 1 | no | medium | Modbus -32768..100 (0) |
| HR 109 | TemprUpperLimitChg | °C | 0.1 (signed) | 1 | no | medium | Modbus 300-32767 (400) |
| HR 132 b0-7 | BatCellVoltLow | V | 0.1 | 1 | no | medium | Modbus 1-200 (0) |
| HR 132 b8-15 | BatCellVoltHigh | V | 0.1 | 1 | no | medium | Modbus 1-200 (0) |
| HR 133 b0-7 | BatCellSerialNum | — | 1 | 0 | no | medium | Modbus 1-200 (0) |
| HR 133 b8-15 | BatCellParaNum | — | 1 | 0 | no | n/a (unused) | Modbus 1-200 (0) |
| HR 134 | UVFDerateStartPoint | Hz | 0.01 | 2 | no | medium | Modbus 0-6000; follows HR 135 (4996) |
| HR 135 | UVFDerateEndPoint | Hz | 0.01 | 2 | no | medium | Modbus 0-6000; follows HR 134 (5696) |
| HR 136 | OVFDerateRatio | % of rated power per 0.6 Hz | — | — | no | medium | Modbus 0-100 (20) |
| HR 137 | SpecLoadCompensate | W | 1 | 0 | no | low | any value; not stored (0) |
| HR 144 | FloatChargeVolt | V | 0.1 | 1 | no | high | Modbus 800-1180; follows HR 99; Monitor Center 750-1180 (1000) |
| HR 147 | Battery capacity | — | — | — | no | n/a (not served) | — |
| HR 148 | Battery nominal Voltage | — | — | — | no | n/a (not served) | — |
| HR 149 | EqualizationVolt | — | — | — | no | n/a (not served) | — |
| HR 150 | EqualizationInterval | — | — | — | no | n/a (not served) | — |
| HR 151 | EqualizationTime | — | — | — | no | n/a (not served) | — |
| HR 204 | BatCapacityMirror | Ah | 1 | 0 | no | medium | Modbus 50-5000 (0) |
| HR 227 | SystemChargeSOCLimit | % | 1 | 0 | no | high | Modbus 10-255; EG4 Connect 10-101 (101) |
| HR 228 | SystemChargeVoltLimit | V | 0.1 | 1 | no | high | Modbus 750-1180; Monitor Center 750-1180 (1180) |
| HR 138-143 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 147-148 — battery capacity / nominal voltage

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 147 | constant 0 |
| HR 148 | constant 0 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 147, HR 148 | **n/a (not served):** the register answers a constant and reads no RAM |

### HR 99-102, 144 — lead-acid charge/discharge

#### Where each register lives (XR 60, HR 99-102, 144)

| reg | served from |
|---|---|
| HR 99 | `0x2000d614` u16 |
| HR 100 | `0x2000d594` u16 |
| HR 101 | `0x2000d632` u16 |
| HR 102 | `0x2000d634` u16 |
| HR 144 | `0x2000d62e` u16 |

#### Why these ratings (XR 60, HR 99-102, 144)

| field | basis |
|---|---|
| HR 99 | **high:** the Monitor Center writes it as `HOLD_LEAD_ACID_CHARGE_VOLT_REF`, and its scripts give the XR 60 a range of its own, 75-118 V ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also limits 100.0-118.0 V fit the roughly 100 V battery in the manual |
| HR 100 | **high:** the Monitor Center writes it as `HOLD_LEAD_ACID_DISCHARGE_CUT_OFF_VOLT`, and its scripts give the XR 60 a range of its own, 75-118 V ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also default 75.0 V, below the roughly 100 V battery in the manual; the write limit is tied to HR 169 |
| HR 101, HR 102 | **high:** EG4 Connect (XR 60) has "Charge Current Limit", "Discharge Current Limit" here. Also Modbus PDF + black-box (`tools/xr60_trace.py scales`): whole A. The ARM sends the DSP the smallest of this setting, an inverter limit (120 A in the emulator) and, unless the battery type is lead-acid, the battery's own limit. The 0-2240 write range is far above any of them |
| HR 144 | **high:** the Monitor Center writes it as `HOLD_FLOATING_VOLTAGE`, and its scripts give the XR 60 a range of its own, 75-118 V ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also limits 80.0-105.0 V fit the roughly 100 V battery, below the charge voltage |

### HR 106-109 — lead-acid temperature limits

#### Where each register lives (XR 60, HR 106-109)

| reg | served from |
|---|---|
| HR 106 | `0x2000d674` u16 |
| HR 107 | `0x2000d676` u16 |
| HR 108 | `0x2000d678` u16 |
| HR 109 | `0x2000d67a` u16 |

#### Why these ratings (XR 60, HR 106-109)

| field | basis |
|---|---|
| HR 106 to HR 109 | **medium:** the firmware compares it with a temperature, with a 5.0 °C margin |

### HR 149-151 — lead-acid equalization

#### Where each register lives (XR 60, HR 149-151)

| reg | served from |
|---|---|
| HR 149 | constant 0 |
| HR 150 | constant 0 |
| HR 151 | constant 0 |

#### Why these ratings (XR 60, HR 149-151)

| field | basis |
|---|---|
| HR 149, HR 150, HR 151 | **n/a (not served):** the register answers a constant and reads no RAM |

### HR 132-143 — BatCell params / under-frequency derate / 0.1 % power commands

#### Where each register lives (XR 60, HR 132-143)

| reg | served from |
|---|---|
| HR 132 | `0x2000d670` u8, `0x2000d671` u8 |
| HR 133 | `0x2000d672` u8, `0x2000d673` u8 |
| HR 134 | `0x2000d636` u16 |
| HR 135 | `0x2000d638` u16 |
| HR 136 | `0x2000d626` u8 |
| HR 137 | `0x2000e7ec` u32 |
| HR 138 | constant 0 |
| HR 139 | constant 0 |
| HR 140 | constant 0 |
| HR 141 | constant 0 |
| HR 142 | constant 0 |
| HR 143 | constant 0 |

#### Why these ratings (XR 60, HR 132-143)

| field | basis |
|---|---|
| HR 132, HR 133 low byte | **medium:** Modbus PDF + run on the image: HR 100 becomes the low cell voltage times the cells, HR 99 the high one times the cells less 10 V ([docs/76](../../../76-raising-confidence.md)) |
| HR 133 high byte | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): it reaches no DSP frame, and only the getter and the settings save read it ([docs/76](../../../76-raising-confidence.md)) |
| HR 137 | **low:** Modbus PDF only; the register is served and its use is not traced |
| HR 134 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): with HR 21 bit 1 on, the output changes once the frequency falls below this value, 0.01 Hz |
| HR 135 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py response`): for grid type 8, below HR 134 power rises in a straight line and reaches full output at this frequency. Raise HR 134 first, or the write is refused |
| HR 136 unit | **medium:** % of rated power per 0.6 Hz. The DSP divides by a fixed 6000: 1.2 Hz over the limit with 10, 20 and 40 leaves 80, 60 and 20 % ([docs/76](../../../76-raising-confidence.md)) |
| HR 136 | **medium name, low unit:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): sets how steeply power falls above HR 115. **The unit does not fit the Modbus PDF:** in the branch run, 40 gives about 67 % of rated power per Hz, i.e. value ÷ 60 of rated power per Hz |
| HR 138 to HR 143 | **n/a (not served):** the register answers a constant and reads no RAM |

### HR 204 — lead-acid battery capacity

#### Where each register lives (XR 60, HR 204)

| reg | served from |
|---|---|
| HR 204 | `0x2000d616` u16 |

#### Why these ratings (XR 60, HR 204)

| field | basis |
|---|---|
| HR 204 | **medium:** a write sets HR 101 and 102 to half of it (run), and the site's scripts give this device type the same range, 50-5000 ([docs/76](../../../76-raising-confidence.md)) |

### HR 227-228 — system charge limit

#### Where each register lives (XR 60, HR 227-228)

| reg | served from |
|---|---|
| HR 227 | `0x2000d6d2` u8 |
| HR 228 | `0x2000d6d0` u16 |

#### Why these ratings (XR 60, HR 227-228)

| field | basis |
|---|---|
| HR 227 | **high:** EG4 Connect (XR 60) has "System Charge Limit" here, 10-101 %. Also black-box (`tools/xr60_trace.py armonly`): charging stops at this SOC and resumes 5 points below. At the default of 101 it never stops |
| HR 228 | **high:** the Monitor Center writes it as `HOLD_SYSTEM_CHARGE_VOLT_LIMIT`, and its scripts give the XR 60 a range of its own, 75-118 V ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). EG4 Connect leaves it out for this model. Also black-box (`tools/xr60_trace.py armonly`): with HR 179 bit 9 set, charging stops at this battery voltage and resumes 2.0 V below |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 99 | ChargeVoltRef | — | — | — | no | n/a (inherited) | Modbus 540-590 (550) |
| HR 100 | CutVoltForDischg | — | — | — | no | n/a (inherited) | Modbus 400-400 (400) |
| HR 101 | ChargeCurr | — | — | — | no | n/a (inherited) | Modbus 0-104 (104) |
| HR 102 | DischgCurr | — | — | — | no | n/a (inherited) | Modbus 0-104 (104) |
| HR 106 | TemprLowerLimitDischg | — | — | — | no | n/a (inherited) | Modbus -32768..100 (-200) |
| HR 107 | TemprUpperLimitDischg | — | — | — | no | n/a (inherited) | Modbus 300-32767 (550) |
| HR 108 | TemprLowerLimitChg | — | — | — | no | n/a (inherited) | Modbus -32768..100 (0) |
| HR 109 | TemprUpperLimitChg | — | — | — | no | n/a (inherited) | Modbus 300-32767 (400) |
| HR 132 b0-7 | BatCellVoltLow | — | — | — | no | n/a (inherited) | Modbus 0-0 (0) |
| HR 132 b8-15 | BatCellVoltHigh | — | — | — | no | n/a (inherited) | Modbus 0-0 (0) |
| HR 133 b0-7 | BatCellSerialNum | — | — | — | no | n/a (inherited) | Modbus 0-200 (0) |
| HR 133 b8-15 | BatCellParaNum | — | — | — | no | n/a (inherited) | Modbus 0-200 (0) |
| HR 134 | UVFDerateStartPoint | — | — | — | no | n/a (inherited) | Modbus 5696-6000 (5996) |
| HR 135 | UVFDerateEndPoint | — | — | — | no | n/a (inherited) | Modbus 0-5996 (5696) |
| HR 136 | OVFDerateRatio | — | — | — | no | n/a (inherited) | Modbus 0-100 (20) |
| HR 137 | SpecLoadCompensate | — | — | — | no | n/a (not served) | — |
| HR 144 | FloatChargeVolt | — | — | — | no | n/a (inherited) | Modbus 500-550 (540) |
| HR 147 | Battery capacity | — | — | — | no | n/a (not served) | — |
| HR 148 | Battery nominal Voltage | — | — | — | no | n/a (not served) | — |
| HR 149 | EqualizationVolt | — | — | — | no | n/a (not served) | — |
| HR 150 | EqualizationInterval | — | — | — | no | n/a (not served) | — |
| HR 151 | EqualizationTime | — | — | — | no | n/a (not served) | — |
| HR 204 | BatCapacityMirror | — | — | — | no | n/a (inherited) | Modbus 50-850 (0) |
| HR 138-143 | — | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 99-102, 144 — lead-acid charge/discharge

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

### HR 106-109 — lead-acid temperature limits

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS, HR 106-109)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

### HR 132-143 — BatCell params / under-frequency derate / 0.1 % power commands

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS, HR 132-143)

| field | basis |
|---|---|
| the served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |
| the rest | **n/a (not served):** the settings serializer never fills this number in |

### HR 204 — lead-acid battery capacity

#### Why these ratings (GridBOSS, HR 204)

| field | basis |
|---|---|
| HR 203, HR 205 | **low:** the effect was run in emulation, but the names come from the 18kPV screen. The Modbus PDF and the GridBOSS manual don't have them, and the site's GridBOSS page doesn't offer them |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### HR 147-148 — battery capacity / nominal voltage

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 147 Battery capacity | Modbus PDF p.23 | `Battery capacity` | battery capacity for unmatched batteries, Ah, 0-10000 |
|  | 12000XP HMI | `Lead-acid Capacity:` Settings › Common p1/2 (lead-acid only); `Customized Capacity` (index `Custom`); Data › Battery p2 `BatCapacity` | 50-1550 Ah list + `Custom`; whole Ah; Data shows 1 dp |
|  | 12000XP manual p.49 | `BatCapacity` (Fig 14.7, Data › Battery p2) | label with Ah |
|  | 6000XP LCD | setting 03, capacity view (with `CU5`) | whole Ah |
|  | 6000XP manual p.40 | setting 3 `Battery` | lead-acid step 2: enter the battery capacity (Ah) |
|  | Monitor Center Overview p.19, p.37 | `Battery Type` | for a battery without comms, pick its capacity after the type; a type change resets other settings |
|  | Monitor Center: 12000XP manual §16 p.66; 6000XP manual v1.6.3 p.27 | `Lead-acid Capacity` | total capacity of the lead-acid bank |
| HR 148 Battery nominal Voltage | Modbus PDF p.23 | `Battery nominal Voltage` | rated voltage for unmatched batteries, 0.1 V, 400-590 |
|  | others | — | silent (no screen on any model; no manual entry) |

| field | our description vs the Monitor Center |
|---|---|
| HR 147 Battery capacity | adds: the HR 0 index link, the custom path, the range and default |

The Monitor Center is silent on: HR 148 Battery nominal Voltage.

#### Trace evidence (12000XP)

- **Modbus end:** `sub_0801d48c` HR 147 → `0x2000c8cc` (settings `+0x70`, u16 raw), HR 148 → `0x2000c8ce` (`+0x72`, raw). The getter's HR 204 case reads the same `0x2000c8cc` (boot 150) — an alias.
- **HMI end (write direction):** on Settings entry `sub_080092ac` case 0 stages HR 0 bits 8-9 → `0x2000d7e8`, bits 10-14 → `0x2000d7e9` (lead-acid) / `0x2000d7ea` (lithium), and HR 147 (`+0x70`) → `0x2000d7f0`. The `Lead-acid Capacity` drawer `sub_08009970` shows the `0x2000d7e9` index (0-31; 3 → `200Ah`, 30 → `1550Ah`, 31 → `Custom`, all seeded renders). The `Customized Capacity` drawer `sub_080099c8` (field-table entry 8) shows `0x2000d7f0` and is drawn only for index 31. On `SET`, the handler writes the index into HR 0 bits 10-14 (`0x08009578`) and, for index 31, copies `0x2000d7f0` into HR 147 (`0x08009588`). It then calls the defaults loader, which sets HR 147 = 50 × (n + 1) for any other index. **Custom render-and-write check:** seed HR 0 = `0x7dc1` (lead-acid, index 31) → Common p1 shows `Lead-acid Capacity: Custom` and `Customized Capacity: 150Ah`. Step it down three times (1 Ah per press) to 147, then press SET: HR 147's RAM went 150 → **147**. **Render-and-write check:** select lead-acid, step the field up with PA8 (350 → 400 → 450 → 500 → back to 450 with PC9; 50 Ah per press), then press SET. HR 147's RAM (`0x2000c8cc`) went 150 → **450**, and the screen showed `Lead-acid Capacity: 450Ah` (index 8).
- **HMI end (read direction):** in lead-acid mode `fn_FreedWON` copies `+0x70` → `0x2000d7c0` (@`0x08035d68`), which the Battery filler `sub_0800ded2` draws as `BatCapacity` (and IR 97 serves). **Render check:** lead-acid, then seed `0x2000c8cc = 234` → Data › Battery p2 `BatCapacity: 234.0Ah`. Over Modbus: `HR 0 = 0x99c0`, `HR 147 = 234` → IR 97 reads 234 (lithium boot: 0).
- **Write end:** black-box, fresh boot per value: HR 147 = 0 → reject:3; 1 / 50 / 10000 / 10001 / 0x8000 / 0xffff → accept, read back unchanged. HR 148 399 → reject:3, 400 / 590 accept, 591 → reject:3. HR 148 does not depend on the battery type.
- **Seeding trap:** the Common p1 field is a staged widget value, so it keeps showing `350Ah` after `c8cc` is seeded.

#### Names and terminology

- The Modbus PDF's "Battery capacity" and the HMI's and 12000XP manual's "Lead-acid Capacity" are the same setting. The 12000XP exposes it only for lead-acid packs. The manual's §14 (Fig 14.17, p.53) lists only the Battery Type options.
- Data › Battery `BatCapacity` (IR 97) is the BMS-reported capacity for lithium. In lead-acid mode the firmware fills it from HR 147.

#### Conflicts

- **HR 148 on the 12000XP:** this file says both registers are used by the charge/discharge control and pushed to the DSP, but the field's description says its use isn't traced, and on the 6000XP no DSP byte moves with it.

### HR 99-102, 144 — lead-acid charge/discharge

#### Labels by source (HR 99-102, 144)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 99 ChargeVoltRef | Modbus PDF p.20 | `ChargeVoltRef` | lead-acid charge (given) voltage, 0.1 V, 500-590 |
|  | 12000XP HMI | `Lead-Acid Charge Voltage:` Settings › Charge p1/4 | 0.1 V, default 57.4 V, editor 48.0-59.0 V |
|  | 12000XP manual p.55 | `Lead-Acid Charge Voltage` (Fig 14.22) | label and default 57.4 V |
|  | 18kPV LCD | `Absorb voltage(V)` lead-acid page (p26, p33) | 0.1 V entry |
|  | 18kPV manual p.48 | `Absorb voltage(V)` (Charge-page figure, `Lead-acid` block) | label only |
|  | 6000XP LCD | setting 07 (lead-acid only), area 3 | 0.1 V |
|  | 6000XP manual p.41 | `ConChr` | lead-acid CV voltage, 50.0-59.0 V, default 56.4 V |
|  | Monitor Center: 12000XP manual §16 p.68; 6000XP manual v1.6.3 p.24, p.29 | `Charge Voltage(V)` | the lead-acid (bulk) charge voltage, 50-59 V |
| HR 100 CutVoltForDischg | Modbus PDF p.20 | `CutVoltForDischg` | lead-acid discharge cut-off voltage, 0.1 V, 400-500 |
|  | 12000XP HMI | `Discharge Cut-off Volt:` Settings › DisCharge p1/3 (with `Discharge Control: Use Vol`) | 0.1 V |
|  | 12000XP manual p.58 | `Discharge Cut-off Volt` (Fig 14.26) | label, default 42.0 V |
|  | 18kPV LCD | `Off-grid Cut-off(V)` discharge page (p22, p30) | 0.1 V entry |
|  | 18kPV manual p.48 | `Off-grid Cut-off (V)` | the off-grid discharge stop point (SOC and voltage variants described together) |
|  | 6000XP LCD | setting 11 (voltage discharge control), area 3 | 0.1 V |
|  | 6000XP manual p.42 | `CutOFF` | cut-off voltage from 40.0 V up to the on-grid EOD voltage, default 42 V |
|  | Monitor Center Overview p.25, p.37 | `Off-Grid Cut-Off SOC(%)/Volt(V)` | battery stops discharging below this point while off grid |
|  | Monitor Center: 12000XP manual §16 p.70; 6000XP manual v1.6.3 p.31 | `Discharge Cut-off Voltage(V)` | off-grid stop voltage, 40-56 V; the 12000XP text adds a forced +2 V recharge when the grid is present |
| HR 101 ChargeCurr | Modbus PDF p.20 | `ChargeCurr` | recharging current, unit printed `%A`, 0-140 |
|  | 12000XP HMI | `Charge Current Limit:` Settings › Charge p1/4 | whole A, default 250 A |
|  | 12000XP manual p.55 | `Charge Current Limit` (Fig 14.22) | label, 250 A |
|  | 18kPV LCD | `Bat charge current limit(A)` charge page (p21, p29) | whole A |
|  | 18kPV manual p.47; LCD Menu Map | `Bat. charge current limit (A)`; `Bat Charge Current Limit (A)` | the maximum battery charge current |
|  | 6000XP LCD | setting 06 `Ic nnA` | whole A |
|  | 6000XP manual p.41 | `Ic` | maximum charge current (utility + solar), 0-125 A, default 125 A |
|  | Monitor Center Overview p.23, p.37 | `Charge Current Limit (Adc)` | the charge-current ceiling for the whole system |
|  | Monitor Center: 12000XP manual §16 p.68; 18kPV manual v2.4.2 p.44, p.50; 6000XP manual v1.6.3 p.24, p.29 | `Charge Current Limit(Adc)` / `Charge Current Limit (Amps DC)` | system charge-current limit; 12000XP range 0-250 A single, 0-4480 A parallel |
| HR 102 DischgCurr | Modbus PDF p.20 | `DischgCurr` | discharge current, unit printed `%A`, 0-140 |
|  | 12000XP HMI | `Discharge Current Limit:` Settings › DisCharge p1/3 | whole A, default 250 A |
|  | 12000XP manual p.58 | `Discharge Current Limit` (Fig 14.26) | label, 250 A |
|  | 18kPV LCD | `Discharge current limit(A)` discharge page (p22, p30) | whole A |
|  | 18kPV manual p.48, p.62 | `Discharge current limit(A)` | the maximum battery discharge current |
|  | 6000XP LCD | setting 09 `Id nnA` | whole A |
|  | 6000XP manual p.42 | `Id` | maximum discharge current 10-140 A, default 140 A |
|  | Lux SNA-US 6000 manual p.29 (6000XP) | `Id` | 0-110 A, default 110 A |
|  | Monitor Center Overview p.25, p.37 | `Discharge Current Limit (Adc)` | the maximum discharge current while the grid is up |
|  | Monitor Center: 12000XP manual §16 p.70; 18kPV manual v2.4.2 p.52; 6000XP manual v1.6.3 p.26, p.30 | `Discharge Current Limit(Adc)` | discharge-current limit; 12000XP 1-250 A, 6000XP 1-110 A single battery, 1-4480 A parallel |
| HR 144 FloatChargeVolt | Modbus PDF p.23 | `FloatChargeVolt` | float voltage, 0.1 V, 500-560 |
|  | 12000XP HMI | `Lead-Acid Floating Voltage:` Settings › Charge p1/4 (lead-acid battery type only) | 0.1 V |
|  | 12000XP manual p.55 | `Lead-Acid Floating Voltage` (Fig 14.22) | label, default 54.0 V |
|  | 18kPV LCD | `Float voltage(V)` lead-acid page (p26, p33) | 0.1 V entry |
|  | 18kPV manual p.48; LCD Menu Map | `Float voltage(V)`; `Float Voltage (V)` | label only |
|  | 6000XP LCD | setting 08 (lead-acid only), area 3 | 0.1 V |
|  | 6000XP manual p.42 | `FloChr` | lead-acid float voltage 50.0-56.0 V, default 54.0 V |
|  | Monitor Center: 12000XP manual §16 p.68; 6000XP manual v1.6.3 p.29 | `Floating Voltage(V)` | lead-acid float voltage, must sit below the charge voltage; 50-58 V (12000XP) / 50-56 V (6000XP) |

| field | our description vs the Monitor Center |
|---|---|
| HR 99 ChargeVoltRef | — (Overview silent); the manual chapters' "lead-acid charge voltage" narrows it: it misses the BMS-ceiling role |
| HR 100 CutVoltForDischg | adds: the scale, per-model write range and the voltage-mode gate. The 12000XP chapter's forced +2 V recharge is not traced |
| HR 101 ChargeCurr | agrees (system-wide limit); adds: unit, per-model range, the parallel 3520 A cap (the 12000XP chapter's 4480 A isn't accepted) |
| HR 102 DischgCurr | adds: unit and per-model range. Its "while the grid is on" condition is not traced |
| HR 144 FloatChargeVolt | — (Overview silent); the manual chapters agree on float ≤ charge voltage; we add the battery-type gate and the 48.0 V floor |

#### Trace evidence (12000XP, HR 99-102, 144)

- **Modbus end:** `sub_0801d48c` — HR 99 → `0x2000c8d0` raw, HR 100 → `0x2000c8de` raw, HR 101 → `0x2000c8e8` **÷ 10** (probe `0x1234 → 0x01d2`), HR 102 → `0x2000c8ea` ÷ 10, HR 144 → `0x2000c8d2` raw (settings base `0x2000c85c` + `0x74/0x82/0x8c/0x8e/0x76`).
- **HMI end:** editors `sub_08009a48` (`+0x74`, 480-590, 1 dp), `sub_08009a80` (`+0x76`; max = min(HR 99, 580) when the battery-type field `0x2000c867` bits 8-9 = 1), `sub_08009c8c` (`+0x8c`, divisor 10), `sub_08009c3c` (`+0x8e`, divisor 10), `sub_08009dac` (`+0x82`, min 400).
- **Write end (HR 144):** `480 ≤ v < 581`, battery type = 1, and `v ≤ +0x74` (HR 99); else exception 3. Black-box (fresh boot per value): lithium boot HR 144 = 500/540 → reject:3. After `HR 0 = 0x99c0`: 479 reject:3, 480/500/540/560/564 accept, 565 reject:3 (HR 99 = 564 after the lead-acid defaults). With HR 99 = 590 too: 580 accept, 581 reject:3. HR 99-102 have no battery-type gate.
- **Lead-acid defaults:** selecting lead-acid (HMI Common › SET, or a Modbus write of HR 0) resets HR 99 57.4 → **56.4 V**. HR 100-102 and HR 144 keep their values ([battery-setup](#how-the-battery-type-is-selected)).
- **Second render path (lead-acid):** Data › Battery `Vchgref` (IR 83) is the active lead-acid charge target. It shows HR 99 in bulk (the lead-acid re-crawl showed `Vchgref: 56.4V` = HR 99's lead-acid default), HR 144 in float (seeded stage 3 + `c8d2=531` → `Vchgref: 53.1V`) and HR 149 in equalize ([HR 149-151](#hr-149-151--lead-acid-equalization)). Source: `fn_FreedWON` lead-acid branch @`0x08035d68`.
- **Render checks:** Charge p1 with `c8e8=1234, c8d0=567` → `Charge Current Limit: 123A`, `Lead-Acid Charge Voltage: 56.7V`. Battery type set to lead-acid (`0x2000c867 = 0x99c0`) + `c8d2=531` → p1 adds `Lead-Acid Floating Voltage: 53.1V` (and Common p1 shows `Battery Type: Lead-Acid battery`). DisCharge p1 with HR 120 = `0x80` (Use Vol), `c8ea=1234`, `c8de=456` → `Discharge Current Limit: 123A`, `Discharge Cut-off Volt: 45.6V`.

#### Names and terminology (HR 99-102, 144)

- **HR 99:** the Modbus PDF's "charge voltage" is "Absorb voltage" on the 18kPV's LCD and in its manual.
- **HR 100:** the Modbus PDF's generic discharge cut-off is labelled "Off-grid" on the 18kPV LCD, next to a separate on-grid
  cut-off field.
- **HR 101/102:** the Modbus PDF says "recharging/discharge current"; the 12000XP HMI and manual say "Charge/Discharge Current
  Limit".
- **Rows that depend on the battery type (12000XP HMI):** in lead-acid mode the only row these registers gain is Charge p1
  `Lead-Acid Floating Voltage` (HR 144; p1 then has 5 rows). The lithium layout shows System Charge Volt/SOC Limit (HR 228/227)
  instead. Charge p2-4 and DisCharge p1-3 have the same rows with either type, except that DisCharge p1 shows the `Use Vol` rows
  after a type change, because the defaults reset HR 120. The 12000XP manual p.55 shows Floating Voltage unconditionally.

#### Conflicts (HR 99-102, 144)

- **HR 99 range (12000XP):** the Modbus PDF and the manual say 50.0-59.0 V. The HMI editor allows 48.0-59.0 V (the 07-series
  change "#10 min 50 → 48 V", [docs/11](../../../11-12000xp-revisions.md)), and so does the Modbus write: 480-590, checked value by value from 0
  to 600 (`tools/hr_write_order.py --model 12k seq - 99 0 600`).
- **HR 100 range (12000XP):** the Modbus PDF says 40.0-50.0 V, the manual 40-56 V. The HMI editor allows 40.0 V up to at most
  56.0 V, further clamped by other settings (`sub_08009dac` reads `0x2000c903`). The Modbus write takes 400 up to the lower of HR 162 and
  HR 169: 499 with their defaults, and 560 once they are raised (`tools/hr_write_order.py --model 12k seq 162=560,169=580 100 390 590`).
- **HR 144 floor (12000XP):** the firmware takes 48.0 V; the manual (50-58 V, below the charge voltage) and the Modbus PDF
  (50.0-56.0 V) say 50 V.
- **HR 101/102 parallel maximum (12000XP):** the manual's 0-4480 A (p.65, p.68) disagrees with the firmware's 3520 A cap
  ([docs/31 Q28](../../../31-factory-quirks.md)).
- **HR 101 upper bound (12000XP):** the T04 note under Test coverage says the factory enforces no upper bound. The writer's
  runtime maximum is 250 A standalone, and 1000 was refused.
- **HR 101 on the 18kPV:** the Modbus PDF's 0-140 A has been read as the 18kPV's limit, but that firmware accepts 0-250.

### HR 106-109 — lead-acid temperature limits

#### Labels by source (HR 106-109)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 106 TemprLowerLimitDischg | Modbus PDF p.20 | `TemprLowerLimitDischg` | lead-acid low-temperature limit for discharge, 0.1 °C, 0-65536 |
| HR 107 TemprUpperLimitDischg | Modbus PDF p.20 | `TemprUpperLimitDischg` | lead-acid high-temperature limit for discharge, 0.1 °C, 0-65536 |
| HR 108 TemprLowerLimitChg | Modbus PDF p.20 | `TemprLowerLimitChg` | lead-acid low-temperature limit for charge, 0.1 °C, 0-65536 |
| HR 109 TemprUpperLimitChg | Modbus PDF p.20 | `TemprUpperLimitChg` | lead-acid high-temperature limit for charge, 0.1 °C, 0-65536 |
| HR 106-109 | others | — | silent (no screen on any model; no EG4 or Lux manual entry; not in the Monitor Center Overview) |

The Monitor Center is silent on HR 106-109.

#### Trace evidence (12000XP, HR 106-109)

- **Modbus end:** HR getter `sub_0801d48c` reads `0x2000c8fb` / `c8fd` / `c8ff` / `c901` (settings `+0x9f/+0xa1/+0xa3/+0xa5`, u16, raw — probe `0x1234 → 0x1234`).
- **Write end:** `sub_0801f596` stores each to the same offset after the signed window checks ([limits](#writes-and-side-effects-hr-106-109)) and sets the settings-dirty flag (`0x2000db4f |= 1`), i.e. they persist.
- **HMI end:** none. No Settings or Data field renders these on the 12000XP, in lithium **or lead-acid** mode (every page crawled with
  Battery Type = Lead-Acid, set through the HMI's own Common › SET; see [battery-setup](#how-the-battery-type-is-selected)).
  No HMI function touches `+0x9f..+0xa6`, and the image holds no literal pointer into it.
- **ARM readers:** `ramxref` finds only the flash loader `sub_08012cd8`, the getter and the write handler. It doesn't resolve block
  copies such as a DSP config snapshot, so the DSP sweep is what proves them unused.

#### No DSP block carries them (12000XP)

HR 106 0 vs 10, HR 107 450 vs 500, HR 108 0 vs 10 and HR 109 350 vs 400 each store and move no byte of any DSP block. Each value was
written on its own fresh boot of ceaa-07xx, then DSP config blocks 0-11 were built and compared over the full 64-byte frame, residue
offsets included. The control, HR 21 bit 1, moves block 0 `0x2c` in the same run.

#### Conflicts (HR 106-109)

- **18kPV lower limits (HR 106, 108):** the static read of the write handler says the value is checked byte by byte (low byte ≤ 100),
  while the emulated writes accept any signed value up to 100. Not reconciled.

### HR 149-151 — lead-acid equalization

#### Labels by source (HR 149-151)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 149 EqualizationVolt | Modbus PDF p.23 | `EqualizationVolt` | cell balancing voltage, 500-590, no unit printed |
|  | 12000XP HMI | Data › Battery p1 `Vchgref:` (lead-acid equalize stage only) | the equalize-stage charge target, 0.1 V |
|  | Monitor Center: 12000XP manual §16 p.68; 6000XP manual v1.6.3 p.29 | `Equalization Voltage(V)` | lead-acid 50-59 V; set 0 for lithium in lead-acid mode |
| HR 150 EqualizationInterval | Modbus PDF p.23 | `EqualizationInterval` | equalization interval, days, 0-365 |
|  | Monitor Center: 12000XP manual §16 p.68; 6000XP manual v1.6.3 p.29 | `Equalization Period(Days)` | lead-acid 0-365 days; 0 for lithium in lead-acid mode |
| HR 151 EqualizationTime | Modbus PDF p.23 | `EqualizationTime` | equilibrium duration, hours, 0-24 |
|  | Monitor Center: 12000XP manual §16 p.68; 6000XP manual v1.6.3 p.29 | `Equalization Time(Hours)` | lead-acid 0-24 h; 0 for lithium in lead-acid mode |
| HR 149-151 | others | — | silent (no settings screen on any model; 18kPV manual, 6000XP manual v1.7.3 and the Monitor Center Overview have no equalization setting) |

| field | our description vs the Monitor Center |
|---|---|
| HR 149 EqualizationVolt | corrects: 0 (the chapters' lithium setting) is refused and the floor is 48.0 V, not 50; adds: the IR 83 link |
| HR 150 EqualizationInterval | agrees on unit and range; adds: the default and the stage-machine link |
| HR 151 EqualizationTime | agrees; adds: 0 disables, default 0 |

#### Trace evidence (12000XP, HR 149-151)

- **Modbus end:** `sub_0801d48c` HR 149/150/151 → `0x2000c8d4/d6/d8` (settings `+0x78/+0x7a/+0x7c`, u16 raw, probe `0x1234 → 0x1234`).
- **Write end:** `sub_0801f596` @`0x08021094` (HR 149: `480 ≤ v < 591`), `0x080210d8` (HR 150: `v < 366`), `0x0802110c` (HR 151: `v < 25`); else exception 3. None of the three checks the battery type. A changed value sets the settings-dirty flag, so it persists. **Side effect of HR 151:** the write also stamps today's date from the RTC block (`0x2000d850`) into settings `+0x1d` (year, u16), `+0x1f` (month) and `+0x20` (day). The only other reader of that stamp is `sub_08034158`, which also reads HR 150/151. Reading it as "equalization period counted from this date" is an inference.
- **Equalization stage machine** `sub_08034158` (lead-acid charge stages, byte `0x2000d838`: 3 = float, 4 = equalize). If HR 151 = 0, the stage is forced to float and the counters are cleared, so **HR 151 = 0 disables equalization**. Otherwise, at each date change it counts the days from the `+0x1d` date stamp to today (`sub_08016460`). Once that count is ≥ HR 150, it enters stage 4 and re-stamps the date. In stage 4 a counter steps once per 18000 counts of a sub-counter. When it reaches HR 151 the stage drops back to float. That is consistent with HR 151 in hours, but the pass rate behind "18000 = 1 h" is not measured.
- **HMI end (HR 149):** `fn_FreedWON` @`0x08035d68`..`0x08035da0` (lead-acid branch) sets the charge-voltage target `0x2000d7b4` (= IR 83 `Vchgref`, drawn by `sub_0800ded2`) from the stage byte: stage 3 → HR 144 (`+0x76`), stage 4 → **HR 149** (`+0x78`), otherwise HR 99 (`+0x74`). **Render check:** lead-acid; seed `0x2000c8d4 = 573`, HR 151 RAM = 5, stage byte = 4 → Data › Battery p1 `Vchgref: 57.3V`. The same run with stage 3 and HR 144 RAM = 531 → `Vchgref: 53.1V`.
- **Black-box (fresh boot per value, factory on the USART3 register oracle):** HR 149 0/1/479 → reject:3, 480/498/499/500/590 → accept, 591 → reject:3; HR 150 0/365 accept, 366 reject:3; HR 151 0/24 accept, 25 reject:3. Pinned in `test_leadacid_hr_write_windows`.
- **Other readers:** `tools/ramxref.py` lists only config load/save (`sub_08012cd8`, `sub_08013808`), getter, setter, the DSP-push builders `sub_08024716` / `sub_08025028`, and (HR 150/151) `sub_08034158`. It misses `fn_FreedWON`, which reads `+0x78` through a base register the tool doesn't resolve (found by disassembly, HMI end). No HMI (0x0800xxxx) code reads these words directly, and there is no literal pointer to `0x2000c8d4..d9` anywhere in the image (so no table-driven HMI row either).
- **Lead-acid screen crawl:** battery type set to lead-acid the way the HMI does it (Common › Battery Type › SET → HR 0 `0x99c0`, see [battery-setup](#how-the-battery-type-is-selected)), then every Settings tab and page (Common 1-2, Application 1-4, Charge 1-4, DisCharge 1-3, Other, Basic) and every Data tab and page rendered. No equalization row on any of them.

#### Names and terminology (HR 149-151)

The Modbus PDF's "cell balancing voltage / equilibrium duration" and the 12000XP manual's "Equalization Voltage / Period /
Time" are the same settings.

#### Conflicts (HR 149-151)

- **HR 149 range:** the factory accepts 48.0-59.0 V on the 12000XP and 6000XP. The Modbus PDF (500-590) and both manuals
  (50-59 V) put the floor at 50 V, so 48.0-49.9 V is accepted but outside every document.
- **HR 149 = 0:** the manuals say to set the three equalization values to 0 when a lithium pack runs in lead-acid mode. The
  12000XP and 6000XP refuse 0 for HR 149, so the lowest settable voltage is 48.0 V.

### HR 132-143 — BatCell params / under-frequency derate / 0.1 % power commands

#### Labels by source (HR 132-143)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 132 BatCellVoltLow | Modbus PDF p.22 | `BatCellVoltLow` | battery cell voltage lower limit, 0.1 V, 0-200 |
| HR 132 BatCellVoltHigh | Modbus PDF p.22 | `BatCellVoltHigh` | battery cell voltage upper limit, 0.1 V, 0-200 |
| HR 133 BatCellSerialNum | Modbus PDF p.23 | `BatCellSerialNum` | number of cells in series, 0-200 |
| HR 133 BatCellParaNum | Modbus PDF p.23 | `BatCellParaNum` | number of cells in parallel, 0-200 |
| HR 134 UVFDerateStartPoint | Modbus PDF p.23 | `UVFDerateStartPoint` | under-frequency load-reduction start point, 0.01 Hz, 4500-5000 |
| HR 135 UVFDerateEndPoint | Modbus PDF p.23 | `UVFDerateEndPoint` | under-frequency derating end point, 0.01 Hz, 4500-5000 |
| HR 136 OVFDerateRatio | Modbus PDF p.23 | `OVFDerateRatio` | load-shedding slope, %Pm/Hz, 1-100 (described as under-frequency) |
| HR 137 SpecLoadCompensate | Modbus PDF p.23 | `SpecLoadCompensate` | maximum compensation for a specific load, W, 0-65535 |
| HR 138 ChargePowerPercentCMD | Modbus PDF p.23 | `ChargePowerPercentCMD` | charging power percentage, 0.1 %, 0-1000 |
| HR 139 DischgPowerPercentCMD | Modbus PDF p.23 | `DischgPowerPercentCMD` | discharge power percentage, 0.1 %, 0-1000 |
| HR 140 ACChgPowerCMD | Modbus PDF p.23 | `ACChgPowerCMD` | AC charge percentage, 0.1 %, 0-1000 |
| HR 141 ChgFirstPowerCMD | Modbus PDF p.23 | `ChgFirstPowerCMD` | charge-priority percentage, 0.1 %, 0-1000 |
| HR 142 ForcedDischgPowerCMD | Modbus PDF p.23 | `ForcedDischgPowerCMD` | forced-discharge percentage, 0.1 %, 0-1000 |
| HR 143 ActivePowerPercentCMD | Modbus PDF p.23 | `ActivePowerPercentCMD` | inverter active-power percentage, 0.1 %, 0-1000 |
| HR 132-137 | others | — | silent (no screen on any model; no EG4 or Lux manual entry; not in the Monitor Center Overview) |

| field | our description vs the Monitor Center |
|---|---|
| HR 138 ChargePowerPercentCMD | — |
| HR 139 DischgPowerPercentCMD | — |
| HR 140 ACChgPowerCMD | — |
| HR 141 ChgFirstPowerCMD | — |
| HR 142 ForcedDischgPowerCMD | — |
| HR 143 ActivePowerPercentCMD | — |

The Monitor Center is silent on: HR 132 BatCellVoltLow, HR 132 BatCellVoltHigh, HR 133 BatCellSerialNum, HR 133 BatCellParaNum, HR 134 UVFDerateStartPoint, HR 135 UVFDerateEndPoint, HR 136 OVFDerateRatio, HR 137 SpecLoadCompensate.

#### Trace evidence (12000XP, HR 132-143)

- **Modbus end:** HR getter `sub_0801d48c` @0x0801dc12 (HR 133): `ldr [0x2000cd5c+0x7c]`, keeps bits 8-31, ORs the low byte, returns u16 → the low halfword of `0x2000cdd8`. HR 176's case @0x0801dce0 returns the same word `>> 16`. All other registers in 132-143 read no RAM.
- **HMI end:** none. The HMI functions that write `0x2000cdd8` (`sub_080085e0`, `sub_0800a898`) only touch bits 16-31 (HR 176's half).

#### Names and terminology (HR 132-143)

- **HR 138-143** may be 0.1 % versions of HR 60 / 64-66 / 74 / 82. That is our inference from the names; the Modbus PDF doesn't
  say so, and it can't be checked because no model serves them.
- **HR 132 and HR 133:** the Modbus PDF lists two fields each without stating which is the low byte.

#### Conflicts (HR 132-143)

- **HR 136:** the Modbus PDF's name `OVFDerateRatio` says over-frequency, but its description says under-frequency, and it sits
  after the under-frequency start/end points. Unresolved.

### HR 204 — lead-acid battery capacity

#### Labels by source (HR 204)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 204 BatCapacityMirror | 12000XP HMI | `Lead-acid Capacity:` Common p1 (writes it, as HR 147); `BatCapacity` Data › Battery p2 (renders it) | battery capacity |
|  | 12000XP manual p.66 (§16, Monitor Center chapter) | `Lead-acid Capacity` | total capacity of a lead-acid bank; no unit |
|  | 18kPV LCD | `Lead capacity(Ah)` Advanced (p43-p45) | editable, Ah |
|  | 18kPV manual p.50 (+ p.50 figure) | `Battery type` | with lead-acid selected, enter the battery capacity |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Lead Capacity (Ah)` | capacity of the lead-acid battery |
|  | 6000XP LCD | setting 03 custom-capacity view | shows the value in Ah (`87`/`456`/`1.23`) |
|  | 6000XP manual p.40 setting 3 | `Battery Capacity (Ah)` | step 2 of lead-acid setup: enter the capacity |
|  | Lux LXP-LB-US 12K manual p.36 (18kPV) | `Battery type` | with lead-acid selected, enter the capacity |
|  | Monitor Center Overview p.19, p.37 | `Battery Type` | for batteries without communications, choose a battery capacity |
|  | Monitor Center: 18kPV manual v2.4.2 p.47; 6000XP manual v1.1.7 p.20, v1.6.3 p.27 | `Lead-acid Capacity` | total capacity of the lead-acid bank |

| field | our description vs the Monitor Center |
|---|---|
| HR 204 BatCapacityMirror | adds: it mirrors HR 147 on two models; the per-model ranges |

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

### HR 227-228 — system charge limit

#### Labels by source (HR 227-228)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 227 SystemChargeSOCLimit | 12000XP HMI | `System Charge SOC Limit:` Charge p1 | 1 %, boot `101%` |
|  | 6000XP LCD | setting 36 `batChg`, second view, area 3 | shows the % value |
|  | Monitor Center Overview p.21, p.37 | `System Charge SOC Limit(%)` | the SOC the battery is never charged past; a whole-system cap |
| HR 228 SystemChargeVoltLimit | 12000XP HMI | `System Charge Volt Limit:` Charge p1 | 0.1 V, boot `59.5V` |
|  | 6000XP LCD | setting 36 `batChg`, first view, area 3 | shows register × 0.1 V |
|  | Monitor Center Overview p.21, p.37 | `System Charge Volt Limit(V)` | the voltage the battery is never charged past; a whole-system cap |

| field | our description vs the Monitor Center |
|---|---|
| HR 227 SystemChargeSOCLimit | adds: the 101 = off sentinel and range |
| HR 228 SystemChargeVoltLimit | adds: unit, range and default |

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

#### Trace evidence (12000XP, HR 227-228)

- **Modbus end (bit-walks of `sub_0801d48c`):** each RAM bit of the sources above maps to the stated register bit; byte-wide sources fill bits 0-7; HR 226 takes `0x2000c87f` bits 16-31 and ORs `0x2000d192` bit 0 into bit 15; HR 227 = `0x2000cddc` bits 16-23; HR 237/253/254 = bytes 3/1/0 of `0x2000cdc8`.
- **HMI end:** Settings field table `0x200008d0` (122 entries × 0x1c; label pointer `+8`, value drawer `+0xc`; labels assigned by `sub_0800593e`). Drawers: 46 `System Charge Volt Limit` `sub_08009af4` (`0x2000cddc` u16, 400-595, fmt 6); 47 `System Charge SOC Limit` `sub_08009b54` (`>>16 & 0xff`, 10-101); 58 `Recovery Threshold SOC` `sub_0800a370` (`ubfx 0x2000cdc8, #8, #8`, 2-100); 59 `Recovery Threshold Volt` `sub_0800a3c4` (byte 0, 10-250, fmt 6); 102 `Gen Cool Time` `sub_08008650` (`>> 24`, 0-999, fmt 0x17); 15 `Buzzer On ExCfg Enable` `sub_080085c2` (`(w << 8) >> 24` = bits 16-23); 108 `Gen Quick Charge Start` `sub_0800909a` (`0x2000d0e4+0xae` = `0x2000d192`); 32 `Grid CT Connection` `sub_08008090` (`0x2000c87f` bit 18); 39 `N-PE Connect (Inner)` `sub_08008854` (bit 20); 25-28 Fan4/Fan5 (`0x2000c87d`/`0x2000c87e`); 23/24 Fan3 (`0x2000c885`). Fan3's entries are drawn by no page: the Other page `sub_0800d5dc` draws ids 0x11, 0x14/0x13, 0x16/0x15, 0x1a/0x19, 0x1c/0x1b without branching, and no `sub_08010760` call site passes 0x17/0x18 (details in [temperatures-fans](temperatures-fans.md#trace-evidence-12000xp-hr-178)).
- <a id="render-checks"></a>**Render checks** (factory HMI in the emulator, RAM seeded after boot):
  - Charge p1: `0x2000cddc = (87<<16)|573` → `System Charge Volt Limit: 57.3V`, `System Charge SOC Limit: 87%`.
  - Common p2: `0x2000cdc8 = (42<<24)|(1<<16)|(33<<8)|27` → `Buzzer On ExCfg Enable: ✓`; Charge p3 → `Gen Cool Time: 4.2Min`.
  - Charge p3: `0x2000d192 = 1` → `Gen Quick Charge Start: ✓`.
  - Application p1/p3: `0x2000c881 = 0x14` (HR 226 b2, b4) → `N-PE Connect (Inner): ✓`, `Grid CT Connection: ✓`.
  - Other: `0x58` → `Fan4 ☐ 44%`, `0x6f` → `Fan5 ✓ 55%`, `(33<<1)|1` → ✓ 33 %, `(22<<1)` → ☐ 22 %; plus all five fans seeded at once (`0x2000c885 = 0x43`, `0x2000c87d = 0x58`, `0x2000c87e = 0x6f`) → `Fan4 ☐ 44%`, `Fan5 ✓ 55%`, and Fan3's 33 % on no screen.
  - DisCharge p1-p3, **Volt mode** (`0x2000c88f = 0x80`): `0x2000c8da = 455` → `Battery Warning Volt: 45.5V` (HR 162); `0x2000c8de = 410` → `Discharge Cut-off Volt: 41.0V` (HR 100); `0x2000c903 = 467` → `On Grid EOD Volt: 46.7V` (HR 169); `0x2000cdc8` byte 0 = 27 → `Recovery Threshold Volt: 2.7V`.
  - DisCharge **SOC mode**: seeded renders did not reach the page in the harness (the route landed on the Other page content three times — a harness gap, see provenance.md › Harness limits). The SOC fields rest on the drawer trace plus the unseeded crawl, which shows exactly the getter's boot values: `Battery Warning SOC 20%` (HR 164), `Recovery Threshold SOC 10%` (HR 253).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **HR 227 and 228 on the 6000XP (factory):** [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py) (`make test-regressions`) `test_charge_limit_by_voltage_is_kept`: App `0D` and `10` keep only the low byte of HR 228.

### HR 147-148 — battery capacity / nominal voltage

- **Flash persistence (T03):** HR 147 (BatCapacity) is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../../tests/test_arm_sim.py)). HR 148 (BatNominalVolt) is not pinned — no test yet.
- **Write windows / battery type (factory oracle):** [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py)
  `test_leadacid_hr_write_windows` pins HR 147 (0 refused; 1, 10001, 0xffff accepted) and
  HR 148 (400-590). `test_battery_type_write_loads_leadacid_defaults` pins the HR 0
  lead-acid write and the defaults it loads (HR 147 → 350, HR 99 → 564, HR 120 → 0, HR 148 unchanged).
  Not yet tested: the HMI SET path (manual render only, above) and IR 97 = HR 147 in lead-acid mode.

### HR 99-102, 144 — lead-acid charge/discharge

- **HR 99 above 58.4 V, 12000XP (factory):** [`test_dsp_grid_factory_only.py`](../../../../tests/test_dsp_grid_factory_only.py) `test_factory_quirk_no_lead_acid_charging_above_58_4V`: the DSP forbids charging (IR 14 bit 12).
- **HR 102 in the DSP's fast loop, 12000XP on grid:** [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py)
  `test_discharge_limit_holds_on_grid`: at 30 and 60 A the battery converter backs off above the limit; with DSP 0x05 it doesn't. **Factory images only.**
- **HR 101 all the way to the DSP:** [`test_dsp_link_factory_only.py`](../../../../tests/test_dsp_link_factory_only.py) `test_setting_reaches_a_dsp_variable`, with the 12000XP factory ARM and DSP both running.
- **HR 101 (ChargeCurr):** write/read-back [`test_arm_sim.py`](../../../../tests/test_arm_sim.py) `test_modbus_charge_current_write_read`; flash persistence `test_settings_persist_across_cold_boot`; cross-image persistence [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py); HMI edit [`test_hmi.c`](../../../../tests/test_hmi.c) (`HR_CHARGE_CURR`).
- **Write validation (T04):** [`test_settings_validate.py`](../../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../../tests/settings_contract.py) — HR 101 `141` (> spec max 140) is **accepted** (cold default also reads `250`): the factory enforces no upper bound ([`docs/31`](../../../31-factory-quirks.md) Q6, replicated for parity). Host [`test_settings_validate.c`](../../../../tests/test_settings_validate.c).
- **HR 99 (ChargeVoltRef):** exercised as the BMS charge-V ceiling (T11a) — `IR 83 = min(0x351, HR 99)`: factory-oracled sim test [`test_arm_sim.py`](../../../../tests/test_arm_sim.py) `test_bms_charge_volt_ref_clamps_to_setting` (+ the two `*telemetry*` tests for the pass-through branch), and the pure-function boundary sweep [`test_bms_limits.c`](../../../../tests/test_bms_limits.c).
- **DSP config-push grid-charge slot (T10):** the per-block filler packs these into the ARM→DSP config frame — HR 101 (ChargeCurr)→block 6 @0x17, HR 102 (DischgCurr)→block 6 @0x1b (both A→0.1 A, ×10), HR 99 (ChargeVoltRef)→block 6 @0x25 (0.1 V). Differentially verified ours==factory in [`test_dsp_push.py`](../../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH` in [`dsppush_contract.py`](../../../../tests/dsppush_contract.py)); see [block-03_06-gridcharge-slots.md](../../ARM-USART3-DSP/block-03_06-gridcharge-slots.md).
- **HR 100 (CutVolt) write validation (T24/T24b):** the whole-HR sweep
  ([`test_wrsem_sweep.py`](../../../../tests/test_wrsem_sweep.py) /
  [`wrsem_expected.py`](../../../../tests/wrsem_expected.py)) found the factory enforces
  `400-499` (rejects the spec's 500); ours replicates it (host boundaries in
  [`test_settings_validate.c`](../../../../tests/test_settings_validate.c)). HR 99 is
  validated one-sided (accepts below 500, max 590 — see the sweep). **DSP push
  (T25/T10):** HR 100 also lands in config-frame **block 0 @0x21** (BE16, 0.1 V) —
  the byte the old block-0 map read as a constant `0x01a4`=420 is really this
  setting's default; ours emits it (`GRID_PUSH`, locked in `test_dsp_config.c`).
- **HR 144 (FloatVolt):** the factory rejects *every* probed value in the bare-boot
  state (docs/31 Q11). The precondition is now known: lead-acid battery type, plus
  48.0 V ≤ v ≤ min(HR 99, 58.0 V). The factory side is pinned in
  [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py)
  `test_leadacid_hr_write_windows`; the HR 99 / HR 120 lead-acid defaults are pinned in
  `test_battery_type_write_loads_leadacid_defaults`. Ours is still permissive, a recorded
  `OURS_DEVIATIONS` entry. It can now be made to match, but that needs the battery-type
  field (HR 0) in ours.

### HR 106-109 — lead-acid temperature limits

- **Flash persistence (T03):** HR 107 (`+0xa1`) and HR 109 (`+0xa5`) are pinned in the
  shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py))
  and round-trip **cross-image** in [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py)
  (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`).
- **Whole-surface parity (T23):** HR 106-109 are read on both images and diffed in
  [`test_regsweep.py`](../../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../../tests/regsweep_expected.py): HR 106 is a tracked
  **known-diff: no-default** (ours boots 0), HR 107-109 match once seeded. Adding HR
  106/108 to the persistence map is the follow-on that closes the lower-limit defaults gap.
- **Write windows (factory oracle):** [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py)
  `test_leadacid_hr_write_windows` pins the signed windows above (HR 106/108 ≤ +10.0 °C
  incl. negatives; HR 107/109 30.0-3276.7 °C), each on a fresh boot.
  `test_battery_type_write_loads_leadacid_defaults` checks that a battery-type change leaves
  all four alone. Not yet tested: our validator against these windows.

### HR 149-151 — lead-acid equalization

- **Flash persistence (T03):** HR 151 (EqualizationTime, `+0x7c`) is pinned in the
  shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py))
  and round-trips **cross-image** in [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py)
  (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`).
- **Whole-surface parity (T23):** HR 149-151 are read on both images and diffed in
  [`test_regsweep.py`](../../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../../tests/regsweep_expected.py): HR 149/150 are tracked
  **known-diff: no-default** (ours boots 0), HR 151 round-trips. Adding HR 149/150 to
  the persistence map closes the remaining equalization defaults gap.
- **Write windows (factory oracle):** [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py)
  `test_leadacid_hr_write_windows` pins HR 149 480-590 (0 and 479 refused), HR 150 0-365
  and HR 151 0-24, each on a fresh boot. `test_battery_type_write_loads_leadacid_defaults`
  checks that switching to lead-acid leaves HR 149-151 untouched. Not yet tested: our
  validator against these windows, and the HR 151 date stamp.

### HR 132-143 — BatCell params / under-frequency derate / 0.1 % power commands

- **Whole-surface parity (T23):** HR 132-143 are read on both images and diffed in
  [`test_regsweep.py`](../../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../../tests/regsweep_expected.py): HR 133 is a tracked
  **known-diff: no-default**, the rest **match** at 0. Focused vectors (HR 133
  persistence; the hi-res power commands vs their coarse twins) are hand-offs to T03 /
  the power-command work.

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): HR 227 and 228 on the 18kPV went from medium to high, and on the 6000XP they are high on evidence, so the
  user override is retired. HR 227 on the XR 60 went from low to high.
- 2026-12, the [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12) was narrowed (owner decision): the Overview is background only, and a page fetched for a
  model counts like its manual. HR 227 and 228 went from high to medium on the 6000XP (then back to high by user override) and from low to medium on the 18kPV.

### HR 147-148 — battery capacity / nominal voltage

- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 148 on the 6000XP went from medium to n/a (unused).
- 2026-12: the 12000XP `Lead-acid Capacity` row was described as a free number widget at `0x20001318` that SET copied into HR 147. It is an index in HR 0 bits 10-14.
- 12000XP: HR 147's unit was rated medium ("manual gives none") before the p.49 figure's Ah was counted.
- Data › Battery `BatCapacity` (IR 97) was said to be always BMS-reported. In lead-acid mode it is HR 147.
- The Common p1 field's `350Ah` after a seeded `c8cc` was put down to a stale staging buffer. The "draw stopped" runs were a harness bug, now fixed in `tools/arm_sim.py` (an exception taken inside a Thumb IT block; see docs/28).

### HR 99-102, 144 — lead-acid charge/discharge

- 2026-12: HR 144's "rejects every value" on the 12000XP (docs/31 Q11) is explained: the unit was booted with a lithium battery
  type.
- 12000XP HR 101 and 102: the Modbus PDF's 0-140 A was once counted as a conflict; it is only noted.
- 2026-12: the GridBOSS section was added.

### HR 106-109 — lead-acid temperature limits

- 2026-12, [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): HR 106-109 went from medium (unit and sign; the
  12000XP name was low) to n/a (unused) on the 12000XP and 6000XP.
- HR 109's settings offset is `+0xa5` (T03 probe); docs/23 had `+0xa4`.
- HR 108 was first listed as a visible defaults gap in ours like HR 106. The factory boots it at 0, as ours does.
- The intro first said the inverter inhibits charge or discharge outside the window. No trace shows that on any model.
- 2026-12: the GridBOSS section was added.

### HR 149-151 — lead-acid equalization

- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 150, HR 151 on the 12000XP went from medium to high.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 149, HR 150, HR 151 on the 6000XP went from medium to high.
- HR 151 was once listed here in minutes. No source supports that: the Modbus PDF and the 12000XP manual both say hours.

### HR 132-143 — BatCell params / under-frequency derate / 0.1 % power commands

- HR 132-143 were first described differently here, then matched to the Modbus PDF p.22-23: HR 132-133 are cell parameters,
  HR 134-136 the under-frequency derate, HR 137 the load-compensation cap and HR 138-143 power commands. HR 138-143 had been
  listed as higher-resolution variants of HR 60 / 64-66 / 74 / 82, which is only an inference from the names.
- 12000XP: HR 132 and HR 134-143 were once called "default-off settings" or "idle commands". They have no backing field.
- 18kPV: HR 133's write range was first given as roughly 3-198 per byte, from a 3-step sample. The full scan shows 1-200.
- 2026-12: the GridBOSS section was added.

### HR 227-228 — system charge limit

- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 227, HR 228, HR 237 on the 12000XP went from medium to high.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 228 on the 18kPV went from medium to high.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): HR 226 b4, HR 227, HR 228, HR 253, HR 254 on the 6000XP went from medium to high.
- 2026-12, **corrected:** HR 228 on the 18kPV went from high to low. Its medium rested on "firmware
  bounds + Modbus PDF", but the PDF has no row for it, so the Monitor Center rule had no medium to raise.
