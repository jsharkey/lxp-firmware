# Every dongle register on every firmware version we have

Some registers move, change their unit or mean something else when the inverter's firmware is updated. We found cases one at a time, each after
a confusing report ([docs/68](68-ocp-trip-counter.md) is one). This note compares every register the dongle can reach on every archived
version of all five models, and says how that was proven.

**The results are in [by firmware version](wiring/ARM-UART5-dongle/generated/by-firmware.md)**, one table per model, and in
[`registers.json`](wiring/ARM-UART5-dongle/generated/registers.json) under `models.<model>.versions`. The [heatmap](wiring/ARM-UART5-dongle/generated/HEATMAP.md) shows
them as colors. This note holds the short list, the method and its limits.

Marks: ✅ ran in an emulator or was compared by running both images' code, 📖 read in the code only, ⚠️ open.

## Short answers

- **Most registers never change.** On every model, the everyday readings (PV, battery voltage and charge, grid voltage, the energy counters)
  keep their number and unit on all versions, apart from the ones below.
- **A client needs both version numbers.** HR 9's high byte is the App (ARM) version, and decides which number holds what, its unit and what a
  write accepts. HR 10's low byte is the DSP version, and decides what many settings really do. The GridBOSS has no DSP image.
- **The changes that give a wrong number, or write a wrong setting.** The full list is longer:

| model | register | from | what changes |
|---|---|---|---|
| 18kPV | IR 67, 151 | App `0x26` | the OCP trip count moves from IR 67 to IR 151, and IR 67 becomes a battery temperature ✅ |
| 18kPV | HR 115, 134 | App `0x25` | the unit goes from 0.01 Hz to 0.001 Hz ✅. A client that doesn't check writes a tenth of what it means |
| 18kPV | IR 170 | App `0x0E` | from 0.1 W to 1 W ✅ |
| 18kPV | IR 24, 114, 170 | App `0x1E`-`0x21` | in a parallel system, the group's power divided by the number of units, not this unit's own (IR 170 ✅, the others 📖) |
| 18kPV | IR 13 | App `0x17` | the two bytes swap places ✅ |
| 18kPV | IR 105, 106, 139-152 | App `0x0D`-`0x18` | other quantities. The arc-fault names of the Modbus PDF hold only on `0x0A` (partly 📖) |
| 18kPV | HR 203 | App `0x0E`, `0x1F`, `0x27` | the same number loads another grid standard ✅ |
| 18kPV | HR 180 | App `0x2A` | read-only: writes are acknowledged and ignored ✅ |
| 18kPV | HR 231 | App `0x1E`, `0x2A` | first another variable, then a read-only copy of HR 90 ✅ |
| 18kPV | HR 110 bit 14 | DSP `0x26` | the off-grid mode moves to HR 226 bits 11-12 📖 |
| 12000XP | HR 176 | App `0x07` | from W to 0.1 kW ✅. It has no effect before DSP `0x09` 📖 |
| 12000XP | HR 177 | App `0x07` | the maximum and default go from 18,000 W to 15,000 W ✅ |
| 12000XP | HR 228 | App `0x07` | **don't write it on older versions**: only the low byte is stored ✅, which blocks lithium charging 📖 |
| 6000XP | HR 176 | App `0x12` | from W to 0.1 kW ✅. It has no effect before DSP `0x12` 📖 |
| 6000XP | IR 98 | App `0x0C` | from 0.01 A to 0.1 A ✅ |
| 6000XP | HR 24 | App `0x0D` | from a percentage to the reconnect time ✅ |
| 6000XP | HR 228 | App `0x10` only | the 12000XP's fault: only the low byte is stored ✅ |
| XR 60 | IR 150-152 | App `0x07` | the arc-fault count moves from IR 150 to IR 152, and 150 and 151 become something else (📖 for 150 and 152) |
| XR 60 | IR 5026, 5056, 5086, 5116 | App `0x08` | the high byte is a letter of the pack's name, no longer the pack number ✅. A client that sorts packs by it mixes them up |
| XR 60 | HR 65 | App `0x08`, DSP `0x0B` | the discharge power limit in % no longer does anything ✅ |
| XR 60 | HR 223, 242 | App `0x08` | new defaults, 113.0 V and 7.0 V, after a reset only. The update keeps stored values ✅ (an earlier version of this line said the opposite, [docs/31](31-factory-quirks.md) Q127) |
| GridBOSS | IR 567-599 | App `0x13`, `0x14` | at IR 132-166 on `0x11` 📖, one number higher on `0x13` ✅, and at their final numbers from `0x14` ✅ |
| GridBOSS | HR 321, 2099 | App `0x14` | the busbar limit goes from 0.1 A to 1 A ✅ |

- **From App 0x08, the XR 60 stores a setting 15 to 30 minutes after the write** ✅. It acts at once, and a restart by Modbus stores it first, but a power
  cut before that loses it.
- **From App 0x1E, some 18kPV settings are locked** ✅. HR 17-19 and 170 refuse a normal write. HR 0 bits 5-7, HR 1 bits 3, 8, 14 and 15,
  HR 2-6 and the record-clear commands of HR 11 are worse for a client: the write is acknowledged and nothing changes. Read such a register
  back after writing it.
- **Two builds can have the same version number.** 18kPV App `0x21` has three builds and 6000XP App `0x0B` has two that behave differently.
  On the 18kPV, IR 147's high byte tells the App builds apart, and its low byte the DSP builds. On the 6000XP nothing does.

## What was compared

