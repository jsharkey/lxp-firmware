# HR 103 — MaxBackFlow (feed-in limit)

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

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

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 103 | MaxBackFlow | Export (feed-in) power percent | % | 1 | 0 | yes | very high (name/unit: HMI `Export Power Percent` 1 % traced, Application p3 + Lux SNA-US 12K manual p.33 Application (3) percentage of output to the grid + Modbus PDF `MaxBackFlow` feed-in limit, %; 12000XP manual silent); range as in the detail table (HMI editor 0-100 vs Modbus write 0-255; Lux manual gives no range) | yes | very high (LCD `Max Export to Grid(kW)` 0.1 kW + 18kPV manual p.51, p.62 + Modbus PDF meaning; the Modbus PDF's % unit is superseded by the rendering, default 120 = 12.0 kW) | no | low (Modbus PDF only: served from u16 `0x20006448` ÷ 10; 6000XP manual silent; writes (`tools/write6k.py`): 0..255; anything else gets exception 3, illegal value) | HMI trace | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 103 MaxBackFlow | Modbus PDF p.20 | `MaxBackFlow` | feed-in grid power setting, %, 0-100 |
|  | 12000XP HMI | `Export Power Percent:` Settings › Application p3/4 (Hybrid Setting) | 1 %, editor 0-100, next to `Export to Grid` |
|  | 18kPV LCD | `Max Export to Grid(kW)` export page (p56, p60) | 0.1 kW entry, default 12.0 |
|  | 18kPV manual p.51, p.62 | `Max Export to Grid(kW)` | the most power allowed out to the grid; needs `Export to Grid` on and a value above 0 |
|  | Lux SNA-US 12K manual p.33 (12000XP) | — (Application (3) prose) | the share of output that may go to the grid |
|  | Monitor Center Overview p.20, p.29; 18kPV manual v2.4.2 p.43, p.47 | `Grid Sell Back Power(kW)` | with Grid Sell Back on, the cap on power fed to the grid |

| field | description | vs Monitor Center |
|---|---|---|
| HR 103 MaxBackFlow | Export (feed-in) power cap, active only while export is enabled (HR 21 bit 15; clearing it zeroes HR 103 on the 12000XP). Unit differs per model: 12000XP whole % (HMI 0-100; the Modbus write accepts 0-255), 18kPV 0.1 kW (default 120 = 12.0 kW). 6000XP serves it (0-255 accepted) but no screen or manual shows it, so its unit isn't traced. | corrects: on the 12000XP the field is a %, not kW; agrees for the 18kPV. Adds: the HR 21 link and ranges |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| MaxBackFlow (HR 103) | name | `MaxBackFlow`, feed-in grid power set (Modbus PDF p.20) | `Export Power Percent:` Settings › Application p3/4 (Hybrid Setting), row 3 | not described: the 12000XP manual's Application tab has no Hybrid Setting page (3 pages, 12000XP manual p.54-55) | medium |
|  | unit / scale | %, 0-100 | 1 %, 0 dp (`47%`); stored internally ×10 (0.1 %) | — | medium |
|  | range | 0-100 | HMI editor 0-100; **Modbus write accepts 0-255** (stores value × 10) | — | conflict (Modbus PDF/HMI 100 max vs the firmware's own Modbus write path 255; the HMI clamp is authoritative for valid use) |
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

**Unit:** the LCD reads the register as 0.1 kW, and the factory default 120 is the unit's 12.0 kW rating. That matches HR 66/74/82, which the Modbus PDF also calls percentages but which are 0.1 kW on the 18kPV ([Q17](../../31-factory-quirks.md)). Writes accept 0-255.

**18kPV manual:** p.51 (Advanced Settings) says to enable `Export to Grid` and set the maximum export in `Max Export to Grid(kW)`, and the 18kPV manual p.51 figure shows the field (with its `kW` label) beside `Export to Grid` and `Zero Export`, as on our page image p56. p.62 (§10.1, export limiting) defines it again as the maximum export power, with a worked example in kW (p.63). So the LCD and the 18kPV manual agree on name and unit, kW. The trace proves the decimals: the HR bank serializer and VP `5114` high byte carry the same byte (seeded by `trace18k.py`), and the LCD descriptor shows that byte as `2.1` digits, so 120 renders `12.0` next to `(kW)`. That reading is plausible: 12.0 kW is the rated output. The Modbus PDF agrees on meaning (feed-in power limit) and differs only on the unit. Under [provenance.md](provenance.md#which-sources-can-earn-which-rating) that unit difference doesn't count once the rendering proves the unit, so **very high** (was conflict). A real-unit reading of the field against the dongle would still be the best check that DWIN's `2.1` really places the decimal point.

### Terminology / discrepancies

- Modbus PDF `MaxBackFlow` ("feed-in grid power") vs 12000XP HMI `Export Power Percent` vs 18kPV LCD/manual `Max Export to Grid(kW)`: same setting. The 12000XP HMI page (Hybrid Setting: Hybrid Mode, Export to Grid, Export Power Percent, Grid CT Connection) is missing from both the front-panel and portal chapters of the 12000XP manual (searched: export, feed-in, hybrid, percent, sell; it calls the unit an off-grid inverter that can't sell back, 12000XP manual p.20). So the 12000XP manual gives no second source and the field stays **medium**.
- **Unit:** Modbus PDF %, 0-100. The 12000XP serves % (stored ×10 internally); the 18kPV serves 0.1 kW (LCD + 18kPV manual). Downstream maps need a per-model unit.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Flash persistence (T03):** HR 103 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).
- **DSP config-push grid-charge slot (T10):** the per-block filler packs HR 103 (feed-in limit %) into the ARM→DSP config frame at block 3 @0x1c (single byte). Differentially verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH` in [`dsppush_contract.py`](../../../tests/dsppush_contract.py)); see [block-03_06-gridcharge-slots.md](../ARM-USART3-DSP/block-03_06-gridcharge-slots.md).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 103 | MaxBackFlow | u16 `0x20006448` ÷ 10 | `0` | silent |
