# Parallel operation

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 12000XP HR 112; 18kPV HR 112; 6000XP HR 112-113; XR 60 HR 112-113.

**Also on this subject:**

- [function-switches](function-switches.md): HR 110 b3 Shared battery
- [function-switches-2](function-switches-2.md): HR 226 b7 Parallel settings sync

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 113 b0-1 | MasterOrSlave | Parallel role | This unit's role in a parallel system. **12000XP:** 0 = master, no parallel system; 1 = master, single-phase system; 2 = not master; 3 = master, three-phase system. A master sends its HR 112 setting, a single unit 0. Every unit reads 2 until the DSP's first record 7. **18kPV:** 1 = master; 2 = slave. Repeats HR 112: 2 when that is 2, else 1. A single unit reads 1. After its master went silent a slave still reads 2. **6000XP:** 0 = master, no parallel system; 1 = master, single-phase system; 2 = not master; 3 = master, three-phase system. A master sends its HR 112 setting, a single unit 0. Every unit reads 2 until the DSP's first record 7. **XR 60:** 1 = master or single unit; 2 = slave. 2 when the system type (HR 112) is 2, otherwise 1. | HMI trace |
| IR 113 b2-3 | SingleOrThreePhase | Parallel phase | The leg this unit is assigned to in a parallel system. The Modbus PDF's name is misleading: it doesn't tell single from three phase. 1 = U or R; 2 = V or S; 3 = W or T. | HMI trace |
| IR 113 b8-15 | ParallelNum | Units in parallel | How many inverters are in the parallel system. **18kPV:** The manual allows up to 10 units. **6000XP:** The manual allows up to 16 units. **XR 60:** 1 to 16: this unit plus the others it hears. | HMI trace |

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 112 | SetSystemType | Parallel system type | This unit's role in a parallel system. The codes depend on the model. **12000XP:** 0 = not parallel; 1 = single-phase; 3 = three-phase. A write also sets HR 110 bit 3 and HR 113, and from App 0x07 HR 176 and HR 177. **18kPV:** 0 = 2 x 208 master; 1 = 1-phase master; 2 = slave; 3 = 3-phase master; 4 = 2 x 208 master. A single unit uses 1, the manual's default. A write of 0 is refused. From App 0x16, 4 sets 2 x 208 master: it is stored as 0, and a stored 0 (also one set on the LCD) reads 4. Before, 4 is refused and it reads 0. **6000XP:** 0 = not parallel; 1 = single-phase; 3 = three-phase. A write also sets HR 110 bit 3 and HR 113, and HR 176 and HR 177. **XR 60:** 1 = 1-phase master; 2 = slave; 3 = 3-phase master; 4 = 2 x 208 master. | HMI trace |
| HR 113 | SetComposedPhase | Phase in a parallel system | This unit's output phase in a three-phase parallel system. 0 is unset. 1 = U (R); 2 = V (S); 3 = W (T). **12000XP:** A write needs HR 112 = 3. With HR 112 = 1 only 1 is accepted. **18kPV:** The inverter finds its phase by itself: a write is acknowledged and changes nothing. **6000XP:** A write needs HR 112 = 3. With HR 112 = 1 only 1 is accepted. | HMI trace |

<!-- End of the generated part. -->

## Behavior

### IR 113 — ParallelInfo

