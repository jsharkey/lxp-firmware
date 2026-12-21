# IR 6 — InternalFault (internal DTC)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range |
|---|---|---|---|
| IR 6 | InternalFault | — | 0-65535 |

## Where the data comes from

**The USART2 safety bank**, `BANK+0xc8` (`0x2000cf24`), **gated** by an ARM-local byte
`0x2000d185` (`0x2000d0e4+0xa1`; the older notes' "`STATUS+0x91`" is the same byte
counted from `0x2000d0f4`) ([`docs/33`](../../33-usart2-telemetry-bank.md)).

**Correction (this pass, getter disassembly):** the two are not OR-combined. The IR 6
case of `sub_0801deec` is `IR6 = (byte d185 == 0) ? BANK+0xc8 : 0` — any non-zero
value in the gate byte forces IR 6 to 0. The gate byte boots 0, so in the normal state
IR 6 reads the bank word verbatim (T27: `BANK+0xc8 = 0x1234` → IR 6 = `0x1234`). Its
only writer is the holding-register write handler `sub_0801f596` (accepts 0-10), and
it is read back as **HR 18** (getter reads `0x2000d185`, u8). When it equals 6 the
classifier also ORs fault bits from `BANK+0xb4` into the FaultCode (see
[`IR060_063`](IR060_063-FaultCode_WarningCode.md)). HR 18's meaning is not in the
published map (HR 17-18 are blank rows, Modbus PDF p.13); treat it as an
undocumented mode/diagnostic selector.

A diagnostic/trouble code distinct from the main fault bitfield (IR 60/61 — see
[`IR060_063-FaultCode_WarningCode`](IR060_063-FaultCode_WarningCode.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 6 | InternalFault | Internal DTC (safety-CPU diagnostic word) | — (raw code) | 1 | 0 | no | medium (firmware trace + Modbus PDF p.8 name only: no HMI row reads the source RAM, 12000XP manual silent; code values undefined) | no | low (Modbus PDF only: served from bytes `0x20009b2a`/`0x20009628`, no LCD VP reads them; 18kPV manual silent) | no | medium (ARM-parity rule A, kind 3: the same DSP frames through both images' state classifier give the same served value in 300/300 runs, non-zero in 259 (`tools/parity6k.py classify`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from byte `0x20006bd5` + u16 `0x20006b22`; 6000XP manual silent) | firmware trace | no | no | no |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 6 InternalFault | Modbus PDF p.8 | `InternalFault` | 0-65535; points to an internal DTC table the document doesn't contain |
|  | others | — | silent (no HMI/LCD field on any model; no EG4 or Lux manual entry; the `E026` `Internal Fault` code is a FaultCode bit, IR 60-61; the Monitor Center Overview's `Internal Sample` chart, p.12, holds bus and battery voltages, not this word) |

| field | description | vs Monitor Center |
|---|---|---|
| IR 6 InternalFault | A raw 16-bit internal diagnostic word, no scaling. On the 12000XP it is a word the safety CPU sends in its telemetry bank, copied unchanged, and it reads 0 whenever the undocumented HR 18 selector is non-zero (HR 18 boots 0). No source defines its codes. The 6000XP serves the same value from the same inputs (parity runs); the 18kPV's source isn't traced past the RAM read. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| InternalFault (IR 6) | name | `InternalFault`, "see Internal DTC definitions" (Modbus PDF p.8) — that table is **not in the document** | no Data-menu row reads `0x2000cf24` | not mentioned (searched: internal, DTC, diagnostic; the Notice › Fault Status page and the `E026 Internal Fault` code are the FaultCode, IR 60/61) | low (Modbus PDF only) |
|  | unit / scale | none, 0-65535 | — | — | medium (firmware trace + Modbus PDF: raw u16 copy, no transform) |
|  | values | undefined (referenced table missing) | — | — | low (no source defines them) |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 6: `ldrb [0x2000d0e4+0xa1]`; if 0 → `ldrh [0x2000ce5c+0xc8]`, else 0. (`tools/reg_ram_trace.py` probe `→ 0x0000` because the probe also writes the gate byte non-zero.)
- **Black-box:** T27 bank sweep (gate 0) — IR 6 mirrors `BANK+0xc8`.
- **HMI end:** none found; not rendered. `tools/ramxref.py 0x2000cf24` lists only the IR getter and the USART2 tag parser `sub_08025ab8` (its writer); `tools/hmi_data_trace.py` has no row with that source, hidden rows included.
- **18kPV:** `tools/trace18k.py ir 6 60` finds the serve bytes but no DWIN VP filled from them, so there is no LCD field to raise the 18kPV rating with.

### Terminology / discrepancies

- The Modbus PDF names a "DTC definitions" table that it does not contain; no code meanings are available from any source (neither the 12000XP manual nor the 18kPV manual defines internal DTCs).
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

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 6 | InternalFault | byte `0x20006bd5` + u16 `0x20006b22` | — | silent |
