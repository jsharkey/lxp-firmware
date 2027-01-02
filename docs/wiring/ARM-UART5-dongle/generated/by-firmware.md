# By firmware version

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py) from [`data/versions/`](../data/README.md). Do not edit by hand.

Which registers are different on other firmware of the same model. The other pages describe one version, the *reference*. How this was
checked is in [docs/69](../../../69-registers-by-firmware.md).

- **Which version a unit has:** HR 9's high byte is the App (ARM) version, HR 10's low byte the DSP version. On a GridBOSS only HR 9 counts.
- **From** is the first version with the new behavior. `(0x1B is still old)` means that the versions between them aren't in our archive, so it
  may have started a little earlier.
- **A register that isn't listed for a model** is the same on every version we have, unless it is under *Not proven*.

## 12000XP

Reference: `ceaa-07xx`. Checked: App 03, 04, 05, 06, 07; DSP 03, 04, 05, 06, 07, 08, 09.

### 12000XP: what a client must handle

| register | from | what changed | before | since | proof |
|---|---|---|---|---|---|
| IR 5 b8-15 | 0x07 | new | Always 0. | Battery SOH from the BMS. | emulated |
| IR 5 b0-7 | 0x07 | when it applies | Lead-acid: an empty battery under load falls below 0 and reads 100 %. | It stays at 0. | emulated |
| IR 10-11 | 0x07 | when it applies | In state 0x11 (bypass) the battery power shows as in other states. | In state 0x11, while the DSP's second status is below 4, IR 11 is always 0 and IR 10 is 0 up to 50 W. Charging above 50 W still shows. | emulated |
| IR 13 | 0x06 | what it does | Below 37.0 V without PV and grid the unit switches itself off, also while it runs on a generator. | Not while the generator input has 40 V or more. | emulated |
| IR 61 b0 | 0x07 | where it comes from | Fault 16 (relay fault) comes only from the DSP's fault word. | It is also set while IR 92 bit 6 or 7 is set. | emulated |
| IR 61 b9, 62 b13 | DSP 0x07 | when it applies | Sensor 1 (IR 65) warns above 87.0 C and stops above 95.0 C, both clear below 85.0 C. | With rating code 7 at 240 V both come above 75.0 C and clear below 70.0 C. | emulated |
| IR 61 b9, 62 b13 | DSP 0x08 | when it applies | Sensor 1 (IR 65) warns above 87.0 C and stops above 95.0 C, both clear below 85.0 C. | Every unit warns (W013) above 75.0 C and stops (E025) above 81.0 C; both clear below 70.0 C. IR 66 keeps 95.0 and 105.0 C. | emulated |
| IR 62 b13 | DSP 0x06 | when it applies | The second sensor (IR 66) warns above 90.0 C. | It warns above 95.0 C. | emulated |
| IR 63 b12 | DSP 0x08 | when it applies | W028 comes above 100.0 % load. | It comes above 105.0 %. | emulated |
| IR 535 b5, 63 b9-11 | DSP 0x08 | when it applies | The battery missing flag also stays with a full battery. | With a live BMS it clears once SOC is 99 %, charging is forbidden or the charge limit is 5 A or less. | static |
| IR 77 b3-5 | 0x07 | new | Always 0, also with Smart Load on. | Bit 3 Smart Load power flows, bit 4 Smart Load engaged, bit 5 always set after boot (so the idle word reads 0x20). | emulated |
| IR 90 b9 | DSP 0x09 | when it applies | Set once settings blocks 0-8 have arrived. | It needs block 9 too, which only App 0x07 sends. With App 0x03-0x06 the inverter stays in standby. | emulated |
| IR 94 b4, b6 | DSP 0x09 | what it does | Surplus PV power charges the battery in the AC First window. | Charging is held to about 50 W there unless bit 6 is set. | emulated |
| IR 170 | 0x05 | new | Reads 0. | Load power: off-grid IR 24, on-grid inverter plus grid power plus AC-couple inflow, never negative. | emulated |
| IR 211 | 0x07 | new | Reads 0. | EPS port power in every state. | emulated |
| IR 212 | 0x07 | new | Reads 0. | On-grid: inverter plus grid plus AC-couple power, never negative. 0 off-grid. | emulated |
| IR 232 | 0x07 | new | Reads 0. It isn't the old IR 202. | Smart Load power in W, smoothed. 0 unless Smart Load is engaged. | emulated |
| IR 233 | 0x06 | new | Reads 0. | AC-couple energy today, 0.1 kWh, reset with the other day counters. | emulated |
| IR 234-235 | 0x06 | new | Reads 0. | AC-couple energy total, 0.1 kWh, 32 bits. | emulated |
| IR 535 b9 | DSP 0x08 | when it applies | The battery converter is ready 2 s after power-on. | Without PV it waits 30 s; with PV it doesn't wait. | emulated |
| HR 0 | 0x05 | accepted values | Bits 0-4 (grid code) accept 0-3, bits 5-7 (power code) accept only 6. | Grid code 0-5, power code 4-7. Bits 8-9 (0-2) and 10-15 (any) as before. | emulated |
| HR 0 b10-14 | 0x05 | what it does | Battery brand 19 is stored, but none of its CAN frames is decoded: IR 5, 81-106, 563 and 5000 on stay 0 while the battery talks. | Brand 19 is handled like brands 0, 1, 6 and 10: SOC, limits, currents and pack data arrive. On RS485 the brand uses another protocol (69 registers from address 0x30 instead of 26 from 0), so a battery fits either 04 or 05, not both. | emulated |
| HR 0 b8-14 | 0x06 | side effect | A change leaves warning W004 (IR 62 b4) of the old battery on. Lithium counts as connected after 250 passes (5 s). | A change clears W004. Lithium counts as connected after 150 passes (3 s), and the limits for the DSP are held back for about 4 s after a start. | emulated |
| HR 0 | 0x07 | accepted values | Grid code 0-5, power code 4-7. | Grid code 0-16, power code 1-7. | emulated |
| HR 0 | 0x07 | default | Factory default 35520 (battery brand 2). | Factory default 39616 (battery brand 6). | emulated |
| HR 0 | 0x07 | side effect | A new grid or power code rewrites HR 21, 23-45, 59-66, 90 and 91. | It also rewrites HR 46-53. Codes 1 and 5 also clear HR 21 b15, HR 110 b10 and HR 103, code 5 also sets HR 226 b4; code 8 loads its own (Italian) set. A new power code also sets HR 101 and 102 (code 1: 180, 3: 230, 5: 270, others 250), HR 176 = 240 and HR 177 = 15000 (only when the power itself changes: codes 2 and 6 are both 12 kW). | emulated |
| HR 0 b0-4 | 0x07 | when it applies | Code 5 blocks nothing. | Code 5 also refuses HR 179 b0 and HR 226 b2, as code 1 does. | emulated |
| HR 0 b8-9 | DSP 0x07 | when it applies | The DSP takes the battery type from every App. | It takes the type only when the App's settings carry format number 0-2: App 0x03-0x06 (but it doesn't start with 0x03 and 0x04, see HR 19). With App 0x07 (number 3) it stays at the type it starts with, 1 (lead-acid), whatever HR 0 says. The cut-off and warning voltages then fall under load (1.2 V from 20 %, 3.6 V from 50 %). DSP 0x08 has the same rule. | emulated |
| HR 0 b5-7 | DSP 0x08 | what it does | Code 3 gives 12 kW. Every code has 250 A battery current and an export cap of 60 A. | Code 3 gives 10 kW, for charging and for the output, 230 A battery current and an export cap of 50 A. Code 5 has 270 A and 62 A, code 7 270 A and 63 A, the others 250 A and 60 A. The limits per PV string are 35 A and 13 kW (code 3: 26 A and 9 kW) instead of 38 A and 12 kW. | emulated |
| HR 0 b8-9 | DSP 0x09 | when it applies | The DSP takes the battery type with format number 0-2. | It takes the type only with format number 0, 1 or 3, in practice App 0x07. With App 0x05 or 0x06 it doesn't leave standby at all (see IR 90 b9). | emulated |
| HR 11 | 0x05 | what it does | A factory reset sets HR 229 to 360 and HR 226 bits 5-6 to 0. | A factory reset keeps HR 229, HR 226 bits 5-6, HR 19 and HR 225, except in the factory test mode. | emulated |
| HR 19 | 0x05 | another quantity | Always reads 54, but the DSP gets 0. A write is accepted and ignored. | A stored word that is also sent to the DSP. Writes are checked field by field (bits 0-4 one of 0, 4, 16, 20; bits 5-7 one of 0, 1, 4, 5) and land in other bit positions than written (4 reads back as 0x0836). Boot puts it back to 54. | emulated |
| HR 19 | DSP 0x07 | when it applies | Not looked at. | The DSP reports all settings received (IR 90 b9) and leaves standby only with 54 or 2102. App 0x03 and 0x04 send 0, so the inverter stays in standby with them. | emulated |
| HR 21 | 0x04 | when it applies | A write with bit 15 (feed-in) set is refused (exception 3) while the grid code in HR 0 bits 0-4 is 1. | Accepted. | emulated |
| HR 21 | 0x07 | side effect | Choosing grid code 1 or 5 leaves bit 15 as it is (04-06). | Choosing grid code 1 or 5 clears bit 15 once. It can be written again afterwards with every code. | emulated |
| HR 21 b13 | 0x07 | what it does | Stored, but not sent to the DSP. | Sent to the DSP (frame 0, offset 0x17, bit 0). | emulated |
| HR 46-53 | 0x07 | new | Reads 0, writes are refused. | Grid protection levels 2 and 3 for frequency: HR 46/50 accept 4501-5999, 47/51 5001-6499, 48/49/52/53 anything. | emulated |
| HR 75 | 0x07 | new | Reads 0, writes are refused. | 1-101, default 101; also sent to the DSP. | emulated |
| HR 99 | 0x07 | accepted values | Accepts 500 and up. | Accepts 480 and up. The maximum is unchanged. | emulated |
| HR 101, 102, 168, 198 | 0x07 | accepted values | 0-250 A at every rating. | Highest value follows the rating (HR 0 b5-7): 180 A at 7.5 kW, 230 A at 10 kW, 270 A at 14 kW, else 250 A. | emulated |
| HR 105 | 0x05 | accepted values | Accepts up to 90. A stored value outside 10-90 becomes 15 at boot. | Accepts up to 100, also at boot. | emulated |
| HR 110 | 0x07 | when it applies | Bit 10 is accepted with every grid code. | Bit 10 is refused while the grid code is 1 or 5. | emulated |
| HR 112 | 0x07 | side effect | A change to parallel only changes HR 110 b3 and HR 113. | It also sets HR 176 = 9990 and HR 177 = 65534; back to 0 sets 240 and 15000. | emulated |
| HR 112 | DSP 0x07 | when it applies | Settings of other units are taken with every format number. | They are shared only if the unit's own App sends number 2, and battery type and brand (HR 0 b8-14) only between units that both send 2. DSP 0x09 needs 3 in both places. Other settings still pass between units of different versions. | emulated |
| HR 120 | 0x05 | accepted values | One byte: a write to bits 8-15 is accepted, but they read back 0. | All 16 bits are stored. Bit 9 is cleared at every start. | emulated |
| HR 125 | 0x05 | accepted values | Accepts up to 90. | Accepts up to 100. | emulated |
| HR 144 | 0x07 | accepted values | Accepts 500 and up (lead-acid only). | Accepts 480 and up. | emulated |
| HR 149 | 0x07 | accepted values | Accepts 500 and up. | Accepts 480 and up. | emulated |
| HR 164 | 0x05 | accepted values | Accepts up to 90. | Accepts up to 100. | emulated |
| HR 176 | 0x07 | unit or scale | Watts, 0-24000, default 24000. Stored and range-checked only: nothing else in the App reads it and no DSP frame carries it, so it has no effect. | 0.1 kW, 0-240, default 240, and sent to the DSP (frame 9). A value set before the update becomes 240. | emulated |
| HR 176 | DSP 0x09 | what it does | Fixed limit: rated power plus 12 kW. | The DSP holds the AC charging power so that the AC input stays below HR 176, in 0.1 kW, up to 24 kW. In a parallel system it uses each unit's share. | emulated |
| HR 177 | 0x07 | accepted values | 0-18000, default 18000. | 0-15000, default 15000, for every power code. | emulated |
| HR 177 | DSP 0x08 | what it does | It also limits battery charging from the generator: charging plus load stays below 95 % of HR 177, and below 18 kW. | The ceiling is 15 kW instead of 18 kW. The 95 % of HR 177 stay. | emulated |
| HR 178, 246, 247 | 0x05 | what it does | Grid import above 12 kW runs fans 1 and 2 up to their limits. | It runs fans 4 and 5 at 100 %, whatever their limits. With rating codes 4, 5 and 7 a load above 12 kW runs all fans at 100 %. | emulated |
| HR 179 b11, b13 | 0x06 | what it does | Generator charging is asked for whatever these bits say. | No generator charging while either is on, unless a lithium battery asks for a charge. | emulated |
| HR 179 | 0x07 | when it applies | Bit 12 is stored. The only refusal is bits 11 and 13 set together. | Bit 12 is always cleared by a write, and bit 0 is refused while the grid code is 1 or 5. The rule for bits 11 and 13 stays. | emulated |
| HR 179 b11, b13 | 0x07 | what it does | No generator charging while either is on. | Generator charging is asked for in any case, as on 03-05. | emulated |
| HR 201 | 0x07 | new | Reads 0, writes are refused. | 400-595, default 595; also sent to the DSP. | emulated |
| HR 226 b2 | 0x07 | side effect | Changes nothing else. | Setting it zeroes HR 119, clearing it sets HR 119 to 20. Refused while the grid code is 1 or 5. | emulated |
| HR 227-228 | 0x07 | side effect | HR 227 keeps its value over a restart. | After an update or a factory reset both go back at every restart to the values from before, until any older setting (HR 105 for example) has been written once. | emulated |
| HR 228 | 0x07 | what it does | Faulty: an accepted write (400-595) stores only its low byte, so 595 reads back as 83. The battery is then above the limit, so lithium charging is blocked until the boot check puts 595 back. | The whole value is stored. A value written before the update becomes 595. | emulated |
| HR 234 | 0x07 | new | Reads 0, writes are refused. | Quick-charge minutes, any value: a write starts a quick charge. IR 210 has it in seconds. | emulated |
| HR 237 | 0x07 | new | Reads 0, writes are refused. | 0-255, sent to the DSP; generator cool-down time. | emulated |
| HR 237 | DSP 0x09 | what it does | The DSP loads the generator whatever the App asks. | It stays off the generator while the App says so: warm-up, cool-down and the cool time HR 237. | static |
| HR 253 | 0x07 | new | Reads 0, writes are refused. | 2-100, default 10, sent to the DSP. | emulated |
| HR 253 | DSP 0x09 | what it does | No effect. Discharging starts again at a fixed 10 % above the limit (HR 105, 125 and the warning at HR 164). | Sets that margin in %. The DSP starts with 10 %, so nothing changes until it is written. | emulated |
| HR 254 | 0x07 | new | Reads 0, writes are refused. | 10-250, default 30, sent to the DSP. | emulated |
| HR 254 | DSP 0x09 | what it does | No effect. The fixed margins are 3.0 V above HR 100, but never below 48.0 V, 3.0 V above HR 169, and 2.0 V above HR 162 (1.6 V or 0.8 V under a high load). | Sets one margin for HR 100, HR 162 and HR 169, in 0.1 V. The DSP starts with 3.0 V, and the 48.0 V floor is gone. So with an untouched HR 254 the HR 162 warning now clears 3.0 V above it instead of 2.0 V. | emulated |
| HR 256-259 | 0x07 | new | Reads 0, writes are refused. | Generator time windows, hour and minute checked. An emergency charge and HR 1 b15 ignore them. IR 125 b15 is set inside a window. HR 257 defaults to 15127 (23:59), and a stored 0 becomes that at boot. | emulated |

### 12000XP: other differences

| register | from | what changed | before | since | proof |
|---|---|---|---|---|---|
| IR 5 | 0x06 | when it applies | Lead-acid: the SOC is worked out from the start, with 0 V until the DSP sends the voltage. | It waits for the first battery block of the DSP. AC and generator charging by voltage wait too. | emulated |
| IR 14 b10 | 0x07 | where it comes from | The DSP's own bit 10. | A copy of IR 598 bit 3. The other 15 bits still come from the DSP. | emulated |
| IR 14 b13-14, 90 b8 | DSP 0x08 | what it does | A battery without BMS data is woken with 6.0 A. | It is woken with up to 10.0 A, and the limits for grid and generator charging are 0 unless that source is on. | emulated |
| IR 21 | DSP 0x08 | another quantity | The exit reasons 0x1C-0x21 and 0x23 stand for two different places each. | One of the two places has codes of its own, 0x44-0x4A. New codes 0x4D and 0xB1. | static |
| IR 22 | DSP 0x07 | another quantity | No code 0x6060. | New code 0x6060: off-grid ended because of the overload limit of the larger power classes. Code 0xB000 is unchanged. | emulated |
| IR 22 b0-7 | DSP 0x08 | another quantity | The raw reading of the board detection. | The board number. | static |
| IR 60-63 | DSP 0x09 | new | E016, W021, W022 and W024 have no code in the DSP. | The DSP copies four more internal flags to E016 (IR 61 bit 0), W021, W022 and W024 (IR 63 bits 5, 6 and 8). No code that we can read ever sets those flags, so the bits stay 0. | static |
| IR 61 b2 | DSP 0x09 | when it applies | E018 comes after about 0.5 s without the App. | About 25 s while the App restarts after its own update. | static |
| IR 63 b4 | DSP 0x08 | when it applies | The insulation test at PV start begins at once. | The test waits until the bus is no more than 30 V above the higher PV voltage, at most 250 passes (5 s). Same warning, same limits. | emulated |
| IR 63 b13 | DSP 0x08 | when it applies | W029 looks at the inverter voltage only. | It takes the higher of the inverter voltage and the voltage behind the output relay. | emulated |
| IR 65-66 | 0x07 | what it does | The fans go to 100 % from 73.0 C (IR 65) or 80.0 C (IR 66). | Only from 6 kW on; below that to 50 %. | emulated |
| IR 71 | 0x07 | new | Reads 0. | Auto-test start, status and step. | emulated |
| IR 72-75 | 0x07 | new | Reads 0. | Auto-test limit, default time, trip value and trip time. | emulated |
| IR 77 b2 | 0x06 | when it applies | With voltage control, AC couple can engage straight after boot, because the battery voltage still reads 0 and so is under HR 222. | It waits for the first battery frame from the DSP. Smart Load's voltage check waits too, but it doesn't show (IR 77 b4 is new in 07). | emulated |
| IR 83 | 0x06 | when it applies | Lead-acid: the charge stage (bulk, float, equalise) advances only in states where the DSP charges from PV or AC. | Lead-acid: off-grid (0x40) with AC couple engaged counts as well. | emulated |
| IR 83 | 0x07 | when it applies | Lead-acid: the charge counts as full from 0.2 V under HR 99 and only while charge power flows. | Lead-acid: from 1.0 V under it, and also without charge power, so the reference drops from HR 99 to the float voltage (HR 144) much earlier. The wait is 2.5 s instead of 5 s, and a short dip no longer restarts it. | emulated |
| IR 90 b2-3 | DSP 0x08 | what it does | Export and current limits assume both legs. | With one leg of the relay closed, the export cap is halved and the current caps are doubled. | static |
| IR 90 b13-14, 93 | DSP 0x08 | when it applies | On grid, the fast check for a lost supply runs only while discharge is allowed and no lockout is active. | It always runs on grid. | static |
| IR 94 b5, b6 | 0x07 | when it applies | Bit 5 is set only without a DSP fault, in certain states and with a ready signal. Bit 6 is never set for the AC First window. | Bit 5 is always set except during a firmware update. Bit 6 allows PV charging in the AC First window up to HR 75 or HR 201. | emulated |
| IR 94 b3, b13 | DSP 0x09 | what it does | All request bits are combined over the parallel units. | Only these two are. | static |
| IR 95 b6 | 0x06 | when it applies | Worked out from the pack's protection flags for every brand on this RS485 protocol. | Not for brand 19. | emulated |
| IR 125 b4 | 0x05 | another quantity | Set by a clock write (HR 14). | Set while the serial display is in use. | emulated |
| IR 125 b12, b15, 174 b8 | 0x07 | new | 0. | IR 125 bit 12: quick charge runs, bit 15: inside a generator window. IR 174 bit 8: input on pin PC13. | emulated |
| IR 154-169 | 0x07 | new | Reads 0. | Sixteen words of the settings block that is saved to flash. They look like room for auto-test results, but no code was found that fills them. | emulated |
| IR 210 | 0x07 | new | Reads 0. | Quick-charge time left: HR 234 x 60, in seconds. IR 125 b12 is set meanwhile. | emulated |
| IR 213 | 0x05 | new | Reads 0. | Firmware update state: bits 0-3 file number, 4-7 state, 8-14 percent, 15 busy. | emulated |
| IR 213 | 0x06 | what it does | A finished or failed update of any part ends in a restart of the App. | Only an App update does. After another part the word goes back to 0 after about 1000 passes. | emulated |
| IR 557 | 0x07 | new | Reads 0. | A byte next to the BMS fault word (IR 99), filled by the same CAN decoders. | emulated |
| IR 579 | 0x07 | new | Always 0: served, but nothing fills it. | The DSP's word at tag 1, offsets 0x29-0x2a: insulation resistance, sent by DSP 0x09. | emulated |
| IR 594, 596, 579 | DSP 0x09 | new | The DSP doesn't send these words (record 1, offsets 0x29-0x2c). | IR 579 is the insulation resistance from the test before the start. IR 594 gets bit 6 or 7 when the voltages on the two sides of the closed grid relay (6) or generator relay (7) differ, IR 596 stays 0. | emulated |
| IR 581 | DSP 0x08 | when it applies | Raw debug power. Values below 50 (raw) are shown as 0. | The dead band is 85 (raw). | emulated |
| IR 590-593 | 0x07 | new | Reads 0. | Fan duty in %: fans 1, 2, 4 and 5 in that order. | emulated |
| IR 594, 596 | 0x07 | new | Reads 0. | DSP bytes at tag 1, offsets 0x2b and 0x2c. | emulated |
| IR 595 | 0x07 | new | Reads 0. | DSP byte 0x13 of the frame header. | emulated |
| IR 597-598 | 0x07 | new | Reads 0. | App status words. IR 598 bit 3 is also IR 14 bit 10. | emulated |
| IR 604 | DSP 0x06 | new | Not counted. | Counts new faults since the start. | static |
| IR 628-636, 640-642, 645-670 | DSP 0x09 | new | Always 0: no DSP wrote these diagnosis words. | Inverter power, protection flags, PV setpoints and internal status words (docs/73). | static |
| IR 650-699 | DSP 0x04 | new | Not sent. | The second 50 of 100 diagnosis words are sent, all 0 before DSP 0x09. | static |
| HR 0 b15 | 0x05 | side effect | Only a Modbus write or a factory reset changes the bit. | The DSP's settings echo (tag 9, offset 0x28, bit 7) can change it too. The high byte of HR 0 is also sent to the DSP (frame 0, offset 0x03). | emulated |
| HR 0 b0-4 | 0x06 | what it does | Only code 1 hides the hybrid page of the screen. | Code 5 hides it too. | static |
| HR 0 b5-7 | DSP 0x07 | what it does | Largest export 12 kW, overload limits 110 % and 150 % of the output load, whatever the code. | The code sets the largest export: 4 = 12.6 kW, 5 = 14 kW, 7 = 15 kW, anything else 12 kW, and never more than 60 A. The rated power (100 % load) and the limit for charging stay 12 kW. Codes 4, 5 (at 230 V) and 7 (at 240 V) may give 115, 118 and 128 % off-grid. | emulated |
| HR 0 b0-4 | DSP 0x07 | what it does | IR 14 bit 10 follows one generator input bit with grid default 1 and another one with all other codes. | It follows the input that code 1 had, whatever the code. | emulated |
| HR 1 | 0x05 | default | Factory default 3. | Factory default 11 (bit 3 set as well). | emulated |
| HR 2-6, 11, 17-19, 225, 4172 | 0x05 | when it applies | One set of write rights. | Rights depend on the port. The serial display can't write HR 2-6, 17, 18, 19, 225 or bits 0-3 of HR 11, and only it can write HR 224, 255 and 4172. The dongle keeps its rights. | emulated |
| HR 14 | 0x05 | side effect | A clock write also changes bookkeeping bits in IR 125/126. | It doesn't. | emulated |
| HR 17 b0, 18 | 0x07 | when it applies | Only HR 18 = 1 stops the run request (IR 94 b0). | Any HR 18 other than 0 does, with HR 17 bit 0 on. | emulated |
| HR 19 | 0x07 | accepted values | Bits 0-4 accept 0, 4, 16, 20 and bits 5-7 accept 0, 1, 4, 5. | Bits 0-4 accept 0 and 4, bits 5-7 accept 0 and 4. | emulated |
| HR 20 | DSP 0x04 | what it does | With another source than 0 the PV voltage setpoint stays 5.0 V below the open-circuit voltage as soon as a tracker runs. | That ceiling only applies at almost no PV current; else it is 5.0 V above the open-circuit voltage. | emulated |
| HR 20 | DSP 0x07 | what it does | With a DC source, the PV regulator's lower voltage limit is 20 V below the highest input voltage. | It is 50 V below. The other two values work as before. | emulated |
| HR 21 b12 | DSP 0x08 | what it does | With the insulation check on, the test runs only on the way out of standby. | It also runs in bypass, and must pass before the unit goes on grid with PV or starts to charge. | static |
| HR 90 | DSP 0x09 | what it does | With one leg alone present, the voltage over both is taken as twice that leg. | With voltage codes 0 and 5 it is taken as 1.73 times the leg. | static |
| HR 98 | 0x07 | new | Reads 0. | Auto-test state (same byte as IR 71); a write gets exception 3. | emulated |
| HR 99 | DSP 0x08 | what it does | With a lithium battery at 100 %, or while the BMS forbids charging, the DSP lowers the charge voltage target to 0.5 V above the battery voltage (at least 48.0 V). | The DSP no longer does this and uses the voltage that the App sends. In exchange it blocks charging outright when the BMS forbids it, reports 100 % or sends a charge limit of 0. | emulated |
| HR 112 | DSP 0x05 | what it does | Off-grid the output is scaled with the measured bus voltage. | With several units off-grid it is scaled with the lower of the measured and the needed bus voltage. DSP 0x08 goes back to the measured one. | static |
| HR 176 | DSP 0x08 | what it does | The DSP doesn't get it. It holds the AC charging power so that charging plus load stays below the unit's rated power plus 12 kW. | The same. | emulated |
| HR 179 b8 | DSP 0x08 | when it applies | Boost runs whenever the bit is set and the unit runs on the generator. | It also needs three more flags: the working bit of the battery flag word, and two bits of the grid state word (one set, one clear). In a split-phase system where only one leg is wired, the limit is half. | emulated |
| HR 179 b11 | DSP 0x08 | what it does | With AC couple engaged, AC charging on grid keeps to the limit for grid charging. | It may use the full charge limit of the battery. | static |
| HR 179 b8 | DSP 0x09 | what it does | With Generator Boost on the generator the lower end of the export limit is -100 W. | It moves between -100 W and 0. | static |
| HR 224 | 0x05 | new | Reads 0. | Served, read-only (a write gets exception 3). | emulated |
| HR 225 | 0x05 | new | Reads 0. | Served, stores 0-65535. | emulated |
| HR 226 | 0x05 | default | Factory default 16384 (bit 14 set). | Factory default 0. | emulated |
| HR 226 b15 | 0x07 | where it comes from | A stored bit. | A command: 1 starts the generator for 20 minutes, then the bit clears itself. IR 597 b4 shows it. | emulated |
| HR 227-228 | 0x06 | when it applies | Reaching the limit stops lithium charging at once (IR 95 bit 0 clears). | The limit must hold for 100 passes (2 s) first, and it is only applied from the first battery block that the DSP sends after a start or a DSP update. | emulated |
| HR 255 | 0x05 | new | Reads 0. | Served, read-only (a write gets exception 3). | emulated |
| HR 255 | 0x07 | when it applies | The serial display can write it. | Nothing can: the serial port of that display is gone. | static |
| HR 606-610 | 0x07 | new | Reads 0, writes are refused. | 606 0-255 (not 0: the buzzer also sounds for warning 26), 607 0-1 (= HR 17 bit 2), 608 0-200 (default 50), 609 0-1, 610 0-1. 606-609 go to the DSP. | emulated |