- ⚠️ **Not on a GridBOSS.** IR 113 there is [the high word of an AC-couple energy total](gridboss-energy.md).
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
- **IR 113 is this status; HR 113 is a setting** ([HR 113](#hr-113--setcomposedphase)). The system type is
  set in [HR 112](#hr-112--setsystemtype).

### HR 112 — SetSystemType

- **The value sets differ per model:**

  | value | 12000XP, 6000XP | 18kPV |
  |---|---|---|
  | 0 | not parallel | `2 x 208 master`, before App 0x16 |
  | 1 | single-phase parallel | `1 phase master`, also a single unit |
  | 2 | refused | `Slave` |
  | 3 | three-phase parallel | `3 phase master` |
  | 4 | refused | `2 x 208 master`, from App 0x16 |
- **The 18kPV has no non-parallel value.** A single unit is set to 1.
- **On the 18kPV a write of 0 is refused**. From App 0x16, 4 is the value for `2 x 208 master`, in writes and in reads.
- **On the 12000XP a write also changes HR 110 bit 3, HR 113, HR 176 and HR 177**
  ([details](#writes-and-side-effects)).
- **HR 112/113 are settings; [IR 113](#ir-113--parallelinfo) is the status.** They are different register spaces.

### HR 113 — SetComposedPhase

- **Same codes on every model:** 1 = U (R), 2 = V (S), 3 = W (T). 0 is an unset placeholder on the 12000XP and 6000XP.
- **Gated by HR 112 on the 12000XP and 6000XP:** with HR 112 = 3 a write of 1-3 is accepted, with HR 112 = 1 only 1, and
  otherwise every write is refused. Set [HR 112](#hr-112--setsystemtype) first.
- **The 18kPV acknowledges writes but doesn't store them**, so the phase can't be set over its dongle.
- **Not IR 113:** that is the ParallelInfo status, in a different register space with an unrelated meaning
  ([index](../registers.md)).

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 113 b0-1 | MasterOrSlave | enum | 1 | 0 | no | conflict | no |
| IR 113 b2-3 | SingleOrThreePhase | enum | 1 | 0 | yes | high | no |
| IR 113 b8-15 | ParallelNum | count | 1 | 0 | yes | very high | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 112 | SetSystemType | enum | 1 | 0 | yes | very high | HMI 0, 1, 3; manual 0, 1, 3; Modbus 0, 1, 3; Monitor Center 0-1, 3; EG4 Connect 0-4 (0) |
| HR 113 | SetComposedPhase | enum | 1 | 0 | yes | very high | Modbus 1-3; Monitor Center 1-3 (1) |

<!-- End of the generated part. -->

### IR 113 — ParallelInfo

> Firmware: `ceaa-07xx`.

#### Where the data comes from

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
  and writable ([docs/52](../../../52-parallel-operation.md) §2).

**Related HMI rows that IR 113 doesn't serve** (filler `sub_0800e50c`):

- `Parallel Type` comes from `0x2000d0e4+0xa2`: 1 → `Single phase`, other non-zero → `Three phase`.
- `Parallel Addr` is `BANK+0xdf`.
- `Status:` shows `Single` when `+0xa2 = 0`, and `New` when `+0xa2 ≠ 0` but the role byte isn't 1 or 2. In both cases the
  other rows are hidden.

#### Why these ratings

| field | basis |
|---|---|
| IR 113 b0-1 | **conflict** on the values, see [Conflicts](#conflicts). **Name medium:** the HMI and the 12000XP manual p.51 (Fig 14.12) agree on a master/slave role, but the HMI row doesn't show the register's value |
| IR 113 b2-3 | **high:** the letters agree on the rendered HMI and in the 12000XP manual p.51 (Fig 14.12); the 1/2/3 codes come from the HMI and the Modbus PDF p.11 only. **Name very high:** HMI + manual + Modbus PDF (R/S/T vs U/V/W is wording) |
| IR 113 b8-15 | **very high:** HMI `Parallel Num` + 12000XP manual p.51 + Modbus PDF p.11. **Range high:** 1-255 |

### HR 112 — SetSystemType

- **Served from:** byte `0x2000c877`, raw.
- **Shown as:** `Set System Type:`, Settings › Application p4/4 (Parallel Setting), row 1. All four values rendered:
  `0` → `Not Parallel`, `1` → `Single phase`, `2` → `NULL` (a filler entry, not a real option), `3` → `Three  phase` (two
  spaces in the factory string).

#### Writes and side-effects

Writes accept 0, 1 and 3; anything else gets exception 3. The value is persisted to config flash. A write also changes:

| register | HR 112 = 0 | HR 112 = 1 | HR 112 = 3 |
|---|---|---|---|
| HR 110 bit 3 (`ubBatShared`) | cleared | set | set |
| HR 113 SetComposedPhase | forced to 1 | forced to 1 | not forced |
| HR 176 | restored (240) | 9990 (999.0 kW) | 9990 (999.0 kW) |
| HR 177 | restored (15000) | 65534 | 65534 |

- **Wider write limits:** while HR 112 ≠ 0 the limits are system totals: HR 176 up to 9990, HR 177 up to 65534, and with
  battery sharing on HR 101/102 up to 3520 A ([docs/52](../../../52-parallel-operation.md) §4).
- **No state check:** the 12000XP manual (p.55, p.67) allows the change only in standby or fault, but the Modbus write path
  doesn't enforce it (medium: manual only).
- **Parallel operation:** the units coordinate over a CAN bus, and a mismatch raises E008/E009/E010
  ([`faults`](faults.md)). The result is reported at
  [IR 113](#ir-113--parallelinfo).
- **What paralleling does *not* change:** no dongle register is dropped or refused on a slave. The getters and the writer
  never read the parallel role ([docs/52](../../../52-parallel-operation.md) §2).

#### Why these ratings (HR 112)

| attribute | basis |
|---|---|
| name | **very high:** HMI `Set System Type` + 12000XP manual p.55 (Fig 14.21, Application page 3/3) and p.67 (§16.2) + Modbus PDF p.20-21 |
| values 0, 1, 3 | **very high:** HMI (each rendered) + 12000XP manual p.55 + Modbus PDF |
| value 2 | **low:** Modbus PDF only (slave). The HMI shows `NULL`, the manual doesn't list it, and a write gets exception 3 |
| range | **high:** the HMI and the 12000XP manual give the same three values. The Modbus PDF prints `0,1,2` but its own list includes 3, a typo |
| default | **high:** a cold boot reads 0 = `Not Parallel`, as in the manual |

### HR 113 — SetComposedPhase

- **Served from:** byte `0x2000c878`, raw.
- **Shown as:** `Set Composed Phase:`, Settings › Application p4/4, row 2. All four values rendered: `0` → `NULL`,
  `1` → `U phase`, `2` → `V phase`, `3` → `W phase`.

#### Writes and side-effects (HR 113)

- **Assigns this unit's phase** in a 3-phase parallel system. Persisted to config flash.
- **Accepted only** when HR 112 = 3 (values 1-3) or HR 112 = 1 (value 1 only); otherwise exception 3.
- **On a bare boot every value is rejected**, because HR 112 = 0 (not parallel). That explains the write-sweep result in
  [docs/31](../../../31-factory-quirks.md). Set HR 112 = 3 first.
- **Writing HR 112 = 0 or 1** forces HR 113 to 1.
- **On the HMI** the field shows its edit underline only when HR 112 is 2 or 3, not for 0 or 1. The 12000XP manual (p.55)
  allows the change only in standby or fault.

#### Why these ratings (HR 113)

| attribute | basis |
|---|---|
| name | **very high:** HMI `Set Composed Phase` + 12000XP manual p.55 (Fig 14.21) and p.67-68 (§16.2) + Modbus PDF p.21 |
| values 1-3 | **very high:** HMI (each value rendered) and 12000XP manual p.55 give Phase U / V / W; the Modbus PDF's R/S/T letters are the same three phases |
| value 0 | **medium:** firmware only (HMI `NULL`), outside the Modbus PDF's 1-3 and not writable |
| default | **high:** a cold boot reads 1 = `U phase`, and the manual gives Phase U |
| write gating | **high:** firmware + render + 12000XP manual |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 113 b0-1 | MasterOrSlave | enum | 1 | 0 | yes | very high | yes (parallel box `Role`) |
| IR 113 b2-3 | SingleOrThreePhase | enum | 1 | 0 | yes | very high | yes (parallel box `Phase`) |
| IR 113 b8-15 | ParallelNum | count | 1 | 0 | yes | very high | yes (parallel box `Pnum`) |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 112 | SetSystemType | enum | 1 | 0 | yes | very high | LCD 0-3; Modbus 1-4; Monitor Center 1-4; EG4 Connect 0-4 (1) |
| HR 113 | SetComposedPhase | enum | 1 | 0 | yes | very high | any value; not stored; Monitor Center 1-3 |

<!-- End of the generated part. -->

### IR 113 — ParallelInfo

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 113 114` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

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
  HR 113 ([HR 112](#hr-112--setsystemtype)). The 18kPV maps it straight to 1 master / 2 slave. The Advanced
  settings page sets the role ("1 phase master" by default) and the phase (18kPV manual p.51).
- **Bits 4-5 aren't reserved here:** a seed of `0x40` gives IR 113 = `0x11`, and `0x80` gives `0x21`. Their meaning isn't
  established. Decode only bits 0-3 and 8-15.

#### Why these ratings (18kPV)

Each field is LCD-traced (same RAM, matching label) and agrees in meaning and values with the 18kPV manual p.30 (*Parallel
Information Display*, figure `Pnum : 02`, `Role : P`, `Phase : 1`, and text) and the Modbus PDF p.11.

| field | basis |
|---|---|
| IR 113 b0-1 | **very high:** manual P = master / S = slave; Modbus PDF 1/2 |
| IR 113 b2-3 | **very high:** manual 1 = U, 2 = V, 3 = W; Modbus PDF 1 R / 2 S / 3 T |
| IR 113 b8-15 | **very high:** only the limit differs. The manual says 01-10 units, the Modbus PDF 1-255 |

[How it was traced](#trace-evidence-18kpv).

### HR 112 — SetSystemType

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 112 113 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** bits 4-5 of byte `0x200089e0`. The same byte holds HR 113 in bits 0-1 and an LCD-only `Para status` field
  (Data › Other, VP `50A9`) in bits 2-3.
- **Shown as:** VP `511A`, parallel page (p56, p60 editable; p57-p59, p61 shown) `Role` drop-down: 0 `2 x 208 master`,
  1 `1 phase master`, 2 `Slave`, 3 `3 phase master` (icons 372-375).
- **Proof of the LCD link:** VP `511A` = bits 4-5 of `0x200089e0` and VP `511B` (HR 113) = bits 0-1, seeded with
  `tools/dwin_vp_trace.py`'s emulator: byte `0x10`/`0x20`/`0x30` → `511A` = 1/2/3, `511B` = 0; byte 1/2/3 → `511A` = 0,
  `511B` = 1/2/3. The HR bank serializer serves HR 112 from the same byte.
- **Writes:** 1, 2 and 3 store as-is. 0 is refused. 4 is accepted from App 0x16 and stored as 0, because only the low two bits of
  the value are kept. A read then gives 4 for a stored 0, so over the dongle the role is always 4 ([Q18](../../../31-factory-quirks.md)).

#### Why these ratings (18kPV, HR 112)

| attribute | basis |
|---|---|
| name, values 1-3 | **very high:** the LCD, the 18kPV manual and the Modbus PDF agree. Value 1 is the single-unit and 1-phase-parallel master, matching the Modbus PDF's "1-phase parallel (master)" |
| value 0 | **high:** `2 x 208 master` on the LCD and in the 18kPV manual. The Modbus PDF's 0 = non-parallel doesn't apply to this model |

**What the 18kPV manual says about the roles:**

- p.51 (Advanced Settings): `Role` picks Master or Slave, only one Master per system, default `1 phase master`.
- p.31 (parallel set-up): set one unit to "1 phase primary" and the others to "Slave".
- p.70 (fault table, Para master loss): a single-unit system should be set to "1 phase Master".
- p.72 (alarm table, Para phase loss): a "3-phase Master" needs ≥ 3 units, a "2x 208 Master" ≥ 2 units on grid L1/L2/L3.

### HR 113 — SetComposedPhase

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 113 114 --writes --defaults` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** bits 0-1 of byte `0x200089e0`, the same byte as [HR 112](#18kpv).
- **Shown as:** VP `511B` (value 1-3), parallel page (p56-p61) `Phase` drop-down: 1 `U phase`, 2 `V phase`, 3 `W phase`.
- **Proof of the LCD link:** seeding the byte with 1/2/3 gives `511B` = 1/2/3, and the HR bank serializer serves HR 113 from
  the same byte. Icons 376-378 read `U phase`, `V phase`, `W phase`.
- **Writes:** 0-3 are acknowledged and the config is marked dirty, but the byte is rewritten unchanged. With the role byte
  seeded to each of 1, 2 and 3 (defaults loaded), every write of 1, 2 or 3 leaves the phase bits as they were. The 18kPV
  manual's "detected automatically" fits a phase the unit sets itself, but the write path's reason isn't traced.

#### Why these ratings (18kPV, HR 113)

| field | basis |
|---|---|
| HR 113 | **very high:** LCD, 18kPV manual and Modbus PDF (1-3) agree on name and values. Manual p.30 (parallel info) lists Phase 1-3 as 1 U, 2 V, 3 W; p.51 (Advanced) describes `Phase` as the output phase code, detected automatically from the grid and displayed once connected; p.31 sets all units to "U Phase" for a 1-phase parallel system. The dropped writes don't change what the register means when read |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 113 b0-1 | MasterOrSlave | enum | 1 | 0 | no | medium | yes (manual only, untraced: p.37 LCD area 1 (parallel info, p.27), host/slave) |
| IR 113 b2-3 | SingleOrThreePhase | enum | 1 | 0 | yes | high | yes (manual only, untraced: p.37 LCD area 1 (parallel info, p.27), phase) |
| IR 113 b8-15 | ParallelNum | count | 1 | 0 | yes | very high | yes (manual only, untraced: p.37 LCD area 1 (parallel info, p.27), count) |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 112 | SetSystemType | enum | 1 | 0 | yes | very high | LCD 0, 1, 3; manual 0, 1, 3; Modbus 0, 1, 3; EG4 Connect 0-4 (0) |
| HR 113 | SetComposedPhase | enum | 1 | 0 | yes | very high | Modbus 1-3 (1) |

<!-- End of the generated part. -->

### IR 113 — ParallelInfo

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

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

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 113 b0-1 | **medium:** the LCD and the 6000XP manual p.27 show a host/slave role, but the field isn't a copy of what is shown |
| IR 113 b2-3 | **high:** LCD trace + 6000XP manual p.27, p.46 |
| IR 113 b8-15 | **very high:** ARM-parity rule A, kind 3: the same DSP frames through both images' state classifier give the same served value in 300/300 runs, non-zero in 300 (`tools/parity6k.py classify`), so the 12000XP's rating carries over ([docs/56](../../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results)). The LCD trace and the 6000XP manual p.27 agree |

### HR 112 — SetSystemType

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

#### Where each register lives (6000XP)

- **Served from:** byte `0x200063c7` raw.
- **Shown as:** setting 21 `Para`, first view: seeding the byte with 0 shows `noPL`, 1 `1PH`, 3 `3PH`; 2, 4 and 5 show nothing
  (`tools/seg6k.py`).
- **6000XP manual p.46:** setting 21, parallel type `NoPL`/`1PH`/`3PH`, default NoPL. It doesn't give the code values.
- **Writes** (`tools/write6k.py`): 0, 1 and 3 are accepted, 2 is refused.

#### Why these ratings (6000XP, HR 112)

| field | basis |
|---|---|
| HR 112 | **very high:** LCD trace + 6000XP manual p.46 (the same three types, default NoPL) + Modbus PDF, whose non-parallel / single-phase / three-phase values match the traced 0/1/3, as on the 12000XP HMI |

### HR 113 — SetComposedPhase

#### Where each register lives (6000XP, HR 113)

- **Served from:** byte `0x200063c8` raw.
- **Shown as:** setting 21, `PHAS` view. With the type `3PH` (HR 112 = 3), seeding the byte with 1/2/3 shows `P1`/`P2`/`P3` and
  0 shows nothing; with `1PH` the view shows `P1` whatever the byte holds (`tools/seg6k.py`).
- **6000XP manual p.46:** setting 21, parallel phase `P1`/`P2`/`P3`, default P1. It doesn't give the code values.
- **Writes** (`tools/write6k.py`): 1-3 with HR 112 = 3 (`3PH`), only 1 with HR 112 = 1, otherwise refused.

#### Why these ratings (6000XP, HR 113)

| field | basis |
|---|---|
| HR 113 | **very high:** LCD trace + 6000XP manual p.46 (name, default P1) + Modbus PDF (1 R, 2 S, 3 T, 0 unset), which agrees with the traced codes |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 113 b0-1 | MasterOrSlave | enum | 1 | 0 | no | medium | no |
| IR 113 b2-3 | SingleOrThreePhase | enum | 1 | 0 | no | medium | no |
| IR 113 b8-15 | ParallelNum | count | 1 | 0 | no | medium | no |

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 112 | SetSystemType | enum | 1 | 0 | no | high | Modbus 1-4; EG4 Connect 0-4 (1) |
| HR 113 | SetComposedPhase | enum | 1 | 0 | no | high | any value; not stored (1) |

<!-- End of the generated part. -->

### IR 113 — ParallelInfo

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 113 | `0x2000d664` u8, `0x2000eb60` u8, `0x2000eb63` u8 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 113 b0-1 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): 2 when the system type (HR 112) is 2, otherwise 1. A single unit also reads 1 |
| IR 113 b2-3 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py status`): the leg this unit is assigned to. 1, 2 and 3 set the DSP's output angle to 0, 240 and 120° |
| IR 113 b8-15 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py status`): the number of other units heard plus this one, 1 to 16 |

### HR 112 — SetSystemType

#### Where each register lives (XR 60, HR 112)

| reg | served from |
|---|---|
| HR 112 | `0x2000d664` u8 |

#### Why these ratings (XR 60, HR 112)

| field | basis |
|---|---|
| HR 112 | **high:** EG4 Connect (XR 60) has "System Type" here, with the options we list. Also the value reaches the DSP as the parallel-role bits, and the write limits fit an enum |

### HR 113 — SetComposedPhase

#### Where each register lives (XR 60, HR 113)

| reg | served from |
|---|---|
| HR 113 | `0x2000d664` u8 |

#### Why these ratings (XR 60, HR 113)

| field | basis |
|---|---|
| HR 113 | **high:** EG4 Connect (XR 60) shows it, and the Modbus PDF names it; the write limits fit an enum, but what uses it isn't traced. The app naming it is enough on a model with no screen ([rule](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)) |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 112 | SetSystemType | — | — | — | no | n/a (inherited) | Modbus 1-4 (1) |
| HR 113 | SetComposedPhase | — | — | — | no | n/a (inherited) | any value; not stored (17) |

<!-- End of the generated part. -->

### HR 112 — SetSystemType

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

### HR 113 — SetComposedPhase

- **Left over from the inverters' settings block.** Leave it out of a config.

#### Why these ratings (GridBOSS, HR 113)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### IR 113 — ParallelInfo

#### Labels by source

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

#### Trace evidence (12000XP)

- **Modbus end:** `sub_0801deec` case 113 `ldrh [0x2000d0e4]` raw (`reg_ram_trace.py` probe `0x1234 → 0x1234`). Packer `sub_0801a448`: `bfi bits0-1 ← (bank[0xdc]==1 ? byte[c85c+0x1b] : 2)`, `bfi bits2-3 ← bank[0xdd]`, then `low byte | bank[0xde] << 8`. `0x2000c85c+0x1b` is HR 112 SetSystemType in `include/inv/settings_map.h`.
- **HMI end:** `sub_0800e50c` copies `BANK+0xdc` → `Parallel Role` (fmt 17), `+0xdd` → `Parallel Phase` (fmt 19), `+0xde` → `Parallel Num`, `+0xdf` → `Parallel Addr` (fmt 9), and derives `Parallel Type` (fmt 18) and `Status` (fmt 16) from `0x2000d0e4+0xa2`.
- **Render check** (`/home/user/trace/ir-ups/run2.py`, `run3.py`; seeds re-applied on filler entry): `a2=1, dc=1, dd=1, de=5, df=7` → `Master / Single phase / U phase / 5 / 7`; `a2=2, dc=2, dd=2, de=3, df=2` → `Slave / Three phase / V phase / 3 / 2`; `a2=3, dc=1, dd=3, de=0` → `Master / Three phase / W phase / 0 / 0`; `a2=1, dc=0` → `Status: New`; `a2=0` → `Status: Single` (the default screen).
- **Wire source (docs/52, dynamic):** the four bank bytes come from USART2 **tag 7** (`sub_08025ab8`, selector `frame[+0x14] = 7`): `frame[+0x22]` → `+0xdc` role, `frame[+0x23]` bits 0-2 → `+0xdd` phase and bits 3-7 → `+0xdf` address, `frame[+0x24]` → `+0xde` count. The same record carries the relayed battery image (`0x2000d7c4`, see [`bms`](bms.md)). Feeding tag 7 through the real RX ISR with role 2 / phase 2 / num 3 reads IR 113 = `0x030A`. With role 1 and HR 112 = 1 it reads `0x0309`, and with role 1 and HR 112 = 0 it would read `0x0308` by the packer rule (not run) ([`tools/parallel_probe.py`](../../../../tools/parallel_probe.py) `roles`).
- **Role does not gate the dongle:** no Modbus getter or writer reads `+0xdc`. On a slave every register is still served and writable ([docs/52](../../../52-parallel-operation.md) §2).
- Still not proven: what the peer actually sends in tag 7 on a standalone or paralleled unit (no live capture), and which MCU fills it.

#### Trace evidence (18kPV)

- **Labels:** the box's labels are text VPs `7004` / `7007` / `700A`. Their initial text is in the LCD's `22_*` VP-memory
  file, not painted in the page image.
- **`trace18k.py` lists no VP for IR 113**, because the role field is a derived character. The link was proven by seeding each
  source byte and running the IR serializer `sub_0803c170` and the shadow filler `sub_08033d4c` on the same state.
- **Count:** `0x20009af8` = 1, 2, 3, 5 → IR 113 high byte and VP `50A6` high byte both carry the seeded value.
- **Phase:** `0x20009af5` = 1, 2, 3 → IR 113 bits 2-3 = 1, 2, 3 and VP `50A6` low byte = 1, 2, 3. A seed of 5 gives bits
  2-3 = 1 but VP = 5: the register masks to 2 bits, the LCD shows the whole byte.
- **Role:** `0x200089e0` bits 5-7 swept 0-7 against `0x20009afa` = 0-4. IR 113 bits 0-1 = 2 exactly when bit 5 is set. The
  `Role` text is `S` in the same cases and `P` otherwise, except `0x20009afa` = 0 → `N` and = 3 → `D`.

#### Names and terminology

- The Modbus PDF's phase letters R/S/T and the U/V/W of the HMI, the LCD and both manuals are the same three legs.
- `Role` P/S (18kPV LCD and manual), master/slave (Modbus PDF) and `Master`/`Slave` (12000XP HMI) mean the same.
- Single- vs three-phase is the 12000XP HMI's separate `Parallel Type`.

#### Conflicts

- **12000XP bits 0-1:** the Modbus PDF promises 1 master / 2 slave, but the register carries HR 112's system type for a
  master and 2 for every other role byte. The HMI's role text and the register agree only for slaves and for a master with
  HR 112 = 1. No screen renders the register's own bits, so the HMI can't back the Modbus PDF's meaning, and the firmware
  shows it doesn't hold for a master. A single unit sends 0, but every unit reads 2 until the DSP's first record 7, which explains
  a single unit seen with 2 (emulated with whole DSP frames, `tools/parlab/xp_parallel.py`).
- **6000XP bits 0-1** are packed the same way as on the 12000XP, but are rated `medium` on the 6000XP and `conflict` on the 12000XP.
- **6000XP home cells** say "manual only, untraced", but the LCD trace shows this information on the home screen, and bits 2-3
  and 8-15 are marked traced.

### HR 112 — SetSystemType

#### Labels by source (HR 112)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 112 SetSystemType | Modbus PDF p.20-21 | `SetSystemType` | system type: 0 non-parallel, 1 single-phase parallel (master), 2 slave, 3 three-phase parallel (master); range printed `0,1,2` |
|  | 12000XP HMI | `Set System Type:` Settings › Application p4/4 (Parallel Setting) | 0 `Not Parallel`, 1 `Single phase`, 2 `NULL`, 3 `Three  phase` |
|  | 12000XP manual p.55 | `Set System Type` (Fig 14.21) | Not Parallel / Single Phase Parallel / Three Phase Parallel, default Not Parallel; standby or fault only |
|  | 18kPV LCD | `Role` drop-down, parallel page (p56, p60) | 0 `2 x 208 master`, 1 `1 phase master`, 2 `Slave`, 3 `3 phase master` |
|  | 18kPV manual p.51, p.31, p.70, p.72; LCD Menu Map | `Role` | master or slave, one master per system, default `1 phase master`; 3-phase and 2x208 masters need several units |
|  | 6000XP LCD | setting 21 `Para` | 0 `noPL`, 1 `1PH`, 3 `3PH` |
|  | 6000XP manual p.46 | setting 21 `NoPL` / `1PH` / `3PH` | parallel type, default NoPL |
|  | Monitor Center Overview p.21, p.29 | `Set System Type` | one unit is master (`1 Phase Master` or `3 Phase Master`), the rest slaves; slave is the default |
|  | Monitor Center: 12000XP manual §16 p.67 | `Set System Type` | `No Parallel` single unit, `Single Phase Parallel` split-phase, `Three Phase Parallel`; standby or fault only |
|  | Monitor Center: 18kPV manual v2.4.2 p.43, p.48 | `Set Slaves or Master` / `Set System Type` | as the Overview |
|  | Monitor Center: 6000XP manual v1.6.3 p.28 | `Set System Type` | `1 Phase Master` for single phase, `3 Phase Master` for three phase |

| field | our description vs the Monitor Center |
|---|---|
| HR 112 SetSystemType | corrects: "slave by default" holds on no traced model (12000XP/6000XP default 0 = not parallel and have no slave value); adds: the codes, per-model sets and side-effects. The 12000XP chapter's standby-only rule is not enforced on the Modbus path |

#### Trace evidence (12000XP, HR 112)

- **Storage:** byte `0x2000c877` (`0x2000c85c+0x1b`).
- **Modbus end:** HR getter `sub_0801d48c` case 112 returns the byte raw. Write path (`sub_0801f596`) accepts only 0, 1, 3 (else exception 3), stores it, and then: for **0 or 1** forces HR 113 SetComposedPhase to `1`; for **1 or 3** sets HR 110 bit 3 (`ubBatShared`, word bit 19 at `+0x13`), sets **HR 176 = 9990** (999.0 kW, `0x2000cdd8` bits 16-31) and **HR 177 = 65534** (settings `+0xa9` = `0x2000c905`); for **0** clears `ubBatShared`, restores HR 176/177 from the runtime defaults `0x2000d0f4`/`0x2000d0f6` (240 / 15000) and sets `0x2000d890` bit 3. Settings `+0xa9` is HR 177 GenRatePower, not a role byte ([docs/52](../../../52-parallel-operation.md)). Dynamic: HR 112 = 1 → HR 176 reads 9990 and HR 177 reads 65534 ([`tools/parallel_probe.py`](../../../../tools/parallel_probe.py) `limits`).
- **HMI end:** row drawer `sub_0800a9f2` reads `+0x1b` and indexes option table `0x0802ad60` (4 × 13-char strings); its edit callback `sub_0800a898` writes `+0x1b` with the same side-effects (0 → phase `1`, Battery Shared off).
- **Render check:** seeded `+0x1b` = 0, 1, 2, 3 → p4 shows `Not Parallel`, `Single phase`, `NULL`, `Three  phase`.

#### Names and terminology (HR 112)

The Modbus PDF's "master/slave" wording has no counterpart on the 12000XP's HMI, which offers only Not / Single phase /
Three phase. The 18kPV's LCD does use master and slave.

### HR 113 — SetComposedPhase

#### Labels by source (HR 113)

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

#### Trace evidence (12000XP, HR 113)

- **Storage:** byte `0x2000c878` (`0x2000c85c+0x1c`).
- **Modbus end:** HR getter `sub_0801d48c` case 113 returns the byte raw. The write path (`sub_0801f596`) checks `+0x1b` (HR 112) first ([gating](#writes-and-side-effects-hr-113)). HR 112 writes of 0/1 force this byte to 1.
- **HMI end:** row drawer `sub_0800ab44` reads `+0x1c` and indexes option table `0x0802ad70` (4 × 8-char strings `NULL`, `U phase`, `V phase`, `W phase`); edit callback `sub_0800aa70` writes `+0x1c`.
- **Render check:** seeded (`+0x1b`, `+0x1c`) = (0,0), (1,2), (2,3), (3,1), (3,2), (3,3) → p4 shows `NULL`, `V phase`, `W phase`, `U phase`, `V phase`, `W phase`; the field draws with its edit underline only for system types 2 and 3.

#### Names and terminology (HR 113)

The Modbus PDF says `R/S/T` where the HMI, the 18kPV LCD and both manuals say `U/V/W`: the same three phases in order (1 = R = U, …).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

### IR 113 — ParallelInfo

- `tests/test_shared_battery_factory_only.py` (`make test-shared-battery`): HR 110 bit 3 and IR 4, 5, 95-97 on master and slave with one live battery bank.
- `tests/test_parallel_factory_only.py` (`make test-parallel`): two emulated 12000XPs, `0x205` on the master and `0x206` on the slave. The emulator probe [`tools/parallel_probe.py`](../../../../tools/parallel_probe.py) (`roles`) exercises it through the USART2 wire, but it is a script, not an asserted test.

- **Role source:** the tag-7 role/phase/address/count bytes are built by the DSP's tag builder (`CEAA-xx09` `FUN_00092110`, from the DSP's CAN role state `b426`: 1 master, 2 slave). Static, DSP decompilation; see [docs/52](../../../52-parallel-operation.md) §5.1.

### HR 112 — SetSystemType

- **`make test-parallel`:** HR 112 = 1 on two emulated units makes one master and one slave; settings then follow both ways. HR 110 bit 3 can be lost again right after: [docs/31 Q134](../../../31-factory-quirks.md).
- **Parallel settings sync:** HR 112 is block 0 @`0x1D` (DSP `ae14`); writing 1/3 sets HR 110 bit 3, the gate for sync groups 2+. Block 0 @`0x1D` read 0/1/3 for HR 112 = 0/1/3 (emulator). HR 112 is not adopted from peers: the DSP echoes its copy in tag 10, but `tools/parallel_probe.py sync 10 0x3c00` left HR 112 unchanged (factory ARM, emulator, not in `make test`). See [docs/52](../../../52-parallel-operation.md) §5.
- **DSP config-push (T10/T25):** SetSystemType is multi-target in the config frame — its bit0 contributes `0x08` to **block 0 @0x1c** (DSP `0xAD84` flags, the AC-charge-enable bit), and it also drives **block 3 @0x19** as a BE16 role lookup `{0→0x3a98, 1→0xfffe, 3→0xfffe}` (value 2 = slave is **not dongle-writable** in this image). *Resolved (docs/52):* block 3 @0x19 is **HR 177 GenRatePower** (BE16). HR 112 reaches it only because a write of 1/3 sets HR 177 = 65534 (`0xfffe`) and a write of 0 restores 15000 (`0x3a98`). A fresh-boot diff of HR 177 = 10000 vs 12000 moves exactly block 3 `0x19/0x1a`. So there is no role lookup. Ours doesn't emit it yet because it doesn't implement the HR 112 → HR 177 side-effect. The block-0 contribution's routing is verified ours==factory in [`test_dsp_push.py`](../../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`) and the encoding in [`test_dsp_config.c`](../../../../tests/test_dsp_config.c). See the [HR→push matrix](../../ARM-USART3-DSP/hr-push-matrix.md).
- **Flash persistence (T03):** HR 112 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../../tests/test_arm_sim.py)). (Value 2 = slave is gated/rejected on write — see `SETTINGS_MAP`.)

### HR 113 — SetComposedPhase

_No automated test exercises this register yet — a focused test is welcome._

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): on the XR 60, HR 112 went from low to high and HR 113 to medium.

### IR 113 — ParallelInfo

- An earlier version listed the 12000XP getter's source as open. It is traced to `0x2000d0e4`.
- 2026-12: 18kPV IR 113 traced to the home page's parallel box.
- 2026-12: 6000XP ParallelNum raised from high to very high by ARM-parity rule A.

### HR 112 — SetSystemType

- 12000XP: the write path was once described as loading a parallel-role constant into settings `+0xa9`. That word is HR 177
  GenRatePower ([docs/52](../../../52-parallel-operation.md)).
- 2026-12: the GridBOSS section was added.

### HR 113 — SetComposedPhase

None recorded.

- 2026-12: the GridBOSS section was added.
