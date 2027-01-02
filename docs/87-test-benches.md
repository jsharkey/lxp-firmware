# Choosing what a simulated test runs on

Eight named benches work ([`tools/bench.py`](../tools/bench.py)).  Everything under "Proposed" is a plan, open to change.  The harness itself is
described in [docs/85](85-12000xp-grid-switchover.md) (12000XP), [docs/89](89-18kpv-linked-emulator.md) (18kPV), [docs/95](95-6000xp-linked-emulator.md) (6000XP), [docs/97](97-xr60-linked-emulator.md) (XR 60), [docs/99](99-gridboss-linked-emulator.md) (GridBOSS), [docs/86](86-live-battery-firmware.md) (batteries) and
[docs/52 §10](52-parallel-operation.md) (parallel).

## Works now

| bench | inverters | battery |
|---|---|---|
| `classic` | 1 | 2 EG4 batteries with their own firmware |
| `lead-acid` | 1 | lead-acid, no BMS |
| `parallel` | 2, master and slave | one bank of 2 EG4 batteries, wired to the first inverter |
| `18kpv` | 1 18kPV, App `1B` and DSP `1C` | 2 EG4 batteries with their own firmware |
| `6000xp` | 1 6000XP, App `12`, DSP `12` and PV controller `1C` | 2 EG4 batteries with their own firmware |
| `6000xp-lead-acid` | the same | lead-acid, no BMS |
| `xr60` | 1 XR 60, App `07` and DSP `09` | its one battery, a stand-in without firmware |
| `xr60-lead-acid` | the same | lead-acid, no BMS |
| `gridboss` | 1 18kPV, App and DSP `25`, on a GridBOSS, App `16` | 2 EG4 batteries with their own firmware |
| `gridboss-alone` | none, only the GridBOSS | none |

The last two have their own suite, `make test-gridboss`, as a GridBOSS isn't an inverter ([why](99-gridboss-linked-emulator.md#why-it-has-its-own-tests)).  `make test-benches` leaves them out.

```
make test-benches                           # all of them
make test-benches BENCH=parallel            # one, or several with commas
make test-benches BATTERIES=3               # classic with one change
make test-benches MODEL=18kpv BATTERIES=0   # an 18kPV on lead-acid
make test-benches BENCH=parallel BATTERIES=1 PROTOCOL=lux
make test-bms-packs BATTERIES=3             # a suite about one bench, with one change
make test-gridboss GRIDBOSS=14              # both GridBOSS benches with another GridBOSS firmware
```

