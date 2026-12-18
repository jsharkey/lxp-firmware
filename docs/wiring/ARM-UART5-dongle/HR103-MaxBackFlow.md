# HR 103 — MaxBackFlow (feed-in limit)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | note |
|---|---|---|---|
| HR 103 | MaxBackFlow | 1 % | feed-in (export) power limit; HMI `Export Power Percent` |

## Side-effects of writing

**Export/feed-in power cap** — persisted to config flash and pushed to the DSP
(which limits export) in the config snapshot over USART3
([`docs/08`](../../08-arm-dsp-config-protocol.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 103 | MaxBackFlow | Export (feed-in) power percent | % | 1 | 0 | yes | medium (HMI + PDF; manual silent) | no | conflict (unit: the LCD's `Max Export to Grid(kW)` shows the byte as 0.1 kW, default 120 = 12.0 kW; PDF: percent) | HMI trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| MaxBackFlow (HR 103) | name | `MaxBackFlow`, feed-in grid power set (protocol p.20) | `Export Power Percent:` Settings › Application p3/4 (Hybrid Setting), row 3 | not described: the manual's Application tab has no Hybrid Setting page (3 pages, p.54-55) | medium |
|  | unit / scale | %, 0-100 | 1 %, 0 dp (`47%`); stored internally ×10 (0.1 %) | — | medium |
|  | range | 0-100 | HMI editor 0-100; **Modbus write accepts 0-255** (stores value × 10) | — | conflict (PDF/HMI 100 max vs Modbus path 255; the HMI clamp is authoritative for valid use) |
|  | interaction | — | clearing `Export to Grid` (HR 21 bit 15, same page) forces HR 103 to 0 | — | medium (firmware only) |

### Trace evidence

- **Storage:** u16 at `0x2000c8f8` (`0x2000c85c+0x9c`), in **0.1 %** (doc 23: HR 103 = 50 stores 500).
- **Modbus end:** HR getter `sub_0801d48c` case 103 returns `+0x9c ÷ 10` (probe `0x1234 → 0x01d2`). Write path (`sub_0801f596`): value `< 0x100` → stored `× 10`, else exception 3.
- **HMI end:** row drawer `sub_0800873a` shows `+0x9c ÷ 10` with limits 0-100; edit callback `sub_0800871a` stores `value × 10`. The `Export to Grid` editor `sub_080086c2` writes word bit 15 at `+0x13` (HR 21) and zeroes `+0x9c` when cleared.
- **Render check:** seeded `+0x9c = 470` (with HR 21 bit 15 set) → p3 shows `Export to Grid: ✓`, `Export Power Percent: 47%`; the same RAM serves HR 103 = 47.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 103 104 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 103 | byte `0x20008994` | `5114` high byte | export page (p56, p60 editable; p57, p61, p31 shown) `Max Export to Grid(kW)`, u8 2.1 |

**Unit:** the LCD reads the register as 0.1 kW, and the factory default 120 is the unit's 12.0 kW rating. That matches HR 66/74/82, which the PDF also calls percentages but which are 0.1 kW on the 18kPV ([Q17](../../31-factory-quirks.md)). Writes accept 0-255.

### Terminology / discrepancies

- PDF `MaxBackFlow` ("feed-in grid power") vs HMI `Export Power Percent`: same setting. The HMI page (Hybrid Setting: Hybrid Mode, Export to Grid, Export Power Percent, Grid CT Connection) is missing from the 12000XP manual's front-panel chapter, so the manual gives no third source.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Flash persistence (T03):** HR 103 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).
- **DSP config-push grid-charge slot (T10):** the per-block filler packs HR 103 (feed-in limit %) into the ARM→DSP config frame at block 3 @0x1c (single byte). Differentially verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH` in [`dsppush_contract.py`](../../../tests/dsppush_contract.py)); see [block-03_06-gridcharge-slots.md](../ARM-USART3-DSP/block-03_06-gridcharge-slots.md).
