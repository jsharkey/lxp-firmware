# IR 6 — InternalFault (internal DTC)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 6 | InternalFault | Internal diagnostic word | A raw internal diagnostic word. No source defines its codes. **12000XP:** Sent by the safety CPU and copied unchanged. Reads 0 while the undocumented HR 18 isn't 0. **18kPV:** Its source isn't traced. **6000XP:** The same value as the 12000XP from the same inputs. | firmware trace |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 6 there is [the UPS L1 voltage](GB-IR001_025-voltages-currents.md).
- **A raw 16-bit code, no scaling.** No source defines its values.
- **On the 12000XP it reads 0 whenever HR 18 is non-zero** (HR 18 is an undocumented selector that boots 0).
- **Not the fault bitfield:** that is IR 60/61 ([IR060_063](IR060_063-FaultCode_WarningCode.md)). The `E026 Internal Fault`
  code is one of its bits, not this register.
- **No model shows it** on a screen.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 6 | InternalFault | raw | 1 | 0 | no | medium | no |

### Where the data comes from

- **Served from:** the USART2 safety bank, `BANK+0xc8` (`0x2000cf24`, [`docs/33`](../../33-usart2-telemetry-bank.md)),
  copied raw (0-65535).
- **Gate:** an ARM-local byte `0x2000d185` (`0x2000d0e4+0xa1`, the same byte as `STATUS+0x91` counted from `0x2000d0f4`).
  `sub_0801deec` computes `IR6 = (byte d185 == 0) ? BANK+0xc8 : 0`: the two are not OR-combined. The byte boots 0, so
  normally IR 6 is the bank word verbatim (T27: `BANK+0xc8 = 0x1234` → IR 6 = `0x1234`).
- **The gate byte is HR 18:** its only writer is the holding-register write handler `sub_0801f596` (accepts 0-10), and
  the HR getter reads it back as u8. HR 17-18 are blank rows in the Modbus PDF (p.13), so treat HR 18 as an undocumented
  mode/diagnostic selector. When it equals 6 the classifier also ORs fault bits from `BANK+0xb4` into the FaultCode
  ([IR060_063](IR060_063-FaultCode_WarningCode.md)).
- **Shown as:** nothing.

### Why these ratings

| field | basis |
|---|---|
| IR 6 | **medium:** firmware trace (a raw u16 copy, no transform) + Modbus PDF p.8. **Name low:** Modbus PDF only. **Values low:** no source defines them. No HMI row reads the source RAM, and the 12000XP manual is silent (searched: internal, DTC, diagnostic; its Notice › Fault Status page and the `E026 Internal Fault` code are the FaultCode, IR 60/61) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 6 | InternalFault | raw | 1 | 0 | no | low | no |

- **Served from:** bytes `0x20009b2a` and `0x20009628`. What fills them isn't traced.
- **Shown as:** nothing. `tools/trace18k.py ir 6 60` finds no DWIN VP filled from them.

**Why this rating, low:** Modbus PDF only. There is no LCD field to raise it with, and the 18kPV manual is silent.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 6 | InternalFault | raw | 1 | 0 | no | medium | no |

- **Served from:** byte `0x20006bd5` + u16 `0x20006b22`.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`); the 6000XP manual is silent.

**Why this rating, medium:** the 12000XP's rating carries over by ARM-parity rule A, kind 3: the same DSP frames through
both images' state classifier give the same served value in 300/300 runs, non-zero in 259
(`tools/parity6k.py classify`, [docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)).

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 6 | InternalFault | raw | 1 | 0 | no | low | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 6 | `0x2000eb9a` u8, `0x2000e386` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 6 | **low:** Modbus PDF only. High byte = a DSP fault byte, low byte = warning flags the ARM sets (📖). The codes are not worked out |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 6 InternalFault | Modbus PDF p.8 | `InternalFault` | 0-65535; points to an internal DTC table the document doesn't contain |
|  | others | — | silent (no HMI/LCD field on any model; no EG4 or Lux manual entry; the `E026` `Internal Fault` code is a FaultCode bit, IR 60-61; the Monitor Center Overview's `Internal Sample` chart, p.12, holds bus and battery voltages, not this word) |

The Monitor Center is silent on: IR 6 InternalFault.

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 6: `ldrb [0x2000d0e4+0xa1]`; if 0 → `ldrh [0x2000ce5c+0xc8]`, else 0. (`tools/reg_ram_trace.py` probe `→ 0x0000` because the probe also writes the gate byte non-zero.)
- **Black-box:** T27 bank sweep (gate 0) — IR 6 mirrors `BANK+0xc8`.
- **HMI end:** none found; not rendered. `tools/ramxref.py 0x2000cf24` lists only the IR getter and the USART2 tag parser `sub_08025ab8` (its writer); `tools/hmi_data_trace.py` has no row with that source, hidden rows included.

### Names and terminology

- The Modbus PDF says "see Internal DTC definitions" (p.8), a table it does not contain; no code meanings are available from any source (neither the 12000XP manual nor the 18kPV manual defines internal DTCs).
- Our firmware serves the bank word unconditionally; the factory's gate (HR 18 ≠ 0 → 0) is not reimplemented (HR 18 is non-zero only after a write).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Safety-CPU telemetry (T27):** IR 6 is a live bank mirror (`+0xc8`), in the shared
  `SAFETY_TELEMETRY` contract ([`arm_sim_contract.py`](../../../tests/arm_sim_contract.py))
  and asserted ours==factory by `test_safety_cpu_telemetry_reaches_modbus` and the
  per-image self/factory sweeps. Our firmware serves it from the bank
  ([`safety_cpu.c`](../../../src/safety/safety_cpu.c) `PUT(IR_INTERNAL_FAULT, +0xc8)`).
  The factory's gate on the ARM-local byte `0x2000d185` (HR 18; IR 6 = 0 when it is
  non-zero, 0 in the normal state) is a documented refinement (hand-off).

## History

- 2026-12: IR 6 on the 6000XP raised from low to medium by ARM-parity rule A.
- 2026-12, **corrected:** the 12000XP's gate byte and bank word were described as OR-combined; the getter disassembly shows
  a non-zero gate forces IR 6 to 0.
