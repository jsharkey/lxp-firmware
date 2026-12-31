# The 18kPV's move to the new flash layout (`1E`): what it gives, and whether it was offered

From App `1E` on, the 18kPV's App sits at another place in a larger flash. An owner on `1C` or older can only go up through a chain of updates, and not back.

- **What does it give?** Room and speed. The old space was full, and nearly everything added since late 2024 was built in the new one.
- **Was it offered for the 18kPV?** Yes ✅, by EG4 since November 2024, and its server still sends units on the old layout up to the newest release.
- **What to watch out for?** The last file of the chain was missing from EG4's list on 2026-12-29, and `1E` itself has bugs that `1C` doesn't.

Nothing here was tried on a real unit. The change log's own proof for each version is in the [18kPV change log](changelog/18kpv.md).

Marks: ✅ measured, or seen in a server's answer or EG4's own papers, 📖 read in code, 🟡 inferred, ⚠️ open.

## What the new layout changes

| | App up to `1C` | App from `1E` on |
|---|---|---|
| start address ✅ | `0x0800C800` | `0x08010000` |
| space for the App ✅ | 204 KB | 432 KB |
| used, without filler ✅ | 202 KB in `1C` | 223 KB in `1E`, 277 in `20`, 309 in `23`, 339 in `27`, 372 in `2A` |
| processor clock 📖 | 72 MHz | 120 MHz |
| flash the chip needs 📖 | 256 KB | 512 KB |
| second bootloader 📖 | none | in front of the App, `0x0800C800`-`0x0800FFFF` |

- `1E` as built wouldn't fit in the old space. Some of its features might have, with trimming 🟡.
- 📖 The App has code to replace the second bootloader, but from `25` on such an update can't finish.
- Measured from the `.hex` files: bytes present, without runs of 64 or more `00` or `FF`.

## What came after the move

The room made these practical; none of them is part of the layout itself. Each is described in the change log under its version.

| App | new |
|---|---|
| `1E` | GridBOSS, FlexBOSS 21, low-battery load contact ("dark start"), full WattNode support, main breaker limit (HR 252), right battery current limits for parallel units |
| `1F` | power of a smart load on the generator port (IR 232), a stuck-fan warning that works |
| `20` | time windows for the generator (HR 256-259), AC charge by time and battery level together, writes of several registers (`0x10`) over standard Modbus, a trial SunSpec map |
| `21` | weekly schedule (HR 500-723) |
| `23` | a real SunSpec map from register 50000 |
| `25` | talks to a PV arc-fault board, but an arc raises no warning and stops nothing; a second format for update files |
| `26` | time windows for off-grid mode (HR 269-274), standby when Modbus goes quiet (HR 226 b6, HR 229), charge voltage by battery temperature (HR 226 b13), quick charge countdown (IR 210) |
| `2A` | own power and stop levels for each forced discharge window (HR 275-280) |

## What it costs

- **No normal way back.** `1E` refuses a `1C` file ✅ (run in emulation), and EG4 says the same.
- **`1E` has new bugs:** charge first and forced discharge ignore the set battery voltage (HR 201, 202; repaired in `21`), and the stuck-fan warning never comes (repaired in `1F`).
- **From `20` on, up to `2A`:** one standard Modbus write to any register from 40718 to 41190 can put the inverter in standby and clear HR 179. Don't write there.
- **`23` to `27`** set HR 252, the breaker limit, to 5000 A at every start on most units, which switches it off.
- **The spare copy of the settings** in the chip can't be read any more. It matters only if the settings memory fails.
- **App and DSP must cross together.** With App `1E` and DSP `1C` the generator doesn't start by itself; with an old App, DSP `1E` takes a breaker limit of 50 A. Units in parallel
  must all cross in one go.

**Is it worth it?** For a unit that runs well on `1C`, the main reasons are a GridBOSS, the weekly schedule, SunSpec, or parallel units with a battery each 🟡.

## What was offered, and when

