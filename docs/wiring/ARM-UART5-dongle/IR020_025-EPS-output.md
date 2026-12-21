# IR 20-25 — EPS (off-grid) output

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | source |
|---|---|---|---|---|
| IR 20 | VepsR (L1) | 0.1 V | 0-65535 | USART2 bank `BANK+0x22` — HMI `Veps` |
| IR 21 | VepsS (Modbus PDF) — **on the 12000XP: `Run_Trace`<<8 \| `NextStatus`** | (not a voltage) | 0-65535 | USART2 bank bytes `BANK+0xd8` (high) / `+0xdb` (low) |
| IR 22 | VepsT (Modbus PDF) — **on the 12000XP: `ExitReason2`-derived** | (not a voltage) | 0-65535 | `0x2000bb6a & 0xfff0` \| (`0x2000bb6c & 0xf`) |
| IR 23 | Feps | 0.01 Hz | 0-65535 | USART2 bank `BANK+0x60` — EPS output frequency |
| IR 24 | Peps | 1 W | 0-65535 | ARM-computed `0x2000d144` (0.1 W) ÷ 10 — EPS active power |
| IR 25 | Seps | 1 VA | 0-65535 | ARM-computed `0x2000d16c` (1 VA) — EPS apparent power |

> **Correction (provenance pass, ceaa-07xx):** IR 21 and IR 22 are **not** EPS
> voltages on this image. IR 21 packs the two USART2-bank bytes the HMI shows as
> `Run_Trace` (`+0xd8`) and `NextStatus` (`+0xdb`); IR 22 is served from the
> `ExitReason2` word. The earlier "EPS voltage S / L2 (two bytes combined)" label
> (here and in docs/33 §2) was the Modbus PDF name applied to an unexplained byte pair.
> The 12000XP's split-phase EPS legs are IR 127/128.

## Where the data comes from

