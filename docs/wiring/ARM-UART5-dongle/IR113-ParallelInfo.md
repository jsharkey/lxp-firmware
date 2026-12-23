# IR 113 — ParallelInfo

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 113 b0-1 | MasterOrSlave | Parallel role | This unit's role in a parallel system. **12000XP:** 0 = master, no parallel system; 1 = master, single-phase system; 2 = not master; 3 = master, three-phase system. A master sends its HR 112 setting. **18kPV:** 1 = master; 2 = slave. **6000XP:** 0 = master, no parallel system; 1 = master, single-phase system; 2 = not master; 3 = master, three-phase system. A master sends its HR 112 setting. **XR 60:** 1 = master or single unit; 2 = slave. 2 when the system type (HR 112) is 2, otherwise 1. | HMI trace |
| IR 113 b2-3 | SingleOrThreePhase | Parallel phase | The leg this unit is assigned to in a parallel system. The Modbus PDF's name is misleading: it doesn't tell single from three phase. 1 = U or R; 2 = V or S; 3 = W or T. | HMI trace |
| IR 113 b8-15 | ParallelNum | Units in parallel | How many inverters are in the parallel system. **18kPV:** The manual allows up to 10 units. **6000XP:** The manual allows up to 16 units. **XR 60:** 1 to 16: this unit plus the others it hears. | HMI trace |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 113 there is [the high word of an AC-couple energy total](GB-IR042_119-energy.md).
- **Decode bits 0-1 per model:**

  | value | 18kPV | 12000XP, 6000XP |
  |---|---|---|
  | 0 | not reported | master, HR 112 = 0 (no parallel configured) |
  | 1 | master | master, single-phase system |
  | 2 | slave | **not master**, whatever the actual role is |
  | 3 | not reported | master, three-phase system |

- **Bits 2-3 are the leg this unit is assigned to** (1 = U/R, 2 = V/S, 3 = W/T). `SingleOrThreePhase` is a misnomer in the
  Modbus PDF.
- **The count is the high byte, bits 8-15.** The Modbus PDF prints "8-16", a typo.
- **Bits 4-7 aren't part of any field.** On the 18kPV bits 4-5 can be set, so mask them out.
- **IR 113 is this status; HR 113 is a setting** ([`HR113-SetComposedPhase`](HR113-SetComposedPhase.md)). The system type is
  set in [`HR112-SetSystemType`](HR112-SetSystemType.md).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 113 b0-1 | MasterOrSlave | enum | 1 | 0 | no | conflict | no |
| IR 113 b2-3 | SingleOrThreePhase | enum | 1 | 0 | yes | high | no |
| IR 113 b8-15 | ParallelNum | count | 1 | 0 | yes | very high | no |

### Where the data comes from

Served from u16 `0x2000d0e4` (state struct `+0`), raw. `sub_0801a448` (called from the classifier `sub_0801a678`) packs it
each cycle from the USART2 bank's parallel bytes, which the bank parser `sub_08025ab8` writes:

| bits | source | shown as (Data › Parallel) |
|---|---|---|
| 0-1 | `BANK+0xdc == 1` ? HR 112 `SetSystemType & 3` (settings `0x2000c85c+0x1b`) : `2` | not shown. `Parallel Role:` (`Master` / `Slave`) shows the bank byte `BANK+0xdc`, not these bits |
| 2-3 | `BANK+0xdd` (2 bits) | `Parallel Phase:` 1 → `U phase`, 2 → `V phase`, 3 → `W phase` |
| 4-7 | not written by the packer: they keep whatever the low byte held, 0 from boot | — |
| 8-15 | `BANK+0xde` | `Parallel Num:` plain integer |

- **Bits 0-1:** a master reports its configured system type (1 single-phase, 3 three-phase, 0 if HR 112 = 0; 2 isn't
  settable). **Any other role byte, including 0, reports 2.** So a standalone unit whose bank role byte is 0 would read
  "slave". Whether that byte is 0 or 1 on a standalone unit isn't known (no capture).
- **The role doesn't gate the dongle:** no Modbus getter or writer reads `+0xdc`. On a slave every register is still served
  and writable ([docs/52](../../52-parallel-operation.md) §2).

**Related HMI rows that IR 113 doesn't serve** (filler `sub_0800e50c`):

