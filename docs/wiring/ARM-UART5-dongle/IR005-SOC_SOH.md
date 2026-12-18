# IR 5 — SOC / SOH

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | range | note |
|---|---|---|---|---|
| IR 5 | SOC (low byte) | % | 0-100 | state of charge |
| IR 5 | SOH (high byte) | % | 0-100 | state of health |

Per [`modbus_map.h`](../../../include/inv/modbus_map.h) `IR_SOC_SOH`, both pack into
**one** register (low=SOC, high=SOH). *(The spec prints them on adjacent rows; our
getter packs them into IR 5.)*

## Where the data comes from

**The battery BMS, over CAN1.** The pack publishes SOC/SOH in CAN frame `0x355`,
which the ARM's CAN parser `sub_0802a760` decodes and maps to IR 5
([`docs/20`](../../20-battery-bms-firmware.md) CAN→IR map,
[`docs/wiring/ARM-CAN1`](../../wiring/ARM-CAN1-BMS.md)). This is first-hand data — the
ARM reads the battery directly, not via the DSP or safety CPU.

## Nuance (firmware trace)

- The getter reads the battery-summary block, not the CAN decode directly:
  `fn_FreedWON` (`0x080359dc`) copies the BMS SOC `0x2000c53b` → `0x2000d7b0` and
  SOH `0x2000c53c` → `0x2000d7b1` (`0x08035b5a`-`0x08035b64`) when the battery type
  is lithium and the BMS link is up.
- **Lead-acid:** SOC is *estimated* from the battery voltage (`sub_08033a08`, called
  at `0x08035db0`) and written to `0x2000d7b0`; SOH is **not** refreshed in this
  branch, so IR 5's high byte keeps whatever was there. **No battery:** SOC = 0,
  SOH again left untouched.
- The HMI's `SOH:` row reads the BMS byte `0x2000c53c` directly, not the copy
  `0x2000d7b1` that IR 5 serves; the two agree whenever the lithium branch runs.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| IR 5 low byte | SOC | State of charge | % | 1 | 0 | yes | very high | yes | high (PDF + LCD `SOC/SOH`, first value, %) | HMI trace |
| IR 5 high byte | SOH | State of health | % | 1 | 0 | yes | very high (lithium); medium otherwise — see detail | yes | high (PDF + LCD `SOC/SOH`, second value, %) | HMI trace |

### Per-source detail

| field | attribute | protocol PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| SOC (IR 5 lo) | name | `SOC`, "battery capacity" (protocol p.8) | `SOC:` Data › Battery p1; overview area (4), the `NN%` before Vbat (lithium only) | `SOC` battery remaining power (p.49, Fig 14.7); overview area 4 lists SOC (p.44, Fig 14.2 / Table 14.1) | very high |
|  | unit / scale | %, 0-100 | 1 %, fmt 4, 0 dp (`87%`); overview `87%` / `100%` | % (Fig 14.2 example `70%`) | very high |
| SOH (IR 5 hi) | name | `SOH`, state of health (protocol p.8) | `SOH:` Data › Battery p1 (not on the overview) | `SOH` battery health (p.49, Fig 14.7) | very high |
|  | unit / scale | %, 0-100 | 1 %, fmt 4, 0 dp (`99%`) | % (`0%` in Fig 14.7) | very high |
|  | RAM link | — | HMI reads `0x2000c53c`; IR reads the copy `0x2000d7b1` (proven copy, lithium branch only) | — | high (lithium); medium on lead-acid / no battery, where IR 5 hi is stale |
| packing | byte order | SOC and SOH printed in the one reg-5 cell; byte order not stated | — | — | medium (firmware trace: getter `(SOH << 8) \| SOC`; PDF agrees on co-location only) |

### Trace evidence

- **Modbus end:** `sub_0801deec` case 5 (`0x0801e4ee`): `ldrb r1,[0x2000d7b1]; lsl #8; ldrb r0,[0x2000d7b0]; uxtab` → `(SOH << 8) | SOC` (probe bytes `0x34/0x34 → 0x3434`).
- **HMI end:** `sub_0800ded2` stores `0x2000d7b0` into row `SOC:` and `0x2000c53c` into row `SOH:` (both fmt 4). The overview `sub_0800af68` prints SOC as two digits + `%` (or `100%`) only when the battery type is not lead-acid, and uses it for the 5-step battery gauge.
- **Render check** (seeded at draw entry): lithium, `0x2000d7b0 = 87`, `0x2000c53c = 99` → `SOC: 87%`, `SOH: 99%` (Data › Battery), `87%` on the overview; `0x2000d7b0 = 100` → overview `100%`, full gauge. Lead-acid → overview shows no SOC text.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 5 6`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 5 lo (SOC) | byte `0x20009b04` | `5012` hi | Data › Battery (p13) `SOC/SOH` left value, u8 3.0 `%`; home (p8) |
| IR 5 hi (SOH) | byte `0x200077cc` | `5012` lo | p13 `SOC/SOH` right value, u8 3.0 `%` |

The VP holds the two bytes swapped (VP hi = SOC), so a straight word copy would swap them on screen; the filler swaps.

### Terminology / discrepancies

- PDF calls SOC "battery capacity", the manual "battery remaining power"; both mean state of charge (the HMI just says `SOC`).
- On lead-acid, SOC is the firmware's voltage-based estimate, not a BMS value; no document says so.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 5 (SOC/SOH):** battery CAN — [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_can_battery_telemetry_reaches_modbus` (0x355 → `(SOH<<8)|SOC`); decoder [`test_bms_can.c`](../../../tests/test_bms_can.c) (0x355).
