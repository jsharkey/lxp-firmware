# XR 60: ARM and DSP running together

[`tools/dspxr_link.py`](../tools/dspxr_link.py) boots the factory ARM (`FCAA-07xx_M3_App_20260713`) and DSP (`FCAA-xx09_DSP_260715`) from reset and joins them
over their serial link, with a grid, a battery, solar strings and a load around them.  It is the XR 60's version of what [docs/85](85-12000xp-grid-switchover.md)
describes for the 12000XP and [docs/89](89-18kpv-linked-emulator.md) for the 18kPV, and the `xr60` benches in [docs/87](87-test-benches.md).

**Everything here is emulated**; nothing was compared with a real unit.

```
python3 tools/dspxr_link.py                     # on grid, an outage, off grid, the grid's return
make test-benches BENCH=xr60,xr60-lead-acid     # what every bench must do, with a battery that talks and without
make test-xr60-link                             # what is particular to the XR 60
make test-regressions BENCH=xr60 ARM=08 DSP=0B
```

## What it does

App `07` and DSP `09`, 240 V 60 Hz, a 104 V battery:

| | seen |
|---|---|
| From switched on to on grid and charging | about 10 s with HR 23 at 5 s, no fault or warning |
| Outage | relays open after 33 ms, the inverter starts 18 ms later: **51 ms** in all (one phase of the grid tried) |
| Grid back | relays closed after 5.9 s, on grid after 9.2 s |
| Rapid shutdown, pin PD3 | everything stops 8.2 to 8.3 s after it is pressed, on grid and off, with W006.  The battery gets the order on CAN `0x300` |
| Off grid | 2 x 120 V, up to 8 kW tried.  IR 24 and 11 agree with the model within 1 % |
| Self-use | the DSP tests its two relays, then the battery takes over the house.  Its power rises by about 330 W a second |
| Solar | three strings found their best point, after the insulation test |
| Lead-acid battery 0.5 V under HR 100 | W026 and output off after **100 s** (6000 mains cycles, DSP word `0x12672`), as on the 18kPV |
| Battery cable pulled, brand 3 | W000 (IR 62 bit 0) after 60 s, and the charge level is 0 |

Tried and on grid without a fault: `06`/`08`, `06`/`09`, `06`/`0B`, `07`/`08`, `07`/`09`, `07`/`0B`, `08`/`08`, `08`/`09`, `08`/`0B` (App/DSP), that is all nine mixes.  App `06` always
shows W007 after about 40 s, as it looks for a display that the XR 60 hasn't.

## Regressions

Five bugs from the [change log](changelog/xr60.md), each shown on the versions around it: [docs/87](87-test-benches.md#regressions).

## Worth knowing

- **A silent safety CPU goes unnoticed** ([Q147](31-factory-quirks.md)).  The 18kPV stops with E017.
- **HR 0 bits 6-7 name the model** (2 here).  With another value the App restarts itself.  App `06` restarts after every accepted write to HR 0, and every App after HR 203.
  Our ARM ends there; a test goes on with `k = k.restarted()`.
- **From App `08` on most settings are stored only after about 15 minutes**, so `restarted()` loses the ones written just before.  HR 0, 122, 203, 323 and 336 are stored at once.
- **App `06` ignores a battery of brand 3**, the unit's own.  Use brand 0, 1 or 6 with it.
- **IR 4 is 0.5 V more than the battery says** with a battery on CAN.  IR 107 is what the inverter measures.
- **The XR 60 wants the voltage in frame `0x356` in 0.1 V.**  The 48 V EG4 packs send 0.01 V; with that IR 4 overflows.  Tried with brands 0, 1, 3 and 6 🟡: we have no frame from a real XR 60 battery.
- **HR 27 takes 59.50 Hz on every App**, at 60 Hz.  The change log said that `07` ended that, and was corrected.  So was HR 223 on App `06`: it can be written once HR 222 is at least 5.0 V lower.

## The model

It is the 18kPV's ([docs/89](89-18kpv-linked-emulator.md), [docs/91](91-18kpv-power-stage-model.md)): same chip family, pins, measuring inputs and safety CPU frame.
[`dspxr_link_native.c`](../tools/dspxr_link_native.c) compiles that code with other numbers:

| | XR 60 | 18kPV | from |
|---|---|---|---|
| Lower bus | 3.025 times the battery | 6.05 | the DSP wants 3 and 6.  The exact ratio is half of the 18kPV's, which was measured on a real unit 🟡 |
| Link ARM to DSP | 38400 baud | 19200 | ARM set-up |
| Sensors of current, battery, bus, PV | other scales | | the DSP's own factors |
| Insulation test | constants 180 and 294 | 50 and 201 | DSP `0x93b1c` |
| Filter of the voltage across the relays | 0.3 ms | 0.2 ms | **a guess**: the relay test wants 15 V there while one is open |
| Lower bus and DC bus | a diode keeps the DC bus from falling below | not modelled | without it a unit that waits a minute drains its bus: E026 |

**The battery is a stand-in.**  The XR 60's battery is part of it, and we have no firmware of its BMS.  `Pack` sends the frames of EG4's 48 V packs once a second with the
numbers of a 32-cell, 280 Ah battery, and notes the shutdown order.  So the battery tests show how the App reacts, not how the battery does.

## Left out

Parallel units, GridBOSS, generator, AC coupling, arc-fault board, fans, the external meter, export, the serial numbers of the packs.  `k.skip()` moves the low battery count of DSP `09` only;
`k.clock()` skips the test.  The 300 s wait after a stop level ([Q145](31-factory-quirks.md)) wasn't looked for.
