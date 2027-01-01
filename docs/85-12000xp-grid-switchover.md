# 12000XP: when it leaves the grid, and how the DSP measures it

From running the factory ARM (`ceaa-07xx_vE_260214`) and DSP (`CEAA-xx09_vE_260113`) together on a simulated grid
([`tools/dsp_link.py`](../tools/dsp_link.py), tests: `make test-dsp-grid`).  Nothing here was checked on a real unit, except as
in [Against a field unit](#against-a-field-unit).

Marks: ✅ seen in the emulator, 📖 read in the DSP's code only, 🟡 inferred.

## Limits

| Check | Leaves the grid | Takes it back, after a trip of this kind | How fast |
|---|---|---|---|
| Voltage high | over 280 V ✅ | under 270 V ✅ | about 0.2 s ✅ |
| Voltage low, HR 146 = 0 (APL, wide) | under 90 V ✅ | over 100 V ✅ | about 0.2 s ✅ |
| Voltage low, HR 146 = 1 (UPS, narrow) | under 170 V ✅ | over 180 V 📖 | about 0.2 s ✅ |
| Frequency, HR 91 = 60 | outside 55-65 Hz ✅ | 57-63 Hz ✅ | about 0.2 s ✅ |
| Frequency, HR 91 = 50 | outside 40-55 Hz (55 ✅, 40 📖) | 42-53 Hz 📖 | about 0.2 s ✅ |
| Waveform: sum of a quarter cycle | 0 V, 300 V ✅ | | within one cycle ✅ |

- The tests bracket each ✅ limit from both sides: 85/95, 165/175, 278/284 V and 54.7/55.3, 64.7/65.3 Hz.  An 85 V dip of 0.1 s is ridden through.
- **HR 25-53 have no part in this.**  The ARM never sends them to the DSP ([grid protection](wiring/ARM-UART5-dongle/topics/grid-protection.md)).
  HR 146 and HR 91 are the only limits here that can be set.
- **After a full outage the tighter band to come back doesn't apply** ✅: any grid inside the trip limits is taken, seen at 92 V, 275 V, 56 Hz and 64.5 Hz.
  88 V is not.  After a voltage trip (85 or 284 V) it stays off at 98 and 272 V and returns at 102 and 268 V; after a frequency trip it stays off at 56 and
  64 Hz and returns at 58 and 62 Hz.
- Coming back to a grid that isn't at 60 Hz takes longer, 1.4 to 7 s for 56-64.5 Hz ✅, because the inverter gets in phase first ✅: with the grid 90° further the relays closed after 1.2 s, with 180° after 4.1 s, each time with less than 30° left.  If the
  DSP hears nothing from the ARM it doesn't ([Q148](31-factory-quirks.md)).
- After an outage of 0.06 to 0.5 s, the relays close again 0.45 to 0.6 s after the grid returns ✅; the same after 3 s.  After a long outage
  it can take about 4 s, as the grid may be anywhere in its cycle then.
- **Changing HR 91 from 50 to 60 can lower the high-voltage limit until the next trip** ✅.  The waveform check adds up |V| (not RMS) over a ring of 24
  samples in 50 Hz mode, 20 in 60 Hz mode.  The change clears the ring at once, but the new length only applies at the next zero crossing.  More than
  about 6 ms later, samples 20-23 are filled and stay in the sum for good.  Forced at five moments of the cycle, it then tripped at 250 V, 258 V and
  278 V, and twice not at all up to 278 V.  Any trip clears it.  Writing HR 91 = 50, then 60 with the grid connected left the old samples too; four
  normal power-ups at different grid phases did not.  [Q130](31-factory-quirks.md).

## Rapid shutdown (RSD)

The button is ARM input PD8: high = not pressed.  All ✅ in the emulator:

- Pressed for 0.2 s or more, the ARM sets warning W006 (IR 62 bit 6) and the DSP goes to standby.  0.15 s or less is ignored.
- 0.3 s after the press on grid, 0.35 s on battery, the bypass relays are open, the bridge is off, and DSP output pins `0x7F01` bits 9-11 and 14 and
  `0x7F08` bit 8 are low.  What those pins drive isn't traced.  The ARM raises PD10.
- It stays off while pressed, also when the grid goes and returns.  About 1.1 s after release the unit is back on by itself.
- HR 179 bit 14 = 1 turns all of it off, W006 too.
- On battery, IR 20 (output V) still reads the old 220 V for about 2.5 s after the output is off, while the DSP's own reading is 0 at once.  Use IR 0 and
  W006 to see a shutdown, not IR 20.
- In a parallel system the button on either unit stops both: [docs/52 §10](52-parallel-operation.md).
- The ARM also tells an EG4 or LUX battery to shut down, but a press shorter than about 1.5 s can miss it:
  [docs/86](86-live-battery-firmware.md#rapid-shutdown-reaches-the-batteries).
- Not tested: that the unit drains its DC bus (a fixed voltage here), PV, and that a battery really disconnects.

## Against a field unit

`make test-dsp-capture` gives the pair the settings, grid, battery and bus voltage that a real 12000XP reported in two captures of its dongle's traffic (private),
and compares its Modbus answers.  In all six polls tried, 18 registers agree:

- **Worked out by the pair:** state (IR 0), output V and Hz (20, 23), output and grid legs (127, 128, 193, 194), bus 2 and half bus (39, 120), run trace (21),
  parallel role (113) and four of the DSP's own state words (90-93, exact).
- **Fed in, so only the path is checked:** grid V and Hz (12, 15) and bus V (38).
- **Not compared:** BMS values, power and energy (no BMS or load here), and temperatures (fixed here).
- **Differ, not explained by us:** IR 14, 22, 124-126 and 174.  The unit runs an older firmware we have no image of, with a BMS and a different history.

## The link between ARM and DSP is lost

All ✅ in the emulator, each direction cut alone (tests `test_link_*`, `test_garbled_*`):

| | DSP stops hearing the ARM | ARM stops hearing the DSP |
|---|---|---|
| Noticed after | 0.25 to 0.6 s; 0.2 s is ridden through | about 5 s; until then Modbus serves the last values |
| Fault (IR 60/61) | E018 | E000 |
| On battery | output off at once | output off once the ARM has noticed: it stops the DSP |
| On grid | state 0x11; **the relays stay closed and the grid feeds the output** | the same |
| After the link is back | runs again by itself in about 10 s | in about 4.5 s |

- Frames with a wrong CRC count as silence.  One bad byte in 43 spoils every frame and stops the output; one in 200 is ridden through.

## Off grid

Seen once each with `dsp_link.off_grid()` as the start, not yet tests:

- The output is HR 90 volts and follows a change of it (208, 230, 240 V) within 2.5 s.
- Battery, lead-acid: warning IR 63 bit 10 at 42 V, output off some seconds later, sooner at 40 V.  Back at 52 V it restarts by itself.  Over 62 V, at 64 V, it faults with IR 63 bit 9.
- DC bus: runs at 450 V, faults at 500 V, with no code in IR 60-63 after 0.5 s.

## By the clock

`make test-clock` ✅, with a good grid throughout and AC First window 1 (HR 152/153) at 06:00-08:00: the unit goes to the battery at 08:00:00 and back to the
grid at 06:00:00, by its own clock.  A window from 23:00 to 01:00 holds over midnight.

## What it needs to run

On grid with the output on ✅: ARM inputs PC13 (output switch) and PD8 (RSD button, high = not pressed) high, HR 21 = 0x201, a battery (HR 0 = 0x99C0 for lead-acid; the default lithium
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
| C3 | battery converter's current, positive = discharging: 2048 + 14.2 per A on its high side, 2.36 per A at the battery ✅ (from IR 11; the same in DSP 04-07) | |
| B7 way 2, A6 way 0 | heatsink sensors (0.1 °C) | `0xABCC`, `0xABCD` |

AC volts to counts: 2040 (some legs 2048) + V x 10240 / 2258.  The grid frequency is `0xABF8` (0.01 Hz), timed by eCAP2 from both zero crossings.

| Word | Meaning |
|---|---|
| `0xADE8` | mode: 0 standby, `0x0101` fault, `0x1010` on grid, `0x4040` off grid; `0x4010` while leaving the grid |
| `0xAFA0` | grid quality: 1 voltage trip, 2 frequency trip, 4 waveform bad, 8 no zero crossings, `0x20` voltage good |
| `0xAF43`-`0xAF46` | voltage limits: high trip, low trip, high back, low back |
| `0x7F09` bits 9, 10 | bypass relays, grid to output |
