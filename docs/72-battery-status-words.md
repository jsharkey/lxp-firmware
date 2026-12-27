# docs/72 — The battery's status words, bit by bit

`IR 85-96`, `99-100`, `80` and `105`: which byte of the battery's messages each register holds, and what an EG4 battery puts in it. Short version:
[bms](wiring/ARM-UART5-dongle/topics/bms.md).

- **Proof words:** *emulated* = the image's own code was run; *static* = read in the code; *open* = not known.
- **Inverter images:** 18kPV App 0x1B and 0x2A, XR 60 App 0x07, 12000XP App 0x07, 6000XP App 0x12.
- **Battery images:** AW280-Z02T30, IN280-Z03T13, LL100-Z02T19 (byte-identical to SC100-Z02T19), LP100-Z02T06, EC100-Z03T20, LA100-Z03T21, WM314-Z03T21. "EG4 battery"
  means these, with CAN preset 0 (P01 EG4/LUX) and brand code 0 or 1 on the inverter, unless it says otherwise.
- No real battery was used, and no other version was checked.

> **For "may the battery charge or discharge", use IR 95 on every model.** EG4's site takes its *BMS Charge* and *BMS Discharge* from it, and it has the App's later limits.
> IR 87 is the battery's own answer ([docs/76](76-raising-confidence.md)).

## Which byte is where (default/EG4, Lux and Pylontech-type brands: codes 0, 1, 2, 5, 6, 18, 19; XR 60 also 3)

