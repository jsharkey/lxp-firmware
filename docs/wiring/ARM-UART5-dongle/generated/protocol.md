# How requests are answered

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py) from [`data/protocol.yaml`](../data/README.md#behavior-behavior-and-protocolyaml). Do not edit by hand.

How each model's factory firmware answers a Modbus request, whichever register it is about. *Emulated* means that the image's own code ran; no real unit was used unless it says *unit*.

## Does a request need the inverter's own serial number?

| model | answer | proof |
|---|---|---|
| 12000XP | No. A request with another serial number, or with zeros, is answered like any other, writes included. The reply always carries the inverter's own serial number. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test serial_check. A real unit (App 0x02, capture) answers EG4's cloud reads, which carry zeros, with its own serial. |
| 18kPV | No. A request with another serial number, or with zeros, is answered like any other, writes included. The reply always carries the inverter's own serial number. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py): test serial_check, HR 15 read and HR 64 written with a wrong and a zero serial. |
| 6000XP | No. A request with another serial number, or with zeros, is answered like any other, writes included. The reply always carries the inverter's own serial number. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py): test serial_check, HR 15 read and HR 64 written with a wrong and a zero serial. |
| XR 60 | No. A request with another serial number, or with zeros, is answered like any other, writes included. The reply always carries the inverter's own serial number. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py): test serial_check, HR 15 read and HR 64 written with a wrong and a zero serial. |
| GridBOSS | No. A request with another serial number, or with zeros, is answered like any other, writes included. The reply always carries the inverter's own serial number. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py): test serial_check, HR 15 read and HR 64 written with a wrong and a zero serial. |

## What does a request to address 0 get?

| model | answer | proof |
|---|---|---|
| 12000XP | A normal reply, sent from the unit's own address (1 unless HR 15 was changed), in both framings. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests address and move_address. A real unit (App 0x02, capture) answers reads sent to address 0 from address 1. |
| 18kPV | A normal reply. In standard Modbus it comes from address 0. In the dongle's framing it comes from the unit's own address on App 0x1B, and from address 0 on App 0x2A. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests address and move_address (own address 1 and 5). |
| 6000XP | A normal reply, sent from the unit's own address, in both framings. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests address and move_address. |
| XR 60 | A normal reply, sent from address 0, in both framings. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test address. |
| GridBOSS | A normal reply. In the dongle's framing it comes from the unit's own address, in standard Modbus from address 0. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests address and move_address. |

## What does a request to another address get?

| model | answer | proof |
|---|---|---|
| 12000XP | No reply. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py): reads sent to addresses 2, 247 and 255, each followed by a good read that was answered. |
| 18kPV | No reply. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py): reads sent to addresses 2, 247 and 255, each followed by a good read that was answered. |
| 6000XP | No reply. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py): reads sent to addresses 2, 247 and 255, each followed by a good read that was answered. |
| XR 60 | No reply. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py): reads sent to addresses 2, 247 and 255, each followed by a good read that was answered. |
| GridBOSS | No reply. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py): reads sent to addresses 2, 247 and 255, each followed by a good read that was answered. |

## When does a new Modbus address (HR 15) take effect?

| model | answer | proof |
|---|---|---|
| 12000XP | At once. The reply to the write still comes from the old address, and after it only the new address and 0 are answered. HR 15 accepts 0: then only address 0 is answered, which can set it back. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests move_address (1 to 5 and back) and address_setting_0. |
| 18kPV | At once. The reply to the write still comes from the old address, and after it only the new address and 0 are answered. HR 15 accepts 0: then only address 0 is answered, which can set it back. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests move_address (1 to 5 and back) and address_setting_0. |
| 6000XP | At once. The reply to the write still comes from the old address, and after it only the new address and 0 are answered. HR 15 accepts 0: then only address 0 is answered, which can set it back. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests move_address (1 to 5 and back) and address_setting_0. |
| XR 60 | At once. The reply to the write still comes from the old address, and after it only the new address and 0 are answered. HR 15 accepts 0: then only address 0 is answered, which can set it back. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests move_address (1 to 5 and back) and address_setting_0. |
| GridBOSS | At once. The reply to the write still comes from the old address, and after it only the new address and 0 are answered. HR 15 accepts 0: then only address 0 is answered, which can set it back. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests move_address (1 to 5 and back) and address_setting_0. |

## Which serial ports serve registers, and at which speed?

