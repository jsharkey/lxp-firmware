# Clock, address and language

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [settings](../generated/settings.md) · [write order and linked limits](../write-order.md) (they win over any fixed write range here) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 6000XP HR 15-16; XR 60 HR 15-16.

**Also on this subject:**

- [diagnostics](diagnostics.md): HR 225 Service page password
- [function-switches](function-switches.md): HR 110 b7 Buzzer

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 12 b0-7 | Time_Year | Clock: year | Year minus 2000. Set the six clock bytes together, with one 0x10 write. | HMI trace |
| HR 12 b8-15 | Time_Month | Clock: month | Month. Set the six clock bytes together, with one 0x10 write. | HMI trace |
| HR 13 b0-7 | Time_Date | Clock: day | Day of the month. Set the six clock bytes together, with one 0x10 write. | HMI trace |
| HR 13 b8-15 | Time_Hour | Clock: hour | Hour. Set the six clock bytes together, with one 0x10 write. | HMI trace |
| HR 14 b0-7 | Time_Minute | Clock: minute | Minute. Set the six clock bytes together, with one 0x10 write. | HMI trace |
| HR 14 b8-15 | Time_Second | Clock: second | Second. Set the six clock bytes together, with one 0x10 write. | HMI trace |
| HR 15 | Com Addr | Modbus address | The unit's own Modbus address. After a write it answers at the new one. **12000XP:** A 0 becomes 1 at boot. | HMI trace |
| HR 16 | Language | Display language | Language of the display, by the Modbus PDF. Nothing that was traced reads it, and the names of the codes are unproven. 0 = English; 1 = German. **12000XP:** Refuses every write, and nothing reads it. **18kPV:** Stored, but nothing uses it. **6000XP:** Refuses every write, and nothing reads it. **XR 60:** Stored, but nothing uses it. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

<!-- End of the generated part. -->

## Behavior

### HR 12-14 — real-time clock

- **Same byte layout on every model:** HR 12 = year (low) / month (high), HR 13 = day / hour, HR 14 = minute / second.
  The year is an offset from 2000 (`0x14` = 2020).
- **It is a live clock, not a stored setting.** Set all six bytes together with one `0x10` write. The 12000XP also takes
  `0x06`.
- **The earliest year accepted differs:** 2019 on the 18kPV, 2020 on the 6000XP, not traced on the 12000XP. The Modbus PDF
  says 2017.

### HR 15 — Com Addr (Modbus slave address)

- **Same meaning and encoding on every model:** one byte, 0-150, 151 and above refused.
- **A write moves the inverter to the new address.** After a successful write, the dongle has to use the new `addr` byte.
- **Don't write 0 on the 12000XP:** it is accepted, but the next boot turns it into 1. So 1-150 is the range that holds.
- **Only the 18kPV shows it** (LCD `MODBUS addr`).
- It isn't the DIP-switch "address" in the manuals, which is the parallel address.

### HR 16 — Language

- **Stored and served on every model, but no traced panel reads it.** On the 12000XP it has no visible effect, and no panel
  item sets it on any model.
- **The value names are unproven.** The Modbus PDF says 0 English, 1 German, yet the 12000XP default is 1 on an
  English-only panel.
- **Writes differ:** the 18kPV takes 0-1, the 6000XP refuses every write, and the 12000XP's boot check keeps 0-5.

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 12 b0-7 | Time_Year | year | 1 | 0 | yes | very high | Modbus 20-255; PDF 17-255; EG4 Connect 17-255 (20) |
| HR 12 b8-15 | Time_Month | month | 1 | 0 | yes | very high | Modbus 1-12; PDF 1-12; EG4 Connect 1-12 (1) |
| HR 13 b0-7 | Time_Date | day | 1 | 0 | yes | very high | Modbus 1-31; PDF 1-31; EG4 Connect 1-31 |
| HR 13 b8-15 | Time_Hour | h | 1 | 0 | yes | very high | Modbus 0-23; PDF 0-23; EG4 Connect 0-23 |
| HR 14 b0-7 | Time_Minute | min | 1 | 0 | yes | very high | Modbus 0-59; PDF 0-59; EG4 Connect 0-59 |
| HR 14 b8-15 | Time_Second | s | 1 | 0 | yes | very high | Modbus 0-59; PDF 0-59 |
| HR 15 | Com Addr | — | 1 | 0 | no | medium | Modbus 0-150; kept at boot 1-150 (1) |
| HR 16 | Language | enum | 1 | 0 | no | n/a (unused) | read-only; kept at boot 0-5 (1) |

