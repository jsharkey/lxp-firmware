# IR 1-25 on a GridBOSS — voltages and currents

> **Dongle Modbus**, input registers (func `0x04`, read-only), **GridBOSS only**. Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all GridBOSS fields](fields-gridboss.md)

⚠️ **On an inverter these numbers are something else:** PV voltages and power, battery voltage and SOC, battery power, grid and EPS
readings ([IR001_003](IR001_003-Vpv1_Vpv3.md) to [IR020_025](IR020_025-EPS-output.md)). Some of those are also 0.1 V, so a wrong
device type gives believable numbers. Check it first.

## Fields

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 1 | Vgrid | Grid voltage, L1-L2 | RMS voltage between L1 and L2 at the grid, 0.1 V per count. Measured on its own input, not added up from the two legs. | firmware trace |
| IR 2 | Vups | Backup (UPS) output voltage, L1-L2 | RMS voltage between L1 and L2 at the backup (UPS) output, 0.1 V per count. Measured on its own input, not added up from the two legs. | firmware trace |
| IR 3 | Vgen | Generator voltage, L1-L2 | RMS voltage between L1 and L2 at the generator, 0.1 V per count. Measured on its own input, not added up from the two legs. | firmware trace |
| IR 4 | Vgrid_L1 | Grid voltage, L1 | RMS voltage of L1 to neutral at the grid, 0.1 V per count. | firmware trace |
| IR 5 | Vgrid_L2 | Grid voltage, L2 | RMS voltage of L2 to neutral at the grid, 0.1 V per count. | firmware trace |
| IR 6 | Vups_L1 | Backup (UPS) output voltage, L1 | RMS voltage of L1 to neutral at the backup (UPS) output, 0.1 V per count. | firmware trace |
| IR 7 | Vups_L2 | Backup (UPS) output voltage, L2 | RMS voltage of L2 to neutral at the backup (UPS) output, 0.1 V per count. | firmware trace |
| IR 8 | Vgen_L1 | Generator voltage, L1 | RMS voltage of L1 to neutral at the generator, 0.1 V per count. | firmware trace |
| IR 9 | Vgen_L2 | Generator voltage, L2 | RMS voltage of L2 to neutral at the generator, 0.1 V per count. | firmware trace |
| IR 10 | Igrid_L1 | Grid current, L1 | RMS current in L1 of the grid port, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 11 | Igrid_L2 | Grid current, L2 | RMS current in L2 of the grid port, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 12 | Iload_L1 | Non-backup load current, L1 | RMS current in L1 of the non-backup load port, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 13 | Iload_L2 | Non-backup load current, L2 | RMS current in L2 of the non-backup load port, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 14 | Igen_L1 | Generator current, L1 | RMS current in L1 of the generator port, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 15 | Igen_L2 | Generator current, L2 | RMS current in L2 of the generator port, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 16 | Iups_L1 | Backup load current, L1 | RMS current in L1 of the backup load (UPS) port, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 17 | Iups_L2 | Backup load current, L2 | RMS current in L2 of the backup load (UPS) port, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 18 | Iport1_L1 | Smart port 1 current, L1 | RMS current in L1 of smart port 1, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 19 | Iport1_L2 | Smart port 1 current, L2 | RMS current in L2 of smart port 1, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 20 | Iport2_L1 | Smart port 2 current, L1 | RMS current in L1 of smart port 2, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 21 | Iport2_L2 | Smart port 2 current, L2 | RMS current in L2 of smart port 2, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 22 | Iport3_L1 | Smart port 3 current, L1 | RMS current in L1 of smart port 3, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 23 | Iport3_L2 | Smart port 3 current, L2 | RMS current in L2 of smart port 3, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 24 | Iport4_L1 | Smart port 4 current, L1 | RMS current in L1 of smart port 4, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |
| IR 25 | Iport4_L2 | Smart port 4 current, L2 | RMS current in L2 of smart port 4, 0.1 A per count. Never negative: it doesn't show the direction. | firmware trace |

## Behavior

- **Order:** the three L1-L2 voltages come first in the order grid, **UPS, generator**, and the leg voltages follow in the same
  order. The currents go grid, load, **generator, UPS**, then ports 1-4.
