# HR 120 — stSysEnable (bitfield)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| HR 120 b0 | stSysEnable.HalfHourACChrStartEn | all | Half-hour AC-charge start enable | By the Modbus PDF, the enable for the half-hour schedule table in HR 126-131. No reader is traced. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 120 b1-3 | stSysEnable.ACChargeType | 12000XP, 6000XP, XR 60 | AC charge based on | What decides when the battery charges from the grid. 0 = off; 1 = time windows (HR 68-73); 2 = battery voltage (HR 158/159); 3 = SOC (HR 160/161); 4 = voltage and time; 5 = SOC and time. **12000XP:** 6 and 7 become 1 at boot. **6000XP:** The screen shows 6 and 7 as time windows. **XR 60:** Some values stop the AC-charge time windows from applying. | HMI trace |
| HR 120 b1-3 | ACChargeWaitForStart | 18kPV | AC charge waits for the start threshold | Whether charging from the grid waits until the battery falls to the start threshold (HR 160 or HR 158). These are the Modbus PDF's ACChargeType bits, with another meaning. 0 = charge whenever below the stop limit; 1 = wait for the start threshold. **18kPV:** 2-7 act as 0. HR 179 bit 9 picks SOC or voltage. | HMI trace |
| HR 120 b4-5 | stSysEnable.DischgCtrlType | all | Discharge control | Whether the discharge limits are read as battery voltage or as SOC. 0 = voltage; 1 = SOC. **12000XP:** 2 and 3 become 0 or 1 at boot, by battery type. Also switches the On Grid EOD row on the screen. **18kPV:** Stored, not shown. HR 179 bit 10 is the discharge page's selector. **6000XP:** The screen follows bit 4 only. | HMI trace |
| HR 120 b6 | stSysEnable.OnGridEODType | all | On-grid end of discharge based on | By the Modbus PDF, whether the on-grid end of discharge uses SOC (HR 105) or voltage (HR 169). No screen shows it. 0 = voltage; 1 = SOC. **12000XP:** Reaches the DSP; its use there is not traced. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 120 b7 | stSysEnable.GenChargeType | all | Generator charge based on | Whether generator charging starts and stops on battery voltage or on SOC (HR 194-197). 0 = voltage; 1 = SOC. **18kPV:** Stored, but nothing acts on it. HR 179 bit 9 makes this choice. **6000XP:** The default is the emulated code's; the manual says voltage. **GridBOSS:** HR 179 bit 9 makes this choice. | HMI trace |

## Behavior

- **One word of mode selectors.** They choose how AC charging, discharging, the on-grid end of discharge and generator
  charging decide their thresholds, i.e. whether the voltage or the SOC threshold registers are active.
- **ACChargeType (bits 1-3) has six values on the 12000XP and 6000XP.** 4 (voltage and time) and 5 (SOC and time) aren't in
  the Modbus PDF, so a downstream enum should carry 0-5.
- **On the 18kPV ACChargeType is one bit.** 1 means "start from the SOC/voltage start threshold", not "by time", and 2-7 act as 0.
- **DischgCtrlType 2 ("both") exists only in the Modbus PDF.** Offer 0 and 1.
- **Bit 6 has no control on any model's screen, and bit 0 has no reader on the 12000XP.**
- **On the 18kPV only bits 1-3 have a traced use.** The register is stored as one byte, so the high byte of a write is dropped.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 120 b0 | stSysEnable.HalfHourACChrStartEn | bool | — | — | no | n/a (unused) | — |
| HR 120 b1-3 | stSysEnable.ACChargeType | enum | — | — | yes | very high | HMI 0-5 (0) |
| HR 120 b4-5 | stSysEnable.DischgCtrlType | enum | — | — | yes | very high | HMI 0-1 (1) |
| HR 120 b6 | stSysEnable.OnGridEODType | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 120 b7 | stSysEnable.GenChargeType | enum | — | — | yes | very high | HMI 0-1 (1) |

Served from u16 `0x2000c88f` raw (settings `+0x33`). Boot value `0x0090`: ACChargeType 0, DischgCtrlType 1, GenChargeType 1.

