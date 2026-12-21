# HR 194-198 — generator charge settings

> **Write order:** the cross-register write rules for these registers (bounds that follow another register, gates, and writes that rewrite other registers) are in [`write-order.md`](write-order.md), which wins where a fixed `writes a-b` range here is really one instance of such a rule. Each register's tranche is also a column of [`fields.md`](fields.md).

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | unit | Modbus PDF range |
|---|---|---|---|
| HR 194 | GenChgStartVolt | 0.1 V | 384-520 |
| HR 195 | GenChgEndVolt | 0.1 V | 480-590 |
| HR 196 | GenChgStartSOC | % | 0-90 |
| HR 197 | GenChgEndSOC | % | 20-100 |
| HR 198 | MaxGenChgBatCurr | A | 0-60 |

## Side-effects of writing

**Generator-charging thresholds** (valid per HR 120 bit7 GenChargeType: by voltage
vs by SOC). Persisted to config flash and pushed to the DSP in the config snapshot
over USART3 ([`docs/08`](../../08-arm-dsp-config-protocol.md)). Relate to
[`IR077-ACInputType`](IR077-ACInputType.md) and
[`HR146-LineMode`](HR146-LineMode.md) (GEN mode).

## The generator-charge start/stop gate (T16)

The start/stop decision is **ARM-evaluated** (not left to the DSP): the factory
evaluator `sub_08035050` latches a "charge from generator now" verdict with a
**voltage hysteresis in the charge direction** — start when the battery is low, stop
when it is high — the mirror of the discharge gate ([`HR064-089`](../ARM-UART5-dongle/)
discharge, T15). Reverse-engineered on the canonical 07 image
(`ceaa-07xx_vE_260214.bin`) as the self-contained block `0x08035086 … 0x080350dc`,
verdict byte `0x2000dbc0`:

```
v = (uint16 safety-bank battery voltage @+0x0a) / 10      # signed divide
if (!active) active = (v <  start_v)                       # start charging when LOW
else         active = !(v >= end_v && stop_ok)             # stop only when HIGH *and* confirmed
```

- `start_v` = **HR 194** GenChgStartVolt, settings `+0xac` (0.1 V).
- `end_v`   = **HR 195** GenChgEndVolt, settings `+0xae` (0.1 V).
- The battery voltage is the safety/DSP telemetry bank word at `bank+0x0a` (0.1 V),
  zero-extended then **signed-divided by 10** before the signed compare — reproduce
  that exact divide, not a float.
- **`stop_ok`** gates the turn-OFF: the generator keeps charging past `end_v` until
  the system confirms it is safe to drop it — two DSP/safety-bank status bits,
  `bank+0xb6` **bit 11** AND `bank+0xbc` **bit 15**. Without the confirmation the
  gate stays latched ON even above `end_v`.
- **Mode select:** HR 120 **bit 7** GenChargeType (settings `+0x33` bit 7). `0` = by
  voltage (this gate, verdict `0x2000dbc0`); `1` = by SOC (the SOC sibling below,
  verdict `0x2000dbc1`). In SOC mode the evaluator force-clears the voltage verdict;
  in voltage mode the SOC verdict is left untouched.

### The SOC sibling (GenChargeType = 1)

Structurally identical, on the battery **SOC byte** instead of voltage — factory
block `0x08035198 … 0x080351de`, verdict byte `0x2000dbc1`:

```
soc = battery SOC byte @ 0x2000d7b0                       # relayed struct, %
if (!active) active = (soc <  start_soc)                   # start charging when LOW
else         active = !(soc >= end_soc && stop_ok)         # stop only when HIGH *and* confirmed
```

- `start_soc` = **HR 196** GenChgStartSOC, settings `+0xb0` (low byte of the `+0xb0`
  halfword); `end_soc` = **HR 197** GenChgEndSOC, settings `+0xb1` (high byte).
- The SOC is read as a **1-byte** value and compared **unsigned** (`blo`/`bhs`).
- The turn-OFF uses the **same** `stop_ok` DSP confirmation as the voltage gate
  (`bank+0xb6` bit 11 AND `bank+0xbc` bit 15).

Settings provenance pinned dynamically (ModbusDsp boot + dongle writes): HR 194 →
`+0xac`, HR 195 → `+0xae`, HR 196 → `+0xb0`, HR 197 → `+0xb1` (the two SOC bytes share
the `+0xb0` halfword). The same thresholds are *also* pushed to the DSP config
(block 6, see Test coverage) — that is the DSP's copy for its own limiting, distinct
from this ARM start/stop latch.