**Voltage and frequency (IR 20, IR 23): the USART2 bank**, relayed over USART2 at
the offsets above ([`docs/33`](../../33-usart2-telemetry-bank.md)), served raw.
**Powers (IR 24/25): ARM-computed** in the state struct `0x2000d0e4` (`+0x60`
u32 Peps in 0.1 W, `+0x88` u16 Seps in VA). (An earlier line here called IR 23
"ARM-derived" — the getter reads the bank directly.) Split-phase L1N/L2N detail of the same EPS output
is at [`IR127_138-EPS-split-phase`](IR127_138-EPS-split-phase.md).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 20 | VepsR | EPS (off-grid) output voltage (L1-L2) | V | 0.1 | 1 | yes | very high (HMI `Veps` 0.1 V + 12000XP manual p.50 + Modbus PDF p.8) | yes | very high (LCD `Vups` 0.1 V, home VP `505B` 0.1 V + 18kPV manual p.30 home figure UPS voltage `237.4V` + Modbus PDF p.8) | yes (per-leg rule: IR 127 + IR 128 (`UPS1`/`UPS2 V`, LCD area 5, 6000XP manual p.38; UPS = EPS) equal IR 20 within 0.46% on the real-unit captures (`tools/parity6k.py legs`)) | very high (ARM-parity rule A, kind 1: both `0x49` tag parsers store it from tag 2 `+0x1b` (BE16) and both getters apply the same transform (`tools/tag49_map.py`); and per-leg rule: IR 127 + IR 128 (`UPS1`/`UPS2 V`, LCD area 5, 6000XP manual p.38; UPS = EPS) equal IR 20 within 0.46% on the real-unit captures (`tools/parity6k.py legs`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x20006a9a` raw; the 6000XP manual's LCD lists per-leg `UPS1`/`UPS2 V` only (p.38 area 5), not the line voltage; 6000XP panel photo 2: `UPS Enable` `234 V`) | HMI trace | yes (area 5, EPS V) | yes (UPS V, VP `505B`) | no |
| IR 21 | VepsS | Modbus PDF: EPS voltage S — 12000XP serves `Run_Trace`<<8 \| `NextStatus` (debug bytes) | — | 1 | 0 | yes | high (HMI rows `Run_Trace` (high byte) + `NextStatus` (low byte), table-traced, + 12000XP manual p.51 lists both as status/debug fields; the Modbus PDF's EPS-voltage meaning does not apply, resolved by the trace) | yes | high (name: LCD `ExitReason1` + 18kPV manual v2.4.2 p.76 Data › Other figure, same label and place (also v2.1 p.81, v1.3.0 p.57) (`ExitReason1/2`); the Modbus PDF's EPS voltage S meaning doesn't apply on this image; raw code, values undocumented) | no | high (ARM-parity rule A, kind 1: both `0x49` tag parsers store it from tag 2 `+0x15` (u8) and both getters apply the same transform (`tools/tag49_map.py`); low byte from tag 5 `+0x18` (u8), same on both; the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from byte `0x20006b30` + byte `0x20006b33`; the 12000XP and 18kPV reuse this slot for debug codes; the 6000XP's use is not traced) | HMI trace | no | no | no |
| IR 22 | VepsT | Modbus PDF: EPS voltage T — 12000XP serves an `ExitReason2`-derived word | — | 1 | 0 | no | conflict (upper 12 bits are HMI `ExitReason2`, 12000XP manual p.51; the low nibble's source `0x2000bb6c` has no HMI row or manual entry, so the word is not fully explained; Modbus PDF says EPS voltage T) | yes | high (name: LCD `ExitReason2` + 18kPV manual v2.4.2 p.76 Data › Other figure, same label and place (also v2.1 p.81, v1.3.0 p.57); the Modbus PDF's EPS voltage T meaning doesn't apply on this image; raw code, values undocumented) | no | low (Modbus PDF only: served from u16 `0x20005a5e` + byte `0x20005a60`; the 12000XP and 18kPV reuse this slot for debug codes. On the 6000XP the low nibble (byte `0x20005a60`, unpacked at `0x080202f6` from a received frame, likely the DSP's; inferred) is the access level the LCD menu checks: settings 26-29, 31 and 32 are offered only when it is 2 or more (`0x0800b002`; `tools/seg6k.py`); the upper 12 bits' use is not traced) | HMI trace | no | no | no |
| IR 23 | Feps | EPS output frequency | Hz | 0.01 | 1 (HMI) / 2 (register) | yes | very high (HMI `Feps` + 12000XP manual p.50 + Modbus PDF p.8; register 0.01 Hz, HMI shows 0.1 Hz) | yes | very high (LCD `Fups` 0.01 Hz, home VP `505E` 2 dp + 18kPV manual p.30 home figure UPS frequency `49.99Hz` + Modbus PDF p.8) | yes | very high (LCD trace: area 5 (UPS) page 2 of 5; seeding `0x20006ac6` with 456/5678/271 shows 4.6/56.8/2.7 (= register × 0.01); 6000XP manual p.38 LCD area 5 (UPS cycle) `UPS1 Hz` (one frequency for both legs); served from u16 `0x20006ac6` raw; Modbus PDF agrees; `tools/seg6k.py`) | HMI trace | yes (area 5, EPS Hz) | yes (UPS Hz, VP `505E`) | yes (area 5 (UPS), page 2; LCD traced) |
| IR 24 | Peps | EPS active power | W | 1 | 0 | yes | very high (HMI `Peps` 1 W + 12000XP manual p.50 + Modbus PDF p.8) | yes | very high (name and unit: the panel photo shows the home page's UPS block power as `0W`, whole watts, beside `252.9V` / `59.99Hz` (VP `505F` = reg) + 18kPV manual v2.4.2 p.59 Chart glossary `P Backup Output(W)` + Modbus PDF `Peps` 1 W; resolved by a photo of a physical unit, see 18kPV. The photo's value is 0, so it shows the format, not a magnitude) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 10 (`tools/parity6k.py power`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u32 `0x20006b94` ÷ 10; the 6000XP manual's LCD lists per-leg UPS1/UPS2 kW only (p.38 area 5), not a total) | HMI trace | yes (area 5, EPS W) | yes (UPS W, VP `505F`) | no |
| IR 25 | Seps | EPS apparent power | VA | 1 | 0 | yes | very high (HMI `Seps` VA + 12000XP manual p.50 + Modbus PDF p.8) | yes | very high (LCD `Sups` `VA` + 18kPV manual v2.4.2 p.76 Data › UPS figure `Sups` + v2.4.2 p.59 Chart glossary `S Backup Output(VA)`, load apparent power + Modbus PDF) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 10 (`tools/parity6k.py power`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x20006bbc` raw; 6000XP manual silent) | HMI trace | no | no | no |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 20 VepsR | Modbus PDF p.8 | `VepsR` | R-phase off-grid output voltage, 0.1 V |
|  | 12000XP HMI | `Veps:` Data › UPS p1; overview area 5 middle line (no label) | 0.1 V, 1 dp; the overview rounds to whole V |
|  | 12000XP manual p.50, p.44 | `Veps` (UPS tab); area 5 `UPS/EPS output` | load voltage |
|  | Lux SNA-US 12K manual p.29 | `UPS (1)` (Data page) | the page carries the load voltage |
|  | 18kPV LCD | `Vups` Data › UPS (p15); home (p8) UPS block | 0.1 V, 1 dp |
|  | 18kPV manual p.30; LCD Menu Map p.14 | home figure `237.4V` by the UPS socket; `Vups` (glossary) | the L1-L2 voltage at the load terminals, RMS |
|  | Monitor Center Overview p.12, p.14 | `V Backup Output r(V)` (Chart › Backup Output); `Vo/Po/So` (Data History) | calls it the load's rated voltage; the history trio is for checking the load type and overload |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39) | `V Backup Output(V)` / `V Backup Output r (V)`; `Vo/Po/So` | as the Overview |
| IR 21 VepsS | Modbus PDF p.8 | `VepsS` | S-phase off-grid output voltage, 0.1 V |
|  | 12000XP HMI | `Run_Trace:` (high byte) and `NextStatus:` (low byte), Data › Other | two plain integers |
|  | 12000XP manual p.51 | `Run_Trace`; `NextStatus` (Other tab) | an engineering debug value; the inverter's next status |
|  | 18kPV LCD | `ExitReason1/2` Data › Other (p16), first value | a raw code |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `ExitReason1/2` (Data › Other figure); `ExitReason1/2` (glossary) | manufacturer's debug data; the map says the monitoring site shows the pair as `Vepss` and `Vepst` |
| IR 22 VepsT | Modbus PDF p.8 | `VepsT` | T-phase off-grid output voltage, 0.1 V |
|  | 12000XP HMI | `ExitReason2:` Data › Other (upper 12 bits only) | a plain integer |
|  | 12000XP manual p.51 | `ExitReason2` (Other tab) | engineering debug, normally blank |
|  | 18kPV LCD | `ExitReason1/2` Data › Other (p16), second value | a raw code |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `ExitReason1/2`; `ExitReason1/2` | as IR 21 |
| IR 23 Feps | Modbus PDF p.8 | `Feps` | off-grid output frequency, 0.01 Hz |
|  | 12000XP HMI | `Feps:` Data › UPS p1; overview area 5 bottom line | 1 dp (Data tab truncates, overview rounds) |
|  | 12000XP manual p.50, p.44 | `Feps` (UPS tab); area 5 | load frequency |
|  | Lux SNA-US 12K manual p.29 | `UPS (1)` (Data page) | the page carries the load frequency |
|  | 18kPV LCD | `Fups` Data › UPS (p15); home (p8) UPS block | 2 dp |
|  | 18kPV manual p.30; LCD Menu Map p.14 | home figure `49.99Hz`; `Fups` (glossary) | frequency at the load terminals, Hz |
|  | 6000XP LCD | area 5 (UPS), page 2 (no label) | 1 dp |
|  | 6000XP manual p.38 | `UPS1 Hz` (area 5 cycle) | one frequency for both legs (no UPS2 Hz) |
|  | Monitor Center Overview p.12 | `F Backup Output(Hz)` (Chart › Backup Output) | the frequency at the load |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59; 6000XP manual v1.1.7 p.29 (v1.6.3 p.37) | `F Backup Output(Hz)` / `F Backup Output (Hz)` | as the Overview |
| IR 24 Peps | Modbus PDF p.8 | `Peps` | off-grid inverter power, 1 W |
|  | 12000XP HMI | `Peps:` Data › UPS p1; overview area 5 top line | 0.1 W, 1 dp on the Data tab; whole W (rounded) on the overview |
|  | 12000XP manual p.50, p.44 | `Peps` (UPS tab); area 5 | active power of the load |
|  | Lux SNA-US 12K manual p.29 | `UPS (1)` (Data page) | the page carries the load's active power |
|  | 18kPV LCD | home (p8) UPS block power (no label; not the p15 `Pups` field) | whole W on a real unit |
|  | Monitor Center Overview p.12, p.14 | `P Backup Output(W)` (Chart › Backup Output); `Vo/Po/So` (Data History) | the power delivered to the load |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39) | `P Backup Output(W)` / `P Backup Output (W)`; `Vo/Po/So` | as the Overview |
| IR 25 Seps | Modbus PDF p.8 | `Seps` | off-grid apparent power, 1 VA |
|  | 12000XP HMI | `Seps:` Data › UPS p1 | shown with a tenth that is always 0 |
|  | 12000XP manual p.50 | `Seps` (UPS tab) | apparent power of the load |
|  | Lux SNA-US 12K manual p.29 | `UPS (1)` (Data page) | the page carries the load's apparent power |
|  | 18kPV LCD | `Sups` Data › UPS (p15) | whole VA |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Sups` (Data › UPS figure); `Sups` (glossary) | apparent power at the load terminals, VA |
|  | Monitor Center Overview p.12, p.14 | `S Backup Output(VA)` (Chart › Backup Output); `Vo/Po/So` (Data History) | the apparent power delivered to the load |
|  | Monitor Center chapters: 18kPV manual v2.4.2 p.59, p.61; 6000XP manual v1.1.7 p.29, p.31 (v1.6.3 p.37, p.39) | `S Backup Output(VA)` / `S Backup Output (VA)`; `Vo/Po/So` | as the Overview |

| field | description | vs Monitor Center |
|---|---|---|
| IR 20 VepsR | EPS (backup / UPS) output voltage, L1-L2, 0.1 V per count, 1 dp. It is the measured output, not a setting. On-grid it reads a volt or two under the grid voltage; off-grid it is the inverter's own output. The 6000XP serves it but shows only the per-leg IR 127/128. | corrects: the glossaries call it the load's rated voltage; it is the measured EPS output voltage |
| IR 21 VepsS | Not an EPS voltage on these models. 12000XP (and 6000XP, same parsing): high byte `Run_Trace`, low byte `NextStatus`, two debug codes. 18kPV: `ExitReason1`, a raw debug code. No source lists the values. | — (silent; the 18kPV LCD Menu Map says the site labels it `Vepss`) |
| IR 22 VepsT | Not an EPS voltage on these models. 12000XP: `ExitReason2`'s upper 12 bits with a second status field spliced into the low nibble (that nibble isn't explained). 18kPV: `ExitReason2` whole. 6000XP: the low nibble is an access level its LCD menu checks; the rest isn't traced. | — (silent; the 18kPV LCD Menu Map says the site labels it `Vepst`) |
| IR 23 Feps | EPS output frequency, 0.01 Hz per count. The 12000XP and 6000XP screens show 1 dp, the 18kPV's 2 dp. | adds: the 0.01 Hz scale |
| IR 24 Peps | EPS output active power, 1 W per count, 0 dp (internal 0.1 W ÷ 10, truncated). On the 12000XP it is non-zero only off-grid; on-grid, power on the EPS port goes to IR 211 instead. It is one of the two terms of IR 170 (total load). | adds: the 1 W scale and that it reads 0 on-grid |
| IR 25 Seps | EPS output apparent power, 1 VA per count. On the 12000XP, like IR 24, it carries the load off-grid and reads 0 on-grid (monitoring log). | adds: the 1 VA scale |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| VepsR (IR 20) | name | `VepsR`, R-phase off-grid output voltage (Modbus PDF p.8) | `Veps:` Data › UPS p1/2 row 1; overview area (5), middle line | `Veps` load voltage (12000XP manual p.50, Fig 14.10); overview area 5 "UPS/EPS output" voltage (12000XP manual p.44, Fig 14.2) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`240.1V`); overview whole V, **rounded** (`2406` → `241V`) | V (12000XP manual Fig 14.10 `0.0V`) | very high |
| VepsS (IR 21) | name | `VepsS`, S-phase off-grid voltage (Modbus PDF p.8) | not a voltage on any 12000XP screen; its two bytes are the Data › Other rows `Run_Trace:` (high byte) and `NextStatus:` (low byte) | `NextStatus` next status of the inverter, `Run_Trace` engineering debug (12000XP manual p.51, Fig 14.13) | high (HMI + 12000XP manual agree on what the two bytes are; the Modbus PDF's meaning is resolved as not applying; was conflict) |
|  | unit / scale | 0.1 V | raw bytes, fmt 9 plain integer (`hmi_data_trace.py`: `NextStatus` ← `0x2000cf37`, `Run_Trace` ← `0x2000cf34`, both u8) | no unit (status / debug codes) | high (raw integer codes; no unit) |
| VepsT (IR 22) | name | `VepsT`, T-phase off-grid voltage (Modbus PDF p.8) | the word's upper 12 bits are the Data › Other `ExitReason2:` source (`0x2000bb6a`); low nibble from `0x2000bb6c` | `ExitReason2` debug (12000XP manual p.51) | conflict (low nibble unexplained) |
|  | unit / scale | 0.1 V | — | — | conflict |
| Feps (IR 23) | name | `Feps`, off-grid output frequency (Modbus PDF p.8) | `Feps:` Data › UPS p1; overview area (5), bottom line | `Feps` load frequency (12000XP manual p.50, Fig 14.10); area 5 (12000XP manual p.44) | very high |
|  | unit / scale | 0.01 Hz | RAM is 0.01 Hz; UPS filler ÷10 → fmt 10 (0.1 Hz, `6002` → `60.0Hz`); overview (x+5)/10 → 0.1 Hz rounded (`5996` → `60.0Hz`) | Hz (12000XP manual Fig 14.10 `0.0Hz`) | very high |
| Peps (IR 24) | name | `Peps`, off-grid inverter power (Modbus PDF p.8) | `Peps:` Data › UPS p1; overview area (5), top line | `Peps` active power of load (12000XP manual p.50); area 5 power (12000XP manual p.44) | very high |
|  | unit / scale | W | RAM 0.1 W; Data tab 0.1 W 1 dp (`12345` → `1234.5W`); overview whole W rounded (`1235W`); register = RAM ÷ 10 truncated (`1234`) | W (12000XP manual Fig 14.10 `0.0W`) | very high |
| Seps (IR 25) | name | `Seps`, off-grid apparent power (Modbus PDF p.8) | `Seps:` Data › UPS p1 | `Seps` apparent power of load (12000XP manual p.50) | very high |
|  | unit / scale | VA | RAM 1 VA; filler ×10 into fmt 11 (0.1 VA) → `1500` shows `1500.0VA` (the tenth is always 0) | VA (12000XP manual Fig 14.10 `0.0VA`) | very high |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec`: case 20 `ldrh [0x2000ce5c+0x22]` (`0x2000ce7e`) raw; case 21 `(byte[+0xd8] << 8) | byte[+0xdb]` (`0x2000cf34`/`0x2000cf37`); case 22 `(u16[0x2000b910+0x25a] & 0xfff0) | (byte[+0x25c] & 0xf)`; case 23 `ldrh [+0x60]` (`0x2000cebc`) raw; case 24 `u32[0x2000d0e4+0x60] / 10`; case 25 `ldrh [0x2000d0e4+0x88]` raw (probe `reg_ram_trace.py`: `0x1234→0x1234`, `0x01d2` for ÷10).
- **HMI end:** UPS filler `sub_0800e3ba` (rows at `0x20001bd8…`) copies `+0x22` raw → `Veps` (fmt 0), `+0x60`×0xcccd>>19 (÷10) → `Feps` (fmt 10), `u32 d0e4+0x60` raw → `Peps` (fmt 3), `u16 d0e4+0x88`×10 → `Seps` (fmt 11). `Run_Trace`/`NextStatus` rows (Other tab) read `0x2000cf34`/`0x2000cf37`; `ExitReason2` reads `0x2000bb6a` (`hmi_data_trace.py`). IR 22's low nibble `0x2000bb6c` (byte) is written only by the USART2 tag parser `sub_08025ab8` (`0x08025f72`) and read only by the IR getter (`tools/ramxref.py 0x2000bb6c 0x2000bb6e`): no HMI row shows it, which is why IR 22 stays a conflict.
- **Overview (area 5):** `sub_0800b350` prints `(Peps+5)` digits 5..1 + `W`, `(Veps+5)` digits 5..1 + `V`, `(Feps+5)/10` as `NN.N` + `Hz` — i.e. all three rounded, not truncated (contrast the PV block, which truncates). It also shows an EPS icon when the bank mode byte is `0x40`/`0x80`/`0x88` (off-grid modes).
- **Overview (area 7, load):** `sub_0800b46c` prints `u32 0x2000d0e4+0x70` (the Data › Grid `Pload` source) truncated to whole W (`23456` → `2345W`) and animates the flow arrows when it is ≥ 501 (50.1 W). **No input register in IR 0-199 serves `0x2000d154`** (IR 170 serves the Data › LOAD `Pload`, `0x2000d168` — a different value), so area 7 has no register counterpart here.
- **Render check** (`/home/user/trace/ir-ups/run2.py`, `run4.py`, seeds re-applied on filler entry): `ce7e=2401, cebc=6002, ce8c=1203, ce8e=1198, d144=12345, d16c=1500, d148=6001, d14c=6344, d16e=700, d170=800` → Data › UPS p1 shows `Veps: 240.1V  Feps: 60.0Hz / VepsL1N: 120.3V  VepsL2N: 119.8V / Peps: 1234.5W  Seps: 1500.0VA / PepsL1N: 600.1W  SepsL1N: 700.0VA / PepsL2N: 634.4W  SepsL2N: 800.0VA`. Overview with `ce7e=2406, cebc=5996, d144=12345, d154=23456` → area 5 `1235W / 241V / 60.0Hz`, area 7 `2345W`.

