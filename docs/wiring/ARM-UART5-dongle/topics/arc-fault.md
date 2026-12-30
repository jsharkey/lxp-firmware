# PV arc-fault detection (AFCI)

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 18kPV IR 140-152, HR 180, 602; 6000XP IR 144, HR 180, 602; XR 60 IR 148, 150-152, HR 180; GridBOSS IR 140-152.

**Also on this subject:**

- [function-switches-2](function-switches-2.md): HR 179 b2 Clear PV arc fault; HR 179 b12 PV arc detection, enable

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 140 | AFCI_CurrCH1 | 12000XP, 6000XP | AFCI current CH1 | The arc-fault board's current for this PV channel. 0 with PV Arc off or no board. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 140 | VgridL1N | 18kPV, XR 60 | Grid L1-N voltage | Split-phase grid voltage, L1 to neutral. **18kPV:** Only from App 0x17: 0 on 0x0D-0x16, and something else on 0x0A. | HMI trace |
| IR 141 | AFCI_CurrCH2 | 12000XP, 6000XP | AFCI current CH2 | The arc-fault board's current for this PV channel. 0 with PV Arc off or no board. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 141 | VgridL2N | 18kPV, XR 60 | Grid L2-N voltage | Split-phase grid voltage, L2 to neutral. **18kPV:** Only from App 0x17: 0 on 0x0D-0x16, and something else on 0x0A. | HMI trace |
| IR 142 | AFCI_CurrCH3 | 12000XP, 6000XP | AFCI current CH3 | The arc-fault board's current for this PV channel. 0 with PV Arc off or no board. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 142 | InvRecCurrLimit | 18kPV, XR 60 | Inverter / rectifier current limit | Two current limits, one byte each. Manufacturer debug data. Bits 0-7: Inverter current limit; Bits 8-15: Rectifier current limit. **18kPV:** Only from App 0x17: 0 on 0x0D-0x16, and something else on 0x0A. | HMI trace |
| IR 143 | AFCI_CurrCH4 | 12000XP, 6000XP | AFCI current CH4 | The arc-fault board's current for this PV channel. 0 with PV Arc off or no board. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 143 | DisChgCurrLimit | 18kPV, XR 60 | Discharge / charge current limit | Two current limits, one byte each. Manufacturer debug data. Bits 0-7: Discharge current limit; Bits 8-15: Charge current limit. **18kPV:** Only from App 0x17: 0 on 0x0D-0x16, and something else on 0x0A. | HMI trace |
| IR 144 | LimitReason | 18kPV, XR 60 | Inverter / rectifier and discharge / charge limit reasons | Two debug codes, one byte each. The values are undocumented. Bits 0-7: Inverter / rectifier limit reason; Bits 8-15: Discharge / charge limit reason. **18kPV:** Only from App 0x17: 0 on 0x0D-0x16, and something else on 0x0A. **XR 60:** In the high byte, what limits discharging: 0 = not discharging, 1 = the rating or HR 65, 2 and 6 = limit words of the DSP, 3 = SOC or voltage (read only), 4 = the battery's current limit, 5 = no battery voltage. | HMI trace |
| IR 144 b0-3 | AFCIFlag.ArcAlarmCH1-4 | 12000XP, 6000XP | PV arc alarm, CH1-CH4 (latched) | Latched arc alarm, bit n = channel n+1. Set when that channel's arc level exceeds HR 180, if the channel is enabled in HR 602. Raises W002 and nothing else. Clears on PV Arc Fault Clear, PV Arc off or a boot, not on link loss. **12000XP:** By default only CH2 and CH4 are enabled (HR 602 = 10). **6000XP:** By default only CH2 and CH4 are enabled (HR 602 = 10). | HMI trace |
| IR 144 b4-7 | AFCIFlag.SelfTestResultCH1-4 | 12000XP, 6000XP | AFCI self-test fail, CH1-CH4 | Per-channel self-test failure, by the Modbus PDF. Always 0 where we looked, as no code sets it. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 145 | AFCI_ArcCH1 | 12000XP, 6000XP | Real-time arc level CH1 | The arc-fault board's real-time arc level for this PV channel, in the same (unnamed) unit as HR 180. | HMI trace |
| IR 145 | StatusPre_SubStatus | 18kPV, XR 60 | Previous status and sub-status | Two debug status bytes. The values are undocumented. Bits 0-7: Previous status; Bits 8-15: Sub-status. **18kPV:** Only from App 0x17: 0 on 0x0D-0x16, and something else on 0x0A. | HMI trace |
| IR 146 | AFCI_ArcCH2 | 12000XP, 18kPV (unconfirmed), 6000XP | Real-time arc level CH2 | The arc-fault board's real-time arc level for this PV channel, in the same (unnamed) unit as HR 180. **18kPV:** The name is true only on App 0x0A. From App 0x17 it is internal DSP flags, and from DSP 0x20 a counter of changes on one input pin. 0 on App 0x0D-0x16. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 146 | GenRelayCount | XR 60 | Generator relay change count | A count of changes on the hardware input that follows the generator / smart-port relay. | firmware trace |
| IR 147 | AFCI_ArcCH3 | 12000XP, 18kPV (unconfirmed), 6000XP, XR 60 | Real-time arc level CH3 | The arc-fault board's real-time arc level for this PV channel, in the same (unnamed) unit as HR 180. **18kPV:** When the firmware is older than FAAB-17xx (HR 9 high byte below 0x17). Only on App 0x0A; 0 on 0x0D-0x16. **XR 60:** Always 0. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 147 | BuildNumbers | 18kPV | Firmware build numbers | They tell apart builds with the same version number. The name is ours. Bits 0-7: DSP build; Bits 8-15: App build. **18kPV:** When the firmware is FAAB-17xx or newer (HR 9 high byte 0x17 and up). Both bytes start again with each version. | firmware trace |
| IR 148 | AFCI_ArcCH4 | 12000XP, 18kPV (unconfirmed), 6000XP | Real-time arc level CH4 | The arc-fault board's real-time arc level for this PV channel, in the same (unnamed) unit as HR 180. **18kPV:** When the firmware is older than FAAB-20xx (HR 9 high byte below 0x20). Only on App 0x0A; 0 after that. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 148 | RelayGridReason | 18kPV, XR 60 | Relay-open and grid-not-OK reasons | Two debug codes, one byte each. The notes list the values that are known. Bits 0-7: Why the grid relay last opened; Bits 8-15: Why the grid or generator connection isn't accepted (1-12). **18kPV:** When the firmware is FAAB-20xx or newer (HR 9 high byte 0x20 and up). Needs DSP 0x20 or later too. Both bytes keep the last reason. Low byte: 1 grid not wanted, 2 grid not accepted, 3 fast grid loss, 4 fault, 5 the generator is used instead. High byte: 1 voltage or frequency trip, 3 grid waveform far off its expected shape, 6 generator not ready, 9 still waiting to reconnect, 11 ready for off-grid running; 12 is open. | firmware trace |
| IR 149 | AFCI_MaxArcCH1 | 12000XP, 18kPV (unconfirmed), 6000XP | Maximum arc level CH1 | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. **18kPV:** When the firmware is older than FAAB-21xx (HR 9 high byte below 0x21). Only on App 0x0A; 0 after that. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 149 | LcdUpdateResult | 18kPV | LCD file update result | How the last update of the screen's own files went: bits 0-4 done, 5 couldn't start, 6-10 failed, 11-13 the step, 14 running. The name is ours. **18kPV:** When the firmware is FAAB-21xx or newer (HR 9 high byte 0x21 and up). Read in the App's code. | firmware trace |
| IR 149 | BatFWUpdateResult | XR 60 | Battery firmware update result | Result flags for five device types, read from the code only. Bits 0-4: Update done; Bits 5-9: Update failed. | firmware trace |
| IR 150 | AFCI_MaxArcCH2 | 12000XP, 18kPV (unconfirmed), 6000XP | Maximum arc level CH2 | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. **18kPV:** The name is true only on App 0x0A. Then 0, and from 0x25 trouble flags of a firmware update. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 150 | DspStartFlags | XR 60 | DSP start-up flags | Internal flags set while the inverter starts up or updates its DSP, read from the code only. | firmware trace |
| IR 151 | AFCI_MaxArcCH3 | 12000XP, 18kPV (unconfirmed), 6000XP | Maximum arc level CH3 | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. **18kPV:** When the firmware is older than FAAB-26xx (HR 9 high byte below 0x26). Only on App 0x0A and 0x25; 0 on the others. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 151 | OcpCount | 18kPV | Over-current trip count | How many times the hardware over-current protection has cut the power stage's output since the DSP started. A long over-current adds many. Wraps at 65535. **18kPV:** When the firmware is FAAB-26xx or newer (HR 9 high byte 0x26 and up). Older firmware has this count at IR 67. | HMI trace |
| IR 151 | ParallelStartReason | XR 60 | Parallel-start block reason | Why a parallel system isn't allowed to start (1-13). 2, 3 and 4 go with warnings 12, 13 and 15; the rest aren't decoded. **XR 60:** Why off-grid output isn't allowed: 1 = a fault blocks it although HR 21 bit 0 is on; 2, 3, 4 = HR 21 bit 0 is off and fault bit 12, 13 or 15 is set; 5 = no parallel unit known; 6 = GridBOSS state 2-3; 11, 12, 13 = cases of a parallel system. 7-10 weren't reached. | firmware trace |
| IR 152 | AFCI_MaxArcCH4 | 12000XP, 18kPV (unconfirmed), 6000XP | Maximum arc level CH4 | The arc-fault board's own maximum arc level for this PV channel, in the same unit as AFCI_ArcCH1. **18kPV:** Only on App 0x0A and 0x25-0x27. From 0x2A the number of arc-fault events, and 0 on the others. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 152 | ArmEventCount | XR 60 | Internal event counter | Counts events in one module of the ARM firmware, 1 to 65534. Which events is not known. | firmware trace |

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 180 | AFCIArcThreshold | Arc threshold | An arc reading above this latches an arc fault (IR 144). It is in the units of IR 145-148. **12000XP:** A restart resets 0, and anything from 32768, to 150. **18kPV:** No effect on App 0x0D-0x23. On 0x2A it is read-only and follows the arc-fault board. **6000XP:** An arc reading above it raises the alarm (IR 144), for the channels in HR 602. **XR 60:** 0 until HR 1000 is set: then 40 for 1 and 10 for 2. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 602 | AFCIChannelMask | PV arc-fault channels | Which PV inputs can raise the arc-fault alarm, one bit per channel. The name is ours. **12000XP:** Bit 0 is channel 1. By default only channels 2 and 4 can raise the alarm. **6000XP:** Bit 0 is channel 1. By default only channels 2 and 4 can raise the alarm. **18kPV/GridBOSS:** Not served. | firmware trace |

