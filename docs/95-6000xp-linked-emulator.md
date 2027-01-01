# 6000XP: ARM and DSP running together

[`tools/dsp6k_link.py`](../tools/dsp6k_link.py) boots the factory ARM (`ccaa-xx12xx_comm_250806`) and DSP (`CCAA-xxxx12_dsp_251010_3`) from reset and joins
them over their serial link, with a grid and a battery around them.  The PV controller runs its own firmware as well: [docs/96](96-6000xp-pv-controller-emulator.md).  Load, charging and solar power: [docs/100](100-6000xp-power-stage.md).  It is the 6000XP's version of what
[docs/85](85-12000xp-grid-switchover.md) describes for the 12000XP and [docs/89](89-18kpv-linked-emulator.md) for the 18kPV, and the `6000xp` benches in
[docs/87](87-test-benches.md).

**Everything here is emulated**; nothing was compared with a real unit.  Addresses are the chip's own, so other versions run too.

```
python3 tools/dsp6k_link.py                     # on grid, an outage, off grid, the grid's return
make test-benches BENCH=6000xp,6000xp-lead-acid # what every bench must do, with two live EG4 batteries and without
make test-6000xp-link                           # what is particular to the 6000XP
make test-regressions BENCH=6000xp ARM=15 DSP=15
```

## What it does

App `12` and DSP `12`, 240 V 60 Hz, a 52 V battery:

| | seen |
|---|---|
| From switched on to grid relays closed | about 9.6 s, no fault or warning.  The firmware charges both buses first |
| Outage | relays open after 1.8-3.9 ms, the inverter starts 4.7 ms later: **6.5-8.6 ms** in all (16 phases of the grid, without load and with 3 kW) |
| Grid back | relays closed after 0.5 to 1.5 s: first the output turns into phase with the grid, to within 30° (four angles tried, up to 180°).  [Not if the ARM is silent](31-factory-quirks.md) (Q148) |
| Rapid shutdown, pin PB4 low | everything stops after about 0.3 s, on grid and off, and both batteries get the order.  Released, the output is back after 1.4 s |
| Grid voltage, wide range | stays on grid at 95 and 278-280 V.  At 85 and 286 V it leaves after 0.2 s, at 60 V or less and 290 V or more within 10 ms |
| Grid frequency | stays at 55.5 and 64.8 Hz, leaves after 0.2 s at 54.5 and 65.4 Hz |
| Lead-acid battery running down off grid | warning IR 63 bit 10 at 44 V, output off at 42 V (steps of 0.5 V, 3 s each), and it restarts by itself at 52 V |

**Every released pair gets on grid here without a fault**: `0A`/`0A`, `0B`/`0B`, `0B`/`0C`, `0C`/`0D`, `0D`/`0E`, `10`/`11`, `12`/`12`, `14`/`12`, `14`/`14`, `15`/`15`.  So do the mixes `12`/`0D`,
`12`/`11` and `15`/`11`, which have [other problems](changelog/6000xp.md#skipping-mixing-and-going-back).  With DSP `12` and an App before `12`, the unit stays in
standby without any fault; `bench.py` refuses those pairs.

## Worth knowing

- **Without the PV controller there is E017** after about 5 s (IR 61 bit 1).  The grid still feeds the output, the inverter stops.  The fault goes
  when its frames come back.
- **W008 is about the PV controller too**: its frames carry a model code.  The real one sends `CBAA`.  Of five spellings tried, `CCAA`, `ccaa` and `CBAA`
  pass, `CCAB` and `FAAB` give the warning.  The exact rule wasn't looked up ❓.
- **The output switch is PC13** (high = on), as on the 12000XP.  Without it the unit never leaves standby and nothing says why.
- **The DC bus has to be in a window before the unit starts**: at least 10 V under the DSP's own target (414.7 V with a 52 V battery), and not above about 426 V.  This was found
  with a bus held by hand; now the firmware brings it there.
- **The nominal voltage HR 90 is 220 V after a reset**, so off grid a factory-fresh unit makes 2 x 110 V.  `on_grid()` sets 240.
- **DSP word `0x9BF3` says where the start decision stopped** (DSP `12`): 6 = the bus isn't ready, 20 = on grid.
- **HR 227 after a factory reset** 🟡: the changelog says a new value is lost at the next restart until an older setting has been changed.  It was kept here in all the
  ways tried (HR 11 bit 1, or an empty settings chip; Apps `0D` to `15`).  What the difference is isn't known.
- **An outage in the middle of a switch-over**: DSP `15` repairs a case where the order to go off grid got stuck.  With `14` and with `15`, cutting the grid from 30 ms before to 57 ms
  after the relays closed, in steps of 3 ms, always gave an output again at once.  So one unit doesn't show it this way.

## The model

| part | how |
|---|---|
| DSP | F2803x class, 60 MHz, no CLA or DMA in use.  C28x core in Unicorn, peripherals in [`dsp6k_link_native.c`](../tools/dsp6k_link_native.c).  Its images need one instruction that the others don't have, `AND ACC,#16bit<<#16` ([`tools/dsp_unicorn`](../tools/dsp_unicorn/README.md)) |
| Fast loop | ePWM1 interrupts at zero and at the top of its count, 19.2 kHz each; ePWM7 once a period.  The first half takes the bus and battery readings, the second the output's voltages |
| Zero crossings | HRCAP2 for the grid, HRCAP1 for the generator.  The counter has 16 bits, so the overflows are modelled too |
| Measurements | 16 results, six of them through a 4-way switch on GPIO22 and 26.  Same scales as the 12000XP |
| Power | battery, two buses, inverter, load and grid: [docs/100](100-6000xp-power-stage.md).  The battery holds its voltage |
| PV | the controller with its firmware, strings and converters ([docs/96](96-6000xp-pv-controller-emulator.md)).  They charge the same DC bus |
| Generator | `gen` and `gen_hz` are wired to the inputs, but nothing was tried with them |
| One-time memory | TI's ADC calibration routine is replaced by a return |

### Pins found

DSP, from the code and by trying them ✅ emulated:

| GPIO | what |
|---|---|
| 20, 21 | grid relays, one for each leg |
| 12 | **neutral bond relay** (HR 226 bit 4) |
| 13, 15 | hardware faults, low = fault |
| 22, 26 | the measuring inputs' switch |
| 43 | hardware variant: high = 2, a board with the bond relay and the balancer for the bus halves (IR 22 low four bits) |
| 44 | battery reversed, low = yes; W015 with DSP `0D` and older |
| 6, 24, 16 | from the parallel cable, high with nobody on it (static) |

ARM: PB4 is the rapid shutdown input (low = pressed), PC13 the output switch.

## Left out

Parallel units, the generator, the clock and timer shortcuts (`k.clock()`, `k.skip()` skip the test on this model).
