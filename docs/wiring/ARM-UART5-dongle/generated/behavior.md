# How registers behave

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py) from [`data/behavior/`](../data/README.md#behavior-behavior-and-protocolyaml). Do not edit by hand.

What happens when a register is read or written, apart from its value. A register that isn't listed hasn't been examined for this, or showed nothing special:
each model's *Examined* line says which. *0x10* is a write with the multiple-write function. *Restart* and *factory reset* say what becomes of a value that was written.
How requests themselves are answered is in [`protocol.md`](protocol.md).

## 12000XP

Examined: App 0x07

| register | what it does | 0x10 | restart | factory reset | proof |
|---|---|---|---|---|---|
| IR 0 | Keeps an old value: the last state stays when the DSP goes silent; IR 60 bit 0 shows it after 5 s. |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x07, read_stale.py). |
| IR 1-2, 6, 12-13, 15, 18, 20-23, 38-39, 65-66, 107, 120-122, 124, 127-128, 193-196, 523, 525-530, 532-556, 579, 581-588, 594 | Keeps an old value: the last value stays when the DSP goes silent; IR 60 bit 0 shows it after 5 s. |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x07, read_stale.py). |
| IR 4, 83-84, 97, 99-104, 106, 557 | Keeps an old value: the last value stays when the battery goes silent; IR 62 bit 0 comes 70 s after the last battery frame (60 s for CAN, then a try on RS485). |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x07, read_stale.py). |
| IR 5 | Shows a new value late: 0 after a start until the battery's first frame. Keeps an old value: the last value stays when the battery goes silent; IR 62 bit 0 comes 70 s after the last battery frame (60 s for CAN, then a try on RS485). |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x07, read_stale.py). Cold boot of the image's own tasks with no frame for 10 s: 0 (read_boot.py, App 0x07, blank settings). |
| IR 7-8, 11, 16, 170 | Keeps an old value: the last power stays when the DSP goes silent; IR 60 bit 0 shows it after 5 s. |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x07, read_stale.py). |
| IR 28-29, 31, 34, 37 | Keeps an old value: goes on counting at the last power when the DSP is silent, for as long as that lasts. |  |  |  | emulated: Totals rose for all of the 40 s that every port was silent, 35 s of them with IR 60 bit 0 set (App 0x07, states 0x04 and 0x10, read_stale.py). |
| IR 40, 42, 46, 52, 58 | Keeps an old value: goes on counting at the last power when the DSP is silent, for as long as that lasts. |  |  |  | emulated: Totals rose for all of the 40 s that every port was silent, 35 s of them with IR 60 bit 0 set. |
| IR 90, 92 | Keeps an old value: the last value stays when the DSP goes silent; IR 60 bit 0 shows it after 5 s. |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM. |
| IR 5000 | Reading it changes something: with more than four battery packs, a read of IR 5000 that follows one of IR 5001-5126 moves on to the next four packs, for every client. |  |  |  | emulated: RAM writes were hooked for every register of both spaces: only the pack bank writes. The rule: tools/perpack_probe.py. |
| IR 5003 | Open: On a real unit with two packs, pack 1's capacity once showed the whole bank's (IR 97) for one poll. The cause isn't known. |  |  |  | unit, App 0x02: Capture of a real 12000XP: 280 in 63 of 64 uploads and 560 once. Pack 2 (IR 5033) never did. |
| HR 0 b8-9 | A write when the DSP is 0x08 also changes: whatever is written, the DSP takes the battery type as 0 and has no low battery cut-off or warning of its own; HR 100, 125 and 162-169 then do nothing there. A write when the battery type changes also changes: IR 4, 5 and 97 are cleared, or taken from the new source, at once. |  |  |  | emulated: exp_fmt.py: App 0x07's frames (format number 3) into the parsers of DSP xx08 and xx09 (control: type kept). The low battery test ran alone. Whether such a pair exists in the field isn't known. IR 4, 5, 97: the App's battery task 080359dc run with each type. |
| HR 2 |  | as 0x06 |  |  | emulated: 0x10 write through USART3, then read back (modbus_probe.py, test multi). Only all five at once. |
| HR 12-14 |  | as 0x06 |  |  | emulated: 0x10 write through USART3, then read back (modbus_probe.py, test multi). |
| HR 64-65 |  | as 0x06 |  |  | emulated: One 0x10 write of 50 and 51 to HR 64-65 (100 and 100 before) was acknowledged, and both read back. |
| HR 110 b14 | A write when off grid, load under 2.5 W for 10 s also changes: the output goes off, and on for 0.2 s every 3 s to look for a load. ⚠️ Small loads such as chargers or a router on standby can lose power. |  |  |  | emulated: dsp_xp.py; DSP 0x09 |
| HR 179 | A write also changes: bit 12 (PV arc detection) goes to 0, whatever the write is for. ⚠️ Any write turns PV arc-fault protection off, and only the inverter's screen can turn it on again. |  |  |  | emulated: docs/77. Not on Apps 0x03 to 0x06. |

