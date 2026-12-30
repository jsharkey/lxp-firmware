# An EG4 battery's firmware, live on the 12000XP's CAN bus

The factory ARM (`ceaa-07xx_vE_260214`), DSP (`CEAA-xx09_vE_260113`) and a battery's BMS firmware, each booted from reset and run together
([`tools/dsp_link.py`](../tools/dsp_link.py) `battery`, [`tools/bms_sim.py`](../tools/bms_sim.py), tests: `make test-bms-link`).  Nothing here
was checked on a real unit.

Marks: ✅ seen in the emulator, 📖 read in the code only, 🟡 inferred.

## Which battery

`BATT_IN280-Z03T13`, built 2026-02-10.  It is four days older than the ARM image, it is the pack in the live capture of
[docs/34](34-multi-battery-can.md), and [docs/20](20-battery-bms-firmware.md) already describes its frames.  `AW280`, `LL100` and `LP100` are built
alike and should run too, not tried.  `WM314`, `LA100` and `EC100` start at `0x10000` and need other addresses.

## What happens

- **The frames match** ✅.  Voltage, current, SOC, SOH, cells, temperatures, cycles and limits set on the battery's measuring board come out right at
  IR 4, 5, 81-84, 95-104 and 106.  IR 81/82 rise slowly to the battery's limits.
- **The pack registers fill once a minute** ✅.  The ARM polls with `0x405` every 600 passes of a 100 ms task: the first poll came 61 s after the start.
  The battery answers with its seven `0x4xx` frames, and IR 5000-5026 read back as sent.  Until then they are 0.
- **The battery's discharge permit switches the output off grid** ✅.  When it clears `0x35C` bit 6, the DSP turns the output off 0.6 s after the
  frame, and on again by itself 1.4 s after the bit returns.  On grid the unit stays on grid.
- **A lost CAN cable ends off-grid operation after a minute** ✅.  Until 57 s nothing shows: the registers keep their last values.  By 61 s warning W000
  (IR 62 bit 0) is set, IR 95 bits 0-1 are 0 and off grid the output is off.  On grid the unit stays on grid, with the warning.  Plugged in again, both
  recover within 8 s.  Tried with lithium brand 1 (HR 0 bits 10-14); [other brands wait 60 or 70 s, or 10 s on RS485](wiring/ARM-UART5-dongle/generated/behavior.md).

## The battery's side

- **CAN is the block at `0x40070400`**, not `0x40021000` / `0x40021400`: those are USART3 and 4, and `0x4001D000` / `0x4001D400` USART1 and 2 ✅.
- **500 kbit/s** ✅: bit timing `0x20508`, 16 quanta, from the 8 MHz crystal.  8 MHz also gives a 200 MHz core and round baud rates on all four UARTs.
  The ARM's own setting is 500 kbit/s too, and the harness passes frames only while the two agree.
- **It sends six frames a second**, 11 ms apart: `0x359`, `0x351`, `0x355`, `0x356`, `0x35C`, `0x35E` ✅.  Only pack 1 (the address switches) talks to the inverter 📖.
- **`0x355` bytes 4-7 are the highest and lowest cell in mV, `0x359` bytes 5-6 the capacity in Ah** ✅.  So Q1 and Q2 in
  [docs/31](31-factory-quirks.md) aren't quirks with this battery.
- **The first start after an update resets once** ✅: a flag in flash at `0x7B040` is cleared, then the BMS restarts itself.

| UART | baud ✅ | other end |
|---|---|---|
| USART1 | 115200 | the other packs 🟡 |
| USART2 | 19200 | host or inverter RS485 🟡 |
| USART3 | 115200 | the board that measures the cells ✅ |
| USART4 | 9600 | front panel 🟡 |

### The measuring board

The BMS processor doesn't measure cells itself.  It asks a board on USART3, Modbus slave 1, for registers 0-46 (function 3, high byte first) once a
second, and gives up after five missed answers: SOC then reads 0 and the battery asks for a forced charge ✅.  We don't have that board's firmware, so `CellBoard` in
`bms_sim.py` plays it.  These are the registers it needs:

| register | meaning |
|---|---|
| 0 | pack voltage, 10 mV ✅ |
| 1 | current, 10 mA, positive charges ✅ |
| 2-17 | cells 1-16, mV ✅ |
| `0x14` | temperature for the current limits, °C 📖 |
| `0x15`, `0x25` | remaining charge in Ah, capacity in 0.1 Ah ✅ |
| `0x17`, `0x18`, `0x1E` | SOH %, SOC %, cycles ✅ |
| `0x1A`, `0x1B`, `0x1C` | warning ✅, protection ✅ and fault 📖 bits |
| `0x21`, `0x22` | four temperature sensors, a signed byte each, °C ✅ |
| `0x24` | number of cells 📖 |

The BMS works out the charge limit from SOC and temperature, 140 A at most 📖.  Bits of the protection word, as they reached the inverter ✅:

| bit | charging allowed | discharging allowed | IR 99 |
|---|---|---|---|
| 0, 1 | no | yes | 0 |
| 2, 3 | yes | no | 0 |
| 4 | no | yes | bit 8 |
| 5 | yes | no | bit 7 |
| 6 | no | no | 0 |
| 7, 9 | no | no | bit 3 |
| 8 | no | yes | bit 3 |
| 10 | yes | yes | bit 4 |
| 11 | yes | no | bit 4 |

Bits 0-3 and 6 stop the current without showing a fault in IR 99.

## Limits of the harness

- One pack.  The link between packs, the front panel and the host port have nothing on them.
- The battery's own bootloader isn't in the archive, so we start at the App.
- The switches that cut the current aren't modelled: a battery that forbids discharging still holds `dsp.battery`.
- CAN frames can arrive a few ms late, and the bus has no errors or arbitration.
