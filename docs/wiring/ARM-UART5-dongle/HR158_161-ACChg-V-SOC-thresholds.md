# HR 158-161 — AC-charge start/end thresholds (battery voltage / SOC)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | spec range | default (07 boot) | note |
|---|---|---|---|---|---|
| HR 158 | ACChgStartVolt | 0.1 V | 384-520 | 464 (46.4 V) | AC charge starts at/below this battery voltage |
| HR 159 | ACChgEndVolt | 0.1 V | 480-590 | 480 (48.0 V) | AC charge stops at this battery voltage |
| HR 160 | ACChgStartSOC | % | 0-90 | 20 | AC charge starts at/below this SOC |
| HR 161 | ACChgEndSOC | % | 20-100 | 100 | AC charge stops at this SOC |

The voltage pair is used when **AC Chg Based On** (HR 120 `stSysEnable` bits 1-3,
`ACChgType`; see [`HR120`](HR120-SysEnable.md)) selects a battery-voltage mode,
the SOC pair when it selects a SOC mode — the PDF says each pair is "valid after
selecting ACChg according to voltage / SOC". These are the AC-charge counterpart
of the generator-charge thresholds in [`HR194_198`](HR194_198-generator-charge.md)
(same ranges, same 46.4 V / 48.0 V / 20 % / 100 % defaults).

## Where it lives

Main settings struct (`0x2000c85c`, config-flash slot 0):

| reg | RAM | struct offset | width |
|---|---|---|---|
| HR 158 | `0x2000c8ee` | `+0x92` | u16 |
| HR 159 | `0x2000c8f0` | `+0x94` | u16 |
| HR 160 | `0x2000c8f2` | `+0x96` | u8 |
| HR 161 | `0x2000c8f3` | `+0x97` | u8 |

The HR getter (`sub_0801d48c`) serves all four as raw copies (bit-walk: every RAM
bit maps 1:1 to the register). Readers besides the HMI and the dongle:
`sub_08012cd8`, `sub_08013808` (settings/DSP-push family), `sub_080246a0`,
`sub_08024ffc`, `sub_08034e14` — the charge-control consumers are not unwound here.

## Side-effects of writing

