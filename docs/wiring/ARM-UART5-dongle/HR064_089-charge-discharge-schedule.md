# HR 64-89 — charge/discharge schedule

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

Three parallel features, each = **PowerCMD % + SOCLimit % + three time windows**
(each window = start/end, packed `low=hour(0-23)`, `high=minute(0-59)`):

| feature | power | SOC | windows (start/end ×3) |
|---|---|---|---|
| AC-charge | 66 | 67 | 68-69, 70-71, 72-73 |
| Charge-priority | 74 | 75 | 76-77, 78-79, 80-81 |
| Forced-discharge | 82 | 83 | 84-85, 86-87, 88-89 |

(HR 64/65 are the general Charge/DischgPowerPercentCMD.)

**On the 12000XP (ceaa-07xx) only HR 64-66, 68-73 and 75 are served**; HR 67, 74 and
76-89 read a constant 0 (getter `reads=[]`) and reject writes — so the
charge-priority and forced-discharge schedules are **absent** on this image, not
merely untraced. **Correction (2026-12 provenance pass):** HR 75 serves bits 16-23 of the word at
`0x2000cdd4` (boot 101), which the HMI renders as Settings › Application p2
`PVChg First Stop SOC` (the low half-word is HR 201 `PVChg First Stop Volt`; see
[`HR199_255`](HR199_255-beyond-spec.md)). It is not the Charge p1 `System Charge
SOC Limit` (that is HR 227). PV-charge-first is the PDF's charge-priority
("ChgFirst") mode, so the PDF name fits; see Provenance below.

## Side-effects of writing

**Persisted to config flash.** The three features' "active now" verdicts are
computed ARM-side by one combined evaluator (`sub_0801ed28`, decoded on the
**05-series** image; the committed 07 image's AC-charge window evaluator is
`0x08034590`), landing in three bytes **`0x2000aa5f/60/61`** (05-image addresses;
AC-charge / charge-priority / forced-discharge), gated by a master-enable + the
HR 120 mode bits + the window +
SOC/limit/status — see [`docs/41`](../../41-charge-discharge-schedule-gates.md).
**Note the division of labour:** for **AC-charge**, the ARM **pushes the window
times to the DSP** (config block 4, see below) and the DSP time-gates them; the ARM
verdict byte `0xaa5f` in isolation reflects the feature-enable, not the window.
Contrast **AC-First** (HR 152-157), which the ARM evaluates itself and surfaces at
IR 126 bit 8 ([`docs/25`](../../25-modbus-register-spaces.md)). Higher-resolution
`0.1%` power variants live at HR 138-143.

## Where these reach the Control DSP (ARM→USART3 config push)

Traced register-exact through the ARM config builder in `ceaa-07xx_vE_260214.bin` — full chain
in [`docs/wiring/ARM-USART3-DSP/field-provenance.md`](../../wiring/ARM-USART3-DSP/field-provenance.md):

| field | pushed to DSP? | path |
|---|---|---|
| **AC-charge windows** HR 68/69/70/71/72/73 | **yes** | → slot-committers `sub_08022fde`/`sub_08023044` → slot records `0x2000a370…a37a` → **DSP config block 4 `0x17…0x21`** |
| AC-charge **power/SOC** HR 66/67 | **unresolved** | not in the `fn_ceaa` settings struct; no committer reads it (static trace blind) |
| **Charge-priority** HR 74–81 | **unresolved** | whole feature absent from the settings struct / committer reads |
| **Forced-discharge** HR 82–89 | **unresolved** | whole feature absent from the settings struct / committer reads |

