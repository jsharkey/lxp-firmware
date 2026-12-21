# HR 15 — Com Addr (Modbus slave address)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | range |
|---|---|---|
| HR 15 | Com Addr | 0-150 |

## Side-effects of writing

**Changes the ARM's own Modbus slave address on the dongle bus** — the `addr`
byte the dongle must use to reach this inverter. Persisted to config flash.
Self-referential: after a successful write the inverter answers on the new
address.

**Timing (OSS decision, T12).** Ours applies the new address **after the write's
own reply has gone out on the OLD address**, then adopts it for the next request —
no reboot. If the slave switched mid-transaction, its own ACK would leave on the
new address and the requester (still on the old one) would never see it; so the
change is deferred by one transaction (`g_pending_com_addr`, applied in the main
loop after `mb_port_poll`). On boot the stored value (1..150) is loaded as the live
address. The factory's exact apply-moment is not observable in this harness: the
factory answers on USART3 (`ModbusDsp`) while its **dongle UART5** slave task is not
scheduled by the sim — a separate factory-dongle harness, not the T02 USART2 work
(which is done). "Immediate, after the reply" is our contract.
See [`docs/31`](../../31-factory-quirks.md) "OSS behaviour decisions".

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 15 | Com Addr | Modbus slave address | — | 1 | 0 | no | medium (firmware trace + black-box + Modbus PDF; no HMI field, 12000XP manual silent) | yes | very high (LCD Advanced › `MODBUS addr`, editable u8 + 18kPV manual p.50 Advanced figure `MODBUS addr` + Modbus PDF `Com Addr`; writes 0-150) | no | medium (firmware bounds + Modbus PDF: writes accept 0-150, a slave-address window (`tools/write6k.py`); served from byte `0x200063ac` raw; 6000XP manual silent) | HMI trace | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 15 Com Addr | Modbus PDF p.14 | `Com Addr` | communication address (glossed "mailing address"), 0-150 |
|  | 18kPV LCD | `MODBUS addr` Advanced (p19, p54; shown on p27, p46, p55) | editable whole number |
|  | 18kPV manual p.50 (Advanced figure); LCD Menu Map p.19 | `MODBUS addr`; `MODBUS Addr.` | the address of the Modbus link |
|  | 18kPV manual v2.4.2 p.46 (Installer Settings, a Monitor Center chapter) | `MODBUS Addr` | the RS-485 address; each inverter sharing a bus needs its own; 0-150 |
|  | others | — | silent (no 12000XP or 6000XP screen or manual entry; the DIP-switch address in the manuals is the parallel address) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 15 Com Addr | The inverter's own Modbus (RS-485 / dongle) slave address; it answers on this address after a write. Writes take 0-150 (151+ refused); the 12000XP stores one byte, default 1, and turns a stored 0 (or 0xFF) into 1 at boot. | adds: the default and the 0 → 1 boot rule |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Com Addr (HR 15) | name | `Com Addr`, communication address (Modbus PDF p.14) | not on any 12000XP screen (no HMI function touches `0x2000c85c`) | not mentioned (the DIP-switch "address" in §9 is the parallel address, a different setting) | low (Modbus PDF only) |
|  | range | 0-150 (Modbus PDF p.14) | — | — | medium (firmware + black-box + Modbus PDF) — factory black-box rejects 151 with exception 3 (T04), boot sanitiser maps a stored 0 or 0xFF to 1 |
|  | default | — | — | — | medium (firmware: defaults routine `sub_0801319a` stores 1) |

### Trace evidence

- **Modbus end:** holding getter case 15 reads the byte `0x2000c85c` (raw). It is the first byte of the slot-0 settings record (see Side-effects).
- **Firmware:** defaults `sub_0801319a` sets 1; boot sanitiser `sub_08013808` replaces 0 or 0xFF with 1. So 0 is in the Modbus PDF range but cannot survive a reboot.
- **HMI end:** none. Only the defaults routine, the sanitiser, the Modbus getter, the write handler `sub_0801f596` and one other function (`sub_0801a448`, role not traced) reference it.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 15 16`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 15 | byte `0x200088fa` | `5103` low byte | Advanced settings (p19, p54) `MODBUS addr`, u8 3.0 entry field; also shown on p27, p46, p55 |

Writes accept 0-150 and refuse 151 and above. The LCD edits the same setting (touch entry on VP 5103).

**18kPV manual:** the Advanced-settings figure on p.50 is LCD p19 (`PV input`, `MODBUS addr`, `Vpv start (V)`, `Meter or CT`, …) and shows the `MODBUS addr` entry box. The text doesn't describe it, and gives no range, so the name is **very high** (LCD + manual figure + Modbus PDF) and the 0-150 range stays firmware + Modbus PDF. (The manual's DIP-switch "address" on p.29 is the parallel/terminal setting, not this.) Earlier versions of this file called p19 the Basic page; its tab bar highlights *Advanced*.

### Terminology / discrepancies

- Modbus PDF range 0-150 vs 12000XP firmware: 0 is turned into 1 at boot, so 1-150 is the range that holds.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 15 (Com Addr):** write-single path — [`test_modbus.c`](../../../tests/test_modbus.c) writes `HR_COM_ADDR` and checks the echo.
- **Write validation (T04):** [`test_settings_validate.py`](../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../tests/settings_contract.py) — in-range `10` accepted, `151` (> max 150) rejected with Modbus exception 3; host [`test_settings_validate.c`](../../../tests/test_settings_validate.c).
- **Live address change (T12):** [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_comaddr_changes_slave_address_live` — a write of `7` sent to address 1 is ACKed on 1, after which the slave answers on 7 and is silent on 1 (no reboot).
- **Flash persistence (T03):** HR 15 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 15 | Com Addr | byte `0x200063ac` raw | `1` | silent |
