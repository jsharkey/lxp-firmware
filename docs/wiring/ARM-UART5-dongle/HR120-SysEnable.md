# HR 120 — stSysEnable (bitfield)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| bit | field | values |
|---|---|---|
| 0 | HalfHourACChrStartEn | 0/1 — gates the OptimalChg_DisChg half-hour table ([HR 126-131](HR126_131-OptimalChg_DisChg.md)); **dormant in ceaa-07xx** (docs/31 Q5) |
| 1-3 | ACChargeType | 0 disable, 1 by time, 2 by voltage, 3 by SOC, **4 voltage and time, 5 SOC and time** (4/5: 12000XP HMI + manual, not in the PDF) |
| 4-5 | DischgCtrlType | 0 by voltage, 1 by SOC (PDF also lists 2 both — not offered on the 12000XP, rewritten at boot) |
| 6 | OnGridEODType | 0 by voltage, 1 by SOC (no HMI control / ARM reader on the 12000XP) |
| 7 | GenChargeType | 0 by battery voltage, 1 by SOC |

## Side-effects of writing

**System-behaviour mode selectors** (how AC-charge, discharge control, on-grid EOD
and generator-charge decide their thresholds). Persisted to config flash and
pushed to the DSP in the config snapshot over USART3
([`docs/08`](../../08-arm-dsp-config-protocol.md)). These select *which* of the
threshold registers (voltage vs SOC) are active.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 120 bit 0 | stSysEnable.HalfHourACChrStartEn | Half-hour AC-charge start enable | bool | — | — | no | low (no ARM reader; masked out of the DSP push) | no | low (stored in `0x20008a48`; no LCD field) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 120 bits 1-3 | stSysEnable.ACChargeType | AC charge based on (0-5) | enum | — | — | yes | high | no | conflict (the LCD shows only bit 1, as the AC-charge page's `According to SOC/Volt` checkbox; the PDF's value 1 = by time) | HMI trace |
| HR 120 bits 4-5 | stSysEnable.DischgCtrlType | Discharge control (0 voltage, 1 SOC) | enum | — | — | yes | very high (0, 1); conflict (2) | no | low (stored; no LCD field) | HMI trace |
| HR 120 bit 6 | stSysEnable.OnGridEODType | On-grid EOD by (0 voltage, 1 SOC) | enum | — | — | no | low | no | low (stored; no LCD field) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 120 bit 7 | stSysEnable.GenChargeType | Generator charge type (0 voltage, 1 SOC) | enum | — | — | yes | very high | no | low (stored; no LCD field) | HMI trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ACChargeType (bits 1-3) | name | `stSysEnable.bit.ACChargeType` (protocol p.21) | `AC Chg Based On:` Settings › Charge p2/4 | `AC Chg Based On` (p.55, Charge tab p2/3) | high (PDF name differs) |
|  | value table | 0 disable · 1 by time · 2 by voltage · 3 by SOC (range 0-3, p.21) | rendered: **0** `Disable` · **2** `According to Bat Volt` · **4** `Battery Volt and Time` · **5** `Battery SOC  and Time`; table-traced, not rendered: **1** `According to time` · **3** `According to Bat SOC` (table `0x0802acf0`, 6 entries) | `Disable` \| `According to Time` \| `According to Bat Voltage` \| `According to Bat SOC` \| `Battery Volt and Time` \| `Battery SOC and Time` (p.55; per-mode sub-options p.56-57) | very high for 0-3; **high for 4, 5 (HMI + manual; PDF lacks them)** |
|  | range held | 0-3 | boot sanitiser: ≥ 6 → 1 | six options | high (0-5) |
|  | layout effect | — | selects the sub-fields on Charge p2 (4: time windows + battery-voltage start/end; 5: time windows + SOC start/end; 2: voltage start/end only; 0: none) | sub-options per mode (p.56-57) | high |
| DischgCtrlType (bits 4-5) | name | `stSysEnable.bit.DischgCtrlType` (p.21) | `Discharge Control:` Settings › DisCharge p1/3 | `Discharge Control` (p.58; Monitor Center p.70) | very high |
|  | value table | 0 by voltage · 1 by SOC · 2 both (p.21) | rendered: **0** `Use Vol` · **1** `Use SOC` (table `0x0802ad50`, 2 entries — no text for 2) | `Use Vol` \| `Use SOC` (p.58) | very high for 0/1; **conflict for 2** — PDF only; the HMI has no option for it and the boot sanitiser rewrites 2/3 to 0 or 1 (by battery type, `0x2000c867` bits 8-9) |
|  | default | — | boot read 1 (SOC) | `Use SOC` underlined (p.58) | high |
|  | layout effect | — | also switches the DisCharge p1 threshold rows (Battery Warning / Cut-off / **On Grid EOD** / Recovery) between `…Volt` and `…SOC` | — | high |
| OnGridEODType (bit 6) | name / values | `stSysEnable.bit.OnGridEODType`, 0 voltage / 1 SOC (p.21) | **no HMI field and no ARM-side reader**: the `On Grid EOD` row follows bits 4-5, not bit 6 (bit 6 = 0 while the row shows `On Grid EOD SOC`) | not separate: On-Grid EOD is shown in the Discharge Control mode | low (PDF only; reaches the DSP in the config push) |
| GenChargeType (bit 7) | name | `stSysEnable.bit.GenChargeType` (p.21) | `Generator Charge Type:` Settings › Charge p3/4 | `Generator Charge Type` (p.57; Monitor Center p.69) | very high |
|  | value table | 0 battery voltage · 1 battery SOC (p.21) | rendered: **0** `Use Vol` · **1** `Use SOC` (table `0x0802ad20`); also switches `Gen Charge Start/End Bat Volt`↔`SOC` rows | `Use Vol` \| `Use SOC` (p.57) | very high |
| HalfHourACChrStartEn (bit 0) | name / values | 0 disable / 1 enable, default 0 (p.21) | no HMI field; no ARM reader extracts bit 0 | not mentioned | low |
| bits 8-15 | — | not defined (p.21) | not on the HMI; boot sanitiser clears bit 9 | — | low |

