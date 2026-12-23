# HR 63 — PowerSoftStartSlope (loading rate)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | Power soft-start rate | How fast the output power rises after the unit connects. **12000XP:** Kept in steps of 10. **18kPV:** The unit isn't traced; the manual gives 1-100 %/min. The Modbus PDF's 1-4000 doesn't hold. **6000XP:** Kept in steps of 10. **XR 60:** Used only with HR 21 bit 6 set. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- **Only the 18kPV does anything with it.** The 12000XP and 6000XP store it and serve it back, but nothing reads it.
- **The encoding differs.** The 12000XP and 6000XP keep one byte holding value ÷ 10, so a write is rounded down to a
  multiple of 10 (255 reads back as 250). The 18kPV stores the value as written.
- **The range differs:** 0-1000 on the 12000XP and 6000XP, 0-60000 on the 18kPV. The Modbus PDF's 1-4000 fits neither.
- **The unit is unsettled:** ‰/min (Modbus PDF), %/min (18kPV manual v2.4.2) or %Pn/min (Lux). See [Conflicts](#conflicts).

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | ‰/min | 1 | 0 | no | n/a (unused) | Modbus 0-1000 (100) |

By name this is the soft-start loading rate: how fast the inverter ramps its output power after start-up or after a
disturbance (gentle re-connection), just below the grid-code protection block (HR 25-62) in the map. On this model the
stored value has no effect.

- **Served from:** byte `0x2000cd64` × 10. The default byte is 10, so HR 63 reads 100.
- **Shown as:** nothing.
- **Writes:** 0-1000 accepted and stored as value ÷ 10, truncated; 1001 and above get exception 3.
- **Config load:** a byte above 100 is reset to 10.
- **Ours differs:** the factory boots with 100, ours boots `0`. The T23 sweep lists it as **"known-diff: no HR default"**
  ([`regsweep_expected.py`](../../../tests/regsweep_expected.py)), and it isn't yet in our persistence map
  ([`settings_map.h`](../../../include/inv/settings_map.h)). That is a **settings-defaults gap** (T03/T12), not a live or
  computed register. To match, ours needs default 100 and the ÷10 byte store.

### Why these ratings

| field | basis |
|---|---|
| HR 63 | **n/a (unused):** the only ARM code touching the byte is the defaults routine, sanitizer, getter and writer, and no byte of DSP blocks 0-15 moves ([sweep](#never-used-on-the-12000xp-or-6000xp)). **Name alone: medium** (a served, validated, persisted setting + Modbus PDF p.18). **Unit alone: low** (Modbus PDF only). **Range alone: conflict** ([Conflicts](#conflicts)). No HMI field or label string. The 12000XP manual is silent (searched: soft, ramp, slope, loading rate, reconnect, gradient; LCD §14, Monitor Center §16 pp.65-72; its only "slope" hits are the fan-speed slopes, p.59/p.71) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 63 64 --writes` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | ‰/min | 1 | 0 | no | high name, medium unit | Modbus 0-60000 (0) |

- **Served from:** u16 `0x20008950`, as written, with no ÷10 rounding.
- **Shown as:** nothing. No VP carries it.
- **Writes:** 0-60000 accepted; anything above is refused. The portal figure of the v2.4.2 manual (p.49) gives 1-100 %/min.
- **Used:** `RAMXREF_FW=reference/FAAB-1Bxx_20240528_App.bin tools/ramxref.py 0x20008950` finds a reader `sub_080232b4` that
  copies it big-endian into bytes `0x19`/`0x1a` of an outbound frame, right after a byte that is HR 65 (`0x20008909`) or a
  constant 100, depending on mode flags. Which link that frame travels on is not traced. So HR 63 is a live control
  setting here, but this doesn't prove its unit.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| HR 63 name | **high:** Monitor Center (18kPV manual v2.4.2 p.50, Installer Settings, `Power Soft Start Slope(%/min)`) + firmware trace + Modbus PDF + Lux LXP-LB-US 12K manual p.45 (Rule 21 enter service, `Ramp rate`: the output-power rise at start-up). No LCD field, and the 18kPV manual is silent (searched: soft, ramp, slope, loading rate, reconnect, gradient) |
| HR 63 unit | **medium:** the Monitor Center says %/min, but the stored scale (‰ or %) isn't traced. Lux gives %Pn/min, default 20, adjustable 6-6000 (its min/max columns are swapped). The firmware's 60000 ceiling equals 6000 %Pn/min at 0.1 %/min, which is the Modbus PDF's ‰/min, not its "percent per minute" wording |
| HR 63 range | The firmware's ceiling agrees with Lux; the Modbus PDF's 1-4000 does not hold. The firmware also accepts 0-5, below Lux's minimum |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | ‰/min | 1 | 0 | no | n/a (unused) | Modbus 0-1000 (100) |

- **Served from:** byte `0x200068b4` × 10 (probe `0x1234` → `0x0208`).
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`).
- **Writes** (`tools/write6k.py`): 0-1000 accepted and rounded down to a multiple of 10, as on the 12000XP.
- **DSP push:** it goes out in block 8 `0x15`, which the DSP drops or never reads.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| HR 63 | **n/a (unused):** the only ARM code touching the byte is the defaults routine, sanitizer, getter, writer and the block-8 staging. DSP `CCAA-xxxx12` has no block-8 case. On `ccaa-xx15xx` + `CCAA-xxxx15` the block is parsed into `0x9b08`, which nothing reads; the [rule](provenance.md#never-used-fields-owner-decision-2026-12) accepts that proof ([sweep](#never-used-on-the-12000xp-or-6000xp)). The Modbus PDF is the only source for the name, its 1-4000 range doesn't match, and the 6000XP manual is silent |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | ‰/min | 1 | 0 | no | medium | Modbus 0-60000 (1000) |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 63 | `0x2000d5d4` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 63 | **medium:** black-box on the ARM and DSP together (`tools/xr60_behave.py active`): the power limit climbs by exactly this many ‰ of rated power per minute, at 50 and 60 Hz. HR 21 bit 6 turns the ramp on |

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 63 | PowerSoftStartSlope | — | — | — | no | n/a (inherited) | Modbus 0-60000 (1000) |

- **Left over from the inverters' settings block.** Leave it out of a config.

### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all | **n/a (inherited):** no code acts on it ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)). A write is stored and read back |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 63 PowerSoftStartSlope | Modbus PDF p.18 | `PowerSoftStartSlope` | loading rate: output-power rise per minute, ‰/min, 1-4000 (its text says percent) |
|  | Lux LXP-LB-US 12K manual p.45 (18kPV) | `Ramp rate` | Rule 21 enter-service table: output-power rise at normal start-up, default 20 %Pn/min, adjustable 6-6000 (min/max columns swapped) |
|  | 18kPV manual v2.4.2 p.50 (Installer Settings, a Monitor Center chapter) | `Power Soft Start Slope(%/min)` | how fast the inverter brings grid input back after an outage |
|  | others | — | silent (no screen on any model; 12000XP, 18kPV v2.7.6 and 6000XP manuals and the Monitor Center Overview don't mention it) |

| field | our description vs the Monitor Center |
|---|---|
| HR 63 PowerSoftStartSlope | adds: the per-model encoding and range. The v2.4.2 "after an outage" reading is not traced, and its %/min unit doesn't settle the ‰ vs % question |

### Trace evidence (12000XP)

- **Modbus end (read):** getter `sub_0801d48c` @`0x0801da96`: `ldrb [0x2000cd64]` then `smulbb ×10` (probe `0x34 → 0x0208`). Boot value 100 (`tools/reg_ram_trace.py hr 63 64`).
- **Modbus end (write):** writer `sub_0801f596` @`0x08020760`: reject `≥0x3e9` (1001) with exception 3, else `sdiv /10` → `strb 0x2000cd64`, then set the change flag.
- **Defaults / sanitizer:** `sub_08012f06` stores byte 10. `sub_08013808` resets a byte ≥101 to 10.
- **HMI end:** `tools/ramxref.py 0x2000cd64 0x2000cd65` finds only those four functions (defaults, sanitizer, getter, writer). No HMI code reads it. A register-indexed or memcpy copy into a DSP block would not show in this search; the [DSP sweep](#never-used-on-the-12000xp-or-6000xp) covers that.
- **Render check:** not applicable (no screen field).

### Never used on the 12000XP or 6000XP

Reader search and DSP sweep behind both `n/a (unused)` ratings ([rule](provenance.md#never-used-fields-owner-decision-2026-12)):

- **12000XP (`ceaa-07xx`).** Readers of `0x2000cd64`: the defaults writer `sub_08012f06`, the sanitizer `sub_08013808` (a byte ≥101 → 10, clamp only), the getter `sub_0801d48c` and the writer `sub_0801f596`. A single-write sweep over DSP blocks 0-15, full frames, with HR 63 = 100 vs 500 and 0 vs 1000, each on a fresh boot: no byte moves. Block 9 `0x17`-`0x1b` is clock residue and is left out. Control: HR 21 bit 1 moves block 0 `0x2c`.
- **6000XP, ARM.** `ccaa-xx12xx`, byte `0x200068b4`: defaults `sub_08014d28`, sanitizer `sub_080157ec` (the same clamp), getter `sub_0803468c`, writer `sub_08036524`, and the block-8 staging routine `0x0801f0da` (only caller: the block-8 filler). `tools/dsppush6k.py` with 100 vs 500 and 0 vs 1000 moves only block 8 `0x15`. `ccaa-xx15xx`, byte `0x20009e00` (settings base `0x20009df8` + 8): the same five roles (`sub_08014e98`, `sub_08015b00`, `sub_08036750`, `sub_08038750`, staging `0x08020ee4`).
- **6000XP, DSP.** `CCAA-xxxx12` drops block 8. `CCAA-xxxx15` parses `0x15`-`0x18` into `0x9b08`, with HR 63 as the top byte, and nothing in that image reads `0x9b08`/`0x9b09` ([trace](HR025_062-grid-protection.md#hr-59-62-never-used-on-either-model)).
- **HMI:** no screen field on either model (12000XP: no HMI reader; 6000XP traced: no).

### Conflicts

- **Unit:** the Modbus PDF gives ‰/min next to a description of "percent power increase per minute", a factor of 10 apart. On
  the 18kPV the 60000 ceiling and Lux's 6000 %Pn/min fit ‰/min, but the Monitor Center label says %/min and the stored
  scale isn't traced. Nothing on the 12000XP decides it.
- **12000XP range:** the factory takes 0-1000 in steps of 10; the Modbus PDF says 1-4000, so the factory rejects values the
  PDF allows. With the unit unsettled this may be a scale difference, not just a range one. Neither the HMI nor the
  12000XP manual can decide it.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Whole-surface parity (T23):** HR 63 is read on both images and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py) — a tracked
  **known-diff: no-default** (ours boots 0). Adding it to the T03 `SETTINGS_MAP`
  persistence vectors (and our persistence map) is the follow-on.

## History

- 2026-12, [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): HR 63 on the 12000XP went from conflict to n/a (unused).
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 63 on the 18kPV went from medium to high name, medium unit.
- 2026-12, [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): HR 63 on the 6000XP went from low to n/a (unused).
- 2026-12: the GridBOSS section was added.
