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

### Writing a test

There are two kinds, and both are one function that gets the booted bench:

```python
suite = Suite(globals(), bench.chosen())        # runs across benches: tests/test_benches_factory_only.py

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
| 12000XP pairs ARM 03/DSP 04, 04/05, 05/07 and 06/08 | run without a crash and accept settings, but are never seen on grid |

The older pairs aren't necessarily at fault: the harness reads the DSP's mode at a RAM address that is only known for `CEAA-xx09`.  So:

1. **Take the vendor's file as it is**, `.hex` or `.bin`, and convert it when it is loaded.  Older DSP files need `--byte-addressed`; that can be detected,
   because the start of flash is blank when converted the wrong way.
2. **Recognise the file by its content** (role, model, version), not its name, and refuse a pair that can't belong together.
3. **One profile per image** for everything that depends on the build: start address, RAM addresses, pins.  `0xADE8` and the like move there from `dsp_link.py`.
4. **Judge scenarios from outside** where possible: Modbus, CAN, RS485, relay pins.  Those hold for every version.  A scenario that needs an internal
   address says so, and skips when the profile lacks it.
5. **First scenario for any new file: smoke.**  Boots, answers Modbus, reports the expected version, gets on grid, sees its batteries.

Images stay private: profiles hold addresses and hashes, never code.

### Models

`modbus_wire.py` already runs the ARM of six models.  ARM and DSP together exist for the 12000XP only.  Another model needs its DSP's peripherals, pins and
measuring inputs, so `model` should pick a class, not a set of ifs.  Until then a bench with another model is refused.

### More benches

Add a name to `BENCHES` when a combination is known to matter, not every combination.  With firmware files as fields, the result becomes a table of
scenarios against benches, so that a new firmware shows up as a column to compare with the old one.

## Suggested order

1. Move the DSP and ARM addresses into a profile, and find them for `CEAA-xx08` / `ceaa-06xx`.
2. `BMS` as a bench field, with the start address read from the image.
3. A smoke scenario, then a bench per firmware.
4. A second model.
