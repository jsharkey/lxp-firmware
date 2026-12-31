# GridBOSS: voltages, currents and powers

> **Dongle Modbus** (GridBOSS only). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->
<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 1 | Vgrid | Grid voltage, L1-L2 | RMS voltage between L1 and L2 at the grid. Measured on its own input, not added up from the two legs. | firmware trace |
| IR 2 | Vups | Backup (UPS) output voltage, L1-L2 | RMS voltage between L1 and L2 at the backup (UPS) output. Measured on its own input, not added up from the two legs. | firmware trace |
| IR 3 | GenVolt | Generator voltage | Voltage at the generator port. L1 to L2, RMS. Measured on its own input, not added up from the two legs. | firmware trace |
| IR 4 | Vgrid_L1 | Grid voltage, L1 | RMS voltage of L1 to neutral at the grid. | firmware trace |
| IR 5 | Vgrid_L2 | Grid voltage, L2 | RMS voltage of L2 to neutral at the grid. | firmware trace |
| IR 6 | Vups_L1 | Backup (UPS) output voltage, L1 | RMS voltage of L1 to neutral at the backup (UPS) output. | firmware trace |
| IR 7 | Vups_L2 | Backup (UPS) output voltage, L2 | RMS voltage of L2 to neutral at the backup (UPS) output. | firmware trace |
| IR 8 | Vgen_L1 | Generator voltage, L1 | RMS voltage of L1 to neutral at the generator. | firmware trace |
| IR 9 | Vgen_L2 | Generator voltage, L2 | RMS voltage of L2 to neutral at the generator. | firmware trace |
| IR 10 | Igrid_L1 | Grid current, L1 | RMS current in L1 of the grid port. Never negative: it doesn't show the direction. | firmware trace |
| IR 11 | Igrid_L2 | Grid current, L2 | RMS current in L2 of the grid port. Never negative: it doesn't show the direction. | firmware trace |
| IR 12 | Iload_L1 | Non-backup load current, L1 | RMS current in L1 of the non-backup load port. Never negative: it doesn't show the direction. | firmware trace |
| IR 13 | Iload_L2 | Non-backup load current, L2 | RMS current in L2 of the non-backup load port. Never negative: it doesn't show the direction. | firmware trace |
| IR 14 | Igen_L1 | Generator current, L1 | RMS current in L1 of the generator port. Never negative: it doesn't show the direction. | firmware trace |
| IR 15 | Igen_L2 | Generator current, L2 | RMS current in L2 of the generator port. Never negative: it doesn't show the direction. | firmware trace |
| IR 16 | Iups_L1 | Backup load current, L1 | RMS current in L1 of the backup load (UPS) port. Never negative: it doesn't show the direction. | firmware trace |
| IR 17 | Iups_L2 | Backup load current, L2 | RMS current in L2 of the backup load (UPS) port. Never negative: it doesn't show the direction. | firmware trace |
| IR 18 | Iport1_L1 | Smart port 1 current, L1 | RMS current in L1 of smart port 1. Never negative: it doesn't show the direction. | firmware trace |
| IR 19 | Iport1_L2 | Smart port 1 current, L2 | RMS current in L2 of smart port 1. Never negative: it doesn't show the direction. | firmware trace |
| IR 20 | Iport2_L1 | Smart port 2 current, L1 | RMS current in L1 of smart port 2. Never negative: it doesn't show the direction. | firmware trace |
| IR 21 | Iport2_L2 | Smart port 2 current, L2 | RMS current in L2 of smart port 2. Never negative: it doesn't show the direction. | firmware trace |
| IR 22 | Iport3_L1 | Smart port 3 current, L1 | RMS current in L1 of smart port 3. Never negative: it doesn't show the direction. | firmware trace |
| IR 23 | Iport3_L2 | Smart port 3 current, L2 | RMS current in L2 of smart port 3. Never negative: it doesn't show the direction. | firmware trace |
| IR 24 | Iport4_L1 | Smart port 4 current, L1 | RMS current in L1 of smart port 4. Never negative: it doesn't show the direction. | firmware trace |
| IR 25 | Iport4_L2 | Smart port 4 current, L2 | RMS current in L2 of smart port 4. Never negative: it doesn't show the direction. | firmware trace |
| IR 26 | Pgrid_L1 | Grid power, L1 | Active power of L1 at the grid port, signed: positive is import (from the grid), negative is export. Under 80 W it reads 0. | firmware trace |
| IR 27 | Pgrid_L2 | Grid power, L2 | Active power of L2 at the grid port, signed: positive is import (from the grid), negative is export. Under 80 W it reads 0. | firmware trace |
| IR 28 | Pload_L1 | Non-backup load power, L1 | Active power of L1 at the non-backup load port. Never negative. Under 80 W it reads 0. | firmware trace |
| IR 29 | Pload_L2 | Non-backup load power, L2 | Active power of L2 at the non-backup load port. Never negative. Under 80 W it reads 0. | firmware trace |
| IR 30 | Pgen_L1 | Generator power, L1 | Active power of L1 at the generator port. Never negative; 0 while the generator relay is open. Under 80 W it reads 0. | firmware trace |
| IR 31 | Pgen_L2 | Generator power, L2 | Active power of L2 at the generator port. Never negative; 0 while the generator relay is open. Under 80 W it reads 0. | firmware trace |
| IR 32 | Pups_L1 | Backup load power, L1 | Active power of L1 at the backup load (UPS) port. Never negative. Under 80 W it reads 0. Without the smart ports: the unit adds those to get the house load. | firmware trace |
| IR 33 | Pups_L2 | Backup load power, L2 | Active power of L2 at the backup load (UPS) port. Never negative. Under 80 W it reads 0. Without the smart ports: the unit adds those to get the house load. | firmware trace |
| IR 34 | Pport1_L1 | Smart port 1 power, L1 | Active power of L1 at smart port 1, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |
| IR 35 | Pport1_L2 | Smart port 1 power, L2 | Active power of L2 at smart port 1, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |
| IR 36 | Pport2_L1 | Smart port 2 power, L1 | Active power of L1 at smart port 2, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |
| IR 37 | Pport2_L2 | Smart port 2 power, L2 | Active power of L2 at smart port 2, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |
| IR 38 | Pport3_L1 | Smart port 3 power, L1 | Active power of L1 at smart port 3, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |
| IR 39 | Pport3_L2 | Smart port 3 power, L2 | Active power of L2 at smart port 3, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |
| IR 40 | Pport4_L1 | Smart port 4 power, L1 | Active power of L1 at smart port 4, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |
| IR 41 | Pport4_L2 | Smart port 4 power, L2 | Active power of L2 at smart port 4, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |

