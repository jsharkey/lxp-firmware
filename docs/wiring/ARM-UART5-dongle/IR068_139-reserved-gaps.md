# IR 68, 76, 78-80, 114-119, 139 — registers the Modbus PDF leaves blank

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative.
> See the [index](registers.md). These rows are **blank (no name) in the Modbus
> PDF** (Modbus PDF p.10, p.11, p.12); the 12000XP factory getter nevertheless serves real RAM
> for most of them. New file from the provenance pass.

| reg | name (ours) | unit | served on ceaa-07xx | note |
|---|---|---|---|---|
| IR 68 | *UART4 peripheral status bits* | bits | yes — `0x2000da68` | bit 0 = AFCI/UART4 frame received; other bits from the UART4 meter code; meaning not established |
| IR 76 | *internal status bits* | bits | yes — `0x2000da6a` | bit 0 set from an HMI handler; bits 2-3 fault-gated; meaning not established |
| IR 78 | — | — | **no** — constant 0 | |
| IR 79 | *BMS pack-group count / valid* | packed | yes — `0x2000da04` | low byte = (highest CAN pack index ÷ 4) + 1, min 1; bit 8 = set once enumerated |
| IR 80 | *battery type / brand echo* | packed | yes — `0x2000d726` | bits 0-1 = HR 0 bits 8-9, bits 2-6 = HR 0 bits 10-14, bits 8-9 = `0x2000db11` & 3, bits 10-11 = 1 |
| IR 114 | — | — | **no** — constant 0 | |
| IR 115-119 | SN[0..9] (mirror) | ASCII | yes — same RAM as HR 2-6 | the 10-byte serial number, 2 bytes per register, same packing as [HR 2-6](HR002_006-SN.md) |
| IR 139 | — | — | **no** — constant 0 | |

## Where the data comes from

- **IR 115-119** read **exactly the bytes HR 2-6 read** (`0x2000c85d..c866`, low byte
  = even SN index: IR 115 = SN[0] | SN[1]<<8 … IR 119 = SN[8] | SN[9]<<8). It is a
  read-only copy of the device serial number in the input space; boot value `0x5858`
  (`"XX"`) in our harness, like HR 2-6.
- **IR 80** is a packed word in the BMS/CAN struct (`0x2000d70c + 0x1a`, beside
  IR 96 `BatParallelNum` and IR 98 `BatCurrent_BMS`). `fn_FreedWON` (`0x080359dc`)
  rebuilds it whenever HR 0 (`0x2000c867`, not in the Modbus PDF; see [HR000_001](HR000_001-model-code.md)) changes. Our reading of
  HR 0 bits 8-9 / 10-14 as **Battery Type / Lithium Type** is a hypothesis: the
  harness default HR 0 = `0x9ac0` gives 2 / 6, and 6 is `Lux` in the 24-entry
  Lithium Type list ([`docs/34`](../../34-multi-battery-can.md) §2c). Not rendered.
  The regsweep already flags IR 80 as "factory fills, ours does not"
  ([scoreboard](regsweep-scoreboard.md)).
- **IR 79** (`0x2000da04`) is written by the CAN battery enumerator `sub_08022bc8`
  (and cleared by `sub_0802b328`). The per-pack getter `sub_080232b4` (IR 5000-5126)
  reads its low byte, so it is the number of 4-pack groups the per-pack bank exposes
  — see [`IR5000_5126`](IR5000_5126-perpack.md). Firmware-only reading.
- **IR 68** (`0x2000da68`): the UART4 task `sub_0803dd04` sets bit 0 when a valid
  frame arrives and clears it on timeout (the AFCI link — see
  [`IR140_152`](IR140_152-AFCI.md)); the UART4 meter code `sub_0803cd88` drives bits
  2, 3, 7, 9, 11, 15; `sub_080187ea` drives bit 13. A link/status word for the UART4
  peripherals; per-bit meaning not established.
