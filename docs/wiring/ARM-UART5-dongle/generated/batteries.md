# What each battery brand code decodes

**Generated** by [`tools/dongle_data.py`](../../../../tools/dongle_data.py) from [`data/batteries.yaml`](../data/README.md#batteries-batteriesyaml). Do not edit by hand.

With a lithium battery, HR 0 bits 10-14 choose the battery's protocol. These tables say which battery registers each code fills, and from what. *Emulated* means that made-up battery messages went through the image's own code; no real battery was used. LE and BE are little-endian and big-endian.

## 12000XP

### 12000XP App 0x07: code 0, 1, 6, 10, 19: CAN (Standard set (EG4, Lux and others))

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 0)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE; clamp: HR 99 |
| IR 81 | 0x351 bytes 2-3 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x351 bytes 4-5 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 87 | 0x35C byte 0 -> high byte; low byte a summary of the permissions |
| IR 88 | 0x359 bytes 0-1 LE |
| IR 89 | 0x359 bytes 2-3 LE |
| IR 96 | 0x359 byte 4 |
| IR 97 | 0x359 bytes 5-6 LE, or 50 x byte 4 when they are 0; many batteries send the letters PN or pn here: 20048 or 28272 |
| IR 101 | 0x355 bytes 4-5 LE |
| IR 102 | 0x355 bytes 6-7 LE |
| IR 103 | 0x356 bytes 4-5 LE, signed |
| IR 104 | 0x356 bytes 6-7 LE, signed |

Never filled: IR 84

### 12000XP App 0x07: code 2, 17: CAN (Pylontech-type CAN)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 2)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C, 0x373, 0x379

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE; clamp: HR 99 |
| IR 81 | 0x351 bytes 2-3 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x351 bytes 4-5 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 87 | 0x35C byte 0 -> high byte; low byte a summary of the permissions |
| IR 88 | 0x359 bytes 0-1 LE |
| IR 89 | 0x359 bytes 2-3 LE |
| IR 96 | 0x359 byte 4 |
| IR 97 | 0x379 bytes 0-1 LE, or 50 x 0x359 byte 4 without a 0x379 |
| IR 101 | 0x373 bytes 2-3 LE |
| IR 102 | 0x373 bytes 0-1 LE |
| IR 103 | 0x373 bytes 6-7 LE, signed, × 10; kelvin; reads -273.0 while 0x373 is missing |
| IR 104 | 0x373 bytes 4-5 LE, signed, × 10; kelvin; reads -273.0 while 0x373 is missing |

Never filled: IR 84

### 12000XP App 0x07: code 8: CAN (Pylontech-type CAN, capacity in 0x35F)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 8)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C, 0x35F

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE; clamp: HR 99 |
| IR 81 | 0x351 bytes 2-3 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x351 bytes 4-5 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 87 | 0x35C byte 0 -> high byte; low byte a summary of the permissions |
| IR 88 | 0x359 bytes 0-1 LE |
| IR 89 | 0x359 bytes 2-3 LE |
| IR 96 | 0x359 byte 4 |
| IR 97 | 0x35F bytes 4-5 LE, or 50 x 0x359 byte 4 without a 0x35F |

Never filled: IR 84; IR 101; IR 102; IR 103; IR 104

### 12000XP App 0x07: code 16: CAN (Pylontech-type CAN, no capacity)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 16)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE; clamp: HR 99 |
| IR 81 | 0x351 bytes 2-3 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x351 bytes 4-5 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 87 | 0x35C byte 0 -> high byte; low byte a summary of the permissions |
| IR 88 | 0x359 bytes 0-1 LE |
| IR 89 | 0x359 bytes 2-3 LE |
| IR 96 | 0x359 byte 4 |
| IR 97 | 0x359 byte 4, × 50; 50 Ah for each pack, not the battery's capacity |

Never filled: IR 84; IR 101; IR 102; IR 103; IR 104

### 12000XP App 0x07: code 7: CAN

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 7)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35F, 0x399

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE; clamp: HR 99 |
| IR 81 | 0x351 bytes 2-3 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x351 bytes 4-5 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 97 | 0x35F bytes 4-5 LE |
| IR 95 bits 0, 1, 4 | 0x399 byte 3 bits 0 / 1 / 2 or 3; bit 4 also from 0x359 byte 7 bit 0 |
| IR 84 | 0x351 bytes 6-7 LE |
| IR 85 | 0x359 bytes 0-1 LE |
| IR 86 | 0x399 byte 4 |
| IR 87 | 0x359 bytes 2-3 LE |
| IR 88 | 0x399 byte 2 |
| IR 89 | 0x359 byte 7 (low), 0x399 byte 3 (high) |
| IR 96 | 0x359 byte 4 |

Never filled: IR 98; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 12000XP App 0x07: code 14: CAN (WeCo)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 14)

Frames: 0x30F, 0x351, 0x355, 0x356, 0x35A, 0x35F

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE; clamp: HR 99 |
| IR 81 | 0x351 bytes 2-3 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x351 bytes 4-5 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 97 | 0x35F bytes 4-5 LE |
| IR 84 | 0x351 bytes 6-7 LE |
| IR 106 | 0x356 bytes 6-7 LE |
| IR 95 bits 0, 1, 4 | made from 0x351: allowed while that current limit is not 0; bit 4 from 0x30F byte 0 bit 0 |
| IR 85-88 | 0x35A words 0-3 LE |
| IR 89 | 0x30F byte 0 |

Never filled: IR 96; IR 98; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104

### 12000XP App 0x07: code 12: CAN (BYD)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 12)

Frames: 0x351, 0x355, 0x356, 0x35A, 0x35F, 0x360

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE; clamp: HR 99 |
| IR 81 | 0x351 bytes 2-3 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x351 bytes 4-5 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 97 | 0x35F bytes 4-5 LE |
| IR 85-88 | 0x35A words 0-3 LE |
| IR 89 | 0x360 byte 0 |
| IR 95 bits 0, 1 | on, unless an alarm bit in 0x35A bytes 0-3 is set |

Never filled: IR 84; IR 96; IR 98; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 12000XP App 0x07: code 18: CAN (GW)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 18)

Frames: 0x311, 0x312, 0x313, 0x314, 0x319, 0x322

| register | from |
|---|---|
| IR 4 | 0x313 bytes 0-1 BE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x313 byte 6 |
| IR 5 high | 0x313 byte 7 bits 0-6 |
| IR 83 | 0x311 bytes 0-1 BE; clamp: HR 99 |
| IR 81 | 0x311 bytes 2-3 BE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x311 bytes 4-5 BE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 95 bits 0, 1, 4 | 0x319 byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 97 | 0x312 byte 4, × 64; 64 Ah for each pack, not the battery's capacity |
| IR 98 | 0x313 bytes 2-3 BE, signed |
| IR 99 | 0x312 bytes 0-1 LE |
| IR 100 | 0x312 bytes 2-3 LE |
| IR 101 | 0x319 bytes 1-2 BE |
| IR 102 | 0x319 bytes 3-4 BE |
| IR 103 | 0x322 bytes 0-1 BE, signed |
| IR 104 | 0x322 bytes 2-3 BE, signed |
| IR 106 | 0x314 bytes 6-7 BE |
| IR 87 | 0x319 byte 0 bits 4-7 -> high byte; low byte a summary |
| IR 88 | 0x312 bytes 0-1 LE |
| IR 89 | 0x312 bytes 2-3 LE |
| IR 96 | 0x312 byte 4 |

Never filled: IR 84

### 12000XP App 0x07: code 23: CAN (Soltaro)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 23)

Frames: 18FF1872-18FF1876, extended

| register | from |
|---|---|
| IR 4 | 0x18FF1876 bytes 0-1 LE, × 0.01; frame in mV |
| IR 5 low | 0x18FF1873 byte 4 |
| IR 95 bits 0, 1 | 0x18FF1875 byte 0: on, unless one of its fault bits is set |
| IR 87 | a summary of the permissions |

