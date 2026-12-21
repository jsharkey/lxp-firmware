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
> **Ratings are not changed by this doc.** Under the current rule
> ([provenance.md](wiring/ARM-UART5-dongle/provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home):
> "no 12000XP evidence is carried over"), a shared frame layout is a reason to look, not a rating
> signal. What *is* 6000XP-own evidence here is the transport: which RAM each register comes
> from, on which wire, and in which frame field. Whether that should lift any row is left to an
> owner decision (see [What this means for the ratings](#what-this-means-for-the-ratings)).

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
| energy accumulator | `sub_08035fe2` | `sub_0801bb78` | 0.92 | §3 |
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
| IR 28-59, 133-138, 233-235 (energy) | `sub_08035fe2` (+ `sub_08013576`, 0.97) | `sub_0801bb78` (+ `sub_08015564`) | 0.92 | both read their bank (grid/EPS voltage, battery voltage), status and power words. **PV differs:** 12k reads bank `+0x4c/+0x4e` (DSP tag 13), 6k reads `0x20006e16/18` (USART1) |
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

**Unchanged in this doc.** The 6000XP columns are rated on the 6000XP's own LCD, its own manual and
the Lux twin's manual ([provenance.md](wiring/ARM-UART5-dongle/provenance.md#which-sources-can-earn-which-rating)).
This doc's evidence for the 6000XP is:

- **6000XP-own (firmware trace):** each register's RAM, the wire it arrives on (USART2), the frame,
  tag and offset it comes from (dynamic, on the 6000XP image), and which computed registers use it.
- **Cross-model:** that the same frame field means the same quantity. That rests on the 12000XP's
  HMI and manual, and on the assumption that the two DSPs build the `0x49` frame the same way. The
  ARM side shows the two ARM parsers *expect* the same layout. The DSP side (`CCAA-xxxx12`) is not
  checked.

Options for the owner (not applied):

1. **Keep as is.** Note the trace in each file; ratings stay low.
2. **Count it as "firmware trace + Modbus PDF" → medium** (the scale's existing medium
   wording), for the rows in the §2 table and the computed rows in §3 whose inputs all come from it. It
   needs a rule change, because it carries the 12000XP's meaning across. A narrower form would count
   it only once the 6000XP DSP's frame builder is checked (open item 1).
3. Leave "traced" meaning LCD-traced (as now) whichever is chosen. The frame trace isn't an LCD trace.

## Open (hand-off)

1. **6000XP DSP side.** Confirm that `CCAA-xxxx12_dsp_251010_3` builds the `0x49` frame with the
   same tag layout (as docs/52 §8 did for `CEAA-xx09`: `FUN_000968b3` + `FUN_00092110` →
   `FUN_0009d051`). Needs the Ghidra C28x setup of docs/52's appendix. This would settle the IR 65/66
   swap too, and what IR 105 carries.
2. **End-to-end 6000XP wire test.** Port `test_usart2_frame_reaches_modbus` to the 6000XP addresses
   above (feed a CRC'd frame on USART2, read IR 12/15/18/20 back).
3. **USART1 peer** (6000XP PV, IR 1-3/64/67): which CPU sends frame `0x20004e58`.

## Test coverage

No test added. `tools/tag49_map.py` is a read-only analysis tool, not a test.
