# 60 — XR 60 DSP image, and who fills the per-pack battery registers

Two follow-ups to [docs/59](59-xr60-firmware-findings.md): what the XR 60's DSP says about the registers its ARM only passes on, and
where IR 5000-5126 come from on every model. Per-register facts live in the
[per-register files](wiring/ARM-UART5-dongle/registers.md), which are authoritative; this note has the method and the summary.

✅ = shown by running the firmware, 📖 = read from the code only, ❓ = inferred. No real XR 60 or battery bus was observed.

## Images

All proprietary, in the private `lxp-factory`.

| image | used for |
|---|---|
| `xr60/FCAA-07xx_M3_App_20260713` | XR 60 ARM: run in the emulator |
| `xr60/FCAA-xx09_DSP_260715` | XR 60 DSP (C28x, word-addressed `0x80000`-`0xc0000`): decompiled and read here; [docs/61](61-xr60-dsp-emulator.md) later ran it |
| `battery-firmware/BATT_IN280-Z03T13`, `BATT_LL100-Z02T19` | EG4 batteries: their `0x4xx` builder was run |
| six more `BATT_*` images | searched for the same builder |

Ghidra's analysis skipped about 230 stretches of DSP code. Disassembling the gaps by hand gave 971 functions; a search before that
misses writers.

## 1. XR 60: what the DSP adds

### Fault and warning words

The DSP puts its fault and warning bits in the header of each 50-byte frame. ✅ Setting one header bit at a time through the ARM's receive
code gives:

| header byte | goes to |
|---|---|
| 4, 5 | faults 24-31, 16-23 |
| 6, 7 | warnings 24-31, 16-23 |
| `0x2e` bits 0-3 | warnings 12-15 |
| `0x2f` | faults 8-15 |

- ✅ Faults 14 and 22 and warning 24 are diverted to an internal flag byte, so **no register shows them**.
- The ARM sets bits 0-7 of both words and warnings 8 and 9 itself.
- 📖 The condition behind each bit is in [IR 60-63](wiring/ARM-UART5-dongle/topics/faults.md#xr-60). Most fit the XR 60 manual's
  names, whose warning table is also in bit order.

### Words that aren't what the Modbus PDF says

📖 for the meaning, ✅ for the path from the DSP frame to the register.

| register | XR 60 |
|---|---|
| IR 13 | why discharging (low byte) and charging (high byte) aren't allowed |
| IR 14 | grid on/off count |
| IR 22 | why it left on-grid / off-grid running |
| IR 67 | hardware over-current count |
| IR 142, 143 | inverter / rectifier and discharge / charge current limits, A |
| IR 144 | which limit is in force |
| IR 145 | previous DSP state, and a code |
| IR 146, 148, 151 | generator relay change count, relay and grid reasons, parallel-start reason |
| IR 175 | seconds until retry after an off-grid overload |

**Settled since in [docs/64](64-xr60-input-registers-traced.md).** Open when this was written: IR 21 (a DSP code word whose writer wasn't found), IR 174 (an ARM value of unknown meaning), and IR 147, 149, 150
and 152. IR 140 and 141 turned out to be voltages ([docs/61](61-xr60-dsp-emulator.md)). IR 210 has no writer in the image, so it probably reads 0.

### Setting scales

✅ From `tools/xr60_trace.py scales`: real Modbus writes, then the ARM's own settings frame for the DSP.

| setting | scale |
|---|---|
| HR 66, 74, 82 | 0.1 kW, limit 165 on an 18.0 kW unit; sent as a percentage of that limit |
| HR 103 | 0.1 kW, 100 % at 180 on an 18.0 kW unit |
| HR 101, 102 | whole A, capped by an inverter limit and, unless lead-acid, by the battery's own limit |
| HR 176 | 0.1 kW (📖 the DSP multiplies by 100 W); 65535 = no limit |
| HR 177 | 0.1 kW, sent in place of HR 176 while the generator is the source |

✅ A real XR 60 is set to the 18.0 kW rating: EG4's site recognises the model by that code ([docs/65](65-monitor-center-working-mode.md#the-xr-60)). In the blank emulator the limits are those of a smaller
unit, which is why docs/59 found 0-50.

## 2. Who fills IR 5000-5126

**EG4 batteries do, when asked.** This settles the contradiction in [docs/34](34-multi-battery-can.md), which found a live 12000XP with the bank
filled but no sender in the battery images.

1. The inverter sends CAN id `0x405` with eight zero bytes. ✅ All four inverter images build it.
2. 📖 The master battery answers one such request with seven frames per pack, `0x400 | subtype << 5 | pack`.
3. ✅ The inverter's parser stores them and serves them unscaled.

✅ `tools/perpack_fields.py` runs steps 2 (the builder) and 3 with two battery images and all four inverter images. Every word reads back
unchanged, and the frames match the live capture's constants: 450 (45.0 V cut-off), `0xc002` (two packs, both permits on), `Battery_ID_01`.

**Why docs/34 missed it.** Its search looked for the ids as a table, for `0x4a0` as data and for a shift by 5. The builder adds each base to the pack
number with a single instruction (`add.w` with `0x400`, `0x420` … `0x4c0`), and writes `Battery_ID_` one character at a time.

What each word means is in [IR 5000-5126](wiring/ARM-UART5-dongle/topics/battery-packs.md). New:

- IR 5000 / 5001 are protection and alarm bits, IR 5002 the pack count and the charge / discharge permits.
- IR 5003, 5005, 5006, 5007 and 5009 are now certain for EG4 batteries: capacity, the two current limits, the cut-off voltage and the current.
- IR 5016 and 5017 are sensor and cell **numbers**, not status and version. IR 5018 is the battery's firmware version.
- The pack name can be the battery's **serial number**, so logs and captures of IR 5019-5026 may contain one.

**HR 5000-5017 are a separate block** on the XR 60 (✅) and 18kPV (📖): a percentage per pack that the inverter passes to the batteries on CAN
`0x501`-`0x505`. Its purpose isn't known; don't write it.

## Ratings

- **XR 60:** a rating still needs a document's meaning plus fitting firmware behaviour. IR 60, 61 and 63 and eight settings (HR 66, 74, 82, 101-103, 176, 177) reached
  medium; the undocumented words above stay low however clear the code is.
- **IR 5000-5126:** battery firmware counts as evidence up to medium
  ([owner decision](wiring/ARM-UART5-dongle/provenance.md#battery-firmware-owner-decision-2026-12)), so IR 5002-5026 are at least medium on the 12000XP, 18kPV and
  6000XP. IR 5000-5001 stay low, because their bit meanings are inferred. The XR 60 stays low: its battery is about 100 V.

## Reproduce

    python3 tools/xr60_trace.py faults          # also: scales, sochold, dsp
    python3 tools/perpack_fields.py             # 12000xp 6000xp 18kpv xr60
    python3 tools/perpack_probe.py xr60         # paging

The XR 60 commands need `reference/FCAA-07xx_M3_App_20260713.bin` ([how](../reference/README.md)); the per-pack ones read `../lxp-factory`.
