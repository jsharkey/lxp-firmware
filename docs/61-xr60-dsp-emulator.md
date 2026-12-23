# 61 — Running the XR 60's DSP: what its settings and readings do

[docs/60](60-xr60-dsp-and-per-pack.md) read the XR 60's DSP code. This note runs it, together with the ARM, and works out the safe
write order. Per-register facts live in the [per-register files](wiring/ARM-UART5-dongle/registers.md) and
[`write-order.md`](wiring/ARM-UART5-dongle/write-order.md), which are authoritative; this note has the method and the summary.

✅ = shown by running the firmware, 📖 = read from the code only, ❓ = inferred. **No real XR 60 was observed.**

## Method

1. A holding register is written over Modbus on the emulated ARM (`FCAA-07xx_M3_App_20260713`).
2. The ARM builds its own settings frames, and the DSP's own parser (`FCAA-xx09_DSP_260715`) reads them.
3. The readings are seeded in DSP RAM and one DSP routine is called, as often as needed.
4. For input registers, the DSP builds its telemetry frame and the ARM's parser and Modbus code turn it into registers.

The DSP side runs in Ghidra's p-code emulator. **Not emulated:** peripherals, interrupts, the fast control loops and the second core.
The order and rate of the routine calls is the test's, not the unit's. The rating was set to 18.0 kW, which is ❓ inferred from the
spec sheet.

Checks on the emulator: the DSP's own CRC routine gives the Modbus CRC, and its square root is exact. Three instructions in the
third-party C28x module were wrong and had to be fixed first ([docs/56](56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used)).

## Settings ✅

| setting | what it does |
|---|---|
| HR 23, 24 | seconds to wait before connecting: normally, and after a fault |
| HR 25-28 | the grid voltage and frequency window for connecting |
| HR 29-53 | three trip levels. Times are 10 ms per count at 50 Hz, counted in mains cycles; **0.1 s per count with HR 179 bit 5 set** |
| HR 54-58, 121 | the Q(V) curve (HR 59 = 6) |
| HR 59 | reactive mode: 0 unity, 1 fixed power factor (HR 62), 4 / 5 fixed reactive power of either sign (HR 61), 6 Q(V) |
| HR 60, 65 | active and discharge power limits, % |
| HR 63 | soft start, exactly ‰ of rating per minute; HR 21 bit 6 enables it |
| HR 116 | discharge starts at a grid import of this value less 50 W |
| HR 134, 136, 193 | frequency derating, with HR 21 bit 1. **The slope isn't % per Hz:** 40 gives about 67 % of rating per Hz |
| HR 181-184 | the Volt-Watt line, with HR 179 bit 4. HR 183 acts as a filter |
| HR 187, 189-191 | the Q(P) curve, with HR 121 and 54. HR 188 and 192 changed nothing |
| HR 21 bits 3, 5, 12-15 | ride-through, neutral detection, ISO test, GFCI, DCI, export |
| HR 21 bits 7, 10, 11 | allow AC charge, forced discharge and PV first inside their time windows (ARM only) |
| HR 110 bits 1, 2 | fast zero export; micro-grid (45.00-65.00 Hz window) |
| HR 110 bits 5-6 | CT ratio. Codes 1, 2, 3 scale as 3 : 2 : 1, which fits the manual's three ratios but not the Modbus PDF's list |

## Readings ✅

| register | tied to |
|---|---|
| IR 1-3 | the PV start voltage, HR 22 |
| IR 18 | off-grid voltage × current = the DSP's 0.1 VA figure, so 0.01 A |
| IR 19 | the power factor commanded with HR 62 |
| IR 20, 127, 128 | the output voltage setting HR 90; the legs against half of it |
| IR 38, 39 | the manual's bus sample fault: PV, or the second bus reading, more than 50.0 V above IR 38 |
| IR 64, 108 | the over-temperature fault, 0.1 °C in the DSP. Which sensor each is stays open |
| IR 129, 130 | the overload steps, half of those for the total |
| IR 140, 141 | **voltages, not arc-fault currents:** same factor as the grid voltage. The rows now use the 18kPV's `VgridL1N` / `VgridL2N` meaning, but as low names |

## Write order ✅

18 groups of coupled limits, plus one-sided checks and gates. Most have the 18kPV's shape with limits for a roughly 100 V battery.

⚠️ **Don't write HR 133 (cell counts).** The ARM recalculates HR 99 and HR 100 from HR 132, which reads 0 and can't be written. In the
emulator every accepted value left the charge voltage at 65436 and the cut-off at 0.

## Still open

- **Read, not run:** HR 20, 93-97, 114, 124, 186; HR 21 bits 0, 4, 8, 9; HR 110 bits 0, 3; HR 179 bits 0, 8.
- **No DSP reader found:** HR 21 bit 2, HR 110 bit 4, HR 179 bits 1-3 and 6. An indirect read could have been missed.
- **Not in any DSP settings frame, ARM use not traced:** HR 64, 120, 126-131, 135, 137, 185, 198, 207-212, 218, 219, 225, 227, 228, 253, 254.
- **Names with no XR 60 document:** most of HR 199-255, whatever the code shows.
- **Readings:** IR 21, 25, 66, 122, 131, 132, 147, 149, 150, 152, 153, 174, 210, 232-235.

## Reproduce

    python3 tools/xr60_behave.py             # all six groups, about 40 s on 4 cores
    python3 tools/xr60_dsp.py telemetry      # DSP variable -> IR
    python3 tools/xr60_dsp.py settings       # HR -> DSP variable
    python3 tools/hr_write_order.py --model xr scan

Setup: [`tools/dsp_emu.py`](../tools/dsp_emu.py) and [docs/56](56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used).
