# IR 71-75 — AutoTest (grid-protection self-test)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | note |
|---|---|---|---|
| IR 71 | AutoTest status | bits | bit0-3 start, bit4-7 status, bit8-11 step |
| IR 72 | wAutoTestLimit | 0.1 V / 0.01 Hz | V or F limit by step |
| IR 73 | uwAutoTestDefaultTime | ms | |
| IR 74 | uwAutoTestTripValue | 0.1 V / 0.01 Hz | |
| IR 75 | uwAutoTestTripTime | ms | |

Step codes (IR 71 bit8-11): 1 V1L, 2 V1H, 3 F1L, 4 F1H, 5 V2L, 6 V2H, 7 F2L, 8 F2H.

## Where the data comes from / how it's driven

**ARM-local self-test engine.** The grid-protection AutoTest is run by the ARM
(`sub_0801f596`, the AutoTest/self-test path also used for the manual relay
override — [`docs/18`](../../18-power-path-relays.md)). It is **started** by writing
the holding register **`HR 98` AutoTestStart** (`0-1`); the IR 71-75 block reports
progress/results back to the dongle.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 71 b0-3 | AutoTestStart | self-test started (0 no, 1 yes) | enum | 1 | 0 | no | medium (firmware trace: same byte as HR 98 + Modbus PDF; no HMI field, 12000XP manual silent) | no | low (served from `0x20009b1d`, `0x20009b1e`, `0x20009b1c`; no LCD field) | no | low (Modbus PDF only: served from byte `0x200070f8` + byte `0x200070f9` + byte `0x20006bde`; 6000XP manual silent) | firmware trace | no | no | no |
| IR 71 b4-7 | ubAutoTestStatus | self-test status (0 waiting, 1 testing, 2 fail, 3 V OK, 4 F OK, 5 pass) | enum | 1 | 0 | no | low | no | low (served from `0x20009b1d`, `0x20009b1e`, `0x20009b1c`; no LCD field) | no | low (Modbus PDF only: served from byte `0x200070f8` + byte `0x200070f9` + byte `0x20006bde`; 6000XP manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |
| IR 71 b8-11 | ubAutoTestStep | self-test step (1 V1L … 8 F2H) | enum | 1 | 0 | no | low | no | low (served from `0x20009b1d`, `0x20009b1e`, `0x20009b1c`; no LCD field) | no | low (Modbus PDF only: served from byte `0x200070f8` + byte `0x200070f9` + byte `0x20006bde`; 6000XP manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |
| IR 72 | wAutoTestLimit | limit of the current step | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | low | no | low (served from `0x20009a22`; no LCD field) | no | low (Modbus PDF only: served from u16 `0x20007104` raw; 6000XP manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |
| IR 73 | uwAutoTestDefaultTime | default trip time of the step | ms | 1 | 0 | no | low | no | low (served from `0x20009a26`; no LCD field) | no | low (Modbus PDF only: served from u16 `0x20007100` raw; 6000XP manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |
| IR 74 | uwAutoTestTripValue | measured trip value | V or Hz | 0.1 V / 0.01 Hz (by step) | 1 / 2 | no | low | no | low (served from `0x20009a28`; no LCD field) | no | low (Modbus PDF only: served from u16 `0x200070fe` raw; 6000XP manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |
| IR 75 | uwAutoTestTripTime | measured trip time | ms | 1 | 0 | no | low | no | low (served from `0x20009a2a`; no LCD field) | no | low (Modbus PDF only: served from u16 `0x200070fc` raw; 6000XP manual silent) | EG4-18KPV-12LV-Modbus-Protocol.pdf | no | no | no |

### Labels & descriptions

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

| field | description | vs Monitor Center |
|---|---|---|
| IR 71 b0-3 AutoTestStart | Grid-protection self-test start flag: 0 not started, 1 started. On the 12000XP this nibble serves the same byte as HR 98 AutoTestStart, so it mirrors the start command. | — (silent) |
| IR 71 b4-7 ubAutoTestStatus | Self-test status code, values as the Modbus PDF lists them (0 waiting … 5 test pass); the values aren't traced (no writer found, nothing renders them). | — (silent) |
| IR 71 b8-11 ubAutoTestStep | Which voltage (V) or frequency (F) trip test runs, 1-8 (V1L, V1H, F1L, F1H, V2L, V2H, F2L, F2H) per the Modbus PDF; not traced. | — (silent) |
| IR 72 wAutoTestLimit | The current step's trip limit, raw: 0.1 V on voltage steps, 0.01 Hz on frequency steps, per the Modbus PDF; not traced. | — (silent) |
| IR 73 uwAutoTestDefaultTime | The current step's set trip time: the step's trip-time holding register copied raw. On the 18kPV that makes it 0.01 s, not the Modbus PDF's ms (traced, see 18kPV). | — (silent) |
| IR 74 uwAutoTestTripValue | The value at which the step actually tripped, raw, 0.1 V or 0.01 Hz by step; meaning from the Modbus PDF name only. | — (silent) |
| IR 75 uwAutoTestTripTime | The time the step took to trip, in ms. On the 18kPV, a 1 ms SysTick counter is latched at the trip (traced, see 18kPV). | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| AutoTestStart (IR 71 b0-3) | name / values | `AutoTestStart` bit0-3, 0 not activated / 1 activated (Modbus PDF p.10) | no HMI field. Getter ORs in the byte `0x2000d0e4+0xad`, which is also what the HR getter serves as **HR 98 AutoTestStart** (`hr_ram.txt`) — so this nibble mirrors the start command | no AutoTest description in the 12000XP manual | medium |
| ubAutoTestStatus (b4-7) | values | 0 waiting, 1 testing, 2 test fail, 3 V test OK, 4 F test OK, 5 test pass (Modbus PDF p.10) | not on any screen; getter `byte[0x2000d7f9] << 4` (unmasked — a value > 15 would spill into bits 8+) | — | low |
| ubAutoTestStep (b8-11) | values | 1 V1L, 2 V1H, 3 F1L, 4 F1H, 5 V2L, 6 V2H, 7 F2L, 8 F2H (Modbus PDF p.10) | not on any screen; getter `byte[0x2000d7f8] << 8` | — | low |
| wAutoTestLimit (IR 72) | unit | 0.1 V for steps 1,2,5,6; 0.01 Hz for steps 3,4,7,8 (Modbus PDF p.10) | not shown; getter raw `u16 [0x2000d804]` | — | low |
| uwAutoTestDefaultTime (IR 73) | unit | ms (Modbus PDF p.10) | not shown; raw `u16 [0x2000d800]` | — | low |
| uwAutoTestTripValue (IR 74) | unit | 0.1 V / 0.01 Hz by step (Modbus PDF p.10; its description repeats IR 72's "limit" text) | not shown; raw `u16 [0x2000d7fe]` | — | low |
| uwAutoTestTripTime (IR 75) | unit | ms (Modbus PDF p.10) | not shown; raw `u16 [0x2000d7fc]` | — | low |

### Trace evidence

- **Modbus end:** `sub_0801deec` case 71 `(byte[0x2000d7f8] << 8) | (byte[0x2000d7f9] << 4) | byte[0x2000d0e4+0xad]` (probe → `0x3774`); cases 72-75 raw `ldrh` of `0x2000d7f8 + 0xc / +0x8 / +0x6 / +0x4`. All are served (not constant 0) on ceaa-07xx.
- **Writers not found:** `ramxref.py` finds **no constant-base store** to `0x2000d7f8…0x2000d805` or to `0x2000d0e4+0xad` — they are written through an indexed/copy path not resolved here. The block's only other reader is `sub_0802e420`, which ticks a counter at `0x2000d7fa` while bit 8 of `0x2000d806` is set (likely a step timer — inferred). The earlier statement that the engine is `sub_0801f596` is **not re-verified** by this pass (that function reads the EPS voltage, but no AutoTest field by constant base).
- **HMI:** none of IR 71-75 is rendered on any 12000XP Data or Settings screen; there is no AutoTest menu in the 12000XP manual's §14.
- No render/black-box test: the step/status codes and the V-vs-Hz unit switch rest on the Modbus PDF alone.
- **Tried to raise them (re-rating pass), no luck:**
  - Neither manual describes an AutoTest: the 12000XP and 18kPV manual texts were searched for "auto test", "self-test", "trip time", "grid protection test".
  - The only AutoTest item on either screen is the *warning* bit W005 (`AutoTestFail` on the 12000XP Alarm Status, `Auto test failure` on the 18kPV LCD; [`IR060_063`](IR060_063-FaultCode_WarningCode.md)). That's a different register.
  - 18kPV: no DWIN filler reads `0x20009a22…0x20009a2a` or `0x20009b1c…b1e` (`tools/dwin_vp_trace.py`, 50xx and 51xx blocks).

### 18kPV

All of IR 71-75 are served on FAAB-1Bxx (RAM in the summary; `tools/reg_ram_trace.py`), but no DWIN filler reads that RAM and the 18kPV manual has no AutoTest section. So they're low: served, with no LCD or manual signal.

**Trip-time units (firmware trace, 2026-12).** Full chain in [HR025_062](HR025_062-grid-protection.md#18kpv-trip-time-unit-firmware-trace-2026-12).
- **IR 73** is the step's trip-time register, copied raw into `0x20009a26` by the step loader `sub_080125d8` (step 1: HR 31 `0x200088ec+0x2c`). So on the 18kPV it is in **0.01 s**, the HR's unit, and the Modbus PDF's "ms" is wrong for this model. The rating stays low (no LCD or manual signal); the unit difference is noted here.
- **IR 75** is `0x20009a2c` latched at the trip. SysTick (1 ms, `sub_08028e98`) adds 1 to it every tick while a step runs (`0x20009b1f` = 1), so it is in **ms**, which agrees with the Modbus PDF.
- **IR 71 result:** the comparator `sub_0801221c` runs every 20 ms. It trips after IR 73 / 2 passes and sets the result byte `0x20009b1e` to 3 when IR 75 is within ±20 ms of IR 73 × 10 ms, otherwise to 2.

### Terminology / discrepancies

- The Modbus PDF names IR 71 b0-3 `AutoTestStart`, the same name as HR 98; on this image the IR nibble is literally the HR 98 byte (same RAM), so the reuse is consistent.
- IR 72/74 change unit with the step: a consumer must decode IR 71 b8-11 first (V steps 1,2,5,6 → 0.1 V; F steps 3,4,7,8 → 0.01 Hz).
- Whether the 12000XP ever runs the AutoTest is not shown — the registers are served, but their field values are unproven.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

_No automated test exercises this register yet — a focused test is welcome._

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 71 b0-3 | AutoTestStart | byte `0x200070f8` + byte `0x200070f9` + byte `0x20006bde` | — | silent |
| IR 71 b4-7 | ubAutoTestStatus | byte `0x200070f8` + byte `0x200070f9` + byte `0x20006bde` | — | silent |
| IR 71 b8-11 | ubAutoTestStep | byte `0x200070f8` + byte `0x200070f9` + byte `0x20006bde` | — | silent |
| IR 72 | wAutoTestLimit | u16 `0x20007104` raw | — | silent |
| IR 73 | uwAutoTestDefaultTime | u16 `0x20007100` raw | — | silent |
| IR 74 | uwAutoTestTripValue | u16 `0x200070fe` raw | — | silent |
| IR 75 | uwAutoTestTripTime | u16 `0x200070fc` raw | — | silent |
