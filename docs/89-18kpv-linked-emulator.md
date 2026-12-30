# 18kPV: ARM and DSP running together

[`tools/dsp18k_link.py`](../tools/dsp18k_link.py) boots the factory ARM (`FAAB-1Bxx_20240528_App`) and DSP (`fAAB-xx1C_Para375_20240619`) from reset and joins
them over their serial link, with a grid, a battery, a load, a display and the safety CPU around them.  It is the 18kPV's version of what
[docs/85](85-12000xp-grid-switchover.md) describes for the 12000XP, and the `18kpv` bench in [docs/87](87-test-benches.md).

**Everything here is emulated.  Nothing was compared with a real unit yet.**  This pair was chosen because we have Monitor Center history from a unit
that ran it, though no Modbus trace of the bus itself.  Addresses are from these two images.

```
python3 tools/dsp18k_link.py            # on grid, an outage, off grid, the grid's return
make test-benches BENCH=18kpv           # what every bench must do, with two live EG4 batteries
make test-18kpv-link                    # what is particular to the 18kPV
```

## What it does

| | seen |
|---|---|
| From switched on to grid relay closed (HR 23 and 24 = 5 s) | about 8 s |
| From there until the inverter runs | **33 s**: the DC bus starts softly, one step in 0.1 s, 330 steps |
| Outage after that | the grid relay opens after 33 ms, the inverter starts 18 ms later (one case, at one phase of the grid) |
| Outage before the soft start is done | the output is dead for about 7.6 s (one case, 8 s after the relay closed) |
| Grid back, HR 23 = 5 s | relay closed after 5.9 s, IR 0 says on grid 3.6 s later |
| Rapid shutdown, pin PD3 high | everything stops after 8 s, on grid and off, and both batteries get the order.  Released, it restarts by itself |
| Discharge to the grid ordered | in the runs so far 20-26 s until power flows, 12-14 of it the wait of HR 23 and the residual current test, 8.5 the relay test.  Then about 140 W more each second, up to HR 82 |
| HR 82 = 2 kW, no load | the battery gives 2.0 kW, 1.9 kW of it leaves the inverter |
| Charging, HR 66 = 2 kW | IR 17 = 2006 W from the grid, 1.87 kW into the battery, on top of the house load |
| AC charge and forced discharge off, 500 / 2000 W load | the battery covers it: 0 W in and out at the grid line, after about 5 / 15 s of rising |
| Export limit HR 103 = 2 kW, 1000 W load | IR 26 = 1981 W, steady |
| Off grid, 1000 / 3000 / 6000 W load | IR 24 = 997 / 3012 / 6036 W, IR 11 (from the battery) = 1070 / 3209 / 6454 W |

The efficiency in all of these is our assumption (97 % in each of two stages), so they show that the registers mean what we think, not how efficient the unit is.
The 8 s of rapid shutdown are 400 passes of an ARM routine (`0x800d37c`).  The pace of that routine comes from the emulator's timing; the 12000XP needs 0.2 s.

## Worth knowing

- **A new HR 0 needs a restart.**  The ARM accepts it only while the unit is not running.  Then it tells the DSP not to run until it has been off and on again.
  IR 0 says standby, without a fault.
- **HR 0 also puts HR 23 and 24 back to 300 s**, up to a second or so later, over anything written in between.  Write HR 0 first, then wait.
- **A battery voltage that falls in one step** (12 V at once) gives a bus short circuit, E014.  It shows only in IR 6 bit 5, as
  [docs/74](74-18kpv-status-words.md) says, and IR 0 says standby.  It didn't clear in 40 s without a grid; with the grid back the relay closed after 2.6 s.
  A battery sagging at 2 V/s doesn't do this.
- **W007 is the display** on this model: 1000 polls without an answer, about 50 s, and gone with the first good frame (`0x803a544`, `0x803a4d6`).
- **W009 is one of four fan inputs**, PD12 to PD15 (`0x8014030`).  Low means turning.  While the fans are off they must be high, or IR 105 bits 12-15 come, then W009;
  at full speed it is the other way round (bits 8-11).
