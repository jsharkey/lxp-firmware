# HR 110 — FunctionEn1 (bitfield)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 110 b0 | FunctionEn1.ubPVGridOffEn | Off-grid without a battery | Lets the inverter supply its off-grid output from PV alone, with no battery. **18kPV:** The screen calls it No Battery. | HMI trace |
| HR 110 b1 | FunctionEn1.ubFastZeroExport | Fast zero export | Tightens the control that keeps power from being exported. **12000XP:** Stored, but on no screen. **XR 60:** Sets the export limit to 0. Writing it also clears HR 21 bit 15 and HR 103. | HMI trace |
| HR 110 b2 | FunctionEn1.ubMicroGridEn | Micro-grid | For a generator wired to the grid terminal. **12000XP:** Stored, but on no screen. **XR 60:** Widens the grid frequency window to 45-65 Hz. **GridBOSS:** Setting it opens the frequency limits (HR 27, 28, 42, 43, 46, 47, 50, 51) to 45-65 Hz and clears several bits of HR 21. Clearing it doesn't bring them back. | HMI trace |
| HR 110 b3 | FunctionEn1.ubBatShared | Shared battery | The units of a parallel system share one battery bank. **12000XP:** Writing HR 112 sets or clears it. While HR 112 isn't 0, it widens the limits of HR 101 and 102 to the whole system. | HMI trace |
| HR 110 b4 | FunctionEn1.ubChgLastEn | Charge last | Battery charging gets PV power last. **12000XP:** Stored, but on no screen. **XR 60:** While it is set and nothing asks for charging, the battery gets no charge power, even from surplus PV. | HMI trace |
| HR 110 b5-6 | FunctionEn1.CTSampleRatio | CT ratio | The winding ratio of the grid CT. **12000XP:** 0 = 1000:1; 1 = 3000:1; 2 = 2000:1. The screen shows it only while HR 226 bit 2 (grid CT connection) is on. **18kPV:** 0 = 1000:1; 1 = 3000:1; 2 = 2000:1. The CT that comes with it is 3000:1. **6000XP:** 0 = 1000:1; 1 = 3000:1; 2 = 2000:1. **XR 60:** Codes 1, 2 and 3 scale as 3 : 2 : 1, so the ratio of each code is still open. **GridBOSS:** ⚠️ Changing it restarts the unit. | HMI trace |
| HR 110 b7 | FunctionEn1 bit 7 (unnamed in the Modbus PDF) | Buzzer | Enables the buzzer. The Modbus PDF doesn't name this bit. **18kPV:** Stored, but on no screen. **GridBOSS:** Cleared at every start. | HMI trace |
| HR 110 b10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | Hybrid mode | Enables hybrid mode. The Modbus PDF doesn't name this bit. **12000XP:** Never published: the owner's decision. Exporting also needs HR 21 bit 15. **18kPV:** Stored, but on no screen. **6000XP:** Never published: the owner's decision. **XR 60:** While it is clear, the inverter doesn't connect to the grid. | HMI trace |
| HR 110 b12-13 | FunctionEn1.PVCTSampleRatio | PV CT ratio | The winding ratio of a CT on the PV side, by the Modbus PDF. 0 = 1000:1; 1 = 3000:1. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 110 b14 | FunctionEn1 bit 14 (unnamed in the Modbus PDF) | Green function | Saves power by switching off an idle off-grid output. The Modbus PDF doesn't name this bit. **18kPV:** Stored, but on no screen. | HMI trace |
| HR 110 b15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | Battery ECO | Switches to bypass once the battery is down to the on-grid cut-off while AC charging is off. The Modbus PDF doesn't name this bit. **18kPV:** Stored, but on no screen. | HMI trace |

## Behavior

- **One u16 of feature flags on all three models.** Read-modify-write it: every bit shares the word.
- **Bits 7, 10, 14 and 15 aren't in the Modbus PDF.** Their names come from the 12000XP HMI (`Buzzer Enable`, `Hybrid Mode`,
  `Green Function Enable`, `Battery ECO Enable`).
- **CT ratio (bits 5-6) has three values:** 0 = 1000:1, 1 = 3000:1, 2 = 2000:1. The Modbus PDF lists only 0 and 1.
- **What each model has:** bits 0, 3 and 5-6 are used on all three. Bits 1, 2 and 4 are shown only on the 18kPV and are unused on the
  6000XP. Bits 7, 14 and 15 are named only on the 12000XP and 6000XP, and bit 10 only on the 12000XP. No model shows the PV CT ratio (bits
  12-13).
