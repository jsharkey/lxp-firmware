# IR 68, 76, 78-80, 114-119, 139 — registers the Modbus PDF leaves blank

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 68 | (blank in Modbus PDF) | UART4 peripheral status bits | Status bits for the 12000XP's UART4 peripherals: bit 0 is set while AFCI frames arrive and cleared on timeout; other bits come from the UART4 meter code. Per-bit meaning not established; 18kPV and 6000XP serve RAM, not traced. | firmware trace |
| IR 76 | (blank in Modbus PDF) | internal status bits | Internal status bits (12000XP: bit 0 set from an HMI handler, bits 2-3 follow fault bits). Meaning not established. | firmware trace |
| IR 78 | (blank in Modbus PDF) | not served (constant 0) | Not served on the 12000XP or 6000XP (constant 0); the 18kPV serves RAM whose meaning isn't traced. | firmware trace |
| IR 79 | (blank in Modbus PDF) | BMS pack-group count (low byte) + valid (bit 8) | BMS pack-group count (12000XP firmware): low byte = highest CAN pack index ÷ 4, plus 1 (minimum 1), i.e. how many 4-pack groups the per-pack bank IR 5000+ exposes; bit 8 set once packs are enumerated. Not traced on the 18kPV or 6000XP. | firmware trace |
| IR 80 | (blank in Modbus PDF) | battery type / lithium brand echo (packed) | Packed echo of HR 0 bits (12000XP firmware): bits 0-1 = HR 0 bits 8-9, bits 2-6 = HR 0 bits 10-14, plus two more fields. Reading those HR 0 bits as battery type and lithium brand is a hypothesis, not traced. | firmware trace |
| IR 114 | *Pload_home* (ours) | home-page load power on the 18kPV (no EPS term); not served on the 12000XP (constant 0) | 18kPV: the home page's load power in whole W (without the EPS term). Not served on the 12000XP or 6000XP (constant 0). | HMI trace |
| IR 115-119 | (blank in Modbus PDF) | SN[0..9] mirror of HR 2-6 | Read-only copy of the 10-character inverter serial number, the same bytes as HR 2-6: 2 ASCII characters per register, low byte first (IR 115 = SN[0] \| SN[1]<<8 … IR 119 = SN[8] \| SN[9]<<8). | HMI trace |
| IR 139 | (blank in Modbus PDF) | not served (constant 0) | Not served on the 12000XP or 6000XP (constant 0); the 18kPV serves RAM whose meaning isn't traced. | firmware trace |

## Behavior

- ⚠️ **Not on a GridBOSS.** There, IR 68-119 are [lifetime energy counters](GB-IR042_119-energy.md).
- **The Modbus PDF leaves all these rows blank** (p.10, p.11, p.12), so every name and meaning here comes from firmware or a
  screen.
- **IR 115-119 are the serial number on every model:** a read-only copy of the bytes [HR 2-6](HR002_006-SN.md) serve.
- **IR 114 is a load power on the 18kPV only.** The 12000XP and 6000XP read a constant 0.
- **IR 78 and 139 are served only on the 18kPV**, with no known meaning. The 12000XP and 6000XP read a constant 0.
- **IR 68, 76, 79 and 80 carry live data, but not user-facing values.** Keep them internal or diagnostic in a downstream map
  until their meaning is proven.

## 12000XP

> Firmware: `ceaa-07xx`.

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 68 | (blank in Modbus PDF) | — | — | — | no | low | no |
| IR 76 | (blank in Modbus PDF) | — | — | — | no | low | no |
| IR 78 | (blank in Modbus PDF) | — | — | — | no | n/a (not served) | no (user override: not on home; evidence alone: no) |
| IR 79 | (blank in Modbus PDF) | — | 1 | 0 | no | low | no |
| IR 80 | (blank in Modbus PDF) | — | — | — | no | low | no (user override: not on home; evidence alone: no) |
| IR 114 | *Pload_home* (ours) | — | — | — | no | n/a (not served) | no |
| IR 115-119 | (blank in Modbus PDF) | ASCII | — | — | yes | high | no |
| IR 139 | (blank in Modbus PDF) | — | — | — | no | n/a (not served) | no |

### Where the data comes from

| reg | served from | content |
|---|---|---|
| IR 68 | `0x2000da68` | UART4 link and status bits |
| IR 76 | `0x2000da6a` | internal status bits |
| IR 79 | `0x2000da04` | BMS pack-group count and valid flag |
| IR 80 | `0x2000d726` (BMS/CAN struct `0x2000d70c + 0x1a`, beside IR 96 `BatParallelNum` and IR 98 `BatCurrent_BMS`) | packed echo of HR 0 bits |
| IR 115-119 | bytes `0x2000c85d..c866`, exactly those HR 2-6 read | serial number; shown as `SN:` on Settings › Basic |
| IR 78, 114, 139 | constant 0 (no RAM read) | — |

