# HR 90-91 — EPS output V/F set

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | values |
|---|---|---|---|
| HR 90 | EPSVoltageSet | 1 V | 208 / 220 / 230 / 240 / 200 / 127 on the 12000XP (the PDF's 277 is rejected; see below) |
| HR 91 | EPSFreqSet | 1 Hz | 50 / 60 |

## Side-effects of writing

**Off-grid (EPS) output voltage/frequency targets** — persisted to config flash
and pushed to the DSP (which generates the EPS output) in the config snapshot over
USART3 ([`docs/08`](../../08-arm-dsp-config-protocol.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 90 | EPSVoltageSet | EPS (off-grid) output voltage set | V | 1 | 0 | yes | high (enum: conflict with PDF on the value list) | no | medium (firmware: u16 `0x2000895a`; accepts exactly 202, 208, 220, 230, 240; no LCD field) | HMI trace |
| HR 91 | EPSFreqSet | EPS (off-grid) output frequency set | Hz | 1 | 0 | yes | very high | no | medium (firmware: byte `0x2000895d`; accepts 50 and 60; writing 60 also reloads the grid-protection defaults for 60 Hz; no LCD field) | HMI trace |

Enum values for HR 90 (register value → 12000XP HMI text), **all six rendered**:
`208` → `208/120 V`, `220` → `220/110 V`, `230` → `230/115 V`, `240` → `240/120 V`,
`200` → `200/100 V`, `127` → `127/220 V`. HR 91: `50` → `50Hz`, `60` → `60Hz`.

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| EPSVoltageSet (HR 90) | name | `EPSVoltageSet`, off-grid output voltage level (protocol p.19) | `EPS Voltage Set:` Settings › Application p1/4, row 1 | `EPS Voltage Set` (p.54, Fig 14.19, Application page 1/3); Monitor Center §16.2 (p.67, Fig 16.2) | very high |
|  | unit / scale | 1 V | register is the voltage in whole volts; HMI shows a fixed `NNN/NNN V` option string | V | very high |
|  | values / enum | `230, 240, 277, 208` | six options, each rendered: 208/120, 220/110, 230/115, 240/120, 200/100, 127/220 V (table above) | six options: 120/240, 127/220 three-phase, 100/200 split-phase, 120/208, 110/220, 115/230 | **conflict** (PDF ↔ firmware): HMI and manual agree on the six-option list (**high**); PDF's `277` is not accepted and PDF omits 220/200/127 |
|  | default | — | `220/110 V` (cold-boot config, HR 90 reads 220) | 110/220 (default as previously recorded from p.54) | high |
|  | write range | — | Modbus write accepts exactly {230, 240, 208, 220, 200, 127}, else exception 3; also rejected while status byte `0x2000d0e4+0xa0 == 2` (meaning of that state not identified) | — | medium (firmware only) |
| EPSFreqSet (HR 91) | name | `EPSFreqSet`, off-grid output frequency (protocol p.19) | `EPS Frequency Set:` Settings › Application p1/4, row 2 | `EPS Frequency Set` 60Hz / 50Hz (p.54, Fig 14.19) | very high |
|  | unit / values | 1 Hz, `50, 60` | `50Hz` / `60Hz`, both rendered | 60Hz, 50Hz | very high |
|  | default | — | `50Hz` on the cold-boot config (HR 91 reads 50) | 60Hz listed first (US-market manual) | conflict (cosmetic: image cold-boot default vs manual; a commissioned US unit is set to 60) |

### Trace evidence

- **Storage:** both live in one packed config byte `0x2000c86d` (`0x2000c85c+0x11`): bits 0-2 = EPS-voltage **code** 0-5, bit 3 = 60 Hz flag (bit 5 is HR 146 LineMode, see [HR146](HR146-LineMode.md)).
- **Modbus end:** HR getter `sub_0801d48c` case 90 reads `+0x11 & 7` and decodes through `sub_0801288a`: code `0→208, 1→220, 2→230, 3→240, 4→200, 5→127` (codes 6/7 → 230). Case 91 reads bit 3 through `sub_08012902`: `0→50, 1→60`. The write path in `sub_0801f596` checks the value is one of the six voltages / 50 or 60, re-encodes (`sub_080128c4` / `sub_08012920`) and stores the code / bit back into `+0x11`.
- **HMI end:** row drawers `sub_08008dc0` (voltage: `+0x11 & 7`, option table `0x0802ad00`, 6 × 10-char strings) and `sub_08008e2a` (frequency: bit 3, table `0x0802ad10`); their edit callbacks `sub_08008d34` / `sub_08008e08` write the same bits (`bfi` into `+0x11`). The option string index **is** the stored code, so register value ⇄ HMI text is fixed by the code table on both sides.
- **Render check:** seeded `+0x11` with codes 0-5 (alternating the 60 Hz bit) → Settings › Application p1 shows `208/120 V`, `220/110 V`, `230/115 V`, `240/120 V`, `200/100 V`, `127/220 V` in order, and `50Hz`/`60Hz` following bit 3.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 90 92 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

- **HR 90** (u16 `0x2000895a`, default 230) accepts exactly **202, 208, 220, 230 and 240**; any other value gets an exception.
- **HR 91** (byte `0x2000895d`, default 50) accepts **50 and 60**. Writing 60 does more than store it: the firmware rewrites the whole grid-protection table ([`HR025_062`](HR025_062-grid-protection.md#18kpv)) with 60 Hz values. The frequency trips become 57.50/61.50 Hz, the trip times 5, the derate points 60.25/62.00 Hz, and so on. HR 21 is rewritten too.
- No LCD variable carries either register, so hop 3 isn't traced.

### Terminology / discrepancies

- **HMI writes the pair larger-first** (`240/120 V`), the manual smaller-first (`120/240`); same option. The register value is the HMI's *first* number — L-L for split-phase options, but `127` (L-N) for the three-phase `127/220 V` option.
- **PDF vs firmware value list** (conflict above): the 18kPV PDF lists `277`; the 12000XP rejects it. Downstream maps should use the six firmware/HMI values.
- **DSP push encoding (resolved 2026-12):** the push byte is the config code itself. Capturing block 0 `0x1a` on the factory after each single HR 90 write gave `208→0, 220→1, 230→2, 240→3, 200→4, 127→5`. A write of 277 is rejected and leaves the default 220, so the byte reads `0x01`. That is where the earlier `277→1` in [block-00](../ARM-USART3-DSP/block-00-output-priority.md) came from; block-00 and our encoder (`dsp_eps_volt_sel`, `src/dsp/dsp_config.c`) are now corrected.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 90 (EPSVoltageSet):** HMI enum edit — [`test_hmi.c`](../../../tests/test_hmi.c) (`HR_EPS_VOLT_SET`, clamp + write).
- **DSP config-push (T10/T25):** HR 90 and HR 91 share the packed config-frame byte **block 0 @0x1a** (low byte of DSP `0xAD83`): HR 90 EPS voltage → the 3-bit config code (`208→0, 220→1, 230→2, 240→3, 200→4, 127→5`, factory-captured per value), HR 91 EPS frequency → bit `0x08` when 60 Hz (factory-decoded). Routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`), and the value byte-for-byte in `test_ours_matches_factory_absolute` (HR 90 = 127 → code 5). All six codes and the freq bit are locked in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md).