Never filled: IR 5 high; IR 81; IR 82; IR 83; IR 84; IR 96; IR 97; IR 98; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 12000XP App 0x07: code 0, 6, 11: RS485 (EG4 Modbus)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 0

Asks for: poll of 16 words from address 0 (function 03), battery address 1; w0 is the first

| register | from |
|---|---|
| IR 83 | w0; clamp: HR 99 |
| IR 81 | w1 |
| IR 82 | w2 |
| IR 5 low | w3 low byte |
| IR 5 high | w3 high byte |
| IR 97 | w4 |
| IR 4 | w5; 0.1 V |
| IR 98 | w6, signed |
| IR 95 bits 0, 1, 4 | w7 bits 0 / 1 / 2 or 3 |
| IR 99 | w8 |
| IR 100 | w9 |
| IR 101 | w10 |
| IR 102 | w11 |
| IR 103 | w12, signed |
| IR 104 | w13, signed |
| IR 106 | w15 |
| IR 96 | w14 |
| IR 87 | w7 low byte -> high byte |

Never filled: IR 84

### 12000XP App 0x07: code 2: RS485 (Pylontech ASCII)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 2

Asks for: Pylontech ASCII, commands 42, 44, 92 (one address per pack)

| register | from |
|---|---|
| IR 4 | reply 42, pack voltage in mV, × 0.01 |
| IR 5 low | reply 42: remaining / full capacity, cut to a whole %; clamp: 100; 0 when the full capacity is 0 |
| IR 98 | reply 42, current, signed; a tenth of the 18kPV's for the same reply |
| IR 97 | reply 42, full capacity in mAh, × 0.001 |
| IR 83 | reply 92, charge voltage in mV, × 0.01 |
| IR 84 | reply 92, discharge voltage in mV, × 0.01 |
| IR 81 | reply 92, charge current limit; a tenth of the 18kPV's for the same reply |
| IR 82 | reply 92, discharge current limit; a tenth of the 18kPV's for the same reply; with 3 packs the total can be wrong (Q130 in docs/31) |
| IR 95 bits 0, 1, 4 | reply 92 status bits 7 / 6 / 5 |
| IR 95 bit 6 | reply 44, discharge MOSFET reported off (docs/72) |
| IR 85-86 | reply 44, status bytes 1-4 in pairs (docs/72) |
| IR 87 | reply 92 status -> high byte |
| IR 96 | packs that answered, 3 at most |

Never filled: IR 5 high; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 12000XP App 0x07: code 4, 5: RS485 (Pylontech ASCII, capacity ten times higher)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 5

Asks for: Pylontech ASCII, commands 42, 44, 92

| register | from |
|---|---|
| IR 4 | reply 42, pack voltage in mV, × 0.01 |
| IR 5 low | reply 42: remaining / full capacity, cut to a whole %; clamp: 100; 0 when the full capacity is 0 |
| IR 98 | reply 42, current, signed; a tenth of the 18kPV's for the same reply |
| IR 97 | reply 42, full capacity in mAh, × 0.01; ten times what codes 2 and 8 read for the same reply |
| IR 83 | reply 92, charge voltage in mV, × 0.01 |
| IR 84 | reply 92, discharge voltage in mV, × 0.01 |
| IR 81 | reply 92, charge current limit; a tenth of the 18kPV's for the same reply |
| IR 82 | reply 92, discharge current limit; a tenth of the 18kPV's for the same reply |
| IR 95 bits 0, 1, 4 | reply 92 status bits 7 / 6 / 5 |
| IR 95 bit 6 | reply 44, discharge MOSFET reported off (docs/72) |
| IR 85-86 | reply 44, status bytes 1-4 in pairs (docs/72) |
| IR 87 | reply 92 status -> high byte |

Never filled: IR 5 high; IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 12000XP App 0x07: code 8, 10: RS485 (Pylontech ASCII)

Inferred: not run on this image; the same code ran on the 6000XP (t_rs485.py)

Asks for: Pylontech ASCII, commands 42, 44, 92

| register | from |
|---|---|
| IR 4 | reply 42, pack voltage in mV, × 0.01 |
| IR 5 low | reply 42: remaining / full capacity, cut to a whole %; clamp: 100; 0 when the full capacity is 0 |
| IR 98 | reply 42, current, signed; a tenth of the 18kPV's for the same reply |
| IR 97 | reply 42, full capacity in mAh, × 0.001 |
| IR 83 | reply 92, charge voltage in mV, × 0.01 |
| IR 84 | reply 92, discharge voltage in mV, × 0.01 |
| IR 81 | reply 92, charge current limit; a tenth of the 18kPV's for the same reply |
| IR 82 | reply 92, discharge current limit; a tenth of the 18kPV's for the same reply |
| IR 95 bits 0, 1, 4 | reply 92 status bits 7 / 6 / 5 |
| IR 95 bit 6 | reply 44, discharge MOSFET reported off (docs/72) |
| IR 85-86 | reply 44, status bytes 1-4 in pairs (docs/72) |
| IR 87 | reply 92 status -> high byte |

Never filled: IR 5 high; IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 12000XP App 0x07: code 3: RS485 (Enopte)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 3

Asks for: asks 7F 10 02 06 11 58

| register | from |
|---|---|
| IR 4 | bytes 11-12 LE, mV, × 0.01 |
| IR 5 low | remaining (bytes 17-18) / full (19-20) capacity, % |
| IR 97 | bytes 19-20 LE |
| IR 98 | bytes 5-6 LE, signed |
| IR 95 bits 0, 1 | byte 21 bits 6 / 7 |

Never filled: IR 5 high; IR 81; IR 82; IR 83; IR 84; IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 12000XP App 0x07: code 9: RS485 (Stealth)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 9

Asks for: asks 33 words from 0 (function 03), address 1

| register | from |
|---|---|
| IR 4 | a word in 0.01 V, × 0.1 |
| IR 5 low | byte 49 |
| IR 97 | a word, × 3.6; scale as measured, unit not known |
| IR 98 | bytes 2-3 BE, 0.01 A, × 0.1; the sign is lost: -12.3 A reads +643.0 A |
| IR 81 | fixed 66.0 A |
| IR 82 | fixed 66.0 A |
| IR 83 | a fixed voltage, cut to HR 99 (57.4 V in the run) |
| IR 95 bits 0, 1 | on, unless a fault bit is set |

Never filled: IR 5 high; IR 84; IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 12000XP App 0x07: code 13: RS485 (SHINWA)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 13

Asks for: asks 47 words from 0x0FFF (function 04), address 0x27

| register | from |
|---|---|
| IR 4 | bytes 0-1 BE, 0.01 V, × 0.1 |
| IR 5 low | byte 16-17 word, × 0.01 |
| IR 98 | bytes 2-3 BE, less 10000, signed |
| IR 81 | fixed 66.0 A |
| IR 82 | fixed 66.0 A |
| IR 83 | fixed 56.0 V |
| IR 85-87 | alarm words |
| IR 95 bits 0, 1 | status bits 2 / 3 |
| IR 101 | highest of the cell words |
| IR 102 | lowest of the cell words |
| IR 103 | highest temperature word, less 400, signed |
| IR 104 | lowest temperature word, less 400, signed |

Never filled: IR 5 high; IR 84; IR 96; IR 97; IR 99; IR 100; IR 106

### 12000XP App 0x07: code 15: RS485 (Murata)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 15

Asks for: asks 68 words from 0x13 (function 04), address 1

| register | from |
|---|---|
| IR 4 | bytes 94-95 BE, mV, × 0.01 |
| IR 5 low | a word, × 0.1 |
| IR 5 high | a word, × 0.1 |
| IR 81 | a 32-bit current in mA, × 0.01 |
| IR 82 | a 32-bit current in mA, × 0.01 |
| IR 83 | a 32-bit value in mV, × 0.01; clamp: HR 99 |
| IR 85-89 | alarm words |
| IR 95 bits 0, 1 | status and alarm bits |
| IR 96 | bytes 16-17 BE |
| IR 97 | a 32-bit capacity in mAh, × 0.001 |
| IR 98 | a 32-bit current in mA, signed, × 0.01 |
| IR 101 | bytes 104-105 BE |
| IR 102 | bytes 106-107 BE |
| IR 103 | bytes 108-109 BE, less 2732, signed |
| IR 104 | bytes 110-111 BE, less 2732, signed |
| IR 106 | bytes 124-125 BE |

