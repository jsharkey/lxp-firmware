# IR 38-39 — Vbus1 / Vbus2

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | bank offset |
|---|---|---|---|---|
| IR 38 | Vbus1 | 0.1 V | 0-65535 | `BANK+0x0e` |
| IR 39 | Vbus2 | 0.1 V | 0-65535 | `BANK+0x10` |

## Where the data comes from

**The USART2 bank** at the offsets above, relayed over USART2
([`docs/33`](../../33-usart2-telemetry-bank.md)). Half-bus voltage is a separate
register — [`IR120-VBusP`](IR120-VBusP.md).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 38 | Vbus1 | DC bus 1 voltage | V | 0.1 | 1 | yes | very high (HMI `Vbus1:` 0.1 V + 12000XP manual p.51 + Modbus PDF) | yes | very high (name: LCD `Vbus1/Vbus2` first value + 18kPV manual v2.4.2 p.76 Data › Other figure `Vbus1/Vbus2` + Modbus PDF); very high (unit: LCD 0.1 V + 18kPV LCD Menu Map p.15 glossary `Vbus1/Vbus2` in V (bus voltage) + Modbus PDF; was medium) | no | very high (ARM-parity rule A, kind 1: both `0x49` tag parsers store it from tag 1 `+0x1b` (BE16) and both getters apply the same transform (`tools/tag49_map.py`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x20006a84` raw; 6000XP manual fault E017/E019 (p.58-59) mention BUS1/BUS2 voltage, but no reading of it) | HMI trace | no | no | no |
| IR 39 | Vbus2 | DC bus 2 voltage | V | 0.1 | 1 | yes | very high (HMI `Vbus2:` 0.1 V + 12000XP manual p.51 + Modbus PDF) | yes | very high (name: LCD `Vbus1/Vbus2` second value + 18kPV manual v2.4.2 p.76 Data › Other figure `Vbus1/Vbus2` + Modbus PDF); very high (unit: LCD 0.1 V + 18kPV LCD Menu Map p.15 glossary `Vbus1/Vbus2` in V (bus voltage) + Modbus PDF; was medium) | no | very high (ARM-parity rule A, kind 1: both `0x49` tag parsers store it from tag 1 `+0x1d` (BE16) and both getters apply the same transform (`tools/tag49_map.py`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x20006a86` raw; 6000XP manual fault E019 (p.59) mentions BUS2 voltage, but no reading of it) | HMI trace | no | no | no |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 38 Vbus1 | Modbus PDF p.9 | `Vbus1` | bus 1 voltage, 0.1 V |
|  | 12000XP HMI | `Vbus1:` Data › Other | 0.1 V, 1 dp |
|  | 12000XP manual p.51 | `Vbus1` (Other tab) | voltage of BUS1 |
|  | Lux SNA-US 12K manual p.30 | `Other` (Data page) | the page carries the BUS1 voltage |
|  | 18kPV LCD | `Vbus1/Vbus2` Data › Other (p16), first value | 0.1 V, 1 dp |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `Vbus1/Vbus2` (Data › Other figure); `Vbus1/Vbus2` (glossary) | the voltage on the inverter's internal BUS1 |
|  | Monitor Center Overview p.12 | `vBus1(V)` (Chart › Internal Sample 1) | the first sample of the high-voltage bus |
| IR 39 Vbus2 | Modbus PDF p.9 | `Vbus2` | bus 2 voltage, 0.1 V |
|  | 12000XP HMI | `Vbus2:` Data › Other | 0.1 V, 1 dp |
|  | 12000XP manual p.51 | `Vbus2` (Other tab) | voltage of BUS2 |
|  | Lux SNA-US 12K manual p.30 | `Other` (Data page) | the page carries the BUS2 voltage |
|  | 18kPV LCD | `Vbus1/Vbus2` Data › Other (p16), second value | 0.1 V, 1 dp |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.15 | `Vbus1/Vbus2`; `Vbus1/Vbus2` | the voltage on the internal BUS2 |
|  | Monitor Center Overview p.12 | `vBus2(V)` (Chart › Internal Sample 1) | the second sample of the high-voltage bus |

| field | description | vs Monitor Center |
|---|---|---|
| IR 38 Vbus1 | Internal DC bus 1 voltage, 0.1 V per count, 1 dp; a diagnostic reading. On the 12000XP it comes from the safety CPU's bank (the 6000XP parses it the same way). Which physical bus "1" is, no source says. On the 18kPV, in the state the emulator boots in, the same RAM also feeds the LCD's `VbusN` value. | agrees (adds the 0.1 V scale) |
| IR 39 Vbus2 | Internal DC bus 2 voltage, 0.1 V per count, 1 dp; same source as IR 38. The half-bus voltage is IR 120. | agrees (adds the 0.1 V scale) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Vbus1 (IR 38) | name | `Vbus1`, Bus 1 voltage (Modbus PDF p.9) | `Vbus1:` Data › Other, row 5 left | `Vbus1` = BUS1 voltage (12000XP manual p.51, Fig 14.13) | very high |
|  | unit / scale | 0.1 V, 0-65535 | 0.1 V, 1 dp (`380.1V`, fmt 0) | V (no example value) | very high |
| Vbus2 (IR 39) | name | `Vbus2`, Bus 2 voltage (Modbus PDF p.9) | `Vbus2:` Data › Other, row 5 right | `Vbus2` = BUS2 voltage (12000XP manual p.51, Fig 14.13) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`390.2V`) | V | very high |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` cases 38/39 read `0x2000ce6a` / `0x2000ce6c` (u16, `BANK+0x0e`/`+0x10`), raw copies (probe `0x1234 → 0x1234`).
- **HMI end:** Other-tab filler `sub_0800e60a` copies `BANK+0x0e`/`+0x10` raw into rows `Vbus1:`/`Vbus2:` (fmt 0 = 0.1 V).
- **Render check:** seeded `0x2000ce6a=3801`, `0x2000ce6c=3902`, `0x2000ce6e=1203`, `0x2000ce70=1104` (with `--reseed`) → Data › Other shows `Vbus1: 380.1V`, `Vbus2: 390.2V`, `VbusP: 120.3V`, `VbusN: 110.4V`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 38 40`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 38 | u16 `0x200099e8` (selected by flag byte `0x20009b2c`) | `5078` | Data › Other (p16) `Vbus1/Vbus2`, first value, u16 3.1 `V` |
| IR 39 | u16 `0x200099ec` | `5079` | p16 `Vbus1/Vbus2`, second value |

