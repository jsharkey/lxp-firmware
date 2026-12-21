# HR 114-119 — ClearFunction + derate / offset settings

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md). Spec-only (`idx`) group documented under T26.

| reg | name (Modbus PDF) | unit | note |
|---|---|---|---|
| HR 114 | ClearFunction | — (1 = clear) | command: clear parallel fault code — **not served on 12000XP (reads 0)** |
| HR 115 | OVFDerateStartPoint | 0.01 Hz | over-frequency derate start — **not served (reads 0)** |
| HR 116 | PtoUserStartdischg | 1 W | grid→user power at which battery discharge starts — **not served (reads 0)** |
| HR 117 | — | — | not in the published map |
| HR 118 | VbatStartDerating | 0.1 V | lead-acid discharge-derate knee — **not served (reads 0)** |
| HR 119 | wCT_PowerOffset | 1 W, **signed** | CT power offset (settings `+0x2f`); HMI `CT Power Offset:` |

A mixed group: **HR 114 is a command** (write to clear the parallel-system fault
code), the rest are **derate / offset settings** — over-frequency derate start
(HR 115), the grid-to-user power at which battery discharge starts (HR 116), the
lead-acid battery-voltage derate knee (HR 118), and the CT power offset (HR 119).
HR 117 is reserved. On the 07 image only **HR 119** is implemented; the HR getter
serves a constant 0 for 114-118.

## Classification / provenance

- **HR 119 (wCT_PowerOffset)** is persisted — settings `+0x2f` in our map
  ([`settings_map.h`](../../../include/inv/settings_map.h)), and edited on the HMI
  (Settings › Other). The write handler accepts −199..+199 W.
