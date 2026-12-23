# IR 0 and IR 120-130 on a GridBOSS — faults, warnings, source and frequencies

> **Dongle Modbus**, input registers (func `0x04`, read-only), **GridBOSS only**. Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all GridBOSS fields](fields-gridboss.md)

⚠️ **On an inverter these numbers are something else:** the operating mode ([IR000](IR000-State.md)), half-bus voltage
([IR120](IR120-VBusP.md)), generator telemetry ([IR121_126](IR121_126-generator.md)) and backup-output detail
([IR127_138](IR127_138-EPS-split-phase.md)). An inverter's fault and warning codes are at [IR 60-63](IR060_063-FaultCode_WarningCode.md); here they are at IR 122-125.

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 122/123 | FaultCode | Active faults | One bit per active fault; 0 is no fault. Bit 16 is code E016. On the inverters, bits follow their cause and don't latch. What a bit means depends on the model. generated/fault-codes.md lists them. Only bits 0 and 4-13 are used. Bits 4-13 are the E codes of manual v2.0.8. The bit table is in GB-IR120_130, not in fault-codes.md. | firmware trace |
| IR 124/125 | WarningCode | Active warnings | One bit per active warning; 0 is no warning. Bit 8 is code W008. On the inverters, bits follow their cause and don't latch. What a bit means depends on the model. generated/fault-codes.md lists them. The bit is the W number of manual v2.0.8. The bit table is in GB-IR120_130, not in fault-codes.md. | firmware trace |
| IR 126 | ACSource | Selected AC source | Which source the unit has selected. 1 is also the fallback, so it doesn't prove the grid is up. 1 = grid; 2 = generator. | firmware trace |
| IR 127 | FactoryTestResult | Factory-test progress | Bits set during the factory test (HR 18 not 0): 0 CAN frames received, 1 grid relay closed, 2 generator relay closed. | firmware trace |
| IR 128 | Fpll | Phase-lock frequency | Frequency the unit's own sampling is locked to. Never 0, so it doesn't show that a source is present. | firmware trace |
| IR 129 | Fgrid | Grid frequency | Measured frequency at the grid port; 0 when there is no grid. | firmware trace |
| IR 130 | GenFreq | Generator frequency | Frequency at the generator port. 0 when there is no generator, or under 38.00 Hz. | firmware trace |
| IR 0 | — | unnamed | Always 0. | firmware trace |
| IR 120-121 | — | unnamed | Always 0. | firmware trace |

## Behavior

- ⚠️ **IR 0 says nothing about the device.** It is always 0, which on an inverter means standby.
- **Read faults and warnings as 32-bit words**, `value = IR[n] + 65536 * IR[n+1]`. Several bits can be set at once. IR 123 has always been 0, because no fault uses
  the high half; IR 125 does carry three warnings.
- **Faults, IR 122:**

  | bit | value | manual v2.0.8 | meaning | confidence |
  |---|---|---|---|---|
  | 0 | 0x0001 | — | the model setting in HR 0/1 isn't valid | inferred |
  | 4 | 0x0010 | E004 | inverter firmware doesn't match the GridBOSS | read, on both ends |
  | 5 | 0x0020 | E005 | busbar current over 80 % of the [HR 321](GB-HR224_322-smart-ports.md) rating | traced |
  | 6 | 0x0040 | E006 | grid port over-current | proven |
  | 7 | 0x0080 | E007 | non-backup load over-current | proven |
  | 8 | 0x0100 | E008 | generator over-current | proven |
  | 9 | 0x0200 | E009 | backup load over-current | proven |
  | 10-13 | 0x0400-0x2000 | E010-E013 | smart port 1-4 over-current | proven |

- **Warnings, IR 124 (bits 0-15) and IR 125 (bits 16-18):**

  | bit | manual v2.0.8 | meaning | confidence |
  |---|---|---|---|
  | 0 | W000 | no parallel CAN traffic from the inverter | proven |
  | 3 | W003 | IAAB-16: a smart load is held off by the [total power limit](GB-HR2000_2107-smart-load-options.md). IAAB-13 never sets it | proven on IAAB-16, read on IAAB-13 |
  | 6 | W006 | rapid shutdown (RSD) is active on an inverter | read, on both ends |
  | 15 | W015 | generator voltage or frequency out of range | proven |
  | 16 (IR 125 bit 0) | W016 | no AC on the grid port | proven |
  | 17 (IR 125 bit 1) | W017 | grid voltage out of range | proven |
  | 18 (IR 125 bit 2) | W018 | grid frequency out of range | proven |

