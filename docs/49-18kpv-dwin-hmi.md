# 49 — The 18kPV HMI is a DWIN smart LCD (and how to trace a register through it)

**Scope:** the **18kPV** com MCU, image `FAAB-1Bxx_20240528_App` (display version
**FAAB-1B1C**, the version on the maintainer's own unit), and the LCD files shipped
for it (`LCD_HMI/…_V18_18KPV_…_20241114`). Everything here is a **direct read** of
those images (static disassembly + Unicorn emulation) unless it's marked *(inferred)*.
The register-level results are in the dongle register files. This doc covers the
HMI architecture, the method for tracing through it, and the 18kPV-vs-12000XP
differences found along the way.

> **Corrects [`docs/10`](10-18kpv-vs-12000xp.md):** that doc lists the 18kPV ARM's
> role as "comms / HMI / supervisor". The 18kPV ARM does **not** draw its own
> screen. It has no menu or label strings (354 printable strings vs 1294 on
> ceaa-07xx, none of them UI text), and its front panel is a separate smart LCD
> with its own processor and flash.

## TL;DR

- The 18kPV front panel is a **DWIN DGUS II** 800×480 touch LCD (T5L-class). Its
  files carry the `DGUS_2`/`DGUS_3` tags and DWIN's numbered-file convention:
  `13` touch config, `14` display-variable config, `22` initial VP memory, `32`
  page images, `48` icons.
- The ARM drives it over **USART1** (channel 0 of the ARM's serial driver) with
  DWIN **`5A A5 len 82 VP data… CRC`** variable-write frames. The ARM keeps a RAM
  **shadow** of the LCD's variable (VP) space and ships whole blocks of it.
- So an 18kPV register trace has **three hops** where the 12000XP had two:
  **register ⇄ RAM** (Modbus bank serializer) **⇄ VP** (shadow filler) **⇄ LCD
  field** (VP → page/x/y/format/unit in `14`, label in the page image).
- **First trace proven:** IR 7/8/9 (Ppv1/2/3) ⇄ `0x20009890/94/98` ⇄ VP
  `5002/5003/5021` ⇄ Data › Solar "Ppv1/Ppv2/Ppv3". Both ends were run in the emulator
  and the register and the VP carry the identical value.
  ([`IR007_009`](wiring/ARM-UART5-dongle/IR007_009-Ppv1_Ppv3.md)).

## 1. The ARM ↔ LCD link

| fact | evidence |
|---|---|
| serial driver channel map: 0 = USART1, 1 = USART2, 2 = USART3, 3 = UART4, 4 = UART5 | each UART ISR (IRQ37 `0x08029c18`, IRQ38 `0x08029ca6`, IRQ39 `0x08029b5c`, IRQ52 `0x08029f02`, IRQ53 `0x08029e8a`) feeds its RX byte to `sub_0802872e(channel, byte)` with that channel number |
| DWIN frames go out on channel 0 = **USART1** | the frame builder `sub_080366f8` ends each frame with `sub_08028816(0, buf, len)` (the channel-indexed send) |
| frame shape | `5A A5`, length, `0x82` (write VP), VP hi/lo, data (big-endian words), 2-byte CRC from `sub_0801ab42` over the bytes after the length byte (DWIN CRC mode) |
| one `0x83` (read VP) frame exists | at VP `0x00AA` (`0x0803704a`): part of the ARM's **LCD file-update** routine. `sub_08037128` sends file data in 240-byte `0x82` chunks while the state byte `0x20009b3d` is 0 or 2, and the RX parser `sub_0803a152` moves that state from 5 to 6 when VP `0x00AA` reads back 2. Only those two functions touch `0x20009b3d`, so the read is a handshake, not an LCD-version check that changes any VP scaling |
| DWIN system VPs written | `0x0004`, `0x0010`, `0x0084` (page switch), `0x00D4` *(roles from the DWIN convention, not traced)* |

On the 12000XP USART1 is an unused port ([`ARM-USART1`](wiring/ARM-USART1-open.md)).
On the 18kPV it is the LCD link. **Baud and pins are not yet traced** (no baud
literal; it's built from immediates). That's an open item.

### Bulk VP blocks (shadow → LCD)

`sub_080366f8(k)` builds frame *k* of a rotation. The bulk ones memcpy a RAM shadow
block:

| VP range | RAM shadow | bytes | filled by |
|---|---|---|---|
| `5000`–`506F` | `0x20007028` | 0xE0 | `sub_08033d4c` |
| `5070`–`5092` | `0x20007108` | 0x46 | `sub_08033d4c` |
| `50A6`–`50AC` | `0x20007174` | 0x0E | `sub_08033d4c` |
| `5100`–`517A` | `0x200079ec` | 0xF6 | `sub_08035600`, `sub_08037400` |
| `5300`–`5364` | `0x20008e50` | 0xCA | `sub_08036618`: **fault record**, a copy of the 20 × 10-byte history at `0x200086ec` + its u16 counter (§1c) |
| `5365`–`53C9` | `0x20008f1c` | 0xCA | `sub_08036688`: **alarm record**, from `0x200087ec` (§1c) |

Shadow words are stored **big-endian** (the filler byte-swaps), so
`VP n = bswap16(*(u16*)(shadow + 2·(n − base)))`.

### Settings path (LCD → ARM)

| step | evidence |
|---|---|
| a touch entry uploads its VP (`0x83` frame) | `13_*.bin` entry type `00`/`02` |
| the RX parser stores VP ≥ `5100` into shadow `0x200079ec + 2·(VP − 0x5100)` | `sub_0803a152`, emulated |
| the page's *Set* key writes VP `517E` = group bit mask, which arms flag `0x20009a8e` | key type `05` mode `0x1N` |
| the next `517F` upload runs the apply, a byte copy of the shadow into the settings struct `0x200088ec…` | `sub_08038018`, emulated (AC-charge group = bit 4) |

`python3 tools/dwin_vp_trace.py --settings` (or any VPs in `51xx`) maps the
settings block `5100`-`517A` back to settings RAM, the same way it does for the
telemetry blocks. Worked example: [`HR064_089`](wiring/ARM-UART5-dongle/HR064_089-charge-discharge-schedule.md#18kpv).

### Fault / alarm status and record (§1c)

| page | shows | VPs | source |
|---|---|---|---|
| 48 / 49 *Fault status* / *Alarm status* | one bit icon (icons 263 off / 264 on) next to each fault/alarm name | `508E`/`508F` (fault low/high word), `5090`/`5091` (warning) | IR 60-63 RAM `0x2000961c` / `0x20009618`, via `sub_08033d4c` |
| 16 *Data › Other* | `FaultCode` / `AlarmCode` as 4-byte hex | `5074`-`5075`, `5076`-`5077` | same RAM |
| 17 + 39 / 18 + 40 *Fault record* / *Alarm record* (rows 1-10 / 11-20) | per row: code as icon (value 0-31 → icons 276-307 / 308-339), time as 6-byte hex `--␣::` | 5 VPs per record from `5300` / `5365`; `5364` / `53C9` = counter, which blanks unused rows (icons 240-249) | history written by `sub_080211f8` / `sub_080214a8` on each rising bit of the same words |

So the LCD's icon library holds the 18kPV's own text for every fault and warning
bit, in two independent places that agree. The per-bit table and the record
format are in [`IR060_063`](wiring/ARM-UART5-dongle/IR060_063-FaultCode_WarningCode.md#18kpv).
The record time bytes are binary (24 = `0x18`). Whether the hex variable's mode `0x86`
displays them as decimal is not checked against DWIN's documentation: a
fault record on a real unit would show it.

## 2. The LCD files (format, as decoded)

**`14_*.bin` (display variables).** 16-byte header (`14`, `DGUS_2`, page count),
then a 256-entry page index of 4 bytes each (`count` u8, file offset u24 BE). Each
page's entries are 32-byte DGUS II "SP" descriptors: `5A`, type, SP pointer, length,
**VP**, **x**, **y**, then type-specific fields. For a numeric data variable
(type `0x10`) those are colour, font, alignment, **integer digits**, **decimal
digits**, **data type** (s16/s32/u8hi/u8lo/s64/u16/u32), unit length and **unit
string**. The decimal-digit semantics were cross-checked on `Fgrid`-style fields
(2.2 digits, unit `Hz`: the 0.01 Hz convention). The V18 file has 1074 variables
over 61 pages.

**`32_*.icl` (page images).** `DGUS_3` header, then a table of u32 BE image
offsets. Each image is a 10-byte header (width, height, …) and a JPEG. **DWIN
quirk:** the JPEG's SOS segment declares length 15 for 3 components (12 is
correct) and pads with zeros, so stock decoders reject it. `tools/dgus.py images`
rewrites the SOS. Image *n* is page *n*'s background, and the field labels are
painted into it.

**`48_*.icl` (icons)** has the same format but a **sparse** offset table: a 0 entry is an
empty slot, and the table runs up to the first image's offset. Images are
addressed by slot number, which is the icon number in an icon or bit-icon descriptor.
Icon variable (type `0x00`): value range → icon range. Bit icon (type `0x06`): bit mask at
+10, off/on icons at +16/+20, x/y at +24/+26. Hex variable (type `0x13`): mode
at +14 (low nibble = byte count), separator characters at +17.

**`13_*.bin` (touch).** Decoded (`tools/dgus.py touch <13_*.bin> [--page N] [--vp X]`).
Each entry is 16 bytes, `>8H`: page, x0, y0, x1, y1, next (`FF00` = none), effect, fn.
When `fn >> 8` is `FD`/`FE`, a 16-byte parameter block follows: byte 0 = `FE`,
bytes 1-2 = VP, then type-specific fields:
- type `00` (numeric entry): byte 3 selects word/dword/hi/lo (`00`/`01`/`02`/`03`), byte 4 is the integer digits, byte 5 the decimal digits;
- type `02`: toggle;
- type `05` (key): byte 3 is the mode (`0x1N` = set bit N), bytes 4-5 the value.

### Page map (V18 18KPV, from the images)

| page | screen |
|---|---|
| 0–7 | boot / splash animation |
| 8 | home: power-flow diagram (icons from the `48` library) + today/total energy panel |
| 12 / 13 / 14 / 15 / 16 | Data › Solar / Battery / Grid / UPS / Other |
| 17–18, 39–41, 48–49 | fault/alarm status and records |
| 19–24, 26–33, 43–47, 50–61 | Settings: Basic / Charge / Discharge / Advanced / Debug / Device info (several layout variants per tab) |
| 25 | numeric keypad |
| 35–38 | FAQ |

The settings tabs, named by their tab bars and by the 18kPV manual's figures
(pp.47-52): **p19 is Advanced** (not Basic), **p22 is Discharge**, and **p24 is
Device info**. The 18kPV manual's settings-page figures are pictures of these
pages and count as manual evidence (see the dongle `provenance.md`).

Action bits uploaded in VP `517F` include **bit 0** (set the RTC from VPs
`5100-5103`, the Device info `Time` fields) and **bit 14** (the `Restart inverter ›
Yes` reboot request, the same as a dongle HR 11 bit 7 write).

**Transformed VPs and `tools/trace18k.py`.** The same-RAM proof only matches byte
copies. In the re-rating pass these links were missed and found by hand:
- **transformed VPs:** e.g. HR 91 → VP `5113` = (byte == 60); split digits (÷10 high
  byte, %10 low byte, VP `5088/5089`); derived characters (VP `50A8` role text); an
  offset (year + 2000, VP `5100`); and one register split across two VPs (HR 12-14);
- **VPs the filler computes itself** (VP `5056` from `0x200098b8`, a gated copy of IR 123);
- **gated VPs** whose gate byte the probe seeds non-zero (home grid V/Hz VPs
  `5034/5035`, blanked when `0x20009b25` ≠ 0).

The tool now has a **follow** fallback for these. When no VP passes the proof (or with
`--follow`), it seeds each of the register's reads alone with a few values. It lists
every VP that moves with the register, with the RAM/reg → VP samples and a transform
guess (`= RAM + 2000`, `flag: nonzero only when RAM = 60`, `high byte = RAM`, …).
It finds HR 12-14, HR 91 and the IR 12 home VP unaided. A "follows" VP is a lead
to confirm, not a proof. Derived text and filler-computed VPs behind a gate that is
off by default (VP `5056` needs AC couple on) still need a hand-seeded run.

The 8 LCD builds supplied (V18 2024-11 … V25 2026-03, `LCD1` 18KPV/S12KEG4 and
`LCD3` FlexBoss/S12KEG4MINUS) keep the same VP/format for every field checked
so far (`5000`–`5003`, `5018`, `5021`, `503A`).

## 3. The three-hop trace (method + tools)

**One command does all of it:** `python3 tools/trace18k.py ir|hr LO HI [--writes [--defaults]] [--crops DIR] [--json]`. With `--defaults` the tracer first runs the factory-defaults command (HR 11 bit 1). Use it for write limits: the grid trip levels, for example, are checked against each other (UV1 ≥ UV2 ≥ UV3), and on all-zero cold settings most writes are refused.
- For each register, it prints the RAM it is served from and every VP that carries the same RAM (proven by seeding distinct bytes and comparing), plus each VP's LCD display and touch fields.
- With `--writes`, it also prints the emulated func-06 write limits (an accepted range, or hour/minute byte limits).
- `--crops` writes one contact sheet of the page background beside each field. The labels are read off that sheet: no OCR, the label read stays a human step.
- The hop-by-hop tools below remain for digging into one hop.


| hop | tool | what it gives |
|---|---|---|
| register → RAM | `LXP_FACTORY_IMAGE=reference/FAAB-1Bxx_20240528_App.bin python3 tools/reg_ram_trace.py ir 0 186` | the RAM each IR/HR is served from + transform |
| RAM → VP | `python3 tools/dwin_vp_trace.py [VP…]` | which RAM each shadow VP is filled from + transform |
| VP → LCD field | `python3 tools/dgus.py vars <14_*.bin> --vp 5002` and `tools/dgus.py images <32_*.icl> <dir>` | page, x/y, digits, unit; the label printed at that spot on the page image |

A field is **18kPV-traced** when the register and the VP are shown to come from
the same RAM, and the VP is placed next to a matching label on an LCD page. The
rating scale for 18kPV is in
[`provenance.md`](wiring/ARM-UART5-dongle/provenance.md).

## 4. 18kPV vs 12000XP differences found here

| area | 12000XP ceaa-07xx | 18kPV FAAB-1Bxx | evidence |
|---|---|---|---|
| HMI | own 240×160 mono LCD, bit-banged GPIOB, menu engine on the ARM | **external DWIN smart LCD on USART1**; ARM only ships VP data | §1 |
| Modbus register serve | per-register switch getters `sub_0801deec` (IR) / `sub_0801d48c` (HR) | **whole-bank serializers** `sub_0803c170` (IR, ~186 regs) / `sub_0803ab14` (HR, ~246 regs) into `0x20005d58`; the func-04/03 handlers `sub_0801c5a8` / `sub_0801c320` copy the window out | `sub_0801bf78` dispatches 3/4/6/0x10 |
| HR write | — | one big switch `sub_0801c704`; a register with no case → **exception reply** (`0x20009a7d` = 1 → 17-byte reply); some cases are accept-and-ignore (shared exit `0x08020a3e`) | emulated writes, §5 |
| PV power | ARM-computed V·I into `0x2000d10c/10` | **received**: unpacked as BE u32 from a telemetry RX frame (`sub_08021b9c`, RX buffer `0x2000952c`, right after Vpv1) into `0x20009860/64/68`, then copied to `0x20009890/94/98` by `sub_08011850`. *Which link carries that frame is not yet traced.* | |
| clock init | HSE + PLL | additionally enables **PLL2** (waits `RCC_CR` bit 27). That's a connectivity-line / GD32F30x feature | `sub_0802af0e` |
| ADC | unused | **ADC1 calibrated at boot** | `sub_080157ec` |
| model → rated power | — | top 3 bits of HR 0 (`0x200088ec`) pick rated power 5.0/7.6/8.0/11.4/10.0/9.6/12.0/7.0 kW (codes 0-7); the settings sanitizer `sub_08017d54` derives rated power and the power-setting caps from it. The 18kPV (12000 W) is code 6 | emulated per code; `tools/trace18k.py --model` |
| App base | `0x08005000` | `0x0800C800` | vectors |

The emulator (`tools/arm_sim.py`) now reports PLL2/PLL3 ready and completes ADC
calibration immediately. Without both, the 18kPV image hangs in boot. They're no-ops
for the 12000XP.

## 5. Open items / hand-offs

- **LCD power scale: resolved by a photo of a physical unit**, except `Pgen`. Our `14_`
  descriptors render the power VPs as `kW` with one decimal, but a photo of a real
  18kPV's home page (FAAB-1Bxx, `LCD Version: 12`) shows them as whole `W`. So the
  registers are 1 W, which also happens to match the Modbus PDF, and the `14_` files we
  hold aren't what that panel runs. `Pgen` (VP `5056`) isn't on the photo and stays open. See
  [docs/31 Q16](31-factory-quirks.md) and
  [`IR007_009`](wiring/ARM-UART5-dongle/IR007_009-Ppv1_Ppv3.md).
- USART1 baud + pins; the hex mode `0x86` display of record times (§1c); the source link
  of the PV telemetry frame.
- The 18kPV user manual is in `lxp-factory` (`18kpv/EG4-18KPV-12LV-Manual-1.pdf`). Cite it by printed page.
- Only one 18kPV App (1B) is available. A newer unencrypted App (e.g.
  `FAAB-27xx_20260330_App.hex`) would show which of these differences are
  version drift and which are model differences.
