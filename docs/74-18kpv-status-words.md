# docs/74 — The 18kPV's status and reason words, bit by bit

`IR 6`, `13`, `18`, `21-22`, `77`, `79`, `105`, `148`, `149` and `185`. For the XP models see [docs/71](71-xp-status-words.md), for the battery words
[docs/72](72-battery-status-words.md).

> ⚠️ **Three faults don't show in the fault registers.** On App 0x1B, bus short circuit (E014), hardware over-current (E022) and the GFCI module fault (W024) are taken
> out of IR 60-63 and shown in IR 6 bits 5, 1 and 0. With E014 or E022 alone, IR 0 reads 0 too, so the unit looks like it is in standby with no fault. Software that watches
> an 18kPV should read IR 6 as well. The App's own code was run for this ✅; App 0x2A has the same code 📖. No real unit was tried.

- **Images:** App 0x1B with DSP 0x1C (the 2024-06-19 build), and App 0x2A with DSP 0x2B where it says so.
- *Emulated* = the image's own routine was run. *Static* = read in the code. *Open* = not settled.
- "Passes" are calls of a routine. Their rate isn't proven, so they aren't given in seconds.

## Which word answers which question

| Question | Look at |
|---|---|
| Why did it stop? | IR 60-61. If that is 0 and the unit shows standby: IR 6 bits 1 and 5. Then the exit reasons, IR 21/22 |
| Why does it stay where it is, or not connect? | IR 6 high byte |
| Why won't the battery discharge or charge? | IR 13 (the last reason; it isn't cleared) |
| Why is the grid not accepted? | IR 148 high byte (App 0x20 and later) |

## Registers