- **The bit number is the manual's code number**, for faults and warnings, in v2.0.8. ⚠️ **Older manuals number the faults two lower:** v1.1.6 calls bit 5 `E003`, and it calls the RSD warning `W001`. Say which numbering you show.
- **To tell whether the grid is there, use IR 129 or IR 1,** not IR 126 or IR 128. IR 126 falls back to 1 when neither source is usable, and IR 128 keeps
  running without any source.
- ⚠️ **W016 needs the grid to go away.** The bit is set when the grid is lost. A unit that starts with no grid doesn't set it.
- ⚠️ **W015 only shows after a switch from generator to grid.** A generator that is out of range from the start is refused without a
  warning. Its limits also differ from the manual's ([docs/31 Q41](../../31-factory-quirks.md#q41--gridboss-generator-limits-differ-from-the-manual)).
- **HR 2102 can hide warnings.** Bit 0 hides W000 from IR 124. In IAAB-16, bit 1 also stops W016; IAAB-13 ignores it there.

## GridBOSS

> Firmware: `IAAB-16xx_20250925_APP_preENC`, checked against `IAAB-13xx_MIDBOX_M3_20250306_App` ([docs/62](../../62-gridboss-iaab.md)). Emulation and static analysis; no real unit was used. Addresses are IAAB-16's.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| IR 122/123 | FaultCode | bits | 1 | 0 | no | medium | read-only |
| IR 124/125 | WarningCode | bits | 1 | 0 | no | medium | read-only |
| IR 126 | ACSource | code | 1 | 0 | no | medium | read-only |
| IR 127 | FactoryTestResult | bits | 1 | 0 | no | low | read-only |
| IR 128 | Fpll | Hz | 0.01 | 2 | no | medium | read-only |
| IR 129 | Fgrid | Hz | 0.01 | 2 | no | high | read-only |
| IR 130 | GenFreq | Hz | 0.01 | 2 | no | high | read-only |
| IR 0 | — | — | — | — | no | n/a (unused) | — |
| IR 120-121 | — | — | — | — | no | n/a (unused) | — |

### Why these ratings

| field | basis |
|---|---|
| IR 0, 120, 121 | the serializer reads a RAM byte for each, and a scan of both images finds nothing that writes it. A write through a computed address could escape the scan |
| FaultCode, WarningCode | **medium:** the detection code was run on both images, and its conditions match the manual's codes (v2.0.8 §12.2-12.3; v1.1.6 PDF p.62-63). The manual doesn't say the codes are readable over Modbus. Ratings per bit are in the tables above |
| ACSource | **medium:** proven by running the selector; no document names the register |
| FactoryTestResult | **low:** read from the code only |
| Fgrid, GenFreq | **high:** scale proven in emulation, and the Monitor Center page in manual v2.0.8 p.60 shows the grid's and the generator's frequency ([Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12)) |
| Fpll | **medium:** scale proven in emulation; no document shows it |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 0, IR 120-127 | community map (`pylxpweb` 0.9.40) | — | not listed |
| IR 128 | community map | `phaseLockFreq` | phase-lock loop frequency, 0.01 Hz |
| IR 129 | community map | `gridFreq` | grid frequency, 0.01 Hz |
| IR 130 | community map | `genFreq` | generator frequency, 0.01 Hz |
| IR 122-125 | GridBOSS manual v2.0.8 | `E004`-`E013`; `W000`, `W003`, `W006`, `W015`-`W018` | the codes and their causes, not a register |
|  | GridBOSS manual v1.1.6 | `E002`-`E011`, `W000`-`W018` | the same faults numbered two lower; RSD as `W001`; no load-shedding warning |

### Monitor Center

- **Manual v2.0.8 §10 (p.60)** shows `Hz` for the grid and the generator. IR 129 and 130 went from medium to high.

### Where each value comes from

| register | IAAB-16 | IAAB-13 | set by (IAAB-16) |
|---|---|---|---|
| IR 0 | `0x2000B785` | `0x20008151` | no writer; the write handler reads it as a state below 2 |
| IR 120 | `0x2000B7C0` | `0x2000818E` | no writer |
| IR 121 | `0x2000B7B7` | `0x20008184` | no writer |
| IR 122/123 | `0x2000B160` | `0x20007B40` | OR of `0x2000B158` and `0x2000B150`, in `0x080279C0` |
| IR 124/125 | `0x2000B15C` | `0x20007B3C` | OR of `0x2000B154` and `0x2000B14C`, in `0x080279C0` |
| IR 126 | `0x2000B7AC` | `0x20008179` | `0x08027618` |
| IR 127 | `0x2000B2F0` | `0x20007CC4` | `0x080279C0`, `0x08030794` |
| IR 128 | `0x2000B702` | `0x200080CA` | `0x0803622E` |
| IR 129 | `0x2000B6FE` | `0x200080C6` | `0x08036284`; zeroed in `0x08036A60` |
| IR 130 | `0x2000B700` | `0x200080C8` | `0x08036386`; zeroed there and in `0x08036A60` |

