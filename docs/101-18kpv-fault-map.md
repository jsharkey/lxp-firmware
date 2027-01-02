# 18kPV: what raises each fault and warning, and what it does

All 64 bits of IR 60-63 on App `2A` and DSP `2B`, tried in 2027-01 on the linked emulator ([docs/89](89-18kpv-linked-emulator.md)). Names and where they show: [faults](wiring/ARM-UART5-dongle/topics/faults.md).
**Nothing here was compared with a real unit.**

- **emulated** (43 bits): whole unit, ARM and DSP on their own code. Only inputs from outside were changed, with a control run.
- **poked** (6): the same, but something in memory was set by hand.
- **static** (13): read in the code only. **not reached** (2): has a cause that this bench can't make.

The thresholds are on the DSP's readings: many currents, leaks and temperatures were put on a sensor's input, so a real unit's sensor errors come on top. They were measured with the US settings of a new unit unless a
register is named. "House on grid" means that GPIO87 stays closed. The times to recover are with the cause gone.

| bit | what | cause: no / yes | after | effect | clears | evidence |
|---|---|---|---|---|---|---|
| E000 | ARM hears nothing from the DSP | no good frame | 3.0 s | bridge off, house on grid | next frame; bridge back after 34 s | emulated |
| E001 | model fault | odd board word from the DSP | at once | bridge off, house on grid | restart | poked |
| E002-E007, E013, E028 | - | no code found that sets them |  |  |  | static |
| E008 | parallel CAN silent | no frame after another unit was heard | 0.25 s | **both units: no output** | 0.26 s after the plug is back; bridge 34 s | emulated |
| E009 | master lost | "master is there" wire high for 200 passes |  |  | a slave makes itself master first ([Q164](31-factory-quirks.md)) | not reached |
| E010 | ratings differ | the check is never called from DSP `1E` on (`1C` does); probably meant | none in 15 s |  |  | poked |
| E011 | grid settings differ in parallel | HR 205 = 1 against 0 | 0.29 s | both bridges off, house on grid | settings equal: 0.14-0.26 s | emulated |
| E012 | short off grid | leg 13.9 V yes, 15.0 V no, over 5 A | 0.19 s | output off | 50 s, then a new try, again and again (110 s watched) | emulated |
| E014 | bus short | lower bus 51.4 V down in 0.1 ms yes, 48.4 V no | 6 ms | bridge off, house on grid; off grid no output for 67 s | 60 s. **Only IR 6 bit 5** | emulated |
| E015 | parallel phases | HR 112 = 3 or 4 on a single unit | 3.4 s | single: bridge off; pair: no output | right setting | emulated |
| E016 | relay test | 6 failed tests; 14.3 V passes, 15.7 V fails | 112 s | bridge off, house on grid | 599 s, whatever the cause does | emulated |
| E017 | safety CPU silent | a frame each 950 ms no, 1100 ms yes | 0.9 s | bridge off, house on grid | next frame; bridge 34 s | emulated |
| E018 | DSP hears nothing from the ARM | no good frame | 0.51 s | bridge off, house on grid | next frame; bridge 34 s | emulated |
| E019 | bus voltage high | HR 260 = 550: 548 V no, 553 V yes | 24 ms | off | 60 s under the limit less 5 V | emulated |
| E020 | load connection | test skipped at every start ([Q165](31-factory-quirks.md)) |  |  |  | static |
| E021 | PV voltage high | 597 V no, 602 V yes | 0.49 s | off; comes with E019 | 0.46 s, but E019 stays 60 s | emulated |
| E022 | hardware over-current | 10000 PWM periods cut short | 0.5 s at least | bridge off, house on grid | 120 s. **Only IR 6 bit 1** | poked |
| E023 | neutral fault | HR 21 bit 5 on (off by default): 30.0 V no, 30.7 V yes | 1.7 s | bridge off, house on grid | under 27 V for 1.7 s | emulated |
| E024 | PV short, all three | never from 2B's code ([Q158](31-factory-quirks.md)) |  | unit goes on |  | emulated |
| E025 | temperature | T1 125.1 °C, T2-T4 83.1 °C, or -40.1 °C | 1.1 s | bridge off, house on grid | T1 90 °C, others 75 °C; not below 0 °C ([Q60](31-factory-quirks.md)) | emulated |
| E026 | bus readings don't fit | PV or lower bus over the main bus: 46 V no, 54 V yes | 1.7 s | bridge off, house on grid | 1.3-1.7 s once they fit; relays 36 s | emulated |
| E027 | DSP and safety CPU disagree | grid voltage 48.7 V apart no, 51.7 V yes | 40 s (200 frames) | bridge off, house on grid | under 20 V for 40 s | emulated |
| E029 | parallel sync lost | sync wire broken, or GridBOSS cable pulled | 1.65 s | slave: no output; behind a GridBOSS: bridge off | 0.28 s; bridge 34 s | emulated |
| E030 | GridBOSS breaker open | its voltage 90 V over the unit's no, 110 V yes | 0.14 s | bridge off, relay closed | 2.5 s; bridge 12-37 s | emulated |
| E031 | safety CPU reports a fault | its bit | 0.17 s | bridge off, house on grid | 0.18 s; bridge 34 s | poked |
| W000 | battery silent | no frame | 60 s | standby | next good frame; power after 35 s | emulated |
| W001 | arc board silent | HR 179 bit 12 on, no answer | 16.1 s | none | an answer, or bit off | emulated |
| W002, W011, W019 | - | no code found that sets them |  |  |  | static |
| W003 | meter silent | HR 1 bit 0 = 0, no answer | 7.6 s | none while charging | 0.16 s | emulated |
| W004 | battery forbids both ways | charge and discharge both forbidden | 1.1 s | already in standby | either allowed: 1.9 s | emulated |
| W005 | auto test failed | grid auto test |  | none | restart ([Q166](31-factory-quirks.md)) | poked |
| W006 | rapid shutdown | button held: 7.9 s no, 8.0 s yes | 8.0 s | **no output**, in a pair both | released 2.0 s; bridge 7.6 s | emulated |
| W007 | display silent | no answer | 50 s | none | 0.22 s | emulated |
| W008 | firmware mismatch | model letters differ | 2.0 s | none | first match | poked |
| W009 | fan stuck | turns while off | 60 s | none | 0.35 s | emulated |
| W010 | generator overload | HR 177 + 500 W (2.5 kW): 2442 W no, 2555 W yes | 60 s | none | 0.45 s | emulated |
| W012 | a phase has no unit | HR 112 = 3 or 4 on a single unit | 0.32 s | E015 follows | 1.6 s | emulated |
| W013 | no master set | HR 112 = 2 everywhere | 0.30 s | none on grid | 0.08-0.16 s | emulated |
| W014 | two masters set | HR 112 = 1 on both | 0.32 s | none on grid | the setting | emulated |
| W015 | units disagree: grid or generator | 4 passes. Nothing looks at the battery's polarity, which the name speaks of |  |  |  | not reached |
| W016 | no grid | 0 V | 24 ms | goes off grid | 0.84 s, then HR 24 | emulated |
| W017 | grid voltage | three limits, a leg, and the long average (HR 29-41) | as set | goes off grid | 0.85 s at 222-253 V, then HR 24 | emulated |
| W018 | grid frequency | HR 42-49 | as set | goes off grid | 0.11 s at 58.50-61.20 Hz, then HR 24 | emulated |
| W020 | PV insulation | reading 508 passes, 443 fails; only tested from standby ([Q151](31-factory-quirks.md)) | 39 s | stays in standby ([Q152](31-factory-quirks.md)) | 500 s | emulated |
| W021 | leakage | slow rise: 228 units no, 232 yes; not in the first 50 s ([Q56](31-factory-quirks.md), [Q156](31-factory-quirks.md)) | 0.21 s | bridge off, house on grid | under 20 units; feeds in after 17-19 s | emulated |
| W022 | DC injection | leg 1 reading 958 no, 1047 yes ([Q153](31-factory-quirks.md), [Q156](31-factory-quirks.md)) | 0.86 s | bridge off, house on grid | 1.7 s, without looking; feeds in after 22 s | emulated |
| W023 | PV short, one input | 25 V and 6 A yes; 4.5 A or 35 V no | 1.7 s | none | over 120 V; stays on through the dark | emulated |
| W024 | leakage sensor | self-test fails |  | **none: feeds in unprotected** ([Q56](31-factory-quirks.md)) | restart. **Only IR 6 bit 0** | emulated |
| W025 | battery voltage high | 59.9 V no, 60.1 V yes; fast: 61.2 V | 5.0 s; fast: 2 ms | standby, house on grid | 5.0 s; after the fast one only under 59.0 V | emulated |
| W026 | battery voltage low | HR 100 = 40.0: 40.3 V no, 39.7 V yes | 100 s | off grid: no output | 100 s over 48.0 V ([Q160](31-factory-quirks.md)) | emulated |
| W027 | battery open | 30.4 V no, 29.7 V yes | under 50 ms | standby | 47 s over the least voltage | emulated |
| W028 | off-grid overload | 138 % and 147 % of the rating; output voltage collapsed | 51 s, 2.0 s; 0.95 s | no output | 12 s, longer each time (read) | emulated |
| W029 | output voltage high | 264.1 V no, 265.0 V yes (HR 30) | 0.19 s | no output | 50 s, then a new try | emulated |
| W030 | GridBOSS silent | HR 226 bit 10 on, cable pulled | 0.20 s | E029 follows on grid | next frame | emulated |
| W031 | output DC voltage | its counter only resets itself; 150 V of DC gave W029 |  |  |  | static |