| model | answer | proof |
|---|---|---|
| 12000XP | One: USART3, the dongle port, at 19200 baud. The other ports, as set up at the first start, don't answer. | emulated, App 0x07: Reads in both framings sent to all five UARTs at the speed set (modbus_ports.py); the USART3 read was the control. Parallel or meter settings weren't varied. |
| 18kPV | USART3, the dongle port, at 19200 baud. UART5, the meter port, as well when HR 1 bit 0 is 1, with the same rules; otherwise it asks a meter itself. | emulated, App 0x1B, 0x2A: modbus_ports.py on both Apps: all UARTs, before and after writing HR 1 = 1 and 5. UART5 answered at 19200 on App 0x1B, and at the meter's 2400 right after the change on 0x2A. |
| 6000XP | One: USART3, the dongle port, at 19200 baud. The other ports, as set up at the first start, don't answer. | emulated, App 0x12: Reads in both framings sent to all five UARTs at the speed set (modbus_ports.py); the USART3 read was the control. Parallel or meter settings weren't varied. |
| XR 60 | USART3, the dongle port, at 19200 baud, and UART4 at 9600. UART5, the meter port, as well when HR 1 bit 0 is 1, at 19200; otherwise it asks a meter itself. The same rules hold on each. | emulated, App 0x07: modbus_ports.py: all UARTs, before and after writing HR 1 = 1 and 3. |
| GridBOSS | One: USART3, the dongle port, at 19200 baud. No other UART is set up. | emulated, App 0x16: modbus_ports.py: the baud registers of the other four stay 0, also after writing HR 1 = 1. |

## Does the dongle port answer standard Modbus, without the serial number?

| model | answer | proof |
|---|---|---|
| 12000XP | Yes, but not at once. The port starts in the dongle's framing. After three standard 8-byte requests in a row that got no reply, sent at least about 0.1 s apart, it changes over: the fourth is answered, and requests with a serial number get no reply. Five requests in a row with a bad CRC, or five in the dongle's framing, change it back. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests plain_repeat, plain_return, plain_fast (90 ms apart: never) and plain_interrupted (a good dongle request starts the count again). |
| 18kPV | Yes, always, beside the dongle's framing, for functions 0x03, 0x04 and 0x06. App 0x2A also takes 0x10. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests control, plain_repeat and plain_16: both framings mixed freely. |
| 6000XP | Yes, but not at once. The port starts in the dongle's framing. After three standard 8-byte requests in a row that got no reply, sent at least about 0.1 s apart, it changes over: the fourth is answered, and requests with a serial number get no reply. Five requests in a row with a bad CRC, or five in the dongle's framing, change it back. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests plain_repeat, plain_return, plain_fast (90 ms apart: never) and plain_interrupted (a good dongle request starts the count again). |
| XR 60 | Yes, always, beside the dongle's framing, for functions 0x03, 0x04, 0x06 and 0x10. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests control, plain_repeat and plain_16: both framings mixed freely. |
| GridBOSS | Yes, always, beside the dongle's framing, for functions 0x03, 0x04 and 0x06. But not every holding register can be read that way. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests control and plain_repeat. See plain_registers. |

## Does standard Modbus read the same registers as the dongle's framing?

| model | answer | proof |
|---|---|---|
| 12000XP | Yes. One function serves both. | static, App 0x07: The read handler 0x0801EF68 builds both replies from the same getters and differs only in byte order. |
| 18kPV | ⚠️ open: App 0x2A has more holding registers in standard Modbus only, around 40718-41190 and 50000-51124 (seen in code). Reading each number in both framings with a filled buffer would list them. | |
| 6000XP | Yes. One function serves both. | static, App 0x12: The read handler 0x0803604C builds both replies from the same getters and differs only in byte order. |
| XR 60 | ⚠️ open: Many more blocks of holding registers from 40000 up exist in standard Modbus only (seen in code). Reading each number in both framings with a filled buffer would list them. | |
| GridBOSS | No. HR 2000-2499 and 4097-4199, so also HR 2101, are read only with the dongle's framing. In standard Modbus a read of them returns the bytes of the last reply, without an error. Writes work in both. | emulated, App 0x11-0x16: HR 2101 written, then read both ways after reads of HR 64 and HR 7: the standard reply was HR 64's or HR 7's data (gridboss_hr2101.py; also App 0x11, 0x13, 0x14). Block limits read in code. |