Not characterised in this doc. The [`HR162_165`](HR162_165-BatLow-discharge-cutoff.md)
T17 sweep notes the write handler accepts HR 158-161 within the published spec
ranges, but no boundary vectors are pinned in `wrsem_expected.py`. Whether they
persist to the config flash (slot-0 offsets) is not pinned in `SETTINGS_MAP`.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 158 | ACChgStartVolt | AC charge start battery voltage | V | 0.1 | 1 | yes | very high | yes | high (PDF + LCD AC-charge page `Start AC charge Volt (V)`, 0.1 V; writes 400-540) | HMI trace |
| HR 159 | ACChgEndVolt | AC charge end battery voltage | V | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Stop AC charge Volt (V)`, 0.1 V; writes 420-590) | HMI trace |
| HR 160 | ACChgStartSOC | AC charge start SOC | % | 1 | 0 | yes | very high (drawer trace here; render by the hr-charge group) | yes | high (PDF + LCD `Start AC charge SOC(%)`; writes 0-90) | HMI trace |
| HR 161 | ACChgEndSOC | AC charge end SOC | % | 1 | 0 | yes | very high (drawer trace here; render by the hr-charge group) | no | low (not served: reads constant 0, writes refused) | HMI trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ACChgStartVolt (HR 158) | name | `ACChgStartVolt`, AC-charge start battery voltage (protocol p.24) | `AC Charge Battery Voltage:` row, `Start:` sub-field — Settings › Charge p2, shown when AC Chg Based On is a voltage mode | "AC Chg Based On: According to Bat Volt" — start charge voltage (p.56, Fig 14.23); Bat Volt and Time (p.57) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (field-table fmt shared with the other 0.1 V rows) | V | very high |
|  | range / default | 384-520 | editor upper bound clamps to End (HR 159) and 570 (`0x23a`) | 38.4-57 V start; default 46.4 V is the 07 boot value | high (PDF max 52.0 V vs manual/HMI 57 V — see discrepancies) |
| ACChgEndVolt (HR 159) | name | `ACChgEndVolt` (protocol p.24) | `End:` sub-field of the same row | end charge voltage (p.56, p.57) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp | V | very high |
|  | range / default | 480-590 | — | 48-59 V | very high |
| ACChgStartSOC (HR 160) | name | `ACChgStartSOC` (protocol p.24) | `AC Charge Battery SOC :` row, `Start:` sub-field — Charge p2 in a SOC mode | "According to Bat SOC" start charge SOC (p.56); SOC and Time (p.57) | very high |
|  | unit / scale | % | 1 %, 0 dp | % | very high |
|  | range | 0-90 | — | 1-90 % | high (PDF 0 vs manual 1 low bound) |
| ACChgEndSOC (HR 161) | name | `ACChgEndSOC` (protocol p.24) | `End:` sub-field of the SOC row | stop charge SOC (p.56) | very high |
|  | unit / scale | % | 1 %, 0 dp | % | very high |
|  | range | 20-100 | — | 20-100 % | very high |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c` cases 158/159 read u16 `0x2000c8ee`/`0x2000c8f0`, cases 160/161 read bytes `0x2000c8f2`/`0x2000c8f3`; all raw (probe `0x1234 → 0x1234` / `0x34 → 0x0034`; bit-walk 1:1).
- **HMI end:** the Settings field table (`0x200008d0`, 0x1c-byte entries, label at `+8`, value-drawer at `+0xc`) has entries 81-86 = `AC Charge Battery Voltage:` / `Start:` / `End:` / `AC Charge Battery SOC :` / `Start:` / `End:`. Their drawers: `sub_08008e5c` (Start V, value `0x2000c8ee`), `sub_08008e80` (End V, `0x2000c8f0`), `sub_08008ec8` (Start SOC, `0x2000c8f2`), `sub_08008efa` (End SOC, `0x2000c8f3`) — the same RAM the getter serves.
- **Render check:** seeded HR 120 `ACChgType` (`0x2000c88f` bits 1-3) = 2 plus `0x2000c8ee = 471`, `0x2000c8f0 = 553` → Settings › Charge p2 shows `AC Chg Based On: According to Bat Volt`, `AC Charge Battery Voltage: Start: 47.1V End: 55.3V`. The SOC-mode render (`ACChgType` = 3, `0x2000c8f2/3 = 17/93`) produced a blank screen in the harness (not a firmware finding), so HR 160/161 rest on the drawer trace. The hr-charge group independently render-proved HR 160/161 on the same page.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 158 162 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 158 | u16 `0x20008a4a` | `5152` | AC-charge page (p21, p29) `Start AC charge Volt (V)`, s16 2.1 |
| HR 159 | u16 `0x20008a14` | `5175` | p21/p29 `Stop AC charge Volt (V)`, s16 2.1 |
| HR 160 | byte `0x20008a49` | `5143` high byte | p21/p29 `Start AC charge SOC(%)`, u8 3.0 |

- **HR 161 (end SOC) isn't served on the 18kPV:** it reads 0 and writes are refused. The 12000XP serves it.
- **Write limits (defaults loaded):** 400-540, 420-590 and 0-90.

### Terminology / discrepancies

- PDF `ACChg…Volt/SOC` vs HMI "AC Charge Battery Voltage/SOC Start/End" vs manual "start/end charge voltage/SOC" — same settings.
- **Range conflict (start voltage):** PDF caps HR 158 at 52.0 V; the manual (and the HMI clamp at 57.0 V) allow up to 57 V. Not black-box tested over Modbus.
- HR 120 `ACChgType` value 2 renders as `According to Bat Volt` (enum order per the manual p.55: Disable, Time, Bat Volt, Bat SOC, Volt and Time, SOC and Time).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **No test yet.** HR 158-161 are not in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.
