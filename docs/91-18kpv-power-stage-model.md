# 18kPV: how the bench models the power stage

The `18kpv` bench ([docs/89](89-18kpv-linked-emulator.md)) runs the factory ARM and DSP firmware.  The firmware switches transistors and measures what
happens.  On the bench there are no transistors, so a small calculation has to stand in for the parts between the battery and the grid.  This note
is about that calculation: what is in it, why, and how far to trust it.  It is in `stage()`, `output()` and `adc()` of
[`tools/dsp18k_link_native.c`](../tools/dsp18k_link_native.c).

**All of it is emulated.**  A real unit's history agrees where it can be compared ([below](#what-supports-it)).  Addresses are from DSP `1C`.

## Why it is needed

The DSP controls power by watching the DC bus.  At first the bench had a bus of 400 V that never moved.  The firmware then got no answer to what it did, and
kept raising the power, about 140 W more each second, until something else such as the export limit stopped it.  No power setting could be tested.

With a bus that reacts, power settles where the settings say.

## What is connected where

```
 battery ── transformer stage ── lower bus ──[ 1 mH ]── main bus ── inverter ──[ 0.5 mH ]──┬── 2 relays ── grid
  52 V         PWM 7-9            315 V       PWM 6     400 V │     PWM 1-4                │
                                                          [ 3 mF ]                     [ 20 µF ]
                                                              │                            │
                                                          bus minus                     neutral
```

- The right part, from the inverter's inductor on, exists twice: L1 and L2, each against neutral.
- The house load is a resistor, half on each leg.  The transfer switch (GPIO87) puts it on the grid or on the inverter.  It isn't in the drawing.
- **The inductors and capacitors aren't loads.**  They take energy and give it back.  What does use power is the house load, the losses, and a leak of
  under 2 W on the main bus.

| part | what it does | value | from |
|---|---|---|---|
| Transformer stage | makes the lower bus from the battery, with fixed timing | 6.05 times the battery, less 0.064 V per battery A | real unit |
| Battery-side inductor | carries current between the two buses, either way | 1 mH | ❓ guess |
| Main bus capacitor | the store between battery and inverter | 3 mF | ❓ guess |
| Inverter inductor and capacitor | turn the switching into a sine | 0.5 mH, 20 µF per leg | ❓ guess |
| Losses | 1.5 % in each of two stages, 3 % together | | real unit |
| Filter of the grid measurement | delays what the DSP sees of the grid | 0.2 ms | ❓ guess; the DSP's relay test fails at 0.1 ms |

## The PV inputs

```
 string ──┬──[ 1 mH ]── boost stage ── main bus          three times: PV1 on PWM 10 A, PV2 on PWM 10 B, PV3 on PWM 12 B
      [ 100 µF ]
```

- **A string is a curve:** `I = sun × (1 − exp((V − open) / (0.06 × open)))`, with the current when shorted (`sun1` to `sun3`) and the open voltage (`pv1` to `pv3`) as inputs.  Its
  peak is at 0.84 of the open voltage.  A real module's curve is a bit different, and shade on part of a string isn't in it.
- The parts are guesses, as above.  The current is measured on ADC B3, D3 and A5, 88.3 counts per A by the firmware's own scale.  The boost stage's loss is the same 1.5 %, so that 97 % of the
  PV power leaves the inverter; the real unit has 97.1 % (median of 27 samples).
- With more voltage on a string than on the bus, the stage's diode lifts the bus.  Real strings do that too.
- **The insulation test** runs in standby before the PV is used, while HR 21 bit 12 is on, but not when PV joins an inverter that already runs ([Q151](31-factory-quirks.md)).  GPIO93 and then GPIO92 ties one side of the PV to earth, 2.5 s each, and ADC B1 (first set) moves.  From the
  difference the DSP calculates a resistance (`0x8e25e`).  The model gives it a difference that fits its formula, so this tests what the DSP does with the result, not the measurement.  Under 500 in its
  own unit, five times running, is W020 after 40 s.  Then it tries again only after 30000 passes, about 500 s (emulated since: 493 s).

**The DSP's own search for the most power works on this** (how: [docs/94](94-18kpv-mppt-and-pv-headroom.md))**.**  With 10 A and 425 V open it ends at 3370 W and 355 V in about 45 s, and that is the top of the curve.  When the sun falls to two thirds it is back
at the top in a few seconds.

## One step

A switching period is 50 µs.  The DSP's control loops run twice in it, and each half is calculated in five steps of 5 µs:

