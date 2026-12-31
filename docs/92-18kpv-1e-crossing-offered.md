# Was the move to the new flash layout (`1E`) offered for the 18kPV?

**Yes** ✅. EG4 released `1E1E` for the 18kPV and 12kPV in November 2024, and its server still sends units on the old layout up to the newest release.
It isn't one update but a chain of them, and on 2026-12-29 one file of that chain was missing from EG4's list.

What the move changes in the App is in the [18kPV change log](changelog/18kpv.md). Nothing here was tried on a real unit.

Marks: ✅ seen in a server's answer or published by EG4, 📖 read in code, 🟡 inferred, ⚠️ open.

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

📖 The app refuses a processor with 256 kB of flash, and the new App needs 512 kB. So some boards of this family may have the smaller chip, which would explain EG4's words
"512K Communication Board" 🟡. ⚠️ We don't know whether any 18kPV was sold with one. **HR 245 tells**, on App `1B` or `1C`: 512 is good, 256 means no crossing.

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
4. Update App and DSP together, to a current release rather than `1E` ([why](changelog/18kpv.md)).
5. If the App version stays on `CC`, the chain stopped halfway. Contact EG4; the owner above got through that way.

## Sources

File lists of EG4's and LuxPower's servers, EG4's update answers for three units, and the phone app, all in the private archive (2026-12-23 to 2026-12-29). EG4's sheet and the forum
threads were read on 2026-12-31.
