# IR 153-235 — input registers served beyond the protocol PDF

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative.
> See the [index](registers.md). The protocol PDF's input table **ends at IR 152**
> (p.12). The ceaa-07xx IR getter keeps serving real RAM above that; this file lists
> every served register in **IR 153-235** (the 521-598 block is in
> [`IR521_598-extended-block`](IR521_598-extended-block.md)). New file from the
> provenance pass. Names in *italics* are ours, not a vendor name.

| reg | name | unit | note |
|---|---|---|---|
| IR 153 | *power slot `0x2000d160`* | 1 W | power-block word with no HMI row; meaning not established |
| IR 170 | **Pload** (LOAD tab) | 1 W | load power as on Data › LOAD (≠ the Grid-tab `Pload`) |
| IR 174 | *status bits `0x2000d0e8`* | bits | bit 15 set at boot, bit 8 = `0x2000d890` bit 18; meaning not established |
| IR 193 | **VgridL1N** | 0.1 V | split-phase grid L1-N voltage |
| IR 194 | **VgridL2N** | 0.1 V | split-phase grid L2-N voltage |
| IR 195-196 | *split-phase pair `bank+0x44/+0x46`* | raw | last pair of the USART2 split-phase record; meaning not established |
| IR 197-204 | *power slots* | 1 W | `0x2000d124, d134, d130, d140, d12c, d13c, d128, d138`; no HMI row |
| IR 210 | *`0x2000d178`* | ? | served with a transform we have not decoded (probe `0x1234 → 0x4430`) |
| IR 211 | **Peps_port** (LOAD tab) | 1 W | EPS-port power |
| IR 212 | **Pgrid_side** (LOAD tab) | 1 W | grid-side power |
| IR 213 | *`0x2000c06e`* | raw | meaning not established |
| IR 232 | **Psmart** (LOAD tab) | 1 W | smart-load-port power |
| IR 233 | *energy-day slot `0x2000c996`* | 0.1 kWh? | next to the daily energy counters; Esmart_day is a guess |
| IR 234-235 | *energy-total slot `0x2000c9d6`* L/H | 0.1 kWh? | 32-bit, next to the total energy counters; Esmart_all is a guess |

All other IR 154-235 read a constant 0 (`reads=[]`).

## Where the data comes from

- **Power block `0x2000d104-0x2000d16f`** (u32, 0.1 W): the ARM's computed powers,
  the same struct as IR 7-11, 16-17, 24, 26-27 and the UPS/Grid/LOAD tabs. The getter
  serves each slot **÷10 → 1 W** (probe `0x1234 → 0x01d2`); the LOAD-tab rows show the
  same slot ÷10 with format 22 (1 W). Writers use indexed stores (not resolved by
  `tools/ramxref.py`); the slot meanings come from the HMI labels where a row exists.
- **USART2 safety-CPU bank** (`0x2000ce5c`, [`docs/33`](../../33-usart2-telemetry-bank.md)):
  tag-`0x0b` record (`sub_08025ab8` `0x080264fa-0x080265b8`) writes, in order,
  `+0x2c/+0x2e` (IR 193/194), `+0x30/+0x32` (IR 127/128 EPS L1N/L2N), `+0x3c/+0x3e`,
  `+0x38/+0x3a`, `+0x34/+0x36` (IR 544-549) and `+0x44/+0x46` (IR 195/196). **This
  corrects `docs/33` §2**, which listed `+0x2c…+0x3e` as "not read by any register
  getter" — its sweep stopped at IR 159.
- **IR 174** is `0x2000d0e4+4` (the struct IR 113 / IR 77 are served from): init
  `sub_080147ac` sets bit 15; `sub_0801ae14` copies `0x2000d890` bit 18 into bit 8.
- The reply builder `sub_0801ef68` hands any input address outside 5000-5126 to the
  getter; we saw no upper bound check for func `0x04` there (black-box untested).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image).
