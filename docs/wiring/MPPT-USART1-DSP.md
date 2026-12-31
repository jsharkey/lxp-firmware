# MPPT controller USART1 ↔ Control DSP

**Authoritative** for this link. Research trail:
[`docs/13`](../13-mppt-controller.md) (primary).

The solar DC-DC power stage runs on its **own** processor (the `mppt` image,
`CBAA`) — a separate chip from the ARM and the DSP. It publishes PV telemetry
over a Modbus-family UART. The master is the **DSP** (inferred), so PV V/I/P
reaches the ARM only indirectly: **MPPT → DSP → (safety CPU) → ARM**.

## Endpoints

| end | port | confidence |
|---|---|---|
| MPPT stage controller | **USART1** `0x40013800` (interrupt-driven) | ✔ (MPPT image) |
| Control DSP | *(its MPPT-facing SCI)* | ~ inferred (peer) |

The MPPT chip is an **STM32G0-class Cortex-M0+** (128 KB flash, HSI16 16 MHz),
proven by register-layout discriminators (modern USART ISR@+0x1C / TDR@+0x28,
GPIO base `0x50000000`, G0 NVIC IRQ9/IRQ27, FLASH KEYR@0x08). Its role
"MPPT/power-stage" is inferred from the `mppt` filename tag + peripheral mix
(TIM1 advanced PWM + DMA-ADC + Modbus serial, zero HMI/strings).

> **This is a distinct chip, not an ARM "com" variant and not the DSP.** Do not
> conflate the MPPT's own USART1 with the ARM's [`ARM-USART1`](ARM-USART1-open.md).

## Physical

- Interrupt-driven **USART1** carries the register link (USART1/2/3 + UART4 are
  init'd, but USART1 is the comms one). Pins/baud on the MPPT side not pinned.

## Framing — `0x42`

Modbus-family, **big-endian** 16-bit registers (helpers `0x08010798`/`…A6`),
standard table-driven Modbus RTU **CRC-16** (canonical `auchCRCHi/auchCRCLo`
tables, routine `0x08010750`):

```
0x42 ('B') SOF · [1]=0x01 class · addr · len · payload · CRC-16 hi · CRC-16 lo
total = len + 6 ; RTU-style idle-gap framing (~30 ticks)
```

Note CRC is appended **hi then lo** (opposite vanilla Modbus RTU). Class-1
payload = 16-byte header + typed records (types 0/1/2) = a telemetry report
(Vpv/Ipv/Ppv/status); the physical register meaning is not decoded.

## Direction & roles

**MPPT → DSP**, DSP = master/poller. The ARM never materialises `0x42`, has no
analog metering, and has only one TTL inter-MCU UART (USART3 = DSP). The DSP
aggregates PV/grid telemetry and forwards it to the ARM over USART3, with the
operating-state path relayed via the safety CPU on USART2 (see
[`ARM-USART2.md`](ARM-USART2-safety.md)).

## Remote update

The MPPT bootloader speaks the **same `0x21/0x22/0x23`** update vocabulary as the
DSP link (G0 FLASH unlock keys `0x45670123` / `0xCDEF89AB`). The ARM acts as a
`0x21/0x22/0x23` gateway: dongle → ARM → DSP → MPPT.

## 6000XP: straight to the App

On the **6000XP** the PV controller's frames start `4D 01` and go to the App's USART1, not to the DSP. The frame builder and the App's parser match field by field (read in the code)
([docs/76](../76-raising-confidence.md)).

The App polls ten times a second at 9600 baud with `42 01 00 2C` … and three blocks in turn.  The answer is as long, 50 bytes: `4D 01 00 2C`, 44 bytes, CRC-16 high byte first.  Numbers
are big-endian.  ✅ emulated, App `12`: each byte was changed in turn and the input registers compared.

| offset | field | follows in |
|---|---|---|
| 5-8 | fault bits, 32 | IR 60/61, OR-ed in |
| 9-12 | warning bits, 32 | IR 62/63, OR-ed in |
| 20 | block number, 0 to 3 | |

| block | offset in the frame | field | follows in |
|---|---|---|---|
| 0 | 21-24 | model code; the controller sends `CBAA` | wrong = warning W008 |
| 0 | 25 | version | HR 9 low byte |
| 0 | 29-30, 31-32 | two temperatures, 0.1 °C | IR 64, IR 67 |
| 1 | 21-22 | its bus voltage, 0.1 V | IR 3 |
| 1 | 23-24, 25-26 | string voltages, 0.1 V | IR 1, IR 2 |
| 1 | 27-28, 29-30 | string currents, 0.01 A | |
| 1 | 31-34, 35-38 | string powers, 0.1 W | only the split between IR 7 and IR 8 |
| 2, 3 | | bus power limit, calibration, target voltages, duty and others | IR 521 to 524, IR 577/578 |

The question, `42 01 00 2C`, from the App ✅ seen with both firmwares running ([docs/96](../96-6000xp-pv-controller-emulator.md)):

| offset | block | field |
|---|---|---|
| 13 | | 5 = PV may run; 4 = it may not |
| 14 | | 1 = check the insulation |
| 15-16 | | the DC bus that is wanted, 0.1 V: 434.7 V on grid, 414.7 V off grid with a 52 V battery.  The controller holds 10 V more |
| 20 | | block number, 0 to 2 |
| 21-22 | 0 | a version number, `0B`, not followed |
| 23-24 | 0 | HR 0 |
| 30 | 0 | functions: 1 = HR 21 bit 5, 2 = HR 21 bit 12, the insulation check |
| 21-30 | 2 | five gains, 1024 = 1; out of range counts as 1024 |

Without questions the controller stops the strings after 5 s.

A fault bit sent from the first answer on shows in IR 60 only 5.5 s after the App's start; later, within 0.5 s.  Without answers the App raises E017 after about 5 s ([docs/95](../95-6000xp-linked-emulator.md)).

## Open

- **The `0x42` MPPT→DSP leg is not positively evidenced in the DSP images on
  hand** — neither decoded C28x image parses the CBAA `0x42` frame (possible
  product/version skew: MPPT image Aug 2025 vs DSP Mar–Apr 2025). The ARM-side
  inference (no direct MPPT↔ARM wire) is strong; the DSP-side confirmation is
  pending. The 18kPV DSP's SCI-C `'T'`/`'D'` link is a *different* link (the
  safety-CPU cross-check), not the CBAA `0x42` link.
