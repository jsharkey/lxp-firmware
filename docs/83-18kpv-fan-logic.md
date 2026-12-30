# 18kPV family: the fan logic changed at App 26, and so did IR 67

A note mentioned that IR 67 may have changed when extra logic went into the fan control to improve the cooling, that this was probably done in
FAAB-2525, and that it wasn't fully documented until FAAB-2727. This checks that against the archived images.

**Short answers**

- **The fan logic did change, at App 26 (FAAB-2626, 2025-12-29), not 25.** App 21, 23 and 25 have the same fan routine, instruction for instruction ✅.
- **IR 67 changed at the same version** ([docs/68](68-ocp-trip-counter.md)), but the fan logic isn't the cause. The fan routine reads neither
  the over-current (OCP) count nor the battery temperature that IR 67 now shows ✅.
- **The new logic isn't simply more cooling.** The fans start at a lower temperature, but run slower at the same load.
- **The register move is in none of the release notes we have** 📖.

Marks: ✅ run in an emulator or read directly from the machine code, 📖 read in the release notes, 🟡 inferred, ⚠️ open.

## The note, point by point

| the note says | what we find |
|---|---|
| extra fan logic to improve the cooling | ✅ Real: the fans start at 65 °C instead of 75 °C, and reach full speed at 80 °C instead of 95 °C |
| implemented in 2525 | ❌ Not in the App 25 we have (2025-09-25). It is in App 26. We can't rule out another build numbered 25 |
| not fully documented until 2727 | 📖 Fits. EG4's notes in our archive go from 2525 to 2727, and 2727 is the first to mention fans starting at a lower temperature. LuxPower's 2626 notes only say that fan noise was optimized |
| the register may have changed with it | ✅ Same version, 🟡 but separate changes |

## The two fan curves

✅ `tools/fan18k.py` runs each image's own fan routine and reads the speed at IR 185 (low byte). It was run on App 1B, 21, 23 and 25 (all alike) and 26, 27
and 2A (all alike). The speed is the higher of the two curves, and IR 0 has to be 3 or more.

**By temperature, no load**

| | App 1B to 25 | App 26 to 2A |
|---|---|---|
| fans start | 75.0 °C, at 30 % | **65.0 °C, at 10 %** |
| at 70 °C | 0 % | 40 % |
| at 75 °C | 30 % | 70 % |
| at 80 °C | 47 % | 100 % |
| full speed from | 95.0 °C | **80.0 °C** |
| fans stop | at 65.0 °C | **below 55.0 °C** |
| which temperature | the hottest of IR 64, 65, 66 and 108 | the same, but **IR 65 counts 10 °C lower**: alone it starts the fans at 75 °C |

**By load, in % of 12 kW, cold unit**

| | App 1B to 25 | App 26 to 2A |
|---|---|---|
| fans start | 50 %, at 40 % speed | 50 %, at **10 %** speed |
| at 60 % load | 64 % | 28 % |
| at 75 % load | 100 % | 55 % |
| full speed from | 75 % load | **100 % load** |
| fans stop | at 40 % load | below 40 % load |

- **Two aims in one change** 🟡: the load curve makes the unit quieter, which fits LuxPower's 2626 note. The temperature curve cools a hot unit earlier, which
  fits EG4's 2727 note.
- **What an owner may notice** 🟡: less noise at medium load, and fans that run on longer afterwards, until the unit is below 55 °C.
- **Unchanged:** the speed moves 1 % per 25 passes of the routine. The hardware over-current fault (E022, IR 6 bit 1) forces the fans to 100 %. That is
  the only link we found between over-current and the fans, and it uses the fault, not the count.

### The speed can hold after a quick drop

✅ Between the start and stop points, the routine doesn't work out a new speed. It keeps the last one.

| step | App 1B to 25 | App 26 to 2A |
|---|---|---|
| load from 90 % to 30 % at once, 60 °C | stops | **stays at 82 %** |
| the same at 70 °C | stays at 100 % | drops to 40 % |

So on App 26 and newer, a load that goes off quickly can leave the fans fast until the unit is below 55 °C. It was already so before, at 65 to 75 °C.
Recorded as Q129 in [docs/31](31-factory-quirks.md).

## Why the fan logic isn't what changed IR 67

1. **Not read** ✅: a hook on every RAM read of the fan routine never saw the OCP count or a word behind IR 67, on any of the seven images.
2. **No effect** ✅: marking those words left the speed the same at 60, 70 and 90 °C.
3. **Different temperatures** ✅: the fans follow the four internal sensors. IR 67 is a battery temperature.

**A likelier reason** 🟡: LuxPower's 2626 notes add a charging voltage that follows the battery temperature sensor. That gives a reason to serve a battery temperature at IR 67,
where the Modbus PDF has always had it, and to move the count to IR 151.

## Where it is in the images

| App | fan routine | input-register serializer |
|---|---|---|
| 1B | `0x080136f8` | `0x0803c170` |
| 21 (2025-04-29) | `0x0805c994` | `0x08048498` |
| 23 | `0x0801c27c` | `0x08062174` |
| 25 | `0x0801ca90` | `0x08063d90` |
| 26 | `0x0801ccc4` | `0x0805bef0` |
| 27 | `0x0801cce8` | `0x0805c61c` |
| 2A | `0x080642a4` | `0x0806d170` |

- "The same, instruction for instruction" means after masking RAM addresses, literal offsets and branch targets. App 26 and 27 are the same in that way too; 2A differs in
  a few instructions but ran alike. Between 1B and 21 the routine was changed as well, but it ran alike.
- In App 26, the 10 °C for IR 65 is the subtraction at `0x0801ccde`.

## Open

- ⚠️ **No real unit was used.** An owner on App 26 or newer could compare IR 185 (low byte) with IR 64, 65, 66 and 108 while the unit warms up.
- ⚠️ **Was the IR 67 move intended, and is the constant 5 known?** Most lithium brands read 5 there, which looks like a leftover rounding term ([docs/31](31-factory-quirks.md), Q47).
- ⚠️ Some early units have a slower fan limit, 20 % at most (static, [docs/74](74-18kpv-status-words.md)). Their curves weren't run.

## Rerun

    python3 tools/fan18k.py ../lxp-factory/firmware_archive/PCS/FAAB/lux13{19,56}*App.hex      # App 25 and 26, a few seconds
