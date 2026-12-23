# IR 77 — ACInputType

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. [Index](registers.md) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | models | name | description | metadata source |
|---|---|---|---|---|---|
| IR 77 b0 | ACInputType | all | AC input source | Which source is on the AC input. Mask the bit: the rest of the word holds other flags. 0 = grid; 1 = generator. **12000XP:** The path from a live generator input isn't traced end to end. | HMI trace |
| IR 77 b1 | ACCoupleFlow | all | AC-couple power present | Set while AC couple is active and its power (IR 153) isn't 0. The name is ours. **18kPV:** The LCD draws its AC-couple arrow from this bit. What sets it isn't traced. **XR 60:** More than about 135 W flows in at the generator port with AC couple on. | firmware trace |
| IR 77 b2 | ACCoupleActive | all | AC couple active | Whether AC couple is on. The name is ours. **12000XP:** Enabled (HR 179 bit 11) and engaged. **18kPV:** A copy of the enable setting (HR 179 bit 11) only. **6000XP:** Enabled (HR 179 bit 11) and engaged. **XR 60:** A copy of the enable setting (HR 179 bit 11) only. | HMI trace |
| IR 77 b3 | SmartLoadFlow | 12000XP, 18kPV (unconfirmed), 6000XP, XR 60 | Smart-load power present | Set while Smart Load is active and its power (IR 232) isn't 0. The name is ours. **XR 60:** More than about 135 W flows out with Smart Load on. | firmware trace |
| IR 77 b4 | SmartLoadActive | 12000XP, 18kPV (unconfirmed), 6000XP, XR 60 | Smart Load active | Whether Smart Load is on. The name is ours. **12000XP:** Enabled (HR 179 bit 13) and engaged. 0 also when the firmware is older than 07xx, which has no Smart Load flags. The rating waits for a test on a real unit. **6000XP:** Enabled (HR 179 bit 13) and engaged. The rating waits for a test on a real unit. **XR 60:** A copy of the enable setting (HR 179 bit 13) only. | firmware trace |
| IR 77 b5 | StatusBit77_5 | 12000XP, 18kPV (unconfirmed), 6000XP, XR 60 (unconfirmed) | Status bit 5 | Set on every pass of the status routine. Its meaning isn't known. The name is ours. **12000XP:** So the word reads 0x20 at boot. | firmware trace |
| IR 77 b6-15 | StatusBits77_6 | all | Status bits 6-15 | Not traced on any model. The name is ours. | firmware trace |

## Behavior

- ⚠️ **Not on a GridBOSS.** IR 77 there is [the high word of the grid export total](GB-IR042_119-energy.md).
- **Mask bit 0 to read the AC source** (0 grid, 1 generator). The Modbus PDF describes a plain 0/1 register, but the word also carries
  status flags and reads `0x20` at boot on the 12000XP.
- **Bit 0 means the same on all three models.**
- **Bit 2 differs.** On the 12000XP it says AC Couple is enabled **and engaged**. On the 18kPV it is a copy of the enable setting
  (HR 179 bit 11). On the 6000XP it means what it does on the 12000XP: enabled **and engaged**.