**Three show nowhere in IR 60-63:** E014, E022 and W024. IR 0 then reads as standby, without a fault. A client should look at IR 6 bits 0, 1 and 5.

## What came out of it

The same work read the rebuilt DSP source for bugs that every version has. 23 findings were new to us; a second agent tried to disprove each with its own script. None fell, 9 turned out narrower than first written.
They are [Q151 to Q166](31-factory-quirks.md) and an addition to Q56.

## Two units

For the parallel bits two 18kPVs were joined. The simulator ties three wires of the cable together as one, `sync_other`. Breaking them one at a time needs three bits instead: 1 "cycle starts" (GPIO58), 2 "a master is there"
(the 0x80 input), 4 "switch over" (GPIO60), at the two places in `tools/dsp18k_link_native.c` that read it. That change isn't in this repo.

- Healthy: one master and one slave, no change of role and no fault in 10 s, CAN both ways, outputs 1 to 5° apart in an outage.
- Good for roles, messages and which state follows. Not for exact times, as a level arrives up to 1 ms late, nor for anything electrical: **the outputs aren't tied together**.

## Traps of the bench

- **E026 after about 100 s without switching** is the model: nothing recharges its bus. It hides what comes after a long fault, such as E016's return.
- App `2A` starts with HR 110 bits 5-6 = 1. Set them to 0, the bench's clamps, before judging grid power, or it reads 2.9 times too much.
