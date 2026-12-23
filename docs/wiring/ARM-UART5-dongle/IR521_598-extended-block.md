# IR 521-598 — undocumented extended input block (inventory)

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 521-553, 555-567, 577-581, 583-598 | EngineeringWord | Internal engineering word | An internal word, for diagnosis only. The register file lists where each comes from. Two are understood: IR 583 is the signed Smart Load port power in W, and bit 2 of IR 597 says that the port has engaged. The name is ours. **18kPV:** Not served. | firmware trace |
| IR 554 | VbusN | Negative half-bus voltage | Voltage of the negative half of the DC bus. **18kPV/XR 60:** Not served. | HMI trace |
| IR 568-576 | MeterRaw | Meter raw values | Raw values from the meter on UART4, the low word of each. Which quantity each one holds isn't traced. The name is ours. **18kPV/XR 60:** Not served. | firmware trace |
| IR 582 | ExitReason1 | Exit reason 1 | A raw debug code. No source lists the values. **18kPV/XR 60:** Not served. | HMI trace |

## Behavior

- ⚠️ **GridBOSS:** these numbers are relay states, counters and battery data there ([GB-IR500_599](GB-IR500_599-diagnostics.md)).
- **Only IR 554 (`VbusN`) and IR 582 (`ExitReason1`) are identified fields.** Treat the rest as internal diagnostics, except
  IR 583 (signed Smart Load port power, W) and IR 597 bit 2 (Smart Load port engaged).
- **None of the block is in the Modbus PDF**, whose input table ends at IR 152 (p.12).
- **The 18kPV doesn't serve it.** A read starting in IR 500-4999 gets an exception.
- **ExitReason1 is a code, not a number:** show it as hex, as the HMI does. Its partner ExitReason2 is IR 22.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 521-553, 555-567, 577-581, 583-598 | EngineeringWord | — | — | — | no | low | no |
| IR 554 | VbusN | V | 0.1 | 1 | yes | high | no |
| IR 568-576 | MeterRaw | — | — | — | no | low | no |
| IR 582 | ExitReason1 | — | 1 | 0 | yes | high | no |

### Where the data comes from