- **A low battery stops the discharge only after 100 s** (W026, IR 63 bit 10): 6000 mains cycles below the limit, counted at DSP word `0x1142a`.  Up to DSP
  `17` it was 1.7 s ([change log](changelog/18kpv.md#dsp-18-from-17)).  Seen with 39.5 V off grid, with discharge by voltage and by charge level: 100.3 s.  It counts back as slowly before the unit
  restarts.
- **Before it feeds in, the DSP tests its residual current sensor and two relays** between the inverter and the grid (GPIO90 and 64).  A test current (GPIO91) must move the
  sensor's reading by 20 to 80 of its units.  Then the inverter follows the grid with first one, then the other relay closed: at least 15.0 V must be left across the two, and less than
  that once both are closed (`0x8e527`, `0x8e341`).  Off grid both stay open; GPIO87 puts the load on the grid or on the inverter.
- **Residual current isn't watched for the first 3000 mains cycles**, 50 s, that the inverter runs (`0x8c0e1`).  If the sensor's test fails it isn't watched at all, and the unit feeds in all the
  same: only IR 6 bit 0 is set ([Q56](31-factory-quirks.md)).
- **HR 103, the export limit, is refused while export is off** (HR 21 bit 15).
- **W016 just means no grid.**  It is there whenever the unit is off grid.
- **E017, a silent safety CPU**, stops the inverter in under 2 s.  The grid relay stays closed.
- The Modbus port is read only every 500 ms.
- Grid charging starts only if the lower DC bus is within 5 V of six times the battery voltage (`0x99ac0`).

## The model

| part | how |
|---|---|
| DSP | C28x core in Unicorn, and the CLA (its second processor, for the control loops) in [`dsp18k_link_native.c`](../tools/dsp18k_link_native.c).  The CLA's flags follow TI's SPRUHM8 |
| Output | an inductor and a capacitor for each leg, fed by the PWM registers.  **Part values are guesses**, good enough for a clean 120 V sine |
| Measurements | the ADC scales come from the firmware's own arithmetic, and from what Modbus then shows |
| Safety CPU | sends four temperatures and the grid voltage every 200 ms.  **That interval is a guess** |
| Display | a memory that can be written and read ([docs/wiring](wiring/ARM-LCD-panel.md)); nobody touches it |
| Batteries | the same live EG4 firmware as on the 12000XP bench |
| Grid line | clamps on L1 and L2, ADC A2 and B2 in the third set of inputs, 15.9 counts per A with the ratio in HR 110 bits 5-6 = 0.  App `2A` starts with 1 there and reads 2.9 times as much |
| Grid measurement | goes through a filter of 0.2 ms, **a guess**: the voltage that the relay test looks for comes from that delay, and 0.06 and 0.1 ms were too little |
| DC bus and battery stage | a capacitor, and an inductor between it and the lower bus (6 times the battery voltage), driven by PWM 6: compare A discharges, B charges.  **Part values are guesses**: with half and with double the capacitor, and 0.6 and 2 mH, the same targets are reached, except that one of the two let a 2 kW discharge sag to 1.9 kW |
| Missing | PV power, generator, units in parallel.  The battery voltage doesn't move with the current |

## Open

- Compare with the Monitor Center history, and with a bus trace when there is one.
- Other versions run, and which pairs fit is in [docs/87](87-test-benches.md#another-inverter-firmware).  Beyond getting on grid and the regressions there, only this pair is tested.
- DSP `2B` wants the three PV current inputs at 0 when it starts.  Which PV input is which is concluded from their order.
- **A forced discharge that reached its stop doesn't start again** in the model, though the stop was moved back below the battery's level: not in 160 s, by voltage or by charge level, with `1B`/`1C`; by
  voltage also with `2A`/`2B`.  Switching HR 21 bit 10 off and on didn't help either.  The ARM doesn't set bit 1 of DSP word `0x11543` again, and IR 6 stays at 0x0600.  ❓ Firmware or model isn't known.