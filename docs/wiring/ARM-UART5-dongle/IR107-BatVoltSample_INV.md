# IR 107 — BatVoltSample_INV

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | bank offset |
|---|---|---|---|
| IR 107 | BatVoltSample_INV | 0.1 V (bank value ÷ 10; the bank holds 0.01 V) | `BANK+0x0a` |

## Where the data comes from

**The USART2 bank** (`BANK+0x0a`) — the inverter-side battery-voltage sample,
relayed over USART2 ([`docs/33`](../../33-usart2-telemetry-bank.md)). This is the
inverter's *own* measurement of pack voltage, distinct from the BMS-reported pack
voltage and from IR 4 Vbat ([`IR004-Vbat`](IR004-Vbat.md)).

**Correction (trace):** IR 107 is **not** a verbatim copy of the bank word. The
factory getter divides it by 10 (`sub_0801deec` case 107 at `0x0801e964`:
`ldrh [0x2000ce66]; sdiv #10`), so the bank word is in **0.01 V** and the
register in 0.1 V. Checked black-box on the factory image: bank `+0x0a = 530`
was served as **IR 107 = 53** (Vpv1, served verbatim, read back unchanged in the
same run). On lead-acid systems IR 4 Vbat is the same bank ÷ 10 value (see
[`IR004-Vbat`](IR004-Vbat.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (12000XP); FAAB-1Bxx (18kPV, see [18kPV](#18kpv)).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 107 | BatVoltSample_INV | Inverter-sampled battery voltage | V | 0.1 | 1 | yes | very high (HMI `Vbat_Inv` 0.1 V + 12000XP manual p.49 + Modbus PDF p.11) | yes | very high (name: LCD `Vbat_Inv` + 18kPV manual v2.4.2 p.76 Data › Battery figure `Vbat_Inv` + Modbus PDF); very high (unit: LCD 0.1 V + 18kPV LCD Menu Map p.14 glossary `Vbat_Inv` in V + Modbus PDF; was medium) | no | very high (ARM-parity rule A, kind 1: both `0x49` tag parsers store it from tag 1 `+0x15` (BE16) and both getters apply the same transform (`tools/tag49_map.py`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u16 `0x20006a80` ÷ 10; 6000XP manual silent) | HMI trace | no | no | no |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 107 BatVoltSample_INV | Modbus PDF p.11 | `BatVoltSample_INV` | battery voltage as the inverter samples it, 0.1 V |
|  | 12000XP HMI | `Vbat_Inv:` Data › Battery p1 | shown at 0.1 V, 1 dp |
|  | 12000XP manual p.49 (Fig 14.7) | `Vbat_Inv` | the inverter's own battery-voltage sample |
|  | 18kPV LCD | `Vbat_Inv` Data › Battery (p13) | 0.1 V, 1 dp |
|  | 18kPV manual v2.4.2 p.76 (Data › Battery figure); LCD Menu Map p.14 | `Vbat_Inv` | battery voltage in V, from the inverter's sampling (as opposed to the BMS reading) |
|  | Monitor Center Overview p.12 (Data › Chart, Internal Sample 1) | `Vbat_Inv(V)` | a battery voltage sample taken after the boost stage |

| field | description | vs Monitor Center |
|---|---|---|
| IR 107 BatVoltSample_INV | Pack voltage as measured by the inverter itself (not the BMS figure), in 0.1 V. The register is the USART2 bank word (0.01 V) divided by 10; on lead-acid systems IR 4 Vbat serves the same value. | corrects: its "after boost" doesn't fit — the same sample doubles as IR 4 Vbat on lead-acid, i.e. a pack-side voltage; adds: scale and source |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| BatVoltSample_INV (IR 107) | name | `BatVoltSample_INV`, inverter battery-voltage sampling (Modbus PDF p.11) | `Vbat_Inv:` Data › Battery p1 row 3 left (not on the overview) | `Vbat_Inv` inverter sampling battery voltage (12000XP manual p.49, Fig 14.7) | very high (HMI + 12000XP manual + Modbus PDF) |
|  | unit / scale | 0.1 V (no range printed) | bank ÷ 10 shown at 0.1 V, 1 dp (`53.2V`), the same transform as the getter | V (12000XP manual Fig 14.7 `0.0V`) | very high |

### Trace evidence

- **Modbus end:** `sub_0801deec` case 107 (`0x0801e964`) = `ldrh [0x2000ce66]` (USART2 bank `0x2000ce5c + 0x0a`), `sdiv #10` (probe `0x1234 → 0x01d2`). The bank word is written by the tag-1 parser `sub_08025ab8` (`0x08025bae`, a BE16 read of the frame).
- **HMI end:** Battery-tab filler `sub_0800ded2` (`0x0800df02`-`0x0800df0c`) loads the same halfword and multiplies by `0xcccd >> 19` (= ÷ 10) into row `Vbat_Inv:` (fmt 0 = 0.1 V).
- **Render check** (seeded at draw entry): `0x2000ce66 = 5321` → `Vbat_Inv: 53.2V`. **Black-box serve:** factory image, USART2 fake bank `+0x0a = 530` → IR 107 = 53.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 107 108`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 107 | u16 `0x200099de` | `5011` (= reg, same-RAM proven) | Data › Battery (p13) `Vbat_Inv`, u16 3.1 digits `V` |

- **Rating:** the LCD trace is complete (register and VP carry the same value; the LCD
  field is 0.1 V, 1 dp next to the `Vbat_Inv` label), and the Modbus PDF agrees (0.1 V).
  But the **18kPV manual is silent**: it has no Data pages at all (its §9.2 LCD chapter,
  18kPV manual pp.46-52, shows only the home screen and the settings pages; searched
  also for "sampl", "battery voltage", "Vbat"). One rating signal → **medium**,
  untraced in the provenance.md sense.

**Older 18kPV manual revisions** ([provenance.md](provenance.md#older-18kpv-manual-revisions)): their Data › Battery figure (18kPV manual v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57) labels `Vbat_Inv` in the same place as LCD p13. With the Modbus PDF, the **name is very high** (was medium). The figure shows no value and no revision's text describes the inverter-side battery-voltage sample, so the **unit stays medium** (LCD 0.1 V only). Not 18kPV-traced.

- **18kPV LCD Menu Map (2026-12):** the 18kPV manual links this map from its p.52 QR code, and it counts as part of the manual ([provenance.md](provenance.md#the-18kpv-lcd-menu-map)). Its glossary covers IR 107 `Vbat_Inv`, the battery voltage the inverter samples, in V, p.14. With the LCD and the Modbus PDF, those units are now **very high** (were medium: no manual figure showed a value).

### Terminology / discrepancies

- Modbus PDF `BatVoltSample_INV` vs HMI/LCD and 12000XP manual `Vbat_Inv` — same quantity.
- **Repo claims corrected (2026-12):** [`docs/33`](../../33-usart2-telemetry-bank.md) listed bank `+0x0a` as 0.1 V; the contract [`tests/arm_sim_contract.py`](../../../tests/arm_sim_contract.py) expected it served verbatim; our firmware (`src/safety/safety_cpu.c`) served it verbatim, 10× the factory value. The factory run of `test_safety_cpu_telemetry_reaches_modbus` failed on it (raw 530 → IR 107 = 53). All three now use bank 0.01 V served ÷10, and the test passes on both images.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Bank → IR serve (T07b):** [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY["batv_inv"]` = bank `+0x0a` → IR 107, **asserted at scale 0.1 (bank 0.01 V served ÷10, the factory's transform; corrected 2026-12)**. Our firmware's serve (`src/safety/safety_cpu.c`) is checked by [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_safety_cpu_telemetry_reaches_modbus`; the factory getter validates the same offset in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) when run on a ceaa-07xx image. The tag-1 wire path (frame `+0x15` → bank `+0x0a`) is documented in [`docs/33`](../../33-usart2-telemetry-bank.md).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 107 | BatVoltSample_INV | u16 `0x20006a80` ÷ 10 | — | silent |