So it is the ARM that **pushes** the AC-charge window times into the per-block
snapshot (not a DSP "pull"), gated by the feature-enable bits in `0x2000a7a4`. The
parallel **AC-First** windows (HR 152–157) reach **block 5 `0x17…0x21`** the same way.
"Unresolved" means the static method cannot see it (register-indexed storage outside
the canonical struct) — **not** that it is confirmed absent; a live USART3 capture
would settle it.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 64 | ChargePowerPercentCMD | charge power percent | % | 1 | 0 | no | low | no | medium (served, write range 0-100 matches PDF; no LCD field, manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 65 | DischgPowerPercentCMD | discharge power percent | % | 1 | 0 | no | low | no | medium (served, write range 0-100 matches PDF; no LCD field, manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 66 | ACChgPowerCMD | AC-charge power percent | % | 1 | 0 | no | low | yes | high (name: PDF + LCD `AC charge power(kW)` + manual p.47 agree; unit is **0.1 kW** on 18kPV, not the PDF's %, see 18kPV) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 67 | ACChgSOCLimit | AC-charge SOC limit (not served) | % | 1 | 0 | no | low | yes | very high (PDF + LCD `Stop AC charge SOC(%)` + manual p.47) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 68 lo | ACChgStartHour | AC charge P1 start hour | h | 1 | 0 | yes | very high | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | HMI trace |
| HR 68 hi | ACChgStartMinute | AC charge P1 start minute | min | 1 | 0 | yes | very high | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | HMI trace |
| HR 69 lo | ACChgEndHour | AC charge P1 end hour | h | 1 | 0 | no | medium | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 69 hi | ACChgEndMinute | AC charge P1 end minute | min | 1 | 0 | no | medium | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 70 lo | ACChgStartHour1 | AC charge P2 start hour | h | 1 | 0 | yes | very high | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | HMI trace |
| HR 70 hi | ACChgStartMinute1 | AC charge P2 start minute | min | 1 | 0 | yes | very high | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | HMI trace |
| HR 71 lo | ACChgEndHour1 | AC charge P2 end hour | h | 1 | 0 | no | medium | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 71 hi | ACChgEndMinute1 | AC charge P2 end minute | min | 1 | 0 | no | medium | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 72 lo | ACChgStartHour2 | AC charge P3 start hour | h | 1 | 0 | yes | very high | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | HMI trace |
| HR 72 hi | ACChgStartMinute2 | AC charge P3 start minute | min | 1 | 0 | yes | very high | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | HMI trace |
| HR 73 lo | ACChgEndHour2 | AC charge P3 end hour | h | 1 | 0 | no | medium | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 73 hi | ACChgEndMinute2 | AC charge P3 end minute | min | 1 | 0 | no | medium | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.47; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 74 | ChgFirstPowerCMD | charge-priority power percent (not served) | % | 1 | 0 | no | low | yes | high (name: PDF + LCD `Charge first power(kW)` + manual p.48 agree; unit **0.1 kW**, not %, see 18kPV) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 75 | ChgFirstSOCLimit | PV-charge-first stop SOC (HMI `PVChg First Stop SOC`); 101 = disabled | % | 1 | 0 | no | medium (HMI render + PDF name; manual silent) | yes | very high (PDF + LCD `Stop charge first SOC(%)` + manual p.48) | HMI trace |
| HR 76-81 | ChgFirstStart/End{Hour,Minute}{,1,2} | charge-priority windows (not served) | h / min | 1 | 0 | no | low | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.48; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 82 | ForcedDischgPowerCMD | forced-discharge power percent (not served) | % | 1 | 0 | no | low | yes | high (name: PDF + LCD `Discharge power(kW)` + manual p.48/58 agree; unit **0.1 kW**, not %, see 18kPV) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 83 | ForcedDischgSOCLimit | forced-discharge SOC limit (not served) | % | 1 | 0 | no | low | yes | very high (PDF + LCD `Stop discharge SOC(%)` + manual p.48/58) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 84-89 | ForcedDischgStart/End{Hour,Minute}{,1,2} | forced-discharge windows (not served) | h / min | 1 | 0 | no | low | yes | very high (PDF + LCD Time 1-3 field + 18kPV manual p.48/58; LCD-upload round-trip proven) | EG4-18KPV-12LV-Modbus-Protocol.pdf |

Packing for every window register (68-73, and per the PDF 76-81 / 84-89): **low byte = hour, high byte = minute** — render-proven on HR 68 (see below).

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ChargePowerPercentCMD / DischgPowerPercentCMD / ACChgPowerCMD (HR 64-66) | name | names as in the field column, % 0-100 (protocol p.18); 0.1 % twins at HR 138-140 (p.23) | no Settings field reads `0x2000cd5e/5f/60` (only config load, getter, setter) | not on the LCD (§14.7) nor in the portal list (§16.3, p.68) | low |
|  | unit / range | %, 0-100 | — (served as raw bytes, boot 100) | — | low (factory write check accepts 0-100, rejects 101 — black-box, agrees with PDF) |
| ACChgSOCLimit (HR 67) | all | %, 0-100 (p.18) | — | — | low: **reads constant 0 on ceaa-07xx** (`reads=[]`), writes rejected (exception 2) |
| ACChgStart (HR 68) | name | `ACChgStartHour` + `ACChgStartMinute`, AC charge window 1 start (p.18) | `P1 Start:` under `AC Charge Time:`, Settings › Charge p2/4, shown when *AC Chg Based On* is a time mode (1, 4, 5) | "AC Chg Based On: According to time", three periods, 00:00-23:59 (p.56, Fig 14.23); "AC Charge Start Time (1-3)" in the portal list (p.68) | very high |
|  | packing / unit | hour 0-23, minute 0-59 (two sub-fields of one register; byte order not stated) | seeded `0x0001` → `01:00`, `0x0501` → `01:05`: **low byte = hour, high byte = minute**, `HH:MM` | `HH:MM`, 00:00-23:59 | very high |
| ACChgEnd (HR 69) | name | `ACChgEndHour/Minute` (p.18) | `End:` next to `P1 Start:` — editor `sub_08008b30` reads `0x2000c898` (= HR 69's RAM) with the same lo/hi split; **not rendered** (any non-zero End value makes the emulated draw blank — harness gap) | "AC Charge End Time (1-3)" (p.69); window end on p.56 | medium |
|  | unit | hour / minute | `HH:MM` (static) | 00:00-23:59 | medium |
| ACChgStart1 (HR 70) | name / unit | `ACChgStartHour1/Minute1` (p.18) | `P2 Start:` — seeded `0x0303` → `03:03` | period 2 (p.56) | very high |
| ACChgEnd1 (HR 71) | name / unit | `ACChgEndHour1/Minute1` (p.18) | P2 `End:` — editor `sub_08008b90` reads `0x2000c89c`; not rendered (as HR 69) | period 2 end (p.56, p.69) | medium |
| ACChgStart2 (HR 72) | name / unit | `ACChgStartHour2/Minute2` (p.18) | `P3 Start:` — seeded `0x0505` → `05:05` | period 3 (p.56) | very high |
| ACChgEnd2 (HR 73) | name / unit | `ACChgEndHour2/Minute2` (p.18) | P3 `End:` — editor `sub_08008be4` reads `0x2000c8a0`; not rendered (as HR 69) | period 3 end (p.56, p.69) | medium |
| ChgFirstPowerCMD (HR 74) | all | %, 0-100 (p.18) | — | not on the LCD | low: **reads constant 0 on ceaa-07xx**, writes rejected |
| ChgFirstSOCLimit (HR 75) | name | charge-priority SOC limit, % 0-100 (p.18) | getter serves `(word@0x2000cdd4 >> 16) & 0xff`, boot **101**; its sibling low half-word (HR 201, boot 595) and the HMI editors `sub_08009b80/ba8` (volt, 40.0-59.5 V) and `sub_08009bd8/c04` (SOC, max 101) form a *System Charge Volt/SOC Limit* pair. The **Charge p1 field renders the other copy** (`0x2000cddc` = HR 228/227): seeding both, p1 showed the cddc values. The cdd4 word is rendered on **Application p2**: seeding `0x2000cdd4 = (88<<16)\|567` showed `PVChg First Stop Volt:56.7V`, `PVChg First Stop SOC: 88%` (hr-new render, see HR199_255) | p1 "System Charge SOC Limit" is not in the manual (older revision; listed only as 07-series feature #6 Quick Charge in docs/11) | **medium** (HMI + PDF agree; manual silent) |
|  | range | 0-100 | editor max 101 | — | conflict: factory accepts 101 and rejects 0 (T24 sweep) — consistent with a 1-101 % SOC-limit byte, not the PDF's 0-100 |
| ChgFirst windows (HR 76-81), ForcedDischg* (HR 82-89) | all | names/units as in the summary (p.18-19) | — | not on the LCD (the 12000XP has no charge-priority / forced-discharge menu) | low: **read constant 0 on ceaa-07xx**; writes rejected (82/83 exception 2) or not stored |

#### Charge p2 layout per *AC Chg Based On* (HR 120 bits 1-3) — the selector for these windows

| value | HMI option text (rendered) | manual option (p.55) | PDF (HR 120 `ACChargeType`, p.21) | sub-fields drawn (rendered) |
|---|---|---|---|---|
| 0 | `Disable` | Disable (default) | 0 disable | AC Charge Battery Current only |
| 1 | `According to time` | According to Time | 1 according to time | + `AC Charge Time:` P1-P3 Start/End (HR 68-73) |
| 2 | `According to Bat Volt` | According to Bat Voltage | 2 according to voltage | + `AC Charge Battery Voltage:` Start/End (HR 158/159) |
| 3 | not rendered (emulated draw went blank twice) | According to Bat SOC | 3 according to SOC | (manual: SOC Start/End, HR 160/161) |
| 4 | `Battery Volt and Time` | Battery Volt and Time | **absent** | P1-P3 windows + Voltage Start/End |
| 5 | `Battery SOC  and Time` | Battery SOC and Time | **absent** | P1-P3 windows + `AC Charge Battery SOC :` Start/End |
| 6+ | `-` (out of table) | — | — | windows only |

Rating of the enum: values 0, 1, 2, 4, 5 **very high/high** (rendered text = manual list; 4/5 are 12000XP extensions not in the PDF's 0-3), value 3 **medium** (PDF + manual, render not obtained). This belongs to [HR120-SysEnable](HR120-SysEnable.md); recorded here because it gates the windows. Sub-field ⇄ register links proven in the same renders: `AC Charge Battery Current` = HR 168 (`0x2000c8ec`, 0.1 A RAM, shown whole A: 456 → `45A`), Voltage Start/End = HR 158/159 (`0x2000c8ee/f0`: 451/553 → `45.1V`/`55.3V`), SOC Start/End = HR 160/161 (`0x2000c8f2/f3`: 17/93 → `17%`/`93%`) — see [HR158_161](HR158_161-ACChg-V-SOC-thresholds.md).

### Trace evidence

- **Modbus end:** holding getter `sub_0801d48c` — HR 64/65/66 → bytes `0x2000cd5e/5f/60` (raw); HR 68-73 → half-words `0x2000c896…c8a0` (settings `+0x3a…+0x44`, raw); HR 75 → `ldr [0x2000cd5c+0x78]; lsr #16; and #0xff`; HR 67, 74, 76-89 → no RAM read (constant 0).
- **HMI end:** per-field editors `sub_08008b04` (P1 Start, `0x2000c896`), `sub_08008b30` (P1 End, `c898`), `sub_08008b60` (P2 Start, `c89a`), `sub_08008b90` (P2 End, `c89c`), `sub_08008bb8` (P3 Start, `c89e`), `sub_08008be4` (P3 End, `c8a0`) each split the half-word into `uxtb` (first argument = hour) and `>> 8` (minute). No HMI code touches `0x2000cd5e-60`.
- **Render checks** (seed → Settings › Charge p2/4, keys `PA11,PC9,PA11,PA8,PA8,PA11,PA8`): HR 120 = `0x92` + HR 68 = `0x0001` → `P1 Start: 01:00`; `0x0501` → `01:05`; HR 70 = `0x0303` → `P2 Start: 03:03`; HR 72 = `0x0505` → `P3 Start: 05:05`. HR 120 = `0x90|(m<<1)` for m = 0…6 gives the option texts in the table above. Charge p1: seeding `0x2000cdd4 = 0x4d021f` (HR 75 = 77) and `0x2000cddc = 0x580209` showed `System Charge Volt Limit: 52.1V`, `SOC Limit: 88%` — the cddc copy, not HR 75's.
- **Harness gap:** any non-zero value in an *End* half-word (HR 69/71/73), or several non-zero windows together, and mode 3, blank the emulated screen; the Gen Charge Time page draws `23:59` fine, so this is an emulation artefact, not factory behaviour.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Method:
> [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence),
> [`docs/49`](../../49-18kpv-dwin-hmi.md). Manual: *EG4 18kPV-12LV* user manual,
> printed p.47 (AC charge), p.48 (Charge first (PV), Discharge setting), p.58
> (forced discharge power / stop SOC).

**Unlike the 12000XP, the 18kPV serves all 26 registers**, and the LCD
edits all three features: AC charge, charge-first (PV), and forced discharge.

| reg | settings RAM (bank `sub_0803ab14`) | VP (shadow `0x200079ec`, filler `sub_08035600`) | LCD page › label | LCD entry format |
|---|---|---|---|---|
| 64 / 65 | `0x20008908` / `0x20008909` (byte) | — | not on the LCD | — |
| 66 | `0x2000890a` | `511E` hi | p21 *Charge* › `AC charge power(kW)` | 2.1 digits |
| 67 | `0x2000890b` | `511E` lo | p21 › `Stop AC charge SOC(%)` | 3.0 |
| 68-73 | `0x2000890c…0x20008917` (lo/hi pairs) | `511F`-`5124` (hi = hour, lo = minute) | p21 › `Time 1-3` start/end | 2.0 + 2.0 |
| 74 | `0x20008966` | `5126` hi | p26 *Charge first(PV)* › `Charge first power(kW)` (enable toggle `5125`) | 2.1 |
| 75 | `0x20008967` | `5126` lo | p26 › `Stop charge first SOC(%)` | 3.0 |
| 76-81 | `0x20008968…0x20008973` | `5127`-`512C` | p26 › `Time 1-3` | 2.0 + 2.0 |
| 82 | `0x20008974` | `5135` hi | p22 *Discharge* › `Forced discharge` › `Discharge power(kW)` (toggle `5134`) | 2.1 |
| 83 | `0x20008975` | `5135` lo | p22 › `Stop discharge SOC(%)` | 3.0 |
| 84-89 | `0x20008976…0x20008981` | `5136`-`513B` | p22 › `Time 1-3` | 2.0 + 2.0 |

A VP word's **high byte is the lower RAM address**. So for a window VP, hi =
the register's low byte = hour. That's the same packing as the 12000XP: **low byte = hour,
high byte = minute**.

**LCD → ARM (settings path, proven by emulation).** A touch entry
(`13_*.bin`, decoded by `tools/dgus.py touch`) uploads its VP with a DWIN `0x83`
frame. The ARM RX parser `sub_0803a152` stores any VP ≥ `5100` into the shadow.
The page's *Set* key writes VP `517E` = bit mask (bit 4 = AC-charge group), and that
arms flag `0x20009a8e`. The following `517F` upload runs the apply `sub_08038018`,
which byte-copies the shadow into the settings struct. Uploading
07:30-08:45 / 16:00-23:59 / 01:05-02:12 and then Set gave HR 68-73 =
`0x1e07 0x2d08 0x0010 0x3b17 0x0501 0x0c02`.

**Dongle write validation (`sub_0801c704`, emulated func 06).** Every accepted write
sets the config-dirty flag `0x20009a1c`.

| reg | accepted | refused (exception) |
|---|---|---|
| 64, 65, 75, 83 | 0-100 | 101 |
| 67 | > byte `[0x200089ec+0x5d]` (boot-clamped to ≥ 5, so 6) and ≤ 100 | 5, 101 |
| 66 | ≤ cap byte `0x20009b43` (rated 0.1 kW, derived from `0x20009b42`) | cap + 1 |
| 74, 82 | ≤ u32 `[0x200098bc]` / 1000 (written by `sub_08017d54`) | cap + 1 |
| windows | hour ≤ 23 and minute ≤ 59 | hour ≥ 24 or minute ≥ 60 |

HR 75 is a model difference. The 12000XP accepts 101 (its *disabled* sentinel, T24) and rejects 0. The 18kPV accepts 0-100 and **refuses 101**, which matches the PDF.

The caps are derived at boot by the settings sanitizer `sub_08017d54` from the
model code, the top 3 bits of HR 0 (settings byte `0x200088ec`). The cold
emulator doesn't reach it, so `tools/trace18k.py` sets the model code and runs
the sanitizer itself. With model 6 (12.0 kW: the only code that matches the
manual's 12000 W rated output), `trace18k.py hr 64 90 --writes` gives
HR 66/74/82 `0..120`, HR 67 `6..100`, and the windows `lo ≤ 23, hi ≤ 59`. With model 0 (5.0 kW) HR 66 is `0..50`.

**Unit of HR 66 / 74 / 82: 0.1 kW, not %.** The LCD shows the same byte as `kW`
with one decimal, the manual names it "power (kW)", and the write cap is
the rated power in 0.1 kW. After a write the firmware converts it to percent of rated with
`sub_080364f8` (code 6: `(v·100 + 60) / 120`; 50 → 42 %, 120 → 100 %) and stores
the result at `0x20000070` / `71` / `72` for the control path. The PDF's "%"
describes that internal value, not the register. This is a resolved PDF
discrepancy for the 18kPV, not an open conflict.

Rated power by model code (top 3 bits of HR 0 = byte `0x200088ec`; `sub_08017d54`, emulated for every code), 0.1 kW: 0→50, 1→76,
2→80, 3→114, 4→100, 5→96, 6→120, 7→70.

### Terminology / discrepancies

- PDF `ACChgStart/End…` vs HMI `P1/P2/P3 Start/End` under `AC Charge Time:` vs manual "time period 1-3" — PDF index 0/1/2 suffix (none, `1`, `2`) = HMI P1/P2/P3.
- HMI `According to Bat Volt` vs manual "According to Bat Voltage"; HMI `Battery SOC  and Time` (double space) vs manual "Battery SOC and Time".
- **HR 75:** PDF `ChgFirstSOCLimit` (charge-priority SOC limit, 0-100) vs HMI `PVChg First Stop SOC` (Application p2, editor max 101 = disabled sentinel). Same meaning, different wording and range; not in the manual (older revision). Not the Charge p1 `System Charge SOC Limit` (HR 227).
- Manual §14.7 (p.55) still shows `Lead-Acid Floating Voltage` on Charge p1 and no System Charge limits, page count "x / 3" — the factory 07 image has 4 Charge pages; the manual predates it.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Writability + DSP push (HR 64-73):** [`test_dsp_push.py`](../../../tests/test_dsp_push.py) / [`dsppush_contract.py`](../../../tests/dsppush_contract.py) — `WRITABLE_64_89`/`INERT_64_89` pin which registers store, and `DSP_PUSH` pins that HR 68-73 (AC-charge windows) push to config block 4 while HR 66 (power) is stored but not pushed.
- **AC-charge windows vs RTC (HR 68-73):** [`test_timewindow.py`](../../../tests/test_timewindow.py) / [`timewindow_contract.py`](../../../tests/timewindow_contract.py) `acchg` — the factory evaluator profile (`0x08034590`) runs on the committed `ceaa-07xx_vE_260214.bin`, where these tests **pass** (`test_acchg_factory_*`); they skip cleanly on images that lack it, e.g. the older 05-series image (see [`docs/41`](../../41-charge-discharge-schedule-gates.md), [`docs/39`](../../39-parity-roadmap.md) T15).
- **HR 67 + HR 74-89:** contract-asserted **inert** in the factory image (a dongle write does not store) — see `INERT_64_89`.
- **Write validation (HR 66, T04):** [`test_settings_validate.py`](../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../tests/settings_contract.py) — in-range `50` accepted, `101` (> max 100) rejected with Modbus exception 3 (not clamped, not stored); host [`test_settings_validate.c`](../../../tests/test_settings_validate.c).
- **Flash persistence (T03):** HR 64-66, 68-73 and 75 are pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trip **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)). (HR 67 and 74/76-89 are inert/not pinned — see above.)
