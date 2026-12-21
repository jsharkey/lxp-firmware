# IR 120 — VBusP (half-bus voltage)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | bank offset |
|---|---|---|---|
| IR 120 | VBusP | 0.1 V | `BANK+0x12` |

## Where the data comes from

**The USART2 bank** (`BANK+0x12`), relayed over USART2
([`docs/33`](../../33-usart2-telemetry-bank.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (12000XP); FAAB-1Bxx (18kPV, see [18kPV](#18kpv)).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 120 | VBusP | Positive half-bus voltage | V | 0.1 | 1 | yes | very high (HMI `VbusP` 0.1 V + 12000XP manual p.51 + Modbus PDF p.11) | yes | very high (name: LCD `VbusP/VbusN` first value + 18kPV manual v2.4.2 p.76 Data › Other figure `VbusP/VbusN` + Modbus PDF); very high (unit: LCD 0.1 V + 18kPV LCD Menu Map p.15 glossary `VbusP/VbusN` in V (bus voltage) + Modbus PDF; was medium) | no | very high (ARM-parity rule A, kind 1: both `0x49` tag parsers store it from tag 1 `+0x25` (BE16) and both getters apply the same transform (`tools/tag49_map.py`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x20006a88` raw; 6000XP manual silent) | HMI trace | no | no | no |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 120 VBusP | Modbus PDF p.11 | `VBusP` | half of the DC bus voltage, 0.1 V |
|  | 12000XP HMI | `VbusP:` Data › Other, row 6 left | 0.1 V, 1 dp |
|  | 12000XP manual p.51 (Fig 14.13) | `VbusP` | the positive bus voltage |
|  | 18kPV LCD | `VbusP/VbusN` Data › Other (p16), first value | 0.1 V, 1 dp |
|  | 18kPV manual v2.4.2 p.76 (Data › Other figure); LCD Menu Map p.15 | `VbusP/VbusN` | positive half of the BUS1 voltage (VbusN the negative half), in V |
|  | Lux SNA-US 12K manual PDF page 34 (12000XP) | Other page | lists a positive bus voltage among the page's readings |
|  | Monitor Center Overview p.12 (Data › Chart, Internal Sample 1) | `vBusP(V)` | the total high-voltage (bus) sample |

| field | description | vs Monitor Center |
|---|---|---|
| IR 120 VBusP | Positive half of the inverter's split DC bus, in 0.1 V, relayed from the USART2 bank and served raw. The negative half (`VbusN`) is not in IR 0-199 (12000XP serves it as IR 554). | corrects: it calls this the *total* bus sample; the Modbus PDF, 12000XP manual and LCD Menu Map all say the positive half (a live magnitude isn't traced) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| VBusP (IR 120) | name | `VBusP`, half BUS voltage (Modbus PDF p.11) | `VbusP:` Data › Other, row 6 left | `VbusP` = positive BUS voltage (12000XP manual p.51, Fig 14.13) | very high (wording differs) |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`120.3V`, fmt 0) | V | very high |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 120 reads `0x2000ce6e` (u16, `BANK+0x12`), raw copy (probe `0x1234 → 0x1234`).
- **HMI end:** Other-tab filler `sub_0800e60a` copies `BANK+0x12` raw into `VbusP:` (fmt 0).
- **Render check:** seeded `0x2000ce6a=3801`, `0x2000ce6c=3902`, `0x2000ce6e=1203`, `0x2000ce70=1104` (with `--reseed`) → Data › Other shows `Vbus1: 380.1V`, `Vbus2: 390.2V`, `VbusP: 120.3V`, `VbusN: 110.4V`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 120 121`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 120 | u16 `0x200099ea` | `507A` (= reg, same-RAM proven) | Data › Other (p16) `VbusP/VbusN`, first value, u16 3.1 `V` |

- **Rating (medium):** the LCD trace is complete (same value at both ends, 0.1 V, 1 dp,
  next to `VbusP/VbusN`), and the Modbus PDF agrees. The **18kPV manual is silent**: it has no
  Data pages (its §9.2 LCD chapter, 18kPV manual pp.46-52, shows only the home screen and the
  settings pages, and the home-screen figure on p.30 has no bus voltage). Its only bus
  mention is the fault "Vbus over range" = DC bus voltage too high (18kPV manual p.69), which
  names no reading. One rating signal → medium, untraced.

**Older 18kPV manual revisions** ([provenance.md](provenance.md#older-18kpv-manual-revisions)): their Data › Other figure (18kPV manual v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57) labels `VbusP/VbusN` in the same place as LCD p16. With the Modbus PDF, the **name is very high** (was medium). The **unit stays medium** (LCD 0.1 V only; no value in the figure, no text). Not 18kPV-traced.

- **18kPV LCD Menu Map (2026-12):** the 18kPV manual links this map from its p.52 QR code, and it counts as part of the manual ([provenance.md](provenance.md#the-18kpv-lcd-menu-map)). Its glossary covers IR 120 `VbusP/VbusN`, the bus voltages in V, p.15. With the LCD and the Modbus PDF, those units are now **very high** (were medium: no manual figure showed a value).

### Terminology / discrepancies

- Modbus PDF "half BUS voltage" vs 12000XP manual "positive BUS voltage" vs HMI/LCD `VbusP` — same field (the positive half of a split DC bus).
- **`VbusN` has no Modbus register in IR 0-199:** the 12000XP HMI's `VbusN:` row reads `BANK+0x14` (`0x2000ce70`, 0.1 V; 12000XP manual "negative BUS voltage", p.51), but no IR 0-199 getter case reads that address on this image (`tools/reg_ram_trace.py` sweep) (IR 121, the next slot, is GenVolt). The 12000XP serves it beyond the Modbus PDF's range as **IR 554** ([`IR521_598`](IR521_598-extended-block.md)); the 18kPV does not serve it at all.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 120 (VBusP):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`vbus_p`, half-BUS voltage), asserted by `test_safety_cpu_telemetry_reaches_modbus`.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 120 | VBusP | u16 `0x20006a88` raw | — | silent |
