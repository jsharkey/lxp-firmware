# The safety CPUs: what they are, what they say, and what happens when they disagree

Some inverters have a second small processor beside the control DSP. The manuals call it **M8**, the Modbus PDF the *redundant CPU*, and our docs the *safety CPU*. This note collects what we know about it on every model.
It corrects [docs/29](29-safety-cpu.md) and [docs/30](30-safety-cpu-arm-handoff.md) ([what was wrong](#corrections-to-older-docs)). The link itself is specified in [`DSP-SCI-C-safety`](wiring/DSP-SCI-C-safety.md).

**We have no firmware of this chip.** Everything here is seen from the other end of its cable: the DSP that listens to it. What it does inside, and whether it can open a relay by itself, is unknown.

✅ emulated = the factory's ARM and DSP code ran and did it. 📖 static = read in the code. 🟡 inferred. ❓ unknown. Nothing was tried on a real unit.

## In short

- **The 18kPV family and the XR 60 have one.** So do LuxPower's LXP, ACS, GEN and TriP lines. **We find none on the 12000XP, the 6000XP or the GridBOSS.**
- It talks to the **DSP only**, over its own serial port. It sends **four temperatures, the grid voltage** and a fault flag. The DSP answers with its operating state and relay bits.
- **It raises three faults:** E017 (the DSP doesn't hear it), E031 (it doesn't hear the DSP) and E027 (the two measure grid voltages over 50 V apart). A fourth, E025, comes from its temperatures. There is no warning of its own.
- **Each of the four stops the inverter.** On grid, the grid relay stays closed and the loads keep running from the grid. Off grid, the output goes dead (tried for E017 and E031).
- It is **also the only source of the four temperatures** in IR 64, 65, 66 and 108, so losing it means losing over-temperature protection.
- **The XR 60 doesn't notice when it falls silent** ([Q147](31-factory-quirks.md)).

## Which models have one

165 DSP image files from the [firmware archive](82-firmware-lineage-and-changelog-plan.md) were searched for two pieces of code: the receiver for its frames, and the 50 V / 20 V comparison. They always come together 📖.

| product | firmware code | safety CPU | first byte of its frame |
|---|---|---|---|
| EG4 12kPV, 18kPV, FlexBOSS; LXP-LB 8-12K | `FAAB`, `EAAB` | **yes**, all 51 files, DSP `04` to `2B` | `T` |
| EG4 XR 60 | `FCAA` | **yes**, all 3 | `T` |
| GEN-LB-EU 7-10K | `HAAA` | yes, all 3 | `T` |
| TriP, high voltage, and TriP2 5-20K, low voltage (three-phase) | `GAAA`, `GBAA` | yes, all 10 | `T`, 40 bytes |
| LXP 3-6K, LXP HV 6K, GEN 3-6K | `AAAA`, `AAAB`, `AAAC`, `ABBA`, `ABBB`, `ACAB` | yes, all 37 | `S` |
| LXP 3600 ACS (AC-coupled) | `BAAA`, `BAAB`, `BABA` | yes, all 15 | `A` |
| **EG4 12000XP**, SNA 12K | `CEAA`, `CFAA` | **not found** | |
| **EG4 6000XP**, SNA 3-6K | `CCAA`, `CBAA` | **not found**; its third processor is the PV controller | |
| SNA PRO (SNA3), GEN3, GETA | `CHAA`, `CIAA`, `CJAA` | not found | |
| LSP 100K | `DAAA` | not found; it has two DSPs ([below](#slave-ver-hr-9)) | |
| EG4 GridBOSS | `IAAB` | no DSP, so none | |

(One more hybrid image without a family code has it too, with `S`.)
"Not found" means that no code for this kind of link is there. It doesn't rule out a protection chip that works without telling the DSP.

🟡 The line runs between products made to feed the grid, which have one, and off-grid products (SNA, 12000XP, 6000XP), which mostly don't. Grid-tie safety standards generally want protection that survives a single failure, which would explain it. No vendor document says so.

## What it is

| question | answer |
|---|---|
| Part | ❓ "M3" in the same manuals is the ARM, a Cortex-M3. "M8" may then be an 8-bit chip such as an STM8 or ATmega8. That is a guess from the name |
| Firmware | none in any archive we searched, and no code in the DSP that would pass an update on 📖. So it is probably programmed at the factory for good 🟡 |
| Version | ❓ never seen, see [Slave Ver](#slave-ver-hr-9) |
| Its own power supply, sensors, relay drivers | ❓ |

### Why it isn't the CLA

The 18kPV's DSP has a second core of its own, the CLA. It isn't the safety CPU (checked on DSP `1C`):

- **The CLA does something else:** the fast control loops. Its code never touches a serial port or the safety CPU's frame 📖.
- **It wouldn't need a serial port.** It shares memory with the main core, and that is how the two exchange values 📖.
- **The port goes off the chip.** SCI-C is set up with its internal loopback off, and is routed to two pins 📖.
- **The emulator runs both cores, and neither makes the frames.** With nothing on SCI-C the DSP raises E017 and stops ✅.

A second main core (CPU2) is unlikely too 🟡. The `375` chip may have one, but the `075` build has the same link, and its chip, the [F2807x](88-dsp-chips.md), has only one main core as far as we know.

So it is outside the DSP chip. Whether it sits on the same board isn't known ❓.

## Connections

```
   grid voltage ----->+------------+                       +-------------+                +-----------+
   4 temperatures --->|  M8        |  'T' frame, 30 bytes  |  DSP        |  telemetry     |  ARM "M3" |
   relays? trip? ·····|  safety CPU|---------------------->|  SCI-C      |--------------->|           |--> Modbus,
                      |            |<----------------------|             |  faults, temps |           |    display
                      +------------+  'D' frame, 30 bytes  +-------------+                +-----------+
```

- **One link is proven: to the DSP.** SCI-C, about 9600 baud, 8N1. On the 18kPV it is pins **GPIO62 (in) and GPIO63 (out)** 📖 (`1C` and `2B`; which signal is which is from TI's pin table, by memory).
- **From DSP `18` on, GPIO68 toggles at each good frame** 📖. ❓ What it is wired to isn't known. A LED or a watchdog would fit.
- **No link to the ARM is known.** The ARM hears of it only through the DSP.
- **Its inputs** must include a grid voltage and four temperature sensors, since it reports them. Whether it has its own voltage divider or shares the DSP's isn't known ❓. It matters: with a shared one, E027 can't catch a bad divider.
- **Dotted = not known.** Whether it can block the relays or the power stage directly can only be answered on a board.

## What it sends

30 bytes, high byte first, CRC-16 (the Modbus one) over the first 28, also high byte first. 18kPV `1C` and `2B`, XR 60 `09`:

| byte | what | goes to |
|---|---|---|
| 0 | `T` | |
| 1 bit 3 | "I receive nothing from the DSP" | **E031** ✅ |
| 1 bits 0-2 | up to DSP `1C`: copied into fault bits 28-30 📖, and with all three set E030 came up ✅. Ignored from `1E` on 📖 | |
| 2-3 | temperature, 0.1 °C: LCD T1, transformer | IR 65 ✅ |
| 4-5 | temperature: LCD T2, inverter board | IR 66 ✅ |
| 6-7 | **grid voltage**, 0.1 V | compared with the DSP's: **E027** ✅ |
| 8-9 | another AC value, probably the frequency 🟡 | only a debug command on the DSP's text port 📖 |
| 10-11 | a temperature on the older families. Not used here | the same debug command. No input register moved ✅ |
| 12-13 | temperature: LCD T0, low-voltage board | IR 64 ✅ |
| 14-15 | temperature: LCD T3, high-voltage DC board | IR 108 ✅ |
| 16 | status byte. Only bit 0 is passed to the ARM, in telemetry block 4 📖 | ❓ all bits set changed no input register from 0 to 186 ✅ |
| 17-27 | never read 📖 | |
| 28-29 | CRC | |

Where the sensors sit is from the LCD ([temperatures](wiring/ARM-UART5-dongle/topics/temperatures-fans.md)).

**Other families** 📖:

- `S`: the same up to byte 11, with the third temperature in 10-11 and the status in byte 12. So there are three temperatures.
- `A`: the same up to byte 13, four temperatures, status in byte 14.
- Three-phase: 40 bytes. Bytes 2-7 are the three grid voltages, each compared. The rest isn't decoded.

**How often** it sends isn't known ❓. It must be more than about once a second: at one frame per 1.0 s the 18kPV ran without a fault, at 1.3 s E017 came and went ✅.

## What it gets

The DSP sends 30 bytes every 108 ms, whether it hears anything or not ✅: `44 20 01 00 …` and the CRC.

| byte | what |
|---|---|
| 0 | `D` |
| 1 | operating state, the same code as IR 0 (`20` = charging from the grid) |
| 2 | two bits, probably the state of the grid relay 🟡 |
| 3-27 | 0 |

**The DSP sends no measurements.** So the safety CPU can't compare voltages itself. The DSP does that, and the safety CPU only supplies the second opinion. It could use the state and relay bits to check that the
grid relay is where it should be, but that is a guess ❓.

## Faults

| fault | LCD name | comes when | goes when |
|---|---|---|---|
| **E017** | M8 Tx failure | **silence:** 11 rounds of 108 ms without a frame. ✅ 0.98 s in one run. **Damage:** 11 bad CRCs in a row, however long that takes ✅ | the next good frame ✅ |
| **E031** | M8 Rx fault | bit 3 of byte 1 in a single frame ✅. XR 60 from DSP `09`: only after 10 good frames, and not while stopping for an update 📖 | the next frame without it ✅ |
| **E027** | Inconsistent | the two grid voltages differ by **more than 50.0 V in 200 frames** ✅. Under 20 V sets the count to 0 at once; between 20 and 50 V it stands still ✅ | 200 frames under 20 V ✅ |
| **E025** | Temperature fault | 6 frames with a sensor too hot (5 °C above the start of derating) or below -40 °C 📖. ✅ T1 at 125 °C, T2 at 85 °C | 6 frames back in range 📖 |

In Modbus they are bits of [IR 60/61](wiring/ARM-UART5-dongle/topics/faults.md): 17, 31, 27 and 25. Nothing latches.

- **E027 is slow.** It took 39.7 s at a frame every 200 ms, and 19.9 s at every 100 ms ✅. The real time depends on the unknown frame rate. It catches a drifting or broken sensor, not a fast event.
- **E027 is only checked while the DSP is synchronised to the grid** 📖. Off grid, 240 V against 0 V gave nothing in 30 s ✅. A waiting parallel slave isn't checked either 📖. Both exceptions came with DSP `10`.
- **E027 can be switched off: HR 110 bit 11**, from DSP `0E` on. With it on, 140 V of difference for 45 s gave no fault ✅. Leave it alone.
- **Temperatures also reduce power** before they give E025: battery charge and discharge, feed-in and grid charging all have a limit that follows them 📖.
- **No warning (IR 62/63) comes from it.** The manual's advice for E017, E027 and E031 is to restart, then ask the supplier. There is nothing a user can set or clean.

### What the unit does then

18kPV App `1B` with DSP `1C`, charging from the grid ✅:

| | |
|---|---|
| The bridge | stops as soon as the fault bit is set (same 5 ms step, E017) |
| IR 0 | 1, fault |
| Grid relay | **stays closed**, so the loads run on from the grid. The DSP leaves these faults out of the list that opens it 📖 |
| Off grid | **the output goes dead** (tried with E017 and E031) |
| When the cause ends | the fault clears, and it is back on grid within about 8 s in these runs, with HR 23 and 24 at 5 s. With the default of 300 s it would take longer |

XR 60, App `07` with DSP `09` ✅: E031, E027 (after 40 s at 200 ms a frame) and damaged frames (E017) stop it the same way. **Silence doesn't:** it goes on with the last temperatures ([Q147](31-factory-quirks.md)).

### For anyone watching over Modbus

- **IR 64-66 and 108 are the safety CPU's.** If all four stand perfectly still for minutes on an XR 60 under changing load, its safety CPU may be silent 🟡.
- **Its grid voltage isn't on Modbus.** IR 12 is the DSP's own measurement. So a difference between the two can't be seen before E027 comes.

## Models without one

**The fault codes are shared by all models, so their names mislead.** The same bit means something else where there is no M8.

| | 6000XP | 12000XP |
|---|---|---|
| E017 | the **PV controller** is silent ✅ ([docs/95](95-6000xp-linked-emulator.md)) | set by the ARM only. Its screen calls it `ComLossMppt`. ❓ What triggers it isn't known |
| E031 | LuxPower's manual: "DSP&M8", like E017 | `MpptLossCom` on the screen. DSP `09` never sets it 📖 |
| E027 | not looked for | DSP `09` never sets it 📖. The manual doesn't list it |

LuxPower's first 6000XP manual writes "DSP&M8" for E017 and E031, though the chip there is an STM32G0 with the PV controller's firmware. So "M8" looks like a name for the third processor's place, taken over from the older hybrids 🟡.

**The 12000XP's ARM gets its telemetry from the DSP directly.** Both images were booted and joined that way, and nothing else was needed ([ARM-USART2](wiring/ARM-USART2-safety.md)) ✅. "The safety CPU's own sample" in our 12000XP register tables
(IR 1, 2, 12, 15 and others) is from before that and **is most likely wrong**: those are the DSP's values.

## Slave Ver, HR 9

The Modbus PDF calls the low byte of HR 9 the redundant CPU's version. What we see:

| model | HR 9 low |
|---|---|
| 6000XP | the PV controller's version, `1C` ✅ ([docs/96](96-6000xp-pv-controller-emulator.md)) |
| 12000XP | always 0 |
| 18kPV | 0 in emulation. The DSP ignores bytes 17-27 of the frame, so **a version sent there wouldn't get through** 📖 |

🟡 So this is the version of the *first of three* processors in a name like `ccaa-1C1212`. On the LSP 100K that place belongs to a second TI DSP: its three files are `0C....`, `..11..` and `....0D`, and the first and last are both C28x code 📖.

## Corrections to older docs

[docs/29](29-safety-cpu.md) read DSP `22` (the 20250409 build) without names. The same code has since been rebuilt to the word, which shows what those functions are:

| docs/29, docs/30 said | it is |
|---|---|
| `FUN_0009DFFD` and `FUN_0009DFE6` are median voters | the **largest** and the **smallest** of three numbers, used mostly for temperatures. **Nothing votes** |
| `FUN_0009EE09` compares samples with `200` / `0x96` | the temperature check for E025 |
| Bit `0x200` of `DAT_00012318` is the mismatch | that word is the fault word, and the bit is E009, parallel master lost. The mismatch is bit 27 |
| `FUN_00098507` lets the inverter run only if the two agree | it looks at four parallel faults: E008, E009, E015, E029. The safety CPU's faults stop the unit in the state machine, like any other fault |
| It samples the grid windows (`0x2D0`, `0x30C`, …) | those are the DSP's limits. Nothing shows what the safety CPU checks for itself |
| It reports to the ARM over USART2, with mode, PV and grid values | the frames on USART2 are the DSP's (12000XP, 6000XP). No link to the ARM is known |

What stays: the port, the first byte and length of the frames, E027 as a comparison of two processors, and E017 for a silent link.

## How this was found

- **Reading:** the DSP sources in the private `lxp-factory` that compile to the factory's words, all 18kPV versions `09` to `2B`. In `1C`: receiver `0x9b79d`, comparison `0x9b742`, fault word `0x10432`, mismatch count `0x119bd`.
- **Running:** [`dsp18k_link.py`](../tools/dsp18k_link.py) and [`dspxr_link.py`](../tools/dspxr_link.py), with a local change that sets single bytes of the safety CPU's frame or damages its CRC. That change isn't in the repo.
  Two of these have a test: a silent safety CPU on the [18kPV](../tests/test_18kpv_link_factory_only.py) and on the [XR 60](../tests/test_xr60_link_factory_only.py).
- **Searching:** a pattern search for the comparison and the first-byte check, over every DSP file in the archive. The same firmware can be in it more than once, packed and unpacked.

## Open

- ⬜ **A photo of the 18kPV or XR 60 control board** would settle the part, and perhaps the relay question.
- ⬜ **A logic analyser on that link** (9600 baud, idle high): the frame rate, bytes 8-11 and 16-27, and what the status byte says.
- ⬜ Can it open the relays or stop the bridge by itself? That decides how bad Q147 is.
- ⬜ What bit 0 of its status means, and what the ARM does with it.
- ⬜ What raises E017 on a 12000XP.
- ⬜ Correct the 12000XP register notes that name the safety CPU as the source.
- ⬜ Tests for E027 and E031, with the frame's bytes as inputs of the bench.