### 12000XP: not proven

| register | what is missing |
|---|---|
| IR 123 | Uptime. The variable is the same; the counting wasn't run. |
| IR 589 | Status word of the App with changed writers on every step. Not compared bit by bit with HMI and network running. |
| IR 232 | Run alone on 0x07: the DSP's power word, smoothed. Whether that word is right with a real load isn't shown. |
| HR 225, 255 | No use found. |
| HR 0 b0-4 | DSP 0x09 treats all codes alike, except that 8 and 16 have a wait before going on grid (emulated, docs/73). What codes 6-16 set in the App isn't traced. |
| HR 23, 24 | DSP 0x09 has the new reconnect delay as on the 6000XP, for grid default 8 and 16 only. But no code was found that stores the two times in this image, and App 0x07 doesn't send them. No start value was found either, so the delay is 0 if the start-up clears RAM, which wasn't checked (docs/73). |
| IR 125-126, 174 | The bits are listed for App 0x07 (docs/71). IR 125 bit 15 is the generator charging window, whose settings HR 256-259 are new on 07, and IR 174 bit 8, new on 07, copies an input contact. The other bits agree in the runs but weren't compared one by one. |
| IR 14, 90-93, 532-535 | Flag words. The bits are listed for App 0x07 and DSP 0x09 (docs/71). Which of them older versions lack wasn't compared one by one. |
| HR 600 | Run on App 0x07 with DSP 0x09 only (docs/73). Other versions weren't checked. |

## 18kPV

Reference: `FAAB-1Bxx_20240528_App`. Checked: App 0A, 0D, 0E, 10, 11, 13, 16, 17, 18, 19, 1B, 1C, 1E, 1F, 20, 21, 23, 25, 26, 27, 2A; DSP 04, 09, 0E, 10, 12, 16, 17, 18, 19, 1B, 1C, 1E, 1F, 20, 21, 22, 23, 25, 26, 27, 28, 2B.

### 18kPV: what a client must handle