## 18kPV

Examined: App 0x1B

| register | what it does | 0x10 | restart | factory reset | proof |
|---|---|---|---|---|---|
| IR 0 | Shows a new value late: 0 after a start until the DSP's first frame, and 1 (fault) from 3 s without one. |  |  |  | emulated: 101 empty reads, one each 30 ms. Run from a cold boot with no frame (read_boot.py, App 0x1B). |
| IR 1-3, 6, 12-15, 18-22, 38-39, 64-67, 107-108, 113, 120-123, 127-130, 140-146, 175 | Keeps an old value: the last value stays when the DSP goes silent; IR 0 = 1 and IR 60 bit 0 shows it after 3 s. |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x1B, read_stale.py). |
| IR 4 | Keeps an old value: with a lithium battery, the last value stays when the battery goes silent; IR 62 bit 0 comes 60 s after the last CAN frame, 70 s for brands that can also use RS485. With battery brand 5 no flag comes at all (docs/31 Q70). |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x1B, read_stale.py). |
| IR 5 | Shows a new value late: 0 after a start until the battery's first frame. Keeps an old value: the last value stays when the battery goes silent; IR 62 bit 0 comes 60 s after the last CAN frame, 70 s for brands that can also use RS485. With battery brand 5 no flag comes at all (docs/31 Q70). |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x1B, read_stale.py). Cold boot of the image's own tasks with no frame for 10 s: 0 (read_boot.py, App 0x1B, blank settings). |
| IR 7-11, 16-17, 24-25 | Keeps an old value: the last power stays for the 3 s until the DSP counts as lost, then it reads 0. |  |  |  | emulated: Same run with the DSP's time-out counter held at 0: the powers stay. Without: 0, and the energy totals stop (App 0x1B, states 0x04 and 0x10). |
| IR 26-27 | Keeps an old value: with an external meter (HR 1 bit 0 = 0) the last value stays when the meter goes silent, and reads 0 after about 13 s, with IR 62 bit 3. |  |  |  | emulated: Seen at 13.5 s after the start gate in a run with HR 1 = 0 and the meter silent (App 0x1B); the counter was read in the meter task of App 0x1B. |
| IR 81-84 | Shows a new value late: defaults (IR 81-82 66.0 A, IR 83 53.5 V, IR 84 40.0 V with blank settings) from a few seconds after a start until the battery's first frame. Keeps an old value: the last value stays when the battery goes silent; IR 62 bit 0 comes 60 s after the last CAN frame, 70 s for brands that can also use RS485. With battery brand 5 no flag comes at all (docs/31 Q70). |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x1B, read_stale.py). Cold boot of the image's own tasks with no frame for 10 s: 660, 660, 535, 400, also on App 0x2A (read_boot.py, blank settings). |
| IR 97-104, 106 | Keeps an old value: the last value stays when the battery goes silent; IR 62 bit 0 comes 60 s after the last CAN frame, 70 s for brands that can also use RS485. With battery brand 5 no flag comes at all (docs/31 Q70). |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x1B, read_stale.py). |
| IR 114 | Keeps an old value: worked out only while the inverter's own screen shows certain pages (home 6 and 8, data 12-16, 35, 48, 49). On any other page, such as the settings, the last value stays. |  |  |  | emulated: Own tasks, screen pages 0-63 answered in turn (lcdpages.py, App 0x1B, 0x0D, 0x0E, 0x2A; page 8 not on 0x0D). IR 27 follows on every page. That page 6 is the home page is read, not seen. |
| IR 153 | Keeps an old value: as IR 114: the last value stays while the inverter's screen is on another page. |  |  |  | emulated: Same run as IR 114: 300 W sent on page 6 reads 300; 700 W sent on page 20 still reads 300, and 700 back on page 6. |
| IR 170 | Keeps an old value: with AC coupling on (HR 179 bit 11) it is made from IR 114, and stays as long as that does. |  |  |  | emulated: Same run as IR 114, HR 179 b11 on: 5600 stays on page 20 and becomes 6400 on page 6. Without b11 it wasn't varied by page. |
| IR 5000-5019, 5030-5049, 5060-5079, 5090-5109 | Reading it changes something: with more than four battery packs, each read that starts in IR 5000-5126 moves on to the next four packs, for every client. |  |  |  | emulated: RAM writes were hooked for every register of both spaces: on App 0x1B only this bank writes. The rule: tools/perpack_probe.py. |
| HR 2 |  | as 0x06 |  |  | emulated: 0x10 write through USART3, then read back (modbus_probe.py, test multi). App 0x2A replies normally, but doesn't store it. |
| HR 12-14 |  | as 0x06 |  |  | emulated: 0x10 write through USART3, then read back (modbus_probe.py, test multi). App 0x2A needs all three. |
| HR 15, 64-65 |  | refused |  |  | emulated: 0x10 write through USART3, then read back (modbus_probe.py, test multi). Exception 3 in the dongle's framing, App 0x1B and 0x2A. |
| HR 83 | A write when App 0x2A, forced discharge on also changes: nothing at the write; inside the window HR 83 takes the place of the on-grid cut-off HR 105. ⚠️ the battery goes down to HR 83 even if HR 105 is higher; before 0x2A the higher of the two counted |  |  |  | emulated, App 0x2A: Cut-off and forced-discharge routines alone (settings.py fdstop): HR 83 = 20, HR 105 = 40: cut-off at 20 in the window, at 40 outside; 0x27 at 40 in both. |
| HR 110 b1 | A write when set to 1 also changes: the DSP's export limit goes to 0 W, whatever HR 21 bit 15 and HR 103 say. |  |  |  | emulated: words18.py 1 and 2 |
| HR 110 b2 | A write when set to 1 also changes: export stops (limit 0 W) and the DSP takes 45-65 Hz. ⚠️ The frequency limits stay at 45-65 Hz after it is set back to 0 (docs/78). |  |  |  | emulated: microgrid_18k.py, words18.py; DSP 0x1C and 0x2B |
| HR 226 b10 | A write when bit 10 (GridBOSS), App 0x1E and later also changes: nothing by the write; but the App sets bit 10 and clears HR 110 bit 15 by itself when the DSP (0x1D or later) reports a GridBOSS. ⚠️ a 0 written to bit 10 comes back on while the DSP reports it |  |  |  | emulated, App 0x1E: Own tasks with record 4 byte 10 bit 7 (settings.py dspwrites, App 0x1E, 0x2A): HR 226 0x0080 to 0x0480, HR 110 0x8400 to 0x0400. Not with DSP 0x1C or App 0x1C. A 0 written back is 1 again within 1 s. |