<!-- End of the generated part. -->

### HR 12-14 — real-time clock

> Firmware: `ceaa-07xx`.

The ranges are the Modbus PDF's (p.14); the write-side check isn't traced. The defaults are the boot value HR 12 = `0x0114`
(January 2020).

- **Served from:** the RTC bytes `0x2000d850`..`0x2000d855` = second, minute, hour, day, month, year.
- **Shown as:** `Set Time:`, Settings › Common p2/2, `YYYY-MM-DD hh:mm:ss`. The 2-digit year prints as `20YY`, and the
  display doesn't clamp (seeded month 18 / day 45 print verbatim).

#### Writes and side-effects

- **Function codes:** `0x06` or `0x10`. This is one of only two blocks writable with `0x10`, the other being the SN
  ([HR 2-6](identity.md)).
- **The ARM owns the clock and streams it to the DSP.** The DSP has no power-off RTC, so the ARM re-provisions it each boot
  and pushes the time on the internal DSP link as a dedicated frame (`0xA5 0xA5` preamble + y/m/d h:m:s, builder `sub_08021df8`):
  [`docs/08`](../../../08-arm-dsp-config-protocol.md), [`docs/09`](../../../09-dsp-persistence-and-clock.md),
  [`docs/wiring/ARM-USART3`](../../ARM-USART3-DSP/README.md).
- **It drives the time-window settings:** AC charge, charge priority and forced discharge
  ([`schedules`](schedules.md)), AC First ([`ac-first`](ac-first.md)) and
  OptimalChg ([`ac-charge`](ac-charge.md)).

#### Why these ratings

| field | basis |
|---|---|
| all six bytes | **very high, name and byte layout:** HMI `Set Time:` + 12000XP manual p.53 (Fig 14.18, `Set Time` [year–month–day] [hour:minute:second], 4-digit year in the example) and its Monitor Center chapter p.66 (`Time`) + Modbus PDF p.14, whose layout the getter matches |
| ranges | **low:** Modbus PDF only |

### HR 15 — Com Addr (Modbus slave address)

- **Served from:** byte `0x2000c85c`, raw, the first byte of the slot-0 settings record.
- **Shown as:** nothing. No HMI function touches `0x2000c85c`.

#### Writes and side-effects (HR 15)

- **Changes the ARM's own Modbus slave address on the dongle bus**, the `addr` byte the dongle must use to reach this
  inverter. After a successful write the inverter answers on the new address.
- 0-150 accepted; 151 gets exception 3 (black-box, T04). Persisted to config flash.
- **Boot:** a stored 0 or 0xFF becomes 1.

**Timing (OSS decision, T12).** Ours applies the new address **after the write's own reply has gone out on the old
address**, then adopts it for the next request, with no reboot. If the slave switched mid-transaction, its own ACK would
leave on the new address and the requester, still on the old one, would never see it. So the change is deferred by one
transaction (`g_pending_com_addr`, applied in the main loop after `mb_port_poll`). On boot the stored value (1..150) is
loaded as the live address. The factory's exact apply-moment is not observable in this harness: the factory answers on
USART3 (`ModbusDsp`) while its **dongle UART5** slave task is not scheduled by the sim. That needs a separate
factory-dongle harness, not the T02 USART2 work (which is done). "Immediate, after the reply" is our contract.
See [`docs/31`](../../../31-factory-quirks.md) "OSS behaviour decisions".

#### Why these ratings (HR 15)