1. **Read what the firmware just set:** the compare registers of the PWM units, whether an output is forced off or tripped, and the relay pins.
2. **Inductors:** the voltage across one changes its current: `ΔI = V / L × Δt`.
3. **Capacitors:** the current left over changes the voltage: `ΔV = I / C × Δt`.
4. **Give it back as measurements:** voltages and currents become ADC counts, with the scales the firmware itself uses, on the inputs its multiplexer has
   selected.

Transistors aren't switched one by one.  A switch that is on for 30 % of a period counts as 30 % of its voltage all the time.  The
control loops see the same, and it is much faster.

Two details needed care:

- **The battery side works in both directions.**  PWM 6 has two switches: compare A lifts the lower bus to the main bus (discharge), compare B brings the main bus
  down to the lower one (charge).
- **With little current it comes in pulses.**  It then falls to zero in each period, and the plain average would be wrong: it gives no current at all
  for a short pulse.  In the soft start the pulses are what lifts the bus, and with the plain average it stuck at 390 V and the inverter never started.  So the
  model calculates the current of one pulse and uses that as the least.

The size of the bus capacitor says how fast things go: 2 kW too much is 5 A at 400 V, which moves 3 mF by 1.7 V per millisecond.

## What it showed: who holds the bus

Both the battery stage and the inverter can hold the bus.  Which of them does depends on the direction:

| | mean of the bus | the battery stage's current target (`0x815a`, `0x8166`) |
|---|---|---|
| Standby | 399.8 V | near 0 |
| Charging, 2 kW | 399.9 V | 0.245, limit (`0x815e`) 1.009 |
| Discharging, 700 W | 394.87 V | at its limit (`0x815c`), 0.089 |
| Discharging, 2 kW | 394.87 V | at its limit, 0.264 |
| Discharging, 5 kW | 394.87 V | at its limit, 0.676 |

(1.0 is about 151 A of the battery.  The bus is a mean over 0.3 s, one sample per ms.)

- **Charging:** the battery stage holds the bus at 400 V.  It takes what the inverter brings in from the grid, and the inverter's part decides how much that is.
- **Discharging:** the battery stage wants 400 V as well, but always runs into its current limit.  So that limit sets the power, and the bus sits lower, at the same 394.87 V at any power.
  Something else must be holding it there, and only the inverter is left.  ❓ That is by exclusion: its regulator wasn't looked up in the code.

A real unit's bus shows the same step from 400 to 395 V when the battery feeds it, so this is very likely the reason there too, and not sag from the load.

With PV there is a third level:

| | bus here | on the real unit |
|---|---|---|
| Charge first: the PV only charges, the house is on the grid | 394.7 V | 394.6-394.9 V, 70 samples |
| PV also feeds the house or the grid | 399.7-399.8 V | 399.8 V in the middle, 129 samples with the row below |
| More sun than can go anywhere, so the PV is held back | 404.7 V | 404.7-405.1 V, the 7 samples at 12 kW and more |

## What supports it

- **Not fitted, and right:** the real unit reports 399.4-400.3 V in standby and 394.5-395.9 V in nearly every sample with the battery giving 0.7 to 7.6 kW.  The model gives the
  two values above.
- **The three levels with PV** are the DSP's too, and all three are in the real unit's history.
- **Fitted, so no evidence:** the lower bus and the efficiency.  They come from that same history.
- **The targets don't hang on the guesses much.**  Two other sets of parts were tried:

| bus capacitor, battery-side inductor | self use, 2 kW load | charging, HR 66 = 2 kW (IR 17) | forced discharge, HR 82 = 2 kW |
|---|---|---|---|
| 3 mF, 1 mH (used) | follows the load | 2006 W | 2.0 kW |
| 6 mF, 0.6 mH | follows the load | 2008 W | 2.0 kW |
| 1.5 mF, 2 mH | follows the load | 2007 W | reached 2.0 kW, then sagged to 1.9 kW |

The inverter's inductor and capacitor weren't varied.

## How far to trust it

| fine for | not for |
|---|---|
| power that has settled: targets, limits, who covers the load | ripple on the bus, and how deep it dips |
| which state the unit is in, and why | times that depend on the parts, such as the gap in an outage: 5.6 s before and 7.6 s after this change for an outage in the soft start |
| warnings and faults that come from values or time | faults from peaks of current or voltage inside a switching period |

Not in it: a generator, units in parallel, a battery whose voltage moves with the current, inductors that saturate, and the temperature of the parts.

## Better numbers

- The marking on the main bus capacitors would replace the most important guess.  ⚠️ They can hold a dangerous voltage long after the unit is off.  Only somebody qualified
  should look, and only in a unit that is open anyway.
- A trace of IR 38 during a load step says less than one would hope: the Modbus values are too slow for milliseconds.
