# HR 4097-4137 and 4500-4509 on a GridBOSS — calibration and manual outputs

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`), **GridBOSS only**. Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all GridBOSS fields](fields-gridboss.md)

⚠️ **Don't write any of these.** The first block changes the unit's measurements for good, and the second switches its relays by hand.

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 4097-4121 | CalibVI | Voltage and current calibration | The gain behind IR 1-25: HR 4096 + n is IR n. Reads as gain × 1024. Reads 922-1229. ⚠️ A write is a reference reading, not a gain, and is refused if the gain would leave 0.90-1.20. | black-box test |
| HR 4122-4137 | CalibPower | Power calibration | The gain behind each power, L1 then L2: grid, non-backup load, generator, backup load, smart ports 1-4. Same encoding. Reads 922-1229. ⚠️ A write is a reference reading, not a gain, and is refused if the gain would leave 0.90-1.20. | black-box test |
| HR 4500 | ManualOutputs | Manual output control | While 1, the generator control stops and HR 4501-4509 can be written. 0 after a restart. | black-box test |
| HR 4501 | GridRelay | Grid relay | Reads the relay's output pin. Writing 0 or 1 asks for open or closed. Refused unless HR 4500 is set. | black-box test |
| HR 4502 | GenRelay | Generator relay | As GridRelay, for the generator relay. Refused unless HR 4500 is set. | black-box test |
| HR 4503-4506 | PortRelay | Smart port relays (ports 1-4) | As GridRelay, one register per port. Refused unless HR 4500 is set. | black-box test |
| HR 4507 | RestartManual | Save and restart (command) | Writing 1 does what HR 320 does. Reads 0. Refused unless HR 4500 is set. | black-box test |
| HR 4508 | GenStartOutput | Generator start output | The output the generator control switches (GPIOE pin 1). Refused unless HR 4500 is set. | black-box test |
| HR 4509 | OutputD6 | Unknown output | GPIOD pin 6. Not decoded. Refused unless HR 4500 is set. | black-box test |

## Behavior

- **Calibration writes take the true reading.** Put a known 240.0 V on the grid port, write 2400 to HR 4097, and the unit works out the new gain from what it measures. The write is refused if the
  gain would leave 0.90-1.20.
- **HR 11 bit 2** sets every gain back to 1.0 ([HR011](HR011-ResetSetting.md#gridboss)).
- ⚠️ **HR 4113 reads the gain of IR 16**, not of IR 17. Its write goes to the right place ([Q45](../../31-factory-quirks.md#q45--gridboss-hr-4113-reads-the-wrong-gain)).
- **HR 4501-4506 are the six relay states one per register**, which is easier to read than IR 578 and 579. Like those, they show the command and not a contact.
- **HR 18** (factory test) opens the writes to HR 4501-4506, 4508 and 4509 as well, but not HR 4507.

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 4097-4121 | CalibVI | — | — | — | no | low | (1024) |
| HR 4122-4137 | CalibPower | — | — | — | no | low | (1024) |
| HR 4500 | ManualOutputs | bool | 1 | 0 | no | low | Modbus 0-1 (0) |
| HR 4501 | GridRelay | bool | 1 | 0 | no | low | Modbus 0-1 |
| HR 4502 | GenRelay | bool | 1 | 0 | no | low | Modbus 0-1 |
| HR 4503-4506 | PortRelay | bool | 1 | 0 | no | low | Modbus 0-1 |
| HR 4507 | RestartManual | — | — | — | no | low | write-only command |
| HR 4508 | GenStartOutput | bool | 1 | 0 | no | low | Modbus 0-1 |
| HR 4509 | OutputD6 | bool | 1 | 0 | no | low | Modbus 0-1 |

- **Gains** are words at `0x2000A548`-`0x2000A598`. HR 4500 is the runtime byte `0x2000B77A`, so it is 0 after a restart.

### Why these ratings

| field | basis |
|---|---|
| all | **low:** the behaviour is clear from emulation, but no document mentions these registers, not even the community map. HR 4097-4137 could go no higher without one |

## Evidence

- **Calibration, write side:** with every reading seeded at 240.0 and every gain at 1024, writing 2500 to each of the 41 registers moved exactly one gain, to 1066, and each time a different one. On HR 4097,
  2160 to 2811 were among the accepted values and 2150 was refused.
- **Calibration, use:** `0x08036A60` multiplies each reading by its gain and divides by 1024. The powers' order there is grid, load, generator, UPS, ports 1-4, each L1 then L2.
- **HR 4500-4509:** each was written with HR 4500 at 0, at 1, and with HR 18 at 1. The write sets one bit of `0x2000B558` (grid bit 4, generator bit 5, ports bits 0-3), which `0x080279C0` acts on, or
  drives the pin directly.
- **HR 4501-4506 as reads:** the serializer (`0x08021BF4` on) tests GPIOE's output register for pins 11, 13, 8, 7, 15 and 14, the relay pins of [IR 578 and 579](GB-IR500_599-diagnostics.md#relay-outputs).
  An earlier scan looked only at RAM reads and missed these registers.
- **HR 4508** is the pin that the generator control raises to start and lowers to stop, seen in [its run](GB-HR224_322-smart-ports.md#how-the-firmware-uses-it).
- **IAAB-13** was not run for HR 4500-4509.

## Test coverage

- **None.** The checks above ran in throwaway scripts on the private images. We have no GridBOSS firmware of our own to test.

## History

- 2026-12: first version.
