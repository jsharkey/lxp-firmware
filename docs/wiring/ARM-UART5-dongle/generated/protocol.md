# How requests are answered

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py) from [`data/protocol.yaml`](../data/README.md#behavior-behavior-and-protocolyaml). Do not edit by hand.

How each model's factory firmware answers a Modbus request, whichever register it is about. *Emulated* means that the image's own code ran; no real unit was used unless it says *unit*.

## Does a request need the inverter's own serial number?

| model | answer | proof |
|---|---|---|
| 12000XP | No. A request with another serial number, or with zeros, is answered like any other, writes included. The reply always carries the inverter's own serial number. | emulated, App 0x07: The unit was given a serial number first, then read and written with its own, a zero and a wrong one. |
| 18kPV | ⚠️ open: Not run yet. | |
| 6000XP | ⚠️ open: Not run yet. | |
| XR 60 | ⚠️ open: Not run yet. | |
| GridBOSS | ⚠️ open: Not run yet. | |

## What does a request to address 0 get?

| model | answer | proof |
|---|---|---|
| 12000XP | A normal reply, sent from address 1. | emulated, App 0x07: A read of HR 0. |
| 18kPV | ⚠️ open: Not run yet. | |
| 6000XP | ⚠️ open: Not run yet. | |
| XR 60 | ⚠️ open: Not run yet. | |
| GridBOSS | ⚠️ open: Not run yet. | |

## What does a request to another address get?

| model | answer | proof |
|---|---|---|
| 12000XP | No reply. | emulated, App 0x07: Reads sent to addresses 2 and 255. |
| 18kPV | ⚠️ open: Not run yet. | |
| 6000XP | ⚠️ open: Not run yet. | |
| XR 60 | ⚠️ open: Not run yet. | |
| GridBOSS | ⚠️ open: Not run yet. | |

## What does an unsupported function code get?

| model | answer | proof |
|---|---|---|
| 12000XP | No reply, not an exception. | emulated, App 0x07: Functions 0x01, 0x05 and 0x17. |
| 18kPV | ⚠️ open: Not run yet. | |
| 6000XP | ⚠️ open: Not run yet. | |
| XR 60 | ⚠️ open: Not run yet. | |
| GridBOSS | ⚠️ open: Not run yet. | |

## Does the dongle port answer standard Modbus, without the serial number?

| model | answer | proof |
|---|---|---|
| 12000XP | No reply. | emulated, App 0x07: A standard 8-byte read of HR 0. |
| 18kPV | ⚠️ open: Not run yet. | |
| 6000XP | ⚠️ open: Not run yet. | |
| XR 60 | ⚠️ open: Not run yet. | |
| GridBOSS | ⚠️ open: Not run yet. | |

## What does a read of 0 registers get?

| model | answer | proof |
|---|---|---|
| 12000XP | A normal reply with no data. | emulated, App 0x03-0x07: Count 0 from every start tried in read_limit.py, all 5 images, both framings. |
| 18kPV | Exception 3. | emulated, App 0x0A-0x2A: Count 0 from every start tried in read_limit.py, all 26 images, both framings. |
| 6000XP | A normal reply with no data. | emulated, App 0x0A-0x15: Count 0 from every start tried in read_limit.py, all 10 images, both framings. |
| XR 60 | Exception 3. | emulated, App 0x06-0x07: Count 0 from every start tried in read_limit.py, both images, both framings. |
| GridBOSS | Exception 3. | emulated, App 0x11-0x16: Count 0 from every start tried in read_limit.py, all 4 images, both framings. |

## Does function 0x10 work on ordinary settings?

| model | answer | proof |
|---|---|---|
| 12000XP | Yes. The Modbus PDF allows it only for the serial number and the time. | emulated, App 0x07: HR 64 and 65 in one write; both read back. |
| 18kPV | ⚠️ open: Not run yet. | |
| 6000XP | ⚠️ open: Not run yet. | |
| XR 60 | ⚠️ open: Not run yet. | |
| GridBOSS | ⚠️ open: Not run yet. | |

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
| GridBOSS | Old content of a buffer or of the last reply for IR 132-499 and for the holding registers 323-4998 that aren't used. Input registers from 600 get exception 3. | emulated, App 0x16: All 65536 numbers of both spaces read with marked RAM and marked buffers (read_map.py), then pairs of requests (read_leftover.py). |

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
| 18kPV | Yes, near 5000: a read that starts at 4874-4999 and runs past 5000 is answered with the content of the last reply (App 0x2A refuses it in dongle frames). From App 0x1E also in HR 500-723: start a read there only at 500 or 612, since other starts are ignored and return values from 500 or 612 on. | emulated, App 0x1B and 0x1E-0x2A: Every start 0-5399 on App 0x1B and 0x2A (read_span.py); HR 500-723 on all images from 0x1E, dongle frames (read_offset.py). |
| 6000XP | No. Every start and three counts give the same values. | emulated, App 0x12: Starts 0-5399 with counts 2, 40 and 127 against single reads, both spaces and framings (read_span.py). IR 5000-5126 left out: it turns pages. |
| XR 60 | Yes, near 5000: a read that starts below 5000 and runs past it can be answered with the content of the last reply. In HR 500-723 start a read only at 500 or 612: other starts are ignored and return values from 500 or 612 on. | emulated, App 0x07: Every start 0-5399 (read_span.py); HR 500-723 also on App 0x06, dongle frames (read_offset.py). |
| GridBOSS | Yes, for input registers from 500: start the read at 500 or later. A read that starts lower and runs past 499 returns wrong values from there on. | emulated, App 0x13-0x16: Every start 0-5399 on App 0x16 (read_span.py), sampled starts on 0x13 and 0x14. |
