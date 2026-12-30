# docs/71 — The XP models' status words, bit by bit

`IR 14`, `90-94`, `113`, `125-126`, `174`, `210`, `213` and `532-598` on the 12000XP and 6000XP. The short version is in the notes of
[bms](wiring/ARM-UART5-dongle/topics/bms.md), [grid](wiring/ARM-UART5-dongle/topics/grid.md) and
[diagnostics](wiring/ARM-UART5-dongle/topics/diagnostics.md).

- **Images:** 12000XP App 0x07 and DSP 0x09, 6000XP App 0x12 and DSP 0x12. No other version was read. "Both" means both models, each read in its own image.
- **Proof words:** *emulated* = ran on the factory code in `tools/statusxp.py`; *static* = read in the code; *open* = not settled. DSP rows marked emulated ran
  the named function on seeded RAM; that a given HR lands in that DSP word is static.
- A pass is 20 ms on both CPUs, so 50 passes are 1 s.
- No real unit was tried for this.

## Main results

1. **IR 14, 90-93 and 532-535 are the control DSP's own state words**, ordinary variables of the DSP image that it puts in its `0x49` frame. That settles where
   they are made. Earlier notes said that a separate safety CPU measured them; [docs/52](52-parallel-operation.md) had already doubted it. Whether another chip passes the frame on isn't
   shown.
2. **IR 94 is the App's own request word**, sent to the DSP and echoed back.
3. **IR 14 bit 12 = charging allowed, bit 13 = grid charging wanted**, which explains what two real units showed.
4. **IR 125 bit 15 = inside a generator charging window.** HR 257 defaults to 23:59 on App 0x07, so it is set after a boot.
5. **IR 210 is the quick-charge time left, in seconds.** HR 234 holds it in minutes, and writing HR 234 starts a quick charge (0 ends it).
6. **IR 564-567 are the battery maker's name** from the battery's CAN messages. **IR 19 has no writer.**

## IR 14 (both; bit 10 comes from the App, the rest from the DSP)
12k: 00096133, 0009cb33, 0009ceb3, 0009aff3, 000997da. 6k: 003f1c42, 003f1637, 003f1b11, 003f1b6d, 003f1a40.
"Limits" need more than 50 passes (1 s) to set or clear. With no battery type (HR 0 bits 8-9 = 0) bits 0-6 and 11-14 are 0.

| bit | meaning | sets | clears | proof |
|---|---|---|---|---|
| 0 | battery present | 40.00-60.00 V for 1 s (5 s if IR 94 b8 is set and IR 535 b9 clear) | under 20.00 V or over 60.00 V for 1 s; at once with IR 6 b6 | emulated (5 s case and IR 6 case static) |
| 1 | battery low, warning (voltage) | V < HR 162 | V > HR 162 + HR 254 | emulated |
| 2 | battery cut-off (voltage) | V < HR 100 | V > HR 100 + HR 254 | emulated |
| 3 | battery cut-off (SOC) | SOC < HR 125 | SOC > HR 125 + HR 253 | set emulated, clear static |
| 4 | battery much too high | lithium > 59.00 V, else > 60.00 V | lithium < 57.40 V, else < 58.00 V | set emulated, clear static |
| 5 | battery low, warning (SOC) | SOC < HR 164 | SOC > HR 164 + HR 253 | set emulated, clear static |
| 6 | battery voltage high; forbids charging (bit 12), also for lead-acid ([Q141](31-factory-quirks.md)) | > 58.40 V | < 58.40 V | emulated |
| 7, 9 | always 0 | no setter | – | static |
| 8 | Green function (HR 110 b14) has switched the idle off-grid output off | off-grid, inverter powers below small raw limits for 500 passes (10 s) | on-grid, PV wakes, or load appears | static; raw units not converted |
| 10 | generator charging wanted | copy of IR 598 b3 (12k) / IR 583 b3 (6k) | same | static |
| 11 | discharging allowed | bit 0 set, battery allows it (IR 95 b1), bits 2 and 3 clear (also at the parallel peer), DSP warning bit 12 clear, not (IR 535 b5 set with IR 94 b8 clear) | any fails | emulated (peer and warning cases static) |
| 12 | charging allowed | running allowed (IR 91 b11), battery type set, bits 4 and 6 clear, battery present and allows charging (IR 95 b0); or the wake-a-flat-battery case (IR 90 b8 with IR 535 b7, b8 clear) | any fails | emulated (wake case static) |
| 13 | charging from the grid wanted | bit 12 and (HR 20 = 3, or IR 94 b3, or a parallel peer asks, or the wake case) | any fails | emulated (peer, wake static) |
| 14 | charging from the generator wanted | bit 12 and (IR 94 b13, or peer, or wake case) | any fails | emulated (peer, wake static) |
| 15 | on-grid end of discharge reached | V < HR 169, or SOC < HR 105 | same margins, HR 254 / HR 253 | set emulated, clear static |

