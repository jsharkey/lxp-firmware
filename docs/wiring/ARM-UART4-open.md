# ARM UART4 ↔ arc-fault board or power meter

**Status: protocol known (2026-12), from the ARM's side.** Which of the two the ARM talks to is HR 1 bit 0. No bus capture yet. Research trail:
[`docs/25`](../25-modbus-register-spaces.md) (baud/role),
[`docs/16`](../16-arm-io-map.md) (pins),
[`docs/13`](../13-mppt-controller.md) (transceiver).

## Endpoints

| end | port | confidence |
|---|---|---|
| ARM "com" MCU | **UART4** `0x40004c00`, pins **PC10 TX / PC11 RX** | ✔ pins |
| peer, HR 1 bit 0 = 1 | **arc-fault (AFCI) board** | ✔ protocol |
| peer, HR 1 bit 0 = 0 | **three-phase power meter**, registers as in an Eastron SDM630 (the model is inferred) | ✔ protocol / ~ model |

## Physical

- **RS-485, 8N1.** 9600 baud with the arc board. With a meter 2400, or 9600 when HR 1 bits 1-2 are 1 or 2; this one is applied when the port is
  set up again after silence (static).
- **Direction pin: PA15**, for UART4 alone. It goes low, and 7 ticks later the first byte follows (emulated, [`test_board_facts.py`](../../tests/test_board_facts.py)). UART5's is PC2.
- ISR IRQ52 `sub_0801c450`; GPIO driver `sub_0801c0b8` (between the UART4/UART5
  drivers).

## Framing / direction

Standard Modbus RTU. The ARM is the master, the peer has address 1.

## AFCI mode (identified 2026-12, ceaa-07xx)

With `0x2000c869` bit 0 set (HR 1 bit 0, default on) and PV Arc on (HR 179 bit 12),
the ARM is the **Modbus-RTU master** to an external **AFCI (PV arc) board**. It
polls `01 03 <start> 0004 CRC` for start 0, 5 and 12. Replies are standard RTU,
big-endian words. The parser `sub_0803da78` fills IR 140-152. Proven black-box with a fake
board (`tests/arm_sim_uart4.py`). Full chain: [`arc-fault`](ARM-UART5-dongle/topics/arc-fault.md).
With bit 0 clear, the same task polls a meter instead:

## Meter mode (ceaa-07xx, 2026-12)

| request | when | answer |
|---|---|---|
| `01 04 0000 0012` | normally | nine floats, high byte first: V, A and W of three phases |
| `01 04 001E 0004` | one step of the factory's calibration | two floats: power factors |
| `01 04 00F0 0006` | the step after it | three floats: distortion, in % |

- ✅ Requests and the first answer were run: [`test_board_facts.py`](../../tests/test_board_facts.py). What the later floats mean comes from the SDM630's register list and what the code does with them (~).
- **Use:** the watts of phase 1 become the grid power of the meter (`0x2000d8fc`). In the factory's test mode the readings calibrate the inverter's own
  gains (static, `sub_0803cd88`); [docs/71](../71-xp-status-words.md) lists the result bits in IR 68.
- **No answer** for 20 rounds restarts the UART. After three restarts there is a warning: bit 3 for the meter, bit 1 for the arc board (static).

## Open

- The meter's make and model, and whether owners ever connect one or only the factory does: needs a bus capture.

## Reimplementation

None — only the USART3 driver exists under `src/uart/`. No binding yet.

## Factory RX buffer (ceaa-07xx)

Per-frame linear RX buffer **200 B** at `0x2000bd84` (`sub_0801c20c`, guard
`cmp #0xc8`; SOF byte `0x01`), ISR `0x0801c450`. Not implemented in ours. See
[`docs/47`](../47-factory-ram-static-breakdown.md).
