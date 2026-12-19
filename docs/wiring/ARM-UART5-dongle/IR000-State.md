# IR 0 — State (operating mode)

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See
> the [index](registers.md). This is the register the datalogger reads to show the
> inverter's operating mode.

| reg | name | unit | range |
|---|---|---|---|
| IR 0 | State | — (enum code, u8 in a u16) | see table |

## Where the data comes from

**The USART2 bank, and it is the one DSP-originated field in that bank.** The DSP
computes the real-time working-state byte; it hands it to the **safety CPU** over
SCI-C, which relays it to the ARM in the USART2 telemetry frame at **`BANK+0`**
(frame offset `+4`). The ARM's classifier `sub_0801a678` writes it to `IR_STATE`
**verbatim in the normal case** — no canonicalisation and no fault override
(pinned on the 07 oracle, docs/39 T06b) — *but see "Classifier exceptions" below:
the disassembly shows two inputs besides `BANK+0` that can change the result* — served to the dongle by the getter
`sub_0803289c`. The DSP itself encodes Fault (`0x01`) / Standby (`0x00`) into the
mode byte, so the ARM does not re-derive the state; a relayed fault appears in the
FaultCode ([`IR060_063`](IR060_063-FaultCode_WarningCode.md)), not here.

- Bank/relay path: [`docs/33`](../../33-usart2-telemetry-bank.md),
  [`docs/wiring/ARM-USART2`](../../wiring/ARM-USART2-safety.md),
  [`docs/wiring/DSP-SCI-C`](../../wiring/DSP-SCI-C-safety.md).
- ARM/DSP responsibility split: [`docs/22`](../../22-arm-dsp-core-split.md)
  (07 image: `IR_STATE` = byte at `0x2000d0e4+0xa0`, classifier `sub_0801a678`,
  getter `sub_0803289c`; the `0x2000a0d8+0x90` / `sub_0801b480` in older notes are
  05-series).

The same `IR_STATE` value also **gates the power-path relays** inside the ARM
(run-enable follows the mode) — see [`docs/18`](../../18-power-path-relays.md). That
is an internal consumer, not something the dongle sees.

It also **drives the front-panel LED ring's colour**: the mapper at `0x08016fcc`
reads this operating-mode byte (`0x2000d0e4+0xa0`) plus the two companion
extended-status dwords (`+0x98`/`+0x9c`) and selects the ring's mode/colour — a
running state shows the green pattern, a warning the yellow/amber one. Full chain
(PD15 / TIM4-CH4 PWM+DMA serial LED) in [`docs/40`](../../40-led-ring.md).

### Classifier exceptions (static trace of `sub_0801a678`, this pass)

T06b fed only `BANK+0` with the secondary mode byte `BANK+0x01` (frame `+0d`) left at 0,
so it saw a pass-through. The code also branches on `BANK+0x01` and on four
update-progress flags (`0x2000bf24` `+0x0d..+0x10`, low 3 bits):

| condition (checked in this order) | IR 0 written |
|---|---|
| `BANK+0 == 2` **or** `BANK+1 == 2` **or** any update flag set | `0x02` (Programming) |
| `BANK+1 == 1` and `BANK+0 == 1` | `0x01` |
| `BANK+1 == 8` | `BANK+0` ∈ {`0x10`→`0x14`, `0x40`→`0xC0`, `0x04`, `0x80`, `0x88`, `0x19`, `0x11`} as shown; **any other `BANK+0` → `0x08`** (PV Charge) |
| otherwise | `BANK+0` verbatim |

So with `BANK+1 = 8` the ARM merges a "PV charging" indication into the state
(battery on-grid → PV+battery on-grid, battery off-grid → PV+battery off-grid,
standby/AC-charge → PV Charge). **Pinned black-box (2026-12):** feeding frame
`+0x04` and `+0x0d` independently on the USART2 wire reproduces every row above (16
vectors; e.g. `BANK+1 = 8` with `BANK+0` `0x10` → `0x14`, `0x20` → `0x08`, `0x55` →
`0x08`). The update-flag branch is static only. Our firmware now applies the same
merge (`inv_state_merge()`, `src/state/classify.c`). Who sets `BANK+1 = 8` (DSP or
safety CPU) is still open.

