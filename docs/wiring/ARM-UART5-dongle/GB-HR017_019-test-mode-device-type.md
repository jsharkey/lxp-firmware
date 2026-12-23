# HR 17-19 on a GridBOSS — service flag, factory test, device type

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`), **GridBOSS only**. Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all GridBOSS fields](fields-gridboss.md)

The Modbus PDF reserves HR 17-19 on the inverters. On a GridBOSS, only the device type in HR 19 is worth reading.

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 17 | ServiceFlag | Service flag | When set at boot it turns off an abnormal-voltage check and doubles the energy-save limit. The name is ours. Read from a copy taken at boot, so a write shows after a restart. | firmware trace |
| HR 18 | FactoryTest | Factory test mode | Nonzero puts the unit in a factory test that drives the relays from HR 170. Lost at a restart. Never write it. | firmware trace |
| HR 19 b0-7 | DeviceType | Device type | Always 50 on this device. | firmware trace |
| HR 19 b8-15 | BrandCode | Brand or region code | Twice the code written to HR 19. Code 1 changes a set of defaults. Written as the whole register: 1 reads back 0x0232. From 16 up a write is refused. | firmware trace |

## Behavior

- **Read HR 19 & 0xFF:** 50 means GridBOSS. HR 7-8 = `IAAB` ([HR007_008](HR007_008-FW-code.md)) says the same.
- ⚠️ **Never write HR 18.** Test mode takes the relays away from the normal control, and sets the source from HR 170.
- **HR 19 reads back differently from what you write:** writing 1 reads `0x0232`, which is 50 + 512 × 1. Writes of 16 and up are refused.
- **HR 17 shows a write only after a restart.** The register reads a copy taken at boot.

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 17 | ServiceFlag | bool | 1 | 0 | no | low | Modbus 0-1 (0) |
| HR 18 | FactoryTest | enum | 1 | 0 | no | low | Modbus 0-10 (0) |
| HR 19 b0-7 | DeviceType | code | 1 | 0 | no | medium | read-only (50) |
| HR 19 b8-15 | BrandCode | code | 0.5 | 0 | no | low | Modbus 0-15 (0) |

### Where each register lives

| reg | reads | write goes to |
|---|---|---|
| HR 17 | `0x2000B76A` | `0x2000A47E` bit 2, saved |
| HR 18 | `0x2000B76B` | the same byte, not saved |
| HR 19 | constant 50, plus `0x2000A535` × 512 | `0x2000A535`; no save was requested |

### Why these ratings

| field | basis |
|---|---|
| DeviceType | **medium:** a constant in both images. No GridBOSS document gives the number |
| HR 17, FactoryTest, BrandCode | **low:** firmware only; the names are ours |

## Evidence

- **Writes and readback** were run on both images with the same result.
- **HR 17:** read by `0x0802E588` (skips the check behind the flag at `0x2000B796`) and by the energy routine `0x08032214` (1200 passes instead of 600, though that save
  never happens, [Q40](../../31-factory-quirks.md#q40--gridboss-never-makes-its-periodic-energy-save)). The boot copy is made in `0x0801BA64`; read, not run.
- **HR 18:** the source choice in test mode was run ([GB-IR120_130](GB-IR120_130-status-frequency.md#source-selection)).
- **HR 19:** the code is used by the defaults routine `0x0801A8CC`. That it is a brand or region is inferred.

## Test coverage

- **None.** The checks above ran in throwaway scripts on the private images. We have no GridBOSS firmware of our own to test.

## History

- [docs/62](../../62-gridboss-iaab.md) first described HR 19 as the device type only.
