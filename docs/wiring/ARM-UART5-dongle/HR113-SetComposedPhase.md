# HR 113 — SetComposedPhase

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | values |
|---|---|---|
| HR 113 | SetComposedPhase | 1 R/U, 2 S/V, 3 T/W (phase assignment in a parallel system); 0 = unset (HMI `NULL`) |

## Side-effects of writing

**Assigns this unit's phase** in a 3-phase parallel system. Persisted to config
flash. **Do not confuse with IR 113** (ParallelInfo status) — different register
space, unrelated meaning (the "space split", [index](registers.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 113 | SetComposedPhase | Composed (output) phase in a parallel system | — (enum) | 1 | 0 | yes | very high (HMI `Set Composed Phase` 1/2/3 + 12000XP manual p.55 + Modbus PDF; its R/S/T letters are the same phases) | yes | very high (LCD `Phase` 1 `U phase`, 2 `V phase`, 3 `W phase` + 18kPV manual p.30, p.51 + Modbus PDF 1-3); Modbus writes are acknowledged and not stored in any role | yes | very high (LCD trace: setting 21, `PHAS` view: with the type `3PH` (HR 112 = 3), seeding byte `0x200063c8` with 1/2/3 shows `P1`/`P2`/`P3` and 0 shows nothing (the Modbus PDF's 1 R, 2 S, 3 T, 0 unset); with `1PH` the view shows `P1` whatever the byte holds; 6000XP manual p.46 setting 21 parallel phase `P1`/`P2`/`P3`, default P1; code values not given; Modbus PDF agrees; served from byte `0x200063c8` raw; `tools/seg6k.py`; writes (`tools/write6k.py`) are refused unless HR 112 = 3 (`3PH`): then 1-3; with HR 112 = 1 only 1) | HMI trace | — | — | — |

Enum (register value → HMI text, all four rendered): `0` → `NULL`, `1` → `U phase`, `2` → `V phase`, `3` → `W phase`.

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 113 SetComposedPhase | Modbus PDF p.21 | `SetComposedPhase` | composed phase in a parallel system, 1-3: 1 R, 2 S, 3 T |
|  | 12000XP HMI | `Set Composed Phase:` Settings › Application p4/4 | 0 `NULL`, 1 `U phase`, 2 `V phase`, 3 `W phase` |
|  | 12000XP manual p.55 | `Set Composed Phase` (Fig 14.21) | Phase U / V / W, default Phase U; standby or fault only |
|  | 18kPV LCD | `Phase` drop-down, parallel page (p56-p61) | 1 `U phase`, 2 `V phase`, 3 `W phase` |
|  | 18kPV manual p.30, p.31, p.51 | `Phase` | the unit's output phase code; detected from the grid and shown once connected |
|  | 6000XP LCD | setting 21 `PHAS` view | 1/2/3 `P1`/`P2`/`P3` (with type `3PH`) |
|  | 6000XP manual p.46 | setting 21 `P1` / `P2` / `P3` | parallel phase, default P1 |
|  | Monitor Center Overview p.21, p.29-30 | `Set Composed Phase` | for ≥ 3 units in a three-phase system: on grid the unit detects, records and uses the phase it sees, overriding the setting; off grid it uses the setting; a wrong set (two U, no W) raises an error |
|  | Monitor Center: 12000XP manual §16 p.67-68; 18kPV manual v2.4.2 p.43, p.48; 6000XP manual v1.6.3 p.29 | `Set Composed Phase` | as the Overview; the 12000XP chapter adds standby or fault only |

| field | description | vs Monitor Center |
|---|---|---|
| HR 113 SetComposedPhase | This unit's output phase in a three-phase parallel system, enum 1 = U (R), 2 = V (S), 3 = W (T); 0 is an unset placeholder. 12000XP and 6000XP: writes need HR 112 = 3 (then 1-3) or HR 112 = 1 (then only 1), and an HR 112 write of 0/1 forces it to 1; default 1. 18kPV: writes are acknowledged but don't change the stored phase. The grid-detection override and the wrong-phase error are not traced. | adds: codes, the HR 112 gate and the 18kPV write quirk; its detect-and-override behaviour is not traced |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| SetComposedPhase (HR 113) | name | `SetComposedPhase`, composed phases in parallel system (Modbus PDF p.21) | `Set Composed Phase:` Settings › Application p4/4, row 2 | `Set Composed Phase` (12000XP manual p.55, Fig 14.21); §16.2 (12000XP manual p.67-68) | very high |
|  | values 1/2/3 | `1-R 2-S 3-T` | `U phase` / `V phase` / `W phase` (rendered) | Phase U / Phase V / Phase W | very high (HMI = 12000XP manual, each value rendered; the Modbus PDF agrees on 1-3 and uses R/S/T letters for the same three phases) |
|  | value 0 | outside range 1-3 | `NULL` (rendered) | — | medium (firmware only; not writable) |
|  | default | — | `U phase` (cold-boot, HR 113 reads 1) | Phase U | high |
|  | write gating | range 1-3 | Modbus write accepted **only** when HR 112 = 3 (values 1-3) or HR 112 = 1 (value 1 only); otherwise exception 3. On the HMI the field shows its edit underline only when HR 112 is 2 or 3 (not for 0 or 1) | only in standby / fault (12000XP manual p.55) | high (firmware + render + 12000XP manual) |

### Trace evidence

- **Storage:** byte `0x2000c878` (`0x2000c85c+0x1c`).
- **Modbus end:** HR getter `sub_0801d48c` case 113 returns the byte raw. The write path (`sub_0801f596`) checks `+0x1b` (HR 112) first, as in the gating row. HR 112 writes of 0/1 force this byte to 1.
- **HMI end:** row drawer `sub_0800ab44` reads `+0x1c` and indexes option table `0x0802ad70` (4 × 8-char strings `NULL`, `U phase`, `V phase`, `W phase`); edit callback `sub_0800aa70` writes `+0x1c`.
- **Render check:** seeded (`+0x1b`, `+0x1c`) = (0,0), (1,2), (2,3), (3,1), (3,2), (3,3) → p4 shows `NULL`, `V phase`, `W phase`, `U phase`, `V phase`, `W phase`; the field draws with its edit underline only for system types 2 and 3.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 113 114 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 113 | bits 0-1 of byte `0x200089e0` | `511B` (value 1-3) | parallel page (p56-p61) `Phase` drop-down: 1 `U phase`, 2 `V phase`, 3 `W phase` |

**Proof of the LCD link:** VP `511B` = bits 0-1 of `0x200089e0` (seeded byte 1/2/3 → `511B` = 1/2/3; see [HR112](HR112-SetSystemType.md#18kpv)), and the HR bank serializer serves HR 113 from the same byte. Icons 376-378 read `U phase`, `V phase`, `W phase`.

**18kPV manual:** 18kPV manual p.30 (parallel info) lists Phase 1-3 as 1 U, 2 V, 3 W; 18kPV manual p.51 (Advanced) describes `Phase` as the output phase code, detected automatically from the grid and displayed once connected; 18kPV manual p.31 sets all units to "U Phase" for a 1-phase parallel system. LCD + 18kPV manual + Modbus PDF (1-3) agree on name and values: **very high**.

**Writes:** 0-3 are acknowledged and the config is marked dirty, but the byte is rewritten unchanged. Re-run 2026-12 with the role byte seeded to each of 1, 2 and 3 (defaults loaded): every write of 1, 2 or 3 is acknowledged and leaves the phase bits as they were. So the phase can't be set over the dongle on this image. That doesn't change what the register *means* when read, so the read-side rating stands; the write is a quirk downstream maps should know. The 18kPV manual's "detected automatically" fits a phase the unit sets itself, but the write path's reason isn't traced.

### Terminology / discrepancies

- Modbus PDF `R/S/T` vs HMI and both manuals `U/V/W` — same three phases in order (1 = R = U, …).
- **Explains the write-sweep result** ([docs/31](../../31-factory-quirks.md)): HR 113 "rejects every value in the bare-boot state" because the bare boot has HR 112 = 0 (not parallel). Set HR 112 = 3 first.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

_No automated test exercises this register yet — a focused test is welcome._

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 113 | SetComposedPhase | byte `0x200063c8` raw | `1` | p.46 setting 21 parallel phase `P1`/`P2`/`P3`, default P1; code values not given |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 113 | SetComposedPhase | setting 21, `PHAS` view: with the type `3PH` (HR 112 = 3), seeding byte `0x200063c8` with 1/2/3 shows `P1`/`P2`/`P3` and 0 shows nothing (the Modbus PDF's 1 R, 2 S, 3 T, 0 unset); with `1PH` the view shows `P1` whatever the byte holds |
