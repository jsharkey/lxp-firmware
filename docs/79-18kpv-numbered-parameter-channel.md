# docs/79 — HR 1111/1112 on the 18kPV: setting a numbered DSP control value

The 18kPV's holding registers HR 1100–1116 are a small text channel between the
ARM and the DSP. This note is about the pair that **sets a value**: HR 1111
picks a numbered DSP control value and HR 1112 supplies the new number for it.
The question here is *which values these can reach and what they mean* — looked
at from the DSP side.

Short version: we can pin down the **mechanism, the acceptance rules, and the
wire format** exactly; we **cannot yet attach a meaning to each number** from
within this working copy, because that mapping lives in the DSP's own code and
reading it needs the C28x research environment described in
[`docs/56`](56-6000xp-dsp-ingest-vs-12000xp.md) ("Ghidra setup used"), which is
not set up here.

> **Static reads only.** Everything below was read out of the App and DSP code.
> Nothing was run in an emulator and nothing was tried on a real unit.

## Images

| side | version | image | how it was flattened |
|---|---|---|---|
| ARM App | 0x2A | `FAAB-2Axx_20261012_App` | `tools/hex2bin.py` (STM32, true flash addresses) |
| DSP | 0x2B | `FAAB-xx2B_Para075_20260928` | `tools/dsp_hex2bin.py --byte-addressed` (C28x, word addresses from `0x80000`) |

ARM addresses below are STM32 flash addresses. DSP addresses are **word**
addresses in the flat DSP image. The images stay out of this tree; only the
facts read from them are recorded here.

## What HR 1111/1112 do (ARM side, read in the App 0x2A code)

The App exposes these two registers as a *staging pair* and then builds a short
text message to the DSP from them.

| register | role | accepts | staged at (RAM) | handler |
|---|---|---|---|---|
| HR 1111 | the **number** of the DSP control value to change | 0–99 | `0x2000f4ff` | `0x08021124` |
| HR 1112 | the **new value** for it | 0–9999 | `0x2000f36e` | `0x0802114e` |

- Both writes are **gated by HR 1115** (see below). A write to either register is
  refused unless an accepted code is present in HR 1115.
- The outbound message to the DSP packs the number as a **2-digit** text field
  and the value as a **4-digit** text field. The App's formatter
  (`0x08020e62` → `0x08020e0e`) converts each to zero-padded, right-justified
  ASCII decimal, so the channel as a whole is a **plain-text** protocol, not a
  binary one. The message is built at `0x080210a8` and handed to the ARM→DSP
  link via the function pointer at `[0x2000ec94 + 0x14]`.
- The DSP's answers for this channel come back over Modbus function `0x07`, and
  HR 1116 reports the transfer state.

### The HR 1115 code gate (`0x08020f58`)

HR 1115 is compared against **two accepted code values**. One yields acceptance
mode 1, the other acceptance mode 2; any other value leaves the pair refused.
The two code values are **not reproduced in this note.**

The two modes differ in one behaviour:

| mode | staging HR 1111 / HR 1112 | explicit send (HR 1114 = 4) | on writing HR 1112 |
|---|---|---|---|
| 1 | accepted | accepted | value is staged only |
| 2 | accepted | accepted | the send is performed **immediately** |

So under mode 2, a single write to HR 1112 both stages the value **and** sends
it to the DSP in one step (`0x08021172` → the send handler `0x08020f80`). Under
mode 1 the value is staged and the send is a separate HR 1114 = 4 step.

Because these writes change live control-loop values on a running power stage,
this is a factory calibration / service facility, not a register a normal
monitoring client would touch.

## DSP side (read in the DSP 0x2B code)

The channel's DSP-side message handler is at word `0x94fb0`.

**The 0–99 index is shared.** The same "pick a number 0–99" range is used both
by HR 1111 (the value to change) and by the channel's four read-back selectors
(the four values you can ask the DSP to report, HR 1104–1107). The bound check
`number ≤ 99` appears in exactly five places in the DSP image: the four
read-back selectors at words `0x9223d / 0x9224d / 0x9225d / 0x9226d`, and once
in the message handler at word `0x94e8f`. In other words, "which value" is one
shared numbering for both reading and setting, routed through shared selection
code. That selection is a computed/dispatched lookup inside a helper (it is
**not** a flat table of addresses — a scan for one came back empty), which is
the part that still needs the C28x environment to resolve.

**The read-out pages.** The handler also contains a 20-way dispatch (word
`0x94fb6`) that selects a status read-out page by an ASCII character (this is
what HR 1113 carries; its start value `49` is the character `1`). Each page has
its own formatter. This is the channel's *observe* surface — the set of pages
the DSP can print — and the signals these pages show very likely overlap the
numbered values that can be set.

| page char | formatter (word) | page char | formatter (word) |
|---|---|---|---|
| `1` | `0x082643` | `A` | `0x08322c` |
| `2` | `0x0827c0` | `B` | `0x08326f` |
| `3` | `0x084a97` | `C` | `0x08391d` |
| `5` | `0x082968` | `D` | `0x084b56` |
| `6` | `0x082adc` | `E` | `0x0833c0` |
| `7` | `0x082c69` | `F` | `0x0834e7` |
| `8` | `0x082de1` | `G` | `0x083622` |
| `9` | `0x082f4d` | `M` | `0x083a5a` |
| `Q` | `0x083dae` | `P` | `0x083762` |
| `S` | `0x084bf0` | `T` | `0x083c91` |

(There is no `0` and no `4` page; 20 pages in all.)

## What we could not derive here

The **meaning of each number 0–99** — i.e. which control-loop value (a
reference, a gain, a limit, …) each one reaches — is not recoverable from this
working copy. It is decided inside the DSP's own selection code, and reading
that needs the C28x research environment from
[`docs/56`](56-6000xp-dsp-ingest-vs-12000xp.md).

What we can say generically: each number addresses one of the DSP's numbered
control values, and the value is carried as a raw integer 0–9999 (the DSP
applies its own scaling). These are power-stage control values, so they are a
calibration/service surface rather than ordinary settings.

## Handoff

With the C28x research environment of [`docs/56`](56-6000xp-dsp-ingest-vs-12000xp.md)
set up against the DSP 0x2B image (`FAAB-xx2B_Para075`):

- **Resolve number → value.** Follow the message handler at word `0x94fb0` and
  the read-back selector at word `0x92230` from the `number ≤ 99` check
  (`0x94e8f`) through the shared selection helper to the DSP variable each number
  reaches. Identify that variable by the other code that reads and writes it
  (the method used elsewhere for DSP state).
- **Read the pages.** Walk the 20 read-out formatters (`0x082643` … `0x084bf0`)
  and recover the labels they print. Those labels name the observable signals
  and are the most direct route to naming the settable numbers.

## Rerun

Flatten the two images with the tools named in the Images table, then work them
with the C28x setup of `docs/56`. The ARM App was read as STM32/Thumb with a
disassembler; the DSP image is C28x. The addresses above are the entry points to
start from.