| field | basis |
|---|---|
| HR 15 | **medium:** firmware trace + black-box + Modbus PDF p.14. No HMI field, and the 12000XP manual is silent (its §9 DIP-switch "address" is the parallel address, a different setting). **Name alone: low** (Modbus PDF only). **Range: medium** (firmware, black-box and Modbus PDF). **Default: medium** (firmware: `sub_0801319a` stores 1) |

### HR 16 — Language

- **Served from:** byte `0x2000c86b`, raw.
- **Shown as:** nothing. No 12000XP screen has a Language item.
- **Writes and side-effects:** persisted to config flash, with no inter-processor effect. By name it is the
  front-panel display's string set ([`docs/wiring/ARM-LCD`](../../ARM-LCD-panel.md)), but no HMI code reads it
  ([trace](#trace-evidence-12000xp-hr-16)).
- **Boot check:** a stored value of 6 or more becomes 1, so 0-5 survive.

#### Why these ratings (HR 16)

| field | basis |
|---|---|
| HR 16 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): every write is refused, and only the defaults and the range check read it ([docs/76](../../../76-raising-confidence.md)) |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 12 b0-7 | Time_Year | year | 1 | 0 | yes | very high | Modbus 19-255; EG4 Connect 17-255 |
| HR 12 b8-15 | Time_Month | month | 1 | 0 | yes | very high | Modbus 1-12; EG4 Connect 1-12 |
| HR 13 b0-7 | Time_Date | day | 1 | 0 | yes | very high | Modbus 1-31; EG4 Connect 1-31 |
| HR 13 b8-15 | Time_Hour | h | 1 | 0 | yes | very high | Modbus 0-23; EG4 Connect 0-23 |
| HR 14 b0-7 | Time_Minute | min | 1 | 0 | yes | very high | Modbus 0-59; EG4 Connect 0-59 |
| HR 14 b8-15 | Time_Second | s | 1 | 0 | yes | very high | Modbus 0-59 |
| HR 15 | Com Addr | — | 1 | 0 | yes | very high | Modbus 0-150 (1) |
| HR 16 | Language | enum | 1 | 0 | no | n/a (unused) | Modbus 0-1 (1) |

<!-- End of the generated part. -->

### HR 12-14 — real-time clock

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 12 15` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

#### Where each register lives (18kPV)

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 12 | lo year `0x20009689`, hi month `0x20009688` | `5100` = 2000 + year (word); `5101` hi = month | Device info (p24, p32) `Time` row: year 4.0, then month 2.0 |
| HR 13 | lo day `0x20009687`, hi hour `0x20009686` | `5101` lo = day; `5102` hi = hour | `Time`: day 2.0, hour 2.0 |
| HR 14 | lo minute `0x20009685`, hi second `0x20009684` | `5102` lo = minute; `5103` hi = second (`5103` lo is HR 15) | `Time`: minute 2.0, second 2.0 |

- **Served from the ARM's RTC copy** at `0x20009684` (byte [5] = year … [0] = second), the same layout the fault and alarm
  records stamp ([`docs/49`](../../../49-18kpv-dwin-hmi.md)).
- **The LCD's `Time` row is six entry fields**, labelled `yyyy-mm-dd hr:min:sec` on the page image. They read and write the
  same RAM ([trace](#trace-evidence-18kpv)).
- **The status-bar clock is separate:** the DWIN `rtc` variable, VP `0000`, is the LCD module's own clock.
- **Writes:** valid writes don't change the settings struct, so they go to the clock path. Out-of-range bytes are refused
  one by one: year < 19, month outside 1-12, day outside 1-31, hour > 23, minute or second > 59.

#### Why these ratings (18kPV)

| field | basis |
|---|---|
| all six bytes | **very high, name and encoding:** LCD Device info › `Time` + 18kPV manual p.52 (*Device Info.*: `Time`, entered as 4-digit year, then 2-digit month, day, hour, minute, second, 24-hour; its figure matches LCD p24) + Modbus PDF's `Time_*` byte layout |
| ranges | firmware only: the manual gives none |

### HR 15 — Com Addr (Modbus slave address)

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 15 16` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** byte `0x200088fa`; VP `5103` low byte.
- **Shown as:** `MODBUS addr`, u8 3.0 entry field, Advanced settings (p19, p54); also shown on p27, p46, p55. The LCD edits
  the same setting (touch entry on VP 5103).
- **Writes:** 0-150 accepted, 151 and above refused.

#### Why these ratings (18kPV, HR 15)

| field | basis |
|---|---|
| HR 15 | **very high:** LCD Advanced › `MODBUS addr` (editable) + 18kPV manual + Modbus PDF `Com Addr`. The manual's Advanced-settings figure on p.50 is LCD p19 (`PV input`, `MODBUS addr`, `Vpv start (V)`, `Meter or CT`, …) and shows the entry box; its text doesn't describe it. **The 0-150 range rests on firmware + Modbus PDF:** the manual gives none. The manual's DIP-switch "address" on p.29 is the parallel/terminal setting, not this |

### HR 16 — Language

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 16 17` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

- **Served from:** byte `0x200088fb`.
- **Shown as:** nothing. No VP carries it (`dwin_vp_trace.py --settings` lists no reader of `0x200088fb`), and the DWIN pages
  appear to change language locally.
- **Writes:** 0 and 1 accepted, 2 and above refused.

#### Why these ratings (18kPV, HR 16)

| field | basis |
|---|---|
| HR 16 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): no DSP variable changes with it, and only the getter reads it ([docs/76](../../../76-raising-confidence.md)) |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 12 b0-7 | Time_Year | year | 1 | 0 | yes | very high | Modbus 20-255; EG4 Connect 17-255 (20) |
| HR 12 b8-15 | Time_Month | month | 1 | 0 | yes | very high | Modbus 1-12; EG4 Connect 1-12 (1) |
| HR 13 b0-7 | Time_Date | day | 1 | 0 | yes | very high | Modbus 1-31; EG4 Connect 1-31 (1) |
| HR 13 b8-15 | Time_Hour | h | 1 | 0 | yes | very high | Modbus 0-23; EG4 Connect 0-23 (0) |
| HR 14 b0-7 | Time_Minute | min | 1 | 0 | yes | very high | Modbus 0-59; EG4 Connect 0-59 (0) |
| HR 14 b8-15 | Time_Second | s | 1 | 0 | yes | very high | Modbus 0-59 (0) |
| HR 15 | Com Addr | — | 1 | 0 | no | medium | Modbus 0-150 (1) |
| HR 16 | Language | enum | 1 | 0 | no | n/a (unused) | read-only (1) |

<!-- End of the generated part. -->

### HR 12-14 — real-time clock

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

#### Where each register lives (6000XP)

| reg | served from (low, high byte) | 6000XP manual v1.7.3 |
|---|---|---|
| HR 12 | `0x2000716d`, `0x2000716c` | p.39 setting 1 `Date & Time`; also p.37 area 1 |
| HR 13 | `0x2000716b`, `0x2000716a` | as HR 12 |
| HR 14 | `0x20007169`, `0x20007168` | as HR 12 |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 12 low | Time_Year | setting 01 (date view `20yymmdd`: seeding the low byte `0x2000716d` with 37 shows `2037…`) |
| HR 12 high | Time_Month | setting 01 (date view `20yymmdd`: seeding the high byte `0x2000716c` with 37 shows `20…37…`) |
| HR 13 low | Time_Date | setting 01 (date view `20yymmdd`: seeding the low byte `0x2000716b` with 12 shows day `12`) |
| HR 13 high | Time_Hour | setting 01 (time view `hhmm`: seeding the high byte `0x2000716a` with 37 shows `3700`) |
| HR 14 low | Time_Minute | setting 01 (time view `hhmm`: seeding the low byte `0x20007169` with 37 shows `0037`) |
| HR 14 high | Time_Second | home screen, area 1 information page (Up/Down) time `hhmmss`: seeding the high byte `0x20007168` with 49 shows `000049` |

**Writes** (`tools/write6k.py`, the other byte of the word at its boot value): year 20-255 (from 2020), month 1-12, day
1-31, hour 0-23, minute and second 0-59.

#### Why these ratings (6000XP)

| field | basis |
|---|---|
| all six bytes | **very high:** LCD trace (setting 01; the second on the area 1 information page) + 6000XP manual p.39 (setting 1 `Date & Time`), p.37 (area 1) + Modbus PDF |

### HR 15 — Com Addr (Modbus slave address)

- **Served from:** byte `0x200063ac`, raw.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`).
- **Writes** (`tools/write6k.py`): 0-150.

