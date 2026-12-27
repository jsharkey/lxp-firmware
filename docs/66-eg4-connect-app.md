# 66 — What EG4's Connect phone app tells us

EG4 Connect can write an inverter through the dongle without the website (*Offline Mode*), so it carries a register number, scale, limits and options for every
setting, by model. This is the source that the Monitor Center couldn't be: it names registers, and it covers the XR 60 and the 6000XP. Per-register facts and
ratings live in the [topic files](wiring/ARM-UART5-dongle/topics/README.md), which are authoritative.

The app was read as files, version 3.0.0. **Nothing was tested on an inverter.** The files and the full table are private: `lxp-factory/eg4-apps/`.

✅ = agrees with something we ran in emulation, 📖 = read from our firmware's code, 🟡 = only the app says it, ⚠️ = they disagree.

## What kind of source it is

- **It counts as much as the model's own manual, for that model only** ([rule](wiring/ARM-UART5-dongle/provenance.md#eg4-connect-app-owner-decision-2026-12)).
- **It picks the list itself**, as off-grid, hybrid or GridBOSS, with exceptions for the XR 60. So the **6000XP and 12000XP share one list**, and it can't show a
  difference between them.
- **Its input registers don't count.** They are one table for every inverter, so a row doesn't show that a model has the value. IR ratings are unchanged.
- **EG4's older Monitor app** ties the website's names to registers, but by screen, and several models share a screen. It is a hint, not a signal.

## Ranges, as a source of their own

The app's range now stands beside the others: the *app* column in [`settings.md`](wiring/ARM-UART5-dongle/generated/settings.md), and "EG4 Connect" in the topic
files. It is the raw value the app would send. Like the site's, it is never offered, as one list serves every firmware. Against what a write accepts:

| model | settings | same | app narrower | app goes further | write range unknown |
|---|---|---|---|---|---|
| 12000XP | 48 | 11 | 20 | 10 | 7 |
| 6000XP | 46 | 13 | 19 | 14 | 0 |
| 18kPV | 62 | 29 | 18 | 15 | 0 |
| XR 60 | 43 | 12 | 17 | 14 | 0 |
| GridBOSS | 28 | 6 | 11 | 11 | 0 |

Where it goes further, the firmware refuses the excess. Most are one step at the bottom of a SOC range. The larger ones:

| model | register | the app | a write |
|---|---|---|---|
| 6000XP | HR 101, 102 charge and discharge current | 0-250 A | 0-110 A |
| 6000XP | HR 168 AC charge current | 0-140 A | 0-110 A |
| 6000XP, 12000XP | HR 198 generator charge current | 0-4000 A | 1-110 A, 1-250 A |
| 6000XP, 12000XP | HR 146 AC input range | has a third option, GEN | 0-1 |
| all but the GridBOSS | HR 90 off-grid voltage | has 277 V | refused |
| XR 60, 18kPV | HR 22 PV start voltage | 90-500 V | 100-370 V, 140-450 V |
| XR 60, 18kPV | HR 66 AC charge power | 0-25.5 kW | 0-16.5 kW, 0-12.0 kW |

## New registers

| register | what it is | how far we got |
|---|---|---|
| HR 256-259 | two generator run windows. Hour in the low byte, minute in the high byte | ✅ served on the XR 60, 12000XP and 6000XP, limits 0-23 h and 0-59 min. 📖 On the XR 60 the firmware compares them with its clock. ⚠️ The app lists them for the 18kPV, whose `FAAB-1Bxx` doesn't serve them ([generator](wiring/ARM-UART5-dongle/topics/generator.md)) |
| HR 233 bit 0 | quick charge, enable | ✅ XR 60 and 18kPV: on sets HR 234 to 60, off sets it to 0. On the 18kPV it charges from the grid until HR 234 is 0; on the XR 60 that a charge starts isn't shown |
| HR 234 | quick charge minutes | ✅ writable only while HR 233 bit 0 is on. We had said that the 18kPV refuses every write |
| HR 226 bit 10 | GridBOSS enable, on the XR 60 and 18kPV | 📖 stored, and read in many places on the XR 60. What it switches isn't traced |

It also settled the XR 60's CT ratio codes (HR 110 bits 5-6): 0 = 1000:1, 1 = 3000:1, 2 = 2000:1, which is how the DSP scales them.

## Where it disagrees with us

| register | the app | ours |
|---|---|---|
| HR 177 generator power limit, 6000XP and 12000XP | ⚠️ 0.1 kW steps | 1 W, traced. **The app would send 60 for 6 kW, which these take as 60 W** |
| HR 177 generator rated power, GridBOSS | ⚠️ whole W, up to 65535 | 0.1 kW, and only the low byte exists |
| HR 179 bit 3, XR 60 and 18kPV | ⚠️ Export PV Only | battery wake-up, from the Modbus PDF. Nothing we traced settles it, so it is rated conflict |
| HR 203 grid regulation, XR 60 and 18kPV | ⚠️ 3 Puerto Rico, 4 Kauai, 5 Brazil | 3 South Africa, 4 General, 5 Puerto Rico, 6 Kauai. The 18kPV's come from its screen |
| HR 110 bit 14, XR 60 | 🟡 Off-Grid Mode | Green function, from the other models. Still low |
| HR 110 bit 14, 18kPV | ✅ Off-Grid Mode | the same: our trace of the DSP and of App 0x26 agrees, so it is high |
| HR 67 end SOC and HR 145 output priority, 6000XP and 12000XP | ⚠️ lists them | not served |
| HR 2102 bit 0, GridBOSS | 🟡 installation location: 0 at the meter, 1 at the main panel | `InverterCommBypass`. Still low |

## What it did to the ratings

- **XR 60: 100 entries went from medium to high,** counting each hour and minute. Until now its settings couldn't pass medium, as it has no screen and a thin manual.
- **XR 60, from low:** HR 112, 205, 227 and the names of HR 203 and 234 are high. HR 11 bit 7, HR 20, 113, HR 226 bit 10 and HR 179 bits 2, 12 and 14 were medium, then high once
  [a model with no screen](wiring/ARM-UART5-dongle/provenance.md#a-model-with-no-screen-owner-decision-2026-12) no longer needed our trace to agree.
- **6000XP:** HR 227 and 228 are high on evidence, so their user override is retired. HR 110 bits 5-6 and HR 176 keep theirs, as the app shows those only on hybrids.
- **18kPV:** HR 227 and 228 went from medium to high.
- **GridBOSS:** HR 11 bit 1, 227 and 321 (also at 2099) went from medium to high, and HR 318 from low.
- **12000XP:** no change, beyond the new HR 256-259 at medium. HR 179 bits 9 and 10 stay low: HR 120 makes that choice there.

## Redoing it

```bash
python3 tools/eg4_app.py            # every setting: the app's range, a write's range, our rating
python3 tools/eg4_app.py --apply    # put the app's ranges in the data
python3 tools/eg4_app.py --check    # fail if the data's ranges aren't the app's
```

It needs the `lxp-factory` checkout beside this one. `eg4-apps/README.md` there says how the table is made from the app.