The fields are `MODEL` (`12000xp`, `18kpv`, `6000xp`, `xr60`), `INVERTERS` (1-4; only 1 except on the 12000XP), `BATTERIES` (0-16, 0 = lead-acid; the XR 60 has at most 1), `PROTOCOL` (`eg4`, `lux`), `BRAND` (HR 0 bits 10-14, if not the usual one), `ARM`, `DSP` and `GRIDBOSS` ([below](#another-inverter-firmware)), and for the 6000XP `PV`, a version of its PV controller or `stand-in` ([docs/96](96-6000xp-pv-controller-emulator.md)).  Each bench is booted once, up to 90 s, and kept in
`build/dsp_link`.

### Another inverter firmware

```
make test-benches ARM=06 DSP=08                 # versions, found in ../lxp-factory (LXP_FACTORY_DIR)
make test-benches BENCH=18kpv ARM=2A DSP=2B     # the 18kPV's, for the DSP chip Para375 (fAAB)
make test-benches BENCH=6000xp ARM=15 DSP=15    # the 6000XP's
make test-benches BENCH=xr60 ARM=08 DSP=0B      # the XR 60's
make test-benches ARM=some.hex DSP=other.hex    # or files, the vendor's .hex or flat.  Images are private: never commit them
ARM_IMAGE=some.hex DSP_IMAGE=other.hex make test-linked     # every suite, not only those that take a bench
```

In a test: `bench.BENCHES["classic"].but(arm="06", dsp="08")`.  One run can have several firmware versions, and each pair is booted once.  All of `03`-`07`
and `03`-`09` can be loaded; which App and DSP [belong together](changelog/12000xp.md#skipping-mixing-and-going-back) is in the change log.

**On the 18kPV App and DSP must be on the same side of the step from `1C` to `1E`**, and the bench refuses other pairs: across it the DSP's values moved, and with an
older App the DSP takes a main breaker of 50 A.  From `1E` on any App starts with any DSP.  Prefer pairs that were released
together, as a few settings need both halves ([rules](changelog/18kpv.md#skipping-mixing-and-going-back)): `17`/`17`, `18`/`18`, `19`/`19`, `1B`/`1B`, `1B`/`1C`, `1E`/`1E`,
`1F`/`1F`, `20`/`20`, `20`/`21`, `21`/`22`, `23`/`23`, `25`/`25`, `26`/`26`, `27`/`27`, `2A`/`2B`, and from LuxPower's servers `27`/`28` and `27`/`2B`.  All of
these get on grid without a fault here.  App `1C` is only there in a build for one utility (LUMA), which isn't looked up.

**On the 6000XP DSP `12` needs App `12` or newer, and DSP `14` and `15` need App `14` or newer**; the bench refuses the others, which stay in standby.  All releases from `0A`/`0A` to
`15`/`15` get on grid here ([docs/95](95-6000xp-linked-emulator.md)).

**On the XR 60 every App (`06`, `07`, `08`) runs with every DSP (`08`, `09`, `0B`)**.  Released together were `06`/`08`, `07`/`09` and `08`/`0B`, going by their dates.

Nothing has to be known about the build.  The harness judges a unit from outside: Modbus for its state, readings, faults and parallel role, and the
DSP's pins and PWM registers for the moment that something switches (`dsp.bypass`, `dsp.switching`, `dsp.feeding`).  Modbus is up to 0.5 s behind,
so use the second kind for times.  A few tests look into the memory of the known build on purpose, and skip with any other image,
as do those that use `clock()` or `skip()` with another ARM.

`ceaa-06xx` (`0x06`) with `CEAA-xx08` passes.  What differs from `0x07` with `0x09`: 15 telemetry blocks instead of 16, 32
fields in the console's Q1 instead of 34, a new battery voltage reaches IR 4 after 2.2 s instead of 0.5 s, and [Q134](31-factory-quirks.md) didn't show.  With EG4
batteries the charge level in IR 5 moves in steps of 1 instead of jumping, and its high byte (health) stays 0.  Emulated only.

### Writing a test

There are two kinds, and both are one function that gets the booted bench:

```python
suite = Suite(globals(), bench.chosen(), "title")   # runs across benches: tests/test_benches_factory_only.py

@suite.scenario()                               # on every bench
def test_outage_and_return(k): ...

@suite.scenario(batteries=1)                    # where there is a BMS; also inverters=2, lead_acid=True
def test_charge_state_reaches_every_inverter(k): ...

@suite.scenario(benches=[LUX])                  # says exactly what it wants
def test_only_on_that(k): ...
```

`k.unit` lists the inverters, `k.master` is the one in charge, `k.unit[0].stack` holds the batteries.  This works the same with one inverter or several.
Each test and bench has its own line in the result, `test_outage_and_return [parallel]`.  The runner is
[`tests/bench_runner.py`](../tests/bench_runner.py).

### Regressions

`make test-regressions` ([`tests/test_regressions_factory_only.py`](../tests/test_regressions_factory_only.py)): bugs that one factory version brought and
a later one repaired.  Each test runs on the versions around the bug, on the classic bench, or an 18kPV, 6000XP or XR 60 with a lead-acid battery:

```python
@suite.regression(good=[on("04", "04"), on("04", "06"), NEWEST], bad=[on("04", "05")])
def test_discharge_limit_holds_on_grid(k):
    assert ...                              # the set-up, and controls that hold with the bug too
    expect(right, "what went wrong")        # what the bug breaks
```

- **On a bad version `expect()` has to fail, and nothing before it.**  A set-up that breaks isn't taken for the bug.
- Change only one chip between good and bad, so that it's clear which one has the bug.
  Where the released pairs change both, one of the good ones is a mix that the rules allow.
- `make test-regressions ARM=07 DSP=09` runs them all as good on one firmware, for a new release.  For the 18kPV: `BENCH=18kpv ARM=2A DSP=2B`, for the 6000XP `BENCH=6000xp ARM=15 DSP=15`, for the XR 60 `BENCH=xr60 ARM=08 DSP=0B`,
  for the GridBOSS `BENCH=gridboss GRIDBOSS=16` and `BENCH=gridboss-alone GRIDBOSS=16`.

| test | good | bad | seen in the emulator |
|---|---|---|---|
| `test_discharge_limit_holds_on_grid` | DSP `04`, `06`, `09` | DSP `05` | The DC bus sags and the battery's current is held 3 A above HR 102 (30, then 60 A).  The converter backs off; with `05` it goes on pushing at full drive.  Bisected once by hand with 30, 50, 100 and 150 A: `04`, `06` and `07` turn round within 1 A of the setting, `05` not even at about 380 A |
| `test_generator_starts_with_smart_load_on`, `..._ac_couple_on` | App `05`, `07` | App `06` | In an outage at 40 % charge, set to start the generator under 50 %, its start contact (PA12) never closes while the function is on.  Switched off, it closes |

18kPV:

| test | good | bad | seen in the emulator |
|---|---|---|---|
| `test_one_bad_grid_leg_disconnects` | DSP `2B` | DSP `1C`, `28` | 160 V on one leg and 80 V on the other, 240 V in total.  `2B` leaves the grid after 13.0 s, the time in HR 32.  The others stay on, without a warning |
| `test_main_breaker_limit_survives_a_restart` | App `21`, `2A` | App `23`, `27` | HR 252 is 175 A, and 5000 A after a restart |
| `test_forced_discharge_stops_at_its_voltage` | App `1B`, `21`, `2A` | App `1E`, `20` | Battery at 52 V, stop (HR 202) moved from 40 to 54 V: the discharge goes on.  By charge level it stops |
| `test_fan_fault_warns` | App `1B`, `1F`, `2A` | App `1E` | A fan signals turning while it should be off.  W009 after 5.5 s on `1B` and 63 s on `1F` and `2A`, never on `1E` |
| `test_one_weak_string_does_not_stop_the_other` | `1B`/`1C`, DSP `2B` | DSP `23`, `28` | One string has 320 V, another 10 V less than the start voltage (HR 22).  On the bad versions there is no PV at all for 45 s |
| `test_long_strings_after_an_update` | `1B`/`1C`, `1F`/`1F` | `20`/`20`, `2A`/`2B` | A string of 570 V open.  E019, because the bus limit went from 595 to 550 V.  It is meant as protection.  HR 260 = 595, set before, prevents it |

6000XP, App and DSP:

| test | good | bad | seen in the emulator |
|---|---|---|---|
| `test_neutral_bond_closes_off_grid` | DSP `0C`, `0E`, `15` | DSP `0D` | HR 226 bit 4 is on and the unit off grid: the relay (GPIO12) stays open, while IR 532 bit 6 says it is closed.  Only the DSP differs between `0C`/`0C` and `0C`/`0D` |
| `test_grid_power_limit_survives_a_restart` | App `10`, `14`, `15` | App `12` | HR 176 is 5 kW, and 9 kW after a restart, with the 6000 W rating ([Q71](31-factory-quirks.md)) |
| `test_charge_limit_by_voltage_is_kept` | App `12`, `15` | App `0D`, `10` | HR 228 = 56.0 V reads back as 4.8 V, and 59.5 V after a restart ([Q48](31-factory-quirks.md)) |
| `test_battery_pack_permits_reach_modbus` | App `0A`, `0D`, `15` | App `0B`, `0C` | Two live batteries that allow charge and discharge: IR 5002 and 5032 have no permit bits.  Takes a simulated minute, until the App asks for the data |
| `test_grid_power_limit_holds_while_charging` | DSP `12`, `15` | DSP `11` | HR 176 = 3 kW, 1.5 kW of load and a battery that charges: 5.7 kW from the grid.  Only the DSP differs between `12`/`11` and `12`/`12` ([docs/100](100-6000xp-power-stage.md)) |
| `test_charging_builds_up_in_seconds` | DSP `0D`, `0E`, `15` | DSP `0C` | Charging from the grid with 80 A allowed: 35 A after 16 s |

XR 60, App and DSP:

| test | good | bad | seen in the emulator |
|---|---|---|---|
| `test_a_lost_battery_warns` | `06`/`08`, `08`/`0B`; `07`/`09` with brand 3 | `07`/`09` with brand 0 | The battery stops talking: W000 and a charge level of 0 after 60 s, on `06` after 70 s.  On the bad one nothing for 80 s, and the old charge level stays, also when the battery is back with another one.  55 s are [skipped](#not-waiting) |
| `test_forced_discharge_limit_only_when_forced` | `07`/`09`, `08`/`0B` | `08`/`08`, `08`/`09` | HR 82 is 1 kW, forced discharge is off, the house takes 3 kW.  The battery gives 3 kW, and 1 kW on the bad versions |
| `test_power_returns_after_a_high_grid_voltage` | `06`/`08`, `07`/`09` | `06`/`09` | Volt-Watt with the US rule: 261 V lower the power.  Back at 240 V it stays at 1.8 kW on the bad pair |
| `test_one_weak_string_does_not_stop_the_other_xr60` | `07`/`0B`, `08`/`0B` | `06`/`08`, `07`/`09` | As on the 18kPV: no PV for 60 s from a string of 320 V next to one 10 V under the start voltage |
| `test_end_of_ac_coupling_by_voltage_can_be_set` | App `07`, `08` | App `06` | HR 223 = 110.0 V is refused with the factory's HR 222 of 118.0 V.  A bad default more than broken code |

GridBOSS, alone:

| test | good | bad | seen in the emulator |
|---|---|---|---|
| `test_no_warning_for_a_generator_that_is_off` | `13`, `14`, `16` | `11` | W015 all the time while there is no generator voltage |
| `test_a_short_peak_does_not_cut_the_power` | `13`, `14`, `16` | `11` | 280 A for 2 s: the grid relay opens and stays open |
| `test_reads_past_the_last_input_register_are_refused` | `13`, `14`, `16` | `11` | IR 1000 and IR 4000 answer with whatever the last answer left behind |
| `test_ac_couple_is_asked_only_for_its_own_port` | `14`, `16` | `13` | With HR 2102 bit 0 and AC couple on port 1, IR 584 asks for all four ports |
| `test_default_busbar_limit_acts` | `16` | `14` | 205 A on the busbar, the limit at its default.  `16` reports E005 after about 18 s.  On `14` the default is 8000 A |

GridBOSS with an 18kPV and two batteries:

| test | good | bad | seen in the emulator |
|---|---|---|---|
| `test_waits_the_reconnect_time_after_an_outage` | `14`, `16` | `13` | HR 24 is 8 s: `13` is back on the grid after about 4 s.  `11` too, run once |
| `test_the_inverter_knows_that_the_wait_is_over` | `14`, `16` | `13` | The inverter follows after about 5.5 s.  Behind `13` it waits its own HR 24 (60 s) as well |
| `test_scheduled_smart_load_stays_on_with_a_low_battery` | `14`, `16` | `13` | The batteries report 15 %: `13` switches the port off within its time window, with the grid there.  `11` too, run once |

- **The forced discharge is judged by the battery's power**: it goes on at 1.5 kW on the bad versions, and drops to the 200 W of the house load or less on the good ones.
- **The fan test takes the quick way to the same counter.**  A fan that stands still at full speed needs 120 s more, and wasn't run here.
- **How far the current would really go in `05` isn't shown.**  The current sensor is an input here, and nothing reacts to the converter.
- **App `06` may have meant it** 🟡, as all three functions use one port.  `07` took it back.
- The generator tests skip with a DSP before `07`: with grid standard 0 it doesn't act on the App's request, and the contact stays open ✅.

### Running them all

For changes to the simulator; otherwise `make test-regressions` is enough.  The older harness (`test-sim` and others) is switched off ([AGENTS.md](../AGENTS.md#build--test-before-you-push)).

`make test-linked` runs every suite of the linked emulators from one queue ([`tests/scenarios.py`](../tests/scenarios.py)): booted sets first, then the
slowest tests first, on every core until the last one.  `make test-linked ONLY="rsd unplugged"` runs those with one of the words in their name, and
each suite still has its own target.  A new file goes into the list in [`tests/run_linked.py`](../tests/run_linked.py).

### Unicorn has to be up to date

The linked emulators need the Unicorn from [`tools/dsp_unicorn`](../tools/dsp_unicorn/README.md).  With an older build of it they stop with `OldUnicorn`:
run `tools/dsp_unicorn/install.sh` (20 s).

### Skipped idle loops

The emulators don't execute the idle loops of the ARM and the batteries: they notice that the machine is going round in circles and move its
clock to the next event ([`tools/idle_skip.h`](../tools/idle_skip.h)).  Memory, registers, instruction counts and frames stay the same bit for bit.
It finds the loops by itself, so a new firmware version needs no work.

- **`make test-idle-skip` proves it** for the reference firmware, Apps `04` to `06`, the 6000XP's `0A` and the XR 60's `08`/`0B`, by running each with and without.  It is part of
  `test-linked`.  Add a line there for each new version.
- A test that sees a difference with `LXP_IDLE_SKIP=0` has found a bug in the emulator.
- A code, block or RAM hook added from Python switches the skipping off for that processor.
- The OS of the 18kPV, XR 60 and GridBOSS (µC/OS-III) counts its idle rounds and works out the CPU load from that.  The counter is found in each App's code, and skipping n rounds adds n to it.
- The DSP's idle loops aren't skipped: exact repeats are 0.4 to 14 % of what it runs, too few to be worth looking for.

### The ARM's speed

Each inverter's ARM runs about as many instructions a millisecond as the chip: its clock, which the App sets, divided by `CYCLES` in [`tools/modbus_wire.py`](../tools/modbus_wire.py).  In half-words of code a ms:

| 12000XP | 6000XP | 18kPV up to App `1C` | 18kPV from `1E` | XR 60 | GridBOSS |
|---|---|---|---|---|---|
| 85,000 | 29,000 | 46,000 | 76,000 | 75,000 | 60,000 |

- **Inferred, not measured:** `CYCLES` comes from ARM's table of cycles per instruction, applied to a stretch of each App's own code, without waits for the flash.  With waits the chip is somewhat slower.
- Before 2027-01-02 all inverters had 4,000.  That stretched what the processor is busy with: the 18kPV and XR 60 took about 9 s to read their settings chip at power-on, now under 2 s.
- Idle time is skipped, so the speed costs next to nothing.
- The serial ports' old Python version runs only with `LXP_WIRE_NATIVE=0`, to look into a surprising result.  It still has the 4,000 and isn't kept the same.

### Not waiting

- `k.clock("05:59:58")` sets the inverter's time of day (or a `datetime`), and it runs on from there.  For time windows, midnight, month ends.
- `k.skip(50)` lets 50 s pass for the ARM's clock and the timers in `TIMERS` ([`tools/dsp_link.py`](../tools/dsp_link.py)), and for nothing else: not for
  the DSP, the batteries, averages or energy counts.  A timer that would run out stops half a second short, so the test sees what it does.
- Today `TIMERS` has the battery's silence and the poll of its packs, both 60 s.  `count_words(k)` lists the RAM words that count steadily; compare a healthy
  link with one where the thing being timed is happening.
- On the 18kPV `k.skip(95)` moves the DSP's low battery count, 100 s, in whichever direction it runs, and the App's 300 s after a stop level ended a forced discharge
  or an AC charge.  For App `1B` and DSP `1C`.  On the XR 60 the low battery count only, for DSP `09`.
- On the XR 60 `k.skip_silence(55)` moves the battery's silence and its next poll, both 60 s, on Apps `06`, `07` and `08` with any DSP, and returns the
  seconds it skipped.  Call it 2 s after the cable is pulled.  `k.skip()` leaves these two alone.  With another App it stops with an error;
  `test_a_lost_battery_warns` then waits for real and says so.
- **A skip mustn't hide a bug.**  App `07` with brand 0 counts the 60 s as well, and then gives no warning.  The test skips only the count and really waits
  for what comes after it, up to 80 s.  It also checks that the count ran out: the App then ignores the battery when it is back
  ([Q59](31-factory-quirks.md)), while after 55 s of silence it still listens.
- **A new timer needs a control**: one test that waits for real and gives the same answer.  For the battery's silence that is
  `test_unplugged_battery_off_grid_without_skipping`: 60.11 s, and 60.06 s with a skip of 50.  For the low battery
  `test_low_battery_without_skipping`: 100.3 s, the same as with a skip of 90.  For the 300 s `test_forced_discharge_waits_300_s_without_skipping`.
  For the XR 60's silence `test_pulled_battery_cable_without_skipping` and `..._app_06_without_skipping`: 60.0 and 70.4 s, and within 0.1 s of that with a skip
  of 55.  App `08` (60.0 s) was compared once by hand.
  The 12000XP tests that pull the battery's cable to the inverter, the control among them, are disabled for now (`@disabled`).
- The 12000XP's addresses are for `ceaa-07xx_vE_260214`; with another ARM image `clock()` and `skip()` stop with an error.

## Three things to keep apart

| | says | example |
|---|---|---|
| **Bench** | what is on the bench | 12000XP, these firmware files, 2 inverters, 2 batteries |
| **Scenario** | what happens, what must follow, and what it needs | press RSD; every battery shuts down; needs 1 battery or more |
| **Run** | which benches to run the scenarios on | all named ones, or `BENCH=` |

- A scenario that can't run on a bench is skipped there and says what it needs.  It never quietly runs on something else.
- Scenarios are written for any number: "every battery", not "both".

## Proposed

### Bench fields

| field | default | notes |
|---|---|---|
| `bank` | `shared` | today's only choice: the batteries' CAN goes to the first inverter.  `own`: each inverter has its own set |
| `bms` | the reference image | a file; today's `BMS_IMAGE`.  `arm` and `dsp` are there |

### Firmware files

What happened when other files were put in as they are:

| file | result |
|---|---|
| Batteries `AW280`, `LL100`, `SC100` | two of them run and find each other, and both give the shutdown order on CAN `0x300` |
| Battery `LP100` | runs, but on its default protocol ignores the shutdown message; it also sends `0x379` instead of `0x35E` |
| Batteries `WM314`, `EC100`, `LA100` | stop at once: they start at `0x10000`, the harness assumes `0x20000` |
| 12000XP pair ARM 06/DSP 08 | works, see above |
| 12000XP pairs ARM 04/DSP 04, 05 and 06, 05/07, 05/08, 07/08 | get on grid with two EG4 batteries; not fully tested.  03/04 did with an earlier harness |

Still to do:

1. ~~Take the vendor's file as it is~~ ✅ for the inverter's two chips.
2. **Recognise the file by its content** (role, model, version), not its name, and refuse a pair that can't belong together.
3. **First scenario for any new file: smoke.**  Boots, answers Modbus, reports the expected version, gets on grid, sees its batteries.

Images stay private.

### Models

`model` picks a class from `MODELS` in [`tools/bench.py`](../tools/bench.py): `Link` (12000XP), `Link18k` ([docs/89](89-18kpv-linked-emulator.md)) or `Link6k` ([docs/95](95-6000xp-linked-emulator.md)) or `LinkXr` ([docs/97](97-xr60-linked-emulator.md)).  Another one needs
its DSP's peripherals, pins and measuring inputs, and its own `on_grid()`.  `modbus_wire.py` already runs the ARM of six models.

A test asks the unit, not the model: `u.press()` pushes the rapid shutdown button, and `u.HOLD` and `u.RETURN` are how long that and the way back may take.
What only the 12000XP suites cover for now: capture, clock, parallel, the battery's cable.

### More benches

Add a name to `BENCHES` when a combination is known to matter, not every combination.  With firmware files as fields, the result becomes a table of
scenarios against benches, so that a new firmware shows up as a column to compare with the old one.

## Suggested order

1. ✅ `arm` and `dsp` as bench fields that take the vendor's files.
2. `BMS` as a bench field, with the start address read from the image.
3. A smoke scenario, then a bench per firmware.
4. ✅ Versions of the 18kPV, the 6000XP and the XR 60 by number, as for the 12000XP, then their regressions.
