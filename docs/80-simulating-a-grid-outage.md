# Simulating a grid outage: leaving a good grid on purpose

Goal: make the inverter leave a normal 240 V / 60 Hz grid, so that everything behind it can be tested as if the grid were down, while its own output
(EPS) stays at 240/120 V, 60 Hz. Then come back smoothly. It should take as few registers as possible.

**Nothing here was tried on a real unit.** "Emulated" means that the factory DSP code ran, in Ghidra's p-code emulator. "Read" means static.
The 18kPV's way was later run from end to end on the linked emulator: [below](#18kpv-from-end-to-end).

## Answer

| Model | Leave the grid | Come back | Basis |
|---|---|---|---|
| 18kPV | HR 43 (over-frequency trip point 1) to 0.01 Hz under HR 42 (under-frequency trip point 1). A short HR 45 (its trip time) makes it quicker | restore HR 43 | emulated on DSP 1C with App 1B, and on DSP 2B alone |
| XR 60 | the same | the same | emulated on DSP 09 with App 07 |
| 12000XP, 6000XP | HR 105 (or HR 169 by voltage), the on-grid cut-off, under the battery's level, with AC First, AC charge and hybrid mode off | put it above the battery's level, or restore it | emulated from the Modbus write to the DSP's choice of state |

The first idea, accepting only an odd frequency such as 55 Hz, works only through the **trip** point. The connect window (HR 27, 28) is
checked before connecting: with 54.50-55.50 Hz, a connected 18kPV stayed on the grid for 150 passes.

## 18kPV and XR 60

A pass is one run of the grid check, one per mains cycle. The grid was 240 V and 60.00 Hz throughout, HR 43 = 58.00 and HR 45 = 13.

| Check | 18kPV DSP 1C | 18kPV DSP 2B | XR 60 DSP 09 |
|---|---|---|---|
| Battery on-grid `0x10` | to `0x40` | to `0x40` | to `0x40` |
| PV and battery `0x14` | to `0x00`, then `0x40` | to `0x00`, then `0x40` | to `0xC0` |
| PV on-grid `0x04` | to `0xC0` | to `0xC0` | to `0xC0` |
| PV charge and on-grid `0x0C` | to `0x00`, then `0x40` | to `0x00`, then `0x40` | to `0x00`, then `0x40` |
| Standby `0x00` | to `0x40` | to `0x40` | to `0x40` |
| Stays off-grid at 60.00 Hz | 150 passes | yes | yes |
| HR 43 restored, HR 24 = 1 and 2 | back after about 60 and 120 passes | the same | the same |

- **The trip point is exact** (1C): with HR 43 = 59.00, 58.99 Hz stays and 59.01 Hz trips.
- **Best value: HR 42 - 0.01 Hz.** 58.00, 55.00 and 50.01 Hz tripped in the same way on 1C. But the trip clears when HR 42 <= grid <= HR 43, both ends included. With HR 42 = 58.50, on
  DSP 1C and 2B, and 23 grid frequencies from 48 to 63 Hz: HR 43 = 58.50 let the trip clear at exactly 58.50 Hz, and HR 43 = 58.49 at none.
- **A fixed value isn't as safe**, because HR 42 follows the grid standard: with the US codes of HR 203 the tables have 57.00, 57.40, 58.20, 58.50 or 59.20 Hz, depending on code and version.
- **Nothing stops the two from crossing.** All 26 18kPV Apps (0x0A to 0x2A) took HR 43 = HR 42 and HR 42 - 0.01 with every US code they accept, changed no other limit, kept both values through
  the routine that runs at start, and took the old value back. HR 43 is only held to 50.01 Hz or more and to HR 47. The DSP stores what it is sent. HR 43 under HR 42 is also a sure sign of a
  test that wasn't undone.
- **Exception:** with HR 1 bit 3 clear and HR 203 = 28 or 31, the start routine reloads the whole table, so a restart ends the test (seen on 0x10, 0x1B and 0x20).
- **The EPS keeps its own settings.** Changing HR 43 changes one DSP word (`0x10a07` on 1C, `0x11847` on 09). The EPS voltage and frequency (HR 90, 91) are elsewhere. HR 91
  itself must be left alone: it moves many limits. One exception, read on 1C only: with a bit that looks like AC coupling set, `0x88fb5` uses HR 43 as an upper bound for what looks
  like the off-grid frequency target, and with HR 43 low it falls back to the plain 60 Hz. AC-coupled PV may so behave differently from a real outage.
- **HR 45 can stay as it is; the outage only starts later.** The Rule 21 preset, seen on a real 18kPV's screen, is 30598, or 306 s
  ([trip times](wiring/ARM-UART5-dongle/topics/grid-protection.md)). The DSP turned it into 18358 passes, and with its counter moved to just before that it tripped as usual. The register's
  maximum is 655 s. It plays no part in the return. At 13 (0.13 s) the trip came in 13 to 16 passes. HR 179 bit 5 makes the unit 0.1 s on the XR 60.
