# 62 — GridBOSS (IAAB): a first look at its Modbus registers against the 18kPV

**Question.** Is the EG4 GridBOSS worth adding as another device, and how close are its registers to the ones
documented under [`wiring/ARM-UART5-dongle/`](wiring/ARM-UART5-dongle/registers.md)?

**Short answer.**

- ✅ **Good candidate.** The ARM images are unencrypted, share the 18kPV's App layout, and their register code runs in
  `tools/arm_sim.py` unchanged.
- ✅ **Holding registers 0-223 are the inverter's settings block.** 170 of the 200 registers that both images serve below
  HR 246 sit at the same offset in the settings struct.
- ✅ **Input registers 0-131 are a different map.** The numbers are the same, the quantities aren't.
- ✅ **HR 224-322 are smart-port settings**, and collide with what the inverters serve there. HR 2002-2100 serve the same
  settings at numbers that don't collide with any register we have documented.
- ✅ **Every register the image serves is now documented.** Of the inverters' settings block, the GridBOSS acts on HR 24, 29-53, 177, 194-198, 203, 205 and four single bits; the rest is
  [left over](#which-shared-settings-does-the-gridboss-use).
- ✅ **The settings and readings that the manual's Monitor Center chapter shows rate high** ([rule](wiring/ARM-UART5-dongle/provenance.md#monitor-center-documents-owner-decision-2026-12)).
- ✅ **Other owners' live readings confirm** the leg voltages, the backup and port 1 currents, nine energy counters and the clock
  ([rule](wiring/ARM-UART5-dongle/provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)). ⬜ We have not read a real unit ourselves.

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
- HR 7-8 read `IAAB`, HR 9 the version in its high byte (`0x16`, `0x13`). HR 19 boots to 50.
- The vendor's changelog pairs IAAB-16 with inverter firmware FAAB-2525. It bases IAAB-16 on IAAB-13.

**The two versions mostly agree.** Both serve the same 285 RAM-backed holding registers below 500 and the same 93 input registers below 500.
All 269 holding registers that live in the settings struct have the same offset in both. ⚠️ **IR 555-599 are shifted:**
each value is one register higher on IAAB-13, because it writes one more zero register before them ([Q43](31-factory-quirks.md#q43--gridboss-ir-555-and-up-move-by-one-between-versions)). HR 2103-2107 work on IAAB-16 only.

## 2. Method

1. The handlers were found by structure: the function-code dispatch, then the callees that fill a byte buffer, as on the
   18kPV (`sub_0803ab14` / `sub_0803c170` in `FAAB-1Bxx_20240528_App`).
2. Each serializer was called in the emulator with every RAM read attributed to the register written next, the method of
   `tools/reg_ram_trace.py` (18kPV bank mode).
3. Holding registers were compared by offset from HR 0's address: `0x2000A3E8` here, `0x200088EC` on the 18kPV.
4. Func-06 writes of 27 values per register went through both images' write handlers.
5. Input scaling was read by seeding the source RAM with 1000, -1000 and 123456.

Most scripts were throwaway. [`tools/gridboss_regs.py`](../tools/gridboss_regs.py) keeps the register → RAM map and the list of
every reader, for both images.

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
| 2000-2107 | 99 of the 108 serve the same RAM as a lower register (below), and HR 2101-2107 are new settings. `FAAB-1Bxx` has no such block; newer FAAB images weren't checked |
| 4097-4137 | 41 calibration gains, from struct offset `0x160` up ([GB-HR4097_4509](wiring/ARM-UART5-dongle/GB-HR4097_4509-calibration-service.md)) |
| 4500-4509 | manual control of the relays and outputs, same file. HR 4501-4509 read output pins, which our first scan of RAM reads missed |

**The three exceptions below 224:**

| HR | here | 18kPV |
|---|---|---|
| 19 | device type 50, with a brand code × 512 on top | the device type combined with bits of HR 1 |
| 20 | byte at struct `+0x1B2`, accepts 0-255 | PV input mode at `+0x18`, accepts 0-7 |
| 177 | same offset, one byte, tested values accepted up to 255 | same offset, one word |

⚠️ **HR 20 must not be written with inverter code.** The community map (section 6) calls it the smart-port mode, two bits
per port, and the firmware confirms it. Authoritative:
[GB-HR020](wiring/ARM-UART5-dongle/GB-HR020-SmartPortMode.md).

**Not served here but served on the 18kPV:** HR 137, 200. (An earlier version of this note listed HR 9 too. It is served, but as a constant, which our
scan of RAM reads missed. HR 11 is a constant 1.) **Unserved on both** (12000XP/6000XP features): among others
HR 145-157 and 162-168.

**Write limits.** 179 of the 200 shared registers accepted the same subset of the 27 test values. Below HR 224 the ones
that differ are HR 20, 120, 177, 195, 197, 204, 221 and 223. HR 120 keeps the same offset but accepts only 0-255 values
here.

### Which shared settings does the GridBOSS use?

**Used:**

| HR | what the GridBOSS does with it |
|---|---|
| 24 | waits this long before it reconnects to the grid |
| 29-53 | its own grid voltage and frequency protection |
| 110 bit 2 | micro-grid: widens the frequency limits |
| 170 | relay override, in the factory test only |
| 177, 198 | passed to the inverters over CAN |
| 179 bits 5, 9, 10 | trip-time unit; SOC or voltage control for the generator and AC couple, and for smart loads |
| 194-197 | generator start and stop |
| 203, 205 | reload the grid limits from a table |

HR 0, 1, 12-15, 17-20, 111 and 123 are used too. **Everything else from HR 16 to HR 223 is `n/a (inherited)`**, on this evidence (the
[never-used bar](wiring/ARM-UART5-dongle/provenance.md#never-used-fields-owner-decision-2026-12)):

1. **Direct readers.** `gridboss_regs.py users` lists every load from the register's RAM, in both images. What is left after the serializer, the write handler, the defaults and the start-up checks is the table above.
   For HR 110, 120 and 179 each reader's bit mask was read as well.
2. **Pointer readers.** `gridboss_regs.py ptrs` lists the 17 call sites on IAAB-16 (24 on IAAB-13) where an argument register holds an address in the block. On IAAB-16 they are the serial-number copies, the config save and
   checksum, the Modbus write, and calls where the address is only left over in the register. None copies settings to another module.
3. **No DSP, and CAN checked instead.** The GridBOSS has no DSP to send settings to. Nine functions between `0x0802F400` and `0x08030200` send CAN frames. The only settings they read are HR 20, 177 and 198.
4. **Side-effects of a write.** About 660 values were written to each register in emulation, with every changed byte of RAM recorded. This is what found HR 110 bit 2, HR 203 and HR 205, whose readers are in the write
   handler and look like housekeeping. The same runs give the ranges and defaults in the `## GridBOSS` tables.
5. **No screen.**

- **Defaults** are those of a 240 V, 60 Hz US unit: the grid-standard loader (`0x0801AA60`) and the defaults writer (`0x0801A350`), run in emulation.
- **What could still be wrong:** a read through an address the scan can't work out. Nothing suggests one.

### HR 224-322, the smart ports

Decoded since this note was first written. Authoritative:
[GB-HR224_322](wiring/ARM-UART5-dongle/GB-HR224_322-smart-ports.md).

| HR | what |
|---|---|
| 224-228 | generator: SOC/voltage control, remote start, warm-up, cool-down, auto turn-off |
| 229 | port enables, grid always on, shedding |
| 230-253 | smart load and AC couple thresholds |
| 254-269 | shedding mode: PV power and its own thresholds |
| 270-293 / 294-317 | smart load / AC couple time windows |
| 318-322 | nominal frequency, unknown, restart request, busbar rating, save mask |

### HR 2000-2107, the same settings again

| HR | serves the same RAM as |
|---|---|
| 2002 | HR 20 |
| 2003-2098 | HR 224-319, in order |
| 2099 | HR 321 |
| 2100 | HR 320 |
| 2000, 2001, 2101-2107 | nothing lower; see [GB-HR2000_2107](wiring/ARM-UART5-dongle/GB-HR2000_2107-smart-load-options.md) |

- **Writes reach the same storage.** For 87 of the 99, the boot state accepts a nonzero test value on the lower register.
  Writing it at the alias then shows at both numbers for 86.
- **The odd one is HR 2032**, which refuses every value its twin HR 253 accepts
  ([docs/31 Q37](31-factory-quirks.md#q37--gridboss-hr-2032-refuses-every-write)).
- **HR 322 has no alias.**

This block gives the port settings, HR 20 included, numbers that mean nothing else in our map.

## 5. Input registers

93 registers are served in IR 0-131 and 64 in IR 500-599.

Shape and scale are proven in the emulator. **IR 0-130 are traced** to their sources
([GB-IR001_025](wiring/ARM-UART5-dongle/GB-IR001_025-voltages-currents.md),
[GB-IR026_041](wiring/ARM-UART5-dongle/GB-IR026_041-powers.md),
[GB-IR042_119](wiring/ARM-UART5-dongle/GB-IR042_119-energy.md),
[GB-IR120_130](wiring/ARM-UART5-dongle/GB-IR120_130-status-frequency.md)). The community map's names hold, except that its "L1" energies are
both legs together and it lacks the generator's, and it doesn't list the faults, warnings and source at IR 122-126.
IR 500-599 hold the relay states and the inverter's battery and PV values ([GB-IR500_599](wiring/ARM-UART5-dongle/GB-IR500_599-diagnostics.md)).

| IR | firmware | meaning (community map) | the same numbers on an inverter |
|---|---|---|---|
| 0 | byte | — (always 0) | State |
| 1-9 | words, raw | voltages, 0.1 V: grid, UPS, generator, then L1/L2 of each | Vpv1-3, Vbat, SOC, Ppv |
| 10-25 | words, raw | currents, 0.1 A: grid, load, generator, UPS, ports 1-4, L1/L2 each | battery power, grid V/Hz, EPS |
| 26-41 | signed 32-bit ÷ 10 | power, W: grid, load, generator, UPS, ports 1-4, L1/L2 each | grid power, daily energy, bus voltage |
| 42-67 | even registers only | daily energy, 0.1 kWh | lifetime energy, faults, temperatures |
| 68-119 | 32-bit pairs, low word first, every other pair | lifetime energy, 0.1 kWh | running time, BMS |
| 120-121 | bytes | — (always 0) | bus, generator |
| 122-125 | two 32-bit words | — (ours: fault bits, warning bits) | generator |
| 126-127 | bytes | — (ours: selected source, factory test) | generator, EPS L1/L2 |
| 128-130 | words, raw | frequency, 0.01 Hz: PLL, grid, generator | EPS L1/L2 |
| 131 | byte | same RAM as HR 20 | EPS L1/L2 |
| 500-599 | mixed | — (ours: relay states, counters, battery and PV data) | IR 521-598 [extended block](wiring/ARM-UART5-dongle/IR521_598-extended-block.md) on the XPs |

**Corrections to the community map, for this image:**

- **L2 energy is always 0.** The serializer reads no RAM for the odd registers in 43-67, nor for 70-71, 74-75 and so on to
  118-119. The map lists those as the L2 half. The registers that are served hold L1 + L2.
- **IR 105-108 are energy words**, not smart-port status: 105 is the high half of a 32-bit value, 106-107 are 0, and 108 is
  a low half. No read path in this image serves a port status there. IR 131 serves the HR 20 byte.

## 6. Outside source

The names marked "community map" come from the MIT-licensed package `pylxpweb` 0.9.40 on PyPI
(`registers/gridboss.py`, `constants/registers.py`), which credits live units and the vendor's cloud API. We found no
vendor Modbus document for the GridBOSS. Rate a name resting on this alone no higher than low or medium.

Its sister projects [`eg4_web_monitor`](https://github.com/joyfulhouse/eg4_web_monitor) and [`pylxpweb`](https://github.com/joyfulhouse/pylxpweb) also hold live results from other people's units. They agree with our trace:

- **IAAB-1600, read against the vendor's cloud:** IR 1, 2, 4-7, 16-19, 32 and 33 match, nine energy counters match, and the grid power follows IR 26/27.
- **IAAB-1300, written over Modbus and seen in the cloud:** HR 229's enable, grid-always-on and shedding bits, HR 2101 bits 1-4, the SOC pairs with start in the low byte, HR 254-257 at 0.1 kW.
- **An owner's unit, firmware not stated:** HR 194/195 read 400 and 560 where the site shows 40 and 56 V, and HR 196-198, 226 and 228 followed changes made on the site one to one.
- **Defaults on a real unit** equal our emulated ones for HR 23-53: 300 s, 220.0-252.0 V, 59.50-60.10 Hz, 211.2-264.0 V, 58.50-61.20 Hz.

**They count, on strict terms** ([live-report rule](wiring/ARM-UART5-dongle/provenance.md#live-reports-from-other-owners-units-owner-decision-2026-12)): the reading must have been compared with the site's own value, and the match
must not be chance. The defaults above don't qualify, since a default matching a default proves little.

### The CAN link to the inverters

Read on both ends: IAAB-16 (`0x08030794`) and the 18kPV control DSP `fAAB-xx25_Para375_20250925`, where the parallel bus is **CAN-B** (`0x4A000`). Not captured on a wire.

| ID bits | content |
|---|---|
| 0-11 | from the sender's serial number |
| 12-15 | unit number |
| 16-19 | sender: 1 master or single inverter, 2 other inverter, 4 GridBOSS |
| 20-23 | frame number |
| 24-27 | class: 2 live data, 3 addressing, 4 settings and battery, 5 other |

Eight data bytes, four little-endian words. What each register takes from it is in [GB-IR500_599](wiring/ARM-UART5-dongle/GB-IR500_599-diagnostics.md#the-inverters-side-of-the-link).

## 7. Next steps

**What would raise the ratings further**, in order of value:

1. ⬜ **A capture from a real unit.** One dongle read of IR 0-131, IR 500-599 and HR 0-322, with the app's screens photographed at the same moment, would settle the grid, load and generator
   currents, smart ports 2-4, the smart-port powers and most of IR 500-599. Best done with loads on every port and the generator running. It is also the only route to very high.
2. ✅ **Owner decision: other people's live units count.** Applied: 26 fields went to high. ⬜ The same comparison on a unit with a generator, or with loads on ports 2-4, would lift the matching registers.
3. ⬜ **Owner decision: vendor changelogs and the cloud's parameter names.** They describe HR 2102, HR 2103 and HR 2101 bit 0, which rate low or medium only because no manual does.
4. ⬜ **IAAB-14 or a version after IAAB-16.** Neither vendor server has one today. Settings were compared on two images only, and the IR layout differs between every version we have looked at.

5. ⬜ **Owner decision: inverter firmware as a signal.** The 18kPV's DSP image shows what IR 577, 586 and 587 mean, and backs up IR 122 bit 4, IR 124 bit 6 and the relay bits. Battery
   firmware already counts for medium in the same way ([rule](wiring/ARM-UART5-dongle/provenance.md#battery-firmware-owner-decision-2026-12)).

**Still open in the firmware:**

- ✅ IR 122 bit 4 and IR 124 bit 6: settled from the inverter's DSP image ([GB-IR120_130](wiring/ARM-UART5-dongle/GB-IR120_130-status-frequency.md#fault-bits)).
- ✅ The 18kPV's LCD has nothing to add: one "Grid Boss" setting, one fault and one alarm, and no GridBOSS readings.
- ⬜ IR 577 bits 7, 9 and 15, and which level sets bit 4.
- ⬜ HR 4509's output, and HR 123 bit 1.
- ⬜ The generic tools (`reg_ram_trace.py`, `write6k.py`) don't know this image yet.

**Before an `lxp-esphome` config can use this device**, in order:

1. ✅ **What it may publish.** Its rule 3 takes only high and very high. That now covers the port modes, all smart-port and generator settings, the busbar rating, the voltage, power and frequency of the grid, the
   generator and the backup output, and the battery's SOC and voltage. So do the leg voltages of the grid
   and backup, the backup and port 1 currents, and the energy counters for backup load, import, export and AC-couple port 1. ⚠️ Still medium: the other currents, today's non-backup load energy, the generator's
   and the other ports' energy, smart-port powers and relay states.
2. ✅ **HR 0-21 and the commands.** Serial number, version, clock, address and HR 11 work as on the inverters. ⚠️ Two parts of the shared
   `common/core.yaml` don't fit: the standby switch (HR 21 bit 9) does nothing here, and HR 226 is the generator warm-up time.
3. ✅ **IR 500-599.** IR 579 bits 0-3 are the smart-port relay commands (not feedback), and battery SOC, voltage and PV power are at IR 580-582. ⚠️ On IAAB-13 all of these are one
   register higher, and on IAAB-11 they are at IR 144-147 while IR 500 and up return junk, so a config must
   [check HR 9](wiring/ARM-UART5-dongle/GB-IR500_599-diagnostics.md#which-layout-a-unit-has) or support IAAB-16 only.
4. ✅ **HR 2101-2107.** HR 2101 is the manual's `Smart load based on`, plus the busbar switch.
5. ✅ **Used or inherited, for HR 0-223.** [Settled](#which-shared-settings-does-the-gridboss-use). ⚠️ Never expose HR 203, HR 205, HR 110, HR 320, HR 2100 or HR 4097 up: they change the grid protection, restart
   the unit, or alter its calibration.

**Corrected here in 2026-12:** HR 320 was read as a clear-energy command (it restarts the unit), the relay bits of IR 578/579 as feedback (they are the command), and medium was called the ceiling for this device.