Our firmware reimplements both decisions as pure, host-testable functions in
[`src/sched/gen_charge.c`](../../../src/sched/gen_charge.c)
([`inv/gen_charge.h`](../../../include/inv/gen_charge.h)):
`inv_gen_charge_volt_gate()`, `inv_gen_charge_soc_gate()`, and
`inv_gen_charge_permit()` which selects between them on HR 120 bit 7. The caller holds
the latch and supplies the bank voltage / SOC, the thresholds and the `stop_ok`
confirmation.

### Two output request flags (the combine tail)

`sub_08035050` evaluates **two** gate families and folds each into a distinct output
flag (dynamically verified by driving the combine tail `0x08035232…0x080352ca`):

| output flag | set when | gate family |
|---|---|---|
| `0x2000d9ca` **bit 3** | `dbc0 \| dbc1 \| (settings+0xd bit15) \| (d9ca bit2)` | **primary** gates above (confirmed stop) |
| `0x2000da3a` **bit 13** | `dbbe \| dbbf \| (settings+0xd bit15) \| (d9ca bit2)` | **shadow** gates (below) |

The **shadow** gates (`0x2000dbbe` voltage `0x080350dc…`, `0x2000dbbf` SOC
`0x080351de…`) run the same hysteresis but with a **widened start band** — start also
when `v + 0x1e < end_v` (SOC: `soc + 2 < end_soc`) **if** `bank+0xbc` **bit 31** is set
— and a **plain stop** (`v >= end_v`, no `stop_ok` confirm). So `da3a` bit 13 is a
second, more eager request than the `d9ca` bit 3 primary.

> **Cross-task finding (T14, resolved here):** `0x2000d9ca` **bit 3** is the
> **generator-charge-active** flag, and `sub_08035050` is its *only* functional writer
> (the other three d9ca writers touch bits 1/2 or bulk-reset). This closes the
> open "ARM-local enable d9ca bit 3 provenance" in
> [`docs/18`](../../18-power-path-relays.md) — the AC-transfer enable asserts because
> the generator is charging.

