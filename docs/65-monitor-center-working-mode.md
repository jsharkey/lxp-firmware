# 65 — What EG4's Monitor Center settings pages tell us

The owner saved the Monitor Center's **Working Mode** settings page for one 12000XP and one 18kPV. This note is what they add to
our register facts. Per-register facts and ratings live in the [topic files](wiring/ARM-UART5-dongle/topics/README.md), which are
authoritative. The files are private: `lxp-factory/monitor-center/`.

✅ = the page agrees with something we ran in emulation, 🟡 = only the page says it, ⚠️ = they disagree.

## What kind of source it is

- **It gives** EG4's internal parameter name for each setting, a label, a tooltip, a range and the options.
- **It gives no register numbers.** The site's server turns a name into a register, so a name counts for a register only where our own
  trace has the same setting.
- **The scripts matter more than the page.** They replace many ranges and fill in most option lists when the page loads, by model and by
  firmware. The ranges below are the ones after that, for the two models saved. They were worked out by reading the scripts, not by running
  the page.
- **It isn't one firmware's truth.** One page serves every firmware of a family, so a range can be wider or newer than our images.

## The model code, HR 0 and HR 1

This is the best find: EG4's names for the parts of the model code, which no manual, screen or PDF gives.

| bits | EG4's name | how it fits |
|---|---|---|
| HR 0 b0-4 | Rule | ✅ 18kPV: writing HR 203 sets these bits, and the site's numbering fits [that translation](wiring/ARM-UART5-dongle/topics/identity.md#the-grid-rule-hr-0-bits-0-4-on-the-18kpv). ⚠️ 12000XP: only 0, 1, 2, 5 and 8 fit |
| HR 0 b5-7 | Power Rating | ✅ 18kPV: all eight codes match the rated power we had emulated. 12000XP: six of seven; code 2 is 13 kW there, 12 kW in our image |
| HR 1 b0 | Measurement | ✅ meter or CT, as on the 18kPV's LCD |
| HR 1 b1-2 | Meter Brand | ✅ 0 Eastron, 1 WattNode. 🟡 2 reserved, 3 Chint |
| HR 1 b3 | US Version | ✅ with it set, HR 0 b0-4, HR 203 and HR 205 take only the US values |
| HR 1 b4 | Meter Type? | 🟡 one or three phases. The bit is a guess from the order in which the site sends the parts |

The same translation also names the LCD's `Regulation1` to `Regulation5` ([grid](wiring/ARM-UART5-dongle/topics/grid.md)).

## Other settings it settled or explained

| register | what's new |
|---|---|
| 18kPV HR 20 | ✅ the eight PV input options match the LCD's |
| 18kPV HR 119 | 🟡 CT power offset in W, -1000 to 1000. The firmware takes any word |
| 18kPV HR 176 | 🟡 0-6553.5 kW, so the scale is 0.1 kW. The default of 65535 shows as no limitation |
| 18kPV HR 220-223 | ✅ 0-100 %, up to 255 %, 40-59.5 V and 42-80 V, close to what a write takes. 🟡 An end point above full keeps AC coupling on for the loads |
| 18kPV HR 226 b3 | 🟡 stops the no-AC and AC-out-of-range warnings. The site's newer label is "Grid Loss Warning Clear" |
| both, HR 0 b10-14 | 🟡 lithium brand 0 is EG4 and 1 is EG4 Advanced, as the manuals say. 30 and 31 are lithium without communication, 15 and 16 cells |

**Mind this name:** the site's `FUNC_RUN_WITHOUT_GRID` is *Fast Zero Export* (HR 110 bit 1). Our *Run without grid* (HR 226 bit 3) is its
`FUNC_RUN_WITHOUT_GRID_12K`. Tools that copy the site's names can mix them up.

## Ranges that differ from what a write accepts

The rest of the ranges we compared agree. Where they don't, what our firmware accepts still wins; this only shows what EG4 lets its users pick.

| model | register | the site | a write |
|---|---|---|---|
| 12000XP | HR 99 charge voltage | 50.0-58.0 V | 48.0-59.0 V |
| 12000XP | HR 105 on-grid cut-off SOC | 10-90 % | 10-100 % |
| 12000XP | HR 125, 164 off-grid cut-off and warning SOC | 0-90 % | 0-100 % |
| 12000XP | HR 161 AC charge end SOC | 20-101 % | ⚠️ 20-100 %, so 101 is refused |
| 18kPV | HR 66, 74, 82 powers | 0-25.5 kW | ⚠️ up to the rated power, 12.0 kW |
| 18kPV | HR 101, 102 charge and discharge current | 0-4000 A | ⚠️ 0-250 A on FAAB-1B |
| 18kPV | HR 227 system charge limit, SOC | 10-101 % | 10-255 % |
| 18kPV | HR 22 PV start voltage | 90-370 V | ⚠️ 140-450 V |

## When settings appeared

The site shows some settings only from a certain firmware on. That dates them, by the two bytes of the version (HR 9 high byte first). 🟡 for all:

| model | from | setting |
|---|---|---|
| 12000XP | 06 | system charge limits |
| 12000XP | 07/09 | hybrid settings, max AC input power |
| 12000XP | 08/0A | lithium brands 30 and 31 |
| 18kPV | 18/18 | generator boost and cool-down. ✅ our own trace dates HR 179 bit 8 to FAAB-1818 too |
| 18kPV | 1F/1F | grid type 5, 220/127 V; CT ratios 4000:1 and 6000:1 |
| 18kPV | 26/26 | scheduled off-grid windows |
| 18kPV | 27/27 | New England grid rule |
| 18kPV | 2A/2B | second and third limits for each charge and discharge window |

From 0A (12000XP) and 2A (18kPV) the site also reads HR 1000-1017, and it reads HR 600-639 on the 18kPV. We have no ARM images that new, so what they
hold is open.

## Still open

- **The pages leave out what the owner's account can't see**, such as the grid-protection and reactive-power settings. The site's scripts name
  many of them, but their labels and ranges are on the older *Remote Set* pages.
- **A page saved after pressing *Read*** (the live page, not its source) would show each name with its value. Next to a register dump taken at the
  same time, that would tie names to registers directly.
