# DSP SCI-A → (peer unknown)

**Authoritative** for this link. Research trail:
[`docs/23`](../23-dsp-sci-a-crosscheck-handoff.md) (primary),
[`docs/29`](../29-safety-cpu.md).

A **text console**: it answers short commands with readings. Most likely for a PC or factory test tool, but nothing in the image names the
peer. It is neither the ARM telemetry link nor the safety-CPU cross-check. Commands and answers below are for the 12000XP (`CEAA-xx09`).

> **Correction.** Earlier versions called this port a bulk memory dump. The image can send a buffer of logged samples, but the port is
> first of all this console.

## Endpoints

| end | port | confidence |
|---|---|---|
| TI C2000 Control DSP | **SCI-A** (TXBUF ptr `DAT_0000aefc`) | ✔ exists (DSP image) |
| peer | **unknown** | ? |

## Physical

- **TTL, ~9600 baud** (SCI-A/C `BRR ≈ 0x186`; the DSP's only 19200 port is
  SCI-B).

## Framing

A command is letters and digits ended by CR, at most 80 bytes. The port sends nothing on its own (emulated).

| command | answer (emulated) |
|---|---|
| `Q1` | `(` and 34 numbers: `(9 150 150 5199 0 0 0 3126 …`. The first is the DSP's version, the fourth the battery in 0.01 V |
| `Q5` | `(` and 14 numbers |
| `Q7` | `(` and 11 numbers |
| `Q3`, `Q4` | only the command itself, in the idle state tried |
| `QD` | in the code; no answer when tried |

There are also commands that set things (static, not tried: one drives the GPIO26 output relay). `(` and `Q1` resemble the text protocol of many
UPSs and off-grid inverters. Try it: `Dsp.console("Q1")` in [`dsp_link.py`](../../tools/dsp_link.py); test: `test_console_answers_on_the_text_port`.

## Why this matters (the refutation)

USART2 was once suspected to be a direct DSP SCI (SCI-A). That is **refuted**:

- The DSP builds the type-1/BE telemetry frame (mode byte at `+4`, builder
  `FUN_00096EE8`) and transmits it on **SCI-B (= USART3)**, writing
  `DAT_0000aefe` (SCI-B TXBUF) — not SCI-A.
- SCI-A's traffic is the text above.
- Baud decides it: the DSP has exactly one 19200 port (SCI-B), already = USART3.

So the DSP's serial roles, across both models, are: **SCI-A** = text console (peer
unknown), **SCI-B** = [`ARM-USART3`](ARM-USART3-DSP/README.md), **SCI-C** =
[`DSP-SCI-C`](DSP-SCI-C-safety.md) (safety CPU, 18kPV only: the 12000XP's chip
has no SCI-C, [docs/83](../83-dsp-chips.md)).

## Open

- SCI-A's peer and pins, what most of the numbers are, and the sample buffer it can send.
- Both DSP images on hand expose one 19200 port; a dedicated SCI-A telemetry TX
  on an un-analyzed MPPT/3-phase DSP build cannot be excluded outright, but is
  absent from both images.