- Voltage bits (1, 2) run only with HR 120 bits 4-5 = 0 or 2, SOC bits (3, 5) only with 1 or 2 (emulated for 0, 1 and 2). Bit 15 follows the same choice.
- **Lead-acid only:** the limits of bits 1 and 2 drop by 1.20 V when the battery discharges at 20.0 % of the rated power or more, and by 3.60 V at 50.0 % or more
  (emulated for bit 1). Corrected 2026-12-30: this said output load. On the 12000XP `00093f1d` makes the word (DSP `0xac52`) from battery power / rated power, 0 while charging (static).
- What follows from them: bits 1, 2, 3 or 5 set IR 535 b6. Bit 13 = 0 sets the grid charge current limit to 0, bit 14 = 0 the generator's (static).
- **The App uses only bit 11:** it ends generator charging only when bit 11 and IR 91 b15 are both set (12k `08035050`, 6k `0801a918`, emulated).

## IR 174 (both)
| bit | meaning | proof | functions |
|---|---|---|---|
| 8 | copy of IR 126 b2: input PC13 active for 10 passes | static | 12k 0801ae14 |
| 9 | the generator start contact (output PA12) is on | driver bit = pin: emulated; condition: static | 12k 080334fc from 08018a7c; 6k 08018054 from 08011b18 |
| 15 | set once at boot | static | |
| others | no setter, 0 | static | |

- **PA12 condition** (each step held 50 passes = 1 s): on while generator charging is wanted (IR 598 b3 / 6k IR 583 b3), or a manual generator run is active, or a
  parallel peer asks. Off if the grid is good (IR 90 b4) and the AC relay isn't on the generator, unless the run is manual or from a peer. On 6k also off with HR 179 b11 or b13 on.
- In service mode HR 170 b1 drives it directly.
- PB3 closes 1 s after the wish, with or without grid.

