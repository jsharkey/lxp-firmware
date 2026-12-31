# Wiring — the inverter's inter-processor and external links

**This directory is the source of truth for how the processors and peripherals
are wired together.** Each physical link has its own doc here, named
`<ENDPOINT>-<PORT>.md` (e.g. [`ARM-USART3.md`](ARM-USART3-DSP/README.md),
[`DSP-SCI-C.md`](DSP-SCI-C-safety.md)). When a numbered analysis doc (`docs/NN-*.md`)
and a doc here disagree about a wire, **the doc here wins** — the numbered docs
are the research trail, these are the distilled, reconciled result. Fix the
wiring doc first, then the numbered doc.

> Scope: this project reimplements only the **ARM "com" MCU**. Links on the DSP
> and MPPT sides are documented here because they frame what the ARM sees, but
> only the ARM side is ours to build.

**Confidence legend** (used in every table): **✔** proven from firmware (the end
is noted when only one side is proven) · **~** strong inference · **?** open.

## System block diagram

> ⚠️ **Port correction (2026-12, `ceaa-07xx`):** the dongle's register server is on **USART3**, and **UART5** is the battery
> RS-485 port. Evidence: [ARM-UART5 README](ARM-UART5-dongle/README.md). Directory names are unchanged.

> 🗺️ The full system block diagram now lives in the **[top-level README](../../README.md#system-block-diagram)** —
> kept there to stay prominent, and in one place so a second copy can't drift out of date.
> Per-link detail (ports, pins, framing, direction) is in the per-wire docs indexed below.

> ❌ **The next paragraph is superseded** (2026-12, [docs/98](../98-safety-cpus.md)): USART2's peer is the DSP. The safety CPU exists on the 18kPV family and the XR 60, not that we can find on the 12000XP, and it talks to the
> DSP only.
>
> **Earlier reading.** The ARM's classified operating state, core
> input registers and fault word are built from the **safety CPU** over USART2 —
> *not* directly from the DSP. The safety CPU cross-checks the DSP's redundant
> samples over **SCI-C** (read on the 18kPV; the 12000XP's chip has no SCI-C) and relays a consolidated mode + its **own** grid/PV
> measurements + the fault word (agreement bit **E027**) + grid warnings to the
> ARM over **USART2**. (The W008 FW-version-mismatch warning is ARM-computed, not
> relayed.) The DSP's *own* `0x49` telemetry still reaches the ARM directly on
> **USART3** (SCI-B). See [`ARM-USART2.md`](ARM-USART2-safety.md),
> [`DSP-SCI-C.md`](DSP-SCI-C-safety.md) and the bank field map in
> [`docs/33`](../33-usart2-telemetry-bank.md).

## The links at a glance

| Link doc | ARM port (base) | pins | peer | electrical / baud | framing | direction | conf. |
|---|---|---|---|---|---|---|---|
| [ARM-USART3](ARM-USART3-DSP/README.md) | USART3 `0x40004800` | PB10/PB11 | **dongle** (inferred; earlier read as the control DSP) | 19200 8N1 | EG4 Modbus (LE + 10-byte SN) + `0x21/22/23` update | dongle = master, ARM = slave | ✔ ARM side / ~ peer |
| [ARM-USART2](ARM-USART2-safety.md) | USART2 `0x40004400` | PA2/PA3 | **DSP SCI-B** (earlier read as the safety CPU) | 19200 | EG4 type-1 (BE, CRC-16) | both ways | ✔ (both images emulated) / ~ copper |
| [ARM-UART5](ARM-UART5-dongle/README.md) | UART5 `0x40005000` | PC12/PD2 (DE PC2) | **battery BMS** over RS-485 (earlier read as the dongle) | RS-485, 9600 or 115200 by battery brand | per brand, incl. Pylontech `0x7E` ASCII | ARM = master | ✔ ARM side (static) |
| [ARM-CAN1](ARM-CAN1-BMS.md) | CAN1 `0x40006400` | PB8/PB9 (remap) | **battery BMS** (HC32F460) | CAN, 500 kbit/s | classic 11-bit, SMA/Pylontech family | BMS→ARM `0x3xx`; ARM→BMS `0x30x/0x400` | ✔ pins / ~ baud |
| [ARM-SPI1](ARM-SPI1-flash.md) | SPI1 | PA5/PA6/PA7, CS PA4 | **config NOR flash** | SPI master | SPI NOR cmds; 6-slot journaled store | ARM ↔ flash (read+write) | ✔ (ARM) |
| [ARM-LCD](ARM-LCD-panel.md) | GPIO (GPIOB) | PB12/13/14/15 | **graphic LCD** panel | bit-banged 4-wire serial | MIPI-DCS, 240×160 1bpp | ARM→panel | ✔ |
| [ARM-UART4](ARM-UART4-open.md) | UART4 `0x40004c00` | PC10/PC11 (DE PA15) | **arc-fault board**, or a **power meter** (HR 1 bit 0) | RS-485, 9600; meter 2400 or 9600 | Modbus RTU | ARM = master | ✔ ARM side / ~ meter model |
| [ARM-USART1](ARM-USART1-open.md) | USART1 `0x40013800` | PA9/PA10 *(presumed)* | *open* | *off this boot (UE=0)* | — | — | ? |
| [DSP-CAN-A](DSP-CAN-A-parallel.md) | DSP CAN-A `0x48000` | parallel cable | **other inverters' DSPs** | CAN, 500 kbit/s, 29-bit IDs, and 3 wires (master, sync, switch) | 4-word msgs: class/item + 3 data | multi-master (sync); master polls | ✔ (DSP; two units emulated) |
| [DSP-SCI-C](DSP-SCI-C-safety.md) | DSP SCI-C (18kPV, XR 60) | DSP GPIO62/63 | **redundant/safety CPU** | ~9600 | `'T'` in / `'D'` out, 30-byte, CRC-16 BE | both ways, neither waits for the other | ✔ (DSP) |
| [DSP-SCI-A](DSP-SCI-A-open.md) | DSP SCI-A | — | *open* (test tool?) | TTL, ~9600 | text commands, `Q1` + CR | DSP answers | ✔ console (emulated) / ? peer |
| [MPPT-USART1](MPPT-USART1-DSP.md) | MPPT USART1 `0x40013800` | — | **Control DSP** *(inferred)* | UART, Modbus-family | `0x42` SOF, big-endian registers | MPPT→DSP (DSP = master) | ✔ MPPT / ~ peer |

Every serial link above reuses the **EG4/Luxpower Modbus frame family**
(`addr func [SN?] body CRC-16/0xA001`), but they are **separate wires**, not one
shared bus — each UART is a self-contained port. Two framings coexist: the
external dongle gets **little-endian + 10-byte SN**; the internal DSP link gets
**big-endian + block-tagged, SN-less** frames. The ARM's one dual-mode
serializer (`sub_0803373c`, flag `0x2000aa0b` bit 0) switches between them.

## Local GPIO (not inter-processor links)

Panel keys, relays, fans and indicators are driven directly on ARM GPIOs. The
**full 54-pin inventory and the recovery method live in
[`docs/16-arm-io-map.md`](../16-arm-io-map.md)**; the relay drive logic is in
[`docs/18-power-path-relays.md`](../18-power-path-relays.md). Summary:

| IO | pins | notes | conf. |
|---|---|---|---|
| Front-panel keys | PC9 Up, PA8 Down, PA11 Enter, PC8 Esc | IN-PU, debounced `sub_08016af0` | ✔ |
| Relays | PA12+PB3 (generator start), PB2+PC6, PD11 | 4 logic fns; gated by operating mode + grid status; silkscreen identity inferred — see docs/18 | ✔ pins / ~ role |
| Cooling fans | PE9/PE11/PE13/PE14 | TIM1 CH1–4 PWM (remap→PE) | ✔ AF / ~ peer |
| Fan rotation signals | PC0/PC1/PE10/PE15 | fans 1, 2, 4, 5; a standing signal sets warning bit 9 | ✔ |
| Buzzer | PC5 | on/off, HR 110 bit 7 enables it (PC7, named here before, is an unused PWM pin) | ✔ |
| Rapid shutdown | PD8 in, PD10 out | PD8 active low; PD10 high while it is active | ✔ pins / ? PD10's peer |
| **Front-panel LED ring** | PD15 | **TIM4 CH4 PWM + DMA1-Ch7** serial addressable-LED (WS2812-family) data line; colour/pattern from IR_STATE (IR 0) — see [`docs/40`](../40-led-ring.md). *(not a fan / LCD backlight)* | ✔ pin / ~ chip |
| Clock chip | PB6 SCL, PB7 SDA | bit-banged I²C, PCF8563 registers, address `0xA2` ([`docs/36`](../36-rtc-calendar-and-energy-rollover.md)) | ✔ |
| Status LED | PB1, PD14 | indicator / LCD-backlight-or-strobe | ~ |

> The reimplementation's front-panel display is the GPIOB graphic LCD in
> [`ARM-LCD.md`](ARM-LCD-panel.md) (`src/hmi/lcd_tft.c`). An earlier 20×4 HD44780 I²C
> character-LCD stand-in on **PE0/PE1** (a reimplementation convenience, never
> factory wiring) was removed once that panel was decoded — the hardware has no
> character LCD and no display I²C.

## Cross-cutting corrections (read before trusting an old numbered doc)

These are resolved here; some numbered docs still carry the earlier reading in a
table cell even where a correction note follows.

- ⚠️ **Contested (2026-12, [docs/52](../52-parallel-operation.md) §8):** in the emulator the ARM sends its `0x41`
  DSP config frames out of **USART2**, and the xx09 DSP's SCI-B builds the exact `0x49` frame USART2 parses. So the
  USART2 peer is most likely the DSP, and USART3's peer is unknown. The bullet below is the earlier reading.
  ✅ Since then both 12000XP images were booted and joined this way, and settings and telemetry get through ([`ARM-USART2`](ARM-USART2-safety.md)).
- ❌ **Superseded by the bullet above and [docs/98](../98-safety-cpus.md).** Earlier reading: **USART2's peer is the safety CPU, not a DSP SCI and not DSP-relayed.** The
  grid/PV *measurements* in the USART2 bank are the **safety CPU's own**
  (commit `896f4aa`). `docs/22`'s table cell still prints "PV voltage = DSP
  telemetry, verbatim"; that cell is stale — the correction block below it and
  [`ARM-USART2.md`](ARM-USART2-safety.md) are right.
- ❌ **Reversed (2026-12), see the note at the top of this page:** the dongle is on USART3. Earlier reading:
  **The external dongle is UART5, not USART3.** USART3 is the ARM↔DSP link.
  Earlier `docs/25`/`docs/22-modbus-multiplexing` drafts put the dongle on
  USART3; retracted. See [`ARM-UART5.md`](ARM-UART5-dongle/README.md).
- **The ARM↔DSP link is the EG4 *type-1 block* protocol, not standard Modbus.**
  The "standard Modbus / func-3+SN" reading described the *dongle* channel.
  See [`ARM-USART3.md`](ARM-USART3-DSP/README.md).
- **The factory LCD is a bit-banged GPIOB bus, not SPI1.** SPI1 is the config
  flash. See [`ARM-LCD.md`](ARM-LCD-panel.md) and [`docs/28`](../28-factory-hmi.md).
- **DSP SCI-A is not the telemetry port to the ARM.** SCI-A is a text
  console; the ARM-facing DSP telemetry is SCI-B (= USART3). See
  [`DSP-SCI-A.md`](DSP-SCI-A-open.md).
- **CAN1 RX: polled vs interrupt-driven is unreconciled.** `docs/16`/`docs/20`
  body say polled; `docs/19`/`docs/20` correction say interrupt-driven (FMPIE0).
  Tracked in [`ARM-CAN1.md`](ARM-CAN1-BMS.md).

## Still open

- USART1's peer (and whether USART1 is ever brought up), and the make of UART4's meter.
- The literal copper pin-pairing ARM-USART3 ↔ DSP-SCI-B (schematic-level).
- The safety CPU's part number, and whether it can act on the relays by itself ([docs/98](../98-safety-cpus.md#open)).
- Confirm the `0x42` MPPT→DSP leg from a DSP image (absent in the two on hand).
- ~~The direction pins~~ settled 2026-12: PA0 USART3 (static), PA15 UART4 and PC2 UART5 (emulated, [`test_board_facts.py`](../../tests/test_board_facts.py)).