- **"Load" is the non-backup load port and "UPS" the backup one.** They are separate outputs, so house load is the sum of both.
- **Currents have no sign.** Take the direction from the power registers ([GB-IR026_041](GB-IR026_041-powers.md)).
- **There is no cut-off for small values,** unlike the powers. A port can show a small current while its power reads 0.
- **Smart ports have no voltage registers.** They hang on the UPS bus, and their power is worked out with the UPS voltage (IR 6/7).

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis, plus readings from other owners' units where a basis says so ([live-report rule](provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)). Addresses are IAAB-16's.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| IR 1 | Vgrid | V | 0.1 | 1 | no | high | read-only |
| IR 2 | Vups | V | 0.1 | 1 | no | high | read-only |
| IR 3 | Vgen | V | 0.1 | 1 | no | high | read-only |
| IR 4 | Vgrid_L1 | V | 0.1 | 1 | no | high | read-only |
| IR 5 | Vgrid_L2 | V | 0.1 | 1 | no | high | read-only |
| IR 6 | Vups_L1 | V | 0.1 | 1 | no | high | read-only |
| IR 7 | Vups_L2 | V | 0.1 | 1 | no | high | read-only |
| IR 8 | Vgen_L1 | V | 0.1 | 1 | no | medium | read-only |
| IR 9 | Vgen_L2 | V | 0.1 | 1 | no | medium | read-only |
| IR 10 | Igrid_L1 | A | 0.1 | 1 | no | medium | read-only |
| IR 11 | Igrid_L2 | A | 0.1 | 1 | no | medium | read-only |
| IR 12 | Iload_L1 | A | 0.1 | 1 | no | medium | read-only |
| IR 13 | Iload_L2 | A | 0.1 | 1 | no | medium | read-only |
| IR 14 | Igen_L1 | A | 0.1 | 1 | no | medium | read-only |
| IR 15 | Igen_L2 | A | 0.1 | 1 | no | medium | read-only |
| IR 16 | Iups_L1 | A | 0.1 | 1 | no | high | read-only |
| IR 17 | Iups_L2 | A | 0.1 | 1 | no | high | read-only |
| IR 18 | Iport1_L1 | A | 0.1 | 1 | no | high | read-only |
| IR 19 | Iport1_L2 | A | 0.1 | 1 | no | high | read-only |
| IR 20 | Iport2_L1 | A | 0.1 | 1 | no | medium | read-only |
| IR 21 | Iport2_L2 | A | 0.1 | 1 | no | medium | read-only |
| IR 22 | Iport3_L1 | A | 0.1 | 1 | no | medium | read-only |
| IR 23 | Iport3_L2 | A | 0.1 | 1 | no | medium | read-only |
| IR 24 | Iport4_L1 | A | 0.1 | 1 | no | medium | read-only |
| IR 25 | Iport4_L2 | A | 0.1 | 1 | no | medium | read-only |

- **Served from:** 25 unsigned words at `0x2000B6BA`-`0x2000B6EA`, raw. The order in RAM matches the registers except that IR 2 is
  `0x2000B6BE` and IR 3 is `0x2000B6BC`. IAAB-13: `0x20008082`-`0x200080B2`, with the same swap.
- **Each value** is an RMS, `sqrt(sum of squares / samples)`, times a calibration factor / 1024. The factors are words at
  `0x2000A548`-`0x2000A578`, 0.90 to 1.20, one per register: [HR 4097-4121](GB-HR4097_4509-calibration-service.md) for IR 1-25.
- **Measured by this CPU.** The GridBOSS has no separate DSP. The ARM's own ADC samples feed every value here.

### Why these ratings

