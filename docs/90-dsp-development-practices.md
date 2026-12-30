# How the vendor develops the 12000XP's DSP firmware

We analysed the seven archived DSP versions of the 12000XP, `CEAA-xx03` to `CEAA-xx09` (November 2024 to January 2026), and compared each with the one before it, function by function.
[docs/84](84-firmware-release-quality.md) judges the releases of all models. This note asks how the changes are made: how big they are, whether parts get rewritten, and whether tests cover them.

**Short answers**

- **Small edits in place are the rule.** Half of the changed functions differ in only one or two statements, and 62 % in a tenth of the function or less.
- **Rewrites are rare.** In 9 of 233 cases more than half of a function changed. We saw no larger part of the firmware replaced.
- **But releases have grown.** `04` changed 6 functions, `09` changed 91, and `09` switched on compiler optimisation at the same time.
- **Automated tests of the changed code are very unlikely** 🟡, below 10 % in our judgment. Tuning and checking by hand on a running unit is very likely.

Marks: ✅ run in an emulator, 📖 read (static analysis), 🟡 our judgment. **Nothing here was tried on a real inverter.** Version numbers are hexadecimal.

## How big are the changes?

About 460 functions are the vendor's own; TI's library code isn't counted. 📖

| version | file date | functions changed | new | removed | share of all logic touched |
|---|---|---|---|---|---|
| `04` | 2024-12-04 | 6 (1 %) | 1 | 0 | 0.1 % |
| `05` | 2024-12-19 | 17 (4 %) | 0 | 0 | 0.9 % |
| `06` | 2025-02-21 | 10 (2 %) | 0 | 0 | 0.2 % |
| `07` | 2025-03-25 | 51 (11 %) | 3 | 0 | 1.7 % |
| `08` | 2026-01-28 | 58 (13 %) | 0 | 3 | 2.6 % |
| `09` | 2026-01-13 | 91 (20 %) | 2 | 1 | 4.4 % |

`08` carries a later date than `09`, so the two were probably maintained side by side for a while 🟡.

That makes 233 changed functions over six steps:

| what | functions | share |
|---|---|---|
| one statement differs | 80 | 34 % |
| at most five differ | 168 | 72 % |
| more than twenty differ | 16 | 7 % |
| changed in one place only | 131 | 56 % |
| only numbers changed (limits, gains, delays, version numbers) | 57 | 24 % |
| more than half of the function changed | 9 | 4 % |

- **45 of the 233 are one edit repeated:** the version number in two places each time, a new message format number in 13 functions that store settings (`07` and again `09`), one flag cleared
  in the 7 functions that enter a state. Without these the typical edit is three or four statements.
- **310 of the 460 functions in `03` never changed,** two thirds.
- **The work concentrates on a few places:** power and current limits, the fast control loops, protection, and the switching of parallel units. The function that sets the battery current limits changed
  in five of six steps.

So "tiny one-off changes" fits `04` and `06`. The later versions are many small changes delivered together, with a few real features among them, such as the bus balance loop in `07` and the
recovery margins in `09`.

## How likely is a rewrite?

A given function had about an 8 % chance of being changed in a release, and about 0.3 % of being mostly rewritten. The clearest cases:

| in | what was rewritten | address before → after |
|---|---|---|
| `07` | choice of ratings and limits by power class | `0x9bd00` → `0x9becb` |
| `08` | reception of bytes from the ARM, now a stricter check of each header byte | `0x91771` → `0x91641` |
| `09` | charge current reported to the ARM | `0x9ba04` → `0x9ab59` |
| `09` | check of the sensor offsets, now one result per sensor | `0x99c9e` → `0x9828b` |

**Tidying up happens, but seldom.** `08` replaced five copies of the decision whether to test the PV insulation by one, and gave every place that records a state decision its own trace code; before, some shared one.
More often old structure stays and gets another condition. The removal of the charging pause for new PV took two releases: `08` dropped the code that sets its two flags, and `09` the checks that still asked for them.

**Copies are common.** PV1 and PV2, grid and generator, and the 13 functions that store settings are near-duplicates. Where we checked, a change was made in all copies, which speaks for care or for shared
building blocks that the finished firmware doesn't show. Mistakes inside one copy lasted long, as the next section shows.

### Trying, then going back

Six changes were later reversed or replaced, which looks like tuning from experience with released units 🟡:

| change | then |
|---|---|
| `05` raises the gain of the PV current loops from 70 to 100 | `06` sets it back to 70 |
| `05` lowers the off-grid battery power cap from 26 to 20 kW | `07` allows 26 kW again |
| `05` repairs the charging pause when PV appears | `08` and `09` remove it |
| `05` uses another bus voltage for the output of parallel units | `08` goes back |
| `07` clears the "all settings received" state when a group is missing | `08` keeps it once reached, as before `07` |
| `07` adds temperature limits for one power class | `08` replaces them by new limits for all |

## Are the changes tested?

**An automated test that covers a given change: below 10 %** 🟡. Tests would not be part of the finished firmware, so finding none proves nothing. Our reason is the kind of bug that got through:

| bug | in | repaired in | the smallest test that shows it | proof |
|---|---|---|---|---|
| The charging pause for new PV reads two memories that nothing ever writes. `0x99539` | `03`-`04` | `05` | PV appears while its converter already runs | 📖 |
| The battery's discharge limit is calculated, then thrown away. `0x96e2d` | `05` | `06` | set a limit, read the result | ✅ |
| At 60 Hz one change from off-grid to bypass waits for a moment that never comes. `0x92984` | `03`-`05` | `06` | run it at 50 and at 60 Hz | ✅ |
| A service text command that doesn't start with the expected letter is waited for without end. `0x9dbff` | `03`-`06` | `07` | send a wrong letter | 📖 |
| With PV stopped, PV1's current limit is cleared twice and PV2's never. `0x9e0c4` | `03`-`07` | `08` | stop PV, read both limits | 📖 |
| The lower limit of the PV tracker overflows 16 bits above about 8 V. `0x96da4` | `03`-`07` | `08` | any normal PV voltage | ✅ |
| With only the second AC leg present, its voltage is never used ([Q140](31-factory-quirks.md)). `0x9c178` | `03`-`09` | open | run it with each leg alone | ✅ |

- **Four more open ones** turned up later: [Q141 to Q144](31-factory-quirks.md).
- **All seven are plain logic.** Each needs a few input values and a PC, and no inverter.
- **Six were already in our oldest version** and stayed for two to seven releases. Only the second is a regression that we can date.
- **The last one was missed at close range.** `09` corrected the calculation for the first leg, in the line above the condition that can never be true, in both the grid and the generator copy. Neither a review nor a
  test of the second leg seems to have taken place 🟡.
- **`09` mixed risks.** About 20 parts of the program were compiled with optimisation for the first time, in the release with the most changes. If timing or behaviour changes, the cause is hard to tell apart.

### What they do use

The firmware is well equipped for work by hand, and that part grew: 📖

- **Values can be changed while it runs,** by text commands on a service port. Commands that do something went from 39 to 47 in `09`, most of the new ones for loop gains.
- **A recorder with four channels** for signals inside the control loop.
- **Diagnosis words** that the ARM can read: we see 5 being filled in `08` and 43 in `09` ([docs/73](73-dsp-debug-table.md)).
- **Trace codes** that say why the state machine did what it did.
- **A factory test mode, and self-checks** of relays, PV insulation and sensor offsets. They check the unit, not the program.

This suits an engineer who tunes on a bench or looks into reports from the field. It finds loops that oscillate. It doesn't find the rare branch, such as one leg missing or a string that is switched off.

### What speaks for them

- Among about 80 changes in the [change log](changelog/12000xp.md) for this DSP we are almost certain of **one** regression, repaired two months later.
- Most repairs are right the first time, and constants used in many places were changed in all of them.
- The checks added over time (header bytes, message format numbers, limits by power class) make the firmware stricter.

## What to expect from the next version

🟡 Our guess, for planning:

| | likely |
|---|---|
| most of the code unchanged, edits of a few statements | almost certain |
| changes to the battery and power limits | very likely |
| a gain, threshold or delay changed without a word in the notes | very likely: 67 of the 79 logged DSP changes aren't in the notes |
| an earlier change adjusted or taken back | likely |
| a whole part rewritten | unlikely |

**For our own work:** compare every version, however small, since single numbers matter. When one of two twin functions changes, read the other. Run each changed condition with every leg, string, frequency and power class,
as that is where the bugs were. The [regression tests](87-test-benches.md#regressions) are the place for it.

## Limits

- **We see releases, not daily work.** Each step may hold many edits, made and undone. Change notes, reviews and tests at the vendor are invisible to us.
- **One model's DSP only.** The ARM firmware and other models may be made differently.
- **We can't tell how many people work on it.** The style is even, which fits one person or a small team, but proves neither.
- **Counts are approximate.** A few of the smallest differences, mostly in `09` because of the optimisation, may come from our way of comparing. The purpose of a change is our reading.
- **Bugs we didn't notice aren't listed,** nor are bugs that the vendor caught before a release.
