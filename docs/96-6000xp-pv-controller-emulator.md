# 6000XP: the PV controller's own firmware on the bench

The 6000XP has a third processor, for the solar input: an STM32G0 with the `CBAA` firmware ([docs/13](13-mppt-controller.md)).
[`tools/pv_sim.py`](../tools/pv_sim.py) boots it from reset, and [`tools/dsp6k_link.py`](../tools/dsp6k_link.py) joins it to the App, so on the `6000xp`
benches ([docs/87](87-test-benches.md)) **all three processors run their factory code** ([docs/95](95-6000xp-linked-emulator.md) has the other two).

**Everything here is emulated**; nothing was compared with a real unit.  The panels, the coils and the DC bus are our own model; where the power goes is in [docs/100](100-6000xp-power-stage.md).

```
python3 tools/pv_sim.py 350 300             # alone, two strings of 350 and 300 V: the start and the search for the best point
python3 tools/dsp6k_link.py 3000            # all three: sun, a load of 3 kW, an outage, the grid's return
make test-6000xp-pv
make test-benches BENCH=6000xp PV=1E ARM=15 DSP=15
```

## What it does ✅ emulated

App `12`, DSP `12`, controller `1C`, two strings of 350 V and 300 V open, 12 A shorted:

| | seen |
|---|---|
| Version and model | HR 9 low byte `1C`; its frames carry `CBAA`, and the App has no warning |
| Sun comes up on grid | power after about 6.6 s: a wait of 5 s, then a soft start of 0.7 s.  IR 0 goes from `0x10` to `0x14` |
| Search for the best point | 87 % of what the model's strings can give after 25 s, 5.5 kW, and slowly rising: about 6 kW together after 40 s |
| Less wanted than the sun gives | the bus rises to 10 V above what the App asks for and stays there; the strings give what is taken |
| Outage | the strings go on.  The App now asks for about 23 V less (386 instead of 409 V).  IR 0 = `0xC0` |
| Rapid shutdown | the strings stop 0.3 s after the button; back by themselves after its release |
| Its cable cut | it stops on its own after 5 s, and the App shows E017 |
| First sensor at 92 °C | strings off after 1.5 s, E025 and W013; it goes on when cool |
| Overcurrent input of string 1 | strings off within 20 ms, E024 follows |
| Insulation check (HR 21 bit 12) | below |

All seven versions from `16` to `1E` boot and answer.  These sets of about the same age start the strings and keep them in an outage (App/DSP/controller): `0A`/`0A`/`16`,
`0C`/`0E`/`18`, `10`/`11`/`1A`, `12`/`12`/`1C`, `15`/`15`/`1E`.

## Worth knowing

- **The PV power on Modbus isn't the controller's** ✅ emulated.  The sum of IR 7 and IR 8 comes from the DSP's balance of the other powers; only the split between them follows
  the controller.  With power flowing through the DSP's sensors ([docs/100](100-6000xp-power-stage.md)) the sum is right within 300 W.
- **The insulation check goes through all three.**  With HR 21 bit 12 on and PV voltage present, the DSP orders it in standby, the App passes it on, and the controller connects a resistor to
  one side of the bus and then to the other (3 s each).  At 60 kΩ it measured 59 kΩ, tried five times (45 s) and stopped with W020 and IR 523 bit 7.  Its limit is 100 kΩ.
  With good insulation it passes after the first (9 s) and IR 523 bit 6 is set.
- **On grid already, the sun coming up starts the strings without that check** (DSP `12`): it was seen only on the way out of standby.
- **It starts at 120 V and runs down to 100 V** for each string (read in the code).
- **A string of 560 V trips the unit**: with the converter off, current still flows through its diode into the bus, which then goes over its limit.  The strings can't stop that.

## The model

| part | how |
|---|---|
| Processor | Cortex-M0+ at 64 MHz in Unicorn, 20,000 instructions a millisecond, where the chip has 64,000 cycles.  The App starts directly, without the bootloader; `1E` comes without one |
| Switching tasks | five tasks and a small switcher of its own, on SysTick and PendSV, with separate stacks |
| Control loop | TIM1 makes a 30 kHz PWM and triggers eight ADC readings at both ends of each period; every fourth time DMA raises the interrupt, so 15,000 a second |
| Readings | PV1 and PV2 volts, bus, PV1 and PV2 amps, two temperatures, insulation.  One count is 1253/1024 of 0.1 V, or 625/1024 of 0.01 A |
| Strings | current flat up to a knee, best power at 85 % of the open voltage |
| Converters | coil 1 mH, capacitor, diode; averaged over a period |
| DC bus | 2 mF, shared with the DSP's converters ([docs/100](100-6000xp-power-stage.md)).  Alone (`pv_sim.py`), `state.takes` watts are taken from it, 8000 unless set |

A second costs about 0.2 s more than with the stand-in.  Where the image is missing, or with
`PV=stand-in`, class `PvController` answers for the controller as before; a test can use it to send any fault, warning or version.

### Pins of the controller

From the code, and by trying them ✅ emulated, except where marked:

| pin | what |
|---|---|
| PA9, PC13 | hardware overcurrent, low = fault |
| PB9 | the fan's feedback, high = trouble while it should turn (static) |
| PB11, PC7 | the two resistors of the insulation check |
| PC9 | low = the insulation check is fitted 🟡; which a real board has isn't known |
| PD2-4 | board variant, 0 to 7; 0 here ❓ |

## Left out

The bootloader and an update over the link, and the fan.
