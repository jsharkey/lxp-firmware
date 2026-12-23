# HR 20 on a GridBOSS — SmartPortMode

> **Dongle Modbus**, holding register (func `0x03`/`0x06`), **GridBOSS only**. Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all GridBOSS fields](fields-gridboss.md)

⚠️ **On an inverter HR 20 is the PV input mode** ([HR020](HR020-PVInputModel.md)), and IR 131 is an EPS apparent power
([IR127_138](IR127_138-EPS-split-phase.md)). Check the device type before you read or write either. HR 2002 is the same
setting at a number with no other known meaning.

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 20 b0-1 | SmartPort1Mode | Smart port 1 mode | What smart port 1 is used for. Changing it switches off the port's enable. 0 = unused; 1 = smart load; 2 = AC couple. No code handles a 3, though a write takes it. | firmware trace |
| HR 20 b2-3 | SmartPort2Mode | Smart port 2 mode | As SmartPort1Mode, for smart port 2. 0 = unused; 1 = smart load; 2 = AC couple. | firmware trace |
| HR 20 b4-5 | SmartPort3Mode | Smart port 3 mode | As SmartPort1Mode, for smart port 3. 0 = unused; 1 = smart load; 2 = AC couple. | firmware trace |
| HR 20 b6-7 | SmartPort4Mode | Smart port 4 mode | As SmartPort1Mode, for smart port 4. 0 = unused; 1 = smart load; 2 = AC couple. | firmware trace |
| HR 2002 | SmartPortMode_alias | Smart port modes (second address) | The same byte as HR 20, read and write. | black-box test |
| IR 131 | SmartPortMode_input | Smart port modes (read-only copy) | The same byte as HR 20, served as an input register. | black-box test |

## Behavior

- **One byte, two bits per port**, port 1 lowest: `mode = (HR20 >> (2 * (port - 1))) & 3`.

  | value | mode | power it counts | enable bit it needs |
  |---|---|---|---|
  | 0 | unused | none | none |
  | 1 | smart load | positive (out to the load) | [HR 229](GB-HR224_322-smart-ports.md) bit `port - 1` |
  | 2 | AC couple | negative (in from the inverter) | HR 229 bit `port + 7` |
  | 3 | not offered; no code handles it | none | none |

- **To change one port,** read HR 20, replace that port's two bits and write the whole byte back.
- ⚠️ **Set the mode first, then the enable.** A write to HR 20 clears any HR 229 enable bit that doesn't fit the new mode and
  never sets one. Switching to AC couple and back leaves the port disabled. An HR 229 write for the wrong mode is
  accepted, but the bit stays 0 ([docs/31 Q38](../../31-factory-quirks.md#q38--gridboss-hr-229-accepts-a-port-enable-it-then-drops)).

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 20 b0-1 | SmartPort1Mode | enum | 1 | 0 | no | high | manual 0-2; Modbus 0-3 (0) |
| HR 20 b2-3 | SmartPort2Mode | enum | 1 | 0 | no | high | manual 0-2; Modbus 0-3 (0) |
| HR 20 b4-5 | SmartPort3Mode | enum | 1 | 0 | no | high | manual 0-2; Modbus 0-3 (0) |
| HR 20 b6-7 | SmartPort4Mode | enum | 1 | 0 | no | high | manual 0-2; Modbus 0-3 (0) |
| HR 2002 | SmartPortMode_alias | bits | 1 | 0 | no | high | — |
| IR 131 | SmartPortMode_input | bits | 1 | 0 | no | high | read-only |

- **Served from:** byte `0x2000A59A` (settings struct `+0x1B2`), raw. IAAB-13: `0x20007062`, the same offset.
- **Writes:** 0-255 accepted, 256 and up refused. HR 2002 behaves the same.
- **Default:** 0, every port unused, set at `0x0801C768`. The manual gives the same default.
- **Side-effects:** the HR 229 clearing above, plus two bits set in the save mask
  ([HR 322](GB-HR224_322-smart-ports.md#how-the-firmware-uses-it)).

### Why these ratings

| field | basis |
|---|---|
| all | **high:** the firmware trace, plus the setting in the manual's own Monitor Center chapter ([Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12); [what was raised](#monitor-center)). Very high is out of reach without a screen or a vendor Modbus document |
| layout | proven: the firmware picks out bits 0-1, 2-3, 4-5 and 6-7 and treats them as four ports |
| values 0, 1, 2 | the manual lists the three modes in this order but gives no codes. The firmware agrees with 1 = smart load and 2 = AC couple by the direction of the power it counts (inferred: positive is out). The community map gives the same codes |
| port numbers | inferred: the firmware's ports 0-3 are taken as the printed 1-4. The community map says the same. Not checked against the terminals |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 20 SmartPort1Mode-SmartPort4Mode | GridBOSS manual v1.1.6 §8.1 (PDF pp.53-56) | `Smart Port Mode` | `Unused` \| `Smart Load` \| `AC Couple`, set for each of ports 1-4 from the Monitor Center; default `Unused` |
|  | community map (`pylxpweb` 0.9.40) | `BIT_MIDBOX_SP_MODE_1` … `_4` | two bits per port, port 1 lowest; 0 off, 1 smart load, 2 AC couple |
| HR 2002, IR 131 | others | — | silent |

### Monitor Center

- **GridBOSS manual v2.0.8 §10.1** (p.61; v1.1.6 §8.1) has `Smart Port Mode`, with `Unused`, `Smart Load` and `AC Couple`, for each port. HR 20 and its two copies went from medium to high.
- The manual gives no codes. Those come from the firmware.

### How the firmware uses it

A static scan finds 103 instructions that read or write the byte in IAAB-16 and 107 in IAAB-13. None of those readers compares
a port's value with 3.

| function | what it does with a port's mode |
|---|---|
| `0x0803A404` | loops over four ports: 1 calls `0x08033D60`, 2 calls `0x08034A74`, anything else clears the port's bits in `0x2000B524` |
| `0x08033D60` | the smart-load controller; reads the smart-load thresholds (from HR 230) |
| `0x08034A74` | the AC-couple controller; reads the AC-couple thresholds (from HR 242) |
| `0x08032214` | energy counters: mode 1 adds the port's power to one total, mode 2 to another |
| `0x080279C0` | relay timing, a branch each for modes 1 and 2 |
| `0x08038FB8` | sets a flag if any AC-couple port's GPIOE output is on (pins 8, 7, 15, 14 for ports 1-4) |

**Energy check (IAAB-16).** `0x08032214` was called with one port's L1 and L2 power seeded at +20000 or -20000 each, for every
port and mode:

| mode | +20000 | -20000 |
|---|---|---|
| 0, 3 | nothing | nothing |
| 1 | first total +40000 | nothing |
| 2 | nothing | second total +40000 |

### HR 229, as far as HR 20 shows it

HR 229 itself is in [GB-HR224_322](GB-HR224_322-smart-ports.md). Bits 0-3 enable the smart loads of ports 1-4 and bits 8-11 the AC
couples. From a fresh boot, on both images:

| all ports in mode | HR 229 after writing `0x0F0F` |
|---|---|
| 0 or 3 | `0x0000` |
| 1 | `0x000F` |
| 2 | `0x0F00` |

### Conflicts

- None. A capture from a real unit with different modes on its ports would settle the port numbering.

## Test coverage

- **None.** The checks above ran in throwaway scripts on the private images. We have no GridBOSS firmware of our own to test.

## History

- [docs/62](../../62-gridboss-iaab.md) first listed the bits as untraced.
- 2026-12: medium to high. This file first called medium the ceiling, which overlooked the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12).
