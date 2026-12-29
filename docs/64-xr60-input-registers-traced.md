# 64 — XR 60: the input registers that were still open, traced

[docs/61](61-xr60-dsp-emulator.md) ended with a list of input registers nobody had traced on the XR 60. This note works through it, and
through the auto-test, running time and parallel registers. Per-register facts and ratings live in the
[per-register files](wiring/ARM-UART5-dongle/registers.md), which are authoritative.

✅ = shown by running the firmware (`FCAA-07xx` ARM, `FCAA-xx09` DSP), 📖 = read from the code only. **No real XR 60 was observed**, and the
limits of the emulators in docs/61 apply here too.

## Readings ✅

| register | what it is |
|---|---|
| IR 23 | output frequency. On grid it follows IR 15, or IR 122 while the generator is the source. Off grid it is the **setting** (HR 91), not a measurement |
| IR 25 | off-grid apparent power: output voltage × current, or the sum of the two legs on split phase. 0 on grid |
| IR 131, 132 | apparent power per leg, off grid and split phase only |
| IR 66 | a temperature, like IR 64, 65 and 108. The fan starts when any of the four reaches 75.0 °C. Which part it measures is open |
| IR 69-70 | seconds, in every state tried, standby and fault included. The 12000XP's counts only while running |
| IR 121, 122 | generator voltage and frequency. Both read 0 without a signal there, separately from the grid's IR 12 and 15 |
| IR 113 | bits 0-1: 2 if HR 112 is 2, otherwise 1. Bits 2-3: this unit's leg, which sets the output angle to 0, 240 or 120°. Bits 8-15: units in the system |

A single unit reads 1 in IR 113 bits 0-1, the same as a master, so check bits 8-15 too.

## The generator port ✅

Its power is one signed value, split over three registers:

| register | shows | condition |
|---|---|---|
| IR 123 | power in | always |
| IR 153 | power in | AC couple on (HR 179 bit 11) and above about 135 W |
| IR 232 | power out | always, even with smart load off |

IR 77 bits 2 and 4 copy the AC-couple and smart-load settings. Bits 1 and 3 say that more than about 135 W is flowing that way. Bit 1 also
needs a flag that was set by hand here. Nothing in this App ever sets it, so bit 1 is always 0 on 0x07; on 0x06 and from 0x08 it works ([docs/69](69-registers-by-firmware.md)).

⚠️ **Don't add IR 123 and IR 153:** with AC couple on they show the same power.

**IR 233-235 (AC-coupled energy) stay at 0:** neither the energy counters nor any DSP record moves them, and nothing in the image was found
to write them.

## Auto-test, IR 71-75 ✅

HR 98 = 1 starts it, and is refused unless the unit is on grid. The test then runs only for grid types 8 and 18, or with one of two internal
flags set (📖). The whole run was emulated, with the grid trip and the measured time supplied by the test:

- **Steps and status codes** are the Modbus PDF's: eight steps, and status 1 testing, 2 failed, 3 voltage passed, 4 frequency passed, 5 done.
- **IR 72** starts at the step's trip limit and moves toward the grid value, and **IR 74** is the grid value at the trip.
- **IR 73 counts 10 ms**, not the PDF's 1 ms. It is the trip-time setting copied raw. **IR 75** is in ms.

## Codes and counters

These have no name in any XR 60 document, so they stay low.

| register | what it is |
|---|---|
| IR 21 | ✅ four 4-bit codes, for DSP states `0x04`, `0x0c`, `0x10` and `0x14`: why the unit last left each one. 1 = stop ordered, 2 = fault, 3 = over-current or parallel stop, 7 or 8 = grid lost. It is not the PDF's S-phase voltage |
| IR 147 | ✅ always 0: the DSP writes a constant |
| IR 210 | 📖 always 0: nothing writes it |
| IR 174 | 📖 how often the ARM gave up sending its settings to the DSP, after 8 tries without a match |
| IR 149 | 📖 battery firmware update results for five device types |
| IR 150, 152 | 📖 DSP start-up flags, and an event counter |
| IR 78 | 📖 hardware version straps |
| IR 79 | 📖 number of battery groups on CAN |
| IR 114 | 📖 load power, or the system total shared out equally when units run in parallel |

A debug view (✅, switched on by the byte `0x2000eb9f`) makes IR 64-67 and 174-185 show other values. No Modbus write is known to turn it on.

## Still open

- Which part IR 64, 65, 66 and 108 each measure.
- The bits of IR 6, 68, 76, 77 (5 and up), 80, 105 and 150, and the event behind IR 152.
- The remaining codes of IR 21 and 22.
- Names for IR 140, 141 and 170-173, which only other models' documents give.

## Reproduce

    python3 tools/xr60_trace.py inputs       # about 1 s
    python3 tools/xr60_behave.py status      # about 7 s, needs the DSP emulator (docs/61)
