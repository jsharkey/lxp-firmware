# How registers behave

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py) from [`data/behavior/`](../data/README.md#behavior-behavior-and-protocolyaml). Do not edit by hand.

What happens when a register is read or written, apart from its value. A register that isn't listed hasn't been examined for this, or showed nothing special:
each model's *Examined* line says which. *0x10* is a write with the multiple-write function. *Restart* and *factory reset* say what becomes of a value that was written.
How requests themselves are answered is in [`protocol.md`](protocol.md).

## 12000XP

Examined: App 0x07

| register | what it does | 0x10 | restart | factory reset | proof |
|---|---|---|---|---|---|
| IR 5003 | Open: On a real unit with two packs, pack 1's capacity once showed the whole bank's (IR 97) for one poll. The cause isn't known. |  |  |  | unit, App 0x02: Capture of a real 12000XP: 280 in 63 of 64 uploads and 560 once. Pack 2 (IR 5033) never did. |
| HR 64-65 |  | as 0x06 |  |  | emulated: One 0x10 write of 50 and 51 to HR 64-65 (100 and 100 before) was acknowledged, and both read back. |
| HR 179 | A write also changes: bit 12 (PV arc detection) goes to 0, whatever the write is for. ⚠️ Any write turns PV arc-fault protection off, and only the inverter's screen can turn it on again. |  |  |  | emulated: docs/77. Not on Apps 0x03 to 0x06. |

## 18kPV

Examined: App 0x1B

| register | what it does | 0x10 | restart | factory reset | proof |
|---|---|---|---|---|---|

## 6000XP

Examined: App 0x12

| register | what it does | 0x10 | restart | factory reset | proof |
|---|---|---|---|---|---|

## XR 60

Examined: App 0x07

| register | what it does | 0x10 | restart | factory reset | proof |
|---|---|---|---|---|---|

## GridBOSS

Examined: App 0x16

| register | what it does | 0x10 | restart | factory reset | proof |
|---|---|---|---|---|---|
