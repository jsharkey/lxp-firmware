# HR 176-180 — grid/generator power caps, fan 1/2 config, FunctionEn2, AFCI threshold

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | 07 boot | HMI field |
|---|---|---|---|---|
| HR 176 | MaxGridInputPower | **0.1 kW** (PDF says W) | 240 (24.0 kW) | Settings › Common p2 `Max Grid In Power` |
| HR 177 | GenRatePower | 1 W | 15000 | Settings › Charge p3 `Max. Gen Input Power` |
| HR 178 | *(blank in the PDF)* — fan 1 / fan 2 config | packed bytes | 0x8D8D | Settings › Other `Fan1/Fan2 Slope` + `Max Speed` |
| HR 179 | uFunctionEn2 | bitfield | 0 | several checkboxes (table below) |
| HR 180 | AFCIArcThreshold | — (raw) | 150 | none |

## Field layout

**HR 178** — low byte = **fan 1** (`0x2000c883`), high byte = **fan 2** (`0x2000c884`). In
each byte **bit 0 = `Slope` enable** (checkbox), **bits 1-7 = `Max Speed` in %**
(the HMI shows `byte >> 1`; its editor stores `(speed << 1) | slope`). Fans 3-5
use the same byte format in **HR 246/247** ([HR199_255](HR199_255-beyond-spec.md)).

**HR 179 uFunctionEn2** — the low 16 bits of the 32-bit word at `0x2000c87f` (its
high 16 bits are served as HR 226, see [HR199_255](HR199_255-beyond-spec.md)):

