# GridBOSS: energy counters

> **Dongle Modbus** (GridBOSS only). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->
<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 42 | EloadNB_day | Non-backup load energy today | Today's energy delivered to the non-backup load port, L1 + L2. | firmware trace |
| IR 44 | Eups_day | Backup load energy today | Today's energy delivered to the backup load (UPS) port, L1 + L2. | firmware trace |
| IR 46 | Eexport_day | Grid export energy today | Today's energy sent to the grid, L1 + L2. | firmware trace |
| IR 48 | Eimport_day | Grid import energy today | Today's energy taken from the grid, L1 + L2. | firmware trace |
| IR 50 | Egen_day | Generator energy today | Today's energy at the GEN port, from the same power as GenPower. L1 + L2, from Pgen_L1 and Pgen_L2: this device has no GenPower. | firmware trace |
| IR 52 | Eport1_load_day | Smart port 1 smart-load energy today | Today's energy delivered by smart port 1 while it is a smart load, L1 + L2. | firmware trace |
| IR 54 | Eport2_load_day | Smart port 2 smart-load energy today | Today's energy delivered by smart port 2 while it is a smart load, L1 + L2. | firmware trace |
| IR 56 | Eport3_load_day | Smart port 3 smart-load energy today | Today's energy delivered by smart port 3 while it is a smart load, L1 + L2. | firmware trace |
| IR 58 | Eport4_load_day | Smart port 4 smart-load energy today | Today's energy delivered by smart port 4 while it is a smart load, L1 + L2. | firmware trace |
| IR 60 | Eport1_ac_day | Smart port 1 AC-couple energy today | Today's energy taken in by smart port 1 while it is an AC couple, L1 + L2. | firmware trace |
| IR 62 | Eport2_ac_day | Smart port 2 AC-couple energy today | Today's energy taken in by smart port 2 while it is an AC couple, L1 + L2. | firmware trace |
| IR 64 | Eport3_ac_day | Smart port 3 AC-couple energy today | Today's energy taken in by smart port 3 while it is an AC couple, L1 + L2. | firmware trace |
| IR 66 | Eport4_ac_day | Smart port 4 AC-couple energy today | Today's energy taken in by smart port 4 while it is an AC couple, L1 + L2. | firmware trace |
| IR 68/69 | EloadNB_all | Non-backup load energy, lifetime | Lifetime energy delivered to the non-backup load port, L1 + L2. | firmware trace |
| IR 72/73 | Eups_all | Backup load energy, lifetime | Lifetime energy delivered to the backup load (UPS) port, L1 + L2. | firmware trace |
| IR 76/77 | Eexport_all | Grid export energy, lifetime | Lifetime energy sent to the grid, L1 + L2. | firmware trace |
| IR 80/81 | Eimport_all | Grid import energy, lifetime | Lifetime energy taken from the grid, L1 + L2. | firmware trace |
| IR 84/85 | Egen_all | Generator energy lifetime | Lifetime energy at the GEN port, counted as Egen_day. L1 + L2. | firmware trace |
| IR 88/89 | Eport1_load_all | Smart port 1 smart-load energy, lifetime | Lifetime energy delivered by smart port 1 while it is a smart load, L1 + L2. | firmware trace |
| IR 92/93 | Eport2_load_all | Smart port 2 smart-load energy, lifetime | Lifetime energy delivered by smart port 2 while it is a smart load, L1 + L2. | firmware trace |
| IR 96/97 | Eport3_load_all | Smart port 3 smart-load energy, lifetime | Lifetime energy delivered by smart port 3 while it is a smart load, L1 + L2. | firmware trace |
| IR 100/101 | Eport4_load_all | Smart port 4 smart-load energy, lifetime | Lifetime energy delivered by smart port 4 while it is a smart load, L1 + L2. | firmware trace |
| IR 104/105 | Eport1_ac_all | Smart port 1 AC-couple energy, lifetime | Lifetime energy taken in by smart port 1 while it is an AC couple, L1 + L2. | firmware trace |
| IR 108/109 | Eport2_ac_all | Smart port 2 AC-couple energy, lifetime | Lifetime energy taken in by smart port 2 while it is an AC couple, L1 + L2. | firmware trace |
| IR 112/113 | Eport3_ac_all | Smart port 3 AC-couple energy, lifetime | Lifetime energy taken in by smart port 3 while it is an AC couple, L1 + L2. | firmware trace |
| IR 116/117 | Eport4_ac_all | Smart port 4 AC-couple energy, lifetime | Lifetime energy taken in by smart port 4 while it is an AC couple, L1 + L2. | firmware trace |

