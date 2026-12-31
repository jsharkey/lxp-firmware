# What the change logs say about the vendor's release quality

We compared every archived factory version of five models with the one before it: 81 version steps and 1,309 changes ([docs/changelog](changelog/README.md), method in
[docs/82](82-firmware-lineage-and-changelog-plan.md)). This note lists the worst bugs that came in with an update, then asks what the whole set says about releases and testing.

**Short answers**

- **At least 22 changes are almost certainly regressions:** something that worked was broken by an update. 18 were repaired later, after about four months in the middle case. Four are still in the
  newest App we have.
- **Most changes are never mentioned.** Where vendor notes exist, 70 % of the changes are missing from them, including more than half of the repairs listed here.
- **An automated regression test for settings and protections very probably doesn't exist** 🟡. All 22 regressions show up when the App or DSP code is run on a PC, without an inverter.
- **It isn't all bad.** Most changes are real improvements, many bugs do get fixed, and newer versions check settings and updates better.

Marks: ✅ run in an emulator, 📖 read in the code or the notes, 🟡 our judgment. **Nothing here was tried on a real inverter.** Version numbers are hexadecimal.

## The worst regressions

### How sure is "regression"?

Each one below meets both conditions:

1. The version before did it right. The broken version was run ✅, the one before was run or read.
2. It can't sensibly be intended: a later version put it right, or the result contradicts itself, such as a status that reports a relay as closed when it is open.

