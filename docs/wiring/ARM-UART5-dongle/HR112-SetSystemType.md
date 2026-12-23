# HR 112 — SetSystemType

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 112 | SetSystemType | Parallel system type | This unit's role in a parallel system. The codes depend on the model. **12000XP:** 0 = not parallel; 1 = single-phase; 3 = three-phase. A write also sets HR 110 bit 3, HR 113, HR 176 and HR 177. **18kPV:** 0 = 2 x 208 master; 1 = 1-phase master; 2 = slave; 3 = 3-phase master. A single unit uses 1, the manual's default. A write of 0 is refused, but 4 stores 0. **6000XP:** 0 = not parallel; 1 = single-phase; 3 = three-phase. | HMI trace |

## Behavior

- **The value sets differ per model:**

  | value | 12000XP, 6000XP | 18kPV |
  |---|---|---|
  | 0 | not parallel | `2 x 208 master` |
  | 1 | single-phase parallel | `1 phase master`, also a single unit |
  | 2 | refused | `Slave` |
  | 3 | three-phase parallel | `3 phase master` |

- **The 18kPV has no non-parallel value.** A single unit is set to 1.
- **On the 18kPV a write of 0 is refused**, and a write of 4 stores 0.
- **On the 12000XP a write also changes HR 110 bit 3, HR 113, HR 176 and HR 177**
  ([details](#writes-and-side-effects)).
- **HR 112/113 are settings; [IR 113](IR113-ParallelInfo.md) is the status.** They are different register spaces.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 112 | SetSystemType | enum | 1 | 0 | yes | very high | HMI 0, 1, 3; manual 0, 1, 3; Modbus 0, 1, 3 (0) |

- **Served from:** byte `0x2000c877`, raw.
- **Shown as:** `Set System Type:`, Settings › Application p4/4 (Parallel Setting), row 1. All four values rendered:
  `0` → `Not Parallel`, `1` → `Single phase`, `2` → `NULL` (a filler entry, not a real option), `3` → `Three  phase` (two
  spaces in the factory string).

### Writes and side-effects

Writes accept 0, 1 and 3; anything else gets exception 3. The value is persisted to config flash. A write also changes:

| register | HR 112 = 0 | HR 112 = 1 | HR 112 = 3 |
|---|---|---|---|
| HR 110 bit 3 (`ubBatShared`) | cleared | set | set |
| HR 113 SetComposedPhase | forced to 1 | forced to 1 | not forced |
| HR 176 | restored (240) | 9990 (999.0 kW) | 9990 (999.0 kW) |
| HR 177 | restored (15000) | 65534 | 65534 |

- **Wider write limits:** while HR 112 ≠ 0 the limits are system totals: HR 176 up to 9990, HR 177 up to 65534, and with
  battery sharing on HR 101/102 up to 3520 A ([docs/52](../../52-parallel-operation.md) §4).
- **No state check:** the 12000XP manual (p.55, p.67) allows the change only in standby or fault, but the Modbus write path
  doesn't enforce it (medium: manual only).
- **Parallel operation:** the units coordinate over a CAN bus, and a mismatch raises E008/E009/E010
  ([`IR060_063-FaultCode_WarningCode`](IR060_063-FaultCode_WarningCode.md)). The result is reported at
  [`IR113-ParallelInfo`](IR113-ParallelInfo.md).
- **What paralleling does *not* change:** no dongle register is dropped or refused on a slave. The getters and the writer
  never read the parallel role ([docs/52](../../52-parallel-operation.md) §2).

### Why these ratings

| attribute | basis |
|---|---|
| name | **very high:** HMI `Set System Type` + 12000XP manual p.55 (Fig 14.21, Application page 3/3) and p.67 (§16.2) + Modbus PDF p.20-21 |
| values 0, 1, 3 | **very high:** HMI (each rendered) + 12000XP manual p.55 + Modbus PDF |
| value 2 | **low:** Modbus PDF only (slave). The HMI shows `NULL`, the manual doesn't list it, and a write gets exception 3 |
| range | **high:** the HMI and the 12000XP manual give the same three values. The Modbus PDF prints `0,1,2` but its own list includes 3, a typo |
| default | **high:** a cold boot reads 0 = `Not Parallel`, as in the manual |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 112 113 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 112 | SetSystemType | enum | 1 | 0 | yes | very high | LCD 0-3; Modbus 1-4 |

- **Served from:** bits 4-5 of byte `0x200089e0`. The same byte holds HR 113 in bits 0-1 and an LCD-only `Para status` field
  (Data › Other, VP `50A9`) in bits 2-3.
- **Shown as:** VP `511A`, parallel page (p56, p60 editable; p57-p59, p61 shown) `Role` drop-down: 0 `2 x 208 master`,
  1 `1 phase master`, 2 `Slave`, 3 `3 phase master` (icons 372-375).
- **Proof of the LCD link:** VP `511A` = bits 4-5 of `0x200089e0` and VP `511B` (HR 113) = bits 0-1, seeded with
  `tools/dwin_vp_trace.py`'s emulator: byte `0x10`/`0x20`/`0x30` → `511A` = 1/2/3, `511B` = 0; byte 1/2/3 → `511A` = 0,
  `511B` = 1/2/3. The HR bank serializer serves HR 112 from the same byte.
- **Writes:** 1, 2 and 3 store as-is. 0 is refused. 4 is accepted and stores 0, because only the low two bits of the value are
  kept. So over the dongle role 0 can only be reached by writing 4 ([Q18](../../31-factory-quirks.md)).

### Why these ratings (18kPV)

| attribute | basis |
|---|---|
| name, values 1-3 | **very high:** the LCD, the 18kPV manual and the Modbus PDF agree. Value 1 is the single-unit and 1-phase-parallel master, matching the Modbus PDF's "1-phase parallel (master)" |
| value 0 | **high:** `2 x 208 master` on the LCD and in the 18kPV manual. The Modbus PDF's 0 = non-parallel doesn't apply to this model |

**What the 18kPV manual says about the roles:**

- p.51 (Advanced Settings): `Role` picks Master or Slave, only one Master per system, default `1 phase master`.
- p.31 (parallel set-up): set one unit to "1 phase primary" and the others to "Slave".
- p.70 (fault table, Para master loss): a single-unit system should be set to "1 phase Master".
- p.72 (alarm table, Para phase loss): a "3-phase Master" needs ≥ 3 units, a "2x 208 Master" ≥ 2 units on grid L1/L2/L3.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 112 | SetSystemType | enum | 1 | 0 | yes | very high | LCD 0, 1, 3; manual 0, 1, 3; Modbus 0, 1, 3 (0) |

### Where each register lives (6000XP)

- **Served from:** byte `0x200063c7` raw.
- **Shown as:** setting 21 `Para`, first view: seeding the byte with 0 shows `noPL`, 1 `1PH`, 3 `3PH`; 2, 4 and 5 show nothing
  (`tools/seg6k.py`).
- **6000XP manual p.46:** setting 21, parallel type `NoPL`/`1PH`/`3PH`, default NoPL. It doesn't give the code values.
- **Writes** (`tools/write6k.py`): 0, 1 and 3 are accepted, 2 is refused.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 112 | **very high:** LCD trace + 6000XP manual p.46 (the same three types, default NoPL) + Modbus PDF, whose non-parallel / single-phase / three-phase values match the traced 0/1/3, as on the 12000XP HMI |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 112 | SetSystemType | enum | 1 | 0 | no | low | Modbus 1-4 (1) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 112 | `0x2000d664` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 112 | **low:** Modbus PDF only for the values. The value reaches the DSP as the parallel-role bits, and the write limits fit an enum |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 112 | SetSystemType | — | — | — | no | n/a (inherited) | Modbus 17-17 (17) |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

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

### Trace evidence (12000XP)

- **Storage:** byte `0x2000c877` (`0x2000c85c+0x1b`).
- **Modbus end:** HR getter `sub_0801d48c` case 112 returns the byte raw. Write path (`sub_0801f596`) accepts only 0, 1, 3 (else exception 3), stores it, and then: for **0 or 1** forces HR 113 SetComposedPhase to `1`; for **1 or 3** sets HR 110 bit 3 (`ubBatShared`, word bit 19 at `+0x13`), sets **HR 176 = 9990** (999.0 kW, `0x2000cdd8` bits 16-31) and **HR 177 = 65534** (settings `+0xa9` = `0x2000c905`); for **0** clears `ubBatShared`, restores HR 176/177 from the runtime defaults `0x2000d0f4`/`0x2000d0f6` (240 / 15000) and sets `0x2000d890` bit 3. Settings `+0xa9` is HR 177 GenRatePower, not a role byte ([docs/52](../../52-parallel-operation.md)). Dynamic: HR 112 = 1 → HR 176 reads 9990 and HR 177 reads 65534 ([`tools/parallel_probe.py`](../../../tools/parallel_probe.py) `limits`).
- **HMI end:** row drawer `sub_0800a9f2` reads `+0x1b` and indexes option table `0x0802ad60` (4 × 13-char strings); its edit callback `sub_0800a898` writes `+0x1b` with the same side-effects (0 → phase `1`, Battery Shared off).
- **Render check:** seeded `+0x1b` = 0, 1, 2, 3 → p4 shows `Not Parallel`, `Single phase`, `NULL`, `Three  phase`.

### Names and terminology

The Modbus PDF's "master/slave" wording has no counterpart on the 12000XP's HMI, which offers only Not / Single phase /
Three phase. The 18kPV's LCD does use master and slave.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Parallel settings sync:** HR 112 is block 0 @`0x1D` (DSP `ae14`); writing 1/3 sets HR 110 bit 3, the gate for sync groups 2+. Block 0 @`0x1D` read 0/1/3 for HR 112 = 0/1/3 (emulator). HR 112 is not adopted from peers: the DSP echoes its copy in tag 10, but `tools/parallel_probe.py sync 10 0x3c00` left HR 112 unchanged (factory ARM, emulator, not in `make test`). See [docs/52](../../52-parallel-operation.md) §5.
- **DSP config-push (T10/T25):** SetSystemType is multi-target in the config frame — its bit0 contributes `0x08` to **block 0 @0x1c** (DSP `0xAD84` flags, the AC-charge-enable bit), and it also drives **block 3 @0x19** as a BE16 role lookup `{0→0x3a98, 1→0xfffe, 3→0xfffe}` (value 2 = slave is **not dongle-writable** in this image). *Resolved (docs/52):* block 3 @0x19 is **HR 177 GenRatePower** (BE16). HR 112 reaches it only because a write of 1/3 sets HR 177 = 65534 (`0xfffe`) and a write of 0 restores 15000 (`0x3a98`). A fresh-boot diff of HR 177 = 10000 vs 12000 moves exactly block 3 `0x19/0x1a`. So there is no role lookup. Ours doesn't emit it yet because it doesn't implement the HR 112 → HR 177 side-effect. The block-0 contribution's routing is verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`) and the encoding in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md).

- **Flash persistence (T03):** HR 112 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)). (Value 2 = slave is gated/rejected on write — see `SETTINGS_MAP`.)

## History

- 12000XP: the write path was once described as loading a parallel-role constant into settings `+0xa9`. That word is HR 177
  GenRatePower ([docs/52](../../52-parallel-operation.md)).
- 2026-12: the GridBOSS section was added.
