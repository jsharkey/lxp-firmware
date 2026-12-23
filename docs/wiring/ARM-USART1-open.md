# ARM USART1 ↔ (peer open — not brought up this boot)

> **6000XP (ccaa-xx12xx): this port carries a telemetry frame** (static read). `sub_080272f8`
> parses the RX buffer `0x20004e58` into `0x20006e0c`. That frame supplies IR 64/67 (`+0x1c`/`+0x1e`,
> two temperatures) and fault/warning words at `+0x30`/`+0x34`, which are OR-ed into IR 60-63. The peer
> is unidentified (the E017 `ComLossMppt` hint suggests the MPPT controller). See
> [IR 64-67, 6000XP](ARM-UART5-dongle/topics/temperatures-fans.md#6000xp).
>
> **18kPV: this port is the LCD link.** On the 18kPV (`FAAB-1Bxx`) USART1 is
> channel 0 of the ARM's serial driver and carries **DWIN DGUS `5A A5 … 82 VP`
> frames to the front-panel smart LCD** ([`docs/49`](../49-18kpv-dwin-hmi.md) §1;
> ISR `0x08029c18`). Baud and pins are not yet traced. Everything below is the
> **12000XP** (ceaa-07xx), where the port stays unused.

**Status (12000XP): open link.** Research trail:
[`docs/25`](../25-modbus-register-spaces.md),
[`docs/16`](../16-arm-io-map.md).

## Endpoints

| end | port | confidence |
|---|---|---|
| ARM "com" MCU | **USART1** `0x40013800`, pins **PA9 TX / PA10 RX** *(presumed)* | ~ pins |
| peer | **unknown** — "meter / console / ?" | ? |

## State

- **Not enabled this boot** on ceaa-07xx: `USART_BRR = 0x0000`, **UE = 0**. No
  baud, direction or peer established.
- Pins PA9/PA10 are *presumed standard* — **not hit by the GPIO init sweep**, so
  not independently confirmed.
- An ISR exists (IRQ37 `sub_08005370`), one of the five distinct non-default UART
  ISRs, but the port is not initialised.

> **Do not confuse with the MPPT controller's USART1.** All the rich "USART1 +
> `0x42`" analysis in [`docs/13`](../13-mppt-controller.md) is the **MPPT chip's
> own** USART1 on the power board ([`MPPT-USART1.md`](MPPT-USART1-DSP.md)), a
> different processor — not this ARM port.

## Open / unreconciled

- Whether USART1 is ever brought up (on another model/boot path), and its peer.
- **ISR-count discrepancy:** [`docs/25`](../25-modbus-register-spaces.md) finds
  **five** distinct non-default UART ISRs (incl. this USART1 ISR), whereas
  [`docs/05`](../05-dsp-link.md) / [`docs/12`](../12-6000xp.md) state "only
  USART3 is NVIC-vectored; the others are polled." Different analysis
  rounds/images; docs/25 (ceaa-07xx) is the later, most specific. Unreconciled.

## Factory RX buffer (ceaa-07xx)

**None** — the USART1 vector handler is a bare `bx lr`; the link carries no RX
ring. (Confirms the "unused" reading.) See [`docs/47`](../47-factory-ram-static-breakdown.md).
