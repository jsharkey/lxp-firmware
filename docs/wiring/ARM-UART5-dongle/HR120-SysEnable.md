# HR 120 — stSysEnable (bitfield)

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| bit | field | values |
|---|---|---|
| 0 | HalfHourACChrStartEn | 0/1 — gates the OptimalChg_DisChg half-hour table ([HR 126-131](HR126_131-OptimalChg_DisChg.md)); **dormant in ceaa-07xx** (docs/31 Q5) |
| 1-3 | ACChargeType | 0 disable, 1 by time, 2 by voltage, 3 by SOC, **4 voltage and time, 5 SOC and time** (4/5: 12000XP HMI + 12000XP manual, not in the Modbus PDF) |
| 4-5 | DischgCtrlType | 0 by voltage, 1 by SOC (the Modbus PDF also lists 2 both — not offered on the 12000XP, rewritten at boot) |
| 6 | OnGridEODType | 0 by voltage, 1 by SOC (no HMI control / ARM reader on the 12000XP) |
| 7 | GenChargeType | 0 by battery voltage, 1 by SOC |

## Side-effects of writing

**System-behaviour mode selectors** (how AC-charge, discharge control, on-grid EOD
and generator-charge decide their thresholds). Persisted to config flash and
pushed to the DSP in the config snapshot over USART3
([`docs/08`](../../08-arm-dsp-config-protocol.md)). These select *which* of the
threshold registers (voltage vs SOC) are active.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 120 bit 0 | stSysEnable.HalfHourACChrStartEn | Half-hour AC-charge start enable | bool | — | — | no | n/a (unused: no ARM reader extracts the bit; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was low (no ARM reader; masked out of the DSP push)) | no | low (stored in `0x20008a48`; no LCD field; 18kPV manual silent) | no | low (Modbus PDF only: served from u16 `0x200063df` raw; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 120 bits 1-3 | stSysEnable.ACChargeType | AC charge based on (0-5) | enum | — | — | yes | very high (values 0-3: HMI `AC Chg Based On`, each value rendered + 12000XP manual p.55 + Modbus PDF); values 4, 5 high (HMI + 12000XP manual; the Modbus PDF lacks them) | yes | high (value 1: LCD AC-charge `According to SOC/Volt` checkbox, written as `(old & 0xF1) \| (box & 2)` + 18kPV manual p.47 figure, same checkbox; the ARM's AC-charge evaluator `sub_0800fe50` uses value 1 to start charging at HR 160 / HR 158, see 18kPV; the Modbus PDF's 1 = by time doesn't apply on this image); value 0 high (box clear); values 2-7 low (Modbus PDF only, not offered, act as 0) | yes | very high (LCD trace: setting 14 (`AcCh`: bits 1-3 as a number show 0 `dIS`, 1 `TIME`, 2 `VOL`, 3 `SOC`, 4 `VOL-TIME` (`U-T`), 5 `SOC-TIME` (`S-T`); 6 and 7 show `TIME`), the Modbus PDF's 0-5; 6000XP manual p.44 setting 14 AC charge by voltage, SOC or start/end times; served from u16 `0x200063df` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`): this field accepts 0..7 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 120 bits 4-5 | stSysEnable.DischgCtrlType | Discharge control (0 voltage, 1 SOC) | enum | — | — | yes | very high (0, 1: HMI `Discharge Control` + 12000XP manual p.58 + Modbus PDF); value 2 low (Modbus PDF only, not offered) | no | low (stored; no LCD field) | yes | very high (LCD trace: setting 10 (`TEOd`: bit 4 clear shows `VOL`, set shows `SOC`; bit 5 changes nothing); 6000XP manual p.42 setting 10 `TEOd` discharge control by voltage or SOC; served from u16 `0x200063df` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`): this field accepts 0..3 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 120 bit 6 | stSysEnable.OnGridEODType | On-grid EOD by (0 voltage, 1 SOC) | enum | — | — | no | low | no | low (stored; no LCD field) | no | low (Modbus PDF only: served from u16 `0x200063df` raw; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 120 bit 7 | stSysEnable.GenChargeType | Generator charge type (0 voltage, 1 SOC) | enum | — | — | yes | very high (HMI `Generator Charge Type` + 12000XP manual p.57 + Modbus PDF) | no | low (stored; no LCD field) | yes | very high (LCD trace: setting 25 (`GENC`: bit 7 clear shows `VOL`, set shows `SOC`); 6000XP manual p.47 setting 25 generator charge control `VOL` or `SOC`, default VOL (emulated code default has the bit set); served from u16 `0x200063df` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| HR 120 bit 0 HalfHourACChrStartEn | Per the Modbus PDF, the enable for the half-hour schedule table HR 126-131. Stored on every model; no reader is traced on any of them (on the 12000XP it is also masked out of the DSP push). | — (silent) |
| HR 120 bits 1-3 ACChargeType | What decides grid (AC) charging: 0 off, 1 time windows HR 68-73, 2 battery voltage HR 158/159, 3 SOC HR 160/161, 4 voltage and time, 5 SOC and time (4 and 5 are on the 12000XP and 6000XP, not in the Modbus PDF). The 12000XP folds 6+ to 1 at boot. On the 18kPV only bit 1 is used: 1 starts charging from the SOC/voltage start threshold (HR 160 / HR 158), 0 charges whenever below the stop limit; values 2-7 act as 0. | adds: the numeric codes, the combined modes 4/5, and the 18kPV's one-bit meaning. narrows: on the 18kPV the Monitor Center's SOC/Volt/Time choice isn't this register |
| HR 120 bits 4-5 DischgCtrlType | Whether the discharge limits are read as battery voltage (0) or SOC (1); it also switches which threshold rows the 12000XP HMI shows. The Modbus PDF's 2 (both) isn't offered: the 12000XP rewrites it at boot, and the 6000XP LCD shows bit 4 only. Stored but not shown on the 18kPV, whose `Operating Mode` selector is another setting. | adds: the codes and the per-model handling of 2 |
| HR 120 bit 6 OnGridEODType | Per the Modbus PDF, whether the on-grid end-of-discharge (HR 105 / HR 169) uses SOC or voltage. No model shows or reads it on the ARM side; the 12000XP's On Grid EOD row follows bits 4-5 instead. Reaches the DSP in the 12000XP config push; DSP use not traced. | — (silent) |
| HR 120 bit 7 GenChargeType | Whether generator charging starts and stops on battery voltage (0) or SOC (1), switching the start/end limits between their voltage and SOC forms (Modbus PDF HR 194-197). Shown on the 12000XP and 6000XP; stored but not shown on the 18kPV. | — (silent: the Overview's generator page names only the start/end Volt/SOC limits) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ACChargeType (bits 1-3) | name | `stSysEnable.bit.ACChargeType` (Modbus PDF p.21) | `AC Chg Based On:` Settings › Charge p2/4 | `AC Chg Based On` (12000XP manual p.55, Charge tab p2/3) | very high (HMI + 12000XP manual agree; the Modbus PDF's name differs in wording only, same meaning) |
|  | value table | 0 disable · 1 by time · 2 by voltage · 3 by SOC (range 0-3, Modbus PDF p.21) | all six rendered (table `0x0802acf0`, 6 entries): **0** `Disable` · **1** `According to time` (+ P1-P3 time windows) · **2** `According to Bat Volt` · **3** `According to Bat SOC` (+ SOC Start/End rows) · **4** `Battery Volt and Time` · **5** `Battery SOC  and Time` | `Disable` \| `According to Time` \| `According to Bat Voltage` \| `According to Bat SOC` \| `Battery Volt and Time` \| `Battery SOC and Time` (12000XP manual p.55; per-mode sub-options p.56-57) | very high for 0-3; **high for 4, 5 (HMI + 12000XP manual; the Modbus PDF lacks them)** |
|  | range held | 0-3 | boot sanitiser: ≥ 6 → 1 | six options (12000XP manual p.55) | high (0-5) |
|  | layout effect | — | selects the sub-fields on Charge p2 (4: time windows + battery-voltage start/end; 5: time windows + SOC start/end; 2: voltage start/end only; 0: none) | sub-options per mode (12000XP manual p.56-57) | high |
| DischgCtrlType (bits 4-5) | name | `stSysEnable.bit.DischgCtrlType` (Modbus PDF p.21) | `Discharge Control:` Settings › DisCharge p1/3 | `Discharge Control` (12000XP manual p.58; Monitor Center, 12000XP manual p.70) | very high |
|  | value table | 0 by voltage · 1 by SOC · 2 both (Modbus PDF p.21) | rendered: **0** `Use Vol` · **1** `Use SOC` (table `0x0802ad50`, 2 entries — no text for 2) | `Use Vol` \| `Use SOC` (12000XP manual p.58) | very high for 0/1; **low for 2** — Modbus PDF only; the HMI has no option for it, the 12000XP manual lists two, and the boot sanitiser rewrites 2/3 to 0 or 1 (by battery type, `0x2000c867` bits 8-9). Was rated conflict; the model's own sources agree that 2 doesn't exist, so it's a Modbus-PDF-only value |
|  | default | — | boot read 1 (SOC) | `Use SOC` underlined (12000XP manual p.58) | high |
|  | layout effect | — | also switches the DisCharge p1 threshold rows (Battery Warning / Cut-off / **On Grid EOD** / Recovery) between `…Volt` and `…SOC` | — | high |
| OnGridEODType (bit 6) | name / values | `stSysEnable.bit.OnGridEODType`, 0 voltage / 1 SOC (Modbus PDF p.21) | **no HMI field and no ARM-side reader**: the `On Grid EOD` row follows bits 4-5, not bit 6 (bit 6 = 0 while the row shows `On Grid EOD SOC`) | not separate: On-Grid EOD is shown in the Discharge Control mode | low (Modbus PDF only; reaches the DSP in the config push) |
| GenChargeType (bit 7) | name | `stSysEnable.bit.GenChargeType` (Modbus PDF p.21) | `Generator Charge Type:` Settings › Charge p3/4 | `Generator Charge Type` (12000XP manual p.57; Monitor Center, 12000XP manual p.69) | very high |
|  | value table | 0 battery voltage · 1 battery SOC (Modbus PDF p.21) | rendered: **0** `Use Vol` · **1** `Use SOC` (table `0x0802ad20`); also switches `Gen Charge Start/End Bat Volt`↔`SOC` rows | `Use Vol` \| `Use SOC` (12000XP manual p.57) | very high |
| HalfHourACChrStartEn (bit 0) | name / values | 0 disable / 1 enable, default 0 (Modbus PDF p.21) | no HMI field; no ARM reader extracts bit 0 | not mentioned | low |
| bits 8-15 | — | not defined (Modbus PDF p.21) | not on the HMI; boot sanitiser clears bit 9 | — | low |

### Trace evidence

- **Modbus end:** holding getter case 120 reads the halfword `0x2000c88f` (= `0x2000c85c+0x33`), raw. Boot value `0x0090` = DischgCtrlType 1, GenChargeType 1, ACChargeType 0.
- **HMI end:** display/edit pairs `sub_08008a78`/`sub_08008a4c` (bits 1-3, `ubfx #1,#3` / `bfi #1,#3`), `sub_08009d72`/`sub_08009d50` (bits 4-5), `sub_080090e8`/`sub_080090c0` (bit 7). Layout gates `sub_0800cea6` (bits 1-3), `sub_0800d092` (bit 7), `sub_0800d274`, `fn_Smart_Load`, `fn_AC_Couple` (bits 4-5). Of every reader of `0x2000c88f` in the image, none extracts bit 0 or bit 6.
- **Render checks:** `0x2000c88f` = `0x92` → `According to time` + P1-P3 Start/End rows; `0x96` → `According to Bat SOC` + SOC Start/End rows (both 2026-12, keys `PA11,PC9,PA11,PA8,PA8,PA11,PA8`); `0x94` → `According to Bat Volt`; `0x98` → `Battery Volt and Time`; `0x9a` → `Battery SOC  and Time`; `0x90` (boot) → `Disable` (Charge p2). `0x10` → `Generator Charge Type: Use Vol` + Volt rows; `0x90` → `Use SOC` + SOC rows (Charge p3). `0x80` → `Discharge Control: Use Vol` + Volt rows; `0x90` → `Use SOC` + SOC rows (DisCharge p1).
- **Boot sanitiser** `sub_08013808`: ACChargeType ≥ 6 → 1; a range check on GenChargeType (bit 7 ≥ 2, never true); DischgCtrlType ≥ 2 → 0 or 1 by battery type; HR 120 bit 9 cleared.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 120 121 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 120 is stored as **one byte** at `0x20008a48` (default 0). Writes accept any word but keep only the low byte: 256 stores 0.

The only bit that reaches the LCD is **bit 1**, as `510E` bit 1: the AC-charge page's (p21) `According to SOC/Volt` checkbox. Bits 2-3 of ACChargeType and bits 0 and 4-7 reach no VP. So the LCD offers a single "by SOC/voltage" switch, while the Modbus PDF has a 0-3 enumeration in which value 1 (bit 1 alone) means "by time". Re-checked 2026-12 by seeding each bit of `0x20008a48` and re-running the settings filler: only bit 1 changes any VP (`510E` bit 1).

The 18kPV manual doesn't settle it. The 18kPV manual p.47 figure (Charge page) shows the same `According to SOC/Volt` checkbox next to `AC charge`, with no text for it. The Monitor Center chapter (18kPV manual p.56) offers "AC Charge Based On (SOC/Volt/Time)", but that is the web portal, not this register. So LCD and 18kPV manual agree on a checkbox, and the Modbus PDF says value 1 means by time.

**Traced 2026-12 (static), which settles it.** Both directions of the LCD link are proven. The settings filler (`sub_08035600`) puts bit 1 into `510E` bit 1. The apply (`sub_08038018` @`0x0803851e`-`0x08038534`, AC-charge group = bit 4) writes the byte back as `(old & 0xF1) | (shadow & 2)`: ticking the box stores ACChargeType = 1, clearing it stores 0, and either way it clears bits 2-3. The ARM's AC-charge evaluator `sub_0800fe50` extracts the full value (`ubfx #1,#3` @`0x08010036` / `0x0801005e`) and only ever tests `== 1`:

- **SOC mode** (HR 179 b9 `ACChgOperatingMode` = 0, `0x200089b7` bit 1 clear): the start flag `0x20009acc` sets when SOC (`0x20009b04`) falls below HR 160 `ACChgStartSOC` (`0x20008a49`) if the value is 1, and below HR 67 `ACChgSOCLimit` (`0x2000890b`) otherwise. It clears when SOC reaches HR 67 (`0x080100a0`-`0x080100c8`).
- **Voltage mode** (HR 179 b9 = 1): the flag `0x20000066` sets when the battery voltage (`0x200099de`) falls to HR 158 `ACChgStartVolt` (`0x20008a4a`) if the value is 1, and to HR 159 `ACChgEndVolt` − 2.0 V otherwise. It clears at HR 159 (`0x080100f6`-`0x08010182`).

So on the 18kPV, value 1 means "start AC charging from the SOC/voltage start threshold", which is what the LCD and the manual's label say. Value 0 charges whenever the battery is below the stop limit. The Modbus PDF's "1 = by time" is set aside ([provenance.md](provenance.md#confidence-scale)): **high**, 18kPV-traced. Values 2-7 can only arrive over Modbus. The evaluator treats them like 0, and the LCD shows only bit 1 of them. This evaluator doesn't read the time windows itself; where those gate AC charge is not traced here.

**Bits 4-5, 6 and 7** reach no VP. The 18kPV LCD's charge and discharge pages have an `Operating Mode: Use SOC % / Use Bat V` selector (18kPV manual p.47, p.48), which sounds like DischgCtrlType, but it's VP `510E` bit 0, and seeding HR 120 doesn't move it. So it's served from some other setting, and these bits stay **low** on the 18kPV (searched the 18kPV manual for generator charge type, on-grid EOD type and half-hour AC charge: nothing).

### Never used on the 12000XP (2026-12)

Bit 0 (`HalfHourACChrStartEn`) now rates **n/a (unused)** on the 12000XP under the [never used](provenance.md#never-used-fields-owner-decision-2026-12) rule. No ARM reader extracts it (above), and flipping it from the boot word `0x0090` moves no byte. Sweep: each value written on its own fresh boot of ceaa-07xx, then DSP config blocks 0-11 built and compared over the full 64-byte frame, residue offsets included; control HR 21 bit 1 moves block 0 `0x2c` in the same run. In the same sweep, bit 6 moved block 0 `0x19`, so bit 6 is live and keeps its rating.

### Terminology / discrepancies

- **ACChargeType 4/5 (`Battery Volt and Time`, `Battery SOC and Time`)** exist on the 12000XP HMI and in the 12000XP manual but **not in the Modbus PDF** (which stops at 3). A downstream enum should carry 0-5.
- **DischgCtrlType 2 ("both")** is Modbus-PDF-only; the 12000XP offers two options and rewrites 2 at boot.
- HMI/12000XP manual `Use Vol` / `Use SOC` = Modbus PDF "according to voltage / SOC". The 12000XP manual's Charge p2 says `According to Bat Voltage`; the HMI string is `According to Bat Volt`.
- OnGridEODType (bit 6) has no visible control on the 12000XP; the panel ties the On-Grid EOD threshold to Discharge Control.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 120 (stSysEnable):** [`test_dsp_config.c`](../../../tests/test_dsp_config.c) sets `HR_SYS_ENABLE` into the config push. Its **ACChargeType** field is exercised as the AC-charge gate (config +0x33) by [`test_timewindow.py`](../../../tests/test_timewindow.py) / [`timewindow_contract.py`](../../../tests/timewindow_contract.py) `acchg`.
- **DSP config-push (T10/T25):** SysEnable is pushed to config-frame **block 0 @0x19** as `value & 0xFE` (bit0 cleared; high byte of DSP `0xAD83`). Routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`); the mask is locked in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md).
- **DischgCtrlType (bits 4-5):** selects the discharge-control gate mode. The **by-voltage** gate (`sub_0801ed28`, latched hysteresis on battery voltage vs `settings+0x46/+0x48`) is reverse-engineered + reproduced in [`test_dischg_gate.py`](../../../tests/test_dischg_gate.py) / [`dischg_gate_contract.py`](../../../tests/dischg_gate_contract.py) (factory oracle) and ours' [`test_dischg_gate.c`](../../../tests/test_dischg_gate.c) (`inv_dischg_volt_gate`); see [`docs/41`](../../41-charge-discharge-schedule-gates.md). The by-SOC mode depends on the battery-limit struct (T11).
- **Flash persistence (T03):** HR 120 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 120 bit 0 | stSysEnable.HalfHourACChrStartEn | u16 `0x200063df` raw | `144` | silent |
| HR 120 bits 1-3 | stSysEnable.ACChargeType | u16 `0x200063df` raw | `144` | p.44 setting 14: AC charge by voltage, SOC or start/end times; code values not given |
| HR 120 bits 4-5 | stSysEnable.DischgCtrlType | u16 `0x200063df` raw | `144` | p.42 setting 10 `TEOd` discharge control by voltage or SOC |
| HR 120 bit 6 | stSysEnable.OnGridEODType | u16 `0x200063df` raw | `144` | silent |
| HR 120 bit 7 | stSysEnable.GenChargeType | u16 `0x200063df` raw | `144` | p.47 setting 25 generator charge control `VOL` or `SOC`, default VOL (emulated code default has the bit set) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 120 bits 1-3 | stSysEnable.ACChargeType | setting 14 (`AcCh`: bits 1-3 as a number show 0 `dIS`, 1 `TIME`, 2 `VOL`, 3 `SOC`, 4 `VOL-TIME` (`U-T`), 5 `SOC-TIME` (`S-T`); 6 and 7 show `TIME`) |
| HR 120 bits 4-5 | stSysEnable.DischgCtrlType | setting 10 (`TEOd`: bit 4 clear shows `VOL`, set shows `SOC`; bit 5 changes nothing) |
| HR 120 bit 7 | stSysEnable.GenChargeType | setting 25 (`GENC`: bit 7 clear shows `VOL`, set shows `SOC`) |