| register | from | what changed | before | since | proof |
|---|---|---|---|---|---|
| IR 5 | 0x27 | what it does | The first estimate from a very low battery voltage overflows and can give up to 100 %. A BMS level of 0 % counts as not known. | The estimate gives 1 %. The BMS level counts as known at 0 % when the BMS allows charge or discharge. | emulated |
| IR 6 b7, 62 b1 | 0x27 | when it applies | IR 6 b7 shows a lost arc board in normal use | neither bit comes in normal use: the arc board isn't polled unless a factory test bit is set | emulated |
| IR 6 b7, 62 b1 | 0x2A (0x27 is still old) | when it applies | neither bit comes in normal use | a lost arc board sets both IR 6 b7 and W001 | emulated |
| IR 12, 15, 140, 141 | 0x1E (0x1C is still old) | when it applies | grid voltage and frequency always as the DSP sends them | read 0 while the DSP sets bit 6 of record 5 byte 20 (IR 23 follows IR 15 in the states that copy it) | emulated |
| IR 13 | 0x17 | another quantity | high byte and low byte in the other order: the no-discharge/no-charge reason digits are in the high byte | bytes swapped: low byte = record 6 byte 15 (the reasons the LCD shows), high byte = record 6 byte 16 | emulated |
| IR 14 | DSP 0x0E (0x09 is still old) | when it applies | The whole word is the count. | On the Para375 chip the high byte carries a start state of the DSP in this version only. The count is in the low byte. | emulated |
| IR 19 | DSP 0x0E (0x09 is still old) | where it comes from | The power factor that the DSP commands from the reactive-power settings (HR 59 and the HR 53-62 curves): 1000 is unity, 0-1000 one sign, 1000-2000 the other. | The same word, but at most 2000. It is what the DSP commands, no measurement. | static |
| IR 24 | 0x1E (0x1C is still old) | another quantity | this unit's own EPS power | on the parallel master, or with a GridBOSS connected, in the states 0x80 and 0x88 (and 0x60 with 2 or more units): with 2 or more units word 1 + 8 + 9 - 7 of record 7 (x 10 W), divided by the number of units (IR 113 high byte); with one unit word 4 (bytes 7-8); otherwise as before | emulated |
| IR 25 | 0x10 (0x0E is still old) | when it applies | in state 0x60 (off-grid with AC-coupled charging) it keeps the value of the state before, 0 only after a start | the EPS power in state 0x60 too | emulated |
| IR 25 | 0x1E (0x1C is still old) | another quantity | this unit's own EPS power in state 0x60 | in state 0x60, with 2 or more units or a GridBOSS, the group's load divided by the number of units, as IR 24 | emulated |
| IR 25 | 0x23 (0x21 is still old) | another quantity | with parallel units or a GridBOSS not written in the states 0x80 and 0x88: the last value stays | on the parallel master, or with a GridBOSS, the group's load divided by the number of units, as IR 24 since 0x1E | emulated |
| IR 26, 27 | 0x26 | another quantity | the latest export and import power | while HR 1 bit 0 = 1 and bit 3 = 0: the mean of the last 100 samples of the net power, 0 until 100 samples exist after start; else the latest value | emulated |
| IR 27 | 0x26 | when it applies | Shows the measured import. | 0 while a generator is the AC input and micro-grid (HR 110 b2) is on. | emulated |
| IR 56-59 | 0x1E (0x1C is still old) | where it comes from | own counters of exported and imported energy | with a WattNode meter (HR 1 bits 1-2 = 1) the meter's own totals | emulated |
| IR 56-59 | 0x26 | when it applies | WattNode totals whenever HR 1 bits 1-2 = 1 | WattNode totals only if HR 1 bit 0 = 0 as well | emulated |
| IR 60-61 b26 | DSP 0x10 (0x0E is still old) | when it applies | Set after 99 passes when the highest PV voltage, or the second bus voltage (IR 39), is more than 50.0 V above the bus voltage (IR 38). The code has no statement that clears the bit. | The PV voltage must also be at least HR 22 less 25.0 V, or IR 39 at least 100.0 V. The DSP clears the bit again when the condition has gone and two config bytes are 0. | emulated |
| IR 60-61 b9 | DSP 0x10 (0x0E is still old) | when it applies | No master for some time, also on a single unit. | Only with the parallel setting (HR 112) on. | emulated |
| IR 60-61 b29 | DSP 0x10 (0x0E is still old) | when it applies | No parallel sync signal for some time, also on a single unit. | Only with the parallel setting (HR 112) on. | emulated |
| IR 60-61 b27 | DSP 0x10 (0x0E is still old) | when it applies | Checked all the time. | Not checked while the unit is not synchronised or waits as a parallel slave. | emulated |
| IR 60-61 b16 | DSP 0x10 (0x0E is still old) | when it applies | Not cleared by this part of the program. | Clears after 10 minutes. | static |
| IR 60-61 b24 | DSP 0x10 (0x0E is still old) | when it applies | The condition must last for 5 passes. | For 100 passes, about 2 s. | static |
| IR 60-61 b22 | DSP 0x16 (0x12 is still old) | when it applies | Clears after 60 s. | Clears after 120 s. For the count see IR 67. | static |
| IR 60-61 b23, 62-63 b21 | DSP 0x18 | when it applies | Judged with every source. | Not judged with a generator as the AC source or with HR 110 b2 on. | emulated |
| IR 60-61 b23 | DSP 0x1B (0x19 is still old) | when it applies | Set above a fixed 30.0 V, cleared below 20.1 V. | Set above HR 242 for 100 mains cycles (2 s at 50 Hz), cleared 3.0 V below it after as many. With the default of HR 242 that is 30.0 and 27.0 V. The DSP alone starts at 5.0 V, until the App sends its value. | emulated |
| IR 60-61 b30 | DSP 0x1E (0x1C is still old) | new | Never set. | GridBOSS: its input has voltage, the unit sees more than 100.0 V less at its own grid input, and nothing explains it. Set after 30 calls of the routine (the test runs on every fifth), cleared below 25.0 V after 625. An open breaker or wire between the two. | emulated |
| IR 60-61 b21 | DSP 0x1E (0x1C is still old) | when it applies | Set at 600.0 V on every unit. | At 550.0 V on 11.4, 12 and 16 kW units with the newer power board (IR 78 b6-8). | static |
| IR 60-61 b19 | DSP 0x20 | when it applies | Set above a fixed 595 V. | Set above HR 260. | emulated |
| IR 60-61 b28 | DSP 0x26 | gone | Fault: the units of a parallel system disagree about a generator setting for more than 50 passes. The unit stops. | Never set. | static |
| IR 60-61 b21 | DSP 0x2B (0x28 is still old) | when it applies | Also needs a PV voltage of at least HR 22 less 25.0 V. | The condition is a memory for each input: it counts from HR 22 up and drops out 25.0 V below. No difference with a usual HR 22, far below the 550 V limit. | emulated |
| IR 62 b1-2 | 0x0D (0x0A is still old) | gone | the ARM itself sets W001 (AFCI communication) and W002 (AFCI arc) | the ARM has no code that sets either bit | emulated |
| IR 62 b10 | 0x18 | new | Never set. | Warning W010: the generator gives more than HR 177 plus 500 W for 60 s. | emulated |
| IR 62 b3 | 0x1C | when it applies | The meter is lost after 3 missed answers. | After 5 with grid codes 5-7 outside the US. | emulated |
| IR 62 b9 | 0x1E (0x1C is still old) | what it does | A stuck fan is reported after 250 bad checks. | Never in normal use: 3000 checks are wanted from an 8-bit counter. Right again at 0x1F. | emulated |
| IR 62 b9, 105, 185 | 0x1F | when it applies | A stuck fan was found only in the factory test: the counter could not reach its limit. | Set after about 180 s in normal use. | emulated |
| IR 62 b4 | 0x25 (0x23 is still old) | when it applies | W004 can stay after the battery setting is changed. | Cleared when the battery isn't lithium or has brand code 30 or 31. | static |
| IR 62 b6 | 0x25 (0x23 is still old) | when it applies | W006 follows the rapid-shutdown input. | Kept off while the DSP reports a rapid shutdown and for about 54 s after it. | emulated |
| IR 62 b7 | 0x25 (0x23 is still old) | when it applies | W007 comes when the screen port is silent, also in its second mode as a Modbus server. | Not raised in that mode. | static |
| IR 62 b3 | 0x27 | when it applies | Once set, W003 stays after a change from a meter to CT. | Cleared when the unit is set to CT. | emulated |
| IR 62 b2 | 0x2A (0x27 is still old) | when it applies | W002 isn't set by an arc. | Still not set. An arc event is counted in IR 152 and sets an internal flag; IR 60-63 and IR 6 don't change. | emulated |
| IR 62-63 b23 | DSP 0x10 (0x0E is still old) | when it applies | The condition must last for 5 passes. | For 100 passes, about 2 s. | static |
| IR 62-63 b28 | DSP 0x12 (0x10 is still old) | when it applies | Load above 125 % for 3000 passes or 110 % for 15000, by the battery discharge power. Voltage of the lower leg below 80 % for 25, 87.5 % for 15000 or 95 % for 30000. | Load above 125 % for 18000 or 110 % for 36000, by the AC output, in total or of one leg. Voltage below 75 % for 18000, 80 % for 36000, 87.5 % for 50000 or 95 % for 60000. The levels 200 and 150 % stay at 25 and 50 passes. | emulated |
| IR 62-63 b6 | DSP 0x12 (0x10 is still old) | what it does | Each unit of a parallel system stops only by its own bit. | On a unit that is not a slave (HR 112) it stops the whole group. | emulated |
| IR 62-63 b12 | DSP 0x16 (0x12 is still old) | when it applies | Set when the parallel system misses a phase. | Also set when another parallel unit on a 120/208 V service has its two legs in the other order on the phases, for 100 rounds. From the second xx22 build (2025-04-28) it needs more than 2 passes. | emulated |
| IR 62-63 b28 | DSP 0x16 (0x12 is still old) | when it applies | Load by the active power. The lowest voltage level is 75 %. | Load by the active power or 0.9 times the apparent power, if that is larger. A voltage below 70 % sets it after 50 passes. | emulated |
| IR 62-63 b26 | DSP 0x18 | when it applies | Set after 100 mains cycles of low battery voltage. | Set after 6000 cycles (100 s at 60 Hz), and cleared as slowly. | emulated |
| IR 62-63 b28 | DSP 0x18 | when it applies | A load of 135 to 150 % of the rated power sets it after 18000 mains cycles. | After 3000 cycles. The other levels are the same. | emulated |
| IR 62-63 b30 | DSP 0x1E (0x1C is still old) | new | Never set (0x09-0x1C). | GridBOSS: the unit was ready to connect for 1250 calls and the GridBOSS didn't take it, or for 50 calls while a state bit is set. In the xx04 line, probably another product, the bit is a guard against too much export. | emulated |
| IR 62 b6 | DSP 0x1F | side effect | After a rapid shutdown only the unit itself drains its bus. | The other units of a parallel group do too. | static |
| IR 62-63 b28 | DSP 0x23 | when it applies | The same load levels and times, without the counter for the battery current. | New: a battery current above a raw 4167 (about 250 A) for 9000 mains cycles also sets it, on power boards of revision 0 and 1. As before, by load in % of the rated power: over 110 % for 36000 passes, 125 % for 18000, 135 % for 3000, 150 % for 50, 200 % for 25. Five more counters (50 to 60000) also look at the output voltage. The passes look like the 30 ms task's: 18 min, 9 min, 90 s, 1.5 s, 0.75 s. | emulated |
| IR 62-63 b21 | DSP 0x25 (0x23 is still old) | when it applies | W021 stays when the ground fault check (HR 21 bit 13) is turned off. | Turning the check off clears W021. Units of some serial number ranges skip the check above 10.0 kW of output. | emulated |
| IR 62-63 b15 | DSP 0x26 | new | Never set by the DSP (0x09-0x25). | Warning for the same disagreement that was E028 before. It is not a reversed battery. | static |
| IR 63 b9-11 | DSP 0x23 | when it applies | W025-W027 can stay on after the battery type is set to none. | Cleared while no battery type is set. | emulated |
| IR 67 | 0x26 | moved | OCP trip count (record 5 bytes 5-6) | battery temperature from the BMS or the lead-acid sensor; the count is at IR 151 | emulated |
| IR 67, 151 | DSP 0x12 (0x10 is still old) | another quantity | Counts one-shot trips of the PWM. E022 after more than 100, or at once on the hardware input. | Counts PWM periods with cycle-by-cycle limiting. E022 after more than 60,000. | static |
| IR 67, 151 | DSP 0x16 (0x12 is still old) | accepted values | E022 after more than 60,000. | E022 after more than 10,000. | static |
| IR 77 b1, 114, 153, 170 | 0x0D (0x0A is still old) | new | on hardware with strap bit 1 set (IR 78 b1), with AC coupling on (HR 179 b11), IR 114 is the GEN-port power alone and IR 153 stays 0; with the bit clear 0x0A already works like 0x0D | AC-coupled power is counted: IR 153 shows it, IR 77 b1 is set, and IR 114 and 170 add it to the house load | emulated |
| IR 77 b3-7 | 0x20 | new | always 0 | b3 = smart-load power above 135 W, b4 = smart load enabled (HR 179 bit 13), b5-7 set by defaults | emulated |
| IR 77 b0 | 0x21 | where it comes from | set when the generator is this unit's AC input (record 4 byte 9 bit 6) | also set when the DSP reports the generator behind a GridBOSS (record 5 byte 20 bit 2) | emulated |
| IR 78 | 0x17 | another quantity | one byte, 0-255 | a 16-bit word from record 5 bytes 1-2 with bits 12-14 worked out by the ARM; falls back to the old byte while bits 3-5 are 0. Needs a DSP that reports 24 or later | emulated |
| IR 79 | 0x0E | another quantity | two DSP bytes (record 6 bytes 5 and 6) | low byte = number of battery pack groups, high byte = bit 7 of a flag byte | emulated |
| IR 79 b0-7 | 0x17 | unit or scale | Highest pack number divided by 4. | Divided by 3, rounded up. | emulated |
| IR 83 | 0x26 | where it comes from | the BMS charge voltage with any battery | with lead-acid (HR 0 bits 8-9 = 1, or = 2 with battery brand 0x1E and up) the charge voltage in use: the setting, or a temperature-compensated value if HR 226 bit 13 is set | emulated |
| IR 96 | 0x10 (0x0E is still old) | what it does | 0 with lithium type 1. | Filled for type 1 too. | emulated |
| IR 97 | 0x25 (0x23 is still old) | unit or scale | Lithium brand code 22: capacity = byte 6 of CAN message 0x35E x 100. | Worked out wrongly from bytes 6 and 7; 0 when byte 7 is 0. | emulated |
| IR 97 | 0x26 | unit or scale | Wrong capacity with lithium brand code 22. | Decoded correctly. | emulated |
| IR 105, 106 | 0x13 (0x11 is still old) | another quantity | IR 105 = one update-state byte, IR 106 = packed status bits | IR 105 = the packed status bits, IR 106 = BMS cycle count | emulated |
| IR 114 | 0x0E | when it applies | any house load power | 0 at 100 W or less | emulated |
| IR 114 | 0x18 | another quantity | while the generator is the AC input, generator power less rectifier power only | the inverter's output is added | emulated |
| IR 114, 170 | 0x1F | when it applies | power that leaves by the GEN port is taken off the house load | it isn't taken off any more (IR 123 is 0 then) | emulated |
| IR 114 | 0x21 | another quantity | this unit's house load | with two or more units in parallel the group's load (build 20250429 and later, not 20250409): in the EPS states (0x40, 0x80) word 1 + 8 + 9 - 7 of record 7 (x 10 W), divided by the number of units (IR 113 high byte); in the others words 1 - 2 + 3 + 5 - 6, 0 if that is negative | emulated |
| IR 121, 122, 123, 125, 126 | 0x21 | when it applies | generator voltage, frequency, power and energy | while the generator is the AC input (IR 77 bit 0) and HR 110 bit 2 (MicroGridEn) is set: grid voltage and frequency, IR 27 above 100 W, and the import energy | emulated |
| IR 123 | 0x1F | when it applies | power of the GEN port in either direction | only inbound power; with outbound power IR 123 reads 0, whatever the DSP version. IR 232 shows the outbound power if the DSP reports 0x1F or later | emulated |
| IR 123, 153 | DSP 0x0E (0x09 is still old) | where it comes from | Measured power plus AC charging. | The measured power itself on most models; 0 with neither a generator nor AC couple. | static |
| IR 124, 125 | 0x10 (0x0E is still old) | when it applies | counted while a generator is the AC input | also counted off-grid with AC coupling engaged | emulated |
| IR 124, 125 | 0x1E (0x1C is still old) | when it applies | as above | also counted when a GridBOSS reports the generator (HR 226 bit 10 and record 5 byte 20 bit 2) | emulated |
| IR 124 | 0x21 | when it applies | generator energy today | in the same case, the import energy today | emulated |
| IR 125, 126 | 0x26 | when it applies | The totals of a WattNode meter show whenever that brand is set. | Only when the unit is set to a meter (HR 1 b0 = 0). | static |
| IR 129, 130 | DSP 0x1F | when it applies | 0 while the unit is on the grid. | The last off-grid values stay. | emulated |
| IR 129, 130 | DSP 0x20 | when it applies | On 0x1F the last off-grid values stay while the unit is on the grid. | 0 again while the unit is on the grid, except on power boards of revision 3. 0x25 adds a condition, 0x27 drops some. | static |
| IR 139 | 0x18 | another quantity | a word of internal save flags, not a measurement | reactive power, from apparent and active power (root of S squared minus P squared, divided by 10); too low above about 6.5 kvar | emulated |
| IR 140-152 | 0x0D (0x0A is still old) | gone | AFCI arc data: 140-143 and 149-152 (maxima) byte-swapped, 144 alarm bits, 145-148 plain | 0 | emulated |
| IR 140-146 | 0x17 | another quantity | 0 | IR 140/141 grid L1-N/L2-N voltage, 142/143 current limits, 144 limit reason, 145 two DSP state bytes, 146 record 5 bytes 18-19 (not AFCI data) | emulated |
| IR 147 | 0x17 | another quantity | 0 | low byte = record 7 byte 25, high byte = a constant that differs per build (17: 8, 18: 0x0B, 1C: 2, 1E V3/V4/V6: 3/4/6, 1F: 7, 20 V0B/V0C: 0x0B/0x0C, 21: 0x0B then 0x11; 0 on 19, 1B and 23-2A) | emulated |
| IR 147 b0-7 | DSP 0x17 | new | The DSP doesn't send the byte. | The DSP's build number. xx17 and xx18: 11, xx19: 2, xx1B, xx1C and xx1E: 0, xx1F: 4, xx20: 5, xx21: 0, xx22: 5 (2025-04-09) or 10 (2025-04-28), from xx23: 0. With HR 10 it tells the two xx22 builds apart. | static |
| IR 149 | 0x2A (0x27 is still old) | moved | Failed b5-9, busy b13. | No answer b5, failed b6-10, stage b11-13, busy b14. | static |
| IR 151 | 0x25 (0x23 is still old) | new | 0 | AFCI maximum arc value of channel 3, with its two bytes swapped | emulated |
| IR 151 | 0x26 | moved | AFCI maximum arc value of channel 3 | OCP trip count (was IR 67) | emulated |
| IR 152 | 0x25 (0x23 is still old) | new | 0 | AFCI maximum arc value of channel 4, with its two bytes swapped | emulated |
| IR 152 | 0x2A (0x27 is still old) | another quantity | AFCI maximum arc value of channel 4 on 0x25 and 0x26; 0 on 0x27 in normal use | number of arc-fault events | emulated |
| IR 153 | 0x1E (0x1C is still old) | when it applies | GEN-port power while the AC-couple setting is on, 0 below 135 W | also while the DSP reports AC coupling behind a GridBOSS (record 5 byte 20 bit 3) | emulated |
| IR 153 | 0x1F | when it applies | as above | also while the generator is the AC input with HR 179 bit 11 off | emulated |
| IR 170 | 0x0E | unit or scale | 0.1 W, low 16 bits only, no threshold | 1 W, 0 up to 100 W; worked out in 16 bits, so it wraps above 6553 W | emulated |
| IR 170 | 0x13 (0x11 is still old) | accepted values | wraps above 6553 W | full 32-bit value | emulated |
| IR 170 | 0x1E (0x1C is still old) | another quantity | generator case = EPS + generator - rectifier power | generator case adds the inverter output; the AC-couple flag of a GridBOSS also selects the CT-based case | emulated |
| IR 170 | 0x21 | another quantity | this unit's load | with two or more units, the group's load divided by the number of units; 0 off-grid | emulated |
| IR 170 | 0x23 (0x21 is still old) | when it applies | 0 off-grid with two or more units | keeps the value off-grid | emulated |
| IR 170, 174-185 | DSP 0x1E (0x1C is still old) | another quantity | Record 7 holds the results of the last relay self-test: measured voltage pairs and the step reached, per stage. Apps up to 0x1C serve them raw as IR 174-185. | Bytes 1-0x14 are power sums over all parallel units (PV, battery, inverter, grid, split by sign). Apps from 0x1E work out IR 170 and the group values from them and serve other things in IR 174-183. Bytes 0x15-0x18 (IR 184, 185) stay the self-test's last voltage and step. | static |
| IR 175 | 0x18 | new | normal view: 0 | normal view: seconds to the next EPS retry (record 0 bytes 24-25) | emulated |
| IR 175 | 0x2A (0x27 is still old) | when it applies | The battery permissions of the BMS as they come. | A permission that toggles is held off for up to 600 rounds, for the control and the DSP. | emulated |
| IR 175 | DSP 0x18 | new | The DSP doesn't send it. | Seconds until the next EPS retry. Same scale in all later images. | static |
| IR 176, 184 | 0x2A (0x27 is still old) | new | - | IR 176: state of forced discharge (1 outside a window, 2 inside, 3-7 blocked). IR 184: on-grid discharge floor reached (1, 5) or released (2, 6). In the debug view they show other values. | static |
| IR 186-210 | 0x1E (0x1C is still old) | new | whatever holding registers were read last (HR 186-210), or 0 after a restart | 0 | emulated |
| IR 210 | 0x26 | new | 0 | seconds left of a quick charge | emulated |
| IR 211-232 | 0x1F | new | HR 211-232 as last read | 0, except IR 232 = smart-load power, W | emulated |
| IR 231 | 0x2A (0x27 is still old) | new | 0 | low byte = why the generator was last started: 1 by hand (HR 110 b7), 2 quick charge, 3 charge mode without grid charge, 4 the App's own battery limits forbid discharge, 5 an input flag, 6 low battery, 7 and 8 not named; high byte = why it was stopped: 2 not allowed, 3 the request ended, 4 stopped by hand, 5-7 not named | emulated |
| IR 233-239 | 0x27 | new | HR 233-239 as last read | 0 (IR 239 is a settings byte that stays 0) | emulated |
| IR 240-255 | 0x2A (0x27 is still old) | new | HR 240-255 as last read | IR 240 = arc-fault record flags, IR 252-255 = energy totals of a production meter (0 with the CT chosen, HR 1 b0 = 1, unless HR 335 b0-3 is 3), the rest 0 | emulated |
| IR 500-1599 | 0x0E | gone | 0A and 0D accept any start 0-1599 and more than 127 registers a read (129 tried); words the serializer doesn't write are old buffer content | only reads that end at 499 or below, at most 127 registers (plus 5000-5126) | emulated |
| IR 1000-1049 | 0x2A (0x27 is still old) | new | exception 3 | self-test report: IR 1000 = HR 263 low byte, 1001 = running step, 1002-1026 = page words; at most 50 registers a read | emulated |
| IR 5000-5126 | 0x0E | new | no per-pack bank (IR 5000 is refused) | per-pack bank, four packs a page | emulated |
| IR 5000-5126 | 0x17 | when it applies | a pack that is no longer present keeps its old values | its slot reads 0 | emulated |
| IR 5027 | 0x23 (0x21 is still old) | another quantity | Always 0 (register 28 of the 30 of each module). | The low byte is a new byte from the battery module. IR 5026 is as before: its low byte is the last of 15 characters of the name, its high byte the pack number. | emulated |
| HR 0 b0-4 | 0x0E | accepted values | With HR 1 b3 set, codes 0-3. | With HR 1 b3 set, codes 0-4. With it clear 0-20 on every version. | emulated |
| HR 0 b10-14 | 0x0E | another quantity | RS485 battery types 24 and 25. | They are 25 and 26. New CAN type 20. | emulated |
| HR 0 b10-14, 19 | 0x0E | what it does | Type 18 is blocked when the BMS is lost. | With HR 19 = 1 it is run by voltage, like lead-acid. | emulated |
| HR 0 b10-14 | 0x10 (0x0E is still old) | gone | Types 3, 4, 7, 9, 10, 12, 17 on CAN and 9, 13, 15, 26 on RS485 have a protocol. | No data from these batteries (17 again from 0x11). New CAN type 21. | emulated |
| HR 0 b10-14 | 0x18 | another quantity | Types 30 and 31 wait for a BMS. | Batteries of 15 and 16 cells without communication: run by the settings, with an SOC estimate from the voltage. The screen can't change 30 or 31 to another lithium type until 0x1E. | emulated |
| HR 0 b5-7 | 0x1E (0x1C is still old) | when it applies | Writable (rating code). | The write is acknowledged but these bits keep their old value without the service code. The other bits of the same write are stored. | emulated |
| HR 0 b0-4 | 0x1F | accepted values | With HR 1 b3 set, codes 0-4. | Codes 0-5. | emulated |
| HR 0 b5-7, 1 b8, 7 | 0x20 | when it applies | Rating 9 reads EAAB in HR 7. | Rating 9 reads FAAB, and one variant of HR 19 changes from rating 2 to 9 at the start. | static |
| HR 0-1 | 0x21 | side effect | Every block write (0x10) of both stops and restarts the inverter. | Only for a new grid code, power rating or HR 0 b15, from the build of 2025-04-29 on. A single write of HR 0 still does it every time. | emulated |
| HR 0 | 0x23 (0x21 is still old) | side effect | Every single write stops and restarts the inverter. | Only for a new grid code, power rating or b15. | emulated |
| HR 0 b10-14 | 0x23 (0x21 is still old) | new | Brand 22 has no protocol. | Brand 22 has its own CAN protocol and fills IR 5, 81-84, 95 and 97-104. | emulated |
| HR 0 b0-4 | 0x27 | accepted values | With HR 1 b3 set, codes 0-5. | Codes 0-6. | emulated |
| HR 0 b8-9 | 0x2A (0x27 is still old) | when it applies | The battery type blocks nothing. | With a battery type chosen, HR 110 b0 (no battery) can't be set. | emulated |
| HR 0 b5-7 | DSP 0x0E (0x09 is still old) | new | Code 7 works as 5 kW. | Code 7 is a 7 kW rating. | emulated |
| HR 0 b5-7 | DSP 0x10 (0x0E is still old) | what it does | Code 3 is a 9 kW class. The AC input takes up to 200 A in the 12 kW class and 90 A in the smaller ones. | Code 3 is 11 kW with 11.4 kW battery power. The AC input takes up to 100 A in the classes 11 and 12 kW and 60 A in the smaller ones. | emulated |
| HR 0 b5-7 | DSP 0x12 (0x10 is still old) | what it does | Code 5 is 11 kW. | Code 5 is 9.6 kW. | emulated |
| HR 0 b8-14 | DSP 0x17 | when it applies | A parallel slave always takes the battery type and number of the master. | Only with a shared battery (HR 110 b3). | emulated |
| HR 0 b0-4 | DSP 0x1F | accepted values | US rules 0-3; with 4 or 5 the start limits are meaningless. | US rules 0-5. | emulated |
| HR 0 b5-7, 1 b8 | DSP 0x1F | new | Rating 9 acts as 5 kW. | Rating 9 is a 13 kW model with 25 A per PV input, 26 A from xx20. | emulated |
| HR 1 b9 | 0x1C | what it does | No effect. | The meter is asked every 2 s instead of 0.3 s and counts as lost after about 20 s. | emulated |
| HR 1 b3, b8, b14, b15 | 0x1E (0x1C is still old) | when it applies | Writable. b8 has no effect. | Acknowledged but unchanged without the service code; the other bits are stored. HR 19 therefore no longer follows such a write. | emulated |
| HR 1 b8 | 0x1E (0x1C is still old) | another quantity | Not used. | Fourth bit of the rating code (code 8 and up). On another rating a write that sets it is refused once the DSP has answered; before that it is acknowledged and not stored. | emulated |
| HR 1 b5-7 | DSP 0x1F | another quantity | Type 5 is treated mostly as 240 V split phase. | Type 5 is a three-phase service of 220 V, 127 V per leg. Types 1 and 5 use phase angles of 30 degrees. | static |
| HR 1 b0 | DSP 0x22 | what it does | With a meter (b0 = 0) the grid power is corrected every 201 mains cycles, from averages. | Every 91 mains cycles, from momentary powers. | emulated |
| HR 2-6 | 0x1E (0x1C is still old) | when it applies | A single write is stored (the serial number changes). | Acknowledged and not stored with 0x06. Func 0x10 with 5 registers from HR 2 is still answered as accepted. | emulated |
| HR 11 b0, b2-3 | 0x1E (0x1C is still old) | when it applies | The record-clear commands act on any write. | Without the service code the write is acknowledged and nothing is cleared. The other command bits act as before (factory reset b1, reboot b7). | emulated |
| HR 17 | 0x16 (0x13 is still old) | what it does | No effect on lead-acid current limits. | On: HR 101 and 102 don't count for lead-acid, 250 A goes to the DSP from the next start. A write of 0 switches it on too. | emulated |
| HR 17-19, 170 | 0x1E (0x1C is still old) | when it applies | A plain write is accepted (HR 17 0-1, HR 18 0-10, HR 19 0-15, HR 170 any word). | A plain write is refused. It is accepted only in the serial-number frame when the first two bytes of the serial number field hold a service code made from the unit serial number and the register number. | emulated |
| HR 19 | 0x18 | what it does | A write is lost at the next start unless another setting is saved. | A write is saved. | emulated |
| HR 19 | 0x1E (0x1C is still old) | accepted values | 0-15, with the service code. | 0-127 with the service code, from the build of 2024-12-17 on: bits 4-5 choose a hardware variant that reads back in bits 13-14. | emulated |
| HR 19 | 0x23 (0x21 is still old) | side effect | Presets of a device type come only with a reset to defaults. | A change to type 1 (service code) loads about twenty presets at once: HR 66, 74, 99, 100, 105, 118, 125, 159, 169, 177, 179, 194, 195, 201, 202, 220-223. | emulated |
| HR 19 b9-12 | DSP 0x19 | what it does | The AC input takes 60 A at ratings of 5 to 10 kW. | 80 A with the value 4. | emulated |
| HR 20 | 0x2A (0x27 is still old) | another quantity | PV input model, whole register. | PV input model in the low byte. b8-9 read 3 on this rating and are not writable; a client must mask them. | emulated |
| HR 21 b7, 179 b7 | 0x0E | when it applies | AC charge and peak shaving decide at once after a start. | They wait for the battery level or the first DSP data. From 0x10 charge first, forced discharge, AC couple and smart load wait too. | emulated |
| HR 21 b15, 103 | 0x18 | default | US units: export on, 120. | US units: export off, 0. | emulated |
| HR 21 b2 | 0x18 | when it applies | The demand response inputs always act. | Ignored with a generator as the AC input and in micro-grid mode. | static |
| HR 21, 26-28, 36, 40, 42, 46, 50, 57, 115, 134 | 0x1C | default | LUMA: HR 26 264.0 V, 27 48.50, 28 51.20, 42 48.50, 46 and 50 47.00 Hz, 57 244.8 V, 115 60.25, 134 59.96. | Only in the 0x1C build V2_PRLUMA of 2024-12-31, not in the normal 0x1C of 2024-07-10. LUMA: HR 26 254.4 V, 27 49.00, 28 51.00, 42 48.20, 46 and 50 46.50 Hz, 57 252.0 V, 115 61.20, 134 58.20; HR 21 b1 set, HR 179 b4 clear (volt-watt off), HR 36 and 40 0.16 s instead of 1.20 s. With HR 205 = 1 (208 V) HR 26 is 220.5 V, HR 57 218.4 V, and HR 42 stays 48.50. The 0x1E builds V3 and V4 have the older table again; 0x1E V6 and everything later has the new one. | emulated |
| HR 21 b7 | 0x1C | what it does | Switched off and on again, an unfinished AC charge goes on. | It waits until the battery is below the start level. | emulated |
| HR 21 b0 | 0x1F | side effect | A change from 0 to 1 stops and restarts the inverter. | No restart. | emulated |
| HR 21 b8 | 0x26 | default | A factory reset leaves it as the other defaults set it. | Set by a factory reset on units with code 4 in HR 19 b9-12 when feed-in is off. | emulated |
| HR 21 b1, 179 b4 | 0x27 | default | Choosing HR 203 = 1 clears HR 21 b1, and HR 203 = 5 clears HR 179 b4. | On US units with code 4 in HR 19 b9-12 they're set. Other US units as before. | emulated |
| HR 21 b6 | DSP 0x0E (0x09 is still old) | what it does | With the bit off, AC charging rises by 0.1 % of the rated power for each step. | By 1 %. | emulated |
| HR 21 b8 | DSP 0x16 (0x12 is still old) | what it does | A fast grid voltage trip marks the grid as lost only with the bit on. | In a parallel group also with the bit off. | static |
| HR 21 b6 | DSP 0x1C | when it applies | AC charging follows the soft start whatever the source. | With HR 110 b2 on, AC charging uses a fixed ramp of 1 % for each step. | static |
| HR 21 b6 | DSP 0x1E (0x1C is still old) | when it applies | With HR 110 b2 on, AC charging uses a fixed ramp. | It follows the soft start there again, beginning with 500 W or more. | static |
| HR 21 b6 | DSP 0x27 | what it does | Off: full output power in about 8 s after connecting. | Defect: off, the output limit stays at 200 W. On grid rules 2 and 3 outside the US (HR 203 = 8, 9, 40, 41) it stays there with the bit on as well. Off and on other rules, a power command (HR 104), peak shaving, generator boost or a grid support response lifts it until the unit next leaves the grid. DSP 0x28 repairs both. | emulated |
| HR 21 b6 | DSP 0x27 | what it does | No effect on battery discharge. | On: the discharge rises at the rate of HR 336. Off: about 320 W per mains cycle (480 W from 0x28). | emulated |
| HR 21 b1 | DSP 0x2B (0x28 is still old) | when it applies | The over-frequency derate also works with a generator. | Off on US models while a generator is the source, and in micro-grid operation. | static |
| HR 21 b15, 103, 179 b11 | DSP 0x2B (0x28 is still old) | what it does | AC-coupled PV can export more than the limit. | The inverter lowers its own PV near the limit. On two non-US grid types it opens the AC-couple relays after a time over the limit. | emulated |
| HR 22 | 0x1B (0x19 is still old) | default | 140.0 V. | 200.0 V. | emulated |
| HR 22 | 0x21 | accepted values | 140.0-450.0 V. | 110.0-450.0 V, only in the LUMA build of 2025-05-21. The other two 0x21 builds and all later versions keep 140.0. | emulated |
| HR 22 | 0x23 (0x21 is still old) | accepted values | 110.0-450.0 V in the 2025-05-21 build of 0x21, 140.0-450.0 V in the others. | 140.0-450.0 V. | emulated |
| HR 22 | DSP 0x23 | when it applies | A PV input counts as absent below the start voltage. | Only 25.0 V below it. | emulated |
| HR 22 | DSP 0x2B (0x28 is still old) | what it does | PV stays off while another input is within 25.0 V below the start voltage. | One input above the start voltage is enough. | emulated |
| HR 23-24 | DSP 0x1C | what it does | AC charging waits 10 s, except under grid rule 8. | AC charging waits HR 23, or HR 24 after a grid fault. 3 s if the time already ran off-grid. | emulated |
| HR 23-24 | DSP 0x23 | when it applies | The inverter always waits the whole time. | About 3 s when a GridBOSS (0x14 or later) says that its own wait is over. | static |
| HR 24 | DSP 0x1B (0x19 is still old) | what it does | Off-grid, a returning grid counts as good at once; the wait comes after it. | Off-grid, the grid must be good for this time before the unit leaves off-grid operation. With HR 110 b2 on it is a fixed 6000 mains cycles. | emulated |
| HR 25-26 | 0x21 | default | Grid code 5 on 208 V service: 198.0-242.0 V. | 190.7-218.4 V. On 220 V service codes 1 and 4 get 193.6 V in HR 25, and LUMA keeps its window. | emulated |
| HR 25-28 | 0x23 (0x21 is still old) | accepted values | HR 25-26 on the right side of nominal, HR 27 45.00-59.99, HR 28 50.01-67.00 Hz. | Device type 4 with grid code 0 or 1 on US units: 88-95 % and 105-106 % of nominal, 0.10-1.00 Hz from nominal. | emulated |
| HR 25, 29-30, 33-34, 37-38, 41 | 0x23 (0x21 is still old) | default | 220 V service: trip voltages of the 208 V table. | Scaled by 220/208. With LUMA HR 25 is 193.5 V instead of 183.0 V. | emulated |
| HR 25-28 | 0x25 (0x23 is still old) | accepted values | On units with code 4 in HR 19 b9-12 the narrow limits hold with HR 203 = 0 and 1 only, and stop at 59.89 and 60.11 Hz. | They hold with HR 203 = 5 too, and 59.90 and 60.10 Hz are taken. | emulated |
| HR 27, 28, 42, 43, 46, 47, 50, 51, 67 | 0x1E (0x1C is still old) | side effect | Not touched. | Overwritten when a GridBOSS changes over to its generator, and when micro-grid mode is switched on at the screen: 45.00 and 65.00 Hz, HR 67 = 100. | emulated |
| HR 110 b1, 27, 28 | 0x1E (0x1C is still old) | default | As for other US units. | US units with brand code 4: fast zero export on; with HR 0 b15 set 59.00 and 61.00 Hz. | static |
| HR 27-28 | 0x20 | default | 59.00-61.00 Hz on US units with device type 4 and HR 0 b15. | 59.50-60.10 Hz there with HR 203 = 0, 1, 2, 6 or 10, from the build of 2025-04-02 on. | emulated |
| HR 27-28, 42 | 0x21 | default | LUMA at 60 Hz: HR 27 59.00, 28 61.00, 42 58.20. | HR 42 58.50 in the build of 2025-04-29 and later. HR 27 59.50 and HR 28 60.10 in the LUMA build of 2025-05-21, and in every build from 0x23. | emulated |
| HR 27 | 0x23 (0x21 is still old) | accepted values | 45.00-59.99 Hz. | Top 49.99 when HR 91 is 50 Hz; at 60 Hz HR 28 starts at 60.01. | emulated |
| HR 28 | 0x23 (0x21 is still old) | accepted values | From 50.01 Hz. | From 60.01 when HR 91 is 60 Hz. | emulated |
| HR 29-30, 37-40 | DSP 0x2B (0x28 is still old) | what it does | They watch the total voltage only. A check of each leg is in the code from 0x1B on, but a reversed condition keeps it off. | Each leg of a split-phase service is checked too: half of the limits, 10 V wider on each side. | emulated |
| HR 31, 32, 35, 39 | 0x21 | default | LUMA at 240 V, 60 Hz: 21.00, 13.00, 2.00 and 2.00 s. | 20.00, 12.00, 10.00 and 1.00 s in the LUMA build of 2025-05-21, and in every build from 0x23. | emulated |
| HR 31, 32, 35 | 0x25 (0x23 is still old) | default | 2000, 1200, 1000 with HR 203 = 5 (LUMA) at 60 Hz. | 2100, 1300, 200, except with HR 205 = 1 and 5. | emulated |
| HR 59, 179 b4, 179 b6 | 0x1B (0x19 is still old) | default | LUMA: volt-var and volt-watt off, active power command left as it was. | LUMA: HR 59 = 6, volt-watt on, active power command off. | emulated |
| HR 59, 92, 93 | DSP 0x1F | when it applies | Reactive power by active power works at any grid voltage. | With US rule 5 it starts above the voltage of HR 92 and ends below HR 93. | static |
| HR 60 | 0x1F | side effect | Sent to the DSP as set. | On the 16 kW model at most 81 % is sent while the fifth fan is stuck. | emulated |
| HR 61 | 0x23 (0x21 is still old) | default | 100. | 0. | emulated |
| HR 63 | DSP 0x17 | what it does | Slope of the power rise after connecting. | No effect on the slope, which comes from the grid rule. The value sets how long the generator input stays unused after a run, 36 ms for each step. | emulated |
| HR 63 | DSP 0x18 | what it does | No effect on the slope. | Sets the slope again. | emulated |
| HR 63, 103 | DSP 0x25 (0x23 is still old) | what it does | A raised export limit is in force at once. | With HR 21 b6 on it rises at the rate of HR 63 during feed-in, and not at all with HR 63 below about 3 % per minute. DSP 0x27 and later take it at once again. | emulated |
| HR 66, 177, 198 | 0x0D (0x0A is still old) | when it applies | No limit by model variant. | With HR 19 = 1 stored values above 90 % of the rating are lowered at start (HR 66, 177) or refused (HR 198). Gone for HR 177 and 198 at 0x0E. | emulated |
| HR 66, 74, 82 | 0x0E | accepted values | Highest value = default by rating code 0-7 (×100 W): 50, 76, 80, 90, 100, 110, 120, and for code 7 100 with default 50. | Code 3 = 114 (HR 101/102 238 A), code 7 = 70 (146 A). Others unchanged. | emulated |
| HR 66, 198 | 0x0E | when it applies | No limit by serial number. | At most 6.0 kW on two small series (serial numbers that begin with 253254 or 309228, part of each). Charging from a generator gets 0 % there until 0x10. | emulated |
| HR 66, 74, 82 | 0x13 (0x11 is still old) | accepted values | Code 5 = 110. | Code 5 = 96 (HR 101/102 200 A). | emulated |
| HR 66, 74, 82 | 0x1E (0x1C is still old) | accepted values | Codes 0-7 only. | Code 8 = 120. Undefined codes allow 100 with default 50. | emulated |
| HR 66, 74, 82 | 0x1F | accepted values | Code 9 undefined. | Code 9 = 100. | emulated |
| HR 66 | 0x21 | accepted values | Device type 1 is held to 90 % (108 of 120). | Serial numbers that sort at 326 or later are not. | emulated |
| HR 66-67, 74-75, 82-83, 159, 201-202 | 0x21 | when it applies | With the weekly schedule on, the limits of the first window of the day act outside the windows. | These registers act there, from the build of 2025-04-29 on. | emulated |
| HR 66, 74, 82 | 0x23 (0x21 is still old) | accepted values | Codes 10 and 11 undefined. | Codes 10 and 11 = 120. | emulated |
| HR 66, 74, 82 | 0x2A (0x27 is still old) | accepted values | Codes 12-15 undefined. | 12 = 100, 13 = 120 (HR 82 = 96), 14 = 60, 15 = 120. | emulated |
| HR 67 | 0x0E | accepted values | 0-100. | 6-100 (the lower end is HR 160 + 1, default HR 160 = 5). | emulated |
| HR 67 | 0x25 (0x23 is still old) | accepted values | Top 100. | Top 101. | emulated |
| HR 77 | 0x16 (0x13 is still old) | default | 00:00. | 23:59 (15127). | emulated |
| HR 83, 202, 277-280 | 0x2A (0x27 is still old) | what it does | Forced discharge also ends at the on-grid cut-off (HR 105, or HR 169 in volts), if that is higher. | Inside a forced-discharge window its own stop level takes the place of the on-grid cut-off, so the battery can go below HR 105 or 169. | emulated |
| HR 90 | 0x0E | accepted values | 202, 208, 230 and 240, no values between. | 220 too. | emulated |
| HR 90 | 0x18 | side effect | A write changes the output voltage only. | With HR 205 = 1 a value other than 208 V scales the grid voltage limits to it; writing 208 doesn't scale them back. | emulated |
| HR 90 | 0x2A (0x27 is still old) | side effect | With HR 205 = 1 and another voltage than 208 V a write rescales HR 25-41, 55-58, 181, 182 and 185. | With HR 205 = 1 it doesn't. | emulated |
| HR 91 | 0x18 | side effect | A write sets the nominal frequency only. | A write that changes the frequency loads the whole grid rule for it, on every unit: voltage and frequency limits, times and curves. Values that a client had set are lost, HR 29 and 54 too. | emulated |
| HR 97, 115, 124, 134-135 | 0x25 (0x23 is still old) | default | Loading a US grid table gives HR 124 63.04 and HR 135 56.96 Hz whatever HR 91 says; HR 97 is 0 with HR 203 = 0 (UL 1741) and 500 with HR 203 = 1 (Hawaii). | The frequencies follow HR 91 (53.04 and 46.96 at 50 Hz); HR 97 is 300 with HR 203 = 0 and 30 with HR 203 = 1; HR 115 and 134 are 50.036 and 49.964 Hz at 50 Hz. | emulated |
| HR 99, 100, 118, 159, 169, 179, 194, 195, 201, 202, 222, 223 | 0x0E | default | The same for all variants. | With HR 19 = 1: voltage mode, charge to 54.5 V, cut-offs 51.2 V, generator start 50.8 V, AC couple end 54.8 V. | emulated |
| HR 99 | 0x13 (0x11 is still old) | default | 56.0 V. | 55.0 V. | emulated |
| HR 99 | 0x23 (0x21 is still old) | accepted values | From 50.0 V. | From 48.0 V, but not below HR 144. | emulated |
| HR 100 | 0x16 (0x13 is still old) | accepted values | Up to 52.0 V. | Up to 56.0 V, not above HR 169. | emulated |
| HR 100, 125 | 0x16 (0x13 is still old) | what it does | The discharge permission goes after 60 s at the cut-off level. | After 120 s. | emulated |
| HR 100, 125 | 0x1E (0x1C is still old) | what it does | After a start with an empty battery the discharge permission goes after about a minute. | At the first check. | emulated |
| HR 100, 125 | 0x2A (0x27 is still old) | when it applies | HR 100 ends at HR 169, and HR 125 at HR 105. | HR 100 ends at the lowest of HR 169, 202, 277 and 278, and HR 125 at the lowest of HR 105, 83, 279 and 280. Those can't go below them either. | emulated |
| HR 101-102 | 0x0D (0x0A is still old) | accepted values | 0-250 (A) whatever the rating. | Highest value follows the rating: codes 0-7 give 104, 158, 167, 188, 208, 229, 250, 208 A. | emulated |
| HR 101, 102, 198 | 0x0D (0x0A is still old) | accepted values | Up to 250 A at every power rating. | The top follows the rating: 104 A at 5 kW to 250 A at 12 kW. | emulated |
| HR 101 | 0x13 (0x11 is still old) | when it applies | Lead-acid: 250 A goes to the DSP in the states 0x60 and 0x88 with AC couple. | The setting is sent in every state. | emulated |
| HR 101, 102, 204 | 0x16 (0x13 is still old) | side effect | Lead-acid: half of the capacity, 425 A at 850 Ah. | Half of the capacity, at most 250 A. | emulated |
| HR 101-102 | 0x1E (0x1C is still old) | accepted values | Highest value by rating, up to 250. | 0-4000 at every rating; the default still follows the rating. | emulated |
| HR 101, 102, 110 b3 | 0x1E (0x1C is still old) | what it does | In a parallel group the battery's limit is multiplied by the number of units (from 0x18). | Each unit gets its battery's limit, or its share of a shared battery. | emulated |
| HR 101-102 | 0x23 (0x21 is still old) | default | Rating codes 10 and 11: 104. | 250. | emulated |
| HR 103 | 0x1F | unit or scale | Rating 9 scaled to 8 kW; rating 8 rounded down. | Rating 9 scaled to 13 kW, rating 8 to the nearest percent. With rating 9 a single write is used only after the next one or a restart. | emulated |
| HR 103 | 0x25 (0x23 is still old) | what it does | With the 13-16 kW rating codes the value for the DSP comes from the setting before the write, so it's one write late. | The new value counts at once. | emulated |
| HR 103 | DSP 0x10 (0x0E is still old) | what it does | Used as it is. | A value above 200 counts as 1000 %. | emulated |
| HR 103 | DSP 0x17 | what it does | A parallel slave takes the value of the master. | Each unit uses its own value. | emulated |
| HR 110 b1, 103 | DSP 0x25 (0x23 is still old) | what it does | - | With a GridBOSS and the relays driven by the inverter, fast zero export or HR 103 = 0 opens the port relay, and keeps the power balance from its neutral reset. | static |
| HR 105 | 0x1F | accepted values | 0-90. | 0-100. | emulated |
| HR 110 b3 | 0x0D (0x0A is still old) | what it does | The battery's current limits are always divided by the number of units. | Divided only with b3 on. | emulated |
| HR 110 b2, 198 | 0x0E | what it does | In micro-grid mode the charge power follows HR 66 and good grid voltage ends a generator run. | It follows HR 198, and the contact works by its normal rules. The input limit follows HR 177 from 0x10. | emulated |
| HR 110 b1 | 0x16 (0x13 is still old) | side effect | Setting it changes nothing else. | Setting it (fast zero export) clears HR 103 and HR 21 b15, and both are refused while it is on. Off by default for every grid code (it was on for 8 and 18). | emulated |
| HR 110 b5-6 | 0x16 (0x13 is still old) | default | 1 on every unit with HR 1 b3 set. | 1 only with rating code 3 or 6 as well. | emulated |
| HR 194-197, 110 b7 | 0x16 (0x13 is still old) | what it does | The generator contact opens at the stop level. | 120 s later while the unit runs off-grid. | emulated |
| HR 110 b2 | 0x17 | side effect | Setting it (micro-grid) loads the wide frequency limits (45.00/65.00 Hz in HR 27, 28, 42, 43, 46, 47, 50, 51), clears HR 21 b2, b4, b13, b15 and sets HR 21 b7. | As before, but HR 21 b7 is not set. A start leaves HR 21 b13 alone, and the App no longer asks for AC charge all the time. | emulated |
| HR 110 b3 | 0x17 | default | Off. | On with HR 1 b3 set. | emulated |
| HR 110 b7 | 0x17 | what it does | The test run ends with the need for the generator. | The bit goes off after 20 minutes; the contact really opens only from 0x18 on. | emulated |
| HR 110 b15 | 0x17 | when it applies | Stored at any time. | Only taken in standby or fault (IR 0 = 0 or 1); a change restarts the unit. | emulated |
| HR 110 b2 | 0x18 | side effect | Setting it also changes bits of HR 21. | It loads the frequency limits and leaves HR 21 alone. | emulated |
| HR 110 b3 | 0x18 | what it does | Off: each unit gets its own battery's current limit. | Off: that limit times the number of units, up to HR 101/102. Right again at 0x1E. | emulated |
| HR 110 b5-6 | 0x1B (0x19 is still old) | default | Brand code 4 follows the rating. | US units with brand code 4 start with 3000:1. | emulated |
| HR 110 b12-13 | 0x1F | what it does | Stored and sent on, no effect. | Upper bits of the current transformer ratio, times 4 on top of b5-6: 3 = 4000:1, 4 = 6000:1. Needs DSP 0x1F too. A change restarts the inverter in this version, as one of b5-6 does. | emulated |
| HR 110 b5-6, b12-13, b15 | 0x20 | side effect | A change stops and restarts the inverter. | No restart. | emulated |
| HR 110 b7 | 0x23 (0x21 is still old) | what it does | The generator test run ends with the normal stop rules, or does not start with a full battery. | It always closes the contact, for 20 minutes. W006 (rapid shutdown) keeps the generator off. | emulated |
| HR 110 b14 | 0x26 | another quantity | The App only passes the bit to the DSP inside HR 110; the DSP switches its off-grid mode by it, all day. | Off-grid mode in the windows of HR 269-274. The App sends the result to the DSP as a flag of its own, which only DSP 0x26 and later read. So DSP 0x26 with an older App never goes to off-grid mode, and App 0x26 with an older DSP ignores the windows. | emulated |
| HR 110 b11 | DSP 0x0E (0x09 is still old) | what it does | The check behind fault E027 ignores it. | Switches fault E027 off and clears it. | emulated |
| HR 110 b2 | DSP 0x10 (0x0E is still old) | what it does | It only makes connecting easier. The generator rules need a generator. | The AC input is treated like a generator, too. | static |
| HR 110 b14 | DSP 0x12 (0x10 is still old) | new | The DSP doesn't test the bit. | The unit is treated as one without a grid, as with rating code 11 in HR 0. | static |
| HR 110 b8, b9 | DSP 0x16 (0x12 is still old) | new | Not tested. | Bit 8 without bit 9, or bit 9 without bit 8, says which side the power measured on the generator input belongs to (load or source). | static |
| HR 110 b14 | DSP 0x17 | what it does | A generator is accepted after 100 good mains cycles. | With the bit off, an off-grid unit accepts a generator only after 7200 cycles (2 minutes at 60 Hz). With it on 100 cycles stay enough. | emulated |
| HR 110 b2 | DSP 0x18 | what it does | Reactive power rules, power by frequency and voltage and the islanding search work also with the bit on. | They are off with the bit on or a generator as the source, and nothing is exported. | static |
| HR 110 b5-6, b12-13 | DSP 0x1F | accepted values | Bits 5-6 alone choose the ratio: 0 is 1000:1, 1 is 3000:1, 2 is 2000:1, 3 acts as 0. Bits 12-13 have no effect. | The two fields form one number, bits 12-13 times 4 plus bits 5-6: 0 is 1000:1, 1 is 3000:1, 2 is 2000:1, 3 is 4000:1, 4 is 6000:1. Any other value acts as 1000:1, also when bits 5-6 hold 1 or 2. | static |
| HR 110 b14 | DSP 0x25 (0x23 is still old) | when it applies | Off-grid mode is on whenever the bit is. | It's suspended while the App forbids battery discharge on the grid. From 0x2B it works then too. | static |
| HR 110 b14 | DSP 0x26 | gone | As from 0x12. | The DSP doesn't test the bit any more. The same mode is set by a flag of its own from App 0x26 or later (settings block 5, byte 7 bit 7), so it stays off with an older App. | emulated |
| HR 112 | 0x16 (0x13 is still old) | accepted values | 1-3. 2 x 208 master reads 0. | 1-4. 2 x 208 master reads 4, also when it was set on the LCD, though it is stored as 0. | emulated |
| HR 112 | 0x17 | what it does | Every unit switches the generator contact by its own battery. | With 2 (slave) it doesn't. | emulated |
| HR 112, 205 | DSP 0x22 | what it does | In three-phase groups each unit uses the totals of its own phase. | Units use the totals of the whole group, except on a 208 V service, where they did already. | static |
| HR 115 | 0x25 (0x23 is still old) | unit or scale | 0.01 Hz, default 5025. | 0.001 Hz, default 50250 (60250 at 60 Hz). A client must rescale. | emulated |
| HR 115 | DSP 0x16 (0x12 is still old) | what it does | Used only for over-frequency derating. | Off grid with AC-coupled PV, a single unit also aims for a frequency 0.05 Hz below HR 115, if HR 115 is above 50.00 Hz (60.00 Hz) and below HR 47; else for 50 or 60 Hz. | emulated |
| HR 119 | 0x16 (0x13 is still old) | default | 0. | -400 (65136). A stored value of 0 or more becomes -400 at every start, until 0x18. | emulated |
| HR 119 | DSP 0x26 | what it does | Added to the total grid power only. | Split over the two legs. | static |
| HR 120 | 0x0E | new | A write is acknowledged and not stored. | 0-255 stored. Bits 1-3 (AC charge type, generator charge type) are used. | emulated |
| HR 120 | 0x18 | when it applies | Above 255 refused. | Accepted, and only the low byte is kept. | emulated |
| HR 120 b1-3 | 0x20 | new | 2 acts as 0: charges in the time windows, whenever below the stop limit. | 2 charges in the time windows, once the battery is at the start threshold. | emulated |
| HR 126-129 | 0x0E | new | A write is acknowledged and not stored. | Any word is stored and used (optimal charge time table). | emulated |
| HR 126-131 | 0x0E | when it applies | A func 0x10 write is refused | Func 0x10 also takes these six registers in one write | emulated |
| HR 130-131 | 0x0E | new | write refused (exception), a read gives 0 or repeats the value before it. | Any word is stored and used (optimal charge time table). | emulated |
| HR 134 | 0x25 (0x23 is still old) | unit or scale | 0.01 Hz, 0-6000. | 0.001 Hz, 0-60000. A client must rescale. | emulated |
| HR 144 | 0x23 (0x21 is still old) | accepted values | From 50.0 V. | From 48.0 V. | emulated |
| HR 158 | 0x0E | new | write refused (exception), a read gives 0 or repeats the value before it. | AC charge start voltage, 38.5-52.0 V, default 38.5. | emulated |
| HR 158 | 0x16 (0x13 is still old) | accepted values | 38.5-52.0 V, default 38.5. | 40.0-57.0 V and 2.0 V below HR 159 (so 54.0 with the default 56.0), default 40.0. | emulated |
| HR 159 | 0x16 (0x13 is still old) | accepted values | 48.0-59.0 V. | 42.0-59.0 V; must be 2.0 V above HR 158. | emulated |
| HR 160 | 0x0E | new | write refused (exception), a read gives 0 or repeats the value before it. | AC charge start SOC, 0-90, default 5. | emulated |
| HR 169, 179 b10 | 0x0E | what it does | Peak shaving in voltage mode takes a battery above HR 169 for empty. | A battery below HR 169 is empty. | emulated |
| HR 177 | 0x0D (0x0A is still old) | accepted values | 0-255 accepted. | 0-120 accepted on this version only; 0-255 again from 0x0E. | emulated |
| HR 177 | 0x0E | accepted values | 0-120. | 0-255. | emulated |
| HR 177 | 0x16 (0x13 is still old) | accepted values | 0-255 (a byte). | 0-65535 (a word), ×100 W. | emulated |
| HR 177 | DSP 0x12 (0x10 is still old) | new | The same limit exists in DSP 0x0E and 0x10, but the Apps of that time send HR 176 there. | On the generator, the power taken from it to charge the battery stays below HR 177. The DSP itself didn't change here. | static |
| HR 177 | DSP 0x1E (0x1C is still old) | what it does | With peak shaving or AC couple on, AC charging may go up to HR 66 although the generator has nothing left. | AC charging stays within what the limit leaves, down to 0. | emulated |
| HR 179 b14 | 0x0D (0x0A is still old) | what it does | The fans follow load and temperature only. | They run at full speed during a rapid shutdown. | emulated |
| HR 179 b11 | 0x17 | side effect | Setting it changes nothing else. | With HR 1 b3 clear, setting it also sets HR 110 b9, if HR 110 b8-9 are both 0. | emulated |
| HR 179 b7 | 0x18 | when it applies | Peak shaving follows its windows and limits only. | Off with a generator as the AC input and in micro-grid mode. | static |
| HR 217, 179 b15 | 0x1E (0x1C is still old) | unit or scale | Smart load compares the PV power in W with HR 217 in kW. | Both in kW. Always on (b15) needs a grid that isn't a generator. | emulated |
| HR 179 b9-10 | 0x20 | side effect | Two separate bits: b9 AC charge by voltage or SOC, b10 discharge by voltage or SOC. | They are tied: a write that changes one gives the other the same value. | emulated |
| HR 179 b12 | 0x25 (0x23 is still old) | default | 0 | 1 on a US unit (HR 1 b3) after a factory reset. | emulated |
| HR 179 b3 | 0x26 | when it applies | Stored freely. | Cleared by any write while HR 103 is 0 or feed-in is off (HR 21 b15), also at the start and by a factory reset. | emulated |
| HR 179 b12 | 0x26 | default | 1 on a US unit after a factory reset. | 0 on every unit. An update keeps the stored value. | emulated |
| HR 179 b2 | 0x2A (0x27 is still old) | default | 0 (HR 179 default 64). | 1 (HR 179 default 68). | emulated |
| HR 179 b0 | DSP 0x0E (0x09 is still old) | what it does | A parallel slave takes the value of the master. | Each unit keeps its own. | static |
| HR 179 b11 | DSP 0x10 (0x0E is still old) | what it does | Off grid the frequency follows only the power control. | Off grid, the frequency of a single unit also rises while the bus is above its charge reference, so that the coupled PV reduces its power. | static |
| HR 179 b3 | DSP 0x12 (0x10 is still old) | new | The DSP ignores the two bits that the App sends for it from 0x11 on. | The export follows the power of PV and AC-coupled PV. | static |
| HR 179 b8 | DSP 0x18 | new | Not tested. | With the generator as input, its power is held under HR 177 and the battery helps out: 0.2 kW under it, from about 0x1E 0.4 kW. | emulated |
| HR 179 b11 | DSP 0x26 | what it does | Nothing limits the AC-coupled current. | With a GridBOSS the inverter lowers its own output, charges the battery with the excess, and with HR 226 b11-12 = 1 opens the relays after 20 s over the limit. | emulated |
| HR 179 b11 | DSP 0x2B (0x28 is still old) | when it applies | Off grid, the frequency shift for AC-coupled PV works on a single unit only. | It works in a parallel group too. | static |
| HR 180 | 0x2A (0x27 is still old) | another quantity | Arc threshold, writable, default 100. | Read-only: 40 or 10 by the type of arc board, 0 without one. A write is acknowledged and does nothing. | emulated |
| HR 194-197 | 0x10 (0x0E is still old) | when it applies | The stop level always ends a generator run. | The run goes on while the BMS asks for a charge or the battery may not discharge. | emulated |
| HR 194 | 0x16 (0x13 is still old) | accepted values | 40.0-58.9 V, below HR 195 (55.9 with its default). | 40.0-57.0 V and 2.0 V below HR 195 (54.0 with its default). | emulated |
| HR 194-197 | 0x17 | what it does | The generator contact opens 4 s after the grid is back. | After 120 s. | emulated |
| HR 194-197 | 0x1E (0x1C is still old) | where it comes from | The App closes the generator contact by its own rules. | Only on an order from the DSP, which DSP 0x1C doesn't send. | emulated |
| HR 195 | 0x16 (0x13 is still old) | accepted values | 40.1-59.0 V. | 42.0-59.0 V (2.0 V above HR 194). | emulated |
| HR 195, 197 | 0x19 | what it does | No generator charging without the start contact, except by the AC charge settings. | The battery charges from a generator on the AC input after 5 minutes below the level, also without the start contact. | emulated |
| HR 197 | 0x1F | what it does | With AC charge on, generator charge stopped with the AC charge limit. | Generator charge goes on to its own stop limit (HR 195 or 197). | static |
| HR 198 | 0x0E | accepted values | 0-250. | 0-4000. | emulated |
| HR 200 b8-15 | 0x1E (0x1C is still old) | new | See IR 147. | The build number of the App, the same as in IR 147 b8-15: 3, 4 and 6 in the 0x1E builds, 7 in 0x1F, 11 and 12 in 0x20, 11 and 17 in 0x21, 0 in 0x23. | emulated |
| HR 201-202 | 0x1E (0x1C is still old) | what it does | The whole stop voltage is compared. | Only its low 8 bits, until 0x21: 54.0 V acts as 2.8 V. Charge first never starts, forced discharge never stops at HR 202. | emulated |
| HR 201-202 | 0x21 | what it does | Only the low 8 bits of the stop voltage were compared: 40.0 V acted as 14.4 V. | The whole value is compared. | emulated |
| HR 203 | 0x0E | another quantity | With HR 1 b3 clear, 5 selects grid code (HR 0 b0-4) 3, 6 selects 1, 7-20 number - 5, 21-35 number - 4. | 5 and 6 are refused, 7-21 select number - 6 and 22-36 number - 5: from 7 on every number loads another grid standard than on 0x0A/0x0D. 3 and 4 are unchanged. With HR 1 b3 set, 6 is new and selects code 4 (KIUC). | emulated |
| HR 203 | 0x1F | accepted values | 10 selects code 4 and is refused with HR 1 b3 set. | 10 selects code 5, also with HR 1 b3 set (accepted now). | emulated |
| HR 203 | 0x27 | another quantity | With HR 1 b3 clear, 7 selects code 1, 10 code 5, 26 code 21, 27 code 22 and so on. | 7 and 10 are refused, 26 selects code 4, 27 code 1, and 28-37 number - 6 (each one lower than before). 8, 9 and 11-25 are unchanged. With HR 1 b3 set, 7 is new and selects code 6. | emulated |
| HR 203 | DSP 0x10 (0x0E is still old) | what it does | The external CT gives the grid power under every rule. | Under rule 11 without the US bit (HR 1 b3) it is read as the load. In its off-grid mode the unit goes back to the grid when the battery is empty. | static |
| HR 204 | 0x13 (0x11 is still old) | side effect | A write changes nothing else. | For lead-acid a write sets HR 101 and HR 102 to half the capacity. | emulated |
| HR 204 | 0x17 | accepted values | 50-850. | 50-1600. | emulated |
| HR 204 | 0x18 | accepted values | 50-1600. | 50-5000. | emulated |
| HR 205 | 0x17 | side effect | A change has no restart. | A change restarts the unit. | emulated |
| HR 205 | 0x1F | accepted values | With HR 1 b3 set: 0 and 1. | With HR 1 b3 set: 0, 1 and 5 (5 loads another table on 0x21 and again on 0x23). | emulated |
| HR 205 | 0x25 (0x23 is still old) | accepted values | 2 is refused. | 2 is accepted (HR 1 b3 clear). | emulated |
| HR 206, 232 | 0x2A (0x27 is still old) | side effect | HR 206 is cleared when the DSP ends peak shaving. | HR 232 is cleared too. | static |
| HR 206 | DSP 0x10 (0x0E is still old) | what it does | With peak shaving on, the DSP starts discharging at 50 W below the limit. | It starts at 100 W below the limit, and holds charging back to stay 200 W below. It asks for charging only below 300 W under the limit, not 50 W. | emulated |
| HR 206 | DSP 0x12 (0x10 is still old) | accepted values | No lower limit in the DSP. | A value under 0.2 kW acts as 0.2 kW. | emulated |
| HR 206 | DSP 0x17 | what it does | Divided by the number of parallel units and compared with the own import. | One limit for the whole group. | static |
| HR 207, 218 | 0x0E | when it applies | Peak shaving is released 5 % above the start level, never with a start above 95 %. | Also released at 100 %. | emulated |
| HR 220 | 0x17 | accepted values | 0-89, default 50 (AC couple start SOC). | 0-100, default 100. Same stored byte and same use, not a new meaning. | emulated |
| HR 220, 222 | 0x2A (0x27 is still old) | when it applies | They follow only HR 221 and 223. | They must also stay below HR 227 and 228. | emulated |
| HR 220-223 | 0x2A (0x27 is still old) | what it does | Used off grid only. | On non-US units with grid rule 0 or 1 they switch AC coupling on the grid too. | emulated |
| HR 221 | 0x0E | accepted values | 0-100. | Must be above HR 220 (51-100 with the default). | emulated |
| HR 221 | 0x17 | accepted values | Up to 100, default 90 (AC couple end SOC). | Up to 255, default 255, still above HR 220. Same meaning. | emulated |
| HR 222 | 0x16 (0x13 is still old) | accepted values | 40.0-58.9 V, below HR 223 (53.9 with its default). | 40.0-57.0 V and 2.0 V below HR 223 (52.0 with its default). | emulated |
| HR 222 | 0x17 | accepted values | Default 50.0 V, top 52.0. | Default 59.5 V, top 59.5. Same meaning (AC couple start voltage). | emulated |
| HR 223 | 0x0E | accepted values | 40.1-59.0 V. | Must be above HR 222 (50.1-59.0 V with the default). | emulated |
| HR 223 | 0x16 (0x13 is still old) | accepted values | 40.1-59.0 V, above HR 222 (from 50.1 with its default). | 42.0-59.0 V and 2.0 V above HR 222 (from 52.0 with its default). | emulated |
| HR 223 | 0x17 | accepted values | Default 54.0 V, top 59.0. | Default 80.0 V, 61.5-80.0 with the default HR 222. Same meaning (AC couple end voltage). | emulated |
| HR 224 | 0x27 | what it does | A read gives 0 while the screen version is unknown. | The same, and the App then asks the screen, so a later read gives the version. | static |
| HR 226 b3 | 0x13 (0x11 is still old) | what it does | The App drops the grid warnings before its own logic, so an automatic generator start doesn't see that the grid is gone. | It only hides the three warnings. | emulated |
| HR 226 b7 | 0x17 | default | 0, not used by the ARM. | 1 (HR 226 reads 128), and the ARM uses it: about 90 settings that change go through the DSP to the other parallel units. | emulated |
| HR 226 b10 | 0x1E (0x1C is still old) | when it applies | Stored like any other bit, no ARM use. | Kept only with brand code 0 or 4 (HR 19 bits 9-12) and DSP firmware 0x1D or later; otherwise the write is acknowledged and the bit stays 0. The App also sets it by itself while the DSP reports a GridBOSS. | emulated |
| HR 226 b8, 238-240 | 0x1F | when it applies | The low-battery load runs with b8 on. | On boards with contact code (IR 78 b6-8) 2 or 3 it also needs HR 233 b4-7 = 2. | emulated |
| HR 226 b11 | 0x20 | when it applies | Stored freely. | Always cleared on 0x20-0x25, except when b10 is set and accepted by the same write. From 0x26 kept with the same condition as b10: brand code 0 or 4 (HR 19 bits 9-12) and DSP 0x1D or later. | emulated |
| HR 226 b8, 238-240 | 0x20 | when it applies | On boards with contact code 2 or 3 only with HR 233 b4-7 = 2. | That condition counts only with a GridBOSS. With HR 226 b11 the low-battery load runs beside a GridBOSS too. | emulated |
| HR 226 b5-6 | 0x26 | what it does | Stored, not used. | b6 arms a standby watchdog with the time in HR 229; b5 forces standby. | emulated |
| HR 226 b12 | 0x26 | when it applies | Stored freely. | Kept only with the same brand code and DSP version condition as b10; used by the ARM. | emulated |
| HR 226 b8, b10 | DSP 0x1E (0x1C is still old) | new | Not tested. | Bit 10 says that a GridBOSS is there, also if only one parallel unit has it set. Bit 8 allows the low-battery mode: without grid, on request of the App, the DSP takes the loads off by a contact and runs off-grid with the battery above 40.0 V, so that it can be charged. Not with a GridBOSS. | static |
| HR 226 b11 | DSP 0x20 | new | Not tested. | With a GridBOSS, the generator or AC-couple port of the inverter itself stays in use: own relay orders, own port power, orders from the App. | static |
| HR 226 b8 | DSP 0x21 | when it applies | With the bit off, the extra relay of newer power boards stays in its last state. | It is switched off. | static |
| HR 226 b4 | DSP 0x23 | when it applies | The neutral to ground bond works neither on US units nor with a GridBOSS. | It works in both cases; with a GridBOSS only while a unit of the group is off-grid. | static |
| HR 226 b11-12 | DSP 0x26 | another quantity | Bit 11 alone, and only with a GridBOSS. | A two-bit field, and exactly the value 1 counts. With a GridBOSS it's the mode that bit 11 was; without one it's a new mode for the generator port (relay held open for AC couple, free CT inputs measure the port). Value 3 no longer counts. | emulated |
| HR 227 | 0x16 (0x13 is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | System charge SOC limit, 10-255, default 101. | emulated |
| HR 228 | 0x16 (0x13 is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | System charge voltage limit, 40.0-59.5 V, default 59.5. | emulated |
| HR 229 | 0x26 | new | write refused (exception), a read gives 0 or repeats the value before it. | 1-65535, default 360: time of the HR 226 b6 watchdog. | emulated |
| HR 231 | 0x1C | new | write refused (exception), a read gives 0 or repeats the value before it. | A run-time word, not saved over a power cycle: 0-65535 accepted; b0 is a command that clears itself. Sent to the DSP on 0x1C only. | emulated |
| HR 231 | 0x1E (0x1C is still old) | another quantity | Any value reads back as written until it has been sent to the DSP, about 1.5 s; then bit 0 is gone. | Another variable. Bit 0 is a command that clears itself, so an odd value reads back 1 lower. | emulated |
| HR 231 | 0x2A (0x27 is still old) | another quantity | A run-time word that can be written. | A read-only copy of HR 90, the off-grid voltage. A write is acknowledged and ignored. | emulated |
| HR 231 b0 | DSP 0x1C | new | The DSP doesn't get it. | Clears the lock after too much export under grid rule 5. | emulated |
| HR 232 | 0x18 | new | write refused (exception), a read gives 0 or repeats the value before it. | Peak shaving power 2, ×100 W, 0-255; refused unless HR 179 b7 is set. | emulated |
| HR 233 b0-1 | 0x18 | new | write refused (exception), a read gives 0 or repeats the value before it. | b0 quick charge: setting it sets HR 234 to 60, clearing it to 0. b1 battery backup: setting it clears b0 and HR 234, and sets HR 67 to 100, or HR 159 to 57.6 V when charging goes by voltage. A write of 3 stores 2. | emulated |
| HR 233 | 0x1B (0x19 is still old) | default | Kept over a factory reset. | 0 after a factory reset. | emulated |
| HR 233 b13-15 | 0x1E (0x1C is still old) | when it applies | Stored freely. | 1 or 2 here is refused while the DSP reports that this port is in use, unless the value equals bits 4-7 (docs/31). A unit as booted takes both. App 0x2A took them with the same port words. | emulated |
| HR 233 b4-7 | 0x1E (0x1C is still old) | another quantity | Stored, not used. | What the port or contact does: 1 = the default, 2 = low-battery load (needs HR 226 b8), 3 = smart load, 4 = on while off-grid. 0 turns into 1. | emulated |
| HR 233 b4-7 | 0x20 | when it applies | Every mode is stored (the check looked at b13-15). | Mode 1 is refused on newer boards, mode 2 where the contact code (IR 78 b6-8) is 4 or higher. | emulated |
| HR 233 b3 | 0x21 | another quantity | Stored, not used. | Selects the weekly schedule table (HR 500-723) in place of the daily windows. | emulated |
| HR 233 b12 | 0x21 | what it does | Stored, not used. | Used: while AC charge runs, its power is capped at a new random value each minute, between 2 % and the set power (HR 66). | emulated |
| HR 233 b0 | 0x2A (0x27 is still old) | what it does | A quick charge doesn't start the generator. | A quick charge can start the generator. | emulated |
| HR 233 b4-9 | DSP 0x1E (0x1C is still old) | new | The DSP doesn't get HR 233. | Bits 4-7: value 2 gives the dry contact to the low-battery mode of HR 226 b8 (needed on power boards up to revision 1, from 0x1F on up to revision 3). Bits 8-9: at 1, with an external meter in use, the current clamps measure a branch of their own. It isn't grid power, but counts for the breaker limit of HR 252. | static |
| HR 234 | 0x18 | new | write refused (exception), a read gives 0 or repeats the value before it. | Quick charge minutes; refused unless HR 233 b0 is set. | emulated |
| HR 236 | 0x18 | new | write refused (exception), a read gives 0 or repeats the value before it. | 1-255, default 1; sent to the DSP. | emulated |
| HR 237 | 0x18 | new | write refused (exception), a read gives 0 or repeats the value before it. | Generator cool-down, 0.1 min, 1-255, default 4. | emulated |
| HR 237 | DSP 0x18 | new | The DSP doesn't get it. | After a generator run or test run ends, the generator input stays unused for this time. Each step lasts 10.8 s, not the 0.1 minute of the setting. Values under 4 act as 4. | emulated |
| HR 237 | DSP 0x1B (0x19 is still old) | unit or scale | Each step lasts 10.8 s. | Each step lasts 6 s, the 0.1 minute of the setting. | emulated |
| HR 238-239 | 0x1E (0x1C is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | Start and end time (hour low byte, minute high byte) of the low-battery load function. Default 00:00. | emulated |
| HR 240 | 0x1E (0x1C is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | Power threshold of the same function, ×100 W, 0-255, default 0. | emulated |
| HR 241 | 0x1B (0x19 is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | 0-1, default 1. Writing 1 sets HR 110 b10, 0 clears it; every value above 0 counts as 1. | emulated |
| HR 242 | 0x1B (0x19 is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | Any word, default 300, sent to the DSP. | emulated |
| HR 242 | DSP 0x1B (0x19 is still old) | new | Fixed 30.0 V. | The limit for E023, in 0.1 V. | emulated |
| HR 244, 245 | 0x1B (0x19 is still old) | new | Read 0. | A number of the bootloader, and the size of the processor's flash in kB. | static |
| HR 248-251 | 0x1E (0x1C is still old) | new | A func 0x10 write is refused | Func 0x10 with these 4 registers writes the CT ratings, with a WattNode-type meter only | emulated |
| HR 248 | 0x21 | side effect | After a failed ratio setting of a WattNode meter the next read of any register gets an error. | Only a read of HR 248 does. | emulated |
| HR 252 | 0x1E (0x1C is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | 50-65535, default 240; under 50 acknowledged and not stored. Sent to the DSP. | emulated |
| HR 252 | 0x23 (0x21 is still old) | default | 240, and a factory reset leaves it. | 5000. It is set again at every start and by a factory reset (HR 11 b1), unless the device type is 4 (HR 19 b9-12), which keeps the stored value or 240. | emulated |
| HR 252 | 0x25 (0x23 is still old) | accepted values | 50-65535. | 50-5000. | emulated |
| HR 252 | 0x2A (0x27 is still old) | when it applies | Goes back to 5000 at every start. | A stored value of 50 or more is kept. | emulated |
| HR 252 | DSP 0x1E (0x1C is still old) | new | The DSP doesn't get it. | A breaker rating in A, at least 50. When a phase current times 1.25 is above it for 1000 mains cycles (20 s), the unit limits its power, and frees it after 1500 without (30 s). Only with the US flag. By reading, only the master of a parallel system does so. | emulated |
| HR 253 | 0x1E (0x1C is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | 5-80 (%), default 5. Stored and copied to parallel units, but no ARM use until 0x2A. | emulated |
| HR 253-254 | 0x2A (0x27 is still old) | what it does | No ARM use. | The restart margin (SOC %, V) after the discharge stop, on-grid and off-grid cut-off, AC charge and system charge limits, in place of the fixed 5 % and 2.0 V. The off-grid cut-off ends at margin - 2 % (3 % before). | emulated |
| HR 254 | 0x1E (0x1C is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | 2.0-10.0 V, default 2.0. Stored and copied, no ARM use until 0x2A. | emulated |
| HR 256-259 | 0x20 | new | write refused (exception), a read gives 0 or repeats the value before it. | Generator window 1 start, end, window 2 start, end (hour low byte, minute high byte). Defaults 00:00-23:59 and 00:00-00:00. | emulated |
| HR 256-259 | 0x20 | when it applies | The generator starts at any hour. | Outside both windows a low battery does not start the generator and a running one stops, unless the battery is at the discharge cut-off. | emulated |
| HR 260 | 0x20 | new | write refused (exception), a read gives 0 or repeats the value before it. | Limit of the internal DC bus voltage for E019, 550-595 V, default 550, also after an update alone. Sent to the DSP, which had a fixed 595 V before; the ARM uses it only from 0x2A. It is not a PV limit. | emulated |
| HR 260 | DSP 0x20 | new | Fixed: 595 V, back in range below 590 V. | The limit in V, with 5 V hysteresis. The DSP takes 550 to 594. Any other value acts as 595 V. | emulated |
| HR 261 | 0x26 | new | write refused (exception), a read gives 0 or repeats the value before it. | 0-255, default 45. Sent to the DSP. | emulated |
| HR 261 | DSP 0x26 | new | The DSP doesn't get it. The reduced limit below ends after a fixed 60 minutes. | A time in minutes. When the unit is in state 0x20 and block 5 byte 0x0C is 1, a per-phase power limit is held at a reduced share for this time. After it, the normal limit applies. | emulated |
| HR 263 | 0x2A (0x27 is still old) | new | A write is acknowledged and does nothing. | 0-11 stored. | emulated |
| HR 268 | 0x25 (0x23 is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | 1-255, default 255; a ceiling on HR 103 (writing it lowers HR 103). | emulated |
| HR 269-274 | 0x26 | new | write refused (exception), a read gives 0 or repeats the value before it. | Start and end of three windows (hour low byte, minute high byte), defaults 00:00-23:59, 0-0, 0-0; used with HR 110 b14. | emulated |
| HR 275-276 | 0x2A (0x27 is still old) | new | A write is acknowledged and does nothing. | Forced discharge power in period 2 and 3, 0 to the rating; before, HR 82 served all three. | emulated |
| HR 275-280 | 0x2A (0x27 is still old) | when it applies | - | Not used while HR 179 b3 is on: the values of period 1 serve all periods. | emulated |
| HR 275-280, 337-342, 343-352 | 0x2A (0x27 is still old) | side effect | - | Saving the charge or discharge page on the inverter's screen writes the values of period 1 to periods 2 and 3. | static |
| HR 277-278 | 0x2A (0x27 is still old) | new | A write is acknowledged and does nothing. | Forced discharge stop voltage in period 2 and 3, 40.0-56.0 V, default 40.0 (period 1: HR 202). | emulated |
| HR 279-280 | 0x2A (0x27 is still old) | new | A write is acknowledged and does nothing. | Forced discharge stop SOC in period 2 and 3, 0-100, default 20 (period 1: HR 83). | emulated |
| HR 335 | 0x2A (0x27 is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | Any word is stored (bit field, open). | emulated |
| HR 335 b0-3 | 0x2A (0x27 is still old) | new | - | 3 with the CT chosen (HR 1 b0 = 1): the meter only monitors, the CT keeps the control. | static |
| HR 336 | 0x27 | new | write refused (exception), a read gives 0 or repeats the value before it. | 1-1000, default 1000. Sent to the DSP. | emulated |
| HR 336 | DSP 0x27 | new | The DSP doesn't get it. | Speed of a power ramp in 0.1 % of the rated power per second: each mains cycle adds HR 336 / (10 x grid frequency in 0.01 Hz) of it, starting at 200 W or more. Only with soft start on (HR 21 bit 6). The DSP takes 1-1000; 0 or a higher value acts as 1000. | emulated |
| HR 337-342 | 0x2A (0x27 is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | Charge first in period 2 and 3: power 337/338 (default 50), voltage 339/340 (48.0-59.0 V, default 56.0), SOC 341/342 (0-100). Period 1: HR 74, 201, 75. | emulated |
| HR 343-352 | 0x2A (0x27 is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | AC charge in period 2 and 3: power 343/344, start voltage 345/346 (40.0-54.0), end voltage 347/348 (42.0-59.0), start SOC 349/350 (0-90), end SOC 351/352 (6-101). Period 1: HR 66, 158, 159, 160, 67. On upgrade they get a copy of period 1. | emulated |
| HR 343-352 | 0x2A (0x27 is still old) | when it applies | - | Used only while HR 120 b1-3 is 2. With 0 or 1 the values of period 1 serve all periods. | emulated |
| HR 370-375 | 0x2A (0x27 is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | Three smart load windows, start and end (hour low byte, minute high byte), defaults 00:00-23:59, 0-0, 0-0. | emulated |
| HR 370-375 | 0x2A (0x27 is still old) | when it applies | - | They gate the battery and PV conditions of the smart load, not HR 179 b15 (on whenever there is grid). | emulated |
| HR 500-723 | 0x1E (0x1C is still old) | new | A read gives an exception. | Weekly schedule table, readable. A write is always refused here (the code refuses all of these numbers), and nothing uses the table. | emulated |
| HR 500-723 | 0x21 | new | Readable, every write refused, not used. | Writable with func 0x10, 8 registers at 500 + 8 × day; the blocks at 500, 556, 612, 668 are AC charge, charge first, forced discharge, peak shaving, 7 days each. One write holds two periods: [power low byte, SOC high byte], voltage, start, end. Values are checked: power 0-120 (peak shaving 0-254), SOC 6-100 / 0-100 / 0-100 / 10-100, voltage 42.0-59.0 / 48.0-59.0 / 40.0-56.0 / 40.1-59.0, start not after end. A read does not mirror the write: it gives each field for all 7 days in turn, and always from 500 (or 612) whatever the start number. The build of 2025-04-09 refuses an all-zero period, builds from 2025-04-29 take it to clear. | emulated |
| HR 724-849 | 0x1E (0x1C is still old) | new | Exception. | Not registers, but a read is answered with the content of the last reply; nothing is stored there. Exception again from 0x2A, in frames with a serial number. | emulated |
| HR 1000-1020 | 0x2A (0x27 is still old) | new | Exception. | Arc-fault board settings: 1000-1050 readable, 1000 and 1020 written singly, 1004-1017 by func 0x10 with exactly 14 registers. 1020 default 1. | emulated |
| HR 5000-5017 | 0x0E | new | A read and a write give an exception. | Per-pack battery percentages (5000-5015) and two more words (5016, 5017), written one by one with func 0x06, or with func 0x10 at start 5000 (up to 16) and 5016 (up to 2). A block from another start is refused. | emulated |
| HR 40068, 40251-40717, 41064-41176 | 0x20 | new | Exception. | SunSpec maps, read in the plain RTU frame at 40000-41193 and written at these numbers (scattered, see served2.json). | emulated |
| HR 40068, 40251-40717 | 0x23 (0x21 is still old) | moved | SunSpec writes at these numbers. | Gone from there. The map (models 1 and 701-714, with live values) is read at 50000-51124 in the plain RTU frame; the writable numbers are 50068 and 50279-51014, and these writes now change settings (HR 15, 21, 23-40, 42-63, 91, 96, 97, 110, 115, 121, 134, 136, 179, 181-191, 193). 41064-41193 stay. | emulated |
| HR 40718-41190 | 0x20 | side effect | A write is refused and changes nothing. | Danger: any plain RTU write (function 0x06) runs the save routine of the screen pages, even when it is answered with an error. Right after a start it clears HR 21 b9 (standby) and sets HR 179 to 0; HR 179 is saved. It does nothing once a settings page of the inverter's screen was opened. The same up to 0x2A. | emulated |
| HR 41065 | 0x26 | what it does | Writing 1 restarts the inverter. | It first clears HR 21 b9, so the inverter stays in standby after the restart. HR 11 b7 doesn't. | emulated |

### 18kPV: other differences

| register | from | what changed | before | since | proof |
|---|---|---|---|---|---|
| IR 6 b7 | 0x25 (0x23 is still old) | new | the ARM never sets bit 7 | set by the ARM while HR 1 b3 and HR 179 b12 are on and the arc-fault board gives no valid answer for 12-30 s; cleared by an answer. So: communication with the arc board lost | emulated |
| IR 6 | DSP 0x10 (0x0E is still old) | another quantity | Code 0x42 is set in one place. | Code 0x42 is set in a second place, too. The set of codes stays the same. | static |
| IR 6 b2-4 | DSP 0x20 | when it applies | The bits for the over-current trip inputs were not stored at a cycle-by-cycle trip. | Stored at every such trip, so they show the latest one. The codes 0x17-0x1C are given as before. | static |
| IR 13 | DSP 0x10 (0x0E is still old) | when it applies | One code tests an older internal flag bit. | It tests another bit. | static |
| IR 13 | DSP 0x2B (0x28 is still old) | another quantity | No code 4 in byte 0x10 of the record. | Code 4 added. | static |
| IR 26, 27 | 0x0E | when it applies | below 50 W reads 0 while HR 1 bit 0 is set | below 100 W reads 0 while HR 1 bit 0 is set | emulated |
| IR 36, 37, 56-59, 124-126, 171-173 | 0x0E | when it applies | energy is counted from 50 W of export, import, generator or load power | energy is counted from 100 W | emulated |
| IR 38, 39 | 0x25 (0x23 is still old) | another quantity | in the debug view, record 6 words 1 and 2 | no debug view of these two: always the bus voltages | emulated |
| IR 62 b1 | 0x25 (0x23 is still old) | new | the ARM never sets W001 | W001 is set without an answer of the arc board only in a factory test mode; in normal use the lost board shows in IR 6 b7 alone | emulated |
| IR 62-63 b22 | DSP 0x1E (0x1C is still old) | when it applies | Both chip variants test it when a power word is above 3000, or when another word isn't 0. | The Para375 images xx1E, xx1F, xx20, xx21 and both xx22 leave out the second way. The Para075 images keep it, and from xx23 on both variants have it again. | static |
| IR 76 | 0x21 | side effect | bits 0-1, set during a firmware transfer, stay set until a restart | an accepted write of HR 170 (locked by a service code) clears IR 76; other writes don't (build 20250429 and later, not 20250409) | emulated |
| IR 78 b9-11 | 0x1F | what it does | Not used by the App. | Chooses the kind of rapid-shutdown input on newer boards. | static |
| IR 78, 79 | DSP 0x17 | another quantity | Record 5 bytes 1-2 are a second battery voltage reading in 0.1 V, which the DSP compares with the first one (IR 107) before it closes the battery relay. | A packed word: bits 3-4 and 6-8 are hardware version pins, bits 9-11 a code from an analog input. App 0x17 and later serve it as IR 78. | static |
| IR 79 b8-15 | 0x16 (0x13 is still old) | another quantity | bit 7 of a flag byte | bit 0 of a flag byte | emulated |
| IR 79 b8-15 | 0x25 (0x23 is still old) | new | one flag bit | four more flag bits | emulated |
| IR 85-95 | 0x0E | when it applies | a brand block, not filled for brand 0x14 | brand 0x14 fills it too | emulated |
| IR 85-95 | 0x10 (0x0E is still old) | when it applies | brand 0x0D has a layout of its own; 0x15 and 1 use the general one | brand 1 uses the layout of brands 0, 5, 6, 0x12, 0x13; 0x15 that of 0x14; 0x0D the general one | emulated |
| IR 90 | 0x11 | when it applies | not filled for brand 0x11 | served for brand 0x11, but still 0: its CAN decoder never fills the source | emulated |
| IR 90 | 0x17 | when it applies | fixed source per brand | depends on a flag as well | emulated |
| IR 95 | 0x18 | when it applies | one source | another source for battery brand 0x1E and up | emulated |
| IR 139, 95 | DSP 0x17 | gone | Record 4 bytes 0x18-0x19 hold an echo of a config byte and a status byte. | The two bytes aren't sent (0x17-0x1C). From 0x1E they are back, byte 0x19 with other flags of the parallel system in its top bits. | static |
| IR 105 | 0x0E | another quantity | state of a file update of the inverter's own screen (0-6) | battery firmware update: 1 accepted and running, 3 refused, 2 no answer in time | emulated |
| IR 105 b5 | 0x2A (0x27 is still old) | new | 0 | set while the inverter is changing over to or from the grid | emulated |
| IR 113 b4-5 | 0x16 (0x13 is still old) | new | always 0 | the phase order value that the DSP reports (record 4 byte 10 bit 5), as stored next to the phase; HR 112 doesn't reach these bits | emulated |
| IR 131, 132 | 0x10 (0x0E is still old) | when it applies | split per leg for the two-leg versions only | single-leg form when HR 1 bit 3 = 0 and HR 0 bits 0-4 are not 11 | emulated |
| IR 142 | DSP 0x26 | accepted values | The two current references can go down to 0. | At least 0.6 A for output and 1.0 A for AC charging while the unit runs; from 0x27 AC charging has 0.4 A on the grid and 1.0 A on the generator. | emulated |
| IR 143 | DSP 0x10 (0x0E is still old) | unit or scale | The DSP divides the limit by 10 before it sends it, so it doesn't fit in the byte. | It divides by 100, so the byte is in A. | static |
| IR 144 | DSP 0x27 | another quantity | Discharge code 4 (battery current limit) comes from one place. | It comes from a second place too. No code is new at 0x27. DSP 0x2B adds 7 in the discharge byte: the power ramp of HR 21 b6. | emulated |
| IR 145 | DSP 0x12 (0x10 is still old) | another quantity | State frame byte 3 is two decimal digits: 10 times one sub-state plus another. | Only bit 7 is left, a flag of the parallel system. The low 7 bits are 0 in 0x12 and 0x16. | static |
| IR 145 | DSP 0x17 | another quantity | Bit 7 only. | Bits 0-6 are the sub-state digits again and bit 7 the flag, in all images from here on (and in the xx04 line). | static |
| IR 146 | DSP 0x20 | another quantity | An internal flag word of the DSP (0x17-0x1F). | A counter. It goes up by one each time one status input pin of the DSP changes. | static |
| IR 148 | 0x20 | new | 0 | record 5 bytes 16-17 | emulated |
| IR 148 | DSP 0x20 | another quantity | Low word of an internal 32-bit state word. No App up to 0x1F serves it. | High byte: reason code 1-12 why the unit doesn't accept the grid or the generator. Low byte: code 1-6 from the relay sequence. | static |
| IR 149 | 0x21 | new | 0 | result flags for the update of the LCD's own files, one per file; a holding-register write clears them (b13 from 23, b10 and b14 from 2A) | emulated |
| IR 150 | 0x25 (0x23 is still old) | new | 0 | trouble flags of a firmware update | emulated |
| IR 171-173 | 0x1E (0x1C is still old) | where it comes from | load energy from the older IR 170 formula | follows the new IR 170 formula; the counting code is the same | inferred |
| IR 174-183 | 0x1E (0x1C is still old) | gone | debug view (switched on by a holding-register write): ten words of record 7 | debug view reads 0; the words are now parallel-group powers for the display, the cloud, IR 24 and later IR 114 and 170 | emulated |
| IR 174-185 | DSP 0x0E (0x09 is still old) | another quantity | Record 7 is a snapshot of measured values, taken when one event of the relay code happens. | Record 7 holds the voltage pairs and the step number of the relay self-test. | static |
| IR 183 | 0x2A (0x27 is still old) | another quantity | debug view: 0 | debug view: a generator start flag word | emulated |
| IR 184, 185 | 0x2A (0x27 is still old) | gone | debug view: record 7 bytes 21-24 | debug view has no writer: 0 | emulated |
| IR 185 b8-15 | 0x1E (0x1C is still old) | new | 0 | b8: the fifth fan doesn't turn (some models only) | emulated |
| IR 185 b0-7 | 0x26 | when it applies | Fan speed: starts at 75 °C (30 %) or 50 % load (40 %), 100 % from 95 °C or 75 % load, stops at 65 °C and 40 % load | Starts at 65 °C (10 %) or 50 % load (10 %), 100 % from 80 °C or 100 % load, stops below 55 °C and 40 % load. IR 65 counts 10 °C lower than IR 64, 66 and 108 | emulated |
| HR 1 b9 | 0x1E (0x1C is still old) | what it does | From 0x1C on it slows the polling of the meter (see 0x1C); no use with a WattNode meter. | Used by the ARM: shorter waits in the set-up of a WattNode meter. | emulated |
| HR 1 b0 | DSP 0x26 | what it does | The control uses the last measurement. | With a CT on models that aren't US split-phase it uses averaged values. | static |
| HR 11 b1 | 0x2A (0x27 is still old) | side effect | Factory reset. | Also restores the new period 2/3 settings. | emulated |
| HR 20 | DSP 0x2B (0x28 is still old) | gone | The DSP reads it, but each value gives the same result. | The DSP doesn't read it. | static |
| HR 25-28, 54-58, 96, 115, 134, 183, 189 | 0x13 (0x11 is still old) | default | LUMA (HR 203 = 5 with HR 1 b3 set) loads a near copy of the UL 1741 table (HR 27 49.50 Hz, 28 50.10, 115 50.04, 134 49.96). | LUMA has a table of its own: HR 26 264.0 V, 27 48.50 Hz, 28 51.20 Hz, 57 252.0 V, 115 60.25, 134 59.96. | emulated |
| HR 25-26, 55-58, 181-182, 185 | 0x21 | default | Grid type 5 (HR 205 = 5) loads HR 25 190.7 V, 26 218.4 V and matching voltages. | 209.4 V, 256.0 V, and the voltages of HR 55-58, 181, 182, 185 raised in proportion. | emulated |
| HR 25-30, 42, 43 | 0x26 | when it applies | The limits are always checked. | The checks are skipped while HR 18 isn't 0. | emulated |
| HR 29-30, 33-34, 37-38, 41 | 0x23 (0x21 is still old) | default | Grid type 5: HR 29 183.0 V, 30 228.8 V, 33/37 104.0, 34/38 249.6. | 193.5, 241.9, 109.9 and 263.9 V. | emulated |
| HR 29-30, 37-40 | DSP 0x1B (0x19 is still old) | what it does | Compared with the total grid voltage only. | A check of each 120 V leg is in the code too, but a reversed condition keeps it off. It works from 0x2B on. | emulated |
| HR 31-33, 35-37, 39-40, 42-43, 46-58, 96, 183 | 0x1B (0x19 is still old) | default | LUMA: HR 42/43 49.20/50.50 Hz, HR 46/47 47.50/51.50 Hz. | LUMA: HR 42/43 48.50/51.20, 46/47 47.00/52.00 Hz, new trip times, volt-watt words back to the older ones. | emulated |
| HR 31-40, 44-53 | DSP 0x23 | when it applies | Trips are immediate while the frequency reads 0. | The times are worked out with 40 Hz then. | emulated |
| HR 100 | 0x25 (0x23 is still old) | when it applies | Without effect while discharge goes by SOC (HR 179 b10 = 0). | With brand code 4 (HR 19 bits 9-12) it also cuts off by voltage while discharge goes by SOC, until the voltage is 2.0 V higher. | emulated |
| HR 107 | 0x26 | default | 55.0. | 60.0. | emulated |
| HR 109 | 0x26 | default | 40.0. | 50.0. | emulated |
| HR 110 b8-9 | 0x17 | what it does | Stored, not used by the ARM. | Write handlers and the factory reset set or clear them by themselves; no ARM routine acts on them. The DSP tests them from 0x16. | emulated |
| HR 110 b10 | 0x1B (0x19 is still old) | what it does | Stored, not used by the ARM. | Used, and driven by HR 241. | emulated |
| HR 110 b15 | 0x1E (0x1C is still old) | side effect | Stored, not used by the ARM. | The ARM clears it when the DSP (0x1D or later) reports a GridBOSS. | emulated |
| HR 110 b0 | 0x2A (0x27 is still old) | what it does | Stored, no ARM user. | Shown on the inverter's own screen. No ARM routine acts on it. | emulated |
| HR 112 b6 | DSP 0x16 (0x12 is still old) | new | Not tested. | Changes how the units of a three-phase or two-leg parallel system add up their power. | static |
| HR 113 b6-7 | 0x16 (0x13 is still old) | what it does | Stored, not used by the ARM. | Set by the ARM itself from one bit that the DSP reports (record 4 byte 10), probably the phase order: a change clears the phase found before. HR 113 doesn't show them, IR 113 b4-5 does. | emulated |
| HR 118 | 0x13 (0x11 is still old) | accepted values | Top 53.9 V. | Top 52.9 V, only because it follows the new default of HR 99. | emulated |
| HR 123 b0 | DSP 0x28 | what it does | - | In the PV source test mode the battery discharge skips its soft start. | emulated |
| HR 139-143, 145, 147-149, 153-154, 156-157, 161-168, 171-175, 178, 199-200, 224, 235, 244-251, 255, 264-267 | 0x26 | when it applies | A write is refused. | A write is acknowledged and does nothing; a read gives 0. No setting is behind these numbers. | emulated |
| HR 144 | 0x13 (0x11 is still old) | accepted values | 50.0-56.0 V. | 50.0-55.0 V, only because it follows the new default of HR 99. | emulated |
| HR 169 | 0x1F | accepted values | Must be at least HR 100 by a register write, on 0x1E too. | No change for a register write. Only the check of the inverter's own screen changed. | emulated |
| HR 176 | DSP 0x12 (0x10 is still old) | what it does | App 0x0A-0x0E sends HR 176 in block 3 bytes 0x18-0x19, and DSP 0x0E and 0x10 use them as the limit of the AC input power. | The DSP still uses them so, but the App sends HR 177 there by then. Newer Apps fold HR 176 into the peak-shaving byte. | emulated |
| HR 177 | 0x18 | what it does | Only sent to the DSP. | The ARM also uses it for the generator overload warning. | emulated |
| HR 179 b3 | 0x11 | what it does | Stored, not used by the ARM. | Used by the forced-discharge routine of the ARM (the setting for export of PV power only). | emulated |
| HR 179 b8 | 0x18 | what it does | Stored, not used by the ARM. | Used by two routines of the ARM that also test the generator and HR 110 b2. | emulated |
| HR 179 b4, b6 | 0x23 (0x21 is still old) | where it comes from | Stored, not used by the ARM. | Mirrored into the unit's SunSpec registers, from where they can also be written (read). | emulated |
| HR 179 b2 | 0x25 (0x23 is still old) | what it does | Stored, not used by the ARM. | Clears the arc fault and then itself, on 0x25 and 0x26. Bit 5 is still only stored. | emulated |
| HR 180 | 0x0D (0x0A is still old) | what it does | The ARM compares the arc signal with it. | Stored and read back, but nothing on the ARM uses it, up to 0x23. | emulated |
| HR 180 | 0x25 (0x23 is still old) | what it does | No ARM user. | The ARM compares the arc words with it again, without any effect: W002 isn't set. | emulated |
| HR 206 | 0x17 | what it does | Stored, no ARM user. | Sent to the DSP. No other ARM use was found. | emulated |
| HR 206 | DSP 0x1E (0x1C is still old) | what it does | Discharging starts at 100 W below the limit, charging is held back to stay 200 W below, and values under 0.2 kW act as 0.2 kW. | Discharging starts at 200 W below, charging is held back to stay 400 W below, and values under 0.4 kW act as 0.4 kW. | emulated |
| HR 218 | 0x1F | accepted values | 11-100 (above HR 125 by one). | 10-100: equal to the partner is now allowed. | emulated |
| HR 222 | 0x0E | accepted values | 40.0-54.0 V. | Top is one count below HR 223 (53.9 V with the default). | emulated |
| HR 222 | 0x2A (0x27 is still old) | accepted values | Top 59.5 V. | Top 59.4 V. | emulated |
| HR 225 | 0x16 (0x13 is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | Any word is stored. No ARM user and not sent to the DSP on any version (purpose in open). | emulated |
| HR 226 b13 | 0x26 | what it does | Stored, not used. | Used by the ARM: with lead-acid, the charge voltage follows the battery temperature. | emulated |
| HR 226 b4 | 0x2A (0x27 is still old) | what it does | Stored, no ARM user. | No change: sent to the DSP as before, no ARM routine acts on it. | emulated |
| HR 226 b4 | DSP 0x17 | new | The DSP doesn't get HR 226. | Closes a relay output on the master of a parallel system or a single unit, by its name the one that joins neutral and earth. Only while the grid relay is open, and only on boards made for it. | static |
| HR 233 b11 | 0x20 | what it does | Stored, not used. | On one variant of HR 19 the display port is a Modbus RTU slave at 19200 baud. Chosen at the start; from the 0x21 build of 2025-04-29 on it changes at once. | static |
| HR 233 b4-7 | DSP 0x20 | what it does | Value 2 is tested by the DSP only. | On power boards up to revision 1 value 2 also lets the App order the relay of the port. | static |
| HR 243 | 0x1E (0x1C is still old) | new | write refused (exception), a read gives 0 or repeats the value before it. | A write is acknowledged and not stored; no use. | emulated |
| HR 244 | 0x2A (0x27 is still old) | when it applies | Reads 0. | Changes with HR 78, though no setting is behind it. Ignore it. | emulated |
| HR 252 | 0x21 | accepted values | Under 50 acknowledged and not stored. | Under 50 refused. | emulated |
| HR 260 | 0x2A (0x27 is still old) | what it does | Only sent to the DSP. | Also the PV voltage limit in the unit's self-check (0x0806ad34): above it, that step fails. | emulated |
| HR 261 | DSP 0x2B (0x28 is still old) | what it does | - | Also the time between the two phases of the factory burn-in. | static |
| HR 262 | 0x21 | new | write refused (exception), a read gives 0 or repeats the value before it. | Only 0 is accepted. | emulated |
| HR 263 | 0x26 | when it applies | A write is refused. | A write is acknowledged and does nothing. | emulated |
| HR 264-266 | 0x27 | when it applies | The same registers from 0x23 on, but filled only at a start after HR 11 b8 (with the service code) has cleared them; otherwise a read gives 0. A write is acknowledged and does nothing. | Date and time of the first start. A write is still ignored. | emulated |
| HR 275-280 | 0x27 | when it applies | A write is refused. | A write is acknowledged and does nothing yet (279 and 280 refuse a low byte above 100). | emulated |
| HR 1100-1115 | 0x27 | new | Exception. | Writes accepted at 1100-1110 and 1113-1115 but the numbers are not readable yet. Not saved. | emulated |
| HR 1100-1116 | 0x2A (0x27 is still old) | new | Writable, not readable. | Also readable (1100-1199). Not saved. A debug console of the DSP (docs/75). | emulated |
| HR 4127-4128 | 0x17 | when it applies | 0, 1 and 50 accepted. | These values are refused; the handler has a new body that needs a live measurement. | emulated |
| HR 5039 | 0x2A (0x27 is still old) | gone | A read is answered (from 0x0E). | Exception. | emulated |
| HR 41069, 41133 | 0x21 | accepted values | 0-1 and 0-2. | 0-2 (AC charge type) and 0-4 (current transformer ratio, as HR 110). | emulated |
| HR 41193 | 0x21 | new | Exception. | A write is accepted. | emulated |

### 18kPV: not proven

| register | what is missing |
|---|---|
| IR 6 | The bits and codes are listed for App 0x1B and DSP 0x1C (docs/74). Bits 2-4 come from the DSP (record 5 byte 9 bits 0-2); what sets them there isn't found. On DSP 0x2B, 1881 of 1950 random cases gave the same code as on 0x1C and none a new one. |
| IR 79 b8-15, 105, 148, 149, 185 | The bits are listed in docs/74, partly on App 0x2A only. docs/76 has the codes of IR 148. |
| IR 80-84, 96-106 | new BMS protocol variants at 0x10/0x11, 0x23 and 0x25 change what a given battery brand fills in; not compared brand by brand. IR 80 at 0x26 and 0x27 also has changed writers that weren't separated from that |
| HR 225 | The password of a protected page of the screen (docs/75). The comparison was run on 0x2A and read on 0x1B and 0x27. |
| HR 231 | Run-time word sent to the DSP on 0x1C only, b0 clears itself. For bit 0 on the DSP see the change at DSP 0x1C. |
| HR 335 b4-15 | Stored; a factory reset clears b4 and b5. No function follows them on 0x2A. b0-3 choose what the meter port is for (docs/75), codes 1 and 2 open. |
| HR 226 b11-12 | On 0x2A a two-bit field that matters with a GridBOSS: 0 = AC couple follows the GridBOSS, not 0 = it uses this unit's own HR 220-223. The names of 1-3 aren't known. |
| HR 11 b8 | On 0x2A it clears the first-start date (HR 264-266), after a check that isn't traced (docs/75). |
| HR 1004-1017 | Settings of the arc-fault board, passed on. What each word means is the maker's (docs/75). |
| HR 1100-1107 | Trigger and signals of the DSP's debug console (docs/75). Which signal each number stands for isn't traced. |
| HR 4127-4128 | New handler code from 0x17 needs a live measurement; the accepted band was not found by emulation. |
| HR 0 b5-7, 1 b3, 11, 17-19, 170 | The code depends on the unit serial number. Only the condition was established; the calculation was not reproduced and nothing was tried on a live unit. |
| HR 668-723 | With HR 233 b3 on, the daily windows are ignored (run for AC charge, charge first and forced discharge). For peak shaving this was only read. |
| HR 40000-41193, 50000-51014 | Accepted numbers proven per version; the mapping of each SunSpec number to a setting was only sampled. |
| IR 80, 83, 85-96, 77, 56-59 | The bits are listed for App 0x1B (docs/72, docs/74). The DSP side is the same except for bits added at 0x1E, which weren't listed one by one. IR 85-94 depend on the battery brand, and brands whose firmware we don't have stay open. |
| IR 14, 21, 22 | They were compared statement by statement, and the decompiler renames enough that a small change of a condition could have been missed. |
| HR 231 | App 0x1C sends it in block 7; from App 0x1E the bytes are flags of the ARM. Bit 0 clears the export lock (see the change at DSP 0x1C); no use of the other bits was found. |

## 6000XP

Reference: `ccaa-xx12xx_comm_250806`. Checked: App 0A, 0B, 0C, 0D, 10, 12, 14, 15; DSP 0A, 0B, 0C, 0D, 0E, 11, 12, 14, 15.

### 6000XP: what a client must handle

| register | from | what changed | before | since | proof |
|---|---|---|---|---|---|
| IR 4, 5, 95, 97 | 0x12 (0x10 is still old) | when it applies | for lithium brand codes 30 and 31 as for the other brands | for codes 30 and 31 the App estimates them itself, as it does for lead-acid | emulated |
| IR 5, 81-106, 5000-5126 | 0x10 (0x0D is still old) | another quantity | brand 19 is not decoded on CAN: SOC, limits, currents and pack data stay 0. Over RS485 it is read, with an older register map | brand 19 is decoded on CAN with the standard layout, and read over RS485 with a new register map | emulated |
| IR 5 b8-15 | 0x12 (0x10 is still old) | another quantity | 0 | SOH | emulated |
| IR 5 b0-7 | 0x14 (0x12 is still old) | when it applies | own SOC estimate (brand codes 30 and 31) reaches empty below 46.01 V | below 45.01 V | emulated |
| IR 5, 81-106 | 0x15 | where it comes from | brand code 22 has a CAN protocol of its own | brand code 22 uses the standard protocol, and its packs fill the pack table | emulated |
| IR 6 b1, 61 b3 | DSP 0x0E | when it applies | E019 after 5 samples, one bus half at 247.6 V. | The main bus after 10 samples, one half at 250.0 V after 40, the half only on hardware variant 2 or more. | emulated |
| IR 10 | DSP 0x0E | when it applies | Off-grid from the battery (state 0x40), a charge power up to 20 W is reported as 0. | It is reported as it is while AC couple is enabled (HR 179 bit 11). | emulated |
| IR 11 | 0x10 (0x0D is still old) | when it applies | battery discharge power served in state 0x11 | 0 in state 0x11 while solar is producing and the battery power is small (raw above -500) | emulated |
| IR 14 | DSP 0x0E | when it applies | Bits 13 and 14 follow the grid input and the generator input. | Bits 13 and 14 are also set while a sleeping battery is being woken (IR 90 b8), once the start delay is over. Bit 10 is cleared while HR 179 bit 8 is on. | emulated |
| IR 14 b10 | DSP 0x12 | when it applies | The DSP's wish to charge from the generator. | Never set any more. | static |
| IR 22 b0-3 | DSP 0x0C | another quantity | Hardware variant, 8 to 11 with board codes 7 to 9. | 1 or 2 with these boards. | emulated |
| IR 22 | DSP 0x11 (0x0E is still old) | new | The code 0x606x doesn't occur. | New code 0x606x: overload. The average inverter output was above 6600 VA for 30000 mains cycles (500 s at 60 Hz) off-grid. The unit locks out. | emulated |
| IR 25, 131, 132 | 0x0D | when it applies | in battery states 0x40, 0x80 and 0x88 a negative DSP power is served as its absolute value | a negative power is served as 0 (IR 24, 129 and 130 follow in rare cases) | emulated |
| IR 26, 27, 201, 202 | 0x10 (0x0D is still old) | when it applies | AC-couple power left out | with AC couple engaged, export (26, seldom 201 and 202) includes it and import (27) has it subtracted | emulated |
| IR 61 b4 | DSP 0x0E | when it applies | E020 at start: 10.0 V on the output in 5 of 11 readings. | 20.0 V in 13 of 25 readings. A new check of the generator port relay raises it too. | emulated |
| IR 61 b2 | DSP 0x12 | when it applies | E018 after 0.56 s without the App. | About 25 s when the App has asked for it, which App 0x12 does before it restarts after its update. | static |
| IR 62 b15, 535 b8 | DSP 0x0E | when it applies | The battery input signal counts after 5 passes. | After 100 passes (2 s), and a measured battery voltage overrides a missing signal. | static |
| IR 63 b3 | DSP 0x0E | when it applies | Raised when the generator voltage is present but its frequency isn't valid. | Raised too when the phase order that the unit measures on a three-phase grid differs from its setting. | emulated |
| IR 65, 535 b15 | DSP 0x0B | when it applies | No charge limit by temperature or time. | The charge limit falls from 56 C on (IR 65) to at least 100 A. After 90000 mains cycles above 110 A it is 100 A, shown by IR 535 b15. From DSP 0x0C only on hardware variants 0 and 1. | emulated |
| IR 71-75, 210-212, 232-235, 583-589 | 0x12 (0x10 is still old) | new | not served: reads 0, writes get exception 2 | as documented for 0x12: AutoTest (71-75), powers (211, 212), smart load (232-235), engineering words | emulated |
| IR 77 b0-2 | 0x0D | another quantity | b0 = AC input is the generator (values 0 and 1 only) | b0 the same, b1 and b2 = AC couple enabled (HR 179 b11) and engaged | emulated |
| IR 77 b1-2 | 0x10 (0x0D is still old) | when it applies | b1 and b2 both = AC couple engaged | b1 only while the AC-couple power is not 0; b2 = engaged. Engaging on grid also needs HR 21 b15. | emulated |
| IR 77 b3-5 | 0x12 (0x10 is still old) | another quantity | always 0 | b3, b4 = smart load flow and engaged, b5 a new status bit | emulated |
| IR 79, 5000-5126 | 0x0C | another quantity | Packs in the order in which their messages arrive, the first at IR 5000. | Pack n at IR 5000 + 30 n by its address, so pack 1 at 5030; IR 5000-5029 read 0. IR 79 follows from the highest address. | emulated |
| IR 80 | 0x0C | another quantity | battery type and brand in the low byte (brand x4 + type), communication byte in the high byte | b0-1 = HR 0 b8-9 (type), b2-6 = HR 0 b10-14 (brand), b8-9 two status bits, b10 set | emulated |
| IR 81-82, 98 | 0x0C | unit or scale | IR 81 and 82 are served in 0.01 A | In 0.1 A | emulated |
| IR 81-82 | 0x12 (0x10 is still old) | when it applies | ramp towards the BMS's limits | brand codes 30 and 31 also get a worked-out target, lead-acid needs a detected battery, and a change of brand restarts the ramp | emulated |
| IR 81-82 | 0x14 (0x12 is still old) | when it applies | for brand codes 30 and 31 the current falls in a line from 1.0 V under the charge voltage limit to 10 % at the limit | from 2.0 V under it to 10 % at 1.0 V under it; other brands keep 1.0 V | emulated |
| IR 87 b0-7 | 0x10 (0x0D is still old) | where it comes from | a raw request byte of the battery | the App's own summary of the battery's request flags (0x01 and 0x02 charge and discharge allowed, 0x10 and 0x20 forced charge). Default brands with standard CAN; the case of brands 0, 1 and 6 with the second protocol keeps the raw byte. | emulated |
| IR 94 b2, 90 b10 | DSP 0x0D | when it applies | Bypass needs IR 90 b12. | Bypass needs IR 94 b2 set and IR 90 b10 clear; IR 90 b12 is no longer needed. | emulated |
| IR 90-93 | DSP 0x0E | when it applies | IR 90 bits 2 and 3 say that export is held at zero for 100 passes after PV1 or PV2 has appeared. | IR 90 bits 2 and 3 say which leg of the grid or generator is connected. The old use moved to an internal word. More bits of IR 90-93 change their conditions at DSP 0x0E, 0x11, 0x12 and 0x14. | emulated |
| IR 90 b9 | DSP 0x12 | when it applies | Set when settings groups 0-7 have come, from any App. | Also needs group 9, which only App 0x12 and newer send. DSP 0x14 and 0x15 also need group 8, from App 0x14 or newer. Without the bit the unit stays in standby. | emulated |
| IR 93 b3-4 | DSP 0x0D | when it applies | Stay set while the zero crossings are missing. | Come up again and again for about 1.1 ms. | emulated |
| IR 94 b4, 589 b0 | DSP 0x12 | when it applies | In an AC First window surplus power charges the battery. | With at most 50 W while IR 589 b0 is 0. The App sets it as long as the battery is below HR 201 or HR 75. | emulated |
| IR 95 b0 | DSP 0x14 (0x12 is still old) | when it applies | A BMS that forbids charging, reports 100 % or a charge limit of 0 always blocks charging. | Only while the link to the BMS is alive. | emulated |
| IR 98 | 0x0C | unit or scale | BMS current in 0.01 A (a battery that reports 12.3 A reads 1230; 16 bits wrap above 327 A) | 0.1 A (12.3 A reads 123) | emulated |
| IR 144 | 0x0D | when it applies | An arc is reported whenever the reading passes its limit, whatever HR 17 | HR 17 b0 = 1 switches the report off: IR 144 stays 0 | emulated |
| IR 153, 555, 556 | 0x0D | new | not served: reads 0, writes get exception 2 | IR 153 AC-couple power; IR 555 and 556 from DSP tag 1 and tag 2 offsets 41-44 | emulated |
| IR 153 | 0x10 (0x0D is still old) | when it applies | filled only when two internal status bits are set | filled when one of them (engaged) is set | emulated |
| IR 153, 232-234 | DSP 0x0E | new | The DSP doesn't send the AC couple / Smart Load power, so these registers can't rise above 0 with an older DSP, whatever the App version. | The DSP sends the power of the AC couple or Smart Load port (record 3, offset 0x2b, 32 bits). It is filled from the same two per-leg powers that the DSP also subtracts or adds elsewhere. | emulated |
| IR 170, 174, 213, 582 | 0x10 (0x0D is still old) | new | not served: reads 0, writes get exception 2 | load power, status bits, an energy word, and a byte of the solar charger's frame | emulated |
| IR 193-196 | 0x0C | new | not served: reads 0, writes get exception 2 | L1-N and L2-N voltages of grid (193, 194) and generator (195, 196), from DSP tag 11 | emulated |
| IR 197-204 | 0x0C | new | not served: reads 0, writes get exception 2 | the eight power words that 0x12 serves, in the same order on every version since | emulated |
| IR 557 | 0x14 (0x12 is still old) | new | not served: reads 0, writes get exception 2 | one status byte | emulated |
| IR 581 | 0x0C | new | not served: reads 0, writes get exception 2 | status word | emulated |
| HR 0 b8-9 | 0x0C | side effect | a change of battery type reloads HR 99 and 120 | also reloads HR 147 (and HR 204) from the capacity code | emulated |
| HR 0 b0-4 | 0x0D | accepted values | grid standard 0-2 | 0-16 | emulated |
| HR 0 b5-7 | 0x10 (0x0D is still old) | accepted values | power rating 1-6 | 1-7 | emulated |
| HR 0 b0-4 | 0x10 (0x0D is still old) | side effect | grid standards 3 and 4 set nothing | standards 3 and 4 also set HR 90 = 127 and HR 91 = 60 | emulated |
| HR 0 | 0x10 (0x0D is still old) | side effect | Any change brings back all factory settings. | A new grid standard or rating resets only the grid settings and rating, a new battery type or brand only charge voltage, control mode and capacity. | emulated |
| HR 0 | 0x12 (0x10 is still old) | default | default 0x8A80 (brand code 2) | default 0x9A80 (brand code 6) | emulated |
| HR 0 b0-4 | 0x12 (0x10 is still old) | side effect | grid standard 8 sets no protection limits | standard 8 loads HR 27, 28, 31-33, 36 and 42-49. A write of rating code 6 or 7 sets HR 176 = 90 or 95. | emulated |
| HR 0 b8-14 | 0x12 (0x10 is still old) | side effect | A change of battery type or brand leaves the battery warning (IR 62 b4) on. | The change clears it. | static |
| HR 0 b0-4 | 0x14 (0x12 is still old) | side effect | standards 1, 3, 4 and 5 leave HR 21, 23, 24, 110 b10, 103 and 226 alone | standards 3 and 4 set HR 23 and 24 to 30 and 180 (emulated); 5 sets HR 226 b4; 1 clears HR 21 b15, HR 110 b10 and HR 103 (static) | emulated |
| HR 0 b8-9 | DSP 0x11 (0x0E is still old) | when it applies | The DSP takes the type from every App. | The DSP takes the battery type only with format number 0-5: App 0x0A-0x10. With App 0x12, 0x14 or 0x15 (number 8) it stays at the type it starts with, 1 (lead-acid), whatever HR 0 says. The cut-off voltages then fall under load (1.2 V from 20 %, 3.6 V from 50 %). | emulated |
| HR 0 b8-9 | DSP 0x12 | when it applies | DSP 0x11 takes it with number 0-5. | The DSP takes the battery type only with format number 0-4 or 8. In practice App 0x12, 0x14 and 0x15, because the DSP doesn't leave standby with an older App (see IR 90 b9). | emulated |
| HR 0 b15 | DSP 0x15 | what it does | DSP 0x14: 1 (the default) switches off the wait of HR 23 and 24 | DSP 0x15 doesn't look at it for the wait | emulated |
| HR 1 | 0x10 (0x0D is still old) | default | default 3 | default 11 (b3 set: split-phase readings) | emulated |
| HR 1 b3 | DSP 0x11 (0x0E is still old) | what it does | The DSP doesn't read it. DSP 0x0E always accepts a grid or generator with one good 120 V leg. | 1 (the default from App 0x10) allows a grid or generator with only one good leg. With 0, or with App 0x0D and older, which don't send it, such a source counts as absent. | emulated |
| HR 11 b1 | 0x10 (0x0D is still old) | side effect | A factory reset brings back every setting. | HR 17 b1, 19, 225, 226 b5-6 and 229 are kept, and HR 23 outside grid standard 1. | emulated |
| HR 11 b8, 264-266 | 0x14 (0x12 is still old) | side effect | HR 11 b8 does nothing. | It blanks the date of first use (HR 264-266), which is saved again after the next restart. | emulated |
| HR 15 | 0x0C | side effect | The answer to an address change already uses the new address. | The answer still uses the old address. | static |
| HR 16 | 0x0C | accepted values | writable, 0-1 | writes get exception 2; still readable | emulated |
| HR 19 | 0x10 (0x0D is still old) | accepted values | any word acknowledged, nothing stored, reads 38 | b0, b1, b3 and b6 must be 0. Low nibble 0 reads back 38, low nibble 4 reads back 2086. Goes to the DSP in config block 0. | emulated |
| HR 19 | 0x15 | accepted values | b0, b1, b3 and b6 must be 0 | b4 and b5 must be 0 too | emulated |
| HR 21 b10 | 0x0D | what it does | stored, whatever bit 11 is | Stored too, but not together with bit 11: when both are written, the one that was already on is dropped. | emulated |
| HR 21 b15 | 0x10 (0x0D is still old) | accepted values | Refused in grid standard 1. | Accepted in every grid standard. | emulated |
| HR 21 b9 | DSP 0x0D | what it does | 0 (standby) also opens the bypass, so the output is dead. | In standby the bypass stays closed when grid or generator is there, so the output is live. Only HR 21 b0 = 0 keeps it dead. | emulated |
| HR 21 b15 | DSP 0x11 (0x0E is still old) | what it does | Only the feed-in power depends on it. | With AC couple enabled it also decides whether the AC couple port stays connected while the grid is there. | emulated |
| HR 21 b12 | DSP 0x14 (0x12 is still old) | when it applies | The PV insulation check is asked for only in standby. | Also in bypass, and PV start from bypass waits for it. | static |
| HR 23, 25-40, 42-45 | 0x0D | new | not served: reads 0, writes get exception 2 | grid connection and protection settings. Defaults: 23=30, 25=1955, 26=2530, 27=4700, 28=5050, 29=1955, 30=2530, 31=500, 32=2000, 33=1150, 34=2645, 35=10, 36=100, 37=0, 38=2760, 39=0, 40=8, 42=4700, 43=5200, 44=10, 45=215 | emulated |
| HR 23 | 0x10 (0x0D is still old) | side effect | Every grid standard sets it to 30 s. | Only standard 1 sets it to 30 s; the others keep the value, until 0x14. | emulated |
| HR 23, 24 | 0x15 | accepted values | 1-255 s, defaults 30 and 60, pushed as bytes | 1-65535 s, defaults 1 and 1 (standards 8 and 16: 30 and 60; 3 and 4: 30 and 180), pushed as words | emulated |
| HR 23, 24 | DSP 0x14 (0x12 is still old) | what it does | The DSP doesn't get them. | With HR 0 bits 0-4 = 3 or 4 the DSP waits before it goes on grid: HR 23 seconds after a start or a grid outage, HR 24 seconds when it had been on grid and the grid voltage stayed. DSP 0x14 does so only with HR 0 bit 15 = 0; it is 1 by default, and then there is no wait. DSP 0x15 ignores bit 15 | emulated |
| HR 23, 24 | DSP 0x15 | where it comes from | The DSP takes them as two single bytes, as App 0x14 sends them. | The DSP takes them as two 16-bit words, as App 0x15 sends them. App and DSP have to match: DSP 0x15 with App 0x14 and DSP 0x14 with App 0x15 start, but wait the wrong time in grid standards 3 and 4. Values above 1310 s overflow and give a much shorter wait. | emulated |
| HR 24 | 0x0D | another quantity | a 0-100 percent byte (it lives on as HR 604) | ReconnectTime, 1-255 s, default 60 | emulated |
| HR 46-53 | 0x12 (0x10 is still old) | new | not served: reads 0, writes get exception 2 | second frequency limits and times: 46 and 50 4501-5999, 47 and 51 5001-6499, others any; default 0 | emulated |
| HR 59-63 | 0x0D | new | not served: reads 0, writes get exception 2 | reactive power settings: 59 0-6, 60 0-100 (100), 61 0-60, 62 750-1000 or 1750-2000 (1000), 63 0-1000 (100) | emulated |
| HR 64-66 | 0x0C | what it does | 0-100, stored | any word is acknowledged and nothing is stored | emulated |
| HR 67, 74-89 | 0x0D | gone | served | reads 0, writes get exception 2 (HR 75 comes back with another meaning at 0x12, HR 82-89 at 0x14) | emulated |
| HR 120 b1-3, 67 | 0x0D | what it does | Time-controlled AC charging ends at the SOC in HR 67. | It runs through the whole window. | static |
| HR 74-89 | 0x0C | accepted values | writable (percent limits 74, 75, 82, 83 and time words 76-81, 84-89), stored, but nothing uses them | writes get exception 2; still readable | emulated |
| HR 75, 98, 201, 234, 237, 253, 254, 256-259, 606 | 0x12 (0x10 is still old) | new | not served: reads 0, writes get exception 2 | 75 1-101 (101), 98 read-only, 201 400-595 (595), 234 any, 237 0-255, 253 2-100 (10), 254 10-250 (30), 256-259 time words, 606 0-255 | emulated |
| HR 75, 201 | 0x14 (0x12 is still old) | when it applies | They act in every grid standard. | Ignored in grid standards 1 and 5. | static |
| HR 82-89 | 0x14 (0x12 is still old) | new | not served: reads 0, writes get exception 2 | 82 0-50 (at most a hundredth of the rating), 83 15-100 (15, not below HR 105), 84-89 time words | emulated |
| HR 83, 202 | 0x14 (0x12 is still old) | when it applies | HR 83 doesn't check HR 105. | HR 83 starts at HR 105 and HR 202 at HR 169. | emulated |
| HR 90 | 0x0D | accepted values | 200, 208, 220, 230-240 | 127 as well | emulated |
| HR 90, 102 | 0x0D | when it applies | HR 102 goes up to 140 A at rating code 6, whatever the voltage. | At 200 V (HR 90) up to 125 A. | emulated |
| HR 90 | DSP 0x0E | accepted values | 127 V isn't known, 115.0 V is used for it. | 127.0 V per leg is used. | static |
| HR 90 | DSP 0x14 (0x12 is still old) | what it does | The voltage between the legs counts as twice one leg. | 1.732 times one leg at the 208 V and 127/220 V settings. | emulated |
| HR 99, 149 | 0x12 (0x10 is still old) | accepted values | 50.0-59.0 V | 48.0-59.0 V | emulated |
| HR 100 | 0x0B | accepted values | up to 50.0 V (also in 0x0B build com_2) | up to 56.0 V, in 0x0B build 6 and later | emulated |
| HR 100, 125 | 0x0B | what it does | 0x0A and 0x0B com_2: with HR 125 = 15 the SOC cut-off starts at 10 % and ends at 15 %; with 8 at 5 and 8 % | 0x0B build 6 on: one lower to start and one higher to end (15: 9 % and 16 %; 8: 4 % and 9 %). The voltage part didn't change | emulated |
| HR 100, 162 | DSP 0x0B | when it applies | Under load the DSP lowers both voltage limits, by 1.2 V from 20 % and by 3.6 V from 50 % of rated power on the output, for every battery type. | With a lithium battery (HR 0 bits 8-9 = 2) the limits aren't lowered. For lead-acid nothing changes. | emulated |
| HR 100, 162 | DSP 0x0C | when it applies | For lead-acid both limits fall with the load on the output. | They fall with the power that the battery itself delivers, in % of rated power. | emulated |
| HR 101 | 0x0B | accepted values | rating code 6 (HR 0 b5-7): up to 140 A; codes 1-5: 110 A | rating code 6: up to 125 A; codes 1-5: 110 A | emulated |
| HR 101, 102, 168, 198 | 0x0C | accepted values | values above the limit are refused | values are multiplied by 10 in 16 bits before the check, so some huge values (for instance 32768 + n) pass and are stored as garbage. All later versions too. | emulated |
| HR 102 | 0x0B | accepted values | rating code 6: up to 140 A | rating code 6: 125 A in build com_2, 140 A again in build 6 (it gets a limit of its own there); codes 1-5 110 A throughout | emulated |
| HR 105 | 0x0B | accepted values | 0-90 % (never below HR 125) (also in 0x0B build com_2) | 10-90 % (never below HR 125), in 0x0B build 6 and later | emulated |
| HR 105, 125, 164 | 0x10 (0x0D is still old) | accepted values | up to 90 % | up to 100 % | emulated |
| HR 110 b0 | 0x0B | default | default 0 | default 1. Writing grid standard 1 in HR 0 clears it. | emulated |
| HR 110 b2 | 0x0C | side effect | writing HR 110 b2 also changed HR 21 | no side effect | emulated |
| HR 110 | 0x0D | accepted values | any word | refused when b5 and b6 are both 1 | emulated |
| HR 110 b5-6 | 0x0D | when it applies | Any mix is accepted. | Both can't be set at once. | emulated |
| HR 110 b0 | 0x10 (0x0D is still old) | default | A start on empty settings gives 1. A factory reset gives 1, but 0 in grid standard 1. | A start on empty settings gives 0. A factory reset gives 1 in every grid standard. | emulated |
| HR 110 b10 | 0x14 (0x12 is still old) | accepted values | Refused in grid standard 1. | Refused in 1 and 5. | emulated |
| HR 110 b15 | DSP 0x0D | what it does | A battery that may not discharge leads to on-grid operation whatever the bit is. | With the bit on it doesn't. | emulated |
| HR 179 b0, 110 b5-6 | DSP 0x0E | what it does | No effect on the measured CT power. | With an external CT (HR 226 bit 2) the CT power is multiplied by 1, 3 or 2 (1000:1, 3000:1, 2000:1) and by -1 for the reversed direction. | emulated |
| HR 112, 113 | DSP 0x0E | when it applies | A unit passes its settings on only while its App's format number is 2 (DSP 0x0A-0x0D). | The number is 3 at DSP 0x0E, 5 at 0x11 and 8 at 0x12-0x15. DSP 0x0A-0x0E take ordinary settings from any unit; DSP 0x11 and newer only while their own App has the right number. Battery type and brand: never taken up to DSP 0x0D, only the brand and from any unit at 0x0E, from 0x11 only from units with the same number. | emulated |
| HR 112 | DSP 0x15 | what it does | A unit set to single may still wait for the sync line of units it remembers. | With 0 it carries out switching orders at once. | static |
| HR 119 | 0x12 (0x10 is still old) | side effect | A change of HR 226 b2 leaves it alone. | A change of HR 226 b2 sets it to 0 or 20. | emulated |
| HR 120 b8-15 | 0x10 (0x0D is still old) | what it does | the high byte is acknowledged and dropped | stored | emulated |
| HR 125, 160, 161, 196, 197 | 0x0C | when it applies | The SOC rules for charging are skipped without battery data. | They also work without battery data while the battery counts as open (warning bit 27). | emulated |
| HR 126-131 | 0x10 (0x0D is still old) | accepted values | read-only (writes: exception 2) | writable, 0-65535 | emulated |
| HR 133 | 0x0D | new | not served: reads 0, writes get exception 2 | default 271 | emulated |
| HR 144 | 0x12 (0x10 is still old) | accepted values | from 50.0 V up to HR 99 (lead-acid only) | from 48.0 V up to HR 99 (lead-acid only) | emulated |
| HR 146 | 0x0D | accepted values | 0-2 | 0-1 | emulated |
| HR 147 | 0x0C | accepted values | 0-10000 | 1-65535 | emulated |
| HR 158 | 0x0B | accepted values | 38.4-52.0 V (also in 0x0B build com_2) | 38.4-57.0 V, in 0x0B build 6 and later | emulated |
| HR 162 | 0x0B | accepted values | 42.0-50.0 V (also in 0x0B build com_2) | 42.0-56.0 V, in 0x0B build 6 and later | emulated |
| HR 164 | 0x0B | accepted values | 0-90 %, whatever HR 125 is (also in 0x0B build com_2) | lowest value is HR 125, in 0x0B build 6 and later | emulated |
| HR 168 | 0x0B | accepted values | rating code 6: up to 140 A; else 110 | rating code 6: up to 125 A; else 110 | emulated |
| HR 170 | 0x0D | side effect | 0-7370, and a write also set HR 177 | 0-65535, HR 177 is left alone | emulated |
| HR 176 | 0x0D | new | not served: reads 0, writes get exception 2 | MaxGridInputPower in W: 0-8000 (rating code 6: 9000), no limit in parallel. 9000 after an update, 8000 after a factory reset. Only stored: nothing limits the power by it. | emulated |
| HR 176 | 0x12 (0x10 is still old) | unit or scale | W (0-8000, rating codes 6 and 7: 9000; default 9000) | 0.1 kW (0-80, rating code 6: 90, code 7: 95; default 80); no limit in parallel on either. After the update it starts at the default, and with rating codes 1, 6 and 7 again at every restart until 0x14. | emulated |
| HR 176, 177 | 0x12 (0x10 is still old) | side effect | Every restart keeps them. | A change of the grid standard brings back the defaults, and with rating codes 1, 6 and 7 every restart does. 0x14 stops both. | emulated |
| HR 176, 177 | 0x14 (0x12 is still old) | side effect | 0x12: with rating codes 1, 6 and 7 (HR 0 b5-7) both go back to their maximum at every start (code 6: 90 and 7370). Codes 2 to 5 keep them | Kept over a restart for codes 6 and 7 too | emulated |
| HR 176 | DSP 0x12 | what it does | The DSP doesn't get it. It holds the AC input at a fixed limit: 8000 W up to DSP 0x0D, the unit's rated power plus 3000 W from DSP 0x0E. | The DSP holds the AC charging power so that the AC input stays below HR 176, in 0.1 kW, up to the same ceiling. In a parallel system it uses each unit's share. | emulated |
| HR 177 | DSP 0x0D | what it does | Only limits charging from the generator. | With Generator Boost (HR 179 b8) the battery also covers the load above it. | emulated |
| HR 178 | 0x0D | what it does | The limits hold for the whole fan speed. | A hot unit (76 C and more) and the fan test may run the fans up to 100 %. | static |
| HR 178 | 0x12 (0x10 is still old) | what it does | Sets the slope of the fan speed. | Only caps the fan speed. At 0x14 it sets the slope again while bit 0 or 8 is on. | emulated |
| HR 179 | 0x0D | accepted values | any word | refused when b11 and b13 (AC couple and smart load) are both 1 | emulated |
| HR 179 b11, b13 | 0x0D | when it applies | Any mix is accepted. | Both can't be set at once. | emulated |
| HR 179 b0 | 0x0D | when it applies | Accepted in every grid standard. | Refused in grid standard 1. | emulated |
| HR 179 b8 | DSP 0x0D | what it does | The DSP gets the bit and never reads it. | The DSP acts on it, in the generator power limit and the charging power. | emulated |
| HR 179 b11, b13, b15 | DSP 0x0E | what it does | No effect: the DSP doesn't read the word that carries them. | Act as described in the docs. | emulated |
| HR 180 | 0x0D | default | default 100 | default 150 | emulated |
| HR 194 | 0x0B | accepted values | 38.4-52.0 V (also in 0x0B build com_2) | 38.4-57.0 V, in 0x0B build 6 and later | emulated |
| HR 194-197 | 0x0C | what it does | Generator charging starts below HR 194 or 196. | While the generator is good (IR 90 b15) it already starts 3.0 V below HR 195 or 2 points below HR 197. | emulated |
| HR 198 | 0x0B | accepted values | rating code 6: up to 140 A; else 110 | 1-110 A at every rating | emulated |
| HR 202, 233, 235, 264-266, 607 | 0x14 (0x12 is still old) | new | not served: reads 0, writes get exception 2 | 202 420-560 (420), 233 any word (writing b2 copies the running time of IR 69-70 to a second place), 235 any (3584), 264-266 read-only (exception 2), 607 0-1 | emulated |
| HR 204 | 0x0C | new | not served: reads 0, writes get exception 2 | the same store as HR 147 (1-65535 Ah) | emulated |
| HR 213-217, 220-223 | 0x0D | new | not served: reads 0, writes get exception 2 | smart load (213-217: 540, 480, 90, 60, 5) and AC couple (220-223: 50, 90, 500, 540) thresholds | emulated |
| HR 224-225, 255 | 0x10 (0x0D is still old) | new | not served: reads 0, writes get exception 2 | 225 any word; 224 and 255 read-only (exception 3) | emulated |
| HR 226 b8-15 | 0x10 (0x0D is still old) | what it does | the high byte is acknowledged and dropped | stored | emulated |
| HR 226 b15, 237 | 0x12 (0x10 is still old) | what it does | A manual generator start lasts until it is cleared. | It ends by itself after 20 minutes. HR 237 is a pause after a generator run, in 0.1 min. | emulated |
| HR 226 b4 | DSP 0x0D | what it does | HR 226 b4 closes the neutral bond relay off-grid. | The relay never closes on 0x0D; IR 532 b6 and b7 only show the wish. DSP 0x0E and newer close it again, in a parallel system only on the master. | emulated |
| HR 227-228 | 0x0D | new | not served: reads 0, writes get exception 2 | system charge SOC limit 10-101 (101) and volt limit 400-595 (595). HR 228 keeps only the low byte of a write until 0x12. HR 227 uses the place of the old HR 67, so a stored HR 67 becomes the new limit. | emulated |
| HR 227-228 | 0x12 (0x10 is still old) | what it does | They act on lithium batteries with a data link. | Also on lithium without data link (brand codes 30 and 31). After a factory reset, new values are lost at the next restart until an older setting has been changed once; also at 0x14 and 0x15. | emulated |
| HR 228 | 0x10 (0x0D is still old) | what it does | 0x0D has the same fault (560 reads back 48). | Only the low byte is stored: 560 reads back 48, and the next start sets 59.5 V again. Fixed at 0x12. | emulated |
| HR 228 | 0x12 (0x10 is still old) | what it does | low byte only (fault of 0x10) | stored as a word again | emulated |
| HR 253 | DSP 0x12 | what it does | No effect. Discharging starts again at a fixed 10 % above the limit (HR 105, 125 and the warning at HR 164). | Sets that margin in %. The DSP starts with 10 %, so nothing changes until it is written. | emulated |
| HR 254 | DSP 0x12 | what it does | No effect. The fixed margins are 3.0 V above HR 100, but never below 48.0 V, 3.0 V above HR 169, and 2.0 V above HR 162. | Sets one margin for HR 100, HR 162 and HR 169, in 0.1 V. The DSP starts with 3.0 V, and the 48.0 V floor is gone. So with an untouched HR 254 the HR 162 warning now clears 3.0 V above it instead of 2.0 V. | emulated |
| HR 602 | 0x0D | default | default 5 | default 10 | emulated |
| HR 603-605 | 0x0D | new | not served: reads 0, writes get exception 2 | 603 0-1, 604 0-100 (the old HR 24), 605 0-1 | emulated |
| HR 608, 609 | 0x15 | new | not served: reads 0, writes get exception 2 | 608 0-1; 609 read-only (exception 2) | emulated |
| HR 5000-5015 | 0x0B | where it comes from | IR 5002 (pack flags) holds two bytes, HR 5000 up the state of charge of two packs. | IR 5002 lacks its high byte and HR 5000 up return a wrong byte. Right again at 0x0D. | emulated |

### 6000XP: other differences

| register | from | what changed | before | since | proof |
|---|---|---|---|---|---|
| IR 6 | DSP 0x0E | new | Bit 7 is never set. | Bit 7 is a further bus overvoltage detail. It raises fault E019 (IR 61 bit 3), as bits 1 and 2 already did. | emulated |
| IR 13, 121, 122, 195, 196 | DSP 0x0E | when it applies | The generator voltages are always measured. Below 10 V they read 0. | Same measurement and the same 10 V floor. While Smart Load or AC couple is enabled, the port isn't watched as a generator input, so the generator flags in IR 92 and 93 stay clear. | emulated |
| IR 14 b10 | 0x12 (0x10 is still old) | where it comes from | from DSP tag 0 frame offset 36 bit 2 | an internal flag of the App | emulated |
| IR 14 | DSP 0x0B | when it applies | The low battery voltage flags (bits 1 and 2) use thresholds that are lowered with load for every battery type. | With a lithium battery (HR 0 bits 8-9 = 2) the thresholds aren't lowered. Seen from a client, HR 100 and HR 162 act at the set voltage. See HR 100. | emulated |
| IR 14 | DSP 0x11 (0x0E is still old) | when it applies | Bit 10 has a rule of its own for HR 0 bits 0-4 = 1, and is cleared by HR 179 bit 8. | Bit 10 follows the App's request to charge from the generator (IR 94 b13), for every grid standard, and is always clear while Smart Load or AC couple is enabled (HR 179 bits 13 and 11). | emulated |
| IR 14 | DSP 0x12 | when it applies | Bits 1, 2, 3 and 5 clear at fixed margins above their limits. | They clear at the margins from HR 253 and 254. | emulated |
| IR 16, 25-27 | DSP 0x0D | where it comes from | The total is filtered as one number. | The total is the sum of two filtered leg powers. Same quantity, unit and sign. It is 0 in standby on both. | emulated |
| IR 21 | DSP 0x14 (0x12 is still old) | new | Codes 0x4D, 0x4E, 0xB1 and 0xB2 don't occur. | New codes 0x4D, 0x4E, 0xB1 and 0xB2. No code changed its meaning, and DSP 0x15 has the same codes. | static |
| IR 21 | DSP 0x14 (0x12 is still old) | when it applies | The low byte always follows the state that the DSP is leaving for. | While it wants to go to on-grid states 0x10 or 0x04, the byte changes only once the connect delay (HR 23 or 24) has run out. | static |
| IR 61 b3 | DSP 0x0E | when it applies | Raised by two hardware or software bus limits. | Raised by a third one too (IR 6 bit 7). Same meaning. | emulated |
| IR 88-89, 558 | 0x0C | when it applies | once one of the three is non-zero they are frozen and refreshed only every 30000 passes of the routine. IR 558 alone starts the hold. | IR 558 is live and no longer starts the hold. IR 88 and 89 are still held once one of them is non-zero. | emulated |
| IR 153, 232-234 | DSP 0x11 (0x0E is still old) | where it comes from | The two leg powers are worked out in a combined word first. | Each leg is worked out separately and then added. While Smart Load runs on battery or grid, the leg powers are also taken off the UPS leg powers in more states than before. | static |
| IR 154-169 | 0x12 (0x10 is still old) | new | acknowledged, always 0 inside a block read; no source | routed by the read handler to its own words | emulated |
| IR 238 | 0x15 | new | not served: reads 0, writes get exception 2 | a status word that nothing was found to fill, so it reads 0; its LCD page 6 can't be opened | static |
| IR 581 b7 | 0x14 (0x12 is still old) | when it applies | cleared without a battery, set at once | set only after 100 checks in a row, and set without a battery | emulated |
| IR 5000-5126 | 0x15 | another quantity | brand 22 is not decoded | brand 22 is decoded with the standard layout | emulated |
| IR 5002-5126 | 0x0D | new | low byte only (0x0B and 0x0C; the second byte went to word 4, where the next frame overwrote it). 0x0A had both bytes. | both bytes, as on 0x0A | emulated |
| HR 64-66 | 0x0D | another quantity | three old percent settings, writes ignored on 0x0C | three new bytes, 0-100, default 100, stored; nothing reads them, and the DSP doesn't get them | emulated |
| HR 99 | DSP 0x12 | what it does | With a lithium battery at 100 %, or while the BMS forbids charging, the DSP lowers the charge voltage to 0.5 V above the battery voltage (at least 48.0 V). | The DSP no longer does this and uses the voltage that the App sends. | emulated |
| HR 100 | 0x12 (0x10 is still old) | what it does | voltage cut-off always evaluated | evaluated only after the DSP has sent battery values | emulated |
| HR 110 b2, b11 | 0x0C | what it does | sent to the DSP in config block 0 | not sent; HR 179 b8, b12 and b14 are sent instead (block 0 byte 7 bits 7, 5, 6) | emulated |
| HR 112 | DSP 0x12 | accepted values | The DSPs handle up to 26 linked addresses. | The DSPs handle up to 16 linked addresses. | static |
| HR 179 b8 | DSP 0x12 | when it applies | Boost runs whenever the bit is set and the unit runs on the generator. | It also needs three more flags: the working bit of the battery flag word, and two bits of the grid state word (one set, one clear). | emulated |
| HR 226 b2, b4 | DSP 0x0E | where it comes from | The DSP reads both from block 0, offset 0x28. | The DSP reads both from block 0, offset 0x1b. Every App from 0x0A on sends them in both places, so nothing changes with any App. | emulated |
| HR 5000-5015 | 0x10 (0x0D is still old) | another quantity | brand 19 is not decoded | brand 19 is decoded with the standard layout | emulated |

### 6000XP: not proven

| register | what is missing |
|---|---|
| HR 177 | cold boot gives 7370 on 0x12 and 0 on 0x14 and 0x15, but there the default is copied from the runtime limit before the emulated boot has worked it out. What a real unit gets is not proven. 0x0A-0x10 give 0. |
| IR 68, 76, 79, 113 b2-15, 125, 126 b0-7, b9-15, 174, 563, 564, 581 | status words. Same RAM word and transform on every version (emulated), but not each bit was followed. Several functions that set the bits changed. Cold-boot values change, so bits were added: IR 581 0x0080 (0x0D), 0x0180 (0x10), 0xF100 (0x12), 0xF180 (0x14, 0x15); IR 174 0x8100 (0x10 on); IR 125 and 126 0x71C1 and 0x0014 up to 0x10, 0xE1C1 and 0x0015 from 0x12. |
| IR 154-169 | 0x12 and later serve them from RAM words whose meaning is not traced |
| IR 81-104, 106 | Run on every App for all 32 brand codes with the standard frames. Brands with a protocol of their own, and RS485 batteries, weren't. |
| IR 28-37, 40-59 | the condition that clears the daily counters after a clock change was rewritten at 0x12 (10 0801d0a0, 12 08033444). Read only; the counting itself is proven. |
| HR 100, 105, 120, 125, 158-164, 169, 194-198 | Storage, limits, the push to the DSP and the cut-off at HR 100 and 125 are run. That HR 105, 158-164, 169 and 194-198 act the same on every version was only read. |
| HR 16, 25-66, 98, 126-131, 225, 227-229, 234-237, 253-254, 256-259, 264-266, 601-609, 5016-5017 | the register side is proven; what the setting does was not followed on each version |
| HR 0 b0-4 | side effects of standard 1 and 5 come from reading |
| IR 19 | same variable and transform everywhere, but nothing that fills it was found on any version |
| IR 565-567 | The battery maker's name from CAN on App 0x12 (docs/71). Same variable and transform everywhere, but the code that fills it was only read on 0x12. |
| IR 210, 213, 583, 586-587 | same variable and transform (emulated); writers read as the same logic with field moves, not run on every pair |
| IR 14, 90-93, 532-535, 585, 589 | Flag words. Their setters were compared, and the changes named above are the main ones. The bits are listed for App and DSP 0x12 (docs/71), not one by one for each version. IR 585 and 589 are frame header bytes 0x11-0x13: 0x11 holds one flag bit up to DSP 0x0D and a full byte from 0x0E, and 0x12 and 0x13 are sent from DSP 0x12 on. |
| HR 23-24 | A pair of App and DSP that don't match waits wrongly (see above). Whether an updater ever leaves such a pair isn't known. |
| HR 600 | Run on App 0x12 with DSP 0x12 only (docs/73). Other versions weren't checked. |

## XR 60

Reference: `FCAA-07xx_M3_App_20260713`. Checked: App 06, 07, 08; DSP 08, 09, 0B.

### XR 60: what a client must handle

| register | from | what changed | before | since | proof |
|---|---|---|---|---|---|
| IR 6 b6 | 0x07 | new | Always 0. It shows a byte that nothing writes | A flag from the DSP: 1 when a current-sensor zero point measured at start is out of range, which stops the inverter from starting. 0 with DSP xx08 | emulated |
| IR 50-53 | 0x07 | where it comes from | Always the inverter's own charge and discharge counters | With battery brand code 3 (HR 0 b10-14) the battery's own counters, from CAN 0x357. Other brands unchanged | emulated |
| IR 61 b9 | DSP 0x09 | when it applies | E025 (too hot) at 135 °C on heat sink 1, power cut back from 130 °C | At 125 °C, cut back from 120 °C | static |
| IR 61 b7 | DSP 0x0B (0x09 is still old) | when it applies | E023 (neutral fault) clears after 100 good passes | After the third one it stays for about 60 minutes. Generator voltage is checked too | emulated |
| IR 61 b12, 62 b15 | DSP 0x0B (0x09 is still old) | moved | Parallel units on different AC sources (grid and generator): fault E028 | Warning W015, and the units go on | static |
| IR 61 b9 | DSP 0x0B (0x09 is still old) | when it applies | E025 (too hot) at 125 °C on heat sink 1 and 93 °C on the others | At 120 and 90 °C | static |
| IR 62 b0 | 0x07 | when it applies | Battery communication warning 60-75 s after the battery went silent or after the start, for the lithium brands run (0, 1, 2, 14, 18) | No longer for brand codes 0, 2, 6, 8 and 18: SOC and limits keep their last values without a sign. Still 60-65 s for 1, 3 and 14 | emulated |
| IR 62 b7 | 0x07 | when it applies | Comes on about 50 s after the start without a display. The XR 60 has none | Never set. The same on App 0x08 | emulated |
| IR 62 b0 | 0x08 | when it applies | No battery communication warning for brand codes 0, 2, 6, 8 and 18 | 60-65 s after the battery went silent or after the start, and SOC goes to 0 | emulated |
| IR 62 b3 | 0x08 | when it applies | Meter communication warning about 10 s after the start without an answer | Cleared again in every pass, so it never stays on | emulated |
| IR 62 b2 | DSP 0x09 | what it does | W002 (arc fault) does not stop the battery | While W002 is on, battery charging and discharging are blocked | static |
| IR 63 b9 | DSP 0x09 | when it applies | W025 (battery voltage high) after 100 mains cycles above 118.1 V; hard limit 150.0 V | After 300 cycles, and charging returns only after 300 cycles below it. Hard limit 125.0 V: above it charging stops and W025 comes at once | emulated |
| IR 63 b12 | DSP 0x0B (0x09 is still old) | when it applies | W028 (off-grid overload) only from the output power; backup power returns after as long as the overload took (5, 10 or 60 s) | Also from the battery current: above 235 A for 5 s down to 168 A for 45 min, with a wait of about 50 minutes. After a power overload the wait is 60 s, 60 s or 5 minutes | emulated |
| IR 77 b1 | 0x07 | when it applies | 1 while an AC-coupled source delivers more than about 135 W, with AC couple allowed (HR 179 b11, export on, SOC window when off grid) | Always 0. The code that sets it waits for a flag that nothing in the image ever writes | emulated |
| IR 77 b1 | 0x08 | when it applies | Always 0 on 0x07 | Works again: 1 while the DSP reports an AC-coupled source (record 4, bytes 28-29, bit 5) and more than about 135 W flows in at the generator port | emulated |
| IR 80-107 | 0x07 | where it comes from | Battery data come over CAN or over RS485: a battery that is silent on CAN is polled there | CAN only: the RS485 port is one more Modbus port, and a battery wired to it alone gives no data. App 0x08 is the same. Brand code 3 is new. The parser for brand code 22's special protocol now tests for code 28, but no byte reaches it | emulated |
| IR 81-84 | 0x07 | default | Without battery data 66.0 A, 66.0 A, 53.5 V and 40.0 V | 0 until the battery sends data | emulated |
| IR 123 | DSP 0x09 | when it applies | With DSP xx08: the generator power whenever a generator-port contactor is commanded | With DSP xx09: only when an input pin of the DSP agrees with the command, or a parallel unit reports it. Otherwise 0, and the energy counters built on it stand still | emulated |
| IR 148 b8-15 | DSP 0x0B (0x09 is still old) | another quantity | Code 1 for any trip, 2-0x0B for the other reasons | Codes 1-3 for trips; the old 2-0x0B are 4-0x0D | static |
| IR 150 | 0x07 | another quantity | Number of arc faults the AFCI module reported (8 bits) | Error flags of the last firmware update. The arc-fault count is at IR 152 | emulated |
| IR 151 | 0x07 | another quantity | A battery debug word | A code from the DSP, 1-13, for why off-grid output was last refused: 1 off-grid output is on (HR 21 b0) but an overload, output or short-circuit warning blocks it, 2-4 it is off and one of these warnings is set, 5 and up a parallel or grid-port condition. Off alone gives no code. It isn't cleared, so it shows the last refusal. 0 with DSP xx08 | emulated |
| IR 152 | 0x07 | another quantity | A battery debug word | Number of arc faults the AFCI module reported (now 16 bits), moved from IR 150 | emulated |
| IR 236 | 0x07 | gone | The letter F; IR 236-239 hold F, C, A, A, one letter each | Always 0 | emulated |
| IR 237 | 0x07 | another quantity | One letter of FCAA (C; IR 236-239 hold F, C, A, A) | 1 once the App has changed HR 205 to the grid voltage type that the DSP found (240 or 208 V), else 0. The type itself is in HR 205 | emulated |
| IR 240 | 0x07 | new | Not served. A read answers with leftover data | Low bits: three AFCI module flags; bit 1 comes on after as many arc reports on one day as HR 1020 says. The high byte is 0 | emulated |
| IR 241 | 0x07 | new | Not served. A read answers with leftover data | What a battery of brand code 3 answers to the command in HR 353: bits 0-1 to b0, bits 2-3 to b1. 0 for all others | emulated |
| IR 5026, 5056, 5086, 5116 | 0x08 | another quantity | The low byte is the 15th character of the pack's name, and the high byte the pack's number from 0, written by the inverter | The high byte is the 16th character of the name. The pack number isn't served any more: slot k holds pack 4 x page + k | emulated |
| HR 0-1 | 0x07 | what it does | Rating codes 10 and 11 mean 14.5 and 15.5 kW | 14.0 and 15.0 kW. It moves the percent scaling and the kW limits for those two codes only | emulated |
| HR 0 b8-14 | 0x07 | side effect | Every accepted write of HR 0 restarts the App | A change of battery type or brand no longer does; a change of bits 0-7 or 15 still does | emulated |
| HR 1 b1-2 | 0x07 | what it does | Meter type 2 is asked at 9600 baud for one block of whole-number powers (register 0x000E) | Meter type 2 is another protocol: 19200 baud, floating-point values at 0x2002, 0x201A, 0x2046 and 0x204E, with energy totals in IR 56-59 | static |
| HR 9 | 0x07 | default | 0x0600 | 0x0700 | emulated |
| HR 10 | DSP 0x09 | default | Low byte 8 (DSP xx08) | Low byte 9 (DSP xx09) | emulated |
| HR 11 b7, 21 b9 | 0x08 | side effect | A restart command leaves HR 21 as it is | HR 21 b9 (standby) reads 0 from the command until the restart; the start sets it again | emulated |
| HR 15-260, 1020 | 0x08 | side effect | A write is stored to flash at once | For nearly all of them: a write acts at once but is stored 15 minutes later, or 30 minutes later when there were 20 writes or more in that time. A power cut before that brings the old value back. To store at once, write HR 122 and HR 336 again with their own values, or restart through HR 11 bit 7. HR 0, 122, 203, 323 and 336 are still stored at once | emulated |
| HR 19 b9-13 | 0x07 | side effect | The brand code is kept over a restart as it is | On the first start after the update from 06, bits 9-12 become 4 and bit 13 is set, whatever was there (0x030C becomes 0x290C) | emulated |
| HR 21 b1 | 0x07 | default | Off for grid type 1 (US) | On for grid type 1 (US). Takes effect when the grid type is set | emulated |
| HR 22 | 0x07 | accepted values | 1000-4500 | 1000-3700 | emulated |
| HR 22 | DSP 0x0B (0x09 is still old) | what it does | The PV inputs are judged together: one between this voltage and 25.0 V below it can keep the others from starting | Each PV input starts at this voltage by itself and stops 25.0 V below it | emulated |
| HR 23-58, 63, 92-97, 115, 121, 124, 134-136, 179 b4, 181-193 | 0x07 | side effect | 0x06 loads its own settings as they are | Going back from 0x07 or 0x08 to 0x06 sets them to the defaults of the grid rule in HR 203, every time. 0x07 and 0x08 keep each other's settings | emulated |
| HR 25-53, 63, 336 | 0x08 | side effect | A write stays on the unit that got it | In a parallel system a write is copied to the other units: grid protection limits and ramp rate. Units on App 0x06 and 0x07 ignore it. HR 256-260 are not copied | emulated |
| HR 63 | DSP 0x09 | what it does | After a connect the power ramps by HR 63. A later rise of the limit adds a fixed 0.2 % of the rated power per mains cycle (10 s to full at 50 Hz), and so does the start itself when HR 21 bit 6 is off. Another limit ramps by HR 63 again when the rated power limit rises (read). | A later rise follows HR 336. With HR 21 bit 6 off there is no ramp after a connect, except with grid type 2 or 3. | emulated |
| HR 65 | 0x08 | what it does | Limits the discharge power | Stored, but the App no longer sends it to the DSP | emulated |
| HR 65 | DSP 0x0B (0x09 is still old) | what it does | The byte limits every discharge | The byte counts only during forced discharge; at other times the limit is 100 % | emulated |
| HR 67, 160 | 0x08 | what it does | AC charging by SOC stops when SOC reaches the limit | It goes on while SOC equals the limit and stops one percent above | static |
| HR 82 | 0x08 | what it does | Sent to the DSP only during forced discharge; at other times the byte holds HR 65 | Always in that byte. DSP xx0B uses it only during forced discharge. ⚠️ With App 0x08 and DSP xx08 or xx09 it limits every discharge: about 30 % of an 18 kW unit at the default of 5.0 kW | emulated |
| HR 90 | DSP 0x0B (0x09 is still old) | what it does | Off-grid overload counts from 16.2, 20 and 24 kW in all, and half of that on one leg, whatever HR 90 says | The three limits are for 240 V and fall with HR 90: 15.5, 19.2 and 23.0 kW at 230 V, and 14.0, 17.3 and 20.8 kW at 208 V. A fourth limit of 10.8 kW at 240 V counts while the App reports that fan 5 stands still | emulated |
| HR 116 | 0x08 | accepted values | 1-65535 | 0-32767 | emulated |
| HR 179 b4 | 0x07 | default | Volt-Watt off for grid type 3 (US) | Volt-Watt on for grid type 3 (US). Takes effect when the grid type is set | emulated |
| HR 181-182 | DSP 0x09 | what it does | With Volt-Watt on, the power follows the voltage directly and returns as soon as the voltage falls (DSP xx08) | The DSP filters the voltage. In US grid type 1, once the voltage has passed HR 182 the power stays at the lowest point of the curve until the voltage is at or under HR 323 (DSP xx09) | emulated |
| HR 203, 205 | 0x08 | side effect | In a parallel system the App copies a write to the other units | The App no longer copies it. Whether the DSPs pass the grid type on is not checked | emulated |
| HR 222 | 0x07 | default | 1180, which is outside its own write range of 750-1130 | 750. The update from 06 also changes a stored 1180 to 750 | emulated |
| HR 222 | 0x08 | accepted values | 750-1130 with the default HR 223 | 750-1080, only because the default of HR 223 fell: it must stay 5.0 V under it, as before | emulated |
| HR 223 | 0x07 | when it applies | Must be more than 5.0 V above HR 222. With the default HR 222 of 1180 every write is refused | The same rule, but with the default HR 222 of 750 it takes 800-1180 | emulated |
| HR 223 | 0x08 | default | 1180 | 1130, after a reset to defaults. The update from 0x07 keeps a stored value | emulated |
| HR 242 | 0x08 | default | 100 | 70, after a reset to defaults. The update from 0x07 keeps a stored value | emulated |
| HR 252 | DSP 0x0B (0x09 is still old) | what it does | With a GridBOSS the main meter current counts 100 times too small, so the limit cannot act | The current is scaled right | static |
| HR 323 | 0x07 | new | Not served: reads 0, every write refused | Volt-Watt return voltage, 0.1 V: 2300 up to HR 181. Default 2544. See HR 181. The update from 06 sets it to HR 181's value. Works only with DSP xx09 or later. ⚠️ App 0x06 with DSP xx09 or xx0B sends 0: in US grid type 1 the power then stays at the lowest point once it got there | emulated |
| HR 336 | 0x07 | new | Not served: reads 0, every write refused | Power ramp while the unit runs, after the soft start: 1-1000, default 1000, probably 0.1 % of rated power per second. Works with HR 21 b6 and only with DSP xx09 | emulated |
| HR 336 | DSP 0x0B (0x09 is still old) | what it does | The ramp can be used up before power flows | It starts when the connection steps are finished | static |
| HR 353 | 0x07 | new | Not served: reads 0, every write refused | Command for a battery of brand code 3, sent over CAN: b0 and b1 not both on, b2-5 a duration code 0-8 for 15, 30, 60, 90, 120, 150, 180, 240 or 300. Higher bits are accepted | emulated |
| HR 1000 | 0x07 | side effect | Accepts 1-2, but keeps reading 0 until an AFCI module was found | Accepts 1-2, reads back at once and marks the module as present, so HR 180 then shows its threshold (1 gives 40, 2 gives 10) | emulated |
| HR 1020 | 0x07 | new | Reads 0, writes refused | Arc reports on one day before the arc log is copied and IR 240 b1 comes on: 1-255, default 1. The count isn't served | emulated |
| HR 40000-41194, 50000-51124 | 0x07 | moved | A SunSpec map of samples at 40000 | The SunSpec map is at 50000, shows live data, and writes there change the normal settings. Nothing at 40000 | emulated |

### XR 60: other differences

| register | from | what changed | before | since | proof |
|---|---|---|---|---|---|
| IR 6 b2-4 | DSP 0x09 | where it comes from | Always 0: DSP xx08 never writes the byte | Trip flags of the DSP's power stage (cycle-by-cycle current trips), written by DSP xx09 | static |
| IR 13 b8-15 | DSP 0x09 | accepted values | Codes 1-3 for why charging isn't allowed | Code 4 is new: the battery voltage is above the hard limit of 125.0 V (released under 118.0 V) | emulated |
| IR 61 b15 | DSP 0x09 | when it applies | E031 from the first bad reply of the auxiliary board | Only after 10 good replies, and not during the stop for an update | static |
| IR 62 b1 | 0x07 | when it applies | AFCI communication warning after 120 passes without an answer | Same warning, set after 135 passes without an answer | emulated |
| IR 62 b2 | 0x07 | when it applies | With HR 179 b2 set, the arc-fault warning clears after 120 passes | After 270 passes | emulated |
| IR 105 b8-15 | 0x08 | another quantity | Fan flags: bits 0-3 = fans 1-4 stand still when they should run, bits 4-7 = they run when they shouldn't | Bits 0-4 = fans 1-5 stand still when they should run. The other kind of flag is in the high byte of IR 185 | emulated |
| IR 147 b8-15 | 0x07 | default | 0 | Always 0x16 | emulated |
| IR 147 b8-15 | 0x08 | default | Always 0x16 | Always 0xEC, a build number of the App. The DSP sends a build number too (0 from xx09, 0xEC from xx0B), but it isn't shown here | emulated |
| IR 148 b8-15 | DSP 0x09 | accepted values | Reason why the grid is not accepted, up to 0x0A | 0x0B is new: the check of the legs hasn't passed | static |
| IR 151 b8-15 | 0x08 | where it comes from | Always 0 | The high byte of an internal fan word that only takes 0 and 1, so still 0 in practice. Mask the register to its low byte | emulated |
| IR 185 | 0x08 | another quantity | Low byte: fan duty. High byte: flags of fan 5 | Low byte: fan duty. High byte: bits 0-3 = fans 1-4 run when they shouldn't. Fan 5 is left out | emulated |
| IR 233-235 | 0x07 | gone | Battery debug words | Always 0: nothing writes them | static |
| IR 233 | 0x08 | new | A debug word | Bit 0 is a relay command flag of the inverter | emulated |
| IR 234-239 | 0x08 | another quantity | Debug words, and 0 at IR 238-239 | Debug words of the fan control: what each temperature and current asks of the fans | emulated |
| IR 238-239 | 0x07 | gone | The letters A and A (IR 236-239 hold F, C, A, A) | Always 0 | emulated |
| IR 242-243, 249-256 | 0x08 | new | 0 | Fan pulse times and other debug words of the fan control | emulated |
| IR 244-248 | 0x08 | new | 0 | Speed of fans 1-5. With the default fan type it is only 5000 (turning) or 0 | emulated |
| HR 65 | DSP 0x09 | what it does | Test mode 5 of the DSP forces it to 90 %, mode 6 to 100 % (DSP xx08) | Mode 5 no longer does, mode 6 forces 90 % (DSP xx09). Normal running is unchanged | emulated |
| HR 137 | 0x08 | accepted values | A write takes 0-100, a fan test. Reads 0 | 0-612: a low byte of 0-100 is the fan speed in percent, else the high byte sets a test mark. Reads 0 | emulated |
| HR 200 | 0x07 | default | 0 | 0x1600 | emulated |
| HR 200 | 0x08 | default | 0x1600 | 0xEC00 | emulated |
| HR 252 | 0x08 | accepted values | 50-65535 | 50-5000 | emulated |
| HR 262-322, 324-335, 337-352 | 0x07 | new | Outside the image's table: read as 0, writes refused | In the table but unused: read as 0, writes refused | emulated |
| HR 264-266 | 0x08 | new | 0 | Read-only: a date and time in the form of HR 12-14, set from the clock when the memory is blank | emulated |
| HR 1004-1017 | 0x07 | default | 0 | 0 on a new unit. The first start after the update from 06 fills them with AFCI parameters. Read-only on both | emulated |
| HR 1019 | 0x07 | gone | Served, read-only | Reads 0, writes refused | emulated |

### XR 60: not proven

| register | what is missing |
|---|---|
| IR 1-49, 54-79, 108-175 | The DSP images xx08 and xx09 fill these from the same variables in the same records (324 frames, only IR 123 and the version differ). 475 of 556 functions are unchanged. Of the changed ones that produce readings, eight were run side by side on 6-30 random states without a difference outside the generator gate and IR 144; the rest (among them 84ff3, 8c796, 8b852, a0640) were read only |
| IR 6 b2-4 | Whether these trips ever show in normal running |
| IR 80-107 | Run with a CAN battery for all 32 brand codes and a Modbus battery on RS485. Open: what brand codes 2, 8 and 22 decode on 0x06, only their questions were seen. |
| HR 353 | What the brand 3 battery does with the command, and whether the duration is in seconds or minutes. |
| HR 23-67, 91-97, 121-136, 176-193 | Their control routines were run alone on both DSPs and act the same, apart from the listed changes and 0.6 % in the frequency curve. Not run on xx08: HR 116, 176 and 177. DSP xx09 also changed controller gains and one limit constant (1300 to 1200) that no register shows |
| HR 9 | That App 06 always ships with DSP xx08 and App 07 with xx09 is assumed from the file dates. The DSP changes (IR 6, 13, 123, 151, HR 63, 181, 323, 336) follow HR 10, not HR 9 |
| IR 113 b6-7 | Leftover bits of the stack on 0x07 and 0x08, so they can be anything. Mask the register |
| IR 1-49, 54-79, 108-175 | DSP xx09 against xx0B: the record layouts are the same and 443 of 560 matched routines are unchanged. The changed ones were read or run only where a setting or limit uses them. xx0B has new power scaling factors and lower internal limits that no register shows |
| HR 63, 100-105, 181-182, 336 | Their DSP routines were not run on xx0B |
| HR 353 | 0x08 sends the brand 3 command from reordered code; not run |
| HR 9 | That App 0x08 always ships with DSP xx0B is assumed from the release. EG4's demo unit ran 0x08 with DSP xx0A, which we don't have |

## GridBOSS

Reference: `IAAB-16xx_20250925_APP_preENC`. Checked: App 11, 13, 14, 16.

### GridBOSS: what a client must handle

| register | from | what changed | before | since | proof |
|---|---|---|---|---|---|
| IR 122 b6-13 | 0x13 (0x11 is still old) | when it applies | Trips after only 3 passes of over-current, or on a short peak, and stays until a restart | Trips after 15,000 passes (50 Hz) or 18,750 (60 Hz) of over-current, no peak check, and clears by itself after 3,000 / 3,750 passes without it. Same current limits as before, by the legs' registers: IR 10-13 and 16-17 220.1 A, IR 14-15 and 18-19 137.6 A, IR 20-21 80.1 A, IR 22-25 66.1 A | emulated |
| IR 122 b5 | 0x13 (0x11 is still old) | when it applies | After the smart loads, the AC-couple ports are cut and then the inverters told (IR 578 bit 8). Later steps take about 10 s, and 0.1 A below 80 % of the limit is enough to release | The inverters are told first and the AC-couple ports cut second. Every step takes about 20 s, and the release needs 1.0 A less than 80 % of the limit | emulated |
| IR 122 b5 | 0x14 | when it applies | Busbar protection always works, also with HR 2101 bit 0 off. Then it adds up backup, smart-load and, while the grid relay is closed, non-backup currents, and sheds smart-load ports first | Works only with HR 2101 bit 0 on. Its state word (IR 599) uses only bits 1 and 2. When bit 0 is cleared during a trip, the trip stays until the bit is set again or the unit restarts | emulated |
| IR 124 b15 | 0x13 (0x11 is still old) | when it applies | W015 shows whenever the generator input is outside its limits, so also while the generator is simply off | Shows only once the generator has been the source and failed, until it is good again | emulated |
| IR 124 b3 | 0x14 | new | Never set | W003, load shedding on over-power (HR 2103, 2104) | emulated |
| IR 124 b6 | 0x16 (0x14 is still old) | when it applies | Goes off when the inverter's bit goes off, and the relays may close again at once | Is held: the latch is checked every 120 s, so it stays on for up to 120 s after the inverter's bit has gone. For that time the grid and generator relays and the AC-couple ports stay open too (reason 5 in IR 514-519) | emulated |
| IR 132-150, 152-166 | 0x13 (0x11 is still old) | gone | Where 0x11 keeps what later versions have at 555-556 and 567-599 (see the entries above) | Not served. A read answers with leftovers | emulated |
| IR 151 | 0x13 (0x11 is still old) | gone | Over-current trip bits, two per port, in the order grid, non-backup, generator, backup, smart port 1-4. Even bit: current over the limit for 3 passes. Odd bit: peak current over its limit for more than 20 samples. Each also sets its IR 122 bit (6-13). Once set they stay until a restart | No counterpart. IR 151 reads 0-filler or leftovers. The fault is in IR 122 bits 6-13, its counts in IR 506-513 | emulated |
| IR 500-599 | 0x13 (0x11 is still old) | new | Not served. A read answers with leftover data of an earlier reply, not with an error (error 3 only from start + count above 4999). | The block exists. A read works while start + count is at most 600 and count is 1-150; above that error 3. The plain (SN-less) form works too. | emulated |
| IR 555, 556 | 0x13 (0x11 is still old) | moved | At IR 149 and 150 | At IR 556 and 557 | emulated |
| IR 555-599 | 0x14 | moved | One higher: IR 556-600 | At their final numbers 555-599. IAAB-14 has exactly the layout of IAAB-16 | emulated |
| IR 567-577 | 0x13 (0x11 is still old) | moved | At IR 132-142, in the same order | At IR 568-578 | emulated |
| IR 578 | 0x13 (0x11 is still old) | moved | At IR 143 | At IR 579, with the same bits | emulated |
| IR 579, 584 | 0x13 (0x11 is still old) | moved | Both at IR 144 (one variable) | At IR 580 and 585. Both show the same variable | emulated |
| IR 580-583 | 0x13 (0x11 is still old) | moved | At IR 145-148 | At IR 581-584 | emulated |
| IR 585-595 | 0x13 (0x11 is still old) | moved | At IR 152-162 | At IR 586-596. IR 594 (IR 161, 595) is the level of processor pin PD14 | emulated |
| IR 596-599 | 0x13 (0x11 is still old) | moved | At IR 163-166 | At IR 597-600. The last one, 600, can't be read: the frame handler stops at 599 | emulated |
| IR 599 | 0x14 | new | Not readable (see IR 596-599) | Readable: the busbar protection's state word | emulated |
| HR 9 b0-7 | 0x14 | another quantity | 0 | 0x0E on IAAB-14 only (HR 9 reads 0x140E) | emulated |
| HR 9 b0-7 | 0x16 (0x14 is still old) | another quantity | 0x0E | 0 again (HR 9 reads 0x1600) | emulated |
| HR 24 | 0x14 | what it does | Stored, no effect: with the grid back, its relay closes at once | The unit waits HR 24 seconds after the grid is good again before it lets the inverters stop feeding the backup bus and closes the grid relay. IR 578 bit 6 is on meanwhile. Without voltage on the backup bus there is no wait | emulated |
| HR 225, 2004 | 0x14 | when it applies | Refused while the grid relay is closed. The start also needs a lost grid and valid data from the inverter | Always accepted, also on grid and without data from the inverter, and a remote start overrides the stop conditions | emulated |
| HR 228 | 0x14 | what it does | With HR 225 (remote generator start), a run time of 22-30 min never ends, because its counter is too small. 21 min is the longest that works | All of 5-30 min work | emulated |
| HR 234-241, 246-253, 262-269, 2013-2020, 2025-2032, 2041-2048 | 0x13 (0x11 is still old) | accepted values | Only the order of each start / end pair is checked. 60.0 V or more is taken | Must also be 400-590 (40.0-59.0 V), else error 3 | emulated |
| HR 321, 2099 | 0x14 | unit or scale | Busbar limit in 0.1 A: 2000 trips above 160.0 A (80 %). Default 8000 = 800 A | In whole A: 200 trips above 160.0 A. The default is still 8000, now 8000 A, so on 0x14 the protection never trips until the value is lowered | emulated |
| HR 321, 2099 | 0x14 | accepted values | 0-8000 | 50-65535 | emulated |
| HR 321, 2099 | 0x16 (0x14 is still old) | accepted values | 50-65535 | 50-5000 | emulated |
| HR 321, 2099 | 0x16 (0x14 is still old) | default | 8000 | 240. An upgrade from any older App also sets it to 240, once; a value set afterwards stays | emulated |
| HR 2100, 2101 | 0x14 | what it does | Smart load in the plain Time mode still needs the SOC / voltage end value plus 5 % / 2.0 V inside the window, with the grid up too | With the grid or generator relay closed, Time mode keeps the port on for the whole window | emulated |
| HR 2101 b0 | 0x13 (0x11 is still old) | side effect | Independent | Forced to 0 while HR 2102 bit 0 is on | emulated |
| HR 2101, 2102 | 0x13 (0x11 is still old) | side effect | Restore defaults leaves HR 2101 as it is | Restore defaults sets HR 2101 and 2102 to 0 | static |
| HR 2101 b0 | 0x14 | what it does | Chooses what the busbar protection measures (off: backup, smart loads and non-backup, on: inverters and grid) | Turns the busbar protection on | emulated |
| HR 2101 b5-8 | 0x14 | what it does | Stored but never used | Smart port 1-4: Time together with SOC / voltage | emulated |
| HR 2102 | 0x13 (0x11 is still old) | new | Reads 0, writes are acknowledged and ignored | Stored. Bit 0 changes the generator, smart-load and AC-couple logic; bit 1 is stored but unused until 0x14 | emulated |
| HR 2102 b1 | 0x14 | what it does | Stored, no effect | Hides W016-W018 (IR 125 bits 0-2) | emulated |
| HR 2103 | 0x14 | new | Reads 0, writes are acknowledged and ignored | Shedding order, four ranks that must all differ. Default 0x3210 | emulated |
| HR 2104 | 0x14 | new | Reads 0, writes are acknowledged and ignored | 10-65535, default 800 | emulated |
| HR 4106, 4107 | 0x14 | where it comes from | Read back the gains of HR 4110 and 4111 instead of their own | Read back their own gains | emulated |

### GridBOSS: other differences

| register | from | what changed | before | since | proof |
|---|---|---|---|---|---|
| IR 122 b6-13 | 0x14 | when it applies | Needs more than 10.0 V on both legs of the port | The voltage is no longer looked at | emulated |
| IR 124 b0 | 0x13 (0x11 is still old) | when it applies | W000 shows whenever its cause is there | Hidden while HR 2102 bit 0 is on | emulated |
| IR 125 b0-2 | 0x14 | when it applies | HR 2102 bit 1 has no effect | HR 2102 bit 1 on hides W016, W017 and W018 | emulated |
| IR 500-505 | 0x13 (0x11 is still old) | new | Not served | Counts of relay closings | emulated |
| IR 506-513 | 0x13 (0x11 is still old) | new | Not served | Counts of over-current trips: 506-509 smart port 1-4, 510 grid, 511 generator, 512 non-backup, 513 backup | emulated |
| IR 506-509 | 0x14 | another quantity | Count only the over-current trips of smart ports 1-4 | Load shedding (HR 2103, 2104) adds 1 for each port it cuts, too | emulated |
| IR 514-519 | 0x13 (0x11 is still old) | new | Not served | Why each relay last opened | emulated |
| IR 518, 519 | 0x16 (0x14 is still old) | when it applies | Reason 0x0404 (all inverters report off-grid) can open the relay about 10 ms after the inverter's fast hand-over signal | Only after about 22 ms | emulated |
| IR 557-566 | 0x13 (0x11 is still old) | new | Not served | Added, at IR 558-567 on 0x13 and at 557-566 from 0x14 on | emulated |
| IR 583 | 0x14 | when it applies | (IR 584 on 0x13, IR 148 on 0x11) On 0x13 with HR 2102 bit 0 on, one enabled AC-couple port sets the on-grid bits of all four | With HR 2102 bit 0 on, only the ports set to AC couple in HR 20 get their on-grid bit, enabled in HR 229 or not. The bits of the other ports and bits 0-3 are cleared. Without that bit, too, a port loses its bits when HR 20 takes it out of AC couple (read only) | emulated |
| IR 589 | 0x14 | another quantity | Constant 5 (at IR 590 on 0x13) | Constant 6 | emulated |
| IR 589 | 0x16 (0x14 is still old) | another quantity | Constant 6 | Constant 7 | emulated |
| IR 597 | 0x13 (0x11 is still old) | when it applies | (IR 164) Set by the checks of 11 | Can also become 1 without a sent frame while W000 is active, if the update state (IR 598) is 1 or 2 and bit 8 or 9 of IR 585 is set | emulated |
| IR 600 | 0x14 | gone | Only 0x13's serializer fills it, and no frame can read it | Gone, the variable is at IR 599 | emulated |
| HR 9 | 0x13 (0x11 is still old) | another quantity | 0x1100 | 0x1300 | emulated |
| HR 2105-2107 | 0x14 | new | Read 0 | Served. Func 06 writes are ignored; in one state a func 10 write of 0xFFFF three times from HR 2105 on resets them | emulated |

### GridBOSS: not proven

| register | what is missing |
|---|---|
| IR 1-119 | The metering chip and the CAN / RS485 link to the inverter were not emulated; sameness rests on identical code, also in what the inverter sends |
| HR 2100-2102 | The generator warm-up logic of 0x14 uses HR 18, 170 and 4500 and wasn't varied. The wait beside it is HR 24, listed above. |