| reg | served from | shown as |
|---|---|---|
| IR 554 | `0x2000ce70` raw (USART2 bank `+0x14`) | Data › Other `VbusN:`, the row after `VbusP`, 0.1 V, 1 dp (1104 → `110.4V`) |
| IR 582 | `0x2000bb68` raw u16 | Data › Other `ExitReason1:`, 32-bit hex `XXXX XXXX` (4321 → `0000 10E1`) |
| all others | [per-register map](#per-register-map-12000xp) | nothing: no Data row reads these addresses |

The IR getter `sub_0801deec` serves IR 521-598 as a dense block. IR 236-520 and 599-4999 read a constant 0
(`tools/reg_ram_trace.py ir 200 5000`).

### Why these ratings

| field | basis |
|---|---|
| IR 554 | **high:** HMI `VbusN` rendered in 0.1 V + 12000XP manual p.51 (Other tab, Fig 14.13: negative BUS voltage, V); Modbus PDF silent |
| IR 582 | **high:** HMI `ExitReason1` rendered + 12000XP manual p.51 (an engineering debug value, blank unless there is an issue); Modbus PDF silent |
| IR 568-576, all other IR 521-598 | **low:** firmware trace only. The RAM source and transform are proven, the meaning isn't; no document, no screen |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 521-553, 555-567, 577-581, 583-598 | EngineeringWord | — | — | — | no | n/a (not served) | no |
| IR 554 | VbusN | — | — | — | no | n/a (not served) | no |
| IR 568-576 | MeterRaw | — | — | — | no | n/a (not served) | no |
| IR 582 | ExitReason1 | — | — | — | no | n/a (not served) | no |

The func-04 handler serves only IR 0-499 and 5000-5126. A read that starts in 500-4999 gets an exception reply (emulated
through `sub_0801c5a8`), so this whole block is absent. The 18kPV shows VbusN on its LCD (Data › Other `VbusP/VbusN`, VP `507B`), and serves the exit reasons at IR 21/22.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| all | **n/a (not served):** IR 500-4999 is refused with an exception |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 521-553, 555-567, 577-581, 583-598 | EngineeringWord | — | — | — | no | low | no |
| IR 554 | VbusN | V | 0.1 | 1 | no | high | no |
| IR 568-576 | MeterRaw | — | — | — | no | low | no |
| IR 582 | ExitReason1 | — | 1 | 0 | no | low | no |

### Where each register lives (6000XP)

| reg | served from |
|---|---|
| IR 554 | u16 `0x20006a8a` raw |
| IR 582 | byte `0x20007025` raw |
| IR 568-576 | `0x20006fa0`…`0x20006fc0` (9 addresses, all live) |
| all other IR 521-598 | `0x20006a8c`…`0x2000746a` (59 addresses; 57 of 67 registers live) |

None of these is shown on the emulated segment LCD (`tools/seg6k.py`), and the 6000XP manual is silent on all of them.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 554 | **high:** ARM-parity rule A, kind 1. Both `0x49` tag parsers store it from tag 1 `+0x27` (BE16) and both getters apply the same transform (`tools/tag49_map.py`), so the 12000XP's rating carries over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). The 6000XP manual is silent |
| IR 582, IR 568-576, all other IR 521-598 | **low:** firmware trace only; no document names them on this model |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 521-553, 555-567, 577-581, 583-598 | EngineeringWord | — | — | — | no | — | no |
| IR 554 | VbusN | — | — | — | no | n/a (not served) | no |
| IR 568-576 | MeterRaw | — | — | — | no | n/a (not served) | no |
| IR 582 | ExitReason1 | — | — | — | no | n/a (not served) | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 554 | exception |
| IR 582 | exception |
| IR 568-576 | exception |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 554, IR 582, IR 568-576 | **n/a (not served):** the register is refused with an exception |
| all other IR 521-598 | not assessed: outside the factory register range |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 554 VbusN | 12000XP HMI | `VbusN:` Data › Other (row after `VbusP`) | 0.1 V reading |
|  | 12000XP manual p.51 | `VbusN` (Other tab, Fig 14.13) | the negative BUS voltage |
|  | 18kPV LCD Menu Map p.15 | `VbusP/VbusN` | positive / negative half of BUS1 (an 18kPV LCD row; the 18kPV doesn't serve IR 554) |
|  | Lux SNA-US 12K manual p.30 (12000XP) | Other page text | negative BUS voltage, label not printed |
|  | others | — | silent (not in the Modbus PDF; the Monitor Center Overview's Chart glossary p.12 lists `vBus1`, `vBus2` and `vBusP` but no negative-bus entry) |
| IR 582 ExitReason1 | 12000XP HMI | `ExitReason1:` Data › Other | shown as 32-bit hex |
|  | 12000XP manual p.51 | `ExitReason1` (Other tab) | engineering debug value, blank unless something is wrong |
|  | 18kPV LCD Menu Map p.15 | `ExitReason1/2` | manufacturer debug data; says the monitoring software calls them `Vepss` / `Vepst` (an 18kPV LCD row; the 18kPV serves its exit reasons at IR 21/22) |
|  | others | — | silent (not in the Modbus PDF; nothing in the Monitor Center Overview) |
| IR 568-576 | others | — | silent (no document or screen names them) |
| all other IR 521-598 | others | — | silent (no document or screen names them) |

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: IR 554 VbusN, IR 582 ExitReason1, IR 568-576, all other IR 521-598.

### Per-register map (12000XP)

| reg | RAM (07 image) | transform | what it is (evidence) |
|---|---|---|---|
| IR 521, 522 | `0x2000bb7a`, `bb7c` | raw | next to ExitReason1/2 (`bb68`/`bb6a`) — *debug words* |
| IR 523 | bank`+0xcc` (`0x2000cf28`) | raw | USART2 bank word |
| IR 525-529 | bank`+0x94, +0x98, +0x64, +0x70, +0x18` | u32 ÷10 | USART2 bank 32-bit values (likely 0.1 W powers → W) |
| IR 530, 531 | bank`+0x9c, +0x9e` | raw | USART2 bank words |
| IR 532 | `0x2000db4a` | byte | ARM flag byte |
| IR 533/534 | bank`+0xc0` | u32 high / low word | USART2 bank 32-bit value |
| IR 535 | bank`+0xc6` | raw | USART2 bank word |
| IR 536-539, 542 | bank`+0x68, +0x6c, +0x74, +0x78, +0x7c` | u32 ÷10 | USART2 bank 32-bit values |
| IR 540, 541 | bank`+0x40, +0x42` | raw | USART2 bank words |
| IR 543 | bank`+0x2a` | raw | USART2 bank word |
| IR 544-549 | bank`+0x3c, +0x3e, +0x34, +0x36, +0x38, +0x3a` | raw | three L1N/L2N pairs of the split-phase (tag `0x0b`) record — see [`IR153_235`](IR153_235-beyond-spec.md) |
| IR 550, 551 | bank`+0x50, +0x52` | raw | USART2 bank words (after Vpv1/2 at `+0x4c/+0x4e`; PV3-like slots?) |
| IR 552 | bank`+0x16` | raw | USART2 bank word |
| IR 553 | bank`+0x26` | raw | USART2 bank word |
| **IR 554** | bank`+0x14` (`0x2000ce70`) | raw | **VbusN** — Data › Other `VbusN:` reads the same RAM (fmt 0 = 0.1 V) |
| IR 555, 556 | bank`+0x80, +0x84` | u32 ÷10 | USART2 bank 32-bit values |
| IR 557 | `0x2000c53d` | byte | BMS byte next to the SOH the HMI shows (`0x2000c53c`) |
| IR 558-562 | `0x2000d716..d71e` | raw | BMS/CAN struct words between IR 89 (`d714`) and IR 96 (`d722`) |
| IR 563 | `0x2000db22` | byte | ARM flag byte |
| IR 564-567 | `0x2000d868..d86f` | byte pairs, high byte = odd address | 8 bytes packed like the SN registers (ASCII?) — meaning not established |
| IR 568-576 | `0x2000d5cc..d5ec` | u32 (low word) | the **UART4 meter** response block (9 × 32-bit values; cleared by the UART4 supervisor together with the AFCI block — see [`IR140_152`](IR140_152-AFCI.md)) |
| IR 577 | — | constant **27** | constant (version/ID?) |
| IR 579, 580 | bank`+0x58, +0x56` | raw | USART2 bank words |
| IR 581 | bank`+0xb0` | raw | USART2 bank word |
| **IR 582** | `0x2000bb68` | raw | **ExitReason1** — Data › Other `ExitReason1:` reads the same RAM (ExitReason2 = IR 22) |
| IR 583-585 | bank`+0x88, +0x8c, +0x90` | u32 ÷10 | USART2 bank 32-bit values. **IR 583** = the signed Smart Load port power ÷10 → W (s16; inbound negative). Read back: bank −55550 → `0xEA4D` = −5555 ([IR153_235](IR153_235-beyond-spec.md#smart-load-port-controllers-vs-the-manual-dynamic-test)) |
| IR 586-588 | bank`+0xa4, +0xa6, +0xa8` | raw | USART2 bank words |
| IR 589 | `0x2000d18e` | byte | set at init from `sub_08012848` |
| IR 590-593 | `0x2000d6f0, d6f4, d6fc, d700` | u32, transformed (probe `→ 0x001a`) | counters maintained by `sub_08017d24`; transform not decoded |
| IR 594-596 | bank`+0xe2, +0xe0, +0xe1` | byte | bytes beside the parallel role/phase/num/addr bytes (`+0xdc..+0xdf`) |
| IR 597 | `0x2000d810` | byte | ARM-local warning/status byte (`0x2000d808+8`). **Bit 2** = Smart Load port engaged (Smart Load or AC Couple; `sub_0801ae14`), forwarded as byte `+0x13` of the DSP config push. Read back `0x07` while engaged, `0x03` when not |
| IR 598 | `0x2000d9ca` | raw | also the second RAM read of IR 14 |

- **"bank"** is the USART2 safety-CPU bank `0x2000ce5c` ([`docs/33`](../../33-usart2-telemetry-bank.md)). That doc's §2 "parsed
  but not mapped" list is stale for these offsets. Several of these (IR 525-556, 579-588) are most likely the safety CPU's own
  power and energy raws that it called "not served".
- **Transforms:** raw = probe `0x1234 → 0x1234`; ÷10 = `→ 0x01d2`; a split u32 has its low word at the first register and its
  high word at the second, except where the table says otherwise.

### Trace evidence (12000XP)

- **Modbus end:** `tools/reg_ram_trace.py ir 200 5000`, reads and probes as in the map.
- **HMI end:** `tools/hmi_data_trace.py` — `VbusN:` src `0x2000ce70/2`,
  `ExitReason1:` src `0x2000bb68/2`.
- **Render check:** `tools/hmi_trace.py shot --keys PA11,PA8,PA11,PA11,PA8,PA8,PA8,PA8,PA8,PA8 --seed 0x2000ce70=1104 --seed 0x2000bb68=4321 --seed 0x2000bb6a=765 --reseed` → Data › Other shows `VbusN: 110.4V`, `ExitReason1: 0000 10E1`, `ExitReason2: 0000 02FD`. So the HMI prints the exit reasons in hex (4321 = `0x10E1`, 765 = `0x2FD`), although `hmi_data_trace.py` decodes the row as fmt 9 (integer). The register values for the same seeds follow from the getter's raw copy; they were not read back over the dongle in the same run.
- **Reach:** the func-`0x04` reply builder `sub_0801ef68` sends every address outside
  5000-5126 to the getter; whether the dongle path accepts a start address ≥ 521 was
  **not black-box tested**.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- No test yet. (`test_regsweep.py` sweeps IR 0-159 and 5000-5126 only; ours does not
  serve this block.)

## History

- 2026-12: IR 554 on the 6000XP raised from low to high by ARM-parity rule A.
- `ExitReason1` was first read as a plain integer (fmt 9) from the static HMI table. The render showed hex.
