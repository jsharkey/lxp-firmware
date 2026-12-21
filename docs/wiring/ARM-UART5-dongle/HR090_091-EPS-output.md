# HR 90-91 — EPS output V/F set

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | values |
|---|---|---|---|
| HR 90 | EPSVoltageSet | 1 V | 208 / 220 / 230 / 240 / 200 / 127 on the 12000XP (the Modbus PDF's 277 is rejected; see below) |
| HR 91 | EPSFreqSet | 1 Hz | 50 / 60 |

## Side-effects of writing

**Off-grid (EPS) output voltage/frequency targets** — persisted to config flash
and pushed to the DSP (which generates the EPS output) in the config snapshot over
USART3 ([`docs/08`](../../08-arm-dsp-config-protocol.md)).

**Off-grid voltage setpoint (DSP, xx09):** the HR 90 code also selects the DSP's per-leg output-voltage setpoint `adf0` (0.1 V): 220 V → 110.0, 230 → 115.0, 240 → 120.0, 208 → 120.0, 200 → 100.0, 127 → 127.0. The 208/127 codes also select three-phase wye with a √3/2 factor. In a parallel system the master runs the output-voltage loop around this setpoint for every unit ([docs/52](../../52-parallel-operation.md) §9.1; static, `FUN_0009c87e`).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HR 90 | EPSVoltageSet | EPS (off-grid) output voltage set | V | 1 | 0 | yes | high (HMI `EPS Voltage Set` six options + 12000XP manual p.54; Modbus PDF value list differs, see discrepancies) | no | high (Monitor Center Overview p.20, p.28 "EPS Voltage Set(V)", options 202, 208, 220, 230, 240, exactly the set the firmware accepts; 18kPV manual v2.4.2 p.47 web setting; was medium: firmware: u16 `0x2000895a`; accepts exactly 202, 208, 220, 230, 240; no LCD field; 18kPV manual v2.4.2 p.47 web settings name `EPS Voltage Set(V)` only) | yes | very high (LCD trace: setting 04, UPS area, first view: bits 0-2 of `0x200063bd` index the same table the HR 90 getter uses (0 208, 1 220, 2 230, 3 240, 4 200, 5 127, 6/7 230 V), and the view shows the volts HR 90 serves; 127 V is not in the manual; 6000XP manual p.40 setting 4: AC output voltage 200/208/220/230/240 VAC, default 240; Modbus PDF agrees; served from byte `0x200063bd` (probe `0x1234` → `0x00c8`); `tools/seg6k.py`; writes (`tools/write6k.py`) accept exactly 127, 200, 208, 220, 230 and 240, the LCD's table (127 is not in the manual)); default 240 V on a US grid profile ([factory restore](provenance.md#6000xp-factory-restore-defaults) trace: `All to Default` (HR 11 bit 1) loads 240 V for grid-type selector 1 or 2 (HR 0 bits 0-4), 127 V for 3 or 4, and 220 V otherwise; 230 V only behind an unidentified flag; agrees with 6000XP manual p.40 default 240, so EG4 wins over Lux SNA-US 6000 manual p.28's 230 V; the shipped selector is inferred, not captured) | HMI trace | — | — | — |
| HR 91 | EPSFreqSet | EPS (off-grid) output frequency set | Hz | 1 | 0 | yes | very high (HMI `EPS Frequency Set` 50/60 + 12000XP manual p.54 + Modbus PDF) | yes | very high (LCD Advanced `Grid Freq` 50/60 + 18kPV manual p.50 + Modbus PDF 50/60; writing 60 also reloads the 60 Hz grid-protection defaults) | yes | very high (LCD trace: setting 04, UPS area, second view: bit 3 of `0x200063bd` shows `50.0` / `60.0`, the Hz HR 91 serves; 6000XP manual p.40 setting 4: AC output frequency 50/60 Hz, default 60 (same byte `0x200063bd`; emulated code default 50); Modbus PDF agrees; served from byte `0x200063bd` (probe `0x1234` → `0x0032`); `tools/seg6k.py`; writes (`tools/write6k.py`): 50, 60; anything else gets exception 3, illegal value); default 60 Hz on a US grid profile ([factory restore](provenance.md#6000xp-factory-restore-defaults) trace: `All to Default` loads 60 Hz for grid-type selectors 1-4 and 50 Hz otherwise; agrees with 6000XP manual p.40 default 60, so EG4 wins over Lux SNA-US 6000 manual p.28's 50 Hz; the shipped selector is inferred, not captured) | HMI trace | — | — | — |

Enum values for HR 90 (register value → 12000XP HMI text), **all six rendered**:
`208` → `208/120 V`, `220` → `220/110 V`, `230` → `230/115 V`, `240` → `240/120 V`,
`200` → `200/100 V`, `127` → `127/220 V`. HR 91: `50` → `50Hz`, `60` → `60Hz`.

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| HR 90 EPSVoltageSet | Off-grid (EPS) output voltage, in whole volts, from a fixed option list that differs by model. 12000XP: 208, 220, 230, 240, 200, 127 (127 is the L-N value of the three-phase 127/220 V option; default 220 at cold boot); 6000XP: the same six (default 240 on a US profile; 127 isn't in its manual); 18kPV: 202, 208, 220, 230, 240 (default 230). Other values, including the Modbus PDF's 277, are refused. | corrects: the Overview's p.28 list (with 202) is the 18kPV's; the 12000XP and 6000XP take 200 and 127 instead. Adds: the per-model defaults |
| HR 91 EPSFreqSet | Off-grid output frequency, 50 or 60 Hz; other values are refused. On the 18kPV the same register is the LCD's rated `Grid Freq`, and writing 60 also reloads the 60 Hz grid-protection table (HR 25-62) and HR 21. Default 50 at cold boot on the 12000XP and 6000XP (60 on a 6000XP US profile). | adds: the 12000XP/6000XP EPS meaning (the Overview lists no EPS frequency setting) and the 18kPV table reload. Its "follows a 50 Hz grid automatically" is not traced |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| EPSVoltageSet (HR 90) | name | `EPSVoltageSet`, off-grid output voltage level (Modbus PDF p.19) | `EPS Voltage Set:` Settings › Application p1/4, row 1 | `EPS Voltage Set` (12000XP manual p.54, Fig 14.19, Application page 1/3); Monitor Center §16.2 (12000XP manual p.67, Fig 16.2) | very high |
|  | unit / scale | 1 V | register is the voltage in whole volts; HMI shows a fixed `NNN/NNN V` option string | V | very high |
|  | values / enum | `230, 240, 277, 208` | six options, each rendered: 208/120, 220/110, 230/115, 240/120, 200/100, 127/220 V (table above) | six options: 120/240, 127/220 three-phase, 100/200 split-phase, 120/208, 110/220, 115/230 | high: HMI (each value rendered) and the 12000XP manual agree on the six-option list. The Modbus PDF's list differs (`277` is refused by the firmware; 220/200/127 missing); the model's own sources settle it, so it's noted under discrepancies rather than rated conflict |
|  | default | — | `220/110 V` (cold-boot config, HR 90 reads 220) | 110/220 underlined as default (12000XP manual p.54) | high |
|  | write range | — | Modbus write accepts exactly {230, 240, 208, 220, 200, 127}, else exception 3; also rejected while status byte `0x2000d0e4+0xa0 == 2` (meaning of that state not identified) | — | medium (firmware only) |
| EPSFreqSet (HR 91) | name | `EPSFreqSet`, off-grid output frequency (Modbus PDF p.19) | `EPS Frequency Set:` Settings › Application p1/4, row 2 | `EPS Frequency Set` 60Hz / 50Hz (12000XP manual p.54, Fig 14.19) | very high |
|  | unit / values | 1 Hz, `50, 60` | `50Hz` / `60Hz`, both rendered | 60Hz, 50Hz | very high |
|  | default | — | `50Hz` on the cold-boot config (HR 91 reads 50) | 60Hz underlined as default (12000XP manual p.54; its own Fig 14.19 screenshot shows `50Hz`) | conflict (cosmetic: image cold-boot default vs 12000XP manual; a commissioned US unit is set to 60) |

### Trace evidence

- **Storage:** both live in one packed config byte `0x2000c86d` (`0x2000c85c+0x11`): bits 0-2 = EPS-voltage **code** 0-5, bit 3 = 60 Hz flag (bit 5 is HR 146 LineMode, see [HR146](HR146-LineMode.md)).
- **Modbus end:** HR getter `sub_0801d48c` case 90 reads `+0x11 & 7` and decodes through `sub_0801288a`: code `0→208, 1→220, 2→230, 3→240, 4→200, 5→127` (codes 6/7 → 230). Case 91 reads bit 3 through `sub_08012902`: `0→50, 1→60`. The write path in `sub_0801f596` checks the value is one of the six voltages / 50 or 60, re-encodes (`sub_080128c4` / `sub_08012920`) and stores the code / bit back into `+0x11`.
- **HMI end:** row drawers `sub_08008dc0` (voltage: `+0x11 & 7`, option table `0x0802ad00`, 6 × 10-char strings) and `sub_08008e2a` (frequency: bit 3, table `0x0802ad10`); their edit callbacks `sub_08008d34` / `sub_08008e08` write the same bits (`bfi` into `+0x11`). The option string index **is** the stored code, so register value ⇄ HMI text is fixed by the code table on both sides.
- **Render check:** seeded `+0x11` with codes 0-5 (alternating the 60 Hz bit) → Settings › Application p1 shows `208/120 V`, `220/110 V`, `230/115 V`, `240/120 V`, `200/100 V`, `127/220 V` in order, and `50Hz`/`60Hz` following bit 3.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 90 92 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

- **HR 90** (u16 `0x2000895a`, default 230) accepts exactly **202, 208, 220, 230 and 240**; any other value gets an exception. No LCD variable reads `0x2000895a` (checked every VP of the `51xx` settings block with `tools/dwin_vp_trace.py --settings`). The Advanced page's `Grid type` dropdown (18kPV manual p.50: 240/120V or 220/208) is VP `5112`, which reads `0x200089a1`, not HR 90. The 18kPV manual v2.7.6 has no EPS/off-grid output-voltage setting (searched: EPS voltage, output voltage, off-grid output, 202/208/230). The older revisions' web *Installer Settings* list `EPS Voltage Set(V)`, the inverter's output voltage (18kPV manual v2.4.2 p.47; also v2.1), with no values; that's web-page text, not an LCD figure ([provenance.md](provenance.md#older-18kpv-manual-revisions)). So HR 90 stays **medium** (firmware + manual name, no LCD field; re-checked 2026-12).
- **HR 91** (byte `0x2000895d`, default 50) accepts **50 and 60**. Writing 60 does more than store it: the firmware rewrites the whole grid-protection table ([`HR025_062`](HR025_062-grid-protection.md#18kpv)) with 60 Hz values. The frequency trips become 57.50/61.50 Hz, the trip times 5, the derate points 60.25/62.00 Hz, and so on. HR 21 is rewritten too.
- **HR 91 is LCD-traced** (found 2026-12; `trace18k.py` misses it because the VP is a transform, not a byte copy):
  - hop 1: the HR bank serializer serves HR 91 from byte `0x2000895d` (raw, 50 or 60);
  - hop 2: the settings filler `sub_08035600` writes VP `5113` = 1 when that byte is 60, else 0. Seeded with `tools/dwin_vp_trace.py`'s emulator: 50 → `0`, 60 → `1`, 0 → `0`, 1 → `0`;
  - hop 3: VP `5113` is an icon variable on the Advanced page (p43-45, top right, toggle entry on p43), values 0-1 → icons 212 `50` / 213 `60`, next to the painted label `Grid Freq`.
  - 18kPV manual p.50 (Advanced Settings): "Grid Frequency", 50Hz or 60Hz, set manually to 60 Hz when the loads are 60 Hz devices and there is no grid. The 18kPV manual p.50 figure shows the same `Grid Freq` dropdown.
  - So name, values and unit agree across LCD, 18kPV manual and Modbus PDF (`EPSFreqSet`, 50/60): **very high**.

### Terminology / discrepancies

- **HMI writes the pair larger-first** (`240/120 V`), the 12000XP manual smaller-first (`120/240`); same option. The register value is the HMI's *first* number — L-L for split-phase options, but `127` (L-N) for the three-phase `127/220 V` option.
- **Modbus PDF vs firmware value list:** the Modbus PDF lists `277`; the 12000XP rejects it, and the HMI and 12000XP manual both give the six-value list. Downstream maps should use the six firmware/HMI values.
- **18kPV wording:** the 18kPV LCD and manual call HR 91 `Grid Freq` / "Grid Frequency", the Modbus PDF `EPSFreqSet` (off-grid output frequency). Same setting: on the 18kPV it sets both the off-grid output frequency and, by reloading the grid-protection table, the rated grid frequency.
- **DSP push encoding (resolved 2026-12):** the push byte is the config code itself. Capturing block 0 `0x1a` on the factory after each single HR 90 write gave `208→0, 220→1, 230→2, 240→3, 200→4, 127→5`. A write of 277 is rejected and leaves the default 220, so the byte reads `0x01`. That is where the earlier `277→1` in [block-00](../ARM-USART3-DSP/block-00-output-priority.md) came from; block-00 and our encoder (`dsp_eps_volt_sel`, `src/dsp/dsp_config.c`) are now corrected.

### Monitor Center (2026-12)

Raised from medium to high under the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision, 2026-12): a concept a Monitor Center document defines, expands on or mentions raises a medium field to high. The per-source tables above predate it.

- **HR 90** `EPSVoltageSet`, 18kPV: Monitor Center Overview p.20, p.28 "EPS Voltage Set(V)", options 202, 208, 220, 230, 240, exactly the set the firmware accepts; 18kPV manual v2.4.2 p.47 web setting.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Parallel settings sync (HR 91, group 1):** [`tools/parallel_probe.py`](../../../tools/parallel_probe.py) `overwrite` (factory ARM, emulator). On a slave, a dongle write HR 91 = 60 is stored and sets the "changed locally" bit; the master's value 50 arriving with adopt bit 1 puts HR 91 back to 50, and without the bit it is ignored ([docs/52](../../52-parallel-operation.md) §6). Not in `make test` (probe tool).
- **HR 90 (EPSVoltageSet):** HMI enum edit — [`test_hmi.c`](../../../tests/test_hmi.c) (`HR_EPS_VOLT_SET`, clamp + write).
- **DSP config-push (T10/T25):** HR 90 and HR 91 share the packed config-frame byte **block 0 @0x1a** (low byte of DSP `0xAD83`): HR 90 EPS voltage → the 3-bit config code (`208→0, 220→1, 230→2, 240→3, 200→4, 127→5`, factory-captured per value), HR 91 EPS frequency → bit `0x08` when 60 Hz (factory-decoded). Routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`), and the value byte-for-byte in `test_ours_matches_factory_absolute` (HR 90 = 127 → code 5). All six codes and the freq bit are locked in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 90 | EPSVoltageSet | byte `0x200063bd` (probe `0x1234` → `0x00c8`) | `220` | p.40 setting 4: AC output voltage 200/208/220/230/240 VAC, default 240 (served from byte `0x200063bd` through a lookup; emulated code default 220) |
| HR 91 | EPSFreqSet | byte `0x200063bd` (probe `0x1234` → `0x0032`) | `50` | p.40 setting 4: AC output frequency 50/60 Hz, default 60 (same byte `0x200063bd`; emulated code default 50) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 90 | EPSVoltageSet | setting 04, UPS area, first view: bits 0-2 of `0x200063bd` index the same table the HR 90 getter uses (0 208, 1 220, 2 230, 3 240, 4 200, 5 127, 6/7 230 V), and the view shows the volts HR 90 serves; 127 V is not in the manual |
| HR 91 | EPSFreqSet | setting 04, UPS area, second view: bit 3 of `0x200063bd` shows `50.0` / `60.0`, the Hz HR 91 serves |
