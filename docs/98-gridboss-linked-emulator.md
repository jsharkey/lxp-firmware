# GridBOSS: running it alone, and with an 18kPV and its batteries

[`tools/gridboss_link.py`](../tools/gridboss_link.py) boots the factory GridBOSS App (`IAAB-16xx_20250925`) from reset and puts a site around it: grid, generator, loads, and an
18kPV with two EG4 batteries.  It does for the GridBOSS what [docs/85](85-12000xp-grid-switchover.md) does for the 12000XP and [docs/89](89-18kpv-linked-emulator.md)
for the 18kPV.  The benches `gridboss` and `gridboss-alone` in [docs/87](87-test-benches.md) are made from it.

**Everything here is emulated.**  Nothing was compared with a real unit.  Addresses are from App `16`.

```
python3 tools/gridboss_link.py                  # the site: an outage and the grid's return
make test-gridboss                              # its suite; GRIDBOSS=14 for another version
make test-regressions BENCH=gridboss GRIDBOSS=16        # known bugs, with an inverter; BENCH=gridboss-alone: those that need none
```

## Why it has its own tests

A GridBOSS isn't an inverter.  It has one processor, an ARM, and no DSP: it samples voltages and currents itself, some 320 times per mains cycle, and
drives the relays.  It makes no power and has no battery.  So the tests for every inverter ("the output is fed", "the battery's voltage arrives") don't fit it, and
it has two benches of its own:

| bench | what is on it | good for | cost of a simulated second |
|---|---|---|---|
| `gridboss-alone` | GridBOSS, grid, loads | measuring, protection, Modbus, ports | about 2 s |
| `gridboss` | GridBOSS App `16`, 18kPV App `25` and DSP `25`, two EG4 batteries | outages, hand-over, what depends on the battery | about 2 s |

The site runs five processors on their own firmware: the GridBOSS's ARM, the inverter's ARM and DSP, and one ARM in each battery.

```
 grid ─────┬─── grid relay ──┬── busbar ──┬── backup loads
           │                 │            ├── ports 1 to 4 (relays)
 non-backup loads            │            └── the 18kPV's GRID terminal ── 18kPV ── 2 EG4 batteries
 generator ── its relay ─────┘                 (its LOAD terminal is empty)
```

Between the GridBOSS and the 18kPV is the parallel cable: CAN at 500 kbit/s, and two wires that matter here.

| wire | from, to | what it does |
|---|---|---|
| "switch over" | 18kPV GPIO60 to GridBOSS PC6 | pulled low by the inverter when it hands the busbar back; the GridBOSS closes its relay at that moment |
| "cycle starts" | GridBOSS PD15 to 18kPV GPIO58 | low at the start of every mains cycle, so that the inverter's wave can follow the grid while it is off it |

✅ Both were seen working from both ends: without the second one the inverter stops with a fault (IR 61 bit 13, `SynTrigLoss`), and the relay's coil follows the first within a millisecond.

## What it does

App `16` with HR 24 at 5 s, unless it says otherwise:

| | seen |
|---|---|
| Start | on grid 13 s after the inverter's start, no fault or warning on either side |
| Outage with 5 to 6 kW of backup load | the grid relay opens after 14 ms, the busbar has voltage again after less than 40 ms, and the inverter holds 240 V |
| During it | non-backup loads are dark; the batteries give the load's power and the losses |
| Grid back | about 5 s of checks, then HR 24; the inverter pulls its wire low, the relay closes 10 ms later, and the inverter is on grid again some 5.5 s after that |
| Cable pulled | W000 on the GridBOSS, which stays on the grid.  The inverter stops with a fault.  Plugged in, both recover by themselves |

**Apps `11`, `13`, `14` and `16` all boot and get on grid with the same 18kPV**, without a fault.  These are all the versions we have.

## Setting it up

