# IR 64-67 — temperatures

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | source |
|---|---|---|---|---|
| IR 64 | Tinner | 1 °C (s16) | — | **not served on ceaa-07xx — constant 0** |
| IR 65 | Tradiator1 | 1 °C (s16) | — | USART2 bank `BANK+0x1e`, ÷10 — HMI/manual **`T1`** (I/O board) |
| IR 66 | Tradiator2 | 1 °C (s16) | — | USART2 bank `BANK+0x1c`, ÷10 — HMI/manual **`T2`** (motherboard) |
| IR 67 | Tbat | 1 °C (s16) | — | **not served on ceaa-07xx — constant 0** |

## Where the data comes from

**Radiator temps (IR 65/66): the USART2 bank** at `BANK+0x1e`/`+0x1c`
([`docs/33`](../../33-usart2-telemetry-bank.md)). The bank holds them in **0.1 °C,
signed**; the IR getter divides by 10 (signed, truncating toward zero), so the register
is whole °C while the HMI shows the same value to 0.1 °C.

**Tinner (IR 64) and Tbat (IR 67) are constants on this image:** their getter cases
read no RAM (`reads=[]`). This corrects the earlier notes ("not yet traced" /
"likely BMS over CAN1"): there is no source to trace. Battery temperatures that *are*
served come from the BMS as max/min cell temperature on IR 103/104
([`IR081_106-BMS`](IR081_106-BMS.md)).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source | 12000XP home | 18kPV home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 64 | Tinner | Internal ring temperature | °C | 1 (signed) | 0 | no | low (reads constant 0 on ceaa-07xx) | no | medium (name: LCD `T0` + 18kPV manual v2.4.2 p.76 Data › Other figure `T0/T1(°C)` agree on the label only, which doesn't confirm the Modbus PDF's name); very high (unit: LCD 0.1 °C, served = that RAM ÷ 10, + the figure's `(°C)` + Modbus PDF 1 °C) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no |
| IR 65 | Tradiator1 | Radiator temperature 1 (HMI `T1`, I/O board) | °C | 1 (signed) | 0 | yes | very high (HMI `T1:` 0.1 °C + 12000XP manual p.51 + Modbus PDF; name: high — wording differs) | no | medium (name: as IR 64, label `T1` only); very high (unit: as IR 64) | HMI trace | no | no |
| IR 66 | Tradiator2 | Radiator temperature 2 (HMI `T2`, motherboard) | °C | 1 (signed) | 0 | yes | very high (HMI `T2:` 0.1 °C + 12000XP manual p.51 + Modbus PDF; name: high — wording differs) | no | medium (name: as IR 64, label `T2` only, figure `T2/T3(°C)`); very high (unit: as IR 64) | HMI trace | no | no |
| IR 67 | Tbat | Battery temperature | °C | 1 (signed) | 0 | no | low (reads constant 0 on ceaa-07xx) | yes | high (name: LCD `OCP` count, from `0x20009a32` + 18kPV manual v2.4.2 p.76 Data › Other figure, same label and place (also v2.1 p.81, v1.3.0 p.57) (`OCP/Grid OnOff Cnt`); the Modbus PDF's battery-temperature meaning doesn't apply on this image; raw count, no unit) | HMI trace | no | no |

`decimals = 0` because the register itself carries whole degrees; the HMI's 1 dp
comes from the unscaled RAM, which is not reachable over Modbus.

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Tinner (IR 64) | name | `Tinner`, internal ring temperature (Modbus PDF p.9) | no row; the Other tab's hidden `T0:` row has no source either | not mentioned | low |
|  | unit / scale | °C, signed (green row, Modbus PDF p.9) | — (`reads=[]`) | — | low |
| Tradiator1 (IR 65) | name | `Tradiator1`, radiator temperature 1 (Modbus PDF p.9) | `T1:` Data › Other, row 7 left | `T1` = I/O-board temperature, highest value (12000XP manual p.51, Fig 14.13) | high (three names for one RAM word) |
|  | unit / scale | °C (1 °C), signed (green row) | 0.1 °C, 1 dp, signed (`45.6°C`, `-12.3°C`); the register is that value ÷10 | °C | very high |
|  | range / thresholds | 0-65535 (as printed) | — | Normal < 87 °C, Warning > 87 °C, Fault ≥ 95 °C (12000XP manual p.51) | medium (12000XP manual only; no HMI/firmware threshold found) |
| Tradiator2 (IR 66) | name | `Tradiator2`, radiator temperature 2 (Modbus PDF p.9) | `T2:` Data › Other, row 7 right | `T2` = motherboard temperature, highest value (12000XP manual p.51, Fig 14.13) | high |
|  | unit / scale | °C, signed | 0.1 °C, 1 dp, signed; register = ÷10 | °C | very high |
|  | range / thresholds | 0-65535 | — | Normal < 90 °C, Warning > 90 °C, Fault ≥ 105 °C (12000XP manual p.51) | medium (12000XP manual only) |
| Tbat (IR 67) | name | `Tbat`, battery temperature (Modbus PDF p.9) | no row reads a source for it | not mentioned | low |
|  | unit / scale | °C, signed | — (`reads=[]`) | — | low |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 65: `ldrsh [0x2000ce5c+0x1e]` (`0x2000ce7a`), `sdiv` by 10; case 66: `ldrsh [+0x1c]` (`0x2000ce78`), `sdiv` by 10 (probe `0x1234 → 0x01d2`). Cases 64 and 67 read no RAM (probe `0x0000`).
- **HMI end:** Other-tab filler `sub_0800e60a` loads `BANK+0x1e` signed into row `T1:` and `BANK+0x1c` into `T2:`; a negative value is negated and the row switched from fmt 7 to fmt 8 (the minus-sign variant of 0.1 °C).
- **Render check:** seeded `0x2000ce7a = 456`, `0x2000ce78 = -123` (`--reseed`) → `T1: 45.6°C`, `T2: -12.3°C`. Expected IR 65 = 45, IR 66 = -12 (0xFFF4) by the getter's `sdiv` — derived, not read over Modbus in this pass.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 64 68`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 64 | s16 `0x20009a18` ÷ 10 (flag byte `0x20009b2c` read too) | `507C` = RAM (reg × 10) | Data › Other (p16) `T0/T1(°C)`, first value, s16 3.1 digits |
| IR 65 | `0x20009a14` ÷ 10 | `507D` | p16 `T0/T1(°C)`, second value |
| IR 66 | `0x20009a16` ÷ 10 | `507E` | p16 `T2/T3(°C)`, first value |
| IR 67 | u16 `0x20009a32` | `5080` | p16 `OCP/Grid OnOff Cnt`, first value, u16 5.0 |

- **Scale:** the LCD keeps 0.1 °C, while the register serves whole °C. All four IR 64-66 temperatures are live on the 18kPV (IR 64 reads 0 on the 12000XP).
- **IR 67:** it also reads the battery-temperature candidates `0x200099d6` / `0x200098fe` (chosen by bit 1 of `0x200088ed`), but seeding them leaves IR 67 unchanged. Only `0x20009a32` reaches it, and that's the LCD's OCP event counter. On this image IR 67 is not the battery temperature the Modbus PDF documents. It is rated **high** and 18kPV-traced: v2.7.6 never mentions an OCP counter, but the older revisions' Data › Other figure (18kPV manual v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57) labels `OCP/Grid OnOff Cnt` in the same place as LCD p16. LCD + manual agree, so the Modbus PDF's battery-temperature meaning is set aside on this image ([provenance.md](provenance.md#confidence-scale)).
- **Why IR 64-66 stay medium on the 18kPV:** the LCD trace is solid (same RAM, `T0/T1/T2` at 0.1 °C), but the 18kPV manual has no Data › Other description. Searched its text for "temperature", `T1`, "radiator", "heat sink": the only hit is the *Temperature fault* (heat-sink temperature too high) in §12.4 (18kPV manual p.70), which doesn't say which sensor or give a reading. Its figures (home p.30/p.47, settings pp.47-52) don't show Data › Other.

- **Older 18kPV manual revisions** ([provenance.md](provenance.md#older-18kpv-manual-revisions)): their Data › Other figure (18kPV manual v2.4.2 p.76; also v2.1 p.81 and v1.3.0 p.57, where the degree sign didn't render) labels `T0/T1(°C)` and `T2/T3(°C)` in the same place as LCD p16. That's manual agreement on the **unit**: with the LCD's 0.1 °C (the register is that ÷ 10) and the Modbus PDF's 1 °C, IR 64-66 unit is **very high** (was medium). The **name stays medium**: the manual repeats the LCD's generic `T0`/`T1`/`T2` and no revision says which sensor each one is, so the Modbus PDF's names (internal ring, radiator 1/2) still rest on the Modbus PDF alone. Untraced.

### Terminology / discrepancies

- **Three names per sensor:** Modbus PDF `Tradiator1` = HMI `T1` = manual "I/O board temperature"; Modbus PDF `Tradiator2` = HMI `T2` = manual "motherboard temperature". The link is the shared RAM word, not the wording — the manual never says "radiator".
- **Not IR 108:** the Modbus PDF's IR 108 is *also* named `T1` ("12K BT temperature") but is a dormant constant on this image ([`IR108_112`](IR108_112-aux-temps-dormant.md)). Key HMI `T1`/`T2` to IR 65/66.
- **Resolution loss:** the inverter has the temperature at 0.1 °C; Modbus truncates to whole °C (toward zero, so −0.9 °C reads 0).
- The Modbus PDF's range column (0-65535) contradicts its own "signed" marking; treat as s16.
- **Thresholds (12000XP):** the ARM doesn't check the 12000XP manual's T1/T2 warning/fault limits (p.51). `tools/ramxref.py` on `0x2000ce7a`/`0x2000ce78` finds four users: the IR getter, the Other-tab filler, the bank writer `sub_08025ab8`, and `sub_080172d0`. That last one is a fan-speed hysteresis (static read, `0x0801794a…0x080179a2`): it writes 100 to two fan-demand bytes when T2 ≥ 80.0 °C or T1 ≥ 73.0 °C (or bank `+0xd4` bit 13 is set), and 0 once T2 < 70.0 °C and T1 < 63.0 °C. Those are not the manual's 87/90/95/105 °C, so the warning/fault limits live elsewhere (DSP/safety side) and stay medium (manual only).
- Earlier "range 0-65535" in this file's top table dropped; earlier "Tbat likely BMS/CAN1" and "Tinner not yet traced" corrected to *constant 0*.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 65 / 66 (Tradiator1/2):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`t_rad1`/`t_rad2`, **served /10**), asserted by `test_safety_cpu_telemetry_reaches_modbus`.
- **IR 64 (Tinner) / IR 67 (Tbat):** _No automated test exercises these registers yet_ — they read constant 0 on ceaa-07xx (getter `reads=[]`); a dormant-parity test like IR 108-112's would pin that.
