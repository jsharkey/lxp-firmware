# Firmware families and the rated-power code

One ARM "com" firmware image serves a whole hardware family. Which unit it
behaves as — and even the family letters it reports in HR 7-8 — is picked at
boot from the **power-rating code**, not baked into the image. This is why a
single `FAAB` download reports itself as `EAAB` on some units and `FAAB` on
others, and why the published matrix should key research by *family + build +
rating code* rather than by marketing model name.

See also: [identity.md](wiring/ARM-UART5-dongle/topics/identity.md) (HR 0 b5-7
`PowerRatingCode`, HR 7-8 `FWCode`), [schedules.md](wiring/ARM-UART5-dongle/topics/schedules.md)
(the HR 66/74/82 caps), and `tools/rating_sweep.py`, which reproduces every
FAAB table below.

## Where the rating code lives, and when it takes effect

- **Source bits.** The code is HR 0 bits 5-7 (`PowerRatingCode`). From build
  `FAAB-1E` onward HR 1 bit 8 is read as a **4th bit**, so codes 8-15 exist on
  newer builds — the same 4-bit scheme already documented for the XR 60.
- **Stored as a settings byte**, not as the live HR 0: the top 3 bits of the
  settings byte (`0x200088ec` on 1B, `0x2000dbf8` on 2A) plus bit 0 of that
  byte + 3 for the 4th bit.
- **Derived at boot only.** The settings sanitizer (`sub_08017d54` on 1B,
  `sub_0801ed18` on 2A) reads the code once and writes out the family letter,
  the rated-power words, and the HR 66/74/82 caps. Writing HR 0 over Modbus —
  func-06 or func-0x10 — updates the stored code but does **not** change the
  reported letter or the caps until the sanitizer runs again (confirmed by
  emulating a write and reading the letter/caps back: both unchanged until the
  sanitizer is called). So a rating change is a reboot-to-take-effect change.

## "Flash FAAB, read back EAAB" — the letter is runtime-derived

The first character of the HR 7-8 family string (`E` vs `F`) is **chosen from
the rating code at boot**, written to the family-letter byte (`0x20000044` on
1B, `0x20000114` on 2A) by the same sanitizer. It is not a clean kW threshold —
each code maps to a letter in the sanitizer's branch table:

- On every build, codes **3** (11.4 kW) and **6** (12.0 kW) → `F`; the other
  original codes (incl. the 8 kW 12kPV, code 2) → `E`.
- The extended FlexBOSS-class codes are mostly `F` (see the per-build tables).

So `EAAB` and `FAAB` are **one family**. Software that identifies a unit must
treat them as equivalent and read the rating code for the actual size, rather
than branching on the letter. (EG4's own guidance matches this: the 18kPV
firmware is listed as compatible with the 12kPV and both FlexBOSS models, and
owners report a freshly-flashed `FAAB` showing `EAAB` on 12kPV hardware.)

## FAAB rated-power table, per build (emulated)

Reproduce with `python3 tools/rating_sweep.py`. Columns: rating code → reported
letter, rated output, and the cap it places on HR 66/74/82 (AC-charge /
PV-charge / forced-discharge power), in kW.

**Original 3-bit codes (identical on every build 1B → 2A):**

| code | letter | rated / cap kW | likely unit |
|---|---|---|---|
| 0 | E | 5 | — |
| 1 | E | 7.6 | — |
| 2 | E | 8 | **12kPV** |
| 3 | F | 11.4 | — |
| 4 | E | 10 | — |
| 5 | E | 9.6 | — |
| 6 | F | 12 | **18kPV** |
| 7 | E | 7 | — |

**Extended 4-bit codes 8-15 — defined progressively across builds:**

| code | 1B (May'24) | 1E (Dec'24) | 27 (Mar'26) | 2A (Oct'26) |
|---|---|---|---|---|
| 8 | — | F 12 | F 12 | F 12 |
| 9 | — | (E 10)* | F 10 | F 10 |
| 10 | — | (E 10)* | F 12 | F 12 |
| 11 | — | (E 10)* | F 12 | F 12 |
| 12 | — | (E 10)* | (E 10)* | F 10 |
| 13 | — | (E 10)* | (E 10)* | F 12 |
| 14 | — | (E 10)* | (E 10)* | E 6 |
| 15 | — | (E 10)* | (E 10)* | F 12 |

