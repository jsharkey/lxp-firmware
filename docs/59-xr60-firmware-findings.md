# 59 — XR 60 (`FCAA`) firmware findings

What the XR 60's own ARM firmware shows about its Modbus registers, without a unit, a capture or an LCD.
[docs/58](58-xr60-modbus-feasibility.md) found the Modbus server and compared the register map with the 18kPV. This note
is the follow-up on the XR 60 alone. Ratings and per-field detail live in the `## XR 60` section of each
[per-register file](wiring/ARM-UART5-dongle/registers.md), which is authoritative for register facts; the rating rules are in
[provenance.md](wiring/ARM-UART5-dongle/provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home).

**Everything here is emulated.** ✅ = shown by running the firmware, 📖 = read from the code only, ❓ = inferred.

## The firmware files

Release `FCAA-0709`, the newest pair on EG4's update server on 2026-12-19. They stay in the private `lxp-factory/xr60/`,
packed as downloaded and unpacked, with checksums and the manual.

| file | role | load range |
|---|---|---|
| `FCAA-07xx_M3_App_20260713` | ARM app (flat md5 `e21bec8080e6ba19fc9b4db569d21e96`) | `0x0800c800`-`0x0807f800` |
| `FCAA-xx09_DSP_260715` | C28x DSP | words `0x80000`-`0xc0000` |

- ✅ **`_ENC` files are compressed, not encrypted:** 4 KB blocks of an LZF/FastLZ-style scheme. `unpack_enc.py` in
  `lxp-factory` unpacks them. It was checked on `FAAB-27`, which EG4 ships both ways.
- ❓ A 96-byte block after the payload is probably a signature.
- Only the ARM image is analysed here. The DSP image is in [docs/60](60-xr60-dsp-and-per-pack.md).

## Operating states and energy

✅ The integrator `0x08067d6c` runs every 0.5 s (120 MHz core, 1 ms tick, 20 ms loop, every 25th pass) and adds 0.1 kWh after
7,200,000 units. That fixes the power words at **0.1 W** and the counters at **0.1 kWh**.

| power word | counters (today, total) | counts in IR 0 states |
|---|---|---|
| `0x2000e82c`, `e830`, `e834` PV 1-3 | IR 28-30, 40-45 | `04 08 0c 14 28 80 88 c0` |
| `0x2000e7f0` inverter output | IR 31, 46 | `04 0c 10 14` |
| `0x2000e7f4` AC charge | IR 32, 48 | `20 28` |
| `0x2000e838` battery charge | IR 33, 50 | `08 0c 20 28 60 88` |
| `0x2000e83c` battery discharge | IR 34, 52 | `10 14 40 c0` |
| `0x2000e800` EPS | IR 35, 54 and IR 133-138 | `40 80 88 c0` |
| `0x2000e840`, `e844` export, import | IR 36/56, 37/58 | all |
| `0x2000e818`, `e81c` generator | IR 124, 125 | all, while the generator flag is set |
| `0x2000e828` | IR 171, 172 | all |

- **The states decode themselves.** The states in which each counter runs match the Modbus PDF's IR 0 codes.
- ✅ **IR 133-138 are not per-leg.** Seeding only one leg's power still moves both legs' counters by the EPS total.
- **Export and import** are told apart by the Modbus PDF's names only.

✅ **Displayed power is adjusted.** `0x0806b47c` copies these words to IR 7-11, 16, 17, 24 and 25, but only passes them through
when the flows add up to within a few per cent. Otherwise it rescales PV power, or shows an estimate for IR 10, 16 and 24.
Example: 4000 W of discharge with 1000 W of inverter output shows IR 16 = 3600.

✅ **IR 139 is a reactive power,** √(S² − P²): 4000 W with 5000 VA gives 3000.

## DSP telemetry

✅ `0x080197b0` parses frames by their first byte (the tag). Offsets are from the tag; words are big-endian unless marked LE.

| tag | registers (offset) |
|---|---|
| 0 | IR 1 (1), 2 (7), 3 (18), 175 (24); PV 1/2 power u32 (3, 9) |
| 1 | IR 38 (1), 39 (3), 107 (5), 15 and 23 (15), 122 (18), 120 (20), 140 (22), 141 (24) |
| 2 | IR 12 (1), 18 (3), 121 (13), 123 (u32 at 23, ÷ 10) |
| 3 | IR 20 (1), 129 and 130 (u32 at 7 and 11, ÷ 10), 127 (19), 128 (21), 19 (23) |
| 4 | IR 64-66 (signed, ÷ 10), 108 (7) |
| 5 | IR 14 (3), 67 (5), 21 (10), 22 (12), 151 (byte 14), 148 (LE, 16), 146 (18) |
| 6 | IR 142, 143, 144 (LE, 1, 3, 5), 13 (LE, 15) |
| 7 | IR 147 |

This shows where a value enters, not what it measures. IR 15 and IR 23 are the same telemetry word, so the EPS frequency
is not a separate measurement here.

## Battery

✅ The dispatcher `0x08034cf8` picks a CAN parser from HR 0 bits 10-14:

| HR 0 b10-14 | parser |
|---|---|
| 0, 1, 3, 5, 6, 18, 19 | `0x08032844` |
| 2, 8 | `0x0803228a` |
| 14 | `0x08033880` (nothing matched in the probe) |
| 17 | `0x08034a2c` (nothing matched in the probe) |
| 21 | `0x080340d4` |

| register | from (little-endian) |
|---|---|
| IR 83, 81, 82 | `0x351` words 0, 2, 4, unchanged |
| IR 84 | `0x351` word 6 (selectors 0 and 21 only) |
| IR 5 | `0x355` SOC (low byte) and SOH (high byte) |
| IR 4 | `0x356` word 0 + 5, with the word in **0.1 V**: 100.0 V reads 100.5 V. (This line used to say (value + 50) ÷ 10 with 0.01 V. That is only the last step: the App first multiplies the word by 10, at `0x080325ec`. Emulated through the whole chain, [quirks](31-factory-quirks.md).) |
| IR 98 | `0x356` word 2, unchanged |
| IR 99, 100, 96 | `0x359` bytes 0-1, 2-3, 4 |
| IR 90-94 | `0x35c` byte 0, then `0x359` bytes 0-3 (selectors 0, 2); other bytes on 21 |
| IR 101-104 | selector 0: `0x355` / `0x356`; selector 2: `0x373`, kelvin turned into 0.1 °C |
| IR 97, 106 | capacity and cycle words; the frame differs by selector |

- **Units** come from the common low-voltage battery protocol those frame numbers belong to (❓ the XR 60's own battery may
  use another). An RS-485 battery driver also exists (📖 `0x0802481c`, 107.1 V charge, 81.0 V cut-off).
- ✅ **IR 62 bit 0** clears whenever a valid battery frame arrives.

## What the settings do

✅ From `tools/xr60_trace.py settings`: real Modbus writes, then the routine that uses them.

| setting | behaviour |
|---|---|
| HR 68-73, 76-81, 84-89 | three windows each for AC charge, PV first and forced discharge. Low byte hour, high byte minute; the start minute is inside, the end minute is not |
| HR 21 b7, b11 | gate the AC-charge and PV-first windows |
| HR 75 | PV first stops at this SOC |
| HR 83 | forced discharge stops at this SOC and resumes 5 % higher |
| HR 179 b13, HR 215/216 | smart load: on at the start SOC, off at the end SOC |
| HR 217 | PV power the smart load also needs, **0.1 kW** (12 means 1200 W) |
| HR 179 b15 | keeps the smart load on whatever the SOC, unless the generator is the source |
| HR 179 b11, HR 220/221 | AC couple: on at or below the start SOC, off at the end SOC |
| HR 179 b9, b10 | use battery voltage instead of SOC: b9 for AC charge and PV first (📖), b10 for forced discharge (📖), smart load and AC couple |
| HR 213/214, 222/223 | the voltage versions of the smart-load and AC-couple points, 0.1 V |
| HR 194-197 | generator charge start/end voltage and SOC (📖) |
| HR 11 bit 1 | loads the factory defaults at once |

**Limits and defaults** are in the per-register files. The battery settings sit at 75-118 V. HR 180 accepts writes but always
reads 0; HR 2-10 accept writes and store nothing over the dongle.

## Registers that mean something else here

Compared with what the per-register files say for another model:

| register | XR 60 | elsewhere |
|---|---|---|
| IR 13 | no-discharge and no-charge reasons ([docs/60](60-xr60-dsp-and-per-pack.md)) | generator voltage (12000XP, 6000XP) |
| IR 90-94 | battery CAN status bytes | safety-CPU words (12000XP); not served (18kPV) |
| IR 123-126 | generator power and energy | uptime, status and flag words (12000XP) |
| IR 126 b8 | part of the energy total | AC First window active (12000XP, 6000XP) |
| IR 133-138 | EPS total, twice | named per-leg |
| HR 254 | limits 20-100, default 20, so perhaps a percentage | recovery threshold voltage, 0.1 V |

## Not found

[docs/60](60-xr60-dsp-and-per-pack.md) has since answered most of the first version of this list: the fault bits, IR 13, 14, 22, 67, 142-145 and
175, the table behind IR 5000-5126, and the scales of HR 66, 74, 82, 101-103, 176 and 177. [docs/61](61-xr60-dsp-emulator.md) added the DSP-side settings and the write order. Still open:

- What IR 21 and 174 hold, and HR 500-611 and 1000-1020.
- The scale of HR 198.
- Limits that depend on the power rating, which was 0 in the emulator, beyond the settings in docs/60.

A capture of the dongle traffic of a real XR 60, with the app's readings beside it, would settle most scales.

## Reproduce

Needs `reference/FCAA-07xx_M3_App_20260713.bin` ([how](../reference/README.md)).

    python3 tools/xr60_trace.py settings        # also: energy, power, dsp, can 0 2 8 21
    python3 tools/write6k.py 0 366 --xr60       # write limits and defaults
    LXP_FACTORY_IMAGE=reference/FCAA-07xx_M3_App_20260713.bin python3 tools/reg_ram_trace.py ir 0 256
