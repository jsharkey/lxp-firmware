# HR 90-91 — EPS output V/F set

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 90 | EPSVoltageSet | Off-grid output voltage | The voltage of the off-grid (EPS) output. Only the listed values are accepted. **12000XP:** `0x7F` = 127/220 V; `0xC8` = 200/100 V; `0xD0` = 208/120 V; `0xDC` = 220/110 V; `0xE6` = 230/115 V; `0xF0` = 240/120 V. 127 is per phase, for the three-phase 127/220 V option. **18kPV:** `0xCA` = 202 V; `0xD0` = 208 V; `0xDC` = 220 V; `0xE6` = 230 V; `0xF0` = 240 V. **6000XP:** `0x7F` = 127/220 V; `0xC8` = 200 V; `0xD0` = 208 V; `0xDC` = 220 V; `0xE6` = 230 V; `0xF0` = 240 V. 127 is per phase, for the three-phase 127/220 V option. The screen has it, the manual doesn't. The default is for a US unit. **XR 60:** `0xCA` = 202 V; `0xD0` = 208 V; `0xDC` = 220 V; `0xE6` = 230 V; `0xF0` = 240 V. **GridBOSS:** `0xCA` = 202 V; `0xD0` = 208 V; `0xDC` = 220 V; `0xE6` = 230 V; `0xF0` = 240 V. | HMI trace |
| HR 91 | EPSFreqSet | Off-grid output frequency | The frequency of the off-grid (EPS) output. `0x32` = 50 Hz; `0x3C` = 60 Hz. **12000XP:** A cold boot reads 50, but the manual says 60. **18kPV:** ⚠️ Writing 60 also reloads the 60 Hz grid protection (HR 25-62) and HR 21. The screen calls it Grid Freq. **6000XP:** The default is for a US unit. | HMI trace |

## Behavior

- **Same units everywhere:** HR 90 in whole volts, HR 91 in whole Hz (50 or 60).
- **HR 90 takes only a fixed list, and the list depends on the model:** the 12000XP and 6000XP take 127, 200, 208, 220, 230 and 240; the
  18kPV takes 202, 208, 220, 230 and 240. Anything else is refused, including the Modbus PDF's 277.
- **HR 90 = 127 is a line-to-neutral value**, the three-phase `127/220 V` option. The split-phase values are line-to-line.
- **HR 91 = 60 has a big side-effect on the 18kPV:** it reloads the whole grid-protection table (HR 25-62) and HR 21. There the LCD
  calls it `Grid Freq`.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 90 | EPSVoltageSet | V | 1 | 0 | yes | high | HMI 127, 200, 208, 220, 230, 240; Modbus 127, 200, 208, 220, 230, 240 (220) |
| HR 91 | EPSFreqSet | Hz | 1 | 0 | yes | very high | HMI 50, 60; Modbus 50, 60 (50) |

### Where each register lives

Both live in one packed config byte, `0x2000c86d` (`0x2000c85c+0x11`): bits 0-2 = voltage code, bit 3 = 60 Hz flag (bit 5 is HR 146
LineMode, [HR146](HR146-LineMode.md)).

| reg | shown as |
|---|---|
| HR 90 | `EPS Voltage Set:` Settings › Application p1/4 row 1 |
| HR 91 | `EPS Frequency Set:` Settings › Application p1/4 row 2, `50Hz` / `60Hz` |

| HR 90 | stored code | HMI text | DSP per-leg setpoint `adf0` |
|---|---|---|---|
| 208 | 0 | `208/120 V` | 120.0 V, three-phase wye |
| 220 | 1 | `220/110 V` | 110.0 V |
| 230 | 2 | `230/115 V` | 115.0 V |
| 240 | 3 | `240/120 V` | 120.0 V |
| 200 | 4 | `200/100 V` | 100.0 V |
| 127 | 5 | `127/220 V` | 127.0 V, three-phase wye |

### Writes and side-effects