- `Parallel Type` comes from `0x2000d0e4+0xa2`: 1 → `Single phase`, other non-zero → `Three phase`.
- `Parallel Addr` is `BANK+0xdf`.
- `Status:` shows `Single` when `+0xa2 = 0`, and `New` when `+0xa2 ≠ 0` but the role byte isn't 1 or 2. In both cases the
  other rows are hidden.

### Why these ratings

| field | basis |
|---|---|
| IR 113 b0-1 | **conflict** on the values, see [Conflicts](#conflicts). **Name medium:** the HMI and the 12000XP manual p.51 (Fig 14.12) agree on a master/slave role, but the HMI row doesn't show the register's value |
| IR 113 b2-3 | **high:** the letters agree on the rendered HMI and in the 12000XP manual p.51 (Fig 14.12); the 1/2/3 codes come from the HMI and the Modbus PDF p.11 only. **Name very high:** HMI + manual + Modbus PDF (R/S/T vs U/V/W is wording) |
| IR 113 b8-15 | **very high:** HMI `Parallel Num` + 12000XP manual p.51 + Modbus PDF p.11. **Range high:** 1-255 |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 113 114` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 113 b0-1 | MasterOrSlave | enum | 1 | 0 | yes | very high | yes (parallel box `Role`) |
| IR 113 b2-3 | SingleOrThreePhase | enum | 1 | 0 | yes | very high | yes (parallel box `Phase`) |
| IR 113 b8-15 | ParallelNum | count | 1 | 0 | yes | very high | yes (parallel box `Pnum`) |

Shown in the home page's parallel-information box (p8):

| bits | served from | VP | LCD |
|---|---|---|---|
| 8-15 ParallelNum | byte `0x20009af8` (raw) | `50A6` high byte | `Pnum :` u8 2.0 digits @520,341 |
| 2-3 SingleOrThreePhase | byte `0x20009af5` & 3 | `50A6` low byte, the whole byte | `Phase :` u8 1.0 digits @520,398 |
| 0-1 MasterOrSlave | settings byte `0x200089e0` bit 5 (set → 2, clear → 1) | `50A8` text | `Role :` text @520,369, `P` or `S` |
| 4-5 (Modbus PDF: reserved) | `0x200089e0` bits 6-7 | — | — |

- **Role:** the LCD shows `S` when bit 5 is set and `P` when clear, while the parallel-state byte `0x20009afa` is 1, 2 or
  ≥ 4. When that byte is 0 the LCD shows `N`, and when it is 3, `D`; the register still reports 1 or 2 then. What `N` and `D`
  stand for isn't documented.
- **The role bits come from the configured role**, as on the 12000XP: `0x200089e0` is the settings byte served in HR 112 and
  HR 113 ([`HR112-SetSystemType`](HR112-SetSystemType.md)). The 18kPV maps it straight to 1 master / 2 slave. The Advanced
  settings page sets the role ("1 phase master" by default) and the phase (18kPV manual p.51).
- **Bits 4-5 aren't reserved here:** a seed of `0x40` gives IR 113 = `0x11`, and `0x80` gives `0x21`. Their meaning isn't
  established. Decode only bits 0-3 and 8-15.

### Why these ratings (18kPV)

Each field is LCD-traced (same RAM, matching label) and agrees in meaning and values with the 18kPV manual p.30 (*Parallel
Information Display*, figure `Pnum : 02`, `Role : P`, `Phase : 1`, and text) and the Modbus PDF p.11.

| field | basis |
|---|---|
| IR 113 b0-1 | **very high:** manual P = master / S = slave; Modbus PDF 1/2 |
| IR 113 b2-3 | **very high:** manual 1 = U, 2 = V, 3 = W; Modbus PDF 1 R / 2 S / 3 T |
| IR 113 b8-15 | **very high:** only the limit differs. The manual says 01-10 units, the Modbus PDF 1-255 |

[How it was traced](#trace-evidence-18kpv).

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 113 b0-1 | MasterOrSlave | enum | 1 | 0 | no | medium | yes (manual only, untraced: p.37 LCD area 1 (parallel info, p.27), host/slave) |
| IR 113 b2-3 | SingleOrThreePhase | enum | 1 | 0 | yes | high | yes (manual only, untraced: p.37 LCD area 1 (parallel info, p.27), phase) |
| IR 113 b8-15 | ParallelNum | count | 1 | 0 | yes | very high | yes (manual only, untraced: p.37 LCD area 1 (parallel info, p.27), count) |

All three fields are served from u16 `0x20006b38`, raw. The packer at `0x08013440` fills it from bank B. The home screen's
area 1 information page (Up/Down, drawer `0x0800db92`) shows the parallel info as `SINGLE`, or `1P`/`3P` + `H`/`S` + phase +
count:

| bits | source | shown as | 6000XP manual |
|---|---|---|---|
| 0-1 | HR 112's value for a host, 2 for a slave; role byte `0x20006b34` (1 host, 2 slave) | `H` or `S`, from the role byte, not from these bits | p.27: `1P-H` (host) or `1P-S` (slave) in a parallel system |
| 2-3 | byte `0x20006b35`, copied | `P1`-`P3` | p.27: the phase `P1`; also setting 21, p.46: P1-P3 |
| 8-15 | byte `0x20006b36`, copied | trailing count | p.27: the info ends with the number of inverters in parallel |

**LCD trace** (`tools/seg6k.py`; areas are the manual's p.37 LCD areas): seeding mode 1, host, phase 2, count 3 shows
`1P-HP2 3`, and IR 113 reads `0x0308`. This is one hop: the seeds are the shared source bytes, not IR 113's RAM.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 113 b0-1 | **medium:** the LCD and the 6000XP manual p.27 show a host/slave role, but the field isn't a copy of what is shown |
| IR 113 b2-3 | **high:** LCD trace + 6000XP manual p.27, p.46 |
| IR 113 b8-15 | **very high:** ARM-parity rule A, kind 3: the same DSP frames through both images' state classifier give the same served value in 300/300 runs, non-zero in 300 (`tools/parity6k.py classify`), so the 12000XP's rating carries over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). The LCD trace and the 6000XP manual p.27 agree |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 113 b0-1 | MasterOrSlave | enum | 1 | 0 | no | medium | no |
| IR 113 b2-3 | SingleOrThreePhase | enum | 1 | 0 | no | medium | no |
| IR 113 b8-15 | ParallelNum | count | 1 | 0 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 113 | `0x2000d664` u8, `0x2000eb60` u8, `0x2000eb63` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 113 b0-1 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): 2 when the system type (HR 112) is 2, otherwise 1. A single unit also reads 1 |
| IR 113 b2-3 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py status`): the leg this unit is assigned to. 1, 2 and 3 set the DSP's output angle to 0, 240 and 120° |
| IR 113 b8-15 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py status`): the number of other units heard plus this one, 1 to 16 |

## Evidence

### Labels by source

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

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: IR 113 b0-1 MasterOrSlave, IR 113 b2-3 SingleOrThreePhase, IR 113 b8-15 ParallelNum.

### Trace evidence (12000XP)

- **Modbus end:** `sub_0801deec` case 113 `ldrh [0x2000d0e4]` raw (`reg_ram_trace.py` probe `0x1234 → 0x1234`). Packer `sub_0801a448`: `bfi bits0-1 ← (bank[0xdc]==1 ? byte[c85c+0x1b] : 2)`, `bfi bits2-3 ← bank[0xdd]`, then `low byte | bank[0xde] << 8`. `0x2000c85c+0x1b` is HR 112 SetSystemType in `include/inv/settings_map.h`.
- **HMI end:** `sub_0800e50c` copies `BANK+0xdc` → `Parallel Role` (fmt 17), `+0xdd` → `Parallel Phase` (fmt 19), `+0xde` → `Parallel Num`, `+0xdf` → `Parallel Addr` (fmt 9), and derives `Parallel Type` (fmt 18) and `Status` (fmt 16) from `0x2000d0e4+0xa2`.
- **Render check** (`/home/user/trace/ir-ups/run2.py`, `run3.py`; seeds re-applied on filler entry): `a2=1, dc=1, dd=1, de=5, df=7` → `Master / Single phase / U phase / 5 / 7`; `a2=2, dc=2, dd=2, de=3, df=2` → `Slave / Three phase / V phase / 3 / 2`; `a2=3, dc=1, dd=3, de=0` → `Master / Three phase / W phase / 0 / 0`; `a2=1, dc=0` → `Status: New`; `a2=0` → `Status: Single` (the default screen).
- **Wire source (docs/52, dynamic):** the four bank bytes come from USART2 **tag 7** (`sub_08025ab8`, selector `frame[+0x14] = 7`): `frame[+0x22]` → `+0xdc` role, `frame[+0x23]` bits 0-2 → `+0xdd` phase and bits 3-7 → `+0xdf` address, `frame[+0x24]` → `+0xde` count. The same record carries the relayed battery image (`0x2000d7c4`, see [`IR081_106`](IR081_106-BMS.md)). Feeding tag 7 through the real RX ISR with role 2 / phase 2 / num 3 reads IR 113 = `0x030A`. With role 1 and HR 112 = 1 it reads `0x0309`, and with role 1 and HR 112 = 0 it would read `0x0308` by the packer rule (not run) ([`tools/parallel_probe.py`](../../../tools/parallel_probe.py) `roles`).
- **Role does not gate the dongle:** no Modbus getter or writer reads `+0xdc`. On a slave every register is still served and writable ([docs/52](../../52-parallel-operation.md) §2).
- Still not proven: what the peer actually sends in tag 7 on a standalone or paralleled unit (no live capture), and which MCU fills it.

### Trace evidence (18kPV)

- **Labels:** the box's labels are text VPs `7004` / `7007` / `700A`. Their initial text is in the LCD's `22_*` VP-memory
  file, not painted in the page image.
- **`trace18k.py` lists no VP for IR 113**, because the role field is a derived character. The link was proven by seeding each
  source byte and running the IR serializer `sub_0803c170` and the shadow filler `sub_08033d4c` on the same state.
- **Count:** `0x20009af8` = 1, 2, 3, 5 → IR 113 high byte and VP `50A6` high byte both carry the seeded value.
- **Phase:** `0x20009af5` = 1, 2, 3 → IR 113 bits 2-3 = 1, 2, 3 and VP `50A6` low byte = 1, 2, 3. A seed of 5 gives bits
  2-3 = 1 but VP = 5: the register masks to 2 bits, the LCD shows the whole byte.
- **Role:** `0x200089e0` bits 5-7 swept 0-7 against `0x20009afa` = 0-4. IR 113 bits 0-1 = 2 exactly when bit 5 is set. The
  `Role` text is `S` in the same cases and `P` otherwise, except `0x20009afa` = 0 → `N` and = 3 → `D`.

### Names and terminology

- The Modbus PDF's phase letters R/S/T and the U/V/W of the HMI, the LCD and both manuals are the same three legs.
- `Role` P/S (18kPV LCD and manual), master/slave (Modbus PDF) and `Master`/`Slave` (12000XP HMI) mean the same.
- Single- vs three-phase is the 12000XP HMI's separate `Parallel Type`.

### Conflicts

- **12000XP bits 0-1:** the Modbus PDF promises 1 master / 2 slave, but the register carries HR 112's system type for a
  master and 2 for every other role byte. The HMI's role text and the register agree only for slaves and for a master with
  HR 112 = 1. No screen renders the register's own bits, so the HMI can't back the Modbus PDF's meaning, and the firmware
  shows it doesn't hold for a master.
- **6000XP bits 0-1** are packed the same way as on the 12000XP, but are rated `medium` on the 6000XP and `conflict` on the 12000XP.
- **6000XP home cells** say "manual only, untraced", but the LCD trace shows this information on the home screen, and bits 2-3
  and 8-15 are marked traced.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

_No automated test exercises this register yet — a focused test is welcome._ The emulator probe [`tools/parallel_probe.py`](../../../tools/parallel_probe.py) (`roles`) exercises it through the USART2 wire, but it is a script, not an asserted test.

- **Role source:** the tag-7 role/phase/address/count bytes are built by the DSP's tag builder (`CEAA-xx09` `FUN_00092110`, from the DSP's CAN role state `b426`: 1 master, 2 slave). Static, DSP decompilation; see [docs/52](../../52-parallel-operation.md) §5.1.

## History

- An earlier version listed the 12000XP getter's source as open. It is traced to `0x2000d0e4`.
- 2026-12: 18kPV IR 113 traced to the home page's parallel box.
- 2026-12: 6000XP ParallelNum raised from high to very high by ARM-parity rule A.
