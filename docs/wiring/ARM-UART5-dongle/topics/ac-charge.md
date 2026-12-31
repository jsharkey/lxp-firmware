# AC charging

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 18kPV HR 126-131, 158-160; 6000XP HR 126-131, 158, 160-161; XR 60 HR 126-131, 158-161.

**Also on this subject:**

- [function-switches](function-switches.md): HR 21 b7 AC charging; HR 120 b0 Half-hour AC-charge start enable; HR 120 b1-3 AC charge based on
- [function-switches-2](function-switches-2.md): HR 179 b9 AC charge control by

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 126 | OptimalChg_DisChg.Time0-Time7 | Half-hour marks, 00:00-04:00 | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. **12000XP:** 1 allows AC charging in that half hour; 0, 2 and 3 do nothing. Used only while HR 120 bits 1-3 aren't 0, so when AC charging goes by time. **18kPV:** Mark 1 = AC charge, 2 = charge first, 3 = forced discharge in that half hour, each only while its switch is on (HR 21 bit 7, 11, 10). AC charge also needs HR 120 bits 1-3 other than 1. **6000XP:** 1 allows AC charging in that half hour; 0, 2 and 3 do nothing. Used only while HR 120 bits 1-3 aren't 0, so when AC charging goes by time. **XR 60:** Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | Half-hour marks, 04:00-08:00 | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. **12000XP:** As HR 126. **18kPV:** Mark 1 = AC charge, 2 = charge first, 3 = forced discharge in that half hour, each only while its switch is on (HR 21 bit 7, 11, 10). AC charge also needs HR 120 bits 1-3 other than 1. **6000XP:** As HR 126. **XR 60:** Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | Half-hour marks, 08:00-12:00 | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. **12000XP:** As HR 126. **18kPV:** Mark 1 = AC charge, 2 = charge first, 3 = forced discharge in that half hour, each only while its switch is on (HR 21 bit 7, 11, 10). AC charge also needs HR 120 bits 1-3 other than 1. **6000XP:** As HR 126. **XR 60:** Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | Half-hour marks, 12:00-16:00 | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. **12000XP:** As HR 126. **18kPV:** Mark 1 = AC charge, 2 = charge first, 3 = forced discharge in that half hour, each only while its switch is on (HR 21 bit 7, 11, 10). AC charge also needs HR 120 bits 1-3 other than 1. **6000XP:** As HR 126. **XR 60:** Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | Half-hour marks, 16:00-20:00 | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. **12000XP:** As HR 126. **18kPV:** Mark 1 = AC charge, 2 = charge first, 3 = forced discharge in that half hour, each only while its switch is on (HR 21 bit 7, 11, 10). AC charge also needs HR 120 bits 1-3 other than 1. **6000XP:** As HR 126. **XR 60:** Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | Half-hour marks, 20:00-00:00 | Two bits for each half hour, the earliest in the lowest bits: 0 none, 1 charge, 2 discharge, by the Modbus PDF. **12000XP:** As HR 126. **18kPV:** Mark 1 = AC charge, 2 = charge first, 3 = forced discharge in that half hour, each only while its switch is on (HR 21 bit 7, 11, 10). AC charge also needs HR 120 bits 1-3 other than 1. **6000XP:** As HR 126. **XR 60:** Only mark 1 acts: AC charging in that half hour, if HR 21 bit 7 is on and HR 120 bits 1-3 aren't 1. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 158 | ACChgStartVolt | AC charge start voltage | Charging from the grid starts at or below this battery voltage, when it goes by voltage. **18kPV:** Used only when HR 120 bit 1 is set and HR 179 bit 9 selects voltage. **GridBOSS:** Raised to 385 or more at every start. | HMI trace |
| HR 159 | ACChgEndVolt | AC charge end voltage | Charging from the grid stops at this battery voltage, when it goes by voltage. | HMI trace |
| HR 160 | ACChgStartSOC | AC charge start SOC | Charging from the grid starts at or below this SOC, when it goes by SOC. **18kPV:** Used only when HR 120 bit 1 is set and HR 179 bit 9 selects SOC. The stop SOC is HR 67. **XR 60:** The stop SOC is HR 67. | HMI trace |
| HR 161 | ACChgEndSOC | AC charge end SOC | Charging from the grid stops at this SOC, when it goes by SOC. **18kPV/XR 60/GridBOSS:** Not served. | HMI trace |

<!-- End of the generated part. -->

## Behavior

### HR 158-161 — AC-charge start/end thresholds (battery voltage / SOC)

- **Same units on every model:** 0.1 V for HR 158/159, whole % for HR 160/161.
- **Charging starts at or below the start value and stops at the end value.** The voltage pair or the SOC pair applies,
  depending on the charge mode: **AC Chg Based On** (HR 120 bits 1-3, `ACChgType`; [`function-switches`](function-switches.md)) on the
  12000XP, HR 120 bit 1 with HR 179 bit 9 on the 18kPV.
