# HR 113 — SetComposedPhase

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | values |
|---|---|---|
| HR 113 | SetComposedPhase | 1 R/U, 2 S/V, 3 T/W (phase assignment in a parallel system); 0 = unset (HMI `NULL`) |

## Side-effects of writing

**Assigns this unit's phase** in a 3-phase parallel system. Persisted to config
flash. **Do not confuse with IR 113** (ParallelInfo status) — different register
space, unrelated meaning (the "space split", [index](registers.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 113 | SetComposedPhase | Composed (output) phase in a parallel system | — (enum) | 1 | 0 | yes | high (1/2/3; PDF names the phases differently) | — | — | HMI trace |

Enum (register value → HMI text, all four rendered): `0` → `NULL`, `1` → `U phase`, `2` → `V phase`, `3` → `W phase`.

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| SetComposedPhase (HR 113) | name | `SetComposedPhase`, composed phases in parallel system (protocol p.21) | `Set Composed Phase:` Settings › Application p4/4, row 2 | `Set Composed Phase` (p.55, Fig 14.21); §16.2 (p.67-68) | very high |
|  | values 1/2/3 | `1-R 2-S 3-T` | `U phase` / `V phase` / `W phase` (rendered) | Phase U / Phase V / Phase W | high (HMI = manual; PDF uses R/S/T letters for the same three phases) |
|  | value 0 | outside range 1-3 | `NULL` (rendered) | — | medium (firmware only; not writable) |
|  | default | — | `U phase` (cold-boot, HR 113 reads 1) | Phase U | high |
|  | write gating | range 1-3 | Modbus write accepted **only** when HR 112 = 3 (values 1-3) or HR 112 = 1 (value 1 only); otherwise exception 3. On the HMI the field shows its edit underline only when HR 112 is 2 or 3 (not for 0 or 1) | only in standby / fault | high (firmware + render) |

### Trace evidence

- **Storage:** byte `0x2000c878` (`0x2000c85c+0x1c`).
- **Modbus end:** HR getter `sub_0801d48c` case 113 returns the byte raw. The write path (`sub_0801f596`) checks `+0x1b` (HR 112) first, as in the gating row. HR 112 writes of 0/1 force this byte to 1.
- **HMI end:** row drawer `sub_0800ab44` reads `+0x1c` and indexes option table `0x0802ad70` (4 × 8-char strings `NULL`, `U phase`, `V phase`, `W phase`); edit callback `sub_0800aa70` writes `+0x1c`.
- **Render check:** seeded (`+0x1b`, `+0x1c`) = (0,0), (1,2), (2,3), (3,1), (3,2), (3,3) → p4 shows `NULL`, `V phase`, `W phase`, `U phase`, `V phase`, `W phase`; the field draws with its edit underline only for system types 2 and 3.

### Terminology / discrepancies

- PDF `R/S/T` vs HMI and manual `U/V/W` — same three phases in order (1 = R = U, …).
- **Explains the write-sweep result** ([docs/31](../../31-factory-quirks.md)): HR 113 "rejects every value in the bare-boot state" because the bare boot has HR 112 = 0 (not parallel). Set HR 112 = 3 first.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

_No automated test exercises this register yet — a focused test is welcome._
