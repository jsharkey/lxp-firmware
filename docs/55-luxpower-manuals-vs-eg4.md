# 55 — Luxpower's own manuals for the 6000XP and 18kPV: what they add over EG4's

[docs/54](54-luxpower-vs-eg4-firmware.md) showed that the 6000XP and the 18kPV run the same
firmware as their Luxpower twins: byte-identical builds, or one constant apart. So Luxpower's
manuals describe the same front panel and the same settings. This doc compares them with the
EG4 manuals the repo cites, and checks each disagreement against the firmware where a trace
exists.

**Status of the Lux manuals as evidence.** Adopted (owner decision, 2026-12): the Lux twin
manuals are rating signals where the EG4 manual is silent or vague. The 12000XP's is included,
with the EG4 manual taking precedence when the two disagree and nothing is traced. The rule is in
[provenance.md › LuxPower twin manuals](wiring/ARM-UART5-dongle/provenance.md#luxpower-twin-manuals-owner-decision-2026-12).

| model | Lux twin | Lux manuals compared (private store) | EG4 manual compared |
|---|---|---|---|
| 6000XP | SNA-US 6000 | `UM-SNAUS01001` (2024-10-29, 52 pp., luxpowertek.com); `SNA-EN-UM-1.0-AA` (2023-08, 22 pp., retailer copy) — `lxp-factory/6000xp/oem-luxpower/` | v1.7.3 (the cited base) |
| 18kPV | LXP-LB-US 12K | `UM-LXPUS02001E01` (rev 2025-03-03, file 2025-10-11, 58 pp., luxpowertek.com); `EN-UM-1.0-AA` (2023-10, 28 pp., bigbattery.com) — `lxp-factory/18kpv/oem-luxpower/` | v2.7.6 (the cited base) |

Lux page numbers below are the printed ones. Method: `pdftotext -layout`, then each settings
table, spec table and code table read side by side. The fault/warning code sets were also
compared by script.

## 1. 6000XP: EG4 v1.7.3 vs Lux `UM-SNAUS01001`

EG4's LCD settings chapter is a rewrite of Lux's: the same numbering (01-32, no 16), the same
order and mostly the same ranges. The specification tables agree (MPPT 120-385 V, battery
46.4-60 V Li / 38.4-60 V lead-acid, 16-unit parallel, 24 kg). Differences:

| setting | Lux 2024 (pp.27-40) | EG4 v1.7.3 (pp.39-52) | firmware (`ccaa-xx12xx`) | who's right |
|---|---|---|---|---|
| 02 PV input mode | S / P / **`dc` DC source input** | S / P only | the LCD shows `dc` for value 0 ([HR 20](wiring/ARM-UART5-dongle/HR020-PVInputModel.md)) | **Lux** |
| 03 battery brand examples | **0 Standard**, 2 Pylon, 6 Luxpower protocol, 8 Dyness | 0 EG4, 2 Pylon, 6 LuxPower, 8 Dyness | the panel shows numbers only. The firmware's own brand list (12000XP HMI) calls 0 `Standard` | Lux matches the firmware's naming; EG4 relabels 0 |
| 04 UPS output default | 230 V / 50 Hz | 240 V / 60 Hz | [factory restore](wiring/ARM-UART5-dongle/provenance.md#6000xp-factory-restore-defaults) loads 240 V / 60 Hz on grid-type selectors 1-2 (the US profiles), 220 V / 50 Hz on non-US ones; 230 V only behind an untraced flag | **EG4** (for a US unit; the shipped selector is inferred) |
| 09 max discharge current | **0-110 A, default 110 A** | 10-140 A, default 140 A | HR 102 `DischgCurr` writes accept **0-110**, cold boot 110 | **Lux** (EG4's web-settings chapter, v1.1.7-v1.6.3, also says 1-110 A; [docs/53](53-6000xp-manual-revisions.md)) |
| 19 PV off-grid default | Enable | Disable (Enable in EG4 v1.1.7) | [factory restore](wiring/ARM-UART5-dongle/provenance.md#6000xp-factory-restore-defaults) sets HR 110 bit 0 | **Lux** ([Q32](31-factory-quirks.md)) |
| 21 parallel phase names | P1 R / P2 S / P3 T | U / V / W | — | wording (EG4 renamed in v1.6.0) |
| **23** | **`CT Offset`: External Grid CT enable/disable (default disable, "latest version only"); Internal CT offset −200…200 W, default 20 W** | *missing* (no EG4 revision describes 23) | the LCD's setting 23 `CT SET` serves **HR 119** `wCT_PowerOffset`, signed 1 W, writes accept −199…199 ([HR114_119](wiring/ARM-UART5-dongle/HR114_119-clear-and-derate.md)) | **Lux fills a gap**; range ±200 vs ±199 |
| 26 N-PE bond default | Disable | Enable | [factory restore](wiring/ARM-UART5-dongle/provenance.md#6000xp-factory-restore-defaults) clears HR 226 bit 4 | **Lux** ([Q32](31-factory-quirks.md)) |
| 27 PV isolation default | Enable | Disable (Enable in EG4 v1.1.7) | [factory restore](wiring/ARM-UART5-dongle/provenance.md#6000xp-factory-restore-defaults) clears HR 21 bit 12 | **EG4** |
| 28 RSD | the row repeats setting 27's text (a copy error) | Enable/Disable, default Enable | — | EG4 |
| 29 AFCI | adds a `Clear AFCI Fault` sub-item | enable/disable only | HR 179 bit 2 `AFCIAlarmClr` exists | Lux names the sub-item |
| 30 GEN Boost default | Disable | none given | — | — |
| 31 Smart Load PV power default | 0.5 kW | ".05kW" (typo) | — | Lux |

**Web settings (Lux §3.2, pp.22-23).** Lux's working-modes chapter lists the Monitor
Center's `AC Charge Based On` options: **Disable, Time, Battery Voltage, Battery SOC,
Battery Voltage and Time, Battery SOC and Time**. That's six values, the same 0-5 as
[HR 120 bits 1-3](wiring/ARM-UART5-dongle/HR120-SysEnable.md) on the 12000XP HMI. The 6000XP
LCD's setting 14 offers only DIS/TIM/VOL/SOC. The same chapter also gives web ranges:
discharge current limit [0, 250], AC charge current [0, 250], battery warning voltage [40, 56]
and battery warning SOC [0, 90].

**Codes (Lux §7).** The fault and warning code sets are identical (warnings 00, 02-04, 06, 08,
09, 12, 13, 15, 18-20, 25-29, 31; faults 00, 02, 03, 08, 09, 12, 13, 15-22, 24-26, 28, 29, 31).
One label is wrong in Lux: it lists **W002 as "AFCI Com failure"** and has no W001. The firmware
and EG4 have W001 AFCI comms failure and W002 AFCI high
([IR060_063](wiring/ARM-UART5-dongle/IR060_063-FaultCode_WarningCode.md)). EG4 is right.

**Not in Lux either:** settings 16 and 33-37 (`batLow`, `P-grd`, `batChg`, `PvChgFr`, …) and
the field-by-field Monitor Center chapter of EG4 v1.1.7-v1.6.3. The 2023 Lux manual
(`1.0-AA`) has the same table, with an EOD top of 56 V instead of 58 V, as early EG4 revisions.

## 2. 18kPV: EG4 v2.7.6 vs Lux `UM-LXPUS02001E01`

The Lux manual describes the same touch-screen pages (Basic, Charge, Discharge, Advanced) with
the same field names (`Vpv start`, `CT ratio`, `Meter type`, `Charge last`, `Seamless switch`,
`PV Grid Off`, `Micro-grid`). Its text is shorter than EG4's. What it adds:

1. **Annex 2, Lithium Brand Reference (p.51; also in the 2023 manual).** This maps the LCD's
   `Lithium_N` to a brand:
   - 0 Standard Protocol / Zetara / EG4
   - 1 HINAESS
   - 2 Pylontech / UZ Energy
   - 5 GSL1
   - 6 Lux Protocol
   - 18 Fortress
   - 19 Sunwoda

   It marks 3, 4 and 7-17 "Rsvd" and stops at 19. The EG4 manual names only 0 and 1 (for EG4
   packs), and the LCD shows only numbers, so this is the first brand list for the 18kPV.

   Against the firmware: `FAAB-1Bxx` and every later build branch on brands 0, 1, 2, 5, 6, 8, 9,
   11, 14, 17, 18, 19, 20, 21, 26, 30, 31 ([docs/54](54-luxpower-vs-eg4-firmware.md) §8d). The
   Lux table covers the first seven. 8, 9, 11, 14 and 17 have code even though Lux calls them
   reserved. Brand 17's parser is the per-pack one EG4 added in 11xx.

   The numbering is the 18kPV's own. The 12000XP HMI's list ([docs/34](34-multi-battery-can.md))
   agrees on 0-2, 5 and 6, but calls 18 `GW` and 19 `Beta`.
2. **Annex 1, Rule 21 parameters (pp.44-50).** This gives the default, minimum and maximum for:
   - enter service: 91.7-105 % Vnom, **59.5-60.1 Hz (adjustable 59.0-61.0)**, 300 s connect and
     reconnect delays (1-600 s), 20 %Pn/min ramp
   - voltage trips HV1/HV2/LV1/LV2 and frequency trips HF1/HF2/LF1/LF2, with clearing times
   - SPF, Q(V), Q(P), constant Q, frequency-watt and volt-watt curves
   - the active-power limit and the test tolerances

   The EG4 manual has none of this. The enter-service window matches the firmware: HR 27/28
   `GridFreqConnLow/High`, where EG4's 20xx V0C loads 59.50/60.10 and Lux V0B loaded 59.00/61.00
   in one profile ([docs/54](54-luxpower-vs-eg4-firmware.md) §8b). **Not yet compared register by
   register:** the cold emulator boots a 50 Hz profile, so checking the table against
   [HR 25-62](wiring/ARM-UART5-dongle/HR025_062-grid-protection.md) needs the US/Rule 21
   profile loaded first.
3. **PV start-up voltage 140 V (spec table, p.52).** Lux lists both "Start input voltage 100 V"
   and "Start up voltage 140 V". EG4 gives only "unit startup voltage 100 VDC" (the LCD powering
   up). 140 V is the firmware's PV-present threshold (`> 1400` × 0.1 V,
   [docs/54](54-luxpower-vs-eg4-firmware.md) §8c) and the floor of
   [HR 22](wiring/ARM-UART5-dongle/HR022-StartPVVolt.md) `StartPVVolt` writes (140.0-450.0 V).
4. **Settings detail EG4 words differently:**
   - `Discharge start power(W)`: minimum 50
   - CT ratio: 1000/2000/3000:1, default 3000:1, which EG4 also gives
   - Grid type: 240/120 V or 208/120 V

**Codes (Lux §5.3).** The same troubleshooting set, differing in wording: `Para primary loss` vs
EG4's `Para master loss`. Lux also lists `AC over load` and `Auto test failure`; EG4 lists
`Meter reversed`. Not checked against the firmware's code table.

**Specs.** The hardware figures agree: 3 MPPTs, 25/15/15 A (short circuit 31/19/19 A),
12 kW @240 V / 10.4 kW @208 V, 250 A battery current, 55 kg. Two differences:
- MPPT operating range: **Lux 120-500 V** ("full power" 230-500 V) vs **EG4 140-500 V**.
- Lux's "55 kg (96.8 lbs)" is a bad conversion; EG4 has 121 lbs.

## 3. Summary and the decision it needs

- **The Lux manuals fill real gaps:**
  - 6000XP: setting 23 (CT offset), the `dc` PV-input option, the 0-110 A discharge range
    (EG4 v1.7.3 is wrong) and the six `AC Charge Based On` values.
  - 18kPV: a battery-brand list, the full Rule 21 table and the 140 V start-up voltage.
- **They also carry errors:** setting 28 repeats setting 27's text, W002 is mislabelled, and the
  6000XP defaults for settings 4 and 27 disagree with the firmware's factory restore (EG4's
  defaults for 19 and 26 do too, see Q32). So a Lux manual can't override the
  firmware, and is weaker than a trace.
- **Rule adopted (2026-12):** see
  [provenance.md › LuxPower twin manuals](wiring/ARM-UART5-dongle/provenance.md#luxpower-twin-manuals-owner-decision-2026-12).
  It covers all three models, with the 12000XP's EG4 manual taking precedence on untraced
  disagreements, because EG4's `07xx` diverged from Luxpower's line
  ([docs/54](54-luxpower-vs-eg4-firmware.md) §3).

Sources: [Lux SNA-US 6K User Manual 24.10.29](https://luxpowertek.com/wp-content/uploads/2024/11/SNA-US-6K-User-Manual-24.10.29.pdf),
[Lux SNA-US 6K User Manual 1.0-AA](https://cdn.shopify.com/s/files/1/0510/6148/9855/files/SNA-US_6K_User_Manual.pdf),
[Lux LXP-LB-US 12K User Manual 2025.10.11](https://luxpowertek.com/wp-content/uploads/2025/10/LXP-LB-US-12K%E8%AF%B4%E6%98%8E%E4%B9%A6-2025.10.11.pdf),
[Lux LXP-LB-US 12K User Manual 1.0-AA](https://bigbattery.com/wp-content/uploads/2023/10/LXP-LB-US-12k-user-manual.pdf).