- The further feature word `uFunctionEn2` is HR 179 ([HR176_180](HR176_180-power-caps-fans-FunctionEn2.md)).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 110 b0 | FunctionEn1.ubPVGridOffEn | bool | — | — | yes | very high | Modbus 0-1 (1) |
| HR 110 b1 | FunctionEn1.ubFastZeroExport | bool | — | — | no | low | Modbus 0-1 |
| HR 110 b2 | FunctionEn1.ubMicroGridEn | bool | — | — | no | low | Modbus 0-1 |
| HR 110 b3 | FunctionEn1.ubBatShared | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 110 b4 | FunctionEn1.ubChgLastEn | bool | — | — | no | low | Modbus 0-1 |
| HR 110 b5-6 | FunctionEn1.CTSampleRatio | enum | — | — | yes | high | HMI 0-2; Modbus 0-2 (0) |
| HR 110 b7 | FunctionEn1 bit 7 (unnamed in the Modbus PDF) | bool | — | — | yes | high | Modbus 0-1 (1) |
| HR 110 b10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | bool | — | — | no | low (user override) | Modbus 0-1 |
| HR 110 b12-13 | FunctionEn1.PVCTSampleRatio | enum | — | — | no | low | PDF 0-1 |
| HR 110 b14 | FunctionEn1 bit 14 (unnamed in the Modbus PDF) | bool | — | — | yes | high | Modbus 0-1 (0) |
| HR 110 b15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | bool | — | — | yes | high | Modbus 0-1 |

- **Served from:** the upper half of the 32-bit config word `0x2000c86f` (`0x2000c85c+0x13`), raw. The lower half is HR 21 FuncEn.

| bit | shown as | rendered |
|---|---|---|
| 0 | `PV Grid Off:` checkbox, Settings › Application p1/4 row 4 | both ways |
| 3 | `Battery Shared:` checkbox, Application p4/4 row 3 | both ways |
| 5-6 | `CT Sample Ratio:` Application p3/4 (Hybrid Setting) row 5, only while `Grid CT Connection` (HR 226 b2) is checked | 0 `1000:1`, 1 `3000:1`, 2 `2000:1`, 3 `-` (no option) |
| 7 | `Buzzer Enable:` checkbox, Common p2/2 row 2 | both ways |
| 10 | `Hybrid Mode:` checkbox, Application p3/4 (Hybrid Setting) row 1 | both ways |
| 14 | `Green Function Enable:` checkbox, Common p1/2 | both ways |
| 15 | `Battery ECO Enable:` checkbox, Common p1/2 | both ways |
| 1, 2, 4, 12-13 | not on any 12000XP screen | — |

### Writes and side-effects

- **Persisted** to config flash and **pushed to the DSP** in the config snapshot over USART3
  ([`docs/08`](../../08-arm-dsp-config-protocol.md)). The CT ratios affect how metering currents are scaled.