| model | register | holds | unit | proof |
|---|---|---|---|---|
| 18kPV, XR 60 | IR 90 low byte | CAN `0x35C` byte 0, unchanged: charge/discharge permits and force-charge request | bits | emulated |
| 18kPV | IR 90 on RS485 | word 7 of the EG4 Modbus reply (brands 0, 6, 11, 18): **other bit numbers**, see below. ASCII protocol (2, 8): charge/discharge status byte of command `0x92` | bits | emulated |
| 18kPV, XR 60 | IR 91, 92, 93, 94 | `0x359` byte 0, 1 (protections), 2, 3 (warnings), one byte each. IR 91/92 = IR 99, IR 93/94 = IR 100 | bits | emulated |
| 18kPV, XR 60 | IR 85-89 | 0 on CAN. 18kPV with the Pylontech ASCII protocol on RS485: status bytes 1-5 of the alarm reply (`0x44`) | bits | emulated (XR 60 RS485: open) |
| 18kPV, XR 60 | IR 96 | `0x359` byte 4: number of packs. 0 for brands 5, 14, 17, 20, 21 | packs | emulated |
| 12000XP, 6000XP | IR 87 high byte | CAN `0x35C` byte 0 with bit 3 removed; on RS485 the low byte of status word 7 (EG4) or the `0x92` status (ASCII) | bits | emulated |
| 12000XP, 6000XP | IR 87 low byte | the App's own summary, before its last limits (same bits as IR 95) | bits | emulated |
| 12000XP, 6000XP | IR 88, IR 89 | `0x359` bytes 0-1 and 2-3, **but held**: the first non-zero value stays for 30000 passes of the publishing code. IR 99/100 are the live copy. Not fed on RS485 | bits | emulated |
| 12000XP, 6000XP | IR 85, 86 | Pylontech ASCII on RS485: status 1+2, status 3+4 (low byte first; status 5 isn't served). 0 on CAN for these brands | bits | emulated |
| 12000XP, 6000XP | IR 96 | `0x359` byte 4, or word 14 of the RS485 reply | packs | emulated |
| 6000XP | IR 90-94 | **not battery data**: [status words from the inverter's DSP](71-xp-status-words.md) | bits | static |
| all four | IR 95 | the App's summary: bit 0 charging allowed, bit 1 discharging allowed, bit 4 battery asks for forced charging, bit 5 `0x35C` bit 3 (EG4 batteries never send it), bit 6 discharge MOSFET reported off (Pylontech ASCII) | bits | emulated |

## Other brand codes (CAN, emulated)

| brand | 18kPV, XR 60 | | brand | 12000XP, 6000XP (their own brand list) |
|---|---|---|---|---|
| 8 | IR 95 from `0x35C`[0], IR 96 = `0x359`[4]; IR 90-94 not fed by CAN | | 0, 1, 2, 6, 8, 10, 16, 17, 19 | as the table above |
| 14 | IR 90 = `0x404`[7]; IR 91-94 = `0x403`[0..3] | | 18 | IR 87 hi = `0x319`[0] & `0xF0`; IR 88 = `0x312`[0..1]; IR 89 = `0x312`[2..3]; IR 96 = `0x312`[4] |
| 17 | IR 90 = `0x319`[0] & `0xF0`; IR 91-94 = `0x312`[0..3] | | 7 | IR 85 = `0x359`[0..1]; 86 = `0x399`[4]; 87 = `0x359`[2..3]; 88 = `0x399`[2]; 89 = `0x359`[7], `0x399`[3]; 96 = `0x359`[4] |
| 20 | IR 85/86 = `0x359`[2], [3]; 87 = `0x399`[2]; 88/89 = `0x359`[0], [1]; 90 = `0x399`[4]; 91 = `0x359`[7]; 92 = `0x399`[3] | | 14, 12 | IR 85-88 = `0x35A`[0..7]; IR 89 = `0x30F`[0] (14) or `0x360`[0] (12) |
| 21 | IR 85-92 = `0x35A`[0..7]; IR 93 = `0x30F`[0] | | 13, 15, 20, 21 | IR 85-89 from RS485 (static, not decoded) |
| 28 (XR 60) | IR 85-90 = six alarm words of an RS485 reply, IR 91 = system state, IR 92 = App's handshake step (static) | | | |

## What the bits mean when an EG4 battery sends them

**`0x35C` byte 0 (18kPV, XR 60: IR 90; 12000XP, 6000XP: IR 87 high byte)**

| bit | set when | proof |
|---|---|---|
| 7 | charging is allowed. Old family: no charge-side protection and no fault. New family: charge current limit isn't 0 | emulated |
| 6 | discharging is allowed (same on the discharge side) | emulated |
| 5, 4 | force charge: set together when SOC reaches 0, cleared once SOC is 5 or more | set: emulated; clearing: static |
| 3-0 | never set by any of the images | emulated |

So `0xC0` = all fine, `0x40` = charging blocked, `0x80` = discharging blocked, `0xF0` = empty, asking to be charged.
With an old-family battery on CAN preset 2 (SLK), 3 (DY) or 8, bits 5/4 mean undervoltage protection instead of SOC 0.

**RS485 status word 7 (18kPV: IR 90; 12000XP/6000XP: IR 87 high byte)** (old family, emulated): bit 0 charging allowed, bit 1 discharging allowed,
bit 2 force charge (SOC 0, until 5), bit 3 **SOC is 100**. The inverters treat bits 2 and 3 alike and set IR 95 bit 4 (forced charge) for either.
Fault and warning words (8, 9) are always 0 in this reply, so IR 99/100 show nothing on RS485 with these batteries.

**`0x359`, CAN preset 0** (emulated for byte/bit <- battery's own bit; the names are explained [below](#evidence))

| byte: bit | 18kPV/XR 60 | 12000XP/6000XP | meaning | old family | new family (task 0) |
|---|---|---|---|---|---|
| 0: 1 | IR 91 b1 | IR 88 b1 | cell/pack overvoltage | never sent as a protection | never sent |
| 0: 2 | b2 | b2 | undervoltage | never sent as a protection | yes |
| 0: 3 | b3 | b3 | too hot (charge, discharge, MOSFET; new family also ambient) | yes | yes |
| 0: 4 | b4 | b4 | too cold (charge, discharge; new family also ambient) | yes | yes |
| 0: 7 | b7 | b7 | discharge overcurrent (new family also short circuit) | yes | yes |
| 1: 0 | IR 92 b0 | b8 | charge overcurrent | yes | yes |
| 1: 3 | IR 92 b3 | b11 | battery fault (fault bits 1, 2, 4) | never | yes |
| 2: 1 | IR 93 b1 | IR 89 b1 | overvoltage warning | yes | never |
| 2: 2 | b2 | b2 | undervoltage warning | yes | yes |
| 2: 3 | b3 | b3 | hot warning | yes | yes |
| 2: 4 | b4 | b4 | cold warning | yes | yes |
| 2: 7 | b7 | b7 | discharge current warning | AW280, LL100, LP100; not IN280 | yes |
| 3: 0 | IR 94 b0 | b8 | charge current warning | AW280, LL100, LP100; not IN280 | yes |

Old family = AW280, IN280, LL100/SC100, LP100. New family = EC100, LA100, WM314. All other bits are never set by them.
The inverters copy these bits; no use of a single `0x359` bit by an inverter was found, but that search wasn't complete (open).

## IR 80 and IR 105

| model | register (bits) | holds | proof |
|---|---|---|---|
| 18kPV | IR 80 b0-1, b2-6 | battery type and brand, copied from HR 0 bits 8-14 (not from the battery) | emulated |
| 18kPV | IR 80 high byte | 1 = the App has switched to RS485 because CAN stayed silent | emulated (set by seeding RAM), static (reason) |
| XR 60 | IR 80 | same shape | static |
| 12000XP, 6000XP | IR 80 b8-9 | battery is on RS485 | static |
| 18kPV | IR 105 b0-1 | battery firmware update over CAN: 1 running, 2 done, 3 failed | emulated (position), static (codes) |
| 18kPV | IR 105 b2 / b3 | generator cool-down run / generator start request | emulated (position), static (meaning) |
| 18kPV | IR 105 b4 | flash type of the App's memory chip ([docs/74](74-18kpv-status-words.md#ir-105-and-ir-185)) | static |
| 18kPV | IR 105 high byte | the four fan inputs (GPIOD 12-15): fan not turning, or turning while off ([docs/74](74-18kpv-status-words.md#ir-105-and-ir-185)) | emulated |
| XR 60 | IR 105 | same layout: update state in b0-1, other RAM flags above | static |

## Evidence

**Inverter side, CAN (emulated).** `tools/batt_status_words.py map|bits`. Each image's own CAN task ran on marked frames in its receive ring, all brand codes 0-29.
- 18kPV 1B: task `0802ef4c`; parsers `0802c3d8` (0, 1, 5, 6, 18, 19), `0802bc6c` (2, 8), `0802d538` (14), `0802ebf4` (17), `0802db28` (20), `0802e058` (21); serializer `0803c170`. 2A: `08035e5c`, `0806d170`.
- XR 60 07: task `08034cf8`, parsers `0803228a`, `08032844`, serializer `0800d004`.
- 12000XP 07: task `0802b328`, parser `08022bc8`, `08023c88` (7, 14), `08024010` (12), `0802415c` (18); publisher `080359dc`; getter `0801deec`.
- 6000XP 12: task `08026d1c`, parser `08039ba4`; publishers `08018a2c`, `0801b390`; getter `08035088`.
- 6000XP: in the run IR 95 bit 0 stayed 0 although `0x35C` bit 7 set IR 87 bit 0: a later limit in `0801b390` (SOC and others) removes it.
- Without any `0x35C`, but with `0x351` and a known maker name in `0x35E`, the 18kPV App makes the byte itself for brands 2, 8, 17: bit 7 = charge limit not 0, bit 6 = discharge limit not 0 (static).
- Brand 19 on the 18kPV/XR 60: `0x359`[4] (below 3, 3, 4 or more) rewrites the model bits of HR 0 (static). Worth its own look.

**Inverter side, RS485 (emulated).** `rs485` command: marked replies went to each parser. EG4 Modbus (slave 1, function 3, start 0, 16 words, low byte first):
`08018dd6` (1B), `08023bd6` (2A), `0803b444` (12000XP), `08023cb8` (6000XP). ASCII: `080198bc`, `080246f0`, `0803b874`, `080240e8`. Permit bits: `08018cce`, `0803b38c`, `0803b74c`.
The reply frames were handed straight to the parser, so the serial port and the choice of RS485 by brand are static.

**The hold of IR 88/89 (emulated).** Non-zero `0x359`, then another value: IR 99/100 followed at once, IR 88/89 only after 30000 calls of the publisher, on both XP images.
How long that is in seconds is open.

**Battery side (emulated).** `pack all`: each image's own frame builder ran with one source bit set at a time, for every CAN preset.
- Old family builders: `29f80` AW280, `2a0bc` IN280, `29ee0` LL100/SC100, `2a158` LP100. RS485 reply: `2f4fc`, `2f9e4`, `2f45c`, `2fab4`. Permits: IN280 `28d80` (charge), `28dcc` (discharge); force charge `28e38`.
- New family: tasks `12d38`, `130fc`, `13460`, `137d8`, `13b08` in LA100/WM314 (EC100 four lower), getter `14b20`. All three images gave the same map.
- Preset numbers, old family: 0 EG4/LUX, 1 GRW, 2 SLK, 3 DY, 4 MGR, 5 VCT, 6 LUX, 7 SMA (the image's name list, counted from 0; frame sets fit). 0 and 6 send the same. 8 has no name and sends "PYLO".
- New family: the numbers 0-4 in the tool are just the five tasks in code order; which one belongs to which brand name wasn't traced (open). Tasks 0, 1 and 3 send `0x359`/`0x35C` and agree,
  except that 1 and 3 put fault bit 4 at byte 3 bit 3 (IR 94 b3 / IR 89 b11) instead of byte 1 bit 3. In task 3 only bit 5 of `0x35C`, not bit 4, was set at SOC 0.
- The readings come from a separate cell-monitor board as Modbus registers `0x1A` warning, `0x1B` protection, `0x1C` fault. Its firmware isn't in the archive.
  So the names of these source bits are **deduced**, not read:

| board bit | name | why |
|---|---|---|
| 0, 1 / 2, 3 | over- / undervoltage | 0, 1 stop only charging, 2, 3 only discharging |
| 4 / 5 | charge / discharge overcurrent | stop only that direction, not grouped with the temperatures |
| 6 | ambient temperature | new family splits it into hot or cold by a temperature byte (`251d4`); old family by the sign of a temperature |
| 7 | MOSFET temperature | grouped with "hot", stops both directions |
| 8, 9 / 10, 11 | too hot / too cold (charge, discharge) | grouped with the proven hot / cold half of bit 6; LL100 and LP100: 8, 10 stop charging, 9, 11 discharging |
| 13 | short circuit | stops discharging, joined with discharge overcurrent in the new family; the Victron-style frame `0x35A` puts it at the public "short circuit" place |

  Hot/cold and charge/discharge are shown by code. "Voltage" for bits 0-3, "MOSFET" for 7 and "short circuit" for 13 also rest on the public `0x359`/`0x35A` layouts, which agree everywhere. Treat those labels as likely, not proven.
- **IN280 and AW280 differ:** their charge permit looks at bit 9 (discharge, hot) and not at bit 10 (charge, cold). So "too cold to charge" doesn't clear `0x35C` bit 7 on them. It looks like a slip in the battery firmware.
- **Several packs:** the new family reports a protection or warning only when *all* packs have it (it ANDs them, `10e38`); the old family when *any* has (warnings: OR, `29734`). Static.
- A real battery was not used; nothing here shows how often a bit occurs.

**Agreement with live data.** docs/65's history: a `FAAB-1B1C` shows IR 90 as `0xC0`/`0x40` with IR 95 as 3/2, losing a bit exactly when IR 81 is 0. That is `0x35C` bit 7 as decoded.
The 12000XP's `0xC003` in IR 87 with IR 95 moving between 2 and 3 fits too: IR 95 has the App's later limits, IR 87 doesn't.

### Open

- XR 60: which code feeds IR 90 on RS485 (it serves `0x2000c300` then; no writer found).
- Bits of IR 85-93 for brands 14, 20, 21, 28 and 7, 12: their batteries' firmware isn't here. For 21 the layout is the Victron-style `0x35A` two-bit code (01 alarm, 10 OK), as the EG4 presets that send `0x35A` do (emulated on the battery side).
- Pylontech ASCII status 1-5: byte positions are emulated, bit names known only from the public protocol, except the ones the App uses.
- What the App does with "forced charge" when the RS485 battery reports 100 % (word 7 bit 3).
- Fault bits 1, 2, 4 of the new family have no proven names (4 sits at the public "cell imbalance" place in the old family's SMA preset).

### Rerun

    python3 tools/batt_status_words.py map 18kpv --brand 0 20 21     # 12000xp 6000xp xr60 18kpv2a
    python3 tools/batt_status_words.py bits 18kpv --brand 1 --id 0x35c --byte 0
    python3 tools/batt_status_words.py rs485 12000xp
    python3 tools/batt_status_words.py pack IN280                    # or all

`18kpv2a` needs `LXP_18KPV2A_IMAGE`, and `pack` needs the private battery images. The IR 80, IR 105 and hold tests were one-off runs and aren't in the tool.
