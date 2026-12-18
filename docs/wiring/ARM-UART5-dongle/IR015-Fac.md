# IR 15 — Fac (grid frequency)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | bank offset |
|---|---|---|---|---|
| IR 15 | Fac | 0.01 Hz | 0-65535 | `BANK+0x5e` |

## Where the data comes from

**The USART2 bank** (`BANK+0x5e`) — the safety CPU's own grid-frequency
measurement, relayed over USART2 ([`docs/33`](../../33-usart2-telemetry-bank.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 15 | Fac | Grid frequency | Hz | 0.01 | 2 (HMI shows 1) | yes | very high | yes | high (PDF + LCD `Fgrid`, 0.01 Hz) | HMI trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Fac (IR 15) | name | `Fac`, mains frequency (protocol p.8) | `Fgrid:` Data › Grid p1 row 1 (right); overview area (6) `xx.xHz` above the grid voltage (grid branch, IR 77 bit 0 = 0) | `Fgrid` grid frequency (p.50, Fig 14.9); area 6 (p.44, Table 14.1 / Fig 14.2) | very high |
|  | unit / scale | 0.01 Hz, 0-65535 | register = RAM raw = **0.01 Hz**; Data tab shows RAM ÷10 **truncated** at 0.1 Hz (`6005 → 60.0Hz`); overview shows `(RAM+5) ÷10` = **rounded** to 0.1 Hz (`6005 → 60.1Hz`) | Hz | very high |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 15 (`0x0801e596`) reads `0x2000ceba` (bank `0x2000ce5c+0x5e`) raw (probe `0x1234 → 0x1234`).
- **HMI end:** Grid-tab row `Fgrid:` ← `0x2000ceba` ÷10 (probe `0x1234 → 0x1d2`), fmt 10 (0.1 Hz). Overview `sub_0800b51c` computes `(bank[+0x5e] + 5) / 10` and prints `dd.dHz`.
- **Composed transforms:** IR 15 raw `r` (0.01 Hz) ⇒ Data tab `floor(r/10)/10` Hz, overview `round(r/10)/10` Hz. Both consistent with 0.01 Hz on the register.
- **Render check** (seed injected at draw entry): `0x2000ceba = 6001` → `Fgrid: 60.0Hz`; `= 6005` → Data tab `60.0Hz`, overview `60.1Hz`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 15 16`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 15 | u16 `0x20009a02` | `5033` | Data › Grid (p14) `Fgrid`, u16 4.2 digits `Hz` (two decimals, unlike the 12000XP's one) |

### Terminology / discrepancies

- PDF `Fac` "mains frequency" vs HMI/manual `Fgrid` "grid frequency" — same quantity.
- Displays wanting HMI parity: 1 dp; the register itself carries 2 dp. The two HMI screens round differently (truncate vs round-half-up).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 15 (Fac):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`freq`, 0.01 Hz), asserted by `test_safety_cpu_telemetry_reaches_modbus`. Engine read path in [`test_modbus.c`](../../../tests/test_modbus.c).
