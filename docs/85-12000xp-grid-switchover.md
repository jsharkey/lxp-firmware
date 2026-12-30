# 12000XP: when it leaves the grid, and how the DSP measures it

From running the factory ARM (`ceaa-07xx_vE_260214`) and DSP (`CEAA-xx09_vE_260113`) together on a simulated grid
([`tools/dsp_link.py`](../tools/dsp_link.py), tests: `make test-dsp-grid`).  Nothing here was checked on a real unit.

Marks: ✅ seen in the emulator, 📖 read in the DSP's code only, 🟡 inferred.

## Limits

| Check | Leaves the grid | Takes it back 📖 | How fast |
|---|---|---|---|
| Voltage high | over 280 V ✅ | under 270 V | about 0.2 s ✅ |
| Voltage low, HR 146 = 0 (APL, wide) | under 90 V ✅ | over 100 V | about 0.2 s ✅ |
| Voltage low, HR 146 = 1 (UPS, narrow) | under 170 V ✅ | over 180 V | about 0.2 s ✅ |
| Frequency, HR 91 = 60 | outside 55-65 Hz ✅ | 57-63 Hz | about 0.2 s ✅ |
| Frequency, HR 91 = 50 | outside 40-55 Hz (55 ✅, 40 📖) | 42-53 Hz | about 0.2 s ✅ |
| Waveform: sum of a quarter cycle | 0 V, 300 V ✅ | | within one cycle ✅ |

- The tests bracket each ✅ limit from both sides: 85/95, 165/175, 278/284 V and 54.7/55.3, 64.7/65.3 Hz.  An 85 V dip of 0.1 s is ridden through.
- **HR 25-53 have no part in this.**  The ARM never sends them to the DSP ([grid protection](wiring/ARM-UART5-dongle/topics/grid-protection.md)).
  HR 146 and HR 91 are the only limits here that can be set.
- After an outage of 0.06 to 0.5 s, the relays close again 0.45 to 0.6 s after the grid returns ✅.  One earlier boot, made with a slower DSP
  clock, took 4.1 s; not explained ⚠️.
- The waveform sum runs over 24 samples in 50 Hz mode and 20 in 60 Hz mode.  In that same earlier boot the change of mode left four old samples in it, so it
  tripped at 258 V until the first trip cleared it.  In normal boots of the emulator this doesn't happen, so whether a real unit can do it is open ⚠️.

## What it needs to run

On grid with the output on ✅: ARM inputs PC13 (output switch) and PD8 (detect) high, HR 21 = 0x201, a battery (HR 0 = 0x99C0 for lead-acid; the default lithium
setting waits for a BMS), and an AC First window (HR 152/153).  Without AC First it runs from the battery although the grid is good.

## What the DSP measures

The DMA leaves eight results each of ADC A, B and C at `0xC000`, `0xC010` and `0xC020`, twice over, once per PWM period (19.2 kHz).  GPIO bits 11 and 13 of
`0x7F09` step an external switch, so the inputs marked "way" are shared (way = 2 x bit 11 + bit 13).

| Input | Signal | Result (0.1 V unless noted) |
|---|---|---|
| C6 | grid L1-L2 | `0xABD0` |
| B6, A6 way 1 | grid L1, L2 | `0xABDF`, `0xABE0` |
| B1 way 0, and B6, A6 way 2 | output, and its two legs | `0xABD5`, `0xABDD`, `0xABDE` |
| A4 | battery (0.01 V) | `0xABC6` |
| B3; A2, B2 | DC bus; its halves | `0xABC7`; `0xABCE`, `0xABCF` |
| B7 way 2, A6 way 0 | heatsink sensors (0.1 °C) | `0xABCC`, `0xABCD` |

AC volts to counts: 2040 (some legs 2048) + V x 10240 / 2258.  The grid frequency is `0xABF8` (0.01 Hz), timed by eCAP2 from both zero crossings.

| Word | Meaning |
|---|---|
| `0xADE8` | mode: 0 standby, `0x0101` fault, `0x1010` on grid, `0x4040` off grid; `0x4010` while leaving the grid |
| `0xAFA0` | grid quality: 1 voltage trip, 2 frequency trip, 4 waveform bad, 8 no zero crossings, `0x20` voltage good |
| `0xAF43`-`0xAF46` | voltage limits: high trip, low trip, high back, low back |
| `0x7F09` bits 9, 10 | bypass relays, grid to output |