## IR 125 and 126 (App flag word; 12k `d890`, 6k `71a8`)
| reg bit | 12000XP | 6000XP | proof |
|---|---|---|---|
| 125 b0 | settings loaded | same | static |
| 125 b1 | no setter | set by a register write | static |
| 125 b2, b3 | reset pending after an update; reset requested (screen or register) | same | static |
| 125 b4 | input PB14 at boot | cleared at boot, only read | static |
| 125 b5 | no setter | set and cleared by the screen link | static |
| 125 b6, b7 | log memory chip found; event log ready | same | static |
| 125 b8 | remote stop contact active for 10 passes (PD8), ignored with HR 179 b14 | same, PB4 | static |
| 125 b9 | no setter | no setter | static |
| 125 b10, b11 | DSP version fits the App; second check, always 1 | b11 = version of the second controller | static |
| 125 b12 | **quick charge running** (IR 210 above 0) | same | emulated |
| 125 b13 | DSP link ready, 5 s after the start handshake | same | static |
| 125 b14 | fan 1 fault | second controller's link ready | static |
| 125 b15 | **inside a generator charging window** (HR 256-257 or 258-259) | same | emulated |
| 126 b0 | fan 2 fault | set at screen start | static |
| 126 b1 | set in the power-off sequence; not fully read | same | open |
| 126 b2 | input PC13 active | same | static |
| 126 b3, b4 | firmware update running; start-up finished | same | static |
| 126 b5 | only cleared | copy of a stored flag from the second controller (IR 578 b8) | static |
| 126 b6 | **lithium battery full**: SOC 90 % or more and charging not allowed by the battery, 250 passes. Clears at under 90 % with charging allowed | same | emulated |
| 126 b7 | **inside an AC charge window** (HR 68-73), in time types 1, 4, 5 | same | types emulated, 2nd and 3rd window static |
| 126 b8 | inside an AC First window | same | static here; already in docs |
| 126 b9 | ready to restart: reset asked for and settings saved | same | static |
| 126 b10, b11 | fan 3, fan 4 fault | fan 1, fan 2 fault | static |
| 126 b12 | read only, no setter | same | static |
| 126 b13 | battery communication lost, with a battery type set | same | static |
| 126 b14, b15 | copy of HR 226 b5; copy of HR 17 b1 | same | static |

- **Window rule for b15** (12k `0803498c`, 6k `0801a24c`, emulated): start = end gives no window; 0:00-23:59 is all day, including 23:59; an end before the start runs over
  midnight; the end minute itself is outside. Checked again once a minute.
- **Why 0x8901 and not 0x0901:** after a boot on a blank settings chip HR 256-259 read 0000, 3b17 (23:59), 0000, 0000 on both images (emulated). Older 12000XP Apps don't have HR 256-259.
- b15 is needed before the App starts generator charging by battery level (emulated: 45.9 V outside the window gives no request).

## IR 113 (both: 12k `0801a448`, 6k `08013440`; static)
| bits | meaning |
|---|---|
| 0-1 | parallel role: the unit's setting if the DSP says it is host (tag 7 +0x22 = 1), else 2 |
| 2-3 | low 2 bits of the DSP's parallel byte at tag 7 +0x23. Our notes call it the phase, from the screen; its meaning in the DSP wasn't checked (**open**) |
| 4-7 | no writer, 0 |
| 8-15 | a byte from the DSP (tag 7 +0x24), the number of units according to the docs; its meaning in the DSP wasn't checked (**open**) |

## IR 90-93 (both, same layout; high word first; DSP tag 4 +0x1d and +0x21, BE32)
12k words: add3, add2, afa1, afa0. 6k: 9ad3, 9ad2, 9a5b, 9a5a. IR 90 b4 and b6-7 and IR 91 b15 are emulated, all others static.

| IR 90 | meaning |
|---|---|
| b0 | charging from the AC side: 5 s after IR 14 b13 with grid as source, or b14 with generator as source |
| b1 | a DSP fault is present |
| b2, b3 | leg 1 / leg 2 of the used AC input connected (relay closed) |
| b4 | grid good: present, voltage and frequency in range, relay check and phase check not failed |
| b5 | an AC source is usable now |
| b6-7 | AC source: 0 none, 1 grid, 2 generator |
| b8 | waking a flat or missing battery |
| b9 | power stage self-check done |
| b10, b11 | switch-off handshake received; switch-off finished 1 s later |
| b12 | off-grid output allowed |
| b13-14 | AC relay: 0 open, 1 on grid, 2 on generator |
| b15 | generator good |

