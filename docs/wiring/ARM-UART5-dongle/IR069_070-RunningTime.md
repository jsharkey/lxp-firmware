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

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 69 | RunningTime L | Running time (low word of u32) | s | 1 | 0 | no | medium (firmware trace + Modbus PDF; no HMI field, 12000XP manual silent) | no | low (served from u32 `0x20007f9c`; no LCD field; 18kPV manual silent) | no | medium (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 70 (`tools/parity6k.py energy`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u32 `0x200064b2` low half; 6000XP manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |
| IR 70 | RunningTime H | Running time (high word of u32) | s | 1 | 0 | no | medium (as IR 69) | no | low (as IR 69) | no | medium (ARM-parity rule A, kind 3: the same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 70 (`tools/parity6k.py energy`) (the high half of the same u32 as IR 69); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u32 `0x200064b2` high half; 6000XP manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 69-70 RunningTime | Modbus PDF p.10 | `RunningTime L` / `RunningTime H` | run time, in seconds, as a low/high word pair |
|  | others | — | silent (no HMI/LCD field on any model; no EG4 or Lux manual entry; the Monitor Center Overview's `GEN Runtime` p.7 is the generator's run time, not this counter) |

| field | description | vs Monitor Center |
|---|---|---|
| IR 69 RunningTime L | Low word of a u32 run-time counter in seconds (IR 70 is the high word). On the 12000XP it counts up once a second only while the operating state is 3 or above, so standby, fault and programming time don't count; HR 11's energy/run-time reset clears it. 18kPV and 6000XP serve a u32 the same way; their writers' state gating isn't traced. | — (silent) |
| IR 70 RunningTime H | High word of the same u32 run-time counter as IR 69. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| RunningTime (IR 69/70) | name | `RunningTime L` / `RunningTime H`, "runtime" (Modbus PDF p.10) | no Data-menu row reads it | not mentioned | medium |
|  | unit / scale | second | — | — | medium (firmware: +1 per counter step, see below) |
|  | semantics | none given | — | — | medium (firmware: counts only while State ≥ 3) |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` cases 69/70 both read the u32 at `0x2000c962` (`0x2000c95c+6`): IR 69 = low half, IR 70 = high half (probe `0x00001234` → IR 69 `0x1234`, IR 70 `0x0000`).
- **Writer:** periodic task `sub_080365b0` — when `IR_STATE` (`0x2000d184`) ≥ 3, a divide-by-2 prescaler (`0x2000dbcd`) increments `0x2000c962` (and a companion u32 at `0x2000c96a`) every second call. So the counter does not run in Standby (0), Fault (1) or Programming (2). The 1 s step relies on that task's period (2 Hz), which the existing T07 test pins rather than this static read.
- **Clear:** `sub_08013590` zeroes `0x2000c962` together with the energy totals — the HR 11 energy/run-time reset.
- **HMI end:** none; not rendered.
- **Tried to raise it (re-rating pass):** `tools/ramxref.py 0x2000c962` finds only the IR getter, the writer `sub_080365b0` and the clear `sub_08013590`. No HMI draw or Data row reads it, so there's no screen to render. The 12000XP manual has no run-time or operating-hours reading (searched "running time", "run time", "runtime", "hours"). It stays medium on firmware trace + Modbus PDF.

### 18kPV

IR 69/70 serve the u32 at `0x20007f9c` (`tools/reg_ram_trace.py` on FAAB-1Bxx). No DWIN filler reads that RAM (`tools/dwin_vp_trace.py`, both the 50xx and the 51xx settings blocks), and the 18kPV manual doesn't mention a running-time reading. So it stays low: served, but with no LCD or manual signal (its writer on this image was not traced).

### Terminology / discrepancies

- None: only the Modbus PDF names this field. Note the state-gating comparison is numeric (`State ≥ 3`), so every operating mode ≥ `0x04` counts — "running time" means time in any non-standby, non-fault mode, not grid-connected time.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 69 / IR 70 (RunningTime):** ARM-maintained u32 seconds counter served as a low/high register pair (T07) — [`test_telemetry.py`](../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../tests/telemetry_contract.py) confirm IR 69 = `runtime & 0xFFFF`, IR 70 = `runtime >> 16`. The counter advances 1/s only while running (`op_state >= 3`, like the factory); host [`test_telemetry.c`](../../../tests/test_telemetry.c). (Cross-boot persistence is not yet reimplemented — follow-up.)

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 69 | RunningTime L | u32 `0x200064b2` low half | — | silent |
| IR 70 | RunningTime H | u32 `0x200064b2` high half | — | silent |
