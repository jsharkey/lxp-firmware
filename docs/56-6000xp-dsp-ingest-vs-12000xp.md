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
| 11 | +0x29 / +0x2b | `0x2000cea0` / `cea2` | `0x20006abc` / `6abe` | IR 195 / 196 | high (LCD shows them; no Modbus PDF name) |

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
| **IR 65 / IR 66** (radiator temps) | IR 65 ← tag 0 `+0x20`, IR 66 ← `+0x22` | IR 65 ← `+0x22`, IR 66 ← `+0x20` | **swapped** relative to the wire. The bank offsets match (`+0x1e` → IR 65, `+0x1c` → IR 66 on both), but the two parsers store the two frame words into them the other way round. Which DSP sensor is at which frame offset depends on each DSP image (`CEAA-xx09` vs `CCAA-xxxx12`), not checked. |
| **IR 105** | no writer; constant 0 live ([IR081_106](wiring/ARM-UART5-dongle/IR081_106-BMS.md)) | tag 1 `+0x17` → `0x20006a82` | **live on the 6000XP**: a DSP word, served ÷10 in the Modbus PDF's `BMS_FW_UPD_STATE` slot. Meaning not traced. |
| **IR 1/2 (PV voltage)** | tag 13 `+0x15/+0x17` → `0x2000cea8/aa` | tag 13 not decoded; IR 1/2/3 from `0x20006e16/18/2c` | the 6000XP's PV block `0x20006e0c` is parsed by `sub_080272f8` from the **USART1** frame `0x20004e58` (the 6000XP-only link of [IR064_067](wiring/ARM-UART5-dongle/IR064_067-temperatures.md#6000xp), probably the MPPT, inferred). The same block holds IR 64/67. |
| tag 14 | `+0x15/+0x19` BE32 → `0x2000cee8/ec` | not decoded | no IR reads them |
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

### Lifted (52 rows)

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

**Rule B** also holds for IR 12 and IR 20, which are now `6000XP traced: yes (per-leg rule: …)`. In
24 real-unit polls, IR 193 + IR 194 − IR 12 is −6 to +10 counts (≤ 0.42%), and IR 127 + IR 128 − IR 20
is −1 to +11 (≤ 0.46%). Their legs are LCD-traced on the 6000XP (`Grid1/Grid2 Voltage`,
`UPS1/UPS2 V`) and named in the 6000XP manual (p.38). The rating is very high either way.

### Not lifted, and why

| register | result | note |
|---|---|---|
| IR 0 (state) | differs, 250/300 | with `BANK+1 = 8` the 12000XP maps unknown modes to `0x08` (PV Charge), the 6000XP doesn't (e.g. 12k `0x08`, 6k `0x0c`) |
| IR 61 (fault high word) | differs, 269/300 | fault bit 16 is set locally by the 12000XP and not by the 6000XP |
| IR 65, 66 | differs | tag 0 words swapped (§2) |
| IR 7, 8 (PV power), IR 28/29 | differ / not exercised | 6000XP PV comes over USART1 (§2) |
| IR 27 (to user), IR 212, IR 37/58 (energy to user), sub-accumulator `+0xb6` | differ | the grid-import path isn't computed the same way. Its input is not traced |
| IR 95 (battery status) | differs, 11/12 | 12k `17`, 6k `16` once |
| IR 77 bits 1, 2, 4 | not exercised | only bit 0 changed in 300 runs |
| IR 19, 26, 36/56, 153, 232, 233/234 | not exercised | always 0 on both: PF, export, AC couple, smart load need inputs or settings these runs don't set |
| IR 81, 82, 84-86, 88, 89 | not exercised | constant on both; the other `0x351` fields (charge/discharge current, discharge V) aren't consumed in this harness, as docs/wiring/ARM-CAN1-BMS notes |
| IR 13 / 121 by rule B | no data | the real unit has no generator; rule A still lifts both |
| IR 582 | differs | 12k tag 5 word, 6k a byte from elsewhere |
| IR 140-152 (AFCI), IR 71, IR 5000+ | not tested | the AFCI and per-pack paths aren't driven by these harnesses |

The power and energy runs drive the real distributor → tag parser → classifier → calculation, with a
running mode in the frame header and random fields (mostly small). What they show is equality of the
whole path for the inputs tried. They don't prove equality for every possible input, so a register
whose runs never vary is left alone.

## Open (hand-off)

1. **6000XP DSP side.** Confirm that `CCAA-xxxx12_dsp_251010_3` builds the `0x49` frame with the
   same tag layout (as docs/52 §8 did for `CEAA-xx09`: `FUN_000968b3` + `FUN_00092110` →
   `FUN_0009d051`). Needs the Ghidra C28x setup of docs/52's appendix. This would settle the IR 65/66
   swap too, and what IR 105 carries.
2. **End-to-end 6000XP wire test.** Port `test_usart2_frame_reaches_modbus` to the 6000XP addresses
   above (feed a CRC'd frame on USART2, read IR 12/15/18/20 back).
3. **USART1 peer** (6000XP PV, IR 1-3/64/67): which CPU sends frame `0x20004e58`.

## Test coverage

No test added. `tools/tag49_map.py` and `tools/parity6k.py` are read-only analysis tools, not tests.