## What does an unsupported function code get?

| model | answer | proof |
|---|---|---|
| 12000XP | No reply, not an exception. The next request is answered normally. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test functions: 0x01, 0x02, 0x05, 0x0F, 0x11, 0x14, 0x16, 0x17, 0x2B. |
| 18kPV | No reply, not an exception. On App 0x2A functions 0x14 and 0x16 are answered: 0x14 sends a 768-byte block, 0x16 is treated as a write. If the serial number contains the digits 1, 2 or 3, the rest of that request can be taken for a new one, and the next request then gets no reply either. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests functions and function_then_wait, serial 1234567890: reads right after an unknown function. |
| 6000XP | No reply, not an exception. The next request is answered normally. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test functions: 0x01, 0x02, 0x05, 0x0F, 0x11, 0x14, 0x16, 0x17, 0x2B. |
| XR 60 | No reply, not an exception, except for 0x14, which sends a 768-byte block, and 0x16, which is treated as a write. If the serial number contains the digits 1, 2 or 3, the rest of that request can be taken for a new one, and the next request then gets no reply either. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests functions and function_then_wait, serial 1234567890: reads right after an unknown function. |
| GridBOSS | No reply, not an exception. If the serial number contains the digits 1, 2 or 3, the rest of that request can be taken for a new one, and the next request then gets no reply either. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests functions and function_then_wait, serial 1234567890: none of nine reads sent right after one was answered. |

## Does function 0x10 work on ordinary settings?

| model | answer | proof |
|---|---|---|
| 12000XP | Yes, in both framings. The Modbus PDF allows it only for the serial number and the time. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests multi and plain_16: HR 64 and 65 in one write; both read back. |
| 18kPV | Not in the dongle's framing: a write has to start at HR 0, 2, 12, 126, 5000 or 5016, on App 0x2A also at 248, 1004 or a schedule from 500. Others get exception 3. In standard Modbus App 0x2A takes ordinary settings, and App 0x1B doesn't answer. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests multi, plain_16. Refused at HR 15, 21, 64. The starts were read in code; 0, 2, 12, 126, 500, 5000, 5016 were run. |
| 6000XP | Yes, in both framings. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests multi and plain_16: HR 64 and 65 in one write; both read back. |
| XR 60 | Not in the dongle's framing: a write has to start at HR 0, 2, 12, 126, 248, 1004, 5000, 5016, 5100 or a schedule from 500. Others get exception 3. In standard Modbus it works. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests multi, plain_16. Refused at HR 15, 21, 64. The starts were read in code; 0, 2, 12, 126, 500, 5000, 5016 were run. |
| GridBOSS | No. A write has to start at HR 0, 2, 12 or 126, or at 2105 in one mode, and use the dongle's framing. Others get exception 3. In standard Modbus function 0x10 gets no reply. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests multi, plain_16. Refused at HR 15, 21, 64, 500, 5000, 5016. The starts were read in code; 0, 2, 12 and 126 were run. |

## What does a request with a bad CRC get?

| model | answer | proof |
|---|---|---|
| 12000XP | No reply, and nothing is stored. The next request is answered. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test bad_crc: a read and a write of HR 64, each followed by a good read. |
| 18kPV | No reply, and nothing is stored. After a request in the dongle's framing the next one is answered. After a standard one the next one is lost too. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test bad_crc: a read and a write of HR 64, each followed by good reads. |
| 6000XP | No reply, and nothing is stored. The next request is answered. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test bad_crc: a read and a write of HR 64, each followed by a good read. |
| XR 60 | No reply, and nothing is stored. After a request in the dongle's framing the next one is answered. After a standard one the next one is lost too. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test bad_crc: a read and a write of HR 64, each followed by good reads. |
| GridBOSS | No reply, and nothing is stored. After a request in the dongle's framing the next one is answered. After a standard one the next one is lost too. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test bad_crc: a read and a write of HR 64, each followed by good reads. |

## What happens after a request that was cut off, and how long until the unit has forgotten it?

