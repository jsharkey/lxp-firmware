# ARM CAN1 ↔ battery BMS

**Authoritative** for this link. Research trail:
[`docs/20`](../20-battery-bms-firmware.md) (frame contract, BMS side — primary),
[`docs/16`](../16-arm-io-map.md) (ARM-side binding),
[`include/inv/bms_can_map.h`](../../include/inv/bms_can_map.h) (committed C contract).

The one peer the ARM reads **first-hand** (it does no analog metering of its
own): the battery pack's BMS, on CAN1. The DSP is not involved — the full
init/RX/parse/TX path is in the ARM image.

## Endpoints

| end | port | confidence |
|---|---|---|
| ARM "com" MCU | **CAN1** `0x40006400`, pins **PB8 RX / PB9 TX** (remap) | ✔ pins |
| battery BMS | HDSC **HC32F460**-class Cortex-M4, EG4-LL LFP pack | ✔ (BMS image) |

CAN1 is remapped to PB8/PB9 because the default PA11/PA12 clash with the AC
transfer relay on PA12. Both ends proven (`BATT_IN280-Z03T13.bin` analyzed).

## Physical

- **Classic CAN** via a transceiver (not RS-485).
- **Bit-rate: 500 kbit/s** ✔ on the ARM side: `CAN1_BTR` is `0x120013` on the 12000XP,
  `0x120007` on the 6000XP, and `0x12000b` on the 18kPV up to App 0x1C (`0x120013` from 0x1E). Each is 500 kbit/s at
  that model's clock ([`docs/01`](../01-firmware-analysis.md), "Chip and clock per model"),
  sampled at 4 of 6 quanta. The battery's is 500 kbit/s too (`SBT` = `0x20508`, 16 quanta from 8 MHz), and the two images
  talk to each other in the emulator ([`docs/86`](../86-live-battery-firmware.md)).

## Framing

Standard 11-bit identifiers, SMA/Victron/Pylontech-family layout. Byte order is
**preset-dependent** (the standard preset is little-endian; another preset packs
big-endian). The pack selects one of 8 brand presets (`P01-EG4 … P07-LUX …
P08-SMA`); our inverter pairs with `P07-LUX` / `P01-EG4`.

