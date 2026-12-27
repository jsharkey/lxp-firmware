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
| 12000XP | A normal reply with no data. | emulated, App 0x07: Function 0x03, HR 0, count 0. |
| 18kPV | ⚠️ open: Not run yet. | |
| 6000XP | ⚠️ open: Not run yet. | |
| XR 60 | ⚠️ open: Not run yet. | |
| GridBOSS | ⚠️ open: Not run yet. | |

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
| 12000XP | 127. 128 gets exception 2. There is no rule about groups of 40. | emulated, App 0x07: docs/31 Q12, run again. |
| 18kPV | ⚠️ open: Not run yet. | |
| 6000XP | ⚠️ open: Not run yet. | |
| XR 60 | ⚠️ open: Not run yet. | |
| GridBOSS | ⚠️ open: Not run yet. | |