<!-- End of the generated part. -->

### IR 140-152 — AFCI (PV arc-fault detector) currents, flags and arc levels

`models` says where a row applies; a register with two meanings has two rows ([rules](../provenance.md#registers-whose-meaning-differs)).

## Behavior

### IR 140-152 — AFCI (PV arc-fault detector) currents, flags and arc levels

- **IR 140-145 mean something else on the 18kPV and the XR 60.** On the 18kPV IR 140/141 are the grid L1-N / L2-N voltages (0.1 V; the 12000XP has
  those at IR 193/194), IR 142/143 pack two current limits each (one byte each, A), and IR 144/145 are engineering codes. The
  12000XP and 6000XP serve AFCI data here. A downstream map needs per-model fields:

  | | 12000XP, 6000XP | 18kPV | XR 60 |
  |---|---|---|---|
  | IR 140, 141 | AFCI current CH1, CH2 | grid L1-N, L2-N voltage, 0.1 V | the same as the 18kPV |
  | IR 142, 143 | AFCI current CH3, CH4 | inverter / rectifier and discharge / charge current limits, A | the same as the 18kPV |
  | IR 144 | arc alarm flags | limit reason codes | limit reason codes |
  | IR 145 | arc level CH1 | previous status, sub-status | previous DSP state, a code |
  | IR 146-152 | arc levels CH2-4, maximum arc levels | served, not traced | IR 146 relay count, IR 148 and 151 reason codes, IR 149 battery update results, IR 150 flags, IR 152 a counter; IR 147 is always 0 |
- **On the 12000XP and 6000XP everything reads 0** with PV Arc off (HR 179 bit 12) or no AFCI board.
- **Arc levels (IR 145-152) have no unit.** They are the AFCI board's own raw figures, in the same units as HR 180.
- **IR 144 bits 0-3 are latched alarms, and warning only.** They compare IR 145-148 with HR 180. Bits 8-15 are reserved in the
  Modbus PDF.
- **By default only CH2 and CH4 can raise an alarm** on the 12000XP and 6000XP (mask in the unpublished HR 602).
- ⚠️ **A 6000XP updated from App `0x0A`-`0x0C` keeps HR 602 = 5**, so it watches CH1 and CH3 instead
  ([docs/31 Q67](../../../31-factory-quirks.md)).
- ⚠️ **12000XP, and 6000XP from App `0x0D`: HR 17 = 1 stops arcs from latching**, with no sign of it
  ([docs/31 Q62](../../../31-factory-quirks.md)).
- ⚠️ **18kPV and XR 60: a factory reset (HR 11 = 2) turns PV arc-fault detection off**, except on 18kPV App `0x25`
  ([docs/31 Q66](../../../31-factory-quirks.md)).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 140 | AFCI_CurrCH1 | mA | 1 | 0 | no | medium | no |
| IR 141 | AFCI_CurrCH2 | mA | 1 | 0 | no | medium | no |
| IR 142 | AFCI_CurrCH3 | mA | 1 | 0 | no | medium | no |
| IR 143 | AFCI_CurrCH4 | mA | 1 | 0 | no | medium | no |
| IR 144 b0-3 | AFCIFlag.ArcAlarmCH1-4 | — | — | — | yes (via W002) | high | no |
| IR 144 b4-7 | AFCIFlag.SelfTestResultCH1-4 | — | — | — | no | low | no |
| IR 145 | AFCI_ArcCH1 | raw | 1 | 0 | no | medium | no |
| IR 146 | AFCI_ArcCH2 | raw | 1 | 0 | no | medium | no |
| IR 147 | AFCI_ArcCH3 | raw | 1 | 0 | no | medium | no |
| IR 148 | AFCI_ArcCH4 | raw | 1 | 0 | no | medium | no |
| IR 149 | AFCI_MaxArcCH1 | raw | 1 | 0 | no | medium | no |
| IR 150 | AFCI_MaxArcCH2 | raw | 1 | 0 | no | medium | no |
| IR 151 | AFCI_MaxArcCH3 | raw | 1 | 0 | no | medium | no |
| IR 152 | AFCI_MaxArcCH4 | raw | 1 | 0 | no | medium | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 180 | AFCIArcThreshold | — | 1 | 0 | no | medium | Modbus 0-65535 (150) |
| HR 602 | AFCIChannelMask | bits | — | — | no | low | Modbus 1-15 (10) |

<!-- End of the generated part. -->

### IR 140-152 — AFCI (PV arc-fault detector) currents, flags and arc levels

> Firmware: `ceaa-07xx`.

#### Where the data comes from

**An external AFCI board polled by the ARM over UART4** (`0x40004c00`, the "open"
RS-485 link in [`ARM-UART4-open`](../../ARM-UART4-open.md)). This identifies one
UART4 peer: when the config bit `0x2000c869` bit 0 is set (the low bit of the
unpublished HR 1, default `11` → set; the factory's hidden Settings › Debug tab labels
this bit `Measurement`, `Meter` = 0 / `CT` = 1, see
[provenance.md](../provenance.md#settings-mode-re-crawl-which-fields-no-page-draws-2026-12))
**and PV Arc is on** (HR 179 bit 12), the
UART4 task `sub_0803dd04` runs as a **Modbus RTU master**. Every third task tick
the builder `sub_0803d96c` sends a standard RTU read, `01 03 <start> 0004 <CRC>`,
and the parser stores the 4-word reply:

| poll (`0x2000db61` state) | board registers | RAM written | served as |
|---|---|---|---|
| 0 → 5 | 0-3 | `0x2000d6d0..d6d7` | IR 140-143 currents |
| 5 → 12 | 5-8 | `0x2000d6da..d6e1` | IR 145-148 real-time arc |
| 12 → 0 | 12-15 | `0x2000d6e8..d6ef` | IR 149-152 max arc |

Each response word is big-endian on the wire (standard Modbus RTU, `01 03 08 …`).
The UART4 frame parser `sub_0803da78` stores it in host order, and the IR getter
serves it **raw**. **Proven black-box**: a fake board on UART4
([`tests/arm_sim_uart4.py`](../../../../tests/arm_sim_uart4.py)) answers the factory's
own polls, and the values come back unchanged over Modbus ([Test coverage](#test-coverage)).

**Nothing on screen shows the values.** No Data-menu row shows any IR 140-152 value, and no Settings page reads HR 180 (watched RAM
reads over a full Settings crawl). The HMI shows only the [warnings](#warnings).

#### How IR 144 works

- **Computed on the ARM, not read from the board.** After each real-time-arc poll, `sub_0803d90c` sets bit *n* when
  `(s16) AFCI_ArcCH(n+1) > (s16) HR 180` (**strictly greater, signed**).
- **Masked by the channel-enable byte `0x2000c88e`**, then **ORed** into the latch byte `0x2000db62`, unless `0x2000c876` bit 0 is
  set. (The getters of HR 17 and the unpublished HR 607 also read that byte; which of their bits is bit 0 was not traced.)
- **The mask is the unpublished HR 602:** default `10` = `0b1010`. A write accepts 1-15 and refuses 0 and 16, and the boot
  sanitizer resets 0 or ≥16 to 10. **So on a default unit only CH2 and CH4 can latch**, although the Modbus PDF implies all four
  can. An arc on CH1 or CH3 above the threshold is ignored ([`docs/31` Q20](../../../31-factory-quirks.md)). Measured: arcs
  `151, 150, 151, 151` against 150 give IR 144 = `0x08` (CH1/CH3 masked, CH2 not over).
- **The latch clears only** on `AFCIAlarmClr` (HR 179 bit 2, `sub_0801ad9a`), when the AFCI function goes off, or at boot. **It
  doesn't clear on link loss.**
- **Bits 4-7 (self-test results) can never be set on this image.** Every writer of `0x2000db62` stores 0, or ORs in `bits & mask`
  with both values ≤ 15.

#### AFCI off, link loss and clearing

| event | effect |
|---|---|
| PV Arc off (HR 179 bit 12 = 0) | no polls. The first off-tick zeroes the 32-byte block `0x2000d6d0` (IR 140-143, 145-152), the latch (IR 144) and W001/W002/W003 |
| board stops answering for 20 ticks, three times running | sets **W001** (`0x2000d80c` bit 1) and zeroes the block, but leaves the latch and W002. A good frame clears W001 |
| `AFCIAlarmClr` (HR 179 bit 2) | clears the latch and with it W002 (IR 62 bit 2); the bit self-clears and reads back 0. An arc still above the threshold re-latches on the next arc poll if PV Arc is still on (the HMI clear path) |
| any HR 179 write over Modbus (`ceaa-07`; not `ceaa-03` to `-06`) | also turns PV Arc off, so the block and W001 are cleared too. The write case (`0x08021614`) always clears bit 12 (`bics #0x1000`) before storing, and writing `0x1000` reads back 0 ([`docs/31` Q20](../../../31-factory-quirks.md)). Only the HMI can switch PV Arc on |

The HMI settings are `PV Arc:` (HR 179 bit 12, editor `sub_08008954`) and `PV Arc Fault Clear: Clear` (editor `sub_0800899c` sets
bit 2), on Settings › Application p1.

#### Warnings

- **Warning only, no protective action.** A non-zero latch sets bit 2 of the ARM-local warning word `0x2000d80c`, which
  `sub_0801a678` copies into the served WarningCode (IR 62 bit 2 = **W002**). The only readers of the latch and the arc block are
  the IR getter, the warning setter and the UART4 task, so the ARM takes **no derate or shutdown action** on an arc and sets no
  FaultCode bit. The 12000XP manual's W002 text still calls it a "fault" to clear on the LCD.
- **`0x2000d890` bit 28** (IR 126 bit 12) can also raise W002. Its setter is not found.
- **On the HMI** the latch shows as **`Warning:02`** on the overview header and **`AfciHigh`** in Notice › Alarm Status. W001 shows
  as **`AfciComFail`** ([renders](#trace-evidence-12000xp)). The 12000XP manual calls them W001 "AFCI Com failure" and W002
  "AFCI High".

#### Why these ratings

| field | basis |
|---|---|
| IR 140-143 | **medium:** firmware trace + black-box UART4 test (board regs 0-3 → IR raw) agree with Modbus PDF p.12. Scale 1 is medium too, since the word passes unchanged. **The unit mA is Modbus PDF only:** the board defines it and nothing on the ARM confirms it |
| IR 144 b0-3 | **high** for the meaning "an arc alarm is latched": latch fed from UART4 frames → HMI `AfciHigh` / `Warning:02` + 12000XP manual p.75 (Table 17.2) W002 "AFCI High" (check each PV string, then clear it on the LCD) + Modbus PDF p.12. Not very high, because the HMI renders one aggregate warning, not the per-channel bits. **Latch and clear behaviour: high** (`PV Arc Fault Clear` + 12000XP manual p.54 Fig 14.19, p.67 §16.2). **Bit *n* = CH *n+1*: medium** (firmware + black-box). **Enable mask: medium** |
| IR 144 b4-7 | **low:** Modbus PDF only; constant 0 |
| IR 145-148 | **medium:** firmware trace + black-box UART4 test (board regs 5-8 → IR raw) + Modbus PDF p.12. The firmware compares them with HR 180, which fits "real-time arc". **Unit low:** none given, same units as HR 180 |
| IR 149-152 | **medium:** firmware trace + black-box UART4 test (board regs 12-15 → IR raw) + Modbus PDF p.12. "Max" is the board's own figure; the ARM computes no maximum. **Unit low:** none given |

**IR 140-143 and 145-152 can't reach high:** no factory screen renders them, and the manual lists AFCI only as a feature ("PV Arc
Fault Protection", p.18, §8.1), with no per-channel current or arc level. Raising them would need a value on a screen, or a real AFCI
board read against the dongle, with its datasheet for the unit.

### HR 180 — arc threshold, and the clear bit

#### Writes and side-effects

- **HR 180** takes 0-65535 with no check (write case `0x08021696`; 0, 1, 149-151, 32767, 32768 and 65535 all read back). At
  boot the sanitizer `0x08013e9a` resets a value `< 1` as s16 (0 or ≥ 32768) to 150. Until then the compare is signed, so 0
  latches any arc ≥ 1 and a value ≥ 32768 latches every channel, even at arc 0 ([docs/31 Q20](../../../31-factory-quirks.md)).

#### Why these ratings (HR 180)

| field | basis |
|---|---|
| HR 180 | **medium:** `sub_0803d90c` latches IR 144 bit *n* when `(s16)` arc CH *n+1* `>` `(s16)` HR 180, and black-box 151 latches while 150 doesn't ([IR 140-152](#ir-140-152--afci-pv-arc-fault-detector-currents-flags-and-arc-levels)); the Modbus PDF names it. No HMI field, and the manual's PV Arc settings (p.54) have no threshold. **Unit low:** raw, in the AFCI board's arc units, as IR 145-148. Default medium (init `0x08013358`) |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 140 | VgridL1N | V | 0.1 | 1 | yes | high | no |
| IR 141 | VgridL2N | V | 0.1 | 1 | yes | high | no |
| IR 142 | InvRecCurrLimit | A | 1 | 0 | no | high name, medium unit | no |
| IR 143 | DisChgCurrLimit | A | 1 | 0 | no | high name, medium unit | no |
| IR 144 | LimitReason | — | — | — | yes | high | no |
| IR 145 | StatusPre_SubStatus | raw | 1 | 0 | yes | high | no |
| IR 146 | AFCI_ArcCH2 | raw | 1 | 0 | no | low | no |
| IR 147 | AFCI_ArcCH3 | raw | 1 | 0 | no | low | no |
| IR 147 | BuildNumbers | — | — | — | no | low | no |
| IR 148 | AFCI_ArcCH4 | raw | 1 | 0 | no | low | no |
| IR 148 | RelayGridReason | — | — | — | no | low | no |
| IR 149 | AFCI_MaxArcCH1 | raw | 1 | 0 | no | low | no |
| IR 149 | LcdUpdateResult | — | — | — | no | low | no |
| IR 150 | AFCI_MaxArcCH2 | raw | 1 | 0 | no | low | no |
| IR 151 | AFCI_MaxArcCH3 | raw | 1 | 0 | no | low | no |
| IR 151 | OcpCount | — | 1 | 0 | no | high | no |
| IR 152 | AFCI_MaxArcCH4 | raw | 1 | 0 | no | low | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 180 | AFCIArcThreshold | — | 1 | 0 | no | n/a (unused) | Modbus 0-65535 (100) |
| HR 602 | AFCIChannelMask | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### IR 140-152 — AFCI (PV arc-fault detector) currents, flags and arc levels

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 140 153` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where the data comes from (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| IR 140 | u16 `0x200099f2` | `5036` | Data › Grid (p14) `VgridL1N`, u16 4.1 `V` |
| IR 141 | u16 `0x200099f4` | `5037` | p14 `VgridL2N` |
| IR 142 | bytes `0x20009b2f` (lo), `0x20009b30` (hi) | `5086` (swapped) | Data › Other (p16) `Inv/Rec CurrLimit`: lo = Inv, hi = Rec, u8 3.0 `A` |
| IR 143 | bytes `0x20009b2d` (lo), `0x20009b2e` (hi) | `5087` (swapped) | p16 `Dis/chg CurrLimit`: lo = Dis, hi = chg |
| IR 144 | bytes `0x20009b31` (lo), `0x20009b32` (hi) | `5088` / `5089`, each byte split into tens and units digits | p16 `Inv/Rec LimitReason` (lo byte) / `Dis/chg LimitReason` (hi byte), u8 5.0 digits per half |
| IR 145 | bytes `0x20009b00` (lo), `0x20009b02` (hi) | `5070` low byte / `5071` high byte | p16 `StatusPre` (lo) / `SubStatus` (hi), u8 3.0 digits |
| IR 146-148 | `0x20009a36`, `0x200095a2`(+`0x20009b0d`), `0x200095a4` | none (no filler reads these RAMs) | — |
| IR 149-152 | `0x200095ac…b2` | none | — |

⚠️ **IR 151 is the over-current trip count from FAAB-26xx on.** It moved here from IR 67
([evidence](temperatures-fans.md#ir-67-changed-at-faab-26xx)). The sources of IR 150 and 152 moved in memory too, and weren't traced.

The bytes of IR 142-145 come from one received record (the type-6 branch of `sub_08022bc8`).

#### Why these ratings (18kPV)

The Modbus PDF's AFCI meaning doesn't apply to IR 140-145 on this image, so it is set aside
([scale](../provenance.md#confidence-scale)) and these can't go above high.

| field | basis |
|---|---|
| IR 140, 141 | **high** (name, unit): LCD `VgridL1N` / `VgridL2N`, 0.1 V + the Data › Grid figure in the older 18kPV manual (v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57), same labels and place + [18kPV LCD Menu Map](../provenance.md#the-18kpv-lcd-menu-map) p.14 glossary, which gives them as grid voltages in Vrms |
| IR 142, 143 | **high** for the name: LCD `Inv/Rec CurrLimit` / `Dis/chg CurrLimit` + the Data › Other figure in the same manuals, same labels and place. **Unit medium:** A is on the LCD only; the figure and the Menu Map glossary give no unit, so these rows aren't traced |
| IR 144 | **high** for the name: LCD `Inv/Rec LimitReason` (low byte) and `Dis/chg LimitReason` (high byte), two decimal digits each + the same Data › Other figure. Raw codes with no unit; the values are undocumented |
| IR 145 | **high** for the name: LCD `StatusPre` (low byte) / `SubStatus` (high byte) + the same Data › Other figure. Raw codes with no unit |
| IR 146-148, 149-152 | **low:** Modbus PDF only; served, but no VP reads them |

The current 18kPV manual (v2.7.6) names none of these rows. Its AFCI material is the "AFCI com failure" and "AFCI high" alarms (p.71),
which belong to IR 60-63.

### HR 180 — arc threshold, and the clear bit

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 176 181 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### PV arc-fault clear stays set (18kPV)

**HR 179 bit 2 doesn't clear itself while the 18kPV runs**, unlike the 12000XP. On `FAAB-1Bxx`, the only code that touches the bit
(`0x200089b6`, bit 2), besides the Modbus writer and serializer, is:

- the boot settings loader `sub_08017d54` (`0x08017f1c`), which clears a stored 1;
- the factory-default loader `sub_08016590`, which clears it;
- the LCD handler `sub_08038018` (`0x0803939e`), which copies the checkbox into it.

So a Modbus write of 1 reads back 1 until a restart, a factory reset, the LCD, or a write of 0. The bit reaches the DSP inside FunctionEn2
(block 7 bytes `0x11`-`0x12`), but in `FAAB-xx1C_Para075_20240619` no code tests it, so what acts on it isn't traced. It could be the safety
processor. Whether a bit left at 1 holds off a later arc fault is therefore unknown: write 0 after the clear.

#### Why these ratings (18kPV, HR 180)

| field | basis |
|---|---|
| HR 180 | **n/a (unused):** the only ARM code touching `0x20008a1a` is the sanitizer, which stores the default 100, plus the Modbus writer and serializer. Two different values move no byte of any ARM → DSP config block 0-7 (`tools/dsppush18k.py`, HR 21 b1 control). No LCD field; the manual has no arc threshold (searched: arc, AFCI, threshold). Rule: [never used](../provenance.md#never-used-fields-owner-decision-2026-12) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 140 | AFCI_CurrCH1 | mA | 1 | 0 | no | medium | no |
| IR 141 | AFCI_CurrCH2 | mA | 1 | 0 | no | medium | no |
| IR 142 | AFCI_CurrCH3 | mA | 1 | 0 | no | medium | no |
| IR 143 | AFCI_CurrCH4 | mA | 1 | 0 | no | medium | no |
| IR 144 b0-3 | AFCIFlag.ArcAlarmCH1-4 | — | — | — | yes (via W002) | high | no |
| IR 144 b4-7 | AFCIFlag.SelfTestResultCH1-4 | — | — | — | no | low | no |
| IR 145 | AFCI_ArcCH1 | raw | 1 | 0 | no | medium | no |
| IR 146 | AFCI_ArcCH2 | raw | 1 | 0 | no | medium | no |
| IR 147 | AFCI_ArcCH3 | raw | 1 | 0 | no | medium | no |
| IR 148 | AFCI_ArcCH4 | raw | 1 | 0 | no | medium | no |
| IR 149 | AFCI_MaxArcCH1 | raw | 1 | 0 | no | medium | no |
| IR 150 | AFCI_MaxArcCH2 | raw | 1 | 0 | no | medium | no |
| IR 151 | AFCI_MaxArcCH3 | raw | 1 | 0 | no | medium | no |
| IR 152 | AFCI_MaxArcCH4 | raw | 1 | 0 | no | medium | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 180 | AFCIArcThreshold | — | 1 | 0 | no | medium | Modbus 0-65535 (150) |
| HR 602 | AFCIChannelMask | bits | — | — | no | low | Modbus 1-15 (10) |

<!-- End of the generated part. -->

### IR 140-152 — AFCI (PV arc-fault detector) currents, flags and arc levels

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

#### Where each register lives (6000XP)

| reg | served from |
|---|---|
| IR 140, 141, 142, 143 | u16 `0x20007004`, `0x20007006`, `0x20007008`, `0x2000700a` raw |
| IR 144 | byte `0x200074ab` raw |
| IR 145 | u16 `0x2000700e` raw |
| IR 146-148 | `0x20007010`, `0x20007012`, `0x20007014` (all live) |
| IR 149-152 | `0x2000701c`…`0x20007022` (4 addresses, all live) |

The segment LCD (`tools/seg6k.py`) shows none of the values, only the warning codes `01` and `02`.

#### The AFCI path is the 12000XP's

[How IR 144 works](#how-ir-144-works) holds here too, with these addresses:

| part | 6000XP |
|---|---|
| UART4 task / poll builder | `0x08026560` on, builder `sub_080261a0` (`01 03`, start 0, 5, 12, count 4) |
| runs while | HR 1 bit 0 (`0x200063b9`) and HR 179 bit 12 are set |
| threshold and latch | `sub_0802614e`: `(s16) arc > (s16) HR 180` (`0x2000642c`), masked by HR 602 (`0x200063de`, default 10), ORed into `0x200074ab` |
| warning | `0x08013eb6` sets W002 (bit 2 of `0x2000710c`) while the latch is non-zero |
| clear | `AFCIAlarmClr` (HR 179 bit 2) empties the latch and clears its own bit; so does PV Arc off or a boot |

**Run on the image** with a fake AFCI board (`tools/afci6k.py`), HR 180 = 150 and mask 10:

| step | IR 140-143 | IR 144 | IR 145-148 | LCD code |
|---|---|---|---|---|
| PV Arc off | 0 | 0, no polls | 0 | — |
| arcs `151,150,151,151` | board words, raw | `0x08` | raw | `02` shown |
| arcs gone | raw | `0x08` (latched) | 0 | — |
| `AFCIAlarmClr` | raw | 0 | 0 | `02` gone |
| PV Arc off | 0 | 0 | 0 | — |

- **CH1 and CH3 can't raise an alarm by default** (mask 10), as on the 12000XP.
- **One difference: Modbus writes keep PV Arc.** HR 179 bit 12 can be set over Modbus here, and `AFCIAlarmClr` leaves it on
  (`tools/write6k.py 179 --value=4100` reads back `0x1004`). The 12000XP drops bit 12 on every HR 179 write.

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 144 b0-3 | **high** for "an arc alarm is latched": fed from UART4 frames → LCD code `02` + 6000XP manual p.55 warning 02 "AFCI High" (PV arc fault detected, clear it on the LCD) + Modbus PDF p.12. Not very high, because the LCD shows one aggregate code. **Bit *n* = CH *n+1*: medium** (firmware + fake board) |
| IR 144 b4-7 | **low:** Modbus PDF only; constant 0 |
| IR 140-143, 145-152 | **medium:** firmware trace + fake AFCI board (words served raw) + Modbus PDF p.12. **Units:** mA is Modbus PDF only; the arc levels have none |

### HR 180 — arc threshold, and the clear bit

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

#### Where each register lives (6000XP, HR 180)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 180 | u16 `0x2000642c` raw | silent |

**Writes** (`tools/write6k.py`):

- **HR 180** accepts any word.

#### Why these ratings (6000XP, HR 180)

| field | basis |
|---|---|
| HR 180 | **medium:** Modbus PDF + firmware trace: the AFCI check `sub_080255f8` compares each arc reading with it, for the channels in HR 602 ([docs/76](../../../76-raising-confidence.md)) |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 140 | VgridL1N | V | 0.1 | 1 | no | low name, medium unit | no |
| IR 141 | VgridL2N | V | 0.1 | 1 | no | low name, medium unit | no |
| IR 142 | InvRecCurrLimit | A | 1 | 0 | no | low | no |
| IR 143 | DisChgCurrLimit | A | 1 | 0 | no | low | no |
| IR 144 | LimitReason | — | — | — | no | low | no |
| IR 145 | StatusPre_SubStatus | — | — | — | no | low | no |
| IR 146 | GenRelayCount | count | 1 | 0 | no | low | no |
| IR 147 | AFCI_ArcCH3 | — | — | — | no | n/a (unused) | no |
| IR 148 | RelayGridReason | — | — | — | no | low | no |
| IR 149 | BatFWUpdateResult | — | — | — | no | low | no |
| IR 150 | DspStartFlags | — | — | — | no | low | no |
| IR 151 | ParallelStartReason | — | — | — | no | low | no |
| IR 152 | ArmEventCount | count | 1 | 0 | no | low | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 180 | AFCIArcThreshold | — | — | — | no | low | any value; not stored (0) |
| HR 602 | AFCIChannelMask | — | — | — | no | — | — |

<!-- End of the generated part. -->

### IR 140-152 — AFCI (PV arc-fault detector) currents, flags and arc levels

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 140 | `0x2000ea04` u16 |
| IR 141 | `0x2000ea06` u16 |
| IR 142 | `0x2000eba2` u8, `0x2000eba3` u8 |
| IR 143 | `0x2000eba0` u8, `0x2000eba1` u8 |
| IR 144 | `0x2000eba4` u8, `0x2000eba5` u8 |
| IR 145 | `0x2000eb6c` u8, `0x2000eb6e` u8 |
| IR 146 | `0x2000ea52` u16 |
| IR 147 | `0x2000eb7a` u8 |
| IR 148 | `0x2000eb9c` u8, `0x2000eb9d` u8 |
| IR 149-150 | `0x2000e9c4` u16; `0x2000e9c6` u16 |
| IR 151 | `0x2000eb9e` u8 |
| IR 152 | `0x200000ae` u16 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 140, IR 141 | **low name, medium unit:** black-box on the ARM and DSP together (`tools/xr60_behave.py readings`): the DSP converts both with the same factor as the grid voltage IR 12, so 0.1 V, and its grid checks use them next to it on split-phase units (📖). They are not AFCI currents. No XR 60 document names them |
| IR 142 | **low:** firmware only (📖 DSP code): low byte = the current limit running as an inverter, high byte = as a rectifier, whole A. No document names it |
| IR 143 | **low:** firmware only (📖 DSP code): low byte = discharge, high byte = charge current limit, whole A per converter stage. The DSP derives them from the power and battery limits. No document names it |
| IR 144 | **low:** firmware only (📖 DSP code): each byte is a two-digit pair, low = 10 × inverter + rectifier limit reason, high = 10 × discharge + charge limit reason. Reason 4 is the battery's own current limit, 5 a zero battery voltage |
| IR 145 | **low:** firmware only: bytes 2 and 3 of the DSP frame header, the state before the current one and a 7-bit code |
| IR 146, IR 148, IR 151 | **low:** firmware only (📖 DSP code); no document names them |
| IR 147 | **n/a (unused):** black-box on the ARM and DSP together (`tools/xr60_behave.py status`): it is the last byte of one DSP record, and the DSP always writes 0 there. It is not an arc level |
| IR 149 | **low:** firmware only (📖 ARM code): results of battery firmware updates for five device types, bits 0-4 done, bits 5-9 failed. No document names it |
| IR 150 | **low:** firmware only (📖 ARM code): flags set while the ARM starts up or updates the DSP. Not decoded |
| IR 152 | **low:** firmware only (📖 ARM code): counts events in one ARM module, 1 to 65534. Which events is not known |

### HR 180 — arc threshold, and the clear bit

#### Where each register lives (XR 60, HR 180)

| reg | served from |
|---|---|
| HR 180 | `0x200000be`, masked to 0 |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 180 | AFCIArcThreshold | — | — | — | no | n/a (inherited) | Modbus 0-65535 (100) |
| HR 602 | AFCIChannelMask | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 180 — arc threshold, and the clear bit

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| HR 177 | **high:** traced to the CAN frame; GridBOSS manual v2.0.8 §10.1 (its Monitor Center chapter) has `Gen Rated Power(kW)` 0-25.5, and the 0.1 kW scale is what makes the byte fit that range |
| HR 179 b9, b10 | **high:** both controllers were run in emulation with each value, and §10.1 has the choice of control by voltage or SOC |
| HR 179 b5 | **high:** the ×10 is in both protection routines, and the Modbus PDF names the bit |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |
| the rest | **n/a (not served):** the settings serializer never fills this number in |

## Evidence

### IR 140-152 — AFCI (PV arc-fault detector) currents, flags and arc levels

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 140-143 AFCI_CurrCH1-4 | Modbus PDF p.12 | `AFCI_CurrCH1` … `AFCI_CurrCH4` | AFCI channel current, mA |
|  | 12000XP manual p.18 (§8.1) | `PV Arc Fault Protection` | feature list only; no per-channel value |
|  | 18kPV LCD | IR 140/141: `VgridL1N` / `VgridL2N` Data › Grid (p14); IR 142: `Inv/Rec CurrLimit`, IR 143: `Dis/chg CurrLimit` Data › Other (p16) | 0.1 V; two bytes each in A |
|  | 18kPV manual v2.4.2 p.76 (Data › Grid / Other figures); LCD Menu Map p.14, p.15 | `VgridL1N` / `VgridL2N`; `Inv/Rec CurrLimit` / `Dis/chg CurrLimit` | grid L1-N / L2-N voltage in Vrms; manufacturer debug data (no unit) |
| IR 144 AFCIFlag | Modbus PDF p.12 | `ArcAlarmCH1-4` (b0-3), `SelfTestResultCH1-4` (b4-7) | per-channel arc alarm and self-test fail flags |
|  | 12000XP HMI | `AfciHigh` Notice › Alarm Status; `Warning:02` overview header | shown when the latch is non-zero (aggregate, not per channel) |
|  | 12000XP manual p.75 (Table 17.2), p.54 (Fig 14.19) | W002 `AFCI High`; `PV Arc Fault Clear` | arc detected, check the strings and clear it; the clear setting empties the arc record |
|  | 18kPV LCD | `Inv/Rec LimitReason` (lo byte) / `Dis/chg LimitReason` (hi byte) Data › Other (p16) | two decimal digits per byte |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `Inv/Rec LimitReason` / `Dis/chg LimitReason` | manufacturer debug data |
| IR 145-148 AFCI_ArcCH1-4 | Modbus PDF p.12 | `AFCI_ArcCH1` … `AFCI_ArcCH4` | real-time arc level, no unit |
|  | 18kPV LCD (IR 145 only) | `StatusPre` (lo byte) / `SubStatus` (hi byte) Data › Other (p16) | raw digits |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 (IR 145 only) | `StatusPre` / `SubStatus` | previous / subsequent status, manufacturer debug data |
| IR 149-152 AFCI_MaxArcCH1-4 | Modbus PDF p.12 | `AFCI_MaxArcCH1` … `AFCI_MaxArcCH4` | maximum arc level, no unit |
|  | others | — | silent (no screen or manual shows a per-channel value; the Monitor Center Overview p.20, p.29 covers only the `PV Arc` / `PV Arc Fault Clear` settings, HR 179) |

| field | our description vs the Monitor Center |
|---|---|
| IR 144 b0-3 AFCIFlag.ArcAlarmCH1-4 | — (silent; its PV Arc Fault Clear text describes HR 179 bit 2, which empties this latch) |

The Monitor Center documents above are silent on: IR 140 AFCI_CurrCH1, IR 141 AFCI_CurrCH2, IR 142 AFCI_CurrCH3, IR 143 AFCI_CurrCH4, IR 144 b4-7 AFCIFlag.SelfTestResultCH1-4, IR 145 AFCI_ArcCH1, IR 146-148 AFCI_ArcCH2-4, IR 149-152 AFCI_MaxArcCH1-4.

The site's data page has all of them, with the Modbus PDF's names (`afciCurrCh1` … in mA, a flag word, `arc` and `max arc` levels), but it shows those columns for the 18kPV's
series only. There our trace has other things in IR 140-143, and it hides them on the XPs, where the trace fits. So nothing is raised.

#### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` cases 140-143 read `0x2000d6d0/d2/d4/d6`,
  145-148 `0x2000d6da..d6e0`, 149-152 `0x2000d6e8..d6ee` (u16, raw: probe
  `0x1234 → 0x1234`); case 144 reads the byte `0x2000db62` (probe `0x34`). `0x2000d6d8`
  and `0x2000d6e2..e7` are in the block but not served.
- **Poll:** `sub_0803dca4` calls the builder `sub_0803d96c` every third tick, only
  while `0x2000c869` bit 0 and HR 179 bit 12 are set. The request is `01 03`,
  start = `0x2000db61`, count 4, CRC low byte first. TX/RX are interrupt-driven on
  IRQ52 (`sub_0801c3c4`: TXE → `sub_0801c358`, RXNE → `sub_0801c20c`). An
  inter-byte silence detector posts event bit 1 to the UART4 task
  (`sub_08014af0(9, 2)`).
- **Writer:** the UART4 task `sub_0803dd04` checks the CRC on the RX buffer
  `0x2000bd84`, then calls the parser `sub_0803da78`. For a reply of 4 words in AFCI
  mode (`0x2000c869` bit 0 = 1, 2-byte words) it stores word *i* at
  `0x2000d6d0 + 2·(state + i)`. On func `03` it then steps `state` = `0x2000db61`
  0 → 5 → 12 → 0, calling `sub_0803d90c` on the 5 → 12 step.
- **Flags:** `sub_0803d90c`: `for n in 0..3: if (s16)HR180 < (s16)ArcCH[n]: bits |= 1<<n`;
  then `db62 |= bits & [0x2000c88e]` unless `0x2000c876` bit 0. Clear: `sub_0801ad9a`
  (HR 179 bit 2: clears the bit and the latch), the AFCI-off branch of `sub_0803dd04`
  (`0x0803df66`), and `sub_080147ac` (init). Mask default: `0x08013360` writes 10, and
  the boot sanitizer `0x08013eb8` resets 0 or ≥16 to 10. HR 602 write case
  `0x08021fd0` accepts 1-15.
- **Warnings:** `sub_0801ad9a` sets `0x2000d80c` bit 2 while `db62 ≠ 0` (or
  `0x2000d890` bit 28). `sub_0803dd04` sets bit 1 after three 20-tick windows with
  no frame (`0x2000db6a`/`db6b`), and clears it on each good frame.
  `sub_0801a678` merges `0x2000d80c & 0x3ff` into `0x2000d180` (IR 62).
- **Black-box:** `test_afci_uart4_poll_threshold_latch_and_clear` ([Test coverage](#test-coverage)).
  The factory polls the fake board for registers 0, 5 and 12. IR 140-152 read back
  raw over Modbus, IR 144 = `0x08`, IR 62 bit 2 is set and bit 1 clear. After an
  HR 179 bit-2 write, IR 144, W002 and IR 140-152 read 0 and HR 179 reads 0.
- **HMI render (`tools/hmi_trace.py` Tracer + the same fake board, PNGs
  in scratch only):**
  - wire-fed latch `0x08` → overview `Warning:02`;
  - latch seeded with the link counters held → Alarm Status `AfciHigh` only;
  - PV Arc on with no board → `AfciComFail` only (genuine timeout);
  - PV Arc off → `RsdActive` only;
  - a full Settings crawl never reads `0x2000c8dc` (HR 180).

#### Trace evidence (18kPV): IR 144 and 145

`trace18k.py` lists no VP for them. IR 144's VPs carry each byte as two decimal digits (`sub_08033d4c` @`0x080352ec`-`0x0803532c`:
`÷10` into the high byte, `%10` into the low byte), a transform the tool's same-RAM proof doesn't recognise. IR 145's VPs mix its
bytes with other bytes. Both were proven by seeding and running the serializer and filler on the same state:

- `0x20009b31 = 45`, `0x20009b32 = 67` → IR 144 = `0x432D`, VP `5088` = `04 05`, VP `5089` = `06 07`;
- `0x20009b00 = 0x12`, `0x20009b02 = 0x34` → IR 145 = `0x3412`, VP `5070` low byte `0x12`, VP `5071` high byte `0x34`.

Labels were read from the page 16 background.

#### Conflicts

- **Self-test bits (IR 144 b4-7), 12000XP:** the Modbus PDF lists them, but the firmware never sets them. No observation contradicts
  either.

### HR 180 — arc threshold, and the clear bit

#### Labels by source (HR 180)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 180 AFCIArcThreshold | Modbus PDF p.25 | `AFCIArcThreshold` | arc threshold, no unit or range |
|  | others | — | silent (no screen on any model; no manual or Monitor Center entry) |

#### Trace evidence (12000XP, HR 180)

- **PV arc-fault clear:** on Application p1 (cursor Enter, Enter, Down, Down, Enter, Down, Enter from the tab), `PV Arc Fault
  Clear: Clear` sets settings `+0x23` bit 2 (`0x080089a6`) and a flag byte bit 0; the AFCI task clears bit 2 again
  (`0x0801ad9a`-`0x0801adb0`). The screen shows `Clear` whatever the bit (rendered with bit 2 = 0 and 1: identical screens).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

### IR 140-152 — AFCI (PV arc-fault detector) currents, flags and arc levels

- **AFCI path, end to end (factory oracle):**
  [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py)
  `test_afci_uart4_poll_threshold_latch_and_clear`. A fake AFCI board on UART4
  ([`arm_sim_uart4.py`](../../../../tests/arm_sim_uart4.py) `AfciBoard`) answers the
  factory's polls. The test checks, over Modbus:
  - IR 140-143, 145-148 and 149-152 are served raw;
  - IR 144 = `0x08` for arcs `151,150,151,151` against HR 180 = 150 (strict `>`, mask `0x0A`);
  - W002 (IR 62 bit 2) is set and W001 clear;
  - HR 179 bit 12 is stripped on a Modbus write;
  - AFCIAlarmClr clears IR 144 and W002 and self-clears, and AFCI off zeroes IR 140-152.

  Factory-only: our firmware has no UART4 AFCI master yet. Not covered: link-loss W001
  (too slow for the test budget; seen on the HMI only) and the HR 602 mask over Modbus.
- **6000XP:** no pytest yet; `tools/afci6k.py` runs the same scenario on the 6000XP image and prints each step.
- **Whole-surface parity (T23):** IR 140-152 are read and diffed (both images, no AFCI
  board → `0`) by [`test_regsweep.py`](../../../../tests/test_regsweep.py), which sweeps IR 0-159.

### HR 180 — arc threshold, and the clear bit

- **HR 180 (and HR 179 bits 2/12):** [`tests/test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) `test_afci_uart4_poll_threshold_latch_and_clear`. Factory oracle checks: HR 180 reads 150 at boot; an arc of 151 latches IR 144 and 150 does not; a Modbus write cannot set HR 179 bit 12; HR 179 bit 2 clears the latch and self-clears. The HR 180 write range was probed by hand (above), not in a test.

## History

### IR 140-152 — AFCI (PV arc-fault detector) currents, flags and arc levels

- 2026-12: the 18kPV's IR 142 and 143 went from `high` to `high name, medium unit`, which is what
  [their reasons](#why-these-ratings-18kpv) already said.
- 2026-12: IR 140-145 were split into one row per meaning, the 18kPV's under names of our own. No rating changed; the 18kPV's IR 144 is
  now one row instead of two.
- 2026-12: the 6000XP was traced. IR 144 b0-3 went from low to high, IR 140-143 and 145-152 from low to medium. They had been
  rated on the Modbus PDF alone, and this file called the 6000XP manual silent; its warning 02 is this alarm.
- 2026-12: IR 140 and 141 on the 18kPV raised from medium to high, once the LCD Menu Map gave their unit (Vrms).
- 18kPV IR 140-145 names raised from conflict to high, once the older manuals' figures matched the LCD and the Modbus PDF's AFCI
  meaning was set aside.
- This file used to say the IR 144 latch clears on loss of the AFCI link. It doesn't: link loss zeroes the measurement block and
  raises W001 only.
