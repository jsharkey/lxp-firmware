# An EG4 battery's firmware, live on the 12000XP's CAN bus

The factory ARM (`ceaa-07xx_vE_260214`), DSP (`CEAA-xx09_vE_260113`) and a battery's BMS firmware, each booted from reset and run together
([`tools/dsp_link.py`](../tools/dsp_link.py) `battery`, [`tools/bms_sim.py`](../tools/bms_sim.py), tests: `make test-bms-link` and, with two batteries, `make test-bms-packs`).  Nothing here
was checked on a real unit.

Marks: ✅ seen in the emulator, 📖 read in the code only, 🟡 inferred.

## Which battery

`BATT_IN280-Z03T13`, built 2026-02-10.  It is four days older than the ARM image, it is the pack in the live capture of
[docs/34](34-multi-battery-can.md), and [docs/20](20-battery-bms-firmware.md) already describes its frames.  `AW280`, `LL100`,
`SC100` and `LP100` run too ✅; [on its default protocol `LP100` ignores the rapid-shutdown message](87-test-benches.md#firmware-files).  `WM314`, `LA100` and `EC100` start
at `0x10000` and need other addresses.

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

## Two or more batteries

Each battery reads its address from six DIP switches at start-up (PA7 = 1, PA6 = 2 ... PA2 = 32); set it with `Bms(address=N)`, `Stack((1, 2))` or
`Link(bms=2)`.  `make test-bms-packs BATTERIES=3` [chooses how many](87-test-benches.md); 1, 2, 3 and 5 pass.  All ✅:

- **Address 1 is the master.**  Only it sends on CAN.  With no address 1 in the stack nothing is sent at all.
- **The packs talk over USART2, 19200 baud.**  Every 100 ms the master asks one address for 54 registers (function 3).  It tries 2 to 64 in turn, so the
  numbers may have gaps: 1 and 5 work.  After three missed answers a pack is dropped; it looks for new and lost ones every 19 s.
  That search takes 6 s, during which the inverter's sums hold the other packs' older readings.
- **The inverter sees the sum**: with 7 A and 5 A, IR 96 = 2 packs, IR 97 = 560 Ah and IR 98 = 12.0 A.  After a poll IR 5000-5026 hold pack 1 and 5030-5056 pack 2.
  IR 5002 is `0xC002` with two packs, as in the live capture.
- **With the cable between them unplugged** IR 96/97 went to 1 pack and 280 Ah after 3 to 12 s, with no warning, and back after at most 19 s.

## Rapid shutdown reaches the batteries

| step | message | time after the button (worst case) |
|---|---|---|
| ARM sets W006, DSP goes to standby | | 0.3 s |
| ARM to master, CAN | `0x300`: `01 00 00 00 00 00 00 00` | 1.2 s |
| master to all others, RS485, every 20 ms | `FF 06 FF FF 55 AA` + CRC | + 0.02 s |
| each battery to its measuring board | function 6, register `0xFFFF` = `0x55AA` | at most 0.1 s after `0x300` |

✅ with two batteries, on and off grid, in both set-ups: battery on its default "EG4/LUX" with inverter brand 1, and battery on "P07-LUX" with brand 6
(HR 0 bits 10-14).  The message is the same.  What the board does with the order isn't known, as we don't have its firmware; that it opens the battery's switches is 🟡.

- **A short press shuts down the inverter but can miss the batteries** ✅.  The ARM has one slot for the battery every 1.2 s and drops the message if the
  button is up by then.  0.4 s, pressed just after a slot, was too short.  Hold it 1.5 s or more.
- **Brand 10 never tells the batteries** ✅, although it reads the same frames.  Brands 0, 1, 6 and 19 do ✅.
- **A battery on "P02-GRW" ignores the message** ✅.  Presets other than 0, 1 and 6 weren't tried.
- **The second battery depends on the RS485 cable** ✅: without it only the first gets the order.
- **The batteries don't come back by themselves** ✅.  After release the inverter is on again in seconds, but the master goes on broadcasting and no
  longer asks for readings, and neither battery repeats the order on a second press.  A real battery has presumably switched itself off by then 🟡.
- HR 179 bit 14 = 1 stops all of it ✅.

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
| USART1 | 115200 | host port, Modbus-like, address `0x10` 🟡 |
| USART2 | 19200 | the other packs ✅ |
| USART3 | 115200 | the board that measures the cells ✅ |
| USART4 | 9600 | front panel 🟡; address `0x10`, function 6 chooses the CAN protocol ✅, used from the next start |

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

- Up to five packs tried on the inverter.  Two that talk at once on RS485 don't disturb each other.  The host port has nothing on it.
- A battery that was told to shut down keeps running, and `dsp.battery` stays: only the order is recorded (`Stack.shut_down`).
- The battery's own bootloader isn't in the archive, so we start at the App.
- The switches that cut the current aren't modelled: a battery that forbids discharging still holds `dsp.battery`.
- CAN frames can arrive a few ms late, and the bus has no errors or arbitration.
