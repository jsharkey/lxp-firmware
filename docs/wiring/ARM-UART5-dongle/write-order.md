# HR write order — tranches for a holding-register writer

**Authoritative** for the *order* in which holding registers must be written over the
dongle so that the inverter accepts every value. It covers the cross-register rules the
factory write handler enforces and that the Modbus PDF doesn't state: bounds that follow
another register (a min may not pass its max), gates (a value is refused until another
register enables it), and side-effects (a write that rewrites other registers). Per-register
facts (meaning, unit, the register's own fixed range) stay in the `HR*` files; this file
holds what links them. The tranche of every register is also a column of
[`fields.md`](fields.md) (`12000XP write tranche`, `18kPV write tranche`,
`6000XP write tranche`, `XR 60 write tranche`), merged from the [per-register table](#per-register-tranche-table)
below by `tools/dongle_fields.py`.

The limits of tranches 4 and 5 are also in [`data/models/`](data/README.md) as data. The tables here rule: after a change, make
the same one there (`make test` compares them).

Firmware: ceaa-07xx (12000XP, `ceaa-07xx_vE_260214.bin`), FAAB-1Bxx (18kPV,
`FAAB-1Bxx_20240528_App.bin`) ccaa-xx12xx (6000XP, `ccaa-xx12xx_comm_250806.bin`)
and FCAA-07xx (XR 60, `FCAA-07xx_M3_App_20260713.bin`).
Evidence: **emulated** factory write handlers, dynamic; see [Method](#method-and-evidence).
Not yet checked on a unit.

## How a writer uses this

1. **Read every HR first** and drop the registers whose value already equals the target.
   Fewer writes means fewer chances to cross a bound.
2. **Write in ascending tranche order**: `0 cmd`, `1`, `1.1`, `1.2`, `2`, `2.1` … `3.5`, `4`,
   `5`, `6`. Tranches 1-3 rewrite other registers (see [Side-effects](#side-effects)).
   After each tranche of that kind, **read back** the registers it can rewrite and work out
   again what is left to write.
3. **Within one tranche-4 group, the order depends on the values.** Each group is a chain
   from a low end to a high end, with a minimum gap between neighbours
   ([groups](#tranche-4--coupled-limits)). With both the current and the target values
   consistent:
   - **Pass A:** members whose target is *above* their current value, written from the
     **high end down**;
   - **Pass B:** members whose target is *below* their current value, written from the
     **low end up**.

   Every write then lands inside the window its neighbours leave it. (Raising: the member
   above is either already at its target or still at its old value, which is higher still;
   the member below hasn't moved. Lowering runs the mirror.) Example, 12000XP, from the
   defaults HR 125 = 15, HR 105 = 15, HR 164 = 20 to HR 125 = 30, HR 105 = 50, HR 164 = 40:
   all three rise, so HR 105 and HR 164 go first (either order), then HR 125. Written in
   register order, HR 125 = 30 is refused (exception 3), because HR 125 ≤ min(HR 105, HR 164).
4. **Tranche 5** registers are written after their reference (named in the table). The
   reference doesn't check back: on the 18kPV a later raise of HR 105 is accepted even if
   it leaves HR 207 below HR 105 + 1. So write the reference first, and write the dependant
   again whenever the reference moves.
5. **On exception 3**, if the target set is consistent, another pass over the refused
   registers usually succeeds. Stop once a pass makes no progress: the value then breaks a
   fixed bound, a gate, or a rule the current state already violates (a preset or a boot
   load can leave one).
6. **`0 cmd` (HR 11)** is a command, not a setting. If you send one (e.g. load defaults),
   send it alone and first, then read everything again.
7. **`—`**: not writable on that model. The write is refused (exception 2 or 3 for every
   value tried), or acknowledged but not stored (18kPV HR 7-10, 17, 113, 114, 137, 138,
   146, 150-152, 155).
8. **No delay is needed between tranches.** Every rewrite is in place before the inverter
   replies, and the next read sees it. For a read-modify-write of a bitfield, read the
   register again after the previous write's reply. Don't reuse a value from an earlier
   poll. See [Timing](#timing--when-the-new-values-can-be-read).

## Tranches

| tranche | what | 12000XP / 6000XP | 18kPV | XR 60 |
|---|---|---|---|---|
| `0 cmd` | command; write alone, then re-read | HR 11 | HR 11 | HR 11 |
| `1` / `1.x` | identity and region: ranges, gates and presets hang on these | HR 0, HR 1 | 1.1 HR 1 (bit 3), 1.2 HR 0 | 1.1 HR 0; HR 1 is in 6 |
| `2` / `2.x` | presets: one write reloads a block of other registers | HR 112 | 2.1 HR 205, 2.2 HR 203, 2.3 HR 133, 2.4 HR 204 | 2.1 HR 205, 2.2 HR 203, 2.3 HR 133 |
| `3` / `3.x` | feature words that gate, or flip bits in, later registers | HR 110, 113, 179, 226 | 3.1 HR 241, 3.2 HR 179, 3.3 HR 110, 3.4 HR 21, 3.5 HR 233 | the same as the 18kPV |
| `4 <group>` | coupled limits; value-dependent order inside the group | 10 groups, 22 registers | 19 groups, 42 registers | 20 groups, 43 registers |
| `5` | checked against a register of an earlier tranche, or gated by one | HR 119 (12000XP), 144, 176, 177 | HR 103, 118, 206, 207, 208, 218, 219, 232, 234 | HR 103, 118, 206, 207, 208, 218, 219, 232, 234 |
| `6` | no cross-register write rule found | the rest | the rest | the rest |
| `—` | not writable | | | |

Within tranches 1-3 the sub-numbers are an order (18kPV: HR 241 and HR 179 set bits of
HR 110, and HR 110 clears a bit of HR 21, so 241 → 179 → 110 → 21). On the 12000XP and 6000XP
the tranche-3 registers don't touch each other. On the 18kPV, HR 205 goes before HR 203
because both reload the grid table and the regulation (HR 203) is the more specific
choice; that order is ours, not observed on a panel.

Tranche 6 is "nothing found", not "proven free": see [Limits](#limits).

## Tranche 4 — coupled limits

The rule column is the window the write handler accepts, **with the other members at their
current values** (`a .. b`, both ends inclusive). Chains are listed low end → high end.
"Both" means the write of each member checks the others; a one-sided pair is in tranche 5
instead.

### 12000XP and 6000XP

The two images enforce the same rules (every pair re-tested on both, same windows).

| group | chain (low → high) | rule | checked |
|---|---|---|---|
| `soc-cutoff` | HR 125 → {HR 105, HR 164} | HR 125: 0 .. min(HR 105, HR 164) · HR 105: max(10, HR 125) .. 100 · HR 164: HR 125 .. 100 | both |
| `volt-cutoff` | HR 100 → {HR 162, HR 169} | HR 100: 400 .. min(HR 162, HR 169) · HR 162: max(400, HR 100) .. 560 · HR 169: max(400, HR 100) .. 580 | both |
| `ac-chg-volt` | HR 158 → HR 159 | HR 158: 384 .. min(HR 159, 570) · HR 159: max(480, HR 158) .. 590 | both |
| `ac-chg-soc` | HR 160 → HR 161 | HR 160: 1 .. min(HR 161, 90) · HR 161: max(20, HR 160) .. 100 | both |
| `gen-chg-volt` | HR 194 → HR 195 | HR 194: 384 .. min(HR 195, 570) · HR 195: max(480, HR 194) .. 590 | both |
| `gen-chg-soc` | HR 196 → HR 197 | HR 196: 1 .. min(HR 197, 90) · HR 197: max(20, HR 196) .. 100 | both |
| `smart-load-volt` | HR 214 → HR 213 | HR 214: 400 .. HR 213 − 20 · HR 213: HR 214 + 20 .. 590 (gap 2.0 V) | both |
| `smart-load-soc` | HR 216 → HR 215 | HR 216: 0 .. HR 215 − 5 · HR 215: HR 216 + 5 .. 100 (gap 5 %) | both |
| `ac-couple-soc` | HR 220 → HR 221 | HR 220: 0 .. min(HR 221, 101) · HR 221: HR 220 .. 101 | both |
| `ac-couple-volt` | HR 222 → HR 223 | HR 222: 400 .. min(HR 223, 590) · HR 223: HR 222 .. 590 | both |

HR 105's floor is `max(10, HR 125)`. This is the "one-sided bound" that
[docs/31 Q6](../../31-factory-quirks.md) saw black-box: with HR 125 at its default 15, a
write of 10 is refused ([discharge-limits](topics/discharge-limits.md)).

### 18kPV

| group | chain (low → high) | rule | checked |
|---|---|---|---|
| `soc-cutoff` | HR 125 → HR 105 | HR 125: 0 .. HR 105 · HR 105: HR 125 .. 90 | both |
| `volt-cutoff` | HR 100 → HR 169 | HR 100: 400 .. HR 169 · HR 169: max(400, HR 100) .. 560 | both |
| `float` | HR 144 → HR 99 | HR 144: 500 .. HR 99 · HR 99: max(500, HR 144) .. 590 | both |
| `ac-chg-volt` | HR 158 → HR 159 | HR 158: 400 .. HR 159 − 20 · HR 159: HR 158 + 20 .. 590 | both |
| `ac-chg-soc` | HR 160 → HR 67 | HR 160: 0 .. min(HR 67 − 1, 90) · HR 67: HR 160 + 1 .. 100 | both |
| `gen-chg-volt` | HR 194 → HR 195 | HR 194: 400 .. HR 195 − 20 · HR 195: HR 194 + 20 .. 590 | both |
| `gen-chg-soc` | HR 196 → HR 197 | HR 196: 0 .. HR 197 − 1 · HR 197: HR 196 + 1 .. 100 | both |
| `smart-load-volt` | HR 214 → HR 213 | as the 12000XP | both |
| `smart-load-soc` | HR 216 → HR 215 | as the 12000XP | both |
| `ac-couple-soc` | HR 220 → HR 221 | HR 220: 0 .. min(HR 221 − 1, 100) · HR 221: HR 220 + 1 .. 255 | both |
| `ac-couple-volt` | HR 222 → HR 223 | HR 222: 400 .. min(HR 223 − 20, 595) · HR 223: HR 222 + 20 .. 800 (gap 2.0 V) | both |
| `grid-uv` | HR 37 → HR 33 → HR 29 | stage 3 ≤ stage 2 ≤ stage 1: HR 37: 0 .. HR 33 · HR 33: HR 37 .. HR 29 · HR 29: HR 33 .. 2299 | both |
| `grid-ov` | HR 30 → HR 34 → HR 38 | stage 1 ≤ stage 2 ≤ stage 3: HR 30: 2301 .. HR 34 · HR 34: HR 30 .. HR 38 · HR 38: HR 34 .. 3200 | both |
| `grid-uf` | HR 50 → HR 46 → HR 42 | HR 50: 4500 .. HR 46 · HR 46: HR 50 .. HR 42 · HR 42: HR 46 .. 5999 | both |
| `grid-of` | HR 43 → HR 47 → HR 51 | HR 43: 5001 .. HR 47 · HR 47: HR 43 .. HR 51 · HR 51: HR 47 .. 6700 | both |
| `ovf-derate` | HR 115 → HR 124 | HR 115: 5001 .. HR 124 − 1 · HR 124: HR 115 + 1 .. 6700 | both |
| `uvf-derate` | HR 135 → HR 134 | HR 135: 0 .. HR 134 · HR 134: HR 135 .. 6000 | both |
| `dischg-start` | HR 117 → HR 116 | HR 117: 0 .. HR 116 − 1 · HR 116: HR 117 + 1 .. 65535 | both |
| `volt-watt` | HR 181 → HR 182 | HR 181: 2520 .. HR 182 − 24 · HR 182: HR 181 + 24 .. 2640 (gap 2.4 V) | both |

**From App 0x2A there are more**, checked on both sides like those above ([by firmware](generated/by-firmware.md)). Run on the whole App 0x2A
and DSP 0x2B (2027-01):

- HR 100 is also capped by HR 202, 277 and 278, and HR 125 by HR 83, 279 and 280. So raise the forced-discharge ends before the off-grid cut-off, and
  lower them after it.
- HR 254 is the gap between HR 158 and 159 (never under 20), HR 345 and 347, and HR 346 and 348. A write of HR 254 itself isn't checked against
  them, so one that is too wide can lock both ends of a pair in place. Raise it after the pairs, and lower it before.
- HR 349 stays under HR 351. HR 350 and 352 should be the same, but weren't run.

**Correction (2026-12):** HR 220/221 and HR 222/223 check each other. Up to then this page called HR 221 and 223
one-sided, because their defaults (255 and 80.0 V) are too high to limit HR 220 and 222. The gaps differ before App 0x17
([docs/78](../../78-setting-dependencies.md#18kpv)).

⚠️ The ends of `grid-uv` and `grid-ov` above (2299 and 2301) are for HR 1 bit 3 clear (not a US unit). On a US unit they are 2399 and 2401, or
lower at 208 V: see [below](#ranges-that-a-setting-moves).

On the 18kPV the three grid stages share
one boot value (e.g. HR 29 = HR 33 = HR 37 = 184.0 V), so at boot HR 33, 34, 46 and 47 accept
only their current value until a neighbour moves.

**Correction (2026-12):** several 18kPV sections give a fixed `writes a-b`
range that is really one instance of a rule above, taken at the defaults (e.g. HR 221
"101-255" is HR 220 + 1 .. 255 with HR 220 = 100; HR 213 "500-590" is HR 214 + 20 .. 590 with
HR 214 = 480). The rule here wins; those files point back to this one.

### XR 60

Taken from its own image (2026-12). Voltages are in 0.1 V for its roughly 100 V battery. The ends of `grid-uv` and
`grid-ov` are for HR 1 bit 3 clear, as on the 18kPV.

| group | chain (low → high) | rule | checked |
|---|---|---|---|
| `soc-cutoff` | HR 125 → HR 105 | HR 125: 0 .. HR 105 · HR 105: HR 125 .. 100 | both |
| `volt-cutoff` | HR 100 → HR 169 | HR 100: 750 .. HR 169 · HR 169: HR 100 .. 1180 | both |
| `float` | HR 144 → HR 99 | HR 144: 800 .. HR 99 · HR 99: HR 144 .. 1180 | both |
| `ac-chg-volt` | HR 158 → HR 159 | HR 158: 750 .. HR 159 − 50 · HR 159: HR 158 + 50 .. 1180 (gap 5.0 V) | both |
| `ac-chg-soc` | HR 160 → HR 67 | HR 160: 0 .. min(HR 67 − 1, 90) · HR 67: HR 160 + 1 .. 100 | both |
| `gen-chg-volt` | HR 194 → HR 195 | HR 194: 750 .. HR 195 − 50 · HR 195: HR 194 + 50 .. 1180 (gap 5.0 V) | both |
| `gen-chg-soc` | HR 196 → HR 197 | HR 196: 0 .. HR 197 − 1 · HR 197: HR 196 + 1 .. 100 | both |
| `smart-load-volt` | HR 214 → HR 213 | HR 214: 750 .. HR 213 − 50 · HR 213: HR 214 + 50 .. 1180 (gap 5.0 V) | both |
| `smart-load-soc` | HR 216 → HR 215 | HR 216: 0 .. HR 215 − 5 · HR 215: HR 216 + 5 .. 100 (gap 5 %) | both |
| `ac-couple-soc` | HR 220 → HR 221 | HR 220: 0 .. min(HR 221 − 1, 100) · HR 221: HR 220 + 1 .. 255 | both |
| `ac-couple-volt` | HR 222 → HR 223 | HR 222: 750 .. HR 223 − 50 · HR 223: HR 222 + 50 .. 1180 (gap 5.0 V) | both |
| `grid-uv` | HR 37 → HR 33 → HR 29 | HR 37: 0 .. HR 33 · HR 33: HR 37 .. HR 29 · HR 29: HR 33 .. 2299 | both |
| `grid-ov` | HR 30 → HR 34 → HR 38 | HR 30: 2301 .. HR 34 · HR 34: HR 30 .. HR 38 · HR 38: HR 34 .. 3200 | both |
| `grid-uf` | HR 50 → HR 46 → HR 42 | HR 50: 4500 .. HR 46 · HR 46: HR 50 .. HR 42 · HR 42: HR 46 .. 5999 | both |
| `grid-of` | HR 43 → HR 47 → HR 51 | HR 43: 5001 .. HR 47 · HR 47: HR 43 .. HR 51 · HR 51: HR 47 .. 6700 | both |
| `ovf-derate` | HR 115 → HR 124 | HR 115: 5001 .. HR 124 − 1 · HR 124: HR 115 + 1 .. 6700 | both |
| `uvf-derate` | HR 135 → HR 134 | HR 135: 0 .. HR 134 · HR 134: HR 135 .. 6000 | both |
| `dischg-start` | HR 117 → HR 116 | HR 117: 0 .. HR 116 − 1 · HR 116: HR 117 + 1 .. 65535 | both |
| `volt-watt` | HR 181 → HR 182 | HR 181: 2520 .. HR 182 − 24 · HR 182: HR 181 + 24 .. 2640 (gap 2.4 V) | both |

At the factory defaults HR 33, 34, 46, 47 and 100 accept only their current value until a neighbour moves. HR 117 reads 65486
by default, a value the write handler itself refuses.

## Tranche 5 — one-sided checks and gates

| model | register | rule | write after |
|---|---|---|---|
| 12000XP, 6000XP | HR 144 FloatChargeVolt | refused unless HR 0 bits 8-9 = 1 (lead-acid); then 480 .. min(HR 99, 580) | HR 0, HR 99 |
| 12000XP, 6000XP | HR 113 SetComposedPhase (tranche 3) | HR 112 = 3: 1-3; HR 112 = 1: 1 only; otherwise refused | HR 112 |
| 12000XP, 6000XP | HR 176, HR 177 | capped by a model-derived runtime limit (`0x2000d0f0` / `0x2000d0f2` on the 12000XP); a parallel HR 112 overwrites both (9990 / 65534). ⚠️ These are `ceaa-07xx` / `ccaa-xx12xx` values: HR 176 is whole W on older firmware ([table](topics/grid-power.md#hr-176-and-177-by-firmware-version)) | HR 0, HR 112 |
| 12000XP | HR 119 | setting HR 226 bit 2 (Grid CT connection) writes HR 119 = 0 | HR 226 |
| 18kPV | HR 207, HR 218 PeakShavingStartSOC1/2 | HR 105 + 1 .. 100; checked only when these are written | HR 105 |
| 18kPV | HR 208, HR 219 PeakShavingStartVolt1/2 | HR 169 + 1 .. 590; checked only when these are written | HR 169 |
| 18kPV | HR 118 VbatStartDerating | HR 100 .. HR 99 − 21; checked only here | HR 99, HR 100 |
| 18kPV | HR 103 MaxBackFlow | refused unless HR 21 bit 15 is set; zeroed when bit 15 is cleared ([side-effects](#side-effects)) | HR 21, HR 110 |
| 18kPV | HR 206, HR 232 PeakShavingPower1/2 | refused unless HR 179 bit 7 (peak shaving) is set ([docs/31 Q19](../../31-factory-quirks.md)) | HR 179 |
| XR 60 | HR 118 VbatStartDerating | HR 100 .. HR 99 − 21; checked only here | HR 99, HR 100 |
| XR 60 | HR 103 MaxBackFlow | refused unless HR 21 bit 15 is set; zeroed when bit 15 is cleared | HR 21, HR 110 |
| XR 60 | HR 207 / HR 218 | HR 105 + 1 .. 100 / HR 105 .. 100; checked only when these are written | HR 105 |
| XR 60 | HR 208, HR 219 | HR 169 + 1 .. 1180; checked only when these are written | HR 169 |
| XR 60 | HR 206, HR 232 | refused unless HR 179 bit 7 is set | HR 179 |
| 18kPV, XR 60 | HR 234 | refused unless HR 233 bit 0 is set (`tools/write6k.py`) | HR 233 |

Bit gates inside earlier tranches:

| model | gate | effect |
|---|---|---|
| 12000XP, 6000XP | HR 0 bits 0-4 (grid-default selector) = 1 | setting HR 110 bit 10 (Hybrid mode), HR 179 bit 0 (CT direction reversed) or HR 226 bit 2 (Grid CT connection) is refused (exception 3). A real 12000XP reads HR 0 = `0x1ac1`, i.e. selector 1 ([identity](topics/identity.md)) |
| 18kPV | HR 1 bit 3 | set: HR 0 bits 0-4 accept 0-4 only (else 0-20), HR 203 accepts 0-2 and 5-6, HR 205 0-1; clear: HR 203 accepts 3-4 and every value from 7 up (no upper bound; the LCD lists 0-31), HR 205 3-4 ([docs/31 Q19](../../31-factory-quirks.md)) |

| 18kPV, XR 60, GridBOSS | IR 0 above 1 (the unit runs) | HR 0, 1, 112 and 113 are refused, and so is a write that sets HR 110 bit 0 or 15. Write them in standby or fault (IR 0 = 0 or 1) |
| 12000XP, 6000XP | IR 0 = 2 (firmware update) | HR 0, 1, 90, 91 and 111 are refused |
| 12000XP, 6000XP | a settings save is pending | every write gets exception 6 (busy): send it again |
| 12000XP, 6000XP | two bits of one register | refused together: HR 110 bits 5 and 6, HR 179 bits 11 and 13, and on the 6000XP HR 226 bits 0 and 1 |
| 18kPV from App 0x16, XR 60 | HR 110 bit 1 (zero export) set | HR 21 bit 15 can't be set, so HR 103 stays refused |
| XR 60, 18kPV from App 0x2A | HR 0 bits 8-9 not 0 (a battery type is chosen) | HR 110 bit 0 (no battery) can't be set |
| XR 60 | HR 21 bit 15 clear or HR 103 = 0 | HR 179 bit 3 can't be set |
| 18kPV, XR 60 | HR 0 bits 0-4 other than 8 (Italy) | HR 104 is refused; with 8 it takes 0-2 |

## Ranges that a setting moves

The windows above hold at the settings of a freshly booted reference image. These settings move them. The full list, for every archived
version, is in [docs/78](../../78-setting-dependencies.md). Read the setting before you offer a range.

| model | setting | what moves |
|---|---|---|
| 18kPV, XR 60 | HR 1 bit 3 (US) and HR 205 | the middle of the grid voltage range, which ends HR 25, 29 and 56 (0.1 below it) and starts HR 26, 30, 41 and 58 (0.1 above it): 230.0 V with bit 3 clear; with it set 240.0 V at HR 205 = 0, 208.0 V at 1, 220.0 V at 5. HR 323 on the XR 60 App 0x07 too |
| 18kPV from App 0x23, XR 60 App 0x07 | HR 91 | HR 27 ends 0.01 Hz below 50 or 60 Hz, HR 28 starts 0.01 Hz above it. The other frequency limits move because HR 91 reloads them |
| 18kPV, XR 60 | HR 0 bits 5-7 (rating), at the next start | the top of HR 66, 74 and 82 for codes 0-7: 50, 76, 80, 114, 100, 96, 120, 70. On the 18kPV up to App 0x1C also HR 101 and 102, from 0x2A also HR 275, 276, 337, 338, 343 and 344 |
| 18kPV, XR 60 | HR 110 bit 2 (micro-grid) | HR 42, 43, 46, 47, 50 and 51 go to 45 and 65 Hz |
| 18kPV from App 0x2A, XR 60 | HR 1000 | HR 180 takes 1-126 at 1 and 1-20 at 2 |
| 12000XP App 0x07 | HR 0 bits 5-7 (rating) | the top of HR 101, 102, 168 and 198: 180 A at 7.5 kW, 230 at 10, 270 at 14, else 250 |
| 6000XP | HR 0 bits 5-7 (rating) | the top of HR 101 / 102 / 168: 110 A each, or 125 / 140 / 125 A for codes 6 and 7. HR 176 (App 0x12): 8.0, 9.0 (6) or 9.5 kW (7) |
| 12000XP, 6000XP | HR 112 = 1 or 3 | HR 101 and 102 up to 3520 A (while HR 110 bit 3 is set), HR 176 up to 9990, HR 177 up to 65534. HR 18 = 6 lifts HR 176 and 177 the same way |
| 12000XP, 6000XP | HR 0 bits 8-9 (battery type) | HR 144 only with lead-acid (1) |

**No numeric range on the 18kPV or XR 60 depends on the battery type or brand.** The battery type only rewrites values and gates HR 110 bit 0.

## Side-effects

A write that rewrites other registers. Write the source first, then re-read its targets.

| model | write | rewrites |
|---|---|---|
| 12000XP, 6000XP | HR 0 bits 0-4 (grid-default selector) | grid protection HR 27, 28, 31-33, 36, 42-49 (default set A or B) and HR 90/91 (output V/Hz). 12000XP: selector 1 also clears HR 110 bit 0 |
| 12000XP, 6000XP | HR 0 bits 5-7 (power rating) | HR 101/102 (rating-derived current limits); 6000XP also HR 176 |
| 12000XP, 6000XP | HR 0 bits 8-9 (battery type) | HR 99, HR 120, HR 147 (= HR 204) — the lead-acid / no-battery preset |
| 6000XP App `0x0A`-`0x0D` | HR 0, any write, even unchanged | HR 99, 101, 102, 105, 168 and 198; also HR 147 (`0x0A`, `0x0B`) or HR 227 and 228 (`0x0D`) ([docs/31 Q61](../../31-factory-quirks.md)) |
| 12000XP, 6000XP | HR 112 (system type) | HR 113 forced to 1 for types 0/1 ([parallel](topics/parallel.md)); types 1/3 set HR 110 bit 3 and HR 176 = 9990, HR 177 = 65534 |
| 12000XP | HR 226 bit 2 set | HR 119 = 0 |
| 12000XP, 6000XP | HR 147 / HR 204 | the same RAM: each write shows in both, so write only one |
| 18kPV | HR 1 bit 3 | HR 19 bit 5 |
| 18kPV | HR 205 (grid type) | with HR 1 bit 3 set, reloads HR 16, the grid table HR 23-58, HR 96, 115, 124, 134-136 and most of HR 181-193; value 4 (200V/100V) also changes HR 90 |
| 18kPV | HR 90 (nominal EPS voltage), with HR 205 = 1 (208 V) | 202, 220, 230 or 240, when new: HR 25, 26, 29, 30, 33, 34, 37, 38, 41, 55-58, 181, 182 and 185, scaled to that voltage. 208 changes nothing else. So write it before tranche 4, and after HR 91, which loads the table for 208 V again. With HR 205 = 0 it changes only itself. The scan missed this, as it ran from the defaults (2027-01) |
| 18kPV | HR 203 (grid regulation) | reloads HR 0 bits 0-4, HR 16, 21, 23-63, 90, 92-96, 115, 124; with HR 1 bit 3 set also HR 59, 62, 97, 134-136, 179, 183-193 |
| 18kPV | HR 133 (cell counts) | recomputes HR 99 and HR 100 |
| 18kPV | HR 204 (lead capacity, lead-acid) | HR 0 bits 10-14 and HR 101/102 (charge / discharge current) |
| 18kPV | HR 241 bit 0 cleared | HR 110 bit 10 cleared |
| 18kPV | HR 179 bit 11 set (AC couple) | HR 110 bit 9 set |
| 18kPV | HR 110 bit 1 set (Zero export) | HR 21 bit 15 cleared and HR 103 = 0 |
| 18kPV | HR 110 bit 2 set (Micro-grid) | grid frequency limits HR 27, 42, 46, 50 = 45.00 Hz and HR 28, 43, 47, 51 = 65.00 Hz; also HR 21 bits 2, 4 and 15, at once or at the next start. Clearing it restores none of them ([docs/31 Q54](../../31-factory-quirks.md)) |
| 18kPV | HR 21 bit 15 cleared | HR 103 = 0 |
| 18kPV | HR 233 | HR 234 = 60 with bit 0 set. Bit 1 alone, or 0, sets it to 0 |
| XR 60 | HR 203 (grid regulation) | the grid table HR 23-58, HR 63 and 115, and HR 0; which ones depends on the value |
| XR 60 | HR 205 = 4 | HR 90 = 202 |
| XR 60 | HR 133 (cell counts) | ⚠️ recomputes HR 99 and HR 100 from the cell voltages in HR 132. HR 132 reads 0 and can't be written, so in the emulator any accepted value left HR 99 = 65436 and HR 100 = 0. **Don't write it** |
| XR 60 | HR 241 bit 0 cleared | HR 110 bit 10 cleared |
| XR 60 | HR 179 bit 11 set | HR 110 bit 9 set |
| XR 60 | HR 110 bit 1 set | HR 21 bit 15 cleared and HR 103 = 0 |
| XR 60 | HR 110 bit 2 set | HR 27, 42, 46, 50 = 45.00 Hz and HR 28, 43, 47, 51 = 65.00 Hz; HR 103 = 0; at the next start also HR 21 bits 2, 4 and 15. Clearing it restores none of them ([docs/31 Q54](../../31-factory-quirks.md)) |
| XR 60 | HR 21 bit 15 cleared | HR 103 = 0 |
| XR 60 | HR 233 | the same as the 18kPV |
| all | HR 11 | reset / defaults: many registers ([commands](topics/commands.md)) |

Seen on a fresh boot state for each write. A preset may also rewrite registers that happened
to hold the preset's value already; those don't show up here.

## Timing — when the new values can be read

**Short answer: as soon as the write's reply arrives. Writers need no delay between
tranches.**

- **Rewrites happen before the reply.** Every side-effect in the table above is made inside
  the write handler, before it builds the func-06 reply. A read sent after the reply sees
  the new values of the written register and of every register it rewrote.
- **Reads are live.** All three serve func 03 from the live settings RAM at request time:
  the 12000XP and 6000XP through per-register getters, the 18kPV by rebuilding the HR bank on
  every request. No read cache can lag behind a write.
- **Nothing changes later.** With each firmware's RTOS and tasks running, no write tested
  caused any further change, checked over 4000 SysTicks (12000XP 6.7 s, 6000XP 2.7 s) and
  8000 (18kPV 8 s). Tested: HR 112, 226 bit 2, 110 bit 10, 179 bit 0, 21, 105, 64, 160 on the
  12000XP and 6000XP; HR 0, 1 bit 3, 21 bit 15, 105, 64, 110 bits 1 + 10, 160, 179 bit 11,
  233, 241 on the 18kPV. Values the reply accepts stay put.

What this means for an ESPHome-style read-modify-write of one bit:

1. Wait for the reply to the previous write, which may be a tranche-1-3 write that rewrites
   this register.
2. Read the register **again**. Don't use the value from the last poll: a side-effect can
   have changed bits in it. Examples: 12000XP HR 112 = 1 sets HR 110 bit 3. 18kPV HR 179
   bit 11 sets HR 110 bit 9, and HR 110 bit 1 rewrites HR 21 and HR 103.
3. Change the bit and write the whole register back.
4. Read it once more to confirm. A reply only echoes the request, so a value that is acknowledged but not
   stored (e.g. 18kPV HR 7-10) shows up only in the read.

The only stale-value risk is a value cached before the write. Timing is not a risk.

**Persistence** (copying the new value to the config flash) is a separate, later step. It
doesn't change what a read returns. The first flash page program came 15-25 ms after the
write on all three models: 12000XP about 22 ms, 6000XP about 20 ms, 18kPV about 15 ms.
One exception: the 18kPV and XR 60 never save HR 1 by itself. It is saved along with the next other setting that is
written ([docs/31 Q114](../../31-factory-quirks.md)); an earlier version of this page said about 1.9 s later. So
**don't power-cycle the inverter within about 2 s of the last write**, or the last values may
come back at boot.

Method: [`tools/hr_write_timing.py`](../../../tools/hr_write_timing.py) boots each image
with its RTOS and SysTick running. It injects each write atomically between two instructions
and reads every HR at once. It then reads them again after 5, 20, 100, 400, 1500, 4000 (and,
on the 18kPV, 8000) SysTicks. Each result is checked against a run with no write. SysTick
period is 1 ms on all three: the chips run at 120, 48 and 72 MHz (12000XP, 6000XP, 18kPV), as their
`SYST_RVR` and serial port dividers show. Earlier versions of this page assumed 72 MHz for all, so their
12000XP times were 1.67 times too long and their 6000XP times a third too short.

Caveats:
- The emulator runs fewer instructions per tick than the chip does, so times are tick
  counts converted to milliseconds.
- The tested states are idle boots with no grid, PV, battery or BMS traffic. A task that
  only acts on live measurements (e.g. a protection derating) can't be seen.
- On the 18kPV the harness's pre-made config flash isn't in the 18kPV's format, so the
  firmware formats it about 3.3 s after boot. While doing so it reloads HR 160, 233 and 234
  from defaults, whether or not a write was made. That's an artifact of the blank flash, so
  the tests start after it. Real units with formatted flash shouldn't show it.
- In this running state the 12000XP and 6000XP refused the HR 0 writes tried (exception
  3), so HR 0's presets weren't timed there. Their rewrites are made in the handler, like
  all the others.

## Per-register tranche table

Every HR 0-259. `tools/dongle_fields.py` reads this table (keep its columns) and copies
each cell into the `write tranche` columns of [`fields.md`](fields.md) for every field of that
register. IR fields and registers above 255 get `—`.

The XR 60 column comes from its own image. A `—` there is refused, or acknowledged but not stored. [Timing](#timing--when-the-new-values-can-be-read)
was not measured on it.

| reg | 12000XP | 18kPV | 6000XP | XR 60 |
|---|---|---|---|---|
| HR 0 | 1 | 1.2 | 1 | 1.1 |
| HR 1 | 1 | 1.1 | 1 | 6 |
| HR 2 | — | 6 | — | — |
| HR 3 | — | 6 | — | — |
| HR 4 | — | 6 | — | — |
| HR 5 | — | 6 | — | — |
| HR 6 | — | 6 | — | — |
| HR 7 | — | — | — | — |
| HR 8 | — | — | — | — |
| HR 9 | — | — | — | — |
| HR 10 | — | — | — | — |
| HR 11 | 0 cmd | 0 cmd | 0 cmd | 0 cmd |
| HR 12 | 6 | 6 | 6 | 6 |
| HR 13 | 6 | 6 | 6 | 6 |
| HR 14 | 6 | 6 | 6 | 6 |
| HR 15 | 6 | 6 | 6 | 6 |
| HR 16 | — | 6 | — | 6 |
| HR 17 | 6 | — | 6 | — |
| HR 18 | 6 | 6 | 6 | — |
| HR 19 | 6 | 6 | 6 | — |
| HR 20 | 6 | 6 | 6 | 6 |
| HR 21 | 6 | 3.4 | 6 | 3.4 |
| HR 22 | — | 6 | — | 6 |
| HR 23 | 6 | 6 | 6 | 6 |
| HR 24 | 6 | 6 | 6 | 6 |
| HR 25 | 6 | 6 | 6 | 6 |
| HR 26 | 6 | 6 | 6 | 6 |
| HR 27 | 6 | 6 | 6 | 6 |
| HR 28 | 6 | 6 | 6 | 6 |
| HR 29 | 6 | 4 grid-uv | 6 | 4 grid-uv |
| HR 30 | 6 | 4 grid-ov | 6 | 4 grid-ov |
| HR 31 | 6 | 6 | 6 | 6 |
| HR 32 | 6 | 6 | 6 | 6 |
| HR 33 | 6 | 4 grid-uv | 6 | 4 grid-uv |
| HR 34 | 6 | 4 grid-ov | 6 | 4 grid-ov |
| HR 35 | 6 | 6 | 6 | 6 |
| HR 36 | 6 | 6 | 6 | 6 |
| HR 37 | 6 | 4 grid-uv | 6 | 4 grid-uv |
| HR 38 | 6 | 4 grid-ov | 6 | 4 grid-ov |
| HR 39 | 6 | 6 | 6 | 6 |
| HR 40 | 6 | 6 | 6 | 6 |
| HR 41 | — | 6 | — | 6 |
| HR 42 | 6 | 4 grid-uf | 6 | 4 grid-uf |
| HR 43 | 6 | 4 grid-of | 6 | 4 grid-of |
| HR 44 | 6 | 6 | 6 | 6 |
| HR 45 | 6 | 6 | 6 | 6 |
| HR 46 | 6 | 4 grid-uf | 6 | 4 grid-uf |
| HR 47 | 6 | 4 grid-of | 6 | 4 grid-of |
| HR 48 | 6 | 6 | 6 | 6 |
| HR 49 | 6 | 6 | 6 | 6 |
| HR 50 | — | 4 grid-uf | — | 4 grid-uf |
| HR 51 | — | 4 grid-of | — | 4 grid-of |
| HR 52 | 6 | 6 | 6 | 6 |
| HR 53 | 6 | 6 | 6 | 6 |
| HR 54 | — | 6 | — | 6 |
| HR 55 | — | 6 | — | 6 |
| HR 56 | — | 6 | — | 6 |
| HR 57 | — | 6 | — | 6 |
| HR 58 | — | 6 | — | 6 |
| HR 59 | 6 | 6 | 6 | 6 |
| HR 60 | 6 | 6 | 6 | 6 |
| HR 61 | 6 | 6 | 6 | 6 |
| HR 62 | 6 | 6 | 6 | 6 |
| HR 63 | 6 | 6 | 6 | 6 |
| HR 64 | 6 | 6 | 6 | 6 |
| HR 65 | 6 | 6 | 6 | 6 |
| HR 66 | 6 | 6 | 6 | 6 |
| HR 67 | — | 4 ac-chg-soc | — | 4 ac-chg-soc |
| HR 68 | 6 | 6 | 6 | 6 |
| HR 69 | 6 | 6 | 6 | 6 |
| HR 70 | 6 | 6 | 6 | 6 |
| HR 71 | 6 | 6 | 6 | 6 |
| HR 72 | 6 | 6 | 6 | 6 |
| HR 73 | 6 | 6 | 6 | 6 |
| HR 74 | — | 6 | — | 6 |
| HR 75 | 6 | 6 | 6 | 6 |
| HR 76 | — | 6 | — | 6 |
| HR 77 | — | 6 | — | 6 |
| HR 78 | — | 6 | — | 6 |
| HR 79 | — | 6 | — | 6 |
| HR 80 | — | 6 | — | 6 |
| HR 81 | — | 6 | — | 6 |
| HR 82 | — | 6 | — | 6 |
| HR 83 | — | 6 | — | 6 |
| HR 84 | — | 6 | — | 6 |
| HR 85 | — | 6 | — | 6 |
| HR 86 | — | 6 | — | 6 |
| HR 87 | — | 6 | — | 6 |
| HR 88 | — | 6 | — | 6 |
| HR 89 | — | 6 | — | 6 |
| HR 90 | 6 | 6 | 6 | 6 |
| HR 91 | 6 | 6 | 6 | 6 |
| HR 92 | — | 6 | — | 6 |
| HR 93 | — | 6 | — | 6 |
| HR 94 | — | 6 | — | 6 |
| HR 95 | — | 6 | — | 6 |
| HR 96 | — | 6 | — | 6 |
| HR 97 | — | 6 | — | 6 |
| HR 98 | — | — | — | — |
| HR 99 | 6 | 4 float | 6 | 4 float |
| HR 100 | 4 volt-cutoff | 4 volt-cutoff | 4 volt-cutoff | 4 volt-cutoff |
| HR 101 | 6 | 6 | 6 | 6 |
| HR 102 | 6 | 6 | 6 | 6 |
| HR 103 | 6 | 5 | 6 | 5 |
| HR 104 | — | — | — | — |
| HR 105 | 4 soc-cutoff | 4 soc-cutoff | 4 soc-cutoff | 4 soc-cutoff |
| HR 106 | 6 | 6 | 6 | 6 |
| HR 107 | 6 | 6 | 6 | 6 |
| HR 108 | 6 | 6 | 6 | 6 |
| HR 109 | 6 | 6 | 6 | 6 |
| HR 110 | 3 | 3.3 | 3 | 3.3 |
| HR 111 | 6 | 6 | 6 | 6 |
| HR 112 | 2 | 6 | 2 | 6 |
| HR 113 | 3 | — | 3 | — |
| HR 114 | — | — | — | 6 |
| HR 115 | — | 4 ovf-derate | — | 4 ovf-derate |
| HR 116 | — | 4 dischg-start | — | 4 dischg-start |
| HR 117 | — | 4 dischg-start | — | 4 dischg-start |
| HR 118 | — | 5 | — | 5 |
| HR 119 | 5 | 6 | 5 | 6 |
| HR 120 | 6 | 6 | 6 | 6 |
| HR 121 | — | 6 | — | 6 |
| HR 122 | — | 6 | — | 6 |
| HR 123 | — | 6 | — | 6 |
| HR 124 | — | 4 ovf-derate | — | 4 ovf-derate |
| HR 125 | 4 soc-cutoff | 4 soc-cutoff | 4 soc-cutoff | 4 soc-cutoff |
| HR 126 | 6 | 6 | 6 | 6 |
| HR 127 | 6 | 6 | 6 | 6 |
| HR 128 | 6 | 6 | 6 | 6 |
| HR 129 | 6 | 6 | 6 | 6 |
| HR 130 | 6 | 6 | 6 | 6 |
| HR 131 | 6 | 6 | 6 | 6 |
| HR 132 | — | — | — | — |
| HR 133 | 6 | 2.3 | 6 | 2.3 |
| HR 134 | — | 4 uvf-derate | — | 4 uvf-derate |
| HR 135 | — | 4 uvf-derate | — | 4 uvf-derate |
| HR 136 | — | 6 | — | 6 |
| HR 137 | — | — | — | — |
| HR 138 | — | — | — | — |
| HR 139 | — | — | — | — |
| HR 140 | — | — | — | — |
| HR 141 | — | — | — | — |
| HR 142 | — | — | — | — |
| HR 143 | — | — | — | — |
| HR 144 | 5 | 4 float | 5 | 4 float |
| HR 145 | — | — | — | — |
| HR 146 | 6 | — | 6 | — |
| HR 147 | 6 | — | 6 | — |
| HR 148 | 6 | — | 6 | — |
| HR 149 | 6 | — | 6 | — |
| HR 150 | 6 | — | 6 | — |
| HR 151 | 6 | — | 6 | — |
| HR 152 | 6 | — | 6 | — |
| HR 153 | 6 | — | 6 | — |
| HR 154 | 6 | — | 6 | — |
| HR 155 | 6 | — | 6 | — |
| HR 156 | 6 | — | 6 | — |
| HR 157 | 6 | — | 6 | — |
| HR 158 | 4 ac-chg-volt | 4 ac-chg-volt | 4 ac-chg-volt | 4 ac-chg-volt |
| HR 159 | 4 ac-chg-volt | 4 ac-chg-volt | 4 ac-chg-volt | 4 ac-chg-volt |
| HR 160 | 4 ac-chg-soc | 4 ac-chg-soc | 4 ac-chg-soc | 4 ac-chg-soc |
| HR 161 | 4 ac-chg-soc | — | 4 ac-chg-soc | — |
| HR 162 | 4 volt-cutoff | — | 4 volt-cutoff | — |
| HR 163 | — | — | — | — |
| HR 164 | 4 soc-cutoff | — | 4 soc-cutoff | — |
| HR 165 | — | — | — | — |
| HR 166 | — | — | — | — |
| HR 167 | — | — | — | — |
| HR 168 | 6 | — | 6 | — |
| HR 169 | 4 volt-cutoff | 4 volt-cutoff | 4 volt-cutoff | 4 volt-cutoff |
| HR 170 | 6 | 6 | 6 | — |
| HR 171 | — | — | — | — |
| HR 172 | — | — | — | — |
| HR 173 | — | — | — | — |
| HR 174 | — | — | — | — |
| HR 175 | — | — | — | — |
| HR 176 | 5 | 6 | 5 | 6 |
| HR 177 | 5 | 6 | 5 | 6 |
| HR 178 | 6 | — | 6 | — |
| HR 179 | 3 | 3.2 | 3 | 3.2 |
| HR 180 | 6 | 6 | 6 | — |
| HR 181 | — | 4 volt-watt | — | 4 volt-watt |
| HR 182 | — | 4 volt-watt | — | 4 volt-watt |
| HR 183 | — | 6 | — | 6 |
| HR 184 | — | 6 | — | 6 |
| HR 185 | — | 6 | — | 6 |
| HR 186 | — | 6 | — | 6 |
| HR 187 | — | 6 | — | 6 |
| HR 188 | — | 6 | — | 6 |
| HR 189 | — | 6 | — | 6 |
| HR 190 | — | 6 | — | 6 |
| HR 191 | — | 6 | — | 6 |
| HR 192 | — | 6 | — | 6 |
| HR 193 | — | 6 | — | 6 |
| HR 194 | 4 gen-chg-volt | 4 gen-chg-volt | 4 gen-chg-volt | 4 gen-chg-volt |
| HR 195 | 4 gen-chg-volt | 4 gen-chg-volt | 4 gen-chg-volt | 4 gen-chg-volt |
| HR 196 | 4 gen-chg-soc | 4 gen-chg-soc | 4 gen-chg-soc | 4 gen-chg-soc |
| HR 197 | 4 gen-chg-soc | 4 gen-chg-soc | 4 gen-chg-soc | 4 gen-chg-soc |
| HR 198 | 6 | 6 | 6 | 6 |
| HR 199 | — | — | — | — |
| HR 200 | — | — | — | — |
| HR 201 | 6 | 6 | 6 | 6 |
| HR 202 | — | 6 | — | 6 |
| HR 203 | — | 2.2 | — | 2.2 |
| HR 204 | 6 | 2.4 | 6 | 6 |
| HR 205 | — | 2.1 | — | 2.1 |
| HR 206 | — | 5 | — | 5 |
| HR 207 | — | 5 | — | 5 |
| HR 208 | — | 5 | — | 5 |
| HR 209 | — | 6 | — | 6 |
| HR 210 | — | 6 | — | 6 |
| HR 211 | — | 6 | — | 6 |
| HR 212 | — | 6 | — | 6 |
| HR 213 | 4 smart-load-volt | 4 smart-load-volt | 4 smart-load-volt | 4 smart-load-volt |
| HR 214 | 4 smart-load-volt | 4 smart-load-volt | 4 smart-load-volt | 4 smart-load-volt |
| HR 215 | 4 smart-load-soc | 4 smart-load-soc | 4 smart-load-soc | 4 smart-load-soc |
| HR 216 | 4 smart-load-soc | 4 smart-load-soc | 4 smart-load-soc | 4 smart-load-soc |
| HR 217 | 6 | 6 | 6 | 6 |
| HR 218 | — | 5 | — | 5 |
| HR 219 | — | 5 | — | 5 |
| HR 220 | 4 ac-couple-soc | 4 ac-couple-soc | 4 ac-couple-soc | 4 ac-couple-soc |
| HR 221 | 4 ac-couple-soc | 4 ac-couple-soc | 4 ac-couple-soc | 4 ac-couple-soc |
| HR 222 | 4 ac-couple-volt | 4 ac-couple-volt | 4 ac-couple-volt | 4 ac-couple-volt |
| HR 223 | 4 ac-couple-volt | 4 ac-couple-volt | 4 ac-couple-volt | 4 ac-couple-volt |
| HR 224 | — | — | — | — |
| HR 225 | 6 | 6 | 6 | 6 |
| HR 226 | 3 | 6 | 3 | 6 |
| HR 227 | 6 | 6 | 6 | 6 |
| HR 228 | 6 | 6 | 6 | 6 |
| HR 229 | 6 | — | 6 | — |
| HR 230 | — | — | — | — |
| HR 231 | — | — | — | 6 |
| HR 232 | — | 5 | — | 5 |
| HR 233 | — | 3.5 | — | 3.5 |
| HR 234 | 6 | 5 | 6 | 5 |
| HR 235 | — | — | — | — |
| HR 236 | — | 6 | — | 6 |
| HR 237 | 6 | 6 | 6 | 6 |
| HR 238 | — | — | — | 6 |
| HR 239 | — | — | — | 6 |
| HR 240 | — | — | — | 6 |
| HR 241 | — | 3.1 | — | 3.1 |
| HR 242 | — | 6 | — | 6 |
| HR 243 | — | — | — | — |
| HR 244 | — | — | — | — |
| HR 245 | — | — | — | — |
| HR 246 | 6 | — | — | — |
| HR 247 | 6 | — | — | — |
| HR 248 | — | — | — | — |
| HR 249 | — | — | — | — |
| HR 250 | — | — | — | — |
| HR 251 | — | — | — | — |
| HR 252 | — | — | — | 6 |
| HR 253 | 6 | — | 6 | 6 |
| HR 254 | 6 | — | 6 | 6 |
| HR 255 | — | — | — | — |
| HR 256 | 6 | — | 6 | 6 |
| HR 257 | 6 | — | 6 | 6 |
| HR 258 | 6 | — | 6 | 6 |
| HR 259 | 6 | — | 6 | 6 |

## Method and evidence

Tool: [`tools/hr_write_order.py`](../../../tools/hr_write_order.py) (read-only). It drives each
image's own func-06 handler in the emulator: 12000XP `sub_0801f438` → setter `sub_0801f596`,
18kPV `sub_0801c704` (factory defaults loaded, model code 6), 6000XP `sub_08036524`
(settings RAM from a full `tools/seg6k.py` boot). It reads values back through the image's
own HR getter or bank serializer.

1. **Scan** (`scan`): every HR 0-255, about 50 values each, a fresh boot snapshot per write.
   The tool records the settings RAM the handler reads that belongs to *another* register, and
   every other register whose read-back changes. Re-run from other base states, to reach
   branches a cold boot doesn't take: 12000XP/6000XP lead-acid (`PRE=0=…`), parallel
   (`PRE=112=3`), grid selector 1 (`PRE=0=39617`); 18kPV lithium, lead-acid, peak shaving
   (`PRE=179=192`), HR 1 bit 3 (`PRE=1=8`). The serial number (HR 2-6, echoed in the reply)
   and on the 18kPV HR 0/1/19 (read by every write's prologue) are left out as noise.
2. **Confirm**: every candidate pair was re-tested by writing the reference to several values
   and listing the values the dependant then accepts (`seq`). Single-variable tests can hide a
   rule when a third register binds first (HR 159 looked unchecked against HR 158 while HR 158
   couldn't pass 480), so each rule above was confirmed by a multi-step sequence that frees the
   other bound. Bit gates: `bits` and `bitfx`.
3. The 12000XP rules match what the static reads of `sub_0801f596` already gave for HR 105,
   125, 162, 164, 113 and 144 ([discharge-limits](topics/discharge-limits.md), [reactive-power](topics/reactive-power.md),
   [discharge-limits](topics/discharge-limits.md), [parallel](topics/parallel.md),
   [battery-setup](topics/battery-setup.md)), and the black-box verdicts of
   [docs/31 Q11](../../31-factory-quirks.md) (HR 15/105/9/22/113/144) reproduce in this harness.

4. **The in-group order** (pass A high end down, then pass B low end up) was checked on
   60 random consistent start/target pairs per group: 12000XP `soc-cutoff`, `volt-cutoff`,
   `smart-load-volt`; 6000XP `soc-cutoff`, `volt-cutoff`; 18kPV `grid-uv`, `grid-of`,
   `ac-chg-volt`. All 60 were accepted in every group. Plain register-number order had
   4-16 of the 60 refused, depending on the group. One case:
   `tools/hr_write_order.py --model 12k order 125/105+164 125=30,105=50,164=40`.

5. **XR 60:** scanned at the factory defaults and again with HR 1 bit 3 set (same result); HR 0 was 0. Each pair was
   re-tested after moving its partner. For all 18 groups with two or more members, 60 random start/target pairs were
   all accepted in the in-group order; register-number order had up to 22 of 60 refused.

Confidence: **emulated, dynamic** for every rule (the image's own code, driven at the handler
boundary). Not checked on a unit.

## Limits

- **Branches not taken.** The scan sees only the reads and stores of the paths its values and
  base states reach. A rule that depends on a state none of them sets (a running mode, a live
  DSP value, an operating state such as Programming, which refuses HR 0/1 writes) would be
  missed. Tranche 6 means "none found".
- **Live limits.** Some maximums come from runtime state rather than another register: the
  12000XP HR 168/176/177 caps (model-derived block `0x2000d0f0`…`0x2000d0fa`), and the 18kPV
  rated-power caps on HR 66/74/82 (sanitizer `sub_08017d54`). Writing HR 0 (and HR 112) first
  covers the register side. In the short emulated 12000XP boot that block is 0, so there
  HR 176/177 accept only 0.
- **After the handler.** The rule scans read back right after the handler returns.
  [Timing](#timing--when-the-new-values-can-be-read) checks the running firmware afterwards
  and finds no later change. Boot-time sanitizers aren't covered: for example, the 12000XP's
  `sub_08013808` forces HR 21 bit 9 on ([docs/31 Q8](../../31-factory-quirks.md)). So a
  value the handler accepts can still change at the next boot.
- **func `0x10`** (multi-register write) wasn't used. A writer should use func `0x06` per
  register in this order.
- **Registers above 255** (e.g. the 12000XP AFCI mask HR 602, [docs/31 Q20](../../31-factory-quirks.md))
  weren't scanned.
