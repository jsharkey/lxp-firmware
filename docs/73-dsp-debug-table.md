# docs/73 — IR 600-899: the DSP's debug array, and HR 600

What the 12000XP and 6000XP serve at `IR 600-899`, a register that clears the exit reasons, and two older questions: `IR 154-169` and the grid codes in the DSP.
Short version: [event-history](wiring/ARM-UART5-dongle/topics/event-history.md), which names each register, with its unit and bits. lxp-esphome can take them from
[registers.json](wiring/ARM-UART5-dongle/generated/registers.json).

- **It isn't a waveform or a recording,** and no fault, setting or command starts it. The DSP keeps a small array of its own state words and sends it, five words
  per frame, over and over. An earlier note guessed at a waveform buffer.
- **12000XP:** only IR 600-699 ever get data, and about 40 of those words have a source. **6000XP:** only IR 600-604.
- **The useful part is IR 600-603:** the bits behind the last stop.
- **HR 600 = 1 clears the DSP's exit reasons.** Don't offer it for writing: it removes diagnostic data, and no vendor document names it.
- **Images:** 12000XP App 0x07 and DSP 0x09, 6000XP App 0x12 and DSP 0x12. *Emulated* = the image's code ran; *static* = read. No real unit was tried.

## Findings

"Array", "copy" and "meaning" are separate claims. The transport (array word n = IR 600+n) is `emulated` end to end. Where a row
says "copy emulated", a marker in the source variable landed in that word. The meaning in plain words is `static` unless noted.