Never filled: IR 84; IR 99; IR 100

### 12000XP App 0x07: code 19: RS485 (Beta)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 19

Asks for: asks 69 words from 0x30 (function 03), address 1

| register | from |
|---|---|
| IR 4 | bytes 4-5 BE, 0.1 V |
| IR 5 low | byte 7 |
| IR 81 | a word |
| IR 82 | a word |
| IR 83 | bytes 128-129 BE; clamp: HR 99 |
| IR 84 | bytes 130-131 BE |
| IR 95 bits 0, 1, 4 | status bits 7 / 6 / 5 or 4 |
| IR 87 | status byte -> high byte |
| IR 97 | a 32-bit capacity in mAh, × 0.001 |
| IR 98 | a 32-bit current, signed |

Never filled: IR 5 high; IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 12000XP App 0x07: code 20: RS485 (Revov)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 20

Asks for: ASCII, version 22, command 42; asks addresses 1-15 in turn

| register | from |
|---|---|
| IR 4 | a word in 0.01 V, × 0.1 |
| IR 5 low | a word, % |
| IR 5 high | a word, % |
| IR 81 | fixed 120.0 A |
| IR 82 | fixed 120.0 A |
| IR 83 | fixed 56.4 V |
| IR 84 | fixed 43.2 V |
| IR 85-89 | alarm words |
| IR 95 bits 0, 1 | on, unless alarm bits are set |
| IR 97 | a word, × 0.01 |
| IR 98 | a word in 0.01 A, × 0.1; the sign is lost: -12.3 A reads +643.0 A |
| IR 101 | highest of the cells |
| IR 102 | lowest of the cells |
| IR 103 | highest of the temperatures, signed |
| IR 104 | lowest of the temperatures, signed |

Never filled: IR 96; IR 99; IR 100; IR 106

### 12000XP App 0x07: code 21: RS485 (BeebeeJ)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 21

Asks for: asks 16 words from 0 (function 03) at addresses 1-15 in turn

| register | from |
|---|---|
| IR 4 | a word in 0.01 V, × 0.1 |
| IR 5 low | low byte of word 2 |
| IR 5 high | low byte of word 3 |
| IR 81 | fixed 100.0 A |
| IR 82 | fixed 100.0 A |
| IR 83 | fixed 57.0 V |
| IR 84 | fixed 43.2 V |
| IR 85-89 | bytes 18-23, alarms and status |
| IR 95 bits 0, 1 | byte 22 bits 2 / 3 |
| IR 97 | word 5, × 0.01 |
| IR 98 | word 0 in 0.01 A, signed, × 0.1 |

Never filled: IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 12000XP App 0x07: code 23: RS485 (Soltaro)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 23

Asks for: asks 7E 00 01 00 00 0D

| register | from |
|---|---|
| IR 4 | cell words, × 0.01; wrong: a running sum that is never cleared, so it changes with every reply |
| IR 5 low | byte 39 |
| IR 95 bits 0, 1 | on, unless alarm bits are set |

Never filled: IR 5 high; IR 81; IR 82; IR 83; IR 84; IR 96; IR 97; IR 98; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 12000XP App 0x07: code 24, 25, 26, 27, 28, 29: nothing

Emulated: CAN: every standard id and 0x18FF1870-77 sent (idscan.py), nothing moved. RS485: no case for these codes in the task (static)

Never filled: all: no decoder, so nothing the battery sends is used

### 12000XP App 0x07: code 22: CAN (Naxin)

Emulated: every standard id and 0x18FF1870-77 sent (idscan.py), nothing moved

Never filled: all: the decoder does nothing

## 18kPV

### 18kPV App 0x1B, 0x2A: code 0, 1, 6, 18, 19: CAN (Standard set (EG4, Lux and others))

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 0)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C, 0x35E

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE |
| IR 81 | 0x351 bytes 2-3 LE |
| IR 82 | 0x351 bytes 4-5 LE |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 90 | 0x35C byte 0 |
| IR 91-94 | 0x359 bytes 0-3 |
| IR 84 | 0x351 bytes 6-7 LE |
| IR 95 bit 5 | 0x35C byte 0 bit 3 |
| IR 96 | 0x359 byte 4 |
| IR 97 | 0x359 bytes 5-6 LE; many batteries send the letters PN or pn here: 20048 or 28272 |
| IR 101 | 0x355 bytes 4-5 LE |
| IR 102 | 0x355 bytes 6-7 LE |
| IR 103 | 0x356 bytes 4-5 LE, signed |
| IR 104 | 0x356 bytes 6-7 LE, signed |

### 18kPV App 0x1B, 0x2A: code 5: CAN (Standard set (EG4, Lux and others), no lost-battery check)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 0)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C, 0x35E

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE |
| IR 81 | 0x351 bytes 2-3 LE |
| IR 82 | 0x351 bytes 4-5 LE |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 90 | 0x35C byte 0 |
| IR 91-94 | 0x359 bytes 0-3 |
| IR 84 | 0x351 bytes 6-7 LE |
| IR 95 bit 5 | 0x35C byte 0 bit 3 |
| IR 97 | 0x359 bytes 5-6 LE; many batteries send the letters PN or pn here: 20048 or 28272 |
| IR 101 | 0x355 bytes 4-5 LE |
| IR 102 | 0x355 bytes 6-7 LE |
| IR 103 | 0x356 bytes 4-5 LE, signed |
| IR 104 | 0x356 bytes 6-7 LE, signed |

Never filled: IR 96

### 18kPV App 0x1B, 0x2A: code 2: CAN (Pylontech-type CAN)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 2)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C, 0x373, 0x379

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE |
| IR 81 | 0x351 bytes 2-3 LE |
| IR 82 | 0x351 bytes 4-5 LE |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 90 | 0x35C byte 0 |
| IR 91-94 | 0x359 bytes 0-3 |
| IR 96 | 0x359 byte 4 |
| IR 97 | 0x379 bytes 0-1 LE, or 50 x 0x359 byte 4 without a 0x379 |
| IR 101 | 0x373 bytes 2-3 LE |
| IR 102 | 0x373 bytes 0-1 LE |
| IR 103 | 0x373 bytes 6-7 LE, signed, × 10; kelvin; reads -273.0 while 0x373 is missing |
| IR 104 | 0x373 bytes 4-5 LE, signed, × 10; kelvin; reads -273.0 while 0x373 is missing |

Never filled: IR 84: stays at the App's default, 40.0 V

### 18kPV App 0x1B, 0x2A: code 8: CAN (Pylontech-type CAN, capacity in 0x35F)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 8)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C, 0x35F

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE |
| IR 81 | 0x351 bytes 2-3 LE |
| IR 82 | 0x351 bytes 4-5 LE |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 96 | 0x359 byte 4 |
| IR 97 | 0x35F bytes 4-5 LE |

Never filled: IR 84: stays at the App's default, 40.0 V; IR 101; IR 102; IR 103; IR 104

### 18kPV App 0x1B, 0x2A: code 14: CAN

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 14)

Frames: 0x400, 0x401, 0x403, 0x404

| register | from |
|---|---|
| IR 4 | 0x401 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x400 bytes 0-1 LE, × 0.1 |
| IR 5 high | 0x400 bytes 2-3 LE, × 0.1 |
| IR 81 | 0x404 bytes 2-3 LE |
| IR 82 | 0x404 bytes 0-1 LE |
| IR 83 | 0x404 bytes 5-6 LE |
| IR 90 | 0x404 byte 7 |
| IR 91-94 | 0x403 bytes 0-3 |
| IR 95 bits 0, 1, 4 | 0x404 byte 7 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 95 bit 5 | 0x404 byte 7 bit 3 |
| IR 98 | 0x401 bytes 2-3 LE, signed, × 0.1 |
| IR 99 | 0x403 bytes 0-1 LE |
| IR 100 | 0x403 bytes 2-3 LE |
| IR 101 | 0x400 bytes 6-7 LE |
| IR 102 | 0x400 bytes 4-5 LE |
| IR 103 | 0x401 bytes 6-7 LE, signed |
| IR 104 | 0x401 bytes 4-5 LE, signed |