| Model | Register (bits) | What it holds | Unit | Proof | Image + functions | Versions checked |
|---|---|---|---|---|---|---|
| 18kPV | IR 6 b0 | GFCI module fault (W024). The ARM moves it here, so it isn't in IR 62-63 | bit | emulated | 1B 08021b9c, 080218f0 | 1B; 2A static |
| 18kPV | IR 6 b1 | Hardware over-current (E022), moved out of IR 60-61. IR 0 shows 0 if it is the only fault. Fans go to 100 % | bit | emulated | 1B same, 080136f8 | 1B; 2A static |
| 18kPV | IR 6 b2-4 | A hardware trip input 1-3 shut the output off, only with DSP 0x09-0x10 ([docs/76](76-raising-confidence.md)) | bit | path emulated, meaning static | 1C 97164; 2A 08010bf8 | 1B/1C, 2A path |
| 18kPV | IR 6 b5 | Bus short circuit (E014), moved out of IR 60-61, IR 0 as for b1 | bit | emulated | 1B same | 1B; 2A static |
| 18kPV | IR 6 b6 | Nothing in 1B sets its source byte | bit | static | 1B 080218f0 | 1B |
| 18kPV | IR 6 b8-15 | Why the unit stays in its present state: code 0x01-0x44 ([list](#ir-6)) | code | emulated, except as marked | 1C 91566-9287f | 1C; path on 2A |
| 18kPV | IR 13 low | Last reason why the battery wasn't allowed to discharge, 1-5 | code | code choice emulated, causes static | 1C 902e9 | 1C; 2B static |
| 18kPV | IR 13 high | Last reason why it wasn't allowed to charge, 1-2 (4 on 2B) | code | same | 1C 90333; 2B 9512a | 1C; 2B static |
| 18kPV | IR 18 | RMS output current of the inverter, leg 1 on split phase | 0.01 A | static | 1C 8805d; 1B 080218f0 | 1B/1C |
| 18kPV | IR 77 b0 | The AC input is the generator | bit | static | 1C 0x10be9 b15 | 1B/1C |
| 18kPV | IR 77 b1 | AC-couple power is flowing and is allowed ([list](#ir-77-bit-1)) | bit | emulated | 1B 08010a08 | 1B |
| 18kPV | IR 77 b2 | Copy of HR 179 b11 | bit | emulated | 1B 0803c170 | 1B, 2A |
| 18kPV | IR 79 b0-7 | Battery groups: highest pack address on CAN ÷ 3, rounded up, at least 1 | count | static | 1B 0802e564 | 1B |
| 18kPV | IR 79 b8 | The battery announced one of two known names (battery brand 1 or 6) | bit | static | 1B 0802c11a | 1B, 2A |
| 18kPV | IR 79 b9-12 | Which of the two names: 0 the first, 1 the second | code | static | 2A, writer of 0x2000eff0 | 2A |
| 18kPV | IR 105 | Battery update, generator, flash type and fan bits ([list](#ir-105-and-ir-185)) | bits | fans emulated, rest static | 1B 08013d1c, 0802ca74, 080130dc | 1B, 2A |
| 18kPV | IR 148 low | Why the grid relay last opened, 1-5 ([docs/76](76-raising-confidence.md)) | code | byte order emulated, meanings static | 2A 08010bf8, 0806d170; 2B 9fec7 | 2A/2B |
| 18kPV | IR 148 high | Last reason why the grid (or generator) wasn't accepted, 1-12 | code | emulated (code per flag); causes static | 2B 951b0 | 2A/2B |
| 18kPV | IR 149 | Result of updating the LCD's own files | bits | static | 2A 08056ab4 | 2A |
| 18kPV | IR 185 low | Fan speed command, 0-100. Another curve from App 0x26 ([docs/83](83-18kpv-fan-logic.md)) | % | emulated | 1B 080136f8, 26 0801ccc4 | 1B, 21, 23, 25, 26, 27, 2A |
| 18kPV | IR 185 high | b0: fifth fan not turning (some models only) | bit | static | 2A 0806495c | 2A |
| 18kPV | IR 62-63 b30 | GridBOSS didn't take the unit; never set up to DSP 0x1C | bit | static | 2B 989a9; 1C has no setter | 1C, 2B |
| 18kPV | IR 21/22 | Exit reasons, one nibble per state left ([list](#exit-reasons-ir-2122-extra-static)) | code | static | 1C 91566-9287f | 1C |

## Details

### IR 6
Bits 0, 1 and 5 follow the DSP frame: they clear when a frame arrives without the bit. With E014 or E022 alone in state 1, IR 0 = 0 and IR 60-61 = 0, so **the unit looks like it is in standby with no fault**. With another fault as well (tested with E019), IR 0 = 1 and only the other fault shows in IR 60-61. All other bits tested, E008-E031 and W012-W031, leave IR 6 at 0.

High byte: the DSP writes a code while it waits, and the last one stays. Words used below:
- **Window:** an AC-charge or charge-first request from the ARM is active (schedule, or a low-battery or BMS charge request).
- **Connecting:** the start sequence isn't complete: PV or battery present; grid inside HR 25-28 with no trip; relay and insulation tests; soft start; the wait HR 23, or HR 24 after a fault. It times out after 6000 passes.

| State | Codes |
|---|---|
| 0x00 standby, no grid | 01 not ready (self-test). 10 off-grid off, no PV. 11 off-grid off, PV, charging not allowed. 12 off-grid on, battery can't be used, no PV-only mode. 13 PV-only off-grid (HR 110 b0) waiting. 14 can't discharge, may charge, no PV. 15 waiting for soft start |
| 0x00 standby, grid | 02 window, no PV, nothing to do. 03 window, forced discharge, connecting. 04 window, PV, connecting. 05 no PV, battery may not discharge. 06 no PV, battery not needed. 07 battery needed, connecting. 08 PV, connecting. 09 PV, connect timed out, charging not allowed. 0A PV not used, charging not allowed. 0B charge first but charging not allowed, connecting. 0C same, timed out. 0D AC charge wanted but not allowed, nothing to do. 0E same, forced discharge. 0F same, PV, connecting. 43 AC charge wanted, waiting to start |
| 0x04 | 16 test mode. 17 load needs the battery, discharge not allowed. 18 same, charge not allowed either. 19 charge first, charging not allowed. 1A same, discharge not allowed either. 1B unreachable in 1C. 1C surplus, charging not allowed. 1D balanced. 1E balanced, charging not allowed. 1F window, charging not allowed. 20 same, discharge not allowed either. 21 starting |
| 0x08 | 22 no grid, can't discharge. 23 no grid, off-grid off. 24 connecting. 25 PV not used. 26 starting |
| 0x0C | 27, 28 AC charge wanted (28 starting). 29 charge first. 2A battery needed, discharge not allowed (static). 2B starting. 2C normal. 2D window |
| 0x10 | 2E PV is back, waiting. 2F normal. 41 waiting for a start flag |
| 0x14 | 30 forced discharge. 31 load needs the battery (static). 32 window with forced discharge. 33 PV lost, waiting |
| 0x20 | 34 PV came, waiting. 35 normal. 42 AC-charge request ended, waiting |
| 0x28 | 36 no grid, off-grid off, PV charging. 37 normal |
| 0x40 off-grid, battery | 38 PV came, waiting. 39 normal |
| 0xC0 off-grid, PV + battery | 3A about to charge, waiting. 3B normal. 3C PV lost, waiting |
| 0x88 / 0x80 / 0x60 | 3D normal, PV feeds load and charges. 3E normal, PV only. 44 AC couple charges |
| 0x01 / 0x02 | 3F fault. 40 firmware update |

Proof: the state handlers were run with random flags, and the conditions that always or never held for each code were compared with the code as read. 65 of 68 codes came up across the runs (a single 1200-trial run showed 58). 1B, 2A and 31 never did; 1B is dead code, 2A and 31 are static only.

Versions: 0x42 comes from DSP 0x10; codes 17-1C have other conditions from DSP 0x20 (versions/18kpv.yaml:2176). The table wasn't redone on 2B.

### IR 13
Both bytes keep the last reason and are never set back to 0. **A code alone doesn't mean that the battery is blocked now.**

| Code | Cause |
|---|---|
| Low 1 | The discharge permission is off: BMS or ARM forbids it, battery below the DSP's cut-off voltage for more than 6000 passes, or below 30.1 V (battery missing) |
| Low 2 | DSP flag 0x10347 b13. No writer found: open |
| Low 3 | DSP flag 0x10347 b14: one measured value too far above another, released after 60000 passes. Which quantity: open |
| Low 4 | DSP flag 0x10348 b2: a ratio of two measured values is wrong at start-up. Which: open |
| Low 5 | On-grid discharge cut-off reached, only with grid present. By SOC: on at HR 105, off 5 % above it. By voltage (HR 179 b10 on): on at HR 169, off 2.0 V above it (thresholds emulated). Also DSP flag 0x10438 b7 |
| High 1 | The charge permission is off: BMS or ARM forbids it, battery at 60.0 V or more for over 100 passes, or hardware over-voltage |
| High 2 | Same flag as low 4 |
| High 4 | Only seen in 2B: hardware battery over-voltage flag, outside test modes (static) |

### IR 148 (App 0x20 and later; 1B serves 0)
**High byte = grid reason, low byte = relay code.** Emulated on 2A: record 5 byte 16 gives 0x0004, byte 17 gives 0x0B00.

| High byte | Cause |
|---|---|
| 1 | Grid voltage or frequency trip active |
| 2, 3, 11 | DSP flags 0x11dc7 b0, b1, b2. Source open |
| 4 | Not reachable |
| 5 | Fast grid-loss check failed (needs HR 21 b0 and b8) |
| 6 | Generator chosen but not qualified yet (45.00-65.00 Hz and voltage in range for more than 100 passes, 7200 in some cases) |
| 7 | Generator with the fast check failed (static; the test with the check bit alone gave 5) |
| 8 | Changing over between grid and generator |
| 9 | The reconnect wait isn't over: the grid must stay in the window for HR 24 seconds |
| 10 | Changeover not finished (0x11a5a b2) |
| 12 | Other source chosen and 0x11dca b10 set. Meaning open |

Low byte: 1 relay not commanded, 2 grid not accepted, 3 fast loss flag, 4 fault or warning flag, 5 and 6 other branches of the sequence (open).

### IR 77 bit 1
Needs HR 179 b11 on and HR 179 b8 off, and more than 135.0 W of AC-couple power (135.1 W sets it, 135.0 W doesn't).
- **On grid:** also HR 21 b15 on, HR 103 not 0, and HR 110 b1 and b2 off. Changing any one clears the bit.
- **Off grid:** only while AC-couple charging is on: starts at SOC ≤ HR 220, stops at SOC ≥ HR 221. With HR 179 b10 on it uses the voltages HR 222/223 (static).

### IR 105 and IR 185
IR 105:
- b0-1 battery firmware update over CAN: 1 running, 2 done or next step, 3 failed.
- b2 the generator charges the battery (HR 196/197 by SOC or HR 194/195 by voltage, chosen by HR 179 b9). b3 generator start contact closed.
- b4 flash type, read from a board pin at start. b5 (App 0x2A) a 2-bit DSP value is neither 0 nor 3: open.
- b8-11 fan 1-4 doesn't turn at full speed; b12-15 fan 1-4 input active while the fans are off. Each needs 250 passes and also sets W009 (emulated).

IR 185 low byte is the higher of two curves, and only when IR 0 is 3 or more:
- **Load, up to App 0x25:** starts at 50 % of 12 kW (40 % speed), 100 % at 75 % load, stops at 40 % load.
- **Temperature, up to App 0x25** (hottest of IR 64, 65, 66, 108): starts at 75.0 °C (30 % speed), 65 % at 85.0 °C, 100 % at 95.0 °C, stops at 65.0 °C.
- **From App 0x26:** load 50 % gives 10 % speed and 100 % load gives 100 %. Temperature starts the fans at 65.0 °C (10 %), 100 % at 80.0 °C, stops below 55.0 °C, and
  IR 65 counts 10 °C lower (emulated, [docs/83](83-18kpv-fan-logic.md)).
- 100 % on hardware over-current (emulated), on rapid shutdown and in the fan test HR 170 b3 (static). Some early units are limited to 20 % (static).

### The rest
- **IR 149** (App 0x21+): b0-4 display files 13, 14, 22, 32, 48 done; b5 the update couldn't start; b6-10 the same files failed; b11-13 step; b14 running.
- **IR 62-63 b30** on 2B: with a GridBOSS, after more than 1249 passes ready without being taken, or 50 passes in a second case.
- **IR 18:** set to 0 at two places in 8805d. Their conditions weren't read to the end.

### Exit reasons, IR 21/22 (extra, static)
Each nibble keeps why one state was left. In all: 1 stopped or switched off, 2 fault, 3 over-current or parallel stop.
- **IR 22 b12-15, any off-grid state:** 3 grid is back, 4 off-grid output off (HR 21 b0), 5 off-grid blocked, 6 discharge not allowed, 7 charge allowed but discharge not, 8 neither, 9/A PV-only left because the battery may be used again, B PV lost, C other.
- **IR 21:** b0-3 left 0x04, b4-7 left 0x0C, b8-11 left 0x10, b12-15 left 0x14. Codes 4-8 are mostly "grid lost"; higher ones PV lost, or charge or discharge not allowed.
- **IR 22:** b0-3 left 0x08, b4-7 left 0x20, b8-11 left 0x28.

## Open
- IR 148 high code 12. IR 105 b5. When IR 18 is set to 0.
- Closed since, in [docs/76](76-raising-confidence.md): IR 6 b2-4, IR 13 codes 2-4, IR 148's other codes and the IR 6 answers on the LCD. The "missing" writers are in interrupt code that the
  earlier listings left out; no second core is involved.
- The IR 6 bits 0, 1, 5 on 2A: same code seen, not run. No live unit was used for anything here.


## Rerun

    python3 tools/status18k.py arm            # needs the App 0x1B image
    python3 tools/status18k.py dsp 700        # about a minute, DSP_PROJECT = FAAB-xx1C
    python3 tools/status18k.py grid           # DSP_PROJECT = FAAB-xx2B

`dsp` picks its flags with a bias towards rare codes, so its counts say nothing about how often a code occurs. The byte order of IR 148 on App 0x2A was a one-off run.
