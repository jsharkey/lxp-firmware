# HR 176-180 — grid/generator power caps, fan 1/2 config, FunctionEn2, AFCI threshold

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | 07 boot | HMI field |
|---|---|---|---|---|
| HR 176 | MaxGridInputPower | **0.1 kW** (Modbus PDF says W) | 240 (24.0 kW) | Settings › Common p2 `Max Grid In Power` |
| HR 177 | GenRatePower | 1 W | 15000 | Settings › Charge p3 `Max. Gen Input Power` |
| HR 178 | *(blank in the Modbus PDF)* — fan 1 / fan 2 config | packed bytes | 0x8D8D (factory default; see below) | Settings › Other (single page) rows 2-3 `Fan1/Fan2 Slope` + `Max Speed` |
| HR 179 | uFunctionEn2 | bitfield | 0 | several checkboxes (table below) |
| HR 180 | AFCIArcThreshold | — (raw, same units as IR 145-148) | 150 | 0-65535 accepted; boot resets a value < 1 (signed) to 150 |

## Field layout

**HR 178** — low byte = **fan 1** (`0x2000c883`), high byte = **fan 2** (`0x2000c884`). In
each byte **bit 0 = `Slope` enable** (checkbox), **bits 1-7 = `Max Speed` in %**
(the HMI shows `byte >> 1`; its editor stores `(speed << 1) | slope`). Fans 3-5
use the same byte format in **HR 246/247** ([HR199_255](HR199_255-beyond-spec.md)).

**What the fan bytes do** (static read, ceaa-07xx): the fan task `sub_080172d0`
(called from the main loop `sub_0801b3dc`) reads the Fan1, Fan2, Fan4 and Fan5 bytes
(never Fan3). Per fan it clamps `Max Speed` to 10-100 %; if `Slope` is **clear** the cap
is 100 %, if **set** the cap is the configured `Max Speed`. The computed duty targets
(`0x2000db80/81`, `0x2000db85-88`) are limited to that cap with a 10 % floor, and
`sub_08017d24` ramps four channels into TIM1 CCR1-4 (`sub_0803357c`…`sub_080335d0`,
compare < 4801) — the four fan PWM pins PE9/PE11/PE13/PE14 ([docs/16](../../16-arm-io-map.md)).
So `Slope` effectively enables the custom `Max Speed` cap. Which fan feeds which TIM1
channel is not traced. No DSP push of the fan bytes was found.

**HR 179 uFunctionEn2** — the low 16 bits of the 32-bit word at `0x2000c87f` (its
high 16 bits are served as HR 226, see [HR199_255](HR199_255-beyond-spec.md)):