> The PDF is silent on all of these. Where the only source is the factory HMI
> (rendered, traced) the rating is **medium (HMI only)**: proven register ⇄ screen
> link, but no document defines the label.

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 153 | — | power slot d160 | W | 1 | 0 | no | low | — | — | firmware trace |
| IR 170 | Pload (LOAD) | load power | W | 1 | 0 | no | medium | — | — | HMI trace |
| IR 174 | — | status bits d0e8 | — | — | — | no | low | — | — | firmware trace |
| IR 193 | VgridL1N | grid L1-N voltage | V | 0.1 | 1 | yes | high | — | — | HMI trace |
| IR 194 | VgridL2N | grid L2-N voltage | V | 0.1 | 1 | yes | high | — | — | HMI trace |
| IR 195 | — | split-phase word bank+0x44 | — | — | — | no | low | — | — | firmware trace |
| IR 196 | — | split-phase word bank+0x46 | — | — | — | no | low | — | — | firmware trace |
| IR 197-204 | — | power slots d124/d134/d130/d140/d12c/d13c/d128/d138 | W | 1 | 0 | no | low | — | — | firmware trace |
| IR 210 | — | d178 (transformed) | — | — | — | no | low | — | — | firmware trace |
| IR 211 | Peps_port | EPS-port power | W | 1 | 0 | no | medium | — | — | HMI trace |
| IR 212 | Pgrid_side | grid-side power | W | 1 | 0 | no | medium | — | — | HMI trace |
| IR 213 | — | c06e | — | — | — | no | low | — | — | firmware trace |
| IR 232 | Psmart | smart-port power | W | 1 | 0 | no | medium | — | — | HMI trace |
| IR 233 | — | daily energy slot c996 | kWh | 0.1 | 1 | no | low | — | — | firmware trace (placement only) |
| IR 234-235 | — | total energy slot c9d6 L/H | kWh | 0.1 | 1 | no | low | — | — | firmware trace (placement only) |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Pload LOAD (IR 170) | name | — (table ends at 152) | `Pload:` Data › LOAD row 4 | no LOAD-tab definitions (the manual's `Pload: Load power` is the **Grid** tab row, p.50 Fig 14.9, which is a different RAM `0x2000d154` with no IR) | medium (HMI only) |
|  | unit / scale | — | 1 W (`4444W` from RAM 44440) | — | medium (HMI only) |
| Peps_port (IR 211) | name / unit | — | `Peps_port:` LOAD row 2, 1 W (`2222W`) | — | medium (HMI only) |
| Pgrid_side (IR 212) | name / unit | — | `Pgrid_side:` LOAD row 3, 1 W (`3333W`) | — | medium (HMI only) |
| Psmart (IR 232) | name / unit | — | `Psmart:` LOAD row 1, 1 W (`1111W`) | Smart Load port described (p.43) but no value label | medium (HMI only) |
| VgridL1N (IR 193) | name | — | `VgridL1N:` Data › Grid p1 | `VgridL1N` split-phase L1-N voltage (p.50, Fig 14.9) | high |
|  | unit / scale | — | 0.1 V, 1 dp (`120.1V`) | V | high |
| VgridL2N (IR 194) | name | — | `VgridL2N:` Data › Grid p1 | `VgridL2N` split-phase L2-N voltage (p.50, Fig 14.9) | high |
|  | unit / scale | — | 0.1 V, 1 dp (`119.9V`) | V | high |
| IR 153, 197-204 | name / unit | — | no Data row reads these slots | — | low (1 W ÷10 transform proven; meaning unknown) |
| IR 174, 195, 196, 210, 213 | name / unit | — | — | — | low |
| IR 233-235 | name / unit | — | no row (HMI `Eload_day/all` use computed sources, not these) | — | low — position after `EepsL2N_day` (`0x2000c994`, IR 134) and `EepsL2N_all` (`0x2000c9d2`, IR 137-138) suggests another 0.1 kWh counter; Esmart is a guess |

### Trace evidence

- **Modbus end:** `tools/reg_ram_trace.py ir 0 236`: IR 153 `0x2000d160/4`, 170
  `d168/4`, 197 `d124/4`, 198 `d134/4`, 199 `d130/4`, 200 `d140/4`, 201 `d12c/4`,
  202 `d13c/4`, 203 `d128/4`, 204 `d138/4`, 211 `d150/4`, 212 `d158/4`, 232 `d164/4`
  (all probe `0x1234 → 0x01d2`, ÷10); 174 `d0e8/2`, 193 `ce88/2`, 194 `ce8a/2`, 195
  `cea0/2`, 196 `cea2/2`, 213 `c06e/2`, 233 `c996/2` (raw); 234/235 `c9d6/4` low/high
  word; 210 `d178/2` (probe `→ 0x4430`). Every other IR 154-235: `reads=[]`.
- **HMI end:** LOAD filler `sub_0800e470` reads `0x2000d164/d150/d158/d168` (rows
  Psmart, Peps_port, Pgrid_side, Pload; fmt 22, ÷10); Grid filler `sub_0800e1e0`
  reads `0x2000ce88/ce8a` raw (VgridL1N/L2N; fmt 0).
- **Render check (07 image):** LOAD tab with the RAM re-seeded at filler entry
  (`d164=11110, d150=22220, d158=33330, d168=44440`) → `Psmart: 1111W`,
  `Peps_port: 2222W`, `Pgrid_side: 3333W`, `Pload: 4444W`. Grid tab with
  `ce88=1201, ce8a=1199` → `VgridL1N: 120.1V`, `VgridL2N: 119.9V`. Register values
  for the same seeds follow from the getter transforms (÷10 / raw); not read back
  over the dongle in the same run.

### Terminology / discrepancies

- **Two different `Pload` rows.** Data › Grid `Pload` (`0x2000d154`, 0.1 W) has **no
  input register**; Data › LOAD `Pload` (`0x2000d168`) is **IR 170**. Downstream maps
  should name IR 170 "Load power (LOAD tab)" and not reuse the Grid-tab definition.
- Signedness of the 1 W power slots is untested (only positive seeds rendered).
- `docs/33` §2's "parsed but not mapped" list is stale for `+0x14, +0x16, +0x18, +0x26,
  +0x2a, +0x2c…+0x3e, +0x40/+0x42, +0x44/+0x46, +0x50/+0x52, +0x56/+0x58, +0x64…+0xa8,
  +0xb0, +0xc0` — these are served at IR 193-196 and in IR 521-598.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- No test yet. (The whole-surface sweep `test_regsweep.py` stops at IR 159.)