| model | answer | proof |
|---|---|---|
| 12000XP | No reply, and the next request can be lost as well, because its bytes complete the old one. The one after that is answered. The unit forgets a cut request after about 0.1 s of silence, and then nothing more is lost. | emulated, App 0x07: Cuts after 1-17 bytes, then silences of 0.06-10 s before the next read (tests cut_* and gap_*): lost after 60 ms, answered after 150 ms. In code 10 passes of 10 ms. |
| 18kPV | No reply, and the next request can be lost as well, because its bytes complete the old one. The one after that is answered. The unit forgets a cut request after about 4 to 4.5 s of silence, and then nothing more is lost. | emulated, App 0x1B, 0x2A: Cuts after 1-17 bytes, then silences of 0.06-10 s (tests cut_* and gap_*): lost after 2.5 s, answered after 5 s. In code 9 passes of 500 ms (App 0x1B). |
| 6000XP | No reply, and the next request can be lost as well, because its bytes complete the old one. The one after that is answered. The unit forgets a cut request after about 0.1 s of silence, and then nothing more is lost. | emulated, App 0x12: Cuts after 1-17 bytes, then silences of 0.06-10 s before the next read (tests cut_* and gap_*): lost after 60 ms, answered after 150 ms. In code 10 passes of 10 ms. |
| XR 60 | No reply, and the next request can be lost as well, because its bytes complete the old one. The one after that is answered. The unit forgets a cut request after about 4 s of silence, and then nothing more is lost. | emulated, App 0x07: Cuts after 1-17 bytes, then silences of 0.06-5 s (tests cut_* and gap_*): lost after 2.5 s, answered after 5 s. In code 81 passes of 50 ms. |
| GridBOSS | No reply, and the next request can be lost as well, because its bytes complete the old one. The one after that is answered. The unit forgets a cut request after about 4 to 4.5 s of silence, and then nothing more is lost. | emulated, App 0x16: Cuts after 1-17 bytes, then silences of 0.06-10 s (tests cut_* and gap_*): lost after 2.5 s, answered after 5 s. |

## What do two requests without a pause between them get?

| model | answer | proof |
|---|---|---|
| 12000XP | Only the first is carried out and answered. The second is lost, and the next request can be lost too. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test back_to_back: two reads, then writes of HR 64 and 65; only HR 64 changed. |
| 18kPV | Both are carried out, but only the second is answered: its reply replaces the first one. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test back_to_back: two reads, then writes of HR 64 and 65; both changed. |
| 6000XP | Only the first is carried out and answered. The second is lost, and the next request can be lost too. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test back_to_back: two reads, then writes of HR 64 and 65; only HR 64 changed. |
| XR 60 | Both are carried out, but only the second is answered: its reply replaces the first one. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test back_to_back: two reads, then writes of HR 64 and 65; both changed. |
| GridBOSS | Both are carried out, but only the second is answered: its reply replaces the first one. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test back_to_back: two reads, then writes of HR 64 and 65; both changed. |

## What happens to a request that arrives while a reply is still being sent?

| model | answer | proof |
|---|---|---|
| 12000XP | It is carried out, also a write, but its reply is lost if the first reply isn't finished in time. The first reply stays intact. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests during_reply (a read sent 3-200 bytes into a 217-byte reply) and write_during_reply (HR 64 was stored). |
| 18kPV | It is carried out, also a write. App 0x1B answers it after the first reply, because it only looks at the port every 0.5 s. On App 0x2A its reply is lost if the first one isn't finished. The first reply stays intact. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests during_reply (a read sent 3-200 bytes into a 217-byte reply) and write_during_reply (HR 64 was stored). |
| 6000XP | It is carried out, also a write, but its reply is lost if the first reply isn't finished in time. The first reply stays intact. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests during_reply (a read sent 3-200 bytes into a 217-byte reply) and write_during_reply (HR 64 was stored). |
| XR 60 | It is carried out, also a write, but its reply is lost if the first reply isn't finished in time. The first reply stays intact. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests during_reply (a read sent 3-200 bytes into a 217-byte reply) and write_during_reply (HR 64 was stored). |
| GridBOSS | It is carried out and answered after the first reply, because the unit only looks at the port every 0.5 s. The first reply stays intact. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests during_reply (a read sent 3-200 bytes into a 217-byte reply) and write_during_reply (HR 64 was stored). |

## How long does a reply take to start?

