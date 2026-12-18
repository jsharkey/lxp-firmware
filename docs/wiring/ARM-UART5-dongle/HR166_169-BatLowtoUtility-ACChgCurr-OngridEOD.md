# HR 166-169 — battery-low-to-utility (not served), AC-charge current, on-grid EOD voltage

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | spec range | 07 boot | note |
|---|---|---|---|---|---|
| HR 166 | BatLowtoUtilityVoltage | 0.1 V | 444-514 | 0 | **not served** on ceaa-07xx (constant 0) |
| HR 167 | BatLowtoUtilitySOC | % | 0-100 | 0 | **not served** on ceaa-07xx (constant 0) |
| HR 168 | ACChgBatCurrent ("ACCharge Bat Current") | 1 A | 0-140 | 30 | HMI `AC Charge Battery Current` |
| HR 169 | OngridEOD_Voltage | 0.1 V | 400-560 | 420 (42.0 V) | HMI `On Grid EOD Volt` |

- **HR 166/167** are the 18kPV's "battery low → switch to utility" thresholds. The
  12000XP is off-grid-first and its getter returns a constant 0 for both; no HMI
  field reads a matching RAM.
- **HR 168** is the battery charge current used when charging from AC (the AC-charge
  sibling of `MaxGenChgBatCurr`, [HR 198](HR194_198-generator-charge.md), which uses
  the same ÷10 storage).
- **HR 169** is the on-grid end-of-discharge *voltage*; its SOC sibling (`On Grid EOD
  SOC`) is **HR 105 `EOD`** ([`HR105`](HR105-EOD.md)), not a register in this file.

## Where it lives

| reg | RAM | struct offset | storage | served as |
|---|---|---|---|---|
| HR 166 | — | — | — | constant 0 (`reads=[]`) |
| HR 167 | — | — | — | constant 0 (`reads=[]`) |
| HR 168 | `0x2000c8ec` | settings `+0x90` | u16, **0.1 A** | RAM ÷ 10 (probe `0x1234 → 0x01d2`) |
| HR 169 | `0x2000c903` | settings `+0xa7` | u16 (unaligned), 0.1 V | raw |

The HMI editor for HR 169 bounds it to `[max(HR 100 CutVoltDischg, 40.0 V), 58.0 V]`
(`sub_08009e50`); the `Discharge Cut-off Volt` editor in turn caps HR 100 at
`min(HR 169, HR 162, 56.0 V)` (`sub_08009dac`) — the cut-off may not exceed the
on-grid EOD or the warning voltage.

## Side-effects of writing

Not characterised: no boundary vectors for HR 166-169 in `wrsem_expected.py`, no
`SETTINGS_MAP` slot. Unknown whether a write to HR 166/167 is accepted (they read 0).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 166 | BatLowtoUtilityVoltage | battery-low-to-utility voltage | V | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | no | low (not served: reads constant 0, writes refused) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 167 | BatLowtoUtilitySOC | battery-low-to-utility SOC | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | no | low (not served: reads constant 0, writes refused) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 168 | ACChgBatCurrent | AC charge battery current | A | 1 | 0 | yes | very high | no | low (not served: reads constant 0, writes refused) | HMI trace |
| HR 169 | OngridEOD_Voltage | on-grid EOD voltage | V | 0.1 | 1 | yes | very high | yes | high (PDF `OngridEOD_Voltage` = LCD discharge page `On-grid Cut-off(V)`, 0.1 V; writes 400-560) | HMI trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| BatLowtoUtilityVoltage (HR 166) | name / unit | `BatLowtoUtilityVoltage`, 0.1 V, 444-514 (protocol p.24) | none (no field; getter `reads=[]`) | not mentioned | low |
| BatLowtoUtilitySOC (HR 167) | name / unit | `BatLowtoUtilitySOC`, %, 0-100 (protocol p.24) | none | not mentioned | low |
| ACChgBatCurrent (HR 168) | name | `ACCharge Bat Current`, charge current from AC (protocol p.25) | `AC Charge Battery Current:` Settings › Charge p2/4 row 2 | "AC Chg Battery Current" (p.55, Fig 14.22); "AC Charge Battery Current(A)" (p.68, §16.3) | very high |
|  | unit / scale | A | 1 A, 0 dp (`37A` from RAM 370) | A | very high |
|  | range / default | 0-140 | — | 0-250 A, default 30 A (p.55) | high (default agrees: boot 30; PDF max 140 vs manual 250 — conflict on range) |
| OngridEOD_Voltage (HR 169) | name | `OngridEOD_Voltage`, active when TakeLoadTogether enabled (protocol p.25) | `On Grid EOD Volt:` Settings › DisCharge p1/3, shown when Discharge Control = Use Volt | "On Grid EOD Volt" (p.58, Fig 14.26); "On Grid EOD Voltage(V)" (p.70, §16.4) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp | V, default 42.0 V | very high (boot 420 = manual default) |
|  | range | 400-560 | HMI editor `[max(HR100, 400), 580]` | not stated | conflict (PDF max 56.0 V vs HMI 58.0 V) |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c`: cases 166/167 read no RAM (constant 0). Case 168 reads u16 `0x2000c8ec` and divides by 10 (bit-walk: bit 4 → 1, bit 15 → `0x0ccc`). Case 169 reads u16 `0x2000c903`, raw (bit-walk 1:1).
- **HMI end:** Settings field table (`0x200008d0`, 0x1c-byte entries; label `+8`, drawer `+0xc`): entry 73 `AC Charge Battery Current:` → drawer `sub_08009ccc` reads `0x2000c8ec` (limit from `0x2000d0fa`); entry 54 `On Grid EOD Volt:` → drawer `sub_08009e50` reads `0x2000c903`, min `max(0x2000c8de, 400)`, max 580.
- **Render check:** seeded `0x2000c8ec = 370` → Settings › Charge p2 shows `AC Charge Battery Current: 37A` (the HMI shows RAM ÷ 10 = the HR 168 value). HR 169: seeded `0x2000c903 = 467` with Discharge Control = Use Volt (`0x2000c88f = 0x80`) → Settings › DisCharge p1 shows `On Grid EOD Volt: 46.7V`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 166 170 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

- **HR 166-168 aren't served:** they read 0 and writes are refused. The 12000XP serves HR 168 (AC-charge current).
- **HR 169:** u16 `0x20008a0c` → VP `5173` → discharge page (p22, p30) `On-grid Cut-off(V)`, s16 2.1. Writes accept 400-560.

### Terminology / discrepancies

- PDF `ACCharge Bat Current` vs HMI `AC Charge Battery Current` vs manual "AC Chg Battery Current" — same setting.
- PDF `OngridEOD_Voltage` "active when TakeLoadTogether" vs manual "inverter changes to on-grid mode at this voltage" — same threshold; the 12000XP has no TakeLoadTogether label.
- HR 168 range: PDF 0-140 A (18kPV), manual 0-250 A (12000XP). The 12000XP's 250 A matches its Charge Current Limit default; not black-box tested.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **No test yet.** HR 166-169 are not in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.
