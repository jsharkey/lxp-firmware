# Choosing what a simulated test runs on

Status: the number of batteries works ([`tools/rig.py`](../tools/rig.py)).  Everything under "Proposed" is a plan, open to change.  It is for whoever
adds parallel inverters, firmware files or models to the harness ([docs/85](85-12000xp-grid-switchover.md), [docs/86](86-live-battery-firmware.md),
[docs/52 §10](52-parallel-operation.md)).

## Works now

```
make test-bms-packs                     # 2 batteries, the default
make test-bms-packs BATTERIES=3
```

`Rig` holds what is on the bench: `batteries` (0-16) and `protocol` (`eg4`, `lux`).  Each field has a default and an environment variable of the
same name.  The booted state of each rig is kept in `build/dsp_link`, so only the first run with a new value has to boot.
`make test-bms-packs` passes with 1, 2, 3 and 5 batteries.  `make test-bms-link` is about one battery and always uses one.

## Three things to keep apart

| | says | example |
|---|---|---|
| **Rig** | what is on the bench | 12000XP, these firmware files, 2 inverters, 2 batteries |
| **Scenario** | what happens, what must follow, and what it needs | press RSD; every battery shuts down; needs 1 battery or more |
| **Plan** | which rigs to run the scenarios on | `quick`: the default rig; `wide`: 1, 2 and 5 batteries, each battery firmware |

- The person running the test sets the rig.  A scenario may fix a field when that is its subject (both protocols, brand 10), with `RIG.but(...)`.
- A scenario that can't run on the rig skips and says what it needs.  It never quietly runs on something else.
- Scenarios are written for any number: "every battery", not "both".

## Proposed

### Rig fields

| field | default | notes |
|---|---|---|
| `batteries` | 2 | done |
| `protocol` | `eg4` | done |
| `inverters` | 1 | above 1 joins them with `parallel_link.Cable` |
| `bank` | `shared` | `shared`: the batteries' CAN goes to the first inverter only.  `own`: each inverter has its own set |
| `model` | `12000xp` | |
| `arm`, `dsp`, `bms` | the reference images | files; today's `ARM_IMAGE`, `DSP_IMAGE` and `BMS_IMAGE` |

### Parallel inverters

- `Unit` is already a `Link`, so it can carry batteries.  Not tried yet.
- `Cable` needs save and load, so that its booted state can be kept like the others.
- Rough cost: 0.75 s of real time per simulated second for each inverter, 0.5 s for each battery.  Two and two is about 2.5 s, one core.
- With a shared bank, RSD on the master should reach the batteries.  Whether a press on a slave does is worth a scenario: the slave has no battery on its CAN.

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
measuring inputs, so `model` should pick a class, not a set of ifs.  Until then a rig with another model is refused.

### Plans

A table of named rigs in one file, chosen with `PLAN=wide`.  Not every combination: start from the default rig and change one thing at a time, plus the few
combinations known to matter.  The result is a table of scenarios against rigs, so that a new firmware shows up as a column to compare with the old one.

## Suggested order

1. Move the DSP and ARM addresses into a profile, and find them for `CEAA-xx08` / `ceaa-06xx`.
2. `BMS` as a rig field, with the start address read from the image.
3. `inverters`, once `Cable` can be saved.
4. Smoke scenario, then plans.
5. A second model.