| model | answer | proof |
|---|---|---|
| 12000XP | Under 0.1 s: 8-54 ms after the request. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), over 200 replies. The emulator is slower than the chip in code, so these are upper estimates. |
| 18kPV | App 0x1B: up to 0.5 s, because it looks at the port only twice a second. App 0x2A: 5-80 ms. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), over 200 replies on each App, and requests sent at 12 different moments (test latency). |
| 6000XP | Under 0.1 s: 8-54 ms after the request. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), over 200 replies. The emulator is slower than the chip in code, so these are upper estimates. |
| XR 60 | 5-80 ms: it looks at the port every 50 ms. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), over 200 replies, and requests sent at 12 different moments (test latency). |
| GridBOSS | Up to 0.5 s, because it looks at the port only twice a second. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), over 200 replies, and requests sent at 12 different moments (test latency). |

## What does an exception reply look like?

| model | answer | proof |
|---|---|---|
| 12000XP | In the dongle's framing 17 bytes: address, function + 0x80, serial number, start register, code, CRC. In standard Modbus 5 bytes: address, function + 0x80, code, CRC. One exception: a refused write in standard Modbus also has the 2-byte register before the code, 7 bytes in all, so a normal client can't read it and sees a CRC error. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors, counts and plain_repeat. |
| 18kPV | In the dongle's framing 17 bytes: address, function + 0x80, serial number, start register, code, CRC. In standard Modbus 5 bytes: address, function + 0x80, code, CRC. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors, counts and plain_repeat. |
| 6000XP | In the dongle's framing 17 bytes: address, function + 0x80, serial number, start register, code, CRC. In standard Modbus 5 bytes: address, function + 0x80, code, CRC. One exception: a refused write in standard Modbus also has the 2-byte register before the code, 7 bytes in all, so a normal client can't read it and sees a CRC error. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors, counts and plain_repeat. |
| XR 60 | In the dongle's framing 17 bytes: address, function + 0x80, serial number, start register, code, CRC. In standard Modbus 5 bytes: address, function + 0x80, code, CRC. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors, counts and plain_repeat. |
| GridBOSS | In the dongle's framing 17 bytes: address, function + 0x80, serial number, start register, code, CRC. In standard Modbus 5 bytes: address, function + 0x80, code, CRC. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors, counts and plain_repeat. |

## Which exception code does each error get?

| model | answer | proof |
|---|---|---|
| 12000XP | 2 for a register that can't be written or a read that asks for too much, 3 for a bad value, 4 for a read-only register such as HR 7-10. In code also 6 while busy. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors and counts. Code 6 was only read in code. |
| 18kPV | Always 3: for a bad count, a register that can't be written and a bad value. Writes to HR 7-10 get a normal reply. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors, counts, spans and multi. |
| 6000XP | 2 for a register that can't be written or a read that asks for too much, 3 for a bad value, 4 for a read-only register such as HR 7-10. In code also 6 while busy. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors and counts. Code 6 was only read in code. |
| XR 60 | Always 3: for a bad count, a register that can't be written and a bad value. Writes to HR 7-10 get a normal reply. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors, counts, spans and multi. |
| GridBOSS | Always 3, for a bad count or a bad value. A write to a number that has no register gets a normal reply, as if it had worked. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors and counts: HR 400, 499, 3000 and 65535 written with 1; HR 64 = 251 was refused. |

## What happens when function 0x10 has one value that is refused?

| model | answer | proof |
|---|---|---|
| 12000XP | The registers are written in order up to the first one that is refused. Those before it are stored, the rest aren't, and the reply is an exception. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests multi_part and plain_16_order: HR 64-67 with 251 as first, second and third value. |
| 18kPV | The reply is exception 3, but part can be stored. The clock (HR 12-14) keeps the bytes before the bad one. In standard Modbus App 0x2A tries every register and stores all that it accepts. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests multi_part (year, month and day kept, bad hour) and plain_16_order on App 0x2A. |
| 6000XP | The registers are written in order up to the first one that is refused. Those before it are stored, the rest aren't, and the reply is an exception. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test multi_part: HR 64-66 with 251 as first and second value. |
| XR 60 | The reply is exception 3, but part can be stored. The clock (HR 12-14) keeps the bytes before the bad one. In standard Modbus the values after the refused one are still stored. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests multi_part and plain_16_part: HR 64-65 with 251 and 45 stored the 45. |
| GridBOSS | The reply is exception 3, but part can be stored: the clock (HR 12-14) keeps the bytes before the bad one. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test multi_part: year, month and day kept, bad hour refused. |

## What happens when the register count and the byte count of a function 0x10 request don't match?

