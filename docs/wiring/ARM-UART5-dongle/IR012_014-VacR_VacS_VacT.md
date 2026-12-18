# IR 12-14 — VacR / VacS / VacT (grid voltage)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | bank offset |
|---|---|---|---|---|
| IR 12 | VacR (grid, `Vgrid`) | 0.1 V | 0-65535 | `BANK+0x20` |
| IR 13 | VacS | 0.1 V | 0-65535 | `BANK+0x28` — on the 12000XP this is the word the HMI shows as **`Vgen`** (generator voltage); same RAM as IR 121 |
| IR 14 | VacT | (spec 0.1 V) | 0-65535 | `BANK+0xb6` **with bit 10 overwritten** by the ARM gen-charge-active flag — a status/flags word on this image, not a voltage (see below) |

## Where the data comes from

**The USART2 bank — the safety CPU's own grid-voltage measurement**, relayed to
the ARM over USART2 at the offsets above
([`docs/33`](../../33-usart2-telemetry-bank.md),
[`docs/wiring/ARM-USART2`](../../wiring/ARM-USART2-safety.md)). Not DSP-relayed; the safety
CPU samples the grid independently ([`docs/29`](../../29-safety-cpu.md)). IR 13's
offset `BANK+0x28` is also read for generator voltage (IR 121).

> **Corrections from the provenance trace (ceaa-07xx):**
> - **IR 13 is not an L2 / split-phase leg voltage on this image.** The HMI's
>   `VgridL1N`/`VgridL2N` rows come from `BANK+0x2c`/`+0x2e` (served as IR 193/194);
>   `BANK+0x28` is rendered only as **`Vgen`** (Data › Grid) and as the voltage under the
>   generator icon on the overview. So IR 13 == IR 121 == generator-port voltage.
> - **IR 14 is not a plain voltage on this image.** The getter serves `BANK+0xb6` with
>   bit 10 replaced by `0x2000d9ca` bit 3 (generator-charge-active, docs/18 / HR194-198),
>   and the gen-charge logic `sub_08035050` tests `BANK+0xb6` **bit 11** as a DSP/safety
>   confirmation flag. Nothing on the HMI renders it. Treat IR 14 as a status word on the
>   12000XP (meaning of the other bits open); a 3-phase "T" voltage does not exist on a
>   split-phase unit.


## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 12 | VacR | Grid voltage | V | 0.1 | 1 | yes | very high | yes | high (PDF + LCD `Vgrid`, 0.1 V) | HMI trace |
| IR 13 | VacS | **Generator voltage** on 12000XP (PDF: S-phase mains voltage) | V | 0.1 | 1 | yes | conflict (name); very high (unit) | no | low (served from bytes `0x20009b27/28`; no LCD field) | HMI trace |
| IR 14 | VacT | T-phase mains voltage (PDF) — **status/flags word** on 12000XP | — | 1 | 0 | no | conflict | yes | conflict (LCD: `Grid OnOff Cnt`, a counter; PDF: VacT) | firmware trace (PDF name/unit not applicable) |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| VacR (IR 12) | name | `VacR`, R-phase mains voltage (protocol p.8) | `Vgrid:` Data › Grid p1 row 1; overview area (6), voltage under the pylon icon (grid branch) | `Vgrid` grid voltage (p.50, Fig 14.9); Table 14.1 area 6 "grid and generator information" (p.44, Fig 14.2) | very high (wording differs, see Terminology) |
|  | unit / scale | 0.1 V, 0-65535 | 0.1 V, 1 dp on both Data › Grid (`240.5V`) and overview (`240.5V`) | V | very high |
| VacS (IR 13) | name | `VacS`, S-phase mains voltage (protocol p.8) | same RAM renders as **`Vgen:`** (Data › Grid p1) and as the overview area-6 voltage when the AC source is the generator (IR 77 bit 0 = 1, generator icon) | `Vgen` generator voltage (p.50, Fig 14.9) | **conflict** — PDF says grid S-phase, HMI+manual say generator; resolved for the 12000XP in favour of HMI+manual (high), PDF name kept as the key |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`237.8V`) on both screens | V | very high |
| VacT (IR 14) | name | `VacT`, T-phase mains voltage (protocol p.8) | not rendered on any screen | not mentioned | conflict (firmware uses it as flags) |
|  | unit / scale | 0.1 V | — | — | conflict: getter injects a flag into bit 10 and firmware tests bit 11 — not a voltage on ceaa-07xx |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 12 reads `0x2000ce7c` (bank `0x2000ce5c+0x20`) raw; case 13 reads `0x2000ce84` (`+0x28`) raw — the same instruction pattern case 121 uses; case 14 (`0x0801e576`) reads `+0xb6` then `bfi` bit 10 := `(0x2000d9ca & 0xff) >> 3 & 1`.
- **HMI end:** Grid-tab table (filler `sub_0800e1e0`): `Vgrid:` ← `0x2000ce7c`, `Vgen:` ← `0x2000ce84`, `VgridL1N:`/`VgridL2N:` ← `0x2000ce88`/`ce8a` (IR 193/194, not IR 13), all raw, fmt 0 (0.1 V). Overview area 6 `sub_0800b51c`: if `0x2000d0e6` (IR 77) bit 0 clear → prints `+0x20` as `ddd.dV` with the grid icon; if set → prints `+0x28` with the generator icon.
- **`BANK+0xb6` usage:** `sub_08035050` (gen-charge stop gate) tests `ubfx #11` on it at `0x080350be`/`0x080351c0` — flag semantics, not a measurement.
- **Render check** (seeds injected at draw-function entry, since telemetry is recomputed): `ce7c=2405`, `ce84=2378`, `ce88=1201`, `ce8a=1204` → Data › Grid `Vgrid: 240.5V`, `Vgen: 237.8V`, `VgridL1N: 120.1V`, `VgridL2N: 120.4V`; overview `240.5V` (IR 77=0, pylon icon) and `237.8V` (IR 77=1, generator icon).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 12 15`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 12 | u16 `0x200099ee` | `5032` | Data › Grid (p14) `Vgrid`, u16 4.1 digits `V` |
| IR 13 | bytes `0x20009b27`, `0x20009b28` | — | — |
| IR 14 | u16 `0x20009a34` | `5081` | Data › Other (p16) `OCP/Grid OnOff Cnt`, **second** value (x 436; the first, VP `5080`, is the OCP count), u16 5.0 |

On the 18kPV, IR 14 is a grid on/off event counter. The PDF calls it the T-phase voltage, and on the 12000XP it is a status/flags word.

### Terminology / discrepancies

- PDF `VacR` "R-phase mains voltage" vs HMI `Vgrid` vs manual "grid voltage" — same quantity. On the split-phase 12000XP the per-leg values are separate rows (`VgridL1N`/`VgridL2N`, IR 193/194), so `Vgrid` is presumably the L1-L2 voltage — inferred from the layout, not measured.
- PDF `VacS` vs HMI/manual `Vgen` — **meaning differs on this model**; downstream maps for the 12000XP should label IR 13 as generator voltage (duplicate of IR 121), not "grid L2".
- PDF `VacT` — no T phase on a split-phase unit; firmware repurposes the slot as a flags word.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 12 / 13 / 14 (VacR/S/T):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`grid_r`/`grid_s`/`grid_t`), asserted by `test_safety_cpu_telemetry_reaches_modbus`. Engine read path (regs 12-15 in one read) in [`test_modbus.c`](../../../tests/test_modbus.c).