- ✅ **EG4's server** got the two files for the crossing, `EXT2-1C` and `EXT3-CC01`, on 2024-11-18, seconds before the DSP files of `1E`. App `1E` followed on 2024-11-20.
- ✅ **EG4's [release sheet](https://eg4electronics.com/wp-content/uploads/2024/11/ChangeLog-1E1E-Firmware-Benefits-At-A-Glance.pdf)** names the 18kPV, 12kPV and
  FlexBOSS21. It lists "512K Communication Board/MID Support" first, and says that there is no way back. The [forum post](https://forum.eg4electronics.com/community/postid/548/) says the same.
- ✅ **An 18kPV still on `1B1C`** was offered App `27` and DSP `27` by EG4's site in December 2026. The answer also carried `needExtUpdateFirmware: true`. Two 12000XPs got `false`.
- ✅ **LuxPower's servers** offer the same `EXT2` and `EXT3` files (same checksums) for this device type: `server`, `eu`, `sea`, `af` and `ind`. `vn` doesn't.

## The chain

📖 From EG4's older phone app, EG4 Monitor 1.6.4 (`UpdateExtFirmwareActivity`). It goes this way if the App is older than `1D` and the new one is `1D` or later, or if the App
version reads `CC`. It reads HR 244 (version of the bootloader) and HR 245 (flash size in kB), and picks the next file:

| HR 245 | HR 244, low byte | App | next |
|---|---|---|---|
| 0 or 255 | 0 or 255 | any | step 2, `EXT2`: plain App `1C`, which can report both registers |
| 256 | any | any | stops with `unSupportFlashVersion256` |
| 512 | 0 or 255 | any | step 3, `EXT3` with version `CC`: the bridge, with the second bootloader |
| 512 | 1-254 | `CC` | step 4, `EXT4` for that bootloader version: bootloader and a complete new App in one file |
| 512 | 1-254 | other | no more steps; the normal update to the newest App and DSP |

- ✅ `EXT2-1C` has the same checksum as LuxPower's `FAAB-1Cxx_20240621`.
- HR 244 and 245 exist from App `1B` on ([change log](changelog/18kpv.md)), so older Apps answer 0 and start at step 2.
- ⚠️ We have no code for the website's own update. The current app, EG4 Connect 3.0.0, has none of these step names in its scripts, so the server may decide there.

## Units that can't cross

The new App needs 512 kB of flash. Some boards of this family may have the smaller chip, which would explain EG4's words "512K Communication Board" 🟡.
⚠️ We don't know whether any 18kPV was sold with one. **HR 245 tells**, on App `1B` or `1C`: 512 is good, 256 means no crossing.

### Who checks the flash size

📖 Only the phone app stops a 256 kB unit. Nothing we found in the inverter's own code does.

| step | check |
|---|---|
| EG4 Monitor 1.6.4 | yes: stops at 256, and sends the bridge only if HR 245 is 512 |
| `EXT2` (App `1C`) | reports only. It reads the chip's size register (`0x1FFFF7E0`) at `0x0801ACAA`, and only the answer for HR 245 uses it (`0x0802D75E`). Its check of a received file (`0x08028A12`) looks at marker words in the file |
| `EXT3`, the bridge's App | for a new second bootloader (`BTLD`) it wants exactly 512 (`0x0801BA5C`). For an App file it checks five markers in the file (`0x08022AEC`), one of them the text `512K` |
| `EXT3`, the second bootloader | no: it doesn't read the size register. It erases and writes `0x08010000`-`0x0807BFFF` (`0x0800DB0A`, `0x0800DBC2`) and stops only if an erase or a write fails. It starts an App by its markers (`0x0800EE38`), of either the 256 kB or the 512 kB kind |

- 🟡 That may be why the chain goes over `1C` first: it still fits 256 kB, and Apps before `1B` can't report the size.
- **If a 256 kB unit got past the phone app** 🟡: the bridge file ends at `0x0803F800` and fits, but its App uses Cortex-M4 instructions, which `1C` doesn't. A real STM32F103 has a Cortex-M3 and
  would probably crash there. If the bridge ran, the next file would erase its App before a write reached the missing flash, and the unit would probably stay in its bootloader.
- So anyone who sends the files over Modbus without the phone app has to read HR 245 first.
- ⚠️ Not seen: the first bootloader at `0x08000000`, which is in none of the files, and whether EG4's site or current app checks the size.

## The missing step 4

- ✅ On 2026-12-29 EG4 listed `EXT2` and `EXT3` for this device type, but no `EXT4`. `server` and `eu` had one for App `2A`, `sea` and `af` for `26`, `ind` for `27`.
- 📖 Without it, the app above gets a unit onto the bridge and then stops with `no_EXT4_1_FirmwareMatch`.
- ✅ That is the message an owner reported in February 2025, [stuck on `fAAB-CC1C`](https://forum.eg4electronics.com/community/inverters/eg4-18kpv-stuck-on-firmware-faab-cc1c). EG4 said a day later
  that a problem with the update was solved, and the unit went on to `1E1E`.
  So `CC` is the bridge, and the missing file was most likely the cause 🟡. EG4 didn't say.
- 🟡 An `EXT4` for the first `1E` probably existed and was deleted: on four servers one or two record numbers are empty right after `EXT3`. No archive we have holds it.
- ⚠️ We don't know whether EG4's site or current app needs the file, or gets it another way. The list we see may not be complete.
- ⚠️ The change log said to install a plain App `1E` or later after the bridge. The app installs `EXT4` instead. ✅ In emulation the bridge takes the plain App `1E` over Modbus and
  starts it (2026-12-31, [docs/43](43-firmware-update-bootloader.md#the-same-on-the-18kpv-2026-12)). So a unit that is stuck on `CC` could go on without `EXT4`. Not tried on a real unit.

## Before crossing

1. Read HR 245. Go on only with 512.
2. Ask EG4 whether the whole chain is available for your unit now, `EXT4` included.
3. Write down all settings. There is no normal way back.
4. Update App and DSP together, on all parallel units, and don't stay on `1E` ([why](#what-it-costs)).
5. If the App version stays on `CC`, the chain stopped halfway. Contact EG4; the owner above got through that way.

## Sources

File lists of EG4's and LuxPower's servers, EG4's update answers for three units, and the phone app, all in the private archive (2026-12-23 to 2026-12-29). EG4's sheet and the forum
threads were read on 2026-12-31.