Changes that might be deliberate are [listed separately](#probably-bugs-but-less-certain).

### Broken, then repaired

The worst first. "Out for" is the time between the first build with the bug and the first one without it, from file or release dates.

| # | model | broken in | what went wrong | repaired in | out for | did the notes mention the repair? |
|---|---|---|---|---|---|---|
| 1 | 6000XP | DSP `0D` | **The neutral bond relay never closes off-grid** (HR 226 bit 4), while IR 532 can show the bond as active. Without the bond, a residual-current device may not trip. | DSP `0E` | 6-7 months | partly |
| 2 | 18kPV | App `1E`-`20` | **Forced discharge ignores its stop voltage** (HR 202), and charge first by voltage (HR 201) never starts. The App keeps only the low byte, so 54.0 V counts as 2.8 V. Control by battery level works. | App `21` | 5 months | partly |
| 3 | 18kPV | DSP `27` | **Output on the grid stays at 200 W** for Australia and New Zealand, even with factory settings, and for anyone who switched the soft start off (HR 21 bit 6). Outside the US also for grid rule 7 (probably Germany, HR 203 = 13), until the first grid loss. | DSP `28` | 2 weeks | no notes archived |
| 4 | XR 60 | App `07` | **A lost battery connection isn't reported** for lithium brands 0, 2, 6, 8 and 18. The inverter goes on with the last battery limits ([Q59](31-factory-quirks.md)). | App `08` | 4 months | no notes archived |
| 5 | 18kPV | App `18`-`1C` | **The battery current limit is multiplied by the number of parallel units** when each has its own lithium battery. Two units with 100 A batteries were each told 140 A, held only by HR 101. | App `1E` | 9 months | yes |
| 6 | 12000XP | DSP `05` | **The fast control loop ignores the battery's discharge limit** on the grid. The limit is calculated, then thrown away. A slower one still works. | DSP `06` | 2 months | no |
| 7 | 18kPV | App `1E` | **The stuck-fan warning (W009) can't come.** It waits for a count of 3000, in a counter that ends at 255. | App `1F` | 2 months | no |
| 8 | GridBOSS | App `14` | **The busbar limit becomes 8000 A.** HR 321 changed from 0.1 A to 1 A steps, but the default stayed 8000 ([Q49](31-factory-quirks.md)). The check it belongs to is off by default. | App `16` | 7 weeks | no |
| 9 | 18kPV | App `1E`-`20` | **The spare copy of the settings can't be read.** It is saved at a new address and looked for at the old one. If the main copy fails, the unit starts with factory settings, grid limits included ([Q69](31-factory-quirks.md)). | App `21` | 5 months | no |
| 10 | 6000XP | App `12` | **The grid input and generator limits (HR 176, 177) go back to maximum at every restart**, on rating codes 1, 6 and 7 ([Q71](31-factory-quirks.md)). | App `14` | 4 months | yes |

Eight smaller ones, also broken and then repaired:

| model | broken in | what went wrong | repaired in | repair in the notes? |
|---|---|---|---|---|
| 18kPV | App `0E` | generators don't charge the battery on two small series of serial numbers | App `10` | no |
| 18kPV | DSP `17` | the power ramp setting (HR 63) lands in another variable and has no effect | DSP `18` | no |
| 18kPV | App `18`-`1C` | the screen can't leave lithium brands 30 and 31 | App `1E` | yes |
| 18kPV | App `1F`-`23` | on units of 13-16 kW, a new export limit (HR 103) takes effect one write late | App `25` | no |
| 18kPV | DSP `1F` | the off-grid power per leg (IR 129, 130) keeps old values on the grid | DSP `20` | no |
| 18kPV | App `25` | wrong battery capacity (IR 97) for lithium brand 22 | App `26` | no |
| 6000XP | App `0B`, `0C` | battery pack data from IR 5000 on have bytes in the wrong place | App `0D` | no |
| XR 60 | App `07` | IR 77 bit 1 no longer shows power from AC-coupled solar | App `08` | no notes archived |

Number 6, and App `06`'s refusal to start a generator while Smart Load or AC couple is on, run as tests on the versions around them: `make test-regressions`
([docs/87](87-test-benches.md#regressions)).

### Still in the newest App we have

| model | since | what goes wrong | until it is repaired |
|---|---|---|---|
| 18kPV | App `20` | **One Modbus write to a register from 40718 to 41190 puts the inverter in standby and clears HR 179**, even when the answer is an error. It takes function 0x06. `1F` refuses the write. | don't write there, and don't scan with writes; reading is safe |
| 12000XP | App `07` | **Any accepted Modbus write to HR 179 switches PV arc detection off**, and Modbus can't switch it on again. | switch it on again on the screen after such a write |
| XR 60 | App `08` | **A lost external meter isn't reported.** The App clears the warning again on every pass. | watch the meter values, not the warning |
| 12000XP | App `07` | **A new system charge limit (HR 227, 228) is lost at the next restart**, until an older setting has been changed once. | change any older setting too, then check after a restart |

`07` is App `ceaa-07` of February 2026, `08` is `FCAA-08` of November 2026, and the newest 18kPV App is `2A` of October 2026.

### Probably bugs, but less certain

- **18kPV App `1E` and later, behind a GridBOSS:** a generator run opens the grid limits to 45 and 65 Hz, and nothing restores them ([Q53](31-factory-quirks.md)). The wide limits look intended, the missing way back doesn't.
- **18kPV App `1F` to `26`, non-US units:** choosing China as grid standard loads the UK's G99 limits. It looks like a clash with a new US standard that got the same number.
- **18kPV App `23` to `27`:** the main breaker limit (HR 252) goes to 5000 A at every start. It could be a deliberate way to switch the limit off.
- **18kPV DSP `25` and `26`:** a raised export limit creeps up, or never rises with a very low HR 63. The ramp may be intended, the standstill hardly.
- **18kPV App `27`:** the PV arc board is no longer asked. App `2A` asks it again, so it may have been left out by mistake or on purpose.

### New features that shipped without working

These aren't regressions, but they say as much about testing:

- **18kPV, voltage check of each 120 V leg:** the notes announced it for DSP `1B`. A reversed condition kept it off until `2B`, more than two years later. It ran only in the factory's test modes, **so a test in
  those modes would have passed** ✅.
- **HR 228, charge limit by voltage:** it kept only the low byte on the 6000XP (App `0D` to `10`) and on the 12000XP before `07`. The same mistake is in two products ([Q48](31-factory-quirks.md)).
- **18kPV, PV arc detection:** App `25` and `26` ask the arc board for data, but an arc raises no fault or warning in the App.
- **18kPV, lithium brands 30 and 31:** with brand 30, the estimated battery level never rose while charging when the feature came in App `18`.

## What the numbers say about releases

### Most changes aren't announced

1,145 of the changes are in steps with vendor notes in our archive:

| in the notes | changes | share |
|---|---|---|
| not at all | 806 | 70 % |
| partly | 114 | 10 % |
| yes | 225 | 20 % |

| area | changes | not mentioned |
|---|---|---|
| Modbus | 153 | 90 % |
| protection | 79 | 80 % |
| grid | 193 | 77 % |
| battery | 205 | 60 % |
| generator | 89 | 42 % |

- **Features get announced, protections don't.** Many silent changes are internal and no owner would miss them. Silent changes to trip levels, delays and defaults are another matter: installers set
  units up by them.
- **Repairs are often silent too.** Of the 18 repaired regressions, the notes mention 3 clearly and 2 partly, and leave out 10. For the other 3 we have no notes. An owner of
  an affected unit can't learn that it was affected.
- **What the notes do say is mostly true.** Most lines that we could check were found in the code, some only in part. About one in ten wasn't found, and a few are contradicted by the code.

### Other habits

- **One line of versions per model** ✅. EG4, LuxPower and the regional brands get builds from the same line, with very few side branches. That is a good sign: fixes don't get lost between brands.
- **Version numbers aren't unique.** 18kPV App `1E`, `20` and `21`, and 6000XP App `0B`, each exist in builds that behave differently or differ in code under one number
  ([docs/69](69-registers-by-firmware.md)). A bug report with only the version number is ambiguous. From 18kPV App `17` on, HR 200 also gives a build number.
- **App and DSP must match, but nothing enforces it.** A wrong pair on the 12000XP can stay in standby, or run a lithium battery as lead-acid. The changelog pages list the pairs that fit.
- **Big releases carry the most risk.** 18kPV App `1E` moved the App to a new place in the chip and holds 43 changes, the most of any step. It brought three of the ten worst regressions.
- **Updates change settings without saying so.** Some reset stored values, others change what a stored number means. The GridBOSS busbar limit did the second.

## Are there automated tests?

**Judgment** 🟡: a test suite that runs before each release and covers settings, protections and Modbus is very unlikely. If we had to give a number, below 10 %. We only see the finished
firmware, not how the vendor works, so this can't be proved.
A closer look at one CPU, the 12000XP's DSP, comes to the same result: [docs/90](90-dsp-development-practices.md).

### Why we think so

- **Simple tests would have caught them.** Every one of the 22 regressions was reproduced by running single routines or one App in an emulator ✅. The table shows which test fits.
- **The same kinds of mistake come back** in different years and products: values cut to one byte, counters too small for their limit, reversed conditions, swapped bytes, and warnings that are
  cleared too early or never.
- **Repairs come late.** With an automatic check, a bug is found before the release. Here the middle case took about four months, which fits reports from the field or a chance find.
- **Test leftovers shipped.** 18kPV App `20` answers with a made-up test name and serial number in its SunSpec registers.

| test | would have caught |
|---|---|
| write a setting, read it back, restart, read it again | 12000XP arc detection and charge limits, 6000XP HR 176 and 177, HR 228 on two models |
| change a setting, check what the DSP receives or does with it | 18kPV stop voltages, HR 63, late export limit, parallel current limit, generators at 0 % |
| make each warning happen, check that it comes and stays | stuck fan, lost battery and lost meter on the XR 60 |
| run each protection just inside and outside its limit | the 120 V leg check, 12000XP discharge limit |
| run every grid standard once from start to full power | the 200 W limit in Australia and New Zealand, probably the China mix-up |
| load the old version's settings into the new one | GridBOSS busbar limit |
| damage the main copy of the settings, then start | the spare copy |
| compare status bits with the outputs they describe | 6000XP neutral bond relay |

### What speaks against it

- **We count only the misses.** Bugs that a test caught before release never reach us. 22 certain regressions in 1,309 changes is under 2 %, although there are surely more that we couldn't
  prove.
- **There is testing of some kind.** The firmware has factory test modes, a relay self-test, and since 18kPV App `2A` a guided self-test. Those check the hardware, or one unit, not whether a
  new version still does what the old one did.
- **Certification** needs grid protection tests on real units. Those are usually done by hand, for a few versions and standards. We don't know which versions were certified.
- **The worst grid bug was repaired in two weeks**, so somebody does react quickly.

### Signs of improvement

- Build numbers, and format numbers in the messages between App and DSP.
- Settings are checked against each other more strictly in 18kPV App `2A`.
- Signed updates in GridBOSS App `16` and newer 18kPV Apps, though unsigned files still work.
- Several repairs protect old units, such as the one-time reset of the GridBOSS busbar limit.

Even so, three of the four open regressions came in 2026, and so did the 200 W limit and the XR 60's lost battery. We see no clear drop in regressions.

## What this means for owners

- **Don't update just because there is a new version.** Look it up in [docs/changelog](changelog/README.md) first, and wait a few weeks if nothing in it matters to you.
- **Update App and DSP together**, as a pair that fits.
- **Save your settings before an update and compare them afterwards**, again after one restart.
- **After an update, check what protects you:** battery limits, grid limits, neutral bond, and that a pulled meter or battery cable gives a warning.
- **Report the build as well as the version number**, with the file name if you know it.

For our own firmware, the test table above is a ready list of what a parity test should cover.

## Limits

- **No real unit was used.** Most runs cover one routine or one App, with the rest of the inverter simulated. Another part of the real system may soften a bug, or make it worse.
- **"Not mentioned" depends on our archive.** Notes may exist that we don't have. A person judged none of the matches; agents did, with a second agent as check.
- **We make mistakes as well.** The checks corrected many first claims, and we have had to withdraw published ones ([docs/82](82-firmware-lineage-and-changelog-plan.md)).
- **The list isn't complete.** Changes we didn't understand, and bugs as old as the oldest archived version, aren't in it.
- **Dates** come from file names and release lists. "Out for" says nothing about how many units ran a version.