- **HR 112 changes bit 3:** writing SetSystemType 1 or 3 sets it, writing 0 clears it ([HR112](HR112-SetSystemType.md)).
- **A region/grid-code default routine** (`sub_08012f06`) sets or clears bit 0.
- **Normal export needs Hybrid Mode:** `sub_08018d44` tests the word against mask `0x04008000`, i.e. HR 21 bit 15 (`Export to Grid`) **and**
  bit 10 both set, plus HR 103 ≠ 0, before it serves export power (static read, behaviour not driven). HR 21 bit 15 also has a
  use without bit 10, in AC coupling: see [Is Hybrid Mode dead?](#is-hybrid-mode-dead-12000xp-and-6000xp).
- **Defaults:** bit 0 is set at cold boot (`PV Grid Off` checked on the factory screen); that is the image's default, not a commissioned
  unit's. The defaults of bits 3, 7 and 14 are the 12000XP manual's, and the CT ratio's is the Lux SNA-US 12K manual's.

### Why these ratings

| field | basis |
|---|---|
| bit 0 | **very high:** HMI `PV Grid Off` + 12000XP manual p.54 (Fig 14.19), p.67 (§16.2), Disable/Enable + Modbus PDF p.20 |
| bit 3 | **very high:** HMI `Battery Shared` + 12000XP manual p.55 (Fig 14.21; also p.40, p.67), default Disabled + Modbus PDF p.20 |
| bits 5-6 | **high:** HMI `CT Sample Ratio:`, all codes rendered + Lux SNA-US 12K manual p.33, Application (3): CT ratio 1000:1 (default), 2000:1 or 3000:1. The Modbus PDF's 0/1 agrees but omits 2, so no boost. The 12000XP manual is silent (searched: CT ratio, CT sample, 3000) |
| bit 7 | **high:** HMI + 12000XP manual p.53 (Fig 14.18), alarm incl. key beeps, default Enable (also p.37 first power-up, p.66). The Modbus PDF is silent on the bit |
| bit 10 | **low by user override: never publish** ([overrides](provenance.md#user-overrides)). **Evidence alone: medium:** HMI only. The 12000XP manual names "hybrid mode" only in the status table (p.76), not as a setting, and the Modbus PDF is silent |
| bit 14 | **high:** HMI + 12000XP manual p.53 (Fig 14.17), EPS idle power saving, default Disable. The Modbus PDF is silent on the bit |
| bit 15 | **high:** HMI + 12000XP manual p.53 (Fig 14.17) and p.66: bypass once On-Grid EOD is reached with AC charge off. The Modbus PDF is silent on the bit |
| bits 1, 2, 4, 12-13 | **low:** Modbus PDF p.20 only. On no 12000XP screen, and the 12000XP manual doesn't mention them (searched: zero export, micro-grid, charge last, CT ratio) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 110 111 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 110 b0 | FunctionEn1.ubPVGridOffEn | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 110 b1 | FunctionEn1.ubFastZeroExport | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 110 b2 | FunctionEn1.ubMicroGridEn | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 110 b3 | FunctionEn1.ubBatShared | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 110 b4 | FunctionEn1.ubChgLastEn | bool | — | — | yes | very high | Modbus 0-1 (0) |
| HR 110 b5-6 | FunctionEn1.CTSampleRatio | enum | — | — | yes | very high | LCD 0-2; Modbus 0-2 (0) |
| HR 110 b7 | FunctionEn1 bit 7 (unnamed in the Modbus PDF) | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 110 b10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | bool | — | — | no | low | Modbus 0-1 (1) |
| HR 110 b12-13 | FunctionEn1.PVCTSampleRatio | enum | — | — | no | low | Modbus 0-3 (0) |
| HR 110 b14 | FunctionEn1 bit 14 (unnamed in the Modbus PDF) | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 110 b15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | bool | — | — | no | low | Modbus 0-1 (0) |

HR 110 is the u16 at `0x2000899e` (factory default `0x0400`). Writes accept any word. Each bit was flipped and every VP diffed:

| bit | VP (hop 2) | LCD (hop 3) |
|---|---|---|
| 0 | `5110` bit 1 | Basic (p19) `No Battery` checkbox |
| 1 | `510D` bit 2 | export page (p56-p61) `Zero Export` checkbox |
| 2 | `5110` bit 2 | Basic (p19) `Micro-grid` checkbox |
| 3 | `5110` bit 11 | parallel page (p56) `Share battery` checkbox |
| 4 | `5110` bit 5 | Basic (p19) `Charge last` checkbox |
| 5-6 | `5107` (value 0-2) | Basic (p19, p46, p54) `CT ratio` drop-down: 0 `1/1000`, 1 `1/3000`, 2 `1:2000` |

Bits 7-15 reach no VP. That includes the Modbus PDF's PV CT ratio at bits 12-13; the 18kPV manual has no PV CT setting either.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| bit 0 | **very high:** LCD `No Battery` + 18kPV manual p.50 (Advanced Settings) + Modbus PDF `ubPVGridOffEn` |
| bit 1 | **very high:** LCD `Zero Export` + 18kPV manual p.51, p.62 (with `Export to Grid`) + Modbus PDF `ubFastZeroExport` |
| bit 2 | **very high:** LCD `Micro-grid` + 18kPV manual p.50 + Modbus PDF |
| bit 3 | **very high:** LCD `Share battery` + 18kPV manual p.51, p.31 (parallel set-up step 7) + Modbus PDF `ubBatShared` |
| bit 4 | **very high:** LCD `Charge last` + 18kPV manual p.50 + Modbus PDF |
| bits 5-6 | **very high:** LCD `CT ratio`, three values + 18kPV manual p.26 (CT Clamp Ratio: 1000:1, 2000:1 and 3000:1, with 3000:1 supplied; the p.50 figure shows the drop-down) + Modbus PDF 0/1. **Value 2 high:** the Modbus PDF omits it |
| bits 7, 10, 14, 15 | **low:** stored; no LCD field |
| bits 12-13 | **low:** stored; no LCD field; 18kPV manual silent |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 110 b0 | FunctionEn1.ubPVGridOffEn | bool | — | — | no | high | Modbus 0-1 (1) |
| HR 110 b1 | FunctionEn1.ubFastZeroExport | bool | — | — | no | n/a (unused) | — |
| HR 110 b2 | FunctionEn1.ubMicroGridEn | bool | — | — | no | n/a (unused) | — |
| HR 110 b3 | FunctionEn1.ubBatShared | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 110 b4 | FunctionEn1.ubChgLastEn | bool | — | — | no | n/a (unused) | — |
| HR 110 b5-6 | FunctionEn1.CTSampleRatio | enum | — | — | yes | high | LCD 0-2; Modbus 0-2 (0) |
| HR 110 b7 | FunctionEn1 bit 7 (unnamed in the Modbus PDF) | bool | — | — | yes | high | Modbus 0-1 (1) |
| HR 110 b10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | bool | — | — | no | low (user override) | Modbus 0-1 (0) |
| HR 110 b12-13 | FunctionEn1.PVCTSampleRatio | enum | — | — | no | n/a (unused) | — |
| HR 110 b14 | FunctionEn1 bit 14 (unnamed in the Modbus PDF) | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 110 b15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | bool | — | — | no | high | Modbus 0-1 (0) |

### Where each register lives (6000XP)

**Served from:** the high half of u32 `0x200063bf`, all bits. Code default `129` (`0x0081`): bits 0 and 7 set.

| bit | 6000XP manual v1.7.3 | LCD trace |
|---|---|---|
| 0 | p.45 setting 19 `PV Off-Grid` enable/disable, default disable | — |
| 3 | p.46 setting 21 `Battery Share`, default disable; p.27 commissioning | — |
| 5-6 | — | setting 23 `CT SET`, third view: `CT r` with `11000` / `13000` / `12000` for 0 / 1 / 2 (seeded byte `0x200063c1` bits 5-6) |
| 7 | p.41 setting 5 `Buzzer Enable`, default enable | home screen: icon 26.08 on while the bit is set, off while clear (byte `0x200063c1` bit 7, code `0x0800f95e`). Settings menu: setting 05's views draw the same icon, flashing while selected (`0x0800f926`, screen modes 0x32/0x33), and no other setting does |
| 14 | p.45 setting 20 `Power Save Function`: Green Function, default disabled | — |
| 15 | p.45 setting 20 `Power Save Function`: ECO Mode, default disabled | — |

The manual is silent on the other bits. Apart from bits 5-6, they light nothing on the home screen (`tools/seg6k.py icons`), and the views of settings 05, 19, 20
and 21 show no change when their bits are flipped.

### Writes and side-effects (6000XP)

From `tools/write6k.py`:

- **Single bits** can each be set and cleared, including the unused ones.
- **Bits 5-6** accept 0-2; 3 is refused.
- **Bits 12-13** accept 0-3 with the rest of the word at its boot value.
- **Factory restore:** `All to Default` writes HR 110 = `0x0081` whole on every grid-type selector
  ([trace](provenance.md#6000xp-factory-restore-defaults)).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| bit 0 | **high:** 6000XP manual p.45 setting 19 + Monitor Center Overview p.20, p.28 "No Batteries" (off-grid on solar alone); manual v1.6.3 p.28 web setting `PV Grid Off` describes it as battery-less off-grid. LCD untraced. **Default enable:** the factory restore sets the bit, which agrees with the Lux SNA-US 6000 manual p.32 setting 19 and EG4 v1.1.7 p.49, so Lux wins over v1.7.3 p.45's disable (v1.3 changed it; see [Q32](../../31-factory-quirks.md)) |
| bit 3 | **high:** 6000XP manual p.46 setting 21 + Monitor Center Overview p.21 "Share Battery". LCD untraced |
| bits 5-6 | **high:** LCD setting 23 `CT SET`, all three values rendered + Monitor Center Overview's CT sample ratio (`1000/1`) + Modbus PDF for 0 and 1. The EG4 manual is silent. Pushed to the DSP in block 0 `0x1a`. Was low, as the LCD view had been missed |
| bit 7 | **high:** LCD trace + 6000XP manual p.41 setting 5 |
| bit 10 | **low by user override: never publish** ([overrides](provenance.md#user-overrides)). **Evidence alone: low:** the Modbus PDF doesn't name it and the 6000XP manual is silent. It isn't only stored: the ARM and DSP read it, but it is [locked out on selector 1](#is-hybrid-mode-dead-12000xp-and-6000xp) |
| bit 14 | **high:** 6000XP manual p.45 setting 20 + manual v1.6.3 p.27 web setting `Green Function Enable` (a Monitor Center chapter). LCD untraced |
| bit 15 | **high:** 6000XP manual p.45 setting 20 + manual v1.6.3 p.27 web setting `Battery ECO Enable` (a Monitor Center chapter). LCD untraced |
| bits 1, 2, 4, 12-13 | **n/a (unused):** the word `0x200063bf` is read only for HR 110 bits 0, 3, 5-7, 10, 14 and 15. The LCD neither reads nor edits these, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control). [Rule and method](provenance.md#never-used-fields-owner-decision-2026-12) |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 110 b0 | FunctionEn1.ubPVGridOffEn | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 110 b1 | FunctionEn1.ubFastZeroExport | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 110 b2 | FunctionEn1.ubMicroGridEn | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 110 b3 | FunctionEn1.ubBatShared | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 110 b4 | FunctionEn1.ubChgLastEn | bool | — | — | no | medium | Modbus 0-1 (0) |
| HR 110 b5-6 | FunctionEn1.CTSampleRatio | enum | — | — | no | medium name, low unit | Modbus 0-3 (0) |
| HR 110 b7 | FunctionEn1 bit 7 (unnamed in the Modbus PDF) | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 110 b10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | bool | — | — | no | low | Modbus 0-1 (1) |
| HR 110 b12-13 | FunctionEn1.PVCTSampleRatio | enum | — | — | no | low | Modbus 0-3 (0) |
| HR 110 b14 | FunctionEn1 bit 14 (unnamed in the Modbus PDF) | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 110 b15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | bool | — | — | no | low | Modbus 0-1 (0) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 110 | `0x2000d622` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 110 bit 0 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): with no grid and no battery but good PV, the DSP moves on to its off-grid state only while it is set |
| HR 110 bit 1 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): sets the export limit to 0. Writing it also clears HR 21 bit 15 and HR 103 |
| HR 110 bit 2 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): widens the grid frequency window to 45.00-65.00 Hz. The manual has a Microgrid Link setting |
| HR 110 bit 3 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): marks the battery as shared in the data exchanged with parallel units. What a second unit does with it was not run |
| HR 110 bit 4 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py peak`): while it is set and nothing on the ARM asks for charging, the DSP gives the battery no charge power, even with surplus being exported |
| HR 110 bits 5-6 | **medium name, low unit:** black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): picks one of the DSP's CT scale factors, and the manual names a CT ratio setting. Codes 1, 2 and 3 scale as 3 : 2 : 1, which fits the manual's 3000:1, 2000:1 and 1000:1 but not the Modbus PDF's list, so the meaning of each value is open |
| HR 110 bit 7 | **low:** the Modbus PDF does not name this bit; the name comes from other models and its use is not traced |
| HR 110 bit 10 | **low:** the Modbus PDF does not name this bit. Black-box: the DSP does not connect to the grid while it is clear, which fits our name from other models, Hybrid mode |
| HR 110 bits 12-13 | **low:** goes to the DSP with bits 5-6 and extends the same CT scale code (📖). That it is a PV CT ratio is Modbus PDF only |
| HR 110 bit 14, HR 110 bit 15 | **low:** the Modbus PDF does not name this bit; the name comes from other models and its use is not traced |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 110 b0 | FunctionEn1.ubPVGridOffEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 110 b1 | FunctionEn1.ubFastZeroExport | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 110 b2 | FunctionEn1.ubMicroGridEn | bool | — | — | no | high | Modbus 0-1 (0) |
| HR 110 b3 | FunctionEn1.ubBatShared | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 110 b4 | FunctionEn1.ubChgLastEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 110 b5-6 | FunctionEn1.CTSampleRatio | — | — | — | no | n/a (inherited) | Modbus 0-3 (1) |
| HR 110 b7 | FunctionEn1 bit 7 (unnamed in the Modbus PDF) | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 110 b10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) |
| HR 110 b12-13 | FunctionEn1.PVCTSampleRatio | — | — | — | no | n/a (inherited) | Modbus 0-3 (0) |
| HR 110 b14 | FunctionEn1 bit 14 (unnamed in the Modbus PDF) | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 110 b15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |

- **Bit 2 (micro-grid) is live.** Setting it opens the frequency limits to 45.00-65.00 Hz (HR 27/28, 42/43, 46/47, 50/51) and clears several bits of HR 21. Start-up does the same while the bit is set. Clearing it doesn't bring the old limits back.
- ⚠️ **Changing bits 5-6 restarts the unit:** it raises the restart request of [HR 320](GB-HR224_322-smart-ports.md). Write the word back with those two bits as you read them.
- **The other bits are stored and do nothing.** The buzzer bit (7) is cleared at every start.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| bit 2 | **high:** run in emulation; the limits it changes are the ones the protection checks. The Modbus PDF names the bit, and the Monitor Center Overview p.21 and p.38 describes `Micro-Grid`, for a generator on the grid terminal |
| the other served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 110 bit 0 ubPVGridOffEn | Modbus PDF p.20 | `FunctionEn1.ubPVGridOffEn` | 0 disable / 1 enable |
|  | 12000XP HMI | `PV Grid Off:` checkbox, Settings › Application p1/4 | checkbox |
|  | 12000XP manual p.54 | `PV Grid Off` (Fig 14.19) | Disable / Enable |
|  | 18kPV LCD | `No Battery` checkbox, Basic (p19) | checkbox |
|  | 18kPV manual p.50; LCD Menu Map | `No Battery` | run off grid with no battery installed |
|  | 6000XP manual p.45 | setting 19 `PV Off-Grid` | enable / disable, default disable (v1.1.7 printed enable) |
|  | Lux SNA-US 6000 manual p.32 (6000XP) | setting 19 | default enable |
|  | Monitor Center Overview p.20, p.28 | `No Batteries` | lets the unit go off grid on solar alone, with no battery |
|  | Monitor Center: 12000XP manual §16 p.67; 18kPV manual v2.4.2 p.47; 6000XP manual v1.6.3 p.28 | `PV Grid Off` | off-grid output from PV with no battery; output may be unstable |
| HR 110 bit 1 ubFastZeroExport | Modbus PDF p.20 | `FunctionEn1.ubFastZeroExport` | 0 disable / 1 enable |
|  | 18kPV LCD | `Zero Export` checkbox, export page (p56-p61) | checkbox |
|  | 18kPV manual p.51, p.62; LCD Menu Map | `Zero Export` | stop export to the grid |
|  | Monitor Center Overview p.20, p.29; 18kPV manual v2.4.2 p.43, p.48 | `Fast Zero Export` | adjust output faster than the normal 5 s step to avoid export |
| HR 110 bit 2 ubMicroGridEn | Modbus PDF p.20 | `FunctionEn1.ubMicroGridEn` | 0 disable / 1 enable |
|  | 18kPV LCD | `Micro-grid` checkbox, Basic (p19) | checkbox |
|  | 18kPV manual p.50; LCD Menu Map | `Micro-grid` / `Micro-Grid` | for a generator wired to the grid terminal |
|  | Monitor Center Overview p.21, p.38, p.39 | `Micro-Grid` | only with a generator on the grid terminal: charge from that AC and export nothing |
| HR 110 bit 3 ubBatShared | Modbus PDF p.20 | `FunctionEn1. ubBatShared` | 0 disable / 1 enable |
|  | 12000XP HMI | `Battery Shared:` checkbox, Settings › Application p4/4 | checkbox |
|  | 12000XP manual p.55 | `Battery Shared` (Fig 14.21; also p.40) | Disabled / Enabled, default Disabled |
|  | 18kPV LCD | `Share battery` checkbox, parallel page (p56) | checkbox |
|  | 18kPV manual p.51, p.31 | `Share battery` | enable on every paralleled unit on one battery bank |
|  | 6000XP manual p.46, p.27 | setting 21 `Battery Share` | default disable |
|  | Monitor Center Overview p.21 | `Share Battery` | parallel units on one bank; the master broadcasts the battery data |
|  | Monitor Center: 12000XP manual §16 p.67; 18kPV manual v2.4.2 p.43, p.48; 6000XP manual v1.6.3 p.28 | `Battery Shared` / `Share Battery` | as the Overview; 6000XP: the unit wired to the battery broadcasts its data |
| HR 110 bit 4 ubChgLastEn | Modbus PDF p.20 | `FunctionEn1. ubChgLastEn` | 0 disable / 1 enable |
|  | 18kPV LCD | `Charge last` checkbox, Basic (p19) | checkbox |
|  | 18kPV manual p.50; LCD Menu Map | `Charge last` / `Charge Last` | solar to loads and export first, battery last |
|  | Monitor Center Overview p.23, p.37 | `Charge Last` | battery gets the lowest charge priority, for oversized PV |
| HR 110 bits 5-6 CTSampleRatio | Modbus PDF p.20 | `FunctionEn1. CTSampleRatio` | 0 = 1/1000, 1 = 1/3000 |
|  | 12000XP HMI | `CT Sample Ratio:` Settings › Application p3/4 (only with `Grid CT Connection` on) | 0 `1000:1`, 1 `3000:1`, 2 `2000:1`, 3 `-` |
|  | 18kPV LCD | `CT ratio` drop-down, Basic (p19, p46, p54) | 0 `1/1000`, 1 `1/3000`, 2 `1:2000` |
|  | 18kPV manual p.26; LCD Menu Map | `CT Ratio` | three CT winding ratios, 1000:1, 2000:1, 3000:1 |
|  | Lux SNA-US 12K manual p.33 (12000XP) | — (Application (3) prose) | CT ratio 1000:1 default, or 2000:1 / 3000:1 |
|  | Monitor Center Overview p.19, p.30; 18kPV manual v2.4.2 p.47 | `Measurement` | pick meter type or CT sample ratio to match the installed device; default 1000/1 |
| HR 110 bit 7 | Modbus PDF | — | not listed |
|  | 12000XP HMI | `Buzzer Enable:` checkbox, Settings › Common p2/2 | checkbox |
|  | 12000XP manual p.53 | `Buzzer Enable` (Fig 14.18) | alarm (incl. key beeps) on/off, default Enable |
|  | 6000XP LCD | setting 05 / home icon 26.08 | icon lit while set |
|  | 6000XP manual p.41 | setting 5 `Buzzer Enable` | default enable |
|  | Monitor Center: 12000XP manual §16 p.66; 6000XP manual v1.6.3 p.27 | `Buzzer Enable` | alarm buzzer on/off |
| HR 110 bit 10 | Modbus PDF | — | not listed |
|  | 12000XP HMI | `Hybrid Mode:` checkbox, Settings › Application p3/4 (Hybrid Setting) | checkbox |
|  | 12000XP manual p.76 | — | "hybrid mode" appears only in the status table, not as a setting |
| HR 110 bits 12-13 PVCTSampleRatio | Modbus PDF p.20 | `FunctionEn1. PVCTSampleRatio` | 0 = 1/1000, 1 = 1/3000 |
|  | others | — | silent |
| HR 110 bit 14 | Modbus PDF | — | not listed |
|  | 12000XP HMI | `Green Function Enable:` checkbox, Settings › Common p1/2 | checkbox |
|  | 12000XP manual p.53 | `Green Function Enable` (Fig 14.17) | EPS idle power saving, default Disable |
|  | 6000XP manual p.45 | setting 20 `Power Save Function` (Green Function) | default disabled |
|  | Monitor Center: 6000XP manual v1.6.3 p.27 | `Green Function Enable` | cut output if the load stays under 60 W for over 10 min |
| HR 110 bit 15 | Modbus PDF | — | not listed |
|  | 12000XP HMI | `Battery ECO Enable:` checkbox, Settings › Common p1/2 | checkbox |
|  | 12000XP manual p.53 | `Battery ECO Enable` (Fig 14.17) | go to bypass once On-Grid EOD is reached with AC charge off |
|  | 6000XP manual p.45 | setting 20 `Power Save Function` (ECO Mode) | default disabled |
|  | Monitor Center: 12000XP manual §16 p.66; 6000XP manual v1.6.3 p.27 | `Battery ECO Enable` | bypass at On-Grid EOD with AC charge off, until recharged; switch-over up to 15 ms |

| field | our description vs the Monitor Center |
|---|---|
| HR 110 bit 0 ubPVGridOffEn | agrees |
| HR 110 bit 1 ubFastZeroExport | adds: which models show it |
| HR 110 bit 2 ubMicroGridEn | agrees on meaning; behaviour not traced |
| HR 110 bit 3 ubBatShared | adds: the HR 112 side-effect and the HR 101/102 link |
| HR 110 bit 4 ubChgLastEn | agrees |
| HR 110 bits 5-6 CTSampleRatio | narrows: the Overview's `Measurement` also covers the meter type, which is not this field; adds: the numeric codes and value 2 |
| HR 110 bit 7 | agrees (manual chapters; Overview silent) |
| HR 110 bit 14 | agrees (6000XP chapter); its threshold not traced |
| HR 110 bit 15 | agrees (manual chapters) |

The Monitor Center is silent on: HR 110 bit 10, HR 110 bits 12-13 PVCTSampleRatio.

### Trace evidence (12000XP)

- **Storage:** HR 110 is the **upper half** of the 32-bit config word at `0x2000c86f` (`0x2000c85c+0x13`); the lower half is HR 21 FuncEn. So HR 110 bit *n* = word bit *n*+16 (raw u16 at `0x2000c871`, which is why `ramxref.py 0x2000c871` finds nothing — every access is a word access at `+0x13`).
- **Modbus end:** HR getter `sub_0801d48c` case 110 returns `word(+0x13) >> 16` raw.
- **HMI end:** `PV Grid Off` drawer `sub_08008790` / editor `sub_0800876a` read/`bfi` word bit 16; `Battery Shared` drawer `sub_0800ac14` / editor `sub_0800ab88` word bit 19.
- **Render check:** toggling word bit 16 flips the p1 `PV Grid Off` checkbox; setting word bit 19 checks p4 `Battery Shared`.
- **More HMI fields on this word (found by joining every HR getter's RAM against the HMI-band readers from `tools/ramxref.py`):** the Settings field table `0x200008d0` (label `+8`, value drawer `+0xc`; dumped after boot) names the drawer for each:

  | entry | label | drawer / editor | word bit | HR 110 bit |
  |---|---|---|---|---|
  | 10 | `Green Function Enable:` | `sub_08008814` / `sub_080087f2` | 30 | 14 |
  | 11 | `Battery ECO Enable:` | `sub_080087d4` / `sub_080087b2` | 31 | 15 |
  | 12 | `Buzzer Enable:` | `sub_08008580` / `sub_0800855c` | 23 | 7 |
  | 29 | `Hybrid Mode:` | `sub_080086a0` / `sub_0800867c` | 26 | 10 |
  | 33 | `CT Sample Ratio:` | `sub_080080e0` / `sub_080080b4` (2-bit, option list via `sub_0800acc2`) | 21-22 | 5-6 |

  A Settings crawl with a code hook ran each drawer on the matching page. Render checks (seeded word `0x2000c86f`, keys from [provenance.md](provenance.md#factory-hmi-screen-map-07-image-and-key-paths)): bits 30+31 set → Common p1 `Green Function Enable` and `Battery ECO Enable` checked, clear → unchecked; bit 23 set → Common p2 `Buzzer Enable` checked; bit 26 set → Application p3 `Hybrid Mode` checked. With `0x2000c87f` bit 18 (HR 226 b2 `Grid CT Connection`) set, Application p3 grows two rows, `CT Sample Ratio:` and `CT Direction Reversed:` (HR 179 b0, see [HR176_180](HR176_180-power-caps-fans-FunctionEn2.md)); bits 21-22 = 0/1/2/3 render `1000:1` / `3000:1` / `2000:1` / `-`.

### Names and terminology

- Modbus PDF `ubBatShared` = 12000XP HMI/manual `Battery Shared` = 18kPV LCD/manual `Share battery`; Modbus PDF `ubPVGridOffEn` = 12000XP `PV Grid Off` = 18kPV `No Battery`; Modbus PDF `ubFastZeroExport` = 18kPV `Zero Export`.

### Conflicts

- **Bit 0 default (12000XP):** set at cold boot, while the 12000XP manual default was noted as Disable.
- **Bit 0 default (18kPV):** the description gives the default as set, but the 18kPV's factory default `0x0400` has bit 0 clear.
- **Bit 0 default (6000XP):** manual v1.7.3 p.45 says disable; the code default, the factory restore, manual v1.1.7 and the Lux manual say enable.
- **Bit 7 default (6000XP):** the manual (enable) matches the short-boot code default, but the full emulated boot holds the bit clear.

### Is Hybrid Mode dead? (12000XP and 6000XP)

**No: the code is live, but refused on grid-default selector 1** (HR 0 bits 0-4), the value on the one 12000XP and the two
6000XPs we have readings from. Images: 12000XP com `ceaa-07xx`, DSP `CEAA-xx09`; 6000XP com `ccaa-xx12xx`, DSP `CCAA-xxxx12`.

| | 12000XP | 6000XP |
|---|---|---|
| write gate (emulated) | setting bit 10 is refused (exception 3) on selector 1 or 5 (`0x08020cbc`); accepted on 0 and 2 | refused on selector 1 only (`0x08037d84`); accepted on 0, 2, 5 and 8. `xx15xx` refuses 1 and 5 (`0x0803a1be`, static) |
| changing the selector to 1 or 5 with bit 10 on (emulated) | clears it (`0x08012fca`) | **`xx12xx` leaves it on.** `xx15xx` clears it (`0x08015240`, static) |
| routes that skip the gate (static) | parallel sync adopts a peer's bit (`0x08024dd2`); the panel's own setter has no check (`sub_0800867c`), but its page is hidden; the settings check at boot doesn't clear a stored bit (emulated) | parallel sync (`0x0801f1e6`) |
| panel | the Hybrid Setting page isn't in the menu on selector 1 or 5 (`sub_0800cd9c`; rendered: 3 Application pages on 1, 4 on 0) | the LCD's hybrid/export/percent views are skipped on selector 1 (`0x08009d2e`, static) |
| defaults | selector 1 or 5 clears bit 10, HR 21 bit 15 and HR 103 (`0x08012fca`, static) | `xx12xx`: nothing on the selector. HR 19 (device type) bits 9-12 = 5 turns bit 10 and HR 21 bit 15 **on**, at 50 % (`0x08015170`, static); a 6000XP is device type 38, where that field is 0 |
| ARM reader | power calculation `sub_08018d44` (`0x08019650`, `0x08019804`) | power calculation (`0x080125f4`) |
| sent to the DSP | config block 0 `0x1c` bit 5; HR 21 bit 15 is bit 0 of the same byte | same |
| DSP readers of bit 5 (static) | flags word `0xae04`: grid power loop, status codes, on-grid transition checks (e.g. `0x9740a`, `0x980a1`, `0x987d7`) | flags word `0x9b05`: seven functions (e.g. `0x3ef6a8`, `0x3ef7f8`, `0x3f237c`) |

- **Not `n/a (unused)`:** both ARMs and both DSPs read it, so the [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12)
  doesn't apply.
- **Hardware:** firmware can't show whether these units have the hardware to run on-grid in hybrid mode. The only defaults that turn it
  on are for another device type, so the code is likely shared with a different product (inferred).
- **HR 21 bit 15 is not locked, and has a use of its own.** On selector 1 both ARMs accept writes to it and to HR 103 (emulated).
  With HR 179 bit 11 (AC couple) on, both DSPs test it, without bit 10, in the grid-present states `0x04`, `0x10`, `0x11` and
  `0x19`, before they switch an output that looks like the AC-couple/Smart Load port relay (`FUN_0009c718`; 6000XP `FUN_003efda0`;
  static, the output isn't traced to a part). The 12000XP ARM's [AC-couple controller](IR153_235-beyond-spec.md#ir-153--ac-couple-power)
  has the same condition. Emulated on the 12000XP with HR 0 = `0x1ac1`, bit 10 off and HR 179 bit 11 on: IR 77 bit 2 (AC couple engaged)
  sets in states `0x04`, `0x10`, `0x11` and `0x19` with HR 21 bit 15 on, and in none of them with it off. So it lets AC-coupled PV
  stay connected while the grid is present. Surplus reaching the grid is inferred, but the [export reading](IR026_027-Ptogrid_Ptouser.md)
  (IR 26) has its own branch for exactly this case, on both models. HR 103 isn't tested on this path.
- **Don't change the selector to unlock bit 10:** it also reloads the grid-protection limits ([HR 0](HR000_001-model-code.md)).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HMI render (bits 5-6, 7, 10, 14, 15):** no test yet. Proven by render checks only (`tools/hmi_trace.py shot`, seeded `0x2000c86f`); see Trace evidence.
- **DSP config-push (T10/T25):** FunctionEn1 is bit-remapped into config-frame **block 0 @0x1c** (low byte of the DSP `0xAD84` flags word, over a `0x02` base): bit0→`0x80`, bit7→`0x10`, bit10→`0x20` (factory-decoded). (The AC-charge-enable bit `0x08` comes from HR 112 `SET_SYSTEM_TYPE` bit0, not FunctionEn1.) Routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`). Note: `0x1c` also carries a `0x02` "FuncEn-not-configured" latch that the factory clears on the first HR 21 write; ours is always configured so it omits `0x02`, making `0x1c` byte-exact ours==factory in the configured state. See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md) and [block-00](../ARM-USART3-DSP/block-00-output-priority.md).

- **Flash persistence (T03):** HR 110 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).

## History

- 2026-12: "Is Hybrid Mode dead?" gained the selector-change test and the routes around the write gate. "Locked out on selector 1" has
  one exception over Modbus: on 6000XP `xx12` firmware, bit 10 set on another selector stays on after changing to 1.
- 2026-12, [user override](provenance.md#user-overrides): bit 10 on the 12000XP (was medium) and 6000XP (low on evidence too) is never published.
- 2026-12: a first version of "Is Hybrid Mode dead?" said 6000XP selector 5 turns hybrid mode on. The field tested there is HR 19
  bits 9-12, not HR 0.
- 2026-12: the 12000XP section said export needs Hybrid Mode, full stop. HR 21 bit 15 also acts alone in AC coupling. The 6000XP
  rating note called bit 10 "stored only"; its ARM and DSP read it.
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 110 bit 0, bit 3, bit 14, bit 15 on the 6000XP went from medium to high.
- 2026-12, [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): HR 110 bit 1, bit 2, bit 4, bits 12-13 on the 6000XP went from low to n/a (unused).
- 2026-12: the GridBOSS section was added.
