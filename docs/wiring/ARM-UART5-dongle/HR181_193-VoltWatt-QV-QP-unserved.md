# HR 181-193 — volt-watt / Q(V) / Q(P) curves, under-frequency slope (not served on 12000XP)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | spec range |
|---|---|---|---|
| HR 181 | VoltWatt_V1 | 0.1 V | 1.05-1.09 Vn, default 1.06 Vn |
| HR 182 | VoltWatt_V2 | 0.1 V | (V1 + 0.01 Vn)-1.10 Vn, default 1.10 Vn |
| HR 183 | VoltWatt_DelayTime | ms | 500-60000, default 10000 |
| HR 184 | VoltWatt_P2 | % | 0-200 |
| HR 185 | Vref_QV | 0.1 V | — |
| HR 186 | Vref_filtertime | s | 300-5000 |
| HR 187 | Q3_QV | % | — |
| HR 188 | Q4_QV | % | — |
| HR 189 | P1_QP | % | — |
| HR 190 | P2_QP | % | — |
| HR 191 | P3_QP | % | — |
| HR 192 | P4_QP | % | — |
| HR 193 | UVFIncreaseRatio | %Pm/Hz | 1-100 (under-frequency loading slope) |

These are the 18kPV's grid-support curve parameters (volt-watt, Q(V), Q(P),
under-frequency loading). The **12000XP is off-grid** (no export), and on ceaa-07xx
the holding getter returns a **constant 0 for every register 181-193** (`reads=[]`).
No Settings-menu field reads matching RAM. The enable bit for volt-watt
(`uFunctionEn2.VoltWattEn`, HR 179 bit 4, [`HR176_180`](HR176_180-power-caps-fans-FunctionEn2.md))
likewise has no 12000XP HMI field.

## Where it lives

Nowhere on this image: the getter serves 0 without reading RAM. Whether a write is
accepted (and silently dropped) or rejected is not tested.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 181 | VoltWatt_V1 | volt-watt V1 | V | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 182 | VoltWatt_V2 | volt-watt V2 | V | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 183 | VoltWatt_DelayTime | volt-watt delay | ms | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 184 | VoltWatt_P2 | volt-watt P2 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 185 | Vref_QV | Q(V) reference voltage | V | 0.1 | 1 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 186 | Vref_filtertime | Q(V) reference filter time | s | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 187 | Q3_QV | Q(V) Q3 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 188 | Q4_QV | Q(V) Q4 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 189 | P1_QP | Q(P) P1 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 190 | P2_QP | Q(P) P2 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 191 | P3_QP | Q(P) P3 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 192 | P4_QP | Q(P) P4 | % | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 193 | UVFIncreaseRatio | under-frequency loading slope | %Pm/Hz | 1 | 0 | no | low (reads constant 0 on ceaa-07xx) | — | — | EG4-18KPV-12LV-Modbus-Protocol.pdf |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| HR 181-186 | name / unit / range | as tabled above (protocol p.25) | none (getter `reads=[]`) | not mentioned | low |
| HR 187-193 | name / unit / range | as tabled above (protocol p.26) | none | not mentioned | low |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c` cases 181-193 read no RAM and return 0 (`tools/reg_ram_trace.py hr 181 194`).
- **HMI end:** none of the 122 Settings field-table entries (`0x200008d0`) is a volt-watt / Q(V) / Q(P) field.

### Terminology / discrepancies

- PDF HR 183's unit cell reads "Main cnt" next to the ms range — a table-layout artefact; the range/default are in ms.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **No test yet.**
