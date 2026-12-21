# HR 110 — FunctionEn1 (bitfield)

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| bit | field | note |
|---|---|---|
| 0 | ubPVGridOffEn | 0 disable / 1 enable |
| 1 | ubFastZeroExport | |
| 2 | ubMicroGridEn | |
| 3 | ubBatShared | |
| 4 | ubChgLastEn | |
| 5-6 | CTSampleRatio | 0: 1/1000, 1: 1/3000 (12000XP HMI also 2: 2000:1) |
| 7 | — (12000XP HMI `Buzzer Enable`) | not in the Modbus PDF |
| 10 | — (12000XP HMI `Hybrid Mode`) | not in the Modbus PDF |
| 12-13 | PVCTSampleRatio | 0: 1/1000, 1: 1/3000 |
| 14 | — (12000XP HMI `Green Function Enable`) | not in the Modbus PDF |
| 15 | — (12000XP HMI `Battery ECO Enable`) | not in the Modbus PDF |

## Side-effects of writing

**Secondary feature-enable word** incl. CT (current-transformer) sample ratios —
persisted to config flash and pushed to the DSP in the config snapshot over USART3
([`docs/08`](../../08-arm-dsp-config-protocol.md)). The CT ratios affect how metering
currents are scaled. (A further `uFunctionEn2` word is HR 179, index-only.)

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 110 bit 0 | FunctionEn1.ubPVGridOffEn | PV grid-off (battery-less off-grid) enable | bool | — | — | yes | very high (HMI `PV Grid Off` + 12000XP manual p.54 + Modbus PDF) | yes | very high (LCD `No Battery` checkbox + 18kPV manual p.50 + Modbus PDF `ubPVGridOffEn`) | no | high (Monitor Center Overview p.20, p.28 "No Batteries" (off-grid on solar alone); 6000XP manual v1.6.3 p.28 web setting `PV Grid Off`; was medium: 6000XP manual p.45 setting 19 `PV Off-Grid` enable/disable, default disable (emulated code default has the bit set); served from u32 `0x200063bf` high half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared; manual v1.1.7 p.49 printed this setting's default as enable, which the code default matches; v1.3 changed it to disable; v1.6.3 p.28 `PV Grid Off` describes it as battery-less off-grid); default enable ([factory restore](provenance.md#6000xp-factory-restore-defaults) trace: `All to Default` writes HR 110 = 0x0081 whole, bit 0 set, on every grid-type selector; agrees with Lux SNA-US 6000 manual p.32 setting 19 and EG4 v1.1.7, so Lux wins over 6000XP manual v1.7.3 p.45's disable, see [Q32](../../31-factory-quirks.md)) | HMI trace | — | — | — |
| HR 110 bit 1 | FunctionEn1.ubFastZeroExport | Fast zero-export enable | bool | — | — | no | low | yes | very high (LCD `Zero Export` checkbox + 18kPV manual p.51, p.62 + Modbus PDF `ubFastZeroExport`) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063bf` high half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | HMI trace | — | — | — |
| HR 110 bit 2 | FunctionEn1.ubMicroGridEn | Micro-grid enable | bool | — | — | no | low | yes | very high (LCD `Micro-grid` checkbox + 18kPV manual p.50 + Modbus PDF) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063bf` high half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | HMI trace | — | — | — |
| HR 110 bit 3 | FunctionEn1.ubBatShared | Battery shared (parallel) enable | bool | — | — | yes | very high (HMI `Battery Shared` + 12000XP manual p.55 + Modbus PDF) | yes | very high (LCD `Share battery` checkbox + 18kPV manual p.51 + Modbus PDF `ubBatShared`) | no | high (Monitor Center Overview p.21 "Share Battery"; was medium: 6000XP manual p.46 setting 21 `Battery Share`, default disable; p.27 commissioning; served from u32 `0x200063bf` high half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 110 bit 4 | FunctionEn1.ubChgLastEn | Charge-last enable | bool | — | — | no | low | yes | very high (LCD `Charge last` checkbox + 18kPV manual p.50 + Modbus PDF) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063bf` high half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | HMI trace | — | — | — |
| HR 110 bits 5-6 | FunctionEn1.CTSampleRatio | CT sample ratio (0 = 1/1000, 1 = 1/3000) | enum | — | — | yes | high (name/values: HMI `CT Sample Ratio:` rendered 0 `1000:1`, 1 `3000:1`, 2 `2000:1`, 3 `-`; shown only while `Grid CT Connection` (HR 226 b2) is on + Lux SNA-US 12K manual p.33 Application (3) CT ratio 1000:1 (default), 2000:1 or 3000:1; codes from the HMI; Modbus PDF 0/1 agrees but omits 2, so no boost; 12000XP manual silent) | yes | very high (LCD `CT ratio` 0 `1/1000`, 1 `1/3000`, 2 `1:2000` + 18kPV manual p.26, three ratios + Modbus PDF 0/1; value 2 high, the Modbus PDF omits it) | no | low (Modbus PDF only: served from u32 `0x200063bf` high half; 6000XP manual silent; writes (`tools/write6k.py`): this field accepts 0-2 (3 is refused)) | HMI trace | — | — | — |
| HR 110 bit 7 | FunctionEn1 bit 7 (unnamed in the Modbus PDF) | Buzzer enable | bool | — | — | yes | high (HMI `Buzzer Enable:` checkbox, Common p2, rendered both ways + 12000XP manual p.53 Fig 14.18 `Buzzer Enable` Enable/Disable, default Enable; Modbus PDF silent on the bit) | no | low (stored; no LCD field) | yes | high (LCD trace: on the home screen icon 26.08 is lit exactly while this bit is set (seeding byte `0x200063c1` bit 7; code `0x0800f95e`), and setting 05's views light the same icon (flashing while selected) and no other setting's do (code `0x0800f926`: screen modes 0x32/0x33); 6000XP manual p.41 setting 5 `Buzzer Enable`, default enable (= the short-boot code default, bit set; the full emulated boot holds it clear); served from u32 `0x200063bf` high half; `tools/seg6k.py icons`; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 110 bit 10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | Hybrid mode enable | bool | — | — | no | medium (HMI `Hybrid Mode:` checkbox, Application p3, rendered both ways; 12000XP manual names "hybrid mode" only in the status table (p.76), not as a setting; Modbus PDF silent) | no | low (stored; no LCD field) | no | low (Modbus PDF only: served from u32 `0x200063bf` high half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 110 bits 12-13 | FunctionEn1.PVCTSampleRatio | PV CT sample ratio (0 = 1/1000, 1 = 1/3000) | enum | — | — | no | low | no | low (stored; no LCD field; 18kPV manual silent) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063bf` high half; 6000XP manual silent; writes (`tools/write6k.py`): this field accepts 0..3 with the rest of the word at its boot value)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 110 bit 14 | FunctionEn1 bit 14 (unnamed in the Modbus PDF) | Green function (EPS idle power saving) enable | bool | — | — | yes | high (HMI `Green Function Enable:` checkbox, Common p1, rendered both ways + 12000XP manual p.53 Fig 14.17 `Green Function Enable` Disable/Enable, default Disable; Modbus PDF silent on the bit) | no | low (stored; no LCD field) | no | high (Monitor Center: 6000XP manual v1.6.3 p.27 web setting `Green Function Enable` (a Monitor Center chapter); was medium: 6000XP manual p.45 setting 20 `Power Save Function`: Green Function, default disabled; served from u32 `0x200063bf` high half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 110 bit 15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | Battery ECO enable | bool | — | — | yes | high (HMI `Battery ECO Enable:` checkbox, Common p1, rendered both ways + 12000XP manual p.53 Fig 14.17 and p.66 `Battery ECO Enable` Disable/Enable; Modbus PDF silent on the bit) | no | low (stored; no LCD field) | no | high (Monitor Center: 6000XP manual v1.6.3 p.27 web setting `Battery ECO Enable` (a Monitor Center chapter); was medium: 6000XP manual p.45 setting 20 `Power Save Function`: ECO Mode, default disabled; served from u32 `0x200063bf` high half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| HR 110 bit 0 ubPVGridOffEn | Battery-less off-grid enable: lets the unit supply its output from PV alone with no battery. Served and writable on all three models; cold-boot/factory-restore default is set (enabled). | agrees |
| HR 110 bit 1 ubFastZeroExport | Fast zero-export enable: tightens export control (18kPV LCD `Zero Export`). On the 18kPV only; the 12000XP and 6000XP store the bit but no screen shows it. The 5 s vs fast adjustment timing is not traced. | adds: which models show it |
| HR 110 bit 2 ubMicroGridEn | Micro-grid enable, for a generator wired to the grid terminal. Shown on the 18kPV only; stored on the others. The "charge from it and never export" behaviour is not traced. | agrees on meaning; behaviour not traced |
| HR 110 bit 3 ubBatShared | Battery-shared enable for a parallel system on one battery bank. On the 12000XP, writing HR 112 = 1 or 3 sets it and HR 112 = 0 clears it, and with HR 112 ≠ 0 it widens the HR 101/102 limits to system totals. The master-broadcast behaviour is not traced. | adds: the HR 112 side-effect and the HR 101/102 link |
| HR 110 bit 4 ubChgLastEn | Charge-last enable: battery charging gets the lowest priority for solar. Shown on the 18kPV only; stored on the others. Priority behaviour not traced. | agrees |
| HR 110 bits 5-6 CTSampleRatio | Grid CT winding ratio, 2-bit enum: 0 = 1000:1, 1 = 3000:1, 2 = 2000:1 (3 has no option). The 12000XP shows it only while `Grid CT Connection` (HR 226 b2) is on; the 6000XP accepts 0-2. | narrows: the Overview's `Measurement` also covers the meter type, which is not this field; adds: the numeric codes and value 2 |
| HR 110 bit 7 | Buzzer (alarm) enable, not named by the Modbus PDF. 12000XP and 6000XP show it; the 18kPV stores it only. | agrees (manual chapters; Overview silent) |
| HR 110 bit 10 | Hybrid-mode enable, not named by the Modbus PDF; 12000XP HMI only. Static code needs it set together with HR 21 bit 15 for export (not driven). | — (silent) |
| HR 110 bits 12-13 PVCTSampleRatio | PV-side CT ratio per the Modbus PDF (0 = 1000:1, 1 = 3000:1). No model shows it; the 6000XP accepts 0-3. | — (silent) |
| HR 110 bit 14 | Green function (idle power saving) enable, not named by the Modbus PDF. 12000XP HMI and 6000XP manual. The 60 W / 10 min cut-off is not traced. | agrees (6000XP chapter); its threshold not traced |
| HR 110 bit 15 | Battery ECO enable: bypass once the battery reaches On-Grid EOD with AC charging off. Not named by the Modbus PDF. 12000XP HMI and 6000XP manual. The bypass behaviour is not traced. | agrees (manual chapters) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ubPVGridOffEn (bit 0) | name | `FunctionEn1.ubPVGridOffEn` (Modbus PDF p.20) | `PV Grid Off:` checkbox, Settings › Application p1/4, row 4 | `PV Grid Off` Disable/Enable (12000XP manual p.54, Fig 14.19); §16.2 (12000XP manual p.67) | very high |
|  | values | 0 disable / 1 enable | unchecked / checked (rendered both) | Disable / Enable | very high |
| ubBatShared (bit 3) | name | `FunctionEn1.ubBatShared` (Modbus PDF p.20) | `Battery Shared:` checkbox, Settings › Application p4/4, row 3 | `Battery Shared` Disabled/Enabled (12000XP manual p.55, Fig 14.21; also p.40, p.67) | very high |
|  | values | 0 disable / 1 enable | unchecked / checked (rendered both) | Disabled / Enabled (default Disabled) | very high |
| bits 1, 2, 4, 12-13 | all | as in the table at top (Modbus PDF p.20) | not on any 12000XP screen | not mentioned (searched 12000XP manual: zero export, micro-grid, charge last, CT ratio) | low |
| CTSampleRatio (bits 5-6) | name | `FunctionEn1.CTSampleRatio` (Modbus PDF p.20) | `CT Sample Ratio:` Settings › Application p3/4 (Hybrid Setting), row 5; drawn only while `Grid CT Connection` (HR 226 b2) is checked | not described (searched CT ratio, CT sample, 3000) | medium (HMI + Modbus PDF) |
|  | values | 0 1/1000, 1 1/3000 | rendered: 0 `1000:1`, 1 `3000:1`, 2 `2000:1`, 3 `-` (no option) | — | 0/1 medium (HMI + Modbus PDF); 2 medium (HMI only) |
| bit 7 | name / values | not listed | `Buzzer Enable:` checkbox, Settings › Common p2/2, row 2: bit 1 → checked, 0 → unchecked | `Buzzer Enable` Enable \| Disable, alarm incl. key beeps (p.53, Fig 14.18; also p.37 first power-up, p.66 Monitor Center) | high |
| bit 10 | name / values | not listed | `Hybrid Mode:` checkbox, Settings › Application p3/4 (Hybrid Setting), row 1 | the status table (p.76) describes behaviour "in hybrid mode", but no setting by that name | medium (HMI only) |
| bit 14 | name / values | not listed | `Green Function Enable:` checkbox, Settings › Common p1/2 | `Green Function Enable` Disable \| Enable, EPS idle power saving (p.53, Fig 14.17) | high |
| bit 15 | name / values | not listed | `Battery ECO Enable:` checkbox, Settings › Common p1/2 | `Battery ECO Enable` Disable \| Enable, bypass once On-Grid EOD is reached with AC charge off (p.53, Fig 14.17; p.66 Monitor Center) | high |

### Trace evidence

- **Storage:** HR 110 is the **upper half** of the 32-bit config word at `0x2000c86f` (`0x2000c85c+0x13`); the lower half is HR 21 FuncEn. So HR 110 bit *n* = word bit *n*+16 (raw u16 at `0x2000c871`, which is why `ramxref.py 0x2000c871` finds nothing — every access is a word access at `+0x13`).
- **Modbus end:** HR getter `sub_0801d48c` case 110 returns `word(+0x13) >> 16` raw.
- **HMI end:** `PV Grid Off` drawer `sub_08008790` / editor `sub_0800876a` read/`bfi` word bit 16; `Battery Shared` drawer `sub_0800ac14` / editor `sub_0800ab88` word bit 19.
- **Render check:** toggling word bit 16 flips the p1 `PV Grid Off` checkbox; setting word bit 19 checks p4 `Battery Shared`.
- **More HMI fields on this word (2026-12, found by joining every HR getter's RAM against the HMI-band readers from `tools/ramxref.py`):** the Settings field table `0x200008d0` (label `+8`, value drawer `+0xc`; dumped after boot) names the drawer for each:

  | entry | label | drawer / editor | word bit | HR 110 bit |
  |---|---|---|---|---|
  | 10 | `Green Function Enable:` | `sub_08008814` / `sub_080087f2` | 30 | 14 |
  | 11 | `Battery ECO Enable:` | `sub_080087d4` / `sub_080087b2` | 31 | 15 |
  | 12 | `Buzzer Enable:` | `sub_08008580` / `sub_0800855c` | 23 | 7 |
  | 29 | `Hybrid Mode:` | `sub_080086a0` / `sub_0800867c` | 26 | 10 |
  | 33 | `CT Sample Ratio:` | `sub_080080e0` / `sub_080080b4` (2-bit, option list via `sub_0800acc2`) | 21-22 | 5-6 |

  A Settings crawl with a code hook ran each drawer on the matching page. Render checks (seeded word `0x2000c86f`, keys from [provenance.md](provenance.md#factory-hmi-screen-map-07-image-and-key-paths)): bits 30+31 set → Common p1 `Green Function Enable` and `Battery ECO Enable` checked, clear → unchecked; bit 23 set → Common p2 `Buzzer Enable` checked; bit 26 set → Application p3 `Hybrid Mode` checked. With `0x2000c87f` bit 18 (HR 226 b2 `Grid CT Connection`) set, Application p3 grows two rows, `CT Sample Ratio:` and `CT Direction Reversed:` (HR 179 b0, see [HR176_180](HR176_180-power-caps-fans-FunctionEn2.md)); bits 21-22 = 0/1/2/3 render `1000:1` / `3000:1` / `2000:1` / `-`.
- **Export needs Hybrid Mode:** `sub_08018d44` tests the word against mask `0x04008000`, i.e. HR 21 bit 15 (`Export to Grid`) **and** HR 110 bit 10 (`Hybrid Mode`) both set (static read, behaviour not driven).
- **Side-effect from HR 112:** writing SetSystemType 1 or 3 sets bit 3, writing 0 clears it ([HR112](HR112-SetSystemType.md)). A region/grid-code default routine (`sub_08012f06`) also sets/clears bit 0.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 110 111 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 110 is the u16 at `0x2000899e` (factory default `0x0400`). Writes accept any word. I flipped each bit and diffed every VP:

| bit | VP (hop 2) | LCD (hop 3) |
|---|---|---|
| 0 | `5110` bit 1 | Basic (p19) `No Battery` checkbox |
| 1 | `510D` bit 2 | export page (p56-p61) `Zero Export` checkbox |
| 2 | `5110` bit 2 | Basic (p19) `Micro-grid` checkbox |
| 3 | `5110` bit 11 | parallel page (p56) `Share battery` checkbox |
| 4 | `5110` bit 5 | Basic (p19) `Charge last` checkbox |
| 5-6 | `5107` (value 0-2) | Basic (p19, p46, p54) `CT ratio` drop-down: 0 `1/1000`, 1 `1/3000`, 2 `1:2000` |

- **Bits 7-15 reach no VP.** That includes the Modbus PDF's PV CT ratio at bits 12-13; the 18kPV manual has no PV CT setting either.
- **The LCD's CT ratio list has a third option, 1:2000 (value 2).** The Modbus PDF lists only 0 and 1. The 18kPV manual (p.26, CT Clamp Ratio) says the inverter supports three CT ratios, 1000:1, 2000:1 and 3000:1, with 3000:1 supplied, and its Advanced-page figure (18kPV manual p.50 figure) shows the `CT ratio` drop-down. So the LCD and 18kPV manual agree on all three values.
- **18kPV manual coverage of the checkboxes:** `No Battery`, `Micro-grid`, `Charge last` (p.50, Advanced Settings), `Export to Grid` / `Zero Export` (p.51, p.62) and `Share battery` (p.51, and parallel set-up step 7 on p.31). Each description matches the Modbus PDF bit's meaning, so bits 0-4 are **very high**.

### Never used on the 6000XP (2026-12)

Bits 1, 2, 4 and 12-13 now rate **n/a (unused)** on the 6000XP. The word `0x200063bf` is read only for HR 110 bits 0, 3, 5-7, 10, 14 and 15. None of the four moves a DSP byte, and the LCD doesn't touch them. Rule: [never used](provenance.md#never-used-fields-owner-decision-2026-12). Method and evidence: [provenance.md, 6000XP pass](provenance.md#never-used-fields-owner-decision-2026-12).

### Terminology / discrepancies

- Modbus PDF `ubBatShared` = 12000XP HMI/manual `Battery Shared` = 18kPV LCD/manual `Share battery`; Modbus PDF `ubPVGridOffEn` = 12000XP `PV Grid Off` = 18kPV `No Battery`; Modbus PDF `ubFastZeroExport` = 18kPV `Zero Export`.
- The cold-boot value has bit 0 set (`PV Grid Off` checked on the factory screen), though earlier notes gave the 12000XP manual default as Disable. That is a cold-boot image default, not a commissioned unit.

### Monitor Center (2026-12)

Raised from medium to high under the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision, 2026-12): a concept a Monitor Center document defines, expands on or mentions raises a medium field to high. The per-source tables above predate it.

- **HR 110 bit 0** `FunctionEn1.ubPVGridOffEn`, 6000XP: Monitor Center Overview p.20, p.28 "No Batteries" (off-grid on solar alone); 6000XP manual v1.6.3 p.28 web setting `PV Grid Off`.
- **HR 110 bit 3** `FunctionEn1.ubBatShared`, 6000XP: Monitor Center Overview p.21 "Share Battery".
- **HR 110 bit 14** `FunctionEn1 bit 14 (unnamed in the Modbus PDF)`, 6000XP: 6000XP manual v1.6.3 p.27 web setting `Green Function Enable` (a Monitor Center chapter).
- **HR 110 bit 15** `FunctionEn1 bit 15 (unnamed in the Modbus PDF)`, 6000XP: 6000XP manual v1.6.3 p.27 web setting `Battery ECO Enable` (a Monitor Center chapter).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HMI render (bits 5-6, 7, 10, 14, 15):** no test yet. Proven by render checks only (`tools/hmi_trace.py shot`, seeded `0x2000c86f`); see Trace evidence.
- **DSP config-push (T10/T25):** FunctionEn1 is bit-remapped into config-frame **block 0 @0x1c** (low byte of the DSP `0xAD84` flags word, over a `0x02` base): bit0→`0x80`, bit7→`0x10`, bit10→`0x20` (factory-decoded). (The AC-charge-enable bit `0x08` comes from HR 112 `SET_SYSTEM_TYPE` bit0, not FunctionEn1.) Routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`). Note: `0x1c` also carries a `0x02` "FuncEn-not-configured" latch that the factory clears on the first HR 21 write; ours is always configured so it omits `0x02`, making `0x1c` byte-exact ours==factory in the configured state. See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md) and [block-00](../ARM-USART3-DSP/block-00-output-priority.md).

- **Flash persistence (T03):** HR 110 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Only bit 7 is shown on the emulated segment LCD (`tools/seg6k.py`, **LCD trace** below); every other
> rating rests on the 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 110 bit 0 | FunctionEn1.ubPVGridOffEn | u32 `0x200063bf` high half | `129` | p.45 setting 19 `PV Off-Grid` enable/disable, default disable (emulated code default has the bit set) |
| HR 110 bit 1 | FunctionEn1.ubFastZeroExport | u32 `0x200063bf` high half | `129` | silent |
| HR 110 bit 2 | FunctionEn1.ubMicroGridEn | u32 `0x200063bf` high half | `129` | silent |
| HR 110 bit 3 | FunctionEn1.ubBatShared | u32 `0x200063bf` high half | `129` | p.46 setting 21 `Battery Share`, default disable; p.27 commissioning |
| HR 110 bit 4 | FunctionEn1.ubChgLastEn | u32 `0x200063bf` high half | `129` | silent |
| HR 110 bits 5-6 | FunctionEn1.CTSampleRatio | u32 `0x200063bf` high half | `129` | silent |
| HR 110 bit 7 | FunctionEn1 bit 7 (unnamed in the Modbus PDF) | u32 `0x200063bf` high half | `129` | p.41 setting 5 `Buzzer Enable`, default enable (= emulated code default, bit set) |
| HR 110 bit 10 | FunctionEn1 bit 10 (unnamed in the Modbus PDF) | u32 `0x200063bf` high half | `129` | silent |
| HR 110 bits 12-13 | FunctionEn1.PVCTSampleRatio | u32 `0x200063bf` high half | `129` | silent |
| HR 110 bit 14 | FunctionEn1 bit 14 (unnamed in the Modbus PDF) | u32 `0x200063bf` high half | `129` | p.45 setting 20 `Power Save Function`: Green Function, default disabled |
| HR 110 bit 15 | FunctionEn1 bit 15 (unnamed in the Modbus PDF) | u32 `0x200063bf` high half | `129` | p.45 setting 20 `Power Save Function`: ECO Mode, default disabled |

**LCD trace** (seeded register RAM → what the panel shows):

| reg | field | LCD trace |
|---|---|---|
| HR 110 bit 7 | Buzzer enable | home screen: icon 26.08 on while the bit is set, off while clear (byte `0x200063c1` bit 7, code `0x0800f95e`); settings menu: setting 05's views draw the same icon, flashing (`0x0800f926`), and no other setting does. The other bits of this word light nothing on the home screen (`tools/seg6k.py icons`), and setting 05/19/20/21 views show no change when their bits are flipped |