## Operating modes (spec Table 9)

| code | mode | code | mode |
|---|---|---|---|
| `0x00` | Standby | `0x20` | AC Charge |
| `0x01` | Fault | `0x28` | PV + AC charge |
| `0x02` | Programming (FW update) | `0x40` | Battery off-grid |
| `0x04` | PV on-grid | `0x80` | PV off-grid *(unstable, not advised)* |
| `0x08` | PV Charge | `0x88` | PV charge + off-grid |
| `0x0C` | PV Charge + on-grid | `0xC0` | PV + battery off-grid |
| `0x10` | Battery on-grid | | |
| `0x14` | PV + Battery on-grid | | |

## Mode bits

The running codes are built from single bits, as [`include/inv/states.h`](../../../include/inv/states.h),
[`docs/18`](../../18-power-path-relays.md) and [`docs/22`](../../22-arm-dsp-core-split.md) already model them.
Each composite code's text names exactly the parts its bits give: `0x0C` `PVChargeGridOn` = `0x08` PV charge +
`0x04` PV on-grid, `0x14` = `0x10` + `0x04`, `0x28` = `0x20` + `0x08`, `0x88` = `0x80` + `0x08`, `0xC0` = `0x80` + `0x40`,
and `0x19` `PVChargeBypass` = `0x11` Bypass + `0x08`. Downstream maps should decode the parts with **bit tests,
not by matching whole codes**. A whole-code match turns every code missing from the table into "unknown",
even when its bits read cleanly.

| bit | mask | part | single-bit code |
|---|---|---|---|
| 2 | `0x04` | PV on-grid (PV inverting to load/grid) | `0x04` PV on-grid |
| 3 | `0x08` | PV charging the battery | `0x08` PV Charge |
| 4 | `0x10` | battery on-grid (discharging, grid-tied), when bit 0 is clear | `0x10` Battery on-grid |
| 5 | `0x20` | AC charging (grid → battery) | `0x20` AC Charge |
| 6 | `0x40` | battery off-grid (discharging, islanded) | `0x40` Battery off-grid |
| 7 | `0x80` | PV off-grid (islanded) | `0x80` PV off-grid |
| 0 + 4 | `0x11` | bypass (12000XP only) | `0x11` Bypass |

**Bits 0 and 1 aren't independent bits.** `0x00` Standby, `0x01` Fault and `0x02` Programming are whole values,
with every part off. Bit 0 together with bit 4 is bypass (`0x11`, `0x19`), and then the battery on-grid part is
off. A code with bit 0 or bit 1 set that is none of `0x01`, `0x02`, `0x11`, `0x19` has no bit reading: `0x03` is
not a code (the `cmp #3` sites are `≥ 3` tests).

Evidence per model:
- **12000XP:** the split is exact over the 16 rated codes, since each code's HMI and manual text names the same
  parts. Beyond them it is an inference. No 12000XP reader found so far tests a single IR 0 bit: the relay gates
  (`== 2`, `≥ 3`), the LED ring mapper and the classifier's merge switch all compare whole values. The HMI also
  renders an off-table code as a dash line.
