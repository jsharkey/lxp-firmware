# HR 64-89 — charge/discharge schedule

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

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
SOC Limit` (that is HR 227). PV-charge-first is the Modbus PDF's charge-priority
("ChgFirst") mode, so the Modbus PDF name fits; see Provenance below.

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

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 64 | ChargePowerPercentCMD | charge power percent | % | 1 | 0 | no | medium (black-box: served, write range 0-100 matches Modbus PDF; no HMI field, 12000XP manual silent) | no | medium (black-box: served, write range 0-100 matches Modbus PDF; no LCD field, 18kPV manual silent) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept 0-100 % (`tools/write6k.py`); served from byte `0x200068ae` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 65 | DischgPowerPercentCMD | discharge power percent | % | 1 | 0 | no | medium (black-box: served, write range 0-100 matches Modbus PDF; no HMI field, 12000XP manual silent) | no | medium (black-box: served, write range 0-100 matches Modbus PDF; no LCD field, 18kPV manual silent) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was medium (firmware bounds + Modbus PDF: writes accept 0-100 % (`tools/write6k.py`); served from byte `0x200068af` raw; 6000XP manual silent)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 66 | ACChgPowerCMD | AC-charge power (12000XP: %; 18kPV: 0.1 kW) | % | 1 | 0 | no | high name, medium unit (Monitor Center Overview p.23, p.33 "AC Charge Power (kW)"; unit stays medium: the Overview gives kW, the black-box range 0-100 fits % or 0.1 kW; was medium: black-box: served, write range 0-100 matches Modbus PDF; no HMI field, 12000XP manual silent) | yes | very high (LCD `AC charge power(kW)` 2.1 + 18kPV manual p.47 + Modbus PDF name; unit is **0.1 kW** on 18kPV, proven through the LCD, not the Modbus PDF's %, see 18kPV) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was high name, medium unit (Monitor Center Overview p.23, p.33 "AC Charge Power (kW)"; unit stays medium: the Overview gives kW, the write range 0-100 fits % or 0.1 kW; was medium: firmware bounds + Modbus PDF: writes accept 0-100 % (`tools/write6k.py`); served from byte `0x200068b0` raw; 6000XP manual silent)) | HMI trace | — | — | — |
| HR 67 | ACChgSOCLimit | AC-charge SOC limit (not served on 12000XP) | % | 1 | 0 | no | n/a (not served) | yes | very high (LCD `Stop AC charge SOC(%)` + 18kPV manual p.47 + Modbus PDF) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 68 lo | ACChgStartHour | AC charge P1 start hour | h | 1 | 0 | yes | very high (HMI `P1 Start:` + 12000XP manual p.56/p.68 + Modbus PDF) | yes | very high (LCD Time 1-3 field + 18kPV manual p.47 + Modbus PDF; LCD-upload round-trip proven) | no | high (Monitor Center Overview p.23 "AC Charge Start Time 1-3", p.33 T1/T2/T3; was medium: 6000XP manual p.44 setting 14 AC charge start/end times 1-3; served from u16 `0x200063e6` raw; LCD untraced; writes (`tools/write6k.py`): this byte accepts 0..23 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 68 hi | ACChgStartMinute | AC charge P1 start minute | min | 1 | 0 | yes | very high (HMI `P1 Start:` + 12000XP manual p.56/p.68 + Modbus PDF) | yes | very high (LCD Time 1-3 field + 18kPV manual p.47 + Modbus PDF; LCD-upload round-trip proven) | no | high (Monitor Center Overview p.23 "AC Charge Start Time 1-3", p.33 T1/T2/T3; was medium: 6000XP manual p.44 setting 14 AC charge start/end times 1-3; served from u16 `0x200063e6` raw; LCD untraced; writes (`tools/write6k.py`): this byte accepts 0..59 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 69 lo | ACChgEndHour | AC charge P1 end hour | h | 1 | 0 | yes | very high (HMI P1 `End:` rendered + 12000XP manual p.56/p.69 + Modbus PDF) | yes | very high (LCD Time 1-3 field + 18kPV manual p.47 + Modbus PDF; LCD-upload round-trip proven) | no | high (Monitor Center Overview p.23 "AC Charge End Time 1-3", p.33 T1/T2/T3; was medium: 6000XP manual p.44 setting 14 AC charge start/end times 1-3; served from u16 `0x200063e8` raw; LCD untraced; writes (`tools/write6k.py`): this byte accepts 0..23 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 69 hi | ACChgEndMinute | AC charge P1 end minute | min | 1 | 0 | yes | very high (HMI P1 `End:` rendered + 12000XP manual p.56/p.69 + Modbus PDF) | yes | very high (LCD Time 1-3 field + 18kPV manual p.47 + Modbus PDF; LCD-upload round-trip proven) | no | high (Monitor Center Overview p.23 "AC Charge End Time 1-3", p.33 T1/T2/T3; was medium: 6000XP manual p.44 setting 14 AC charge start/end times 1-3; served from u16 `0x200063e8` raw; LCD untraced; writes (`tools/write6k.py`): this byte accepts 0..59 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 70 lo | ACChgStartHour1 | AC charge P2 start hour | h | 1 | 0 | yes | very high (HMI `P2 Start:` + 12000XP manual p.56/p.68 + Modbus PDF) | yes | very high (LCD Time 1-3 field + 18kPV manual p.47 + Modbus PDF; LCD-upload round-trip proven) | no | high (Monitor Center Overview p.23 "AC Charge Start Time 1-3", p.33 T1/T2/T3; was medium: 6000XP manual p.44 setting 14 AC charge start/end times 1-3; served from u16 `0x200063ea` raw; LCD untraced; writes (`tools/write6k.py`): this byte accepts 0..23 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 70 hi | ACChgStartMinute1 | AC charge P2 start minute | min | 1 | 0 | yes | very high (HMI `P2 Start:` + 12000XP manual p.56/p.68 + Modbus PDF) | yes | very high (LCD Time 1-3 field + 18kPV manual p.47 + Modbus PDF; LCD-upload round-trip proven) | no | high (Monitor Center Overview p.23 "AC Charge Start Time 1-3", p.33 T1/T2/T3; was medium: 6000XP manual p.44 setting 14 AC charge start/end times 1-3; served from u16 `0x200063ea` raw; LCD untraced; writes (`tools/write6k.py`): this byte accepts 0..59 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 71 lo | ACChgEndHour1 | AC charge P2 end hour | h | 1 | 0 | yes | very high (HMI P2 `End:` rendered + 12000XP manual p.56/p.69 + Modbus PDF) | yes | very high (LCD Time 1-3 field + 18kPV manual p.47 + Modbus PDF; LCD-upload round-trip proven) | no | high (Monitor Center Overview p.23 "AC Charge End Time 1-3", p.33 T1/T2/T3; was medium: 6000XP manual p.44 setting 14 AC charge start/end times 1-3; served from u16 `0x200063ec` raw; LCD untraced; writes (`tools/write6k.py`): this byte accepts 0..23 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 71 hi | ACChgEndMinute1 | AC charge P2 end minute | min | 1 | 0 | yes | very high (HMI P2 `End:` rendered + 12000XP manual p.56/p.69 + Modbus PDF) | yes | very high (LCD Time 1-3 field + 18kPV manual p.47 + Modbus PDF; LCD-upload round-trip proven) | no | high (Monitor Center Overview p.23 "AC Charge End Time 1-3", p.33 T1/T2/T3; was medium: 6000XP manual p.44 setting 14 AC charge start/end times 1-3; served from u16 `0x200063ec` raw; LCD untraced; writes (`tools/write6k.py`): this byte accepts 0..59 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 72 lo | ACChgStartHour2 | AC charge P3 start hour | h | 1 | 0 | yes | very high (HMI `P3 Start:` + 12000XP manual p.56/p.68 + Modbus PDF) | yes | very high (LCD Time 1-3 field + 18kPV manual p.47 + Modbus PDF; LCD-upload round-trip proven) | no | high (Monitor Center Overview p.23 "AC Charge Start Time 1-3", p.33 T1/T2/T3; was medium: 6000XP manual p.44 setting 14 AC charge start/end times 1-3; served from u16 `0x200063ee` raw; LCD untraced; writes (`tools/write6k.py`): this byte accepts 0..23 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 72 hi | ACChgStartMinute2 | AC charge P3 start minute | min | 1 | 0 | yes | very high (HMI `P3 Start:` + 12000XP manual p.56/p.68 + Modbus PDF) | yes | very high (LCD Time 1-3 field + 18kPV manual p.47 + Modbus PDF; LCD-upload round-trip proven) | no | high (Monitor Center Overview p.23 "AC Charge Start Time 1-3", p.33 T1/T2/T3; was medium: 6000XP manual p.44 setting 14 AC charge start/end times 1-3; served from u16 `0x200063ee` raw; LCD untraced; writes (`tools/write6k.py`): this byte accepts 0..59 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 73 lo | ACChgEndHour2 | AC charge P3 end hour | h | 1 | 0 | yes | very high (HMI P3 `End:` rendered + 12000XP manual p.56/p.69 + Modbus PDF) | yes | very high (LCD Time 1-3 field + 18kPV manual p.47 + Modbus PDF; LCD-upload round-trip proven) | no | high (Monitor Center Overview p.23 "AC Charge End Time 1-3", p.33 T1/T2/T3; was medium: 6000XP manual p.44 setting 14 AC charge start/end times 1-3; served from u16 `0x200063f0` raw; LCD untraced; writes (`tools/write6k.py`): this byte accepts 0..23 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 73 hi | ACChgEndMinute2 | AC charge P3 end minute | min | 1 | 0 | yes | very high (HMI P3 `End:` rendered + 12000XP manual p.56/p.69 + Modbus PDF) | yes | very high (LCD Time 1-3 field + 18kPV manual p.47 + Modbus PDF; LCD-upload round-trip proven) | no | high (Monitor Center Overview p.23 "AC Charge End Time 1-3", p.33 T1/T2/T3; was medium: 6000XP manual p.44 setting 14 AC charge start/end times 1-3; served from u16 `0x200063f0` raw; LCD untraced; writes (`tools/write6k.py`): this byte accepts 0..59 with the rest of the word at its boot value) | HMI trace | — | — | — |
| HR 74 | ChgFirstPowerCMD | charge-priority (PV charge first) power (not served on 12000XP; 18kPV: 0.1 kW) | % | 1 | 0 | no | n/a (not served) | yes | very high (LCD `Charge first power(kW)` 2.1 + 18kPV manual p.48/p.57 + Modbus PDF name; unit **0.1 kW**, proven through the LCD, not the Modbus PDF's %, see 18kPV) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 75 | ChgFirstSOCLimit | PV-charge-first stop SOC (HMI `PVChg First Stop SOC`) | % | 1 | 0 | yes | high (Monitor Center Overview p.23, p.34 "PV Charge Priority Stop SOC (%)"; was medium: HMI `PVChg First Stop SOC` rendered + Modbus PDF name; 12000XP manual silent) | yes | very high (LCD `Stop charge first SOC(%)` + 18kPV manual p.48/p.57 + Modbus PDF) | no | high (Monitor Center Overview p.23, p.34 "PV Charge Priority Stop SOC (%)"; was medium: firmware bounds + Modbus PDF: writes accept 1-101 % (101 = off, as for HR 227) (`tools/write6k.py`); served from u32 `0x20006924` bits 16-23; 6000XP manual silent) | HMI trace | — | — | — |
| HR 76-81 | ChgFirstStart/End{Hour,Minute}{,1,2} | charge-priority windows (not served on 12000XP) | h / min | 1 | 0 | no | n/a (not served) | yes | very high (LCD Time 1-3 field + 18kPV manual p.48/p.57 + Modbus PDF) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 82 | ForcedDischgPowerCMD | forced-discharge power (not served on 12000XP; 18kPV: 0.1 kW) | % | 1 | 0 | no | n/a (not served) | yes | very high (LCD `Discharge power(kW)` 2.1 + 18kPV manual p.48/p.58/p.63 + Modbus PDF name; unit **0.1 kW**, proven through the LCD, not the Modbus PDF's %, see 18kPV) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 83 | ForcedDischgSOCLimit | forced-discharge SOC limit (not served on 12000XP) | % | 1 | 0 | no | n/a (not served) | yes | very high (LCD `Stop discharge SOC(%)` + 18kPV manual p.48/p.58 + Modbus PDF) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 84-89 | ForcedDischgStart/End{Hour,Minute}{,1,2} | forced-discharge windows (not served on 12000XP) | h / min | 1 | 0 | no | n/a (not served) | yes | very high (LCD Time 1-3 field + 18kPV manual p.48/p.58 + Modbus PDF; LCD-upload round-trip proven for the AC-charge set) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |

Packing for every window register (68-73, 76-81, 84-89): **low byte = hour, high byte = minute**. Render-proven on the 12000XP for all six AC-charge windows HR 68-73 (see below), and LCD-traced on the 18kPV for all 18.

The `unit`/`scale` columns give the Modbus PDF's `%` for HR 66/74/82, which is the 12000XP behaviour (HR 66; 74/82 are not served there). On the 18kPV the same registers are **0.1 kW** (scale 0.1, unit kW, 1 decimal), proven through the LCD; see [18kPV](#18kpv).

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 64 ChargePowerPercentCMD | Modbus PDF p.18 | `ChargePowerPercentCMD` | charging power as a percentage, 0-100 % |
|  | others | — | silent (no HMI/LCD field on any model; no manual, Lux or Monitor Center entry) |
| HR 65 DischgPowerPercentCMD | Modbus PDF p.18 | `DischgPowerPercentCMD` | discharging power as a percentage, 0-100 % |
|  | others | — | silent (as HR 64) |
| HR 66 ACChgPowerCMD | Modbus PDF p.18 | `ACChgPowerCMD` | AC-charge percentage, 0-100 % |
|  | 18kPV LCD | `AC charge power(kW)` Charge page (p21) | two digits and one decimal, kW |
|  | 18kPV manual p.47; LCD Menu Map p.10, p.17 | `AC charge power (kW)`; `AC Charge Power (kW)` | caps the power drawn from the grid for charging |
|  | 18kPV manual p.54, p.56 (Monitor Center working modes) | `AC Charge Power(kW)` | most power to take from the grid for charging |
|  | Monitor Center Overview p.23, p.33 | `AC Charge Power (kW)`; `AC Charge Power(kW)` | the maximum grid charging power |
| HR 67 ACChgSOCLimit | Modbus PDF p.18 | `ACChgSOCLimit` | AC-charging SOC limit, 0-100 % |
|  | 18kPV LCD | `Stop AC charge SOC(%)` (p21) | whole % |
|  | 18kPV manual p.47; LCD Menu Map p.10, p.17 | `Stop AC Charge SOC (%)`; `Stop AC Charge SOC(%)/Volt(V)` | the SOC grid charging aims for |
|  | 18kPV manual p.56 (Monitor Center working modes) | `Start/Stop AC charge SOC (%)/Volt (V)` | start and stop points for grid charging |
|  | Lux LXP-LB-US 12K manual PDF page 39 (18kPV) | `Stop AC Charge SOC(%)` | target SOC of utility charging |
|  | Monitor Center Overview p.23, p.33 | `Stop AC Charge SOC (%)/Volt(V)`; `Start/Stop AC Charge SOC(%)` | the SOC at which grid charging stops |
| HR 68-73 ACChgStart/End{Hour,Minute}{,1,2} | Modbus PDF p.18 | `ACChgStartHour` … `ACChgEndMinute2` | AC charging start/end time, hour 0-23, minute 0-59, three windows |
|  | 12000XP HMI | `AC Charge Time:` › `P1 Start:` / `End:`, `P2`, `P3`, Settings › Charge p2/4 (time modes) | `HH:MM`, hour from the low byte |
|  | 12000XP manual p.56 (Fig 14.23); p.68-69 (§16.3, Monitor Center chapter) | `AC Chg Based On: According to time`; `AC Charge Start Time (1 – 3)`, `AC Charge End Time (1 – 3)` | up to three periods, 00:00-23:59; AC charges in any of them |
|  | 18kPV LCD | `Time 1`-`Time 3` start/end, Charge page (p21) | two-digit hour and minute |
|  | 18kPV manual p.47; LCD Menu Map p.10, p.17 | `AC Charge Start Time 1-3`, `AC Charge End Time 1-3` | up to three periods for grid charging |
|  | 18kPV manual p.56 (Monitor Center working modes) | `T1/T2/T3 Start and End` | the periods in which grid charging may run |
|  | 6000XP manual v1.7.3 p.44; v1.6.3 p.29 (Installer Settings, Monitor Center chapter) | `Start Time1-3` / `End Time1-3` (setting 14); `AC Charge Start Time 1-3`, `AC Charge End Time 1-3` | 00:00-23:59, default 00:00-00:00 |
|  | Lux SNA-US 6000 manual PDF page 35 (6000XP) | `Setting AC Charge time of 1 start` / `1 end` (setting 14) | 00:00-23:59, default 00:00-00:00 |
|  | Monitor Center Overview p.23, p.33 | `AC Charge Start Time 1-3`, `AC Charge End Time 1-3`; `T1/T2/T3 Start/End` | when grid charging starts and stops; p.23 adds that inside a period AC charges only while SOC and voltage are within the start/stop limits |
| HR 74 ChgFirstPowerCMD | Modbus PDF p.18 | `ChgFirstPowerCMD` | charging-priority percentage, 0-100 % |
|  | 18kPV LCD | `Charge first power(kW)` Charge first (PV) page (p26) | two digits and one decimal, kW |
|  | 18kPV manual p.48; LCD Menu Map p.10, p.17 | `PV Charge Priority power (kW)`; `Charge First Power (kW)` | caps PV charging power |
|  | 18kPV manual p.57 (Monitor Center working modes) | `PV Charge Power(kW)` | most power to charge the battery from solar |
|  | Lux LXP-LB-US 12K manual PDF page 39 (18kPV) | `charge first power(kW)` | limits PV charge power |
|  | Monitor Center Overview p.23, p.34 | `PV Charge Power(kW)` | the maximum solar charging power |
| HR 75 ChgFirstSOCLimit | Modbus PDF p.18 | `ChgFirstSOCLimit` | charging-priority SOC limit, 0-100 % |
|  | 12000XP HMI | `PVChg First Stop SOC` Settings › Application p2 | whole %, renders up to `101%` |
|  | 18kPV LCD | `Stop charge first SOC(%)` (p26) | whole % |
|  | 18kPV manual p.48; LCD Menu Map p.10, p.17 | `Stop PV Charge Priority SOC(%)`; `Stop Charge first SOC(%)/Volt(V)` | target SOC of PV charge priority |
|  | 18kPV manual p.57 (Monitor Center working modes) | `PV Charge Priority Stop SOC (%)` | stop point of the mode, by SOC |
|  | Lux LXP-LB-US 12K manual PDF page 39 (18kPV) | `Charge first SOC(%)` | target SOC for PV charge first |
|  | Monitor Center Overview p.23, p.34 | `PV Charge Priority Stop SOC (%)`; `PV Charge Priority Stop SOC(%)/Volt` | charge-first mode ends when SOC reaches it |
| HR 76-81 ChgFirstStart/End{Hour,Minute}{,1,2} | Modbus PDF p.18-19 | `ChgFirstStartHour` … `ChgFirstEndMinute2` | charging-priority start/end time, three windows |
|  | 18kPV LCD | `Time 1`-`Time 3` start/end (p26) | two-digit hour and minute |
|  | 18kPV manual p.48; LCD Menu Map p.10, p.17 | `Charge First Start Time 1-3`, `Charge First End Time 1-3` | up to three periods for PV charging first |
|  | 18kPV manual p.57 (Monitor Center working modes) | `T1/T2/T3` | three start/stop times for the mode |
|  | Monitor Center Overview p.23, p.34 | `Battery Priority Start Time 1-3`, `Battery Priority End Time 1-3`; `T1/T2/T3 Start/End` | when the charge-first setting starts and ends |
| HR 82 ForcedDischgPowerCMD | Modbus PDF p.19 | `ForcedDischgPowerCMD` | forced-discharge percentage, 0-100 % |
|  | 18kPV LCD | `Forced discharge` › `Discharge power(kW)` Discharge page (p22) | two digits and one decimal, kW |
|  | 18kPV manual p.48, p.63; LCD Menu Map p.11, p.18 | `Discharge power (kW)`; `Discharge Power(kW)` | the power the battery is forced out at |
|  | 18kPV manual p.58 (Monitor Center working modes) | `Forced Discharge Power(kW)` | upper limit of battery discharge power |
|  | Monitor Center Overview p.25, p.35 | `Forced Discharge Power(kW)` | the forced-discharge power limit |
| HR 83 ForcedDischgSOCLimit | Modbus PDF p.19 | `ForcedDischgSOCLimit` | forced-discharge SOC limit, 0-100 % |
|  | 18kPV LCD | `Stop discharge SOC(%)` (p22) | whole % |
|  | 18kPV manual p.48; LCD Menu Map p.11, p.18 | `Stop discharge` value; `Stop Discharge SOC(%)/Volt(V)` | forced discharge runs until SOC (or voltage) reaches it |
|  | 18kPV manual p.58 (Monitor Center working modes) | `Stop Discharge SOC (%)` | ends the forced discharge at this SOC |
|  | Monitor Center Overview p.25, p.35 | `Stop Discharge SOC(%)/Volt(V)`; `Stop Discharge SOC(%)/Volt` | below this SOC the forced discharge stops |
| HR 84-89 ForcedDischgStart/End{Hour,Minute}{,1,2} | Modbus PDF p.19 | `ForcedDischgStartHour` … `ForcedDischgEndMinute2` | forced-discharge start/end time, three windows |
|  | 18kPV LCD | `Time 1`-`Time 3` start/end (p22) | two-digit hour and minute |
|  | 18kPV manual p.48; LCD Menu Map p.11, p.18 | the programmed period; `Discharge Start Time 1-3`, `Discharge End Time 1-3` | up to three forced-discharge periods |
|  | 18kPV manual p.58 (Monitor Center working modes) | `T1/T2/T3` | three start/stop times for the mode |
|  | Monitor Center Overview p.25, p.35 | `Forced Discharge Start Time 1-3`, `Forced Discharge End Time 1-3`; `T1/T2/T3 Start/End` | when forced discharge starts and ends |

| field | description | vs Monitor Center |
|---|---|---|
| HR 64 ChargePowerPercentCMD | Per the Modbus PDF, a charge-power setting in %. All three models store it and accept 0-100 (boot 100 on the 12000XP); no consumer is traced on any model, so its effect is unknown. | — (silent) |
| HR 65 DischgPowerPercentCMD | Per the Modbus PDF, a discharge-power setting in %. Stored on all three models, writes 0-100; no consumer traced. | — (silent) |
| HR 66 ACChgPowerCMD | Grid (AC) charging power limit. On the 18kPV the register is 0.1 kW (raw 120 = 12.0 kW), capped at the rated power, and the firmware turns it into % of rated internally. The 12000XP and 6000XP store 0-100 with no traced consumer, so their unit isn't proven (the Modbus PDF says %); don't apply the 18kPV's kW scaling to them. | adds: the 18kPV's 0.1 kW encoding and rated-power cap; the Overview's kW isn't borne out on the 12000XP or 6000XP |
| HR 67 ACChgSOCLimit | 18kPV only: the SOC, whole %, at which grid charging stops; writes 6-100. Not served on the 12000XP or 6000XP (reads 0), which use HR 161 for this. | agrees (18kPV). narrows: on the 12000XP and 6000XP the Overview's `Stop AC Charge SOC` is HR 161 |
| HR 68 lo ACChgStartHour | Start hour (0-23) of AC-charge window P1 (T1), low byte of HR 68. On the 12000XP the windows apply in the time modes of AC Chg Based On (HR 120 = 1, 4, 5) and are pushed to the DSP, which does the time gating. Served on all three models. The Overview's "only while SOC and voltage are within the limits" condition is, on the 12000XP HMI and manual, the combined modes 4/5 (mode 1 is time only); how the 18kPV and 6000XP combine windows with limits is not traced. | adds: packing, the HR 120 mode gating and the DSP push |
| HR 68 hi ACChgStartMinute | Start minute (0-59) of window P1, high byte of HR 68. Otherwise as HR 68 lo. | adds: packing |
| HR 69 lo ACChgEndHour | End hour of window P1, low byte of HR 69. Otherwise as HR 68 lo. | adds: packing |
| HR 69 hi ACChgEndMinute | End minute of window P1, high byte of HR 69. Otherwise as HR 68 lo. | adds: packing |
| HR 70 lo ACChgStartHour1 | Start hour of window P2 (T2), low byte of HR 70. Otherwise as HR 68 lo. | adds: packing |
| HR 70 hi ACChgStartMinute1 | Start minute of window P2, high byte of HR 70. Otherwise as HR 68 lo. | adds: packing |
| HR 71 lo ACChgEndHour1 | End hour of window P2, low byte of HR 71. Otherwise as HR 68 lo. | adds: packing |
| HR 71 hi ACChgEndMinute1 | End minute of window P2, high byte of HR 71. Otherwise as HR 68 lo. | adds: packing |
| HR 72 lo ACChgStartHour2 | Start hour of window P3 (T3), low byte of HR 72. Otherwise as HR 68 lo. | adds: packing |
| HR 72 hi ACChgStartMinute2 | Start minute of window P3, high byte of HR 72. Otherwise as HR 68 lo. | adds: packing |
| HR 73 lo ACChgEndHour2 | End hour of window P3, low byte of HR 73. Otherwise as HR 68 lo. | adds: packing |
| HR 73 hi ACChgEndMinute2 | End minute of window P3, high byte of HR 73. Otherwise as HR 68 lo. | adds: packing |
| HR 74 ChgFirstPowerCMD | 18kPV only: PV charge-first (charge priority) power limit, 0.1 kW, capped at the rated power. Not served on the 12000XP or 6000XP. | adds: the 0.1 kW encoding and cap |
| HR 75 ChgFirstSOCLimit | SOC, whole %, at which PV charge-first ends. 12000XP: shown as `PVChg First Stop SOC`, accepts 1-101 (boot 101); its voltage partner is HR 201. 6000XP: accepts 1-101, no LCD field. 18kPV: accepts 0-100. What 101 means is not traced on the 12000XP (it renders as `101%`). | adds: per-model range and the HR 201 voltage partner |
| HR 76-81 ChgFirstStart/End{Hour,Minute}{,1,2} | 18kPV only: the three PV charge-first windows, start/end each packed low byte hour, high byte minute. Not served on the 12000XP or 6000XP. | agrees; the Overview's p.23 label `Battery Priority` is the same mode under another name |
| HR 82 ForcedDischgPowerCMD | 18kPV only: forced-discharge power limit, 0.1 kW, capped at the rated power. Not served on the 12000XP or 6000XP. | adds: the 0.1 kW encoding and cap |
| HR 83 ForcedDischgSOCLimit | 18kPV only: the SOC, whole %, at which forced discharge stops; writes 0-100. Not served on the 12000XP or 6000XP. | agrees on the SOC form (this register holds no voltage) |
| HR 84-89 ForcedDischgStart/End{Hour,Minute}{,1,2} | 18kPV only: the three forced-discharge windows, packed low byte hour, high byte minute. Not served on the 12000XP or 6000XP. | adds: packing |

### Per-source detail (12000XP)

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ChargePowerPercentCMD / DischgPowerPercentCMD / ACChgPowerCMD (HR 64-66) | name | names as in the field column, % 0-100 (Modbus PDF p.18); 0.1 % twins at HR 138-140 (Modbus PDF p.23) | no Settings field reads `0x2000cd5e/5f/60` (`tools/ramxref.py`: only config load, getter, setter) | not on the LCD (§14.7) nor in the portal list (§16.3, p.68); searched: power percent, charge power, discharge power, percent | medium (firmware trace / black-box + Modbus PDF only) |
|  | unit / range | %, 0-100 | — (served as raw bytes, boot 100) | — | medium (factory write check accepts 0-100, rejects 101: black-box, agrees with the Modbus PDF) |
| ACChgSOCLimit (HR 67) | all | %, 0-100 (Modbus PDF p.18) | — | — | low: **reads constant 0 on ceaa-07xx** (`reads=[]`), writes rejected (exception 2) |
| ACChgStart (HR 68) | name | `ACChgStartHour` + `ACChgStartMinute`, AC charge window 1 start (Modbus PDF p.18) | `P1 Start:` under `AC Charge Time:`, Settings › Charge p2/4, shown when *AC Chg Based On* is a time mode (1, 4, 5) | "AC Chg Based On: According to time", three periods, 00:00-23:59 (12000XP manual p.56, Fig 14.23); "AC Charge Start Time (1-3)" in the portal list (12000XP manual p.68) | very high |
|  | packing / unit | hour 0-23, minute 0-59 (two sub-fields of one register; byte order not stated) | seeded `0x0001` → `01:00`, `0x0501` → `01:05`, `0x0b01` → `01:11`: **low byte = hour, high byte = minute**, `HH:MM` | `HH:MM`, 00:00-23:59 | very high |
| ACChgEnd (HR 69) | name / unit | `ACChgEndHour/Minute` (Modbus PDF p.18) | P1 `End:` next to `P1 Start:`, editor `sub_08008b30` (`0x2000c898`); seeded `0x0102` → `02:01`, `0x1617` → `23:22` | "AC Charge End Time (1-3)" (12000XP manual p.69); window end on p.56 | very high |
| ACChgStart1 (HR 70) | name / unit | `ACChgStartHour1/Minute1` (Modbus PDF p.18) | `P2 Start:`; seeded `0x0303` → `03:03`, `0x2103` → `03:33` | period 2 (12000XP manual p.56, p.68) | very high |
| ACChgEnd1 (HR 71) | name / unit | `ACChgEndHour1/Minute1` (Modbus PDF p.18) | P2 `End:`, editor `sub_08008b90` (`0x2000c89c`); seeded `0x2c0c` → `12:44` | period 2 end (12000XP manual p.56, p.69) | very high |
| ACChgStart2 (HR 72) | name / unit | `ACChgStartHour2/Minute2` (Modbus PDF p.18) | `P3 Start:`; seeded `0x0505` → `05:05`, `0x3705` → `05:55` | period 3 (12000XP manual p.56, p.68) | very high |
| ACChgEnd2 (HR 73) | name / unit | `ACChgEndHour2/Minute2` (Modbus PDF p.18) | P3 `End:`, editor `sub_08008be4` (`0x2000c8a0`); seeded `0x3b10` → `16:59` | period 3 end (12000XP manual p.56, p.69) | very high |
| ChgFirstPowerCMD (HR 74) | all | %, 0-100 (Modbus PDF p.18) | — | not on the LCD | low: **reads constant 0 on ceaa-07xx**, writes rejected |
| ChgFirstSOCLimit (HR 75) | name | charge-priority SOC limit, % 0-100 (Modbus PDF p.18) | getter serves `(word@0x2000cdd4 >> 16) & 0xff`, boot **101**. Rendered on **Settings › Application p2**: seeding `0x2000cdd4 = (88<<16)\|567` showed `PVChg First Stop Volt:56.7V`, `PVChg First Stop SOC: 88%` (hr-new render, see HR199_255). Its low half-word is HR 201. The editors `sub_08009b80/ba8` (volt, 40.0-59.5 V) and `sub_08009bd8/c04` (SOC, max 101) edit this word. The **Charge p1** `System Charge SOC Limit` field renders the *other* copy (`0x2000cddc` = HR 228/227): seeding both, p1 showed the cddc values | not in the 12000XP manual (searched: PVChg, PV charge first, charge first, charge priority, stop SOC; Application p2 in the manual lists only AC First, p.54, and the manual has no System Charge limits either: an older revision) | **medium** (HMI traced; 12000XP manual silent) |
|  | range | 0-100 (Modbus PDF p.18) | editor max 101; seeded 101 → `101%`, 1 → `1%` (rendered as a plain percentage, no "disabled" text) | — | medium (HMI only). The factory accepts 101 and rejects 0 (T24 sweep), so the range is 1-101 %, not the Modbus PDF's 0-100. That is a range difference with the Modbus PDF only, noted below, not a conflict |
| ChgFirst windows (HR 76-81), ForcedDischg* (HR 82-89) | all | names/units as in the summary (Modbus PDF p.18-19) | — | not on the LCD (the 12000XP has no charge-priority / forced-discharge menu) | low: **read constant 0 on ceaa-07xx**; writes rejected (82/83 exception 2) or not stored |

#### Charge p2 layout per *AC Chg Based On* (HR 120 bits 1-3) — the selector for these windows

| value | HMI option text (rendered) | 12000XP manual option (p.55) | Modbus PDF (HR 120 `ACChargeType`, p.21) | sub-fields drawn (rendered) |
|---|---|---|---|---|
| 0 | `Disable` | Disable (default) | 0 disable | AC Charge Battery Current only |
| 1 | `According to time` | According to Time | 1 according to time | + `AC Charge Time:` P1-P3 Start/End (HR 68-73) |
| 2 | `According to Bat Volt` | According to Bat Voltage | 2 according to voltage | + `AC Charge Battery Voltage:` Start/End (HR 158/159) |
| 3 | `According to Bat SOC` | According to Bat SOC | 3 according to SOC | + `AC Charge Battery SOC :` Start/End (HR 160/161) |
| 4 | `Battery Volt and Time` | Battery Volt and Time | **absent** | P1-P3 windows + Voltage Start/End |
| 5 | `Battery SOC  and Time` | Battery SOC and Time | **absent** | P1-P3 windows + `AC Charge Battery SOC :` Start/End |
| 6+ | `-` (out of table) | — | — | windows only |

Rating of the enum: values 0-3 **very high** (rendered text = 12000XP manual list = Modbus PDF), values 4/5 **high** (rendered text = 12000XP manual list; 12000XP extensions the Modbus PDF's 0-3 lacks). Value 3 was medium until the 2026-12 re-rating pass rendered it (seed `0x2000c88f = 0x96`). This belongs to [HR120-SysEnable](HR120-SysEnable.md); recorded here because it gates the windows. Sub-field ⇄ register links proven in the same renders: `AC Charge Battery Current` = HR 168 (`0x2000c8ec`, 0.1 A RAM, shown whole A: 456 → `45A`), Voltage Start/End = HR 158/159 (`0x2000c8ee/f0`: 451/553 → `45.1V`/`55.3V`), SOC Start/End = HR 160/161 (`0x2000c8f2/f3`: 17/93 → `17%`/`93%`, in both mode 3 and mode 5) — see [HR158_161](HR158_161-ACChg-V-SOC-thresholds.md).

### Trace evidence

- **Modbus end:** holding getter `sub_0801d48c` (`tools/reg_ram_trace.py hr 63 90`): HR 64/65/66 → bytes `0x2000cd5e/5f/60` (raw); HR 68-73 → half-words `0x2000c896…c8a0` (settings `+0x3a…+0x44`, raw); HR 75 → `ldr [0x2000cd5c+0x78]; lsr #16; and #0xff`; HR 67, 74, 76-89 → no RAM read (constant 0).
- **HMI end:** per-field editors `sub_08008b04` (P1 Start, `0x2000c896`), `sub_08008b30` (P1 End, `c898`), `sub_08008b60` (P2 Start, `c89a`), `sub_08008b90` (P2 End, `c89c`), `sub_08008bb8` (P3 Start, `c89e`), `sub_08008be4` (P3 End, `c8a0`) each split the half-word into `uxtb` (first argument = hour) and `>> 8` (minute). No HMI code touches `0x2000cd5e-60`.
- **Render checks** (seed → Settings › Charge p2/4, keys `PA11,PC9,PA11,PA8,PA8,PA11,PA8`): HR 120 (`0x2000c88f`) = `0x92` + HR 68 = `0x0001` → `P1 Start: 01:00`; `0x0501` → `01:05`; HR 70 = `0x0303` → `P2 Start: 03:03`; HR 72 = `0x0505` → `P3 Start: 05:05`. **2026-12 re-rating pass:** HR 69 alone = `0x0102` → `End: 02:01`; then all six at once, HR 68-73 = `0x0b01 0x1617 0x2103 0x2c0c 0x3705 0x3b10` → `P1 Start: 01:11 End: 23:22`, `P2 Start: 03:33 End: 12:44`, `P3 Start: 05:55 End: 16:59`. HR 120 = `0x90|(m<<1)` for m = 0…6 gives the option texts in the table above (m = 3 rendered in the same pass). Charge p1: seeding `0x2000cdd4 = 0x4d021f` (HR 75 = 77) and `0x2000cddc = 0x580209` showed `System Charge Volt Limit: 52.1V`, `SOC Limit: 88%`, the cddc copy, not HR 75's. Application p2 (keys `PA11,PC9,PA11,PA8,PA11,PA8`): `0x2000cdd4 = (101<<16)|595` → `PVChg First Stop SOC:101%`; `(1<<16)|595` → `1%`.
- **Harness gap (closed):** earlier passes found that a non-zero *End* half-word, several non-zero windows together, or mode 3 blanked the emulated screen. With the current `tools/arm_sim.py` all of those render (above), so HR 69/71/73 and mode 3 are now render-proven.