Never filled: IR 84: stays at the App's default, 40.0 V; IR 96; IR 97; IR 106

### 18kPV App 0x1B, 0x2A: code 17: CAN

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 17)

Frames: 0x311, 0x312, 0x313, 0x314, 0x319, 0x322

| register | from |
|---|---|
| IR 4 | 0x313 bytes 0-1 BE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x313 byte 6 |
| IR 5 high | 0x313 byte 7 bits 0-6 |
| IR 83 | 0x311 bytes 0-1 BE |
| IR 81 | 0x311 bytes 2-3 BE |
| IR 82 | 0x311 bytes 4-5 BE |
| IR 95 bits 0, 1, 4 | 0x319 byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 97 | 0x312 byte 4, × 64; 64 Ah for each pack, not the battery's capacity |
| IR 98 | 0x313 bytes 2-3 BE, signed |
| IR 99 | 0x312 bytes 0-1 LE |
| IR 100 | 0x312 bytes 2-3 LE |
| IR 101 | 0x319 bytes 1-2 BE |
| IR 102 | 0x319 bytes 3-4 BE |
| IR 103 | 0x322 bytes 0-1 BE, signed |
| IR 104 | 0x322 bytes 2-3 BE, signed |
| IR 106 | 0x314 bytes 6-7 BE |
| IR 90 | 0x319 byte 0 bits 4-7 |
| IR 91-94 | 0x312 bytes 0-3 |

Never filled: IR 84: stays at the App's default, 40.0 V; IR 96

### 18kPV App 0x1B, 0x2A: code 20: CAN

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 20)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35F, 0x399

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE |
| IR 81 | 0x351 bytes 2-3 LE |
| IR 82 | 0x351 bytes 4-5 LE |
| IR 97 | 0x35F bytes 4-5 LE |
| IR 95 bits 0, 1, 4 | 0x399 byte 3 bits 0 / 1 / 2 or 3; bit 4 also from 0x359 byte 7 bit 0 |
| IR 85 | 0x359 byte 2 |
| IR 86 | 0x359 byte 3 |
| IR 87 | 0x399 byte 2 |
| IR 88 | 0x359 byte 0 |
| IR 89 | 0x359 byte 1 |
| IR 90 | 0x399 byte 4 |
| IR 91 | 0x359 byte 7 |
| IR 92 | 0x399 byte 3 |

Never filled: IR 84: stays at the App's default, 40.0 V; IR 96; IR 98; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 18kPV App 0x1B, 0x2A: code 21: CAN

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 21)

Frames: 0x30F, 0x351, 0x355, 0x356, 0x35A, 0x35F

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE |
| IR 81 | 0x351 bytes 2-3 LE |
| IR 82 | 0x351 bytes 4-5 LE |
| IR 97 | 0x35F bytes 4-5 LE |
| IR 84 | 0x351 bytes 6-7 LE |
| IR 106 | 0x356 bytes 6-7 LE |
| IR 95 bits 0, 1, 4 | made from 0x351: allowed while that current limit is not 0; bit 4 from 0x30F byte 0 bit 0 |
| IR 85-92 | 0x35A bytes 0-7 |
| IR 93 | 0x30F byte 0 |
| IR 98 | 0x356 bytes 2-3 LE, signed |

Never filled: IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104

### 18kPV App 0x1B, 0x2A: code 0, 6, 11, 18: RS485 (EG4 Modbus)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 18kPV); what starts a poll was called by hand. Codes run: 0, 11

Asks for: poll of 16 words from address 0 (function 03), battery address 1; w0 is the first

| register | from |
|---|---|
| IR 83 | w0 |
| IR 81 | w1 |
| IR 82 | w2 |
| IR 5 low | w3 low byte |
| IR 5 high | w3 high byte |
| IR 97 | w4 |
| IR 4 | w5; 0.1 V |
| IR 98 | w6, signed |
| IR 95 bits 0, 1, 4 | w7 bits 0 / 1 / 2 or 3 |
| IR 99 | w8 |
| IR 100 | w9 |
| IR 101 | w10 |
| IR 102 | w11 |
| IR 103 | w12, signed |
| IR 104 | w13, signed |
| IR 106 | w15 |
| IR 90 | w7 |

Never filled: IR 84: stays at the App's default, 40.0 V; IR 96

### 18kPV App 0x1B, 0x2A: code 2: RS485 (Pylontech ASCII)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 18kPV); what starts a poll was called by hand. Codes run: 2

Asks for: Pylontech ASCII, commands 42, 44, 92 (address 2 on, one per pack)

| register | from |
|---|---|
| IR 4 | reply 42, pack voltage in mV, × 0.01 |
| IR 5 low | reply 42: remaining / full capacity, cut to a whole %; clamp: 100; 0 when the full capacity is 0 |
| IR 98 | reply 42, current, signed, × 10; 10 times the 12000XP's and 6000XP's for the same reply; wraps past +-3276 |
| IR 97 | reply 42, full capacity in mAh, × 0.001 |
| IR 83 | reply 92, charge voltage in mV, × 0.01 |
| IR 84 | reply 92, discharge voltage in mV, × 0.01 |
| IR 81 | reply 92, charge current limit, × 10; 10 times the 12000XP's and 6000XP's for the same reply |
| IR 82 | reply 92, discharge current limit, × 10; 10 times the 12000XP's and 6000XP's for the same reply |
| IR 95 bits 0, 1, 4 | reply 92 status bits 7 / 6 / 5 |
| IR 95 bit 6 | reply 44, discharge MOSFET reported off (docs/72) |
| IR 85-89 | reply 44, status bytes 1-5 (docs/72) |
| IR 90 | reply 92 status |
| IR 96 | packs that answered, 3 at most |

Never filled: IR 5 high; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 18kPV App 0x1B, 0x2A: code 8: RS485 (Pylontech ASCII)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 18kPV); what starts a poll was called by hand. Codes run: 8

Asks for: Pylontech ASCII, commands 42, 44, 92

| register | from |
|---|---|
| IR 4 | reply 42, pack voltage in mV, × 0.01 |
| IR 5 low | reply 42: remaining / full capacity, cut to a whole %; clamp: 100; 0 when the full capacity is 0 |
| IR 98 | reply 42, current, signed, × 10; 10 times the 12000XP's and 6000XP's for the same reply; wraps past +-3276 |
| IR 97 | reply 42, full capacity in mAh, × 0.001 |
| IR 83 | reply 92, charge voltage in mV, × 0.01 |
| IR 84 | reply 92, discharge voltage in mV, × 0.01 |
| IR 81 | reply 92, charge current limit, × 10; 10 times the 12000XP's and 6000XP's for the same reply |
| IR 82 | reply 92, discharge current limit, × 10; 10 times the 12000XP's and 6000XP's for the same reply |
| IR 95 bits 0, 1, 4 | reply 92 status bits 7 / 6 / 5 |
| IR 95 bit 6 | reply 44, discharge MOSFET reported off (docs/72) |
| IR 85-89 | reply 44, status bytes 1-5 (docs/72) |

Never filled: IR 5 high; IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 18kPV App 0x1B: code 3, 4, 7, 9, 10, 12, 13, 15, 16, 22, 23, 24, 25, 26, 27, 28, 29: nothing

Emulated: CAN: every standard id and 0x18FF1870-77 sent (idscan.py), nothing moved. RS485: no case for these codes in the task (static)

Never filled: all: no decoder, so nothing the battery sends is used

