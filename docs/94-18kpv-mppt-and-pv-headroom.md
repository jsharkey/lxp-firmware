# 18kPV: how it finds the PV peak, and how to tell how much more PV there is

Written for whoever builds a "spare PV" estimate from the Modbus registers.  The code is in [`tools/pv_headroom.py`](../tools/pv_headroom.py), pure Python
with no other imports.

**Short answer**

1. When the unit can't use all the PV, the DC bus (IR 38) goes **5 V over its normal level**.  That is the sign, and the DSP makes it on purpose.  The normal level depends on the DSP's version:
   **400 V up to `1F`, 370 V from `20` on.**
2. The string voltages (IR 1-3) then rise above their peak voltage, towards the open voltage.
3. From two such points on a string's curve, the open voltage and then the peak power can be calculated ([equations](#the-equations)).
4. A normal bus doesn't prove the opposite.  After a hold the search needs 20-60 s to climb back to the peak.

**How sure:** the mechanism is read from DSP `1C` and seen running on the [bench](89-18kpv-linked-emulator.md), with factory ARM `1B` and DSP `1C`.  A real unit of the same version shows
the sign (7 samples of 523).  **The estimated watts have not been checked on a real unit.**  The two bus levels were measured on the bench with eleven released pairs from `1B`/`1C` to `2A`/`2B`.  The search itself was read in
`1C` only.  Other models have not been looked at.

## How the DSP does it

Two regulators each work out a current for the string.  **The lower one is used** (`0xd4f6`):

| Regulator | Holds | Result |
|---|---|---|
| Search | the string at the voltage that the peak search asks for | its own for each string |
| Bus | the DC bus at its upper limit | **one value for all strings** |

Normally the bus is under its limit.  The bus regulator then asks for as much as it can, and the search decides.  When more PV comes in than goes out, the bus rises to the limit, the bus
regulator lowers its current, and the string voltage rises.

There is a third limit: **the current of an input**.  With DSP `26`, `27` and `2B` a strong string stopped at exactly 25.00 A and 228 V, over its peak at 210 V, while the bus was normal.  The other inputs can have lower limits by model.

### The search

It is "perturb and observe", once per string (string 1: `0x8d982`, `0x8d7bb`):

- It starts 20 V under the open voltage.
- About every 0.83 s it moves the wanted voltage by **2 V** and compares the power with the last time.  More power: on in the same direction.  Less: back.
- The power is an average over the second half of that time.  The dead band shrinks from 24 W to 2 W on the *sum* of 50 readings of 0.1 W, so in the end about 0.04 W.  In practice it always moves.
- When it has settled, some moves are only 0.5 V.
- It stays between 20 V under the PV start voltage (HR 22) and 2 V over the highest open voltage seen.
- After 6000 passes under 50 W (100 W from DSP `25` on) it starts again from the top.  That is about 50 s at the pace seen here.

At the peak it swings: on the bench 354.8 to 358.8 V around a true peak of 356.4 V, in a cycle of about 7 s, always within 0.1 % of the peak power.

**While the PV is held back the search keeps running, but it learns nothing,** because the power no longer follows its voltage.  The wanted voltage wandered between 385 and 397 V on the bench.  The unit
doesn't know how much more there is, and no register says so.

### The bus limit

In DSP `1C` the normal level is 400 V, or 30 V over the grid's peak voltage if that is more (`0x8e6de`; that takes over 262 V between the legs).  If a string's wanted voltage is higher still, the bus follows the
string (`0x90425`).  The limit is a bit over that (`0x907a3`), by the state in IR 0:

| IR 0 | Limit over the normal level |
|---|---|
| `0x04`, `0x08`, `0x14`, `0x88` | 5 V |
| `0x0C` | 5 V (measured, not read) |
| `0x28` | 10 V |
| `0xC0` (off grid, PV and battery) | 20 V; the battery makes up what is missing, so it was never seen reached |
| `0x80` | 0 V by the code, not looked at further |

