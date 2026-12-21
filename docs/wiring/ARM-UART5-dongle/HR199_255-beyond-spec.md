# HR 199-255 — registers served past the Modbus PDF (12000XP extensions)

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

The Modbus PDF's holding table ends at **HR 198**. The ceaa-07xx holding
getter (`sub_0801d48c`) nevertheless serves real RAM for **26 registers in 199-255**;
the other 31 return a constant 0 (`reads=[]`). Most of the live ones are the
12000XP's own Settings-menu features (Smart Load, AC Couple, System Charge limit,
PV-charge-first stop, generator quick-charge / cool-down, discharge recovery
threshold, fans 3-5). Names below are **ours** (from the HMI labels) — the Modbus PDF has
none. This is the "appended 07-new block" noted in [`docs/39`](../../39-parity-roadmap.md) (#6).

| reg | our name | unit | 07 boot | RAM (bits) | HMI field (Settings › tab › page) |
|---|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | 0.1 V | 595 | `0x2000cdd4` b0-15 | Application p2 `PVChg First Stop Volt` (its SOC sibling, b16-23, is HR 75) |
| HR 204 | (mirror of HR 147) | Ah | 150 | `0x2000c8cc` | none (same RAM as HR 147 battery capacity) |
| HR 213 | SmartLoadStartVolt | 0.1 V | 540 | `0x2000c8a2` | DisCharge p2 `Smart Load Start Volt` |
| HR 214 | SmartLoadEndVolt | 0.1 V | 480 | `0x2000c8a4` | DisCharge p2 `Smart Load End Volt` |
| HR 215 | SmartLoadStartSOC | % | 90 | `0x2000c8a6` | DisCharge p2 `Smart Load Start SOC` |
| HR 216 | SmartLoadEndSOC | % | 60 | `0x2000c8a7` | DisCharge p2 `Smart Load End SOC` |
| HR 217 | SmartLoadStartPVPower | 0.1 kW | 5 | `0x2000c8a8` | DisCharge p2 `Start PV Power` |
| HR 220 | ACCoupleStartSOC | % | 50 | `0x2000c8ae` | DisCharge p3 `AC Couple Start SOC` |
| HR 221 | ACCoupleEndSOC | % | 90 | `0x2000c8af` | DisCharge p3 `AC Couple End SOC` |
| HR 222 | ACCoupleStartVolt | 0.1 V | 500 | `0x2000c8aa` | DisCharge p3 `AC Couple Start Volt` |
| HR 223 | ACCoupleEndVolt | 0.1 V | 540 | `0x2000c8ac` | DisCharge p3 `AC Couple End Volt` |
| HR 224 | — | raw | 0 | `0x2000d0ea` (runtime struct `+0x06`) | none |
| HR 225 | — | raw | 0 | `0x2000c888` (settings `+0x2c`) | none |
| HR 226 | FunctionEn2 high half + quick-charge | bits | 0 | `0x2000c87f` b16-31, `0x2000d192` b0 → bit 15 | see bit table |
| HR 227 | SystemChargeSOCLimit | % | 101 | `0x2000cddc` b16-23 | Charge p1 `System Charge SOC Limit` |
| HR 228 | SystemChargeVoltLimit | 0.1 V | 595 | `0x2000cddc` b0-15 | Charge p1 `System Charge Volt Limit` |
| HR 229 | — | raw | 360 | `0x2000c8e0` (settings `+0x84`) | none |
| HR 234 | — | raw | 0 | `0x2000d178` | none |
| HR 237 | GenCoolTime | 0.1 min | 0 | `0x2000cdc8` b24-31 | Charge p3 `Gen Cool Time` |
| HR 246 | Fan3 (lo) / Fan4 (hi) config | packed | 0x8D8D | `0x2000c885` / `0x2000c87d` | Other row 4 `Fan4 Slope/Max Speed`; Fan3 is on no page (field-table entries 23/24 exist; the Other page's fixed layout skips them) |
| HR 247 | Fan5 config (lo byte) | packed | 141 | `0x2000c87e` | Other row 5 `Fan5 Slope/Max Speed` |
| HR 253 | RecoveryThresholdSOC | % | 10 | `0x2000cdc8` b8-15 (`0x2000cdc9`) | DisCharge p1 `Recovery Threshold SOC` (SOC mode) |
| HR 254 | RecoveryThresholdVolt | 0.1 V | 30 | `0x2000cdc8` b0-7 | DisCharge p1 `Recovery Threshold Volt` (Volt mode) |
| HR 255 | — | raw byte | 0 | `0x2000d190` | none |

Constant 0 (no RAM read): **199, 200, 202, 203, 205-212, 218, 219, 230-233, 235, 236, 238-245, 248-252.**

**HR 226 bits:** bit 2 = `Grid CT Connection` (Application p3), bit 4 = `N-PE Connect
(Inner)` (Application p1), **bit 15 = `Gen Quick Charge Start`** (Charge p3; sourced from
the runtime byte `0x2000d192` bit 0, not from the settings word). Other bits: no HMI drawer.

**HR 226 bit 2 reaches the DSP** as block 0 @`0x1b` bit 2 (DSP `ae04` bit 10; the ARM mirror's group-1 word 1 bit 10, found in the emulator by toggling each HR 226 bit on ceaa-07xx). On the xx09 DSP it enables **grid-CT sharing in a parallel system**: each unit reports its CT power, the master peak-holds it per phase and broadcasts it, and units without their own reading regulate on the shared value ([docs/52](../../52-parallel-operation.md) §9.2; DSP side static only). HR 226 is also in parallel settings-sync group 1 (§5.3).

**Fan bytes (HR 246/247, same as HR 178):** bit 0 = Slope enable, bits 1-7 = Max Speed %.
Encoding, HMI editor bounds, boot default/sanitizer and what the fan task does with the
bytes are in [HR176_180](HR176_180-power-caps-fans-FunctionEn2.md#field-layout).
**Fan3 (HR 246 low byte) is stored and served but has no effect on the 12000XP:** the
HMI never draws it, and the fan task `sub_080172d0` reads only Fan1/2/4/5. That matches
the four fan PWM channels (TIM1 CH1-4), and the 12000XP manual's Other-tab figure, which shows
Fan1, Fan2, Fan4 and Fan5 only (Fig 14.27, printed p.59).

**Recovery Threshold** is the discharge-resume margin above the cut-off (12000XP manual
p.58/p.70: forced charge +2 V, resume after +5 %); it is distinct from the Modbus PDF's HR 163/165
`BatLowBack*` (which read 0 and reject writes, [`HR162_165`](HR162_165-BatLow-discharge-cutoff.md)).

## HMI Settings fields with no holding register

(`PVChg First Stop SOC`, the other half of HR 201's word `0x2000cdd4` b16-23, *is* served — as **HR 75** `ChgFirstSOCLimit`, bit-walk 16-23 → 0-7, boot 101; see [`HR064_089`](HR064_089-charge-discharge-schedule.md).)

| HMI field | RAM | why no HR |
|---|---|---|
| `Buzzer On ExCfg Enable` (Common p2) | `0x2000cdc8` b16-23 | HR 237/253/254 serve the other three bytes of the word; no getter case serves b16-23 |

## Side-effects of writing

Not characterised: none of HR 199-255 is in `wrsem_expected.py` or `SETTINGS_MAP`.
Exception, the fan registers (probed over the dongle write path, fresh boot per value):
**HR 246** is accepted only if both bytes (Fan3 lo, Fan4 hi) have `Max Speed` 10-100 %,
slope bit free; otherwise exception 3, nothing stored (`0x6f58`, `0x1514`, `0xc9c8`
accepted; `0x8d12`, `0x128d`, `0xca8d`, `0x8dcb` rejected). **HR 247** checks only the
low byte (Fan5) and stores only it: `0x6f6f` is accepted and stores `0x6f`; `0x0012`,
`0x00ca` and `0x0100` (low byte 0 %) are rejected.
The HMI editors' bounds (from the drawers) are the only known limits:
PVChg First Stop Volt / System Charge Volt Limit 40.0-59.5 V; System Charge SOC
Limit 10-101 % (101 = no limit); Smart Load Start Volt ≥ max(End + 2.0 V, 40.0 V),
≤ 59.0 V; Smart Load Start SOC ≥ End + 5, ≤ 100; AC Couple Start Volt 40.0 V … min(End, 59.0 V);
AC Couple Start SOC 0 … min(End, 101); Start PV Power 0-25.5 kW; Gen Cool Time
0-99.9 min; Recovery Threshold SOC 2-100 %, Volt 1.0-25.0 V.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).
> The Modbus PDF is silent on every register here, so the best possible rating is **high**
> (HMI/LCD trace + the model's own manual). Where the manual is also silent the rating is **medium**;
> on the 18kPV, a register with no LCD field and no 18kPV manual entry is **low** (firmware trace only).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | PV-charge-first stop voltage | V | 0.1 | 1 | yes | high (Monitor Center Overview p.23 "PV Charge Priority Stop Volt (V)"; was medium: HMI `PVChg First Stop Volt:` render only; 12000XP manual silent, no Modbus PDF row past HR 198) | yes | high (LCD Charge › Charge first (PV) `Stop charge first Volt(V)`, 0.1 V + 18kPV manual p.48 "Stop PV Charge Priority Volt(V)", same label in its p.48 figure; writes 480-590; no Modbus PDF row past HR 198) | no | high (Monitor Center Overview p.23 "PV Charge Priority Stop Volt (V)"; was medium: firmware bounds + Modbus PDF: writes accept 40.0-59.5 V (0.1 V) (`tools/write6k.py`); served from u32 `0x20006924` low half; 6000XP manual silent) | HMI trace | — | — | — |
| HR 202 | ForcedDischgStopVolt | Forced-discharge stop voltage (18kPV) | V | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | high (LCD Discharge › Forced discharge `Stop discharge Volt(V)` + 18kPV manual p.48 figure and p.58 forced-discharge "Stop Discharge Volt"; writes 400-560) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 203 | GridRegulation | Grid regulation / safety standard (18kPV) | enum | — | — | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | high (LCD `Grid regulation` drop-down, 32 values from 0 `UL1741&IEEE1547` to 31 `Regulation6`; 18kPV manual p.31; **writes are gated by HR 1 bit 3**: set → only the US standards 0, 1, 2, 5, 6; clear → 3, 4, 7-31) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 204 | BatCapacityMirror | battery capacity (mirror of HR 147) | Ah | 1 | 0 | yes | high (name: same RAM `0x2000c8cc` as HR 147, which HMI `Lead-acid Capacity` writes and Data › Battery `BatCapacity` renders + 12000XP manual p.66 "Lead-acid Capacity"; unit Ah medium, as for HR 147: 12000XP manual gives none; no Modbus PDF row past HR 198) | yes | high (LCD `Lead capacity(Ah)` + 18kPV manual p.50 lead-acid capacity, same label in its p.50 figure; writes 50-5000; doesn't mirror HR 147 here, which isn't served) | yes | high (LCD trace: served from u16 `0x2000641c`, the same RAM as HR 147 (firmware trace), which setting 03's custom-capacity view shows: seeded 87/456/1234 show `87`/`456`/`1.23` Ah (`tools/seg6k.py capacity`, see [HR 147](HR147_148-battery-capacity.md#6000xp-serving-ccaa-xx12xx)); 6000XP manual p.40 setting 3 asks for the battery capacity in Ah; writes (`tools/write6k.py`) accept 1-65535 (no upper limit)) | HMI trace | — | — | — |
| HR 205 | GridType | Grid type (18kPV) | enum | — | — | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | high (LCD Advanced › `Grid type`: 0 240V/120V, 1 208V/120V, 2 240V, 3 230V, 4 200V/100V; 18kPV manual p.31; **writes gated by HR 1 bit 3**: set → 0-1 (split phase), clear → 3-4; 2 is never accepted) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 206 | PeakShavingPower1 | Grid peak-shaving power 1 (18kPV) | kW | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | high (LCD `Power1(kW)` + 18kPV manual p.55 "Grid Peak-Shaving Power(kW)"; **writes need peak-shaving enabled (HR 179 bit 7)**, then 0-255) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 207 | PeakShavingStartSOC1 | Peak-shaving start SOC 1 (18kPV) | % | 1 | 0 | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | high (LCD `Start SOC1(%)` + 18kPV manual p.55; writes 11-100) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 208 | PeakShavingStartVolt1 | Peak-shaving start voltage 1 (18kPV) | V | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | high (LCD `Start Volt1(V)` + 18kPV manual p.55; writes 401-590) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 209 | PeakShavingT1Start | Peak-shaving window 1 start (lo hour, hi minute) (18kPV) | hh:mm | — | — | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | high (LCD `Time1` start + 18kPV manual p.55 "T1/T2 Start"; hour ≤ 23, minute ≤ 59) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 210 | PeakShavingT1End | Peak-shaving window 1 end (lo hour, hi minute) (18kPV) | hh:mm | — | — | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | high (LCD `Time1` end + 18kPV manual p.55 "T1/T2 End") | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 211 | PeakShavingT2Start | Peak-shaving window 2 start (lo hour, hi minute) (18kPV) | hh:mm | — | — | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | high (LCD `Time2` start + 18kPV manual p.55) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 212 | PeakShavingT2End | Peak-shaving window 2 end (lo hour, hi minute) (18kPV) | hh:mm | — | — | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | high (LCD `Time2` end + 18kPV manual p.55) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 213 | SmartLoadStartVolt | Smart load start voltage | V | 0.1 | 1 | yes | high (HMI `Smart Load Start Volt:` 0.1 V + 12000XP manual p.58/p.71; Modbus PDF silent) | yes | high (LCD Discharge › Smart load `Smart load start Volt(V)`, 0.1 V; writes 500-590 + 18kPV manual p.49 Discharge-page figure, same label and unit; manual text silent; no Modbus PDF row past HR 198) | no | high (Monitor Center Overview p.26, p.40 "Smart Load Start SOC (%) / Volt (V)"; was medium: 6000XP manual p.50 setting 31 smart load on voltage 40-59 V, default 54 V (= emulated code default 540); served from u16 `0x200063f2` raw; LCD untraced; writes (`tools/write6k.py`) accept HR 214 + 2.0 V up to 59.0 V; the manual says 40-59 V) | HMI trace | — | — | — |
| HR 214 | SmartLoadEndVolt | Smart load end voltage | V | 0.1 | 1 | yes | high (HMI `Smart Load End Volt:` 0.1 V + 12000XP manual p.58/p.71; Modbus PDF silent) | yes | high (LCD Discharge › Smart load `Smart load end Volt(V)`, 0.1 V; writes 400-520 + 18kPV manual p.49 Discharge-page figure, same label and unit; manual text silent; no Modbus PDF row past HR 198) | no | high (Monitor Center Overview p.26, p.40 "Smart Load Stop SOC (%) / Volt (V)"; was medium: 6000XP manual p.50 setting 31 smart load off voltage 40-59 V, default 48 V (= emulated code default 480); served from u16 `0x200063f4` raw; LCD untraced; writes (`tools/write6k.py`) accept 40.0 V up to HR 213 − 2.0 V; the manual says 40-59 V) | HMI trace | — | — | — |
| HR 215 | SmartLoadStartSOC | Smart load start SOC | % | 1 | 0 | yes | high (drawer trace + unseeded screen shows the getter's boot value = 12000XP manual default p.58; not seeded; Modbus PDF silent) | yes | high (LCD Discharge › Smart load `Smart load start SOC(%)`; writes 65-100 + 18kPV manual p.49 Discharge-page figure, same label and unit; manual text silent; no Modbus PDF row past HR 198) | no | high (Monitor Center Overview p.26, p.40 "Smart Load Start SOC (%) / Volt (V)"; was medium: 6000XP manual p.50 setting 31 smart load on SOC 0-100 %, default 90 % (= emulated code default 90); served from byte `0x200063f6` raw; LCD untraced; writes (`tools/write6k.py`) accept HR 216 + 5 % up to 100 %; the manual says 0-100 %) | HMI trace | — | — | — |
| HR 216 | SmartLoadEndSOC | Smart load end SOC | % | 1 | 0 | yes | high (drawer trace + unseeded screen shows the getter's boot value = 12000XP manual default p.58; not seeded; Modbus PDF silent) | yes | high (LCD Discharge › Smart load `Smart load end SOC(%)`; writes 0-85 + 18kPV manual p.49 Discharge-page figure, same label and unit; manual text silent; no Modbus PDF row past HR 198) | no | high (Monitor Center Overview p.26, p.40 "Smart Load Stop SOC (%) / Volt (V)"; was medium: 6000XP manual p.50 setting 31 smart load off SOC 0-100 %, default 60 % (= emulated code default 60); served from byte `0x200063f7` raw; LCD untraced; writes (`tools/write6k.py`) accept 0 % up to HR 215 − 5 %; the manual says 0-100 %) | HMI trace | — | — | — |
| HR 217 | SmartLoadStartPVPower | Smart load start PV power | kW | 0.1 | 1 | yes | high (HMI `Start PV Power:` 0.1 kW + 12000XP manual p.58/p.71; Modbus PDF silent) | yes | high (LCD Discharge › Smart load `Start PV power (kW)`, 0.1 kW; writes 0-255 + 18kPV manual p.49 Discharge-page figure, same label and unit; manual text silent; no Modbus PDF row past HR 198) | no | high (Monitor Center Overview p.26, p.40 "Start PV Power (kW)"; was medium: 6000XP manual p.50 setting 31 PV power 0-25.5 kW (0.1 kW steps implied), default printed `.05kW` (emulated code default 5 = 0.5 kW); Lux SNA-US 6000 manual p.37 setting 31 `Smart Load PV Power` 0-25.5 kW, default 0.5 kW, and p.16 web `Start PV Power(kW)` [0,25.5]: the EG4 figure is a typo for 0.5 kW; served from byte `0x200063f8` raw; LCD untraced; writes (`tools/write6k.py`) accept 0-255 (0-25.5 kW), the manual's range) | HMI trace | — | — | — |
| HR 218 | PeakShavingStartSOC2 | Peak-shaving start SOC 2 (18kPV) | % | 1 | 0 | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | high (LCD `Start SOC2(%)` + 18kPV manual p.55; writes 11-100) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 219 | PeakShavingStartVolt2 | Peak-shaving start voltage 2 (18kPV) | V | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | high (LCD `Start Volt2(V)` + 18kPV manual p.55; writes 401-590) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 220 | ACCoupleStartSOC | AC couple start SOC | % | 1 | 0 | yes | high (drawer trace + unseeded screen shows the getter's boot value = 12000XP manual default p.59; not seeded; Modbus PDF silent) | yes | high (LCD AC-couple `Start SOC(%)`, writes 0-100; 18kPV manual p.29 describes AC-couple start/end SOC and voltage, p.49 figure shows the fields) | no | high (Monitor Center Overview p.26, p.39 "AC Couple Start Volt(V)/SOC (%)"; was medium: 6000XP manual p.51 setting 32 AC couple start SOC 0-101 %, default 50 % (= emulated code default 50); served from byte `0x200063fe` raw; LCD untraced; writes (`tools/write6k.py`) accept 0 % up to HR 221; the manual says 0-101 %) | HMI trace | — | — | — |
| HR 221 | ACCoupleEndSOC | AC couple end SOC | % | 1 | 0 | yes | high (drawer trace + unseeded screen shows the getter's boot value = 12000XP manual default p.59; not seeded; Modbus PDF silent) | yes | high (LCD AC-couple `End SOC(%)`, default 255, writes 101-255; 18kPV manual p.29 describes AC-couple start/end SOC and voltage, p.49 figure shows the fields) | no | high (Monitor Center Overview p.26, p.39 "AC Couple Stop Volt(V)/SOC (%)"; was medium: 6000XP manual p.52 setting 32 AC couple end SOC 0-101 %, default 90 % (= emulated code default 90); served from byte `0x200063ff` raw; LCD untraced; writes (`tools/write6k.py`) accept HR 220 up to 101 %, the manual's top) | HMI trace | — | — | — |
| HR 222 | ACCoupleStartVolt | AC couple start voltage | V | 0.1 | 1 | yes | high (HMI `AC Couple Start Volt:` 0.1 V + 12000XP manual p.59/p.70; Modbus PDF silent) | yes | high (LCD AC-couple `Start Volt(V)`, 0.1 V, writes 400-595; 18kPV manual p.29 describes AC-couple start/end SOC and voltage, p.49 figure shows the fields) | no | high (Monitor Center Overview p.26, p.39 "AC Couple Start Volt(V)/SOC (%)"; was medium: 6000XP manual p.51 setting 32 AC couple start voltage 40-59 V, default 50 V (= emulated code default 500); served from u16 `0x200063fa` raw; LCD untraced; writes (`tools/write6k.py`) accept 40.0 V up to HR 223; the manual says 40-59 V) | HMI trace | — | — | — |
| HR 223 | ACCoupleEndVolt | AC couple end voltage | V | 0.1 | 1 | yes | high (HMI `AC Couple End Volt:` 0.1 V + 12000XP manual p.59/p.70; Modbus PDF silent) | yes | high (LCD AC-couple `End Volt(V)`, 0.1 V, writes 615-800; 18kPV manual p.29 describes AC-couple start/end SOC and voltage, p.49 figure shows the fields) | no | high (Monitor Center Overview p.26, p.39 "AC Couple Stop Volt(V)/SOC (%)"; was medium: 6000XP manual p.52 setting 32 AC couple end voltage 40-59 V, default 54 V (= emulated code default 540); served from u16 `0x200063fc` raw; LCD untraced; writes (`tools/write6k.py`) accept HR 222 up to 59.0 V, the manual's top) | HMI trace | — | — | — |
| HR 224 | (unknown) | runtime word `0x2000d0ea` | — | 1 | 0 | no | low (firmware trace only, meaning unknown) | no | low (served from `0x20009958`; writes refused) | no | low (Modbus PDF only: served from u16 `0x20006b3e` raw; 6000XP manual silent; writes (`tools/write6k.py`): every value is refused (exception 3, illegal value)) | firmware trace | — | — | — |
| HR 225 | (unknown) | settings word `+0x2c` | — | 1 | 0 | no | low (firmware trace only, meaning unknown) | no | low (stored as u16 `0x200089fe`, any word; no LCD field) | no | low (Modbus PDF only: served from u16 `0x200063d5` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word) | firmware trace | — | — | — |
| HR 226 b2 | GridCTConnection | Grid CT connection | bool | — | — | yes | high (name/values: HMI `Grid CT Connection:` checkbox, Application p3, rendered when seeded (`0x2000c87f` bit 18, served as HR 226 b2) + Lux SNA-US 12K manual p.33 Application (3) enable of the CT function on the grid side; 12000XP manual silent — its Application tab and §16.2 have no Hybrid page; Modbus PDF has no row) | no | low (stored in `0x200089e2`; no LCD field) | no | low (Modbus PDF only: served from u32 `0x200063cf` + byte `0x20006bdf` high half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 226 b3 | RunWithoutGrid | Run without grid (18kPV) | bool | — | — | no | low (not in the 12000XP trace) | yes | high (LCD Advanced (p19) `Run without grid` checkbox, bit traced to `5110` bit 12 + 18kPV manual p.50 Advanced-page figure shows the same checkbox; manual text doesn't define it; Modbus PDF silent) | no | low (Modbus PDF only: served from u32 `0x200063cf` + byte `0x20006bdf` high half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 226 b4 | NPEConnectInner | N-PE connect (inner) | bool | — | — | yes | high (HMI `N-PE Connect (Inner):` + 12000XP manual p.54 / p.67; Modbus PDF silent) | no | low (stored in `0x200089e2`; no LCD field) | no | high (Monitor Center: 6000XP manual v1.1.7 p.21 web setting `N-PE Connect (Inner)` (a Monitor Center chapter); was medium: 6000XP manual p.47 setting 26 `Neutral-Ground Bonding`, default enable (emulated code default 0 differs); served from u32 `0x200063cf` + byte `0x20006bdf` high half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared; manual v1.1.7 p.21 (to v1.3.1) names the web setting `N-PE Connect (Inner)`, the Modbus PDF's name; v1.6.0 on calls it `N-PE Bond`; Lux SNA-US 6000 manual p.35 setting 26 `N-PE Connect Function`, the Modbus PDF's name); default disable ([factory restore](provenance.md#6000xp-factory-restore-defaults) trace: `All to Default` rebuilds the word at `0x200063cf` from zero, keeping only HR 226 bits 5-6, so bit 4 is clear on every grid-type selector; agrees with Lux p.35, so Lux wins over 6000XP manual v1.7.3 p.47's enable, see [Q32](../../31-factory-quirks.md)) | HMI trace | — | — | — |
| HR 226 b15 | GenQuickChargeStart | Generator quick charge start | bool | — | — | no | medium (HMI `Gen Quick Charge Start:` render only; 12000XP manual silent, incl. Fig 14.24 and §16.3) | no | low (stored in `0x200089e2`; no LCD field) | no | low (Modbus PDF only: served from u32 `0x200063cf` + byte `0x20006bdf` high half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | firmware trace | — | — | — |
| HR 227 | SystemChargeSOCLimit | System charge SOC limit | % | 1 | 0 | yes | high (Monitor Center Overview p.21, p.37 "System Charge SOC Limit(%)"; was medium: HMI `System Charge SOC Limit:` render only; 12000XP manual silent, incl. Fig 14.22 and §16.3) | no | low (firmware only: byte `0x20008a4e`, default 101, writes 10-255; no LCD field, 18kPV manual silent) | yes | high (Monitor Center Overview p.21, p.37 "System Charge SOC Limit(%)"; was medium: LCD trace: setting 36 `batChg`, second view, area 3 (battery): seeding byte `0x2000692e` (bits 16-23 of the same u32) with 37/86 shows 37/86 (%; code default 101); served from u32 `0x2000692c` bits 16-23; 6000XP manual silent (setting 36 is not in the v1.7.3 manual's list); `tools/seg6k.py`; writes (`tools/write6k.py`) accept 10-101 %) | HMI trace | — | — | — |
| HR 228 | SystemChargeVoltLimit | System charge voltage limit | V | 0.1 | 1 | yes | high (Monitor Center Overview p.21, p.37 "System Charge Volt Limit(V)"; was medium: HMI `System Charge Volt Limit:` render only; 12000XP manual silent, incl. Fig 14.22 and §16.3) | no | high (Monitor Center Overview p.21, p.37 "System Charge Volt Limit(V)"; was medium: firmware bounds + Modbus PDF: u16 `0x20008a4c`, default 595, writes 400-595 (`tools/write6k.py --18kpv`) = 40.0-59.5 V, a battery-voltage window that fits the PDF's charge-voltage limit; no LCD field, 18kPV manual silent) | yes | high (Monitor Center Overview p.21, p.37 "System Charge Volt Limit(V)"; was medium: LCD trace: setting 36 `batChg`, first view, area 3 (battery): seeding the low byte of u32 `0x2000692c` with 37/86 shows 54.9/59.8 (register × 0.1 V; code default 595 = 59.5); served from u32 `0x2000692c` low half; 6000XP manual silent (setting 36 is not in the v1.7.3 manual's list); `tools/seg6k.py`; writes (`tools/write6k.py`) accept 40.0-59.5 V) | HMI trace | — | — | — |
| HR 229 | (unknown) | settings word `+0x84` | — | 1 | 0 | no | low (firmware trace only; boot 360) | no | n/a (not served: reads constant 0, writes refused) | no | low (Modbus PDF only: served from u16 `0x20006430` raw; 6000XP manual silent; writes (`tools/write6k.py`): 1..65535; anything else gets exception 3, illegal value) | firmware trace | — | — | — |
| HR 232 | PeakShavingPower2 | Grid peak-shaving power 2 (18kPV) | kW | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | high (LCD `Power2(kW)` + 18kPV manual p.55 "Grid Peak-Shaving Power2(kW)"; **writes need HR 179 bit 7**, then 0-255) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 234 | (unknown) | runtime word `0x2000d178` | — | 1 | 0 | no | low (firmware trace only) | no | low (served from `0x20008a52`; writes refused) | no | low (Modbus PDF only: served from u16 `0x20006bc8` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word) | firmware trace | — | — | — |
| HR 237 | GenCoolTime | Generator cool-down time | min | 0.1 | 1 | yes | high (Monitor Center Overview p.24, p.38 "Generator Cool-Down Time(Min)", in minutes as the render shows; was medium: HMI `Gen Cool Time:` render only; 12000XP manual silent, incl. Fig 14.24 and §16.3) | no | low (firmware only: byte `0x20008a4f`, default 4, writes 1-255; no LCD field, 18kPV manual silent) | no | low (Modbus PDF only: served from u32 `0x20006918` bits 24-31; 6000XP manual silent; writes (`tools/write6k.py`): 0..255; anything else gets exception 3, illegal value) | HMI trace | — | — | — |
| HR 246 lo b0 | Fan3Slope | Fan 3 slope enable | bool | — | — | no | medium (firmware trace + 12000XP manual text "Fan1 – Fan5", p.59; on no HMI page by fixed layout, absent from 12000XP manual Fig 14.27, not read by the fan task — stored and served only) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | firmware trace | — | — | — |
| HR 246 lo b1-7 | Fan3MaxSpeed | Fan 3 max speed | % | 1 | 0 | no | medium (same; write range 10-100 probed) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | firmware trace | — | — | — |
| HR 246 hi b0 | Fan4Slope | Fan 4 slope enable | bool | — | — | yes | high (seeded render + 12000XP manual Fig 14.27 row; Modbus PDF silent) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 246 hi b1-7 | Fan4MaxSpeed | Fan 4 max speed | % | 1 | 0 | yes | high (seeded render + 12000XP manual Fig 14.27; write range 10-100 = 12000XP manual p.71; Modbus PDF silent) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 247 b0 | Fan5Slope | Fan 5 slope enable | bool | — | — | yes | high (seeded render + 12000XP manual Fig 14.27 row; Modbus PDF silent) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 247 b1-7 | Fan5MaxSpeed | Fan 5 max speed | % | 1 | 0 | yes | high (seeded render + 12000XP manual Fig 14.27; write range 10-100 = 12000XP manual p.71; HR 247 bits 8-15 ignored on write; Modbus PDF silent) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 253 | RecoveryThresholdSOC | Discharge recovery threshold SOC | % | 1 | 0 | yes | high name, medium default (Monitor Center: 12000XP manual §16.4 p.70 discharge resumes above the cut-off SOC by a margin, and Monitor Center Overview p.37 "SOC Hysteresis(%)"; default stays medium: the manual's +5 % is not the boot 10 %; was medium: drawer trace + unseeded screen `10%` = getter boot 10; 12000XP manual silent on the field, and its resume behaviour (+5 %, p.70) doesn't match the boot 10 %) | no | n/a (not served: reads constant 0, writes refused) | no | high (Monitor Center: 6000XP manual v1.6.3 p.26, p.31 On Grid EOD resume margin (End User / Installer Settings, a Monitor Center chapter); was medium: 6000XP manual v1.6.3 p.26 and p.31 (On Grid EOD, also v1.3-v1.6.0): discharge resumes when SOC is above EOD SOC + 10 %, and v1.7.3 p.2 spec table: low-DC cut-off return SOC = cut-off SOC + 10 %; both give the code default 10 %; firmware bounds: writes accept 2-100 % (`tools/write6k.py`); served from u32 `0x20006918` bits 8-15; LCD untraced) | HMI trace | — | — | — |
| HR 254 | RecoveryThresholdVolt | Discharge recovery threshold voltage | V | 0.1 | 1 | yes | high name, medium default (Monitor Center: 12000XP manual §16.4 p.70 resume margin above the cut-off voltage, and Monitor Center Overview p.37 "Volt Hysteresis(V)"; default stays medium: the manual's +2 V is not the boot 3.0 V; was medium: HMI render only; 12000XP manual names only a +2 V resume behaviour (p.58, p.70), not the field, and boot is 3.0 V) | no | n/a (not served: reads constant 0, writes refused) | no | high (Monitor Center: 6000XP manual v1.6.3 p.26, p.31 On Grid EOD resume margin (End User / Installer Settings, a Monitor Center chapter); was medium: 6000XP manual v1.6.3 p.26 and p.31 (On Grid EOD, also v1.3-v1.6.0): discharge resumes when the battery is above EOD voltage + 3 V, and v1.7.3 p.2 spec table: lead-acid low-DC cut-off return voltage = cut-off + 3 V; both give a 3 V margin, which is the code default 30 (3.0 V); the manual gives the margin, not a setting for it; served from byte `0x20006918` raw; LCD untraced; writes (`tools/write6k.py`): 10..250; anything else gets exception 3, illegal value) | HMI trace | — | — | — |
| HR 255 | (unknown) | runtime byte `0x2000d190` | — | 1 | 0 | no | low (firmware trace only) | no | n/a (not served: reads constant 0, writes refused) | no | low (Modbus PDF only: served from byte `0x20006bdd` raw; 6000XP manual silent; writes (`tools/write6k.py`): every value is refused (exception 3, illegal value)) | firmware trace | — | — | — |
| other 199-252 | — | not served | — | — | — | no | n/a (reads constant 0 on ceaa-07xx) | — | — | no | n/a (not served: constant 0 on ccaa-xx12xx) | firmware trace | no | no | no |

### Per-source detail

Modbus PDF column omitted: the Modbus PDF stops at HR 198 (Modbus PDF p.26) for every row.

| field | attribute | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|
| HR 201 | name / unit | `PVChg First Stop Volt:` Application p2/4; 0.1 V, 1 dp (`56.7V` from 567; boot `59.5V`) | not described (the 12000XP manual's Application tab p.54 shows only AC First on p2; Fig 14.20 has no PVChg rows; §16.2 silent) | medium |
| HR 204 | name / unit | no row of its own: same RAM `0x2000c8cc` as HR 147, whose `Lead-acid Capacity:` (Common p1, lead-acid) writes it and `BatCapacity` (Data › Battery p2) renders it, see [HR147_148](HR147_148-battery-capacity.md#trace-evidence) | "Lead-acid Capacity" (§16.1, p.66); no unit given | high (name); medium (unit) |
| HR 213/214 | name / unit / default | `Smart Load Start Volt:` / `Smart Load End Volt:` DisCharge p2 (Volt mode); 0.1 V, 1 dp (`53.1V`/`49.7V`) | "Smart Load Start Volt" 54 V / "End Volt" 48 V (p.58, Fig 14.25; p.71) — = boot 540/480 | high |
| HR 215/216 | name / unit / default | `Smart Load Start SOC:` / `End SOC:` DisCharge p2 (SOC mode); 1 % (boot screen `90%`/`60%`) | 90 % / 60 % (p.58; p.71) | high (not seeded) |
| HR 217 | name / unit | `Start PV Power:` DisCharge p2; 0.1 kW, 1 dp (boot raw 5 → `0.5kW`) | "Start PV Power" 0.5 kW (p.58; p.71) | high |
| HR 220/221 | name / unit / default | `AC Couple Start SOC:` / `End SOC:` DisCharge p3 (SOC mode); 1 % (boot screen `50%`/`90%`) | 50 % / 90 % (p.59; p.70-71) | high (not seeded) |
| HR 222/223 | name / unit / default | `AC Couple Start Volt:` / `End Volt:` DisCharge p3 (Volt mode); 0.1 V (`50.5V`/`54.5V`) | 50.0 V / 54.0 V (p.59; p.70-71) — = boot 500/540 | high |
| HR 226 b2 | name | `Grid CT Connection:` Application p3 (✓ when seeded; checking it reveals `CT Sample Ratio` and `CT Direction Reversed` rows) | not described (Application tab has only 3 pages, no Hybrid page; §16.2 silent) | medium |
| HR 226 b4 | name | `N-PE Connect (Inner):` Application p1 (✓ when seeded) | N-PE connect on the Application tab (p.54) | high |
| HR 226 b15 | name | `Gen Quick Charge Start:` Charge p3 (✓ when `0x2000d192 = 1`) | not described (Charge p3 text and Fig 14.24 p.57 end at Max. Gen Input Power; §16.3 p.69 lists Generator Boost only) | medium |
| HR 227 | name / unit | `System Charge SOC Limit:` Charge p1; 1 % (`87%`; boot `101%`) | not described (Charge p1 text and Fig 14.22 p.55 show only the current limit and lead-acid voltages; §16.3 Fig 16.3 p.68 silent) | medium |
| HR 228 | name / unit | `System Charge Volt Limit:` Charge p1; 0.1 V (`57.3V`; boot `59.5V`) | not described (as HR 227) | medium |
| HR 237 | name / unit | `Gen Cool Time:` Charge p3; 0.1 min, 1 dp (`4.2Min` from 42) | not described (as HR 226 b15; searched cool, cool-down) | medium |
| HR 246 hi / 247 (Fan4, Fan5) | name / encoding | `Fan4 Slope:` / `Fan4 Max Speed:` (Other row 4), `Fan5 …` (row 5); seeded `0x58` → `Fan4 ☐ 44%`, `0x6f` → `Fan5 ✓ 55%` (also earlier `(33<<1)|1` → ✓ 33 %, `(22<<1)` → ☐ 22 %) | Fig 14.27 "Other Tab" (printed p.59) shows these rows by name; text "Fan1 – Fan5 Slope / Max Speed" (p.59); §16.5 "Fan 1 – 5 Max Speed", 10-100 % (p.71) | high |
|  | range | Modbus write 10-100 % per byte, slope free (probed); HMI editor 10-100 %, step 5 (drawer args, same `sub_08006a38` call as Fan1) | 10-100 % (p.71); 0-100 % (p.59) | high for 10-100 (= p.71) |
| HR 246 lo (Fan3) | name / encoding | field-table entries 23/24 `Fan3 Max Speed:` / `Fan3 Slope:` with working drawers/editors (`sub_08008394`/`sub_080083d8`, `0x2000c885`), but **no page draws them**: seeded `0x43` (✓ 33 %) appears on no Settings screen | named only inside the text range "Fan1 – Fan5" (p.59) and "Fan 1 – 5" (p.71); Fig 14.27 has no Fan3 row | medium (firmware trace + 12000XP manual text; no traced HMI render is possible, and the manual figure omits it) |
|  | use | not read by the fan task `sub_080172d0`; only by the HR getter, default init, boot sanitizer and the unused drawers | — | — (stored, served, validated; no effect on this model) |
| HR 253 | name / unit | `Recovery Threshold SOC:` DisCharge p1 (SOC mode); 1 % (boot `10%`) | resume after "+5 %" (p.70, Discharge Cut-off SOC) — behaviour, not the field, and 5 % ≠ boot 10 %; Fig 14.26 (p.58) and Fig 16.4 (p.70) have no Recovery row | medium |
| HR 254 | name / unit | `Recovery Threshold Volt:` DisCharge p1 (Volt mode); 0.1 V (`2.7V` from 27; boot 30 = 3.0 V) | "force charge +2 V" behaviour (p.58, p.70) — not the field, and 2 V ≠ boot 3.0 V | medium |

### Trace evidence

- **Modbus end (bit-walks of `sub_0801d48c`):** each RAM bit of the sources above maps to the stated register bit; byte-wide sources fill bits 0-7; HR 226 takes `0x2000c87f` bits 16-31 and ORs `0x2000d192` bit 0 into bit 15; HR 227 = `0x2000cddc` bits 16-23; HR 237/253/254 = bytes 3/1/0 of `0x2000cdc8`.
- **HMI end:** Settings field table `0x200008d0` (122 entries × 0x1c; label pointer `+8`, value drawer `+0xc`; labels assigned by `sub_0800593e`). Drawers: 46 `System Charge Volt Limit` `sub_08009af4` (`0x2000cddc` u16, 400-595, fmt 6); 47 `System Charge SOC Limit` `sub_08009b54` (`>>16 & 0xff`, 10-101); 48/49 `PVChg First Stop Volt/SOC` `sub_08009ba8`/`sub_08009c04` (`0x2000cdd4` u16 / `>>16 & 0xff`); 58 `Recovery Threshold SOC` `sub_0800a370` (`ubfx 0x2000cdc8, #8, #8`, 2-100); 59 `Recovery Threshold Volt` `sub_0800a3c4` (byte 0, 10-250, fmt 6); 102 `Gen Cool Time` `sub_08008650` (`>> 24`, 0-999, fmt 0x17); 15 `Buzzer On ExCfg Enable` `sub_080085c2` (`(w << 8) >> 24` = bits 16-23); 61 `Start PV Power` `sub_08009fc2` (`0x2000c8a8`, 0-255); 63-66 Smart Load V/SOC `sub_0800a054`… (`0x2000c8a2/a4/a6/a7`); 68-71 AC Couple `sub_0800a210`/`sub_0800a270`/`sub_0800a2d0`/`sub_0800a326` (`0x2000c8aa/ac/ae/af`); 108 `Gen Quick Charge Start` `sub_0800909a` (`0x2000d0e4+0xae` = `0x2000d192`); 32 `Grid CT Connection` `sub_08008090` (`0x2000c87f` bit 18); 39 `N-PE Connect (Inner)` `sub_08008854` (bit 20); 25-28 Fan4/Fan5 (`0x2000c87d`/`0x2000c87e`); 23/24 Fan3 (`0x2000c885`). Fan3's entries are drawn by no page: the Other page `sub_0800d5dc` draws ids 0x11, 0x14/0x13, 0x16/0x15, 0x1a/0x19, 0x1c/0x1b without branching, and no `sub_08010760` call site passes 0x17/0x18 (details in [HR176_180](HR176_180-power-caps-fans-FunctionEn2.md#trace-evidence)).
- <a id="render-checks"></a>**Render checks** (factory HMI in the emulator, RAM seeded after boot):
  - Charge p1: `0x2000cddc = (87<<16)|573` → `System Charge Volt Limit: 57.3V`, `System Charge SOC Limit: 87%`.
  - Application p2: `0x2000cdd4 = (88<<16)|567` → `PVChg First Stop Volt:56.7V`, `PVChg First Stop SOC: 88%`.
  - Common p2: `0x2000cdc8 = (42<<24)|(1<<16)|(33<<8)|27` → `Buzzer On ExCfg Enable: ✓`; Charge p3 → `Gen Cool Time: 4.2Min`.
  - Charge p3: `0x2000d192 = 1` → `Gen Quick Charge Start: ✓`.
  - Application p1/p3: `0x2000c881 = 0x14` (HR 226 b2, b4) → `N-PE Connect (Inner): ✓`, `Grid CT Connection: ✓`.
  - Other: fans as above; plus all five fans seeded at once (`0x2000c885 = 0x43`, `0x2000c87d = 0x58`, `0x2000c87e = 0x6f`) → `Fan4 ☐ 44%`, `Fan5 ✓ 55%`, and Fan3's 33 % on no screen.
  - DisCharge p1-p3, **Volt mode** (`0x2000c88f = 0x80`): `0x2000c8da = 455` → `Battery Warning Volt: 45.5V` (HR 162); `0x2000c8de = 410` → `Discharge Cut-off Volt: 41.0V` (HR 100); `0x2000c903 = 467` → `On Grid EOD Volt: 46.7V` (HR 169); `0x2000cdc8` byte 0 = 27 → `Recovery Threshold Volt: 2.7V`; `0x2000c880 = 0xA0` → `Smart Load Enable ✓`, `Grid Always On ✓`, `AC Couple Enable ☐` (HR 179 b13/b15 set, b11 clear); `0x2000c8a2/a4 = 531/497` → `53.1V`/`49.7V`; `0x2000c8aa/ac = 505/545` → `50.5V`/`54.5V`.
  - DisCharge **SOC mode**: seeded renders did not reach the page in the harness (the route landed on the Other page content three times — a harness gap, see provenance.md › Harness limits). The SOC fields rest on the drawer trace plus the unseeded crawl, which shows exactly the getter's boot values: `Battery Warning SOC 20%` (HR 164), `Recovery Threshold SOC 10%` (HR 253), Smart Load `0.5kW` / `90%` / `60%` (HR 217/215/216), AC Couple `50%` / `90%` (HR 220/221).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 199 256 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

The Modbus PDF stops at HR 198, before this whole block, so no 18kPV row here can be very high. A row is rated **high** where the LCD trace and the 18kPV manual agree. The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with the same label counts as manual agreement even when the text skips it. This pass found the LCD pages for every LCD-traced row in those figures: Charge › Charge first (PV) (p.48 figure, HR 201), Discharge › Forced discharge (p.48 figure, HR 202), Discharge › Grid peak-shaving + Smart load (p.49 figure, HR 206-219, 232), Charge › AC couple (p.49 figure and p.29 text, HR 220-223), Advanced (p.50 figures, HR 203-205, HR 226 b3). Rows with no LCD field (HR 227, 228, 237) are **low** on the 18kPV: the firmware serves and range-checks them, but neither the LCD nor the 18kPV manual names them (searched: system charge, charge limit, cool, cool-down, quick charge).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 201 | u16 `0x20008a08` | `5170` | Charge › Charge first (PV) (p26, p33) `Stop charge first Volt(V)`, 2.1 (the Lead-acid block is lower on the same page) |
| HR 204 | u16 `0x20008992` | `510C` | Advanced (p43-p45) `Lead capacity(Ah)`, s16 4.0 |
| HR 213 / 214 | u16 `0x20008a2c` / `0x20008a2e` | `5117` / `5119` | Discharge › Smart load (p52, p53) `Smart load start/end Volt(V)`, 2.1 |
| HR 215 / 216 | bytes `0x20008a29` / `0x20008a2a` | `5118` hi / lo | `Smart load start/end SOC(%)`, 3.0 |
| HR 217 | byte `0x20008a2b` | `5172` low byte | `Start PV power (kW)`, 2.1 |
| HR 220 / 221 | bytes `0x20008a34` / `0x20008a35` | `5151` hi / lo | Charge › AC couple (p50, p51) `Start SOC(%)` / `End SOC(%)`, 3.0 |
| HR 222 / 223 | u16 `0x20008a30` / `0x20008a32` | `514F` / `5150` | AC-couple `Start Volt(V)` / `End Volt(V)`, 2.1 |

**18kPV-only registers.** They read 0 on the 12000XP image, and the 12000XP trace didn't name them. Their summary rows use our own field names, since the Modbus PDF has no rows for them. All are proven by the seeded trace:

| reg | RAM | VP | LCD | writes (defaults) |
|---|---|---|---|---|
| HR 202 | u16 `0x20008a10` | `5174` | Discharge › Forced discharge (p22, p30) `Stop discharge Volt(V)`, s16 2.1 | 400-560 |
| HR 203 | byte `0x200089a7` | `5176` low byte | Advanced (p43-p45) `Grid regulation` drop-down: 32 options (icons 340-371: 0 `UL1741&IEEE1547`, 1 `HECO`, 2 `USA(rule21)`, … 31 `Regulation6`) | gated by HR 1 bit 3 (see below) |
| HR 205 | byte `0x200089a1` | `5112` low byte | Advanced (p43-p45) `Grid type`: 0 `240V/120V`, 1 `208V/120V`, 2 `240V`, 3 `230V`, 4 `200V/100V` | gated by HR 1 bit 3 (see below) |
| HR 206 / 232 | bytes `0x20008a06` / `0x20008a07` | `516F` hi / `5172` hi | Discharge › Grid peak-shaving (p52, p53) `Power1(kW)` / `Power2(kW)`, 2.1 | 0-255, only while HR 179 bit 7 (peak-shaving) is set |
| HR 207 / 218 | bytes `0x20008a20` / `0x20008a38` | `5114` lo / `516F` lo | `Start SOC1(%)` / `Start SOC2(%)` | 11-100 |
| HR 208 / 219 | u16 `0x20008a1e` / `0x20008a36` | `5115` / `511C` | `Start Volt1(V)` / `Start Volt2(V)`, 2.1 | 401-590 |
| HR 209-212 | hour/minute byte pairs `0x20008a21`-`0x20008a28` | `5177`-`517A` (swapped) | `Time1` start/end, `Time2` start/end | hour ≤ 23, minute ≤ 59 |

**Write gates** (found by diffing the write handler's executed path for an accepted and a refused value):

- **HR 203 and HR 205 depend on HR 1 bit 3** (settings byte `0x200088ee`). It's a factory flag, not a setting, and appears to mark split-phase (US) hardware:

  | HR 1 bit 3 | HR 203 accepts | HR 205 accepts |
  |---|---|---|
  | set | 0 UL1741&IEEE1547, 1 HECO, 2 USA(rule21), 5 PR-LUMA, 6 KIUC | 0 240V/120V, 1 208V/120V |
  | clear | 3 SouthAfrica, 4 General, 7-31 (the rest) | 3 230V, 4 200V/100V |

  - Grid type 2 (`240V`) is accepted with neither setting.
  - Writing HR 205 = 0 also sets the EPS voltage (HR 90) to 240.
  - The emulator boots with the flag clear, which is why my earlier probe saw "refused". A US 18kPV would normally have it set; reading HR 1 on a unit would confirm this.
- **HR 206 and HR 232 need peak-shaving enabled.** The handler accepts a value ≤ 255 only while HR 179 bit 7 (`Grid peak-shaving`) is set; otherwise every write gets an exception. So the order is: enable peak-shaving, then write the power limits. Standby (HR 21 bit 9) makes no difference. The other peak-shaving registers (SOC, voltage and the windows) are writable either way.

- These are the 18kPV's grid peak-shaving settings. The 18kPV manual describes them as "Start Peak-Shaving Volt 1/2" and "T1/T2 Start" (p.55); its p.49 figure shows the LCD labels `Power1/2(kW)`, `Start SOC1/2(%)`, `Start Volt1/2(V)`, `Time1/2`. The enable is HR 179 bit 7 ([`HR176_180`](HR176_180-power-caps-fans-FunctionEn2.md#18kpv)).
- **HR 226 bit 3** drives `5110` bit 12, the **Advanced** page's (p19) `Run without grid` checkbox (biticon at (555,335), right of the label; an earlier note here said Basic). The 18kPV manual's second Advanced-page figure (p.50) shows the same checkbox; its text doesn't describe it. Bits 2, 4 and 15 reach no VP (the 18kPV Advanced page's `CT direction reversed` / `Meter or CT` are other fields).
- **HR 221's write range:** with the defaults (start SOC 100, end 255) it accepts 101-255. Whether 255 means "off" on the 18kPV isn't settled.
- **Not served:** HR 199, 229-231, 235, 238-240, 243 and 246-255 read 0 and refuse writes. That includes the fan bytes HR 246/247 and the recovery thresholds HR 253/254.
- **Served, no LCD field, not rated here:** `trace18k.py hr 199 256` also finds RAM behind HR 200 (`0x20009b0d`), 233 (`0x20008a50`), 236 (`0x200089e1`), 241 (`0x20008a54`), 242 (`0x20008a56`, boot 300), 244 (`0x20009ae3`) and 245 (`0x200099c2`); no VP reads them and nothing names them, so they stay in the `other 199-252` row.

### Terminology / discrepancies

- No Modbus PDF names exist for HR 199-255; the field names are ours, from HMI/LCD labels.
- **HR 201:** 12000XP HMI `PVChg First Stop Volt`, 18kPV LCD `Stop charge first Volt(V)`, 18kPV manual "Stop PV Charge Priority Volt(V)" (p.48) — the same setting (target battery voltage that ends PV-charge-first).
- **HR 226 bit 15 is not in the settings word:** it comes from the runtime byte `0x2000d192` (written by the quick-charge editor and by `sub_0801887c`), i.e. a command/state flag rather than a persisted setting.
- **HR 204 duplicates HR 147** (same RAM `0x2000c8cc`).
- **`System Charge SOC Limit` (HR 227) and `PVChg First Stop SOC` (HR 75) default to 101 %**, the editors' "disabled" sentinel (max 101).
- HR 224/225/229/234/255 are served but no HMI field, Modbus PDF row or manual entry names them.
- The Modbus PDF's `BatLowBack*` (HR 163/165, "recovery point") and the HMI's `Recovery Threshold SOC/Volt` (HR 253/254) are different registers on this image — the latter is a *margin* (default 10 % / 3.0 V), not an absolute level. The 12000XP manual's resume rule (+2 V after a voltage cut-off, p.58/p.70; +5 % after an SOC cut-off, p.70) doesn't match those defaults, so it isn't counted as manual agreement for HR 253/254 (and isn't a conflict either: the manual never names the field).

### Runtime behaviour of the Smart Load / AC Couple thresholds (12000XP, dynamic)

The factory controllers were driven through these thresholds over Modbus (details
in [IR153_235 › controller test](IR153_235-beyond-spec.md#smart-load-port-controllers-vs-the-manual-dynamic-test)).
Ratings are unchanged; these are the comparison semantics a reimplementation
needs.

- **Volt vs SOC:** HR 120 DischgCtrlType selects the pair. Use Volt reads the
  battery voltage truncated to 0.1 V; Use SOC reads the BMS SOC, and a BMS that
  is offline clears the latch.
- **HR 213 / 215 (Smart Load start):** on at value **≥** start.
- **HR 214 / 216 (Smart Load end):** off at value **<** end. At exactly the end
  value it stays on.
- **HR 217 (Start PV power):** engaged while ⌊PV / 100 W⌋ > HR 217, checked on
  every pass. With HR 217 = 5 that is 600 W on, 599 W off. The check is skipped
  in Battery off-grid and PV off-grid.
- **HR 222 / 220 (AC Couple start):** on at value **≤** start.
- **HR 223 / 221 (AC Couple end):** off at value **≥** end. The AC Couple
  controller only engages in Battery off-grid, except with HR 21 b15 Export to
  Grid on (on-grid states).
- **No engage delay on the ARM:** a controller engages on the next control pass.

### Monitor Center (2026-12)

Raised from medium to high under the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision, 2026-12): a concept a Monitor Center document defines, expands on or mentions raises a medium field to high. The per-source tables above predate it.

- **HR 201** `PVChgFirstStopVolt`, 12000XP: Monitor Center Overview p.23 "PV Charge Priority Stop Volt (V)".
- **HR 201** `PVChgFirstStopVolt`, 6000XP: Monitor Center Overview p.23 "PV Charge Priority Stop Volt (V)".
- **HR 213** `SmartLoadStartVolt`, 6000XP: Monitor Center Overview p.26, p.40 "Smart Load Start SOC (%) / Volt (V)".
- **HR 214** `SmartLoadEndVolt`, 6000XP: Monitor Center Overview p.26, p.40 "Smart Load Stop SOC (%) / Volt (V)".
- **HR 215** `SmartLoadStartSOC`, 6000XP: Monitor Center Overview p.26, p.40 "Smart Load Start SOC (%) / Volt (V)".
- **HR 216** `SmartLoadEndSOC`, 6000XP: Monitor Center Overview p.26, p.40 "Smart Load Stop SOC (%) / Volt (V)".
- **HR 217** `SmartLoadStartPVPower`, 6000XP: Monitor Center Overview p.26, p.40 "Start PV Power (kW)".
- **HR 220** `ACCoupleStartSOC`, 6000XP: Monitor Center Overview p.26, p.39 "AC Couple Start Volt(V)/SOC (%)".
- **HR 221** `ACCoupleEndSOC`, 6000XP: Monitor Center Overview p.26, p.39 "AC Couple Stop Volt(V)/SOC (%)".
- **HR 222** `ACCoupleStartVolt`, 6000XP: Monitor Center Overview p.26, p.39 "AC Couple Start Volt(V)/SOC (%)".
- **HR 223** `ACCoupleEndVolt`, 6000XP: Monitor Center Overview p.26, p.39 "AC Couple Stop Volt(V)/SOC (%)".
- **HR 226 b4** `NPEConnectInner`, 6000XP: 6000XP manual v1.1.7 p.21 web setting `N-PE Connect (Inner)` (a Monitor Center chapter).
- **HR 227** `SystemChargeSOCLimit`, 12000XP: Monitor Center Overview p.21, p.37 "System Charge SOC Limit(%)".
- **HR 227** `SystemChargeSOCLimit`, 6000XP: Monitor Center Overview p.21, p.37 "System Charge SOC Limit(%)".
- **HR 228** `SystemChargeVoltLimit`, 12000XP: Monitor Center Overview p.21, p.37 "System Charge Volt Limit(V)".
- **HR 228** `SystemChargeVoltLimit`, 18kPV: Monitor Center Overview p.21, p.37 "System Charge Volt Limit(V)".
- **HR 228** `SystemChargeVoltLimit`, 6000XP: Monitor Center Overview p.21, p.37 "System Charge Volt Limit(V)".
- **HR 237** `GenCoolTime`, 12000XP: Monitor Center Overview p.24, p.38 "Generator Cool-Down Time(Min)", in minutes as the render shows.
- **HR 253** `RecoveryThresholdSOC`, 12000XP: 12000XP manual §16.4 p.70 discharge resumes above the cut-off SOC by a margin, and Monitor Center Overview p.37 "SOC Hysteresis(%)". Default stays medium: the manual's +5 % is not the boot 10 %.
- **HR 253** `RecoveryThresholdSOC`, 6000XP: 6000XP manual v1.6.3 p.26, p.31 On Grid EOD resume margin (End User / Installer Settings, a Monitor Center chapter).
- **HR 254** `RecoveryThresholdVolt`, 12000XP: 12000XP manual §16.4 p.70 resume margin above the cut-off voltage, and Monitor Center Overview p.37 "Volt Hysteresis(V)". Default stays medium: the manual's +2 V is not the boot 3.0 V.
- **HR 254** `RecoveryThresholdVolt`, 6000XP: 6000XP manual v1.6.3 p.26, p.31 On Grid EOD resume margin (End User / Installer Settings, a Monitor Center chapter).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 213, 214, 217, 222, 223** (as controller inputs, Use-Volt mode): [`tests/test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_ac_couple_controller_and_ir153` / `test_smart_load_controller_and_ir232`. SOC-mode thresholds (HR 215, 216, 220, 221) were checked by hand, not in a test.
- **HR 246, HR 247:** [`tests/test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_fan_cfg_write_validator` — factory oracle for the per-byte 10-100 % write range, HR 247's ignored high byte, and the byte → RAM placement (Fan3 `0x2000c885`, Fan4 `0x2000c87d`, Fan5 `0x2000c87e`).
- The rest of HR 199-255: **no test yet.** None is in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | u32 `0x20006924` low half | `595` | silent |
| HR 202 | ForcedDischgStopVolt | not served (constant, no RAM read) | `0` | silent |
| HR 203 | GridRegulation | not served (constant, no RAM read) | `0` | silent |
| HR 204 | BatCapacityMirror | u16 `0x2000641c` raw | `150` | see the confidence cell |
| HR 205 | GridType | not served (constant, no RAM read) | `0` | silent |
| HR 206 | PeakShavingPower1 | not served (constant, no RAM read) | `0` | silent |
| HR 207 | PeakShavingStartSOC1 | not served (constant, no RAM read) | `0` | silent |
| HR 208 | PeakShavingStartVolt1 | not served (constant, no RAM read) | `0` | silent |
| HR 209 | PeakShavingT1Start | not served (constant, no RAM read) | `0` | silent |
| HR 210 | PeakShavingT1End | not served (constant, no RAM read) | `0` | silent |
| HR 211 | PeakShavingT2Start | not served (constant, no RAM read) | `0` | silent |
| HR 212 | PeakShavingT2End | not served (constant, no RAM read) | `0` | silent |
| HR 213 | SmartLoadStartVolt | u16 `0x200063f2` raw | `540` | p.50 setting 31 smart load on voltage 40-59 V, default 54 V (= emulated code default 540) |
| HR 214 | SmartLoadEndVolt | u16 `0x200063f4` raw | `480` | p.50 setting 31 smart load off voltage 40-59 V, default 48 V (= emulated code default 480) |
| HR 215 | SmartLoadStartSOC | byte `0x200063f6` raw | `90` | p.50 setting 31 smart load on SOC 0-100 %, default 90 % (= emulated code default 90) |
| HR 216 | SmartLoadEndSOC | byte `0x200063f7` raw | `60` | p.50 setting 31 smart load off SOC 0-100 %, default 60 % (= emulated code default 60) |
| HR 217 | SmartLoadStartPVPower | byte `0x200063f8` raw | `5` | p.50 setting 31 PV power 0-25.5 kW (0.1 kW steps implied), default printed `.05kW` (emulated code default 5 = 0.5 kW) |
| HR 218 | PeakShavingStartSOC2 | not served (constant, no RAM read) | `0` | silent |
| HR 219 | PeakShavingStartVolt2 | not served (constant, no RAM read) | `0` | silent |
| HR 220 | ACCoupleStartSOC | byte `0x200063fe` raw | `50` | p.51 setting 32 AC couple start SOC 0-101 %, default 50 % (= emulated code default 50) |
| HR 221 | ACCoupleEndSOC | byte `0x200063ff` raw | `90` | p.52 setting 32 AC couple end SOC 0-101 %, default 90 % (= emulated code default 90) |
| HR 222 | ACCoupleStartVolt | u16 `0x200063fa` raw | `500` | p.51 setting 32 AC couple start voltage 40-59 V, default 50 V (= emulated code default 500) |
| HR 223 | ACCoupleEndVolt | u16 `0x200063fc` raw | `540` | p.52 setting 32 AC couple end voltage 40-59 V, default 54 V (= emulated code default 540) |
| HR 224 | (unknown) | u16 `0x20006b3e` raw | `0` | silent |
| HR 225 | (unknown) | u16 `0x200063d5` raw | `0` | silent |
| HR 226 b2 | GridCTConnection | u32 `0x200063cf` + byte `0x20006bdf` high half | `0` | silent |
| HR 226 b3 | RunWithoutGrid | u32 `0x200063cf` + byte `0x20006bdf` high half | `0` | silent |
| HR 226 b4 | NPEConnectInner | u32 `0x200063cf` + byte `0x20006bdf` high half | `0` | p.47 setting 26 `Neutral-Ground Bonding`, default enable (emulated code default 0 differs) |
| HR 226 b15 | GenQuickChargeStart | u32 `0x200063cf` + byte `0x20006bdf` high half | `0` | silent |
| HR 227 | SystemChargeSOCLimit | u32 `0x2000692c` bits 16-23 | `101` | silent |
| HR 228 | SystemChargeVoltLimit | u32 `0x2000692c` low half | `595` | silent |
| HR 229 | (unknown) | u16 `0x20006430` raw | `360` | silent |
| HR 232 | PeakShavingPower2 | not served (constant, no RAM read) | `0` | silent |
| HR 234 | (unknown) | u16 `0x20006bc8` raw | `0` | silent |
| HR 237 | GenCoolTime | u32 `0x20006918` bits 24-31 | `0` | silent |
| HR 246 lo b0 | Fan3Slope | not served (constant, no RAM read) | `0` | silent |
| HR 246 lo b1-7 | Fan3MaxSpeed | not served (constant, no RAM read) | `0` | silent |
| HR 246 hi b0 | Fan4Slope | not served (constant, no RAM read) | `0` | silent |
| HR 246 hi b1-7 | Fan4MaxSpeed | not served (constant, no RAM read) | `0` | silent |
| HR 247 b0 | Fan5Slope | not served (constant, no RAM read) | `0` | silent |
| HR 247 b1-7 | Fan5MaxSpeed | not served (constant, no RAM read) | `0` | silent |
| HR 253 | RecoveryThresholdSOC | u32 `0x20006918` bits 8-15 | `10` | v1.6.3 p.26/p.31 resume at EOD SOC + 10 %; v1.7.3 p.2 cut-off return SOC = cut-off + 10 % (= code default 10 %) |
| HR 254 | RecoveryThresholdVolt | byte `0x20006918` raw | `30` | v1.6.3 p.26/p.31 resume at EOD + 3 V; v1.7.3 p.2 cut-off return = cut-off + 3 V (= code default 3.0 V) |
| HR 255 | (unknown) | byte `0x20006bdd` raw | `0` | silent |
| other 199-252 | — | not served (constant, no RAM read) | — | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 227 | SystemChargeSOCLimit | setting 36 `batChg`, second view, area 3 (battery): seeding byte `0x2000692e` (bits 16-23 of the same u32) with 37/86 shows 37/86 (%; code default 101) |
| HR 228 | SystemChargeVoltLimit | setting 36 `batChg`, first view, area 3 (battery): seeding the low byte of u32 `0x2000692c` with 37/86 shows 54.9/59.8 (register × 0.1 V; code default 595 = 59.5) |
