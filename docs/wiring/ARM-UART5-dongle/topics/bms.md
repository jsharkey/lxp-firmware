# BMS data

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP IR 90, 94; 18kPV IR 83, 96-97, 105-106; 6000XP IR 81-106; XR 60 IR 81-106.

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 81 | MaxChgCurr | all | Battery charge-current limit | The most current the battery may be charged with. **12000XP:** A working value: it moves slowly toward the BMS's limit and drops as the battery nears full. Lead-acid: from HR 101. **6000XP:** A working value: it moves slowly toward the BMS's limit and drops as the battery nears full. | HMI trace |
| IR 82 | MaxDischgCurr | all | Battery discharge-current limit | The most current the battery may deliver. **12000XP:** A working value: it moves slowly toward the BMS's limit. Lead-acid: from HR 102. **6000XP:** A working value: it moves slowly toward the BMS's limit. | HMI trace |
| IR 83 | ChargeVoltRef | all | Working charge voltage | The voltage the battery is charged to. **12000XP:** The lower of the BMS's limit and HR 99. Lead-acid: HR 99, 144 or 149, by charge stage. **18kPV:** From App 0x26, with lead-acid: the charge voltage in use. **6000XP:** The lower of the BMS's limit and HR 99. | HMI trace |
| IR 84 | DischgCutVolt | all | Discharge cut-off voltage | The voltage at which discharging stops, as the BMS reports it. **12000XP:** Only some battery protocols fill it in; it reads 0 with the others, EG4-LL included. Lead-acid: always 30.0 V. **18kPV:** Battery brands 2, 8, 14, 17 and 20 on CAN, and EG4's own protocol on RS485, never send it: it then reads 40.0 V, the App's default, or the last battery's value. **6000XP:** Only some battery protocols fill it in; it reads 0 with the others, EG4-LL included. **XR 60:** Filled in for battery brands 0, 1, 3, 5, 6, 18, 19 and 21; 0 with the others. | HMI trace |
| IR 85 | BatStatus0_BMS | all | BMS status 0 | A status word that the Modbus PDF gives to the BMS. **12000XP:** Alarm bytes from the battery, only for some battery brands. They read 0 with EG4 batteries. **18kPV:** Alarm bytes from the battery, only for some battery brands (Pylontech-type on RS485, codes 20 and 21 on CAN). They read 0 with EG4 and Lux batteries. **6000XP:** Alarm bytes from the battery, only for some battery brands. They read 0 with EG4 batteries. **XR 60:** Alarm bytes from the battery, only for some battery brands (codes 20, 21 and 28). They read 0 with EG4 and Lux batteries. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 86 | BatStatus1_BMS | all | BMS status 1 | A status word that the Modbus PDF gives to the BMS. **12000XP:** Alarm bytes from the battery, only for some battery brands. They read 0 with EG4 batteries. **18kPV:** Alarm bytes from the battery, only for some battery brands (Pylontech-type on RS485, codes 20 and 21 on CAN). They read 0 with EG4 and Lux batteries. **6000XP:** Alarm bytes from the battery, only for some battery brands. They read 0 with EG4 batteries. **XR 60:** Alarm bytes from the battery, only for some battery brands (codes 20, 21 and 28). They read 0 with EG4 and Lux batteries. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 87 | BatStatus2_BMS | all | BMS charge and discharge permits | What the battery allows the inverter to do. The Modbus PDF only calls it BMS status 2. **12000XP:** High byte: what the battery allows (0x80 charging, 0x40 discharging, 0x30 empty, asks for a forced charge; over RS485 the bits differ). Low byte: the App's own summary, before its last limits. EG4's site takes its BMS Charge and Discharge from IR 95, not from here. **18kPV:** Alarm bytes from the battery, only for some battery brands (Pylontech-type on RS485, codes 20 and 21 on CAN). They read 0 with EG4 and Lux batteries. **6000XP:** High byte: what the battery allows (0x80 charging, 0x40 discharging, 0x30 empty, asks for a forced charge; over RS485 the bits differ). Low byte: the App's own summary, before its last limits. Older Apps than 0x10 put the battery's raw byte there. EG4's site takes its BMS Charge and Discharge from IR 95, not from here. **XR 60:** Alarm bytes from the battery, only for some battery brands (codes 20, 21 and 28). They read 0 with EG4 and Lux batteries. | black-box test |
| IR 88 | BatStatus3_BMS | all | BMS protection bits (copy) | The Modbus PDF only calls it BMS status 3. On some models it follows FaultCode_BMS (IR 99), on others it holds alarm bits of some battery brands only. **12000XP:** Battery protections. Bit 2 undervoltage, 3 too hot, 4 too cold, 7 discharge current too high, 8 charge current too high, 11 battery fault. The first alarm is held for a while; IR 99 is the live value. **18kPV:** Alarm bytes from the battery, only for some battery brands (Pylontech-type on RS485, codes 20 and 21 on CAN). They read 0 with EG4 and Lux batteries. **6000XP:** Battery protections. Bit 2 undervoltage, 3 too hot, 4 too cold, 7 discharge current too high, 8 charge current too high, 11 battery fault. The first alarm is held for a while; IR 99 is the live value. **XR 60:** Alarm bytes from the battery, only for some battery brands (codes 20, 21 and 28). They read 0 with EG4 and Lux batteries. | black-box test |
| IR 89 | BatStatus4_BMS | all | BMS alarm bits (copy) | The Modbus PDF only calls it BMS status 4. On some models it follows WarningCode_BMS (IR 100), on others it holds alarm bits of some battery brands only. **12000XP:** Battery warnings. Bit 1 overvoltage, 2 undervoltage, 3 hot, 4 cold, 7 discharge current high, 8 charge current high. The first warning is held for a while; IR 100 is the live value. **18kPV:** Alarm bytes from the battery, only for some battery brands (Pylontech-type on RS485, codes 20 and 21 on CAN). They read 0 with EG4 and Lux batteries. **6000XP:** Battery warnings. Bit 1 overvoltage, 2 undervoltage, 3 hot, 4 cold, 7 discharge current high, 8 charge current high. The first warning is held for a while; IR 100 is the live value. **XR 60:** Alarm bytes from the battery, only for some battery brands (codes 20, 21 and 28). They read 0 with EG4 and Lux batteries. | black-box test |
| IR 90-91 | DspStatus1 | 12000XP, 6000XP | DSP state bits | State bits of the inverter's own DSP. The first register: bit 0 charging from AC, bit 1 fault, bit 4 grid good, bits 6-7 AC source (1 grid, 2 generator), bit 12 off-grid output allowed, bits 13-14 AC relay (0 open, 1 on grid, 2 on generator), bit 15 generator good. The second: bit 3 battery converter running, bit 11 running allowed, bits 12-13 inverter stage (0 off, 1 starting, 2 running), bit 15 no output lockout. The Modbus PDF calls them BMS status 5 and 6, which is wrong. The high word comes first. **12000XP:** Matches what two real units showed. **6000XP:** The same bits as on the 12000XP. | firmware trace |
| IR 90 | BatStatus5_BMS | 18kPV, XR 60 | BMS status 5 | A status word that the Modbus PDF gives to the BMS. **18kPV:** What the battery allows. Over CAN: bit 7 charging allowed, bit 6 discharging allowed, bits 5 and 4 the battery is empty and asks for a forced charge; normal is 0xC0. Over RS485 the bits differ: 0 charging allowed, 1 discharging allowed, 2 forced charge, 3 full. **XR 60:** What the battery allows. Over CAN: bit 7 charging allowed, bit 6 discharging allowed, bits 5 and 4 the battery is empty and asks for a forced charge; normal is 0xC0. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 91 | BatStatus6_BMS | 18kPV, XR 60 | BMS status 6 | A status word that the Modbus PDF gives to the BMS. **18kPV:** Battery protections, first byte. Bit 2 undervoltage, 3 too hot, 4 too cold, 7 discharge current too high. Same as the low byte of IR 99. **XR 60:** Battery protections, first byte. Bit 2 undervoltage, 3 too hot, 4 too cold, 7 discharge current too high. Same as the low byte of IR 99. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 92-93 | DspStatus2 | 12000XP, 6000XP | DSP grid check bits | The DSP's own checks of the AC inputs. The first register: bits 6 and 7 grid and generator relay check failed, bits 8 and 9 relay check done and passed, kept only on-grid. The second: bits 0 and 1 grid voltage and frequency out of range, bit 5 grid voltage present, bit 11 set only off-grid. The Modbus PDF calls them BMS status 7 and 8, which is wrong. The high word comes first. **12000XP:** Matches what two real units showed. **6000XP:** The same bits as on the 12000XP. | firmware trace |
| IR 92 | BatStatus7_BMS | 18kPV, XR 60 | BMS status 7 | A status word that the Modbus PDF gives to the BMS. **18kPV:** Battery protections, second byte. Bit 0 charge current too high, bit 3 battery fault. Same as the high byte of IR 99. **XR 60:** Battery protections, second byte. Bit 0 charge current too high, bit 3 battery fault. Same as the high byte of IR 99. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 93 | BatStatus8_BMS | 18kPV, XR 60 | BMS status 8 | A status word that the Modbus PDF gives to the BMS. **18kPV:** Battery warnings, first byte. Bit 1 overvoltage, 2 undervoltage, 3 hot, 4 cold, 7 discharge current high. Same as the low byte of IR 100. **XR 60:** Battery warnings, first byte. Bit 1 overvoltage, 2 undervoltage, 3 hot, 4 cold, 7 discharge current high. Same as the low byte of IR 100. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 94 | AppRequest | 12000XP, 6000XP | Requests to the DSP | What the App asks of the DSP, echoed back by it. Bit 0 run, bit 3 AC charging, bit 4 AC First window, bit 12 AC charge window, even when not charging, bit 13 generator charging. The Modbus PDF calls it BMS status 9, which is wrong. **12000XP:** Bits 3 and 12 match what two real units showed. **6000XP:** The same bits as on the 12000XP, except bits 5, 6, 10 and 11. | firmware trace |
| IR 94 | BatStatus9_BMS | 18kPV, XR 60 | BMS status 9 | A status word that the Modbus PDF gives to the BMS. **18kPV:** Battery warnings, second byte. Bit 0 charge current high. Same as the high byte of IR 100. **XR 60:** Battery warnings, second byte. Bit 0 charge current high. Same as the high byte of IR 100. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 95 | BatStatus_INV | 12000XP, 18kPV, XR 60 | Battery state | The inverter's own summary of the battery state, as bits. Bit 0: charging allowed; Bit 1: discharging allowed; Bit 4: the battery asks for a forced charge. **12000XP:** The inverter also clears bit 0 itself, for example when the battery is full. Lead-acid: 3. | HMI trace |
| IR 95 b0, 2-3, 5-15 | BatStatus_INV | 6000XP | Battery state | The inverter's own summary of the battery state, as bits. Bit 0: charging allowed; Bit 1: discharging allowed; Bit 4: the battery asks for a forced charge. **6000XP:** Bit 0 also needs SOC below 100 and the system charge limits (HR 227, 228) not reached. App 0x12 keeps it off until the first DSP battery reading and applies the limits at once. App 0x15 does both as the 12000XP does. | HMI trace |
| IR 95 b1, 4 | BatStatus_INV | 6000XP | Battery state | The inverter's own summary of the battery state, as bits. Bit 0: charging allowed; Bit 1: discharging allowed; Bit 4: the battery asks for a forced charge. **6000XP:** The same as on the 12000XP in every run. | HMI trace |
| IR 96 | BatParallelNum | all | Battery packs in parallel | How many packs the BMS reports in parallel. **12000XP:** From the battery's CAN frame 0x359. **18kPV:** From the battery's CAN frame 0x359. 0 with brand codes 5, 14, 17, 20 and 21. **XR 60:** From the battery's CAN frame 0x359. 0 with brand codes 3, 5, 14, 17, 20 and 21; a real unit uses 3. | black-box test |
| IR 97 | BatCapacity | all | Battery capacity | Capacity of the whole battery bank. **12000XP:** Lead-acid: the HR 147 setting. **18kPV:** Only from the BMS. With lead-acid it isn't HR 204: it is 0, or the last lithium battery's value until a restart. **6000XP:** Lead-acid: the HR 147 setting. No battery: 0. | HMI trace |
| IR 98 | BatCurrent_BMS | all | Battery current (BMS) | Battery current as the BMS reports it. Positive is charging. The Modbus PDF's 0.01 A is wrong. **12000XP:** Reads 0 with battery brands 7, 12, 14 and 23. With brands 9 and 20 (RS485) a discharge current reads as a charge of about 650 A. **18kPV:** Reads 0 with battery brand 20. With brands 2 and 8 on RS485 it is ten times what a 12000XP reads from the same battery; IR 81 and 82 too. **6000XP:** Reads 0 with battery brands 7, 12, 14 and 23. With brands 9 and 20 (RS485) a discharge current reads as a charge of about 650 A. **XR 60:** Reads 0 with battery brand 20. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 99 | FaultCode_BMS | all | BMS fault bits | The BMS's own fault and protection bits, passed on raw. Screens call it BMSEvent1. **12000XP:** The protection bits of the battery's 0x359 frame. **XR 60:** The protection bits of the battery's 0x359 frame. | HMI trace |
| IR 100 | WarningCode_BMS | all | BMS warning bits | The BMS's own warning and alarm bits, passed on raw. Screens call it BMSEvent2. **12000XP:** The alarm bits of the battery's 0x359 frame. **XR 60:** The alarm bits of the battery's 0x359 frame. | HMI trace |
| IR 101 | MaxCellVolt_BMS | all | Highest cell voltage | Highest cell voltage in the battery bank. | HMI trace |
| IR 102 | MinCellVolt_BMS | all | Lowest cell voltage | Lowest cell voltage in the battery bank. | HMI trace |
| IR 103 | MaxCellTemp_BMS | all | Highest cell temperature | Highest cell temperature in the battery bank. | HMI trace |
| IR 104 | MinCellTemp_BMS | all | Lowest cell temperature | Lowest cell temperature in the battery bank. | HMI trace |
| IR 105 | Vbat2 | 6000XP | Battery voltage, second reading | A second measurement of the battery voltage. Compare IR 107. The name is ours. | firmware trace |
| IR 105 | BMSFWUpdateState | XR 60 | BMS firmware update state | Status flags. Bits 0-1 are the battery firmware update: 1 running, 2 done, 3 failed. **XR 60:** The same layout as on the 18kPV, read in the code only. A real unit reads 1 all the time, so 1 doesn't prove that an update is running. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 105 b0-1 | BMSFWUpdateState | 12000XP, 18kPV | BMS firmware update state | Status flags. Bits 0-1 are the battery firmware update: 1 running, 2 done, 3 failed. **18kPV:** One update-state byte before App 0x13. **12000XP:** Always 0. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 105 b2-15 | GeneratorFanFlags | 12000XP, 18kPV | Generator and fan flags | Bit 2: the generator charges the battery. Bit 3: the generator start contact is closed. Bit 4: the flash type. Bits 8-11: fan 1-4 doesn't turn. Bits 12-15: fan 1-4 turns while it should be off. The name is ours. **18kPV:** Bit 5, from App 0x2A: the inverter is changing over to or from the grid. **12000XP:** Always 0. | firmware trace |
| IR 106 | CycleCnt_BMS | all | Battery cycle count | Charge and discharge cycles, from the BMS. **12000XP:** The highest count of all packs. **18kPV:** From App 0x13. Before, it is packed status bits. | HMI trace |

