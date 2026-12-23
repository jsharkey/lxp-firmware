# Trial: register facts as data, prose by topic

⚠️ **A trial, not a source.** The per-register files one level up stay authoritative. This covers, on
all five devices, IR 121-126, 140-152 and 193-194, which hold most of the numbers that mean different things on different models, and
HR 103, 120 and 176, which between them have units, options and a scale that differ. Delete this directory and
[`tools/dongle_data.py`](../../../../tools/dongle_data.py) if we don't go ahead.

## Layout

| file | holds | edit by hand? |
|---|---|---|
| [`fields.yaml`](fields.yaml) | what each field *is*, once, naming no model | yes |
| [`models/*.yaml`](models/) | per device: which register holds which field, with its unit, scale and rating there | yes |
| [`topics/arc-fault.md`](topics/arc-fault.md) | the prose for one subject, with no tables of facts | yes |
| [`generated/by-register.md`](generated/by-register.md) | every number across the devices, conflicts marked | no |
| [`generated/by-field.md`](generated/by-field.md) | every field, and where each device keeps it | no |
| [`generated/settings.md`](generated/settings.md) | each setting per device: ranges, default, options, write order | no |
| [`generated/registers.json`](generated/registers.json) | the same, for lxp-esphome | no |

- **A conflict needs no rule.** Each model lists what its own number holds, so there is no `models` column and no `GB-` file.
- **A 32-bit value is one entry** (`words: 2`), not an L row and an H row.
- **`override` sits beside the rating** and never replaces it, so the evidence-alone rating is kept.
- **`note`** holds what is true of the field on that model only.
- **A setting's ranges say whose they are:** `screen` (what the inverter's screen offers), `manual` and `write` (what a Modbus write
  accepts), in raw register values. The JSON's `offer` is the strictest of them, which is lxp-esphome's rule 12.
- **`values`** are the option codes. A model whose codes mean something else gives its own.
- **`since` and `older`** hold a unit, scale and range that changed with the firmware, by HR 9's high byte.
- **`needs`** names the setting that must be on first; **`tranche`** is the [write order](../write-order.md).

## Checks

```bash
python3 tools/dongle_data.py                          # regenerate
python3 tools/dongle_data.py --check                  # data, output, and agreement with the per-register files
python3 tools/dongle_data.py --esphome ../lxp-esphome # published entities against the data
```

- ✅ **Nothing lost:** field, unit, scale, decimals, traced, rating, home, source, range, default and write order match the per-register
  docs in 138 of 140 places. The other two are deliberate (point 1 below). Names and descriptions aren't compared, because they were rewritten to name no model.
- ✅ **lxp-esphome agrees:** all 33 entities its three models publish from these registers match on register, bitmask, unit, scale,
  decimals, width, rating, range, options and the firmware version where HR 176 changes scale. Nothing rated high is left out.

## What it turned up

1. **Two ratings are too high in today's tables.** On the 18kPV, IR 142 and 143 say `high`, but
   [the reasons](../IR140_152-AFCI.md#why-these-ratings-18kpv) say the unit is only medium. The data says `high name, medium unit`.
   lxp-esphome already leaves both out.
2. **Bytes had no names.** lxp-esphome made up `LimitReason_lo`, `StatusPre` and so on for halves of a register. `parts` now names them.
3. **One quantity, two names.** The GridBOSS generator frequency is `Fgen` (IR 130) and the inverters' is `GenFreq` (IR 122). The same
   goes for `Vgen` (IR 3) and `GenVolt` (IR 121). One ID for each would be better. Not changed here.
4. **The arc-fault file was three subjects.** Its topic file is about half as long. The rest belongs in `grid` (the L1-N and L2-N voltages) and
   `debug` (limit reasons, status bytes), which the trial didn't write.

5. **A bare range doesn't say whose it is.** `0-5` for HR 120 on the 12000XP is the screen's, and `0-255` for HR 103 on the 18kPV is
   the Modbus write's. The data has to say which. What a 12000XP write to HR 120 accepts isn't in our docs at all.
6. **The manuals' ranges aren't in our docs.** lxp-esphome needs them and had looked them up itself: 0-25.5 kW for HR 103 (18kPV manual
   v2.4.2, portal screenshot on printed p.47) and 9 kW for HR 176 (6000XP spec table).
7. **A lead on the 18kPV's HR 176 scale.** The same screenshot allows 0-6553.5 kW, which is a whole 16-bit register at 0.1 kW. Our docs
   call the unit medium because no scale is traced. Not re-rated here.
8. **One option list isn't shared.** HR 120 bits 1-3 is one field in our docs, but on the 18kPV 1 means "wait for the start threshold",
   not "time windows". The trial keeps one field with its own `values`. A field of its own may be clearer, as lxp-esphome already
   gives it another name and a switch.
9. **The older 6000XP firmware's default is above its own limit:** HR 176 starts at 9000 W but takes no more than 8000.

## Not tried

- **Ranges that depend on another register** (HR 100 can't pass HR 169). `write-order.md` still holds those rules.
- **A register whose number moves with the firmware** (GridBOSS IR 555-599).
- **GridBOSS holding registers:** HR 103, 120 and 176 are served there, but nobody has assessed them.
- **Ratings for single parts or bits**, which some *Why these ratings* tables give.
- **Moving links:** lxp-esphome's `via:` lines point at the current files.