| model | answer | proof |
|---|---|---|
| 12000XP | The byte count only sets how long the request is. The register count decides what is written: if it is smaller, the other data is ignored. If it is larger, bytes after the data, such as the CRC, are taken as values. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests multi_size and multi_mismatch: counts 1 and 3 with 4 bytes, count 5 with 12 bytes. |
| 18kPV | Exception 3, but what was sent can be stored all the same: the clock was, and on App 0x1B the serial number. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test multi_mismatch: HR 2-6 with 12 bytes and HR 12-14 with 8. |
| 6000XP | The byte count only sets how long the request is. The register count decides what is written: if it is smaller, the other data is ignored. If it is larger, bytes after the data, such as the CRC, are taken as values. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests multi_size and multi_mismatch: counts 1 and 3 with 4 bytes, count 5 with 12 bytes. |
| XR 60 | Exception 3, but what was sent can be stored all the same: the clock was. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test multi_mismatch. |
| GridBOSS | Exception 3, but what was sent can be stored all the same: HR 2-6 and the clock were. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test multi_mismatch: HR 2-6 with 12 bytes and HR 12-14 with 8. |

## How many registers can one function 0x10 request write?

| model | answer | proof |
|---|---|---|
| 12000XP | There is no limit of its own: 127 registers (254 bytes) are taken in and handled one by one. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test multi_long: 10, 60, 120 and 127 registers from HR 64 were stored up to HR 66 and refused at HR 67. |
| 18kPV | In the dongle's framing it depends on the start: HR 0 two, HR 2 exactly five, HR 12 three, HR 126 exactly six, HR 5000 16, HR 5016 two. App 0x2A wants all three clock registers. | static, App 0x1B, 0x2A: Read in the 0x10 handlers, 0x08020B8E and 0x08047CB8. HR 2 with 4, HR 12 with 2, HR 126 with 5 and HR 5016 with 3 were run and refused. |
| 6000XP | There is no limit of its own: 127 registers (254 bytes) are taken in and handled one by one. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), test multi_long: 10, 60, 120 and 127 registers from HR 64 were stored up to HR 66 and refused at HR 67. |
| XR 60 | In the dongle's framing it depends on the start: HR 0 two, HR 2 exactly five, HR 12 three, HR 126 exactly six, a schedule from HR 500 eight, HR 5016 two. | static, App 0x07: Read in the 0x10 handler 0x08056880. HR 2 with 4, HR 12 with 2, HR 126 with 5 and HR 5016 with 3 were run and refused. |
| GridBOSS | It depends on the start: HR 0 two, HR 2 exactly five, HR 12 three, HR 126 exactly six. | static, App 0x16: Read in the 0x10 handler 0x08016B06. HR 2 with 4, HR 12 with 2 and HR 126 with 5 were run and refused. |

## Are there registers that only one of the functions 0x06 and 0x10 can write?

| model | answer | proof |
|---|---|---|
| 12000XP | Yes: the serial number (HR 2-6) needs one 0x10 request for all five. 0x06 gets exception 3. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors, multi and plain_16_part. |
| 18kPV | Yes: ordinary settings need 0x06 (see write_multiple). The serial number takes both on App 0x1B, so one 0x06 can change two of its characters. App 0x2A replies as if it had worked, but doesn't store it. | emulated, App 0x1B, 0x2A: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors and multi: HR 2 written alone and as five; the serial read back from the replies. |
| 6000XP | Yes: the serial number (HR 2-6) needs one 0x10 request for all five. 0x06 gets exception 3. | emulated, App 0x12: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors and multi. |
| XR 60 | Yes: ordinary settings need 0x06 in the dongle's framing (see write_multiple). Writes of the serial number get a normal reply with both, but aren't stored. | emulated, App 0x07: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors and multi. In code the serial is stored only if the request's own serial field has a special value. |
| GridBOSS | Yes: ordinary settings need 0x06 (see write_multiple). The serial number takes both, so one 0x06 can change two of its characters. | emulated, App 0x16: Whole requests byte by byte through the USART3 interrupt, answered by the App's own tasks (modbus_probe.py), tests errors and multi: HR 2 written alone and as five; the serial read back from the replies. |

## What does a read of 0 registers get?