<!-- End of the generated part. -->

## Behavior

### IR 1-25 — voltages and currents

⚠️ **On an inverter these numbers are something else:** PV voltages and power, battery voltage and SOC, battery power, grid and EPS
readings ([pv](pv.md) to [off-grid-output](off-grid-output.md)). Some of those are also 0.1 V, so a wrong
device type gives believable numbers. Check it first.

- **Order:** the three L1-L2 voltages come first in the order grid, **UPS, generator**, and the leg voltages follow in the same
  order. The currents go grid, load, **generator, UPS**, then ports 1-4.
- **"Load" is the non-backup load port and "UPS" the backup one.** They are separate outputs, so house load is the sum of both.
- **Currents have no sign.** Take the direction from the power registers ([IR 26-41](#ir-26-41--powers)).
- **There is no cut-off for small values,** unlike the powers. A port can show a small current while its power reads 0.
- **Smart ports have no voltage registers.** They hang on the UPS bus, and their power is worked out with the UPS voltage (IR 6/7).

### IR 26-41 — powers

⚠️ **On an inverter these numbers are something else:** export and import power ([grid-power](grid-power.md)), energy
counters ([energy](energy.md)) and bus voltages ([inverter-power](inverter-power.md)). IR 26 and 27 are the
easiest to mix up: on an inverter they are export and import, here they are the two legs of one signed value.

- **Signed 16-bit, 1 W per count.** Add the L1 and L2 registers for the port's total.
- ⚠️ **Each leg reads 0 below 80 W.** The cut-off works on L1 and L2 separately, so a port with 70 W on each leg shows 0 instead of 140 W. Small loads
  don't show up, and a sum over the ports won't balance to better than about 80 W per leg.
- **Sign:**

  | registers | positive | negative |
  |---|---|---|
  | grid | import | export |
  | non-backup load, generator, UPS | out to the load, or in from the generator | never served |
  | smart port as smart load | out to the load | never served |
  | smart port as AC couple | never served | in from the inverter |
- **What forces a 0:**

  | registers | read 0 when |
  |---|---|
  | grid, non-backup load | there is no grid |
  | grid, negative only | the grid relay is open |
  | generator | the generator relay is open, or there is no generator |
  | a smart port | its relay is open, or its [HR 20](gridboss-smart-ports.md) mode is 0 or 3 |
- **A 0 on a smart port can hide a wrong mode.** Power flowing against the configured mode isn't reported. The current registers
  (IR 18-25) still show it.
- **The value is an average** of 25 passes of a 20 ms task, so it updates twice a second
  ([how we know](gridboss-energy.md#why-these-ratings)).

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| IR 1 | Vgrid | V | 0.1 | 1 | no | high | read-only |
| IR 2 | Vups | V | 0.1 | 1 | no | high | read-only |
| IR 3 | GenVolt | V | 0.1 | 1 | no | high | read-only |
| IR 4 | Vgrid_L1 | V | 0.1 | 1 | no | high | read-only |
| IR 5 | Vgrid_L2 | V | 0.1 | 1 | no | high | read-only |
| IR 6 | Vups_L1 | V | 0.1 | 1 | no | high | read-only |
| IR 7 | Vups_L2 | V | 0.1 | 1 | no | high | read-only |
| IR 8 | Vgen_L1 | V | 0.1 | 1 | no | high | read-only |
| IR 9 | Vgen_L2 | V | 0.1 | 1 | no | high | read-only |
| IR 10 | Igrid_L1 | A | 0.1 | 1 | no | high | read-only |
| IR 11 | Igrid_L2 | A | 0.1 | 1 | no | high | read-only |
| IR 12 | Iload_L1 | A | 0.1 | 1 | no | high | read-only |
| IR 13 | Iload_L2 | A | 0.1 | 1 | no | high | read-only |
| IR 14 | Igen_L1 | A | 0.1 | 1 | no | high | read-only |
| IR 15 | Igen_L2 | A | 0.1 | 1 | no | high | read-only |
| IR 16 | Iups_L1 | A | 0.1 | 1 | no | high | read-only |
| IR 17 | Iups_L2 | A | 0.1 | 1 | no | high | read-only |
| IR 18 | Iport1_L1 | A | 0.1 | 1 | no | high | read-only |
| IR 19 | Iport1_L2 | A | 0.1 | 1 | no | high | read-only |
| IR 20 | Iport2_L1 | A | 0.1 | 1 | no | high | read-only |
| IR 21 | Iport2_L2 | A | 0.1 | 1 | no | high | read-only |
| IR 22 | Iport3_L1 | A | 0.1 | 1 | no | high | read-only |
| IR 23 | Iport3_L2 | A | 0.1 | 1 | no | high | read-only |
| IR 24 | Iport4_L1 | A | 0.1 | 1 | no | high | read-only |
| IR 25 | Iport4_L2 | A | 0.1 | 1 | no | high | read-only |
| IR 26 | Pgrid_L1 | W | 1 (signed) | 0 | no | high | read-only |
| IR 27 | Pgrid_L2 | W | 1 (signed) | 0 | no | high | read-only |
| IR 28 | Pload_L1 | W | 1 (signed) | 0 | no | high | read-only |
| IR 29 | Pload_L2 | W | 1 (signed) | 0 | no | high | read-only |
| IR 30 | Pgen_L1 | W | 1 (signed) | 0 | no | high | read-only |
| IR 31 | Pgen_L2 | W | 1 (signed) | 0 | no | high | read-only |
| IR 32 | Pups_L1 | W | 1 (signed) | 0 | no | high | read-only |
| IR 33 | Pups_L2 | W | 1 (signed) | 0 | no | high | read-only |
| IR 34 | Pport1_L1 | W | 1 (signed) | 0 | no | high | read-only |
| IR 35 | Pport1_L2 | W | 1 (signed) | 0 | no | high | read-only |
| IR 36 | Pport2_L1 | W | 1 (signed) | 0 | no | high | read-only |
| IR 37 | Pport2_L2 | W | 1 (signed) | 0 | no | high | read-only |
| IR 38 | Pport3_L1 | W | 1 (signed) | 0 | no | high | read-only |
| IR 39 | Pport3_L2 | W | 1 (signed) | 0 | no | high | read-only |
| IR 40 | Pport4_L1 | W | 1 (signed) | 0 | no | high | read-only |
| IR 41 | Pport4_L2 | W | 1 (signed) | 0 | no | high | read-only |

<!-- End of the generated part. -->

### IR 1-25 — voltages and currents

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis, plus readings from other owners' units where a basis says so ([live-report rule](../provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)). Addresses are IAAB-16's.

- **Served from:** 25 unsigned words at `0x2000B6BA`-`0x2000B6EA`, raw. The order in RAM matches the registers except that IR 2 is
  `0x2000B6BE` and IR 3 is `0x2000B6BC`. IAAB-13: `0x20008082`-`0x200080B2`, with the same swap.
- **Each value** is an RMS, `sqrt(sum of squares / samples)`, times a calibration factor / 1024. The factors are words at
  `0x2000A548`-`0x2000A578`, 0.90 to 1.20, one per register: [HR 4097-4121](gridboss-service.md) for IR 1-25.
- **Measured by this CPU.** The GridBOSS has no separate DSP. The ARM's own ADC samples feed every value here.

#### Why these ratings

| field | basis |
|---|---|
| IR 1, IR 2, IR 3 | **high:** the Monitor Center page in manual v2.0.8 p.60 shows the grid, generator and backup-load voltage ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)) |
| IR 4-7, IR 16-19 | **high:** firmware trace, and on a real IAAB-1600 each followed the site's value for the same field ([below](#live-readings); [live-report rule](../provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)) |
| IR 8-9 | **high** (Monitor Center GridBOSS data page `vGenL1`, `vGenL2`; firmware trace). **V:** the page in manual v2.0.8 p.60 gives the generator's voltage in Vac ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). The [live readings](#live-readings) don't settle these |
| IR 10-15, IR 20-25 | **high** (Monitor Center GridBOSS data page: grid, generator, NBU and smart port 2-4 current per leg; firmware trace). **A:** the manual's over-current limits come out at the traced 0.1 A ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)) |
| which port (currents) | proven against the manual: the over-current check reads the eight pairs and raises its fault bits in the order of the manual's E004-E011 (below) |
| which source (voltages) | proven by the power products: each voltage is multiplied by a current already identified |
| 0.1 A | proven: the over-current limits come out at the manual's figures (one exception, below) |
| 0.1 V | firmware trace: V × I × 0.1 gives power in 0.1 W only if V is in 0.1 V |
| L1 and L2 | the two legs are proven to be different and paired correctly. Which is printed L1 is inferred from the register order and the community map |

### IR 26-41 — powers

- **Served from:** signed 32-bit words in 0.1 W, divided by 10. L1 is `0x2000B4D8`-`0x2000B4F4` and L2 `0x2000B4F8`-`0x2000B514`, each in the order grid, load,
  generator, UPS, ports 1-4. IAAB-13: `0x20007EA8` and `0x20007EC8`.
- **Calibrated** by 16 factors at `0x2000A57A`-`0x2000A598`, / 1024, like the voltages and currents. They are [HR 4122-4137](gridboss-service.md), in the order of IR 26-41 by port but L1, L2 within each.

#### Why these ratings (IR 26-41)

| field | basis |
|---|---|
| IR 26-33 | **high:** the Monitor Center page in manual v2.0.8 p.60 shows the watts of the grid, the generator, the backup load by leg and the non-backup load ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). For all but the backup load the page shows both legs together |
| IR 34-41 | **high** (Monitor Center GridBOSS data page `pSP1L1` … `pSP4L2`; firmware trace). **W:** the page in manual v2.0.8 p.60 gives the other ports' power in W, and all sixteen words come from one loop with one scale ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)) |
| which port | proven: each power is the product of a current identified by its over-current fault ([gridboss-voltages-powers](#which-current-is-which)) and its own voltage |
| 1 W | firmware trace: 0.1 V × 0.1 A × 0.1 is 0.1 W, and the serializer divides by 10 |
| grid sign | **positive is import.** The energy routine (`0x08032214`), run with 3600 W and then -3600 W per leg, counts only in IR 48 and then only in IR 46. And on a real IAAB-1600 the site showed IR 46 as energy to the grid and IR 48 as energy from it ([live readings](gridboss-energy.md#live-readings); [live-report rule](../provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)). The relay logic agrees: with the grid relay open the firmware keeps positive values only |
| smart-port sign | inferred: the firmware keeps positive for a smart load and negative for an AC couple |
| L1 and L2 | as for the voltages: the pairing is proven, the printed label is inferred |

## Evidence

### IR 1-25 — voltages and currents

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 1, IR 4-5 | GridBOSS manual v1.1.6 §8 (PDF p.52) | `Grid` | the Monitor Center shows the grid port's AC voltage |
| IR 12-13, IR 16-17 | same page | `Load Ports` | backup and non-backup load are shown separately |
| IR 10-25 | manual §10.2 (PDF pp.62-63) | `E004` … `E011` | an over-current fault for each of the eight ports, with its limit |
| IR 1-9 | community map (`pylxpweb` 0.9.40) | `gridRmsVolt`, `upsRmsVolt`, `genRmsVolt`, `gridL1RmsVolt` … `genL2RmsVolt` | same order, 0.1 V |
| IR 10-25 | community map | `gridL1RmsCurr`, `loadL1RmsCurr`, `genL1RmsCurr`, `upsL1RmsCurr` …, then the smart ports | same order, 0.1 A |
| IR 4-25 | EG4's GridBOSS data page | `gridL1Curr`, `genL1Curr`, `NBU L1Curr`, `SP2L1Curr`, `vGenL1` … | every voltage and current in our map, per leg. No units and no register numbers |

#### Monitor Center

- **Manual v2.0.8 §10 (p.60)** describes the main page and pictures it: `Grid` with W, Vac and Hz; `Generator` with W, Vac and Hz; `Backup Load` with W for each leg, V and Hz. IR 1, 2 and 3 went from medium to high.
- The figure's voltages (about 240 V) are L1-L2.
- **The [data page](../../../65-monitor-center-working-mode.md#the-gridbosss-stored-data-page)** names the generator voltages and every current. IR 8-15 and 20-25 went from medium to high.

#### Live readings

[pylxpweb live report](https://github.com/joyfulhouse/pylxpweb/blob/f634bdfde672148efedb9ddfd77592e66db04430/docs/registers/live/REPORT.md), IAAB-1600, 16 uploads. "Unique" means that no other local reading fitted as well.

| IR | site field | range seen | different values | matched | verdict |
|---|---|---|---|---|---|
| 4, 5 | grid L1, L2 voltage | 122.1-123.3 V | 8, 7 | 16 of 16, unique | high |
| 6, 7 | backup L1, L2 voltage | 121.6-122.6 V | 8, 7 | 16 of 16, unique | high |
| 16, 17 | backup L1, L2 current | 11.2-27.6 A | 12, 13 | 16 and 15 of 16, unique | high |
| 18, 19 | smart port 1 L1, L2 current | 1.3-2.6 A | 2, 2 | 16 of 16, unique | high |
| 8, 9, 12-15 | generator voltage and current, load current | 0.6-1.8, idle inputs | 1 or 2 | 16 of 16, but others fit too | no change from this |
| 10, 11 | grid current | 9-12 A locally | — | the site always shows 0 | no change from this |
| 20-25 | smart ports 2-4 current | — | — | not read locally | no change from this |

- ⚠️ **The site's grid current is always 0**, while the register follows the leg power. Don't check IR 10 and 11 against the site.
- **IR 1 and 2** matched too, with 10 and 8 different values. They were high already.

#### From ADC to register

1. **Sampler `0x0802E6DC`** takes 14 ADC results from `0x2000B0AC`, subtracts the midpoint 1919 and scales each to 0.1 V or 0.1 A.
   Three are the L1-L2 voltages. The other 11 are switched between L1 and L2 on alternate passes (flag `0x2000B76E`), so the legs share a
   channel. It adds up the squares and the V × I products.
2. **`0x08036A60`** turns the sums into the RMS words and the powers. IAAB-13: `0x08036814`.
3. **The serializer `0x08021CE0`** copies the words out.

**Emulation (IAAB-16):** moving one ADC input at a time moved exactly one sum per pass, and on alternate passes the other leg's. On both images,
25 different RMS values fed in as sums came out in IR 1-25 in the order above, unchanged at a factor of 1.0.

#### Which current is which

The over-current check (`0x080387A8`; IAAB-13 `0x0803848C`) compares both legs of each pair with a fixed limit and sets one bit per pair in
`0x2000B30C`. The bit order is the manual's code order.

| IR | bit | limit in the firmware | manual code and port | manual limit | manual port rating (PDF p.3) |
|---|---|---|---|---|---|
| 10/11 | 0 | 220.1 A | `E004` grid | 220 A | 200 A |
| 12/13 | 1 | 220.1 A | `E005` non-backup load | 220 A | 200 A |
| 14/15 | 2 | 137.6 A | `E006` generator | 137.5 A | 125 A |
| 16/17 | 3 | 220.1 A | `E007` backup load | 220 A | 200 A |
| 18/19 | 4 | 137.6 A | `E008` smart port 1 | 137.5 A | 125 A |
| 20/21 | 5 | **80.0 A** | `E009` smart port 2 | **88 A** | 80 A |
| 22/23 | 6 | 66.0 A | `E010` smart port 3 | 66 A | 60 A |
| 24/25 | 7 | 66.0 A | `E011` smart port 4 | 66 A | 60 A |

This also settles the smart-port numbering for the measurements: the firmware's first port is the manual's port 1.

#### Conflicts

- **Smart port 2's limit** is 80 A in the firmware and 88 A in the manual
  ([docs/31 Q39](../../../31-factory-quirks.md#q39--gridboss-smart-port-2-trips-at-80-a-not-88-a)). It doesn't affect the register's meaning.
- The community map's own summary calls IR 18-25 unused; its field list has them as the smart-port currents. The firmware agrees
  with the field list.

### IR 26-41 — powers

#### Labels by source (IR 26-41)

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 26-27 | GridBOSS manual v1.1.6 §8 (PDF p.52) | `Grid` | the Monitor Center shows the grid port's watts |
| IR 28-29, IR 32-33 | same page | `Load Ports` | backup and non-backup load output |
| IR 30-31, IR 34-41 | same page | `Generator`, `Smart Ports` | generator information; smart-port information by port, 1-4 left to right |
| IR 28-29 | manual (PDF p.27) | `NON-BACKUP LOADS PORT` | passes grid power straight through, with no relay |
| IR 26-41 | community map (`pylxpweb` 0.9.40) | `gridL1ActivePower`, `loadL1ActivePower` … | same order, W, signed; grid positive is import |
| IR 26-41 | EG4's GridBOSS data page | `pSP1L1` … `pSP4L2` and the like | power of every port, per leg. No units |

#### Monitor Center (IR 26-41)

- **Manual v2.0.8 §10 (p.60)**: `Grid` W, `Generator` W, `Backup Load` as `EPS L1N` and `EPS L2N` W, `Non-backup Load` W. IR 26-33 went from medium to high.
- **The [data page](../../../65-monitor-center-working-mode.md#the-gridbosss-stored-data-page)** names the power of each smart port. IR 34-41 went from medium to high.

#### How each power is made

The sampler `0x0802E6DC` (IAAB-13 `0x0802CB70`) multiplies voltage by current sample by sample, so these are active powers. The pairs are the
same on both images:

| power | voltage used | current used |
|---|---|---|
| grid | grid | grid |
| **non-backup load** | **grid** | load |
| generator | generator | generator |
| UPS | UPS | UPS |
| smart ports 1-4 | UPS | that port |

The load current going with the grid voltage is what shows that "load" is the non-backup port, ahead of the grid relay.

1. `0x08036A60` divides the sums by the sample count, applies the no-grid, no-generator and mode rules, then the calibration. With no
   grid and no generator it also has a state that sets every power to 0; its other conditions aren't decoded.
2. `0x08037808` adds up the passes and `0x0803A494` divides by their number.
3. `0x08039960` (IAAB-13 `0x080396E4`) applies the 80 W cut-off and the relay rules, and writes the served words.

The [energy counters](gridboss-energy.md) read the averages from **before** the cut-off. They add L1 and L2 together and skip a total under
100 W, so 70 W on each leg is counted as energy while these registers show 0.

#### Emulation

Both images, with the same average power in all 16 words, then the serializer. "All closed" means the grid, generator and port relays.

| average per leg | relays | port mode | grid | load | generator | UPS | ports |
|---|---|---|---|---|---|---|---|
| +1234.5 W | all closed | 1 | 1234 | 1234 | 1234 | 1234 | 1234 |
| +1234.5 W | all closed | 2 | 1234 | 1234 | 1234 | 1234 | 0 |
| -1234.5 W | all closed | 1 | -1234 | 0 | 0 | 0 | 0 |
| -1234.5 W | all closed | 2 | -1234 | 0 | 0 | 0 | -1234 |
| +80.0 / +79.9 W | all closed | 1 | 80 / 0 | 80 / 0 | 80 / 0 | 80 / 0 | 80 / 0 |
| +1234.5 W | all open | 1 | 1234 | 1234 | 0 | 1234 | 0 |
| -1234.5 W | all open | 2 | 0 | 0 | 0 | 0 | 0 |
| +1234.5 W | all closed, no grid | 1 | 0 | 0 | 1234 | 1234 | 1234 |

One relay output at a time showed which pin gates what. All are on GPIOE: grid 11, generator 13, smart ports 1-4 on 8, 7, 15 and 14.

#### Conflicts (IR 26-41)

- None.

## Test coverage

### IR 1-25 — voltages and currents

- [`test_gridboss_link_factory_only.py`](../../../../tests/test_gridboss_link_factory_only.py): every terminal with a different load on each leg, and an outage. On the factory image; we have no GridBOSS firmware of our own.

### IR 26-41 — powers

- [`test_gridboss_link_factory_only.py`](../../../../tests/test_gridboss_link_factory_only.py): IR 26, 27 and 34-41. On the factory image; we have no GridBOSS firmware of our own.

## History

### IR 1-25 — voltages and currents

- [docs/62](../../../62-gridboss-iaab.md) first gave these the community map's names, untraced.
- 2026-12: IR 1-3 went from medium to high; medium was first called the ceiling.
- 2026-12: IR 4-7 and 16-19 went from medium to high on another owner's live readings.
- 2026-12: IR 8-15 and 20-25 went from medium to high on EG4's GridBOSS data page.

### IR 26-41 — powers

- [docs/62](../../../62-gridboss-iaab.md) first gave these the community map's names, untraced.
- 2026-12: IR 26-33 went from medium to high; medium was first called the ceiling.
- 2026-12: the grid sign, first called inferred, is settled by the site's labels for the two energy counters it feeds.
- 2026-12: IR 34-41 went from medium to high on the same page.
