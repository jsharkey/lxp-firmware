# HR 103 — MaxBackFlow (feed-in limit)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 103 | MaxBackFlow | Export (feed-in) power limit | Cap on the power sent out to the grid. It only matters while export is enabled (HR 21 bit 15). **12000XP:** Clearing HR 21 bit 15 on the screen zeroes it. **18kPV:** Refused unless HR 21 bit 15 is set. Clearing HR 21 bit 15, or setting HR 110 bit 1, zeroes it. **6000XP:** No screen or manual shows it, so its unit isn't traced. **XR 60:** Refused unless HR 21 bit 15 is set. Clearing HR 21 bit 15, or setting HR 110 bit 1 or 2, zeroes it. | HMI trace |

## Behavior

- **The unit depends on the model:** % on the 12000XP, 0.1 kW on the 18kPV, not traced on the 6000XP. A
  downstream map needs a per-model unit. HR 66/74/82 differ the same way ([Q17](../../31-factory-quirks.md)).
- **Gated by HR 21 bit 15** (`FeedInGridEn`, export enable): the cap only matters while export is on.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 103 | MaxBackFlow | % | 1 | 0 | yes | low (user override) | HMI 0-100; Modbus 0-255 |

- **Served from:** u16 `0x2000c8f8` ÷ 10 (stored in 0.1 %, so HR 103 = 50 stores 500).
- **Shown as:** `Export Power Percent:`, Settings › Application p3/4 (Hybrid Setting) row 3, `47%`.
- **Writes:** 0-255 accepted and stored × 10; anything else gets exception 3. Use 0-100, the HMI's range.
  Clearing `Export to Grid` (HR 21 bit 15) on the HMI zeroes HR 103.
- **Side-effects:** persisted to config flash and pushed to the DSP, which limits export, in the config
  snapshot over USART3 ([`docs/08`](../../08-arm-dsp-config-protocol.md)).

**Why this rating**