- **HR 161 isn't served on the 18kPV.** Its stop SOC is HR 67. After a stop by HR 67 it waits 300 s before it charges again ([Q145](../../../31-factory-quirks.md)).
- **Start and end limit each other:** a start value can't exceed its end value, so write each pair in the
  [right order](../write-order.md).
- **Ranges and boot values differ on the 18kPV.** The 12000XP and 6000XP share the same defaults.

### HR 126-131 — OptimalChg_DisChg (48-slot time table)

- **48 slots of 2 bits:** each half-hour of the day has a mark, **0 no action, 1 charging, 2 discharging** (default 0), per the
  Modbus PDF. Slot *k* covers minutes `[30·k, 30·k+30)`.
- **Packing:** 8 slots per register, least-significant first. `Time<k>` is bits `2·(k mod 8)` and `+1` of HR `126 + k div 8`,
  so `Time0` is bits 0-1 of HR 126 and `Time7` bits 14-15. Publish 48 enum sub-fields if you need the slots.
- **All four models store it and read it back.** The XR 60 acts on mark 1 only: AC charge in that half hour. Whether the others act
  on it isn't settled ([12000XP](#conflicts-hr-126-131); the 6000XP consumer isn't traced). On the 18kPV they work ([below](#hr-126-131--optimalchg_dischg-48-slot-time-table-2)).
- **The "126 trap":** HR 126 is this table, while **IR 126 is an unrelated status word** (generator energy / AC-First active
  bit) in the other register space ([`docs/25`](../../../25-modbus-register-spaces.md)).

| reg | slots | time span |
|---|---|---|
| HR 126 | Time0-7 | 00:00-04:00 |
| HR 127 | Time8-15 | 04:00-08:00 |
| HR 128 | Time16-23 | 08:00-12:00 |
| HR 129 | Time24-31 | 12:00-16:00 |
| HR 130 | Time32-39 | 16:00-20:00 |
| HR 131 | Time40-47 | 20:00-00:00 |

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 126 | OptimalChg_DisChg.Time0-Time7 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 158 | ACChgStartVolt | V | 0.1 | 1 | yes | very high | HMI 384-570; manual 384-570; Modbus 384-570; follows HR 159; Monitor Center 384-570; EG4 Connect 385-520 (464) |
| HR 159 | ACChgEndVolt | V | 0.1 | 1 | yes | very high | HMI 480-590; manual 480-590; Modbus 480-590; follows HR 158; Monitor Center 480-590; EG4 Connect 480-590 (480) |
| HR 160 | ACChgStartSOC | % | 1 | 0 | yes | very high | HMI 1-90; manual 1-90; Modbus 1-90; follows HR 161; Monitor Center 1-90; EG4 Connect 0-90 (20) |
| HR 161 | ACChgEndSOC | % | 1 | 0 | yes | very high | HMI 20-100; manual 20-100; Modbus 20-100; follows HR 160; Monitor Center 20-101 (100) |

<!-- End of the generated part. -->

### HR 158-161 — AC-charge start/end thresholds (battery voltage / SOC)

> Firmware: `ceaa-07xx`.

The voltage pair is used when **AC Chg Based On** (HR 120 `stSysEnable` bits 1-3) selects a battery-voltage mode, the SOC pair
when it selects a SOC mode. The generator-charge thresholds in [`generator`](generator.md) are the
counterpart, with the same ranges and the same 46.4 V / 48.0 V / 20 % / 100 % defaults.

#### Where it lives

Main settings struct (`0x2000c85c`, config-flash slot 0). The HR getter (`sub_0801d48c`) serves all four as raw copies.

| reg | served from | settings offset | shown as (Settings › Charge p2/4) |
|---|---|---|---|
| HR 158 | u16 `0x2000c8ee` | `+0x92` | `AC Charge Battery Voltage:` › `Start:`, 0.1 V, in a voltage mode |
| HR 159 | u16 `0x2000c8f0` | `+0x94` | same row, `End:` |
| HR 160 | u8 `0x2000c8f2` | `+0x96` | `AC Charge Battery SOC :` › `Start:`, 1 %, in a SOC mode |
| HR 161 | u8 `0x2000c8f3` | `+0x97` | same row, `End:` |

Readers besides the HMI and the dongle: `sub_08012cd8`, `sub_08013808` (settings/DSP-push family), `sub_080246a0`,
`sub_08024ffc`, `sub_08034e14`. The charge-control consumers are not unwound here.

#### Writes and side-effects

- **HMI editor limits** are in the range column. The voltage step is 0.1 V.
- **Modbus write limits** are in [write-order.md](../write-order.md). HR 158 takes 384-570 with HR 159 = 590 (2026-12, emulated). The [`discharge-limits`](discharge-limits.md) T17 sweep notes that the
  write handler accepts HR 158-161 within the published spec ranges, but no boundary vectors are pinned in
  `wrsem_expected.py`.
- **Persistence** to the config flash (slot-0 offsets) is not pinned in `SETTINGS_MAP`.

#### Why these ratings

All four: HMI + 12000XP manual + Modbus PDF p.24 agree on name and unit, and the rows are rendered.

| field | basis |
|---|---|
| HR 158 | **very high:** manual p.56 (Fig 14.23), p.57 (Bat Volt and Time). **Range: high:** HMI and manual (p.56; p.68 §16.3) say 38.4-57 V; the Modbus PDF stops at 52.0 V |
| HR 159 | **very high,** range too: manual p.56, p.57; 48-59 V (p.56, p.68) as in the HMI and the Modbus PDF |
| HR 160 | **very high:** manual p.56, p.57 (SOC and Time). **Range: high:** HMI and manual p.68 say 1-90 %; the Modbus PDF starts at 0 |
| HR 161 | **very high,** range too: manual p.56; 20-100 % (p.68) as in the HMI and the Modbus PDF |

### HR 126-131 — OptimalChg_DisChg (48-slot time table)

#### Writes and side-effects (HR 126-131)

- **Served from:** six u16 in ARM RAM, `0x2000d814 + 2·(reg-126)`, next to the RTC calendar, raw.
- **Shown as:** nothing. No Settings code touches `0x2000d814`-`0x2000d81f`.
- **Writes:** `0x06`/`0x10` writes and `0x03` reads round-trip.
- **DSP push:** none. All-zero vs all-charge moves no byte of the 9 DSP config-push blocks, and the DSP never evaluates
  time windows ([clock.md](../../ARM-USART3-DSP/clock.md)).
- **Effect:** disputed. A static read finds mark 1 acting as an extra AC-charge window once `AC Chg Based On` (HR 120 bits
  1-3) is non-zero; a dynamic run saw no read of the table ([Conflicts](#conflicts-hr-126-131)).

#### Why these ratings (HR 126-131)

| field | basis |
|---|---|
| HR 126-131 | **medium:** run on the image + Modbus PDF p.21-22: mark 1 allows AC charging in its own half hour and no other, for all three battery types, while HR 120 bits 1-3 aren't 0. Marks 0, 2 and 3 do nothing. There is no HMI field, and the 12000XP manual has no half-hour schedule ([docs/76](../../../76-raising-confidence.md)) |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 126 | OptimalChg_DisChg.Time0-Time7 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 158 | ACChgStartVolt | V | 0.1 | 1 | yes | very high | manual 400-570; Modbus 400-570; follows HR 159; Monitor Center 400-570; EG4 Connect 385-520 (400) |
| HR 159 | ACChgEndVolt | V | 0.1 | 1 | yes | very high | manual 420-590; Modbus 420-590; follows HR 158; Monitor Center 420-590; EG4 Connect 480-590 (560) |
| HR 160 | ACChgStartSOC | % | 1 | 0 | yes | very high | manual 0-90; Modbus 0-90; follows HR 67; kept at boot 5-90; Monitor Center 0-100; EG4 Connect 0-90 (5) |
| HR 161 | ACChgEndSOC | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 158-161 — AC-charge start/end thresholds (battery voltage / SOC)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 158 162 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

| reg | served from | VP | shown as (AC-charge page, p21 and p29) |
|---|---|---|---|
| HR 158 | u16 `0x20008a4a` | `5152` (= reg) | `Start AC charge Volt (V)`, s16 2.1 |
| HR 159 | u16 `0x20008a14` | `5175` (= reg) | `Stop AC charge Volt (V)`, s16 2.1 |
| HR 160 | byte `0x20008a49` | `5143` high byte (= reg) | `Start AC charge SOC(%)`, u8 3.0 |

- **HR 161 (end SOC) isn't served:** it reads 0 and writes are refused. The LCD's `Stop AC charge SOC(%)` (p21 at 694,315) is
  VP `511E` low byte = **HR 67** (`0x2000890b`).
- **Writes:** with the defaults loaded, raw 400-540, 420-590 and 0-90. HR 158 stays 2.0 V below HR 159, so it reaches 570 once that is 590.
  HR 160 stops at 90 even with HR 67 = 100 (`tools/hr_write_order.py --model 18k seq 67=100 160 0 110`). The portal figures of manual v2.4.2
  (p.44, p.50) give 40-57 V, 42-59 V and 0-90 %.

#### Why these ratings (18kPV)

HR 158-160 are **very high:** LCD trace (same-RAM proof) + 18kPV manual with the same setting and unit + Modbus PDF. The manual
gives no ranges or defaults.

| field | 18kPV manual |
|---|---|
| HR 158 | p.47 charge-settings figure, label `Start AC charge Volt (V)`; p.56 (AC Charge Mode) "Start/Stop AC charge SOC (%)/Volt (V)" |
| HR 159 | p.47 text and figure, "Stop AC charge Volt (V)": the target battery voltage for grid charging; p.56 |
| HR 160 | p.47 figure label `Start AC charge SOC(%)`; p.56 |
| HR 161 | **n/a (not served):** constant 0, writes refused |

### HR 126-131 — OptimalChg_DisChg (48-slot time table)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 126 132 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** six u16 at `0x20008a3c`-`0x20008a47`, in register order.
- **Shown as:** nothing. No `51xx` settings VP reads them; the LCD's time-of-use pages use the HR 64-89 windows instead.
- **Writes:** any word.
- **What the marks do** (✅ `sub_0800fc70` unpacks them, `tools/settings18k.py arm`, all four values run):

  | mark | in that half hour | needs | code |
  |---|---|---|---|
  | 0 | nothing | — | — |
  | 1 | AC charge | HR 21 bit 7, and HR 120 bits 1-3 other than 1 | `sub_0800fe50` |
  | 2 | charge first | HR 21 bit 11 | `sub_0800f908` |
  | 3 | forced discharge | HR 21 bit 10 | `sub_0800f444` |

  They add to the normal time windows; the usual SOC and voltage limits still hold. The Modbus PDF's "2 = discharge" doesn't fit: discharge is 3.

#### Why these ratings (18kPV, HR 126-131)

| field | basis |
|---|---|
| HR 126-131 | **medium:** firmware trace + Modbus PDF on the slots and mark 1; the PDF has marks 2 and 3 wrong. No LCD field. The 18kPV manual's only schedule-like feature outside the LCD windows is the Monitor Center's time-of-use / weather-optimisation charge plan (p.52-53), which names no register or half-hour grid, so it can't be tied to these words |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 126 | OptimalChg_DisChg.Time0-Time7 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 158 | ACChgStartVolt | V | 0.1 | 1 | yes | very high | manual 354-520; Modbus 384-570; follows HR 159; EG4 Connect 385-520 (464) |
| HR 159 | ACChgEndVolt | V | 0.1 | 1 | yes | very high | manual 480-590; Modbus 480-590; follows HR 158; EG4 Connect 480-590 (480) |
| HR 160 | ACChgStartSOC | % | 1 | 0 | yes | very high | manual 1-90; Modbus 1-90; follows HR 161; EG4 Connect 0-90 (20) |
| HR 161 | ACChgEndSOC | % | 1 | 0 | yes | very high | manual 20-100; Modbus 20-100; follows HR 160 (100) |

<!-- End of the generated part. -->

### HR 158-161 — AC-charge start/end thresholds (battery voltage / SOC)

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

#### Where each register lives (6000XP)

| reg | served from | 6000XP manual p.44, setting 14 |
|---|---|---|
| HR 158 | u16 `0x2000643e` raw | AC charge start voltage 35.4-52 V |
| HR 159 | u16 `0x20006440` raw | AC charge end voltage 48-59 V |
| HR 160 | byte `0x20006442` raw | AC charge start SOC 1-90 % |
| HR 161 | byte `0x20006443` raw | AC charge end SOC 20-100 % |

**LCD trace** (seeded register RAM → setting 14, area 3 (battery); areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | shown | LCD trace |
|---|---|---|
| HR 158 | first value, AC charge by voltage | seeding 401 shows `40.1` (= register × 0.1 V) |
| HR 159 | second value, AC charge by voltage | seeding 567 shows `56.7` (= register × 0.1 V) |
| HR 160 | first value, AC charge by SOC | seeding 37 shows `37` |
| HR 161 | second value, AC charge by SOC | seeding 86 shows `86` |

**Writes** (`tools/write6k.py`):

- **HR 158** accepts 38.4 V up to HR 159 (at most 57.0 V). The [manual's range differs](#conflicts).
- **HR 159** accepts 48.0-59.0 V, the manual's range.
- **HR 160** accepts 1 % up to HR 161 (90 % with the defaults), the manual's 1-90 %.
- **HR 161** accepts 20-100 %, the manual's range.

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 158-161 | **very high:** LCD trace (setting 14) + 6000XP manual p.44 + Modbus PDF |

### HR 126-131 — OptimalChg_DisChg (48-slot time table)

- **Served from:** six u16 at `0x20007114`-`0x2000711f`, in register order, raw. Code default 0.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`); the 6000XP manual is silent.
- **Writes** (`tools/write6k.py`): any word.

**Why these ratings, low:** Modbus PDF only.

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 126 | OptimalChg_DisChg.Time0-Time7 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | enum | 1 | 0 | no | medium | Modbus 0-65535 (0) |
| HR 158 | ACChgStartVolt | V | 0.1 | 1 | no | high | Modbus 750-1130; follows HR 159; Monitor Center 750-1180 (750) |
| HR 159 | ACChgEndVolt | V | 0.1 | 1 | no | high | Modbus 800-1180; follows HR 158; Monitor Center 750-1180 (1050) |
| HR 160 | ACChgStartSOC | % | 1 | 0 | no | high | Modbus 0-90; follows HR 67; kept at boot 5-90; EG4 Connect 0-90 (5) |
| HR 161 | ACChgEndSOC | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 158-161 — AC-charge start/end thresholds (battery voltage / SOC)

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 158 | `0x2000d6ce` u16 |
| HR 159 | `0x2000d698` u16 |
| HR 160 | `0x2000d6cd` u8 |
| HR 161 | constant 0 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 158, HR 159 | **high:** the Monitor Center writes it as `HOLD_AC_CHARGE_START_BATTERY_VOLTAGE` and `HOLD_AC_CHARGE_END_BATTERY_VOLTAGE`, and its scripts give the XR 60 a range of its own, 75-118 V ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)). Also limits of 75.0-100.0 V and 80.0-118.0 V, kept apart, fit a start and stop voltage for the roughly 100 V battery |
| HR 160 | **high:** EG4 Connect (XR 60) has "Start SOC" here. Also percentage limits that must stay below HR 67 (end SOC); the manual names the pair |
| HR 161 | **n/a (not served):** the register answers a constant and reads no RAM |

### HR 126-131 — OptimalChg_DisChg (48-slot time table)

#### Where each register lives (XR 60, HR 126-131)

| reg | served from |
|---|---|
| HR 126 | `0x2000d6c0` u16 |
| HR 127 | `0x2000d6c2` u16 |
| HR 128 | `0x2000d6c4` u16 |
| HR 129 | `0x2000d6c6` u16 |
| HR 130 | `0x2000d6c8` u16 |
| HR 131 | `0x2000d6ca` u16 |

#### Why these ratings (XR 60, HR 126-131)

| field | basis |
|---|---|
| HR 126 to HR 131 | **medium:** black-box on the ARM (`tools/xr60_trace.py armonly`): in all 48 slots, mark 1 asks for AC charge in its own half hour and no other. It needs HR 21 bit 7, and HR 120 bits 1-3 = 1 turns it off. **Marks 2 and 3 do nothing**, so the PDF's 2 = discharge does not hold here |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 126 | OptimalChg_DisChg.Time0-Time7 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 127 | OptimalChg_DisChg.Time8-Time15 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 128 | OptimalChg_DisChg.Time16-Time23 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 129 | OptimalChg_DisChg.Time24-Time31 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 130 | OptimalChg_DisChg.Time32-Time39 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 131 | OptimalChg_DisChg.Time40-Time47 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 158 | ACChgStartVolt | — | — | — | no | n/a (inherited) | Modbus 385-520 (385) |
| HR 159 | ACChgEndVolt | — | — | — | no | n/a (inherited) | Modbus 480-590 (560) |
| HR 160 | ACChgStartSOC | — | — | — | no | n/a (inherited) | Modbus 0-90 (5) |
| HR 161 | ACChgEndSOC | — | — | — | no | n/a (not served) | — |

<!-- End of the generated part. -->

### HR 158-161 — AC-charge start/end thresholds (battery voltage / SOC)

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| the served fields | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |
| the rest | **n/a (not served):** the settings serializer never fills this number in |

### HR 126-131 — OptimalChg_DisChg (48-slot time table)

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS, HR 126-131)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### HR 158-161 — AC-charge start/end thresholds (battery voltage / SOC)

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 158 ACChgStartVolt | Modbus PDF p.24 | `ACChgStartVolt` | battery voltage at which AC charging starts, used in the by-voltage mode; 0.1 V, 384-520 |
|  | 12000XP HMI | `AC Charge Battery Voltage:` › `Start:` Settings › Charge p2 (voltage modes) | 0.1 V, one decimal |
|  | 12000XP manual p.56; p.68-69 (§16.3, Monitor Center chapter) | `AC Chg Based On: According to Bat Volt`; `AC Charge Start Battery Voltage(V)` | AC charge starts at this voltage, 38.4-57 V |
|  | 18kPV LCD | `Start AC charge Volt (V)` AC-charge page (p21, p29) | 0.1 V |
|  | 18kPV manual p.47 figure; LCD Menu Map p.10, p.17 | `Start AC charge Volt (V)`; `Start AC Charge SOC(%)/Volt(V)` | the threshold at which grid charging begins |
|  | 18kPV manual p.56 (Monitor Center working modes) | `Start/Stop AC charge SOC (%)/Volt (V)` | start and stop points for grid charging |
|  | 6000XP LCD | setting 14 `AcCh`, first value in area 3 (by-voltage) | 0.1 V |
|  | 6000XP manual v1.7.3 p.44; v1.6.3 p.30 (Installer Settings, Monitor Center chapter) | `Start Voltage` (setting 14); `AC Charge Start Battery Voltage(V)` | 35.4-52 V (v1.7.3); 38.4-57 V (v1.6.3) |
|  | Lux SNA-US 6000 manual PDF page 28, 35 (6000XP) | `AC Charge Start Battery Voltage`; `Start Voltage` | charging starts below it; LCD range 35.4-52 V |
|  | Monitor Center Overview p.23, p.33 | `Start AC Charge SOC(%)/Volt(V)`; `Start/Stop AC Charge Volt(V)` | the voltage at which grid charging starts; p.23 also gives a by-voltage range of 50-59 V |
| HR 159 ACChgEndVolt | Modbus PDF p.24 | `ACChgEndVolt` | battery voltage at which AC charging cuts off, by-voltage mode; 0.1 V, 480-590 |
|  | 12000XP HMI | `AC Charge Battery Voltage:` › `End:` Settings › Charge p2 | 0.1 V, one decimal |
|  | 12000XP manual p.56; p.69 (§16.3, Monitor Center chapter) | `AC Chg Based On: According to Bat Volt` (end voltage); `AC Charge End Battery Voltage(V)` | AC charge stops at this voltage, 48-59 V |
|  | 18kPV LCD | `Stop AC charge Volt (V)` (p21, p29) | 0.1 V |
|  | 18kPV manual p.47; LCD Menu Map p.10, p.17 | `Stop AC charge Volt (V)`; `Stop AC Charge SOC(%)/Volt(V)` | target battery voltage for grid charging |
|  | 18kPV manual p.56 (Monitor Center working modes) | `Start/Stop AC charge SOC (%)/Volt (V)` | as HR 158 |
|  | 6000XP LCD | setting 14 `AcCh`, second value in area 3 (by-voltage) | 0.1 V |
|  | 6000XP manual v1.7.3 p.44; v1.6.3 p.30 (Installer Settings, Monitor Center chapter) | `End Voltage` (setting 14); `AC Charge End Battery Voltage(V)` | 48-59 V |
|  | Lux SNA-US 6000 manual PDF page 28, 35 (6000XP) | `AC Charge End Battery Voltage`; `End Voltage` | charging stops above it; 48-59 V |
|  | Monitor Center Overview p.23, p.33 | `Stop AC Charge SOC (%)/Volt(V)`; `Start/Stop AC Charge Volt(V)` | the voltage at which grid charging stops |
| HR 160 ACChgStartSOC | Modbus PDF p.24 | `ACChgStartSOC` | SOC at which AC charging starts, by-SOC mode; 0-90 % |
|  | 12000XP HMI | `AC Charge Battery SOC :` › `Start:` Settings › Charge p2 (SOC modes) | whole % |
|  | 12000XP manual p.56; p.68-69 (§16.3, Monitor Center chapter) | `AC Chg Based On: According to Bat SOC`; `AC Charge Start Battery SOC(%)` | AC charge starts at this SOC, 1-90 % |
|  | 18kPV LCD | `Start AC charge SOC(%)` (p21, p29) | whole % |
|  | 18kPV manual p.47 figure; LCD Menu Map p.10, p.17 | `Start AC charge SOC(%)`; `Start AC Charge SOC(%)/Volt(V)` | the threshold at which grid charging begins |
|  | 18kPV manual p.56 (Monitor Center working modes) | `Start/Stop AC charge SOC (%)/Volt (V)` | as HR 158 |
|  | 6000XP LCD | setting 14 `AcCh`, first value in area 3 (by-SOC) | whole % |
|  | 6000XP manual v1.7.3 p.44; v1.6.3 p.30 (Installer Settings, Monitor Center chapter) | `Start SOC` (setting 14); `AC Charge Start Battery SOC(%)` | 1-90 % (v1.7.3); 0-90 % (v1.6.3) |
|  | Lux SNA-US 6000 manual PDF page 28, 35 (6000XP) | `AC Charge Start Battery SOC`; `Start Soc` | charging starts below it; 1-90 % |
|  | Monitor Center Overview p.23, p.33 | `Start AC Charge SOC(%)/Volt(V)`; `Start/Stop AC Charge SOC(%)` | the SOC at which grid charging starts |
| HR 161 ACChgEndSOC | Modbus PDF p.24 | `ACChgEndSOC` | SOC at which AC charging stops, by-SOC mode; 20-100 % |
|  | 12000XP HMI | `AC Charge Battery SOC :` › `End:` Settings › Charge p2 | whole % |
|  | 12000XP manual p.56; p.69 (§16.3, Monitor Center chapter) | `AC Chg Based On: According to Bat SOC` (stop SOC); `AC Charge End Battery SOC(%)` | AC charge stops at this SOC, 20-100 % |
|  | 6000XP LCD | setting 14 `AcCh`, second value in area 3 (by-SOC) | whole % |
|  | 6000XP manual v1.7.3 p.44; v1.6.3 p.30 (Installer Settings, Monitor Center chapter) | `End SOC` (setting 14); `AC Charge End Battery SOC(%)` | 20-100 % |
|  | Lux SNA-US 6000 manual PDF page 28, 35 (6000XP) | `AC Charge End Battery SOC`; `End Soc` | charging stops above it; 20-100 % |
|  | Monitor Center Overview p.23, p.33 | `Stop AC Charge SOC (%)/Volt(V)`; `Start/Stop AC Charge SOC(%)` | the SOC at which grid charging stops (on the 18kPV that setting is HR 67, not this register) |

| field | our description vs the Monitor Center |
|---|---|
| HR 158 ACChgStartVolt | adds: unit, per-model range and default, and the HR 120 mode that enables it. corrects: the Overview's 50-59 V by-voltage range fits neither the firmware nor the manuals for the start value |
| HR 159 ACChgEndVolt | adds: unit, per-model range and default |
| HR 160 ACChgStartSOC | adds: per-model range and default, and the HR 120 mode that enables it |
| HR 161 ACChgEndSOC | adds: per-model range and default. narrows: on the 18kPV the Overview's `Stop AC Charge SOC` is HR 67 |

#### Trace evidence (12000XP)

- **Modbus end:** HR getter `sub_0801d48c` cases 158/159 read u16 `0x2000c8ee`/`0x2000c8f0`, cases 160/161 read bytes `0x2000c8f2`/`0x2000c8f3`; all raw (probe `0x1234 → 0x1234` / `0x34 → 0x0034`; bit-walk 1:1).
- **HMI end:** the Settings field table (`0x200008d0`, 0x1c-byte entries, label at `+8`, value-drawer at `+0xc`) has entries 81-86 = `AC Charge Battery Voltage:` / `Start:` / `End:` / `AC Charge Battery SOC :` / `Start:` / `End:`. Their drawers: `sub_08008e5c` (Start V, value `0x2000c8ee`), `sub_08008e80` (End V, `0x2000c8f0`), `sub_08008ec8` (Start SOC, `0x2000c8f2`), `sub_08008efa` (End SOC, `0x2000c8f3`) — the same RAM the getter serves. The editor bounds are read from the arguments each drawer passes to the shared editor `sub_08006a38` (static): Start V (tail shared with `sub_08009120`) 384 (`0x180`) to min(HR 159, 570 `0x23a`); End V max(HR 158, 480 `0x1e0`) to 590 (`0x24e`); Start SOC 1 to min(HR 161, 90); End SOC max(HR 160, 20) to 100.
- **Render check:** seeded HR 120 `ACChgType` (`0x2000c88f` bits 1-3) = 2 plus `0x2000c8ee = 471`, `0x2000c8f0 = 553` → Settings › Charge p2 shows `AC Chg Based On: According to Bat Volt`, `AC Charge Battery Voltage: Start: 47.1V End: 55.3V`. SOC mode: seeded `0x2000c88f = 0x96` (`ACChgType` = 3) with `0x2000c8f2/3 = 17/93`, keys `PA11,PC9,PA11,PA8,PA8,PA11,PA8` → Settings › Charge p2/4 shows `AC Chg Based On: According to Bat SOC`, `AC Charge Battery SOC : Start: 17% End: 93%`.

#### Names and terminology

- The Modbus PDF's `ACChg…Volt/SOC`, the 12000XP HMI's "AC Charge Battery Voltage/SOC Start/End", the 12000XP manual's "start/end charge voltage/SOC" and the 18kPV's "Start/Stop AC charge Volt/SOC" are the same settings. The Modbus PDF calls each pair "valid after selecting ACChg according to voltage / SOC".
- HR 120 `ACChgType` value 2 renders as `According to Bat Volt` (enum order per the 12000XP manual p.55: Disable, Time, Bat Volt, Bat SOC, Volt and Time, SOC and Time).
- **12000XP start voltage:** the Modbus PDF caps HR 158 at 52.0 V, while the manual (p.56, p.68) and the HMI editor both allow 57 V. A range difference with the Modbus PDF only doesn't count as a conflict. Not black-box tested over Modbus.

#### Conflicts

- **HR 158 range, 6000XP:** writes accept 38.4-57.0 V, but the manual v1.7.3 p.44 says 35.4-52 V.

### HR 126-131 — OptimalChg_DisChg (48-slot time table)

#### Labels by source (HR 126-131)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 126-131 OptimalChg_DisChg.Time0-Time47 | Modbus PDF p.21-22 | `OptimalChg_DisChg.Time0` … `OptimalChg_DisChg.Time47` | one 2-bit mark per half-hour of the day: 0 no action, 1 charge, 2 discharge |
|  | others | — | silent (no HMI/LCD field on any model; no manual or Lux entry; the Monitor Center's `Weekly Set` is a different scheduler, two periods per day per working mode) |

The Monitor Center is silent on HR 126-131.

#### Dormancy evidence (12000XP)

The case that this image never evaluates the table against the clock. It may only cover the default state, with AC charging
disabled ([Conflicts](#conflicts-hr-126-131)).

- **Static:** the code found to reference the `0x2000d814` block is the config clear/init (`sub_080147ac`), the Modbus holding
  getter (`sub_0801d48c`, the `0x03` read path) and setter (`sub_0801f596`, the `0x06`/`0x10` write path). That search
  missed the evaluator described in the next section.
- **Dynamic:** a `UC_HOOK_MEM_READ` over `0x2000D814-0x2000D81F` across a long run sees **zero** reads in normal operation. The
  hook fires only when a dongle `0x03` of HR 126-131 runs the getter (6 reads, from `sub_0801d48c`).
- **Gate:** the table was reported unused even with `stSysEnable.HalfHourACChrStartEn` (HR 120 bit 0) enabled.
- **Our firmware** keeps a tested pure evaluator (`optchg_slot_mode()`) but deliberately doesn't wire it into the loop, to match
  the dormancy ([`docs/31` Q5](../../../31-factory-quirks.md)). The one black-box observable is the store/read-back round-trip.

#### Trace evidence (12000XP, HR 126-131)

- **Modbus end:** `sub_0801d48c` HR 126…131 → `0x2000d814…0x2000d81e` (u16, raw; probe `0x1234 → 0x1234`); setter `sub_0801f596` writes the same block.
- **Consumer, static only:** the AC-charge evaluator `sub_08034590` (the function `timewindow_contract.py` profiles for HR 68-73)
  reads the table. Its entry gate is **HR 120 bits 1-3 (`AC Chg Based On`) ≠ 0**; it never tests bit 0
  `HalfHourACChrStartEn`. Then it:
  1. compares each of the six words with a shadow copy at `0x2000d820` and, on change, unpacks the 2-bit marks LSB-first
     (`(w >> 2k) & 3`) into a 48-byte array at `0x2000d59c` (`+0x00/08/10/18/20/28` per register);
  2. computes `slot = (60·hour + minute) / 30` from the RTC bytes `0x2000d850+2/+1`;
  3. sets **bit 4 of `0x2000dbb7`** if `array[slot] == 1` (charging), else clears it;
  4. sets bit 23 of `0x2000d890` if any bit of `0x2000dbb7` is set (bits 0-2 are the three HR 68-73 windows).

  Mark `2` (discharging) is never tested.
- No HMI end exists, so nothing can be rendered.

#### Conflicts (HR 126-131)

- **Does the 12000XP act on the table?** The static trace says yes, for mark 1, once HR 120 bits 1-3 are non-zero. The dynamic
  read-hook saw no reads. It was presumably run with the default `AC Chg Based On = Disable` (HR 120 = `0x90`), where the
  function returns before it reads the table, which would explain that. **Not re-verified dynamically.** To settle it, rerun
  the read-hook or a timewindow profile with HR 120 bits 1-3 ≠ 0 and a mark-1 slot at the RTC time.
- **Gate:** the Modbus PDF names `stSysEnable.HalfHourACChrStartEn` (HR 120 bit 0). The static trace shows `ACChargeType` (bits
  1-3) instead.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **HR 68-69, 120, 168 on the 6000XP (factory):** [`test_6000xp_power_factory_only.py`](../../../../tests/test_6000xp_power_factory_only.py) (`make test-6000xp-power`) `test_charge_from_the_grid_keeps_to_its_current`: 20 and 60 A.  How fast the current builds up on DSP `0C` and later: [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py) (`make test-regressions`) `test_charging_builds_up_in_seconds`.
### HR 158-161 — AC-charge start/end thresholds (battery voltage / SOC)

- **No test yet.** HR 158-161 are not in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.

### HR 126-131 — OptimalChg_DisChg (48-slot time table)

- **Slot lookup (HR 126-131 → current half-hour mark):** host unit test
  [`test_optchg.c`](../../../../tests/test_optchg.c) against the pure evaluator
  `optchg_slot_mode()` ([`include/inv/optchg.h`](../../../../include/inv/optchg.h),
  [`src/sched/optchg.c`](../../../../src/sched/optchg.c)) — slot indexing, the
  8-slots-per-register / 2-bits-per-slot LSB-first packing, all three marks, the
  register boundaries, the midnight edges, and reads past the end of the table.
  Toolchain-free and deterministic, the same tier as `test_acfirst.c`.
- **Store/read-back over the dongle (HR 126-131):** common black-box test
  [`test_arm_sim.py`](../../../../tests/test_arm_sim.py) `test_modbus_optchg_table_roundtrip`
  writes a distinct 2-bit pattern into each of the six table registers and reads
  all six back — the same code against both images (factory + ours). This is the
  **only** black-box observable the table has on ceaa-07xx (see the dormancy
  finding above): there is no RTC-evaluated verdict and no DSP push to assert, so
  no `optchg` profile is added to [`timewindow_contract.py`](../../../../tests/timewindow_contract.py).
  If a later image is found to evaluate the table, that is where its oracle goes.

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): the XR 60 settings that the app has went from medium to high.

### HR 158-161 — AC-charge start/end thresholds (battery voltage / SOC)

- 12000XP: a blank screen was once seen in the SOC mode render. It no longer reproduces.
- 2026-12: the GridBOSS section was added.

### HR 126-131 — OptimalChg_DisChg (48-slot time table)

- 2026-12: this file used to call the table dormant on the 12000XP outright. A static read of `sub_08034590` found a consumer, so
  the question is open again.
- 2026-12: the GridBOSS section was added.
