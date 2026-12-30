# The dongle Modbus registers: start here

EG4 and LuxPower inverters have a port for a plug-in Wi-Fi datalogger, the "dongle". Over it, the inverter answers Modbus requests for
its live readings and settings. This directory explains those registers: what each one means on each model, its unit and range, and how
sure we are.

It covers the **12000XP**, **18kPV**, **6000XP** and **XR 60** inverters, and the **GridBOSS**, which uses many of the same numbers for
different things.

*Here for the wiring, or from a link about the UART5 / USART3 correction? Go to [Which port is it?](#which-port-is-it)*

## Finding a register

| you have | open |
|---|---|
| a subject, such as PV, battery or generator | [`topics/`](topics/README.md): one file per subject, with the full explanation |
| a register number | [`by-register.md`](generated/by-register.md): what each number holds on every model |
| a field name, such as `SOC` | [`by-field.md`](generated/by-field.md): where each model keeps it |
| your inverter's firmware version | [`by-firmware.md`](generated/by-firmware.md): what is different on older and newer firmware; [`HEATMAP.md`](generated/HEATMAP.md): how stable each register is, in colors; [`newer-registers.md`](generated/newer-registers.md): registers that newer firmware added |
| a setting you want to change | [`settings.md`](generated/settings.md): ranges, defaults and options per model |
| a fault or warning code | [`fault-codes.md`](generated/fault-codes.md): what each bit means per model |
| a program to feed | [`registers.json`](generated/registers.json): the same facts as JSON |
| an old link, such as `HR021-FuncEn.md` | [where the old files went](topics/README.md#where-the-old-files-went) |

Good first reads are [battery readings](topics/battery.md), [PV input](topics/pv.md) and
[charge and discharge schedules](topics/schedules.md).

**Reading a topic file:** they share one layout. Read *Fields* and *Behavior* first, then the section for your model. The evidence, tests
and history come after that, and you can skip them unless you want to check our work.

**Just want to monitor or control an inverter?** [lxp-esphome](https://github.com/jsharkey/lxp-esphome) is a ready-made ESP32 project
built on these docs.

## Before you read or write

- **`IR` and `HR` are separate lists.** `IR` is an input register (a live reading, function `0x04`). `HR` is a holding register (a
  setting, function `0x03` to read). `IR 5` and `HR 5` have nothing to do with each other.
- **Check your model.** On the inverters `IR 5` packs two values, the battery's charge in the low byte and its health in the high byte.
  On a GridBOSS it is a grid voltage.
- ⚠️ **Check the firmware version.** Some registers move, change their unit or mean something else on other firmware of the same model.
  Read `HR 9`: its high byte is the version. Then look at [`by-firmware.md`](generated/by-firmware.md).
- **It isn't quite standard Modbus.** Each frame also carries a 10-byte serial number, and values are sent low byte first. See
  [framing and encoding](registers.md#dongle-framing--encoding-from-the-spec).
- **Ratings say how sure we are**, from *very high* to *low*. *Very high* means that the inverter's own screen, its manual and the
  vendor's Modbus document all agree. See [the full scale](provenance.md#confidence-scale).
- ⚠️ **Writes change a live power system.** Some settings limit each other, and some rewrite others, so check
  [`write-order.md`](write-order.md) first. A few registers are [reset and restart commands](topics/commands.md), and the GridBOSS has
  [service registers](topics/gridboss-service.md) that you shouldn't write at all.

## What else is here

| file | holds |
|---|---|
| [`registers.md`](registers.md) | the full index by number, plus protocol, scope and how our own registers are numbered |
| [`write-order.md`](write-order.md) | the order in which settings must be written, and which ones limit each other |
| [`provenance.md`](provenance.md) | the sources, the rating rules and how a register is traced |
| [`fields.md`](fields.md), [`fields-gridboss.md`](fields-gridboss.md) | every field in one wide generated table, with its ratings |
| [`data/`](data/README.md) | the register facts as YAML, which the tables are generated from |
| [`HR10000_10039`](HR10000_10039-Daybreak-feature-control.md), [`IR10000_10039`](IR10000_10039-Daybreak-capability.md) | "Daybreak" registers, which only our own open-source firmware has |
| [`regsweep-scoreboard.md`](regsweep-scoreboard.md) | how our firmware's registers compare with the factory's |

## Correcting something

Edit [`data/`](data/README.md), not the tables, then run `make dongle-docs` and commit what it changes. The text around the tables is
written by hand. [`data/README.md`](data/README.md) says which file to edit for what.

## Which port is it?

**On the 12000XP (`ceaa-07xx`), the dongle's register server is on USART3 at 19200 baud. UART5 is the battery's RS-485 port.** We
believed the opposite until December 2026, which is why this directory is named after UART5. The registers are the same either way.

**Proven, static** (`ceaa-07xx_vE_260214`):
- UART5's ISR `sub_0801c022` stores bytes in the buffer at `0x2000bb80`. Its only reader is `sub_0801bf2e`, called
  only from the task `sub_0802c5be`. That task runs when HR 0 says lithium battery, and hands each byte to one of
  five parsers chosen by battery brand (HR 0 bits 10-14). It never reaches the register server.
- The task's transmitter `sub_0802c27c` polls the battery as master. For several brands (`sub_0803ca08`) the frame starts
  `0x7E` and uses commands `0x42`/`0x44`/`0x92`, the Pylontech RS-485 set. The task sets 115200 baud for brand 2 and 9600 for the rest.
- The register server (`sub_0802d9b2` → `sub_0802d928` → `sub_0801ef68` / `sub_0801f438`) reads only the frame at
  `0x2000a304`, which only USART3's ISR `sub_0801b9e4` fills (through `sub_0801b6be`). It replies through
  `sub_0801b648`, also USART3. USART3 runs at **19200**, the rate EG4's Modbus PDF gives.

**Dynamic:** register reads and writes on USART3 are answered, with or without the display and full task set running.

**Inferred:** that the physical dongle connector is wired to USART3 (no board trace or bus capture).
**Not checked:** other images, and `sub_0802afe2`, the handler named in the older notes below. In the 07 image nothing calls or points to
that address, so it probably comes from an older image.

## Older notes on the link

⚠️ **Written when we thought the dongle was on UART5.** Don't rely on the port, pin, baud or handler claims below, or on the "retracted"
note, which is itself reversed. They are kept as a record, and because our own firmware still serves Modbus on UART5. The dongle's own
firmware analysis still stands.

Research trail:
[`docs/26`](../../26-dongle-firmware.md) (dongle identity/role — primary),
[`docs/04`](../../04-modbus.md) (register/framing contract),
[`docs/08`](../../08-arm-dsp-config-protocol.md) (handler location),
[`docs/25`](../../25-modbus-register-spaces.md) (UART/baud table + register spaces).

The external EG4 Modbus port: a plug-in datalogger polls the inverter over
RS-485. On this bus the **inverter is the slave**.

### Endpoints

| end | port | confidence |
|---|---|---|
| ARM "com" MCU | **UART5** `0x40005000`, pins **PC12 TX / PD2 RX** | ✔ |
| external dongle | ESP32-C3 (RISC-V) RS-485 Wi-Fi/BLE datalogger, HIDO IoT SDK | ✔ (dongle image) |

Both ends are proven: the ARM handler statically, and the dongle's own firmware
(project `esp32_dongle`, build `E_V2_12`) analyzed separately.

### Physical

- **RS-485 half-duplex, 9600 8N1** (UART5 `BRR 0x186a`). The factory's direction
  pin is **PC2** (corrected 2026-12, emulated: [`test_board_facts.py`](../../../tests/test_board_facts.py)). PA15 is UART4's.
- Dongle side proven RS-485 half-duplex with RTS as DE
  (`uart_set_mode(..., UART_MODE_RS485_HALF_DUPLEX)`, `RS485Service_Init`).
- ISR IRQ53 `sub_0801c0b0`.

> **Baud discrepancy (flagged, not resolved).** The EG4 spec and
> [`include/inv/modbus_map.h`](../../../include/inv/modbus_map.h) cite **19200**;
> UART5 reads **9600** post-boot. Dongle baud is field-configurable, so baud is
> **not** a port discriminator. A bus capture would settle the real rate — treat
> 9600 as the observed value for this image.

### Framing

EG4/Luxpower Modbus-RTU variant: `addr · func · SN[10] · body · CRC-16`,
**little-endian** fields, CRC poly `0xA001` / init `0xFFFF`, appended low byte
then high. (The 10-byte serial-number field and LE order are what distinguish
this "dongle" framing from the internal DSP framing — see
[`ARM-USART3.md`](../ARM-USART3-DSP/README.md).) Functions `0x03/0x04/0x06/0x10` served out of
the central settings store `0x20009854` by handler **`sub_0802afe2`** (RX buffer
`0x20008ca4`).

**Register spaces (the "126" trap):** the function code selects an independent
number line — `0x03/0x06/0x10` = **holding** (RW settings), `0x04` = **input**
(RO telemetry). The same number means unrelated things in each (e.g. HR 126-131
= OptimalChg_DisChg time table; IR 126 = a status word, bit 8 = "AC-First window
active"). Always say which space (`HR` vs `IR`). Query rule: ≤ 40 registers and
no crossing a 40-register group boundary, else exception `0x02`.

### Direction & roles

**Dongle = RS-485 bus master (polls); ARM = Modbus slave.** A master cannot sit
on USART3 (where the ARM is itself the master of the DSP link) — this is the
decisive argument that the dongle is on UART5.

The dongle is a **transparent byte conduit**, not a register-aware poller: its
firmware exposes a generic `RS485Service` → `SendBytes(port, buf, len)` plus a
`UartRxTask` that relay **opaque** EG4-Modbus frames between its cloud/BLE side
and this bus, with no on-device register map or function-code dispatch
([`docs/26`](../../26-dongle-firmware.md)). So the dongle can only surface what the
ARM already serves as a register — it cannot reach data the ARM leaves in private
RAM. This is why the per-battery BMS stats carried on CAN1 (`0x311–0x321` /
`0x370–0x381`) never come out here: the ARM buffers them but maps none to a
register ([`docs/34`](../../34-multi-battery-can.md)).

### Key functions / files

- Factory: handler `sub_0802afe2` @ `0x40005000`, buffer `0x20008ca4`.
- Reimplementation: transport-agnostic engine
  [`src/modbus/modbus.c`](../../../src/modbus/modbus.c), port
  [`src/modbus/modbus_port.c`](../../../src/modbus/modbus_port.c) over the UART5
  driver [`src/uart/uart5.c`](../../../src/uart/uart5.c), map
  [`include/inv/modbus_map.h`](../../../include/inv/modbus_map.h).

> **Port binding (reimplementation): on UART5 (T01, resolved).** Our Modbus
> slave runs on **UART5** (`modbus_port.c` → `uart5_init`), with the RS-485 DE on
> **PA15** driven high before the first TX byte and released on TC
> (`uart5_set_de`). ⚠️ The factory uses PC2 for UART5, and low (not high) to send, so ours must change before it can talk on real hardware. USART3 is the DSP link's alone (`src/dsp/dsp_link_port.c`
> brings it up). Was a USART3 placeholder; moved in T01 ([`docs/39`](../../39-parity-roadmap.md)).

#### Harness / oracle note (T01)

Dynamic re-proof on the `ceaa-07xx` image (`tests/arm_sim_modbus.py`): feeding an
EG4-Modbus read on **UART5** draws **no reply** from the factory in the harness —
its UART5 receive path (`sub_0802afe2`) is a scheduler task that never gets the
CPU without the RTOS running (**T02**). The factory **does** answer on **USART3**
(its NVIC-vectored DSP-facing slave ISR), serving the same register model.

So the harness has **two explicit masters, no auto-detection** (one UART each):
`ModbusDongle` drives **UART5** (our firmware's port), and `ModbusDsp` drives
**USART3** (the factory's reachable register-slave in the harness — the DSP
polling the ARM as a Modbus master; a valid register oracle until T02 lets the
factory's real UART5 task run). Each test picks the master for the image's port:
ours → `ModbusDongle`, factory → `ModbusDsp`. Never point `ModbusDsp`/a probe at
the factory's UART5 — its UART5 ISR consumes the request and disturbs the config
flash/persistence.

#### Test coverage

Every common Modbus test (`tests/test_arm_sim.py`: register read/write, AC-First
status, time set/read-back, OptimalChg round-trip, cold-boot persistence) now
runs over this UART5 binding for our firmware and passes for both images. The DE
sequencing around TX is pinned by `test_modbus_de_toggles_around_tx`
(`tests/test_arm_sim_self_only.py`).

### Corrections folded in

- **Retracted:** "dongle Modbus slave is on USART3 / UART5-at-9600 unlikely." The
  USART3 probe reply was the ARM's dual-mode serializer in dongle mode and/or our
  own harness binding; the UART5 silence was a false negative (the handler is a
  gated scheduler task a cold probe can't start). Corrected map: **dongle =
  UART5, USART3 = ARM↔DSP**.
- Even earlier draft claimed dongle + DSP "share USART3" — mistook our
  placeholder for the factory; the factory uses separate UARTs.

### Open

- Real on-wire baud (bus capture).
- `IR 126` labelled `IR_EGEN_ALL_H` in the map but used as a status word in
  ceaa-07xx — do not assume `IR 126 = energy` for this image.

### Factory RX buffer (ceaa-07xx)

Per-frame linear RX buffer **200 B** at `0x2000bb80` (`sub_0801bf6a`, guard
`cmp #0xc8`), ISR `0x0801c0b0`. Our `src/uart/uart5.c` uses a 256 B ring (≥ the
factory's). See [`docs/47`](../../47-factory-ram-static-breakdown.md).
