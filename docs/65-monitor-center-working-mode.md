# 65 — What EG4's Monitor Center settings pages tell us

The owner saved the Monitor Center's **Working Mode** settings page for one 12000XP and one 18kPV. This note is what they add to
our register facts. Per-register facts and ratings live in the [topic files](wiring/ARM-UART5-dongle/topics/README.md), which are
authoritative. The files are private: `lxp-factory/monitor-center/`.

✅ = the page agrees with something we ran in emulation, 🟡 = only the page says it, ⚠️ = they disagree.

## What kind of source it is

- **It gives** EG4's internal parameter name for each setting, a label, a tooltip, a range and the options.
- **It counts as much as the manual, for the model it was fetched for** and no other ([rule](wiring/ARM-UART5-dongle/provenance.md#monitor-center-documents-owner-decision-2026-12)).
  EG4's general Overview PDF is background only.
- **It gives no register numbers.** The site's server turns a name into a register, so a name counts for a register only where our own
  trace has the same setting.
- **The scripts matter more than the page.** They replace many ranges and fill in most option lists when the page loads, by model and by
  firmware. The ranges below are the ones after that. [`tools/monitor_center.py`](../tools/monitor_center.py) runs the page offline to
  get them. The 12000XP one is run as `ceaa-0709`, our reference image, as the saved unit's firmware is older and shows less.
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

## Ranges, as a source of their own

The site's range now stands beside the screen's, the manual's and the Modbus one for 259 settings (77 on the 12000XP, 102 on the 18kPV,
48 on the GridBOSS, 27 on the XR 60 and 5 on the 6000XP): the *site* column in
[`settings.md`](wiring/ARM-UART5-dongle/generated/settings.md), and "Monitor Center" in the topic files. A GridBOSS setting that each
port has counts once. Against what a write accepts, for the three models whose own page we have:

| model | settings | same | site narrower | site goes further | nothing to compare |
|---|---|---|---|---|---|
| 12000XP | 53 | 29 | 15 | 6 | 3 |
| 18kPV | 58 | 32 | 4 | 21 | 1 |
| GridBOSS | 24 | 5 | 9 | 10 | 0 |
| hours and minutes of the time windows, all three | 92 | 80 | 0 | 0 | 12 |

**Where they come from:**

- **12000XP and 18kPV:** the saved Working Mode page. The copies fetched on 2026-12-23 give the same ranges.
- **GridBOSS:** its own page, fetched the same day ([below](#the-gridboss)).
- **12000XP HR 20, HR 120 b4-5 and HR 146:** the older *Remote Set* page, as Working Mode doesn't have them.
- **The time windows:** 0-23 h and 0-59 min everywhere, as a write takes where we know that.

The site and the firmware giving the same odd limits, such as 38.4-57.0 V, is good evidence that the name, the unit and the scale are right.

**It is a citation, not a limit.** One page serves every firmware, so this range never changes what an `offer` in the JSON says, and
lxp-esphome doesn't use it.

The differences that matter most:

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

Smaller ones: a few SOC and voltage settings start one step lower on the site than a write allows. The smart load takes 0-100 % and
40-59 V for both ends there, where a write stops the start 5 % or 2 V short of the bottom and the end 5 % or 2 V short of the top.

### Ranges we left out

- **The Remote Set pages' other ranges.** About 15 per model differ from Working Mode, such as 0-140 A charge current on the 12000XP against 0-250 A.
  That page sets its limits only once a unit is picked, so what we have are its defaults. Working Mode was run for our own firmware.
- **18kPV HR 116, start discharge import:** the site gives only a minimum, 50 W, as the manual does.
- **The 18kPV's weekly schedule** (`remoteSetWeekly`): per day, two windows each of AC charge, charge first, forced discharge and peak shaving, all with 0-25.5 kW,
  0-100 % and 40-59 V. We know no registers for it.
- **Settings on a register we have only as a live-read name on the 12000XP.** HR 256-259 are in the data since; the others aren't:

| register | setting | the site |
|---|---|---|
| HR 120 | `BIT_SMART_LOAD_BASED_ON` (which bits isn't known) | 0-3 |
| HR 256-259 | two generator time windows | 0-23 h, 0-59 min |
| HR 370-375 | three smart-load time windows | 0-23 h, 0-59 min |
| HR 601 | `HOLD_BATT_VOLT_SAMPLE_DISABLE` | 0-2 |

- **Settings with no known register:** the battery calibration day counts (0-255), a state of charge per battery module (0-100 %, sixteen of them), the
  WattNode CT sizes (0-6000 A), and on the 18kPV the off-grid windows, a second generator charge pair and the
  separate power, SOC and voltage limits per charge and discharge window.

## The 6000XP, from the 12000XP's page

The 6000XP has no page of its own: the site's scripts send it to the 12000XP's. So the saved page can be run as if the selected unit were a
6000XP on 12/12 firmware, the generation of our `ccaa-xx12xx` image. `python3 tools/monitor_center.py` does that.

🟡 **This is weaker than a page saved for a real 6000XP.** What the scripts set by model is EG4's own answer. The rest is as the server
wrote it for the 12000XP. So only the ranges below, which the scripts set for the 6000XP, are in the data, and they raise no rating.

The scripts give the 6000XP these limits of its own:

| register | the site | the 6000XP manual | a write |
|---|---|---|---|
| HR 101 charge current | 0-140 A | 0-125 A | 0-110 A |
| HR 102 discharge current | 0-140 A | 10-140 A | 0-110 A |
| HR 168 AC charge battery current | 0-125 A | 0-125 A | 0-110 A |
| HR 177 generator input power | 0-7370 W | 0-7369 W | ✅ 0-7370 W |
| HR 198 generator charge current | 0-110 A | 0-110 A | ✅ up to 110 A |

- **HR 102:** the manual's 140 A isn't a one-off slip, as we had it. The scripts use 140 A for EG4's units and 110 A for the others.
  Our image still refuses more than 110 A.
- **All 50 settings compared with a write:** 24 are the same, 15 are narrower on the site and 11 go further.
- **What it shows:** AC couple is a use of the generator port there, not of the smart load port as on the 12000XP. The system charge limits, the
  generator cool-down time and the generator schedule are hidden on 0F/0F and shown on 12/12.

## The XR 60

**The scripts do know the XR 60, under another name.** They call it `Flex100` (FlexBOSS 100). They recognise it by a battery of the
higher voltage class, power code 12 and firmware `FCAA`, which is our XR 60 image's code. It uses the 18kPV's page.

✅ **The firmware agrees.** EG4's list gives the 16 power codes of this type, and the limits our image works out fit 12 of them. The other four
get its fallback ([table](wiring/ARM-UART5-dongle/topics/identity.md#xr-60)). That also settles that a real XR 60 is code 12, 18 kW, which we had only
inferred from the spec sheet.

The scripts set these ranges for it. Run as `FCAA-0709`, our image's release:

| registers | the site | a write |
|---|---|---|
| HR 100, 169 cut-off voltages; HR 228 system charge limit | 75-118 V | ✅ the same |
| HR 195 generator charge end; HR 201 PV charge stop | 80-118 V | ✅ the same |
| HR 99, 144, 159, 213, 223 | 75-118 V | from 80 V |
| HR 158, 194, 214, 222 | 75-118 V | up to 113 V |
| HR 202 forced discharge stop | 75-115 V | up to 118 V |
| HR 66, 74 charge powers | 0-54 kW | 0-16.5 kW at code 12 |
| HR 82 discharge power | 0-50 kW | 0-16.5 kW at code 12 |
| HR 103 feed-in power | 0-54 kW | 0-409.5 kW |
| HR 206, 232 peak shaving powers | 0-54 kW | ⚠️ 0-25.5 kW |
| HR 101 charge current | 0-160 A | 0-2240 A |
| HR 102 discharge current | 0-655 A | 0-2240 A |

- 54 kW is three units of 18 kW, so the site probably allows for a parallel system. 🟡 That is a guess.
- 🟡 The site refuses to turn on AC coupling below `FCAA-0709`.
- **The voltage settings are high** because of these ranges ([rule](wiring/ARM-UART5-dongle/provenance.md#a-model-with-no-screen-owner-decision-2026-12)).

### A real XR 60

EG4's public demo station has one, on firmware `FCAA-080A`. Its live, data and event pages and the history of 2026-12-22 and 23 (200 samples) are in
`lxp-factory/firmware_archive/eg4_demo/`. ✅ What the samples show:

- **Model code `0x01098E80`:** power code 12 (18 kW), lithium battery, US version.
- **States:** `0x20` AC Charge, `0x10` Battery Grid on, `0x00` Standby.
- **The powers add up to the energy counters** within about 2 % over both days, for charge, discharge, import, export, inverter and AC charge.
- **Battery:** about 102 V, and the highest and lowest cell voltages times 30 cells give it. Current times voltage gives the power.
- **IR 120 is half of IR 38,** exactly, every time. The two off-grid legs add up to IR 20.
- **Scales fit ours,** `BMS Limit Charge` 164.9 A in 0.1 A among them.

⚠️ **Headings that are wrong for it,** as our trace said they would be:

| register | heading | what it read | ours |
|---|---|---|---|
| IR 13 | `Vac(s)` | 25.7 V | why the battery may not charge or discharge |
| IR 14 | `Vac(t)` | 0 | a count of grid connections |
| IR 21, 22 | `Veps(s)`, `Veps(t)` | 281.6 or 307.2 V, and 6.4 or 9.6 V | why the unit last left a state |
| IR 67 | `tBat` | 2, all the time | a count of over-currents |
| IR 140, 141 | `afciCurrCh1`, `afciCurrCh2` | 1160, 1154 | grid leg voltages, 116.0 and 115.4 V |
| IR 133-138 | `eEpsL1N`, `eEpsL2N` | both 2.3 kWh, as the total | the total, twice |

## The GridBOSS

The site's name for it is Midbox. The first notes here came from four public scripts. Since 2026-12-23 we also have its page (`workingMode/midbox`) and
that page's own scripts, in `lxp-factory/firmware_archive/eg4_tour/`. The account has no GridBOSS, so the page holds names, labels and ranges but no values.

- ✅ **Trip times:** the script divides them by 100, or by 10 with `FUNC_TRIP_TIME_UNIT` on. That is our trace of HR 179 bit 5, so that bit and the 12
  trip times went to high.
- **It reads HR 0-380 and HR 2032-2158.** Correction: the older script stops at HR 319, and this note used to conclude that the site doesn't use HR 2000 and up.
- **Names without a range:** the grid trip points (HR 29-53), the generator's cool-down time and the per-port switches.
- 🟡 Smart port mode 3 is `INV` on the smaller GridBOSS Mini. An `EV Charger` option with the same number is commented out. Our image has no code for 3.
- **The shedding order is on the page:** `BIT_SMART_LOAD_SHEDDING_PRIORITY_1` to `_4`, each 0 Highest, 1 High, 2 Low or 3 Lowest. ✅ This fits our trace of HR 2103,
  a rank per port where the highest number is shed first. The page has no name that we can tie to the power limit, HR 2104.
- **The page also has the inverters' settings,** for the units behind the GridBOSS. Those aren't its own registers, so they aren't in its data.

Its ranges for a 48 V system. With XR 60s as the inverters, all the port voltages become 70-120 V. The six time windows per port are 0-23 h and
0-59 min, ✅ as a write takes:

| registers | the site | a write |
|---|---|---|
| HR 20 smart port modes | 0-2 | 0-3 |
| HR 177 generator rated power | 0-25.5 kW | ✅ the same |
| HR 197 generator charge end SOC | 0-100 % | 5-100 % |
| HR 198 generator charge current | 0-250 A | 0-4000 A |
| HR 226 generator warm-up | 30-600 s | ✅ the same |
| HR 228 generator remote auto turn-off | 5-20 min | 5-30 min |
| HR 230-233 smart load start and end SOC | 0-100 %, 0-100 % | 5-100 %, 0-95 % |
| HR 242-245 AC couple start and end SOC | 0-100 %, 0-100 % | 0-250 %, 5-255 % |
| HR 254-257 shedding start PV power | 0-25.5 kW | ✅ the same |
| HR 258-261 shedding start and end SOC | 0-100 %, 0-100 % | 5-100 %, 0-95 % |
| HR 194, 195 generator charge start and end | 40-57 V, 42-59 V | ✅ the same |
| HR 234-241 smart load start and end | 40-59 V, 40-59 V | 42-59 V, 40-57 V |
| HR 246-253 AC couple start and end | 40-52 V, 48-59 V | 40-57 V, 42-59 V |
| HR 262-269 shedding start and end | ⚠️ 40-52 V, 48-59 V | 42-59 V, 40-57 V |

⚠️ **The shedding pair looks swapped on the site.** The firmware wants the start above the end, as for a smart load, and its defaults are 54 V and
48 V. The site can't enter that start. It looks as if the AC couple limits were copied. ✅ The page contradicts itself: its own hint says the start must be at least
2 V above the end, but its limits are 40-52 V for the start and 48-59 V for the end.

⚠️ **The generator charge start SOC (HR 196) has the voltage's limits on the page,** 40-57. That is plainly a slip, so it isn't recorded. A write takes 0-95 %.

### The GridBOSS's stored-data page

`/web/analyze/midboxData`, fetched on 2026-12-23 with no GridBOSS on the account, so it gives column names but no values and no register numbers
(`lxp-factory/firmware_archive/eg4_hunt/`).

- ✅ **It covers the same quantities as our IR 1-130:** grid, generator, backup, non-backup and smart port voltage, current and power per leg, energy per day and
  in total, faults, warnings and the three frequencies. `load` in EG4's field names is headed "NBU", non-backup, which is our trace of IR 12, 13, 28, 29, 42 and 68.
- **Generator energy is there** (`eGenTodayL1`, `eGenTotalL1`). The community map calls IR 50 and IR 84/85 unknown; our trace has them as generator energy.
- **Energy fields are named L1 only,** and headed without a leg. That fits our trace: L1 and L2 are already added, and the registers between read 0.
- 🟡 **`internalFault` has no register in our map.** IR 120-121, just before the fault code, are the likeliest place, but our images always leave them 0.
- **The GridBOSS Mini has two smart ports:** the page hides ports 3 and 4 on it.
- The columns stop there: nothing from IR 500-599, and no relay state.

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

From 0A (12000XP) and 2A (18kPV) the site also reads HR 1000-1017, and it reads HR 600-639 on the 18kPV. We have the 18kPV's App 0x2A by now, and [docs/69](69-registers-by-firmware.md) covers these
registers there; we have no 12000XP App 0x0A, so what they hold on that model is open. By EG4's names, HR 1000-1017 belong to an
arc-fault detector ([below](#a-live-read-of-a-12000xp-2026-12-23)).

## EG4's names by register

Tied by meaning, each to a setting that our own trace has at that register. The time windows, on/off switches and the GridBOSS's names are left out; the tool has them. The 6000XP and XR 60 columns come from the other models' pages, run as those units.

| EG4's name | our field | 12000XP | 18kPV | 6000XP | XR 60 |
|---|---|---|---|---|---|
| `MODEL_BIT_BATTERY_TYPE` | `BatteryType` | HR 0 b8-9 | HR 0 b8-9 | HR 0 b8-9 | HR 0 b8-9 |
| `MODEL_BIT_LITHIUM_TYPE` | `LithiumType` | HR 0 b10-14 | HR 0 b10-14 | HR 0 b10-14 | HR 0 b10-14 |
| `MODEL_BIT_LEAD_ACID_TYPE` | `LeadAcidCapacity` | HR 0 b10-14 | — | HR 0 b10-14 | — |
| `MODEL_BIT_MEASUREMENT` | `AFCIPollEn` | — | HR 1 b0 | — | HR 1 b0 |
| `MODEL_BIT_METER_BRAND` | `MeterBrand` | — | HR 1 b1-2 | — | HR 1 b1-2 |
| `HOLD_PV_INPUT_MODE` | `PVInputModel` | HR 20 | HR 20 | — | HR 20 |
| `HOLD_START_PV_VOLT` | `StartPVVolt` | — | HR 22 | — | HR 22 |
| `HOLD_AC_CHARGE_POWER_CMD` | `ACChgPowerCMD` | — | HR 66 | — | HR 66 |
| `HOLD_AC_CHARGE_SOC_LIMIT` | `ACChgSOCLimit` | — | HR 67 | — | HR 67 |
| `HOLD_FORCED_CHG_POWER_CMD` | `ChgFirstPowerCMD` | — | HR 74 | — | HR 74 |
| `HOLD_FORCED_CHG_SOC_LIMIT` | `ChgFirstSOCLimit` | HR 75 | HR 75 | HR 75 | HR 75 |
| `HOLD_FORCED_DISCHG_POWER_CMD` | `ForcedDischgPowerCMD` | — | HR 82 | — | HR 82 |
| `HOLD_FORCED_DISCHG_SOC_LIMIT` | `ForcedDischgSOCLimit` | — | HR 83 | — | HR 83 |
| `HOLD_LEAD_ACID_CHARGE_VOLT_REF` | `ChargeVoltRef_holding` | HR 99 | HR 99 | HR 99 | HR 99 |
| `HOLD_LEAD_ACID_DISCHARGE_CUT_OFF_VOLT` | `CutVoltForDischg` | HR 100 | HR 100 | HR 100 | HR 100 |
| `HOLD_LEAD_ACID_CHARGE_RATE` | `ChargeCurr` | HR 101 | HR 101 | HR 101 | HR 101 |
| `HOLD_LEAD_ACID_DISCHARGE_RATE` | `DischgCurr` | HR 102 | HR 102 | HR 102 | HR 102 |
| `HOLD_FEED_IN_GRID_POWER_PERCENT` | `MaxBackFlow` | HR 103 | HR 103 | HR 103 | HR 103 |
| `HOLD_DISCHG_CUT_OFF_SOC_EOD` | `EOD` | HR 105 | HR 105 | HR 105 | HR 105 |
| `BIT_CT_SAMPLE_RATIO` | `FunctionEn1_CTSampleRatio` | — | HR 110 b5-6 | — | HR 110 b5-6 |
| `HOLD_SET_MASTER_OR_SLAVE` | `SetSystemType` | HR 112 | HR 112 | HR 112 | HR 112 |
| `HOLD_SET_COMPOSED_PHASE` | `SetComposedPhase` | HR 113 | HR 113 | HR 113 | HR 113 |
| `HOLD_VBAT_START_DERATING` | `VbatStartDerating` | — | HR 118 | — | HR 118 |
| `HOLD_CT_POWER_OFFSET` | `wCT_PowerOffset` | HR 119 | HR 119 | HR 119 | HR 119 |
| `BIT_AC_CHARGE_TYPE` | `stSysEnable_ACChargeType` | HR 120 b1-3 | — | HR 120 b1-3 | HR 120 b1-3 |
| `BIT_DISCHG_CONTROL_TYPE` | `stSysEnable_DischgCtrlType` | HR 120 b4-5 | — | — | — |
| `BIT_GENERATOR_CHARGE_TYPE` | `stSysEnable_GenChargeType` | HR 120 b7 | — | HR 120 b7 | — |
| `HOLD_SOC_LOW_LIMIT_EPS_DISCHG` | `SOCLowLimitForEPSDischg` | HR 125 | HR 125 | HR 125 | HR 125 |
| `HOLD_FLOATING_VOLTAGE` | `FloatChargeVolt` | HR 144 | HR 144 | HR 144 | HR 144 |
| `_12K_HOLD_LEAD_CAPACITY` | `BatCapacityMirror` | HR 204 ([live read](#a-live-read-of-a-12000xp-2026-12-23)) | — | HR 147, not checked live | — |
| `HOLD_LINE_MODE_INPUT` | `LineMode` | HR 146 | — | — | — |
| `HOLD_EQUALIZATION_VOLTAGE` | `EqualizationVolt` | HR 149 | — | HR 149 | — |
| `HOLD_EQUALIZATION_PERIOD` | `EqualizationInterval` | HR 150 | — | HR 150 | — |
| `HOLD_EQUALIZATION_TIME` | `EqualizationTime` | HR 151 | — | HR 151 | — |
| `HOLD_AC_CHARGE_START_BATTERY_VOLTAGE` | `ACChgStartVolt` | HR 158 | HR 158 | HR 158 | HR 158 |
| `HOLD_AC_CHARGE_END_BATTERY_VOLTAGE` | `ACChgEndVolt` | HR 159 | HR 159 | HR 159 | HR 159 |
| `HOLD_AC_CHARGE_START_BATTERY_SOC` | `ACChgStartSOC` | HR 160 | HR 160 | HR 160 | HR 160 |
| `HOLD_AC_CHARGE_END_BATTERY_SOC` | `ACChgEndSOC` | HR 161 | — | HR 161 | — |
| `HOLD_BATTERY_WARNING_VOLTAGE` | `BatLowVoltage` | HR 162 | — | HR 162 | — |
| `HOLD_BATTERY_WARNING_SOC` | `BatLowSOC` | HR 164 | — | HR 164 | — |
| `HOLD_AC_CHARGE_BATTERY_CURRENT` | `ACChgBatCurrent` | HR 168 | — | HR 168 | — |
| `HOLD_ON_GRID_EOD_VOLTAGE` | `OngridEOD_Voltage` | HR 169 | HR 169 | HR 169 | HR 169 |
| `HOLD_MAX_AC_INPUT_POWER` | `MaxGridInputPower` | — | HR 176 | — | HR 176 |
| `HOLD_MAX_GENERATOR_INPUT_POWER` | `GenRatePower` | HR 177 | HR 177 | HR 177 | HR 177 |
| `BIT_FAN_1_MAX_SPEED` | `Fan1MaxSpeed` | HR 178 b1-7 | — | HR 178 b1-7 | — |
| `BIT_FAN_2_MAX_SPEED` | `Fan2MaxSpeed` | HR 178 b9-15 | — | HR 178 b9-15 | — |
| `OFF_GRID_HOLD_GEN_CHG_START_VOLT` | `GenChgStartVolt` | HR 194 | HR 194 | HR 194 | HR 194 |
| `OFF_GRID_HOLD_GEN_CHG_END_VOLT` | `GenChgEndVolt` | HR 195 | HR 195 | HR 195 | HR 195 |
| `OFF_GRID_HOLD_GEN_CHG_START_SOC` | `GenChgStartSOC` | HR 196 | HR 196 | HR 196 | HR 196 |
| `OFF_GRID_HOLD_GEN_CHG_END_SOC` | `GenChgEndSOC` | HR 197 | HR 197 | HR 197 | HR 197 |
| `OFF_GRID_HOLD_MAX_GEN_CHG_BAT_CURR` | `MaxGenChgBatCurr` | HR 198 | HR 198 | HR 198 | HR 198 |
| `_12K_HOLD_CHARGE_FIRST_VOLT` | `PVChgFirstStopVolt` | HR 201 | HR 201 | HR 201 | HR 201 |
| `_12K_HOLD_STOP_DISCHG_VOLT` | `ForcedDischgStopVolt` | — | HR 202 | — | HR 202 |
| `_12K_HOLD_LEAD_CAPACITY` | `BatCapacityMirror` | — | HR 204 | — | HR 204 |
| `_12K_HOLD_GRID_TYPE` | `GridType` | — | HR 205 | — | HR 205 |
| `_12K_HOLD_GRID_PEAK_SHAVING_POWER` | `PeakShavingPower1` | — | HR 206 | — | HR 206 |
| `_12K_HOLD_GRID_PEAK_SHAVING_SOC` | `PeakShavingStartSOC1` | — | HR 207 | — | HR 207 |
| `_12K_HOLD_GRID_PEAK_SHAVING_VOLT` | `PeakShavingStartVolt1` | — | HR 208 | — | HR 208 |
| `_12K_HOLD_SMART_LOAD_START_VOLT` | `SmartLoadStartVolt` | HR 213 | HR 213 | HR 213 | HR 213 |
| `_12K_HOLD_SMART_LOAD_END_VOLT` | `SmartLoadEndVolt` | HR 214 | HR 214 | HR 214 | HR 214 |
| `_12K_HOLD_SMART_LOAD_START_SOC` | `SmartLoadStartSOC` | HR 215 | HR 215 | HR 215 | HR 215 |
| `_12K_HOLD_SMART_LOAD_END_SOC` | `SmartLoadEndSOC` | HR 216 | HR 216 | HR 216 | HR 216 |
| `_12K_HOLD_START_PV_POWER` | `SmartLoadStartPVPower` | HR 217 | HR 217 | HR 217 | HR 217 |
| `_12K_HOLD_GRID_PEAK_SHAVING_SOC_2` | `PeakShavingStartSOC2` | — | HR 218 | — | HR 218 |
| `_12K_HOLD_GRID_PEAK_SHAVING_VOLT_2` | `PeakShavingStartVolt2` | — | HR 219 | — | HR 219 |
| `_12K_HOLD_AC_COUPLE_START_SOC` | `ACCoupleStartSOC` | HR 220 | HR 220 | HR 220 | HR 220 |
| `_12K_HOLD_AC_COUPLE_END_SOC` | `ACCoupleEndSOC` | HR 221 | HR 221 | HR 221 | HR 221 |
| `_12K_HOLD_AC_COUPLE_START_VOLT` | `ACCoupleStartVolt` | HR 222 | HR 222 | HR 222 | HR 222 |
| `_12K_HOLD_AC_COUPLE_END_VOLT` | `ACCoupleEndVolt` | HR 223 | HR 223 | HR 223 | HR 223 |
| `HOLD_SYSTEM_CHARGE_SOC_LIMIT` | `SystemChargeSOCLimit` | HR 227 | HR 227 | HR 227 | HR 227 |
| `HOLD_SYSTEM_CHARGE_VOLT_LIMIT` | `SystemChargeVoltLimit` | HR 228 | HR 228 | HR 228 | HR 228 |
| `_12K_HOLD_GRID_PEAK_SHAVING_POWER_2` | `PeakShavingPower2` | — | HR 232 | — | HR 232 |
| `_12K_HOLD_GEN_COOL_DOWN_TIME` | `GenCoolTime` | HR 237 | HR 237 | HR 237 | HR 237 |

## A live read of a 12000XP (2026-12-23)

The owner read one 12000XP on `ceaa-0507` through the site, one register at a time (`eg4_session.js names --each` in `lxp-factory`). The site answers with the raw
word and EG4's names for it, so each name is tied to its register by a real unit. HR 0, 2 and 7 gave an error alone; they hold parts of longer values.

✅ **46 of the 47 names we could compare sit on the register we had.** The other is a correction: `_12K_HOLD_LEAD_CAPACITY` is HR 204, the copy of the battery
capacity, not HR 147. HR 147 holds the same number (150 Ah here), but the site has no name for it.

✅ **HR 602 read 10.** That is the default we traced for the arc-alarm channel mask, `0b1010`, so on this unit only channels 2 and 4 can raise the alarm. The site has no
name for it, so an owner can't see or change it there.

Names for registers that were unknown to us, or that no EG4 source had named. The tie is ✅, the meaning is 🟡 from the name alone:

| register | EG4's name | note |
|---|---|---|
| HR 122 | `HOLD_MAINTENANCE_COUNT` | 0 |
| HR 145 | `HOLD_OUTPUT_CONFIGURATION` | 0. The firmware doesn't serve it here |
| HR 163, 165 | `HOLD_BATTERY_WARNING_RECOVERY_VOLTAGE`, `..._SOC` | 0. Served on no model |
| HR 166, 167 | `HOLD_BATTERY_LOW_TO_UTILITY_VOLTAGE`, `..._SOC` | 0. Served on no model |
| HR 229 | `HOLD_OFFLINE_TIMEOUT` | our `HoldWord229`. Raw 360, shown as 36, so a scale of 0.1. The unit isn't given. On a GridBOSS HR 229 is the port switches |
| HR 234 | `SNA_HOLD_QUICK_CHARGE_MINUTE` | our `QuickChargeMinutes`. 0 when no quick charge runs. Before ceaa-07xx the firmware refuses writes; from there on a write starts a quick charge |
| HR 261 | `HOLD_DISCHG_RECOVERY_LAG_SOC`, `..._VOLT` | 0. Both names come from the one word |
| HR 370-375 | `HOLD_SMART_LOAD_START_HOUR_1`, `..._MINUTE_1` and so on | three smart-load windows, start then end, hour and minute in one word. All zero |
| HR 376 | `BIT_LITHIUM_TYPE_2` | a second lithium brand. 0 |
| HR 601 | `HOLD_BATT_VOLT_SAMPLE_DISABLE` | 0 |
| HR 603 | `FUNC_FREQUENCY_SELF_ADAPTATION_EN` | off |
| HR 606 | `FUNC_BATTERY_WARNING_BUZZER_EN` | off |
| HR 1000 | `BIT_AFCI_BRAND` | 0. HR 1000-1017 are for an arc-fault detector with its own updates |
| HR 1001 | `BIT_FONRICH_SUPPORT_OTA`, `BIT_FONRICH_OTA_STATUS` | 0. Fonrich is the detector's maker |
| HR 1002, 1003 | `HOLD_AFCI_SOFTWARE_VERSION`, `HOLD_AFCI_ALGORITHM_VERSION` | 0 |
| HR 1004-1017 | `HOLD_FONRICH_AFCI_OTA_0` to `_13` | 0 |

- **A name in an answer doesn't mean the unit has the setting.** The site decodes the same word for other models too: HR 229 also comes back as the GridBOSS's
  port switches, and HR 215-221 as the 100 kW LSP's. A register that reads zero may simply not exist on this firmware.
- ⚠️ **HR 226 read 0, yet the site showed `FUNC_RUN_WITHOUT_GRID_12K` as on.** So on this model the site shows some bit upside down, or doesn't take it from this word.
  Don't trust the site's *Grid Loss Warning Clear* switch on a 12000XP until it's explained. Its hint on the 18kPV page says that it stops the "No AC Connection" and
  "AC V/F out of range" warnings, which fits our XR 60 trace of bit 3 (warnings 16-18).

## The live-data page and the stored history

Studied 2026-12-23: the live-data page's scripts and answers, and the site's stored history for an 18kPV (`FAAB-1B1C`) and two 12000XPs (`ceaa-0202`, `ceaa-0507`), two
days each, 1565 samples. All in `lxp-factory/firmware_archive/` (`eg4_tour/`, `eg4_leads/`).

**The site doesn't know the model when it names a value.** It labels every word by the Modbus PDF, so on our models some columns aren't what they say. Multiply a "voltage" by 10 to
get the register back:

| site's column | register | what it really is |
|---|---|---|
| `Vacs`, `Vact` | IR 13, 14 | 12000XP: generator voltage, [status flags](wiring/ARM-UART5-dongle/topics/grid.md). 18kPV: no-discharge reason, grid on/off count |
| `Vepss`, `Vepst` | IR 21, 22 | 12000XP: run trace and next status, exit reason. 18kPV: exit reasons 1 and 2 |
| `tBat` | IR 67 | 18kPV before FAAB-26xx: the over-current trip count. It read 16 in all 523 samples, so it isn't a temperature. 12000XP: not served |
| `BatStatus5`-`9` | IR 90-94 | 12000XP: safety CPU status, not the battery ([decoded in part](wiring/ARM-UART5-dongle/topics/bms.md#real-unit-monitoring-log-12000xp)) |
| `Ppv`, `ePvDay`, `ePvAll` | IR 7, 28, 40-41 | ⚠️ the first PV string only, not the total: equal to `Ppv1` and so on in all 1565 samples. Add the strings yourself |

✅ **IR 21's low byte equals IR 0** in all 1042 samples of the 12000XPs. The high byte was `0x14` on-grid, `0x32` while AC charging and `0x27` off-grid.

**What the site calculates itself:**

- ✅ `pLoad` = `pToUser` + `pinv` - `prec` - `pToGrid`, within 2 W in 1561 of the samples. The backup (EPS) output isn't a term in it, so off-grid it leaves the load out.
- **Usage in kWh** = `eEps` + (`eToUser` - `eToGrid`) + (`eInv` - `eRec`), from the page's own hint for staff. The 18kPV adds `eGen`, and the 12000XP and 6000XP add `eACCouple`. ✅ It gives
  today's and the total figure of the `ceaa-0507` exactly.
- **An 18kPV on a newer protocol** (protocol 5 and "slave version" 0D and up, in the script's words) uses the inverter's own load counter instead, `eLoadDay` and `eLoadAll`. 🟡 By the name, IR 171-173.
- `consumptionPower114` and `pLoad170` in the live answer carry their register numbers: IR 114 and IR 170. ✅ This fits our `Pload_home` and `Pload`.

**Smart-load, EPS-load and grid-load power** (`smartLoadPower`, `epsLoadPower`, `gridLoadPower`) are shown on the 12000XP from 06, on the 6000XP (`ccaa`) from 12, and on the 18kPV
from 20/20. 🟡 On the XPs they fit our IR 232, 211 and 212 by name. All three read 0 here, on a unit with no smart load, so there is no value to check. That we serve none of
them on the 18kPV is as expected: we traced an older image.

## What the data pages gave the ratings

Applied 2026-12, under [the rule for data pages](wiring/ARM-UART5-dongle/provenance.md#monitor-center-documents-owner-decision-2026-12). Every row also needed our own trace to say the same.

| model | register | what the site has |
|---|---|---|
| GridBOSS | IR 8-15, 20-25, 34-41 | generator voltage, the other currents, smart port power, per leg |
| GridBOSS | IR 42, 50-58, 62-66 and the lifetime counters of the same | non-backup, generator, smart load and AC-couple energy; the Energy page heads today's in kWh |
| GridBOSS | IR 122, 124, 128 | fault code, warning code, phase-lock frequency |
| GridBOSS | HR 2103 | `Smart Load 1 Priority` to `4`, each from `Highest` to `Lowest` |
| 12000XP, 18kPV | IR 5008-5026 | the battery panel: volts, amps, SOC, SOH, cycles, highest and lowest temperature and cell voltage with their cell numbers, firmware version |
| 12000XP | IR 87, 96, 98 | the BMS's charge, discharge and force-charge permits; number of batteries; battery current |
| 12000XP | IR 211, 212 | `epsLoadPower`, `gridLoadPower` in W |
| 12000XP | IR 19 (name only), 77 b1, 153, 233-235 | power factor, the AC-couple flow, its watts, its energy in the usage sum |
| 18kPV | IR 77 b0, 123, 153, 175, HR 114 | the generator in place of the grid, generator watts, AC-couple watts, the overload countdown, a `Clear Function` button that always sends 1 |
| 18kPV | IR 0 = `0x04`, `0x0C`, `0x10`, `0x14` | `PV Grid on`, `PV Charge + Grid on`, `Battery Grid on`, `PV&Battery Grid on`, printed beside the code in the stored history |

- **The 6000XP** has the same ratings for these inverter registers (IR 87, 96, 98, 211, 212, 5008-5026) by [rule A](wiring/ARM-UART5-dongle/provenance.md#6000xp-lift-rules-owner-decision-2026-12), which compares its firmware
  with the 12000XP's. The site's pages don't count for it directly.
- **Six user overrides became unnecessary** and were retired: IR 98 on both XPs, IR 153 on the 12000XP and 18kPV, IR 233-235 on the 12000XP and IR 123 on the 18kPV.
- **Real units still haven't confirmed the AC-couple figures.** The site shows what EG4 means by them, not that the values are right.
- **Arc-fault columns raised nothing.** The site has currents, a flag word, arc and peak arc levels, but shows them for the 18kPV's series only. There our trace has grid
  voltages and limits in IR 140-143, and on the XPs, where the trace fits the names, the site hides them.
- **Nothing here settles** IR 126 or IR 500-599 on the GridBOSS.
- **The XR 60** has its readings from a real unit ([above](#a-real-xr-60)), under the rule for a model with no screen.

## When the Overview stopped counting

For a while in 2026-12 the general Overview PDF raised ratings on any model. It is now background only, and a page fetched for a model counts like that model's manual, a low
rating included. Every row that cited the Overview was rated again:

| model | register | rating | why |
|---|---|---|---|
| GridBOSS | HR 2103 shedding order | low → high | its own settings page has the four ranks per port |
| 18kPV | HR 227, 228 system charge limits | low → medium | its own pages have both; only the write limits and the default tie them to the registers |
| 18kPV | HR 20 PV input mode | high → very high | the LCD, the Modbus PDF and its own page have the same eight codes |
| 12000XP | HR 75 PV charge priority stop, evidence alone | high → very high | HMI, Modbus PDF and its own page. The owner's override still keeps it low |
| 6000XP | HR 176 grid input limit, HR 227, 228 system charge limits, HR 110 b5-6 CT ratio, HR 0, 1 model code | high → medium | the panel shows them, but its manual is silent and no page was fetched for it. The owner has since put all but HR 0 and 1 back to high by override |
| 6000XP | HR 23, 24 connect times and HR 75, evidence alone | high → medium | firmware and Modbus PDF only. All three were already kept low by an override |
| 12000XP | HR 66 AC charge power, name | high → medium | not on its pages |
| GridBOSS | HR 24 reconnect time, HR 110 b2 micro-grid, HR 321 and 2099 busbar rating, HR 227 cool-down (name) | high → medium | not in its manual's settings or on its page |

- **Unchanged, on better evidence:** the rest have the setting in the model's own manual chapter or on its own page. For example HR 25-28 and HR 60 on the 18kPV are in its manual v2.4.2 (p.49).
- **To get the 6000XP rows back on evidence:** its settings page, fetched with a 6000XP selected. The scripts have rules for a 6000XP, including one that shows the maximum AC input power from
  firmware 12, but they came with other models' pages.

## What the signed-in site doesn't give (2026-12-23)

Tried with `eg4_session.js inputs` and `hunt`, so nobody needs to repeat them:

- **Raw input registers: `noPermission`.** Three endpoints read input registers; this account may not use any. `remoteRead/readMultiInput` (a register range)
  and `remoteRead/readSingle` (`cmdType 4`) both answer `noPermission`; `remoteRead/readInput` wants a range *and* a named `inputParam` together and still 400s.
  Holding reads (`remoteRead/read`) work, so reading input registers is a maintenance/installer permission this owner-level account lacks. Diagnosed with
  `eg4_session.js inputprobe` (full logs in `lxp-factory/firmware_archive/eg4_inputs/probe_*.json`). The route to raw input registers is a dongle packet
  capture or the inverter's local RS485, not this site.
- **Setting templates** (`template/list`): none for the XR 60, FlexBOSS 18 or 21, 12kPV, 18kPV or 12000XP.
- **Firmware:** the lists by model add no files. They do confirm that `FCAA` is `FLEX_BOSS_100` and `IAAB` is `POWER_HUB`.
- **Dongle settings:** `readDatalogParam/read` answers `FIRMWARE_VERSION` and `INPUT_INTERVAL`, and refuses four guesses. The dongle on the online 12000XP runs `V2.07` and
  uploads every 120 (seconds, we assume).

## Doing it again

With `lxp-factory` checked out beside this repo:

- `python3 tools/monitor_center.py` lists every site range beside the write range.
- `--check` fails if the data no longer matches the pages, and `--apply` updates it. Run `make dongle-docs` after that.
- `--names` prints the table above.

The pages run side by side, about 10 s in all. For a newly saved page, add it to `PAGES` in the tool, or its settings' names to `NAMES`, `TIMES` or `GRIDBOSS`.

## Still open

- **The pages leave out what the owner's account can't see**, such as the grid-protection and reactive-power settings. The site's scripts name
  many of them, but their labels and ranges are on the older *Remote Set* pages.
- **The same read of an 18kPV** (`names --each`) would settle its own registers and the HR 226 question. Only a 12000XP was online.
- **The 18kPV's `BatStatus5` and `BatStatusInv`** come from a register we haven't found ([bms](wiring/ARM-UART5-dongle/topics/bms.md#conflicts)). The monitor
  site can't help: it won't serve input-register reads to this account (above). A dongle packet capture of the 18kPV is the way.
- **The GridBOSS's live page** wasn't saved: the site only loads that part for an account with a GridBOSS. Its stored-data page was ([above](#the-gridbosss-stored-data-page)).