| bits | shown as | values |
|---|---|---|
| 0 | nothing | would gate the half-hour table ([HR 126-131](HR126_131-OptimalChg_DisChg.md)); **dormant in ceaa-07xx** (docs/31 Q5) |
| 1-3 | `AC Chg Based On:` Settings › Charge p2/4 | 0 `Disable`, 1 `According to time`, 2 `According to Bat Volt`, 3 `According to Bat SOC`, 4 `Battery Volt and Time`, 5 `Battery SOC  and Time` |
| 4-5 | `Discharge Control:` Settings › DisCharge p1/3 | 0 `Use Vol`, 1 `Use SOC` |
| 6 | nothing | Modbus PDF: 0 by voltage, 1 by SOC |
| 7 | `Generator Charge Type:` Settings › Charge p3/4 | 0 `Use Vol`, 1 `Use SOC` |
| 8-15 | nothing | not defined in the Modbus PDF; the boot sanitiser clears bit 9 (low) |

**Which rows the HMI shows depends on these bits:**

- **ACChargeType** (Charge p2): 0 none; 1 P1-P3 time windows; 2 voltage start/end; 3 SOC start/end; 4 time windows + voltage
  start/end; 5 time windows + SOC start/end.
- **DischgCtrlType** (DisCharge p1): Battery Warning, Cut-off, **On Grid EOD** and Recovery switch between `…Volt` and `…SOC`.
  So the On Grid EOD row follows bits 4-5, not bit 6.
- **GenChargeType** (Charge p3): the `Gen Charge Start/End Bat` rows switch between `Volt` and `SOC`.

### Writes and side-effects

- **Persisted** to config flash and pushed to the DSP in the config snapshot over USART3
  ([`docs/08`](../../08-arm-dsp-config-protocol.md)). Bit 0 is masked out of the push; bit 6 is in it.
- **The boot sanitiser rewrites invalid values:** ACChargeType 6 and 7 become 1; DischgCtrlType 2 and 3 become 0 or 1,
  depending on the battery type (`0x2000c867` bits 8-9).

### Why these ratings

