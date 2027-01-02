# docs/81 — What lxp-esphome could do with the factory firmware as it is

Ideas for [lxp-esphome](https://github.com/jsharkey/lxp-esphome) that need only the dongle's Modbus registers, no change to the inverter's firmware.
[docs/38](38-oss-feature-ideas.md) has the ideas for our own firmware. Several of those turn out to be possible from outside as well. The model for how to
do an experiment is lxp-esphome's off-grid simulation ([docs/80](80-simulating-a-grid-outage.md)).

> **Brainstorm (2026-12). Nothing here is implemented, and nothing was tried on a real unit.** Register facts come from the
> [register data](wiring/ARM-UART5-dongle/README.md) and the docs named, and were not run again for this note, except the reconnect hold below. What a feature would do
> with them is a proposal.

Marks: ✅ emulated or traced elsewhere in the corpus, 🟡 inferred here, ⚠️ open or risky. "XPs" are the 12000XP and 6000XP. Many registers here are rated
low or medium, so publishing them needs the owner's decision or an `experimental_` option.

## Two facts that shape the list

### Frequent writes may wear out the 12000XP

- ✅ After every save of slot 0 (main settings) or slot 5 (grid and power settings), the 12000XP's App also erases and rewrites a page of the
  ARM's **internal** flash ([docs/23](23-arm-config-writer.md#internal-flash-mirror-for-slots-0-and-5)). Saves are made from a dirty flag, so writes close together can share one.
- 🟡 STM32F1 parts are typically rated for about 10,000 erases of a page. That is general knowledge, not looked up for this note, and the exact MCU is still open. One saved write a minute would reach it in
  **7 days**, one every 15 minutes in 104 days.
- The SPI flash isn't the limit: 32 records a slot at a typical 100,000 erases is about 3 million saves.
- ⚠️ Not traced on the 6000XP, 18kPV or XR 60. Also open: whether writing the value a register already has causes a save.

So a feature should write only on a real change, limit how often, and prefer registers that aren't saved.

### Some registers on the XPs are lost at a restart

✅ Lost at a restart, emulated. 🟡 So they probably never reach the flash; that still has to be checked by watching for a save after the write.

| Register | What it is | Models |
|---|---|---|
| HR 126-131 | half-hour charge marks | 12000XP, 6000XP |
| HR 234 | quick charge minutes | 12000XP, 6000XP |
| HR 226 b15 | 20-minute generator charge. The register's other bits are saved | 12000XP, 6000XP |
| HR 604 | manual fan speed | 12000XP, 6000XP |

On the 18kPV and XR 60, HR 126-131 are kept, so they are saved.

## Best five

### 1. Faults that the 18kPV hides (read only)

✅ On App 0x1B, E014 (bus short circuit), E022 (hardware over-current) and W024 (GFCI module fault) are taken out of IR 60-63 and shown in IR 6 bits 5, 1 and 0.
With E014 or E022 alone, IR 0 reads 0: **standby, with no fault** ([docs/74](74-18kpv-status-words.md)). App 0x2A has the same code (read, not run).

lxp-esphome publishes only the high byte of IR 6, as *Run trace (raw)*. Proposal: merge the three bits into *Fault codes*, *Warning codes* and their summaries.

⚠️ The XR 60's IR 6 has to be checked separately.

### 2. Day-ahead planner

HR 126-131 hold 48 half-hour slots of two bits, the earliest in the lowest bits. All six go in one function 0x10 write.

| Model | Marks that act | Needs |
|---|---|---|
| 18kPV | 1 AC charge, 2 PV charge priority, 3 forced discharge | HR 21 b7, b11 or b10 on; for AC charge also HR 120 b1-3 other than 1 |
| XR 60 | 1 AC charge | HR 21 b7 on, HR 120 b1-3 other than 1 |
| 12000XP, 6000XP | 1 AC charge | HR 120 b1-3 other than 0 |

✅ [docs/76](76-raising-confidence.md) and the [register page](wiring/ARM-UART5-dongle/topics/ac-charge.md). This corrects [Q5](31-factory-quirks.md), which called the table dormant.

- Home Assistant sends tomorrow's plan once a day, from prices and the solar forecast.
- **The table repeats every day.** If Home Assistant dies, yesterday's plan runs again. On the XPs the dongle could clear each slot once it has passed. On the models
  that save the table, one clear a day is better.
- ⚠️ To settle: how the marks combine with the ordinary windows, with limits of their own from App 0x2A, and with the 18kPV's weekly schedule.

### 3. Loose neutral alarm (read only)

A failing neutral shows as one leg's voltage rising while the other falls, following the imbalance of the loads. The registers are published already: grid legs at IR 193/194 (XPs)
and IR 140/141 (18kPV from App 0x17), EPS legs at IR 127/128.

🟡 Fit the difference between the legs against the difference in leg power or current, and warn when the slope grows. ⚠️ A house with a sound neutral has some slope too, so it needs a baseline.
Grid load per leg isn't measured directly on every model. This would be a hint to call an electrician, not a safety device.

### 4. Battery cable resistance (read only)

IR 4 is the BMS's voltage on lithium, and IR 107 the inverter's own sample. Their difference against the battery current (IR 98) is the resistance of cables, lugs and breaker.
A rising trend suggests a loose lug.

🟡 A step of 0.1 V at 100 A is 1 mΩ, so it takes a fit over many load changes, not one reading. The fit also removes a fixed offset, such as the XR 60's 0.5 V
([Q104](31-factory-quirks.md)). ⚠️ The two voltages must be read close together. Useless with lead-acid, where IR 4 can be the inverter's own sample.

### 5. "Why isn't it charging?" (read only)

One text built from words we have decoded:

| Model | Words | Where |
|---|---|---|
| 18kPV | IR 6 high byte (why it stays in its state), IR 13 (last reason for no discharge or charge; never cleared), IR 144 (what limits it), IR 148 (grid not accepted, from App 0x20) | [docs/74](74-18kpv-status-words.md) |
| XPs | IR 14 (charge and discharge allowed or wanted), IR 90-95, IR 600-603 (bits behind the last stop) | [docs/71](71-xp-status-words.md), [docs/73](73-dsp-debug-table.md) |

It can also name traps that no register shows, such as the XPs' 10-minute hold after a charge limit ([Q96](31-factory-quirks.md)), or *Charge last* keeping PV from the
battery all day ([Q89](31-factory-quirks.md)).

## More that only reads

| Idea | Uses | Notes |
|---|---|---|
| PV insulation trend: damp or chewed wiring before W020 | IR 579, XPs | ✅ below 100, five times in a row, raises W020. 0 until a test has run, and only with the ISO check on. Unit probably kΩ |
| Arc-level margin to the alarm | IR 145-152 and HR 180, XPs | needs PV arc detection on |
| Peak load per output leg since the last report | IR 129-132; IR 586-588 on the 12000XP | Home Assistant can work out the headroom itself. The dongle only adds the peaks between reports, and shedding that works without it. 🟡 That IR 586-588 are load in 0.1 % of rated is inferred ([docs/71](71-xp-status-words.md)) |
| Motor-start stress: how fast the over-current count climbs | 18kPV: IR 67, or IR 151 from App 0x26 | from DSP 0x16, E022 comes after 10,000 periods. A slow drift is harmless ([docs/68](68-ocp-trip-counter.md)) |
| Clogged fan or filter: temperature rise per kW against its own history | IR 65, 66 and power | 🟡 needs the ambient temperature, or a long baseline |
| Wasted solar: how much PV is being held back | PV voltage and power; IR 648 and 645-646 (12000XP), IR 521-522 (6000XP) | 🟡 throttled when there is a reason (battery full, export limit), PV voltage is above its usual point, and PV power follows the load. The amount is only an estimate: with an ideal panel curve, 1 % error in open-circuit voltage gave about 3 % error at 95 % output, 10-13 % at 60 % and 17-22 % at 20 % |
| Weak or shaded string: PV inputs against each other and their history | IR 1-3, 7-9 | |
| Weak pack: uneven current, resistance from load steps, cell spread, other firmware than its neighbours | IR 5000 and up | |
| SOC check: count the current and compare | IR 5, 98 | 🟡 shows when the BMS needs a full charge |
| Unexpected restart | IR 123, XPs | wraps at 65536 s, about 18 h, so allow for that |
| Flight recorder: poll fast after a state change or fault, and keep the samples before it | the dongle's RAM | docs/38 §6.1 from outside. An 18kPV on App 0x1B looks at the port only every 0.5 s, so changes under a second are missed |
| Peaks and dips between two reports to Home Assistant | the same fast polling | docs/38 §3.5 |
| "Who changed my settings?": log changes that the dongle didn't make | the 5-minute settings read | finds the screen, EG4's app, a parallel unit, or a firmware side effect |
| Settings audit: warn about known traps | settings | HR 43 under HR 42 (a test not undone), limits left open after *Micro-grid* ([Q54](31-factory-quirks.md)) or a generator behind a GridBOSS ([Q53](31-factory-quirks.md)), an unlisted HR 203 ([Q57](31-factory-quirks.md)) |

## Ideas that write

Rules for all of them, as the off-grid simulation already has: off by default, refused with `settings_read_only`, a lease that ends without a keepalive, the old value in the dongle's flash before the first write,
a restore only if our value is still there, and a limit on how often it writes.

| Idea | Registers | Notes |
|---|---|---|
| Off-grid simulation for the XPs | HR 105 (or HR 169) under the battery's level | ✅ emulated in [docs/80](80-simulating-a-grid-outage.md). AC First, AC charge and hybrid mode must be off. Safer than on the 18kPV, as the XP takes the grid again at the cut-off |
| Grid charge that has to be renewed | HR 234, XPs | write 20 minutes, renew every 10. It ends by itself if Home Assistant dies. ✅ counts down on its own. On the 18kPV and XR 60, HR 233 b0 has to be on first, and it is saved |
| Demand-charge guard | HR 206 (18kPV), HR 176 (XPs) | follow the utility's 15-minute average and move the limit only when needed. HR 206 needs peak shaving on and acts in its windows. HR 176 needs DSP 0x09 (12000XP) or 0x12 (6000XP) |
| Grid setpoint through the CT offset | HR 119 | 🟡 a biased meter reading should make the inverter hold an import or export of our choice. ⚠️ Sign and effect weren't traced to the DSP. ±199 W on the XPs, and ±1000 W on EG4's page for the 18kPV. Saved on every write |
| Smart load as a solar relay | HR 215-217 (213, 214 by voltage) | move the thresholds around the present SOC and PV power. On grid it also needs PV power above HR 217, so it can't be forced on at night. Start and end must stay 5 % apart on the XPs. Stays clear of HR 179, which turns PV arc protection off on ceaa-07xx ([Q20](31-factory-quirks.md)) |
| Generator exercise | HR 110 b7, 18kPV and XR 60 | about 20 minutes without charging, then it clears itself. Stops after 2 minutes if no generator power comes. ⚠️ On the XPs this bit is the buzzer |
| Fan boost before a heavy charge | HR 604, XPs | ⚠️ it replaces the automatic speed, so a low value could overheat the unit. Offer only a short boost to 100 %, then 0 |
| Profiles: storm, away, summer | several | *storm*: charge from the grid and raise the reserve, with an end time |
| Settings backup and restore | all | restore in the order of [write-order](wiring/ARM-UART5-dongle/write-order.md), never the identity, command or service registers |

## Stranger uses

- **A note left in the inverter.** 🟡 If the dongle breaks during an off-grid test, the old HF1 is lost with it. A register that is saved but unused could hold it for a replacement dongle.
  - HR 225 on the XPs: ✅ any word, kept through a restart and a factory reset, nothing reads it. ⚠️ On the 18kPV it is the password of a screen page, so never there.
  - HR 185 on the 18kPV: ✅ any word, kept, rated unused. ⚠️ It is named as the Q(V) reference voltage and the XR 60 reports it to SunSpec, so check every App and DSP version first.
- **A mailbox between dongles.** ✅ On paralleled 18kPVs HR 64 (0-100) does nothing, but is copied to every unit while HR 226 b7 is on. 🟡 Two dongles could pass a small value without Wi-Fi.
  It is slow and saved on each unit, so it suits a rare message only.
- **The inverter as an alarm.** 🟡 On the XPs, put HR 164 above the present SOC with HR 606 b0 and the buzzer on: W026 comes and the unit beeps for up to 30 s. ⚠️ Discharge control has to go
  by SOC, W026 shows up everywhere else too, and each use is two saved writes.
- **Schedule rehearsal.** 🟡 Set the clock (HR 12-14) to just before a window and watch what the inverter does, then set it right. ⚠️ Disturbs the daily energy totals and the dates in the
  fault history, and lxp-esphome's own clock sync must be held off.
- **The built-in dead-man switch.** ✅ HR 226 b6 with HR 229 (0.1 h steps, default 36 h) puts the unit in standby when no Modbus request comes. ⚠️ A dead dongle would then
  black out the house. Better to warn when it is on than to offer it.

## Second round: let the inverter end it

The dongle can die in the middle of anything. So the best tricks are those where the inverter's own clock, timer or threshold ends the action.

### Staying off-grid after an outage: HR 24, not the connect window

For a grid that keeps coming and going, or a brownout: once the outage has started, don't go back yet. The first idea was to close the connect window by putting HR 28
under the grid's frequency, because that does nothing to a connected unit. **It doesn't work.** `tools/regrid18k.py` ran App 0x1B's settings frames through DSP 0x1C's grid task and
state machine, one pass at a time (HR 24 = 2 s, HR 45 = 0.13 s, 60.00 Hz grid):

| Setting | Connected, 150 passes | Grid lost | Grid back | After restoring |
|---|---|---|---|---|
| none (control) | stays on-grid | off-grid | leaves off-grid after about 120 passes | |
| HR 28 = 59.00, written before | stays on-grid | off-grid | **leaves off-grid just the same**, then waits in standby outside the window | inside the window after about 100 passes |
| HR 24 = 3600, written before | stays on-grid | off-grid | ✅ stays off-grid for all 1000 passes | leaves off-grid at once |
| HR 43 = 58.49, written in the outage | (not yet written) | off-grid | ✅ stays off-grid for all 1000 passes | leaves off-grid after about 120 passes |

- ✅ The off-grid state looks at the trips and the HR 24 wait. The window HR 25-28 is asked only later, in standby.
- **HR 24 is the better tool.** It takes 0-3600 s (3601 is refused), does nothing while connected, and could be written as soon as an outage starts. The wait runs in the DSP, so if the dongle
  dies the inverter goes back by itself **within an hour of a stable grid**. Lowering it releases the unit.
- HR 43 has no such end, and can leave the house dark at the battery's cut-off ([docs/80](80-simulating-a-grid-outage.md#when-the-battery-reaches-its-off-grid-cut-off)).
- ⚠️ At that cut-off a long HR 24 may do the same until it runs out, so lower it well before.
- ⚠️ Limits of the run: several permission flags and the sync flag were set by hand, and relay tests weren't simulated, so the way from standby back to on-grid was not reached, even in the control. What the output does
  in that standby isn't known. The code has another branch with a fixed wait of 6000 passes instead of HR 24, whose condition wasn't identified. Not run on DSP 0x2B or the XR 60. The 12000XP ignores HR 24.

### Commands that end by themselves

- **Off-grid test on the XPs with its own end.** 🟡 Before lowering HR 105, set an AC First window (HR 152-157) that starts when the test should end. In [docs/80](80-simulating-a-grid-outage.md)'s
  emulation AC First kept the unit on the grid even with HR 105 low, so the inverter's clock would end the test. ⚠️ The window repeats every day and has to be cleared.
- **Any window as a lease.** 🟡 Write "from now for 30 minutes" instead of a switch, and move the end while Home Assistant is alive. Same caution about repeating, and about saved writes.

### Tests with a known pulse

- **CT wiring check.** 🟡 Charge from the grid at a known 2 kW for a minute and compare the meter's change. The wrong sign suggests reversed CTs (HR 179 b0), a constant factor the wrong ratio
  (HR 110 b5-6), and one leg only a misplaced clamp. Report only; the user changes the setting. ⚠️ On ceaa-07xx any HR 179 write turns PV arc detection off ([Q20](31-factory-quirks.md)).
- **Monthly electrical check-up.** 🟡 With the same pulse: volts lost per amp on each leg are the service's resistance, and battery volts per amp the cables' and pack's. It gives the neutral and cable ideas above a clean,
  repeatable step.
- **I-V curve of a string for free.** 🟡 While PV is throttled, the load moves the operating point along the panel's curve, so logged voltage and power draw it. Compare with last season's for shading, dirt or a dead
  bypass diode. Sofar sells this as *IV curve scan*.

### Thresholds used sideways

- **Battery hold.** 🟡 HR 116 (18kPV, XR 60) is the grid import that starts discharge, and takes 1-65535 W. Very high, the battery should hold while PV still charges it; at 3000 W it should only shave peaks; at 300 W it should
  ignore small loads overnight. ✅ On the XR 60 discharge starts 50 W under it.
  ✅ On the 18kPV 3276 W holds a 2000 W house. ❌ **Never above 3276 there:** it wraps and the battery discharges ([Q154](31-factory-quirks.md)). ⚠️ The XR 60 wasn't run with high values, and off-grid it mustn't matter.
- **Frequency support.** 🟡 HR 115 and HR 134 near 60 Hz make the power follow the grid's frequency. ⚠️ Units differ from App 0x25, HR 21 b1 must be on, and it probably needs the utility's approval.
- **Battery sag catcher (XPs).** 🟡 HR 162 just under the present voltage raises W026 when a load pulls the battery down for a second, and the inverter's own history keeps the time. Only with control by voltage.

### Generators and long outages

- **Tune the generator.** 🟡 Raise HR 198 step by step, watch frequency and voltage, stop before it struggles, and keep that as its limit.
- **Is this really the utility?** 🟡 A generator's frequency wanders far more than a grid's. If a whole-house generator feeds the grid input, notice it and lower the AC charge.
- **Early top-up** when voltage falls, frequency is odd, or dips repeat.
- **Rationing.** ⚠️ Raise the off-grid cut-off (HR 125) above the SOC to switch the output off on purpose, for example two hours of three. A deliberate blackout, so only by explicit choice, and it isn't known
  whether the dongle keeps its power.

### Accidental sensors

- **Someone is at the 18kPV's screen:** the house load freezes while a settings page is open ([Q90](31-factory-quirks.md)).
- **Dust test (XPs):** after a hot run set HR 604 to 100 % and time the cooling, season against season.
- **Find my inverter (XPs):** a short fan pulse shows which unit an address is.

## Third round: what other products do

Read 2026-12 from the projects' source and docs, and for Tesla, Sol-Ark, Deye and Schneider from search excerpts of their pages, not the full manuals. "Ours" is a proposal.

| Theirs | Who | Ours, over Modbus |
|---|---|---|
| **Freeze charging / freeze exporting:** hold the SOC while PV still charges, or send PV out first | [Predbat](https://github.com/springfall2008/batpred). Its [Luxpower guide](https://github.com/springfall2008/batpred/blob/main/docs/inverter-luxpower.md) builds the first from many Home Assistant helpers polled every 20 s | 🟡 the battery hold above (HR 116), and *Charge last* (HR 110 b4), as two modes on the dongle with a lease |
| **Battery target:** "be at 80 % by 06:00", at the slowest rate that gets there | Predbat's low-power charging; [Victron Dynamic ESS](https://github.com/victronenergy/dynamic-ess) plans by target SOC | the dongle picks HR 168 (XPs) or HR 66 (18kPV) from SOC, capacity and time left. Cooler and kinder to the battery. Few writes: only when well off course |
| **BatteryLife:** the reserve rises a little each day the battery doesn't get full, and falls when it does | [Victron ESS](https://www.offgridtec.com/media/product_attachements/Victron_ESS_Installation-Manual.pdf) | HR 105, one write a day. Stops a winter battery from living at its lowest SOC |
| **Main breaker guard:** charging gives way when the worst phase nears its fuse | [SolaX integration](https://github.com/wills106/homeassistant-solax-modbus), which keeps it under 95 % | cap AC charge from the busier grid leg. ⚠️ Comfort, not protection: the breaker stays the safety device |
| **Remote control with a timeout and a chosen next step** | SolaX modes 1 and 8 | our lease, plus "and then?": back to normal, hold, or charge |
| **Don't displace the sun:** cap grid charging so PV isn't throttled, keeping a small margin | [FoxESS integration](https://github.com/nathanmarlor/foxess_modbus) | lower the AC charge whenever the PV-throttled sensor comes on |
| **Car and battery share:** which goes first below what SOC, and how far the battery may help the car | [evcc](https://github.com/evcc-io/docs) | hold the battery while the car charges. evcc has no EG4 or Luxpower template that we found, so writing one is a feature of its own |
| **Where the stored energy came from:** its average price and solar share | evcc | read only: count PV and grid energy into the battery, first in, first out |
| **Generator quiet hours** with their own thresholds | [Victron](https://www.victronenergy.com/media/pg/Generator_start_stop/en/gx---generator-auto-start-stop.html) | lower the start SOC at night. Two writes a day |
| **Generator only when PV is weak**, and peak shaving for a small generator | Deye, in [ha-solarman](https://github.com/davidrapan/ha-solarman) | the second is the generator tuning above, repeated as the load changes |
| **Storm Watch:** charge fully on a severe weather warning, tell the owner, allow a cancel | [Tesla](https://www.tesla.com/support/energy/powerwall/mobile-app/storm-watch) | the storm profile, started by a weather alert, with an end time |
| **Budget while off-grid:** hours left, and advice on what to switch off | Tesla; Franklin and [SPAN](https://span.io/franklinwh) shed circuits by priority | read only: hours left at the present, average and overnight load, and priorities for Home Assistant's switches |
| **Try again from solar** after the battery ran flat | Tesla; SolaX and SMA call it black start | ⚠️ find out first what the factory firmware does; keep a reserve so the dongle and router live |
| **Microinverters cut off by frequency** when the battery is full off-grid | Deye, Franklin | read only at first: warn when AC-coupled PV pushes a nearly full battery off-grid |
| **Battery heating windows, dry contact modes** | SolaX | the generator or smart-load contact as a relay for a battery heater. ⚠️ Smart load follows PV power and SOC, so not at night |

## Left out on purpose

- **HR 170, relay override:** on the XPs any value but 0 starts a test mode that only a restart ends.
- **HR 1100-1116, the DSP console:** changes control values of a running power stage ([docs/79](79-18kpv-numbered-parameter-channel.md)).
- **Regular writes to the grid protection.** The off-grid simulation is a rare test with a restore, not a pattern for automation.

## Suggested order

1. The 18kPV's hidden faults: small, read only, and a real gap.
2. The off-grid simulation's lease and restore logic as a shared helper.
3. The day-ahead planner on top of it, as the next `experimental_` option.
4. The CT wiring check: a common installation fault, run once, easy to verify.
5. Reconnect hold with HR 24, after a run on DSP 0x2B and the XR 60.
6. Battery hold with HR 116, after emulating a high value, then "be at this SOC by this time".
7. The other read-only ideas, as real units give data to set thresholds.

## To check first

| Question | How |
|---|---|
| Do HR 126-131, 234 and 604 on the XPs ever cause a save? | write them in emulation and watch for a page program |
| Do the 6000XP, 18kPV and XR 60 also rewrite internal flash at each save? | trace their config writers as in docs/23 |
| Does writing an unchanged value save? | the same run |
| What does the DSP do with HR 119, and with which sign? | trace it on DSP 0x1C and 0x09 |
| How do the half-hour marks combine with the windows? | the App's scheduler, both set at once |
| Does HR 116 hold the battery while PV still charges (18kPV: up to 3276 only, [Q154](31-factory-quirks.md)), does a high value work on the XR 60, and does it change anything off-grid? | `tools/behave18k.py` and `tools/xr60_behave.py` |
| What does the 18kPV's output do in the standby between off-grid and on-grid? | DSP 0x1C with the relay tests simulated, or a real unit |
| Is HR 185 unused on every 18kPV App and DSP? | search all archived images |
