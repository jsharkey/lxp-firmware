# 88 - Which TI chip each DSP image is for

**Correction (2026-12-29).** Earlier docs called every DSP an "F2837x". That holds for one of the two 18kPV builds. **The 12000XP
is an F28003x**, a smaller chip with fewer peripherals, some of them at other addresses.

| model | image names | chip | interrupt table match | confidence |
|---|---|---|---|---|
| 12000XP and its relatives | `CEAA`, `CFAA`, `CHAA`, `CIAA` | **F28003x** | 224 of 224 | ✅ proven |
| 18kPV | `FAAB` `Para075` | **F2807x** | 224 of 224 | ✅ proven |
| 18kPV | `fAAB` `Para375` | **F2837x** | 215 of 224 (F2807x: 211) | ⚠️ strong inference |
| XR 60 | `FCAA` | **F2807x** | 224 of 224 | ✅ proven.  Its images run on the 18kPV's model of the registers ([docs/97](97-xr60-linked-emulator.md)) |
| 6000XP | `CCAA` | F2803x class | not tested, no such table found | see [docs/56](56-6000xp-dsp-ingest-vs-12000xp.md).  Its images run on a model of that chip's registers ([docs/95](95-6000xp-linked-emulator.md)) |

The match names the family. The exact part number is not known. `075` and `375` fit the part names F28075 and F28375, which is a
guess from the file names.

## How this was found

- **Interrupt table.** TI's start-up code fills a table of 224 interrupt handlers, and the entries that a chip doesn't use all point at
  one shared handler. Which entries those are differs per chip family. The table in each image was compared with the ones in TI's
  C2000Ware. The best wrong family scores 189 on the 12000XP and 218 on `Para075`. All 47 `375` image files tested (18kPV and older models) give 215.
- **Code (12000XP).** Start-up and clock routines that TI ships only for the F28003x match `CEAA-xx09` word for word, register
  addresses included.
- **`Para375`.** It is not an exact fit: nine entries differ from the F2837x table that was compared. But `fAAB-xx1C`, the one image checked, sets up ADC-C
  (`0x7501`, code at `0x9bb5b`) and uses the flash pump semaphore (`0x50024`, code at `0x9a6b2`). Both exist on the F2837x and not on
  the F2807x.

The comparison tool is `dsp_match/chip.py` in the private `lxp-factory` repo. The old label was circular: the Ghidra set-up script
`SetupF28377D.java` puts F28377D names on any image, and those names were then read as evidence of the chip.

## What it means for register names

**18kPV and XR 60: the names stand.** The F2807x and F2837x keep the peripherals they share at the same addresses. Of the registers
that `Para075` reaches directly, 460 have the same name on both. Three clock-enable registers differ only in bits for parts that the
F2807x lacks.

**12000XP: most names stand, these do not.** 288 directly used registers agree. The rest, seen in `CEAA-xx09`:

| address | an F2837x map shows | really, on the F28003x |
|---|---|---|
| `0x5200`, `0x5240`, `0x5280` | nothing | **eCAP1, 2, 3** (the F2837x has them at `0x5000`, `0x5020`, `0x5040`) |
| `0x4x06` of ePWM1-7 | nothing | `EPWMSYNCOUTEN`, sync output enable (it replaces `TBCTL.SYNCOSEL`) |
| `0x5d214` | `SYSPLLMULT`: 7-bit `IMULT`, `FMULT` | `SYSPLLMULT`: 8-bit `IMULT`, `ODIV`, `REFDIV` |
| `0x5d232` | nothing | `XTALCR` |
| `0x5d344`-`0x5d358` | nothing | clock enables `PCLKCR17` to `PCLKCR27` |
| `0x5d768` | nothing | `ANAREFCTL`, in the analog subsystem (the block moved from `0x5d180` to `0x5d700`) |

**Not on the 12000XP's chip:** ADC-D, ePWM9-12, SCI-C, SCI-D, SPI-C, CAN-B, McBSP, EMIF, eCAP4-6, eQEP3, DAC-C, CMPSS5-8. A doc
that says one of these is "unused" on the 12000XP is right, but because it isn't there.

- **SCI-C is an 18kPV port only.** The [`DSP-SCI-C`](wiring/DSP-SCI-C-safety.md) link was read from the 18kPV. The 12000XP has SCI-A
  and SCI-B, so a safety CPU there would have to be connected some other way. No sign of one was found in its firmware ([docs/98](98-safety-cpus.md)).
- **`0x7900` is the input X-BAR, not I2C-A**, on all these chips. I2C-A is at `0x7300`, and the two images checked (`CEAA-xx09`, `fAAB-xx1C`) have no direct reference to it. This was a
  misreading in [docs/09](09-dsp-persistence-and-clock.md), not a chip difference.
- **RAM:** `LS0` to `LS5` have the same addresses on both, so names such as `LS4_RAM` stand. The F28003x's RAM ends at `0xFFFF`.
- **Baud rates stand.** They follow from the 120 MHz clock and the divisors, which don't depend on the label.

Only registers that the code addresses directly were checked. Accesses through a pointer were not.

## Ghidra

`tools/workbench.py` loads the 12000XP with `tools/ghidra/SetupF28003x.java` since 2026-12-29. The script maps the RAM and labels the
start of each peripheral, with base addresses from TI's `hw_memmap.h` for the F28003x. It doesn't name single registers, so use the table
above or TI's headers for those. Dumps made before that date still have the F28377D names.