| field | basis |
|---|---|
| IR 1, IR 2, IR 3 | **high:** the Monitor Center page in manual v2.0.8 p.60 shows the grid, generator and backup-load voltage ([Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12)) |
| IR 4-7, IR 16-19 | **high:** firmware trace, and on a real IAAB-1600 each followed the site's value for the same field ([below](#live-readings); [live-report rule](provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)) |
| IR 8-15, IR 20-25 | **medium:** firmware trace, and the manual's over-current limits for the currents. The live readings don't settle these ([why](#live-readings)) |
| which port (currents) | proven against the manual: the over-current check reads the eight pairs and raises its fault bits in the order of the manual's E004-E011 (below) |
| which source (voltages) | proven by the power products: each voltage is multiplied by a current already identified |
| 0.1 A | proven: the over-current limits come out at the manual's figures (one exception, below) |
| 0.1 V | firmware trace: V × I × 0.1 gives power in 0.1 W only if V is in 0.1 V |
| L1 and L2 | the two legs are proven to be different and paired correctly. Which is printed L1 is inferred from the register order and the community map |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 1, IR 4-5 | GridBOSS manual v1.1.6 §8 (PDF p.52) | `Grid` | the Monitor Center shows the grid port's AC voltage |
| IR 12-13, IR 16-17 | same page | `Load Ports` | backup and non-backup load are shown separately |
| IR 10-25 | manual §10.2 (PDF pp.62-63) | `E004` … `E011` | an over-current fault for each of the eight ports, with its limit |
| IR 1-9 | community map (`pylxpweb` 0.9.40) | `gridRmsVolt`, `upsRmsVolt`, `genRmsVolt`, `gridL1RmsVolt` … `genL2RmsVolt` | same order, 0.1 V |
| IR 10-25 | community map | `gridL1RmsCurr`, `loadL1RmsCurr`, `genL1RmsCurr`, `upsL1RmsCurr` …, then the smart ports | same order, 0.1 A |

### Monitor Center

- **Manual v2.0.8 §10 (p.60)** describes the main page and pictures it: `Grid` with W, Vac and Hz; `Generator` with W, Vac and Hz; `Backup Load` with W for each leg, V and Hz. IR 1, 2 and 3 went from medium to high.
- The figure's voltages (about 240 V) are L1-L2.

### Live readings

[pylxpweb live report](https://github.com/joyfulhouse/pylxpweb/blob/f634bdfde672148efedb9ddfd77592e66db04430/docs/registers/live/REPORT.md), IAAB-1600, 16 uploads. "Unique" means that no other local reading fitted as well.

| IR | site field | range seen | different values | matched | verdict |
|---|---|---|---|---|---|
| 4, 5 | grid L1, L2 voltage | 122.1-123.3 V | 8, 7 | 16 of 16, unique | high |
| 6, 7 | backup L1, L2 voltage | 121.6-122.6 V | 8, 7 | 16 of 16, unique | high |
| 16, 17 | backup L1, L2 current | 11.2-27.6 A | 12, 13 | 16 and 15 of 16, unique | high |
| 18, 19 | smart port 1 L1, L2 current | 1.3-2.6 A | 2, 2 | 16 of 16, unique | high |
| 8, 9, 12-15 | generator voltage and current, load current | 0.6-1.8, idle inputs | 1 or 2 | 16 of 16, but others fit too | no change |
| 10, 11 | grid current | 9-12 A locally | — | the site always shows 0 | no change |
| 20-25 | smart ports 2-4 current | — | — | not read locally | no change |

- ⚠️ **The site's grid current is always 0**, while the register follows the leg power. Don't check IR 10 and 11 against the site.
- **IR 1 and 2** matched too, with 10 and 8 different values. They were high already.

### From ADC to register

1. **Sampler `0x0802E6DC`** takes 14 ADC results from `0x2000B0AC`, subtracts the midpoint 1919 and scales each to 0.1 V or 0.1 A.
   Three are the L1-L2 voltages. The other 11 are switched between L1 and L2 on alternate passes (flag `0x2000B76E`), so the legs share a
   channel. It adds up the squares and the V × I products.
2. **`0x08036A60`** turns the sums into the RMS words and the powers. IAAB-13: `0x08036814`.
3. **The serializer `0x08021CE0`** copies the words out.

**Emulation (IAAB-16):** moving one ADC input at a time moved exactly one sum per pass, and on alternate passes the other leg's. On both images,
25 different RMS values fed in as sums came out in IR 1-25 in the order above, unchanged at a factor of 1.0.

### Which current is which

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

### Conflicts

- **Smart port 2's limit** is 80 A in the firmware and 88 A in the manual
  ([docs/31 Q39](../../31-factory-quirks.md#q39--gridboss-smart-port-2-trips-at-80-a-not-88-a)). It doesn't affect the register's meaning.
- The community map's own summary calls IR 18-25 unused; its field list has them as the smart-port currents. The firmware agrees
  with the field list.

## Test coverage

- **None.** The checks above ran in throwaway scripts on the private images. We have no GridBOSS firmware of our own to test.

## History

- [docs/62](../../62-gridboss-iaab.md) first gave these the community map's names, untraced.
- 2026-12: IR 1-3 went from medium to high; medium was first called the ceiling.
- 2026-12: IR 4-7 and 16-19 went from medium to high on another owner's live readings.
