# docs/75 — 18kPV registers that newer firmware added (App 0x1C to 0x2A)

What the numbers mean that App 0x1B, the reference of our register map, doesn't serve. As data: `data/newer/18kpv.yaml`, printed as
[newer-registers](wiring/ARM-UART5-dongle/generated/newer-registers.md).

- **Images:** App 0x2A, 0x27 and 0x1B, and DSP 0x2B. **From** is the first App version, by HR 9's high byte; it comes from the write and read runs of all versions
  ([docs/69](69-registers-by-firmware.md)).
- **Proof:** E = emulated on App 0x2A, S = read in the code, L = only a label on EG4's site, V = taken from docs/69 and not run again. All write ranges and defaults are E.
- "Rating" is the unit's rated power, 120 on the 12 kW unit.
- The App's decisions were run; what the DSP then does wasn't. **No real unit was tried.**

## Settings

| register | what it does | unit | accepts (default) | from | proof | where (App 0x2A, 0x08……) |
|---|---|---|---|---|---|---|
| HR 225 | password for a protected page of the inverter's screen. The number typed is compared with it: equal opens the page, else back | – | 0-65535 (0) | 0x16, so 0x1B has it | E; compare also S on 0x1B and 0x27 | 0805859c |
| HR 229 | time without a Modbus request until standby, with HR 226 b6 on. A second request ends the standby | **0.1 h** | 1-65535 (360 = 36 h) | 0x26 | E: value 2 = 36000 passes of 20 ms = 720 s | 0806ab98, loop 0806cf0c |
| HR 231 | on 0x2A a read-only copy of HR 90; a write is answered and ignored. 0x1C-0x27: an internal word | V | ignored | 0x2A | E, V | 0806f440 |
| HR 233 b0 / HR 234 | quick charge / minutes left. b0 sets 60. Falls 1 a minute, at 0 b0 clears itself. 234 is refused while b0 is 0 | min | 1-65535 | 0x18 | E | 0805f30c |
| HR 233 b1 | battery backup: charges at once, sets HR 67 to 100 (or HR 159 to 57.6 V) | – | 0-1 | 0x18 | E, V | 0805f30c |
| HR 233 b3 | weekly schedule in place of the daily windows | – | 0-1 (0) | 0x21 | E | 08047aba, 0805e2dc |
| HR 233 b4-7 | dry contact and port mode: 2 low-battery load, 3 smart load | – | 0-15 (0) | 0x1E | S | 080604e4, 08060e38 |
| HR 233 b8-9 | what the generator input is used for (codes open) | – | 0-3 | 0x1E | V | DSP |
| HR 233 b12 | "sporadic charge": while AC charge runs, a new random cap on its power each minute, from 2 % of rated power to the set power | – | 0-1 | 0x21 | V + L | |
| HR 236 | lead-acid: % of HR 204 under which charging goes to the float voltage ([docs/76](76-raising-confidence.md)) | – | 1-255 (1) | 0x18 | V | |
| HR 238/239, 240 | low-battery load: window start/end, power threshold | h+min, 0.1 kW | time (0:00), 0-255 (0) | 0x1E | E range, S use | 080604e4 |
| HR 241 | writes HR 110 b10: 1 sets it, 0 clears it | – | 0-1 stored (1) | 0x1B | V | |
| HR 242 | limit for fault E023 (neutral) | 0.1 V | any (300) | 0x1B | V, S in DSP | |
| HR 243-247, 255, 267 | answered, nothing stored, read 0 | – | – | | E | |
| HR 248-250, 251 | CT rating of phases A-C and direction bits (b0-2 = A-C) of a WattNode meter (HR 1 b1-2 = 1) | A | 0-6000; 251 only with **bit 5 set** (32-39). All 4 with func 0x10 | 0x1E | E | 08047cb8 |
| HR 252 | breaker rating; the parallel master limits power when a phase current x 1.25 is above it | A | 50-5000 (5000) | 0x1E | E range, V use | DSP 86725 |
| HR 253, 254 | restart margin after a stop, SOC and voltage; only used from 0x2A | %, 0.1 V | 5-80 (5), 20-100 (20) | 0x1E | E | 0805e398, 0805eb84, 0805f30c |
| HR 256-259 | generator windows 1 and 2, start and end | h+min | time (0:00-23:59, 0:00-0:00) | 0x20 | E range, S use | 080635f4 |
| HR 260 | highest PV voltage, 5 V hysteresis (DSP 0x20 or later) | 1 V | 550-595 (550) | 0x20 | E range, V use | DSP |
| HR 261 | how long a reduced per-phase power limit is held (DSP 0x26 or later); 1 min a step, by a run of the DSP task that counts it | min | 0-255 (45) | 0x26 | E range, V use | DSP |
| HR 262 | nothing: takes 0 only, reads 0 | – | 0 | 0x21 | E | |
| HR 263 | self-test: 1 starts, 0 stops, 1-10 choose the step shown at IR 1000-1026, 11 shows nothing | – | 0-11 (0) | 0x2A | E | 0806ad34 |
| HR 264-266 | date and time of the first start: year (low byte) + month, day + hour, minute + second | – | ignored | **0x27** (0x26 answers 0) | E filling when blank; storage on 0x27 E | 0801ed18 |
| HR 268 | ceiling for HR 103, export limit | 0.1 kW | 1-255 (255) | 0x25 | E range, V effect | |
| HR 269-274 | off-grid mode windows 1-3; need HR 110 b14 | h+min | time (0:00-23:59, then 0:00-0:00) | 0x26 | E | 0806aa9c |
| HR 275, 276 | forced discharge power in window 2, 3 (window 1: HR 82) | 0.1 kW | 0-rating (rating) | 0x2A | E | 0805e398 |
| HR 277, 278 | its stop voltage (HR 202) | 0.1 V | 400-560 (400) | 0x2A | E | |
| HR 279, 280 | its stop SOC (HR 83) | % | HR 125-100 (20); high byte ignored | 0x2A | E | |
| HR 335 b0-3 | use of the meter's RS-485 port: 0 Modbus, 3 production meter (then only its energy totals are read, IR 252-255) | – | any word (0) | 0x2A | S + L | 0807a2c8, 08078c96 |
| HR 335 b4-15 | b4 and b5 are cleared by a factory reset; no use found | – | | 0x2A | open | 0801febc |
| HR 336 | normal ramp rate, higher is faster (DSP 0x27 or later); 0.1 % of rated power per second by a read of the DSP code | 0.1 %/s | 1-1000 (1000) | 0x27 | E range, V use | DSP 8b9f7 |
| HR 337, 338 | charge first power in window 2, 3 (HR 74) | 0.1 kW | 0-rating (rating) | 0x2A | E | 0805eb84 |
| HR 339, 340 | its stop voltage (HR 201) | 0.1 V | 480-590 (560) | 0x2A | E | |
| HR 341, 342 | its stop SOC (HR 75) | % | 0-100 (100) | 0x2A | E | |
| HR 343, 344 | AC charge power in window 2, 3 (HR 66) | 0.1 kW | 0-rating (rating) | 0x2A | E | 0805f30c |
| HR 345, 346 | AC charge start voltage (HR 158) | 0.1 V | 400-540 (400), ≤ end − HR 254 | 0x2A | E | |
| HR 347, 348 | AC charge end voltage (HR 159) | 0.1 V | 420-590 (560), ≥ start + HR 254 | 0x2A | E | |
| HR 349, 350 | AC charge start SOC (HR 160) | % | 0-90 (5), < stop | 0x2A | E | |
| HR 351, 352 | AC charge stop SOC (HR 67) | % | 6-101 (100), > start | 0x2A | E | |
| HR 353-369 | refused. 355 reads the value of 335 (leftover) | – | – | | E | |
| HR 370-375 | smart load windows 1-3 | h+min | time (0:00-23:59, then 0:00-0:00) | 0x2A | E | 08060e38 |
| HR 500-723 | weekly schedule, below | | | 0x21 (readable 0x1E) | E | 08047cb8 |
| HR 1000-1020 | arc-fault board, below | | | 0x2A | S, E range | 08041acc-0804329c |
| HR 1100-1116 | DSP debug console, below | | | 0x27 write, 0x2A read | S, E range | 08020ebc-08021268 |