| model | answer | proof |
|---|---|---|
| 12000XP | A normal reply with no data. | emulated, App 0x03-0x07: Count 0 from every start tried in read_limit.py, all 5 images, both framings. |
| 18kPV | Exception 3. | emulated, App 0x0A-0x2A: Count 0 from every start tried in read_limit.py, all 26 images, both framings. |
| 6000XP | A normal reply with no data. | emulated, App 0x0A-0x15: Count 0 from every start tried in read_limit.py, all 10 images, both framings. |
| XR 60 | Exception 3. | emulated, App 0x06-0x07: Count 0 from every start tried in read_limit.py, both images, both framings. |
| GridBOSS | Exception 3. | emulated, App 0x11-0x16: Count 0 from every start tried in read_limit.py, all 4 images, both framings. |

## How many registers can one read ask for?

| model | answer | proof |
|---|---|---|
| 12000XP | 127. 128 gets exception 2. There is no rule about groups of 40. | emulated, App 0x03-0x07: Counts 0-720 from IR 0, 100, 500, 5000 and HR 0, 200, 500, 2000, 5000 on all 5 images, both framings (read_limit.py). |
| 18kPV | 127, and 40 from HR 5000 (39 on App 0x2A in dongle frames). More gets exception 3. App 0x0A and 0x0D have no such limit: they answer longer reads, with a byte count that has wrapped. | emulated, App 0x0A-0x2A: Counts 0-720 from IR 0, 100, 500, 5000 and HR 0, 200, 500, 5000 on all 26 images, both framings (read_limit.py). |
| 6000XP | 127. 128 gets exception 2. | emulated, App 0x0A-0x15: Counts 0-720 from several starts in both spaces on all 10 images, both framings (read_limit.py). |
| XR 60 | 127. From HR 5000 it is 110 in dongle frames and 40 in standard ones. More gets exception 3. | emulated, App 0x06-0x07: Counts 0-720 from several starts in both spaces on both images, both framings (read_limit.py). |
| GridBOSS | 127 holding registers, 150 input registers, and 100 from IR 500 (App 0x13 and later). More gets exception 3. Stay at 127: above that the byte count in the reply wraps (150 registers say 44 bytes). | emulated, App 0x11-0x16: Counts 0-720 from several starts in both spaces on all 4 images, both framings (read_limit.py). |

## What does a read of a number that has no register return?

| model | answer | proof |
|---|---|---|
| 12000XP | 0, without an error. Only a holding-register read whose start plus count is 4095-4999 gets exception 2. | emulated, App 0x07: All 65536 numbers of both spaces read with random RAM fills (read_map.py). |
| 18kPV | It depends on the number. Up to 499 a read gives old buffer content: input registers after the last one served show the holding registers of the same numbers as last read, or 0. HR 5018-5039, and HR 724-849 on App 0x1E-0x27, show the content of the last reply. Most other numbers get exception 3. | emulated, App 0x0E-0x2A: All 65536 numbers of both spaces read with marked RAM and marked buffers (read_map.py), then pairs of requests (read_leftover.py). |
| 6000XP | 0, without an error. Only a holding-register read whose start plus count is 4095-4999 gets exception 2. | emulated, App 0x12: All 65536 numbers of both spaces read with random RAM fills (read_map.py). |
| XR 60 | Old content of a buffer or of the last reply for IR 242-499 and for holding registers 354-499, 724-999, 1021-1049 and 5018-5099. Most other numbers get exception 3. | emulated, App 0x07: All 65536 numbers of both spaces read with marked RAM and marked buffers (read_map.py), then pairs of requests (read_leftover.py). |
| GridBOSS | Old content of a buffer or of the last reply for IR 132-499 and for the holding registers 323-4998 that aren't used. Input registers from 600 get exception 3. In standard Modbus HR 2000-2499 and 4097-4199 also return the last reply's data. | emulated, App 0x16: All 65536 numbers of both spaces read with marked RAM and marked buffers (read_map.py), then pairs of requests (read_leftover.py). |

## Do all registers of one read come from the same moment?

