# GridBOSS: service, calibration and leftovers

> **Dongle Modbus** (GridBOSS only). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): GridBOSS HR 4106-4107.

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 17 | ServiceFlag | Service flag | When set at boot it turns off an abnormal-voltage check and doubles the energy-save limit. The name is ours. Read from a copy taken at boot, so a write shows after a restart. | firmware trace |
| HR 18 | FactoryTest | Factory test mode | Nonzero puts the unit in a factory test that drives the relays from HR 170. Lost at a restart. Never write it. | firmware trace |
| HR 19 b0-7 | DeviceType | Device type | Always 50 on this device. | firmware trace |
| HR 19 b8-15 | BrandCode | Brand or region code | Twice the code written to HR 19. Code 1 changes a set of defaults. Written as the whole register: 1 reads back 0x0232. From 16 up a write is refused. | firmware trace |
| HR 98 | LeftoverWord98 | Leftover word 98 | Reads 0 and stores nothing but 0. The name is ours. | black-box test |
| HR 111 | HistoryDays | Send stored history (command) | Days of stored records to send again, 1-90. Goes back to 0 by itself. | firmware trace |
| HR 117 | LeftoverWord117 | Leftover word 117 | Reads 0 and stores nothing but 0. The name is ours. | black-box test |
| HR 122 | LeftoverWord122 | Leftover word 122 | Stored and read back; nothing uses it. The name is ours. | black-box test |
| HR 123 | RegionFlags | Region and service flags | Bit 0 says 60 Hz, bit 1 marks two of the grid standards, bit 2 keeps HR 17 across a restart. Writes have no effect. | firmware trace |
| HR 4097-4121 | CalibVI | Voltage and current calibration | The gain behind IR 1-25: HR 4096 + n is IR n. Reads as gain × 1024. Reads 922-1229. ⚠️ A write is a reference reading, not a gain, and is refused if the gain would leave 0.90-1.20. | black-box test |
| HR 4122-4137 | CalibPower | Power calibration | The gain behind each power, L1 then L2: grid, non-backup load, generator, backup load, smart ports 1-4. Same encoding. Reads 922-1229. ⚠️ A write is a reference reading, not a gain, and is refused if the gain would leave 0.90-1.20. | black-box test |
| HR 4500 | ManualOutputs | Manual output control | While 1, the generator control stops and HR 4501-4509 can be written. 0 after a restart. | black-box test |
| HR 4501 | GridRelay | Grid relay | Reads the relay's output pin. Writing 0 or 1 asks for open or closed. Refused unless HR 4500 is set. | black-box test |
| HR 4502 | GenRelay | Generator relay | As GridRelay, for the generator relay. Refused unless HR 4500 is set. | black-box test |
| HR 4503-4506 | PortRelay | Smart port relays (ports 1-4) | As GridRelay, one register per port. Refused unless HR 4500 is set. | black-box test |
| HR 4507 | RestartManual | Save and restart (command) | Writing 1 does what HR 320 does. Reads 0. Refused unless HR 4500 is set. | black-box test |
| HR 4508 | GenStartOutput | Generator start output | The output the generator control switches (GPIOE pin 1). Refused unless HR 4500 is set. Probably the Dry 1 contacts. | black-box test |
| HR 4509 | OutputD6 | Unknown output | GPIOD pin 6. Not decoded. Refused unless HR 4500 is set. Nothing drives it outside the manual and factory modes. Perhaps the Dry 2 contacts. | black-box test |

<!-- End of the generated part. -->

## Behavior

### HR 17-19 — service flag, factory test, device type

The Modbus PDF reserves HR 17-19 on the inverters. On a GridBOSS, only the device type in HR 19 is worth reading.

- **Read HR 19 & 0xFF:** 50 means GridBOSS. HR 7-8 = `IAAB` ([identity](identity.md)) says the same.
- ⚠️ **Never write HR 18.** Test mode takes the relays away from the normal control, and sets the source from HR 170.
- **HR 19 reads back differently from what you write:** writing 1 reads `0x0232`, which is 50 + 512 × 1. Writes of 16 and up are refused.
- **HR 17 shows a write only after a restart.** The register reads a copy taken at boot.