| field | basis |
|---|---|
| bit 0 | **n/a (unused)** ([rule](provenance.md#never-used-fields-owner-decision-2026-12)): no ARM reader extracts it, it is masked out of the DSP push, and [flipping it moves no byte of DSP blocks 0-11](#bit-0-is-never-used-on-the-12000xp). No HMI field; the 12000XP manual doesn't mention it |
| bits 1-3 | **very high** (values 0-3): HMI `AC Chg Based On`, each value rendered, + 12000XP manual p.55 (Charge tab p2/3; per-mode sub-options p.56-57) + Modbus PDF. **Values 4, 5 high:** HMI + 12000XP manual; the Modbus PDF stops at 3 |
| bits 4-5 | **very high** (values 0, 1): HMI `Discharge Control` + 12000XP manual p.58, p.70 + Modbus PDF. **Default 1 high:** cold boot, and `Use SOC` is underlined on p.58. **Value 2 low:** Modbus PDF only. The HMI and the manual list two options and the boot sanitiser rewrites it |
| bit 6 | **low:** Modbus PDF only. No HMI field and no ARM reader, but it reaches the DSP in the config push (it moves block 0 `0x19`), so it isn't unused. The manual ties the on-grid EOD to the Discharge Control mode |
| bit 7 | **very high:** HMI `Generator Charge Type`, both values rendered, + 12000XP manual p.57, p.69 + Modbus PDF |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 120 121 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 120 b0 | stSysEnable.HalfHourACChrStartEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 120 b1-3 | ACChargeWaitForStart | enum | — | — | yes | high | LCD 0-1; Modbus 0-7 (0) |
| HR 120 b4-5 | stSysEnable.DischgCtrlType | enum | — | — | no | low | Modbus 0-3 (0) |
| HR 120 b6 | stSysEnable.OnGridEODType | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 120 b7 | stSysEnable.GenChargeType | enum | — | — | no | low | Modbus 0-1 (0) |

- **Served from:** one byte at `0x20008a48` (default 0).
- **Writes** accept any word but keep only the low byte: 256 stores 0.
- **Shown as:** only bit 1 reaches the LCD, as `510E` bit 1: the AC-charge page's (p21) `According to SOC/Volt` checkbox. Bits
  0 and 2-7 reach no VP (each bit seeded and the settings filler re-run).
- **LCD writes:** ticking the box stores ACChargeType = 1 and clearing it stores 0. Either way bits 2-3 are cleared.

**What ACChargeType does on the 18kPV** ([trace](#ac-charge-evaluator-on-the-18kpv)):

| `Operating Mode` (HR 179 b9) | ACChargeType = 1 | any other value | stops at |
|---|---|---|---|
| 0, SOC | starts below HR 160 `ACChgStartSOC` | starts below HR 67 `ACChgSOCLimit` | HR 67 |
| 1, voltage | starts at HR 158 `ACChgStartVolt` | starts at HR 159 `ACChgEndVolt` − 2.0 V | HR 159 |

So 1 means "start AC charging from the SOC/voltage start threshold", and 0 charges whenever the battery is below the stop
limit. Values 2-7 can only arrive over Modbus. Where the time windows gate AC charging isn't traced.

**Bits 4-5 aren't the LCD's `Operating Mode: Use SOC % / Use Bat V` selector** (18kPV manual p.47, p.48), though the name sounds
like it. The selectors are HR 179 bits: b9 on the charge page (VP `510E` bit 0) and b10 on the discharge page (VP `510F`
bit 0) ([trace](HR176_180-power-caps-fans-FunctionEn2.md#18kpv)). Seeding HR 120 moves neither.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| bits 1-3 | **high** (values 0, 1): LCD checkbox + 18kPV manual p.47 figure (Charge page), the same checkbox next to `AC charge`, with no text for it. The firmware uses value 1 the way the label says. The Modbus PDF's 1 = by time doesn't apply on this image ([scale](provenance.md#confidence-scale)). The Monitor Center chapter (p.56) offers "AC Charge Based On (SOC/Volt/Time)", but that is the web portal, not this register. **Values 2-7 low:** not offered, act as 0 |
| bits 0, 4-5, 6 | **low:** stored, but on no LCD field. The 18kPV manual has nothing on on-grid EOD type or half-hour AC charge |
| bit 7 | **low:** stored, but nothing acts on it ([trace](#generator-charge-type-on-the-18kpv)). It can't be raised as a generator charge type, because the 18kPV makes that choice with HR 179 bit 9. n/a (unused) isn't claimed: the byte is copied for settings sync, and the [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12) counts copies as readers |

<a id="generator-charge-type-on-the-18kpv"></a>

### Generator charge type on the 18kPV: HR 179 bit 9, not HR 120 bit 7

The start/stop evaluator `sub_080130dc` picks SOC or voltage from **HR 179 bit 9** (`0x200089b7` bit 1, the AC-charge page's
`Operating Mode`), so one selector covers both grid and generator charging. Emulated with HR 194-197 = 50.0 V, 56.0 V, 30 %, 80 %;
flipping HR 120 bit 7 changed none of the eight results:

| state | battery | HR 179 b9 = 0 (SOC) | HR 179 b9 = 1 (voltage) |
|---|---|---|---|
| generator running | 85 %, 52.0 V | stops | keeps running |
| generator running | 50 %, 57.0 V | keeps running | stops |
| generator idle | 20 %, 53.0 V | starts | stays off |
| generator idle | 50 %, 49.0 V | stays off | starts |

- **Every access to the byte `0x20008a48`** (literal-pool scan of the whole image): `sub_0800fe50` and the LCD filler take bits 1-3
  only; the sanitizer (`0x08018798`) and the LCD apply (`0x0803851e`) keep bit 7 unchanged; the Modbus serializer and writer.
- **The remaining accesses are a settings sync.** `0x08026d46` compares the byte with a shadow copy (`0x200093d5`) and on a change
  queues it as a parameter record (`0x2000962c`), and `sub_08026e44` stores the same record when one is received. It looks like
  the link between paralleled units (inferred). Nothing else reads the shadow.
- **DSP config:** no byte of blocks 0-7 moves with bit 7 (`tools/dsppush18k.py 120=0,0x80`). The queued record does pass through
  the DSP, which hands it on (`FUN_00093b29`).

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 120 b0 | stSysEnable.HalfHourACChrStartEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 120 b1-3 | stSysEnable.ACChargeType | enum | — | — | yes | very high | LCD 0-5; Modbus 0-7 (0) |
| HR 120 b4-5 | stSysEnable.DischgCtrlType | enum | — | — | yes | very high | LCD 0-1; Modbus 0-3 (1) |
| HR 120 b6 | stSysEnable.OnGridEODType | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 120 b7 | stSysEnable.GenChargeType | enum | — | — | yes | very high | Modbus 0-1 (1) |

### Where each register lives (6000XP)

Served from u16 `0x200063df` raw. Code default 144 (`0x90`): ACChargeType 0, DischgCtrlType 1, GenChargeType 1.

| bits | shown as (LCD trace, `tools/seg6k.py`) | 6000XP manual | writes accept |
|---|---|---|---|
| 0 | nothing | silent | 0-1 |
| 1-3 | setting 14 `AcCh`: 0 `dIS`, 1 `TIME`, 2 `VOL`, 3 `SOC`, 4 `VOL-TIME` (`U-T`), 5 `SOC-TIME` (`S-T`); 6 and 7 show `TIME` | p.44 setting 14: AC charge by voltage, SOC or start/end times; code values not given | 0-7 |
| 4-5 | setting 10 `TEOd`: bit 4 clear shows `VOL`, set shows `SOC`; bit 5 changes nothing | p.42 setting 10 `TEOd` discharge control by voltage or SOC | 0-3 |
| 6 | nothing | silent | 0-1 |
| 7 | setting 25 `GENC`: clear shows `VOL`, set shows `SOC` | p.47 setting 25 generator charge control `VOL` or `SOC`, default VOL ([the emulated default differs](#conflicts)) | 0-1 |

Writes were tried with the rest of the word at its boot value (`tools/write6k.py`).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| bits 1-3 | **very high:** LCD trace + 6000XP manual p.44 + Modbus PDF for 0-3 |
| bits 4-5 | **very high:** LCD trace + 6000XP manual p.42 + Modbus PDF |
| bit 7 | **very high:** LCD trace + 6000XP manual p.47 + Modbus PDF |
| bits 0, 6 | **low:** Modbus PDF only |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 120 b0 | stSysEnable.HalfHourACChrStartEn | bool | — | — | no | low | Modbus 0-1 (0) |
| HR 120 b1-3 | stSysEnable.ACChargeType | enum | — | — | no | medium | Modbus 0-7 (0) |
| HR 120 b4-5 | stSysEnable.DischgCtrlType | enum | — | — | no | low | Modbus 0-3 (0) |
| HR 120 b6 | stSysEnable.OnGridEODType | enum | — | — | no | low | Modbus 0-1 (0) |
| HR 120 b7 | stSysEnable.GenChargeType | enum | — | — | no | low | Modbus 0-1 (0) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 120 | `0x2000d6cc` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 120 bit 0 | **low:** Modbus PDF only. Black-box: changing it altered no RAM and no DSP frame byte in 100 random states (`tools/xr60_trace.py unused`). The half-hour marks (HR 126-131) work without it |
| HR 120 bits 1-3 | **medium:** black-box: some values of these bits stop the AC-charge time windows from applying |
| HR 120 bits 4-5, HR 120 bit 6, HR 120 bit 7 | **low:** Modbus PDF only. Black-box: changing it altered no RAM and no DSP frame byte in 100 random states (`tools/xr60_trace.py unused`), so they look unused |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 120 b0 | stSysEnable.HalfHourACChrStartEn | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 120 b1-3 | stSysEnable.ACChargeType | — | — | — | no | n/a (inherited) | Modbus 0-7 (0) |
| HR 120 b4-5 | stSysEnable.DischgCtrlType | — | — | — | no | n/a (inherited) | Modbus 0-3 (0) |
| HR 120 b6 | stSysEnable.OnGridEODType | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |
| HR 120 b7 | stSysEnable.GenChargeType | — | — | — | no | n/a (inherited) | Modbus 0-1 (0) |

- **The byte is stored and nothing acts on it.** The generator's voltage or SOC choice is HR 179 bit 9 here, not bit 7.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 120 bit 0 HalfHourACChrStartEn | Modbus PDF p.21 | `stSysEnable.bit.HalfHourACChrStartEn` | 0 disable, 1 enable, default 0 |
|  | others | — | silent (no HMI/LCD field on any model; no manual, Lux or Monitor Center entry) |
| HR 120 bits 1-3 ACChargeType | Modbus PDF p.21 | `stSysEnable.bit.ACChargeType` | 0 disable, 1 by time, 2 by voltage, 3 by SOC |
|  | 12000XP HMI | `AC Chg Based On:` Settings › Charge p2/4 | six options: `Disable`, `According to time`, `According to Bat Volt`, `According to Bat SOC`, `Battery Volt and Time`, `Battery SOC  and Time` |
|  | 12000XP manual p.55-57; p.68 (§16.3, Monitor Center chapter) | `AC Chg Based On`; `AC Charge Based On` | the same six options; each picks which time windows and start/end limits apply |
|  | 18kPV LCD | `According to SOC/Volt` checkbox, AC-charge page (p21) | a single on/off box (bit 1 only) |
|  | 18kPV manual p.47 figure; LCD Menu Map p.10, p.17 | `According to SOC/Volt` | AC charging governed by SOC (lithium) or voltage (lead-acid) |
|  | 18kPV manual p.56 (Monitor Center working modes) | `AC Charge Based On (SOC/Volt/Time)` | choose voltage points, SOC or time for grid charging |
|  | 6000XP LCD | setting 14 `AcCh`: `dIS`, `TIME`, `VOL`, `SOC`, `U-T`, `S-T` | shows the 0-5 value |
|  | 6000XP manual v1.7.3 p.44; v1.6.3 p.29 (Installer Settings, Monitor Center chapter) | `AC Charge Setting` (setting 14); `AC Charge Based On` | charge by voltage, SOC or start/end times; v1.6.3 lists Time, Voltage, SOC, Voltage and Time, SOC and Time |
|  | Lux SNA-US 6000 manual PDF page 27, 35 (6000XP) | `AC Charge Based On` (portal); setting 14 `DIS`/`TIM`/`VOL`/`SOC` (LCD) | the LCD list has four options, no combined modes |
|  | Monitor Center Overview p.23, p.33 | `AC Charge Based On`; `AC Charge Based On (SOC/Volt/Time)` | pick time, voltage or SOC as what governs grid charging |
| HR 120 bits 4-5 DischgCtrlType | Modbus PDF p.21 | `stSysEnable.bit.DischgCtrlType` | 0 by voltage, 1 by SOC, 2 both |
|  | 12000XP HMI | `Discharge Control:` Settings › DisCharge p1/3 | `Use Vol` / `Use SOC` |
|  | 12000XP manual p.58; p.70 (§16.4, Monitor Center chapter) | `Discharge Control: Use Vol \| Use SOC`; `Discharge Control` | voltage for lead-acid, SOC for a communicating lithium battery |
|  | 6000XP LCD | setting 10 `TEOd`: `VOL` / `SOC` | bit 4 only |
|  | 6000XP manual v1.7.3 p.42; v1.6.3 p.30 (Installer Settings, Monitor Center chapter) | `TEOd: Discharge Control Type (Volt/SOC)`; `Discharge Control` | selects voltage or SOC as the discharge trigger |
|  | Lux SNA-US 6000 manual PDF page 27, 34 (6000XP) | `Discharge Control` Volt/SOC (portal); `TEOd` (LCD) | same choice |
|  | Monitor Center Overview p.25, p.37 | `Batt Discharge Control` | SOC with a closed-loop lithium battery, VOLT for lead-acid or no communication |
| HR 120 bit 6 OnGridEODType | Modbus PDF p.21 | `stSysEnable.bit.OnGridEODType` | 0 by voltage, 1 by SOC |
|  | others | — | silent (no HMI/LCD field; the manuals and Monitor Center tie the on-grid cut-off's SOC/Volt form to Discharge Control) |
| HR 120 bit 7 GenChargeType | Modbus PDF p.21 | `stSysEnable.bit. GenChargeType` | 0 by battery voltage, 1 by battery SOC |
|  | 12000XP HMI | `Generator Charge Type:` Settings › Charge p3/4 | `Use Vol` / `Use SOC` |
|  | 12000XP manual p.57; p.69 (§16.3, Monitor Center chapter) | `Generator Charge Type: Use Vol \| Use SOC`; `Generator Charge Type` | generator charging follows battery voltage or SOC |
|  | 6000XP LCD | setting 25 `GENC`: `VOL` / `SOC` | bit 7 |
|  | 6000XP manual v1.7.3 p.47; v1.6.3 p.30 (Installer Settings, Monitor Center chapter) | `Generator Charge Control Type: VOL or SOC`; `Generator Charge Type` | default VOL |
|  | Lux SNA-US 6000 manual PDF page 18 (6000XP) | `Generator Charge Type` | portal setting, lead-acid by voltage, lithium by SOC |

| field | our description vs the Monitor Center |
|---|---|
| HR 120 bits 1-3 ACChargeType | adds: the numeric codes, the combined modes 4/5, and the 18kPV's one-bit meaning. narrows: on the 18kPV the Monitor Center's SOC/Volt/Time choice isn't this register |
| HR 120 bits 4-5 DischgCtrlType | adds: the codes and the per-model handling of 2 |
| HR 120 bit 7 GenChargeType | — (silent: the Overview's generator page names only the start/end Volt/SOC limits) |

The Monitor Center is silent on: HR 120 bit 0 HalfHourACChrStartEn, HR 120 bit 6 OnGridEODType.

### Trace evidence (12000XP)

- **Modbus end:** holding getter case 120 reads the halfword `0x2000c88f` (= `0x2000c85c+0x33`), raw. Boot value `0x0090` = DischgCtrlType 1, GenChargeType 1, ACChargeType 0.
- **HMI end:** display/edit pairs `sub_08008a78`/`sub_08008a4c` (bits 1-3, `ubfx #1,#3` / `bfi #1,#3`), `sub_08009d72`/`sub_08009d50` (bits 4-5), `sub_080090e8`/`sub_080090c0` (bit 7). Layout gates `sub_0800cea6` (bits 1-3), `sub_0800d092` (bit 7), `sub_0800d274`, `fn_Smart_Load`, `fn_AC_Couple` (bits 4-5). Option tables: `0x0802acf0` (bits 1-3, 6 entries), `0x0802ad50` (bits 4-5, 2 entries, no text for 2), `0x0802ad20` (bit 7). Of every reader of `0x2000c88f` in the image, none extracts bit 0 or bit 6.
- **Render checks:** `0x2000c88f` = `0x92` → `According to time` + P1-P3 Start/End rows; `0x96` → `According to Bat SOC` + SOC Start/End rows (both with keys `PA11,PC9,PA11,PA8,PA8,PA11,PA8`); `0x94` → `According to Bat Volt`; `0x98` → `Battery Volt and Time`; `0x9a` → `Battery SOC  and Time`; `0x90` (boot) → `Disable` (Charge p2). `0x10` → `Generator Charge Type: Use Vol` + Volt rows; `0x90` → `Use SOC` + SOC rows (Charge p3). `0x80` → `Discharge Control: Use Vol` + Volt rows; `0x90` → `Use SOC` + SOC rows (DisCharge p1).
- **Boot sanitiser** `sub_08013808`: ACChargeType ≥ 6 → 1; a range check on GenChargeType (bit 7 ≥ 2, never true); DischgCtrlType ≥ 2 → 0 or 1 by battery type; HR 120 bit 9 cleared.

### Bit 0 is never used on the 12000XP

Flipping bit 0 from the boot word `0x0090` moves no byte. Each value was written on its own fresh boot of ceaa-07xx, then DSP
config blocks 0-11 were built and compared over the full 64-byte frame, residue offsets included. The control, HR 21 bit 1,
moves block 0 `0x2c` in the same run, and bit 6 moves block 0 `0x19`.

### AC-charge evaluator on the 18kPV

Static read, plus the settings filler re-run for each bit.

- **RAM → LCD:** the settings filler (`sub_08035600`) puts bit 1 into `510E` bit 1.
- **LCD → RAM:** the apply (`sub_08038018` @`0x0803851e`-`0x08038534`, AC-charge group = bit 4) writes the byte back as
  `(old & 0xF1) | (shadow & 2)`.
- **Evaluator:** `sub_0800fe50` extracts the full value (`ubfx #1,#3` @`0x08010036` / `0x0801005e`) and only ever tests `== 1`.
  It doesn't read the time windows itself.
- **SOC mode** (HR 179 b9 `ACChgOperatingMode` = 0, `0x200089b7` bit 1 clear): the start flag `0x20009acc` sets when SOC
  (`0x20009b04`) falls below HR 160 (`0x20008a49`) if the value is 1, and below HR 67 (`0x2000890b`) otherwise. It clears when
  SOC reaches HR 67 (`0x080100a0`-`0x080100c8`).
- **Voltage mode** (HR 179 b9 = 1): the flag `0x20000066` sets when the battery voltage (`0x200099de`) falls to HR 158
  (`0x20008a4a`) if the value is 1, and to HR 159 − 2.0 V otherwise. It clears at HR 159 (`0x080100f6`-`0x08010182`).

### Names and terminology

The HMI and 12000XP manual's `Use Vol` / `Use SOC` are the Modbus PDF's "according to voltage / SOC". The manual's Charge p2
says `According to Bat Voltage`; the HMI string is `According to Bat Volt`.

### Conflicts

- **6000XP bit 7 default:** the manual (p.47) says VOL, but the emulated code default has the bit set (SOC).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 120 (stSysEnable):** [`test_dsp_config.c`](../../../tests/test_dsp_config.c) sets `HR_SYS_ENABLE` into the config push. Its **ACChargeType** field is exercised as the AC-charge gate (config +0x33) by [`test_timewindow.py`](../../../tests/test_timewindow.py) / [`timewindow_contract.py`](../../../tests/timewindow_contract.py) `acchg`.
- **DSP config-push (T10/T25):** SysEnable is pushed to config-frame **block 0 @0x19** as `value & 0xFE` (bit0 cleared; high byte of DSP `0xAD83`). Routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`); the mask is locked in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md).
- **DischgCtrlType (bits 4-5):** selects the discharge-control gate mode. The **by-voltage** gate (`sub_0801ed28`, latched hysteresis on battery voltage vs `settings+0x46/+0x48`) is reverse-engineered + reproduced in [`test_dischg_gate.py`](../../../tests/test_dischg_gate.py) / [`dischg_gate_contract.py`](../../../tests/dischg_gate_contract.py) (factory oracle) and ours' [`test_dischg_gate.c`](../../../tests/test_dischg_gate.c) (`inv_dischg_volt_gate`); see [`docs/41`](../../41-charge-discharge-schedule-gates.md). The by-SOC mode depends on the battery-limit struct (T11).
- **Flash persistence (T03):** HR 120 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).

## History

- 2026-12: bits 1-3 were split into one row per meaning. The 18kPV's 1 is "wait for the start threshold", not "time windows", so it
  has a name of ours. No rating changed.
- 2026-12: HR 120 bit 7 on the 18kPV was traced and stays low. HR 179 bit 9 is the selector the firmware uses.
- 2026-12, [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): HR 120 bit 0 on the 12000XP went from low to n/a (unused).
- 12000XP: DischgCtrlType value 2 went from conflict to low. The model's own sources agree that it doesn't exist, so it is a
  Modbus-PDF-only value.
- 2026-12: the 18kPV's ACChargeType value 1 was settled by a static trace of the AC-charge evaluator. Until then the LCD
  checkbox and the Modbus PDF's "by time" stood against each other.
- 2026-12, **corrected:** this file put the 18kPV's `Operating Mode` selector at VP `510E` bit 0 for both pages. The discharge
  page's is `510F` bit 0.
- 2026-12: the GridBOSS section was added.