- **Accepted values:** exactly the ones in the table, else exception 3. HR 90 is also rejected while status byte
  `0x2000d0e4+0xa0 == 2` (what that state means isn't identified).
- **Persisted** to config flash, and **pushed to the DSP**, which generates the off-grid output, in the config snapshot over USART3
  ([`docs/08`](../../08-arm-dsp-config-protocol.md)). The push byte carries the stored code itself.
- **In the DSP** (xx09; static, `FUN_0009c87e`) the HR 90 code selects the per-leg output-voltage setpoint `adf0` (0.1 V). The 208
  and 127 codes also select three-phase wye with a √3/2 factor. In a parallel system the master runs the output-voltage loop around
  this setpoint for every unit ([docs/52](../../52-parallel-operation.md) §9.1).

### Why these ratings

| field | basis |
|---|---|
| HR 90 | **high:** HMI `EPS Voltage Set`, all six options rendered + 12000XP manual p.54 (Fig 14.19, Application page 1/3), the same six. **Name and unit, very high:** the Modbus PDF (p.19) agrees too. **Values, high:** the Modbus PDF's list differs, and the model's own sources settle it ([Names](#names-and-terminology)). **Default, high:** `220/110 V` at cold boot, underlined as default in the manual. **Write rule, medium:** firmware only |
| HR 91 | **very high:** HMI `EPS Frequency Set`, 50/60 both rendered + 12000XP manual p.54 (Fig 14.19) + Modbus PDF p.19. **Default, conflict:** see [Conflicts](#conflicts) |

The manual's Monitor Center chapter also has both settings (§16.2, p.67, Fig 16.2).

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 90 92 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 90 | EPSVoltageSet | V | 1 | 0 | no | high | Modbus 202, 208, 220, 230, 240 (230) |
| HR 91 | EPSFreqSet | Hz | 1 | 0 | yes | very high | LCD 50, 60; Modbus 50, 60 (50) |

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 90 | u16 `0x2000895a` | — | nothing |
| HR 91 | byte `0x2000895d` (raw, 50 or 60) | `5113` (1 when the byte is 60, else 0) | Advanced page (p43-45, top right; toggle entry on p43), icon 212 `50` / 213 `60` next to the painted label `Grid Freq` |

- **HR 91's LCD link:** the settings filler `sub_08035600` writes VP `5113`. Seeded with `tools/dwin_vp_trace.py`'s emulator: 50 → `0`,
  60 → `1`, 0 → `0`, 1 → `0`. `trace18k.py` misses the link because the VP is a transform, not a byte copy.
- **`Grid type` isn't HR 90:** that Advanced-page dropdown (18kPV manual p.50: 240/120V or 220/208) is VP `5112`, which reads
  `0x200089a1`.

### Writes and side-effects (18kPV)

- **HR 90** accepts exactly 202, 208, 220, 230 and 240; any other value gets an exception.
- **HR 91** accepts 50 and 60. **Writing 60 rewrites the whole grid-protection table** ([`HR025_062`](HR025_062-grid-protection.md#18kpv))
  with 60 Hz values: the frequency trips become 57.50/61.50 Hz, the trip times 5, the derate points 60.25/62.00 Hz, and so on. HR 21 is
  rewritten too.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 90 | **high:** firmware + Monitor Center Overview p.20, p.28 `EPS Voltage Set(V)`, whose options 202, 208, 220, 230, 240 are exactly the set the firmware accepts. The 18kPV manual v2.4.2 p.47 (also v2.1) names `EPS Voltage Set(V)`, the inverter's output voltage, in its web *Installer Settings*, with no values; that is web-page text, not an LCD figure ([older revisions](provenance.md#older-18kpv-manual-revisions)). No LCD variable reads `0x2000895a` (every VP of the `51xx` settings block checked with `tools/dwin_vp_trace.py --settings`), and manual v2.7.6 has no such setting (searched: EPS voltage, output voltage, off-grid output, 202/208/230) |
| HR 91 | **very high:** LCD Advanced `Grid Freq` 50/60 + 18kPV manual p.50 (Advanced Settings, "Grid Frequency", 50Hz or 60Hz: set 60 Hz by hand when the loads are 60 Hz devices and there is no grid; the figure shows the same dropdown) + Modbus PDF 50/60 |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 90 | EPSVoltageSet | V | 1 | 0 | yes | very high | LCD 127, 200, 208, 220, 230, 240; Modbus 127, 200, 208, 220, 230, 240 (240) |
| HR 91 | EPSFreqSet | Hz | 1 | 0 | yes | very high | LCD 50, 60; Modbus 50, 60 (60) |

### Where each register lives (6000XP)

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
| --- | --- | --- | --- | --- |
| HR 90 | EPSVoltageSet | byte `0x200063bd` bits 0-2, through a lookup (probe `0x1234` → `0x00c8`) | `220` | p.40 setting 4: AC output voltage 200/208/220/230/240 VAC, default 240 |
| HR 91 | EPSFreqSet | byte `0x200063bd` bit 3 (probe `0x1234` → `0x0032`) | `50` | p.40 setting 4: AC output frequency 50/60 Hz, default 60 |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 90 | EPSVoltageSet | setting 04, UPS area, first view: bits 0-2 of `0x200063bd` index the same table the HR 90 getter uses (0 208, 1 220, 2 230, 3 240, 4 200, 5 127, 6/7 230 V), and the view shows the volts HR 90 serves |
| HR 91 | EPSFreqSet | setting 04, UPS area, second view: bit 3 of `0x200063bd` shows `50.0` / `60.0`, the Hz HR 91 serves |

**Writes** (`tools/write6k.py`):

- **HR 90** accepts exactly 127, 200, 208, 220, 230 and 240, the LCD's table. 127 isn't in the manual.
- **HR 91** accepts 50 and 60; anything else gets exception 3, illegal value.

**Defaults on a US grid profile: 240 V and 60 Hz.** From the [factory restore](provenance.md#6000xp-factory-restore-defaults) trace,
`All to Default` (HR 11 bit 1) loads them by grid-type selector (HR 0 bits 0-4):

| selector | HR 90 | HR 91 |
|---|---|---|
| 1 or 2 | 240 V | 60 Hz |
| 3 or 4 | 127 V | 60 Hz |
| other | 220 V (230 V only behind an unidentified flag) | 50 Hz |

These agree with the EG4 manual, so it wins over the Lux SNA-US 6000 manual p.28 (230 V, 50 Hz). The shipped selector is inferred, not
captured.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 90, HR 91 | **very high:** LCD trace (setting 04) + 6000XP manual p.40 setting 4 + Modbus PDF |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 90 | EPSVoltageSet | V | 1 | 0 | no | medium | Modbus 202, 208, 220, 230, 240 (230) |
| HR 91 | EPSFreqSet | Hz | 1 | 0 | no | medium | Modbus 50, 60 (50) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 90 | `0x2000d5de` u16 |
| HR 91 | `0x2000d5e1` u8 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 90 | **medium:** accepts only 202, 208, 220, 230 and 240 |
| HR 91 | **medium:** accepts only 50 and 60 |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 90 | EPSVoltageSet | — | — | — | no | n/a (inherited) | Modbus 202, 208, 220, 230, 240 (240) |
| HR 91 | EPSFreqSet | — | — | — | no | n/a (inherited) | Modbus 50, 60 (60) |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 90 EPSVoltageSet | Modbus PDF p.19 | `EPSVoltageSet` | off-grid output voltage level, 1 V: 230, 240, 277, 208 |
|  | 12000XP HMI | `EPS Voltage Set:` Settings › Application p1/4, row 1 | six options, each rendered: `208/120 V`, `220/110 V`, `230/115 V`, `240/120 V`, `200/100 V`, `127/220 V` |
|  | 12000XP manual p.54 | `EPS Voltage Set` (Application tab, page 1/3) | sets the output voltage; the same six options, 110/220 marked default |
|  | 6000XP LCD | setting `04`, UPS area, first view | shows the volts HR 90 serves (208/220/230/240/200/127) |
|  | 6000XP manual p.40 | setting 4 `UPS Output Voltage and Frequency`, `AC Output Voltage:` | 200, 208, 220, 230, 240 VAC, default 240 |
|  | Lux SNA-US 12K manual p.32 (12000XP) | `Application` page 1 | LOAD output voltage options 240, 230, 220, 208, 200 |
|  | Lux SNA-US 6000 manual p.28 (6000XP) | setting 4 `UPS Output voltage and frequency`, `AC Output voltage` | 200, 208, 220, 230, 240 V, default 230 |
|  | 12000XP manual p.67 (§16 Monitor Center) | `EPS Voltage Set(V)` | set to suit the rated grid voltage |
|  | 6000XP manual v1.6.3 p.24, p.28; v1.1.7 p.18, p.21 (End User / Installer Settings) | `EPS Voltage Set(V)` | the inverter's output voltage |
|  | 18kPV manual v2.4.2 p.47 (Installer Settings, a Monitor Center chapter) | `EPS Voltage Set(V)` | the inverter's output voltage; no values |
|  | Monitor Center Overview p.20, p.28 | `EPS Voltage Set(V)` | set to suit the (rated) grid voltage; p.28 options 202, 208, 220, 230, 240 |
| HR 91 EPSFreqSet | Modbus PDF p.19 | `EPSFreqSet` | off-grid output frequency, 1 Hz: 50, 60 |
|  | 12000XP HMI | `EPS Frequency Set:` Settings › Application p1/4, row 2 | `50Hz` / `60Hz`, both rendered |
|  | 12000XP manual p.54 | `EPS Frequency Set` (Application tab, page 1/3) | sets the output frequency; 60Hz marked default |
|  | 18kPV LCD | `Grid Freq` Advanced page (p43 editable; shown on p44, p45) | icon `50` / `60` |
|  | 18kPV manual p.50 | `Grid Frequency` (Advanced Settings; figure `Grid Freq`) | the rated grid frequency; set 60 Hz by hand when there is no grid and the loads are 60 Hz |
|  | 18kPV LCD Menu Map | `Grid Freq` | the grid's frequency in Hz |
|  | 6000XP LCD | setting `04`, UPS area, second view | `50.0` / `60.0` |
|  | 6000XP manual p.40 | setting 4, `AC Output Frequency:` | 50, 60 Hz, default 60 |
|  | Lux SNA-US 12K manual p.32 (12000XP) | `Application` page 1 | LOAD output frequency 50 or 60 Hz |
|  | Lux SNA-US 6000 manual p.28 (6000XP) | `AC Output frequency` | 50 Hz (default) or 60 Hz |
|  | 12000XP manual p.67 (§16 Monitor Center) | `EPS Frequency Set(Hz)` | the inverter's output frequency |
|  | 6000XP manual v1.6.3 p.24, p.28; v1.1.7 p.18, p.21 (End User / Installer Settings) | `EPS Frequency Set(Hz)` | the inverter's output frequency |
|  | 18kPV manual v2.4.2 p.49 (Installer Settings, a Monitor Center chapter) | `Grid Frequency` | same meaning as the v2.7.6 text |
|  | Monitor Center Overview p.22, p.40 | `Grid Frequency(Hz)` / `Grid Frequency` | the rated grid frequency (the 18kPV's wording for this register); follows a 50 Hz grid by itself, set 60 Hz by hand with no grid and 60 Hz loads |

| field | our description vs the Monitor Center |
|---|---|
| HR 90 EPSVoltageSet | corrects: the Overview's p.28 list (with 202) is the 18kPV's; the 12000XP and 6000XP take 200 and 127 instead. Adds: the per-model defaults |
| HR 91 EPSFreqSet | adds: the 12000XP/6000XP EPS meaning (the Overview lists no EPS frequency setting) and the 18kPV table reload. Its "follows a 50 Hz grid automatically" is not traced |

### Trace evidence (12000XP)

- **Storage:** both live in one packed config byte `0x2000c86d` (`0x2000c85c+0x11`): bits 0-2 = EPS-voltage **code** 0-5, bit 3 = 60 Hz flag (bit 5 is HR 146 LineMode, see [HR146](HR146-LineMode.md)).
- **Modbus end:** HR getter `sub_0801d48c` case 90 reads `+0x11 & 7` and decodes through `sub_0801288a`: code `0→208, 1→220, 2→230, 3→240, 4→200, 5→127` (codes 6/7 → 230). Case 91 reads bit 3 through `sub_08012902`: `0→50, 1→60`. The write path in `sub_0801f596` checks the value is one of the six voltages / 50 or 60, re-encodes (`sub_080128c4` / `sub_08012920`) and stores the code / bit back into `+0x11`.
- **HMI end:** row drawers `sub_08008dc0` (voltage: `+0x11 & 7`, option table `0x0802ad00`, 6 × 10-char strings) and `sub_08008e2a` (frequency: bit 3, table `0x0802ad10`); their edit callbacks `sub_08008d34` / `sub_08008e08` write the same bits (`bfi` into `+0x11`). The option string index **is** the stored code, so register value ⇄ HMI text is fixed by the code table on both sides.
- **Render check:** seeded `+0x11` with codes 0-5 (alternating the 60 Hz bit) → Settings › Application p1 shows `208/120 V`, `220/110 V`, `230/115 V`, `240/120 V`, `200/100 V`, `127/220 V` in order, and `50Hz`/`60Hz` following bit 3.

### Names and terminology

- **HMI writes the pair larger-first** (`240/120 V`), the 12000XP manual smaller-first (`120/240`); same option. The register value is the HMI's *first* number — L-L for split-phase options, but `127` (L-N) for the three-phase `127/220 V` option.
- **Modbus PDF vs firmware value list:** the Modbus PDF lists `277`; the 12000XP rejects it, and the HMI and 12000XP manual both give the six-value list. Downstream maps should use the six firmware/HMI values.
- **18kPV wording:** the 18kPV LCD and manual call HR 91 `Grid Freq` / "Grid Frequency", the Modbus PDF `EPSFreqSet` (off-grid output frequency). Same setting: on the 18kPV it sets both the off-grid output frequency and, by reloading the grid-protection table, the rated grid frequency.
- **DSP push encoding:** the push byte is the config code itself. Capturing block 0 `0x1a` on the factory after each single HR 90 write gave `208→0, 220→1, 230→2, 240→3, 200→4, 127→5`. A write of 277 is rejected and leaves the default 220, so the byte then reads `0x01`; that isn't a code for 277. [block-00](../ARM-USART3-DSP/block-00-output-priority.md) and our encoder (`dsp_eps_volt_sel`, `src/dsp/dsp_config.c`) use these codes.

### Conflicts

- **HR 91 default (12000XP):** the cold-boot config reads 50, but the 12000XP manual (p.54) underlines 60Hz as the default, while its
  own Fig 14.19 screenshot shows `50Hz`. Cosmetic: a commissioned US unit is set to 60.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Parallel settings sync (HR 91, group 1):** [`tools/parallel_probe.py`](../../../tools/parallel_probe.py) `overwrite` (factory ARM, emulator). On a slave, a dongle write HR 91 = 60 is stored and sets the "changed locally" bit; the master's value 50 arriving with adopt bit 1 puts HR 91 back to 50, and without the bit it is ignored ([docs/52](../../52-parallel-operation.md) §6). Not in `make test` (probe tool).
- **HR 90 (EPSVoltageSet):** HMI enum edit — [`test_hmi.c`](../../../tests/test_hmi.c) (`HR_EPS_VOLT_SET`, clamp + write).
- **DSP config-push (T10/T25):** HR 90 and HR 91 share the packed config-frame byte **block 0 @0x1a** (low byte of DSP `0xAD83`): HR 90 EPS voltage → the 3-bit config code (`208→0, 220→1, 230→2, 240→3, 200→4, 127→5`, factory-captured per value), HR 91 EPS frequency → bit `0x08` when 60 Hz (factory-decoded). Routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`), and the value byte-for-byte in `test_ours_matches_factory_absolute` (HR 90 = 127 → code 5). All six codes and the freq bit are locked in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md).

## History

- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 90 on the 18kPV went from medium to high.
- 2026-12, **corrected:** the DSP push byte was recorded as `277→1`. The write of 277 had been refused, and the byte showed the
  default 220.
- 2026-12: HR 91's link to the 18kPV LCD (VP `5113`) was found.
- 2026-12: the GridBOSS section was added.
