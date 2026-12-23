# HR 15 — Com Addr (Modbus slave address)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 15 | Com Addr | Modbus address | The unit's own Modbus address. After a write it answers at the new one. **12000XP:** A 0 becomes 1 at boot. | HMI trace |

## Behavior

- **Same meaning and encoding on every model:** one byte, 0-150, 151 and above refused.
- **A write moves the inverter to the new address.** After a successful write, the dongle has to use the new `addr` byte.
- **Don't write 0 on the 12000XP:** it is accepted, but the next boot turns it into 1. So 1-150 is the range that holds.
- **Only the 18kPV shows it** (LCD `MODBUS addr`).
- It isn't the DIP-switch "address" in the manuals, which is the parallel address.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 15 | Com Addr | — | 1 | 0 | no | medium | Modbus 0-150; kept at boot 1-150 (1) |

- **Served from:** byte `0x2000c85c`, raw, the first byte of the slot-0 settings record.
- **Shown as:** nothing. No HMI function touches `0x2000c85c`.

### Writes and side-effects

- **Changes the ARM's own Modbus slave address on the dongle bus**, the `addr` byte the dongle must use to reach this
  inverter. After a successful write the inverter answers on the new address.
- 0-150 accepted; 151 gets exception 3 (black-box, T04). Persisted to config flash.
- **Boot:** a stored 0 or 0xFF becomes 1.

**Timing (OSS decision, T12).** Ours applies the new address **after the write's own reply has gone out on the old
address**, then adopts it for the next request, with no reboot. If the slave switched mid-transaction, its own ACK would
leave on the new address and the requester, still on the old one, would never see it. So the change is deferred by one
transaction (`g_pending_com_addr`, applied in the main loop after `mb_port_poll`). On boot the stored value (1..150) is
loaded as the live address. The factory's exact apply-moment is not observable in this harness: the factory answers on
USART3 (`ModbusDsp`) while its **dongle UART5** slave task is not scheduled by the sim. That needs a separate
factory-dongle harness, not the T02 USART2 work (which is done). "Immediate, after the reply" is our contract.
See [`docs/31`](../../31-factory-quirks.md) "OSS behaviour decisions".

### Why these ratings

| field | basis |
|---|---|
| HR 15 | **medium:** firmware trace + black-box + Modbus PDF p.14. No HMI field, and the 12000XP manual is silent (its §9 DIP-switch "address" is the parallel address, a different setting). **Name alone: low** (Modbus PDF only). **Range: medium** (firmware, black-box and Modbus PDF). **Default: medium** (firmware: `sub_0801319a` stores 1) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 15 16` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 15 | Com Addr | — | 1 | 0 | yes | very high | Modbus 0-150 |

- **Served from:** byte `0x200088fa`; VP `5103` low byte.
- **Shown as:** `MODBUS addr`, u8 3.0 entry field, Advanced settings (p19, p54); also shown on p27, p46, p55. The LCD edits
  the same setting (touch entry on VP 5103).
- **Writes:** 0-150 accepted, 151 and above refused.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 15 | **very high:** LCD Advanced › `MODBUS addr` (editable) + 18kPV manual + Modbus PDF `Com Addr`. The manual's Advanced-settings figure on p.50 is LCD p19 (`PV input`, `MODBUS addr`, `Vpv start (V)`, `Meter or CT`, …) and shows the entry box; its text doesn't describe it. **The 0-150 range rests on firmware + Modbus PDF:** the manual gives none. The manual's DIP-switch "address" on p.29 is the parallel/terminal setting, not this |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 15 | Com Addr | — | 1 | 0 | no | medium | Modbus 0-150 (1) |

- **Served from:** byte `0x200063ac`, raw.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`).
- **Writes** (`tools/write6k.py`): 0-150.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 15 | **medium:** firmware bounds (0-150, a slave-address window) + Modbus PDF; the 6000XP manual is silent |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 15 | Com Addr | — | 1 | 0 | no | medium | Modbus 0-150 (1) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 15 | `0x2000d57e` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 15 | **medium:** black-box: the firmware answers this address and broadcast 0 only |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 15 | Com Addr | — | 1 | 0 | no | medium | Modbus 0-150 (1) |

- **Same as the inverters.** Stored at `0x2000A3F6`; 151 and up are refused, and the change is saved.
- The frame dispatcher (`0x0800E5DC`) answers frames sent to this address or to 0.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| Com Addr | **medium:** write limits run on both images, and the dispatcher compares the frame's address with this byte |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 15 Com Addr | Modbus PDF p.14 | `Com Addr` | communication address (glossed "mailing address"), 0-150 |
|  | 18kPV LCD | `MODBUS addr` Advanced (p19, p54; shown on p27, p46, p55) | editable whole number |
|  | 18kPV manual p.50 (Advanced figure); LCD Menu Map p.19 | `MODBUS addr`; `MODBUS Addr.` | the address of the Modbus link |
|  | 18kPV manual v2.4.2 p.46 (Installer Settings, a Monitor Center chapter) | `MODBUS Addr` | the RS-485 address; each inverter sharing a bus needs its own; 0-150 |
|  | others | — | silent (no 12000XP or 6000XP screen or manual entry; the DIP-switch address in the manuals is the parallel address) |

| field | our description vs the Monitor Center |
|---|---|
| HR 15 Com Addr | adds: the default and the 0 → 1 boot rule |

### Trace evidence (12000XP)

- **Modbus end:** holding getter case 15 reads the byte `0x2000c85c` (raw).
- **Firmware:** defaults `sub_0801319a` sets 1; boot sanitiser `sub_08013808` replaces 0 or 0xFF with 1.
- **HMI end:** none. Only the defaults routine, the sanitiser, the Modbus getter, the write handler `sub_0801f596` and one other function (`sub_0801a448`, role not traced) reference it.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 15 (Com Addr):** write-single path — [`test_modbus.c`](../../../tests/test_modbus.c) writes `HR_COM_ADDR` and checks the echo.
- **Write validation (T04):** [`test_settings_validate.py`](../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../tests/settings_contract.py) — in-range `10` accepted, `151` (> max 150) rejected with Modbus exception 3; host [`test_settings_validate.c`](../../../tests/test_settings_validate.c).
- **Live address change (T12):** [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_comaddr_changes_slave_address_live` — a write of `7` sent to address 1 is ACKed on 1, after which the slave answers on 7 and is silent on 1 (no reboot).
- **Flash persistence (T03):** HR 15 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).

## History

- 18kPV: LCD p19 was called the Basic page. Its tab bar highlights *Advanced*.