### HR 98, 111, 117, 122 and 123 — numbers no inverter file names

These sit in the settings block the GridBOSS shares with the inverters. No file of ours or the Modbus PDF gives them a field, so they are listed here.

- **HR 111:** while it is not 0, a task steps through the stored records and stops after HR 111 × 288 of them, a day's worth at one every 5 minutes. A new write is ignored until it has
  finished. That the records are sent to the dongle is inferred.
- **HR 123** is set by other registers: bit 0 by the grid standard, bit 2 by [HR 17](#hr-17-19--service-flag-factory-test-device-type).

### HR 4097-4137 and 4500-4509 — calibration and manual outputs

⚠️ **Don't write any of these.** The first block changes the unit's measurements for good, and the second switches its relays by hand.

- **Calibration writes take the true reading.** Put a known 240.0 V on the grid port, write 2400 to HR 4097, and the unit works out the new gain from what it measures. The write is refused if the
  gain would leave 0.90-1.20.
- **HR 11 bit 2** sets every gain back to 1.0 ([commands](commands.md#gridboss)).
- ⚠️ **HR 4113 reads the gain of IR 16**, not of IR 17. Its write goes to the right place ([Q45](../../../31-factory-quirks.md#q45--gridboss-hr-4113-reads-the-wrong-gain)).
- **HR 4501-4506 are the six relay states one per register**, which is easier to read than IR 578 and 579. Like those, they show the command and not a contact.
- **HR 18** (factory test) opens the writes to HR 4501-4506, 4508 and 4509 as well, but not HR 4507.

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 17 | ServiceFlag | bool | 1 | 0 | no | low | Modbus 0-1 (0) |
| HR 18 | FactoryTest | enum | 1 | 0 | no | low | Modbus 0-10 (0) |
| HR 19 b0-7 | DeviceType | code | 1 | 0 | no | medium | read-only (50) |
| HR 19 b8-15 | BrandCode | code | 0.5 | 0 | no | low | Modbus 0-15 (0) |
| HR 98 | LeftoverWord98 | — | — | — | no | n/a (inherited) | read-only (0) |
| HR 111 | HistoryDays | days | 1 | 0 | no | low | Modbus 0-90 (0) |
| HR 117 | LeftoverWord117 | — | — | — | no | n/a (inherited) | Modbus 0-99 (-50) |
| HR 122 | LeftoverWord122 | — | — | — | no | n/a (inherited) | Modbus 0-65535 (0) |
| HR 123 | RegionFlags | bits | 1 | 0 | no | low | Modbus 0-1 (0) |
| HR 4097-4121 | CalibVI | — | — | — | no | low | (1024) |
| HR 4122-4137 | CalibPower | — | — | — | no | low | (1024) |
| HR 4500 | ManualOutputs | bool | 1 | 0 | no | low | Modbus 0-1 (0) |
| HR 4501 | GridRelay | bool | 1 | 0 | no | low | Modbus 0-1 |
| HR 4502 | GenRelay | bool | 1 | 0 | no | low | Modbus 0-1 |
| HR 4503-4506 | PortRelay | bool | 1 | 0 | no | low | Modbus 0-1 |
| HR 4507 | RestartManual | — | — | — | no | low | write-only command |
| HR 4508 | GenStartOutput | bool | 1 | 0 | no | low | Modbus 0-1 |
| HR 4509 | OutputD6 | bool | 1 | 0 | no | low | Modbus 0-1 |

<!-- End of the generated part. -->

### HR 17-19 — service flag, factory test, device type

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

#### Where each register lives

| reg | reads | write goes to |
|---|---|---|
| HR 17 | `0x2000B76A` | `0x2000A47E` bit 2, saved |
| HR 18 | `0x2000B76B` | the same byte, not saved |
| HR 19 | constant 50, plus `0x2000A535` × 512 | `0x2000A535`; no save was requested |

#### Why these ratings

| field | basis |
|---|---|
| DeviceType | **medium:** a constant in both images. No GridBOSS document gives the number |
| HR 17, FactoryTest, BrandCode | **low:** firmware only; the names are ours |

### HR 98, 111, 117, 122 and 123 — numbers no inverter file names

#### Why these ratings (HR 98, 111, 117, 122 and 123)

| field | basis |
|---|---|
| HR 111 | **low:** read from the code (`0x0801DEF4`, `0x0801E836`); no document names it |
| HR 123 | **low:** read from the code; bit 1's meaning isn't decoded |
| HR 98, 117, 122 | **n/a (inherited):** no code acts on them ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)) |

### HR 4097-4137 and 4500-4509 — calibration and manual outputs

- **Gains** are words at `0x2000A548`-`0x2000A598`. HR 4500 is the runtime byte `0x2000B77A`, so it is 0 after a restart.

#### Why these ratings (HR 4097-4137 and 4500-4509)

| field | basis |
|---|---|
| all | **low:** the behaviour is clear from emulation, but no document mentions these registers, not even the community map. HR 4097-4137 could go no higher without one |

## Evidence

### HR 17-19 — service flag, factory test, device type

- **Writes and readback** were run on both images with the same result.
- **HR 17:** read by `0x0802E588` (skips the check behind the flag at `0x2000B796`) and by the energy routine `0x08032214` (1200 passes instead of 600, though that save
  never happens, [Q40](../../../31-factory-quirks.md#q40--gridboss-never-makes-its-periodic-energy-save)). The boot copy is made in `0x0801BA64`; read, not run.
- **HR 18:** the source choice in test mode was run ([gridboss-status](gridboss-status.md#source-selection)).
- **HR 19:** the code is used by the defaults routine `0x0801A8CC`. That it is a brand or region is inferred.

### HR 98, 111, 117, 122 and 123 — numbers no inverter file names

- **Writes:** about 660 values were written to each, one at a time, with every changed byte of RAM recorded.
- **HR 111:** the byte is `0x2000B7CA`. `0x0801E044` multiplies it by `0x120` and compares a record counter with the product.
- **HR 123:** byte `0x2000A47E`. `0x0801AA60` writes bit 0, start-up (`0x0801BDE0`) bit 1; start-up also copies bit 2 to HR 17's runtime flag.

### HR 4097-4137 and 4500-4509 — calibration and manual outputs

- **Calibration, write side:** with every reading seeded at 240.0 and every gain at 1024, writing 2500 to each of the 41 registers moved exactly one gain, to 1066, and each time a different one. On HR 4097,
  2160 to 2811 were among the accepted values and 2150 was refused.
- **Calibration, use:** `0x08036A60` multiplies each reading by its gain and divides by 1024. The powers' order there is grid, load, generator, UPS, ports 1-4, each L1 then L2.
- **HR 4500-4509:** each was written with HR 4500 at 0, at 1, and with HR 18 at 1. The write sets one bit of `0x2000B558` (grid bit 4, generator bit 5, ports bits 0-3), which `0x080279C0` acts on, or
  drives the pin directly.
- **HR 4501-4506 as reads:** the serializer (`0x08021BF4` on) tests GPIOE's output register for pins 11, 13, 8, 7, 15 and 14, the relay pins of [IR 578 and 579](gridboss-status.md#relay-outputs).
  An earlier scan looked only at RAM reads and missed these registers.
- **HR 4508** is the pin that the generator control raises to start and lowers to stop, seen in [its run](gridboss-smart-ports.md#how-the-firmware-uses-it-hr-224-322).
- **IAAB-13** was not run for HR 4500-4509.

## Test coverage

### HR 17-19 — service flag, factory test, device type

- **None.** The checks above ran in throwaway scripts on the private images. We have no GridBOSS firmware of our own to test.

### HR 98, 111, 117, 122 and 123 — numbers no inverter file names

- **None.** The checks above ran in throwaway scripts on the private images. We have no GridBOSS firmware of our own to test.

### HR 4097-4137 and 4500-4509 — calibration and manual outputs

- **None.** The checks above ran in throwaway scripts on the private images. We have no GridBOSS firmware of our own to test.

## History

### HR 17-19 — service flag, factory test, device type

- [docs/62](../../../62-gridboss-iaab.md) first described HR 19 as the device type only.

### HR 98, 111, 117, 122 and 123 — numbers no inverter file names

- 2026-12: first version.

### HR 4097-4137 and 4500-4509 — calibration and manual outputs

- 2026-12: first version.