- **HR 226 bit 10 ("Grid Boss") on the inverter sets its HR 23 and HR 24 to 300 s.**  Written after it, they stay at what you want.
- **The first connection waits the inverter's own HR 23.**  The GridBOSS says "the wait is over" only after an outage, not at a start.
- **Off grid the 18kPV keeps its bypass relay (GPIO87) closed**, other than without a GridBOSS: that is how its power gets to the GRID terminal and the busbar.
- On the GridBOSS, a smart load needs a mode (HR 20) and its enable (HR 229), and with a schedule also a time window (HR 270 on).

In a test, the grid and the loads belong to the GridBOSS:

```python
def test_something(k):
    g, u = k.gridboss, k.inverter
    g.grid, g.backup = 0, 5000                  # V, W; also nonbackup, generator, smart(port, watts), each for both legs or as (L1, L2)
    k.run(2000)
    g.closed["grid"], g.busbar, g.moves()       # contacts, V now, when each relay moved
    g.read(4, 1, 9), u.read(4, 0, 8)            # each has its own Modbus port
    k.cable = False                             # pull the parallel cable
```

## What was modelled, and how sure it is

The board is in [`tools/gridboss_native.h`](../tools/gridboss_native.h): timers, 14 measuring channels, zero crossings and relays.

| part | value | from |
|---|---|---|
| Which channel measures what, and its scale | the readings match what is applied within about 1 %, for each leg and terminal | firmware.  For the ports: over its limit, a channel opens its own port's relay |
| Leg | PE6 set = L2 | firmware |
| Relays | grid PE11, generator PE13, ports 1 to 4 PE8, PE7, PE15, PE14 | firmware |
| Time of a contact | 10 ms, both ways | ❓ guess |
| Speed of the processor | 2 clocks per instruction | ❓ chosen: with 3 the interrupts leave no time for the system tick |
| Zero crossing inputs | exact, without delay | ❓ guess, see below |
| Loads | resistors, half on each leg | simplification |

**Not there:** current limits of breakers and wires, neutral, inrush, more than one inverter, a second GridBOSS, the display's LEDs, and the generator's start contact (its voltage
and relay are).

## Open points

- ❓ **The relay closes with the two waves 15.6° apart** (up to 90 V across the contacts), always the same.  The GridBOSS starts its "cycle starts" pulse about 12° (0.56 ms) before the
  grid's zero crossing in the model.  A likely reason is that the firmware makes up for a slow zero-crossing detector, which the model doesn't have.  It can't be decided from the
  firmware; an oscilloscope on a real unit could.  The test allows 20°.
- ❓ **An inverter whose "Grid Boss" setting is switched off while it runs** gave no E004 within 22 s.  A restart after it wasn't tried.
- **Not run:** a generator on the site, rapid shutdown through the GridBOSS, a 12000XP or 6000XP behind it, and the update of its firmware.

## Regressions

Eight known changes from the [change log](changelog/gridboss.md), each run on the versions around it ([`tests/test_regressions_factory_only.py`](../tests/test_regressions_factory_only.py)).
**All eight tests catch the bug on the old version and pass on the repaired ones.**  They are listed in [docs/87](87-test-benches.md#regressions).

Two of them ran with both units together for the first time, and confirm what the change log had from reading the code: the inverter does use the GridBOSS's "wait is over" (App `14`), and PC6
is the inverter's switch-over wire.  The time until the inverter is on grid is about 5.5 s, not the 3 s that was read from the code.

Known changes that aren't tested yet, and why:

| change | why not |
|---|---|
| A remote generator start of more than 21 minutes never ends (up to App `13`) | it takes 22 simulated minutes, over half an hour each |
| A busbar trip stays when its protection is switched off (App `14` and `16`) | no version repairs it, so there is nothing to compare with yet |
| Over-current faults clear by themselves (from App `13`) | takes more than six simulated minutes |
| Update files for other devices are taken (up to App `14`) | needs the upload protocol on this bench |
| Function 0x10 without serial numbers (App `11`) | no version answered the frames tried at this port |