**What `da3a` bit 13 is (T16 follow-up).** `0x2000da3a` is the **generator-charge
status/command word**: its bits are assembled across `sub_08035050` (bit 3 → `d9ca`
bit 3 primary; bit 13 shadow) and `sub_08035474` (bits 4 and 6, `orr #0x10`/`#0x40`),
and the word is **mirrored to the Modbus input registers** — [`docs/25`](../../25-modbus-register-spaces.md)
traces `da3a` bit 4 → telemetry → **IR 126 bit 8**. So the shadow gate's `da3a`
bit 13 is a *reported* "secondary (more-eager) gen-charge request" status bit exposed
to the monitoring portal, **not** a quick-start timer. (The 07-series quick-start /
warm-up / cool-down **timers** are separate — their menu strings and settings-menu
slots are pinned in [`docs/11`](../../11-12000xp-revisions.md) §"Located: the
generator-timer strings".)

**Shadow gate reimplemented (T16, 2026-11-08).** The shadow pair is now pure +
oracle-pinned: `inv_gen_charge_volt_shadow()` / `inv_gen_charge_soc_shadow()`
(verdicts `0x2000dbbe`/`0x2000dbbf`), start = `(v < start_v) || (wide && v+30 < end_v)`,
plain stop `!(v >= end_v)`, where `wide` = `bank+0xbc` bit 31. A verified property: with
the **default** gen thresholds (start 464 / end 480, i.e. end < start+30) the widened
band collapses inside the normal start, so `wide` is **inert** — it only adds a start
region when `end_v > start_v + 30`.

> **Still open (T16 hand-off):** which Modbus **IR bit** `da3a` bit 13 lands on (it is
> in the `da3a`→telemetry mirror, like bit 4 → IR 126 bit 8), and the exact trigger
> for `bank+0xbc` bit 31 from the DSP.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 194 | GenChgStartVolt | generator charge start battery voltage | V | 0.1 | 1 | yes | very high (HMI `Gen Charge Start Bat Volt` 0.1 V + 12000XP manual p.57 + Modbus PDF; range high) | yes | very high (LCD generator page `Charge start Volt(V)` 0.1 V + 18kPV manual p.49 figure and text + Modbus PDF; writes 400-540) | yes | very high (LCD trace: setting 25 (with generator charge by voltage, the first value in area 3 (battery): seeding u16 `0x20006458` with 401 shows `40.1` (= register × 0.1 V)); 6000XP manual p.47 setting 25 generator charge start voltage 38.4-52 V; p.23-24; served from u16 `0x20006458` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 38.4 V up to HR 195; the manual's top is 52 V) | HMI trace | — | — | — |
| HR 195 | GenChgEndVolt | generator charge end battery voltage | V | 0.1 | 1 | yes | very high (HMI `Gen Charge End Bat Volt` 0.1 V + 12000XP manual p.57 + Modbus PDF) | yes | very high (LCD `Charge end Volt(V)` 0.1 V + 18kPV manual p.49 figure and text + Modbus PDF; writes 420-590) | yes | very high (LCD trace: setting 25 (with generator charge by voltage, the second value in area 3 (battery): seeding u16 `0x2000645a` with 567 shows `56.7` (= register × 0.1 V)); 6000XP manual p.47 setting 25 generator charge end voltage 48-59 V; p.23-24; served from u16 `0x2000645a` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 48.0-59.0 V, the manual's range) | HMI trace | — | — | — |
| HR 196 | GenChgStartSOC | generator charge start battery SOC | % | 1 | 0 | yes | very high (HMI `Gen Charge Start Bat SOC` + 12000XP manual p.57 + Modbus PDF) | yes | very high (LCD `Charge start SOC(%)` + 18kPV manual p.49 figure and text + Modbus PDF; writes 0-99) | yes | very high (LCD trace: setting 25 (with generator charge by SOC, the first value in area 3 (battery): seeding byte `0x2000645c` with 1/2/37/86 shows 1/2/37/86); 6000XP manual p.47 setting 25 generator charge start SOC 1-90 %; served from byte `0x2000645c` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 1 % up to HR 197 (90 % with the defaults), the manual's 1-90 %) | HMI trace | — | — | — |
| HR 197 | GenChgEndSOC | generator charge end battery SOC | % | 1 | 0 | yes | very high (HMI `Gen Charge End Bat SOC` + 12000XP manual p.57 + Modbus PDF) | yes | very high (LCD `Charge end SOC(%)` + 18kPV manual p.49 figure and text + Modbus PDF; writes 11-100) | yes | very high (LCD trace: setting 25 (with generator charge by SOC, the second value in area 3 (battery): seeding byte `0x2000645d` with 1/2/37/86 shows 1/2/37/86); 6000XP manual p.47 setting 25 generator charge end SOC 20-100 %; served from byte `0x2000645d` raw; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 20-100 %, the manual's range) | HMI trace | — | — | — |
| HR 198 | MaxGenChgBatCurr | generator charge battery current | A | 1 | 0 | yes | very high (HMI `Gen Charge Bat Current` 1 A + 12000XP manual p.57 + Modbus PDF; range: Modbus PDF 60 A vs HMI + manual 250 A) | yes | very high (LCD generator page `Charge current limit(A)` 1 A + 18kPV manual p.49 figure and text + Modbus PDF; writes 0-4000) | yes | very high (LCD trace: setting 06 (third view `Igc nnA` (digits `19c`): seeding u16 `0x2000645e` with 456/5678/271 shows 45/567/27 A (= register × 1)); 6000XP manual p.41 setting 6 `Ic` generator charge current 0-110 A, default 30 A (= emulated code default 30); served from u16 `0x2000645e` ÷ 10; Modbus PDF agrees; `tools/seg6k.py`; writes (`tools/write6k.py`) accept 1-110 A (0 is refused), the manual's top; the older manual's web setting `Generator Charge Battery Current(A)` (v1.6.3 p.30, also v1.1.7-v1.6.0) gives 0-60 A) | HMI trace | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 194 GenChgStartVolt | Modbus PDF p.26 | `GenChgStartVolt` | battery voltage that starts generator charging, used when generator charge is by voltage; 0.1 V, 38.4-52.0 V |
|  | 12000XP HMI | `Gen Charge Start Bat Volt:` Settings › Charge p3/4 (Use Vol) | editable, 0.1 V |
|  | 12000XP manual p.57 (Fig 14.24) | `Gen Charge Start Bat Volt` | 46.4 V in the figure |
|  | 18kPV LCD | `Charge start Volt(V)` generator page (p50; shown p51) | editable, 0.1 V |
|  | 18kPV manual p.49 (also p.28); LCD Menu Map p.10, p.17 | `Charge start Volt(V)`; `Charge Start Volt(V)/SOC(%)` | the generator starts charging when the battery falls below it |
|  | 6000XP LCD | setting 25, first value (voltage mode) | 0.1 V |
|  | 6000XP manual p.47 | setting 25 | generator charge start voltage, 38.4-52 V |
|  | Lux SNA-US 6000 manual p.14 | `Charge Start Volt(V)` | web setting |
|  | Monitor Center Overview p.24, p.38, p.39; 18kPV manual v2.4.2 p.45, p.51 | `Charge Starts Volt(V)/SOC(%)` / `Charge Start Volt(V)` | with generator auto-start, the dry contact starts the generator below this voltage (after a 2-minute warm-up) |
|  | Monitor Center: 12000XP manual §16.3 p.69; 6000XP manual v1.1.7 p.19, p.23, v1.6.3 p.25, p.30 | `Generator Charge Start Battery Voltage(V)` | starts the generator (via dry contacts) below this voltage; 38.4-57 V |
| HR 195 GenChgEndVolt | Modbus PDF p.26 | `GenChgEndVolt` | battery voltage that ends generator charging; 0.1 V, 48.0-59.0 V |
|  | 12000XP HMI | `Gen Charge End Bat Volt:` Settings › Charge p3/4 (Use Vol) | editable, 0.1 V |
|  | 12000XP manual p.57 (Fig 14.24) | `Gen Charge End Bat Volt` | figure value garbled |
|  | 18kPV LCD | `Charge end Volt(V)` generator page (p50) | editable, 0.1 V |
|  | 18kPV manual p.49 (also p.28); LCD Menu Map p.10, p.17 | `Charge end Volt(V)`; `Charge End Volt(V)/SOC(%)` | generator charging stops once the battery reaches it |
|  | 6000XP LCD | setting 25, second value (voltage mode) | 0.1 V |
|  | 6000XP manual p.47 | setting 25 | generator charge end voltage, 48-59 V |
|  | Lux SNA-US 6000 manual p.14 | `Charge End Volt(V)` | web setting |
|  | Monitor Center Overview p.24, p.38, p.39; 18kPV manual v2.4.2 p.45, p.51 | `Charge End Volt(V)/SOC(%)` / `Charge End Volt(V)` | with auto-start, the dry contact stops the generator above this voltage, after a cool-down |
|  | Monitor Center: 12000XP manual §16.3 p.69; 6000XP manual v1.1.7 p.19, p.23, v1.6.3 p.25, p.30 | `Generator Charge End Battery Voltage(V)` | stops the generator above this voltage; 48-59 V |
| HR 196 GenChgStartSOC | Modbus PDF p.26 | `GenChgStartSOC` | SOC that starts generator charging, used when generator charge is by SOC; %, 0-90 |
|  | 12000XP HMI | `Gen Charge Start Bat SOC :` Settings › Charge p3/4 (Use SOC) | editable, integer % |
|  | 12000XP manual p.57 (Fig 14.24) | `Gen Charge Start Bat SOC` | 20 % in the figure |
|  | 18kPV LCD | `Charge start SOC(%)` generator page (p50) | editable, integer % |
|  | 18kPV manual p.49 (also p.28); LCD Menu Map p.10, p.17 | `Charge start SOC(%)`; `Charge Start Volt(V)/SOC(%)` | the generator starts charging below it |
|  | 6000XP LCD | setting 25, first value (SOC mode) | integer % |
|  | 6000XP manual p.47 | setting 25 | generator charge start SOC, 1-90 % |
|  | Lux SNA-US 6000 manual p.14 | `Charge Start SOC(%)` | web setting |
|  | Monitor Center Overview p.24, p.38, p.39; 18kPV manual v2.4.2 p.45, p.51 | `Charge Starts Volt(V)/SOC(%)` / `Charge Start SOC(%)` | with auto-start, the dry contact starts the generator below this SOC |
|  | Monitor Center: 12000XP manual §16.3 p.69; 6000XP manual v1.1.7 p.19, p.23, v1.6.3 p.25, p.30 | `Generator Charge Start Battery SOC(%)` | starts the generator below this SOC; 0-90 % |
| HR 197 GenChgEndSOC | Modbus PDF p.26 | `GenChgEndSOC` | SOC that ends generator charging; %, 20-100 |
|  | 12000XP HMI | `Gen Charge End Bat SOC :` Settings › Charge p3/4 (Use SOC) | editable, integer % |
|  | 12000XP manual p.57 (Fig 14.24) | `Gen Charge End Bat SOC` | 100 % in the figure |
|  | 18kPV LCD | `Charge end SOC(%)` generator page (p50) | editable, integer % |
|  | 18kPV manual p.49 (also p.28); LCD Menu Map p.10, p.17 | `Charge end SOC(%)`; `Charge End Volt(V)/SOC(%)` | generator charging stops at it |
|  | 6000XP LCD | setting 25, second value (SOC mode) | integer % |
|  | 6000XP manual p.47 | setting 25 | generator charge end SOC, 20-100 % |
|  | Lux SNA-US 6000 manual p.14 | `Charge End SOC(%)` | web setting |
|  | Monitor Center Overview p.24, p.38, p.39; 18kPV manual v2.4.2 p.45, p.51 | `Charge End Volt(V)/SOC(%)` / `Charge End SOC(%)` | with auto-start, the dry contact stops the generator above this SOC, after a cool-down |
|  | Monitor Center: 12000XP manual §16.3 p.69; 6000XP manual v1.1.7 p.19, p.23, v1.6.3 p.25, p.30 | `Generator Charge End Battery SOC(%)` | stops the generator above this SOC; 20-100 % |
| HR 198 MaxGenChgBatCurr | Modbus PDF p.26 | `MaxGenChgBatCurr` | charge current from the generator, A, 0-60 |
|  | 12000XP HMI | `Gen Charge Bat Current:` Settings › Charge p3/4 | editable, whole amps |
|  | 12000XP manual p.57 (Fig 14.24) | `Gen Charge Bat Current` | 30 A in the figure; 0-250 A |
|  | 18kPV LCD | `Charge current limit(A)` generator page (p50) | editable, whole amps |
|  | 18kPV manual p.49 | `Charge current limit(A)` | maximum generator charge current |
|  | 6000XP LCD | setting 06, third view `Igc nnA` | whole amps |
|  | 6000XP manual p.41 | setting 6 `Ic` | generator charge current 0-110 A, default 30 A |
|  | Monitor Center Overview p.24, p.38, p.39; 18kPV manual v2.4.2 p.45, p.51 | `Batt Charge Current Limitation(Adc)` / `Batt Charge Current Limit(Adc)` | limit on battery charge current from the generator |
|  | Monitor Center: 12000XP manual §16.3 p.69; 6000XP manual v1.1.7 p.19, p.23, v1.6.3 p.25, p.30 | `Generator Charge Battery Current(A)` | generator charging current; 0-250 A (12000XP), 0-60 A (6000XP) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 194 GenChgStartVolt | Generator-charge start voltage, 0.1 V, used when generator charge is by voltage (HR 120 bit 7 = 0): the ARM gate starts generator charging when the battery drops below it. 12000XP Modbus writes 38.4-51.9 V (HMI to 57.0 V); 18kPV 40.0-54.0 V; 6000XP 38.4 V up to HR 195. Defaults 46.4 V (12000XP, 6000XP), 40.0 V (18kPV). Whether this drives the dry-contact generator start (and the warm-up) is not traced. | adds: the per-model range and the HR 120 bit 7 selector; the dry-contact start and warm-up are not traced |
| HR 195 GenChgEndVolt | Generator-charge end voltage, 0.1 V: charging stops once the battery is at or above it **and** the DSP confirms (two status bits), so it can run past it. 12000XP and 6000XP 48.0-59.0 V; 18kPV 42.0-59.0 V. Defaults 48.0 V (12000XP, 6000XP), 56.0 V (18kPV). The dry-contact stop and cool-down are not traced. | adds: the DSP-confirmed stop and the per-model range; the dry-contact stop and cool-down are not traced |
| HR 196 GenChgStartSOC | Generator-charge start SOC, integer %, used when generator charge is by SOC (HR 120 bit 7 = 1): charging starts when SOC drops below it. Must stay below HR 197; 12000XP writes 1-90 (0 refused); 18kPV 0-99; 6000XP 1 % up to HR 197. Defaults 20 % (12000XP, 6000XP), 10 % (18kPV). | adds: the per-model range, the HR 197 ordering, and that a 0 write is refused on the 12000XP |
| HR 197 GenChgEndSOC | Generator-charge end SOC, integer %: charging stops at or above it once the DSP confirms. 20-100 % (12000XP, 6000XP); 18kPV 11-100 above HR 196. Default 100 %. | adds: the DSP-confirmed stop and the per-model range |
| HR 198 MaxGenChgBatCurr | Battery charge-current limit while charging from the generator, in whole amps (stored as 0.1 A on the 12000XP and 6000XP, served ÷ 10). Default 30 A (12000XP, 6000XP), 60 A (18kPV). Writes: 12000XP ≥ 1 A, HMI to its runtime limit (250 A seen); 6000XP 1-110 A; 18kPV 0-4000. Pushed to the DSP on the 12000XP. | adds: the per-model range (the Overview gives none; the 6000XP chapter's 0-60 A is narrower than its 110 A writes) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| GenChgStartVolt (HR 194) | name | `GenChgStartVolt`, valid when GenChg by voltage (Modbus PDF p.26) | `Gen Charge Start Bat Volt:` Settings › Charge p3/4, shown when `Generator Charge Type: Use Vol` | "Gen Charge Start Bat Volt" (p.57, Fig 14.24); portal p.69 | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`43.7V`) | V, default 46.4 V | very high |
|  | range | 384-520 | editor 38.4 V … min(end V, 57.0 V) | 38.4-57 V | high (HMI editor + 12000XP manual 38.4-57 V; the Modbus PDF's 52.0 V max is a range difference only. Note the factory Modbus write itself enforces 384-519, T24) |
| GenChgEndVolt (HR 195) | name | `GenChgEndVolt` (Modbus PDF p.26) | `Gen Charge End Bat Volt:` p3/4 (Use Vol) | "Gen Charge End Bat Volt" (p.57) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp (`56.2V`) | V; manual's default cell is garbled ("38.4V – 57V"), range 48-59 V | very high |
|  | range | 480-590 | editor max(start V, 48.0 V) … 59.0 V | 48-59 V | very high |
| GenChgStartSOC (HR 196) | name | `GenChgStartSOC` (Modbus PDF p.26) | `Gen Charge Start Bat SOC :` p3/4, shown when `Generator Charge Type: Use SOC` (default) | "Gen Charge Start Bat SOC", default 20 % (p.57) | very high |
|  | unit / range | %, 0-90 | % (`23%`); editor max min(end SOC, 90) | %, 0-90 | very high (Modbus write rejects 0 — T24) |
| GenChgEndSOC (HR 197) | name | `GenChgEndSOC` (Modbus PDF p.26) | `Gen Charge End Bat SOC :` p3/4 (Use SOC) | "Gen Charge End Bat SOC", default 100 % (p.57) | very high |
|  | unit / range | %, 20-100 | % (`87%`); editor max(start SOC, 20) … 100 | %, 20-100 | very high |
| MaxGenChgBatCurr (HR 198) | name | `MaxGenChgBatCurr`, charge current from generator (Modbus PDF p.26) | `Gen Charge Bat Current:` p3/4 (both types) | "Gen Charge Bat Current", default 30 A (p.57) | very high |
|  | unit / scale | A, 0-60 | RAM `0x2000c90e` holds **0.1 A**; shown whole A (345 → `34A`); register = RAM ÷ 10 = A | A, 0-250 A | very high (unit: HMI whole A + 12000XP manual A + Modbus PDF A) |
|  | range | 0-60 | editor `sub_08009d18`: divisor 10, max = runtime limit `0x2000d0fc` (2500 = 250 A after the HMI-harness boot) | 0-250 A (p.57) | high (HMI + 12000XP manual 250 A; Modbus PDF 60 A is a range difference only; the factory Modbus write accepts > 60, T24) |
| GenChargeType (HR 120 bit 7, selector) | values | 0 by battery voltage, 1 by SOC (Modbus PDF p.21) | rendered: bit 7 = 0 → `Use Vol` (Volt rows), 1 → `Use SOC` (SOC rows; boot default) | Use Vol / Use SOC (p.57) | very high — documented in [HR120-SysEnable](HR120-SysEnable.md) |

### Trace evidence

- **Modbus end:** `sub_0801d48c` HR 194/195 → `0x2000c908/90a` (u16 raw), HR 196/197 → bytes `0x2000c90c/90d`, HR 198 → `0x2000c90e` **÷ 10** (`sdiv #10`; probe `0x1234 → 0x01d2`).
- **HMI end:** editors `sub_08009120` / `sub_08009168` (volt start/end, 1 dp, cross-bounded), `sub_080091ac` / `sub_080091ec` (SOC start/end), `sub_08009d18` (current, divisor 10, dynamic max from `0x2000d0e4+0x18` = `0x2000d0fc`, read as 2500 after the HMI-harness boot).
- **Render checks** (Settings › Charge p3/4, keys `PA11,PC9,PA11,PA8,PA8,PA11,PA8,PA8`): seeded `c908=437, c90a=562, c90c=23, c90d=87, c90e=345, c905=12345` with HR 120 = `0x10` → `Use Vol`, `34A`, `43.7V`, `56.2V`, `Max. Gen Input Power: 12345W`; with HR 120 = `0x90` → `Use SOC`, `34A`, `23%`, `87%`.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 194 199 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2, same-RAM proof: VP = reg) | LCD (hop 3), generator page (p50 editable, p51 shown) |
|---|---|---|---|
| HR 194 | u16 `0x20008a16` | `5130` | `Charge start Volt(V)`, u16 2.1 |
| HR 195 | u16 `0x20008a18` | `5140` | `Charge end Volt(V)`, u16 2.1 |
| HR 196 | byte `0x20008a1c` | `5141` high byte | `Charge start SOC(%)`, u8 3.0 |
| HR 197 | byte `0x20008a1d` | `5141` low byte | `Charge end SOC(%)`, u8 3.0 |
| HR 198 | u16 `0x20008a0a` | `5171` | `Charge current limit(A)`, u16 4.0 |

The defaults are 400, 560, 10, 100 and 60. HR 197 must stay above HR 196 (11-100 with start = 10).

**18kPV manual:** the generator-page figure (p.49) shows the same five labels with the same units (`Charge current limit(A)`, `Charge start/end Volt(V)`, `Charge start/end SOC(%)`), and the text says the generator starts below the start Volt/SOC and stops at the end Volt/SOC, with the current limit as the maximum generator charge current (p.49; also p.28). With the LCD trace and the Modbus PDF agreeing on meaning and unit, all five are **very high**. The 18kPV manual gives no ranges or defaults.

### Terminology / discrepancies

- Modbus PDF `MaxGenChgBatCurr` "max charge current" vs 12000XP HMI/manual "Gen Charge Bat Current" vs 18kPV LCD/manual `Charge current limit(A)` (generator section).
- **HR 194 range:** the Modbus PDF caps it at 52.0 V; the 12000XP HMI editor and manual allow 57.0 V, but the factory's own Modbus write check rejects above 51.9 V (T24). Rated high (HMI + manual agree); downstream writers should still stay within 384-519.
- **HR 198 range:** Modbus PDF 0-60 A; 12000XP HMI max 250 A (runtime limit after the harness boot) and manual 0-250 A; the factory Modbus write accepts above 60. A range difference with the Modbus PDF only.
- `Max. Gen Input Power` (same page) is **HR 177** (`0x2000c905`, boot 15000, render-proven above), not part of 194-198. The pre-computed default crawl screen shows `0W` there while the boot register read gives 15000 (12000XP manual default 15000 W). The HMI clamps the value to the runtime limit `0x2000d0f2`; a later HMI-harness boot reads that as 15000, so the 0 W crawl looks stale (see [HR176_180](HR176_180-power-caps-fans-FunctionEn2.md#terminology--discrepancies)).
- Also on p3/p4 but not in this register set: `Generator Boost Enable`, `Gen Quick Charge Start`, `Gen Cool Time` (07-series additions, [docs/11](../../11-12000xp-revisions.md)) and `Gen Charge Time` P1/P2 (p4) — not mapped here.
- The 12000XP manual's "Gen Charge End Bat Volt" default cell is a copy error (shows the start-voltage range).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Generator-charge start/stop gate (T16):** the voltage hysteresis above (HR 194
  start-V → settings `+0xac`, HR 195 end-V → `+0xae`; start when `v < start_v`, stop
  when `v >= end_v` **and** `stop_ok`) **and** its SOC sibling (HR 196 start-SOC →
  `+0xb0`, HR 197 end-SOC → `+0xb1`). The factory blocks `0x08035086…0x080350dc`
  (verdict `0x2000dbc0`) and `0x08035198…0x080351de` (verdict `0x2000dbc1`) are driven
  in isolation on the canonical 07 image and checked against the shared spec in
  [`test_gen_charge.py`](../../../tests/test_gen_charge.py) `test_factory_matches_spec`
  / `test_factory_soc_matches_spec` / `test_factory_stop_needs_confirm` (`VECTORS`,
  `SOC_VECTORS` + the `stop_ok` DSP-confirm bits in
  [`gen_charge_contract.py`](../../../tests/gen_charge_contract.py)). Our pure
  `inv_gen_charge_volt_gate()` / `inv_gen_charge_soc_gate()` / `inv_gen_charge_permit()`
  are held to the **same** vectors by the toolchain-free host test
  [`test_gen_charge.c`](../../../tests/test_gen_charge.c) (parity by contract). The
  **shadow** pair (`0x080350dc…`/`0x080351de…`, verdicts `0x2000dbbe`/`0x2000dbbf` →
  `da3a` bit 13) is covered the same way: `test_factory_shadow_matches_spec` +
  `test_factory_shadow_wide_inert_at_default_thresholds` (`SHADOW_V_VECTORS` /
  `SHADOW_S_VECTORS`) vs our `inv_gen_charge_volt_shadow()` /
  `inv_gen_charge_soc_shadow()`.
- **DSP config-push (T10/T25):** the generator-charge parameters are packed into the ARM→DSP config frame, **block 6**: HR 194 start-V → `0x1d` (BE16, 0.1 V, clamped < end-V), HR 195 end-V → `0x1f` (BE16, 0.1 V), HR 196 start-SOC → `0x21` (u8 %), HR 197 end-SOC → `0x22` (u8 %), HR 198 max-charge-curr → `0x23` (BE16, A→0.1 A). Differentially pinned (single-write, fresh captures) and reproduced byte-for-byte by our firmware, verified ours==factory in [`test_dsp_push.py`](../../../tests/test_dsp_push.py) `test_{factory,ours}_grid_push_matches_spec` (`GRID_PUSH` in [`dsppush_contract.py`](../../../tests/dsppush_contract.py)); see the [HR→push matrix](../ARM-USART3-DSP/hr-push-matrix.md) and [block-03_06](../ARM-USART3-DSP/block-03_06-gridcharge-slots.md).
- **Write validation (T24/T24b):** the whole-HR sweep
  ([`test_wrsem_sweep.py`](../../../tests/test_wrsem_sweep.py) /
  [`wrsem_expected.py`](../../../tests/wrsem_expected.py)) pinned the factory's enforced
  ranges — HR 194 `384-519` (rejects the spec's 520), 195 `480-590`, 196 `1-90`
  (rejects 0), 197 `20-100`, 198 `≥1` one-sided (rejects 0, accepts above the spec's
  60); ours replicates them (host boundaries in
  [`test_settings_validate.c`](../../../tests/test_settings_validate.c)).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 194 | GenChgStartVolt | u16 `0x20006458` raw | `464` | p.47 setting 25 generator charge start voltage 38.4-52 V; p.23-24 |
| HR 195 | GenChgEndVolt | u16 `0x2000645a` raw | `480` | p.47 setting 25 generator charge end voltage 48-59 V; p.23-24 |
| HR 196 | GenChgStartSOC | byte `0x2000645c` raw | `20` | p.47 setting 25 generator charge start SOC 1-90 % |
| HR 197 | GenChgEndSOC | byte `0x2000645d` raw | `100` | p.47 setting 25 generator charge end SOC 20-100 % |
| HR 198 | MaxGenChgBatCurr | u16 `0x2000645e` ÷ 10 | `30` | p.41 setting 6 `Ic` generator charge current 0-110 A, default 30 A (= emulated code default 30) |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| HR 194 | GenChgStartVolt | setting 25 (with generator charge by voltage, the first value in area 3 (battery): seeding u16 `0x20006458` with 401 shows `40.1` (= register × 0.1 V)) |
| HR 195 | GenChgEndVolt | setting 25 (with generator charge by voltage, the second value in area 3 (battery): seeding u16 `0x2000645a` with 567 shows `56.7` (= register × 0.1 V)) |
| HR 196 | GenChgStartSOC | setting 25 (with generator charge by SOC, the first value in area 3 (battery): seeding byte `0x2000645c` with 1/2/37/86 shows 1/2/37/86) |
| HR 197 | GenChgEndSOC | setting 25 (with generator charge by SOC, the second value in area 3 (battery): seeding byte `0x2000645d` with 1/2/37/86 shows 1/2/37/86) |
| HR 198 | MaxGenChgBatCurr | setting 06 (third view `Igc nnA` (digits `19c`): seeding u16 `0x2000645e` with 456/5678/271 shows 45/567/27 A (= register × 1)) |
