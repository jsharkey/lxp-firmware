# 58 — GridBOSS (IAAB): a first look at its Modbus registers against the 18kPV

**Question.** Is the EG4 GridBOSS worth adding as a fourth device, and how close are its registers to the ones
documented under [`wiring/ARM-UART5-dongle/`](wiring/ARM-UART5-dongle/registers.md)?

**Short answer.**

- ✅ **Good candidate.** The ARM images are unencrypted, share the 18kPV's App layout, and their register code runs in
  `tools/arm_sim.py` unchanged.
- ✅ **Holding registers 0-223 are the inverter's settings block.** 170 of the 200 registers that both images serve below
  HR 246 sit at the same offset in the settings struct.
- ✅ **Input registers 0-131 are a different map.** The numbers are the same, the quantities aren't.
- ✅ **HR 224-322 are smart-port settings**, and collide with what the inverters serve there. HR 2002-2100 serve the same
  settings at numbers that don't collide with any register we have documented.
- ⬜ No input register is traced to its source yet, and nothing here was checked on a real unit.

Everything below is static analysis or emulation. The images are private (`lxp-factory/gridboss/`); no address transfers
to another model.

## 1. Images

| | IAAB-16 (reference for this doc) | IAAB-13 |
|---|---|---|
| file | `IAAB-16xx_20250925_APP_preENC` | `IAAB-13xx_MIDBOX_M3_20250306_App` |
| EG4 record | 195 | 168 |
| md5 (flat .bin, `tools/hex2bin.py`) | `d6759cc603b2635b8b1edfe0e2419fe4` | `e00863f520926cb2fe567966a1d627a3` |
| App vectors, top | `0x0800C800`, `0x0803F800` | same |
| frame dispatcher | `0x0800E5DC` | `0x0800E840` |
| HR serializer | `0x0801EBD0` | `0x0801D128` |
| IR serializer | `0x08021CE0` | `0x080201BC` |
| func `0x06` write handler | `0x0800EDC0` | `0x0800EFFC` |
| serializer buffer | `0x20008AE8` | `0x200056B0` |
| exception flag | `0x2000B737` | `0x20008101` |
| settings struct (HR 0) | `0x2000A3E8` | `0x20006EB0` |

- The bootloader isn't in either file. The update server lists no DSP image for this device type (`POWER_HUB`).
- HR 7-8 read `IAAB`. HR 19 boots to 50.
- The vendor's changelog pairs IAAB-16 with inverter firmware FAAB-2525. It bases IAAB-16 on IAAB-13.

**The two versions agree.** Both serve the same 285 holding registers below 500 and the same 93 input registers below 500.
All 269 holding registers that live in the settings struct have the same offset in both. In the IR 500 block, IR 594, 596
and 600 are served by IAAB-13 only, and IR 555, 595 and 597 by IAAB-16 only.

## 2. Method

1. The handlers were found by structure: the function-code dispatch, then the callees that fill a byte buffer, as on the
   18kPV (`sub_0803ab14` / `sub_0803c170` in `FAAB-1Bxx_20240528_App`).
2. Each serializer was called in the emulator with every RAM read attributed to the register written next, the method of
   `tools/reg_ram_trace.py` (18kPV bank mode).
3. Holding registers were compared by offset from HR 0's address: `0x2000A3E8` here, `0x200088EC` on the 18kPV.
4. Func-06 writes of 27 values per register went through both images' write handlers.
5. Input scaling was read by seeding the source RAM with 1000, -1000 and 123456.

The scripts were throwaway and aren't in `tools/`. Extending `reg_ram_trace.py` and `write6k.py` to this image is the
first step of any follow-up.

## 3. Framing and read limits

The frame is the dongle's: the same functions (`0x03`, `0x04`, `0x06`, `0x10`), 10-byte SN and low-byte-first words. As on
the 18kPV, an SN-less high-byte-first form is also parsed.

| | IAAB-16 | 18kPV (`FAAB-1Bxx`) |
|---|---|---|
| func `0x03` count | 1-127 | 1-127 |
| func `0x04` count | 1-150 | 1-127 |
| func `0x04` range | start + count ≤ 600 | 0-499, 5000-5126 |
| func `0x03` range | 0-499, 2000-2499, 4097-4199, 4500-4999, with start + count < 5000 | 0-499, 5000-5039 |

