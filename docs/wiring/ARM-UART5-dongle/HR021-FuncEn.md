# HR 21 — FuncEn (function-enable bitfield)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 21 bit 0 | FuncEn.EPSEn | Off-grid (EPS) mode enable | Off-grid (backup) output enable: on the 18kPV it is the LCD's `Offgrid output` and lights the UPS icon. The 12000XP and 6000XP store and serve it, but no 12000XP reader was found (factory default set). | HMI trace |
| HR 21 bit 1 | FuncEn.OVFLoadDerateEn | Over-frequency load derate enable | Over-frequency derate enable, per the Modbus PDF. Live on the 12000XP (pushed to the DSP); stored on the 18kPV; no panel field. Effect not traced. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 bit 2 | FuncEn.DRMSEn | DRMS enable | DRMS (demand response) enable, per the Modbus PDF. Stored on every model; no 12000XP reader; no panel field. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 bit 3 | FuncEn.LVRTEn | Low-voltage ride-through enable | Low-voltage ride-through enable, per the Modbus PDF. Stored on every model; no 12000XP reader; no panel field. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 bit 4 | FuncEn.AntiIslandEn | Anti-islanding enable | Anti-islanding enable, per the Modbus PDF. Live on the 12000XP (pushed to the DSP); no panel field. Effect not traced. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 bit 5 | FuncEn.NeutralDetectEn | Neutral (zero-ground) detect enable | Neutral / ground connection check enable, per the Modbus PDF. Stored on every model; no 12000XP reader; no panel field. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 bit 6 | FuncEn.GridOnPowerSSEn | Grid-connect power soft-start enable | Grid-connect power soft-start enable, per the Modbus PDF. Live on the 12000XP (pushed to the DSP); no panel field. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 bit 7 | FuncEn.ACChargeEn | AC charge enable | Lets the grid charge the battery: the 18kPV LCD's `AC charge`. The 12000XP ignores it (its AC charge follows HR 120 bits 1-3), though its defaults set it. | HMI trace |
| HR 21 bit 8 | FuncEn.SWSeamlesslyEn | Seamless off-grid switching enable | Seamless switch to backup output on an outage: the 18kPV LCD's `Seamless switch`. No 12000XP reader (factory default set). | HMI trace |
| HR 21 bit 9 | FuncEn.SetToStandby | Normal/Standby (0 Standby, 1 Normal) | Run state: 0 Standby, 1 Normal (the Modbus PDF's "power on"). On the 18kPV the `Standby:` box is ticked when the bit is 0. The 12000XP boot check forces it back to 1, so Standby doesn't survive a reboot there. | HMI trace |
| HR 21 bit 10 | FuncEn.ForcedDischgEn | Forced discharge enable | Forced discharge enable: the 18kPV LCD's `Forced discharge`. Live on the 12000XP, though the windows bits 10/11 enable (HR 74-89) aren't served there; a 6000XP write that sets it reads back clear. The 12000XP boot check clears bits 10 and 11 if both are set. | HMI trace |
| HR 21 bit 11 | FuncEn.ForcedChgEn | Forced charge enable | PV-first ("charge first") charging enable, the 18kPV LCD's `Charge first(PV)`, despite the Modbus PDF's "force charge" name. The 12000XP and 6000XP pass it to their DSPs, which never act on it; their PV charge priority is AC First (HR 152-157). See bit 10 for the both-set rule. | HMI trace |
| HR 21 bit 12 | FuncEn.ISOEn | ISO (PV insulation) detection enable | PV insulation-resistance check enable (12000XP `ISO Enable`, 6000XP `PV Isolation Protection`); default off. Live on the 12000XP (pushed to the DSP). | HMI trace |
| HR 21 bit 13 | FuncEn.GFCIEn | GFCI enable | GFCI (ground-fault current) enable, per the Modbus PDF. Live on the 12000XP (pushed to the DSP); no panel field. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 bit 14 | FuncEn.DCIEn | DCI enable | DC-injection check enable, per the Modbus PDF. Stored on every model; no 12000XP reader; no panel field. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 21 bit 15 | FuncEn.FeedInGridEn | Export to grid enable | Export-to-grid enable, the `Export to Grid` checkbox on the 12000XP HMI and 18kPV LCD: 1 allows export. On the 12000XP it is cleared by the regional defaults. | HMI trace |

## Behavior

- **Write HR 21 as read-modify-write.** One word holds 16 independent enables.
- **Bit 9 is the run state:** 0 = Standby, 1 = Normal. On the 12000XP, Standby doesn't survive a reboot: the boot check sets the
  bit again.
- **Many bits do nothing on some models.** Bits 0, 2, 3, 7, 8 and 14 have no function on the 12000XP and 6000XP. Neither has
  bit 5 on the 12000XP or bit 13 on the 6000XP. The 18kPV has a screen field for bits 0, 7-11 and 15 only.
- **Bit 7 doesn't enable AC charge on the 12000XP.** HR 120 bits 1-3 do.
- **Bits 10 and 11 can't both stay set** on the 12000XP: the boot check clears both.
- **Bit 11 is PV-first charging** on the 18kPV LCD (`Charge first(PV)`), despite the Modbus PDF's "force charge" name.
- **HR 21 and HR 110 share one 32-bit RAM word** on the 12000XP, HR 21 being the low half.

## 12000XP

> Firmware: `ceaa-07xx`.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 21 bit 0 | FuncEn.EPSEn | bool | — | — | no | n/a (unused) | — |
| HR 21 bit 1 | FuncEn.OVFLoadDerateEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 2 | FuncEn.DRMSEn | bool | — | — | no | n/a (unused) | — |
| HR 21 bit 3 | FuncEn.LVRTEn | bool | — | — | no | n/a (unused) | — |
| HR 21 bit 4 | FuncEn.AntiIslandEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 5 | FuncEn.NeutralDetectEn | bool | — | — | no | n/a (unused) | — |
| HR 21 bit 6 | FuncEn.GridOnPowerSSEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 7 | FuncEn.ACChargeEn | bool | — | — | no | n/a (unused) | — |
| HR 21 bit 8 | FuncEn.SWSeamlesslyEn | bool | — | — | no | n/a (unused) | — |
| HR 21 bit 9 | FuncEn.SetToStandby | enum | — | — | yes | very high | 0-1 (1) |
| HR 21 bit 10 | FuncEn.ForcedDischgEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 11 | FuncEn.ForcedChgEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 12 | FuncEn.ISOEn | bool | — | — | yes | very high | 0-1 (0) |
| HR 21 bit 13 | FuncEn.GFCIEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 14 | FuncEn.DCIEn | bool | — | — | no | n/a (unused) | — |
| HR 21 bit 15 | FuncEn.FeedInGridEn | bool | — | — | yes | low (user override) | 0-1 (0) |

**Served from:** the low half of the u32 at `0x2000c86f` (settings `+0x13`), unmodified. The high half is
[HR 110](HR110-FunctionEn1.md).

| bit | shown as |
|---|---|
| 9 | `Normal/Standby:` Settings › Common p1/2 row 1: 0 → `Standby`, 1 → `Normal` |
| 12 | `ISO Enable:` checkbox, Settings › Common p1/2 last row |
| 15 | `Export to Grid:` checkbox, Settings › Application p3/4 (Hybrid Setting) |
| 0-8, 10, 11, 13, 14 | nothing: no Settings item reads them |

### Writes and side-effects

- **Persisted** to config flash and pushed to the DSP in the config snapshot over USART3
  ([`docs/08`](../../08-arm-dsp-config-protocol.md)). Only the live bits (1, 4, 6, 9-13, 15) reach it
  ([bit by bit](#which-bits-the-12000xp-uses-prompted-by-the-18kpv)).
- **Bit 9:** Standby set over Modbus or on the panel **doesn't survive a reboot**. The boot sanitiser `sub_08013808` forces 0 → 1,
  so a value read after a cold boot always has `0x200` set. The getter itself adds nothing
  ([docs/31 Q8](../../31-factory-quirks.md)).
- **Bits 10 and 11:** the boot sanitiser clears both if both are set. They are pushed to the DSP, but the windows they enable
  (HR 74-89) aren't served on this image.
- **Bit 15:** the regional-defaults routine `sub_08012f06` clears it on grid-default selector 1 or 5. The Modbus write is still accepted on
  selector 1 (emulated). Normal export also needs HR 110 bit 10, which selector 1 refuses, but with AC couple on this bit acts alone
  ([details](HR110-FunctionEn1.md#is-hybrid-mode-dead-12000xp-and-6000xp)).
- **Defaults:** `sub_0801319a` sets bits 0, 7, 8 and 9, so HR 21 = `0x0381` (897, also the boot read).

### Why these ratings

| field | basis |
|---|---|
| bits 0, 2, 3, 5, 7, 8, 14 | **n/a (unused):** no ARM reader extracts them, the settings sync never touches them, and no byte of DSP config blocks 0-11 moves. No HMI field reads them; the Modbus PDF names them. [Rule](provenance.md#never-used-fields-owner-decision-2026-12), [evidence](#which-bits-the-12000xp-uses-prompted-by-the-18kpv) |
| bits 1, 4, 6, 10, 11, 13 | **low:** Modbus PDF only (p.14-15). They have a consumer, which shows that a bit is live, not what it means |
| bit 9 | **very high** (name, values, default): HMI, rendered both ways + 12000XP manual p.53 (Fig 14.17, `Normal` is the default), p.66 + Modbus PDF p.14 |
| bit 12 | **very high** (name, values, default): HMI, rendered both ways + 12000XP manual p.53 (Fig 14.17, PV insulation detection, `Disable` is the default) + Modbus PDF p.15 |
| bit 15 | **low by user override: never publish** ([overrides](provenance.md#user-overrides)). **Evidence alone: very high.** **Name very high:** HMI, render-traced on the served word + Lux SNA-US 12K manual p.33 (Application (3), export-to-grid enable) + Modbus PDF p.15. **Values high:** rendered checked/unchecked = 1/0 + the Lux manual's enable item, which gives no default; Modbus PDF 0/1. The 12000XP manual is silent (its Application tab predates the 4th page; searched: export, feed-in, zero, Hybrid) |

The defaults of the bits without a screen field are **medium** (firmware only).

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 21 22` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 21 bit 0 | FuncEn.EPSEn | bool | — | — | yes | very high | 0-1 (0) |
| HR 21 bit 1 | FuncEn.OVFLoadDerateEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 2 | FuncEn.DRMSEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 3 | FuncEn.LVRTEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 4 | FuncEn.AntiIslandEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 5 | FuncEn.NeutralDetectEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 6 | FuncEn.GridOnPowerSSEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 7 | FuncEn.ACChargeEn | bool | — | — | yes | very high | 0-1 (0) |
| HR 21 bit 8 | FuncEn.SWSeamlesslyEn | bool | — | — | yes | very high | 0-1 (0) |
| HR 21 bit 9 | FuncEn.SetToStandby | enum | — | — | yes | very high | 0-1 (1) |
| HR 21 bit 10 | FuncEn.ForcedDischgEn | bool | — | — | yes | very high | 0-1 (0) |
| HR 21 bit 11 | FuncEn.ForcedChgEn | bool | — | — | yes | high | 0-1 (0) |
| HR 21 bit 12 | FuncEn.ISOEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 13 | FuncEn.GFCIEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 14 | FuncEn.DCIEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 15 | FuncEn.FeedInGridEn | bool | — | — | yes | very high | 0-1 (0) |

HR 21 is the u16 at `0x200088fc` (cold boot `0x0200`: only bit 9 set). Writes accept any word. No VP carries the whole word, but
the settings filler `sub_08035600` copies single bits into LCD variables. Each bit was flipped and every VP diffed:

| bit | VP | LCD |
|---|---|---|
| 0 EPSEn | `5110` bit 0; `5111` | Advanced (p19) `Offgrid output` checkbox; home page (p8) UPS icon: 0 → grey (icon 101), 1 → green (icon 100) |
| 7 ACChargeEn | `511D` | Charge (p21, p29) `AC charge` checkbox |
| 8 SWSeamlesslyEn | `5110` bit 6 | Advanced (p19) `Seamless switch` checkbox |
| 9 SetToStandby | `5116`, inverted (bit 0 → 1) | Basic (p20, p28, p31) `Standby:` checkbox |
| 10 ForcedDischgEn | `5134` | Discharge (p22, p30) `Forced discharge` checkbox |
| 11 ForcedChgEn | `5125` | Charge (p26, p33) `Charge first(PV)` checkbox |
| 15 FeedInGridEn | `510D` bit 0 | Advanced, export section (p56-p61) `Export to Grid` checkbox |

- **Bits 1-6 and 12-14 reach no VP.** They're stored, but no LCD field shows them.
- **VP `5110` is a packed checkbox word:** its other bits come from other registers, e.g. `CT direction reversed` and `Charge last`
  on p19.
- **Bit 11** matches the HR 76-89 windows, which the LCD also labels "Charge first"
  ([`HR064_089`](HR064_089-charge-discharge-schedule.md#18kpv)).

### Why these ratings (18kPV)

| field | basis |
|---|---|
| bit 0 | **very high:** LCD + 18kPV manual p.50 text and Advanced figure `Off-grid output` + Modbus PDF "off-grid mode enabled" |
| bit 7 | **very high:** LCD + 18kPV manual p.47 text and Charge figure `AC Charge` + Modbus PDF |
| bit 8 | **very high:** LCD + 18kPV manual p.50 text and Advanced figure + Modbus PDF |
| bit 9 | **very high:** LCD, ticked when the bit is 0 + 18kPV manual p.47 text and Basic figure `Standby` + Modbus PDF |
| bit 10 | **very high:** LCD + 18kPV manual p.48 text and Discharge figure + Modbus PDF |
| bit 11 | **high:** LCD + 18kPV manual p.48 text and Charge figure `Charge first (PV)`. The Modbus PDF's "force charge" wording doesn't clearly mean PV-first charging, so it adds nothing |
| bit 15 | **very high:** LCD + 18kPV manual p.51 text and Advanced figure + Modbus PDF `FeedInGridEn` |
| bits 1-6, 12-14 | **low:** Modbus PDF only. No LCD field; the 18kPV manual is silent |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 21 bit 0 | FuncEn.EPSEn | bool | — | — | no | n/a (unused) | — |
| HR 21 bit 1 | FuncEn.OVFLoadDerateEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 2 | FuncEn.DRMSEn | bool | — | — | no | n/a (unused) | — |
| HR 21 bit 3 | FuncEn.LVRTEn | bool | — | — | no | n/a (unused) | — |
| HR 21 bit 4 | FuncEn.AntiIslandEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 5 | FuncEn.NeutralDetectEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 6 | FuncEn.GridOnPowerSSEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 7 | FuncEn.ACChargeEn | bool | — | — | no | n/a (unused) | — |
| HR 21 bit 8 | FuncEn.SWSeamlesslyEn | bool | — | — | no | n/a (unused) | — |
| HR 21 bit 9 | FuncEn.SetToStandby | enum | — | — | no | high | 0-1 (1) |
| HR 21 bit 10 | FuncEn.ForcedDischgEn | bool | — | — | no | low | 0-1 (0); setting it reads back 0 |
| HR 21 bit 11 | FuncEn.ForcedChgEn | bool | — | — | no | low | 0-1 (0) |
| HR 21 bit 12 | FuncEn.ISOEn | bool | — | — | no | high | 0-1 (0) |
| HR 21 bit 13 | FuncEn.GFCIEn | bool | — | — | no | n/a (unused) | — |
| HR 21 bit 14 | FuncEn.DCIEn | bool | — | — | no | n/a (unused) | — |
| HR 21 bit 15 | FuncEn.FeedInGridEn | bool | — | — | no | low (user override) | 0-1 (0) |

**Served from:** the low half of the u32 at `0x200063bf`. The boot default is `897` (`0x0381`: bits 0, 7, 8 and 9 set).

| bit | 6000XP manual |
|---|---|
| 7 | p.44 setting 14 `AC Charge Setting` (enable AC charging first). The LCD neither reads nor edits this bit, so that setting edits some other field |
| 9 | v1.6.3 p.27 `Normal / Standby`, a web setting (Installer Settings › Common, also v1.1.7-v1.6.0; dropped from v1.7.x). Normal runs the inverter, Standby halts all power input and output |
| 12 | p.48 setting 27 `PV Isolation Protection`, enable/disable, default disable |
| others | silent |

- **Shown as:** no bit is traced to the emulated segment LCD (`tools/seg6k.py`).
- **Writes** (`tools/write6k.py`): every bit can be set and cleared, except **bit 10**: a write that sets it reads back with it
  clear.
- **Bits read by the firmware:** 1, 4, 5, 6, 9-12 and 15. Unlike on the 12000XP, bit 5 is live (`sub_0802725c` packs it into a peer
  frame), and bit 13 isn't pushed.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| bits 0, 2, 3, 7, 8, 13, 14 | **n/a (unused):** no ARM reader extracts them, the LCD neither reads nor edits them, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control). [Rule and method](provenance.md#never-used-fields-owner-decision-2026-12). The Modbus PDF names them; for bit 7 so do the 6000XP manual p.44 and the Monitor Center Overview p.23, p.33 (`AC Charge Enable`) |
| bits 1, 4, 5, 6, 10, 11, 15 | **low:** Modbus PDF only; the 6000XP manual is silent |
| bit 9 | **high:** Monitor Center Overview p.20, p.28 `Normal/Standby` + 6000XP manual v1.6.3 p.27, itself a Monitor Center chapter. Neither gives values, so 0 Standby / 1 Normal rests on the Modbus PDF. The default has the bit set = Normal |
| bit 12 | **high:** 6000XP manual p.48 (setting 27) + Monitor Center (6000XP manual v1.6.3 p.27, web setting `ISO Enable`) |

**Bit 12's default is disable.** The [factory restore](provenance.md#6000xp-factory-restore-defaults) `All to Default` writes
HR 21 = `0x0381` whole, bit 12 clear, on every grid-type selector. That agrees with the 6000XP manual v1.7.3 p.48, and with
v1.3 on. Manual v1.1.7 p.52 printed the default as enable, and so does the Lux SNA-US 6000 manual p.35 (setting 27); the EG4
manual wins.

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 21 bit 0 | FuncEn.EPSEn | bool | — | — | no | medium | 0-1 (1) |
| HR 21 bit 1 | FuncEn.OVFLoadDerateEn | bool | — | — | no | medium | 0-1 (0) |
| HR 21 bit 2 | FuncEn.DRMSEn | bool | — | — | no | low | 0-1 (1) |
| HR 21 bit 3 | FuncEn.LVRTEn | bool | — | — | no | medium | 0-1 (0) |
| HR 21 bit 4 | FuncEn.AntiIslandEn | bool | — | — | no | medium | 0-1 (1) |
| HR 21 bit 5 | FuncEn.NeutralDetectEn | bool | — | — | no | medium | 0-1 (0) |
| HR 21 bit 6 | FuncEn.GridOnPowerSSEn | bool | — | — | no | medium | 0-1 (1) |
| HR 21 bit 7 | FuncEn.ACChargeEn | bool | — | — | no | medium | 0-1 (0) |
| HR 21 bit 8 | FuncEn.SWSeamlesslyEn | bool | — | — | no | medium | 0-1 (0) |
| HR 21 bit 9 | FuncEn.SetToStandby | enum | — | — | no | medium | 0-1 (1) |
| HR 21 bit 10 | FuncEn.ForcedDischgEn | bool | — | — | no | medium | 0-1 (0) |
| HR 21 bit 11 | FuncEn.ForcedChgEn | bool | — | — | no | medium | 0-1 (0) |
| HR 21 bit 12 | FuncEn.ISOEn | bool | — | — | no | medium | 0-1 (1) |
| HR 21 bit 13 | FuncEn.GFCIEn | bool | — | — | no | medium | 0-1 (1) |
| HR 21 bit 14 | FuncEn.DCIEn | bool | — | — | no | medium | 0-1 (1) |
| HR 21 bit 15 | FuncEn.FeedInGridEn | bool | — | — | no | medium | 0-1 (1) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 21 | `0x2000d580` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 21 bit 0 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): off-grid running is allowed only while it is set, and bit 8 does nothing without it |
| HR 21 bit 1 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): power falls with frequency only while it is set |
| HR 21 bit 2 | **low:** Modbus PDF only. It reaches the DSP, but nothing there was found to read it, and it changes nothing else on the ARM (`tools/xr60_trace.py unused`) |
| HR 21 bit 3 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): the DSP enters its ride-through state on a low or high grid voltage only while it is set |
| HR 21 bit 4 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): the DSP adds a disturbance to its frequency only while it is set, and only when the mains period drifts. That is how anti-islanding works |
| HR 21 bit 5 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): the neutral fault can only be raised while it is set. The limit is HR 242 |
| HR 21 bit 6 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): turns the HR 63 power ramp on |
| HR 21 bit 7 | **medium:** black-box on the ARM: inside its time window, the AC charge request (`0x08069714`) is raised only while this bit is set |
| HR 21 bit 8 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): the fast grid-loss check, 40 calls of the sampling routine, runs only while bits 8 and 0 are both set. The transfer itself was not run |
| HR 21 bit 9 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py enables`): with it clear the DSP keeps its run flag at 0 even when the ARM orders a run, so 0 = standby and 1 = on |
| HR 21 bit 10 | **medium:** black-box on the ARM: inside its time window, the forced discharge request (`0x08068c02`) is raised only while this bit is set |
| HR 21 bit 11 | **medium:** black-box on the ARM: inside its time window, the PV first request (`0x08069100`) is raised only while this bit is set |
| HR 21 bit 12 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): with it clear the DSP skips the insulation (ISO) self-test |
| HR 21 bit 13 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): with it clear the DSP drops the GFCI fault |
| HR 21 bit 14 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): the DCI (DC injection) fault is raised only while it is set |
| HR 21 bit 15 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py switches`): clearing it sets the export limit to 0, and the ARM also zeroes HR 103 |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 21 bit 0 | FuncEn.EPSEn | — | — | — | no | n/a (inherited) | 0-1 (1) |
| HR 21 bit 1 | FuncEn.OVFLoadDerateEn | — | — | — | no | n/a (inherited) | 0-1 (0) |
| HR 21 bit 2 | FuncEn.DRMSEn | — | — | — | no | n/a (inherited) | 0-1 (1) |
| HR 21 bit 3 | FuncEn.LVRTEn | — | — | — | no | n/a (inherited) | 0-1 (0) |
| HR 21 bit 4 | FuncEn.AntiIslandEn | — | — | — | no | n/a (inherited) | 0-1 (1) |
| HR 21 bit 5 | FuncEn.NeutralDetectEn | — | — | — | no | n/a (inherited) | 0-1 (0) |
| HR 21 bit 6 | FuncEn.GridOnPowerSSEn | — | — | — | no | n/a (inherited) | 0-1 (1) |
| HR 21 bit 7 | FuncEn.ACChargeEn | — | — | — | no | n/a (inherited) | 0-1 (0) |
| HR 21 bit 8 | FuncEn.SWSeamlesslyEn | — | — | — | no | n/a (inherited) | 0-1 (0) |
| HR 21 bit 9 | FuncEn.SetToStandby | — | — | — | no | n/a (inherited) | 0-1 (1) |
| HR 21 bit 10 | FuncEn.ForcedDischgEn | — | — | — | no | n/a (inherited) | 0-1 (0) |
| HR 21 bit 11 | FuncEn.ForcedChgEn | — | — | — | no | n/a (inherited) | 0-1 (0) |
| HR 21 bit 12 | FuncEn.ISOEn | — | — | — | no | n/a (inherited) | 0-1 (1) |
| HR 21 bit 13 | FuncEn.GFCIEn | — | — | — | no | n/a (inherited) | 0-1 (1) |
| HR 21 bit 14 | FuncEn.DCIEn | — | — | — | no | n/a (inherited) | 0-1 (1) |
| HR 21 bit 15 | FuncEn.FeedInGridEn | — | — | — | no | n/a (inherited) | 0-1 (1) |

- ⚠️ **No bit was found to control anything on a GridBOSS, standby included.** The word is stored at `0x2000A3F8` and saved.
  - **Bit 9** (standby on an inverter) is copied to a flag that nothing reads, and every boot sets it back to 1.
  - **Bit 0** going from 0 to 1 asks for a **reboot**.
  - **Bit 15** going from 1 to 0 clears another setting (`0x2000A490`).
- **Don't publish these as switches.** A standby or export switch here would look as if it worked.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all bits | **n/a (inherited):** only the defaults, start-up, firmware-update and write code touches the word, in both images ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). The side-effects of bits 0 and 15 were run in emulation; HR 103, which bit 15 clears, is unused too |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 21 bit 0 EPSEn | Modbus PDF p.14 | `FuncEn.EPSEn` | off-grid mode enable |
|  | 18kPV LCD | `Offgrid output` Advanced (p19); home-page UPS icon | checkbox; the UPS icon turns green when set |
|  | 18kPV manual p.50; LCD Menu Map p.19 | `Off-grid output`; `Offgrid Output` | when on, the inverter supplies backup power if the grid is lost |
|  | Lux LXP-LB-US 12K manual PDF page 40 (18kPV) | `Offgrid output` | the same Advanced item |
|  | Monitor Center Overview p.20, p.28; 18kPV manual v2.4.2 p.47 | `Power Backup` | keeps the LOAD output alive through a grid outage; it says this is the web name of the LCD's `Off-Grid Output` |
| HR 21 bit 1 OVFLoadDerateEn | Modbus PDF p.14 | `FuncEn.OVFLoadDerateEn` | over-frequency load reduction enable |
|  | others | — | silent |
| HR 21 bit 2 DRMSEn | Modbus PDF p.14 | `FuncEn.DRMSEn` | DRMS enable |
|  | others | — | silent |
| HR 21 bit 3 LVRTEn | Modbus PDF p.14 | `FuncEn.LVRTEn` | low-voltage ride-through enable |
|  | others | — | silent |
| HR 21 bit 4 AntiIslandEn | Modbus PDF p.14 | `FuncEn.AntiIslandEn` | anti-islanding enable |
|  | others | — | silent |
| HR 21 bit 5 NeutralDetectEn | Modbus PDF p.14 | `FuncEn.NeutralDetectEn` | zero-ground detection enable |
|  | Monitor Center Overview p.19, p.30; 18kPV manual v2.4.2 p.46 | `Neutral Detect Enable`; `Neutral Detect Enable/Disable` | checks that the grid neutral and ground are connected; faults if not |
| HR 21 bit 6 GridOnPowerSSEn | Modbus PDF p.14 | `FuncEn.GridOnPowerSSEn` | soft start of power when grid-connected |
|  | others | — | silent |
| HR 21 bit 7 ACChargeEn | Modbus PDF p.14 | `FuncEn.ACChargeEn` | AC charge enable |
|  | 18kPV LCD | `AC charge` Charge (p21, p29) | checkbox |
|  | 18kPV manual p.47; LCD Menu Map p.17 | `AC Charge` | lets the grid charge the battery |
|  | 6000XP manual p.44 setting 14 | `AC Charge Setting` | AC charging must be enabled first, then its limits and periods |
|  | Monitor Center Overview p.23, p.33 | `AC Charge Enable` | turn on before setting AC charge power, SOC/volt limits and periods |
| HR 21 bit 8 SWSeamlesslyEn | Modbus PDF p.14 | `FuncEn.SWSeamlesslyEn` | seamless switching to off-grid enable |
|  | 18kPV LCD | `Seamless switch` Advanced (p19) | checkbox |
|  | 18kPV manual p.50; LCD Menu Map p.19 | `Seamless switch`; `Seamless Switch` | needed for the load to move to backup power without a gap |
|  | Monitor Center Overview p.20, p.28; 18kPV manual v2.4.2 p.47 | `Seamless EPS Switching` | switch to EPS without a gap on an outage; advises turning it off where grid voltage wobbles |
| HR 21 bit 9 SetToStandby | Modbus PDF p.14 | `FuncEn.SetToStandby` | 0 Standby, 1 Power on |
|  | 12000XP HMI | `Normal/Standby:` Settings › Common p1/2 | `Standby` / `Normal` |
|  | 12000XP manual p.53 (Fig 14.17) | `Normal/Standby` | `Standby` \| `Normal` (default); in Standby PV and battery stop and, with grid present, the bypass relay powers the loads |
|  | 18kPV LCD | `Standby:` Basic (p20, p28, p31) | checkbox, ticked when the bit is 0 |
|  | 18kPV manual p.47; LCD Menu Map p.17 | `Standby` | choose normal or standby; standby stops charging, discharging and feed-in |
|  | Lux LXP-LB-US 12K manual PDF page 39 (18kPV) | `Standby:` | the same Basic item |
|  | Monitor Center Overview p.20, p.28; 12000XP manual §16.1 p.66; 18kPV manual v2.4.2 p.48; 6000XP manual v1.6.3 p.27 | `Normal/Standby`; `Normal / Standby` | Standby stops feed-in, charge and discharge; Normal runs the system automatically |
| HR 21 bit 10 ForcedDischgEn | Modbus PDF p.15 | `FuncEn.ForcedDischgEn` | forced discharge enable |
|  | 18kPV LCD | `Forced discharge` Discharge (p22, p30) | checkbox |
|  | 18kPV manual p.48; LCD Menu Map p.18 | `Forced discharge`; `Forced Discharge` | discharge the battery at a set power in set periods until a stop SOC or voltage |
|  | Monitor Center Overview p.25, p.35 | `Forced Discharge Enable/Disable` | the same, with power and periods set alongside |
| HR 21 bit 11 ForcedChgEn | Modbus PDF p.15 | `FuncEn.ForcedChgEn` | force charge enable |
|  | 18kPV LCD | `Charge first(PV)` Charge (p26, p33) | checkbox |
|  | 18kPV manual p.48; LCD Menu Map p.17 | `Charge first (PV)`; `Charge First PV` | PV charges the battery first |
|  | Monitor Center Overview p.23, p.34 | `PV Charge Priority` | solar charges the battery before loads and export, in up to three periods ("charge first" periods) |
| HR 21 bit 12 ISOEn | Modbus PDF p.15 | `FuncEn.ISOEn` | ISO enabled |
|  | 12000XP HMI | `ISO Enable:` Settings › Common p1/2 | checkbox |
|  | 12000XP manual p.53 (Fig 14.17) | `ISO Enable` | `Disable` (default) \| `Enable`; detects PV insulation below the safety limit |
|  | 6000XP manual p.48 setting 27 | `PV Isolation Protection` | enable/disable, default disable |
|  | Lux SNA-US 12K manual p.32 (12000XP) | Common page | insulation impedance check enable |
|  | 6000XP manual v1.6.3 p.27 (Installer Settings, a Monitor Center chapter) | `ISO Enable` | turns a PV ground-fault interrupter on or off |
| HR 21 bit 13 GFCIEn | Modbus PDF p.15 | `FuncEn.GFCIEn` | GFCI enable |
|  | others | — | silent |
| HR 21 bit 14 DCIEn | Modbus PDF p.15 | `FuncEn.DCIEn` | DCI enable |
|  | others | — | silent |
| HR 21 bit 15 FeedInGridEn | Modbus PDF p.15 | `FuncEn.FeedInGridEn` | 0 disable, 1 enable |
|  | 12000XP HMI | `Export to Grid:` Settings › Application p3/4 | checkbox |
|  | 18kPV LCD | `Export to Grid` Advanced, export section (p56-p61) | checkbox |
|  | 18kPV manual p.51; LCD Menu Map p.19 | `Export to Grid` | allows export; with it off the inverter avoids exporting; a max export power goes with it |
|  | Lux SNA-US 12K manual p.33 (12000XP) | Application (3) page | export-to-grid enable |

| field | our description vs the Monitor Center |
|---|---|
| HR 21 bit 0 EPSEn | agrees (18kPV); its LOAD-output behaviour is not traced |
| HR 21 bit 5 NeutralDetectEn | agrees on the meaning; that the web setting writes this bit is not traced |
| HR 21 bit 7 ACChargeEn | adds: the 12000XP ignores it |
| HR 21 bit 8 SWSeamlesslyEn | agrees (18kPV) |
| HR 21 bit 9 SetToStandby | adds: the coding and the reboot behaviour |
| HR 21 bit 10 ForcedDischgEn | agrees (18kPV) |
| HR 21 bit 11 ForcedChgEn | agrees with the LCD; corrects the Modbus PDF's wording |
| HR 21 bit 12 ISOEn | corrects: the 6000XP v1.6.3 web text calls it a ground-fault interrupter, which is a separate bit (13) in the Modbus PDF |
| HR 21 bit 15 FeedInGridEn | — (no item we can tie to this bit) |

The Monitor Center is silent on: HR 21 bit 1 OVFLoadDerateEn, HR 21 bit 2 DRMSEn, HR 21 bit 3 LVRTEn, HR 21 bit 4 AntiIslandEn, HR 21 bit 6 GridOnPowerSSEn, HR 21 bit 13 GFCIEn, HR 21 bit 14 DCIEn.

### Trace evidence (12000XP)

- **Modbus end:** holding getter case 21 does `ldr.w [0x2000c85c+0x13]` (32-bit word at `0x2000c86f`) and returns its low 16 bits **unmodified**. The same word's high half is **HR 110** (getter case 110 returns `word >> 16`), so HR 21 and HR 110 share one 32-bit RAM field.
- **HMI end (per bit):** each Settings field has a display function (`lsr`/`and` of the word) and an edit callback (`bfi`):
  - bit 9 — display `sub_080088cc` (option table `0x0802acd0`: 0 `Standby`, 1 `Normal`), edit `sub_080088b4`.
  - bit 12 — display `sub_08008894` (checkbox), edit `sub_08008874`.
  - bit 15 — display `sub_080086f8` (checkbox), edit `sub_080086c2`.
  - Every other HMI field on this word reads bits 16-31 (HR 110) — e.g. `PV Grid Off` follows bit 16 = HR 110 bit 0.
- **Render checks:** Common p1 with word = `0x0000FDFF` → `Normal/Standby: Standby`, `ISO Enable` checked, Green Function / Battery ECO unchecked; word = `0x00000200` → `Normal`, ISO unchecked. Common p2 with `0x0000FFFF` → Buzzer / Buzzer On ExCfg unchecked. Application p3 with `0x0000FFFF` → `Export to Grid` checked (default screen: unchecked), `Hybrid Mode` / `Grid CT Connection` unchanged. Application p1 with `0x0000FFFF` (high half 0) → `PV Grid Off` goes unchecked, `RSD Enable` unchanged.
- **Boot sanitiser** `sub_08013808` (runs after the config loader): if bits 10 and 11 are both set, it clears both; if bit 9 is 0, it sets it.
- **Not HR 21 bits:** the 12000XP manual's Green Function, Battery ECO, Buzzer and Hybrid Mode are HR 110 bits 14 / 15 / 7 / 10 in
  the same RAM word ([HR110](HR110-FunctionEn1.md)). No Application p1 toggle reads HR 21 either; `PV Grid Off` is HR 110 bit 0.

### Which bits the 12000XP uses (prompted by the 18kPV)

The 18kPV LCD labels bits 0, 7, 8, 10 and 11 ([18kPV](#18kpv)), so each bit was checked for a
consumer on ceaa-07xx. Method: fresh boot per value, one write of HR 21 = `0x0381` (the default)
with a single bit flipped, all nine DSP config blocks built and diffed, payload `0x15`-`0x33`
**including** the `0x15`/`0x16` offsets that `tools/dsp_push_matrix.py` treats as residue
(`FactoryBackend` from `tests/dsppush_contract.py`, black-box). Then every reader of the word
`0x2000c86f` from `tools/ramxref.py` was read for its bit mask (static).

| bit | DSP push (block 0) | ARM reader besides HMI/getter/defaults | verdict |
|---|---|---|---|
| 1, 4, 6, 10, 11 | `0x2c`: `0x10`, `0x08`, `0x04`, `0x20`, `0x40` | settings sync `sub_08024d34` | **live** |
| 9 | `0x1c` bit 1 | sanitiser; `sub_0801ab40`; sync | **live** |
| 12 | `0x1b` bit 4 | sync | **live** |
| 13 | `0x2b` bit 0 | sync | **live** |
| 15 | `0x1c` bit 0 | `sub_08018d44` (mask `0x04008000`, with HR 110 bit 10); sync | **live** |
| 0, 2, 3, 5, 7, 8, 14 | none | none | **no consumer found**: stored, persisted, served, never read |

- `sub_08024d34` writes back exactly the live set (bits 1, 4, 6, 9-13, 15, and HR 110 bits) one
  `bfi` at a time. It never touches bits 0, 2, 3, 5, 7, 8 or 14.
- **Bit 7 (ACChargeEn) is ignored even when AC charge is set up.** With HR 120 = AC charge by
  time and an HR 68/69 window programmed, flipping bit 7 changes no byte of any block. On the
  12000XP, AC charge is governed by HR 120 bits 1-3 (`AC Chg Based On`, which has its own
  `Disable` value), not by this bit.
- Bits 0, 7 and 8 are set by the factory defaults (`0x0381`, also read back from a real unit in
  `lxp-factory/dongle-packet-dumps/12000xp-init.pcap`), yet nothing acts on them.
- Bits 10/11 reach the DSP (and the sanitiser keeps them exclusive), but [it doesn't act on them](#bits-10-and-11-do-nothing-on-the-xp-dsps), and the windows they
  enable (HR 74-89) are not served on this image. The 12000XP manual's Monitor Center working-mode
  list (p.72, Fig 16.7) offers only AC Charge, AC First and Self Consumption.
- **Wider sweep, to the never-used rule's bar:** each bit flipped from the boot word `0x0200`, each value written on its own fresh
  boot, then DSP config blocks 0-11 built and compared over the full 64-byte frame, residue offsets included. None of the seven
  no-consumer bits moves a byte. Control: HR 21 bit 1 moves block 0 `0x2c` in the same run.
- A downstream map can hide the no-consumer bits on the 12000XP.
- ⚠️ **Parity note (ours, not verified here; [docs/31 Q25](../../31-factory-quirks.md)):** [`src/dsp/dsp_slots.c`](../../../src/dsp/dsp_slots.c)
  gates the AC-charge slot-active mask on bit 7. The factory doesn't read bit 7, so ours may differ
  when bit 7 is clear. This wasn't run against our image (no ARM toolchain in that session).

### Bits 10 and 11 do nothing on the XP DSPs

Both ARMs push bit 10 as `0x20` and bit 11 as `0x40` of block 0 `0x2c`. The DSP stores that word at `0xae05` (12000XP, `CEAA-xx09`)
or `0x9b06` (6000XP, `CCAA-xxxx12`). Every resolved reader was listed from the decompiled images:

- the control code tests only bits 0, 1 and 7 (and 8 on the 6000XP) of the word;
- everything else handles the whole word: the parser's change check, the parallel sync, the telemetry echo and the reset.

So setting bit 11 doesn't turn PV charge priority on. On both models that is [AC First](HR064_089-charge-discharge-schedule.md#what-hr-75-and-hr-201-stop-on-the-xps).
The rating stays low rather than n/a (unused), because the [rule](provenance.md#never-used-fields-owner-decision-2026-12) counts
the sync and echo copies as readers.

### Names and terminology

- **Bit 9 = 1** is "Power on" in the Modbus PDF and `Normal` on the 12000XP HMI and in its manual. The 18kPV's checkbox is
  `Standby:`, ticked at 0; its manual describes the same normal/standby choice.
- **Bit 15** is `FeedInGridEn` in the Modbus PDF and `Export to Grid` on the 12000XP HMI, the 18kPV LCD and in the 18kPV manual
  p.51.
- **18kPV pages:** the page images' tab bars and the matching manual figures put `Offgrid output` and `Seamless switch` on
  *Advanced* (p19), and `Forced discharge` on *Discharge* (p22).

### Conflicts

- **The 12000XP's boot word:** the defaults routine, the boot read and a real-unit capture give `0x0381`, but the blocks 0-11 sweep
  ([above](#which-bits-the-12000xp-uses-prompted-by-the-18kpv)) started from a boot word of `0x0200`.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 21 (FuncEn):** [`test_dsp_config.c`](../../../tests/test_dsp_config.c) sets `HR_FUNC_EN` (ACChargeEn) and confirms it flows into the config push.
- **DSP config-push (T10/T25):** FuncEn is bit-remapped into the config frame **block 0 @0x2c** (→ DSP `0xAD85` low byte): bit1→`0x10`, bit4→`0x08`, bit6→`0x04`, bit10→`0x20`, bit11→`0x40` (factory-decoded). Routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`); the bit remap is locked in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md).
- **Persistence (slot 0 `+0x13`):** [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) round-trips it cross-image. NB after a cold boot the factory reads FuncEn back with bit 9 set: its boot sanitiser `sub_08013808` forces `SetToStandby` (bit 9) to 1. The getter itself returns the stored word unchanged (see Trace evidence). So the test checks `(got & written) == written`. See [`docs/31`](../../31-factory-quirks.md) Q8 (resolved).

## History

- 2026-12: bits 10 and 11 were traced into the 12000XP and 6000XP DSPs: stored, never acted on. Ratings unchanged.
- 2026-12, [user override](provenance.md#user-overrides): bit 15 on the 12000XP (was very high) and 6000XP (low on evidence too) is never published.
- 2026-12, [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): 12000XP bits 0, 2, 3, 5, 7, 8 and 14 went from
  low to n/a (unused).
- 2026-12, same rule: 6000XP bits 0, 2, 3, 8, 13 and 14 went from low to n/a (unused), and bit 7 from high. Bit 7's high had come
  from the manual's setting 14 and the Monitor Center.
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): 6000XP bits 9 and 12 went from
  medium to high.
- An earlier version said that several Application-tab toggles live in FuncEn. That isn't true for HR 21.
- An earlier version put the 18kPV's `Offgrid output` and `Seamless switch` on a "Basic" page and `Forced discharge` on "Advanced".
- The per-bit mapping into the DSP config block was listed as open. The bit table under Evidence answers it.
- 2026-12: the GridBOSS bits went from — to n/a (inherited).
