# DSP SCI-C ↔ redundant / "safety" CPU

**Authoritative** for this link. What the chip is, which models have one, and its faults: [docs/98](../98-safety-cpus.md). The older trail, partly wrong: [docs/29](../29-safety-cpu.md), [docs/30](../30-safety-cpu-arm-handoff.md).

The safety CPU ("M8" in the manuals) sends the DSP a second reading of the grid voltage and the unit's temperatures. The DSP compares and decides.

> **Corrected 2026-12.** Earlier versions said that the safety CPU votes, gates the DSP and reports to the ARM. The DSP code shows none of that.

## Endpoints

| end | port | confidence |
|---|---|---|
| TI C2000 control DSP | **SCI-C**: GPIO62 in, GPIO63 out | ✔ registers read in 18kPV `1C` and `2B`; ~ which pin is which, from TI's table |
| safety CPU | *(part and pins unknown)* | ✔ that something must be there |

**Models:** the 18kPV family, the XR 60, and LuxPower's LXP, ACS, GEN and TriP lines. No such link in any 12000XP or 6000XP image ([table](../98-safety-cpus.md#which-models-have-one)).

## Physical

About 9600 baud, 8N1 (divisor `0x186`, SCI-A has the same). The electrical type between the chips isn't known.

## Framing

30 bytes each way. CRC-16/MODBUS over the first 28 bytes, high byte first; so are all values.

**Safety CPU to DSP**, `T` (0x54) first. How often isn't known, but more than about once a second.

| byte | what | proof |
|---|---|---|
| 1 | bit 3: it receives nothing from the DSP, **E031**. Bits 0-2: fault bits 28-30 up to DSP `1C`, ignored after | ✅ emulated / static |
| 2-3, 4-5, 12-13, 14-15 | temperatures, signed, 0.1 °C: IR 65, 66, 64, 108 | ✅ emulated |
| 6-7 | grid voltage, 0.1 V | ✅ emulated |
| 8-9 | another AC value, probably the frequency | guess; only a debug command shows it |
| 10-11 | a temperature on older families, unused here | static |
| 16 | status; bit 0 goes on to the ARM | static, meaning unknown |
| 17-27 | never read | static |

**DSP to safety CPU**, `D` (0x44) first, every 108 ms ✅ emulated: byte 1 = operating state (IR 0's code), byte 2 = two bits, probably about a grid relay; the rest 0. No measurements.

## What the DSP makes of it

| | |
|---|---|
| E017 | 11 rounds of 108 ms without a frame, or 11 bad CRCs in a row. Gone with the next good frame. ❌ The XR 60 misses the silence ([Q147](../31-factory-quirks.md)) |
| E027 | over 50.0 V apart in 200 frames, while synchronised to the grid. Gone after 200 frames under 20 V. HR 110 bit 11 switches it off |
| E025 | a temperature out of range in 6 frames |

All emulated, except the count for E025 and the exact number of rounds and bad frames (static). Each stops the inverter; the grid relay stays closed.

In 18kPV DSP `1C`: task `0x9b79d`, comparison `0x9b742`, receiver `0x851c2`.

## Open

The part, the frame rate, bytes 8-11 and 16-27, and whether it has its own say over the relays: [docs/98](../98-safety-cpus.md#open).