### Trace evidence

- **Modbus end:** holding getter case 120 reads the halfword `0x2000c88f` (= `0x2000c85c+0x33`), raw. Boot value `0x0090` = DischgCtrlType 1, GenChargeType 1, ACChargeType 0.
- **HMI end:** display/edit pairs `sub_08008a78`/`sub_08008a4c` (bits 1-3, `ubfx #1,#3` / `bfi #1,#3`), `sub_08009d72`/`sub_08009d50` (bits 4-5), `sub_080090e8`/`sub_080090c0` (bit 7). Layout gates `sub_0800cea6` (bits 1-3), `sub_0800d092` (bit 7), `sub_0800d274`, `fn_Smart_Load`, `fn_AC_Couple` (bits 4-5). Of every reader of `0x2000c88f` in the image, none extracts bit 0 or bit 6.
- **Render checks:** `0x2000c88f` = `0x94` → `According to Bat Volt`; `0x98` → `Battery Volt and Time`; `0x9a` → `Battery SOC  and Time`; `0x90` (boot) → `Disable` (Charge p2). `0x10` → `Generator Charge Type: Use Vol` + Volt rows; `0x90` → `Use SOC` + SOC rows (Charge p3). `0x80` → `Discharge Control: Use Vol` + Volt rows; `0x90` → `Use SOC` + SOC rows (DisCharge p1).
- **Boot sanitiser** `sub_08013808`: ACChargeType ≥ 6 → 1; a range check on GenChargeType (bit 7 ≥ 2, never true); DischgCtrlType ≥ 2 → 0 or 1 by battery type; HR 120 bit 9 cleared.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 120 121 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 120 is stored as **one byte** at `0x20008a48` (default 0). Writes accept any word but keep only the low byte: 256 stores 0.

The only bit that reaches the LCD is **bit 1**, as `510E` bit 1: the AC-charge page's (p21) `According to SOC/Volt` checkbox. Bits 2-3 of ACChargeType and bits 0 and 4-7 reach no VP. So the LCD offers a single "by SOC/voltage" switch, while the PDF has a 0-3 enumeration in which value 1 (bit 1 alone) means "by time". The two disagree until the 18kPV's AC-charge logic is traced.

### Terminology / discrepancies

- **ACChargeType 4/5 (`Battery Volt and Time`, `Battery SOC and Time`)** exist on the 12000XP HMI and in the manual but **not in the PDF** (which stops at 3). A downstream enum should carry 0-5.
- **DischgCtrlType 2 ("both")** is PDF-only; the 12000XP offers two options and rewrites 2 at boot.
- HMI/manual `Use Vol` / `Use SOC` = PDF "according to voltage / SOC". Manual Charge p2 says `According to Bat Voltage`; the HMI string is `According to Bat Volt`.
- OnGridEODType (bit 6) has no visible control on the 12000XP; the panel ties the On-Grid EOD threshold to Discharge Control.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 120 (stSysEnable):** [`test_dsp_config.c`](../../../tests/test_dsp_config.c) sets `HR_SYS_ENABLE` into the config push. Its **ACChargeType** field is exercised as the AC-charge gate (config +0x33) by [`test_timewindow.py`](../../../tests/test_timewindow.py) / [`timewindow_contract.py`](../../../tests/timewindow_contract.py) `acchg`.
- **DSP config-push (T10/T25):** SysEnable is pushed to config-frame **block 0 @0x19** as `value & 0xFE` (bit0 cleared; high byte of DSP `0xAD83`). Routing verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH`); the mask is locked in [`test_dsp_config.c`](../../../tests/test_dsp_config.c). See the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md).
- **DischgCtrlType (bits 4-5):** selects the discharge-control gate mode. The **by-voltage** gate (`sub_0801ed28`, latched hysteresis on battery voltage vs `settings+0x46/+0x48`) is reverse-engineered + reproduced in [`test_dischg_gate.py`](../../../tests/test_dischg_gate.py) / [`dischg_gate_contract.py`](../../../tests/dischg_gate_contract.py) (factory oracle) and ours' [`test_dischg_gate.c`](../../../tests/test_dischg_gate.c) (`inv_dischg_volt_gate`); see [`docs/41`](../../41-charge-discharge-schedule-gates.md). The by-SOC mode depends on the battery-limit struct (T11).
- **Flash persistence (T03):** HR 120 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../tests/test_arm_sim.py)).
