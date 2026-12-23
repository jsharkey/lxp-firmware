# IR 69-70 — RunningTime (L/H)

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 69 | RunningTime L | Running time (low word of u32) | Low word of a u32 run-time counter in seconds (IR 70 is the high word). On the 12000XP it counts up once a second only while the operating state is 3 or above, so standby, fault and programming time don't count; HR 11's energy/run-time reset clears it. 18kPV and 6000XP serve a u32 the same way; their writers' state gating isn't traced. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 70 | RunningTime H | Running time (high word of u32) | High word of the same u32 run-time counter as IR 69. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 69 there is [the high word of the load energy total](GB-IR042_119-energy.md), and IR 70 is 0.
- **One u32 in seconds**, low word at IR 69 and high word at IR 70, on every model.
- **No model shows it** on a screen, and no manual describes it.
- **On the 12000XP it counts only while the operating state is 3 or above**, so standby, fault and programming time don't
  count. The state gating isn't traced on the 18kPV or the 6000XP.
- **It can be cleared** by HR 11's energy and run-time reset ([`HR011-ResetSetting`](HR011-ResetSetting.md)).

## 12000XP

> Firmware: `ceaa-07xx`.

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 69 | RunningTime L | s | 1 | 0 | no | medium | no |
| IR 70 | RunningTime H | s | 1 | 0 | no | medium | no |

### Where the data comes from

- **Served from:** u32 `0x2000c962`, a cumulative counter the ARM keeps itself. The 32-bit value uses the dongle's
  word+byte-swapped encoding.
- **Counts:** +1 per second while the operating state is ≥ 3 ([trace](#trace-evidence-12000xp)).
- **Cleared by:** `HR 11` ResetSetting.EnergyRecordClr ("power and running time reset",
  [`HR011-ResetSetting`](HR011-ResetSetting.md)).
- **Shown as:** nothing.

### Why these ratings

| field | basis |
|---|---|
| IR 69, IR 70 | **medium:** firmware trace + Modbus PDF (name, and the unit second). No HMI draw or Data row reads the counter, so there is no screen to render, and the 12000XP manual has no run-time or operating-hours reading (searched "running time", "run time", "runtime", "hours") |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build.

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 69 | RunningTime L | s | 1 | 0 | no | low | no |
| IR 70 | RunningTime H | s | 1 | 0 | no | low | no |

- **Served from:** u32 `0x20007f9c` (`tools/reg_ram_trace.py` on FAAB-1Bxx). Its writer on this image isn't traced.
- **Shown as:** nothing. No DWIN filler reads that RAM (`tools/dwin_vp_trace.py`, both the 50xx and the 51xx settings
  blocks).

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 69, IR 70 | **low:** served, but no LCD field shows it and the 18kPV manual doesn't mention a running-time reading |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 69 | RunningTime L | s | 1 | 0 | no | medium | no |
| IR 70 | RunningTime H | s | 1 | 0 | no | medium | no |

### Where each register lives (6000XP)

| reg | field | served from | 6000XP manual |
|---|---|---|---|
| IR 69 | RunningTime L | u32 `0x200064b2` low half | silent |
| IR 70 | RunningTime H | u32 `0x200064b2` high half | silent |

Neither is shown on the emulated segment LCD (`tools/seg6k.py`).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 69, IR 70 | **medium:** ARM-parity rule A, kind 3, which carries over the 12000XP's rating ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). The same DSP frames through both images' power calculation and energy integrator (sub-accumulator residuals equal too) give the same served value in 70/70 runs, non-zero in 70 (`tools/parity6k.py energy`). The Modbus PDF is the only document that names it |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 69 | RunningTime L | s | 1 | 0 | no | medium | no |
| IR 70 | RunningTime H | s | 1 | 0 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 69 | `0x2000cc20` u32 |
| IR 70 | `0x2000cc20` u32 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 69, IR 70 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): one 32-bit counter that adds 1 every two half-second ticks. Unlike the 12000XP it counts in every state tried, standby and fault included |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 69-70 RunningTime | Modbus PDF p.10 | `RunningTime L` / `RunningTime H` | run time, in seconds, as a low/high word pair |
|  | others | — | silent (no HMI/LCD field on any model; no EG4 or Lux manual entry; the Monitor Center Overview's `GEN Runtime` p.7 is the generator's run time, not this counter) |

The Monitor Center is silent on: IR 69 RunningTime L, IR 70 RunningTime H.

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` cases 69/70 both read the u32 at `0x2000c962` (`0x2000c95c+6`): IR 69 = low half, IR 70 = high half (probe `0x00001234` → IR 69 `0x1234`, IR 70 `0x0000`).
- **Writer:** periodic task `sub_080365b0` — when `IR_STATE` (`0x2000d184`) ≥ 3, a divide-by-2 prescaler (`0x2000dbcd`) increments `0x2000c962` (and a companion u32 at `0x2000c96a`) every second call. So the counter does not run in Standby (0), Fault (1) or Programming (2). The 1 s step relies on that task's period (2 Hz), which the existing T07 test pins rather than this static read.
- **Clear:** `sub_08013590` zeroes `0x2000c962` together with the energy totals — the HR 11 energy/run-time reset.
- **All users of the counter:** `tools/ramxref.py 0x2000c962` finds only the IR getter, the writer `sub_080365b0` and the clear `sub_08013590`.

### Names and terminology

Only the Modbus PDF names this field. The state comparison is numeric (`State ≥ 3`), so every operating mode ≥ `0x04` counts:
"running time" means time in any non-standby, non-fault mode, not grid-connected time.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 69 / IR 70 (RunningTime):** ARM-maintained u32 seconds counter served as a low/high register pair (T07) — [`test_telemetry.py`](../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../tests/telemetry_contract.py) confirm IR 69 = `runtime & 0xFFFF`, IR 70 = `runtime >> 16`. The counter advances 1/s only while running (`op_state >= 3`, like the factory); host [`test_telemetry.c`](../../../tests/test_telemetry.c). (Cross-boot persistence is not yet reimplemented — follow-up.)

## History

- 2026-12: IR 69 and IR 70 on the 6000XP went from low to medium, by ARM parity with the 12000XP.
