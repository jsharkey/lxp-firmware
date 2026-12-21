# HR 112 — SetSystemType

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | values |
|---|---|---|
| HR 112 | SetSystemType | 0 non-parallel, 1 1-phase parallel (master), 2 slave (not writable on the 12000XP; HMI shows `NULL`), 3 3-phase parallel (master) |

## Side-effects of writing

**Parallel-system role.** Persisted to config flash; coordinates the
parallel-operation behaviour (reported back on the input side at
[`IR113-ParallelInfo`](IR113-ParallelInfo.md)). Parallel coordination
between inverters uses a CAN bus; a mismatch raises E008/E009/E010
([`IR060_063-FaultCode_WarningCode`](IR060_063-FaultCode_WarningCode.md)).
**Note space split:** HR 112/113 (settings) vs IR 113 (status).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 112 | SetSystemType | Parallel system type | — (enum) | 1 | 0 | yes | very high (HMI `Set System Type` 0/1/3 + 12000XP manual p.55 + Modbus PDF); value 2 low (Modbus PDF only) | yes | very high (LCD `Role` 1 `1 phase master`, 2 `Slave`, 3 `3 phase master` + 18kPV manual p.51, p.70, p.72 + Modbus PDF); value 0 high (LCD and 18kPV manual `2 x 208 master`; the Modbus PDF's 0 = non-parallel doesn't apply); a write of 0 is refused, and 4 stores 0 | yes | very high (LCD trace: setting 21 `Para`, first view: seeding byte `0x200063c7` with 0 shows `noPL`, 1 `1PH`, 3 `3PH`; 2, 4 and 5 show nothing. 0/1/3 are the Modbus PDF's non-parallel / single-phase / three-phase values (as on the 12000XP HMI); 6000XP manual p.46 setting 21 parallel type `NoPL`/`1PH`/`3PH`, default NoPL; code values not given; Modbus PDF agrees; served from byte `0x200063c7` raw; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 0, 1 and 3 (2 is refused), the LCD's `noPL`/`1PH`/`3PH`) | HMI trace | — | — | — |