IR 38 as measured, in state `0x0C`:

| DSP | Normal | Held |
|---|---|---|
| `1C`, `1E`, `1F` | 399.4-399.9 V | 404.7-404.9 V |
| `20`, `22`, `23`, `25`, `26`, `27`, `28`, `2B` | 369.7-369.8 V | 374.5-374.8 V |

With App `1F` and DSP `20` it is 370 V, with App `20` and DSP `1F` 400 V: the DSP decides.  Its version is in the second half of the firmware code, `1C` in `FAAB-1B1C`.

## How to tell

"Normal" is 400 V or 370 V, by the DSP's version.  While the battery discharges or only charges from PV it can be 5 V less.

| IR 38 | Strings | Meaning |
|---|---|---|
| up to normal + 1 V | any | **Not held.** At the peak, or still on the way to it |
| any | one at 25 A (`IR 7 / IR 1`) | **That string is held** by its input's current limit.  The equations still give its peak, but that power can't be had |
| normal + 4 to + 6 V | at least 3 V under the bus | **Held** |
| over normal + 3 V | the same as the bus, within about 3 V | **Held hard,** if the strings peak well under the normal level: the open strings carry the bus through the diodes |
| over normal + 3 V | power about 0 | Standby.  Says nothing |

- **Strings that peak near or over the normal level** carry the bus with them even at the peak.  Then IR 38 says nothing, and only the voltage against the string's usual peak voltage helps.  From DSP `20` on that is
  every string that peaks over about 365 V, so it will be common.  The equations don't need the bus and still work.
- **A second sign:** held strings get the same current, so `IR 7 / IR 1`, `IR 8 / IR 2` and `IR 9 / IR 3` are nearly equal.  A string that can't give that much stays at its own peak: it isn't held, and has
  nothing more to give.  Equal strings in equal sun have equal currents anyway, so this only supports the first sign.
- **IR 6 and the warnings don't show it.**  They were the same held and not held.

### On a real unit (DSP `1C`, so 400 V)

A FAAB-1B1C, 523 samples over a day and a half, 248 of them with over 300 W of PV:

| Over 10.5 kW of PV | Held (IR 38 over 402 V) | Not held |
|---|---|---|
| Samples | 7 | 22 |
| IR 16, power out | six at 11995-12024 W, one at 12945 W | 10117-12505 W |
| V of string 1, middle and range | 376 V, 365-395 V | 348 V, 331-375 V |
| Difference between the three string currents, middle | 0.7 % | 2.1-2.2 % |

Six of the seven sit at one power, 12.0 kW, which is what a limit looks like.  The higher voltages and the equal currents fit too.  But this unit was only held near full power, so there is no real example of
hard holding, such as a full battery with a small load.

## The equations

Take a string's curve as

```
I(V) = Isc · (1 − exp((V − Voc) / k))
```

`Isc` follows the sun, `Voc` mostly the temperature.  Two ratios of a string hardly change, and are learned once:

```
r = Vpeak / Voc                         usually 0.80 to 0.85
s = k / Voc     from   exp((1 − r) / s) = 1 + r / s          (0.84 gives 0.059)
```

**Step 1: the open voltage, from two held points** `(V1, P1)` and `(V2, P2)` in the same sun.  Solve for `Voc`, for example by bisection:

```
P1 / V1     1 − exp((V1 − Voc) / (s·Voc))
─────── = ─────────────────────────────────
P2 / V2     1 − exp((V2 − Voc) / (s·Voc))
```

**Step 2: the peak power, from one point:**

```
             r·Voc     1 − exp((r − 1) / s)
Ppeak = P · ─────── · ──────────────────────────────
               V       1 − exp((V − Voc) / (s·Voc))

spare = Ppeak − P           for each string, then add them up
```