`—` the 4th bit isn't read (3-bit code only). `(E 10)*` the code isn't yet
defined and folds to a default 10 kW / `E`. A value is a *defined* FlexBOSS-class
rating only once it stops folding: code 8 (FlexBOSS21, 12 kW output cap applied
even though the unit exports 16 kW) appears in 1E; codes 9-11 become distinct in
27; 12-15 fill in by 2A. These extended slots are the **hidden rating meanings**
— they are real and reachable, and their meaning depends on the build.

Caveat: the kW shown is the ARM's derived rated/cap word. It does not prove what
the DSP or the hardware does at that code, and none of this is checked on a real
unit. Treat a code's "unit" column as inference from the kW value and EG4's
model names, not a confirmed identity.

## What actually depends on the rating

Across a full 256-register sweep under every code (2A), only a few settings
move with the rating:

- **HR 66 / 74 / 82** (AC-charge, PV-charge, forced-discharge power caps) — the
  main effect, the table above. See schedules.md for the 1B window details.
- **HR 101 / 102** (battery current) — on **1B only**, the sanitizer scales a
  per-rating current limit into these (e.g. ~250 A at 12 kW, less at smaller
  sizes). **Later FAAB builds dropped this clamp**: 2A accepts the full
  0-4000 range at every code, so the firmware no longer protects battery current
  by rating.
- **An extra US-version condition** (an HR 19 field; the sanitizer's US/volt-class
  flag) trims the HR 66 cap to ~90 % (e.g. 12.0 → ~10.8 kW). This needs a real
  reading to confirm which units set it.

Everything else (schedules, SOC limits, grid settings) had the same accepted
range at every rating code.

## CEAA (12000XP / SNA-US family) — different mechanism

`ceaa-07xx` is a separate family; the rating code does **not** drive an `E`/`F`
letter there (it reports `ceaa`). Rating defaults were traced via
`sub_08012944` and its rating words (`0x2000d0e4` + 8 / + 0xa) on image
`ceaa-07xx_vE_260214.bin`:

- Per-size defaults for HR 101/102 and the top of HR 168/198 (AC- and
  generator-charge current): 7.5 kW → 180 A, 10 kW → 230 A, 12/12.6/15 kW →
  250 A, 14 kW → 270 A.
- **Correction (2026-12):** this page said that the firmware accepts the same HR 101/102
  range at every size. That holds up to App 0x06 (250 A). On 0x07 the limit follows the
  rating too, once the periodic recalculation has run: a 7.5 kW unit refuses more than
  180 A ([docs/78](78-setting-dependencies.md)).
- HR 168/198 have an apparent overflow that lets very large values through
  (e.g. ~6554-6803 on a 12 kW unit).

CEAA is not yet wired into `tools/rating_sweep.py` (its sanitizer and rating
words differ); the numbers above are from the earlier `ceaa-07` trace this
session and should be re-derived before being relied on.

## Bottom line for the lxp-firmware / lxp-esphome pivot

- Identify a unit by **family + build + rating code**, treating `EAAB`/`FAAB`
  (and `eAAB`/`fAAB`) as one family.
- A valid-range table must be keyed on all three, plus the US-version flag, and
  must be enforced at write time — the firmware can't be trusted to refuse a bad
  value (2A battery current, CEAA HR 168/198 overflow).
- Extended codes mean "wider model support" arrives by *build*, so a family's
  range table is build-dependent, not fixed.

## Provenance

Emulated with the Unicorn harness (`tools/arm_sim.py`) on the factory images in
`reference/` (gitignored): `FAAB-1Bxx_20240528_App.bin`,
`FAAB-1Exx_20241217_V4_App.bin`, `FAAB-27xx_20260330_App.bin`,
`FAAB-2Axx_20261012_App.bin`, `ceaa-07xx_vE_260214.bin`. Rating tables are
reproducible with `tools/rating_sweep.py`. Addresses were found with
`tools/ramxref.py`. No proprietary bytes are reproduced here — only derived
facts and cited addresses. None of this is confirmed on real hardware.