- **IR 22's low nibble vs the 18kPV (2026-12):** the 18kPV serves IR 22 as one plain u16
  (`0x20009a30`, written whole by its frame parser `sub_08021b9c` as `hi*256+lo`), which its LCD shows as
  `ExitReason2`. The 12000XP doesn't: its getter (`0x0801e600`-`0x0801e612`) takes
  `0x2000bb6a & 0xfff0` and ORs in `0x2000bb6c & 0xf`. In the USART2 tag parser `sub_08025ab8`,
  `0x2000bb6c` is a **separate byte** of the same frame, stored right after `NextStatus`
  (`0x2000cf37`) and two bytes to `0x2000db49`/`0x2000db4a`, and followed by `0x2000bb6d`. So the
  12000XP's IR 22 splices a second status field into ExitReason2's low nibble, and the HMI
  `ExitReason2` row (which shows `0x2000bb6a` whole) differs from IR 22 in those 4 bits. The
  18kPV evidence therefore doesn't explain the nibble. It confirms the splice is specific to the
  12000XP image ([docs/31](../../31-factory-quirks.md) Q23). Rating unchanged (conflict).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 20 26`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 20 | u16 `0x200099fc` | `505B` | Data › UPS (p15) `Vups`, u16 4.1 digits `V`; home (p8) 3.1 `V` |
| IR 21 | u16 `0x20009a2e` | `5084` | Data › Other (p16) `ExitReason1/2`, first value, u16 5.0 |
| IR 22 | u16 `0x20009a30` | `5085` | p16 `ExitReason1/2`, second value |
| IR 23 | u16 `0x20009a08` | `505E` | p15 `Fups`, u16 4.2 `Hz`; p8 2.2 `Hz` |
| IR 24 | u32 `0x200098a4` (÷10) | `505F` | home (p8) only, UPS block: 4.1 `kW` in our `14_` files, whole `W` on the panel photo. The p15 `Pups` field is VP `5073`, which this filler doesn't fill from RAM |
| IR 25 | u32 `0x200098a8` (÷10) | `5064` | p15 `Sups`, u16 5.0 `VA` |

**18kPV rating.** The 18kPV manual does not describe the Data › UPS or Data › Other pages (searched:
UPS, EPS, backup, load voltage, apparent power, exit reason). Its home-screen figure (18kPV manual p.30)
shows, beside the UPS socket icon, `237.4V` over `49.99Hz`: the home fields `505B` (3.1 `V`) and `505E`
(2.2 `Hz`), which `trace18k.py` proves equal IR 20 and IR 23. So IR 20 and IR 23 are **very high**
(LCD + 18kPV manual figure + Modbus PDF, units and decimals included). The figure shows no UPS power
or apparent power, so on v2.7.6 alone IR 25 was **medium**. The older revisions settle it: their Data › UPS
figure (18kPV manual v2.4.2 p.76; v2.1 p.81, v1.3.0 p.57) labels `Sups` where LCD p15 has it, and
their Monitor Center Chart glossary (v2.4.2 p.59; v2.1 p.61, v1.3.0 p.44) defines `S Backup Output(VA)`
as the load's apparent power, in VA. LCD + manual + Modbus PDF: IR 25 is **very high** and
18kPV-traced again. IR 24 was medium: the glossary's `P Backup Output(W)` names the quantity,
but IR 24 reaches only the home page's UPS-block power field (VP `505F`), which our LCD files
describe as `kW` 1 dp (Q16). The UPS page's `Pups` is a different VP. A photo of the home page on a
physical unit running FAAB-1Bxx ([provenance.md](provenance.md#18kpv-panel-photo)) shows that field as
`0W`, whole watts, in the UPS block beside `252.9V` / `59.99Hz`. With the glossary and the Modbus PDF's
1 W, IR 24 is **very high** and 18kPV-traced. The value shown is 0, so the photo proves the format
(W, 0 dp) rather than a magnitude. IR 21/22 are the
exit-reason words, rated **high** and 18kPV-traced: the same Data › Other figure labels `ExitReason1/2`
in the same place as LCD p16, so LCD + manual agree and the Modbus PDF's S/T-phase EPS voltages are set
aside on this image ([provenance.md](provenance.md#confidence-scale)). No manual lists the code values.

The 18kPV LCD says "UPS" for the Modbus PDF's EPS output. IR 21/22 carry the DSP's exit-reason
words on the 18kPV. On the 12000XP they carry debug bytes, so neither model serves the Modbus PDF's
S/T-phase EPS voltages here.

### Real-unit monitoring log (12000XP)

> Source: [real-unit monitoring log](provenance.md#real-unit-monitoring-log). It covers one day
> at about 4-minute samples. It includes about 1.7 h off-grid, 17:01 to the end of the log. The raw
> IR 21/22 words are the server's `vepss`/`vepst` columns ×10. This is black-box evidence: it
> doesn't change the ratings above.

- ✅ **IR 21 is two debug bytes (`Run_Trace << 8 | NextStatus`), not a voltage.** The server
  shows 513.6, 1281.6 or 1004.8 V. Those are the words below:

  | IR 21 | Run_Trace | NextStatus | when |
  |---|---|---|---|
  | `0x1410` | `0x14` | `0x10` | on-grid, battery idle |
  | `0x3210` | `0x32` | `0x10` | on-grid, AC charging (09:01-09:33) |
  | `0x2740` | `0x27` | `0x40` | off-grid (from 17:01) |

  NextStatus `0x10` on-grid and `0x40` off-grid match the bank mode bytes the trace gives
  (on-grid `0x04`/`0x10`; the overview's EPS icon for `0x40`/`0x80`/`0x88`).
- ✅ **IR 22 is a constant status word.** It reads `0x1040` on every sample, across on-grid,
  AC-charge and off-grid. That fits an ExitReason2-derived word with nothing to report. It doesn't
  explain the low nibble (`0x0`).
- ✅ **IR 24/25 (Peps/Seps) read 0 on every on-grid sample and carry the load off-grid**
  (Peps up to about 1.1 kW), matching the emulator's "non-zero only off-grid". Seps ≥ Peps on
  every off-grid sample.
- ✅ **IR 20 vs IR 127/128:** Veps is L1N + L2N to within 0.8 V on every sample.
- ✅ **IR 23 vs IR 15:** off-grid, the unit was really islanded and not just relabelled.
  IR 12 stayed at 243-247 V the whole time while grid import (IR 27) was 0. The
  gap between IR 12 and IR 20 grew from about 1.3 V on-grid to about 7 V, and Feps drifted from
  Fac. The switch happened at the same sample where IR 126 bit 8 (AC-First active) cleared
  ([IR 121-126](IR121_126-generator.md#real-unit-monitoring-log-12000xp)). The likely cause is an
  AC-First window ending at 17:00, but that's an inference: the log doesn't carry HR 152-157.

### Terminology / discrepancies

- Modbus PDF `VepsR` "R-phase off-grid voltage" vs HMI `Veps` vs 12000XP manual "load voltage" — same quantity (the 12000XP's L1-L2 split-phase output; the Modbus PDF's R/S/T naming is the 3-phase 18kPV superset).
- **IR 20 is not zero on-grid; it tracks grid voltage a little low.** On-grid, IR 20 reads close to IR 12, about 1-2 V under it (about 1.3 V in the [monitoring log](#real-unit-monitoring-log-12000xp); a user report on another 12000XP saw about 2 V). Off-grid it reads the inverter's own output. *Traced:* the ARM doesn't cause this. The IR 20 getter is a raw `ldrh` of bank `+0x22` with no mode test, and `+0x22` comes from its own field of the USART2 tag-2 frame (frame `+0x1b`), separate from grid R (`+0x17` → IR 12) ([docs/33](../../33-usart2-telemetry-bank.md)). Any on-grid substitution would have to happen upstream in the DSP or safety CPU, and those images aren't traced for this field. *Inference, not proven:* on-grid, the transfer relay ties the EPS/load port to the grid ([docs/18](../../18-power-path-relays.md)). The EPS sense channel then measures grid voltage through the relay, and the small gap is relay/wiring drop plus a calibration mismatch between the two channels. **Read IR 20 as "voltage at the load port, whatever feeds it", not "inverter output, 0 when idle".** Downstream maps shouldn't use IR 20 ≠ 0 to tell whether EPS is active; use the mode (IR 0, or IR 21's `NextStatus` byte `0x40`) instead. *To settle it:* log IR 12/20/193/194/127/128 together. A gap that grows with backup-load current (per leg) points to relay drop, a gap that's a fixed percentage of grid voltage points to gain mismatch, and an exactly constant volt offset would point to an upstream computed value (then record it in [docs/31](../../31-factory-quirks.md)).
- Modbus PDF "off-grid inverter power" vs 12000XP manual "active power of load" — same `Peps`.
- **IR 21/22 vs the Modbus PDF:** the Modbus PDF says EPS voltages S/T; this image serves debug bytes (`Run_Trace`/`NextStatus`, `ExitReason2`). On the 12000XP, IR 21 is resolved (high: HMI + 12000XP manual agree); IR 22 stays a conflict until the low nibble (`0x2000bb6c`) is explained. Do not publish IR 21/22 as voltages for the 12000XP; the per-leg EPS voltages are IR 127/128. Not resolved whether a 3-phase image serves real voltages here.
- **IR 24 Peps is the home-screen EPS block (Fig 14.2 area (5), 12000XP manual p.44)** and is non-zero only off-grid: in every emulator case it read 0 on-grid (modes `0x04`/`0x10`) even with EPS-port power present, which goes to IR 211 instead. Off-grid it followed the EPS-port bank word (`+0x64`) when set, else the inverter word (`+0x70`); that rule is not pinned. Peps is one of the two addends of IR 170 (total load); see [Load powers](IR153_235-beyond-spec.md#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived).
- The HMI shows `Peps`/`Seps` with a decimal the register does not carry: `Seps` tenths are always 0 (RAM is whole VA); `Peps` tenths exist in RAM but IR 24 truncates them.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Load-power derivation (factory oracle):** `test_load_power_derivation` in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) seeds the signed safety-CPU bank words and checks IR 24 (Peps = 0 on-grid; follows the EPS-port word off-grid) on-grid and off-grid.
- **IR 20 (VepsR) / IR 23 (Feps):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`veps_r`, `feps`), asserted by `test_safety_cpu_telemetry_reaches_modbus`.
- **IR 24 (Peps) / IR 25 (Seps):** ARM-computed, served (T07) — [`test_telemetry.py`](../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../tests/telemetry_contract.py): **Peps** is scaled `IR = (uint16_t)(internal_0.1W / 10)`; **Seps** (apparent power) is served **1:1 in VA** (no /10 — its getter reads a u16 source). Host [`test_telemetry.c`](../../../tests/test_telemetry.c).
- **IR 21 / 22 (VepsS / VepsT):** _No automated test exercises this register yet — a focused test is welcome._

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 20 | VepsR | u16 `0x20006a9a` raw | — | the 6000XP manual's LCD lists per-leg `UPS1`/`UPS2 V` only (p.38 area 5), not the line voltage |
| IR 21 | VepsS | byte `0x20006b30` + byte `0x20006b33` | — | the 12000XP and 18kPV reuse this slot for debug codes; the 6000XP's use is not traced |
| IR 22 | VepsT | u16 `0x20005a5e` + byte `0x20005a60` | — | the 12000XP and 18kPV reuse this slot for debug codes. On the 6000XP the low nibble (byte `0x20005a60`, unpacked at `0x080202f6` from a received frame, likely the DSP's; inferred) is the access level the LCD menu checks: settings 26-29, 31 and 32 are offered only when it is 2 or more (`0x0800b002`; `tools/seg6k.py`); the upper 12 bits' use is not traced |
| IR 23 | Feps | u16 `0x20006ac6` raw | — | p.38 LCD area 5 (UPS cycle) `UPS1 Hz` (one frequency for both legs) |
| IR 24 | Peps | u32 `0x20006b94` ÷ 10 | — | the 6000XP manual's LCD lists per-leg UPS1/UPS2 kW only (p.38 area 5), not a total |
| IR 25 | Seps | u16 `0x20006bbc` raw | — | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| IR 23 | Feps | area 5 (UPS) page 2 of 5; seeding `0x20006ac6` with 456/5678/271 shows 4.6/56.8/2.7 (= register × 0.01) |