- These are the handler's windows. The registers actually filled in are fewer (sections 4 and 5).
- The SN-less form of func `0x03` has only the 0-499 and 4500-4999 windows.
- Refusals are exception 3 in both read functions.

## 4. Holding registers

| HR | against the 18kPV |
|---|---|
| 0-223 | **Same block.** Every register served by both has the same struct offset, or for the 13 outside the struct (7, 8, 10, 12-14, 17, 18, 98, 104, 111, 114, 170) the same access shape. The exceptions are HR 19, 20 and 177 |
| 224-322 | **Different.** Smart-port settings (below) |
| 2000-2107 | 99 of the 108 serve the same RAM as a lower register (below). `FAAB-1Bxx` has no such block; newer FAAB images weren't checked |
| 4097-4137 | 41 words from struct offset `0x160` up. Not decoded |
| 4500 | one byte, `0x2000B77A`. Not decoded |

**The three exceptions below 224:**

| HR | here | 18kPV |
|---|---|---|
| 19 | device-type byte only | the device type combined with bits of HR 1 |
| 20 | byte at struct `+0x1B2`, accepts 0-255 | PV input mode at `+0x18`, accepts 0-7 |
| 177 | same offset, one byte, tested values accepted up to 255 | same offset, one word |

⚠️ **HR 20 must not be written with inverter code.** The community map (section 6) calls it the smart-port mode, two bits
per port, and the firmware confirms it. Authoritative:
[GB-HR020](wiring/ARM-UART5-dongle/GB-HR020-SmartPortMode.md).

**Not served here but served on the 18kPV:** HR 9, 137, 200. **Unserved on both** (12000XP/6000XP features): among others
HR 145-157 and 162-168.

**Write limits.** 179 of the 200 shared registers accepted the same subset of the 27 test values. Below HR 224 the ones
that differ are HR 20, 120, 177, 195, 197, 204, 221 and 223. HR 120 keeps the same offset but accepts only 0-255 values
here.

### Which shared settings does the GridBOSS use?

🚧 **A lead, not a result.** A static scan for loads from a literal struct address, outside the serializer and the write
handler, found a reader for 52 of the 173 in-struct registers in HR 0-223:

> 0, 1, 15, 19-21, 24, 29-53, 66, 74, 82, 103, 110, 112, 113, 120, 123, 158, 160, 177, 179, 194-198, 204, 205

It misses pointer and block-copy accesses, so "no reader found" doesn't prove a register unused. The same scan on the
18kPV finds readers for the charge/discharge schedule windows (HR 68-73, 76-81, 84-89), and here it finds none. That
suggests much of the block is inherited and inert. For HR 224-322 it finds a reader for every in-struct register but
HR 319.

### HR 224-322, the smart ports

Layout, scale and limits are from the firmware. **Names are the community map's parameter names, matched by order and
shape, not traced.** Registers run port 1 to port 4 unless noted.