If `V` is at or under `r·Voc`, the string is at its peak and `spare` is 0.  **Step 2 doesn't need the string to be held.**  It is just as right while the search is still climbing.

What the battery or the house gets is about 97 % of it.  And the inverter's own limits (12 kW out, the charge current, the input current) may be lower than the PV's peak.

### Example, from the bench

Off grid, no charging, three strings with 425 V open and a true peak of 3370 W.  Shape: `r = 356.4 / 425 = 0.839`, `s = 0.059`.

| House load | IR 1 | IR 7 | IR 38 |
|---|---|---|---|
| 1 kW | 422.8 V | 349 W | rides on the strings |
| 5 kW | 410.7 V | 1760 W | over 403 V |

The result is 3301 W per string, 2 % low, so about 4.6 kW spare in all at 5 kW of load.  This is `test_pv_headroom_from_the_registers`.

### How good is it

The bench's strings use the same formula as the estimate, so they can't test the formula.  `python3 tools/pv_headroom.py` does: it uses a different model (single diode, with series and shunt resistance and
temperature), learns `r` and `s` once at full sun, and then compares, with two points 4 V apart:

| Used of the peak | Estimate / truth, at 30-100 % sun and 30-50 °C cells |
|---|---|
| 90 % | 1.01-1.04 |
| 60 % | 0.95-1.11 |
| 30 % | 0.84-1.13 |

- With noise added (0.3 % on the power, 1 % of sun change between the points) 80 % of the results stayed within about 3 % of the middle one.
- **Don't use a fixed `Voc`.**  2 % off, which is about 7 °C, gave 0.75-0.85 or 1.25-2.17 of the truth at 60 % used, and nonsense at 20 %.  That is why step 1 matters.
- Near the open voltage the curve is so steep that one point says almost nothing.  The code returns nothing there.

## Advice for the estimator

1. **Learn `Vpeak`** from samples with a normal bus, steady power and a voltage that only swings by 2-4 V.  Best at a similar power: on the real unit string 1's middle voltage went from 372 V in weak sun to
   347 V in full sun.
2. **Learn `Voc`** with step 1 whenever the load changes while the PV is held.  Take points at least 4 V apart and at most a minute or so apart.  Every load step gives one for free.
3. **Without two points,** the plain fallback is the power of the last time at the peak, adjusted for the sun.
4. **Reading:** read IR 1-3, IR 7-9 and IR 38 in one request.  Average two or three samples.
5. **Check yourself:** when a big load comes, compare what the PV reaches after a minute with what was estimated.
6. **Shade on part of a string** gives a curve with two humps.  The search can sit on the wrong one, and these equations know only one.

### How fast it comes

Off grid, from 1 kW to 10.8 kW, with 10.1 kW of PV there and the battery making up the rest:

| After | PV | String 1 |
|---|---|---|
| 0.5 s | 9.7 kW (partly from the strings' capacitors) | 391.7 V |
| 1 s | 7.3 kW | 400.8 V |
| 4 s | 8.2 kW | 396.6 V |
| 10 s | 8.7 kW | 391.8 V |
| 25 s | 9.6 kW | 378.9 V |

So most of it comes at once, and the rest as fast as the search climbs.  **IR 38 was back at its normal 400 V after half a second,** while 0.5 to 2.8 kW were still missing.  On the grid, with charging and export off, the inverter also raised its power
only by about 200 W a second, and the grid supplied the difference.

Peak voltage, open voltage, the times of the search and the 5 V are the firmware's or the panels'.  The capacitors are [guesses of the bench](91-18kpv-power-stage-model.md), so don't rely on the first second.

## Open

- The estimate against a real unit: hold the PV (full battery, no export, small load), estimate, then switch on a big load and compare.
- Strings that peak over the normal level: on the bench seen only on the way there.
- The search in other DSP versions, line by line, and the 12000XP and 6000XP.
- PV input modes other than independent strings (HR 20) use the search differently.