#### Why these ratings (6000XP, HR 15)

| field | basis |
|---|---|
| HR 15 | **medium:** firmware bounds (0-150, a slave-address window) + Modbus PDF; the 6000XP manual is silent |

### HR 16 — Language

- **Served from:** byte `0x200063bb`, raw.
- **Shown as:** nothing on the emulated segment LCD (`tools/seg6k.py`).
- **Writes** (`tools/write6k.py`): every value is refused with exception 2 (illegal address: not writable).

#### Why these ratings (6000XP, HR 16)

| field | basis |
|---|---|
| HR 16 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): every write is refused, and only the defaults and the range check read it ([docs/76](../../../76-raising-confidence.md)) |

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 12 b0-7 | Time_Year | year | 1 | 0 | no | high | Modbus 19-255; EG4 Connect 17-255 (17) |
| HR 12 b8-15 | Time_Month | month | 1 | 0 | no | high | Modbus 1-12; EG4 Connect 1-12 (1) |
| HR 13 b0-7 | Time_Date | day | 1 | 0 | no | high | Modbus 1-31; EG4 Connect 1-31 (1) |
| HR 13 b8-15 | Time_Hour | h | 1 | 0 | no | high | Modbus 0-23; EG4 Connect 0-23 (0) |
| HR 14 b0-7 | Time_Minute | min | 1 | 0 | no | high | Modbus 0-59; EG4 Connect 0-59 (0) |
| HR 14 b8-15 | Time_Second | s | 1 | 0 | no | medium | Modbus 0-59 (0) |
| HR 15 | Com Addr | — | 1 | 0 | no | medium | Modbus 0-150 (1) |
| HR 16 | Language | enum | 1 | 0 | no | n/a (unused) | Modbus 0-1 (1) |

