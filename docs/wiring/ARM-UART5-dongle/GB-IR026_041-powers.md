# IR 26-41 on a GridBOSS — powers

> **Dongle Modbus**, input registers (func `0x04`, read-only), **GridBOSS only**. Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all GridBOSS fields](fields-gridboss.md)

⚠️ **On an inverter these numbers are something else:** export and import power ([IR026_027](IR026_027-Ptogrid_Ptouser.md)), energy
counters ([IR028_059](IR028_059-energy-counters.md)) and bus voltages ([IR038_039](IR038_039-Vbus1_Vbus2.md)). IR 26 and 27 are the
easiest to mix up: on an inverter they are export and import, here they are the two legs of one signed value.

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 26 | Pgrid_L1 | Grid power, L1 | Active power of L1 at the grid port, signed: positive is import (from the grid), negative is export. Under 80 W it reads 0. | firmware trace |
| IR 27 | Pgrid_L2 | Grid power, L2 | Active power of L2 at the grid port, signed: positive is import (from the grid), negative is export. Under 80 W it reads 0. | firmware trace |
| IR 28 | Pload_L1 | Non-backup load power, L1 | Active power of L1 at the non-backup load port. Never negative. Under 80 W it reads 0. | firmware trace |
| IR 29 | Pload_L2 | Non-backup load power, L2 | Active power of L2 at the non-backup load port. Never negative. Under 80 W it reads 0. | firmware trace |
| IR 30 | Pgen_L1 | Generator power, L1 | Active power of L1 at the generator port. Never negative; 0 while the generator relay is open. Under 80 W it reads 0. | firmware trace |
| IR 31 | Pgen_L2 | Generator power, L2 | Active power of L2 at the generator port. Never negative; 0 while the generator relay is open. Under 80 W it reads 0. | firmware trace |
| IR 32 | Pups_L1 | Backup load power, L1 | Active power of L1 at the backup load (UPS) port. Never negative. Under 80 W it reads 0. | firmware trace |
| IR 33 | Pups_L2 | Backup load power, L2 | Active power of L2 at the backup load (UPS) port. Never negative. Under 80 W it reads 0. | firmware trace |
| IR 34 | Pport1_L1 | Smart port 1 power, L1 | Active power of L1 at smart port 1, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |
| IR 35 | Pport1_L2 | Smart port 1 power, L2 | Active power of L2 at smart port 1, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |
| IR 36 | Pport2_L1 | Smart port 2 power, L1 | Active power of L1 at smart port 2, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |
| IR 37 | Pport2_L2 | Smart port 2 power, L2 | Active power of L2 at smart port 2, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |
| IR 38 | Pport3_L1 | Smart port 3 power, L1 | Active power of L1 at smart port 3, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |
| IR 39 | Pport3_L2 | Smart port 3 power, L2 | Active power of L2 at smart port 3, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |
| IR 40 | Pport4_L1 | Smart port 4 power, L1 | Active power of L1 at smart port 4, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |
| IR 41 | Pport4_L2 | Smart port 4 power, L2 | Active power of L2 at smart port 4, signed by its mode: a smart load reads 0 or positive (out of the unit), an AC couple 0 or negative (into it). Under 80 W it reads 0. | firmware trace |

## Behavior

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
  | a smart port | its relay is open, or its [HR 20](GB-HR020-SmartPortMode.md) mode is 0 or 3 |

- **A 0 on a smart port can hide a wrong mode.** Power flowing against the configured mode isn't reported. The current registers
  (IR 18-25) still show it.