The same RAM as IR 38 also fills `507B`, the second value of `VbusP/VbusN`. So on this build
the LCD's Vbus1 and VbusN show the same source, at least in the flag state the emulator boots in.

**18kPV rating: medium, untraced.** The LCD trace (hops 1-3, same RAM) gives the label and
0.1 V, but the 18kPV manual has no Data › Other description: searched the text for
`Vbus`, "bus voltage", "BUS1"; the only DC-bus mention is the *Vbus over range* fault in
§12.4 (18kPV manual p.69), which names the fault, not this reading. Its figures show only the
home screen (p.30, p.47) and the settings pages (pp.47-52), not Data › Other. The Modbus PDF
agrees (`Vbus1`/`Vbus2`, 0.1 V, Modbus PDF p.9) but can't lift an LCD-only field above medium.

**Older 18kPV manual revisions** ([provenance.md](provenance.md#older-18kpv-manual-revisions)): their Data › Other figure (18kPV manual v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57) labels `Vbus1/Vbus2` in the same place as LCD p16. That is manual agreement on the name, and the Modbus PDF agrees: **name very high** (was medium). No revision gives a value or unit for it (their only bus-voltage text is the *Vbus over range* fault), so the **unit stays medium** (LCD 0.1 V only) and neither register is 18kPV-traced.

- **18kPV LCD Menu Map (2026-12):** the 18kPV manual links this map from its p.52 QR code, and it counts as part of the manual ([provenance.md](provenance.md#the-18kpv-lcd-menu-map)). Its glossary covers IR 38/39 `Vbus1/Vbus2`, the bus voltages in V, p.15. With the LCD and the Modbus PDF, those units are now **very high** (were medium: no manual figure showed a value).

### Terminology / discrepancies

- None of substance: the Modbus PDF, the 12000XP HMI/manual and the 18kPV LCD all use `Vbus1`/`Vbus2`. Which physical bus (e.g. the two DC-link capacitor banks or the two DC/DC stages) "1" and "2" denote is not stated by any source.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 38 / 39 (Vbus1/Vbus2):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`vbus1`/`vbus2`), asserted by `test_safety_cpu_telemetry_reaches_modbus`. The engine group-boundary test in [`test_modbus.c`](../../../tests/test_modbus.c) also starts at 38.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 38 | Vbus1 | u16 `0x20006a84` raw | — | fault E017/E019 (p.58-59) mention BUS1/BUS2 voltage, but no reading of it |
| IR 39 | Vbus2 | u16 `0x20006a86` raw | — | fault E019 (p.59) mentions BUS2 voltage, but no reading of it |
