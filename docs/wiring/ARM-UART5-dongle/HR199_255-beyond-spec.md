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
| HR 225 | (unknown) | settings word `+0x2c` | — | 1 | 0 | no | low (firmware trace only, meaning unknown) | no | low (stored as u16 `0x200089fe`, any word; no LCD field) | no | n/a (unused: no ARM reader besides getter and writer; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u16 `0x200063d5` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word)) | firmware trace | — | — | — |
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
| HR 246 lo b0 | Fan3Slope | Fan 3 slope enable | bool | — | — | no | n/a (unused: stored and validated, the fan task never reads it, no page draws it; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was high (Monitor Center: 12000XP manual §16.5 p.71 `Fan speed slope 1 – 5` (its Monitor Center chapter); was medium: firmware trace + 12000XP manual text "Fan1 – Fan5", p.59; on no HMI page by fixed layout, absent from 12000XP manual Fig 14.27, not read by the fan task — stored and served only)) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | firmware trace | — | — | — |
| HR 246 lo b1-7 | Fan3MaxSpeed | Fan 3 max speed | % | 1 | 0 | no | n/a (unused: stored and validated, the fan task never reads it, no page draws it; no byte of DSP blocks 0-11 moves (full frames, HR 21 b1 control); ceaa-07xx; was high (Monitor Center: 12000XP manual §16.5 p.71 `Fan 1 – 5 Max Speed`, 10-100 %, as the write range probed (its Monitor Center chapter); was medium: same; write range 10-100 probed)) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | firmware trace | — | — | — |
| HR 246 hi b0 | Fan4Slope | Fan 4 slope enable | bool | — | — | yes | high (seeded render + 12000XP manual Fig 14.27 row; Modbus PDF silent) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 246 hi b1-7 | Fan4MaxSpeed | Fan 4 max speed | % | 1 | 0 | yes | high (seeded render + 12000XP manual Fig 14.27; write range 10-100 = 12000XP manual p.71; Modbus PDF silent) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 247 b0 | Fan5Slope | Fan 5 slope enable | bool | — | — | yes | high (seeded render + 12000XP manual Fig 14.27 row; Modbus PDF silent) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 247 b1-7 | Fan5MaxSpeed | Fan 5 max speed | % | 1 | 0 | yes | high (seeded render + 12000XP manual Fig 14.27; write range 10-100 = 12000XP manual p.71; HR 247 bits 8-15 ignored on write; Modbus PDF silent) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 253 | RecoveryThresholdSOC | Discharge recovery threshold SOC | % | 1 | 0 | yes | high name, medium default (Monitor Center: 12000XP manual §16.4 p.70 discharge resumes above the cut-off SOC by a margin, and Monitor Center Overview p.37 "SOC Hysteresis(%)"; default stays medium: the manual's +5 % is not the boot 10 %; was medium: drawer trace + unseeded screen `10%` = getter boot 10; 12000XP manual silent on the field, and its resume behaviour (+5 %, p.70) doesn't match the boot 10 %) | no | n/a (not served: reads constant 0, writes refused) | no | high (Monitor Center: 6000XP manual v1.6.3 p.26, p.31 On Grid EOD resume margin (End User / Installer Settings, a Monitor Center chapter); was medium: 6000XP manual v1.6.3 p.26 and p.31 (On Grid EOD, also v1.3-v1.6.0): discharge resumes when SOC is above EOD SOC + 10 %, and v1.7.3 p.2 spec table: low-DC cut-off return SOC = cut-off SOC + 10 %; both give the code default 10 %; firmware bounds: writes accept 2-100 % (`tools/write6k.py`); served from u32 `0x20006918` bits 8-15; LCD untraced) | HMI trace | — | — | — |
| HR 254 | RecoveryThresholdVolt | Discharge recovery threshold voltage | V | 0.1 | 1 | yes | high name, medium default (Monitor Center: 12000XP manual §16.4 p.70 resume margin above the cut-off voltage, and Monitor Center Overview p.37 "Volt Hysteresis(V)"; default stays medium: the manual's +2 V is not the boot 3.0 V; was medium: HMI render only; 12000XP manual names only a +2 V resume behaviour (p.58, p.70), not the field, and boot is 3.0 V) | no | n/a (not served: reads constant 0, writes refused) | no | high (Monitor Center: 6000XP manual v1.6.3 p.26, p.31 On Grid EOD resume margin (End User / Installer Settings, a Monitor Center chapter); was medium: 6000XP manual v1.6.3 p.26 and p.31 (On Grid EOD, also v1.3-v1.6.0): discharge resumes when the battery is above EOD voltage + 3 V, and v1.7.3 p.2 spec table: lead-acid low-DC cut-off return voltage = cut-off + 3 V; both give a 3 V margin, which is the code default 30 (3.0 V); the manual gives the margin, not a setting for it; served from byte `0x20006918` raw; LCD untraced; writes (`tools/write6k.py`): 10..250; anything else gets exception 3, illegal value) | HMI trace | — | — | — |
| HR 255 | (unknown) | runtime byte `0x2000d190` | — | 1 | 0 | no | low (firmware trace only) | no | n/a (not served: reads constant 0, writes refused) | no | low (Modbus PDF only: served from byte `0x20006bdd` raw; 6000XP manual silent; writes (`tools/write6k.py`): every value is refused (exception 3, illegal value)) | firmware trace | — | — | — |
| other 199-252 | — | not served | — | — | — | no | n/a (reads constant 0 on ceaa-07xx) | — | — | no | n/a (not served: constant 0 on ccaa-xx12xx) | firmware trace | no | no | no |

### Labels & descriptions

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only 18kPV sources and the Monitor Center.

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 199-255 (all) | Modbus PDF p.26 | — | holding table ends at HR 198 (`MaxGenChgBatCurr`); no row for any register here |
| HR 201 PVChgFirstStopVolt | 12000XP HMI | `PVChg First Stop Volt:` Application p2 | editable, 0.1 V |
|  | 18kPV LCD | `Stop charge first Volt(V)` Charge › Charge first (PV) (p26, p33) | editable, 0.1 V |
|  | 18kPV manual p.48 (+ p.48 figure) | `Stop PV Charge Priority Volt(V)` | battery voltage that is the target for PV charge priority |
|  | 18kPV LCD Menu Map PDF p.10, p.17 | `Stop Charge first SOC(%)/Volt(V)` | threshold where PV charging of the battery stops |
|  | Lux LXP-LB-US 12K manual p.35 (18kPV) | `Charge first Volt(V)` | target battery voltage for PV charge first |
|  | Monitor Center Overview p.23, p.34 | `PV Charge Priority Stop Volt (V)`; `PV Charge Priority Stop SOC(%)/Volt` | charge-first mode ends when the battery reaches this voltage |
|  | Monitor Center: 18kPV manual v2.4.2 p.45, p.51 (Installer Settings) | `PV Charge Priority Stop SOC (%)/Volt (V)` | battery charging stops once SOC or voltage goes past the limit |
| HR 202 ForcedDischgStopVolt | 18kPV LCD | `Stop discharge Volt(V)` Discharge › Forced discharge (p22, p30) | editable, 0.1 V |
|  | 18kPV manual p.48, p.58 (+ p.48 figure) | `Stop discharge` (p.48); `Stop Discharge Volt(V)` (p.58, Working Mode section) | forced discharge runs until the battery reaches this voltage |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Stop Discharge SOC(%)/Volt(V)` | thresholds that end forced discharge |
|  | Lux LXP-LB-US 12K manual p.36 (18kPV) | `Stop discharge` | forced discharge stops at this SOC or voltage |
|  | Monitor Center Overview p.25, p.35 | `Stop Discharge SOC(%)/Volt(V)`; `Stop Discharge SOC(%)/Volt` | forced discharge stops when the battery falls to the set point |
|  | Monitor Center: 18kPV manual v2.4.2 p.46 | `Stop Discharge SOC(%)/Volt(V)` | same |
| HR 203 GridRegulation | 18kPV LCD | `Grid regulation` drop-down, Advanced (p43-p45) | 32 options, 0 `UL1741&IEEE1547` … 31 `Regulation6` |
|  | 18kPV manual p.31, p.50 (+ p.50 figure) | `Grid Regulation` (p.50) | p.31: choose grid type and regulation on the Advanced page and keep them consistent; p.50: pick the grid safety standard |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Grid Regulation` | selects the grid regulation |
|  | Lux LXP-LB-US 12K manual p.14 (18kPV) | `Grid type and regulation selection` | US standards it passed (IEEE 1547, Rule 21, HECO 14H), chosen on the Advanced page |
|  | Monitor Center Overview p.22, p.40 | `Grid Regulation` | select the grid safety regulation |
|  | Monitor Center: 18kPV manual v2.4.2 p.49 | `Grid Regulation` | same |
| HR 204 BatCapacityMirror | 12000XP HMI | `Lead-acid Capacity:` Common p1 (writes it, as HR 147); `BatCapacity` Data › Battery p2 (renders it) | battery capacity |
|  | 12000XP manual p.66 (§16, Monitor Center chapter) | `Lead-acid Capacity` | total capacity of a lead-acid bank; no unit |
|  | 18kPV LCD | `Lead capacity(Ah)` Advanced (p43-p45) | editable, Ah |
|  | 18kPV manual p.50 (+ p.50 figure) | `Battery type` | with lead-acid selected, enter the battery capacity |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Lead Capacity (Ah)` | capacity of the lead-acid battery |
|  | 6000XP LCD | setting 03 custom-capacity view | shows the value in Ah (`87`/`456`/`1.23`) |
|  | 6000XP manual p.40 setting 3 | `Battery Capacity (Ah)` | step 2 of lead-acid setup: enter the capacity |
|  | Lux LXP-LB-US 12K manual p.36 (18kPV) | `Battery type` | with lead-acid selected, enter the capacity |
|  | Monitor Center Overview p.19, p.37 | `Battery Type` | for batteries without communications, choose a battery capacity |
|  | Monitor Center: 18kPV manual v2.4.2 p.47; 6000XP manual v1.1.7 p.20, v1.6.3 p.27 | `Lead-acid Capacity` | total capacity of the lead-acid bank |
| HR 205 GridType | 18kPV LCD | `Grid type`, Advanced (p43-p45) | 0 `240V/120V`, 1 `208V/120V`, 2 `240V`, 3 `230V`, 4 `200V/100V` |
|  | 18kPV manual p.31, p.50 (+ p.50 figure) | `Grid type` (p.50) | 240/120 V or 220/208 (p.50) |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Grid Type` | split phase 240/120 VAC, three phase, etc. |
|  | Lux LXP-LB-US 12K manual p.14, p.36 (18kPV) | `Grid type` | 240/120 V or 208/120 V |
|  | Monitor Center Overview p.22, p.40 | `Grid Type` | pick the grid type, e.g. split phase 240/120 or 208/120 V |
|  | Monitor Center: 18kPV manual v2.4.2 p.49 | `Grid Type` | same |
| HR 206 / HR 232 PeakShavingPower1/2 | 18kPV LCD | `Power1(kW)` / `Power2(kW)` Discharge › Grid peak-shaving (p52, p53) | editable, 0.1 kW |
|  | 18kPV manual p.49 (+ p.49 figure), p.55 | `Grid peak-shaving Power(kW)` (p.49); `Grid Peak-Shaving Power(kW)/Grid Peak-Shaving Power2(kW)` (p.55, Working Mode section) | most power the inverter may draw from the grid |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Peak-Shaving Power (kW)` | the same limit |
|  | Lux LXP-LB-US 12K manual p.32 (18kPV) | `Grid peak-shaving power(kW)` | max grid draw; must be set above 0.2 kW |
|  | Monitor Center Overview p.25, p.32 | `Grid Peak-Shaving Power 1-2(kW)`; `Grid Peak-Shaving Power(kW)/Grid Peak-Shaving Power2(kW)` | the maximum power drawn from the grid |
|  | Monitor Center: 18kPV manual v2.4.2 p.53 | `Grid Peak-Shaving Power(kW)` | same |
| HR 207 / HR 218 PeakShavingStartSOC1/2 | 18kPV LCD | `Start SOC1(%)` / `Start SOC2(%)` (p52, p53) | editable, 1 % |
|  | 18kPV manual p.49, p.55 | `Grid peak-shaving Start SOC/Volt` (p.49); `Start Peak-Shaving SOC 1(%)/Start Peak-Shaving SOC 2(%)` (p.55) | SOC at which peak-shaving starts |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Start SOC1/Volt1`; `Start SOC2/Volt2` | set 1 = where peak-shaving starts; set 2 = where it **stops**, above set 1 + 5 % |
|  | Monitor Center Overview p.25, p.32 | `Start Peak-Shaving Volt(V)/SOC(%) 1-2`; `Start Peak-Shaving SOC 1(%)/Start Peak-Shaving SOC 2(%)` | the start point of peak-shaving (one per set) |
|  | Monitor Center: 18kPV manual v2.4.2 p.53 | `Start Peak-Shaving Volt/SOC 1(V)`; `Start Peak-Shaving Volt/SOC 2(V)` | set 1 starts peak-shaving, set 2 stops it |
| HR 208 / HR 219 PeakShavingStartVolt1/2 | 18kPV LCD | `Start Volt1(V)` / `Start Volt2(V)` (p52, p53) | editable, 0.1 V |
|  | 18kPV manual p.49, p.55 | `Grid peak-shaving Start SOC/Volt` (p.49); `Start Peak-Shaving Volt 1(V)/Start Peak-Shaving Volt 2(V)` (p.55) | battery voltage at which peak-shaving starts |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Start SOC1/Volt1`; `Start SOC2/Volt2` | as for HR 207/218 |
|  | Monitor Center Overview p.25, p.32 | `Start Peak-Shaving Volt(V)/SOC(%) 1-2`; `Start Peak-Shaving Volt 1(V)/Start Peak-Shaving Volt 2(V)` | as for HR 207/218 |
|  | Monitor Center: 18kPV manual v2.4.2 p.53 | `Start Peak-Shaving Volt/SOC 1(V)`; `Start Peak-Shaving Volt/SOC 2(V)` | as for HR 207/218 |
| HR 209-212 PeakShavingT1/T2 Start/End | 18kPV LCD | `Time1` start/end, `Time2` start/end (p52, p53) | hh:mm |
|  | 18kPV manual p.55 (+ p.49 figure) | `T1/T2 Start`; `T1/T2 End` | the two peak-shaving time windows |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Peak-Shaving Start Time1-2`; `Peak-Shaving End Time1-2` | when grid charging is halted / resumes |
|  | Monitor Center Overview p.26, p.32 | `Peak-Shaving Start Time 1-2`, `Peak-Shaving End Time 1-2`; `T1/T2 Start/End` | time of day grid charging is halted, and when it resumes |
|  | Monitor Center: 18kPV manual v2.4.2 p.53 | `Peak-Shaving Start Time 1-2`; `Peak-Shaving End Time 1-2` | same |
| HR 213 / HR 215 SmartLoadStartVolt / SOC | 12000XP HMI | `Smart Load Start Volt:` (Volt mode) / `Smart Load Start SOC:` (SOC mode), DisCharge p2 | 0.1 V / 1 % |
|  | 12000XP manual p.58 (Fig 14.25) | `Smart Load Start Volt` (54V); `Smart Load Start SOC` (90%) | the point where smart load turns on |
|  | 18kPV LCD | `Smart load start Volt(V)` / `Smart load start SOC(%)` Discharge › Smart load (p52, p53) | 0.1 V / 1 % |
|  | 18kPV manual p.49 figure | same labels | figure only; text silent |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Smart Load Start Volt(V)/SOC(%)` | the upper battery threshold that turns the smart load on |
|  | 6000XP manual p.50 setting 31 | `Smart Load On Range` | Volt 40-59 V (default 54 V), SOC 0-100 % (default 90 %) |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (2)` | voltage / SOC at which smart load takes effect |
|  | Lux LXP-LB-US 12K manual p.32 (18kPV) | `Smart load start SOC` | worked example: on at 90 % |
|  | Lux SNA-US 6000 manual p.16, p.37 (6000XP) | `Smart Load Start SOC(%)`, `Smart Load Start Volt(V)` (p.16 web); `Smart Load On Volt/Soc` (p.37 setting 31) | VOL 40-59 V (54 V), SOC 0-100 % (90 %) |
|  | Monitor Center Overview p.26, p.40 | `Smart Load Start SOC (%) / Volt (V)` | the high battery limit that turns smart load on |
|  | Monitor Center: 12000XP manual §16.4 p.71; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.26, p.31 | `Smart Load Start Volt(V)`, `Smart Load Start SOC(%)` (12000XP); `Smart Load Start SOC (%) / Volt (V)` (18kPV, 6000XP) | same |
| HR 214 / HR 216 SmartLoadEndVolt / SOC | 12000XP HMI | `Smart Load End Volt:` / `Smart Load End SOC:` DisCharge p2 | 0.1 V / 1 % |
|  | 12000XP manual p.58 (Fig 14.25) | `Smart Load End Volt` (48V); `Smart Load End SOC` (60%) | the point where smart load turns off |
|  | 18kPV LCD | `Smart load end Volt(V)` / `Smart load end SOC(%)` (p52, p53) | 0.1 V / 1 % |
|  | 18kPV manual p.49 figure | same labels | figure only |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Smart Load End Volt(V)/SOC(%)` | the lower battery threshold that turns it off |
|  | 6000XP manual p.50 setting 31 | `Smart Load Off Range` | Volt 40-59 V (default 48 V), SOC 0-100 % (default 60 %) |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (2)` | smart load end voltage / SOC |
|  | Lux LXP-LB-US 12K manual p.32 (18kPV) | `Smart load end SOC` | worked example: off below 85 % |
|  | Lux SNA-US 6000 manual p.16, p.38 (6000XP) | `Smart Load End SOC(%)`, `Smart Load End Volt(V)` (p.16); `Smart Load Off Volt/Soc` (p.38) | VOL 40-59 V (48 V), SOC 0-100 % (60 %) |
|  | Monitor Center Overview p.26, p.40 | `Smart Load Stop SOC (%) / Volt (V)` | the low battery limit that turns smart load off |
|  | Monitor Center: 12000XP manual §16.4 p.71; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.26, p.31 | `Smart Load End Volt(V)`, `Smart Load End SOC(%)` (12000XP); `Smart Load Stop SOC (%) / Volt (V)` (18kPV, 6000XP) | same |
| HR 217 SmartLoadStartPVPower | 12000XP HMI | `Start PV Power:` DisCharge p2 | 0.1 kW (`0.5kW` at boot) |
|  | 12000XP manual p.58 (Fig 14.25) | `Start PV Power` (0.5kW) | smart load acts once PV power is above this |
|  | 18kPV LCD | `Start PV power (kW)` (p52, p53) | 0.1 kW |
|  | 18kPV manual p.49 figure | same label | figure only |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Start PV Power (kW)` | the least PV power for smart load to run |
|  | 6000XP manual p.50 setting 31 | `PV Power Range` | 0-25.5 kW, default printed `.05kW` |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (2)` | smart load acts once PV is above the value |
|  | Lux LXP-LB-US 12K manual p.32 (18kPV) | `Start PV power` | example 300 W: on above it, off below it |
|  | Lux SNA-US 6000 manual p.16, p.37 (6000XP) | `Start PV Power(kW)` [0,25.5]; `Smart Load PV Power` | 0-25.5 kW, default 0.5 kW |
|  | Monitor Center Overview p.26, p.40 | `Start PV Power (kW)` | the least PV power for smart load output |
|  | Monitor Center: 12000XP manual §16.4 p.71; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.26, p.31 | `Start PV Power(kW)` (12000XP); `Start PV Power (kW)` | same |
| HR 220 / HR 222 ACCoupleStartSOC / Volt | 12000XP HMI | `AC Couple Start SOC:` (SOC mode) / `AC Couple Start Volt:` (Volt mode), DisCharge p3 | 1 % / 0.1 V |
|  | 12000XP manual p.59 (Fig 14.28) | `AC Couple Start SOC` (50%); `AC Couple Start Volt` (50.0V) | start point for AC coupling |
|  | 18kPV LCD | `Start SOC(%)` / `Start Volt(V)` Charge › AC couple (p50, p51) | 1 % / 0.1 V |
|  | 18kPV manual p.29 (+ p.49 figure) | `Start SOC/Voltage (%/V)` | where the AC-coupled inverters turn on when off-grid (50-70 % suggested) |
|  | 18kPV LCD Menu Map PDF p.10, p.17 | `Start SOC(%)`; `Start Volt(V)` (under `AC Couple`) | threshold at which AC-coupled power starts charging the battery off-grid |
|  | 6000XP manual p.24, p.51 setting 32 | `Start SOC/Voltage (%/V)` (p.24); `AC Couple Start Range` (p.51) | Volt 40-59 V (50 V), SOC 0-101 % (50 %) |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (3)` | start SOC and start voltage for AC coupling |
|  | Lux LXP-LB-US 12K manual p.21 (18kPV) | `Start SOC(%)` | where the AC-coupled inverters turn on off-grid |
|  | Lux SNA-US 6000 manual p.16, p.39 (6000XP) | `AC Couple Start SOC(%)`, `AC Couple Start Volt(V)` (p.16); `AC couple Start Volt/Soc` (p.39) | VOL 40-59 V (50 V), SOC 0-101 % (50 %) |
|  | Monitor Center Overview p.26, p.39 | `AC Couple Start Volt(V)/SOC (%)` | AC coupling starts at this voltage / SOC |
|  | Monitor Center: 12000XP manual §16.4 p.70; 18kPV manual v2.4.2 p.46, p.53; 6000XP manual v1.6.3 p.26, p.31 | `AC Couple Start Volt(V)`, `AC Couple Start SOC(%)` (12000XP); `AC Couple Start Volt(V)/SOC (%)` | same |
| HR 221 / HR 223 ACCoupleEndSOC / Volt | 12000XP HMI | `AC Couple End SOC:` / `AC Couple End Volt:` DisCharge p3 | 1 % / 0.1 V |
|  | 12000XP manual p.59 (Fig 14.28) | `AC Couple End SOC` (90%); `AC Couple End Volt` (54.0V) | end point for AC coupling |
|  | 18kPV LCD | `End SOC(%)` / `End Volt(V)` Charge › AC couple (p50, p51) | 1 % / 0.1 V |
|  | 18kPV manual p.29 (+ p.49 figure) | `End SOC/Voltage (%/V)` | where the AC-coupled inverters shut down when off-grid (90 % suggested) |
|  | 18kPV LCD Menu Map PDF p.10, p.17 | `End SOC(%)`; `End Volt(V)` (under `AC Couple`) | threshold at which AC-coupled charging stops off-grid |
|  | 6000XP manual p.25, p.52 setting 32 | `End SOC/Voltage (%/V)` (p.25); `AC Couple End Range` (p.52) | Volt 40-59 V (54 V), SOC 0-101 % (90 %) |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (3)` | cut-off SOC for AC coupling |
|  | Lux LXP-LB-US 12K manual p.21 (18kPV) | `End SOC(%)` | where the AC-coupled inverters shut down off-grid |
|  | Lux SNA-US 6000 manual p.16, p.40 (6000XP) | `AC Couple End SOC(%)`, `AC Couple End Volt(V)` (p.16); `AC couple End Volt/Soc` (p.40) | VOL 40-59 V (54 V), SOC 0-101 % (90 %) |
|  | Monitor Center Overview p.26, p.39 | `AC Couple Stop Volt(V)/SOC (%)` | AC coupling stops at this voltage / SOC |
|  | Monitor Center: 12000XP manual §16.4 p.70-71; 18kPV manual v2.4.2 p.46, p.53; 6000XP manual v1.6.3 p.26, p.31 | `AC Couple End Volt(V)`, `AC Couple End SOC(%)` (12000XP); `AC Couple End Volt(V)/SOC (%)` (p.46, v1.6.3 p.26); `AC Couple Stop Volt(V)/SOC (%)` (p.53, v1.6.3 p.31) | same |
| HR 224, 225, 229, 234, 255 (unknown) | others | — | silent: no HMI/LCD field, manual or Monitor Center entry names them |
| HR 226 b2 GridCTConnection | 12000XP HMI | `Grid CT Connection:` checkbox, Application p3 | checking it shows the `CT Sample Ratio` and `CT Direction Reversed` rows |
|  | Lux SNA-US 12K manual p.33 (12000XP) | `Application (3)` | enables the CT function on the grid side; CT ratio 1000:1 default |
|  | others | — | silent (12000XP manual, 18kPV and 6000XP sources, Monitor Center Overview) |
| HR 226 b3 RunWithoutGrid | 18kPV LCD | `Run without grid` checkbox, Advanced (p19) | on/off |
|  | 18kPV manual p.50 figure | same checkbox | figure only; text silent |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Run without Grid` | for a true off-grid system; clears the "No AC Connection" warning |
|  | Monitor Center: 18kPV manual v2.4.2 p.48 (Installer Settings) | `Run Without Grid` | for off-grid use with no AC input |
| HR 226 b4 NPEConnectInner | 12000XP HMI | `N-PE Connect (Inner):` checkbox, Application p1 | on/off |
|  | 12000XP manual p.54 | `N-PE Connect (Inner)` | turns the inverter's internal neutral-ground bond on or off (static, not dynamic) |
|  | 6000XP manual p.47 setting 26 | `Neutral-Ground Bonding Function` | internal N-G bond; standby needed to change; default printed Enable |
|  | Lux SNA-US 12K manual p.32 (12000XP) | `Application (1)` | lists N-PE enable on the first Application page |
|  | Lux SNA-US 6000 manual p.35 (6000XP) | `N-PE Connect Function` | Enable / Disable (default) |
|  | Monitor Center: 12000XP manual §16 p.67; 6000XP manual v1.1.7 p.21, v1.6.3 p.28 | `N-PE Bond` (12000XP p.67, 6000XP v1.6.3); `N-PE Connect (Inner)` (6000XP v1.1.7) | bonds AC neutral to ground inside the inverter |
| HR 226 b15 GenQuickChargeStart | 12000XP HMI | `Gen Quick Charge Start:` checkbox, Charge p3 | on/off, drawn from runtime byte `0x2000d192` |
|  | others | — | silent (12000XP manual incl. Fig 14.24 and §16.3; see the note under the second table) |
| HR 227 SystemChargeSOCLimit | 12000XP HMI | `System Charge SOC Limit:` Charge p1 | 1 %, boot `101%` |
|  | 6000XP LCD | setting 36 `batChg`, second view, area 3 | shows the % value |
|  | Monitor Center Overview p.21, p.37 | `System Charge SOC Limit(%)` | the SOC the battery is never charged past; a whole-system cap |
| HR 228 SystemChargeVoltLimit | 12000XP HMI | `System Charge Volt Limit:` Charge p1 | 0.1 V, boot `59.5V` |
|  | 6000XP LCD | setting 36 `batChg`, first view, area 3 | shows register × 0.1 V |
|  | Monitor Center Overview p.21, p.37 | `System Charge Volt Limit(V)` | the voltage the battery is never charged past; a whole-system cap |
| HR 237 GenCoolTime | 12000XP HMI | `Gen Cool Time:` Charge p3 | 0.1 min, 1 dp (`4.2Min` from 42) |
|  | Monitor Center Overview p.24, p.38, p.39 | `Generator Cool-Down Time(Min)` | p.24 and p.39: a rest period before the generator's output is taken again; p.38: how long the generator runs unloaded after the battery hits its stop point, before shutdown |
|  | Monitor Center: 18kPV manual v2.4.2 p.45, p.51 | `Generator Cool-Down Time (Min)` | the rest period before the generator output is re-engaged |
| HR 246 lo Fan3 (slope b0, max speed b1-7) | 12000XP HMI | `Fan3 Max Speed:` / `Fan3 Slope:` field-table entries 23/24 | labels exist, but no page draws them |
|  | 12000XP manual p.59 | `Fan1 – Fan5 Slope`; `Fan1 – Fan5 Max Speed` | per-fan slope enable and maximum speed; Fig 14.27 has no Fan3 row |
|  | Lux SNA-US 12K manual p.38 (12000XP) | `Other` | max speed and slope curve for five fans |
|  | Monitor Center: 12000XP manual §16.5 p.71 | `Fan 1 – 5 Max Speed`; `Fan speed slope 1 – 5` | max speed 10-100 %; slope default or new |
| HR 246 hi / HR 247 lo Fan4, Fan5 (slope b0, max speed b1-7) | 12000XP HMI | `Fan4 Slope:` / `Fan4 Max Speed:` (Other row 4); `Fan5 Slope:` / `Fan5 Max Speed:` (row 5) | checkbox + % |
|  | 12000XP manual p.59 (Fig 14.27) | `Fan1 – Fan5 Slope`; `Fan1 – Fan5 Max Speed` | per-fan slope enable and maximum speed (range printed 10-100 % for slope, 0-100 % for speed) |
|  | Lux SNA-US 12K manual p.38 (12000XP) | `Other` | max speed and slope curve for five fans |
|  | Monitor Center: 12000XP manual §16.5 p.71 | `Fan 1 – 5 Max Speed`; `Fan speed slope 1 – 5` | max speed 10-100 %; slope default or new |
| HR 253 RecoveryThresholdSOC | 12000XP HMI | `Recovery Threshold SOC:` DisCharge p1 (SOC mode) | 1 %, boot `10%` |
|  | 12000XP manual p.58 | — (no field) | resume rule after a cut-off, given as behaviour only |
|  | 6000XP manual v1.7.3 p.2 (spec table) | — (no field) | cut-off return SOC = cut-off SOC + 10 % |
|  | Monitor Center Overview p.37 | `SOC Hysteresis(%)` | a second SOC threshold that widens the band in which charging and discharging trigger |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.6.3 p.26, p.31 | `Discharge Cut-off SOC(%)` (12000XP); `On Grid EOD Voltage(V)/SOC(%)`, `On Grid EOD SOC(%)` (6000XP) | 12000XP: force-charge 3 %, discharge back after 5 %; 6000XP: discharge resumes above EOD SOC + 10 % |
| HR 254 RecoveryThresholdVolt | 12000XP HMI | `Recovery Threshold Volt:` DisCharge p1 (Volt mode) | 0.1 V, boot 3.0 V |
|  | 12000XP manual p.58 | — (no field) | force charge of +2 V after the cut-off voltage |
|  | 6000XP manual v1.7.3 p.2 (spec table) | — (no field) | lead-acid cut-off return voltage = cut-off + 3 V |
|  | Monitor Center Overview p.37 | `Volt Hysteresis(V)` | a second voltage threshold that widens the band in which charging and discharging trigger |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.6.3 p.26, p.31 | `Discharge Cut-off Voltage(V)` (12000XP); `On Grid EOD Voltage(V)/SOC(%)`, `On Grid EOD Voltage(V)` (6000XP) | 12000XP: force charge +2 V, discharge only above 48 V; 6000XP: discharge resumes above EOD voltage + 3 V |
| other 199-252 | others | — | silent |

| field | description | vs Monitor Center |
|---|---|---|
| HR 201 PVChgFirstStopVolt | Battery voltage that ends PV-charge-first (charge priority), 0.1 V. 12000XP editor 40.0-59.5 V, boot 59.5 V; 18kPV writes 48.0-59.0 V; 6000XP writes 40.0-59.5 V. Its SOC partner is HR 75. What the inverter does on reaching it is not traced. | adds: per-model ranges and the HR 75 partner |
| HR 202 ForcedDischgStopVolt | 18kPV only: the battery voltage at which forced discharge stops, 0.1 V, writes 40.0-56.0 V. Not served on the 12000XP or 6000XP. The stop behaviour is not traced. | agrees; adds: 18kPV only, range |
| HR 203 GridRegulation | 18kPV only: the grid safety standard, an enum 0-31 (0 `UL1741&IEEE1547`, 1 `HECO`, 2 `USA(rule21)`, … 31 `Regulation6`). Writes are gated by HR 1 bit 3: set → only 0, 1, 2, 5, 6; clear → 3, 4, 7-31. | adds: encoding and the HR 1 bit 3 gate |
| HR 204 BatCapacityMirror | Battery capacity in Ah (unit medium on the 12000XP). On the 12000XP and 6000XP it reads the same RAM as HR 147 (12000XP `Lead-acid Capacity`); on the 18kPV it is a separate store (`Lead capacity(Ah)`, writes 50-5000), HR 147 not being served there. 6000XP writes 1-65535. | adds: it mirrors HR 147 on two models; the per-model ranges |
| HR 205 GridType | 18kPV only: grid type enum, 0 240V/120V, 1 208V/120V, 2 240V, 3 230V, 4 200V/100V. Writes gated by HR 1 bit 3 (set → 0-1, clear → 3-4; 2 never accepted); writing 0 also sets HR 90 EPS voltage to 240. | adds: encoding, gate and the HR 90 side-effect |
| HR 206 PeakShavingPower1 | 18kPV only: grid peak-shaving power limit for set 1, 0.1 kW, 0-25.5 kW. Writes are refused unless peak-shaving (HR 179 bit 7) is enabled. How the limit is enforced is not traced. | adds: unit, range and the HR 179 b7 write gate |
| HR 207 PeakShavingStartSOC1 | 18kPV only: battery SOC that starts peak-shaving for set 1, 1 %, writes 11-100. | adds: range |
| HR 208 PeakShavingStartVolt1 | 18kPV only: battery voltage that starts peak-shaving for set 1, 0.1 V, writes 40.1-59.0 V. | adds: range |
| HR 209 PeakShavingT1Start | 18kPV only: start of peak-shaving window 1, low byte hour (≤ 23), high byte minute (≤ 59). What the window does (the Overview: halts grid charging) is not traced. | adds: byte encoding |
| HR 210 PeakShavingT1End | 18kPV only: end of window 1, same encoding as HR 209. | adds: byte encoding |
| HR 211 PeakShavingT2Start | 18kPV only: start of window 2, same encoding. | adds: byte encoding |
| HR 212 PeakShavingT2End | 18kPV only: end of window 2, same encoding. | adds: byte encoding |
| HR 213 SmartLoadStartVolt | Smart load turns on when battery voltage is at or above this (Volt mode, HR 120), 0.1 V. Default 54.0 V on all three models; 12000XP editor ≥ max(HR 214 + 2.0 V, 40.0 V), ≤ 59.0 V; 18kPV writes 50.0-59.0 V; 6000XP writes HR 214 + 2.0 V to 59.0 V. | agrees; adds: the ≥ comparison, cross-bound with HR 214, per-model ranges |
| HR 214 SmartLoadEndVolt | Smart load turns off when battery voltage drops below this (stays on at exactly the value), 0.1 V. Default 48.0 V; 18kPV writes 40.0-52.0 V; 6000XP writes 40.0 V to HR 213 − 2.0 V. | agrees; adds: the < comparison and ranges |
| HR 215 SmartLoadStartSOC | Smart load on-threshold in SOC mode, 1 %, default 90. 12000XP editor ≥ HR 216 + 5, ≤ 100; 18kPV writes 65-100; 6000XP writes HR 216 + 5 to 100. | agrees; adds: cross-bound and ranges |
| HR 216 SmartLoadEndSOC | Smart load off-threshold in SOC mode (off below it), 1 %, default 60. 18kPV writes 0-85; 6000XP writes 0 to HR 215 − 5. | agrees; adds: cross-bound and ranges |
| HR 217 SmartLoadStartPVPower | Least PV power for smart load, 0.1 kW, 0-25.5 kW, default 0.5 kW. On the 12000XP the load stays engaged while ⌊PV / 100 W⌋ > HR 217 (600 W on, 599 W off at the default), not checked in Battery or PV off-grid. The 6000XP manual's `.05kW` default is a misprint for 0.5 kW. | agrees; adds: the strict comparison and off-grid exception |
| HR 218 PeakShavingStartSOC2 | 18kPV only: peak-shaving SOC for set 2, 1 %, writes 11-100. Sources differ on its role (the Overview: a second start point; the Menu Map and v2.4.2: where peak-shaving stops); the role is not traced. | conflicts with the Menu Map / v2.4.2 on start vs stop; not settled |
| HR 219 PeakShavingStartVolt2 | 18kPV only: peak-shaving voltage for set 2, 0.1 V, writes 40.1-59.0 V; role as for HR 218 (not traced). | as HR 218 |
| HR 220 ACCoupleStartSOC | AC coupling starts when SOC is at or below this (SOC mode), 1 %, default 50 (12000XP, 6000XP). 12000XP editor 0 … min(HR 221, 101); 18kPV writes 0-100; 6000XP writes 0 to HR 221. On the 12000XP the controller acts only in Battery off-grid, unless HR 21 b15 export is on. | agrees; adds: ≤ comparison, off-grid-only engagement, ranges |
| HR 221 ACCoupleEndSOC | AC coupling stops when SOC is at or above this, 1 %, default 90 (12000XP, 6000XP; 6000XP writes HR 220-101). On the 18kPV the default is 255 and writes are 101-255; whether that means "off" is not settled. | agrees; adds: ≥ comparison; the 18kPV's odd 101-255 range |
| HR 222 ACCoupleStartVolt | AC coupling starts when battery voltage is at or below this (Volt mode), 0.1 V, default 50.0 V. 12000XP editor 40.0 V … min(HR 223, 59.0 V); 18kPV writes 40.0-59.5 V; 6000XP writes 40.0 V to HR 223. | agrees; adds: ≤ comparison, ranges |
| HR 223 ACCoupleEndVolt | AC coupling stops when battery voltage is at or above this, 0.1 V, default 54.0 V (12000XP, 6000XP; 6000XP writes HR 222 to 59.0 V). The 18kPV accepts 61.5-80.0 V, above the other models' range; why is not traced. | agrees; adds: ≥ comparison and the 18kPV range |
| HR 224 (unknown) | Served, meaning unknown. 12000XP: runtime word `0x2000d0ea`; 18kPV and 6000XP serve a RAM word and refuse every write. | — (silent) |
| HR 225 (unknown) | Served, meaning unknown: settings word `+0x2c` on the 12000XP; the 18kPV and 6000XP store any word written. | — (silent) |
| HR 226 b2 GridCTConnection | Enables the grid-side CT (12000XP `Grid CT Connection`; checking it shows the CT ratio and direction rows). It also reaches the DSP, where (static analysis only) it turns on grid-CT sharing in a parallel system. Stored on the 18kPV and 6000XP with no screen. | — (silent) |
| HR 226 b3 RunWithoutGrid | 18kPV `Run without grid` checkbox (Advanced page); the 18kPV sources say it is for systems with no AC input, which is not traced. Not in the 12000XP trace; the 6000XP stores it, no screen. | agrees (v2.4.2 Installer Settings) |
| HR 226 b4 NPEConnectInner | Turns the inverter's internal neutral-to-ground bond on or off (a fixed bond, per the manuals; the relay action is not traced). 6000XP factory restore leaves it clear (off), which agrees with Lux p.35 and not with the 6000XP manual v1.7.3's "Enable" default. No 18kPV screen. | agrees (12000XP §16, 6000XP v1.1.7/v1.6.3); Overview silent |
| HR 226 b15 GenQuickChargeStart | 12000XP `Gen Quick Charge Start` flag. Not a stored setting: bit 15 is filled from runtime byte `0x2000d192` bit 0, written by the quick-charge editor and by firmware. What it starts is not traced. Stored on the 18kPV and 6000XP with no screen. | — (silent; see note) |
| HR 227 SystemChargeSOCLimit | Whole-system cap on battery SOC during charging, 1 %, 10-101, where 101 (the default) means no limit. 12000XP and 6000XP (LCD setting 36); 18kPV stores a byte (default 101, writes 10-255) with no screen. Enforcement is not traced. | adds: the 101 = off sentinel and range |
| HR 228 SystemChargeVoltLimit | Whole-system cap on battery voltage during charging, 0.1 V, 40.0-59.5 V, default 59.5 V on all three models. Enforcement is not traced. | adds: unit, range and default |
| HR 229 (unknown) | Served, meaning unknown: settings word `+0x84` on the 12000XP (boot 360); 6000XP accepts 1-65535; not served on the 18kPV. | — (silent) |
| HR 232 PeakShavingPower2 | 18kPV only: grid peak-shaving power limit for set 2, 0.1 kW, 0-25.5 kW; writes need HR 179 bit 7, as HR 206. | adds: unit, range, write gate |
| HR 234 (unknown) | Served, meaning unknown: runtime word `0x2000d178` on the 12000XP; the 18kPV refuses writes, the 6000XP takes any word. | — (silent) |
| HR 237 GenCoolTime | Generator cool-down time, in 0.1 min (12000XP renders `4.2Min` from 42; editor 0-99.9 min). The 18kPV stores a byte (default 4, writes 1-255) and the 6000XP 0-255, both with no screen. Which cool-down meaning applies is not traced. | adds: the 0.1 min scale; the Overview gives two different meanings (p.24/p.39 vs p.38) |
| HR 246 lo b0 Fan3Slope | Fan 3 slope enable (bit 0 of HR 246 low byte), 12000XP only. Stored, served and validated, but the fan task never reads it and no HMI page draws it: no effect on this model. | — (silent; 12000XP §16.5 names fans 1-5 as a range) |
| HR 246 lo b1-7 Fan3MaxSpeed | Fan 3 max speed, 1 %, 10-100 (write-probed), 12000XP only; no effect, as Fan3Slope. | — (as above) |
| HR 246 hi b0 Fan4Slope | Fan 4 slope enable (bit 0 of HR 246 high byte), 12000XP only. HR 246 is accepted only if both bytes have a max speed of 10-100 %. | agrees (12000XP §16.5); Overview silent |
| HR 246 hi b1-7 Fan4MaxSpeed | Fan 4 max speed, 1 %, 10-100, 12000XP only. | agrees (12000XP §16.5 range 10-100); Overview silent |
| HR 247 b0 Fan5Slope | Fan 5 slope enable (bit 0 of HR 247), 12000XP only. HR 247 checks and stores only its low byte. | agrees (12000XP §16.5); Overview silent |
| HR 247 b1-7 Fan5MaxSpeed | Fan 5 max speed, 1 %, 10-100, 12000XP only. | agrees (12000XP §16.5); Overview silent |
| HR 253 RecoveryThresholdSOC | SOC margin above the discharge cut-off that must be regained before discharge resumes, 1 %. Boot 10 % on the 12000XP and 6000XP (= 6000XP manual's +10 %); editor / writes 2-100 %. Not the Modbus PDF's `BatLowBack*` (HR 163/165). Not served on the 18kPV. | narrows: the Overview frames it as a general charge/discharge hysteresis; the 12000XP manual's +5 % resume doesn't match the 10 % default |
| HR 254 RecoveryThresholdVolt | Voltage margin above the discharge cut-off before discharge resumes, 0.1 V. Boot 3.0 V on the 12000XP and 6000XP (= 6000XP manual's +3 V); range 1.0-25.0 V. Not served on the 18kPV. | narrows: as HR 253; the 12000XP manual's +2 V doesn't match the 3.0 V default |
| HR 255 (unknown) | Served, meaning unknown: runtime byte `0x2000d190` on the 12000XP; the 6000XP refuses every write; not served on the 18kPV. | — (silent) |
| other 199-252 | not served on the 12000XP or 6000XP (constant 0); the 18kPV serves RAM behind 200, 233, 236, 241, 242, 244 and 245, which nothing names. Modbus PDF meaning: none (its table ends at HR 198). | — (silent) |

Not cited as HR 226 b15: the Overview's Monitor-tab buttons `GEN Quick Start` (runs the generator about 20 minutes) and `Start Quick Charge` (an hour of AC charging, inverter in bypass) (p.7; also 6000XP manual v1.1.7 p.27, 18kPV manual v2.4.2 p.57). Either could be what `Gen Quick Charge Start` triggers; the trace doesn't show which.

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
- **HMI end:** Settings field table `0x200008d0` (122 entries × 0x1c; label pointer `+8`, value drawer `+0xc`; labels assigned by `sub_0800593e`). Drawers: 46 `System Charge Volt Limit` `sub_08009af4` (`0x2000cddc` u16, 400-595, fmt 6); 47 `System Charge SOC Limit` `sub_08009b54` (`>>16 & 0xff`, 10-101); 48/49 `PVChg First Stop Volt/SOC` `sub_08009ba8`/`sub_08009c04` (`0x2000cdd4` u16 / `>>16 & 0xff`); 58 `Recovery Threshold SOC` `sub_0800a370` (`ubfx 0x2000cdc8, #8, #8`, 2-100); 59 `Recovery Threshold Volt` `sub_0800a3c4` (byte 0, 10-250, fmt 6); 102 `Gen Cool Time` `sub_08008650` (`>> 24`, 0-999, fmt 0x17); 15 `Buzzer On ExCfg Enable` `sub_080085c2` (`(w << 8) >> 24` = bits 16-23); 61 `Start PV Power` `sub_08009fc2` (`0x2000c8a8`, 0-255); 63-66 Smart Load V/SOC `sub_0800a054`… (`0x2000c8a2/a4/a6/a7`); 68-71 AC Couple `sub_0800a210`/`sub_0800a270`/`sub_0800a2d0`/`sub_0800a326` (`0x2000c8aa/ac/ae/af`); 108 `Gen Quick Charge Start` `sub_0800909a` (`0x2000d0e4+0xae` = `0x2000d192`); 32 `Grid CT Connection` `sub_08008090` (`0x2000c87f` bit 18); 39 `N-PE Connect (Inner)` `sub_08008854` (bit 20); 25-28 Fan4/Fan5 (`0x2000c87d`/`0x2000c87e`); 23/24 Fan3 (`0x2000c885`). Fan3's entries are drawn by no page: the Other page `sub_0800d5dc` draws ids 0x11, 0x14/0x13, 0x16/0x15, 0x1a/0x19, 0x1c/0x1b without branching, and no `sub_08010760` call site passes 0x17/0x18 (details in [HR176_180](HR176_180-power-caps-fans-FunctionEn2.md#trace-evidence-12000xp)).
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

### Never used on the 12000XP (2026-12)

HR 246's low byte (Fan3 slope and max speed) now rates **n/a (unused)** on the 12000XP under the [never used](provenance.md#never-used-fields-owner-decision-2026-12) rule. The fan task never reads it and no page draws it (above). Flipping bit 0, or changing the max speed from 70 to 30 %, moves no byte. Sweep: each value written on its own fresh boot of ceaa-07xx, then DSP config blocks 0-11 built and compared over the full 64-byte frame, residue offsets included; control HR 21 bit 1 moves block 0 `0x2c` in the same run. The Monitor Center high (12000XP manual §16.5) stays in the cell as the old rating; the high byte (Fan4) is live and unchanged.

### Never used on the 6000XP (2026-12)

HR 225 now rates **n/a (unused)** on the 6000XP: no reader at all besides the getter and writer, and no DSP byte moves. Rule: [never used](provenance.md#never-used-fields-owner-decision-2026-12). Method and evidence: [provenance.md, 6000XP pass](provenance.md#never-used-fields-owner-decision-2026-12).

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
- **HR 246 lo b0** `Fan3Slope`, 12000XP: 12000XP manual §16.5 p.71 `Fan speed slope 1 – 5` (its Monitor Center chapter).
- **HR 246 lo b1-7** `Fan3MaxSpeed`, 12000XP: 12000XP manual §16.5 p.71 `Fan 1 – 5 Max Speed`, 10-100 %, as the write range probed (its Monitor Center chapter).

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