| bit | PDF name (p.25) | 12000XP HMI field | evidence |
|---|---|---|---|
| 0 | ACCTDirection (0 normal / 1 reversed) | `CT Direction Reversed:` (field-table entry 34; not on any page the 07 Hybrid Setting screen shows) | drawer `sub_08008148` (byte `& 1`) |
| 1 | PVCTDirection | — | PDF only |
| 2 | AFCIAlarmClr (0 null / 1 clear) | `PV Arc Fault Clear:` (Application p1) | drawer `sub_080089bc` (`ubfx #2,#1`) |
| 3 | BatWakeupEn | — (the HMI `Battery Wake up` row reads HR 0 RAM `0x2000c867`, not this bit) | PDF only |
| 4 | VoltWattEn | — | PDF only |
| 5 | TriptimeUnit | — | PDF only |
| 6 | ActPowerCMDEn | — | PDF only |
| 8 | — (beyond PDF) | `Generator Boost Enable:` (Charge p3) | drawer `sub_08008faa`; **rendered** |
| 11 | — | `AC Couple Enable:` (DisCharge p3) | drawer `sub_0800a1c0`; rendered clear when the bit is clear. Runtime: gates IR 77 bit 2 and IR 153 AC-couple power ([IR153_235](IR153_235-beyond-spec.md#ir-153--ac-couple-power)) |
| 12 | — | `PV Arc:` (Application p1) — AFCI enable | drawer `sub_08008976`; **rendered** |
| 13 | — | `Smart Load Enable:` (DisCharge p2) | drawer `sub_08009f82`; **rendered** |
| 14 | — | `RSD Enable:` (Application p1) — **inverted: bit set = RSD disabled** | drawer `sub_08008930` (`>>14 & 1 ^ 1`); editor `sub_08008900` sets the bit when the box is cleared; **rendered both ways** |
| 15 | — | `Grid Always On:` (DisCharge p2) | drawer `sub_0800a014`; **rendered** |

Bits 7, 9, 10: no HMI drawer reads them.

## Where it lives

| reg | RAM | served as |
|---|---|---|
| HR 176 | `0x2000cdd8` u32, **bits 16-31** | `>> 16` (bit-walk: RAM bit 16 → reg bit 0) |
| HR 177 | `0x2000c905` u16 (settings `+0xa9`) | raw |
| HR 178 | `0x2000c883` (low), `0x2000c884` (high) | bytes packed |
| HR 179 | `0x2000c87f` u32, bits 0-15 (settings `+0x23`) | low half |
| HR 180 | `0x2000c8dc` u16 (settings `+0x80`) | raw |

HMI editor bounds: Max Grid In Power step 1 (0.1 kW), min 0, max = runtime limit
`0x2000d0f0`; Max. Gen Input Power **step 500 W**, min 0, max = runtime limit
`0x2000d0f2`; Fan Max Speed 0-100 %.

## Side-effects of writing

Not characterised — no boundary vectors in `wrsem_expected.py`, no `SETTINGS_MAP`
slot. Note HR 179 shares its RAM word with HR 226: a write to one may not disturb
the other half (untested).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 176 | MaxGridInputPower | Max grid input power | kW | 0.1 | 1 | no | medium (HMI render + PDF name; unit conflicts with PDF; manual silent) | no | medium (firmware: u16 `0x20008a12`, default 65535, any word; no LCD field) | HMI trace |
| HR 177 | GenRatePower | Max generator input power | W | 1 | 0 | yes | very high | no | conflict (unit: the LCD's `Gen rated power(kW)` shows 0.1 kW, default 120 = 12.0 kW, and the 18kPV manual p.49 also says kW; PDF and the 12000XP: W) | HMI trace |
| HR 178 lo bit 0 | Fan1Slope | Fan 1 slope enable | — | 1 | 0 | yes | high | no | low (not served: reads constant 0, writes refused) | HMI trace |
| HR 178 lo bits 1-7 | Fan1MaxSpeed | Fan 1 max speed | % | 1 | 0 | yes | high | no | low (not served: reads constant 0, writes refused) | HMI trace |
| HR 178 hi bit 0 | Fan2Slope | Fan 2 slope enable | — | 1 | 0 | yes | high | no | low (not served: reads constant 0, writes refused) | HMI trace |
| HR 178 hi bits 1-7 | Fan2MaxSpeed | Fan 2 max speed | % | 1 | 0 | yes | high | no | low (not served: reads constant 0, writes refused) | HMI trace |
| HR 179 b0 | ACCTDirection | AC CT direction reversed | enum | — | — | no | medium (PDF + drawer trace; field not on a 12000XP page) | yes | high (PDF + LCD Basic › `CT direction reversed` checkbox) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b1 | PVCTDirection | PV CT direction | enum | — | — | no | low | no | low (stored in `0x200089b6`; reaches only the raw VP `5154`, which no LCD field shows) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b2 | AFCIAlarmClr | PV arc fault clear (write 1 to clear) | enum | — | — | no | medium (PDF + drawer trace; HMI shows the action text `Clear`, value not rendered) | yes | high (PDF + LCD Basic › `PV Arc fault clear` checkbox) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b3 | BatWakeupEn | battery wake-up enable | enum | — | — | no | low | no | low (stored in `0x200089b6`; reaches only the raw VP `5154`, which no LCD field shows) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b4 | VoltWattEn | volt-watt enable | enum | — | — | no | low | no | low (stored in `0x200089b6`; reaches only the raw VP `5154`, which no LCD field shows) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b5 | TriptimeUnit | trip-time unit | enum | — | — | no | low | no | low (stored in `0x200089b6`; reaches only the raw VP `5154`, which no LCD field shows) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b6 | ActPowerCMDEn | active-power command enable | enum | — | — | no | low | no | low (stored in `0x200089b6`; reaches only the raw VP `5154`, which no LCD field shows) | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| HR 179 b7 | GridPeakShavingEn | Grid peak-shaving enable (18kPV) | bool | — | — | no | low (not in the 12000XP trace) | yes | high (LCD `Grid peak-shaving` checkbox + 18kPV manual p.49, p.55; also gates writes to HR 206/232) | 18kPV HMI trace + manual |
| HR 179 b8 | GenBoostEn | Generator boost enable | bool | — | — | yes | high | no | low (stored in `0x200089b6`; reaches only the raw VP `5154`, which no LCD field shows) | HMI trace |
| HR 179 b9 | ACChgOperatingMode | AC-charge control by (0 SOC, 1 battery voltage) (18kPV) | enum | — | — | no | low (not in the 12000XP trace) | yes | high (LCD AC-charge page `Operating Mode`: `Use SOC %` when 0, `Use Bat V` when 1; 18kPV manual p.47) | 18kPV HMI trace + manual |
| HR 179 b10 | DischgOperatingMode | Discharge control by (0 SOC, 1 battery voltage) (18kPV) | enum | — | — | no | low (not in the 12000XP trace) | yes | high (LCD discharge page `Operating Mode`: `Use SOC %` / `Use Bat V`; 18kPV manual p.48) | 18kPV HMI trace + manual |
| HR 179 b11 | ACCoupleEn | AC couple enable | bool | — | — | no | medium (drawer trace; only the clear state rendered) | yes | high (PDF + LCD Basic › `AC couple` checkbox; also the home-page AC-couple icon) | HMI trace |
| HR 179 b12 | PVArcEn | PV arc (AFCI) enable | bool | — | — | yes | high | yes | high (PDF + LCD Basic › `PV Arc` checkbox) | HMI trace |
| HR 179 b13 | SmartLoadEn | Smart load enable | bool | — | — | yes | high | yes | high (PDF + LCD Basic › `Smart load` checkbox) | HMI trace |
| HR 179 b14 | RSDDisable | Rapid shutdown **disable** (0 = RSD enabled) | bool | — | — | yes | high | yes | high (PDF + LCD Basic › `RSD disable` checkbox) | HMI trace |
| HR 179 b15 | GridAlwaysOn | Smart-load port grid always on | bool | — | — | yes | high | yes | high (PDF + LCD smart-load page `On Grid always on` checkbox) | HMI trace |
| HR 180 | AFCIArcThreshold | AFCI arc threshold | — | 1 | 0 | no | low (PDF name only; served raw, no HMI/manual) | no | medium (firmware: u16 `0x20008a1a`, default 100, any word; no LCD field) | EG4-18KPV-12LV-Modbus-Protocol.pdf |

Bits 8-15 have no name in the PDF — the names above are ours, from the HMI labels.

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| MaxGridInputPower (HR 176) | name | `MaxGridInputPower` (protocol p.25) | `Max Grid In Power:` Settings › Common p2/2, row 4 | not described | medium |
|  | unit / scale | **W** (no range) | **0.1 kW**, 1 dp (`12.3kW` from raw 123; boot 240 → `24.0kW`) | — | conflict (PDF W vs HMI 0.1 kW; HMI is the firmware truth for 07) |
| GenRatePower (HR 177) | name | `GenRatePower` (protocol p.25) | `Max. Gen Input Power:` Settings › Charge p3/4 | "Max. Gen Input Power" (p.57, Fig 14.24); "Max. Generator Input Power(W)" (p.69, §16.3) | very high |
|  | unit / scale | W | 1 W, integer (`2500W` from raw 2500) | W | very high |
|  | range / default | — | step 500 W, 0 … runtime max (`0x2000d0f2`) | 0-15,000 W single, 0-65,534 W parallel; default 15000 W | very high (boot 15000 = manual default) |
| HR 178 (fan 1/2) | name | row present, blank (protocol p.25) | `Fan1 Slope:` / `Fan1 Max Speed:` / `Fan2 …` Settings › Other p1 | "Fan1 – Fan5 Slope" / "Max Speed" (p.59, Other Tab); §16.5 (p.71) | high (HMI+manual; PDF silent) |
|  | encoding / unit | — | byte: bit 0 slope checkbox, bits 1-7 speed % (seeded `(55<<1)|1` → `Fan1 Slope ✓`, `Fan1 Max Speed 55%`; `(44<<1)` → `Fan2 Slope ☐`, `44%`) | Max Speed %, range 0-100 (p.59) / 10-100 (p.71); slope "enable or disable" | high |
| uFunctionEn2 (HR 179) | bits 0-6 | names + 0/1 meanings (protocol p.25) | b0, b2 drawers exist (labels above); b1, b3-b6 no field | AFCI clear: "PV Arc Fault Clear" not described in detail | low-medium per bit (summary) |
|  | bit 8 | — | `Generator Boost Enable:` seeded set → ✓ (Charge p3) | "Generator Boost" enable (p.69) | high |
|  | bits 11-15 | — | AC Couple / PV Arc / Smart Load / RSD / Grid Always On drawers | AC Couple Enable (p.59), Smart Load Enable, Grid Always On (p.58), PV Arc / RSD on Application tab (p.54) | high where rendered, else medium |
| AFCIArcThreshold (HR 180) | name / unit | `AFCIArcThreshold`, no unit (protocol p.25) | none | not described | low |

### Trace evidence

- **Modbus end (bit-walks, `sub_0801d48c`):** HR 176 ← `0x2000cdd8` bits 16-31; HR 177 ← `0x2000c905` 1:1; HR 178 ← `0x2000c883` (bits 0-7) | `0x2000c884` (bits 8-15); HR 179 ← `0x2000c87f` bits 0-15; HR 180 ← `0x2000c8dc` 1:1.
- **HMI end (Settings field table `0x200008d0`, drawer at entry `+0xc`):** 16 `Max Grid In Power:` → `sub_08008600` (`0x2000cdd8 >> 16`, fmt 0x0b); 100 `Max. Gen Input Power:` → `sub_08008f44` (`0x2000c905`, fmt 9); 19/20 `Fan1 Max Speed/Slope` → `sub_080082a8`/`sub_080082f4` (`0x2000c883`); 21/22 Fan2 → `sub_0800833a`/`sub_0800853c` (`0x2000c884`); FunctionEn2 bits as in the bit table.
- **Render checks** (seeded after boot, `tools/hmi_trace.py` Tracer):
  - `0x2000cdd8 = 123<<16` → `Max Grid In Power: 12.3kW`.
  - `0x2000c905 = 2500` (with `0x2000d0f2 = 20000`) → `Max. Gen Input Power: 2500W`.
  - `0x2000c883 = 0x6f`, `0x2000c884 = 0x58` → Fan1 ✓ 55 %, Fan2 ☐ 44 %.
  - `0x2000c880 = 0xA9` (HR 179 bits 8, 11, 13, 15) → `Generator Boost Enable: ✓`.
  - `0x2000c880 = 0x10` (bit 12 only) → Application p1 `PV Arc: ✓`, `RSD Enable: ✓`; `0x2000c880 = 0x40` (bit 14 only) → `PV Arc: ☐`, `RSD Enable: ☐` — bit 14 is an inverted (disable) flag.
  - Volt-mode DisCharge run with `0x2000c880 = 0xA0` (bits 13, 15) → `Smart Load Enable: ✓`, `Grid Always On: ✓`, `AC Couple Enable: ☐`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 176 181 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| HR 176 | u16 `0x20008a12` | — | — |
| HR 177 | u16 `0x20008a0e` | `5131` | generator page (p50) `Gen rated power(kW)`, u16 4.1 |
| HR 178 | constant 0 | — | — (not served; writes refused) |
| HR 179 | u16 `0x200089b6` (default `0x0040`) | `5154` (raw word, not displayed) plus the bits below | see below |
| HR 180 | u16 `0x20008a1a` | — | — |

**HR 177's unit:** the 18kPV LCD shows it as 0.1 kW, default 12.0 kW. The 12000XP serves watts (default 15000). It's the same model difference as HR 66/74/82 and HR 103 ([Q17](../../31-factory-quirks.md)).

**HR 179 bits** (each bit flipped and every VP diffed):

| bit | VP | LCD |
|---|---|---|
| 0 ACCTDirection | `5110` bit 7 | Basic (p19) `CT direction reversed` |
| 2 AFCIAlarmClr | `5110` bit 4 | Basic `PV Arc fault clear` |
| 7 (no PDF row) | `510F` bit 1 | smart-load page (p52) `Grid peak-shaving` |
| 9 (no PDF row) | `510E` bit 0 | AC-charge page (p21, p29) `Operating Mode`: `Use SOC %` / `Use Bat V` (two icons on one bit) |
| 10 (no PDF row) | `510F` bit 0 | discharge page (p22) `Operating Mode`: `Use SOC %` / `Use Bat V` |
| 11 ACCoupleEn | `5110` bit 8; `505A` | Basic `AC couple`; home page (p8) AC-couple icon |
| 12 PVArcEn | `5110` bit 3 | Basic `PV Arc` |
| 13 SmartLoadEn | `5110` bit 10 | Basic `Smart load` |
| 14 RSDDisable | `5110` bit 9 | Basic `RSD disable` |
| 15 GridAlwaysOn | `510F` bit 2 | p52 `On Grid always on` |

- Bits 1, 3-6 and 8 reach only the raw word VP `5154`, which no LCD field displays.
- Bits 7, 9 and 10 have no PDF row. On the 18kPV they are peak-shaving enable and the SOC-or-voltage choice for AC charge and for discharge: the left icon `Use SOC %` is ticked at 0, the right `Use Bat V` at 1. They now have summary rows under our own names.
- **HR 178 and the fan bytes aren't served.** They read 0 and writes are refused, so the 18kPV has no dongle fan settings.

### Terminology / discrepancies

- **HR 176 unit conflict:** PDF "W"; the 07 HMI renders the raw value as 0.1 kW (boot 240 = 24.0 kW). Downstream maps should use 0.1 kW for the 12000XP.
- **HR 177 boot display:** the earlier unseeded crawl showed `Max. Gen Input Power: 0W` while the getter-sim boot reads 15000 — the HMI clamps to the runtime maximum `0x2000d0f2`, which is 0 in the unseeded HMI harness. Not a register difference.
- **HR 178 boot value:** the getter sim boots to `0x8D8D` (speed 70 %, slope bit set); the unseeded HMI crawl showed 70 % with the slope box clear. Speed agrees; the slope default is unresolved (different boot paths in the two harnesses).
- **RSD polarity:** HR 179 bit 14 is set when RSD is *off* (unseeded boot: bit clear, box checked). A downstream switch labelled "RSD Enable" must invert it.
- PDF lists FunctionEn2 bits 0-6 only; the 12000XP uses bits 8-15 for its own HMI features. PDF `AFCIAlarmClr` = HMI `PV Arc Fault Clear`.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **No test yet.** HR 176-180 are not in `wrsem_expected.py`, `SETTINGS_MAP`, or any contract.
