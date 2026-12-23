# HR 181-193 — volt-watt / Q(V) / Q(P) curves, under-frequency slope (not served on 12000XP)

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 181 | VoltWatt_V1 | volt-watt V1 | Volt-watt curve start voltage (0.1 V): above it the 18kPV cuts output power with rising grid voltage (Lux meaning; the curve itself is not traced). 18kPV only: writes 2520-2616 (1.05-1.09 × 240 V), default 2544; constant 0 on the 12000XP and 6000XP. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 182 | VoltWatt_V2 | volt-watt V2 | Volt-watt curve end voltage (0.1 V), where power reaches P2. 18kPV only: writes 2568-2640 with the defaults loaded (the floor follows V1), default 2640; constant 0 on the 12000XP and 6000XP. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 183 | VoltWatt_DelayTime | volt-watt delay | Volt-watt response time, in ms. 18kPV only: default 10000, any word accepted (the 500-60000 window isn't enforced); constant 0 on the 12000XP and 6000XP. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 184 | VoltWatt_P2 | volt-watt P2 | Output power (%) at V2, the bottom of the volt-watt curve. 18kPV only: writes 0-200, default 20; constant 0 on the 12000XP and 6000XP. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 185 | Vref_QV | Q(V) reference voltage | Q(V) reference voltage (0.1 V), the centre of the Q(V) curve (Lux meaning). 18kPV only: any word accepted; constant 0 on the 12000XP and 6000XP. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 186 | Vref_filtertime | Q(V) reference filter time | Time constant (s) for the Q(V) reference-voltage adjustment. 18kPV only: writes 0-8000; constant 0 on the 12000XP and 6000XP. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 187 | Q3_QV | Q(V) Q3 | Q(V) curve point Q3, reactive power in %. 18kPV only: writes 0-80 (no negative values); constant 0 on the 12000XP and 6000XP. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 188 | Q4_QV | Q(V) Q4 | Q(V) curve point Q4, reactive power in %. 18kPV only: writes 0-80; constant 0 on the 12000XP and 6000XP. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 189 | P1_QP | Q(P) P1 | Q(P) curve power point P1, %. 18kPV only: writes 0-100; constant 0 on the 12000XP and 6000XP. Which Lux Q(P) point it is isn't traced. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 190 | P2_QP | Q(P) P2 | Q(P) curve power point P2, %. 18kPV only: writes 0-100; constant 0 on the 12000XP and 6000XP. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 191 | P3_QP | Q(P) P3 | Q(P) curve power point P3, %. 18kPV only: writes 0-100; constant 0 on the 12000XP and 6000XP. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 192 | P4_QP | Q(P) P4 | Q(P) curve power point P4, %. 18kPV only: writes 0-100; constant 0 on the 12000XP and 6000XP. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 193 | UVFIncreaseRatio | under-frequency loading slope | Under-frequency loading slope, %Pm per Hz (Modbus PDF meaning). 18kPV only: writes 0-100 (the Modbus PDF says 1-100); constant 0 on the 12000XP and 6000XP. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- **Served only on the 18kPV and the XR 60.** The 12000XP and 6000XP return a constant 0 for all of HR 181-193.
- **They are grid-support curve settings:** volt-watt (HR 181-184), Q(V) (185-188), Q(P) (189-192) and the under-frequency loading
  slope (193). The volt-watt enable is `uFunctionEn2.VoltWattEn`, HR 179 bit 4
  ([HR176_180](HR176_180-power-caps-fans-FunctionEn2.md)).
- **The 18kPV's write limits differ from the Modbus PDF's** ([Conflicts](#conflicts)). The PDF's ranges are:

| reg | field | Modbus PDF unit | Modbus PDF range |
|---|---|---|---|
| HR 181 | VoltWatt_V1 | 0.1 V | 1.05-1.09 Vn, default 1.06 Vn |
| HR 182 | VoltWatt_V2 | 0.1 V | (V1 + 0.01 Vn)-1.10 Vn, default 1.10 Vn |
| HR 183 | VoltWatt_DelayTime | ms | 500-60000, default 10000 |
| HR 184 | VoltWatt_P2 | % | 0-200 |
| HR 185 | Vref_QV | 0.1 V | — |
| HR 186 | Vref_filtertime | s | 300-5000 |
| HR 187-188 | Q3_QV, Q4_QV | % | — |
| HR 189-192 | P1_QP-P4_QP | % | — |
| HR 193 | UVFIncreaseRatio | %Pm/Hz | 1-100 |

## 12000XP

> Firmware: `ceaa-07xx`.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 181 | VoltWatt_V1 | — | — | — | no | n/a (not served) | — |
| HR 182 | VoltWatt_V2 | — | — | — | no | n/a (not served) | — |
| HR 183 | VoltWatt_DelayTime | — | — | — | no | n/a (not served) | — |
| HR 184 | VoltWatt_P2 | — | — | — | no | n/a (not served) | — |
| HR 185 | Vref_QV | — | — | — | no | n/a (not served) | — |
| HR 186 | Vref_filtertime | — | — | — | no | n/a (not served) | — |
| HR 187 | Q3_QV | — | — | — | no | n/a (not served) | — |
| HR 188 | Q4_QV | — | — | — | no | n/a (not served) | — |
| HR 189 | P1_QP | — | — | — | no | n/a (not served) | — |
| HR 190 | P2_QP | — | — | — | no | n/a (not served) | — |
| HR 191 | P3_QP | — | — | — | no | n/a (not served) | — |
| HR 192 | P4_QP | — | — | — | no | n/a (not served) | — |
| HR 193 | UVFIncreaseRatio | — | — | — | no | n/a (not served) | — |

- **Served from:** nothing. The getter returns a constant 0 without reading RAM (`reads=[]`). The 12000XP is off-grid (no export).
- **Shown as:** nothing. No Settings field is a grid-support curve, and the volt-watt enable (HR 179 bit 4) has no HMI field either.
- **Writes:** not tested. Whether one is dropped silently or refused isn't known.

**Why these ratings, n/a (not served):** constant 0 on ceaa-07xx, and the 12000XP manual is silent.

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 181 194 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 181 | VoltWatt_V1 | V | 0.1 | 1 | no | medium | 2520-2616 (2544 = 254.4 V) |
| HR 182 | VoltWatt_V2 | V | 0.1 | 1 | no | medium | 2568-2640, above HR 181 (2640 = 264.0 V) |
| HR 183 | VoltWatt_DelayTime | ms | 1 | 0 | no | medium | any word (10000) |
| HR 184 | VoltWatt_P2 | % | 1 | 0 | no | medium | 0-200 (20) |
| HR 185 | Vref_QV | V | 0.1 | 1 | no | n/a (unused) | any word (2080 or 2400, by grid standard) |
| HR 186 | Vref_filtertime | s | 1 | 0 | no | medium | 0-8000 |
| HR 187 | Q3_QV | % | 1 | 0 | no | medium | 0-80 |
| HR 188 | Q4_QV | % | 1 | 0 | no | medium | 0-80 |
| HR 189 | P1_QP | % | 1 | 0 | no | medium | 0-100 |
| HR 190 | P2_QP | % | 1 | 0 | no | medium | 0-100 |
| HR 191 | P3_QP | % | 1 | 0 | no | medium | 0-100 |
| HR 192 | P4_QP | % | 1 | 0 | no | medium | 0-100 |
| HR 193 | UVFIncreaseRatio | %Pm/Hz | 1 | 0 | no | medium | 0-100 |

### Where each register lives (18kPV)

| reg | field | served from |
|---|---|---|
| HR 181 | VoltWatt_V1 | `0x200089b8` |
| HR 182 | VoltWatt_V2 | `0x200089ba` |
| HR 183 | VoltWatt_DelayTime | `0x200089bc` |
| HR 184 | VoltWatt_P2 | `0x200089a9` |
| HR 185 | Vref_QV | `0x20008996` |
| HR 186 | Vref_filtertime | `0x20008998` |
| HR 187 | Q3_QV | `0x200089a4` |
| HR 188 | Q4_QV | `0x200089a5` |
| HR 189 | P1_QP | `0x2000899a` |
| HR 190 | P2_QP | `0x2000899b` |
| HR 191 | P3_QP | `0x2000899c` |
| HR 192 | P4_QP | `0x2000899d` |
| HR 193 | UVFIncreaseRatio | `0x200089a3` |

- **Shown as:** nothing. No LCD VP reads `0x20008996`-`0x200089bc` (every shadow filler, `trace18k.py`).
- **Writes:** the limits in the table were taken with the defaults loaded. HR 181 and HR 182 bound each other (V1 < V2), so
  HR 182's floor follows V1.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 181 | **medium.** Lux p.50 volt-watt `V1`: default 106 %Vnom, adjustable 105-109 %Vnom. At 240 V that is 254.4 V within 252.0-261.6 V, exactly the firmware's 2544 default and write window |
| HR 182 | **medium.** Lux p.50 volt-watt `V2`: default 1.10 Vn (264.0 V at 240 V, the firmware's 2640 default and ceiling), adjustable from 1.04 Vn. The firmware's 256.8 V floor follows V1, so Lux's 1.04 Vn floor can't be reached with the defaults loaded |
| HR 183 | **medium.** Lux p.50 volt-watt `Open Loop Response Time`: default 10 s, 0.5-60 s, the same window and default as the Modbus PDF. The firmware has the default but doesn't enforce the window |
| HR 184 | **medium.** Lux p.50 volt-watt `P2` = Pmin, the power at V2 (it should approach 0), listed as not adjustable: agrees on name and meaning. The firmware's 20 default and 0-200 writes go beyond Lux |
| HR 185 | **n/a (unused):** the only ARM code touching `0x20008996` is the grid-standard defaults `sub_08016d04`, plus the Modbus writer and serializer. The defaults code stores the constant 2080 or 2400 (208.0 / 240.0 V at 0.1 V: a hint at the unit, not proof). Two different values move no byte of any ARM → DSP config block 0-7 (`tools/dsppush18k.py`, HR 21 b1 control), and there is no LCD field ([rule](provenance.md#never-used-fields-owner-decision-2026-12)). Lux p.47 Q(V) `Vref`, default 100 %Vnom, adjustable 95-105 %Vnom, agrees on name and meaning |
| HR 186 | **medium.** Lux p.47 Q(V) `Vref adjustment time constant` in s: default 300, 300-5000, as in the Modbus PDF |
| HR 187 | **medium.** Lux p.47 Q(V) point `Q3`: default 0, in % of nameplate apparent power (−60 to 60). Agrees on name and unit; Lux's negative half has no firmware counterpart here |
| HR 188 | **medium.** Lux p.47 Q(V) point `Q4`: default 44 % of nameplate apparent power (−60 to 60; Q1 and Q4 have the same magnitude). Agrees on name and unit; no negative half here either |
| HR 189-193 | **medium.** No Lux entry matched |

Every medium rests on the firmware trace (served RAM, write limits) plus the Modbus PDF's name and unit. "Lux" is the
LXP-LB-US 12K manual (Rule 21 tables). The 18kPV manual has no volt-watt, Q(V) or Q(P) setting (searched: volt-watt, Q(V), Q(P),
reactive, under-frequency, Grid regulation). The Advanced-page figure on its p.50 shows only grid type, regulation, frequency,
reconnect time and the HV/LV/HF/LF trip points, and its only reactive-power mention is the spec table's ±0.8 adjust range.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 181 | VoltWatt_V1 | — | — | — | no | n/a (not served) | — |
| HR 182 | VoltWatt_V2 | — | — | — | no | n/a (not served) | — |
| HR 183 | VoltWatt_DelayTime | — | — | — | no | n/a (not served) | — |
| HR 184 | VoltWatt_P2 | — | — | — | no | n/a (not served) | — |
| HR 185 | Vref_QV | — | — | — | no | n/a (not served) | — |
| HR 186 | Vref_filtertime | — | — | — | no | n/a (not served) | — |
| HR 187 | Q3_QV | — | — | — | no | n/a (not served) | — |
| HR 188 | Q4_QV | — | — | — | no | n/a (not served) | — |
| HR 189 | P1_QP | — | — | — | no | n/a (not served) | — |
| HR 190 | P2_QP | — | — | — | no | n/a (not served) | — |
| HR 191 | P3_QP | — | — | — | no | n/a (not served) | — |
| HR 192 | P4_QP | — | — | — | no | n/a (not served) | — |
| HR 193 | UVFIncreaseRatio | — | — | — | no | n/a (not served) | — |

- **Served from:** nothing: a constant 0, no RAM read. Nothing on the emulated segment LCD (`tools/seg6k.py`).

**Why these ratings, n/a (not served):** constant 0 on ccaa-xx12xx.

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 181 | VoltWatt_V1 | V | 0.1 | 1 | no | medium | 2520-2616 (2544) |
| HR 182 | VoltWatt_V2 | V | 0.1 | 1 | no | medium | 2568-2640 (2640) |
| HR 183 | VoltWatt_DelayTime | — | — | — | no | medium name, low unit | any value (10000) |
| HR 184 | VoltWatt_P2 | % | 1 | 0 | no | medium | 0-200, 1001-1200 (20) |
| HR 185 | Vref_QV | V | 0.1 | 1 | no | medium | any value (0) |
| HR 186 | Vref_filtertime | s | 1 | 0 | no | medium | 0-8000 (0) |
| HR 187 | Q3_QV | % | 1 | 0 | no | medium | 0-80, 100-180 (0) |
| HR 188 | Q4_QV | % | 1 | 0 | no | low | 0-80 (0) |
| HR 189 | P1_QP | % | 1 | 0 | no | medium | 0-100 (0) |
| HR 190 | P2_QP | % | 1 | 0 | no | medium | 0-100 (0) |
| HR 191 | P3_QP | % | 1 | 0 | no | medium | 0-100 (0) |
| HR 192 | P4_QP | % | 1 | 0 | no | low | 0-100 (0) |
| HR 193 | UVFIncreaseRatio | — | — | — | no | medium name, low unit | 0-100 (0) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 181 | `0x2000d63c` u16 |
| HR 182 | `0x2000d63e` u16 |
| HR 183 | `0x2000d640` u16 |
| HR 184 | `0x2000d62d` u8 |
| HR 185 | `0x2000d61a` u16 |
| HR 186 | `0x2000d61c` u16 |
| HR 187 | `0x2000d628` u8 |
| HR 188 | `0x2000d629` u8 |
| HR 189 | `0x2000d61e` u8 |
| HR 190 | `0x2000d61f` u8 |
| HR 191 | `0x2000d620` u8 |
| HR 192 | `0x2000d621` u8 |
| HR 193 | `0x2000d627` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 181, HR 182 | **medium:** limits of 252.0-264.0 V are 105-110 % of the 240 V output, where a volt-watt curve sits |
| HR 183 | **medium name, low unit:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): slows the Volt-Watt response. The DSP uses it as a filter, not a plain delay, so the ms is not confirmed |
| HR 184 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): the power limit at HR 182, % of rated power; it falls in a straight line from 100 % at HR 181 |
| HR 185 | **medium:** black-box on the ARM (`tools/xr60_trace.py armonly`): the SunSpec Volt-VAr model (705) reports it as VRef in % of the nominal grid voltage (2300 at 240.0 V = 95 %), which gives the 0.1 V scale. The DSP never gets it, so it does not move the curve |
| HR 186 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py response`): with HR 59 = 7 the DSP holds each new reference voltage for exactly this many seconds |
| HR 187 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py reactive`): the reactive power at the last point of the Q(P) curve, % of rated power |
| HR 188, HR 192 | **low:** Modbus PDF only. They reach the DSP, but changing them changed nothing: its Q(P) curve stops at the third point |
| HR 189, HR 190, HR 191 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py reactive`): the load points of the Q(P) curve, % of rated power. The matching reactive powers are HR 121, HR 54 and HR 187 |
| HR 193 | **medium name, low unit:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): sets the under-frequency slope below HR 134, with the same odd unit as HR 136: 20 gives about 33 % of rated power per Hz |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 181 | VoltWatt_V1 | — | — | — | no | n/a (inherited) | 2520-2616 (2544) |
| HR 182 | VoltWatt_V2 | — | — | — | no | n/a (inherited) | 2568-2640 (2640) |
| HR 183 | VoltWatt_DelayTime | — | — | — | no | n/a (inherited) | any word (10) |
| HR 184 | VoltWatt_P2 | — | — | — | no | n/a (inherited) | 0-200 (20) |
| HR 185 | Vref_QV | — | — | — | no | n/a (inherited) | any word (2400) |
| HR 186 | Vref_filtertime | — | — | — | no | n/a (inherited) | 0-8000 (300) |
| HR 187 | Q3_QV | — | — | — | no | n/a (inherited) | 0-80 (0) |
| HR 188 | Q4_QV | — | — | — | no | n/a (inherited) | 0-80 (44) |
| HR 189 | P1_QP | — | — | — | no | n/a (inherited) | 0-100 (0) |
| HR 190 | P2_QP | — | — | — | no | n/a (inherited) | 0-100 (50) |
| HR 191 | P3_QP | — | — | — | no | n/a (inherited) | 0-100 (100) |
| HR 192 | P4_QP | — | — | — | no | n/a (inherited) | 0-100 (100) |
| HR 193 | UVFIncreaseRatio | — | — | — | no | n/a (inherited) | 0-100 (20) |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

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

The Monitor Center is silent on HR 181-193.

### Trace evidence (12000XP)

- **Modbus end:** HR getter `sub_0801d48c` cases 181-193 read no RAM and return 0 (`tools/reg_ram_trace.py hr 181 194`).
- **HMI end:** none of the 122 Settings field-table entries (`0x200008d0`) is a volt-watt / Q(V) / Q(P) field.

### Names and terminology

- Modbus PDF HR 183's unit cell reads "Main cnt" next to the ms range — a table-layout artefact; the range/default are in ms.

### Conflicts

Where the 18kPV firmware's write limits differ from the Modbus PDF (p.25-26):

- **HR 183:** the PDF says 500-60000 ms; the firmware accepts any word.
- **HR 186:** the PDF and Lux say 300-5000 s; the firmware accepts 0-8000.
- **HR 193:** the PDF says 1-100; the firmware accepts 0-100.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **No test yet.**

## History

- 2026-12, [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): HR 185 on the 18kPV went from medium to n/a (unused).
- 2026-12: the GridBOSS section was added.