## 6000XP

Examined: App 0x12

| register | what it does | 0x10 | restart | factory reset | proof |
|---|---|---|---|---|---|
| IR 0 | Keeps an old value: the last state stays when the DSP goes silent; IR 60 bit 0 shows it after 5 s. |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x12, read_stale.py). |
| IR 1-3, 6, 12-13, 15, 18, 20-23, 38-39, 64-67, 105, 107, 120-122, 124, 127-128, 193-196, 521-522, 524-530, 532-556, 577-580, 582, 588 | Keeps an old value: the last value stays when the DSP goes silent; IR 60 bit 0 shows it after 5 s. |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x12, read_stale.py). |
| IR 4, 83-84, 97, 99-104, 106 | Keeps an old value: the last value stays when the battery goes silent; IR 62 bit 0 comes 70 s after the last battery frame (60 s for CAN, then a try on RS485). |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x12, read_stale.py). |
| IR 5 | Shows a new value late: 0 after a start until the battery's first frame. Keeps an old value: the last value stays when the battery goes silent; IR 62 bit 0 comes 70 s after the last battery frame (60 s for CAN, then a try on RS485). |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x12, read_stale.py). Cold boot of the image's own tasks with no frame for 10 s: 0 (read_boot.py, App 0x12, blank settings). |
| IR 11, 16, 170 | Keeps an old value: the last power stays when the DSP goes silent; IR 60 bit 0 shows it after 5 s. |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x12, read_stale.py). |
| IR 31, 34, 37 | Keeps an old value: goes on counting at the last power when the DSP is silent, for as long as that lasts. |  |  |  | emulated: Totals rose for all of the 40 s that every port was silent, 35 s of them with IR 60 bit 0 set (App 0x12, states 0x04 and 0x10, read_stale.py). |
| IR 46, 52 | Keeps an old value: goes on counting at the last power when the DSP is silent, for as long as that lasts. |  |  |  | emulated: Totals rose for all of the 40 s that every port was silent, 35 s of them with IR 60 bit 0 set. |
| IR 90, 92 | Keeps an old value: the last value stays when the DSP goes silent; IR 60 bit 0 shows it after 5 s. |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM. |
| IR 5000 | Reading it changes something: with more than four battery packs, a read of IR 5000 that follows one of IR 5001-5126 moves on to the next four packs, for every client. |  |  |  | emulated: RAM writes were hooked for every register of both spaces: only the pack bank writes. The rule: tools/perpack_probe.py. |
| HR 0 b8-9 | A write when the DSP is 0x11 or older also changes: whatever is written, the DSP takes the battery type as 0 and has no low battery cut-off or warning of its own; HR 100, 125 and 162-169 then do nothing there. A write when the battery type changes also changes: IR 4, 5 and 97 are cleared, or taken from the new source, at once. |  |  |  | emulated: exp_fmt.py: App 0x12's frames (format number 8) into the parsers of DSP xx11 and xx12 (control: type kept). The low battery test ran alone. Older than xx11 is read. Whether such a pair exists isn't known. IR 4, 5, 97: the App's battery task 0801b390 run with each type. |
| HR 2 |  | as 0x06 |  |  | emulated: 0x10 write through USART3, then read back (modbus_probe.py, test multi). Only all five at once. |
| HR 12-14, 64-65 |  | as 0x06 |  |  | emulated: 0x10 write through USART3, then read back (modbus_probe.py, test multi). |
| HR 110 b14 | A write when off grid, load under 1.0 W for 10 s also changes: the output goes off, and on for 0.2 s every 3 s to look for a load. ⚠️ Small loads such as chargers or a router on standby can lose power. |  |  |  | emulated: dsp_xp.py; DSP 0x12 |