| model | App versions (HR 9 high byte) | DSP versions (HR 10 low byte) | reference |
|---|---|---|---|
| 12000XP | 03, 04, 05, 06, 07 | 03-09 | App 07 |
| 18kPV family | 0A, 0D, 0E, 10, 11, 13, 16, 17, 18, 19, 1B, 1C, 1E, 1F, 20, 21, 23, 25, 26, 27, 2A | 09-2B, and the separate 04 line; both chip variants | App 1B |
| 6000XP | 0A, 0B, 0C, 0D, 10, 12, 14, 15 | 0A-0E, 11, 12, 14, 15 | App 12 |
| XR 60 | 06, 07, 08 | 08, 09, 0B | App 07 |
| GridBOSS | 11, 13, 14, 16 | none | App 16 |

The image names are in [`data/versions/`](wiring/ARM-UART5-dongle/data/versions). Encrypted releases were decrypted and hold the same code as
the plain ones. A version that isn't listed wasn't in the archive. When a change falls next to such a gap, the table says which older version is
still known to have the old behavior.

## How it was proven

Two versions keep the same variable at different RAM addresses, so equal addresses prove nothing, and a register that moved is easy to miss.

1. **Match the code.** `tools/regver.py` matches the functions of two versions by their instructions, without the addresses. Where
   two matched functions touch RAM, they show which address in one version is which in the other. The code that fills the registers has no
   say in this, so a register that moved can't vouch for itself.
2. **Run both.** The same random values go into both versions' RAM, each at its own addresses. Each image's own register code then runs in an
   emulator, and all registers are compared, 12 to 150 times per pair. A different answer means another variable, unit or condition.
3. **Follow the data in.** Marked DSP and battery frames go through each version's own parser, and the functions that fill the variables are
   compared: the same instructions, run side by side, or read.
4. **Write everything.** Each image is booted with its factory settings and gets write frames for every register. That gives the exact
   accepted values, the default, and every other register that a write changes.
5. **The DSP side** is compared by reading the decompiled code: which frame byte each setting arrives in, and which functions use it. For
   the XR 60 the frames were run too.

**Checked twice.** The first pass was split over six agents, by model and register type. The register comparison (steps 1 and 2) was then
repeated for every neighbouring pair with the final tool, and its differences compared with their lists. So was step 4, except for the
6000XP before App `0x10` and the XR 60, where the final tool doesn't know the write handler. That second pass added HR 231 and one step of HR 22 on the
18kPV. The conditions and meanings of a value, and the DSP side, were spot-checked only.

**A false alarm, for the record.** The tool first reported that IR 197-204 trade places on the 12000XP at App `0x07`. They don't. One
marked DSP power word at a time gives the same register on all five versions ✅. The tool had lined up a row of alike instructions one off.

**What the proof column means:** `emulated` ran the image's own code, `static` was read in the code, and `inferred` is a conclusion.

**Every register is accounted for.** `tools/dongle_data.py --check` fails if a register that a model uses is neither listed as changed, nor as
the same, nor as open.

## Limits

- ⚠️ **No real unit was used.** The unit's own bootloader, power stage and battery aren't part of an image.
- ⚠️ **The 12000XP, 6000XP and 18kPV DSP results are static.** Delays there are counted in passes of a task, not seconds.
- ⚠️ **Limits were tested from the factory state.** Where a limit follows another setting, the table says so when we know it. [docs/78](78-setting-dependencies.md) has since run that search on every version.
- ⚠️ **Which App ships with which DSP** isn't in the images. Some results assume the pairs that the file dates suggest.
- **Battery brands.** The decoders of the less common battery protocols were read, or not compared at all.
- **What isn't proven** for a model is at the end of its section in [by firmware version](wiring/ARM-UART5-dongle/generated/by-firmware.md).

## Corrections to earlier docs

- **18kPV IR 146-150 and 152** had the Modbus PDF's AFCI names. Those hold only on App `0x0A`. Our reference version has something else there.
- **18kPV IR 19** isn't a measured power factor: it is the one the DSP is told to keep, at most 2000 from version `0x0E` on ✅.
- **18kPV HR 110 bits 12-13** are part of the grid CT ratio from DSP `0x1F` 📖, not a ratio for a PV CT.
- **18kPV faults 28 and 30 and warnings 15 and 30** depend on the DSP version ([faults](wiring/ARM-UART5-dongle/topics/faults.md)) 📖. That
  settles W030, where the screen and the manual disagreed.
- **6000XP IR 123 and 124** are a seconds counter and status bytes, as on the 12000XP, not generator power and energy 📖.
- **6000XP serial number (HR 2-6):** it can be written, but only with all five registers in one write ✅.
- **GridBOSS App 0x14** wasn't available to [docs/62](62-gridboss-iaab.md). It has the layout of `0x16`, and the load shedding and separate SOC
  options that we dated to `0x16` began there ✅.
- **XR 60 IR 77 bit 1** is always 0 on App `0x07` ✅, and works again from `0x08` ✅. [docs/64](64-xr60-input-registers-traced.md) had set the flag behind it by hand.

## Rerunning it

```bash
export REGVER_DIR=...   # img/, refs/ and dec/ of the images, outside the repo
python3 tools/regver.py regs   lux0860 lux1078     # every register of 18kPV App 1B against 1C
python3 tools/regver.py limits lux1313 lux1319     # every setting of App 23 against 25: shows the HR 115 and 134 units
```

The tool gives false alarms, so check a difference before you believe it. A register that shares a word with another can show as `CHANGED` on a few
trials, and IR 76 and 142 always do. A row of alike stores that differ only in their offset can show as `MOVED`. `UNPROVEN` means that no
code outside the register code uses the variable. One marked frame, or reading who writes the variable, settles it.
