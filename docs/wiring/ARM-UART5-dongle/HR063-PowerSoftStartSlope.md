# HR 63 — PowerSoftStartSlope (loading rate)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md). Spec-only (`idx`) register documented under T26.

| reg | name | unit | note |
|---|---|---|---|
| HR 63 | PowerSoftStartSlope | ‰/min | power ramp (soft-start) rate |

The **soft-start loading rate**: how fast the inverter ramps its output power after
start-up or after a disturbance, in per-mille of rated power per minute. A grid-support
parameter (gentle re-connection), sitting just below the grid-code protection block
(HR 25-62) in the map.

## Classification / provenance

**Persisted setting (factory default, ours-gap).** HR 63 shows **"known-diff: no HR
default"** in the T23 sweep ([`regsweep_expected.py`](../../../tests/regsweep_expected.py))
— the factory powers up with a provisioned ramp rate while ours boots `0`, and it is
not yet in our persistence map ([`settings_map.h`](../../../include/inv/settings_map.h)):
a **settings-defaults gap** (T03/T12), not a live/computed register.

**Factory encoding (ceaa-07xx trace):** the factory keeps HR 63 in **one byte**
(`0x2000cd64`) holding *value ÷ 10*. A write of 0-1000 is accepted and stored as
`value/10` (truncated). A read returns `byte × 10`, so read-back is quantised to
steps of 10 ‰/min. Writes ≥1001 → exception 3. Default byte is 10, so HR 63 reads
**100**. On config load, a byte >100 is reset to 10. So the factory's working range
is **0-1000 ‰/min**, not the Modbus PDF's 1-4000.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | power soft-start (loading) rate | ‰/min | 1 (factory resolution 10) | 0 | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer; no byte of DSP blocks 0-15 moves (full frames, HR 21 b1 control); ceaa-07xx; was conflict (range/scale: factory 0-1000 in steps of 10 vs Modbus PDF 1-4000; no HMI field, 12000XP manual silent); name medium (served setting, firmware trace + Modbus PDF); unit low (Modbus PDF only)) | no | high name, medium unit (Monitor Center: 18kPV manual v2.4.2 p.50 web setting `Power Soft Start Slope(%/min)` (Installer Settings, a Monitor Center chapter); unit stays medium: %/min there, but the stored scale (‰ or %) isn't traced; was medium: name: firmware trace + Modbus PDF + Lux LXP-LB-US 12K manual p.45 Rule 21 enter service `Ramp rate`, the output-power rise at start-up; u16 `0x20008950`, writes 0-60000, pushed raw into an outbound frame; no LCD field, 18kPV manual silent); unit medium (Lux gives %Pn/min, default 20, adjustable 6-6000 (its min/max columns are swapped); the firmware's 60000 ceiling = 6000 %Pn/min at 0.1 %/min, i.e. the Modbus PDF's ‰/min, not its 'percent per minute' wording); range: the firmware's ceiling agrees with Lux, the Modbus PDF's 1-4000 does not hold; the firmware also accepts 0-5) | no | n/a (unused: ARM readers only defaults, sanitizer, getter, writer and the block-8 staging; block 8 `0x15`, which DSP `CCAA-xxxx12` drops (no block-8 case); ccaa-xx12xx; on ccaa-xx15xx + CCAA-xxxx15 the block is parsed into `0x9b08`, which nothing reads (parsed-but-never-read proof, accepted); was low (Modbus PDF only: served from byte `0x200068b4` (probe `0x1234` → `0x0208`); 6000XP manual silent; writes (`tools/write6k.py`) accept 0-1000 and store it rounded down to a multiple of 10, as on the 12000XP; the Modbus PDF's 1-4000 doesn't match, so the row stays low)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 63 PowerSoftStartSlope | Modbus PDF p.18 | `PowerSoftStartSlope` | loading rate: output-power rise per minute, ‰/min, 1-4000 (its text says percent) |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Ramp rate` | Rule 21 enter-service table: output-power rise at normal start-up, default 20 %Pn/min, adjustable 6-6000 (min/max columns swapped) |
|  | 18kPV manual v2.4.2 p.50 (Installer Settings, a Monitor Center chapter) | `Power Soft Start Slope(%/min)` | how fast the inverter brings grid input back after an outage |
|  | others | — | silent (no screen on any model; 12000XP, 18kPV v2.7.6 and 6000XP manuals and the Monitor Center Overview don't mention it) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 63 PowerSoftStartSlope | Soft-start (ramp) rate of the inverter's output power. The 12000XP and 6000XP keep it in one byte as value ÷ 10: writes 0-1000, read back in steps of 10, default 100; the 12000XP has no consumer for it. The 18kPV stores 0-60000 as written and copies it into an outbound control frame. The unit is unsettled: the Modbus PDF says ‰/min, the 18kPV v2.4.2 label %/min and Lux %Pn/min. | adds: the per-model encoding and range. The v2.4.2 "after an outage" reading is not traced, and its %/min unit doesn't settle the ‰ vs % question |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| PowerSoftStartSlope (HR 63) | name | `PowerSoftStartSlope`, loading rate as % power per minute (Modbus PDF p.18) | not on any screen; no HMI reader of `0x2000cd64`; no label string | not mentioned (searched: soft, ramp, slope, loading rate, reconnect, gradient; LCD §14, Monitor Center §16 pp.65-72; the only "slope" hits are the fan-speed slopes, p.59/p.71) | medium (firmware trace: a served, validated, persisted setting + Modbus PDF name; no rating signal) |
|  | unit / scale | ‰/min, raw (Modbus PDF p.18) | — (firmware: register = byte × 10) | — | low (unit from the Modbus PDF only, and its unit and description disagree by ×10; the ×10 encoding is firmware-traced) |
|  | range / default | 1-4000 (Modbus PDF p.18) | — (firmware: write window 0-1000, default 100, sanitizer >1000 → 100) | — | conflict: the factory rejects everything above 1000 that the Modbus PDF allows. With the unit itself unsettled (‰ vs %), this may be a scale difference, not just a range one; neither the HMI nor the 12000XP manual can decide it |

### Trace evidence

- **Modbus end (read):** getter `sub_0801d48c` @`0x0801da96`: `ldrb [0x2000cd64]` then `smulbb ×10` (probe `0x34 → 0x0208`). Boot value 100 (`tools/reg_ram_trace.py hr 63 64`).
- **Modbus end (write):** writer `sub_0801f596` @`0x08020760`: reject `≥0x3e9` (1001) with exception 3, else `sdiv /10` → `strb 0x2000cd64`, then set the change flag.
- **Defaults / sanitizer:** `sub_08012f06` stores byte 10. `sub_08013808` resets a byte ≥101 to 10.
- **HMI end:** `tools/ramxref.py 0x2000cd64 0x2000cd65` finds only those four functions (defaults, sanitizer, getter, writer). No HMI code and no other consumer reads `0x2000cd64` by constant base (a register-indexed or memcpy copy into a DSP block would not show). *(2026-12: the DSP sweep closes that gap, see [Never used](#never-used-on-the-12000xp-or-6000xp-2026-12).)*
- **Render check:** not applicable (no screen field).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 63 64 --writes`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 63 is stored as a u16 at `0x20008950` (boot 0 in the cold emulator). It accepts 0-60000 and refuses anything above. No VP carries it, so there is no LCD field. Unlike the 12000XP, the 18kPV **does use it**: `RAMXREF_FW=reference/FAAB-1Bxx_20240528_App.bin tools/ramxref.py 0x20008950` finds a reader `sub_080232b4` that copies it big-endian into bytes `0x19`/`0x1a` of an outbound frame, right after a byte that is HR 65 (`0x20008909`) or a constant 100, depending on mode flags. Which link that frame travels on is not traced. This proves HR 63 is a live control setting on the 18kPV; it does not prove the unit.

18kPV manual: silent (searched: soft, ramp, slope, loading rate, reconnect, gradient). So the 18kPV rating is medium on the name (firmware trace + Modbus PDF), with the range (0-60000 accepted vs Modbus PDF 1-4000) unresolved and the unit from the Modbus PDF only.

### Never used on the 12000XP or 6000XP (2026-12)

HR 63 rates **n/a (unused)** on both models under the [never used](provenance.md#never-used-fields-owner-decision-2026-12) rule. The old ratings stay in the cells as "was …". The 18kPV is unchanged.

- **12000XP (`ceaa-07xx`).** Readers of `0x2000cd64`: the defaults writer `sub_08012f06`, the sanitizer `sub_08013808` (a byte ≥101 → 10, clamp only), the getter `sub_0801d48c` and the writer `sub_0801f596`. A single-write sweep over DSP blocks 0-15, full frames, with HR 63 = 100 vs 500 and 0 vs 1000, each on a fresh boot: no byte moves. Block 9 `0x17`-`0x1b` is clock residue and is left out. Control: HR 21 bit 1 moves block 0 `0x2c`.
- **6000XP, ARM.** `ccaa-xx12xx`, byte `0x200068b4`: defaults `sub_08014d28`, sanitizer `sub_080157ec` (the same clamp), getter `sub_0803468c`, writer `sub_08036524`, and the block-8 staging routine `0x0801f0da` (only caller: the block-8 filler). `tools/dsppush6k.py` with 100 vs 500 and 0 vs 1000 moves only block 8 `0x15`. `ccaa-xx15xx`, byte `0x20009e00` (settings base `0x20009df8` + 8): the same five roles (`sub_08014e98`, `sub_08015b00`, `sub_08036750`, `sub_08038750`, staging `0x08020ee4`).
- **6000XP, DSP.** `CCAA-xxxx12` drops block 8. `CCAA-xxxx15` parses `0x15`-`0x18` into `0x9b08`, with HR 63 as the top byte, and nothing in that image reads `0x9b08`/`0x9b09` ([trace](HR025_062-grid-protection.md#hr-59-62-never-used-on-either-model-2026-12)).
- **HMI:** no screen field on either model (12000XP: no HMI reader; 6000XP traced: no).
- The Modbus PDF range/scale discrepancy below still describes what the register accepts. On these two models the value just has no effect.

### Terminology / discrepancies

- Modbus PDF unit "‰/min" next to a description of "percent power increase per minute". The two are inconsistent by a factor of 10, and nothing on the 12000XP or 18kPV decides which is right.
- **Range/resolution (12000XP):** Modbus PDF 1-4000 vs factory 0-1000 in steps of 10. A write of e.g. 255 reads back as 250. Ours boots 0 (known-diff above); to match, ours needs default 100 and the ÷10 byte store.
- **Range (18kPV):** 0-60000 accepted, stored as written (no ÷10 quantisation), so the two models handle the register differently.

### Monitor Center (2026-12)

Raised from medium to high under the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision, 2026-12): a concept a Monitor Center document defines, expands on or mentions raises a medium field to high. The per-source tables above predate it.

- **HR 63** `PowerSoftStartSlope`, 18kPV: 18kPV manual v2.4.2 p.50 web setting `Power Soft Start Slope(%/min)` (Installer Settings, a Monitor Center chapter). Unit stays medium: %/min there, but the stored scale (‰ or %) isn't traced.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Whole-surface parity (T23):** HR 63 is read on both images and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py) — a tracked
  **known-diff: no-default** (ours boots 0). Adding it to the T03 `SETTINGS_MAP`
  persistence vectors (and our persistence map) is the follow-on.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | byte `0x200068b4` (probe `0x1234` → `0x0208`) | `100` | silent |