- **18kPV:** the factory firmware itself tests the bits. The energy integrator `sub_0800e0e4` gates on bit 2 / bit 4
  (on-grid inverting), bit 3 / bit 5 (charging) and bit 6 / bit 7 (off-grid), so off-table codes move counters too
  ([IR 28-59](IR028_059-energy-counters.md#how-the-18kpv-counters-accumulate-static-trace--emulated-2026-12)).
  IR 114 drops the `Pgen` term while bits 6-7 are set ([IR 153-235](IR153_235-beyond-spec.md)). One exception is
  special-cased: `0x60` (bits 5 + 6) reads as AC charge + battery off-grid, but the firmware forces PV to 0 and
  leaves it out of Erec and Eeps. The 18kPV never writes `0x11` or `0x19`, so it has no bypass part.

Downstream decodes the parts by bits on both models by owner decision (2026-12; see the Summary rows and
[provenance.md › User overrides](provenance.md#user-overrides)). The per-code texts keep their own ratings above.

## Nuance

`State == 2` is **Programming** (firmware update), not "AC First". An earlier
relay-gating draft misread `== 2` as AC-First output-priority; corrected in
[`docs/18`](../../18-power-path-relays.md)/[`docs/16`](../../16-arm-io-map.md).
Output-priority is a *holding* register —
[`HR145-OutputPrioConfig`](HR145-OutputPrioConfig.md).

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source | 12000XP home | 18kPV home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 0 | State | Operating state (working mode) | — (enum) | 1 | 0 | yes | very high (name: HMI `Status:` + 12000XP manual p.51/p.76 + Modbus PDF; enum texts: very high for 14 Modbus PDF codes, `0x01`/`0x11`/`0x19` high, unlisted codes medium) | yes | high (name: LCD `Status` raw number + 18kPV manual p.31 status reads `0` in standby; code `0x00` very high with the Modbus PDF; `0x01`, `0x02` and the 11 running codes of Table 9 **medium**: the 18kPV firmware writes or dispatches on each with matching behaviour + Modbus PDF (were low); `0x60` low, an 18kPV-only code with no name in any document; see [18kPV](#18kpv)) | HMI trace | yes (area 3: state text, shown when no fault or warning is active) | yes (user override: downstream shows it as the status LED colour; evidence alone: no, the state number is on Data › Other only) |
| IR 0 bit 2 | State.PV_ONGRID | operating-mode part: PV on-grid | bool | — | — | no | high (user override: decode IR 0 by bits for every code, owner decision 2026-12; evidence alone: high on the 16 rated codes, where every HMI and manual text names the parts its bits give; medium on any other code: no 12000XP reader tests a single bit, and the HMI renders off-table codes as a dash; see [Mode bits](#mode-bits)) | no | high (user override: decode IR 0 by bits, owner decision 2026-12; evidence alone: medium, firmware trace + Modbus PDF: `sub_0800e0e4` gates the energy counters on this bit, but the LCD shows only the number and no 18kPV manual page names the codes; see [Mode bits](#mode-bits)) | firmware trace | yes (as IR 0: area 3 state text, shown when no fault or warning is active) | yes (as IR 0, user override: downstream shows it as the status LED colour; evidence alone: no) |
| IR 0 bit 3 | State.PV_CHARGE | operating-mode part: PV charging | bool | — | — | no | high (user override: decode IR 0 by bits for every code, owner decision 2026-12; evidence alone: high on the 16 rated codes, where every HMI and manual text names the parts its bits give; medium on any other code: no 12000XP reader tests a single bit, and the HMI renders off-table codes as a dash; see [Mode bits](#mode-bits)) | no | high (user override: decode IR 0 by bits, owner decision 2026-12; evidence alone: medium, firmware trace + Modbus PDF: `sub_0800e0e4` gates the energy counters on this bit, but the LCD shows only the number and no 18kPV manual page names the codes; see [Mode bits](#mode-bits)) | firmware trace | yes (as IR 0: area 3 state text, shown when no fault or warning is active) | yes (as IR 0, user override: downstream shows it as the status LED colour; evidence alone: no) |
| IR 0 bit 4 | State.BAT_ONGRID | operating-mode part: battery on-grid (bit 0 clear) | bool | — | — | no | high (user override: decode IR 0 by bits for every code, owner decision 2026-12; evidence alone: high on the 16 rated codes, where every HMI and manual text names the parts its bits give; medium on any other code: no 12000XP reader tests a single bit, and the HMI renders off-table codes as a dash; see [Mode bits](#mode-bits)) | no | high (user override: decode IR 0 by bits, owner decision 2026-12; evidence alone: medium, firmware trace + Modbus PDF: `sub_0800e0e4` gates the energy counters on this bit, but the LCD shows only the number and no 18kPV manual page names the codes; see [Mode bits](#mode-bits)) | firmware trace | yes (as IR 0: area 3 state text, shown when no fault or warning is active) | yes (as IR 0, user override: downstream shows it as the status LED colour; evidence alone: no) |
| IR 0 bit 5 | State.AC_CHARGE | operating-mode part: AC charging | bool | — | — | no | high (user override: decode IR 0 by bits for every code, owner decision 2026-12; evidence alone: high on the 16 rated codes, where every HMI and manual text names the parts its bits give; medium on any other code: no 12000XP reader tests a single bit, and the HMI renders off-table codes as a dash; see [Mode bits](#mode-bits)) | no | high (user override: decode IR 0 by bits, owner decision 2026-12; evidence alone: medium, firmware trace + Modbus PDF: `sub_0800e0e4` gates the energy counters on this bit, but the LCD shows only the number and no 18kPV manual page names the codes; see [Mode bits](#mode-bits)) | firmware trace | yes (as IR 0: area 3 state text, shown when no fault or warning is active) | yes (as IR 0, user override: downstream shows it as the status LED colour; evidence alone: no) |
| IR 0 bit 6 | State.BAT_OFFGRID | operating-mode part: battery off-grid | bool | — | — | no | high (user override: decode IR 0 by bits for every code, owner decision 2026-12; evidence alone: high on the 16 rated codes, where every HMI and manual text names the parts its bits give; medium on any other code: no 12000XP reader tests a single bit, and the HMI renders off-table codes as a dash; see [Mode bits](#mode-bits)) | no | high (user override: decode IR 0 by bits, owner decision 2026-12; evidence alone: medium, firmware trace + Modbus PDF: `sub_0800e0e4` gates the energy counters on this bit, but the LCD shows only the number and no 18kPV manual page names the codes; see [Mode bits](#mode-bits)) | firmware trace | yes (as IR 0: area 3 state text, shown when no fault or warning is active) | yes (as IR 0, user override: downstream shows it as the status LED colour; evidence alone: no) |
| IR 0 bit 7 | State.PV_OFFGRID | operating-mode part: PV off-grid | bool | — | — | no | high (user override: decode IR 0 by bits for every code, owner decision 2026-12; evidence alone: high on the 16 rated codes, where every HMI and manual text names the parts its bits give; medium on any other code: no 12000XP reader tests a single bit, and the HMI renders off-table codes as a dash; see [Mode bits](#mode-bits)) | no | high (user override: decode IR 0 by bits, owner decision 2026-12; evidence alone: medium, firmware trace + Modbus PDF: `sub_0800e0e4` gates the energy counters on this bit, but the LCD shows only the number and no 18kPV manual page names the codes; see [Mode bits](#mode-bits)) | firmware trace | yes (as IR 0: area 3 state text, shown when no fault or warning is active) | yes (as IR 0, user override: downstream shows it as the status LED colour; evidence alone: no) |
| IR 0 bits 0+4 | State.BYPASS | operating-mode part: bypass (`0x11`, `0x19`) | bool | — | — | no | high (codes `0x11` Bypass / `0x19` PV Charge + Bypass: HMI text + 12000XP manual Table 17.3; see [Mode bits](#mode-bits)) | no | low (the 18kPV never writes `0x11` or `0x19` and does not dispatch on them) | firmware trace | yes (as IR 0: area 3 state text, shown when no fault or warning is active) | no |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| State (IR 0) | name | `State`, "see operating mode definition table" (Modbus PDF p.7) | `Status:` Data › Other row 1 (`NextStatus:` row 2 is a different byte, see below) | `Status` = current inverter status (p.51, Fig 14.13); status code table (p.76, Table 17.3); status colours (p.45, Fig 14.3) | very high (wording differs, see Terminology) |
|  | unit / scale | none; range 0-65535 | raw byte, rendered as text (fmt 15); unknown codes render as a dash line | code list | very high |
|  | values / enum | Table 9 (Modbus PDF pp.26-27): 15 codes | 16 texts (see table below), rendered for every code | Table 17.3 (p.76): same codes **plus 0x11 / 0x19**, **minus 0x01** | see table |

Value table (HMI text read off the screen; codes rendered through the shared
status-text lookup — every code via `NextStatus`, and `0x01` additionally via the
`Status` row itself):

| code | Modbus PDF (Table 9) | HMI text | 12000XP manual (Table 17.3) | rating |
|---|---|---|---|---|
| `0x00` | Standby | `Standby` | Standby | very high |
| `0x01` | Fault | `Fault Status` | *(not listed; "Fault Status" appears in Fig 14.3, p.45)* | high |
| `0x02` | Programming | `Flash Status` | FW Updating | very high (wording differs) |
| `0x04` | PV on-grid | `PVGridOn` | PV On-grid | very high |
| `0x08` | PV Charge | `PVCharge` | PV Charge | very high |
| `0x0C` | PV Charge + on-grid | `PVChargeGridOn` | PV Charge On-grid | very high |
| `0x10` | Battery on-grid | `BatGridOn` | Battery On-grid | very high |
| `0x11` | — | `Bypass` | Bypass | high |
| `0x14` | PV + Battery on-grid | `PVBatGridOn` | PV & Battery On-grid | very high |
| `0x19` | — | `PVChargeBypass` | PV Charge + Bypass | high |
| `0x20` | AC Charge | `ACCharge` | AC Charge | very high |
| `0x28` | PV + AC charge | `PVACCharge` | PV & AC Charge | very high |
| `0x40` | Battery off-grid | `BatGridOff` | Battery Off-grid | very high |
| `0x80` | PV off-grid | `PVGridOff` | PV Off-grid | very high |
| `0x88` | PV charge + off-grid | `PVChargeGridOff` | PV Charge Off-grid | very high |
| `0xC0` | PV + battery off-grid | `PVBatGridOff` | PV & Battery Off-grid | very high |
| other (`0x03`, `0x05`, `0xFF` tried) | — | dash line `-------` | — | medium (HMI only; 12000XP manual silent on unlisted codes) |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` case 0 = `ldrb [0x2000d0e4+0xa0]` → `0x2000d184` (u8, zero-extended; probe `0x1234 → 0x0034`). Writer: only the classifier `sub_0801a678` (11 stores, see "Classifier exceptions").
- **HMI end:** Other-tab filler `sub_0800e60a` copies `0x2000d184` into the `Status:` row value (`0x20001708`, fmt 15) and `BANK+0xdb` (`0x2000cf37`) into `NextStatus:` (`0x20001718`). Both rows render through the same 16-entry text table.
- **Render check:** seeded `0x2000cf37` = each code above → `NextStatus:` shows the texts in the table; forced the classifier's output `0x2000d184 = 0x01` (code hook after its store) → `Status: Fault Status`. Default boot shows `Status: Standby`.
- **Overview area (3):** in every render it showed the active warning (`Warning:06`, from the harness's W006) rather than the state text, so the overview's mapping of State → text was not observed.
- `NextStatus` (`BANK+0xdb`) is **not** IR 0; on Modbus it is the low byte of IR 21 (`Run_Trace`<<8 | `NextStatus`, bytes `0x2000cf34`/`0x2000cf37`; see [IR020_025](IR020_025-EPS-output.md)).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 0 1`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 0 | byte `0x20009aff` | `5070` hi | Data › Other (p16) `Status`, u8 3.0 digits (raw number) |

The neighbouring `StatusPre` (`5070` lo), `SubStatus` / `SubStatusPre` (`5071`) are LCD-only diagnostics.

**Same-RAM proof:** `trace18k.py` seeds `0x20009aff` and reads IR 0 low byte = VP `5070` hi; p16 draws it as u8 3.0 digits with no unit, next to the painted label `Status`. VP `5070` appears on no other page (`dgus.py vars --vp 0x5070`): the 18kPV LCD has no status-to-text mapping, so only the number is ever shown.

**18kPV manual:** the parallel-configuration steps (18kPV manual p.31) say to put the unit in standby and check that the inverter status reads `0`. That agrees with the LCD showing the raw code and with the Modbus PDF's `0x00` = Standby, so code `0x00` is very high. No 18kPV manual page lists the other codes (searched: status, working mode, mode code, Standby; fault/alarm lists p.69-70 are FaultCode/WarningCode, not IR 0). The 12000XP's Table 17.3 is not evidence for the 18kPV. The firmware trace below lifts the other codes to medium.

#### Where the 18kPV's IR 0 comes from (static trace + emulated, 2026-12)

**Writer.** Only two functions store `0x20009aff` (`tools/ramxref.py`):
- **`sub_080245cc`**, the task that receives the 40-byte telemetry frame into `0x2000952c` (header `0x44`, CRC
  checked; the frame that also carries `Pinv`/`Prec`/`Peps`, see [IR 153-235](IR153_235-beyond-spec.md#load-power-on-the-18kpv-ir-170-ir-114--static-trace)).
  It copies **frame byte 1 verbatim** into IR 0 (`0x080246fa`). There is **no secondary-mode merge** like the
  12000XP's: frame byte 2 goes to `0x20009b00` and only decides when the LCD-side copy `0x20009b01` follows
  IR 0, and byte 3 goes to `0x20009b02`. The ARM changes IR 0 only in three places:
  - **link loss → `0x01`.** After 101 empty reads (`0x20009a76`), it sets FaultCode bit 0 (E000; the LCD and the
    18kPV manual p.69 call it `M3 Rx failure`, the ARM not receiving from the DSP) and writes IR 0 = 1 (`0x08024b48`).
    The 12000XP doesn't do this: a fault there never changes IR 0.
  - **FaultCode bit 22 or bit 14 alone → `0x00`.** When the frame sets one of them, the ARM clears that bit,
    latches it elsewhere (`0x20009628` bits 1 / 5), and, if FaultCode is then 0, writes IR 0 = 0
    (`0x080248cc`, `0x08024a7a`). What those two bits mean here isn't traced.
- **`sub_08024320`**, the update state machine (`0x20009b11` steps 3→4 and 5→6), writes IR 0 = **2** (`0x080243a4`,
  `0x080243c6`).

**Readers that branch on a code.** These are what make the codes more than numbers on the 18kPV:
- **Power publishing, `sub_08011850`** (emulated once per code, `python3 tools/emu18k_power.py publish`, with every source power seeded distinct and
  `0x200098dc` = 0). The ARM serves a live power register only when the mode says that flow exists:

  | IR 0 | Ppv IR 7-9 | Pcharge IR 10 | Pdischarge IR 11 | Pinv IR 16 | Prec IR 17 | Peps IR 24 |
  |---|---|---|---|---|---|---|
  | `04` `08` `0C` `80` `88` (PV …) | yes (rebalanced) | yes | 0 | yes | 0 | yes |
  | `10` `14` (battery on-grid) | yes | 0 | yes | yes (substitute) | 0 | 0 |
  | `20` `28` (AC charge) | yes | yes (substitute) | 0 | 0 | yes | 0 |
  | `40` `C0` (battery off-grid) | yes | 0 | yes | 0 | 0 | yes (substitute) |
  | **`60`** | **0** | yes | 0 | 0 | yes | yes |
  | `00` `01` `02` `03` `11` `19` `FF` … | 0 | 0 | 0 | 0 | 0 | 0 |

  Each Table 9 group publishes the flows its name implies: no discharge in PV-only modes, no inverter
  output while AC charging, and no grid terms off-grid. With `0x200098dc` bit 7 set, `80`/`88` publish
  `Prec` in place of `Pinv`.
- **Energy integration, `sub_0800e0e4`**: each counter runs only in certain IR 0 states (table in
  [IR 28-59](IR028_059-energy-counters.md#how-the-18kpv-counters-accumulate-static-trace--emulated-2026-12)).
  It tests the code as bits: bit 2 / bit 4 for on-grid inverting, bit 3 / bit 5 for charging, bit 6 / bit 7
  for off-grid, and `0x60` is singled out twice.
- **Front-panel LEDs, `sub_0800f110`** (`sub_08015634` drives LED 1 = PC10, LED 2 = PB11, LED 3 = PC8):
  IR 0 = 1 lights LED 2 only. IR 0 ≥ 3 (any running code) lights LED 1. IR 0 = 0 or 2 lights neither.
  LED 3 follows WarningCode ≠ 0. During an update (`0x20009b11` ≠ 0) LED 1 blinks. That matches the
  18kPV manual's LED table (p.68: green solid = normal, green flashing = upgrading, yellow = warning,
  red = fault) if LED 1 is green, LED 3 yellow and LED 2 red. The pin-to-colour mapping is inferred
  from that match, not traced.
- **`0x03` is not a code.** The three `cmp #3` sites (`0x0800f1d8`, `0x080138aa`, `0x08013ae2`) are `≥ 3`
  tests, meaning "running".

**18kPV value table** (rating per [provenance.md](provenance.md); the LCD renders every code as a bare number):

| code | Modbus PDF (Table 9) | 18kPV firmware behaviour | 18kPV rating |
|---|---|---|---|
| `0x00` | Standby | no flows published; LEDs 1 and 2 off | very high (manual p.31 + Modbus PDF) |
| `0x01` | Fault | written by the ARM with E000 on link loss; fault-LED branch; no flows | medium (firmware + Modbus PDF; the manual ties red to "fault", but not to this code) |
| `0x02` | Programming | written by the ARM's update state machine; no flows | medium (firmware + Modbus PDF) |
| `0x04` `0x08` `0x0C` `0x80` `0x88` | PV on-grid / PV charge / PV charge + on-grid / PV off-grid / PV charge + off-grid | PV group, see table above | medium (firmware + Modbus PDF) |
| `0x10` `0x14` | Battery on-grid / PV + battery on-grid | battery-discharge group | medium |
| `0x20` `0x28` | AC charge / PV + AC charge | rectifier-charge group | medium |
| `0x40` `0xC0` | Battery off-grid / PV + battery off-grid | off-grid discharge group | medium |
| `0x60` | — | a group of its own: Prec + Pcharge + Peps, **PV forced to 0**; excluded from Erec and Eeps | low (name ours, inferred from the bits: *AC charge + off-grid output*. No document lists it) |
| `0x11` `0x19` | — (12000XP: Bypass / PV charge + bypass) | no flows published (as standby), though some bit-tested energy gates still fire on them | low (the 18kPV ARM never writes them and doesn't dispatch on them) |

Still open on the 18kPV: which conditions make the DSP send `0x60`, and the LED colours on a real unit.

### Terminology / discrepancies

- Modbus PDF "operating mode" / 12000XP manual "status" / HMI `Status` / 18kPV LCD `Status` — same field. HMI texts are camel-case abbreviations (`BatGridOn` = Battery on-grid).
- **0x02:** Modbus PDF "Programming", 12000XP manual "FW Updating", HMI "Flash Status" — all firmware update.
- **0x11, 0x19:** in the 12000XP manual and the HMI, absent from the Modbus PDF's Table 9. The ARM classifier produces both explicitly. Modbus PDF silent → high, not very high.
- **0x01 Fault:** in the Modbus PDF and HMI, missing from the 12000XP manual's Table 17.3; the manual's Fig 14.3 (p.45) has a "Fault Status" panel whose text matches the HMI's `Fault Status` (manual agreement on the text, so high), but the manual never ties it to a code, so the Modbus PDF's `0x01` boost to very high isn't taken.
- **Correction:** the "pure pass-through" claim (T06b) holds only while `BANK+1 ∉ {2, 8}` and no update flag is set — see "Classifier exceptions".

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **18kPV (no test yet):** the IR 0 power-publish groups are reproduced by `tools/emu18k_power.py publish`, a probe rather than a test.
- **State classifier:** [`test_classify.c`](../../../tests/test_classify.c) (`make test`) covers `inv_classify()` — IR 0 is a **pure pass-through** of the mode byte (canonical, LCD 0x11/0x19, and non-canonical bytes alike), and a relayed/local fault composes into the FaultCode without changing IR 0 (docs/22, T06a/T06b). `main.c` publishes IR 0 via `state_publish()`. The same file checks `inv_state_merge()` (the secondary-mode-byte merge) against the 16 factory-probed vectors.
- **Factory oracle + ours e2e (T06b):** [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_usart2_classifier_is_pure_passthrough` + `test_usart2_mode_reaches_ir_state` (mode byte on the USART2 wire → IR_STATE verbatim; fault → FaultCode, not IR 0); ours [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) `test_usart2_mode_classified_passthrough_e2e`.
- **Secondary-mode merge:** factory oracle `test_usart2_classifier_secondary_mode_merge` ([`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py)) and ours `test_usart2_secondary_mode_merge_e2e` ([`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py)), sharing `STATE_MERGE_VECTORS` in [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py).
- **IR 0 (State):** engine read path — [`test_modbus.c`](../../../tests/test_modbus.c) reads `IR_STATE`. Also the run-enable relay contract: [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `RUN_STATES`/`NONRUN_STATES` drive PC6 from the State value, held by `test_relay_follows_working_mode` in [`test_arm_sim_self_only.py`](../../../tests/test_arm_sim_self_only.py) / [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py).