### 18kPV App 0x2A: code 22: CAN (BASCO)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 22)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C, 0x35E, 0x373

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE |
| IR 81 | 0x351 bytes 2-3 LE |
| IR 82 | 0x351 bytes 4-5 LE |
| IR 97 | 0x35E bytes 6-7 LE |
| IR 84 | 0x351 bytes 6-7 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 95 bit 5 | 0x35C byte 0 bit 3 |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 BE |
| IR 100 | 0x359 bytes 2-3 BE |
| IR 101 | 0x373 bytes 0-1 LE |
| IR 102 | 0x373 bytes 2-3 LE |
| IR 103 | 0x373 bytes 4-5 LE, signed |
| IR 104 | 0x373 bytes 6-7 LE, signed |

Never filled: IR 96; IR 106

### 18kPV App 0x2A: code 3, 4, 7, 9, 10, 12, 13, 15, 16, 23, 24, 25, 26, 27, 28, 29: nothing

Emulated: CAN: every standard id and 0x18FF1870-77 sent (idscan.py), nothing moved. RS485: no case for these codes in the task (static)

Never filled: all: no decoder, so nothing the battery sends is used

## 6000XP

### 6000XP App 0x12: code 0, 1, 6, 10, 19: CAN (Standard set (EG4, Lux and others))

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 0)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE; clamp: HR 99 |
| IR 81 | 0x351 bytes 2-3 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x351 bytes 4-5 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 87 | 0x35C byte 0 -> high byte; low byte a summary of the permissions |
| IR 88 | 0x359 bytes 0-1 LE |
| IR 89 | 0x359 bytes 2-3 LE |
| IR 96 | 0x359 byte 4 |
| IR 97 | 0x359 bytes 5-6 LE, or 50 x byte 4 when they are 0; many batteries send the letters PN or pn here: 20048 or 28272 |
| IR 101 | 0x355 bytes 4-5 LE |
| IR 102 | 0x355 bytes 6-7 LE |
| IR 103 | 0x356 bytes 4-5 LE, signed |
| IR 104 | 0x356 bytes 6-7 LE, signed |

Never filled: IR 84

### 6000XP App 0x12: code 2, 17: CAN (Pylontech-type CAN)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 2)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C, 0x373, 0x379

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE; clamp: HR 99 |
| IR 81 | 0x351 bytes 2-3 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x351 bytes 4-5 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 87 | 0x35C byte 0 -> high byte; low byte a summary of the permissions |
| IR 88 | 0x359 bytes 0-1 LE |
| IR 89 | 0x359 bytes 2-3 LE |
| IR 96 | 0x359 byte 4 |
| IR 97 | 0x379 bytes 0-1 LE, or 50 x 0x359 byte 4 without a 0x379 |
| IR 101 | 0x373 bytes 2-3 LE |
| IR 102 | 0x373 bytes 0-1 LE |
| IR 103 | 0x373 bytes 6-7 LE, signed, × 10; kelvin; reads -273.0 while 0x373 is missing |
| IR 104 | 0x373 bytes 4-5 LE, signed, × 10; kelvin; reads -273.0 while 0x373 is missing |

Never filled: IR 84

### 6000XP App 0x12: code 8: CAN (Pylontech-type CAN, capacity in 0x35F)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 8)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C, 0x35F

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE; clamp: HR 99 |
| IR 81 | 0x351 bytes 2-3 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x351 bytes 4-5 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 87 | 0x35C byte 0 -> high byte; low byte a summary of the permissions |
| IR 88 | 0x359 bytes 0-1 LE |
| IR 89 | 0x359 bytes 2-3 LE |
| IR 96 | 0x359 byte 4 |
| IR 97 | 0x35F bytes 4-5 LE, or 50 x 0x359 byte 4 without a 0x35F |

Never filled: IR 84; IR 101; IR 102; IR 103; IR 104

### 6000XP App 0x12: code 16: CAN (Pylontech-type CAN, no capacity)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 16)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE; clamp: HR 99 |
| IR 81 | 0x351 bytes 2-3 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x351 bytes 4-5 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 87 | 0x35C byte 0 -> high byte; low byte a summary of the permissions |
| IR 88 | 0x359 bytes 0-1 LE |
| IR 89 | 0x359 bytes 2-3 LE |
| IR 96 | 0x359 byte 4 |
| IR 97 | 0x359 byte 4, × 50; 50 Ah for each pack, not the battery's capacity |

Never filled: IR 84; IR 101; IR 102; IR 103; IR 104

### 6000XP App 0x12: code 7: CAN

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 7)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35F, 0x399

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE; clamp: HR 99 |
| IR 81 | 0x351 bytes 2-3 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x351 bytes 4-5 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 97 | 0x35F bytes 4-5 LE |
| IR 95 bits 0, 1, 4 | 0x399 byte 3 bits 0 / 1 / 2 or 3; bit 4 also from 0x359 byte 7 bit 0 |
| IR 84 | 0x351 bytes 6-7 LE |
| IR 85 | 0x359 bytes 0-1 LE |
| IR 86 | 0x399 byte 4 |
| IR 87 | 0x359 bytes 2-3 LE |
| IR 88 | 0x399 byte 2 |
| IR 89 | 0x359 byte 7 (low), 0x399 byte 3 (high) |
| IR 96 | 0x359 byte 4 |

Never filled: IR 98; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 6000XP App 0x12: code 14: CAN (WeCo)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 14)

Frames: 0x30F, 0x351, 0x355, 0x356, 0x35A, 0x35F

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE; clamp: HR 99 |
| IR 81 | 0x351 bytes 2-3 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x351 bytes 4-5 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 97 | 0x35F bytes 4-5 LE |
| IR 84 | 0x351 bytes 6-7 LE |
| IR 106 | 0x356 bytes 6-7 LE |
| IR 95 bits 0, 1, 4 | made from 0x351: allowed while that current limit is not 0; bit 4 from 0x30F byte 0 bit 0 |
| IR 85-88 | 0x35A words 0-3 LE |
| IR 89 | 0x30F byte 0 |

Never filled: IR 96; IR 98; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104

### 6000XP App 0x12: code 12: CAN (BYD)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 12)

Frames: 0x351, 0x355, 0x356, 0x35A, 0x35F, 0x360

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE; clamp: HR 99 |
| IR 81 | 0x351 bytes 2-3 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x351 bytes 4-5 LE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 97 | 0x35F bytes 4-5 LE |
| IR 85-88 | 0x35A words 0-3 LE |
| IR 89 | 0x360 byte 0 |
| IR 95 bits 0, 1 | on, unless an alarm bit in 0x35A bytes 0-3 is set |

Never filled: IR 84; IR 96; IR 98; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 6000XP App 0x12: code 18: CAN (GW)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 18)

Frames: 0x311, 0x312, 0x313, 0x314, 0x319, 0x322

| register | from |
|---|---|
| IR 4 | 0x313 bytes 0-1 BE, × 0.1; frame in 0.01 V; rounded to 0.1 V; wraps above 655.35 V |
| IR 5 low | 0x313 byte 6 |
| IR 5 high | 0x313 byte 7 bits 0-6 |
| IR 83 | 0x311 bytes 0-1 BE; clamp: HR 99 |
| IR 81 | 0x311 bytes 2-3 BE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 82 | 0x311 bytes 4-5 BE; climbs to the battery's value in steps, over about 10-30 s; also held down by the inverter's own limit |
| IR 95 bits 0, 1, 4 | 0x319 byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 97 | 0x312 byte 4, × 64; 64 Ah for each pack, not the battery's capacity |
| IR 98 | 0x313 bytes 2-3 BE, signed |
| IR 99 | 0x312 bytes 0-1 LE |
| IR 100 | 0x312 bytes 2-3 LE |
| IR 101 | 0x319 bytes 1-2 BE |
| IR 102 | 0x319 bytes 3-4 BE |
| IR 103 | 0x322 bytes 0-1 BE, signed |
| IR 104 | 0x322 bytes 2-3 BE, signed |
| IR 106 | 0x314 bytes 6-7 BE |
| IR 87 | 0x319 byte 0 bits 4-7 -> high byte; low byte a summary |
| IR 88 | 0x312 bytes 0-1 LE |
| IR 89 | 0x312 bytes 2-3 LE |
| IR 96 | 0x312 byte 4 |

Never filled: IR 84

### 6000XP App 0x12: code 23: CAN (Soltaro)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 23)