<!-- End of the generated part. -->

### HR 12-14 — real-time clock

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

#### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 12 | `0x2000e66d` u8, `0x2000e66c` u8 |
| HR 13 | `0x2000e66b` u8, `0x2000e66a` u8 |
| HR 14 | `0x2000e669` u8, `0x2000e668` u8 |

#### Why these ratings (XR 60)

| field | basis |
|---|---|
| HR 12, HR 13, HR 14 low | **high:** EG4 Connect (XR 60) has "Inverter Time" here, packed the same way. Also the write limits are those of a clock (month 1-12, day 1-31, hour 0-23, minute 0-59), and the time windows are checked against its hour and minute |
| HR 14 high | **medium:** the write limits are those of a second (0-59). EG4 Connect has no seconds |

### HR 15 — Com Addr (Modbus slave address)

#### Where each register lives (XR 60, HR 15)

| reg | served from |
|---|---|
| HR 15 | `0x2000d57e` u8 |

#### Why these ratings (XR 60, HR 15)

| field | basis |
|---|---|
| HR 15 | **medium:** black-box: the firmware answers this address and broadcast 0 only |

### HR 16 — Language

#### Where each register lives (XR 60, HR 16)

| reg | served from |
|---|---|
| HR 16 | `0x2000d57f` u8 |

#### Why these ratings (XR 60, HR 16)