| IR 91 | meaning |
|---|---|
| b0, b1 | 6 s since start; sensor offsets measured |
| b2, b3 | battery converter soft start; running |
| b4, b5 | battery relay closed; battery converter soft start finished (12k `0x9c837`, static; corrected 2026-12-30, this said reference voltage reached) |
| b6 | battery converter didn't start within 2 min (clears after 5 min) |
| b7, b8, b9 | battery converter regulating; its loop running; bus precharged |
| b10 | no setter |
| b11 | running allowed: IR 94 b0 set, IR 90 b10 and IR 534 b13 clear |
| b12-13 | inverter stage: 0 off, 1 starting, 2 running |
| b14 | 12k: ready to jump to the boot loader. Set after three rounds of 16 frames in state 2, the firmware update; the DSP then stops its frames (static). Corrected 2026-12-30: this said fault state. 6k not read |
| b15 | output not locked out by off-grid overload, output overvoltage (5 min) or short circuit (5 min; 30 min after 10 repeats). Read as 0 with a lockout: emulated |

| IR 92 | meaning |
|---|---|
| b0 | 12k always 1; 6k conditional, not read (open) |
| b1 | inverter follows the grid's frequency |
| b2 | nominal frequency known (50 or 60 Hz) |
| b3 | grid frequency inside the window (40-55 or 55-65 Hz) |
| b4, b5 | no setter |
| b6, b7 | relay check failed: grid relay, generator relay. The grid's locks 5 min; on 12k the generator's is cleared in the pass that sets it ([Q136](31-factory-quirks.md)). The App raises fault 16 |
| b8, b9 | relay check done, and passed; held only while on-grid |
| b10 | grid is at the other nominal frequency |
| b11, b12, b13 | the same three for the generator: other nominal, out of range, in range |
| b14 | generator voltage present |
| b15 | phase order known |

| IR 93 | meaning |
|---|---|
| b0, b1 | grid voltage out of range; grid frequency out of range |
| b2 | fast grid voltage average out of range |
| b3, b4 | grid cycle lost; generator cycle lost |
| b5 | grid voltage present |
| b6, b7, b8 | in step with the grid; own and parallel sync flags |
| b9 | generator voltage out of range |
| b10 | grid voltage spike over 480 V |
| b11 | off-grid output offset trimmed; only in off-grid states |
| b12 | output voltages of parallel units match |
| b13, b14 | phase check finished; passed (both 1 on a single unit) |
| b15 | always 1 on 12k; 6k not separately confirmed |

App use: IR 90 b4 and b13-14 (generator contact), IR 90 b15 (starts the charge request 3.0 V or 2 % below the stop limit, voltage case emulated), IR 91 b15, IR 92 b6-7. Not listed as complete.

## IR 94 (App request word echoed by the DSP; header +0x0f; 12k `da3a`, 6k low half of `71d4`)
Path: 12k App `080273b4` sends it, DSP `0009da5e` stores it; 6k DSP `003eea74`. Static for the path. Bit conditions: b3, b12, b13 emulated, others static.

| bit | asks for / says |
|---|---|
| 0 | run: HR 21 b9 on, HR 226 b5 off, HR 17 b1 off, no stop request |
| 1 | start handshake with the DSP, cleared once echoed (purpose partly open) |
| 2 | off-grid output: input PC13 active, a test mode, or HR 1 b15 |
| 3 | AC charging: HR 1 b15, emergency, quick charge, a peer, or HR 120 b1-3: 1 in window; 2 V < HR 158 until HR 159; 3 SOC < HR 160 until HR 161; 4 and 5 = 2 and 3 only in window |
| 4 | inside an AC First window |
| 5 | 12k: no firmware update running. 6k: PV flag from the second controller |
| 6 | 12k App 07: PV charging goes on (0 only in AC First with the battery at HR 75 / HR 201). 6k: PV flag; the AC First flag is bit 16, which IR 94 doesn't show |
| 7 | battery type set and ready to use |
| 8 | copy of HR 17 b0 |
| 9 | test mode (HR 170 b2) |
| 10, 11 | 12k no setter; 6k PV flags |
| 12 | inside an AC charge window with time type 1, 4 or 5, even when not charging |
| 13 | generator charging |
| 14 | auto-test step |
| 15 | DSP firmware update: the DSP goes to state 2 from every state (12k DSP `0x09`, static) |

