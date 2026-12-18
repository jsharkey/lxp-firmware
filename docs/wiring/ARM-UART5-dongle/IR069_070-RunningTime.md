# IR 69-70 — RunningTime (L/H)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range |
|---|---|---|---|
| IR 69 | RunningTime L | 1 s | 32-bit low word |
| IR 70 | RunningTime H | 1 s | 32-bit high word |

## Where the data comes from

**ARM-local** — a cumulative run-time counter the ARM maintains. Clearable via
`HR 11` ResetSetting.EnergyRecordClr ("power and running time reset",
[`HR011-ResetSetting`](HR011-ResetSetting.md)). 32-bit value uses the
dongle's word+byte-swapped encoding.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 69 | RunningTime L | Running time (low word of u32) | s | 1 | 0 | no | medium (firmware trace + PDF; no HMI/manual counterpart) | no | low (served from u32 `0x20007f9c`; no LCD field) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 70 | RunningTime H | Running time (high word of u32) | s | 1 | 0 | no | medium | no | low (served from u32 `0x20007f9c`; no LCD field) | EG4-18KPV-12LV-Modbus-Protocol.pdf |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| RunningTime (IR 69/70) | name | `RunningTime L` / `RunningTime H`, "runtime" (protocol p.10) | no Data-menu row reads it | not mentioned | medium |
|  | unit / scale | second | — | — | medium (firmware: +1 per counter step, see below) |
|  | semantics | none given | — | — | medium (firmware: counts only while State ≥ 3) |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` cases 69/70 both read the u32 at `0x2000c962` (`0x2000c95c+6`): IR 69 = low half, IR 70 = high half (probe `0x00001234` → IR 69 `0x1234`, IR 70 `0x0000`).
- **Writer:** periodic task `sub_080365b0` — when `IR_STATE` (`0x2000d184`) ≥ 3, a divide-by-2 prescaler (`0x2000dbcd`) increments `0x2000c962` (and a companion u32 at `0x2000c96a`) every second call. So the counter does not run in Standby (0), Fault (1) or Programming (2). The 1 s step relies on that task's period (2 Hz), which the existing T07 test pins rather than this static read.
- **Clear:** `sub_08013590` zeroes `0x2000c962` together with the energy totals — the HR 11 energy/run-time reset.
- **HMI end:** none; not rendered.

### Terminology / discrepancies

- None: only the PDF names this field. Note the state-gating comparison is numeric (`State ≥ 3`), so every operating mode ≥ `0x04` counts — "running time" means time in any non-standby, non-fault mode, not grid-connected time.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 69 / IR 70 (RunningTime):** ARM-maintained u32 seconds counter served as a low/high register pair (T07) — [`test_telemetry.py`](../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../tests/telemetry_contract.py) confirm IR 69 = `runtime & 0xFFFF`, IR 70 = `runtime >> 16`. The counter advances 1/s only while running (`op_state >= 3`, like the factory); host [`test_telemetry.c`](../../../tests/test_telemetry.c). (Cross-boot persistence is not yet reimplemented — follow-up.)
