# HR 98, 111, 117, 122 and 123 on a GridBOSS — numbers no inverter file names

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`), **GridBOSS only**. Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all GridBOSS fields](fields-gridboss.md)

These sit in the settings block the GridBOSS shares with the inverters. No file of ours or the Modbus PDF gives them a field, so they are listed here.

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 98 | LeftoverWord98 | Leftover word 98 | Reads 0 and stores nothing but 0. The name is ours. | black-box test |
| HR 111 | HistoryDays | Send stored history (command) | Days of stored records to send again, 1-90. Goes back to 0 by itself. | firmware trace |
| HR 117 | LeftoverWord117 | Leftover word 117 | Reads 0 and stores nothing but 0. The name is ours. | black-box test |
| HR 122 | LeftoverWord122 | Leftover word 122 | Stored and read back; nothing uses it. The name is ours. | black-box test |
| HR 123 | RegionFlags | Region and service flags | Bit 0 says 60 Hz, bit 1 marks two of the grid standards, bit 2 keeps HR 17 across a restart. Writes have no effect. | firmware trace |

## Behavior

- **HR 111:** while it is not 0, a task steps through the stored records and stops after HR 111 × 288 of them, a day's worth at one every 5 minutes. A new write is ignored until it has
  finished. That the records are sent to the dongle is inferred.
- **HR 123** is set by other registers: bit 0 by the grid standard, bit 2 by [HR 17](GB-HR017_019-test-mode-device-type.md).

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 98 | LeftoverWord98 | — | — | — | no | n/a (inherited) | (0) |
| HR 111 | HistoryDays | days | 1 | 0 | no | low | Modbus 0-90 (0) |
| HR 117 | LeftoverWord117 | — | — | — | no | n/a (inherited) | (0) |
| HR 122 | LeftoverWord122 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 123 | RegionFlags | bits | 1 | 0 | no | low | any value; not stored (1) |

### Why these ratings

| field | basis |
|---|---|
| HR 111 | **low:** read from the code (`0x0801DEF4`, `0x0801E836`); no document names it |
| HR 123 | **low:** read from the code; bit 1's meaning isn't decoded |
| HR 98, 117, 122 | **n/a (inherited):** no code acts on them ([how this was checked](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)) |

## Evidence

- **Writes:** about 660 values were written to each, one at a time, with every changed byte of RAM recorded.
- **HR 111:** the byte is `0x2000B7CA`. `0x0801E044` multiplies it by `0x120` and compares a record counter with the product.
- **HR 123:** byte `0x2000A47E`. `0x0801AA60` writes bit 0, start-up (`0x0801BDE0`) bit 1; start-up also copies bit 2 to HR 17's runtime flag.

## Test coverage

- **None.** The checks above ran in throwaway scripts on the private images. We have no GridBOSS firmware of our own to test.

## History

- 2026-12: first version.
