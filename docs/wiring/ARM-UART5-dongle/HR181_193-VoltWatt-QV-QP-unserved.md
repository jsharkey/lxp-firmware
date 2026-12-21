# HR 181-193 — volt-watt / Q(V) / Q(P) curves, under-frequency slope (not served on 12000XP)

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | Modbus PDF range |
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

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 181 | VoltWatt_V1 | volt-watt V1 | V | 0.1 | 1 | no | n/a (reads constant 0 on ceaa-07xx) | no | medium (firmware + Modbus PDF: `0x200089b8`, writes 2520-2616; no LCD field; 18kPV manual silent; Lux LXP-LB-US 12K manual p.50 Rule 21 volt-watt `V1`, default 106 %Vnom, adjustable 105-109 %Vnom: at 240 V that is 254.4 V within 252.0-261.6 V, exactly the firmware's write window and its 2544 default) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 182 | VoltWatt_V2 | volt-watt V2 | V | 0.1 | 1 | no | n/a (reads constant 0 on ceaa-07xx) | no | medium (firmware + Modbus PDF: `0x200089ba`, writes 2568-2640; no LCD field; 18kPV manual silent; Lux LXP-LB-US 12K manual p.50 Rule 21 volt-watt `V2`, default 1.10 Vn (= 264.0 V at 240 V, the firmware's 2640 default and ceiling), adjustable from 1.04 Vn; the firmware floor 256.8 V follows V1 (V1 < V2), so Lux's 1.04 Vn floor is not reachable with the defaults loaded, noted) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 183 | VoltWatt_DelayTime | volt-watt delay | ms | 1 | 0 | no | n/a (reads constant 0 on ceaa-07xx) | no | medium (firmware + Modbus PDF: `0x200089bc`, writes any word; no LCD field; 18kPV manual silent; Lux LXP-LB-US 12K manual p.50 Rule 21 volt-watt `Open Loop Response Time`, default 10 s, 0.5-60 s: the same 500-60000 ms window and 10000 ms default as the Modbus PDF and the firmware default; the firmware doesn't enforce the window) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 184 | VoltWatt_P2 | volt-watt P2 | % | 1 | 0 | no | n/a (reads constant 0 on ceaa-07xx) | no | medium (firmware + Modbus PDF: `0x200089a9`, writes 0-200; no LCD field; 18kPV manual silent; Lux LXP-LB-US 12K manual p.50 Rule 21 volt-watt `P2` = Pmin, the power at V2 (it should approach 0), listed as not adjustable: agrees on name and meaning; the firmware's 20 default and 0-200 writes go beyond Lux, noted) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 185 | Vref_QV | Q(V) reference voltage | V | 0.1 | 1 | no | n/a (reads constant 0 on ceaa-07xx) | no | n/a (unused: ARM readers only the grid-standard defaults sub_08016d04 (constant stores), writer and serializer; no byte of DSP blocks 0-7 moves (tools/dsppush18k.py, HR 21 b1 control); FAAB-1Bxx; was medium (firmware + Modbus PDF: `0x20008996`, writes any word; no LCD field; 18kPV manual silent; Lux LXP-LB-US 12K manual p.47 Rule 21 Q(V) `Vref`, default 100 %Vnom, adjustable 95-105 %Vnom: agrees on name and meaning; Lux states it relative to Vnom; the firmware enforces no window)) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 186 | Vref_filtertime | Q(V) reference filter time | s | 1 | 0 | no | n/a (reads constant 0 on ceaa-07xx) | no | medium (firmware + Modbus PDF: `0x20008998`, writes 0-8000; no LCD field; 18kPV manual silent; Lux LXP-LB-US 12K manual p.47 Rule 21 Q(V) `Vref adjustment time constant` in s, default 300, 300-5000: agrees with the Modbus PDF's 300-5000 s; the firmware accepts 0-8000) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 187 | Q3_QV | Q(V) Q3 | % | 1 | 0 | no | n/a (reads constant 0 on ceaa-07xx) | no | medium (firmware + Modbus PDF: `0x200089a4`, writes 0-80; no LCD field; 18kPV manual silent; Lux LXP-LB-US 12K manual p.47 Rule 21 Q(V) curve point `Q3`, default 0, in % of nameplate apparent power (−60 to 60): agrees on name and unit; Lux's negative half has no firmware counterpart here) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 188 | Q4_QV | Q(V) Q4 | % | 1 | 0 | no | n/a (reads constant 0 on ceaa-07xx) | no | medium (firmware + Modbus PDF: `0x200089a5`, writes 0-80; no LCD field; 18kPV manual silent; Lux LXP-LB-US 12K manual p.47 Rule 21 Q(V) curve point `Q4`, default 44 % of nameplate apparent power (−60 to 60; Lux notes Q1 and Q4 have the same magnitude): agrees on name and unit; Lux's negative half has no firmware counterpart here) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 189 | P1_QP | Q(P) P1 | % | 1 | 0 | no | n/a (reads constant 0 on ceaa-07xx) | no | medium (firmware + Modbus PDF: `0x2000899a`, writes 0-100; no LCD field; 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 190 | P2_QP | Q(P) P2 | % | 1 | 0 | no | n/a (reads constant 0 on ceaa-07xx) | no | medium (firmware + Modbus PDF: `0x2000899b`, writes 0-100; no LCD field; 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 191 | P3_QP | Q(P) P3 | % | 1 | 0 | no | n/a (reads constant 0 on ceaa-07xx) | no | medium (firmware + Modbus PDF: `0x2000899c`, writes 0-100; no LCD field; 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 192 | P4_QP | Q(P) P4 | % | 1 | 0 | no | n/a (reads constant 0 on ceaa-07xx) | no | medium (firmware + Modbus PDF: `0x2000899d`, writes 0-100; no LCD field; 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 193 | UVFIncreaseRatio | under-frequency loading slope | %Pm/Hz | 1 | 0 | no | n/a (reads constant 0 on ceaa-07xx) | no | medium (firmware + Modbus PDF: `0x200089a3`, writes 0-100; no LCD field; 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 181 VoltWatt_V1 | Modbus PDF p.25 | `VoltWatt_V1` | volt-watt V1, 0.1 V, 1.05-1.09 Vn, default 1.06 Vn |
|  | Lux LXP-LB-US 12K manual p.50 (18kPV) | `V1` (Voltage-Watt table) | voltage above which output power follows the grid voltage; default 106 %Vnom, 105-109 %Vnom |
| HR 182 VoltWatt_V2 | Modbus PDF p.25 | `VoltWatt_V2` | volt-watt V2, 0.1 V, from V1 + 0.01 Vn up to 1.10 Vn, default 1.10 Vn |
|  | Lux LXP-LB-US 12K manual p.50 (18kPV) | `V2` (Voltage-Watt table) | second curve voltage, default 1.1 Un, 1.04-1.10 Vn |
| HR 183 VoltWatt_DelayTime | Modbus PDF p.25 | `VoltWatt_DelayTime` | volt-watt delay, 500-60000 ms, default 10000 ms |
|  | Lux LXP-LB-US 12K manual p.50 (18kPV) | `Open Loop Response Time` (Voltage-Watt table) | default 10 s, 0.5-60 s |
| HR 184 VoltWatt_P2 | Modbus PDF p.25 | `VoltWatt_P2` | volt-watt P2, %, 0-200 |
|  | Lux LXP-LB-US 12K manual p.50 (18kPV) | `P2` (Voltage-Watt table) | the minimum power at V2, which should be near 0; not adjustable |
| HR 185 Vref_QV | Modbus PDF p.25 | `Vref_QV` | Q(V) reference voltage, 0.1 V |
|  | Lux LXP-LB-US 12K manual p.47 (18kPV) | `Vref` (Q(V) table) | default 100 %Vnom, 95-105 %Vnom |
| HR 186 Vref_filtertime | Modbus PDF p.25 | `Vref_filtertime` | reference filter time, s, 300-5000 |
|  | Lux LXP-LB-US 12K manual p.47 (18kPV) | `Vref adjustment time constant` (Q(V) table) | default 300 s, 300-5000 s |
| HR 187 Q3_QV | Modbus PDF p.26 | `Q3_QV` | Q(V) point Q3, % |
|  | Lux LXP-LB-US 12K manual p.47 (18kPV) | `Q3` (Q(V) table) | reactive power at V3, default 0, ±60 % of nameplate apparent power |
| HR 188 Q4_QV | Modbus PDF p.26 | `Q4_QV` | Q(V) point Q4, % |
|  | Lux LXP-LB-US 12K manual p.47 (18kPV) | `Q4` (Q(V) table) | reactive power at V4, default 44 % of nameplate apparent power, ±60 %; same magnitude as Q1 |
| HR 189 P1_QP | Modbus PDF p.26 | `P1_QP` | Q(P) point P1, % |
| HR 190 P2_QP | Modbus PDF p.26 | `P2_QP` | Q(P) point P2, % |
| HR 191 P3_QP | Modbus PDF p.26 | `P3_QP` | Q(P) point P3, % |
| HR 192 P4_QP | Modbus PDF p.26 | `P4_QP` | Q(P) point P4, % |
| HR 193 UVFIncreaseRatio | Modbus PDF p.26 | `UVFIncreaseRatio` | under-frequency loading slope, %Pm/Hz, 1-100 |
| HR 181-193 | others | — | silent (no screen on any model; no EG4 manual or Monitor Center entry) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 181 VoltWatt_V1 | Volt-watt curve start voltage (0.1 V): above it the 18kPV cuts output power with rising grid voltage (Lux meaning; the curve itself is not traced). 18kPV only: writes 2520-2616 (1.05-1.09 × 240 V), default 2544; constant 0 on the 12000XP and 6000XP. | — (silent) |
| HR 182 VoltWatt_V2 | Volt-watt curve end voltage (0.1 V), where power reaches P2. 18kPV only: writes 2568-2640 with the defaults loaded (the floor follows V1), default 2640; constant 0 on the 12000XP and 6000XP. | — (silent) |
| HR 183 VoltWatt_DelayTime | Volt-watt response time, in ms. 18kPV only: default 10000, any word accepted (the 500-60000 window isn't enforced); constant 0 on the 12000XP and 6000XP. | — (silent) |
| HR 184 VoltWatt_P2 | Output power (%) at V2, the bottom of the volt-watt curve. 18kPV only: writes 0-200, default 20; constant 0 on the 12000XP and 6000XP. | — (silent) |
| HR 185 Vref_QV | Q(V) reference voltage (0.1 V), the centre of the Q(V) curve (Lux meaning). 18kPV only: any word accepted; constant 0 on the 12000XP and 6000XP. | — (silent) |
| HR 186 Vref_filtertime | Time constant (s) for the Q(V) reference-voltage adjustment. 18kPV only: writes 0-8000; constant 0 on the 12000XP and 6000XP. | — (silent) |
| HR 187 Q3_QV | Q(V) curve point Q3, reactive power in %. 18kPV only: writes 0-80 (no negative values); constant 0 on the 12000XP and 6000XP. | — (silent) |
| HR 188 Q4_QV | Q(V) curve point Q4, reactive power in %. 18kPV only: writes 0-80; constant 0 on the 12000XP and 6000XP. | — (silent) |
| HR 189 P1_QP | Q(P) curve power point P1, %. 18kPV only: writes 0-100; constant 0 on the 12000XP and 6000XP. Which Lux Q(P) point it is isn't traced. | — (silent) |
| HR 190 P2_QP | Q(P) curve power point P2, %. 18kPV only: writes 0-100; constant 0 on the 12000XP and 6000XP. | — (silent) |
| HR 191 P3_QP | Q(P) curve power point P3, %. 18kPV only: writes 0-100; constant 0 on the 12000XP and 6000XP. | — (silent) |
| HR 192 P4_QP | Q(P) curve power point P4, %. 18kPV only: writes 0-100; constant 0 on the 12000XP and 6000XP. | — (silent) |
| HR 193 UVFIncreaseRatio | Under-frequency loading slope, %Pm per Hz (Modbus PDF meaning). 18kPV only: writes 0-100 (the Modbus PDF says 1-100); constant 0 on the 12000XP and 6000XP. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| HR 181-186 | name / unit / range | as tabled above (Modbus PDF p.25) | none (getter `reads=[]`) | not mentioned | low |
| HR 187-193 | name / unit / range | as tabled above (Modbus PDF p.26) | none | not mentioned | low |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c` cases 181-193 read no RAM and return 0 (`tools/reg_ram_trace.py hr 181 194`).
- **HMI end:** none of the 122 Settings field-table entries (`0x200008d0`) is a volt-watt / Q(V) / Q(P) field.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 181 194 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

**On the 18kPV, HR 181-193 are served and writable.** On the 12000XP they read 0. They live in the settings struct (`0x20008996`-`0x200089bc`). Defaults include volt-watt V1/V2 = 2544/2640, delay 10000 and P2 = 20.

The write limits in the summary were taken with the defaults loaded. HR 181/182 are bounded by each other (V1 < V2). No LCD variable carries any of these registers.

**Why medium, and what was tried:** the 18kPV rating rests on the firmware trace (served RAM, write limits) plus the Modbus PDF's names and units. Neither rating signal covers them. No LCD VP reads `0x20008996`-`0x200089bc` (every shadow filler, `trace18k.py`). The 18kPV manual has no volt-watt, Q(V) or Q(P) setting (searched: volt-watt, Q(V), Q(P), reactive, under-frequency, Grid regulation; the Advanced-page figure on p.50 shows only grid type, regulation, frequency, reconnect time and the HV/LV/HF/LF trip points, and the only reactive-power mention is the spec table's ±0.8 adjust range).

### Never used on the 18kPV (2026-12)

HR 185 now rates **n/a (unused)** on the 18kPV (`FAAB-1Bxx`). The only ARM code touching its RAM (`0x20008996`) is the grid-standard defaults `sub_08016d04`, which stores the constant 2080 or 2400 (208.0 / 240.0 V at 0.1 V; a hint at the unit, not proof), plus the Modbus writer and serializer. Writing two different values moves no byte of any ARM → DSP config block 0-7 (`tools/dsppush18k.py`), and the 18kPV LCD has no field for it. Rule and method: [never used, 18kPV pass](provenance.md#never-used-fields-owner-decision-2026-12).

### Terminology / discrepancies

- Modbus PDF HR 183's unit cell reads "Main cnt" next to the ms range — a table-layout artefact; the range/default are in ms.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **No test yet.**

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 181 | VoltWatt_V1 | not served (constant, no RAM read) | `0` | silent |
| HR 182 | VoltWatt_V2 | not served (constant, no RAM read) | `0` | silent |
| HR 183 | VoltWatt_DelayTime | not served (constant, no RAM read) | `0` | silent |
| HR 184 | VoltWatt_P2 | not served (constant, no RAM read) | `0` | silent |
| HR 185 | Vref_QV | not served (constant, no RAM read) | `0` | silent |
| HR 186 | Vref_filtertime | not served (constant, no RAM read) | `0` | silent |
| HR 187 | Q3_QV | not served (constant, no RAM read) | `0` | silent |
| HR 188 | Q4_QV | not served (constant, no RAM read) | `0` | silent |
| HR 189 | P1_QP | not served (constant, no RAM read) | `0` | silent |
| HR 190 | P2_QP | not served (constant, no RAM read) | `0` | silent |
| HR 191 | P3_QP | not served (constant, no RAM read) | `0` | silent |
| HR 192 | P4_QP | not served (constant, no RAM read) | `0` | silent |
| HR 193 | UVFIncreaseRatio | not served (constant, no RAM read) | `0` | silent |