Times: start and end are one register each, hour (0-23) in the low byte and minute (0-59) in the high byte. All 0:00-23:59 accepted, 24:00, x:60 and 255 refused (E).

### How windows 1, 2 and 3 work (E)
- A window runs from its start up to, not including, its end. Start after end goes over midnight. Start = end is off. 0:00-23:59 is always.
- The first active window of 1, 2, 3 decides, and its own power and limits apply.
- **AC charge is the exception.** Windows 2 and 3 use their own values only while **HR 120 b1-3 = 2** (time and battery level). With 0 or 1, window 1's values serve all three.
- By SOC or by voltage: HR 179 b9 for charging, b10 for discharging.
- AC charge starts below its start value (example: start 15, on at 14) and stops at its stop value. Charge first stops at the stop value; by voltage it starts again HR 254 lower.
  Forced discharge stops at the stop value and starts again HR 253 % (or HR 254) higher.

### Weekly schedule, HR 500-723 (E)
Write: func 0x10 only, exactly 8 registers, first register = base + 8 x day, day 0 = Monday (S: clock's weekday − 1). Any other start, count or func 0x06 is refused.

| base | function | power (0.1 kW) | SOC | voltage (0.1 V) |
|---|---|---|---|---|
| 500 | AC charge | 0-rating | 6-100, above HR 160 | 420-590, ≥ HR 158 + HR 254 |
| 556 | charge first | 0-rating | 0-100 | 480-590 |
| 612 | forced discharge | 0-rating | 0-100 | 400-560 |
| 668 | peak shaving | 0-254 | 10-100 | 401-590 |

| word | window 1 | word | window 2 |
|---|---|---|---|
| +0 | power (low byte), SOC limit (high byte) | +4 | the same |
| +1 | voltage limit | +5 | |
| +2 | start: hour low, minute high | +6 | |
| +3 | end | +7 | |

- Two windows a day, no third. Start after end is refused, so no window over midnight. Start = end is off, and 8 zeros clear the day.
- Start SOC and voltage of AC charge stay HR 160 and HR 158. In weekly mode the day's power and limit apply with every AC charge type.
- **Switching (was open):** with HR 233 b3 on, the daily windows are ignored at once. With a daily window of 0:00-23:59 and an empty Monday, all three (AC charge, charge first, forced
  discharge) are off on Monday; on Tuesday, with a table, they run only in its windows.
- **A read has another order.** Bytes from HR 500 (AC charge, then charge first at +112) and from HR 612 (forced discharge, then peak shaving at +112), each field for days 0-6:
  +0 power 1, +7 SOC 1, +14 voltage 1 (words), +28 start hour 1, +35 start minute 1, +42 end hour 1, +49 end minute 1, +56 power 2, +63 SOC 2, +70 voltage 2 (words), +84, +91 start 2, +98, +105 end 2.
  Fields begin on odd bytes, so a register holds two different fields or days. (E by writing one marked day.)
- Not run: peak shaving's use of the table (static only).

### Arc-fault board, HR 1000-1020 (S; ranges E)
| register | content |
|---|---|
| 1000 | brand: 1 (EG4's names point to Fonrich), 2 another maker. Found by the inverter; writable 1-2, which also sets HR 180 to that brand's default |
| 1001 | b0 the board takes settings (its version is high enough), b1 settings differ or failed, b2 settings confirmed |
| 1002, 1003 | software and algorithm version |
| 1004-1017 | 14 settings words passed to the board, read back and compared. Func 0x10 with all 14. Their meaning is the maker's (open) |
| 1018 | first word as the board returned it |
| 1019, 1021-1050 | nothing |
| 1020 | arc events in one day after which a raw recording is fetched and kept, 1-255 (1), brand 2 only. Read it with func 0x14 |

EG4's names: BIT_AFCI_BRAND, BIT_FONRICH_SUPPORT_OTA / _OTA_STATUS, HOLD_AFCI_SOFTWARE_VERSION, HOLD_AFCI_ALGORITHM_VERSION, HOLD_FONRICH_AFCI_OTA_0-13 (docs/65:367-370).

### HR 1100-1116: a debug console of the DSP (S on both sides; ranges E)
The "device" at the other end is **the inverter's own DSP**: the text goes over the ARM-DSP link (link version 3) and the DSP's command reader (dsp18k2B 00094fb0) takes it. Kept in RAM only.

| register | content | accepts (start value) |
|---|---|---|
| 1100, 1101, 1102, 1103 | recording trigger: signal number, mode, sign (1 = negative), level | 0-99, 1-4 (1), 0-1, any |
| 1104-1107 | the four signals to record | 0-99 |
| 1108, 1109 | sample divider, number of samples | 0-500 (1), 0-500 (500) |
| 1110 | channel to read back | 1-4 (1) |
| 1111, 1112 | number and new value of an internal DSP value | refused until unlocked, then 0-99, 0-9999 |
| 1113 | status page, a character code | 0-126 (49) |
| 1114 | message to send: 1 status page, 2 recording set-up, 3 read back; 4 write an internal value (unlocked only) | 0-3 |
| 1115 | unlock number | any (0) |
| 1116 | transfer state, read only | – |

The answer is read with Modbus func 0x07 (080478ec). ⚠️ With the unlock, 1111/1112 change control values of the running power stage. **Don't write any of these registers.** The unlock numbers are left out of this
repo on purpose.

## Readings

| register | content | from | proof |
|---|---|---|---|
| IR 67 / IR 151 | battery temperature / over-current trip count (was IR 67) | 0x26 | V |
| IR 152 | number of arc events | 0x2A | S |
| IR 210 | seconds left of a quick charge | 0x26 | E |
| IR 231 | low byte: why the generator last started; high byte: why it stopped, codes below | 0x2A (0x27 constant, E) | S codes, E layout |
| IR 232 | smart load power, W | 0x1F | E |
| IR 240 | arc recording: b0 stored, b1 triggered, b2 being read | 0x2A | E layout, S meaning |
| IR 252-253, 254-255 | production meter energy totals, 0.1 kWh, low word first | 0x2A (0x27 constant, E) | E scale, S source; which is export and which import is from the meter's register list |
| IR 1000 / 1001 | self-test step shown / running (1-10) | 0x2A | E |
| IR 1002 / 1003 | result: 1 running, 2 passed, 3 failed, 4 skipped / reason bits | 0x2A | E / S |
| IR 1004-1026 | measured values, differ per step (step 1: IR 1008 battery V, 1009 SOC; step 2: grid voltages; 3-4: PV voltages) | 0x2A | S, low |

Generator start codes: 1 by hand (HR 110 b7), 2 quick charge, 3 battery may not discharge, 4 discharge blocked, 5 battery low, 6 below the start level in a window, 7 battery asks for charge, 8 other charge request.
Stop: 1 not allowed or needed, 2 no battery type or a fault, 3 grid back, 4 grid back after a start by hand, 5 by hand, 6 quick charge over, 7 stop level or end of window. (S, 080635f4)

## Open
- HR 335 codes 1, 2 and b4-15; HR 233 b8-9 codes; HR 236.
- HR 229: requests are counted for one Modbus port of the ARM. Which connector that is wasn't traced.
- HR 1004-1017 single words, and the signal numbers of HR 1100-1107: only the maker's lists would tell.
- Self-test: only steps 1-5 ran in the bench, because nothing answers for the DSP. Steps 6-10 and all pass/fail limits are static.
- The scheduler decisions are emulated; what the DSP then does is not. Nothing was tried on a real unit.


## Rerun

    REGVER_DIR=<folder with the App images> python3 tools/regs18k2a.py