Frames: 18FF1872-18FF1876, extended

| register | from |
|---|---|
| IR 4 | 0x18FF1876 bytes 0-1 LE, × 0.01; frame in mV |
| IR 5 low | 0x18FF1873 byte 4 |
| IR 95 bits 0, 1 | 0x18FF1875 byte 0: on, unless one of its fault bits is set |
| IR 87 | a summary of the permissions |

Never filled: IR 5 high; IR 81; IR 82; IR 83; IR 84; IR 96; IR 97; IR 98; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 6000XP App 0x12: code 0, 6, 11: RS485 (EG4 Modbus)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 0

Asks for: poll of 16 words from address 0 (function 03), battery address 1; w0 is the first

| register | from |
|---|---|
| IR 83 | w0; clamp: HR 99 |
| IR 81 | w1 |
| IR 82 | w2 |
| IR 5 low | w3 low byte |
| IR 5 high | w3 high byte |
| IR 97 | w4 |
| IR 4 | w5; 0.1 V |
| IR 98 | w6, signed |
| IR 95 bits 0, 1, 4 | w7 bits 0 / 1 / 2 or 3 |
| IR 99 | w8 |
| IR 100 | w9 |
| IR 101 | w10 |
| IR 102 | w11 |
| IR 103 | w12, signed |
| IR 104 | w13, signed |
| IR 106 | w15 |
| IR 96 | w14 |
| IR 87 | w7 low byte -> high byte |

Never filled: IR 84

### 6000XP App 0x12: code 2: RS485 (Pylontech ASCII)

Inferred: not run on this image; the same code ran on the 12000XP (t_rs485.py)

Asks for: Pylontech ASCII, commands 42, 44, 92 (one address per pack)

| register | from |
|---|---|
| IR 4 | reply 42, pack voltage in mV, × 0.01 |
| IR 5 low | reply 42: remaining / full capacity, cut to a whole %; clamp: 100; 0 when the full capacity is 0 |
| IR 98 | reply 42, current, signed; a tenth of the 18kPV's for the same reply |
| IR 97 | reply 42, full capacity in mAh, × 0.001 |
| IR 83 | reply 92, charge voltage in mV, × 0.01 |
| IR 84 | reply 92, discharge voltage in mV, × 0.01 |
| IR 81 | reply 92, charge current limit; a tenth of the 18kPV's for the same reply |
| IR 82 | reply 92, discharge current limit; a tenth of the 18kPV's for the same reply |
| IR 95 bits 0, 1, 4 | reply 92 status bits 7 / 6 / 5 |
| IR 95 bit 6 | reply 44, discharge MOSFET reported off (docs/72) |
| IR 85-86 | reply 44, status bytes 1-4 in pairs (docs/72) |
| IR 87 | reply 92 status -> high byte |
| IR 96 | packs that answered, 3 at most |

Never filled: IR 5 high; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 6000XP App 0x12: code 4, 5: RS485 (Pylontech ASCII, capacity ten times higher)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 5

Asks for: Pylontech ASCII, commands 42, 44, 92

| register | from |
|---|---|
| IR 4 | reply 42, pack voltage in mV, × 0.01 |
| IR 5 low | reply 42: remaining / full capacity, cut to a whole %; clamp: 100; 0 when the full capacity is 0 |
| IR 98 | reply 42, current, signed; a tenth of the 18kPV's for the same reply |
| IR 97 | reply 42, full capacity in mAh, × 0.01; ten times what codes 2 and 8 read for the same reply |
| IR 83 | reply 92, charge voltage in mV, × 0.01 |
| IR 84 | reply 92, discharge voltage in mV, × 0.01 |
| IR 81 | reply 92, charge current limit; a tenth of the 18kPV's for the same reply |
| IR 82 | reply 92, discharge current limit; a tenth of the 18kPV's for the same reply |
| IR 95 bits 0, 1, 4 | reply 92 status bits 7 / 6 / 5 |
| IR 95 bit 6 | reply 44, discharge MOSFET reported off (docs/72) |
| IR 85-86 | reply 44, status bytes 1-4 in pairs (docs/72) |
| IR 87 | reply 92 status -> high byte |

Never filled: IR 5 high; IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 6000XP App 0x12: code 8, 10: RS485 (Pylontech ASCII)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 8

Asks for: Pylontech ASCII, commands 42, 44, 92

| register | from |
|---|---|
| IR 4 | reply 42, pack voltage in mV, × 0.01 |
| IR 5 low | reply 42: remaining / full capacity, cut to a whole %; clamp: 100; 0 when the full capacity is 0 |
| IR 98 | reply 42, current, signed; a tenth of the 18kPV's for the same reply |
| IR 97 | reply 42, full capacity in mAh, × 0.001 |
| IR 83 | reply 92, charge voltage in mV, × 0.01 |
| IR 84 | reply 92, discharge voltage in mV, × 0.01 |
| IR 81 | reply 92, charge current limit; a tenth of the 18kPV's for the same reply |
| IR 82 | reply 92, discharge current limit; a tenth of the 18kPV's for the same reply |
| IR 95 bits 0, 1, 4 | reply 92 status bits 7 / 6 / 5 |
| IR 95 bit 6 | reply 44, discharge MOSFET reported off (docs/72) |
| IR 85-86 | reply 44, status bytes 1-4 in pairs (docs/72) |
| IR 87 | reply 92 status -> high byte |

Never filled: IR 5 high; IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 6000XP App 0x12: code 3: RS485 (Enopte)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 3

Asks for: asks 7F 10 02 06 11 58

| register | from |
|---|---|
| IR 4 | bytes 11-12 LE, mV, × 0.01 |
| IR 5 low | remaining (bytes 17-18) / full (19-20) capacity, % |
| IR 97 | bytes 19-20 LE |
| IR 98 | bytes 5-6 LE, signed |
| IR 95 bits 0, 1 | byte 21 bits 6 / 7 |

Never filled: IR 5 high; IR 81; IR 82; IR 83; IR 84; IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 6000XP App 0x12: code 9: RS485 (Stealth)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 9

Asks for: asks 33 words from 0 (function 03), address 1

| register | from |
|---|---|
| IR 4 | a word in 0.01 V, × 0.1 |
| IR 5 low | byte 49 |
| IR 97 | a word, × 3.6; scale as measured, unit not known |
| IR 98 | bytes 2-3 BE, 0.01 A, × 0.1; the sign is lost: -12.3 A reads +643.0 A |
| IR 81 | fixed 66.0 A |
| IR 82 | fixed 66.0 A |
| IR 83 | a fixed voltage, cut to HR 99 (57.4 V in the run) |
| IR 95 bits 0, 1 | on, unless a fault bit is set |

Never filled: IR 5 high; IR 84; IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 6000XP App 0x12: code 13: RS485 (SHINWA)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 13

Asks for: asks 47 words from 0x0FFF (function 04), address 0x27

| register | from |
|---|---|
| IR 4 | bytes 0-1 BE, 0.01 V, × 0.1 |
| IR 5 low | byte 16-17 word, × 0.01 |
| IR 98 | bytes 2-3 BE, less 10000, signed |
| IR 81 | fixed 66.0 A |
| IR 82 | fixed 66.0 A |
| IR 83 | fixed 56.0 V |
| IR 85-87 | alarm words |
| IR 95 bits 0, 1 | status bits 2 / 3 |
| IR 101 | highest of the cell words |
| IR 102 | lowest of the cell words |
| IR 103 | highest temperature word, less 400, signed |
| IR 104 | lowest temperature word, less 400, signed |

Never filled: IR 5 high; IR 84; IR 96; IR 97; IR 99; IR 100; IR 106

### 6000XP App 0x12: code 15: RS485 (Murata)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 15

Asks for: asks 68 words from 0x13 (function 04), address 1