- **IR 76** (`0x2000da6a`): bit 0 is set by the HMI handler at `0x0800ee90`; bits 2/3
  are set and cleared by `sub_0801affc` depending on fault bits `0x30008700` of the
  USART2 fault word. Meaning not established.

None of these appear on any Data-menu row, and the 12000XP manual does not mention
them (except the SN, Settings › Basic).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 68 | (blank in Modbus PDF) | UART4 peripheral status bits | — | — | — | no | low | no | low (served from `0x20009824`; no LCD field) | no | low (Modbus PDF only: served from u16 `0x20007374` raw; 6000XP manual silent) | firmware trace | no | no | no |
| IR 76 | (blank in Modbus PDF) | internal status bits | — | — | — | no | low | no | low (served from `0x20009828`; no LCD field) | no | low (Modbus PDF only: served from u16 `0x20007376` raw; 6000XP manual silent) | firmware trace | no | no | no |
| IR 78 | (blank in Modbus PDF) | not served (constant 0) | — | — | — | no | low | no | low (served from `0x2000982c`, `0x20009b3f`; no LCD field) | no | n/a (not served: constant 0 on ccaa-xx12xx) | firmware trace | no (user override: not on home; evidence alone: no) | no (user override: not on home; evidence alone: no, only a `trace18k.py` lead for icon VP `50AC`) | no |
| IR 79 | (blank in Modbus PDF) | BMS pack-group count (low byte) + valid (bit 8) | — | 1 | 0 | no | low | no | low (served from `0x2000005b`, `0x200096e4`; no LCD field) | no | low (Modbus PDF only: served from u16 `0x20007308` raw; 6000XP manual silent) | firmware trace | no | no | no |
| IR 80 | (blank in Modbus PDF) | battery type / lithium brand echo (packed) | — | — | — | no | low | no | low (served from `0x200088ed`, `0x20007767`, `0x20007768`, `0x20007769` …; no LCD field) | no | low (Modbus PDF only: served from u16 `0x2000705e` raw; 6000XP manual silent) | firmware trace | no (user override: not on home; evidence alone: no) | no (user override: not on home; evidence alone: no, only a `trace18k.py` lead for battery icon VP `5015`) | no |
| IR 114 | *Pload_home* (ours) | home-page load power on the 18kPV (no EPS term); not served on the 12000XP (constant 0) | W | 1 | 0 | no | low | yes | high (LCD home house-icon power VP `504D` = IR 114, emulated in every load branch; whole `W` on the [panel photo](provenance.md#18kpv-panel-photo) + 18kPV manual p.47: the home page shows load power. The label is the house icon, not text; the Modbus PDF leaves IR 114 blank. Was low) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | no | yes (house W, VP `504D`) | no |
| IR 115-119 | (blank in Modbus PDF) | SN[0..9] mirror of HR 2-6 | ASCII | — | — | yes | high (HMI `SN:` Settings › Basic, rendered from the same RAM + 12000XP manual p.59; Modbus PDF blank) | yes | high (LCD `SN:` status bar and Device Info `Serial number`, 10 chars, same RAM as HR 2-6 + 18kPV manual p.52 figure; Modbus PDF blank) | no | high (LCD trace: home screen, area 1 information page (Up/Down) `Sn-` shows these bytes (the HR 2-6 RAM) as the serial number; not marked traced: the Modbus PDF leaves the rows unnamed; served from bytes `0x200063ad`…`0x200063b6`, the same RAM as HR 2-6 (firmware trace), and 6000XP manual p.37 LCD area 1 cycles the inverter serial number; `tools/seg6k.py`) | HMI trace | no | no | yes (manual only, untraced: p.37 LCD area 1, serial number) |
| IR 139 | (blank in Modbus PDF) | not served (constant 0) | — | — | — | no | low | no | low (served from `0x2000983c`; no LCD field) | no | n/a (not served: constant 0 on ccaa-xx12xx) | firmware trace | no | no | no |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| IR 68 | Status bits for the 12000XP's UART4 peripherals: bit 0 is set while AFCI frames arrive and cleared on timeout; other bits come from the UART4 meter code. Per-bit meaning not established; 18kPV and 6000XP serve RAM, not traced. | — (silent) |
| IR 76 | Internal status bits (12000XP: bit 0 set from an HMI handler, bits 2-3 follow fault bits). Meaning not established. | — (silent) |
| IR 78 | Not served on the 12000XP or 6000XP (constant 0); the 18kPV serves RAM whose meaning isn't traced. | — (silent) |
| IR 79 | BMS pack-group count (12000XP firmware): low byte = highest CAN pack index ÷ 4, plus 1 (minimum 1), i.e. how many 4-pack groups the per-pack bank IR 5000+ exposes; bit 8 set once packs are enumerated. Not traced on the 18kPV or 6000XP. | — (silent) |
| IR 80 | Packed echo of HR 0 bits (12000XP firmware): bits 0-1 = HR 0 bits 8-9, bits 2-6 = HR 0 bits 10-14, plus two more fields. Reading those HR 0 bits as battery type and lithium brand is a hypothesis, not traced. | — (silent) |
| IR 114 Pload_home (ours) | 18kPV: the home page's load power in whole W (without the EPS term). Not served on the 12000XP or 6000XP (constant 0). | — (silent) |
| IR 115-119 | Read-only copy of the 10-character inverter serial number, the same bytes as HR 2-6: 2 ASCII characters per register, low byte first (IR 115 = SN[0] \| SN[1]<<8 … IR 119 = SN[8] \| SN[9]<<8). | agrees (it names the serial number only) |
| IR 139 | Not served on the 12000XP or 6000XP (constant 0); the 18kPV serves RAM whose meaning isn't traced. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| IR 68 | name / meaning | blank row (Modbus PDF p.10) | no Data row | — | low (firmware-only; bit 0 = UART4 frame OK) |
| IR 76 | name / meaning | blank row (Modbus PDF p.10) | no Data row | — | low |
| IR 78, 114, 139 | served? | blank rows (Modbus PDF p.10, p.11, p.12) | — | — | low — reads constant 0 on ceaa-07xx (`reads=[]`) |
| IR 79 | name / packing | blank (Modbus PDF p.10) | no Data row | — | low (firmware: `(n÷4)+1` low byte, bit 8 flag) |
| IR 80 | name / packing | blank (Modbus PDF p.10; the extracted text skips "80") | no Data row | Battery Type / Lithium Type are settings (Settings › Common in the 12000XP manual), not shown as a value | low (packing is firmware-proven; the Battery-Type/Lithium-Type meaning of HR 0 bits is unproven) |
| IR 115-119 | name | blank rows (Modbus PDF p.11) | `SN:` Settings › Basic, **rendered** from the same bytes the getter serves (below) | `SN:` inverter serial number, Basic tab (12000XP manual p.59, Fig 14.29) | high (HMI + 12000XP manual; the Modbus PDF leaves these rows blank and names the SN only at HR 2-6, Modbus PDF p.13). Was medium |
|  | encoding | — | the 10 rendered characters are the 10 bytes IR 115-119 serve, in order | — | high: 2 ASCII bytes per register, low byte first, as HR 2-6 (seed-and-read proven, below) |

### Trace evidence

- **Modbus end:** `sub_0801deec` case 68 `ldrh [0x2000da68]`; case 76 `[0x2000da6a]`;
  case 79 `[0x2000da04]`; case 80 `[0x2000d70c+0x1a]`; cases 115-119 combine byte pairs
  `0x2000c85d/5e … c865/66` exactly as the HR getter does for HR 2-6
  (`tools/reg_ram_trace.py ir 0 160` vs `… hr 0 256`). Cases 78, 114, 139 read no RAM.
- **IR 80 writer:** `fn_FreedWON` `0x08035af0-0x08035b22`: `bfi` HR0>>10 (5 bits) at
  bit 2, HR0>>8 (2 bits) at bit 0, `[0x2000db11]` (2 bits) at bit 8, constant 1 at
  bit 10.
- **IR 79 writer:** `sub_08022bc8` `0x08022c5e-0x08022c96`: if `[0x2000db28] < 4` low
  byte = 1, else `([0x2000db28] >> 2) + 1`; then `|= 0x100`.
- **IR 115-119 render + read (re-rating pass):** seeded `0x2000c85d..c866 = "AB12345678"`. Settings › Basic (keys `PA11,PC9,PA11,PC9`) showed `SN: AB12345678`, and the IR getter, called with the same seed, returned IR 115-119 = `0x4241 0x3231 0x3433 0x3635 0x3837` (`AB`, `12`, `34`, `56`, `78`, low byte first).
- No render or black-box test for the others (IR 68, 76, 79, 80). None appears on a Data row (`tools/hmi_data_trace.py`), and the 12000XP manual doesn't describe them.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 68 140`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

IR 78, 114 and 139 are **served** on the 18kPV (u16 `0x2000982c`, u32 `0x200098c0`, u32 `0x2000983c`), unlike the 12000XP where they read 0. IR 78 and 139 reach no proven LCD field. **IR 114 is the LCD home page's load power** (the house icon, VP `504D`; emulated, 2026-12). It is a load power without the EPS term, which IR 170 uses while AC couple is enabled. It includes the GEN-port power on generator input or while AC coupling is engaged. See [IR 153-235 › Load power on the 18kPV](IR153_235-beyond-spec.md#load-power-on-the-18kpv-ir-170-ir-114--static-trace). IR 78 and IR 139 stay open.
IR 115-119 are the serial number: bytes `0x200088f0…f9`, shown as a 10-character text variable (VP `5146`-`514A`) in every status bar (`SN:`) and on Settings › Device Info (p24) `Serial number`. The 18kPV manual's Device Info figure (18kPV manual p.52) shows that `Serial number` field, and the text says the inverter information there is read-only. LCD + manual agree, so it's high. The Modbus PDF leaves IR 115-119 blank, so it can't be very high.

The others stay low on the 18kPV. No DWIN filler reads their RAM (`tools/dwin_vp_trace.py`, 50xx and 51xx blocks), and the 18kPV manual has nothing on them.

### Terminology / discrepancies

- The `registers.md` index lists all of these as `rsvd`. On the 12000XP, IR 68, 76,
  79, 80, 115-119 are **served with live data** (not reserved in practice); IR 78, 114,
  139 are truly constant 0. Downstream maps should keep the non-SN ones internal /
  diagnostic until their meaning is proven.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- No test yet of their meaning.
- **Whole-surface parity (T23):** all are read and diffed by
  [`test_regsweep.py`](../../../tests/test_regsweep.py) (IR 0-159); IR 80 is in the
  `known-diff:ours-unpopulated` bucket ([`regsweep_expected.py`](../../../tests/regsweep_expected.py)).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 68 | (blank in Modbus PDF) | u16 `0x20007374` raw | — | silent |
| IR 76 | (blank in Modbus PDF) | u16 `0x20007376` raw | — | silent |
| IR 78 | (blank in Modbus PDF) | not served (constant, no RAM read) | — | silent |
| IR 79 | (blank in Modbus PDF) | u16 `0x20007308` raw | — | silent |
| IR 80 | (blank in Modbus PDF) | u16 `0x2000705e` raw | — | silent |
| IR 114 | *Pload_home* (ours) | not served (constant, no RAM read) | — | silent |
| IR 115-119 | (blank in Modbus PDF) | `0x200063ad`…`0x200063b6` (10 addresses) (all registers live) | — | see the confidence cell |
| IR 139 | (blank in Modbus PDF) | not served (constant, no RAM read) | — | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| IR 115-119 | (blank in Modbus PDF) | home screen, area 1 information page (Up/Down) `Sn-` shows these bytes (the HR 2-6 RAM) as the serial number; not marked traced: the Modbus PDF leaves the rows unnamed |