- **HR 114-118**: the HR getter reads no RAM for them (`reads=[]`), so they read 0 on
  the factory regardless of state — **corrected:** the earlier "default-off derate
  settings the factory also powers up at 0" overstated it; there is no backing field
  to default. Write acceptance for these addresses is not pinned.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 114 | ClearFunction | Clear parallel fault code (command) | — | 1 | 0 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | medium (firmware + Modbus PDF: served from `0x20009af6`; only 1 is accepted, and it isn't stored: a one-shot clear command; 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 115 | OVFDerateStartPoint | Over-frequency derate start | Hz | 0.01 | 2 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | medium (firmware: u16 `0x2000894c`, default 5025 = 50.25 Hz, writes 5001-5199; no LCD field; 18kPV manual silent) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 116 | PtoUserStartdischg | Grid import level to start battery discharge | W | 1 | 0 | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | very high (LCD `Discharge start power(W)` 1 W + 18kPV manual p.48 + Modbus PDF `PtoUserStartdischg`) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 118 | VbatStartDerating | Lead-acid discharge derate start voltage | V | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | yes | very high (LCD Charge › Lead-acid `Start derate Volt(V)` 0.1 V + 18kPV manual p.48 + Modbus PDF; writes 400-529) | no | n/a (not served: constant 0 on ccaa-xx12xx) | HMI trace | — | — | — |
| HR 119 | wCT_PowerOffset | CT power offset | W | 1 (int16 signed) | 0 | yes | very high (HMI `CT Power Offset` 1 W signed + 12000XP manual p.59 + Modbus PDF); range medium (HMI only) | no | medium (firmware: s16 `0x20008a3a`, default −400 W; writes accept any word; no LCD field; 18kPV manual silent) | yes | very high (name/unit: LCD trace: setting 23 `CT SET`, third view `CT nnn`: seeding u16 `0x200063db` with 200 / −100 (65436) shows `200` / `-100` (signed, 1 W, as the Modbus PDF); 1000 overflows the 3-digit field (`A00`); served from u16 `0x200063db` raw; 6000XP manual silent (setting 23 is not in the v1.7.3 manual's list), but Lux SNA-US 6000 manual p.33 setting 23 `CT Offset` › `Internal CT Offset`, −200~200 W, default 20 W (= emulated code default 20 and the [factory restore](provenance.md#6000xp-factory-restore-defaults) value) names it: LCD + Lux manual + Modbus PDF agree on name and signed 1 W; `tools/seg6k.py`; writes (`tools/write6k.py`): -199..199 signed; anything else gets exception 3, illegal value); range medium (Lux manual −200~200 W vs firmware writes −199~199 W, one step apart at each edge; the Modbus PDF's ±1000 W doesn't apply; the LCD edit range is untraced) | HMI trace | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 114 ClearFunction | Modbus PDF p.21 | `ClearFunction` | write 1 to clear the parallel-connection fault code |
|  | others | — | silent (no screen, no manual entry) |
| HR 115 OVFDerateStartPoint | Modbus PDF p.21 | `OVFDerateStartPoint` | over-frequency derating start point, 0.01 Hz, 5000-5200 |
|  | others | — | silent (no screen, no manual entry) |
| HR 116 PtoUserStartdischg | Modbus PDF p.21 | `PtoUserStartdischg` | grid-to-user power above which the battery is used, 1 W, from 50 W |
|  | 18kPV LCD | `Discharge start power(W)` discharge page (p22, p30) | whole W entry |
|  | 18kPV manual p.48; LCD Menu Map | `Discharge start power(W)` / `Discharge Start Power (W)` | battery starts discharging once grid import passes it; minimum 50 |
|  | Lux LXP-LB-US 12K manual p.36 (18kPV) | `Discharge start power(W)` | minimum 50 |
|  | Monitor Center Overview p.25, p.37; 18kPV manual v2.4.2 p.52 | `Start Discharge P_Import(W)` | battery takes the load once grid import exceeds it; default 100 W, adjustable 50-100 |
| HR 118 VbatStartDerating | Modbus PDF p.21 | `VbatStartDerating` | lead-acid: cut discharge power along a curve below this voltage; above the cut-off + 2 V |
|  | 18kPV LCD | `Start derate Volt(V)` Charge › Lead-acid block (p26, p33) | 0.1 V entry |
|  | 18kPV manual p.48; LCD Menu Map | `Start derate Volt(V)` / `Start Derate Volt(V)` | the lead-acid derating voltage |
| HR 119 wCT_PowerOffset | Modbus PDF p.21 | `wCT_PowerOffset` | signed CT power compensation, 1 W, ±1000 W, import positive |
|  | 12000XP HMI | `CT Power Offset:` Settings › Other row 1 | signed whole W, −200..+200 in 5 W steps |
|  | 12000XP manual p.59 | `CT Power Offset` (Fig 14.27) | configure the CT power offset, 0 W |
|  | 6000XP LCD | setting 23 `CT SET`, view `CT nnn` | signed whole W |
|  | Lux SNA-US 6000 manual p.33 (6000XP) | setting 23 `CT Offset` › `Internal CT Offset` | −200~200 W, default 20 W |

| field | description | vs Monitor Center |
|---|---|---|
| HR 114 ClearFunction | Write-only command: 1 clears the parallel-system fault code (Modbus PDF meaning). Served on the 18kPV only, where only 1 is accepted and nothing is stored; the 12000XP and 6000XP read a constant 0. The clear's effect is not traced. | — (silent) |
| HR 115 OVFDerateStartPoint | Over-frequency power-derate start frequency, 0.01 Hz. Served on the 18kPV only (default 50.25 Hz, writes 50.01-51.99 Hz); 12000XP and 6000XP read 0. The derate behaviour itself is not traced. | — (silent; the 18kPV v2.4.2 chapter's `OVF Load Derate Enable` is a separate on/off) |
| HR 116 PtoUserStartdischg | Grid import power, whole W, above which the battery starts discharging to cover load. Served on the 18kPV only (12000XP and 6000XP read 0); the 18kPV accepts any word. | adds: 18kPV only and the write range. Its default 100 W and 50-100 W range are not enforced on the Modbus path; default not traced |
| HR 118 VbatStartDerating | Lead-acid battery voltage, 0.1 V, below which discharge power is derated. Served on the 18kPV only (writes 40.0-52.9 V); 12000XP and 6000XP read 0. The derate curve is not traced. | — (silent) |
| HR 119 wCT_PowerOffset | Signed offset, whole W, added to the grid CT power reading (import positive). 12000XP: HMI −200..+200 in 5 W steps, Modbus −199..+199; 6000XP: −199..+199, default 20; 18kPV: any word, default −400. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| ClearFunction (HR 114) | all | `ClearFunction`, 1 = clear parallel fault code (Modbus PDF p.21) | no field; getter `reads=[]` | not mentioned | low |
| OVFDerateStartPoint (HR 115) | all | 0.01 Hz, 5000-5200 (Modbus PDF p.21) | no field; getter `reads=[]` | not mentioned | low |
| PtoUserStartdischg (HR 116) | all | 1 W, "50 W-" (Modbus PDF p.21) | no field; getter `reads=[]` | not mentioned | low |
| VbatStartDerating (HR 118) | all | 0.1 V, "> CutVoltForDischg + 2 V", lead-acid (Modbus PDF p.21) | no field; getter `reads=[]` | not mentioned | low |
| wCT_PowerOffset (HR 119) | name | `wCT_PowerOffset`, CT power compensation, PtoUser direction positive (Modbus PDF p.21) | `CT Power Offset:` Settings › Other row 1 | `CT Power Offset` (12000XP manual p.59, Fig 14.27) | very high |
|  | unit / scale | 1 W, signed short | 1 W, signed (seed `0xffd3` = −45 → `-45W`) | W (`0W`) | very high |
|  | range | ±1000 W | HMI editor `sub_08008182`: edits value+200 in 0..400 step **5** → −200..+200 W in 5 W steps; Modbus write (`sub_0801f596` @0x08020e5e): −199..+199 accepted | not stated (12000XP manual p.59) | medium (HMI editor only; 12000XP manual silent). The Modbus PDF's ±1000 differs from the firmware's ±200/±199 (HMI and Modbus differ by the ±200 endpoints): noted below, not a conflict with the model's own sources |
|  | default | — | unseeded HMI render `0W` | 0 W (12000XP manual p.59) | high — but `reg_ram_trace`'s boot snapshot read 20; unresolved which boot state is canonical |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c` reads `0x2000c88b` (settings `+0x2f`, u16, raw); write handler stores the signed value there after the ±199 check and marks settings dirty.
- **HMI end:** editor `sub_08008182` loads `ldrsh [+0x2f]`, adds 200 and edits that (step 5, 0..400) with setter `sub_08008166` (`value − 200 → +0x2f`).
- **Render check:** seeded `0x2000c88b = 0xffd3` → Settings › Other `CT Power Offset: -45W`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 114 120 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

**On the 18kPV these registers are served.** On the 12000XP image HR 114-119 read 0.

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 114 | `0x20009af6` | — | — |
| HR 115 | u16 `0x2000894c` | — | — |
| HR 116 | u16 `0x200089f8` | `513F` | discharge page (p22, p30) `Discharge start power(W)`, 5.0 |
| HR 118 | u16 `0x200089fc` | `513E` | Charge › Lead-acid block (p26, p33) `Start derate Volt(V)`, 2.1 |
| HR 119 | s16 `0x20008a3a` | — | — |

Writes, with the defaults loaded:
- HR 114 accepts only 1, and nothing is stored.
- HR 115 accepts 5001-5199.
- HR 116 accepts any word.
- HR 118 accepts 400-529.
- HR 119 accepts any word.

**18kPV manual:**
- HR 116: 18kPV manual p.48 (Discharge Setting) describes `Discharge start power(W)`: the battery starts discharging once grid import exceeds it, minimum 50. That matches the LCD field and the Modbus PDF's `PtoUserStartdischg` ("50 W-"), so **very high**. The firmware itself accepts any word.
- HR 118: the 18kPV manual p.48 figure (Charge page) shows `Start derate Volt(V)` in the `Lead-acid` block, which is where the LCD page image (p26) has it. **Corrected:** this file used to place it on the Debug page; the field sits on Charge › Lead-acid (p26/p33). LCD + 18kPV manual + Modbus PDF: **very high**. The 18kPV manual has no text for it beyond "follow the battery maker's recommendation".
- HR 114, 115, 119: no mention (searched: clear, parallel fault, derate, over-frequency, frequency-watt settings, CT offset/compensation). No `51xx` settings VP reads `0x20009af6`, `0x2000894c` or `0x20008a3a` (`tools/dwin_vp_trace.py --settings`). They stay **medium** (firmware + Modbus PDF).

### Terminology / discrepancies

- Modbus PDF `wCT_PowerOffset` vs HMI/12000XP manual "CT Power Offset" — same field. The Modbus PDF names the positive direction (PtoUser = import).
- **HR 119 range:** Modbus PDF ±1000 W; 12000XP HMI −200..+200 W in 5 W steps, Modbus write −199..+199; 18kPV any word.
- Fan slope / max-speed rows on the same Other tab are not part of these registers.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Flash persistence (T03):** HR 119 (wCT_PowerOffset, `+0x2f`) is pinned in the
  shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../tests/settings_persist_contract.py))
  and round-trips **cross-image** in [`test_persist_crossimage.py`](../../../tests/test_persist_crossimage.py)
  (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`).
- **Whole-surface parity (T23):** HR 114-119 are read on both images and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py) — all in the **match**
  bucket (ours == factory at boot: HR 119 offset 0, the derates off, the command idle).
  Focused vectors (HR 119 persistence; HR 114 clear-fault effect; the derate knees) are
  hand-offs to T03 / the protection-logic work.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 114 | ClearFunction | not served (constant, no RAM read) | `0` | silent |
| HR 115 | OVFDerateStartPoint | not served (constant, no RAM read) | `0` | silent |
| HR 116 | PtoUserStartdischg | not served (constant, no RAM read) | `0` | silent |
| HR 118 | VbatStartDerating | not served (constant, no RAM read) | `0` | silent |
| HR 119 | wCT_PowerOffset | u16 `0x200063db` raw | `20` | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 119 | wCT_PowerOffset | setting 23 `CT SET`, third view `CT nnn`: seeding u16 `0x200063db` with 200 / −100 (65436) shows `200` / `-100` (signed, 1 W, as the Modbus PDF); 1000 overflows the 3-digit field (`A00`) |