| register | from |
|---|---|
| IR 4 | bytes 94-95 BE, mV, × 0.01 |
| IR 5 low | a word, × 0.1 |
| IR 5 high | a word, × 0.1 |
| IR 81 | a 32-bit current in mA, × 0.01 |
| IR 82 | a 32-bit current in mA, × 0.01 |
| IR 83 | a 32-bit value in mV, × 0.01; clamp: HR 99 |
| IR 85-89 | alarm words |
| IR 95 bits 0, 1 | status and alarm bits |
| IR 96 | bytes 16-17 BE |
| IR 97 | a 32-bit capacity in mAh, × 0.001 |
| IR 98 | a 32-bit current in mA, signed, × 0.01 |
| IR 101 | bytes 104-105 BE |
| IR 102 | bytes 106-107 BE |
| IR 103 | bytes 108-109 BE, less 2732, signed |
| IR 104 | bytes 110-111 BE, less 2732, signed |
| IR 106 | bytes 124-125 BE |

Never filled: IR 84; IR 99; IR 100

### 6000XP App 0x12: code 19: RS485 (Beta)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 19

Asks for: asks 69 words from 0x30 (function 03), address 1

| register | from |
|---|---|
| IR 4 | bytes 4-5 BE, 0.1 V |
| IR 5 low | byte 7 |
| IR 81 | a word |
| IR 82 | a word |
| IR 83 | bytes 128-129 BE; clamp: HR 99 |
| IR 84 | bytes 130-131 BE |
| IR 95 bits 0, 1, 4 | status bits 7 / 6 / 5 or 4 |
| IR 87 | status byte -> high byte |
| IR 97 | a 32-bit capacity in mAh, × 0.001 |
| IR 98 | a 32-bit current, signed |

Never filled: IR 5 high; IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 6000XP App 0x12: code 20: RS485 (Revov)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 20

Asks for: ASCII, version 22, command 42; asks addresses 1-15 in turn

| register | from |
|---|---|
| IR 4 | a word in 0.01 V, × 0.1 |
| IR 5 low | a word, % |
| IR 5 high | a word, % |
| IR 81 | fixed 120.0 A |
| IR 82 | fixed 120.0 A |
| IR 83 | fixed 56.4 V |
| IR 84 | fixed 43.2 V |
| IR 85-89 | alarm words |
| IR 95 bits 0, 1 | on, unless alarm bits are set |
| IR 97 | a word, × 0.01 |
| IR 98 | a word in 0.01 A, × 0.1; the sign is lost: -12.3 A reads +643.0 A |
| IR 101 | highest of the cells |
| IR 102 | lowest of the cells |
| IR 103 | highest of the temperatures, signed |
| IR 104 | lowest of the temperatures, signed |

Never filled: IR 96; IR 99; IR 100; IR 106

### 6000XP App 0x12: code 21: RS485 (BeebeeJ)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 21

Asks for: asks 16 words from 0 (function 03) at addresses 1-15 in turn

| register | from |
|---|---|
| IR 4 | a word in 0.01 V, × 0.1 |
| IR 5 low | low byte of word 2 |
| IR 5 high | low byte of word 3 |
| IR 81 | fixed 100.0 A |
| IR 82 | fixed 100.0 A |
| IR 83 | fixed 57.0 V |
| IR 84 | fixed 43.2 V |
| IR 85-89 | bytes 18-23, alarms and status |
| IR 95 bits 0, 1 | byte 22 bits 2 / 3 |
| IR 97 | word 5, × 0.01 |
| IR 98 | word 0 in 0.01 A, signed, × 0.1 |

Never filled: IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 6000XP App 0x12: code 23: RS485 (Soltaro)

Emulated: replies to the App's own polls through the UART interrupt (t_rs485.py, rsmap.py on the 12000XP); what starts a poll was called by hand. Codes run: 23

Asks for: asks 7E 00 01 00 00 0D

| register | from |
|---|---|
| IR 4 | cell words, × 0.01; wrong: a running sum that is never cleared, so it changes with every reply |
| IR 5 low | byte 39 |
| IR 95 bits 0, 1 | on, unless alarm bits are set |

Never filled: IR 5 high; IR 81; IR 82; IR 83; IR 84; IR 96; IR 97; IR 98; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### 6000XP App 0x12: code 24, 25, 26, 27, 28, 29: nothing

Emulated: CAN: every standard id and 0x18FF1870-77 sent (idscan.py), nothing moved. RS485: no case for these codes in the task (static)

Never filled: all: no decoder, so nothing the battery sends is used

### 6000XP App 0x12: code 22: CAN (Naxin)

Emulated: every standard id and 0x18FF1870-77 sent (idscan.py), nothing moved

Never filled: all: the decoder does nothing

## XR 60

### XR 60 App 0x07: code 0, 1, 6, 18, 19: CAN (Standard set (EG4, Lux and others))

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 0)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C, 0x35E

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE; clamp: wraps above 6553; IR 4 = frame word + 5, so the word must be in 0.1 V, and the register reads 0.5 V too high |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE |
| IR 81 | 0x351 bytes 2-3 LE |
| IR 82 | 0x351 bytes 4-5 LE |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 90 | 0x35C byte 0 |
| IR 91-94 | 0x359 bytes 0-3 |
| IR 84 | 0x351 bytes 6-7 LE |
| IR 95 bit 5 | 0x35C byte 0 bit 3 |
| IR 96 | 0x359 byte 4 |
| IR 97 | 0x359 bytes 5-6 LE; many batteries send the letters PN or pn here: 20048 or 28272 |
| IR 101 | 0x355 bytes 4-5 LE |
| IR 102 | 0x355 bytes 6-7 LE |
| IR 103 | 0x356 bytes 4-5 LE, signed |
| IR 104 | 0x356 bytes 6-7 LE, signed |

### XR 60 App 0x07: code 3: CAN (Standard set (EG4, Lux and others), the App's default)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 3)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C, 0x35E

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE; clamp: wraps above 6553; IR 4 = frame word + 5, so the word must be in 0.1 V, and the register reads 0.5 V too high |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE |
| IR 81 | 0x351 bytes 2-3 LE |
| IR 82 | 0x351 bytes 4-5 LE |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 90 | 0x35C byte 0 |
| IR 91-94 | 0x359 bytes 0-3 |
| IR 84 | 0x351 bytes 6-7 LE |
| IR 95 bit 5 | 0x35C byte 0 bit 3 |
| IR 97 | 0x359 bytes 5-6 LE; many batteries send the letters PN or pn here: 20048 or 28272 |
| IR 101 | 0x355 bytes 4-5 LE |
| IR 102 | 0x355 bytes 6-7 LE |
| IR 103 | 0x356 bytes 4-5 LE, signed |
| IR 104 | 0x356 bytes 6-7 LE, signed |

Never filled: IR 96

### XR 60 App 0x07: code 5: CAN (Standard set (EG4, Lux and others), no lost-battery check)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 0)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C, 0x35E

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE; clamp: wraps above 6553; IR 4 = frame word + 5, so the word must be in 0.1 V, and the register reads 0.5 V too high |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE |
| IR 81 | 0x351 bytes 2-3 LE |
| IR 82 | 0x351 bytes 4-5 LE |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 90 | 0x35C byte 0 |
| IR 91-94 | 0x359 bytes 0-3 |
| IR 84 | 0x351 bytes 6-7 LE |
| IR 95 bit 5 | 0x35C byte 0 bit 3 |
| IR 97 | 0x359 bytes 5-6 LE; many batteries send the letters PN or pn here: 20048 or 28272 |
| IR 101 | 0x355 bytes 4-5 LE |
| IR 102 | 0x355 bytes 6-7 LE |
| IR 103 | 0x356 bytes 4-5 LE, signed |
| IR 104 | 0x356 bytes 6-7 LE, signed |

Never filled: IR 96

### XR 60 App 0x07: code 2: CAN (Pylontech-type CAN)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 2)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C, 0x373, 0x379

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE; clamp: wraps above 6553; IR 4 = frame word + 5, so the word must be in 0.1 V, and the register reads 0.5 V too high |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE |
| IR 81 | 0x351 bytes 2-3 LE |
| IR 82 | 0x351 bytes 4-5 LE |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 90 | 0x35C byte 0 |
| IR 91-94 | 0x359 bytes 0-3 |
| IR 96 | 0x359 byte 4 |
| IR 97 | 0x379 bytes 0-1 LE, or 50 x 0x359 byte 4 without a 0x379 |
| IR 101 | 0x373 bytes 2-3 LE |
| IR 102 | 0x373 bytes 0-1 LE |
| IR 103 | 0x373 bytes 6-7 LE, signed, × 10; kelvin; reads -273.0 while 0x373 is missing |
| IR 104 | 0x373 bytes 4-5 LE, signed, × 10; kelvin; reads -273.0 while 0x373 is missing |