| model | answer | proof |
|---|---|---|
| 12000XP | Yes, as far as tasks go: none can run while a reply is built. Only the input bits in IR 125 and 126 are written by a timer interrupt. Values in two requests can be from different moments, so read both words of a long value in one request. | emulated, App 0x07: No task switch is asked for in a read of any register; the timer interrupt fired at 40-48 points changed nothing else (read_split.py). |
| 18kPV | Yes: no task can run while a reply is built. Values in two requests can be from different moments, so read both words of a long value in one request. | emulated, App 0x1B: No task switch is asked for in a read of any register; the timer interrupt fired at 40-48 points changed no served value (read_split.py). |
| 6000XP | Yes: no task can run while a reply is built. Values in two requests can be from different moments, so read both words of a long value in one request. | emulated, App 0x12: No task switch is asked for in a read of any register; the timer interrupt fired at 40-48 points changed no served value (read_split.py). |
| XR 60 | Yes: no task can run while a reply is built. Values in two requests can be from different moments, so read both words of a long value in one request. | emulated, App 0x07: No task switch is asked for in a read of any register; the timer interrupt fired at 40-48 points changed no served value (read_split.py). |
| GridBOSS | Not all. A timer interrupt writes the warning and fault words (IR 122-127) and some of IR 500-505, and it can run while a reply is built. The rest is from one moment. | emulated, App 0x16: Interrupt writers found in code; the warning word changed between its two loads gave both the old and the new bit (read_split.py). |

## Can the start of a read change the values?

| model | answer | proof |
|---|---|---|
| 12000XP | No. Every start and three counts give the same values. | emulated, App 0x07: Starts 0-5399 with counts 2, 40 and 127 against single reads, both spaces and framings (read_span.py). IR 5000-5126 left out: it turns pages. |
| 18kPV | Yes, near 5000: a read that starts at 4874-4999 and runs past 5000 is answered with the content of the last reply (App 0x2A refuses it in dongle frames). From App 0x1E also in HR 500-723: in requests with a serial number start a read there only at 500 or 612, since other starts are ignored and return values from 500 or 612 on. In standard Modbus 500-611 read right (500-555 on App 0x1E), and the rest up to 723 returns the content of the last reply. | emulated, App 0x1B and 0x1E-0x2A: Every start 0-5399 on App 0x1B and 0x2A (read_span.py); HR 500-723 on all images from 0x1E, dongle frames (read_offset.py). Repeated blind, with standard frames, on 0x1E, 0x27 and 0x2A. |
| 6000XP | No. Every start and three counts give the same values. | emulated, App 0x12: Starts 0-5399 with counts 2, 40 and 127 against single reads, both spaces and framings (read_span.py). IR 5000-5126 left out: it turns pages. |
| XR 60 | Yes, near 5000: a read that starts below 5000 and runs past it can be answered with the content of the last reply. In HR 500-723, in requests with a serial number, start a read only at 500 or 612: other starts are ignored and return values from 500 or 612 on. In standard Modbus 500-611 read right, and 612-723 returns the content of the last reply. | emulated, App 0x07: Every start 0-5399 (read_span.py); HR 500-723 also on App 0x06, dongle frames (read_offset.py). Repeated blind, with standard frames, on 0x07. |
| GridBOSS | Yes, for input registers from 500: start the read at 500 or later. A read that starts lower and runs past 499 returns wrong values from there on. | emulated, App 0x13-0x16: Every start 0-5399 on App 0x16 (read_span.py), sampled starts on 0x13 and 0x14. |

## What does a write (0x06) to a number that has no register get?

| model | answer | proof |
|---|---|---|
| 12000XP | Exception 2 for nearly all. Exception 3 for HR 3-6, 19 and 98, exception 4 for HR 8, and a normal reply for HR 17, 18 and 111. | emulated, App 0x07: 1 written to 653 numbers without a setting: all below 800 and seven above. Control: HR 64 stored. |
| 18kPV | Exception 3 for nearly all. 19 numbers get a normal reply, such as HR 8 and 17. | emulated, App 0x1B: 1 written to 618 numbers without a setting: all below 800 and seven above. Control: HR 64 stored. |
| 6000XP | Exception 2 for nearly all. Exception 3 for HR 3-6, 19 and 98, exception 4 for HR 8, and a normal reply for HR 17, 18 and 111. | emulated, App 0x12: 1 written to 657 numbers without a setting: all below 800 and seven above. Control: HR 64 stored. |
| XR 60 | Exception 3 for nearly all. 26 numbers get a normal reply, such as HR 8 and 111. | emulated, App 0x07: 1 written to 615 numbers without a setting: all below 800 and seven above. Control: HR 64 stored. |
| GridBOSS | A normal reply for every number, so an acknowledgement doesn't show that a register exists. Read it back. | emulated, App 0x16: 1 written to 525 numbers without a setting: all below 800 and seven above. Control: HR 105 stored. |
