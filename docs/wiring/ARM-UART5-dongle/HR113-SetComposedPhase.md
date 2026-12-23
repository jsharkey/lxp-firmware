# HR 113 — SetComposedPhase

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 113 | SetComposedPhase | Phase in a parallel system | This unit's output phase in a three-phase parallel system. 0 is unset. 1 = U (R); 2 = V (S); 3 = W (T). **12000XP:** A write needs HR 112 = 3. With HR 112 = 1 only 1 is accepted. **18kPV:** The inverter finds its phase by itself. **6000XP:** A write needs HR 112 = 3. With HR 112 = 1 only 1 is accepted. | HMI trace |

## Behavior

- **Same codes on every model:** 1 = U (R), 2 = V (S), 3 = W (T). 0 is an unset placeholder on the 12000XP and 6000XP.
- **Gated by HR 112 on the 12000XP and 6000XP:** with HR 112 = 3 a write of 1-3 is accepted, with HR 112 = 1 only 1, and
  otherwise every write is refused. Set [HR 112](HR112-SetSystemType.md) first.
- **The 18kPV acknowledges writes but doesn't store them**, so the phase can't be set over its dongle.
- **Not IR 113:** that is the ParallelInfo status, in a different register space with an unrelated meaning
  ([index](registers.md)).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 113 | SetComposedPhase | enum | 1 | 0 | yes | very high | Modbus 1-3 (1) |

- **Served from:** byte `0x2000c878`, raw.
- **Shown as:** `Set Composed Phase:`, Settings › Application p4/4, row 2. All four values rendered: `0` → `NULL`,
  `1` → `U phase`, `2` → `V phase`, `3` → `W phase`.

### Writes and side-effects

- **Assigns this unit's phase** in a 3-phase parallel system. Persisted to config flash.
- **Accepted only** when HR 112 = 3 (values 1-3) or HR 112 = 1 (value 1 only); otherwise exception 3.
- **On a bare boot every value is rejected**, because HR 112 = 0 (not parallel). That explains the write-sweep result in
  [docs/31](../../31-factory-quirks.md). Set HR 112 = 3 first.
- **Writing HR 112 = 0 or 1** forces HR 113 to 1.
- **On the HMI** the field shows its edit underline only when HR 112 is 2 or 3, not for 0 or 1. The 12000XP manual (p.55)
  allows the change only in standby or fault.

### Why these ratings

| attribute | basis |
|---|---|
| name | **very high:** HMI `Set Composed Phase` + 12000XP manual p.55 (Fig 14.21) and p.67-68 (§16.2) + Modbus PDF p.21 |
| values 1-3 | **very high:** HMI (each value rendered) and 12000XP manual p.55 give Phase U / V / W; the Modbus PDF's R/S/T letters are the same three phases |
| value 0 | **medium:** firmware only (HMI `NULL`), outside the Modbus PDF's 1-3 and not writable |
| default | **high:** a cold boot reads 1 = `U phase`, and the manual gives Phase U |
| write gating | **high:** firmware + render + 12000XP manual |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 113 114 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 113 | SetComposedPhase | enum | 1 | 0 | yes | very high | any value; not stored |

- **Served from:** bits 0-1 of byte `0x200089e0`, the same byte as [HR 112](HR112-SetSystemType.md#18kpv).
- **Shown as:** VP `511B` (value 1-3), parallel page (p56-p61) `Phase` drop-down: 1 `U phase`, 2 `V phase`, 3 `W phase`.
- **Proof of the LCD link:** seeding the byte with 1/2/3 gives `511B` = 1/2/3, and the HR bank serializer serves HR 113 from
  the same byte. Icons 376-378 read `U phase`, `V phase`, `W phase`.
- **Writes:** 0-3 are acknowledged and the config is marked dirty, but the byte is rewritten unchanged. With the role byte
  seeded to each of 1, 2 and 3 (defaults loaded), every write of 1, 2 or 3 leaves the phase bits as they were. The 18kPV
  manual's "detected automatically" fits a phase the unit sets itself, but the write path's reason isn't traced.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 113 | **very high:** LCD, 18kPV manual and Modbus PDF (1-3) agree on name and values. Manual p.30 (parallel info) lists Phase 1-3 as 1 U, 2 V, 3 W; p.51 (Advanced) describes `Phase` as the output phase code, detected automatically from the grid and displayed once connected; p.31 sets all units to "U Phase" for a 1-phase parallel system. The dropped writes don't change what the register means when read |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 113 | SetComposedPhase | enum | 1 | 0 | yes | very high | Modbus 1-3 (1) |

### Where each register lives (6000XP)

- **Served from:** byte `0x200063c8` raw.
- **Shown as:** setting 21, `PHAS` view. With the type `3PH` (HR 112 = 3), seeding the byte with 1/2/3 shows `P1`/`P2`/`P3` and
  0 shows nothing; with `1PH` the view shows `P1` whatever the byte holds (`tools/seg6k.py`).
- **6000XP manual p.46:** setting 21, parallel phase `P1`/`P2`/`P3`, default P1. It doesn't give the code values.
- **Writes** (`tools/write6k.py`): 1-3 with HR 112 = 3 (`3PH`), only 1 with HR 112 = 1, otherwise refused.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 113 | **very high:** LCD trace + 6000XP manual p.46 (name, default P1) + Modbus PDF (1 R, 2 S, 3 T, 0 unset), which agrees with the traced codes |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 113 | SetComposedPhase | enum | 1 | 0 | no | low | any value; not stored (1) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 113 | `0x2000d664` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 113 | **low:** Modbus PDF only; the write limits fit an enum |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 113 | SetComposedPhase | — | — | — | no | n/a (inherited) | Modbus 17-17 (17) |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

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

| field | our description vs the Monitor Center |
|---|---|
| HR 113 SetComposedPhase | adds: codes, the HR 112 gate and the 18kPV write quirk; its detect-and-override behaviour is not traced |

### Trace evidence (12000XP)

- **Storage:** byte `0x2000c878` (`0x2000c85c+0x1c`).
- **Modbus end:** HR getter `sub_0801d48c` case 113 returns the byte raw. The write path (`sub_0801f596`) checks `+0x1b` (HR 112) first ([gating](#writes-and-side-effects)). HR 112 writes of 0/1 force this byte to 1.
- **HMI end:** row drawer `sub_0800ab44` reads `+0x1c` and indexes option table `0x0802ad70` (4 × 8-char strings `NULL`, `U phase`, `V phase`, `W phase`); edit callback `sub_0800aa70` writes `+0x1c`.
- **Render check:** seeded (`+0x1b`, `+0x1c`) = (0,0), (1,2), (2,3), (3,1), (3,2), (3,3) → p4 shows `NULL`, `V phase`, `W phase`, `U phase`, `V phase`, `W phase`; the field draws with its edit underline only for system types 2 and 3.

### Names and terminology

The Modbus PDF says `R/S/T` where the HMI, the 18kPV LCD and both manuals say `U/V/W`: the same three phases in order (1 = R = U, …).
## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

_No automated test exercises this register yet — a focused test is welcome._

## History

None recorded.
- 2026-12: the GridBOSS section was added.
