# IR 113 — ParallelInfo

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| field | bits | note |
|---|---|---|
| MasterOrSlave | 0-1 | PDF: 1 master, 2 slave. **12000XP:** `SetSystemType` (HR 112, `& 3`) when the bank role byte = 1 (master), else 2 — see below |
| SingleOrThreePhase | 2-3 | PDF: 1 R, 2 S, 3 T (HMI shows U / V / W phase) |
| ParallelNum | 8-15 | number of parallel machines (PDF prints "8-16"; it is the high byte) |

*(Reserved bits 4-7: not written by the packer; they keep whatever the low byte held, 0 from boot.)*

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

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 113 b0-1 | MasterOrSlave | parallel role (1 master, 2 slave; 12000XP master reports HR 112 value) | enum | 1 | 0 | no | conflict | no | low (served from `0x200089e0`, `0x20009af5`, `0x20009af8`; no LCD field) | firmware trace |
| IR 113 b2-3 | SingleOrThreePhase | parallel phase (1 R/U, 2 S/V, 3 T/W) | enum | 1 | 0 | yes | high | no | low (served from `0x200089e0`, `0x20009af5`, `0x20009af8`; no LCD field) | HMI trace |
| IR 113 b8-15 | ParallelNum | number of parallel inverters | count | 1 | 0 | yes | very high | no | low (served from `0x200089e0`, `0x20009af5`, `0x20009af8`; no LCD field) | HMI trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| MasterOrSlave (b0-1) | name | `MasterOrSlave` (protocol p.11) | Data › Parallel `Parallel Role:` renders the **bank byte** `BANK+0xdc` (1 `Master`, 2 `Slave`), not the register's packed value | `Parallel Role` master/slave (p.51, Fig 14.12) | medium (name) |
|  | values | 1 master, 2 slave | register: role byte 1 → HR 112 `SetSystemType` & 3 (0/1/3; 2 is not settable), any other role byte → 2. The HMI role text and the register therefore agree only for slaves (2) and for a master configured as HR 112 = 1 | master / slave | conflict |
| SingleOrThreePhase (b2-3) | name | `SingleOrThreePhase` "Phase 1:R 2:S 3:T" (protocol p.11) | `Parallel Phase:` Data › Parallel, same byte `BANK+0xdd` | `Parallel Phase` U, V or W for three-phase (p.51) | high |
|  | values | 1 R, 2 S, 3 T | rendered: 1 → `U phase`, 2 → `V phase`, 3 → `W phase` (HMI-proven) | U / V / W | high (PDF R/S/T ≙ HMI U/V/W) |
| ParallelNum (b8-15) | name | `ParallelNum` 1-255 (protocol p.11) | `Parallel Num:` Data › Parallel, same byte `BANK+0xde` | `Parallel Num` number of parallel inverters (p.51) | very high |
|  | unit / range | count, 1-255; bits printed "8~16" | plain integer (`5`, `3`, `0` rendered) | count | high (bit range: PDF typo, it is bits 8-15) |

**Related HMI rows with no IR 113 bits** (Data › Parallel, filler `sub_0800e50c`):
`Parallel Type` is derived from `0x2000d0e4+0xa2` (1 → `Single phase`, other non-zero → `Three phase`); `Parallel Addr` is `BANK+0xdf`; the `Status:` row shows `Single` when `+0xa2 = 0`, `New` when `+0xa2 ≠ 0` but the role byte is not 1/2 — in both cases the other rows are hidden. None of these is served by IR 113.

### Trace evidence

- **Modbus end:** `sub_0801deec` case 113 `ldrh [0x2000d0e4]` raw (`reg_ram_trace.py` probe `0x1234 → 0x1234`). Packer `sub_0801a448`: `bfi bits0-1 ← (bank[0xdc]==1 ? byte[c85c+0x1b] : 2)`, `bfi bits2-3 ← bank[0xdd]`, then `low byte | bank[0xde] << 8`. `0x2000c85c+0x1b` is HR 112 SetSystemType in `include/inv/settings_map.h`.
- **HMI end:** `sub_0800e50c` copies `BANK+0xdc` → `Parallel Role` (fmt 17), `+0xdd` → `Parallel Phase` (fmt 19), `+0xde` → `Parallel Num`, `+0xdf` → `Parallel Addr` (fmt 9), and derives `Parallel Type` (fmt 18) and `Status` (fmt 16) from `0x2000d0e4+0xa2`.
- **Render check** (`/home/user/trace/ir-ups/run2.py`, `run3.py`; seeds re-applied on filler entry): `a2=1, dc=1, dd=1, de=5, df=7` → `Master / Single phase / U phase / 5 / 7`; `a2=2, dc=2, dd=2, de=3, df=2` → `Slave / Three phase / V phase / 3 / 2`; `a2=3, dc=1, dd=3, de=0` → `Master / Three phase / W phase / 0 / 0`; `a2=1, dc=0` → `Status: New`; `a2=0` → `Status: Single` (the default screen).
- Not rendered/proven: what the safety CPU / DSP actually sends in `BANK+0xdc…0xdf` on a standalone or paralleled unit (no live capture).

### Terminology / discrepancies

- PDF phase letters R/S/T vs HMI/manual U/V/W — same three legs.
- **Conflict (unresolved):** for bits 0-1 the PDF promises 1/2 (master/slave), but the 12000XP register carries the HR 112 system type when master (so 3 = three-phase master, 0 = master with no parallel configured) and reports 2 for every non-master role byte, **including role 0** — a standalone unit whose bank role byte is 0 would read "slave". Consumers should decode bits 0-1 as: 2 → not master; 1/3 → master (single/three-phase); 0 → master, non-parallel. Whether a standalone unit's bank role is 0 or 1 is not known (no capture).
- "SingleOrThreePhase" is a misnomer in the PDF: the field is the leg (phase) assignment, not single-vs-three-phase (that is the HMI's separate `Parallel Type`).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

_No automated test exercises this register yet — a focused test is welcome._
