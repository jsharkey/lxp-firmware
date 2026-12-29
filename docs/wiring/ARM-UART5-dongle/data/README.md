# Register facts as data

This directory is where the dongle's register facts live: one description per field, and one register map per device. The
tables are generated from it, and so is the JSON for lxp-esphome.

The explanations are in [`topics/`](../topics/README.md), one file per subject. [`files.yaml`](files.yaml) says which registers each one explains. Our
own Daybreak blocks (IR and HR 10000-10039) aren't in the data: they keep a file each, with hand-written tables.

## Which file do I edit?

| to change | edit |
|---|---|
| what a field is: name, description, option codes | [`fields.yaml`](fields.yaml), once, naming no model |
| what a device keeps in a register: unit, scale, rating, range, default, a remark | its file in [`models/`](models) |
| what differs on other firmware versions of a model | its file in [`versions/`](versions) |
| a register that only newer firmware than the reference serves | its file in [`newer/`](newer), and a change in `versions/` |
| what happens when a register is read or written: side effects, what is kept, stale values | its file in [`behavior/`](behavior) |
| how requests are answered: addresses, functions, limits, errors | [`protocol.yaml`](protocol.yaml) |
| what each battery brand code decodes, and which battery registers stay empty | [`batteries.yaml`](batteries.yaml) |
| which file explains a register | [`files.yaml`](files.yaml), then move the text yourself |
| linked limits | [`write-order.md`](../write-order.md) and `limits` in `models/`, both for now |
| evidence, behaviour, reasons for a rating, tests, history | the topic file, by hand |
| a table in a Daybreak file | that file |

Then run this, and commit what it changes:

```bash
make dongle-docs
```

`make test` runs the checks. Both need PyYAML (`pip install pyyaml`).

## What comes out

| file | holds |
|---|---|
| the tables in each topic file | its registers: one table per section and register type. Everything between the two *generated* comments is replaced |
| [`by-register.md`](../generated/by-register.md) | every number across the devices, conflicts marked |
| [`by-firmware.md`](../generated/by-firmware.md) | what differs on other firmware of each model |
| [`HEATMAP.md`](../generated/HEATMAP.md) | the same changes as colors: how stable each register is over the firmware versions |
| [`newer-registers.md`](../generated/newer-registers.md) | registers that only newer firmware serves, with field, unit and range |
| [`by-field.md`](../generated/by-field.md) | every field, and where each device keeps it |
| [`fault-codes.md`](../generated/fault-codes.md) | what each fault and warning bit means per model, with its rating |
| [`settings.md`](../generated/settings.md) | each setting per device: ranges, default, options, write order; then the linked limits |
| [`behavior.md`](../generated/behavior.md) | side effects of writes, what survives a restart, and what can go wrong with a read |
| [`protocol.md`](../generated/protocol.md) | how each model answers requests |
| [`batteries.md`](../generated/batteries.md) | what each battery brand code fills in, and from what |
| [`registers.json`](../generated/registers.json) | the same, for lxp-esphome |

## How to write an entry

```yaml
103: {field: MaxBackFlow, unit: kW, scale: 0.1, decimals: 1, rating: very high, range: {manual: 0-255, write: 0-255}, default: 120}
```

**The register key**

| key | means |
|---|---|
| `144` | the whole register. A field with `words: 2` also takes the next one, low word first |
| `144 b0-3`, `5 b8-15` | some bits; a high byte is `b8-15` |
| `230-233 b0-7` or `234, 236` | the same field again in each register, such as one per port |
| `400+6k x20` | the same field every 6 registers, 20 times |

- **Two meanings on one device:** where another setting decides (HR 0 bits 10-14), or the firmware version (18kPV IR 67), give the key a list of entries, each with `when`.
- **`byte_order: unstated` or `inferred`** marks halves whose order nobody has confirmed. An unstated one gets no mask in the JSON.
- **A register with no entry** goes in `not_served`, `always_0` or `not_assessed`.

**Ratings**

- **`rating`** is what the evidence supports. `override` sits beside it and never replaces it. `provisional: true` marks an override that
  waits for a test. A pair whose halves differ is rated `{low word: …, high word: …}`.
- **`flags`** names the single bits of a fault or warning word: `9: [Fan stuck, very high]`, or `9: unused`. `--check` compares the
  ratings with the bit tables in [`faults`](../topics/faults.md), and `--esphome` the names with lxp-esphome's.