### Fault bits

- **Bits 6-13** (`0x080387A8`). In emulation, 500 A on one leg of one port sets exactly the bit in the table, on both images, for all 16 legs. It took
  18 750 passes at 60 Hz; the manual says one minute. The routine runs once per grid cycle, so that is about 5 minutes ([Q46](../../31-factory-quirks.md#q46--gridboss-over-current-trips-after-about-five-minutes-not-one)). The limits are in
  [GB-IR001_025](GB-IR001_025-voltages-currents.md).
- **IAAB-13 also needs more than 10 V on both legs of the port.** IAAB-16 dropped that test.
- **Bit 5** (`0x080396C4`): only with the busbar protection on (HR 2101 bit 0). It compares 5 x current with 40 x HR 321, in 0.1 A, which is 80 %.
- **Bit 4** (`0x0803099E`): set when any of three words received from the inverter lacks bit 8. E002 fits because the bits around it run in the manual's order, and
  because the "Hybrid" LED blinks for it. (E002 is v1.1.6's number; v2.0.8 has it as E004, the bit number.) The 18kPV's DSP (`fAAB-xx25_Para375`) sets that bit once at start-up and never clears it (`0x9F637`),
  so it only says "this firmware knows the GridBOSS". The 2024 images
  `xx1C` don't have that instruction, so an inverter on them should raise E004.
- **Bit 0** (`0x0801BA64`): set at start-up when either of two checks on the HR 0/1 words fails.

### Warning bits

| bit | code | condition | emulated |
|---|---|---|---|
| 0 | `0x08030896` | 801 passes without a CAN frame of the expected type | both images |
| 3 | `0x08039130` | IAAB-16: smart loads together over HR 2104, so a port was switched off. IAAB-13 has no such limit, and a scan finds nothing there that sets the bit | IAAB-16 |
| 6 | `0x080303E8` | bit 10 of the status word in a type 2 frame from the inverter | both images. The 18kPV's DSP sets it when any unit has its own warning bit 6 (`0x97FFE`), which is W006 `RSD Active` on the inverters ([IR060_063](IR060_063-FaultCode_WarningCode.md)). The same DSP word's bit 14 is W014, more than one master, so the numbering holds |
| 15 | `0x08036054` | 251 passes out of range, and the source just moved from generator to grid | both images |
| 16 | `0x0802D92C` | the grid voltage collapses while the grid was present | both images |
| 17 | `0x08035268` | outside the level 1-3 limits of HR 29-40 for the set time | both images: levels 1-3 set to 211.2/264.0, 180.0/270.0 and 120.0/288.0 V, 60 passes. 290 V and 100 V trip, 240 V doesn't |
| 18 | `0x08035A68` | outside the limits of HR 42-53 for the set time | both images: 63.00 and 56.00 Hz trip, 60.00 Hz doesn't |

### Source selection

`0x08027618`, run over the 32 combinations of five inputs with the same result on both images:

- grid present and in range: **1**;
- otherwise, generator present, in range and allowed: **2**;
- otherwise: **1**.

In the factory test (HR 18 not 0) the choice follows HR 170 instead: bit 0 selects 1, bit 1 alone selects 2, each only if that source is present.

### Frequencies

- **IR 129 and 130:** `100 000 000 / period`, on the median of the last three periods in microseconds. 16 667 gives 5999, 20 000 gives 5000. For the
  generator 26 315 gives 3800 and 26 400 (37.87 Hz) gives 0.
- **IR 128:** worked out from the sampling timer, `10 000 000 / (timer * samples / 1200)`. A timer of 6250 gives 6002 with 320 samples a cycle and
  5000 with 384. A timer of 0 gives 4000. Expect it to sit a count or two off IR 129.

### Conflicts

- **Generator limits:** the manual's W015 range is wider in voltage and narrower in frequency than the firmware's
  ([Q41](../../31-factory-quirks.md#q41--gridboss-generator-limits-differ-from-the-manual)).

## Test coverage

- **None.** The checks above ran in throwaway scripts on the private images. We have no GridBOSS firmware of our own to test.

## History

- This file first gave IR 124 bit 3 as an AC-couple port that doesn't close. The code only looks at smart-load ports (mode 1).
- [docs/62](../../62-gridboss-iaab.md) first listed IR 0 as a byte and IR 120-127 as unnamed, and gave IR 128-130 the community map's names.
- 2026-12: the codes follow manual v2.0.8, whose numbers are the bit numbers. The file first used v1.1.6's, and read the RSD warning as an exception to the rule. IR 129 and 130 went from medium to high.
- 2026-12: fault bit 4 and warning bit 6 were inferred from the manual's order; the inverter's DSP image now shows what sets both.