- **The value is an average** of 25 passes of a 20 ms task, so it updates twice a second
  ([how we know](GB-IR042_119-energy.md#why-these-ratings)).

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis, plus readings from other owners' units where a basis says so ([live-report rule](provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)). Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| IR 26 | Pgrid_L1 | W | 1 (signed) | 0 | no | high | read-only |
| IR 27 | Pgrid_L2 | W | 1 (signed) | 0 | no | high | read-only |
| IR 28 | Pload_L1 | W | 1 (signed) | 0 | no | high | read-only |
| IR 29 | Pload_L2 | W | 1 (signed) | 0 | no | high | read-only |
| IR 30 | Pgen_L1 | W | 1 (signed) | 0 | no | high | read-only |
| IR 31 | Pgen_L2 | W | 1 (signed) | 0 | no | high | read-only |
| IR 32 | Pups_L1 | W | 1 (signed) | 0 | no | high | read-only |
| IR 33 | Pups_L2 | W | 1 (signed) | 0 | no | high | read-only |
| IR 34 | Pport1_L1 | W | 1 (signed) | 0 | no | medium | read-only |
| IR 35 | Pport1_L2 | W | 1 (signed) | 0 | no | medium | read-only |
| IR 36 | Pport2_L1 | W | 1 (signed) | 0 | no | medium | read-only |
| IR 37 | Pport2_L2 | W | 1 (signed) | 0 | no | medium | read-only |
| IR 38 | Pport3_L1 | W | 1 (signed) | 0 | no | medium | read-only |
| IR 39 | Pport3_L2 | W | 1 (signed) | 0 | no | medium | read-only |
| IR 40 | Pport4_L1 | W | 1 (signed) | 0 | no | medium | read-only |
| IR 41 | Pport4_L2 | W | 1 (signed) | 0 | no | medium | read-only |

- **Served from:** signed 32-bit words in 0.1 W, divided by 10. L1 is `0x2000B4D8`-`0x2000B4F4` and L2 `0x2000B4F8`-`0x2000B514`, each in the order grid, load,
  generator, UPS, ports 1-4. IAAB-13: `0x20007EA8` and `0x20007EC8`.
- **Calibrated** by 16 factors at `0x2000A57A`-`0x2000A598`, / 1024, like the voltages and currents. They are [HR 4122-4137](GB-HR4097_4509-calibration-service.md), in the order of IR 26-41 by port but L1, L2 within each.

### Why these ratings

| field | basis |
|---|---|
| IR 26-33 | **high:** the Monitor Center page in manual v2.0.8 p.60 shows the watts of the grid, the generator, the backup load by leg and the non-backup load ([Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12)). For all but the backup load the page shows both legs together |
| IR 34-41 | **medium:** the page has smart-port information by port, but its figure shows only unused ports, so no power reading is documented |
| which port | proven: each power is the product of a current identified by its over-current fault ([GB-IR001_025](GB-IR001_025-voltages-currents.md#which-current-is-which)) and its own voltage |
| 1 W | firmware trace: 0.1 V × 0.1 A × 0.1 is 0.1 W, and the serializer divides by 10 |
| grid sign | **positive is import.** The energy routine (`0x08032214`), run with 3600 W and then -3600 W per leg, counts only in IR 48 and then only in IR 46. And on a real IAAB-1600 the site showed IR 46 as energy to the grid and IR 48 as energy from it ([live readings](GB-IR042_119-energy.md#live-readings); [live-report rule](provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)). The relay logic agrees: with the grid relay open the firmware keeps positive values only |
| smart-port sign | inferred: the firmware keeps positive for a smart load and negative for an AC couple |
| L1 and L2 | as for the voltages: the pairing is proven, the printed label is inferred |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 26-27 | GridBOSS manual v1.1.6 §8 (PDF p.52) | `Grid` | the Monitor Center shows the grid port's watts |
| IR 28-29, IR 32-33 | same page | `Load Ports` | backup and non-backup load output |
| IR 30-31, IR 34-41 | same page | `Generator`, `Smart Ports` | generator information; smart-port information by port, 1-4 left to right |
| IR 28-29 | manual (PDF p.27) | `NON-BACKUP LOADS PORT` | passes grid power straight through, with no relay |
| IR 26-41 | community map (`pylxpweb` 0.9.40) | `gridL1ActivePower`, `loadL1ActivePower` … | same order, W, signed; grid positive is import |

### Monitor Center

- **Manual v2.0.8 §10 (p.60)**: `Grid` W, `Generator` W, `Backup Load` as `EPS L1N` and `EPS L2N` W, `Non-backup Load` W. IR 26-33 went from medium to high.

### How each power is made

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

The [energy counters](GB-IR042_119-energy.md) read the averages from **before** the cut-off. They add L1 and L2 together and skip a total under
100 W, so 70 W on each leg is counted as energy while these registers show 0.

### Emulation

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

### Conflicts

- None.

## Test coverage

- **None.** The checks above ran in throwaway scripts on the private images. We have no GridBOSS firmware of our own to test.

## History

- [docs/62](../../62-gridboss-iaab.md) first gave these the community map's names, untraced.
- 2026-12: IR 26-33 went from medium to high; medium was first called the ceiling.
- 2026-12: the grid sign, first called inferred, is settled by the site's labels for the two energy counters it feeds.
