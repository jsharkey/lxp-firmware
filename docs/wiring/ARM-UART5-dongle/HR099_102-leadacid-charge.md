# HR 99-102, 144 — lead-acid charge/discharge

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | range |
|---|---|---|---|
| HR 99 | ChargeVoltRef | 0.1 V | 500-590 |
| HR 100 | CutVoltForDischg | 0.1 V | 400-500 |
| HR 101 | ChargeCurr | A | 0-140 (Modbus PDF; 12000XP 0-250) |
| HR 102 | DischgCurr | A | 0-140 (Modbus PDF; 12000XP 1-250) |
| HR 144 | FloatChargeVolt | 0.1 V | 500-560 |

## Side-effects of writing

**Lead-acid battery charge/discharge parameters.** Used when a non-BMS (lead-acid)
battery is configured. Persisted to config flash and pushed to the DSP (which runs
the charge controller) in the config snapshot over USART3
([`docs/08`](../../08-arm-dsp-config-protocol.md)). For BMS (lithium) packs the
equivalent limits are *read from the pack* over CAN1 instead
([`IR081_106-BMS`](IR081_106-BMS.md)).

**`HR 99` also caps the BMS charge voltage (T11a).** Even with a BMS pack, the
served/working charge-V reference is `IR 83 = min(pack 0x351 limit, HR 99)` — so
`ChargeVoltRef` is the ceiling on the pack's own request, not just a lead-acid
setpoint. Its power-on default is **574** (57.4 V — HMI-rendered and per the manual, see Provenance below), which is
what makes an out-of-range pack limit appear to "clamp" at ~57.4 V; writing HR 99
moves that ceiling. See
[`IR081_106-BMS` → Working charge-voltage derivation](IR081_106-BMS.md#working-charge-voltage-derivation-t11a).

**HR 101/102 limits widen in a parallel, battery-shared system ([docs/52](../../52-parallel-operation.md) §4).**
The writer compares `value × 10` against the runtime maxima `0x2000d0fe` / `0x2000d100`.
`sub_0801af20` sets both to **35200 (3520 A)** while HR 112 ≠ 0 and HR 110 bit 3 is set,
and to the single-unit 2500 (250 A) otherwise. Dynamic: standalone HR 101 = 1000 and
HR 102 = 3520 are refused. With HR 112 = 1 + shared both are stored, and HR 102 = 3521 is
refused. The master's HR 101/102 are therefore **system totals** (the manual's
p.37 parallel set-up says so for discharge). The manual's parallel range of 0-4480 A
(p.65) disagrees with the 3520 A cap ([docs/31 Q28](../../31-factory-quirks.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 99 | ChargeVoltRef | lead-acid charge voltage | V | 0.1 | 1 | yes | very high (HMI `Lead-Acid Charge Voltage` 0.1 V + 12000XP manual p.55 + Modbus PDF) | yes | very high (LCD `Absorb voltage(V)` 0.1 V + 18kPV manual p.48 + Modbus PDF `ChargeVoltRef`; writes 540-590) | yes | very high (LCD trace: setting 07 (lead-acid only), area 3 (battery): seeding the low byte of u16 `0x20006420` with 37/86 shows 54.9/59.8 (register × 0.1 V); the high byte drives it past the field (`999`); 6000XP manual p.41 setting 7 `ConChr` lead-acid CV voltage 50.0-59.0 V, default 56.4 V (emulated code default 574 = 57.4 V differs); Modbus PDF agrees; served from u16 `0x20006420` raw; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 48.0-59.0 V; the manual's floor is 50.0 V) | HMI trace | — | — | — |
| HR 100 | CutVoltForDischg | discharge cut-off voltage | V | 0.1 | 1 | yes | very high (HMI `Discharge Cut-off Volt` 0.1 V + 12000XP manual p.58 + Modbus PDF) | yes | very high (LCD `Off-grid Cut-off(V)` 0.1 V + 18kPV manual p.48 + Modbus PDF `CutVoltForDischg`) | yes | very high (LCD trace: setting 11 with discharge control by voltage (HR 120 bit 4 clear), area 3 (battery): seeding u16 `0x2000642e` with 456/271 shows 45.6/27.1 (register × 0.1 V); 5678 clamps to `999`; 6000XP manual p.42 setting 11 `CutOFF` cut-off voltage, from 40.0 V, default 42 V (= emulated code default 420); Modbus PDF agrees; served from u16 `0x2000642e` raw; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 40.0 V up to the lower of HR 169 and HR 162 (42.0 V with the code defaults), as checked by writing those first) | HMI trace | — | — | — |
| HR 101 | ChargeCurr | charge current limit | A | 1 | 0 | yes | very high (HMI `Charge Current Limit` whole A + 12000XP manual p.55 + Modbus PDF; its garbled "%A" unit is settled by the rendering) | yes | very high (LCD `Bat charge current limit(A)` whole A + 18kPV manual p.47 + Modbus PDF; writes 0-250) | yes | very high (LCD trace: setting 06 (first view `Ic nnA` (digits `1c`): seeding u16 `0x20006438` with 456/5678/271 shows 45/567/27 A (= register × 1)); 6000XP manual p.41 setting 6 `Ic` total charge current 0-125 A, default 125 A (emulated code default 110 differs); served from u16 `0x20006438` ÷ 10; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 0-110 A, not the manual's 125 A) | HMI trace | — | — | — |
| HR 102 | DischgCurr | discharge current limit | A | 1 | 0 | yes | very high (HMI `Discharge Current Limit` whole A + 12000XP manual p.58 + Modbus PDF; "%A" settled by the rendering) | yes | very high (LCD `Discharge current limit(A)` whole A + 18kPV manual p.48, p.62 + Modbus PDF; writes 0-250) | yes | very high (LCD trace: setting 09 (`Id nnA` (digits `1d`): seeding u16 `0x2000643a` with 456/5678/271 shows 45/567/27 A (= register × 1)); 6000XP manual p.42 setting 9 `Id` max discharge current 10-140 A, default 140 A (emulated code default 110 differs); served from u16 `0x2000643a` ÷ 10; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 0-110 A, not the manual's 10-140 A; the older manual's web setting `Discharge Current Limit(Adc)` (v1.6.3 p.30, also v1.1.7-v1.6.0) gives 1-110 A for a single battery, which matches the write limit; Lux SNA-US 6000 manual p.29 setting 9 `Id` 0-110 A, default 110 A agrees with the writes and the code default 110, so the range rests on Lux + firmware and EG4 v1.7.3's 10-140 A / 140 A is a noted manual error) | HMI trace | — | — | — |
| HR 144 | FloatChargeVolt | lead-acid floating voltage | V | 0.1 | 1 | yes | very high (HMI `Lead-Acid Floating Voltage` 0.1 V + 12000XP manual p.55 + Modbus PDF) | yes | very high (LCD `Float voltage(V)` 0.1 V + 18kPV manual p.48 + Modbus PDF; writes 500-550) | yes | very high (LCD trace: setting 08 (lead-acid only), area 3 (battery): seeding the low byte of u16 `0x20006422` with 37/86 shows 54.9/59.8 (register × 0.1 V); 6000XP manual p.42 setting 8 `FloChr` lead-acid float voltage 50.0-56.0 V, default 54.0 V (= emulated code default 540); Modbus PDF agrees; served from u16 `0x20006422` raw; `tools/seg6k.py`; writes (`tools/write6k.py`) are refused with a lithium battery type; with lead-acid set (HR 0 bits 8-9 = 1) they accept 48.0 V up to HR 99 (56.4 V); the manual's range is 50.0-56.0 V) | HMI trace | — | — | — |

Ranges disagree between sources for every field — see the detail; take the **factory-enforced** Modbus range from the T24 sweep, not the Modbus PDF.

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 99 ChargeVoltRef | Modbus PDF p.20 | `ChargeVoltRef` | lead-acid charge (given) voltage, 0.1 V, 500-590 |
|  | 12000XP HMI | `Lead-Acid Charge Voltage:` Settings › Charge p1/4 | 0.1 V, default 57.4 V, editor 48.0-59.0 V |
|  | 12000XP manual p.55 | `Lead-Acid Charge Voltage` (Fig 14.22) | label and default 57.4 V |
|  | 18kPV LCD | `Absorb voltage(V)` lead-acid page (p26, p33) | 0.1 V entry |
|  | 18kPV manual p.48 | `Absorb voltage(V)` (Charge-page figure, `Lead-acid` block) | label only |
|  | 6000XP LCD | setting 07 (lead-acid only), area 3 | 0.1 V |
|  | 6000XP manual p.41 | `ConChr` | lead-acid CV voltage, 50.0-59.0 V, default 56.4 V |
|  | Monitor Center: 12000XP manual §16 p.68; 6000XP manual v1.6.3 p.24, p.29 | `Charge Voltage(V)` | the lead-acid (bulk) charge voltage, 50-59 V |
| HR 100 CutVoltForDischg | Modbus PDF p.20 | `CutVoltForDischg` | lead-acid discharge cut-off voltage, 0.1 V, 400-500 |
|  | 12000XP HMI | `Discharge Cut-off Volt:` Settings › DisCharge p1/3 (with `Discharge Control: Use Vol`) | 0.1 V |
|  | 12000XP manual p.58 | `Discharge Cut-off Volt` (Fig 14.26) | label, default 42.0 V |
|  | 18kPV LCD | `Off-grid Cut-off(V)` discharge page (p22, p30) | 0.1 V entry |
|  | 18kPV manual p.48 | `Off-grid Cut-off (V)` | the off-grid discharge stop point (SOC and voltage variants described together) |
|  | 6000XP LCD | setting 11 (voltage discharge control), area 3 | 0.1 V |
|  | 6000XP manual p.42 | `CutOFF` | cut-off voltage from 40.0 V up to the on-grid EOD voltage, default 42 V |
|  | Monitor Center Overview p.25, p.37 | `Off-Grid Cut-Off SOC(%)/Volt(V)` | battery stops discharging below this point while off grid |
|  | Monitor Center: 12000XP manual §16 p.70; 6000XP manual v1.6.3 p.31 | `Discharge Cut-off Voltage(V)` | off-grid stop voltage, 40-56 V; the 12000XP text adds a forced +2 V recharge when the grid is present |
| HR 101 ChargeCurr | Modbus PDF p.20 | `ChargeCurr` | recharging current, unit printed `%A`, 0-140 |
|  | 12000XP HMI | `Charge Current Limit:` Settings › Charge p1/4 | whole A, default 250 A |
|  | 12000XP manual p.55 | `Charge Current Limit` (Fig 14.22) | label, 250 A |
|  | 18kPV LCD | `Bat charge current limit(A)` charge page (p21, p29) | whole A |
|  | 18kPV manual p.47; LCD Menu Map | `Bat. charge current limit (A)`; `Bat Charge Current Limit (A)` | the maximum battery charge current |
|  | 6000XP LCD | setting 06 `Ic nnA` | whole A |
|  | 6000XP manual p.41 | `Ic` | maximum charge current (utility + solar), 0-125 A, default 125 A |
|  | Monitor Center Overview p.23, p.37 | `Charge Current Limit (Adc)` | the charge-current ceiling for the whole system |
|  | Monitor Center: 12000XP manual §16 p.68; 18kPV manual v2.4.2 p.44, p.50; 6000XP manual v1.6.3 p.24, p.29 | `Charge Current Limit(Adc)` / `Charge Current Limit (Amps DC)` | system charge-current limit; 12000XP range 0-250 A single, 0-4480 A parallel |
| HR 102 DischgCurr | Modbus PDF p.20 | `DischgCurr` | discharge current, unit printed `%A`, 0-140 |
|  | 12000XP HMI | `Discharge Current Limit:` Settings › DisCharge p1/3 | whole A, default 250 A |
|  | 12000XP manual p.58 | `Discharge Current Limit` (Fig 14.26) | label, 250 A |
|  | 18kPV LCD | `Discharge current limit(A)` discharge page (p22, p30) | whole A |
|  | 18kPV manual p.48, p.62 | `Discharge current limit(A)` | the maximum battery discharge current |
|  | 6000XP LCD | setting 09 `Id nnA` | whole A |
|  | 6000XP manual p.42 | `Id` | maximum discharge current 10-140 A, default 140 A |
|  | Lux SNA-US 6000 manual p.29 (6000XP) | `Id` | 0-110 A, default 110 A |
|  | Monitor Center Overview p.25, p.37 | `Discharge Current Limit (Adc)` | the maximum discharge current while the grid is up |
|  | Monitor Center: 12000XP manual §16 p.70; 18kPV manual v2.4.2 p.52; 6000XP manual v1.6.3 p.26, p.30 | `Discharge Current Limit(Adc)` | discharge-current limit; 12000XP 1-250 A, 6000XP 1-110 A single battery, 1-4480 A parallel |
| HR 144 FloatChargeVolt | Modbus PDF p.23 | `FloatChargeVolt` | float voltage, 0.1 V, 500-560 |
|  | 12000XP HMI | `Lead-Acid Floating Voltage:` Settings › Charge p1/4 (lead-acid battery type only) | 0.1 V |
|  | 12000XP manual p.55 | `Lead-Acid Floating Voltage` (Fig 14.22) | label, default 54.0 V |
|  | 18kPV LCD | `Float voltage(V)` lead-acid page (p26, p33) | 0.1 V entry |
|  | 18kPV manual p.48; LCD Menu Map | `Float voltage(V)`; `Float Voltage (V)` | label only |
|  | 6000XP LCD | setting 08 (lead-acid only), area 3 | 0.1 V |
|  | 6000XP manual p.42 | `FloChr` | lead-acid float voltage 50.0-56.0 V, default 54.0 V |
|  | Monitor Center: 12000XP manual §16 p.68; 6000XP manual v1.6.3 p.29 | `Floating Voltage(V)` | lead-acid float voltage, must sit below the charge voltage; 50-58 V (12000XP) / 50-56 V (6000XP) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 99 ChargeVoltRef | Lead-acid charge (absorb/CV) voltage, 0.1 V. It is also the ceiling on a BMS pack's own charge-voltage request (IR 83 = min(pack limit, HR 99)), so it matters with lithium too. Default 57.4 V (56.4 V after selecting lead-acid); write range is per model (12000XP up to 59.0 V with no floor at 50 V; 18kPV 54.0-59.0 V; 6000XP 48.0-59.0 V). | — (Overview silent); the manual chapters' "lead-acid charge voltage" narrows it: it misses the BMS-ceiling role |
| HR 100 CutVoltForDischg | Off-grid discharge cut-off voltage, 0.1 V, used when discharge control is by voltage. Default 42.0 V; the 12000XP accepts 40.0-49.9 V, the 18kPV only its default 40.0 V, the 6000XP 40.0 V up to the lower of HR 169 / HR 162. | adds: the scale, per-model write range and the voltage-mode gate. The 12000XP chapter's forced +2 V recharge is not traced |
| HR 101 ChargeCurr | Battery charge-current limit, whole amps (the 12000XP holds it internally in 0.1 A); applies to lithium as well as lead-acid. 12000XP and 18kPV 0-250 A (12000XP default 250), 6000XP 0-110 A (default 110). In a battery-shared parallel system the 12000XP master's value is a system total, capped at 3520 A. | agrees (system-wide limit); adds: unit, per-model range, the parallel 3520 A cap (the 12000XP chapter's 4480 A isn't accepted) |
| HR 102 DischgCurr | Battery discharge-current limit, whole amps. 12000XP and 18kPV accept up to 250 A (12000XP default 250), 6000XP 0-110 A (default 110). Parallel behaviour as HR 101. | adds: unit and per-model range. Its "while the grid is on" condition is not traced |
| HR 144 FloatChargeVolt | Lead-acid float voltage, 0.1 V, at or below the charge voltage (HR 99). Default 54.0 V. Writes are refused unless the battery type is lead-acid (12000XP, 6000XP); then 48.0 V up to HR 99 (12000XP also ≤ 58.0 V); the 18kPV accepts 50.0-55.0 V. | — (Overview silent); the manual chapters agree on float ≤ charge voltage; we add the battery-type gate and the 48.0 V floor |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ChargeVoltRef (HR 99) | name | `ChargeVoltRef`, lead-acid charge voltage (Modbus PDF p.20) | `Lead-Acid Charge Voltage:` Settings › Charge p1/4 (both battery types) | "Lead-Acid Charge Voltage" (12000XP manual p.55, Fig 14.22); "Charge Voltage(V)" portal (12000XP manual p.68) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`56.7V`) | V, 1 dp (`57.4V`) | very high |
|  | default | — | 574 → `57.4V` | 57.4 V | very high |
|  | range | 500-590 | editor 480-590 (48.0-59.0 V) | 50-59 V | conflict (HMI min 48 V — the 07-series "#10 min 50 → 48 V" change, [docs/11](../../11-12000xp-revisions.md); Modbus write accepts below 500, max 590) |
| CutVoltForDischg (HR 100) | name | `CutVoltForDischg`, lead-acid discharge cut-off (Modbus PDF p.20) | `Discharge Cut-off Volt:` Settings › DisCharge p1/3, shown when `Discharge Control: Use Vol` | "Discharge Cut-off Volt" (12000XP manual p.58, Fig 14.26); portal 12000XP manual p.70 | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`45.6V`) | V, 1 dp | very high |
|  | default | — | boot value 420 (getter; default screen not rendered in Volt mode) | 42.0 V | high |
|  | range | 400-500 | editor min 40.0 V, max ≤ 56.0 V and further clamped by other settings (`sub_08009dac` reads `0x2000c903`) | 40-56 V | conflict (Modbus write enforces 400-499 — T24) |
| ChargeCurr (HR 101) | name | `ChargeCurr`, charging current (Modbus PDF p.20) | `Charge Current Limit:` Settings › Charge p1/4 | "Charge Current Limit" (12000XP manual p.55, Fig 14.22); portal 12000XP manual p.68 | very high |
|  | unit / scale | printed as "%A" (garbled), 0-140 | RAM `0x2000c8e8` holds **0.1 A**; HMI shows whole A (raw 1234 → `123A`, truncated); the register serves RAM ÷ 10 = **A** | A | very high (HMI + 12000XP manual agree on A; the Modbus PDF's unit text is a typo, and the rendering proves whole amps) |
|  | default / range | 0-140 | 2500 (0.1 A) → `250A`; editor max is dynamic (`0x2000d0e4+0x1a`) | 250 A; 0-250 (single), 0-4480 parallel (12000XP manual p.68) | high (HMI default 250 A + 12000XP manual 0-250; the Modbus PDF's 140 is the 18kPV limit and the factory accepts > 140, docs/31 Q6; noted, not a conflict with the model's own sources) |
| DischgCurr (HR 102) | name | `DischgCurr`, discharge current (Modbus PDF p.20) | `Discharge Current Limit:` Settings › DisCharge p1/3 | "Discharge Current Limit" (12000XP manual p.58, Fig 14.26); portal 12000XP manual p.70 | very high |
|  | unit / scale | "%A", 0-140 | RAM `0x2000c8ea` 0.1 A, shown whole A (1234 → `123A`); register = RAM ÷ 10 | A, 250 A default, 1-250 | very high (HMI + 12000XP manual; Modbus PDF "%A" typo, unit proven by the rendering) |
| FloatChargeVolt (HR 144) | name | `FloatChargeVolt`, float voltage (Modbus PDF p.23) | `Lead-Acid Floating Voltage:` Settings › Charge p1/4 — **only when Battery Type = Lead-Acid** (p1 then has 5 rows) | "Lead-Acid Floating Voltage" (12000XP manual p.55, Fig 14.22); "Floating Voltage(V)" portal 12000XP manual p.68 | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`53.1V`) | V, 1 dp (`54.0V`) | very high |
|  | default / range | 500-560 | boot value 540 (getter); editor min 48.0 V, max 58.0 V (and ≤ charge voltage when lead-acid). **Modbus write is battery-type-gated:** refused (exception 3) unless HR 0 bits 8-9 = 1 (lead-acid); then 48.0 V .. min(HR 99, 58.0 V) (`sub_0801f596` @`0x08020fa0`) — the same window as the editor | 54.0 V; 50-58 V, below charge voltage | conflict on the floor only (firmware 48.0 V vs 12000XP manual 50 V; the Modbus PDF also says 50 V). The old "rejects every value" (docs/31 Q11) was the lithium bare boot: **explained** |

### Trace evidence

- **Modbus end:** `sub_0801d48c` — HR 99 → `0x2000c8d0` raw, HR 100 → `0x2000c8de` raw, HR 101 → `0x2000c8e8` **÷ 10** (probe `0x1234 → 0x01d2`), HR 102 → `0x2000c8ea` ÷ 10, HR 144 → `0x2000c8d2` raw (settings base `0x2000c85c` + `0x74/0x82/0x8c/0x8e/0x76`).
- **HMI end:** editors `sub_08009a48` (`+0x74`, 480-590, 1 dp), `sub_08009a80` (`+0x76`; max = min(HR 99, 580) when the battery-type field `0x2000c867` bits 8-9 = 1), `sub_08009c8c` (`+0x8c`, divisor 10), `sub_08009c3c` (`+0x8e`, divisor 10), `sub_08009dac` (`+0x82`, min 400).
- **Write end (HR 144):** `480 ≤ v < 581`, battery type = 1, and `v ≤ +0x74` (HR 99); else exception 3. Black-box (fresh boot per value): lithium boot HR 144 = 500/540 → reject:3. After `HR 0 = 0x99c0`: 479 reject:3, 480/500/540/560/564 accept, 565 reject:3 (HR 99 = 564 after the lead-acid defaults). With HR 99 = 590 too: 580 accept, 581 reject:3. HR 99-102 have no battery-type gate.
- **Lead-acid defaults:** selecting lead-acid (HMI Common › SET, or a Modbus write of HR 0) resets HR 99 57.4 → **56.4 V**. HR 100-102 and HR 144 keep their values ([HR147_148](HR147_148-battery-capacity.md#how-the-battery-type-is-selected)).
- **Second render path (lead-acid):** Data › Battery `Vchgref` (IR 83) is the active lead-acid charge target. It shows HR 99 in bulk (the lead-acid re-crawl showed `Vchgref: 56.4V` = HR 99's lead-acid default), HR 144 in float (seeded stage 3 + `c8d2=531` → `Vchgref: 53.1V`) and HR 149 in equalize ([HR149_151](HR149_151-equalization.md)). Source: `fn_FreedWON` lead-acid branch @`0x08035d68`.
- **Render checks:** Charge p1 with `c8e8=1234, c8d0=567` → `Charge Current Limit: 123A`, `Lead-Acid Charge Voltage: 56.7V`. Battery type set to lead-acid (`0x2000c867 = 0x99c0`) + `c8d2=531` → p1 adds `Lead-Acid Floating Voltage: 53.1V` (and Common p1 shows `Battery Type: Lead-Acid battery`). DisCharge p1 with HR 120 = `0x80` (Use Vol), `c8ea=1234`, `c8de=456` → `Discharge Current Limit: 123A`, `Discharge Cut-off Volt: 45.6V`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 99 103 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 99 | u16 `0x20008990` | `512D` | lead-acid page (p26, p33) `Absorb voltage(V)`, 3.1 |
| HR 100 | u16 `0x20008910` | `513C` | discharge page (p22, p30) `Off-grid Cut-off(V)`, 2.1 |
| HR 101 | u16 `0x200089ae` | `512F` | charge page (p21, p29) `Bat charge current limit(A)`, 5.0 |
| HR 102 | u16 `0x200089b0` | `513D` | discharge page (p22, p30) `Discharge current limit(A)`, 5.0 |
| HR 144 | u16 `0x200089aa` | `512E` | lead-acid page (p26, p33) `Float voltage(V)`, s16 3.1 |

- **18kPV manual:** p.47 describes `Bat. charge current limit (A)` (maximum charge current); p.48 describes `Discharge current limit(A)` and the `On-grid / Off-grid Cut-off` SOC and voltage fields, and p.62 repeats the discharge current limit. The lead-acid fields have no text of their own ("set parameters in these programs", p.48), but the Charge-page figure (18kPV manual p.48 figure) shows the `Lead-acid` block with `Absorb voltage(V)`, `Float voltage(V)` and `Start derate Volt(V)`. Those labels and units match the LCD page images, so each field has LCD (traced) + 18kPV manual + Modbus PDF: **very high**. The 18kPV manual gives no ranges or defaults for any of the five.
- **Terminology:** the Modbus PDF's charge voltage is the LCD's (and 18kPV manual's) "Absorb voltage". The Modbus PDF's generic discharge cut-off is labelled "Off-grid" on the LCD, next to a separate on-grid cut-off field.
- **Write limits (defaults loaded):**
  - HR 99 accepts 540-590 and HR 144 accepts 500-550 (float ≤ absorb).
  - HR 100 accepts only its default, 400. I didn't find what pins it: raising HR 118 (derate start) to 500 doesn't widen it.
  - HR 101/102 accept 0-250.

### Terminology / discrepancies

- Modbus PDF `ChargeCurr`/`DischgCurr` "recharging/discharge current" vs HMI/12000XP manual "Charge/Discharge Current Limit". The Modbus PDF's unit cell "%A" is a typo; the 12000XP serves whole amps (the HMI stores 0.1 A internally).
- HR 101 applies to lithium too (it is the general charge-current limit), not only lead-acid as the Modbus PDF row suggests.
- **Lead-acid-only rows (2026-12 lead-acid re-crawl):** the only row these registers gain in lead-acid mode is Charge p1 `Lead-Acid Floating Voltage` (HR 144). Charge p2-4 and DisCharge p1-3 have the same rows with either type, except that DisCharge p1 shows the `Use Vol` rows after a type change because the defaults reset HR 120.
- The 12000XP manual's Charge p1 (12000XP manual p.55) shows Floating Voltage unconditionally; the factory HMI shows it only for a lead-acid battery type and shows System Charge Volt/SOC Limit (HR 228/227) instead in the lithium layout.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 101 (ChargeCurr):** write/read-back [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_modbus_charge_current_write_read`; flash persistence `test_settings_persist_across_cold_boot`; cross-image persistence [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py); HMI edit [`test_hmi.c`](../../../tests/test_hmi.c) (`HR_CHARGE_CURR`).
- **Write validation (T04):** [`test_settings_validate.py`](../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../tests/settings_contract.py) — HR 101 `141` (> spec max 140) is **accepted** (cold default also reads `250`): the factory enforces no upper bound ([`docs/31`](../../31-factory-quirks.md) Q6, replicated for parity). Host [`test_settings_validate.c`](../../../tests/test_settings_validate.c).
- **HR 99 (ChargeVoltRef):** exercised as the BMS charge-V ceiling (T11a) — `IR 83 = min(0x351, HR 99)`: factory-oracled sim test [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_bms_charge_volt_ref_clamps_to_setting` (+ the two `*telemetry*` tests for the pass-through branch), and the pure-function boundary sweep [`test_bms_limits.c`](../../../tests/test_bms_limits.c).
- **DSP config-push grid-charge slot (T10):** the per-block filler packs these into the ARM→DSP config frame — HR 101 (ChargeCurr)→block 6 @0x17, HR 102 (DischgCurr)→block 6 @0x1b (both A→0.1 A, ×10), HR 99 (ChargeVoltRef)→block 6 @0x25 (0.1 V). Differentially verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH` in [`dsppush_contract.py`](../../../tests/dsppush_contract.py)); see [block-03_06-gridcharge-slots.md](../ARM-USART3-DSP/block-03_06-gridcharge-slots.md).
- **HR 100 (CutVolt) write validation (T24/T24b):** the whole-HR sweep
  ([`test_wrsem_sweep.py`](../../../tests/test_wrsem_sweep.py) /
  [`wrsem_expected.py`](../../../tests/wrsem_expected.py)) found the factory enforces
  `400-499` (rejects the spec's 500); ours replicates it (host boundaries in
  [`test_settings_validate.c`](../../../tests/test_settings_validate.c)). HR 99 is
  validated one-sided (accepts below 500, max 590 — see the sweep). **DSP push
  (T25/T10):** HR 100 also lands in config-frame **block 0 @0x21** (BE16, 0.1 V) —
  the byte the old block-0 map read as a constant `0x01a4`=420 is really this
  setting's default; ours emits it (`GRID_PUSH`, locked in `test_dsp_config.c`).
- **HR 144 (FloatVolt):** the factory rejects *every* probed value in the bare-boot
  state (docs/31 Q11). The precondition is now known: lead-acid battery type, plus
  48.0 V ≤ v ≤ min(HR 99, 58.0 V). The factory side is pinned in
  [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py)
  `test_leadacid_hr_write_windows`; the HR 99 / HR 120 lead-acid defaults are pinned in
  `test_battery_type_write_loads_leadacid_defaults`. Ours is still permissive, a recorded
  `OURS_DEVIATIONS` entry. It can now be made to match, but that needs the battery-type
  field (HR 0) in ours.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 99 | ChargeVoltRef | u16 `0x20006420` raw | `574` | p.41 setting 7 `ConChr` lead-acid CV voltage 50.0-59.0 V, default 56.4 V (emulated code default 574 = 57.4 V differs) |
| HR 100 | CutVoltForDischg | u16 `0x2000642e` raw | `420` | p.42 setting 11 `CutOFF` cut-off voltage, from 40.0 V, default 42 V (= emulated code default 420) |
| HR 101 | ChargeCurr | u16 `0x20006438` ÷ 10 | `110` | p.41 setting 6 `Ic` total charge current 0-125 A, default 125 A (emulated code default 110 differs) |
| HR 102 | DischgCurr | u16 `0x2000643a` ÷ 10 | `110` | p.42 setting 9 `Id` max discharge current 10-140 A, default 140 A (emulated code default 110 differs) |
| HR 144 | FloatChargeVolt | u16 `0x20006422` raw | `540` | p.42 setting 8 `FloChr` lead-acid float voltage 50.0-56.0 V, default 54.0 V (= emulated code default 540) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 101 | ChargeCurr | setting 06 (first view `Ic nnA` (digits `1c`): seeding u16 `0x20006438` with 456/5678/271 shows 45/567/27 A (= register × 1)) |
| HR 102 | DischgCurr | setting 09 (`Id nnA` (digits `1d`): seeding u16 `0x2000643a` with 456/5678/271 shows 45/567/27 A (= register × 1)) |
| HR 99 | ChargeVoltRef | setting 07 (lead-acid only), area 3 (battery): seeding the low byte of u16 `0x20006420` with 37/86 shows 54.9/59.8 (register × 0.1 V); the high byte drives it past the field (`999`) |
| HR 100 | CutVoltForDischg | setting 11 with discharge control by voltage (HR 120 bit 4 clear), area 3 (battery): seeding u16 `0x2000642e` with 456/271 shows 45.6/27.1 (register × 0.1 V); 5678 clamps to `999` |
| HR 144 | FloatChargeVolt | setting 08 (lead-acid only), area 3 (battery): seeding the low byte of u16 `0x20006422` with 37/86 shows 54.9/59.8 (register × 0.1 V) |