### HR 64-66 on the 12000XP: no consumer (2026-12, prompted by the 18kPV)

The 18kPV proves HR 66/74/82 are **0.1 kW** through its LCD ([18kPV](#18kpv)). That doesn't
carry over to the 12000XP:

- **Bounds differ.** The 18kPV caps HR 66 at the rated power (`0..120` on a 12 kW model). The
  12000XP writer `sub_0801f596` takes a flat 0-100 and the boot sanitiser `sub_08013808` clamps to
  the same range, so a 12.0 kW value (120) is refused on a 12 kW unit. A 0-100 window fits the
  Modbus PDF's %, not 0.1 kW.
- **Nothing reads them.** `tools/ramxref.py 0x2000cd5e 0x2000cd61` finds only the defaults
  (`sub_08012f06`), the sanitiser, the getter and the writer. `tools/dsp_push_matrix.py` finds no
  DSP-push byte for HR 64/65/66 ([Test coverage](#test-coverage)). (ramxref resolves only
  constant-base accesses, so a block copy isn't ruled out. The push matrix covers the DSP side.)
- **Real unit:** `lxp-factory/dongle-packet-dumps/12000xp-init.pcap` reads HR 64/65/66 =
  100/100/100 (black-box, not a rating signal).

So on the 12000XP these three are stored settings with no observed effect, and their unit can't
be proven from behaviour. Ratings are unchanged (medium, black-box + Modbus PDF). A downstream map
shouldn't apply the 18kPV's kW scaling to the 12000XP.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Method:
> [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence),
> [`docs/49`](../../49-18kpv-dwin-hmi.md). Trace: `python3 tools/trace18k.py hr 63 90 --writes`.
> 18kPV manual: printed p.47 (LCD Charge settings: AC charge), p.48 (Charge first (PV), Discharge
> setting incl. Forced discharge), p.54/56 (AC charge working mode), p.57 (PV Charge Priority
> working mode), p.58 (Forced discharge working mode), p.63 (Discharge power example).

**Unlike the 12000XP, the 18kPV serves all 26 registers**, and the LCD
edits all three features: AC charge, charge-first (PV), and forced discharge.

| reg | settings RAM (bank `sub_0803ab14`) | VP (shadow `0x200079ec`, filler `sub_08035600`) | LCD page › label | LCD entry format |
|---|---|---|---|---|
| 64 / 65 | `0x20008908` / `0x20008909` (byte) | — | not on the LCD | — |
| 66 | `0x2000890a` | `511E` hi | p21 *Charge* › `AC charge power(kW)` | 2.1 digits |
| 67 | `0x2000890b` | `511E` lo | p21 › `Stop AC charge SOC(%)` | 3.0 |
| 68 / 69 | `0x2000890c…0x2000890f` (lo/hi pairs) | `511F` / `5120` (hi = hour, lo = minute) | p21 › `Time 1` start/end | 2.0 + 2.0 |
| 70-73 | `0x2000895e…0x20008965` (lo/hi pairs) | `5121`-`5124` | p21 › `Time 2-3` start/end | 2.0 + 2.0 |
| 74 | `0x20008966` | `5126` hi | p26 *Charge first(PV)* › `Charge first power(kW)` (enable toggle `5125`) | 2.1 |
| 75 | `0x20008967` | `5126` lo | p26 › `Stop charge first SOC(%)` | 3.0 |
| 76-81 | `0x20008968…0x20008973` | `5127`-`512C` | p26 › `Time 1-3` | 2.0 + 2.0 |
| 82 | `0x20008974` | `5135` hi | p22 *Discharge* › `Forced discharge` › `Discharge power(kW)` (toggle `5134`) | 2.1 |
| 83 | `0x20008975` | `5135` lo | p22 › `Stop discharge SOC(%)` | 3.0 |
| 84-89 | `0x20008976…0x20008981` | `5136`-`513B` | p22 › `Time 1-3` | 2.0 + 2.0 |

(Correction, 2026-12 re-rating pass: HR 70-73 live at `0x2000895e-65`, not
contiguous with HR 68/69 as an earlier version of this table said; `trace18k.py`
proves the same-RAM link for each.) A VP word's **high byte is the lower RAM address**. So for a window VP, hi =
the register's low byte = hour. That's the same packing as the 12000XP: **low byte = hour,
high byte = minute**.

#### Per-source detail (18kPV)

| field | attribute | Modbus PDF | 18kPV LCD (traced) | 18kPV manual | rating |
|---|---|---|---|---|---|
| HR 64 / 65 | name / range | charge / discharge power percent, % 0-100 (Modbus PDF p.18) | no VP reads `0x20008908/09`; writes 0-100 accepted, 101 refused | silent (searched: power percent, charge power, discharge power, percent: only the kW settings below) | medium (black-box + Modbus PDF) |
| HR 66 | name | `ACChgPowerCMD` (Modbus PDF p.18) | p21 `AC charge power(kW)` | "AC charge power (kW)", limits grid charging power (p.47); "AC Charge Power(kW)" (p.54, p.56) | very high |
|  | unit / decimals | %, 0-100 (Modbus PDF p.18) | 2.1 digits, `kW`: raw 120 shows `12.0` | kW | very high (0.1 kW proven through the LCD, below; the Modbus PDF's % is a unit difference only) |
| HR 67 | name / unit | `ACChgSOCLimit`, % (Modbus PDF p.18) | p21 `Stop AC charge SOC(%)`, 3.0 | "Stop AC Charge SOC (%)", grid-charge target SOC (p.47); Start/Stop AC charge SOC (p.56) | very high |
| HR 68-73 | name / packing | AC charge windows 1-3, hour/minute (Modbus PDF p.18) | p21 `Time 1-3`, 2.0 + 2.0; upload round-trip proven (below) | up to three AC charge time periods (p.47); T1/T2/T3 start and end (p.56) | very high |
| HR 74 | name | `ChgFirstPowerCMD` (Modbus PDF p.18) | p26 `Charge first power(kW)` | "PV Charge Priority power (kW)", limits PV charge power (p.48); "PV Charge Power(kW)" (p.57) | very high |
|  | unit / decimals | %, 0-100 (Modbus PDF p.18) | 2.1 digits, `kW` | kW | very high (as HR 66) |
| HR 75 | name / unit | `ChgFirstSOCLimit`, % (Modbus PDF p.18) | p26 `Stop charge first SOC(%)`, 3.0 | "Stop PV Charge Priority SOC(%)" (p.48); "PV Charge Priority Stop SOC (%)" (p.57) | very high |
| HR 76-81 | name / packing | charge-first windows 1-3 (Modbus PDF p.18) | p26 `Time 1-3`, 2.0 + 2.0 | up to three PV-charge time periods (p.48); T1/T2/T3 (p.57) | very high |
| HR 82 | name | `ForcedDischgPowerCMD` (Modbus PDF p.19) | p22 `Discharge power(kW)` | forced discharge at "Discharge power (kW)" (p.48); "Forced Discharge Power(kW)" (p.58); "Discharge power (kW)" (p.63) | very high |
|  | unit / decimals | %, 0-100 (Modbus PDF p.18) | 2.1 digits, `kW` | kW | very high (as HR 66) |
| HR 83 | name / unit | `ForcedDischgSOCLimit`, % (Modbus PDF p.19) | p22 `Stop discharge SOC(%)`, 3.0 | discharge until the "Stop discharge" value (p.48); "Stop Discharge SOC (%)" (p.58) | very high |
| HR 84-89 | name / packing | forced-discharge windows 1-3 (Modbus PDF p.19) | p22 `Time 1-3`, 2.0 + 2.0 | the programmed period (p.48); T1/T2/T3 start and stop times (p.58) | very high |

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

HR 75 is a model difference. The 12000XP accepts 101 (T24) and rejects 0. The 18kPV accepts 0-100 and **refuses 101**, which matches the Modbus PDF.

The caps are derived at boot by the settings sanitizer `sub_08017d54` from the
model code, the top 3 bits of HR 0 (settings byte `0x200088ec`). The cold
emulator doesn't reach it, so `tools/trace18k.py` sets the model code and runs
the sanitizer itself. With model 6 (12.0 kW: the only code that matches the
18kPV manual's 12000 W rated output), `trace18k.py hr 64 90 --writes` gives
HR 66/74/82 `0..120`, HR 67 `6..100`, and the windows `lo ≤ 23, hi ≤ 59`. With model 0 (5.0 kW) HR 66 is `0..50`.

**Unit of HR 66 / 74 / 82: 0.1 kW, not %.** Proven end to end through the LCD:
the register's byte is the same RAM as the VP byte (`trace18k.py` seeds the RAM
and compares), and the LCD displays and enters that byte as 2.1 digits next to a
`(kW)` label, so raw 120 shows `12.0` kW. The write cap is the rated power in
0.1 kW (120 = 12.0 kW on model 6), and the 18kPV manual names each setting in kW.
After a write the firmware converts it to percent of rated with
`sub_080364f8` (code 6: `(v·100 + 60) / 120`; 50 → 42 %, 120 → 100 %) and stores
the result at `0x20000070` / `71` / `72` for the control path. The Modbus PDF's "%"
describes that internal value, not the register. Under the rating rules this is a
unit difference with the Modbus PDF only, proven through the rendering, so it is
noted here and does not block very high. (Unlike IR 7-9, where the LCD's kW
reading of a W register is implausible, 12.0 kW here matches the rated power.)

Rated power by model code (top 3 bits of HR 0 = byte `0x200088ec`; `sub_08017d54`, emulated for every code), 0.1 kW: 0→50, 1→76,
2→80, 3→114, 4→100, 5→96, 6→120, 7→70.

### Never used on the 6000XP (2026-12)

HR 64, 65 and 66 now rate **n/a (unused)** on the 6000XP. Their bytes `0x200068ae`-`0x200068b0` are read only by the sanitizer, which resets an out-of-range value (above 100: HR 64 and 66 to 100, HR 65 to 0). They are set only by the defaults (100), and none moves a DSP byte. HR 66's old rating (high name via the Monitor Center) stays in the cell. Rule: [never used](provenance.md#never-used-fields-owner-decision-2026-12). Method and evidence: [provenance.md, 6000XP pass](provenance.md#never-used-fields-owner-decision-2026-12).

### Terminology / discrepancies

- Modbus PDF `ACChgStart/End…` vs 12000XP HMI `P1/P2/P3 Start/End` under `AC Charge Time:` vs 12000XP manual "time period 1-3" vs 18kPV LCD `Time 1-3` and 18kPV manual "T1/T2/T3". Modbus PDF index suffix (none, `1`, `2`) = P1/P2/P3 = T1/T2/T3.
- 12000XP HMI `According to Bat Volt` vs 12000XP manual "According to Bat Voltage"; HMI `Battery SOC  and Time` (double space) vs manual "Battery SOC and Time".
- **HR 75 (12000XP):** Modbus PDF `ChgFirstSOCLimit` (charge-priority SOC limit, 0-100) vs HMI `PVChg First Stop SOC` (Application p2, editor max 101, renders `101%`). Same meaning, different wording; range 1-101 vs the Modbus PDF's 0-100 is a difference with the Modbus PDF only. Not in the 12000XP manual (older revision). Not the Charge p1 `System Charge SOC Limit` (HR 227).
- **HR 66/74/82 (18kPV):** Modbus PDF unit % vs LCD and 18kPV manual kW (0.1 kW register). Resolved through the LCD, above. Names: Modbus PDF `ChgFirst…` vs LCD `Charge first` vs 18kPV manual "PV Charge Priority"; Modbus PDF `ForcedDischg…` vs LCD `Forced discharge` / `Discharge power(kW)` vs 18kPV manual "Forced Discharge Power(kW)".
- **HR 67 (18kPV):** writes accepted 6-100 (lower bound from a boot-clamped setting), vs the Modbus PDF's 0-100. A range difference with the Modbus PDF only.
- 12000XP manual §14.7 (p.55) still shows `Lead-Acid Floating Voltage` on Charge p1 and no System Charge limits, page count "x / 3"; the factory 07 image has 4 Charge pages; the manual predates it.

### Monitor Center (2026-12)

Raised from medium to high under the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision, 2026-12): a concept a Monitor Center document defines, expands on or mentions raises a medium field to high. The per-source tables above predate it.

- **HR 66** `ACChgPowerCMD`, 12000XP: Monitor Center Overview p.23, p.33 "AC Charge Power (kW)". Unit stays medium: the Overview gives kW, the black-box range 0-100 fits % or 0.1 kW.
- **HR 66** `ACChgPowerCMD`, 6000XP: Monitor Center Overview p.23, p.33 "AC Charge Power (kW)". Unit stays medium: the Overview gives kW, the write range 0-100 fits % or 0.1 kW.
- **HR 68 lo** `ACChgStartHour`, 6000XP: Monitor Center Overview p.23 "AC Charge Start Time 1-3", p.33 T1/T2/T3.
- **HR 68 hi** `ACChgStartMinute`, 6000XP: Monitor Center Overview p.23 "AC Charge Start Time 1-3", p.33 T1/T2/T3.
- **HR 69 lo** `ACChgEndHour`, 6000XP: Monitor Center Overview p.23 "AC Charge End Time 1-3", p.33 T1/T2/T3.
- **HR 69 hi** `ACChgEndMinute`, 6000XP: Monitor Center Overview p.23 "AC Charge End Time 1-3", p.33 T1/T2/T3.
- **HR 70 lo** `ACChgStartHour1`, 6000XP: Monitor Center Overview p.23 "AC Charge Start Time 1-3", p.33 T1/T2/T3.
- **HR 70 hi** `ACChgStartMinute1`, 6000XP: Monitor Center Overview p.23 "AC Charge Start Time 1-3", p.33 T1/T2/T3.
- **HR 71 lo** `ACChgEndHour1`, 6000XP: Monitor Center Overview p.23 "AC Charge End Time 1-3", p.33 T1/T2/T3.
- **HR 71 hi** `ACChgEndMinute1`, 6000XP: Monitor Center Overview p.23 "AC Charge End Time 1-3", p.33 T1/T2/T3.
- **HR 72 lo** `ACChgStartHour2`, 6000XP: Monitor Center Overview p.23 "AC Charge Start Time 1-3", p.33 T1/T2/T3.
- **HR 72 hi** `ACChgStartMinute2`, 6000XP: Monitor Center Overview p.23 "AC Charge Start Time 1-3", p.33 T1/T2/T3.
- **HR 73 lo** `ACChgEndHour2`, 6000XP: Monitor Center Overview p.23 "AC Charge End Time 1-3", p.33 T1/T2/T3.
- **HR 73 hi** `ACChgEndMinute2`, 6000XP: Monitor Center Overview p.23 "AC Charge End Time 1-3", p.33 T1/T2/T3.
- **HR 75** `ChgFirstSOCLimit`, 12000XP: Monitor Center Overview p.23, p.34 "PV Charge Priority Stop SOC (%)".
- **HR 75** `ChgFirstSOCLimit`, 6000XP: Monitor Center Overview p.23, p.34 "PV Charge Priority Stop SOC (%)".

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Writability + DSP push (HR 64-73):** [`test_dsp_push.py`](../../../tests/test_dsp_push.py) / [`dsppush_contract.py`](../../../tests/dsppush_contract.py) — `WRITABLE_64_89`/`INERT_64_89` pin which registers store, and `DSP_PUSH` pins that HR 68-73 (AC-charge windows) push to config block 4 while HR 66 (power) is stored but not pushed.
- **AC-charge windows vs RTC (HR 68-73):** [`test_timewindow.py`](../../../tests/test_timewindow.py) / [`timewindow_contract.py`](../../../tests/timewindow_contract.py) `acchg` — the factory evaluator profile (`0x08034590`) runs on the committed `ceaa-07xx_vE_260214.bin`, where these tests **pass** (`test_acchg_factory_*`); they skip cleanly on images that lack it, e.g. the older 05-series image (see [`docs/41`](../../41-charge-discharge-schedule-gates.md), [`docs/39`](../../39-parity-roadmap.md) T15).
- **HR 67 + HR 74-89:** contract-asserted **inert** in the factory image (a dongle write does not store) — see `INERT_64_89`.
- **Write validation (HR 66, T04):** [`test_settings_validate.py`](../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../tests/settings_contract.py) — in-range `50` accepted, `101` (> max 100) rejected with Modbus exception 3 (not clamped, not stored); host [`test_settings_validate.c`](../../../tests/test_settings_validate.c).
- **Flash persistence (T03):** HR 64-66, 68-73 and 75 are pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trip **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)). (HR 67 and 74/76-89 are inert/not pinned — see above.)

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 64 | ChargePowerPercentCMD | byte `0x200068ae` raw | `100` | silent |
| HR 65 | DischgPowerPercentCMD | byte `0x200068af` raw | `100` | silent |
| HR 66 | ACChgPowerCMD | byte `0x200068b0` raw | `100` | silent |
| HR 67 | ACChgSOCLimit | not served (constant, no RAM read) | `0` | silent |
| HR 68 lo | ACChgStartHour | u16 `0x200063e6` raw | `0` | p.44 setting 14 AC charge start/end times 1-3 |
| HR 68 hi | ACChgStartMinute | u16 `0x200063e6` raw | `0` | p.44 setting 14 AC charge start/end times 1-3 |
| HR 69 lo | ACChgEndHour | u16 `0x200063e8` raw | `0` | p.44 setting 14 AC charge start/end times 1-3 |
| HR 69 hi | ACChgEndMinute | u16 `0x200063e8` raw | `0` | p.44 setting 14 AC charge start/end times 1-3 |
| HR 70 lo | ACChgStartHour1 | u16 `0x200063ea` raw | `0` | p.44 setting 14 AC charge start/end times 1-3 |
| HR 70 hi | ACChgStartMinute1 | u16 `0x200063ea` raw | `0` | p.44 setting 14 AC charge start/end times 1-3 |
| HR 71 lo | ACChgEndHour1 | u16 `0x200063ec` raw | `0` | p.44 setting 14 AC charge start/end times 1-3 |
| HR 71 hi | ACChgEndMinute1 | u16 `0x200063ec` raw | `0` | p.44 setting 14 AC charge start/end times 1-3 |
| HR 72 lo | ACChgStartHour2 | u16 `0x200063ee` raw | `0` | p.44 setting 14 AC charge start/end times 1-3 |
| HR 72 hi | ACChgStartMinute2 | u16 `0x200063ee` raw | `0` | p.44 setting 14 AC charge start/end times 1-3 |
| HR 73 lo | ACChgEndHour2 | u16 `0x200063f0` raw | `0` | p.44 setting 14 AC charge start/end times 1-3 |
| HR 73 hi | ACChgEndMinute2 | u16 `0x200063f0` raw | `0` | p.44 setting 14 AC charge start/end times 1-3 |
| HR 74 | ChgFirstPowerCMD | not served (constant, no RAM read) | `0` | silent |
| HR 75 | ChgFirstSOCLimit | u32 `0x20006924` bits 16-23 | `101` | silent |
| HR 76-81 | ChgFirstStart/End{Hour,Minute}{,1,2} | not served (constant, no RAM read) | — | silent |
| HR 82 | ForcedDischgPowerCMD | not served (constant, no RAM read) | `0` | silent |
| HR 83 | ForcedDischgSOCLimit | not served (constant, no RAM read) | `0` | silent |
| HR 84-89 | ForcedDischgStart/End{Hour,Minute}{,1,2} | not served (constant, no RAM read) | — | silent |
