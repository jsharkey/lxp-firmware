# IR 521-598 — undocumented extended input block (inventory)

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative.
> See the [index](registers.md). **Not in the Modbus PDF** (its input table ends at
> IR 152, p.12). Found in the provenance pass by extending the getter sweep
> (`tools/reg_ram_trace.py ir 200 5000`): the ceaa-07xx IR getter `sub_0801deec`
> serves a dense block **IR 521-598** (IR 236-520 and 599-4999 read constant 0).
> Mostly engineering/diagnostic raws; names in *italics* are ours. New file.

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

("bank" = USART2 safety-CPU bank `0x2000ce5c`, [`docs/33`](../../33-usart2-telemetry-bank.md);
its §2 "parsed but not mapped" list predates this sweep and is stale for these offsets.)

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (12000XP); FAAB-1Bxx (18kPV, see [18kPV](#18kpv)).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 554 | VbusN | negative BUS voltage | V | 0.1 | 1 | yes | high (HMI `VbusN` 0.1 V rendered + 12000XP manual p.51; Modbus PDF silent) | no | n/a (not served: the 18kPV refuses IR 500-4999 with an exception) | no | high (ARM-parity rule A, kind 1: both `0x49` tag parsers store it from tag 1 `+0x27` (BE16) and both getters apply the same transform (`tools/tag49_map.py`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x20006a8a` raw; 6000XP manual silent) | HMI trace | no | no | no |
| IR 582 | ExitReason1 | engineering exit reason 1 (HMI shows it as hex) | — | 1 | 0 | yes | high (HMI `ExitReason1` rendered + 12000XP manual p.51; Modbus PDF silent) | no | n/a (not served: exception; the exit reasons are at IR 21/22 on the 18kPV) | no | low (Modbus PDF only: served from byte `0x20007025` raw; 6000XP manual silent) | HMI trace | no | no | no |
| IR 568-576 | — | UART4 meter raw values | — | — | — | no | low (firmware trace only; no document, no screen) | no | n/a (not served: exception) | no | low (Modbus PDF only: served from `0x20006fa0`…`0x20006fc0` (9 addresses) (all registers live); 6000XP manual silent) | firmware trace | no | no | no |
| all other IR 521-598 | — | see table above | — | — | — | no | low (firmware trace only; no document, no screen) | no | n/a (not served: exception) | no | low (Modbus PDF only: served from `0x20006a8c`…`0x2000746a` (59 addresses) (57 of 67 registers live); 6000XP manual silent) | firmware trace | no | no | no |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| IR 554 VbusN | Negative-half DC bus voltage, 0.1 V raw (the HMI's `VbusN` row reads the same RAM). Served by the 12000XP and 6000XP only; the 18kPV refuses IR 500-4999. | — (silent) |
| IR 582 ExitReason1 | Engineering exit-reason code, raw u16 with no unit; the HMI prints it as hex. Partner of ExitReason2 (IR 22). 12000XP and 6000XP only. What the codes mean is not traced. | — (silent) |
| IR 568-576 | Raw 32-bit values from the UART4 meter response block (low word only), cleared with the AFCI block when the meter link drops. Which meter quantity each holds is not traced. | — (silent) |
| all other IR 521-598 | Undocumented engineering/diagnostic raws (safety-CPU bank words and 32-bit powers ÷10, BMS bytes, ARM flag bytes); RAM source and transform are traced per register in the table above, meaning is not, except IR 583 (signed Smart Load port power, W) and IR 597 bit 2 (Smart Load port engaged). | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| VbusN (IR 554) | name | — | `VbusN:` Data › Other (row after VbusP), source `0x2000ce70` | `VbusN` negative voltage of the BUS (12000XP manual p.51, Other tab, Fig 14.13) | high (HMI rendered + 12000XP manual) |
|  | unit / scale | — | fmt 0 = 0.1 V, 1 dp, register raw (rendered `110.4V` from 1104) | V | high |
| ExitReason1 (IR 582) | name | — | `ExitReason1:` Data › Other, source `0x2000bb68` | engineering debug value, blank unless there is an issue (12000XP manual p.51) | high (HMI rendered + 12000XP manual) |
|  | unit / scale | — | rendered as 32-bit hex `XXXX XXXX` (seed 4321 → `0000 10E1`), although `hmi_data_trace.py` decodes the row as fmt 9 (integer); register raw u16 | — (a code, no unit) | high (raw code; display it as hex to match the HMI) |
| everything else | name / unit | — | no Data row reads these RAM addresses | — | low (RAM source and transform proven; meaning not) |

### Trace evidence

- **Modbus end:** `tools/reg_ram_trace.py ir 200 5000` — reads and probes as in the
  table (raw = probe `0x1234 → 0x1234`; ÷10 = `→ 0x01d2`; u32 split = low word at the
  first register, high at the second).
- **HMI end:** `tools/hmi_data_trace.py` — `VbusN:` src `0x2000ce70/2`,
  `ExitReason1:` src `0x2000bb68/2`.
- **Render check (this pass, 07 image):** `tools/hmi_trace.py shot --keys PA11,PA8,PA11,PA11,PA8,PA8,PA8,PA8,PA8,PA8 --seed 0x2000ce70=1104 --seed 0x2000bb68=4321 --seed 0x2000bb6a=765 --reseed` → Data › Other shows `VbusN: 110.4V`, `ExitReason1: 0000 10E1`, `ExitReason2: 0000 02FD`. So the HMI prints the exit reasons in hex (4321 = `0x10E1`, 765 = `0x2FD`), which corrects the "fmt 9, plain integer" read of the static table. The register values for the same seeds follow from the getter's raw copy; they were not read back over the dongle in the same run.
- **Reach:** the func-`0x04` reply builder `sub_0801ef68` sends every address outside
  5000-5126 to the getter; whether the dongle path accepts a start address ≥ 521 was
  **not black-box tested**.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: the 18kPV func-04 handler `sub_0801c5a8`, emulated; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

The 18kPV func-04 handler serves only IR 0-499 and 5000-5126. A read that starts in 500-4999 gets an exception reply (emulated through `sub_0801c5a8`), so this whole block is absent. The 18kPV shows VbusN on its LCD (Data › Other `VbusP/VbusN`, VP `507B`), and serves the exit reasons at IR 21/22.

### Terminology / discrepancies

- None of these registers is in the Modbus PDF or the 12000XP manual's register material; treat all
  but IR 554 / IR 582 as internal diagnostics. Several (IR 525-556, 579-588) are
  most likely the safety CPU's own power/energy raws that `docs/33` called "not
  served".

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- No test yet. (`test_regsweep.py` sweeps IR 0-159 and 5000-5126 only; ours does not
  serve this block.)

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 554 | VbusN | u16 `0x20006a8a` raw | — | silent |
| IR 582 | ExitReason1 | byte `0x20007025` raw | — | silent |
| IR 568-576 | — | `0x20006fa0`…`0x20006fc0` (9 addresses) (all registers live) | — | silent |
| all other IR 521-598 | — | `0x20006a8c`…`0x2000746a` (59 addresses) (57 of 67 registers live) | — | silent |
