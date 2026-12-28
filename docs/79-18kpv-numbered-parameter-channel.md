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

## Roles, from the reader functions

Reading each target's consumers in the DSP 0x2B code groups the numbers as
follows (the `FUN_…` cited are DSP word addresses in that image):

- **Integrator setpoint + gain + update cadence** — n 33, 41, 50 (`0x11a5f`–`0x11a61`),
  with n 42 / 45 a sibling pair. `FUN_0008b9ce` reads these as floats and runs an
  integrator: every n 41 windows it adds n 50 · (n 33 − input) to a clamped
  accumulator, and also sets a status bit when the input passes n 33 (clamped
  ≤ 400). `FUN_00091442` / `FUN_00091874` mirror it for a second one. (The *math*
  is clear; the input is supplied from the command-channel-adjacent region and the
  caller is reached indirectly, so whether this drives the live stage or computes a
  monitored estimate is unresolved.)
- **Scale / calibration factors** — n 27, 28 (`0x11a96/97`), n 19, 20, 29, 30
  (`0x12801`–`0x12804`) and n 21 (`0x127ae`): read with unsigned multiplies in
  `FUN_00089ddd` / `FUN_00089bfd` and `FUN_0009e9e9` / `FUN_0009e98a` — per-quantity
  scaling constants.
- **Float coefficients** — n 5, 6, 9, 10, 45, 54 (`0x12ba9`–`0x12bbe`): stored both
  raw and as a scaled float (÷32 or ÷1024), consumed by the control math
  (`FUN_00084dc2/e86/f4e`, `FUN_0009eaee`, `FUN_00091564`, `FUN_0009c3e6`).
- **Mode word** — n 22 (`0x11a56`): a bit field tested or altered in ~280 places;
  the written value 1–11 selects which bits are set or cleared.
- **Report buffer** — n 51 (`0x12eb0`): a 14-word block the read-out operation `'T'`
  (`FUN_00093c91`) reports; the write also clears it.
- **Sampling-channel selectors** — n 96–99 (`0x11aa6`–`0x11aa9`): the four channel
  sources the sampling engine reads.
- **Settings struct** — n 1–4, 7, 8, 11–18, 23–26, 31, 32, 35, 37, 44, 49
  (`0x155c`–`0x1574`): one contiguous block, read via a base pointer by the main
  control and report functions (`FUN_000956a6`, `FUN_00089ddd`, `FUN_00095322`,
  `FUN_000959e0`, `FUN_0009c3e6`, `FUN_0009e9e9`).
- **Direct register / bit writes** — n 38, 39, 40, 48: these stubs set bits or
  write a hardware register according to the value, rather than storing a word.

So the settable set is a factory calibration / service surface: integrator
setpoints with their gains and update cadence, scaling factors, control
coefficients, a mode word, the sampling selectors, and one contiguous settings
struct.

## Best-effort names

Inferred from each value's role in the control math and its consumers. Confidence
is High / Medium / Low; exact physical channels (which voltage, current or power)
are **not** claimed where the evidence doesn't support it.

| n | best-effort name | conf. | basis |
|---|---|---|---|
| 19, 20, 29, 30, 21 | energy / charge accumulation scale factors | M | `FUN_0009e9e9` averages a term and multiplies by these into a wide running counter |
| 33 | an integrator setpoint | M | subtracted from an input in `FUN_0008b9ce` (purpose of the loop unresolved) |
| 50 | that integrator's gain | M | multiplies the error term |
| 41 | that integrator's update cadence (windows per step) | M | gates the step counter |
| 42, 45 | a second integrator's gain / limit | L | `FUN_00091442` / `FUN_00091874` mirror the pattern |
| 5, 6, 9, 10 | fixed-point control coefficients | M | stored raw **and** as ÷32 / ÷1024 floats for the control math |
| 27, 28 | multiplicative scale / gain factors | M | read with unsigned multiplies in `FUN_00089ddd` / `FUN_00089bfd` |
| 22 | a control mode / enable word | H | ~280 bit tests; the value 1–11 selects which bits change |
| 51 | the 14-word block read out by page `'T'` | H | reported by `FUN_00093c91`, cleared on write |
| 96–99 | the four sampling-channel source selectors | H | read by the sampling engine |
| 1–4, 7, 8, 11–18, 23–26, 31, 32, 35, 37, 44, 49 | fields of one contiguous settings struct (`0x155c`–`0x1574`) | H (struct) / L (per field) | read via a base pointer by the main control and report functions |
| 38, 39, 40, 48 | direct register / bit controls | M | the stubs poke a hardware register or toggle bits by value |

The parallel **read** surface helps anchor these: the getter table `0x0a3ad8`
pulls its signals from two measurement blocks (≈ `0x14a8`–`0x14d6` and
≈ `0x11b9a`–`0x11c1e`) — the live measured quantities the settable values act on.

## Why exact physical channels cannot be pinned by emulation here

The obvious way to attach a named physical channel (this voltage, that current) to
each value would be to seed every DSP measurement word, let the DSP build its
output-register telemetry, run the matching parser on the host side, and read
which register each value lands in. That method works on the sibling model, but it
**does not transfer to the 18kPV**, for an architectural reason confirmed in this
image:

- The DSP's two host-facing links carry almost nothing. One is host→DSP only
  (configuration push plus firmware update). The other sends just the DSP's
  working-state byte (`DAT_0001230e`) and a 2-bit flag — no voltages, currents,
  frequency or power.
- There is **no rich measurement frame builder** in the DSP at all. The DSP's own
  measurements never leave it for the host processor directly; the host's
  PV / grid / frequency registers are populated from a *separate* measuring
  controller, not from these DSP variables.

So there is no DSP-variable → output-register mapping to emulate for this model,
and the integrator/accumulator outputs the settable values drive are read only by
their own compute paths (confirmed: the accumulator's and integrator's result
words have no other consumers in the image). The names therefore rest on the
control-math role, as tabled above. Pinning a value to a named physical quantity
would need the separate measuring controller's image or a live bus capture — not
an emulation harness. The byte-by-byte roles inside the `0x155c`–`0x1574` struct
remain reachable the ordinary way, by reading each field's consumer further.

## Rerun

The docs/56 C28x environment builds here directly: fetch Ghidra 12.1.2 and the
`outlandnish/ghidra-tms320c28x` module (the docs/56 recipe), compile Sleigh,
apply `tools/ghidra/c28x-module-fixes.patch`, and import the DSP 0x2B image with
`SetupF28377D.java CPU1` + `SeedFunctions.java`, base `0x80000`. Start from the
dispatcher at word `0x94fb0`, the value-write handler `0x94bf0`, the write jump
table at `0x0a4a14`, and the getter table at `0x0a3ad8`. The ARM App was read as
STM32/Thumb for the HR 1111/1112 handlers named above.