- **low by user override: never publish** ([overrides](provenance.md#user-overrides)). **Evidence alone: very high**, below.
- **Name and unit, very high:** the traced HMI row, the Lux SNA-US 12K manual p.33 (a percentage of the output
  sent to the grid) and the Modbus PDF (feed-in limit, %) agree. The 12000XP manual is silent.
- **Range, conflict:** see [Conflicts](#conflicts).
- **Link to HR 21 bit 15, medium:** firmware only.

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 103 104 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 103 | MaxBackFlow | kW | 0.1 | 1 | yes | very high | manual 0-255; Modbus 0-255 (120) |

- **Served from:** byte `0x20008994`; same byte as VP `5114` high byte.
- **Shown as:** `Max Export to Grid(kW)`, u8 2.1 digits, on the export page (p56, p60 editable; p57, p61, p31 shown).
- **Writes:** 0-255 accepted.

**Why this rating**

- **Name and unit, very high:** the LCD and the 18kPV manual agree, and the Modbus PDF agrees on the meaning.
  Its % is only a unit difference, which doesn't count once the rendering proves the unit
  ([rule](provenance.md#which-sources-can-earn-which-rating)).
- **Manual:** p.51 (Advanced Settings) says to enable `Export to Grid` and set the maximum export here; its
  figure shows the field beside `Export to Grid` and `Zero Export`, as on LCD page p56. p.62 (§10.1) defines it
  as the maximum export power, with a worked example in kW on p.63.
- **Decimals:** the serializer and VP `5114` carry the same byte (seeded), and the LCD formats it `2.1`, so 120
  reads `12.0` next to `(kW)`. That is plausible, since 12.0 kW is the rated output. Comparing a real unit's
  screen with the dongle would be the best remaining check of the decimal point.

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 103 | MaxBackFlow | — | — | — | no | low (user override) | Modbus 0-255 (0) |

- **Served from:** u16 `0x20006448` ÷ 10.
- **Shown as:** nothing. It isn't on the emulated segment LCD, and the 6000XP manual v1.7.3 is silent.
- **Writes** (`tools/write6k.py`): 0-255; anything else gets exception 3.
- **Default:** 0 is what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

**Why this rating:** **low by user override: never publish** ([overrides](provenance.md#user-overrides)). **Evidence alone: low:** the Modbus PDF is the only source for the name, and its % isn't confirmed on this model.

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 103 | MaxBackFlow | kW | 0.1 | 1 | no | medium | Modbus 0-4095 (120) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 103 | `0x2000d6fc` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 103 | **medium:** the manual names a maximum export power in kW. Black-box (`tools/xr60_trace.py scales`): 0.1 kW, sent to the DSP as a percentage that reaches 100 at 180 on an 18.0 kW unit |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 103 | MaxBackFlow | — | — | — | no | n/a (inherited) | Modbus 0-255 (120) |

- **Nothing uses it.** A write to HR 21 with bit 15 clear sets it to 0, as on the inverters.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 103 MaxBackFlow | Modbus PDF p.20 | `MaxBackFlow` | feed-in grid power setting, %, 0-100 |
|  | 12000XP HMI | `Export Power Percent:` Settings › Application p3/4 (Hybrid Setting) | 1 %, editor 0-100, next to `Export to Grid` |
|  | 18kPV LCD | `Max Export to Grid(kW)` export page (p56, p60) | 0.1 kW entry, default 12.0 |
|  | 18kPV manual p.51, p.62 | `Max Export to Grid(kW)` | the most power allowed out to the grid; needs `Export to Grid` on and a value above 0 |
|  | Lux SNA-US 12K manual p.33 (12000XP) | — (Application (3) prose) | the share of output that may go to the grid |
|  | Monitor Center Overview p.20, p.29; 18kPV manual v2.4.2 p.43, p.47 | `Grid Sell Back Power(kW)` | with Grid Sell Back on, the cap on power fed to the grid |

| field | our description vs the Monitor Center |
|---|---|
| HR 103 MaxBackFlow | corrects: on the 12000XP the field is a %, not kW; agrees for the 18kPV. Adds: the HR 21 link and ranges |

All of these names are the same setting. The 12000XP HMI's Hybrid Setting page (Hybrid Mode, Export to Grid,
Export Power Percent, Grid CT Connection) is missing from the front-panel (p.54-55, 3 Application pages) and portal
chapters of the 12000XP manual. Searched: export, feed-in, hybrid, percent, sell. That manual calls the unit an
off-grid inverter that can't sell back (p.20).

### Trace evidence

12000XP:

- **Modbus end:** HR getter `sub_0801d48c` case 103 returns `0x2000c85c+0x9c` ÷ 10 (probe `0x1234 → 0x01d2`). Write
  path `sub_0801f596`: a value `< 0x100` is stored `× 10`, else exception 3 (storage unit: doc 23).
- **HMI end:** row drawer `sub_0800873a` shows `+0x9c ÷ 10` with limits 0-100; edit callback `sub_0800871a` stores
  `value × 10`. The `Export to Grid` editor `sub_080086c2` writes word bit 15 at `+0x13` (HR 21) and zeroes
  `+0x9c` when cleared.
- **Render check:** seeded `+0x9c = 470` (with HR 21 bit 15 set) → p3 shows `Export to Grid: ✓`,
  `Export Power Percent: 47%`; the same RAM serves HR 103 = 47.

### Conflicts

- **12000XP range:** the HMI editor and the Modbus PDF stop at 100, but the firmware's own Modbus write path accepts
  up to 255. The HMI clamp is authoritative for valid use. The Lux manual gives no range.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Flash persistence (T03):** HR 103 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).
- **DSP config-push grid-charge slot (T10):** the per-block filler packs HR 103 (feed-in limit %) into the ARM→DSP config frame at block 3 @0x1c (single byte). Differentially verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH` in [`dsppush_contract.py`](../../../tests/dsppush_contract.py)); see [block-03_06-gridcharge-slots.md](../ARM-USART3-DSP/block-03_06-gridcharge-slots.md).

## History

- 2026-12, [user override](provenance.md#user-overrides): the 12000XP (was very high) and 6000XP (low on evidence too) are never published.
- 2026-12: 12000XP name and unit raised from medium to very high, once the LuxPower twin manual counted as a
  manual source ([rule](provenance.md#luxpower-twin-manuals-owner-decision-2026-12)).
- 18kPV raised from conflict to very high: the % vs kW difference with the Modbus PDF stopped counting once the
  rendering proved the unit.
- 2026-12: the GridBOSS section was added.