<!-- End of the generated part. -->

## Behavior

⚠️ **On an inverter these numbers are something else:** its own energy counters ([energy](energy.md)), faults, temperatures,
running time and the battery block ([faults](faults.md) to [parallel](parallel.md)). IR 42-59 are 0.1 kWh on both
devices but count different things, so a wrong device type gives believable numbers.

- **Thirteen counters, each twice:** today's energy in one register, and the lifetime total in a pair, `value = IR[n] + 65536 * IR[n+1]`.

  | counter | today | lifetime |
  |---|---|---|
  | non-backup load energy | 42 | 68/69 |
  | backup load energy | 44 | 72/73 |
  | grid export energy | 46 | 76/77 |
  | grid import energy | 48 | 80/81 |
  | generator energy | 50 | 84/85 |
  | smart port 1 smart-load energy | 52 | 88/89 |
  | smart port 2 smart-load energy | 54 | 92/93 |
  | smart port 3 smart-load energy | 56 | 96/97 |
  | smart port 4 smart-load energy | 58 | 100/101 |
  | smart port 1 AC-couple energy | 60 | 104/105 |
  | smart port 2 AC-couple energy | 62 | 108/109 |
  | smart port 3 AC-couple energy | 64 | 112/113 |
  | smart port 4 AC-couple energy | 66 | 116/117 |
- ⚠️ **L1 and L2 are already added together.** The registers in between (IR 43, 45, … 67 and 70/71, 74/75, … 118/119) are always 0, not a second
  leg. Don't look for a split, and don't double the value.
- **Grid import and export are net of the two legs.** 2000 W in on L1 and 1500 W out on L2 counts as 500 W of import.
- ⚠️ **A total under 100 W isn't counted.** The test is on L1 + L2 of each port, so a steady small load never shows up. The power registers
  cut off differently, at 80 W per leg ([gridboss-voltages-powers](gridboss-voltages-powers.md)), so adding up those won't match exactly.
- **A smart port counts by its mode** ([HR 20](gridboss-smart-ports.md)): smart load into one counter, AC couple into the other, unused into neither. Changing the
  mode leaves the old counter where it was.
- **Today's counters go to 0 when the unit's clock passes midnight.** They also go to 0 on any jump to a later date. Setting the clock back
  while it runs doesn't clear them.
- **After a restart** today's counters carry on only if the clock shows the same date and an hour no earlier than the last save. Otherwise they start at 0.
  Lifetime totals are kept.