- **Bits 1 and 3-5 work the same on the 12000XP and 6000XP;** they aren't traced on the 18kPV, and bits 6-15 on no model.
- **12000XP firmware before `07xx` doesn't have the Smart Load flags** and reads 0 here
  ([trace](IR153_235-beyond-spec.md#older-12000xp-firmware)). A 0 in bit 4 then doesn't mean Smart Load is off.

## 12000XP

> Firmware: `ceaa-07xx`.

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 77 b0 | ACInputType | enum | 1 | 0 | yes | high | yes (area 6, pylon / generator icon) |
| IR 77 b1 | ACCoupleFlow | bool | — | — | no | medium | no |
| IR 77 b2 | ACCoupleActive | bool | — | — | yes | high | yes (shows the AC-couple block) |
| IR 77 b3 | SmartLoadFlow | bool | — | — | no | low | no |
| IR 77 b4 | SmartLoadActive | bool | — | — | no | high (user override, provisional) | no |
| IR 77 b5 | StatusBit77_5 | bool | — | — | no | low | no |
| IR 77 b6-15 | StatusBits77_6 | bits | — | — | no | low | no |

### Where the data comes from

- **Served from:** u16 `0x2000d0e6` (`0x2000d0e4+2`), raw. `sub_0801a678` writes the flags on every pass.
- **Shown as:** no text label. The home overview's area 6 shows a pylon with grid V/F or a generator icon with generator V/F (bit 0), and
  the AC-couple block (bit 2).

| bit | set when | set at |
|---|---|---|
| 0 | the safety-bank status words say generator ([rules](#bit-0-source)) | `0x0801a7ea…0x0801a868` |
| 1 | bit 2 is set and IR 153's slot `0x2000d160` ≠ 0 | `0x0801a8d2` |
| 2 | HR 179 b11 ACCoupleEn (config `0x2000c85c+0x23` bit 11) is on **and** the AC-couple controller `sub_08035724` has engaged (`0x2000d9c8` bit 6) | `0x0801a88a` |
| 3 | bit 4 is set and IR 232's slot `0x2000d164` ≠ 0 | — |
| 4 | HR 179 b13 SmartLoadEn is on **and** Smart Load has engaged (`0x2000d9c8` bit 5) | — |
| 5 | always; this is the `0x20` boot value | `0x0801a922` |

#### Bit 0 source

`BANK+0xbc` bits 29-30 if non-zero (value 1 → grid, 2/3 → generator); otherwise `+0xbc` bit 20 or `+0xb8` bits 5+19 →
grid, `+0xbc` bit 31 or `+0xb8` bits 29+30 → generator. **Still open:** driving bit 0 end-to-end from a live grid/generator input through
USART2.

#### Values seen (emulated)

| state | IR 77 |
|---|---|
| boot, or AC Couple off | `0x20` |
| AC Couple engaged, inbound smart-port power | `0x26` |
| AC Couple engaged, no inbound power | `0x24` |
| Smart Load engaged, outbound power | `0x38` |
| Smart Load engaged, no outbound power | `0x30` |

### When AC Couple and Smart Load engage

Both controllers were driven through their real thresholds over Modbus
([controller test](IR153_235-beyond-spec.md#smart-load-port-controllers-vs-the-manual-dynamic-test); full chain under
[IR 153](IR153_235-beyond-spec.md#ir-153--ac-couple-power)).

| | AC Couple (bit 2) | Smart Load (bit 4) |
|---|---|---|
| on | ≤ HR 222 / HR 220 start | ≥ HR 213 / HR 215 start, and on-grid PV > HR 217 at each pass (bypassed in states `0x40`/`0x80`); or HR 179 b15 Grid Always On while on-grid |
| off | ≥ HR 223 / HR 221 end | below HR 214 / HR 216 end |
| states | battery off-grid, or on-grid with HR 21 b15 | — |

- HR 120 DischgCtrlType chooses voltage or SOC limits.
- Bit 2 follows on the next control pass; the ARM has no ~5 min delay as the manual (p.43) describes. The engaged state is forwarded as
  IR 597 b2 (`0x2000d810`) in the DSP config push, so any delay would be downstream.
- While bit 2 is set the home screen draws the AC-couple block (`sub_0800bb04`: an AC-coupled-PV icon plus the
  [IR 153](IR153_235-beyond-spec.md#ir-153--ac-couple-power) value), and `sub_0800b1c8` moves the PV block aside.
- **HR 146 LineMode doesn't affect IR 77:** writing LineMode 0/1/2 leaves it at `0x20` (T27).
- **Our firmware** doesn't fill IR 77 yet. It is one of the T23 "ours-unpopulated IR" set (IR 77, 80, 83, 88, 89, 113, 125, 126).

### Why these ratings

| field | basis |
|---|---|
| bit 0 | **high:** the rendered HMI proves the encoding, the 12000XP manual p.44 (Table 14.1 / Fig 14.2, area 6) has the same two states, and the Modbus PDF p.10 has the same encoding ("for 12K hybrid"). Not very high, because the manual gives no code |
| bit 1 | **medium:** dynamic firmware trace; no document (see [Conflicts](#conflicts)) |
| bit 2 | **high:** rendered HMI AC-couple block + 12000XP manual §13.2 p.43 and p.59 (Fig 14.28, DisCharge p3) agree on what engaged means and when it switches. The differences: no ~5 min delay, the start compare is ≤, and the manual doesn't state the state gates |
| bit 3 | **low:** dynamic firmware trace; no document |
| bit 4 | **high by user override, provisional** (owner decision, 2026-12), pending a real-unit test with a smart load running ([overrides](provenance.md#user-overrides)). **Evidence alone: medium:** firmware trace + 12000XP manual §13.1 p.43 (on when PV exceeds Start PV and SOC/voltage reaches start, off at the end limit or when PV drops). No screen element shows it |
| bits 5, 6-15 | **low:** bit 5 is set on every pass, meaning unknown; bits 6-15 not traced |
| whole word | **conflict** on its range: see [Conflicts](#conflicts) |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 77 78` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 77 b0 | ACInputType | enum | 1 | 0 | no | medium | yes (pylon / generator icon, VP `5031`) |
| IR 77 b1 | ACCoupleFlow | bool | — | — | no | low | yes (AC-couple block arrow VP `50AA`, from the same bit of `0x200098e1`) |
| IR 77 b2 | ACCoupleActive | bool | — | — | yes | high | yes (AC-couple block icon VP `505A`, icon 382, from the same setting bit `0x200089b7` bit 3) |
| IR 77 b3 | SmartLoadFlow | bool | — | — | no | low | no |
| IR 77 b4 | SmartLoadActive | bool | — | — | no | low | no |
| IR 77 b5 | StatusBit77_5 | bool | — | — | no | low | no |
| IR 77 b6-15 | StatusBits77_6 | bits | — | — | no | low | no |

### Where the data comes from (18kPV)

IR 77 is put together by the bank serializer (emulated, each byte seeded alone):

| bit | from | LCD |
|---|---|---|
| 0 | bit 0 of byte `0x20009b25` | home page (p8) icon VP `5031`: 0 → icon 49 (grid pylon), 1 → icon 102 (generator) |
| 1 | bit 1 of `0x200098e1` (2 or 3 gives `0x02`; 1 or 4 gives 0) | AC-couple block arrow VP `50AA` |
| 2 | bit 3 of `0x200089b7`, which is HR 179 bit 11 `ACCoupleEn` ([HR176_180](HR176_180-power-caps-fans-FunctionEn2.md)) | AC-couple icon VP `505A`: 1 → icon 382, 0 → nothing drawn ([IR 153-235](IR153_235-beyond-spec.md)) |
| 3-7 | the same byte `0x20009b25`, copied whole | nothing |
| 8-15 | no source found | nothing |

- **Bit 0:** VP `5031` is a raw copy of `0x20009b25` (`tools/dwin_vp_trace.py`: probe `0x45` → `0x45`; `dgus.py vars --vp 5031`; icons from
  `48_*.icl`). The voltage field `5034` next to it and the power fields `503A`/`504D` also read that byte, as a selector by the look of
  it (not rendered).
- **Bit 2 is the enable itself.** Nothing else gates it in the serializer, unlike the 12000XP, where the controller must also be engaged.

### Why these ratings (18kPV)

| field | basis |
|---|---|
| bit 0 | **medium:** the LCD trace gives both states from the same RAM, and the Modbus PDF agrees on the encoding. The 18kPV manual pictures only the grid state (home-screen figure p.30: pylon with grid V/Hz) and never mentions a generator icon (searched "icon", "home screen", "generator" in §9, in every revision). So it isn't marked traced |
| bit 2 | **high:** LCD icon VP `505A` from the same bit ([seeding](#trace-evidence-18kpv)) + 18kPV manual p.50 (Advanced figure, `AC couple` checkbox) and p.29 (AC-coupling text), the same evidence as HR 179 b11. The block is drawn on the [AC-couple screenshot](provenance.md#18kpv-ac-couple-screenshot), with AC couple running. No Modbus PDF row |
| bits 1, 3-15 | **low:** not traced. Bit 1's source `0x200098e1` also feeds VP `5051`/`50AA`, but neither proves a meaning; bits 3-15 reach no LCD field |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 77 b0 | ACInputType | enum | 1 | 0 | yes | high | yes (area 8: icon 34.04 / 34.08, traced; GRIDA/GRIDB p.39) |
| IR 77 b1 | ACCoupleFlow | bool | — | — | no | low | no |
| IR 77 b2 | ACCoupleActive | bool | — | — | yes | high | yes (area 8: adds the AC-couple power page, page 10; LCD traced) |
| IR 77 b3 | SmartLoadFlow | bool | — | — | no | low | no |
| IR 77 b4 | SmartLoadActive | bool | — | — | no | high (user override, provisional) | no |
| IR 77 b5 | StatusBit77_5 | bool | — | — | no | low | no |
| IR 77 b6-15 | StatusBits77_6 | bits | — | — | no | low | no |

### Where each register lives (6000XP)

- **Served from:** u16 `0x20006b3a` raw, all bits.
- **Bit 0 is shown** in the grid area (area 8) as an icon: 34.08 while set, 34.04 while clear (code `0x08006d7c`). Seeding `0x20006b3a` from
  the boot value `0x20` to `0x21` swaps the two (`tools/seg6k.py icons`).
- **Bit 2** is set by the state classifier `sub_08013674` (`0x08013848`-`0x0801387a`) when HR 179 b11 is on **and** the AC-couple
  controller `sub_0801afd4` has engaged (`0x200072cc` bit 6); otherwise it is cleared. Same conditions as the 12000XP.
- **Bit 2 on the LCD:** it adds a tenth page to the grid area's cycle (code `0x08006d34`). That page (`0x08006ff4`) draws
  `0x20006bb0`, the RAM of [IR 153](IR153_235-beyond-spec.md#6000xp) (AC-couple power), in kW. [Trace](#trace-evidence-6000xp).
- **Bits 1-5 are built like the 12000XP's** (`sub_08013674`, `0x08013848`-`0x08013902`): bits 2 and 4 are the HR 179 enable AND the
  engaged flag (`0x200072cc` bits 6 and 5), bits 1 and 3 add a non-zero IR 153 / IR 232, bit 5 is always set. Both images agree on bits
  3 and 4 in 600/600 steps with the Smart Load controllers running ([trace](IR153_235-beyond-spec.md#ir-232-on-the-6000xp)).
- **Bits 1 and 3-15** aren't shown.

### Why these ratings (6000XP)

| field | basis |
|---|---|
| bit 0 | **high:** LCD trace + 6000XP manual p.39, whose figures show `GRIDA` (utility) or `GRIDB` (generator) as the AC input + the Modbus PDF for the bit's meaning. Not very high, because the glass layout is unknown, so which icon is which label isn't shown |
| bit 2 | **high** by [rule A](provenance.md#6000xp-lift-rules-owner-decision-2026-12), kind 3, which carries the 12000XP's rating over: same value on both images in 840/840 steps, set in 196 (`tools/parity6k.py engage`). Also LCD traced: the bit adds the AC-couple power page (`tools/seg6k.py accouple`). The 6000XP manual p.24 describes the same behaviour, engaging below the start SOC or voltage, but names neither the page nor a status bit |
| bit 4 | **high by user override, provisional** (owner decision, 2026-12), pending a real-unit test with a smart load running ([overrides](provenance.md#user-overrides)). **Evidence alone: medium:** firmware trace + 6000XP manual p.50 (setting 31, Smart Load by SOC or voltage and PV power), the same basis as on the 12000XP. No LCD element shows it |
| bits 1, 3, 5-15 | **low:** the 6000XP manual is silent, and the Modbus PDF gives no meaning for these bits. Bit 3 also needs the DSP sign, like IR 232 |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this table. -->
| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 77 b0 | ACInputType | enum | 1 | 0 | no | medium | no |
| IR 77 b1 | ACCoupleFlow | bool | — | — | no | medium | no |
| IR 77 b2 | ACCoupleActive | bool | — | — | no | medium | no |
| IR 77 b3 | SmartLoadFlow | bool | — | — | no | medium | no |
| IR 77 b4 | SmartLoadActive | bool | — | — | no | medium | no |
| IR 77 b5 | StatusBit77_5 | bool | — | — | no | low | no |
| IR 77 b6-15 | StatusBits77_6 | bits | — | — | no | low | no |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 77 | `0x2000eb95` u8, `0x2000e9c2` u16, `0x2000ea72` u16, `0x2000ea6d` u8 … |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 77 bit 0 | **medium:** setting the byte behind this bit makes the firmware count generator energy (IR 124), so it marks the generator as the source |
| IR 77 bit 1, IR 77 bit 3 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): bit 1 = more than about 135 W flowing in at the generator port with AC couple on; bit 3 = more than about 135 W flowing out with smart load on. The Modbus PDF does not name the bits; the manual describes both uses of the port. Bit 1 also needs a DSP flag that was set by hand |
| IR 77 bit 2, IR 77 bit 4 | **medium:** black-box on the ARM (`tools/xr60_trace.py inputs`): plain copies of HR 179 bit 11 (AC couple) and bit 13 (smart load) |
| IR 77 bit 5, IR 77 bits 6-15 | **low:** served; the Modbus PDF does not name this bit and its meaning is not traced |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 77 bit 0 ACInputType | Modbus PDF p.10 | `ACInputType` | 0 or 1: 0 grid, 1 generator ("for 12KHybrid") |
|  | 12000XP HMI | no text label: home overview area 6, pylon or generator icon | rendered: bit 0 clear → pylon with grid V/F, set → generator icon with generator V/F |
|  | 12000XP manual p.44 | `Grid and Generator information` (Table 14.1, area 6) | the area shows grid voltage, frequency and power, or the generator's voltage, frequency and input power |
|  | 18kPV LCD | no text label: home page (p8) icon VP `5031` | value 0 draws the grid pylon (icon 49), 1 the generator (icon 102) |
|  | 18kPV manual p.30 | home-screen figure | shows the grid state only; no generator icon described |
|  | 6000XP LCD | no text label: grid area (area 8), icon 34.04 / 34.08 | bit 0 clear lights 34.04, set lights 34.08 |
|  | 6000XP manual p.38-39 | `Grid and Generator information` (area 8); `GRIDA` (Utility) / `GRIDB` (Generator) | the area cycles grid and generator readings; GRIDA means utility data is shown, GRIDB generator data |
| IR 77 bit 2 | 12000XP HMI | no text label: home-screen AC-couple block | drawn only while bit 2 is set |
|  | 12000XP manual p.43-44 | `AC Couple` | the smart port takes an existing on-grid inverter; coupling starts and stops on SOC/voltage limits |
|  | 6000XP LCD | no text label: grid area (area 8), page 10 | the page exists only while bit 2 is set, and shows the AC-couple power |
|  | 18kPV LCD | no text label: home-page AC-couple icon VP `505A` (icon 382) | drawn from the same setting bit as this one |
|  | 18kPV manual p.50, p.29 | `AC couple` (Advanced figure checkbox) | the AC-couple enable; p.29 describes AC coupling through the GEN port |
|  | Monitor Center Overview p.26, p.39 | `AC Couple Enable/Disable` | the enable for an existing on-grid system on the GEN terminal (the setting, HR 179 b11; on the 18kPV this bit mirrors it) |
| IR 77 bit 4 | 12000XP manual p.43 | `Smart Load` (§13.1) | the smart port powers a load once PV and SOC/voltage reach the start limits, and drops it at the end limits |
|  | Monitor Center Overview p.26 | `Smart Load Enable/Disable` | the enable that turns the GEN terminal into a smart-load output (the setting, HR 179 b13, not this engaged bit) |
| IR 77 bits 1, 3, 5, 6-15 | others | — | silent (no Modbus PDF row: the PDF gives the register as 0/1 only) |

| field | our description vs the Monitor Center |
|---|---|
| IR 77 bit 2 | narrows: the Monitor Center item is the enable setting; on the 12000XP and 6000XP this bit is the engaged state, on the 18kPV the enable itself |
| IR 77 bit 4 | narrows: the Monitor Center item is the enable setting, not the engaged state |

The Monitor Center is silent on IR 77 bits 0, 1, 3, 5 and 6-15.

### Trace evidence (12000XP)

- **Modbus end:** IR getter `sub_0801deec` case 77 reads `0x2000d0e6` raw (probe `0x1234 → 0x1234`).
- **Writer:** `sub_0801a678`, from the bank `0x2000ce5c` ([bit by bit](#where-the-data-comes-from)).
- **Bits 1/2/5 (dynamic, 07 image; seeds re-applied at `0x0801a86a`):** bank `+0x88 = −55550`, `c880 = 0x08`, `d9c8 = 0x40` → `d0e6 = 0x26` and the home screen draws the AC-couple block (`5555W`); `c880 = 0` or `d9c8 = 0` → `0x20`; bank `+0x88 = +55550` → `0x24`.
- **Bits 2/4 against their controllers (dynamic, Modbus readback):** thresholds, PV gate, state gates and the refused b11|b13 write, as in [IR153_235 › controller test](IR153_235-beyond-spec.md#smart-load-port-controllers-vs-the-manual-dynamic-test).
- **HMI end:** overview `sub_0800b51c` at `0x0800b582`: `ldrb [d0e4+2]; lsls #31; bmi` → generator branch (`+0x62` freq, `+0x28` voltage, generator icon) else grid branch (`+0x5e`, `+0x20`, pylon). `sub_0800b1c8` / `sub_0800bb04` test bit 2.
- **Render check** (seed injected at draw entry): `0x2000d0e6 = 0` → pylon, `60.1Hz 240.5V`; `= 1` → generator icon, `59.9Hz 237.8V` (seeds `ceba=6005`, `ce7c=2405`, `cebe=5987`, `ce84=2378`).
  The grid branch shows IR 12 (V) and IR 15 (F), the generator branch IR 13/121 (V) and IR 122 (F).

### Trace evidence (18kPV)

- **Seeding each byte alone** (bank serializer): `0x20009b25` = v gives IR 77 = v (each value tried: 0-4, `0x10`, `0x80`, `0xFF`); `0x200098e1` =
  2 or 3 gives `0x02`, and 1 or 4 gives 0; `0x200089b7` = `0xFF` gives `0x04`, and small values give 0.
- **Bit 2** (bank serializer and telemetry filler `sub_08033d4c`): only bit 3 of `0x200089b7` matters. `0x08` and `0xFF` give IR 77 = `0x0004` and home
  VP `505A` = 1; `0x00`-`0x04`, `0x10`-`0x80` and `0xF7` give 0 for both.
- **Not a match:** `trace18k.py`'s same-RAM proof pairs IR 77 with VP `50AA`, an animation on the home page. That is a ÷100 artefact of the
  mixed word.

### Trace evidence (6000XP)

Bit 2, image `ccaa-xx12xx_comm_250806`:

- **Same controller (static).** 6000XP `sub_0801afd4` and 12000XP `sub_08035724` decode to the same 136 instructions, apart from RAM
  addresses, the battery-voltage offset in the bank (`+8` / `+0xa`) and which bit says the tag 1 record is fresh (1 / 2). The newer
  `ccaa-xx15xx_260519` has it too, at `0x0801b488`, with no other difference; its classifier wasn't checked.
- **Same result (dynamic).** `python3 tools/parity6k.py engage`: 70 random sequences of 12 steps. Both images get the same settings,
  DSP frames (running state, battery voltage) and BMS SOC, then run their own controller and classifier; nothing forces the engaged flag.
  Bit 2 agrees in 840/840 steps and matches the rules in the table below in all of them, with 226 changes of state. As a check on the test,
  a 6000XP image patched to engage in the wrong state fails it.

| case | steps clear | steps set |
|---|---|---|
| HR 179 b11 off | 75 | 0 |
| Battery off-grid (state `0x40`), HR 220/221 SOC limits | 104 | 66 |
| Battery off-grid, HR 222/223 voltage limits | 102 | 68 |
| on-grid (`0x04`, `0x10`, `0x11`, `0x19`), HR 21 b15 export on | 0 | 62 |
| on-grid, export off | 145 | 0 |
| any other state | 218 | 0 |

- **Whole firmware and LCD (dynamic).** `python3 tools/seg6k.py accouple` runs the image under its RTOS, whose own control task calls the
  controller. State `0x40`, HR 222/223 = 50.0 / 54.0 V, AC-couple power held at 567 W:

| HR 179 b11 | battery | IR 77 | LCD grid area |
|---|---|---|---|
| off | 49.0 V | `0x20` | 9 pages |
| on | 53.0 V | `0x20` | 9 pages |
| on | 49.0 V | `0x26` | 10 pages, the last showing `0.56` (`1.23` for 1234 W) |

- **Not covered:** no DSP is emulated and no real unit with an AC-coupled inverter was read. The manual's delay of about 5 minutes (p.24)
  isn't in the ARM controller.

### Conflicts

- **Whole-word range:** the Modbus PDF implies a plain 0/1 register, but the firmware serves a flags word. Masking bit 0 gives the PDF's enum.
- **12000XP bits 1 and 3:** the same kind of evidence (dynamic firmware trace, no document), but bit 1 is rated medium and bit 3 low.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Bits 1-4:** [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py)
  `test_ac_couple_controller_and_ir153` (bit 2 thresholds and state gate, bits
  1/2 with inbound power) and `test_smart_load_controller_and_ir232` (bit 4
  thresholds, PV gate, off-grid bypass). Factory-only oracles, 12000XP image.
- **Bit 2 on the 6000XP:** no test yet; the evidence is two tool runs, `tools/parity6k.py engage` and
  `tools/seg6k.py accouple`.
- **Bits 3 and 4 on the 6000XP:** no test yet; `tools/parity6k.py port` probes both images.
- **Whole-surface parity (T23):** IR 77 is read on both images in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) /
  [`regsweep_expected.py`](../../../tests/regsweep_expected.py) and tracked as a
  **known-diff: ours-unpopulated IR** (factory `0x20`, ours `0` — not yet served). A
  focused oracle awaits the detection source being pinned (above).

## History

- 2026-12: bit 4 raised to high by user override on the 12000XP and 6000XP. On evidence the 6000XP had gone from low to medium,
  once its source was traced.
- 2026-12: 6000XP bit 2 raised from low to high (rule A plus LCD trace).
- 2026-12: 18kPV bit 2 raised from low to high, once its source was found to be HR 179 bit 11.
- 18kPV bit 0 raised from low to medium on the LCD trace.
- IR 77 was first thought to follow HR 146 LineMode; the T27 writes ruled that out.
