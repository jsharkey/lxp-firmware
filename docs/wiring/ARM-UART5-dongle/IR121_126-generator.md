# IR 121-126 — generator telemetry

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | source | classification |
|---|---|---|---|---|
| IR 121 | GenVolt | 0.1 V | safety bank `+0x28` — **the VacS word** | **live mirror** (= IR 13) |
| IR 122 | GenFreq | 0.01 Hz | safety bank `+0x62` | live telemetry |
| IR 123 | GenPower | (spec 1 W) | `0x2000d70a` — **a free-running seconds counter** on ceaa-07xx | **not generator power** (see correction) |
| IR 124 | Egen_day | (spec 0.1 kWh) | `(0x2000db49 << 8) \| 0x2000db51` — two status bytes | **not an energy counter** |
| IR 125-126 | Egen_all L/H | (spec 0.1 kWh) | low / high half of the 32-bit ARM health/status word `0x2000d890` | **status word, not energy** |

## Where the data comes from

**Generator voltage (IR 121): a live mirror of VacS (IR 13).** Both are served from
the *same* safety-bank word `+0x28` — the generator input shares the grid S-phase
sense on this image, so **IR 121 == IR 13**. Verified empirically (T26): feeding a
USART2 tag-2 frame carrying `grid_s` at frame `+0x23` makes IR 121 and IR 13 both read
the fed value on the factory image (`ceaa-07xx`), and our firmware now serves the same
mirror ([`safety_cpu.c`](../../../src/safety/safety_cpu.c) `PUT(IR_GEN_VOLT, +0x28)`).
This corrects the earlier "shared w/ VacS" note from an inference to a proven mirror.

**Generator frequency (IR 122): the safety bank** `+0x62`
([`docs/33`](../../33-usart2-telemetry-bank.md)).

> **Correction (provenance pass, getter disassembly):** on ceaa-07xx **IR 123-126 are
> not generator power/energy.** The getter `sub_0801deec` serves:
> - **IR 123** = `0x2000d70a` (`0x2000d6f0+0x1a`) raw; its only writer `sub_08018bc0`
>   increments it in lock-step with the ARM calendar's seconds byte `0x2000d850` — a
>   16-bit uptime-seconds counter (inferred from the code; not black-box timed).
> - **IR 124** = `0x2000db49 << 8 | 0x2000db51`: high byte copied from a USART2
>   frame byte by the distributor `sub_08025ab8` (`0x08025f56`), low byte = the
>   config-flash writer's per-slot failure bits (`sub_0801ce32`, docs/23).
> - **IR 125 / IR 126** = low / high 16 bits of `0x2000d890`, the ARM health/request
>   word (bit 10 version-OK, bit 13 DSP-link health, bit 24 AC-First window active —
>   docs/25, docs/30). So IR 126 bit 8 *is* `d890` bit 24 served directly.
> The paragraph below records the earlier black-box view; its "persisted accumulator"
> reading of IR 125 is superseded — it is the low half of `d890`.

**Power/energy (IR 123/124/125): ARM-computed / accumulated**, *not* reachable through
telemetry ingest alone — on a quiescent image (no generator running) IR 123 (GenPower)
and IR 124 (Egen_day) read **0**, while IR 125 (Egen_all L) reads back the **persisted**
accumulator from config flash. A parity test for these needs the generator-charge path
active + the energy accumulator exercised (relate to the IR 28-59 energy counters and
T16 generator work) — a characterized hand-off, not yet a vectored test.