## IR 532-535 (DSP, both; static)
| reg | meaning |
|---|---|
| 532 | relay outputs. b0 grid relay, b1 and b5 output relays, b3 generator relay, b6 / b7 neutral bonded or open (one of the two), b2 and b4 unused. Source: DSP tag 5 +0x1a |
| 533-534 | parallel link state, high word first (tag 0 +0x1a). IR 534: b0 other units present, b1-2 role (1 host, 2 slave, 3 joining; a single unit = 1, so the word reads 2), b3 host's sync line active, b4 host silent, b5 send settings again, b6 number the units again, b8 host command, b10-12 host sends unit numbers, b13 stop from host or phase change (blocks IR 91 b11), b14 settings due, b15 going off-grid. IR 533: b0, b2 going on-grid, b1 going off-grid, b3 all units heard, b4 become slave (another host found), b5-6 change running, b7-8 change pending, b11 host's answer, b12 link restart, b13 phases wired wrong, b14 become host (host silent for long), b15 generator charging allowed for this unit. b3, b5, b4 and b14 corrected 2026-12-30 from the 12000XP DSP `0x09` (static). b9, b10: open |
| 535 | b0, b1 PV string 1 and 2 converter running; b2 battery converter start failed (6k; 12k no setter); b3 bus ready, b4 battery side ready; b5 no usable battery for 10 s; b6 battery low (any of IR 14 b1, 2, 3, 5, own or peer); b7 no setter; b8 battery input signal (6k; 12k no setter); b9 start delay over or PV present; b10 power stage started; b11 PV present (on at 120 V, off under 100 V); 6k b13 precharge slow, b15 current limit lowered to 100 A after 30 min above 110 A. Source: tag 4 +0x25 |

## Others
| model | register | what it holds | unit | proof |
|---|---|---|---|---|
| both | IR 210 | quick-charge time left; counts down a minute at a time and forces AC charging. HR 234 = the same in minutes | s | emulated (12k 08034b24, 6k 0801a3e8) |
| both | IR 213 | firmware update: b0-3 target, b4-7 stage, b8-14 percent, b15 running | bits | static (12k 08028234, 6k 08022550) |
| 12k | IR 598; 6k IR 583 | b0 generator cool-down (HR 237 × 6 s), b1 2 min wait, **b2 emergency charge**, **b3 generator charging wanted** | bits | b2, b3 emulated; b0, b1 static |
| 12k | IR 597 | b0 remote stop, b1 stop request, b2 Smart Load or AC couple on, b3 generator delay, b4 manual generator run (20 min), b5 quick charge, b6 DSP update waiting | bits | static |
| 6k | IR 584 | b0 remote stop, b1-3 flags of the second controller, b4 always 1, b5 stop request, b7 generator delay, b8 manual generator run (20 min), b9 quick charge, b10 update-related | bits | static |
| 6k | IR 581 | b1-4 fan test (request, on, done, fault), b5 Smart Load on, b6 AC couple on, b7 battery under both HR 228 (V) and HR 227 (%), b8 always 1, b9 one-shot request, b10-11 handshakes with DSP and second controller, b12 set at boot, b13 battery check started (200 passes), b14 slow loop running, b15 settings saved for restart | bits | static |
| 12k | IR 590, 591, 592, 593 | fan duty | % | static |
| 12k | IR 577, 578 | constants 27 and 0 | – | emulated (getter) |
| 6k | IR 577-578 | 32-bit word from the second controller. Its b24 (IR 578 b8) is the flag of IR 126 b5; the rest isn't known | bits | static, meaning open |
| 12k | IR 585 | power of one leg of the Smart Load / AC couple port (DSP tag 14) | ÷10 | static |
| 6k | IR 585 | DSP frame header bytes 0x11-0x12, requests of parallel peers; the bits used: b4 generator run, b5 AC charging | bits | static |
| 12k | IR 589 | three hardware strap inputs read at boot: b2 PB0, b1 PE12, b0 PA1 | bits | static (08012848) |
| 6k | IR 589 | DSP frame header byte 0x13 | – | static, meaning open |
| both | IR 68 | b0 message from the UART4 device good; b13 fan test passed. Others are steps of the factory calibration against an external meter: b9 reference near 230 V, b2 grid / b1, b14 other voltage inputs calibrated, b11 power, b15 current, b3-b7 checks after it. 0 in normal use as far as read | bits | static |
| both | IR 76 | b0-1 set by a register write or the screen, b2 auto-test finished, b3 auto-test passed | bits | static |
| both | IR 79 | low byte: number of battery groups, b8 packs counted (as in docs) | – | static |
| both | IR 564-567 | battery maker's name, 8 ASCII characters, first in the low byte | text | served: emulated; source CAN messages 0x35E (8 bytes) and 0x320 (2 bytes, one brand): static. IR 563 b2 = name received |
| both | IR 19 | nothing writes it. The App clears it at start and no field of the DSP frame lands there: 0 | – | frame map emulated, no other writer: static |