Only the serial number is on a screen or in the 12000XP manual. None of these is on a Data-menu row.

- **IR 68:** the UART4 task `sub_0803dd04` sets bit 0 when a valid frame arrives and clears it on timeout (the AFCI link,
  see [`IR140_152`](IR140_152-AFCI.md)). The UART4 meter code `sub_0803cd88` drives bits 2, 3, 7, 9, 11 and 15;
  `sub_080187ea` drives bit 13. The meaning per bit isn't established.
- **IR 76:** bit 0 is set by the HMI handler at `0x0800ee90`. Bits 2 and 3 are set and cleared by `sub_0801affc` depending on
  fault bits `0x30008700` of the USART2 fault word. The meaning isn't established.
- **IR 79:** low byte = (highest CAN pack index ÷ 4) + 1, minimum 1; bit 8 is set once packs are enumerated. The CAN battery
  enumerator `sub_08022bc8` writes it and `sub_0802b328` clears it. The per-pack getter `sub_080232b4` (IR 5000-5126) reads
  its low byte, so it is the number of 4-pack groups the per-pack bank exposes ([`IR5000_5126`](IR5000_5126-perpack.md)).
- **IR 80:** bits 0-1 = HR 0 bits 8-9, bits 2-6 = HR 0 bits 10-14, bits 8-9 = `0x2000db11` & 3, bits 10-11 = 1.
  `fn_FreedWON` (`0x080359dc`) rebuilds it whenever HR 0 (`0x2000c867`, [HR000_001](HR000_001-model-code.md)) changes. Reading
  those HR 0 bits as **Battery Type / Lithium Type** is a hypothesis: the harness default HR 0 = `0x9ac0` gives 2 / 6, and 6
  is `Lux` in the 24-entry Lithium Type list ([`docs/34`](../../34-multi-battery-can.md) §2c). Our firmware doesn't fill
  IR 80 ([scoreboard](regsweep-scoreboard.md)).
- **IR 115-119:** 2 ASCII characters per register, low byte = even SN index (IR 115 = SN[0] | SN[1]<<8 … IR 119 = SN[8] |
  SN[9]<<8). The boot value in our harness is `0x5858` (`"XX"`), as for HR 2-6.

### Why these ratings

