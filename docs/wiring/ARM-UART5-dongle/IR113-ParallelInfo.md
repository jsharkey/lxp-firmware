# IR 113 — ParallelInfo

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| field | bits | note |
|---|---|---|
| MasterOrSlave | 0-1 | Modbus PDF: 1 master, 2 slave. **12000XP:** `SetSystemType` (HR 112, `& 3`) when the bank role byte = 1 (master), else 2 — see below |
| SingleOrThreePhase | 2-3 | Modbus PDF: 1 R, 2 S, 3 T (HMI/LCD and both manuals: U / V / W phase) |
| ParallelNum | 8-15 | number of parallel machines (Modbus PDF prints "8-16"; it is the high byte) |

*(Reserved bits 4-7: on the 12000XP not written by the packer; they keep whatever the low byte held, 0 from boot. On the 18kPV bits 4-5 carry settings bits — see [18kPV](#18kpv).)*

## Where the data comes from

Parallel-system role/topology the ARM reports. Mirrors the parallel settings
written on the holding side ([`HR112-SetSystemType`](HR112-SetSystemType.md),
[`HR113-SetComposedPhase`](HR113-SetComposedPhase.md)). **Note the
space split:** IR 113 (this status) ≠ HR 113 (SetComposedPhase).

**Traced (ceaa-07xx):** the getter serves the u16 at `0x2000d0e4` (state struct
`+0`), packed each cycle by `sub_0801a448` (called from the classifier
`sub_0801a678`) from the USART2 bank parallel bytes written by the bank parser
`sub_08025ab8`:

| bits | source | note |
|---|---|---|
| 0-1 | `BANK+0xdc == 1` ? `HR112 SetSystemType & 3` (settings `0x2000c85c+0x1b`) : `2` | so a master reports its configured system type (1 single-phase / 3 three-phase master, 0 if HR 112 = 0), and **any other role byte — including 0 — reports 2 ("slave")** |
| 2-3 | `BANK+0xdd` (2 bits) | the HMI `Parallel Phase` byte |
| 8-15 | `BANK+0xde` | the HMI `Parallel Num` byte |

(The previous "Open: getter source not individually traced" is resolved by this.)

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (12000XP); FAAB-1Bxx (18kPV, see [18kPV](#18kpv)).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 113 b0-1 | MasterOrSlave | parallel role (1 master, 2 slave; 12000XP master reports HR 112 value) | enum | 1 | 0 | no | conflict (values: register carries HR 112 SetSystemType when master and 2 for any other role byte; HMI `Parallel Role` renders the bank byte, not the register) | yes | very high (LCD home `Role` P/S from the same settings bit + 18kPV manual p.30 figure and text P = master / S = slave + Modbus PDF p.11 1/2) | no | medium (LCD trace: home screen, area 1 information page (Up/Down) parallel info shows `H` or `S` from bank B `0x20006b34` (1 host, 2 slave), but the packer at `0x08013440` stores HR 112's value for a host and 2 for a slave, so the field isn't a copy of what is shown; 6000XP manual p.27: the home page's area 1 reads `1P-H` (host) or `1P-S` (slave) in a parallel system; served from u16 `0x20006b38` raw; `tools/seg6k.py`) | HMI trace | no | yes (parallel box `Role`) | yes (manual only, untraced: p.37 LCD area 1 (parallel info, p.27), host/slave) |
| IR 113 b2-3 | SingleOrThreePhase | parallel phase (1 R/U, 2 S/V, 3 T/W) | enum | 1 | 0 | yes | high (HMI `Parallel Phase` U/V/W rendered + 12000XP manual p.51 U/V/W; numeric codes from HMI + Modbus PDF) | yes | very high (LCD home `Phase` digit, same RAM + 18kPV manual p.30 figure and text 1 U / 2 V / 3 W + Modbus PDF p.11 1 R / 2 S / 3 T) | yes | high (LCD trace: home screen, area 1 information page (Up/Down) parallel info (`0x0800db92`) shows `SINGLE`, or `1P`/`3P` + `H`/`S` + phase + count; the phase (`P1`-`P3`) from bank B `0x20006b35` is the byte the packer at `0x08013440` copies into this field. Seeding mode 1, host, phase 2, count 3 shows `1P-HP2 3` and IR 113 reads `0x0308`. One hop: the seed is the shared source byte, not IR 113's RAM; 6000XP manual p.27: area 1's parallel info shows the phase `P1` (also setting 21, p.46: P1-P3); served from u16 `0x20006b38` raw; `tools/seg6k.py`) | HMI trace | no | yes (parallel box `Phase`) | yes (manual only, untraced: p.37 LCD area 1 (parallel info, p.27), phase) |
| IR 113 b8-15 | ParallelNum | number of parallel inverters | count | 1 | 0 | yes | very high (HMI `Parallel Num` + 12000XP manual p.51 + Modbus PDF p.11) | yes | very high (LCD home `Pnum`, same RAM + 18kPV manual p.30 figure and text + Modbus PDF p.11) | yes | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' state classifier give the same served value in 300/300 runs, non-zero in 300 (`tools/parity6k.py classify`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: high (LCD trace: home screen, area 1 information page (Up/Down) parallel info (`0x0800db92`) shows `SINGLE`, or `1P`/`3P` + `H`/`S` + phase + count; the count from bank B `0x20006b36` is the byte the packer at `0x08013440` copies into this field. Seeding mode 1, host, phase 2, count 3 shows `1P-HP2 3` and IR 113 reads `0x0308`. One hop: the seed is the shared source byte, not IR 113's RAM; 6000XP manual p.27: area 1's parallel info ends with the number of inverters in parallel; served from u16 `0x20006b38` raw; `tools/seg6k.py`) | HMI trace | no | yes (parallel box `Pnum`) | yes (manual only, untraced: p.37 LCD area 1 (parallel info, p.27), count) |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 113 b0-1 MasterOrSlave | Modbus PDF p.11 | `MasterOrSlave` | parallel role: 1 master, 2 slave |
|  | 12000XP HMI | `Parallel Role:` Data › Parallel | `Master` / `Slave`, from the bank role byte (not the register's packed bits) |
|  | 12000XP manual p.51 (Fig 14.12) | `Parallel Role` | the unit's role in a parallel system |
|  | 18kPV LCD | `Role :` home page parallel box (p8) | `P` or `S` (also `N` / `D`, undocumented) |
|  | 18kPV manual p.30 | `Role` (Parallel Information Display) | P = master, S = slave |
|  | 6000XP LCD | home, area 1 info page | `H` (host) or `S` (slave) in `1P-H…` / `1P-S…` |
|  | 6000XP manual p.27 | `1P-H:P1: 1` / `1P-S:P1: …` | how to check host vs slave on the home display |
|  | Lux LXP-LB-US 12K manual PDF page 31 (18kPV) | `Role` | P primary / S subordinate |
| IR 113 b2-3 SingleOrThreePhase | Modbus PDF p.11 | `SingleOrThreePhase` | phase 1 R, 2 S, 3 T |
|  | 12000XP HMI | `Parallel Phase:` Data › Parallel | `U phase` / `V phase` / `W phase` for 1/2/3 |
|  | 12000XP manual p.51 (Fig 14.12) | `Parallel Phase` | the leg (U, V or W) in a three-phase system |
|  | 18kPV LCD | `Phase :` home page parallel box (p8) | digit 1-3 |
|  | 18kPV manual p.30 | `Phase` | 1 U, 2 V, 3 W |
|  | 6000XP LCD | home, area 1 info page | `P1`-`P3` |
|  | 6000XP manual p.27 (also p.46 setting 21) | `P1` / `Parallel Phase` | the phase the unit is assigned to |
|  | Lux LXP-LB-US 12K manual PDF page 31 (18kPV) | `Phaes` | 1-3 = R/S/T phase |
| IR 113 b8-15 ParallelNum | Modbus PDF p.11 | `ParallelNum` | number of parallel machines, 1-255 (bits printed "8~16") |
|  | 12000XP HMI | `Parallel Num:` Data › Parallel | plain count |
|  | 12000XP manual p.51 | `Parallel Num` | number of inverters in parallel |
|  | 18kPV LCD | `Pnum :` home page parallel box (p8) | 2-digit count |
|  | 18kPV manual p.30 | `Pnum` | 01-10, number of parallel units |
|  | 6000XP LCD | home, area 1 info page | trailing count in `1P-HP2 3` |
|  | 6000XP manual p.27 | `1P-S:P1: "X"` | X = inverters in parallel |
|  | Lux LXP-LB-US 12K manual PDF page 31 (18kPV); Lux SNA-US 12K manual PDF page 34 (12000XP) | `Pnum`; `Parallel` page | number of parallel units |
|  | Monitor Center Overview | — | silent (it covers the HR 112 `Set System Type` setting, not this status) |

| field | description | vs Monitor Center |
|---|---|---|
| IR 113 b0-1 MasterOrSlave | Parallel role status. 18kPV: 1 master / 2 slave from the configured role. 12000XP and 6000XP: a master reports its HR 112 system type (0, 1 or 3) and any other role reports 2, so decode 2 as "not master". What a standalone unit's peer sends is not traced. | — (silent) |
| IR 113 b2-3 SingleOrThreePhase | The leg this unit is assigned to in a parallel system: 1 = U (R), 2 = V (S), 3 = W (T). Despite the name it isn't single-vs-three-phase. | — (silent) |
| IR 113 b8-15 ParallelNum | Number of inverters in the parallel system, a plain count in the high byte (bits 8-15). The 18kPV manual allows 1-10 units, the 6000XP up to 16. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| MasterOrSlave (b0-1) | name | `MasterOrSlave` (Modbus PDF p.11) | Data › Parallel `Parallel Role:` renders the **bank byte** `BANK+0xdc` (1 `Master`, 2 `Slave`), not the register's packed value | `Parallel Role` master/slave (12000XP manual p.51, Fig 14.12) | medium (name: HMI + 12000XP manual agree on a role field, but the HMI row does not show the register's value) |
|  | values | 1 master, 2 slave | register: role byte 1 → HR 112 `SetSystemType` & 3 (0/1/3; 2 is not settable), any other role byte → 2. The HMI role text and the register therefore agree only for slaves (2) and for a master configured as HR 112 = 1 | master / slave | conflict |
| SingleOrThreePhase (b2-3) | name | `SingleOrThreePhase` "Phase 1:R 2:S 3:T" (Modbus PDF p.11) | `Parallel Phase:` Data › Parallel, same byte `BANK+0xdd` | `Parallel Phase` U, V or W for three-phase (12000XP manual p.51, Fig 14.12) | very high (HMI + 12000XP manual + Modbus PDF; R/S/T vs U/V/W is wording) |
|  | values | 1 R, 2 S, 3 T | rendered: 1 → `U phase`, 2 → `V phase`, 3 → `W phase` (HMI-proven) | U / V / W (letters only, no numeric codes) | high (the letters agree on HMI + 12000XP manual; the 1/2/3 codes are HMI + Modbus PDF only) |
| ParallelNum (b8-15) | name | `ParallelNum` 1-255 (Modbus PDF p.11) | `Parallel Num:` Data › Parallel, same byte `BANK+0xde` | `Parallel Num` number of parallel inverters (12000XP manual p.51) | very high |
|  | unit / range | count, 1-255; bits printed "8~16" | plain integer (`5`, `3`, `0` rendered) | count | high (bit range: Modbus PDF typo, it is bits 8-15) |

**Related HMI rows with no IR 113 bits** (Data › Parallel, filler `sub_0800e50c`):
`Parallel Type` is derived from `0x2000d0e4+0xa2` (1 → `Single phase`, other non-zero → `Three phase`); `Parallel Addr` is `BANK+0xdf`; the `Status:` row shows `Single` when `+0xa2 = 0`, `New` when `+0xa2 ≠ 0` but the role byte is not 1/2 — in both cases the other rows are hidden. None of these is served by IR 113.

**Why bits 0-1 stay a 12000XP conflict:** the 12000XP manual and the HMI agree on a
master/slave role, but the HMI's `Parallel Role` row reads the bank byte, while the
register packs a different value from it (HR 112 for a master, 2 otherwise). No
screen renders the register's own bits 0-1, so the HMI cannot back the Modbus PDF's
1/2 meaning, and the firmware shows it does not hold for a master.

### Trace evidence

- **Modbus end:** `sub_0801deec` case 113 `ldrh [0x2000d0e4]` raw (`reg_ram_trace.py` probe `0x1234 → 0x1234`). Packer `sub_0801a448`: `bfi bits0-1 ← (bank[0xdc]==1 ? byte[c85c+0x1b] : 2)`, `bfi bits2-3 ← bank[0xdd]`, then `low byte | bank[0xde] << 8`. `0x2000c85c+0x1b` is HR 112 SetSystemType in `include/inv/settings_map.h`.
- **HMI end:** `sub_0800e50c` copies `BANK+0xdc` → `Parallel Role` (fmt 17), `+0xdd` → `Parallel Phase` (fmt 19), `+0xde` → `Parallel Num`, `+0xdf` → `Parallel Addr` (fmt 9), and derives `Parallel Type` (fmt 18) and `Status` (fmt 16) from `0x2000d0e4+0xa2`.
- **Render check** (`/home/user/trace/ir-ups/run2.py`, `run3.py`; seeds re-applied on filler entry): `a2=1, dc=1, dd=1, de=5, df=7` → `Master / Single phase / U phase / 5 / 7`; `a2=2, dc=2, dd=2, de=3, df=2` → `Slave / Three phase / V phase / 3 / 2`; `a2=3, dc=1, dd=3, de=0` → `Master / Three phase / W phase / 0 / 0`; `a2=1, dc=0` → `Status: New`; `a2=0` → `Status: Single` (the default screen).
- **Wire source (docs/52, dynamic):** the four bank bytes come from USART2 **tag 7** (`sub_08025ab8`, selector `frame[+0x14] = 7`): `frame[+0x22]` → `+0xdc` role, `frame[+0x23]` bits 0-2 → `+0xdd` phase and bits 3-7 → `+0xdf` address, `frame[+0x24]` → `+0xde` count. The same record carries the relayed battery image (`0x2000d7c4`, see [`IR081_106`](IR081_106-BMS.md)). Feeding tag 7 through the real RX ISR with role 2 / phase 2 / num 3 reads IR 113 = `0x030A`. With role 1 and HR 112 = 1 it reads `0x0309`, and with role 1 and HR 112 = 0 it would read `0x0308` by the packer rule (not run) ([`tools/parallel_probe.py`](../../../tools/parallel_probe.py) `roles`).
- **Role does not gate the dongle:** no Modbus getter or writer reads `+0xdc`. On a slave every register is still served and writable ([docs/52](../../52-parallel-operation.md) §2).
- Still not proven: what the peer actually sends in tag 7 on a standalone or paralleled unit (no live capture), and which MCU fills it.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 113 114` (hop 1), plus a seeded serializer + filler run (below); method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

**New this pass: IR 113 is traced on the 18kPV** to the home page's parallel-information
box (page 8, the three text rows `Pnum :` / `Role :` / `Phase :`). The labels are text VPs
`7004` / `7007` / `700A`, whose initial text is in the LCD's `22_*` VP-memory file rather than
painted in the page image. `trace18k.py` lists no VP for IR 113, because the role field is a
derived character. So the link was proven by seeding each source byte and running the IR
serializer `sub_0803c170` and the shadow filler `sub_08033d4c` on the same state:

| bits | source RAM (hop 1) | VP (hop 2) | LCD (hop 3), home page (p8) |
|---|---|---|---|
| 8-15 ParallelNum | byte `0x20009af8` (raw) | `50A6` high byte, the same byte | `Pnum :` u8 2.0 digits @520,341 |
| 2-3 SingleOrThreePhase | byte `0x20009af5` & 3 | `50A6` low byte, the whole byte | `Phase :` u8 1.0 digits @520,398 |
| 0-1 MasterOrSlave | settings byte `0x200089e0` bit 5 (set → 2, clear → 1) | `50A8` text: `S` when that bit is set, `P` when clear (while the parallel-state byte `0x20009afa` is 1, 2 or ≥ 4) | `Role :` text @520,369 |
| 4-5 (Modbus PDF: reserved) | `0x200089e0` bits 6-7 | — | — |

- **Seeded proof:** `0x20009af8` = 1, 2, 3, 5 → IR 113 high byte and VP `50A6` high byte both
  carry the seeded value. `0x20009af5` = 1, 2, 3 → IR 113 bits 2-3 = 1, 2, 3 and VP `50A6` low
  byte = 1, 2, 3 (5 → bits 2-3 = 1 but VP = 5: the register masks to 2 bits, the LCD shows the
  whole byte). `0x200089e0` bits 5-7 swept 0-7 against `0x20009afa` = 0-4: IR 113 bits 0-1 = 2
  exactly when bit 5 is set, and the `Role` text is `S` in the same cases and `P` otherwise,
  except `0x20009afa` = 0 → `N` and = 3 → `D` (the register still reports 1/2 then).
- `0x200089e0` is the settings byte the 18kPV serves in HR 112 and HR 113 (see
  [`HR112-SetSystemType`](HR112-SetSystemType.md)). So, as on the 12000XP, the role bits come
  from the configured role, but the 18kPV maps it straight to the Modbus PDF's 1 master / 2 slave.
- **18kPV manual:** the "Parallel Information Display" (18kPV manual p.30) is a picture of the
  same home page with the same box (`Pnum : 02`, `Role : P`, `Phase : 1`), and its text gives
  `Pnum` 01-10 = number of parallel units, `Role` P = master / S = slave, `Phase` 1 = U, 2 = V,
  3 = W. The Advanced settings page sets the role ("1 phase master" by default) and the phase
  (18kPV manual p.51).
- **Ratings:** each field is LCD-traced (same RAM, label matches) and agrees with the 18kPV
  manual and the Modbus PDF on meaning and values → **very high** for all three.
  - ParallelNum's range differs only in its limit: the 18kPV manual says 1-10 units, the Modbus PDF 1-255.
  - MasterOrSlave keeps one caveat. The LCD prints `N` or `D` instead of a role when the
    parallel-state byte `0x20009afa` is 0 or 3, while the register still reports 1 or 2.
    What `N` and `D` stand for is not documented.
- **Bits 4-5 are not reserved on the 18kPV:** they carry `0x200089e0` bits 6-7 (a seed of
  `0x40` gives IR 113 = `0x11`, `0x80` gives `0x21`). Their meaning was not established;
  decode only bits 0-3 and 8-15.

### Terminology / discrepancies

- Modbus PDF phase letters R/S/T vs HMI/LCD and both manuals U/V/W — same three legs.
- 18kPV LCD and manual `Role` P/S vs Modbus PDF master/slave vs 12000XP HMI `Master`/`Slave` — same meaning.
- **12000XP conflict (unresolved):** for bits 0-1 the Modbus PDF promises 1/2 (master/slave), but the 12000XP register carries the HR 112 system type when master (so 3 = three-phase master, 0 = master with no parallel configured) and reports 2 for every non-master role byte, **including role 0** — a standalone unit whose bank role byte is 0 would read "slave". Consumers should decode bits 0-1 as: 2 → not master; 1/3 → master (single/three-phase); 0 → master, non-parallel. Whether a standalone unit's bank role is 0 or 1 is not known (no capture). The 18kPV does not have this quirk.
- "SingleOrThreePhase" is a misnomer in the Modbus PDF: the field is the leg (phase) assignment, not single-vs-three-phase (that is the 12000XP HMI's separate `Parallel Type`).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

_No automated test exercises this register yet — a focused test is welcome._ The emulator probe [`tools/parallel_probe.py`](../../../tools/parallel_probe.py) (`roles`) exercises it through the USART2 wire, but it is a script, not an asserted test.

- **Role source:** the tag-7 role/phase/address/count bytes are built by the DSP's tag builder (`CEAA-xx09` `FUN_00092110`, from the DSP's CAN role state `b426`: 1 master, 2 slave). Static, DSP decompilation; see [docs/52](../../52-parallel-operation.md) §5.1.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 113 b0-1 | MasterOrSlave | u16 `0x20006b38` raw | — | p.27: the home page's area 1 reads `1P-H` (host) or `1P-S` (slave) in a parallel system |
| IR 113 b2-3 | SingleOrThreePhase | u16 `0x20006b38` raw | — | p.27: area 1's parallel info shows the phase `P1` (also setting 21, p.46: P1-P3) |
| IR 113 b8-15 | ParallelNum | u16 `0x20006b38` raw | — | p.27: area 1's parallel info ends with the number of inverters in parallel |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| IR 113 b0-1 | MasterOrSlave | home screen, area 1 information page (Up/Down) parallel info shows `H` or `S` from bank B `0x20006b34` (1 host, 2 slave), but the packer at `0x08013440` stores HR 112's value for a host and 2 for a slave, so the field isn't a copy of what is shown |
| IR 113 b2-3 | SingleOrThreePhase | home screen, area 1 information page (Up/Down) parallel info (`0x0800db92`) shows `SINGLE`, or `1P`/`3P` + `H`/`S` + phase + count; the phase (`P1`-`P3`) from bank B `0x20006b35` is the byte the packer at `0x08013440` copies into this field. Seeding mode 1, host, phase 2, count 3 shows `1P-HP2 3` and IR 113 reads `0x0308`. One hop: the seed is the shared source byte, not IR 113's RAM |
| IR 113 b8-15 | ParallelNum | home screen, area 1 information page (Up/Down) parallel info (`0x0800db92`) shows `SINGLE`, or `1P`/`3P` + `H`/`S` + phase + count; the count from bank B `0x20006b36` is the byte the packer at `0x08013440` copies into this field. Seeding mode 1, host, phase 2, count 3 shows `1P-HP2 3` and IR 113 reads `0x0308`. One hop: the seed is the shared source byte, not IR 113's RAM |
