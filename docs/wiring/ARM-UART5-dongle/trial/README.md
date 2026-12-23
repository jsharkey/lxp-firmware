# Trial: register facts as data, prose by topic

⚠️ **A trial, not a source.** The per-register files one level up stay authoritative. This covers IR 121-126, 140-152 and 193-194 on
all five devices, chosen because they hold most of the numbers that mean different things on different models. Delete this directory and
[`tools/dongle_data.py`](../../../../tools/dongle_data.py) if we don't go ahead.

## Layout

| file | holds | edit by hand? |
|---|---|---|
| [`fields.yaml`](fields.yaml) | what each field *is*, once, naming no model | yes |
| [`models/*.yaml`](models/) | per device: which register holds which field, with its unit, scale and rating there | yes |
| [`topics/arc-fault.md`](topics/arc-fault.md) | the prose for one subject, with no tables of facts | yes |
| [`generated/by-register.md`](generated/by-register.md) | every number across the devices, conflicts marked | no |
| [`generated/by-field.md`](generated/by-field.md) | every field, and where each device keeps it | no |
| [`generated/registers.json`](generated/registers.json) | the same, for lxp-esphome | no |

- **A conflict needs no rule.** Each model lists what its own number holds, so there is no `models` column and no `GB-` file.
- **A 32-bit value is one entry** (`words: 2`), not an L row and an H row.
- **`override` sits beside the rating** and never replaces it, so the evidence-alone rating is kept.
- **`note`** holds what is true of the field on that model only.

## Checks

```bash
python3 tools/dongle_data.py                          # regenerate
python3 tools/dongle_data.py --check                  # data, output, and agreement with the per-register files
python3 tools/dongle_data.py --esphome ../lxp-esphome # published entities against the data
```

- ✅ **Nothing lost:** field, unit, scale, decimals, traced, rating, home and source match the per-register tables in 107 of 109
  places. The other two are deliberate (point 1 below). Names and descriptions aren't compared, because they were rewritten to name no model.
- ✅ **lxp-esphome agrees:** all 23 entities its three models publish from these registers match on register, bitmask, unit, scale,
  decimals, width and rating, and nothing rated high is left out.

## What it turned up

1. **Two ratings are too high in today's tables.** On the 18kPV, IR 142 and 143 say `high`, but
   [the reasons](../IR140_152-AFCI.md#why-these-ratings-18kpv) say the unit is only medium. The data says `high name, medium unit`.
   lxp-esphome already leaves both out.
2. **Bytes had no names.** lxp-esphome made up `LimitReason_lo`, `StatusPre` and so on for halves of a register. `parts` now names them.
3. **One quantity, two names.** The GridBOSS generator frequency is `Fgen` (IR 130) and the inverters' is `GenFreq` (IR 122). The same
   goes for `Vgen` (IR 3) and `GenVolt` (IR 121). One ID for each would be better. Not changed here.
4. **The arc-fault file was three subjects.** Its topic file is about half as long. The rest belongs in `grid` (the L1-N and L2-N voltages) and
   `debug` (limit reasons, status bytes), which the trial didn't write.

## Not tried

- **Holding registers:** ranges, defaults, options and write order. These are the harder half, as many ranges are prose today.
- **Firmware versions:** a register whose unit or number changes between versions (HR 176, GridBOSS IR 555-599).
- **Ratings for single parts or bits**, which some *Why these ratings* tables give.
- **Moving links:** lxp-esphome's `via:` lines point at the current files.