## XR 60

Examined: App 0x07

| register | what it does | 0x10 | restart | factory reset | proof |
|---|---|---|---|---|---|
| IR 0 | Shows a new value late: 0 after a start until the DSP's first frame, and 1 (fault) from 3 s without one. |  |  |  | emulated: 101 empty reads, one each 30 ms. Run from a cold boot with no frame (read_boot.py, App 0x07). |
| IR 1-3, 6, 12-15, 18-22, 38-39, 64-67, 107-108, 113, 120-123, 127-130, 140-146, 148, 151, 170, 175, 232 | Keeps an old value: the last value stays when the DSP goes silent; IR 0 = 1 and IR 60 bit 0 shows it after 3 s. |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x07, read_stale.py). |
| IR 4 | Keeps an old value: with a lithium battery, the last value stays when the battery goes silent; IR 62 bit 0 comes 60 s after the last CAN frame. With battery brand 5 no flag comes at all (docs/31 Q70). |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x07, read_stale.py). |
| IR 5 | Shows a new value late: 0 after a start until the battery's first frame. Keeps an old value: the last value stays when the battery goes silent; IR 62 bit 0 comes 60 s after the last CAN frame. With battery brand 5 no flag comes at all (docs/31 Q70). |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x07, read_stale.py). Cold boot of the image's own tasks with no frame for 10 s: 0 (read_boot.py, App 0x07, blank settings). |
| IR 7-11, 16-17, 24-25 | Keeps an old value: the last power stays for the 3 s until the DSP counts as lost, then it reads 0. |  |  |  | emulated: Same run with the DSP's time-out counter held at 0: the powers stay. Without: 0, and the energy totals stop (App 0x07, states 0x04 and 0x10). |
| IR 26-27 | Keeps an old value: with an external meter (HR 1 bit 0 = 0) the last value stays when the meter goes silent, and reads 0 after about 13 s, with IR 62 bit 3. |  |  |  | emulated: Seen at 13.5 s after the start gate in a run with HR 1 = 0 and the meter silent (App 0x07); the counter was read in the meter task of App 0x1B. |
| IR 81-84, 97, 99-104, 106 | Keeps an old value: the last value stays when the battery goes silent; IR 62 bit 0 comes 60 s after the last CAN frame. With battery brand 5 no flag comes at all (docs/31 Q70). |  |  |  | emulated: The image's own tasks ran 70 s with every port silent and plausible values in RAM (App 0x07, read_stale.py). |
| IR 5000-5019, 5030-5049, 5060-5079, 5090-5109 | Reading it changes something: with more than four battery packs, each read that starts in IR 5000-5126 moves on to the next four packs, for every client. |  |  |  | emulated: RAM writes were hooked for every register of both spaces: on App 0x1B only this bank writes. The rule: tools/perpack_probe.py. |
| HR 2 | Acknowledged but not stored: any serial number, with 0x06 or 0x10, unless the request's own serial field has a special value. | acknowledged, not stored |  |  | emulated: Normal replies, and the serial number stayed zero (modbus_probe.py, tests errors and multi). The special value was read in code (0x08056880). |
| HR 12-14 |  | as 0x06 |  |  | emulated: 0x10 write through USART3, then read back (modbus_probe.py, test multi). |
| HR 15, 64-65 |  | refused |  |  | emulated: 0x10 write through USART3, then read back (modbus_probe.py, test multi). Exception 3 in the dongle's framing; standard Modbus stores it. |

