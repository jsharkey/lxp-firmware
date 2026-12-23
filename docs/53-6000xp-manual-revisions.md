# 53 — 6000XP user-manual revisions: what changed, and what it is worth

This doc compares the seven 6000XP user-manual revisions now in the private repo (`lxp-factory/6000xp/`,
see its `README.md` for sizes and sources). The goal was to find vendor wording that raises the 6000XP
confidence of IR/HR rows in [`docs/wiring/ARM-UART5-dongle/`](wiring/ARM-UART5-dongle/registers.md). How
the revisions count as evidence is in
[provenance.md › Other 6000XP manual revisions](wiring/ARM-UART5-dongle/provenance.md#other-6000xp-manual-revisions).

| revision | pages | where it adds over v1.7.3 |
|---|---|---|
| 1.1.7 (2023-10) | 64 | the Monitor Center settings chapter; the older defaults below |
| 1.3 (2024-02) | 68 | as 1.1.7, and the EOD + 3 V / + 10 % resume rule |
| 1.3.1 (2024-06) | 64 | as 1.3 |
| 1.6.0 (2024-11) | 78 | as 1.3, plus AC Couple, Smart Load and Gen Boost web settings, LCD settings 30-32 |
| 1.6.3 (2025-01) | 77 | as 1.6.0. **The one to cite** for the web settings (§6-7, pp.24-32) |
| 1.7.1 es (2026-01) | 81 | Spanish; no Monitor Center chapter |
| 1.7.2 (2026-05) | 75 | as v1.7.3, apart from start-up/shut-down order |
| **1.7.3** (2026-07) | 68 | the cited base |

## Method

`pdftotext -layout` on each revision, then a word-level diff (Python `difflib` over whitespace-split
words, so the layout re-flowing between revisions drops out). It was run on three chapters: the LCD
settings, the Monitor Center settings, and the status/warning/fault code tables. Lines found in an older
revision but not in v1.7.3 were also listed for the whole manual, to catch chapters that were removed.

## Findings

1. **v1.7.x dropped a chapter that defines every web setting.** In v1.1.7-v1.6.3, *End User Settings*
   and *Installer Settings* (v1.6.3 §6-7) describe the Monitor Center's setting pages field by field:
   - Common: time, PV input mode with values 0/3/4, battery type 0/1/2, lead-acid capacity, lithium
     type, Green function, Normal/Standby, restart, Battery ECO, buzzer, ISO enable.
   - Application: EPS voltage and frequency, AC input range, PV Grid Off, PV Arc and its fault clear,
     RSD, N-PE bond, AC First windows, system type, battery shared, composed phase.
   - Charge: charge current, lead-acid float and equalization, the AC charge "based on" modes,
     generator charge, max generator power, Gen Boost.
   - Discharge: current limit, warning and cut-off voltage/SOC, on-grid EOD.
   - AC Couple, Smart Load, Other (battery-voltage sampling, fan max speed) and Reset.

   v1.7.1's changelog says it replaced this with a link to a separate Monitor Center document.
   These are **web** settings, so a row they name and the LCD doesn't show goes up to medium at most.
2. **The LCD settings chapter is almost unchanged** (settings 01-29 from 1.1.7; 30-32 from 1.6.0).
   No revision describes settings 16, 23 or 33-37, so the traced-but-unnamed rows (HR 119 setting 23,
   HR 176 setting 35, HR 227/228 setting 36) stay medium. The few content changes are in provenance.md.
3. **The code tables are the same in every revision** (status codes are added in 1.6.0). Nothing here
   for IR 0 or IR 60-63.
4. **The resume margins match two code defaults.** v1.3-v1.6.3 say discharge resumes above
   EOD voltage + 3 V, or EOD SOC + 10 %. v1.7.3's spec table says the same of the low-DC cut-off return
   voltage and SOC. The 6000XP serves HR 254 = 30 (3.0 V) and HR 253 = 10 (%) after a blank boot, so
   both are margins, as the HMI labels on the 12000XP suggest
   ([discharge-limits](wiring/ARM-UART5-dongle/topics/discharge-limits.md)). On the 12000XP its manual's +2 V / +5 %
   didn't match; on the 6000XP the manual does.
5. **"Lead-acid Capacity" is a selection, and the LCD proves it is an index in HR 0.** The web setting
   says *select* the capacity. The 6000XP firmware changelog (ccaa-180C0D, an EG4 document, not a
   rating signal) says index 31 in the model word lets you type a custom capacity. On the emulated
   panel (`tools/seg6k.py capacity`), a lead-acid boot's setting 03 behaves like this:
   - HR 0 bits 10-14 = n shows 50 × (n + 1) Ah;
   - the code default 6 shows `350`, which is why the panel showed 350 whatever HR 147 held;
   - 31 shows `CU5` (custom), then HR 147's RAM: 87/456/1234 show `87`/`456`/`1.23`.

   This is the same rule as the 12000XP HMI.

## Rating changes (6000XP column)

| row | before | after | why |
|---|---|---|---|
| HR 0 b10-14 LeadAcidCapacity | low | **high**, traced | LCD trace (finding 5) + manual (v1.6.3 p.27 web setting; v1.7.3 p.40 setting 3) |
| HR 147 Battery capacity | medium | **very high**, traced | LCD trace (custom view) + manual p.40 + Modbus PDF (Ah) |
| HR 204 BatCapacityMirror | medium | **high**, traced | same RAM as HR 147, so the same trace; no Modbus PDF row |
| HR 21 bit 9 SetToStandby | low | **medium** | v1.6.3 p.27 `Normal / Standby` |
| HR 254 RecoveryThresholdVolt | low | **medium** | finding 4 (manual + code default agree) |
| HR 253, HR 149-151 | medium | medium | now with manual agreement on top of the firmware bounds (HR 149's manual floor 50 V is above the write floor 48 V) |

Notes without a rating change, recorded in the rows: HR 102 (the web range 1-110 A is the write
limit), HR 177 (0-7,370 W, the write limit exactly), HR 168 and HR 198 (web ranges 0-100 A / 0-60 A),
HR 110 bit 0 and HR 21 bit 12 (v1.1.7's defaults), HR 226 b4 (v1.1.7-v1.3.1 name the web setting
`N-PE Connect (Inner)`, the Modbus PDF's own name).

## Looked at, no change

- **HR 226 b15 `GenQuickChargeStart`.** The dashboard text (v1.1.7-v1.7.2) has two buttons: *GEN Quick
  Start* (send a start signal to the generator) and *Start Quick Charge* (charge faster for one hour).
  Which one this bit is isn't clear from the names, so it stays low.
- **HR 179 b9 / b10 and HR 120 bit 6.** The web text's "AC Charge Based On" and "Discharge Control" are
  HR 120 bits 1-3 and bit 4 (already traced), not these bits.
- **Battery Warning Voltage/SOC, PV input mode, battery type, system type, composed phase, fans, AC
  first windows.** These are already high or very high from the LCD. The web text agrees and adds nothing.
- **Batt Volt Sample** (internal / external / both) matches no served 6000XP register we have found.
- The companion documents (Working Modes guide, Gen Boost guide, spec sheets, wiring diagrams) repeat
  the manual. The firmware changelog is useful for leads (finding 5), but it is not a rating signal.