Note IR 126 doubles as a status word in ceaa-07xx (bit 8 = AC-First window active) — a
space/usage nuance flagged in [`docs/25`](../../25-modbus-register-spaces.md); on a
quiescent image IR 126 reads the `da3a` status mirror (e.g. `0x10`), **not** the
energy-high word, so do not assume IR 126 is purely generator energy for this image.
(Getter trace: IR 126 = `0x2000d890 >> 16`; the `da3a` bit-4 mirror docs/25 describes
is a parallel telemetry copy, not the word the IR 126 getter reads.)

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 121 | GenVolt | Generator voltage | V | 0.1 | 1 | yes | very high | — | — | HMI trace |
| IR 122 | GenFreq | Generator frequency | Hz | 0.01 | 2 (HMI shows 1) | yes | very high | — | — | HMI trace |
| IR 123 | GenPower | (PDF: generator power) — uptime seconds counter on 12000XP | s | 1 | 0 | no | conflict | — | — | firmware trace |
| IR 124 | Egen_day | (PDF: daily generator energy) — two status bytes on 12000XP | — | — | — | no | conflict | — | — | firmware trace |
| IR 125 | Egen_all L | (PDF: total generator energy low) — ARM health word `d890` bits 0-15 | bitfield | — | — | no | conflict | — | — | firmware trace |
| IR 126 | Egen_all H | (PDF: total generator energy high) — `d890` bits 16-31; bit 8 = AC-First window active | bitfield | — | — | no | conflict (bit 8: medium, black-box + firmware) | — | — | firmware trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| GenVolt (IR 121) | name | `GenVolt`, generator voltage (protocol p.11) | `Vgen:` Data › Grid p1 row 3; overview area (6) voltage under the generator icon (IR 77 bit 0 = 1) | `Vgen` generator voltage (p.50, Fig 14.9); area 6 (p.44) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp on both (`237.8V`) | V | very high |
| GenFreq (IR 122) | name | `GenFreq`, generator frequency (protocol p.11) | `Fgen:` Data › Grid p1 row 3 (right); overview area (6) frequency in the generator branch | `Fgen` generator frequency (p.50, Fig 14.9) | very high |
|  | unit / scale | 0.01 Hz | register raw 0.01 Hz; Data tab RAM ÷10 **truncated** (`5987 → 59.8Hz`); overview `(RAM+5)/10` **rounded** (`59.9Hz`) | Hz | very high |
| GenPower (IR 123) | name / unit | `GenPower`, W (protocol p.11) | not rendered; the overview's generator-branch power is **IR 27's word** (`0x2000d118`), not this one | "generator … input power" in area 6 (p.44) — that is Pimport's word | conflict |
| Egen_day (IR 124) | name / unit | 0.1 kWh (protocol p.11) | not rendered (Grid p2 lists no Egen rows) | not mentioned | conflict |
| Egen_all (IR 125/126) | name / unit | 0.1 kWh, 32-bit L/H (protocol p.11) | not rendered | not mentioned | conflict |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` cases at `0x0801e9b8…0x0801e9f4`: 121 = `[0x2000ce5c+0x28]` (`0x2000ce84`, same word as IR 13); 122 = `[+0x62]` (`0x2000cebe`); 123 = `[0x2000d6f0+0x1a]`; 124 = `db49<<8 | db51`; 125 = `u32 [0x2000d890]` truncated to 16 bits; 126 = `[0x2000d890] >> 16`.
- **HMI end:** Grid-tab rows `Vgen:` ← `0x2000ce84` raw (fmt 0), `Fgen:` ← `0x2000cebe` ÷10 (fmt 10). Overview `sub_0800b51c` generator branch (IR 77 bit 0 set) prints `+0x28` / `(+0x62 + 5)/10`.
- **Render check** (seeds injected at draw entry): `ce84=2378`, `cebe=5987` → `Vgen: 237.8V`, `Fgen: 59.8Hz`; overview with `d0e6=1` → generator icon, `59.9Hz`, `237.8V`.

### Terminology / discrepancies

- PDF `GenVolt`/`GenFreq` = HMI `Vgen`/`Fgen` = manual "generator voltage/frequency".
- IR 121 duplicates IR 13 (PDF `VacS`); see [IR012_014](IR012_014-VacR_VacS_VacT.md).
- **IR 123-126:** the PDF's generator power/energy meanings do not hold on ceaa-07xx; do not publish them as W / kWh for the 12000XP. Generator power drawn shows up in IR 27 (`Ptouser`) while IR 77 bit 0 = 1.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 122 (Fgen):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`gen_freq`), asserted by `test_safety_cpu_telemetry_reaches_modbus`.
- **IR 126 bit 8 (AC-First active):** [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_modbus_acfirst_window_tracks_rtc` — the only externally observable AC-First signal, swept across the window edges vs the RTC.
- **IR 121 (Vgen):** the live mirror of IR 13 — [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_gen_volt_mirrors_grid_s` feeds a USART2 tag-2 frame and asserts IR 121 == IR 13 == the fed grid_s, on **both** images (factory oracle + ours).
- **IR 123 / 124 / 125 (spec GenPower, Egen day/all; on ceaa-07xx a seconds counter, two status bytes, and the low half of `d890`):** _no focused test; a parity test should target the real sources named in the correction above — test welcome._
