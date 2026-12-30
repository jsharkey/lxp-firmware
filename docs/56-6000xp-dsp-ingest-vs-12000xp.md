# 56 — 6000XP vs 12000XP: where the ARM's input-register data comes in (the DSP `0x49` ingest)

> **Question (owner, 2026-12).** Several 6000XP input registers are rated **low** ("Modbus PDF only")
> even though the 12000XP serves the same registers with high or very high confidence. Does the
> 6000XP's ARM take that data from the DSP the same way the 12000XP's does? If so, can it count
> as tracing those registers on the 6000XP?
>
> **Short answer.** Yes, the ARM code is the same. On both images the IRs come in on **ARM USART2** in the DSP's
> `0x49`/type-1 frame ([docs/52](52-parallel-operation.md) §8), through the same chain
> of functions. The **tag parser decodes the same frame layout**: for every IR the 6000XP serves from
> that frame except IR 65/66 (swapped) and IR 105 (6000XP only), the same tag and frame offset land in
> the RAM the same IR getter case reads. The ARM-computed registers (powers, energy counters) are
> computed by matching functions from matching inputs, except PV.
> **Ratings (updated 2026-12).** The owner adopted two lift rules on the strength of this trace
> ([provenance.md › 6000XP lift rules](wiring/ARM-UART5-dongle/provenance.md#6000xp-lift-rules-owner-decision-2026-12)).
> Rule A carries the 12000XP's rating over where both ARMs provably feed a register the same way;
> rule B treats a line value as displayed when its two per-leg values are. §4 has the results:
> 52 6000XP rows lifted, and the rows that failed or weren't exercised, with the reason for each.

Images: `ceaa-07xx_vE_260214.bin` (12000XP, md5 `fc5b44bd…`) and `ccaa-xx12xx_comm_250806.bin`
(6000XP, md5 `b7935ab7…`), both App @`0x08005000` ([reference/README](../reference/README.md)).
Every address is tagged by image; **no address transfers between them**. Static = capstone sweep;
dynamic = Unicorn run of the named function on its own image.

## 1. The receive chain, stage by stage

The 6000XP stage was found by its RAM role (the bank writers, `tools/tag49_map.py`, callers) and then
checked against the 12000XP by **normalised instruction-sequence similarity** (`difflib` ratio over
the mnemonic stream of each function, every 6000XP function against every 12000XP one of similar
length; 1.00 = identical opcode sequence).

| stage | 12000XP `ceaa-07xx` | 6000XP `ccaa-xx12xx` | similarity | evidence |
|---|---|---|---|---|
| USART2 IRQ (vector 54) | `0x0801bddc` → `sub_0801bd34` | `0x0801d06c` → `sub_0801cfc4` | 0.92 | vector tables; both load `0x40004400` (USART2) |
| frame assembler (SOF `0x49`) | `sub_0801bb0e`, `sub_0801bbe0` | `sub_0801cd9e`, `sub_0801ce70` | **1.00**, **1.00** | `cmp #0x49` at 6k `0x0801cdcc`/`0x0801ce24` |
| frame buffer | `0x2000af60` | `0x20004af0` | — | literal in the ISR pool (6k `0x0801d058`) and the tag parser |
| distributor (header) | `sub_0802677a` (bl from `0x080275c6`) | `sub_0802098a` (bl from `0x080219a2`) | 0.76 | both gate on a frame-trust counter ≥ `0x54` (12k `0x2000da3e`, 6k `0x20007342`) |
| tag parser (`frame[+0x14]`) | `sub_08025ab8` (bl from `0x08026804`) | `sub_0801fec4` (bl from `0x08020a24`) | 0.67 | §2; the lower ratio is the tags that differ |
| third bank writer | `sub_080243c0` | `sub_0801e7a0` | 0.99 | 6 bank stores each |
| telemetry bank | `0x2000ce5c` (22 literal refs) | `0x20006a78` (25 literal refs) | — | 85 / 74 tag-parser stores into it |
| power calculation | `sub_08018d44` | `sub_08011dd8` | 0.92 | §3 |
| energy integrator (holds the `0x36EE81` quantum) | `sub_080365b0` | `sub_0801c158` | 0.94 | §3, §4 |
| energy-struct writer with a start-up gate (battery/PV voltage) | `sub_08035fe2` | `sub_0801bb78` | 0.92 | §3. ⚠️ First listed as "the accumulator"; corrected in §4 |
| IR getter | `sub_0801deec` | `sub_08035088` | 0.91 | `tools/reg_ram_trace.py` |

The 12000XP chain itself is from [docs/33](33-usart2-telemetry-bank.md) §1 and docs/52 §8 (where
the frame on USART2 was shown to be the DSP's SCI-B frame). Not re-run here: the end-to-end wire
test of the 6000XP chain (`test_usart2_frame_reaches_modbus` is written against 12000XP addresses).
So for the 6000XP the ISR → assembler → distributor links are **static** (vector, literal pool,
`bl` callers) and the parser is **dynamic** (§2).

## 2. The tag parser decodes the same frame on both

`tools/tag49_map.py` runs each image's tag parser in Unicorn on a **marker frame** (frame byte k = k,
selector `frame[+0x14]` = the tag under test, `r0 = 0x14` as the distributors pass it). It records the
last store to each RAM address with its width and decodes it back to the frame field it came from (a
BE16 at frame offset k is stored as bytes `k+1, k`). With each image's
`reg_ram_trace.py ir 0 240 --csv` dump, it names the IR served from each destination:

```bash
python3 tools/reg_ram_trace.py ir 0 240 --csv > ir12k.csv
LXP_FACTORY_IMAGE=reference/ccaa-xx12xx_comm_250806.bin python3 tools/reg_ram_trace.py ir 0 240 --csv > ir6k.csv
python3 tools/tag49_map.py --ir12k ir12k.csv --ir6k ir6k.csv
```

Result for the fields an IR is served from (BE16 unless noted; the 12k bank offsets agree with
[docs/33](33-usart2-telemetry-bank.md) §1a):

| tag | frame off | 12000XP RAM | 6000XP RAM | IR (both) | 6000XP rating before |
|---|---|---|---|---|---|
| hdr | +0x04 u8 | bank `+0x00` | bank `+0x00` | IR 0 (via the classifier) | high, LCD traced |
| hdr | +0x05 BE32 / +0x09 BE32 | bank `+0xd0` / `+0xd4` | bank `+0xb0` / `+0xb4` | IR 60-63 (via the classifier `sub_0801a678` / 6k `sub_08013674`, which writes 6k `0x20006bcc/d0`) | high, LCD traced |
| 0 | +0x24 | `0x2000cf12` | `0x20006b0e` | IR 14 | low |
| 1 | +0x15 | `0x2000ce66` | `0x20006a80` | IR 107 | low |
| 1 | +0x1b / +0x1d | `0x2000ce6a` / `ce6c` | `0x20006a84` / `6a86` | IR 38 / 39 | low |
| 1 | +0x25 | `0x2000ce6e` | `0x20006a88` | IR 120 | low |
| 2 | +0x15 u8 | `0x2000cf34` | `0x20006b30` | IR 21 high byte | low |
| 2 | +0x17 | `0x2000ce7c` | `0x20006a98` | IR 12 | low |
| 2 | +0x19 | `0x2000ceba` | `0x20006ac4` | IR 15 | **very high, LCD traced** |
| 2 | +0x1b | `0x2000ce7e` | `0x20006a9a` | IR 20 | low |
| 2 | +0x1d | `0x2000cebc` | `0x20006ac6` | IR 23 | **very high, LCD traced** |
| 2 | +0x21 | `0x2000ce80` | `0x20006a9c` | IR 18 | low |
| 2 | +0x23 | `0x2000ce84` | `0x20006aa0` | IR 13, IR 121 | medium |
| 2 | +0x25 | `0x2000cebe` | `0x20006ac8` | IR 122 | **very high, LCD traced** |
| 4 | +0x1b | `0x2000bb6a` | `0x20005a5e` | IR 22 | low |
| 4 | +0x1d BE32 / +0x21 BE32 | `0x2000cf18` / `cf14` | `0x20006b14` / `6b10` | IR 90/91, 92/93 | low |
| 4 | +0x27 | `0x2000cf24` | `0x20006b22` | IR 6 | low |
| 5 | +0x18 u8 | `0x2000cf37` | `0x20006b33` | IR 21 low byte | low |
| 5 | +0x19 u8 | `0x2000db49` | `0x20007469` | IR 124 | low |
| 5 | +0x1b u8 | `0x2000bb6c` | `0x20005a60` | IR 22 | low |
| 11 | +0x15 / +0x17 | `0x2000ce88` / `ce8a` | `0x20006aa4` / `6aa6` | IR 193 / 194 | very high, LCD traced |
| 11 | +0x19 / +0x1b | `0x2000ce8c` / `ce8e` | `0x20006aa8` / `6aaa` | IR 127 / 128 | very high, LCD traced |
| 11 | +0x29 / +0x2b | `0x2000cea0` / `cea2` | `0x20006abc` / `6abe` | IR 195 / 196 (`GenVoltL1N` / `GenVoltL2N`) | high (LCD shows them; no Modbus PDF name) |

On both images the IR getter applies **the same transform** to each of these (`reg_ram_trace.py`: raw,
÷10 for IR 107/65/66, ×10 for IR 18), so the register value is the frame word in both.

Tags 3, 7 and 12 also match field for field (energy/power raws, the parallel battery image, more raws),
but no IR reads them directly. Tag 5 `+0x20…+0x3e` (16 BE16 → 12k `0x2000b94c`, 6k `0x20005840`) and
tag 4 `+0x15` (12k `0x2000d8d4`, 6k `0x200071e0`; the settings-adopt gate of docs/52 §5) also match.

**The low rows sit in the same frame records as LCD-traced ones.** Tag 2 carries IR 15, 23 and 122
(the three frequencies, each **very high, LCD traced** on the 6000XP) between IR 12, 18 and 20 (low).
Tag 11 carries IR 127/128/193/194 (very high) and 195/196 (high), and the header carries IR 0 and
IR 60-63 (high). So on the 6000XP's own image, the LCD has already confirmed fields of these tags at
the expected offsets and scales. That doesn't name the low fields beside them, but it does make an
off-by-one or reordered record unlikely. This matters if the decision below is to count the frame trace.
IR 19 (PF, low) is not in the table: its RAM (6k `0x20006b02`) is written outside the tag parser.

### Where the two images differ

| what | 12000XP | 6000XP | note |
|---|---|---|---|
| **IR 65 / IR 66** (radiator temps) | IR 65 ← tag 0 `+0x20`, IR 66 ← `+0x22` | IR 65 ← `+0x22`, IR 66 ← `+0x20` | **swapped** relative to the wire. The bank offsets match (`+0x1e` → IR 65, `+0x1c` → IR 66 on both), but the two parsers store the two frame words into them the other way round. The DSPs swap them too: on both units IR 65 ends up as the channel owning over-temperature bits 0/2/4 (§5). Which physical sensor that is, is not proven. |
| **IR 105** | no writer; constant 0 live ([bms](wiring/ARM-UART5-dongle/topics/bms.md)) | tag 1 `+0x17` → `0x20006a82` | **live on the 6000XP**: a DSP word, served ÷10 in the Modbus PDF's `BMS_FW_UPD_STATE` slot. The 12000XP DSP sends constant 0 there; the 6000XP DSP sends a second battery-side voltage beside IR 107's (§5, meaning inferred). |
| **IR 1/2 (PV voltage)** | tag 13 `+0x15/+0x17` → `0x2000cea8/aa` | tag 13 not decoded; IR 1/2/3 from `0x20006e16/18/2c` | the 6000XP's PV block `0x20006e0c` is parsed by `sub_080272f8` from the **USART1** frame `0x20004e58` (the 6000XP-only link of [temperatures-fans](wiring/ARM-UART5-dongle/topics/temperatures-fans.md#6000xp), probably the MPPT, inferred). The same block holds IR 64/67. |
| tag 14 | `+0x15/+0x19` BE32 → `0x2000cee8/ec` | not decoded | 12000XP IR 584 and 585 (Smart Load / AC couple port, per leg). Corrected 2026-12: this said that no IR reads them |
| IR 94 | u16 bank `+0xc4` ← header `+0x0f` BE16 | u32 at `0x20006b1c` ← header `+0x10`, `+0x0f` as bytes | width differs; meaning open on both |
| a few unserved tail fields | tags 1/2 `+0x29`, `+0x2b` as BE16/u8 | as one BE32 at `+0x29` | no IR reads them |

## 3. The ARM-computed registers come from matching code

For the RAM each 6000XP low row is served from, every function that stores to it (constant-tracked
static sweep) was paired with the best-matching function among the 12000XP's writers of the
corresponding RAM:

| registers (6000XP low) | 12000XP writer | 6000XP writer | similarity | inputs |
|---|---|---|---|---|
| IR 16, 17, 24, 25, 129-132, 153 (powers) | `sub_08018d44` | `sub_08011dd8` | 0.92 | both read their own bank, status block, settings block and the same-shaped scratch block (34 literals, 12k `0x2000d948…`, 6k `0x20007250…`) |
| IR 28-59, 133-138, 233-235 (energy) | `sub_08035fe2` (+ `sub_08013576`, 0.97); the integrator itself is `sub_080365b0` | `sub_0801bb78` (+ `sub_08015564`); integrator `sub_0801c158` | 0.92 (integrator 0.94) | both read their bank (grid/EPS voltage, battery voltage), status and power words. **PV differs:** 12k reads bank `+0x4c/+0x4e` (DSP tag 13), 6k reads `0x20006e16/18` (USART1) |
| IR 77 bit 2 | `sub_0801a678` | `sub_08013674` | 0.96 | the state classifier |
| IR 81, 82 | `sub_08033c10` | `sub_080194f4` | 0.93 | BMS (CAN1), not the DSP |
| IR 5 SOH, 83, 84, 95 | `sub_080359dc` | `sub_0801b390` | 0.80 | BMS (CAN1), not the DSP |
| IR 99-104, 106 | `sub_08022924` (+ others) | `sub_08039900` (+ others) | 0.99 | BMS (CAN1), not the DSP |
| IR 144 | `sub_0803cd88` (+ others) | `sub_080255f8` (+ others) | 0.97 | AFCI, not the DSP |

The RAM of each block also maps by a **constant offset** between the images, every word in place:
energy struct 12k = 6k + `0x64b0`, power words + `0x65b0`, BMS block + `0x66e0`, BMS cell stats
+ `0x63b0`. So the 6000XP's layout of these structs is the 12000XP's, moved.

Static only: the pairing says the code matches. It doesn't prove the 6000XP's numbers mean the same
thing. The BMS and AFCI rows are listed to show they do **not** come from the DSP.

## What this means for the ratings

Superseded by the owner decision in §4. The original framing is kept as a note. This doc's
evidence for the 6000XP is the 6000XP's own data path (which RAM, which wire, which frame field,
emulated on its own image). The *meaning* of each field comes from the 12000XP's HMI and manual.
Rule A accepts that carry-over only where the two data paths are proven identical for the register.

## 4. Rule A and rule B results

Run with `tools/parity6k.py` (classify 300 runs, power and energy 70, can 12, legs over both real-unit
captures). The kind-1 rows are from §2 (`tools/tag49_map.py`). **Same** means equal on every run and
varying across runs. **Not exercised** means constant on both (usually 0), which is never lifted.
**Differs** means at least one run disagreed, so the register is not fed the same way.

### Lifted (62 rows: 52, then IR 65/66 after §5, then IR 26, 36, 56/57 in §4.1, then IR 27, 212 in §4.3, then IR 81, 82, 84 in §4.2)

| kind | registers | 6000XP rating now |
|---|---|---|
| 1, DSP frame field | IR 12, 20, 38, 39, 107, 120, 121 | very high |
| 1 | IR 13, 21, 554 | high |
| 1 | IR 18 | medium |
| 3, classifier (300 runs) | IR 60, 62, 63, 113 b8-15 | very high (were high, LCD traced) |
| 3 | IR 6 | medium |
| 3, power calculation (70 runs) | IR 10, 11 (were high), 16, 17, 24, 25, 131, 132 | very high |
| 3 | IR 211 | medium |
| 3, energy integrator (70 runs; sub-accumulator residuals equal) | IR 31-35, 46/47, 48/49, 50/51, 52/53, 54/55, 133, 134, 135/136, 137/138 | very high |
| 3 | IR 69, 70 | medium |
| 2, BMS CAN (12 runs) | IR 5 high byte (SOH), 83, 101-104, 106 | very high |
| 2 | IR 99, 100 | high |
| 2 | IR 87, 96 | medium |
| 2, with `can --limits` (24 runs, IR 84 12; added later, §4.2) | IR 81, 84 | very high |
| 2, the same runs | IR 82 | high (the 12000XP's) |
| 4, DSP field swapped on both sides (§5; added later) | IR 65, 66 | very high (were medium) |
| 3, power calculation + energy integrator with `--settings export` (70 runs each; added later, §4.1) | IR 26 (was high, LCD traced), 36, 56/57 | very high |
| 3, power calculation with each DSP's own version byte (70 runs, also with `--settings export`; added later, §4.3) | IR 27 (was high, LCD traced) | very high |
| 3 | IR 212 | medium (the 12000XP's) |

**Rule B** also holds for IR 12 and IR 20, which are now `6000XP traced: yes (per-leg rule: …)`. In
24 real-unit polls, IR 193 + IR 194 − IR 12 is −6 to +10 counts (≤ 0.42%), and IR 127 + IR 128 − IR 20
is −1 to +11 (≤ 0.46%). Their legs are LCD-traced on the 6000XP (`Grid1/Grid2 Voltage`,
`UPS1/UPS2 V`) and named in the 6000XP manual (p.38). The rating is very high either way.

### Not lifted, and why

| register | result | note |
|---|---|---|
| IR 0 (state) | differs, 250/300 | with `BANK+1 = 8` the 12000XP maps unknown modes to `0x08` (PV Charge), the 6000XP doesn't (e.g. 12k `0x08`, 6k `0x0c`) |
| IR 61 (fault high word) | differs, 269/300 | fault bit 16 is set locally by the 12000XP and not by the 6000XP |
| IR 7, 8 (PV power), IR 28/29 | differ / not exercised | 6000XP PV comes over USART1 (§2) |
| IR 170 (load) | same, 70/70, non-zero in 27 (§4.3) | the 12000XP's rating is low (owner override), so rule A has nothing to carry over |
| IR 37/58 (energy to user), sub-accumulator `+0xb6` | same, 70/70 (§4.3) | already very high on the 6000XP (LCD traced); the parity result is extra evidence, no change |
| IR 95 (battery status) | differs, 11/12 | 12k `17`, 6k `16` once. It agreed in 12/12 with `can --limits --brand 1`, where it varied in only 2; the plain-run mismatch stands |
| IR 77 bits 1, 3, 4 | not exercised | only bit 0 changed in 300 runs. Since exercised with settings on: bits 3 and 4 agree ([trace](wiring/ARM-UART5-dongle/topics/ac-couple-smart-load.md#ir-232-on-the-6000xp)) |
| IR 77 bit 2 | same, 840/840 with `engage` | not exercised by the `classify` runs; **lifted** once each image's own AC-couple controller was run, §4.1 |
| IR 19, 232 | not exercised | IR 232 since exercised: with `--settings smartload` it differs, and with `--dsp-sign` too it agrees in 70/70, like IR 153 ([trace](wiring/ARM-UART5-dongle/topics/ac-couple-smart-load.md#ir-232-on-the-6000xp)). In these runs always 0 on both: PF and smart load need inputs or settings these runs don't set (IR 26, 36/56 are now lifted with `--settings export`, §4.1) |
| IR 153, 233/234 (AC couple) | differs, 0/70 with `--settings accouple`; same, 70/70 with `--dsp-sign` | the two ARMs take opposite signs of the same frame field (tag 3 `+0x2b`), §4.1, and the two DSPs send it with opposite signs (§5). No rule A kind covers that; raised instead to high (provisional) by owner override, as on the 12000XP |
| IR 98 | same, 12/12 with `can --limits --brand 1` | the 12000XP's own evidence is medium, so rule A gives medium; high on both by owner override |
| IR 85, 86, 88, 89 | not exercised | constant on both in the plain runs. IR 88/89 are served from a separate copy (12k `0x2000d712/d714`, 6k `0x2000704a/4c`) that the harness never refreshes |
| IR 13 / 121 by rule B | no data | the real unit has no generator; rule A still lifts both |
| IR 582 | differs | 12k tag 5 word, 6k a byte from elsewhere |
| IR 140-152 (AFCI), IR 71, IR 5000+ | not tested | the AFCI and per-pack paths aren't driven by these harnesses |

### 4.1 Runs with settings on (`--settings`, added 2026-12)

The default runs leave every setting at its emulated boot value, so branches gated on a setting were
never taken. `tools/parity6k.py power|energy N --settings NAME` writes the same settings into both
images' own settings block before every run (12k `0x2000c85c`, 6k `0x200063ac`; checked by reading
the HRs back through each image's HR getter) and widens the random bytes to full range, so signed
fields take both signs.

**`export`** sets HR 21 bit 15 (FeedInGridEn), HR 110 bit 10 (hybrid mode) and HR 103 = 100 %. These
gate the power calculation's export branch (12k `0x08019804`, 6k `0x08012798`, the same code with the
same settings offsets), the only writer of the IR 26 slot. Result over 70 runs: **IR 26** same in
70/70, non-zero in 13 (power run); **IR 36** and **IR 56** same in 70/70, non-zero in 57, with every
sub-accumulator residual equal (energy run). IR 16, 17, 24, 27, 77, 170 and the other energy counters
also agree in these runs, but IR 27, 37 and 58 already failed the default runs, and one mismatch
disqualifies a register, so they stay as they are. **Lifted:** IR 26, 36, 56/57.

**`accouple`** sets HR 179 bit 11 (ACCoupleEn) and the AC-couple controller's engaged flag (bit 6 of
12k `0x2000d9c8` / 6k `0x200072cc`; the controller itself isn't run here; see `engage` below). IR 77 bit 2 then sets on both,
but **IR 153, 233 and 234 differ in every run**, and IR 26, 36, 56 and 170, which take the AC-couple
power into their balance, differ in some. Both ARMs store DSP tag 3 `+0x2b` (BE32) in their bank (12k
`+0x88`, 6k `+0x78`). The 12000XP filters it into IR 153 when it is **negative**, negated (`× −1.0`,
`0x08018db2`); the 6000XP when it is **positive**, as is (`0x08011e40`). Whether the 6000XP DSP sends
this field with the opposite sign, so the same physical inflow reaches IR 153 on both, isn't checked:
the DSPs aren't emulated and §5 didn't compare that field. **Not lifted.** (Since checked: it does,
see [§5, tag 3 `+0x2b`](#tag-3-0x2b-the-two-dsps-use-opposite-signs-2026-12); still not lifted.) Detail:
[ac-couple-smart-load](wiring/ARM-UART5-dongle/topics/ac-couple-smart-load.md#the-6000xp-reads-the-smart-load-port-power-with-the-opposite-sign).

**`parity6k.py engage`** (added 2026-12) runs the controller that `--settings accouple` bypasses: 12k `sub_08035724`,
6k `sub_0801afd4`. IR 77 bit 2 is the same on both images in 840/840 steps, set in 196. **Lifted:** IR 77 bit 2, to high. Detail:
[ac-couple-smart-load](wiring/ARM-UART5-dongle/topics/ac-couple-smart-load.md#trace-evidence-6000xp).

### 4.2 The IR 81/82 current-limit ramp (`can --limits`, added 2026-12)

In the plain `can` runs IR 81/82 read 0 on both images. They're served from a ramped copy (12k
`0x2000d7bc/be`, written only by `sub_08033c10`; 6k `sub_080194f4`) that moves ±2 per pass toward
the targets the BMS aggregator copies from `0x351` (12k `0x2000d7b8/ba`). In lithium mode the ramp
runs only if the DSP's tag-1 record is fresh (12k `0x2000da3c` bit 2, 6k `0x20007340` bit 1) and the
aggregator has set its BMS-online bit (12k `0x2000d7c3`, 6k `0x200070e3`, bit 0), which takes **150
aggregator passes with the BMS link-alive flag set** (12k `0x2000db3c`, 6k `0x2000745d`, bit 0).
`can --limits` sends realistic `0x351` and `0x355` values, runs DSP frames through the distributor
and the aggregator 200 times, then the ramp until IR 81/82 hold still.

| run | IR 81 | IR 82 | IR 83 | IR 84 | IR 98 |
|---|---|---|---|---|---|
| `--limits --brand 1` (12 runs) | same 12/12 | same 12/12 | same 12/12 | 0 on both | same 12/12, non-zero in 10 |
| `--limits --brand 7` (12 runs) | same 12/12 | same 12/12 | same 12/12 | same 12/12 | 0 on both |

Every value marked same varied, across random limits, SOC, SOH and battery voltages of 48.0-59.9 V, so the
near-full taper was exercised too. **Lifted:** IR 81, 82, 84. (`--brand` sets the lithium brand, HR 0
bits 10-14: brand 1 fills IR 98 and not IR 84, brand 7 the reverse.)

**What is held for these runs:** the link-alive flag, the tag-1 fresh bit and the battery voltage, the same
way on both images. Other tasks refresh them on a real unit; the harness doesn't run long enough or
model the timers. So the runs prove the decoding, the targets and the ramp, not how each model decides
that the link is lost.

**Superseded result:** a first version (12 runs) agreed on IR 81 in only 6 and IR 82 in 7. It left the
link-alive flag to the harness, so the 6000XP's online bit never set and its ramp didn't run, while the
12000XP held IR 81 at 87 against a target of 872. That "cap" is the 12000XP's near-full taper at its lowest
step (872 × 0.1). The 6000XP has the same taper with the same constants; the one difference found is that it treats
lithium brands 30 and up like lead-acid.
[bms](wiring/ARM-UART5-dongle/topics/bms.md#how-ir-81-82-and-84-are-fed) has the formula.

The power and energy runs drive the real distributor → tag parser → classifier → calculation, with a
running mode in the frame header and random fields (mostly small). What they show is equality of the
whole path for the inputs tried. They don't prove equality for every possible input, so a register
whose runs never vary is left alone.

### 4.3 The DSP version byte picks the 6000XP's grid-power source (2026-12)

The default runs had IR 27, 37, 58, 170 and 212 and sub-accumulator `+0xb6` differing (51-54 of 70
runs agreed), while the `--settings` runs, with full-range random bytes, agreed. The settings weren't
the cause: the same runs with no setting changed agree too. The cause is in the 6000XP's tag-3 parse
(`sub_0801fec4`, `0x08020182`-`0x0802019c`). It stores the grid power (bank `+0x6c`, the 12000XP's
`+0x7c`) from frame `+0x27` only when bank byte `+0x07` is ≥ 2. Otherwise it derives it as bank
`+0x54` − `+0x60` (tag 3 `+0x19` − `+0x21`) at `0x0802018e`. The 12000XP's parser always stores
`+0x27` (`0x08025ddc`). Bank `+0x07` is tag 0 frame `+0x1e` (`tools/tag49_map.py`), which both DSPs
send as a **constant**: 3 on `CEAA-xx09`, 8 on `CCAA-xxxx12` (§5, `tools/dsp_tagdiff.py`). So the real
6000XP DSP always selects the `+0x27` branch. The "mostly small" random bytes often put 0 or 1 there,
which tested a branch the shipped pair never takes.

`tools/parity6k.py` now gives each image its own DSP's byte (`CFG[...]["dspver"]`). Results, 70 runs
each, default and `--settings export`: **IR 27** same, non-zero in 21 (17 with export); **IR 170** same,
non-zero in 27 (22); **IR 212** same, non-zero in 14 (12); **IR 37, 58** and sub-accumulator `+0xb6`
same, with equal residuals. No other row changes: classify is unchanged, and IR 7/8 still differ (PV
over USART1). **Lifted:** IR 27 to very high, IR 212 to medium, each the 12000XP's rating. IR 170 is
the same calculation, but its 12000XP rating is low, so nothing carries over.

**The LCD's load figure.** On the 6000XP, as on the 12000XP, the home screen's area 7 (the house icon)
shows the Grid-tab `Pload`, power-block `+0x70` (6000XP `0x20006ba4`), which no register serves. It
isn't IR 170. Method: `tools/seg6k.py`'s `trace_one` seeding every word of the power block
`0x20006b34`-`0x20006bc0`. Only `0x20006ba4` moves area 7, on pages 0-9, × 0.0001 (kW, two decimals).

## 5. The DSP side: both DSPs build the frame with the same code

Ghidra (12.1.2 + the `outlandnish/ghidra-tms320c28x` module, setup below) on both DSP images:
`CEAA-xx09_vE_260113` (12000XP) and `CCAA-xxxx12_dsp_251010_3` (6000XP).

**The 6000XP DSP is a different, smaller chip.** Its flash sits at word `0x3E8000`-`0x3F7FFF` with the
reset branch at `0x3F7FF6` (F2803x-class C28x; the 12000XP's is an F28003x with flash at `0x80000`, [docs/83](83-dsp-chips.md)). It sends
the frame on its **SCI-A** (`0x7050` block), where the 12000XP's DSP uses SCI-B. The code that builds
the frame is nonetheless the same, routine for routine:

| step | 12000XP DSP (`CEAA-xx09`) | 6000XP DSP (`CCAA-xxxx12`) |
|---|---|---|
| frame header (`0x49`, type 1, mode `+4`, fault BE32 `+5`, warn BE32 `+9`, …) | `FUN_000968b3` | `FUN_003ef3b4` |
| tag records from `+0x14` | `FUN_00092110` | `FUN_003eeab6` |
| generator voltage and its two legs (tag 2 `+0x23`, tag 11 `+0x29`/`+0x2b`) | `FUN_0009c640` | `FUN_003f091d` |
| two-thermistor averager (tag 0 `+0x20`/`+0x22`) | `FUN_0009cd3f` | `FUN_003f12d0` |
| over-temperature alarm bits | `FUN_00098199` | `FUN_003ede02` |

Differences in the header: the declared length byte (`+3`) is `0x36` vs `0x2c`; `+0x0d/+0x0e` is
one byte plus 0 on the 12000XP and a BE16 on the 6000XP; the status word at `+0x11/+0x12`
collects one more bit on the 6000XP. The rest matches.

**Tag records.** `tools/dsp_tagdiff.py` lines up the two builders field by field. **Tags 0-12 have
the same fields at the same offsets, built the same way** (BE16 of one DSP variable, BE32 of one, a
constant, or the same small expression), with these exceptions:

| tag | offset | 12000XP | 6000XP | meaning |
|---|---|---|---|---|
| 0 | `+0x15…+0x19`, `+0x1e` | `"CEAA"`, `9`, `3` | `"CCAA"`, `0x12`, `8` | firmware ID and version (`xx09` / `xxxx12`); a check that the images are what their names say |
| 1 | `+0x17` BE16 | constant 0 | a live variable | **IR 105**, below |
| 1, 2 | `+0x29…+0x2c` | two BE16 / two bytes | one BE32 | the unserved tail fields of §2's table (the ARMs decode them to match) |
| 4 | `+0x23` | low half of a 32-bit variable | a 16-bit variable | same wire shape |
| 4 | `+0x2d/+0x2e` | the adopt bits' high half | absent | the 6000XP has no tag 15 for the ARM to pair it with (docs/52 §5) |
| 5 | `+0x1b`, `+0x20…` | as docs/52 | one field fewer, one more loop word | no IR reads them |
| 13, 14, 15 | | full records | tag 13 short and different, tags 14/15 absent | the 6000XP's ARM decodes none of them (its PV comes over USART1, §2) |

So the frame fields behind every IR in §2's table come from DSP code of the same form on both
units. That is the DSP-side half of "fed the same way": the ARM decodes the same offsets (§2), and
the DSPs fill those offsets the same way.

### Tag 3 `+0x2b`: the two DSPs use opposite signs (2026-12)

Tag 3 `+0x2b` (BE32) is the DSP variable `0xac36` on `CEAA-xx09` and `0x9728` on `CCAA-xxxx12`. It is
the 8-sample average of the Smart Load port power: on the 12000XP the sum of two per-leg terms
(`0xac38` + `0xac3a`, from `0xac12`/`0xac14`); on the 6000XP one term (`0x96fa` = `0x96fc` + `0x96fe`).
Both DSPs then fold this quantity into their output and grid powers, behind the same kind of gate
(an enable bit and a relay/status bit; 12000XP `0xae05` bit 0 with `0xadc1` bit 8, 6000XP `0x9b06` bit 0
with `0x9ac4` bit 3; state not 2, not 8, ≥ 2). They fold it in with **opposite signs**:

| | 12000XP DSP | 6000XP DSP |
|---|---|---|
| per-leg output | `0xac1a += 0xac12`, `0xac1c += 0xac14` | `0x9702 -= 0x96fc`, `0x9704 -= 0x96fe` |
| total output | `0xac02 += 0xac10` | `0x96f0 -= 0x96fa` |
| grid, states `0x04/0x10/0x11/0x19`, second gate bit 7 | `+= 0xac12`, `+= 0xac14` | `-= 0x96fc`, `-= 0x96fe` |

The output and grid fields these feed are the same quantities on both units (tag 3 `+0x19`/`+0x21`/
`+0x27`, lifted by rule A). So for one physical flow, the 6000XP DSP's Smart Load power is the
negative of the 12000XP DSP's. The 6000XP ARM filters the positive part into IR 153 and the 12000XP
ARM the negated negative part (§4.1), so the two flips cancel, and the same physical AC-coupled
inflow reaches IR 153 on both. `tools/parity6k.py … --settings accouple --dsp-sign` models the DSP
side by negating the field in the 6000XP's frame. Then IR 26, 27, 77, 153, 170, 211, 212, 233, 234,
36 and 37 all agree in 70/70 power and energy runs, residuals included (IR 153 non-zero in 37, IR 233/234
in 64).

What this rests on: the DSP side is **static** (Ghidra decompiles, both images), and that the physical
meaning matches follows from how each DSP uses the variable, not from a capture. It is the same shape
as kind 4 (a swap on both sides that cancels), but rule A has no kind for a sign flip, so the rows are
not lifted. Even with such a kind, the 12000XP's own rating for IR 153/233/234 is high only by a
provisional owner override (evidence medium), so the carry-over would need an owner decision either way.
**Owner decision (2026-12):** IR 153, 233 and 234-235 are raised to **high (provisional)** on the 6000XP
by user override, as on the 12000XP, pending a real-unit test
([provenance.md, User overrides](wiring/ARM-UART5-dongle/provenance.md#user-overrides)).

### IR 65/66: the ARM swap restores the same sensor role

Both DSPs average two thermistor channels over 8 samples in one routine. The first channel goes to
tag 0 `+0x20` and the second to `+0x22`, on both units. The over-temperature routine then gives
each channel its own alarm bits. On the 12000XP, the `+0x20` channel owns bits 0/2/4 and the
`+0x22` channel bits 1/3/5. **On the 6000XP it is the other way round: `+0x22` owns bits 0/2/4.**
The 6000XP's ARM swaps the two words (§2), so on both units **IR 65 is the channel with bits
0/2/4 and IR 66 the one with bits 1/3/5**. The ARM swap undoes the DSP's.

What this does not settle: which physical sensor each channel is.
- The two chips read different ADC channels.
- The two alarm-bit pairs are merged before they leave the DSP (bits 2|3 into one flag,
  bits 0/1/4/5 into another), so nothing downstream tells them apart.
- The thresholds differ. On the 12000XP the bits-0/2/4 channel trips at 75/81 °C (bits-1/3/5 at
  95/105 °C). On the 6000XP both channels trip at 87/95 °C. Only the 6000XP's bits-0/2/4 channel
  also drives a power derating from 56 °C.

The evidence is consistent with IR 65/66 naming the same sensor role on both units, but it can't
prove that. Rule A as first written didn't cover it (the two ARM paths differ). **Owner decision
(2026-12): it counts, as rule A kind 4** (provenance.md), so the 6000XP's IR 65/66 rows take the
12000XP's rating: medium → very high (name high), with the caveat that the physical sensor is not
proven.

### IR 105: a second battery-voltage reading (6000XP only)

On the 12000XP the DSP sends constant 0 at tag 1 `+0x17`. That is why IR 105 reads 0 there,
although its ARM has no writer for it. The 6000XP DSP sends a live variable there. It is built the
same way as IR 107's source (tag 1 `+0x15`, `Vbat_Inv`): a rounded average of one ADC accumulator,
in the same 0.01 V units, which IR 105 serves ÷10, the same as IR 107.

The 6000XP DSP uses the two together:
- One check compares them. When they differ by 2.00 V or more, it
  holds off a step that it otherwise takes after 10 agreeing passes. That step calls a routine
  with argument 1 and sets a status bit. The step is inferred to be closing a relay.
- When the low two bits of one setting the DSP receives are 1, the DSP overwrites IR 107's value with
  IR 105's.

**Inferred meaning:** the battery voltage on the other side of a battery relay or contactor,
checked against `Vbat_Inv` before the relay closes. This rests on the code alone. Neither the LCD
nor the manual names it, so the 6000XP row stays low.

### Ghidra setup used

```bash
python3 tools/dsp_hex2bin.py CEAA-xx09_vE_260113.hex xx09.bin
python3 tools/dsp_hex2bin.py CCAA-xxxx12_dsp_251010_3.hex xx12.bin --byte-addressed --base 0x3e8000
```

- **Ghidra:** release asset `ghidra_12.1.2_PUBLIC_20260605.zip`
  (`github.com/NationalSecurityAgency/ghidra/releases/download/Ghidra_12.1.2_build/…`). The release
  page and API are refused here; the date in the file name was found by probing.
- **Without GitHub release downloads (2026-12-29):** Kali packages Ghidra. Take `ghidra_12.2+ds-0kali2_amd64.deb` from
  `https://kali.download/kali/pool/main/g/ghidra/` (https; allow the host), check its SHA-256 against the `Packages` index, unpack it with
  `dpkg-deb -x`, and install `openjdk-25-jdk-headless`. On 12.2 the module's `tms320c28x_fpu.sinc` compiles only after renaming its macro
  parameter `round`. Without gradle, `javac` the module's `src/main` against Ghidra's jars and put the jar in `Processors/TMS320C28x/lib`.
  Tested on the 12000XP image: `tools/statusxp.py 12k --dsp` ends with 0 DIFF.
- **C28x module:** git clone, `support/sleigh` on both `.slaspec` files, and
  `gradle -PGHIDRA_INSTALL_DIR=… buildExtension` for the analyzers (copy the jar into
  `Processors/TMS320C28x/lib`).
- **Import:** `analyzeHeadless … -loader BinaryLoader -loader-baseAddr 0x80000` (12000XP) or
  `0x3e8000` (6000XP). The base is in words. Use `-processor TMS320C28x:LE:32:default`, preScripts
  `tools/ghidra/SetupF28003x.java` (12000XP, see [docs/83](83-dsp-chips.md); before 2026-12-29 this was `SetupF28377D.java CPU1`) or `tools/ghidra/SetupF2803x.java` (6000XP), then
  `SeedFunctions.java`.
- **Script path:** give `-scriptPath` the module's `ghidra_scripts` and `tools/ghidra` joined with `;` (a `:` makes Ghidra report `Script not found`).
- **Module install (2026-12):** after `buildExtension`, unzip `dist/*.zip` and copy its `c28x/data`,
  `c28x/lib`, `Module.manifest` and `extension.properties` into `Ghidra/Processors/TMS320C28x/`.
- **Decompile:** `tools/ghidra/DecAll.java` with `DEC_OUT=…` set (keep the output outside the repo),
  then `python3 tools/dsp_tagdiff.py all12.c FUN_00092110 all6.c FUN_003eeab6`.
- **Reference dumps (2026-12):** `tools/ghidra/DumpRefs.java` (`REF_OUT=…`) lists every instruction with its function and resolved references, and `tools/ghidra/Gaps.java` (`GAP_OUT=…`, run `-process <bin> -noanalysis -readOnly`) force-disassembles the leftover non-blank words. Together they answer "does anything read this RAM word?" (used for HR 59-62 on `CCAA-xxxx15`: `dsp_hex2bin.py CCAA-xxxx15_260519.hex xx15.bin --byte-addressed --base 0x3e8000`, imported as the 6000XP above).
- **Emulate (2026-12):** `tools/ghidra/EmuGenLimit.java` runs DSP functions in Ghidra's p-code emulator; it needs the module's
  Java classes (the built jar), not just the `.sla`. Check a "discarded" argument in the disassembly: the decompiler drops
  `AH`/`AR4` arguments of some calls.
- **Fix the module before trusting arithmetic (2026-12):** three instructions were modelled wrongly, so divisions and some shifts
  came out wrong in the emulator and the decompiler: `SUBCUL` (a plain subtract instead of one divide step), `SUBCU` (off by one on
  exact divisions) and `MOV`/`MOVH loc16,ACC<<#2..8` (one bit too few). Apply `tools/ghidra/c28x-module-fixes.patch` in the
  module's folder (`patch -p1`) and run `support/sleigh` again. The shift fix is not
  from TI's manual. Two things support it: the firmware computes one value two ways, and across five images the raw field runs 1-7 and
  is never 0, as it must if shifts 2-8 are stored less one.
- **Another fix in that patch (2026-12):** `MOVIZ` kept the old low half of the register. The patch also used to change how the emulator hands operands to
  the module's floating-point helpers. **Ghidra 12.1.2 already does that right**, so with the change `DIVF32`, `SQRTF32`, `MAXF32` and `MINF32` stopped with
  "uninitialized word in unique space"; it is out of the patch now. Check a setup with `python3 tools/dsp_emu.py`. The published 18kPV and XR 60 tools were
  run again without it: no published number changed, and where the change matters the tools had stopped with an error, not with a wrong number. The XR 60 runs of [docs/61](61-xr60-dsp-emulator.md), 63 and 64 were repeated with both fixes (all ten
  groups of `tools/xr60_behave.py`), and every result published there still holds.
- **One more in that patch (2026-12):** `MOV loc16,*(0:addr)` changed N and Z whatever it loaded; now only for `AL` and `AH`. The compiler puts
  it between a compare and the branch that uses it, so C that reads fixed addresses went wrong in the emulator. The 12000XP image has none of these loads itself, so its
  published results stand; the other images were not checked.
- **Product shift (`SPM`) in the emulator (2026-12):** the module applies it only where its `TMS320C28xPmShiftAnalyzer` marked the instruction, so without
  that analysis `EmuServer` runs `SPM #-1; MOVL ACC,P << PM` unshifted. For emulation, add `<set name="pm_shift" val="1"/>` next to `rpt_phase` in the
  installed `tms320c28x.pspec`: then the shift follows the `PM` register (checked: `P` = 4 gives 2). It isn't in the patch because it would clutter
  decompiled code. On the 12000XP the big interrupt handler `0x90108` uses it; other emulator results here were not rechecked for it.
- **Earlier DSP results rechecked (2026-12):** each image was decompiled with and without the fixes, and every function that changed was
  compared with what these docs say about it. Changed functions: 12000XP `CEAA-xx09` 36 of 625, 6000XP `CCAA-xxxx12` 30 of 420 and
  `CCAA-xxxx15` 30 of 421, 18kPV `Para375` 37 of 562 and `Para075` 38 of 555, XR 60 `FCAA-xx09` 45 of 971.
  `EmuGenLimit.java` and `EmuAcFirst.java` print the same numbers either way on both XPs, and so does `EmuState18k.java` on `Para375`
  (500 trials per state). Three facts changed, all static readings: the
  load sharing and staging units in [docs/52](52-parallel-operation.md) §9.2-9.3, and the XR 60's HR 237, which was a wrong tick rate and
  not a module bug.
- **18kPV DSP images** (`FAAB-xx1C_Para075`, `fAAB-xx1C_Para375`) need `--byte-addressed` with the default base. Without it
  `dsp_hex2bin.py` still succeeds, but most of the code lands at the wrong address. Check: Ghidra finds about 560 functions and few
  `ITRAP1` instructions.
- **Call DSP code from Python (2026-12):** `tools/dsp_emu.py` ([docs/61](61-xr60-dsp-emulator.md)).
- **Without GitHub release access (2026-12):** Kali's `ghidra` 12.2 package and JDK 25 also work, with `javac` for the
  analyzers. The module's `tms320c28x_fpu.sinc` then needs macro parameter `round` renamed.
- **Function names** are Ghidra's for these imports. The 12000XP names match docs/52's.

## Open (hand-off)

1. ~~**6000XP DSP side.**~~ Done in §5: the builders match, IR 105 is traced (inferred meaning),
   and the IR 65/66 role is consistent but not proven.
2. ~~**IR 65/66 rating.**~~ Decided: rule A kind 4, lifted to the 12000XP's rating (§5).
3. **End-to-end 6000XP wire test.** Port `test_usart2_frame_reaches_modbus` to the 6000XP addresses
   above (feed a CRC'd frame on USART2, read IR 12/15/18/20 back).
4. **USART1 peer** (6000XP PV, IR 1-3/64/67): which CPU sends frame `0x20004e58`.

## Test coverage

No test added. `tools/tag49_map.py` and `tools/parity6k.py` are read-only analysis tools, not tests.