- ⚠️ **A power cut can lose up to an hour.** The counters are saved when the clock's hour changes. The factory also meant to save
  every few minutes, but that never happens ([docs/31 Q40](../../../31-factory-quirks.md#q40--gridboss-never-makes-its-periodic-energy-save)). A lifetime total can therefore step back after an
  outage.
- ⚠️ **Writing 1 to HR 11 clears all of them,** lifetime included, and saves the zeros. It is the inverters' clear-energy command
  ([commands](commands.md)).

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| IR 42 | EloadNB_day | kWh | 0.1 | 1 | no | high | read-only |
| IR 44 | Eups_day | kWh | 0.1 | 1 | no | high | read-only |
| IR 46 | Eexport_day | kWh | 0.1 | 1 | no | high | read-only |
| IR 48 | Eimport_day | kWh | 0.1 | 1 | no | high | read-only |
| IR 50 | Egen_day | kWh | 0.1 | 1 | no | high | read-only |
| IR 52 | Eport1_load_day | kWh | 0.1 | 1 | no | high | read-only |
| IR 54 | Eport2_load_day | kWh | 0.1 | 1 | no | high | read-only |
| IR 56 | Eport3_load_day | kWh | 0.1 | 1 | no | high | read-only |
| IR 58 | Eport4_load_day | kWh | 0.1 | 1 | no | high | read-only |
| IR 60 | Eport1_ac_day | kWh | 0.1 | 1 | no | high | read-only |
| IR 62 | Eport2_ac_day | kWh | 0.1 | 1 | no | high | read-only |
| IR 64 | Eport3_ac_day | kWh | 0.1 | 1 | no | high | read-only |
| IR 66 | Eport4_ac_day | kWh | 0.1 | 1 | no | high | read-only |
| IR 68/69 | EloadNB_all | kWh | 0.1 | 1 | no | high | read-only |
| IR 72/73 | Eups_all | kWh | 0.1 | 1 | no | high | read-only |
| IR 76/77 | Eexport_all | kWh | 0.1 | 1 | no | high | read-only |
| IR 80/81 | Eimport_all | kWh | 0.1 | 1 | no | high | read-only |
| IR 84/85 | Egen_all | kWh | 0.1 | 1 | no | high | read-only |
| IR 88/89 | Eport1_load_all | kWh | 0.1 | 1 | no | high | read-only |
| IR 92/93 | Eport2_load_all | kWh | 0.1 | 1 | no | high | read-only |
| IR 96/97 | Eport3_load_all | kWh | 0.1 | 1 | no | high | read-only |
| IR 100/101 | Eport4_load_all | kWh | 0.1 | 1 | no | high | read-only |
| IR 104/105 | Eport1_ac_all | kWh | 0.1 | 1 | no | high | read-only |
| IR 108/109 | Eport2_ac_all | kWh | 0.1 | 1 | no | high | read-only |
| IR 112/113 | Eport3_ac_all | kWh | 0.1 | 1 | no | high | read-only |
| IR 116/117 | Eport4_ac_all | kWh | 0.1 | 1 | no | high | read-only |

<!-- End of the generated part. -->

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis, plus readings from other owners' units where a basis says so ([live-report rule](../provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)). Addresses are IAAB-16's.

- **Served from:** thirteen 30-byte records in three saved blocks. The grid, load, UPS and generator records start at `0x2000A8E8`, the smart-load ones at
  `0x2000A9E8` and the AC-couple ones at `0x2000AAE8`. IAAB-13: `0x200073B0`, `0x200074B0`, `0x200075B0`, with the same offsets.
- **Record layout:** today u16 at `+0`, lifetime u32 at `+6`, running remainder u32 at `+0x12`. Two more words at `+2` and `+4` are only ever cleared.

### Why these ratings

| field | basis |
|---|---|
| IR 44, 46, 48, 60, 68/69, 72/73, 76/77, 80/81, 104/105 | **high:** firmware trace and black-box runs on both images, and on a real IAAB-1600 each matched the site's value for the same counter ([below](#live-readings); [live-report rule](../provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)) |
| the rest | **high** (Monitor Center scripts: the Energy page's list for the GridBOSS has `E_nonBackup(kWh)`, `E_gen(kWh)`, `E_smartLoad1(kWh)`-`4` and `E_ACcouple1(kWh)`-`4`, and the data page has the lifetime ones, such as `eGenAll`; firmware trace and black-box runs that agree on both images) ([Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12)). The lifetime fields have no unit there, but one count adds to today's and to the lifetime register alike. These read 0 on the live unit |
| which port | proven: each counter adds up the power behind the matching IR 26-41 register, whose port is [identified there](gridboss-voltages-powers.md#why-these-ratings-ir-26-41) |
| 0.1 kWh | proven: one count is 7 200 000 steps of 0.1 W, taken twice a second, which is 360 kJ. The half second is confirmed by the clock, which the same task moves on by one second every two passes |
| import and export | the site calls IR 46 and 76/77 energy to the grid, and IR 48 and 80/81 energy from it |
| IR 50, IR 84/85 | the community map calls these unknown. The trace is the only source for the numbers; EG4's data page and Energy page have generator energy, by name |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| all | GridBOSS manual v1.1.6 | — | silent on energy counters |
| IR 42, 44, 46, 48 | community map (`pylxpweb` 0.9.40) | `eLoadTodayL1`, `eUpsTodayL1`, `eToGridTodayL1`, `eToUserTodayL1` | same quantities, but labelled L1 |
| IR 52-66 | community map | smart-load and AC-couple energy, ports 1-4 | same quantities and order, labelled L1 |
| IR 68-117 | community map | lifetime versions | same, 32-bit, 0.1 kWh, labelled L1 |
| IR 50, IR 84/85 | community map | — | unknown |
| IR 42-117 | EG4's GridBOSS data page | `eLoadTodayL1`, `eGenTodayL1`, `eGenTotalL1` … | every quantity in our map, generator energy included. L1 names only, headed without a leg ("eNBU Day"). No register numbers |
| IR 42-66 | EG4's Energy page, its list for the GridBOSS | `E_nonBackup(kWh)`, `E_backup(kWh)`, `E_toGrid(kWh)`, `E_toUser(kWh)`, `E_gen(kWh)`, `E_smartLoad1(kWh)` …, `E_ACcouple1(kWh)` … | the same quantities, in kWh |

### How a count is made

1. The averages behind the power registers, `0x2000B498`-`0x2000B4D4`, are refreshed every 25 passes of a 20 ms task.
2. Straight before that refresh's cut-off step, `0x08032214` (same address in IAAB-13) adds L1 and L2 of each port, skips the total if it is under 1000 (100 W), and
   adds the rest to the record's remainder.
3. At 7 200 001 it subtracts 7 200 000 and adds 1 to both today and lifetime.

**Emulation, both images.** One port at a time at 3600 W per leg:

| run | result |
|---|---|
| 100 passes (50 s) | nothing yet: the test needs one step more than 0.1 kWh |
| 101 passes | exactly one count in the today register and lifetime pair of the table above, and nowhere else |
| 201 passes | two counts |
| smart port, mode 0 or 3 | nothing |
| 99.9 / 100.0 W in total | not counted / counted (an AC couple needs just over 100 W) |
| 70 W on each leg | counted as 140 W |
| lifetime at 65535, one more count | carries into the high word |

### Live readings

[pylxpweb live report](https://github.com/joyfulhouse/pylxpweb/blob/f634bdfde672148efedb9ddfd77592e66db04430/docs/registers/live/REPORT.md), IAAB-1600, 16 uploads against local reads. All nine matched every time.

| IR | site field | different values |
|---|---|---|
| 44 | backup load, today | 14 |
| 72/73 | backup load, lifetime | 14 |
| 46, 48 | to grid, from grid, today | 1 each, not zero |
| 76/77, 80/81 | to grid, from grid, lifetime | 1 each |
| 60, 104/105 | AC couple port 1, today and lifetime | 1 each |
| 68/69 | non-backup load, lifetime | 1 |

- **The single values are long numbers that differ from each other** ([another reading of the same unit](https://github.com/joyfulhouse/pylxpweb/blob/bad771df981b565ef5feaca78823cc6d2728e00e/docs/registers/live-codex/input.csv) lists them), so a chance match is out.
- **The report held these back** because it compared L1 + L2 and couldn't tell how the sum was split. Here that is settled: the firmware puts the whole sum in the first register and serves 0 in the second. The
  site showed 0 for every L2 field, as predicted.
- **The local values did come off the unit.** The tool takes a whole refresh from one source, and in the same refreshes the grid current differed from the site's.

### Reset and saving

| function | what it does |
|---|---|
| `0x08032100` | the clock: one second per two passes |
| `0x0801E240` | clears today's counters on a later date, and asks for a save on every new hour |
| `0x0801DA12` | loads the saved records at start |
| `0x0800EDC0` | func-06 handler: HR 11 bit 0 clears the three blocks |

**Emulation of the day change** (IAAB-16, flash routines stubbed; the next-hour and next-day rows also on IAAB-13):

| clock, against the last save | while running | at start |
|---|---|---|
| same date, same or later hour | kept | kept |
| same date, earlier hour | kept | cleared |
| next day, next month, next year | cleared | cleared |
| earlier date | kept | cleared |

Lifetime totals were kept in every case.

### Conflicts

- **The community map's L1 labels are wrong for these images:** the values are L1 + L2 and the L2 registers read 0. Its power and current registers really are per leg.
- **IR 105-108** also appear there as smart-port status. These images serve energy words: 105 is a high word, 106 and 107 are 0, and 108 is a low word.

## Test coverage

- **None.** The checks above ran in throwaway scripts on the private images. We have no GridBOSS firmware of our own to test.

## History

- [docs/62](../../../62-gridboss-iaab.md) first gave these the community map's names and left open whether they held L1 or both legs.
- 2026-12: nine counters went from medium to high on another owner's live readings, which also confirmed that L2 reads 0.
- 2026-12: the other seventeen counters went from medium to high on EG4's data page and Energy page. This file said that the site has no field for generator energy; it has.
