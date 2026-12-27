# docs/79 — HR 1111/1112 on the 18kPV: setting a numbered DSP control value

The 18kPV's holding registers HR 1100–1116 are a small text channel between the
ARM and the DSP. This note is about the pair that **sets a value**: HR 1111
picks a numbered DSP control value and HR 1112 supplies the new number for it.
The question is *which values these can reach and what they mean* — looked at
from the DSP side, where the numbering is actually resolved.

Using the C28x research environment described in
[`docs/56`](56-6000xp-dsp-ingest-vs-12000xp.md) ("Ghidra setup used"), the DSP
0x2B image decompiles cleanly, so the number→target map below is read straight
out of the DSP code.

> **Static reads only.** Everything below was read out of the App and DSP code
> (the DSP via the docs/56 environment). Nothing was run against a real unit.

## Images

| side | version | image | how it was flattened |
|---|---|---|---|
| ARM App | 0x2A | `FAAB-2Axx_20261012_App` | `tools/hex2bin.py` (STM32, true flash addresses) |
| DSP | 0x2B | `FAAB-xx2B_Para075_20260928` | `tools/dsp_hex2bin.py --byte-addressed` (C28x, word addresses from `0x80000`) |

ARM addresses are STM32 flash addresses; DSP addresses are **word** addresses in
the flat DSP image. The images stay out of this tree; only the facts read from
them are recorded here.

## What HR 1111/1112 do (ARM side)

The App stages the pair and then builds a short **plain-text** message for the DSP.

| register | role | accepts | staged at (RAM) | handler |
|---|---|---|---|---|
| HR 1111 | the **number** of the DSP value to change | 0–99 | `0x2000f4ff` | `0x08021124` |
| HR 1112 | the **new value** for it | 0–9999 | `0x2000f36e` | `0x0802114e` |

- Both writes require an accepted code in HR 1115 (two accepted code values give
  two acceptance modes; under the second mode, writing HR 1112 also performs the
  send in one step). The code values are **not reproduced here.**
- The message carries the number as a **2-digit** field and the value as a
  **4-digit** field (zero-padded ASCII, formatter `0x08020e62`).

## DSP side — how the number is resolved

A command-character dispatcher at DSP word `0x94fb0` routes each message by a
leading character to one of ~20 operations. Two matter here:

- operation **`'3'`** (`FUN_00094a97`) — configures the sampling/recording set
  (trigger source, four channels, divider, sample count);
- operation **`'S'`** (`FUN_00094bf0`) — the **value-write** operation that
  HR 1111/1112 drive.

`FUN_00094bf0` parses the 2-digit number into `n` (0–99) and the 4-digit value
into `v` (0–9999), then:

- **n = 1…54** → an indexed jump table at word `0x0a4a14` (entry `n−1`), each
  entry a small stub that stores `v` into one specific DSP word;
- **n = 94, 95** → two more words (`0x11ab9`, `0x11aba`);
- **n = 96…99** → the four sampling-channel source selectors (`0x11aa6…0x11aa9`,
  each clamped 0–99);
- **n = 0 and n = 55…93** → no effect (no stub), and table slots 43, 52, 53 go to
  a do-nothing default.

The read-back/sampling side uses a parallel **getter table at word `0x0a3ad8`**,
indexed by the same 0–99 number: `(*(&table + n·2))()` returns signal `n`'s
value. `FUN_00094ea0` is the sampling engine that walks it. So one 0–99 numbering
serves both reading (`0x0a3ad8`) and writing (`0x0a4a14`).

## The write map (n → DSP word), read from the stubs

Store type is a 16-bit word unless noted. "+scaled float" means the stub also
writes a floating-point copy (the value divided by the noted constant), used by
the control math.

**Contiguous settings block (low RAM `0x155c`–`0x1574`)**