- **HR 24** is the wait before reconnecting. Rule 21 has 300 s. A long one also holds a unit off-grid after a real outage, and the connect window HR 25-28 doesn't
  ([docs/81](81-esphome-only-feature-ideas.md#staying-off-grid-after-an-outage-hr-24-not-the-connect-window)).
- **Limits:** HR 43 can't be above HR 47. App 1B, with US limits loaded, took 50.01 to 62.00 Hz, and it may be under HR 42.
- **Warning:** the DSP's over-frequency warning is on while the trip holds, and clears after it. No fault.
- **Grid relay** (1C, emulated): the DSP commands it open in the pass that enters `0x40`, and keeps it open. Its routine, `0x9b2df`, won't close it while the grid check
  `0x90393` says no. The command to close again after a return wasn't reproduced here: it also needs a voltage reading that the setup didn't provide. On the linked emulator it closes ([below](#18kpv-from-end-to-end)).
- **Smooth return** (1C, read): off-grid, `0x99b8c` brings the EPS into phase with the grid, and sets the synced flag after more than 10 passes within 5 degrees. The off-grid
  states leave only with the grid accepted and that flag set. The emulation had to set the flag by hand.
- **`0x00` on the way** lasts one pass, about 17 ms. The output is dead for 16 to 18 ms ([below](#18kpv-from-end-to-end)).

### 18kPV from end to end

✅ Emulated 2027-01-02 on the `18kpv` bench ([docs/89](89-18kpv-linked-emulator.md)): ARM, DSP and two batteries on their own firmware, and lxp-esphome's
`common/offgrid_simulation.h` as the dongle on the Modbus port. The test is lxp-esphome's `tools/test_offgrid_on_bench.py`. It fails unless the grid is 240 V and 60 Hz at every 2 ms step.

| App / DSP | HR 45 = 3 s: relay (GPIO87) open after | output dead | HR 24 = 5 s: closed after | phase at closing |
|---|---|---|---|---|
| `1B`/`1C` | 4.5 s | 16-18 ms | 7.1 s | 1.5° |
| `1E`/`1E` | 3.7 s | 16-18 ms | 5.7 s | -1.4° |
| `21`/`22`, `27`/`27`, `2A`/`2B` | 3.8 s | 16-18 ms | 5.7 s | -0.7 to -0.8° |

- The times count from the switch in the dongle, so its Modbus traffic is in them. They are single runs, looked at every 2 ms.
- **Control:** the same unit with HR 43 as it was stayed on the grid. Of HR 20-53 only HR 43 changed, and it was back afterwards.
- **With HR 45 = 300 s, the value found on the bench, and HR 24 = 300 s** (`1B`/`1C`): open after 301.7 s, closed after 301.7 s.
- Off grid: IR 0 says so, IR 12 and 15 still read a good grid, 120 V on each leg, no fault. A warning is there, but not W016, "no grid".
- **The return has no gap**: the inverter runs until the relay closes.
- **A restart doesn't keep it off the grid.** HR 43 is kept, but connecting doesn't look at it. So the relay closes after HR 23, and opens again after HR 45: with 3 s
  the DSP had the relay closed for about 0.1 to 2 s, on all five pairs. With HR 45 = 300 s it was still on the grid, and running, when the run ended 75 s after the restart (`1B`/`1C`).
- Not run: PV, more than 500 W of load, the battery's cut-off, the XR 60.

### When the battery reaches its off-grid cut-off

With HR 43 still low, taking away the battery's permission to discharge moved all three DSPs from `0x40` to `0x00`. On 1C the grid check still said no and the relay command stayed
open, so **the loads would go dark although the grid is good**. Restoring HR 43 made the grid check pass again after HR 24.

So on these models something must restore HR 43 before the cut-off. The setting is kept through a restart of the inverter, and nothing in the inverter undoes it.

## 12000XP and 6000XP

They ignore HR 43. The 12000XP's DSP (09) has a fixed 55-65 Hz window with a 60 Hz EPS, and on the 6000XP the DSP doesn't use it
([trace](wiring/ARM-UART5-dongle/topics/grid-protection.md)). But they run from the battery on a good grid whenever nothing asks for the grid.

Settings were written through the App's Modbus handler, and its frames given to the DSP's parser, battery limits and state choosers (12000XP `0x9a779`, `0x987d7`; 6000XP DSP 12 `0x3ef6a8`,
`0x3ef726`). Grid good, battery 60 % and 53.0 V. Both models gave the same:

| Setting | State chosen |
|---|---|
| by SOC, HR 105 = 20 | `0x40` off-grid |
| the same, battery at 15 % | `0x10` on-grid |
| by SOC, HR 105 = 90 | `0x10` |
| by voltage, HR 169 = 42.0 V | `0x40` |
| by voltage, HR 169 = 56.0 V | `0x10` |
| HR 105 = 20, inside an AC First window | `0x10` |
| HR 105 = 20, hybrid mode (HR 110 bit 10) on | `0x10` |

- HR 120 bits 4-5 choose SOC or voltage.
- AC charge must be off as well (read).
- **At the cut-off they take the grid again**, unlike the 18kPV. That makes a forgotten test much less harmful.
- Two real units went off-grid with a good grid when their AC First window ended, with the status bits for the AC relays clear ([docs/71](71-xp-status-words.md)).

## What we didn't choose

| Way | Why not |
|---|---|
| HR 27, 28 connect window | doesn't disconnect a connected unit |
| HR 110 bit 14, off-grid mode (18kPV) | not an outage. On 1C it stops the unit from joining the grid, but a connected one stayed, and one in `0x40` left it for `0x00` with a good grid, as without the bit. The manual says it keeps the AC input as a backup source |
| HR 18 test mode, HR 170 relay override | service functions with other effects |
| HR 21 bit 9, HR 226 bit 5 | standby: stops the unit |
| HR 91 | changes the EPS frequency |
| a breaker on the grid input | needs no firmware. The right comparison for a bench test |

## Does the 12 V output, and so a dongle on it, stay up?

Mostly yes, until the battery itself gives out. The evidence is thin, and **no source says what the 12 V does at the cut-off**.

| Source | What it says |
|---|---|
| 6000XP manual (EG4); SNA-US 6000 and 12K manuals (Luxpower) | the 12 V of the rapid-shutdown terminals: "Provide 12Vdc/1A output when inverter is on" (1.5 A in Luxpower's), and it is cut when the emergency stop is pressed |
| 18kPV manual | ±12 V "reserved for customer to use", 500 mA at most. Nothing on when it is live |
| 18kPV manual | idle use about 70 W, about 18 W in standby |
| 6000XP manual | standby about 50 W from the battery, less than 30 W from PV, less than 50 W from AC |
| 12000XP manual | standby under 70 W |
| EG4 support, [12000XP thread](https://forum.eg4electronics.com/community/forum/xp12000-start-up-procedure-after-dead-battery/), 2026-02 | at the cut-off it "goes into standby, waiting for solar", and still draws a little from the battery. With the cut-off set too low the battery runs down in standby, the inverter shuts down completely, and it can't restart or let PV or AC-coupled sources back |
| 18kPV manual | LCD on from 100 V of PV; loads can run from PV with no battery (the *No Battery* setting, HR 110 bit 0) |
| Luxpower LXP-LB-US 12K manual | shows an on-grid system without a battery that still has a backup output |
| 12000XP manual | "With battery power off, PV can wake up the battery automatically" |
| EG4 280 Ah battery manual | under its own low-voltage protection the BMS is in sleep mode, with no LED on |

- **Two stages, then:** at the cut-off the AC output stops and the inverter stays on in standby. Later the BMS opens, or the battery is empty, and everything goes, the 12 V with it. The DSP
  agrees with the first stage: `0x00` is an ordinary running state, and the return from it was emulated.
- **How long:** (cut-off - BMS limit) × capacity / standby power. 10 % of a 14.3 kWh battery is about 20 h at 70 W, or 80 h at 18 W. This is arithmetic, not a measurement, and which of the two powers applies after a cut-off isn't known.
- **Starting again with a dead battery:** the support answer is about a 12000XP, and that model's own manual says that PV can wake the battery. An 18kPV is made to run without one, so
  PV should bring it up. Nothing found says if the grid alone does.
- **Emergency stop:** where the 12 V is the rapid-shutdown supply, pressing it takes the dongle down too.
- **Not known:** if the 12 V dips during a transfer; if the 12 V of each model is one supply or several; if a unit with an empty battery starts from the grid alone, with HR 43 still low.

## Bench test

1. Small load, battery well above the cut-off. Record HR 24, 43, 45 (XPs: HR 105, 120, 169). HR 21 bit 0, off-grid output, must be on.
2. Scope on the EPS and on the 12 V.
3. Leave the grid. Expect IR 0 = `0x40`, `0xC0`, `0x80` or `0x88`, IR 20 and 23 at 240 V and 60 Hz, and IR 15 still reading the grid. Compare with opening the breaker.
4. Restore, and check IR 0 and the phase at the moment of closing.
5. Later, on purpose: stay until the cut-off, and log the 12 V. Then try a start from the grid alone.

Not covered at all: GridBOSS, parallel units, AC-coupled PV, generators, and other firmware versions.

## How it was run

`tools/dsp_emu.py` with the images below, one-off scripts on top. Each pass called the grid check and then the state machine, with the grid's voltage and frequency written to RAM.

| Image | Grid check | State machine | State |
|---|---|---|---|
| 18kPV `fAAB-xx1C_Para375_20240619` | `0x8d3b6` | `0x929de` | `0x10428` |
| 18kPV `fAAB-xx2B_Para375_20260928` | `0x8ec86` | `0x97c34` | `0x107e4` |
| XR 60 `FCAA-xx09_DSP_260715` | `0x8e652` | the handler of each state, such as `0x9aa7b` for `0x10` | `0x12814` |

Set by hand: the synced flag, the "DC bus ready" and insulation flags, and the battery's permission. Power-flow routines were skipped. On 2B the settings were written to the DSP's RAM, not
sent through App 2A.
