# IR 71-75 — AutoTest (grid-protection self-test)

> **Dongle Modbus**, input registers (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 71 b0-3 | AutoTestStart | Self-test started | Whether the grid-protection self-test has been started. 0 = no; 1 = yes. **12000XP:** The same byte as HR 98. | firmware trace |
| IR 71 b4-7 | ubAutoTestStatus | Self-test status | How the grid-protection self-test stands. The codes are the Modbus PDF's and aren't traced. 0 = waiting; 1 = testing; 2 = failed; 3 = voltage test passed; 4 = frequency test passed; 5 = passed. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 71 b8-11 | ubAutoTestStep | Self-test step | Which trip point the self-test is on: a voltage (V) or frequency (F) limit, low (L) or high (H). The codes are the Modbus PDF's and aren't traced. 1 = V1L; 2 = V1H; 3 = F1L; 4 = F1H; 5 = V2L; 6 = V2H; 7 = F2L; 8 = F2H. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 72 | wAutoTestLimit | Self-test limit | Trip limit of the current step. The unit follows the step (IR 71 bits 8-11). **XR 60:** Starts at the step's trip limit and moves toward the grid value. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 73 | uwAutoTestDefaultTime | Self-test set trip time | Set trip time of the current step, copied from the step's holding register. **18kPV:** In 0.01 s, not the Modbus PDF's ms. **XR 60:** In 0.01 s, not the Modbus PDF's ms. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 74 | uwAutoTestTripValue | Self-test trip value | The value at which the step tripped. The unit follows the step (IR 71 bits 8-11). **XR 60:** The grid value at the trip. | EG4-18KPV-12LV-Modbus-Protocol.pdf |
| IR 75 | uwAutoTestTripTime | Self-test trip time | How long the step took to trip. **18kPV:** Latched from a 1 ms counter at the trip. | EG4-18KPV-12LV-Modbus-Protocol.pdf |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 72 and 73 there are [the backup load energy total](GB-IR042_119-energy.md), and the rest are 0.
- **Started from HR 98** `AutoTestStart` (0-1). IR 71-75 report the progress and results.
- **IR 72 and 74 change unit with the step,** so decode IR 71 bits 8-11 first: voltage steps 1, 2, 5, 6 are in 0.1 V,
  frequency steps 3, 4, 7, 8 in 0.01 Hz.
- **IR 73's unit depends on the model:** 0.01 s on the 18kPV (traced), not the Modbus PDF's ms. The 12000XP and 6000XP
  aren't traced.
- **Not on any screen,** on any model. Whether the 12000XP ever runs the test isn't shown.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 71 b0-3 | AutoTestStart | enum | 1 | 0 | no | medium | no |
| IR 71 b4-7 | ubAutoTestStatus | enum | 1 | 0 | no | low | no |
| IR 71 b8-11 | ubAutoTestStep | enum | 1 | 0 | no | low | no |
| IR 72 | wAutoTestLimit | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | low | no |
| IR 73 | uwAutoTestDefaultTime | ms | 1 | 0 | no | low | no |
| IR 74 | uwAutoTestTripValue | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | low | no |
| IR 75 | uwAutoTestTripTime | ms | 1 | 0 | no | low | no |

### Where the data comes from

| reg | served from |
|---|---|
| IR 71 b0-3 | byte `0x2000d0e4+0xad`, the same byte the HR getter serves as **HR 98 AutoTestStart** (`hr_ram.txt`), so this nibble mirrors the start command |
| IR 71 b4-7 | byte `0x2000d7f9` << 4, unmasked: a value above 15 would spill into bits 8 and up |
| IR 71 b8-11 | byte `0x2000d7f8` << 8 |
| IR 72 | u16 `0x2000d804` raw |
| IR 73 | u16 `0x2000d800` raw |
| IR 74 | u16 `0x2000d7fe` raw |
| IR 75 | u16 `0x2000d7fc` raw |

- **ARM-local:** the block is ARM RAM, not a relayed bank field. No writer has been found
  ([trace](#trace-evidence-12000xp)), so where the self-test engine sits is open.
- **Shown as:** nothing. No Data or Settings screen renders these.

### Why these ratings

| field | basis |
|---|---|
| IR 71 b0-3 | **medium:** firmware trace (same byte as HR 98) + Modbus PDF. No HMI field; 12000XP manual silent |
| IR 71 b4-7, b8-11, IR 72-75 | **low:** Modbus PDF only (p.10). The step and status codes and the V/Hz unit switch rest on it alone; nothing renders them and there is no black-box test |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 71 b0-3 | AutoTestStart | enum | 1 | 0 | no | low | no |
| IR 71 b4-7 | ubAutoTestStatus | enum | 1 | 0 | no | low | no |
| IR 71 b8-11 | ubAutoTestStep | enum | 1 | 0 | no | low | no |
| IR 72 | wAutoTestLimit | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | low | no |
| IR 73 | uwAutoTestDefaultTime | s | 0.01 | 2 | no | low | no |
| IR 74 | uwAutoTestTripValue | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | low | no |
| IR 75 | uwAutoTestTripTime | ms | 1 | 0 | no | low | no |

### Where the data comes from (18kPV)

| reg | served from |
|---|---|
| IR 71 | bytes `0x20009b1d` (b0-3), `0x20009b1e` (b4-7), `0x20009b1c` (b8-11) |
| IR 72 | u16 `0x20009a22` |
| IR 73 | u16 `0x20009a26`: the step's trip-time holding register, copied raw |
| IR 74 | u16 `0x20009a28` |
| IR 75 | u16 `0x20009a2a`: the 1 ms counter `0x20009a2c`, latched at the trip |

- **Trip-time units (firmware trace):** IR 73 is in **0.01 s**, the unit of the holding register it copies, so the Modbus
  PDF's "ms" is wrong for this model. IR 75 is in **ms**, as the Modbus PDF says.
  [How they were traced](#trip-time-units-18kpv).
- **Shown as:** nothing. No DWIN filler reads this RAM (`tools/dwin_vp_trace.py`, 50xx and 51xx blocks).

### Why these ratings (18kPV)

| field | basis |
|---|---|
| IR 71-75 | **low:** served (`tools/reg_ram_trace.py`), but with no LCD field, and the 18kPV manual has no AutoTest section. The firmware trace settles the units of IR 73 and 75 but adds no LCD or manual signal |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 71 b0-3 | AutoTestStart | enum | 1 | 0 | no | low | no |
| IR 71 b4-7 | ubAutoTestStatus | enum | 1 | 0 | no | low | no |
| IR 71 b8-11 | ubAutoTestStep | enum | 1 | 0 | no | low | no |
| IR 72 | wAutoTestLimit | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | low | no |
| IR 73 | uwAutoTestDefaultTime | ms | 1 | 0 | no | low | no |
| IR 74 | uwAutoTestTripValue | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | low | no |
| IR 75 | uwAutoTestTripTime | ms | 1 | 0 | no | low | no |

### Where each register lives (6000XP)

| reg | served from |
|---|---|
| IR 71 | bytes `0x200070f8`, `0x200070f9` and `0x20006bde` combined |
| IR 72 | u16 `0x20007104` raw |
| IR 73 | u16 `0x20007100` raw |
| IR 74 | u16 `0x200070fe` raw |
| IR 75 | u16 `0x200070fc` raw |

**Shown as:** nothing. None is on the emulated segment LCD (`tools/seg6k.py`).

### Why these ratings (6000XP)

| field | basis |
|---|---|
| IR 71-75 | **low:** Modbus PDF only; 6000XP manual silent |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 71 b0-3 | AutoTestStart | enum | 1 | 0 | no | medium | no |
| IR 71 b4-7 | ubAutoTestStatus | enum | 1 | 0 | no | medium | no |
| IR 71 b8-11 | ubAutoTestStep | enum | 1 | 0 | no | medium | no |
| IR 72 | wAutoTestLimit | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | medium | no |
| IR 73 | uwAutoTestDefaultTime | s | 0.01 | 2 | no | medium | no |
| IR 74 | uwAutoTestTripValue | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | medium | no |
| IR 75 | uwAutoTestTripTime | ms | 1 | 0 | no | medium | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 71 | `0x2000eb8b` u8, `0x2000eb8c` u8, `0x2000eb8a` u8 |
| IR 72 | `0x2000ea3c` u16 |
| IR 73 | `0x2000ea40` u16 |
| IR 74 | `0x2000ea42` u16 |
| IR 75 | `0x2000ea44` u16 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 71 b0-3, IR 71 b4-7, IR 71 b8-11 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): HR 98 = 1 starts it, steps 1-8 run in the order the Modbus PDF lists, and the status goes 0, 1, then 3 (voltage) or 4 (frequency), and 5 at the end. A trip that is too slow gives 2 |
| IR 72, IR 74 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): IR 72 starts at the step's trip limit and moves toward the grid value, 0.1 V or 0.01 Hz per count; IR 74 is the grid value when it trips |
| IR 73 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): the step's trip-time setting copied raw. It counts 10 ms, not the Modbus PDF's ms: a setting of 6 passes with a measured 60 ms and fails with 200 ms |
| IR 75 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): the trip time the DSP measured, in ms |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 71 b0-3 AutoTestStart | Modbus PDF p.10 | `AutoTestStart` | 0 not activated, 1 activated |
| IR 71 b4-7 ubAutoTestStatus | Modbus PDF p.10 | `ubAutoTestStatus` | 0 waiting, 1 testing, 2 test fail, 3 V test OK, 4 F test OK, 5 test pass |
| IR 71 b8-11 ubAutoTestStep | Modbus PDF p.10 | `ubAutoTestStep` | which test is running: 1 V1L, 2 V1H, 3 F1L, 4 F1H, 5 V2L, 6 V2H, 7 F2L, 8 F2H |
| IR 72 wAutoTestLimit | Modbus PDF p.10 | `wAutoTestLimit` | the step's voltage limit (steps 1, 2, 5, 6; 0.1 V) or frequency limit (steps 3, 4, 7, 8; 0.01 Hz) |
| IR 73 uwAutoTestDefaultTime | Modbus PDF p.10 | `uwAutoTestDefaultTime` | ms, no description |
| IR 74 uwAutoTestTripValue | Modbus PDF p.10 | `uwAutoTestTripValue` | 0.1 V / 0.01 Hz by step; its text repeats IR 72's "limit" wording |
| IR 75 uwAutoTestTripTime | Modbus PDF p.10 | `uwAutoTestTripTime` | ms, no description |
| IR 71-75 | others | — | silent (no HMI/LCD field on any model; no EG4 or Lux manual entry; no Monitor Center item. The only AutoTest labels on screens and in manuals are the W005 warning bit's, in [IR 60-63](IR060_063-FaultCode_WarningCode.md)) |

| field | our description vs the Monitor Center |
|---|---|

The Monitor Center is silent on: IR 71 b0-3 AutoTestStart, IR 71 b4-7 ubAutoTestStatus, IR 71 b8-11 ubAutoTestStep, IR 72 wAutoTestLimit, IR 73 uwAutoTestDefaultTime, IR 74 uwAutoTestTripValue, IR 75 uwAutoTestTripTime.

### Trace evidence (12000XP)

- **Modbus end:** `sub_0801deec` case 71 `(byte[0x2000d7f8] << 8) | (byte[0x2000d7f9] << 4) | byte[0x2000d0e4+0xad]` (probe → `0x3774`); cases 72-75 raw `ldrh` of `0x2000d7f8 + 0xc / +0x8 / +0x6 / +0x4`. All are served (not constant 0) on ceaa-07xx.
- **Writers not found:** `ramxref.py` finds **no constant-base store** to `0x2000d7f8…0x2000d805` or to `0x2000d0e4+0xad`, so they are written through an indexed or copy path that isn't resolved here. The block's only other reader is `sub_0802e420`, which ticks a counter at `0x2000d7fa` while bit 8 of `0x2000d806` is set (likely a step timer, inferred).
- **`sub_0801f596` isn't shown to be the engine.** It has the self-test path also used for the manual relay override
  ([`docs/18`](../../18-power-path-relays.md)) and reads the EPS voltage, but it touches no AutoTest field by constant base.
- **HMI:** none of IR 71-75 is rendered on any 12000XP Data or Settings screen, and there is no AutoTest menu in the 12000XP manual's §14.

### Trip-time units (18kPV)

Firmware trace; the full chain is in [HR025_062](HR025_062-grid-protection.md#18kpv-trip-time-unit-firmware-trace).

- **IR 73:** the step loader `sub_080125d8` copies the step's trip-time register raw into `0x20009a26` (step 1: HR 31
  `0x200088ec+0x2c`).
- **IR 75:** SysTick (1 ms, `sub_08028e98`) adds 1 to `0x20009a2c` every tick while a step runs (`0x20009b1f` = 1).
- **IR 71 result:** the comparator `sub_0801221c` runs every 20 ms. It trips after IR 73 / 2 passes and sets the result byte
  `0x20009b1e` to 3 when IR 75 is within ±20 ms of IR 73 × 10 ms, otherwise to 2.

### Searched for more rating signals

- Neither manual describes an AutoTest: the 12000XP and 18kPV manual texts were searched for "auto test", "self-test",
  "trip time" and "grid protection test".
- The only AutoTest item on either screen is the *warning* bit W005 (`AutoTestFail` on the 12000XP Alarm Status,
  `Auto test failure` on the 18kPV LCD; [`IR060_063`](IR060_063-FaultCode_WarningCode.md)). That is a different register.

### Conflicts

- **IR 75 on the 18kPV:** rated low, although the firmware trace and the Modbus PDF agree on ms. The same pair of sources earns
  medium elsewhere (for example [HR 92-97](HR092_097-reactive-power-curve.md#why-these-ratings-18kpv)).
- **IR 73 on the 18kPV:** the Modbus PDF says ms, the firmware 0.01 s. The table uses the firmware's.
- **IR 71 b4-7:** the field's description says the status values aren't traced. On the 18kPV the trace shows the firmware
  writing 2 and 3, which fit the Modbus PDF's "test fail" and "V test OK".

### Names and terminology

The Modbus PDF names IR 71 b0-3 `AutoTestStart`, the same name as HR 98. On the 12000XP the nibble is the HR 98 byte itself,
so the reuse is consistent.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

_No automated test exercises this register yet — a focused test is welcome._

## History

- **Corrected:** `sub_0801f596` was named as the self-test engine on the 12000XP. A re-check found no constant-base access to an
  AutoTest field there.
- 2026-12: IR 73's unit on the 18kPV was given as ms, from the Modbus PDF; the firmware trace showed 0.01 s.
