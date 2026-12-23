# lxp-firmware: register docs and open-source firmware for EG4 / LuxPower inverters

This repo holds two things, both worked out by studying the factory firmware:

1. **A map of the inverters' Modbus registers**: what each one means on each model, its unit and range, and how sure we are.
   This is the part most people come for. [Start here](#the-register-docs).
2. **An experimental open-source firmware** for the inverter's communications and display processor.
   [More below](#the-open-source-firmware). ⚠️ **Don't flash it onto an inverter.**

## Where to go

| I want to… | go to |
|---|---|
| look up what a register means | [the register docs](#the-register-docs) |
| monitor or control my inverter from Home Assistant or a web page | [lxp-esphome](https://github.com/jsharkey/lxp-esphome), a separate project built on these register docs |
| write my own Modbus client | [`registers.json`](docs/wiring/ARM-UART5-dongle/generated/registers.json), then [Before you read or write](#before-you-read-or-write) |
| see how the processors inside the inverter are wired together | [`docs/wiring/`](docs/wiring/README.md) |
| try the firmware in an emulator | [Building and running](#building-and-running) |
| help out | [Contributing](#contributing) |

## The register docs

They live in [`docs/wiring/ARM-UART5-dongle/`](docs/wiring/ARM-UART5-dongle/registers.md) and cover the registers the inverter serves to
its plug-in Wi-Fi datalogger (the "dongle"). The inverters covered are the **12000XP**, **18kPV**, **6000XP** and **XR 60**. The
**GridBOSS** is covered too, but it uses many of the same numbers for different things.

### Finding a register

| you have | open |
|---|---|
| a subject, such as PV, battery or generator | [`topics/`](docs/wiring/ARM-UART5-dongle/topics/README.md): one file per subject, with the full explanation |
| a register number | [`by-register.md`](docs/wiring/ARM-UART5-dongle/generated/by-register.md): what each number holds on every model |
| a field name, such as `SOC` | [`by-field.md`](docs/wiring/ARM-UART5-dongle/generated/by-field.md): where each model keeps it |
| a setting you want to change | [`settings.md`](docs/wiring/ARM-UART5-dongle/generated/settings.md): ranges, defaults and options per model |
| a fault or warning code | [`fault-codes.md`](docs/wiring/ARM-UART5-dongle/generated/fault-codes.md): what each bit means per model |
| a program to feed | [`registers.json`](docs/wiring/ARM-UART5-dongle/generated/registers.json): the same facts as JSON |

Good first reads are [battery readings](docs/wiring/ARM-UART5-dongle/topics/battery.md), [PV input](docs/wiring/ARM-UART5-dongle/topics/pv.md)
and [charge and discharge schedules](docs/wiring/ARM-UART5-dongle/topics/schedules.md).

Every topic file has the same layout. Read **Fields** and **Behavior** first, then the section for your model. The evidence, tests and
history come after that, and you can skip them unless you want to check our work.

### Before you read or write

- **`IR` and `HR` are separate lists.** `IR` is an input register (a live reading, function `0x04`). `HR` is a holding register (a
  setting, function `0x03` to read). `IR 5` and `HR 5` have nothing to do with each other.
- **Check your model.** On the inverters `IR 5` packs two values, the battery's charge in the low byte and its health in the high byte. On
  a GridBOSS it is a grid voltage.
- **It isn't quite standard Modbus.** Each frame also carries a 10-byte serial number, and values are sent low byte first. See
  [framing and encoding](docs/wiring/ARM-UART5-dongle/registers.md#dongle-framing--encoding-from-the-spec).
- **Ratings say how sure we are**, from *very high* to *low*. *Very high* means that the inverter's own screen, its manual and the vendor's
  Modbus document all agree. See [the full scale](docs/wiring/ARM-UART5-dongle/provenance.md#confidence-scale).
- ⚠️ **Writes change a live power system.** Some settings limit each other, and some rewrite others, so check
  [`write-order.md`](docs/wiring/ARM-UART5-dongle/write-order.md) first. A few registers are
  [reset and restart commands](docs/wiring/ARM-UART5-dongle/topics/commands.md), and the GridBOSS has
  [service registers](docs/wiring/ARM-UART5-dongle/topics/gridboss-service.md) that you shouldn't write at all.

### Going deeper, or fixing something

- [`registers.md`](docs/wiring/ARM-UART5-dongle/registers.md) is the full index: protocol, scope and every register by number.
- [`provenance.md`](docs/wiring/ARM-UART5-dongle/provenance.md) explains the sources, the rating rules and how a register is traced.
- **To correct a fact, edit [`data/`](docs/wiring/ARM-UART5-dongle/data/README.md)**, not the tables, which are generated from it. Then run
  `make dongle-docs`.
- **Following an old link** such as `HR021-FuncEn.md`? The one-file-per-register layout is gone;
  [this table](docs/wiring/ARM-UART5-dongle/topics/README.md#where-the-old-files-went) shows where each file went.

## The open-source firmware

> ## ⚠️ EXPERIMENTAL: DO NOT FLASH ONTO HARDWARE ⚠️
>
> This is a research project, **not** a finished firmware. It is not feature-complete, not safety-reviewed and not
> hardware-tested. Running it on real power-conversion hardware could destroy the unit and is dangerous. For now it lives entirely
> in the emulator and host tests. See the [disclaimer of all warranties](#license) below.

An inverter has several processors. We reimplement only one, the ARM **"com" MCU**, which handles communications, the
display, supervision and relays. The processor that runs the real-time power electronics is left untouched, and our firmware talks to it
over the existing link.

It is a clean-room rewrite in C. Most work is on the **EG4 12000XP**. The **18kPV** and **6000XP** run the same
com-MCU codebase, so they are build variants ([`include/inv/variant.h`](include/inv/variant.h)). There is no firmware build for the XR 60 or the
GridBOSS.

### See it run

Both images below are the firmware's **own display code** executing under our
Unicorn harness (`tools/arm_sim.py`) — every pixel is drawn by the firmware, and
the four buttons press the real front-panel key GPIOs. Try it yourself with
`make factory-hmi` / `make hmi-sim`.

| Factory firmware (the real EG4 image) | Our open-source firmware |
|:---:|:---:|
| ![Factory HMI overview screen](docs/images/hmi-factory.png) | ![Our firmware's HMI](docs/images/hmi-ours.png) |
| **Actual EG4 inverter code**, booted in the emulator, painting its live overview screen (PV / battery / grid / EPS). | **Our firmware** booting its own HMI — the recovered menu engine rendering on the same panel. |

### Approach

We treat the factory binary as a **specification oracle**, not source to copy, and
work in two phases:

1. **Be a faithful drop-in replacement first.** Match the factory firmware's
   observable behaviour exactly, proven by an **oracle-first** test harness: one
   Unicorn emulator runs *both* the factory image and ours against the **same**
   black-box tests (GPIO, relays, HMI, Modbus, the ARM↔DSP config push), so "ours
   agrees with the factory" is a passing test, not a hope. Output is
   *functionally* equivalent, not byte-identical (they built with Keil armcc; we
   use GCC) — byte-matching is an explicit non-goal.
2. **Then go beyond the factory.** Once parity holds, add the things an open
   firmware can do better — richer Home-Assistant telemetry, standard-Modbus
   framing, lease-based remote controls, and more. Those ideas are collected in
   [`docs/38-oss-feature-ideas.md`](docs/38-oss-feature-ideas.md). These
   beyond-factory features are codenamed **Daybreak**. Each one is built only with
   `make ENABLE_DAYBREAK=1` and is **opt-in behind a feature flag** (Modbus
   HR 10000–10007, default off). Out of the box the firmware aims to mirror the
   factory. See
   [`docs/51-daybreak-feature-flags.md`](docs/51-daybreak-feature-flags.md).

Anything the factory does that looks wrong or surprising is written down — with a
verdict on whether we replicate or fix it — in the factory-quirks log
[`docs/31-factory-quirks.md`](docs/31-factory-quirks.md).

### Building and running

```bash
make                 # EG4 12000XP (monolithic image, vectors @0x08000000)
make VARIANT=18kpv   # EG4 18kPV   (App over a bootloader, vectors @0x0800C800)
make VARIANT=6000xp  # EG4 6000XP  (App over a bootloader, vectors @0x08005000)
make test            # host-side unit tests (no hardware)
make test-sim        # GPIO / HMI behaviour tests on the Unicorn harness
make hmi-sim         # graphic-HMI simulator for our build (FIRMWARE=App.hex for a vendor image)
make factory-hmi     # the simulator on the factory image specifically (docs/28)
make factory-coverage # how much of the factory binary our parity tests exercise (docs/42)
```

`make hmi-sim` / `make factory-hmi` boot the firmware in the emulator and serve its
graphic LCD plus the four front-panel keys at `http://localhost:8090/`
(`HMI_PORT=…` to change) — this is how the screenshots above were produced. Needs
`pip install unicorn` (+ `numpy`, `pillow` for the HMI app). Building needs
`gcc-arm-none-eabi`; host tests need a host `cc`
and PyYAML (`pip install pyyaml`).

The firmware is **not yet a functional replacement** for the factory's. The
[parity roadmap](docs/39-parity-roadmap.md) tracks what works and what is missing.

## Repository layout

```
docs/wiring/ARM-UART5-dongle/   the register docs (authoritative)
docs/wiring/                    one file per physical link: ports, pins, framing (authoritative)
docs/NN-*.md                    research notes, roughly in the order things were found
docs/39-parity-roadmap.md       the firmware task board
include/inv/                    data model: states, faults, settings, modbus_map, hmi_menu, variant
src/                            firmware source
ldscripts/                      per-variant linker scripts
tests/                          host unit tests + the emulator tests
tools/                          analysis scripts, doc generators, the emulator and on-screen HMI
reference/                      notes on the factory images, and generated analysis output
```

**The numbered docs are a research trail, not a manual.** Some hold early readings that were corrected later. Where one disagrees with
`docs/wiring/`, `docs/wiring/` wins.

**The factory images are not in this repo.** They are proprietary and gitignored, so you need your own copy for the tests
that run one. [`reference/README.md`](reference/README.md) says which image we mean by "the factory image", with its hash.

## Contributing

Read [`AGENTS.md`](AGENTS.md) first: it has the working rules for people and agents alike.

- **Registers:** correct or extend [the data](docs/wiring/ARM-UART5-dongle/data/README.md), with evidence. Its
  [open leads](docs/wiring/ARM-UART5-dongle/data/README.md#leads-for-later) are a good place to start.
- **Firmware:** claim a task on the [parity roadmap](docs/39-parity-roadmap.md).

## Older background

This section is kept from earlier versions of this README. It is useful context, but parts of it have been overtaken.

### The processors

An EG4 all-in-one inverter contains **several processors**, and the vendor ships
separate firmware for each role (`com` / `dsp` / `mppt`):

- an ARM **"com" MCU** (STM32F103-compatible, most likely a GD32F303-style clone) — comms, HMI, supervisor, relays — **this is what we reimplement**;
- a TI C2000 **control DSP** — the real-time power electronics (measures PV/grid, runs the inverter FSM);
- a **redundant / "safety" CPU** that cross-checks the DSP and gates the inverter;
- a dedicated **`mppt` power-stage controller** (a smaller STM32G0-class part).

### System block diagram

Six processors have been identified: four on the inverter main/power boards, the BMS in the battery pack, and the external datalogger
dongle.

> ⚠️ **This diagram shows an earlier reading of the ports.** Three things have changed since (2026-12, 12000XP `ceaa-07xx`):
>
> - The dongle's Modbus server is on **USART3** at 19200 baud, not UART5. **UART5** is the battery's RS-485 port.
>   [Evidence](docs/wiring/ARM-UART5-dongle/README.md).
> - The ARM ↔ DSP link is probably **USART2**, not USART3. [Evidence](docs/52-parallel-operation.md#8-wiring-correction-the-dsp-config-link-is-on-arm-usart2).
> - So whether USART2's peer is a separate safety CPU, as drawn, is contested.
>
> [`docs/wiring/`](docs/wiring/README.md) has the current per-link detail.

```
                             +------------------------------+
                             |  EG4 datalogger / cloud      |
                             |  "dongle"  ESP32-C3 (ext.)   |   master of the
                             +---------------+--------------+   external RS-485 bus
                                             | UART5  PC12/PD2            [✔]
                                             | 9600 RS-485 (DE PA15)
   battery pack(s)                           | EG4 Modbus (LE + 10-byte SN)
  +---------------------+  CAN1  PB8/PB9      | ARM = slave
  | BMS  HC32F460       |<------------------->|
  | (ARM-CAN1)          |  classic 11-bit CAN |
  +--------+------------+  0x3xx up / 0x30x dn |
           | RS-485 pack-to-pack              |
           : (daisy chain)                    v
  meter? ----- UART4 PC10/PC11 ------>+--------------------------------------------+
  (open [?])   2400 RS-485 (DE PA15)  |   ARM "com" MCU  (STM32F103VE-class)       |
  console? --- USART1 PA9/PA10 ------>|   comms . HMI . supervisor . relays        |
  (off this boot [?])                 |   << THIS PROJECT >>  no analog metering   |
                                      +--+-----------------------------------+--+--+
                 USART3 PB10/PB11        |                                   |  |
                 19200 TTL   [✔]         |                       SPI1 PA5/6/7|  | GPIOB PB12-15
                 ARM->DSP config (0x41)  |                       +CS PA4  [✔]|  | bit-banged [✔]
                 +bootloader 21/22/23    |                            |      |  |
                 DSP->ARM telem (0x49)   | (= DSP SCI-B)              v      |  v
                                         v                     +-----------+ | +------------------+
                                  +--------------------------+  | config    | | | graphic LCD      |
                                  |  TI C2000 Control DSP    |  | NOR flash | | | 240x160 mono     |
                                  |  (F2837x) real-time FSM  |  | (ARM-SPI1)| | | MIPI-DCS, 1bpp   |
                                  |  measures PV & grid      |  +-----------+ | | (ARM-LCD)        |
                                  +--+-------------------+---+                | +------------------+
                MPPT USART1 0x42      | DSP = master  [~]|  SCI-C 9600 TTL     |
                big-endian Modbus [✔] v  of both links   |  'T'/'D'   [✔ DSP]  v
                (peer=DSP, [~])    +------------------+   |  cross-check  +------------------------+
                                   | MPPT controller  |   |               | redundant / safety CPU |
                                   | CBAA, STM32G0    |   +-------------->| (part unknown)         |
                                   | (MPPT-USART1)    |      SCI-A 9600   | votes + gates inverter |
                                   | PV V/I/P telem   |      bulk dump    | (DSP-SCI-C)            |
                                   +------------------+      (DSP-SCI-A)  +-----------+------------+
                                                                                     | USART2 PA2/PA3
                                                                                     | 19200 RS-485
                                                                                     | (DE PC2), RX-only [✔]
                                                                                     | safety CPU -> ARM:
                                                                                     | mode + its own grid/PV
                                                                                     | measurements + fault (E027)
                                                                                     v  (ARM-USART2)
                                                                            (to ARM USART2, above)
```

### Early history

- [`docs/progress-archive.md`](docs/progress-archive.md): the milestone log from the project's first phase.
- [`docs/01`](docs/01-firmware-analysis.md) and [`docs/02`](docs/02-recovered-model.md): the first analysis of the 12000XP image, and the
  data model recovered from its strings.

## License

**GNU GPL v3.0** — see [`LICENSE`](LICENSE). Contributions are accepted under the
same license.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED. It is experimental and **not intended to be flashed onto physical
hardware**; the authors accept no liability for any damage, loss, or injury
arising from its use. You assume all risk.