- **In `fields.yaml`:** `signed: true` is a two's-complement value, and `high_first: true` a pair whose high word has the lower number.
- **`{name: high, unit: medium}`** rates the parts separately.
- **`unused` and `inherited`** are the [never-used ratings](../provenance.md#never-used-fields-owner-decision-2026-12).
- **`unconfirmed: true`** means that only the Modbus PDF names it. It must be rated low.

**Settings**

- **Codes:** a field's `values` are the ones every model shares. A model adds its own with `more_values`, or replaces the whole list
  with `values`.
- **`range` says whose range it is**, in raw register values. An `offer` in the JSON is the strictest of the known ones, which is
  lxp-esphome's rule 12.
  - `screen` is the inverter's own screen, and `manual` its manual, the Monitor Center chapter and its screenshots included. A sister
    model's manual isn't one: its range goes in a `note`.
  - `write` is what a Modbus write accepts, or `none` (read-only), `ignored` (accepted, not stored) or `command` (write-only).
  - `boot` is what survives a restart, and `pdf` what the Modbus PDF says.
  - `site` is what EG4's Monitor Center settings page, or a script behind it, takes on that model, fetched for that model
    (for the 6000XP and XR 60, only what the scripts set for them on another model's page). It is a citation and never offered, as one page serves every
    firmware. [`tools/monitor_center.py`](../../../../tools/monitor_center.py) fills it in; don't edit it by hand.
  - `app` is what EG4's Connect phone app takes for that model, as the raw value it would send, even where its scale is wrong for the model. It is a citation
    and never offered, like `site` ([docs/66](../../../66-eg4-connect-app.md)). [`tools/eg4_app.py`](../../../../tools/eg4_app.py) fills it in; don't edit it by hand.
  - `unknown` is a range that our docs don't attribute. It is never offered.
  - A signed value's range is written with two dots, `-199..199`.
  - `screen_wider: true` on the entry says that the screen really goes further than a Modbus write. Without it that is an error.
  - A range with a gap is written `"750-1000, 1750-2000"`. The `offer` is its first part.
  - Where `limits` tie a register to others, `write` is the widest range any write can reach. The check works it out from the limits,
    and the tables add which registers it follows.
- **`rating: not_served` or `not_assessed`** is for single bits or one byte. A whole register goes in the list of that name.
- **`since` and `older`** hold a unit, scale and range that changed with the firmware, by HR 9's high byte.
- **`renumbered`** in a model's file lists registers that have another number on other firmware, by HR 9's high byte. `at` gives the
  first number of each run there. `by-register.md` shows it above its table, and the JSON carries it.
- **`needs`** names the setting that must be on first: without it a write is refused. **`used_with`** names one that the register only has an effect with; a write is taken anyway. **`tranche`** is the [write order](../write-order.md).
- **`limits`** holds windows that follow other registers. `min` is the highest of its terms and `max` the lowest, so
  `105: {min: [10, HR 125], max: 100}` accepts 10 or HR 125, whichever is higher, up to 100. Registers in one group check each other;
  those under `one-sided` are checked only when written themselves.

## Adding a register or a device

1. Give the register an entry in each model's file, or list it under `not_served`, `always_0` or `not_assessed`. A new quantity also needs a
   field in `fields.yaml`. Its `topic` is its subject, which can differ from the file that explains it: one bit of HR 21 can be about PV.
2. A register that no topic file covers yet goes in `files.yaml`. A number that means something else on the GridBOSS goes in a `gridboss-` file.
3. Run `make dongle-docs`, then write the evidence in the topic file.
4. Compare with lxp-esphome: `python3 tools/dongle_data.py --esphome ../lxp-esphome`.

A new topic file needs the sections in [the layout](../provenance.md#by-model-layout) and, at the top and in *Fields* and every model
section, this pair of lines. The tool fills in what goes between them:

```
<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->
<!-- End of the generated part. -->
```

## Firmware versions (`versions/`)

`models/` describes one version of each model, named by its `firmware`. `versions/` says what is different on the others. How it was
proven is in [docs/69](../../../69-registers-by-firmware.md).

```yaml
- reg: "HR 176"
  at: 0x07
  kind: scale
  before: "1 W"
  now: "0.1 kW"
  client: true
  proof: emulated
  evidence: "write frames at each edge"
```

- **`at`** is the first version we have with the new behavior: HR 9's high byte (App), or `{dsp: 0x09}` for HR 10's low byte (DSP).
- **`kind`** is one of `meaning`, `moved`, `added`, `removed`, `scale`, `condition`, `range`, `default`, `side effect`, `source`, `effect`.
- **`client: true`** means that a program reading or writing the register must handle it.
- **`proof`** is `emulated` (the image's own code was run), `static` (read in the code) or `inferred`.
- **`aside`** (optional) says why a change isn't about its registers one by one, such as `"battery brand code 19 only"`. The
  [heatmap](../generated/HEATMAP.md) then lists it in words instead of coloring all of them.
- **`same`** lists the registers that keep their variable, unit and place, and how that was shown. One can also be under `changes` when only a condition differs, and **`open`** what isn't proven.
- **`--check` fails** if a register that the model uses is in none of the three lists, or if a version has no image listed.
- **In `registers.json`** the changes are under `models.<model>.versions`, without the evidence.
- **Limits and units in `models/` are the reference version's.** When a change matters for a setting, also put a short `note` there.

## Behavior (`behavior/` and `protocol.yaml`)

A rating says how well a *meaning* is documented, and a trace alone can't raise it. `proof` here says how a *behavior* was shown, so a
register can be rated low and still have proven behavior. The two never change each other.

```yaml
179:
  on_write:
    - when: "HR 226 bit 2 is set"      # optional
      changes: "HR 119 goes to 0"
      warn: "Text for the user."       # optional: lxp-esphome needs a ⚠️ note on every control of this register
  proof: emulated
  evidence: "how it was run"
```

| key | says |
|---|---|
| `on_write` | other registers or bits that a write changes |
| `ack_unstored` | which writes are acknowledged, but not stored |
| `refused_when` | a state in which a write that is otherwise fine is refused |
| `func10` | what a 0x10 write does in requests with a serial number: `stored`, `refused`, `ignored` or `no reply`. Standard Modbus can differ: see `protocol.yaml` |
| `restart`, `factory_reset` | what becomes of a written value: `kept`, `default`, `lost` or `cleared` |
| `read_hazard` | `split` (the words of one value from two moments), `stale`, `leftover` (what another read or write left behind), `changes_state`, `delayed` |
| `open` | what isn't known, and what would settle it |
| `proof`, `evidence` | `emulated`, `static`, `inferred` or `unit` (a real one); needed on every entry |
| `firmware` | only when it isn't the version at the top of the file |

- **Keys** are those of `models/`. An entry covers a register or some of its bits once.
- **Ranges, defaults and preconditions** stay in `models/`, and version differences in `versions/`.
- **In `registers.json`** a register carries its entries as `behavior`, and the answers of `protocol.yaml` are under `protocol`, both without the evidence.

## Batteries (`batteries.yaml`)

One entry for each decoder: `model`, `apps` (versions run), `bus` (`CAN`, `RS485` or `none`), `codes` (HR 0 bits 10-14),
`proof` and `evidence`, and where they apply `name`, `asks` (frames taken, or what is asked for on RS485), `fields` (register: source) and
`missing` (registers this protocol never fills). The checker wants every code from 0 to 29 on every version listed. In `registers.json` the list
is `batteries`, without the evidence.

## Leads for later

- **GridBOSS fault and warning bits:** the prose tables of `gridboss-status` say how each bit was found, but don't rate it, so the data has no
  `flags` for them.
- **6000XP fault and warning bits:** its manual lists the codes (13.2 and 13.3), but our docs have no table that rates them one by one, so
  lxp-esphome shows only the code numbers on that model.
- **12000XP HR 120:** our docs don't say what a Modbus write accepts for bits 1-5 and 7, only what the screen offers.
- **18kPV HR 0 b10-14, `LithiumType`:** the name is rated high but the brand names only medium, and the table shows one rating.

- **18kPV and XR 60 defaults** are those of a blank unit after a factory reset (HR 11 bit 1): US hardware (HR 1 bit 3 set), 50 Hz, grid rule 0.
  Until 2026-12 the grid limits here were those with HR 1 bit 3 clear, which are for 230 V. On an installed unit the grid rule (HR 203) decides them.
- **18kPV HR 61, default:** an emulated boot serves 100, but a write accepts only 0-80.
- **XR 60 HR 203:** the write test took only the codes that suit the power-up state, and EG4 Connect's codes differ from ours from 3 up.
- **HR 226 b10 on the XR 60:** the name is EG4's; what the bit switches isn't traced. On the 18kPV it tells the DSP (from 0x1E) that a GridBOSS is present.
- **12000XP HR 194 in our own firmware:** it copies a fixed top of 51.9 V from the T24 sweep. The factory's top follows HR 195, up to 57.0 V.
- **GridBOSS HR 29-51:** the ranges were tested with the defaults loaded, so they show one window each. The way they line up suggests
  linked limits like the inverters', but `limits` has none for it.

## Not covered yet

- **IR and HR 10000-10039**, our own Daybreak design. No factory firmware serves it, so its tables stay hand-written.
- **The bits inside the GridBOSS's state words** (IR 577-579 and 585). [`gridboss-status`](../topics/gridboss-status.md) has tables of them.
- **Ratings for single parts of a packed field**, which some *Why these ratings* tables give. Fault and warning bits have them.
