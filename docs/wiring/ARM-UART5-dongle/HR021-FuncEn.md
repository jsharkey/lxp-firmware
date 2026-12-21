# HR 21 — FuncEn (function-enable bitfield)

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| bit | field | bit | field |
|---|---|---|---|
| 0 | EPSEn (off-grid) | 8 | SWSeamlesslyEn |
| 1 | OVFLoadDerateEn | 9 | SetToStandby (0 standby / 1 power on) |
| 2 | DRMSEn | 10 | ForcedDischgEn |
| 3 | LVRTEn | 11 | ForcedChgEn |
| 4 | AntiIslandEn | 12 | ISOEn |
| 5 | NeutralDetectEn | 13 | GFCIEn |
| 6 | GridOnPowerSSEn | 14 | DCIEn |
| 7 | ACChargeEn | 15 | FeedInGridEn |

## Side-effects of writing

**Core feature-enable word** — persisted to config flash and pushed to the DSP in
the config snapshot over USART3 ([`docs/08`](../../08-arm-dsp-config-protocol.md)).
Several bits gate real-time power behaviour the DSP runs (EPS, anti-island, LVRT,
forced charge/discharge, feed-in). Bit 9 `SetToStandby` drives the operating
mode/standby. **Open:** per-bit mapping into the DSP config block.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 21 bit 0 | FuncEn.EPSEn | Off-grid (EPS) mode enable | bool | — | — | no | n/a (unused: no ARM reader extracts the bit; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only: no HMI field reads the bit)) | yes | very high (LCD Advanced › `Offgrid output` checkbox, also the home-page UPS icon + 18kPV manual p.50 text and Advanced figure `Off-grid output` + Modbus PDF "off-grid mode enabled") | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063bf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | HMI trace | — | — | — |
| HR 21 bit 1 | FuncEn.OVFLoadDerateEn | Over-frequency load derate enable | bool | — | — | no | low (Modbus PDF only) | no | low (Modbus PDF only: stored in bit 1 of `0x200088fc`; no LCD field, 18kPV manual silent) | no | low (Modbus PDF only: served from u32 `0x200063bf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 21 bit 2 | FuncEn.DRMSEn | DRMS enable | bool | — | — | no | n/a (unused: no ARM reader extracts the bit; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only)) | no | low (Modbus PDF only: stored in bit 2 of `0x200088fc`; no LCD field, 18kPV manual silent) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063bf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 21 bit 3 | FuncEn.LVRTEn | Low-voltage ride-through enable | bool | — | — | no | n/a (unused: no ARM reader extracts the bit; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only)) | no | low (Modbus PDF only: stored in bit 3 of `0x200088fc`; no LCD field, 18kPV manual silent) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063bf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 21 bit 4 | FuncEn.AntiIslandEn | Anti-islanding enable | bool | — | — | no | low (Modbus PDF only) | no | low (Modbus PDF only: stored in bit 4 of `0x200088fc`; no LCD field, 18kPV manual silent) | no | low (Modbus PDF only: served from u32 `0x200063bf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 21 bit 5 | FuncEn.NeutralDetectEn | Neutral (zero-ground) detect enable | bool | — | — | no | n/a (unused: no ARM reader extracts the bit; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only)) | no | low (Modbus PDF only: stored in bit 5 of `0x200088fc`; no LCD field, 18kPV manual silent) | no | low (Modbus PDF only: served from u32 `0x200063bf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 21 bit 6 | FuncEn.GridOnPowerSSEn | Grid-connect power soft-start enable | bool | — | — | no | low (Modbus PDF only) | no | low (Modbus PDF only: stored in bit 6 of `0x200088fc`; no LCD field, 18kPV manual silent) | no | low (Modbus PDF only: served from u32 `0x200063bf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 21 bit 7 | FuncEn.ACChargeEn | AC charge enable | bool | — | — | no | n/a (unused: no ARM reader extracts the bit; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only)) | yes | very high (LCD Charge › `AC charge` checkbox + 18kPV manual p.47 text and Charge figure `AC Charge` + Modbus PDF) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was high (Monitor Center Overview p.23, p.33 "AC Charge Enable"; was medium: 6000XP manual p.44 setting 14 `AC Charge Setting` (enable AC charging first); served from u32 `0x200063bf` low half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared)) | HMI trace | — | — | — |
| HR 21 bit 8 | FuncEn.SWSeamlesslyEn | Seamless off-grid switching enable | bool | — | — | no | n/a (unused: no ARM reader extracts the bit; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only)) | yes | very high (LCD Advanced › `Seamless switch` checkbox + 18kPV manual p.50 text and Advanced figure + Modbus PDF) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063bf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | HMI trace | — | — | — |
| HR 21 bit 9 | FuncEn.SetToStandby | Normal/Standby (0 Standby, 1 Normal) | enum | — | — | yes | very high (HMI `Normal/Standby:` + 12000XP manual p.53 + Modbus PDF) | yes | very high (LCD Basic › `Standby:` checkbox, ticked when the bit is 0 + 18kPV manual p.47 text and Basic figure `Standby` + Modbus PDF) | no | high (Monitor Center Overview p.20, p.28 "Normal/Standby"; the 6000XP manual v1.6.3 p.27 entry is itself a Monitor Center chapter; was medium: 6000XP manual v1.6.3 p.27 (Installer Settings › Common, also v1.1.7-v1.6.0; dropped from v1.7.x) `Normal / Standby`: Normal runs the inverter, Standby halts all power input and output; no values given, so 0 Standby / 1 Normal rests on the Modbus PDF; served from u32 `0x200063bf` low half (code default 897 has the bit set = Normal); LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 21 bit 10 | FuncEn.ForcedDischgEn | Forced discharge enable | bool | — | — | no | low (Modbus PDF only) | yes | very high (LCD Discharge › `Forced discharge` checkbox + 18kPV manual p.48 text and Discharge figure + Modbus PDF) | no | low (Modbus PDF only: served from u32 `0x200063bf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be written, but a write that sets it reads back with it clear) | HMI trace | — | — | — |
| HR 21 bit 11 | FuncEn.ForcedChgEn | Forced charge enable | bool | — | — | no | low (Modbus PDF only) | yes | high (LCD Charge › `Charge first(PV)` checkbox + 18kPV manual p.48 text and Charge figure `Charge first (PV)`; the Modbus PDF's "force charge" wording doesn't clearly mean PV-first charging, so no boost) | no | low (Modbus PDF only: served from u32 `0x200063bf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 21 bit 12 | FuncEn.ISOEn | ISO (PV insulation) detection enable | bool | — | — | yes | very high (HMI `ISO Enable:` + 12000XP manual p.53 + Modbus PDF) | no | low (Modbus PDF only: stored in bit 12 of `0x200088fc`; no LCD field, 18kPV manual silent) | no | high (Monitor Center: 6000XP manual v1.6.3 p.27 web setting `ISO Enable` (Installer Settings, a Monitor Center chapter); was medium: 6000XP manual p.48 setting 27 `PV Isolation Protection`, enable/disable, default disable; served from u32 `0x200063bf` low half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared; manual v1.1.7 p.52 printed the default as enable, v1.3 on disable (the code default 0 = disable matches v1.3 on); v1.6.3 p.27 calls the web setting `ISO Enable`, a PV ground-fault interrupter toggle); default disable ([factory restore](provenance.md#6000xp-factory-restore-defaults) trace: `All to Default` writes HR 21 = 0x0381 whole, bit 12 clear, on every grid-type selector; agrees with 6000XP manual v1.7.3 p.48, so EG4 wins over Lux SNA-US 6000 manual p.35 setting 27's enable) | HMI trace | — | — | — |
| HR 21 bit 13 | FuncEn.GFCIEn | GFCI enable | bool | — | — | no | low (Modbus PDF only) | no | low (Modbus PDF only: stored in bit 13 of `0x200088fc`; no LCD field, 18kPV manual silent) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063bf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 21 bit 14 | FuncEn.DCIEn | DCI enable | bool | — | — | no | n/a (unused: no ARM reader extracts the bit; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (Modbus PDF only)) | no | low (Modbus PDF only: stored in bit 14 of `0x200088fc`; no LCD field, 18kPV manual silent) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063bf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 21 bit 15 | FuncEn.FeedInGridEn | Export to grid enable | bool | — | — | yes | very high (name: HMI `Export to Grid:` checkbox, Application p3, render-traced on the served word + Lux SNA-US 12K manual p.33 Application (3) export-to-grid enable + Modbus PDF `FeedInGridEn`); high (values: rendered checked/unchecked = 1/0 + Lux manual enable item, no default given; Modbus PDF 0/1); 12000XP manual silent | yes | very high (LCD Advanced › `Export to Grid` checkbox + 18kPV manual p.51 text and Advanced figure + Modbus PDF `FeedInGridEn`) | no | low (Modbus PDF only: served from u32 `0x200063bf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| HR 21 bit 0 EPSEn | Off-grid (backup) output enable: on the 18kPV it is the LCD's `Offgrid output` and lights the UPS icon. The 12000XP and 6000XP store and serve it, but no 12000XP reader was found (factory default set). | agrees (18kPV); its LOAD-output behaviour is not traced |
| HR 21 bit 1 OVFLoadDerateEn | Over-frequency derate enable, per the Modbus PDF. Live on the 12000XP (pushed to the DSP); stored on the 18kPV; no panel field. Effect not traced. | — (silent) |
| HR 21 bit 2 DRMSEn | DRMS (demand response) enable, per the Modbus PDF. Stored on every model; no 12000XP reader; no panel field. | — (silent) |
| HR 21 bit 3 LVRTEn | Low-voltage ride-through enable, per the Modbus PDF. Stored on every model; no 12000XP reader; no panel field. | — (silent) |
| HR 21 bit 4 AntiIslandEn | Anti-islanding enable, per the Modbus PDF. Live on the 12000XP (pushed to the DSP); no panel field. Effect not traced. | — (silent) |
| HR 21 bit 5 NeutralDetectEn | Neutral / ground connection check enable, per the Modbus PDF. Stored on every model; no 12000XP reader; no panel field. | agrees on the meaning; that the web setting writes this bit is not traced |
| HR 21 bit 6 GridOnPowerSSEn | Grid-connect power soft-start enable, per the Modbus PDF. Live on the 12000XP (pushed to the DSP); no panel field. | — (silent) |
| HR 21 bit 7 ACChargeEn | Lets the grid charge the battery: the 18kPV LCD's `AC charge`. The 12000XP ignores it (its AC charge follows HR 120 bits 1-3), though its defaults set it. | adds: the 12000XP ignores it |
| HR 21 bit 8 SWSeamlesslyEn | Seamless switch to backup output on an outage: the 18kPV LCD's `Seamless switch`. No 12000XP reader (factory default set). | agrees (18kPV) |
| HR 21 bit 9 SetToStandby | Run state: 0 Standby, 1 Normal (the Modbus PDF's "power on"). On the 18kPV the `Standby:` box is ticked when the bit is 0. The 12000XP boot check forces it back to 1, so Standby doesn't survive a reboot there. | adds: the coding and the reboot behaviour |
| HR 21 bit 10 ForcedDischgEn | Forced discharge enable: the 18kPV LCD's `Forced discharge`. Live on the 12000XP, though the windows bits 10/11 enable (HR 74-89) aren't served there; a 6000XP write that sets it reads back clear. The 12000XP boot check clears bits 10 and 11 if both are set. | agrees (18kPV) |
| HR 21 bit 11 ForcedChgEn | PV-first ("charge first") charging enable, the 18kPV LCD's `Charge first(PV)`, despite the Modbus PDF's "force charge" name. Live on the 12000XP; see bit 10 for the both-set rule. | agrees with the LCD; corrects the Modbus PDF's wording |
| HR 21 bit 12 ISOEn | PV insulation-resistance check enable (12000XP `ISO Enable`, 6000XP `PV Isolation Protection`); default off. Live on the 12000XP (pushed to the DSP). | corrects: the 6000XP v1.6.3 web text calls it a ground-fault interrupter, which is a separate bit (13) in the Modbus PDF |
| HR 21 bit 13 GFCIEn | GFCI (ground-fault current) enable, per the Modbus PDF. Live on the 12000XP (pushed to the DSP); no panel field. | — (silent) |
| HR 21 bit 14 DCIEn | DC-injection check enable, per the Modbus PDF. Stored on every model; no 12000XP reader; no panel field. | — (silent) |
| HR 21 bit 15 FeedInGridEn | Export-to-grid enable, the `Export to Grid` checkbox on the 12000XP HMI and 18kPV LCD: 1 allows export. On the 12000XP it is cleared by the regional defaults. | — (no item we can tie to this bit) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| SetToStandby (bit 9) | name | `FuncEn.SetToStandby` (Modbus PDF p.14) | `Normal/Standby:` Settings › Common p1/2 row 1 | `Normal/Standby` (p.53, Fig 14.17; Monitor Center p.66) | very high |
|  | values | 0 Standby, 1 Power on (Modbus PDF p.14) | rendered: bit 9 = 0 → `Standby`, 1 → `Normal` (option table `0x0802acd0`) | `Standby` \| `Normal` (p.53) | very high |
|  | default | — | firmware default 1; **boot sanitiser forces 0 → 1** | `Normal` underlined (p.53) | very high |
| ISOEn (bit 12) | name | `FuncEn.ISOEn` (Modbus PDF p.15) | `ISO Enable:` checkbox, Common p1/2 last row | `ISO Enable` — PV insulation detection (p.53, Fig 14.17) | very high |
|  | values / default | 0/1 (Modbus PDF p.15) | rendered: bit 12 = 1 → checked, 0 → unchecked; firmware default 0 | `Disable` underlined (p.53) | very high |
| FeedInGridEn (bit 15) | name | `FuncEn.FeedInGridEn`, 0 disable / 1 enable (Modbus PDF p.15) | `Export to Grid:` checkbox, Settings › Application p3/4 (Hybrid Setting) | not described (the 12000XP manual's Application tab predates the 4th page; searched export, feed-in, zero, Hybrid) | medium (HMI + Modbus PDF) |
|  | values / default | 0/1 | rendered: bit 15 = 1 → checked (default screen unchecked); firmware default 0, also cleared by the regional-defaults routine `sub_08012f06` | — | medium (HMI + Modbus PDF) |
| bits 0-8, 10, 11, 13, 14 | name / values | per the Modbus PDF table (Modbus PDF p.14-15) | **no Settings item reads these bits**: with HR 21 = `0xFFFF` the Common p1/p2 and Application p1/p3 checkboxes other than ISO / Export to Grid stay unchanged | Common-tab items Green Function, Battery ECO, Buzzer, and Application-p1 toggles are **not** HR 21 bits: Green Function / Battery ECO / Buzzer / Hybrid Mode are HR 110 bits 14 / 15 / 7 / 10 in the same RAM word ([HR110](HR110-FunctionEn1.md)) | low |
|  | defaults | — | factory defaults (`sub_0801319a`): bits 0, 7, 8, 9 set → HR 21 = `0x0381` (matches boot read 897) | — | medium (firmware only) |

### Trace evidence

- **Modbus end:** holding getter case 21 does `ldr.w [0x2000c85c+0x13]` (32-bit word at `0x2000c86f`) and returns its low 16 bits **unmodified**. The same word's high half is **HR 110** (getter case 110 returns `word >> 16`), so HR 21 and HR 110 share one 32-bit RAM field.
- **HMI end (per bit):** each Settings field has a display function (`lsr`/`and` of the word) and an edit callback (`bfi`):
  - bit 9 — display `sub_080088cc` (option table `0x0802acd0`: 0 `Standby`, 1 `Normal`), edit `sub_080088b4`.
  - bit 12 — display `sub_08008894` (checkbox), edit `sub_08008874`.
  - bit 15 — display `sub_080086f8` (checkbox), edit `sub_080086c2`.
  - Every other HMI field on this word reads bits 16-31 (HR 110) — e.g. `PV Grid Off` follows bit 16 = HR 110 bit 0.
- **Render checks:** Common p1 with word = `0x0000FDFF` → `Normal/Standby: Standby`, `ISO Enable` checked, Green Function / Battery ECO unchecked; word = `0x00000200` → `Normal`, ISO unchecked. Common p2 with `0x0000FFFF` → Buzzer / Buzzer On ExCfg unchecked. Application p3 with `0x0000FFFF` → `Export to Grid` checked (default screen: unchecked), `Hybrid Mode` / `Grid CT Connection` unchanged. Application p1 with `0x0000FFFF` (high half 0) → `PV Grid Off` goes unchecked, `RSD Enable` unchanged.
- **Boot sanitiser** `sub_08013808` (runs after the config loader): if bits 10 and 11 are both set, it clears both; if bit 9 is 0, it sets it.

### Which bits the 12000XP uses (2026-12, prompted by the 18kPV)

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
- Bits 10/11 are live (pushed, and the sanitiser keeps them exclusive), but the windows they
  enable (HR 74-89) are not served on this image. The 12000XP manual's Monitor Center working-mode
  list (p.72, Fig 16.7) offers only AC Charge, AC First and Self Consumption.
- Ratings are unchanged: a consumer shows that a bit is live, not what it means. A downstream map
  can hide the no-consumer bits on the 12000XP.
- ⚠️ **Parity note (ours, not verified here; [docs/31 Q25](../../31-factory-quirks.md)):** [`src/dsp/dsp_slots.c`](../../../src/dsp/dsp_slots.c)
  gates the AC-charge slot-active mask on bit 7. The factory doesn't read bit 7, so ours may differ
  when bit 7 is clear. This wasn't run against our image (no ARM toolchain in that session).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 21 22`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 21 is the u16 at `0x200088fc` (cold boot `0x0200`: only bit 9 set). Writes accept any word. No VP carries the whole word, but the settings filler `sub_08035600` copies single bits into LCD variables. I flipped each bit and diffed every VP:

| bit | VP (hop 2) | LCD (hop 3) |
|---|---|---|
| 0 EPSEn | `5110` bit 0; `5111` | Advanced (p19) `Offgrid output` checkbox; home page (p8) UPS icon: 0 → grey (icon 101), 1 → green (icon 100) |
| 7 ACChargeEn | `511D` | Charge (p21, p29) `AC charge` checkbox |
| 8 SWSeamlesslyEn | `5110` bit 6 | Advanced (p19) `Seamless switch` checkbox |
| 9 SetToStandby | `5116`, inverted (bit 0 → 1) | Basic (p20, p28, p31) `Standby:` checkbox |
| 10 ForcedDischgEn | `5134` | Discharge (p22, p30) `Forced discharge` checkbox |
| 11 ForcedChgEn | `5125` | Charge (p26, p33) `Charge first(PV)` checkbox |
| 15 FeedInGridEn | `510D` bit 0 | Advanced, export section (p56-p61) `Export to Grid` checkbox |

- **Bits 1-6 and 12-14 reach no VP.** They're stored, but no LCD field shows them.
- **VP `5110` is a packed checkbox word:** its other bits come from other registers, e.g. `CT direction reversed` and `Charge last` on p19.
- **Terminology:** the Modbus PDF's ForcedChgEn is the LCD's `Charge first(PV)`, which matches the HR 76-89 windows the LCD also labels "Charge first" ([`HR064_089`](HR064_089-charge-discharge-schedule.md#18kpv)).

### Never used on the 6000XP (2026-12)

Bits 0, 2, 3, 7, 8, 13 and 14 now rate **n/a (unused)** on the 6000XP too. On that image the word `0x200063bf` is read only for bits 1, 4, 5, 6, 9-12 and 15 (low half), and none of the seven moves a DSP byte. Two differences from the 12000XP: **bit 5 is live** (`sub_0802725c` packs it into a peer frame), and **bit 13 is not pushed**. Bit 7's old high came from the 6000XP manual's setting 14 and the Monitor Center. The LCD neither reads nor edits bit 7, so that setting edits some other field. Rule: [never used](provenance.md#never-used-fields-owner-decision-2026-12). Method and evidence: [provenance.md, 6000XP pass](provenance.md#never-used-fields-owner-decision-2026-12).

### Terminology / discrepancies

- **Resolves [docs/31 Q8](../../31-factory-quirks.md)** (HR 21 reads back with `0x200` OR-ed in): the getter does not OR anything. Bit 9 is `SetToStandby` = the panel's `Normal/Standby`, and the boot sanitiser forces it back to 1 (Normal), so a value read after a cold boot (as in the cross-image persistence test) always has bit 9 set. Practical consequence: **Standby set over Modbus or on the panel does not survive a reboot.**
- Modbus PDF "Power on" vs 12000XP HMI/manual `Normal` for bit 9 = 1 — same state. On the 18kPV the LCD checkbox is `Standby:` (ticked = bit 0), and the 18kPV manual describes the same normal/standby choice.
- Page names on the 18kPV: earlier versions of this file put `Offgrid output` / `Seamless switch` on a "Basic" page and `Forced discharge` on "Advanced". The page images' tab bars, and the matching 18kPV manual figures, put them on *Advanced* (p19) and *Discharge* (p22).
- Modbus PDF `FeedInGridEn` vs HMI/LCD `Export to Grid` (both models; 18kPV manual p.51 `Export to Grid`).
- ForcedChgEn and ForcedDischgEn cannot both stay set: the boot sanitiser clears both.
- The earlier note in this file, that several Application-tab toggles live in FuncEn, is **not true for HR 21**: no Application p1 toggle reads HR 21. `PV Grid Off` is HR 110 bit 0, in the same RAM word.

### Monitor Center (2026-12)

Raised from medium to high under the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision, 2026-12): a concept a Monitor Center document defines, expands on or mentions raises a medium field to high. The per-source tables above predate it.

- **HR 21 bit 7** `FuncEn.ACChargeEn`, 6000XP: Monitor Center Overview p.23, p.33 "AC Charge Enable".
- **HR 21 bit 9** `FuncEn.SetToStandby`, 6000XP: Monitor Center Overview p.20, p.28 "Normal/Standby"; the 6000XP manual v1.6.3 p.27 entry is itself a Monitor Center chapter.
- **HR 21 bit 12** `FuncEn.ISOEn`, 6000XP: 6000XP manual v1.6.3 p.27 web setting `ISO Enable` (Installer Settings, a Monitor Center chapter).

### Never used on the 12000XP (2026-12)

Bits 0, 2, 3, 5, 7, 8 and 14 now rate **n/a (unused)** on the 12000XP under the [never used](provenance.md#never-used-fields-owner-decision-2026-12) rule.
- The static half is the bit-mask check above: no reader extracts these bits, and the settings sync never touches them.
- The DSP half was re-run to the rule's bar: each bit flipped from the boot word `0x0200` moves no byte. Sweep: each value written on its own fresh boot of ceaa-07xx, then DSP config blocks 0-11 built and compared over the full 64-byte frame, residue offsets included; control HR 21 bit 1 moves block 0 `0x2c` in the same run.
- The old ratings stay in the cells. The 18kPV and 6000XP columns are unchanged.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 21 (FuncEn):** [`test_dsp_config.c`](../../../tests/test_dsp_config.c) sets `HR_FUNC_EN` (ACChargeEn) and confirms it flows into the config push.
- **DSP config-push (T10/T25):** FuncEn is bit-remapped into the config frame **block 0 @0x2c** (→ DSP `0xAD85` low byte): bit1→`0x10`, bit4→`0x08`, bit6→`0x04`, bit10→`0x20`, bit11→`0x40` (factory-decoded). Routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`); the bit remap is locked in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md).
- **Persistence (slot 0 `+0x13`):** [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) round-trips it cross-image. NB after a cold boot the factory reads FuncEn back with bit 9 set: its boot sanitiser `sub_08013808` forces `SetToStandby` (bit 9) to 1. The getter itself returns the stored word unchanged (see Trace evidence). So the test checks `(got & written) == written`. See [`docs/31`](../../31-factory-quirks.md) Q8 (resolved).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 21 bit 0 | FuncEn.EPSEn | u32 `0x200063bf` low half | `897` | silent |
| HR 21 bit 1 | FuncEn.OVFLoadDerateEn | u32 `0x200063bf` low half | `897` | silent |
| HR 21 bit 2 | FuncEn.DRMSEn | u32 `0x200063bf` low half | `897` | silent |
| HR 21 bit 3 | FuncEn.LVRTEn | u32 `0x200063bf` low half | `897` | silent |
| HR 21 bit 4 | FuncEn.AntiIslandEn | u32 `0x200063bf` low half | `897` | silent |
| HR 21 bit 5 | FuncEn.NeutralDetectEn | u32 `0x200063bf` low half | `897` | silent |
| HR 21 bit 6 | FuncEn.GridOnPowerSSEn | u32 `0x200063bf` low half | `897` | silent |
| HR 21 bit 7 | FuncEn.ACChargeEn | u32 `0x200063bf` low half | `897` | p.44 setting 14 `AC Charge Setting` (enable AC charging first) |
| HR 21 bit 8 | FuncEn.SWSeamlesslyEn | u32 `0x200063bf` low half | `897` | silent |
| HR 21 bit 9 | FuncEn.SetToStandby | u32 `0x200063bf` low half | `897` | v1.6.3 p.27 `Normal / Standby` (web setting; v1.7.3 silent) |
| HR 21 bit 10 | FuncEn.ForcedDischgEn | u32 `0x200063bf` low half | `897` | silent |
| HR 21 bit 11 | FuncEn.ForcedChgEn | u32 `0x200063bf` low half | `897` | silent |
| HR 21 bit 12 | FuncEn.ISOEn | u32 `0x200063bf` low half | `897` | p.48 setting 27 `PV Isolation Protection`, enable/disable, default disable |
| HR 21 bit 13 | FuncEn.GFCIEn | u32 `0x200063bf` low half | `897` | silent |
| HR 21 bit 14 | FuncEn.DCIEn | u32 `0x200063bf` low half | `897` | silent |
| HR 21 bit 15 | FuncEn.FeedInGridEn | u32 `0x200063bf` low half | `897` | silent |