| field | basis |
|---|---|
| IR 68, 76, 79 | **low:** firmware trace only; the meaning isn't established, or for IR 79 rests on the firmware alone |
| IR 80 | **low:** the packing is firmware-proven, but the meaning of the HR 0 bits isn't. The 12000XP manual has Battery Type and Lithium Type only as settings (Settings › Common), not as a shown value |
| IR 78, 114, 139 | **n/a (not served):** the getter reads no memory for them and returns a constant 0 |
| IR 115-119 | **high:** HMI `SN:` Settings › Basic, rendered from the same RAM + 12000XP manual p.59 (Basic tab, Fig 14.29). The Modbus PDF names the SN only at HR 2-6 (p.13). **Encoding high:** seeded and read back |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 68 140` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 68 | (blank in Modbus PDF) | — | — | — | no | low | no |
| IR 76 | (blank in Modbus PDF) | — | — | — | no | low | no |
| IR 78 | (blank in Modbus PDF) | — | — | — | no | low | no (user override: not on home; evidence alone: no, only a `trace18k.py` lead for icon VP `50AC`) |
| IR 79 | (blank in Modbus PDF) | — | 1 | 0 | no | low | no |
| IR 80 | (blank in Modbus PDF) | — | — | — | no | low | no (user override: not on home; evidence alone: no, only a `trace18k.py` lead for battery icon VP `5015`) |
| IR 114 | *Pload_home* (ours) | W | 1 | 0 | yes | high | yes (house W, VP `504D`) |
| IR 115-119 | (blank in Modbus PDF) | ASCII | — | — | yes | high | no |
| IR 139 | (blank in Modbus PDF) | — | — | — | no | low | no |

### Where each register lives (18kPV)

| reg | served from | shown as |
|---|---|---|
| IR 68 | `0x20009824` | nothing |
| IR 76 | `0x20009828` | nothing |
| IR 78 | u16 `0x2000982c`, `0x20009b3f` | nothing proven |
| IR 79 | `0x2000005b`, `0x200096e4` | nothing |
| IR 80 | `0x200088ed`, `0x20007767`, `0x20007768`, `0x20007769` … | nothing proven |
| IR 114 | u32 `0x200098c0` | home page, house icon, VP `504D`, whole W |
| IR 115-119 | bytes `0x200088f0…f9`, the same RAM as HR 2-6 | 10-character text variable (VP `5146`-`514A`): `SN:` in every status bar, and `Serial number` on Settings › Device Info (p24) |
| IR 139 | u32 `0x2000983c` | nothing proven |

**IR 114 is the LCD home page's load power**, without the EPS term, which IR 170 uses while AC couple is enabled. It includes
the GEN-port power on generator input or while AC coupling is engaged. See
[IR 153-235 › Load power on the 18kPV](IR153_235-beyond-spec.md#load-power-on-the-18kpv-ir-170-ir-114--static-trace).

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 68, 76, 78, 79, 80, 139 | **low:** served, but no DWIN filler reads their RAM (`tools/dwin_vp_trace.py`, 50xx and 51xx blocks), and the 18kPV manual has nothing on them |
| IR 114 | **high:** LCD home house-icon power, VP `504D` = IR 114, emulated in every load branch; whole `W` on the [panel photo](provenance.md#18kpv-panel-photo) + 18kPV manual p.47 (the home page shows load power). The label is an icon, not text, and the Modbus PDF row is blank |
| IR 115-119 | **high:** LCD, 10 characters + 18kPV manual p.52 (the Device Info figure shows `Serial number`; the text calls that inverter information read-only). Very high isn't reachable, because the Modbus PDF rows are blank |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 68 | (blank in Modbus PDF) | — | — | — | no | low | no |
| IR 76 | (blank in Modbus PDF) | — | — | — | no | low | no |
| IR 78 | (blank in Modbus PDF) | — | — | — | no | n/a (not served) | no |
| IR 79 | (blank in Modbus PDF) | — | 1 | 0 | no | low | no |
| IR 80 | (blank in Modbus PDF) | — | — | — | no | low | no |
| IR 114 | *Pload_home* (ours) | — | — | — | no | n/a (not served) | no |
| IR 115-119 | (blank in Modbus PDF) | ASCII | — | — | no | high | yes (manual only, untraced: p.37 LCD area 1, serial number) |
| IR 139 | (blank in Modbus PDF) | — | — | — | no | n/a (not served) | no |

### Where each register lives (6000XP)

| reg | served from | shown as |
|---|---|---|
| IR 68 | u16 `0x20007374` raw | nothing |
| IR 76 | u16 `0x20007376` raw | nothing |
| IR 79 | u16 `0x20007308` raw | nothing |
| IR 80 | u16 `0x2000705e` raw | nothing |
| IR 115-119 | bytes `0x200063ad`…`0x200063b6`, the same RAM as HR 2-6 | `Sn-` on the home screen's area 1 information page (Up/Down) |
| IR 78, 114, 139 | constant 0 (no RAM read) | nothing |

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 68, 76, 79, 80 | **low:** served, but the Modbus PDF rows are blank and the 6000XP manual is silent |
| IR 78, 114, 139 | **n/a (not served):** constant 0 |
| IR 115-119 | **high:** seeded LCD trace (`tools/seg6k.py`) + 6000XP manual p.37 (LCD area 1 cycles the inverter serial number). Not marked traced, because the Modbus PDF leaves the rows unnamed |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 68 | (blank in Modbus PDF) | — | — | — | no | low | no |
| IR 76 | (blank in Modbus PDF) | — | — | — | no | low | no |
| IR 78 | (blank in Modbus PDF) | — | — | — | no | low | no |
| IR 79 | (blank in Modbus PDF) | — | 1 | 0 | no | low | no |
| IR 80 | (blank in Modbus PDF) | — | — | — | no | low | no |
| IR 114 | *Pload_home* (ours) | W | 1 | 0 | no | low | no |
| IR 115-119 | (blank in Modbus PDF) | ASCII | — | — | no | low | no |
| IR 139 | (blank in Modbus PDF) | var | 1 | 0 | no | low | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 68 | `0x2000e9e6` u16 |
| IR 76 | `0x2000e9e8` u16 |
| IR 78 | `0x2000e9ea` u16 |
| IR 79 | `0x200000f0` u8, `0x2000ea8e` u8 |
| IR 80 | `0x2000d571` u8, `0x2000c2eb` u8, `0x2000c2ec` u8, `0x2000c2ed` u8 … |
| IR 114 | `0x2000e8b8` u32 ÷ 10 |
| IR 115-119 | `0x2000d574` u8, `0x2000d575` u8; `0x2000d576` u8, `0x2000d577` u8; `0x2000d578` u8, `0x2000d579` u8; `0x2000d57a` u8, `0x2000d57b` u8; `0x2000d57c` u8, `0x2000d57d` u8 |
| IR 139 | `0x2000e7fc` u32 ÷ 10 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 68, IR 76 | **low:** firmware only (📖): flag words, with bits for battery updates and CAN among them. Not decoded |
| IR 78 | **low:** firmware only (📖): hardware version straps, read from DSP pins (bits 0-1, 3-4, 6-8) and one ARM analog input (bits 12-14) |
| IR 79 | **low:** firmware only (📖): low byte = battery groups on CAN, the highest battery number ÷ 3 rounded up; bit 8 is a flag |
| IR 80 | **low:** firmware only (📖): battery type and brand bits of HR 0 plus a few version bits |
| IR 114 | **low:** firmware only (📖): load power worked out from inverter, rectifier, grid and generator-port power, never below 0. With two or more units it is the system total divided by the number of units. No XR 60 document names it |
| IR 115-119 | **low:** proven to be the same RAM as HR 2-6, whose own rating is low |
| IR 139 | **low:** not named by the Modbus PDF. Seeding 4000 W with a second power word of 5000 gives 3000, so it is √(S² − P²), a reactive power |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 68, 76, 78, 79, 80, 139 | Modbus PDF p.10, p.12 | — (blank rows) | no name, unit or description |
|  | others | — | silent (no HMI/LCD field on any model; no EG4 or Lux manual entry; no Monitor Center item) |
| IR 114 Pload_home (ours) | Modbus PDF p.11 | — (blank row) | no name |
|  | 18kPV LCD | no text label: home-page house icon, power VP `504D` | whole W |
|  | 18kPV manual p.47 | home-page description | the home page shows the load's power |
| IR 115-119 SN mirror | Modbus PDF p.11 | — (blank rows; the SN is named only at HR 2-6, p.13) | no name |
|  | 12000XP HMI | `SN:` Settings › Basic | 10 characters, same bytes as HR 2-6 |
|  | 12000XP manual p.59 | `SN:` (Basic tab, Fig 14.29) | the inverter serial number |
|  | 18kPV LCD | `SN:` status bar; Device Info `Serial number` | 10 characters, same RAM as HR 2-6 |
|  | 18kPV manual p.52 | Device Info figure | the serial number |
|  | 6000XP LCD | `Sn-` home screen, area 1 information page | the HR 2-6 bytes as the serial number |
|  | 6000XP manual p.37 | `Inverter Serial Number` (LCD area 1, General Information) | one of the items area 1 cycles through |
|  | Monitor Center Overview p.6-7, p.16 | `Serial Number` (Event History header; Devices page) | inverters are listed and identified by serial number |

| field | our description vs the Monitor Center |
|---|---|
| IR 115-119 | agrees (it names the serial number only) |

The Monitor Center is silent on: IR 68, IR 76, IR 78, IR 79, IR 80, IR 114 Pload_home (ours), IR 139.

### Trace evidence (12000XP)

- **Modbus end:** `sub_0801deec` case 68 `ldrh [0x2000da68]`; case 76 `[0x2000da6a]`;
  case 79 `[0x2000da04]`; case 80 `[0x2000d70c+0x1a]`; cases 115-119 combine byte pairs
  `0x2000c85d/5e … c865/66` exactly as the HR getter does for HR 2-6
  (`tools/reg_ram_trace.py ir 0 160` vs `… hr 0 256`). Cases 78, 114, 139 read no RAM.
- **IR 80 writer:** `fn_FreedWON` `0x08035af0-0x08035b22`: `bfi` HR0>>10 (5 bits) at
  bit 2, HR0>>8 (2 bits) at bit 0, `[0x2000db11]` (2 bits) at bit 8, constant 1 at
  bit 10.
- **IR 79 writer:** `sub_08022bc8` `0x08022c5e-0x08022c96`: if `[0x2000db28] < 4` low
  byte = 1, else `([0x2000db28] >> 2) + 1`; then `|= 0x100`.
- **IR 115-119 render and read:** seeded `0x2000c85d..c866 = "AB12345678"`. Settings › Basic (keys `PA11,PC9,PA11,PC9`) showed `SN: AB12345678`, and the IR getter, called with the same seed, returned IR 115-119 = `0x4241 0x3231 0x3433 0x3635 0x3837` (`AB`, `12`, `34`, `56`, `78`, low byte first).
- No render or black-box test for the others (IR 68, 76, 79, 80). None appears on a Data row (`tools/hmi_data_trace.py`), and the 12000XP manual doesn't describe them.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- No test yet of their meaning.
- **Whole-surface parity (T23):** all are read and diffed by
  [`test_regsweep.py`](../../../tests/test_regsweep.py) (IR 0-159); IR 80 is in the
  `known-diff:ours-unpopulated` bucket ([`regsweep_expected.py`](../../../tests/regsweep_expected.py)).

## History

- 2026-12: 18kPV IR 114 raised from low to high, once the home page's house-icon power was traced to it.
- 2026-12: 12000XP IR 78, 114 and 139 went from low to n/a (not served): proven to be a constant 0 whatever the state.
- 12000XP IR 115-119 raised from medium to high (HMI + 12000XP manual).
