# Choosing what a simulated test runs on

Three named benches work ([`tools/bench.py`](../tools/bench.py)).  Everything under "Proposed" is a plan, open to change.  The harness itself is
described in [docs/85](85-12000xp-grid-switchover.md) (inverter), [docs/86](86-live-battery-firmware.md) (batteries) and
[docs/52 §10](52-parallel-operation.md) (parallel).

## Works now

| bench | inverters | battery |
|---|---|---|
| `classic` | 1 | 2 EG4 batteries with their own firmware |
| `lead-acid` | 1 | lead-acid, no BMS |
| `parallel` | 2, master and slave | one bank of 2 EG4 batteries, wired to the first inverter |

```
make test-benches                           # all three
make test-benches BENCH=parallel            # one, or several with commas
make test-benches BATTERIES=3               # classic with one change
make test-benches BENCH=parallel BATTERIES=1 PROTOCOL=lux
make test-bms-packs BATTERIES=3             # a suite about one bench, with one change
```

The fields are `INVERTERS` (1-4), `BATTERIES` (0-16, 0 = lead-acid) and `PROTOCOL` (`eg4`, `lux`).  Each bench is booted once, up to 90 s, and kept in
`build/dsp_link`.

### Another inverter firmware

```
python3 tools/hex2bin.py ARM.hex arm.bin                            # images are private: never commit them
python3 tools/dsp_hex2bin.py DSP.hex dsp.bin --byte-addressed       # up to CEAA-xx08; CEAA-xx09 without the option
ARM_IMAGE=arm.bin DSP_IMAGE=dsp.bin make test-linked
```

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

### Running them all

`make test-linked` runs every suite of the linked emulators from one queue ([`tests/scenarios.py`](../tests/scenarios.py)): booted sets first, then the
slowest tests first, on every core until the last one.  `make test-linked ONLY="rsd unplugged"` runs those with one of the words in their name, and
each suite still has its own target.  A new file goes into the list in [`tests/run_linked.py`](../tests/run_linked.py).

### Not waiting

- `k.clock("05:59:58")` sets the inverter's time of day (or a `datetime`), and it runs on from there.  For time windows, midnight, month ends.
- `k.skip(50)` lets 50 s pass for the ARM's clock and the timers in `TIMERS` ([`tools/dsp_link.py`](../tools/dsp_link.py)), and for nothing else: not for
  the DSP, the batteries, averages or energy counts.  A timer that would run out stops half a second short, so the test sees what it does.
- Today `TIMERS` has the battery's silence and the poll of its packs, both 60 s.  `count_words(k)` lists the RAM words that count steadily; compare a healthy
  link with one where the thing being timed is happening.
- **A new timer needs a control**: one test that waits for real and gives the same answer.  For the battery's silence that is
  `test_unplugged_battery_off_grid_without_skipping`: 60.11 s, and 60.06 s with a skip of 50.
  The tests that pull the battery's cable to the inverter, this one too, are disabled for now (`@disabled`).
- The addresses are for `ceaa-07xx_vE_260214`; with another ARM image both calls stop with an error.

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
| `model` | `12000xp` | |
| `arm`, `dsp`, `bms` | the reference images | files; today's `ARM_IMAGE`, `DSP_IMAGE` and `BMS_IMAGE` |

### Firmware files

What happened when other files were put in as they are:

| file | result |
|---|---|
| Batteries `AW280`, `LL100`, `SC100` | two of them run and find each other, and both give the shutdown order on CAN `0x300` |
| Battery `LP100` | runs, but on its default protocol ignores the shutdown message; it also sends `0x379` instead of `0x35E` |
| Batteries `WM314`, `EC100`, `LA100` | stop at once: they start at `0x10000`, the harness assumes `0x20000` |
| 12000XP pair ARM 06/DSP 08 | works, see above |
| 12000XP pairs ARM 03/DSP 04, 05/07 | get on grid; not fully tested.  04/05 not tried since |

Still to do:

1. **Take the vendor's file as it is**, `.hex` or `.bin`, and convert it when it is loaded.  Older DSP files need `--byte-addressed`; that can be detected,
   because the start of flash is blank when converted the wrong way.
2. **Recognise the file by its content** (role, model, version), not its name, and refuse a pair that can't belong together.
3. **First scenario for any new file: smoke.**  Boots, answers Modbus, reports the expected version, gets on grid, sees its batteries.

Images stay private.

### Models

`modbus_wire.py` already runs the ARM of six models.  ARM and DSP together exist for the 12000XP only.  Another model needs its DSP's peripherals, pins and
measuring inputs, so `model` should pick a class, not a set of ifs.  Until then a bench with another model is refused.

### More benches

Add a name to `BENCHES` when a combination is known to matter, not every combination.  With firmware files as fields, the result becomes a table of
scenarios against benches, so that a new firmware shows up as a column to compare with the old one.

## Suggested order

1. `arm` and `dsp` as bench fields that take the vendor's files.
2. `BMS` as a bench field, with the start address read from the image.
3. A smoke scenario, then a bench per firmware.
4. A second model.
