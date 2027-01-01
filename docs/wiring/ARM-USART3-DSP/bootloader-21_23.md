# Bootloader `0x21` / `0x22` / `0x23` — ARM → DSP firmware update

> **ARM→DSP**, a *separate* framing on this wire (not type-1 blocks). A distinct RX
> state machine handles it. See the [index](fields.md).

The firmware-update path to the DSP is three function codes, handled by the DSP's
sector-0 **bootloader** `FUN_00080aa8` (not the application comms task):

| func | role |
|---|---|
| `0x21` | **session start / erase** — `"EDSN"`-tagged |
| `0x22` | **program block** — write a flash page of new firmware |
| `0x23` | **verify / commit** |

- The DSP bootloader accepts **exactly these three** and **ACKs each**
  (`FUN_000810C5`); frame lengths match the ARM's extended table exactly.
- On the ARM side these are driven by a **separate RX state machine**
  `FUN_0801bbe0` (addr + func ∈ `{0x21,0x22,0x23}`) — distinct from the type-1
  config/telemetry state machine `FUN_0801bb0e`.
- **When it starts the application (`CEAA-xx09`):** only if the words at `0x90000` and `0x9FFF8` are both `0xAA` (check before the jump at
  `0x810A7` to `0x90008`). Otherwise it stays in the bootloader, polling SCI-B. ✅ Both are in the vendor's file, the second in its last block, so an
  interrupted update stays in the bootloader and can be sent again. *Corrected 2026-12: this said the second word is blank in the image. That was our
  converter, `dsp_hex2bin.py`, which put the last 126 words of `xx09` in the wrong place.*
- **Endianness note:** the bootloader path uses *little*-endian readers
  (`FUN_000810E6`/`FUN_000810D7`) — unlike the big-endian config path on the same
  wire. Don't mix the readers.
- **An update, frame by frame** ✅ emulated, the bootloaders in `xx03` to `xx08`, each taking the next version. [The whole way from the dongle](../../43-firmware-update-bootloader.md)
  ([`accept_upgrade_factory_only.py`](../../../tests/accept_upgrade_factory_only.py)). Every frame starts `00 func`, 10 bytes of serial number, and ends with
  the CRC. Numbers have the low byte first, flash words the high byte first.

  | func | after the serial number | what it does |
  |---|---|---|
  | `0x21` | `EDSN`, number of blocks (2 bytes), checksum (4) | erases the whole App bank, `0x90000`-`0x9FFFF` |
  | `0x22` | block number (2), `02`, length + 4 (2), word address (4), data (up to `0x180` words) | writes 8 words at a time. Blocks for the bootloader's own area are acknowledged but not written |
  | `0x23` | `02`, number of blocks, checksum | ends the update. The bootloader sets GPIO20 and waits in a loop, presumably for a reset |

  The byte after the serial number in the reply is 1 for done, 0 for refused. A frame with a wrong CRC isn't written. **The data as a whole isn't checked:**
  [Q137](../../31-factory-quirks.md).
- **6000XP** ✅ the same frames, with `CDSN` and the App at `0x3E8000`-`0x3F5FFF`. What differs is in [docs/43](../../43-firmware-update-bootloader.md#the-same-on-the-6000xp-2026-12).
- The ARM also **gateways MPPT firmware updates** through to the DSP along this
  path — see [`MPPT-USART1`](../MPPT-USART1-DSP.md).

Background: [`docs/05`](../../05-dsp-link.md) (link id + bootloader identification),
[`docs/wiring/ARM-USART3`](README.md).