<!-- End of the generated part. -->

`models` says where a row applies; a register with two meanings has two rows ([rules](../provenance.md#registers-whose-meaning-differs)).

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 81-105 there are [lifetime energy counters](gridboss-energy.md).
- **Scales to get right:** IR 81/82 are 0.1 A on the 12000XP and 18kPV screens, not the Modbus PDF's 0.01 A. IR 98 is 0.1 A
  [too](#ir-98-is-01-a). IR 101/102 are mV, so show 3 decimals.
- **Signed (s16):** IR 98 (current), IR 103 and 104 (cell temperatures).
- **IR 83 is the working value on the 12000XP and 6000XP,** `min(BMS limit, HR 99)`, not the raw BMS recommendation.
- **Meaning by model,** where it differs:

  | | 12000XP | 18kPV | 6000XP | XR 60 |
  |---|---|---|---|---|
  | IR 90-94 | DSP state and App requests | battery bytes, by brand | as on the 12000XP | battery bytes, by brand |
  | IR 105 | DSP word ÷ 10, always 0 | status flags; bits 0-1 battery update | DSP word ÷ 10, probably a battery-side voltage | as on the 18kPV |
- ⚠️ **XR 60 App `0x07`:** with battery brands 0, 2, 6, 8 and 18, a BMS silence of about a minute freezes the last limits until
  a reboot ([docs/31 Q59](../../../31-factory-quirks.md)).
- ⚠️ **18kPV and XR 60, battery brand 5:** a lost BMS is never noticed ([docs/31 Q70](../../../31-factory-quirks.md)).
- **"BMS status" is mostly a wrong label:** on the 12000XP IR 85-89 come from the battery (IR 85/86 only with some brands) and IR 90-94 are
  [state words of the inverter's own DSP](../../../71-xp-status-words.md). The 18kPV fills IR 85-95 [from the battery's messages](#ir-85-95-on-the-18kpv).
- **What each bit means** with an EG4 battery: [docs/72](../../../72-battery-status-words.md). CAN and RS485 number the permit bits differently.
- **IR 105 isn't the BMS-update state** the Modbus PDF describes on the 12000XP and 6000XP. On the 18kPV and XR 60 its bits 0-1 are.
- **Parallel slaves copy the master's battery** on the 12000XP (IR 81-84, 95, 97), so don't sum them across units.
- **Not to be confused with** the inverter's own fault and warning words (IR 60-63). The BMS has its own at IR 99/100.

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 81 | MaxChgCurr | A | 0.1 | 1 | yes | very high | no |
| IR 82 | MaxDischgCurr | A | 0.1 | 1 | yes | high | no |
| IR 83 | ChargeVoltRef | V | 0.1 | 1 | yes | very high | no |
| IR 84 | DischgCutVolt | V | 0.1 | 1 | yes | very high | no |
| IR 85 | BatStatus0_BMS | — | 1 | 0 | no | low | no |
| IR 86 | BatStatus1_BMS | — | 1 | 0 | no | low | no |
| IR 87 | BatStatus2_BMS | bits | 1 | 0 | no | medium | no |
| IR 88 | BatStatus3_BMS | bits | 1 | 0 | no | medium | no |
| IR 89 | BatStatus4_BMS | bits | 1 | 0 | no | medium | no |
| IR 90-91 | DspStatus1 | bits | — | — | no | medium | no |
| IR 92-93 | DspStatus2 | bits | — | — | no | medium | no |
| IR 94 | AppRequest | bits | — | — | no | medium | no |
| IR 95 | BatStatus_INV | bits | 1 | 0 | yes | high | no |
| IR 96 | BatParallelNum | count | 1 | 0 | no | high | no |
| IR 97 | BatCapacity | Ah | 1 | 0 | yes | very high | no |
| IR 98 | BatCurrent_BMS | A | 0.1 (signed) | 1 | no | high | no |
| IR 99 | FaultCode_BMS | bits | 1 | 0 | yes | high | no |
| IR 100 | WarningCode_BMS | bits | 1 | 0 | yes | high | no |
| IR 101 | MaxCellVolt_BMS | V | 0.001 | 3 (HMI shows 1) | yes | very high | no |
| IR 102 | MinCellVolt_BMS | V | 0.001 | 3 (HMI shows 1) | yes | very high | no |
| IR 103 | MaxCellTemp_BMS | °C | 0.1 (signed) | 1 | yes | very high | no |
| IR 104 | MinCellTemp_BMS | °C | 0.1 (signed) | 1 | yes | very high | no |
| IR 105 b0-1 | BMSFWUpdateState | — | — | — | no | n/a (unused) | no |
| IR 105 b2-15 | GeneratorFanFlags | — | — | — | no | n/a (unused) | no |
| IR 106 | CycleCnt_BMS | count | 1 | 0 | yes | very high | no |

<!-- End of the generated part. -->

> Firmware: `ceaa-07xx`.

### Where the data comes from

**The battery BMS, first-hand over CAN1.** The ARM is the inverter-side CAN driver. It decodes the pack's broadcast frames and maps
them into this register block, with no DSP or safety-CPU involvement. See [`docs/20`](../../../20-battery-bms-firmware.md) (the pack-side
frame contract and the CAN→IR map) and [`ARM-CAN1`](../../ARM-CAN1-BMS.md) (the ARM-side driver: RX ring `0x200051ac`, parser
`sub_0802a760`). The committed contract is [`include/inv/bms_can_map.h`](../../../../include/inv/bms_can_map.h).

| CAN ID | carries | → registers |
|---|---|---|
| `0x351` | charge/discharge V and I limits | IR 83 (= min(limit, HR 99)); IR 81/82 through a [slow ramp](#how-ir-81-82-and-84-are-fed); IR 84 with [some battery protocols](#how-ir-81-82-and-84-are-fed) |
| `0x355` | SOC / SOH | IR 5 (see [`battery`](battery.md)) |
| `0x356` | battery V / I / T | IR 98 (current), cell temperatures |
| `0x359` | protection / alarm bits, module count | IR 99/100 (also IR 88/89), IR 96 |
| `0x35C` | request flags | IR 87, IR 95 |

| reg | served from (raw unless noted) | shown as (Data › Battery) | live capture |
|---|---|---|---|
| IR 81 | `0x2000d7bc` | p2 `Imaxchg:`, 0.1 A (400 → `40.0A`) | 400 = 40.0 A |
| IR 82 | `0x2000d7be` | p2 `Imaxdischg:`, 0.1 A (4000 → `400.0A`) | 4000 = 400.0 A (2 packs × 200 A) |
| IR 83 | `0x2000d7b4` | p1 `Vchgref:`, 0.1 V (576 → `57.6V`) | 560 = 56.0 V |
| IR 84 | `0x2000d7b6` | p1 `Vcut:`, 0.1 V (461 → `46.1V`) | 0 (EG4-LL packs) |
| IR 85, 86 | `0x2000d70c`, `0x2000d70e` | — | 0 |
| IR 87, 88, 89 | `0x2000d710`, `0x2000d712`, `0x2000d714` | — | `0xC000`, 0, 0 |
| IR 90-91, 92-93, 94 | USART2 bank `0x2000cf18`, `0x2000cf14`, `0x2000cf20` | — | non-zero, clearly not BMS flags |
| IR 95 | byte `0x2000d7c2` | p1 `BatState:`, plain integer (`0x11` → `17`) | 2 |
| IR 96 | `0x2000d722` | — | 2 (two packs) |
| IR 97 | `0x2000d7c0` | p2 `BatCapacity:`, whole Ah with a fixed `.0` (560 → `560.0Ah`) | 560 = 2 × 280 Ah |
| IR 98 | `0x2000d724` | — (`Ibat:` is computed elsewhere) | 0 (idle) |
| IR 99 | `0x2000c53e` | p2 `BMSEvent1:`, **decimal** integer (`0x0102` → `258`) | 0 |
| IR 100 | `0x2000c540` | p2 `BMSEvent2:`, decimal integer (`0x0408` → `1032`) | 0 |
| IR 101 | `0x2000c542` | p1 `Vcellmax:`, truncated to 0.1 V (3456 → `3.4V`) | 3402 = 3.402 V |
| IR 102 | `0x2000c544` | p1 `Vcellmin:`, truncated to 0.1 V (3301 → `3.3V`) | 3376 |
| IR 103 | `0x2000c546` | p1 `Tcellmax:`, 0.1 °C (253 → `25.3°C`) | 80 = 8.0 °C |
| IR 104 | `0x2000c548` | p1 `Tcellmin:`, 0.1 °C signed (`0xFFCC` → `-5.2°C`) | 60 |
| IR 105 | `0x2000ce68` ÷ 10 (USART2 bank `+0x0c`) | — | 0 |
| IR 106 | `0x2000c550` | p2 `CycleCnt:`, plain integer | 9 (packs 9 and 8) |

The live capture is a production 12000XP with two EG4-LL packs
([`docs/34` §2d](../../../34-multi-battery-can.md#2d-live-capture-the-5000-bank-is-populated-on-a-production-12000xp)).

- **With a lead-acid battery** there is no BMS and the block is filled from the settings: IR 81/82 from HR 101/102, IR 83 from HR 99
  (HR 144 in float, HR 149 in equalize), IR 84 a constant 30.0 V, IR 95 = 3, IR 97 from HR 147. The HMI then shows `-` for `Vcut`,
  `Vcellmax/min`, `Tcellmax/min`, `CycleCnt` and `BMSEvent1/2` ([trace](#trace-evidence-12000xp)).
- **Parallel exception: a slave serves the master's battery** ([docs/52](../../../52-parallel-operation.md) §3). On a unit with HR 112 ≠ 0
  and battery sharing on (HR 110 bit 3), `fn_FreedWON` copies the 20-byte battery image relayed in USART2 **tag 7** (`0x2000d7c4`)
  over the working block `0x2000d7b0`, which serves IR 4 (lithium), IR 5, IR 81-84, IR 95 and IR 97.
  - In lithium mode it copies whenever the unit's own CAN BMS link is silent, in either role. A unit's own live BMS takes precedence
    (RAM-level dynamic check). In lead-acid mode it copies whenever the unit is not the master.
  - The manual cables the BMS to the master only, so on a normal install every slave reports the master's SOC, limits and capacity.
  - Dynamic proof: [`tools/parallel_probe.py`](../../../../tools/parallel_probe.py) `roles`.
- **Charge/discharge switches:** the dongle can toggle them via HR 11 bits 5/6 ([`commands`](commands.md)); the ARM
  then commands the pack over CAN1.

### How BatStatus0-9 (IR 85-94) are generated

Of the ten "BMS status words", five come from the battery and five from the inverter's own DSP. **Corrected 2026-12:** the last five were put down to a safety
CPU here, and IR 85/86 were called inactive ([docs/71](../../../71-xp-status-words.md), [docs/72](../../../72-battery-status-words.md)).

| IR | name | source | detail |
|---|---|---|---|
| 85, 86 | BatStatus0/1 | battery, some brands | Pylontech-type status bytes on RS485, or CAN alarm bytes with brand codes 7, 12 and 14; 0 with EG4 batteries |
| 87 | BatStatus2 | CAN `0x35C` | request flags. **High byte** = raw `0x35C` byte0 (bit3 cleared). **Low byte** = inverter-summary flags (bit4/5→`0x10`, bit6→`0x02`, bit7→`0x01`), equal to **IR 95** in the harness but not in the [live capture](#conflicts) |
| 88 | BatStatus3 | CAN `0x359` [0:1] | protection bitfield. Holds the first value that isn't 0 for 30000 passes; IR 99 is the live copy |
| 89 | BatStatus4 | CAN `0x359` [2:3] | alarm bitfield, held the same way; IR 100 is the live copy |
| 90-91 | DspStatus1 | USART2 bank `+0xbc` | DSP state, BE u32, high half first |
| 92-93 | DspStatus2 | USART2 bank `+0xb8` | DSP grid checks, BE u32, high half first |
| 94 | AppRequest | USART2 bank `+0xc4` | the App's own request word, echoed by the DSP, BE u16 |

- The bits of the DSP words are listed in [docs/71](../../../71-xp-status-words.md).
- **Method:** inject each BMS CAN frame through the harness and read IR 85-100 back over the dongle (`tests/arm_sim_can.py` +
  `arm_sim_modbus.py`). `0x359` fault `0x0102` / warn `0x0408` → IR 88 = IR 99 = `0x0102`, IR 89 = IR 100 = `0x0408`. `0x35C` byte0 =
  `0x80` → IR 87 = `0x8001`, IR 95 = `0x0001`.

### Why these ratings

| field | basis |
|---|---|
| IR 81 | **very high** (name, unit): HMI `Imaxchg:` rendered in 0.1 A + 12000XP manual p.49 (Fig 14.7, 1 dp) + Modbus PDF p.10. The PDF's 0.01 A is only a scale difference: the live 400 would be 4.00 A |
| IR 82 | **high:** HMI `Imaxdischg:` rendered in 0.1 A + 12000XP manual p.49, where the label is only in Fig 14.7 with no gloss in the text. **Unit very high:** at the PDF's 0.01 A the live 4000 would be 40.00 A, implausibly low for a 560 Ah bank |
| IR 83 | **very high** (name, unit): HMI `Vchgref:` + 12000XP manual p.49 ("charge cut-off voltage") + Modbus PDF p.10. **Meaning as a working value: high** ([derivation](#working-charge-voltage-derivation-t11a)); the HMI shows the same working value |
| IR 84 | **very high** (name, unit): HMI `Vcut:` + 12000XP manual p.49 + Modbus PDF p.10. It reads 0 live and in the harness |
| IR 85, 86 | **low:** alarm bytes of some battery brands (emulated, [docs/72](../../../72-battery-status-words.md)); never non-zero live |
| IR 87 | **medium:** the battery's own byte (`0x35C` byte 0) comes out in the high byte, by black-box and battery firmware ([bits](#ir-87-the-bms-permits)). It was high through the Monitor Center's `BMS Charge` and `BMS Discharge`, but the site takes those from IR 95 ([docs/76](../../../76-raising-confidence.md)) |
| IR 88, 89 | **medium:** black-box (the same bits as IR 99/100, but [held](../../../72-battery-status-words.md)); no HMI row |
| IR 90-94 | **medium:** firmware trace, part of the bits run ([docs/71](../../../71-xp-status-words.md)), and it fits what two real units showed. The Modbus PDF's BMS status doesn't apply here |
| IR 95 | **high:** HMI `BatState:` (same byte) + 12000XP manual p.49 `BatState`; the wording differs from the Modbus PDF. **Bits 0, 1 and 4 high:** trace + the Monitor Center's `BMS Charge`, `BMS Discharge` and `BMS Force Charge` ([docs/76](../../../76-raising-confidence.md)); nobody has seen the last one on. Bits 5 and 6 stay medium |
| IR 96 | **high** (Monitor Center live-data page `Total Battery`, on this model; black-box: the `0x359` module count + Modbus PDF p.10; live 2 with two packs) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). No HMI row, not in the manual |
| IR 97 | **very high** (name, unit): HMI `BatCapacity:` rendered in Ah + 12000XP manual p.49 + Modbus PDF p.10 |
| IR 98 | **high** (Monitor Center data page `BatCurrent(A)`; black-box: the `0x356` current, passed 1:1 + Modbus PDF p.10 for the meaning) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). No HMI row, not in the manual. **Scale 0.1 A:** [IR 98 is 0.1 A](#ir-98-is-01-a) |
| IR 99, 100 | **high:** HMI `BMSEvent1:` / `BMSEvent2:` rendered + 12000XP manual p.49; the name wording differs from the Modbus PDF (`FaultCode_BMS` / `WarningCode_BMS`). **Bit values medium:** the `0x359` protection and alarm bits, black-box only |
| IR 101, 102 | **very high** (name, unit): HMI `Vcellmax:` / `Vcellmin:` + 12000XP manual p.49 + Modbus PDF p.11 |
| IR 103, 104 | **very high** (name, unit, sign): HMI `Tcellmax:` / `Tcellmin:`, minus sign proven on screen + 12000XP manual p.49 + Modbus PDF p.11 |
| IR 105 | **low:** firmware trace only: USART2 bank `+0x0c` ÷ 10. No HMI row, not in the manual. The Modbus PDF's update state (p.11: 1 upgrading, 2 success, 3 failed) doesn't apply here. Treat it as unknown |
| IR 106 | **very high:** HMI `CycleCnt:` rendered + 12000XP manual p.49 + Modbus PDF p.11 |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 81 | MaxChgCurr | A | 0.1 | 1 | yes | very high | no |
| IR 82 | MaxDischgCurr | A | 0.1 | 1 | yes | very high | no |
| IR 83 | ChargeVoltRef | V | 0.1 | 1 | yes | very high | no |
| IR 84 | DischgCutVolt | V | 0.1 | 1 | yes | very high | no |
| IR 85 | BatStatus0_BMS | — | 1 | 0 | no | low | no |
| IR 86 | BatStatus1_BMS | — | 1 | 0 | no | low | no |
| IR 87 | BatStatus2_BMS | — | 1 | 0 | no | low | no |
| IR 88 | BatStatus3_BMS | — | 1 | 0 | no | low | no |
| IR 89 | BatStatus4_BMS | — | 1 | 0 | no | low | no |
| IR 90 | BatStatus5_BMS | — | 1 | 0 | no | medium | no |
| IR 91 | BatStatus6_BMS | — | 1 | 0 | no | medium | no |
| IR 92 | BatStatus7_BMS | — | 1 | 0 | no | medium | no |
| IR 93 | BatStatus8_BMS | — | 1 | 0 | no | medium | no |
| IR 94 | BatStatus9_BMS | — | 1 | 0 | no | medium | no |
| IR 95 | BatStatus_INV | bits | 1 | 0 | no | high | no |
| IR 96 | BatParallelNum | count | 1 | 0 | no | high | no |
| IR 97 | BatCapacity | Ah | 1 | 0 | yes | very high | no |
| IR 98 | BatCurrent_BMS | A | 0.1 (signed) | 1 | yes | very high | no |
| IR 99 | FaultCode_BMS | bits | 1 | 0 | yes | very high | no |
| IR 100 | WarningCode_BMS | bits | 1 | 0 | yes | very high | no |
| IR 101 | MaxCellVolt_BMS | V | 0.001 | 3 | yes | very high | no |
| IR 102 | MinCellVolt_BMS | V | 0.001 | 3 | yes | very high | no |
| IR 103 | MaxCellTemp_BMS | °C | 0.1 (signed) | 1 | yes | very high | no |
| IR 104 | MinCellTemp_BMS | °C | 0.1 (signed) | 1 | yes | very high | no |
| IR 105 b0-1 | BMSFWUpdateState | enum | 1 | 0 | no | high | no |
| IR 105 b2-15 | GeneratorFanFlags | bits | — | — | no | medium | no |
| IR 106 | CycleCnt_BMS | count | 1 | 0 | yes | very high | no |

<!-- End of the generated part. -->

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 81 107` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

### Where the data comes from (18kPV)

| reg | served from | VP | shown as (Data › Battery, p13) |
|---|---|---|---|
| IR 81 | u16 `0x2000774c` | `5024` | `Imaxchg`, u16 4.1 `A` |
| IR 82 | u16 `0x20007754` | `5025` | `Imaxdischg`, 4.1 `A` |
| IR 83 | u16 `0x20007742` | `5026` | `Vchgref/Vcut`, first value, 3.1 `V` |
| IR 84 | u16 `0x200077c4` | `5027` | `Vchgref/Vcut`, second value |
| IR 85-95 | bytes that depend on the battery brand ([below](#ir-85-95-on-the-18kpv)) | — | — |
| IR 96 | byte `0x20009b22` | — | — |
| IR 97 | u32 `0x200077b0` ÷ 100 | `5092` | `Bat capacity`, u16 5.0 `Ah`, [only with a lithium battery](#ir-97-and-98-on-the-18kpv-lcd) |
| IR 98 | s16 `0x20007732` | `5022` | `Ibat`, s16 4.1 `A`, [only with a lithium battery on brands 0-29](#ir-97-and-98-on-the-18kpv-lcd) |
| IR 99 | u16 `0x200077ce` | `5028` | `BMSEvent1`, 5.0 (raw) |
| IR 100 | u16 `0x200077d0` | `5029` | `BMSEvent2`, 5.0 |
| IR 101 | u16 `0x200077d2` | `502A` | `Vcellmax`, 1.3 `V` |
| IR 102 | u16 `0x200077d4` | `502B` | `Vcellmin`, 1.3 `V` |
| IR 103 | s16 `0x200077d6` | `502C` | `Tcellmax(°C)`, s16 3.1 |
| IR 104 | s16 `0x200077d8` | `502D` | `Tcellmin(°C)`, s16 3.1 |
| IR 105 | status bytes `0x20009b16`, `0x2000006e`, … | — | — |
| IR 106 | u16 `0x200077e0` | `502E` | `CycleCnt`, 5.0 |

IR 96 and 105 don't reach the LCD: no DWIN filler reads their RAM (`tools/dwin_vp_trace.py`).

### Why these ratings (18kPV)

**Very high** for IR 81-84, 97-104 and 106, name and unit, on the same three sources:

- **LCD:** Data › Battery (p13), label, unit and decimals as in the table above.
- **Manual, names:** the Data › Battery figure in the [older 18kPV manuals](../provenance.md#older-18kpv-manual-revisions) (v2.4.2 p.76;
  v2.1 p.81, v1.3.0 p.57) shows every label in the same rows as LCD p13. v1.3.0, from an older LCD build, splits `Vchgref` and
  `VcutVolt` into two rows, which confirms which value is which. The figure shows no values, but the `Tcellmax(°C)` /
  `Tcellmin(°C)` labels carry their unit.
- **Manual, units:** the [18kPV LCD Menu Map](../provenance.md#the-18kpv-lcd-menu-map), which counts as part of the manual, covers them in its
  p.14 glossary: `Imaxchg`, `Imaxdischg` and `Ibat` (from the BMS) in A, `Vchgref/Vcut`, `Vcellmax` and `Vcellmin` in V, `Bat capacity`
  in Ah, `CycleCnt` as a count. For `BMSEvent1/2` it gives a meaning ("BMS-defined code") but no unit, so those rest on the LCD's raw
  rendering plus the glossary.
- **Modbus PDF:** same meanings. Its 0.01 A for IR 81, 82 and 98 is only a scale difference, since the LCD shows 0.1 A.

| field | basis |
|---|---|
| IR 85-95 | **low:** served, but the bits aren't known and no LCD field shows them |
| IR 96 | **high:** battery frame + the Monitor Center's page for this model ([docs/76](../../../76-raising-confidence.md)) |
| IR 105 bits 0-1 | **high:** the Monitor Center's data page has `BMSFWUpdateState` for this model, with the same codes ([docs/76](../../../76-raising-confidence.md)) |
| IR 105 bits 2-15 | **medium:** firmware trace only, for the part that the Modbus PDF's name doesn't cover |

#### IR 85-95 on the 18kPV

> 2026-12 correction: this file used to say that they aren't served. They read 0 after a cold boot only because no battery has spoken yet.

The register code picks the source by battery brand (HR 0 bits 10-14). `S` is the battery struct at `0x200076e8`. ✅ Seeded RAM read back through
Modbus on `FAAB-1Bxx`; the branches were read in the code.

| brand code | IR 85-89 | IR 90-94 |
|---|---|---|
| 0, 1, 5, 6, 17-19 and all not listed below | `S+0x7F`-`S+0x83` | `S+0x87`, then `0x200096F0`, `F4`, `F8`, `FC` |
| 8 | `S+0x9A`-`S+0x9E` | `S+0x9F`-`S+0xA1`, then 0 |
| 20 | `0x200096C8`, `CC`, `D0`, `BC`, `C0` | `0x200096C4`, `D4`, `D8`, then 0 |
| 21 | the bytes of `0x200096E8`, then the lowest of `0x200096EC` | the other bytes of `0x200096EC`, then `0x20009A51` and 0 |

- **IR 90** is the word at `S+0x94` instead while the byte `0x20009B19` isn't 0.
- **IR 95** is the App's summary (`S+0xE5`): bit 0 charging allowed, bit 1 discharging allowed, bits 4 and 5 a forced charge asked for (📖 `sub_08018cce`
  and the AC-charge code). From brand code 30 it holds the lead-acid permits instead, with
  [the temperature limits](battery-setup.md#what-hr-106-109-do-on-the-18kpv) in them. Another flag byte replaces it while `0x20009AF7` is 1.
- **The bits** for EG4 batteries are in [docs/72](../../../72-battery-status-words.md). Those of brand codes 14, 20 and 21 stay open.
- The bit numbers of IR 90 differ between CAN and RS485.

The current 18kPV manual doesn't describe Data › Battery. Its text has only settings (charge/discharge current limits, cut-off SOC/V;
pp.47-48) and abbreviations (searched: the labels, "cell", "cycle", "BMS", "charge voltage", "cut-off"). Its LCD figures show the
home screen (p.30, p.47), the settings pages (pp.47-52) and the fault/alarm lists (pp.69, 71).

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 81 | MaxChgCurr | A | 0.1 | 1 | no | very high | no |
| IR 82 | MaxDischgCurr | A | 0.1 | 1 | no | high | no |
| IR 83 | ChargeVoltRef | V | 0.1 | 1 | no | very high | no |
| IR 84 | DischgCutVolt | V | 0.1 | 1 | no | very high | no |
| IR 85 | BatStatus0_BMS | — | 1 | 0 | no | low | no |
| IR 86 | BatStatus1_BMS | — | 1 | 0 | no | low | no |
| IR 87 | BatStatus2_BMS | bits | 1 | 0 | no | medium | no |
| IR 88 | BatStatus3_BMS | bits | 1 | 0 | no | medium | no |
| IR 89 | BatStatus4_BMS | bits | 1 | 0 | no | medium | no |
| IR 90-91 | DspStatus1 | bits | — | — | no | medium | no |
| IR 92-93 | DspStatus2 | bits | — | — | no | medium | no |
| IR 94 | AppRequest | bits | — | — | no | low | no |
| IR 95 b0, 2-3, 5-15 | BatStatus_INV | bits | 1 | 0 | no | medium | no |
| IR 95 b1, 4 | BatStatus_INV | bits | 1 | 0 | no | high | no |
| IR 96 | BatParallelNum | count | 1 | 0 | no | high | no |
| IR 97 | BatCapacity | Ah | 1 | 0 | yes | very high | yes (area 3 (battery), page 4; LCD traced) |
| IR 98 | BatCurrent_BMS | A | 0.1 (signed) | 1 | no | high | no |
| IR 99 | FaultCode_BMS | bits | 1 | 0 | no | high | no |
| IR 100 | WarningCode_BMS | bits | 1 | 0 | no | high | no |
| IR 101 | MaxCellVolt_BMS | V | 0.001 | 3 | no | very high | no |
| IR 102 | MinCellVolt_BMS | V | 0.001 | 3 | no | very high | no |
| IR 103 | MaxCellTemp_BMS | °C | 0.1 (signed) | 1 | no | very high | no |
| IR 104 | MinCellTemp_BMS | °C | 0.1 (signed) | 1 | no | very high | no |
| IR 105 | Vbat2 | V | 0.1 | 1 | no | low | no |
| IR 106 | CycleCnt_BMS | count | 1 | 0 | no | very high | no |

<!-- End of the generated part. -->

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

### Where each register lives (6000XP)

| reg | served from (u16 raw unless noted) |
|---|---|
| IR 81, 82 | `0x200070dc`, `0x200070de` |
| IR 83, 84 | `0x200070d4`, `0x200070d6` |
| IR 85, 86, 87, 88, 89 | `0x20007044`, `0x20007046`, `0x20007048`, `0x2000704a`, `0x2000704c` |
| IR 90-91, 92-93 | u32 `0x20006b14`, `0x20006b10` |
| IR 94 | u32 `0x20006b1c`, low half |
| IR 95 | byte `0x200070e2` |
| IR 96 | `0x2000705a` |
| IR 97 | `0x200070e0` |
| IR 98 | `0x2000705c` |
| IR 99, 100 | `0x2000618e`, `0x20006190` |
| IR 101, 102 | `0x20006192`, `0x20006194` |
| IR 103, 104 | `0x20006196`, `0x20006198` |
| IR 105 | `0x20006a82` ÷ 10 |
| IR 106 | `0x200061a0` |

- **IR 105 is live on the 6000XP.** It is the DSP's `0x49` tag 1 word `+0x17`, which the 12000XP's parser doesn't store and the 12000XP
  DSP sends as 0. On the 6000XP DSP it is a second battery-side voltage in IR 107's units, checked against IR 107's before a relay step
  (inferred: the voltage across a battery relay), [docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md) §5.
- **6000XP manual:** p.38 names one of these, IR 97, as LCD area 3 (battery cycle, lithium) capacity (Ah). It is silent on the rest.

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| IR 97 | BatCapacity | area 3 (battery) page 4 of 4; seeding `0x200070e0` with 456/5678/271 shows 456/5.67/271 (= register × 1, auto-ranged) |

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 97 | **very high:** LCD trace + 6000XP manual p.38 + Modbus PDF |
| IR 81, 83, 84, 101-104, 106 | **very high** by ARM-parity rule A, kind 2 (IR 81: 24/24 runs with `can --limits`; IR 84: 12/12 with lithium brand 7) |
| IR 82 | **high** by the same rule (24/24 with `can --limits`) |
| IR 98 | **high** by the same rule: the 12000XP's is high on the site's page for it. 12/12 with lithium brand 1, varying in 10 |
| IR 99, 100 | **high** by the same rule |
| IR 87 | **medium:** as on the 12000XP ([docs/76](../../../76-raising-confidence.md)) |
| IR 96 | **high** by the same rule: the 12000XP's is high on the site's page for it |
| IR 85, 86, 88, 89 | **low:** Modbus PDF only |
| IR 90, 92 | **medium:** the same DSP fields as the 12000XP's (rule A kind 1) |
| IR 95 bits 1 and 4 | **high** (ARM-parity with the 12000XP, kind 2: 1200 of 1200 runs, on App 0x12 and 0x15; docs/77) |
| IR 95 bit 0 | **medium:** without a DSP battery reading App 0x12 says no charging where the 12000XP allows it (419 of 1200 runs), which rules the bit out for parity ([docs/77](../../../77-write-test-and-rating-audit.md)) |
| IR 91, 93, 94, other bits of IR 95 | **low:** Modbus PDF only |
| IR 105 | **low:** the Modbus PDF's name doesn't fit; the DSP trace gives a meaning that is only inferred |

**Parity runs:** the same BMS CAN frames through both images' CAN1 receive path give the same served value in 12/12 runs
(`tools/parity6k.py can`), so the 12000XP's rating carries over
([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). For IR 83 that includes the
`min(0x351 charge V, HR 99)` clamp. Runs in which the value varied:

| IR | 83 | 87 | 96 | 99 | 100 | 101 | 102 | 103 | 104 | 106 |
|---|---|---|---|---|---|---|---|---|---|---|
| runs of 12 | 12 | 6 | 6 | 11 | 11 | 12 | 9 | 11 | 10 | 11 |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 81 | MaxChgCurr | A | 0.1 | 1 | no | high | no |
| IR 82 | MaxDischgCurr | A | 0.1 | 1 | no | high | no |
| IR 83 | ChargeVoltRef | V | 0.1 | 1 | no | high | no |
| IR 84 | DischgCutVolt | V | 0.1 | 1 | no | high | no |
| IR 85 | BatStatus0_BMS | — | 1 | 0 | no | low | no |
| IR 86 | BatStatus1_BMS | — | 1 | 0 | no | low | no |
| IR 87 | BatStatus2_BMS | bits | 1 | 0 | no | low | no |
| IR 88 | BatStatus3_BMS | bits | 1 | 0 | no | low | no |
| IR 89 | BatStatus4_BMS | bits | 1 | 0 | no | low | no |
| IR 90 | BatStatus5_BMS | — | 1 | 0 | no | medium | no |
| IR 91 | BatStatus6_BMS | — | 1 | 0 | no | medium | no |
| IR 92 | BatStatus7_BMS | — | 1 | 0 | no | medium | no |
| IR 93 | BatStatus8_BMS | — | 1 | 0 | no | medium | no |
| IR 94 | BatStatus9_BMS | — | 1 | 0 | no | medium | no |
| IR 95 | BatStatus_INV | bits | 1 | 0 | no | high | no |
| IR 96 | BatParallelNum | count | 1 | 0 | no | medium | no |
| IR 97 | BatCapacity | Ah | 1 | 0 | no | high | no |
| IR 98 | BatCurrent_BMS | A | 0.1 (signed) | 1 | no | high | no |
| IR 99 | FaultCode_BMS | bits | 1 | 0 | no | high | no |
| IR 100 | WarningCode_BMS | bits | 1 | 0 | no | high | no |
| IR 101 | MaxCellVolt_BMS | V | 0.001 | 3 | no | high | no |
| IR 102 | MinCellVolt_BMS | V | 0.001 | 3 | no | high | no |
| IR 103 | MaxCellTemp_BMS | °C | 0.1 (signed) | 1 | no | high | no |
| IR 104 | MinCellTemp_BMS | °C | 0.1 (signed) | 1 | no | high | no |
| IR 105 | BMSFWUpdateState | — | — | 0 | no | low | no |
| IR 106 | CycleCnt_BMS | count | 1 | 0 | no | high | no |

<!-- End of the generated part. -->

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 81 | `0x2000c2d0` u16 |
| IR 82 | `0x2000c2d8` u16 |
| IR 83 | `0x2000c2c6` u16 |
| IR 84 | `0x2000c348` u16 |
| IR 85 | battery frame bytes |
| IR 86 | battery frame bytes |
| IR 87 | battery frame bytes |
| IR 88 | battery frame bytes |
| IR 89 | battery frame bytes |
| IR 90-91 | battery frame bytes |
| IR 92-93 | battery frame bytes |
| IR 94 | battery frame bytes |
| IR 95 | battery frame bytes |
| IR 96 | `0x2000eb92` u8 |
| IR 97 | `0x2000c334` u32 |
| IR 98 | `0x2000c2b6` u16 |
| IR 99 | `0x2000c352` u16 |
| IR 100 | `0x2000c354` u16 |
| IR 101 | `0x2000c356` u16 |
| IR 102 | `0x2000c358` u16 |
| IR 103 | `0x2000c35a` u16 |
| IR 104 | `0x2000c35c` u16 |
| IR 105 | `0x2000eb83` u8, `0x2000eb96` u8, `0x2000ea69` u8, `0x2000eba7` u8 |
| IR 106 | `0x2000c364` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 81 | **high:** Monitor Center (XR 60) shows `BMS Limit Charge` in A for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also CAN frame `0x351` word 2 (charge current limit, 0.1 A) comes out here unchanged |
| IR 82 | **high:** Monitor Center (XR 60) shows `BMS Limit Discharge` in A for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also CAN frame `0x351` word 4 (discharge current limit, 0.1 A) comes out here unchanged |
| IR 83 | **high:** Monitor Center (XR 60) shows `ChargeVoltRef(V)`, 105.7 V for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also CAN frame `0x351` word 0 (charge voltage, 0.1 V) comes out here unchanged |
| IR 84 | **high:** Monitor Center (XR 60) shows `DischgCutVolt(V)`, 72 V for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also CAN frame `0x351` word 6 (discharge cut-off voltage, 0.1 V) comes out here on battery brands 0 and 21 |
| IR 85 to IR 89 | **low:** reads 0 until a battery reports; filled from CAN on battery brands 20 and 21, and from RS485 on 28 |
| IR 90-91, IR 92-93, IR 94 | **medium:** filled from battery CAN status bytes (`0x35c`, `0x359`, emulated), and the bits were read off EG4's battery firmware ([docs/72](../../../72-battery-status-words.md)); reads 0 without a battery |
| IR 95 | **high:** the Monitor Center shows `BMS Charge` and `BMS Discharge` for a real unit from this word, and the App's summary was run on the image ([docs/76](../../../76-raising-confidence.md)) |
| IR 96 | **medium:** CAN frame `0x359` byte 4 (module count) comes out here |
| IR 97 | **high:** Monitor Center (XR 60) shows `Full Cap` in Ah, 636 for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also filled from the battery's capacity word (CAN `0x379` on battery brand 2). Ah is from the Modbus PDF |
| IR 98 | **high:** Monitor Center (XR 60) shows `BatCurrent(A)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), and battery voltage times it gives the battery power. Also CAN frame `0x356` word 2 (pack current, signed 0.1 A) comes out here unchanged |
| IR 99 | **high:** Monitor Center (XR 60) shows `BMSEvent1` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also CAN frame `0x359` bytes 0-1 (protection bits) come out here |
| IR 100 | **high:** Monitor Center (XR 60) shows `BMSEvent2` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also CAN frame `0x359` bytes 2-3 (alarm bits) come out here |
| IR 101, IR 102 | **high:** Monitor Center (XR 60) shows `MaxCellVoltage(V)` and `MinCellVoltage(V)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)), which times 30 cells give the battery voltage. Also the battery's highest/lowest cell voltage (CAN `0x373`, mV) comes out here unchanged |
| IR 103, IR 104 | **high:** Monitor Center (XR 60) shows `MaxCellTemp(℃)` and `MinCellTemp(℃)` for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also the battery's highest/lowest cell temperature (CAN `0x373`, kelvin) comes out here as 0.1 °C |
| IR 105 | **low:** firmware only (📖): four bytes from the battery-update code. The Modbus PDF's codes 1-3 were not confirmed |
| IR 106 | **high:** Monitor Center (XR 60) shows `CycleCnt`, 128 to 130 over two days for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also it is filled from a battery CAN word that differs by brand |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 81 MaxChgCurr | Modbus PDF p.10 | `MaxChgCurr` | the BMS's maximum charge current, 0.01 A |
|  | 12000XP HMI | `Imaxchg:` Data › Battery p2 | 0.1 A, 1 dp |
|  | 12000XP manual p.49 | `Imaxchg` (Battery Tab, Fig 14.7) | maximum charge current |
|  | 18kPV LCD | `Imaxchg` Data › Battery (p13) | 0.1 A |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.14) | `Imaxchg` (figure); Menu Map glossary `Imaxchg` | the battery's max charging current in A; blank in lead-acid mode |
|  | Lux SNA-US 12K manual p.28 (12000XP) | Battery (2) page | lists the maximum charge current |
| IR 82 MaxDischgCurr | Modbus PDF p.10 | `MaxDischgCurr` | the BMS's maximum discharge current, 0.01 A |
|  | 12000XP HMI | `Imaxdischg:` Data › Battery p2 | 0.1 A, 1 dp |
|  | 12000XP manual p.49 | `Imaxdischg` (Fig 14.7 only) | label in the figure, no gloss in the list |
|  | 18kPV LCD | `Imaxdischg` Data › Battery (p13) | 0.1 A |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.14) | `Imaxdischg` (figure); Menu Map glossary `Imaxdischg` | the battery's max discharge current in A; blank in lead-acid mode |
|  | Lux SNA-US 12K manual p.28 (12000XP) | Battery (2) page | lists the maximum discharge current |
| IR 83 ChargeVoltRef | Modbus PDF p.10 | `ChargeVoltRef` | the BMS's recommended charge voltage, 0.1 V |
|  | 12000XP HMI | `Vchgref:` Data › Battery p1 | 0.1 V |
|  | 12000XP manual p.49 | `Vchgref` | battery charge cut-off voltage |
|  | 18kPV LCD | `Vchgref/Vcut` Data › Battery (p13), first value | 0.1 V |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.14) | `Vchgref/Vcut` (figure); Menu Map glossary | charge voltage limit / cut-off voltage limit |
|  | Lux SNA-US 12K manual p.28 (12000XP) | Battery (1) page | lists the charge cut-off voltage |
| IR 84 DischgCutVolt | Modbus PDF p.10 | `DischgCutVolt` | the BMS's recommended discharge cut-off voltage, 0.1 V |
|  | 12000XP HMI | `Vcut:` Data › Battery p1 | 0.1 V |
|  | 12000XP manual p.49 | `Vcut` | battery discharge cut-off voltage |
|  | 18kPV LCD | `Vchgref/Vcut` Data › Battery (p13), second value | 0.1 V |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.14) | `Vchgref/Vcut` (figure); Menu Map glossary | as IR 83 |
|  | Lux SNA-US 12K manual p.28 (12000XP) | Battery (1) page | lists the discharge cut-off voltage |
| IR 85-94 BatStatus0-9_BMS | Modbus PDF p.10 | `BatStatus0_BMS` … `BatStatus9_BMS` | BMS status information; no bit table |
| IR 87 BatStatus2_BMS | Monitor Center live-data page (lithium) | `BMS Charge`, `BMS Discharge`; `BMS Force Charge` | Allowed or Forbidden; ON or OFF. No register number |
|  | others | — | silent |
| IR 95 BatStatus_INV | Modbus PDF p.10 | `BatStatus_INV` | the inverter's summary of the lithium battery's status |
|  | 12000XP HMI | `BatState:` Data › Battery p1 | plain decimal integer |
|  | 12000XP manual p.49 | `BatState` | battery state |
|  | Lux SNA-US 12K manual p.28 (12000XP) | Battery (1) page | lists the battery status |
| IR 96 BatParallelNum | Modbus PDF p.10 | `BatParallelNum` | number of batteries in parallel |
|  | Monitor Center Overview p.8 | `Total Battery` (extended system information) | the number of batteries |
| IR 97 BatCapacity | Modbus PDF p.10 | `BatCapacity` | battery capacity, Ah |
|  | 12000XP HMI | `BatCapacity:` Data › Battery p2 | whole Ah with a fixed `.0` |
|  | 12000XP manual p.49 | `BatCapacity` | capacity of the battery |
|  | 18kPV LCD | `Bat capacity` Data › Battery (p13) | Ah; filled from this register only with a lithium battery |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.14) | `Bat capacity` (figure); Menu Map glossary `Bat Capacity` | battery capacity in Ah |
|  | 6000XP LCD | no text label: area 3 (battery) page 4 of 4 | register × 1, auto-ranged |
|  | 6000XP manual p.38 | LCD area 3, Battery Data | for lithium batteries the area cycles voltage, SOC, power and capacity (Ah) |
|  | Lux SNA-US 12K manual p.28 (12000XP) | Battery (2) page | lists the battery capacity |
|  | Monitor Center Overview p.8 | `Full Cap` (extended system information) | Ah capacity of the full bank (its gloss says "remaining") |
| IR 98 BatCurrent_BMS | Modbus PDF p.10 | `BatCurrent_BMS` | battery current, signed, 0.01 A |
|  | 18kPV LCD | `Ibat` Data › Battery (p13) | signed, 0.1 A; from this register only with a lithium battery on brands 0-29 |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.14) | `Ibat` (figure); Menu Map glossary | battery current in A, from the BMS reading |
|  | Monitor Center data page | `BatCurrent(A)` | battery current, for a lithium battery |
| IR 99 FaultCode_BMS | Modbus PDF p.10 | `FaultCode_BMS` | no description |
|  | 12000XP HMI | `BMSEvent1:` Data › Battery p2 | decimal integer |
|  | 12000XP manual p.49 | `BMSEvent1` | BMS event 1 |
|  | 18kPV LCD | `BMSEvent1` Data › Battery (p13) | raw word |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.14) | `BMSEvent1` (figure); Menu Map glossary | BMS event 1, as the BMS defines it |
|  | Lux SNA-US 12K manual p.28 (12000XP) | Battery (2) page | lists BMS event 1 |
| IR 100 WarningCode_BMS | Modbus PDF p.10 | `WarningCode_BMS` | no description |
|  | 12000XP HMI | `BMSEvent2:` Data › Battery p2 | decimal integer |
|  | 12000XP manual p.49 | `BMSEvent2` | BMS event 2 |
|  | 18kPV LCD | `BMSEvent2` Data › Battery (p13) | raw word |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.14) | `BMSEvent2` (figure); Menu Map glossary | BMS-defined event code (its gloss repeats "Event 1") |
|  | Lux SNA-US 12K manual p.28 (12000XP) | Battery (2) page | lists BMS event 2 |
| IR 101 MaxCellVolt_BMS | Modbus PDF p.11 | `MaxCellVolt_BMS` | maximum cell voltage, 0.001 V |
|  | 12000XP HMI | `Vcellmax:` Data › Battery p1 | 0.1 V (truncated from mV) |
|  | 12000XP manual p.49 | `Vcellmax` | highest cell voltage |
|  | 18kPV LCD | `Vcellmax` Data › Battery (p13) | 0.001 V |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.14) | `Vcellmax` (figure); Menu Map glossary | highest cell voltage the BMS reports, in V; blank in lead-acid mode |
|  | Lux SNA-US 12K manual p.28 (12000XP) | Battery (1) page | lists the highest cell voltage |
|  | Monitor Center Overview p.9 | `Max. Volt` (battery information, per battery) | glossed as the cell number with the highest voltage |
| IR 102 MinCellVolt_BMS | Modbus PDF p.11 | `MinCellVolt_BMS` | minimum cell voltage, 0.001 V |
|  | 12000XP HMI | `Vcellmin:` Data › Battery p1 | 0.1 V |
|  | 12000XP manual p.49 | `Vcellmin` | lowest cell voltage |
|  | 18kPV LCD | `Vcellmin` Data › Battery (p13) | 0.001 V |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.14) | `Vcellmin` (figure); Menu Map glossary | lowest cell voltage the BMS reports, in V |
|  | Lux SNA-US 12K manual p.28 (12000XP) | Battery (1) page | lists the lowest cell voltage |
|  | Monitor Center Overview p.9 | `Min. Volt` (per battery) | glossed as the cell number with the lowest voltage |
| IR 103 MaxCellTemp_BMS | Modbus PDF p.11 | `MaxCellTemp_BMS` | maximum "monomer" (cell) temperature, 0.1 °C, signed |
|  | 12000XP HMI | `Tcellmax:` Data › Battery p1 | 0.1 °C, minus sign when negative |
|  | 12000XP manual p.49 | `Tcellmax` | highest cell temperature |
|  | 18kPV LCD | `Tcellmax(°C)` Data › Battery (p13) | s16, 0.1 °C |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.14) | `Tcellmax(°C)` (figure); Menu Map glossary | highest cell temperature the BMS reports, °C |
|  | Lux SNA-US 12K manual p.28 (12000XP) | Battery (1) page | lists the highest cell temperature |
|  | Monitor Center Overview p.9 | `Max. Temp` (per battery) | glossed as the cell number with the highest temperature |
| IR 104 MinCellTemp_BMS | Modbus PDF p.11 | `MinCellTemp_BMS` | minimum cell temperature, 0.1 °C, signed |
|  | 12000XP HMI | `Tcellmin:` Data › Battery p1 | 0.1 °C, signed |
|  | 12000XP manual p.49 | `Tcellmin` | lowest cell temperature |
|  | 18kPV LCD | `Tcellmin(°C)` Data › Battery (p13) | s16, 0.1 °C |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.14) | `Tcellmin(°C)` (figure); Menu Map glossary | lowest cell temperature the BMS reports, °C |
|  | Lux SNA-US 12K manual p.28 (12000XP) | Battery (1) page | lists the lowest cell temperature |
|  | Monitor Center Overview p.9 | `Min. Temp` (per battery) | glossed as the cell number with the lowest temperature |
| IR 105 BMSFWUpdateState | Modbus PDF p.11 | `BMSFWUpdateState` | 1 upgrading, 2 upgrade successful, 3 upgrade failed |
|  | others | — | silent |
| IR 106 CycleCnt_BMS | Modbus PDF p.11 | `CycleCnt_BMS` | number of charge and discharge cycles |
|  | 12000XP HMI | `CycleCnt:` Data › Battery p2 | plain integer |
|  | 12000XP manual p.49 | `CycleCnt` | the battery's number of charge/discharge cycles |
|  | 18kPV LCD | `CycleCnt` Data › Battery (p13) | count |
|  | 18kPV manual v2.4.2 p.76 (incl. LCD Menu Map p.14) | `CycleCnt` (figure); Menu Map glossary | battery cycle count |
|  | Lux SNA-US 12K manual p.28 (12000XP) | Battery (2) page | lists the number of charge/discharge cycles |
|  | Monitor Center Overview p.9 | `Cycle Count` (per battery) | how many full charge-discharge cycles the battery has done |

| field | our description vs the Monitor Center |
|---|---|
| IR 96 BatParallelNum | agrees |
| IR 97 BatCapacity | agrees on the meaning; its "remaining" gloss doesn't fit a capacity, which this register is |
| IR 101 MaxCellVolt_BMS | corrects: the register holds the voltage, not the cell number the Overview glosses, and it's one bank-wide value where the Overview lists it per battery |
| IR 102 MinCellVolt_BMS | corrects: as IR 101 |
| IR 103 MaxCellTemp_BMS | corrects: as IR 101 (the temperature, not a cell number) |
| IR 104 MinCellTemp_BMS | corrects: as IR 103 |
| IR 106 CycleCnt_BMS | adds: the bank-wide value is the highest pack count (12000XP live); the Overview lists it per battery |

The documents above are silent on IR 81-95, 98-100 and 105. The site's [data and live pages](../../../65-monitor-center-working-mode.md#what-the-data-pages-gave-the-ratings) aren't: they have `MaxChgCurr(A)`,
`MaxDischgCurr(A)`, `ChargeVoltRef(V)`, `DischgCutVolt(V)`, `BatStatusInv`, `BatCurrent(A)`, `BMSEvent1`, `BMSEvent2` and `BMSFWUpdateState`. The `BatStatus` columns are only
the Modbus PDF's names again.

<a id="ir-87-the-bms-permits"></a>
### IR 87: the BMS permits

The site shows three BMS states for a lithium battery, and the high byte of IR 87 carries the battery's CAN frame `0x35C`, whose byte 0 is the same three things:

| bit | meaning | seen |
|---|---|---|
| 15 | charging allowed | clear in only a few samples, below |
| 14 | discharging allowed | set in every sample |
| 13, 12 | force charge asked for, two levels | clear in every sample |

- **`0xC003` on the `ceaa-0507`:** the site showed Allowed, Allowed and OFF at that time.
- **`0x4000` on the `ceaa-0202`,** twice for some twelve minutes in the stored history: SOC was 100 %, the battery's charge limit (IR 81) 0 and its discharge limit 40 A. So
  bit 15 is the charge permit. Otherwise it read `0xC000`.
- 🟡 **Bits 13 and 12** have not been seen set on a real unit. Their meaning comes from the CAN frame.

### Working charge-voltage derivation (T11a)

IR 83 is **not** the pack's raw `0x351` charge-voltage limit. The inverter serves the **lesser** of that limit and the user's
`ChargeVoltRef` setting ([`HR 99`](battery-setup.md)):

```
IR 83 (ChargeVoltRef, 0.1 V) = min(0x351 charge-V limit, HR 99)
```

- **Black-box on `ceaa-07xx`** (`tests/arm_sim_can.py` + `arm_sim_modbus.py`): `0x351` = 0 / 100 / 560 / 600 / 1000 against HR 99 =
  520 / 574 / 590 all match `min()`. The aggregator clamps at `0x08035ba2`.
- **No separate hard clamp.** The ~57.4 V ceiling is HR 99's power-on default (`574`), not derived from the cell count: writing HR 99 =
  590 raises the ceiling to 590.
- **Our firmware** does the same in the pure function [`inv_bms_charge_volt_ref()`](../../../../src/bms/bms_limits.c)
  (`include/inv/bms_limits.h`), wired in `src/main.c` `on_can_frame`.

### How IR 81, 82 and 84 are fed

- **IR 81/82 are published.** The live capture reads 400 and 4000, stable over every steady-state poll. Only `sub_08033c10` writes
  their RAM `0x2000d7bc`/`0x2000d7be` (`0x080340ec`/`0x080340f4`): a ±2-per-step **slewed** copy of the target limits at
  `0x2000d7b8`/`0x2000d7ba`, which the BMS aggregator `fn_FreedWON` (`0x080359dc`) copies from the BMS record
  (`0x2000c4ac`/`0x2000c4b4`).
- **In the plain harness they read 0.** Sweeping the `0x351` current and discharge-voltage fields, and HR 100/101/102, moves neither
  them nor IR 84, even with the RTOS running (T02), all `0x351` fields fed, 30M instructions and PD8 high. In lithium mode
  `sub_08033c10` ramps only while the DSP's tag-1 record is fresh (`0x2000da3c` bit 2) and the aggregator's BMS-online bit `0x2000d7c3`
  bit 0 is set, which `fn_FreedWON` does only after 150 passes (`0x08035c60`-`0x08035c78`).
- **With both provided** (`tools/parity6k.py can N --limits`) they follow the `0x351` limits, on the 12000XP and 6000XP alike
  ([docs/56 §4.2](../../../56-6000xp-dsp-ingest-vs-12000xp.md#42-the-ir-8182-current-limit-ramp-can---limits-added-2026-12)).
- **IR 81 is cut back near full.** `sub_08033c10` scales the charge limit by `1 − 0.09 × clamp(Vbat + 1.0 V − Vref, 0..1.0 V) / 0.1 V` (`Vref` =
  IR 83), so within 1.0 V of the charge voltage it falls to 10 %. SOC cuts it further: × 0.5 from 95 %, × 0.25 at 100 %, with a 3.0 A
  floor (static trace, constants the same on both images). This was the "extra cap" seen earlier: 87 against a target of 872.
- **IR 84 depends on the battery protocol** (HR 0 bits 10-14). The aggregator copies BMS-record `0x2000c534` (`+0xec`) to `0x2000d7b6`,
  and each protocol has its own decoder that fills the record. With lithium brand 7 or 14, IR 84 = the `0x351` discharge-voltage
  field. With brands 0, 1, 2, 6 and 8 nothing writes it and IR 84 stays 0, as in the live capture (the decoders are around
  `0x08022926` and `0x08023e44`, without the store, and `0x08023980`, with it at `0x080239cc`). The 6000XP does the same. The lead-acid
  branch writes the constant 300 there.
- **IR 98 depends on it too:** it follows the `0x356` current with brands 0, 1, 2, 6 and 8, and stays 0 with 7 and 14. Brands 3, 9 and 13 gave
  0 for IR 81, 82, 84 and 98 with these standard frames; they probably expect other frame IDs (not checked).
- **Our firmware** leaves IR 81, 82 and 84 at `0` rather than fake them.

### IR 98 is 0.1 A

The Modbus PDF (p.10) says 0.01 A. Four things say 0.1 A, and none supports the PDF:

- **The pack** builds the `0x356` current in 0.1 A ([`bms_can_map.h`](../../../../include/inv/bms_can_map.h), a byte-exact read of its frame
  builder; positive = charging).
- **All three inverters pass it on unscaled.** 12000XP: the parser stores it at `0x08023110`, the decoder copies it to the BMS record at
  `0x08022940`, and IR 98 = the raw signed value in emulation. 6000XP: the same value on every run. 18kPV: parser `0x0802dd50`, copy
  `0x0802b902`, which is the RAM IR 98 serves.
- **The 18kPV LCD** renders that same value as 0.1 A (`Ibat`, [IR 97 and 98 on the 18kPV LCD](#ir-97-and-98-on-the-18kpv-lcd)).
- **The PDF's 0.01 A is already wrong** for IR 81 and 82 in the same table, by the 12000XP HMI.

Still missing: a real-unit reading under load. The live capture is idle (0), so it can't confirm the scale or the sign.

### Trace evidence (12000XP)

- **Modbus end** (`tools/reg_ram_trace.py`, getter `sub_0801deec`, all raw `0x1234 → 0x1234` unless noted): IR 81 `0x2000d7bc`, 82 `0x2000d7be`, 83 `0x2000d7b4`, 84 `0x2000d7b6`, 85-89 `0x2000d70c…d714`, 90-94 USART2 bank `0x2000cf18/cf14/cf20`, 95 `0x2000d7c2` (u8), 96 `0x2000d722`, 97 `0x2000d7c0`, 98 `0x2000d724`, 99-104 `0x2000c53e…c548`, **105 `0x2000ce68` ÷10**, 106 `0x2000c550`.
- **IR 105:** probe `0x1234 → 0x01d2`. `tools/ramxref.py` finds no writer for its word, and the docs/33 tag table has none either.
- **HMI end** (`tools/hmi_data_trace.py`, Battery filler `sub_0800ded2`): `Vchgref` ← `d7b4`, `Vcut` ← `d7b6`, `Vcellmax/min` ← `c542/c544` ÷100, `Tcellmax/min` ← `c546/c548` as |s16| with fmt 7/8 by sign, `CycleCnt` ← `c550`, `BatCapacity` ← `d7c0` ×10, `Imaxchg/Imaxdischg` ← `d7bc/d7be`, `BMSEvent1/2` ← `c53e/c540`, `BatState` ← `d7c2`. Every one is the same RAM the register getter reads.
- **Battery-type gate:** the filler checks the settings halfword `0x2000c867` (served raw as HR 0) bits 8-9; at the default value (2) the rows use the formats above. Any other value switches SOH, Vcut, Vcellmax/min, Tcellmax/min, CycleCnt, BMSEvent1/2 to format code 21 (Vchgref, BatCapacity, Imaxchg/Imaxdischg keep theirs). **Proven on screen:** with the battery type set to lead-acid through the HMI's own Common › SET, Data › Battery shows `-` for exactly those rows (SOH, Vcut, Vcellmax/min, Tcellmax/min on p1; CycleCnt, BMSEvent1/2 on p2).
- **Lead-acid sources** (`fn_FreedWON` lead-acid branch @`0x08035d54`..`0x08035dc2`): with no BMS, the summary block is filled from the settings. IR 97 / `BatCapacity` ← HR 147 (seeded `c8cc=234` → `BatCapacity: 234.0Ah`; over Modbus IR 97 = 234). IR 83 / `Vchgref` ← HR 99, HR 144 in float (stage 3) or HR 149 in equalize (stage 4); renders `56.4V` / `53.1V` / `57.3V` checked. IR 81/82 sources ← HR 101/102 (`+0x8c/+0x8e`). `d7b6` (IR 84 `Vcut`) ← constant 300. IR 95 `BatState` = 3. See [battery-setup](battery-setup.md#how-the-battery-type-is-selected), [battery-setup](battery-setup.md).
- **Render check** (Data › Battery p2, keys `PA11,PA8,PA11,PA8,PA11,PA8`): seeded `d7bc=400, d7be=4000, c550=9, d7c0=560, c53e=0x0102, c540=0x0408` (`--reseed`) → `CycleCnt: 9`, `BatCapacity: 560.0Ah`, `Imaxchg: 40.0A`, `Imaxdischg: 400.0A`, `BMSEvent1: 258`, `BMSEvent2: 1032`. These are the same RAM words the IR 81/82/97/99/100/106 getters read raw. (IR 97's RAM is the Ah value; the filler ×10 feeds fmt 6.)
- **Render check** (Data › Battery p1): seeded `d7b4=576, d7b6=461, c542=3456, c544=3301, c546=253, c548=0xFFCC, d7c2=0x11` → `Vchgref: 57.6V`, `Vcut: 46.1V`, `Vcellmax:3.4V`, `Vcellmin:3.3V`, `Tcellmax:25.3°C`, `Tcellmin:-5.2°C`, `BatState:17`.
- **Aggregator** `fn_FreedWON` (`0x080359dc`): copies the BMS record at `0x2000c448` into the `0x2000d7b0` block (`d7b4` ← `c4a2` clamped to the HR 99 setting; `d7b6` ← `c534`; `d7c0` ← u32 `c520` ÷100; `d7b8/d7ba` ← `c4ac/c4b4`; `d7c2` ← `c53d` with bit-0 masking). IR 81/82 are then slewed from `d7b8/d7ba` by `sub_08033c10`.
- **Live** (§2d capture, all steady-state polls identical except cell mV jitter): IR 81=400, 82=4000, 83=560, 84=0, 85/86=0, 87=`0xC000`, 88/89=0, 95=2, 96=2, 97=560, 98=0, 99/100=0, 101=3402, 102=3376, 103=80, 104=60, 105=0, 106=9.

### IR 97 and 98 on the 18kPV LCD

The telemetry filler `sub_08033d4c` reads both RAMs only in its lithium branch. A static search misses that: `dwin_vp_trace.py` saw no read
for VP `5092`, because the cold boot has Battery type 0 (HR 0 bits 8-9).

**IR 97:**

- `0x080343c6`-`0x080343e6`: if `0x200088ed` bits 0-1 (HR 0 bits 8-9) = 2, it stores u32 `0x200077b0` ÷ 100 into `0x200098e4`. Otherwise it
  branches to `0x08034460`, the lead-acid source. ✅ With lead-acid the screen shows HR 204, but IR 97 still comes from the BMS store: 0, or the last lithium battery's value until a restart (emulated, App `0x1B`).
- `0x080344e2`-`0x08034506`: `0x200098e4` goes byte-swapped into the shadow word for VP `5092`.
- Seeded with Battery type 2: `0x200077b0` = 28000 / 56000 / 123456 gives IR 97 = VP `5092` = 280 / 560 / 1234. With Battery type 0 or 1, VP
  `5092` stays 0 while IR 97 still serves the same RAM.

**IR 98:**

- `0x080343e8`-`0x0803445a`, with a lithium battery: if `0x200096e4` bit 1 is clear and the Lithium brand (HR 0 bits 10-14) is below 30, the
  filler copies s16 `0x20007732`, byte-swapped, into VP `5022`. Otherwise it computes `Ibat` from a power word × 10 ÷ `Vbat`
  (`0x200099de`). What flag bit 1 means isn't traced.
- Seeded with Battery type 2, brand 1, flag clear: `0x20007732` = 123 / −250 / 4660 gives IR 98 = VP `5022` = 123 / −250 / 4660. With the
  flag set, brand 30, or Battery type 0 or 1, VP `5022` stays 0 here while IR 98 still serves the RAM.

#### Real-unit monitoring log (12000XP)

> Source: the site's stored history of two physical units, `ceaa-0202` and `ceaa-0507`, two days each, 1042 samples
> ([docs/65](../../../65-monitor-center-working-mode.md#the-live-data-page-and-the-stored-history)). Its `batStatus0`-`9` and `batStatusInv` columns are IR 85-95:
> the [raw capture](../provenance.md#real-unit-dongle-captures) `12000xp-normal.pcap` holds the same words at those registers. Black-box evidence, which doesn't change the ratings.

✅ **IR 90-94 follow the inverter's mode, not the battery,** which fits [their trace to the DSP](../../../71-xp-status-words.md). Each row held in all 1042 samples:

| mode | IR 90 | IR 91 | IR 92 | IR 93 | IR 94 |
|---|---|---|---|---|---|
| on-grid | `0x327C` | `0xABBF` | `0x030F` | `0xE0F0` | `0x00B5` |
| on-grid, inside the AC charge window | `0x327C` | `0xABBF` | `0x030F` | `0xE0F0` | `0x10BD` |
| the same, and charging | `0x327D` | `0xABBF` | `0x030F` | `0xE0F0` | `0x10BD` |
| off-grid | `0x1270` | `0xABBF` | `0x000F` | `0xE8F0` | `0x00A5` |

- **IR 94 bits 3 and 12 are the AC charge window.** On the `ceaa-0507` they were set from 09:00 to 17:00, which is its HR 68 and 69, and stayed set after the battery
  was full. The `ceaa-0202` had 01:00 to 07:00. Its setting wasn't read, so there it is an inference.
- **IR 90 bit 0 is AC charging.** It moves with IR 14 bit 13.
- **The off-grid bits:** AC relay open (IR 90 bits 2, 3 and 13), relay check dropped (IR 92 bits 8-9), output trim (IR 93 bit 11) and the AC First window over (IR 94
  bit 4), from the [bit tables](../../../71-xp-status-words.md). Both units only went off-grid when their AC First window ended.

### Conflicts

- **IR 87 low byte, 12000XP:** in the harness it equals IR 95. The live capture reads IR 87 = `0xC000` with IR 95 = 2, which contradicts
  that. ✅ **Resolved 2026-12:** the App applies later limits, such as a full battery, to IR 95 only ([docs/72](../../../72-battery-status-words.md)). The history shows it too: on the `ceaa-0507`, IR 87 stayed at `0xC003` while IR 95 moved between 2 and 3, so the two aren't copies.
- **IR 90 and 95, 18kPV:** ✅ **resolved 2026-12:** they are served, and `0xC0` / `0x40` is the battery's permit byte `0x35C` ([docs/72](../../../72-battery-status-words.md)). The earlier
  trace said that `FAAB-1Bxx` serves a constant 0 there, but the site's history of a `FAAB-1B1C` shows `batStatus5` as `0xC0` or
  `0x40` and `batStatusInv` as 3 or 2. Both lose a bit exactly when the BMS charge limit (IR 81) is 0. That is `0x35C` bit 7.
- **IR 90-94 and IR 105, 12000XP:** the Modbus PDF's names don't match what the image serves. The remark in the IR 108-112 file that the
  BMS temperature "lands on IR 105" isn't supported by this trace.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

Battery CAN → Modbus, end-to-end in [`test_arm_sim.py`](../../../../tests/test_arm_sim.py) `test_can_battery_telemetry_reaches_modbus` (each frame → right register, right scaling), `test_bms_telemetry_block_tracks_updates` (sweeps the IR 83-103 block with two different telemetry sets and proves it is a **live** mirror, not a one-shot cache), and `test_bms_charge_volt_ref_clamps_to_setting` (T11a: the setting-wins branch of the IR 83 derivation), driven by the CAN injector [`arm_sim_can.py`](../../../../tests/arm_sim_can.py):

- **IR 83 (ChargeVoltRef):** min(0x351 charge-voltage limit, HR 99) — the working reference. The BMS-wins branch (limit below HR 99 → passes through) is in the two telemetry tests (HR 99 raised over the wire); the setting-wins branch (limit above HR 99 → clamped) is `test_bms_charge_volt_ref_clamps_to_setting`; the `min()` boundaries are swept exhaustively by the host test [`test_bms_limits.c`](../../../../tests/test_bms_limits.c) (13 checks).
- **IR 96 (BatParallelNum):** 0x359 module count.
- **IR 98 (BatCurrent_BMS):** 0x356 signed current.
- **IR 99 / 100 (FaultCode_BMS / WarningCode_BMS):** 0x359 protection / alarm bitfields.
- **IR 103 (MaxCellTemp_BMS):** 0x356 signed temperature.
- **IR 4, 5, 62 bit 0, 81-83, 87, 95-104, 106 with a battery's own firmware on the bus:** [`test_bms_link_factory_only.py`](../../../../tests/test_bms_link_factory_only.py)
  (**factory images only**): readings, permits, protection bits, and the cable unplugged on and off grid.
- **IR 95-98 with two batteries' own firmware:** [`test_bms_packs_factory_only.py`](../../../../tests/test_bms_packs_factory_only.py)
  (**factory images only**): pack count, sums, and the cable between them unplugged.
- **IR 97 / 101 — quirk coverage (docs/31 Q2 / Q1, T11c):** the factory *misfiles*
  into these — `0x359` "PN" marker → IR 97 = `0x4E50`, `0x355` high-res SOC →
  IR 101 = `7700` — asserted in [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py)
  `test_bms_frame_misfiling_quirks_q1_q2`; our firmware leaves both `0`, asserted in
  [`test_arm_sim_self_only.py`](../../../../tests/test_arm_sim_self_only.py)
  `test_bms_frame_misfiling_quirks_not_reproduced`. An EG4 battery really sends its capacity and highest cell in those bytes
  ([docs/86](../../../86-live-battery-firmware.md)), so for it the factory's values are right. The `0x35A` frame (Q3) is shown
  to reach **no** register by `test_bms_alarm_b_reaches_no_register_q3` (factory) /
  `test_bms_alarm_b_not_decoded` (ours).

The decoder behind these is swept exhaustively by the host unit test
[`test_bms_can.c`](../../../../tests/test_bms_can.c) (46 checks): every decoded field,
its endpoints and signedness, the per-frame DLC guards, frame independence, and
rejection of unknown/control IDs.

**IR 81, 82, 84 and 98 across both images:** not a test, but `tools/parity6k.py can N --limits [--brand B]` drives them on the 12000XP and
6000XP factory images and compares ([docs/56 §4.2](../../../56-6000xp-dsp-ingest-vs-12000xp.md#42-the-ir-8182-current-limit-ramp-can---limits-added-2026-12)).

**Not driven yet (so deliberately not asserted):** IR 81/82 (max charge/discharge
current), IR 84 (discharge cut-off), IR 102 (min cell voltage), IR 104
(min cell temp), IR 106 (cycle count). (IR 97/101 are covered above as the Q1/Q2
misfiling quirks, not as genuine capacity/cell-voltage data.) The CAN fields exist in the pack frames
(e.g. 0x351 carries all four V/I limits, [`bms_can_map.h`](../../../../include/inv/bms_can_map.h))
but our decoder ([`src/can/bms_can.c`](../../../../src/can/bms_can.c)) does not yet
extract them. The factory does publish IR 81/82/84
([how they are fed](#how-ir-81-82-and-84-are-fed)); the plain test harness just doesn't meet the conditions. (Unit note: the 0x356 current
is [0.1 A](#ir-98-is-01-a), while our decoder's comments still say 0.01 A; the value passes through 1:1 regardless.)

## History

- 2026-12: the battery and DSP status words got [bit tables](../../../72-battery-status-words.md). `SafetyWord1`-`3` became `DspStatus1`, `DspStatus2` and `AppRequest`, on the 12000XP
  and the 6000XP, because the words are made in the DSP and the App. IR 85-89 and 95 on the XP models, and IR 90-96 on the 18kPV and XR 60, changed notes or ratings with them.
- 2026-12: IR 90-94 and IR 105 were split into one row per meaning. On the 12000XP they went from conflict to low as `SafetyWord1`-`3` and
  `DspWord105`: the evidence didn't change, the conflict was only with the Modbus PDF's name.
- 2026-12: IR 81 and 84 on the 6000XP raised from low to very high and IR 82 from low to high, by ARM-parity rule A. IR 81/82 had failed it (6/12 and
  7/12 runs) because the harness never kept the BMS link-alive flag set, so the 6000XP's ramp didn't run.
- 2026-12: IR 98 on the 12000XP (was conflict, on the scale) and the 6000XP (was low) set to high by user override, after the scale was settled as 0.1 A.
- 2026-12: IR 81-84, 97-102 and 106 on the 18kPV raised from medium to very high. First the names, from the older manuals' Data ›
  Battery figure; then the units, from the LCD Menu Map. A re-rating pass had put IR 81-84, 99-104 and 106 down from high to medium,
  because the current manual doesn't describe that page. IR 103/104 came back with the figure, whose labels carry °C.
- 2026-12: IR 97 and 98 on the 18kPV had been low, because the static trace found no LCD field; the lithium branch was then found
  ([details](#ir-97-and-98-on-the-18kpv-lcd)).
- 2026-12: IR 83, 101-104 and 106 on the 6000XP raised from low to very high, IR 99 and 100 from low to high, and IR 87 and 96 from
  low to medium, all by ARM-parity rule A.
- IR 81/82 scale on the 12000XP was rated high/conflict (Modbus PDF 0.01 A) until the HMI render proved 0.1 A.
- IR 81/82 were called a map gap of `ceaa-07xx`, because the harness read 0. The live capture disproved it
  ([how they are fed](#how-ir-81-82-and-84-are-fed)).
- The lead-acid Data › Battery page first rendered empty. That was a harness bug, since fixed (an exception taken inside an IT block,
  docs/28).
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): IR 87 and 96 on the 12000XP and 6000XP went from medium to high. IR 98's evidence there went from medium to high too, so its user override was retired.