| field | basis |
|---|---|
| HR 16 | **n/a (unused)** by the [never-used rule](../provenance.md#never-used-fields-owner-decision-2026-12): only the settings code reads it, and it is in no DSP frame ([docs/76](../../../76-raising-confidence.md)) |

## GridBOSS

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 12 b0-7 | Time_Year | year | 1 | 0 | no | high | Modbus 19-255 (17) |
| HR 12 b8-15 | Time_Month | month | 1 | 0 | no | high | Modbus 1-12 (1) |
| HR 13 b0-7 | Time_Date | day | 1 | 0 | no | high | Modbus 1-31 (1) |
| HR 13 b8-15 | Time_Hour | h | 1 | 0 | no | high | Modbus 0-23 (0) |
| HR 14 b0-7 | Time_Minute | min | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 14 b8-15 | Time_Second | s | 1 | 0 | no | high | Modbus 0-59 (0) |
| HR 15 | Com Addr | — | 1 | 0 | no | medium | Modbus 0-150 (1) |
| HR 16 | Language | — | — | — | no | n/a (inherited) | Modbus 0-1 (1) |

<!-- End of the generated part. -->

### HR 12-14 — real-time clock

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis, plus readings from other owners' units where a basis says so ([live-report rule](../provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)). Addresses are IAAB-16's.

- **Same byte layout as the inverters.** Each register is checked and written on its own; func `0x06` works.
- **The year must be 19 or more (2019).** A month or day of 0 is refused.
- A write sets a flag that makes the clock task (`0x08032BC4`) copy the time to the clock chip.
- This clock runs the smart-port windows, the midnight reset of today's energy, and the hourly energy save.

#### Why these ratings (GridBOSS)

| field | basis |
|---|---|
| all six | **high:** limits and readback were run on both images, and the smart-port windows follow these bytes minute by minute. On a real IAAB-1600 the three words followed the time of day, and HR 12 matched the year and month on the site ([pylxpweb live report](https://github.com/joyfulhouse/pylxpweb/blob/f634bdfde672148efedb9ddfd77592e66db04430/docs/registers/live/REPORT.md); [live-report rule](../provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)). The manual (PDF p.53) mentions a time setting without naming a register |

### HR 15 — Com Addr (Modbus slave address)

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

- **Same as the inverters.** Stored at `0x2000A3F6`; 151 and up are refused, and the change is saved.
- The frame dispatcher (`0x0800E5DC`) answers frames sent to this address or to 0.

#### Why these ratings (GridBOSS, HR 15)

| field | basis |
|---|---|
| Com Addr | **medium:** write limits run on both images, and the dispatcher compares the frame's address with this byte |

### HR 16 — Language

- **Stored and saved, and nothing found that reads it.** The GridBOSS has no screen. Leave it out of a config.

#### Why these ratings (GridBOSS, HR 16)

| field | basis |
|---|---|
| Language | **n/a (inherited):** no code reads it, in either image ([how this was checked](../../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)) |

## Evidence

### HR 12-14 — real-time clock

#### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 12-14 Time (all six bytes) | Modbus PDF p.14 | `Time_Year`, `Time_Month`, `Time_Date`, `Time_Hour`, `Time_Minute`, `Time_Second` | year 17-255, month 1-12, day 1-31, hour 0-23, minute and second 0-59 |
|  | 12000XP HMI | `Set Time:` Settings › Common p2/2 | `YYYY-MM-DD hh:mm:ss` |
|  | 12000XP manual p.37, p.53 (Fig 14.18) | `Set Time` | set or check the date and time; once online, the time follows the time zone set in Monitor Center |
|  | 18kPV LCD | `Time` Device info (p24, p32) | six entry fields, `yyyy-mm-dd hr:min:sec` |
|  | 18kPV manual p.52; LCD Menu Map p.19 | `Time` | four-digit year, then two-digit month, day, hour, minute, second (24 h) |
|  | 6000XP LCD | setting 01 (`20yymmdd`, `hhmm`); area 1 time page (`hhmmss`) | date and time views |
|  | 6000XP manual p.39 setting 1 | `Date & Time` | the local date and time |
|  | Lux SNA-US 12K manual p.32 (12000XP); Lux SNA-US 6000 manual p.27 (6000XP) | Common page 2; `Date & time` | year/month/day and hour/minute/second settings |
|  | Monitor Center Overview p.19; 12000XP manual §16.1 p.66; 18kPV manual v2.4.2 p.46; 6000XP manual v1.6.3 p.27 | `Time` | set the inverter's date and time, typed as `YYYY-MM-DD HH:MM:SS` |

| field | our description vs the Monitor Center |
|---|---|
| HR 12 low Time_Year | adds: the byte layout and year offset |
| HR 12 high Time_Month | adds: the byte layout |
| HR 13 low Time_Date | adds: the byte layout |
| HR 13 high Time_Hour | adds: the byte layout |
| HR 14 low Time_Minute | adds: the byte layout |
| HR 14 high Time_Second | adds: the byte layout and write rule |

#### Trace evidence (12000XP)

- **Modbus end:** holding getter `sub_0801d48c` case 12 = `d854<<8 | d855`, case 13 = `d852<<8 | d853`, case 14 = `d850<<8 | d851` (byte reads off the RTC struct at `0x2000d850`). Boot value HR 12 = `0x0114` (Jan 2020).
- **HMI end:** Common p2 `Set Time:` row reads the same six bytes.
- **Render check:** seeded `0x2000d850..55 = 07 1a 0d 2d 12 0c` → `Set Time: 2012-18-45 13:26:11` (seconds ticked 7→11 during the render), proving year=`d855`, month=`d854`, day=`d853`, hour=`d852`, minute=`d851`, second=`d850`.

#### Trace evidence (18kPV)

- **Read path:** the settings filler `sub_08035600` copies the RTC bytes into VPs `5100`-`5103`
  (`tools/dwin_vp_trace.py --settings 5100 5101 5102 5103`). `trace18k.py` misses the link, because each register's two bytes
  land in two different VPs and the year gets +2000 (reported as a tool gap).
- **Seed check (read path):** RTC `2025-11-23 14:35:42` → HR 12 = `0x0b19`, HR 13 = `0x0e17`, HR 14 = `0x2a23`; VP `5100` = 2025, `5101` = 11 / 23, `5102` = 14 / 35, `5103` hi = 42.
- **Seed check (write path):** uploading `5100`-`5103` = 2031, 07/09, 21/48, 59 and then the row's `Set` key (VP `517F` bit 0, mode `0x10`) makes the apply `sub_08038018` store the RTC bytes `59 48 21 9 7 31`, and HR 12-14 then read `0x071f 0x1509 0x3b30`. So the LCD's `Time` setting writes the same RAM HR 12-14 serve.

#### Names and terminology

- Modbus PDF `Time_Date` = day of month (12000XP and 18kPV manuals: "day"). The Modbus PDF's English glosses for these rows are machine-translated; use the field names.
- The 12000XP manual says the time zone is set in Monitor Center, not on the LCD; no time-zone register is involved here.

### HR 15 — Com Addr (Modbus slave address)

#### Labels by source (HR 15)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 15 Com Addr | Modbus PDF p.14 | `Com Addr` | communication address (glossed "mailing address"), 0-150 |
|  | 18kPV LCD | `MODBUS addr` Advanced (p19, p54; shown on p27, p46, p55) | editable whole number |
|  | 18kPV manual p.50 (Advanced figure); LCD Menu Map p.19 | `MODBUS addr`; `MODBUS Addr.` | the address of the Modbus link |
|  | 18kPV manual v2.4.2 p.46 (Installer Settings, a Monitor Center chapter) | `MODBUS Addr` | the RS-485 address; each inverter sharing a bus needs its own; 0-150 |
|  | others | — | silent (no 12000XP or 6000XP screen or manual entry; the DIP-switch address in the manuals is the parallel address) |

| field | our description vs the Monitor Center |
|---|---|
| HR 15 Com Addr | adds: the default and the 0 → 1 boot rule |

#### Trace evidence (12000XP, HR 15)

- **Modbus end:** holding getter case 15 reads the byte `0x2000c85c` (raw).
- **Firmware:** defaults `sub_0801319a` sets 1; boot sanitiser `sub_08013808` replaces 0 or 0xFF with 1.
- **HMI end:** none. Only the defaults routine, the sanitiser, the Modbus getter, the write handler `sub_0801f596` and one other function (`sub_0801a448`, role not traced) reference it.

### HR 16 — Language

#### Labels by source (HR 16)

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 16 Language | Modbus PDF p.14 | `Language` | 0 English, 1 German; range 0-1 |
|  | others | — | silent (no panel item or manual entry on any model; the web pages' own language switch in the 6000XP manuals is not this) |

The Monitor Center is silent on: HR 16 Language.

#### Trace evidence (12000XP, HR 16)

- **Modbus end:** holding getter case 16 reads the byte `0x2000c86b` (raw).
- **Firmware:** only three functions touch it: defaults `sub_0801319a` (stores **1**), boot sanitiser `sub_08013808` (≥ 6 → 1) and the Modbus getter (the write path stores it by indexed addressing, which the xref tool does not resolve). No HMI reader.
- **HMI end:** the option tables (e.g. `PV Input Mode`, `Normal/Standby`) are indexed `table + lang*8` with `lang = byte 0x200006e4`; both entries point at the same English strings. `tools/ramxref.py` finds no constant-base writer of `0x200006e4` at all, so no copy from `0x2000c86b`.

#### Names and terminology (HR 16)

- The 12000XP firmware keeps values up to 5, wider than the Modbus PDF's 0-1. This is firmware against the Modbus PDF, with no HMI or manual signal either way, so it isn't rated a conflict.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

### HR 12-14 — real-time clock

- **HR 12-14 (Time):** set/read-back over the dongle — [`test_arm_sim.py`](../../../../tests/test_arm_sim.py) `test_modbus_time_set_reads_back`.
- **Live-clock contract:** [`arm_sim_contract.py`](../../../../tests/arm_sim_contract.py) `check_live_clock` proves the read is a live RTC read, not an echo — run against both images as `test_rtc_is_live_clock` in the self/factory runners.
- **Calendar carry/leap logic:** [`test_rtc.c`](../../../../tests/test_rtc.c) + the shared `RTC_WALK` vectors (`test_rtc_calendar_walks_forward`).
- **Timestamp into DSP header:** [`test_dsp_config.c`](../../../../tests/test_dsp_config.c).

### HR 15 — Com Addr (Modbus slave address)

- **HR 15 (Com Addr):** write-single path — [`test_modbus.c`](../../../../tests/test_modbus.c) writes `HR_COM_ADDR` and checks the echo.
- **Write validation (T04):** [`test_settings_validate.py`](../../../../tests/test_settings_validate.py) / [`settings_contract.py`](../../../../tests/settings_contract.py) — in-range `10` accepted, `151` (> max 150) rejected with Modbus exception 3; host [`test_settings_validate.c`](../../../../tests/test_settings_validate.c).
- **Live address change (T12):** [`test_arm_sim_self_only.py`](../../../../tests/test_arm_sim_self_only.py) `test_comaddr_changes_slave_address_live` — a write of `7` sent to address 1 is ACKed on 1, after which the slave answers on 7 and is silent on 1 (no reboot).
- **Flash persistence (T03):** HR 15 is pinned in the shared `SETTINGS_MAP` ([`settings_persist_contract.py`](../../../../tests/settings_persist_contract.py)) and round-trips **cross-image** (ours writes the factory on-flash byte layout; the factory writes and ours reads it back) in [`test_persist_crossimage.py`](../../../../tests/test_persist_crossimage.py) (`test_ours_writes_the_factory_byte_layout_full` / `test_factory_persists_ours_reads_by_class`), plus single-image cold-boot via `test_settings_persist_across_cold_boot` ([`test_arm_sim.py`](../../../../tests/test_arm_sim.py)).

### HR 16 — Language

_No automated test exercises this register yet — a focused test is welcome._

## History

- 2026-12, [EG4 Connect rule](../provenance.md#eg4-connect-app-owner-decision-2026-12): the XR 60's clock went from medium to high, except the seconds.

### HR 12-14 — real-time clock

- 18kPV: a note here said no LCD variable carries the ARM time. That was wrong: Device info `Time` does.
- 2026-12, GridBOSS: medium to high on another owner's live readings.

### HR 15 — Com Addr (Modbus slave address)

- 18kPV: LCD p19 was called the Basic page. Its tab bar highlights *Advanced*.

### HR 16 — Language

No corrections recorded.

- 2026-12: on the GridBOSS, — became n/a (inherited).
