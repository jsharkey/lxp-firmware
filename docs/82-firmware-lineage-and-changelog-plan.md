# One line or several? And a plan for a complete change log

Two questions. Do the archived versions of a model form one line, or did LuxPower's and EG4's firmware fork? And how would we write a change log that
leaves nothing out? Both parts are done: the comparison with [`tools/lineage.py`](../tools/lineage.py), and [the change log](changelog/README.md)
for all five models. What came out is under [Results](#results).

Marks: ✅ measured or run, 📖 read or taken from file names and release notes, 🟡 a judgment, ⚠️ open.

## Short answers

- **Each model's App is one line** ✅. "EG4" and "LuxPower" aren't separate tracks: both publish picks from the same line, often the same bytes.
  Small side builds exist, for one market or one vendor, and all but one differ from the line in 0 to 8 functions.
- **The 12000XP is where a fork could be starting** ⚠️. EG4's `07` was built on LuxPower's `06` ✅, but LuxPower hasn't published a `07`, so we can't see whether it will
  take EG4's changes over.
- **The five models are separate products.** No two of their Apps share more than 56% of their functions, and the XR 60 at most 13% ✅. Flashing across them isn't a case to plan for.
- **The risk isn't crossing tracks. It is long jumps and mismatched halves.** A server offers only its newest files, so an old unit jumps over many versions at once, and an
  App can end up with a DSP image from another release.
- **So the change log should have one entry per step of the line**, and add steps up for a jump. A log per vendor would mostly repeat itself.

## The lines

### Method

Every App is cut into functions, and each function is hashed with its addresses and structure offsets masked. Then:

- **`new`**: functions that the version before doesn't have, so changed or added.
- **`back`**, the fork test: functions that both neighbors have and this version lacks. On one line, code that went away stays away, so `back` is about 0. A side branch lacks what
  the line changed around it, so it scores higher.

**The test can fail, which was checked:** other products' Apps, put between two real versions, score 5 to 70. The real ones score 0, and 1 twice.

```bash
python3 tools/lineage.py steps       # the numbers below, about 20 s
python3 tools/lineage.py controls    # the check on known side branches
python3 tools/lineage.py families    # the nearest App of every other firmware code
```

### Result

| model | App versions | steps | changed or new functions, all steps | highest `back` | least alike neighbors |
|---|---|---|---|---|---|
| 18kPV | 0A to 2A | 26 | 769 | 1 | 1C to 1E: 0.71 |
| 6000XP | 0A to 15 | 9 | 480 | 0 | 10 to 12: 0.77 |
| 12000XP | 03 to 07 | 4 | 318 | 0 | 04 to 05: 0.80 |
| XR 60 | 06 to 08 | 2 | 157 | 0 | 06 to 07: 0.80 |
| GridBOSS | 11 to 16 | 3 | 97 | 0 | 14 to 16: 0.90 |

**Side builds**, which share their version number with a build on the line or belong to one vendor:

| build | against | differs in |
|---|---|---|
| 18kPV `11` (EG4) | `10`, the same day | 13 functions. LuxPower took them over later ([docs/54](54-luxpower-vs-eg4-firmware.md) §8d) |
| 18kPV `1C` LUMA, 2024-12-31 | `1C` of 2024-07-10 | 8 functions. **A true side branch:** built after `1E`, on the old flash layout |
| 18kPV `1E` V3 (EG4), V4, V6 LUMA | each other | 1 and 2 functions |
| 18kPV `20` V0B, V0C (EG4) | each other | 1 function |
| 18kPV `21`: 2025-04-09, 04-29, 05-21 LUMA | each other | 7 and 2 functions |
| 6000XP `0B`, two builds | each other | 5 functions |
| 6000XP `15`: EG4, LuxPower | each other | 3 bytes, which the masking hides (docs/54 §7) |

### Limits

- `back` can't judge the first and last version of a line, so nothing proves that 12000XP `07` stays on it.
- A side branch with very few changes can score 0. The LUMA `1C` does: its date and flash layout give it away, not the test.
- **The DSP is one line per model too** ✅, now compared by function. The exception, `FAAB-xx04` (2024-04-15), left the 18kPV's line between `19` and `1B`, and is very probably
  another product: it names itself `HAAA`, a 230 V single-phase hybrid of 4.6 to 10 kW 📖. `1B` is an ordinary step of the line.

### A gap this turned up, now closed

The archive has the 18kPV's ordinary App `1C`, as `other/lux1112_EXT2-1Cxx_20240710`. `data/versions/` listed only the later LUMA `1C`, so some LUMA defaults
stood there as changes of the line. Both builds are listed now, and the LUMA build has its own step in the change log.

## How likely is each kind of jump?

Nobody publishes which versions are in use, so the ratings are 🟡 judgments from what the servers offer (2026-12-29) and what owners report.

| jump | how likely | why |
|---|---|---|
| forward, over many versions | **very common** | the public lists hold only the newest files |
| App and DSP from different releases | **common** | some servers list such pairs as current: `sea` has App `27`, DSP `2B` for one chip and `28` for the other; `af` has App `27` with DSP `28` |
| between builds with one version number | common, and invisible | the version registers are the same (docs/69) |
| EG4 unit to a LuxPower release, or back | uncommon | most files are the same anyway. It matters on the 12000XP, where LuxPower offers `06`+`08` and EG4 `05`+`07`, with `07`+`09` released since |
| back to an older version | uncommon | not offered. On the 18kPV, [EG4 says](https://eg4electronics.com/wp-content/uploads/2024/11/ChangeLog-1E1E-Firmware-Benefits-At-A-Glance.pdf) that it isn't possible after `1E1E` |
| to another model's firmware | very unlikely | different code and another list on the server |

**Mismatched halves do harm.** On the 18kPV, one of the DSP's records has another layout from `1E` on, and is read rightly only if App and DSP are both `1E` or later, or both older
(`data/versions/18kpv.yaml`, IR 170 and 174-185, read in the code only 📖).

**The 18kPV has a one-way door at `1E`.** The App moves from `0x0800C800` to `0x08010000` and may fill 512 KB instead of 256 ✅. The archive holds a bridge, `EXT3-CC01`: a new bootloader
at the old App's address, and a complete App at the new one ✅. App `1C` takes the bridge and refuses a plain `1E` file ✅, so the way up is old App, bridge, new App. A unit stopped halfway shows `CC` as its App
version, which would explain [an owner stuck on `fAAB-CC1C`](https://forum.eg4electronics.com/community/inverters/eg4-18kpv-stuck-on-firmware-faab-cc1c) 🟡. Every jump across `1E` needs its own entry in the change log.
Corrected later: EG4's app has two more steps, `EXT2` before the bridge and `EXT4` after it ([docs/92](92-18kpv-1e-crossing-offered.md)).

## The plan

### What exists, and what is missing

docs/69 already covers every **register** on every version: 666 recorded changes. It doesn't cover what the firmware does without a register
showing it: control logic, timing, protection limits, battery protocols, the screen, parallel operation, and most of the DSP.

**"Complete" has to be countable.** Every changed function of every step gets one line in a ledger, with one of these verdicts:

| verdict | meaning |
|---|---|
| `behavior` | something a user, an installer or a client could notice. Becomes a change log entry |
| `internal` | changed, with no visible effect. Says why |
| `same` | only looks changed: compiler, moved data, a neighbor's change |
| `unknown` | read, and not understood. Is published as open, never dropped |

[`tools/changelog_ledger.py`](../tools/changelog_ledger.py) builds the ledger and checks that it is full. A step is done when no function is without a verdict. Changed constants, tables and defaults outside functions are listed the same way.

### Phases

| phase | who | what | done when |
|---|---|---|---|
| 0. Prepare | 1 agent | Ghidra dumps of all images; DSP functions matched; order of the DSP versions; plain `1C` added; one empty ledger per step, functions already paired | every step has its ledger, and the DSP lines are known |
| 1. Pilot | 2 readers, 2 checkers | two steps: 18kPV `10` to `11`, whose answer we know (docs/54), and 6000XP `14` to `15` | the known changes are found; cost per function is known; **the owner reviews the format** |
| 2. Read | 28 lanes, up to 8 at once | the lanes below | every ledger is full |
| 3. Check | 1 fresh agent per lane | gets the claim and the two images, not the reasoning, and tries to disprove it, in the emulator where possible. Also re-reads 10% of `internal` and `same` | each entry is confirmed, corrected or marked unproven |
| 4. Compare with the notes | 1 agent per model | each line of the vendor's notes against our entries | each is `found`, `not found` or `contradicted`; each of ours is `announced` or `silent` |
| 5. Jumps | 1 agent per model | add steps up: from any version to any other; mismatched halves; which stored settings keep, change or lose their meaning | one table per model |

The `silent` list from phase 4 is the answer to what was forgotten.

### Lanes for phase 2

A lane is a run of steps on one processor, so that its reader learns the code once. The number is changed or new App functions.

| model | App lanes | DSP lanes |
|---|---|---|
| 12000XP | `03`-`05` (109), `06` (108), `07` (101) | `03`-`07`, `08`-`09` |
| 18kPV | `0A`-`13` (139), `16`-`1C` (126), `1E` (121), `1E` builds-`21` (90), `23`-`25` (122), `26`-`27` (83), `2A` (88) | `09`-`12`, `16`-`19`, `1B`-`1C` with `04`, `1E`-`22`, `23`-`25`, `26`-`2B` |
| 6000XP | `0A`-`0D` (157), `10` (97), `12` (117), `14`-`15` (109) | `0A`-`0D`, `0E`-`12`, `14`-`15` |
| GridBOSS | all (97) | none |
| XR 60 | all (157) | all |

- That is 16 App lanes and 12 DSP lanes. DSP lanes are resized after phase 0, when their functions can be counted.
- The 18kPV's DSP exists for two chips. Only `Para075` was read. `Para375` was compared with it by tool in 22 pairs, and the log holds for it too.
- **Order:** 12000XP, 18kPV from `1E`, 6000XP, XR 60 and GridBOSS, then the old 18kPV versions. Each wave can be published by itself.

### Keeping parallel agents apart

- The dumps are built once and then only read. Agents share them and don't run Ghidra themselves.
- **A lane writes only its own files**: `docs/wiring/ARM-UART5-dongle/data/changelog/<model>/<cpu>-<from>-<to>.yaml`. Numbered docs, generated pages and
  `data/versions/` belong to one merging agent, since those are where agents have collided before.
- A lane that finds a register change that docs/69 lacks notes it in its own file. The merging agent moves it.
- Decompiled code and the working ledger stay outside every repo. Only facts, in our own words, go into this one.

### An entry

```yaml
- at: 0x11
  cpu: arm
  area: battery            # battery, pv, grid, generator, off-grid, parallel, protection, screen, update, other
  what: "Per-pack data of battery brand 17 is read from CAN."
  before: "The messages were ignored."
  who: "Owners of brand 17 batteries"
  builds: [eg40014]        # only if not every build of the version has it
  notes: silent            # announced, partly, silent, none (the archive has no notes for this version)
  proof: static            # emulated, static, inferred
  evidence: "0802d450, new; called from 0802d790 when the brand is 17"
```

`make dongle-docs` would turn these into one page per model, newest first, with silent changes marked, plus the table of jumps.

### What it won't do

- Nothing is tried on a real unit. The bootloaders inside the inverters and the missing releases (`FAAB-1A`, `1D`, `CEAA-080A` and others) stay unknown. A step over a gap says so.
- Reading finds what changed, not always why. Reasons are given only when the vendor's notes state them.

## Results

| model | steps | changes | silent |
|---|---|---|---|
| 12000XP | 10 | 170 | 138 |
| 6000XP | 16 | 233 | 145 |
| 18kPV | 48 | 781 | 511 |
| GridBOSS | 3 | 44 | 31 |
| XR 60 | 4 | 103 | no notes exist |

- **Two thirds of what we found was never mentioned** in the vendor's notes. The other way round, most of the vendor's lines were found in the code. A few weren't, and a handful are
  contradicted by it, such as the leg protection of the 18kPV's DSP `1B`, which doesn't act before `2B`.
- **Checking paid off.** Fresh agents corrected between a tenth and almost half of the claims in a lane and refuted a few, and found changes that the reader had missed in most lanes.
- **It corrected our own data** in many places. The worst was a fault of our DSP emulator, which had us publish that some mismatched pairs leave an inverter without a battery type.
- **What isn't understood** is in the log as such: 48 changes of the fast control program in the 18kPV's DSP `1E`, for example.
- **Read a second time against rebuilt C.** The DSP entries of the 12000XP and the 18kPV were later compared with C source that compiles to the same machine code. Most held, some were
  corrected and a few added. The App entries have no such source to compare with.
- **Proof has limits.** Nothing was tried on a real unit. Emulated mostly means that one routine or one App was run, not a whole inverter. App and DSP were run together only through
  the frames they exchange, and parallel units only through single messages.

**Cost:** about 115 agents. They wrote 6 million tokens and read 57 million new ones, plus about 1,000 million from cache. The estimate after the pilot, 13 to 23 million, counted each agent's own total,
so the numbers can't be compared directly.

## Pilot results

Two steps, each read by one agent and checked by another. The entries are in [`data/changelog/`](wiring/ARM-UART5-dongle/data/changelog/).

| | 18kPV App `10` to `11` | 6000XP App `14` to `15` |
|---|---|---|
| Items judged | 29 | 74 |
| New, gone, changed or shifted functions | 13 | 57 |
| Entries | 7 | 11 |
| Reader, tokens | 295,000 | 100,000 |
| Checker, tokens | 238,000 | 264,000 |

- **Known changes found:** 8 of 9 register changes, and the brand 17 battery of [docs/54](54-luxpower-vs-eg4-firmware.md). The ninth was our own mistake: HR 177 after a rating change acts the same on `14` and `15`. It is removed from the data.
- **Two more corrections to our data:** nothing was found that fills IR 238 on the 6000XP, and IR 90 stays 0 for brand 17 on the 18kPV.
- **What the checkers changed:** no entry was refuted. They corrected 2 of 17, explained the one `unknown`, and found 5 details that the readers had left out. The checks are worth their cost.
- **Vendor's notes:** on the 6000XP, 2 of 11 entries are announced, 1 partly, and 8 are silent. The archive has no notes for 18kPV `11`. One announced fix, the output interruption when leaving grid bypass, wasn't found in the App. It may be in the DSP, which wasn't read.
- **Not fully blind:** the 6000XP reader saw some lines of our earlier data by accident, among them the name of brand 22 and facts on HR 23, 24, 608 and 609. So the score for that step is an upper limit.
- **Ledger fixes:** 32 false data items are gone, and the diffs show values in place of addresses, which cut them to a ninth and a third. The pilot was read before these fixes.

**Cost of the rest:** the pilot took 897,000 tokens for 70 functions in 2 lanes. Scaled up by lanes or by functions, that is 13 to 23 million tokens for everything. The two steps are too few for a better number, and no DSP lane has been tried, so the first wave should be used to measure again.

**Changes for the next wave:** the brief should forbid every page that states version facts, not only the list used here; checkers should get the shared tools read-only; and each step needs its DSP images at hand, because most open questions end there.

## Decisions (all four agreed as suggested, 2026-12-29)

1. **Scope of the first wave.** Suggested: the 12000XP, App and DSP. It is small, it has the possible fork, and its result can stop or reshape the rest.
2. **How deep on the DSP.** Suggested: all of it, but `unknown` is acceptable there. Leaving it out would save 12 of 28 lanes and lose most changes in power control.
3. **Old 18kPV versions, before `1E`.** Suggested: last. They matter only to units that never took the one-way step.
4. **Where the change log lives.** Suggested: here, as facts in our own words. The vendor's notes stay in the private repo, and we only say `announced` or `silent`.
