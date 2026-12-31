# 6000XP: power through the linked bench

The `6000xp` benches ([docs/95](95-6000xp-linked-emulator.md), [docs/96](96-6000xp-pv-controller-emulator.md)) now move power: a load, the battery, the grid and two strings
of panels exchange it through the converters that the factory firmware switches.  So readings, limits, charging and overload can be tested.

**Everything here is emulated**; nothing was compared with a real unit.  What the firmware decides is its own; coils, capacitors, losses and panels are our guesses.

```
python3 tools/dsp6k_link.py 3000            # sun, a load of 3 kW, an outage, the grid's return
make test-6000xp-power
make test-regressions BENCH=6000xp
```

In a test: `k.dsp.load` in W, `k.dsp.battery` in V, `k.dsp.grid` in V, `k.pv.pv1` and `pv2` in V.  To read: `k.dsp.watts` (the battery gives; negative = it charges), `k.pv.watts`, `k.dsp.bus`.
`k.dsp.bus` can't be set any more: it follows from the powers.

## What it does ✅ emulated

App `12`, DSP `12`, controller `1C`, 52 V lead-acid battery, 240 V 60 Hz, AC First all day unless noted:

| | seen |
|---|---|
| Start with empty buses | the firmware charges the lower bus from the battery to 364 V, lifts the main bus, and closes the grid relays after about 9.6 s |
| Load of 3 kW on grid | all of it from the grid; IR 27 and IR 170 agree with the model |
| Sun, no load | the strings give 5.5 kW, 5.3 kW reach the battery.  IR 7 + IR 8 and IR 10 agree within 300 W |
| Sun and 3 kW of load, AC First | the grid feeds the load, the sun the battery |
| Outage with 2 kW | from the battery, about 2.1 kW with the losses; with sun, the strings feed the load and charge with the rest |
| 9 kW off grid | W028 (IR 63 bit 12) and the output stops after about 7 s |
| HR 101 = 20 A with sun | the battery gets 20 A.  The bus rises until the PV controller holds back, 10 V above what the App asks for |
| Battery at its charge voltage | no charging, and the strings give almost nothing |
| Charging from the grid, HR 168 = 20 and 60 A | 19.8 and 59.4 A |
| Export allowed (HR 110 bit 10, HR 21 bit 15, HR 103) | the sun's surplus goes to the grid first, up to 5.5 kW, then moves to the battery as its limit rises.  Tried once, no test |

Charging from the grid on this model goes by HR 21 bit 7, HR 120 and a time window (HR 68-69).  With HR 120 at 0 it didn't start.

## Two more old bugs, caught

Both in [`test_regressions_factory_only.py`](../tests/test_regressions_factory_only.py), from [the changelog](changelog/6000xp.md):

| test | fails on | passes on | what |
|---|---|---|---|
| `test_grid_power_limit_holds_while_charging` | `10`/`11`, `12`/`11` | `12`/`12`, `14`/`12`, `15`/`15` | HR 176 is accepted but does nothing: 5.7 kW from the grid with a limit of 3 kW |
| `test_charging_builds_up_in_seconds` | `0C`/`0C` | `0C`/`0D`, `0D`/`0E`, `15`/`15` | the charge current creeps up: 35 A of 80 after 16 s |

One that did not show: the changelog says that DSP `12` starts the strings from bypass without waiting for the insulation check, and `14` waits.  With 60 kΩ and the sun coming up on
grid, both started them.  The bench was on grid with the inverter running, not in bypass, so this is no evidence against the entry.

## The model

`output()` and `battery_side()` in [`dsp6k_link_native.c`](../tools/dsp6k_link_native.c):

```
battery ──[ PWM 3, x7 ]── lower bus ──[ coil, PWM 7 ]── main bus ──[ PWM 1, 2 ]──[ coils ]── output, load ── relays ── grid
                                                          │
                                              strings ──[ PV controller ]
```

| part | value | from |
|---|---|---|
| Battery to lower bus | 7 times | the firmware's own factor ✅ |
| Scales of all current and voltage inputs | | the firmware's ✅; the inverter's current scale is that of hardware variant 2 |
| Which way of the input switch has which current | output, generator, balancer, grid | read in the code, and the readings agree ✅ |
| Main bus | 2 mF | guess |
| Lower bus, battery stage | 0.5 mF, 0.4 Ω | guess; short pulses charge it weakly, which makes the soft start work |
| Coils | 1 mH battery, 0.5 mH each output leg | guess, as for the 18kPV ([docs/91](91-18kpv-power-stage-model.md)) |
| Losses | 1.5 % in the inverter, plus 0.4 Ω | guess |
| Load | a resistor, half on each leg | |
| Battery | holds its voltage at any current | |

- **The lower bus is a real part of the model**, IR 39.  It must charge up by itself: when it only followed the duty cycle, the firmware's soft start never ended.
- **DSP `0A` to `0D` drive the battery converter differently** ✅ emulated: both switches in turns, so its duty sets the bus.  From `0E` on, one is for charging and one for
  discharging.  The model tells them apart by the PWM's dead-band setting.
- **Two processors share the main bus.**  In each step the DSP runs first, then the PV controller gets the bus as it was and the current the DSP's side took.
- A simulated second takes about 0.6 s.

## What not to conclude

Times and amounts that follow from the parts (ripple, the exact bus voltage, efficiency, how fast a load step is answered) say nothing about a real unit.  Decisions of the firmware
(which source feeds what, limits, warnings, order of steps) are its own, but thresholds on currents rest on the scales above.

## Left out

The generator, parallel units, a load on one leg only, the balancer between the bus halves, a battery whose voltage sags, and motors or other loads that aren't resistors.