| HR | layout | accepts | likely meaning |
|---|---|---|---|
| 224 | byte | 0-1 | enable flag |
| 226-227 | word | 30-600 | generator warm-up / cool-down time |
| 228 | word | only 10 of the test values | — |
| 230-233 | 2 bytes per port | — | smart load start/stop SOC |
| 234-241 | 2 words per port | 40.0-59.0 V (0.1 V) | smart load start/stop voltage |
| 242-245 | 2 bytes per port | — | AC couple start/end SOC |
| 246-253 | 2 words per port | 40.0-59.0 V | AC couple start/end voltage |
| 254-257 | byte | no upper check seen | smart load start PV power |
| 258-261 | 2 bytes per port | — | smart load `PS` start/end SOC (probably peak shaving) |
| 262-269 | 2 words per port | 40.0-59.0 V | smart load `PS` start/end voltage |
| 270-293 | hour low byte, minute high byte | 0-23, 0-59 | 4 ports × 3 windows × start/end |
| 294-317 | same | same | a second set of the same |
| 318, 320 | byte | 0-1 | flags |
| 321 | word | 50 and up (999 accepted, 1000 refused) | — |
| 229 | 2 bytes | — | port enables: smart load in bits 0-3, AC couple in bits 8-11 ([GB-HR020](wiring/ARM-UART5-dongle/GB-HR020-SmartPortMode.md#hr-229-as-far-as-hr-20-shows-it)) |
| 225, 319, 322 | — | — | not identified |

- The voltage limits were swept on HR 234, 247 and 262 and match the changelog's 40-59 V. The other half of each pair
  refused every test value on a fresh boot, which points to a start/stop ordering check.
- Which of 270-293 and 294-317 is smart load and which AC couple is open.

### HR 2000-2107, the same settings again

| HR | serves the same RAM as |
|---|---|
| 2002 | HR 20 |
| 2003-2098 | HR 224-319, in order |
| 2099 | HR 321 |
| 2100 | HR 320 |
| 2000, 2001, 2101-2107 | nothing lower; not decoded |

- **Writes reach the same storage.** For 87 of the 99, the boot state accepts a nonzero test value on the lower register.
  Writing it at the alias then shows at both numbers for 86.
- **The odd one is HR 2032**, which refuses every value its twin HR 253 accepts
  ([docs/31 Q37](31-factory-quirks.md#q37--gridboss-hr-2032-refuses-every-write)).
- **HR 322 has no alias.**

This block gives the port settings, HR 20 included, numbers that mean nothing else in our map.

## 5. Input registers

93 registers are served in IR 0-131 and 63 in IR 500-599.

Shape and scale are proven in the emulator. The meanings are the community map's; the shape fits them, but no
register is traced to a measurement yet.

| IR | firmware | meaning (community map) | the same numbers on an inverter |
|---|---|---|---|
| 0 | byte | — | State |
| 1-9 | words, raw | voltages, 0.1 V: grid, UPS, generator, then L1/L2 of each | Vpv1-3, Vbat, SOC, Ppv |
| 10-25 | words, raw | currents, 0.1 A: grid, load, generator, UPS, ports 1-4, L1/L2 each | battery power, grid V/Hz, EPS |
| 26-41 | signed 32-bit ÷ 10 | power, W: grid, load, generator, UPS, ports 1-4, L1/L2 each | grid power, daily energy, bus voltage |
| 42-67 | even registers only | daily energy, 0.1 kWh | lifetime energy, faults, temperatures |
| 68-119 | 32-bit pairs, low word first, every other pair | lifetime energy, 0.1 kWh | running time, BMS |
| 120-127 | mixed; 122-125 are two 32-bit words | — | bus, generator, EPS L1/L2 |
| 128-130 | words, raw | frequency, 0.01 Hz: PLL, grid, generator | EPS L1/L2 |
| 131 | byte | same RAM as HR 20 | EPS L1/L2 |
| 500-599 | mixed | — | IR 521-598 [extended block](wiring/ARM-UART5-dongle/IR521_598-extended-block.md) on the XPs |

**Corrections to the community map, for this image:**

- **L2 energy is always 0.** The serializer reads no RAM for the odd registers in 43-67, nor for 70-71, 74-75 and so on to
  118-119. The map lists those as the L2 half. Whether the even registers hold L1 only or L1 + L2 is open.
- **IR 105-108 are energy words**, not smart-port status: 105 is the high half of a 32-bit value, 106-107 are 0, and 108 is
  a low half. No read path in this image serves a port status there. IR 131 serves the HR 20 byte.

## 6. Outside source

The names marked "community map" come from the MIT-licensed package `pylxpweb` 0.9.40 on PyPI
(`registers/gridboss.py`, `constants/registers.py`), which credits live units and the vendor's cloud API. We found no
vendor Modbus document for the GridBOSS. Rate a name resting on this alone no higher than low or medium.

## 7. Next steps

- ⬜ Teach `reg_ram_trace.py` and `write6k.py` this image, so the tables above can be regenerated.
- ⬜ Trace IR 0-131 back to where the ARM measures or receives each value.
- ✅ HR 20's bits ([GB-HR020](wiring/ARM-UART5-dongle/GB-HR020-SmartPortMode.md)).
- ⬜ Decode HR 224-322 from the per-port controllers, called with a port number 0-3: `0x08033D60` (smart load) and `0x08034A74`
  (AC couple).
- ⬜ Settle used against inherited for HR 0-223, by running the consumers rather than scanning for them.
- ⬜ Decode IR 500-599, HR 2000-2001, 2101-2107, 4097-4137 and 4500.
- ✅ How the register files carry a device whose numbers mean something else: [one file per
  meaning](wiring/ARM-UART5-dongle/provenance.md#gridboss-files).
- ⬜ Fill in the registers [`fields-gridboss.md`](wiring/ARM-UART5-dongle/fields-gridboss.md) lists as not covered.
- ⬜ Get a capture from a real unit. There is no screen firmware to trace names and units against.
