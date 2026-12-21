# HR 162-165 — battery-low *warning* points (BatLow) + warning recovery (BatLowBack)

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | HMI label | unit | Modbus PDF range | factory (HMI + dongle) |
|---|---|---|---|---|---|
| HR 162 | BatLowVoltage | `Battery Warning Volt:` | 0.1 V | 400-500 | **writable, `max(400, HR 100)`..560** (= 420-560 at defaults) |
| HR 163 | BatLowBackVoltage | — | 0.1 V | 420-520 | **not served (reads 0), not writable (exc 2)** |
| HR 164 | BatLowSOC | `Battery Warning SOC :` | % | 0-90 | **writable, `HR 125`..100** (= 15-100 at defaults) |
| HR 165 | BatLowBackSOC | — | % | 20-100 | **not served (reads 0), not writable (exc 2)** |

**Corrected (this pass):** HR 162/164 are the **battery-low *warning*** points, not the
discharge cut-off. The Modbus PDF calls them the "battery undervoltage alarm point"
(p.24), and the factory HMI edits exactly these RAM fields under `Battery Warning
Volt` / `Battery Warning SOC` (rendered, see Provenance). The discharge **cut-off**
points are HR 100 (`Discharge Cut-off Volt`) and HR 125 (`Discharge Cut-off SOC`,
off-grid); the on-grid floors are HR 169 (`On Grid EOD Volt`) and HR 105 (`On Grid EOD
SOC`). Which family (Volt or SOC) is shown/used is chosen by **DischgCtrlType** (HR 120
bits 4-5: 0 voltage, 1 SOC, 2 both — see [`HR120`](HR120-SysEnable.md)).