Never filled: IR 84

### XR 60 App 0x07: code 8: CAN (Pylontech-type CAN, capacity in 0x35F)

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 8)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35C, 0x35F

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE; clamp: wraps above 6553; IR 4 = frame word + 5, so the word must be in 0.1 V, and the register reads 0.5 V too high |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE |
| IR 81 | 0x351 bytes 2-3 LE |
| IR 82 | 0x351 bytes 4-5 LE |
| IR 98 | 0x356 bytes 2-3 LE, signed |
| IR 99 | 0x359 bytes 0-1 LE |
| IR 100 | 0x359 bytes 2-3 LE |
| IR 95 bits 0, 1, 4 | 0x35C byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 106 | 0x35C bytes 2-3 LE |
| IR 96 | 0x359 byte 4 |
| IR 97 | 0x35F bytes 4-5 LE |

Never filled: IR 84; IR 101; IR 102; IR 103; IR 104

### XR 60 App 0x07: code 14: CAN

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 14)

Frames: 0x400, 0x401, 0x403, 0x404

| register | from |
|---|---|
| IR 4 | 0x401 bytes 0-1 LE; clamp: wraps above 6553; IR 4 = frame word + 5, so the word must be in 0.1 V, and the register reads 0.5 V too high |
| IR 5 low | 0x400 bytes 0-1 LE, × 0.1 |
| IR 5 high | 0x400 bytes 2-3 LE, × 0.1 |
| IR 81 | 0x404 bytes 2-3 LE |
| IR 82 | 0x404 bytes 0-1 LE |
| IR 83 | 0x404 bytes 5-6 LE |
| IR 90 | 0x404 byte 7 |
| IR 91-94 | 0x403 bytes 0-3 |
| IR 95 bits 0, 1, 4 | 0x404 byte 7 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 95 bit 5 | 0x404 byte 7 bit 3 |
| IR 98 | 0x401 bytes 2-3 LE, signed, × 0.1 |
| IR 99 | 0x403 bytes 0-1 LE |
| IR 100 | 0x403 bytes 2-3 LE |
| IR 101 | 0x400 bytes 6-7 LE |
| IR 102 | 0x400 bytes 4-5 LE |
| IR 103 | 0x401 bytes 6-7 LE, signed |
| IR 104 | 0x401 bytes 4-5 LE, signed |

Never filled: IR 84; IR 96; IR 97; IR 106

### XR 60 App 0x07: code 17: CAN

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 17)

Frames: 0x311, 0x312, 0x313, 0x314, 0x319, 0x322

| register | from |
|---|---|
| IR 4 | 0x313 bytes 0-1 BE; clamp: wraps above 6553; IR 4 = frame word + 5, so the word must be in 0.1 V, and the register reads 0.5 V too high |
| IR 5 low | 0x313 byte 6 |
| IR 5 high | 0x313 byte 7 bits 0-6 |
| IR 83 | 0x311 bytes 0-1 BE |
| IR 81 | 0x311 bytes 2-3 BE |
| IR 82 | 0x311 bytes 4-5 BE |
| IR 95 bits 0, 1, 4 | 0x319 byte 0 bits 7 / 6 / 5 or 4; charge allowed / discharge allowed / battery asks for charge |
| IR 97 | 0x312 byte 4, × 64; 64 Ah for each pack, not the battery's capacity |
| IR 98 | 0x313 bytes 2-3 BE, signed |
| IR 99 | 0x312 bytes 0-1 LE |
| IR 100 | 0x312 bytes 2-3 LE |
| IR 101 | 0x319 bytes 1-2 BE |
| IR 102 | 0x319 bytes 3-4 BE |
| IR 103 | 0x322 bytes 0-1 BE, signed |
| IR 104 | 0x322 bytes 2-3 BE, signed |
| IR 106 | 0x314 bytes 6-7 BE |
| IR 90 | 0x319 byte 0 bits 4-7 |
| IR 91-94 | 0x312 bytes 0-3 |

Never filled: IR 84; IR 96

### XR 60 App 0x07: code 20: CAN

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 20)

Frames: 0x351, 0x355, 0x356, 0x359, 0x35F, 0x399

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE; clamp: wraps above 6553; IR 4 = frame word + 5, so the word must be in 0.1 V, and the register reads 0.5 V too high |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE |
| IR 81 | 0x351 bytes 2-3 LE |
| IR 82 | 0x351 bytes 4-5 LE |
| IR 97 | 0x35F bytes 4-5 LE |
| IR 95 bits 0, 1, 4 | 0x399 byte 3 bits 0 / 1 / 2 or 3; bit 4 also from 0x359 byte 7 bit 0 |
| IR 85 | 0x359 byte 2 |
| IR 86 | 0x359 byte 3 |
| IR 87 | 0x399 byte 2 |
| IR 88 | 0x359 byte 0 |
| IR 89 | 0x359 byte 1 |
| IR 90 | 0x399 byte 4 |
| IR 91 | 0x359 byte 7 |
| IR 92 | 0x399 byte 3 |

Never filled: IR 84; IR 96; IR 98; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104; IR 106

### XR 60 App 0x07: code 21: CAN

Emulated: each bit of each frame alone, through the CAN receive interrupt and the App's own tasks (fieldmap.py, code 21)

Frames: 0x30F, 0x351, 0x355, 0x356, 0x35A, 0x35F

| register | from |
|---|---|
| IR 4 | 0x356 bytes 0-1 LE; clamp: wraps above 6553; IR 4 = frame word + 5, so the word must be in 0.1 V, and the register reads 0.5 V too high |
| IR 5 low | 0x355 byte 0 |
| IR 5 high | 0x355 byte 2 |
| IR 83 | 0x351 bytes 0-1 LE |
| IR 81 | 0x351 bytes 2-3 LE |
| IR 82 | 0x351 bytes 4-5 LE |
| IR 97 | 0x35F bytes 4-5 LE |
| IR 84 | 0x351 bytes 6-7 LE |
| IR 106 | 0x356 bytes 6-7 LE |
| IR 95 bits 0, 1, 4 | made from 0x351: allowed while that current limit is not 0; bit 4 from 0x30F byte 0 bit 0 |
| IR 85-92 | 0x35A bytes 0-7 |
| IR 93 | 0x30F byte 0 |
| IR 98 | 0x356 bytes 2-3 LE, signed |

Never filled: IR 96; IR 99; IR 100; IR 101; IR 102; IR 103; IR 104

### XR 60 App 0x07: code 28: RS485

Static: read in the code only, not run. Codes run: none

Asks for: 19200 baud; registers near 63000 (function 03)

| register | from |
|---|---|
| IR 5 low | one word, × 0.01 |
| IR 5 high | one word, × 0.01 |
| IR 4 | a 32-bit value, × 0.01 |
| IR 98 | a 32-bit value, signed, × 0.01 |
| IR 81 | a power x 10 / volts |
| IR 82 | a power x 10 / volts |
| IR 83 | fixed 107.1 V |
| IR 84 | fixed 81.0 V |
| IR 101 | a word, × 0.1 |
| IR 102 | a word, × 0.1 |
| IR 103 | a word |
| IR 104 | a word |

Never filled: IR 96; IR 97; IR 99; IR 100; IR 106

### XR 60 App 0x07: code 4, 7, 9, 10, 11, 12, 13, 15, 16, 22, 23, 24, 25, 26, 27, 29: nothing

Emulated: CAN: every standard id and 0x18FF1870-77 sent (idscan.py), nothing moved. RS485: no case for these codes in the task (static)

Never filled: all: no decoder, so nothing the battery sends is used
