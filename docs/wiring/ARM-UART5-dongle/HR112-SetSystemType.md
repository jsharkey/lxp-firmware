# HR 112 — SetSystemType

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

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 112 | SetSystemType | Parallel system type | — (enum) | 1 | 0 | yes | very high (0/1/3); value 2 low | no | conflict (values: LCD `Role` 0 `2 x 208 master`, 1 `1 phase master`, 2 `Slave`, 3 `3 phase master`; PDF 0 = non-parallel; a write of 0 is refused, and 4 stores 0) | HMI trace |

Enum (register value → HMI text, all four rendered): `0` → `Not Parallel`, `1` → `Single phase`,
`2` → `NULL` (placeholder; not a real option), `3` → `Three  phase` (two spaces in the factory string).

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| SetSystemType (HR 112) | name | `SetSystemType`, system type (protocol p.20-21) | `Set System Type:` Settings › Application p4/4 (Parallel Setting), row 1 | `Set System Type` (p.55, Fig 14.21, Application page 3/3); §16.2 (p.67) | very high |
|  | value 0 | no parallel (non-parallel system) | `Not Parallel` (rendered) | Not Parallel | very high |
|  | value 1 | single-phase parallel (master) | `Single phase` (rendered) | Single Phase Parallel | very high |
|  | value 2 | slave | `NULL` (rendered) — a filler entry in the option table | not listed | low (PDF only; Modbus write of 2 → exception 3) |
|  | value 3 | three-phase parallel (master) | `Three  phase` (rendered) | Three Phase Parallel | very high |
|  | range | printed `0,1,2` but the text lists 3 as well | write accepts {0, 1, 3} | — | conflict (PDF range typo vs its own list; firmware: 0/1/3) |
|  | default | — | `Not Parallel` (cold-boot, HR 112 reads 0) | Not Parallel | high |
|  | write gating | — | no state check in the Modbus write path | only in standby or fault | medium (manual only; not enforced on the Modbus path in this image) |

### Trace evidence

- **Storage:** byte `0x2000c877` (`0x2000c85c+0x1b`).
- **Modbus end:** HR getter `sub_0801d48c` case 112 returns the byte raw. Write path (`sub_0801f596`) accepts only 0, 1, 3 (else exception 3), stores it, and then: for **0 or 1** forces HR 113 SetComposedPhase to `1`; for **1 or 3** sets HR 110 bit 3 (`ubBatShared`, word bit 19 at `+0x13`) and loads a parallel-role constant into `+0xa9`; for **0** clears `ubBatShared`.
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

There's no "non-parallel" option, which is what the PDF calls 0. On the 12000XP, 0 = not parallel and 2 is unwritable.

**Writes:** 1, 2 and 3 store as-is. 0 is refused. 4 is accepted and stores 0, because only the low two bits of the value are kept. So over the dongle the role 0 (`2 x 208 master`) can only be reached by writing 4. Recorded as [Q18](../../31-factory-quirks.md).

The same byte holds HR 113 in bits 0-1 and an LCD-only `Para status` field (Data › Other, VP `50A9`) in bits 2-3.

### Terminology / discrepancies

- PDF "master/slave" wording has no HMI counterpart: the HMI offers only Not / Single phase / Three phase; the slave value 2 renders `NULL`.
- Side-effect to know downstream: writing HR 112 **also changes HR 110 bit 3 and HR 113**.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **DSP config-push (T10/T25):** SetSystemType is multi-target in the config frame — its bit0 contributes `0x08` to **block 0 @0x1c** (DSP `0xAD84` flags, the AC-charge-enable bit), and it also drives **block 3 @0x19** as a BE16 role lookup `{0→0x3a98, 1→0xfffe, 3→0xfffe}` (value 2 = slave is **not dongle-writable** in this image). The block-3 target is **not emitted by ours** — ours is a non-parallel design and the lookup's parallel-role semantics are unresolved; emitting a master/3ph code would be wrong for ours, so it is intentionally left out. The block-0 contribution's routing is verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`) and the encoding in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md).

- **Flash persistence (T03):** HR 112 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)). (Value 2 = slave is gated/rejected on write — see `SETTINGS_MAP`.)