The 07-series changelog item **#6/#7 "Configurable Discharge Resume SOC (+5 % / +2 V)"**
([`docs/11`](../../11-12000xp-revisions.md), T17) was previously linked here to HR
163/165. That link is **disproven**: the HMI's `Recovery Threshold SOC` / `Recovery
Threshold Volt` rows edit bytes `0x2000cdc9` / `0x2000cdc8` of a different config struct
(base `0x2000cd5c`), which `reg_ram_trace` shows served by **HR 253 / HR 254**, while
HR 163/165's getter reads no RAM at all.

## Side-effects of writing

The two warning registers are dongle-writable and land in the ARM settings struct
(`0x2000c85c`): **HR 162 → settings `+0x7e`** (u16), **HR 164 → settings `+0x86`**
(u8 on the wire as u16). Pinned black-box by writing over the dongle and reading the
struct back (T17), and statically in the write handler `sub_0801f596`.

### The dongle rejects the two *recovery* registers (T17)

On the canonical 07 image (`ceaa-07xx_vE_260214`), a `0x06` write to **HR 163** or
**HR 165** is answered with **exception 2 (ILLEGAL_ADDRESS) for every value** — tested
across the whole spec range and across all four DischgCtrlType modes (0/1/2/3), none
of which opens them. Their reads also return a constant 0 (`reads=[]`). So on this
firmware the BatLowBack pair is simply **not implemented**; the HMI's recovery
thresholds live elsewhere (HR 253/254, above). (Raw reply: `… func|0x80 … reg 0x00a3/0x00a5 02`.)

### Factory bounds are cross-field, not fixed

The black-box sweep (fresh boot per value, T17) found **HR 162** accepting `[420, 560]`
and **HR 164** `[15, 100]`. The write handler shows why: the lower bounds are the
*current values of the cut-off siblings* — HR 162 must be `≥ HR 100` (default 420) and
`≥ 400`, `≤ 560`; HR 164 must be `≥ HR 125` (default 15) and `≤ 100`. The HMI editors
apply the same rule (min `max(40.0 V, HR 100)`, max 56.0 V; min `HR 125`, max 100 %).
So the T17 bounds are the defaults-state instance of a dynamic rule: with a different
HR 100 / HR 125 the accepted window moves. (Out-of-range → exception 3.)

**Not yet pinned (hand-off):** whether HR 162/164 persist to the config flash (and at
what slot offset), and the ARM warning/alarm path that consumes them (it runs in the
RTOS main loop, not reachable by injecting a dongle write — the same limit the
relay/gate RE hit, [`docs/19`](../../19-gpio-test-harness.md)). The discharge
voltage/SOC hysteresis *mechanism* is reimplemented generically in
[`src/sched/dischg_gate.c`](../../../src/sched/dischg_gate.c) (T15,
[`docs/41`](../../41-charge-discharge-schedule-gates.md)); its cut-off thresholds should
come from HR 100/125/105/169 and its resume deltas from HR 253/254, not from these
registers.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 162 | BatLowVoltage | Battery low-warning voltage | V | 0.1 | 1 | yes | very high (HMI `Battery Warning Volt` 0.1 V + 12000XP manual p.58, p.70 + Modbus PDF; range high: Modbus PDF max 50.0 V vs HMI + manual 56 V) | no | n/a (not served: reads constant 0, writes refused) | yes | very high (LCD trace: setting 34 with discharge control by voltage (HR 120 bit 4 clear), area 3 (battery): seeding u16 `0x2000642a` with 456/271 shows 45.6/27.1 (register × 0.1 V); 6000XP manual p.1 spec table: lead-acid low-DC warning voltage 44.0 V, configurable (= emulated code default 440); Modbus PDF agrees; served from u16 `0x2000642a` raw; `tools/seg6k.py`; writes (`tools/write6k.py`) accept HR 100 up to 56.0 V; Lux SNA-US 6000 manual p.23 web `Battery Warning Voltage(V)` [40,56] agrees with the write window (HR 100's 40.0 V floor up to 56.0 V)) | HMI trace | — | — | — |
| HR 163 | BatLowBackVoltage | Battery low-warning recovery voltage | V | 0.1 | 1 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |
| HR 164 | BatLowSOC | Battery low-warning SOC | % | 1 | 0 | yes | very high (HMI `Battery Warning SOC` + 12000XP manual p.70 + Modbus PDF; range: conflict, HMI max 100 vs manual 90) | no | n/a (not served: reads constant 0, writes refused) | yes | very high (LCD trace: setting 34 `batLow` (not in the v1.7.3 manual's list) with discharge control by SOC, area 3 (battery): seeding byte `0x20006432` with 37/86 shows 37/86 %; 6000XP manual p.2 spec table: low-DC warning SOC 20 %, configurable (= emulated code default 20); Modbus PDF agrees; served from byte `0x20006432` raw; `tools/seg6k.py`; writes (`tools/write6k.py`) accept HR 125 up to 100 %; Lux SNA-US 6000 manual p.23 web `Battery Warning SOC(%)` [0,90]: its top differs from the writes' 100 %, noted) | HMI trace | — | — | — |
| HR 165 | BatLowBackSOC | Battery low-warning recovery SOC | % | 1 | 0 | no | n/a (not served: reads constant 0 on ceaa-07xx) | no | n/a (not served: reads constant 0, writes refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 162 BatLowVoltage | Modbus PDF p.24 | `BatLowVoltage` | battery under-voltage alarm point, used when discharge control is by voltage or both; 0.1 V, 40.0-50.0 V |
|  | 12000XP HMI | `Battery Warning Volt:` Settings › DisCharge p1/3 row 3 (Use Vol) | editable, 0.1 V |
|  | 12000XP manual p.58 (Fig 14.26) | `Battery Warning Volt` | LCD shows a low-battery warning at this voltage; 44.0 V in the figure |
|  | 6000XP LCD | setting 34 (area 3, voltage control) | editable, 0.1 V |
|  | 6000XP manual p.1 (spec table) | `LOW DC WARNING VOLTAGE (LEAD-ACID)` | lead-acid low-DC warning voltage, configurable |
|  | Lux SNA-US 6000 manual p.23 | `Battery Warning Voltage(V)` | web setting, range 40-56 V |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.1.7 p.23, v1.6.3 p.30 | `Battery Warning Voltage(V)` | the inverter raises a low-battery warning when the voltage falls to this value; 40-56 V (12000XP), 40-50 V (6000XP v1.1.7) |
| HR 163 BatLowBackVoltage | Modbus PDF p.24 | `BatLowBackVoltage` | recovery point for the under-voltage alarm; 0.1 V, 42.0-52.0 V |
| HR 164 BatLowSOC | Modbus PDF p.24 | `BatLowSOC` | battery under-voltage alarm point, used when discharge control is by SOC or both; %, 0-90 |
|  | 12000XP HMI | `Battery Warning SOC :` Settings › DisCharge p1/3 row 3 (Use SOC) | editable, integer % |
|  | 6000XP LCD | setting 34 `batLow` (area 3, SOC control) | editable, integer % |
|  | 6000XP manual p.2 (spec table) | `LOW DC WARNING SOC` | low-DC warning SOC, 20 %, configurable |
|  | Lux SNA-US 6000 manual p.23 | `Battery Warning SOC(%)` | web setting, range 0-90 % |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.1.7 p.23, v1.6.3 p.30 | `Battery Warning SOC(%)` | the inverter raises a low-battery warning when SOC falls to this value; 0-90 % |
| HR 165 BatLowBackSOC | Modbus PDF p.24 | `BatLowBackSOC` | recovery point for the SOC alarm; %, 20-100 |

| field | description | vs Monitor Center |
|---|---|---|
| HR 162 BatLowVoltage | Low-battery **warning** voltage (not the discharge cut-off, which is HR 100), 0.1 V, used when discharge control (HR 120 bits 4-5) is by voltage. Writes accept `max(40.0 V, HR 100)` to 56.0 V on the 12000XP and 6000XP (default 44.0 V); not served on the 18kPV. The alarm path that consumes it is not traced. | adds: the dynamic lower bound (HR 100) and that the 18kPV doesn't serve it; the warning action itself is not traced |
| HR 163 BatLowBackVoltage | not served on any model; Modbus PDF meaning: voltage at which the under-voltage alarm clears. | — (silent) |
| HR 164 BatLowSOC | Low-battery **warning** SOC (not the cut-off, which is HR 125), integer %, used when discharge control is by SOC. Writes accept `HR 125` to 100 % on the 12000XP and 6000XP (default 20 %), wider than the manuals' 0-90 %; not served on the 18kPV. The alarm path is not traced. | adds: the dynamic lower bound (HR 125) and the 100 % top the firmware accepts; the warning action itself is not traced |
| HR 165 BatLowBackSOC | not served on any model; Modbus PDF meaning: SOC at which the SOC alarm clears. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| BatLowVoltage (HR 162) | name | `BatLowVoltage`, battery undervoltage alarm point, valid with DisChgCtrl = voltage or both (Modbus PDF p.24) | `Battery Warning Volt:` Settings › DisCharge p1/3 row 3 (Discharge Control = Use Vol) | `Battery Warning Volt` — low-battery warning shown at this voltage (p.58, Fig 14.26; p.70 §16.4) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (seed 457 → `45.7V`) | V, 1 dp (`44.0V`) | very high |
|  | range | 400-500 | editor `sub_08009edc`: min `max(400, HR 100)`, max 560; Modbus write identical | 40-56 V (p.58, p.70) | high (HMI + 12000XP manual max 56.0 V; the Modbus PDF's 50.0 V max is a range difference only; the min is dynamic) |
|  | default | — | getter boot 440 | 44.0 V (p.58) | high |
| BatLowBackVoltage (HR 163) | all | `BatLowBackVoltage`, alarm recovery point, 0.1 V, 420-520 (Modbus PDF p.24) | no HMI field; getter `reads=[]` (constant 0), writes exc 2 | not mentioned | low |
| BatLowSOC (HR 164) | name | `BatLowSOC`, battery undervoltage alarm point, valid with DisChgCtrl = SOC or both (Modbus PDF p.24) | `Battery Warning SOC :` DisCharge p1/3 row 3 (Use SOC) | `Battery Warning SOC` — low-battery warning at this SOC (p.70 §16.4) | very high |
|  | unit / scale | %, 1 | integer % (seed 23 → `23%`) | % | very high |
|  | range | 0-90 | editor `sub_08009f1c`: min `HR 125`, max 100; Modbus write identical | 0-90 % (p.70) | conflict (Modbus PDF + 12000XP manual max 90 vs firmware 100; the HMI and the manual disagree; min is dynamic) |
|  | default | — | 20 % (unseeded render; getter boot 20) | not stated (searched p.58 Fig 14.26, which is drawn in Volt mode, and §16.4 p.70) | medium (HMI only) |
| BatLowBackSOC (HR 165) | all | `BatLowBackSOC`, alarm recovery point, %, 20-100 (Modbus PDF p.24) | no HMI field; getter `reads=[]` (constant 0), writes exc 2 | not mentioned | low |

### Trace evidence

- **Modbus end:** HR getter `sub_0801d48c`: HR 162 reads `0x2000c8da` (`+0x7e`, u16, raw); HR 164 reads `0x2000c8e2` (`+0x86`, u8, raw); HR 163 / 165 read no RAM.
- **Write end:** `sub_0801f596` @0x080213d2 (HR 162: `≥ +0x82`, `≥ 400`, `≤ 560`) and @0x0802141c (HR 164: `≥ +0x88`, `≤ 100`).
- **HMI end:** editors `sub_08009edc` (u16 cursor `0x2000d8b8` → `0x2000c8da`, menu object `0x20000ef0` = `Battery Warning Volt:`) and `sub_08009f1c` (u8 cursor `0x2000d8b4` → `0x2000c8e2`, object `0x20000f0c` = `Battery Warning SOC :`); labels assigned in `sub_08005830`.
- **Render checks:** Use SOC (HR 120 low byte `0x90`): seeded `0x2000c8e2 = 23` → `Battery Warning SOC : 23%`. Use Volt (seeded `0x2000c88f = 0x80`): `0x2000c8da = 457` → `Battery Warning Volt: 45.7V`.
- **Recovery rows (not HR 163/165):** editors `sub_0800a370` (`Recovery Threshold SOC`, byte 1 of word `0x2000cdc8`, range 2-100) and `sub_0800a3c4` (`Recovery Threshold Volt`, byte 0, raw 10-250 at 0.1 V). Seeded `0x2000cdc9 = 7` → `7%`; `0x2000cdc8 = 27` → `2.7V`. Unseeded default `10%`. `reg_ram_trace`: HR 253 reads `0x2000cdc8` (probe → byte 1, boot 10), HR 254 reads `0x2000cdc8/1` (boot 30 = 3.0 V).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 162 166 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 162-165 read constant 0 and every write is refused on FAAB-1Bxx. The 18kPV manual's settings chapter (p.47-51) has no battery-warning setting either.

### Terminology / discrepancies

- Modbus PDF "undervoltage **alarm** point" vs 12000XP HMI/manual **Battery Warning** Volt/SOC — same setting. This file and the `registers.md` index previously called these "discharge cut-off"; that is HR 100 / HR 125.
- 12000XP manual §16.4 describes off-grid cut-off resume as "force-charge, restore after +5 %" (SOC) and "+2 V" (volt); on the 07 image those deltas are the HMI's Recovery Threshold SOC/Volt (HR 253/254, default 10 % / 3.0 V by getter boot), not the Modbus PDF's BatLowBack pair.
- **HR 162 range:** the Modbus PDF's 50.0 V max is lower than the HMI editor, the Modbus write check and the 12000XP manual (all 56.0 V). A range difference with the Modbus PDF only, so no longer rated conflict.
- A render with DischgCtrlType = 2 ("both") did not show a usable DisCharge page in the harness (header DisCharge, body of the Other tab), so the HMI text for value 2 is unproven.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Write validation (T17, extends T24/T24b):** the whole-HR write-semantics sweep
  ([`test_wrsem_sweep.py`](../../../tests/test_wrsem_sweep.py) /
  [`wrsem_contract.py`](../../../tests/wrsem_contract.py) /
  [`wrsem_expected.py`](../../../tests/wrsem_expected.py)) pins the factory's dongle
  verdicts — HR 162 `[420,560]`, HR 164 `[15,100]` (out-of-range → exc 3), HR 163/165
  → exc 2 at every boundary — and holds ours' `settings_validate` to the same. Ours'
  side is also checked toolchain-free in
  [`test_settings_validate.c`](../../../tests/test_settings_validate.c) (HR 162/164
  boundary accept/reject; HR 163/165 not-writable exc 2).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 162 | BatLowVoltage | u16 `0x2000642a` raw | `440` | p.1 spec table: lead-acid low-DC warning voltage 44.0 V, configurable (= emulated code default 440) |
| HR 163 | BatLowBackVoltage | not served (constant, no RAM read) | `0` | silent |
| HR 164 | BatLowSOC | byte `0x20006432` raw | `20` | p.2 spec table: low-DC warning SOC 20 %, configurable (= emulated code default 20) |
| HR 165 | BatLowBackSOC | not served (constant, no RAM read) | `0` | silent |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 162 | BatLowVoltage | setting 34 with discharge control by voltage (HR 120 bit 4 clear), area 3 (battery): seeding u16 `0x2000642a` with 456/271 shows 45.6/27.1 (register × 0.1 V) |
| HR 164 | BatLowSOC | setting 34 `batLow` (not in the v1.7.3 manual's list) with discharge control by SOC, area 3 (battery): seeding byte `0x20006432` with 37/86 shows 37/86 % |
