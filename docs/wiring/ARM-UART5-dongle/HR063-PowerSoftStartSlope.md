# HR 63 — PowerSoftStartSlope (loading rate)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md). Spec-only (`idx`) register documented under T26.

| reg | name | unit | note |
|---|---|---|---|
| HR 63 | PowerSoftStartSlope | ‰/min | power ramp (soft-start) rate |

The **soft-start loading rate**: how fast the inverter ramps its output power after
start-up or after a disturbance, in per-mille of rated power per minute. A grid-support
parameter (gentle re-connection), sitting just below the grid-code protection block
(HR 25-62) in the map.

## Classification / provenance

**Persisted setting (factory default, ours-gap).** HR 63 shows **"known-diff: no HR
default"** in the T23 sweep ([`regsweep_expected.py`](../../../tests/regsweep_expected.py))
— the factory powers up with a provisioned ramp rate while ours boots `0`, and it is
not yet in our persistence map ([`settings_map.h`](../../../include/inv/settings_map.h)):
a **settings-defaults gap** (T03/T12), not a live/computed register.

**Factory encoding (ceaa-07xx trace):** the factory keeps HR 63 in **one byte**
(`0x2000cd64`) holding *value ÷ 10*. A write of 0-1000 is accepted and stored as
`value/10` (truncated). A read returns `byte × 10`, so read-back is quantised to
steps of 10 ‰/min. Writes ≥1001 → exception 3. Default byte is 10, so HR 63 reads
**100**. On config load, a byte >100 is reset to 10. So the factory's working range
is **0-1000 ‰/min**, not the PDF's 1-4000.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | power soft-start (loading) rate | ‰/min | 1 (factory resolution 10) | 0 | no | conflict (range); name/unit low | no | medium (firmware: u16 `0x20008950`, writes 0-60000; no LCD field) | EG4-18KPV-12LV-Modbus-Protocol.pdf |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| PowerSoftStartSlope (HR 63) | name | `PowerSoftStartSlope`, loading rate as % power per minute (protocol p.18) | not on any screen; no HMI reader of `0x2000cd64`; no label string | not mentioned (LCD §14, Monitor Center §16 pp.65-72) | low |
|  | unit / scale | ‰/min, raw | — (firmware: register = byte × 10) | — | low (unit PDF only; ×10 encoding firmware-traced) |
|  | range / default | 1-4000 | — (firmware: write window 0-1000, default 100, sanitizer >1000 → 100) | — | conflict — PDF max 4000 is rejected by the factory |

### Trace evidence

- **Modbus end (read):** getter `sub_0801d48c` @`0x0801da96`: `ldrb [0x2000cd64]` then `smulbb ×10` (probe `0x34 → 0x0208`). Boot value 100.
- **Modbus end (write):** writer `sub_0801f596` @`0x08020760`: reject `≥0x3e9` (1001) with exception 3, else `sdiv /10` → `strb 0x2000cd64`, then set the change flag.
- **Defaults / sanitizer:** `sub_08012f06` stores byte 10. `sub_08013808` resets a byte ≥101 to 10.
- **HMI end:** `tools/ramxref.py 0x2000cd5c 0x2000cda0` — no HMI function touches `0x2000cd64`.
- **Render check:** not applicable.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 63 64`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 63 is stored at `0x20008950`. It accepts 0-60000 and refuses anything above. No VP carries it.

### Terminology / discrepancies

- PDF unit "‰/min" next to a description of "percent power increase per minute". The two are inconsistent by a factor of 10, and nothing on the 12000XP decides which is right.
- **Range/resolution conflict:** PDF 1-4000 vs factory 0-1000 in steps of 10. A write of e.g. 255 reads back as 250. Ours boots 0 (known-diff above); to match, ours needs default 100 and the ÷10 byte store.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Whole-surface parity (T23):** HR 63 is read on both images and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py) — a tracked
  **known-diff: no-default** (ours boots 0). Adding it to the T03 `SETTINGS_MAP`
  persistence vectors (and our persistence map) is the follow-on.
