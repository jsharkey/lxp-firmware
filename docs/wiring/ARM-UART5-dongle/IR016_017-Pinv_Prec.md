# IR 16-17 — Pinv / Prec

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | note |
|---|---|---|---|---|
| IR 16 | Pinv | 1 W | 0-65535 | inverter output power (grid port) |
| IR 17 | Prec | 1 W | 0-65535 | AC-charging rectified power |

## Where the data comes from

**ARM-computed** power values (part of the derived `P*` telemetry,
[`docs/22`](../../22-arm-dsp-core-split.md)), not verbatim bank fields.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 16 | Pinv | Inverter output power (inverted power) | W | 1 | 0 | yes | very high (HMI `Pinv` 1 W + 12000XP manual p.50 + Modbus PDF p.8) | yes | very high (name: LCD `Pinv` + 18kPV manual v2.4.2 p.76 Data › Grid figure `Pinv` + Modbus PDF); very high (unit: LCD `W` + 18kPV LCD Menu Map p.14 glossary `Pinv` in W + Modbus PDF; was medium) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 12 (`tools/parity6k.py power`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u32 `0x20006b64` ÷ 10; 6000XP manual silent) | HMI trace | no (user override: never on home; evidence alone: yes, area 6 flow-arrow choice) | no (user override: never on home; evidence alone: yes, inverter flow arrow VP `5045`) | no |
| IR 17 | Prec | AC-charging rectified power | W | 1 | 0 | yes | very high (HMI `Prec` 1 W + 12000XP manual p.50 + Modbus PDF p.8) | yes | very high (name: LCD `Prec` + 18kPV manual v2.4.2 p.76 Data › Grid figure `Prec` + Modbus PDF); very high (unit: LCD `W` + 18kPV LCD Menu Map p.14 glossary `Prec` in W + Modbus PDF; was medium) | no | very high (ARM-parity rule A, kind 3: the same DSP frames through both images' classifier and power calculation give the same served value in 70/70 runs, non-zero in 8 (`tools/parity6k.py power`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: low (Modbus PDF only: served from u32 `0x20006b70` ÷ 10; 6000XP manual silent) | HMI trace | no (user override: never on home; evidence alone: yes, area 6 flow-arrow choice) | no (user override: never on home; evidence alone: yes, inverter flow arrow VP `5045`) | no |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 16 Pinv | Modbus PDF p.8 | `Pinv` | inverter output power (grid port), 1 W |
|  | 12000XP HMI | `Pinv:` Data › Grid p1 | 0.1 W, 1 dp (the internal value) |
|  | 12000XP manual p.50 | `Pinv` (Grid tab) | inverted power |
|  | Lux SNA-US 12K manual p.29 | `Grid (1)` (Data page) | the page carries the inverter power |
|  | 18kPV LCD | `Pinv` Data › Grid (p14) | whole W |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Pinv` (Data › Grid figure); `Pinv` (glossary) | the power the inverter turns from DC into AC, in W |
|  | others | — | silent (6000XP screen and manuals; no Monitor Center chart item: its `E_inv` p.13 is the energy counter, IR 31 and IR 46-47) |
| IR 17 Prec | Modbus PDF p.8 | `Prec` | AC-charging rectified power, 1 W |
|  | 12000XP HMI | `Prec:` Data › Grid p1 | 0.1 W, 1 dp |
|  | 12000XP manual p.50 | `Prec` (Grid tab) | rectified power |
|  | Lux SNA-US 12K manual p.29 | `Grid (1)` (Data page) | the page carries the rectified power |
|  | 18kPV LCD | `Prec` Data › Grid (p14) | whole W |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Prec` (Data › Grid figure); `Prec` (glossary) | rectifier power in W (the map's "DC to AC" wording is backwards for a rectifier) |
|  | others | — | silent (6000XP; no Monitor Center chart item: its `E_rec` p.13 is the energy counter, IR 32 and IR 48-49) |

| field | description | vs Monitor Center |
|---|---|---|
| IR 16 Pinv | Power the inverter delivers on its AC side (DC → AC), 1 W per count, 0 dp. Held internally at 0.1 W, register = ÷ 10 truncated. On the 12000XP it is the positive half of one signed safety-CPU power word, so it is 0 whenever IR 17 is non-zero; the 18kPV publishes it only in modes that invert (see IR 0). | — (silent) |
| IR 17 Prec | Power the inverter draws from the AC side to charge the battery (AC → DC, rectifying), 1 W per count, 0 dp. On the 12000XP it is the negative half of the same signed word as IR 16, so never non-zero together with IR 16; the 18kPV publishes it in AC-charge modes. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Pinv (IR 16) | name | `Pinv`, inverter output power (grid port) (Modbus PDF p.8) | `Pinv:` Data › Grid p1 row 5 (left) | `Pinv` inverted power (12000XP manual p.50, Fig 14.9) | very high |
|  | unit / scale | W, 0-65535 | RAM is 0.1 W (u32); Data tab shows it raw at 0.1 W, 1 dp (`2345.6W`); register = RAM ÷10 = **1 W** (`2345`) | W (12000XP manual Fig 14.9 `0.0W`) | very high |
| Prec (IR 17) | name | `Prec`, AC charging rectified power (Modbus PDF p.8) | `Prec:` Data › Grid p1 row 5 (right) | `Prec` rectified power (12000XP manual p.50, Fig 14.9) | very high |
|  | unit / scale | W | RAM 0.1 W; Data tab 1 dp (`3456.7W`); register ÷10 → 1 W | W (12000XP manual Fig 14.9 `0.0W`) | very high |

Neither value is shown on the overview screen (area 6 shows Pimport/Pexport, see IR 26-27).

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 16 (`0x0801e5a2`) = `u32 [0x2000d0e4+0x30]` (`0x2000d114`) `udiv 10`; case 17 = `[0x2000d0e4+0x3c]` (`0x2000d120`) `udiv 10` (probe `0x1234 → 0x1d2`).
- **HMI end:** Grid-tab rows `Pinv:` ← `0x2000d114`, `Prec:` ← `0x2000d120`, raw, fmt 3 (0.1 W).
- **Composed:** IR = floor(RAM/10) W; HMI = RAM/10 W with one decimal — the register drops the tenth.
- **Render check:** the ARM recomputes these words every tick, so seeds were re-applied at entry of the Grid filler `sub_0800e1e0`: `d114=23456`, `d120=34567` → `Pinv: 2345.6W`, `Prec: 3456.7W`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 16 18`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 16 | u32 `0x200098b0` (÷10) | `5043` | Data › Grid (p14) `Pinv`, u16 5.0 digits `W`; home (p8): a term of the house figure VP `504D` (which is IR 114, see [IR 68-139](IR068_139-reserved-gaps.md)), and with IR 17 it picks the inverter flow arrow VP `5045` (1 = Pinv, 2 = Prec, 0 = neither; emulated 2026-12) |
| IR 17 | u32 `0x2000989c` (÷10) | `5044` | p14 `Prec`, 5.0 `W` |

**18kPV rating: name very high, unit medium.** v2.7.6 does not describe the Data pages; its home-screen text (18kPV manual p.47) lists grid import/export power but not inverter or rectifier power (searched: inverted, rectified, inverter power, `Pinv`, `Prec`). The older revisions' Data › Grid figure (18kPV manual v2.4.2 p.76; v2.1 p.81, v1.3.0 p.57) labels `Pinv`/`Prec` in row 5, as on LCD p14: with the Modbus PDF, the **name is very high**. The figure shows no value and no revision's text gives a unit (the Monitor Center glossaries don't list inverter or rectifier power), so the **unit stays medium** (LCD only) and neither is 18kPV-traced. The home page's VP `504D` (unlabelled `kW` 4.1, fed from IR 16 and IR 27) carries the open Q16 scale question and is not evidence.

- **18kPV LCD Menu Map (2026-12):** the 18kPV manual links this map from its p.52 QR code, and it counts as part of the manual ([provenance.md](provenance.md#the-18kpv-lcd-menu-map)). Its glossary covers IR 16 `Pinv` and IR 17 `Prec`, both in W, p.14. With the LCD and the Modbus PDF, those units are now **very high** (were medium: no manual figure showed a value).

### Terminology / discrepancies

- Modbus PDF "inverter output power (grid port)" / "AC charging rectified power" vs 12000XP manual "inverted / rectified power" vs HMI `Pinv`/`Prec` — same quantities; the HMI uses the Modbus PDF short names.
- The HMI shows 0.1 W resolution that the register does not carry.
- **Source word (traced, factory emulator):** both come from one **signed** safety-CPU bank word (`0x2000ce5c+0x70`, 0.1 W, filtered): positive → Pinv, negative → Prec. They are never both non-zero. The same word feeds the load figures; see [Load powers](IR153_235-beyond-spec.md#load-powers-how-ir-170--211--212-and-the-grid-tab-pload-are-derived).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Load-power derivation (factory oracle):** `test_load_power_derivation` in [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) seeds the signed safety-CPU bank words and checks IR 16 / 17 (Pinv for a positive word, Prec for a negative one) on-grid and off-grid.
- **IR 16 / IR 17 (Pinv/Prec):** ARM-computed, scaled on serve (T07) — [`test_telemetry.py`](../../../tests/test_telemetry.py) / [`telemetry_contract.py`](../../../tests/telemetry_contract.py) confirm `IR = (uint16_t)(internal_0.1W / 10)`. Host [`test_telemetry.c`](../../../tests/test_telemetry.c).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 16 | Pinv | u32 `0x20006b64` ÷ 10 | — | silent |
| IR 17 | Prec | u32 `0x20006b70` ÷ 10 | — | silent |