| bit | Modbus PDF name (p.25) | 12000XP HMI field | evidence |
|---|---|---|---|
| 0 | ACCTDirection (0 normal / 1 reversed) | `CT Direction Reversed:` (field-table entry 34), Application p3 (Hybrid Setting) row 6, drawn only while `Grid CT Connection` (HR 226 b2) is checked (corrected 2026-12: earlier "on no screen") | drawer `sub_08008148` (byte `& 1`) |
| 1 | PVCTDirection | — | Modbus PDF only |
| 2 | AFCIAlarmClr (0 null / 1 clear) | `PV Arc Fault Clear: Clear` (Application p1) — an action button | drawer `sub_080089bc` (`ubfx #2,#1`); **driven**: Enter on `Clear` sets the bit (`0x080089a6`), and `0x0801ad9a` clears it again |
| 3 | BatWakeupEn | — (the field-table entry `Battery Wake up` is drawn by no Settings page in any battery type; its drawer reads HR 0's battery-type bits only to grey itself, 2026-12 re-crawl. Rendered by swapping it onto a page, it is a `YES?` button that only shows "set ok" and writes nothing, so it doesn't touch this bit) | Modbus PDF only |
| 4 | VoltWattEn | — | Modbus PDF only |
| 5 | TriptimeUnit | — | Modbus PDF only |
| 6 | ActPowerCMDEn | — | Modbus PDF only |
| 8 | — (beyond the Modbus PDF) | `Generator Boost Enable:` (Charge p3) | drawer `sub_08008faa`; **rendered** |
| 11 | — | `AC Couple Enable:` (DisCharge p3) | drawer `sub_0800a1c0`; rendered ✓ when set and ☐ when clear. Writing it together with bit 13 is refused (exception 3, `0x08021658`). Runtime: gates IR 77 bit 2 and IR 153 AC-couple power ([IR153_235](IR153_235-beyond-spec.md#ir-153--ac-couple-power)) |
| 12 | — | `PV Arc:` (Application p1) — AFCI enable | drawer `sub_08008976`; **rendered** |
| 13 | — | `Smart Load Enable:` (DisCharge p2) | drawer `sub_08009f82`; **rendered** |
| 14 | — | `RSD Enable:` (Application p1) — **inverted: bit set = RSD disabled** | drawer `sub_08008930` (`>>14 & 1 ^ 1`); editor `sub_08008900` sets the bit when the box is cleared; **rendered both ways** |
| 15 | — | `Grid Always On:` (DisCharge p2) | drawer `sub_0800a014`; **rendered** |

Bits 7, 9, 10: no HMI drawer reads them.

## Where it lives

| reg | RAM | served as |
|---|---|---|
| HR 176 | `0x2000cdd8` u32, **bits 16-31** | `>> 16` (bit-walk: RAM bit 16 → reg bit 0) |
| HR 177 | `0x2000c905` u16 (settings `+0xa9`) | raw |
| HR 178 | `0x2000c883` (low), `0x2000c884` (high) | bytes packed |
| HR 179 | `0x2000c87f` u32, bits 0-15 (settings `+0x23`) | low half |
| HR 180 | `0x2000c8dc` u16 (settings `+0x80`) | raw |

HMI editor bounds: Max Grid In Power step 1 (0.1 kW), min 0, max = runtime limit
`0x2000d0f0`; Max. Gen Input Power **step 500 W**, min 0, max = runtime limit
`0x2000d0f2`; Fan Max Speed **10-100 % in 5 % steps** (drawer `sub_080082a8` passes
step 5 / min 10 / max 100 to `sub_08006a38`; driven in the emulator: 11 % −5 −5 → 10 %
(clamped), 99 % +5 +5 → 100 % (clamped), 11 % +5 +5 → 21 %; the slope bit is kept).

## Side-effects of writing

HR 176/177/179/180: not characterised — no boundary vectors in `wrsem_expected.py`,
no `SETTINGS_MAP` slot.

**HR 176/177 in a parallel system ([docs/52](../../52-parallel-operation.md) §4).** The
write limits are the runtime maxima `0x2000d0f0` (HR 176) / `0x2000d0f2` (HR 177), which
`sub_0801af20` rewrites each cycle: 240 / 15000 standalone, **9990 / 65534** once HR 112 ≠ 0.
That matches the 12000XP manual's "0-15,000 W single, 0-65,534 W parallel". Writing HR 112
= 1/3 also *sets* HR 176 = 9990 and HR 177 = 65534. Writing HR 112 = 0 restores 240 / 15000.
HR 177 is pushed to the DSP as config **block 3 @0x19** (BE16; fresh-boot diff of 10000 vs
12000), and HR 176 to no block. Dynamic: standalone HR 176 = 5000 / HR 177 = 40000 are
refused, and both are stored with HR 112 = 1 (`tools/parallel_probe.py limits`). Note HR 179 shares its RAM word with HR 226: a write to one may not disturb
the other half (untested).

**HR 178 (fans 1/2), probed over the dongle write path (fresh boot per value):** the
write is accepted only if **both** bytes have `Max Speed` (`byte >> 1`) in **10-100**;
the slope bit is unconstrained. Otherwise exception 3 and neither byte is stored
(`0x8d12`, `0x138d`, `0xcbca`, `0x0100`, `0xffff` rejected; `0x1514`, `0xc9c8`,
`0x8d14`, `0x8dc9` accepted and stored byte-for-byte). Same rule for HR 246/247
([HR199_255](HR199_255-beyond-spec.md#side-effects-of-writing)). Boot sanitizer
`sub_08013808` (static): a stored speed **< 11 or > 100** is reset to 70 % with the
slope bit kept, so a 10 % written over Modbus or the HMI would not survive a reboot
(not exercised on a persisted value).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 176 | MaxGridInputPower | Max grid input power | kW | 0.1 | 1 | yes | high (Monitor Center Overview p.21, p.28 "Max. AC Input Power(kW)", in kW as the render shows; was medium: HMI `Max Grid In Power` 0.1 kW, render-proven; 12000XP manual silent on the setting; Modbus PDF's W is a unit difference the render settles) | no | high name, medium unit (Monitor Center Overview p.21, p.28 "Max. AC Input Power(kW)"; unit stays medium: kW per the Overview, but the 18kPV firmware accepts any word and no scale is traced; was medium: firmware: u16 `0x20008a12`, default 65535, any word; no LCD field; 18kPV manual silent) | yes | high (Monitor Center Overview p.21, p.28 "Max. AC Input Power(kW)", in kW as the LCD shows; was medium: LCD trace: setting 35 `P-grd`, area 5 (grid): seeding the low byte of u32 `0x20006928`'s high half (`0x2000692a`) with 37/86 shows 3.70/8.60, i.e. the register in 0.1 kW (code default 80 = 8.00); the Modbus PDF's unit is W, which the LCD contradicts as the 12000XP HMI does; served from u32 `0x20006928` high half; 6000XP manual silent (setting 35 is not in the v1.7.3 manual's list); `tools/seg6k.py`; writes (`tools/write6k.py`) accept 0-80 (8.0 kW): the limit is RAM `0x20006b42`, which boot fills with 80) | HMI trace | — | — | — |
| HR 177 | GenRatePower | Max generator input power | W | 1 | 0 | yes | very high (HMI `Max. Gen Input Power` 1 W + 12000XP manual p.57, p.69 + Modbus PDF) | yes | very high (LCD `Gen rated power(kW)` 0.1 kW + 18kPV manual p.49 figure and text + Modbus PDF meaning; **18kPV unit is 0.1 kW**, default 120 = 12.0 kW, not the Modbus PDF's W) | yes | very high (LCD trace: setting 18 (`GEN nnnn`: seeding u16 `0x20006455` with 456/5678/271 shows 456/5678/271 W (= register × 1)); 6000XP manual p.45 setting 18 `Max Generator Input Power` 0-7369 W, default 7369 (emulated code default 7370, one more); served from u16 `0x20006455` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 0-7370 W: the limit is RAM `0x20006b44`, which boot fills with 7370; the manual's top is 7369; the older manual's web setting `Max. Generator Input Power(W)` (v1.6.3 p.30, also v1.1.7-v1.6.0) gives 0-7,370 W for one inverter (0-65,534 W in parallel), the write limit exactly) | HMI trace | — | — | — |
| HR 178 lo bit 0 | Fan1Slope | Fan 1 slope enable | — | 1 | 0 | yes | high (HMI seeded render + 12000XP manual p.59 Fig 14.27; Modbus PDF row blank) | no | n/a (not served: reads constant 0, writes refused) | no | medium (6000XP manual p.47 setting 24 `Fan Speed Setting`: Fan1/2 slope enable/disable, default disable (= emulated code default 0); served from byte `0x200063ce` + byte `0x200063cd`; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 178 lo bits 1-7 | Fan1MaxSpeed | Fan 1 max speed | % | 1 | 0 | yes | high (HMI seeded render + 12000XP manual p.59 Fig 14.27; write range 10-100 = 12000XP manual p.71; Modbus PDF row blank) | no | n/a (not served: reads constant 0, writes refused) | yes | very high (LCD trace: setting 24, `FAN1 nnn` view: seeding `0x200063cd` (this register byte, getter-checked) shows bits 1-7 (142 → `071`, 86 → `043`, 12 → `006`); 6000XP manual p.47 setting 24: fan speed 20-100 %, default 70 % (= emulated code default 70); Modbus PDF agrees; served from byte `0x200063ce` + byte `0x200063cd`; `tools/seg6k.py`; writes (`tools/write6k.py`): this field accepts 20-100 %, the manual's range (the byte 40-201 with the slope bit free)) | HMI trace | — | — | — |
| HR 178 hi bit 0 | Fan2Slope | Fan 2 slope enable | — | 1 | 0 | yes | high (HMI seeded render + 12000XP manual p.59 Fig 14.27; Modbus PDF row blank) | no | n/a (not served: reads constant 0, writes refused) | no | medium (6000XP manual p.47 setting 24 `Fan Speed Setting`: Fan1/2 slope enable/disable, default disable (= emulated code default 0); served from byte `0x200063ce` + byte `0x200063cd`; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 178 hi bits 1-7 | Fan2MaxSpeed | Fan 2 max speed | % | 1 | 0 | yes | high (HMI seeded render + 12000XP manual p.59 Fig 14.27; write range 10-100 = 12000XP manual p.71; Modbus PDF row blank) | no | n/a (not served: reads constant 0, writes refused) | yes | very high (LCD trace: setting 24, `FAN2 nnn` view: seeding `0x200063ce` (this register byte, getter-checked) shows bits 1-7 (142 → `071`, 86 → `043`, 12 → `006`); 6000XP manual p.47 setting 24: fan speed 20-100 %, default 70 % (= emulated code default 70); Modbus PDF agrees; served from byte `0x200063ce` + byte `0x200063cd`; `tools/seg6k.py`; writes (`tools/write6k.py`): this field accepts 20-100 %, the manual's range (the byte 40-201 with the slope bit free)) | HMI trace | — | — | — |
| HR 179 b0 | ACCTDirection | AC CT direction reversed | enum | — | — | no | medium (HMI `CT Direction Reversed:` rendered both ways, shown only with `Grid CT Connection` on + Modbus PDF 0 normal / 1 reversed; 12000XP manual silent) | yes | very high (LCD p19 `CT direction reversed` checkbox + 18kPV manual p.50 figure and text + Modbus PDF 0 normal / 1 reversed) | no | low (Modbus PDF only: served from u32 `0x200063cf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 179 b1 | PVCTDirection | PV CT direction | enum | — | — | no | low | no | low (stored in `0x200089b6`; reaches only the raw VP `5154`, which no LCD field shows) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063cf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 179 b2 | AFCIAlarmClr | PV arc fault clear (write 1 to clear) | enum | — | — | yes | very high (HMI `PV Arc Fault Clear: Clear` action sets the bit, driven + 12000XP manual p.54, p.67 + Modbus PDF 1 = clear) | yes | very high (LCD p19 `PV Arc fault clear` checkbox + 18kPV manual p.50 figure + Modbus PDF) | no | high (Monitor Center Overview p.20, p.29 "PV Arc Fault Clear"; was medium: 6000XP manual p.55 warning 02 `AFCI High`: the arc fault is cleared on the LCD (this bit is the remote clear per the Modbus PDF); Lux SNA-US 6000 manual p.36 setting 29 names the LCD item: `AFCI Protection` › `Clear AFCI Fault` (Enable), which the EG4 manual omits; served from u32 `0x200063cf` low half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 179 b3 | BatWakeupEn | battery wake-up enable | enum | — | — | no | low | no | low (stored in `0x200089b6`; reaches only the raw VP `5154`, which no LCD field shows) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was medium (6000XP manual p.45 setting 17 `Battery Wakeup` enable/disable; served from u32 `0x200063cf` low half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 179 b4 | VoltWattEn | volt-watt enable | enum | — | — | no | low | no | low (stored in `0x200089b6`; reaches only the raw VP `5154`, which no LCD field shows) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063cf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 179 b5 | TriptimeUnit | trip-time unit | enum | — | — | no | low | no | low (stored in `0x200089b6`; reaches only the raw VP `5154`, which no LCD field shows) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063cf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 179 b6 | ActPowerCMDEn | active-power command enable | enum | — | — | no | low | no | low (stored in `0x200089b6`; reaches only the raw VP `5154`, which no LCD field shows) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063cf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 179 b7 | GridPeakShavingEn | Grid peak-shaving enable (18kPV) | bool | — | — | no | low (not in the 12000XP trace) | yes | high (LCD `Grid peak-shaving` checkbox + 18kPV manual p.49 figure and text, p.55; Modbus PDF has no row; also gates writes to HR 206/232) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063cf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | HMI trace | — | — | — |
| HR 179 b8 | GenBoostEn | Generator boost enable | bool | — | — | yes | high (HMI render + 12000XP manual p.69; Modbus PDF has no row) | no | low (stored in `0x200089b6`; reaches only the raw VP `5154`, which no LCD field shows) | no | high (Monitor Center Overview p.24, p.39 "Generator Boost Enable/Disable"; was medium: 6000XP manual p.49 setting 30 `GEN Boost` enable/disable, no default given; Lux SNA-US 6000 manual p.36 setting 30 `GEN BOOST` Enable/Disable, default disable (= emulated code default 0), and p.15 web `Generator Boost` Enable/Disable; served from u32 `0x200063cf` low half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 179 b9 | ACChgOperatingMode | AC-charge control by (0 SOC, 1 battery voltage) (18kPV) | enum | — | — | no | low (not in the 12000XP trace) | yes | high (LCD AC-charge page `Operating Mode`: `Use SOC %` when 0, `Use Bat V` when 1 + 18kPV manual p.47 figure and text; Modbus PDF has no row) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063cf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | HMI trace | — | — | — |
| HR 179 b10 | DischgOperatingMode | Discharge control by (0 SOC, 1 battery voltage) (18kPV) | enum | — | — | no | low (not in the 12000XP trace) | yes | high (LCD discharge page `Operating Mode`: `Use SOC %` / `Use Bat V` + 18kPV manual p.48 figure and text; Modbus PDF has no row) | no | n/a (unused: no ARM reader extracts the bit, the LCD neither reads nor edits it; no byte of DSP blocks 0-15 moves (tools/dsppush6k.py, HR 21 b1 control); ccaa-xx12xx; was low (Modbus PDF only: served from u32 `0x200063cf` low half; 6000XP manual silent; writes (`tools/write6k.py`): this bit can be set and cleared)) | HMI trace | — | — | — |
| HR 179 b11 | ACCoupleEn | AC couple enable | bool | — | — | yes | high (HMI render + 12000XP manual p.59, p.70; Modbus PDF has no row) | yes | high (LCD p19 `AC couple` checkbox, also the home-page AC-couple icon + 18kPV manual p.50 figure, p.29, p.49 figure; Modbus PDF has no row) | no | high (Monitor Center Overview p.26, p.39 "AC Couple Enable/Disable"; was medium: 6000XP manual p.51 setting 32 `AC Couple` enable/disable, default disable (= emulated code default 0); also p.24; served from u32 `0x200063cf` low half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared, but not together with bit 13 (smart load): the word is refused) | HMI trace | — | — | — |
| HR 179 b12 | PVArcEn | PV arc (AFCI) enable | bool | — | — | yes | high (HMI render + 12000XP manual p.54, p.67; Modbus PDF has no row) | yes | high (LCD p19 `PV Arc` checkbox + 18kPV manual p.50 figure; Modbus PDF has no row) | no | high (Monitor Center Overview p.20, p.29 "PV Arc"; was medium: 6000XP manual p.48 setting 29 `AFCI Protection` enable/disable, default enable (emulated code default 0 = disabled differs); served from u32 `0x200063cf` low half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 179 b13 | SmartLoadEn | Smart load enable | bool | — | — | yes | high (HMI render + 12000XP manual p.58; Modbus PDF has no row) | yes | high (LCD p19 `Smart load` checkbox + 18kPV manual p.50 figure, p.49 figure; Modbus PDF has no row) | no | high (Monitor Center Overview p.26, p.40 "Smart Load Enable/Disable"; was medium: 6000XP manual p.49 setting 31 `Smart Load` enable/disable, default disable (= emulated code default 0); served from u32 `0x200063cf` low half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared, but not together with bit 11 (AC couple): the word is refused) | HMI trace | — | — | — |
| HR 179 b14 | RSDDisable | Rapid shutdown **disable** (0 = RSD enabled) | bool | — | — | yes | high (HMI render both ways + 12000XP manual p.54, p.67; Modbus PDF has no row) | yes | high (LCD p19 `RSD disable` checkbox + 18kPV manual p.50 figure; Modbus PDF has no row) | no | high (Monitor Center Overview p.20, p.29 "RSD" (the bit is the inverse: 1 = disabled); was medium: 6000XP manual p.48 setting 28 `RSD Function` enable/disable, default enable (= emulated code default 0, i.e. not disabled); served from u32 `0x200063cf` low half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 179 b15 | GridAlwaysOn | Smart-load port grid always on | bool | — | — | yes | high (HMI render + 12000XP manual p.58; Modbus PDF has no row) | yes | high (LCD smart-load page `On Grid always on` checkbox + 18kPV manual p.49 figure; Modbus PDF has no row) | no | high (Monitor Center Overview p.26, p.40 "On Grid Always On"; was medium: 6000XP manual p.49 setting 31 `Grid On` enable/disable, default disable (= emulated code default 0); served from u32 `0x200063cf` low half; LCD untraced; writes (`tools/write6k.py`): this bit can be set and cleared) | HMI trace | — | — | — |
| HR 180 | AFCIArcThreshold | AFCI arc threshold | — | 1 | 0 | no | medium (firmware + black-box + Modbus PDF: arc `>` HR 180 latches IR 144; default 150; no HMI field, 12000XP manual silent) | no | n/a (unused: ARM readers only the sanitizer (stores the constant 100), writer and serializer; no byte of DSP blocks 0-7 moves (tools/dsppush18k.py, HR 21 b1 control); FAAB-1Bxx; was medium (firmware + Modbus PDF: u16 `0x20008a1a`, default 100, any word; no LCD field, 18kPV manual silent)) | no | low (Modbus PDF only: served from u16 `0x2000642c` raw; 6000XP manual silent; writes (`tools/write6k.py`): any word) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

Bits 7-15 have no name in the Modbus PDF — the names above are ours, from the HMI labels.

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 176 MaxGridInputPower | Modbus PDF p.25 | `MaxGridInputPower` | maximum grid input power, W, no range |
|  | 12000XP HMI | `Max Grid In Power:` Settings › Common p2/2 row 4 | editable, 0.1 kW |
|  | 12000XP manual p.4 (spec table) | `MAX. AC INPUT POWER` | 24000 W spec value; doesn't name a setting |
|  | 6000XP LCD | setting 35 `P-grd` (area 5) | 0.1 kW |
|  | Monitor Center Overview p.21, p.28; 18kPV manual v2.4.2 p.48 | `Max. AC Input Power(kW)` | the inverter trims its charge power from the measured load so the AC input stays under this limit |
| HR 177 GenRatePower | Modbus PDF p.25 | `GenRatePower` | generator rated power, W |
|  | 12000XP HMI | `Max. Gen Input Power:` Settings › Charge p3/4 | editable, whole watts, 500 W steps |
|  | 12000XP manual p.57 (Fig 14.24) | `Max. Gen Input Power` | caps generator draw (to 90 % of its rating); 15000 W in the figure |
|  | 18kPV LCD | `Gen rated power(kW)` generator page (p50) | editable, 0.1 kW |
|  | 18kPV manual p.49; LCD Menu Map p.10, p.17 | `Gen Rated Power(kW)` | generator's rated output in kW; the text calls it the generator peak-shaving power |
|  | 6000XP LCD | setting 18 `GEN nnnn` | whole watts |
|  | 6000XP manual p.45 | setting 18 `Max Generator Input Power` | 0-7369 W, default 7369 |
|  | Monitor Center: 12000XP manual §16.3 p.69; 6000XP manual v1.1.7 p.20, p.23, v1.6.3 p.25, p.30 | `Max. Generator Input Power(W)` | caps the power taken from the generator (90 % of its capacity); 0-15,000 W (12000XP) or 0-7,370 W (6000XP) single, 0-65,534 W parallel |
|  | Monitor Center Overview p.24, p.38, p.39; 18kPV manual v2.4.2 p.45, p.51 | `Gen Rated Power(kW)` | battery charge power is limited from the measured load and the generator's power limit |
| HR 178 lo bit 0 Fan1Slope / hi bit 0 Fan2Slope | Modbus PDF p.25 | — (row number only) | no name |
|  | 12000XP HMI | `Fan1 Slope:` / `Fan2 Slope:` Settings › Other rows 2-3 | checkbox |
|  | 12000XP manual p.59 (Fig 14.27) | `Fan1 – Fan5 Slope` | turns a custom fan-speed slope on or off per fan |
|  | 6000XP manual p.47 | setting 24 `Fan Speed Setting` › `Fan1/2 Slope` | enable/disable, default disable |
|  | Lux SNA-US 6000 manual p.34 | `Fan1 Speed New Slope` | fan slope option, default disable |
|  | Monitor Center: 12000XP manual §16.5 p.71 | `Fan speed slope 1 – 5` | choose the default or a new slope |
| HR 178 lo bits 1-7 Fan1MaxSpeed / hi bits 1-7 Fan2MaxSpeed | Modbus PDF p.25 | — (row number only) | no name |
|  | 12000XP HMI | `Fan1 Max Speed:` / `Fan2 Max Speed:` Settings › Other rows 2-3 | editable %, 5 % steps |
|  | 12000XP manual p.59 (Fig 14.27) | `Fan1 – Fan5 Max Speed` | each fan's top speed; 70 % default, 0-100 % |
|  | 6000XP LCD | setting 24 `FAN1 nnn` / `FAN2 nnn` views | % |
|  | 6000XP manual p.47 | setting 24 `Fan Speed Setting` | fan speed 20-100 %, default 70 % |
|  | Lux SNA-US 6000 manual p.34 | `Fan1 Speed Percent` / `Fan2 Speed Percent` | fan speed setting |
|  | Monitor Center: 12000XP manual §16.5 p.71; 6000XP manual v1.1.7 p.24, v1.6.3 p.32 | `Fan 1 – 5 Max Speed` (12000XP); `Fan 1 Max Speed(%)` / `Fan 2 Max Speed(%)` (6000XP) | sets the cooling fan's maximum speed; 10-100 % (12000XP), 50-100 % (6000XP) |
| HR 179 b0 ACCTDirection | Modbus PDF p.25 | `uFunctionEn2.ACCTDirection` | 0 normal, 1 reversed |
|  | 12000XP HMI | `CT Direction Reversed:` Application p3 (only with `Grid CT Connection` on) | checkbox |
|  | 18kPV LCD | `CT direction reversed` settings page p19 | checkbox |
|  | 18kPV manual p.50 | `CT direction reversed` | tick it when both CTs are fitted the wrong way round |
| HR 179 b1 PVCTDirection | Modbus PDF p.25 | `uFunctionEn2.PVCTDirection` | 0 normal, 1 reversed |
|  | others | — | silent (no screen on any model; no manual or Monitor Center entry) |
| HR 179 b2 AFCIAlarmClr | Modbus PDF p.25 | `uFunctionEn2.AFCIAlarmClr` | 0 nothing, 1 clear |
|  | 12000XP HMI | `PV Arc Fault Clear: Clear` Application p1 | action button |
|  | 12000XP manual p.54 (Fig 14.19) | `PV Arc Fault Clear: Clear` | clears a PV arc fault |
|  | 18kPV LCD | `PV Arc fault clear` p19 | checkbox |
|  | 18kPV manual p.50; LCD Menu Map p.12, p.19 | `PV Arc Fault Clear` | clears the PV arc-fault records |
|  | 6000XP manual p.55 | warning 02 `AFCI High` | arc fault is cleared on the LCD |
|  | Lux SNA-US 6000 manual p.36 | setting 29 `AFCI Protection` › `Clear AFCI Fault` | LCD clear item |
|  | Monitor Center Overview p.20, p.29; 12000XP manual §16.2 p.67; 18kPV manual v2.4.2 p.48; 6000XP manual v1.1.7 p.21, v1.6.3 p.28 | `PV Arc Fault Clear` | clears the stored PV arc-fault records |
| HR 179 b3 BatWakeupEn | Modbus PDF p.25 | `uFunctionEn2.BatWakeupEn` | 0 disable, 1 enable |
|  | 6000XP manual p.45 | setting 17 `Battery Wakeup` | enable/disable |
|  | Lux SNA-US 6000 manual p.32 | `Battery Wakeup` | LCD item |
| HR 179 b4 VoltWattEn | Modbus PDF p.25 | `uFunctionEn2.VoltWattEn` | 0 disable, 1 enable |
|  | others | — | silent |
| HR 179 b5 TriptimeUnit | Modbus PDF p.25 | `uFunctionEn2.TriptimeUnit` | 0 disable, 1 enable |
|  | others | — | silent |
| HR 179 b6 ActPowerCMDEn | Modbus PDF p.25 | `uFunctionEn2.ActPowerCMDEn` | 0 disable, 1 enable |
|  | others | — | silent |
| HR 179 b7 GridPeakShavingEn | 18kPV LCD | `Grid peak-shaving` smart-load page (p52) | checkbox |
|  | 18kPV manual p.49, p.55; LCD Menu Map p.11, p.18 | `Grid Peak-Shaving` | turns grid peak-shaving on |
|  | Monitor Center Overview p.25, p.32; 18kPV manual v2.4.2 p.53 | `Grid Peak-Shaving` | limits grid draw during set periods to avoid demand charges |
| HR 179 b8 GenBoostEn | 12000XP HMI | `Generator Boost Enable:` Charge p3 | checkbox |
|  | 6000XP manual p.49 | setting 30 `GEN Boost` | enable/disable |
|  | Lux SNA-US 6000 manual p.15, p.36 | `Generator Boost`; setting 30 `GEN BOOST` | enable/disable, default disable |
|  | Monitor Center Overview p.24, p.38, p.39; 12000XP manual §16.3 p.69; 18kPV manual v2.4.2 p.45, p.51; 6000XP manual v1.6.3 p.25, p.30 | `Generator Boost Enable/Disable` / `Generator Boost` | lets PV and battery add power when the generator alone can't carry the loads |
| HR 179 b9 ACChgOperatingMode | 18kPV LCD | `Operating Mode` `Use SOC %` / `Use Bat V`, AC-charge page (p21, p29) | two-icon choice |
|  | 18kPV manual p.47; LCD Menu Map p.10, p.17 | `Operating Mode`; `Operating Mode (SOC/V)` | choose SOC or battery voltage as the AC-charge threshold |
| HR 179 b10 DischgOperatingMode | 18kPV LCD | `Operating Mode` `Use SOC %` / `Use Bat V`, discharge page (p22) | two-icon choice |
|  | 18kPV manual p.48; LCD Menu Map p.11, p.18 | `Operating Mode`; `Operating Mode (SOC/V)` | choose SOC or battery voltage to control discharge |
| HR 179 b11 ACCoupleEn | 12000XP HMI | `AC Couple Enable:` DisCharge p3 | checkbox |
|  | 12000XP manual p.59 (p.43 text) | `AC Couple Enable: Disable \| Enable` | turn on when an existing grid-tie inverter feeds the smart-load port |
|  | 18kPV LCD | `AC couple` p19; home-page AC-couple icon | checkbox |
|  | 18kPV manual p.29, p.49, p.50; LCD Menu Map p.19 | `AC Couple` | enables AC coupling |
|  | 6000XP manual p.24, p.51 | setting 32 `AC Couple` | enable/disable, default disable |
|  | Monitor Center Overview p.26, p.39; 12000XP manual §16.4 p.70; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.31 | `AC Couple Enable/Disable` / `AC Couple` | must be on when an existing grid-tie system is wired to the GEN terminal |
| HR 179 b12 PVArcEn | 12000XP HMI | `PV Arc:` Application p1 | checkbox |
|  | 12000XP manual p.54 (Fig 14.19) | `PV Arc: Disable \| Enable` | AFCI on/off |
|  | 18kPV LCD | `PV Arc` p19 | checkbox |
|  | 18kPV manual p.50; LCD Menu Map p.12, p.19 | `PV Arc` | PV arc-fault detection |
|  | 6000XP manual p.48 | setting 29 `AFCI Protection` | enable/disable, default enable |
|  | Monitor Center Overview p.20, p.29; 12000XP manual §16.2 p.67; 18kPV manual v2.4.2 p.48; 6000XP manual v1.1.7 p.21, v1.6.3 p.28 | `PV Arc` | detects arc faults on the PV inputs to protect the inverter |
| HR 179 b13 SmartLoadEn | 12000XP HMI | `Smart Load Enable:` DisCharge p2 | checkbox |
|  | 12000XP manual p.58 (p.43 text) | `Smart Load Enable: Disable \| Enable` | smart-load port on/off |
|  | 18kPV LCD | `Smart load` p19 | checkbox |
|  | 18kPV manual p.49, p.50; LCD Menu Map p.19 | `Smart Load` | GEN terminal reused as a smart-load output |
|  | 6000XP manual p.49 | setting 31 `Smart Load` | enable/disable, default disable |
|  | Monitor Center Overview p.26, p.40; 12000XP manual §16.4 p.71; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.26, p.31 | `Smart Load Enable/Disable` / `Smart Load` | GEN terminal becomes a smart-load output driven by the smart-load settings |
| HR 179 b14 RSDDisable | 12000XP HMI | `RSD Enable:` Application p1 (checkbox shows the inverse of the bit) | checkbox |
|  | 12000XP manual p.54 (Fig 14.19) | `RSD Enable: Enable \| Disable` | rapid shutdown on/off |
|  | 18kPV LCD | `RSD disable` p19 | checkbox |
|  | 18kPV manual p.50; LCD Menu Map p.12, p.19 | `RSD Disable` / `RSD Disabler` | turns rapid shutdown off |
|  | 6000XP manual p.48 | setting 28 `RSD Function` | enable/disable, default enable |
|  | Monitor Center Overview p.20, p.29; 12000XP manual §16.2 p.67; 18kPV manual v2.4.2 p.48; 6000XP manual v1.1.7 p.21, v1.6.3 p.28 | `RSD` | rapid-shutdown detection on the PV inputs |
| HR 179 b15 GridAlwaysOn | 12000XP HMI | `Grid Always On:` DisCharge p2 | checkbox |
|  | 12000XP manual p.58 | `Grid Always On: Disable \| Enable` | smart-load port option |
|  | 18kPV LCD | `On Grid always on` smart-load page (p52) | checkbox |
|  | 18kPV manual p.49; LCD Menu Map p.11, p.18 | `On Grid Always On` / `On-Grid Always On` | smart load stays on whenever the grid is up |
|  | 6000XP manual p.49 | setting 31 `Grid On` | enable/disable, default disable |
|  | Monitor Center Overview p.26, p.40; 12000XP manual §16.4 p.71; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.26, p.31 | `On Grid Always On` / `Grid Always On` | smart load is powered whenever grid power is present |
| HR 180 AFCIArcThreshold | Modbus PDF p.25 | `AFCIArcThreshold` | arc threshold, no unit or range |
|  | others | — | silent (no screen on any model; no manual or Monitor Center entry) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 176 MaxGridInputPower | Cap on power drawn from the grid (AC input), in **0.1 kW** (not the Modbus PDF's W) on the 12000XP and 6000XP. Writes are bounded by a runtime limit: 12000XP 24.0 kW standalone (999.0 kW once parallel, HR 112 ≠ 0), 6000XP 8.0 kW. The 18kPV accepts any word, scale not traced. How the firmware enforces the cap (e.g. by trimming charge power) is not traced. | adds: the 0.1 kW scale and the per-model write limits; its charge-trimming behaviour is not traced |
| HR 177 GenRatePower | Generator input-power cap. **Unit differs by model:** whole watts on the 12000XP (default 15000, max 15000 single / 65534 parallel) and 6000XP (0-7370 W); **0.1 kW** on the 18kPV (default 12.0 kW). On the 12000XP it is pushed to the DSP. The "90 % of the generator" behaviour the manuals describe is not traced. | corrects: the Overview's kW holds only for the 18kPV; the 12000XP and 6000XP serve watts. Adds: per-model range |
| HR 178 lo bit 0 Fan1Slope | Fan 1 custom-cap enable: when set, the fan task caps fan 1 at `Fan1MaxSpeed`; when clear, the cap is 100 %. 12000XP and 6000XP; the 18kPV doesn't serve HR 178. | adds: what the bit does in the fan task (the 12000XP chapter's "default or new slope" doesn't say) |
| HR 178 lo bits 1-7 Fan1MaxSpeed | Fan 1 maximum speed, integer % (`byte >> 1`). 12000XP: 10-100 % on HMI and Modbus (HMI in 5 % steps); a boot below 11 % resets to 70 %. 6000XP writes accept 20-100 %, default 70 %. Not served on the 18kPV. | corrects: the 6000XP chapters' 50-100 % is narrower than the 6000XP's 20-100 % writes. Adds: the bit packing and the boot reset |
| HR 178 hi bit 0 Fan2Slope | Fan 2 custom-cap enable, same as fan 1 (high byte). | adds: as Fan1Slope |
| HR 178 hi bits 1-7 Fan2MaxSpeed | Fan 2 maximum speed, integer %, same rules as fan 1 (high byte). | corrects: as Fan1MaxSpeed |
| HR 179 b0 ACCTDirection | Grid (AC) CT direction: 1 = reversed, for CTs fitted backwards. 12000XP: shown only while Grid CT Connection (HR 226 b2) is on. | — (silent) |
| HR 179 b1 PVCTDirection | PV CT direction (Modbus PDF: 0 normal, 1 reversed). Stored on every model but on no screen; its effect is not traced. | — (silent) |
| HR 179 b2 AFCIAlarmClr | PV arc-fault clear, write 1 to clear: the 12000XP firmware clears the latched arc fault (IR 144) and resets the bit, so it reads back 0. | adds: write-1, self-clearing |
| HR 179 b3 BatWakeupEn | Battery wake-up enable (Modbus PDF meaning; 6000XP LCD setting 17). The 12000XP `Battery Wake up` entry doesn't touch this bit; the effect is not traced. | — (silent) |
| HR 179 b4 VoltWattEn | Volt-watt enable per the Modbus PDF only; stored, on no screen, effect not traced. | — (silent) |
| HR 179 b5 TriptimeUnit | Trip-time unit flag per the Modbus PDF only (its 0/1 text reads disable/enable); stored, on no screen. On the 18kPV ARM the bit is never tested: only the factory-default loader touches it (clears it), and trip times run in 0.01 s whatever it holds ([trace](HR025_062-grid-protection.md#18kpv-trip-time-unit-firmware-trace-2026-12)). A DSP-side effect is not ruled out. | — (silent) |
| HR 179 b6 ActPowerCMDEn | Active-power command enable per the Modbus PDF only; stored, on no screen, effect not traced. | — (silent) |
| HR 179 b7 GridPeakShavingEn | 18kPV: grid peak-shaving enable (also gates writes to HR 206/232). The 12000XP and 6000XP store the bit but no screen shows it. | narrows: the Overview's peak-shaving feature also spans power, SOC/volt and time settings in other registers |
| HR 179 b8 GenBoostEn | Generator boost enable: lets PV and battery supplement the generator. 12000XP and 6000XP (bit 8); the 18kPV stores it but no LCD field shows it. The boost behaviour itself is not traced. | agrees (behaviour not traced) |
| HR 179 b9 ACChgOperatingMode | 18kPV: AC-charge threshold type, 0 = SOC, 1 = battery voltage. The 12000XP and 6000XP store the bit but no screen shows it. | — (silent) |
| HR 179 b10 DischgOperatingMode | 18kPV: discharge control type, 0 = SOC, 1 = battery voltage. The 12000XP and 6000XP store the bit but no screen shows it (the 12000XP uses HR 120 bits 4-5). | — (silent) |
| HR 179 b11 ACCoupleEn | AC-couple enable for a grid-tie inverter on the GEN/smart-load port; on the 12000XP it turns on the AC-couple controller (IR 77 b2, IR 153). Can't be set together with b13 (write refused, exception 3). | adds: the b11/b13 exclusion and the runtime link |
| HR 179 b12 PVArcEn | PV arc-fault (AFCI) detection enable. On the 12000XP a Modbus write can't set it (HMI only). 6000XP manual default is enable, but the emulated code default is 0. | adds: the 12000XP write restriction |
| HR 179 b13 SmartLoadEn | Smart-load enable: GEN port used as a smart-load output; on the 12000XP it turns on the smart-load controller (IR 77 b4, IR 232). Exclusive with b11. | adds: the b11/b13 exclusion and the runtime link |
| HR 179 b14 RSDDisable | Rapid shutdown **disable**: 1 = RSD off, 0 = RSD on (default). A switch labelled "RSD Enable" must invert it. | adds: the inverted polarity |
| HR 179 b15 GridAlwaysOn | Smart-load port stays powered whenever the grid is present (12000XP dynamic test: engages the port on-grid). | agrees |
| HR 180 AFCIArcThreshold | AFCI arc threshold, raw in the AFCI board's arc units (same as IR 145-148): an arc reading above it latches IR 144. Default 150 (12000XP, 6000XP), 100 (18kPV); any word accepted; 12000XP boot resets a value < 1 (signed) to 150. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| MaxGridInputPower (HR 176) | name | `MaxGridInputPower` (Modbus PDF p.25) | `Max Grid In Power:` Settings › Common p2/2, row 4 | not described: the Common Tab 2 figure (p.53, Fig 14.18) shows only Set Time and Buzzer Enable, an older layout | medium (HMI only) |
|  | unit / scale | **W** (no range) | **0.1 kW**, 1 dp (`12.3kW` from raw 123; boot 240 → `24.0kW`); editor max = runtime limit `0x2000d0f0` (240 after the HMI-harness boot) | — (spec table p.4: max. AC input power 24000 W, which matches the 24.0 kW boot value and editor max, but does not name the setting) | medium (unit + decimals render-proven, so the Modbus PDF's W is noted, not rated conflict; manual silent) |
| GenRatePower (HR 177) | name | `GenRatePower` (Modbus PDF p.25) | `Max. Gen Input Power:` Settings › Charge p3/4 | "Max. Gen Input Power" (p.57, Fig 14.24); "Max. Generator Input Power(W)" (p.69, §16.3) | very high |
|  | unit / scale | W | 1 W, integer (`2500W` from raw 2500) | W | very high |
|  | range / default | — | step 500 W, 0 … runtime max (`0x2000d0f2`, 15000 after the HMI-harness boot) | 0-15,000 W single, 0-65,534 W parallel; default 15000 W | very high (boot 15000 = manual default) |
| HR 178 (fan 1/2) | name | row present, blank (Modbus PDF p.25) | `Fan1 Slope:` / `Fan1 Max Speed:` (row 2), `Fan2 …` (row 3), Settings › Other (one page, no page counter) | Fig 14.27 "Other Tab" (printed p.59) shows exactly these rows: `Fan1`, `Fan2`, `Fan4`, `Fan5` Slope + Max Speed (no Fan3); text "Fan1 – Fan5 Slope / Max Speed" (p.59); §16.5 Fig 16.5 portal `Fan 1/2 Max Speed(%)` + `Fan speed slope 1/2` (p.71) | high (HMI + 12000XP manual; Modbus PDF row blank, so very high is not reachable) |
|  | encoding / unit | — | byte: bit 0 slope checkbox, bits 1-7 speed %, integer `NN%` (seeded `0x17` → `Fan1 Slope ✓`, `11%`; `0x2c` → `Fan2 Slope ☐`, `22%`; earlier `(55<<1)|1` → ✓ 55 %) | Max Speed in %; slope = "enable or disable a custom fan speed slope" (p.59), "Default / New Slope" buttons (p.71) | high |
|  | range / default | — | HMI editor 10-100 %, step 5 (driven); Modbus write 10-100 % per byte, slope free (probed); factory-default init `sub_0801319a` = `0x8D` (70 %, slope set) | Max Speed range "0 – 100%" (p.59) vs "10 – 100%" (p.71; portal field hint `[10, 100]`); default 70 % (p.59). p.59 also gives "Range is 10 – 100%" under Slope, which is a checkbox | high for 10-100 / 70 % (firmware = p.71); p.59's 0 % lower bound is not what the firmware accepts |
| uFunctionEn2 (HR 179) | bits 0-6 | names + 0/1 meanings (Modbus PDF p.25) | b0 `CT Direction Reversed:` checkbox, Application p3, only while Grid CT Connection is on (rendered: bit 1 → checked, 0 → unchecked); b2 `PV Arc Fault Clear: Clear` action (driven: sets bit 2); b1, b3-b6 no field | b0 not mentioned; b2 "PV Arc Fault Clear: Clear", clears a PV arc fault (p.54, Fig 14.19; p.67 §16.2) | b2 very high; b0 medium; b1, b3-b6 low (summary) |
|  | bit 8 | — | `Generator Boost Enable:` seeded set → ✓ (Charge p3) | "Generator Boost" enable (p.69) | high (Modbus PDF has no row) |
|  | bits 11-15 | — | AC Couple / PV Arc / Smart Load / RSD / Grid Always On drawers | AC Couple Enable (p.59), Smart Load Enable, Grid Always On (p.58), PV Arc / RSD on Application tab (p.54) | high (all five rendered; Modbus PDF has no row) |
| AFCIArcThreshold (HR 180) | name / behaviour | `AFCIArcThreshold`, no unit (Modbus PDF p.25) | none: no Settings page reads `0x2000c8dc` (RAM-read watch over a full Settings crawl) | not described (the PV Arc settings on p.54, Fig 14.19 have no threshold) | medium: `sub_0803d90c` latches IR 144 bit *n* when `(s16)` arc CH *n+1* `>` `(s16)` HR 180. Black-box: 151 latches, 150 does not ([IR140_152-AFCI](IR140_152-AFCI.md)) |
|  | unit / scale | none | — | — | low: raw, scale 1, in the AFCI board's arc units (the same words as IR 145-148) |
|  | default / range | — | — | — | medium (firmware): default **150** (init `0x08013358`). A write accepts **0-65535** with no check (write case `0x08021696`); black-box, 0, 1, 149-151, 32767, 32768 and 65535 all read back. At boot the sanitizer `0x08013e9a` resets a value `< 1` as s16 (0 or ≥ 32768) to 150. Until then the compare is signed, so 0 latches any arc ≥ 1 and a value ≥ 32768 latches every channel, even at arc 0 ([docs/31 Q20](../../31-factory-quirks.md)) |

### Trace evidence

- **Modbus end (bit-walks, `sub_0801d48c`):** HR 176 ← `0x2000cdd8` bits 16-31; HR 177 ← `0x2000c905` 1:1; HR 178 ← `0x2000c883` (bits 0-7) | `0x2000c884` (bits 8-15); HR 179 ← `0x2000c87f` bits 0-15; HR 180 ← `0x2000c8dc` 1:1.
- **HMI end (Settings field table `0x200008d0`, drawer at entry `+0xc`):** 16 `Max Grid In Power:` → `sub_08008600` (`0x2000cdd8 >> 16`, fmt 0x0b); 100 `Max. Gen Input Power:` → `sub_08008f44` (`0x2000c905`, fmt 9); 19/20 `Fan1 Max Speed/Slope` → `sub_080082a8`/`sub_080082f4` (`0x2000c883`); 21/22 Fan2 → `sub_0800833a`/`sub_0800853c` (`0x2000c884`); FunctionEn2 bits as in the bit table.
- **Settings › Other page (`sub_0800d5dc`):** straight-line, no branches — draws field ids 0x11 (CT Power Offset), 0x14/0x13 (Fan1 Slope/Max), 0x16/0x15 (Fan2), 0x1a/0x19 (Fan4), 0x1c/0x1b (Fan5) through `sub_08010760`. Fan3 (ids 0x17/0x18) is passed by **no** `sub_08010760` call site in the image (all 95 checked), and after the Other page renders its field-table entries are the only fan entries with no screen box written (`+0x14..0x17` stay 0). So Fan3 is left off by a fixed layout, not hidden by a model, variant or fan-count flag.
- **Fan task (`sub_080172d0`):** reads settings `+0x27/+0x28/+0x21/+0x22` (Fan1/2/4/5) only; see Field layout. A scan of every function for byte/half/word loads of settings `+0x21/22/27/28/29` (`0x2000c85c` base) finds only this task, the HR getter `sub_0801d48c`, the default init `sub_0801319a`, the boot sanitizer `sub_08013808` and the HMI drawers/editors.
- **Render checks** (seeded after boot, `tools/hmi_trace.py` Tracer):
  - `0x2000cdd8 = 123<<16` → `Max Grid In Power: 12.3kW`.
  - `0x2000c905 = 2500` (with `0x2000d0f2 = 20000`) → `Max. Gen Input Power: 2500W`.
  - `0x2000c883 = 0x6f`, `0x2000c884 = 0x58` → Fan1 ✓ 55 %, Fan2 ☐ 44 %.
  - All five fans at once (`0x2000c883/84/85/7d/7e = 0x17/0x2c/0x43/0x58/0x6f`, `crawl --menu settings`) → Other: `Fan1 ✓ 11%`, `Fan2 ☐ 22%`, `Fan4 ☐ 44%`, `Fan5 ✓ 55%`; Fan3's `✓ 33%` is on no screen. The item cursor visits the eight fan fields in turn and skips Fan3.
  - Editor (Other, cursor on `Fan1 Max Speed`, Enter, Up/Down, Enter): `0x17` −2 steps → `0x15` (10 %, clamped, slope kept); `0xc6` +2 → `0xc8` (100 %, clamped); `0x16` +2 → `0x2a` (21 %).
  - `0x2000c880 = 0xA9` (HR 179 bits 8, 11, 13, 15) → `Generator Boost Enable: ✓`.
  - `0x2000c880 = 0x10` (bit 12 only) → Application p1 `PV Arc: ✓`, `RSD Enable: ✓`; `0x2000c880 = 0x40` (bit 14 only) → `PV Arc: ☐`, `RSD Enable: ☐` — bit 14 is an inverted (disable) flag.
  - Volt-mode DisCharge run with `0x2000c880 = 0xA0` (bits 13, 15) → `Smart Load Enable: ✓`, `Grid Always On: ✓`, `AC Couple Enable: ☐`.
  - DisCharge p3 (navigated first, then `0x2000c880` set and the page redrawn): `0x08` (bit 11) → `AC Couple Enable: ✓`; `0x00` → `☐`. That matches 12000XP manual p.59 Fig 14.28 (Disable | Enable). Seeding `c880` before navigating landed on the Other tab, a key-path quirk of the harness.
  - **Write validator:** HR 179 with bits 11 and 13 both set is refused with exception 3 (`sub_0801f596` @`0x08021658`, `(v & 0x2800) == 0x2800`), and the register keeps its value. This is the firmware side of 12000XP manual p.43's warning that Smart Load and an AC-coupled input can't share the port. Each bit alone is accepted.
  - **Runtime (dynamic):** bit 11 enables the AC-couple controller (IR 77 b2, IR 153), and bit 13 the Smart Load controller (IR 77 b4, IR 232). Bit 15 (Grid Always On) engages the Smart Load port on-grid (`0x04/0x10/0x11/0x19`). See [the controller test](IR153_235-beyond-spec.md#smart-load-port-controllers-vs-the-manual-dynamic-test).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 176 181 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 176 | u16 `0x20008a12` | — | — |
| HR 177 | u16 `0x20008a0e` | `5131` (= reg) | generator page (p50) `Gen rated power(kW)`, u16 4.1 |
| HR 178 | constant 0 | — | — (not served; writes refused) |
| HR 179 | u16 `0x200089b6` (default `0x0040`) | `5154` (raw word, not displayed) plus the bits below | see below |
| HR 180 | u16 `0x20008a1a` | — | — |

**HR 177's unit:** the 18kPV LCD shows it as 0.1 kW, default 12.0 kW. The 12000XP serves watts (default 15000). It's the same model difference as HR 66/74/82 and HR 103 ([Q17](../../31-factory-quirks.md)). The unit and decimals are proven end to end: the register equals VP `5131` (same-RAM seed), and the LCD field formats that VP with one decimal next to the `Gen rated power(kW)` label. The 18kPV manual's generator-page figure shows the same label, and its text (p.49) calls it the generator peak-shaving power. So the 18kPV rating is very high, and the Modbus PDF's W is noted here rather than rated conflict. Downstream 18kPV maps should use 0.1 kW.

**HR 179 bits** (each bit flipped and every VP diffed):

| bit | VP | LCD |
|---|---|---|
| 0 ACCTDirection | `5110` bit 7 | settings page p19 `CT direction reversed` (18kPV manual p.50 figure, Advanced page; text: tick it when both CTs are installed backwards) |
| 2 AFCIAlarmClr | `5110` bit 4 | p19 `PV Arc fault clear` (18kPV manual p.50 figure) |
| 7 (no Modbus PDF row) | `510F` bit 1 | smart-load page (p52) `Grid peak-shaving` (18kPV manual p.49 figure + text) |
| 9 (no Modbus PDF row) | `510E` bit 0 | AC-charge page (p21, p29) `Operating Mode`: `Use SOC %` / `Use Bat V` (two icons on one bit; 18kPV manual p.47 figure + text) |
| 10 (no Modbus PDF row) | `510F` bit 0 | discharge page (p22) `Operating Mode`: `Use SOC %` / `Use Bat V` (18kPV manual p.48 figure + text) |
| 11 ACCoupleEn | `5110` bit 8; `505A` | p19 `AC couple` (18kPV manual p.50 figure; p.29 text); home page (p8) AC-couple icon |
| 12 PVArcEn | `5110` bit 3 | p19 `PV Arc` (18kPV manual p.50 figure) |
| 13 SmartLoadEn | `5110` bit 10 | p19 `Smart load` (18kPV manual p.50 figure) |
| 14 RSDDisable | `5110` bit 9 | p19 `RSD disable` (18kPV manual p.50 figure) |
| 15 GridAlwaysOn | `510F` bit 2 | p52 `On Grid always on` (18kPV manual p.49 figure) |

- Bits 1, 3-6 and 8 reach only the raw word VP `5154`, which no LCD field displays.
- Bits 7, 9 and 10 have no Modbus PDF row. On the 18kPV they are peak-shaving enable and the SOC-or-voltage choice for AC charge and for discharge: the left icon `Use SOC %` is ticked at 0, the right `Use Bat V` at 1. They now have summary rows under our own names.
- **Ratings:** bits 0 and 2 have the LCD trace, the 18kPV manual's Advanced-page figure with the same label (bit 0 also its text), and a Modbus PDF row with the same meaning: **very high**. Bits 7 and 9-15 have the LCD trace and the 18kPV manual but no Modbus PDF row: **high**. The page our LCD trace calls p19 carries the checkboxes the manual shows on its Advanced tab; earlier versions of this file called it "Basic".
- **HR 176, HR 180:** no LCD VP reads `0x20008a12` or `0x20008a1a` (every shadow filler, `trace18k.py`), and the 18kPV manual has no grid-input-power cap or arc-threshold setting (searched: max grid, grid input, import, arc, AFCI, threshold). They stay medium on firmware + Modbus PDF.
- **HR 178 and the fan bytes aren't served.** They read 0 and writes are refused, so the 18kPV has no dongle fan settings.

### Never used on the 6000XP (2026-12)

HR 179 bits 1, 3, 4, 5, 6, 7, 9 and 10 now rate **n/a (unused)** on the 6000XP. The word `0x200063cf` is read for bits 0, 2, 8, 11-15, 18 and 20-22 (and the DSP filler reads the high half), never for these eight, and none moves a DSP byte. Bit 3's old medium came from the 6000XP manual's setting 17 `Battery Wakeup`, but the LCD neither reads nor edits bit 3. **`TriptimeUnit` (bit 5)** is unused on the 6000XP; on the 18kPV it is still unproven (no harness). HR 180 has a real consumer, the AFCI check `sub_080255f8`, and keeps its rating. Rule: [never used](provenance.md#never-used-fields-owner-decision-2026-12). Method and evidence: [provenance.md, 6000XP pass](provenance.md#never-used-fields-owner-decision-2026-12).

### Terminology / discrepancies

- **HR 176 unit (not a conflict):** the Modbus PDF says "W"; the 07 HMI renders the raw value as 0.1 kW (seed 123 → `12.3kW`; boot 240 = 24.0 kW). The render proves the unit and decimals, so this is noted, not rated conflict. Downstream maps should use 0.1 kW for the 12000XP. It stays medium only because the 12000XP manual doesn't describe the setting (its Common Tab 2 figure predates the row); the manual's spec table gives max. AC input power 24000 W (p.4), consistent with the 24.0 kW default.
- **HR 177 boot display:** the earlier unseeded crawl showed `Max. Gen Input Power: 0W` while the getter-sim boot reads 15000 — the HMI clamps to the runtime maximum `0x2000d0f2`, which was 0 in that harness run. A later HMI-harness boot (this pass) reads `0x2000d0f2` = 15000, so the 0 W crawl looks stale. Not a register difference.
- **HR 177 unit across models:** 12000XP 1 W (HMI + 12000XP manual + Modbus PDF); 18kPV 0.1 kW (LCD + 18kPV manual). Same register, different scale per model.
- **HR 178 boot value (resolved):** the factory-default init `sub_0801319a` writes `0x8D` (70 %, slope set) to all five fan bytes, which is what the short getter-sim boot serves (`0x8D8D`). Later in boot, the settings load (`0x8016788`) puts 0 in them in the emulator, and the sanitizer `sub_08013808` resets any speed outside 11-100 to `(byte & 1) | 0x8C`, giving 70 % with slope **clear** — the full HMI boot and the Modbus write harness both see `0x8C`. On a unit the result depends on its stored settings. The 12000XP manual's Fig 14.27 shows the slope boxes clear (speeds 70/70/75/80 %).
- **12000XP manual ranges disagree with each other:** p.59 gives Max Speed 0-100 % (and a 10-100 % range under the Slope checkbox); p.71 gives 10-100 %. The firmware accepts 10-100 on both the HMI and Modbus paths, so p.71 is right.
- **RSD polarity:** HR 179 bit 14 is set when RSD is *off* (unseeded boot: bit clear, box checked). A downstream switch labelled "RSD Enable" must invert it.
- The Modbus PDF lists FunctionEn2 bits 0-6 only; the 12000XP uses bits 8-15 for its own HMI features, the 18kPV bits 7 and 9-15. Modbus PDF `AFCIAlarmClr` = 12000XP HMI `PV Arc Fault Clear` = 18kPV LCD `PV Arc fault clear`.
- **HR 179 bit 2 is write-1-to-clear:** on the 12000XP, Enter on `PV Arc Fault Clear: Clear` (Application p1; cursor Enter, Enter, Down, Down, Enter, Down, Enter from the tab) sets settings `+0x23` bit 2 (`0x080089a6`) and a flag byte bit 0; the AFCI task clears bit 2 again (`0x0801ad9a`-`0x0801adb0`). The screen shows `Clear` whatever the bit (rendered with bit 2 = 0 and 1: identical screens), so the bit always reads back 0 once handled.
- **HR 179 bit 0 on the 12000XP (corrected 2026-12):** the field table has `CT Direction Reversed:` (entry 34, drawer `sub_08008148`). An earlier version of this note said no 07 screen shows it, because none of the 95 static page-draw calls to `sub_08010760` passes id 0x22. That was wrong: the Application p3 (Hybrid Setting) layout adds two rows, `CT Sample Ratio:` (HR 110 bits 5-6) and `CT Direction Reversed:`, once `Grid CT Connection` (settings word `0x2000c87f` bit 18 = HR 226 b2) is checked. Render check: `0x2000c87f` bits 18+0 set → `CT Direction Reversed` checked; bit 18 only → unchecked. The 12000XP manual doesn't mention it, so it stays medium, now on HMI + Modbus PDF.

### Never used on the 18kPV (2026-12)

HR 180 now rates **n/a (unused)** on the 18kPV (`FAAB-1Bxx`). The only ARM code touching its RAM (`0x20008a1a`) is the sanitizer, which stores the default 100, plus the Modbus writer and serializer. On the 6000XP it stays live: the AFCI check compares it. Writing two different values moves no byte of any ARM → DSP config block 0-7 (`tools/dsppush18k.py`), and the 18kPV LCD has no field for it. Rule and method: [never used, 18kPV pass](provenance.md#never-used-fields-owner-decision-2026-12).

### Monitor Center (2026-12)

Raised from medium to high under the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision, 2026-12): a concept a Monitor Center document defines, expands on or mentions raises a medium field to high. The per-source tables above predate it.

- **HR 176** `MaxGridInputPower`, 12000XP: Monitor Center Overview p.21, p.28 "Max. AC Input Power(kW)", in kW as the render shows.
- **HR 176** `MaxGridInputPower`, 18kPV: Monitor Center Overview p.21, p.28 "Max. AC Input Power(kW)". Unit stays medium: kW per the Overview, but the 18kPV firmware accepts any word and no scale is traced.
- **HR 176** `MaxGridInputPower`, 6000XP: Monitor Center Overview p.21, p.28 "Max. AC Input Power(kW)", in kW as the LCD shows.
- **HR 179 b2** `AFCIAlarmClr`, 6000XP: Monitor Center Overview p.20, p.29 "PV Arc Fault Clear".
- **HR 179 b8** `GenBoostEn`, 6000XP: Monitor Center Overview p.24, p.39 "Generator Boost Enable/Disable".
- **HR 179 b11** `ACCoupleEn`, 6000XP: Monitor Center Overview p.26, p.39 "AC Couple Enable/Disable".
- **HR 179 b12** `PVArcEn`, 6000XP: Monitor Center Overview p.20, p.29 "PV Arc".
- **HR 179 b13** `SmartLoadEn`, 6000XP: Monitor Center Overview p.26, p.40 "Smart Load Enable/Disable".
- **HR 179 b14** `RSDDisable`, 6000XP: Monitor Center Overview p.20, p.29 "RSD" (the bit is the inverse: 1 = disabled).
- **HR 179 b15** `GridAlwaysOn`, 6000XP: Monitor Center Overview p.26, p.40 "On Grid Always On".

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 179 b0 `CT Direction Reversed` render:** no test yet (render check only, gated on HR 226 b2).
- **HR 178:** [`tests/test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_fan_cfg_write_validator` — factory oracle: the per-byte 10-100 % write range, slope bit free, reject = exception 3 with nothing stored, and the byte → RAM placement (shared with HR 246/247). Factory-only: our firmware's write validator is not checked against it yet.
- **HR 180 (and HR 179 bits 2/12):** [`tests/test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_afci_uart4_poll_threshold_latch_and_clear`. Factory oracle checks: HR 180 reads 150 at boot; an arc of 151 latches IR 144 and 150 does not; a Modbus write cannot set HR 179 bit 12; HR 179 bit 2 clears the latch and self-clears. The HR 180 write range was probed by hand (above), not in a test.
- **HR 179 bits 11/13 (and HR 120 bits 4-5, HR 213/214/217, HR 222/223 as controller inputs):** [`tests/test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_ac_couple_controller_and_ir153` / `test_smart_load_controller_and_ir232`. They check the runtime effect of each enable, and that writing b11|b13 together is refused with the register unchanged.
- HR 176, 177, 179 (other bits): **no test yet.** They are not in `wrsem_expected.py`, `SETTINGS_MAP`, or any contract.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 176 | MaxGridInputPower | u32 `0x20006928` high half | `80` | silent |
| HR 177 | GenRatePower | u16 `0x20006455` raw | `7370` | p.45 setting 18 `Max Generator Input Power` 0-7369 W, default 7369 (emulated code default 7370, one more) |
| HR 178 lo bit 0 | Fan1Slope | byte `0x200063ce` + byte `0x200063cd` | `35980` | p.47 setting 24 `Fan Speed Setting`: Fan1/2 slope enable/disable, default disable (= emulated code default 0) |
| HR 178 lo bits 1-7 | Fan1MaxSpeed | byte `0x200063ce` + byte `0x200063cd` | `35980` | p.47 setting 24: fan speed 20-100 %, default 70 % (= emulated code default 70) |
| HR 178 hi bit 0 | Fan2Slope | byte `0x200063ce` + byte `0x200063cd` | `35980` | p.47 setting 24 `Fan Speed Setting`: Fan1/2 slope enable/disable, default disable (= emulated code default 0) |
| HR 178 hi bits 1-7 | Fan2MaxSpeed | byte `0x200063ce` + byte `0x200063cd` | `35980` | p.47 setting 24: fan speed 20-100 %, default 70 % (= emulated code default 70) |
| HR 179 b0 | ACCTDirection | u32 `0x200063cf` low half | `0` | silent |
| HR 179 b1 | PVCTDirection | u32 `0x200063cf` low half | `0` | silent |
| HR 179 b2 | AFCIAlarmClr | u32 `0x200063cf` low half | `0` | p.55 warning 02 `AFCI High`: the arc fault is cleared on the LCD (this bit is the remote clear per the Modbus PDF) |
| HR 179 b3 | BatWakeupEn | u32 `0x200063cf` low half | `0` | p.45 setting 17 `Battery Wakeup` enable/disable |
| HR 179 b4 | VoltWattEn | u32 `0x200063cf` low half | `0` | silent |
| HR 179 b5 | TriptimeUnit | u32 `0x200063cf` low half | `0` | silent |
| HR 179 b6 | ActPowerCMDEn | u32 `0x200063cf` low half | `0` | silent |
| HR 179 b7 | GridPeakShavingEn | u32 `0x200063cf` low half | `0` | silent |
| HR 179 b8 | GenBoostEn | u32 `0x200063cf` low half | `0` | p.49 setting 30 `GEN Boost` enable/disable |
| HR 179 b9 | ACChgOperatingMode | u32 `0x200063cf` low half | `0` | silent |
| HR 179 b10 | DischgOperatingMode | u32 `0x200063cf` low half | `0` | silent |
| HR 179 b11 | ACCoupleEn | u32 `0x200063cf` low half | `0` | p.51 setting 32 `AC Couple` enable/disable, default disable (= emulated code default 0); also p.24 |
| HR 179 b12 | PVArcEn | u32 `0x200063cf` low half | `0` | p.48 setting 29 `AFCI Protection` enable/disable, default enable (emulated code default 0 = disabled differs) |
| HR 179 b13 | SmartLoadEn | u32 `0x200063cf` low half | `0` | p.49 setting 31 `Smart Load` enable/disable, default disable (= emulated code default 0) |
| HR 179 b14 | RSDDisable | u32 `0x200063cf` low half | `0` | p.48 setting 28 `RSD Function` enable/disable, default enable (= emulated code default 0, i.e. not disabled) |
| HR 179 b15 | GridAlwaysOn | u32 `0x200063cf` low half | `0` | p.49 setting 31 `Grid On` enable/disable, default disable (= emulated code default 0) |
| HR 180 | AFCIArcThreshold | u16 `0x2000642c` raw | `150` | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 177 | GenRatePower | setting 18 (`GEN nnnn`: seeding u16 `0x20006455` with 456/5678/271 shows 456/5678/271 W (= register × 1)) |
| HR 176 | MaxGridInputPower | setting 35 `P-grd`, area 5 (grid): seeding the low byte of u32 `0x20006928`'s high half (`0x2000692a`) with 37/86 shows 3.70/8.60, i.e. the register in 0.1 kW (code default 80 = 8.00); the Modbus PDF's unit is W, which the LCD contradicts as the 12000XP HMI does |
| HR 178 lo bits 1-7 | Fan1MaxSpeed | setting 24, `FAN1 nnn` view: seeding `0x200063cd` (this register byte, getter-checked) shows bits 1-7 (142 → `071`, 86 → `043`, 12 → `006`) |
| HR 178 hi bits 1-7 | Fan2MaxSpeed | setting 24, `FAN2 nnn` view: seeding `0x200063ce` (this register byte, getter-checked) shows bits 1-7 (142 → `071`, 86 → `043`, 12 → `006`) |