## GridBOSS

Examined: App 0x16

| register | what it does | 0x10 | restart | factory reset | proof |
|---|---|---|---|---|---|
| IR 124 | The words of one value can come from two moments: a timer interrupt writes the warning word even inside one request. |  |  |  | emulated: 0x8000 changed to 0x10000 between the two loads: both words read set (App 0x16, read_split.py). Each bit is still right by itself. |
| IR 580-582 | Keeps an old value: the inverter's last value stays when its CAN frames stop; IR 577 = 2 and the W000 flag come after 801 passes of its task without a frame. |  |  |  | emulated: The time-out routine was run across the loss with the three values marked: IR 577 went from 4 to 2 at pass 801, the values stayed (App 0x16, read_gblink.py). The length of a pass wasn't measured. |
| HR 2, 12-14 |  | as 0x06 |  |  | emulated: 0x10 write through USART3, then read back (modbus_probe.py, test multi). |
| HR 15, 64-65 |  | refused |  |  | emulated: 0x10 write through USART3, then read back (modbus_probe.py, test multi). Exception 3. |
| HR 2101 | Returns what another read or write left behind: In standard Modbus a read returns the last reply's bytes. Only the dongle's framing reads it.. |  |  |  | emulated: gridboss_hr2101.py on App 0x11, 0x13, 0x14 and 0x16: a standard read returns the value of HR 64 or HR 7, whichever was read last; the dongle's framing returns the real one. |
| HR 2102-2107 | Returns what another read or write left behind: In standard Modbus a read returns the last reply's bytes. Only the dongle's framing reads it.. |  |  |  | static: The standard Modbus read handler 0x0800E850 fills in only HR 0-499 and 4500-4999. HR 2101 was run. |