Enum (register value → HMI text, all four rendered): `0` → `Not Parallel`, `1` → `Single phase`,
`2` → `NULL` (placeholder; not a real option), `3` → `Three  phase` (two spaces in the factory string).

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| HR 112 SetSystemType | Parallel role / system type, enum, with per-model value sets. 12000XP and 6000XP: 0 not parallel (default), 1 single-phase parallel, 3 three-phase parallel; 2 (slave) is refused. 18kPV: 0 `2 x 208 master`, 1 `1 phase master` (also a single unit), 2 slave, 3 `3 phase master`; a write of 0 is refused (4 stores 0). On the 12000XP a write also sets HR 110 bit 3, HR 113, HR 176 and HR 177. | corrects: "slave by default" holds on no traced model (12000XP/6000XP default 0 = not parallel and have no slave value); adds: the codes, per-model sets and side-effects. The 12000XP chapter's standby-only rule is not enforced on the Modbus path |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| SetSystemType (HR 112) | name | `SetSystemType`, system type (Modbus PDF p.20-21) | `Set System Type:` Settings › Application p4/4 (Parallel Setting), row 1 | `Set System Type` (12000XP manual p.55, Fig 14.21, Application page 3/3); §16.2 (12000XP manual p.67) | very high |
|  | value 0 | no parallel (non-parallel system) | `Not Parallel` (rendered) | Not Parallel | very high |
|  | value 1 | single-phase parallel (master) | `Single phase` (rendered) | Single Phase Parallel | very high |
|  | value 2 | slave | `NULL` (rendered) — a filler entry in the option table | not listed | low (Modbus PDF only; Modbus write of 2 → exception 3) |
|  | value 3 | three-phase parallel (master) | `Three  phase` (rendered) | Three Phase Parallel | very high |
|  | range | printed `0,1,2` but the text lists 3 as well | write accepts {0, 1, 3} | three options: Not / Single Phase / Three Phase Parallel (12000XP manual p.55) | high (HMI + 12000XP manual give the same three values; the Modbus PDF's printed range `0,1,2` contradicts its own list, a typo noted below) |
|  | default | — | `Not Parallel` (cold-boot, HR 112 reads 0) | Not Parallel | high |
|  | write gating | — | no state check in the Modbus write path | only in standby or fault (12000XP manual p.55, p.67) | medium (12000XP manual only; not enforced on the Modbus path in this image) |

### Trace evidence

- **Storage:** byte `0x2000c877` (`0x2000c85c+0x1b`).
- **Modbus end:** HR getter `sub_0801d48c` case 112 returns the byte raw. Write path (`sub_0801f596`) accepts only 0, 1, 3 (else exception 3), stores it, and then: for **0 or 1** forces HR 113 SetComposedPhase to `1`; for **1 or 3** sets HR 110 bit 3 (`ubBatShared`, word bit 19 at `+0x13`), sets **HR 176 = 9990** (999.0 kW, `0x2000cdd8` bits 16-31) and **HR 177 = 65534** (settings `+0xa9` = `0x2000c905`); for **0** clears `ubBatShared`, restores HR 176/177 from the runtime defaults `0x2000d0f4`/`0x2000d0f6` (240 / 15000) and sets `0x2000d890` bit 3. *Correction (docs/52):* this used to say "loads a parallel-role constant into `+0xa9`". Settings `+0xa9` is HR 177 GenRatePower, not a role byte. Dynamic: HR 112 = 1 → HR 176 reads 9990 and HR 177 reads 65534 ([`tools/parallel_probe.py`](../../../tools/parallel_probe.py) `limits`).
- **HMI end:** row drawer `sub_0800a9f2` reads `+0x1b` and indexes option table `0x0802ad60` (4 × 13-char strings); its edit callback `sub_0800a898` writes `+0x1b` with the same side-effects (0 → phase `1`, Battery Shared off).
- **Render check:** seeded `+0x1b` = 0, 1, 2, 3 → p4 shows `Not Parallel`, `Single phase`, `NULL`, `Three  phase`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 112 113 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 112 | bits 4-5 of byte `0x200089e0` | `511A` | parallel page (p56, p60 editable; p57-p59, p61 shown) `Role` drop-down |

**The LCD's role list:**

| value | LCD option |
|---|---|
| 0 | 2 x 208 master |
| 1 | 1 phase master |
| 2 | Slave |
| 3 | 3 phase master |

There's no "non-parallel" option, which is what the Modbus PDF calls 0. On the 12000XP, 0 = not parallel and 2 is unwritable.

**Proof of the LCD link:** VP `511A` = bits 4-5 of `0x200089e0`, VP `511B` (HR 113) = bits 0-1 (seeded with `tools/dwin_vp_trace.py`'s emulator: byte `0x10`/`0x20`/`0x30` → `511A` = 1/2/3, `511B` = 0; byte 1/2/3 → `511A` = 0, `511B` = 1/2/3). The HR bank serializer serves HR 112 from the same byte. Icons 372-375 read `2 x 208 master`, `1 phase master`, `Slave`, `3 phase master`.

**18kPV manual agrees with the LCD on all four roles:**
- 18kPV manual p.51 (Advanced Settings): `Role` picks Master or Slave, only one Master per system, default `1 phase master`;
- 18kPV manual p.31 (parallel set-up): set one unit to "1 phase primary" and the others to "Slave";
- 18kPV manual p.70 (fault table, Para master loss): a single-unit system should be set to "1 phase Master";
- 18kPV manual p.72 (alarm table, Para phase loss): a "3-phase Master" needs ≥ 3 units, a "2x 208 Master" ≥ 2 units on grid L1/L2/L3.

So value 1 is the single-unit and 1-phase-parallel master on the 18kPV, matching the Modbus PDF's "1-phase parallel (master)". Values 1-3 agree across LCD, 18kPV manual and Modbus PDF (**very high**). Value 0 is `2 x 208 master` on the LCD and in the 18kPV manual, not the Modbus PDF's "non-parallel". The model's own two sources agree, so it's **high**, and the Modbus PDF meaning is noted below.

**Writes:** 1, 2 and 3 store as-is. 0 is refused. 4 is accepted and stores 0, because only the low two bits of the value are kept. So over the dongle the role 0 (`2 x 208 master`) can only be reached by writing 4. Recorded as [Q18](../../31-factory-quirks.md).

The same byte holds HR 113 in bits 0-1 and an LCD-only `Para status` field (Data › Other, VP `50A9`) in bits 2-3.

### Terminology / discrepancies

- **12000XP:** the Modbus PDF's "master/slave" wording has no HMI counterpart: the HMI offers only Not / Single phase / Three phase; the slave value 2 renders `NULL`.
- **18kPV:** value 0 means `2 x 208 master` (LCD + 18kPV manual), not the Modbus PDF's non-parallel; there is no non-parallel value, and a single unit is set to 1. The Modbus PDF's range cell prints `0,1,2` though its list includes 3.
- Side-effect to know downstream: writing HR 112 **also changes HR 110 bit 3, HR 113, HR 176 and HR 177**. While HR 112 ≠ 0 the write limits widen to system totals: HR 176 up to 9990, HR 177 up to 65534, and with battery sharing on HR 101/102 up to 3520 A ([docs/52](../../52-parallel-operation.md) §4).
- **What paralleling does *not* change (12000XP):** no dongle register is dropped or refused on a slave. The getters and the writer never read the parallel role ([docs/52](../../52-parallel-operation.md) §2).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Parallel settings sync:** HR 112 is block 0 @`0x1D` (DSP `ae14`); writing 1/3 sets HR 110 bit 3, the gate for sync groups 2+. Block 0 @`0x1D` read 0/1/3 for HR 112 = 0/1/3 (emulator). HR 112 is not adopted from peers: the DSP echoes its copy in tag 10, but `tools/parallel_probe.py sync 10 0x3c00` left HR 112 unchanged (factory ARM, emulator, not in `make test`). See [docs/52](../../52-parallel-operation.md) §5.
- **DSP config-push (T10/T25):** SetSystemType is multi-target in the config frame — its bit0 contributes `0x08` to **block 0 @0x1c** (DSP `0xAD84` flags, the AC-charge-enable bit), and it also drives **block 3 @0x19** as a BE16 role lookup `{0→0x3a98, 1→0xfffe, 3→0xfffe}` (value 2 = slave is **not dongle-writable** in this image). *Resolved (docs/52):* block 3 @0x19 is **HR 177 GenRatePower** (BE16). HR 112 reaches it only because a write of 1/3 sets HR 177 = 65534 (`0xfffe`) and a write of 0 restores 15000 (`0x3a98`). A fresh-boot diff of HR 177 = 10000 vs 12000 moves exactly block 3 `0x19/0x1a`. So there is no role lookup. Ours doesn't emit it yet because it doesn't implement the HR 112 → HR 177 side-effect. The block-0 contribution's routing is verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`) and the encoding in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md).

- **Flash persistence (T03):** HR 112 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)). (Value 2 = slave is gated/rejected on write — see `SETTINGS_MAP`.)

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 112 | SetSystemType | byte `0x200063c7` raw | `0` | p.46 setting 21 parallel type `NoPL`/`1PH`/`3PH`, default NoPL; code values not given |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 112 | SetSystemType | setting 21 `Para`, first view: seeding byte `0x200063c7` with 0 shows `noPL`, 1 `1PH`, 3 `3PH`; 2, 4 and 5 show nothing. 0/1/3 are the Modbus PDF's non-parallel / single-phase / three-phase values (as on the 12000XP HMI) |