Emergency charge (IR 598 b2 / 6k 583 b2), emulated on both: voltage control: battery 2.0 V or more under HR 100, or 40.0 V or less, until HR 100;
SOC control: more than 5 % under HR 125, until above it; or the battery itself asks (IR 95 b4 or b5).

Generator charging (b3), emulated on both: starts under HR 194 inside the window; ends at HR 195 only if IR 14 b11 and IR 91 b15 are set. HR 1 b15 forces it.
SOC control uses HR 196-197 (static). 6k: HR 179 b11 or b13 blocks it.

## Evidence

### Live check
The two units (App 02 and App 05) are older than the images read here, so this is a consistency check, not proof.

| observation | explained by |
|---|---|
| IR 14 b13 set while AC charging | grid charging wanted |
| IR 14 b12 = IR 95 b0 | charging allowed needs the battery's permission. They'd differ if the battery is absent, too high in voltage, or the unit is stopped |
| IR 90 b0 set while AC charging | charging from AC, 5 s after IR 14 b13 |
| IR 90 b2, 3, 13 clear off-grid | AC relays open: no leg connected, relay position 0. Bit 4 stayed set: the grid was good, the unit had left it by choice |
| IR 92 b8-9 clear off-grid | relay-check result is dropped when leaving the grid |
| IR 93 b11 set off-grid | offset trim runs only in off-grid states |
| IR 94 b3, b12 in the AC charge window | request and window bits, HR 120 type 1 |
| IR 94 b4 clear off-grid | AC First window over. bms.md already notes that both units went off-grid when that window ended |
| **IR 94 b6 = 0 in all rows** | **not what App 07 would send** (1 outside AC First). HR 75 and HR 201, which control it, exist only from App 07, so older Apps probably never set it. Apps 02 and 05 weren't checked |

### Open
- Safety CPU: this work shows where the words are made (the DSP image), not whether another chip passes the frame on.
  `firmware_archive` holds App and DSP images only; the "M3" files are the Apps. No safety-CPU image found.
- IR 113 b2-3 and b8-15 (what the DSP puts there), IR 126 b1, IR 91 b14 on the 6000XP, IR 92 b0 on the 6000XP, IR 533 b9-10, IR 94 b1 purpose, 6k IR 577-578 and 589 meaning.
- IR 14 b8 power limits are raw DSP numbers (12k 25 / 120 / 70 / 140), not converted to W.
- IR 90-93 and 532-535 are mostly read, not run. No full interrupt or state-machine run was made.
- Other firmware versions weren't read.

### Rerun

    python3 tools/statusxp.py 12k ; python3 tools/statusxp.py 6k
    DSP_PROJECT=<Ghidra project>/CEAA-xx09 python3 tools/statusxp.py 12k --dsp      # and 6k with CCAA-xx12

All four runs end with `0 DIFF`. `tools/reg_ram_trace.py` gives register to RAM, `tools/tag49_map.py` frame to RAM.
