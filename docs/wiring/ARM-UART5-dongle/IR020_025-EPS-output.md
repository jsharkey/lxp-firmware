# IR 20-25 — EPS (off-grid) output

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | source |
|---|---|---|---|---|
| IR 20 | VepsR (L1) | 0.1 V | 0-65535 | USART2 bank `BANK+0x22` — HMI `Veps` |
| IR 21 | VepsS (PDF) — **on the 12000XP: `Run_Trace`<<8 \| `NextStatus`** | (not a voltage) | 0-65535 | USART2 bank bytes `BANK+0xd8` (high) / `+0xdb` (low) |
| IR 22 | VepsT (PDF) — **on the 12000XP: `ExitReason2`-derived** | (not a voltage) | 0-65535 | `0x2000bb6a & 0xfff0` \| (`0x2000bb6c & 0xf`) |
| IR 23 | Feps | 0.01 Hz | 0-65535 | USART2 bank `BANK+0x60` — EPS output frequency |
| IR 24 | Peps | 1 W | 0-65535 | ARM-computed `0x2000d144` (0.1 W) ÷ 10 — EPS active power |
| IR 25 | Seps | 1 VA | 0-65535 | ARM-computed `0x2000d16c` (1 VA) — EPS apparent power |

> **Correction (provenance pass, ceaa-07xx):** IR 21 and IR 22 are **not** EPS
> voltages on this image. IR 21 packs the two USART2-bank bytes the HMI shows as
> `Run_Trace` (`+0xd8`) and `NextStatus` (`+0xdb`); IR 22 is served from the
> `ExitReason2` word. The earlier "EPS voltage S / L2 (two bytes combined)" label
> (here and in docs/33 §2) was the PDF name applied to an unexplained byte pair.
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

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 20 | VepsR | EPS (off-grid) output voltage (L1-L2) | V | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Vups`, 0.1 V) | HMI trace |
| IR 21 | VepsS | PDF: EPS voltage S — 12000XP serves `Run_Trace`<<8 \| `NextStatus` (debug bytes) | — | 1 | 0 | no | conflict | yes | conflict (LCD: `ExitReason1`; PDF: EPS voltage S) | firmware trace |
| IR 22 | VepsT | PDF: EPS voltage T — 12000XP serves an `ExitReason2`-derived word | — | 1 | 0 | no | conflict | yes | conflict (LCD: `ExitReason2`; PDF: EPS voltage T) | firmware trace |
| IR 23 | Feps | EPS output frequency | Hz | 0.01 | 1 (HMI) / 2 (register) | yes | very high | yes | high (PDF + LCD `Fups`, 0.01 Hz) | HMI trace |
| IR 24 | Peps | EPS active power | W | 1 | 0 | yes | very high | no | medium (served; reaches only the home page's unlabelled kW field; the UPS page's `Pups` is a different VP) | HMI trace |
| IR 25 | Seps | EPS apparent power | VA | 1 | 0 | yes | very high | yes | high (PDF + LCD `Sups`, VA) | HMI trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| VepsR (IR 20) | name | `VepsR`, R-phase off-grid output voltage (protocol p.8) | `Veps:` Data › UPS p1/2 row 1; overview area (5), middle line | `Veps` load voltage (p.50, Fig 14.10); overview area 5 "UPS/EPS output" voltage (p.44, Fig 14.2) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`240.1V`); overview whole V, **rounded** (`2406` → `241V`) | V | very high |
| VepsS (IR 21) | name | `VepsS`, S-phase off-grid voltage (protocol p.8) | not a voltage on any 12000XP screen; its two bytes are the Data › Other rows `Run_Trace:` (high byte) and `NextStatus:` (low byte) | `NextStatus`, `Run_Trace` (p.51, Fig 14.13) — debug fields | conflict |
|  | unit / scale | 0.1 V | — (raw bytes, fmt 9 integer) | — | conflict |
| VepsT (IR 22) | name | `VepsT`, T-phase off-grid voltage (protocol p.8) | the word's upper 12 bits are the Data › Other `ExitReason2:` source (`0x2000bb6a`); low nibble from `0x2000bb6c` | `ExitReason2` debug (p.51) | conflict |
|  | unit / scale | 0.1 V | — | — | conflict |
| Feps (IR 23) | name | `Feps`, off-grid output frequency (protocol p.8) | `Feps:` Data › UPS p1; overview area (5), bottom line | `Feps` load frequency (p.50, Fig 14.10); area 5 (p.44) | very high |
|  | unit / scale | 0.01 Hz | RAM is 0.01 Hz; UPS filler ÷10 → fmt 10 (0.1 Hz, `6002` → `60.0Hz`); overview (x+5)/10 → 0.1 Hz rounded (`5996` → `60.0Hz`) | Hz (figure shows `0.0Hz`) | very high |
| Peps (IR 24) | name | `Peps`, off-grid inverter power (protocol p.8) | `Peps:` Data › UPS p1; overview area (5), top line | `Peps` active power of load (p.50); area 5 power (p.44) | very high |
|  | unit / scale | W | RAM 0.1 W; Data tab 0.1 W 1 dp (`12345` → `1234.5W`); overview whole W rounded (`1235W`); register = RAM ÷ 10 truncated (`1234`) | W (figure `0.0W`) | very high |
| Seps (IR 25) | name | `Seps`, off-grid apparent power (protocol p.8) | `Seps:` Data › UPS p1 | `Seps` apparent power of load (p.50) | very high |
|  | unit / scale | VA | RAM 1 VA; filler ×10 into fmt 11 (0.1 VA) → `1500` shows `1500.0VA` (the tenth is always 0) | VA (figure `0.0VA`) | very high |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec`: case 20 `ldrh [0x2000ce5c+0x22]` (`0x2000ce7e`) raw; case 21 `(byte[+0xd8] << 8) | byte[+0xdb]` (`0x2000cf34`/`0x2000cf37`); case 22 `(u16[0x2000b910+0x25a] & 0xfff0) | (byte[+0x25c] & 0xf)`; case 23 `ldrh [+0x60]` (`0x2000cebc`) raw; case 24 `u32[0x2000d0e4+0x60] / 10`; case 25 `ldrh [0x2000d0e4+0x88]` raw (probe `reg_ram_trace.py`: `0x1234→0x1234`, `0x01d2` for ÷10).
- **HMI end:** UPS filler `sub_0800e3ba` (rows at `0x20001bd8…`) copies `+0x22` raw → `Veps` (fmt 0), `+0x60`×0xcccd>>19 (÷10) → `Feps` (fmt 10), `u32 d0e4+0x60` raw → `Peps` (fmt 3), `u16 d0e4+0x88`×10 → `Seps` (fmt 11). `Run_Trace`/`NextStatus` rows (Other tab) read `0x2000cf34`/`0x2000cf37`; `ExitReason2` reads `0x2000bb6a` (`hmi_data_trace.py`).
- **Overview (area 5):** `sub_0800b350` prints `(Peps+5)` digits 5..1 + `W`, `(Veps+5)` digits 5..1 + `V`, `(Feps+5)/10` as `NN.N` + `Hz` — i.e. all three rounded, not truncated (contrast the PV block, which truncates). It also shows an EPS icon when the bank mode byte is `0x40`/`0x80`/`0x88` (off-grid modes).
- **Overview (area 7, load):** `sub_0800b46c` prints `u32 0x2000d0e4+0x70` (the Data › Grid `Pload` source) truncated to whole W (`23456` → `2345W`) and animates the flow arrows when it is ≥ 501 (50.1 W). **No input register in IR 0-199 serves `0x2000d154`** (IR 170 serves the Data › LOAD `Pload`, `0x2000d168` — a different value), so area 7 has no register counterpart here.
- **Render check** (`/home/user/trace/ir-ups/run2.py`, `run4.py`, seeds re-applied on filler entry): `ce7e=2401, cebc=6002, ce8c=1203, ce8e=1198, d144=12345, d16c=1500, d148=6001, d14c=6344, d16e=700, d170=800` → Data › UPS p1 shows `Veps: 240.1V  Feps: 60.0Hz / VepsL1N: 120.3V  VepsL2N: 119.8V / Peps: 1234.5W  Seps: 1500.0VA / PepsL1N: 600.1W  SepsL1N: 700.0VA / PepsL2N: 634.4W  SepsL2N: 800.0VA`. Overview with `ce7e=2406, cebc=5996, d144=12345, d154=23456` → area 5 `1235W / 241V / 60.0Hz`, area 7 `2345W`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 20 26`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 20 | u16 `0x200099fc` | `505B` | Data › UPS (p15) `Vups`, u16 4.1 digits `V`; home (p8) 3.1 `V` |
| IR 21 | u16 `0x20009a2e` | `5084` | Data › Other (p16) `ExitReason1/2`, first value, u16 5.0 |
| IR 22 | u16 `0x20009a30` | `5085` | p16 `ExitReason1/2`, second value |
| IR 23 | u16 `0x20009a08` | `505E` | p15 `Fups`, u16 4.2 `Hz`; p8 2.2 `Hz` |
| IR 24 | u32 `0x200098a4` (÷10) | `505F` | home (p8) only, 4.1 `kW`, no label. The p15 `Pups` field is VP `5073`, which this filler doesn't fill from RAM |
| IR 25 | u32 `0x200098a8` (÷10) | `5064` | p15 `Sups`, u16 5.0 `VA` |

The 18kPV LCD says "UPS" for the PDF's EPS output. IR 21/22 carry the DSP's exit-reason
words on the 18kPV. On the 12000XP they carry debug bytes, so neither model serves the PDF's
S/T-phase EPS voltages here.

### Terminology / discrepancies

- PDF `VepsR` "R-phase off-grid voltage" vs HMI `Veps` vs manual "load voltage" — same quantity (the 12000XP's L1-L2 split-phase output; the PDF's R/S/T naming is the 3-phase 18kPV superset).
- PDF "off-grid inverter power" vs manual "active power of load" — same `Peps`.
- **IR 21/22 conflict:** PDF says EPS voltages S/T; this image serves debug bytes (`Run_Trace`/`NextStatus`, `ExitReason2`). Do not publish IR 21/22 as voltages for the 12000XP; the per-leg EPS voltages are IR 127/128. Not resolved whether a 3-phase image serves real voltages here.
- The HMI shows `Peps`/`Seps` with a decimal the register does not carry: `Seps` tenths are always 0 (RAM is whole VA); `Peps` tenths exist in RAM but IR 24 truncates them.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 20 (VepsR) / IR 23 (Feps):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`veps_r`, `feps`), asserted by `test_safety_cpu_telemetry_reaches_modbus`.
- **IR 24 (Peps) / IR 25 (Seps):** ARM-computed, served (T07) — [`test_telemetry.py`](../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../tests/telemetry_contract.py): **Peps** is scaled `IR = (uint16_t)(internal_0.1W / 10)`; **Seps** (apparent power) is served **1:1 in VA** (no /10 — its getter reads a u16 source). Host [`test_telemetry.c`](../../../tests/test_telemetry.c).
- **IR 21 / 22 (VepsS / VepsT):** _No automated test exercises this register yet — a focused test is welcome._