| Model | Register (bits) | What it holds | Unit | Proof | Image + functions | Versions |
|---|---|---|---|---|---|---|
| 12000XP | IR 600-699 | DSP array words 0-99, one to one | - | emulated: DSP builder -> ARM parser -> Modbus read | DSP 0x92110 (tag 5), 0x968b3; ARM 0x08025ab8 | DSP 09, App 07 |
| 12000XP | IR 700-899 | nothing: the DSP always sends page 0 | - | emulated (22 tag-5 frames, more than one full cycle); page constant static | same | same |
| 6000XP | IR 600-603 | DSP array words 0-3 | - | emulated | DSP 0x3eeab6, 0x3ef3b4; ARM 0x0801fec4 | DSP 12, App 12 |
| 6000XP | IR 604 | always 255: the frame carries 5 words but the array has 4, so this is the first entry of an unrelated lookup table | - | transport emulated; value and "no writer" static | DSP 0x9bde, start value at 0x3e8669 | same |
| 6000XP | IR 605-899 | nothing | - | emulated | same | same |
| both | IR 600-603 | what made the inverter last leave a running state: four bytes, one per register, low byte first. Which word it is depends on the exit reason's top digit: 2 = DSP fault bits, 3 = hardware trip bits (first two registers only, the other two keep old values), 4 = fault bits sent by the ARM | bits | emulated, all three cases | 12k 0x9478a (leaving on-grid 0x10/0x11), 0x94b6d (leaving off-grid 0x40/0x80); 6k 0x3efbc3 (off-grid only) | same |
| 12000XP | IR 604 | faults since the DSP started | count | static | 0x9a5e7 | DSP 09 |
| 12000XP | IR 628/629 | inverter AC power, low/high word, signed 32-bit, same variable as IR 528 | 0.1 W | copy emulated, meaning static | 0x93f1d | DSP 09 |
| 12000XP | IR 630/631 | battery power, low/high, before the dead-band of IR 529 | 0.1 W | copy emulated, meaning static | 0x93f1d | DSP 09 |
| 12000XP | IR 632, 633 | limits of the grid current: 632 the most drawn from the AC side (negative), 633 the most fed into it. 0 unless on grid | 0.1 A peak | static | 0x9897f | DSP 09 |
| 12000XP | IR 634-636 | battery current setpoint (0 unless on grid), its upper and its lower limit; positive is discharge | 0.01 A on the battery-side bus, x 6 for the battery | 635/636 copy emulated; 634 and meanings static | 0x99687 | DSP 09 |
| 12000XP | IR 640-642 | protection flags: off-grid output, lockouts, temperature ([bits](#evidence)) | bits | copy emulated, meaning static | 0x9752b | DSP 09 |
| 12000XP | IR 645, 646 | PV1, PV2 voltage setpoint of the PV tracker | 0.1 V | static (the marker run took another branch) | 0x97eab | DSP 09 |
| 12000XP | IR 647-670 | control words, listed [below](#evidence) | mixed | copy emulated, meaning static | 0x97eab, every 20 ms | DSP 09 |
| 12000XP | IR 605-627, 637-639, 643, 644, 671-699 | 0: no writer found | - | static | - | DSP 09 |
| both | HR 600 (write 0-1) | 1 makes the ARM repeat a "clear" byte to the DSP; the DSP then zeroes both exit reasons on every such frame, until 0 is written. IR 600-603 aren't cleared | - | emulated end to end: Modbus write (2 is refused), the ARM builds settings block 3, the DSP parses it and clears both. That it repeats until 0 is written: static | ARM 0x0801f438 / 0x08036524 (write), 0x08026830 / 0x08020a50 (sent); DSP 0x92f59 / 0x3ee572 | App 07 + DSP 09; App 12 + DSP 12 |
| both | IR 154-169 | always 0 unless the saved settings block already holds something else | - | [below](#evidence) | 12k RAM 0x2000cda0, 0x2000cdb0; 6k 0x200068f0, 0x20006900 | App 07, App 12 |
| 12000XP | HR 0 b0-4 | in the DSP only 8 and 16 differ from the rest: they switch on a wait before going on grid. All other codes 0-31 act alike | - | emulated (all 32 codes) + static (the only place that tests these bits) | DSP 0x9b2f5 | DSP 09 |
| 12000XP | HR 23, 24 | nothing in the DSP: the two wait times (0xae0b, low and high byte) have no writer and no start value, so the wait is 0 | s in the DSP | wait of 1 call at time 0 and 1500 calls at 30 s emulated; "no writer" static | DSP 0x9b2f5 | DSP 09 |
| 18kPV, XR 60 | - | no such facility found | - | static search, negative | [below](#evidence) | 1B/1C, 2A/2B; 07/09 |

**Timing.** 12000XP: the frame task is posted every 50 ticks (`emulated`: ticks 50, 100, 150); a tick is 1 ms (`static`,
timer 2 set to 1000 us at 120 MHz, 0x9e3af). There are 16 tags in rotation (`emulated`), so tag 5 comes every 0.8 s and the whole
100-word array takes 16 s. **Values in one read can be up to 16 s apart, so 32-bit pairs that cross a 5-word frame may not match**
(628/629 are in one frame, 630/631 in the next).
6000XP: task period 70 ticks (`static`, 0x3f505c), 14 tags (`emulated`), so about 1 s if its tick is 1 ms (`static`).
Some events insert an extra tag, so a round can take a little longer. Nothing is sent before the DSP has finished starting.

## Evidence

**DSP array.** 12000XP 0xafc0, 100 words; position 0xb212, page 0xb213. 6000XP 0x9bda, 4 words. The page is forced to 0 in code and no
parser path from the ARM writes the position, the page or the source addresses, hence no control over Modbus (`static`).
Only a DSP restart clears the array (`static`).

**IR 647-670** (12000XP; source variable -> register; copies `emulated`, meanings `static`): 647 ac92 PV status, as IR 523. 648 ac93 PV
over-limit bits (b0/b1 PV1/PV2 power, b2/b3 PV1/PV2 current). 649 afae converter stages running. 650/651 add4/add5 converter enable and
status. 652 ac56 bus voltage setpoint, 0.1 V. 653 acbb: 654 plus 10.0 V, capped. 654 ade2 bus reference for PV. 655 ac58 lowest bus voltage
needed. 656 ade5 PV input mode (1 PV1 only, 2 PV2 only, 3 separate, 4 parallel). 657 b22a flags. 658 b2c0 = IR 14.
659/660 b426/b427 = IR 534/533. 661/662 add2/add3 = IR 91/90 (both pairs corrected 2026-12-29: the DSP sends the high word first, `0x92146`-`0x92157` and `0x923e0`-`0x923f1`). 663 ade0 command bits from the ARM. 664 b413 status. 665 b300 = IR 535.
666 ae02 = IR 94. 667 aa3c = IR 6. 668 adc0 flags (b5 waiting to go on grid, b6 wait over, b7 has been on grid).
669 ae75 battery current-loop reference, 0.01 A on the battery-side bus. 670 aeca current amplitude wanted on the grid, 0.1 A peak, output of the bus voltage loops (corrected 2026-12-30: this said current limit).

**Units of the limits** (12000XP; static, read 2027-01-02 in C source that compiles to the factory's DSP code). IR 632 and 633 are power divided by voltage times 14, about
10 x the square root of 2, so they are peak amps in 0.1 A: 860 means 86.0 A peak, or 61 A RMS. They are doubled while one AC leg alone is connected. The loop that gives IR 670 is held between
these two, so it has the same unit. The battery-side bus has 6 times the battery voltage, so 833 in IR 634-636 or 669 is 8.33 A there and 50 A at the battery.

**Earlier DSP versions** (12000XP, same source, static). 0x03 sends 50 words, 0x04 and newer 100. Only IR 600-603 have values up to 0x05; 0x06 adds the fault count in IR 604, and 0x09 all the rest.

**Bits of the flag words** (12000XP DSP `0x09`; static, from the code that sets and tests them, 2026-12-30):

| IR | bits |
|---|---|
| 640 | b0 off-grid load over 150 %; b1 over 110 %; b3 over the limit of power class 4, 5 or 7 (115, 118 or 128 %); b4 output voltage too low; b5 main bus too low for the output; b6 battery discharge over its limit; b7 output voltage too high; b8 short seen, b9 confirmed; b10 load over 105 % now (W028); b12 load connection wrong (E020), but its condition can't come true in 0x09; b14 reverse power (E013), no setter found in 0x09; b15 halves of the main bus more than 100.0 V apart. b2 is always cleared |
| 641 | lockouts of the off-grid output: b0 overload; b1 voltage too high (W029); b2 short (E012) |
| 642 | b0, b1 first / second temperature sensor too cold; b2, b3 warning (W013); b4, b5 stop (E025); b6 the two sensors disagree |
| 648 | b0, b1 PV1 / PV2 over the power limit; b2, b3 over the current limit |
| 649 | b0 battery converter wanted; b1 PV soft start; b2 waking the battery from AC wanted, b3 running; b4 insulation test needed; b5 no setter |
| 650 | b0 PV allowed; b2, b3 PV1 / PV2 soft start; b5, b6 PV1 / PV2 run; b8, b9 PV1 / PV2 tracking on; b11 battery converter on; b12 PV regulating; b13 start delay running, b14 over |
| 651 | b0 insulation test passed; b1 failed |
| 657 | b0 inverter on; b3, b4, b5 inverter / battery / balance loop ran in this interrupt; b6 no fault, power stages may run; b7, b8, b9 PV1 / PV2 / PV3 on |
| 664 | command bits of all parallel units, ORed (b0, b2, b4, b5) |
| 667 (= IR 6) | b0 bus converter current; b1 bus or half-bus voltage; b2 second bus reading; b3 battery over 63.0 V; b4, b5 PWM hardware trips; b6 battery under 38.0 V; b7, b8 PV1 / PV2 current, over 100 trips |
| 668 | b0 offset samples taken; b1 grid-loss check on; b2 stop the inverter at the next zero crossing; b5 waiting to go on grid, b6 wait over, b7 has been on grid; b11, b12, b13 grid phase order: detection started, known, in use; b14 copy of HR 17 b0 |

**Tag-5 header** (12000XP; from frame offset and the ARM's store, `static` mapping with `tools/tag49_map.py`):
| Frame byte | Value | Register |
|---|---|---|
| 0x15-0x16 | exit reason 1 | IR 582 (12000XP). On the 6000XP it is stored, but not served |
| 0x17 | next state | not served |
| 0x18 | next state, as shared with parallel units | IR 21 low byte |
| 0x19 | number of the parallel CAN message | IR 124 high byte |
| 0x1a | adc1 low byte | IR 532 |
| 0x1b | small status bits | IR 22 low four bits |
| 0x1c | aeb4 | not served |
| then | page, start, count, words | IR 600-899 |

Exit reason 2 comes in tag 4 (IR 22, upper 12 bits). Other first digits of the exit reason (1, 5-f) are other conditions and leave
IR 600-603 alone. On the 6000XP, exit reason 1 has no detail bytes.

**IR 154-169: no writer, now with a stronger search.**
- `static`: every load of the block's base address in both images was followed, with all offsets and derived pointers. The only stores
  that reach these 32 bytes are the defaults routine (12k 0x0801319a, 6k 0x080151f8: fills with 0) and the two loaders that copy the
  whole 256-byte block back from flash (12k 0x08016652, 0x0801d144; 6k 0x0801c52a, 0x080335c6). No other pointer into the range exists.
  The two 6000XP hits at 0x08015496 and 0x080154aa are that fill, not a new writer.
- `emulated`, with a write watch on the 32 bytes: boot, 60 random DSP frames (tags 0-19), and function-06 writes of 7 values
  to HR 0-259, 600-610, 0x1000-0x108f and 0x1398 (2912 writes; 140 registers accepted one on the 12000XP, 136 on the 6000XP).
  Only HR 11 (restore defaults) wrote there, with 0.
- So a nonzero value could only come from a flash block written by other firmware. HMI and USB paths are covered by the static search only.

**Grid codes.** The DSP tests HR 0 b0-4 in one place, 0x9b2f5. With 30 s set by hand, codes 8 and 16 waited 1500 calls (20 ms steps)
and the other 30 codes none. The parser never stores the times (0xae0b), the DSP's defaults don't set them, and no start-up
record covering them was found. After start-up they are 0 if the start-up clears RAM, which I didn't check.
What codes 6-16 set on the **ARM** side wasn't looked at.

**18kPV and XR 60.** Searched in the decompiled code: the ARM images have no store indexed by page x 100 + start, and the DSP images have no
array of words sent in slices next to the exit-reason bytes (arm18k1B, arm18k2A, armxr07, dsp18k1C, dsp18k2B, dspxr09). Our notes
already say that IR 600-899 give an exception there. The DSPs do have the same exit-reason codes (first digit 2, 3, 4, set next to the
same kind of state change), but where or whether the detail bytes go wasn't traced. This is a pattern search, not proof of absence.

### Open
- The rest of the exit-reason codes.
- App versions of both models, and 6000XP DSP versions, other than those named.
- HR 600 on real hardware.
- What fills IR 582 on the 6000XP.


### Rerun

    DSP_PROJECT=<Ghidra project>/CEAA-xx09 python3 tools/dsp_table600.py 12k      # and 6k with CCAA-xx12

The IR 154-169 write watch and the grid-code runs were one-off scripts and aren't in the tool.