| direction | IDs | payload |
|---|---|---|
| BMS → inverter | `0x351` | charge/discharge V & I limits |
| | `0x355` | SOC / SOH, highest and lowest cell |
| | `0x356` | battery V / I / T |
| | `0x359` / `0x35A` | alarms / protection bitfields |
| | `0x35B/0x35C/0x35E/0x35F` | ext status / request flags / mfr name / fw+cap |
| | `0x311-0x321`, `0x370-0x381` | extended |
| inverter → BMS | `0x300` | rapid shutdown: `01` and seven zeros ([`docs/86`](../86-live-battery-firmware.md#rapid-shutdown-reaches-the-batteries)) |
| | `0x301` | config / handshake |
| | `0x305` | keep-alive |
| | `0x400` | command |
| | `0x405` | poll for the per-pack frames, once a minute |

## Direction & roles

The battery is the TX master of its `0x3xx` telemetry; the inverter transmits
`0x30x` / `0x400` control frames. Decoded SOC/V/I/limits/alarms are written into
state RAM and mirrored to Modbus input registers (e.g. `0x355`→IR5, `0x356` V→IR4
/ I→IR98 / T→IR103, `0x351` chg-V→IR83, `0x359`→IR99/100/96).

## Working-limit derivation (T11a)

The `0x351` charge-voltage limit is **not** forwarded raw. The inverter serves the
**lesser** of the pack's limit and the `ChargeVoltRef` setting (HR 99):

```
IR 83 (ChargeVoltRef, 0.1 V) = min(0x351 charge-V limit, HR 99)
```

Factory-oracled black-box on `ceaa-07xx` (sweep `0x351` vs HR 99 → all `min()`).
The "~57.4 V clamp" once attributed to a cell-count max is just HR 99's power-on
default (574 = 57.4 V); HR 99 = 590 raises the ceiling to 590, so there is no
separate hard clamp. Reimplemented as the pure function
[`inv_bms_charge_volt_ref()`](../../src/bms/bms_limits.c)
([`include/inv/bms_limits.h`](../../include/inv/bms_limits.h)), wired in `on_can_frame`.

The pack's other `0x351` fields are published too: max charge/discharge current as IR 81/82, through a slow
ramp that needs the BMS link up and fresh DSP data, and the discharge-voltage limit as IR 84, with some battery
protocols only. A plain harness run meets neither condition, so they read 0 there; see
[`bms`](ARM-UART5-dongle/topics/bms.md#working-charge-voltage-derivation-t11a).

## Inverter → battery TX (T11b)

The inverter transmits a **keep-alive on `0x305`, DLC 8, payload all-zero**, once it
has received pack telemetry, periodically (~1 Hz class), and the payload does **not**
vary with battery state (nominal vs faulted/low: identical). Captured black-box off
the bxCAN TX mailbox on `ceaa-07xx` with the TX task running under the RTOS (T02;
`tests/arm_sim_can.py` `capture_tx`). No `0x300`/`0x301`/`0x400` are emitted in steady
state. Once a minute `0x405` goes out too ([`docs/86`](../86-live-battery-firmware.md)); ours doesn't send that one.
`0x300` takes the place of a `0x305` while the RSD button is pressed.
**Our `0x305` already matches byte-for-byte** (`src/main.c` ~1 Hz, `can_port.c`),
so the earlier "payload provisional" note is settled. Oracle test:
[`test_can_tx.py`](../../tests/test_can_tx.py) / [`can_tx_contract.py`](../../tests/can_tx_contract.py).

## Comms-loss → W000 (T08)

Once a recognised pack frame has been seen, our firmware raises **W000** (WarningCode
bit 0, "Battery communication failure") if no pack frame arrives within
`BMS_LINK_TIMEOUT_MS` (5 s, conservative) and clears it on the next good frame
(`src/main.c`: `on_can_frame` stamps the last-rx tick; `inv_classify` composes
`INV_LOCAL_WARN_W000`). The factory waits about 60 s with lithium brand 1, and off grid
it then turns the output off ([`docs/86`](../86-live-battery-firmware.md#what-happens)). Ours keeps the shorter
default; the bit and behaviour follow the spec. Oracle test:
[`test_arm_sim_self_only.py`](../../tests/test_arm_sim_self_only.py)
`test_bms_link_loss_raises_w000`.

## Key functions / files

- Factory: init `sub_08022660` (+ filters `sub_080227b6`); RX `sub_08005758` →
  ring of 200 × 20-byte records @ `0x200051ac`; parser `sub_0802a760`
  (scheduler task); TX `sub_0800574c` → `sub_080228c0`.
- BMS side: TX builder `FUN_0002a0bc`, RX dispatcher `FUN_0002314c`, ID table
  @ `0x00031a20`.
- Reimplementation: [`src/can/can_port.c`](../../src/can/can_port.c)
  (`can_port_init/poll/send`), decoder
  [`src/can/bms_can.c`](../../src/can/bms_can.c), working-limit derivation
  [`src/bms/bms_limits.c`](../../src/bms/bms_limits.c), map
  [`include/inv/bms_can_map.h`](../../include/inv/bms_can_map.h); wired in
  [`src/main.c`](../../src/main.c) `can_port_init()` / `on_can_frame`.

## Open / unreconciled

- **RX is interrupt-driven** (settled: in the three-processor harness frames arrive only through that interrupt). Older text:
  [`docs/16`](../16-arm-io-map.md) says the bus is **polled** (IRQ vectors 19-22
  → default handler). [`docs/20`](../20-battery-bms-firmware.md) (and
  [`docs/19`](../19-gpio-test-harness.md)) **correct** this: the factory arms
  `CAN1->IER = 0x2` (FMPIE0) and receives in the `CAN1_RX0` ISR. docs/20 is the
  later finding; not yet reconciled into docs/16. (Our reimplementation polls
  FIFO0 each loop regardless.)
- Which `Pnn` preset / endianness the attached pack is configured for.

## Factory RX buffering (ceaa-07xx)

The factory keeps a **200-frame × 20 B = 4000 B software RX log/queue** at
`0x20008020` (`sub_080055c8`: `muls #0x14` slot × `cmp #0xc8` cap), filled from
CAN1 FIFO0. Ours (`src/can/can_port.c`) drains the 3-deep bxCAN hardware FIFO
immediately with **no software queue** — fine for liveness if polled often, but
no burst headroom or frame history. Sizing + verdict: [`docs/47`](../47-factory-ram-static-breakdown.md).
