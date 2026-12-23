# IR 38-39 — Vbus1 / Vbus2

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 38 | Vbus1 | DC bus 1 voltage | Voltage of internal DC bus 1. A diagnostic reading; no source says which physical bus it is. **18kPV:** In the state the emulator boots in, the same RAM feeds the LCD's VbusN. | HMI trace |
| IR 39 | Vbus2 | DC bus 2 voltage | Voltage of internal DC bus 2. A diagnostic reading. The half-bus voltage is IR 120. | HMI trace |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 38 and 39 there are [the smart port 3 powers](GB-IR026_041-powers.md).
- **Same scale everywhere:** 0.1 V per count, 0-65535, 1 dp, on all three models. Diagnostic readings.
- **The half-bus voltage is a separate register**, [IR 120](IR120-VBusP.md).
- **No source says which physical bus "1" and "2" are.**

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 38 | Vbus1 | V | 0.1 | 1 | yes | very high | no |
| IR 39 | Vbus2 | V | 0.1 | 1 | yes | very high | no |

| reg | served from | shown as |
|---|---|---|
| IR 38 | `0x2000ce6a` (`BANK+0x0e`) u16 raw | `Vbus1:` Data › Other row 5 left, 0.1 V, 1 dp |
| IR 39 | `0x2000ce6c` (`BANK+0x10`) u16 raw | `Vbus2:` Data › Other row 5 right, 0.1 V, 1 dp |

Both come from the USART2 safety bank ([`docs/33`](../../33-usart2-telemetry-bank.md)).

### Why these ratings

| field | basis |
|---|---|
| IR 38, IR 39 | **very high:** HMI `Vbus1:` / `Vbus2:` in 0.1 V + 12000XP manual p.51 (Fig 14.13, BUS1/BUS2 voltage in V, no example value) + Modbus PDF p.9 (0.1 V) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 38 40` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 38 | Vbus1 | V | 0.1 | 1 | yes | very high | no |
| IR 39 | Vbus2 | V | 0.1 | 1 | yes | very high | no |

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 38 | u16 `0x200099e8` (selected by flag byte `0x20009b2c`) | `5078` | Data › Other (p16) `Vbus1/Vbus2`, first value, u16 3.1 `V` |
| IR 39 | u16 `0x200099ec` | `5079` | p16 `Vbus1/Vbus2`, second value |

The same RAM as IR 38 also fills `507B`, the second value of `VbusP/VbusN`. So on this build
the LCD's Vbus1 and VbusN show the same source, at least in the flag state the emulator boots in.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 38, IR 39 | **Name, very high:** LCD `Vbus1/Vbus2` (first and second value) + 18kPV manual v2.4.2 p.76, whose Data › Other figure has the same label in the same place (also v2.1 p.81, v1.3.0 p.57; [older revisions](provenance.md#older-18kpv-manual-revisions)) + Modbus PDF p.9. **Unit, very high:** LCD 0.1 V + 18kPV LCD Menu Map p.15 glossary, bus voltages in V ([part of the manual](provenance.md#the-18kpv-lcd-menu-map), linked from its p.52 QR code) + Modbus PDF 0.1 V |

The current 18kPV manual has no Data › Other description (searched: `Vbus`, "bus voltage", "BUS1"). Its figures show only
the home screen (p.30, p.47) and the settings pages (pp.47-52). Its one DC-bus mention is the *Vbus over range* fault
(§12.4, p.69), which names the fault, not this reading. No manual revision's figures give a value or unit.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 38 | Vbus1 | V | 0.1 | 1 | no | very high | no |
| IR 39 | Vbus2 | V | 0.1 | 1 | no | very high | no |

### Where each register lives (6000XP)

| reg | field | served from (6000XP RAM) | 6000XP manual |
| --- | --- | --- | --- |
| IR 38 | Vbus1 | u16 `0x20006a84` raw | fault E017/E019 (p.58-59) mention BUS1/BUS2 voltage, but no reading of it |
| IR 39 | Vbus2 | u16 `0x20006a86` raw | fault E019 (p.59) mentions BUS2 voltage, but no reading of it |

Neither is shown on the emulated segment LCD (`tools/seg6k.py`).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 38, IR 39 | **very high:** the 12000XP's rating carries over by ARM-parity rule A, kind 1: both `0x49` tag parsers store them from tag 1 `+0x1b` and `+0x1d` (BE16), and both getters apply the same transform (`tools/tag49_map.py`, [docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). Of the 6000XP's own sources, only the Modbus PDF names them |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 38 | Vbus1 | V | 0.1 | 1 | no | medium | no |
| IR 39 | Vbus2 | V | 0.1 | 1 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 38 | `0x2000eb9f` u8, `0x2000e9fa` u16 |
| IR 39 | `0x2000e9fe` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 38 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py readings`): the bus sample fault comes on when a PV input is more than 50.0 V above it. The manual describes that fault as the DC bus reading lower than the PV input |
| IR 39 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py readings`): the same fault comes on when it is more than 50.0 V above IR 38, so it is a second bus reading on the same 0.1 V scale |

## Evidence

### Labels by source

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

| field | our description vs the Monitor Center |
|---|---|
| IR 38 Vbus1 | agrees (adds the 0.1 V scale) |
| IR 39 Vbus2 | agrees (adds the 0.1 V scale) |

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` cases 38/39 read `0x2000ce6a` / `0x2000ce6c` (u16, `BANK+0x0e`/`+0x10`), raw copies (probe `0x1234 → 0x1234`).
- **HMI end:** Other-tab filler `sub_0800e60a` copies `BANK+0x0e`/`+0x10` raw into rows `Vbus1:`/`Vbus2:` (fmt 0 = 0.1 V).
- **Render check:** seeded `0x2000ce6a=3801`, `0x2000ce6c=3902`, `0x2000ce6e=1203`, `0x2000ce70=1104` (with `--reseed`) → Data › Other shows `Vbus1: 380.1V`, `Vbus2: 390.2V`, `VbusP: 120.3V`, `VbusN: 110.4V`.

### Names and terminology

- The Modbus PDF, the 12000XP HMI/manual and the 18kPV LCD all use `Vbus1`/`Vbus2`. Which physical bus (e.g. the two DC-link capacitor banks or the two DC/DC stages) "1" and "2" denote is not stated by any source.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 38 / 39 (Vbus1/Vbus2):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`vbus1`/`vbus2`), asserted by `test_safety_cpu_telemetry_reaches_modbus`. The engine group-boundary test in [`test_modbus.c`](../../../tests/test_modbus.c) also starts at 38.

## History

- 2026-12: 18kPV raised from medium to very high: the name once an older manual revision's Data › Other figure was found, the
  unit once the LCD Menu Map counted as part of the manual.
- 2026-12: 6000XP raised from low to very high by ARM-parity rule A.