| n | word | n | word | n | word | n | word |
|---|---|---|---|---|---|---|---|
| 1 | 0x155c | 12 | 0x1565 | 17 | 0x156c | 35 | 0x1570 |
| 2 | 0x155d | 23 | 0x1566 | 18 | 0x156d | 36 | 0x1570 |
| 4 | 0x155e | 25 | 0x1567 | 31 | 0x156e | 37 | 0x1571 |
| 24 | 0x155f | 13 | 0x1568 | 32 | 0x156f | 49 | 0x1573 |
| 3 | 0x1560 | 14 | 0x1569 |  |  | 44 | 0x1574 |
| 26 | 0x1561 | 15 | 0x156a |  |  |  |  |
| 7 | 0x1562 | 16 | 0x156b |  |  |  |  |
| 8 | 0x1563 |  |  |  |  |  |  |
| 11 | 0x1564 |  |  |  |  |  |  |

**Scaled-coefficient block (`0x12ba9`–`0x12bbe`)** — each writes a byte and a float copy

| n | word | scaled float |
|---|---|---|
| 9 | 0x12ba9 | ÷1024 → 0x12bb4 |
| 10 | 0x12baa | ÷1024 → 0x12bb6 |
| 5 | 0x12bab | ÷32 → 0x12bb8 |
| 6 | 0x12bac | ÷1024 → 0x12bba |
| 45 | 0x12baf | +scaled float |
| 54 | 0x12bbe | +scaled float (also writes 0x11ab9) |

**Other words**

| n | word | note |
|---|---|---|
| 21 | 0x127ae | read by `FUN_0009e98a` / `FUN_0009e9e9` |
| 34 | 0x127fe |  |
| 30 | 0x12801 |  |
| 29 | 0x12802 |  |
| 20 | 0x12803 |  |
| 19 | 0x12804 |  |
| 22 | 0x11a56 | value 1–11 selects which bits of this word are set/cleared (a mode field) |
| 33 | 0x11a5f | compared as a float threshold in `FUN_0008b9ce` / `FUN_0008c4ef` (clamped ≤ 400) |
| 41 | 0x11a60 |  |
| 50 | 0x11a61 |  |
| 42 | 0x11a62 |  |
| 27 | 0x11a96 |  |
| 28 | 0x11a97 |  |
| 46 | 0x11ea9 |  |
| 47 | 0x11dda |  |
| 51 | 0x12eb0 | also clears the 14-word block `0x12eb0`–`0x12ebd` |
| 94 | 0x11ab9 |  |
| 95 | 0x11aba |  |
| 96–99 | 0x11aa6–0x11aa9 | the four sampling-channel source selectors (clamped 0–99) |

**Value-gated / peripheral stubs** — n = 38, 39, 40, 48 don't store a plain word;
their stubs toggle bits or write a hardware register according to `v`.

## What is derived, and what is left

- **Derived (verified):** the full routing above — which number reaches which DSP
  word, the store type, and the float scaling where present. These are the
  settable values; the numbers not listed have no effect.
- **Left to label:** the *purpose* of each target word (what role it plays in the
  control math). The addresses cluster into a contiguous settings block, a set of
  scaled coefficients, and a handful of threshold/mode words — consistent with a
  factory calibration / service surface — but attaching a specific functional
  name to each word is the remaining step.

## Handoff

With the docs/56 environment against DSP 0x2B:

- **Name each word.** For every target above, trace its *readers* in the
  decompiled DSP (`FUN_…` that read it) to label its role, following the method
  already used for DSP state elsewhere. Several (e.g. `0x127ae`, `0x11a5f`) already
  point at specific reader functions.
- **Label the read-out operations.** Walk the getter table at `0x0a3ad8` and the
  ~20 dispatcher operations to name the signals the channel can report.

## Rerun

The docs/56 C28x environment builds here directly: fetch Ghidra 12.1.2 and the
`outlandnish/ghidra-tms320c28x` module (the docs/56 recipe), compile Sleigh,
apply `tools/ghidra/c28x-module-fixes.patch`, and import the DSP 0x2B image with
`SetupF28377D.java CPU1` + `SeedFunctions.java`, base `0x80000`. Start from the
dispatcher at word `0x94fb0`, the value-write handler `0x94bf0`, the write jump
table at `0x0a4a14`, and the getter table at `0x0a3ad8`. The ARM App was read as
STM32/Thumb for the HR 1111/1112 handlers named above.
