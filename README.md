# inverter-com-fw — open-source firmware for EG4 / Luxpower inverters

**Open-source firmware for EG4 / Luxpower all-in-one solar inverters**, focused on
the ARM **"com" MCU** — the communications / HMI / supervisor processor. It is a
clean-room, C-language reimplementation built from reverse-engineering the factory
images, with the original binary used as a behavioural **oracle** (never copied).

Effort is concentrated on the **EG4 12000XP** today, with the near-term goal of
extending to the related inverters that run the *same* com-MCU codebase — the
**EG4 18kPV** and **EG4 6000XP** (they differ only in a short, enumerable set of
ways, captured as a build-time **variant descriptor**, `include/inv/variant.h`).

> ## ⚠️ EXPERIMENTAL — DO NOT FLASH ONTO HARDWARE ⚠️
>
> This project is **early-stage and experimental**. It is a research /
> reverse-engineering effort, **not** a finished firmware. **Do not flash it onto
> a physical inverter** — it is not feature-complete, not safety-reviewed, and not
> hardware-tested. Running it on real power-conversion hardware could destroy the
> unit and is dangerous. For now it lives entirely in the emulator and host tests.
> See the [disclaimer of all warranties](#license) below. 🧪🔬

## See it run: the real HMI, in the emulator

Both images below are the firmware's **own display code** executing under our
Unicorn harness (`tools/arm_sim.py`) — every pixel is drawn by the firmware, and
the four buttons press the real front-panel key GPIOs. Try it yourself with
`make factory-hmi` / `make hmi-sim`.

| Factory firmware (the real EG4 image) | Our open-source firmware |
|:---:|:---:|
| ![Factory HMI overview screen](docs/images/hmi-factory.png) | ![Our firmware's HMI](docs/images/hmi-ours.png) |
| **Actual EG4 inverter code**, booted in the emulator, painting its live overview screen (PV / battery / grid / EPS). | **Our firmware** booting its own HMI — the recovered menu engine rendering on the same panel. |

## What this is (and isn't)

An EG4 all-in-one inverter contains **several processors**, and the vendor ships
separate firmware for each role (`com` / `dsp` / `mppt`):

- an ARM **"com" MCU** (STM32F1-compatible, probably GD32F30x) — comms, HMI, supervisor, relays — **this is what we reimplement**;
- a TI C2000 **control DSP** — the real-time power electronics (measures PV/grid, runs the inverter FSM);
- on the 18kPV family and the XR 60, a **redundant / "safety" CPU** that measures the grid and the temperatures a second time ([docs/98](docs/98-safety-cpus.md));
- a dedicated **`mppt` power-stage controller** (a smaller STM32G0-class part).

**We reimplement only the ARM "com" MCU.** The DSP that runs the real-time power
electronics is intentionally left untouched — our firmware talks *to* it over the
existing link, reproducing that protocol exactly.

## System block diagram

Six processors have been identified: four on the inverter main/power boards, the
BMS in the battery pack, and the external datalogger dongle. (Per-link detail —
ports, pins, framing — lives in [`docs/wiring/`](docs/wiring/README.md).)

> ⚠️ **Port correction (2026-12, `ceaa-07xx`):** the dongle's Modbus server is on **USART3** at 19200 baud. The **UART5** link
> drawn below is the battery RS-485 port. [Evidence](docs/wiring/ARM-UART5-dongle/README.md).
>
> ⚠️ **Safety CPU correction (2026-12):** it talks to the DSP only, and we find none on the 12000XP. **USART2** goes to the DSP. [Evidence](docs/98-safety-cpus.md).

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
                                  |  real-time FSM (docs/88) |  | (ARM-SPI1)| | | MIPI-DCS, 1bpp   |
                                  |  measures PV & grid      |  +-----------+ | | (ARM-LCD)        |
                                  +--+-------------------+---+                | +------------------+
                MPPT USART1 0x42      | DSP = master  [~]|  SCI-C 9600 TTL     |
                big-endian Modbus [✔] v  of both links   |  'T'/'D'   [✔ DSP]  v
                (peer=DSP, [~])    +------------------+   |  cross-check  +------------------------+
                                   | MPPT controller  |   |               | redundant / safety CPU |
                                   | CBAA, STM32G0    |   +-------------->| (part unknown)         |
                                   | (MPPT-USART1)    |      SCI-A 9600   | votes + gates inverter |
                                   | PV V/I/P telem   |      console      | (DSP-SCI-C)            |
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

## Goals & approach

We treat the factory binary as a **specification oracle**, not source to copy, and
work in two phases:

1. **Be a faithful drop-in replacement first.** Match the factory firmware's
   observable behaviour exactly, proven by an **oracle-first** test harness: one
   Unicorn emulator runs *both* the factory image and ours against the **same**
   black-box tests (GPIO, relays, HMI, Modbus, the ARM↔DSP config push), so "ours
   agrees with the factory" is a passing test, not a hope. Output is
   *functionally* equivalent, not byte-identical (they built with IAR; we
   use GCC) — byte-matching is an explicit non-goal.
2. **Then go beyond the factory.** Once parity holds, add the things an open
   firmware can do better — richer Home-Assistant telemetry, standard-Modbus
   framing, lease-based remote controls, and more. Those ideas are collected in
   [`docs/38-oss-feature-ideas.md`](docs/38-oss-feature-ideas.md). These
   beyond-factory features are codenamed **Daybreak**. Each one is built only with
   `make ENABLE_DAYBREAK=1` and is **opt-in behind a feature flag** (Modbus
   HR 10000–10007, default off). Out of the box the firmware is the factory mirror
   and passes every parity test unchanged. See
   [`docs/51-daybreak-feature-flags.md`](docs/51-daybreak-feature-flags.md).
   What [lxp-esphome](https://github.com/jsharkey/lxp-esphome) could do with the factory firmware unchanged is in
   [`docs/81-esphome-only-feature-ideas.md`](docs/81-esphome-only-feature-ideas.md).
   What changed in each factory version, also where the vendor's notes don't say so, and what happens when versions are skipped or mixed, is in
   [`docs/changelog/`](docs/changelog/README.md). How the versions descend from each other, and how that log was made, is in
   [`docs/82-firmware-lineage-and-changelog-plan.md`](docs/82-firmware-lineage-and-changelog-plan.md).
   The worst bugs that came in with updates, and what the log says about the vendor's releases and testing, are in
   [`docs/84-firmware-release-quality.md`](docs/84-firmware-release-quality.md).
   How the 12000XP's DSP firmware is developed (size of changes, rewrites, tests) is in
   [`docs/90-dsp-development-practices.md`](docs/90-dsp-development-practices.md).
   What changed in the 18kPV's fan logic at App 26, and why that didn't change IR 67, is in
   [`docs/83-18kpv-fan-logic.md`](docs/83-18kpv-fan-logic.md).
   When the 12000XP leaves the grid and takes it back, with both of its CPUs run on a simulated grid, is in
   [`docs/85-12000xp-grid-switchover.md`](docs/85-12000xp-grid-switchover.md).
   Two such units also run in parallel on a simulated cable, from choosing a master to leaving the grid together:
   [`docs/52` §10](docs/52-parallel-operation.md).
   One unit with one or two EG4 batteries' own firmware, and rapid shutdown down to the batteries, are in
   [`docs/86-live-battery-firmware.md`](docs/86-live-battery-firmware.md).  Choosing what a test runs on (one inverter or two, batteries or lead-acid)
   and which firmware, tests of factory bugs on the versions around them, and the plan for models are in [`docs/87-test-benches.md`](docs/87-test-benches.md).
   Which TI chip each model's DSP is, and which register names that changes, is in
   [`docs/88-dsp-chips.md`](docs/88-dsp-chips.md).
   The 18kPV's ARM and DSP running together, and what that showed, is in [`docs/89-18kpv-linked-emulator.md`](docs/89-18kpv-linked-emulator.md), and
   how its power stage is modelled in [`docs/91-18kpv-power-stage-model.md`](docs/91-18kpv-power-stage-model.md).
   What raises each of its faults and warnings, and what the unit then does: [`docs/101-18kpv-fault-map.md`](docs/101-18kpv-fault-map.md).
   The same for the 6000XP, on every release from `0A` to `15`, is in [`docs/95-6000xp-linked-emulator.md`](docs/95-6000xp-linked-emulator.md), and
   with its solar controller's own firmware as the third processor in [`docs/96-6000xp-pv-controller-emulator.md`](docs/96-6000xp-pv-controller-emulator.md).
   Load, charging and solar power on it: [`docs/100-6000xp-power-stage.md`](docs/100-6000xp-power-stage.md).
   The XR 60's, on App `06` to `08` and DSP `08` to `0B`, is in [`docs/97-xr60-linked-emulator.md`](docs/97-xr60-linked-emulator.md).
   Which models have a safety CPU, what it sends and which faults it raises is in [`docs/98-safety-cpus.md`](docs/98-safety-cpus.md).
   The GridBOSS, alone and with an 18kPV and two batteries behind it, is in [`docs/99-gridboss-linked-emulator.md`](docs/99-gridboss-linked-emulator.md).
   What the 18kPV's one-way move to `1E` gives and costs, and how it was offered, is in [`docs/92-18kpv-1e-crossing-offered.md`](docs/92-18kpv-1e-crossing-offered.md).
   How the 18kPV finds the PV peak, how to see that it holds PV back, and how to estimate the spare PV power is in
   [`docs/94-18kpv-mppt-and-pv-headroom.md`](docs/94-18kpv-mppt-and-pv-headroom.md).

Anything the factory does that looks wrong or surprising is written down — with a
verdict on whether we replicate or fix it — in the factory-quirks log
[`docs/31-factory-quirks.md`](docs/31-factory-quirks.md).

**Active work is tracked as specific, claimable tasks on the parity roadmap
[`docs/39-parity-roadmap.md`](docs/39-parity-roadmap.md)** — start there. The
historical bootstrapping milestone log is archived in
[`docs/progress-archive.md`](docs/progress-archive.md).

This is a substantial, multi-contributor effort — expect it measured in months,
not days. The binary is readable, but the *meaning* of its numbers (enum values,
scaling, storage layout, and especially the DSP protocol) must be recovered piece
by piece. The repo is structured so that work parallelizes and accumulates.

## Building & running

```bash
make                 # EG4 12000XP (monolithic image, vectors @0x08000000)
make VARIANT=18kpv   # EG4 18kPV   (App over a bootloader, vectors @0x0800C800)
make VARIANT=6000xp  # EG4 6000XP  (App over a bootloader, vectors @0x08005000)
make test            # host-side unit tests (no hardware)
make test-regressions # factory bugs, on whole factory images in Unicorn (docs/87); the older test-sim is switched off
make hmi-sim         # graphic-HMI simulator for our build (FIRMWARE=App.hex for a vendor image)
make factory-hmi     # the simulator on the factory image specifically (docs/28)
```

`make hmi-sim` / `make factory-hmi` boot the firmware in the emulator and serve its
graphic LCD plus the four front-panel keys at `http://localhost:8090/`
(`HMI_PORT=…` to change) — this is how the screenshots above were produced. Needs
`pip install unicorn` (+ `numpy`, `pillow` for the HMI app). Building needs
`gcc-arm-none-eabi`; host tests need a host `cc`.

Today the firmware boots, runs its model's clock init and a 1 ms SysTick, drives
the graphic HMI, and services a Modbus-RTU slave against a shared register model —
the foundation the remaining subsystems grow into, **not yet a functional
replacement**. Flashing helpers (ST-Link / OpenOCD) are commented in the
`Makefile`, but see the experimental warning above: **don't**.

## Repository layout

```
docs/        analysis + recovered specification (start here)
docs/wiring/ per-link wiring source-of-truth (ports, pins, peers, framing)
docs/39-…    the parity task board (claim work here)
include/inv/ recovered data model (states, faults, settings, modbus_map, hmi_menu, variant)
src/         firmware: startup, main, modbus/, uart/, can/, hmi/, dsp/, relay, …
ldscripts/   per-variant linker scripts
tests/       host unit tests (make test) + the Unicorn sim contracts
tools/       RE scripts (read-only) + the Unicorn emulator & on-screen HMI app
reference/   original .bin (gitignored) + generated RE outputs; see reference/README.md
Makefile     build -> flashable .bin ; make test
```

## The original binaries are not committed

The proprietary factory images are **not** part of this repository — contributors
place their own copy under `reference/` (gitignored). The committed, canonical
reference image and the 05↔07 address convention are documented in
[`reference/README.md`](reference/README.md); image hashes for integrity are
recorded there.

## Contributing

Claim a task on the [parity roadmap](docs/39-parity-roadmap.md), or pick an
"unknown" row in [`docs/02-recovered-model.md`](docs/02-recovered-model.md). The
most valuable contributions right now are (a) the exact MCU part number, (b)
further decode of the ARM↔DSP protocol, and (c) a config dump + Modbus map from a
real unit.

## License

**GNU GPL v3.0** — see [`LICENSE`](LICENSE). Contributions are accepted under the
same license.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED. It is experimental and **not intended to be flashed onto physical
hardware**; the authors accept no liability for any damage, loss, or injury
arising from its use. You assume all risk.
